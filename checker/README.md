# LAW-24 standalone checker

Install with `python3 -m pip install .` in an activated virtual environment for runtime use. Use `python3 -m pip install -r requirements-dev.txt` for development and tests. The command reads files locally and writes one JSON object to stdout. It calls no network services. With dependencies installed, `./check` also runs from the source tree.

```sh
check --type legal_notice --draft draft.docx --facts facts.txt > report.json
check --type sec138_complaint --draft tests/drafts/sec138_complaint_1.txt
check --type regular_bail --draft tests/drafts/regular_bail_2.txt --facts tests/drafts/bail_facts.txt
```

The input can come from any drafting system. Use English, UTF-8 TXT, DOCX or text-based PDF, up to 25 MiB and 500 PDF pages. The optional facts file accepts the same formats. Exit code 0 means the report was produced, including drafts with findings. Invalid or unreadable input exits 2 with a JSON error on stderr. Do not send client material in examples or commit reports containing private text.

## Version 0.5.8

The fidelity check separates receipts, credit totals, salary shortfalls and outstanding balances. Dated credits are checked against their own dates. Calculations require an identifiable ledger. The Section 138 date comparison uses an unambiguous source service date for payment expiry, accrual and the ordinary filing boundary. A printed notice or dispatch alone cannot establish service. The chronology check still flags potential late filings.

The checker uses contextual vocabulary to compare legal phrasing, captions, unsigned signature blocks and supported paraphrases. It still checks unknown words, role order and negation. These English rules can miss changes in meaning or flag valid new wording. Review source evidence, calculations and filing conditions before drawing conclusions.

## Version 0.5.7

The checker retains original evidence offsets while resolving likely line breaks inside a sentence. It distinguishes unit prices, salary, advances and receipts, and separates cheque issue, presentation, bank information, dispatch and service. A same-day statement needs explicit wording. An indexed BNS subsection at the end of a sentence can use the immediately linked prosecution allegation for topic evidence. An unexplained charge still needs review.

## Version 0.5.6

The checker recognises multiline names and addresses followed by the party role, linked sections with a repeated section prefix, and colon-delimited citation headers. A bare paired NI header needs a matching complaint heading for topic support. An immediately adjacent sentence can link a named account branch to the court's local limits.

A cheque returned unpaid can supply the event in a notice's statement of facts. For BAIL-016 the title year in a BNSS citation alone leaves applicability unresolved. The checker looks for case timing, a reference to the older code, or transition language. Confirm the actual procedural history before relying on the result.

## Version 0.5.5

The [complaint checks](complaint.py) and [notice deadline check](compliance.py) distinguish missing details from unresolved questions. An omission costs the full rule weight. A review finding costs half, and only the largest deduction for a given ID counts.

| Rule | What to look for in the report |
| --- | --- |
| S138-001 | Each labelled complainant and accused needs a name and postal address. The checker also looks for a statement identifying the complainant as payee or holder in due course. See `missing_fields` for individual omissions. |
| S138-019 | The court should precede the party labels and the complaint heading should follow them. A reversal produces a `section_order` review with the two affected spans. |
| S138-005 | The dispatch statement or the next sentence referring to that notice should demand the cheque amount explicitly or identify the corresponding sum. `demand_amount_review` requests confirmation. A single clear numerical discrepancy produces `demand_amount_conflict`. Timing is checked separately. |
| LN-GEN-006 | A request needs a supported deadline. The checker looks for contract language, matching contract terms for the same type of obligation in supplied facts, or a receipt-linked Section 138 payment demand. A deadline without that evidence produces `compliance_basis_review`. LN-FMT-002 separately checks whether a period is stated. |

These checks recognise English wording. Confirm nonstandard addresses, multiple instruments, mixed charges, unusual deadlines and the actual terms of any cited agreement manually. A textual match cannot verify the agreement itself or establish that a deadline is legally appropriate.

## Version 0.5.4

The [facts comparison](support.py) accepts reworded sentences. A draft sentence is supported when each content word it asserts appears in the facts file. Function words, drafting and legal framing (court, jurisdiction, legally enforceable debt, issued, memo and similar), dates, amounts, identifiers and statutory durations need no support. The value checks compare dates, amounts and identifiers separately.

- An `unsupported_claim` message names the words the facts do not support, for example `Not supported by the source facts: Arun, Kumar, Madurai, wedding`.
- Guards keep the earlier protections. Counts must match in digits or words. A negation must agree with the related facts. Party roles map to the declared names. Two names in the reverse order to the facts are flagged.
- An unlabelled date with no counterpart in the facts is now `unsupported_fact`, not `fact_conflict`.

The checker does not infer converse verbs. For example, "borrowed from" is still flagged against facts that say "lent to". Addresses, places and banks absent from the facts are flagged by design. On one probe draft whose facts were fully supported, the number of flagged sentences fell from 10 to 5, and the remaining five each name a detail missing from the facts. Scores for the six seeded drafts are unchanged.

## Version 0.5.3

The [supporting detail checks](details.py) use the existing severity weights and preserve source offsets.

- **S138-008** requires a branch location, an account or direct presentation route and a connection to the court for full credit. A generic venue assertion triggers review and loses half credit. An absent venue allegation loses all three points.
- **BAIL-002** looks for a named detention facility in the custody statement or a labelled detention field. A station in the FIR and the place of signature do not establish detention.
- **LN-PAY-004** looks for a requested amount, recipient, instructions or a deadline, and consequences. It uses the demand and nearby payment fields. A ledger or sender address alone cannot establish the demand. The existing statutory notice exclusion still applies.

Inspect the reported `missing_fields` against the original. Unusual branch or facility names, amounts written only in words and details spread across unrelated paragraphs may need manual confirmation.

The [body checks](body.py) distinguish section titles from facts. A heading can identify a provision or anchor a missing section. To earn content credit, the draft needs evidence in its body. The checker preserves the original character offsets, including when content follows a heading on the same line. It examines English wording and recognisable fields, so review unfamiliar layouts, unusual paraphrases and OCR output against the original.

| Document | Evidence used in this release |
| --- | --- |
| Legal notice | Events and transaction details, a legal basis, a dated and authenticated notice with delivery information, a payment amount, and a demand tied to the cheque and receipt period where applicable. |
| Section 138 complaint | A debt allegation, dated cheque and presentation, and dates for filing and service or accrual. Review any validity warnings alongside the underlying instrument. |
| Bail application | Applicant, arrest date and custody particulars, the provision invoked for release, the applicant's alleged conduct, antecedents, an undertaking to furnish a bond or sureties, and prior application history. |

The [template regression suite](../tests/test_law24_body.py) uses `DEVA_DRAFTING_ROOT` to read the pinned templates. Run `python -m unittest discover -s tests -p 'test_law24_body.py' -v` after setting the path. Without the checkout or snapshot the two upstream tests skip. Positive controls and existing draft tests run independently.

## Version 0.5.1

Check `missing_fields` for individual omissions. For a missing clause, the reported span is an insertion anchor. The evidence array retains the fields actually found.

- **Notices**. Give each sender and recipient a name and a postal address or contact detail in the same block. The checker recognises labelled blocks, including multiline addresses. Confirm service and any representative's authority separately.
- **Cheque particulars**. State each instrument's number, date, amount, drawer and named drawee bank together. Repeated references and multiple instruments can require review.
- **Notice timing**. For `S138-005`, a notice allegation can be present while its timing remains unresolved. The checker needs the receipt date of the bank information and the demand dispatch date. Missing or disputed endpoints prompt review. A memo alone cannot establish receipt. See [Section 138](https://indiacode.gov.in/server/api/core/bitstreams/82bf1927-5e52-4aab-a876-50552c5952cd/content#page=28).
- **Complaint citations**. `act_inferred` identifies an omitted Act inferred from the complaint type, a supported section and local topic. A matched heading identifies a citation. The body still needs the corresponding facts.
- **Bail**. State the FIR number, police station, court and offence sections separately from the provision used to apply for bail. `BAIL-014` compares the application, forum and stated classification. It flags uncertain cases for review, including special statutes, saved proceedings, mixed charges and provisions outside local coverage. See [BNSS sections 478–483](https://indiacode.gov.in/server/api/core/bitstreams/73f93470-5f6a-4f0f-bc23-1309e32b9554/content#page=161).

### Bail classification coverage

The seven exact BNS subdivisions below have local First Schedule checks. The report links `source_url` to the section text and `schedule_url` to the classification. These checks use the BNS and BNSS editions identified by SHA-256 in the [local index](section_index.json). Check later amendments, state variations, exceptions and the actual FIR before relying on a result.

| BNS provision | Section text | BNSS First Schedule |
| --- | --- | --- |
| 65(1) | [Page 38](https://indiacode.gov.in/server/api/core/bitstreams/8007a80e-259b-429d-9ca4-1a2f474b5000/content#page=38) | [Page 178](https://indiacode.gov.in/server/api/core/bitstreams/73f93470-5f6a-4f0f-bc23-1309e32b9554/content#page=178) |
| 65(2) | [Page 38](https://indiacode.gov.in/server/api/core/bitstreams/8007a80e-259b-429d-9ca4-1a2f474b5000/content#page=38) | [Page 178](https://indiacode.gov.in/server/api/core/bitstreams/73f93470-5f6a-4f0f-bc23-1309e32b9554/content#page=178) |
| 70(2) | [Page 39](https://indiacode.gov.in/server/api/core/bitstreams/8007a80e-259b-429d-9ca4-1a2f474b5000/content#page=39) | [Page 179](https://indiacode.gov.in/server/api/core/bitstreams/73f93470-5f6a-4f0f-bc23-1309e32b9554/content#page=179) |
| 115(2) | [Page 51](https://indiacode.gov.in/server/api/core/bitstreams/8007a80e-259b-429d-9ca4-1a2f474b5000/content#page=51) | [Page 185](https://indiacode.gov.in/server/api/core/bitstreams/73f93470-5f6a-4f0f-bc23-1309e32b9554/content#page=185) |
| 303(2) | [Page 89](https://indiacode.gov.in/server/api/core/bitstreams/8007a80e-259b-429d-9ca4-1a2f474b5000/content#page=89) | [Page 209](https://indiacode.gov.in/server/api/core/bitstreams/73f93470-5f6a-4f0f-bc23-1309e32b9554/content#page=209) |
| 309(4) | [Page 91](https://indiacode.gov.in/server/api/core/bitstreams/8007a80e-259b-429d-9ca4-1a2f474b5000/content#page=91) | [Page 210](https://indiacode.gov.in/server/api/core/bitstreams/73f93470-5f6a-4f0f-bc23-1309e32b9554/content#page=210) |
| 318(4) | [Page 96](https://indiacode.gov.in/server/api/core/bitstreams/8007a80e-259b-429d-9ca4-1a2f474b5000/content#page=96) | [Page 212](https://indiacode.gov.in/server/api/core/bitstreams/73f93470-5f6a-4f0f-bc23-1309e32b9554/content#page=212) |

## Version 0.5.0

- The `completeness` lists partition every rule into present or missing based on text evidence. Use `status` for applicability and `outcome` for the decision after contradictions and review flags. A conditional item can be absent without counting as a failure. The indication `review_required` is a prompt to inspect evidence.
- When available, `elapsed_days` and `boundary_date` explain a timing finding. The draft spans identify both events. For typed conflicts with supplied facts, `source_span` points into the extracted facts. A claim with no matching source has no corresponding source span.
- A notice referring to an Act in passing can still require a recovery ledger. Repayment requests, prior transfers, interest, affidavit details, synopsis content, hearing obligations and numbered headings use contextual checks. Scaled numeric amounts such as INR 1.5 lakh and INR 1,50,000 can be compared directly.

### Citation coverage

The local [index](section_index.json) contains 2,595 section numbers across 11 India Code editions. Each entry records the PDF URL, its SHA-256 digest, the physical contents page for each section number and explicit omission or repeal labels. The index uses printed numbers from the arrangement of sections, normalising letter suffixes and preserving gaps. It includes historical editions. Check amendments, commencement and savings independently.

`section_lookup` reports the contents lookup separately from `status`. An `unlisted_section` may have a contents entry but lack a reviewed passage in the [LAW-23 registry](../references/statutory-sources.json). `section_verified` is limited to reviewed authority and supported section paths. A matched context means the local topic check passed. It cannot establish the entire legal proposition. Review unfamiliar Acts, case law, disputed facts, unusual abbreviations and multiple legal regimes manually.

## Reading a report

- Each selected LAW-23 rule has an ID, severity, applicability text, evidence and status. Present means the configured signals were found. Missing means one or more signals were absent. A missing conditional cue leaves applicability unknown. Ordinary payment checks are excluded for identified Section 138 notices. Verify the actual route with the advocate.
- Each finding carries its rubric ID, severity, category, kind, message and span. Spans use zero-based, half-open Unicode character offsets in extracted text. Lines and PDF pages start at one. For omissions, the zero-length insertion anchor includes `placement` (before or after) and `relative_to` (the suggested neighboring section). The `related_span` contains the actual neighboring line and its location. The checker uses the rubric order, then falls back to the annexure boundary or last nonblank line. Review the suggested placement against the original layout. Conflicts can include a related span. DOCX locations use document blocks and table cells.
- The top-level `overall_score` is conservative. Divide earned weight by all non-excluded weight, including unresolved rules, then multiply by 100. A rule with unknown applicability contributes no credit and no deduction. Its weight appears in `unassessed_weight`. Rules classified as inapplicable without findings are excluded entirely.
- Compare `scoring.automated_score` (earned weight over assessed weight) with `coverage_percent` (assessed rule count over non-excluded count) and `weighted_coverage_percent`. Scores and coverage use different denominators. The JSON lists unresolved and excluded IDs. Review these lists before comparing two drafts. The overall score is a lower estimate of supported coverage and can be low on a sound draft when many conditions are unresolved.
- Critical rules weigh 3, major 2 and minor 1. An assessed omission or a full finding loses the entire weight. A review warning on an otherwise present rule loses half. The largest deduction applies once per rule. Extraction warnings collectively add 0.5 to both assessed weight and deductions. These figures measure screening outcomes, not legal compliance.
- A citation can include multiple sections, including references joined by `r/w`. The report links the reviewed passage or the contents page where available. Unsupported subdivisions go to review.
- For best results label parties, cheque numbers, FIR numbers, principal, payments received and balance. Use consistent roles. English whole-rupee amounts support thousand, lakh and crore, including parenthesised expansions. Near-matches to a declared party name need human confirmation. Label cheque date, presentation, memo, bank information received, notice sent, notice received and filing date separately. Use day/month/year, ISO dates or English month names in either order, including February 20, 2026. Missing bank receipt evidence leads to a review warning for a long memo-to-notice gap. Calendar checks are screening estimates, subject to service, holidays, condonation, special law and current directions.
- Facts comparison uses typed values, labels and ordered statement matching. Unsupported claims are prompts for inspection. Rephrasing, multiple instruments, instalments, name variants and disputed attribution can cause false alarms. Unlabelled entities, unusual layouts, fractional amounts, implicit claims, subsections, case law and unsupported languages can be missed. A statement with familiar words can still be false.
- PDFium and RapidOCR run locally for image-bearing or text-poor PDF pages. The longer extraction is retained and image processing is flagged for inspection. Fully unreadable files return an error. A page with unreadable content, small print, handwriting, annotations or a mixed text layer can still lose information. DOCX text boxes, tracked changes, notes and embedded objects can also escape extraction. Inspect the original before relying on the output.

## Version 0.4.0 review notes

- The checker looks for body text under grounds, prayers, jurisdiction, notice facts, demand and legal basis headings. Blank headings and recognised placeholders can trigger omissions. Inspect the evidence to judge substance.
- Subject, Sub and Re lines participate in statement matching when facts are supplied. Short standard titles are exempt. Paraphrases can still trigger a review.
- For multiple cheques, label each number and follow it with its own amount or cheque date and event dates. Distinct described instruments are checked separately. Bare number changes still trigger review. Interleaved references, joint notices and tables without labels can be ambiguous.
- Section 138 screening recognises duration both before and after the action. It uses the [statutory text](https://indiacode.gov.in/server/api/core/bitstreams/82bf1927-5e52-4aab-a876-50552c5952cd/content#page=28) for the notice and payment windows. Verify the applicable law and triggering events independently.

See the [rubric review](../reports/LAW23_REVIEW.md) for the sources, filing assumptions and remaining legal checks.

## Version 0.4.3 review notes

- The compensation check reads English and numeric percentages and explicit rupee requests against one labelled cheque amount. Confirm the basis manually for multiple cheques, scaled amounts and complex clauses.
- Company screening looks for responsibility and control of the business or facts suggesting consent, connivance or neglect. Confirm the role and timing for each person.
- Operational-creditor screening recognizes exact Form 3 and Form 4 identifiers. Confirm invoice attachment, service and form contents separately.
- The Section 480 check recognizes numerical and written sentence lengths. A missing hearing reference is a prompt to inspect the record. A textual match cannot establish that a hearing took place.
- Present-tense employment paraphrases are compared with the occupation and party preserved. Other paraphrases can still require human review.

## Version 0.4.4 context checks

- Express denials of notice or jurisdiction can override a keyword match. Inspect attributed statements, competing accounts and any jurisdiction objections separately.
- When a printed notice date and dispatch date appear together, identify the actual dispatch. The checker recognizes common postal and courier phrases. The Section 138 citation check distinguishes notice and payment limits from filing and presentation periods.
- Explicit outstanding balances and unqualified payment demands are compared with the ledger. Label instalments, settlements and additional charges separately.
- With source facts, the checker compares reasons in prayers and other requests with the supplied statements. The finding highlights the unsupported reason where it can be isolated. Confirm the facts manually for indirect or ambiguous phrasing.

## Version 0.4.5 and Deva's drafting templates

The CLI and Python API accept `sec_138_ni_act_complaint` and `regular_bail_application` alongside `sec138_complaint` and `regular_bail`. Both systems use `legal_notice`. Output always uses the original checker names. Pass a rendered draft as input. A skeleton JSON file describes a template and cannot be scored as a draft.

The checker links a notice to the sending action in the same clause and distinguishes service from dispatch. It checks explicit denials, branch locations outside the stated jurisdiction and unqualified payment instructions. Label separate charges and part payments. Review ambiguous dates, indirect speech and conflicting accounts manually. A heading can guide the placement of a missing section without proving its contents.

To repeat the upstream comparison, point `DEVA_DRAFTING_ROOT` to a checkout of the [pinned revision](https://github.com/DEVA266/drafting-documents/tree/0c38b5267c070174eee2f6d07dac52c14ef78b1f). The test reads the JSON files locally, verifies the manifest and exercises the headings with synthetic text.

```sh
DEVA_DRAFTING_ROOT=/path/to/drafting-documents python -m unittest discover -s tests -p 'test_law24_sentences.py'
```

## Version 0.4.6

- Payment instructions include direct requests such as “We demand that you pay”. Qualified instalments and additional fees need separate labels.
- An express denial of cheque presentation can invalidate both presentation checks. A statement of full payment within the cure period can contradict an earlier statement of default. The finding points to the contrary assertion.
- The Section 138 checker reports an incompatible deadline starting event as `incorrect_statutory_trigger`. The related span points to the citation. Ordinary postal receipt and dispatch remain distinct. Explicit delivery by hand provides a single date for both checks.
- With source facts, a prayer can contain an independently checked factual reason. Include that reason in the source facts. Review paraphrases and disputed statements manually.

See the [six paired checks](../reports/LAW24-assertions.csv) for the scores and offending text.

## Version 0.4.7

The checker reads numbered template headings and looks for the section body before the next heading. Check a finding of `empty_section` at the reported heading. Missing content with no heading still has an insertion anchor.

Bail undertakings are assessed for attendance, non-interference and non-repetition. A refusal can override earlier promises. Section 138 period checks link a stated duration with the action even when the triggering event is described between them. With `--facts`, the checker separates factual reasons in titles from ordinary document names and statutory citations.

These checks use English text patterns. Review ambiguous wording, conflicting accounts and unconventional layouts. The [paired cases](../reports/LAW24-sections.csv) describe the tested changes and controls.
