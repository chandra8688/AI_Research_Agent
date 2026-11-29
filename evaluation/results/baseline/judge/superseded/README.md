# Superseded judge outputs (kept for the record, not used by metrics)

Copied 2026-11-29 before re-judging B05–B20 with a single judge model.

- B05, B06, B07: status ok, but judged by **gemini-3.5-flash** (fallback) because
  gemini-3.7-flash / 3.8-flash hit the Gemini free-tier daily quota (20 requests/day).
  Replaced so that every case is judged by the same model (gemini-3.7-flash, temperature 0).
- B08–B20: status error from the first judge run (network drop: "Server disconnected",
  then DNS getaddrinfo failures). They contain no labels.

metrics_baseline.py reads only judge/<id>.json, never this folder.
