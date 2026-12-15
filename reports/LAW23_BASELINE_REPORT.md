# LAW-23 baseline report (before the master-pass changes)

Captured 15 December 2026 from `audit_backups/pre-master-2026-12-15_1427/` (copy of the project before this pass). Counts were recalculated from the files.

## 1. File inventory (before this pass)

| Area | Files |
| --- | --- |
| Rubrics | `rubrics/legal_notice.json`, `rubrics/sec138_complaint.json`, `rubrics/regular_bail.json` |
| Schema and validator | `schemas/rubric.schema.json`, `tests/validate_rubrics.py` |
| References | `references/` (statutory, case-law, references, verification log, rule-source map, central registry) |
| Corpus | `corpus/sources-json/` (3), `corpus/sources-plain/` (3), `corpus/PDF-sources/` (index only) |
| Skeletons | `skeletons/` (index and provenance; skeleton files referenced, not copied) |
| Root reports | `LAW23_AUDIT_REPORT.md`, `LEGAL_VERIFICATION_REGISTER.md`, `LEGAL_DISCREPANCY_REPORT.md`, `SKELETON_COMPARISON_REPORT.md` |
| Other | `README.md`, `checker/README.md` (checker not implemented), backups under `audit_backups/` |

## 2. Rubric versions and rule counts

| File | Version | Rules |
| --- | --- | --- |
| legal_notice.json | 1.3.0 | 24 |
| sec138_complaint.json | 1.3.0 | 18 |
| regular_bail.json | 1.4.0 | 20 |
| **Total** | | **62** |

Rule IDs: 62 total, 62 unique.

## 3. Verification-status counts

| Status | Count |
| --- | --- |
| confirmed | 26 |
| to_verify | 12 |
| recommendation | 24 |

Per file: legal_notice confirmed 7, to_verify 2, recommendation 15; sec138 confirmed 11, to_verify 5, recommendation 2; regular_bail confirmed 8, to_verify 5, recommendation 7.

**Finding:** none of the 26 `confirmed` rules was checked against an official primary source. See the changelog.

## 4. Requirement-level counts

| Level | legal_notice | sec138 | regular_bail | Total |
| --- | --- | --- | --- | --- |
| mandatory | 0 | 8 | 2 | 10 |
| conditional | 13 | 8 | 11 | 32 |
| convention | 11 | 2 | 7 | 20 |

## 5. Severity counts

| Severity | legal_notice | sec138 | regular_bail | Total |
| --- | --- | --- | --- | --- |
| critical | 4 | 10 | 10 | 24 |
| major | 18 | 7 | 10 | 35 |
| minor | 2 | 1 | 0 | 3 |

## 6. Test results before this pass

- `validate_rubrics.py` in the scratch virtual environment (jsonschema 4.26): 3 files, 62 rules, 0 errors (recorded in the earlier restructuring session).
- System `python3` (jsonschema 3.2): fails with ImportError for `Draft202012Validator` (recorded earlier).
- No unit tests existed before this pass.

## 7. Structural problems found

1. The `confirmed` label was used for rules that were checked only against reproductions (see section 3).
2. No rule-level test suite existed; the validator checked structure only.
3. No skeleton mapping existed; the comparison was narrative (`SKELETON_COMPARISON_REPORT.md`).
4. Root-level reports were mixed with project files.
5. No dependency file, `.gitignore`, or reproducible setup instructions.
6. The reference validator compared against an older backup than the current baseline.
7. The S138-012 evidence note did not reflect the RBI text now available from rbi.org.in search results.
