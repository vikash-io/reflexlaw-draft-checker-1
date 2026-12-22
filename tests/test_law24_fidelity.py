"""Self-contained examples for narrative fidelity and scoped calculations."""
import unittest

from checker.engine import evaluate
from checker.support import Facts


SOURCES = {
    "invoice": ("Invoice no. A-14 for INR 1,20,000 was due. The buyer paid INR 25,000 on 20/07/2026 "
                "and INR 15,000 on 10/08/2026. Two receipts were made out. Recover the outstanding principal balance."),
    "design": ("Agreed price for four files was INR 48,000. The buyer paid the agreed INR 24,000 "
               "advance on 04/08/2026. The balance becomes due on approval of all four files."),
    "salary": ("Monthly take-home pay is INR 42,000. For August she received INR 12,000 on "
               "05/09/2026. For September she received nothing. Recover the salary shortfall due."),
    "mixer": ("From: Rita Roy\nTo: Manager\nThe retailer collected mixer model MV-2 under service "
              "ticket SP-11 and still holds it. Rita prefers a replacement."),
    "notice": "Cheque dishonoured. Notice received on 04/02/2026. Proposed filing on 04/03/2026.",
    "email": ("No payment has been made. The cheque return memo is dated 26/02/2026. Her first information from her bank was an email received "
              "on 02/03/2026. Rina posted a written demand for the entire cheque amount by speed "
              "post on 01/04/2026. Delivery to Dev is confirmed on 06/04/2026."),
    "company": "Cheque dishonoured. The company and director both received the notice on 18/05/2026.",
    "dispatch": "Written demand sent on 21/07/2026. Tracking has no delivery event.",
    "unfiled": "Cheque dishonoured. Notice received on 08/09/2026. No complaint has been filed.",
    "custody": "The applicant has been in judicial custody since 07/06/2026.",
    "refusal": "The Magistrate rejected the bail application while bank records were awaited.",
    "driver": "Police allege he drove away knowing the plan. He says he was a hired driver unaware of the plan.",
    "bond": ("She has been unable to arrange a surety despite trying. She has no savings. "
             "She is willing to execute a personal bond and seeks release without sureties."),
    "history": ("He denies taking them and says three employees shared access. His family recalls "
                "a Magistrate bail application but cannot confirm its outcome."),
}


def findings(code, draft, source=None):
    if source is None:
        source = SOURCES[code]
    if code in {"notice", "email", "company", "dispatch", "unfiled", "NI"}:
        kind = "sec138_complaint"
    elif code in {"custody", "refusal", "driver", "bond", "history"}:
        kind = "regular_bail"
    else:
        kind = "legal_notice"
    report = evaluate(kind, draft, source)
    return [f for f in report["findings"] if f["category"] == "fidelity"]


class PaymentEvidence(unittest.TestCase):
    def test_payment_list_and_principal_in_words(self):
        self.assertFalse(findings("invoice",
            "I have credited both payments, INR 25,000 on 20/07/2026 and INR 15,000 on 10/08/2026. "
            "The payments total forty thousand rupees. "
            "The outstanding principal is eighty thousand rupees."))

    def test_passive_ledger(self):
        for phrase in [
            "A payment of INR 25,000 was made on 20/07/2026.",
            "Two payments totalling INR 40,000 were received.",
            "Payments of INR 25,000 and INR 15,000 were credited.",
            "The balance due is INR 80,000.",
        ]:
            with self.subTest(phrase=phrase):
                self.assertFalse(findings("invoice", phrase))

    def test_advance_and_balance_have_separate_roles(self):
        self.assertFalse(findings("design", "The agreed advance of INR 24,000 was paid on 04/08/2026. "
                                  "The balance of INR 24,000 falls due only on approval of all four files."))

    def test_monthly_shortfall(self):
        self.assertFalse(findings("salary", "For August I received only INR 12,000 on 05/09/2026, "
                                  "leaving thirty thousand rupees due. "
                                  "For September the full INR 42,000 remains due. "
                                  "Salary arrears total INR 72,000."))

    def test_same_value_two_separate_dates(self):
        facts = "Principal: INR 9,000. Paid INR 2,000 on 02/01/2026 and INR 2,000 on 05/01/2026."
        self.assertFalse(findings("LN", "Balance: INR 5,000", facts))

    def test_payment_must_belong_to_its_own_date(self):
        draft = "Paid INR 15,000 on 20/07/2026."
        hit, = [x for x in findings("invoice", draft) if x["kind"] == "fact_conflict"]
        self.assertEqual(hit["span"]["text"], "INR 15,000")
        self.assertEqual(hit["rubric_id"], "LN-PAY-002")

    def test_cannot_recast_principal_as_balance(self):
        self.assertTrue(findings("invoice", "Outstanding balance: INR 1,20,000"))

    def test_no_inference_from_ambiguous_or_duplicate_payment(self):
        for facts in (
            "Principal: INR 900. Paid INR 200. Paid INR 200.",
            "Invoice no. D-41 for INR 900. Invoice no. D-42 for INR 900. Paid INR 400.",
        ):
            with self.subTest(facts=facts):
                self.assertTrue(findings("LN", "Balance: INR 500", facts))

    def test_shortfalls_are_bound_to_pay_month(self):
        self.assertTrue(findings("salary", "For September the full INR 30,000 remains due."))

    def test_payment_polarity(self):
        self.assertTrue(findings("email", "Payment was received."))
        self.assertTrue(findings("invoice", "No payment was received."))


class DerivedDates(unittest.TestCase):
    def test_service_arithmetic(self):
        for cid, expiry, accrual, deadline in [
            ("notice", "19/02/2026", "20/02/2026", "20/03/2026"),
            ("email", "21/04/2026", "22/04/2026", "22/05/2026"),
            ("company", "02/06/2026", "03/06/2026", "03/07/2026"),
            ("unfiled", "23/09/2026", "24/09/2026", "24/10/2026"),
        ]:
            with self.subTest(cid=cid):
                self.assertFalse(findings(cid, f"The fifteen-day payment period ended on {expiry}. "
                                          f"The cause of action arose on {accrual}. "
                                          f"The last date for filing was {deadline}."))

    def test_calendar_month_end(self):
        source = "Notice received on 15/01/2024."
        self.assertFalse(findings("NI", "Filing deadline: 29/02/2024", source))

    def test_no_guess_from_dispatch_or_multiple_service_dates(self):
        self.assertTrue(findings("dispatch", "The cause of action arose on 06/08/2026."))
        source = "Notice received on 15/01/2024. Notice received on 16/01/2024."
        self.assertTrue(findings("NI", "Filing deadline: 29/02/2024", source))

    def test_receipt_cannot_be_reused_as_expiry_or_cause_as_filing(self):
        for phrase in ["Payment period expired on 04/02/2026.", "Filed on 20/02/2026.",
                       "The cause of action arose on 19/02/2026."]:
            with self.subTest(phrase=phrase):
                self.assertTrue(findings("notice", phrase))

    def test_other_role_for_derived_date(self):
        self.assertTrue(findings("notice", "Date: 20/02/2026"))
        self.assertTrue(findings("notice", "Cheque dated 20/02/2026"))

    def test_adjoining_service_and_bank_intimation(self):
        self.assertFalse(findings("email",
            "Her first bank information was the email received on 02/03/2026. "
            "Rina sent written demand for the entire cheque amount by speed post on 01/04/2026, "
            "the thirtieth day after first bank information. Preserve the email and dispatch proof. "
            "Dev received it on 06/04/2026 and had fifteen days from receipt to pay."))


class DraftLanguage(unittest.TestCase):
    def test_bail_paraphrases(self):
        for cid, phrase in [
            ("custody", "The applicant was remanded to judicial custody on 07/06/2026."),
            ("refusal", "The application was rejected while the bank records were awaited."),
            ("driver", "I was a hired driver and deny knowing the plan."),
            ("bond", "I ask the Court to presume indigence and accept my personal bond."),
            ("history", "I deny taking them. Three employees shared access."),
        ]:
            with self.subTest(case=cid):
                self.assertFalse(findings(cid, phrase))

    def test_notice_subject_and_salutation(self):
        self.assertFalse(findings("mixer", "Subject: Replacement of mixer MV-2 held under service ticket SP-11\n"
                                  "Dear Manager,\nYours faithfully,\nRita Roy (sender, unsigned)"))

    def test_unknown_values_in_a_form_still_need_evidence(self):
        for sentence in ["Subject: Replacement of mixer MV-3", "Dear Arun Kumar,",
                         "Page 2 of 3. The applicant owns a factory.",
                         "Please confirm the undisclosed factories in Surat.",
                         "I undertake to surrender my second passport."]:
            with self.subTest(text=sentence):
                self.assertTrue(findings("mixer", sentence))

    def test_footer_ignores_only_numbering(self):
        for page in ["Page  of ", "Page 2 of 3"]:
            self.assertFalse(findings("driver", page))

    def test_open_questions_are_not_positive_evidence(self):
        for code, claim in [
            ("history", "This is my first bail application."),
            ("bond", "I offer to provide a surety."),
            ("unfiled", "The complaint has been filed."),
            ("invoice", "The principal was paid in full."),
            ("dispatch", "Service of notice: 21/07/2026"),
        ]:
            with self.subTest(claim=claim):
                self.assertTrue(findings(code, claim))

    def test_guard_against_direction_and_polarity_changes(self):
        for source, sentence in [
            ("Nila paid Teja.", "Teja paid Nila."),
            ("The applicant did not leave Delhi.", "The applicant left Delhi."),
            ("The applicant has no convictions.", "The applicant has convictions."),
            ("The applicant denies taking the cartons.", "The applicant took the cartons."),
        ]:
            with self.subTest(text=sentence):
                self.assertTrue(Facts(source, sentence).gaps(sentence))
