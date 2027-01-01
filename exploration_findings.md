# New Jersey HMDA: exploration findings

## Three key findings

1. **Debt-to-income:** The denial rate was **86.86%** for ratios above 60% (n=1,492), versus **4.79%** for ratios from 20% to under 30% (n=8,710).
2. **Income:** The denial rate was **32.18%** for reported income below $50,000 (n=1,591), versus **6.03%** for income of $200,000 or more (n=22,098).
3. **Loan-to-value:** The denial rate was **14.27%** for ratios of at least 100% (n=3,594), versus **6.05%** for ratios below 60% (n=7,996).

These are unadjusted associations; they do not establish cause or discrimination.

## Scope and limitations

The source is the 2025 New Jersey home-purchase snapshot downloaded for milestone 1: only originated and denied applications are included. Approved-but-not-accepted, withdrawn, and preapproval denials are not included. Every denial rate is denied / (originated + denied) within the stated group. Excluded exempt or unknown filter values may make the final cohort less representative.
The filters retain **69,107 of 91,445 applications**; 5,973 were denied (8.64%).

HMDA omits credit scores and other underwriting context. Values may be unavailable, exempt, or modified for privacy; loan and property values are disclosed as interval midpoints. These are descriptive associations, not causal effects or proof of discrimination. No model is fitted.

Source CSV SHA-256: `62ba3fadaca19196464442bc3250899caf79b285f9bab208e6254fb0a11211fa`

## Sequential filter counts

Known excluded values fail the stated criterion. Unclassified values, including code `1111` (exempt), are excluded because eligibility cannot be confirmed.
Counts are sequential, not independent; a row removed earlier is not counted again.

| Filter | Before | Known excluded | Unclassified excluded | Removed | Remaining |
| --- | ---: | ---: | ---: | ---: | ---: |
| First lien | 91,445 | 3,588 | 0 | 3,588 | 87,857 |
| Site-built | 87,857 | 1,506 | 0 | 1,506 | 86,351 |
| Principal residence | 86,351 | 15,516 | 0 | 15,516 | 70,835 |
| One to four units | 70,835 | 5 | 0 | 5 | 70,830 |
| Not a reverse mortgage | 70,830 | 14 | 709 (1111: 709) | 723 | 70,107 |
| Not an open-end line of credit | 70,107 | 817 | 0 | 817 | 69,290 |
| Not business or commercial purpose | 69,290 | 152 | 31 (1111: 31) | 183 | 69,107 |

Final outcomes: **63,134 originated** and **5,973 denied**.

## Missingness by outcome

Each percentage uses all originated or all denied rows in the filtered cohort as its denominator. `NA`, `Exempt`, and blank are literal separate values, not interchangeable; other field-specific numeric reporting codes are not included in these counts. Differences can indicate data availability or reporting practices, not necessarily leakage.
Candidate fields below are descriptive possibilities, not an approved predictor list; timing must be reviewed before any modeling. A difference of at least one percentage point in `NA` shares is flagged for review, not treated as proof of leakage. Loan purpose, lien status, occupancy, and construction are constant after filtering.

### Candidate fields

| Field | NA originated | NA denied | Exempt originated | Exempt denied | Blank originated | Blank denied | Timing / leakage flag |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `loan_amount` | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | Review timing |
| `income` | 758 (1.20%) | 74 (1.24%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | Review timing |
| `debt_to_income_ratio` | 685 (1.08%) | 170 (2.85%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | Review timing; NA gap ≥1 percentage point |
| `loan_to_value_ratio` | 1,895 (3.00%) | 288 (4.82%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | Review timing; NA gap ≥1 percentage point |
| `property_value` | 306 (0.48%) | 255 (4.27%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | Review timing; NA gap ≥1 percentage point |
| `loan_type` | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | Review timing |
| `loan_purpose` | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | Constant in this cohort |
| `lien_status` | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | Constant in this cohort |
| `occupancy_type` | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | Constant in this cohort |
| `construction_method` | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | Constant in this cohort |
| `total_units` | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | Review timing |
| `loan_term` | 8 (0.01%) | 33 (0.55%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | Review timing |
| `preapproval` | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | Review timing |
| `county_code` | 32 (0.05%) | 19 (0.32%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | Review timing |
| `census_tract` | 38 (0.06%) | 25 (0.42%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | Review timing |
| `lei` | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | Review timing |

### Outcome and known leakage fields — exclude from future predictors

The outcome, denial reasons, interest rate, rate spread, HOEPA status, loan costs, and purchaser type are post-decision or outcome-dependent. Some encode missingness using numeric codes rather than `NA` or `Exempt`; a zero below does not mean they are safe.
Interest rate was `NA` for 100.00% of denied applications versus 0.01% of originated applications; it must not be used as a predictor.

| Field | NA originated | NA denied | Exempt originated | Exempt denied | Blank originated | Blank denied |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `action_taken` | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| `denial_reason-1` | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| `denial_reason-2` | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 63,134 (100.00%) | 4,672 (78.22%) |
| `denial_reason-3` | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 63,134 (100.00%) | 5,760 (96.43%) |
| `denial_reason-4` | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 63,134 (100.00%) | 5,954 (99.68%) |
| `interest_rate` | 5 (0.01%) | 5,973 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| `rate_spread` | 141 (0.22%) | 5,973 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| `hoepa_status` | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| `total_loan_costs` | 890 (1.41%) | 5,973 (100.00%) | 11 (0.02%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| `total_points_and_fees` | 62,956 (99.72%) | 5,973 (100.00%) | 11 (0.02%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| `origination_charges` | 287 (0.45%) | 5,973 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| `discount_points` | 1,749 (2.77%) | 5,973 (100.00%) | 0 (0.00%) | 0 (0.00%) | 35,416 (56.10%) | 0 (0.00%) |
| `lender_credits` | 1,428 (2.26%) | 5,973 (100.00%) | 0 (0.00%) | 0 (0.00%) | 36,751 (58.21%) | 0 (0.00%) |
| `purchaser_type` | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |

## Denial-rate charts

Bars start at zero; `n` is the group denominator. Missing categories are retained when present. Debt-to-income uses the public ranges and combines reported integers 36–49 into the labeled intervals. Income is in thousands of dollars; other fixed interval boundaries are shown on the charts. The reported loan-to-value field reflects total debt secured by the property relative to its value. Small groups can yield unstable rates. Groups with fewer than 100 records are marked `small n` on the charts.

- **Small group:** USDA RHS/FSA loan type has 68 records.
- **Small group:** NA county has 51 records.

### Debt-to-income ratio

![Debt-to-income ratio denial rates](charts/dti.png)

### Loan-to-value ratio

![Loan-to-value ratio denial rates](charts/ltv.png)

### Applicant income ($ thousands)

![Applicant income ($ thousands) denial rates](charts/income.png)

### Loan amount

![Loan amount denial rates](charts/amount.png)

### Loan type

![Loan type denial rates](charts/loan_type.png)

### Property county

![Property county denial rates](charts/county.png)

## Separate demographic description — not model features

Race, ethnicity, sex, and age are excluded from the candidate-feature list and must not be used as model features. The race, ethnicity, and sex categories are FFIEC-derived application-level categories that can combine applicant and co-applicant responses; `Joint` is not a single-person identity. Age refers to the applicant and `8888` means not applicable. Missing and free-text-only groups remain visible. Small counts are unstable. These unadjusted comparisons cannot establish causation, individual treatment, or discrimination.

### Derived race

| Category | Rows | Denied | Denial rate |
| --- | ---: | ---: | ---: |
| 2 or more minority races | 163 | 22 | 13.50% |
| American Indian or Alaska Native | 218 | 33 | 15.14% |
| Asian | 10,011 | 932 | 9.31% |
| Black or African American | 5,345 | 879 | 16.45% |
| Free Form Text Only | 14 | 5 | 35.71% |
| Joint | 1,773 | 119 | 6.71% |
| Native Hawaiian or Other Pacific Islander | 73 | 9 | 12.33% |
| Race Not Available | 10,724 | 1,151 | 10.73% |
| White | 40,786 | 2,823 | 6.92% |

### Derived ethnicity

| Category | Rows | Denied | Denial rate |
| --- | ---: | ---: | ---: |
| Ethnicity Not Available | 8,718 | 897 | 10.29% |
| Free Form Text Only | 22 | 4 | 18.18% |
| Hispanic or Latino | 9,633 | 1,163 | 12.07% |
| Joint | 2,347 | 137 | 5.84% |
| Not Hispanic or Latino | 48,387 | 3,772 | 7.80% |

### Derived sex

| Category | Rows | Denied | Denial rate |
| --- | ---: | ---: | ---: |
| Female | 14,157 | 1,392 | 9.83% |
| Joint | 29,368 | 1,927 | 6.56% |
| Male | 22,288 | 2,253 | 10.11% |
| Sex Not Available | 3,294 | 401 | 12.17% |

### Applicant age

| Category | Rows | Denied | Denial rate |
| --- | ---: | ---: | ---: |
| 25-34 | 24,049 | 1,674 | 6.96% |
| 35-44 | 21,552 | 1,836 | 8.52% |
| 45-54 | 11,033 | 1,145 | 10.38% |
| 55-64 | 6,765 | 770 | 11.38% |
| 65-74 | 2,884 | 239 | 8.29% |
| 8888 | 15 | 3 | 20.00% |
| &lt;25 | 2,044 | 224 | 10.96% |
| &gt;74 | 765 | 82 | 10.72% |

Sources: [2025 filing instructions](https://ffiec.cfpb.gov/documentation/fig/2025/overview), [public LAR field definitions](https://ffiec.cfpb.gov/documentation/publications/loan-level-datasets/lar-data-fields/), and [derived-field methodology](https://ffiec.cfpb.gov/documentation/publications/general/derived-data-fields/).
