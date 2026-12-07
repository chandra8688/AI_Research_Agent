"""What flag-only mode would show for each recorded answer, under a given app version.

No model calls. For every baseline run, re-runs the checker of the app at --app on the
recorded pre-rewrite draft (in flag-only mode that draft is exactly what users see) and
the recorded evidence: claim extraction, claim assessment, citation check, then the same
status rule as graph._build_verification with the rewrite switched off.

Also reports, where labels exist: how the shown status lines up with the AI judge's
draft verdict, and which hand-labelled claims (human_check.csv) the version no longer
treats as claims. Judge labels are read only for those two summaries.

Usage: python evaluation/rescore_drafts.py --app <checkout> [--app <other checkout> ...]
Output: evaluation/results/phase_b/rescore_drafts.json
"""
import argparse
import csv
import importlib
import json
import os
import re
import sys
from collections import Counter

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(HERE, "evaluation", "results", "baseline")
OUT = os.path.join(HERE, "evaluation", "results", "phase_b", "rescore_drafts.json")
THRESHOLD = 0.70  # config.grounding_threshold on master
LABEL = {"verified": "Matched to sources", "partly": "Partly matched", "none": "Not matched to sources",
         "no_claims": "Not verified (nothing checkable)", "not_covered": "Your documents don't cover this"}


def load_app(path):
    for name in ("quality", "research"):
        sys.modules.pop(name, None)
    sys.path.insert(0, path)
    try:
        quality = importlib.import_module("quality")
        research = importlib.import_module("research")
    finally:
        sys.path.remove(path)
    assert os.path.dirname(os.path.abspath(quality.__file__)) == path, quality.__file__
    return quality, research


def score(app_path, cases):
    quality, research = load_app(app_path)
    rows = {}
    for c in cases:
        rec = json.load(open(os.path.join(RES, f"{c['id']}.json"), encoding="utf-8"))
        ev = [research.EvidenceItem(content=r["text"], source=r["source"], source_type=r.get("source_type") or "local",
                                    metadata={"chunk_index": r["chunk_index"]}) for r in rec["retrieved"]]
        draft = rec["draft_before_gate"]
        claims = quality.extract_claims(draft)
        notes = []
        if hasattr(quality, "split_meta_statements"):  # statements about the sources are not graded
            claims, notes = quality.split_meta_statements(claims)
        rep = quality.assess_claims(claims, ev)
        invalid = quality.validate_citations(draft, ev)
        flagged = len(rep.unsupported_claims)
        clean = (not flagged and not rep.conflicts_detected and not invalid
                 and rep.overall_grounding_score >= THRESHOLD)
        supported = len(rep.assessments) - flagged
        status = "verified" if clean else ("partly" if supported > 0 else "none")
        if not rep.assessments and hasattr(quality, "_is_claim_like"):
            status = "not_covered" if notes else "no_claims"  # fix/post-eval rules for zero graded claims
        conflict_claims = sum(1 for a in rep.assessments if a.conflicting_sources)
        rows[c["id"]] = {"claims": claims, "checked": len(rep.assessments), "supported": supported,
                         "flagged": flagged, "conflict_claims": conflict_claims, "invalid_citations": len(invalid),
                         "status": LABEL[status]}
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--app", action="append", required=True, help="app checkout; give two to compare")
    args = ap.parse_args()
    cases = [json.loads(l) for l in open(os.path.join(HERE, "evaluation", "quality_cases.jsonl"), encoding="utf-8")]
    judge = {}
    for c in cases:
        p = os.path.join(RES, "judge", f"{c['id']}.json")
        j = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}
        if j.get("status") == "ok":
            judge[c["id"]] = j["labels"]["draft_answer"]["correct"].strip().lower()
    human = list(csv.DictReader(open(os.path.join(RES, "human_check.csv"), encoding="utf-8-sig", newline="")))
    out = {"note": "flag-only status of the recorded pre-rewrite drafts; no model calls", "versions": {}}
    for app in args.app:
        app = os.path.abspath(app)
        rows = score(app, cases)
        tot = lambda k: sum(r[k] for r in rows.values())
        status = Counter(r["status"] for r in rows.values())
        correct = [cid for cid, v in judge.items() if v == "yes"]
        matched_correct = sum(rows[c]["status"] == LABEL["verified"] for c in correct)
        matched_wrong = [c for c, v in judge.items() if v != "yes" and rows[c]["status"] == LABEL["verified"]]
        all_claims = {(cid, " ".join(x.split())) for cid, r in rows.items() for x in r["claims"]}
        dropped = Counter(h["my_supported_by_retrieved"].strip().lower() for h in human
                          if (h["case_id"], " ".join(h["claim_text"].split())) not in all_claims)
        out["versions"][app] = {
            "claims_checked": tot("checked"), "claims_flagged": f"{tot('flagged')}/{tot('checked')}",
            "claims_marked_conflict": f"{tot('conflict_claims')}/{tot('checked')}",
            "status_mix_26": {k: f"{status.get(k, 0)}/26" for k in LABEL.values() if status.get(k)},
            "hand_labelled_claims_no_longer_extracted": [(h["claim_id"], h["claim_text"][:90]) for h in human
                if (h["case_id"], " ".join(h["claim_text"].split())) not in all_claims],
            "judge_correct_drafts_shown_matched": f"{matched_correct}/{len(correct)}",
            "matched_on_draft_judge_did_not_rate_correct": matched_wrong,
            "hand_labelled_claims_no_longer_extracted_by_my_label": dict(dropped),
            "per_case": {cid: {k: v for k, v in r.items() if k != "claims"} for cid, r in rows.items()},
        }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for app, v in out["versions"].items():
        print(f"== {app}")
        for k, val in v.items():
            if k != "per_case":
                print(f"   {k}: {val}")
    a, b = list(out["versions"].values())[:2] if len(out["versions"]) > 1 else (None, None)
    if a:
        for cid in a["per_case"]:
            x, y = a["per_case"][cid], b["per_case"][cid]
            if x["status"] != y["status"]:
                print(f"   {cid}: {x['status']} ({x['supported']}/{x['checked']}) -> {y['status']} ({y['supported']}/{y['checked']})")


if __name__ == "__main__":
    main()
