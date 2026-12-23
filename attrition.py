"""Bound the holdout comparison without assuming that missing companies resemble matches."""

from pathlib import Path
import json
from math import fsum
from study import panel


def advantage(c, v, y):
    return abs(c - y) - abs(v - y)


def bounds(prior, actual):
    if not prior:
        raise ValueError("No prior reports")
    seen = []
    missing = []
    for i, x in prior.items():
        c, v = x["count"], x["value"]
        if not 0 <= c <= 100 or not 0 <= v <= 100:
            raise ValueError("Invalid prediction")
        if i in actual:
            y = actual[i]["value"]
            if not 0 <= y <= 100:
                raise ValueError("Invalid outcome")
            seen.append(advantage(c, v, y))
        else:
            missing.append(abs(c - v))
    radius = fsum(missing)
    known = fsum(seen)
    n = len(prior)
    return dict(
        n=n,
        matched=len(seen),
        missing=len(missing),
        observed_gain=known / len(seen) if seen else None,
        lower=(known - radius) / n,
        upper=(known + radius) / n,
        maximum_missing_influence=radius / n,
    )


def research():
    rows = [json.loads(s) for s in Path("data/filings.jsonl").read_text().splitlines()]
    p, _ = panel(rows)
    a, b, c = p.values()
    return {
        "second_half_2025": bounds(a, b),
        "first_half_2026": bounds(b, c),
        "returning": bounds({k: v for k, v in b.items() if k in a}, c),
        "new": bounds({k: v for k, v in b.items() if k not in a}, c),
    }


def table(r):
    for key, label in zip(
        r, ["Jul–Dec 2025", "Jan–Jun 2026", "Returning firms¹", "New firms¹"]
    ):
        x = r[key]
        yield label, str(x["missing"]), f"{x['lower']:+.2f}", f"{x['upper']:+.2f}"


if __name__ == "__main__":
    print(research())
