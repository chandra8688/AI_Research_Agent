# Second judge (OpenRouter): stopped after the one-case test

**Date:** 2026-11-30, 02:43–02:44 IST.

**Goal:** an independent second judge (Nemotron via OpenRouter, free tier) on the 22 cases Gemini judged. Same prompt and JSON schema as `evaluation/judge_baseline.py`.

**What happened:**
1. `nvidia/nemotron-3-super-120b-a12b:free`, the model configured in `.env`, returned HTTP 404: "This model is unavailable for free. The paid version is available now". Nothing was spent.
2. The closest free Nemotron with strict JSON-schema support was `nvidia/nemotron-3.5-super-vl:free`. Tested on A01 only (`A01.json`):
   - The response was valid JSON, but **`claims` was empty** (0 of 2 claim labels).
   - Answer-level labels: draft correct, final correct (same as Gemini).
   - 1,616 prompt tokens, 2,221 completion tokens (2,110 of them reasoning), cost $0.
3. Under the agreed rule ("if the output isn't reliably in the required format, stop; don't fix prompts"), the run **stopped**. The 22-case run was not started, so there are no judge-vs-judge agreement numbers.

**Not tried:** prompt changes, other models such as `nvidia/nemotron-3-ultra-550b-a55b:free` (which lists no structured-output support), and paid models.

The Gemini results in `results/baseline/judge/` were not touched.
