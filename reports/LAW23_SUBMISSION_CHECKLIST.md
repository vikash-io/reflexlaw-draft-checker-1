> Historical record of the December 15 submission. See the [December 18 revision](../reports/LAW23_REVIEW.md) for current counts and source checks.

# LAW-23 submission checklist

- [x] Backup of all project files before changes (`audit_backups/pre-master-2026-12-15_1427`, checksums verified; kept in the working project, not in the submission ZIP).
- [x] Earlier backups preserved (`pre-correction`, `pre-targeted-corrections`, `pre-restructure`).
- [x] 62 rule IDs unique and unchanged from baseline.
- [x] Rubrics parse and pass the schema (venv, jsonschema 4.26.0).
- [x] Schema not weakened; negative tests reject invalid examples.
- [x] Validator (`tests/validate_rubrics.py`) unchanged.
- [x] Tests pass in a fresh virtual environment: 41 run, 39 OK, 2 skipped (snapshot-only checks).
- [x] Reference validator passes (0 errors).
- [x] No rule marked `confirmed` without an official-source record (0 confirmed).
- [x] No source marked `verified`.
- [x] Deva's repository not modified; commit SHA recorded.
- [x] Skeleton snapshot excluded from the package (licence unknown). MANIFEST.json (upstream paths and SHA-256) and the mapping's own section index are kept.
- [x] Mapping covers all 62 rules; required sections covered or excepted with reasons.
- [x] Upstream changes listed as pending (not claimed as fixed).
- [x] Changelog lists every rule change with reason, evidence and review status.
- [x] No secrets, `.env` files, `.DS_Store` or virtual environments in the project.
- [ ] Official primary sources read in full (India Code, Gazette, Supreme Court, High Courts, RBI).
- [ ] Advocate review of `to_verify` and advocate-review items.
- [x] Snapshot exclusion decided (licence not established). Re-include only if permission is obtained.
- [ ] Deva's upstream changes made (outside this project).
- [ ] Checker implemented (`checker/` is empty).
- [ ] Clean-machine run of the README setup steps.
