"""Blind draft-vs-final comparison of the 22 judged baseline cases (no model calls).

Writes to results/baseline/:
  blind_compare.md   question, retrieved evidence, Answer A and Answer B (random order per question)
  blind_compare.csv  case_id, my_choice (A / B / same), my_note (left empty)
  blind_key.csv      which answer is the draft (do not open until finished)
The case list is fixed here (the 22 cases judged on 2026-11-29); judge labels are never read.
Refuses to overwrite without --force.

Usage: python evaluation/build_blind_compare.py [--force]
"""
import argparse
import csv
import json
import os
import random
import sys

from build_human_check_view import RES, esc, paragraphs

SEED = 20261130
NOT_JUDGED = {"B05", "B18", "B19", "B20"}
CASES = [c for c in [f"A{i:02d}" for i in range(1, 7)] + [f"B{i:02d}" for i in range(1, 21)] if c not in NOT_JUDGED]
INTRO = """# Blind comparison: Answer A or Answer B?

{n} questions in random order. For each one, decide which answer you would rather a student saw, and enter `A`, `B` or `same` in `blind_compare.csv` (`my_choice`), with an optional `my_note`. Nothing is entered here.

Judge correctness first: is it right, does it answer the question, and is anything it says about the documents false? Use the retrieved evidence and your own knowledge. Some pairs may be identical.

Don't open `blind_key.csv`, `REPORT.md` or the `judge/` folder until you finish. Then run `python evaluation/reveal_blind.py`.
"""


def quote(text):
    return "\n".join("> " + line if line.strip() else ">" for line in text.strip().split("\n"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()
    out = {n: os.path.join(RES, n) for n in ("blind_compare.md", "blind_compare.csv", "blind_key.csv")}
    if os.path.exists(out["blind_compare.csv"]) and not args.force:
        sys.exit("blind_compare.csv already exists (it may contain your choices). Use --force to rebuild it.")
    assert len(CASES) == 22
    rng = random.Random(SEED)
    order = CASES[:]
    rng.shuffle(order)
    md, key = [INTRO.format(n=len(order))], []
    for n, cid in enumerate(order, 1):
        rec = json.load(open(os.path.join(RES, f"{cid}.json"), encoding="utf-8"))
        draft_is = rng.choice("AB")
        draft, final = rec["draft_before_gate"], rec["final_answer"]
        a, b = (draft, final) if draft_is == "A" else (final, draft)
        md += ["---", "", f"## {n}. {cid}", "", f"**Question:** {rec['case']['question']}", "", "### Retrieved evidence", ""]
        for r in rec["retrieved"]:
            md += [f"Chunk {r['order']} from {esc(r['source'])}, chunk {r['chunk_index']}:", "", paragraphs(r["text"]), ""]
        md += ["### Answer A", "", quote(a), "", "### Answer B", "", quote(b), ""]
        key.append([cid, draft_is, "B" if draft_is == "A" else "A"])
    with open(out["blind_compare.md"], "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(md))
    for name, cols, rows in (("blind_compare.csv", ["case_id", "my_choice", "my_note"], [[c, "", ""] for c in order]),
                             ("blind_key.csv", ["case_id", "draft_is", "final_is"], key)):
        with open(out[name], "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow(cols)
            w.writerows(rows)
    print(f"{len(order)} questions written (key not shown)")


if __name__ == "__main__":
    main()
