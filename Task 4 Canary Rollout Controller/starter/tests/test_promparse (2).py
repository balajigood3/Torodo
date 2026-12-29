"""Run from the starter folder:  python -m unittest discover -s tests -t . -v

The files in tests/data/ were produced by platform/router.py itself.
"""
import json
import unittest
from pathlib import Path

from canary.promparse import CounterReset, parse_metrics, sample_between

DATA = Path(__file__).parent / "data"


def read(name):
    return (DATA / name).read_text(encoding="utf-8")


class ParseTests(unittest.TestCase):
    def test_gauge_without_labels(self):
        m = parse_metrics(read("metrics-1.txt"))
        self.assertEqual(m[("kathavan_router_start_time_seconds", frozenset())], 1797220000.0)

    def test_counter_with_labels(self):
        m = parse_metrics('# a comment\nkathavan_requests_total{backend="canary",route="/v1/search",code="5xx"} 7\n')
        key = ("kathavan_requests_total",
               frozenset({("backend", "canary"), ("route", "/v1/search"), ("code", "5xx")}))
        self.assertEqual(m, {key: 7.0})

    def test_label_order_does_not_matter(self):
        a = parse_metrics('x{a="1",b="2"} 3\n')
        b = parse_metrics('x{b="2",a="1"} 3\n')
        self.assertEqual(a, b)

    def test_inf_label(self):
        m = parse_metrics('kathavan_request_duration_ms_bucket{backend="baseline",route="/v1/upload",le="+Inf"} 12\n')
        self.assertIn(("le", "+Inf"), next(iter(m))[1])

    def test_bad_line(self):
        with self.assertRaises(ValueError):
            parse_metrics("this is not a metric line at all\n")


class SampleTests(unittest.TestCase):
    def setUp(self):
        self.first = parse_metrics(read("metrics-1.txt"))
        self.second = parse_metrics(read("metrics-2.txt"))
        self.expected = json.loads(read("expected-sample.json"))

    def test_difference_matches_expected(self):
        s = sample_between(self.first, self.second, minute=4)
        self.assertEqual(s.minute, 4)
        for key, want in self.expected.items():
            backend, route = key.split(" ")
            got = (s.baseline if backend == "baseline" else s.canary).route(route)
            with self.subTest(key=key):
                self.assertEqual(got.requests, want["requests"])
                self.assertEqual(got.errors_5xx, want["errors_5xx"])
                self.assertEqual(got.errors_4xx, want["errors_4xx"])
                self.assertEqual(list(got.buckets), want["buckets"], "buckets must be NON-cumulative")

    def test_buckets_add_up(self):
        s = sample_between(self.first, self.second, minute=0)
        for group in (s.baseline, s.canary):
            for route in ("/v1/catalogue", "/v1/playback"):
                stats = group.route(route)
                self.assertEqual(sum(stats.buckets), stats.requests)

    def test_restart_is_detected(self):
        third = parse_metrics(read("metrics-3-after-restart.txt"))
        with self.assertRaises(CounterReset):
            sample_between(self.second, third, minute=5)

    def test_counter_going_down_is_detected(self):
        # same start time, but a counter went down: also a reset
        with self.assertRaises(CounterReset):
            sample_between(self.second, self.first, minute=5)


if __name__ == "__main__":
    unittest.main()
