# After Sixty · Research design

Muhammad Mehdi · 15 December 2026

## The question

Would a supplier estimating the share of a buyer’s payments made beyond day 60 do better with the prior **pound share**, the **invoice count share**, or both? A second decision concerns the cost of reserving too little liquidity relative to too much.

The [Department for Business and Trade’s reporting guidance](https://www.gov.uk/government/publications/business-payment-practices-and-performance-reporting-requirements/duty-to-report-guidance-to-reporting-on-payment-practices-and-performance) defines three elapsed-time bands for payments made in a period. Its measures of performance against agreed terms answer a different question. A 70-day payment can be within terms. A 40-day payment can miss a due date. Neither the timing bands nor the count shares identify the invoice-level due dates, the stock of unpaid receivables or a supplier’s collection curve.

[DBT’s 2025 statistical commentary](https://www.gov.uk/government/statistics/large-businesses-payment-practices-and-performance-statistics-2025/large-businesses-payment-practices-and-performance-statistics-2025-commentary) reports aggregate patterns and discusses variation beneath averages. Prior studies examine [customer and supplier responses to transparency](https://doi.org/10.1111/1475-679X.12521) and [whether disclosure reduces late payment](https://doi.org/10.1287/mnsc.2024.06586). This study asks about the incremental predictive information in payment size within an individual buyer. There is no policy counterfactual or causal estimate here.

## Building an auditable panel

The [public register](https://check-payment-practices.service.gov.uk/export/) supplied 117,316 rows on 15 December 2026. The [manifest](data/manifest.json) records column order and SHA-256 digests. The committed JSON lines contain only the 16 required fields for the three exact windows. Company numbers remain strings. The report ID opens the original filing at `https://check-payment-practices.service.gov.uk/report/{id}`.

| Exact window | Filing cutoff | Rows | Usable companies | Role |
|---|---|---:|---:|---|
| Jan–Jun 2025 | 31 Aug 2025 | 3,817 | 2,751 | Calibration inputs |
| Jul–Dec 2025 | 28 Feb 2026 | 3,673 | 3,058 | Calibration outcomes and evaluation inputs |
| Jan–Jun 2026 | 31 Aug 2026 | 3,598 | 3,152 | Evaluation outcomes |

The two-month filing windows are research choices. They do not determine legal compliance. Require a filing on or after period end and by the cutoff, reporting regime 2 or 3, qualifying contracts, payments, valid identifiers, non-negative integer fields, count shares summing to 100 and positive total value. Exclude positive count shares paired with zero reported pounds. A rounded zero count can coexist with positive pounds. Reject obviously impossible low means using 31 and 61 as minimum days in the last two bands, allowing one percentage point per count band and one day on the mean. That is a coarse screen, not validation of every return. Exclude all otherwise eligible duplicate company-period records. [Exclusion counts](results/summary.json) use the first failing rule.

Match legal entities by company number. The first pair supplies 2,517 calibration observations. The second supplies 2,754 evaluation observations. Of the 3,058 eligible prior entities, 304 lack an eligible outcome. No missing outcome is coded as zero. Each matched company receives equal weight. No subsidiary consolidation is inferred.

The evaluation is a retrospective **nowcast** as of 28 February 2026. The target period had already begun. Earlier data could have been revised or withdrawn before the December download. Filing-date filters cannot restore a historical register vintage. This is a temporal split with one evaluation period, not a prospective or pre-registered trial.

## Measuring the difference

Let C be the reported percentage of payments made at 61+ days, and A, B and D the pounds paid in 0–30, 31–60 and 61+ days. Compute V = 100D / (A + B + D). Both C and V refer to payments made in the period. The outcome Y is next period’s V.

With unrounded counts and positive groups, the ratio of the mean amount in the last band to the mean elsewhere is V(100−C) / [C(100−V)]. It follows by dividing each group’s share of pounds by its share of invoices. Rounding makes this unstable near 0 and 100. The analysis therefore works in percentage points. Among 3,152 eligible H1 2026 companies, the median V−C was zero. Still, 291 were at least ten points above and 239 at least ten below. Allowing an adverse one-point count shift leaves 268 and 211 respectively. A rounded-zero median can hide material exposure in both directions.

## Rules and validation

The unadjusted comparators carry forward C or V. A more flexible count benchmark finds the 75 nearest calibration observations by absolute count distance, includes ties and returns their empirical target quantile. This exploratory comparator was added after the first comparison. It was never used to select blend weights.

The blend starts at C + w(V−C). For each w from 0 to 1 in steps of 0.01, add the calibration residual quantile at r/(1+r), using the inverse empirical distribution. Clip predictions to [0,100]. Select the candidate with lowest calibration loss, breaking ties towards lower w. Fixing w to 0 or 1 gives the adjusted single-input comparators. Weights, offsets and peer outcomes use calibration data only. The offset minimises the unbounded asymmetric loss for each weight. Clipping can change the optimum, so this is a specified grid procedure without a claim of global optimality.

For estimate q, the loss is r × max(Y−q, 0) + max(q−Y, 0). It measures weighted percentage points. Equal costs give absolute error. A ratio of four means a point of shortfall costs four times a point of excess. It implies an 80th-percentile target under this loss. The achieved frequency must be tested.

| Shortfall multiplier | Value weight | Offset (pp) | Blend loss | Adjusted value loss | Actual above blend | Paired 95% interval, blend minus adjusted value |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 85% | −0.096 | 4.956 | 5.042 | 47.9% | −0.139 to −0.033 |
| 2 | 90% | +0.696 | 7.420 | 7.484 | 35.0% | −0.116 to −0.013 |
| 4 | 91% | +2.786 | 11.352 | 11.391 | 20.8% | −0.109 to +0.029 |
| 9 | 90% | +6.880 | 18.127 | 18.242 | 10.5% | −0.246 to +0.011 |

Compare losses within a row. The paired percentile bootstrap resamples 2,754 company differences with replacement 5,000 times using seed 60421. It conditions on fitted rules and assumes independent companies. Common ownership and economic shocks may narrow intervals artificially. Intervals exclude model-selection uncertainty and have no multiple-comparison adjustment.

Of 2,754 companies, 466 were absent from calibration. For this subgroup, count, value and blend errors were 6.82, 5.29 and 5.11 points. For the 114 companies reporting under £1m of prior payments, value and blend errors rose to 12.31 and 12.30. This is payment volume, not a classification of a business as an SME. The 453 cases with a prior gap of at least ten points had errors of 18.02 for count and 10.51 for value. Subgroups are descriptive.

## Treasury application and limits

For an illustrative invoice batch S, reserve S × q/100. Simple carrying cost is reserve × annual decimal rate × assumed extra days / 365. This implicitly treats a supplier’s batch like the buyer’s reported aggregate and assumes the entire allowance is funded throughout the extra period. The register cannot establish either assumption. It conditions on eventual payment within a period, whereas forecasting cash receipts from invoices issued in a period requires an invoice cohort, including open balances.

A treasury team should reconcile the customer account to the receivables control account, confirm disputes and credit notes, separate agreed terms and currency, and backtest against its own dated receipts and undrawn facility. Before adoption, freeze new register vintages, repeat through multiple cycles and compare against internal ageing schedules. Test the effect of related entities and the actual cost of unused capacity. The public data alone cannot justify a credit limit, an impairment allowance or a finding of misconduct.
