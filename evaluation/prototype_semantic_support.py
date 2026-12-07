"""Prototype: does meaning-based matching recognise support that keyword overlap misses?

No LLM calls. Uses the app's own embedding model (all-MiniLM-L6-v2, via rag.embedder) on
the 164 recorded pre-rewrite draft claims and their retrieved chunks.

Rule tested: a claim is supported if keyword overlap >= 0.35 (current checker) OR its
best cosine similarity with any single evidence sentence is >= tau.

Threshold discipline:
  tune  = claims NOT in the 40-claim hand-label sample, labelled by the AI judge
  test  = the 40 hand-labelled claims, labelled by the user (held out from tuning)
"Supported" = label "yes"; "partial" and "no" count as not supported.

Usage: python evaluation/prototype_semantic_support.py --app <checkout>
Output: evaluation/results/phase_b/semantic_prototype.json
"""
import argparse
import csv
import json
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(HERE, "evaluation", "results", "baseline")


def plain(t):
    t = re.sub(r"\\[a-zA-Z]+", " ", t)
    t = re.sub(r"[*_`|#>{}$\\]", " ", t)
    return " ".join(t.split())


def sentences(chunk):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", chunk) if len(s.strip()) >= 20]


def prf(rows, pred):
    tp = sum(1 for r in rows if pred(r) and r["gold"])
    fp = sum(1 for r in rows if pred(r) and not r["gold"])
    fn = sum(1 for r in rows if not pred(r) and r["gold"])
    tn = len(rows) - tp - fp - fn
    acc = (tp + tn) / len(rows) if rows else 0
    return {"n": len(rows), "tp": tp, "fp": fp, "fn": fn, "tn": tn, "accuracy": round(acc, 3),
            "precision": round(tp / (tp + fp), 3) if tp + fp else None,
            "recall": round(tp / (tp + fn), 3) if tp + fn else None,
            "false_flag_rate": f"{fn}/{tp + fn}" if tp + fn else "0/0"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--app", required=True)
    args = ap.parse_args()
    sys.path.insert(0, os.path.abspath(args.app))
    os.environ.setdefault("HF_HOME", os.path.join(HERE, ".hf_cache"))
    from rag.embedder import _get_model
    model = _get_model()

    cases = [json.loads(l) for l in open(os.path.join(HERE, "evaluation", "quality_cases.jsonl"), encoding="utf-8")]
    human = {(h["case_id"], " ".join(h["claim_text"].split())): h["my_supported_by_retrieved"].strip().lower()
             for h in csv.DictReader(open(os.path.join(RES, "human_check.csv"), encoding="utf-8-sig", newline=""))}
    rows = []
    for c in cases:
        r = json.load(open(os.path.join(RES, f"{c['id']}.json"), encoding="utf-8"))
        j = json.load(open(os.path.join(RES, "judge", f"{c['id']}.json"), encoding="utf-8"))
        lab = {l["id"]: l for l in j["labels"]["claims"]}
        jl = {x["claim"]: lab[x["id"]]["supported_by_retrieved"].strip().lower() for x in j["claims_input"] if x["id"] in lab}
        sents = [s for x in r["retrieved"] for s in sentences(x["text"])]
        if not sents:
            continue
        S = model.encode([plain(s) for s in sents], normalize_embeddings=True)
        for cl in r["checker"]["draft_before_gate"]["claims"] or []:
            e = model.encode([plain(cl["claim"])], normalize_embeddings=True)[0]
            key = (c["id"], " ".join(cl["claim"].split()))
            rows.append({"case": c["id"], "claim": cl["claim"][:120], "keyword_supported": cl["verdict"] != "unsupported",
                         "verdict": cl["verdict"], "cos": float(np.max(S @ e)), "judge": jl.get(cl["claim"]),
                         "human": human.get(key)})
    tune = [dict(r, gold=r["judge"] == "yes") for r in rows if r["human"] is None and r["judge"]]
    test_h = [dict(r, gold=r["human"] == "yes") for r in rows if r["human"]]
    test_j = [dict(r, gold=r["judge"] == "yes") for r in rows if r["human"] and r["judge"]]
    base = lambda r: r["keyword_supported"]
    out = {"claims": len(rows), "tune_size": len(tune), "test_size": len(test_h),
           "baseline_keyword_only": {"tune_judge": prf(tune, base), "test_human": prf(test_h, base)}}
    grid = {}
    for tau in np.arange(0.40, 0.86, 0.025):
        t = round(float(tau), 3)
        rule = lambda r, t=t: r["keyword_supported"] or r["cos"] >= t
        grid[t] = {"tune_judge": prf(tune, rule)}
    # choose tau on the tuning set only: best accuracy, ties -> higher (stricter) tau
    best = max(grid, key=lambda t: (grid[t]["tune_judge"]["accuracy"], t))
    rule = lambda r: r["keyword_supported"] or r["cos"] >= best
    out["chosen_tau_on_tune"] = best
    out["grid_tune_accuracy"] = {t: g["tune_judge"]["accuracy"] for t, g in grid.items()}
    out["with_semantic"] = {"tune_judge": grid[best]["tune_judge"], "test_human": prf(test_h, rule),
                            "test_judge_same_claims": prf(test_j, rule)}
    by = {}
    for lab in ("yes", "partial", "no"):
        v = [r["cos"] for r in rows if r["judge"] == lab]
        by[lab] = {"n": len(v), "median_cos": round(float(np.median(v)), 3) if v else None}
    out["cos_by_judge_label"] = by
    out["test_changes"] = [{"case": r["case"], "claim": r["claim"], "human": r["human"], "cos": round(r["cos"], 3)}
                           for r in test_h if not r["keyword_supported"] and r["cos"] >= best]
    path = os.path.join(HERE, "evaluation", "results", "phase_b", "semantic_prototype.json")
    json.dump(out, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in out.items() if k not in ("grid_tune_accuracy",)}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
