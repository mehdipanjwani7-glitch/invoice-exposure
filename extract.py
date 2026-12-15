"""Project the official register onto the fields needed for replication."""

import csv
import hashlib
import json
import sys
from pathlib import Path

SOURCE = "https://check-payment-practices.service.gov.uk/export/csv/"
PERIODS = {
    ("2025-01-01", "2025-06-30"): "2025-08-31",
    ("2025-07-01", "2025-12-31"): "2026-02-28",
    ("2026-01-01", "2026-06-30"): "2026-08-31",
}
FIELDS = [
    "Report Id",
    "Company number",
    "Company",
    "Start date",
    "End date",
    "Filing date",
    "Policy Regime",
    "Qualifying contracts in reporting period",
    "Payments made in reporting period",
    "Average time to pay",
]
for prefix in ("%", "Total value"):
    for period in ("within 30 days", "between 31 and 60 days", "later than 60 days"):
        FIELDS.append(
            prefix + (" Invoices" if prefix == "%" else " invoices") + " paid " + period
        )


def extract(path, target):
    target.mkdir(exist_ok=False)
    rows = []
    with path.open(encoding="utf-8-sig", newline="") as src:
        reader = csv.DictReader(src)
        if not set(FIELDS).issubset(reader.fieldnames):
            raise ValueError("Register schema changed")
        for count, row in enumerate(reader, 1):
            if (row["Start date"], row["End date"]) in PERIODS:
                rows.append([row[k] for k in FIELDS])
    if not rows:
        raise ValueError("No matching reporting windows")
    output = target / "filings.jsonl"
    with output.open("w", encoding="utf8", newline="\n") as f:
        for row in sorted(rows):
            print(json.dumps(row, ensure_ascii=False), file=f)
    meta = {
        "source": SOURCE,
        "rows": count,
        "selected": len(rows),
        "fields": FIELDS,
        "source_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "extract_sha256": hashlib.sha256(output.read_bytes()).hexdigest(),
    }
    (target / "manifest.json").write_text(json.dumps(meta, indent=2) + "\n")


if __name__ == "__main__":
    extract(Path(sys.argv[1]), Path(sys.argv[2]))
