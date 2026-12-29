# Task 4: Canary Rollout Controller

> **For your certificate you only need the steps in START-HERE.md.** This file describes the full project. It is optional.

**Level:** Capstone · **Time:** about 33 hours · **Field:** DevOps · **Organisation:** Kathavan Audio Pvt Ltd (fictional)

## The situation

Kathavan Audio (fictional) runs an audio stories app in nine Indian languages from Bhubaneswar.
Every week the platform team releases a new version of `kathavan-api` as a **canary**: the
router sends a small share of traffic to the new version, a person watches the graphs, and
then raises the share step by step.

That person is the weak point. Of the last 40 releases, 10 were bad. People caught 5 of them
during the canary. The other 5 reached every user and became incidents.

Debasish, the platform lead, wants a controller that runs the canary by itself: it moves
traffic step by step, compares the canary with the baseline after every sample, rolls back
on a clear failure, and writes down why. Read his request in `ROLLOUT-REQUEST.md` first.

You will not touch any real system. Everything runs on your laptop, on `127.0.0.1`, with a
small practice platform that behaves like Kathavan's router and API.

## What is in this kit

| Path | What it is |
|---|---|
| `ROLLOUT-REQUEST.md` | Debasish's request: what the controller must do, the rules, and the decision he needs. |
| `RELEASE-CANDIDATES.md` | The four 2.16.0 candidates you will roll out, with their release notes. |
| `history/canary_runs.csv` | 40 past canary rollouts: `run_id, release, started_at, plan, expected_changes, operator_notes`. `plan` is `weight:minutes` steps, for example `5:3\|25:5\|50:5`. |
| `history/canary_metrics.csv` | Per-minute numbers from those rollouts, one row per run, minute, group (`baseline` or `canary`) and route: `requests, errors_5xx, errors_4xx` and latency buckets `b25 ... b1600, binf` (requests per bucket, not cumulative). Exported by an old scraper. |
| `history/outcomes.csv` | What really happened: `outcome` (`good` or `bad`), `found_by` (`none`, `canary-human`, `incident`) and notes. When a person rolled back by hand, the metrics stop at that minute. |
| `platform/app.py` | A fake kathavan-api server. Each release behaves a little differently. |
| `platform/router.py` | The weighted router: proxies traffic, exposes Prometheus metrics at `/metrics`, takes weight changes at `/admin/weights`, and writes every weight change to a hash-chained audit log. Read its docstring. |
| `platform/loadgen.py` | Steady synthetic traffic (about 25 requests per second) with the route and client mix in `platform/traffic-profile.json`. |
| `platform/run_local.py` | Starts baseline, canary, router and load generator together and prints `READY`. Ctrl+C stops all four. It refuses to start while ports 8080 to 8082 are still in use by an old platform. |
| `platform/releases.py` | Release behaviour used by `app.py`. The candidates' behaviour is packed on purpose: your judge must find problems in the metrics. Do not read or use it in your code. |
| `starter/canary/` | Your Python package. `model.py` is complete (do not rename anything). `stats.py`, `promparse.py` and `controller.py` have functions marked TODO. `history.py` and `judge.py` work but are not good enough yet. `__main__.py` is the command line. |
| `starter/plans/plan.json` | The rollout plan and the judge settings. |
| `starter/tests/` | 21 unit tests for `stats.py` and `promparse.py`, with metric files produced by the real router in `tests/data/`. |
| `tools/backtest.py` | Replays the 40 past rollouts through your loader and judge and scores the result. |
| `tools/check_run.py` | Checks one live run log against the router's audit log and prints PASS or FAIL. |

## Set up your repository

1. Create a **public** GitHub repository named `kathavan-canary` (or similar).
2. Copy into its root: everything inside `starter/` (so `canary/`, `plans/`, `tests/` and
   `.gitignore` are at the top), plus the folders `history/`, `platform/` and `tools/`, and
   the two files `ROLLOUT-REQUEST.md` and `RELEASE-CANDIDATES.md`.
3. Make your first commit with the files unchanged. Check that `python tools/backtest.py`
   runs (it will report that the loader check fails; that is expected).

You need Python 3.10 or newer and Git. Nothing else. Do not install packages.
Run every command in this brief from the root of your repository. In Windows PowerShell 5,
`>` saves files as UTF-16, which GitHub shows badly: use `| Out-File -Encoding utf8 <file>`
instead of `> <file>` when you save tool output.

## How the pieces talk

```
loadgen --> router :8080 --(100 - w)%--> baseline 2.15.0 :8081
               |      \-------- w% ----> canary  (candidate) :8082
               |
   your controller: GET /metrics every sample, POST /admin/weights {"canary": w}
```

The router's counters only go up. One sample is the difference between two scrapes. If the
router restarts, its counters start again from zero, and `kathavan_router_start_time_seconds`
changes.

## Steps

1. **Read the request and the data.** Read `ROLLOUT-REQUEST.md`. Open the three history
   files. Pick two bad runs and two good runs and look at their numbers minute by minute.
   Write down what you notice.
2. **Finish the helpers.** Write `percentile_from_buckets()` and `proportion_z()` in
   `canary/stats.py`, and `parse_metrics()` and `sample_between()` in `canary/promparse.py`.
   Run `python -m unittest discover -s tests -t . -v` until all 21 tests pass. Do not edit the
   provided tests; add your own in new files.
3. **Fix the history loader.** Run `python tools/backtest.py`. It first checks what your
   `canary/history.py` loaded against the raw files. Find out why the check fails, look at the
   raw CSV files, and fix the loader. Write each data problem you found, with an example row,
   in `BACKTEST.md`.
4. **Measure the naive judge.** With the loader fixed, run the backtest with the starter
   judge and save the output as `backtest-naive.txt`. Explain in `BACKTEST.md` why it rolls
   back almost every good release.
5. **Write a judge you can defend.** Rewrite `canary/judge.py`. It gets a `StepContext` (see
   `canary/model.py`) and returns a `Verdict`: `pass`, `fail` or `wait`. Things to think about:
   the first minutes after a deploy, minutes with very little canary traffic, comparing canary
   and baseline over the same minutes, how sure you must be before you roll back, latency
   when you only have buckets, problems that start in the middle of a step, and changes the
   release notes announce (`expected_changes`). Keep every threshold in `plans/plan.json`
   under `"judge"`. Reach the target: **at least 8 of 10 bad releases caught and at most 2 of
   30 good releases rolled back.** Save the final output as `backtest-output.txt`.
6. **Write the controller.** Implement `run_rollout()` in `canary/controller.py`. The docstring
   lists what it must do and which events it must log. On a `fail` it rolls back at once. If a
   step has no `pass` after `max_extra_samples` extra samples, it rolls back as
   inconclusive. On Ctrl+C or any unexpected error it sets the weight to 0 and logs `abort`.
   Add at least 4 tests of your own (for example the judge on hand-made samples, or the
   controller against a fake router object).
7. **Roll out the four candidates.** For each candidate, in one terminal run
   `python platform/run_local.py --canary 2.16.0-rc1` and wait for `READY`. Within 30 seconds,
   in a second terminal, run
   `python -m canary run --release 2.16.0-rc1 --plan plans/plan.json --log runs/2.16.0-rc1.jsonl`.
   When it ends, stop the platform with Ctrl+C and run
   `python tools/check_run.py runs/2.16.0-rc1.jsonl runs/2.16.0-rc1-router-audit.jsonl > runs/2.16.0-rc1-check.txt`.
   Use a fresh platform for each candidate. A rollout that is promoted takes about 15 minutes;
   a rollback ends sooner.
8. **Prove the fail-safe.** Start one more rollout of rc1 with `--log runs/abort-test.jsonl`
   and `run_local.py --canary 2.16.0-rc1 --audit runs/abort-test-router-audit.jsonl`. When the
   weight is at 25%, press Ctrl+C in the controller's terminal. Check it with `check_run.py`
   and save the output as `runs/abort-test-check.txt`.
9. **Write it up and automate the checks.** Write `ROLLOUT-POLICY.md`, `RUNBOOK.md` and
   `DECISION.md` (see below). Add a GitHub Actions workflow `.github/workflows/check.yml`
   that, on every push, runs the unit tests and `python tools/backtest.py` on Python 3.12. The
   backtest exits with code 3 when the target is not met, so a worse judge turns the run red.

## Run log format

One JSON object per line. Every line has `ts` (ISO 8601 time with timezone) and `event`.
`RunLog.write()` in the starter adds both for you.

| event | fields |
|---|---|
| `start` | `release`, `plan`, `router` |
| `weight` | `step`, `weight` (log it right after the router accepted the change) |
| `check` | `step`, `weight`, `minute_in_step`, `status` (`pass`, `fail`, `wait`), `reasons`, `canary_requests`, `baseline_requests` |
| `rollback` | `step`, `reason` |
| `promote` | `release` |
| `abort` | `step`, `reason` |
| `end` | `outcome`: `promoted`, `rolled_back` or `aborted` |

## What to hand in

One public GitHub repository with:

- `canary/` with your helpers, loader, judge and controller; `plans/plan.json` with your judge settings.
- `tests/` with the 21 provided tests unchanged and at least 4 tests of your own, all passing.
- `backtest-naive.txt` and `backtest-output.txt` (full output of `tools/backtest.py`).
- `BACKTEST.md`: the data problems you found in `history/` (with example rows) and how the
  loader handles each; why the naive judge failed; your final score; and, for every bad
  release your judge misses and every good release it rolls back, the run id and why.
- `runs/`: for each of the four candidates the run log, the router audit log and the
  `check_run.py` output; plus `abort-test.jsonl`, `abort-test-router-audit.jsonl` and
  `abort-test-check.txt`. Do not edit these files by hand: the audit log is hash-chained.
- `ROLLOUT-POLICY.md` (1 to 2 pages): the steps, the sample interval, every judge setting with
  its value and the reason for it, how warm-up, low traffic and expected changes are handled,
  and what the controller cannot catch.
- `RUNBOOK.md`: how to run a rollout, how to stop one safely, the exact command to put all
  traffic back on the baseline by hand, and what to do if the controller crashes (look at the
  router's `--lease` option).
- `DECISION.md` (one page, for Debasish): which candidate to ship and which not, with the run
  log lines that prove it, and what you are still unsure about.
- `.github/workflows/check.yml` with a green run on your final commit.
- `README.md`: what the project is, how to run the tests, the backtest and a rollout.

## Also part of this project: Internship report and slides

Write your internship report (1,200 to 1,800 words) and 6 to 8 slides about all your projects so far. Follow internship_report_guide.md: for each project say what was asked, what you did, the result with real numbers, what went wrong and what you learned. Practise the talk twice, and answer the five viva questions of the guide in writing. Many colleges grade an internship on these three things.

- **Hand in:** internship_report (PDF or .md), slides (PDF) and viva_answers.md, in the same place as the rest of your work
- **Your reviewer checks:** The internship report has a section for each project with real numbers and an honest account of what went wrong, the slides fit a five-minute talk, and the viva answers are in your own words.

## How to submit

Make sure the repository is **public**. Open it in a private browser window to check that the
code, the `runs/` folder and the Actions tab are visible. Paste the repository link (for example
`https://github.com/your-name/kathavan-canary`) into the Task 4 box on your Torodo dashboard. Do
not upload files anywhere else, and do not change the repository after you submit. A person
reviews every submission within 24 hours.

## Acceptance criteria

A reviewer will check these, in about 10 minutes:

1. The latest GitHub Actions run of `check.yml` is green and its log shows the unit tests
   passing and `LOADER CHECK: PASS` and `TARGET ... MET` from the backtest.
2. `backtest-output.txt` shows at least 8 of 10 bad releases caught and at most 2 of 30 good
   releases rolled back, and `canary/judge.py` contains no run ids (`R01` to `R40`), no release
   names and no reference to `releases.py`. Every number the judge uses comes from `cfg`.
3. `runs/` has check outputs for all four candidates and the abort test, each ending in
   `RESULT: PASS`. Each candidate's outcome (`promoted` or `rolled_back`) matches what the
   reviewer's own runs of that candidate show, and the abort test ends `aborted`.
4. In every rolled-back run, the rollback comes straight after the first `check` with status
   `fail` (or, for an inconclusive step, after the last extra check the plan allows), with no
   check after it, and the audit log shows the weight back at 0 within 5 seconds.
5. `BACKTEST.md` names at least three different data problems in `history/` with example
   rows, and explains every missed bad release and every false rollback by run id.
6. `ROLLOUT-POLICY.md` lists every key of the `"judge"` object in `plans/plan.json` with the
   same value and a reason, and says how warm-up and `expected_changes` are handled.
7. `DECISION.md` recommends a candidate and quotes at least one log line per candidate;
   `RUNBOOK.md` contains a working manual rollback command for the router.

## Check yourself before you submit

- If the router restarted in the middle of a rollout, what would your controller do? Have you tested it?
- Your judge rolls back. Could the same numbers appear in a good release on a quiet night? How do you know?
- What happens if you press Ctrl+C while the controller is sleeping between samples? While it is talking to the router?
- Which of your judge settings would you change first if the team doubled the traffic? Why?
- Did you open any file in `runs/` and change it by hand? (You must not.)
- Can a stranger run your rollout by following only your `RUNBOOK.md`?

## Rules of the lab

- Everything runs on `127.0.0.1`. Do not point the router, load generator or controller at any
  other host, and do not run load against websites or services you do not own.
- Standard library Python only. Do not commit large files or virtual environments.
- Reading `platform/releases.py` to decide what your judge should flag defeats the purpose.
  Reviewers check the judge for release names.

Data notice: all data is synthetic and created for Torodo. Kathavan Audio Pvt Ltd, its people,
releases and traffic are fictional.
