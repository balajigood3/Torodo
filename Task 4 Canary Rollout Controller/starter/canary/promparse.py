"""Read the router's /metrics output (Prometheus text format).

Format, one sample per line (lines starting with # are comments):

    metric_name{label1="value1",label2="value2"} 123.0
    metric_name 1797220000.000

The router exposes (see platform/router.py):
    kathavan_router_start_time_seconds                       changes when the router restarts
    kathavan_requests_total{backend,route,code}               counter, code = 2xx / 4xx / 5xx
    kathavan_request_duration_ms_bucket{backend,route,le}     histogram, CUMULATIVE, le = 25 ... 1600, +Inf

Counters only go up while the router runs. A sample for one minute is the DIFFERENCE between
two scrapes. If the router restarts, counters start again from 0: raise CounterReset.
"""
from .model import MinuteSample  # noqa: F401  (you will need it)


class CounterReset(Exception):
    """The router restarted between two scrapes (its counters went back to zero)."""


def parse_metrics(text):
    """Return {(metric_name, frozenset(labels.items())): float_value} for every sample line.

    Example key: ("kathavan_requests_total",
                  frozenset({("backend", "canary"), ("route", "/v1/search"), ("code", "5xx")}))
    Metrics without labels use frozenset(). Raise ValueError for a line you cannot parse.
    """
    raise NotImplementedError("TODO: parse_metrics")


def sample_between(prev, cur, minute):
    """Turn two parsed scrapes into one MinuteSample (cur minus prev) for both groups.

    - baseline = backend "baseline", canary = backend "canary"
    - RouteStats.requests = 2xx + 4xx + 5xx for that route; errors_5xx and errors_4xx likewise
    - RouteStats.buckets must be NON-cumulative (the router's buckets are cumulative)
    - raise CounterReset if the router start time changed or any counter went down
    """
    raise NotImplementedError("TODO: sample_between")
