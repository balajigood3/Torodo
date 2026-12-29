#!/usr/bin/env python3
"""Fake kathavan-api server for the local practice platform (Kathavan Audio is fictional).

  python platform/app.py --release 2.15.0 --port 8081
  python platform/app.py --release 2.16.0-rc1 --port 8082

Listens on 127.0.0.1 only. Each request sleeps for a simulated latency and returns a
status code, following the release's behaviour in platform/releases.py.
Routes: GET /v1/catalogue, GET /v1/search, GET /v1/playback/<id>, POST /v1/auth/refresh,
POST /v1/upload, GET /healthz. Standard library only.
"""
import argparse
import json
import os
import random
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from releases import ROUTES, behave, profile  # noqa: E402

STARTED = time.monotonic()
_local = threading.local()


def exit_with_parent():
    """Used by run_local.py: stop this process when the parent closes our stdin (or dies)."""
    def watch():
        try:
            while os.read(sys.stdin.fileno(), 1024):  # unbuffered: no lock held at shutdown
                pass
        finally:
            os._exit(0)
    threading.Thread(target=watch, daemon=True).start()


def rng():
    if not hasattr(_local, "rng"):
        _local.rng = random.Random(int.from_bytes(os.urandom(8), "big"))
    return _local.rng


def route_of(method, path):
    path = path.split("?", 1)[0]
    if path == "/v1/catalogue" and method == "GET":
        return "/v1/catalogue"
    if path == "/v1/search" and method == "GET":
        return "/v1/search"
    if path.startswith("/v1/playback/") and method == "GET":
        return "/v1/playback"
    if path == "/v1/auth/refresh" and method == "POST":
        return "/v1/auth/refresh"
    if path == "/v1/upload" and method == "POST":
        return "/v1/upload"
    return None


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server_version = "kathavan-api-sim"

    def log_message(self, fmt, *args):  # keep the console quiet
        pass

    def _reply(self, status, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _handle(self, method):
        length = int(self.headers.get("Content-Length") or 0)
        if length:
            self.rfile.read(length)
        if self.path == "/healthz":
            return self._reply(200, {"status": "ok", "release": self.server.release,
                                     "uptime_s": round(time.monotonic() - STARTED, 1)})
        route = route_of(method, self.path)
        if route is None:
            return self._reply(404, {"error": "not found"})
        client = self.headers.get("X-Client", "web")
        status, latency_ms = behave(self.server.effects, route, client, time.monotonic() - STARTED, rng())
        time.sleep(min(latency_ms, 10_000) / 1000.0)
        self._reply(status, {"route": route, "status": status, "release": self.server.release})

    def do_GET(self):
        self._handle("GET")

    def do_POST(self):
        self._handle("POST")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--release", required=True)
    p.add_argument("--port", type=int, required=True)
    p.add_argument("--exit-with-parent", action="store_true", help=argparse.SUPPRESS)
    args = p.parse_args()
    if args.exit_with_parent:
        exit_with_parent()
    ThreadingHTTPServer.allow_reuse_address = os.name != "nt"  # Windows would let two servers share a port
    server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    server.daemon_threads = True
    server.release = args.release
    server.effects = profile(args.release)
    print(f"kathavan-api {args.release} listening on http://127.0.0.1:{args.port}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    assert set(ROUTES)  # releases.py loaded
    main()
