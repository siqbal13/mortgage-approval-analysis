#!/usr/bin/env python3
"""Download and summarize the 2025 New Jersey home-purchase HMDA cohort."""

import csv
import os
import sys
import tempfile
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen


ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
RAW_PATH = DATA_DIR / "hmda_2025_nj_home_purchase.csv"
REPORT_PATH = ROOT / "data_summary.md"
ENDPOINT = "https://ffiec.cfpb.gov/v2/data-browser-api/view/csv"
PARAMETERS = {
    "years": "2025",
    "states": "NJ",
    "loan_purposes": "1",
    "actions_taken": "1,3",
}
GROUPS = {
    "lien_status": {"1": "First lien", "2": "Subordinate lien"},
    "occupancy_type": {
        "1": "Principal residence",
        "2": "Second residence",
        "3": "Investment property",
    },
    "loan_type": {
        "1": "Conventional",
        "2": "FHA-insured",
        "3": "VA-guaranteed",
        "4": "USDA RHS/FSA-guaranteed",
    },
    "construction_method": {"1": "Site-built", "2": "Manufactured home"},
}
REQUIRED = {
    "activity_year",
    "state_code",
    "loan_purpose",
    "action_taken",
    *GROUPS,
}

# Descriptions refer to public LAR fields, not a claim that every field is
# available at application time.
CANDIDATES = {
    "loan_amount": "Loan or application amount, publicly disclosed as an interval midpoint.",
    "income": "Gross annual applicant income relied on, in thousands of dollars.",
    "debt_to_income_ratio": "Debt-to-income ratio reported in ranges or as a value.",
    "loan_to_value_ratio": "Ratio of loan amount to property value.",
    "property_value": "Property value relied on, publicly disclosed as an interval midpoint.",
    "loan_type": "Conventional, FHA, VA, or USDA RHS/FSA loan.",
    "loan_purpose": "Purpose of the loan; this cohort is home purchase only.",
    "lien_status": "Whether the loan is secured by a first or subordinate lien.",
    "occupancy_type": "Principal residence, second residence, or investment property.",
    "construction_method": "Site-built or manufactured dwelling.",
    "total_units": "Number of individual dwelling units in the property.",
    "loan_term": "Loan term in months.",
    "preapproval": "Whether the application involved a preapproval request.",
    "applicant_age": "Applicant age, reported in ranges for privacy.",
    "applicant_sex": "Reported applicant sex, including reporting or availability codes.",
    "applicant_race-1": "First reported applicant race category.",
    "applicant_ethnicity-1": "First reported applicant ethnicity category.",
    "co-applicant_age": "Co-applicant age, reported in ranges for privacy.",
    "county_code": "County FIPS code for the property.",
    "census_tract": "Census tract identifier for the property.",
    "lei": "Legal entity identifier for the reporting lender.",
}
LEAKAGE = {
    "action_taken": "Outcome/target, not a predictor.",
    "denial_reason-1": "Denial reason recorded after denial.",
    "denial_reason-2": "Denial reason recorded after denial.",
    "denial_reason-3": "Denial reason recorded after denial.",
    "denial_reason-4": "Denial reason recorded after denial.",
    "interest_rate": "Interest rate associated with the covered loan; outcome-dependent.",
    "rate_spread": "Rate spread on the covered loan; outcome-dependent.",
    "hoepa_status": "High-cost mortgage status is reported for originated loans.",
    "total_loan_costs": "Loan costs reported for applicable originated loans.",
    "total_points_and_fees": "Points and fees reported for applicable originated loans.",
    "origination_charges": "Origination charges reported for applicable originated loans.",
    "discount_points": "Discount points reported for applicable originated loans.",
    "lender_credits": "Lender credits reported for applicable originated loans.",
    "purchaser_type": "Type of purchaser if an originated loan is sold.",
}


def download(destination):
    """Stream to a temporary file, checking the advertised length if present."""
    url = ENDPOINT + "?" + urlencode(PARAMETERS)
    with urlopen(url, timeout=180) as response, destination.open("wb") as out:
        expected = response.headers.get("Content-Length")
        count = 0
        while chunk := response.read(1024 * 1024):
            count += len(chunk)
            out.write(chunk)
    if expected is not None and count != int(expected):
        raise ValueError(f"Incomplete download: expected {expected} bytes, got {count}")
    if count == 0:
        raise ValueError("The API returned an empty response")


def summarize(path):
    missing = {}
    groups = {name: {} for name in GROUPS}
    outcomes = Counter()
    with path.open(newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        fields = reader.fieldnames
        if not fields or len(fields) != len(set(fields)):
            raise ValueError("CSV headers are missing or duplicated")
        absent = REQUIRED - set(fields)
        if absent:
            raise ValueError(f"CSV is missing required columns: {', '.join(sorted(absent))}")
        missing = {field: Counter() for field in fields}
        for row_number, row in enumerate(reader, start=2):
            if None in row or any(value is None for value in row.values()):
                raise ValueError(f"Malformed CSV row {row_number}")
            expected_values = {
                "activity_year": {"2025"},
                "state_code": {"NJ"},
                "loan_purpose": {"1"},
                "action_taken": {"1", "3"},
            }
            for name, allowed in expected_values.items():
                if row[name].strip() not in allowed:
                    raise ValueError(f"Unexpected {name} at CSV row {row_number}: {row[name]!r}")
            action = row["action_taken"].strip()
            outcomes[action] += 1
            for field, value in row.items():
                normalized = value.strip().casefold()
                if normalized in ("", "na", "exempt"):
                    missing[field][normalized] += 1
            for name in GROUPS:
                code = row[name].strip()
                groups[name].setdefault(code, Counter())[action] += 1
    if not sum(outcomes.values()):
        raise ValueError("CSV contains no application rows")
    return fields, outcomes, missing, groups


def percent(numerator, denominator):
    return f"{100 * numerator / denominator:.2f}%"


def render_report(result, downloaded_at):
    fields, outcomes, missing, groups = result
    total = sum(outcomes.values())
    lines = [
        "# 2025 New Jersey HMDA data summary",
        "",
        f"Downloaded (UTC): {downloaded_at}",
        "",
        "Home-purchase applications with action 1 (originated) or 3 (denied).",
        "Rates are denied / (originated + denied); action 2 and other outcomes are excluded.",
        "",
        f"- Rows: **{total:,}**",
        f"- Originated: **{outcomes['1']:,}**",
        f"- Denied: **{outcomes['3']:,}**",
        f"- Denial rate: **{percent(outcomes['3'], total)}**",
        "",
        "## Subgroups",
        "",
    ]
    for name, labels in GROUPS.items():
        lines.extend([f"### {name.replace('_', ' ').title()}", "", "| Category | Rows | Denied | Denial rate |", "| --- | ---: | ---: | ---: |"])
        for code, counts in sorted(groups[name].items()):
            label = labels.get(code, f"Unknown code {code}" if code else "Missing")
            group_total = sum(counts.values())
            lines.append(f"| {label} | {group_total:,} | {counts['3']:,} | {percent(counts['3'], group_total)} |")
        lines.append("")
    lines.extend([
        "## Missingness and reporting codes",
        "",
        "Counts are shown separately for blank, literal `NA`, and literal `Exempt` values.",
        "These codes can mean not applicable or exempt from reporting rather than missing at random.",
        "Other field-specific numeric reporting codes are not counted here; consult the data dictionary.",
        "",
        "| Column | Blank | NA | Exempt |",
        "| --- | ---: | ---: | ---: |",
    ])
    for field in fields:
        counts = missing[field]
        lines.append(f"| {field} | {counts['']:,} | {counts['na']:,} | {counts['exempt']:,} |")
    lines.extend([
        "",
        "## Candidate fields",
        "",
        "These are possible descriptive fields, not a vetted predictor list. Availability at the",
        "time of application and the effect of reporting codes require review before any modeling.",
        "Race, ethnicity, and sex are sensitive demographic attributes; descriptive differences",
        "alone do not establish discrimination.",
        "",
    ])
    for field, description in CANDIDATES.items():
        if field in fields:
            lines.append(f"- `{field}`: {description}")
    lines.extend([
        "",
        "## Outcome and leakage risks",
        "",
        "Exclude the outcome and post-decision or outcome-dependent fields from future predictors.",
        "This list is not exhaustive; verify timing and missingness of every proposed feature.",
        "",
    ])
    for field, description in LEAKAGE.items():
        if field in fields:
            lines.append(f"- `{field}`: {description}")
    lines.extend([
        "",
        "Source and field definitions: [FFIEC public LAR data fields]"
        "(https://ffiec.cfpb.gov/documentation/publications/loan-level-datasets/lar-data-fields/).",
        "",
    ])
    return "\n".join(lines)


def main():
    DATA_DIR.mkdir(exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=DATA_DIR, prefix=".hmda-", suffix=".tmp", delete=False) as file:
        temporary = Path(file.name)
    try:
        download(temporary)
        downloaded_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        result = summarize(temporary)
        report = render_report(result, downloaded_at)
        os.replace(temporary, RAW_PATH)
        REPORT_PATH.write_text(report, encoding="utf-8")
    finally:
        temporary.unlink(missing_ok=True)
    print(f"Downloaded {RAW_PATH}")
    print(f"Wrote {REPORT_PATH}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, csv.Error) as error:
        print(f"Error: {error}", file=sys.stderr)
        sys.exit(1)
