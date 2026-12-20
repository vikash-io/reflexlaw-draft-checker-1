"""Six pre-push regressions, including the opposite outcomes and their evidence."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]
from checker.engine import evaluate
from checker.evidence import fields
from test_law24_context import APPLICATION, COMPLAINT, DEMAND, DISPATCH, NOTICE, matches
from test_law24_sentences import UPSTREAM, rule, write_draft

NI = "sec138_complaint"
LN = "legal_notice"
BAIL = "regular_bail"
PRESENTED = "Presented on 10/01/2026"
UNPAID = "The accused failed to pay within 15 days."
PERSONAL = DISPATCH + "\nNotice received: 18/02/2026"
NOTICE_CONTENT = "\nThe notice demanded payment of the cheque amount within 15 days of receipt."
HAND = "The payee delivered the written demand notice to the drawer by hand on 11/02/2026."
REQUEST = "We demand that you pay INR 40,000 within 15 days."
CITE = "Under Section 138(b) NI Act the payee has 30 days from receipt of bank information to issue notice."
PRAYER = "Grant regular bail."
DIAGNOSIS = "a confirmed diagnosis of diabetes"


def pairs():
    for doc, base, old, control, altered, rid, finding, span in [
        (LN, NOTICE, DEMAND, REQUEST, REQUEST.replace("40,000", "70,000"),
         "LN-PAY-002", "conflict", "INR 70,000"),
        (NI, COMPLAINT, PRESENTED, "The cheque was presented on 10/01/2026.",
         "The cheque was never presented for payment.",
         "S138-004", "negated_requirement", "was never presented"),
        (NI, COMPLAINT, UNPAID, UNPAID,
         "The accused failed to pay initially but paid the full cheque amount within 15 days.",
         "S138-006", "negated_requirement", "paid the full cheque amount within 15 days"),
        (NI, COMPLAINT, DISPATCH, DISPATCH + NOTICE_CONTENT + "\n" + CITE,
         DISPATCH + NOTICE_CONTENT + "\n" + CITE.replace("receipt of bank information", "the cheque date"),
         "S138-005", "incorrect_statutory_trigger", "cheque date"),
        (BAIL, APPLICATION, PRAYER, PRAYER, f"Grant regular bail in light of {DIAGNOSIS}.",
         "BAIL-004", "unsupported_claim", DIAGNOSIS),
        (NI, COMPLAINT, PERSONAL, HAND + NOTICE_CONTENT, HAND.replace("11/02", "12/02") + NOTICE_CONTENT,
         "S138-005", "notice_late", "12/02/2026"),
    ]:
        assert old in base
        yield doc, base.replace(old, control), base.replace(old, altered), rid, finding, span


class FullDraftTests(unittest.TestCase):
    def test_six_pairs_across_formats_and_upstream_names(self):
        with tempfile.TemporaryDirectory() as temp:
            for doc, good, bad, rid, kind, span in pairs():
                scores = {}
                for ext in ("txt", "docx", "pdf"):
                    for draft in (good, bad):
                        with self.subTest(rule=rid, finding=kind, ext=ext, bad=draft == bad):
                            path = Path(temp) / ("draft." + ext)
                            write_draft(path, draft)
                            cmd = [sys.executable, str(ROOT / "check"), "--type", UPSTREAM[doc],
                                   "--draft", str(path)]
                            if doc == BAIL:
                                facts = Path(temp) / ("facts." + ext)
                                write_draft(facts, APPLICATION)
                                cmd.extend(["--facts", str(facts)])
                            report = json.loads(subprocess.check_output(cmd, timeout=30))
                            self.assertEqual(report["document_type"], doc)
                            score = report["overall_score"]
                            self.assertEqual(scores.setdefault(draft, score), score)
                            row = rule(report, rid)
                            hits = [f for f in report["findings"] if f["rubric_id"] == rid]
                            if draft == good:
                                self.assertEqual(row["status"], "present")
                                self.assertFalse(hits)
                                continue
                            self.assertLess(score, scores[good])
                            hit, = hits
                            self.assertEqual(hit["kind"], kind)
                            self.assertFalse(hit["review_only"])
                            self.assertEqual(hit["severity"], row["severity"])
                            self.assertEqual(row["deduction"], report["scoring"]["weights"][row["severity"]])
                            self.assertEqual(hit["span"]["text"], span)
                            self.assertEqual(draft[hit["span"]["start"]:hit["span"]["end"]], span)
                            self.assertTrue(hit["span"]["location"])
                            if kind == "negated_requirement":
                                self.assertEqual(row["status"], "missing")
                                self.assertFalse(row["evidence"])
                            if kind == "incorrect_statutory_trigger":
                                self.assertEqual(report["citations"][-1]["status"], kind)
                                self.assertIn("138(b)", hit["related_span"]["text"])


class AssertionTests(unittest.TestCase):
    def test_prose_demand(self):
        for wording in (
            "I hereby demand that you immediately remit Rs. 70,000.",
            "We require that the debtor transfer the sum of INR 70,000.",
            "We insist that you repay INR 70,000 within fifteen days.",
            "I request that you kindly deposit INR 70,000 by NEFT.",
            "We direct you to pay INR 70,000.",
        ):
            with self.subTest(wording=wording):
                conflict, = matches(evaluate(LN, NOTICE.replace(DEMAND, wording)), "conflict")
                self.assertEqual(conflict["related_span"]["text"], "INR 40,000")

    def test_no_ledger_conflict_for_qualified_demands(self):
        for wording in (
            "We demand that you pay INR 10,000 as an instalment.",
            "We do not demand that you pay INR 70,000.",
            "We demand that you pay INR 44,000 including interest.",
            "We request that you remit INR 5,000 towards costs.",
            "The respondent claims that we demand that you pay INR 60,000.",
        ):
            with self.subTest(wording=wording):
                self.assertFalse(matches(evaluate(LN, NOTICE.replace(DEMAND, wording)), "conflict"))

    def test_denied_presentation(self):
        for sentence in (
            "The payee did not present the cheque to the bank.",
            "The cheque has never been deposited.",
            "The cheque wasn't presented for encashment.",
            "No cheque was ever presented.",
            "The complaint was filed without presenting the cheque.",
            "There was no presentation of the cheque.",
            "The cheque remained unpresented.",
        ):
            with self.subTest(sentence=sentence):
                report = evaluate(NI, COMPLAINT.replace(PRESENTED, sentence))
                for rid in ("S138-004", "S138-012"):
                    self.assertEqual(rule(report, rid)["status"], "missing")
                    hit, = [f for f in matches(report, "negated_requirement") if f["rubric_id"] == rid]
                    self.assertIn(hit["span"]["text"], sentence)

    def test_presentation_objections_and_other_objects(self):
        for sentence in (
            "The accused argues that the cheque was never presented.",
            "The complainant never presented the complaint to that court.",
            "The cheque was not presented again.",
            "The cheque was not presented by the accused but by the complainant.",
            "The cheque was not deposited in the account but presented at the counter.",
            "It is denied that the cheque was never presented.",
            "The cheque was presented but the bank did not deposit cash.",
        ):
            with self.subTest(sentence=sentence):
                self.assertFalse(matches(evaluate(NI, COMPLAINT + sentence), "negated_requirement"))

    def test_completed_payment_wins_over_an_earlier_default(self):
        for sentence in (
            "The drawer paid in full within fifteen days.",
            "Full payment was received within 15 days.",
            "Within the statutory 15-day period the drawer remitted the entire amount.",
            "The cheque amount was paid in full within 15 days.",
            "The accused made full payment within 15 days.",
        ):
            with self.subTest(sentence=sentence):
                report = evaluate(NI, COMPLAINT.replace(UNPAID, UNPAID + " " + sentence))
                self.assertEqual(rule(report, "S138-006")["status"], "missing")
                self.assertTrue(matches(report, "negated_requirement"))

    def test_protected_nonpayment_statements(self):
        for sentence in (
            "The drawer has not paid the full cheque amount within 15 days.",
            "The accused paid only a part of the amount within 15 days.",
            "The accused paid the entire amount after 15 days.",
            "The accused claims that he paid in full within 15 days.",
            "No payment was received within 15 days.",
            "The amount must be paid in full within 15 days.",
            "The drawer paid the full legal fees within 15 days.",
        ):
            with self.subTest(sentence=sentence):
                report = evaluate(NI, COMPLAINT + sentence)
                self.assertEqual(rule(report, "S138-006")["status"], "present")
                self.assertFalse(matches(report, "negated_requirement"))

    def test_unrelated_day_count(self):
        report = evaluate(NI, "The cheque was returned unpaid. The drawer failed to pay. "
                              "Counsel obtained a copy within 15 days.")
        self.assertEqual(rule(report, "S138-006")["status"], "missing")

    def test_wrong_starting_events(self):
        for sentence, rid in (
            ("Section 138(b) NI Act requires notice within 30 days of the cheque date.", "S138-005"),
            ("Section 138(b) NI Act requires notice within thirty days after the cheque was drawn.", "S138-005"),
            ("Section 138 NI Act requires notice within 30 days from the date of presentation of the cheque.", "S138-005"),
            ("Section 138(c) NI Act allows 15 days from dispatch of the demand notice to pay.", "S138-006"),
            ("Section 138(b) NI Act requires notice within 30 days from the date of the bank memo.", "S138-005"),
            ("Under Section 138(b) NI Act, notice is due 30 days from the date of the cheque.", "S138-005"),
        ):
            with self.subTest(sentence=sentence):
                hit, = matches(evaluate(NI, sentence), "incorrect_statutory_trigger")
                self.assertEqual(hit["rubric_id"], rid)

    def test_correct_and_unrelated_triggers(self):
        for sentence in (
            CITE,
            "Section 138(b) NI Act requires notice within 30 days of receiving information from the bank.",
            "Under Section 138(c) NI Act, the drawer has 15 days from receipt of notice to pay.",
            "Section 138 NI Act requires presentation within three months from the cheque date.",
            "Section 138 NI Act. The notice was sent 30 days after the cheque date.",
            "Section 138(b) NI Act requires notice within 30 days from bank information, not from the cheque date.",
        ):
            with self.subTest(sentence=sentence):
                self.assertFalse(matches(evaluate(NI, sentence), "incorrect_statutory_trigger"))

    def test_ground_in_prayer(self):
        for connector in ("in the light of", "on the basis of", "considering",
                          "in view of", "having regard to", "based on", "by reason of"):
            with self.subTest(connector=connector):
                reason = "the recent death of both parents"
                draft = APPLICATION.replace(PRAYER, f"Grant regular bail {connector} {reason}.")
                hit, = matches(evaluate(BAIL, draft, APPLICATION), "unsupported_claim")
                self.assertEqual(hit["span"]["text"], reason)
                self.assertFalse(matches(evaluate(BAIL, draft, APPLICATION + "\n" + reason), "unsupported_claim"))
                self.assertFalse(matches(evaluate(BAIL, draft), "unsupported_claim"))

    def test_personal_service_uses_both_dates(self):
        for sentence in (
            HAND,
            "The written demand notice was personally served on the accused on 11/02/2026.",
            "On 11/02/2026, the complainant hand-delivered the statutory demand notice.",
            "The demand notice was delivered in person to the accused on 11/02/2026.",
        ):
            with self.subTest(sentence=sentence):
                self.assertEqual([k for k, _, _ in fields(sentence)], ["notice", "service"])
                draft = COMPLAINT.replace(PERSONAL, sentence)
                self.assertFalse(matches(evaluate(NI, draft), "notice_late"))
                self.assertTrue(matches(evaluate(NI, draft.replace("11/02", "12/02")), "notice_late"))
                self.assertTrue(matches(evaluate(NI, draft.replace("10/03", "15/02")), "premature"))

    def test_postal_failure_does_not_deny_dispatch(self):
        result = evaluate(NI, COMPLAINT.replace(
            "Notice received: 18/02/2026", "The demand notice was never delivered by post."
        ))
        self.assertEqual(rule(result, "S138-005")["status"], "present")
        self.assertFalse(matches(result, "negated_requirement"))

    def test_denied_service_has_no_timing_effect(self):
        for sentence in (
            "The demand notice was never personally served on 12/02/2026.",
            "On 12/02/2026 the notice was not delivered by hand.",
            "The drawer never received the notice on 12/02/2026.",
        ):
            self.assertEqual([k for k, _, _ in fields(sentence)], ["date"])

    def test_receipt_alone_is_not_dispatch(self):
        for sentence in (
            "The drawer received the demand notice on 12/02/2026.",
            "The notice was delivered by registered post on 12/02/2026.",
            "The notice was not delivered by hand on 12/02/2026.",
            "The accused alleges that the notice was personally served on 12/02/2026.",
        ):
            with self.subTest(sentence=sentence):
                self.assertNotIn("notice", [k for k, _, _ in fields(sentence)])
