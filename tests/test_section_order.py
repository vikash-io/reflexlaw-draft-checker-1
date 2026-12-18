"""LAW-23 template structure, traceability and regression tests."""
import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


DOCS = {name: read(f"rubrics/{name}.json") for name in
        ("legal_notice", "sec138_complaint", "regular_bail")}
MAPPING = read("integration/skeleton-rule-mapping.json")
RULES = {r["id"]: r for doc in DOCS.values() for r in doc["rubric"]}


class StructureTests(unittest.TestCase):
    def test_original_ids_preserved(self):
        for prefix, count in [("LN-GEN", 9), ("LN-FMT", 3), ("LN-CPC", 3),
                              ("LN-PAY", 4), ("LN-CTX", 4), ("LN-NI", 1),
                              ("LN-SERVICE", 1), ("BAIL", 24), ("S138", 22)]:
            for number in range(1, count + 1):
                self.assertIn(f"{prefix}-{number:03}", RULES)

    def test_sections_have_local_rules_and_unique_names(self):
        for doc in DOCS.values():
            rules = {r["id"]: r for r in doc["rubric"]}
            sections = doc["ordered_sections"]
            self.assertEqual(len(sections), len({s["section"] for s in sections}))
            for item in sections:
                rule = rules[item["rule_id"]]
                if rule["requirement_level"] in {"conditional", "optional"}:
                    self.assertFalse(item["required_by_template"])

    def test_default_sequence(self):
        for name, sequence in {
            "legal_notice": "heading parties facts legal_basis demand consequences authentication",
            "sec138_complaint": "synopsis cause_title debt cheque presentation dishonour demand nonpayment jurisdiction limitation prayer execution verification",
            "regular_bail": "cause_title case_details custody allegations grounds undertakings prayer execution verification",
        }.items():
            sections = [s["section"] for s in DOCS[name]["ordered_sections"]]
            positions = [sections.index(k) for k in sequence.split()]
            self.assertEqual(positions, sorted(positions))
            if name != "legal_notice":
                self.assertFalse(DOCS[name]["ordered_sections"][sections.index("verification")]["required_by_template"])

    def test_reject_malformed_order(self):
        validator = Draft202012Validator(read("schemas/rubric.schema.json"))
        doc = DOCS["legal_notice"]
        for bad in ([], [{}], [doc["ordered_sections"][0]] * 2):
            self.assertFalse(validator.is_valid(dict(doc, ordered_sections=bad)))
        self.assertFalse(validator.is_valid({k: v for k, v in doc.items() if k != "ordered_sections"}))

    def test_current_mapping(self):
        covered = set()
        for row in MAPPING["mappings"]:
            rule = RULES[row["rule_id"]]
            for key in ("severity", "verification_status", "requirement_level"):
                self.assertEqual(row["rule_" + key], rule[key])
            covered.update(row["covered_sections"])
        index = MAPPING["skeleton_sections_index"]["sections"]
        self.assertEqual(sum(index[key] for key in covered), MAPPING["summary"]["required_sections_covered"])
        self.assertEqual(len(MAPPING["required_section_exceptions"]), MAPPING["summary"]["required_sections_exceptions"])

    def test_primary_text_and_scope(self):
        self.assertIn("receipt", RULES["S138-006"]["validation_guidance"])
        self.assertIn("bank information", RULES["S138-005"]["validation_guidance"])
        self.assertIn("calendar month", RULES["S138-007"]["validation_guidance"])
        self.assertIn("three calendar months", RULES["S138-012"]["validation_guidance"])
        self.assertIn("conspiracy", RULES["BAIL-010"]["validation_guidance"])
        self.assertEqual(RULES["BAIL-010"]["requirement_level"], "conditional")
