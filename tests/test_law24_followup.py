"""Regression pairs for the second LAW-24 pre-merge review."""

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
from checker.engine import evaluate

NI = "sec138_complaint"
BAIL = "regular_bail"
BASE = (
    (ROOT / "tests/drafts/regular_bail_1.txt")
    .read_text()
    .replace("121/2026", "112/2026")
    .replace("06/04/2026", "10/04/2026 at Example Jail")
)
ONE = "Cheque No. 123456, amount INR 5,000."
TWO = "Cheque No. 654321, amount INR 7,000."


def hits(report, kind):
    return [f for f in report["findings"] if f["kind"] == kind]


def rule(report, rid):
    return next(r for r in report["rules"] if r["rubric_id"] == rid)


class Contents(unittest.TestCase):
    def test_heading_alone(self):
        for tail in [
            "",
            "\nPrayer: Grant regular bail.",
            "\n\nSignature: Counsel",
            " [insert here]",
        ]:
            with self.subTest(tail=tail):
                r = evaluate(BAIL, "Grounds:" + tail)
                self.assertEqual(rule(r, "BAIL-005")["status"], "missing")
                self.assertEqual(
                    hits(r, "empty_section")[0]["span"]["text"].strip(), "Grounds:"
                )

    def test_empty_section_costs_points(self):
        r = evaluate(
            BAIL,
            BASE.replace(
                "Grounds: The applicant has no criminal antecedents.",
                "The applicant has no criminal antecedents.\nGrounds:",
            ),
        )
        self.assertLess(r["overall_score"], evaluate(BAIL, BASE)["overall_score"])
        self.assertTrue(hits(r, "empty_section"))

    def test_content_after_heading(self):
        for t in [
            "Grounds:\n\n1. The applicant has strong community ties.",
            "GROUNDS FOR BAIL\nThe investigation is complete.",
            "Grounds: No risk of flight.",
        ]:
            with self.subTest(t=t):
                self.assertEqual(
                    rule(evaluate(BAIL, t), "BAIL-005")["status"], "present"
                )

    def test_empty_demand(self):
        r = evaluate("legal_notice", "Demand:\nConsequences: Suit will follow.")
        self.assertEqual(rule(r, "LN-GEN-003")["status"], "missing")

    def test_subject_changed(self):
        claim = "The applicant owns a hotel in Goa."
        for heading in ["Subject: ", "SUB: ", "Re: "]:
            r = evaluate(BAIL, BASE + heading + claim, BASE)
            self.assertEqual(
                hits(r, "unsupported_claim")[0]["span"]["text"], heading + claim[:-1]
            )
            self.assertFalse(
                hits(
                    evaluate(BAIL, BASE + heading + claim, BASE + claim),
                    "unsupported_claim",
                )
            )

    def test_subject_with_otherwise_supported_amount(self):
        r = evaluate(BAIL, "Subject: The applicant stole INR 5000", "Salary: INR 5000")
        self.assertTrue(hits(r, "unsupported_claim"))

    def test_generic_title(self):
        self.assertFalse(
            hits(
                evaluate(BAIL, "Subject: Application for regular bail", BASE),
                "unsupported_claim",
            )
        )

    def test_docx_subject_in_header(self):
        with tempfile.TemporaryDirectory() as td:
            draft = Path(td) / "draft.docx"
            facts = Path(td) / "facts.txt"
            facts.write_text(BASE)
            doc = Document()
            doc.sections[0].header.paragraphs[
                0
            ].text = "Subject: The applicant owns a hotel in Goa."
            doc.add_paragraph(BASE)
            doc.save(draft)
            r = json.loads(
                subprocess.check_output(
                    [
                        sys.executable,
                        str(ROOT / "check"),
                        "--type",
                        BAIL,
                        "--draft",
                        str(draft),
                        "--facts",
                        str(facts),
                    ]
                )
            )
            self.assertIn("header", hits(r, "unsupported_claim")[0]["span"]["location"])


class PeriodChecks(unittest.TestCase):
    def test_duration_before_action(self):
        for duration in ("90 days", "ninety days", "60 calendar days"):
            t = f"Section 138 NI Act allows {duration} to send the demand notice."
            r = evaluate(NI, t)
            self.assertEqual(r["citations"][0]["status"], "incorrect_statutory_period")
            issue = hits(r, "incorrect_statutory_period")[0]
            self.assertEqual(issue["span"]["text"], duration)
            self.assertEqual(issue["rubric_id"], "S138-005")

    def test_payment_after_notice(self):
        r = evaluate(
            NI,
            "Section 138 NI Act allows the drawer 30 days to pay after receipt of notice.",
        )
        self.assertEqual(
            hits(r, "incorrect_statutory_period")[0]["rubric_id"], "S138-006"
        )

    def test_correct_windows_and_actual_dispatch(self):
        for t in [
            "allows 30 days to send the demand notice.",
            "allows fifteen days to make payment after notice.",
            "The demand notice was sent within 8 days.",
        ]:
            self.assertFalse(
                hits(
                    evaluate(NI, "Section 138 NI Act " + t),
                    "incorrect_statutory_period",
                )
            )

    def test_month_first_deadline(self):
        for d in (
            "February 20, 2026",
            "Feb 20 2026",
            "Feb. 20th, 2026",
            "20th February 2026",
        ):
            with self.subTest(d=d):
                text = "Bank information received: 01/01/2026\nDemand notice sent: " + d
                self.assertEqual(
                    hits(evaluate(NI, text), "notice_late")[0]["span"]["text"], d
                )

    def test_day_thirty_and_thirty_one(self):
        base = "Bank information received: January 1, 2026\nDemand notice sent: "
        self.assertFalse(hits(evaluate(NI, base + "January 31, 2026"), "notice_late"))
        self.assertTrue(hits(evaluate(NI, base + "February 1, 2026"), "notice_late"))

    def test_invalid_month_first(self):
        self.assertTrue(
            hits(evaluate(NI, "Notice sent: February 30, 2026"), "invalid_date")
        )

    def test_equivalent_dates(self):
        r = evaluate(NI, "Notice sent: February 20, 2026", "Notice sent: 20/02/2026")
        self.assertFalse(hits(r, "fact_conflict"))
        self.assertFalse(hits(r, "unsupported_fact"))


class Instruments(unittest.TestCase):
    def test_separate_cheques(self):
        for sep in ("\n", " ", "\n\n"):
            r = evaluate(NI, ONE + sep + TWO)
            self.assertFalse(hits(r, "conflict"))
            self.assertFalse(hits(r, "amount_variation"))

    def test_same_number_different_amounts(self):
        r = evaluate(NI, ONE + "\n" + TWO.replace("654321", "123456"))
        hit = hits(r, "conflict")[0]
        self.assertEqual(hit["span"]["text"], "INR 7,000")
        self.assertEqual(hit["related_span"]["text"], "INR 5,000")

    def test_two_instruments_swapped_values(self):
        facts = ONE + "\n" + TWO
        draft = ONE.replace("5,000", "7,000") + "\n" + TWO.replace("7,000", "5,000")
        self.assertEqual(len(hits(evaluate(NI, draft, facts), "fact_conflict")), 2)
        self.assertFalse(hits(evaluate(NI, TWO + "\n" + ONE, facts), "fact_conflict"))

    def test_second_instrument_misquoted(self):
        r = evaluate(NI, ONE + "\n" + TWO + "\n" + TWO.replace("7,000", "8,000"))
        self.assertEqual(hits(r, "conflict")[0]["related_span"]["text"], "INR 7,000")

    def test_later_reference_still_conflicts(self):
        for ref in (
            "Prayer: Summon for cheque no. 123457.",
            "The same cheque No. 123457 for INR 5,000.",
        ):
            self.assertTrue(hits(evaluate(NI, ONE + "\n" + ref), "conflict"))

    def test_separate_presentment_windows(self):
        first = (
            "Cheque No. 123456 dated 01/01/2026 for INR 5,000\nPresented on 10/01/2026"
        )
        second = (
            "Cheque No. 654321 dated 02/02/2026 for INR 7,000\nPresented on 10/06/2026"
        )
        r = evaluate(NI, first + "\n" + second)
        self.assertFalse(hits(r, "conflict"))
        self.assertEqual(
            [f["span"]["text"] for f in hits(r, "presentment_review")], ["10/06/2026"]
        )

    def test_pdf_transaction_boundaries(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "draft.pdf"
            pdf = Canvas(str(path))
            for text in [ONE, TWO]:
                pdf.drawString(32, 740, text)
                pdf.showPage()
            pdf.save()
            r = json.loads(
                subprocess.check_output(
                    [
                        sys.executable,
                        str(ROOT / "check"),
                        "--type",
                        NI,
                        "--draft",
                        str(path),
                    ]
                )
            )
            self.assertFalse(hits(r, "conflict"))
            self.assertFalse(hits(r, "amount_variation"))


class FollowupCLI(unittest.TestCase):
    def test_all_five_cases_across_formats(self):
        cases = [
            (
                BAIL,
                "Grounds:\nPrayer: Grant regular bail.",
                None,
                "empty_section",
                "BAIL-005",
            ),
            (
                NI,
                "Section 138 NI Act allows 90 days to send the demand notice.",
                None,
                "incorrect_statutory_period",
                "S138-005",
            ),
            (
                NI,
                "Bank information received: 01/01/2026\nDemand notice sent: February 20, 2026",
                None,
                "notice_late",
                "S138-005",
            ),
            (
                BAIL,
                "Subject: The applicant owns a hotel in Goa.",
                BASE,
                "unsupported_claim",
                "BAIL-004",
            ),
            (NI, ONE + "\n" + TWO, None, None, None),
        ]
        with tempfile.TemporaryDirectory() as td:
            folder = Path(td)
            for kind, text, facts, issue, rid in cases:
                (folder / "draft.txt").write_text(text)
                doc = Document()
                pdf = Canvas(str(folder / "draft.pdf"))
                for index, line in enumerate(text.splitlines()):
                    doc.add_paragraph(line)
                    pdf.drawString(30, 760 - index * 20, line)
                doc.save(folder / "draft.docx")
                pdf.save()
                scores = []
                for ext in ("txt", "docx", "pdf"):
                    with self.subTest(case=issue, format=ext):
                        args = [
                            sys.executable,
                            str(ROOT / "check"),
                            "--type",
                            kind,
                            "--draft",
                            str(folder / f"draft.{ext}"),
                        ]
                        if facts:
                            (folder / "facts.txt").write_text(facts)
                            args.extend(["--facts", str(folder / "facts.txt")])
                        report = json.loads(subprocess.check_output(args, timeout=20))
                        scores.append(report["overall_score"])
                        if issue:
                            finding = hits(report, issue)[0]
                            self.assertEqual(finding["rubric_id"], rid)
                            self.assertEqual(
                                finding["severity"], rule(report, rid)["severity"]
                            )
                            self.assertTrue(finding["span"]["text"].strip())
                            self.assertIn(finding["span"]["text"], text)
                            self.assertTrue(finding["span"]["location"])
                        else:
                            self.assertFalse(hits(report, "conflict"))
                            self.assertFalse(hits(report, "amount_variation"))
                self.assertEqual(len(set(scores)), 1)
