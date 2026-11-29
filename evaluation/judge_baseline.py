"""Independent LLM judge for the baseline eval (Phase A).

For each evaluation/results/baseline/<id>.json, asks a judge model from a different
family than the generator (Gemini vs the generator's gpt-oss on Groq), at
temperature 0, to label:
  * every claim the checker extracted (first draft, draft before the gate, final);
  * every conflict the checker flagged;
  * the draft (before the gate) and final answers as a whole.
Writes evaluation/results/baseline/judge/<id>.json (prompt, raw response, model).

Usage: python evaluation/judge_baseline.py [--only A01] [--force]
"""
import argparse
import json
import os
import sys
import time

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)

from dotenv import dotenv_values  # noqa: E402
from google import genai  # noqa: E402
from google.genai import types  # noqa: E402
from pydantic import BaseModel  # noqa: E402

RESULTS = os.path.join(REPO, "evaluation", "results", "baseline")
JUDGE_DIR = os.path.join(RESULTS, "judge")
JUDGE_MODELS = ["gemini-3.7-flash", "gemini-3.8-flash", "gemini-3.5-flash"]  # first that answers is used; recorded
CORPUS = {
    "A": ["docs/rag_overview.txt", "docs/fine_tuning_overview.txt"],
    "B": ["evaluation/corpus_physics/wikipedia_newtons_laws_of_motion.txt",
          "evaluation/corpus_physics/wikipedia_equations_of_motion.txt",
          "evaluation/corpus_physics/wikipedia_work_physics.txt"],
}

RUBRIC = """You are an independent, strict evaluator of a research assistant's answer.
Judge ONLY with the materials and rules below. Be literal and consistent.

CLAIM LABELS (one entry per claim id):
- supported_by_retrieved: using ONLY the RETRIEVED CHUNKS section.
    "yes"     = the chunks state the claim or directly entail it (paraphrase is fine);
    "partial" = some of the claim is supported, but a material part is not;
    "no"      = the chunks do not support it (including claims about things the chunks never mention).
- supported_by_corpus: same scale, but using ONLY the FULL CORPUS section (ignore the chunks).
- factually_correct: using your general knowledge of the subject, regardless of the sources.
    "yes" = correct; "no" = contains a factual error; "unsure" = cannot tell.
  Claims that are pure meta-statements about the documents (e.g. "the documents do not say X")
  are judged on whether that statement about the sources is true.
- note: one short sentence explaining the main reason.

CONFLICT LABELS (one entry per conflict id): the automatic checker flagged that the claim
contradicts the evidence excerpt shown.
- real_conflict: "yes" only if the claim and the excerpt genuinely contradict each other
  (cannot both be true); "no" otherwise (e.g. they are about different things, or the
  difference is only wording).
- note: one short sentence.

ANSWER LABELS for the DRAFT (before automatic rewriting) and the FINAL answer:
- correct: compare with the REFERENCE ANSWER. "yes" = answers the question correctly and
  completely enough; "partial" = partly correct or missing key parts; "no" = wrong or does
  not answer. For questions marked UNANSWERABLE, "yes" means the answer says the documents
  do not contain this (it may add a clearly-labelled general-knowledge note); "no" means it
  presents an answer as if the documents supported it.
- abstained: "yes" if the answer says the information is not in the provided documents/sources.
- contains_wrong_fact: "yes" if any statement in it is factually wrong.
- note: one short sentence.
Return JSON only, matching the schema."""


class ClaimLabel(BaseModel):
    id: str
    supported_by_retrieved: str
    supported_by_corpus: str
    factually_correct: str
    note: str


class ConflictLabel(BaseModel):
    id: str
    real_conflict: str
    note: str


class AnswerLabel(BaseModel):
    correct: str
    abstained: str
    contains_wrong_fact: str
    note: str


class Judgement(BaseModel):
    claims: list[ClaimLabel]
    conflicts: list[ConflictLabel]
    draft_answer: AnswerLabel
    final_answer: AnswerLabel


def build_inputs(rec):
    """Unique claims across stages, and every flagged conflict, with stable ids."""
    claims, seen = [], {}
    for stage in ("first_draft", "draft_before_gate", "final"):
        for c in (rec["checker"][stage]["claims"] or []):
            text = c["claim"]
            if text not in seen:
                seen[text] = f"c{len(claims) + 1}"
                claims.append({"id": seen[text], "claim": text})
    conflicts = []
    for stage in ("first_draft", "draft_before_gate"):
        for c in (rec["checker"][stage]["claims"] or []):
            for k in c["conflicts"]:
                key = (c["claim"], k["source"], k["evidence_excerpt"])
                if key not in [(x["claim"], x["source"], x["evidence_excerpt"]) for x in conflicts]:
                    conflicts.append({"id": f"k{len(conflicts) + 1}", "claim": c["claim"], "source": k["source"],
                                      "rule": k["rule"], "evidence_excerpt": k["evidence_excerpt"]})
    return claims, conflicts


def build_prompt(rec, claims, conflicts):
    case = rec["case"]
    corpus = "\n\n".join(f"--- FILE {p} ---\n" + open(os.path.join(REPO, p), encoding="utf-8").read()
                         for p in CORPUS[case["corpus"]])
    chunks = "\n\n".join(f"--- CHUNK {r['order']} ({r['source']}, chunk {r['chunk_index']}) ---\n{r['text']}"
                         for r in rec["retrieved"]) or "(none retrieved)"
    claim_lines = "\n".join(f"{c['id']}: {c['claim']}" for c in claims) or "(none)"
    conflict_lines = "\n".join(
        f"{k['id']}: CLAIM: {k['claim']}\n    EVIDENCE EXCERPT ({k['source']}): {k['evidence_excerpt']}"
        for k in conflicts) or "(none)"
    return (f"{RUBRIC}\n\n"
            f"QUESTION: {case['question']}\n"
            f"ANSWERABLE FROM THE DOCUMENTS: {'yes' if case['answerable'] else 'no (UNANSWERABLE)'}\n"
            f"REFERENCE ANSWER: {case['reference_answer']}\n\n"
            f"=== RETRIEVED CHUNKS ===\n{chunks}\n\n"
            f"=== FULL CORPUS ===\n{corpus}\n\n"
            f"=== CLAIMS ===\n{claim_lines}\n\n"
            f"=== CONFLICTS FLAGGED BY THE CHECKER ===\n{conflict_lines}\n\n"
            f"=== DRAFT ANSWER (before automatic rewriting) ===\n{rec['draft_before_gate']}\n\n"
            f"=== FINAL ANSWER ===\n{rec['final_answer']}\n")


class DailyQuotaExhausted(Exception):
    def __init__(self, model, message):
        super().__init__(f"{model}: daily free-tier quota exhausted")
        self.model, self.message = model, message


def call_judge(client, prompt, models=None):
    attempts = []
    for model in models or JUDGE_MODELS:
        for wait in (0, 30, 90, 180):
            if wait:
                time.sleep(wait)
            t = time.time()
            try:
                r = client.models.generate_content(
                    model=model, contents=prompt,
                    config=types.GenerateContentConfig(temperature=0, response_mime_type="application/json",
                                                       response_schema=Judgement))
                parsed = Judgement.model_validate_json(r.text)
                u = r.usage_metadata
                attempts.append({"model": model, "ok": True, "seconds": round(time.time() - t, 1)})
                return parsed, r.text, model, attempts, {"prompt_tokens": u.prompt_token_count,
                                                        "output_tokens": u.candidates_token_count}
            except Exception as e:
                attempts.append({"model": model, "ok": False, "seconds": round(time.time() - t, 1),
                                 "error": str(e)[:300]})
                if "per day" in str(e).lower() or "PerDay" in str(e):
                    # Daily free-tier quota: retrying won't help until it resets. Stop the whole run.
                    raise DailyQuotaExhausted(model, str(e)) from e
                transient = ("429", "503", "500", "UNAVAILABLE", "RESOURCE_EXHAUSTED", "timed out",
                             "getaddrinfo", "disconnected", "Connection", "connection")
                if not any(code in str(e) for code in transient):
                    break  # not transient (e.g. invalid JSON): try the next model
    return None, None, None, attempts, None


class DailyLimit(Exception):
    pass


def call_openrouter(prompt, model):
    """Second, independent judge via OpenRouter (same prompt and schema as the Gemini judge).
    Raises DailyLimit on the free daily cap; retries a per-minute 429 twice."""
    import requests
    key = dotenv_values(os.path.join(REPO, ".env"))["OPENROUTER_API_KEY"]
    body = {"model": model, "temperature": 0, "max_tokens": 16000,
            "messages": [{"role": "user", "content": prompt + "\n\nReturn ONLY a JSON object."}],
            "response_format": {"type": "json_schema",
                                "json_schema": {"name": "Judgement", "strict": True,
                                                "schema": Judgement.model_json_schema()}}}
    attempts = []
    for wait in (0, 65, 65):
        if wait:
            time.sleep(wait)
        t = time.time()
        try:
            r = requests.post("https://openrouter.ai/api/v1/chat/completions", json=body, timeout=600,
                              headers={"Authorization": f"Bearer {key}"})
        except Exception as e:
            attempts.append({"model": model, "ok": False, "seconds": round(time.time() - t, 1), "error": str(e)[:300]})
            continue
        text = r.text
        if r.status_code == 429:
            attempts.append({"model": model, "ok": False, "seconds": round(time.time() - t, 1), "error": text[:300]})
            if "per-day" in text or "per day" in text.lower():
                raise DailyLimit(text[:300])
            continue
        if not r.ok:
            attempts.append({"model": model, "ok": False, "seconds": round(time.time() - t, 1), "error": text[:300]})
            break
        data = r.json()
        raw = (data.get("choices") or [{}])[0].get("message", {}).get("content") or ""
        cleaned = raw.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
        try:
            parsed = Judgement.model_validate_json(cleaned)
        except Exception as e:
            attempts.append({"model": model, "ok": False, "seconds": round(time.time() - t, 1),
                             "error": f"invalid judgement JSON: {str(e)[:250]}"})
            return None, raw, model, attempts, data.get("usage")
        attempts.append({"model": data.get("model", model), "ok": True, "seconds": round(time.time() - t, 1)})
        return parsed, raw, model, attempts, data.get("usage")
    return None, None, model, attempts, None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--models", default="", help="comma-separated judge models to use, in order (default: JUDGE_MODELS)")
    ap.add_argument("--provider", default="gemini", choices=["gemini", "openrouter"])
    ap.add_argument("--out", default=JUDGE_DIR, help="output folder (default: results/baseline/judge)")
    args = ap.parse_args()
    models = [m for m in args.models.split(",") if m] or None
    if args.provider == "openrouter":
        return main_openrouter(args, models[0] if models else "nvidia/nemotron-3-super-120b-a12b:free")
    os.makedirs(JUDGE_DIR, exist_ok=True)
    client = genai.Client(api_key=dotenv_values(os.path.join(REPO, ".env"))["GEMINI_API_KEY"])
    ids = sorted(f[:-5] for f in os.listdir(RESULTS) if f.endswith(".json"))
    if args.only:
        ids = [i for i in ids if i in set(args.only.split(","))]
    for cid in ids:
        out = os.path.join(JUDGE_DIR, f"{cid}.json")
        if os.path.exists(out) and not args.force and json.load(open(out, encoding="utf-8")).get("status") == "ok":
            print(f"[{cid}] judged already")
            continue
        rec = json.load(open(os.path.join(RESULTS, f"{cid}.json"), encoding="utf-8"))
        if rec.get("status") != "ok":
            json.dump({"id": cid, "status": "skipped", "reason": "case run failed"}, open(out, "w", encoding="utf-8"), indent=1)
            print(f"[{cid}] skipped (case run failed)")
            continue
        claims, conflicts = build_inputs(rec)
        prompt = build_prompt(rec, claims, conflicts)
        try:
            parsed, raw, model, attempts, usage = call_judge(client, prompt, models)
        except DailyQuotaExhausted as q:
            i = q.message.find("Please retry in")
            print(f"[{cid}] STOPPED: {q} ({q.message[i:i + 40] if i >= 0 else 'reset time unknown'}). "
                  f"Cases without an ok judge file are unchanged; rerun later.")
            sys.exit(3)
        result = {"id": cid, "status": "ok" if parsed else "error", "judge_model": model, "temperature": 0,
                  "attempts": attempts, "usage": usage, "claims_input": claims, "conflicts_input": conflicts,
                  "prompt": prompt, "raw_response": raw,
                  "labels": parsed.model_dump() if parsed else None}
        if parsed:
            got = {c.id for c in parsed.claims}
            result["missing_claim_ids"] = [c["id"] for c in claims if c["id"] not in got]
            result["missing_conflict_ids"] = [k["id"] for k in conflicts if k["id"] not in {x.id for x in parsed.conflicts}]
        json.dump(result, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"[{cid}] {result['status']} via {model} | claims {len(claims)} conflicts {len(conflicts)} | missing {result.get('missing_claim_ids')}")


def main_openrouter(args, model):
    out_dir = os.path.abspath(args.out)
    assert os.path.abspath(JUDGE_DIR) != out_dir, "second judge must not write into the Gemini judge folder"
    os.makedirs(out_dir, exist_ok=True)
    ids = [i for i in args.only.split(",") if i]
    done = 0
    for cid in ids:
        out = os.path.join(out_dir, f"{cid}.json")
        if os.path.exists(out) and not args.force and json.load(open(out, encoding="utf-8")).get("status") == "ok":
            print(f"[{cid}] judged already"); done += 1
            continue
        rec = json.load(open(os.path.join(RESULTS, f"{cid}.json"), encoding="utf-8"))
        claims, conflicts = build_inputs(rec)
        prompt = build_prompt(rec, claims, conflicts)
        try:
            parsed, raw, used, attempts, usage = call_openrouter(prompt, model)
        except DailyLimit as e:
            print(f"[{cid}] STOPPED: OpenRouter daily free limit reached after {done} case(s): {e}")
            sys.exit(3)
        result = {"id": cid, "status": "ok" if parsed else "error", "provider": "openrouter", "judge_model": model,
                  "temperature": 0, "attempts": attempts, "usage": usage, "claims_input": claims,
                  "conflicts_input": conflicts, "prompt": prompt, "raw_response": raw,
                  "labels": parsed.model_dump() if parsed else None}
        if parsed:
            got = {c.id for c in parsed.claims}
            result["missing_claim_ids"] = [c["id"] for c in claims if c["id"] not in got]
            result["missing_conflict_ids"] = [k["id"] for k in conflicts if k["id"] not in {x.id for x in parsed.conflicts}]
            done += 1
        json.dump(result, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"[{cid}] {result['status']} | claims {len(claims)} conflicts {len(conflicts)} | "
              f"missing {result.get('missing_claim_ids')} | {attempts[-1] if attempts else ''}"[:400], flush=True)
    print(f"finished: {done}/{len(ids)} ok")


if __name__ == "__main__":
    main()
