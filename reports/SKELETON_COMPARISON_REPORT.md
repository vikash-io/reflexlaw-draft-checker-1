> **Restructuring note (15 December 2026):** files now live in the repository layout described in `README.md`. Rubric files and rule IDs are unchanged. Deva's skeletons are referenced by path (see `skeletons/PROVENANCE.json`), not copied. Source IDs are in `references/references.json`. No verification status was changed by the restructuring, and no source is marked verified.

# LAW-23 Skeleton Comparison Report

Date: 15 December 2026. Project: `reflexlaw-draft-checker`. Status: comparison only. No rubric, rule ID or version was changed.

## 1. Executive Summary

- **Repository inspected:** `DEVA266/drafting-documents`, branch `main`, commit `0c38b5267c070174eee2f6d07dac52c14ef78b1f`. Read-only shallow clone (depth 1). Git LFS objects were not fetched.
- **Skeletons inspected: 11.** Nine Legal Notice skeletons (the general skeleton plus eight specialised: breach of contract, cheque bounce, consumer complaint, defamation, money recovery, property dispute, salary non-payment, tenant eviction), one Section 138 complaint skeleton, and one regular bail skeleton.
- **Source catalogues read:** the three JSON and three plain-text files in `corpus/`. The six PDFs in `corpus/PDF-sources/` were not opened. Catalogue sources are reference material and were not treated as legal authority.
- **Rubrics compared: 3 files, 62 rules** (`legal_notice.json` 24; `sec138_complaint.json` 18; `regular_bail.json` 20).
- **Overall compatibility:**
  - Legal Notice: **Partially aligned.** 9 of 24 rules match; 5 partial; 4 discrepancies; 6 missing.
  - Section 138: **Not aligned.** 7 of 18 match; 5 partial; 3 discrepancies (one critical: presentment period); 3 missing.
  - Regular Bail: **Not aligned.** 6 of 20 match; 6 partial; 2 discrepancies; 6 missing (including all bailable-offence and s.483 proviso checks).
- **Discrepancy register:** 37 entries. Critical 4, Major 20, Minor 10, Informational 3.
- **Limit of this comparison:** it compares skeletons with the rubrics. It does not verify either against primary law. India Code and the RBI site were not accessible in this session, so the rubrics' statutory statements are unverified (see section 7).

## 2. Legal Notice Comparison

Skeletons compared: `legal_notice_general.json` (general) and the eight specialised skeletons. Specialised skeletons were checked against the rules they bear on, and not imposed on all notices. The cheque-bounce skeleton is the only one aligned with a s.138 demand (LN-NI-001). The money-recovery, breach and tenant skeletons are checked only for the rules on payment, contract and tenancy respectively. Skeletons with no matching rule (consumer, defamation, property, salary) were reviewed for reverse coverage.

### 2.1 Rule-by-rule

| Rule ID | Skeleton path / section | Match status | Findings | Recommended action |
|---|---|---|---|---|
| LN-GEN-001 | general / addressee_block, instruction_opening | Match | Recipient and client identified with parentage and address. Sender block is optional. | None |
| LN-GEN-002 | general / para_2_facts_grievance | Match | Chronological facts required. | None |
| LN-GEN-003 | general / para_5_specific_demand | Match | Demand clause and relief are required. | None |
| LN-GEN-004 | general / para_3_legal_position | Match | Legal basis required; no statute is hard-coded. | None |
| LN-GEN-005 | general / section order | Match | Order follows the convention in the rubric. | None |
| LN-GEN-006 | general / para_5 (b) | **Discrepancy** (D-02) | Skeleton makes a compliance period mandatory for every notice ("within [N] days"). Rubric treats it as conditional on the applicable law. | Make the period conditional; keep it where a statute or contract fixes it. Advocate review. |
| LN-GEN-007 | general / signature_and_advocate_details | **Discrepancy** (D-03) | Mandatory averment that the Bar Council enrolment number authenticates the notice. Rubric says this is not a universal requirement. | Make enrolment details a drafting option, not an averment. Advocate review. |
| LN-GEN-008 | all LN skeletons | Match | No affidavit or verification is required. This matches the rubric. | None |
| LN-GEN-009 | none | **Missing** (D-01) | No skeleton addresses limitation or the statutory starting event. | Add a limitation check or instruction. Identify the applicable provision first. Advocate review. |
| LN-FMT-001 | general (none); other skeletons | Partial (D-14) | Reference number absent from the general skeleton, but present in several specialised ones. | Add an optional reference-number field to the general skeleton. |
| LN-FMT-002 | general / para_5 (b) | Match | Compliance period appears in the demand. | None |
| LN-CPC-001 | none | **Missing** (D-04) | No government or public-officer notice variant. The s.80(1) particulars are not covered. | Decide whether a variant is intended. Verify s.80 text first. |
| LN-CPC-002 | none | **Missing** (D-04) | Two-month waiting period not reflected. | As above. |
| LN-CPC-003 | none | **Missing** (D-04) | Urgent-relief leave not reflected. | As above. |
| LN-PAY-001 | money-recovery / para_1 | Match | Transaction, amount, date and proof required. | None |
| LN-PAY-002 | money-recovery / para_1, para_4 | Partial (D-05) | No breakdown of principal, payments received, outstanding balance or charges. | Add a breakdown field. |
| LN-PAY-003 | money-recovery / para_4 | **Discrepancy** (D-06); breach / para_4 (D-07) | Money-recovery mandates an interest rate and start date with no check of contractual basis or the written-notice condition in s.3(1)(b). Breach skeleton asserts liability under ss.73 and 74 with no caution about penalties. | Make interest conditional on a stated basis. Add the rubric's s.73/74 caution. Advocate review. |
| LN-PAY-004 | money-recovery / para_4, para_5 | Match | Payment mode and consequences required. | None |
| LN-NI-001 | cheque-bounce / paras 2, 3, 4 | Partial (D-12, D-13) | Notice requires the cheque details, a 30-day window and a 15-day payment period. The skeleton says the notice must be "dispatched" within 30 days, where the rubric says "issued". It also refers to presentment "within its validity period" without the six-month test, and adds a penalty warning the rubric does not cover. | Align the wording with the rubric. Confirm the penalty warning. Advocate review. |
| LN-SERVICE-001 | general / mode_of_dispatch | Partial (D-15) | Mode of dispatch is mandatory for every notice, and the rubric makes it conditional. No skeleton requires retention of postal or courier evidence. | Make service conditional. Add an evidence-retention step. |
| LN-CTX-001 | tenant-eviction / paras 2, 3 | **Discrepancy** (D-08) | Skeleton states 15 days "for month-to-month residential/other leases". Rubric says 15 days for any other purpose. The skeleton also requires Registered Post under s.106(4). The rubric says only that service must be in a manner s.106(4) allows. | Align the period wording. Make the mode a choice. Verify s.106 and the State rent law. Advocate review. |
| LN-CTX-002 | none | **Missing** (D-09) | No IBC demand-notice variant. Form 3 / Form 4 not covered. | Decide whether a variant is intended. Verify the IBC rules. |
| LN-CTX-003 | none | **Missing** (D-10) | No MSMED variant. Other skeletons give interest and timelines with no MSMED check. | Decide whether a variant is intended. Verify the amended Act first. |
| LN-CTX-004 | breach / para_6 | Partial (D-11) | Arbitration is an alternative to suit, with no express request that the dispute be referred and no receipt date. | Add the request and receipt-date element. |

### 2.2 Missing rubric coverage (Legal Notice)

- LN-GEN-009 (critical, no skeleton).
- LN-CPC-001 to 003 (no government-notice variant).
- LN-CTX-002 (IBC) and LN-CTX-003 (MSMED): no variant.

### 2.3 Missing skeleton fields (Legal Notice, reverse)

- Consumer, defamation, property and salary skeletons refer to Consumer Protection Act 2019, BNS s.356, Transfer of Property Act / Specific Relief Act, and Code on Wages 2019 s.17. The rubric has no rule for those. Each is listed as informational (D-26 / see section 5) and is unverified.
- Salary skeleton: mandatory averment that withholding wages beyond the statutory period is illegal. Not in the rubric. Needs verification.

### 2.4 Conditional rules not represented

- LN-GEN-006, LN-GEN-008, LN-GEN-009, LN-CPC-001 to 003, LN-CTX-001 to 003, LN-SERVICE-001: conditional in the rubric. In the skeletons they are either unconditional (GEN-006, GEN-007, SERVICE-001) or absent (GEN-009, CPC, IBC, MSMED).

### 2.5 Section-order differences

- The general skeleton's order (header, date, dispatch, addressee, subject, salutation, instruction, paragraphs 1 to 7, sign-off) matches the rubric's conventional sequence (LN-GEN-005). No statutory section order is involved.
- The cheque skeleton places the demand (para 4) after the statutory-penalty warning (para 3). This is a drafting choice; it does not affect any rubric rule.

## 3. Section 138 Complaint Comparison

Skeleton: `sec_138_ni_act_complaint.json` (sections 1 to 15).

| Rubric rule ID | Skeleton section / field | Match status | Findings | Recommended action |
|---|---|---|---|---|
| S138-001 | memo_of_parties; para_1 | Match | Complainant as payee or holder in due course is a mandatory averment. | None |
| S138-002 | para_2 (cheque number, date, amount, drawee bank and branch) | Match | Drawer identified in memo of parties. | None |
| S138-003 | para_2 | Match | Legally enforceable debt is a mandatory averment. | None |
| S138-004 | para_3 (mandatory averment) | **Discrepancy** (D-16) | Skeleton states the cheque must be presented "within its validity period (3 months from the date of issue)". The rubric's statutory test is six months from drawing or the validity period, whichever is earlier. The three-month figure is the unverified RBI presentment direction (S138-012). The corpus does not source it. | Replace with the six-month / validity test. Remove the three-month figure unless confirmed. Advocate review. |
| S138-005 | para_4 (mandatory averment) | Match | 30-day notice window is stated. | None |
| S138-006 | para_4, para_5 | Match | 15-day payment period and cause of action after its expiry. | None |
| S138-007 | para_8 | Match | One-month filing and condonation are covered. | None |
| S138-008 | para_7 | Partial (D-24) | s.142(2) branch test is correct. The Explanation (deemed delivery for collection at any branch) is not reflected. | Add the Explanation. |
| S138-009 | list_of_documents; para_3 | Partial (D-22) | Bank return memo is listed. No check of the official dishonour mark or of particulars matching the cheque. The single-judge Kerala decision is not reflected (and is persuasive only). | Add the mark and particulars check. Keep the decision as persuasive only. |
| S138-010 | evidence_affidavit_sec_145 (required: true) | **Discrepancy** (D-19) | Skeleton makes the affidavit mandatory. Rubric makes it conditional on the complainant electing affidavit evidence. Skeleton calls it "pre-summoning", which interacts with the unresolved BNSS s.223 sequence (S138-015). | Make the affidavit conditional. Advocate review. |
| S138-011 | para_3 (reason quoted from memo) | Partial (D-25) | Reason is recorded. It is not checked against the s.138 grounds (insufficient funds or excess over arrangement). | Add the check. |
| S138-012 | para_3 (mandatory averment) | **Discrepancy** (D-16) | Same defect as S138-004. The skeleton presents the unverified RBI presentment period as a statutory requirement. | Remove or flag the three-month figure for human review. Do not present it as statutory. |
| S138-013 | para_6 (conditional) | Partial (D-21) | Mandatory averment of "in charge and responsible" with roles is present. The provisos to s.141(1) (lack of knowledge or due diligence; government-nominee directors) are not reflected. The drafting note extends the rule to LLPs, which needs review. | Add the provisos and the per-person facts. Advocate review on LLP coverage. |
| S138-014 | prayer (c) | Partial (D-23) | Interim compensation up to 20% under s.143A is requested. The rubric's "may" (not automatic) and the sixty-day payment window are not reflected. | Add the conditions to the prayer or a note. |
| S138-015 | none (applicable_statutes lists s.223 BNSS) | Missing (D-20) | No examination-on-oath step. The skeleton's pre-summoning affidavit takes a position on the unresolved sequence. | Flag for advocate review. Do not add or omit the step until resolved. |
| S138-016 | none | Missing (D-17) | No synopsis section, in the format the rubric reports for para 36-D. Applicability to all complaints is unresolved (para 40). | Confirm applicability. Verify the official PDF before adding headings. |
| S138-017 | evidence_affidavit; verification_affidavit | Match | Verification affidavit covers the complaint's truth. Consistency check is a process step. | None |
| S138-018 | none | Missing (D-18) | No accused contact details or affidavit verifying them (para 36-A). Applicability unresolved. | Confirm applicability. Add the field if confirmed. |

### 3.1 Reverse coverage (Section 138)

Skeleton items with no rubric rule: presumptions under ss.118 and 139 (para 9); declaration of no prior complaint (para 9); company-as-Accused-No.1 averment (memo of parties); list of witnesses, index, list of documents, vakalatnama, board resolution; prayer (a) to (d), including summary trial under s.143 and compensation under s.395 BNSS. The s.395 BNSS reference is unverified. These are informational (D-26) and should be reviewed by the advocate before any rubric change.

## 4. Regular Bail Comparison

Skeleton: `regular_bail_application.json` (sections 1 to 11, with three variants: magistrate s.480, sessions s.483, high court s.483).

| Rubric rule ID | Skeleton section / field | Match status | Findings | Recommended action |
|---|---|---|---|---|
| BAIL-001 | court_and_case_header; memo_of_parties_and_fir_particulars | Match | Court, FIR, police station and offences covered. | None |
| BAIL-002 | para_1 | Match | Applicant, custody and arrest date covered. | None |
| BAIL-003 | applicable_statutes; variants | Partial (D-27) | Variants cover ss.480 and 483 only. No bailable-offence (s.478) route. | Add the classification step (see BAIL-014). |
| BAIL-004 | para_3 | Partial (D-36) | Prosecution allegations covered. No field for the specific role attributed to the applicant. | Add a role field. |
| BAIL-005 | para_3 (grounds); mandatory averments | **Discrepancy** (D-30) | Mandatory averments require asserting that custodial interrogation is not required, that no recovery remains, and that there is no flight risk. The rubric says not to invent grounds the record does not support. | Make each ground conditional on the record. |
| BAIL-006 | para_3 (PP notice or hearing note for 7+ years) | Partial (D-34) | Included in must-contain, with no conditional marker. The proviso ordinal is unverified in the rubric. | Mark as conditional. |
| BAIL-007 | none | **Missing** (D-28) | No s.483(1) first-proviso PP notice (High Court or Sessions; offences triable only by Sessions or life imprisonment), including the "not practicable" recorded-reasons exception. | Add the notice step. Verify the official BNSS numbering first. |
| BAIL-008 | para_3 (custody duration) | Match | Custody duration covered. | None |
| BAIL-009 | para_2 | Match | Antecedents and pending cases covered. | None |
| BAIL-010 | para_4 (undertakings under s.480(3)) | **Discrepancy** (D-29) | Undertakings are mandatory for every application. The rubric makes them conditional on the offence threshold. The five undertakings are not verified against clauses (a) to (c). | Make the undertakings conditional on s.480(3) applying. Verify the clauses. Advocate review on the threshold. |
| BAIL-011 | none | Missing (D-35) | No bond-amount check against the s.484 standard. | Add an optional bond-amount note. |
| BAIL-012 | para_5 | Match | Readiness to furnish bond and sureties covered. | None |
| BAIL-013 | para_2 | Match | Prior bail applications covered. | None |
| BAIL-014 | none | **Missing** (D-27) | No bailable or non-bailable classification step. Skeleton applies ss.480 and 483 only. | Add the classification step and route to s.478. |
| BAIL-015 | para_3 (proviso exceptions) | Partial (D-31) | Child, woman, sick or infirm exceptions are mentioned. The s.480(1)(i) and (ii) restrictions and the previous-conviction check are not. | Add the restriction check. |
| BAIL-016 | variants (title mentions "pre-July 2024 CrPC section") | Partial (D-32) | Title note only. No savings check under s.531(2)(a). | Add the advocate-review flag. |
| BAIL-017 | none | **Missing** (D-28) | No s.483(1) second-proviso notice for BNS s.65 or s.70(2) offences, including the fifteen-day requirement. | Add the notice step. Verify the official text. |
| BAIL-018 | none | **Missing** (D-28) | No check of informant presence under s.483(2). The unresolved hearing-proceeds question is not flagged. | Add the hearing-stage check and the advocate-review flag. |
| BAIL-019 | para_3 (s.479 mention) | Partial (D-33) | Mentioned "if applicable". No one-half or one-third calculation and no exception check. | Add the calculation prompt. |
| BAIL-020 | none | **Missing** (D-27) | No bailable-offence entitlement under s.478. | Add the s.478 route. |

### 4.1 Reverse coverage (Regular Bail)

Skeleton items with no rubric rule: Form 45 post-grant bail bond and surety solvency; s.486 BNSS surety declaration; registry particulars proforma; annexures (FIR, arrest memo, charge-sheet, jail custody certificate); pairokar verification affidavit; "non-requirement of custodial interrogation" and "cooperation" as grounds (see D-30). The former-section labels (436A, 441A) are unverified. These are informational (D-37).

## 5. Discrepancy Register

| ID | Document Type | Rubric Rule ID | Skeleton Path/Section | Discrepancy | Severity | Suggested Action |
|---|---|---|---|---|---|---|
| D-01 | Legal Notice | LN-GEN-009 | all LN skeletons | No limitation check in any skeleton. | Critical | Add limitation check; identify provision first. Advocate review. |
| D-02 | Legal Notice | LN-GEN-006 | general / para_5 | Compliance period mandatory for all notices. | Major | Make conditional. |
| D-03 | Legal Notice | LN-GEN-007 | general / signature block; other LN skeletons | Bar Council enrolment number presented as a mandatory averment. | Major | Make a drafting option. Advocate review. |
| D-04 | Legal Notice | LN-CPC-001, 002, 003 | none | No government or public-officer variant. Rules are critical but scope is limited to government suits. | Major | Confirm if a variant is intended. |
| D-05 | Legal Notice | LN-PAY-002 | money-recovery | No breakdown of payments and outstanding balance. | Major | Add breakdown field. |
| D-06 | Legal Notice | LN-PAY-003 | money-recovery / para_4 | Interest rate and start date mandatory without contractual or written-notice check. | Major | Make conditional. Advocate review. |
| D-07 | Legal Notice | LN-PAY-003 | breach / para_4 | Ss.73 and 74 asserted as liability without penalty caution. | Major | Add caution. Advocate review. |
| D-08 | Legal Notice | LN-CTX-001 | tenant-eviction / paras 2, 3 | Period narrowed to month-to-month; Registered Post required. | Major | Align; verify s.106 and State law. |
| D-09 | Legal Notice | LN-CTX-002 | none | No IBC demand-notice variant. | Major | Confirm if intended. |
| D-10 | Legal Notice | LN-CTX-003 | none | No MSMED variant; other skeletons give interest and timelines with no MSMED check. | Major | Confirm if intended; verify amended Act first. |
| D-11 | Legal Notice | LN-CTX-004 | breach / para_6 | Arbitration as alternative to suit without a request or receipt date. | Major | Add request and receipt-date element. |
| D-12 | Legal Notice | LN-NI-001 | cheque-bounce / para 2 | "Dispatched" within 30 days, where rubric says "issued". | Minor | Align wording. Advocate review. |
| D-13 | Legal Notice | LN-NI-001 | cheque-bounce / paras 2, 3 | "Validity period" without six-month test; penalty warning not in rubric. | Informational | Verify penalty wording; align presentment wording. |
| D-14 | Legal Notice | LN-FMT-001 | general | No reference-number field. | Minor | Add optional field. |
| D-15 | Legal Notice | LN-SERVICE-001 | general / mode_of_dispatch; all LN | Service mandatory; no evidence retention. | Minor | Make conditional; add evidence step. |
| D-16 | Section 138 | S138-004, S138-012 | sec-138 / para_3 | Three-month validity presented as statutory; rubric says six months or validity; RBI figure unverified and unsourced in corpus. | Critical | Replace with statutory test; flag RBI figure for human review. |
| D-17 | Section 138 | S138-016 | none | No synopsis (para 36-D); applicability unresolved. | Major | Confirm applicability; verify PDF. |
| D-18 | Section 138 | S138-018 | none | No accused contact details or affidavit (para 36-A). | Major | Confirm applicability; add if confirmed. |
| D-19 | Section 138 | S138-010 | evidence_affidavit_sec_145 | Affidavit mandatory; rubric conditional. | Major | Make conditional. Advocate review. |
| D-20 | Section 138 | S138-015 | none | No s.223 BNSS step; pre-summoning affidavit takes an unresolved position. | Major | Advocate review before any change. |
| D-21 | Section 138 | S138-013 | para_6 | s.141(1) provisos not reflected; LLP coverage in drafting note. | Major | Add provisos; advocate review on LLPs. |
| D-22 | Section 138 | S138-009 | list_of_documents; para_3 | No official-mark or particulars check on bank memo. | Minor | Add check. |
| D-23 | Section 138 | S138-014 | prayer (c) | s.143A "may" and sixty-day conditions not reflected. | Minor | Add conditions. |
| D-24 | Section 138 | S138-008 | para_7 | Explanation to s.142(2) not reflected. | Minor | Add Explanation. |
| D-25 | Section 138 | S138-011 | para_3 | Dishonour reason not checked against s.138 grounds. | Minor | Add check. |
| D-26 | Section 138 | none (reverse) | prayer (c); para 9; memo of parties | Items with no rubric rule: s.395 BNSS compensation (unverified), ss.118 and 139 presumptions, s.143 summary trial, company-as-Accused-No.1 averment. | Informational | Review by advocate; consider adding rules. |
| D-27 | Regular Bail | BAIL-003, BAIL-014, BAIL-020 | applicable_statutes; variants | No bailable route (s.478); no classification step. | Critical | Add classification and s.478 route. |
| D-28 | Regular Bail | BAIL-007, BAIL-017, BAIL-018 | none | No s.483(1) PP-notice provisos and no s.483(2) informant presence step. | Critical | Add steps; verify official text; advocate review on presence question. |
| D-29 | Regular Bail | BAIL-010 | para_4 | s.480(3) undertakings mandatory for all applications; rubric conditional; clauses unverified. | Major | Make conditional. Verify clauses. Advocate review. |
| D-30 | Regular Bail | BAIL-005 | para_3; mandatory averments | Mandatory assertion of grounds the record may not support. | Major | Make grounds conditional on record. |
| D-31 | Regular Bail | BAIL-015 | para_3 | s.480(1)(i) and (ii) restrictions and previous-conviction check not covered. | Major | Add check. |
| D-32 | Regular Bail | BAIL-016 | variants (title note) | Governing-code savings check (s.531(2)(a)) absent. | Major | Add advocate-review flag. |
| D-33 | Regular Bail | BAIL-019 | para_3 | s.479 threshold calculation and exceptions not covered. | Major | Add calculation prompt. |
| D-34 | Regular Bail | BAIL-006 | para_3 | PP hearing item not marked conditional. | Minor | Mark conditional. |
| D-35 | Regular Bail | BAIL-011 | none | Bond-amount (s.484) check absent. | Minor | Add optional note. |
| D-36 | Regular Bail | BAIL-004 | para_3 | No field for attributed role. | Minor | Add role field. |
| D-37 | Regular Bail | none (reverse) | accompanying_filings; para_5 | Form 45, s.486 declaration, former-section labels (436A, 441A): no rubric rule; unverified. | Informational | Verify; consider adding rules. |

Totals: Critical 4 (D-01, D-16, D-27, D-28). Major 20. Minor 10. Informational 3 (D-13, D-26, D-37).

## 6. Recommendations

### 6.1 Rubric corrections (for the project; not made in this task)

- LN-GEN-006, LN-GEN-007, LN-SERVICE-001: confirm conditional or convention classification after advocate review.
- LN-CTX-001: confirm the 15-day scope ("any other purpose") and the s.106(4) mode wording against official text.
- S138-004 and S138-012: keep the RBI three-month figure flagged; state the statutory test clearly.
- BAIL-010: confirm the s.480(3) threshold scope against official text.
- The rubric's own unverified statutory statements remain to be verified (see section 7).

### 6.2 Skeleton corrections for Deva

- Section 138, para 3: replace "3 months from the date of issue" with the six-month / validity test. Remove the three-month figure unless confirmed.
- Section 138, evidence affidavit: make conditional.
- Regular Bail: add classification and s.478 route; add s.483(1) provisos and s.483(2) informant check; make s.480(3) undertakings conditional; make grounds conditional on record.
- Legal Notice general: make compliance period and enrolment number conditional or optional.
- Tenant eviction: align the 15-day scope and make registered post one permitted option.
- Breach: add penalty caution to ss.73 and 74; add arbitration request element.
- Money recovery: make interest conditional on a stated basis; add payments and balance breakdown.
- Add a government-notice variant (CPC s.80), an IBC variant and an MSMED variant, if intended.
- Add a limitation check (LN-GEN-009).

### 6.3 Legal questions needing advocate review

1. Whether any limitation provision must be stated in each notice type (LN-GEN-009).
2. Whether the three-month RBI presentment period applies, and whether it limits "validity period" under s.138 proviso (a) (S138-004, S138-012).
3. Whether the s.145 affidavit should be mandatory in pre-summoning evidence while BNSS s.223 sequencing is unresolved (S138-010, S138-015).
4. Whether the synopsis (S138-016) and accused contact affidavit (S138-018) apply to all complaints, given para 40.
5. Whether s.141 applies to LLPs, and the scope of the s.141(1) provisos (S138-013).
6. Whether the s.480(3) undertakings apply only to offences above the threshold (BAIL-010).
7. Whether the governing code for a bail application filed after 1 July 2024 in an earlier-registered case is settled (BAIL-016).
8. Whether a s.483(2) hearing may proceed when the informant was notified and did not appear (BAIL-018).
9. Whether MSMED and IBC variants should go to the advocate for notice-type classification.
10. Whether a cheque notice must be "issued" or "dispatched" within thirty days (LN-NI-001).

### 6.4 Questions to send to Deva

1. Source for the "3 months from the date of issue" validity statement in the Section 138 skeleton (para 3)?
2. Is a government or public-officer notice variant (CPC s.80) intended?
3. Is a limitation check planned for legal notices (LN-GEN-009)?
4. Is a bailable-offence (s.478) route intended in the regular bail skeleton?
5. Are the s.483(1) provisos and s.483(2) informant check planned?
6. Are the s.480(3) undertakings meant to apply to every application?
7. Are the synopsis and accused-contact requirements intended for all complaints?
8. What is the source for the s.395 BNSS compensation reference and the ss.118 and 139 presumption paragraph?
9. Is the LLP coverage in the s.141 drafting note intended?
10. Are IBC and MSMED variants planned?

### 6.5 Technical integration suggestions

- Map each skeleton section to rubric rule IDs in a shared field, so the comparison can be re-run automatically.
- Treat skeleton `required` as a template requirement only. The skeleton JSON uses `required` for section presence, not statutory compulsion.
- Add a validator check that skeleton mandatory averments reference a rubric rule whose requirement level is mandatory or conditional.
- `skeletons/legal-notice/legal_notice_general.json` starts with a UTF-8 byte-order mark and contains double-encoded text (for example `â€”` where an em dash is meant, in section titles and the subject-line format). Load it with `utf-8-sig`, and correct the encoding in Deva's source. The other ten skeleton files have no BOM.

## 7. Final Assessment

| Document type | Classification | Evidence |
|---|---|---|
| Legal Notice (24 rules; 9 skeletons) | **Partially aligned** | 9 match, 5 partial, 4 discrepancies, 6 missing. Cheque skeleton aligns with LN-NI-001. Limitation, government, IBC and MSMED coverage absent. Several universal mandatory items conflict with conditional rules. |
| Section 138 complaint (18 rules; 1 skeleton) | **Not aligned** | 7 match, 5 partial, 3 discrepancies, 3 missing. Critical presentment discrepancy (S138-004 and S138-012): skeleton presents the unverified three-month RBI figure as the validity limit. |
| Regular bail (20 rules; 1 skeleton) | **Not aligned** | 6 match, 6 partial, 2 discrepancies, 6 missing. No bailable route; no s.483(1) provisos; no s.483(2) step; s.480(3) undertakings universal. |

**Unable to assess (in part):** the legal correctness of the rubrics' statutory statements. India Code and the RBI site were not accessible in this session. The rubrics' statutory claims are unverified (see the verification register, batch 1, and its discrepancy report). This comparison measures skeleton against rubric only.

**Verification limits.** The skeleton JSON contains no statutory text. Its references are third-party templates (Vakiltech, Scribd, LawCentral and similar). The corpus PDFs were not opened.

## 8. Verification of Project Files (Phase 6)

1. Original rubric files unchanged. SHA-256 prefixes match values recorded earlier: `legal_notice.json` 502f67822bd83a03, `sec138_complaint.json` 6d2e4b909e3fbf3b, `regular_bail.json` 39940ba6af5db786.
2. All 62 rule IDs intact (validator: unique IDs 62).
3. Validation: `python3 -I tests/validate_rubrics.py` with the system `python3` fails with an import error (`jsonschema` 3.2 lacks `Draft202012Validator`). Under the scratch venv with jsonschema 4.26 (`$HOME/law23_sources/venv/bin/python -I tests/validate_rubrics.py`): **3 files, 62 rules, 0 errors**, exit 0.
4. Skeletons inspected: **11** (9 Legal Notice, 1 Section 138, 1 regular bail).
5. Discrepancy count by severity: **Critical 4; Major 20; Minor 10; Informational 3** (total 37).