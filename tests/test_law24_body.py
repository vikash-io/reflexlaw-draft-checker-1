"""Regression checks with the original upstream headings and affirmative body examples."""
import hashlib
import json
import os
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from checker.engine import evaluate
from checker.body import body_text

# Document identifiers and affected rules, without redistributing upstream text.
BASELINE = {
    "legal_notice_breach_of_contract": ("LN-GEN-002",),
    "legal_notice_cheque_bounce": ("LN-GEN-004", "LN-GEN-007", "LN-NI-001"),
    "legal_notice_consumer_complaint": (),
    "legal_notice_defamation": (),
    "legal_notice_general": ("LN-GEN-002", "LN-GEN-007"),
    "legal_notice_money_recovery": ("LN-GEN-002", "LN-GEN-007"),
    "legal_notice_property_dispute": ("LN-GEN-007",),
    "legal_notice_salary_non_payment": ("LN-GEN-004", "LN-GEN-007", "LN-PAY-001"),
    "legal_notice_tenant_eviction": ("LN-GEN-002", "LN-GEN-007"),
    "regular_bail_application": ("BAIL-002", "BAIL-003", "BAIL-009", "BAIL-012", "BAIL-013"),
    "sec_138_ni_act_complaint": ("S138-003", "S138-004", "S138-007", "S138-012"),
}
TARGETS = {rid for rules in BASELINE.values() for rid in rules}
NOTICE = """LEGAL NOTICE
Ref: LN-18 by registered post
From: Mira Example, mira@example.org
To: Nilan Example, nilan@example.org
Subject: Recovery of invoice dues
Facts: Under the agreement dated 01/02/2026, invoice no. INV-432 was issued.
Principal: INR 50,000
Payments received: INR 10,000
Outstanding balance: INR 40,000
Legal basis: Breach of contract.
Demand: Pay INR 40,000 to Mira Example by bank transfer within 15 days.
Consequences: Failing payment, proceedings will follow.
Date: 10/03/2026
Signature: Mira Example"""
DEMAND = ("The cheque was returned unpaid.\n"
          "Please pay the cheque amount of INR 40,000 within 15 days of receipt of this notice.")
COMPLAINT = """The accused issued the cheque in discharge of a legally enforceable debt.
Cheque date: 02/01/2026
Presented on 10/01/2026
Return memo: 11/01/2026
Bank information received: 12/01/2026
Written demand notice sent: 16/01/2026
Notice served: 18/01/2026
The drawer failed to pay within fifteen days.
Cause of action arose on 03/02/2026
Complaint filed on 12/02/2026"""
BAIL = """IN THE COURT OF THE SESSIONS JUDGE
Applicant: Neel Example
Regular bail application under Section 483 BNSS
FIR No. 112/2026, Central Police Station
The prosecution alleges that the applicant committed robbery under Section 309(4) BNS, a non-bailable offence.
Arrest date: 09/04/2026
In judicial custody since 10/04/2026 at Example Jail.
The applicant has no criminal antecedents.
This is the first bail application in this case.
The applicant is willing to execute a bond and furnish sureties."""


def rows(kind, text):
    return {r["rubric_id"]: r for r in evaluate(kind, text)["rules"]}


class BodyEvidence(unittest.TestCase):
    def assert_present(self, kind, text, targets):
        result = rows(kind, text)
        for rid in targets:
            with self.subTest(rule=rid):
                item = result[rid]
                self.assertEqual(item["outcome"], "present", item)
                self.assertTrue(item["evidence"])
                for e in item["evidence"]:
                    self.assertEqual(text[e["start"]:e["end"]], e["text"])
                    self.assertTrue(e["text"].strip())

    def test_all_fourteen_positive_controls(self):
        cases = [
            ("legal_notice", NOTICE, {"LN-GEN-002", "LN-GEN-004", "LN-GEN-007", "LN-PAY-001"}),
            ("legal_notice", DEMAND, {"LN-NI-001"}),
            ("regular_bail", BAIL, set(BASELINE["regular_bail_application"])),
            ("sec138_complaint", COMPLAINT, set(BASELINE["sec_138_ni_act_complaint"])),
        ]
        self.assertEqual(set.union(*(ids for _, _, ids in cases)), TARGETS)
        for kind, text, ids in cases:
            self.assert_present(kind, text, ids)

    def test_generic_allegation_is_reviewed(self):
        text = (ROOT / "tests/drafts/regular_bail_1.txt").read_text()
        self.assertEqual(rows("regular_bail", text)["BAIL-004"]["outcome"], "review")
        self.assert_present("regular_bail", BAIL, ["BAIL-004"])

    def test_presentation_review_propagates_to_validity(self):
        text = (ROOT / "tests/drafts/sec138_complaint_2.txt").read_text()
        result = rows("sec138_complaint", text)
        for rid in ("S138-004", "S138-012"):
            self.assertEqual(result[rid]["outcome"], "review")
            self.assertGreater(result[rid]["deduction"], 0)

    def test_currency_with_reminders(self):
        text = "The client issued two reminders for the overdue invoice of Rs. 8,000."
        result = rows("legal_notice", text)["LN-PAY-001"]
        self.assertEqual(result["outcome"], "present")
        self.assertIn("Rs. 8,000", [e["text"] for e in result["evidence"]])

    def test_inline_and_numbered_bodies(self):
        for sep in [": ", " — ", "\n", "\r\n"]:
            text = "Paragraph 2 — Facts" + sep + "Our client supplied the goods on 10/03/2026."
            self.assert_present("legal_notice", text, ["LN-GEN-002"])
        self.assert_present("regular_bail", "2. The applicant has no criminal antecedents.",
                            ["BAIL-009"])


class DevaBodyEvidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        files = json.loads((ROOT / "integration/skeleton-snapshot/MANIFEST.json").read_bytes())["files"]
        upstream = os.environ.get("DEVA_DRAFTING_ROOT")
        if not upstream and not (ROOT / files[0]["path"]).exists():
            raise unittest.SkipTest("Set DEVA_DRAFTING_ROOT to the pinned upstream checkout")
        cls.templates = {}
        for item in files:
            path = Path(upstream) / item["upstream_path"] if upstream else ROOT / item["path"]
            raw = path.read_bytes()
            if hashlib.sha256(raw).hexdigest() != item["sha256"]:
                raise AssertionError(path.name)
            d = json.loads(raw)
            cls.templates[Path(item["upstream_path"]).stem] = (
                d["doc_type"], [section["title"] for section in d["ordered_sections"]]
            )

    def test_exact_original_heading_sets(self):
        self.assertEqual(set(self.templates), set(BASELINE))
        self.assertEqual(sum(map(len, BASELINE.values())), 23)
        self.assertEqual(len(TARGETS), 14)
        self.assertEqual(sum(len(titles) for _, titles in self.templates.values()), 130)
        for name, (kind, titles) in self.templates.items():
            with self.subTest(template=name):
                original = "\n".join(titles)
                content = body_text(original)
                self.assertEqual(len(content), len(original))
                self.assertFalse(content.strip())
                for index, title in enumerate(titles):
                    with self.subTest(heading=index+1):
                        single = rows(kind, title)
                        self.assertFalse([rid for rid, r in single.items() if r["outcome"] == "present"])
                result = rows(kind, original)
                for rid in BASELINE[name]:
                    self.assertEqual(result[rid]["presence"], "missing", rid)
                    self.assertFalse(result[rid]["evidence"], rid)
                self.assertFalse([rid for rid, item in result.items() if item["outcome"] == "present"])

    def test_original_titles_with_matching_bodies(self):
        for name, section, body, rid in [
            ("legal_notice_salary_non_payment", "Reminders", "The overdue salary is INR 40,000.", "LN-PAY-001"),
            ("legal_notice_cheque_bounce", "15-Day Demand", DEMAND, "LN-NI-001"),
            ("regular_bail_application", "Furnish", "The applicant will furnish sufficient sureties.", "BAIL-012"),
            ("regular_bail_application", "Prior Bail", "This is the first bail application.", "BAIL-013"),
            ("sec_138_ni_act_complaint", "Debt", COMPLAINT.splitlines()[0], "S138-003"),
            ("sec_138_ni_act_complaint", "Presentation", COMPLAINT, "S138-004"),
            ("sec_138_ni_act_complaint", "Limitation", COMPLAINT, "S138-007"),
        ]:
            kind, titles = self.templates[name]
            title = next(t for t in titles if section in t)
            with self.subTest(template=name, rule=rid):
                text = title + "\n" + body
                item = rows(kind, text)[rid]
                self.assertEqual(item["outcome"], "present", item)
                self.assertTrue(item["evidence"])
                for span in item["evidence"]:
                    self.assertGreaterEqual(span["start"], len(title)+1)
                    self.assertEqual(span["text"], text[span["start"]:span["end"]])
