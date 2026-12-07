# Post-eval improvements (branch `fix/post-eval`, 7 December 2026)

These build on the live version (master `729a8ce`: Fix 1 plus flag-only mode).

- **Branch:** 5 commits, 177/177 tests. Not merged, not deployed.
- **No model calls:** every number below comes from re-running the checker on the 26 recorded baseline drafts (`evaluation/rescore_drafts.py`) and from the existing AI-judge labels.
- **Not yet measured:** how the changes behave on new answers from the live model.

## What changed

| Change | Why (evidence) |
|---|---|
| Negation rule ignores Markdown; a negative claim doesn't "contradict" a negative sentence | B12's "is \*\*not\*\*" and B05's "no acceleration" vs "does not accelerate" were false conflicts (judge: 70/70 conflicts false) |
| Headings, table headers, formula-only lines and fragments aren't graded | 43 flagged "claims" in 12 cases weren't claims |
| A long sentence ending in ":" is a claim | B02's only real claim was dropped as a "heading" |
| Zero checkable claims → "Not verified", never "Matched … all supported" | A bug introduced by the line above and caught by the offline re-run |
| Honest "not in your documents" statements are reported separately; nothing else to grade → "Your documents don't cover this" | All 4 correct declines showed "Partly verified, 0 supported" and triggered an extra revision call |
| The UI lists which statements weren't matched | Flag-only said "unmatched claims shown" but never showed which |
| Formulas rendered with KaTeX | Answers showed raw `\text{kg}` |
| Confidence reports the real best overlap; k read from config (default 3); fallback docs corrected | Wrong numbers or docs |

## Effect on the 26 recorded drafts (flag-only status, what users see)

| | master (live) | fix/post-eval |
|---|---|---|
| Matched to sources | 4 | **5** (+B02) |
| Partly matched | 17 | 17 |
| Not matched to sources | 5 | **0** |
| Your documents don't cover this | – | **4** (A06, B18, B19, B20; all judge-confirmed correct) |
| Claims flagged | 80/164 | **50/132** |
| Conflicts | 10 | **7** |
| Wrong answers shown as "Matched" | 0 | 0 |
| Judge-confirmed real conflicts lost | – | 0 (26 cases) |

**Still weak:** 17 of 26 answers show "Partly matched", even though the judge rated 25 of 26 drafts correct. The keyword checker misses paraphrased support.

## Tried and not shipped: meaning-based matching (`prototype_semantic_support.py`)

**Idea:** count a claim as supported if keyword overlap is at least 0.35 **or** its embedding similarity to some evidence sentence is at least τ. It uses the app's own model, `all-MiniLM-L6-v2`.

**Method:** τ was chosen on the 124 claims outside the hand-label sample (judge labels), then tested on the 40 hand-labelled claims (your labels).

**Result** (`semantic_prototype.json`), held-out test on your 40 labels:
- **False flags** went down, from 7/27 to 3/27.
- **Unsupported claims let through** went up, from 7/13 to 11/13.
- **Accuracy** stayed the same, 0.65 → 0.65.

**Why:** the similarity scores barely separate "yes" (median 0.64) from "partial" (0.64), and only weakly from "no" (0.51). With this model the checker would just approve almost everything.

**Next candidate:** an entailment (NLI) cross-encoder. It isn't tried yet because it needs a new model download and may not fit the free Render instance's memory.
