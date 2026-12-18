> Historical record of the December 15 submission. See the [December 18 revision](../reports/LAW23_REVIEW.md) for current counts and source checks.

# LAW-23 final submission report

Date: 15 December 2026. Project: `reflexlaw-draft-checker`. Deva's repository inspected at branch `main`, commit `0c38b5267c070174eee2f6d07dac52c14ef78b1f` (verified unchanged at the start of this pass).

**Summary:** the rubrics are structurally valid, the source and skeleton work is documented, and all automated tests pass. **Legal verification is not complete.** No rule is marked `confirmed`. This is an academic internship deliverable, not a production legal certification.

## 1. Project overview

A machine-readable rubric set, a schema, validators, a source registry, a skeleton mapping and tests for LAW-23. The checker itself is not implemented (`checker/` is reserved).

## 2. LAW-23 scope

Three document types: Legal Notice (general and payment-recovery notices), Section 138 NI Act complaint, and Regular Bail Application. Anticipatory and default bail are excluded from the bail rubric. Legal Notice rules LN-PAY apply only to payment-recovery notices, not to s.138 demand notices (LN-NI-001 covers those).

## 3. Three document types

| Document type | Rubric | Rules |
| --- | --- | --- |
| Legal Notice | rubrics/legal_notice.json (v1.4.0) | 24 |
| Section 138 NI Act complaint | rubrics/sec138_complaint.json (v1.4.0) | 18 |
| Regular bail application | rubrics/regular_bail.json (v1.5.0) | 20 |

## 4. Rubric file inventory

See section 1 and `LAW23_CHANGELOG.md`. Schema: `schemas/rubric.schema.json`. Validator: `tests/validate_rubrics.py` (unchanged). Tests: `tests/test_rubric_integrity.py`, `tests/test_skeleton_integration.py`, `tests/integration_checks.py`. Summary generator: `tests/make_summary.py`.

## 5. Rule counts (calculated from the files)

| Measure | Value |
| --- | --- |
| Total rules | 62 (unique IDs: 62) |
| Requirement level | mandatory 10, conditional 32, convention 20 (optional 0) |
| Severity | critical 24, major 35, minor 3 |
| Verification status | confirmed 0, provisional 26, to_verify 12, recommendation 24 |

Source: `reports/verification-summary.json`.

## 6. Schema and validation design

- JSON Schema Draft 2020-12. The schema was extended by one status value (`provisional`). Nothing else was weakened; the schema rejects `verified`, unknown severities, missing applicability, non-HTTPS source URLs and malformed IDs (negative tests).
- `tests/validate_rubrics.py` checks schema conformance, unique IDs, document-type matching, and cross-references.
- `tests/validate_references.py` checks the source registry (JSON parse, unique IDs, catalogue and registry cross-references, rule-to-source map, no source marked `verified`, internal links, validator unchanged, rule IDs unchanged from baseline).

## 7. Legal source verification methodology

1. Priority order: India Code, Gazette, Supreme Court, High Courts, RBI, official rules. Secondary sites were used for discovery only.
2. Each source has a registry ID and a status. A status may be `verified` only after the official text is opened and the cited section or paragraph checked. No source has that status.
3. Every access attempt is logged with its result (`references/source-verification-log.md`).
4. Rule statuses: a rule is `confirmed` only with an official-source record. Rules checked only against reproductions are `provisional`.
5. Separate categories recorded in the source notes: statute, judicial interpretation, procedural practice, drafting convention, and recommendation.

## 8. Verification results

| Area | Result |
| --- | --- |
| Official India Code text | Not accessed (robots policy blocked fetch; device proxy returned 403). |
| Official Supreme Court text (*Sanjabij Tari*) | Not accessed; summary only. |
| Official RBI text (RBI/2011-12/251) | Partly visible: search-result text from rbi.org.in shows the bank direction, the reduction to three months for cheques dated on or after 1 April 2012, and effect from 1 April 2012. Not read in full. Status `reproduction_only`. |
| Gazette (MSMED amendment, S.O. 5575(E)) | Not accessed. Commencement dates conflict in secondary sources (13.08.2026, 15.10.2026, 15.12.2026). |
| High Court judgments | Not accessed (one Kerala HC decision described from secondary sources). |
| Rules with official-source confirmation | 0 of 62. |

**Three-month issue (brief section 5B):** The RBI direction states a three-month period for banks (effective 1 April 2012, for instruments dated on or after that date). The statutory s.138 test in the rubric (proviso (a): six months or validity, whichever is earlier) is separate. The Section 138 skeleton presents the three-month figure as a validity rule, so it is recorded as a conflict (SA-001, S138-012) for human review. Neither statement is treated as verified against the official NI Act text.

## 9. Skeleton integration methodology

1. Deva's skeleton JSON (11 files) was copied at commit `0c38b52` into the working project's `integration/skeleton-snapshot/` with SHA-256 checksums. Read-only reference; licence unknown. The JSON files are **excluded from the submission ZIP**; only `MANIFEST.json` and the exclusion README are included.
2. `integration/skeleton-rule-mapping.json` maps each of the 62 rules to skeleton sections, with observed coverage, compatibility status, evidence, requested upstream changes, and a human-review flag.
3. Required skeleton sections (128) were checked for rule coverage. 95 are covered. 33 are listed as exceptions (26 formal drafting elements; 7 substantive items with no rule, not added).
4. Twelve mandatory skeleton assertions were classified (conflicts with a rule, no rubric rule, or unsupported mandatory averment).

A skeleton `required` field does not establish legal compulsion, and was not treated as one.

## 10. Compatibility findings

Compatibility status across the 62 rules: compatible 28; partial 14; conflicts (skeleton universal, rule conditional or disputed) 8; no skeleton section 6; no skeleton variant 6.

Principal findings (details in `integration/SKELETON_COMPATIBILITY_REPORT.md`):

- Section 138: the three-month averment (paragraph 3) conflicts with the statutory test (S138-004). The verification affidavit is required universally, but S138-010 makes the s.145 affidavit conditional. No BNSS s.223, synopsis or s.478 check exists.
- Regular bail: the s.480(3) undertakings are required in every application (BAIL-010 is conditional). "No recovery remains" and "no likelihood of absconding" are mandatory averments with no rule or case-specific support. No s.478 bailable route, no s.531 transition check, no BNS s.65 or s.70(2) variant.
- Legal notice: fixed 15-day and 30-day compliance periods in most skeletons (LN-GEN-006 is conditional). Universal interest in demand sections (LN-PAY-003). No CPC s.80 variant, no IBC or MSMED variant. The Bar Council enrolment averment appears in all nine skeletons, with no rule.

Pending upstream changes requested from Deva: 33 items (listed in the mapping file).

## 11. Technical tests and actual results

Run on 15 December 2026 with the scratch virtual environment (jsonschema 4.26.0, the version in `requirements-dev.txt`):

| Command | Result |
| --- | --- |
| `python -I tests/validate_rubrics.py` (venv) | `3 files, 62 rules, 0 errors`, exit 0 |
| `python3 -I tests/validate_rubrics.py` (system python3, jsonschema 3.2) | ImportError (no Draft202012Validator), exit 1 |
| `python3 -I tests/validate_references.py` | `validate_references: 0 errors`, exit 0 |
| `python -I -m unittest discover -s tests -p 'test_*.py'` (fresh venv, submission package) | Ran 41 tests: 39 OK, 2 skipped (both need the excluded skeleton snapshot), exit 0. Negative tests: 15 included, all pass. |
| JSON parse of all project JSON files | 26 files parsed OK |
| Backup checksums | pre-restructure: 10 OK, 0 failed; pre-master: 30 OK, 0 failed |

Not run: a virtual environment created inside the project (`.venv`). The steps in the README were not run as written on a clean machine; the scratch environment used the same jsonschema version.

## 12. Known limitations

- No official primary source has been read in full.
- 26 rules were reclassified from `confirmed` to `provisional` because their support was reproduction-level. This may be reversed only with official text.
- The S138-012 RBI direction is partly visible only in search results.
- The skeleton snapshot is excluded from the submission package because its licence is unknown. Two checks that need it are skipped in the package and run only in the working project.
- The checker is not implemented.
- No advocate review has taken place.
- No git repository exists on the device. The "diff" was produced against the pre-master backup (see changelog section H).

## 13. Advocate-review items

- Section 138: statutory presentment test and the RBI bank direction (S138-004, S138-012).
- Section 138: BNSS s.223(1) and NI Act s.145; Sanjabij Tari directions (S138-015, S138-016, S138-018).
- Section 138: presumption and s.143A ceiling (S138-014, SA-003).
- Bail: classification and provision selection (BAIL-003, BAIL-014, BAIL-020).
- Bail: s.480(3) scope (BAIL-010); s.483(1) and s.483(2) provisos and informant absence (BAIL-007, BAIL-017, BAIL-018).
- Bail: s.479 calculation and s.531 transition (BAIL-016, BAIL-019).
- Legal notice: CPC s.80 (LN-CPC-001 to 003); IBC s.8 and forms (LN-CTX-002); MSMED amendment and commencement (LN-CTX-003); TPA s.106 and State rent law (LN-CTX-001).
- Legal notice: Bar Council enrolment averment (SA-010), interest and compliance periods (LN-GEN-006, LN-PAY-003).
- Limitation check LN-GEN-009.

## 14. Unresolved issues

1. Official text of the statutes and judgments listed above.
2. Commencement of the MSMED amendment.
3. Whether the three-month statement in the skeleton is intended as a statutory test.
4. Licence for Deva's repository.
5. Whether the s.486 BNSS and s.395 BNSS references in the skeletons are intended.

## 15. Final submission readiness assessment

| Deliverable | Status | Evidence |
| --- | --- | --- |
| Project inventory and backup | COMPLETE | Backup `pre-master-2026-12-15_1427` (30 files, checksums OK); baseline in `reports/LAW23_BASELINE_REPORT.md`. |
| Deva repository inspection | COMPLETE WITH DOCUMENTED LIMITATIONS | Commit SHA verified; skeleton snapshot kept locally but EXCLUDED from the submission package (no licence found); PDFs not opened; Git LFS objects not fetched. |
| Legal source verification | NOT VERIFIED | No official primary source opened in full (see section 8). |
| Rubric corrections | COMPLETE WITH DOCUMENTED LIMITATIONS | Statuses reclassified (26), versions bumped, S138-012 note updated; no legal text or rule IDs changed (`LAW23_CHANGELOG.md`). |
| Skeleton integration layer | COMPLETE WITH DOCUMENTED LIMITATIONS | Mapping for 62 rules with its own section index; 33 upstream changes pending Deva (not made); snapshot excluded from the package (licence unknown). |
| Repository organisation | COMPLETE | Structure per brief; reports in `reports/`; README rewritten. |
| Technical QA and tests | COMPLETE | 41 tests: 39 OK, 2 skipped (snapshot excluded); validators pass in a fresh venv; system python3 fails (documented). |
| Final reports and checklist | COMPLETE | This report and `LAW23_SUBMISSION_CHECKLIST.md`. |
| Legal certification | BLOCKED | Requires official-source verification and advocate review. |

**Submission readiness:** ready as an academic internship deliverable, with the limitations above stated. Not ready for production use, and not legally verified.
