# New Jersey mortgage denial analysis

Which factors are associated with mortgage denials in New Jersey? This
portfolio project uses public 2025 Home Mortgage Disclosure Act (HMDA) data.

## Headline findings

These are observed differences, not explanations of individual decisions:

- **Denials rose sharply when debt-to-income passed 50%.** **86.9% vs. 4.8%**:
  denied when the ratio was above 60% (1,492 applications), compared with 20%
  to under 30% (8,710 applications).
- **Denial rates differed across reported income groups.** **32.2% vs. 6.0%**:
  denied below $50,000 of reported income (1,591 applications), compared with
  $200,000 or more (22,098 applications).
- **Higher reported loan-to-value was associated with more denials.**
  **14.3% vs. 6.1%**: denied at a ratio of 100% or more (3,594 applications),
  compared with below 60% (7,996 applications).

## Best model

Gradient boosting with debt-to-income performed best, though it still missed
about 6 in 10 denials. On the held-out test set of 13,138 applications, its
precision was **0.675**, recall **0.387**, PR AUC **0.511**, ROC AUC **0.805**,
and Brier score **0.054**. Its classification threshold was chosen using
training-only validation data.

![Held-out precision–recall curves for the model comparison](site/assets/precision_recall.png)

## Data

- **2025** is the latest year listed in the [FFIEC Data Browser API documentation](https://ffiec.cfpb.gov/documentation/api/data-browser/).
- The full cohort includes New Jersey home-purchase applications with action
  1 (originated) or 3 (denied), across all lien, occupancy, loan and
  construction types. Approved-but-not-accepted applications (action 2),
  denied preapproval requests (action 7), and all other outcomes are excluded.
- The denial rate is denied / (originated + denied), not the denial rate for
  all applications. The 2025 Data Browser uses the snapshot dataset.
- Initial download: **2027-01-01 UTC**. The precise download time for the
  current summary appears in [data_summary.md](data_summary.md).

The [data summary](data_summary.md) includes subgroup counts and denial rates,
field-level missingness and reporting codes, candidate-field descriptions, and
leakage warnings. Exclude the outcome, denial reasons, interest rate, rate
spread, loan costs, purchaser type and other outcome-dependent fields from
predictors. Review all other fields for when they become available. See the
[public LAR field definitions](https://ffiec.cfpb.gov/documentation/publications/loan-level-datasets/lar-data-fields/)
and [2025 filing instructions](https://ffiec.cfpb.gov/documentation/fig/2025/overview)
for definitions and codes.

## Exploration

The filtered exploration cohort contains **69,107 applications**, including
**5,973 denials (8.64%)**. See [exploration_findings.md](exploration_findings.md)
for sequential filter counts, outcome-specific missingness, leakage flags,
charts, and a separate demographic description. Race, ethnicity, sex, and age
are not candidate model features. The exploration script writes aggregate
charts, not a filtered row-level dataset.

## Modeling

The modeling cohort contains **65,686 complete cases**, including **5,519
denials (8.40%)**. The comparison reports complete-case exclusions and tests
logistic regression and gradient boosting with and without debt-to-income
against a baseline that gives every application the same risk score. Thresholds
are chosen on training-only validation data; evaluation uses a separate
held-out test set. See [modeling_findings.md](modeling_findings.md) and
`charts/model_evaluation.png` for aggregate results.

<img src="charts/calibration.png" alt="Held-out calibration curves for the model comparison" width="480">

Some calibration bins contain very few applications, so their observed rates
are unstable. The [modeling findings](modeling_findings.md) list each bin's count.

## Results page

The [static results page](site/index.html) presents aggregate 2025 findings
and model results. The `site/` folder contains the page and its required assets.

## Limits

HMDA does not cover every lender or mortgage application, and this analysis
excludes outcomes other than originated and denied. Public data redact actual
credit scores and modify some fields to protect privacy; other underwriting
information may also be unavailable. Missing, exempt, and not-applicable
values have distinct meanings. Observed differences are **associations**, not
proof of causation or discrimination; they cannot establish why any particular
application was denied.

This is a research comparison, not a lending or underwriting tool or approval
calculator. Some fields may be available only during the credit decision, and
county can proxy protected characteristics. Predictions and feature importance
do not prove causation or discrimination. A random same-year test does not
establish performance for future years or new lenders.

## Setup and reproduction

Requires Python 3.8 or newer and an internet connection. The download uses
the standard library; exploration and modeling use the free packages in
`requirements.txt`. No paid services are required.

```sh
python3 download_hmda.py
python3 -m pip install -r requirements.txt
python3 explore_hmda.py
python3 model_hmda.py
```

The download calls the [official CSV endpoint](https://ffiec.cfpb.gov/documentation/api/data-browser/)
with `years=2025`, `states=NJ`, `loan_purposes=1`, and `actions_taken=1,3`.
It checks the cohort and writes the downloaded CSV to
`data/hmda_2025_nj_home_purchase.csv` and an aggregate report to
[data_summary.md](data_summary.md). The entire `data/` directory is ignored
by Git. Re-running the download replaces the CSV and report; the report records
that run's download time. The fixed 2025 snapshot and cohort checks are
described in the reports.

To preview the page locally from the repository root:

```sh
python3 -m http.server 8765 --bind 127.0.0.1 --directory site
```

Open `http://127.0.0.1:8765/`. The server exposes only `site/`, not the
downloaded data.
