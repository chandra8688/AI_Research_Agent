"""Compute baseline metrics from raw run + judge files (no LLM calls).

Reads  evaluation/results/baseline/<id>.json and .../judge/<id>.json
Writes evaluation/results/baseline/metrics.json and human_check.csv

Definitions (also printed in metrics.json["definitions"]):
- Checker verdicts are taken on the DRAFT BEFORE THE GATE (the text the checker decides on).
  flagged = verdict "unsupported" or "conflict"; passed = verdict "supported".
- Judge "supported" = supported_by_retrieved == "yes"; "not supported" = "partial" or "no".
- Retrieval coverage: a reference quote counts as retrieved if some retrieved chunk contains a
  common substring of >= 60% of the quote's length (chunks are 500-char windows, so long quotes
  can straddle two chunks).

Usage: python evaluation/metrics_baseline.py [--price-in USD_PER_M] [--price-out USD_PER_M] [--price-source TEXT]
"""
import argparse
import csv
import json
import os
import random
import statistics
from collections import Counter, defaultdict
from difflib import SequenceMatcher

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(REPO, "evaluation", "results", "baseline")
JUD = os.path.join(RES, "judge")
UI_LABEL = {"verified": "Matched to sources", "rewritten": "Partly verified",
            "flagged": "Check with care", "unverified": "Not verified"}


def rate(n, d):
    return {"n": n, "N": d, "rate": round(n / d, 4) if d else None}


def pct(values, q):
    if not values:
        return None
    s = sorted(values)
    k = (len(s) - 1) * q
    lo, hi = int(k), min(int(k) + 1, len(s) - 1)
    return round(s[lo] + (s[hi] - s[lo]) * (k - lo), 1)


def load():
    cases = [json.loads(l) for l in open(os.path.join(REPO, "evaluation", "quality_cases.jsonl"), encoding="utf-8")]
    out = []
    for c in cases:
        rp = os.path.join(RES, f"{c['id']}.json")
        jp = os.path.join(JUD, f"{c['id']}.json")
        rec = json.load(open(rp, encoding="utf-8")) if os.path.exists(rp) else {"status": "missing"}
        jud = json.load(open(jp, encoding="utf-8")) if os.path.exists(jp) else {"status": "missing"}
        out.append((c, rec, jud))
    return out


def judge_maps(jud):
    by_text, conflicts = {}, {}
    if jud.get("status") != "ok":
        return by_text, conflicts
    labels = {l["id"]: l for l in jud["labels"]["claims"]}
    for c in jud["claims_input"]:
        if c["id"] in labels:
            by_text[c["claim"]] = labels[c["id"]]
    klabels = {k["id"]: k for k in jud["labels"]["conflicts"]}
    for k in jud["conflicts_input"]:
        if k["id"] in klabels:
            conflicts[(k["claim"], k["source"], k["evidence_excerpt"])] = {**k, **klabels[k["id"]]}
    return by_text, conflicts


def covered(quote, chunks):
    q = " ".join(quote.split())
    best = 0
    for ch in chunks:
        t = " ".join(ch.split())
        m = SequenceMatcher(None, q, t, autojunk=False).find_longest_match(0, len(q), 0, len(t))
        best = max(best, m.size)
    return best >= 0.6 * len(q), round(best / len(q), 3) if q else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--price-in", type=float, default=None)
    ap.add_argument("--price-out", type=float, default=None)
    ap.add_argument("--price-source", default="")
    args = ap.parse_args()
    data = load()
    M = {"definitions": __doc__, "cases_total": len(data)}
    M["run_status"] = Counter(r.get("status") for _, r, _ in data)
    M["judge_status"] = Counter(j.get("status") for _, _, j in data)
    M["judge_models"] = Counter(j.get("judge_model") for _, _, j in data if j.get("status") == "ok")
    M["commits"] = Counter(f"eval {r.get('commit')} / app {r.get('app_commit')}" for _, r, _ in data if r.get("status") == "ok")
    ok = [(c, r, j) for c, r, j in data if r.get("status") == "ok" and j.get("status") == "ok"]
    M["cases_scored"] = len(ok)
    ran = [(c, r, j) for c, r, j in data if r.get("status") == "ok"]  # judge-free metrics use every run
    M["cases_run_ok"] = len(ran)

    # ---------- 1. checker vs judge (claim level) ----------
    conf = Counter()
    claim_rows = []
    missing_labels = 0
    for c, r, j in ok:
        labels, _ = judge_maps(j)
        for cl in r["checker"]["draft_before_gate"]["claims"] or []:
            lab = labels.get(cl["claim"])
            if not lab:
                missing_labels += 1
                continue
            conf[(cl["verdict"], lab["supported_by_retrieved"])] += 1
            claim_rows.append({"case": c, "rec": r, "claim": cl, "label": lab})
    flagged = [x for x in claim_rows if x["claim"]["verdict"] in ("unsupported", "conflict")]
    passed = [x for x in claim_rows if x["claim"]["verdict"] == "supported"]
    not_sup = lambda x: x["label"]["supported_by_retrieved"] in ("no", "partial")
    M["claims_scored"] = len(claim_rows)
    M["claims_missing_judge_label"] = missing_labels
    M["confusion_checker_vs_judge_retrieved"] = {f"{a}|judge_{b}": n for (a, b), n in sorted(conf.items())}
    M["false_flag_rate"] = rate(sum(1 for x in flagged if x["label"]["supported_by_retrieved"] == "yes"), len(flagged))
    M["miss_rate"] = rate(sum(1 for x in passed if not_sup(x)), len(passed))
    M["miss_rate_strict_no_only"] = rate(sum(1 for x in passed if x["label"]["supported_by_retrieved"] == "no"), len(passed))
    tp = sum(1 for x in flagged if not_sup(x))
    all_unsup = sum(1 for x in claim_rows if not_sup(x))
    M["flagged_precision"] = rate(tp, len(flagged))
    M["flagged_recall"] = rate(tp, all_unsup)

    # ---------- 2. conflicts ----------
    conf_rows = []
    for c, r, j in ok:
        _, kmap = judge_maps(j)
        for key, k in kmap.items():
            conf_rows.append({"case": c["id"], **k})
    M["conflicts_flagged"] = len(conf_rows)
    M["false_conflict_rate"] = rate(sum(1 for k in conf_rows if k["real_conflict"] == "no"), len(conf_rows))
    by_rule = defaultdict(list)
    for k in conf_rows:
        by_rule[k["rule"]].append(k)
    M["false_conflict_rate_by_rule"] = {rule: rate(sum(1 for k in ks if k["real_conflict"] == "no"), len(ks)) for rule, ks in by_rule.items()}

    # ---------- 3/4. answer level, draft vs final ----------
    per_case = []
    for c, r, j in ok:
        labels, kmap = judge_maps(j)
        def stage(name):
            cls = r["checker"][name]["claims"] or []
            labs = [labels.get(x["claim"]) for x in cls]
            labs = [l for l in labs if l]
            return {"claims": len(cls), "labelled": len(labs),
                    "unsupported": sum(1 for l in labs if l["supported_by_retrieved"] in ("no", "partial")),
                    "unsupported_strict": sum(1 for l in labs if l["supported_by_retrieved"] == "no"),
                    "wrong": sum(1 for l in labs if l["factually_correct"] == "no")}
        d, f = stage("draft_before_gate"), stage("final")
        v = r.get("verification") or {}
        per_case.append({
            "id": c["id"], "corpus": c["corpus"], "type": c["type"], "answerable": c["answerable"],
            "status": v.get("status"), "ui_label": UI_LABEL.get(v.get("status")),
            "gate_ran": r.get("gate") is not None, "sections_rewritten": v.get("sections_rewritten"),
            "draft": d, "final": f,
            "keyword_score_before": v.get("score_before_rewrite"), "keyword_score_after": v.get("score_after_rewrite"),
            "keyword_score_final_recomputed": r["checker"]["final"]["score"],
            "judge_draft": j["labels"]["draft_answer"], "judge_final": j["labels"]["final_answer"],
            "duration_ms": r["duration_ms"], "llm_calls": r["llm_call_count"],
            "tokens": r["tokens"], "conflicts_flagged": sum(1 for k in kmap),
            "false_conflicts": sum(1 for k in kmap.values() if k["real_conflict"] == "no"),
            "citations_final": r["citations"]["final"], "citations_draft": r["citations"]["draft"],
        })
    n = len(per_case)
    M["answers_with_unsupported_claim"] = {
        "draft": rate(sum(1 for p in per_case if p["draft"]["unsupported"] > 0), n),
        "final": rate(sum(1 for p in per_case if p["final"]["unsupported"] > 0), n)}
    M["answers_with_unsupported_claim_strict"] = {
        "draft": rate(sum(1 for p in per_case if p["draft"]["unsupported_strict"] > 0), n),
        "final": rate(sum(1 for p in per_case if p["final"]["unsupported_strict"] > 0), n)}
    M["answers_with_wrong_claim"] = {
        "draft": rate(sum(1 for p in per_case if p["draft"]["wrong"] > 0), n),
        "final": rate(sum(1 for p in per_case if p["final"]["wrong"] > 0), n)}
    M["answers_judged_correct"] = {
        "draft": rate(sum(1 for p in per_case if p["judge_draft"]["correct"] == "yes"), n),
        "final": rate(sum(1 for p in per_case if p["judge_final"]["correct"] == "yes"), n)}
    M["answers_contains_wrong_fact_answer_level"] = {
        "draft": rate(sum(1 for p in per_case if p["judge_draft"]["contains_wrong_fact"] == "yes"), n),
        "final": rate(sum(1 for p in per_case if p["judge_final"]["contains_wrong_fact"] == "yes"), n)}
    rewritten = [p for p in per_case if p["gate_ran"]]
    M["rewrite_effect"] = {
        "answers_where_gate_ran": len(rewritten),
        "unsupported_claims_before_total": sum(p["draft"]["unsupported"] for p in rewritten),
        "unsupported_claims_after_total": sum(p["final"]["unsupported"] for p in rewritten),
        "answers_fewer_unsupported_after": rate(sum(1 for p in rewritten if p["final"]["unsupported"] < p["draft"]["unsupported"]), len(rewritten)),
        "answers_zero_unsupported_after": rate(sum(1 for p in rewritten if p["final"]["unsupported"] == 0), len(rewritten)),
        "keyword_score_before_median": pct([p["keyword_score_before"] for p in rewritten if p["keyword_score_before"] is not None], 0.5),
        "keyword_score_after_median": pct([p["keyword_score_final_recomputed"] for p in rewritten if p["keyword_score_final_recomputed"] is not None], 0.5),
    }

    # ---------- 5. retrieval coverage ----------
    cov = []
    for c, r, j in ran:
        if not c["answerable"] or not c["reference_passages"]:
            continue
        chunks = [x["text"] for x in r["retrieved"]]
        res = [covered(p["quote"], chunks) for p in c["reference_passages"]]
        cov.append({"id": c["id"], "all": all(x[0] for x in res), "any": any(x[0] for x in res),
                    "best_fraction": [x[1] for x in res]})
    M["retrieval_coverage"] = {"all_reference_quotes": rate(sum(1 for x in cov if x["all"]), len(cov)),
                               "any_reference_quote": rate(sum(1 for x in cov if x["any"]), len(cov)),
                               "per_case": cov}

    # ---------- 6. unanswerable ----------
    M["unanswerable"] = [{"id": p["id"], "abstained_final": p["judge_final"]["abstained"],
                          "correct_final": p["judge_final"]["correct"], "ui_label": p["ui_label"],
                          "note": p["judge_final"]["note"]} for p in per_case if not p["answerable"]]

    # ---------- 7. numerical ----------
    num = []
    for c, r, j in ok:
        if c["type"] != "numerical":
            continue
        labels, _ = judge_maps(j)
        p = next(x for x in per_case if x["id"] == c["id"])
        digit_claims = [{"claim": x["claim"][:160], "checker": x["verdict"], "overlap": x["overlap_score"],
                         "judge_retrieved": (labels.get(x["claim"]) or {}).get("supported_by_retrieved"),
                         "judge_correct": (labels.get(x["claim"]) or {}).get("factually_correct")}
                        for x in (r["checker"]["final"]["claims"] or []) if any(ch.isdigit() for ch in x["claim"])]
        num.append({"id": c["id"], "reference": c["reference_answer"], "final_correct": p["judge_final"]["correct"],
                    "final_note": p["judge_final"]["note"], "ui_label": p["ui_label"], "numeric_claims_final": digit_claims})
    M["numerical"] = num

    # ---------- 8. citations ----------
    fc = [x for p in per_case for x in p["citations_final"]]
    dc = [x for p in per_case for x in p["citations_draft"]]
    M["citation_validity"] = {"final": rate(sum(1 for x in fc if x["valid"]), len(fc)),
                              "draft": rate(sum(1 for x in dc if x["valid"]), len(dc))}

    # ---------- 9. latency & calls ----------
    def lat(ps):
        d = [p["duration_ms"] for p in ps]
        return {"n": len(d), "p50": pct(d, 0.5), "p90": pct(d, 0.9), "max": max(d) if d else None}
    runs = [{"id": c["id"], "corpus": c["corpus"], "type": c["type"], "duration_ms": r["duration_ms"],
             "llm_calls": r["llm_call_count"]} for c, r, _ in ran]
    M["latency_ms"] = {"overall": lat(runs),
                       "by_corpus": {k: lat([p for p in runs if p["corpus"] == k]) for k in ("A", "B")},
                       "by_type": {t: lat([p for p in runs if p["type"] == t]) for t in sorted({p["type"] for p in runs})}}
    calls = [p["llm_calls"] for p in runs]
    M["llm_calls_per_answer"] = {"p50": pct(calls, 0.5), "max": max(calls) if calls else None, "total": sum(calls)}
    all_calls = [c for _, r, _ in ran for c in r["llm_calls"]]
    M["llm_calls_by_step"] = Counter(c["step"] for c in all_calls)
    M["llm_call_errors"] = Counter(c.get("error_type") for c in all_calls if not c.get("ok"))
    M["sdk_retries_total"] = sum(len(r.get("sdk_retries") or []) for _, r, _ in ran)
    M["case_level_retry_attempts"] = sum(len(r.get("attempts") or []) - 1 for _, r, _ in ran)
    M["providers_models_used"] = Counter(f"{c['provider']} / {c['model']}" for c in all_calls)

    # ---------- 10. tokens & cost ----------
    tin = [r["tokens"]["prompt_tokens"] for _, r, _ in ran]
    tout = [r["tokens"]["completion_tokens"] for _, r, _ in ran]
    unknown = sum(r["tokens"]["unknown_calls"] for _, r, _ in ran)
    M["tokens_per_answer"] = {"prompt_p50": pct(tin, 0.5), "prompt_max": max(tin), "completion_p50": pct(tout, 0.5),
                              "completion_max": max(tout), "calls_with_unknown_tokens": unknown,
                              "total_prompt": sum(tin), "total_completion": sum(tout)}
    if args.price_in is not None and args.price_out is not None:
        costs = [(a * args.price_in + b * args.price_out) / 1e6 for a, b in zip(tin, tout)]
        M["cost_per_answer_usd"] = {"p50": round(sorted(costs)[len(costs) // 2] if len(costs) % 2 else sum(sorted(costs)[len(costs) // 2 - 1:len(costs) // 2 + 1]) / 2, 6), "max": round(max(costs), 6),
                                    "total_26": round(sum(costs), 6), "price_in_per_M": args.price_in,
                                    "price_out_per_M": args.price_out, "price_source": args.price_source}
    else:
        M["cost_per_answer_usd"] = "Unknown: no published price supplied (see report for method)"

    # ---------- 11. status vs correctness ----------
    xt = Counter((p["ui_label"], p["judge_final"]["correct"]) for p in per_case)
    M["status_vs_judge_correct"] = {f"{a}|{b}": n for (a, b), n in sorted(xt.items(), key=lambda kv: str(kv[0]))}
    M["matched_label_on_wrong_answer"] = [
        {"id": p["id"], "judge_final": p["judge_final"]} for p in per_case
        if p["status"] == "verified" and (p["judge_final"]["correct"] != "yes" or p["judge_final"]["contains_wrong_fact"] == "yes"
                                          or p["final"]["unsupported"] > 0 or p["final"]["wrong"] > 0)]

    # ---------- diagnosis counts ----------
    M["diagnosis_counts"] = {
        "false_flags_judge_supported": M["false_flag_rate"]["n"],
        "false_conflicts_negation": sum(1 for k in conf_rows if k["rule"] == "negation" and k["real_conflict"] == "no"),
        "false_conflicts_numeric": sum(1 for k in conf_rows if k["rule"] == "numeric" and k["real_conflict"] == "no"),
        "claims_in_corpus_but_not_retrieved": sum(1 for x in claim_rows if x["label"]["supported_by_retrieved"] == "no" and x["label"]["supported_by_corpus"] == "yes"),
        "claims_outside_corpus_but_true": sum(1 for x in claim_rows if x["label"]["supported_by_corpus"] == "no" and x["label"]["factually_correct"] == "yes"),
        "claims_factually_wrong_draft": sum(1 for x in claim_rows if x["label"]["factually_correct"] == "no"),
        "unsupported_claims_surviving_rewrite": M["rewrite_effect"]["unsupported_claims_after_total"],
    }
    M["per_case"] = [{k: v for k, v in p.items() if k not in ("citations_final", "citations_draft")} for p in per_case]

    json.dump(M, open(os.path.join(RES, "metrics.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)

    # ---------- judge labels for the blind human-check sample ----------
    # human_check.csv is built once by build_human_check.py (never rewritten here, so your
    # labels are safe). This writes the judge labels and checker verdicts for the same
    # claim_ids into a separate file; claims whose case is not judged yet are marked.
    hc = os.path.join(RES, "human_check.csv")
    if os.path.exists(hc):
        recs = {c["id"]: (r, j) for c, r, j in data}
        hc_missing = []
        with open(hc, encoding="utf-8-sig", newline="") as f:
            hrows = list(csv.DictReader(f))
        with open(os.path.join(RES, "judge_labels_for_human_check.csv"), "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow(["claim_id", "case_id", "checker_verdict", "checker_overlap", "judge_model",
                        "judge_supported_by_retrieved", "judge_supported_by_corpus", "judge_factually_correct",
                        "judge_note"])
            for h in hrows:
                r, j = recs[h["case_id"]]
                # Match on whitespace-normalised text: a spreadsheet save can change line breaks.
                ws = lambda s: " ".join(s.split())
                cl = next((x for x in r["checker"]["draft_before_gate"]["claims"] if ws(x["claim"]) == ws(h["claim_text"])), None)
                if cl is None:
                    raise SystemExit(f"{h['claim_id']}: claim text in human_check.csv no longer matches run {h['case_id']}; "
                                     "restore it from git (labels are matched by claim text).")
                lab = next((v for k, v in judge_maps(j)[0].items() if ws(k) == ws(h["claim_text"])), None)
                if not lab:
                    hc_missing.append(h["claim_id"])
                    lab = {"supported_by_retrieved": "", "supported_by_corpus": "", "factually_correct": "",
                           "note": "NOT JUDGED YET"}
                w.writerow([h["claim_id"], h["case_id"], cl["verdict"], cl["overlap_score"],
                            j.get("judge_model") if lab["note"] != "NOT JUDGED YET" else "",
                            lab["supported_by_retrieved"], lab["supported_by_corpus"], lab["factually_correct"],
                            lab["note"]])
        M["human_check_claims_without_judge_label"] = hc_missing
        json.dump(M, open(os.path.join(RES, "metrics.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
    else:
        print("human_check.csv not found: run evaluation/build_human_check.py first")
    M_short = {k: M[k] for k in ("cases_scored", "claims_scored", "false_flag_rate", "miss_rate", "flagged_precision",
                                 "flagged_recall", "false_conflict_rate", "false_conflict_rate_by_rule")}
    print(json.dumps(M_short, indent=1, default=str))
    print("human_check claims without judge label:", M.get("human_check_claims_without_judge_label"))


if __name__ == "__main__":
    main()
