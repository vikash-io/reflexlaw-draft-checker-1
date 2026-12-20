"""Black-box acceptance checks and boundary tests on fictional material."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from docx import Document
from reportlab.pdfgen.canvas import Canvas

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from checker.engine import data, evaluate
from checker.rules import RULES

DRAFTS = ROOT / "tests/drafts"
NI = "sec138_complaint"
BAIL = "regular_bail"
LN = "legal_notice"


def run(kind, path, facts=None):
    argv = [sys.executable, str(ROOT / "check"), "--type", kind, "--draft", str(path)]
    if facts:
        argv.extend(["--facts", str(facts)])
    return subprocess.run(argv, capture_output=True, text=True, timeout=15)


def findings(text, kind=NI, facts=None):
    return evaluate(kind, text, facts)["findings"]


def kinds(text, kind=NI, facts=None):
    return {f["kind"] for f in findings(text, kind, facts)}


class Acceptance(unittest.TestCase):
    def sample(self, name, wanted, facts=None):
        draft = DRAFTS / (name + ".txt")
        kind = name[:-2]
        result = run(kind, draft, DRAFTS / (facts + "_facts.txt") if facts else None)
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertTrue(0 <= report["overall_score"] < 100)
        rules = {r["id"]: r for r in data("rubrics", kind + ".json")["rubric"]}
        self.assertEqual(set(rules), {r["rubric_id"] for r in report["rules"]})
        text = draft.read_text()
        actual = set()
        for f in report["findings"]:
            rid = f["rubric_id"]
            actual.add((rid, f["kind"]))
            self.assertEqual(f["severity"], rules[rid]["severity"])
            s = f["span"]
            self.assertEqual(text[s["start"] : s["end"]], s["text"])
            if f["kind"] != "missing":
                self.assertTrue(s["text"].strip())
            else:
                self.assertEqual(s["role"], "insertion_anchor")
        self.assertFalse(wanted - actual, (wanted - actual, actual))

    def test_notice_wrong_balance(self):
        self.sample(
            "legal_notice_1",
            {("LN-PAY-002", "arithmetic"), ("LN-PAY-002", "fact_conflict")},
            "notice",
        )

    def test_notice_bad_date_name_citation_and_missing_demand(self):
        self.sample(
            "legal_notice_2",
            {
                ("LN-GEN-007", "invalid_date"),
                ("LN-GEN-001", "conflict"),
                ("LN-GEN-004", "section_out_of_range"),
                ("LN-GEN-003", "missing"),
            },
        )

    def test_complaint_late_notice_and_early_filing(self):
        self.sample(
            "sec138_complaint_1",
            {
                ("S138-005", "notice_late"),
                ("S138-007", "premature"),
                ("S138-002", "conflict"),
            },
        )

    def test_complaint_late_presentation_filing_and_no_jurisdiction(self):
        self.sample(
            "sec138_complaint_2",
            {
                ("S138-008", "missing"),
                ("S138-012", "presentment_review"),
                ("S138-007", "late_filing"),
            },
        )

    def test_bail_bad_custody_and_fir(self):
        self.sample(
            "regular_bail_1", {("BAIL-008", "chronology"), ("BAIL-001", "conflict")}
        )

    def test_bail_hallucination_citation_and_missing_prayer(self):
        self.sample(
            "regular_bail_2",
            {
                ("BAIL-004", "unsupported_claim"),
                ("BAIL-003", "citation_mismatch"),
                ("BAIL-002", "fact_conflict"),
                ("BAIL-022", "missing"),
            },
            "bail",
        )


class Boundaries(unittest.TestCase):
    def test_all_detectors(self):
        ids = {
            r["id"]
            for k in (LN, BAIL, NI)
            for r in data("rubrics", k + ".json")["rubric"]
        }
        self.assertEqual(len(ids), 71)
        self.assertEqual(ids, set(RULES))

    def test_calendar_boundaries(self):
        text = "Bank information received: 01/01/2026\nNotice sent: 31/01/2026"
        self.assertNotIn("notice_late", kinds(text))
        self.assertIn("notice_late", kinds(text.replace("31/01", "01/02")))

    def test_memo_is_not_receipt(self):
        text = "Memo: 01/01/2026\nNotice sent: 09/02/2026"
        self.assertIn("check_receipt", kinds(text))
        self.assertNotIn("notice_late", kinds(text))
        self.assertNotIn("check_receipt", kinds(text + "\nMemo received: 16/01/2026"))

    def test_filing_window(self):
        text = "Notice received: 15/01/2026\nFiled on "
        for date, expected in [
            ("30/01/2026", "premature"),
            ("31/01/2026", None),
            ("28/02/2026", None),
            ("01/03/2026", "late_filing"),
        ]:
            self.assertEqual(
                kinds(text + date) & {"premature", "late_filing"},
                {expected} if expected else set(),
            )

    def test_chronology(self):
        self.assertIn(
            "chronology", kinds("Notice date: 2026-01-01\nMemo dated 2 January 2026")
        )

    def test_order(self):
        self.assertIn(
            "section_order", kinds("Prayer: grant bail\nGrounds: cooperation", BAIL)
        )

    def test_same_fields(self):
        text = (
            "Cheque No. 00112\nCheque No. 00112\nAmount: ₹1,00,000\nAmount: INR 100000"
        )
        self.assertFalse(
            kinds(text, NI, text)
            & {"conflict", "fact_conflict", "unsupported_fact", "amount_variation"}
        )

    def test_labelled_money(self):
        self.assertIn("conflict", kinds("Cheque amount: 400\nCheque amount: 450"))

    def test_no_facts(self):
        self.assertEqual(evaluate(LN, "LEGAL NOTICE")["fidelity"], "skipped_no_facts")

    def test_claim_negation(self):
        self.assertIn(
            "unsupported_claim",
            kinds(
                "The applicant was arrested.", BAIL, "The applicant was not arrested."
            ),
        )

    def test_citation_list(self):
        report = evaluate(
            NI, "Cheque complaint under Sections 138 and 142 of the NI Act"
        )
        self.assertEqual(
            [c["status"] for c in report["citations"]], ["matched", "matched"]
        )

    def test_unknown_authority(self):
        self.assertIn(
            "unlisted_act", kinds("Section 5 of the Imaginary Widgets Act, 2090")
        )

    def test_weight_once(self):
        report = evaluate(
            BAIL,
            "Applicant: Asha Example\nApplicant: Mary Example\nApplicant: Rose Example",
        )
        score = report["scoring"]
        failed = {f["rubric_id"] for f in report["findings"] if not f["review_only"]}
        self.assertEqual(
            score["deducted"],
            sum(
                score["weights"][r["severity"]]
                for r in report["rules"]
                if r["rubric_id"] in failed
            ),
        )

    def test_consistent_bail(self):
        text = (
            (DRAFTS / "regular_bail_1.txt")
            .read_text()
            .replace("121/2026", "112/2026")
            .replace("06/04/2026", "10/04/2026 at Example Jail")
            .replace("a non-bailable offence", "robbery under Section 309(4) BNS, a non-bailable offence")
        )
        self.assertEqual(evaluate(BAIL, text)["findings"], [])

    def test_no_unconditional_affidavit(self):
        self.assertNotIn(
            "BAIL-024", {f["rubric_id"] for f in findings("Bail application", BAIL)}
        )


class Ingestion(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def test_docx_table_and_facts(self):
        path = self.root / "draft.docx"
        doc = Document()
        doc.add_paragraph("FIR No. 22/2026")
        doc.add_table(rows=1, cols=1).cell(0, 0).text = "FIR No. 33/2026"
        doc.save(path)
        result = run(BAIL, path, DRAFTS / "bail_facts.txt")
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertTrue(
            any(
                f["kind"] == "conflict" and "table" in f["span"]["location"]
                for f in report["findings"]
            )
        )

    def test_pdf_pages(self):
        path = self.root / "draft.pdf"
        pdf = Canvas(str(path))
        pdf.drawString(40, 750, "Cheque no. 012345")
        pdf.showPage()
        pdf.showPage()
        pdf.drawString(40, 750, "Cheque no. 012346")
        pdf.save()
        result = run(NI, path)
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertTrue(report["partial_extraction"])
        self.assertTrue(
            any(
                f["kind"] == "conflict" and f["span"]["location"] == "page 3"
                for f in report["findings"]
            )
        )

    def test_invalid_files(self):
        for name in ("empty.txt", "draft.xls", "bad.docx", "bad.pdf"):
            path = self.root / name
            path.write_bytes(b"")
            result = run(NI, path)
            self.assertEqual(result.returncode, 2)
            self.assertIn("error", json.loads(result.stderr))
            self.assertFalse(result.stdout)


class NarrativeChecks(unittest.TestCase):
    def test_cheque_in_prose(self):
        text = (
            "The cheque bearing number 321123 dated 10/12/2025 was presented on 15/12/2025.\n"
            "Cheque No. 321124"
        )
        self.assertIn("conflict", kinds(text))

    def test_prose_name_drift(self):
        text = "Applicant: Rina Sample\nThe applicant Rina Example has no convictions."
        self.assertIn("conflict", kinds(text, BAIL))

    def test_demand_is_not_ordinary_recovery(self):
        report = evaluate(LN, "Demand under Section 138 NI Act for cheque payment")
        payment = [r for r in report["rules"] if r["rubric_id"].startswith("LN-PAY")]
        self.assertTrue(
            all(r["status"] == "not_applicable" and not r["scored"] for r in payment)
        )

    def test_unknown_applicability_not_passed(self):
        report = evaluate(BAIL, "Bail application")
        rule = next(r for r in report["rules"] if r["rubric_id"] == "BAIL-024")
        self.assertFalse(rule["scored"])
        self.assertEqual(rule["status"], "applicability_unknown")

    def test_supported_narrative(self):
        text = "The applicant purchased a bicycle."
        self.assertNotIn("unsupported_claim", kinds(text, BAIL, text))

    def test_repeated_payment_requires_review(self):
        text = "Principal: INR 500\nPaid: INR 100\nPaid: INR 50\nBalance: INR 350"
        self.assertIn("arithmetic_incomplete", kinds(text, LN))
        self.assertNotIn("arithmetic", kinds(text, LN))

    def test_no_score_above_one_hundred(self):
        for kind in (LN, NI, BAIL):
            report = evaluate(kind, "Blank draft")
            self.assertEqual(report["overall_score"], 0)

    def test_facts_and_docx_have_independent_locations(self):
        text = "Cheque no. 600123\nCheque amount: Rs. 45,000"
        facts = "Cheque no. 600123\nCheque amount: INR 40,000"
        rows = [f for f in findings(text, NI, facts) if f["kind"] == "fact_conflict"]
        self.assertEqual([f["span"]["text"] for f in rows], ["Rs. 45,000"])
