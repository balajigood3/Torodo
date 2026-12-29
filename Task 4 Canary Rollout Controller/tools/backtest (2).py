#!/usr/bin/env python3
"""Replay 40 past canary rollouts through your judge.

  python tools/backtest.py [--history history] [--plan plans/plan.json] [--verbose]

1. Loads the history with YOUR canary.history.load_history() and checks the result
   against the raw files (duplicates, route names, missing minutes).
2. For every run, walks through the steps of the plan that was used at the time.
   After every recorded minute it calls YOUR canary.judge.evaluate(ctx, cfg) with a
   StepContext (see canary/model.py). The first "fail" counts as a rollback at that minute.
3. Compares the decisions with what really happened (history/outcomes.csv).

The judge settings come from the "judge" object in the plan file.
Target: catch at least 8 of the 10 bad releases and roll back at most 2 of the 30 good ones.
Exit code: 0 target met, 1 loader check failed, 3 target not met (so CI can go red).
Standard library only.
"""
import argparse
import csv
import importlib
import json
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def raw_totals(history):
    """Requests per run after removing exact duplicate rows (the truth the loader must match)."""
    seen, totals = set(), {}
    with open(history / "canary_metrics.csv", newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        header = next(reader)
        i_run, i_req = header.index("run_id"), header.index("requests")
        for values in reader:
            key = tuple(values)
            if key in seen:
                continue
            seen.add(key)
            totals[values[i_run]] = totals.get(values[i_run], 0) + int(values[i_req])
    return totals


def sanity(runs, history, model):
    problems = []
    with open(history / "canary_runs.csv", newline="", encoding="utf-8") as f:
        expected_ids = [r["run_id"] for r in csv.DictReader(f)]
    ids = [r.run_id for r in runs]
    if sorted(ids) != sorted(expected_ids):
        problems.append(f"expected {len(expected_ids)} runs, the loader returned {len(ids)}")
    truth = raw_totals(history)
    bad_routes = set()
    for run in runs:
        minutes = [s.minute for s in run.samples]
        if minutes != sorted(set(minutes)):
            problems.append(f"{run.run_id}: samples must be sorted by minute with one sample per minute")
        for s in run.samples:
            for group in (s.baseline, s.canary):
                bad_routes |= set(group.routes) - set(model.ROUTES)
        total = sum(s.baseline.total().requests + s.canary.total().requests for s in run.samples)
        want = truth.get(run.run_id, 0)
        if total > want:
            problems.append(f"{run.run_id}: {total - want} more requests than the file really has "
                            f"(are some rows counted twice?)")
        elif total < want:
            problems.append(f"{run.run_id}: {want - total} fewer requests than the file has (rows dropped?)")
        if not isinstance(run.plan, list) or not all(len(step) == 2 for step in run.plan):
            problems.append(f"{run.run_id}: plan must be a list of (weight, minutes) pairs")
    if bad_routes:
        problems.append("route names that are not in model.ROUTES: " + ", ".join(sorted(bad_routes)))
    return problems


def simulate(run, evaluate, model, cfg):
    by_minute = {s.minute: s for s in run.samples}
    last = max(by_minute) if by_minute else -1
    rollout, ends, start = [], [], 0
    for idx, (weight, minutes) in enumerate(run.plan):
        step, verdict = [], None
        for m in range(start, start + minutes):
            if m > last:
                return {"fail": None, "ends": ends}
            if m not in by_minute:
                continue
            step.append(by_minute[m])
            rollout.append(by_minute[m])
            ctx = model.StepContext(run.release, idx, int(weight), m - start + 1, int(minutes),
                                    list(run.expected_changes), list(step), list(rollout))
            verdict = evaluate(ctx, cfg)
            if not isinstance(verdict, model.Verdict):
                raise TypeError("evaluate() must return a canary.model.Verdict")
            if verdict.status == "fail":
                return {"fail": (m, int(weight), verdict.reasons), "ends": ends}
        ends.append(verdict.status if verdict else "no data")
        start += minutes
    return {"fail": None, "ends": ends}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--history", default=str(ROOT / "history"))
    p.add_argument("--plan", default=str(ROOT / "plans" / "plan.json"))
    p.add_argument("--root", default=str(ROOT), help="folder that contains the canary package")
    p.add_argument("--verbose", action="store_true")
    args = p.parse_args(argv)

    sys.path.insert(0, str(Path(args.root).resolve()))
    model = importlib.import_module("canary.model")
    load_history = importlib.import_module("canary.history").load_history
    evaluate = importlib.import_module("canary.judge").evaluate
    history = Path(args.history)
    cfg = json.loads(Path(args.plan).read_text(encoding="utf-8")).get("judge", {})

    runs = load_history(history)
    problems = sanity(runs, history, model)
    if problems:
        print("LOADER CHECK: FAIL - fix canary/history.py before judging anything")
        for line in problems[:15]:
            print("  - " + line)
        if len(problems) > 15:
            print(f"  ... and {len(problems) - 15} more")
        return 1
    print(f"LOADER CHECK: PASS ({len(runs)} runs)")

    with open(history / "outcomes.csv", newline="", encoding="utf-8") as f:
        outcome = {r["run_id"]: r for r in csv.DictReader(f)}

    caught, missed, false_rb, ok_good, detect, waits = [], [], [], [], [], 0
    print(f"\n{'run':<5}{'release':<10}{'label':<6}{'plan':<14}result")
    for run in sorted(runs, key=lambda r: r.run_id):
        label = outcome[run.run_id]["outcome"]
        res = simulate(run, evaluate, model, cfg)
        waits += sum(1 for e in res["ends"] if e == "wait")
        plan = "|".join(f"{w}:{m}" for w, m in run.plan)
        if res["fail"]:
            m, w, reasons = res["fail"]
            text = f"ROLLBACK at minute {m} ({w}%)"
            if label == "bad":
                caught.append(run.run_id)
                detect.append(m)
                text += "  caught"
            else:
                false_rb.append(run.run_id)
                text += "  FALSE ROLLBACK"
            if args.verbose or label == "good":
                text += "  <- " + "; ".join(reasons[:2])
        else:
            text = "no rollback (step ends: " + ", ".join(res["ends"]) + ")"
            if label == "bad":
                missed.append(run.run_id)
                text += "  MISSED: " + outcome[run.run_id]["notes"]
            else:
                ok_good.append(run.run_id)
        print(f"{run.run_id:<5}{run.release:<10}{label:<6}{plan:<14}{text}")

    n_bad = len(caught) + len(missed)
    n_good = len(false_rb) + len(ok_good)
    print()
    print(f"Bad releases caught:        {len(caught)} / {n_bad}"
          + (f"   (median detection minute {statistics.median(detect):g})" if detect else ""))
    print(f"Good releases rolled back:  {len(false_rb)} / {n_good}")
    print(f"Step ends still 'wait':     {waits}")
    met = len(caught) >= 8 and len(false_rb) <= 2
    print(f"TARGET (>= 8 of {n_bad} caught, <= 2 of {n_good} false rollbacks): {'MET' if met else 'NOT MET'}")
    return 0 if met else 3


if __name__ == "__main__":
    sys.exit(main())
