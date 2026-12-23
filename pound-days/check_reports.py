"""Optional live cross-check. Only aggregate pass/fail results and public IDs are retained."""

import csv
import re
import subprocess
import time
from html.parser import HTMLParser
from pathlib import Path


class Text(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []

    def handle_data(self, data):
        self.parts.append(data)


def check(r, page):
    parser = Text()
    parser.feed(page)
    text = " ".join(" ".join(parser.parts).split())
    section = text.split("Payment statistics")[-1].split("Late and disputed")[0]
    day = re.search(r"invoices:\s*(\d+)\s*day", section)
    totals = re.findall(r"£([\d,]+)", section)
    counts = re.findall(r"(\d+)%", section.split("Invoices paid:")[-1])
    actual = [day[1] if day else "", *(n.replace(",", "") for n in totals), *counts]
    expected = [r[k] for k in ("days", "early", "middle", "tail", "p30", "p60", "p61")]
    return "Company number: " + r["company"] in text and actual == expected


if __name__ == "__main__":
    with Path("../docs/pound-days/evidence.csv").open() as f:
        reports = [r for r in csv.DictReader(f) if r["ten"] == "True"]
    errors = []
    for r in reports:
        rid = r["id"]
        if not rid.isdecimal():
            raise ValueError("Invalid identifier")
        url = "https://check-payment-practices.service.gov.uk/report/" + rid
        response = subprocess.run(
            ["curl", "--retry", "1", "-fsSL", "--max-time", "18", url],
            check=False,
            capture_output=True,
        )
        if response.returncode or not check(r, response.stdout.decode("utf8")):
            errors.append(rid)
        time.sleep(0.65)
    print(
        f"{len(reports) - len(errors)} of {len(reports)} pages matched. Unverified IDs {errors}"
    )
    if errors:
        raise SystemExit(1)
