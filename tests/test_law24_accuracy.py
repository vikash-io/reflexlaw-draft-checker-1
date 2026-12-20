"""Paired errors and controls from the 64-case audit, plus nearby counterexamples."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from checker.engine import evaluate

DRAFTS = ROOT / "tests/drafts"
BAIL = (DRAFTS / "regular_bail_1.txt").read_text().replace("121/2026", "112/2026").replace("06/04/2026", "10/04/2026 at Example Jail")
COMPLAINT = (DRAFTS / "sec138_complaint_1.txt").read_text().replace("731289", "731280").replace("25/02", "10/03")
NOTICE = (DRAFTS / "legal_notice_1.txt").read_text()


class AccuracyTests(unittest.TestCase):
    def check(self, doc, text, target, expected, facts=None):
        with self.subTest(text=text, facts=facts):
            report = evaluate(doc, text, facts)
            hits = [f for f in report["findings"] if target in (f["kind"], f["category"])]
            self.assertEqual(bool(hits), expected, hits)
            for hit in hits:
                span = hit["span"]
                self.assertTrue(hit["rubric_id"] and hit["severity"] and span["text"].strip())
                self.assertEqual(text[span["start"]:span["end"]], span["text"])

    def test_dispatch_day_30_vs_31(self):
        for phrase in (
            "Demand notice sent:", "Notice dispatched on", "The payee dispatched the demand notice on",
            "Notice was posted on", "Notice mailed on", "Written demand notice was sent on",
            "We sent the demand notice by registered post on", "Demand notice issued on",
        ):
            for day in (11, 12):
                text = COMPLAINT.replace("Demand notice sent: 15/02/2026", f"{phrase} {day}/02/2026")
                self.check("sec138_complaint", text, "notice_late", day == 12)

    def test_statutory_limit(self):
        for phrase in (
            "Section 138 NI Act allows # days to send a demand notice.",
            "Section 138 NI Act gives the payee # days to send a demand notice.",
            "Under Section 138 NI Act, the payee has # days to issue a demand notice.",
            "Section 138 NI Act requires notice within # days of receiving bank information.",
            "Under Section 138 NI Act, notice must be sent no later than # days after receiving bank information.",
            "Section 138 NI Act prescribes a # day time limit for sending the notice.",
        ):
            for days in ("30", "90"):
                self.check("sec138_complaint", phrase.replace("#", days), "incorrect_statutory_period", days == "90")

    def test_signature_status(self):
        for bad, values in (
            (True, ("Not signed", "Unsigned", "Awaiting signature", "To be signed", "___", "")),
            (False, ("Counsel", "Neel Example", "N. Example", "Advocate Neel Example",
                     "Counsel for Applicant", "Neel Example, Advocate")),
        ):
            for value in values:
                self.check("regular_bail", BAIL.replace("Signature: Counsel", "Signature: " + value),
                           "blank_signature", bad)

    def test_paraphrases_and_omissions(self):
        for source, draft in (
            ("lived in Pune", "resided in Pune"), ("is a teacher", "works as a teacher"),
            ("has two children", "has 2 children"), ("owns a car", "owns a car"),
            ("travelled to Mumbai", "travelled to Mumbai"), ("is married", "is married"),
        ):
            for omitted in (True, False):
                facts = BAIL if omitted else BAIL + f"The applicant {source}."
                self.check("regular_bail", BAIL + f"The applicant {draft}.", "fidelity", omitted, facts)

    def test_changed_facts_remain_visible(self):
        for source, draft in (
            ("lived in Pune", "resided in Goa"), ("is not a teacher", "works as a teacher"),
            ("has two children", "has 3 children"), ("lived in Pune", "resides in Pune"),
        ):
            self.check("regular_bail", BAIL + f"The applicant {draft}.", "fidelity", True,
                       BAIL + f"The applicant {source}.")

    def test_balance_aliases(self):
        for label in ("Outstanding balance", "Balance due", "Amount outstanding",
                      "Outstanding balance payable", "Net balance", "Balance outstanding"):
            for amount in ("40,000", "45,000"):
                text = NOTICE.replace("Outstanding balance: INR 45,000", f"{label}: INR {amount}")
                self.check("legal_notice", text, "arithmetic", amount == "45,000")
