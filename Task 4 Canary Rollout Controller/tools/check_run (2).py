#!/usr/bin/env python3
"""Check a controller run log against the router's audit log.

  python tools/check_run.py runs/2.16.0-rc2.jsonl runs/2.16.0-rc2-router-audit.jsonl

Checks:
  - the audit log's hash chain is intact (nobody edited it);
  - the run log has the required events in a sensible order, with increasing times;
  - every weight change in the run log happened in the router (same values, same order,
    within 5 seconds), and the router made no other weight changes during the run;
  - checks are spaced at least 80% of the plan's sample_seconds apart;
  - the outcome matches the events: "promoted" needs every step to end with a "pass"
    after its planned number of checks and a final weight of 100; "rolled_back" needs a
    failing (or inconclusive) check before the rollback and a final weight of 0;
    "aborted" needs an abort event and a final weight of 0.
Prints PASS/FAIL lines and RESULT. Exit code 0 = all PASS. Standard library only.
"""
import hashlib
import json
import sys
from datetime import datetime

EVENTS = {"start", "weight", "check", "rollback", "promote", "abort", "end"}


def ts(text):
    return datetime.fromisoformat(text.replace("Z", "+00:00")).timestamp()


def load_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def main(run_path, audit_path):
    results = []

    def check(ok, text):
        results.append(ok)
        print(("PASS  " if ok else "FAIL  ") + text)

    run, audit = load_jsonl(run_path), load_jsonl(audit_path)

    prev, chain_ok = "0" * 64, True
    for rec in audit:
        body = {k: v for k, v in rec.items() if k != "hash"}
        digest = hashlib.sha256((prev + json.dumps(body, sort_keys=True)).encode("utf-8")).hexdigest()
        if rec.get("prev") != prev or rec.get("hash") != digest:
            chain_ok = False
            break
        prev = rec["hash"]
    check(chain_ok, "router audit log hash chain is intact")

    kinds = [e.get("event") for e in run]
    check(bool(run) and kinds[0] == "start" and kinds[-1] == "end", "run log starts with 'start' and ends with 'end'")
    check(all(k in EVENTS for k in kinds), "only known event types are used")
    times = [ts(e["ts"]) for e in run]
    check(times == sorted(times), "timestamps never go backwards")
    if not run or kinds[0] != "start":
        print("RESULT: FAIL")
        return 1
    plan = run[0].get("plan", {})
    sample_s = plan.get("sample_seconds", 60)
    steps = plan.get("steps", [])
    t0, t1 = times[0] - 2, times[-1] + 5

    log_w = [(ts(e["ts"]), e["weight"]) for e in run if e["event"] == "weight"]
    aud_w = [(ts(a["ts"]), a["to"]) for a in audit if a.get("event") == "weight" and t0 <= ts(a["ts"]) <= t1]
    same_values = [w for _, w in log_w] == [w for _, w in aud_w]
    close = same_values and all(abs(a - b) <= 5 for (a, _), (b, _) in zip(log_w, aud_w))
    check(same_values, f"weight changes match the router: log {[w for _, w in log_w]} vs router {[w for _, w in aud_w]}")
    check(close, "each weight change reached the router within 5 seconds")
    starts = {a.get("router_start") for a in audit if t0 <= ts(a["ts"]) <= t1}
    check(len(starts) <= 1, "the router did not restart during the run")

    checks = [e for e in run if e["event"] == "check"]
    gaps = [ts(b["ts"]) - ts(a["ts"]) for a, b in zip(checks, checks[1:]) if a.get("step") == b.get("step")]
    check(all(g >= 0.8 * sample_s for g in gaps), f"checks are at least {0.8 * sample_s:.0f}s apart within a step")
    check(all(c.get("status") in ("pass", "fail", "wait") for c in checks), "every check has status pass, fail or wait")

    outcome = run[-1].get("outcome")
    final_router_weight = aud_w[-1][1] if aud_w else None
    if outcome == "promoted":
        ok = log_w and log_w[-1][1] == 100 and final_router_weight == 100 and "promote" in kinds
        ok = ok and not any(c["status"] == "fail" for c in checks)
        for i, step in enumerate(steps):
            mine = [c for c in checks if c.get("step") == i]
            ok = ok and len(mine) >= step["minutes"] and mine[-1]["status"] == "pass"
        check(bool(ok), "promoted: every step ran its planned checks and ended with pass; final weight 100")
    elif outcome == "rolled_back":
        rb = kinds.index("rollback") if "rollback" in kinds else -1
        before = [e for e in run[:rb] if e["event"] == "check"] if rb > 0 else []
        reason = run[rb].get("reason", "") if rb > 0 else ""
        ok = rb > 0 and before and (before[-1]["status"] == "fail" or "inconclusive" in reason)
        ok = ok and not any(c["status"] == "fail" for c in before[:-1])
        ok = ok and final_router_weight == 0
        check(bool(ok), "rolled_back: rollback right after the first failing (or inconclusive) check; final weight 0")
    elif outcome == "aborted":
        check("abort" in kinds and final_router_weight == 0, "aborted: abort event and final weight 0")
    else:
        check(False, f"unknown outcome {outcome!r}")

    fails = [c for c in checks if c["status"] == "fail"]
    print(f"\nrelease {run[0].get('release')}  outcome {outcome}  duration {times[-1] - times[0]:.0f}s  "
          f"checks {len(checks)}  steps reached {max([c.get('step', 0) for c in checks] or [0]) + 1}")
    if fails:
        print("first failing check: " + "; ".join(fails[0].get("reasons", [])[:2]))
    ok = all(results)
    print("RESULT: " + ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(sys.argv[1], sys.argv[2]))
