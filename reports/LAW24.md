# LAW-24 acceptance report

The standalone checker reads the three LAW-23 version 1.6.3 rubrics. It covers 25 notice, 22 complaint and 24 regular bail rules with 71 sets of text cues. The [CLI guide](../checker/README.md) documents installation and interpretation.

## Version 0.5.6 release checks

The review compared all 11 templates against [Deva’s main revision 0c38b52](https://github.com/DEVA266/drafting-documents/tree/0c38b5267c070174eee2f6d07dac52c14ef78b1f). The [seven additional tests](../tests/test_law24_template_forms.py) use affirmative wording. They exercise linked section citations, multiline party details, a branch followed by a local venue statement, a returned cheque, and the distinction between a statute year and procedural history. The three document families were also tested with upstream wording in TXT, DOCX and text PDF.

| Verification | Result |
| --- | --- |
| Checker suite with the upstream templates | 233 tests passed |
| Positive LAW-23 checks and both validators | 58 passed, zero validator errors |
| Original drafts and facts | Six drafts and two facts files unchanged |
| [CLI format checks](LAW24-acceptance.csv) | All 18 expected findings reproduced in each format |
| Template titles alone | No content credit across 33 runs |

The installed package produced the same six JSON reports as version 0.5.5. Each result retains the original rubric IDs, severities, text spans and scores. The tests cover these examples and cannot establish accuracy on unseen drafts. See [the guide](../checker/README.md#version-056) for interpretation and manual review limits.

## Version 0.5.5 release checks

The [11 new regression tests](../tests/test_law24_coverage.py) use unchanged original drafts, affirmative examples and actual section wording from [Deva's pinned revision](https://github.com/DEVA266/drafting-documents/tree/0c38b5267c070174eee2f6d07dac52c14ef78b1f). Existing timing controls now state the cheque demand explicitly. The six original drafts and two facts files are byte-identical to their original versions.

| Original example | v0.5.4 | v0.5.5 | Evidence behind the change |
| --- | ---: | ---: | --- |
| Notice 1 with facts | 29.41 | 27.45 | The 15-day period earns formatting credit. Its basis needs review. |
| Complaint 1 | 50.96 | 43.27 | Both addresses are missing and the heading precedes the parties. The notice amount needs confirmation. The late notice already incurred the full timing rule deduction. |
| Complaint 2 | 42.31 | 34.62 | The same address and order issues apply. The timing and amount reviews share one deduction. |

The other three scores are unchanged. The package passed 226 checker tests, 58 positive LAW-23 checks and both validators. Each of the three formats reproduced the 18 original expected rule and finding pairs. The [format matrix](LAW24-acceptance.csv) covers two drafts per type. The 33 runs of the 11 upstream heading sets earned no content credit. See [the checker guide](../checker/README.md#version-055) for how to interpret human review flags.

## Version 0.5.4 facts comparison

Reworded sentences no longer count as unsupported when every content word appears in the facts. See the [checker guide](../checker/README.md#version-054) and the [regression tests](../tests/test_law24_support.py). All six seeded reports keep their findings and scores. The Bail 2 report now names the unsupported words (aircraft, private, purchased) in its message.

## Version 0.5.3 release checks

The installed wheel and the repository command produced equivalent JSON on the six original text fixtures. The [18 format checks](LAW24-acceptance.csv) reproduced all 18 expected rule and finding pairs per format across TXT, DOCX and text PDF. Each format preserved scores, status, finding text and character offsets. The input set contains two drafts per document type. Two drafts also have supplied facts. These are repeated encodings of six examples.

With the [11 upstream templates](../integration/SKELETON_COMPATIBILITY_REPORT.md) available, 207 checker tests and 58 LAW-23 checks passed, along with both validators. The LAW-23 run used positive checks and excluded tests that deliberately corrupt inputs. The [release tests](../tests/test_law24_release.py) cover all 11 Acts, multiple citations, date evidence, scaled amounts, source spans, compound requirements and scoring. The six original drafts and two source files are unchanged. One additional positive bail example names the alleged conduct and offence. All previous test assertions remain in place.

The [guide](../checker/README.md) explains the limits of the 2,595-entry section index. Text presence is separate from applicability. Inspect unresolved rules, extraction warnings, uncertain citations and the original evidence before approving a draft. Scores in older version sections refer to those versions.

## Scoring regressions

[Seven regression tests](../tests/test_law24_scoring.py) check the original drafts and supported examples, including both presentation routes. Positive controls include named detention and payment details. The three section titles used with completed bodies come directly from Deva’s checkout. The payment recipient check follows LAW-23 guidance. A generator may need to ask the author for the recipient.

| Original draft | Rule | Overall score in 0.5.2 | Overall score in 0.5.3 | Reason |
| --- | --- | ---: | ---: | --- |
| Complaint 1 | S138-008 | 53.85 | 50.96 | Unclear branch and route trigger a 1.5 point review deduction. |
| Bail 1 | BAIL-002 | 32.46 | 28.95 | Missing detention location costs 2 points. |
| Bail 2 | BAIL-002 | 14.04 | 14.04 | The new finding shares a rule already fully deducted for a fact conflict. |
| Notice 1 | LN-PAY-004 | 33.33 | 29.41 | The payment demand omits the amount and recipient. |

Deductions above are raw weights before normalization. The other two scores were unchanged. The 33 heading runs below were repeated with 0.5.3 and matched the recorded 0.5.2 results.

## Heading comparison with version 0.5.1

The [comparison by template and format](LAW24-heading-review.csv) uses the original titles from [Deva’s main revision 0c38b52](https://github.com/DEVA266/drafting-documents/tree/0c38b5267c070174eee2f6d07dac52c14ef78b1f). Each template's ordered headings were checked together in TXT, DOCX and text PDF. The installed checker produced the same result in all three formats. The following counts use one copy per template.

| Document family | Templates | Major or critical credits in 0.5.1 | Remaining in 0.5.2 |
| --- | ---: | ---: | ---: |
| Legal notices | 9 | 14 | 0 |
| Bail | 1 | 5 | 0 |
| Cheque complaint | 1 | 4 | 0 |
| Total | 11 | 23 | 0 |

These 23 cases affected 14 rules across nine templates. The shared heading check also removed 14 incidental minor credits. The [regression tests](../tests/test_law24_body.py) check all 130 individual headings, including two optional headings. Affirmative examples with body evidence earned credit for each of the 14 target rules. The four complaint citations can still be identified from headings.

The original first bail draft now prompts review of the applicant's alleged role. In the second complaint, uncertain presentation timing triggers review of both the instrument's validity and the separate bank timing check. The scores below reflect these changes. This test set establishes behaviour on these examples. It cannot measure general accuracy on unseen drafts.

## Previously reviewed particulars

The [11 new regression tests](../tests/test_law24_particulars.py) check the old examples and supported wording, including the actual complaint headings from [Deva’s pinned repository](https://github.com/DEVA266/drafting-documents/tree/0c38b5267c070174eee2f6d07dac52c14ef78b1f). The table describes checks additional to the original 18 seeded targets. The template run uses the upstream files in place. Generated client drafts were outside this review.

| Check | Evidence in this release |
| --- | --- |
| Notice timing | Complaint 2 lacks the receipt date of the bank information. S138-005 receives a review deduction. Complaint 1 still triggers the late-notice finding. |
| Citation attribution | The four upstream shorthand references 138(b), 141, 142(2) and 142(1)(b) map to S138-005, S138-013, S138-008 and S138-007 respectively. The report identifies the inferred Act. |
| Cheque particulars | Complaint 2 lacks drawer and drawee bank details. Complaint 1 lacks a stated drawer. |
| FIR offences | Both applications lack an offence provision. BAIL-001 identifies that omission independently of the bail provision. |
| Bail provision | Bail 2 fails BAIL-014. Bail 1 needs review because the charge classification cannot be verified. See [supported schedule entries](../checker/README.md#bail-classification-coverage). |
| Party identity | Both notices lack contact details for both parties. The checker requires separate evidence for each. |

A rule incurs at most its own weight in deductions, even when several issues concern the same rule. Review findings on otherwise present rules deduct half that weight. The original seeded targets remain fixed to support comparison across releases.

## Synthetic acceptance cases

The six hand-written drafts are independent of any generation system. Each link opens the exact sample or JSON result. The tests assert the expected rule and finding pairs, check severity against the rubric, and match extracted spans back to text.

| Draft | Expected issues caught | Findings | Automated | Coverage | Overall |
| --- | --- | ---: | ---: | ---: | ---: |
| [Notice 1](../tests/drafts/legal_notice_1.txt) with [facts](../tests/drafts/notice_facts.txt) | The stated balance differs from both the ledger calculation and the source. | 7 | 56.00 | 56.00% | [27.45](law24/legal_notice_1.json) |
| [Notice 2](../tests/drafts/legal_notice_2.txt) | Invalid February date, changed recipient, out-of-range section, missing demand. | 12 | 14.29 | 48.00% | [5.88](law24/legal_notice_2.json) |
| [Complaint 1](../tests/drafts/sec138_complaint_1.txt) | Changed cheque number, late notice and premature filing. | 10 | 56.25 | 72.73% | [43.27](law24/sec138_complaint_1.json) |
| [Complaint 2](../tests/drafts/sec138_complaint_2.txt) | Late presentation warning, late filing and missing jurisdiction. | 12 | 47.37 | 68.18% | [34.62](law24/sec138_complaint_2.json) |
| [Bail 1](../tests/drafts/regular_bail_1.txt) | Changed FIR number and custody before arrest. | 6 | 66.00 | 50.00% | [28.95](law24/regular_bail_1.json) |
| [Bail 2](../tests/drafts/regular_bail_2.txt) with [facts](../tests/drafts/bail_facts.txt) | Unsupported purchase, changed applicant, mismatched citation and missing prayer. | 12 | 32.00 | 50.00% | [14.04](law24/regular_bail_2.json) |

## Follow-up checks in version 0.4.0

The [follow-up suite](../tests/test_law24_followup.py) adds 23 tests. The CLI tests run the following five cases through TXT, DOCX and PDF. They compare scores across formats and check finding IDs, severity, locations and spans. Each original seeded draft retains its score.

| Review case | Observed outcome | Control |
| --- | --- | --- |
| Grounds heading with no body | BAIL-005 reports an empty section | Grounds on the following line count |
| Section 138 claim allowing 90 days to send a notice | S138-005 identifies the erroneous duration | Correct demand and payment periods pass |
| Bank information on January 1 and notice sent February 20, 2026 | S138-005 flags late dispatch | Day 30 passes and day 31 triggers review |
| Hotel ownership asserted only in a subject line | BAIL-004 flags unsupported content | Matching evidence and neutral titles pass |
| Two different cheque numbers with separate amounts | No cross-cheque conflict | Changed amounts for the same cheque and amounts swapped against the facts are caught |

At version 0.4.0 the full local suite passed 154 tests. The standalone package omits the two snapshot-dependent checks at runtime. They require the separately held LAW-23 skeletons. These checks use synthetic data and cover specific phrasing and layouts.

## Pre-merge regression review in version 0.3.0

The [audit tests](../tests/test_law24_audit.py) reproduce the eight pre-merge failures and include counterexamples. The checker flags party placeholders, blank signatures, changed places, narrative name variations, incorrect statutory periods, inconsistent rupee words and figures, negated debt allegations and a late notice expressed in prose. The periods and debt checks use [Section 138 of the Negotiable Instruments Act](https://indiacode.gov.in/server/api/core/bitstreams/82bf1927-5e52-4aab-a876-50552c5952cd/content#page=28). These are targeted patterns. They cannot establish the truth of allegations or determine whether a particular notice was served.

A separate bail control has 12 assessed rules out of 24, all passing. Its automated score is 100, its count coverage is 50%, and the overall score is 43.86 because 25 of 57 severity points are supported. The other 32 points await applicability review. There are no recorded failures on this control.

## Earlier regression checks

The factory-in-Pune claim, swapped parties, changes to small quantities and reversed negations now trigger factual review. An unchanged source statement passes the corresponding control. The checker flags NI Act 138(999) as an invalid subdivision and BNSS 999 as outside the checked range. Neither case receives a perfect score. A section absent from the registry but within a known range goes to review. Partial extraction also reduces the score.

## Verification and limits

Run `python -m unittest discover -s tests -p 'test_law24*.py' -v` for 233 checker tests with the upstream fixtures available. All six seeded drafts yielded identical findings and scores in TXT, DOCX and PDF. Two raster pages tested OCR with and without a selectable footer. The suite also builds a DOCX with a table and a multipage PDF with one blank page. The installed command produced the same six JSON reports as the repository executable. Run both LAW-23 validators and the full suite as described in the root README.

These fixtures demonstrate detection of the listed errors. They cannot measure real-world precision or recall. Notice 1 illustrates why the actual findings matter. The two findings on its balance deduct the same rubric weight only once. Examine the actual findings before approval. Citation relevance, applicability, factual support and legal deadline calculations require advocate review.

## 19 December screenshot review, version 0.4.3

The installed CLI and checkout agree for the six seeded drafts. The 18 TXT, DOCX and text-PDF runs produced matching scores, rule statuses and finding types for each draft. The tests cover 18 seeded rule and error pairs. Of 34 findings across the six text reports, 18 show offending text and 16 describe omissions. Fourteen omissions now point to a recognized section and two fall after the last line. All 16 include neighboring text in `related_span`.

All 64 earlier targeted cases passed. The [32 additional synthetic checks](LAW24-review-pairs.csv) went from 25 expected outcomes to 32. All 96 CLI runs on those examples across TXT, DOCX and text PDFs returned the expected targeted outcome. Locations and extracted-text offsets were checked for findings and their related spans. The [regression suite](../tests/test_law24_statutory.py) reads the input and expected outcome columns. Each case tests one target, so unrelated omissions in the fragments do not count. These results do not estimate accuracy on unseen drafts.

- The checker flags a 25% request and an asserted 50% ceiling. [NI Act section 143A](https://indiacode.gov.in/server/api/core/bitstreams/82bf1927-5e52-4aab-a876-50552c5952cd/content#page=30) sets the ceiling at 20%. The presence status records whether the request is stated. The limit finding deducts the rule weight.
- A director title alone no longer satisfies [section 141 liability screening](https://www.sci.gov.in/sci-get-pdf/?diary_no=626392026&from=latest_judgements_order&order_date=2026-12-14&type=j#page=18).
- A reference to Form 34 triggers an invalid form finding under [rule 5](https://ibbi.gov.in/webadmin/pdf/legalframwork/2017/Jul/Application_to_Adjudicating_Authority_Rules.pdf#page=15).
- The two ten-year examples distinguish missing and stated hearing evidence under [BNSS section 480(1)](https://indiacode.gov.in/server/api/core/bitstreams/73f93470-5f6a-4f0f-bc23-1309e32b9554/content#page=162). Review the record to establish actual compliance.
- The nurse employment paraphrase passes and the changed profession is flagged.

Across the six text reports, 60 of 142 rule evaluations returned unknown applicability and four were inapplicable. The checker cannot guarantee binary completion decisions, citation accuracy or factual entailment for arbitrary drafts.

## Version 0.4.4 full-draft review

The [six paired regressions](LAW24-context.csv) use the original synthetic drafts and introduce one change at a time. The [context tests](../tests/test_law24_context.py) require an exact offending span, a linked rule, the rubric severity and a lower score for each changed draft. These controls may still have unrelated omissions.

The earlier checker gave identical scores within each pair. All six altered drafts now trigger their specific finding across TXT, DOCX and text PDF. The corresponding controls avoid those findings. The 36 runs agreed on scores and the source executable produced the same reports as the installed command.

The timing tests use the [Section 138 provisos](https://indiacode.gov.in/server/api/core/bitstreams/82bf1927-5e52-4aab-a876-50552c5952cd/content#page=28). Additional controls cover earlier dispatch, payment and filing distinctions, quoted objections, separate charges and supported grounds. These are targeted examples, not a guarantee of accuracy on arbitrary legal language.

## Version 0.4.5 sentence checks

In the [12 paired cases](LAW24-sentences.csv), version 0.4.4 missed four changes. The revised checker detects all 12 changes and gives each altered draft a lower score. Each control avoids its targeted finding. The installed package and local executable agreed across 72 runs with TXT, DOCX and text PDFs.

| Previously missed change | Finding | Control score | Altered score |
| --- | --- | ---: | ---: |
| Notice sent to the accused on day 31 instead of day 30 | S138-005 late notice | 63.46 | 57.69 |
| Demand for INR 70,000 against a balance of INR 40,000 | LN-PAY-002 conflict | 41.18 | 37.25 |
| Payee branch expressly outside the stated jurisdiction | S138-008 negated requirement | 63.46 | 57.69 |
| Complainant expressly denies sending a demand notice | S138-005 negated requirement | 63.46 | 57.69 |

The [regression suite](../tests/test_law24_sentences.py) checks active and passive wording, mixed dates, line wraps, objections, separate charges and placement under numbered paragraph headings. Both seeded complaint reports now point to the notice dispatch verb. All six seeded reports retain their scores.

The [upstream revision](https://github.com/DEVA266/drafting-documents/tree/0c38b5267c070174eee2f6d07dac52c14ef78b1f) contains 11 skeletons and a reference corpus. Checks verified file hashes, document identifiers, section IDs, required flags and selected heading anchors. The tests combined headings with synthetic control and defective text for each template. The [LAW-23 mapping](../integration/skeleton-rule-mapping.json) links 126 of 128 required sections and records two unscored template checks. Template compatibility does not establish completeness of generated drafts. Conditional rules, novel assertions and unlisted citations still require review.

## Version 0.4.6 paired review

The [new tests](../tests/test_law24_assertions.py) reproduce six previously missed changes. The [results](LAW24-assertions.csv) use the case numbers from the review. For each pair, the changed draft triggers the target finding and scores below its control in TXT, DOCX and text PDF. The controls can have unrelated omissions.

| Case | Check | Control | Changed |
| --- | --- | ---: | ---: |
| 07 | Demand against the stated balance | 41.18 | 37.25 |
| 12 | Express denial of cheque presentation | 63.46 | 51.92 |
| 13 | Initial default followed by full payment within 15 days | 63.46 | 57.69 |
| 15 | Section 138(b) deadline attributed to the cheque date | 63.46 | 57.69 |
| 22 | Unsupported medical diagnosis in the prayer | 43.86 | 40.35 |
| 23 | Hand delivery on day 31 instead of day 30 | 63.46 | 57.69 |

Case 12 affects S138-004 and S138-012 because denying presentation removes the basis for both checks. Each rule is charged once. Case 23 uses the same date for the two events expressly described by personal delivery. A postal receipt alone is insufficient to infer dispatch. The [Section 138 text](https://indiacode.gov.in/server/api/core/bitstreams/82bf1927-5e52-4aab-a876-50552c5952cd/content#page=28) is the reference for the notice and payment periods.

All 213 tests passed with the local reference fixtures available, including 164 checker tests. The 11 template hashes matched [Deva’s main revision](https://github.com/DEVA266/drafting-documents/tree/0c38b5267c070174eee2f6d07dac52c14ef78b1f). In a separate integration check, the packaged checker distinguished each pair with the corresponding upstream headings, including all nine notice variants. These synthetic checks do not establish accuracy on unseen drafts or change the 18 documented mapping exceptions.

The earlier version tables record historical results. In 0.4.6, the earlier full-payment case now points directly to the contrary payment statement. The earlier medical case flags the unsupported prayer and the separate diagnosis. Neither change alters the per-rule scoring weights.

## Version 0.4.7 section and sentence checks

The [regression tests](../tests/test_law24_sections.py) cover the five missed targets from the 0.4.6 review. Each changed draft produces a specific finding and scores below the corresponding control. The [12 paired scenarios](LAW24-sections.csv) include the seven earlier successful controls for identifiers, dates, amounts, unsupported facts and ordinary headings. Each pair was evaluated in TXT, DOCX and text PDF. Scores measure the complete draft, so unrelated omissions may affect both versions.

| Case | Target | Expected finding |
| --- | --- | --- |
| 01 | BAIL-005 | The numbered bail grounds section is empty. |
| 02 | LN-GEN-003 | The numbered payment demand section is empty. |
| 03 | BAIL-010 | The applicant rejects the undertakings. |
| 04 | S138-005 | The citation attributes a 90-day notice window to Section 138(b). |
| 11 | BAIL-004 | The title adds a diagnosis absent from the source facts. |

The previous notice case lost points under other rules while the demand rule still passed. The revised check reports that omission directly. The [statutory text](https://indiacode.gov.in/server/api/core/bitstreams/82bf1927-5e52-4aab-a876-50552c5952cd/content#page=28) distinguishes the notice and payment periods. The paired tests include valid negative promises and a supported medical reason.

The upstream comparison checks the pinned skeletons and synthetic bodies. It covers all nine notice variants and the bail and complaint templates. The subsequent [LAW-23 review](LAW23_REVIEW.md) addressed the 18 original exceptions. The tests do not measure accuracy on unseen documents.
