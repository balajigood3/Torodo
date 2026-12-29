# Task 4: Canary Rollout Controller — one-page summary

## What the controller decides

At each minute, compare the new canary version with the old baseline over the same minute. The simple requested rule says **STOP** when the canary 5xx error share (`errors_5xx / requests`) is strictly more than twice the baseline share and the canary has at least 200 requests. Otherwise it says GO/continue. The implementation is in `canary/simple_rule.py`; the 40-run replay is `tools/run_simple_rule.py`.

## What the 40-run replay shows

The exact simple rule (2×, 200 canary requests) catches **9/10 bad releases**, but also falsely stops **27/30 good releases**. The reason is that a relative ratio alone is unstable when the baseline error share is zero or very small: a tiny number of canary errors can produce a very large ratio. Lowering the ratio to 1.5× or raising the canary volume floor to 300 did not improve the observed classification. Adding a 0.5 percentage-point absolute uplift reduced false stops to **1/30**, but caught only **5/10** bad releases. Full per-run classifications and first-stop minutes are in `analysis/simple_rule_results.csv`; threshold trade-offs are in `analysis/threshold_comparison.csv`.

## Historical judge and charts

The separate evidence-based judge compares same-route, same-window baseline/canary traffic and requires practical plus statistical significance, sufficient request volume, and material p95 latency degradation. Its historical replay meets the target: **8/10 bad releases caught and 0/30 good releases falsely rolled back**. It misses R30 and R37 because the affected route volumes did not meet the configured evidence gates. See `backtest-output.txt` and `BACKTEST.md`.

`charts/r01-error-rates.png` plots the old and new aggregate 5xx shares for R01 (good release). `charts/r08-error-rates.png` does the same for R08 (bad release; database-lock latency incident). These are separate from the simple stop-rule replay.

## Tests and limits

Three focused unit tests cover a positive stop, insufficient canary volume, and a rate ratio that does not exceed 2×. The full local suite reports **32 tests passing**. The rollout controller had an uninitialised minute counter and sample list; both are now initialised before the rollout loop. The controller catches Ctrl+C and attempts to reset canary weight to zero. A router/network failure during the reset still needs an external router-side dead-man lease; the controller cannot guarantee rollback if the router is unreachable.

The four candidate release runs and the Ctrl+C-at-25% live-platform audit drill have **not** been run. No candidate logs or ship recommendation are claimed. Historical simulation is not a substitute for those local platform rehearsals.
