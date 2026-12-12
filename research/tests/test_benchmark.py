import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd

from research.features.benchmark import runner
from research.features.benchmark.__main__ import score


class TestReplay(unittest.TestCase):
    def setUp(self):
        self.issue = pd.Timestamp("2026-11-05T04:00Z")
        self.start = pd.Timestamp("2026-11-05T22:00Z")
        index = pd.date_range(self.start - pd.Timedelta(hours=48), periods=216, freq="h")
        cols = runner.pricing.cols([], []) + [runner.PRICE, runner.PRED, "WindPowerCapacityMW"]
        self.df = pd.DataFrame(1.0, index=index, columns=cols)
        self.df.loc[index > self.start, runner.PRICE] = np.nan

    def test_midnight_and_labels(self):
        train, future, mask = runner.split(self.df, self.issue, [], [])
        self.assertEqual(len(train), 48)
        self.assertTrue(train.index.max() < self.start)
        self.assertTrue(future[runner.PRICE].isna().all())
        self.assertFalse(mask.iloc[0])
        self.assertEqual(mask.sum(), 167)
        self.df.loc[self.start + pd.Timedelta(hours=1), runner.PRICE] = 100
        with self.assertRaises(ValueError):
            runner.split(self.df, self.issue, [], [])

    def test_differing_candidate_index_is_rejected(self):
        def bad(issue, past, ahead, offline):
            return pd.DataFrame({"x": 1}, index=past), pd.DataFrame({"x": 2}, index=ahead[::-1])

        with patch.object(runner, "stations", return_value=[]):
            with self.assertRaisesRegex(ValueError, "Invalid candidate"):
                runner.replay(self.df, self.issue, bad, True)

    def test_shared_rows_and_two_fits(self):
        def extra(issue, past, ahead, offline):
            return pd.DataFrame({"x": 1}, index=past), pd.DataFrame({"x": 2}, index=ahead)

        with patch.object(runner, "stations", return_value=[]), patch.object(
            runner, "predict", return_value=(np.ones(168), np.ones(168), 42)
        ) as predict:
            result = runner.replay(self.df, self.issue, extra, True)
        a, b = predict.call_args_list
        self.assertTrue(a.args[0].index.equals(b.args[0].index))
        self.assertNotIn("x", a.args[0])
        self.assertEqual(b.args[4], [])
        self.assertEqual(b.args[5], ["x"])
        self.assertEqual(result.groupby("lead").size().tolist(), [23] + [24] * 6)

    def test_scores_require_matched_truth(self):
        df = pd.DataFrame({k: [15., 25., 10.] for k in ("stored", "A", "B", "A_raw", "B_raw")})
        df["truth"] = [15., 10., 25.]
        row = score(df)["A"]
        self.assertEqual(row["15"]["hits"], 1)
        self.assertEqual(row["25"]["false"], 1)
        self.assertEqual(row["mae"], 10.)
        self.assertEqual(row["bias"], 0.)
        df.loc[1, "truth"] = np.nan
        with self.assertRaises(ValueError):
            score(df)
