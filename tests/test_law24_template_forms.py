"""Affirmative forms found while reviewing the upstream templates."""

import json
import os
from pathlib import Path
import tempfile
import unittest

from checker.cli import read_document
from checker.engine import evaluate
from test_law24_sentences import rule, write_draft

NI = "sec138_complaint"
BAIL = "regular_bail"
NOTICE = "legal_notice"
PARTIES = """Rina Example, daughter of Arun Example,
18 Lake Road, Chennai 600001 ... Complainant
VERSUS
Bela Sample, son of Hari Sample,
24 Park Street, Chennai 600002 ... Accused"""
BRANCH = "The complainant maintains the collection account at Example Bank, Adyar Branch."
LOCAL = "The said bank branch falls within the local limits of this Hon'ble Court."
STANDING = "The complainant is the payee of the cheque."
RETURN = "Facts: The cheque was returned unpaid for insufficient funds."
REQUEST = ("Demand: You are called upon to pay the cheque amount of INR 30,000 "
           "within 15 (fifteen) days from the date of receipt of this notice.")
BAIL_TITLE = ("APPLICATION FOR REGULAR BAIL UNDER SECTION 483 OF THE "
              "BHARATIYA NAGARIK SURAKSHA SANHITA, 2023")
BAIL_BODY = """IN THE COURT OF THE SESSIONS JUDGE AT CHENNAI
Neel Example ... Applicant (in custody)
VERSUS
The State (through SHO, Central Police Station) ... Respondent
""" + BAIL_TITLE + """
FIR No. 112/2026, Central Police Station
The prosecution alleges that the applicant committed robbery under Section 309(4) BNS, a non-bailable offence.
Arrest date: 09/04/2026
In judicial custody since 10/04/2026 at Central Prison, Chennai."""


class TemplateForms(unittest.TestCase):
    def supported(self, kind, text, targets):
        report = evaluate(kind, text)
        for rid in targets:
            row = rule(report, rid)
            self.assertEqual(row["outcome"], "present", row)
            self.assertEqual(row["deduction"], 0)
            for span in row["evidence"]:
                self.assertEqual(text[span["start"]:span["end"]], span["text"])
        return report

    def test_multiline_postfixed_party_roles(self):
        report = self.supported(NI, PARTIES + "\n" + STANDING, ["S138-001"])
        spans = [e["text"] for e in rule(report, "S138-001")["evidence"]]
        self.assertEqual(spans[:4], ["Rina Example", "18 Lake Road", "Bela Sample", "24 Park Street"])

    def test_local_limits_and_branch(self):
        for join in (" ", "\n"):
            with self.subTest(join=join):
                self.supported(NI, BRANCH + join + LOCAL, ["S138-008"])

    def test_dishonour_is_a_material_event(self):
        self.supported(NOTICE, RETURN + "\n" + REQUEST, ["LN-GEN-002", "LN-NI-001", "LN-GEN-006"])

    def test_act_year_is_not_a_case_date(self):
        report = self.supported(BAIL, BAIL_BODY, ["BAIL-002", "BAIL-003", "BAIL-021"])
        self.assertEqual(rule(report, "BAIL-016")["status"], "applicability_unknown")
        self.assertFalse(any(f["rubric_id"] == "BAIL-016" for f in report["findings"]))

    def test_express_savings_statement(self):
        text = ("The investigation was pending before commencement. "
                "Section 531(2)(a) BNSS saves the pending investigation under the CrPC.")
        self.supported(BAIL, text, ["BAIL-016"])

    def test_repeated_section_prefix(self):
        text = "Complaint under Section 138 read with Section 142 of the NI Act."
        cites = evaluate(NI, text)["citations"]
        self.assertEqual([(c["section"], c["act"], c["status"]) for c in cites],
                         [("138", "NI", "matched"), ("142", "NI", "matched")])

    @unittest.skipUnless(os.environ.get("DEVA_DRAFTING_ROOT"), "Requires the upstream checkout")
    def test_original_forms_across_formats(self):
        root = Path(os.environ["DEVA_DRAFTING_ROOT"]) / "skeletons"

        def sections(stem):
            path, = root.rglob(stem + ".json")
            return json.loads(path.read_bytes())["ordered_sections"]

        complaint = sections("sec_138_ni_act_complaint")
        header = next(v for v in complaint[0]["must_contain"] if "r/w" in v).split("'")[1]
        title = complaint[2]["must_contain"][0].split("'")[1]
        venue = next(s for s in complaint if "Territorial Jurisdiction" in s["title"])
        ni = "\n".join(["IN THE COURT OF THE CHIEF JUDICIAL MAGISTRATE AT CHENNAI", header,
                        complaint[1]["title"], PARTIES, title, STANDING, venue["title"], BRANCH, LOCAL])
        bail = sections("regular_bail_application")
        grounds = next(s["title"] for s in bail if "Grounds for Bail" in s["title"])
        application = BAIL_BODY + "\n" + grounds + "\nThe applicant has cooperated with the investigation."
        notice = sections("legal_notice_cheque_bounce")
        demand = next(s["title"] for s in notice if "Demand" in s["title"])
        letter = "\n".join(["Legal notice under Section 138 NI Act", RETURN, demand, REQUEST])
        with tempfile.TemporaryDirectory() as folder:
            for kind, text, ids in [
                (NI, ni, ["S138-001", "S138-019", "S138-008"]),
                (BAIL, application, ["BAIL-002", "BAIL-003", "BAIL-005", "BAIL-021"]),
                (NOTICE, letter, ["LN-GEN-002", "LN-NI-001", "LN-GEN-006"]),
            ]:
                for ext in ("txt", "docx", "pdf"):
                    with self.subTest(kind=kind, ext=ext):
                        path = Path(folder) / (kind + "." + ext)
                        write_draft(path, text)
                        extracted, _, _ = read_document(path)
                        report = self.supported(kind, extracted, ids)
                        for cite in report["citations"]:
                            self.assertEqual(cite["status"], "matched", cite)
                            self.assertEqual(extracted[cite["start"]:cite["end"]], cite["text"])
                        if kind == NI:
                            self.assertEqual([c["section"] for c in report["citations"]],
                                             ["138", "142", "138", "142", "142(2)"])
                        if kind == BAIL:
                            self.assertFalse(rule(report, "BAIL-016")["scored"])
