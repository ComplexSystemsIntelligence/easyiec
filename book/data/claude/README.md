# Claude validation study: measured data

Data behind the book's last chapter, measured on 29 November 2026 in Google Colab
with easyiec 1.0, `claude-haiku-5-5` and `claude-sonnet-5-5` (Anthropic Messages
API, low effort, structured JSON output, images of 224 × 224 pixels).

- `results_compact.json`: output of `tools/claude_validation.py` at scale 1.0
  (V1–V4 and the first hybrid run), SHA-256
  `f90a875d1ef5e2e05b358c236c3a7aece39a4cb204dd5f6d9385b83f7e207899`.
- `extra.json`: supplementary analyses run in the same session from the same
  response cache. It holds V3 split into clear duels and near ties, V3 repeated on
  plausible PID controllers, and the calibrated hybrid for both models with the
  corrected risk policy. The current version of the script computes these
  directly (`V3x`, `V5models`).

Cost at list prices: 440 API calls, US$1.11 (Sonnet 94 %).
`python book/build_claude.py` turns these files into the tables and figures of
the chapter.
