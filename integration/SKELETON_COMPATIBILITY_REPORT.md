> Historical record of the December 15 submission. See the [December 18 revision](../reports/LAW23_REVIEW.md) for current counts and source checks.

# Skeleton compatibility report

**Scope:** comparison of the LAW-23 rubrics with Deva's skeleton JSON files at commit `0c38b5267c070174eee2f6d07dac52c14ef78b1f` (branch `main`, inspected 15 December 2026).

**Important:** Deva's repository is read-only. Nothing in it was changed, and no upstream fix has been made or approved by Deva. Every item below is a *pending upstream change* unless marked otherwise. The skeleton JSON files used for the comparison were a local read-only reference copy in the working project. Their licence is unknown, and they are **not included in this ZIP**. The ZIP contains only `integration/skeleton-snapshot/MANIFEST.json` (upstream paths and checksums) and its exclusion README.

**What this is not:** a legal assessment. A skeleton `required: true` field shows that the template expects the content; it does not show that the content is legally compulsory. Every legal claim in the rubrics remains provisional or `to_verify` (see the verification-status counts in `reports/LAW23_FINAL_SUBMISSION_REPORT.md`).

## Completed local work versus pending upstream changes

| Item | Status | Where |
|---|---|---|
| Mapping of all 62 rubric rules to skeleton sections | COMPLETED (local) | `skeleton-rule-mapping.json` (`mappings`, `local_status`) |
| Observed-coverage assessment and compatibility status per rule | COMPLETED (local); an assessment by reading the skeleton text, not a legal review | `mappings` |
| Index of all 130 skeleton sections (128 required) and exception list (33) | COMPLETED (local) | `skeleton_sections_index`, `required_section_exceptions` |
| Classification of 12 mandatory skeleton assertions | COMPLETED (local) | `skeleton_assertions` |
| Automated checks for the mapping | COMPLETED (local) | `tests/test_skeleton_integration.py` |
| Requested changes to Deva's skeleton files (33) | PENDING UPSTREAM: not made, not approved, not implemented by Deva | `upstream_changes_requested` (status `pending_upstream_change`) |
| Changes to Deva's repository | NONE MADE (read-only) | — |
| Changes to rubric rules to match skeletons | NONE MADE (brief rule 6; no rule added or removed) | — |

**Snapshot status:** the 11 skeleton JSON files are a read-only local copy, **excluded from the submission package** because their licence is unknown. Their upstream location is in `integration/skeleton-snapshot/MANIFEST.json` (repository, commit SHA `0c38b52`, and upstream path for each file). The index in the mapping file preserves every section the checks need.

Machine-readable data: `integration/skeleton-rule-mapping.json`.

## 1. Summary

| Measure | Count |
|---|---|
| Rubric rules mapped | 62 of 62 (each rule mapped exactly once) |
| Compatible | 28 |
| Partial (no conflict) | 14 |
| Conflict: skeleton universal, rule conditional or disputed | 8 |
| No section in skeleton | 6 |
| No skeleton variant for the situation | 6 |
| Required skeleton sections (all skeletons) | 128 |
| Covered by at least one rule | 95 |
| Not covered (see section 4) | 33 |
| Skeleton assertions reviewed | 12 |
| Upstream changes requested (pending) | 33 |

## 2. Rule-by-rule compatibility

| Rule | Severity | Level | Status | Observed | Compatibility | Human review |
|---|---|---|---|---|---|---|
| LN-GEN-001 | major | convention | recommendation | present | compatible | no |
| LN-GEN-002 | major | convention | recommendation | present | compatible | no |
| LN-GEN-003 | major | convention | recommendation | present | compatible | no |
| LN-GEN-004 | major | convention | recommendation | present | compatible | no |
| LN-GEN-005 | minor | convention | recommendation | present | compatible | no |
| LN-GEN-006 | major | conditional | recommendation | conflict | conflict_mandatory_vs_conditional | yes |
| LN-GEN-007 | major | convention | recommendation | present | compatible | no |
| LN-GEN-008 | major | conditional | recommendation | not_required | compatible | yes |
| LN-GEN-009 | critical | conditional | recommendation | absent | missing_rule_coverage_in_skeleton | yes |
| LN-FMT-001 | minor | convention | recommendation | partial | partial | no |
| LN-FMT-002 | major | convention | recommendation | partial | conflict_mandatory_vs_conditional | yes |
| LN-CPC-001 | critical | conditional | provisional | absent | missing_variant | yes |
| LN-CPC-002 | critical | conditional | provisional | absent | missing_variant | yes |
| LN-CPC-003 | major | conditional | provisional | absent | missing_variant | yes |
| LN-PAY-001 | major | convention | recommendation | partial | partial | no |
| LN-PAY-002 | major | convention | recommendation | partial | partial | no |
| LN-PAY-003 | major | conditional | provisional | conflict | conflict_mandatory_vs_conditional | yes |
| LN-PAY-004 | major | convention | recommendation | present | compatible | no |
| LN-NI-001 | critical | conditional | provisional | present | compatible | yes |
| LN-SERVICE-001 | major | conditional | recommendation | partial | partial | no |
| LN-CTX-001 | major | conditional | to_verify | conflict | conflict_mandatory_vs_conditional | yes |
| LN-CTX-002 | major | conditional | provisional | absent | missing_variant | yes |
| LN-CTX-003 | major | conditional | to_verify | absent | missing_variant | yes |
| LN-CTX-004 | major | conditional | provisional | partial | partial | no |
| S138-001 | critical | mandatory | provisional | present | compatible | no |
| S138-002 | major | convention | recommendation | present | compatible | no |
| S138-003 | critical | mandatory | provisional | present | compatible | no |
| S138-004 | critical | mandatory | provisional | conflict | conflict_mandatory_vs_conditional | yes |
| S138-005 | critical | mandatory | provisional | present | compatible | no |
| S138-006 | critical | mandatory | provisional | present | compatible | no |
| S138-007 | critical | mandatory | provisional | present | compatible | no |
| S138-008 | critical | mandatory | provisional | present | compatible | no |
| S138-009 | major | conditional | to_verify | partial | partial | no |
| S138-010 | major | conditional | provisional | conflict | conflict_mandatory_vs_conditional | yes |
| S138-011 | critical | mandatory | provisional | present | compatible | no |
| S138-012 | critical | conditional | to_verify | conflict | conflict_mandatory_vs_conditional | yes |
| S138-013 | critical | conditional | provisional | present | compatible | no |
| S138-014 | minor | conditional | provisional | partial | partial | yes |
| S138-015 | major | conditional | to_verify | absent | missing_rule_coverage_in_skeleton | yes |
| S138-016 | major | conditional | to_verify | absent | missing_rule_coverage_in_skeleton | yes |
| S138-017 | major | convention | recommendation | present | compatible | no |
| S138-018 | major | conditional | to_verify | partial | partial | yes |
| BAIL-001 | major | convention | recommendation | present | compatible | no |
| BAIL-002 | major | convention | recommendation | present | compatible | no |
| BAIL-003 | critical | mandatory | provisional | partial | partial | yes |
| BAIL-004 | major | convention | recommendation | present | compatible | no |
| BAIL-005 | major | convention | recommendation | present | compatible | no |
| BAIL-006 | critical | conditional | to_verify | present | compatible | yes |
| BAIL-007 | critical | conditional | to_verify | partial | partial | yes |
| BAIL-008 | major | convention | recommendation | present | compatible | no |
| BAIL-009 | major | convention | recommendation | present | compatible | no |
| BAIL-010 | major | conditional | to_verify | conflict | conflict_mandatory_vs_conditional | yes |
| BAIL-011 | major | conditional | provisional | partial | partial | no |
| BAIL-012 | major | conditional | provisional | present | compatible | no |
| BAIL-013 | major | convention | recommendation | present | compatible | no |
| BAIL-014 | critical | mandatory | provisional | absent | missing_rule_coverage_in_skeleton | no |
| BAIL-015 | critical | conditional | provisional | partial | partial | yes |
| BAIL-016 | critical | conditional | to_verify | absent | missing_rule_coverage_in_skeleton | yes |
| BAIL-017 | critical | conditional | to_verify | absent | missing_variant | yes |
| BAIL-018 | critical | conditional | provisional | partial | partial | yes |
| BAIL-019 | critical | conditional | provisional | partial | partial | no |
| BAIL-020 | critical | conditional | provisional | absent | missing_rule_coverage_in_skeleton | yes |

## 3. Mandatory skeleton assertions

Skeleton assertions are classified so that no assertion becomes a universal legal requirement without rule support.

| ID | Classification | Related rules | Human review |
|---|---|---|---|
| SA-001 | conflicts_with_rule | S138-004, S138-012 | yes |
| SA-002 | conflicts_with_conditional_rule | S138-010 | yes |
| SA-003 | no_rubric_rule | — | yes |
| SA-004 | unsupported_mandatory | — | yes |
| SA-005 | unsupported_mandatory | — | yes |
| SA-006 | conflicts_with_conditional_rule | BAIL-010 | yes |
| SA-007 | consistent_with_conditional_rule | LN-NI-001, LN-GEN-006 | no |
| SA-008 | conflicts_with_conditional_rule | LN-GEN-006, LN-FMT-002 | yes |
| SA-009 | conflicts_with_conditional_rule | LN-PAY-003 | yes |
| SA-010 | no_rubric_rule | — | yes |
| SA-011 | conflicts_with_conditional_rule | LN-CTX-001 | yes |
| SA-012 | no_rubric_rule | — | yes |

Details, skeleton section references and actions are in `integration/skeleton-rule-mapping.json` (`skeleton_assertions`).

## 4. Required sections without a rule

33 required sections have no rubric rule. Of these, 26 are formal elements (headings, addresses, signatures, office records, closing blocks) with no legal requirement established in this project. The other 7 are substantive and deliberately **not** added as rules, because no verified basis is recorded for them in this project. They are listed in `required_section_exceptions` in the mapping file.

## 5. Upstream changes requested from Deva (pending)

These are proposals for the skeleton owner. None has been made or approved.

- **LN-GEN-006** (legal_notice): Make the compliance period a conditional field driven by the applicable statute or contract; do not hard-code 15 or 30 days in every notice.
- **LN-GEN-009** (legal_notice): Add a pre-drafting limitation check (input: cause-of-action date and limitation period). This is a process check, not drafted text. Limitation period depends on the claim; not verified.
- **LN-FMT-001** (legal_notice): Add a reference-number field to the breach, consumer and defamation skeletons (minor; convention).
- **LN-FMT-002** (legal_notice): As for LN-GEN-006: make the period conditional on the demand type.
- **LN-CPC-001** (legal_notice): Add a Section 80 CPC variant with the prescribed particulars (for example name, description, residence, cause of action, relief). Applies only to suits against the Government or a public officer.
- **LN-CPC-002** (legal_notice): Add a Section 80 variant that records the two-month period before institution. Human review of the period and the urgent-relief exception.
- **LN-CPC-003** (legal_notice): Add a conditional urgent-relief note to the Section 80 variant. Human review.
- **LN-PAY-002** (legal_notice): Add a principal and charges breakdown field to the money-recovery and salary skeletons.
- **LN-PAY-003** (legal_notice): Make interest conditional on a contract, a statute (Interest Act 1978 s.3) or a stated claim; keep the calculation period fields.
- **LN-SERVICE-001** (legal_notice): Add a conditional delivery-evidence field where service is legally relevant.
- **LN-CTX-001** (legal_notice): Make the notice period conditional on lease type and the applicable State rent law. Not verified; human review.
- **LN-CTX-002** (legal_notice): Add an IBC s.8 variant that uses the prescribed form (Form 3 or Form 4 under the 2016 Rules; form numbers not verified). Human review.
- **LN-CTX-003** (legal_notice): Add an MSMED variant after the amendment and commencement are verified against official text. Human review.
- **LN-CTX-004** (legal_notice): Add a request-for-reference paragraph and a receipt-date field where the arbitration clause is invoked.
- **S138-004** (sec138_complaint): Replace the 3-month averment with the statutory test in S138-004. Record the RBI direction (S138-012) as a separate, human-reviewed note. Upstream change requested from the skeleton owner.
- **S138-009** (sec138_complaint): Add a conditional bank-memo evidence note. Not required in every complaint; s.146 authority is to_verify.
- **S138-010** (sec138_complaint): Make the s.145 affidavit conditional on the election; keep the verification clause for the complaint itself if separately required. Human review.
- **S138-012** (sec138_complaint): Upstream: separate the bank direction from the statutory test. Advocate review required before any deadline is stated as a requirement.
- **S138-014** (sec138_complaint): Add a conditional interim-compensation paragraph with the statutory ceiling (ceiling to be verified against the amended text).
- **S138-015** (sec138_complaint): Add a conditional BNSS s.223 check. The interaction with NI Act s.145 is unresolved (advocate review).
- **S138-016** (sec138_complaint): Add a conditional synopsis section after the paragraph 36-D text and paragraph 40 scope have been verified against the official PDF. Human review.
- **S138-018** (sec138_complaint): Add an accused contact-details and affidavit paragraph at filing, conditional on the directions' applicability (paragraph 40). Human review.
- **BAIL-003** (regular_bail): Add a provision selector (s.478 bailable; s.480 non-bailable; s.483 High Court or Sessions). Note: s.486 appears in the skeleton but no rubric rule covers it; not added.
- **BAIL-007** (regular_bail): Add a s.483(1) first-proviso branch with the recorded-reasons exception (numbering not verified).
- **BAIL-010** (regular_bail): Make paragraph 4 conditional on the s.480(3) offence classification (text unverified). Human review.
- **BAIL-011** (regular_bail): Add a bond-amount field conditioned on a court-fixed amount (s.484).
- **BAIL-014** (regular_bail): Add a mandatory classification field (bailable or non-bailable) that selects the statutory route.
- **BAIL-015** (regular_bail): Add a conditional s.480(1)(i) and (ii) restrictions check.
- **BAIL-016** (regular_bail): Add a transition check that records the code governing the proceeding (CrPC 1973 or BNSS 2023). Advocate review required (no Supreme Court ruling located).
- **BAIL-017** (regular_bail): Add a special-offence variant with the second-proviso notice (numbering not verified).
- **BAIL-018** (regular_bail): Add a conditional informant-presence check for s.65 and s.70(2) offences. Advocate review (hearing with absent informant).
- **BAIL-019** (regular_bail): Add a s.479 detention calculation with the exception field (conditional).
- **BAIL-020** (regular_bail): Add a bailable-offence route under s.478 that does not require the non-bailable process.

## 6. Questions for Deva

1. Is the three-month averment in the Section 138 skeleton (paragraph 3) intended as a statutory test, or as the RBI bank direction? The rubric treats the statutory test as six months or validity (whichever is earlier) and the bank direction as separate, for human review.
2. Should the s.145 verification affidavit be required in every complaint, or only when the complainant elects affidavit evidence?
3. Is the s.480(3) undertakings paragraph meant for every bail application, or only for offences within s.480(3)?
4. Is there a source for the "no recovery remains" and "no likelihood of absconding" averments that the skeleton treats as mandatory?
5. Which of the skeleton references (for example BNSS s.395 and s.486) are intended, and from which source?
6. Is the repository licensed? Without a licence, the snapshot in this project is for comparison only.

## 7. Questions for advocate review

1. Section 138: does the statutory test (six months or validity) govern, and how does the RBI direction apply (S138-004, S138-012)?
2. Section 138: sequencing of BNSS s.223(1), NI Act s.145 and the Sanjabij Tari directions (S138-015, S138-016, S138-018).
3. Bail: which BNSS provision governs a given offence, and the transitional position under s.531 (BAIL-003, BAIL-014, BAIL-016, BAIL-020).
4. Bail: whether a hearing may proceed where the informant is absent (BAIL-018).
5. Legal notice: whether the Bar Council enrolment averment is a legal requirement or a convention (SA-010).
6. Legal notice: conditions for interest and compliance periods (LN-GEN-006, LN-PAY-003, LN-CTX-001).
7. MSMED and IBC variants: commencement and form requirements (LN-CTX-002, LN-CTX-003).
