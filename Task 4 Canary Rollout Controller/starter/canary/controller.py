"""The rollout controller: moves traffic to the canary step by step, asks the judge,
and promotes or rolls back. RouterClient and RunLog are complete. You write run_rollout().
"""
import json
import urllib.request
from datetime import datetime, timezone

from .judge import evaluate  # noqa: F401
from .model import StepContext  # noqa: F401
from .promparse import CounterReset, parse_metrics, sample_between  # noqa: F401


class RouterClient:
    """Talks to platform/router.py."""

    def __init__(self, base_url, timeout=10):
        self.base = base_url.rstrip("/")
        self.timeout = timeout

    def _call(self, method, path, payload=None):
        data = json.dumps(payload).encode("utf-8") if payload is not None else None
        req = urllib.request.Request(self.base + path, data=data, method=method,
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=self.timeout) as resp:
            return resp.read().decode("utf-8")

    def get_weight(self):
        return json.loads(self._call("GET", "/admin/weights"))["canary"]

    def set_weight(self, weight):
        return json.loads(self._call("POST", "/admin/weights", {"canary": int(weight)}))

    def renew_lease(self):
        self._call("POST", "/admin/lease", {})

    def metrics_text(self):
        return self._call("GET", "/metrics")


class RunLog:
    """Writes the run log: one JSON object per line, each with "ts" and "event"."""

    def __init__(self, path):
        self.path = path
        open(path, "w", encoding="utf-8").close()

    def write(self, event, **fields):
        rec = {"ts": datetime.now(timezone.utc).isoformat(timespec="milliseconds"), "event": event, **fields}
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec) + "\n")
        print(f"[{rec['ts'][11:19]}] {event} " + json.dumps(fields)[:160], flush=True)


def run_rollout(router_url, release, plan, log_path, expected_changes=()):
    """Run one rollout and return "promoted", "rolled_back" or "aborted".

    plan (plans/plan.json): {"steps": [{"weight": 5, "minutes": 3}, ...],
                             "sample_seconds": 60, "max_extra_samples": 3, "judge": {...}}

    What it must do (tools/check_run.py checks the log you write):
    1. Write a "start" event with release, plan and router.
    2. For each step: set the router weight, write a "weight" event (step, weight). Then every
       sample_seconds: scrape /metrics, build a MinuteSample from the difference with the last
       scrape, build a StepContext, call evaluate(), and write a "check" event with step, weight,
       minute_in_step, status, reasons, canary_requests and baseline_requests.
    3. "fail" -> set weight 0, write "weight" (0), "rollback" (step, reason) and "end"
       (outcome "rolled_back"). Stop.
    4. A step ends when it has had its planned number of checks AND the last check was "pass".
       If it still has no "pass" after max_extra_samples extra checks, roll back as "inconclusive".
    5. After the last step: set weight 100, write "weight" (100), "promote" and "end" (outcome "promoted").
    6. Fail safe: on Ctrl+C (KeyboardInterrupt) or ANY unexpected error, set the weight to 0,
       write "weight" (0), "abort" (reason) and "end" (outcome "aborted").
    7. If the router restarts (CounterReset), do not judge that sample; log it and carry on.
    """
    raise NotImplementedError("TODO: run_rollout")
