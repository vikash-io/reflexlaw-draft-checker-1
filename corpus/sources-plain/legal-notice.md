# Legal Notice: sources

Document type: `legal_notice`. Rubric: `rubrics/legal_notice.json` (24 rules). Machine-readable catalogue: [../sources-json/legal-notice.json](../sources-json/legal-notice.json).

Status: no source for this document type has been verified against official text. The official India Code and Gazette sites could not be accessed in the audit environment. See [../../references/source-verification-log.md](../../references/source-verification-log.md).

Three groups of source are kept separate below: legal authorities, secondary sources, and drafting examples.

## A. Legal authorities (primary)

These are the only sources that can support a legal statement in a rubric. Each is recorded in [../../references/statutory-sources.json](../../references/statutory-sources.json).

| Source ID | Provision | Rubric rules | Why it matters |
|---|---|---|---|
| STAT-CPC-1908-S80 | Code of Civil Procedure, 1908, s.80(1)-(3) | LN-CPC-001, 002, 003 | Notice before suing government or a public officer; two-month wait; urgent relief with leave. |
| STAT-INTEREST-1978-S3 | Interest Act, 1978, s.3(1)(b), 3(3)(a) | LN-PAY-003 | Interest claims; contractual interest excluded from s.3. |
| STAT-CONTRACT-1872-S73-S74 | Indian Contract Act, 1872, ss.73, 74 | LN-PAY-003 (textual) | Damages and stipulated penalties. |
| STAT-NI-1881-S138 | Negotiable Instruments Act, 1881, s.138 and provisos (a)-(c) | LN-NI-001 | Statutory demand: 30 days to notice; 15 days to pay. |
| STAT-TPA-1882-S106 | Transfer of Property Act, 1882, s.106 | LN-CTX-001 | Notice to terminate a lease; period; form. State rent laws not checked. |
| STAT-IBC-2016-S8 | Insolvency and Bankruptcy Code, 2016, s.8 | LN-CTX-002 | Demand notice by an operational creditor. |
| STAT-IBC-RULES-2016-R5 | IBBI (Application to Adjudicating Authority) Rules, 2016, rule 5 | LN-CTX-002 | Forms 3 and 4; delivery modes. Form numbers not verified. |
| STAT-MSMED-2006-S2-S15-S16 | MSMED Act, 2006, ss.2(b), 2(n), 15, 16 | LN-CTX-003 | Payment deadlines and interest for micro and small suppliers. |
| STAT-MSMED-AMEND-2026 | MSMED (Amendment) Act, 2026 (Act No. 16 of 2026, per secondary reports) | LN-CTX-003 (textual) | Amends definitions; reported to affect interest provisions. Act text not read. |
| NOTIF-MSMED-SO-5575E | Commencement notification S.O. 5575(E), 12 October 2026 (per secondary reports) | LN-CTX-003 (textual) | Brings the 2026 amendments into force. Not located or read. |
| STAT-AC-1996-S21 | Arbitration and Conciliation Act, 1996, s.21 | LN-CTX-004 | Commencement of arbitration on receipt of the request. |
| STAT-LIMITATION-1963 | Limitation Act, 1963 (provision not identified) | LN-GEN-009 (textual) | Limitation for the underlying claim. No specific provision is identified. |

## B. Secondary sources

Secondary sources describe the law. They do not establish it, and no rubric rule is verified by them.

- MSMED (Amendment) Act, 2026: Taxguru, TeamLease RegTech, Jurishour, Corpseed, Taxaj, a PIB factsheet, Indialegallive, and Bar & Bench (SEC-LN-001 to SEC-LN-008). The reports agree on a 15 October 2026 commencement for most sections, except Bar & Bench, which gives 13.08.2026. URLs were not recorded.
- CPC s.80(3): Advocatekhoj law-report summary (SEC-LN-009).
- TPA s.106(4) form requirements: Indian Kanoon reproduction (SEC-LN-010).
- TPA notice periods: unnamed secondary summaries (SEC-LN-011).

## C. Drafting examples (not legal authority)

Deva's repository supplies 17 Legal Notice samples (categories: cheque bounce, tenant eviction, money recovery, property dispute, salary non-payment, defamation, and general notices including consumer and breach of contract). They are practitioner templates from Vakiltech, Scribd, LawCentral, GetNyay and LegalRepublic. They are recorded as SMP-LN-* in the catalogue with `source_type: sample` and `verification_status: not_applicable`. They support drafting, and do not state any law.

## D. Skeleton references (Deva)

Deva's Legal Notice skeletons are compared with the rubrics in [../../reports/SKELETON_COMPARISON_REPORT.md](../../reports/SKELETON_COMPARISON_REPORT.md). They are referenced by path in [../../skeletons/PROVENANCE.json](../../skeletons/PROVENANCE.json). Their statutory references (for example the Section 141 note for cheque notices) are not legal authority for this project.

## E. Known gaps

1. LN-GEN-009: no limitation provision is identified.
2. LN-CPC-001 to 003: the statute text has not been read officially.
3. LN-CTX-001: State rent laws have not been checked.
4. LN-CTX-003: the amended Act and notification have not been read officially, and the sources conflict on s.14, s.15 and s.16.
5. LN-PAY-003: the Interest Act text has not been read officially.
