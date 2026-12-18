"""Tests for the skeleton integration layer (integration/skeleton-rule-mapping.json).

Tests that need the excluded skeleton snapshot are skipped when it is absent
(it is excluded from the submission package because its licence is unknown).
"""
import copy
import json
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import integration_checks as ic  # noqa: E402

ROOT = HERE.parent
MAPPING = json.loads((ROOT / "integration/skeleton-rule-mapping.json").read_text(encoding="utf-8"))
RUBRIC_RULES = []
for name in ["legal_notice", "sec138_complaint", "regular_bail"]:
    RUBRIC_RULES += json.loads((ROOT / f"rubrics/{name}.json").read_text(encoding="utf-8"))["rubric"]
RULE_IDS = {r["id"] for r in RUBRIC_RULES}
LEVELS = {r["id"]: r["requirement_level"] for r in RUBRIC_RULES}
INDEX = MAPPING["skeleton_sections_index"]["sections"]
SNAP_OK = ic.snapshot_present(ROOT)
SKIP_MSG = "skeleton snapshot excluded from submission (licence unknown); check runs in the working project only"


class RealDataTests(unittest.TestCase):
    def test_every_rule_mapped_exactly_once(self):
        self.assertEqual(ic.check_rule_ids(MAPPING, RULE_IDS), [])
        self.assertEqual(len(MAPPING["mappings"]), 71)

    def test_covered_sections_exist_in_index(self):
        self.assertEqual(ic.check_sections_exist(MAPPING, INDEX), [])

    def test_required_sections_covered_or_excepted(self):
        self.assertEqual(ic.check_required_sections(MAPPING, INDEX), [])
        self.assertEqual(sum(INDEX.values()), 128)

    def test_critical_rules_not_omitted(self):
        self.assertEqual(ic.check_critical_mapped(MAPPING, RUBRIC_RULES), [])

    def test_assertions_are_structurally_valid(self):
        self.assertEqual(ic.check_assertions(MAPPING, RULE_IDS, LEVELS), [])

    def test_conflicts_are_flagged_for_review(self):
        self.assertEqual(ic.check_conflicts_flagged(MAPPING), [])

    def test_local_and_upstream_status_are_separated(self):
        self.assertEqual(ic.check_status_separation(MAPPING), [])

    def test_manifest_structure(self):
        self.assertEqual(ic.check_manifest_structure(ROOT), [])

    def test_summary_counts_match_mappings(self):
        counts = {}
        for m in MAPPING["mappings"]:
            counts[m["compatibility_status"]] = counts.get(m["compatibility_status"], 0) + 1
        self.assertEqual(counts, MAPPING["summary"]["compatibility_counts"])
        self.assertEqual(MAPPING["summary"]["rules_mapped"], len(MAPPING["mappings"]))

    @unittest.skipUnless(SNAP_OK, SKIP_MSG)
    def test_mapped_skeleton_paths_exist(self):
        self.assertEqual(ic.check_paths_exist(MAPPING, ROOT), [])

    @unittest.skipUnless(SNAP_OK, SKIP_MSG)
    def test_snapshot_checksums_match_manifest(self):
        self.assertEqual(ic.check_manifest_checksums(ROOT), [])


class NegativeTests(unittest.TestCase):
    """The checks must reject deliberately invalid data."""

    def test_unknown_rule_id_is_rejected(self):
        bad = copy.deepcopy(MAPPING)
        bad["mappings"][0]["rule_id"] = "XX-999"
        self.assertTrue(any("unknown rule id" in e for e in ic.check_rule_ids(bad, RULE_IDS)))

    def test_duplicate_mapping_is_rejected(self):
        bad = copy.deepcopy(MAPPING)
        bad["mappings"].append(copy.deepcopy(bad["mappings"][0]))
        self.assertTrue(any("duplicate mapping" in e for e in ic.check_rule_ids(bad, RULE_IDS)))

    def test_missing_skeleton_path_is_rejected(self):
        bad = copy.deepcopy(MAPPING)
        bad["mappings"][0]["skeleton_files"] = ["integration/skeleton-snapshot/skeletons/none.json"]
        self.assertTrue(any("missing" in e for e in ic.check_paths_exist(bad, ROOT)))

    def test_unknown_covered_section_is_rejected(self):
        bad = copy.deepcopy(MAPPING)
        bad["mappings"][0]["covered_sections"] = ["integration/skeleton-snapshot/skeletons/x.json#nope"]
        self.assertTrue(any("not in skeleton index" in e for e in ic.check_sections_exist(bad, INDEX)))

    def test_uncovered_required_section_is_rejected(self):
        bad = copy.deepcopy(MAPPING)
        bad["required_section_exceptions"] = []
        bad["mappings"] = [m for m in bad["mappings"] if m["rule_id"] != "S138-001"]
        self.assertTrue(any("neither covered nor excepted" in e for e in ic.check_required_sections(bad, INDEX)))

    def test_missing_critical_mapping_is_rejected(self):
        bad = copy.deepcopy(MAPPING)
        bad["mappings"] = [m for m in bad["mappings"] if m["rule_id"] != "S138-004"]
        self.assertTrue(any("S138-004" in e for e in ic.check_critical_mapped(bad, RUBRIC_RULES)))

    def test_unsupported_assertion_citing_a_rule_is_rejected(self):
        bad = copy.deepcopy(MAPPING)
        bad["skeleton_assertions"][3]["related_rule_ids"] = ["BAIL-005"]
        self.assertTrue(any("must not cite a rule" in e for e in ic.check_assertions(bad, RULE_IDS, LEVELS)))

    def test_conflict_without_review_flag_is_rejected(self):
        bad = copy.deepcopy(MAPPING)
        for m in bad["mappings"]:
            if m["compatibility_status"] == "conflict_mandatory_vs_conditional":
                m["human_review_required"] = False
                break
        self.assertTrue(ic.check_conflicts_flagged(bad))

    def test_upstream_status_mislabel_is_rejected(self):
        bad = copy.deepcopy(MAPPING)
        bad["mappings"][0]["upstream_status"] = "completed"
        self.assertTrue(ic.check_status_separation(bad))

    def test_manifest_without_sha256_is_rejected(self):
        bad = json.loads(json.dumps(json.loads((ROOT / "integration/skeleton-snapshot/MANIFEST.json").read_text(encoding="utf-8"))))
        bad["files"][0]["sha256"] = "0" * 10
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "integration/skeleton-snapshot"
            p.mkdir(parents=True)
            (p / "MANIFEST.json").write_text(json.dumps(bad), encoding="utf-8")
            self.assertTrue(ic.check_manifest_structure(Path(tmp)))


if __name__ == "__main__":
    unittest.main()
