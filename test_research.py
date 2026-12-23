import unittest
from attrition import research, bounds, advantage
from itertools import product


class Research(unittest.TestCase):
    def test_attainment(self):
        r = bounds({1: dict(count=25, value=75), 2: dict(count=100, value=50)}, {})
        vals = [
            (advantage(25, 75, y) + advantage(100, 50, z)) / 2
            for y, z in product(range(101), repeat=2)
        ]
        assert (min(vals), max(vals)) == (r["lower"], r["upper"])

    def test_selection(self):
        r = research()
        assert r["first_half_2026"]["missing"] == 304
        assert r["first_half_2026"]["lower"] > 0.93
        for k in ["n", "matched", "missing"]:
            assert r["first_half_2026"][k] == r["returning"][k] + r["new"][k]
