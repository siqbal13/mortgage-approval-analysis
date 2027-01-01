#!/usr/bin/env python3
"""Explore the requested 2025 New Jersey cohort without fitting a model."""

import csv
import hashlib
import html
import math
from collections import Counter
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

from download_hmda import CANDIDATES, LEAKAGE, RAW_PATH, ROOT


REPORT = ROOT / "exploration_findings.md"
CHART_DIR = ROOT / "charts"
DEMOGRAPHIC_TERMS = ("race", "ethnicity", "sex", "age")
FEATURES = {
    name: description for name, description in CANDIDATES.items()
    if not any(term in name for term in DEMOGRAPHIC_TERMS)
}
DEMOGRAPHICS = {
    "derived_race": "Derived race",
    "derived_ethnicity": "Derived ethnicity",
    "derived_sex": "Derived sex",
    "applicant_age": "Applicant age",
}
FILTERS = [
    ("First lien", "lien_status", {"1"}, {"1", "2"}),
    ("Site-built", "construction_method", {"1"}, {"1", "2"}),
    ("Principal residence", "occupancy_type", {"1"}, {"1", "2", "3"}),
    ("One to four units", "total_units", {"1", "2", "3", "4"},
     {"1", "2", "3", "4", "5-24", "25-49", "50-99", "100-149", ">149"}),
    ("Not a reverse mortgage", "reverse_mortgage", {"2"}, {"1", "2"}),
    ("Not an open-end line of credit", "open-end_line_of_credit", {"2"}, {"1", "2"}),
    ("Not business or commercial purpose", "business_or_commercial_purpose", {"2"}, {"1", "2"}),
]
COUNTIES = dict(zip(
    (f"34{number:03d}" for number in range(1, 42, 2)),
    ("Atlantic", "Bergen", "Burlington", "Camden", "Cape May", "Cumberland",
     "Essex", "Gloucester", "Hudson", "Hunterdon", "Mercer", "Middlesex",
     "Monmouth", "Morris", "Ocean", "Passaic", "Salem", "Somerset", "Sussex",
     "Union", "Warren"),
))
LOAN_TYPES = {"1": "Conventional", "2": "FHA", "3": "VA", "4": "USDA RHS/FSA"}
SPECIAL = {"": "Blank", "NA": "NA", "EXEMPT": "Exempt"}


def special(value):
    return SPECIAL.get(value.strip().upper())


def load_data(path):
    needed = set(FEATURES) | set(LEAKAGE) | set(DEMOGRAPHICS)
    needed |= {"activity_year", "state_code", "loan_purpose", "action_taken"}
    needed |= {field for _, field, _, _ in FILTERS}
    rows = []
    with path.open(newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        if not reader.fieldnames or len(reader.fieldnames) != len(set(reader.fieldnames)):
            raise ValueError("Missing or duplicate CSV headers")
        missing = needed - set(reader.fieldnames)
        if missing:
            raise ValueError(f"Missing columns: {', '.join(sorted(missing))}")
        for line, row in enumerate(reader, 2):
            if None in row or any(value is None for value in row.values()):
                raise ValueError(f"Malformed CSV row {line}")
            if (row["activity_year"], row["state_code"], row["loan_purpose"]) != ("2025", "NJ", "1"):
                raise ValueError(f"Unexpected source cohort at CSV row {line}")
            if row["action_taken"] not in {"1", "3"}:
                raise ValueError(f"Unexpected action at CSV row {line}")
            rows.append({field: row[field].strip() for field in needed})
    if not rows:
        raise ValueError("No input rows")
    return rows


def filter_rows(rows):
    current = rows
    results = []
    for label, field, keep, known in FILTERS:
        retained = []
        excluded = 0
        unclassified = Counter()
        for row in current:
            value = row[field]
            if value in keep:
                retained.append(row)
            elif value in known:
                excluded += 1
            else:
                unclassified[value or "(blank)"] += 1
        results.append((label, len(current), excluded, unclassified, len(retained)))
        current = retained
    if not current:
        raise ValueError("No rows remain after filtering")
    return current, results


def numeric_group(value, thresholds, labels):
    label = special(value)
    if label:
        return label
    number = float(value)
    if not math.isfinite(number):
        raise ValueError(f"Invalid numeric value: {value!r}")
    for threshold, name in zip(thresholds, labels):
        if number < threshold:
            return name
    return labels[-1]


def dti_group(value):
    missing = special(value)
    if missing:
        return missing
    existing = {"<20%": "<20%", "20%-<30%": "20–<30%", "30%-<36%": "30–<36%",
                "50%-60%": "50–60%", ">60%": ">60%"}
    if value in existing:
        return existing[value]
    number = float(value)
    if not number.is_integer() or not 36 <= number <= 49:
        raise ValueError(f"Unexpected debt-to-income value: {value!r}")
    if number < 40:
        return "36–<40%"
    if number < 45:
        return "40–<45%"
    return "45–<50%"


def county_group(value):
    missing = special(value)
    if missing:
        return missing
    if value not in COUNTIES:
        raise ValueError(f"Unexpected New Jersey county code: {value!r}")
    return COUNTIES[value]


def loan_type_group(value):
    missing = special(value)
    if missing:
        return missing
    if value not in LOAN_TYPES:
        raise ValueError(f"Unexpected loan type: {value!r}")
    return LOAN_TYPES[value]


CHARTS = [
    ("dti", "Debt-to-income ratio", "debt_to_income_ratio", dti_group,
     ["<20%", "20–<30%", "30–<36%", "36–<40%", "40–<45%", "45–<50%", "50–60%", ">60%", "NA", "Exempt", "Blank"]),
    ("ltv", "Loan-to-value ratio", "loan_to_value_ratio",
     lambda value: numeric_group(value, [60, 80, 90, 100],
                                 ["<60%", "60–<80%", "80–<90%", "90–<100%", "≥100%"]),
     ["<60%", "60–<80%", "80–<90%", "90–<100%", "≥100%", "NA", "Exempt", "Blank"]),
    ("income", "Applicant income ($ thousands)", "income",
     lambda value: numeric_group(value, [50, 100, 150, 200],
                                 ["<$50k", "$50–<100k", "$100–<150k", "$150–<200k", "≥$200k"]),
     ["<$50k", "$50–<100k", "$100–<150k", "$150–<200k", "≥$200k", "NA", "Exempt", "Blank"]),
    ("amount", "Loan amount", "loan_amount",
     lambda value: numeric_group(value, [200000, 400000, 600000, 800000],
                                 ["<$200k", "$200–<400k", "$400–<600k", "$600–<800k", "≥$800k"]),
     ["<$200k", "$200–<400k", "$400–<600k", "$600–<800k", "≥$800k", "NA", "Exempt", "Blank"]),
    ("loan_type", "Loan type", "loan_type", loan_type_group,
     ["Conventional", "FHA", "VA", "USDA RHS/FSA", "NA", "Exempt", "Blank"]),
    ("county", "Property county", "county_code", county_group,
     list(COUNTIES.values()) + ["NA", "Exempt", "Blank"]),
]


def group_counts(rows, field, categorize):
    result = {}
    for row in rows:
        group = categorize(row[field])
        result.setdefault(group, Counter())[row["action_taken"]] += 1
    return result


def pct(count, denominator):
    return 100 * count / denominator if denominator else 0


def draw_chart(ax, title, grouped, ordering):
    categories = [name for name in ordering if name in grouped]
    unknown = set(grouped) - set(ordering)
    if unknown:
        raise ValueError(f"Unordered chart categories for {title}: {unknown}")
    rates = [pct(grouped[name]["3"], sum(grouped[name].values())) for name in categories]
    colors = ["#9a6700" if name in {"NA", "Exempt", "Blank"} else "#0969da" for name in categories]
    labels = [f"{name} (small n)" if sum(grouped[name].values()) < 100 else name
              for name in categories]
    bars = ax.barh(labels, rates, color=colors)
    ax.invert_yaxis()
    ax.set_title(title, loc="left", fontweight="bold")
    ax.set_xlabel("Denied / (originated + denied)")
    ax.xaxis.set_major_formatter(PercentFormatter(xmax=100))
    ax.set_xlim(0, min(100, max(5, max(rates, default=0) * 1.65)))
    ax.grid(axis="x", alpha=0.25)
    ax.set_axisbelow(True)
    for bar, name, rate in zip(bars, categories, rates):
        count = sum(grouped[name].values())
        inside = rate > 75
        x = rate - 1 if inside else rate + ax.get_xlim()[1] * 0.015
        ax.text(x, bar.get_y() + bar.get_height() / 2, f"{rate:.1f}%  (n={count:,})",
                va="center", ha="right" if inside else "left",
                color="white" if inside else "black", fontsize=8)


def save_charts(rows):
    CHART_DIR.mkdir(exist_ok=True)
    grouped_charts = {}
    overview, axes = plt.subplots(3, 2, figsize=(18, 30))
    for ax, (slug, title, field, categorize, ordering) in zip(axes.flat, CHARTS):
        grouped = group_counts(rows, field, categorize)
        if sum(sum(counts.values()) for counts in grouped.values()) != len(rows):
            raise ValueError(f"Chart {slug} does not cover the cohort")
        grouped_charts[slug] = grouped
        draw_chart(ax, title, grouped, ordering)
        height = max(4.5, len(grouped) * 0.37 + 1.7)
        figure, axis = plt.subplots(figsize=(11, height))
        draw_chart(axis, title, grouped, ordering)
        figure.tight_layout()
        figure.savefig(CHART_DIR / f"{slug}.png", dpi=150, bbox_inches="tight")
        plt.close(figure)
    overview.suptitle("New Jersey home-purchase applications: denial rates", fontsize=18, fontweight="bold")
    overview.tight_layout(rect=(0, 0, 1, 0.985))
    overview.savefig(CHART_DIR / "overview.png", dpi=150, bbox_inches="tight")
    plt.close(overview)
    return grouped_charts


def missing_comparison(rows, fields):
    outcomes = Counter(row["action_taken"] for row in rows)
    counts = {field: {"1": Counter(), "3": Counter()} for field in fields}
    for row in rows:
        for field in fields:
            label = special(row[field])
            if label:
                counts[field][row["action_taken"]][label] += 1
    return outcomes, counts


def missing_table(outcomes, counts, show_flags=False):
    header = "| Field | NA originated | NA denied | Exempt originated | Exempt denied | Blank originated | Blank denied |"
    separator = "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"
    if show_flags:
        header += " Timing / leakage flag |"
        separator += " --- |"
    lines = [header, separator]
    for field, groups in counts.items():
        cells = []
        for code in ("NA", "Exempt", "Blank"):
            for action in ("1", "3"):
                n = groups[action][code]
                cells.append(f"{n:,} ({pct(n, outcomes[action]):.2f}%)")
        line = f"| `{field}` | " + " | ".join(cells) + " |"
        if show_flags:
            constant = {"loan_purpose", "lien_status", "occupancy_type", "construction_method"}
            flag = "Constant in this cohort" if field in constant else "Review timing"
            difference = abs(pct(groups["1"]["NA"], outcomes["1"])
                             - pct(groups["3"]["NA"], outcomes["3"]))
            if difference >= 1:
                flag += "; NA gap ≥1 percentage point"
            line += f" {flag} |"
        lines.append(line)
    return lines


def markdown_group_table(grouped):
    lines = ["| Category | Rows | Denied | Denial rate |", "| --- | ---: | ---: | ---: |"]
    for label, counts in sorted(grouped.items()):
        total = sum(counts.values())
        safe_label = html.escape(label, quote=False).replace("|", "\\|") if label else "Blank"
        lines.append(f"| {safe_label} | {total:,} | {counts['3']:,} | {pct(counts['3'], total):.2f}% |")
    return lines


def render_report(rows, filters, charts, source_hash):
    outcomes, missing = missing_comparison(rows, list(FEATURES) + list(LEAKAGE))
    total = len(rows)
    dti_low = charts["dti"]["20–<30%"]
    dti_high = charts["dti"][">60%"]
    income_low = charts["income"]["<$50k"]
    income_high = charts["income"]["≥$200k"]
    ltv_low = charts["ltv"]["<60%"]
    ltv_high = charts["ltv"]["≥100%"]
    interest_na = missing["interest_rate"]
    lines = [
        "# New Jersey HMDA: exploration findings",
        "",
        "## Three key findings",
        "",
        f"1. **Debt-to-income:** The denial rate was "
        f"**{pct(dti_high['3'], sum(dti_high.values())):.2f}%** for ratios above 60% "
        f"(n={sum(dti_high.values()):,}), versus "
        f"**{pct(dti_low['3'], sum(dti_low.values())):.2f}%** for ratios from 20% "
        f"to under 30% (n={sum(dti_low.values()):,}).",
        f"2. **Income:** The denial rate was "
        f"**{pct(income_low['3'], sum(income_low.values())):.2f}%** for reported income "
        f"below $50,000 (n={sum(income_low.values()):,}), versus "
        f"**{pct(income_high['3'], sum(income_high.values())):.2f}%** for income of "
        f"$200,000 or more (n={sum(income_high.values()):,}).",
        f"3. **Loan-to-value:** The denial rate was "
        f"**{pct(ltv_high['3'], sum(ltv_high.values())):.2f}%** for ratios of at least "
        f"100% (n={sum(ltv_high.values()):,}), versus "
        f"**{pct(ltv_low['3'], sum(ltv_low.values())):.2f}%** for ratios below 60% "
        f"(n={sum(ltv_low.values()):,}).",
        "",
        "These are unadjusted associations; they do not establish cause or discrimination.",
        "",
        "## Scope and limitations",
        "",
        "The source is the 2025 New Jersey home-purchase snapshot downloaded for milestone 1: "
        "only originated and denied applications are included. Approved-but-not-accepted, "
        "withdrawn, and preapproval denials are not included. Every denial rate is denied / "
        "(originated + denied) within the stated group. Excluded exempt or unknown filter "
        "values may make the final cohort less representative.",
        f"The filters retain **{total:,} of {filters[0][1]:,} applications**; "
        f"{outcomes['3']:,} were denied ({pct(outcomes['3'], total):.2f}%).",
        "",
        "HMDA omits credit scores and other underwriting context. Values may be unavailable, "
        "exempt, or modified for privacy; loan and property values are disclosed as interval "
        "midpoints. These are descriptive associations, not causal effects or proof of "
        "discrimination. No model is fitted.",
        "",
        f"Source CSV SHA-256: `{source_hash}`",
        "",
        "## Sequential filter counts",
        "",
        "Known excluded values fail the stated criterion. Unclassified values, including "
        "code `1111` (exempt), are excluded because eligibility cannot be confirmed.",
        "Counts are sequential, not independent; a row removed earlier is not counted again.",
        "",
        "| Filter | Before | Known excluded | Unclassified excluded | Removed | Remaining |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for label, before, excluded, unknown, after in filters:
        unknown_count = sum(unknown.values())
        detail = ", ".join(f"{key}: {value:,}" for key, value in sorted(unknown.items()))
        displayed = f"{unknown_count:,}" + (f" ({detail})" if detail else "")
        lines.append(f"| {label} | {before:,} | {excluded:,} | {displayed} | {excluded + unknown_count:,} | {after:,} |")
    lines.extend([
        "",
        f"Final outcomes: **{outcomes['1']:,} originated** and **{outcomes['3']:,} denied**.",
        "",
        "## Missingness by outcome",
        "",
        "Each percentage uses all originated or all denied rows in the filtered cohort as its "
        "denominator. `NA`, `Exempt`, and blank are literal separate values, not interchangeable; "
        "other field-specific numeric reporting codes are not included in these counts. "
        "Differences can indicate data availability or reporting practices, not necessarily leakage.",
        "Candidate fields below are descriptive possibilities, not an approved predictor list; "
        "timing must be reviewed before any modeling. A difference of at least one percentage "
        "point in `NA` shares is flagged for review, not treated as proof of leakage. "
        "Loan purpose, lien status, occupancy, and construction are constant after filtering.",
        "",
        "### Candidate fields",
        "",
    ])
    lines.extend(missing_table(outcomes, {field: missing[field] for field in FEATURES}, show_flags=True))
    lines.extend([
        "",
        "### Outcome and known leakage fields — exclude from future predictors",
        "",
        "The outcome, denial reasons, interest rate, rate spread, HOEPA status, loan costs, "
        "and purchaser type are post-decision or outcome-dependent. Some encode missingness "
        "using numeric codes rather than `NA` or `Exempt`; a zero below does not mean they are safe.",
        f"Interest rate was `NA` for {pct(interest_na['3']['NA'], outcomes['3']):.2f}% "
        f"of denied applications versus {pct(interest_na['1']['NA'], outcomes['1']):.2f}% "
        "of originated applications; it must not be used as a predictor.",
        "",
    ])
    lines.extend(missing_table(outcomes, {field: missing[field] for field in LEAKAGE}))
    lines.extend([
        "",
        "## Denial-rate charts",
        "",
        "Bars start at zero; `n` is the group denominator. Missing categories are retained "
        "when present. Debt-to-income uses the public ranges and combines reported integers "
        "36–49 into the labeled intervals. Income is in thousands of dollars; other fixed "
        "interval boundaries are shown on the charts. The reported loan-to-value field "
        "reflects total debt secured by the property relative to its value. Small groups "
        "can yield unstable rates. Groups with fewer than 100 records are marked `small n` "
        "on the charts.",
        "",
    ])
    for slug, group, label in [
        ("loan_type", "USDA RHS/FSA", "USDA RHS/FSA loan type"),
        ("county", "NA", "NA county"),
    ]:
        counts = charts[slug].get(group)
        if counts and sum(counts.values()) < 100:
            lines.append(f"- **Small group:** {label} has {sum(counts.values()):,} records.")
    lines.append("")
    for slug, title, _, _, _ in CHARTS:
        lines.extend([f"### {title}", "", f"![{title} denial rates](charts/{slug}.png)", ""])
    lines.extend([
        "## Separate demographic description — not model features",
        "",
        "Race, ethnicity, sex, and age are excluded from the candidate-feature list and "
        "must not be used as model features. The race, ethnicity, and sex categories are "
        "FFIEC-derived application-level categories that can combine applicant and "
        "co-applicant responses; `Joint` is not a single-person identity. Age refers to the "
        "applicant and `8888` means not applicable. Missing and free-text-only groups remain "
        "visible. Small counts are unstable. These unadjusted comparisons cannot establish "
        "causation, individual treatment, or discrimination.",
        "",
    ])
    for field, label in DEMOGRAPHICS.items():
        grouped = group_counts(rows, field, lambda value: value)
        lines.extend([f"### {label}", ""])
        lines.extend(markdown_group_table(grouped))
        lines.append("")
    lines.extend([
        "Sources: [2025 filing instructions](https://ffiec.cfpb.gov/documentation/fig/2025/overview), "
        "[public LAR field definitions](https://ffiec.cfpb.gov/documentation/publications/loan-level-datasets/lar-data-fields/), "
        "and [derived-field methodology](https://ffiec.cfpb.gov/documentation/publications/general/derived-data-fields/).",
        "",
    ])
    return "\n".join(lines)


def main():
    rows = load_data(RAW_PATH)
    filtered, filters = filter_rows(rows)
    charts = save_charts(filtered)
    digest = hashlib.sha256()
    with RAW_PATH.open("rb") as source:
        while chunk := source.read(1024 * 1024):
            digest.update(chunk)
    REPORT.write_text(render_report(filtered, filters, charts, digest.hexdigest()), encoding="utf-8")
    print(f"Wrote {REPORT} and charts in {CHART_DIR}")


if __name__ == "__main__":
    main()
