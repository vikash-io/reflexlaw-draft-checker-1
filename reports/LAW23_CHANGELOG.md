# LAW-23 changelog (master pass, 15 December 2026)

Baseline: `audit_backups/pre-master-2026-12-15_1427/` (working project only; not in the submission ZIP). Rule IDs: **unchanged** (62). Legal content (descriptions, applicability, statutory references, guidance, requirement levels, severities): **unchanged**, except the evidence note on S138-012. The validator `tests/validate_rubrics.py` is unchanged.

## A. Schema

| Item | Previous | New | Reason | Evidence | Advocate review still necessary |
| --- | --- | --- | --- | --- | --- |
| `verification_status` enum | `confirmed`, `to_verify`, `recommendation` | `confirmed`, `provisional`, `to_verify`, `recommendation` | Separates rules checked against an official source from rules checked only against reproductions (brief rule A and B). | Official sources not accessed (`references/source-verification-log.md`). | n/a (schema) |
| Description of `verification_status` | Mixed definition of `confirmed` and `provisional` | `confirmed` = official primary source recorded; `provisional` = reproduced or secondary text, or no primary check | Clarifies the distinction. | As above. | n/a |

## B. Rubric versions

| File | Previous | New | Reason |
| --- | --- | --- | --- |
| rubrics/legal_notice.json | 1.3.0 | 1.4.0 | Status reclassification |
| rubrics/sec138_complaint.json | 1.3.0 | 1.4.0 | Status reclassification; S138-012 evidence note |
| rubrics/regular_bail.json | 1.4.0 | 1.5.0 | Status reclassification |

## C. Verification-status changes (26 rules: `confirmed` to `provisional`)

Reason for all rows: no official primary source was opened for these rules. The brief requires that a rule not be marked confirmed without a primary source. Each rule stays provisional until an official text is checked and recorded. Advocate review is still necessary for every row.

| Rule ID | Previous | New |
| --- | --- | --- |
| LN-CPC-001 | confirmed | provisional |
| LN-CPC-002 | confirmed | provisional |
| LN-CPC-003 | confirmed | provisional |
| LN-PAY-003 | confirmed | provisional |
| LN-NI-001 | confirmed | provisional |
| LN-CTX-002 | confirmed | provisional |
| LN-CTX-004 | confirmed | provisional |
| S138-001 | confirmed | provisional |
| S138-003 | confirmed | provisional |
| S138-004 | confirmed | provisional |
| S138-005 | confirmed | provisional |
| S138-006 | confirmed | provisional |
| S138-007 | confirmed | provisional |
| S138-008 | confirmed | provisional |
| S138-010 | confirmed | provisional |
| S138-011 | confirmed | provisional |
| S138-013 | confirmed | provisional |
| S138-014 | confirmed | provisional |
| BAIL-003 | confirmed | provisional |
| BAIL-011 | confirmed | provisional |
| BAIL-012 | confirmed | provisional |
| BAIL-014 | confirmed | provisional |
| BAIL-015 | confirmed | provisional |
| BAIL-018 | confirmed | provisional |
| BAIL-019 | confirmed | provisional |
| BAIL-020 | confirmed | provisional |

Resulting counts: provisional 26; confirmed 0; to_verify 12; recommendation 24.

## D. S138-012 evidence note (status unchanged: `to_verify`)

| Field | Previous | New | Reason | Evidence | Advocate review |
| --- | --- | --- | --- | --- | --- |
| statutory_source.section (S138-012) | "paragraph 2 as retrieved … operative text not yet confirmed" | Adds: search-result reproduction from rbi.org.in (15 December 2026) shows that the direction is addressed to banks, reduces the presentment period to three months for instruments dated on or after 1 April 2012, and does not itself state the s.138 proviso (a) test; not read in full | The official RBI text is now partly visible. The bank direction must be kept separate from the statutory test. | rbi.org.in notification pages (search result, RBI/2011-12/251). | Yes |

## E. Derived files (not rules)

| File | Change | Reason |
| --- | --- | --- |
| references/rule-source-map.json | `rubric_label_copied_for_reference` changed from confirmed to provisional (26 rules) | Keeps the copy consistent with the rubrics. |
| references/references.json, references/statutory-sources.json, corpus/sources-json/sec-138-ni-act-complaint.json | RBI-DIR-2011-251 status summary_only to reproduction_only, with note | New evidence from rbi.org.in search results. |
| references/source-verification-log.md | Appended the RBI and India Code access results | Access log. |
| tests/validate_references.py | Compares the validator and rule IDs with the baseline (not rubric bytes) | Rubric content now changes intentionally. |
| skeletons/README.md and skeleton subfolder READMEs | Link to `reports/SKELETON_COMPARISON_REPORT.md` | Report moved to reports/. |

## F. Files moved

| From | To | Reason |
| --- | --- | --- |
| LAW23_AUDIT_REPORT.md | reports/LAW23_AUDIT_REPORT.md | Organisation (brief phase six). |
| LEGAL_VERIFICATION_REGISTER.md | reports/ | As above. |
| LEGAL_DISCREPANCY_REPORT.md | reports/ | As above. |
| SKELETON_COMPARISON_REPORT.md | reports/ | As above. |

## G. Files added

integration/skeleton-rule-mapping.json; integration/SKELETON_COMPATIBILITY_REPORT.md; integration/skeleton-snapshot/ (MANIFEST.json and README.md in the package; the 11 JSON files are kept in the working project only and excluded from the submission because the licence is unknown); tests/test_rubric_integrity.py; tests/test_skeleton_integration.py; tests/integration_checks.py; tests/make_summary.py; requirements-dev.txt; .gitignore; reports/LAW23_BASELINE_REPORT.md; reports/LAW23_CHANGELOG.md; reports/LAW23_FINAL_SUBMISSION_REPORT.md; reports/LAW23_SUBMISSION_CHECKLIST.md; reports/verification-summary.json; audit_backups/pre-master-2026-12-15_1427/.

## H. Not changed

Rule IDs; rule descriptions; statutory references; applicability conditions; requirement levels; severities; the validator; the schema's other constraints; Deva's repository (not modified).
