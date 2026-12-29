#!/usr/bin/env python3
"""Weighted traffic router for canary releases (local practice platform, fictional company).

  python platform/router.py --port 8080 --baseline 127.0.0.1:8081 --canary 127.0.0.1:8082 \
      --audit runs/router-audit.jsonl [--lease 0]

Listens on 127.0.0.1 only.

Proxy:     every request that is not /metrics or /admin/* goes to the canary with
           probability weight/100, otherwise to the baseline. Response header
           X-Backend says which one answered.
Metrics:   GET /metrics  (Prometheus text format)
             kathavan_router_start_time_seconds              gauge
             kathavan_router_canary_weight_percent           gauge
             kathavan_requests_total{backend,route,code}     counter (code = 2xx, 4xx or 5xx)
             kathavan_request_duration_ms_bucket{backend,route,le}  histogram, cumulative
             kathavan_request_duration_ms_sum / _count{backend,route}
Admin:     GET  /admin/weights               -> {"canary": 25}
           POST /admin/weights {"canary": 25} -> sets the weight (0-100)
           POST /admin/lease                  -> renews the lease (only if --lease > 0)
Lease:     with --lease N, the canary weight drops to 0 if nobody POSTs to /admin/weights
           or /admin/lease for N seconds (a dead man's switch for crashed controllers).
Audit:     every weight change is appended to the --audit file as one JSON line with a
           hash chain ("prev" and "hash"), so edits to the file can be detected.
Standard library only.
"""
import argparse
import hashlib
import http.client
import json
import os
import random
import sys
import threading
import time
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

def exit_with_parent():
    """Used by run_local.py: stop this process when the parent closes our stdin (or dies)."""
    def watch():
        try:
            while os.read(sys.stdin.fileno(), 1024):  # unbuffered: no lock held at shutdown
                pass
        finally:
            os._exit(0)
    threading.Thread(target=watch, daemon=True).start()


BUCKETS = (25, 50, 100, 200, 400, 800, 1600)
ROUTES = ("/v1/catalogue", "/v1/search", "/v1/playback", "/v1/auth/refresh", "/v1/upload", "other")
BACKENDS = ("baseline", "canary")


def route_label(path):
    path = path.split("?", 1)[0]
    if path.startswith("/v1/playback/"):
        return "/v1/playback"
    return path if path in ROUTES else "other"


def now_iso():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


class State:
    def __init__(self, audit_path, lease):
        self.lock = threading.Lock()
        self.weight = 0
        self.started = time.time()
        self.requests = {(b, r, c): 0 for b in BACKENDS for r in ROUTES for c in ("2xx", "4xx", "5xx")}
        self.hist = {(b, r): [0] * (len(BUCKETS) + 1) for b in BACKENDS for r in ROUTES}
        self.sums = {(b, r): 0.0 for b in BACKENDS for r in ROUTES}
        self.audit_path = audit_path
        self.lease = lease
        self.last_renew = time.monotonic()
        self.prev_hash = "0" * 64
        if audit_path:
            os.makedirs(os.path.dirname(os.path.abspath(audit_path)), exist_ok=True)
            if os.path.exists(audit_path):
                with open(audit_path, encoding="utf-8") as f:
                    lines = [ln for ln in f.read().splitlines() if ln.strip()]
                if lines:
                    self.prev_hash = json.loads(lines[-1])["hash"]
        self.audit("startup", None, 0, "router started")

    def totals(self):
        return {b: sum(v for (bb, _, _), v in self.requests.items() if bb == b) for b in BACKENDS}

    def audit(self, event, old, new, reason, by="router"):
        if not self.audit_path:
            return
        rec = {"ts": now_iso(), "event": event, "from": old, "to": new, "reason": reason, "by": by,
               "router_start": round(self.started, 3), "totals": self.totals(), "prev": self.prev_hash}
        digest = hashlib.sha256((self.prev_hash + json.dumps(rec, sort_keys=True)).encode("utf-8")).hexdigest()
        rec["hash"] = digest
        self.prev_hash = digest
        with open(self.audit_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, sort_keys=True) + "\n")

    def set_weight(self, new, reason, by):
        with self.lock:
            old = self.weight
            self.weight = new
            self.last_renew = time.monotonic()
            if old != new:
                self.audit("weight", old, new, reason, by)
        return old

    def record(self, backend, route, status, ms):
        code = "5xx" if status >= 500 else ("4xx" if status >= 400 else "2xx")
        idx = next((i for i, edge in enumerate(BUCKETS) if ms <= edge), len(BUCKETS))
        with self.lock:
            self.requests[(backend, route, code)] += 1
            self.hist[(backend, route)][idx] += 1
            self.sums[(backend, route)] += ms

    def exposition(self):
        with self.lock:
            lines = [
                "# HELP kathavan_router_start_time_seconds Unix time when this router process started.",
                "# TYPE kathavan_router_start_time_seconds gauge",
                f"kathavan_router_start_time_seconds {self.started:.3f}",
                "# HELP kathavan_router_canary_weight_percent Share of traffic sent to the canary.",
                "# TYPE kathavan_router_canary_weight_percent gauge",
                f"kathavan_router_canary_weight_percent {self.weight}",
                "# HELP kathavan_requests_total Requests proxied, by backend, route and status class.",
                "# TYPE kathavan_requests_total counter",
            ]
            for (b, r, c), v in self.requests.items():
                lines.append(f'kathavan_requests_total{{backend="{b}",route="{r}",code="{c}"}} {v}')
            lines += ["# HELP kathavan_request_duration_ms Request duration seen by the router, in milliseconds.",
                      "# TYPE kathavan_request_duration_ms histogram"]
            for (b, r), counts in self.hist.items():
                cum = 0
                for edge, n in zip(list(BUCKETS) + ["+Inf"], counts):
                    cum += n
                    lines.append(f'kathavan_request_duration_ms_bucket{{backend="{b}",route="{r}",le="{edge}"}} {cum}')
                lines.append(f'kathavan_request_duration_ms_sum{{backend="{b}",route="{r}"}} {self.sums[(b, r)]:.1f}')
                lines.append(f'kathavan_request_duration_ms_count{{backend="{b}",route="{r}"}} {cum}')
        return "\n".join(lines) + "\n"


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server_version = "kathavan-router"

    def log_message(self, fmt, *args):
        pass

    def _send(self, status, body, ctype="application/json", extra=None):
        data = body if isinstance(body, bytes) else body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(data)

    def _body(self):
        length = int(self.headers.get("Content-Length") or 0)
        return self.rfile.read(length) if length else b""

    def _admin(self, method, body):
        st = self.server.state
        who = f"{self.client_address[0]}:{self.client_address[1]}"
        if self.path == "/admin/weights" and method == "GET":
            return self._send(200, json.dumps({"canary": st.weight}))
        if self.path == "/admin/weights" and method == "POST":
            try:
                value = json.loads(body or b"{}")["canary"]
                if not isinstance(value, int) or not 0 <= value <= 100:
                    raise ValueError
            except (ValueError, KeyError, TypeError):
                return self._send(400, json.dumps({"error": 'send {"canary": <integer 0-100>}'}))
            old = st.set_weight(value, "api", who)
            return self._send(200, json.dumps({"canary": value, "previous": old}))
        if self.path == "/admin/lease" and method == "POST":
            with st.lock:
                st.last_renew = time.monotonic()
            return self._send(200, json.dumps({"renewed": True, "lease_seconds": st.lease}))
        return self._send(404, json.dumps({"error": "unknown admin path"}))

    def _proxy(self, method, body):
        st = self.server.state
        backend = "canary" if random.random() * 100 < st.weight else "baseline"
        route = route_label(self.path)
        t0 = time.perf_counter()
        status, data = 502, b'{"error": "bad gateway"}'
        for attempt in range(2):
            conn = self.server.connection(backend, fresh=attempt > 0)
            try:
                headers = {"X-Client": self.headers.get("X-Client", "web"), "Content-Type": "application/json"}
                conn.request(method, self.path, body=body or None, headers=headers)
                resp = conn.getresponse()
                status, data = resp.status, resp.read()
                break
            except (OSError, http.client.HTTPException):
                conn.close()
                status, data = 502, b'{"error": "bad gateway"}'
        ms = (time.perf_counter() - t0) * 1000.0
        st.record(backend, route, status, ms)
        self._send(status, data, extra={"X-Backend": backend})

    def _dispatch(self, method):
        body = self._body()
        if self.path == "/metrics" and method == "GET":
            return self._send(200, self.server.state.exposition(), "text/plain; version=0.0.4")
        if self.path.startswith("/admin/"):
            return self._admin(method, body)
        return self._proxy(method, body)

    def do_GET(self):
        self._dispatch("GET")

    def do_POST(self):
        self._dispatch("POST")


class Router(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = os.name != "nt"  # Windows would let two routers share a port

    def __init__(self, addr, state, targets):
        super().__init__(addr, Handler)
        self.state = state
        self.targets = targets
        self._local = threading.local()

    def connection(self, backend, fresh=False):
        conns = getattr(self._local, "conns", None)
        if conns is None:
            conns = self._local.conns = {}
        if fresh or backend not in conns:
            host, port = self.targets[backend]
            conns[backend] = http.client.HTTPConnection(host, port, timeout=15)
        return conns[backend]


def lease_watch(state):
    while True:
        time.sleep(1)
        if state.lease > 0 and state.weight > 0 and time.monotonic() - state.last_renew > state.lease:
            with state.lock:
                old = state.weight
                state.weight = 0
                state.audit("weight", old, 0, f"lease expired after {state.lease}s without renewal")
            print(f"lease expired: canary weight {old} -> 0", flush=True)


def parse_target(text):
    host, _, port = text.rpartition(":")
    return host or "127.0.0.1", int(port)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--port", type=int, default=8080)
    p.add_argument("--baseline", default="127.0.0.1:8081")
    p.add_argument("--canary", default="127.0.0.1:8082")
    p.add_argument("--audit", default="runs/router-audit.jsonl")
    p.add_argument("--lease", type=int, default=0, help="seconds; 0 = no lease")
    p.add_argument("--exit-with-parent", action="store_true", help=argparse.SUPPRESS)
    args = p.parse_args()
    if args.exit_with_parent:
        exit_with_parent()
    state = State(args.audit, args.lease)
    server = Router(("127.0.0.1", args.port), state,
                    {"baseline": parse_target(args.baseline), "canary": parse_target(args.canary)})
    threading.Thread(target=lease_watch, args=(state,), daemon=True).start()
    print(f"router on http://127.0.0.1:{args.port}  baseline={args.baseline} canary={args.canary} "
          f"weight=0 audit={args.audit} lease={args.lease or 'off'}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
