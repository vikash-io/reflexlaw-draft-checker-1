# Source verification log

Records each attempt to access a source and what came back. A source is marked verified only when its official text was opened and the cited section or paragraph was checked. Nothing in this log is marked verified.

**Reviewer:** not assigned. Advocate review is required before any source is relied on.

## Official excerpts checked on 18 December 2026

The [review record](../reports/LAW23_REVIEW.md) lists the provisions and official links checked for seven entries. The status `official_excerpt` records access to specific passages only. The Supreme Court PDF for the synopsis and contact directions could not be opened during this review.

## Access attempts (15 December 2026)

| Source | Attempt | Result | Resulting status |
| --- | --- | --- | --- |
| indiacode.gov.in (all `handle` URLs in the rubrics) | Fetch tool | Blocked by robots policy (ROBOTS_UNREACHABLE) | not_accessed |
| indiacode.gov.in | Device proxy | HTTP 403 on CONNECT | not_accessed |
| rbi.org.in (RBI/2011-12/251) | Fetch tool | Returned a model-written summary, not the verbatim circular | summary_only |
| rbi.org.in | Device proxy | HTTP 403 on CONNECT | not_accessed |
| api.sci.gov.in / sci.gov.in (*Sanjabij Tari* PDF) | Fetch tool | Returned a model-written summary, not verbatim | summary_only |
| api.sci.gov.in | Device proxy | HTTP 403 on CONNECT | not_accessed |
| egazette.gov.in | Fetch tool | Homepage only; no notification retrieved | homepage_only |
| Secondary reproductions (MSMED, BNSS, NI Act, BNSS s.483) | Search and fetch | Reproductions and summaries; no official copies | reproduction_only or secondary_only |
| Deva's PDFs (six in `corpus/PDF-sources/`) | Not opened | Git LFS objects not fetched; content not reviewed | not_accessed |

## Notes

- The device proxy and the fetch tool both failed for the official Indian statute and judgment sites. No change to any rubric has been made on the basis of a reproduction alone.
- Where the rubric cites a reproduction, the rubric's notes say so. Those checks remain provisional.
- The conflicts recorded in the source documents (MSMED commencement date, the s.6 amendment target, the RBI three-month figure, and two URLs for s.478) are not resolved here.

## Next steps (not started)

1. Obtain official copies of the statute sections listed in `statutory-sources.json` from an accessible source (India Code or the Gazette), or from the person who supplies them.
2. Obtain the official *Sanjabij Tari* PDF and check paragraphs 36-A to 36-L, 38 and 40.
3. Obtain RBI/2011-12/251 directly and check the presentment period paragraph.
4. Record each result here and update `verification_status` in the registry only after the check.

## Additional access (master verification pass, 15 December 2026)

| Source | Attempt | Result | Resulting status |
| --- | --- | --- | --- |
| RBI/2011-12/251 (4 November 2011), rbi.org.in | Web search returning rbi.org.in notification pages | Search-result text from rbi.org.in shows the directive to banks, the reduction from six to three months for cheques, drafts and pay orders presented beyond the period, and effect from 1 April 2012. Text was not opened in full. | reproduction_only |
| India Code (indiacode.gov.in), s.138 NI Act and BNSS provisions | Fetch | Blocked (robots policy could not be read) | not_accessed |

Consequence: the three-month figure is now confirmed as the content of the RBI direction (from rbi.org.in search results). It remains a bank direction. It is not confirmed as the statutory presentment test in NI Act s.138. S138-012 stays `to_verify`.
