"""Checks where the presence of a label or keyword cannot establish completeness."""

import re
from difflib import SequenceMatcher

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


def validate_content(report):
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
        if not value or placeholder:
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
