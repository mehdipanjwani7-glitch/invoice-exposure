"""Audit the inputs, decision rules and published artefacts."""

import csv
import json
import unittest
from pathlib import Path

import numpy as np

from study import calibrate, classify, count_neighbours, loss, panel, predict

ROW = [
    "100",
    "00123456",
    "Example",
    "2025-01-01",
    "2025-06-30",
    "2025-07-18",
    "Regime-2",
    "True",
    "True",
    "25",
    "80",
    "15",
    "5",
    "200",
    "500",
    "300",
]


class Controls(unittest.TestCase):
    def test_value_denominator_and_leading_zeros(self):
        record = panel([ROW])[0]["2025-06-30"]["00123456"]
        self.assertEqual(record["value"], 30)
        self.assertEqual(record["count"], 5)

    def test_exclusions(self):
        for index, value, reason in [
            (5, "2025-09-01", "outside filing window"),
            (5, "2025-06-29", "outside filing window"),
            (6, "Regime-1", "scope"),
            (7, "False", "scope"),
            (10, "76", "totals"),
            (13, "", "missing or malformed"),
            (15, "0", "empty value band"),
            (1, "", "identifier"),
            (9, "0", "implausible mean"),
        ]:
            r = ROW.copy()
            r[index] = value
            with self.subTest(index=index):
                self.assertEqual(classify(r), reason)
        self.assertEqual(classify(ROW[:-3] + ["0"] * 3), "totals")

    def test_rounded_zero_is_not_zero_cash(self):
        row = ROW[:10] + ["85", "15", "0"] + ROW[13:]
        self.assertEqual(classify(row), "included")

    def test_duplicate_quarantine_and_late_filing_isolation(self):
        duplicate = ["101"] + ROW[1:]
        p, audit = panel([ROW, duplicate])
        self.assertFalse(p[ROW[4]])
        self.assertEqual(audit[ROW[4]]["ambiguous company period"], 2)
        duplicate[5] = "2025-09-01"
        self.assertEqual(len(panel([ROW, duplicate])[0][ROW[4]]), 1)

    def test_calibration_and_holdout_separation(self):
        train = np.array([[1, 2, 3, 4, 5], [10, 20, 30, 40, 50], [8, 19, 30, 41, 55]])
        self.assertEqual(calibrate(train, 1, [1]), (1, 0))
        self.assertEqual(calibrate(train, 4, [1]), (1, 1))
        alternative = train.copy()
        alternative[2] = 100
        np.testing.assert_array_equal(
            predict(train, 0.5, 0), predict(alternative, 0.5, 0)
        )
        np.testing.assert_array_equal(predict(train, 1, 96), [100] * 5)
        np.testing.assert_array_equal(predict(train, 0, -7), [0] * 5)
        np.testing.assert_array_equal(loss(np.array([12, 8]), 10, 4), [8, 2])

    def test_local_quantile_includes_ties(self):
        train = np.array([[0, 2, 2, 5], [0, 0, 0, 0], [0, 2, 4, 7]])
        self.assertEqual(count_neighbours(train, [1], 1, 1)[0], 2)

    def test_all_published_rows_against_register_extract(self):
        # Independent scalar recomputation, including both source IDs and timing.
        raw = {
            r[0]: r
            for r in map(
                json.loads, Path("data/filings.jsonl").read_text().splitlines()
            )
        }
        report = json.loads(Path("results/summary.json").read_text())
        ids = set()
        errors = []
        with open("results/holdout.csv") as f:
            for r in csv.DictReader(f):
                x, y = raw[r["prior_report"]], raw[r["outcome_report"]]
                self.assertEqual(x[1], y[1])
                self.assertEqual(x[1], r["company_number"])
                self.assertNotIn(x[1], ids)
                ids.add(x[1])
                self.assertLessEqual(x[5], "2026-02-28")
                self.assertGreaterEqual(y[5], "2026-06-30")
                self.assertLessEqual(y[5], "2026-08-31")
                for source, col in [(x, "prior_value_pct"), (y, "actual_value_pct")]:
                    value = int(source[15]) / sum(map(int, source[13:])) * 100
                    self.assertAlmostEqual(value, float(r[col]))
                for ratio, m in report["models"].items():
                    rule = m["blend"]
                    w = rule["weight"]
                    fitted = (
                        (1 - w) * int(x[12])
                        + w * float(r["prior_value_pct"])
                        + rule["offset"]
                    )
                    self.assertAlmostEqual(
                        min(100, max(0, fitted)), float(r[f"blend {ratio}x"])
                    )
                errors.append(abs(float(r["actual_value_pct"]) - float(r["blend 1x"])))
        self.assertEqual(len(ids), report["test"])
        self.assertAlmostEqual(
            sum(errors) / len(ids), report["models"]["1"]["blend"]["mae"]
        )


if __name__ == "__main__":
    unittest.main()
