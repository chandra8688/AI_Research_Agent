"""Before/after table for Phase B (judge-free).

Before = evaluation/results/baseline/<id>.json   (master 6378b73)
After  = evaluation/results/phase_b/runs/<id>.json (fix/phase-b)
Both runs use the same harness, cases, stores, generator (Groq gpt-oss-120b) and pause.

Usage: python evaluation/compare_phase_b.py [--price-in 0.15 --price-out 0.60]
Output: evaluation/results/phase_b/before_after.json (+ printed table)
"""
import argparse
import json
import os
import sys
from collections import Counter

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "evaluation"))
from metrics_baseline import covered, pct  # noqa: E402

BEFORE = os.path.join(HERE, "evaluation", "results", "baseline")
AFTER = os.path.join(HERE, "evaluation", "results", "phase_b", "runs")
OUT = os.path.join(HERE, "evaluation", "results", "phase_b")
UI = {"verified": "Matched to sources", "rewritten": "Partly verified", "flagged": "Check with care",
      "unverified": "Not verified", None: "Not verified"}


def plural(n, w):
    return f"{n} {w}{'' if n == 1 else 's'}"


def ui_summary(v, ms):
    """Python port of describeVerification() in frontend/app.js (master)."""
    v = v or {}
    parts = []
    if v.get("status") in ("unverified", None):
        title = "Not verified"
        parts.append("Quick reply from the model’s own knowledge; no sources were searched"
                     if v.get("reason") == "simple_question"
                     else "No usable sources were found, so this answer comes from the model’s own knowledge")
    else:
        checked = plural(v["claims_checked"], "claim")
        if v["status"] == "verified":
            title = "Matched to sources"
            parts.append(f"{checked} checked, all supported")
        else:
            title = "Partly verified" if v["status"] == "rewritten" else "Check with care"
            parts.append(f"{checked} checked, {v['claims_supported']} supported")
            if v.get("claims_flagged"):
                parts.append(f"{v['claims_flagged']} couldn’t be matched to the sources")
            if v.get("conflicts"):
                parts.append(plural(v["conflicts"], "conflict") + " between sources")
            if v.get("sections_rewritten"):
                parts.append(f"{plural(v['sections_rewritten'], 'section')} rewritten to remove or soften them")
        if v.get("citations_found") or v.get("invalid_citations"):
            parts.append(f"{plural(v['invalid_citations'], 'citation')} didn’t match a retrieved source"
                         if v.get("invalid_citations") else f"{plural(v['citations_found'], 'citation')} matched to sources")
        b, a = v.get("score_before_rewrite"), v.get("score_after_rewrite")
        bp = f"{round(b * 100)}%" if isinstance(b, (int, float)) else None
        ap = f"{round(a * 100)}%" if isinstance(a, (int, float)) else None
        if bp and ap:
            parts.append(f"keyword match score {bp} → {ap} after rewrite")
        elif bp:
            parts.append(f"keyword match score {bp}")
    parts.append(f"{ms / 1000:.1f} s")
    return f"{title} — " + " · ".join(parts)


def rate(n, d):
    return f"{n}/{d}" + (f" ({n / d:.0%})" if d else "")


def median(xs):
    s = sorted(xs)
    n = len(s)
    return (s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2) if n else None


def summarise(folder, cases, price_in, price_out):
    recs = {}
    for c in cases:
        p = os.path.join(folder, f"{c['id']}.json")
        recs[c["id"]] = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {"status": "missing"}
    ok = [(c, recs[c["id"]]) for c in cases if recs[c["id"]].get("status") == "ok"]
    claims = [x for _, r in ok for x in (r["checker"]["draft_before_gate"]["claims"] or [])]
    fclaims = [x for _, r in ok for x in (r["checker"]["final"]["claims"] or [])]
    inst = Counter(k["rule"] for x in claims for k in x["conflicts"])
    cov = []
    for c, r in ok:
        if c["answerable"] and c["reference_passages"]:
            chunks = [x["text"] for x in r["retrieved"]]
            cov.append(all(covered(p["quote"], chunks)[0] for p in c["reference_passages"]))
    d = [r["duration_ms"] for _, r in ok]
    calls = [r["llm_call_count"] for _, r in ok]
    costs = [(r["tokens"]["prompt_tokens"] * price_in + r["tokens"]["completion_tokens"] * price_out) / 1e6 for _, r in ok]
    status = Counter(UI[(r.get("verification") or {}).get("status")] for _, r in ok)
    return {
        "runs_ok": rate(len(ok), len(cases)),
        "failed_or_missing": [c["id"] for c in cases if recs[c["id"]].get("status") != "ok"],
        "claims_conflict_draft": rate(sum(1 for x in claims if x["verdict"] == "conflict"), len(claims)),
        "conflict_instances_by_rule": dict(inst),
        "claims_flagged_draft": rate(sum(1 for x in claims if x["verdict"] != "supported"), len(claims)),
        "claims_flagged_final": rate(sum(1 for x in fclaims if x["verdict"] != "supported"), len(fclaims)),
        "answers_with_sources_disagree_text": rate(sum(1 for _, r in ok if "disagree" in (r["final_answer"] or "").lower()), len(ok)),
        "gate_rewrites": rate(sum(1 for _, r in ok if r.get("gate")), len(ok)),
        "status_mix": {k: rate(status.get(k, 0), len(ok)) for k in
                       ("Matched to sources", "Partly verified", "Check with care", "Not verified")},
        "retrieval_coverage_all_quotes": rate(sum(cov), len(cov)),
        "latency_ms": {"p50": pct(d, 0.5), "p90": pct(d, 0.9), "max": max(d) if d else None},
        "llm_calls": {"p50": pct(calls, 0.5), "max": max(calls) if calls else None, "total": sum(calls)},
        "tokens_prompt_p50": pct([r["tokens"]["prompt_tokens"] for _, r in ok], 0.5),
        "cost_per_answer_usd": {"p50": round(median(costs), 5) if costs else None,
                                "max": round(max(costs), 5) if costs else None,
                                "total": round(sum(costs), 4)},
        "sdk_retries_total": sum(len(r.get("sdk_retries") or []) for _, r in ok),
        "per_case": {c["id"]: {"status": UI[(r.get("verification") or {}).get("status")], "ms": r["duration_ms"],
                               "summary": ui_summary(r.get("verification"), r["duration_ms"])} for c, r in ok},
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--price-in", type=float, default=0.15)
    ap.add_argument("--price-out", type=float, default=0.60)
    ap.add_argument("--common", action="store_true", help="compare only cases that ran ok in BOTH runs")
    ap.add_argument("--exclude", default="", help="comma-separated case ids to leave out (e.g. quota-affected runs)")
    args = ap.parse_args()
    cases = [json.loads(l) for l in open(os.path.join(HERE, "evaluation", "quality_cases.jsonl"), encoding="utf-8")]
    if args.common:
        okb = {c["id"] for c in cases if json.load(open(os.path.join(BEFORE, c["id"] + ".json"), encoding="utf-8")).get("status") == "ok"}
        oka = {c["id"] for c in cases if os.path.exists(os.path.join(AFTER, c["id"] + ".json"))
               and json.load(open(os.path.join(AFTER, c["id"] + ".json"), encoding="utf-8")).get("status") == "ok"}
        print("common cases:", len(okb & oka), "| excluded:", sorted({c["id"] for c in cases} - (okb & oka)))
        cases = [c for c in cases if c["id"] in okb & oka]
    if args.exclude:
        print("excluded by --exclude:", args.exclude)
        cases = [c for c in cases if c["id"] not in set(args.exclude.split(","))]
    b = summarise(BEFORE, cases, args.price_in, args.price_out)
    a = summarise(AFTER, cases, args.price_in, args.price_out)
    os.makedirs(OUT, exist_ok=True)
    json.dump({"before": b, "after": a, "price_per_M": [args.price_in, args.price_out]},
              open(os.path.join(OUT, "before_after_common.json" if args.common else "before_after.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for k in b:
        if k == "per_case":
            continue
        print(f"{k:38} | {json.dumps(b[k], ensure_ascii=False)} -> {json.dumps(a[k], ensure_ascii=False)}")
    print()
    for cid in sorted(set(b["per_case"]) | set(a["per_case"])):
        bs, as_ = b["per_case"].get(cid, {}), a["per_case"].get(cid, {})
        if bs.get("status") != as_.get("status"):
            print(f"  {cid}: {bs.get('status')} -> {as_.get('status')}")


if __name__ == "__main__":
    main()
