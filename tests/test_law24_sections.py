"""Regression tests for the five v0.4.6 review cases and nearby controls."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]
from checker.engine import evaluate
from test_law24_context import APPLICATION, COMPLAINT, NOTICE, DEMAND, DISPATCH, matches
from test_law24_sentences import UPSTREAM, rule, write_draft

BAIL, NI, LN = "regular_bail", "sec138_complaint", "legal_notice"
GROUNDS = "Paragraph 3 — Brief Facts & Grounds for Bail"
PROMISES = "Paragraph 4 — Mandatory Undertakings u/s 480(3) BNSS"
REQUEST = "Paragraph 4 — Demand for Principal & Interest"
BEFORE = "Grounds: The applicant has no criminal antecedents."
PLEDGE = "The applicant undertakes to attend court, not to commit any similar offence and not to tamper with evidence."
REFUSAL = ("The applicant refuses to attend court and will not undertake to avoid a similar offence "
           "or to refrain from tampering with evidence.")
NOTICE_CONTENT = "\nThe notice demanded payment of the cheque amount within 15 days of receipt."
LIMIT = "Section 138(b) NI Act gives the payee 30 days from receipt of bank information to issue the notice."
TITLE = "Regular bail application under Section 483 BNSS"


def pairs():
    heading = "The applicant has no criminal antecedents.\n" + GROUNDS
    for kind, source, old, good, bad, rid, finding, span in [
        (BAIL, APPLICATION, BEFORE,
         heading + "\nThe applicant has been falsely implicated and will cooperate.\n" + PROMISES,
         heading + "\n" + PROMISES, "BAIL-005", "empty_section", GROUNDS),
        (LN, NOTICE, DEMAND, REQUEST + "\nPlease remit INR 40,000 within 15 days.",
         REQUEST, "LN-GEN-003", "empty_section", REQUEST),
        (BAIL, APPLICATION, BEFORE, BEFORE + "\n" + PROMISES + "\n" + PLEDGE,
         BEFORE + "\n" + PROMISES + "\n" + REFUSAL,
         "BAIL-010", "negated_requirement", REFUSAL[:-1]),
        (NI, COMPLAINT, DISPATCH, DISPATCH + NOTICE_CONTENT + "\n" + LIMIT, DISPATCH + NOTICE_CONTENT + "\n" + LIMIT.replace("30", "90"),
         "S138-005", "incorrect_statutory_period", "90 days"),
        (BAIL, APPLICATION, TITLE, TITLE, TITLE + " on account of confirmed kidney failure",
         "BAIL-004", "unsupported_claim", "confirmed kidney failure"),
    ]:
        assert old in source
        yield kind, source.replace(old, good), source.replace(old, bad), rid, finding, span


class FullDraftTests(unittest.TestCase):
    def test_five_pairs_across_formats(self):
        with tempfile.TemporaryDirectory() as temp:
            for doc, good, bad, rid, issue, expected in pairs():
                scores = {}
                for ext in ("txt", "docx", "pdf"):
                    for text in (good, bad):
                        with self.subTest(rid=rid, ext=ext, defect=text == bad):
                            path = Path(temp) / ("draft." + ext)
                            write_draft(path, text)
                            cmd = [sys.executable, str(ROOT / "check"), "--type", UPSTREAM[doc],
                                   "--draft", str(path)]
                            if issue == "unsupported_claim":
                                facts = Path(temp) / ("facts." + ext)
                                write_draft(facts, good)
                                cmd.extend(["--facts", str(facts)])
                            report = json.loads(subprocess.check_output(cmd, timeout=30))
                            score = report["overall_score"]
                            self.assertEqual(scores.setdefault(text, score), score)
                            row = rule(report, rid)
                            hits = [x for x in report["findings"] if x["rubric_id"] == rid]
                            if text == good:
                                self.assertEqual(row["status"], "present")
                                self.assertFalse(hits)
                                continue
                            self.assertLess(score, scores[good])
                            hit, = hits
                            self.assertEqual(hit["kind"], issue)
                            self.assertFalse(hit["review_only"])
                            self.assertEqual(hit["severity"], row["severity"])
                            self.assertEqual(row["deduction"], report["scoring"]["weights"][row["severity"]])
                            s = hit["span"]
                            self.assertTrue(s["location"])
                            self.assertEqual(s["text"], expected)
                            self.assertEqual(text[s["start"]:s["end"]], expected)
                            if issue in ("empty_section", "negated_requirement"):
                                self.assertEqual(row["status"], "missing")
                                self.assertFalse(row["evidence"])
                            if issue == "incorrect_statutory_period":
                                self.assertEqual(report["citations"][-1]["status"], issue)
                                self.assertIn("138(b)", hit["related_span"]["text"])


class SectionTests(unittest.TestCase):
    def test_numbered_headings_do_not_borrow_body_text(self):
        for title in [GROUNDS, "3. GROUNDS FOR BAIL", "Paragraph 3 - Grounds", "III) Grounds:"]:
            for end in [PROMISES, "Prayer: Grant bail.", "Paragraph 6 — Verification", "Signature & Counsel Block"]:
                with self.subTest(title=title, end=end):
                    text = title + "\n\n" + end + "\nThe applicant will cooperate."
                    self.assertEqual(rule(evaluate(BAIL, text), "BAIL-005")["status"], "missing")
                    body = "1. The investigation is complete."
                    row = rule(evaluate(BAIL, title + "\n" + body + "\n" + end), "BAIL-005")
                    self.assertEqual(row["status"], "present")
                    self.assertIn(body, [s["text"] for s in row["evidence"]])

    def test_placeholders_and_inline_body(self):
        for content in ["", "[insert here]", "___", "N/A", "Not provided.", "TBD"]:
            with self.subTest(content=content):
                text = REQUEST + "\n" + content + "\nConsequences: Suit will follow."
                self.assertEqual(rule(evaluate(LN, text), "LN-GEN-003")["status"], "missing")
        for label in [REQUEST + ":", "Demand —", "3) Demand:", "Demand for Payment:"]:
            row = rule(evaluate(LN, label + " Pay the balance."), "LN-GEN-003")
            self.assertEqual(row["status"], "present")
            self.assertIn("Pay the balance.", [s["text"] for s in row["evidence"]])

    def test_rendered_upstream_headings(self):
        manifest = json.loads((ROOT / "integration/skeleton-snapshot/MANIFEST.json").read_bytes())
        source = os.environ.get("DEVA_DRAFTING_ROOT")
        if not source and not (ROOT / manifest["files"][0]["path"]).exists():
            self.skipTest("Upstream templates are excluded from the submitted repository")
        counts = {LN: 0, BAIL: 0}
        for entry in manifest["files"]:
            path = Path(source) / entry["upstream_path"] if source else ROOT / entry["path"]
            template = json.loads(path.read_bytes())
            doc = template["doc_type"]
            if doc == UPSTREAM[NI]:
                continue
            kind = LN if doc == LN else BAIL
            wanted = "demand" if kind == LN else "grounds"
            rid = "LN-GEN-003" if kind == LN else "BAIL-005"
            body = "Please pay the amount demanded." if kind == LN else "The applicant will cooperate."
            titles = [s["title"] for s in template["ordered_sections"]]
            i = next(i for i, t in enumerate(titles) if wanted in t.lower())
            with self.subTest(template=path.name):
                empty = evaluate(doc, titles[i] + "\n" + titles[i+1] + "\n" + body)
                hit, = [h for h in empty["findings"] if h["rubric_id"] == rid]
                self.assertEqual(hit["kind"], "empty_section")
                self.assertEqual(hit["span"]["text"], titles[i])
                full = evaluate(doc, "\n".join((titles[i], body, titles[i+1])))
                self.assertEqual(rule(full, rid)["status"], "present")
                counts[kind] += 1
        self.assertEqual(counts, {LN: 9, BAIL: 1})

    def test_undertakings_are_local_and_complete(self):
        for text in [
            PLEDGE,
            "The applicant states that he will appear in court, refrain from influencing witnesses and avoid any similar offence.",
            "1. Attend court.\n2. Do not repeat the offence.\n3. Do not threaten witnesses.",
            "The applicant shall attend trial. He shall not tamper with witnesses or commit any similar offence.",
        ]:
            with self.subTest(text=text):
                r = evaluate(BAIL, PROMISES + "\n" + text)
                self.assertEqual(rule(r, "BAIL-010")["status"], "present")
                self.assertFalse(matches(r, "negated_requirement"))
        r = evaluate(BAIL, PROMISES + "\nI undertake to appear.\nPrayer:\n" + PLEDGE)
        self.assertEqual(rule(r, "BAIL-010")["status"], "missing")

    def test_list_and_collective_refusal(self):
        body = ("(i) To attend court.\n(ii) To refrain from committing a similar offence.\n"
                "(iii) Not to influence witnesses.")
        for heading in (PROMISES, "Undertakings:"):
            with self.subTest(heading=heading):
                draft = heading + "\n" + body
                self.assertEqual(rule(evaluate(BAIL, draft), "BAIL-010")["status"], "present")
                rejection = "The applicant refuses to comply with any of the conditions."
                r = evaluate(BAIL, draft + "\n" + rejection)
                self.assertEqual(rule(r, "BAIL-010")["status"], "missing")
                hit, = matches(r, "negated_requirement")
                self.assertIn(hit["span"]["text"], rejection)

    def test_refusals_override_boilerplate(self):
        for text in [
            "The applicant declines to appear in court.",
            "The applicant will not attend trial.",
            "The applicant refuses to refrain from influencing witnesses.",
            "The applicant will tamper with the evidence.",
            "The applicant is unwilling to undertake not to commit a similar offence.",
        ]:
            with self.subTest(text=text):
                r = evaluate(BAIL, PROMISES + "\n" + PLEDGE + "\n" + text)
                self.assertEqual(rule(r, "BAIL-010")["status"], "missing")
                hit, = matches(r, "negated_requirement")
                self.assertIn(hit["span"]["text"], text)
        allegation = "The prosecution alleges that the applicant will not attend court."
        r = evaluate(BAIL, PROMISES + "\n" + PLEDGE + "\n" + allegation)
        self.assertEqual(rule(r, "BAIL-010")["status"], "present")


class SentenceTests(unittest.TestCase):
    def test_durations_with_intervening_events(self):
        for template, right, wrong, rid in [
            (LIMIT.replace("30 days", "#"), "30 days", "90 days", "S138-005"),
            ("Section 138 NI Act gives the payee # after receiving bank information to serve the notice.",
             "thirty days", "ninety days", "S138-005"),
            ("Section 138(c) NI Act allows the drawer # from receipt of the written notice to pay.",
             "15 days", "30 days", "S138-006"),
            ("Section 138 NI Act gives the drawer # following delivery of notice to make payment.",
             "fifteen days", "one month", "S138-006"),
        ]:
            with self.subTest(template=template):
                self.assertFalse(matches(evaluate(NI, template.replace("#", right)), "incorrect_statutory_period"))
                r = evaluate(NI, template.replace("#", wrong))
                hit, = matches(r, "incorrect_statutory_period")
                self.assertEqual(hit["rubric_id"], rid)
                self.assertEqual(hit["span"]["text"], wrong)

    def test_different_events_and_actual_elapsed_time(self):
        for text in [
            "Section 138 NI Act gives the payee three months from the cheque date to present it.",
            "Section 138 NI Act complaint filing allows one month from the cause of action to file a complaint.",
            "Under Section 138(b) NI Act the notice was issued within 10 days of receipt of bank information.",
            "Section 138(b) NI Act gives the payee 30 days to issue notice and the drawer 15 days to pay.",
        ]:
            with self.subTest(text=text):
                self.assertFalse(matches(evaluate(NI, text), "incorrect_statutory_period"))

    def test_title_reasons_and_supported_controls(self):
        for title in [TITLE, "Application for regular bail under Section 483 BNSS",
                      "Complaint under Section 138 of the Negotiable Instruments Act", "Legal notice"]:
            for join in ["on account of", "because of", "based on", "in view of", "due to"]:
                with self.subTest(title=title, join=join):
                    claim = "confirmed kidney failure"
                    text = f"{title} {join} {claim}"
                    r = evaluate(BAIL, text, title)
                    hit, = matches(r, "unsupported_claim")
                    self.assertEqual(hit["span"]["text"], claim)
                    self.assertFalse(matches(evaluate(BAIL, text, title + "\n" + claim), "unsupported_claim"))
                    self.assertFalse(matches(evaluate(BAIL, text, text), "unsupported_claim"))
                    self.assertFalse(matches(evaluate(BAIL, text), "unsupported_claim"))
                    self.assertFalse(matches(evaluate(BAIL, title, "Applicant: Person Example"), "unsupported_claim"))

    def test_title_without_reason_connector(self):
        r = evaluate(BAIL, TITLE + " — Applicant owns three houses", TITLE)
        hit, = matches(r, "unsupported_claim")
        self.assertEqual(hit["span"]["text"], "Applicant owns three houses")
