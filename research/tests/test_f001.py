import unittest
from unittest.mock import patch
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd

from research.features import sources
from research.features.run import calendar, design, evaluate, metrics


class TestF001(unittest.TestCase):
    def test_calendar_repeated_hour(self):
        index = pd.date_range("2026-10-25", periods=2, freq="h", tz="UTC")
        self.assertEqual(list(calendar(index)[0]), [2, 2])

    def test_common_hours_and_frozen_fit(self):
        idx = pd.date_range("2025-01-02", periods=24, freq="h", tz="UTC")
        idx = idx.append(idx + pd.Timedelta(days=364))
        power = pd.DataFrame(dict(load=15000 + np.arange(48), nuclear=5000,
                                  wind_onshore=2000), index=idx)
        weather = pd.DataFrame({f"{k}{i}": np.arange(48) % 24
                                for i in range(6) for k in "tw"}, index=idx)
        self.assertEqual(design(weather).shape, (48, 85))
        leads = {"D+7": weather.iloc[:-1]}
        a = evaluate(power, weather, leads)
        self.assertEqual(a["short"]["n"], 23)
        self.assertEqual(a["train"], 24)
        power.loc[idx[24:], "load"] += 30000
        b = evaluate(power, weather, leads)
        self.assertEqual(a["short"]["predicted_high"], b["short"]["predicted_high"])
        self.assertNotEqual(a["short"]["actual_high"], b["short"]["actual_high"])

    def test_threshold(self):
        m = metrics(np.array([16500, 12000, 17000]), np.array([16500, 18000, 14000]))
        self.assertEqual((m["actual_high"], m["predicted_high"], m["hits"]), (2, 2, 1))

    def test_offline_never_calls_network(self):
        with TemporaryDirectory() as tmp, patch.object(sources, "CACHE", Path(tmp)), \
                patch.object(sources, "urlopen") as request:
            with self.assertRaises(FileNotFoundError):
                sources.energy(offline=True)
            request.assert_not_called()
