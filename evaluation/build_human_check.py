"""Build the BLIND 40-claim hand-label sample (does not need the judge).

Samples from every claim the checker extracted from the draft *before* the
grounding gate, across all 26 baseline runs, stratified round-robin over the
checker's verdicts (conflict / supported / unsupported), seed 20261129.
Shows neither the checker's verdict nor any judge label.

Writes evaluation/results/baseline/human_check.csv. Refuses to overwrite an
existing file (it may hold your labels) unless --force is given.
The matching judge labels are written separately by metrics_baseline.py
(judge_labels_for_human_check.csv), keyed by claim_id.

Usage: python evaluation/build_human_check.py [--force]
"""
import argparse
import csv
import json
import os
import random
import sys
from collections import Counter, defaultdict

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(REPO, "evaluation", "results", "baseline")
OUT = os.path.join(RES, "human_check.csv")
SEED, TARGET = 20261129, 40
COLUMNS = ["claim_id", "case_id", "question", "claim_text", "retrieved_chunks",
           "my_supported_by_retrieved", "my_factually_correct", "my_notes"]


def all_claims():
    cases = [json.loads(l) for l in open(os.path.join(REPO, "evaluation", "quality_cases.jsonl"), encoding="utf-8")]
    rows, skipped = [], []
    for c in cases:
        p = os.path.join(RES, f"{c['id']}.json")
        rec = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}
        if rec.get("status") != "ok":
            skipped.append(c["id"])
            continue
        for cl in rec["checker"]["draft_before_gate"]["claims"] or []:
            rows.append({"case": c, "rec": rec, "claim": cl})
    return rows, skipped


def sample(rows):
    rng = random.Random(SEED)
    strata = defaultdict(list)
    for x in rows:
        strata[x["claim"]["verdict"]].append(x)
    for v in strata.values():
        rng.shuffle(v)
    order, picks, i = sorted(strata), [], 0
    while len(picks) < TARGET and any(strata[k] for k in order):  # round-robin across verdicts
        k = order[i % len(order)]
        if strata[k]:
            picks.append(strata[k].pop())
        i += 1
    rng.shuffle(picks)
    return picks


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()
    if os.path.exists(OUT) and not args.force:
        sys.exit(f"{OUT} already exists (it may contain your labels). Use --force to rebuild it.")
    rows, skipped = all_claims()
    picks = sample(rows)
    with open(OUT, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(COLUMNS)
        for n, x in enumerate(picks, 1):
            chunks = "\n\n".join(f"[CHUNK {r['order']} | {r['source']} | chunk {r['chunk_index']}]\n{r['text']}"
                                 for r in x["rec"]["retrieved"])
            w.writerow([f"H{n:02d}", x["case"]["id"], x["case"]["question"], x["claim"]["claim"], chunks, "", "", ""])
    print(f"pool: {len(rows)} draft claims, by verdict {dict(Counter(x['claim']['verdict'] for x in rows))}")
    print(f"skipped cases (run not ok): {skipped or 'none'}")
    print(f"sample: {len(picks)}, by verdict {dict(Counter(x['claim']['verdict'] for x in picks))}")
    print(f"sample by case: {dict(sorted(Counter(x['case']['id'] for x in picks).items()))}")
    print("written", OUT)


if __name__ == "__main__":
    main()
