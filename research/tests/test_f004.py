import unittest

import pandas as pd

from research.features.F004.nuclear import frozen


class FrozenNuclear(unittest.TestCase):
    def setUp(self):
        self.issue = pd.Timestamp("2026-12-10T04:00Z")
        self.hist = pd.date_range("2026-12-09T18:00Z", periods=28, freq="h")
        self.future = pd.date_range("2026-12-10T22:00Z", periods=168, freq="h")
        self.values = pd.Series(range(196), index=self.hist.append(self.future))

    def test_future_changes_do_not_change_either_input(self):
        past, ahead = frozen(self.values, self.issue, self.hist, self.future)
        changed = self.values.copy()
        changed.loc[self.issue.normalize():] = 9999
        other = frozen(changed, self.issue, self.hist, self.future)
        pd.testing.assert_frame_equal(past, other[0])
        pd.testing.assert_frame_equal(ahead, other[1])
        self.assertEqual(past.iloc[0, 0], 0)
        self.assertTrue((past.iloc[6:, 0] == 5).all())
        self.assertTrue((ahead.iloc[:, 0] == 5).all())

    def test_missing_recent_observation(self):
        with self.assertRaisesRegex(ValueError, "stale"):
            frozen(self.values.iloc[:3], self.issue, self.hist, self.future)
