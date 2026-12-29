"""Data model shared by the judge, the controller and tools/backtest.py.

This file is complete. Do not change the class or field names: tools/backtest.py
builds these objects and calls canary.judge.evaluate() with them.
"""
from dataclasses import dataclass, field
from typing import Dict, List

# Upper edges of the latency buckets in milliseconds. The last bucket has no upper edge.
BUCKETS_MS = (25, 50, 100, 200, 400, 800, 1600, float("inf"))

ROUTES = ("/v1/catalogue", "/v1/search", "/v1/playback", "/v1/auth/refresh", "/v1/upload")


@dataclass
class RouteStats:
    """Counts for one route in one group over some time window.

    buckets[i] is the number of requests whose duration was in bucket i, i.e.
    greater than BUCKETS_MS[i-1] and at most BUCKETS_MS[i] (NOT cumulative).
    """
    requests: int = 0
    errors_5xx: int = 0
    errors_4xx: int = 0
    buckets: List[int] = field(default_factory=lambda: [0] * len(BUCKETS_MS))

    def add(self, other: "RouteStats") -> "RouteStats":
        return RouteStats(
            self.requests + other.requests,
            self.errors_5xx + other.errors_5xx,
            self.errors_4xx + other.errors_4xx,
            [a + b for a, b in zip(self.buckets, other.buckets)],
        )


@dataclass
class GroupWindow:
    """All routes of one group (baseline or canary) over some time window."""
    routes: Dict[str, RouteStats] = field(default_factory=dict)

    def route(self, name: str) -> RouteStats:
        return self.routes.get(name, RouteStats())

    def total(self) -> RouteStats:
        out = RouteStats()
        for stats in self.routes.values():
            out = out.add(stats)
        return out

    def add(self, other: "GroupWindow") -> "GroupWindow":
        names = set(self.routes) | set(other.routes)
        return GroupWindow({n: self.route(n).add(other.route(n)) for n in names})


@dataclass
class MinuteSample:
    """One sampling interval (one minute in the history files)."""
    minute: int                 # minutes since the rollout started (0, 1, 2, ...)
    baseline: GroupWindow
    canary: GroupWindow


@dataclass
class StepContext:
    """Everything the judge may look at when it makes a decision."""
    release: str
    step_index: int             # 0 for the first step
    weight: int                 # canary traffic share in percent for this step
    minute_in_step: int         # 1 after the first sample of the step, 2 after the second, ...
    step_minutes_planned: int   # how long the plan says this step lasts
    expected_changes: List[str] # e.g. ["4xx:/v1/upload"] - changes the release notes announce
    samples: List[MinuteSample]          # this step's samples so far, oldest first
    rollout_samples: List[MinuteSample]  # every sample since the rollout started, oldest first

    @staticmethod
    def window(samples: List[MinuteSample]):
        """Sum a list of samples into (baseline GroupWindow, canary GroupWindow)."""
        base, can = GroupWindow(), GroupWindow()
        for s in samples:
            base = base.add(s.baseline)
            can = can.add(s.canary)
        return base, can


@dataclass
class Verdict:
    status: str                 # "pass", "fail" or "wait" (not enough data yet)
    reasons: List[str] = field(default_factory=list)

    def __post_init__(self):
        if self.status not in ("pass", "fail", "wait"):
            raise ValueError(f"Verdict.status must be pass, fail or wait, not {self.status!r}")
