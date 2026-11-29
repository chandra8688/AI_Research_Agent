# Phase B plan: fixes, not implemented

Plan only. No app code has changed on `eval/baseline` (`git diff master -- quality.py graph.py tools.py config.py frontend/` is empty). Line numbers refer to master `6378b73`.

Time box: **2 hours in total**, covering code, tests, re-measurement and re-checking the live demo.

Evidence labels: **Confirmed** means read from the code or computed from the run files. **Inference** means my reasoning. **Provisional** means it rests on judge labels for only part of the 26 cases (the judge is paused on Gemini's daily free quota; see REPORT.md).

---

## Ranking

| Rank | Fix | Time | Risk to live demo | Main metric it moves |
|---|---|---|---|---|
| 1 | Limit the negation conflict rule to one evidence sentence | ~40 min | Low | False-conflict rate; "Sources disagree" text in answers |
| 2 | Read retrieval k from config and raise it to 6 (small corpora) | ~35 min | Medium | Retrieval coverage |
| 3 | Show "Your documents don't cover this" when 0 claims are supported (label only) | ~45 min | Low–medium | Status vs correctness; unanswerable behaviour |

**What fits in 2 hours:** #1 and #2 (~75 min), plus ~30 min to re-measure and re-run the two demo questions, with ~15 min to spare. #3 adds ~45 min, which takes the total past 2 hours. Do #3 only if #1 and #2 finish early, and only after #1, because #1 changes which cases end up with 0 supported claims. The bigger version of #3, where the answer itself declines, doesn't fit (see below).

---

## 1. Negation conflict rule: check one sentence, not the whole chunk

**Where (Confirmed):** `quality.py:117-130`, inside `detect_conflict` (`quality.py:100`), called per evidence chunk at `quality.py:164`.

**What's wrong (Confirmed):** the rule searches the *whole chunk* for "does not", "is not", "cannot" or "will not". If the claim lacks that phrase and shares at least 40% of its words with the chunk, it fires. One unrelated sentence in the chunk is enough. In A03 the chunk contains *"the model cannot easily 'forget'…"*, so the exact sentence *"Requires a curated, labeled dataset and significant compute (GPUs)"* is flagged as contradicting a claim that quotes it word for word.

**Evidence:**
- Confirmed, checker side, all 26 cases: across the pre-gate drafts, 39 of 41 conflict instances come from the negation rule and 2 from the numeric rule. 9 cases have at least one negation conflict (A03, A04, A05, B03, B05, B09, B11, B12, B13). Every conflict verdict in those cases comes from negation alone. 5 final answers contain inserted "sources disagree" wording (A05, B05, B11, B13, B15).
- Provisional, judge side, 13 of 26 cases: the judge says 24/24 flagged conflicts are not real conflicts, all from the negation rule.

**Change:** split the evidence into sentences on `.`, `!`, `?` and line breaks, and run the two negation branches on each sentence instead of the whole chunk. Keep the 0.4 threshold and leave the numeric rule unchanged. About 8 lines. Add a regression test based on the A03 sentence pair to `tests/test_regressions.py` (`TestConflictDetection`, around line 490). The existing `tests/test_quality.py::test_6_conflict_detection` ("RAG requires fine-tuning." vs "RAG does not require fine-tuning.") is a single sentence, so it should still pass (Inference; I'll run it to check).

**Expected effect:**
- False-conflict rate should drop sharply. Inference: the A03 pattern would be cleared, but whether every negation false positive is the cross-sentence kind isn't checked yet. This is re-measured **offline**: re-score the recorded pre-gate drafts with the new function, with **0 LLM calls**, against judge labels that already exist.
- Fewer claims shown as conflicts, so fewer gate rewrites and fewer "Sources disagree" insertions. Some answers may move from "Partly verified" to "Matched to sources", but only where no other claim is unsupported.
- Precision of "flagged" goes up (fewer false flags). Recall is unlikely to fall: 0/24 flagged conflicts were real (provisional).

**Time:** ~40 min (15 code, 10 tests, 15 offline re-score and check).
**Risk to the live demo: low.** The change only removes flags. Demo question A01 has 0 conflicts, so it's unaffected (Confirmed from A01.json).

---

## 2. Retrieval k: use the setting, and fetch 6 chunks

**Where (Confirmed):**
- `tools.py:69`: `store.search(query_embedding[0], k=3)` is hard-coded.
- `config.py:31`: `retrieval_final_k: int = 3` exists but isn't used on this path (fusion is off: `config.py:29`, `retrieval_fusion_enabled = False`).

**Evidence (Confirmed):** `evaluation/k_whatif.py` re-runs only the local vector search, with the same embedding model, the same stores and the same tool queries the agent issued, at different k. No LLM calls. At k=3 it reproduces the recorded retrieval for 22/22 answerable cases, so the simulation is faithful. Output is in `k_whatif.txt`.

| k | Answerable cases where every reference passage was retrieved |
|---|---|
| 3 (today) | 16/22 |
| 6 | 20/22 (fixes A02, A04, A05, B15) |
| 10 | 20/22 (no gain over 6) |

B14 and B17 aren't fixed by any k: the agent's search query misses the passage. That would need a query-rewriting fix, which is out of scope here.

Corpus A (the live documents) has only 6 chunks, so k=6 means *every* question sees the whole corpus.

**Change:** `tools.py:69` uses `k=min(settings.retrieval_final_k, store.count())`, and `config.py:31` changes to `6`. About 3 lines. Check `tests/test_retrieval_fusion.py:31`, which sets `retrieval_final_k = 4` and must still pass.

**Expected effect:**
- Retrieval coverage: 16/22 → 20/22 (Confirmed by the simulation).
- Answer quality on A02, A04, A05 and B15 should improve because the passage is now in context (Inference; needs re-running those 4 cases plus the judge, ~4 Gemini calls).
- Cost: about 3 more chunks of prompt per search, roughly 1–1.5k tokens (Inference). The median cost today is $0.0016 per answer, so it stays well under a cent.

**Time:** ~35 min (5 code, 10 tests, 20 to re-run Corpus A's 6 cases plus B15 on Groq and judge the changed ones).
**Risk to the live demo: medium.** For the RAG demo question, the model would now also see the fine-tuning chunks. That could pull in extra claims and turn A01 from "Matched to sources" into "Partly verified" (Inference). **Re-run both demo questions before deploying. If A01 regresses, ship #1 alone.**

---

## 3. "Your documents don't cover this" when nothing is supported

**Where (Confirmed):**
- `graph.py:643-662`, `_build_verification`: status is `verified`, `rewritten` or `flagged`, and `reason` is always `None`.
- `frontend/app.js:543`: anything that isn't verified is titled "Partly verified" or "Check with care".

**Evidence (Confirmed from the verification objects):** all 4 unanswerable questions (A06, B18, B19, B20) end with **0 supported claims**, yet the UI calls them **"Partly verified"**. A rule of "0 supported claims means not covered" would catch 4/4 unanswerable questions plus 1 answerable one (B02, which has only 1 claim). That's 4 right out of 5 flagged, but tuned on these same 26 cases with n=4. Treat it as a hypothesis, not a measured result.

**Change (label-only version):**
- In `_build_verification`, if `claims_checked > 0` and `claims_supported == 0`, set `status = "not_covered"` with a `reason`.
- In `app.js:543`, map that to "Your documents don't cover this" in grey.
- Add a test next to `tests/test_regressions.py:311/342`, which assert the `verified` and `flagged` statuses.
- The answer text isn't changed.

**Expected effect:** the status-vs-correctness cross-tab (metric 11) and unanswerable behaviour (metric 6). Unanswerable questions would stop showing "Partly verified". No effect on claim-level metrics.

**Time:** ~45 min (15 backend, 15 frontend, 15 tests and checks).
**Risk to the live demo: low to medium.** A01 has 2/2 supported, so it's unaffected. The risk is a new UI state on the live site that hasn't been seen on a phone-sized screen yet. **Do it after #1:** today A03 (answerable) has 0/6 supported in the draft, all from false negation conflicts.

**Not in the time box:** making the *answer itself* decline (prompt change at `graph.py:398/432`, or a new branch before the gate at `graph.py:592`). It changes answers on every question, needs a full 26-case re-run plus re-judging (more than Gemini's 20 requests per day free quota), and has the highest risk of false refusals on the live demo.

---

## How to re-measure (after Phase B)

1. Fix #1: re-score the recorded drafts offline with the new `detect_conflict`. Recompute the false-conflict rate against the existing judge labels. 0 LLM calls.
2. Fix #2: re-run the changed cases with `python evaluation/run_baseline.py --only A01,A02,A03,A04,A05,A06,B15` (Groq), then `python evaluation/judge_baseline.py --only <same>` (Gemini, ≤20 per day).
3. Re-run the 2 demo questions on the live documents and compare time and summary line with REPORT.md.
4. Keep the same judge model as the baseline (`gemini-3.7-flash`, temperature 0), or the before/after comparison mixes judges.
