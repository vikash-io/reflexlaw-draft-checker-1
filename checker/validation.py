"""Checks where the presence of a label or keyword cannot establish completeness."""

import re
from difflib import SequenceMatcher

from .sections import sections, undertaking_evidence
from .clauses import DENIED_NOTICE, DENIED_JURISDICTION, contradictions, denials

EXECUTION = {
    "regular_bail": "BAIL-023",
    "legal_notice": "LN-GEN-007",
    "sec138_complaint": "S138-021",
}
EMPTY = re.compile(
    r"(?i)_{2,}|\.{3,}|\[\s*(?:insert\b[^\]\n]*|[a-z _/-]*?(?:name|signature|address|date|amount|place|here)|)\s*\]|<[^>\n]{1,60}>|\{\{[^}\n]+\}\}|\b(?:TBD|TODO|XXX+)\b"
)
FIELD = re.compile(
    r"(?im)^[ \t]*(?P<label>signature(?: of [\w ]+)?|signed by|place|date|applicant|petitioner|complainant|accused|sender|recipient|from|to|respondent|drawer|payee|name)(?: name)?[ \t]*[:\-][ \t]*(?P<value>[^\n]*)$"
)
DENIAL = re.compile(
    r"\b(?:does not (?:allege|plead|claim|assert|owe)|denies?|denied|no|without|never had)\b"
    r"[^.;\n]{0,48}?\b(?:debt|liability)\b|"
    r"\b(?:debt|liability)\b[^.;\n]{0,24}?\b(?:not (?:legally )?enforceable|unenforceable|did not exist|does not exist)\b",
    re.IGNORECASE,
)
PERSON = re.compile(r"\b[A-Z][a-z'-]+(?:[ \t]+[A-Z][a-z'-]+){1,2}\b")


def incomplete(report, rid, kind, span, message):
    report.results[rid]["status"] = "missing"
    report.results[rid]["evidence"] = []
    report.flag(rid, kind, span, message, category="completeness")


SECTION_LABELS = {
    "regular_bail": {"grounds": "BAIL-005", "prayer": "BAIL-022", "undertakings": "BAIL-010"},
    "sec138_complaint": {"prayer": "S138-020", "jurisdiction": "S138-008"},
    "legal_notice": {
        "demand": "LN-GEN-003",
        "facts": "LN-GEN-002",
        "legal basis": "LN-GEN-004",
    },
}


def check_empty_sections(report):
    """Require body text for recognised headings, even when a title contains rule cues."""
    blocks = list(sections(report.text))
    if report.doc_type == "regular_bail" and report.results["BAIL-010"]["status"] == "missing":
        _, refusal = undertaking_evidence(report.text, blocks)
        if refusal:
            mark_denial(report, "BAIL-010", refusal, "The applicant rejects a required undertaking.")
    for block in blocks:
        key = block.key.replace("_", " ")
        rid = SECTION_LABELS[report.doc_type].get(key)
        if not rid:
            continue
        # A filing-history recital belongs to BAIL-013. It cannot supply
        # the missing grounds simply because it follows that heading.
        evidence = None
        for line in re.compile(r"[^\r\n]+").finditer(report.text, *block.body):
            body = line[0].strip()
            if not body:
                continue
            if key == "grounds" and re.match(
                r"^(?:this is (?:the |my )?|the )?(?:first|second|previous|earlier|prior) bail application\b",
                body,
                re.IGNORECASE,
            ):
                continue
            if EMPTY.fullmatch(body) or re.fullmatch(
                r"(?:nil|none|n/?a|to follow|not (?:stated|provided|applicable)|reserved|pending|omitted)[.]?", body, re.IGNORECASE
            ):
                break
            if re.search(r"[a-z]{2}", body, re.IGNORECASE):
                start = line.start() + line[0].index(body)
                evidence = report.span((start, start + len(body)))
                break
        if evidence:
            if report.results[rid]["status"] == "present":
                report.results[rid]["evidence"].append(evidence)
            continue
        if report.results[rid]["status"] != "missing":
            incomplete(
                report,
                rid,
                "empty_section",
                block.heading,
                f"The {key} heading has no content before the next section.",
            )


UNSIGNED = re.compile(
    r"(?:not (?:yet )?signed|unsigned|awaiting signature|to be signed|signature pending|pending)[.!]?",
    re.IGNORECASE,
)


DENIED_DEMAND = re.compile(
    r"\b(?:no (?:payment )?demand (?:is|was|has been) (?:made|raised)"
    r"|(?:do|does) not demand (?:payment|repayment)|no payment is demanded)\b", re.I
)


def check_denials(report):
    patterns = {
        "sec138_complaint": (
            ("S138-005", DENIED_NOTICE, "The draft denies sending the notice."),
            ("S138-008", DENIED_JURISDICTION, "The draft denies or omits jurisdiction."),
        ),
        "legal_notice": (("LN-GEN-003", DENIED_DEMAND, "The draft disclaims a demand."),),
    }
    for rid, pattern, reason in patterns.get(report.doc_type, ()):
        for match in denials(report.text, pattern):
            mark_denial(report, rid, match.span(), reason)
    if report.doc_type == "sec138_complaint":
        for rid, span, reason in contradictions(report.text):
            mark_denial(report, rid, span, reason)


def mark_denial(report, rid, span, reason):
    # Replace an insertion anchor with the explicit contrary assertion.
    report.findings[:] = [
        item for item in report.findings
        if (item["rubric_id"], item["kind"]) != (rid, "missing")
    ]
    incomplete(report, rid, "negated_requirement", span, reason)


def validate_content(report):
    check_empty_sections(report)
    check_denials(report)
    execution = EXECUTION[report.doc_type]
    identified = {}
    for m in FIELD.finditer(report.text):
        label = m["label"].casefold()
        value = m["value"].strip()
        signature = label.startswith(("sign", "signed"))
        rid = (
            execution
            if signature or label in ("date", "place")
            else report.link("name")
        )
        placeholder = EMPTY.search(m["value"])
        if not value or placeholder or (signature and UNSIGNED.fullmatch(value)):
            span = (
                (
                    m.start("value") + placeholder.start(),
                    m.start("value") + placeholder.end(),
                )
                if placeholder
                else m.span()
            )
            incomplete(
                report,
                rid,
                "blank_signature" if signature else "placeholder",
                span,
                f"Complete the {label} field before submission.",
            )
        elif rid != execution:
            identified[value.casefold()] = m.span("value")
    for m in EMPTY.finditer(report.text):
        if any(f["span"]["start"] == m.start() for f in report.findings):
            continue
        if m[0].startswith("..."):
            continue
        report.flag(
            report.link("claim"),
            "placeholder",
            m.span(),
            "Check unresolved template text.",
            category="completeness",
            review=True,
        )
    # An unlabelled near-match is only a review signal. Distinct declared names
    # and people identified in clearly different roles must not be merged.
    for m in PERSON.finditer(report.text):
        candidate = m[0].casefold()
        if candidate in identified or FIELD.match(
            report.text[report.text.rfind("\n", 0, m.start()) + 1 : m.end()]
        ):
            continue
        for name, span in identified.items():
            if len(name.split()) != len(candidate.split()):
                continue
            diff = [(a, b) for a, b in zip(name.split(), candidate.split()) if a != b]
            if len(diff) == 1 and SequenceMatcher(None, *diff[0]).ratio() >= 0.75:
                report.flag(
                    report.link("name"),
                    "name_variation",
                    m.span(),
                    "Possible spelling change from a declared party. Confirm identity.",
                    related=span,
                    review=True,
                )
                break
    if report.doc_type != "sec138_complaint":
        return
    for m in DENIAL.finditer(report.text):
        if re.match(
            r"no (?:dispute|doubt|payment|objection|denial)\b", m[0], re.IGNORECASE
        ):
            continue
        prefix = re.split(r"[.;\n]", report.text[: m.start()])[-1]
        if re.search(r"\b(?:accused|defendant|drawer)\b", prefix, re.IGNORECASE):
            other_sentences = re.split(r"[.;\n]", report.text)
            if any(
                re.search(r"\b(?:enforceable|discharge|repayment)\b", s, re.IGNORECASE)
                and re.search(r"\b(?:debt|liability|loan|dues)\b", s, re.IGNORECASE)
                and not DENIAL.search(s)
                for s in other_sentences
            ):
                continue
        incomplete(
            report,
            "S138-003",
            "denied_debt",
            m.span(),
            "The text negates the debt or its enforceability. Verify the complainant's affirmative allegation.",
        )
