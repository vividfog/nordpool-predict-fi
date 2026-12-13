import unittest

import pandas as pd

from research.features.F008.run import KEEP, NAMES, WIND
from research.features.F008.report import ALL, join, robustness


class Removal(unittest.TestCase):
    def test_partition(self):
        self.assertEqual(KEEP["F008a"] + KEEP["F008b"], NAMES)
        self.assertEqual(len(set(NAMES)), 6)
        self.assertEqual(KEEP["F008c"], list(WIND.values()) + ["SE_NuclearMW"])
        self.assertFalse(set(KEEP["F008c"]) & set(NAMES))

    def test_pairing(self):
        z = pd.DataFrame({"issue": ["2026-10-01T03:00Z"]})
        c = z.assign(F008a=1.)
        self.assertEqual(join(z, c, "F008a").F008a.iloc[0], 1)
        for bad in [c.assign(issue="2026-10-02T03:00Z"), c.assign(F008a=float("nan")),
                    c.rename(index={0: 1})]:
            with self.assertRaises(ValueError):
                join(z, bad, "F008a")

    def test_single_week_effect(self):
        z = pd.DataFrame({m: [5., 5., 5.] for m in ALL})
        z["truth"], z["issue"], z["F008a"] = 0., [0, 1, 2], [0., 6., 6.]
        row = robustness(z).loc["F008a"]
        self.assertEqual(row.wins, 1)
        self.assertEqual(row.delta, -1)
        self.assertEqual(row.omit_max, 1)
