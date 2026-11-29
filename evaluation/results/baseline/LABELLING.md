# Labelling guide for `human_check.csv`

1. **my_supported_by_retrieved**: judge each claim ONLY against the text in its `retrieved_chunks` cell. Ignore your own knowledge and the rest of the documents.
2. **yes** = the chunks say it or directly imply it (different wording is fine). **partial** = part of the claim is backed by the chunks, but a meaningful part is not (an extra number, name, reason or condition). **no** = the chunks don't back it.
3. **my_factually_correct**: now use your own knowledge. **yes** = true, **no** = contains an error, **unsure** = you can't tell.
4. **my_notes**: optional, one short reason, especially for "partial" or "unsure".
5. Don't open `judge_labels_for_human_check.csv` until you've finished. Then run `python evaluation/compare_labels.py` to get judge–human agreement.

---

**What the file contains:** 40 claims sampled at random (seed 20261129, `evaluation/build_human_check.py`) from all 164 claims the checker extracted from the 26 answer drafts *before* the grounding gate rewrote them. The draw is stratified across the checker's three verdicts: 14 conflict, 13 supported, 13 unsupported (the full pool is 33 / 52 / 79). They come from 20 of the 26 cases. Neither the checker's verdict nor the judge's labels are shown, so they can't influence you. The sample doesn't depend on the judge, so you can label it now. `metrics_baseline.py` never rewrites this file, and `build_human_check.py` refuses to overwrite it without `--force`.
