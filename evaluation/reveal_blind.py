"""Reveal the blind draft-vs-final comparison (run only after blind_compare.csv is filled in).

Reports draft better / final better / same (n/22) from your choices, and the cases where
your choice differs from the judge's answer-level verdicts. The judge gave each answer a
verdict rather than a preference, so its preference is derived: the answer with the better
`correct` label (yes > partial > no); if tied, the one without a wrong fact; otherwise same.
Refuses to reveal while any choice is blank or invalid, unless --partial is given.

Usage: python evaluation/reveal_blind.py [--partial]
Output: evaluation/results/baseline/blind_result.json
"""
import argparse
import csv
import json
import os
import sys
from collections import Counter

RES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results", "baseline")
RANK = {"yes": 2, "partial": 1, "no": 0}


def read(name):
    with open(os.path.join(RES, name), encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def judge_preference(labels):
    d, f = labels["draft_answer"], labels["final_answer"]
    score = [(RANK[x["correct"].strip().lower()], x["contains_wrong_fact"].strip().lower() != "yes") for x in (d, f)]
    return "same" if score[0] == score[1] else ("draft" if score[0] > score[1] else "final")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--partial", action="store_true", help="report on the filled rows only")
    args = ap.parse_args()
    key = {r["case_id"]: r for r in read("blind_key.csv")}
    rows = read("blind_compare.csv")
    if sorted(r["case_id"].strip() for r in rows) != sorted(key):
        sys.exit("blind_compare.csv no longer has the same cases as the key.")
    choice = {r["case_id"].strip(): (r["my_choice"] or "").strip().lower() for r in rows}
    bad = {c: v for c, v in choice.items() if v not in ("a", "b", "same")}
    if bad and not args.partial:
        sys.exit(f"Not revealed: {len(bad)} choice(s) are blank or not A / B / same: {bad}")
    mine, judge, agree, identical, disagreements = Counter(), Counter(), 0, [], []
    for r in rows:
        c = r["case_id"].strip()
        if c in bad:
            continue
        v = choice[c]
        me = "same" if v == "same" else ("draft" if v.upper() == key[c]["draft_is"] else "final")
        rec = json.load(open(os.path.join(RES, f"{c}.json"), encoding="utf-8"))
        if rec["draft_before_gate"].strip() == rec["final_answer"].strip():
            identical.append(c)
        labels = json.load(open(os.path.join(RES, "judge", f"{c}.json"), encoding="utf-8"))["labels"]
        j = judge_preference(labels)
        mine[me] += 1
        judge[j] += 1
        agree += me == j
        if me != j:
            disagreements.append({
                "case": c, "you": me, "judge": j,
                "judge_draft": f"{labels['draft_answer']['correct']}, wrong fact {labels['draft_answer']['contains_wrong_fact']}",
                "judge_final": f"{labels['final_answer']['correct']}, wrong fact {labels['final_answer']['contains_wrong_fact']}",
                "judge_note_final": labels["final_answer"]["note"], "my_note": r["my_note"]})
    n = sum(mine.values())
    fmt = lambda cnt: {k: f"{cnt[k]}/{n}" for k in ("draft", "final", "same")}
    out = {"answered": f"{n}/{len(rows)}", "you_better": fmt(mine), "judge_better_derived": fmt(judge),
           "agreement_with_judge": f"{agree}/{n}", "identical_pairs_included": identical,
           "disagreements": disagreements, "blank_or_invalid": bad}
    with open(os.path.join(RES, "blind_result.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
