"""Use unchanged submitted drafts and affirmative examples with upstream wording."""
import json
import os
from pathlib import Path
import unittest

from checker.engine import evaluate

DRAFTS = Path(__file__).parent / "drafts"
NI = "sec138_complaint"
LN = "legal_notice"
COURT = "IN THE COURT OF THE JUDICIAL MAGISTRATE AT CHENNAI"
MEMO = """Complainant: Rina Example
Address: 18 Lake Road, Chennai 600001
Versus
Accused: Bela Sample, 24 Park Street, Chennai 600002"""
STANDING = "The complainant is the payee of the cheque."
DATES = ("Cheque no. 731280, INR 30,000 drawn on Example Bank.\n"
         "The bank informed the payee of dishonour on 01/01/2026.\n"
         "The payee sent a written demand notice to the drawer on 16/01/2026")
TERMS = "Under clause 7 of the agreement, please pay the outstanding amount within fifteen days."


def row(report, rid):
    return next(r for r in report["rules"] if r["rubric_id"] == rid)


class Coverage(unittest.TestCase):
    def check(self, doc, text, rid, facts=None, kind=None, deduction=0):
        report = evaluate(doc, text, facts)
        result = row(report, rid)
        self.assertEqual(result["deduction"], deduction)
        findings = [f for f in report["findings"] if f["rubric_id"] == rid]
        if kind:
            self.assertIn(kind, {f["kind"] for f in findings})
        else:
            self.assertEqual(findings, [])
            self.assertEqual(result["outcome"], "present")
        spans = list(result["evidence"])
        for f in findings:
            self.assertEqual(f["severity"], result["severity"])
            spans.append(f["span"])
            if "related_span" in f:
                spans.append(f["related_span"])
        for span in spans:
            self.assertEqual(text[span["start"]:span["end"]], span["text"])
        return report

    def test_original_complaints_need_each_address(self):
        for p in sorted(DRAFTS.glob("sec138_complaint_*.txt")):
            report = self.check(NI, p.read_text(), "S138-001", kind="missing", deduction=3)
            self.assertEqual(row(report, "S138-001")["missing_fields"],
                             ["complainant address", "accused address"])

    def test_original_caption_order(self):
        for p in sorted(DRAFTS.glob("sec138_complaint_*.txt")):
            report = self.check(NI, p.read_text(), "S138-019", kind="section_order", deduction=1)
            issue = next(f for f in report["findings"] if f["rubric_id"] == "S138-019")
            self.assertTrue(issue["span"]["text"].startswith("Complaint under"))
            self.assertIn("Complainant", issue["related_span"]["text"])

    def test_notice_content_and_timing_are_separate(self):
        for i, time, deduction in [(1, "notice_late", 3), (2, "notice_timing_review", 1.5)]:
            text = (DRAFTS / f"sec138_complaint_{i}.txt").read_text()
            report = self.check(NI, text, "S138-005", kind="demand_amount_review", deduction=deduction)
            self.assertIn(time, {f["kind"] for f in report["findings"] if f["rubric_id"] == "S138-005"})
            self.assertEqual(row(report, "S138-005")["missing_fields"], ["demand for the cheque amount"])

    def test_deadline_format_credit_is_separate(self):
        text = (DRAFTS / "legal_notice_1.txt").read_text()
        facts = (DRAFTS / "notice_facts.txt").read_text()
        report = self.check(LN, text, "LN-GEN-006", facts, "compliance_basis_review", 1)
        self.assertEqual(row(report, "LN-FMT-002")["deduction"], 0)
        self.assertEqual(row(report, "LN-GEN-006")["outcome"], "review")

    def test_named_parties_and_complete_caption(self):
        text = "\n".join([COURT, MEMO, "Complaint under Section 138 NI Act", STANDING])
        self.check(NI, text, "S138-001")
        self.check(NI, text, "S138-019")

    def test_multiple_named_parties(self):
        text = "\n".join([COURT, MEMO, "Accused No. 2: Hari Example, 32 Elm Street, Chennai 600003",
                          "Complaint under Section 138 NI Act", STANDING])
        result = self.check(NI, text, "S138-001")
        self.check(NI, text, "S138-019")
        self.assertTrue(any("Elm Street" in e["text"] for e in row(result, "S138-001")["evidence"]))

    def test_notice_requests_identified_sum(self):
        for action in (", demanding payment of INR 30,000 within 15 days of receipt.",
                       ".\nThe notice called upon the drawer to pay the dishonoured cheque amount.",
                       ", requiring the drawer to remit the face value of the cheque."):
            with self.subTest(action=action):
                self.check(NI, DATES + action, "S138-005")

    def test_contract_period(self):
        self.check(LN, TERMS, "LN-GEN-006")

    def test_period_supported_by_facts(self):
        report = self.check(LN, "Demand: Please pay the outstanding amount within 15 days.", "LN-GEN-006", TERMS)
        source, = row(report, "LN-GEN-006")["source_evidence"]
        self.assertEqual(TERMS[source["start"]:source["end"]], "within fifteen days")

    def test_receipt_linked_cheque_notice(self):
        text = ("Notice under Section 138 NI Act. The cheque was dishonoured.\n"
                "Please pay the cheque amount of INR 30,000 within 15 days of receipt of this notice.")
        self.check(LN, text, "LN-GEN-006")

    @unittest.skipUnless(os.environ.get("DEVA_DRAFTING_ROOT"), "Requires the upstream template checkout")
    def test_deva_memo_heading_and_demand_sections(self):
        root = Path(os.environ["DEVA_DRAFTING_ROOT"]) / "skeletons"

        def section(stem, label):
            path, = root.rglob(stem + ".json")
            sections = json.loads(path.read_bytes())["ordered_sections"]
            return next(s for s in sections if label in s["title"])

        stem = "sec_138_ni_act_complaint"
        memo = section(stem, "Memo of Parties")
        title = section(stem, "Complaint Heading")["must_contain"][0].split("'")[1]
        demand = section(stem, "Statutory Demand Notice")
        text = "\n".join([COURT, memo["title"], MEMO, title, STANDING, demand["title"],
                          DATES + ", demanding payment of the cheque amount within 15 days of receipt."])
        for rid in ("S138-001", "S138-019", "S138-005"):
            self.check(NI, text, rid)
        notice = section("legal_notice_money_recovery", "Demand for Principal")
        self.check(LN, notice["title"] + "\n" + TERMS, "LN-GEN-006")
