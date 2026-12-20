"""Offline regressions for the local LAW-23 mappings and source audit."""
from collections import Counter
import json
from pathlib import Path
import unittest
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


DATA = read("integration/skeleton-rule-mapping.json")
INDEX = DATA["skeleton_sections_index"]["sections"]
MAP = {row["rule_id"]: row for row in DATA["mappings"]}
REVIEW = DATA["section_review"]
RULES = {r["id"]: r for f in (ROOT / "rubrics").glob("*.json")
         for r in read(f)["rubric"]}
LINKS = {r["rule_id"]: r for r in read("references/rule-source-map.json")["rules"]}
DETAILS = {r["id"]: r for r in read("references/statutory-sources.json")["sources"]
           + read("references/case-law-sources.json")["cases"]}


class SectionReview(unittest.TestCase):
    def test_partition_required_sections(self):
        covered = set()
        for row in MAP.values():
            self.assertEqual(len(row["covered_sections"]), len(set(row["covered_sections"])))
            for ref in row["covered_sections"]:
                self.assertIn(ref, INDEX)
                self.assertIn(ref.split("#")[0], row["skeleton_files"])
                if INDEX[ref]:
                    covered.add(ref)
        required = {key for key, value in INDEX.items() if value}
        self.assertEqual((len(required), len(covered)), (128, 126))
        exceptions = DATA["required_section_exceptions"]
        self.assertEqual(required - covered, {row["section"] for row in exceptions})
        self.assertEqual(len(exceptions), 2)

    def test_every_old_gap_has_one_decision(self):
        self.assertEqual(len(REVIEW), 18)
        self.assertEqual(len({row["section"] for row in REVIEW}), 18)
        self.assertEqual(Counter(tuple(r["rule_ids"]) for r in REVIEW),
                         {("LN-GEN-001",): 9, ("LN-GEN-002",): 6, ("S138-003",): 1, (): 2})
        for row in REVIEW:
            ref = row["section"]
            self.assertTrue(INDEX[ref])
            self.assertFalse(row["additional_score"])
            self.assertTrue(row["review"].strip())
            actual = {rid for rid, r in MAP.items() if ref in r["covered_sections"]}
            self.assertEqual(actual, set(row["rule_ids"]))
            key = ref.split("#")[1]
            if "instruction_opening" in key:
                self.assertEqual(actual, {"LN-GEN-001"})
            elif key.startswith("para_9_"):
                self.assertEqual(actual, {"S138-003"})
            elif key not in {"salutation", "para_7_office_record"}:
                self.assertEqual(actual, {"LN-GEN-002"})

    def test_template_conventions_are_unscored(self):
        for row in DATA["required_section_exceptions"]:
            self.assertIn(row["section"].split("#")[1], {"salutation", "para_7_office_record"})
            self.assertEqual(row["review_mode"], "template_only")
            self.assertFalse(row["scored"])

    def test_presumptions_are_distinct_from_duplicate_filings(self):
        self.assertIn("rebuttable", RULES["S138-003"]["validation_guidance"])
        self.assertIn("duplicate", RULES["S138-016"]["validation_guidance"])
        self.assertEqual(MAP["S138-016"]["observed_coverage"], "absent")
        self.assertTrue(MAP["S138-016"]["required_upstream_change"])
        self.assertIn("142A(2)", RULES["S138-008"]["validation_guidance"])
        self.assertIn("STAT-NI-1881-S142A", LINKS["S138-008"]["primary_source_ids"])
        self.assertIn("STAT-NI-1881-S118-S139", LINKS["S138-003"]["primary_source_ids"])


class SourceReview(unittest.TestCase):
    def test_source_links_are_consistent(self):
        for rid, row in LINKS.items():
            expected = row["primary_source_ids"] + row["textual_source_ids"]
            self.assertCountEqual(MAP[rid]["source_ids"], expected)
        registry = read("references/references.json")
        self.assertEqual(len(registry["sources"]), registry["counts"]["total"])
        counts = Counter(row["source_type"] for row in registry["sources"])
        for kind, count in counts.items():
            self.assertEqual(count, registry["counts"][kind])

    def test_all_sourced_rules_have_current_evidence(self):
        log = (ROOT / "references/source-verification-log.md").read_text().split("## Earlier checks")[0]
        confirmed = {i for i, r in RULES.items() if r["verification_status"] == "confirmed"}
        self.assertEqual(len(confirmed), 38)
        self.assertEqual(confirmed, {i for i, r in RULES.items() if r["statutory_source"]})
        seen = {}
        for rid in confirmed:
            self.assertEqual(log.count("### " + rid + "\n"), 1)
            part = log.split("### " + rid + "\n")[1].split("\n### ")[0]
            for sid in LINKS[rid]["primary_source_ids"]:
                record = DETAILS[sid]
                self.assertEqual(record["last_checked_date"], "2026-12-20")
                self.assertIn(rid, record["applicable_rubric_rule_ids"])
                evidence = record["review_evidence"]
                seen[sid] = evidence["access"]
                self.assertTrue(evidence["urls"])
                for url in evidence["urls"]:
                    self.assertTrue(url.startswith("https://"))
                    self.assertIn(url, part)
                if evidence["access"] == "official_document":
                    self.assertRegex(evidence["sha256"], r"^[0-9a-f]{64}$")
                else:
                    self.assertNotIn("sha256", evidence)
        self.assertEqual(Counter(seen.values()), {"official_document": 34})

    def test_custody_exception_survives_savings_rule(self):
        self.assertIn("BAIL-019", RULES["BAIL-016"]["validation_guidance"])
        self.assertIn("before 1 July 2024", RULES["BAIL-019"]["validation_guidance"])
        self.assertIn("CASE-SC-2024-PRISONS-479", LINKS["BAIL-019"]["primary_source_ids"])
        self.assertIn("NOTIF-BNSS-SO-848E", LINKS["BAIL-016"]["primary_source_ids"])

    def test_official_links_and_page_targets(self):
        allowed = {"indiacode.gov.in", "api.sci.gov.in", "www.sci.gov.in",
                   "www.rbi.org.in", "ibbi.gov.in", "egazette.gov.in"}
        for rid, rule in RULES.items():
            source = rule.get("statutory_source")
            if not source:
                continue
            with self.subTest(rule=rid):
                ids = LINKS[rid]["primary_source_ids"]
                self.assertIn(source["url"], DETAILS[ids[0]]["review_evidence"]["urls"])
                for sid in ids:
                    record = DETAILS[sid]
                    evidence = record["review_evidence"]
                    self.assertEqual(record.get("official_source_url", record.get("official_judgment_url")),
                                     evidence["urls"][0])
                    for item in [evidence] + ([evidence["supplement"]] if "supplement" in evidence else []):
                        self.assertRegex(item["sha256"], r"^[a-f0-9]{64}$")
                        for url in item["urls"]:
                            parts = urlsplit(url)
                            self.assertEqual(parts.scheme, "https")
                            self.assertIn(parts.hostname, allowed)
                            if parts.hostname == "indiacode.gov.in":
                                self.assertRegex(parts.path, r"^/server/api/core/bitstreams/[a-f0-9-]{36}/content$")
                            if sid != "RBI-KYC-DIR-2025-REPORTED":
                                self.assertRegex(parts.fragment, r"^page=[1-9][0-9]*$")

    def test_official_pages_for_reviewed_rules(self):
        expected = {
            "LN-CPC-001 LN-CPC-002": 61, "LN-CPC-003": 62, "LN-PAY-003": 4,
            "LN-CTX-001": 38, "LN-CTX-002": 27, "LN-CTX-003": 11, "LN-CTX-004": 17,
            "LN-NI-001 S138-003 S138-004 S138-005 S138-006 S138-011 S138-013": 28,
            "S138-001 S138-007 S138-008": 29, "S138-009 S138-010": 31, "S138-012": 1,
            "S138-014": 30, "S138-015": 88, "S138-016": 13, "S138-018": 12,
            "BAIL-003 BAIL-014 BAIL-019 BAIL-020": 161, "BAIL-006 BAIL-010 BAIL-015": 162,
            "BAIL-007 BAIL-011 BAIL-012 BAIL-017 BAIL-018": 164, "BAIL-016": 174,
        }
        pages = {rid: n for group, n in expected.items() for rid in group.split()}
        self.assertEqual(set(pages), {rid for rid, rule in RULES.items() if rule["statutory_source"]})
        for rid, page in pages.items():
            self.assertEqual(urlsplit(RULES[rid]["statutory_source"]["url"]).fragment, f"page={page}", rid)
        for rid in ("BAIL-017", "BAIL-018"):
            self.assertIn("STAT-BNS-2023-S65-S70-2", LINKS[rid]["primary_source_ids"])

    def test_catalogues_match_current_primary_records(self):
        for name, kind in (("legal-notice", "legal_notice"),
                           ("sec-138-ni-act-complaint", "sec138_complaint"),
                           ("regular-bail-application", "regular_bail")):
            catalogue = read(f"corpus/sources-json/{name}.json")
            records = {e["source_id"]: e for e in catalogue["sources"]}
            self.assertEqual(len(records), len(catalogue["sources"]))
            self.assertEqual(len(records), catalogue["counts"]["total"])
            for rid, link in LINKS.items():
                if link["document_type"] != kind:
                    continue
                for sid in link["primary_source_ids"]:
                    entry = records[sid]
                    self.assertIn(rid, entry["applicable_rubric_rule_ids"])
                    self.assertEqual(entry["verification_status"], "official_excerpt")
                    evidence = DETAILS[sid]["review_evidence"]
                    self.assertEqual([entry["source_url"]] + (entry["additional_urls"] or []),
                                     evidence["urls"] + evidence.get("supplement", {}).get("urls", []))
