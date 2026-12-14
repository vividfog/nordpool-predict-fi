import unittest

import numpy as np
import pandas as pd

from research.features.F011.panel import week
from research.features.F011.report import bounds, features, prior, score
from research.features.F011.check import matched


class ErrorIntervals(unittest.TestCase):
    def test_calendar(self):
        self.assertEqual(len(week("2026-10-22")), 169)
        self.assertEqual(len(week("2026-10-29")), 168)

    def test_score(self):
        self.assertEqual(score(2, 1, 4), 3)
        self.assertEqual(score(0, 1, 4), 13)
        self.assertEqual(score(6, 1, 4), 23)

    def test_issue_cutoff(self):
        ix = pd.date_range("2026-10-07T20:00Z", periods=3, freq="h")
        z = pd.DataFrame({"issue":["2026-10-01","2026-10-01","2026-10-08"]}, index=ix)
        self.assertEqual(len(prior(z, "2026-10-08")), 1)

    def test_backoff(self):
        z = features(pd.DataFrame({"lead":[1,1,1], "pred":[2,2,2], "truth":[1,3,4],
                                   "radius":[1,1.25,np.nan],"radius90":[1,1,1]}))
        self.assertEqual(z.radiusWide.tolist(), [False,False,True])
        q = z.iloc[2:].drop(columns="truth")
        ref = bounds(z.iloc[:2], q, ["long","price"])
        actual = bounds(z.iloc[:2], q, ["long","price","radiusWide"])
        np.testing.assert_allclose(actual, ref)
        np.testing.assert_allclose(actual, [[1.2,2.8]])

    def test_matched(self):
        z = pd.DataFrame({"price":[1,1,1,2], "radiusWide":[False,False,True,True],
                          "ae":[1.,3.,5.,90.]})
        k,n,means = matched(z,["price"])
        self.assertEqual((k,n),(1,1))
        np.testing.assert_allclose(means,[2.,5.])
