"""Cross-check the archived rounded summaries without fetching data or fitting models."""
import unittest
from pathlib import Path


class TestF001Report(unittest.TestCase):
    def test_weighted_totals(self):
        report = Path(__file__).resolve().parents[1] / "features/F001/README.md"
        rows = [line.strip("|").split("|") for line in report.read_text(encoding="utf-8").splitlines()
                if line.startswith(("| D+", "| [", "| Kaikki"))]
        days = rows[:7]
        total = rows[7]
        runs = rows[8:]
        self.assertEqual(total[0].strip(), "Kaikki")
        self.assertEqual(len(runs), 6)

        def value(row, column):
            return float(row[column].strip().replace(",", "."))

        for group in (days, runs):
            n = sum(value(row, 1) for row in group)
            self.assertEqual(n, 906)
            self.assertEqual(n, value(total, 1))
            for col in (2, 3, 4):
                mae = sum(value(row, 1) * value(row, col) for row in group) / n
                self.assertAlmostEqual(mae, value(total, col), delta=0.00056)
        for col in (6, 7):
            mse = sum(value(row, 1) * value(row, col)**2 for row in days) / 906
            self.assertAlmostEqual(mse**0.5, value(total, col), delta=0.00056)
