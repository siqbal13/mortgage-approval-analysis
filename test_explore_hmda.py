import html
import unittest
from collections import Counter

import explore_hmda as exploration


class ExplorationTests(unittest.TestCase):
    def row(self, **changes):
        row = {
            "lien_status": "1", "construction_method": "1",
            "occupancy_type": "1", "total_units": "1", "reverse_mortgage": "2",
            "open-end_line_of_credit": "2", "business_or_commercial_purpose": "2",
            "action_taken": "1", "income": "NA",
        }
        row.update(changes)
        return row

    def test_filter_counts_are_sequential_and_identify_exempt(self):
        rows = [
            self.row(),
            self.row(lien_status="2", reverse_mortgage="1"),
            self.row(reverse_mortgage="1111"),
            self.row(business_or_commercial_purpose="1"),
        ]
        kept, counts = exploration.filter_rows(rows)
        self.assertEqual(len(kept), 1)
        self.assertEqual((counts[0][1], counts[0][2], counts[0][4]), (4, 1, 3))
        self.assertEqual(counts[4][3]["1111"], 1)
        self.assertEqual((counts[-1][1], counts[-1][2], counts[-1][4]), (2, 1, 1))

    def test_missingness_uses_outcome_denominators(self):
        rows = [
            self.row(income="NA"), self.row(income="200"),
            self.row(action_taken="3", income="NA"),
            self.row(action_taken="3", income="Exempt"),
            self.row(action_taken="3", income=""),
        ]
        outcomes, counts = exploration.missing_comparison(rows, ["income"])
        table = "\n".join(exploration.missing_table(outcomes, counts))
        self.assertIn("1 (50.00%) | 1 (33.33%)", table)
        self.assertIn("0 (0.00%) | 1 (33.33%)", table)
        flagged = "\n".join(exploration.missing_table(outcomes, counts, show_flags=True))
        self.assertIn("NA gap ≥1 percentage point", flagged)

    def test_bins_have_explicit_boundaries_and_keep_missing_codes(self):
        labels = ["<60%", "60–<80%", "80–<90%", "90–<100%", "≥100%"]
        self.assertEqual(exploration.numeric_group("79.99", [60, 80, 90, 100], labels), "60–<80%")
        self.assertEqual(exploration.numeric_group("80", [60, 80, 90, 100], labels), "80–<90%")
        self.assertEqual(exploration.numeric_group("100", [60, 80, 90, 100], labels), "≥100%")
        self.assertEqual(exploration.numeric_group("Exempt", [60, 80, 90, 100], labels), "Exempt")
        self.assertEqual(exploration.dti_group("30%-<36%"), "30–<36%")
        self.assertEqual(exploration.dti_group("40"), "40–<45%")
        self.assertEqual(exploration.dti_group("49"), "45–<50%")
        with self.assertRaises(ValueError):
            exploration.dti_group("51")
        with self.assertRaises(ValueError):
            exploration.numeric_group("nan", [60], ["<60", "≥60"])

    def test_demographics_are_not_candidate_features(self):
        for field in exploration.FEATURES:
            self.assertFalse(any(term in field for term in exploration.DEMOGRAPHIC_TERMS))
        self.assertEqual(set(exploration.FEATURES) & set(exploration.DEMOGRAPHICS), set())

    def test_group_denominators_include_missing_values(self):
        rows = [self.row(), self.row(action_taken="3", income="NA"),
                self.row(action_taken="3", income="Exempt")]
        groups = exploration.group_counts(rows, "income", exploration.special)
        self.assertEqual(groups["NA"]["3"], 1)
        self.assertEqual(sum(sum(counts.values()) for counts in groups.values()), 3)

    def test_chart_axis_never_exceeds_one_hundred_percent(self):
        figure, axis = exploration.plt.subplots()
        try:
            groups = {"high": {"1": 1, "3": 9}}
            exploration.draw_chart(axis, "Test", groups, ["high"])
            self.assertEqual(axis.get_xlim()[1], 100)
        finally:
            exploration.plt.close(figure)

    def test_chart_marks_small_groups(self):
        figure, axis = exploration.plt.subplots()
        try:
            groups = {"NA": Counter({"1": 32, "3": 19}),
                      "VA": Counter({"1": 100})}
            exploration.draw_chart(axis, "Test", groups, ["NA", "VA"])
            labels = [label.get_text() for label in axis.get_yticklabels()]
            self.assertEqual(labels, ["NA (small n)", "VA"])
        finally:
            exploration.plt.close(figure)

    def test_age_labels_are_escaped_for_markdown(self):
        groups = {"<25": Counter({"1": 1}), ">74": Counter({"3": 1})}
        table = "\n".join(exploration.markdown_group_table(groups))
        self.assertIn("| &lt;25 |", table)
        self.assertIn("| &gt;74 |", table)
        self.assertIn("| <25 |", html.unescape(table))
        self.assertIn("| >74 |", html.unescape(table))

    def test_headlines_and_leakage_note_are_separate(self):
        fields = set(exploration.FEATURES) | set(exploration.LEAKAGE) | set(exploration.DEMOGRAPHICS)
        rows = [{**dict.fromkeys(fields, ""), "action_taken": action}
                for action in ("1", "3")]
        groups = Counter({"1": 1, "3": 1})
        charts = {
            "dti": {"20–<30%": groups, ">60%": groups},
            "income": {"<$50k": groups, "≥$200k": groups},
            "ltv": {"<60%": groups, "≥100%": groups},
            "loan_type": {"USDA RHS/FSA": groups},
            "county": {"NA": groups},
        }
        filters = [("First lien", 2, 0, Counter(), 2)]
        report = exploration.render_report(rows, filters, charts, "test")
        headlines = report.split("## Scope and limitations")[0]
        self.assertLess(headlines.index("Debt-to-income"), headlines.index("Income"))
        self.assertLess(headlines.index("Income"), headlines.index("Loan-to-value"))
        self.assertNotIn("Interest rate was", headlines)
        self.assertIn("Interest rate was", report.split("### Outcome and known leakage")[1])
        self.assertIn("USDA RHS/FSA loan type has 2 records", report)
        self.assertIn("NA county has 2 records", report)


if __name__ == "__main__":
    unittest.main()
