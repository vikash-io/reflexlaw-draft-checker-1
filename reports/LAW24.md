# LAW-24 acceptance report

The standalone checker reads the three LAW-23 version 1.6.0 rubrics from commit 4fcc146. It covers 25 notice, 22 complaint and 24 regular bail rules with 71 sets of text cues. The [CLI guide](../checker/README.md) documents installation and interpretation.

## Synthetic acceptance cases

The six hand-written drafts are independent of any generation system. Each link opens the exact sample or JSON result. The tests assert the expected rule and finding pairs, check severity against the rubric, and match extracted spans back to text.

| Draft | Expected issues caught | Findings | Score |
| --- | --- | ---: | ---: |
| [Notice 1](../tests/drafts/legal_notice_1.txt) with [facts](../tests/drafts/notice_facts.txt) | The stated balance differs from both the ledger calculation and the source. | 3 | [90.48](law24/legal_notice_1.json) |
| [Notice 2](../tests/drafts/legal_notice_2.txt) | Invalid February date, changed recipient, unlisted section, missing demand. | 8 | [33.33](law24/legal_notice_2.json) |
| [Complaint 1](../tests/drafts/sec138_complaint_1.txt) | Changed cheque number, late notice and premature filing. | 6 | [74.19](law24/sec138_complaint_1.json) |
| [Complaint 2](../tests/drafts/sec138_complaint_2.txt) | Late presentation warning, late filing and missing jurisdiction. | 6 | [70.59](law24/sec138_complaint_2.json) |
| [Bail 1](../tests/drafts/regular_bail_1.txt) | Changed FIR number and custody before arrest. | 2 | [84.00](law24/regular_bail_1.json) |
| [Bail 2](../tests/drafts/regular_bail_2.txt) with [facts](../tests/drafts/bail_facts.txt) | Unsupported purchase, changed applicant, mismatched citation and missing prayer. | 7 | [56.00](law24/regular_bail_2.json) |

## Verification and limits

Run `python -m unittest discover -s tests -p 'test_law24.py' -v` for 32 checker tests. The suite also builds a DOCX with a table and a multipage PDF with one blank page. The installed command produced the same six JSON reports as the repository executable. Run both LAW-23 validators and the full suite as described in the root README.

These fixtures demonstrate detection of the listed errors. They cannot measure real-world precision or recall. A high score can coexist with a significant error, as Notice 1 illustrates. The two findings on its balance deduct the same rubric weight only once. Examine the actual findings before approval. Citation relevance, applicability, factual support and legal deadline calculations require advocate review.
