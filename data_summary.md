# 2025 New Jersey HMDA data summary

Downloaded (UTC): 2027-01-01T16:54:43+00:00

Home-purchase applications with action 1 (originated) or 3 (denied).
Rates are denied / (originated + denied); action 2 and other outcomes are excluded.

- Rows: **91,445**
- Originated: **81,024**
- Denied: **10,421**
- Denial rate: **11.40%**

## Subgroups

### Lien Status

| Category | Rows | Denied | Denial rate |
| --- | ---: | ---: | ---: |
| First lien | 87,857 | 9,262 | 10.54% |
| Subordinate lien | 3,588 | 1,159 | 32.30% |

### Occupancy Type

| Category | Rows | Denied | Denial rate |
| --- | ---: | ---: | ---: |
| Principal residence | 75,621 | 8,218 | 10.87% |
| Second residence | 3,055 | 285 | 9.33% |
| Investment property | 12,769 | 1,918 | 15.02% |

### Loan Type

| Category | Rows | Denied | Denial rate |
| --- | ---: | ---: | ---: |
| Conventional | 76,817 | 8,456 | 11.01% |
| FHA-insured | 11,341 | 1,617 | 14.26% |
| VA-guaranteed | 3,054 | 309 | 10.12% |
| USDA RHS/FSA-guaranteed | 233 | 39 | 16.74% |

### Construction Method

| Category | Rows | Denied | Denial rate |
| --- | ---: | ---: | ---: |
| Site-built | 89,902 | 9,607 | 10.69% |
| Manufactured home | 1,543 | 814 | 52.75% |

## Missingness and reporting codes

Counts are shown separately for blank, literal `NA`, and literal `Exempt` values.
These codes can mean not applicable or exempt from reporting rather than missing at random.
Other field-specific numeric reporting codes are not counted here; consult the data dictionary.

| Column | Blank | NA | Exempt |
| --- | ---: | ---: | ---: |
| activity_year | 0 | 0 | 0 |
| lei | 0 | 0 | 0 |
| derived_msa-md | 0 | 0 | 0 |
| state_code | 0 | 0 | 0 |
| county_code | 0 | 633 | 0 |
| census_tract | 0 | 765 | 0 |
| conforming_loan_limit | 0 | 432 | 0 |
| derived_loan_product_type | 0 | 0 | 0 |
| derived_dwelling_category | 0 | 0 | 0 |
| derived_ethnicity | 0 | 0 | 0 |
| derived_race | 0 | 0 | 0 |
| derived_sex | 0 | 0 | 0 |
| action_taken | 0 | 0 | 0 |
| purchaser_type | 0 | 0 | 0 |
| preapproval | 0 | 0 | 0 |
| loan_type | 0 | 0 | 0 |
| loan_purpose | 0 | 0 | 0 |
| lien_status | 0 | 0 | 0 |
| reverse_mortgage | 0 | 0 | 0 |
| open-end_line_of_credit | 0 | 0 | 0 |
| business_or_commercial_purpose | 0 | 0 | 0 |
| loan_amount | 0 | 0 | 0 |
| loan_to_value_ratio | 0 | 4,178 | 1,399 |
| interest_rate | 0 | 10,517 | 1,399 |
| rate_spread | 0 | 19,800 | 1,399 |
| hoepa_status | 0 | 0 | 0 |
| total_loan_costs | 0 | 22,641 | 1,414 |
| total_points_and_fees | 0 | 89,441 | 1,414 |
| origination_charges | 0 | 21,685 | 1,403 |
| discount_points | 38,893 | 23,237 | 1,403 |
| lender_credits | 40,248 | 22,952 | 1,403 |
| loan_term | 0 | 87 | 1,385 |
| prepayment_penalty_term | 0 | 89,214 | 1,399 |
| intro_rate_period | 0 | 79,188 | 1,399 |
| negative_amortization | 0 | 0 | 0 |
| interest_only_payment | 0 | 0 | 0 |
| balloon_payment | 0 | 0 | 0 |
| other_nonamortizing_features | 0 | 0 | 0 |
| property_value | 0 | 1,480 | 1,399 |
| construction_method | 0 | 0 | 0 |
| occupancy_type | 0 | 0 | 0 |
| manufactured_home_secured_property_type | 0 | 0 | 0 |
| manufactured_home_land_property_interest | 0 | 0 | 0 |
| total_units | 0 | 0 | 0 |
| multifamily_affordable_units | 0 | 89,752 | 1,399 |
| income | 0 | 7,888 | 0 |
| debt_to_income_ratio | 0 | 8,431 | 1,399 |
| applicant_credit_score_type | 0 | 0 | 0 |
| co-applicant_credit_score_type | 0 | 0 | 0 |
| applicant_ethnicity-1 | 33 | 0 | 0 |
| applicant_ethnicity-2 | 85,580 | 0 | 0 |
| applicant_ethnicity-3 | 91,263 | 0 | 0 |
| applicant_ethnicity-4 | 91,439 | 0 | 0 |
| applicant_ethnicity-5 | 91,442 | 0 | 0 |
| co-applicant_ethnicity-1 | 14 | 0 | 0 |
| co-applicant_ethnicity-2 | 88,938 | 0 | 0 |
| co-applicant_ethnicity-3 | 91,392 | 0 | 0 |
| co-applicant_ethnicity-4 | 91,441 | 0 | 0 |
| co-applicant_ethnicity-5 | 91,444 | 0 | 0 |
| applicant_ethnicity_observed | 0 | 0 | 0 |
| co-applicant_ethnicity_observed | 0 | 0 | 0 |
| applicant_race-1 | 24 | 0 | 0 |
| applicant_race-2 | 81,852 | 0 | 0 |
| applicant_race-3 | 91,000 | 0 | 0 |
| applicant_race-4 | 91,420 | 0 | 0 |
| applicant_race-5 | 91,437 | 0 | 0 |
| co-applicant_race-1 | 7 | 0 | 0 |
| co-applicant_race-2 | 87,159 | 0 | 0 |
| co-applicant_race-3 | 91,268 | 0 | 0 |
| co-applicant_race-4 | 91,430 | 0 | 0 |
| co-applicant_race-5 | 91,441 | 0 | 0 |
| applicant_race_observed | 0 | 0 | 0 |
| co-applicant_race_observed | 0 | 0 | 0 |
| applicant_sex | 0 | 0 | 0 |
| co-applicant_sex | 0 | 0 | 0 |
| applicant_sex_observed | 0 | 0 | 0 |
| co-applicant_sex_observed | 0 | 0 | 0 |
| applicant_age | 0 | 0 | 0 |
| co-applicant_age | 0 | 0 | 0 |
| applicant_age_above_62 | 0 | 4,805 | 0 |
| co-applicant_age_above_62 | 0 | 49,180 | 0 |
| submission_of_application | 0 | 0 | 0 |
| initially_payable_to_institution | 0 | 0 | 0 |
| aus-1 | 0 | 0 | 0 |
| aus-2 | 83,388 | 0 | 0 |
| aus-3 | 88,621 | 0 | 0 |
| aus-4 | 90,536 | 0 | 0 |
| aus-5 | 90,603 | 0 | 0 |
| denial_reason-1 | 0 | 0 | 0 |
| denial_reason-2 | 89,096 | 0 | 0 |
| denial_reason-3 | 90,986 | 0 | 0 |
| denial_reason-4 | 91,347 | 0 | 0 |
| tract_population | 0 | 0 | 0 |
| tract_minority_population_percent | 0 | 0 | 0 |
| ffiec_msa_md_median_family_income | 0 | 0 | 0 |
| tract_to_msa_income_percentage | 0 | 0 | 0 |
| tract_owner_occupied_units | 0 | 0 | 0 |
| tract_one_to_four_family_homes | 0 | 0 | 0 |
| tract_median_age_of_housing_units | 0 | 0 | 0 |

## Candidate fields

These are possible descriptive fields, not a vetted predictor list. Availability at the
time of application and the effect of reporting codes require review before any modeling.
Race, ethnicity, and sex are sensitive demographic attributes; descriptive differences
alone do not establish discrimination.

- `loan_amount`: Loan or application amount, publicly disclosed as an interval midpoint.
- `income`: Gross annual applicant income relied on, in thousands of dollars.
- `debt_to_income_ratio`: Debt-to-income ratio reported in ranges or as a value.
- `loan_to_value_ratio`: Ratio of loan amount to property value.
- `property_value`: Property value relied on, publicly disclosed as an interval midpoint.
- `loan_type`: Conventional, FHA, VA, or USDA RHS/FSA loan.
- `loan_purpose`: Purpose of the loan; this cohort is home purchase only.
- `lien_status`: Whether the loan is secured by a first or subordinate lien.
- `occupancy_type`: Principal residence, second residence, or investment property.
- `construction_method`: Site-built or manufactured dwelling.
- `total_units`: Number of individual dwelling units in the property.
- `loan_term`: Loan term in months.
- `preapproval`: Whether the application involved a preapproval request.
- `applicant_age`: Applicant age, reported in ranges for privacy.
- `applicant_sex`: Reported applicant sex, including reporting or availability codes.
- `applicant_race-1`: First reported applicant race category.
- `applicant_ethnicity-1`: First reported applicant ethnicity category.
- `co-applicant_age`: Co-applicant age, reported in ranges for privacy.
- `county_code`: County FIPS code for the property.
- `census_tract`: Census tract identifier for the property.
- `lei`: Legal entity identifier for the reporting lender.

## Outcome and leakage risks

Exclude the outcome and post-decision or outcome-dependent fields from future predictors.
This list is not exhaustive; verify timing and missingness of every proposed feature.

- `action_taken`: Outcome/target, not a predictor.
- `denial_reason-1`: Denial reason recorded after denial.
- `denial_reason-2`: Denial reason recorded after denial.
- `denial_reason-3`: Denial reason recorded after denial.
- `denial_reason-4`: Denial reason recorded after denial.
- `interest_rate`: Interest rate associated with the covered loan; outcome-dependent.
- `rate_spread`: Rate spread on the covered loan; outcome-dependent.
- `hoepa_status`: High-cost mortgage status is reported for originated loans.
- `total_loan_costs`: Loan costs reported for applicable originated loans.
- `total_points_and_fees`: Points and fees reported for applicable originated loans.
- `origination_charges`: Origination charges reported for applicable originated loans.
- `discount_points`: Discount points reported for applicable originated loans.
- `lender_credits`: Lender credits reported for applicable originated loans.
- `purchaser_type`: Type of purchaser if an originated loan is sold.

Source and field definitions: [FFIEC public LAR data fields](https://ffiec.cfpb.gov/documentation/publications/loan-level-datasets/lar-data-fields/).
