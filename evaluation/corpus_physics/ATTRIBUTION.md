# Physics evaluation corpus: attribution and licence

These three files are **excerpts from Wikipedia articles**, used only for the offline quality evaluation (`evaluation/`). They are **not** part of the deployed app or its Docker image.

| File | Article | Revision | Retrieved | Sections kept |
|---|---|---|---|---|
| `wikipedia_newtons_laws_of_motion.txt` | [Newton's laws of motion](https://en.wikipedia.org/w/index.php?oldid=1383155631) | 1383155631 (2026-11-01) | 2026-11-28 | lead, Prerequisites, Laws, Work and energy |
| `wikipedia_equations_of_motion.txt` | [Equations of motion](https://en.wikipedia.org/w/index.php?oldid=1386956605) | 1386956605 (2026-11-21) | 2026-11-28 | lead, Kinematic equations for one particle |
| `wikipedia_work_physics.txt` | [Work (physics)](https://en.wikipedia.org/w/index.php?oldid=1384705362) | 1384705362 (2026-11-09) | 2026-11-28 | lead, Units, Work and energy, Constraint forces, Work–energy principle |

- **Authors:** Wikipedia contributors. Full author lists are in each article's revision history (linked above).
- **Licence:** [Creative Commons Attribution-ShareAlike 4.0](https://creativecommons.org/licenses/by-sa/4.0/) (CC BY-SA 4.0), as stated on each article page and by the Wikipedia API (`meta=siteinfo&siprop=rightsinfo`). These excerpts are redistributed under the same licence.
- **Terms checked:** Wikimedia's Terms of Use (foundation.wikimedia.org/wiki/Policy:Terms_of_Use) say "Reuse of content that we host is welcome" under the content's licence. On 2026-11-28 they contained no clauses on AI, machine learning or language models.
- **How the text was produced:** plain-text extracts from the MediaWiki API (`prop=extracts&explaintext=1`). Only the sections listed above were kept, and `{\displaystyle …}` wrappers were removed. Formulas are flattened to plain text in the extract (for example ½at² appears as `12at2`); no other wording was changed.

**Why not OpenStax?** OpenStax *College Physics 2e* is licensed CC BY-NC-SA 4.0, and its pages state: "This book may not be used in the training of large language models or otherwise be ingested into large language models or generative AI offerings without OpenStax's prior written permission." Feeding it to this agent's retrieval and LLMs would be that kind of ingestion, so it was not used.
