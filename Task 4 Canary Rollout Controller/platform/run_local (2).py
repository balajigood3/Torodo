#!/usr/bin/env python3
"""Start the whole local practice platform for one release candidate.

  python platform/run_local.py --canary 2.16.0-rc1 [--rps 25] [--audit runs/2.16.0-rc1-router-audit.jsonl]
                               [--lease 0] [--no-load]

Starts four processes on 127.0.0.1:
  baseline  kathavan-api 2.15.0       port 8081
  canary    kathavan-api <--canary>   port 8082
  router    weighted router           port 8080  (canary weight starts at 0)
  loadgen   steady traffic to the router (unless --no-load)

Their output goes to platform-logs/<name>.log. When everything is up it prints READY.
Start your controller straight after READY. Press Ctrl+C to stop everything.
Standard library only.
"""
import argparse
import os
import socket
import subprocess
import sys
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def wait_http(url, seconds=15):
    deadline = time.time() + seconds
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=2) as r:
                if r.status == 200:
                    return True
        except OSError:
            time.sleep(0.3)
    return False


def port_in_use(port):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.5)
        return s.connect_ex(("127.0.0.1", port)) == 0


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--canary", required=True, help="release to run as the canary, e.g. 2.16.0-rc1")
    p.add_argument("--baseline", default="2.15.0")
    p.add_argument("--rps", type=float, default=25.0)
    p.add_argument("--audit", default=None, help="default: runs/<canary>-router-audit.jsonl")
    p.add_argument("--lease", type=int, default=0)
    p.add_argument("--no-load", action="store_true")
    args = p.parse_args()
    busy = [p for p in (8080, 8081, 8082) if port_in_use(p)]
    if busy:
        raise SystemExit(f"port(s) {busy} already in use. An old platform is probably still running: "
                         "stop it (Ctrl+C in its terminal, or end its python processes) and try again.")
    audit = args.audit or os.path.join("runs", f"{args.canary}-router-audit.jsonl")
    logs = os.path.join(ROOT, "platform-logs")
    os.makedirs(logs, exist_ok=True)
    py = sys.executable
    plan = [
        ("baseline", [py, os.path.join(HERE, "app.py"), "--release", args.baseline, "--port", "8081"]),
        ("canary", [py, os.path.join(HERE, "app.py"), "--release", args.canary, "--port", "8082"]),
        ("router", [py, os.path.join(HERE, "router.py"), "--port", "8080", "--audit", audit,
                    "--lease", str(args.lease)]),
    ]
    if not args.no_load:
        plan.append(("loadgen", [py, os.path.join(HERE, "loadgen.py"), "--target", "http://127.0.0.1:8080",
                                 "--rps", str(args.rps)]))
    procs = []
    try:
        for name, cmd in plan:
            log = open(os.path.join(logs, f"{name}.log"), "w", encoding="utf-8")
            proc = subprocess.Popen(cmd + ["--exit-with-parent"], cwd=ROOT, stdin=subprocess.PIPE,
                                    stdout=log, stderr=subprocess.STDOUT)
            procs.append((name, proc, log))
            if name == "canary" and not (wait_http("http://127.0.0.1:8081/healthz")
                                         and wait_http("http://127.0.0.1:8082/healthz")):
                raise SystemExit("baseline or canary did not start - see platform-logs/. Is a port already in use?")
            if name == "router" and not wait_http("http://127.0.0.1:8080/metrics"):
                raise SystemExit("router did not start - see platform-logs/router.log")
        print(f"READY  baseline {args.baseline} :8081 | canary {args.canary} :8082 | router :8080 "
              f"(weight 0) | audit {audit} | load {'off' if args.no_load else str(args.rps) + ' req/s'}", flush=True)
        print("Press Ctrl+C to stop everything.", flush=True)
        while True:
            time.sleep(1)
            for name, proc, _ in procs:
                if proc.poll() is not None:
                    raise SystemExit(f"{name} stopped unexpectedly (exit {proc.returncode}) - see platform-logs/{name}.log")
    except KeyboardInterrupt:
        print("stopping...", flush=True)
    finally:
        for name, proc, log in reversed(procs):
            try:
                proc.stdin.close()  # children watch stdin and exit when it closes
            except OSError:
                pass
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    proc.kill()
            log.close()


if __name__ == "__main__":
    main()
