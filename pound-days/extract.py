"""Freeze a minimal numeric and issuer extract from a DBT payments CSV."""

import csv
import hashlib
import json
import sys
from pathlib import Path

FIELDS = [
    "Report Id",
    "Company number",
    "Company",
    "Policy Regime",
    "Start date",
    "End date",
    "Filing date",
    "Qualifying contracts in reporting period",
    "Payments made in reporting period",
    "Average time to pay",
]
for prefix in ("Total value invoices", "% Invoices"):
    FIELDS += [
        prefix + " paid " + k
        for k in ("within 30 days", "between 31 and 60 days", "later than 60 days")
    ]


def digest(p):
    with p.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def freeze(src, dst):
    dst.mkdir(parents=True, exist_ok=False)
    records = []
    with src.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if not set(FIELDS) <= set(reader.fieldnames):
            raise ValueError("Schema change")
        for i, r in enumerate(reader, 1):
            if r["Policy Regime"] in ("Regime-2", "Regime-3"):
                records.append([r[k] for k in FIELDS])
    target = dst / "reports.jsonl"
    with target.open("w", encoding="utf-8", newline="\n") as f:
        for r in sorted(records):
            print(json.dumps(r, ensure_ascii=False, separators=(",", ":")), file=f)
    meta = {
        "source": "https://check-payment-practices.service.gov.uk/export/csv/",
        "rows": i,
        "selected": len(records),
        "columns": FIELDS,
        "sha256": digest(src),
        "extract_sha256": digest(target),
    }
    (dst / "manifest.json").write_text(json.dumps(meta, indent=2) + "\n")


if __name__ == "__main__":
    freeze(Path(sys.argv[1]), Path(sys.argv[2]))
