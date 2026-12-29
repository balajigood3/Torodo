"""Command line for the canary controller.

  python -m canary run --release 2.16.0-rc1 --plan plans/plan.json \
      --router http://127.0.0.1:8080 --log runs/2.16.0-rc1.jsonl [--expected 4xx:/v1/upload]

Exit codes: 0 promoted, 3 rolled back, 4 aborted, 2 usage error.
"""
import argparse
import json
import os
import sys

from .controller import run_rollout

EXIT = {"promoted": 0, "rolled_back": 3, "aborted": 4}


def main(argv=None):
    p = argparse.ArgumentParser(prog="python -m canary", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="run one canary rollout against the local router")
    r.add_argument("--release", required=True)
    r.add_argument("--plan", default="plans/plan.json")
    r.add_argument("--router", default="http://127.0.0.1:8080")
    r.add_argument("--log", required=True)
    r.add_argument("--expected", action="append", default=[],
                   help='a change the release notes announce, e.g. "4xx:/v1/upload" (repeatable)')
    args = p.parse_args(argv)
    with open(args.plan, encoding="utf-8") as f:
        plan = json.load(f)
    os.makedirs(os.path.dirname(os.path.abspath(args.log)), exist_ok=True)
    outcome = run_rollout(args.router, args.release, plan, args.log, args.expected)
    print(f"outcome: {outcome}")
    return EXIT.get(outcome, 4)


if __name__ == "__main__":
    sys.exit(main())
