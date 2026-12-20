"""Integrity tests for the three LAW-23 rubrics, the schema and the source registry.

Technical validation only. Passing these tests does not establish legal accuracy.
Requires jsonschema >= 4 (Draft 2020-12). See requirements-dev.txt.
"""
import copy
import json
import re
import unittest
import unittest.mock
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parent.parent
FILES = ["legal_notice", "sec138_complaint", "regular_bail"]
ALLOWED_STATUS = {"confirmed", "provisional", "to_verify", "recommendation"}
ALLOWED_LEVEL = {"mandatory", "conditional", "optional", "convention"}
ALLOWED_SEVERITY = {"critical", "major", "minor"}
RULE_ID = re.compile(r"^(S138|BAIL|LN-[A-Z]+)-\d{3}$")
SCHEMA = json.loads((ROOT / "schemas/rubric.schema.json").read_text(encoding="utf-8"))
VALIDATOR = Draft202012Validator(SCHEMA)


def load_rubrics():
    return {n: json.loads((ROOT / f"rubrics/{n}.json").read_text(encoding="utf-8")) for n in FILES}


RUBRICS = load_rubrics()
ALL_RULES = [r for d in RUBRICS.values() for r in d["rubric"]]
SOURCE_MAP = {r["rule_id"]: r for r in json.loads(
    (ROOT / "references/rule-source-map.json").read_text(encoding="utf-8"))["rules"]}


def schema_errors(doc):
    return [e.message for e in VALIDATOR.iter_errors(doc)]


class RubricFileTests(unittest.TestCase):
    def test_all_three_rubrics_parse(self):
        self.assertEqual(len(RUBRICS), 3)

    def test_schema_is_valid_draft_2020_12(self):
        Draft202012Validator.check_schema(SCHEMA)

    def test_all_rubrics_pass_schema(self):
        for name, doc in RUBRICS.items():
            self.assertEqual(schema_errors(doc), [], name)

    def test_document_type_matches_filename(self):
        for name, doc in RUBRICS.items():
            self.assertEqual(doc["document_type"], name)

    def test_rule_ids_unique_and_total_is_71(self):
        ids = [r["id"] for r in ALL_RULES]
        self.assertEqual(len(ids), 71)
        self.assertEqual(len(set(ids)), 71)

    def test_rule_ids_follow_pattern(self):
        for r in ALL_RULES:
            self.assertRegex(r["id"], RULE_ID)

    def test_required_fields_present(self):
        required = ["id", "description", "severity", "requirement_level", "applies_when",
                    "statutory_source", "validation_guidance", "verification_status"]
        for r in ALL_RULES:
            for key in required:
                self.assertIn(key, r, f"{r.get('id')} lacks {key}")

    def test_status_severity_and_level_use_allowed_values(self):
        for r in ALL_RULES:
            self.assertIn(r["verification_status"], ALLOWED_STATUS, r["id"])
            self.assertIn(r["severity"], ALLOWED_SEVERITY, r["id"])
            self.assertIn(r["requirement_level"], ALLOWED_LEVEL, r["id"])

    def test_applicability_is_a_nonempty_string(self):
        for r in ALL_RULES:
            self.assertIsInstance(r["applies_when"], str, r["id"])
            self.assertTrue(r["applies_when"].strip(), r["id"])

    def test_unsourced_mandatory_or_conditional_rules_have_a_basis(self):
        for r in ALL_RULES:
            if r["statutory_source"] is None and r["requirement_level"] in ("mandatory", "conditional"):
                self.assertTrue(r.get("basis", "").strip(), f"{r['id']} needs a basis")

    def test_statutory_rules_have_source_entries(self):
        for r in ALL_RULES:
            if r["statutory_source"] is not None:
                entry = SOURCE_MAP.get(r["id"])
                self.assertIsNotNone(entry, f"{r['id']} missing from rule-source-map")
                self.assertTrue(entry["primary_source_ids"], f"{r['id']} has no primary source ID")

    def test_no_rule_is_confirmed_without_official_access(self):
        registry = json.loads((ROOT / "references/references.json").read_text())
        records = {x["id"]: x for x in registry["sources"]}
        log = (ROOT / "references/source-verification-log.md").read_text()
        for rule in ALL_RULES:
            if rule["verification_status"] != "confirmed":
                continue
            rid = rule["id"]
            self.assertIn("### " + rid, log)
            entry = log.split("### " + rid, 1)[1].split("\n##", 1)[0]
            self.assertIn(rule["statutory_source"]["url"], entry)
            self.assertTrue(SOURCE_MAP[rid]["primary_source_ids"])
            for sid in SOURCE_MAP[rid]["primary_source_ids"]:
                self.assertIn(f"[{sid}](https://", entry)
                self.assertEqual(records[sid]["verification_status"], "official_excerpt")
                self.assertIn(rid, records[sid]["applicable_rubric_rule_ids"])

    def test_december_review_and_guidance(self):
        by_id = {r["id"]: r for r in ALL_RULES}
        for rid, phrase in {
            "LN-CTX-001": "receipt", "LN-CTX-003": "compounded monthly",
            "BAIL-016": "pending", "BAIL-017": "receipt of notice",
            "S138-009": "rebuttable", "S138-015": "pre-cognizance summons",
            "S138-016": "immediately after the index", "S138-018": "affidavit of service",
        }.items():
            rule = by_id[rid]
            self.assertEqual(rule["verification_status"], "confirmed", rid)
            self.assertIn(phrase, rule["description"] + " " + rule["validation_guidance"])

    def test_source_links_match_in_both_directions(self):
        folder = ROOT / "references"
        registry = json.loads((folder / "references.json").read_text())
        by_id = {r["id"]: r for r in registry["sources"]}
        for sid, source in by_id.items():
            linked = {rid for rid, row in SOURCE_MAP.items()
                      if sid in row["primary_source_ids"] + row["textual_source_ids"]}
            self.assertEqual(set(source["applicable_rubric_rule_ids"]), linked, sid)
        for name, key in (("statutory-sources", "sources"), ("case-law-sources", "cases")):
            details = json.loads((folder / (name + ".json")).read_text())
            for record in details[key]:
                sid = record["id"]
                for field in ("verification_status", "applicable_rubric_rule_ids"):
                    self.assertEqual(record[field], by_id[sid][field], sid)

    def test_summary_file_matches_data(self):
        summary = json.loads((ROOT / "reports/verification-summary.json").read_text(encoding="utf-8"))
        counts = {}
        for r in ALL_RULES:
            counts[r["verification_status"]] = counts.get(r["verification_status"], 0) + 1
        self.assertEqual(summary["verification_status_counts"], counts)
        self.assertEqual(summary["total_rules"], len(ALL_RULES))


class NegativeSchemaTests(unittest.TestCase):
    """The schema must reject invalid examples (no weakening)."""

    def base(self):
        return copy.deepcopy(RUBRICS["regular_bail"])

    def test_rejects_verified_status(self):
        doc = self.base()
        doc["rubric"][0]["verification_status"] = "verified"
        self.assertTrue(schema_errors(doc))

    def test_rejects_unknown_severity(self):
        doc = self.base()
        doc["rubric"][0]["severity"] = "urgent"
        self.assertTrue(schema_errors(doc))

    def test_rejects_missing_applicability(self):
        doc = self.base()
        del doc["rubric"][0]["applies_when"]
        self.assertTrue(schema_errors(doc))

    def test_rejects_non_https_source_url(self):
        doc = self.base()
        for r in doc["rubric"]:
            if r["statutory_source"]:
                r["statutory_source"]["url"] = "http://example.invalid/x"
                break
        self.assertTrue(schema_errors(doc))

    def test_rejects_bad_rule_id_pattern(self):
        doc = self.base()
        doc["rubric"][0]["id"] = "bail 001"
        self.assertTrue(schema_errors(doc))


class NegativeIntegrityTests(unittest.TestCase):
    def test_duplicate_rule_id_detected(self):
        ids = [r["id"] for r in ALL_RULES] + [ALL_RULES[0]["id"]]
        self.assertNotEqual(len(ids), len(set(ids)))

    def test_confirmed_policy_detects_a_confirmed_rule(self):
        unconfirmed = next(r for r in ALL_RULES if r["verification_status"] == "recommendation")
        with unittest.mock.patch.dict(unconfirmed, verification_status="confirmed"):
            with self.assertRaises(AssertionError):
                RubricFileTests().test_no_rule_is_confirmed_without_official_access()


if __name__ == "__main__":
    unittest.main()
