# LAW-23 review, 20 December 2026

Version 1.6.3 revises the submission at Git commit 511d262. All 62 existing rule IDs remain. Nine new rules cover drafting and filing details. The three JSON files now specify a default section sequence. A section marked required_by_template is expected in that drafting format. Check the underlying rule, local practice and equivalent layouts before deciding that an omission is material.

| Rubric | Rules | Changes |
| --- | ---: | --- |
| Legal notice | 25 | LN-FMT-003 covers the heading and subject. LN-GEN-007 covers the place of issue where expected. |
| Section 138 complaint | 22 | S138-019 to 022 cover cause title, prayer, execution and conditional verification. Keep filing verification separate from evidence and contact affidavits. |
| Regular bail | 24 | BAIL-021 to 024 cover cause title, prayer, execution and conditional verification. Confirm the governing procedure before evaluating undertakings. |

## Primary text checks

The [rule-by-rule review](../references/source-verification-log.md) checks 38 rules against 34 primary records. All were checked directly, including the BNS offence references for the two special hearing rules. The examples below illustrate selected issues. They do not establish that every amendment, judicial interpretation or local filing rule has been reviewed.

- [Negotiable Instruments Act, sections 138 and 142](https://indiacode.gov.in/server/api/core/bitstreams/82bf1927-5e52-4aab-a876-50552c5952cd/content#page=28) — STAT-NI-1881-S138 and STAT-NI-1881-S142. Check the earlier of six months and instrument validity. For the 30-day demand window use receipt of bank information. Review notice dispatch separately from its printed date. The 15-day payment window runs from receipt by the drawer. Check filing within one calendar month of the cause of action and consider possible condonation separately. Review the collection route and branch for jurisdiction.
- [RBI circular of 4 November 2011](https://www.rbi.org.in/commonman/Upload/English/Notification/PDFs/CVC041111.pdf) — RBI-DIR-2011-251. The operative direction covers instruments dated from 1 April 2012 and specifies three months for the banks addressed. Confirm any superseding direction and bank category. Keep this review separate from the statutory test.
- [BNSS, sections 480, 483 and 531](https://indiacode.gov.in/server/api/core/bitstreams/73f93470-5f6a-4f0f-bc23-1309e32b9554/content#page=162) — STAT-BNSS-2023-S480, STAT-BNSS-2023-S483 and STAT-BNSS-2023-S531. Clarified the prosecutor hearing and notice triggers, the scope of offences including attempts, conspiracy and abetment, and the distinction between conditions under 480(3) and discretion under 483(1)(a). Check the pending proceeding for the savings clause.
- [CrPC, sections 436, 437 and 439](https://indiacode.gov.in/server/api/core/bitstreams/8d43281b-ec6c-4916-abfd-ecc5cf6aea37/content#page=152) — STAT-CRPC-1973. Added the alternative routes for saved proceedings. Check the applicable text, special laws and jurisdictional precedent in transition cases.

## Skeleton comparison

All 11 files match [Deva’s snapshot](https://github.com/DEVA266/drafting-documents/tree/0c38b5267c070174eee2f6d07dac52c14ef78b1f). Of 128 required template sections, 126 now overlap at least one rule, up from 110. Two template conventions have explicit unscored checks. A link can be partial and gives no automatic credit for an entire section. The [compatibility report](../integration/SKELETON_COMPATIBILITY_REPORT.md) gives the current counts, evidence and suggested template changes for each rule.

### Wording review

| Rules | Finding |
| --- | --- |
| LN-GEN-006 and LN-FMT-002 | All nine notices provide a way to express timing. Examples, variables and explicit periods have different meanings. Suitability still depends on the claim. |
| LN-PAY-003 | Property rights are distinct from monetary interest. The recovery and salary demands and tenant consequences contain interest prompts. |
| LN-CTX-001 | The tenant template already distinguishes lease types and allows agreement or State law to govern. |
| LN-PAY-001 to 004 | Use LN-NI-001 for cheque demands. Distinguish the original transfer from instructions for repayment. Property title supports the factual narrative. |
| S138-008 | [Paragraph 7](https://github.com/DEVA266/drafting-documents/blob/0c38b5267c070174eee2f6d07dac52c14ef78b1f/skeletons/sec-138-ni-act-complaint/sec_138_ni_act_complaint.json#L232-L249) covers two routes. Check the account branch and any relevant pending complaint separately. Paragraph 9 only addresses the same cheque. |
| S138-014, S138-020 and SA-012 | [Prayer (c)](https://github.com/DEVA266/drafting-documents/blob/0c38b5267c070174eee2f6d07dac52c14ef78b1f/skeletons/sec-138-ni-act-complaint/sec_138_ni_act_complaint.json#L289) cites section 395 BNSS and a 20% cap under section 143A NI Act. The interim request needs its own condition. Section 395 has no standalone score. |
| S138-022 and BAIL-024 | Both templates require a verification block. The rubric depends on the applicable filing requirements. |
| BAIL-018 | A section 483 heading supplies no informant-attendance check. |
| S138-010 and S138-017 | The separate evidence filing covers sworn facts and exhibits. Its required flag conflicts with conditional use. Complaint verification remains under S138-022. |
| S138-018 | A dispatch method supplies no verified contact details or contact affidavit. This is a missing check. |
| BAIL-016 | The heading and registry form cover code choice in part. The pending-proceeding test is missing. |

The section metric counts only ordered sections. The mapping separately indexes nine accompanying filings and links five of them to relevant rules. A filing link adds no credit to the section count.

The [machine-readable review](../integration/skeleton-rule-mapping.json) records each decision under section_review. Nine openings link to LN-GEN-001 and six fact paragraphs link to LN-GEN-002. The complaint’s presumption paragraph relates to S138-003. Check prior proceedings separately under S138-016 and venue under S138-008. The complaint template still lacks a dedicated synopsis.

| Template | Section | Rule or handling | What to check |
| --- | --- | --- | --- |
| breach of contract | salutation_and_instruction_opening | LN-GEN-001 | Check the identity and address of the contracting client, including an entity name where applicable. Review authority where applicable. Greeting style is unscored. |
| breach of contract | para_2_client_performance | LN-GEN-002 | Identify each relevant obligation, evidence of performance or nonperformance, and payment or performance dates. |
| cheque bounce | salutation_and_instruction_opening | LN-GEN-001 | Confirm the instructing claimant, capacity as payee or holder, address and any entity representative. Review authority where applicable. Greeting style is unscored. |
| consumer complaint | salutation_and_instruction_opening | LN-GEN-001 | Match the consumer and residential address to the instructions. Review authority where applicable. Greeting style is unscored. |
| consumer complaint | para_3_prior_complaint_unresolved | LN-GEN-002 | If customer care was contacted, verify date, ticket reference, response and outstanding issues. Do not assume a complaint was made. |
| defamation | salutation_and_instruction_opening | LN-GEN-001 | Check identity, occupation or designation and address where supplied. Review authority where applicable. Greeting style is unscored. |
| defamation | para_2_publication_and_falsity | LN-GEN-002 | Check the alleged audience or platform and the client’s position on falsity. Distinguish allegations from findings. |
| defamation | para_3_reputational_harm | LN-GEN-002 | Connect each claimed reputational or business effect to a specific supported incident. |
| general | salutation | Unscored | Review the greeting for fit with the addressee. Allow equivalent forms. A greeting alone does not establish party identity. |
| general | instruction_opening | LN-GEN-001 | Check capacity to give instructions, client identity, address and relevant parentage. Confirm authority to serve the notice. Review authority where applicable. Greeting style is unscored. |
| general | para_4_cause_of_action_and_harm | LN-GEN-002 | Check the triggering event, accrual date and particular loss or harm asserted. |
| general | para_7_office_record | Unscored | Confirm retention with the sender before including an office-copy statement. If unknown, request confirmation or omit the assertion. |
| money recovery | salutation_and_instruction_opening | LN-GEN-001 | Identify the instructing creditor and address. Review authority where applicable. Greeting style is unscored. |
| money recovery | para_2_repayment_promise_and_default | LN-GEN-002 | Check the agreed due date, relevant reminders and payment history before alleging default. |
| property dispute | salutation_and_instruction_opening | LN-GEN-001 | Identify the client giving instructions in the property matter. Review authority where applicable. Greeting style is unscored. |
| salary non payment | salutation_and_instruction_opening | LN-GEN-001 | Confirm the employee, designation, joining date and any actual end date. Do not infer separation. Review authority where applicable. Greeting style is unscored. |
| tenant eviction | salutation_and_instruction_opening | LN-GEN-001 | Match the landlord or owner, representative capacity and precise leased premises. Review authority where applicable. Greeting style is unscored. |
| sec 138 ni act complaint | para_9_presumptions_and_non_duplication | S138-003 | Review the two rebuttable presumptions under the debt rule. Separately use S138-016 to compare prior matters in the synopsis with records for this instrument. Neither the invocation nor a negative declaration is a separate scored requirement. The synopsis itself is still absent from the template. |

## Source review limits

The 33 other rules are drafting recommendations. The legal review adds context for pending cases under BNSS section 479, subsequent complaints under NI Act section 142A(2), rebuttable presumptions and changes of management. These are instructions for review. The automatic checker cannot establish a party’s authority, an earlier case, an actual transfer of control or whether a copy was retained. Confirm disputed facts and local procedural requirements independently.
