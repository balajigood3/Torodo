"""Behaviour of kathavan-api releases in the local practice platform (fictional).

Used by platform/app.py. The baseline route behaviour below is what production
looks like today (release 2.15.0). The candidates' behaviour is packed so that
nobody reads it by accident: your judge must find problems from the METRICS,
not from this file. Reading or using _PACKED in your controller or judge is
against the task rules.
"""
import base64
import json
import math
import random
import zlib

# route: (median latency ms, spread (lognormal sigma), 5xx probability, 4xx probability)
ROUTES = {
    "/v1/catalogue": (60, 0.45, 0.0010, 0.005),
    "/v1/search": (140, 0.50, 0.0020, 0.010),
    "/v1/playback": (90, 0.45, 0.0010, 0.004),
    "/v1/auth/refresh": (40, 0.40, 0.0005, 0.020),
    "/v1/upload": (300, 0.55, 0.0050, 0.030),
}

_PACKED = "eNplkOFugzAMhF+l8u8uTVJAU19lqpAXjIZKQ2TSDVTx7nNop1H45zsn9+l8B6tMrjScdneguiYXe5k/ztN+l1aF0m/szHotYoiMZT4MIrXSRp63GMm7sUyWVVacnlznq/Sj0CLjGEhm+EG+3gJMrxC7hXB3izTPcPg2h56Q3RecF1FPJoiVsEYVq9TjNtW1DfmHAPQVd001Z4ZHlVzGFTi0OH6iu7ygibnjft0i2/KwjsRlEjZLZwiiro3/P55+X7h/jeZNtqxKeEm06Reqnn/z"


def releases():
    return sorted(json.loads(zlib.decompress(base64.b64decode(_PACKED)).decode("utf-8")))


def profile(release):
    data = json.loads(zlib.decompress(base64.b64decode(_PACKED)).decode("utf-8"))
    if release not in data:
        raise SystemExit(f"unknown release {release!r}; known: {', '.join(sorted(data))}")
    return data[release]["effects"]


def behave(effects, route, client, uptime_s, rng=random):
    """Return (status_code, latency_ms) for one request."""
    median, sigma, p5, p4 = ROUTES[route]
    lat_x, add5 = 1.0, 0.0
    for e in effects:
        kind = e["type"]
        if kind == "warmup" and uptime_s < e["seconds"]:
            lat_x *= e["latency_x"]
            add5 += e["extra_5xx"]
        elif kind == "latency" and route in e["routes"]:
            lat_x *= e["x"]
        elif kind == "errors" and route in e["routes"] and client in e.get("clients", [client]):
            add5 += e["p"]
        elif kind == "leak" and uptime_s > e["after_s"]:
            minutes = (uptime_s - e["after_s"]) / 60.0
            add5 += e["per_min_5xx"] * minutes
            lat_x *= 1.0 + e["per_min_latency"] * minutes
    latency = median * lat_x * math.exp(rng.gauss(0.0, sigma))
    roll = rng.random()
    if roll < min(0.95, p5 + add5):
        return 500 + rng.choice((0, 2, 3)), latency
    if rng.random() < p4:
        return rng.choice((400, 401, 404, 413 if route == "/v1/upload" else 404)), latency
    return 200, latency
