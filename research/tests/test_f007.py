import unittest

import numpy as np
import pandas as pd

from research.features.F007.report import counts, threshold
from research.hilbert.H002.cloud import ZONE, bins, groups, neighbours, rank, score, sweep


class Evaluation(unittest.TestCase):
    def test_budget_and_transfer(self):
        y = pd.Series([True, False, False, False, False])
        s = pd.Series([7, 8, 6, 5, 1])
        b = threshold(s, y, 25)
        self.assertEqual(counts(s, y, b), (1, 1))
        self.assertEqual(counts(s + 2, y, b), (1, 3))
        self.assertEqual(counts(s, y, threshold(s, y, 1)), (0, 0))

    def test_tied_group(self):
        y = pd.Series([True, False, False])
        s = pd.Series([5, 4, 4])
        self.assertEqual(counts(s, y, threshold(s, y, 50)), (1, 0))

    def test_bins(self):
        np.testing.assert_array_equal(bins(np.array([-.1, 0, 4.99, 5, 95, 100, 101])),
                                      [-1, 0, 0, 1, 19, 19, 20])

    def test_no_recent_or_adjacent_hour(self):
        t = pd.Timestamp("2026-12-13", tz=ZONE)
        times = pd.DatetimeIndex(["2026-12-05 00:00", "2026-12-05 23:00",
                                  "2026-12-06 00:00", "2026-12-12 00:00"], tz=ZONE)
        self.assertEqual(neighbours(times, t, 0).tolist(), [True, False, False, False])
        self.assertEqual(neighbours(times, t, 1).tolist(), [True, True, False, False])

    def test_dimensions(self):
        names = sum(groups(), [])
        self.assertEqual(len(names), 100)
        self.assertEqual(len(set(names)), 100)
        self.assertFalse(any("price" in x.lower() for x in names))

    def test_geometry_and_sparse_cloud(self):
        dates = pd.date_range("2026-01-01", periods=5, tz=ZONE)
        h = pd.DataFrame({"x": [2, 1, 3, 5, 4]}, index=dates)
        q = pd.Series({"x": 1.1}, name=pd.Timestamp("2026-02-01", tz=ZONE))
        p = pd.Series([2, 17, 7, 8, 9], index=dates)
        r = rank(h, q, p, pd.Series({"x": 1}), 0)
        self.assertTrue(rank(h, q, -p, pd.Series({"x": 1}), 0).d.equals(r.d))
        self.assertEqual(len(sweep(r)), 22)
        self.assertEqual(sweep(r).loc[3, "n"], 1)
        self.assertTrue(np.isnan(score(r)["s25"]))
        self.assertAlmostEqual(score(r)["s15"], .8)
        self.assertEqual(score(r)["point"], 8)
