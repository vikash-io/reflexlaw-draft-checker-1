"""Paired regressions for notice, demand and venue assertions in full drafts."""

import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from docx import Document
from reportlab.pdfgen.canvas import Canvas

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]
from checker.anchors import Anchors
from checker.engine import evaluate
from checker.evidence import fields
from test_law24_context import COMPLAINT, NOTICE, APPLICATION, DISPATCH, VENUE, DEMAND, matches

NI = "sec138_complaint"
LN = "legal_notice"
UPSTREAM = {NI: "sec_138_ni_act_complaint", LN: LN, "regular_bail": "regular_bail_application"}
SAMPLES = {NI: COMPLAINT, LN: NOTICE, "regular_bail": APPLICATION}
SENT = "The complainant sent the demand notice to the accused on 11/02/2026."
PAY = "Demand: You are hereby called upon to pay INR 40,000 within 15 days."
OUTSIDE = "The payee bank branch is outside the territorial jurisdiction of this court."
UNSENT = "The complainant has not sent a demand notice to the accused."


def rule(report, rid):
    return next(row for row in report["rules"] if row["rubric_id"] == rid)


def write_draft(path, text):
    if path.suffix == ".txt":
        path.write_text(text)
    elif path.suffix == ".docx":
        doc = Document()
        for line in text.splitlines():
            doc.add_paragraph(line)
        doc.save(path)
    else:
        pdf = Canvas(str(path), pagesize=(1000, 1000))
        for i, line in enumerate(text.splitlines()):
            pdf.drawString(20, 970 - 20*i, line)
        pdf.save()


class Sentences(unittest.TestCase):
    def test_original_pairs_in_three_formats(self):
        pairs = [
            (NI, DISPATCH, SENT, SENT.replace("11/02", "12/02"),
             "S138-005", "notice_late", "12/02/2026"),
            (LN, DEMAND, PAY, PAY.replace("40,000", "70,000"),
             "LN-PAY-002", "conflict", "INR 70,000"),
            (NI, VENUE, VENUE, OUTSIDE,
             "S138-008", "negated_requirement", "outside the territorial jurisdiction"),
            (NI, DISPATCH, DISPATCH, UNSENT,
             "S138-005", "negated_requirement", "has not sent a demand notice"),
        ]
        with tempfile.TemporaryDirectory() as temp:
            for kind, original, control, defect, rid, issue, span in pairs:
                scores = {}
                for ext in ("txt", "docx", "pdf"):
                    for sentence in (control, defect):
                        with self.subTest(sentence=sentence, ext=ext):
                            path = Path(temp) / ("draft." + ext)
                            draft = SAMPLES[kind].replace(original, sentence)
                            write_draft(path, draft)
                            result = json.loads(subprocess.check_output(
                                [sys.executable, str(ROOT / "check"), "--type", UPSTREAM[kind],
                                 "--draft", str(path)], timeout=30
                            ))
                            self.assertEqual(result["document_type"], kind)
                            score = result["overall_score"]
                            self.assertEqual(scores.setdefault(sentence, score), score)
                            row = rule(result, rid)
                            if sentence == control:
                                self.assertEqual(row["status"], "present")
                                self.assertFalse(matches(result, issue))
                                continue
                            self.assertLess(score, scores[control])
                            hit, = matches(result, issue)
                            self.assertEqual((hit["rubric_id"], hit["severity"]), (rid, row["severity"]))
                            self.assertFalse(hit["review_only"])
                            self.assertEqual(hit["span"]["text"], span)
                            self.assertEqual(draft[hit["span"]["start"]:hit["span"]["end"]], span)
                            self.assertTrue(hit["span"]["location"])
                            self.assertEqual(row["deduction"], result["scoring"]["weights"][row["severity"]])
                            if issue == "negated_requirement":
                                self.assertEqual(row["status"], "missing")
                                self.assertFalse(row["evidence"])
                                self.assertFalse([f for f in matches(result, "missing") if f["rubric_id"] == rid])
                            if issue == "conflict":
                                self.assertEqual(hit["related_span"]["text"], "INR 40,000")

    def test_dispatch_in_both_voices(self):
        for template in (
            "The payee dispatched a statutory demand notice to the drawer by speed post on #.",
            "Counsel sent on # to the accused a written demand notice.",
            "On #, counsel for the payee mailed the written demand notice to the accused.",
            "The demand notice dated 01/02/2026 was posted to the drawer on #.",
            "The demand notice was sent by registered post AD to Mr. Arun Example on #.",
            "The complainant sent a written notice demanding payment\nto the drawer on #.",
            "The statutory demand notice was issued to the accused on # and delivered on 18/02/2026.",
        ):
            for day in ("11", "12"):
                sentence = template.replace("#", day + "/02/2026")
                with self.subTest(sentence=sentence):
                    result = evaluate(NI, COMPLAINT.replace(DISPATCH, sentence))
                    self.assertEqual(bool(matches(result, "notice_late")), day == "12")
                    self.assertEqual(rule(result, "S138-005")["status"], "present")
                    self.assertFalse(matches(result, "conflict"))

    def test_service_printing_and_other_events(self):
        for sentence in (
            "The notice was served on the drawer on 18/02/2026.",
            "The complainant has not sent a notice on 12/02/2026.",
            "The accused alleges that a demand notice was sent on 12/02/2026.",
            "The draft notice dated 12/02/2026 was unsigned.",
            "The payee sent a reply to the notice on 12/02/2026.",
            "The bank issued the cheque. A demand notice was prepared on 12/02/2026.",
            "The demand notice must be sent to the accused on 12/02/2026.",
        ):
            with self.subTest(sentence=sentence):
                self.assertNotIn("notice", [k for k, _, _ in fields(sentence)])
                self.assertEqual(rule(evaluate(NI, sentence), "S138-005")["status"], "missing")

    def test_negated_notice_variants(self):
        for sentence in (
            "The payee has not yet sent any statutory demand notice.",
            "Counsel hasn't issued the legal notice.",
            "The complaint was filed without dispatching a written notice.",
            "A demand notice had never actually been dispatched.",
            "The payee sent no written demand notice to the drawer.",
            "The statutory demand notice\nwas never mailed to the accused.",
        ):
            with self.subTest(sentence=sentence):
                result = evaluate(NI, COMPLAINT.replace(DISPATCH, sentence))
                self.assertEqual(matches(result, "negated_requirement")[0]["rubric_id"], "S138-005")

    def test_venue_variants(self):
        for sentence in (
            "The payee's account is maintained beyond this court's jurisdiction.",
            "The bank branch does not fall within the local jurisdiction of this Court.",
            "This court cannot exercise territorial jurisdiction over the branch.",
            "The collection branch is not situated within the jurisdiction of this court.",
            "This Court does not have jurisdiction over the branch.",
        ):
            with self.subTest(sentence=sentence):
                result = evaluate(NI, COMPLAINT.replace(VENUE, sentence))
                self.assertEqual(matches(result, "negated_requirement")[0]["rubric_id"], "S138-008")

    def test_non_denials_and_attribution(self):
        for sentence in (
            "The accused says that the complainant has not sent a demand notice.",
            "It is denied that the payee has not sent a statutory notice.",
            "The drawer never received the notice.",
            "The accused has not sent a reply to the demand notice.",
            "The respondent submits that the branch lies beyond this court's jurisdiction.",
            "The accused resides outside the territorial jurisdiction of this court.",
            "The payee branch is not outside the jurisdiction of this court.",
            "The drawee branch is outside this court's jurisdiction, but the payee branch is within its jurisdiction.",
        ):
            with self.subTest(sentence=sentence):
                result = evaluate(NI, COMPLAINT + "\n" + sentence)
                self.assertFalse(matches(result, "negated_requirement"))
        combined = "The accused claims the demand notice was sent, but the payee has never sent a notice."
        self.assertTrue(matches(evaluate(NI, combined), "negated_requirement"))

    def test_demand_in_prose(self):
        for sentence in (
            "You are required to remit the sum of INR 70,000 within fifteen days.",
            "We hereby call upon you to immediately pay Rs. 70,000.",
            "You must transfer ₹70,000 to my client by NEFT.",
            "You are hereby directed to deposit the amount of INR 70,000.",
            "You are called upon\nto pay INR 70,000. Interest was waived.",
            "Demand: Please repay INR 70,000 by bank transfer.",
        ):
            for amount in ("40,000", "70,000"):
                with self.subTest(sentence=sentence, amount=amount):
                    draft = NOTICE.replace(DEMAND, sentence.replace("70,000", amount))
                    self.assertEqual(bool(matches(evaluate(LN, draft), "conflict")), amount == "70,000")

    def test_separate_amounts(self):
        for sentence in (
            "You are called upon to pay INR 5,000 as a partial payment.",
            "You are hereby called upon to pay legal costs of Rs. 3,000.",
            "You must pay INR 42,000 including interest.",
            "You were previously asked to pay INR 50,000.",
            "You are not required to pay INR 70,000.",
            "Demand: You previously paid INR 10,000.",
            "Pay within 15 days. The historical invoice was for INR 50,000.",
        ):
            with self.subTest(sentence=sentence):
                self.assertNotIn("balance", [k for k, _, _ in fields(sentence)])


class DraftingIntegration(unittest.TestCase):
    def test_canonical_reports_for_upstream_types(self):
        for kind, alias in UPSTREAM.items():
            self.assertEqual(evaluate(alias, SAMPLES[kind]), evaluate(kind, SAMPLES[kind]))

    def test_heading_is_an_anchor_not_an_averment(self):
        for rid, title in (
            ("S138-005", "Paragraph 4 — Statutory Demand Notice"),
            ("S138-008", "Paragraph 7 — Territorial Jurisdiction"),
        ):
            result = evaluate(NI, title + "\nPrayer: Summon the accused.")
            self.assertEqual(rule(result, rid)["status"], "missing")
            hit, = [f for f in matches(result, "missing") if f["rubric_id"] == rid]
            self.assertEqual(hit["related_span"]["text"], title)

    def test_heading_with_separate_body(self):
        title = "Paragraph 7 — Territorial Jurisdiction u/s 142(2)"
        body = "The complainant maintains an account at the collection branch here."
        draft = COMPLAINT.replace(VENUE, title + "\n" + body)
        self.assertEqual(rule(evaluate(NI, draft), "S138-008")["status"], "present")
        objection = "The accused claims that the payee branch is outside this court's jurisdiction."
        self.assertEqual(rule(evaluate(NI, title + "\n" + objection), "S138-008")["status"], "missing")

    def test_upstream_skeletons(self):
        manifest = json.loads((ROOT / "integration/skeleton-snapshot/MANIFEST.json").read_bytes())
        upstream = os.environ.get("DEVA_DRAFTING_ROOT")
        if not upstream and not (ROOT / manifest["files"][0]["path"]).exists():
            self.skipTest("Set DEVA_DRAFTING_ROOT to a checkout of the pinned skeletons")
        if upstream:
            self.assertEqual({f.relative_to(upstream).as_posix()
                              for f in (Path(upstream) / "skeletons").rglob("*.json")},
                             {row["upstream_path"] for row in manifest["files"]})
        mapping = json.loads((ROOT / "integration/skeleton-rule-mapping.json").read_bytes())
        index = {}
        for row in manifest["files"]:
            path = Path(upstream) / row["upstream_path"] if upstream else ROOT / row["path"]
            with self.subTest(skeleton=path.name):
                raw = path.read_bytes()
                self.assertEqual(hashlib.sha256(raw).hexdigest(), row["sha256"])
                skeleton = json.loads(raw)
                sections = skeleton["ordered_sections"]
                for section in sections:
                    index[row["path"] + "#" + section["id"]] = section["required"]
                kind, = [k for k, alias in UPSTREAM.items() if alias == skeleton["doc_type"]]
                titles = "\n".join(section["title"] for section in sections)
                result = evaluate(skeleton["doc_type"], titles + "\n" + SAMPLES[kind])
                self.assertEqual(result["document_type"], kind)
                rubric = json.loads((ROOT / "rubrics" / (kind + ".json")).read_bytes())
                anchors = Anchors(rubric["ordered_sections"], titles)
                expected = {LN: {"demand", "consequences"}, NI: {"demand", "jurisdiction"},
                            "regular_bail": {"grounds", "undertakings"}}
                self.assertTrue(expected[kind] <= anchors.found.keys(), anchors.found)
                target = {NI: "notice_late", LN: "arithmetic", "regular_bail": "chronology"}[kind]
                self.assertFalse(matches(result, target))
                bad = (ROOT / "tests/drafts" / (kind + "_1.txt")).read_text()
                altered = evaluate(skeleton["doc_type"], titles + "\n" + bad)
                self.assertTrue(matches(altered, target))
        self.assertEqual(index, mapping["skeleton_sections_index"]["sections"])
