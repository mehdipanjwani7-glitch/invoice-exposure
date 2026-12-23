"""Partial identification of the value-weighted settlement time in public filings."""

import csv
import itertools
import json
import re
from collections import Counter, defaultdict
from datetime import date
from fractions import Fraction
from pathlib import Path

from extract import FIELDS, digest

ASOF = date(2026, 12, 23)
DATA = Path("data")


def load():
    path = DATA / "reports.jsonl"
    meta = json.loads((DATA / "manifest.json").read_text())
    if meta["columns"] != FIELDS or digest(path) != meta["extract_sha256"]:
        raise ValueError("Data or schema changed")
    rows = [json.loads(l) for l in path.read_text(encoding="utf8").splitlines()]
    if len(rows) != meta["selected"] or len({r[0] for r in rows}) != len(rows):
        raise ValueError("Broken identity check")
    return rows


def screen(r):
    rid, co, _, reg, start, end, filed, contracts, paid, *numbers = r
    if not re.fullmatch("[0-9]+", rid) or not re.fullmatch("[0-9A-Z]{8}", co):
        return "identifier"
    if reg not in ("Regime-2", "Regime-3") or contracts != "True" or paid != "True":
        return "scope"
    start, end, filed = map(date.fromisoformat, (start, end, filed))
    if not date(2025, 1, 1) <= start <= end <= filed <= ASOF:
        return "chronology"
    if not 150 <= (end - start).days + 1 <= 210:
        return "duration"
    if len(numbers) != 7 or not all(re.fullmatch("[0-9]+", v) for v in numbers):
        return "format"
    d, a, b, c, x, y, z = map(int, numbers)
    if x + y + z != 100 or any(p and not v for p, v in zip((x, y, z), (a, b, c))):
        return "band mismatch"
    if a + b + c < 1000000:
        return "below £1m"
    if 31 * max(0, 99 - x) + 30 * max(0, z - 1) > 100 * (d + 1):
        return "inconsistent count mean"
    return "eligible"


def floor(a, b, c, slack=1):
    if min(a, b, c, slack) < 0 or a + b + c == 0:
        raise ValueError("Invalid sums")
    return Fraction(
        31 * max(0, b - slack) + 61 * max(0, c - slack), a + b + c + 3 * slack
    )


def size_ratio(a, b, c, z):
    """Lower bound on mean size after day 60 / mean size up to day 60."""
    if c <= 1 or a + b <= 2 or z >= 99:
        return None
    return Fraction((c - 1) * (99 - z), (a + b + 2) * (z + 1))


def classify(row):
    rid, co, name, reg, start, end, filed, _, _, *numbers = row
    d, a, b, c, x, y, z = map(int, numbers)
    bound = floor(a, b, c)
    ratio = size_ratio(a, b, c, z)
    # Round displayed lower bounds downwards. Classifications use exact fractions.
    return {
        "id": rid,
        "company": co,
        "name": name,
        "start": start,
        "end": end,
        "filed": filed,
        "regime": reg,
        "days": d,
        "early": a,
        "middle": b,
        "tail": c,
        "p30": x,
        "p60": y,
        "p61": z,
        "floor_days": int(100 * bound) / 100,
        "gap_days": int(100 * (bound - d - 1) // 1) / 100,
        "size_floor": None if ratio is None else int(100 * ratio) / 100,
        "ten": bound >= d + 11,
        "flip": bound > 45 and d <= 30,
        "robust": bound >= d + 11 + Fraction(61, 20),
    }


def sample(rows):
    audit = Counter()
    keys = Counter((r[1], r[4], r[5]) for r in rows)
    grouped = defaultdict(list)
    for r in rows:
        reason = screen(r)
        if reason == "eligible" and keys[r[1], r[4], r[5]] > 1:
            reason = "duplicate window"
        if reason == "eligible":
            grouped[r[1]].append(classify(r))
        audit[reason] += 1
    for group in grouped.values():
        group.sort(key=lambda r: (r["end"], r["start"], r["id"]))
    return grouped, audit


def summary(rows):
    return {
        "n": len(rows),
        "above": sum(
            floor(r["early"], r["middle"], r["tail"]) > r["days"] + 1 for r in rows
        ),
        "ten": sum(r["ten"] for r in rows),
        "issuers_ten": len({r["company"] for r in rows if r["ten"]}),
        "ten_with_size_10": sum(
            r["ten"] and (r["size_floor"] or 0) >= 10 for r in rows
        ),
        "flip": sum(r["flip"] for r in rows),
        "survive_5pct": sum(r["robust"] for r in rows),
    }


def analyse(rows):
    grouped, audit = sample(rows)
    allrows = [r for k in sorted(grouped) for r in grouped[k]]
    latest = [group[-1] for group in grouped.values()]
    pairs = []
    for group in grouped.values():
        for a, b in itertools.pairwise(group):
            if (
                date.fromisoformat(b["start"]) - date.fromisoformat(a["end"])
            ).days == 1:
                pairs.append((a, b))
    results = {
        "asof": ASOF.isoformat(),
        "audit": dict(sorted(audit.items())),
        "all": summary(allrows),
        "latest": summary(latest),
        "pairs": len(pairs),
        "first_ten": sum(a["ten"] for a, b in pairs),
        "both_ten": sum(a["ten"] and b["ten"] for a, b in pairs),
        "repeat_companies": len(
            {a["company"] for a, b in pairs if a["ten"] and b["ten"]}
        ),
    }
    results["sensitivity"] = {}
    for label, subset in [
        (
            "over_10m",
            [r for r in allrows if r["early"] + r["middle"] + r["tail"] >= 10000000],
        ),
        (
            "all_bands_positive",
            [r for r in allrows if min(r["p30"], r["p60"], r["p61"]) > 0],
        ),
        ("early", [r for r in allrows if r["end"] < "2026-01-01"]),
        ("later", [r for r in allrows if r["end"] >= "2026-01-01"]),
    ]:
        results["sensitivity"][label] = summary(subset)
    results["thresholds"] = {
        k: sum(
            floor(r["early"], r["middle"], r["tail"]) >= r["days"] + 1 + k
            for r in allrows
        )
        for k in (1, 5, 10, 15, 20, 30)
    }
    return results, allrows, pairs


def run():
    results, rows, pairs = analyse(load())
    Path("../docs/pound-days").mkdir(exist_ok=True, parents=True)
    Path("results.json").write_text(json.dumps(results, indent=2) + "\n")
    for filename, records in [
        ("evidence", [{k: v for k, v in r.items() if k != "name"} for r in rows]),
        (
            "pairs",
            [
                {
                    "first": a["id"],
                    "second": b["id"],
                    "first_ten": a["ten"],
                    "second_ten": b["ten"],
                }
                for a, b in pairs
            ],
        ),
    ]:
        with open(f"../docs/pound-days/{filename}.csv", "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(records[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(records)
    return results, rows


if __name__ == "__main__":
    print(run()[0])
