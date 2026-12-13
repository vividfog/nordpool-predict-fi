import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd

from research.features.F002.temperature import NAMES, temperatures
from research.features.benchmark.inputs import f002
from research.features.F002.diagnostics import peak_errors


class SwedishTemperatures(unittest.TestCase):
    def setUp(self):
        self.issue = pd.Timestamp("2026-12-10T04:00Z")
        self.index = pd.date_range("2026-12-09T17:00Z", periods=36, freq="h")
        self.frame = pd.DataFrame({f"t{i}": i for i in reversed(range(6))}, index=self.index)
        self.frame["w1"] = 99

    def test_six_raw_points_in_source_order(self):
        sample = temperatures(self.frame, self.index)
        self.assertEqual(list(sample), NAMES)
        self.assertEqual(sample.iloc[0].tolist(), list(range(6)))

    def test_archive_stops_before_the_run(self):
        with patch("research.features.F002.temperature.weather", return_value=self.frame), \
                patch("research.features.benchmark.inputs.forecast", return_value=self.frame + 20) as run:
            past, ahead = f002(self.issue, self.index[:29], self.index[29:], True)
        run.assert_called_once_with(self.issue, True)
        self.assertEqual(past.iloc[0, 0], 0)
        self.assertTrue((past.iloc[1:, 0] == 20).all())
        self.assertTrue((ahead.iloc[:, 0] == 20).all())

    def test_missing_temperature_stops_comparison(self):
        self.frame.loc[self.index[0], "t2"] = np.nan
        with self.assertRaisesRegex(ValueError, "Missing Swedish"):
            temperatures(self.frame, self.index)

    def test_peak_uses_actual_window_and_skips_partial_days(self):
        index = pd.date_range("2026-11-06", periods=30, freq="h", tz="Europe/Helsinki")
        frame = pd.DataFrame({"truth": 0., "A": 0., "B": 0.}, index=index)
        frame.iloc[:3, 0] = 15.
        frame.iloc[4:7, 1] = 15.
        frame.iloc[:3, 2] = 12.
        self.assertEqual(peak_errors(frame, 3), (1, {"A": 15., "B": 3.}))
