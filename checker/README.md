# LAW-24 standalone checker

Install with `python3 -m pip install .` in an activated virtual environment for runtime use. Use `python3 -m pip install -r requirements-dev.txt` for development and tests. The command reads files locally and writes one JSON object to stdout. It calls no network services. With dependencies installed, `./check` also runs from the source tree.

```sh
check --type legal_notice --draft draft.docx --facts facts.txt > report.json
check --type sec138_complaint --draft tests/drafts/sec138_complaint_1.txt
check --type regular_bail --draft tests/drafts/regular_bail_2.txt --facts tests/drafts/bail_facts.txt
```

The input can come from any drafting system. Use English, UTF-8 TXT, DOCX or text-based PDF, up to 25 MiB and 500 PDF pages. The optional facts file accepts the same formats. Exit code 0 means the report was produced, including drafts with findings. Invalid or unreadable input exits 2 with a JSON error on stderr. Do not send client material in examples or commit reports containing private text.

## Reading a report

- Each selected LAW-23 rule has an ID, severity, applicability text, evidence and status. Present means the configured signals were found. Missing means one or more signals were absent. A missing conditional cue leaves applicability unknown. Ordinary payment checks are excluded for identified Section 138 notices. Verify the actual route with the advocate.
- Each finding carries its rubric ID, severity, category, kind, message and span. Spans use zero-based, half-open Unicode character offsets in extracted text. Lines and PDF pages start at one. A missing clause has no offending text, so its empty insertion anchor points to the end of the draft. Conflicts can include a related span. DOCX locations use document blocks and table cells.
- The top-level `overall_score` is conservative. Divide earned weight by all non-excluded weight, including unresolved rules, then multiply by 100. A rule with unknown applicability contributes no credit and no deduction. Its weight appears in `unassessed_weight`. Rules classified as inapplicable without findings are excluded entirely.
- Compare `scoring.automated_score` (earned weight over assessed weight) with `coverage_percent` (assessed rule count over non-excluded count) and `weighted_coverage_percent`. Scores and coverage use different denominators. The JSON lists unresolved and excluded IDs. Review these lists before comparing two drafts. The overall score is a lower estimate of supported coverage and can be low on a sound draft when many conditions are unresolved.
- Critical rules weigh 3, major 2 and minor 1. An assessed omission or a full finding loses the entire weight. A review warning on an otherwise present rule loses half. The largest deduction applies once per rule. Extraction warnings collectively add 0.5 to both assessed weight and deductions. These figures measure screening outcomes, not legal compliance.
- Citation checks use the local statutory registry and sentence-level topic cues. The checker bounds NI Act and BNSS section numbers against the cited editions and checks known subdivisions of NI Act 138 and 142 and BNSS 483. Unsupported subdivisions go to review. A match records a section and a plausible context. An unlisted item requires manual verification. Neither a registry match nor the numerical score establishes legal correctness.
- For best results label parties, cheque numbers, FIR numbers, principal, payments received and balance. Use consistent roles. English whole-rupee amounts support thousand, lakh and crore, including parenthesised expansions. Near-matches to a declared party name need human confirmation. Label cheque date, presentation, memo, bank information received, notice sent, notice received and filing date separately. Use day/month/year, ISO dates or English month names in either order, including February 20, 2026. Missing bank receipt evidence leads to a review warning for a long memo-to-notice gap. Calendar checks are screening estimates, subject to service, holidays, condonation, special law and current directions.
- Facts comparison uses typed values, labels and ordered statement matching. Unsupported claims are prompts for inspection. Rephrasing, multiple instruments, instalments, name variants and disputed attribution can cause false alarms. Unlabelled entities, unusual layouts, fractional amounts, implicit claims, subsections, case law and unsupported languages can be missed. A statement with familiar words can still be false.
- PDFium and RapidOCR run locally for image-bearing or text-poor PDF pages. The longer extraction is retained and image processing is flagged for inspection. Fully unreadable files return an error. A page with unreadable content, small print, handwriting, annotations or a mixed text layer can still lose information. DOCX text boxes, tracked changes, notes and embedded objects can also escape extraction. Inspect the original before relying on the output.

## Version 0.4.0 review notes

- The checker looks for body text under grounds, prayers, jurisdiction, notice facts, demand and legal basis headings. Blank headings and recognised placeholders can trigger omissions. Inspect the evidence to judge substance.
- Subject, Sub and Re lines participate in statement matching when facts are supplied. Short standard titles are exempt. Paraphrases can still trigger a review.
- For multiple cheques, label each number and follow it with its own amount or cheque date and event dates. Distinct described instruments are checked separately. Bare number changes still trigger review. Interleaved references, joint notices and tables without labels can be ambiguous.
- Section 138 screening recognises duration both before and after the action. It uses the [statutory text](https://www.indiacode.nic.in/bitstream/123456789/15327/1/negotiable_instruments_act%2C_1881.pdf#page=28) for the notice and payment windows. Verify the applicable law and triggering events independently.

See the [rubric review](../reports/LAW23_REVIEW.md) for the sources, filing assumptions and remaining legal checks.
