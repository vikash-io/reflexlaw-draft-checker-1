"""Integrity tests for the three LAW-23 rubrics, the schema and the source registry.

Technical validation only. Passing these tests does not establish legal accuracy.
Requires jsonschema >= 4 (Draft 2020-12). See requirements-dev.txt.
"""
import copy
import json
import re
import unittest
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

    def test_rule_ids_unique_and_total_is_62(self):
        ids = [r["id"] for r in ALL_RULES]
        self.assertEqual(len(ids), 62)
        self.assertEqual(len(set(ids)), 62)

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
        # Policy in this project: no primary source has been read officially.
        # The verification log records only reproduction or summary access.
        confirmed = [r["id"] for r in ALL_RULES if r["verification_status"] == "confirmed"]
        self.assertEqual(confirmed, [], "confirmed requires an official source record")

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
        doc = copy.deepcopy(ALL_RULES)
        doc[0]["verification_status"] = "confirmed"
        self.assertEqual([r["id"] for r in doc if r["verification_status"] == "confirmed"], [doc[0]["id"]])


if __name__ == "__main__":
    unittest.main()
