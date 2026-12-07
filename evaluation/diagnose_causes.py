"""Cause counts for REPORT.md's diagnosis (reproducible version of the 29 Nov one-off counts).

Uses the baseline runs and the AI judge's labels (judge/<id>.json). No model calls.

  damaged      draft judged correct, and the rewritten final is judged worse or gains a wrong fact
  cause_conflict   the pre-rewrite draft had a conflict verdict AND the final answer contains
                   disagreement wording ("disagree", "conflict", "disputed", ...)
  cause_false_flag at least one claim the checker called unsupported that the judge labels
                   supported by the retrieved chunks (relies on the judge's claim labels)
  non_claims       flagged "claims" that are headings, table rows, formulas or fragments
  cause_false_absence  answerable case, draft judged correct, final judged as declining
                       ("the documents don't contain this")

Usage: python evaluation/diagnose_causes.py
Output: evaluation/results/baseline/diagnosis.json
"""
import json
import os
import re

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(HERE, "evaluation", "results", "baseline")
DISAGREE = re.compile(r"disagree|conflict|disputed|not uniformly agreed|no consensus", re.I)
RANK = {"yes": 2, "partial": 1, "no": 0}


def non_claim(text):
    s = text.strip()
    return s.startswith(("|", "\\[", "\\(", "$", "**")) or len(re.sub(r"[^A-Za-z]", "", s)) < 25


def main():
    cases = [json.loads(l) for l in open(os.path.join(HERE, "evaluation", "quality_cases.jsonl"), encoding="utf-8")]
    out = {"damaged": [], "cause_conflict": [], "cause_false_flag": [], "non_claims": {}, "cause_false_absence": [],
           "not_judged": []}
    for c in cases:
        cid = c["id"]
        jp = os.path.join(RES, "judge", f"{cid}.json")
        j = json.load(open(jp, encoding="utf-8")) if os.path.exists(jp) else {}
        if j.get("status") != "ok":
            out["not_judged"].append(cid)
            continue
        r = json.load(open(os.path.join(RES, f"{cid}.json"), encoding="utf-8"))
        lab = {l["id"]: l for l in j["labels"]["claims"]}
        by_text = {x["claim"]: lab[x["id"]] for x in j["claims_input"] if x["id"] in lab}
        claims = r["checker"]["draft_before_gate"]["claims"] or []
        d, f = j["labels"]["draft_answer"], j["labels"]["final_answer"]
        dc, fc = d["correct"].strip().lower(), f["correct"].strip().lower()
        if dc == "yes" and (RANK[fc] < RANK[dc] or (f["contains_wrong_fact"].strip().lower() == "yes"
                                                    and d["contains_wrong_fact"].strip().lower() != "yes")):
            out["damaged"].append(cid)
        if any(x["verdict"] == "conflict" for x in claims) and DISAGREE.search(r["final_answer"] or ""):
            out["cause_conflict"].append(cid)
        if any(x["verdict"] == "unsupported" and (by_text.get(x["claim"]) or {}).get("supported_by_retrieved") == "yes"
               for x in claims):
            out["cause_false_flag"].append(cid)
        n = sum(1 for x in claims if x["verdict"] != "supported" and non_claim(x["claim"]))
        if n:
            out["non_claims"][cid] = n
        if c["answerable"] and dc == "yes" and f["abstained"].strip().lower() == "yes":
            out["cause_false_absence"].append(cid)
    summary = {k: (len(v) if isinstance(v, list) else {"cases": len(v), "claims": sum(v.values())}) for k, v in out.items()}
    json.dump({"summary": summary, **out}, open(os.path.join(RES, "diagnosis.json"), "w", encoding="utf-8"), indent=1)
    print(json.dumps(summary))
    for k, v in out.items():
        print(k, v)


if __name__ == "__main__":
    main()
