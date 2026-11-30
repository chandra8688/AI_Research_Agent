"""Reader-friendly, still BLIND copy of human_check.csv.

Reads ONLY results/baseline/human_check.csv (claim_id, case_id, question, claim_text,
retrieved_chunks) and writes human_check_view.md. Never reads the my_* columns, the
checker's verdicts or the judge's labels. Markdown characters are escaped so nothing in
the text renders as emphasis; the only bold text is the claim itself.

Usage: python evaluation/build_human_check_view.py
"""
import csv
import os
import re

RES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results", "baseline")
HEADER = re.compile(r"\[CHUNK (\d+) \| (.*?) \| chunk (.*?)\]\n")


def esc(text):
    """Escape Markdown and HTML so the text shows literally, with no accidental formatting."""
    text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return re.sub(r"([\\`*_{}\[\]()#+\-.!|~$=^])", r"\\\1", text)


def paragraphs(text):
    """Blank line = new paragraph; a single line break is kept as a line break."""
    out = []
    for para in re.split(r"\n\s*\n", text.strip()):
        lines = [esc(line.strip()) for line in para.split("\n") if line.strip()]
        if lines:
            out.append("<br>\n".join(lines))
    return "\n\n".join(out)


def main():
    with open(os.path.join(RES, "human_check.csv"), encoding="utf-8-sig", newline="") as f:
        rows = [{k: r[k] for k in ("claim_id", "case_id", "question", "claim_text", "retrieved_chunks")}
                for r in csv.DictReader(f)]
    md = ["# Claims to label (reading copy)", "",
          f"{len(rows)} claims, in the same order as `human_check.csv`. Enter your labels in `human_check.csv`, not here. "
          "See `LABELLING.md` for the rules.", "",
          "The claim's own `**` bold markers are left out because the whole claim is bold; formulas are shown as raw text. "
          "Chunks are cut every 500 characters, so they can start or end mid-word.", ""]
    for r in rows:
        claim = "<br>\n".join(esc(line.strip()) for line in r["claim_text"].replace("**", "").split("\n") if line.strip())
        md += ["---", "", f"## {r['claim_id']} ({r['case_id']})", "", "Question:", "", esc(r["question"]), "",
               "Claim:", "", f"<strong>{claim}</strong>", "", "Retrieved chunks:", ""]
        parts = HEADER.split(r["retrieved_chunks"])
        for n, source, idx, text in zip(parts[1::4], parts[2::4], parts[3::4], parts[4::4]):
            md += [f"Chunk {n} from {esc(source)}, chunk {idx}:", "", paragraphs(text), ""]
    out = os.path.join(RES, "human_check_view.md")
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(md))
    print("written", out, "|", len(rows), "claims")


if __name__ == "__main__":
    main()
