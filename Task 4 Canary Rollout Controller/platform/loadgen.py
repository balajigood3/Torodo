#!/usr/bin/env python3
"""Steady synthetic traffic for the local practice platform.

  python platform/loadgen.py --target http://127.0.0.1:8080 --rps 25 [--duration 0] [--profile FILE]

Sends requests at an average rate of --rps (random, Poisson arrivals) using the route and
client mix in traffic-profile.json. Prints a status line every 10 seconds. --duration 0
means "run until Ctrl+C". Standard library only.
"""
import argparse
import http.client
import json
import os
import queue
import random
import sys
import threading
import time
from urllib.parse import urlparse

HERE = os.path.dirname(os.path.abspath(__file__))


def exit_with_parent():
    """Used by run_local.py: stop this process when the parent closes our stdin (or dies)."""
    def watch():
        try:
            while os.read(sys.stdin.fileno(), 1024):  # unbuffered: no lock held at shutdown
                pass
        finally:
            os._exit(0)
    threading.Thread(target=watch, daemon=True).start()


class Stats:
    def __init__(self):
        self.lock = threading.Lock()
        self.sent = self.ok = self.e4 = self.e5 = self.conn = self.dropped = 0
        self.lat = []

    def add(self, status, ms):
        with self.lock:
            self.sent += 1
            if status is None:
                self.conn += 1
            elif status >= 500:
                self.e5 += 1
            elif status >= 400:
                self.e4 += 1
            else:
                self.ok += 1
            if ms is not None:
                self.lat.append(ms)

    def line(self, elapsed):
        with self.lock:
            lat = sorted(self.lat)
            self.lat = []
            p50 = lat[len(lat) // 2] if lat else 0
            p95 = lat[int(len(lat) * 0.95)] if lat else 0
            return (f"t={elapsed:5.0f}s sent={self.sent} ok={self.ok} 4xx={self.e4} 5xx={self.e5} "
                    f"conn_err={self.conn} dropped={self.dropped} p50={p50:.0f}ms p95={p95:.0f}ms")


def build_request(profile, rng):
    routes = profile["routes"]
    route = rng.choices(list(routes), weights=list(routes.values()))[0]
    clients = profile["clients"]
    client = rng.choices(list(clients), weights=list(clients.values()))[0]
    if route == "/v1/catalogue":
        return "GET", f"/v1/catalogue?page={rng.randint(1, 12)}", None, client
    if route == "/v1/search":
        return "GET", f"/v1/search?q={rng.choice(profile['search_words'])}", None, client
    if route == "/v1/playback":
        return "GET", f"/v1/playback/S{rng.randint(1, 60):03d}", None, client
    if route == "/v1/auth/refresh":
        return "POST", "/v1/auth/refresh", b'{"refresh_token": "synthetic"}', client
    return "POST", "/v1/upload", b"x" * 2048, client


def worker(target, jobs, stats):
    conn = None
    while True:
        job = jobs.get()
        if job is None:
            return
        method, path, body, client = job
        t0 = time.perf_counter()
        status = None
        for attempt in range(2):
            try:
                if conn is None:
                    conn = http.client.HTTPConnection(target.hostname, target.port or 80, timeout=20)
                conn.request(method, path, body=body, headers={"X-Client": client})
                resp = conn.getresponse()
                resp.read()
                status = resp.status
                break
            except (OSError, http.client.HTTPException):
                if conn is not None:
                    conn.close()
                conn = None
        stats.add(status, (time.perf_counter() - t0) * 1000.0 if status is not None else None)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--target", default="http://127.0.0.1:8080")
    p.add_argument("--rps", type=float, default=25.0)
    p.add_argument("--duration", type=float, default=0.0)
    p.add_argument("--workers", type=int, default=64)
    p.add_argument("--profile", default=os.path.join(HERE, "traffic-profile.json"))
    p.add_argument("--seed", type=int, default=None)
    p.add_argument("--exit-with-parent", action="store_true", help=argparse.SUPPRESS)
    args = p.parse_args()
    if args.exit_with_parent:
        exit_with_parent()
    with open(args.profile, encoding="utf-8") as f:
        profile = json.load(f)
    target = urlparse(args.target)
    rng = random.Random(args.seed)
    jobs, stats = queue.Queue(maxsize=500), Stats()
    threads = [threading.Thread(target=worker, args=(target, jobs, stats), daemon=True) for _ in range(args.workers)]
    for t in threads:
        t.start()
    start = time.monotonic()
    next_at, next_report = start, start + 10
    print(f"loadgen: {args.rps} requests/s to {args.target} (Ctrl+C to stop)", flush=True)
    try:
        while args.duration <= 0 or time.monotonic() - start < args.duration:
            next_at += rng.expovariate(args.rps)
            delay = next_at - time.monotonic()
            if delay > 0:
                time.sleep(delay)
            try:
                jobs.put_nowait(build_request(profile, rng))
            except queue.Full:
                with stats.lock:
                    stats.dropped += 1
            if time.monotonic() >= next_report:
                print("loadgen: " + stats.line(time.monotonic() - start), flush=True)
                next_report += 10
    except KeyboardInterrupt:
        pass
    print("loadgen: stopped. " + stats.line(time.monotonic() - start), flush=True)


if __name__ == "__main__":
    main()
