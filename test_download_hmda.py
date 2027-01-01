import csv
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import download_hmda


FIELDS = [
    "activity_year", "state_code", "loan_purpose", "action_taken",
    "lien_status", "occupancy_type", "loan_type", "construction_method",
    "income", "interest_rate",
]


class SummaryTests(unittest.TestCase):
    def write_csv(self, directory, rows):
        path = Path(directory) / "input.csv"
        with path.open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(rows)
        return path

    def row(self, **changes):
        row = dict(zip(FIELDS, [
            "2025", "NJ", "1", "1", "1", "1", "1", "1", "", "NA",
        ]))
        row.update(changes)
        return row

    def test_summary_separates_codes_and_calculates_group_rates(self):
        with tempfile.TemporaryDirectory() as directory:
            path = self.write_csv(directory, [
                self.row(),
                self.row(action_taken="3", income="Exempt", lien_status="2"),
                self.row(action_taken="3", income="NA", lien_status="2"),
            ])
            fields, outcomes, missing, groups = download_hmda.summarize(path)
            report = download_hmda.render_report((fields, outcomes, missing, groups), "test")
        self.assertIn("Denial rate: **66.67%**", report)
        self.assertIn("| Subordinate lien | 2 | 2 | 100.00% |", report)
        self.assertIn("| income | 1 | 1 | 1 |", report)
        self.assertIn("`interest_rate`", report)

    def test_rejects_rows_outside_requested_cohort(self):
        for field, value in (("action_taken", "2"), ("state_code", "NY"),
                             ("activity_year", "2024"), ("loan_purpose", "2")):
            with self.subTest(field=field), tempfile.TemporaryDirectory() as directory:
                path = self.write_csv(directory, [self.row(**{field: value})])
                with self.assertRaisesRegex(ValueError, f"Unexpected {field}"):
                    download_hmda.summarize(path)

    def test_rejects_missing_header_and_empty_cohort(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "input.csv"
            path.write_text("error,message\nbad,request\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "missing required columns"):
                download_hmda.summarize(path)
            path = self.write_csv(directory, [])
            with self.assertRaisesRegex(ValueError, "no application rows"):
                download_hmda.summarize(path)

    def test_rejects_incomplete_response(self):
        class Response:
            headers = {"Content-Length": "10"}

            def __enter__(self):
                return self

            def __exit__(self, *args):
                pass

            def read(self, size):
                if hasattr(self, "read_once"):
                    return b""
                self.read_once = True
                return b"short"

        with tempfile.TemporaryDirectory() as directory:
            with patch.object(download_hmda, "urlopen", return_value=Response()):
                with self.assertRaisesRegex(ValueError, "Incomplete download"):
                    download_hmda.download(Path(directory) / "download.csv")


if __name__ == "__main__":
    unittest.main()
