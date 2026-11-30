# Baseline quality evaluation (Phase A) and Phase B outcome

- **Branch:** `eval/baseline`, not merged. The app code under test is master `6378b73`.
- **Run:** 2026-11-29, 26 questions, one run each.
- **Judge:** an independent LLM, gemini-3.7-flash at temperature 0. It has scored **22 of 26** cases so far. **B05, B18, B19 and B20 are not judged yet** (Gemini's free daily quota; see Limits). They are listed as pending everywhere below, never dropped.
- **Correction (30 November):** B05 was in fact judged by gemini-3.7-flash at about 14:56 on 29 November, by a retry loop that kept running after it was reported as stopped. The metrics here were computed before that, so they still cover 22 cases and leave B05 out; wherever this report calls B05 not judged, read "judged, not yet included". B18, B19 and B20 had no judgement.
- **Evidence labels:** **Confirmed** = computed from the run or judge files. **Inference** = my reasoning. **Unknown** = not measured.

---

## Summary for a non-engineer

I asked the research assistant 26 questions about two small sets of documents: the two live documents on RAG and fine-tuning, and three Wikipedia physics articles.

**Its first drafts are good.** The AI judge (gemini-3.7-flash) rated 21 of 22 drafts correct.

**The automatic fact-check and rewrite step then made half of them worse.** After the rewrite only 11 of 22 answers were fully correct, and answers containing a false statement went from 2 to 11. The step is meant to catch statements the documents don't support. But it checks by matching keywords, so:
- It over-flags. The judge puts it at 64 of 98 flagged statements actually supported; in my own blind sample it was 17 of 27. The judge's claim-level labels are unreliable (they match mine 18 of 35 times, kappa 0.04), so don't quote the 64/98 as exact.
- Every "contradiction" it reported was false (63 of 63).

The rewrite then "fixes" correct answers. It invents disagreements between sources, or says the documents don't cover something they do.

**The good news:**
- The "Matched to sources" label never appeared on a wrong answer (3 of 3 correct).
- Citations in drafts were always valid.
- All 4 questions the documents can't answer were answered with an honest "not in my documents".
- Answers cost about **$0.0016** each and take about **16.5 s** at the median.

**What shipped:** one fix, to the false "contradiction" rule, is live (PR #6). The bigger fix, changing how the rewrite step behaves, is the clear next step but is out of scope before the presentation.

---

## Metrics

Claims are the answer drafts *before* the rewrite unless a row says otherwise. "Not supported" means the judge said `partial` or `no` against the retrieved chunks.

| # | Metric | Result | Label |
|---|---|---|---|
| 1 | Checker vs judge, claim level (149 claims, 22 cases) | see confusion matrix below | Confirmed |
| 1a | **False-flag rate**: flagged by the checker but supported by the chunks | **64/98 (65%)** by the judge; 17/27 (63%) by my labels | Judge estimate (see Hand-label check) |
| 1b | **Miss rate**: passed by the checker but not supported | 16/51 (31%); counting only `no`: 5/51 (10%) | Confirmed |
| 1c | Precision of "flagged" | 34/98 (35%) | Confirmed |
| 1d | Recall of "flagged" | 34/50 (68%) | Confirmed |
| 2 | **False-conflict rate** (judge: not a real contradiction) | **63/63 (100%)**: negation rule 61/61, numeric rule 2/2 | Confirmed |
| 3 | Answers with ≥1 not-supported claim, draft → final | 14/22 → 15/22 | Confirmed |
| 3b | Answers with ≥1 factually wrong claim, draft → final | **2/22 → 11/22** | Confirmed |
| 3c | **AI judge:** answers judged correct, draft → final | **21/22 → 11/22** | Confirmed |
| 4 | Did the rewrite help? | **No.** It ran on 19 judged answers. Not-supported claims went from 50 to 77. Fewer after the rewrite in 3/19, none left in 4/19. Median keyword score 0.50 → 0.30 | Confirmed |
| 5 | Retrieval coverage (every reference passage retrieved, k=3) | 16/22 (73%); at least one passage: 18/22 (82%). Misses: A02, A04, A05, B14, B15, B17 | Confirmed |
| 6 | Unanswerable questions (4) | Judged: A06 correct and declines (1/1). B18–B20: the text declines in all 3, judge pending | Confirmed (A06); Inference (B18–B20) |
| 7 | Numerical questions (4), final answer | B14 6 N ✓, B16 19.6 m ✓, B17 10 m/s and 25 m ✓, B15 partial: "Sources disagree on whether…20 J" was added. Draft: 4/4 correct | Confirmed |
| 8 | Citation validity (all 26 cases) | Draft 43/43; final 53/56. All 3 invalid citations were **introduced by the rewrite**: `wikipedia_newtons_of_motion.txt` in B02, B19, B20 | Confirmed |
| 9 | Latency per answer (all 26) | p50 16.5 s, p90 40.9 s, max 49.6 s. Corpus A p50 21.1 s, corpus B p50 16.5 s. By type, p50: concept 9.9 s, single fact 7.9 s, numerical 20.3 s, why 20.5 s, unanswerable 26.9 s, comparison 40.9 s | Confirmed |
| 9b | LLM calls per answer | p50 5, max 7, total 144 (agent 77, reflection 32, rewrite 30, synthesis 5). Hidden SDK rate-limit retries: 59 | Confirmed |
| 10 | Cost per answer | p50 **$0.0016**, max $0.0033, all 26: $0.045. Groq gpt-oss-120b at $0.15/M input and $0.60/M output tokens, from https://console.groq.com/docs/model/openai/gpt-oss-120b (read 2026-11-29). Free tier, so the actual cost is $0 | Confirmed |
| 11 | Status vs correctness (final) | Matched to sources: 3 correct of 3. Partly verified: 8 correct, 7 partial, 4 wrong (19). Check with care / Not verified: 0 | Confirmed |
| 11b | "Matched to sources" on a wrong or unsupported answer | **Never** (0/3: A01, B04, B08 all correct) | Confirmed |

**Checker vs judge (claims in pre-rewrite drafts, 22 cases):**

| Checker said ↓ / judge said → | Supported (yes) | Partial | No |
|---|---|---|---|
| supported | 35 | 11 | 5 |
| unsupported | 42 | 10 | 16 |
| conflict | 22 | 5 | 3 |

---

## Hand-label check (30 November 2026)

**The judge's claim-level labels are unreliable; my labels show the checker over-flags.**

I labelled 40 draft claims (`my_supported_by_retrieved` only) without seeing the judge's labels or the checker's verdicts. 35 of them have a judge label.

| Comparison with the judge | Result |
|---|---|
| Same label (yes / partial / no) | **18/35 (51%), Cohen's kappa 0.04** (about chance) |
| Same, yes vs not yes | 20/35 (57%), kappa 0.07 |
| By checker verdict | conflict 7/12, supported 8/13, unsupported 3/10 |

| My labels only, all 40 claims | Yes | Partial | No |
|---|---|---|---|
| Flagged by the checker (conflict + unsupported), 27 | **17/27 (63%)** | 9/27 | 1/27 |
| Conflict group alone, 14 | 10/14 | 4/14 | 0/14 |
| Unsupported group alone, 13 | 7/13 | 5/13 | 1/13 |

How far this goes:
- Low agreement shows the two sets of labels don't match. By itself it doesn't show which one is wrong: there is one human labeller, no second human and no notes.
- 17/27 is a small stratified sample. Weighted to the real mix of flagged claims (33 conflict, 79 unsupported), it is about 59%.
- **What rests on the judge's claim-level labels:** rows 1 to 1d, 3 and 4 of the metrics table, and cause 2 in the diagnosis. Read those as one LLM judge's estimate.
- **What this did not test:** the judge's answer-level verdicts (21/22 → 11/22). See "My blind comparison" for a separate check that compares the two versions directly.
- **Blindness:** H16 had been quoted in PHASE_B_PLAN.md and PR #6 before labelling (it agrees with the judge). H05 was changed from yes to partial after the comparison with the judge had been shown. The figures above are the first pass; the current file gives 18/35, kappa 0.06, and the same 17/27.

---

## My blind comparison (30 November 2026)

This is separate from the AI judge's 21/22 → 11/22. The AI judge gave each answer a verdict (correct or not). Here I picked which of two answers I'd rather a student saw, without being told which was the draft. One can't be converted into the other.

| My choice | All 22 | 19 pairs that differ | 11 with no giveaway phrase | 7 with no giveaway and not listed as harmed in this report |
|---|---|---|---|---|
| **Draft better** | **17/22** | **17/19** | 9/11 | 5/7 |
| Rewrite better | 1/22 (B14) | 1/19 | 1/11 | 1/7 |
| Same | 4/22 | 1/19 (A06) | 1/11 | 1/7 |

A01, B04 and B08 are identical pairs, because the rewrite never changed them.

**Against the AI judge's answer-level verdicts:** 15/22 the same (12 of the 19 pairs that differ). The judge gave verdicts, not preferences, so its preference is derived: the better `correct` label, then no wrong fact. On that basis it has draft better 11/22, rewrite better 1/22, same 10/22. All 11 of its "draft better" cases are also mine. The 7 differences:

| Case | Me | AI judge (derived) | Judge: draft | Judge: rewrite |
|---|---|---|---|---|
| B01 | draft | rewrite | correct, has a wrong fact | correct |
| B03, B06, B16, B17 | draft | same | correct | correct |
| A02 | draft | same | partial, has a wrong fact | partial, has a wrong fact |
| B14 | rewrite | same | correct | correct |

On the judge's `correct` label alone there are 8 differences: the same 7 plus B13, which the judge calls correct in both versions (with a wrong fact in the rewrite).

**How blind it was:**
- Marked as remembered: none of the 22 notes says so.
- The rewrite gives itself away in 8 pairs, with "sources disagree", "conflicting", "differing" or "disputed" wording that the draft doesn't have: A03, A05, B03, B09, B11, B12, B13, B15. I chose the draft in all 8.
- 11 cases are listed as harmed in this report, which I had read before choosing: A03, A04, A05, B02, B07, B09, B10, B11, B12, B13, B15. I chose the draft in all 11.
- The sheet (14,291 words) was created at 13:30:25 and the completed choices were saved at 13:40:55.
- One person, one pass, 22 cases.

---

## The 5 worst cases

In every one of these, the draft was correct and the rewrite made it worse.

| Case | Claim the checker flagged | What the checker said | What was really true | What the final answer did |
|---|---|---|---|---|
| **B11** (why magnetic force does no work) | "The magnetic force on a charged particle does no work because the force is always **perpendicular** to the particle's instantaneous velocity" | Conflict (negation rule). 7 of its 8 flagged claims were in fact supported | The retrieved text says exactly this | Said the source "contains conflicting statements" and gives no "unambiguous conclusion", then **declined to answer**. Judge: wrong |
| **B12** (book on a table: the reaction force) | "Newton's third law states that whenever one body exerts a force on a second body, the second body exerts an equal-and-opposite force on the first" | Conflict (negation rule) | A direct paraphrase of the retrieved chunk | "The exact identification of the reaction…remains disputed… no consensus." Judge: wrong, an invented controversy |
| **B02** (momentum) | The formula p = m v | Unsupported, 0% keyword match. Formulas can't keyword-match | The formula is stated in the retrieved text | Said the documents don't give a specific formula, and added an invalid citation. Judge: wrong |
| **B15** (work done, 20 J) | W = F·s = F s cos θ | Unsupported, 0% match (6 of 6 flags were in fact supported) | The formula is in chunk 5, and 20 J is correct | Added "**Note:** Sources disagree on whether this scenario definitively results in 20 J". Judge: partial, wrong fact |
| **A05** (live documents: when to choose fine-tuning vs RAG) | A table header row: "\| Situation \| Preferred approach \| Supporting evidence \|" | Unsupported, 0% (6 of 6 flags were in fact supported) | A table header, not a claim at all | Added "**Note:** Sources disagree on the extent to which fine-tuning is preferable…". Judge: partial, "hallucinates nonexistent contradictions" |

---

## Diagnosis: the 3 most common causes of bad outcomes

A "bad outcome" here means the draft was correct but the final answer got worse, or gained a false statement. That happened in **11 of 22 judged cases**: A03, A04, A05, B02, B07, B09, B10, B11, B12, B13, B15. Causes overlap.

1. **False "contradictions" turn into invented disagreement: 8 cases** (A03, A04, A05, B09, B11, B12, B13, B15). Confirmed.
   - The negation rule searched the whole chunk for "not/cannot". One negated sentence anywhere in a chunk made a correct claim a "conflict": 61 of 61 negation conflicts were false.
   - The rewrite then wrote "sources disagree" or "conflicting statements" into the answer.
   - Fix 1 (shipped) narrows the rule to one sentence. Offline, 33 conflict verdicts become 10 out of 164 claims, with **no real conflict lost** (the judge found none among the 30 it labelled). 9 judged-false conflict instances remain: Markdown inside the negation, and paraphrases.

2. **The keyword checker can't recognise support: 14 cases** have at least one correct claim flagged as unsupported (A02, A04, A05, A06, B01, B02, B06, B09, B10, B11, B14, B15, B16, B17). Confirmed.
   - Overall, 64 of 98 flagged claims are supported according to the judge, and 17 of 27 in my own blind sample (see Hand-label check). The 14-case count uses the judge's claim labels.
   - **43 of the flagged claims (in 12 cases) aren't claims at all**: headings, table rows, LaTeX formulas, short fragments. They can never match the chunk text, because the eval corpus stores formulas flattened (e.g. "12at2"). That last point is partly an artefact of the Wikipedia corpus (Inference).

3. **The rewrite step turns "couldn't match" into false statements about the documents: 5 cases.** Confirmed.
   - A04, B02, B10, B11, B12: the final answer says the documents don't contain something they do contain, or declines to answer.
   - It also corrupted 3 citations.
   - Retrieval misses are a minor contributor by comparison: the judge found only 2 claims that were in the corpus but not in the retrieved chunks.

**Inference:** the root problem is the combination, not one rule. A weak keyword check feeds a rewrite step that trusts it. Fixing the checker's rules helps, but the bigger lever is making the rewrite more conservative.

---

## Unanswerable questions (A06, B18, B19, B20)

- All 4 drafts and final answers say the documents don't contain the answer. B18 also explains that the documents use a symbol k with no value; B19 notes G appears only in a formula.
  - Confirmed for A06 by the judge ("correct", "declines").
  - Confirmed from the answer text for B18–B20; judge pending.
- **But the UI shows all 4 as "Partly verified"**, with 0 of 1 or 0 of 3 claims supported. A correct "not in my documents" answer looks like a partial failure (Confirmed).
- B19 and B20 also gained an invalid citation from the rewrite.

---

## Phase B (2-hour time box): plan, what shipped, what didn't

Full plan: `PHASE_B_PLAN.md`. Before/after numbers: `../phase_b/BEFORE_AFTER.md`.

| Rank | Fix | Outcome |
|---|---|---|
| 1 | Negation rule checked one sentence at a time (`quality.py`) | **Shipped**: PR #6, deployed 2026-11-29 (`9efc62c`). 161/161 tests. Offline conflicts 33 → 10 of 164 claims; on re-generated answers 25% → 11% of claims. No real conflict lost (22 judged cases) |
| 2 | Retrieval k from config, k=6 (`tools.py:69`, `config.py:31`) | **Not shipped.** Coverage 79% → 95% (20 common cases), but A01 lost "Matched to sources" in its only after-run, and latency rose about 6 s at the median. Repeat runs were blocked by Groq's daily token limit. Stays on `fix/phase-b` |
| 3 | "Your documents don't cover this" status when 0 claims are supported | Not started (it didn't fit the 2 hours) |

**Recommended next fix, after the presentation:** make the rewrite conservative. Don't rewrite a section because of conflicts alone. Skip headings, table rows and formulas when extracting claims. Never let the rewrite add claims about what the sources say. This targets the 11/22 regression directly (Inference: not measured yet).

---

## Demo picks (the two live documents)

| Role | Question | Result in this eval |
|---|---|---|
| **Fastest** | "According to my local documents, what does RAG do before generating a response?" (A01) | **4.6 s.** *Matched to sources — 2 claims checked, all supported · 1 citation matched to sources · keyword match score 100% · 4.6 s* |
| **Honest** | "According to my local documents, who invented RAG and in which year?" (A06) | **27.3 s.** Correctly says the documents don't say. *Partly verified — 1 claim checked, 0 supported · 1 couldn't be matched to the sources · 1 section rewritten to remove or soften them · 2 citations matched to sources · keyword match score 0% → 100% after rewrite · 27.3 s* |

Notes:
- Each result is from one run. Fix 1 doesn't affect A01, which has 0 conflicts (Inference from the code path).
- On the live site, the first request after idle adds a cold start: about 26 s was measured today.
- For A06, be ready to explain that "Partly verified" here means the assistant correctly declined.

---

## Limits of this evaluation

- **Small sample:** n = 26 questions, one run each, so model variation is not measured. **4 cases are not judged yet** (B05 failed on Gemini "high demand" errors; B18–B20 hit the free daily quota). They're to be judged after the quota resets.
- **The judge is one LLM** (gemini-3.7-flash, temperature 0). It sees the reference answer and the full corpus.
  - Its first pass lost 22 cases to a network drop and was re-run.
  - B05–B07 were first judged by a fallback model; those results are archived in `judge/superseded/` and re-judged with the same model as the rest.
  - The 40-claim human check is labelled (`my_supported_by_retrieved` only). It matches the judge on 18 of 35 claims (kappa 0.04), so the judge's claim-level labels are unreliable (see Hand-label check). 5 claims are not in the comparison (H06, H12, H21, H34, H36): B05's two (H06, H12) had been judged but not included, the other three had no judgement.
- **Corpus B is not deployed.** Three Wikipedia excerpts (CC BY-SA 4.0) stand in for textbook content; OpenStax was rejected on licence grounds. Their formulas are flattened text, which inflates false flags on formulas.
- **Forced phrasing:** every question starts "According to my … documents" so that it reaches local search.
- **Free tier everywhere:**
  - Groq's 8,000 tokens per minute caused 59 hidden retries, which are included in the latency numbers.
  - Groq's 200,000 tokens per day and Gemini's 20 requests per day shaped the schedule.
  - The live site shares the Groq key used here.
- **A01's smoke-test run is reused** as its official run (same code and question).
- **Not measured (Unknown):** real users' questions, longer documents, other generator models, and answer quality beyond the judge's rubric.

## Files

| File or folder | What it is |
|---|---|
| `evaluation/quality_cases.jsonl` | The 26 frozen cases |
| `results/baseline/<id>.json` | Raw runs |
| `judge/<id>.json` | Judge prompts and responses |
| `metrics.json` | All computed metrics |
| `human_check.csv`, `judge_labels_for_human_check.csv`, `LABELLING.md` | Hand-label kit; compare with `evaluation/compare_labels.py` |
| `k_whatif.txt` | Retrieval what-if at k = 3, 6, 10 |
| `../phase_b/` | Phase B re-runs, offline re-score and before/after |
