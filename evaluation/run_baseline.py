"""Baseline quality evaluation runner (Phase A: measure only).

Runs each case in evaluation/quality_cases.jsonl through the agent graph exactly as
deployed (graph.execute_agent_graph with production settings) and saves one raw
JSON file per case to evaluation/results/baseline/<id>.json.

NO APP LOGIC IS CHANGED. All capture happens inside this process by wrapping
objects at runtime ("capture hooks"):

  1. providers.get_provider  -> returns the real provider wrapped in a proxy that
     records every LLM call: step (agent_decide / reflection / force_synthesis /
     fast_llm_path / grounding_gate), provider, model, start/end, error, and the
     text returned. Behaviour is unchanged: the proxy calls the real method.
  2. Groq client .chat.completions.create (per provider instance) -> wrapped to
     record response.usage (prompt/completion tokens). Other providers: tokens
     recorded as Unknown.
  3. quality.apply_grounding_gate -> wrapped to record its input (the draft answer
     before the gate), output and section stats, then return the real result.
  4. A logging handler counts the Groq SDK's own "Retrying request" messages.

Checker verdicts per claim are recomputed with the app's own deterministic
functions (quality.extract_claims / assess_claims / detect_conflict) on the
captured drafts; they are cross-checked against the grounding_check trace events.

Corpus A uses the existing local store (.chroma_db, built from docs/*.txt).
Corpus B uses a separate store at evaluation/.chroma_physics built from
evaluation/corpus_physics/*.txt; only settings.chroma_persist_directory is
pointed at it while those cases run. The production store is not modified.

Usage:  python evaluation/run_baseline.py [--only A01,B14] [--force] [--pause 20] [--out DIR]

Phase B re-runs: copy this file into another checkout's evaluation/ folder (with the cases file,
corpus_physics/ and .chroma_physics/) and pass --out, so the app code under test is that checkout's.
"""
import argparse
import inspect
import json
import logging
import os
import re
import subprocess
import sys
import threading
import time
import traceback

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)
os.chdir(REPO)

from config import settings  # noqa: E402

CASES_FILE = os.path.join(REPO, "evaluation", "quality_cases.jsonl")
OUT_DIR = os.path.join(REPO, "evaluation", "results", "baseline")
PHYSICS_DIR = os.path.join(REPO, "evaluation", "corpus_physics")
PHYSICS_STORE = os.path.join(REPO, "evaluation", ".chroma_physics")
PROD_STORE = settings.chroma_persist_directory  # ".chroma_db"

# ----------------------------------------------------------------------------
# Capture state (reset per case)
# ----------------------------------------------------------------------------
CAPTURE = {"calls": [], "gate": [], "sdk_retries": [], "log": []}
_local = threading.local()

STEP_FUNCS = [
    ("apply_grounding_gate", "grounding_gate"),
    ("evaluate_evidence", "reflection"),
    ("reflection", "reflection"),
    ("force_synthesis", "force_synthesis"),
    ("fast_llm_path", "fast_llm_path"),
    ("agent_decide", "agent_decide"),
]


def _current_step() -> str:
    names = [f.function for f in inspect.stack()[2:40]]
    for func, step in STEP_FUNCS:
        if func in names:
            return step
    return "unknown"


class _Recorder(logging.Handler):
    def emit(self, record):
        msg = record.getMessage()
        if record.name.startswith("groq") and "Retrying request" in msg:
            CAPTURE["sdk_retries"].append({"t": time.time(), "message": msg[:300]})
        if record.levelno >= logging.INFO:
            CAPTURE["log"].append(f"{record.levelname}:{record.name}:{msg[:400]}")


def _wrap_groq_client(provider):
    client = getattr(provider, "client", None)
    completions = getattr(getattr(client, "chat", None), "completions", None)
    if completions is None or getattr(completions, "_eval_wrapped", False):
        return
    real_create = completions.create

    def create(*args, **kwargs):
        resp = real_create(*args, **kwargs)
        usage = getattr(resp, "usage", None)
        _local.last_usage = None if usage is None else {
            "prompt_tokens": getattr(usage, "prompt_tokens", None),
            "completion_tokens": getattr(usage, "completion_tokens", None),
            "total_tokens": getattr(usage, "total_tokens", None),
        }
        return resp

    completions.create = create
    completions._eval_wrapped = True


class ProviderProxy:
    """Delegates to the real provider; records each call."""

    def __init__(self, name, real):
        self._name = name
        self._real = real
        _wrap_groq_client(real)

    def __getattr__(self, item):
        return getattr(self._real, item)

    def _call(self, method, *args, **kwargs):
        rec = {"step": _current_step(), "method": method, "provider": self._name,
               "model": getattr(self._real, "model", None), "start": time.time()}
        _local.last_usage = None
        try:
            result = getattr(self._real, method)(*args, **kwargs)
            rec["ok"] = True
            if method == "generate_agent_step":
                rec["text"] = result.text
                rec["function_calls"] = [{"name": fc.name, "args": fc.args} for fc in (result.function_calls or [])]
            elif method == "generate":
                rec["text"] = result
            else:
                rec["text"] = json.dumps(result.model_dump()) if hasattr(result, "model_dump") else str(result)
            return result
        except Exception as e:  # recorded, then re-raised unchanged
            rec["ok"] = False
            rec["error_type"] = type(e).__name__
            rec["error"] = str(e)[:500]
            raise
        finally:
            rec["end"] = time.time()
            rec["duration_ms"] = int((rec["end"] - rec["start"]) * 1000)
            rec["usage"] = getattr(_local, "last_usage", None) or "Unknown"
            CAPTURE["calls"].append(rec)

    def generate(self, *a, **k):
        return self._call("generate", *a, **k)

    def generate_structured(self, *a, **k):
        return self._call("generate_structured", *a, **k)

    def generate_agent_step(self, *a, **k):
        return self._call("generate_agent_step", *a, **k)


def install_hooks():
    import providers
    import quality

    real_get_provider = providers.get_provider

    def get_provider(name=None):
        resolved = (name or settings.llm_primary_provider or settings.llm_provider).lower().strip()
        return ProviderProxy(resolved, real_get_provider(name))

    providers.get_provider = get_provider

    real_gate = quality.apply_grounding_gate

    def apply_grounding_gate(answer, report, evidence=None, stats=None):
        local_stats = stats if stats is not None else {}
        out = real_gate(answer, report, evidence, stats=local_stats)
        CAPTURE["gate"].append({"input": answer, "output": out, "stats": dict(local_stats),
                                "unsupported": list(report.unsupported_claims),
                                "conflicts": list(report.conflicts_detected),
                                "score": report.overall_grounding_score})
        return out

    quality.apply_grounding_gate = apply_grounding_gate

    handler = _Recorder()
    logging.getLogger().addHandler(handler)
    logging.getLogger().setLevel(logging.INFO)


# ----------------------------------------------------------------------------
# Corpus stores
# ----------------------------------------------------------------------------
def ensure_physics_store():
    from rag.chroma_store import ChromaStore
    from rag.chunker import chunk_documents
    from rag.embedder import embed_chunks
    from rag.loader import load_documents

    store = ChromaStore(persist_directory=PHYSICS_STORE, collection_name="rag_collection")
    if store.count() == 0:
        docs = load_documents(PHYSICS_DIR)
        chunks = chunk_documents(docs, chunk_size=500, overlap=100)  # same as rag/pipeline.py:36
        store.add_documents(chunks, embed_chunks(chunks))
    return store.count()


def store_count(path):
    from rag.chroma_store import ChromaStore
    return ChromaStore(persist_directory=path, collection_name="rag_collection").count()


# ----------------------------------------------------------------------------
# Checker verdicts (app functions, deterministic)
# ----------------------------------------------------------------------------
def conflict_rule(claim: str, evidence_text: str) -> str:
    """Which of detect_conflict's two rules fired (numbers are checked first in quality.py)."""
    from quality import extract_numbers, get_meaningful_tokens
    cl, ev = claim.lower(), evidence_text.lower()
    cn, en = extract_numbers(cl), extract_numbers(ev)
    if cn and en and cn.isdisjoint(en):
        c_tok, e_tok = get_meaningful_tokens(cl), get_meaningful_tokens(ev)
        shared = len(c_tok & e_tok)
        if shared >= 2 and shared / len(c_tok) >= 0.5:
            return "numeric"
    return "negation"


def checker_claims(text, evidence):
    from quality import assess_claims, detect_conflict, extract_claims
    if not text or not evidence:
        return [], None
    claims = extract_claims(text)
    report = assess_claims(claims, evidence)
    rows = []
    for a in report.assessments:
        conflicts = []
        for item in evidence:
            if detect_conflict(a.claim, item.content):
                conflicts.append({"source": item.source, "rule": conflict_rule(a.claim, item.content),
                                  "evidence_excerpt": item.content[:300]})
        verdict = "conflict" if a.conflicting_sources else ("supported" if a.supported else "unsupported")
        rows.append({"claim": a.claim, "verdict": verdict, "supported": a.supported,
                     "overlap_score": round(a.confidence, 4), "reason": a.reason,
                     "supporting_sources": a.supporting_sources, "conflicts": conflicts})
    return rows, report.overall_grounding_score


def citations(text, evidence):
    from quality import validate_citations
    found = re.findall(r"\[(?:LOCAL|WEB):\s*(.*?)\]", text or "")
    invalid = set(validate_citations(text or "", evidence)) if evidence else set()
    return [{"citation": c.strip(), "valid": c.strip() not in invalid} for c in found], sorted(invalid)


# ----------------------------------------------------------------------------
# One case
# ----------------------------------------------------------------------------
def run_case(case, commit, app_commit):
    from graph import execute_agent_graph
    from providers.errors import RetryableProviderError

    settings.chroma_persist_directory = PHYSICS_STORE if case["corpus"] == "B" else PROD_STORE
    attempts = []
    backoffs = [60, 120, 240]
    for attempt in range(len(backoffs) + 1):
        for k in CAPTURE:
            CAPTURE[k] = []
        started = time.perf_counter()
        try:
            answer, state = execute_agent_graph(case["question"])
            duration_ms = int((time.perf_counter() - started) * 1000)
            attempts.append({"attempt": attempt + 1, "ok": True, "duration_ms": duration_ms})
            return build_record(case, commit, app_commit, answer, state, duration_ms, attempts)
        except Exception as e:
            duration_ms = int((time.perf_counter() - started) * 1000)
            info = {"attempt": attempt + 1, "ok": False, "duration_ms": duration_ms,
                    "error_type": type(e).__name__, "error": str(e)[:800],
                    "llm_calls": list(CAPTURE["calls"]), "sdk_retries": len(CAPTURE["sdk_retries"])}
            attempts.append(info)
            retryable = isinstance(e, RetryableProviderError) or "429" in str(e)
            if retryable and attempt < len(backoffs):
                print(f"   {case['id']}: retryable error ({type(e).__name__}); backing off {backoffs[attempt]} s")
                time.sleep(backoffs[attempt])
                continue
            return {"id": case["id"], "status": "error", "commit": commit, "app_commit": app_commit,
                    "case": case, "attempts": attempts, "traceback": traceback.format_exc()[-3000:],
                    "log": CAPTURE["log"][-200:]}


def build_record(case, commit, app_commit, answer, state, duration_ms, attempts):
    evidence = state.multi_source_evidence
    calls = CAPTURE["calls"]
    agent_texts = [c.get("text") for c in calls if c["method"] == "generate_agent_step" and c.get("ok") and not c.get("function_calls")]
    synth_texts = [c.get("text") for c in calls if c["step"] in ("force_synthesis", "fast_llm_path") and c.get("ok")]
    gate = CAPTURE["gate"][-1] if CAPTURE["gate"] else None
    # Draft before the grounding gate = gate input if the gate ran, else the final answer.
    draft = gate["input"] if gate else answer
    first_draft = (agent_texts + synth_texts)[0] if (agent_texts or synth_texts) else None

    draft_claims, draft_score = checker_claims(draft, evidence)
    final_claims, final_score = checker_claims(answer, evidence)
    first_claims, first_score = checker_claims(first_draft, evidence) if first_draft and first_draft != draft else (None, None)

    trace_checks = [t.details for t in state.trace if t.event_type == "grounding_check"]
    last_trace = trace_checks[-1] if trace_checks else None
    consistency = None
    if last_trace is not None:
        consistency = {"trace_claim_count": last_trace.get("claim_count"),
                       "recomputed_claim_count": len(draft_claims),
                       "trace_score": last_trace.get("grounding_score"),
                       "recomputed_score": draft_score,
                       "match": last_trace.get("claim_count") == len(draft_claims)
                       and abs((last_trace.get("grounding_score") or 0) - (draft_score or 0)) < 1e-9}

    retrieved = []
    for i, item in enumerate(evidence):
        retrieved.append({"order": i + 1, "source": item.source, "source_type": item.source_type,
                          "chunk_index": item.metadata.get("chunk_index"),
                          "distance": item.metadata.get("distance"), "text": item.content})
    # Rank within each tool call: tool_results keep raw output in call order.
    tool_calls = [{"name": tc["name"], "args": tc["args"]} for tc in state.tool_calls]

    draft_cits, draft_invalid = citations(draft, evidence)
    final_cits, final_invalid = citations(answer, evidence)
    usage_known = [c["usage"] for c in calls if isinstance(c["usage"], dict)]
    return {
        "id": case["id"], "status": "ok", "commit": commit, "app_commit": app_commit,
        "case": case,
        "settings": {"llm_provider": settings.llm_primary_provider or settings.llm_provider,
                     "groq_model": settings.groq_model, "force_research": settings.force_research,
                     "max_agent_iterations": settings.max_agent_iterations,
                     "max_reflection_attempts": settings.max_reflection_attempts,
                     "grounding_threshold": settings.grounding_threshold,
                     "chroma_persist_directory": settings.chroma_persist_directory},
        "duration_ms": duration_ms,
        "attempts": attempts,
        "llm_calls": calls,
        "llm_call_count": len(calls),
        "tokens": {"known_calls": len(usage_known), "unknown_calls": len(calls) - len(usage_known),
                   "prompt_tokens": sum(u.get("prompt_tokens") or 0 for u in usage_known),
                   "completion_tokens": sum(u.get("completion_tokens") or 0 for u in usage_known)},
        "sdk_retries": CAPTURE["sdk_retries"],
        "tool_calls": tool_calls,
        "tool_results_raw": [{"name": r["name"], "result": str(r["result"])} for r in state.tool_results],
        "retrieved": retrieved,
        "first_draft": first_draft,
        "draft_before_gate": draft,
        "final_answer": answer,
        "gate": gate,
        "checker": {
            "first_draft": {"claims": first_claims, "score": first_score},
            "draft_before_gate": {"claims": draft_claims, "score": draft_score},
            "final": {"claims": final_claims, "score": final_score},
            "consistency_with_trace": consistency,
        },
        "citations": {"draft": draft_cits, "draft_invalid": draft_invalid,
                      "final": final_cits, "final_invalid": final_invalid},
        "verification": state.verification,
        "trace_events": [t.event_type for t in state.trace],
        "trace": [{"event_type": t.event_type, "iteration": t.iteration, "details": t.details, "timestamp": t.timestamp}
                  for t in state.trace],
        "log": CAPTURE["log"][-200:],
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--pause", type=int, default=20, help="seconds between cases (free-tier quotas)")
    ap.add_argument("--out", default=OUT_DIR, help="output folder (default: results/baseline)")
    args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)
    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    app_commit = subprocess.run(["git", "merge-base", "HEAD", "master"], capture_output=True, text=True).stdout.strip()[:7]
    cases = [json.loads(l) for l in open(CASES_FILE, encoding="utf-8")]
    if args.only:
        wanted = set(args.only.split(","))
        cases = [c for c in cases if c["id"] in wanted]

    install_hooks()
    print(f"commit {commit} (app code = master {app_commit}); provider {settings.llm_provider} / {settings.groq_model}; force_research={settings.force_research}")
    print(f"prod store {PROD_STORE}: {store_count(PROD_STORE)} chunks; physics store: {ensure_physics_store()} chunks")
    from rag.embedder import embed_chunks
    from rag.loader import Document
    embed_chunks([Document(content="warm up")])  # load the embedding model once, like a warm server

    for i, case in enumerate(cases):
        path = os.path.join(args.out, f"{case['id']}.json")
        if os.path.exists(path) and not args.force:
            prev = json.load(open(path, encoding="utf-8"))
            if prev.get("status") == "ok":
                print(f"[{case['id']}] already done, skipping")
                continue
        print(f"[{case['id']}] {case['question'][:80]}")
        rec = run_case(case, commit, app_commit)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(rec, f, ensure_ascii=False, indent=1, default=str)
        v = rec.get("verification") or {}
        print(f"   -> {rec['status']} | {rec.get('duration_ms')} ms | calls {rec.get('llm_call_count')} | status {v.get('status')} | claims {v.get('claims_checked')} flagged {v.get('claims_flagged')}")
        if i < len(cases) - 1:
            time.sleep(args.pause)


if __name__ == "__main__":
    main()
