"""Statistics helpers for the judge.

share_above() is complete. You write percentile_from_buckets() and proportion_z().
tests/test_stats.py tells you exactly what they must return.
"""
from .model import BUCKETS_MS


def percentile_from_buckets(buckets, q):
    """Estimate the q-quantile (0 < q < 1) in milliseconds from NON-cumulative bucket counts.

    buckets[i] counts requests in (BUCKETS_MS[i-1], BUCKETS_MS[i]] (the first bucket starts at 0).
    Interpolate linearly inside the bucket where the quantile falls. If it falls in the last,
    open bucket (above 1600 ms), return 1600.0. Return None if there are no requests.
    Raise ValueError if q is not strictly between 0 and 1.

    Example: buckets [0, 10, 0, 0, 0, 0, 0, 0] and q = 0.5 -> 37.5
    (the 5th of 10 requests in the bucket 25-50 ms).
    """
    raise NotImplementedError("TODO: percentile_from_buckets")


def share_above(buckets, edge_ms):
    """Share of requests slower than edge_ms (edge_ms must be one of BUCKETS_MS, not inf)."""
    if edge_ms not in BUCKETS_MS[:-1]:
        raise ValueError(f"edge_ms must be one of {BUCKETS_MS[:-1]}")
    total = sum(buckets)
    if total == 0:
        return 0.0
    i = BUCKETS_MS.index(edge_ms)
    return sum(buckets[i + 1:]) / total


def proportion_z(x_base, n_base, x_can, n_can):
    """Two-proportion z statistic for "is the canary's rate higher than the baseline's?".

    x = number of events (for example 5xx responses), n = number of requests.
    Use the pooled proportion for the standard error. Positive when the canary rate is
    higher, negative when lower. Return 0.0 when either n is 0 or the standard error is 0.
    """
    raise NotImplementedError("TODO: proportion_z")
