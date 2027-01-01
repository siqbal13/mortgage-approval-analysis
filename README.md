# New Jersey mortgage denial analysis

Which factors are associated with mortgage denials in New Jersey? This portfolio
project uses public Home Mortgage Disclosure Act (HMDA) data. Milestone 1
downloads and describes the data; it does not fit a model.

## Data and scope

- **2025** is the latest year listed in the [FFIEC Data Browser API documentation](https://ffiec.cfpb.gov/documentation/api/data-browser/).
- The full cohort includes New Jersey home-purchase applications with action
  1 (originated) or 3 (denied), across all lien, occupancy, loan and
  construction types. Approved-but-not-accepted applications (action 2),
  denied preapproval requests (action 7), and all other outcomes are excluded.
- The denial rate is denied / (originated + denied), not the denial rate for
  all applications. The 2025 Data Browser uses the snapshot dataset.
- Initial download: **2027-01-01 UTC**. The precise download time for the
  current summary appears in [data_summary.md](data_summary.md).

## Reproduce

Requires Python 3.8 or newer and an internet connection; no paid services or
third-party packages are needed.

```sh
python3 download_hmda.py
```

The script calls the [official CSV endpoint](https://ffiec.cfpb.gov/documentation/api/data-browser/)
with `years=2025`, `states=NJ`, `loan_purposes=1`, and `actions_taken=1,3`.
It checks the resulting cohort and writes the downloaded CSV to
`data/hmda_2025_nj_home_purchase.csv` and an aggregate report to
[data_summary.md](data_summary.md). The entire `data/` directory is ignored
by Git. Re-running downloads the source again and replaces the CSV and report;
the report records that run's download time.

The report includes subgroup counts and denial rates, field-level missingness
and reporting codes, candidate-field descriptions, and leakage warnings. In
particular, exclude the outcome, denial reasons, interest rate, rate spread,
loan costs, purchaser type and other outcome-dependent fields from future
predictors. Review all other fields for when they become available before
modeling. See the [public LAR field definitions](https://ffiec.cfpb.gov/documentation/publications/loan-level-datasets/lar-data-fields/)
and [2025 filing instructions](https://ffiec.cfpb.gov/documentation/fig/2025/overview)
for definitions and codes.

## Limits

HMDA does not cover every lender or mortgage application, and this analysis
excludes outcomes other than originated and denied. Public data redact actual
credit scores and modify some fields to protect privacy; other underwriting
information may also be unavailable. Missing, exempt, and not-applicable
values have distinct meanings. Observed differences are **associations**, not
proof of causation or discrimination; they cannot establish why any particular
application was denied.

## Milestone 2: exploration

Install the free plotting dependency and generate the exploration report and
charts from the existing local download:

```sh
python3 -m pip install -r requirements.txt
python3 explore_hmda.py
```

See [exploration_findings.md](exploration_findings.md) for sequential filter
counts, outcome-specific missingness, leakage flags, charts, and a separate
demographic description. The script writes aggregate PNG charts to `charts/`;
it does not export a filtered row-level dataset or fit a model. Race, ethnicity,
sex, and age are not candidate model features.

## Milestone 3: model comparison

After installing the requirements above and downloading the milestone 1 data,
run `python3 model_hmda.py`. It starts with the milestone 2 cohort, reports
complete-case exclusions, and compares logistic regression and gradient
boosting with and without debt-to-income against a constant-prevalence
baseline. Thresholds are chosen on training-only validation data; evaluation
uses a separate held-out test set. See [modeling_findings.md](modeling_findings.md)
and `charts/model_evaluation.png` for aggregate results.

![Held-out calibration curves for the model comparison](charts/calibration.png)

Some calibration bins contain very few applications, so their observed rates
are unstable. The [modeling findings](modeling_findings.md) list each bin's count.

This is a research comparison, not a lending or underwriting tool. Some fields
may be available only during the credit decision, and county can proxy
protected characteristics. Predictions and feature importance do not prove
causation or discrimination.

## Milestone 4: local results page

The [static results page](site/index.html) presents aggregate 2025 findings
and model results. From the repository root, preview it locally with:

```sh
python3 -m http.server 8765 --bind 127.0.0.1 --directory site
```

Open `http://127.0.0.1:8765/`. The server exposes only the `site/` directory,
not the downloaded data. To reproduce the results and charts, run
`python3 download_hmda.py`, install `requirements.txt`, then run
`python3 explore_hmda.py` and `python3 model_hmda.py`. The fixed 2025 snapshot
and cohort checks are described in the reports. This page is for research, not
an approval calculator or lending tool.
