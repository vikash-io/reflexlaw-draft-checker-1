"""Regression evidence from the original six fixtures, Deva headings and complete examples."""
import hashlib
import json
import os
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from checker.engine import evaluate

NI = "sec138_complaint"
LN = "legal_notice"
BAIL = "regular_bail"


def sample(name):
    return (ROOT / "tests" / "drafts" / (name + ".txt")).read_text(encoding="utf-8")


def row(report, rid):
    return next(r for r in report["rules"] if r["rubric_id"] == rid)


class Particulars(unittest.TestCase):
    def assert_credit(self, kind, text, rid):
        result = row(evaluate(kind, text), rid)
        self.assertEqual(result["outcome"], "present", result)
        self.assertEqual(result["deduction"], 0)
        for span in result["evidence"]:
            self.assertEqual(text[span["start"]:span["end"]], span["text"])
        return result

    def test_unresolved_notice_window(self):
        text = sample("sec138_complaint_2")
        report = evaluate(NI, text)
        issue, = [f for f in report["findings"] if f["kind"] == "notice_timing_review"]
        self.assertEqual(issue["event"], "bank_info")
        self.assertTrue(issue["review_only"])
        self.assertEqual(issue["span"]["text"], "16/05/2026")
        result = row(report, "S138-005")
        self.assertEqual(result["outcome"], "review")
        self.assertEqual(result["deduction"], result["possible"] / 2)
        self.assertFalse(any(f["kind"] == "notice_late" for f in report["findings"]))

    def test_notice_endpoints(self):
        text = ("The bank informed the payee of dishonour on 01/01/2026.\n"
                "The payee sent the written demand notice to the drawer on 31/01/2026, demanding the cheque amount.")
        result = self.assert_credit(NI, text, "S138-005")
        endpoints = {e["event"]: e["text"] for e in result["evidence"] if "event" in e}
        self.assertEqual(endpoints, {"bank_info": "01/01/2026", "notice": "31/01/2026"})

    def test_drawee_and_drawer(self):
        result = row(evaluate(NI, sample("sec138_complaint_2")), "S138-002")
        self.assertEqual(result["missing_fields"], ["drawer", "drawee bank"])
        self.assertEqual(result["presence"], "missing")
        self.assertEqual(result["deduction"], result["possible"])
        result = row(evaluate(NI, sample("sec138_complaint_1")), "S138-002")
        self.assertEqual(result["missing_fields"], ["drawer"])

    def test_complete_instruments(self):
        text = ("Drawer: Bela Sample\nCheque no. 731280 dated 02/01/2026 for INR 30,000 "
                "drawn on Example Bank, Park Branch.")
        self.assert_credit(NI, text, "S138-002")
        text += ("\nThe accused issued cheque no. 731281 dated 05/01/2026 "
                 "for INR 20,000 drawn on Example Bank, Park Branch.")
        self.assertEqual(len(self.assert_credit(NI, text, "S138-002")["evidence"]), 10)

    def test_fir_and_bail_are_separate(self):
        for name in ("regular_bail_1", "regular_bail_2"):
            report = evaluate(BAIL, sample(name))
            result = row(report, "BAIL-001")
            self.assertEqual(result["missing_fields"], ["offence provision"])
            self.assertEqual(result["presence"], "missing")
            self.assertEqual(result["deduction"], result["possible"])

    def test_application_must_select_a_bail_provision(self):
        report = evaluate(BAIL, sample("regular_bail_2"))
        result = row(report, "BAIL-014")
        self.assertEqual(result["outcome"], "failed")
        self.assertEqual(result["deduction"], result["possible"])
        self.assertIn(("BAIL-003", "citation_mismatch"),
                      {(f["rubric_id"], f["kind"]) for f in report["findings"]})
        self.assertEqual(row(evaluate(BAIL, sample("regular_bail_1")), "BAIL-014")["outcome"], "review")

    def test_supported_charges_and_forums(self):
        for court, number, offence, provision, classification in [
            ("Sessions Judge", "483", "robbery", "309(4)", "non-bailable"),
            ("Judicial Magistrate", "480", "theft", "303(2)", "non-bailable"),
            ("Judicial Magistrate", "478", "voluntarily causing hurt", "115(2)", "bailable"),
            ("High Court", "483", "cheating inducing delivery of property", "318(4)", "non-bailable"),
        ]:
            with self.subTest(provision=provision):
                text = (f"IN THE COURT OF THE {court}\nApplication for regular bail under "
                        f"Section {number} of the Bharatiya Nagarik Suraksha Sanhita, 2023\n"
                        "FIR No. 112/2026, Central Police Station\n"
                        f"The alleged offence is {offence} under Section {provision} BNS, "
                        f"a {classification} offence.")
                self.assert_credit(BAIL, text, "BAIL-001")
                result = self.assert_credit(BAIL, text, "BAIL-014")
                self.assertTrue(any(e.get("schedule_url") for e in result["evidence"]))

    def test_names_require_contact_evidence(self):
        for name in ("legal_notice_1", "legal_notice_2"):
            result = row(evaluate(LN, sample(name)), "LN-GEN-001")
            self.assertEqual(result["missing_fields"],
                             ["sender address or contact", "recipient address or contact"])
            self.assertEqual(result["deduction"], result["possible"])

    def test_multiline_delivery_blocks(self):
        for header in ("From: Mira Example\n12 Sample Road, Pune\nTo,\nNilan Example\n8 South Street, Pune",
                       "Sender: Mira Example, mira@example.org\nRecipient: Nilan Example, nilan@example.org"):
            self.assert_credit(LN, header, "LN-GEN-001")

    def test_explicit_and_inferred_citations(self):
        report = evaluate(NI, "Statutory demand notice under Section 138(b) NI Act.\n"
                             "Limitation u/s 142(1)(b)")
        self.assertEqual([(c["act"], c["rubric_id"], c["act_inferred"]) for c in report["citations"]],
                         [("NI", "S138-005", False), ("NI", "S138-007", True)])

    def test_actual_complaint_headings(self):
        manifest = json.loads((ROOT / "integration/skeleton-snapshot/MANIFEST.json").read_bytes())
        entry, = [f for f in manifest["files"] if f["upstream_path"].endswith("/sec_138_ni_act_complaint.json")]
        checkout = os.environ.get("DEVA_DRAFTING_ROOT")
        path = Path(checkout) / entry["upstream_path"] if checkout else ROOT / entry["path"]
        if not checkout and not path.exists():
            self.skipTest("Set DEVA_DRAFTING_ROOT to the pinned upstream checkout")
        raw = path.read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(), entry["sha256"])
        template = json.loads(raw)
        titles = "\n".join(s["title"] for s in template["ordered_sections"])
        citations = evaluate(template["doc_type"], titles)["citations"]
        self.assertEqual({c["section"]: c["rubric_id"] for c in citations}, {
            "138(b)": "S138-005", "141": "S138-013", "142(2)": "S138-008", "142(1)(b)": "S138-007",
        })
        for ref in citations:
            self.assertTrue(ref["act_inferred"])
            self.assertEqual((ref["status"], ref["act"]), ("matched", "NI"))
            self.assertTrue(ref["source_url"].startswith("https://indiacode.gov.in/"))
            self.assertEqual(titles[ref["start"]:ref["end"]], ref["text"])
