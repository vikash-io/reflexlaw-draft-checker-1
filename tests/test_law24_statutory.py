"""Recheck every issue and control in the 19 December review on synthetic data."""
import csv
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from checker.engine import evaluate

NI = "sec138_complaint"
BAIL = "regular_bail"
LN = "legal_notice"


def rule(report, rid):
    return next(row for row in report["rules"] if row["rubric_id"] == rid)


def hits(report, kind):
    return [f for f in report["findings"] if f["kind"] == kind]


class ReviewCases(unittest.TestCase):
    def test_all_review_examples(self):
        with (ROOT / "reports/LAW24-review-pairs.csv").open(newline="", encoding="utf8") as f:
            cases = list(csv.DictReader(f))
        self.assertEqual(len(cases), 32)
        for row in cases:
            text, target = row["Text"], row["Target"]
            with self.subTest(text=text):
                report = evaluate(row["Type"], text, row["Source facts"] or None)
                if target.startswith(("S138-", "LN-", "BAIL-")):
                    status = rule(report, target)["status"]
                    self.assertIn(status, ("present", "missing"))
                    found = status == "missing" or any(
                        f["rubric_id"] == target and not f["review_only"]
                        for f in report["findings"]
                    )
                else:
                    found = any(target in (f["category"], f["kind"]) for f in report["findings"])
                self.assertEqual(found, row["Error expected"] == "True")
                for finding in report["findings"]:
                    self.assertEqual(finding["severity"], rule(report, finding["rubric_id"])["severity"])
                    for key in ("span", "related_span"):
                        if key in finding:
                            span = finding[key]
                            self.assertEqual(text[span["start"]:span["end"]], span["text"])

    def test_cap_and_score(self):
        base = "Section 143A NI Act allows interim compensation of {} of the cheque amount."
        valid = evaluate(NI, base.format("20%"))
        for rate in ("20.01%", "21 per cent", "twenty-five percent", "50 %"):
            with self.subTest(rate=rate):
                result = evaluate(NI, base.format(rate))
                self.assertEqual(result["citations"][0]["status"], "compensation_limit")
                issue, = hits(result, "compensation_limit")
                self.assertEqual(issue["span"]["text"], rate)
                self.assertEqual(issue["rubric_id"], "S138-014")
                self.assertEqual(issue["category"], "citations")
                self.assertLess(result["overall_score"], valid["overall_score"])
        self.assertFalse(hits(valid, "compensation_limit"))

    def test_single_cheque_amount(self):
        draft = "Cheque amount: INR 1,00,000. Interim compensation of INR {} sought."
        self.assertFalse(hits(evaluate(NI, draft.format("20,000")), "compensation_limit"))
        finding, = hits(evaluate(NI, draft.format("20,001")), "compensation_limit")
        self.assertIn("20,001", finding["span"]["text"])
        self.assertIn("1,00,000", finding["related_span"]["text"])
        multiple = draft.format("25,000") + " Cheque amount: INR 2,00,000."
        self.assertFalse(hits(evaluate(NI, multiple), "compensation_limit"))

    def test_lower_request_and_wrong_ceiling_are_distinct(self):
        valid = "We request interim compensation of 10% under Section 143A NI Act."
        wrong = "Section 143A NI Act caps interim compensation at 10%."
        self.assertFalse(hits(evaluate(NI, valid), "compensation_limit"))
        self.assertTrue(hits(evaluate(NI, wrong), "compensation_limit"))

    def test_subsection_and_sentence_boundaries(self):
        text = "Section 143A(2) NI Act permits interim compensation of 25%. Interest is 30%."
        result = evaluate(NI, text)
        self.assertEqual(result["citations"][0]["status"], "compensation_limit")
        self.assertEqual([f["span"]["text"] for f in hits(result, "compensation_limit")], ["25%"])
        self.assertFalse(hits(result, "citation_review"))

    def test_rate_context(self):
        for text in (
            "Interest at 24% and interim compensation of 20%.",
            "Interim compensation at 15% plus interest at 27%.",
            "We seek twenty per cent as interim compensation.",
            "Interim compensation of 20%, not 50%.",
            "A deposit of 40% was made. We seek 10% interim compensation.",
        ):
            with self.subTest(text=text):
                result = evaluate(NI, text)
                self.assertFalse(hits(result, "compensation_limit"))
                self.assertEqual(rule(result, "S138-014")["status"], "present")
        result = evaluate(NI, "We request 35% interim compensation.")
        self.assertEqual(hits(result, "compensation_limit")[0]["category"], "consistency")

    def test_control_and_fault_routes(self):
        for valid, clauses in (
            (False, ("The director signed a letter.", "The partner is responsible for payroll.",
                     "The director was not in charge of and responsible for the business.",
                     "The offence was committed without the consent of the manager.")),
            (True, ("The director was in charge of and responsible for the business.",
                    "The offence was committed with the consent of the manager.",
                    "The offence was attributable to the officer's neglect.")),
        ):
            for clause in clauses:
                with self.subTest(clause=clause):
                    report = evaluate(NI, "The drawer is a company. " + clause)
                    self.assertEqual(rule(report, "S138-013")["status"], "present" if valid else "missing")

    def test_exact_forms(self):
        for label in ("Form 34", "Form 30", "Form 4A", "Form 3.1", "Form 43"):
            text = "The operational creditor states a default under " + label + "."
            report = evaluate(LN, text)
            self.assertEqual(rule(report, "LN-CTX-002")["status"], "missing")
            self.assertEqual(hits(report, "invalid_demand_form")[0]["span"]["text"], label)
        for label in ("Form 3", "Form No. 3", "invoice with Form 4", "invoice with Form-4"):
            report = evaluate(LN, "Operational creditor demands payment upon default by " + label)
            self.assertEqual(rule(report, "LN-CTX-002")["status"], "present")

    def test_hearing_threshold_and_forum(self):
        base = "Section 480 BNSS. Punishable with imprisonment for {} years."
        for years in ("7", "seven", "10", "fourteen", "twenty-one"):
            with self.subTest(years=years):
                text = base.format(years)
                for clause, state in (
                    (" The Public Prosecutor was heard.", "present"),
                    (" The public prosecutor was not heard.", "missing"),
                    (" The prosecutor received notice only.", "missing"),
                    ("", "missing"),
                ):
                    self.assertEqual(rule(evaluate(BAIL, text + clause), "BAIL-006")["status"], state)
        term = "Section 480 BNSS. The sentence is seven years."
        self.assertEqual(rule(evaluate(BAIL, term), "BAIL-006")["status"], "missing")
        for text in (
            "Section 480 BNSS. His loan tenure was ten years.",
            base.format("six"), base.format("5"),
            "Section 480 BNSS. The applicant has been in custody for ten years.",
            "Section 483 BNSS. The maximum sentence is ten years.",
            "Section 437 CrPC. The maximum sentence is ten years.",
            "In the High Court. Punishable with imprisonment for ten years.",
        ):
            with self.subTest(text=text):
                self.assertEqual(rule(evaluate(BAIL, text), "BAIL-006")["status"], "applicability_unknown")

    def test_job_facts_preserve_role_time_negation_and_occupation(self):
        facts = "The applicant works as an engineer."
        for subject in (
            "The applicant was employed as an engineer.",
            "The applicant is not employed as an engineer.",
            "The applicant is employed as a nurse.",
            "The respondent is employed as an engineer.",
            "The applicant is employed as an engineer in Pune.",
        ):
            with self.subTest(text=subject):
                self.assertTrue(hits(evaluate(BAIL, subject, facts), "unsupported_claim"))
        same = "The applicant is employed as an engineer."
        for draft, source in ((same, facts), (facts, same)):
            self.assertFalse(hits(evaluate(BAIL, draft, source), "unsupported_claim"))


class InsertionPoints(unittest.TestCase):
    def test_insert_before_next_section(self):
        for doc, rid, first, next_line in (
            (LN, "LN-GEN-003", "Facts: Invoice unpaid.", "Consequences: Legal action."),
            (BAIL, "BAIL-022", "Grounds: Parity.", "Place: Example"),
            (NI, "S138-008", "Complaint under Section 138", "Prayer: Summon the accused."),
            (NI, "S138-016", "Index for Section 138 complaint", "IN THE COURT OF THE MAGISTRATE"),
        ):
            with self.subTest(rid=rid):
                text = first + "\n" + next_line + "\nSignature: Counsel"
                r = evaluate(doc, text, locations=["page 1", "page 2", "page 3"])
                issue = next(x for x in hits(r, "missing") if x["rubric_id"] == rid)
                s = issue["span"]
                self.assertEqual(s["start"], text.index(next_line))
                self.assertEqual(s["end"], s["start"])
                self.assertEqual(s["role"], "insertion_anchor")
                self.assertEqual(s["placement"], "before")
                self.assertEqual(s["location"], "page 2")
                self.assertEqual(issue["related_span"]["text"], next_line)

    def test_unstructured_and_annexure_fallback(self):
        for text, where, context in (
            ("Plain text only.\n", "after", "Plain text only."),
            ("Plain text only.\nAnnexures\nItem 1", "before", "Annexures"),
        ):
            r = evaluate(BAIL, text)
            item = next(f for f in hits(r, "missing") if f["rubric_id"] == "BAIL-022")
            self.assertEqual(item["span"]["placement"], where)
            self.assertEqual(item["related_span"]["text"], context)
