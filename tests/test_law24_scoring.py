"""Scoring regressions using the original fixtures and affirmative body examples."""
import json
import os
from pathlib import Path
import unittest

from checker.engine import evaluate

DRAFTS = Path(__file__).parent / "drafts"
COLLECTION = ("The payee maintains the collection account at Example Bank, Adyar Branch, "
              "within the territorial jurisdiction of this court.")
DIRECT = ("The cheque was presented directly at the drawer's drawee bank branch at Salem "
          "within the jurisdiction of this court.")
DETENTION = ("Applicant: Neel Example\nArrest date: 09/04/2026\n"
             "In judicial custody since 10/04/2026 at Central Prison, Chennai.")
PAYMENT = ("Demand: Pay the outstanding invoice amount of INR 40,000 to Mira Example "
           "by bank transfer within 15 days.\nFailing payment, legal proceedings will follow.")


class ScoringEvidence(unittest.TestCase):
    def result(self, kind, text, rid):
        report = evaluate(kind, text)
        row, = [r for r in report["rules"] if r["rubric_id"] == rid]
        for span in row["evidence"]:
            self.assertEqual(text[span["start"]:span["end"]], span["text"])
        return row, [f for f in report["findings"] if f["rubric_id"] == rid]

    def original(self, name, rid, fields, penalty):
        text = (DRAFTS / (name + ".txt")).read_text()
        row, findings = self.result(name[:-2], text, rid)
        self.assertEqual(row["missing_fields"], fields)
        self.assertEqual(row["deduction"], penalty)
        self.assertTrue(row["review_required"])
        kind = "jurisdiction_review" if penalty == 1.5 else "missing"
        finding, = [f for f in findings if f["kind"] == kind]
        self.assertEqual(finding["severity"], row["severity"])
        span = finding["span"]
        self.assertEqual(text[span["start"]:span["end"]], span["text"])
        if kind == "missing":
            self.assertEqual(row["status"], "missing")
            self.assertEqual(span["role"], "insertion_anchor")
        else:
            self.assertEqual(row["outcome"], "review")
            self.assertIn("payee bank branch", span["text"])

    def complete(self, kind, text, rid):
        row, findings = self.result(kind, text, rid)
        self.assertEqual(findings, [])
        self.assertEqual(row["outcome"], "present")
        self.assertEqual(row["deduction"], 0)
        self.assertNotIn("missing_fields", row)

    def test_original_venue(self):
        self.original("sec138_complaint_1", "S138-008",
                      ["branch location", "account or direct presentation route"], 1.5)

    def test_original_custody(self):
        for name in ("regular_bail_1", "regular_bail_2"):
            self.original(name, "BAIL-002", ["place of detention"], 2)

    def test_original_payment(self):
        self.original("legal_notice_1", "LN-PAY-004", ["demand amount", "payment recipient"], 2)

    def test_both_routes(self):
        for paragraph in (COLLECTION, DIRECT,
                          "The complainant maintains an account at Adyar Branch. "
                          "The said branch falls within the jurisdiction of this court."):
            self.complete("sec138_complaint", paragraph, "S138-008")

    def test_custody_in_prose(self):
        self.complete("regular_bail", DETENTION, "BAIL-002")

    def test_demand_in_prose_and_fields(self):
        for text in (PAYMENT, "Please remit the outstanding sum of Rs. 40,000.\n"
                     "Payee: Mira Example\nPayment mode: NEFT\nOtherwise legal action will follow."):
            self.complete("legal_notice", text, "LN-PAY-004")

    @unittest.skipUnless(os.environ.get("DEVA_DRAFTING_ROOT"), "Upstream checkout unavailable")
    def test_upstream_sections_with_supported_bodies(self):
        root = Path(os.environ["DEVA_DRAFTING_ROOT"]) / "skeletons"
        for stem, title, kind, body, rid in [
            ("sec_138_ni_act_complaint", "Territorial Jurisdiction", "sec138_complaint", COLLECTION, "S138-008"),
            ("regular_bail_application", "Custody Status", "regular_bail", DETENTION, "BAIL-002"),
            ("legal_notice_money_recovery", "Demand for Principal", "legal_notice", PAYMENT, "LN-PAY-004"),
        ]:
            path, = root.rglob(stem + ".json")
            sections = json.loads(path.read_bytes())["ordered_sections"]
            section, = [s for s in sections if title in s["title"]]
            self.assertTrue(section["must_contain"])
            self.complete(kind, section["title"] + "\n" + body, rid)
