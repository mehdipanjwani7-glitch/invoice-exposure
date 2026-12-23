# After Sixty

**Muhammad Mehdi · UK trade credit and working capital · December 2026**

[Explore 2,754 companies](https://mehdipanjwani7-glitch.github.io/invoice-exposure/) · [Research design](METHODS.md) · [Company results](results/holdout.csv) · [Replication data](data/manifest.json)

A supplier sees that 5% of a buyer’s invoices were paid after 60 days. Should the supplier budget for 5% of its money to take that long?

For [Vospers Motor House](https://check-payment-practices.service.gov.uk/report/105997), those invoices represented **£46.1m of £256.1m**, or **18.01%** of payments by value. In the [following six months](https://check-payment-practices.service.gov.uk/report/112571), the value share was 17.88%. Using the earlier count share for a hypothetical £100,000 batch would have left about £12,879 uncovered if the batch followed the buyer’s overall mix.

The same shortcut in reverse can be expensive. [Hachette UK](https://check-payment-practices.service.gov.uk/report/105834) went from 21.63% of value beyond day 60 to [0.16%](https://check-payment-practices.service.gov.uk/report/112962). A buffer based on the earlier value would have been far too large. The examples illustrate different outcomes. Neither is evidence of a breach of payment terms.

**[Could missing reports reverse the result?](RESEARCH.md)** Even the worst completion of all 304 missing outcomes leaves the prior-value rule ahead by 0.94 percentage points of mean absolute error.

## What the backtest found

The study compares six ways to estimate the proportion of money paid beyond day 60. The rules were fitted on 2,517 matched UK companies across the two halves of 2025. The evaluation used the following period, January to June 2026, with 2,754 matched companies. The February information cutoff makes this an estimate during the period.

| Rule | Mean absolute error, percentage points |
|---|---:|
| Carry forward the invoice count share | 6.72 |
| Use similar companies by count share | 6.56 |
| Carry forward the pound share | 5.04 |
| Blend the count and pound shares | **4.96** |

**The practical gain came from checking the pounds.** Carrying forward value reduced error by about 25% compared with count. Blending added only 0.09 percentage points of improvement using unrounded results. Under a fourfold penalty for shortfalls, the comparison with an adjusted value-only rule was inconclusive.

## Try the decision

Open the [interactive study](https://mehdipanjwani7-glitch.github.io/invoice-exposure/#00496634), change the invoice batch and compare equal costs with a fourfold shortfall penalty. Check the reported amounts below the chart, then switch to [Hachette](https://mehdipanjwani7-glitch.github.io/invoice-exposure/#02020173). The page also runs offline from [docs/index.html](docs/index.html) after downloading. Calculations stay in the browser.

The register covers payments made during a period. It omits still-unpaid invoices from these bands. A supplier needs its own aged receivables, terms and disputes before using the scenario for a funding decision. [Methods and sensitivity checks](METHODS.md) explain the assumptions, selection effects, uncertainty intervals and full results.

## Reproduce

Tested with Python 3.14 and NumPy 2.4.6. Run from the repository root.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python build.py
.venv/bin/python -m unittest -v
git diff --exit-code -- results docs
```

The build verifies the frozen extract, writes [summary statistics](results/summary.json), records each company’s estimates in the CSV and generates the standalone page. Import company numbers as text to preserve leading zeros. To audit the extraction with a newly downloaded UK register, run `python3 extract.py register.csv comparison` and compare the resulting manifest. The live register changes, so a later download may differ.

Source data contain public sector information licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). [Department for Business and Trade payment practices register](https://check-payment-practices.service.gov.uk/export/), retrieved 15 December 2026. The analysis and scenarios are independent.
