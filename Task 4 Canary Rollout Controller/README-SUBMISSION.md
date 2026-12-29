# Task 4: Canary Rollout Controller

This repository contains the supplied Torodo Task 4 starter kit and the correction artifacts requested in the revision feedback.

## Revision feedback deliverables
- `charts/r01-error-rates.png`: old/new error-share comparison for R01.
- `charts/r08-error-rates.png`: old/new comparison for a bad run (R08).
- `canary/simple_rule.py`: the requested simple stop rule.
- `tools/run_simple_rule.py`: run the rule over the 40 historical runs.
- `analysis/simple_rule_results.csv`: per-run decisions and outcomes.
- `analysis/threshold_comparison.csv`: comparison of three threshold configurations.
- `tests-output.txt`: captured automated test output.
- `SUMMARY.md` and `SIMPLE-RULE-RESULTS.md`: one-page-style explanation and results.

## Reproduce
From this folder, install the packages in `requirements.txt` if present, then run:
```bash
python tools/run_simple_rule.py
python -m unittest discover -s starter/tests -v
```
The supplied starter files are retained under `starter/`; history and platform are unchanged. The correction's simple rule is intentionally kept separate from the starter's full judge/controller implementation.

## Interpretation
The simple threshold rule is a baseline experiment, not a production rollout controller. Review the false rollback rate before using it. Live candidate rollout logs, router audit logs and the Ctrl+C drill are not claimed as completed unless corresponding evidence is present under `runs/`.

## Publishing
This folder is ready to commit to a public GitHub repository. It has not been published by this process. Create a public repository, push these files, and test the URL in an incognito browser before submitting it to Torodo.
