"""Paraphrase tolerance for facts comparison, with its guards."""

import unittest

from checker.engine import evaluate
from checker.support import Facts

NI = "sec138_complaint"
FACTS = (
    "Rina Example lent Bela Sample INR 30,000 on 01/12/2025.\n"
    "Cheque no. 731280 dated 02/01/2026 for INR 30,000 on Example Bank, Anna Nagar branch.\n"
    "Presented 10/01/2026; returned 11/01/2026 for insufficient funds.\n"
    "The accused has two children. The accused has no other cheque cases.\n"
)
HEAD = "Complainant: Rina Example\nAccused: Bela Sample\n"


def claims(sentence, facts=FACTS):
    report = evaluate(NI, HEAD + sentence, facts)
    return [f for f in report["findings"] if f["kind"] == "unsupported_claim"]


class Paraphrase(unittest.TestCase):
    def test_reworded_sentences_are_supported(self):
        for sentence in (
            (
                "2. Cheque no. 731280 dated 02/01/2026 for INR 30,000 drawn by the accused "
                "on Example Bank, Anna Nagar branch."
            ),
            "Return memo dated 11/01/2026: funds insufficient.",
            "The said cheque was duly presented on 10/01/2026.",
        ):
            with self.subTest(sentence=sentence):
                self.assertEqual(claims(sentence), [])

    def test_legal_framing_needs_no_support(self):
        self.assertEqual(
            claims("The cheque was issued in discharge of a legally enforceable debt."), []
        )


class Guards(unittest.TestCase):
    def test_invented_detail_names_the_words(self):
        hit, = claims("Mr. Arun Kumar witnessed the loan at a wedding in Madurai.")
        for word in ("Arun", "Kumar", "wedding", "Madurai"):
            self.assertIn(word, hit["message"])
        self.assertEqual(hit["severity"], "critical")

    def test_changed_count_in_words_or_digits(self):
        self.assertTrue(claims("The accused has 3 children."))
        self.assertTrue(claims("The accused has three children."))
        self.assertEqual(claims("The accused has 2 children."), [])

    def test_dropped_negation(self):
        self.assertTrue(claims("The accused has other cheque cases."))

    def test_reversed_parties(self):
        self.assertTrue(claims("Bela Sample lent Rina Example the money."))
        self.assertTrue(
            Facts("Dev paid Rina.", "Rina paid Dev.").gaps("Rina paid Dev.")
        )

    def test_list_numbers_are_not_counts(self):
        self.assertNotIn("2", Facts(FACTS, HEAD).gaps("2. The accused has two children."))


class Labels(unittest.TestCase):
    def test_unmatched_document_date_is_unsupported_not_conflict(self):
        report = evaluate(NI, HEAD + "Date: 20/02/2026", FACTS)
        kinds = {f["kind"] for f in report["findings"] if f["span"]["text"] == "20/02/2026"}
        self.assertIn("unsupported_fact", kinds)
        self.assertNotIn("fact_conflict", kinds)


if __name__ == "__main__":
    unittest.main()
