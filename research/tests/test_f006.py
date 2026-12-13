import unittest
from unittest.mock import patch

import pandas as pd

from research.features.F006 import combined
from research.features.F006.report import MODELS, metrics


class TestF006(unittest.TestCase):
    def setUp(self):
        self.issue = pd.Timestamp("2026-12-10T04:00Z")
        self.idx = pd.date_range("2026-12-09T17:00Z", periods=40, freq="h")
        self.past, self.future = self.idx[:29], self.idx[29:]
        self.source = pd.DataFrame({f"w{i}": i for i in range(6)}, index=self.idx)

    def inputs(self, variant):
        def temperature(issue, history, future, offline):
            return tuple(pd.DataFrame({f"t{i}": i for i in range(6)}, index=ix)
                         for ix in (history, future))

        def nuke(issue, history, future, offline):
            return tuple(pd.DataFrame({"SE_NuclearMW": 4500}, index=ix)
                         for ix in (history, future))

        with patch.object(combined, "weather", return_value=self.source), \
                patch.object(combined, "f004a", side_effect=nuke):
            return combined.build(self.issue, self.past, self.future, True, variant=variant,
                                  temperature=temperature, forecast=lambda *_: self.source + 10)

    def test_only_intended_columns_change(self):
        a, b, c = [self.inputs("F006" + letter) for letter in "abc"]
        for i in (0, 1):
            self.assertEqual([x[i].shape[1] for x in (a, b, c)], [7, 9, 10])
            pd.testing.assert_frame_equal(c[i][a[i].columns], a[i])
            pd.testing.assert_frame_equal(c[i][b[i].columns], b[i])

    def test_wind_switches_at_run_boundary(self):
        past, ahead = self.inputs("F006b")
        self.assertEqual(past.iloc[0, -3:].tolist(), [3, 4, 5])
        self.assertEqual(past.iloc[1, -3:].tolist(), [13, 14, 15])
        self.assertTrue((ahead.iloc[:, -3] == 13).all())

    def test_missing_wind_is_rejected(self):
        self.source.loc[self.future[0], "w4"] = float("nan")
        with self.assertRaisesRegex(ValueError, "Missing wind"):
            self.inputs("F006c")

    def test_metrics_use_actual_peak_and_threshold(self):
        index = pd.date_range("2026-12-13", periods=24, freq="h", tz="Europe/Helsinki")
        frame = pd.DataFrame(0., index=index, columns=MODELS + ["truth"])
        frame.loc[index[:3], "truth"] = 25
        frame.loc[index[4:7], "F006c"] = 25
        row = metrics(frame).loc["F006c"]
        self.assertEqual(row.peak3, 25)
        self.assertEqual(row.hits25, 0)
        self.assertEqual(row.false25, 3)
