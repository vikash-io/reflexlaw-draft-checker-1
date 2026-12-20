# ReflexLaw draft checker and drafting rubrics

## LAW-24 quick start for version 0.5.4

Use Python 3.10 or newer. Run these commands from the repository root.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
check --type legal_notice --draft tests/drafts/legal_notice_1.txt --facts tests/drafts/notice_facts.txt
python -m unittest discover -s tests
```

The [checker guide](checker/README.md) explains the evidence, score and limits. See the [acceptance results](reports/LAW24.md) for six fictional drafts and their reports. The [format checks](reports/LAW24-acceptance.csv) cover their TXT, DOCX and PDF versions. The [heading comparison](reports/LAW24-heading-review.csv) records how the checker treats the upstream template titles.

## LAW-23 drafting rubrics

## What this project does

LAW-23 defines machine-readable drafting rubrics for three Indian legal documents produced by the ReflexLaw drafting platform: a **Legal Notice**, a **Section 138 Negotiable Instruments Act complaint**, and a **Regular Bail Application**. Each rubric lists the requirements a draft should meet, with a unique ID, severity, requirement level, applicability condition, statutory basis and verification status. The local CLI uses these rubrics for draft screening.

## Why machine-readable rubrics

Drafting requirements change with statutes, commencement dates and case law. Storing them as validated data, with a source for each rule and an explicit verification status, keeps every legal claim traceable and lets the tests catch structural errors. It also separates what can be checked by the system from what needs a lawyer's review.

## Review update, 20 December 2026

See the [LAW-23 review](reports/LAW23_REVIEW.md) for changes since the original submission, primary text checks and outstanding questions. Each rubric now includes an ordered_sections array. The template describes expected drafting order. Confirm conditional requirements against the case and relevant filing rules.

## Structure

This ZIP contains the folders below. Anything not listed here is not in the ZIP.

```
rubrics/          three rubric files (71 rules: legal_notice 25, sec138_complaint 22, regular_bail 24)
schemas/          rubric.schema.json (JSON Schema, Draft 2020-12)
tests/            validators and tests (see below)
checker/          LAW-24 checker and CLI guide
integration/      skeleton mapping, compatibility report, MANIFEST.json and exclusion note
                  (the 11 skeleton JSON files are NOT included; see "Skeleton integration")
references/       source registry, bibliography, verification log, rule-to-source map
corpus/           source catalogues (JSON and plain notes) and the PDF-source index
skeletons/        index and provenance for Deva's skeletons (referenced by path, not included)
reports/          audit, baseline, changelog, verification register, submission report
requirements-dev.txt, .gitignore, README.md
```

Dated backups (`audit_backups/`) are kept in the working project only. They are not in this ZIP.

## The three rubrics

Each rubric is a JSON object with `document_type`, `version`, `jurisdiction` and a `rubric` array. Each rule has: `id`, `category`, `description`, `severity` (critical, major, minor), `requirement_level` (mandatory, conditional, optional, convention), `applies_when`, `statutory_source` (act, section, URL) or `basis`, `validation_guidance`, and `verification_status`.

Verification statuses: `confirmed` (selected source passages checked as recorded in the log), `provisional` (some evidence checked, legal review pending), `to_verify` (unchecked or unsettled; advocate review needed), `recommendation` (drafting practice with no single statutory source).

## Setup and validation

On macOS, from the project root:

1. `python3 -m venv .venv`
2. `source .venv/bin/activate`
3. `python -m pip install --upgrade pip`
4. `pip install -r requirements-dev.txt`
5. `python -I tests/validate_rubrics.py` (schema and structure checks)
6. `python -I tests/validate_references.py` (source registry checks)
7. `python -I -m unittest discover -s tests -p 'test_*.py' -v` (integrity and integration tests)

The system `python3` with jsonschema 3.2 cannot run step 5. Use the virtual environment.

In this ZIP, step 6 skips its baseline comparison against the dated backups, because the backups are not included. The snapshot tests skip when upstream files are absent. To run them, set `DEVA_DRAFTING_ROOT` to a checkout of the pinned drafting-documents revision before step 7. A supplied checkout with missing or changed templates fails validation.

## Skeleton integration

Deva's skeletons are in a separate public repository (`DEVA266/drafting-documents`, branch `main`, commit `0c38b5267c070174eee2f6d07dac52c14ef78b1f`). They were not edited.

**The 11 skeleton JSON files are not included in this ZIP.** The repository has no licence file, so permission to redistribute them has not been established. The ZIP contains only these four skeleton-related files:

1. `integration/skeleton-snapshot/MANIFEST.json`: the upstream path and SHA-256 checksum for each of the 11 files.
2. `integration/skeleton-snapshot/README.md`: the exclusion notice and licence status.
3. `integration/skeleton-rule-mapping.json`: the rule mappings and separate indexes for ordered sections and accompanying filings. Structural checks work offline. Wording checks read the actual templates.
4. `integration/SKELETON_COMPATIBILITY_REPORT.md`: the current ratings and suggested changes. Run `python tests/mapping_report.py` after editing the mapping to refresh its counts and this report.

A skeleton `required` field does not make content legally compulsory.

## How sources are tracked

Every source has a unique ID (for example `STAT-NI-1881-S138`, `CASE-SC-2025-SANJABIJ-TARI`, `RBI-DIR-2011-251`). `references/references.json` is the central registry. `references/rule-source-map.json` links each rule to its source IDs. Each source has a status (`official_excerpt`, `not_accessed`, `homepage_only`, `summary_only`, `reproduction_only`, `secondary_only`, `identified_only`, `not_applicable`). No source is marked verified unless its official text was opened and checked. Access attempts are logged in `references/source-verification-log.md`.

## Current limitations

- The registry records 34 primary sources with official passages checked directly. The remaining entries include secondary reports and material requiring review.
- Thirty-eight rules have passage-level source checks and 33 are drafting recommendations. See the [verification log](references/source-verification-log.md).
- Rules overlap 126 of the 128 required sections in the 11 templates. The greeting and office-copy statement have unscored review instructions.
- The 11 skeleton JSON files are excluded because Deva's repository has no licence file. Permission to redistribute them has not been obtained. The local copy in the working project should be deleted if permission is refused.
- The compatibility report lists suggested changes. No upstream changes were submitted.
- LAW-24 provides heuristic screening. A high score cannot certify a draft.
- Advocate review has not taken place.
