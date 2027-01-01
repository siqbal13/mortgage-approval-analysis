#!/usr/bin/env python3
"""Compare denial classifiers on the approved HMDA cohort, without deploying them."""

import hashlib
import math
from collections import Counter

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.impute import SimpleImputer
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    average_precision_score,
    brier_score_loss,
    precision_recall_curve,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from download_hmda import RAW_PATH, ROOT
from explore_hmda import COUNTIES, filter_rows, load_data, special


SEED = 42
REPORT = ROOT / "modeling_findings.md"
CHART = ROOT / "charts" / "model_evaluation.png"
PRECISION_RECALL_CHART = ROOT / "site" / "assets" / "precision_recall.png"
CALIBRATION_CHART = ROOT / "charts" / "calibration.png"
REQUIRED = ("debt_to_income_ratio", "loan_to_value_ratio", "income")
FEATURES = [
    "debt_to_income_ratio", "loan_to_value_ratio", "income", "loan_amount",
    "loan_type", "loan_term", "preapproval", "total_units", "county_code",
]
NUMERIC = ["loan_to_value_ratio", "income", "loan_amount", "loan_term"]
CATEGORICAL = ["debt_to_income_ratio", "loan_type", "preapproval", "total_units", "county_code"]
DTI_VALUES = {"<20%", "20%-<30%", "30%-<36%", "50%-60%", ">60%"} | {
    str(n) for n in range(36, 50)
}
LABELS = {
    "debt_to_income_ratio": "debt-to-income ratio",
    "loan_to_value_ratio": "loan-to-value ratio",
    "income": "reported income",
    "loan_amount": "loan amount",
    "loan_type": "loan type",
    "loan_term": "loan term",
    "preapproval": "preapproval",
    "total_units": "number of units",
    "county_code": "county",
}
COLORS = {
    "No-skill baseline": "#57606a",
    "Logistic regression with DTI": "#0969da",
    "Logistic regression without DTI": "#bf8700",
    "Gradient boosting with DTI": "#1a7f37",
    "Gradient boosting without DTI": "#cf222e",
}
SITE_COLORS = {
    "No-skill baseline": "#4b5c57",
    "Logistic regression with DTI": "#155e54",
    "Logistic regression without DTI": "#155e54",
    "Gradient boosting with DTI": "#97345d",
    "Gradient boosting without DTI": "#97345d",
}
SITE_LABELS = {
    "No-skill baseline": "No-skill baseline",
    "Logistic regression with DTI": "Logistic · with DTI",
    "Logistic regression without DTI": "Logistic · without DTI",
    "Gradient boosting with DTI": "Boosting · with DTI",
    "Gradient boosting without DTI": "Boosting · without DTI",
}


def verify_approved_cohort(rows):
    outcomes = Counter(row["action_taken"] for row in rows)
    if len(rows) != 69107 or outcomes != {"1": 63134, "3": 5973}:
        raise ValueError(f"Filtered cohort does not match the approved milestone 2 cohort: {outcomes}")
    return outcomes


def complete_cases(rows):
    kept = []
    field_missing = {field: Counter() for field in REQUIRED}
    excluded = Counter()
    combinations = {}
    for row in rows:
        missing = tuple(field for field in REQUIRED if special(row[field]))
        for field in missing:
            field_missing[field][row["action_taken"]] += 1
        if missing:
            excluded[row["action_taken"]] += 1
            combinations.setdefault(missing, Counter())[row["action_taken"]] += 1
        else:
            kept.append(row)
    if not kept:
        raise ValueError("No complete cases remain")
    return kept, field_missing, excluded, combinations


def numeric_value(value, field):
    if special(value):
        return np.nan
    result = float(value)
    if not math.isfinite(result):
        raise ValueError(f"Non-finite {field} value: {value!r}")
    return result


def feature_frame(rows):
    records = []
    targets = []
    for row in rows:
        record = {}
        for field in NUMERIC:
            record[field] = numeric_value(row[field], field)
        if any(math.isnan(record[field]) for field in ("loan_to_value_ratio", "income")):
            raise ValueError("Required numeric value missing after complete-case filtering")
        for field in CATEGORICAL:
            record[field] = "Missing" if special(row[field]) else row[field]
        if record["debt_to_income_ratio"] not in DTI_VALUES:
            raise ValueError(f"Unexpected debt-to-income value: {record['debt_to_income_ratio']!r}")
        allowed = {
            "loan_type": {"1", "2", "3", "4", "Missing"},
            "preapproval": {"1", "2", "Missing"},
            "total_units": {"1", "2", "3", "4"},
            "county_code": set(COUNTIES) | {"Missing"},
        }
        for field, codes in allowed.items():
            if record[field] not in codes:
                raise ValueError(f"Unexpected {field}: {record[field]!r}")
        if row["action_taken"] not in {"1", "3"}:
            raise ValueError(f"Unexpected action: {row['action_taken']!r}")
        records.append(record)
        targets.append(int(row["action_taken"] == "3"))
    return pd.DataFrame.from_records(records, columns=FEATURES), pd.Series(targets, name="denied")


def split_data(features, target):
    train, test, y_train, y_test = train_test_split(
        features, target, test_size=0.2, random_state=SEED, stratify=target
    )
    fit, validation, y_fit, y_validation = train_test_split(
        train, y_train, test_size=0.25, random_state=SEED, stratify=y_train
    )
    return fit, validation, test, y_fit, y_validation, y_test


def make_model(kind, include_dti):
    categorical = [field for field in CATEGORICAL if include_dti or field != "debt_to_income_ratio"]
    numeric = Pipeline([
        ("impute", SimpleImputer(strategy="median")),
        ("scale", StandardScaler()),
    ])
    preprocessor = ColumnTransformer([
        ("numeric", numeric, NUMERIC),
        ("categorical", OneHotEncoder(handle_unknown="ignore", sparse_output=False), categorical),
    ])
    if kind == "Logistic regression":
        estimator = LogisticRegression(max_iter=1000, random_state=SEED)
    elif kind == "Gradient boosting":
        estimator = HistGradientBoostingClassifier(
            max_iter=100, max_leaf_nodes=15, min_samples_leaf=40,
            l2_regularization=1.0, random_state=SEED,
        )
    else:
        raise ValueError(f"Unknown model: {kind}")
    return Pipeline([("preprocess", preprocessor), ("classifier", estimator)])


def select_threshold(target, probability):
    precision, recall, thresholds = precision_recall_curve(target, probability)
    if not len(thresholds):
        raise ValueError("Cannot select a threshold without validation probabilities")
    denominator = precision[:-1] + recall[:-1]
    f1 = np.divide(2 * precision[:-1] * recall[:-1], denominator,
                   out=np.zeros_like(denominator), where=denominator != 0)
    return float(thresholds[np.argmax(f1)])


def evaluate(target, probability, threshold):
    predicted = probability >= threshold
    return {
        "threshold": threshold,
        "precision": precision_score(target, predicted, zero_division=0),
        "recall": recall_score(target, predicted, zero_division=0),
        "pr_auc": average_precision_score(target, probability),
        "roc_auc": roc_auc_score(target, probability),
        "brier": brier_score_loss(target, probability),
    }


def validation_sample(features, target):
    if len(features) <= 6000:
        return features, target
    sample, _, y_sample, _ = train_test_split(
        features, target, train_size=6000, random_state=SEED, stratify=target
    )
    return sample, y_sample


def calculate_importance(model, features, target):
    sample, y_sample = validation_sample(features, target)
    importance = permutation_importance(
        model, sample, y_sample, scoring="average_precision", n_repeats=3,
        random_state=SEED, n_jobs=1,
    )
    ranked = sorted(zip(features.columns, importance.importances_mean), key=lambda x: -x[1])
    return ranked, len(sample)


def train_variants(fit, validation, y_fit, y_validation):
    prior = float(y_fit.mean())
    baseline_threshold = select_threshold(y_validation, np.full(len(validation), prior))
    fitted = []
    for kind in ("Logistic regression", "Gradient boosting"):
        for include_dti in (True, False):
            columns = [field for field in FEATURES if include_dti or field != "debt_to_income_ratio"]
            name = f"{kind} {'with' if include_dti else 'without'} DTI"
            print(f"Fitting {name}...", flush=True)
            model = make_model(kind, include_dti)
            model.fit(fit[columns], y_fit)
            validation_probability = model.predict_proba(validation[columns])[:, 1]
            threshold = select_threshold(y_validation, validation_probability)
            importance, importance_n = calculate_importance(model, validation[columns], y_validation)
            fitted.append((name, model, columns, threshold, importance, importance_n))
    return prior, baseline_threshold, fitted


def evaluate_holdout(prior, baseline_threshold, fitted, test, y_test):
    baseline_probability = np.full(len(test), prior)
    results = {
        "No-skill baseline": {
            "probability": baseline_probability,
            "metrics": evaluate(y_test, baseline_probability, baseline_threshold),
        }
    }
    for name, model, columns, threshold, importance, importance_n in fitted:
        probability = model.predict_proba(test[columns])[:, 1]
        results[name] = {
            "probability": probability,
            "metrics": evaluate(y_test, probability, threshold),
            "importance": importance,
            "importance_n": importance_n,
        }
    return results


def calibration_bins(target, probability):
    observed = np.asarray(target)
    predicted = np.asarray(probability)
    if len(observed) != len(predicted) or not np.all(np.isfinite(predicted)):
        raise ValueError("Invalid calibration inputs")
    if np.any((predicted < 0) | (predicted > 1)):
        raise ValueError("Calibration probabilities must be between zero and one")
    indices = np.minimum((predicted * 10).astype(int), 9)
    bins = []
    for index in range(10):
        mask = indices == index
        if mask.any():
            bins.append((index, int(mask.sum()), float(predicted[mask].mean()),
                         float(observed[mask].mean())))
    return bins


def plot_results(results, target):
    CHART.parent.mkdir(exist_ok=True)
    figure, (pr_ax, calibration_ax) = plt.subplots(1, 2, figsize=(15, 6))
    prevalence = float(target.mean())
    pr_ax.axhline(prevalence, linestyle="--", color="black", label=f"No-skill (AP {prevalence:.3f})")
    calibration_ax.plot([0, 1], [0, 1], linestyle="--", color="black", label="Perfect calibration")
    for name, result in results.items():
        probability = result["probability"]
        if name != "No-skill baseline":
            precision, recall, _ = precision_recall_curve(target, probability)
            pr_ax.step(recall, precision, where="post", color=COLORS[name],
                       label=f"{name} (AP {result['metrics']['pr_auc']:.3f})")
        bins = calibration_bins(target, probability)
        calibration_ax.plot([item[2] for item in bins], [item[3] for item in bins],
                            color=COLORS[name], marker="o", markersize=4, label=name)
    pr_ax.set(xlim=(0, 1), ylim=(0, 1), xlabel="Recall", ylabel="Precision",
              title="Held-out precision–recall")
    calibration_ax.set(xlim=(0, 1), ylim=(0, 1), xlabel="Mean predicted denial probability",
                       ylabel="Observed denial rate", title="Held-out calibration")
    for axis in (pr_ax, calibration_ax):
        axis.grid(alpha=0.25)
        axis.legend(fontsize=8, loc="best")
    figure.tight_layout()
    figure.savefig(CHART, dpi=150, bbox_inches="tight")
    plt.close(figure)
    plot_portfolio_charts(results, target)


def plot_portfolio_charts(results, target):
    PRECISION_RECALL_CHART.parent.mkdir(parents=True, exist_ok=True)
    CALIBRATION_CHART.parent.mkdir(exist_ok=True)
    precision_figure, precision_ax = plt.subplots(figsize=(5.2, 6.7))
    calibration_figure, calibration_ax = plt.subplots(figsize=(7, 6))
    precision_ax.axhline(float(target.mean()), color=SITE_COLORS["No-skill baseline"],
                        linestyle=":", linewidth=2.5, label=SITE_LABELS["No-skill baseline"])
    calibration_ax.plot([0, 1], [0, 1], color="#4b5c57", linestyle=":",
                        linewidth=2, label="Perfect calibration")
    for name, result in results.items():
        probability = result["probability"]
        linestyle = "--" if "without DTI" in name else "-"
        if name != "No-skill baseline":
            precision, recall, _ = precision_recall_curve(target, probability)
            precision_ax.step(recall, precision, where="post", color=SITE_COLORS[name],
                              linestyle=linestyle, linewidth=2.5, label=SITE_LABELS[name])
        bins = calibration_bins(target, probability)
        calibration_ax.plot([item[2] for item in bins], [item[3] for item in bins],
                            color=SITE_COLORS[name], linestyle=linestyle,
                            marker="o", markersize=5, linewidth=2, label=SITE_LABELS[name])
    precision_ax.set(xlim=(0, 1), ylim=(0, 1), xlabel="Recall", ylabel="Precision")
    calibration_ax.set(xlim=(0, 1), ylim=(0, 1), xlabel="Mean predicted denial probability",
                       ylabel="Observed denial rate")
    for axis in (precision_ax, calibration_ax):
        axis.grid(alpha=0.2)
        axis.set_axisbelow(True)
        axis.tick_params(labelsize=16)
        axis.xaxis.label.set_size(18)
        axis.yaxis.label.set_size(18)
        for spine in axis.spines.values():
            spine.set_color("#6e827b")
    precision_ax.legend(fontsize=15, loc="upper center", bbox_to_anchor=(0.5, -0.22),
                        frameon=False, ncol=1)
    calibration_ax.legend(fontsize=11, loc="upper left", frameon=False)
    precision_figure.tight_layout()
    calibration_figure.tight_layout()
    precision_figure.savefig(PRECISION_RECALL_CHART, dpi=200, bbox_inches="tight")
    calibration_figure.savefig(CALIBRATION_CHART, dpi=180, bbox_inches="tight")
    plt.close(precision_figure)
    plt.close(calibration_figure)


def percentage(n, total):
    return f"{100 * n / total:.2f}%" if total else "not defined"


def report(cohort, cases, missing, excluded, combinations, splits, results, source_hash):
    outcomes = Counter(row["action_taken"] for row in cases)
    lines = [
        "# New Jersey HMDA: model comparison",
        "",
        "## Cohort and complete cases",
        "",
        f"The starting milestone 2 cohort has **{sum(cohort.values()):,} applications**, "
        f"including **{cohort['3']:,} denials ({percentage(cohort['3'], sum(cohort.values()))})**. "
        "It contains only originated and denied New Jersey home-purchase applications satisfying "
        "the milestone 2 property and loan filters.",
        "",
        f"After requiring debt-to-income, loan-to-value, and income, **{len(cases):,} applications** "
        f"remain: **{outcomes['3']:,} denied ({percentage(outcomes['3'], len(cases))})** and "
        f"**{outcomes['1']:,} originated**. We exclude literal `NA`, `Exempt`, and blank "
        "values for these fields, not unusual but valid numeric values.",
        "",
        "| Exclusion | Originated | Denied | Total |",
        "| --- | ---: | ---: | ---: |",
    ]
    for field in REQUIRED:
        counts = missing[field]
        lines.append(f"| Missing {LABELS[field]} | {counts['1']:,} | {counts['3']:,} | {sum(counts.values()):,} |")
    lines.extend([
        f"| Missing at least one (union) | {excluded['1']:,} | {excluded['3']:,} | {sum(excluded.values()):,} |",
        "",
        "Field counts overlap; the union counts each excluded application once.",
        "",
        "| Exact missing-field combination | Originated | Denied | Total |",
        "| --- | ---: | ---: | ---: |",
    ])
    for fields, counts in sorted(combinations.items()):
        label = ", ".join(LABELS[field] for field in fields)
        lines.append(f"| {label} | {counts['1']:,} | {counts['3']:,} | {sum(counts.values()):,} |")
    lines.extend([
        "",
        "## Approach",
        "",
        "The target is action 3 (denied), compared only with action 1 (originated). "
        "The feature allowlist is debt-to-income, loan-to-value, income, loan amount, "
        "loan type, loan term, preapproval, total units, and county. The comparison without "
        "debt-to-income removes only that field and uses exactly the same complete cases and splits. "
        "Demographics, property value, lender ID, census tract, denial reasons, interest rate, "
        "loan costs, purchaser type, and other post-decision fields are excluded.",
        "",
        "A fixed seed (42) creates a stratified 80% training / 20% held-out test split. "
        "The training portion is stratified again into 75% fit and 25% validation "
        "(60% / 20% / 20% overall). Preprocessing and estimators are fitted only on the fit split. "
        "Missing optional numeric values are imputed using fit-split medians; missing categories "
        "are explicit, numeric features are scaled, and categorical features are one-hot encoded. "
        "Debt-to-income uses its original public categories, including reported ranges and integer "
        "values, rather than inventing exact values for ranges.",
        "",
        "Each threshold maximizes F1 on the validation split only; the held-out test set is never "
        "used to choose a threshold or fit preprocessing. The no-skill baseline assigns every row "
        "the fit-split denial prevalence and uses a validation-selected threshold. "
        "Because its scores are constant, that threshold labels everyone denied: its 100% recall "
        "is not evidence of predictive skill. This threshold is illustrative, not a recommended "
        "lending rule.",
        "",
        "| Split | Rows | Denied | Denial rate |",
        "| --- | ---: | ---: | ---: |",
    ])
    for name, target in splits.items():
        lines.append(f"| {name} | {len(target):,} | {int(target.sum()):,} | {percentage(int(target.sum()), len(target))} |")
    lines.extend([
        "",
        "## Held-out test results",
        "",
        "Precision and recall use each validation-selected threshold. PR AUC is non-interpolated "
        "average precision (AP); the no-skill AP equals test prevalence. ROC AUC uses scores "
        "rather than the threshold. Brier score measures probability error (lower is better). "
        "Calibration curves compare mean predicted probability with observed denial rate in "
        "ten equal-width bins; the counts below show where estimates are based on few cases.",
        "",
        "| Model | Threshold | Precision | Recall | PR AUC (AP) | ROC AUC | Brier |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ])
    for name, result in results.items():
        m = result["metrics"]
        lines.append(f"| {name} | {m['threshold']:.4f} | {m['precision']:.3f} | {m['recall']:.3f} | "
                     f"{m['pr_auc']:.3f} | {m['roc_auc']:.3f} | {m['brier']:.3f} |")
    lines.extend([
        "",
        "![Held-out precision-recall and calibration curves](charts/model_evaluation.png)",
        "",
        "### Calibration bin details",
        "",
        "Intervals are left-inclusive and right-exclusive, except the final interval includes 1. "
        "Empty bins are omitted. Small bins have unstable observed rates.",
        "",
        "| Model | Predicted interval | Rows | Mean predicted | Observed denial rate |",
        "| --- | --- | ---: | ---: | ---: |",
    ])
    for name, result in results.items():
        for index, count, predicted, observed in calibration_bins(splits["Test"], result["probability"]):
            right_bracket = "]" if index == 9 else ")"
            interval = f"[{index / 10:.1f}, {(index + 1) / 10:.1f}{right_bracket}"
            lines.append(f"| {name} | {interval} | {count:,} | {predicted:.3f} | {observed:.3f} |")
    lines.extend([
        "",
        "## What drives the predictions?",
        "",
        "The following features caused the largest measured drops in validation average precision "
        "when shuffled, one field at a time. Numbers are drops in average-precision percentage "
        "points, not changes in individual denial risk. This is model reliance, not a causal effect or proof "
        "of how lenders made decisions. The same fixed-seed, stratified validation sample "
        "(at most 6,000 rows) and three shuffles per feature are used for each model.",
        "",
    ])
    for name, result in results.items():
        if "importance" not in result:
            continue
        top = result["importance"][:3]
        description = ", ".join(f"{LABELS[field]} ({value * 100:+.1f} points)" for field, value in top)
        lines.append(f"- **{name}:** {description}; validation sample n={result['importance_n']:,}.")
    lines.extend([
        "",
        "## Limits",
        "",
        "This is a research comparison, not a lending or underwriting tool. "
        "The cohort excludes other application outcomes and records with unconfirmed filter values; "
        "complete-case exclusions may change its composition. HMDA does not provide credit scores "
        "or all underwriting context. Some allowed fields, especially debt-to-income, loan-to-value, "
        "and loan term, may reflect information relied on during the credit decision and may not "
        "be available at an earlier prediction time; missingness itself may vary by outcome. "
        "County can also act as a proxy for protected characteristics. "
        "A random holdout from the same year does not establish performance in future years or "
        "new lenders. No result proves causation or discrimination.",
        "",
        f"Source CSV SHA-256: `{source_hash}`",
        "",
    ])
    return "\n".join(lines)


def main():
    rows = load_data(RAW_PATH)
    filtered, _ = filter_rows(rows)
    cohort = verify_approved_cohort(filtered)
    cases, missing, excluded, combinations = complete_cases(filtered)
    features, target = feature_frame(cases)
    fit, validation, test, y_fit, y_validation, y_test = split_data(features, target)
    prior, baseline_threshold, fitted = train_variants(fit, validation, y_fit, y_validation)
    results = evaluate_holdout(prior, baseline_threshold, fitted, test, y_test)
    plot_results(results, y_test)
    digest = hashlib.sha256()
    with RAW_PATH.open("rb") as file:
        while chunk := file.read(1024 * 1024):
            digest.update(chunk)
    splits = {"Fit": y_fit, "Validation": y_validation, "Test": y_test}
    REPORT.write_text(report(cohort, cases, missing, excluded, combinations, splits, results,
                             digest.hexdigest()), encoding="utf-8")
    print(f"Wrote {REPORT} and {CHART}")


if __name__ == "__main__":
    main()
