# Task 4: Canary Rollout Controller

This repository includes the historical data, charts for R01 and bad run R08, a simple minute-by-minute stop rule replayed across all 40 releases, an evidence-based historical judge, and a fail-safe local rollout controller.

## Run the work

```bash
python -m unittest discover -s tests -t . -v
python tools/run_simple_rule.py
python tools/backtest.py
```

Expected results:
- Unit tests: 32 tests pass.
- Simple rule, 2× error share and at least 200 canary requests: 9/10 bad caught, 27/30 good false rollbacks.
- Evidence-based judge: 8/10 bad caught, 0/30 good false rollbacks.

## Review files

- `SUMMARY.md` — one-page task summary.
- `charts/r01-error-rates.png` — good release R01, baseline and canary 5xx shares.
- `charts/r08-error-rates.png` — bad release R08, baseline and canary 5xx shares.
- `analysis/threshold_comparison.csv` — four threshold configurations and their mistakes.
- `analysis/simple_rule_results.csv` — per-run actual outcome, predicted action and first stop minute.
- `analysis/simple-rule-output.txt` — command output for the simple rule replay.
- `tests-output.txt` — complete unit-test output.
- `backtest-output.txt` and `BACKTEST.md` — evidence-based judge replay and analysis.
- `canary/controller.py` — rollout controller; initializes per-rollout sample state and minute counter.
- `plans/plan.json` — version-controlled judge thresholds.
- `ROLLOUT-POLICY.md`, `RUNBOOK.md`, `DECISION.md` — operational rules and limitations.

## Simple stop rule

`canary/simple_rule.py` returns STOP when:
1. Canary requests in the minute are at least the configured minimum (200 in the requested rule).
2. Canary 5xx share is strictly greater than the configured multiple of baseline 5xx share.

The default replay uses all routes aggregated per run/minute, after discarding exact duplicate metric rows. It evaluates each minute and stops a run at its first triggering minute. The simple relative rule catches many bad runs but is too noisy on low/near-zero baseline error rates. The absolute-uplift variant shows the trade-off; see the CSV comparison.

## Run the local rollout platform

Start the local router and wait for READY:
```bash
python platform/run_local.py --canary 2.16.0-rc1 --audit runs/rc1-router-audit.jsonl
```

In another terminal:
```bash
python -m canary run --release 2.16.0-rc1 --plan plans/plan.json --log runs/rc1.jsonl
python tools/check_run.py runs/rc1.jsonl runs/rc1-router-audit.jsonl
```

Run each candidate on a fresh local platform. The four candidate runs and Ctrl+C-at-25% audit drill are not included as completed evidence. Do not make a ship decision until those rehearsals and checks are complete.

## Safety note

The controller catches Ctrl+C and attempts to set canary weight to zero. If the controller host or network fails while the router is unreachable, a router-side lease/dead-man reset is needed. Only use the included local practice platform; never point the scripts or emergency command at a production router.
