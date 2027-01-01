import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd

import model_hmda as modeling


class ModelingTests(unittest.TestCase):
    def row(self, **changes):
        row = {
            "debt_to_income_ratio": "20%-<30%", "loan_to_value_ratio": "80",
            "income": "120", "loan_amount": "300000", "loan_type": "1",
            "loan_term": "NA", "preapproval": "2", "total_units": "1",
            "county_code": "NA", "action_taken": "3",
            "applicant_race-1": "5", "lei": "lender", "interest_rate": "NA",
        }
        row.update(changes)
        return row

    def test_complete_case_exclusions_count_overlaps_by_outcome(self):
        rows = [
            self.row(),
            self.row(action_taken="1", income="NA"),
            self.row(debt_to_income_ratio="Exempt", income=""),
        ]
        kept, missing, excluded, combinations = modeling.complete_cases(rows)
        self.assertEqual(len(kept), 1)
        self.assertEqual(dict(excluded), {"1": 1, "3": 1})
        self.assertEqual(missing["income"]["1"], 1)
        self.assertEqual(missing["income"]["3"], 1)
        self.assertEqual(combinations[("debt_to_income_ratio", "income")]["3"], 1)

    def test_feature_allowlist_and_dti_category_are_preserved(self):
        frame, target = modeling.feature_frame([self.row()])
        self.assertEqual(list(frame.columns), modeling.FEATURES)
        self.assertEqual(frame.loc[0, "debt_to_income_ratio"], "20%-<30%")
        self.assertEqual(frame.loc[0, "county_code"], "Missing")
        self.assertTrue(np.isnan(frame.loc[0, "loan_term"]))
        self.assertEqual(target.tolist(), [1])
        self.assertNotIn("applicant_race-1", frame.columns)
        self.assertNotIn("lei", frame.columns)
        self.assertNotIn("interest_rate", frame.columns)
        with self.assertRaisesRegex(ValueError, "Unexpected debt-to-income"):
            modeling.feature_frame([self.row(debt_to_income_ratio="51")])

    def test_split_is_stratified_disjoint_and_reproducible(self):
        target = pd.Series([0, 1] * 50)
        features = pd.DataFrame({"value": range(100)})
        first = modeling.split_data(features, target)
        second = modeling.split_data(features, target)
        fit, validation, test, y_fit, y_validation, y_test = first
        self.assertEqual((len(fit), len(validation), len(test)), (60, 20, 20))
        self.assertEqual((y_fit.sum(), y_validation.sum(), y_test.sum()), (30, 10, 10))
        self.assertTrue(set(fit.index).isdisjoint(validation.index))
        self.assertTrue(set(fit.index).isdisjoint(test.index))
        self.assertTrue(set(validation.index).isdisjoint(test.index))
        self.assertEqual(fit.index.tolist(), second[0].index.tolist())

    def test_training_and_threshold_selection_only_use_fit_and_validation(self):
        frame, target = modeling.feature_frame([
            self.row(action_taken="1"), self.row(action_taken="3"),
            self.row(action_taken="1"), self.row(action_taken="3"),
        ])
        fit, validation = frame.iloc[:2], frame.iloc[2:]
        y_fit, y_validation = target.iloc[:2], target.iloc[2:]

        class FakeModel:
            def fit(self, inputs, labels):
                self.assert_fit_indices = list(inputs.index)
                self.assert_label_indices = list(labels.index)

            def predict_proba(self, inputs):
                if list(inputs.index) != list(validation.index):
                    raise AssertionError("Training used a non-validation prediction set")
                return np.array([[.8, .2], [.2, .8]])

        with patch.object(modeling, "make_model", side_effect=lambda *args: FakeModel()), \
             patch.object(modeling, "calculate_importance", return_value=([("income", .1)], 2)), \
             patch.object(modeling, "select_threshold", wraps=modeling.select_threshold) as select:
            prior, baseline_threshold, models = modeling.train_variants(fit, validation, y_fit, y_validation)
        self.assertEqual(prior, .5)
        self.assertEqual(baseline_threshold, .5)
        self.assertEqual(len(models), 4)
        self.assertEqual(select.call_count, 5)
        for call in select.call_args_list:
            self.assertIs(call.args[0], y_validation)
        for name, model, columns, threshold, _, _ in models:
            self.assertEqual(model.assert_fit_indices, list(fit.index))
            self.assertEqual(model.assert_label_indices, list(y_fit.index))
            self.assertEqual(threshold, .8)
            self.assertEqual("debt_to_income_ratio" in columns, "without DTI" not in name)

    def test_validation_threshold_and_no_skill_metrics(self):
        threshold = modeling.select_threshold([0, 0, 1, 1], [.1, .2, .3, .4])
        self.assertEqual(threshold, .3)
        metrics = modeling.evaluate([0, 0, 1, 1], np.full(4, .25), .25)
        self.assertEqual(metrics["precision"], .5)
        self.assertEqual(metrics["recall"], 1)
        self.assertEqual(metrics["pr_auc"], .5)
        self.assertEqual(metrics["roc_auc"], .5)
        self.assertEqual(metrics["brier"], .3125)

    def test_calibration_bins_cover_boundaries_and_validate_probabilities(self):
        bins = modeling.calibration_bins([0, 1, 1], [0, .1, 1])
        self.assertEqual([(b[0], b[1]) for b in bins], [(0, 1), (1, 1), (9, 1)])
        self.assertEqual([b[3] for b in bins], [0, 1, 1])
        with self.assertRaisesRegex(ValueError, "between zero and one"):
            modeling.calibration_bins([0], [1.01])

    def test_no_dti_preprocessor_excludes_the_field(self):
        for kind in ("Logistic regression", "Gradient boosting"):
            with self.subTest(kind=kind):
                model = modeling.make_model(kind, include_dti=False)
                categorical = model.named_steps["preprocess"].transformers[1][2]
                self.assertNotIn("debt_to_income_ratio", categorical)
                self.assertEqual(set(categorical), set(modeling.CATEGORICAL) - {"debt_to_income_ratio"})


if __name__ == "__main__":
    unittest.main()
