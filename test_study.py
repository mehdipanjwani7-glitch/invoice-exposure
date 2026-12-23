import json
import unittest
from fractions import Fraction
from itertools import product
from pathlib import Path

from study import analyse, floor, load, screen, size_ratio
from verify import verify


class Theory(unittest.TestCase):
    def test_band_edges(self):
        self.assertEqual(floor(1, 1, 1, 0), Fraction(92, 3))
        self.assertEqual(floor(0, 0, 10, 0), 61)
        self.assertEqual(floor(10, 0, 0), 0)
        for invalid in [(0, 0, 0), (-1, 0, 2)]:
            with self.assertRaises(ValueError):
                floor(*invalid)

    def test_individual_ledger_and_rounding(self):
        # 3 transactions, all band endpoints and a long tail, 27 perturbations.
        for amounts in product((2, 13), repeat=3):
            for times in product((0, 30), (31, 60), (61, 1000)):
                actual = Fraction(
                    sum(a * t for a, t in zip(amounts, times)), sum(amounts)
                )
                for noise in product((-1, 0, 1), repeat=3):
                    self.assertLessEqual(
                        floor(*(a + e for a, e in zip(amounts, noise))), actual
                    )

    def test_transfer(self):
        for a in range(21):
            for b in range(21 - a):
                vec = [a, b, 20 - a - b]
                original = floor(*vec, slack=0)
                for i, j in product(range(3), repeat=2):
                    if vec[i]:
                        shifted = vec.copy()
                        shifted[i] -= 1
                        shifted[j] += 1
                        self.assertLessEqual(
                            original - floor(*shifted, slack=0), Fraction(61, 20)
                        )

    def test_size_floor(self):
        for n in range(1, 99):
            # 100 payments. Tail worth £500 in total, earlier payments £100.
            actual = Fraction(500 * (100 - n), 100 * n)
            for reported in (n - 1, n, n + 1):
                test = size_ratio(10, 89, 501, reported)
                if test is not None:
                    self.assertLessEqual(test, actual)
        self.assertIsNone(size_ratio(1, 1, 20, 0))
        self.assertIsNone(size_ratio(20, 1, 0, 0))


class Evidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = load()
        cls.example = next(r for r in cls.raw if r[0] == "116557")
        cls.stats, cls.rows, cls.pairs = analyse(cls.raw)

    def test_eligibility(self):
        for index, value, reason in [
            (7, "False", "scope"),
            (4, "2026-07-30", "duration"),
            (6, "2026-06-01", "chronology"),
            (15, "3", "band mismatch"),
            (11, "-12", "format"),
            (9, "0", "inconsistent count mean"),
        ]:
            row = self.example.copy()
            row[index] = value
            self.assertEqual(screen(row), reason)

    def test_duplicate_windows(self):
        s, r, p = analyse([self.example, ["1000", *self.example[1:]]])
        self.assertEqual(s["audit"]["duplicate window"], 2)
        self.assertFalse(r or p)

    def test_pair_break(self):
        prev = next(r for r in self.raw if r[0] == "109464")
        curr = self.example.copy()
        self.assertEqual(analyse([curr, prev])[0]["both_ten"], 1)
        curr[4] = "2026-02-02"
        self.assertEqual(analyse([curr, prev])[0]["pairs"], 0)

    def test_snapshot(self):
        self.assertEqual(sum(self.stats["audit"].values()), 17418)
        self.assertEqual(
            self.stats["all"],
            {
                "n": 14863,
                "above": 268,
                "ten": 41,
                "issuers_ten": 30,
                "ten_with_size_10": 34,
                "flip": 10,
                "survive_5pct": 29,
            },
        )
        self.assertEqual(
            [self.stats[k] for k in ("first_ten", "both_ten", "repeat_companies")],
            [27, 11, 7],
        )
        self.assertEqual(
            json.loads(json.dumps(self.stats)),
            json.loads(Path("results.json").read_text()),
        )

    def test_illustration(self):
        r = next(r for r in self.rows if r["id"] == "116557")
        self.assertEqual(
            (r["days"], r["floor_days"], r["gap_days"], r["size_floor"]),
            (21, 54.30, 32.30, 225.86),
        )
        self.assertTrue(r["robust"])

    def test_sql_replication(self):
        self.assertEqual(verify(), (14863, 8680))


if __name__ == "__main__":
    unittest.main()
