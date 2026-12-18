# LAW-24 acceptance report

The standalone checker reads the three LAW-23 version 1.6.0 rubrics from commit 4fcc146. It covers 25 notice, 22 complaint and 24 regular bail rules with 71 sets of text cues. The [CLI guide](../checker/README.md) documents installation and interpretation.

## Synthetic acceptance cases

The six hand-written drafts are independent of any generation system. Each link opens the exact sample or JSON result. The tests assert the expected rule and finding pairs, check severity against the rubric, and match extracted spans back to text.

| Draft | Expected issues caught | Findings | Automated | Coverage | Overall |
| --- | --- | ---: | ---: | ---: | ---: |
| [Notice 1](../tests/drafts/legal_notice_1.txt) with [facts](../tests/drafts/notice_facts.txt) | The stated balance differs from both the ledger calculation and the source. | 4 | 76.00 | 56.00% | [37.25](law24/legal_notice_1.json) |
| [Notice 2](../tests/drafts/legal_notice_2.txt) | Invalid February date, changed recipient, out-of-range section, missing demand. | 8 | 20.00 | 42.86% | [6.98](law24/legal_notice_2.json) |
| [Complaint 1](../tests/drafts/sec138_complaint_1.txt) | Changed cheque number, late notice and premature filing. | 6 | 70.00 | 72.73% | [53.85](law24/sec138_complaint_1.json) |
| [Complaint 2](../tests/drafts/sec138_complaint_2.txt) | Late presentation warning, late filing and missing jurisdiction. | 6 | 63.16 | 68.18% | [46.15](law24/sec138_complaint_2.json) |
| [Bail 1](../tests/drafts/regular_bail_1.txt) | Changed FIR number and custody before arrest. | 2 | 84.00 | 50.00% | [36.84](law24/regular_bail_1.json) |
| [Bail 2](../tests/drafts/regular_bail_2.txt) with [facts](../tests/drafts/bail_facts.txt) | Unsupported purchase, changed applicant, mismatched citation and missing prayer. | 8 | 52.00 | 50.00% | [22.81](law24/regular_bail_2.json) |

## Follow-up checks in version 0.4.0

The [follow-up suite](../tests/test_law24_followup.py) adds 23 tests. The CLI tests run the following five cases through TXT, DOCX and PDF. They compare scores across formats and check finding IDs, severity, locations and spans. Each original seeded draft retains its score.

| Review case | Observed outcome | Control |
| --- | --- | --- |
| Grounds heading with no body | BAIL-005 reports an empty section | Grounds on the following line count |
| Section 138 claim allowing 90 days to send a notice | S138-005 identifies the erroneous duration | Correct demand and payment periods pass |
| Bank information on January 1 and notice sent February 20, 2026 | S138-005 flags late dispatch | Day 30 passes and day 31 triggers review |
| Hotel ownership asserted only in a subject line | BAIL-004 flags unsupported content | Matching evidence and neutral titles pass |
| Two different cheque numbers with separate amounts | No cross-cheque conflict | Changed amounts for the same cheque and amounts swapped against the facts are caught |

The full local suite passed 154 tests. The standalone package omits the two snapshot-dependent checks at runtime. They require the separately held LAW-23 skeletons. These checks use synthetic data and cover specific phrasing and layouts.

## Pre-merge regression review in version 0.3.0

The [audit tests](../tests/test_law24_audit.py) reproduce the eight pre-merge failures and include counterexamples. The checker flags party placeholders, blank signatures, changed places, narrative name variations, incorrect statutory periods, inconsistent rupee words and figures, negated debt allegations and a late notice expressed in prose. The periods and debt checks use [Section 138 of the Negotiable Instruments Act](https://www.indiacode.nic.in/bitstream/123456789/2189/1/a1881-26.pdf#page=28). These are targeted patterns. They cannot establish the truth of allegations or determine whether a particular notice was served.

A separate bail control has 12 assessed rules out of 24, all passing. Its automated score is 100, its count coverage is 50%, and the overall score is 43.86 because 25 of 57 severity points are supported. The other 32 points await applicability review. There are no recorded failures on this control.

## Earlier regression checks

The factory-in-Pune claim, swapped parties, changes to small quantities and reversed negations now trigger factual review. An unchanged source statement passes the corresponding control. The checker flags NI Act 138(999) as an invalid subdivision and BNSS 999 as outside the checked range. Neither case receives a perfect score. A section absent from the registry but within a known range goes to review. Partial extraction also reduces the score.

## Verification and limits

Run `python -m unittest discover -s tests -p 'test_law24*.py' -v` for 107 checker tests. All six seeded drafts yielded identical findings and scores in TXT, DOCX and PDF. Two raster pages tested OCR with and without a selectable footer. The suite also builds a DOCX with a table and a multipage PDF with one blank page. The installed command produced the same six JSON reports as the repository executable. Run both LAW-23 validators and the full suite as described in the root README.

These fixtures demonstrate detection of the listed errors. They cannot measure real-world precision or recall. Notice 1 illustrates why the actual findings matter. The two findings on its balance deduct the same rubric weight only once. Examine the actual findings before approval. Citation relevance, applicability, factual support and legal deadline calculations require advocate review.
