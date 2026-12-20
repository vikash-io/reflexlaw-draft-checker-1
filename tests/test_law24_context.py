"""Full-draft and local context regressions for the six v0.4.3 audit failures."""

from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from checker.engine import evaluate

DRAFTS = ROOT / "tests/drafts"
NI = "sec138_complaint"
LN = "legal_notice"
BAIL = "regular_bail"
COMPLAINT = (
    (DRAFTS / "sec138_complaint_1.txt").read_text()
    .replace("15/02", "11/02").replace("25/02", "10/03").replace("731289", "731280")
)
NOTICE = (DRAFTS / "legal_notice_1.txt").read_text().replace("45,000", "40,000")
APPLICATION = (
    (DRAFTS / "regular_bail_1.txt").read_text()
    .replace("06/04/2026", "10/04/2026 at Example Jail").replace("121/2026", "112/2026")
    .replace("a non-bailable offence against the applicant",
             "that the applicant committed robbery under Section 309(4) BNS, a non-bailable offence")
)
DISPATCH = "Demand notice sent: 11/02/2026"
VENUE = "Jurisdiction lies here through the payee bank branch."
DEMAND = "Demand: Pay by bank transfer within 15 days."


def matches(report, kind):
    return [f for f in report["findings"] if f["kind"] == kind]


class FullDraftPairs(unittest.TestCase):
    def pair(self, doc, good, bad, rid, kind, span, facts=None):
        before = evaluate(doc, good, facts)
        after = evaluate(doc, bad, facts)
        self.assertFalse(matches(before, kind))
        self.assertLess(after["overall_score"], before["overall_score"])
        issue, = matches(after, kind)
        self.assertEqual(issue["rubric_id"], rid)
        self.assertEqual(issue["span"]["text"], span)
        self.assertEqual(bad[issue["span"]["start"]:issue["span"]["end"]], span)
        self.assertFalse(issue["review_only"])
        row = next(r for r in after["rules"] if r["rubric_id"] == rid)
        self.assertEqual(issue["severity"], row["severity"])
        self.assertEqual(row["deduction"], after["scoring"]["weights"][row["severity"]])
        if kind == "negated_requirement":
            self.assertEqual(row["status"], "missing")
            self.assertEqual(row["evidence"], [])
            self.assertFalse(any(f["rubric_id"] == rid for f in matches(after, "missing")))

    def test_denied_dispatch(self):
        for text in ("No demand notice was sent", "The demand notice was never posted",
                     "The payee did not issue a statutory notice"):
            with self.subTest(text=text):
                self.pair(NI, COMPLAINT, COMPLAINT.replace(DISPATCH, text + "."),
                          "S138-005", "negated_requirement", text.removeprefix("The payee ").removeprefix("The "))

    def test_denied_jurisdiction(self):
        self.pair(NI, COMPLAINT, COMPLAINT.replace(
            VENUE, "This court has no jurisdiction over the payee bank branch."),
            "S138-008", "negated_requirement", "has no jurisdiction")

    def test_dispatch_deadline_inclusive(self):
        for method in ("registered mail", "registered post", "certified mail", "courier", "speed post"):
            with self.subTest(method=method):
                draft = COMPLAINT.replace(DISPATCH, f"The payee sent the demand notice by {method} on 11/02/2026.")
                self.pair(NI, draft, draft.replace("11/02", "12/02"),
                          "S138-005", "notice_late", "12/02/2026")

    def test_statutory_units(self):
        draft = COMPLAINT.replace("Signature: Counsel",
            "Section 138 NI Act gives the payee 30 days to issue a demand notice.\nSignature: Counsel")
        for duration in ("two months", "2 months", "four weeks", "one calendar month"):
            with self.subTest(duration=duration):
                self.pair(NI, draft, draft.replace("30 days", duration),
                          "S138-005", "incorrect_statutory_period", duration)

    def test_balance_in_demand(self):
        for label in ("Pay the outstanding balance of", "Pay", "Remit the amount outstanding of",
                      "Pay the remaining balance of"):
            with self.subTest(label=label):
                draft = NOTICE.replace(DEMAND, f"Demand: {label} INR 40,000 by bank transfer within 15 days.")
                self.pair(LN, draft, draft.replace("40,000 by", "70,000 by"),
                          "LN-PAY-002", "conflict", "INR 70,000")

    def test_reason_in_prayer(self):
        for join in ("because", "as", "since", "on the ground that"):
            with self.subTest(join=join):
                reason = "his mother is hospitalised"
                draft = APPLICATION.replace("Grant regular bail.", f"Grant regular bail {join} {reason}.")
                self.pair(BAIL, APPLICATION, draft, "BAIL-004", "unsupported_claim", reason, APPLICATION)
                supported = evaluate(BAIL, draft, APPLICATION + "\nHis mother is hospitalised.")
                self.assertFalse(matches(supported, "unsupported_claim"))


class ContextControls(unittest.TestCase):
    def test_objections_are_not_admissions(self):
        for sentence in ("The accused argues that this court has no jurisdiction.",
                         "The drawer claims that no notice was sent.",
                         "No reply to the demand notice was received.",
                         "No objection to jurisdiction was raised."):
            self.assertFalse(matches(evaluate(NI, COMPLAINT + sentence), "negated_requirement"))

    def test_demand_and_venue_omissions(self):
        for doc, text in ((LN, "No demand is made for payment."),
                          (NI, "Jurisdiction is not stated. The payee has a bank account."),
                          (NI, "This court lacks territorial jurisdiction.")):
            self.assertTrue(matches(evaluate(doc, text), "negated_requirement"))

    def test_notice_date_distinct_from_dispatch(self):
        draft = COMPLAINT.replace(DISPATCH, "Demand notice dated 01/02/2026 was dispatched on 12/02/2026.")
        result = evaluate(NI, draft)
        self.assertEqual(matches(result, "notice_late")[0]["span"]["text"], "12/02/2026")
        self.assertFalse(matches(result, "conflict"))

    def test_notice_payment_and_filing_are_separate(self):
        for text in ("The statutory notice was sent within two weeks.", "The cheque was presented within three months.",
                     "The payee has one month to file the complaint.", "The drawer has 15 days to pay."):
            r = evaluate(NI, "Section 138 NI Act " + text)
            self.assertFalse(matches(r, "incorrect_statutory_period"))
        for text, rid in (("sets a two-month deadline for sending the demand notice.", "S138-005"),
                          ("allows the drawer one month to pay.", "S138-006")):
            r = evaluate(NI, "Section 138 NI Act " + text)
            self.assertEqual(matches(r, "incorrect_statutory_period")[0]["rubric_id"], rid)

    def test_partial_or_additional_payment(self):
        for demand in ("Pay INR 5,000 as an instalment.", "Pay INR 41,000 including interest.",
                       "Pay INR 1,000 towards costs.", "Pay INR 30,000 in full settlement."):
            r = evaluate(LN, NOTICE.replace(DEMAND, "Demand: " + demand))
            self.assertFalse(matches(r, "conflict"))
            self.assertFalse(matches(r, "arithmetic"))

    def test_neutral_remedy(self):
        for remedy in ("Grant regular bail.", "Grant bail as an interim measure."):
            draft = APPLICATION.replace("Grant regular bail.", remedy)
            self.assertFalse(matches(evaluate(BAIL, draft, APPLICATION), "unsupported_claim"))
