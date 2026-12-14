# Screenshot / demo checklist (do these yourself; only real captures)

Before capturing: make sure no API key, personal email, or employer/customer-confidential content is visible. Decide whether the app under test may be shown publicly.

| # | Capture | Command | Save as |
|---|---|---|---|
| 1 | Unit tests passing | `pytest tests/unit` (terminal screenshot) | `docs/img/unit-tests.png` |
| 2 | Emulator running the chat during a test | `pytest -m e2e`, screenshot the emulator window | `docs/img/emulator-run.png` |
| 3 | pytest e2e output with summary | same run, terminal | `docs/img/e2e-output.png` |
| 4 | **Most important: shows the LLM judge.** Results CSV opened in a spreadsheet | open `docs/examples/sample_run_2026-11-26_scores.csv` (scores only, real run from 2026-11-26, 4/4 passed; caption it with that date) | `docs/img/results-csv.png` |
| 5 | Recorder session | `python -m src.recorder` | `docs/img/recorder.png` |
| 6 | promptfoo UI (only if it runs for you) | `npx promptfoo@latest eval -j 1` then `npx promptfoo@latest view` | `docs/img/promptfoo.png` |

Then add `![...](docs/img/...)` lines to the README "Screenshots" section.

## 2-minute demo outline
1. 0:00 Problem: LLM chatbots can't be tested with exact-match assertions.
2. 0:20 Show the architecture diagram.
3. 0:35 Run `pytest tests/unit` (fast, offline).
4. 0:55 Start `pytest -m e2e`; show the emulator typing and the bot replying.
5. 1:25 Open the CSV: scores, reasons, pass/fail.
6. 1:45 Show a threshold in `config.yaml` and say what a failure looks like. Close with limitations.


Privacy: the tested app is kept private. Do NOT screenshot `docs/examples/private/`, `data/local/`, `flows/`, the emulator while the app is showing, or `reports/results_*.csv` (they contain the app's text and branding). The emulator-run screenshot (#2) therefore should not be used publicly unless you change your mind about showing the app; use #1, #3-only-if-answers-hidden, and #4.
