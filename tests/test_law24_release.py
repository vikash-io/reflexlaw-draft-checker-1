"""Release checks using the unchanged acceptance fixtures and supported wording."""
from pathlib import Path
import unittest

from checker.citations import ACTS, section_index
from checker.engine import evaluate
from checker.evidence import amounts
from checker import scope


DRAFTS = Path(__file__).parent / "drafts"


def sample(name):
    return (DRAFTS / (name + ".txt")).read_text(encoding="utf-8")


class Release(unittest.TestCase):
    def test_rule_partition_and_weight(self):
        for path in sorted(DRAFTS.glob("*_[12].txt")):
            report = evaluate(path.stem[:-2], sample(path.stem))
            rows = report["rules"]
            ids = set()
            for state in ("present", "missing"):
                group = report["completeness"][state]
                self.assertEqual(group, [r["rubric_id"] for r in rows if r["presence"] == state])
                self.assertTrue(ids.isdisjoint(group))
                ids.update(group)
            self.assertEqual(len(ids), len(rows))
            score = report["scoring"]
            self.assertEqual(sum(r["deduction"] for r in rows), score["deducted"])
            self.assertEqual(report["overall_score"],
                             round(100 * score["earned"] / score["overall_possible"], 2))

    def test_related_dates(self):
        text = sample("sec138_complaint_1")
        issues = {f["kind"]: f for f in evaluate("sec138_complaint", text)["findings"]}
        for key, days, boundary in [("notice_late", 34, "2026-02-11"),
                                    ("premature", 7, "2026-03-06")]:
            issue = issues[key]
            self.assertEqual((issue["elapsed_days"], issue["boundary_date"]), (days, boundary))
            related = issue["related_span"]
            self.assertEqual(related["text"], text[related["start"]:related["end"]])

    def test_fact_span(self):
        facts = sample("notice_facts")
        report = evaluate("legal_notice", sample("legal_notice_1"), facts)
        issue = next(f for f in report["findings"] if f["kind"] == "fact_conflict")
        span = issue["source_span"]
        self.assertEqual(facts[span["start"]:span["end"]], "INR 40,000")
        self.assertEqual(issue["span"]["text"], "INR 45,000")

    def test_authority_and_point(self):
        text = """Cheque complaint u/s 138 r/w 142 NI Act.
Bail hearing with informant present under Section 483(2) BNSS.
Section 70(2) BNS offence.
Lease under Section 106 Transfer of Property Act.
Interest on debt under Section 3 Interest Act.
Arbitration request under Section 21 Arbitration and Conciliation Act.
Damages for breach under sections 73 and 74 Contract Act.
Bail under Section 439 CrPC.
Invoice settlement under section 15A MSMED Act.
Government notice under section 80 CPC.
Demand on default under section 8 IBC."""
        citations = evaluate("sec138_complaint", text)["citations"]
        self.assertEqual(len(citations), 13)
        self.assertEqual({c["act"] for c in citations}, set(ACTS))
        for c in citations:
            self.assertEqual(c["status"], "matched")
            self.assertTrue(c["section_verified"])
            self.assertEqual(c["section_lookup"], "listed")
            self.assertIn("#page=", c["source_url"])
            self.assertEqual(c["text"], text[c["start"]:c["end"]])

    def test_index_editions(self):
        editions = section_index()
        self.assertEqual(set(editions), set(ACTS))
        for entry in editions.values():
            self.assertTrue(entry["url"].startswith("https://indiacode.gov.in/"))
            self.assertRegex(entry["sha256"], r"^[a-f0-9]{64}$")
            self.assertTrue(set(entry["omitted"]) <= entry["pages"].keys())
            self.assertTrue(all(page > 0 for page in entry["pages"].values()))

    def test_scaled_rupees(self):
        text = "Principal: INR 1.5 lakh\nPrincipal: INR 1,50,000"
        self.assertEqual([n for _, n, _ in amounts(text)], [150000, 150000])

    def test_compound_evidence(self):
        for check, text in [
            (scope.contacts, "Complaint. Affidavit confirming the accused's mobile contact details."),
            (scope.repayment, "Outstanding invoice. Please pay INR 40,000 to Mira Example by NEFT, failing which action will follow."),
            (scope.operational_notice, "Operational creditor encloses the invoice in Form 4 after default."),
            (scope.special_hearing, "Section 65 BNS. Notice was served on the public prosecutor."),
        ]:
            active, matches = check(text)
            if isinstance(matches, dict):
                matches = list(matches.values())
            self.assertTrue(active and matches and all(matches), check.__name__)
