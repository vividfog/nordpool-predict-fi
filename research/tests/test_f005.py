import unittest

import numpy as np
import pandas as pd

from research.features.F005.demand import build, design


class DemandTest(unittest.TestCase):
    def setUp(self):
        self.issue = pd.Timestamp("2026-12-10T04:00Z")
        index = pd.date_range("2026-11-01T22:00Z", periods=39 * 24 + 168, freq="h")
        self.past, self.future = index[:-168], index[-168:]
        self.frame = pd.DataFrame({f"t_{i}": np.sin(np.arange(len(index)) / 24) + i / 10
                                   for i in range(29)}, index=index)
        self.frame["holiday"] = 0
        self.load = pd.Series(10000 + index.hour * 100, index=index)

    def test_no_future_load_or_price_leakage(self):
        initial = build(self.issue, self.past, self.future, self.frame, self.load)
        self.load.loc["2026-12-09T00:00Z":] = 90000
        self.frame["Price_cpkWh"] = 99
        changed = build(self.issue, self.past, self.future, self.frame, self.load)
        for before, after in zip(initial, changed):
            pd.testing.assert_frame_equal(before, after)
        self.assertTrue(initial[1].index.equals(self.future))

    def test_colder_forecast_changes_heating_inputs(self):
        x = self.frame.iloc[:1].copy()
        x.loc[:, x.columns.str.startswith("t_")] = -10.0
        features = design(x)
        np.testing.assert_array_equal(features[0, -58:-29], np.full(29, 22.))
        np.testing.assert_array_equal(features[0, -29:], np.full(29, 5.))

    def test_missing_station_fails(self):
        with self.assertRaises(ValueError):
            design(self.frame.drop(columns="t_0"))
