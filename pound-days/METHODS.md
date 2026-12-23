# When equal weighting hides the timing of cash

Muhammad Mehdi · Research design and replication notes · 23 December 2026

## Decision and prior work

A supplier has a proposed large order and a buyer's average settlement time. Should the supplier obtain a separate history for big orders before agreeing a credit limit? The decision is particularly sensitive to a small number of high-value payments.

The [UK reporting guidance](https://www.gov.uk/government/publications/business-payment-practices-and-performance-reporting-requirements/duty-to-report-guidance-to-reporting-on-payment-practices-and-performance) defines the average over qualifying payments made. Each one has equal weight. It also specifies total pounds paid by elapsed time for relevant financial years starting from January 2025. Those totals allow a question about **duration** even though payment dates at invoice level are unavailable.

[Grewal, Mohan and Pérez-Cavazos (2024)](https://doi.org/10.1111/1475-679X.12521) study how payment transparency affects supplier relationships. The [government statistical commentary](https://www.gov.uk/government/statistics/large-businesses-payment-practices-and-performance-statistics-2025/large-businesses-payment-practices-and-performance-statistics-2025-commentary) discusses performance including lateness against agreed terms. [After Sixty](https://github.com/mehdipanjwani7-glitch/invoice-exposure) forecasts a future share. This study asks how large a difference between two means is unavoidable *in the same filing*, conditional on the published figures.

The research process began with the decision, inspected actual filings and looked for counterexamples to the usefulness of an equal-weight average as a cash proxy. The thresholds, example and filters were selected after examining the data. This is exploratory work. The featured example is deliberately extreme. The contribution here is a reproducible register-wide application and a test a supplier can rerun. The underlying inequalities are elementary.

## 1. Units and identification

Let each settled payment have positive value V and nonnegative elapsed calendar days T. The published mean estimates E[T] where each payment receives one vote. The target is E[VT]/E[V]. Their difference is Cov(V,T)/E[V] using population moments over payments. A strictly positive lower bound implies a positive within-filing association. It gives no reason for that association.

Let A, B and C be pounds paid by 30 days, at 31–60 days and from day 61. Replacing each T by its band minimum gives

$$L_0=\frac{31B+61C}{A+B+C}.$$

Using zero in the first band is conservative even when day one applies. Every extra day adds nonnegative pound-days. No midpoint or assumed final payment day is needed. This bound may be loose because the count mean offers additional information. With positive value in the open band, the three value totals alone supply no finite upper bound.

Allow £1 absolute error per reported total. Write d for the published average and allow a full day above it. A valid lower bound on the difference is

$$G=\frac{31\max(0,B-1)+61\max(0,C-1)}{A+B+C+3}-(d+1).$$

Numerator and denominator are stressed separately to make the comparison weaker. These tolerances are assumptions, not estimates of reporting error. A negative G is inconclusive. The ten-day test compares exact integers before any display rounding. A day is an elapsed day from invoice receipt or relevant notice. It need not be a day overdue. Outstanding invoices lie outside this calculation.

## 2. Why a few payments matter

Let z be the reported percentage by count in the final band. For actual proportion p in that band, the ratio of mean size after day 60 to mean size by day 60 is (C/(A+B)) × (1−p)/p using true totals. The latter factor decreases in p. Allow z to be one percentage point too low and use the same £1 band allowances. The ratio is at least

$$R=\frac{(C-1)(99-z)}{(A+B+2)(z+1)}.$$

Suppress this result if C ≤ 1, A+B ≤ 2 or z ≥ 99. Even a displayed 0% can conceal a small nonzero count. The size ratio assumes the same observation unit and positive values across both tables. Partial settlements, inconsistent grouping, netting or reporting mistakes could undermine that interpretation. In 34 of the 41 ten-day filings R is at least ten. This does not identify the size or delay of any specific invoice.

## 3. Sample and exclusions

The [DBT export](https://check-payment-practices.service.gov.uk/export/) retrieved 23 December 2026 contained 117,445 rows. The [manifest](data/manifest.json) records raw and reduced file digests, field order and counts. Only Regime-2 and Regime-3 records enter the extract. Keep company numbers as strings including leading zeros. Only the 16 fields used here are distributed. No signatory or free-text terms are carried over.

| First applicable reason | Reports removed |
|---|---:|
| No qualifying contracts or payments indicated | 1,225 |
| Start before 2025 or dates outside start ≤ end ≤ filed ≤ snapshot | 51 |
| Outside 150–210 days inclusive | 198 |
| Count percentages do not sum to 100 or a positive count share has zero value | 84 |
| Under £1m paid across bands | 749 |
| Reported mean below a necessary count minimum after allowances | 43 |
| Repeated company, start and end in the extract | 205 |
| **Retained from 17,418** | **14,863** |

The code also checks identifier formats and nonnegative integer fields. The duration filter targets approximately half-year returns. The size filter focuses on material flows and removes small totals that may reflect percentages entered as currency. Neither filter guarantees quality. Count percentages rounded independently can legitimately miss a total of 100. Excluding these reduces coverage. The duplicate rule drops every otherwise eligible row in a duplicated window to avoid picking a preferred submission.

For the consistency check let x be the reported percentage paid by day 30. At least max(0,99−x)% must wait 31 days or more, allowing one point for rounding. At least max(0,z−1)% must wait an additional 30 days. Exclude if their combined contribution to the count mean exceeds d+1. This is a necessary condition. Passing it cannot verify the filing.

## 4. Attempts to overturn the result

| Sample | Reports | G ≥ 10 | G ≥ 10 after moving up to 5% of value |
|---|---:|---:|---:|
| Eligible | 14,863 | 41 | 29 |
| Latest eligible end per company | 5,993 | 13 | 8 |
| At least £10m paid | 12,199 | 39 | 27 |
| All count shares positive | 13,417 | 38 | 27 |
| Period ending in 2025 | 7,456 | 26 | 19 |
| Period ending in 2026 | 7,407 | 15 | 10 |

The last column permits reallocation of up to 5% of total value across bands at fixed total. The endpoint weights range from 0 to 61, so the floor can fall by at most 61 × 0.05 = 3.05 days. This is a sufficient test. For some filings there is too little tail value to attain the full reduction. The test leaves the count mean unchanged. It cannot protect against arbitrary unit errors or missing payments.

| Required difference in days | 1 | 5 | 10 | 15 | 20 | 30 |
|---|---:|---:|---:|---:|---:|---:|
| Reports clearing threshold | 214 | 99 | 41 | 23 | 12 | 3 |

There are 268 strictly positive floors after allowances. Ten reports combine d ≤ 30 with a value floor strictly above 45 before display rounding. This is a descriptive comparison. These thresholds have no statutory significance.

Within each company, sort eligible records by end, start and report ID as text. Count consecutive rows only when the second starts the day after the first ends. Of 8,680 pairs, 27 begin with G ≥ 10. Eleven repeat it across seven distinct companies. Pairs may overlap. Latest means latest eligible in the extract. The counts do not estimate causal effects, transition probabilities for an unseen supplier or UK-wide prevalence.

## 5. Audit trail and failure conditions

[verify.py](verify.py) uses SQLite window functions and integer comparisons on the same snapshot without importing the main implementation. It compares report identities, inputs, displayed floors, classifications, sensitivity results and consecutive pairs. This checks implementation agreement using common data and assumptions. The live check compared company number, reported days, three totals and three count percentages with individual government pages for 41 of 41 ten-day reports on 23 December 2026. The pages and export come from the same register. Later revisions or HTML changes could affect a rerun.

If a ledger with payment dates is available, first reconcile the period, population and band totals. Compute sum of amount × elapsed days divided by total amount. A ledger mean below the floor calls for checking population, amount units, clock definitions and the assumed tolerances before using the finding. A ledger could also show that large transactions belong to unrelated suppliers or have longer contractual terms. In either case the filing alone cannot price an individual order.

The next external test would compare supplier-specific cash forecasts with and without separate size bands on new, unseen ledgers. No forecast improvement, loss avoided, wrongdoing or financing cost is inferred here.
