"""Run from the starter folder:  python -m unittest discover -s tests -t . -v"""
import math
import unittest

from canary.stats import percentile_from_buckets, proportion_z, share_above


class PercentileTests(unittest.TestCase):
    def test_single_bucket_middle(self):
        # 10 requests between 25 and 50 ms: the median is the 5th -> 37.5 ms
        self.assertAlmostEqual(percentile_from_buckets([0, 10, 0, 0, 0, 0, 0, 0], 0.5), 37.5)

    def test_first_bucket_starts_at_zero(self):
        self.assertAlmostEqual(percentile_from_buckets([4, 0, 0, 0, 0, 0, 0, 0], 0.5), 12.5)

    def test_spread_over_buckets(self):
        # 20 requests: 10 in 50-100 ms, 10 in 100-200 ms. p90 = 18th request -> 100 + 8/10 * 100
        self.assertAlmostEqual(percentile_from_buckets([0, 0, 10, 10, 0, 0, 0, 0], 0.9), 180.0)

    def test_skips_empty_buckets(self):
        self.assertAlmostEqual(percentile_from_buckets([0, 0, 0, 0, 0, 2, 0, 0], 0.5), 600.0)

    def test_open_last_bucket(self):
        self.assertEqual(percentile_from_buckets([1, 0, 0, 0, 0, 0, 0, 9], 0.95), 1600.0)

    def test_empty(self):
        self.assertIsNone(percentile_from_buckets([0] * 8, 0.5))

    def test_bad_q(self):
        for q in (0, 1, -0.1, 1.5):
            with self.assertRaises(ValueError):
                percentile_from_buckets([1] * 8, q)


class ShareAboveTests(unittest.TestCase):
    def test_share(self):
        self.assertAlmostEqual(share_above([0, 0, 6, 3, 1, 0, 0, 0], 100), 0.4)


class ProportionZTests(unittest.TestCase):
    def test_known_value(self):
        # baseline 10/1000 = 1%, canary 12/200 = 6%; pooled 22/1200
        pooled = 22 / 1200
        se = math.sqrt(pooled * (1 - pooled) * (1 / 1000 + 1 / 200))
        self.assertAlmostEqual(proportion_z(10, 1000, 12, 200), (0.06 - 0.01) / se, places=6)

    def test_sign(self):
        self.assertLess(proportion_z(50, 1000, 1, 200), 0)
        self.assertGreater(proportion_z(1, 1000, 20, 200), 0)

    def test_equal_rates_is_zero(self):
        self.assertAlmostEqual(proportion_z(5, 500, 1, 100), 0.0)

    def test_degenerate(self):
        self.assertEqual(proportion_z(0, 0, 3, 100), 0.0)
        self.assertEqual(proportion_z(0, 100, 0, 100), 0.0)
        self.assertEqual(proportion_z(100, 100, 50, 50), 0.0)


if __name__ == "__main__":
    unittest.main()
