# LAW-24 acceptance report

The standalone checker reads the three LAW-23 version 1.6.0 rubrics from commit 4fcc146. It covers 25 notice, 22 complaint and 24 regular bail rules with 71 sets of text cues. The [CLI guide](../checker/README.md) documents installation and interpretation.

## Synthetic acceptance cases

The six hand-written drafts are independent of any generation system. Each link opens the exact sample or JSON result. The tests assert the expected rule and finding pairs, check severity against the rubric, and match extracted spans back to text.

| Draft | Expected issues caught | Findings | Score |
| --- | --- | ---: | ---: |
| [Notice 1](../tests/drafts/legal_notice_1.txt) with [facts](../tests/drafts/notice_facts.txt) | The stated balance differs from both the ledger calculation and the source. | 3 | [86.36](law24/legal_notice_1.json) |
| [Notice 2](../tests/drafts/legal_notice_2.txt) | Invalid February date, changed recipient, out-of-range section, missing demand. | 8 | [20.00](law24/legal_notice_2.json) |
| [Complaint 1](../tests/drafts/sec138_complaint_1.txt) | Changed cheque number, late notice and premature filing. | 6 | [69.70](law24/sec138_complaint_1.json) |
| [Complaint 2](../tests/drafts/sec138_complaint_2.txt) | Late presentation warning, late filing and missing jurisdiction. | 6 | [66.67](law24/sec138_complaint_2.json) |
| [Bail 1](../tests/drafts/regular_bail_1.txt) | Changed FIR number and custody before arrest. | 2 | [84.00](law24/regular_bail_1.json) |
| [Bail 2](../tests/drafts/regular_bail_2.txt) with [facts](../tests/drafts/bail_facts.txt) | Unsupported purchase, changed applicant, mismatched citation and missing prayer. | 7 | [56.00](law24/regular_bail_2.json) |

## Regression checks in version 0.2.0

The factory-in-Pune claim, swapped parties, changes to small quantities and reversed negations now trigger factual review. An unchanged source statement passes the corresponding control. The checker flags NI Act 138(999) as an invalid subdivision and BNSS 999 as outside the checked range. Neither case receives a perfect score. A section absent from the registry but within a known range goes to review. Partial extraction also reduces the score.

## Verification and limits

Run `python -m unittest discover -s tests -p 'test_law24*.py' -v` for 54 checker tests. All six seeded drafts yielded identical findings and scores in TXT, DOCX and PDF. Two raster pages tested OCR with and without a selectable footer. The suite also builds a DOCX with a table and a multipage PDF with one blank page. The installed command produced the same six JSON reports as the repository executable. Run both LAW-23 validators and the full suite as described in the root README.

These fixtures demonstrate detection of the listed errors. They cannot measure real-world precision or recall. A high score can coexist with a significant error, as Notice 1 illustrates. The two findings on its balance deduct the same rubric weight only once. Examine the actual findings before approval. Citation relevance, applicability, factual support and legal deadline calculations require advocate review.
