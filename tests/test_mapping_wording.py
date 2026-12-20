"""Pin semantic distinctions to Deva's data without vendoring the templates."""
import json
from pathlib import Path
import re
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import integration_checks as ic
import mapping_report as report

DATA = json.loads(report.MAPPING.read_bytes())
ROWS = {r["rule_id"]: r for r in DATA["mappings"]}
NOTES = {a["id"]: a for a in DATA["skeleton_assertions"]}
PERIODS = ROWS["LN-GEN-006"]["periods_by_variant"]


class MappingContract(unittest.TestCase):
    def test_derived_counts_and_report(self):
        self.assertEqual(DATA["summary"], report.summary(DATA))
        self.assertEqual(report.REPORT.read_text(encoding="utf-8"), report.render(DATA))
        self.assertEqual(sum(DATA["summary"]["compatibility_counts"].values()), 71)
        self.assertEqual(DATA["summary"]["required_sections_covered"], 126)
        self.assertEqual(DATA["upstream_changes_requested"], [
            dict(rule_id=r["rule_id"], document_type=r["document_type"],
                 change_requested=r["required_upstream_change"], status=r["upstream_status"])
            for r in ROWS.values() if r["required_upstream_change"]
        ])

    def test_filing_links_cannot_substitute_for_body_sections(self):
        files = DATA["accompanying_filings_index"]
        body = DATA["skeleton_sections_index"]["sections"]
        self.assertTrue(set(files).isdisjoint(body))
        for r in ROWS.values():
            for source in r.get("covered_filings", []):
                self.assertIn(source, files)
                self.assertIn(source.split("#")[0], r["skeleton_files"])
        for a in NOTES.values():
            self.assertNotEqual("skeleton_section" in a, "skeleton_filing" in a)
            if "skeleton_filing" in a:
                self.assertIn(a["skeleton_filing"], files)
            else:
                self.assertIn(a["skeleton_section"], body)
        self.assertEqual(NOTES["SA-002"]["related_rule_ids"], ["S138-010"])
        self.assertEqual(NOTES["SA-011"]["classification"], "compatible")
        self.assertEqual(NOTES["SA-008"]["classification"], "partial")

    def test_ratings_and_recommendations(self):
        expected = {
            "LN-GEN-006": "partial", "LN-FMT-002": "compatible",
            "LN-PAY-003": "conflict_mandatory_vs_conditional", "LN-CTX-001": "compatible",
            "S138-010": "conflict_mandatory_vs_conditional", "S138-017": "compatible",
            "S138-018": "missing_rule_coverage_in_skeleton", "BAIL-016": "partial",
        }
        for key, rating in expected.items():
            row = ROWS[key]
            self.assertEqual(row["compatibility_status"], rating, key)
            self.assertEqual(bool(row["required_upstream_change"]), rating != "compatible", key)
        for rid in ("S138-010", "S138-017", "S138-018"):
            self.assertFalse(ROWS[rid]["covered_sections"])
        self.assertEqual(ROWS["S138-018"]["observed_coverage"], "absent")
        self.assertEqual(ROWS["BAIL-016"]["observed_coverage"], "partial")
        self.assertEqual(len(PERIODS), 9)

    def test_retired_claims_cannot_return_in_notes_or_requests(self):
        prose = json.dumps(DATA).lower()
        for phrase in ("every skeleton with a demand requires a fixed",
                       "period is fixed", "fixed compliance periods", "salary, property, tenant",
                       "fixed 15-day termination", "without conditioning the period on lease type",
                       "the accused's contact details are requested in the demand",
                       "crpc sections only in its statute list",
                       "verification affidavit corresponds to the complaint paragraphs"):
            self.assertFalse(phrase in prose, phrase)


@unittest.skipUnless(ic.snapshot_present(), "Set DEVA_DRAFTING_ROOT to the pinned checkout")
class TemplateWording(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        manifest = json.loads((ic.ROOT / ic.SNAPSHOT / "MANIFEST.json").read_bytes())
        if manifest["commit_sha"] != DATA["skeleton_commit_sha"]:
            raise AssertionError("Mapping and manifest revisions differ")
        cls.docs = {}
        cls.sections = {}
        cls.filings = {}
        for entry in manifest["files"]:
            path = entry["path"]
            if Path(path).relative_to(ic.SNAPSHOT).as_posix() != entry["upstream_path"]:
                raise AssertionError(path)
            doc = json.loads(ic.template_path(path).read_bytes())
            cls.docs[Path(path).stem] = doc
            for field, index in (("ordered_sections", cls.sections),
                                 ("accompanying_filings", cls.filings)):
                for row in doc.get(field, []):
                    key = path + "#" + row["id"]
                    if key in index:
                        raise AssertionError("Duplicate template ID " + key)
                    index[key] = row

    def test_exact_inventory_and_both_indexes(self):
        root = ic.template_root()
        self.assertEqual({f.relative_to(root).as_posix() for f in (root / "skeletons").rglob("*.json")},
                         {k.split("#")[0].split(ic.SNAPSHOT + "/")[1] for k in self.sections})
        self.assertEqual(ic.check_manifest_checksums(), [])
        self.assertEqual({k: s["required"] for k, s in self.sections.items()},
                         DATA["skeleton_sections_index"]["sections"])
        self.assertEqual({k: s["required"] for k, s in self.filings.items()},
                         DATA["accompanying_filings_index"])

    def test_notice_periods_by_variant(self):
        expected = {
            "general": ("variable", None, r"within \[N\] days"),
            "breach_of_contract": ("typical", 15, "typically 15 days"),
            "consumer_complaint": ("typical", 30, "typically 30 days"),
            "money_recovery": ("typical", 15, "typically 15 days"),
            "property_dispute": ("example", 15, r"e\.g\., 15 days"),
            "defamation": ("specified", 15, r"Compliance period \(15 days"),
            "salary_non_payment": ("specified", 15, r"Compliance timeframe \(15 days"),
            "cheque_bounce": ("statutory_demand", 15, r"Strict statutory.*15 .*receipt"),
            "tenant_eviction": ("lease_expiry", None, "expiry of the notice period"),
        }
        self.assertEqual(set(PERIODS), set(expected))
        for variant, (kind, days, pattern) in expected.items():
            with self.subTest(variant=variant):
                item = PERIODS[variant]
                self.assertEqual((item["kind"], item.get("days")), (kind, days))
                source = item["section"]
                self.assertTrue(source.split("#")[0].endswith("/legal_notice_" + variant + ".json"))
                for rid in ("LN-GEN-006", "LN-FMT-002"):
                    self.assertIn(source, ROWS[rid]["covered_sections"])
                row = self.sections[source]
                self.assertTrue(row["required"])
                self.assertRegex(" ".join(row["must_contain"] + row["mandatory_averments"]), pattern)

    def test_interest_requires_financial_context(self):
        pay = ROWS["LN-PAY-003"]
        patterns = {"money_recovery": "Interest rate.*start date",
                    "salary_non_payment": "plus interest.*due dates",
                    "tenant_eviction": "arrears.*interest"}
        self.assertEqual(set(pay.get("interest_by_variant", {})), set(patterns))
        for name, pattern in patterns.items():
            ref = pay["interest_by_variant"][name]
            self.assertIn(ref, pay["covered_sections"])
            self.assertIn("legal_notice_" + name + ".json#", ref)
            self.assertRegex(" ".join(self.sections[ref]["must_contain"]), pattern)
        for name, pattern in (("property_dispute", "third-party interest or encumbrance"),
                              ("cheque_bounce", "optional bank charges/interest")):
            ref = PERIODS[name]["section"]
            self.assertIn(pattern, " ".join(self.sections[ref]["must_contain"]))
            self.assertNotIn(ref, pay["covered_sections"])

    def test_tenancy_period_depends_on_terms(self):
        key = PERIODS["tenant_eviction"]["period_source"]
        self.assertIn(key, ROWS["LN-CTX-001"]["covered_sections"])
        row = self.sections[key]
        self.assertRegex(" ".join(row["must_contain"]),
                         "15 days.*month-to-month.*6 months.*agricultural/manufacturing.*agreement/State")
        self.assertIn("from receipt", " ".join(row["mandatory_averments"]))

    def test_evidence_filing_is_separate_from_verification(self):
        ref = NOTES["SA-002"]["skeleton_filing"]
        self.assertTrue(ref.endswith("#evidence_affidavit_sec_145"))
        evidence = self.filings[ref]
        self.assertTrue(evidence["required"])
        self.assertIn("145", evidence["title"])
        self.assertRegex(" ".join(evidence["must_contain"]), "Sworn.*mirroring complaint facts.*documents")
        for rid in ("S138-010", "S138-017"):
            self.assertEqual(ROWS[rid]["covered_filings"], [ref])
        verification, = ROWS["S138-022"]["covered_sections"]
        self.assertTrue(verification.endswith("#verification_affidavit"))
        self.assertIn("Verification clause", " ".join(self.sections[verification]["must_contain"]))

    def test_dispatch_does_not_supply_contact_details(self):
        complaint = self.docs["sec_138_ni_act_complaint"]
        seen = []
        for row in complaint["ordered_sections"] + complaint["accompanying_filings"]:
            for key, value in row.items():
                if re.search(r"e[-_ ]?mail|mobile|whatsapp|contact|messaging|phone", str(value), re.I):
                    seen.append((row["id"], key))
                    self.assertRegex(str(value), "Mode of dispatch.*Email")
        self.assertEqual(seen, [("para_4_statutory_demand_notice", "must_contain")])
        self.assertFalse(ROWS["S138-018"]["covered_sections"])
        self.assertFalse(ROWS["S138-018"].get("covered_filings"))

    def test_transition_is_mentioned_but_no_pending_proceeding_test(self):
        row = ROWS["BAIL-016"]
        self.assertEqual(len(row["covered_sections"]), 1)
        self.assertEqual(len(row.get("covered_filings", [])), 1)
        heading, = row["covered_sections"]
        form, = row["covered_filings"]
        self.assertTrue(heading.endswith("#application_heading_and_opening"))
        self.assertTrue(form.endswith("#registry_bail_proforma"))
        self.assertRegex(" ".join(self.sections[heading]["must_contain"]), "CrPC.*pre-July 2024")
        self.assertRegex(" ".join(self.filings[form]["must_contain"]), "480 or 483 BNSS / 437 or 439 CrPC")
        text = json.dumps(self.docs["regular_bail_application"]).lower()
        self.assertNotRegex(text, r"\b531\b|pending immediately before|pending at commencement")

    def test_full_mapping_against_template_families(self):
        rules = {item["id"]: item for path in (ic.ROOT / "rubrics").glob("*.json")
                 for item in json.loads(path.read_bytes())["rubric"]}
        self.assertEqual(set(rules), set(ROWS))
        families = {"legal_notice": "legal_notice_", "sec138_complaint": "sec_138_",
                    "regular_bail": "regular_bail_"}
        for key, row in ROWS.items():
            with self.subTest(rule=key):
                for field in ("severity", "requirement_level", "verification_status"):
                    self.assertEqual(row["rule_" + field], rules[key][field])
                for path in row["skeleton_files"]:
                    self.assertIn(Path(path).stem, self.docs)
                    self.assertTrue(Path(path).stem.startswith(families[row["document_type"]]))
                for field, index in (("covered_sections", self.sections),
                                     ("covered_filings", self.filings)):
                    for ref in row.get(field, []):
                        self.assertIn(ref.split("#")[0], row["skeleton_files"])
                        self.assertTrue(index[ref]["must_contain"])
                linked = bool(row["covered_sections"] or row.get("covered_filings"))
                self.assertEqual(linked, row["observed_coverage"] in {"present", "partial", "conflict"})

    def test_compensation_clause_and_statute_list(self):
        source, = ROWS["S138-014"]["covered_sections"]
        self.assertTrue(source.endswith("#prayer"))
        self.assertIn(source, ROWS["S138-020"]["covered_sections"])
        prayer = self.sections[source]
        self.assertTrue(prayer["required"])
        self.assertFalse(prayer.get("condition"))
        clause, = [s for s in prayer["must_contain"] if s.startswith("(c)")]
        self.assertRegex(clause, r"395 BNSS.*357 CrPC.*interim compensation up to 20% u/s 143A")
        statutes = self.docs["sec_138_ni_act_complaint"]["applicable_statutes"]
        self.assertTrue(any("395" in statute for statute in statutes))
        note = NOTES["SA-012"]
        self.assertEqual(note["skeleton_section"], source)
        self.assertEqual(note["classification"], "no_rubric_rule")
        self.assertEqual(note["related_rule_ids"], [])
        self.assertIn("prayer clause (c)", note["assertion"])
        row = ROWS["S138-014"]
        self.assertEqual(row["rule_requirement_level"], "conditional")
        self.assertEqual(row["compatibility_status"], "conflict_mandatory_vs_conditional")
        self.assertIn("20%", row["evidence"])
        self.assertIn("only when sought", row["required_upstream_change"])

    def test_venue_distinct_from_same_cheque_declaration(self):
        venue = ROWS["S138-008"]
        ref, = venue["covered_sections"]
        self.assertTrue(ref.endswith("#para_7_territorial_jurisdiction"))
        wording = " ".join(self.sections[ref]["must_contain"])
        self.assertRegex(wording, r"delivered for collection through an account.*142\(2\)\(a\)")
        self.assertRegex(wording, r"drawee bank branch.*142\(2\)\(b\)")
        declaration = self.sections[NOTES["SA-003"]["skeleton_section"]]
        self.assertIn("same cheque", " ".join(declaration["must_contain"]))
        self.assertNotRegex(json.dumps(self.docs["sec_138_ni_act_complaint"]), r"(?i)142A|same drawer")
        self.assertEqual(venue["compatibility_status"], "partial")
        self.assertTrue(venue["human_review_required"])
        self.assertIn("142A(2)", venue["evidence"])
        for term in ("account branch", "earlier complaint", "court", "pending status"):
            self.assertIn(term, venue["required_upstream_change"])

    def test_payment_scope_and_repayment_instructions(self):
        for key, row in ROWS.items():
            if key.startswith("LN-PAY-"):
                self.assertFalse(any("cheque_bounce" in ref for ref in row["skeleton_files"]))
        money = self.docs["legal_notice_money_recovery"]["ordered_sections"]
        self.assertIn("mode of payment", " ".join(money[5]["must_contain"]))
        self.assertNotIn("mode of payment", " ".join(money[8]["must_contain"]))
        salary = self.sections[PERIODS["salary_non_payment"]["section"]]
        self.assertRegex(" ".join(salary["must_contain"]), "Mode of payment.*RTGS")
        self.assertEqual(ROWS["LN-PAY-004"]["observed_coverage"], "partial")
        self.assertEqual(ROWS["LN-GEN-009"]["observed_coverage"], "partial")
        self.assertEqual(len(ROWS["LN-GEN-005"]["covered_sections"]), 9 * 5)

    def test_filing_formalities_and_specific_bail_prompts(self):
        for key in ("S138-021", "BAIL-023"):
            ref, = ROWS[key]["covered_sections"]
            self.assertRegex(" ".join(self.sections[ref]["must_contain"]),
                             "Place and Date.*Signature.*Advocate")
            self.assertEqual(ROWS[key]["observed_coverage"], "present")
        for key in ("S138-022", "BAIL-024"):
            ref, = ROWS[key]["covered_sections"]
            self.assertTrue(self.sections[ref]["required"])
            self.assertEqual(ROWS[key]["rule_requirement_level"], "conditional")
            self.assertEqual(ROWS[key]["observed_coverage"], "conflict")
        bail = json.dumps(self.docs["regular_bail_application"]).lower()
        self.assertIn("483", bail)
        self.assertNotIn("informant", bail)
        self.assertEqual(ROWS["BAIL-018"]["observed_coverage"], "absent")
        for key in ("BAIL-004", "BAIL-009", "BAIL-013", "S138-011", "S138-013"):
            self.assertEqual(ROWS[key]["observed_coverage"], "partial")

    def test_notice_sequence_by_variant_and_optional_sender(self):
        sequence = ROWS["LN-GEN-005"]["covered_sections"]
        for variant, period in PERIODS.items():
            with self.subTest(variant=variant):
                path = period["section"].split("#")[0]
                links = [ref for ref in sequence if ref.startswith(path + "#")]
                self.assertEqual(len(links), 5)
                orders = [self.sections[ref]["order"] for ref in links]
                self.assertEqual(orders, sorted(set(orders)))
                for position, rule in enumerate(("LN-GEN-001", "LN-GEN-002", "LN-GEN-004", "LN-GEN-003")):
                    self.assertIn(links[position], ROWS[rule]["covered_sections"])
                self.assertIn("consequences", links[-1])
        sender, = [ref for ref in ROWS["LN-GEN-001"]["covered_sections"] if ref.endswith("#sender_block")]
        self.assertFalse(self.sections[sender]["required"])
        self.assertIn("postal address", " ".join(self.sections[sender]["must_contain"]))
