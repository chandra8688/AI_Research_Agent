# Phase B: before vs after (judge-free, provisional)

> **Decision, 2026-11-29: ship Fix 1 only.**
> - Fix 1 (the negation rule) is in PR #6, branch `release/fix1`, cherry-picked from `a0171d4`. 161/161 tests pass. It waits for the owner to merge.
> - **Fix 2 (retrieval k=6, `1a84020`) is not shipped and stays unmerged on `fix/phase-b`.** Three reasons:
>   1. The A01 demo regression is unresolved: "Matched to sources" became "Partly verified" in its one after-run.
>   2. Latency rose by about 6 s at the median (13.8 s → 20.0 s on the 20 common cases).
>   3. The repeat runs that would separate k=6 from normal model variation were blocked by Groq's daily token limit.
> - Mentor rule: no live-site changes after today. Fix 2 can only be revisited after the presentation.

- **Before:** master `6378b73`, the Phase A baseline run.
- **After:** `fix/phase-b` at `1a84020`, with fix 1 (negation rule checked per sentence) and fix 2 (k from config, set to 6).
- **Same for both:** harness, 26 cases, stores, generator (Groq `openai/gpt-oss-120b`) and 20-second pause between cases.
- **Scripts:** `evaluation/compare_phase_b.py --common --exclude B15` (table below) and `evaluation/rescore_offline.py` (offline part).

**Coverage of this comparison: 20 of 26 cases.** The after-run hit Groq's free-tier limit of 200,000 tokens per day at B15:
- B16–B20 failed after 3 back-offs. The error recorded was "tokens per day (TPD): Limit 200000, Used 199194".
- B15 completed, but its rewrite call was refused for the same reason, so the app fell back to "Check with care". That reflects the quota, not the fix, so B15 is excluded.
- All six need re-running when the Groq quota frees up. **Not yet done.**

## Offline: same recorded drafts and chunks, new checker (no LLM calls, all 26 cases)

| | Before | After |
|---|---|---|
| Claims marked as conflicts | 33/164 | 10/164 |
| Conflict instances (claim × chunk) | 41 | 11 |
| Claims flagged (not supported) | 112/164 | 89/164 |
| Real conflicts (judge said "yes") that are no longer flagged | – | 0 lost. Provisional: only 10 cases are judged so far, and none of them had a real conflict |

This is the cleanest measure of fix 1, because the answer text is identical before and after.

## Re-run: new answers generated on the fix branch (20 common cases)

| Metric | Before | After |
|---|---|---|
| Claims marked as conflicts (pre-gate draft) | 32/128 (25%) | 14/130 (11%) |
| Negation-rule conflict hits | 39 | 20 |
| Claims flagged, pre-gate draft | 82/128 (64%) | 63/130 (48%) |
| Claims flagged, final answer | 94/132 (71%) | 57/137 (42%) |
| Answers with "sources disagree" text | 4/20 | 6/20 |
| Status: Matched to sources | 3/20 | 4/20 |
| Status: Partly verified | 17/20 | 16/20 |
| Status: Check with care | 0/20 | 0/20 |
| Status: Not verified | 0/20 | 0/20 |
| Retrieval coverage (all reference passages retrieved) | 15/19 (79%) | 18/19 (95%) |
| Latency p50 / p90 | 13.8 s / 39.3 s | 20.0 s / 47.9 s |
| LLM calls per answer, p50 / max | 5 / 7 | 5 / 7 |
| Prompt tokens per answer, p50 | 3,989 | 4,830 |
| Cost per answer, p50 (Groq list price) | $0.00150 | $0.00159 |
| Hidden SDK retries (rate-limit waits) | 36 | 47 |

Status changes:
- Better: A02, B01 and B03 moved from Partly verified to Matched to sources.
- Worse: A01 and B04 moved from Matched to sources to Partly verified.

Costs use $0.15 per M input tokens and $0.60 per M output tokens, from https://console.groq.com/docs/model/openai/gpt-oss-120b (read 2026-11-29).

## Demo candidates (single run each; repeats were blocked by the Groq quota)

| Question | Before | After |
|---|---|---|
| A01 (fastest) | Matched to sources — 2 claims checked, all supported · 1 citation matched to sources · keyword match score 100% · **4.6 s** | Partly verified — 3 claims checked, 2 supported · 1 couldn't be matched to the sources · 1 section rewritten… · keyword match score 67% → 100% after rewrite · **8.1 s** |
| A06 (honest: "not in my documents") | Partly verified — 1 claim checked, 0 supported · … · keyword match score 0% → 100% after rewrite · **27.3 s** | Partly verified — 3 claims checked, 0 supported · … · 1 citation didn't match a retrieved source · keyword match score 0% → 50% after rewrite · **35.7 s** |

In A01's after-run, the extra flagged claim is a generic sentence the model added: "This retrieval-before-generation step is what typically distinguishes RAG from a model that relies only on its internal (parametric) knowledge". Only 4 of its 13 keywords match the documents, below the 35% threshold.

**Inference:** with k=6 the model sees the whole 6-chunk live corpus, and here it wrote a longer answer. One run can't separate that from normal model variation. The planned 3+3 repeat runs were blocked by the quota.

## Reading the numbers

- **Fix 1 works where it was aimed (Confirmed).** Conflicts roughly halve on the new answers and fall from 33 to 10 offline.
- **Two kinds of false positive remain, both same-sentence (Confirmed from the B12/B05 runs):**
  1. Markdown inside the negation. A claim quoting "is \*\*not\*\*" doesn't match "is not", so a verbatim quote is flagged.
  2. Paraphrases. "Experiences no acceleration" is flagged against "does not accelerate".

  Stripping Markdown before matching would be a small follow-up; it isn't done.
- **"Sources disagree" text didn't drop (4 → 6 of 20).** It follows the remaining conflicts (B12, B14), so it shouldn't be counted as fixed.
- **Fix 2 raises retrieval coverage as the what-if predicted (Confirmed): 79% → 95%.** It costs about 840 more prompt tokens per answer at the median and is slower. Part of the slowdown is Groq's 8,000 tokens-per-minute limit: hidden retries went from 36 to 47, so the latency numbers include rate-limit waits.
- **Demo risk is real for fix 2.** A01 lost "Matched to sources" in its one after-run. Don't deploy fix 2 until A01 has been repeated.

## Demo repeat attempt on 2026-11-29: all failed (`phase_b/demo/`)

The A01/A06 ×3 repeat script was stopped at about 12:53, but the stop did not work: the whole script ran to its end (12:54 to 14:29:57, per its log and call times):
- All **12 runs failed** on Groq's tokens-per-day limit (errors show "Used" between 198,966 and 199,947 of 200,000).
- Before failing, **38 calls succeeded and consumed 16,948 tokens** from the quota the live site shares.
- The files are kept as the record. They contain no usable results.

The re-judge loop had the same problem: it was reported as stopped at about 14:52 and ran until 18:46 (Gemini only, no Groq calls). A check at about 14:57 that found nothing running had missed it.

**Lesson:** after stopping a background script, check for leftover shell and `python.exe` processes, and confirm that its log has stopped growing.

## Not done: skipped on 2026-11-30

Decision: skipped. The only other Groq key available belongs to the live site's organization, so it shares the same daily limit. Fix 2 stays unshipped, measured on 20 of 26 cases. What would be needed:

- Re-run B15–B20 on `fix/phase-b`: `python evaluation/run_baseline.py --only B15,B16,B17,B18,B19,B20 --force --out <phase_b/runs>`, run from the worktree.
- Ask A01 and A06 3× each on master and 3× each on `fix/phase-b`, alternating.
- If possible, use a Groq key from a **different Groq organization** than the live site. Groq rate limits apply per organization, so a second key in the same organization shares the 200k-tokens-per-day budget.
