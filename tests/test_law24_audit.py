"""Regression pairs from the pre-merge review. All examples are fictional."""

import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from checker.engine import evaluate
from checker.evidence import fields

NI = "sec138_complaint"
BAIL = "regular_bail"
LN = "legal_notice"
BASE = (
    (ROOT / "tests/drafts/regular_bail_1.txt")
    .read_text()
    .replace("121/2026", "112/2026")
    .replace("06/04/2026", "10/04/2026 at Example Jail")
    .replace("a non-bailable offence", "robbery under Section 309(4) BNS, a non-bailable offence")
)


def status(report, rid):
    return next(row["status"] for row in report["rules"] if row["rubric_id"] == rid)


def issues(report, kind):
    return [item for item in report["findings"] if item["kind"] == kind]


class DraftReview(unittest.TestCase):
    def test_unfilled_party(self):
        for blank in [
            "[NAME]",
            "[Applicant Name]",
            "<name>",
            "{{client}}",
            "",
            "___",
            "TBD",
        ]:
            with self.subTest(blank=blank):
                draft = BASE.replace("Neel Example", blank)
                report = evaluate(BAIL, draft)
                self.assertEqual(status(report, "BAIL-002"), "missing")
                hit = issues(report, "placeholder")[0]
                self.assertEqual(hit["rubric_id"], "BAIL-002")
                self.assertTrue(hit["span"]["text"])

    def test_signature_three_formats(self):
        for doc, rid in [(NI, "S138-021"), (LN, "LN-GEN-007"), (BAIL, "BAIL-023")]:
            for value in ["______", "[signature]", ""]:
                r = evaluate(doc, "Place: Pune\nDate: 12/04/2026\nSignature: " + value)
                self.assertEqual(status(r, rid), "missing")
                self.assertEqual(issues(r, "blank_signature")[0]["rubric_id"], rid)

    def test_completed_fields(self):
        report = evaluate(BAIL, BASE)
        self.assertFalse(issues(report, "placeholder"))
        self.assertFalse(issues(report, "blank_signature"))
        self.assertEqual(status(report, "BAIL-023"), "present")

    def test_changed_location(self):
        for doc, rid in [(NI, "S138-021"), (LN, "LN-GEN-007"), (BAIL, "BAIL-023")]:
            r = evaluate(
                doc, BASE.replace("Place: Example City", "Place: Kolkata"), BASE
            )
            hit = issues(r, "fact_conflict")[0]
            self.assertEqual((hit["rubric_id"], hit["span"]["text"]), (rid, "Kolkata"))

    def test_location_alias(self):
        self.assertFalse(
            issues(evaluate(BAIL, "Place: Pune", "City: PUNE"), "fact_conflict")
        )
        self.assertTrue(
            issues(
                evaluate(BAIL, "Place: Pune", "Applicant: Ada Example"),
                "unsupported_fact",
            )
        )

    def test_unlabelled_name_variation(self):
        draft = BASE + "In the circumstances, Neela Example seeks release."
        report = evaluate(BAIL, draft)
        hit = issues(report, "name_variation")[0]
        self.assertTrue(hit["review_only"])
        self.assertEqual(hit["span"]["text"], "Neela Example")
        self.assertEqual(hit["related_span"]["text"], "Neel Example")
        self.assertLess(report["overall_score"], evaluate(BAIL, BASE)["overall_score"])

    def test_two_declared_parties(self):
        draft = (
            BASE.replace("State of Example", "Neela Example")
            + "Neela Example appeared."
        )
        self.assertFalse(issues(evaluate(BAIL, draft), "name_variation"))

    def test_denial(self):
        for text in [
            "The complainant does not allege any enforceable debt.",
            "There is no legally enforceable liability.",
            "The debt is not legally enforceable.",
        ]:
            r = evaluate(NI, text)
            self.assertEqual(status(r, "S138-003"), "missing")
            self.assertTrue(issues(r, "denied_debt"))

    def test_attributed_defence(self):
        r = evaluate(
            NI,
            "The complainant alleges a legally enforceable debt. The accused denies the debt.",
        )
        self.assertEqual(status(r, "S138-003"), "present")
        self.assertFalse(issues(r, "denied_debt"))


class Periods(unittest.TestCase):
    def test_proposition(self):
        for duration in ["90 days", "ninety days", "60-day"]:
            text = f"Section 138 NI Act requires a demand notice within {duration}."
            r = evaluate(NI, text)
            self.assertEqual(r["citations"][0]["status"], "incorrect_statutory_period")
            hit = issues(r, "incorrect_statutory_period")[0]
            self.assertEqual(hit["span"]["text"], duration)
            self.assertEqual(hit["rubric_id"], "S138-005")
            self.assertFalse(hit["review_only"])

    def test_original_bail_context(self):
        r = evaluate(
            BAIL, BASE + "Section 138 NI Act requires a demand notice within 90 days."
        )
        self.assertTrue(issues(r, "incorrect_statutory_period"))

    def test_payment_rule(self):
        r = evaluate(
            NI, "Section 138 NI Act requires the drawer to pay within 30 days."
        )
        self.assertEqual(
            issues(r, "incorrect_statutory_period")[0]["rubric_id"], "S138-006"
        )

    def test_correct_periods(self):
        for statement in [
            "requires notice within thirty days and payment within 15 days",
            "requires a written demand notice within 30 days",
            "notice was issued within 10 days",
        ]:
            r = evaluate(NI, "Section 138 NI Act " + statement + ".")
            self.assertFalse(issues(r, "incorrect_statutory_period"))

    def test_natural_late_notice(self):
        for text in [
            "The bank informed the complainant of dishonour on 01/01/2026. The complainant sent the demand notice on 20/02/2026.",
            "On 1 January 2026 the bank informed the payee of dishonour. On 20 February 2026 the payee issued a notice.",
            "The bank notified the payee of the dishonour on 1 January 2026. Demand notice was sent on 20 February 2026.",
        ]:
            with self.subTest(text=text):
                self.assertTrue(issues(evaluate(NI, text), "notice_late"))

    def test_boundary_and_memo(self):
        text = "The bank informed the complainant of dishonour on 01/01/2026. The payee sent the notice on 31/01/2026."
        self.assertFalse(issues(evaluate(NI, text), "notice_late"))
        self.assertTrue(
            issues(evaluate(NI, text.replace("31/01", "01/02")), "notice_late")
        )
        self.assertFalse(
            issues(
                evaluate(NI, "Memo dated 01/01/2026. Notice sent 20/02/2026."),
                "notice_late",
            )
        )


class Currency(unittest.TestCase):
    def test_written_difference(self):
        r = evaluate(
            NI,
            "Cheque no. 123456 for Rs. 5000\nThe same cheque was for rupees six thousand.",
        )
        self.assertEqual(
            issues(r, "amount_variation")[0]["span"]["text"], "rupees six thousand"
        )
        self.assertTrue(
            issues(
                evaluate(
                    NI, "Cheque amount: ₹5,000\nCheque amount: six thousand rupees"
                ),
                "conflict",
            )
        )

    def test_same_value(self):
        for words, value in [
            ("five thousand", 5000),
            ("one lakh twenty-five thousand", 125000),
            ("two crore three lakh four thousand five hundred and six", 20304506),
        ]:
            text = f"₹{value} (Rupees {words} only)"
            self.assertEqual(
                [v for k, v, _ in fields(text) if k == "amount"], [value, value]
            )
            self.assertFalse(issues(evaluate(NI, text), "amount_variation"))

    def test_written_fact(self):
        r = evaluate(
            NI, "Cheque amount: rupees six thousand", "Cheque amount: INR 5000"
        )
        self.assertTrue(issues(r, "fact_conflict"))

    def test_ignore_non_currency_numbers(self):
        self.assertEqual(
            list(fields("The term was fifteen days. There were two witnesses.")), []
        )


class Score(unittest.TestCase):
    def test_unknown_is_not_failure(self):
        r = evaluate(BAIL, BASE)
        s = r["scoring"]
        self.assertEqual(s["deducted"], 0)
        self.assertEqual(s["coverage_percent"], 50)
        self.assertEqual(s["automated_score"], 100)
        self.assertEqual(r["overall_score"], s["weighted_coverage_percent"])
        self.assertTrue(r["review_required"])

    def test_score_reconciliation(self):
        for p in sorted((ROOT / "tests/drafts").glob("*_[12].txt")):
            r = evaluate(p.stem[:-2], p.read_text())
            s = r["scoring"]
            self.assertEqual(
                s["total_rules"],
                len(s["unresolved_rule_ids"])
                + s["scored_rules"]
                + len(s["excluded_rule_ids"]),
            )
            self.assertEqual(
                s["earned"] + s["deducted"] + s["unassessed_weight"],
                s["overall_possible"],
            )
            self.assertLessEqual(r["overall_score"], s["automated_score"])
            self.assertEqual(
                r["overall_score"], round(100 * s["earned"] / s["overall_possible"], 2)
            )

    def test_cli_schema(self):
        result = subprocess.check_output(
            [
                sys.executable,
                str(ROOT / "check"),
                "--type",
                LN,
                "--draft",
                str(ROOT / "tests/drafts/legal_notice_1.txt"),
                "--facts",
                str(ROOT / "tests/drafts/notice_facts.txt"),
            ]
        )
        r = json.loads(result)
        self.assertIn("coverage_percent", r["scoring"])
        self.assertIn("unresolved_rule_ids", r["scoring"])
        self.assertTrue(issues(r, "fact_conflict"))


class EdgeCases(unittest.TestCase):
    def test_no_dispute_is_affirmative(self):
        r = evaluate(NI, "There is no dispute as to the legally enforceable debt.")
        self.assertEqual(status(r, "S138-003"), "present")
        self.assertFalse(issues(r, "denied_debt"))

    def test_defence_alone_cannot_establish_debt(self):
        r = evaluate(NI, "The accused denies the legally enforceable debt.")
        self.assertEqual(status(r, "S138-003"), "missing")

    def test_parenthetical_currency(self):
        r = evaluate(NI, "Cheque amount: ₹5,000 (Rupees six thousand only)")
        self.assertTrue(issues(r, "conflict"))
        self.assertTrue(
            issues(evaluate(NI, "₹5,000 (six thousand only)"), "amount_variation")
        )
        self.assertFalse(
            issues(evaluate(NI, "₹5,000 (five thousand only)"), "amount_variation")
        )

    def test_surname_typo(self):
        r = evaluate(BAIL, BASE + "Neel Exampel seeks release.")
        self.assertTrue(issues(r, "name_variation"))

    def test_unknown_rule_does_not_give_free_credit(self):
        r = evaluate(BAIL, BASE)
        self.assertEqual(
            r["scoring"]["unassessed_weight"],
            sum(
                r["scoring"]["weights"][row["severity"]]
                for row in r["rules"]
                if not row["scored"]
            ),
        )
        self.assertEqual(r["scoring"]["overall_possible"], 57)

    def test_duplicate_problem_costs_once(self):
        one = BASE.replace("Signature: Counsel", "Signature: ______")
        twice = one + "\nSignature: [SIGNATURE]"
        self.assertEqual(
            evaluate(BAIL, one)["overall_score"], evaluate(BAIL, twice)["overall_score"]
        )

    def test_exclusion_is_not_an_unknown(self):
        r = evaluate(LN, "Notice under Section 138 NI Act")
        self.assertIn("LN-PAY-001", r["scoring"]["excluded_rule_ids"])
        self.assertNotIn("LN-PAY-001", r["scoring"]["unresolved_rule_ids"])

    def test_missing_conditional_does_not_earn_credit(self):
        report = evaluate(BAIL, BASE + "\nAn affidavit is required.")
        rule = next(row for row in report["rules"] if row["rubric_id"] == "BAIL-024")
        self.assertEqual(rule["status"], "missing")
        self.assertEqual(rule["deduction"], rule["possible"])
        self.assertLessEqual(
            report["overall_score"], evaluate(BAIL, BASE)["overall_score"]
        )
