# Task 4: Canary Rollout Controller — submission index

**Title required by Torodo:** Task 4: Canary Rollout Controller

## Core submission files
- `README.md` — commands and project map.
- `SUMMARY.md` — one-page explanation, findings and limitations.
- `SIMPLE-RULE-RESULTS.md` — threshold comparison and error counts.
- `analysis/threshold_comparison.csv` — machine-readable table for four limits.
- `analysis/simple_rule_results.csv` — classification for all 40 historical runs, including first stop minute.
- `analysis/simple-rule-output.txt` — output of the 40-run simple-rule replay.
- `charts/r01-error-rates.png` — baseline and canary lines for R01 (good run).
- `charts/r08-error-rates.png` — baseline and canary lines for R08 (bad run).
- `tests-output.txt` — full test output (32 tests passing).
- `backtest-output.txt` and `BACKTEST.md` — separate advanced judge backtest.

## Source and implementation
- `history/` — original supplied CSV history, retained.
- `canary/simple_rule.py` — simple STOP/GO rule.
- `tools/run_simple_rule.py` — evaluates all 40 runs and writes result tables.
- `canary/controller.py` — rollout controller with the uninitialised sample state/minute counter corrected.
- `tests/test_simple_rule.py` — three small tests for the requested simple rule.
- `tests/test_controller.py` — controller safety and sampled-rollout tests.
- `plans/plan.json` — tuned judge thresholds.

## Reproduce locally
```bash
python -m unittest discover -s tests -t . -v
python tools/run_simple_rule.py
python tools/backtest.py
```

## Evidence boundary
The historical backtest is complete. The four candidate rollouts and the Ctrl+C-at-25% local platform drill are **not** completed in this package. Do not claim candidate run logs, router audit logs or a ship decision until those are performed on fresh local platform instances.
