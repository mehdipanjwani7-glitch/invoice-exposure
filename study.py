"""Rebuild the matched panel, forecast comparison and liquidity sensitivity."""

import csv
import hashlib
import json
import re
from collections import Counter
from datetime import date
from pathlib import Path

import numpy as np

from extract import FIELDS, PERIODS

DATA = Path("data")
OUT = Path("results")
ENDS = [e for _, e in PERIODS]
SEED = 60421


def classify(row):
    rid, company, _, start, end, filed, regime, contracts, paid, mean, *cells = row
    cutoff = PERIODS[start, end]
    if not re.fullmatch(r"[0-9]+", rid) or not re.fullmatch(r"[A-Z0-9]{6,10}", company):
        return "identifier"
    if (
        not date.fromisoformat(end)
        <= date.fromisoformat(filed)
        <= date.fromisoformat(cutoff)
    ):
        return "outside filing window"
    if regime not in ("Regime-2", "Regime-3") or (contracts, paid) != ("True", "True"):
        return "scope"
    if not all(re.fullmatch("[0-9]+", x) for x in [mean, *cells]):
        return "missing or malformed"
    shares, pounds = list(map(int, cells[:3])), list(map(int, cells[3:]))
    if sum(shares) != 100 or sum(pounds) == 0:
        return "totals"
    if any(p > 0 and v == 0 for p, v in zip(shares, pounds)):
        return "empty value band"
    # Allow one point per rounded count band and one day on reported mean.
    lower = (31 * max(0, shares[1] - 1) + 61 * max(0, shares[2] - 1)) / 100
    if int(mean) + 1 < lower:
        return "implausible mean"
    return "included"


def panel(rows):
    result = {end: {} for end in ENDS}
    audit = {end: Counter() for end in ENDS}
    eligible = [classify(r) for r in rows]
    freq = Counter(
        (r[1], r[4]) for r, reason in zip(rows, eligible) if reason == "included"
    )
    for r, reason in zip(rows, eligible):
        rid, company, name, _, end, filed = r[:6]
        if reason == "included" and freq[company, end] > 1:
            reason = "ambiguous company period"
        audit[end][reason] += 1
        if reason == "included":
            amounts = list(map(int, r[13:16]))
            result[end][company] = {
                "id": rid,
                "name": name,
                "filed": filed,
                "count": int(r[12]),
                "value": 100 * amounts[2] / sum(amounts),
                "amounts": amounts,
                "days": int(r[9]),
            }
    return result, audit


def pairs(x, y):
    ids = sorted(x.keys() & y.keys())
    return ids, np.array([(x[i]["count"], x[i]["value"], y[i]["value"]) for i in ids]).T


def loss(y, q, cost):
    return np.maximum(cost * (y - q), q - y)


def calibrate(train, cost, weights):
    # For each blend choose an empirical quantile of the signed residuals.
    c, v, y = train
    candidates = []
    for w in weights:
        base = c + w * (v - c)
        b = np.quantile(y - base, cost / (cost + 1), method="inverted_cdf")
        pred = np.clip(base + b, 0, 100)
        candidates.append((loss(y, pred, cost).mean(), float(w), float(b)))
    return min(candidates)[1:]


def predict(test, w, b):
    c, v, _ = test
    return np.clip(c + w * (v - c) + b, 0, 100)


def interval(difference):
    rng = np.random.default_rng(SEED)
    means = np.concatenate(
        [rng.choice(difference, (100, len(difference))).mean(1) for _ in range(50)]
    )
    return [float(x) for x in np.quantile(means, [0.025, 0.975])]


def count_neighbours(train, counts, cost, k=75):
    """Use all ties at the kth distance to avoid order-dependent estimates."""
    prior, _, target = train
    if not 1 <= k <= len(prior):
        raise ValueError("invalid neighbourhood size")
    estimates = {}
    for c in np.unique(counts):
        d = abs(prior - c)
        radius = np.partition(d, k - 1)[k - 1]
        estimates[c] = np.quantile(
            target[d <= radius], cost / (cost + 1), method="inverted_cdf"
        )
    return np.array([estimates[c] for c in counts])


def evaluate(train, test, cost):
    y = test[2]
    models = {
        "raw count": (0, 0),
        "raw value": (1, 0),
        "adjusted count": calibrate(train, cost, [0]),
        "adjusted value": calibrate(train, cost, [1]),
        "blend": calibrate(train, cost, np.linspace(0, 1, 101)),
    }
    preds = {k: predict(test, *params) for k, params in models.items()}
    preds["local count"] = count_neighbours(train, test[0], cost)
    scores = {k: loss(y, pred, cost) for k, pred in preds.items()}
    metrics = {}
    for k, pred in preds.items():
        w, b = models.get(k, (None, None))
        metrics[k] = {
            "weight": w,
            "offset": b,
            "loss": float(scores[k].mean()),
            "mae": float(abs(y - pred).mean()),
            "bias": float((pred - y).mean()),
            "shortfall_rate": float(np.mean(y > pred)),
            "mean_shortfall": float(np.maximum(y - pred, 0).mean()),
            "mean_excess": float(np.maximum(pred - y, 0).mean()),
        }
    for k in ("adjusted count", "adjusted value", "local count"):
        delta = scores["blend"] - scores[k]
        metrics[k].update(
            blend_minus_comparator=float(delta.mean()), ci95=interval(delta)
        )
    return metrics, preds


def run():
    meta = json.loads((DATA / "manifest.json").read_text())
    raw = (DATA / "filings.jsonl").read_bytes()
    if (
        meta["fields"] != FIELDS
        or hashlib.sha256(raw).hexdigest() != meta["extract_sha256"]
    ):
        raise ValueError("Unexpected source extract or schema")
    rows = [json.loads(row) for row in raw.decode().splitlines()]
    if len(rows) != meta["selected"] or len({r[0] for r in rows}) != len(rows):
        raise ValueError("Row count or unique report ID check failed")
    p, audit = panel(rows)
    a, b, c = p.values()
    train_ids, train = pairs(a, b)
    ids, test = pairs(b, c)
    results = {
        "audit": audit,
        "train": len(train_ids),
        "test": len(ids),
        "repeated": len(set(ids) & set(train_ids)),
        "eligible_unmatched": len(b) - len(ids),
        "seed": SEED,
        "models": {},
    }
    predictions = {}
    for cost in (1, 2, 4, 9):
        stats, pred = evaluate(train, test, cost)
        results["models"][cost] = stats
        predictions.update({f"{k} {cost}x": v for k, v in pred.items()})
    gap = np.array([r["value"] - r["count"] for r in c.values()])
    results["cross_section"] = {
        "n": len(c),
        "gap_median": float(np.median(gap)),
        "at_least_10_above": int(sum(gap >= 10)),
        "at_least_10_below": int(sum(gap <= -10)),
        "above_even_with_rounding": int(sum(gap >= 11)),
        "below_even_with_rounding": int(sum(gap <= -11)),
    }
    groups = {
        "seen in calibration": [i in a for i in ids],
        "new to calibration": [i not in a for i in ids],
        "prior payments >= 1m": [sum(b[i]["amounts"]) >= 1_000_000 for i in ids],
        "prior payments < 1m": [sum(b[i]["amounts"]) < 1_000_000 for i in ids],
        "prior gap >= 10 pp absolute": abs(test[0] - test[1]) >= 10,
    }
    results["subgroups"] = {}
    for group, mask in groups.items():
        results["subgroups"][group] = dict(
            n=int(sum(mask)),
            **{
                name: float(abs(values[mask] - test[2][mask]).mean())
                if any(mask)
                else None
                for name, values in predictions.items()
                if name.endswith(" 1x")
            },
        )
    OUT.mkdir(exist_ok=True)
    (OUT / "summary.json").write_text(
        json.dumps(results, indent=2, allow_nan=False) + "\n"
    )
    with (OUT / "holdout.csv").open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(
            [
                "company_number",
                "prior_report",
                "outcome_report",
                "prior_count_pct",
                "prior_value_pct",
                "actual_value_pct",
                *predictions,
            ]
        )
        for j, i in enumerate(ids):
            writer.writerow(
                [
                    i,
                    b[i]["id"],
                    c[i]["id"],
                    *test[:, j],
                    *(v[j] for v in predictions.values()),
                ]
            )
    return p, results


if __name__ == "__main__":
    run()
