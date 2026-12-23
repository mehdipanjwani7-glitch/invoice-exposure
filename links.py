"""Match identical payment records across the two register snapshots."""

import csv
import json
from pathlib import Path


def join(root=Path(".")):
    def records(path):
        with (root / path).open(encoding="utf8") as stream:
            return {r[0]: r for r in map(json.loads, stream)}

    forecast = records("data/filings.jsonl")
    duration = records("pound-days/data/reports.jsonl")
    with (root / "docs/pound-days/evidence.csv").open() as f:
        eligible = {r["id"] for r in csv.DictReader(f)}
    links = {}
    with (root / "results/holdout.csv").open() as f:
        for row in csv.DictReader(f):
            co = row["company_number"]
            for label in ("prior_report", "outcome_report"):
                rid = row[label]
                if rid not in eligible:
                    continue
                a, b = forecast[rid], duration[rid]
                # Fields are in different orders. Registered names may change.
                aligned = b[:3] + b[4:7] + [b[3]] + b[7:10] + b[13:16] + b[10:13]
                if a[1] != co or a[:2] + a[3:] != aligned[:2] + aligned[3:]:
                    raise ValueError(f"Inconsistent report {rid} across snapshots")
                if rid in links:
                    raise ValueError(f"Duplicate link to report {rid}")
                links[rid] = co
    return links
