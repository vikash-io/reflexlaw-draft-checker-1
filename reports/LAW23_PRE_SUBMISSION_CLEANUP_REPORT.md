# LAW-23 pre-submission cleanup report

Date: 15 December 2026. Scope: final cleanup and packaging. No rubric rule, legal description, verification status, applicability condition or statutory interpretation was changed in this step. No backup was overwritten. No legal verification or advocate approval is claimed. Nothing has been implemented in Deva's repository.

## 1. Inspection of the complete project

The working project was inspected in full (all files, excluding backups). Findings:

- No `.env` files, keys, tokens or credentials were found (pattern scan for common key formats and secret file names: none).
- No virtual environments were inside the project. The scratch environment used for earlier runs is outside the project and is not packaged.
- Python cache directories (`tests/__pycache__`) existed and were deleted (`__pycache__` count after deletion: 0).
- No `.DS_Store` files and no personal names or device paths appeared in project files.
- Four root reports were moved to `reports/` in the earlier pass; no stale references to the old locations remain.

## 2. Skeleton snapshot: licence check and decision

**Result: licence not established. The snapshot is excluded from the submission package.**

Checks performed:

- Local clone at commit `0c38b5267c070174eee2f6d07dac52c14ef78b1f`: no file named LICENSE, COPYING or NOTICE is present in the repository tree.
- No licence or copyright statement in any Markdown or JSON file in the repository (the only matches for "licen" or "notice" were filenames referring to legal notices).
- GitHub API licence metadata: not reachable from this session (access not enabled). Not used as evidence.

Consequence: redistribution permission cannot be established. The 11 skeleton JSON files are not in the package.

Preserved in the package (provenance and comparison, not redistribution of the files):

- `integration/skeleton-snapshot/MANIFEST.json`: repository URL, branch, commit SHA, upstream path and SHA-256 for each of the 11 files.
- `integration/skeleton-snapshot/README.md`: exclusion notice and licence status.
- `integration/skeleton-rule-mapping.json`: all mappings, plus a `skeleton_sections_index` (130 sections, 128 required) recorded in the mapping itself, so section checks do not need the excluded files.
- `integration/SKELETON_COMPATIBILITY_REPORT.md`: findings and the separation of completed local work from pending upstream changes.
- `skeletons/PROVENANCE.json`: provenance record for Deva's skeleton files and sample corpus.

The working project keeps its local copy of the snapshot for comparison. It should be removed if permission is refused.

## 3. Completed local work versus pending upstream changes

The mapping and report now label each item:

| Category | Items | Status |
|---|---|---|
| Local work, completed | Mapping of all 62 rules; compatibility assessment; section index (130 sections); 12 skeleton assertions classified; 41 automated tests; checksums of manifest entries | COMPLETED (local). Every mapping has `local_status: completed_local_mapping`. |
| Upstream, pending | 33 requested changes to Deva's skeleton files | PENDING UPSTREAM. Not made, not approved, not implemented by Deva. Every mapping that requests a change has `upstream_status: pending_upstream_change`. |
| Deva's repository | — | NOT MODIFIED (read-only). |
| Rubric rules | — | NOT CHANGED to match skeletons. |

Automated test `test_local_and_upstream_status_are_separated` enforces these labels.

## 4. Build cache removal

`tests/__pycache__/` deleted. Count of cache files in the working project after deletion: 0. Deletion was enabled for the project folder for this purpose only.

## 5. Fresh environment run (README installation steps)

Run in a new directory from a copy of the submission package, with a new virtual environment created by `python3 -m venv .venv` (Python 3.13.18, Linux container; the README targets macOS, so this is a Linux check of the same steps):

1. `python3 -m venv .venv`
2. `source .venv/bin/activate`
3. `python -m pip install --upgrade pip`
4. `pip install -r requirements-dev.txt` installed jsonschema 4.26.0.
5. `python -I tests/validate_rubrics.py`
6. `python -I tests/validate_references.py`
7. `python -I -m unittest discover -s tests -p 'test_*.py' -v`

The macOS run of the README steps on the user's own machine has not been performed.

## 6. Test and validation results (actual)

| Command | Result |
|---|---|
| `python -I tests/validate_rubrics.py` | `3 files, 62 rules, 0 errors`, exit 0 |
| `python -I tests/validate_references.py` | `validate_references: 0 errors`, exit 0. The baseline comparison is skipped because backups are not in the package (the skip is printed). |
| `python -I -m unittest discover -s tests -p 'test_*.py'` | Ran 41 tests, OK (skipped=2), exit 0 |

The 2 skipped tests need the excluded skeleton snapshot (path existence; file checksums). They run in the working project, where the snapshot is present. The manifest structure test (11 files, full SHA, 64-character checksums) runs in the package.

Earlier run in the working project (snapshot present, before packaging): 41 tests, OK, no skips.

Negative tests: 15 included (5 schema, 2 rubric integrity, 8 integration). All pass, meaning invalid input is rejected.

System Python 3 with jsonschema 3.2 cannot run `validate_rubrics.py` (ImportError for `Draft202012Validator`). This is documented in the README and is expected.

## 7. Report counts verified against the JSON files

Every count in the reports was recomputed from the files:

| Measure | Recomputed value | Where stated |
|---|---|---|
| Rubric files and versions | legal_notice 1.4.0 (24); sec138_complaint 1.4.0 (18); regular_bail 1.5.0 (20) | Final report sec 3; changelog B |
| Total rules; unique IDs | 62; 62 | Final report sec 5 |
| Requirement levels | mandatory 10; conditional 32; convention 20 | Final report sec 5 |
| Severity | critical 24; major 35; minor 3 | Final report sec 5 |
| Verification status | confirmed 0; provisional 26; to_verify 12; recommendation 24 | Final report sec 5; changelog C; `reports/verification-summary.json` |
| Compatibility status | compatible 28; partial 14; conflict 8; no skeleton section 6; no variant 6 | Compatibility report sec 1 |
| Required skeleton sections | 128; covered 95; exceptions 33 (26 formal, 7 substantive) | Compatibility report sec 1 and 4 |
| Skeleton assertions | 12 | Compatibility report sec 3 |
| Upstream changes requested (pending) | 33 | Compatibility report sec 5 |
| Tests | 41 run; 39 OK; 2 skipped | Final report sec 11; checklist |

The baseline report (`LAW23_BASELINE_REPORT.md`) records the values before this pass by design (confirmed 26, provisional 0). It is labelled as the pre-change baseline.

## 8. Exclusion and inclusion check

- No `.env` files, secrets, keys or tokens: verified (section 1).
- No virtual environments, `__pycache__`, `.pyc` or `.DS_Store` files in the package: verified by search (count 0).
- No Deva skeleton JSON files in the package: verified (count 0).
- No audit backups in the package (see section 9).
- No unrelated personal files: none present in the project.

## 9. Files excluded from the submission package and reasons

| Excluded item | Reason | Where it remains |
|---|---|---|
| `integration/skeleton-snapshot/skeletons/**` (11 JSON files) | Licence unknown; redistribution permission not established | Working project only, for comparison |
| `audit_backups/` (4 dated folders) | Working history, not required for review. Contains earlier copies of the rubrics and reports. The baseline report and changelog document each change. | Working project; preserved and not overwritten |
| `tests/__pycache__/` | Generated cache | Deleted |
| `.venv/` and scratch virtual environment | Generated; environment-specific | Not in the project; re-created by README steps |
| Deva's PDF samples (six files) | Not copied. Redistribution not confirmed. Git LFS objects not fetched. | Referenced by path in `corpus/PDF-sources/README.md` only |
| Local scratch scripts (`$HOME/law23_sources/`) | Working scripts outside the project; not part of the deliverable | Outside the project |

## 10. Files included in the submission package (46, including this report)

Root: `.gitignore`, `README.md`, `requirements-dev.txt`.

Rubrics and schema: `rubrics/legal_notice.json`, `rubrics/sec138_complaint.json`, `rubrics/regular_bail.json`, `schemas/rubric.schema.json`.

Tests: `tests/validate_rubrics.py`, `tests/validate_references.py`, `tests/test_rubric_integrity.py`, `tests/test_skeleton_integration.py`, `tests/integration_checks.py`, `tests/make_summary.py`.

References: `references/references.json`, `references/references.md`, `references/statutory-sources.json`, `references/case-law-sources.json`, `references/rule-source-map.json`, `references/source-verification-log.md`.

Corpus: `corpus/sources-json/` (3), `corpus/sources-plain/` (3), `corpus/PDF-sources/README.md`.

Integration: `integration/skeleton-rule-mapping.json`, `integration/SKELETON_COMPATIBILITY_REPORT.md`, `integration/skeleton-snapshot/MANIFEST.json`, `integration/skeleton-snapshot/README.md`.

Skeleton provenance: `skeletons/PROVENANCE.json`, `skeletons/README.md`, and three subfolder READMEs.

Reports: `reports/LAW23_AUDIT_REPORT.md`, `reports/LAW23_BASELINE_REPORT.md`, `reports/LAW23_CHANGELOG.md`, `reports/LAW23_FINAL_SUBMISSION_REPORT.md`, `reports/LAW23_SUBMISSION_CHECKLIST.md`, `reports/LAW23_PRE_SUBMISSION_CLEANUP_REPORT.md` (this file), `reports/LEGAL_DISCREPANCY_REPORT.md`, `reports/LEGAL_VERIFICATION_REGISTER.md`, `reports/SKELETON_COMPARISON_REPORT.md`, `reports/verification-summary.json`.

Other: `checker/README.md` (the checker is not implemented).

## 11. Remaining limitations and undisclosed risks (disclosed)

1. **Legal verification is not complete.** No official primary source (India Code, Gazette, Supreme Court, High Court, RBI full text) was read in full. The RBI circular is visible only in search-result text from rbi.org.in.
2. **26 rules are `provisional`**, not `confirmed`, because their support is reproduction-level. This is a status change made in this project, which the advocate may choose to revisit.
3. **Advocate review has not taken place.** The 33 review-flagged items are in the final report, section 13.
4. **Unresolved legal questions** (not answered by this package): the Section 138 presentment test and the RBI bank direction; BNSS s.223 and NI Act s.145; bail provision selection and s.480(3)/s.483/s.531 issues; CPC s.80, IBC and MSMED variants; interest and compliance periods; the Bar Council enrolment averment.
5. **Upstream skeleton issues are pending.** 33 requested changes to Deva's skeletons are not made or approved by Deva.
6. **Skeleton snapshot excluded.** Two checks are skipped in the package. The mapping keeps its own index so the other checks still run.
7. **The checker is not implemented.** `checker/` contains only a status note.
8. **Platform:** the clean-environment run was on Linux. The README is written for macOS. The macOS run has not been performed by this process.
9. **Git:** no Git repository exists on the user's device; no commit or push was made. The submission ZIP is the deliverable.
