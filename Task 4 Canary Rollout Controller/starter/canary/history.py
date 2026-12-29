"""Load the history/ folder for tools/backtest.py.

This first version works, but tools/backtest.py will tell you it is not right yet.
Look at what the loader check reports, look at the raw CSV files, and fix it.
"""
import csv
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Tuple

from .model import GroupWindow, MinuteSample, RouteStats

BUCKET_COLS = ["b25", "b50", "b100", "b200", "b400", "b800", "b1600", "binf"]


@dataclass
class HistoricalRun:
    run_id: str
    release: str
    started_at: str
    plan: List[Tuple[int, int]]          # [(weight percent, minutes), ...]
    expected_changes: List[str]
    samples: List[MinuteSample] = field(default_factory=list)


def load_history(folder):
    folder = Path(folder)
    runs = {}
    with open(folder / "canary_runs.csv", newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            plan = [tuple(int(x) for x in step.split(":")) for step in row["plan"].split("|") if step]
            expected = [x.strip() for x in row["expected_changes"].split(";") if x.strip()]
            runs[row["run_id"]] = HistoricalRun(row["run_id"], row["release"], row["started_at"], plan, expected)

    per_minute = {}
    with open(folder / "canary_metrics.csv", newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            stats = RouteStats(int(row["requests"]), int(row["errors_5xx"]), int(row["errors_4xx"]),
                               [int(row[c]) for c in BUCKET_COLS])
            slot = per_minute.setdefault((row["run_id"], int(row["minute"])), {"baseline": {}, "canary": {}})
            group = slot[row["group"]]
            route = row["route"]
            group[route] = group.get(route, RouteStats()).add(stats)

    for (run_id, minute), groups in sorted(per_minute.items()):
        runs[run_id].samples.append(
            MinuteSample(minute, GroupWindow(groups["baseline"]), GroupWindow(groups["canary"])))
    return list(runs.values())
