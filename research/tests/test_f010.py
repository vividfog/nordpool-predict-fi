import unittest

import numpy as np
import pandas as pd

from research.features.F010.run import SPACES, T, W, N, summarize, evaluate, weights


class Geometry(unittest.TestCase):
    def test_group_norm(self):
        w = pd.Series(1., index=T+W+N)
        for extra in SPACES.values():
            v = weights(w, extra)
            self.assertEqual(set(v[v > 0].index), set(extra))
            self.assertAlmostEqual((v[T]**2).sum(), 6 if set(T) & set(extra) else 0)

    def test_unique_days_and_expansion(self):
        r = summarize(np.arange(1., 8.), np.array([3, 10, 7, 1, 2, 3, 4]),
                      np.array([1, 1, 2, 3, 4, 5, 6]))
        self.assertEqual(r["second"], 7)
        self.assertEqual(r["expansion"], 7)
        self.assertEqual(r["spread"], 6)

    def test_absence_and_rank(self):
        r = summarize(np.arange(1., 6.), np.array([2, 3, 11, 6, 8]), np.arange(5))
        self.assertTrue(np.isnan(r["expansion"]))
        z = evaluate(pd.DataFrame([dict(r, time=i) for i in range(3)]), pd.Series([2,6,40]))
        self.assertEqual(z.top3.tolist(), [True, True, False])
        self.assertEqual(z["rank"].iloc[1], 3)
        self.assertTrue(z.missing.iloc[2])
