import re
import unittest
from decimal import Decimal, ROUND_HALF_UP
from html.parser import HTMLParser
from pathlib import Path


ROOT = Path(__file__).resolve().parent
SITE = ROOT / "site"


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.results = {}
        self.resources = []
        self.tags = set()
        self.text = []
        self.current_result = None
        self.anchor_depth = 0
        self.nonlink_arrows = []
        self.in_footer = False
        self.footer_link = None
        self.footer_links = []

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        self.tags.add(tag)
        if tag == "footer":
            self.in_footer = True
        if tag == "a":
            self.anchor_depth += 1
            if self.in_footer:
                self.footer_link = [attributes.get("href"), ""]
        if "data-result" in attributes:
            self.current_result = attributes["data-result"]
            self.results[self.current_result] = ""
        if tag in {"img", "script", "link"}:
            self.resources.append((tag, attributes.get("src") or attributes.get("href")))

    def handle_data(self, data):
        self.text.append(data)
        if not self.anchor_depth and re.search(r"[←↑→↓↖↗↘↙]", data):
            self.nonlink_arrows.append(data)
        if self.footer_link is not None:
            self.footer_link[1] += data
        if self.current_result is not None:
            self.results[self.current_result] += data

    def handle_endtag(self, tag):
        if tag == "a":
            self.anchor_depth -= 1
            if self.footer_link is not None:
                self.footer_links.append(tuple(self.footer_link))
                self.footer_link = None
        if tag == "footer":
            self.in_footer = False
        if tag in {"dd", "strong"}:
            self.current_result = None


class ResultsPageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.page = PageParser()
        cls.page.feed((SITE / "index.html").read_text(encoding="utf-8"))
        cls.text = " ".join(cls.page.text)

    def test_model_metrics_match_the_held_out_report(self):
        report = (ROOT / "modeling_findings.md").read_text(encoding="utf-8")
        models = {
            "No-skill baseline": "baseline",
            "Logistic regression with DTI": "logistic-with",
            "Logistic regression without DTI": "logistic-without",
            "Gradient boosting with DTI": "boosting-with",
            "Gradient boosting without DTI": "boosting-without",
        }
        expected = {}
        for line in report.splitlines():
            if not line.startswith("| "):
                continue
            cells = [cell.strip() for cell in line.strip("|").split("|")]
            if cells[0] in models and len(cells) == 7:
                prefix = models[cells[0]]
                for suffix, value in zip(
                    ("precision", "recall", "pr", "roc", "brier"), cells[2:]
                ):
                    expected[f"{prefix}-{suffix}"] = value
        self.assertEqual(len(expected), 25)
        self.assertEqual(self.page.results, expected)

    def test_headlines_and_cohort_counts_match_source_reports(self):
        findings = (ROOT / "exploration_findings.md").read_text(encoding="utf-8")
        headlines = findings.split("## Scope and limitations")[0]
        percentages = re.findall(r"\*\*(\d+\.\d+%)\*\*", headlines)
        self.assertEqual(len(percentages), 6)
        for value in percentages:
            with self.subTest(value=value):
                rounded = Decimal(value.rstrip("%")).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
                self.assertIn(f"{rounded}%", self.text)
        modeling = (ROOT / "modeling_findings.md").read_text(encoding="utf-8")
        for value in ("69,107", "5,973", "8.64%", "65,686", "5,519", "8.40%", "13,138"):
            with self.subTest(value=value):
                self.assertIn(value, self.text)
                self.assertIn(value, modeling)

    def test_requested_wording_and_no_nonlink_arrows(self):
        self.assertIn("Denials rose sharply when debt-to-income passed 50%.", self.text)
        self.assertIn("Gradient boosting with debt-to-income performed best, though it still missed about 6 in 10 denials.", self.text)
        self.assertIn("A baseline that gives every application the same risk score", self.text)
        self.assertEqual(self.page.nonlink_arrows, [])

    def test_page_is_static_and_serves_only_aggregate_assets(self):
        self.assertTrue({"form", "input", "script", "iframe"}.isdisjoint(self.page.tags))
        self.assertEqual(set(self.page.resources), {
            ("link", "styles.css"), ("img", "assets/precision_recall.png")
        })
        self.assertTrue((SITE / "assets" / "precision_recall.png").is_file())
        self.assertFalse(any(path.suffix.lower() in {".csv", ".parquet", ".json", ".xlsx"}
                             for path in SITE.rglob("*") if path.is_file()))
        self.assertNotRegex(self.text.lower(), r"\b(race|ethnicity|sex|age)\b")

    def test_footer_links_to_the_repository(self):
        self.assertIn(
            ("https://github.com/siqbal13/mortgage-approval-analysis", "View the code on GitHub"),
            self.page.footer_links,
        )
        self.assertNotIn("copilot-ref", (SITE / "index.html").read_text(encoding="utf-8"))

    def test_readme_leads_with_page_findings_and_best_model(self):
        html = (SITE / "index.html").read_text(encoding="utf-8")
        cards = html.split('<div class="finding-grid">', 1)[1].split(
            '<p class="section-footnote">', 1
        )[0]
        headings = re.findall(r"<h3>([^<]+)</h3>", cards)
        percentages = re.findall(r"<strong>([\d.]+%)</strong>", cards)
        self.assertEqual(len(headings), 3)
        self.assertEqual(len(percentages), 6)
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        opening = readme.split("## Data", 1)[0]
        for value in headings + percentages:
            with self.subTest(value=value):
                self.assertIn(value, opening)
        for key in ("precision", "recall", "pr", "roc", "brier"):
            self.assertIn(self.page.results[f"boosting-with-{key}"], opening)
        self.assertIn("site/assets/precision_recall.png", opening)
        self.assertLess(readme.index("## Limits"), readme.index("## Setup and reproduction"))

    def test_upload_folder_contains_only_static_site_files(self):
        files = {path.relative_to(SITE).as_posix() for path in SITE.rglob("*") if path.is_file()}
        self.assertEqual(files, {"index.html", "styles.css", "assets/precision_recall.png"})


if __name__ == "__main__":
    unittest.main()
