"""Judge vs human agreement on the hand-labelled sample.

Reads evaluation/results/baseline/human_check.csv (your my_* columns) and
judge_labels_for_human_check.csv, and prints / writes agreement:
overall %, per label value, a confusion table, and every disagreement.
Rows you left blank, and claims the judge has not scored yet, are listed and excluded from the rates.

Usage: python evaluation/compare_labels.py
Output: evaluation/results/baseline/label_agreement.json
"""
import csv
import json
import os
from collections import Counter

RES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results", "baseline")
FIELDS = [("my_supported_by_retrieved", "judge_supported_by_retrieved", {"yes", "partial", "no"}),
          ("my_factually_correct", "judge_factually_correct", {"yes", "no", "unsure"})]


def read(name):
    with open(os.path.join(RES, name), encoding="utf-8-sig", newline="") as f:
        return {r["claim_id"]: r for r in csv.DictReader(f)}


def cohen_kappa(pairs):
    if not pairs:
        return None
    n = len(pairs)
    po = sum(1 for a, b in pairs if a == b) / n
    ca, cb = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / (n * n)
    return round((po - pe) / (1 - pe), 3) if pe < 1 else None


def main():
    human, judge = read("human_check.csv"), read("judge_labels_for_human_check.csv")
    report = {}
    for mine, theirs, allowed in FIELDS:
        pairs, disagreements, unlabelled, invalid, not_judged = [], [], [], [], []
        groups = {}
        for cid, h in human.items():
            hv = (h.get(mine) or "").strip().lower()
            jv = (judge[cid][theirs] or "").strip().lower()
            if not hv:
                unlabelled.append(cid)
                continue
            if hv not in allowed:
                invalid.append({"claim_id": cid, "value": hv})
                continue
            if not jv:  # the judge has not scored this case yet: not a disagreement
                not_judged.append(cid)
                continue
            pairs.append((hv, jv))
            g = groups.setdefault(judge[cid]["checker_verdict"], {"judged": 0, "agree": 0})
            g["judged"] += 1
            g["agree"] += hv == jv
            if hv != jv:
                disagreements.append({"claim_id": cid, "case_id": h["case_id"], "claim": h["claim_text"][:200],
                                      "human": hv, "judge": jv, "judge_note": judge[cid]["judge_note"],
                                      "human_note": h.get("my_notes", "")})
        agree = sum(1 for a, b in pairs if a == b)
        per_value = {}
        for v in sorted(allowed):
            hv_rows = [p for p in pairs if p[0] == v]
            per_value[v] = {"human_count": len(hv_rows), "judge_agrees": sum(1 for a, b in hv_rows if a == b)}
        report[mine.replace("my_", "")] = {
            "labelled": len(pairs), "agree": agree,
            "agreement": f"{agree}/{len(pairs)} = {agree / len(pairs):.0%}" if pairs else "n/a",
            "cohen_kappa": cohen_kappa(pairs),
            "per_human_label": per_value,
            "confusion_human_vs_judge": {f"{a}|{b}": n for (a, b), n in sorted(Counter(pairs).items())},
            "by_checker_verdict": {k: f"{g['agree']}/{g['judged']}" for k, g in sorted(groups.items())},
            "not_judged_yet": not_judged,
            "unlabelled": unlabelled, "invalid_values": invalid, "disagreements": disagreements,
        }
    out = os.path.join(RES, "label_agreement.json")
    json.dump(report, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for k, v in report.items():
        print(f"{k}: agreement {v['agreement']}, kappa {v['cohen_kappa']}, unlabelled {len(v['unlabelled'])}, not judged yet {v['not_judged_yet']}, by checker verdict {v['by_checker_verdict']}")
        for d in v["disagreements"]:
            print(f"   {d['claim_id']} ({d['case_id']}): you={d['human']} judge={d['judge']} | {d['claim'][:90]}")
    print("written", out)


if __name__ == "__main__":
    main()
