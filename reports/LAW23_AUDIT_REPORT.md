> **Restructuring note (15 December 2026):** files now live in the repository layout described in `README.md`. Rubric files and rule IDs are unchanged. Deva's skeletons are referenced by path (see `skeletons/PROVENANCE.json`), not copied. Source IDs are in `references/references.json`. No verification status was changed by the restructuring, and no source is marked verified.

# LAW-23 Audit Report: Drafting Rubrics

Date: 15 December 2026
Project: `reflexlaw-draft-checker` (LAW-23, ReflexLaw internship)
Pre-correction backup: `audit_backups/pre-correction-2026-12-15/` (SHA-256 checksums in `SHA256SUMS.txt`; working project only, not in the submission ZIP)

## 1. Status

| Question | Answer |
| --- | --- |
| Technical validation | **Passes.** 3 files, 62 rules, 0 errors. |
| Legal verification | **Incomplete.** No rule was checked against an official primary source in this session. |
| Production-ready for advocates | **No.** Advocate review is required for every `to_verify` rule and for the advocate-review items in section 6. |
| LAW-23 complete | **No.** Deva's skeleton comparison is still pending. |
| Overall accuracy | About 5/10 for reliance by advocates. Unchanged from the previous pass. The corrections reduce errors but do not close the verification gap. |

Technical validation checks structure, the schema, IDs and cross-references. It does not establish that the law is stated correctly.

## 2. Access limits and what this pass could verify

- Official sites were blocked by the agent proxy (HTTP 403 on CONNECT). The blocked sites were `indiacode.gov.in`, `rbi.org.in` and `api.sci.gov.in`. The block is an allowlist restriction. It was not bypassed.
- The earlier WebFetch tool could not read India Code's robots.txt.
- Reproduced texts used in this pass include Indian Kanoon, LiveLaw, Verdictum, incometaxindia.gov.in, lawweb and lexibal, plus a summarised WebFetch of the *Sanjabij Tari* PDF and a WebFetch of the RBI notification page. These are not official texts.
- Consequence: **no rule was newly marked `confirmed`**. Five rules were downgraded from `confirmed` to `to_verify` (section 3). The file-level `notes` now say that `confirmed` is provisional where only reproduced text was read.

## 3. Corrections applied

Rule IDs were preserved. No rule was added, removed or renumbered. Versions were bumped: legal_notice 1.2.0 to 1.3.0, sec138_complaint 1.2.0 to 1.3.0, regular_bail 1.3.0 to 1.4.0.

| Rule | Change |
| --- | --- |
| **BAIL-016** | Citation narrowed from `531(2)(a) and 531(3)` to `531(2)(a)`. Section 531(3), as reproduced, concerns expired application periods, not bail. Requirement changed from mandatory to conditional. Status remains `to_verify`. Guidance now says courts differ and no Supreme Court ruling was located. |
| **S138-012** | Description and citation corrected. The retrieved paragraph 2 of RBI/2011-12/251 states an intention to reduce the presentment period. It does not state the three-month figure. Citation now says so. Status remains `to_verify`. The Section 35A basis and the later consolidated source are marked unverified. |
| **S138-004** | Guidance no longer applies the bank presentation limit to "period of validity" automatically. It is flagged as unresolved, cross-referenced to S138-012. |
| **S138-016** | Description changed to paragraph 36-D. Removed "after the index", which the sources do not support. Applicability now notes paragraph 40 is unclear. Headings listed as summarised. Removed "persons vicariously liable" and other items not in the reported headings. Status downgraded to `to_verify`. Removed any suggestion of rejection. |
| **S138-018** | Description aligned to paragraph 36-A, including the filing-time requirement and affidavit verifying the accused's details. Paragraph 36-B's affidavit of service is noted; its timing is stated to be unknown. Status downgraded to `to_verify`. Removed the claim that the judgment imposes a later filing sequence. |
| **S138-015** | Preserved the unresolved s.223 question. Removed the instruction not to flag the absence of a pre-cognizance step. The rule now says neither reading is settled and requires advocate reconciliation. Status remains `to_verify`. |
| **S138-009** | Kerala decision identified as a single-judge, persuasive ruling (*Abdul Rahim v. Suku S*, Crl. A. 553/2014, 2 June 2025). Distinguished from the statutory s.146 text, which as reproduced does not list cheque particulars. Status remains `to_verify`. |
| **S138-010** | Added that the scope of cross-examination under s.145(2) is contested. |
| **BAIL-010** | Section 480(3) scope retained. Noted that reports say "up to seven years" but the statute says "seven years or more", so an offence punishable with exactly seven years is covered on the wording. Clauses (a) to (c) flagged as unverified. The April 2026 Supreme Court order is **not cited** because its citation was not verified. Status downgraded to `to_verify`. |
| **BAIL-018** | Added that whether a hearing may proceed with an absent, notified informant is unsettled and needs advocate review. **The Allahabad HC position was not added**: only a LiveLaw article was read, not the judgment. |
| **BAIL-007** | Status downgraded to `to_verify`. Proviso numbering and the recorded-reasons exception flagged for official check. |
| **BAIL-017** | Status downgraded to `to_verify`. Second-proviso numbering flagged for official check. The fifteen-day period is retained. |
| **LN-CTX-003** | Guidance rewritten. Section 15A applies to Central Public Sector Enterprises and is not a rule for private buyers. Commencement reports: 15 October 2026 (S.O. 5575(E), 12 October 2026). The Act and notification were not read in official form. Reports conflict on whether ss.15 and 16 are affected (a secondary text shows an amendment to s.14). The earlier statement that ss.15 and 16 are unchanged was removed. |
| **LN-FMT-001, LN-FMT-002, S138-017** | Reclassified from `confirmed` to `recommendation`. None has a statutory source. |
| **Schema** | Description of `verification_status` corrected. It no longer says "read at an official source". No structural change. |
| **README** | Rewritten. Removed the unverified claim that `indiacode.nic.in` links redirect. Open items updated. Status now separates technical validation from legal verification. |
| **File `notes`** | Each rubric file now carries a note that `confirmed` is provisional. |

### Correction to my earlier report

I previously said the RBI circular "does not support" S138-012. That was overstated. The circular concerns the presentment period, which is the rule's subject. The defect is narrower: the cited paragraph, as retrieved, does not state the three-month figure, and the operative text was not verified. The rule now says that.

### Considered and not applied

- Citing the *Narayan* Supreme Court order in BAIL-010: citation and case number not verified.
- Adding the Allahabad HC informant-presence position to BAIL-018: judgment not read.
- Re-sourcing S138-012 to a different RBI document: no official source reachable, and no replacement URL invented.
- Confirming BAIL-007 or BAIL-017 numbering: official BNSS text not reachable.

## 3a. Targeted corrections, round 2 (15 December 2026)

Instruction: targeted corrections only. No rule IDs added, removed or renumbered. Versions unchanged (legal_notice 1.3.0, sec138_complaint 1.3.0, regular_bail 1.4.0). Backup of the state before this round: `audit_backups/pre-targeted-corrections-2026-12-15/`. The earlier backup is untouched.

| Rule | Field | Before | After |
| --- | --- | --- | --- |
| S138-016 | requirement_level | mandatory | conditional (applicability of the directions unresolved; status stays to_verify) |
| S138-018 | requirement_level | mandatory | conditional (same reason; status stays to_verify) |
| S138-012 | description | stated the presentment period as the rule | flags the RBI presentment direction for human review; states that it is separate from proviso (a) and not conclusively established by the cited paragraph |
| S138-012 | validation_guidance | RBI direction and proviso (a) discussed together | separates the statutory proviso (a) test from the RBI direction; instructs that the rule must not declare a cheque invalid on the unverified RBI claim alone; status stays to_verify |
| BAIL-006 | description | "fourth proviso to Section 480(1)" | "the proviso to Section 480(1) that imposes that requirement" (ordinal removed) |
| BAIL-006 | statutory_source.section | "480(1), fourth proviso" | "480(1), proviso imposing the Public Prosecutor hearing requirement (ordinal not verified)" |
| BAIL-010 | description | general statutory conditions and applicant's ability to comply | limited to Section 480(3) (or 483(1)(a) for such an offence); distinguished from general bail grounds (BAIL-005) |
| BAIL-011 | description | "avoid proposing an excessive amount" (implied applicant duty) | court standard under Section 484: fixing bond amounts with due regard to circumstances and not excessive |
| BAIL-011 | applies_when | "proposes or addresses a bond amount" | "addresses a bond amount fixed by the court, or seeks reduction" of police or Magistrate bail |
| BAIL-011 | validation_guidance | applicant to support proposed amount | states that Section 484 does not require every applicant to propose an amount; stating the basis is drafting practice, not statute |
| BAIL-018 | validation_guidance | informant-absence question noted | adds that the s.483(2) statutory presence requirement is separate from the unresolved informant-absence question; advocate-review warning retained; no High Court interpretation added |

Reviewed and left unchanged:
- S138-015: already `to_verify`. Guidance already states that neither reading of the s.223(1) relationship is settled. No edit needed.
- BAIL-010: status already `to_verify`; retained.

**BAIL-006 verification history and status correction.** BAIL-006's wording was corrected in round 2: the ordinal "fourth proviso" was removed from the description, and the statutory_source section now reads "480(1), proviso imposing the Public Prosecutor hearing requirement (ordinal not verified)". The ordinal numbering was never verified against the official BNSS text, and removing the ordinal does not independently confirm the underlying statutory proviso reference. Its earlier `confirmed` status came from a reproduced-text review and is not official-source verification. In this final correction its status was changed from `confirmed` to `to_verify`. No other field was changed.

**Official-source verification.** No official-source verification was performed in round 2. The official sites remain blocked from this environment.

## 4. Remaining open issues (all unresolved)

1. **Official verification of every citation.** India Code, Gazette, RBI and Supreme Court texts were not accessed. Most `confirmed` statuses rest on earlier reproduced-text checks.
2. **S138-012:** operative text of RBI/2011-12/251; whether a bank presentation limit shortens "period of validity" under s.138 proviso (a); the reported consolidated RBI source (para 67, 2025 KYC Directions) is unverified.
3. **S138-015:** sequence of s.223(1) BNSS examination and notice to the accused; relationship to *Sanjabij Tari* ¶36-E (as summarised) and to s.145 NI Act affidavit evidence. A Delhi HC decision dated 29 September 2026 answers a reference on the point; it was not read.
4. **S138-016 and S138-018:** *Sanjabij Tari* ¶¶36-A, 36-B, 36-D and 40 need checking against the official PDF. Paragraph 40's scope and the affidavit-of-service timing are not settled by the material read.
5. **S138-009:** *Abdul Rahim* judgment read only in a PDF reproduction. Single-judge persuasive authority.
6. **BAIL-007 and BAIL-017:** s.483(1) proviso numbering and the recorded-reasons exception need official text.
7. **BAIL-010:** s.480(3) clauses (a) to (c) and the April 2026 Supreme Court order (citation not verified).
8. **BAIL-016:** High Court split on the governing code for bail applications filed after 1 July 2024 in pre-commencement FIRs. No Supreme Court ruling located.
9. **BAIL-018:** informant-absence hearing question; Allahabad HC judgment not read.
10. **LN-CTX-001:** s.106(3) numbering; state rent laws (none checked).
11. **LN-CTX-003:** MSMED (Amendment) Act 2026 official text; notification S.O. 5575(E); amended s.2 definitions (2(b), 2(n)); whether ss.15 and 16 are affected; whether s.15A is limited to CPSEs as reported.
12. **Rules not examined in this pass:** LN-GEN-001 to 009, LN-FMT-001 and 002, LN-PAY-001 to 004, LN-SERVICE-001, LN-CPC-002 and 003, LN-NI-001, LN-CTX-002 (IBC rule 5), LN-CTX-004 (A&C s.21), LN-PAY-003 (Interest Act s.3), S138-001 to 008, S138-011, S138-013, S138-014, BAIL-001 to 005, BAIL-008, BAIL-009. BAIL-006 and BAIL-011 to 014 were not examined in this pass; BAIL-006 is now `to_verify` (see section 3a); its statutory proviso reference remains unverified against the official source. Rules touched in this pass were examined, as were LN-CPC-001, BAIL-015, BAIL-019, BAIL-020 and S138-010 in earlier reproduced-text checks. Those earlier checks are not official-source verification.
13. **Source URLs:** none of the `indiacode.gov.in` handle URLs was verified to resolve. The `https://` pattern check passes.
14. **Deva's skeleton comparison:** pending.
15. **Baseline counts in the brief** (62 rules; 14 newly added; six `to_verify`): the rule count matches. The "newly added" count could not be verified without the earlier version. The `to_verify` count is now 11, not six.

## 5. Advocate-review items

- S138-009, S138-010 (cross-examination scope), S138-012, S138-015, S138-016, S138-018
- BAIL-007, BAIL-010, BAIL-016, BAIL-017, BAIL-018
- LN-CTX-001, LN-CTX-003

## 6. Technical validation (round 2 run; counts recalculated from the JSON files)

Commands and results (run in the project folder, with `jsonschema` 4.26.0 in a scratch venv; the device's system `jsonschema` 3.2.0 does not support Draft 2020-12):

```
$ python3 -I tests/validate_rubrics.py
3 files, 62 rules, 0 errors
exit=0
```

Additional checks:

- JSON parses for all three rubric files and the schema.
- Schema validation: every rule validated against `schemas/rubric.schema.json` via the validator.
- Duplicate IDs across all files: none (62 unique).
- Document-type labels match file names: validator check passes.
- Cross-references to rule IDs: validator reports no unknown references.
- Extra keys: none outside the schema.
- Statutory-source URLs: all begin `https://`; none tested for resolution.
- Rule counts: legal_notice 24, sec138_complaint 18, regular_bail 20. Total 62.
- Status counts: confirmed 26, to_verify 12, recommendation 24.
- Requirement levels: conditional 32, mandatory 10, convention 20.
- Severity: critical 24, major 35, minor 3.

## 7. Rule-by-rule status

Status after this pass. "Changed" lists the changed fields compared with the pre-correction backup. Rules marked "advocate review" in section 5 are noted in the last column.

| Rule | Severity | Level | Status | Changed since pre-correction backup | Advocate review |
|---|---|---|---|---|---|
| LN-GEN-001 | major | convention | recommendation | no |  |
| LN-GEN-002 | major | convention | recommendation | no |  |
| LN-GEN-003 | major | convention | recommendation | no |  |
| LN-GEN-004 | major | convention | recommendation | no |  |
| LN-GEN-005 | minor | convention | recommendation | no |  |
| LN-GEN-006 | major | conditional | recommendation | no |  |
| LN-GEN-007 | major | convention | recommendation | no |  |
| LN-GEN-008 | major | conditional | recommendation | no |  |
| LN-GEN-009 | critical | conditional | recommendation | no |  |
| LN-FMT-001 | minor | convention | recommendation | verification status |  |
| LN-FMT-002 | major | convention | recommendation | verification status |  |
| LN-CPC-001 | critical | conditional | confirmed | no |  |
| LN-CPC-002 | critical | conditional | confirmed | no |  |
| LN-CPC-003 | major | conditional | confirmed | no |  |
| LN-PAY-001 | major | convention | recommendation | no |  |
| LN-PAY-002 | major | convention | recommendation | no |  |
| LN-PAY-003 | major | conditional | confirmed | no |  |
| LN-PAY-004 | major | convention | recommendation | no |  |
| LN-NI-001 | critical | conditional | confirmed | no |  |
| LN-SERVICE-001 | major | conditional | recommendation | no |  |
| LN-CTX-001 | major | conditional | to_verify | no | yes |
| LN-CTX-002 | major | conditional | confirmed | no |  |
| LN-CTX-003 | major | conditional | to_verify | validation guidance | yes |
| LN-CTX-004 | major | conditional | confirmed | no |  |
| S138-001 | critical | mandatory | confirmed | no |  |
| S138-002 | major | convention | recommendation | no |  |
| S138-003 | critical | mandatory | confirmed | no |  |
| S138-004 | critical | mandatory | confirmed | validation guidance |  |
| S138-005 | critical | mandatory | confirmed | no |  |
| S138-006 | critical | mandatory | confirmed | no |  |
| S138-007 | critical | mandatory | confirmed | no |  |
| S138-008 | critical | mandatory | confirmed | no |  |
| S138-009 | major | conditional | to_verify | validation guidance | yes |
| S138-010 | major | conditional | confirmed | validation guidance | yes |
| S138-011 | critical | mandatory | confirmed | no |  |
| S138-012 | critical | conditional | to_verify | description, statutory source, validation guidance | yes |
| S138-013 | critical | conditional | confirmed | no |  |
| S138-014 | minor | conditional | confirmed | no |  |
| S138-015 | major | conditional | to_verify | validation guidance | yes |
| S138-016 | major | conditional | to_verify | applies when, description, requirement level, statutory source, validation guidance, verification status | yes |
| S138-017 | major | convention | recommendation | verification status |  |
| S138-018 | major | conditional | to_verify | applies when, description, requirement level, statutory source, validation guidance, verification status | yes |
| BAIL-001 | major | convention | recommendation | no |  |
| BAIL-002 | major | convention | recommendation | no |  |
| BAIL-003 | critical | mandatory | confirmed | no |  |
| BAIL-004 | major | convention | recommendation | no |  |
| BAIL-005 | major | convention | recommendation | no |  |
| BAIL-006 | critical | conditional | to_verify | description, statutory source |  |
| BAIL-007 | critical | conditional | to_verify | validation guidance, verification status | yes |
| BAIL-008 | major | convention | recommendation | no |  |
| BAIL-009 | major | convention | recommendation | no |  |
| BAIL-010 | major | conditional | to_verify | description, validation guidance, verification status | yes |
| BAIL-011 | major | conditional | confirmed | applies when, description, validation guidance |  |
| BAIL-012 | major | conditional | confirmed | no |  |
| BAIL-013 | major | convention | recommendation | no |  |
| BAIL-014 | critical | mandatory | confirmed | no |  |
| BAIL-015 | critical | conditional | confirmed | no |  |
| BAIL-016 | critical | conditional | to_verify | requirement level, statutory source, validation guidance | yes |
| BAIL-017 | critical | conditional | to_verify | validation guidance, verification status | yes |
| BAIL-018 | critical | conditional | confirmed | validation guidance | yes |
| BAIL-019 | critical | conditional | confirmed | no |  |
| BAIL-020 | critical | conditional | confirmed | no |  |

## 8. Files changed

Round 2 also changed `LAW23_AUDIT_REPORT.md` (this section and section 3a) and added the backup `audit_backups/pre-targeted-corrections-2026-12-15/`.


- `rubrics/legal_notice.json`: LN-FMT-001, LN-FMT-002 (status), LN-CTX-003 (guidance); version and notes.
- `rubrics/sec138_complaint.json`: S138-004, S138-009, S138-010, S138-012, S138-015, S138-016, S138-017, S138-018; version and notes.
- `rubrics/regular_bail.json`: BAIL-007, BAIL-010, BAIL-016, BAIL-017, BAIL-018; version and notes.
- `schemas/rubric.schema.json`: description of `verification_status` only.
- `README.md`: rewritten verification, open items and status sections.
- `LAW23_AUDIT_REPORT.md`: this report (new).
- `audit_backups/pre-correction-2026-12-15/`: backup of the files before this pass (new).
- `tests/validate_rubrics.py`: not changed.