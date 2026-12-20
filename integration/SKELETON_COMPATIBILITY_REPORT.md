# LAW-23 template compatibility

[Upstream revision 0c38b52](https://github.com/DEVA266/drafting-documents/tree/0c38b5267c070174eee2f6d07dac52c14ef78b1f) · [Mapping](skeleton-rule-mapping.json) · [Rubric review](../reports/LAW23_REVIEW.md)

Each rule gets one compatibility rating. A partial match needs more information. An applicability conflict means the template imposes a broader requirement than the rule. These ratings describe template prompts. They do not measure the accuracy of generated drafts.

| Document | Rules | Compatible | Partial | Applicability conflict | Missing coverage | Missing variant |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Notice | 25 | 10 | 9 | 1 | 0 | 5 |
| Complaint | 22 | 10 | 4 | 5 | 3 | 0 |
| Bail | 24 | 9 | 9 | 2 | 3 | 1 |
| Total | 71 | 29 | 22 | 8 | 6 | 6 |

Rules overlap 126 of 128 required ordered sections. The greeting and office-copy statement receive unscored review. Separate links refer to 5 of 9 accompanying filings. Filings are excluded from the ordered-section calculation.

## Notice periods

| Variant | Template wording | Days |
| --- | --- | ---: |
| breach of contract | typical | 15 |
| cheque bounce | statutory demand | 15 |
| consumer complaint | typical | 30 |
| defamation | specified | 15 |
| general | variable | — |
| money recovery | typical | 15 |
| property dispute | example | 15 |
| salary non payment | specified | 15 |
| tenant eviction | lease expiry | — |

## Rule review

| Rule | Assessment | Evidence |
| --- | --- | --- |
| LN-GEN-001 | Compatible | All nine variants identify the recipient and include a client opening. The general variant also offers an optional sender block. Confirm the identity and authority of the instructing party. |
| LN-GEN-002 | Compatible | All variants request facts. The property notice asks for title and possession as well as interference. Match the narrative, performance, default and any harm to the instructions. |
| LN-GEN-003 | Compatible | Demand section is required in every Legal Notice skeleton. |
| LN-GEN-004 | Compatible | Legal-basis section is required in every Legal Notice skeleton; statutes listed in applicable_statutes vary by skeleton. |
| LN-GEN-005 | Compatible | Each variant orders the addressee, material facts, legal basis, demand and consequences. The general notice also describes harm after the legal position. |
| LN-GEN-006 | Partial | The general notice leaves the period open. Breach, consumer and recovery suggest typical periods. Property gives an example. Salary and defamation specify 15 days. Cheque demand runs from receipt and tenancy refers to expiry. The wording alone cannot establish suitability for the facts. |
| LN-GEN-007 | Compatible | All notice variants include a date, addressee details and authentication. Dispatch mode is a separate issue under LN-FMT-001. |
| LN-GEN-008 | Compatible | Eight variants list enclosures outside the ordered sections. The general variant has no such list. No notice calls for a universal affidavit or verification. Check any case-specific formalities separately. |
| LN-GEN-009 | Partial | The cheque notice connects receipt of bank information to dispatch within 30 days and requires payment within 15 days of receipt of notice. The templates lack a general claim-specific limitation check. |
| LN-FMT-001 | Partial | Cheque, property and tenant letterheads allow a reference number if maintained. The salary heading mentions a reference but lacks a dedicated value. Breach, consumer and defamation give an address without an explicit dispatch mode. |
| LN-FMT-002 | Compatible | Each demand supplies a period, a field for the period or a reference to expiry. This covers the formatting convention. LN-GEN-006 evaluates suitability separately. |
| LN-CPC-001 | Missing variant | No skeleton covers a notice to the Government or a public officer under CPC s.80. |
| LN-CPC-002 | Missing variant | No skeleton records the two-month waiting period under CPC s.80(1). |
| LN-CPC-003 | Missing variant | No skeleton covers the leave-to-sue exception for urgent relief under CPC s.80(2). |
| LN-PAY-001 | Partial | The general background and the agreement, purchase, advance, employment and tenancy particulars identify possible bases for recovery. Check the debt and outstanding terms against the facts. Cheque demands follow LN-NI-001. |
| LN-PAY-002 | Partial | The recovery demand identifies principal and interest. Salary and tenancy specify components and arrears. The prompts do not consistently reconcile amounts due with payments already received. |
| LN-PAY-003 | Applicability conflict | Recovery and salary demands specify interest. Tenant consequences include it with arrears and damages. These prompts can assume a claim without its basis. A third-party right or encumbrance in the property demand has no financial-interest role. Cheque extras are optional and follow LN-NI-001. The breach, consumer and defamation demands separately seek compensation or damages. |
| LN-PAY-004 | Partial | The salary demand specifies payment modes. The recovery background records how money was advanced. Its demand omits repayment instructions. Consequences appear separately. Cheque demands follow LN-NI-001. |
| LN-NI-001 | Compatible | The cheque notice records the instrument, dishonour and receipt of bank information. It ties dispatch to 30 days from that receipt and demands the exact cheque amount within 15 days of receipt of notice. |
| LN-SERVICE-001 | Partial | Six variants specify a dispatch method. Breach, consumer and defamation give postal addresses. A dispatch deadline alone does not show delivery. |
| LN-CTX-001 | Compatible | The termination paragraph distinguishes 15 days for monthly residential or other leases from six months for agricultural or manufacturing leases. It allows agreement or State rent law to govern and refers to receipt. Check the applicable terms, service and actual dates manually. |
| LN-CTX-002 | Missing variant | No insolvency demand-notice variant exists among the nine Legal Notice skeletons. |
| LN-CTX-003 | Missing variant | The nine notices have no dedicated MSMED variant. See LN-CTX-003 for the source review. |
| LN-CTX-004 | Partial | The breach skeleton mentions arbitration in its consequences paragraph but has no request to refer the dispute and no receipt-date element. |
| S138-001 | Compatible | Parties and standing are covered by the memo of parties and paragraph 1. |
| S138-002 | Compatible | Cheque number, date, amount and bank details are required in paragraphs 2 and 3. |
| S138-003 | Compatible | Paragraph 2 pleads the debt. Paragraph 9 addresses rebuttable presumptions, which cannot replace that pleading. |
| S138-004 | Applicability conflict | Paragraph 3 fixes validity at three months from issue. It omits the comparison between six months and any shorter instrument validity in S138-004. |
| S138-005 | Compatible | Paragraph 3 records receipt of the bank information. Paragraph 4 requires written dispatch within 30 days of that receipt and separately records service. |
| S138-006 | Compatible | Demand of payment within 15 days of receipt is required in paragraphs 4 and 5. |
| S138-007 | Compatible | Paragraph 5 gives the accrual date. Paragraph 8 measures one month from accrual and asks for sufficient cause if delayed. |
| S138-008 | Partial | Paragraph 7 distinguishes collection through an account from direct presentation. It names the delivery branch without distinguishing the branch where the payee or holder maintains the account. Paragraph 9 addresses the same cheque only. It cannot resolve the pending-case inquiry under section 142A(2). |
| S138-009 | Partial | Paragraph 3 identifies the return memo and the document list calls for the original. The template does not check the official mark or the section 146 presumption. |
| S138-010 | Applicability conflict | The separate Section 145 evidence filing is marked required. The rubric checks it when evidence by affidavit is proposed. The verification in the complaint body serves a different purpose. |
| S138-011 | Partial | Paragraph 3 requests the exact memo reason. Its examples include account closure and stopped payment, without a separate assessment of whether the stated reason qualifies. |
| S138-012 | Applicability conflict | Same text as S138-004: 3-month validity averment. The RBI direction (RBI/2011-12/251) is addressed to banks and reduces the presentment period to three months for instruments dated on or after 1 April 2012. The skeleton does not separate the bank direction from the statutory test. |
| S138-013 | Partial | The parties block and paragraph 6 cover the entity and the role of each accused for a company or firm. The condition and averment do not address other covered associations or the alternative grounds in section 141(2). |
| S138-014 | Applicability conflict | Required prayer clause (c) expressly limits interim compensation under section 143A to 20%. It combines that request with compensation under section 395 BNSS and provides no condition for seeking interim relief. |
| S138-015 | Missing coverage | No skeleton section addresses BNSS s.223(1) (examination on oath or affidavit at cognizance). s.223 appears only in the skeleton's statute list. |
| S138-016 | Missing coverage | Paragraph 9 addresses possible duplication only in part. It does not supply the required synopsis or cover all pending cases between the parties. |
| S138-017 | Compatible | The separate evidence filing calls for sworn facts matching the complaint and exhibits matching the document list. Compare the actual documents manually. |
| S138-018 | Missing coverage | The parties block identifies the accused and postal address. Email is a dispatch option in paragraph 4. Neither the complaint nor its filings request the accused’s electronic particulars and supporting affidavit. |
| BAIL-001 | Compatible | Court, case and FIR particulars are required. |
| BAIL-002 | Compatible | Custody status and arrest details are required in paragraph 1. |
| BAIL-003 | Partial | The heading, court variants and registry proforma give alternative code provisions. The template does not select the route from the offence classification or include section 478. |
| BAIL-004 | Partial | Paragraph 3 requests the prosecution allegations and defence version. It lacks a distinct prompt for the role attributed to this applicant. |
| BAIL-005 | Compatible | Grounds are required in paragraph 3, with unsupported mandatory averments noted in the skeleton-assertion list. |
| BAIL-006 | Compatible | Public Prosecutor notice or hearing note is required when the offence is in the s.480(1) proviso category. |
| BAIL-007 | Partial | The Public Prosecutor note is in paragraph 3, without a specific s.483(1) first-proviso branch. |
| BAIL-008 | Compatible | Custody duration is required in paragraph 3. |
| BAIL-009 | Partial | Paragraph 2 asks about clean antecedents or pending cases. The registry form repeats the pending-case inquiry. Neither expressly requests convictions or disposed cases. |
| BAIL-010 | Applicability conflict | Paragraph 4 requires the s.480(3) undertakings in every application ('Expressly plead all statutory conditions mandated under Section 480(3)'). BAIL-010 is conditional on the offence falling within s.480(3). |
| BAIL-011 | Partial | Bond readiness is in paragraph 5; no bond-amount field and no s.484 standard. |
| BAIL-012 | Compatible | Paragraph 5 asks about readiness with or without sureties as directed. The post-grant bond filing separately covers surety particulars and the declaration. |
| BAIL-013 | Partial | Paragraph 2, the registry form and the supporting documents cover earlier applications and orders. They do not ask what has materially changed since the last order. |
| BAIL-014 | Missing coverage | No skeleton section requires a statement that the offence is bailable or non-bailable. |
| BAIL-015 | Partial | Special grounds under the s.480(1) proviso (woman, sick or infirm) are noted. The s.480(1)(i) and (ii) restrictions are not. |
| BAIL-016 | Partial | The heading points to CrPC for pre-July 2024 matters. The registry proforma offers both codes. Neither records which proceeding was pending at commencement for the section 531 inquiry. |
| BAIL-017 | Missing variant | No skeleton has a BNS s.65 or s.70(2) variant or a special Public Prosecutor notice branch. |
| BAIL-018 | Missing coverage | The header and heading name section 483. Neither the application nor its filings ask about attendance by the informant or an authorised person. |
| BAIL-019 | Partial | Paragraph 3 mentions the s.479 undertrial threshold without a calculation or exception field. |
| BAIL-020 | Missing coverage | No s.478 bailable route in any bail skeleton; paragraph 4 applies s.480(3) undertakings universally. |
| LN-FMT-003 | Partial | All nine variants provide a subject. The general notice has a separate heading. The other variants use subject wording of varying specificity. Confirm that the opening identifies the notice and the actual dispute. |
| S138-019 | Compatible | The numbered sequence places the court and case header before the parties, their roles and addresses, then the complaint title and opening. |
| S138-020 | Compatible | The closing prayer seeks cognizance, process, trial and relief. Clause (c) mentions section 395 BNSS and section 143A NI Act. S138-014 reviews the interim request separately. |
| S138-021 | Compatible | The execution block requests place, date, complainant or authorised representative name and signature, and separate advocate details and signature. |
| S138-022 | Applicability conflict | The complaint requires a verification affidavit with deponent, competence, facts, signature, place and date. The rubric makes this depend on the applicable filing rules. Evidence and contact affidavits have separate purposes. |
| BAIL-021 | Compatible | The court and case header precedes the applicant, respondent and FIR details, followed by the regular bail heading and opening. |
| BAIL-022 | Compatible | The prayer seeks release of the applicant on regular bail in the specified FIR and police station, on terms set by the court. |
| BAIL-023 | Compatible | The block requests place, date, signature and identity of the applicant or person acting for the applicant in custody, followed by advocate details and signature. |
| BAIL-024 | Applicability conflict | The required verification or affidavit covers knowledge and belief, prior applications, place, date and signature. The rubric conditions this formality on the applicable filing requirements. |

## Proposed upstream changes

These 40 suggestions are local review notes. No changes were sent to the template owner.

- **LN-GEN-006** — Check the selected period against the applicable demand, contract and facts. Preserve examples as suggestions and keep the cheque and tenancy triggers distinct.
- **LN-GEN-009** — Review the accrual date and applicable limitation period before drafting. Keep that review separate from the notice response period.
- **LN-FMT-001** — Allow a reference where maintained and capture the delivery method separately from the postal address.
- **LN-CPC-001** — Add a Section 80 CPC variant with the prescribed particulars (for example name, description, residence, cause of action, relief). Applies only to suits against the Government or a public officer.
- **LN-CPC-002** — Add a Section 80 variant that records the two-month period before institution. Human review of the period and the urgent-relief exception.
- **LN-CPC-003** — Add a conditional urgent-relief note to the Section 80 variant. Human review.
- **LN-PAY-002** — For monetary recovery, reconcile the starting amount, credits, charges and remaining balance where applicable.
- **LN-PAY-003** — Ask whether monetary interest or damages are claimed. For interest, capture the supporting terms, rate and calculation period. Keep property rights outside this check.
- **LN-PAY-004** — When requesting payment, ask for the payee and supported repayment instructions alongside the applicable consequences.
- **LN-SERVICE-001** — Capture the chosen service method and any relevant evidence of dispatch and receipt.
- **LN-CTX-002** — Add an operational-creditor variant supporting the applicable demand form or invoice with the prescribed notice.
- **LN-CTX-003** — Add a supplier-specific variant that checks eligibility, dates and the applicable payment rules.
- **LN-CTX-004** — Add a request-for-reference paragraph and a receipt-date field where the arbitration clause is invoked.
- **S138-004** — Use the earlier of six months and instrument validity for S138-004. Address the bank direction separately under S138-012.
- **S138-008** — Distinguish the delivery branch from the account branch. For the same payee or holder and drawer, record any qualifying earlier complaint, its court, transfer history and pending status. Review venue separately from a possible duplicate on the same cheque.
- **S138-009** — Add a conditional bank-memo evidence note. Check the official mark under section 146.
- **S138-010** — Make the evidence filing depend on the applicable evidence procedure. Keep complaint verification separate.
- **S138-011** — Keep the quoted reason and flag reasons requiring a separate legal assessment.
- **S138-012** — Check the instrument date, covered bank and applicable direction before using three months. Refer uncertain cases for review.
- **S138-013** — Check entity type and the basis for each person individually, including consent, connivance or neglect where relevant.
- **S138-014** — Separate the section 143A request and include it only when sought. Retain the 20% ceiling, identify the cheque amount as the base and leave the award to the court.
- **S138-015** — Add a conditional BNSS s.223 check. Review NI Act section 145 evidence separately from pre-cognizance summons under direction 36(E).
- **S138-016** — Place the paragraph 36(D) synopsis immediately after the index and before the complaint.
- **S138-018** — Where the filing directions apply, collect verified contact particulars and a dedicated affidavit. Keep them separate from dispatch records and proof of service.
- **BAIL-003** — Use the selected forum and offence classification to choose the provision, including a section 478 route where applicable.
- **BAIL-004** — Ask which acts are attributed to this applicant and distinguish any co-accused.
- **BAIL-007** — Add a s.483(1) first-proviso branch with the recorded-reasons exception.
- **BAIL-009** — Distinguish pending proceedings, prior convictions and other concluded cases where relevant.
- **BAIL-010** — Make paragraph 4 conditional on the s.480(3) offence classification. Human review.
- **BAIL-011** — Add a bond-amount field conditioned on a court-fixed amount (s.484).
- **BAIL-013** — Where an earlier application exists, ask about any material change relied on and its supporting record.
- **BAIL-014** — Add a mandatory classification field (bailable or non-bailable) that selects the statutory route.
- **BAIL-015** — Add a conditional s.480(1)(i) and (ii) restrictions check.
- **BAIL-016** — Record the proceeding, relevant commencement date, pending status and basis for selecting the code. Check the separate custody rule under BAIL-019.
- **BAIL-017** — Add a special-offence variant with the second-proviso notice.
- **BAIL-018** — Add a conditional attendance check for the informant or authorised person in the specified section 65 and 70(2) cases.
- **BAIL-019** — Add a s.479 detention calculation with the exception field (conditional).
- **BAIL-020** — Add a bailable-offence route under s.478 that does not require the non-bailable process.
- **S138-022** — Determine the applicable verification format before requiring this affidavit. Keep evidence and contact affidavits distinct.
- **BAIL-024** — Check local requirements before requiring verification or an affidavit. Confirm the permitted declarant and any attestation.

## Reproduction

Run `python tests/mapping_report.py` to refresh the summary and this report. For the wording checks, supply the pinned template checkout through `DEVA_DRAFTING_ROOT` or use the local snapshot described in the [manifest](skeleton-snapshot/MANIFEST.json). Run `python -m unittest discover -s tests -p 'test_mapping_wording.py' -v`. Tests requiring upstream content skip when both sources are absent.
