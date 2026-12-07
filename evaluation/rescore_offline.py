"""Offline re-score (Phase B, no LLM calls).

Re-runs the checker from a given app checkout (e.g. the fix/phase-b worktree) on the
RECORDED baseline drafts and retrieved chunks, and compares with the baseline verdicts
and the judge's conflict labels. Nothing is generated; only quality.py is re-executed.

Usage: python evaluation/rescore_offline.py --app ../AI_Reasearch_Agent-phaseb
Output: evaluation/results/phase_b/offline_rescore.json (or --out NAME)
"""
import argparse
import importlib
import json
import os
import sys
from collections import Counter

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(HERE, "evaluation", "results", "baseline")
OUT = os.path.join(HERE, "evaluation", "results", "phase_b")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--app", required=True, help="path to the app checkout whose quality.py to use")
    ap.add_argument("--out", default="offline_rescore.json", help="file name inside results/phase_b/")
    args = ap.parse_args()
    app = os.path.abspath(args.app)
    sys.path.insert(0, app)
    quality = importlib.import_module("quality")
    assert os.path.dirname(os.path.abspath(quality.__file__)) == app, quality.__file__
    from research import EvidenceItem

    cases = [json.loads(l) for l in open(os.path.join(HERE, "evaluation", "quality_cases.jsonl"), encoding="utf-8")]
    per_case, lost_real, before_v, after_v = [], [], Counter(), Counter()
    tot = {"claims": 0, "conflict_before": 0, "conflict_after": 0, "flagged_before": 0, "flagged_after": 0,
           "conflict_instances_before": 0, "conflict_instances_after": 0}
    judged = {"real_yes": 0, "real_no": 0, "real_no_still_flagged": 0, "real_yes_still_flagged": 0}
    for c in cases:
        rec = json.load(open(os.path.join(RES, f"{c['id']}.json"), encoding="utf-8"))
        jp = os.path.join(RES, "judge", f"{c['id']}.json")
        jud = json.load(open(jp, encoding="utf-8")) if os.path.exists(jp) else {}
        jlab = {}
        if jud.get("status") == "ok":
            lab = {k["id"]: k for k in jud["labels"]["conflicts"]}
            for k in jud["conflicts_input"]:
                if k["id"] in lab:
                    jlab[(k["claim"], k["source"])] = lab[k["id"]]["real_conflict"]
        ev = [EvidenceItem(content=r["text"], source=r["source"], source_type=r.get("source_type") or "local",
                           metadata={"chunk_index": r["chunk_index"]}) for r in rec["retrieved"]]
        old = rec["checker"]["draft_before_gate"]["claims"] or []
        claims = [x["claim"] for x in old]
        report = quality.assess_claims(claims, ev) if claims and ev else None
        new = []
        for a in (report.assessments if report else []):
            srcs = [it.source for it in ev if quality.detect_conflict(a.claim, it.content)]
            verdict = "conflict" if a.conflicting_sources else ("supported" if a.supported else "unsupported")
            new.append({"claim": a.claim, "verdict": verdict, "conflict_sources": srcs})
        rows = []
        for o, n in zip(old, new):
            assert o["claim"] == n["claim"]
            before_v[o["verdict"]] += 1
            after_v[n["verdict"]] += 1
            old_srcs = {k["source"] for k in o["conflicts"]}
            tot["conflict_instances_before"] += len(o["conflicts"])
            tot["conflict_instances_after"] += len(n["conflict_sources"])
            for s in old_srcs:
                j = jlab.get((o["claim"], s))
                if j == "yes":
                    judged["real_yes"] += 1
                    if s in n["conflict_sources"]:
                        judged["real_yes_still_flagged"] += 1
                    else:
                        lost_real.append({"case": c["id"], "claim": o["claim"][:200], "source": s})
                elif j == "no":
                    judged["real_no"] += 1
                    judged["real_no_still_flagged"] += s in n["conflict_sources"]
            if o["verdict"] != n["verdict"]:
                rows.append({"claim": o["claim"][:160], "before": o["verdict"], "after": n["verdict"]})
        tot["claims"] += len(old)
        tot["conflict_before"] += sum(1 for o in old if o["verdict"] == "conflict")
        tot["conflict_after"] += sum(1 for n in new if n["verdict"] == "conflict")
        tot["flagged_before"] += sum(1 for o in old if o["verdict"] != "supported")
        tot["flagged_after"] += sum(1 for n in new if n["verdict"] != "supported")
        per_case.append({"id": c["id"], "judged": jud.get("status") == "ok", "changed": rows,
                         "score_before": rec["checker"]["draft_before_gate"]["score"],
                         "score_after": report.overall_grounding_score if report else None})
    out = {"app": app, "totals": tot, "verdicts_before": before_v, "verdicts_after": after_v,
           "judge_conflict_labels": judged, "real_conflicts_lost": lost_real,
           "cases_with_judge": sum(1 for p in per_case if p["judged"]), "per_case": per_case}
    os.makedirs(OUT, exist_ok=True)
    json.dump(out, open(os.path.join(OUT, args.out), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps({k: out[k] for k in ("totals", "verdicts_before", "verdicts_after", "judge_conflict_labels",
                                          "real_conflicts_lost", "cases_with_judge")}, indent=1))
    for p in per_case:
        if p["changed"]:
            print(p["id"], [(r["before"], r["after"]) for r in p["changed"]])


if __name__ == "__main__":
    main()
