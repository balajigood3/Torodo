#!/usr/bin/env python3
"""Run simple stop-rule variants against all 40 historical canary runs."""
import csv
import sys
from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from canary.simple_rule import should_stop
METRICS = ROOT / "history/canary_metrics.csv"
OUTCOMES = ROOT / "history/outcomes.csv"
RESULTS = ROOT / "analysis/simple_rule_results.csv"
COMPARISON = ROOT / "analysis/threshold_comparison.csv"

# The source export contains exact duplicate rows; match the history loader by
# discarding exact duplicate records before aggregating route counters.
seen = set()
minute = defaultdict(lambda: {"baseline": [0, 0], "canary": [0, 0]})
with METRICS.open(newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        signature = tuple(row.values())
        if signature in seen:
            continue
        seen.add(signature)
        cell = minute[(row["run_id"], int(row["minute"]))][row["group"]]
        cell[0] += int(row["errors_5xx"])
        cell[1] += int(row["requests"])

with OUTCOMES.open(newline="", encoding="utf-8") as f:
    actual = {r["run_id"]: r["outcome"] for r in csv.DictReader(f)}

variants = [
    ("A_2x_200", 2.0, 200, 0, 0.0),
    ("B_1_5x_200", 1.5, 200, 0, 0.0),
    ("C_2x_300", 2.0, 300, 0, 0.0),
    ("D_2x_200_plus_0_5pp", 2.0, 200, 0, 0.005),
]
predictions = {}
for name, mult, min_req, min_base, min_delta in variants:
    per_run = {}
    for (run_id, m), groups in sorted(minute.items()):
        be, br = groups["baseline"]
        ce, cr = groups["canary"]
        if br < min_base:
            continue
        if should_stop(ce, cr, be, br, multiplier=mult, min_requests=min_req,
                       min_rate_delta=min_delta):
            per_run.setdefault(run_id, m)
    predictions[name] = per_run

with RESULTS.open("w", newline="", encoding="utf-8") as f:
    fields = ["run_id", "actual_outcome"] + [field for name, *_ in variants
              for field in (f"predicted_{name}", f"first_stop_minute_{name}")]
    w = csv.DictWriter(f, fieldnames=fields); w.writeheader()
    for run_id in sorted(actual):
        row = {"run_id": run_id, "actual_outcome": actual[run_id]}
        for name, *_ in variants:
            row["predicted_" + name] = "stop" if run_id in predictions[name] else "go"
            row["first_stop_minute_" + name] = predictions[name].get(run_id, "")
        w.writerow(row)

with COMPARISON.open("w", newline="", encoding="utf-8") as f:
    fields = ["variant", "ratio_limit", "minimum_canary_requests", "minimum_baseline_requests",
              "minimum_absolute_rate_uplift", "bad_caught", "bad_missed",
              "good_false_rollbacks", "good_correctly_allowed"]
    w = csv.DictWriter(f, fieldnames=fields); w.writeheader()
    for name, mult, min_req, min_base, min_delta in variants:
        pred = predictions[name]
        bad = [r for r, o in actual.items() if o == "bad"]
        good = [r for r, o in actual.items() if o == "good"]
        w.writerow({"variant":name, "ratio_limit":mult, "minimum_canary_requests":min_req,
                    "minimum_baseline_requests":min_base,
                    "minimum_absolute_rate_uplift":min_delta,
                    "bad_caught":sum(r in pred for r in bad),
                    "bad_missed":sum(r not in pred for r in bad),
                    "good_false_rollbacks":sum(r in pred for r in good),
                    "good_correctly_allowed":sum(r not in pred for r in good)})
print(f"Exact duplicate metric rows ignored: {len(seen)} unique rows")
print(f"Runs evaluated: {len(actual)}")
print(f"Per-run results: {RESULTS.relative_to(ROOT)}")
print(f"Threshold comparison: {COMPARISON.relative_to(ROOT)}")
with COMPARISON.open(newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        print(row)
