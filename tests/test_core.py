import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import unittest
from services.classification import classify_case
from services.analysis import extract_dates, assess_priority, readiness_check, assess_impact
from services.summary import textrank_summary

class CoreTests(unittest.TestCase):
    def test_criminal_classification(self):
        r = classify_case("The accused is charged with alleged theft. The police filed an FIR.")
        self.assertEqual(r["primary"], "Criminal")

    def test_multilabel_classification(self):
        r = classify_case("A property dispute involving a sale deed and alleged fraud.")
        self.assertIn("Property", [r["primary"]] + r["secondary"])
        self.assertIn("Criminal", [r["primary"]] + r["secondary"])

    def test_duplicate_dates_preserved(self):
        r = extract_dates("Hearing listed on 25/06/2026. Matter adjourned on 25/06/2026.")
        self.assertEqual(len(r), 2)

    def test_priority_pending_and_adjournment(self):
        r = assess_priority("CCTV pending. Matter adjourned.")
        self.assertEqual(r["score"], 3)

    def test_summary_deduplicates(self):
        r = textrank_summary(["The plaintiff alleges a claim.", "The plaintiff alleges a claim.", "The defendant denies the allegation.", "Evidence is pending."])
        self.assertEqual(len(r), len(set(r)))

    def test_impact_dimensions(self):
        r = assess_impact("A minor suffered injury and seeks compensation.")
        self.assertIn("Human impact", r)
        self.assertIn("Vulnerability impact", r)
        self.assertIn("Financial impact", r)

if __name__ == "__main__":
    unittest.main()
