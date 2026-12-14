import unittest

import pandas as pd

from research.hilbert.H003 import build as h
from research.features.benchmark.inputs import SNAPSHOTS


class BlindPanel(unittest.TestCase):
    def test_distance(self):
        names = sum(h.groups()[:9], []) + ["WindPowerCapacityMW"]
        x = pd.DataFrame(0., index=range(3), columns=names)
        x.loc[0,"WindPowerMW"] = 800
        x.loc[1,"WindPowerCapacityMW"] = float("nan")
        b = h.original_distances(x)
        self.assertAlmostEqual(b.D4.iloc[0], 1)
        self.assertTrue(pd.isna(b.D84.iloc[1]))
        self.assertEqual(b.missing84.iloc[1], 1)
        self.assertEqual(b.D4.iloc[2], 0)

    def test_cutoff(self):
        idx = pd.DatetimeIndex(["2026-12-01 11:00","2026-12-01 14:00",
                                "2026-12-02 12:00","2026-12-09 12:00"], tz=h.ZONE)
        self.assertEqual(h.neighbours(idx,h.TARGET,1).tolist(), [True,False,False,False])

    def test_mask_and_snapshot(self):
        if not (h.CACHE / (SNAPSHOTS[h.DAY]+".csv")).exists():
            self.skipTest("Local snapshot absent")
        try:
            b = h.build()
        except FileNotFoundError:
            self.skipTest("Local weather or energy cache absent")
        self.assertEqual(b.shape, (4294,112))
        self.assertTrue(b.loc["Q",["price","bin"]].isna().all())
        self.assertNotIn(h.PRED,b)
        self.assertNotIn(h.PRICE,b)
        self.assertEqual(b.D84.idxmin(),"R3163")
        work = b.loc[b.workday.eq(1)].drop("Q")
        self.assertEqual(work.D100.idxmin(),"R4255")
        rest = work.loc[~work.local.str.startswith("2026-11-19")]
        self.assertEqual(rest.D100.idxmin(), "R3230")
        self.assertEqual(rest.loc[rest.exact.eq(1)].D100.idxmin(), "R4273")
