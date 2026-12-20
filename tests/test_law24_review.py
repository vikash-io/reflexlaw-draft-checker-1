"""Reproductions of post-implementation misses, plus positive controls."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from checker.engine import evaluate

BAIL = "regular_bail"
NI = "sec138_complaint"
BASE = (
    (ROOT / "tests/drafts/regular_bail_1.txt")
    .read_text()
    .replace("121/2026", "112/2026")
    .replace("06/04/2026", "10/04/2026 at Example Jail")
    .replace("a non-bailable offence", "robbery under Section 309(4) BNS, a non-bailable offence")
)


class NewClaims(unittest.TestCase):
    def assert_claim(self, claim, facts=BASE):
        report = evaluate(BAIL, BASE + claim, facts)
        self.assertLess(report["overall_score"], evaluate(BAIL, BASE)["overall_score"])
        self.assertTrue(
            any(
                f["kind"] == "unsupported_claim"
                and claim.rstrip(".") in f["span"]["text"]
                for f in report["findings"]
            ),
            report["findings"],
        )

    def test_factory(self):
        self.assert_claim("The applicant runs a factory in Pune.")

    def test_unseen_verb(self):
        self.assert_claim("The applicant manages a warehouse near Mumbai.")

    def test_mixed_court_fact(self):
        self.assert_claim("The applicant visited the court in Goa yesterday.")

    def test_role_reversal(self):
        self.assert_claim("Rina paid Dev.", BASE + "Dev paid Rina.")

    def test_short_number(self):
        self.assert_claim(
            "The applicant owns 5 cars.", BASE + "The applicant owns 2 cars."
        )

    def test_supported_factory(self):
        text = BASE + "The applicant runs a factory in Pune."
        self.assertEqual(evaluate(BAIL, text, text)["findings"], [])

    def test_date_does_not_hide_claim(self):
        self.assert_claim("On 10/04/2026 the applicant left India.")

    def test_no_facts_no_hallucination_claim(self):
        report = evaluate(BAIL, BASE + "The applicant runs a factory in Pune.")
        self.assertFalse(any(f["category"] == "fidelity" for f in report["findings"]))


class CitationScreen(unittest.TestCase):
    def issue(self, text, kind):
        report = evaluate(BAIL, BASE + text)
        self.assertLess(report["overall_score"], evaluate(BAIL, BASE)["overall_score"])
        self.assertIn(kind, {f["kind"] for f in report["findings"]})
        self.assertTrue(report["review_required"])
        return report

    def test_short_form(self):
        self.issue("BNSS 999 applies to regular bail.", "section_out_of_range")
        self.issue("Cheque under 138(999) NI Act.", "invalid_subsection")

    def test_bad_subsection(self):
        self.issue(
            "The cheque was issued under Section 138(999) NI Act.", "invalid_subsection"
        )

    def test_bad_nested_subsection(self):
        self.issue("Jurisdiction under Section 142(2)(z) NI Act.", "invalid_subsection")

    def test_bnss_range(self):
        self.issue(
            "Section 999 of BNSS applies to regular bail.", "section_out_of_range"
        )

    def test_unlisted_in_range(self):
        report = self.issue("Section 123 BNSS applies here.", "unlisted_section")
        self.assertTrue(report["findings"][-1]["review_only"])

    def test_valid_nested_section(self):
        r = evaluate(NI, "Jurisdiction under Section 142(2)(a) of the NI Act")
        self.assertEqual(r["citations"][0]["status"], "matched")

    def test_valid_bail(self):
        report = evaluate(BAIL, BASE)
        self.assertEqual(report["scoring"]["automated_score"], 100)
        self.assertLess(report["overall_score"], 100)
        self.assertEqual(report["scoring"]["coverage_percent"], 50)
        self.assertEqual(len(report["scoring"]["unresolved_rule_ids"]), 12)

    def test_review_only_scores_once(self):
        unknown = "Section 123 BNSS applies here.\n"
        once = self.issue(unknown, "unlisted_section")
        twice = self.issue(unknown * 2, "unlisted_section")
        self.assertEqual(once["overall_score"], twice["overall_score"])

    def test_mixed_context(self):
        self.issue(
            "The applicant seeks regular bail under Section 138 NI Act. The cheque was returned.",
            "citation_mismatch",
        )

    def test_no_topic_leak(self):
        self.issue(
            "Section 138 NI Act applies to leases. The cheque was returned.",
            "citation_review",
        )

    def test_clause_topic(self):
        self.issue("Section 138(a) NI Act governs a demand notice.", "citation_review")

    def test_bad_scan_prevents_full_score(self):
        r = evaluate(BAIL, BASE, warnings=["Missing page"])
        self.assertLess(r["overall_score"], evaluate(BAIL, BASE)["overall_score"])


class Scans(unittest.TestCase):
    def test_scan_with_and_without_footer(self):
        import pypdfium2 as pdfium

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            # Rasterise a synthetic instrument number using a portable PDF font.
            source = root / "source.pdf"
            original = Canvas(str(source), pagesize=(600, 150))
            original.setFont("Helvetica", 30)
            original.drawString(40, 70, "Cheque number 123456")
            original.save()
            with pdfium.PdfDocument(str(source)) as doc:
                page = doc[0]
                bmp = page.render(scale=2)
                image = bmp.to_pil().copy()
                bmp.close()
                page.close()
            path = root / "scanned.pdf"
            pdf = Canvas(str(path), pagesize=(600, 300))
            for footer in ("", "Page two"):
                pdf.drawImage(ImageReader(image), 0, 120, 600, 150)
                if footer:
                    pdf.drawString(25, 20, footer)
                pdf.showPage()
            pdf.save()
            result = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "check"),
                    "--type",
                    NI,
                    "--draft",
                    str(path),
                ],
                capture_output=True,
                text=True,
                timeout=90,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            report = json.loads(result.stdout)
            self.assertTrue(report["partial_extraction"])
            self.assertEqual(
                len([x for x in report["ingestion_warnings"] if "used OCR" in x]), 2
            )
            cheque = next(r for r in report["rules"] if r["rubric_id"] == "S138-002")
            self.assertTrue(
                any("123456" in e["text"] for e in cheque["evidence"]), cheque
            )


class DocumentParity(unittest.TestCase):
    def test_all_six_drafts_in_all_formats(self):
        from docx import Document

        from checker.cli import read_document

        folder = ROOT / "tests/drafts"
        drafts = sorted(folder.glob("*_[12].txt"))
        self.assertEqual(len(drafts), 6)
        with tempfile.TemporaryDirectory() as tmp:
            for draft in drafts:
                kind = draft.stem[:-2]
                source = {"regular_bail_2": "bail", "legal_notice_1": "notice"}.get(
                    draft.stem
                )
                facts = (
                    (folder / (source + "_facts.txt")).read_text() if source else None
                )
                text = draft.read_text()
                doc = Document()
                pdf = Canvas(str(Path(tmp) / "draft.pdf"), pagesize=(1100, 850))
                for i, line in enumerate(text.splitlines()):
                    doc.add_paragraph(line)
                    pdf.drawString(20, 810 - 20 * i, line)
                pdf.save()
                doc.save(Path(tmp) / "draft.docx")
                reference = evaluate(kind, text, facts)

                def signals(report):
                    return sorted(
                        (x["kind"], x["rubric_id"], x["span"]["text"].strip())
                        for x in report["findings"]
                    )

                for ext in ("pdf", "docx"):
                    with self.subTest(name=draft.stem, ext=ext):
                        body, locations, warnings = read_document(
                            Path(tmp) / ("draft." + ext)
                        )
                        report = evaluate(kind, body, facts, locations, warnings)
                        self.assertEqual(signals(reference), signals(report))
                        self.assertEqual(
                            reference["overall_score"], report["overall_score"]
                        )
