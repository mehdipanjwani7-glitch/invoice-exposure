# After Sixty · Pound Days

[Return to the combined trade credit study](../README.md)

**How much longer does the money wait than the average payment?**

[Search the UK register snapshot](https://mehdipanjwani7-glitch.github.io/invoice-exposure/pound-days/) · [Read the methods](METHODS.md) · [Download the results](../docs/pound-days/evidence.csv) · [Inspect consecutive filings](../docs/pound-days/pairs.csv)

[![In one UK filing, 1% of payments represented 82.17% of pounds paid, all after day 60.](../docs/pound-days/figure.svg)](https://mehdipanjwani7-glitch.github.io/invoice-exposure/pound-days/#116557)

A supplier negotiating a large order sees an average payment time of 21 days. Can they use that number to forecast when the money arrives? In [this filing](https://check-payment-practices.service.gov.uk/report/116557), the average pound had to wait at least **54.30 days**. The company's [previous filing](https://check-payment-practices.service.gov.uk/report/109464) shows a similar pattern, with 20 days per payment and a minimum of 51.24 days per pound.

The gap can arise when larger payments take longer. It can also reflect different contract terms or business lines. Neither filing tells us that any particular supplier was paid late.

## What the public data reveal

Of **14,863 eligible reports** from 5,993 companies, **41 reports from 30 companies** imply a gap of at least ten days even after rounding allowances. That is about 0.28% of the sample. The test is deliberately conservative and misses gaps when the published time bands are too wide.

- **29** still clear ten days under a stress that can move up to 5% of paid value between bands.
- **34** imply an average payment after day 60 at least ten times the size of the average payment by day 60.
- **Seven companies** clear ten days in consecutive periods. There are 11 repeating pairs.

These are findings from self-reported filings. The comparison covers settled payments only. It cannot measure balances outstanding, contractual default or the timing of a specific order.

## Try it on a customer

1. Search the [explorer](https://mehdipanjwani7-glitch.github.io/invoice-exposure/pound-days/#search) by name or company number. Confirm the legal entity and period.
2. Compare the green, gold and rust bands. Switch periods to see whether large payments repeatedly sit in the longest band.
3. Where the difference matters, ask for settlement history on invoices comparable to the proposed order, including contract terms. Check the ledger before changing a credit limit.

## Reconstruct the example

| Days from receipt or notice | Share by count | Paid |
|---|---:|---:|
| Up to 30 | 95% | £60,450,000 |
| 31–60 | 4% | £188,210,000 |
| 61+ | 1% | £1,146,210,000 |

Give the first band zero days and the others 31 and 61 days. Multiply each by pounds paid and divide by £1,394,870,000. Even after weakening the floor for possible rounding in each band and allowing the reported mean to rise to 22 days, the gap is at least **32.30 days**. The actual wait per pound cannot be recovered from these bands alone.

[Derivation, exclusions, sensitivity tests and prior research](METHODS.md) · [Machine-readable results](results.json)

## Reproduce the research

First run [the combined build](../README.md#reproduce) at the repository root. For a timing-only rerun, use Python 3.11 or newer inside the `pound-days/` directory. The build, SQL replication and tests use only the standard library. No API key or internet connection is needed.

```sh
python3 build.py
python3 verify.py
python3 -m unittest -v
git diff --exit-code -- ../docs/pound-days results.json
```

Open `../docs/pound-days/index.html` directly. The snapshot and explorer work offline. The optional `python3 check_reports.py` uses curl to compare the 41 selected observations with their live DBT pages. All 41 matched on 23 December 2026. A future live report may change.

[Source fields and SHA-256 digests](data/manifest.json) · [Frozen observations](data/reports.jsonl) · [Independent SQLite checks](verify.py) · [Tests](test_study.py)

To inspect a new vintage, save the [current CSV](https://check-payment-practices.service.gov.uk/export/csv/) locally and run `python3 extract.py /path/to/export.csv /path/to/new-directory`. The output directory must be new. Keep vintages separate. The sample cutoff and editorial checks intentionally lock this edition to its snapshot. Import company numbers as text to preserve leading zeros.

## Attribution

Muhammad Mehdi · Accounting and Finance · 23 December 2026

Contains public sector information from the [Department for Business and Trade payment practices register](https://check-payment-practices.service.gov.uk/export/) licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). The calculations and interpretation are independent of DBT.
