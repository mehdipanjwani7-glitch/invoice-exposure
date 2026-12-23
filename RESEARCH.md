# Could missing reports reverse the result?

Muhammad Mehdi · 23 December 2026

**Even the worst completion of all 304 missing outcomes leaves the prior-value rule ahead by 0.94 percentage points of mean absolute error.** The best completion gives 2.08 points. This is a statement about the 3,058 eligible prior reports under a hypothetical outcome for every firm.

## Why missing outcomes need a different test

The original comparison holds out the first half of 2026. Its 2,754 matched companies may be selective. The bootstrap in the main study resamples matched companies. It cannot tell us what would happen if the missing companies had systematically different outcomes.

For each company let c be the prior count share, v the prior value share and y the following value share, all in percentage points. Define the gain as |c − y| − |v − y|. The reverse triangle inequality bounds the gain between −|c − v| and +|c − v|. Both endpoints are feasible in the unrestricted interval [0,100], at y = c and y = v. Add the observed gains and subtract or add the missing absolute spreads, then divide by the full eligible prior count. The endpoints are sharp under independent choice of each missing outcome.

| Prior cohort | Matched | Unmatched | Lower gain | Upper gain |
|---|---:|---:|---:|---:|
| Jan–Jun 2025 | 2,517 | 234 | 0.75 | 1.80 |
| Jul–Dec 2025 | 2,754 | 304 | 0.94 | 2.08 |
| Second cohort also present in the first | 2,288 | 229 | 1.07 | 2.03 |
| Second cohort new to calibration | 466 | 75 | 0.33 | 2.29 |

These are identification bounds under stated assumptions. They have no confidence level. Some firms may have ceased trading or made no qualifying payments, leaving the actual ratio undefined. The stress test imputes a hypothetical share in those cases. The inference does not extend to excluded prior filings, reporting errors, future periods or the fitted blend. The method follows the logic of [Horowitz and Manski on incomplete data](https://www.sciencedirect.com/science/article/pii/S030440760500062X). The tests compare the formula with all 10,201 integer outcome pairs in a two-firm example.

## Reproduction

Follow the [setup instructions](README.md), then run `python3 build.py` and `python3 -m unittest -v` at the repository root. [Analysis code](attrition.py) · [Computed results](research.json) · [Tests](test_research.py)
