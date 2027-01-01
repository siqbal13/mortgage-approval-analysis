# New Jersey HMDA: model comparison

## Cohort and complete cases

The starting milestone 2 cohort has **69,107 applications**, including **5,973 denials (8.64%)**. It contains only originated and denied New Jersey home-purchase applications satisfying the milestone 2 property and loan filters.

After requiring debt-to-income, loan-to-value, and income, **65,686 applications** remain: **5,519 denied (8.40%)** and **60,167 originated**. We exclude literal `NA`, `Exempt`, and blank values for these fields, not unusual but valid numeric values.

| Exclusion | Originated | Denied | Total |
| --- | ---: | ---: | ---: |
| Missing debt-to-income ratio | 685 | 170 | 855 |
| Missing loan-to-value ratio | 1,895 | 288 | 2,183 |
| Missing reported income | 758 | 74 | 832 |
| Missing at least one (union) | 2,967 | 454 | 3,421 |

Field counts overlap; the union counts each excluded application once.

| Exact missing-field combination | Originated | Denied | Total |
| --- | ---: | ---: | ---: |
| debt-to-income ratio | 379 | 103 | 482 |
| debt-to-income ratio, reported income | 190 | 33 | 223 |
| debt-to-income ratio, loan-to-value ratio | 53 | 25 | 78 |
| debt-to-income ratio, loan-to-value ratio, reported income | 63 | 9 | 72 |
| reported income | 503 | 30 | 533 |
| loan-to-value ratio | 1,777 | 252 | 2,029 |
| loan-to-value ratio, reported income | 2 | 2 | 4 |

## Approach

The target is action 3 (denied), compared only with action 1 (originated). The feature allowlist is debt-to-income, loan-to-value, income, loan amount, loan type, loan term, preapproval, total units, and county. The comparison without debt-to-income removes only that field and uses exactly the same complete cases and splits. Demographics, property value, lender ID, census tract, denial reasons, interest rate, loan costs, purchaser type, and other post-decision fields are excluded.

A fixed seed (42) creates a stratified 80% training / 20% held-out test split. The training portion is stratified again into 75% fit and 25% validation (60% / 20% / 20% overall). Preprocessing and estimators are fitted only on the fit split. Missing optional numeric values are imputed using fit-split medians; missing categories are explicit, numeric features are scaled, and categorical features are one-hot encoded. Debt-to-income uses its original public categories, including reported ranges and integer values, rather than inventing exact values for ranges.

Each threshold maximizes F1 on the validation split only; the held-out test set is never used to choose a threshold or fit preprocessing. The no-skill baseline assigns every row the fit-split denial prevalence and uses a validation-selected threshold. Because its scores are constant, that threshold labels everyone denied: its 100% recall is not evidence of predictive skill. This threshold is illustrative, not a recommended lending rule.

| Split | Rows | Denied | Denial rate |
| --- | ---: | ---: | ---: |
| Fit | 39,411 | 3,311 | 8.40% |
| Validation | 13,137 | 1,104 | 8.40% |
| Test | 13,138 | 1,104 | 8.40% |

## Held-out test results

Precision and recall use each validation-selected threshold. PR AUC is non-interpolated average precision (AP); the no-skill AP equals test prevalence. ROC AUC uses scores rather than the threshold. Brier score measures probability error (lower is better). Calibration curves compare mean predicted probability with observed denial rate in ten equal-width bins; the counts below show where estimates are based on few cases.

| Model | Threshold | Precision | Recall | PR AUC (AP) | ROC AUC | Brier |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| No-skill baseline | 0.0840 | 0.084 | 1.000 | 0.084 | 0.500 | 0.077 |
| Logistic regression with DTI | 0.2308 | 0.534 | 0.365 | 0.443 | 0.761 | 0.060 |
| Logistic regression without DTI | 0.1090 | 0.148 | 0.315 | 0.139 | 0.645 | 0.075 |
| Gradient boosting with DTI | 0.1991 | 0.675 | 0.387 | 0.511 | 0.805 | 0.054 |
| Gradient boosting without DTI | 0.1643 | 0.327 | 0.302 | 0.291 | 0.739 | 0.069 |

![Held-out precision-recall and calibration curves](charts/model_evaluation.png)

### Calibration bin details

Intervals are left-inclusive and right-exclusive, except the final interval includes 1. Empty bins are omitted. Small bins have unstable observed rates.

| Model | Predicted interval | Rows | Mean predicted | Observed denial rate |
| --- | --- | ---: | ---: | ---: |
| No-skill baseline | [0.0, 0.1) | 13,138 | 0.084 | 0.084 |
| Logistic regression with DTI | [0.0, 0.1) | 11,312 | 0.049 | 0.048 |
| Logistic regression with DTI | [0.1, 0.2) | 794 | 0.140 | 0.131 |
| Logistic regression with DTI | [0.2, 0.3) | 567 | 0.242 | 0.224 |
| Logistic regression with DTI | [0.3, 0.4) | 138 | 0.331 | 0.413 |
| Logistic regression with DTI | [0.4, 0.5) | 26 | 0.446 | 0.615 |
| Logistic regression with DTI | [0.5, 0.6) | 5 | 0.588 | 0.200 |
| Logistic regression with DTI | [0.6, 0.7) | 9 | 0.653 | 0.444 |
| Logistic regression with DTI | [0.7, 0.8) | 30 | 0.756 | 0.333 |
| Logistic regression with DTI | [0.8, 0.9) | 104 | 0.869 | 0.904 |
| Logistic regression with DTI | [0.9, 1.0] | 153 | 0.923 | 0.935 |
| Logistic regression without DTI | [0.0, 0.1) | 10,065 | 0.066 | 0.065 |
| Logistic regression without DTI | [0.1, 0.2) | 2,716 | 0.131 | 0.135 |
| Logistic regression without DTI | [0.2, 0.3) | 308 | 0.235 | 0.218 |
| Logistic regression without DTI | [0.3, 0.4) | 40 | 0.356 | 0.275 |
| Logistic regression without DTI | [0.4, 0.5) | 8 | 0.461 | 0.125 |
| Logistic regression without DTI | [0.5, 0.6) | 1 | 0.509 | 0.000 |
| Gradient boosting with DTI | [0.0, 0.1) | 10,882 | 0.045 | 0.043 |
| Gradient boosting with DTI | [0.1, 0.2) | 1,629 | 0.128 | 0.128 |
| Gradient boosting with DTI | [0.2, 0.3) | 117 | 0.234 | 0.222 |
| Gradient boosting with DTI | [0.3, 0.4) | 35 | 0.343 | 0.086 |
| Gradient boosting with DTI | [0.4, 0.5) | 31 | 0.454 | 0.516 |
| Gradient boosting with DTI | [0.5, 0.6) | 31 | 0.555 | 0.710 |
| Gradient boosting with DTI | [0.6, 0.7) | 40 | 0.655 | 0.750 |
| Gradient boosting with DTI | [0.7, 0.8) | 103 | 0.751 | 0.767 |
| Gradient boosting with DTI | [0.8, 0.9) | 57 | 0.866 | 0.842 |
| Gradient boosting with DTI | [0.9, 1.0] | 213 | 0.952 | 0.953 |
| Gradient boosting without DTI | [0.0, 0.1) | 9,954 | 0.053 | 0.051 |
| Gradient boosting without DTI | [0.1, 0.2) | 2,534 | 0.133 | 0.137 |
| Gradient boosting without DTI | [0.2, 0.3) | 366 | 0.243 | 0.260 |
| Gradient boosting without DTI | [0.3, 0.4) | 95 | 0.344 | 0.389 |
| Gradient boosting without DTI | [0.4, 0.5) | 52 | 0.447 | 0.500 |
| Gradient boosting without DTI | [0.5, 0.6) | 40 | 0.549 | 0.575 |
| Gradient boosting without DTI | [0.6, 0.7) | 48 | 0.648 | 0.750 |
| Gradient boosting without DTI | [0.7, 0.8) | 31 | 0.741 | 0.806 |
| Gradient boosting without DTI | [0.8, 0.9) | 18 | 0.844 | 0.722 |

## What drives the predictions?

The following features caused the largest measured drops in validation average precision when shuffled, one field at a time. Numbers are drops in average-precision percentage points, not changes in individual denial risk. This is model reliance, not a causal effect or proof of how lenders made decisions. The same fixed-seed, stratified validation sample (at most 6,000 rows) and three shuffles per feature are used for each model.

- **Logistic regression with DTI:** debt-to-income ratio (+31.7 points), loan type (+3.9 points), preapproval (+2.3 points); validation sample n=6,000.
- **Logistic regression without DTI:** number of units (+3.1 points), loan type (+1.9 points), preapproval (+1.4 points); validation sample n=6,000.
- **Gradient boosting with DTI:** debt-to-income ratio (+38.1 points), loan type (+10.9 points), loan-to-value ratio (+3.2 points); validation sample n=6,000.
- **Gradient boosting without DTI:** reported income (+20.0 points), loan amount (+17.5 points), loan-to-value ratio (+3.5 points); validation sample n=6,000.

## Limits

This is a research comparison, not a lending or underwriting tool. The cohort excludes other application outcomes and records with unconfirmed filter values; complete-case exclusions may change its composition. HMDA does not provide credit scores or all underwriting context. Some allowed fields, especially debt-to-income, loan-to-value, and loan term, may reflect information relied on during the credit decision and may not be available at an earlier prediction time; missingness itself may vary by outcome. County can also act as a proxy for protected characteristics. A random holdout from the same year does not establish performance in future years or new lenders. No result proves causation or discrimination.

Source CSV SHA-256: `62ba3fadaca19196464442bc3250899caf79b285f9bab208e6254fb0a11211fa`
