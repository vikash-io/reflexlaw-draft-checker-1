"""Local section lookup and conservative point-of-use checks."""

import re

from .numbers import PHRASE, number

ACTS = {
    "NI": r"N\.?\s*I\.?\s*Act|Negotiable Instruments Act",
    "BNSS": r"B\.?N\.?S\.?S\.?|Bharatiya Nagarik Suraksha Sanhita",
    "BNS": r"B\.?N\.?S\.?|Bharatiya Nyaya Sanhita",
    "CRPC": r"Cr\.?\s*P\.?\s*C\.?|Code of Criminal Procedure",
    "CPC": r"C\.?P\.?C\.?|Code of Civil Procedure",
    "CONTRACT": r"(?:Indian )?Contract Act",
    "TPA": r"Transfer of Property Act|TPA",
    "AC": r"Arbitration and Conciliation Act",
    "MSMED": r"MSMED Act",
    "IBC": r"IBC|Insolvency and Bankruptcy Code",
    "INTEREST": r"Interest Act",
}
TOPICS = {
    ("NI", "138"): r"cheque|dishonour|notice|debt|unpaid|complaint|payment",
    ("NI", "142"): r"jurisdiction|branch|court|limitation|cognizan|filing|complaint",
    ("NI", "141"): r"director|company|firm|partner",
    ("NI", "143A"): r"interim compensation",
    ("NI", "145"): r"evidence|affidavit",
    ("NI", "146"): r"memo|slip|bank",
    ("CPC", "80"): r"government|public officer|notice",
    ("TPA", "106"): r"lease|tenan",
}
for code, numbers in [("BNSS", "478 479 480 483 484 485"), ("CRPC", "436 437 439")]:
    for n in numbers.split():
        TOPICS[code, n] = r"bail|bond|surety|custody|release|detention"
PREFIX = r"\b(?:sections?|sec\.?|u/s|s\.)\s*"
NUM = r"\d+[A-Za-z]?(?:\s*\(\w+\))*"
SECTION = re.compile(PREFIX + rf"({NUM}(?:(?:\s*,\s*|\s+and\s+){NUM})*)", re.IGNORECASE)
ACT = re.compile(
    r"\b(?:" + "|".join(f"(?P<{k}>{v})" for k, v in ACTS.items()) + r")(?!\w)",
    re.IGNORECASE,
)


# Only constrain paths checked in the India Code texts cited in LAW23_REVIEW.
# Unknown paths elsewhere remain review items, never inferred from frequency.
PATHS = {
    ("NI", "138"): {"a", "b", "c"},
    ("NI", "142"): {"1", "1.a", "1.b", "1.c", "2", "2.a", "2.b"},
    ("BNSS", "483"): {"1", "1.a", "1.b", "2", "3"},
}
LAST_SECTION = {"NI": 148, "BNSS": 531}


def classify(code, num, part, row, context):
    if not code:
        return "unattributed_section"
    if code in LAST_SECTION and (
        len(num) > 4
        or int(re.match(r"\d+", num)[0]) > LAST_SECTION[code]
        or num.startswith("0")
    ):
        return "section_out_of_range"
    if not row:
        return "unlisted_section"
    path = ".".join(re.findall(r"\((\w+)\)", part)).lower()
    paths = PATHS.get((code, num))
    if path and paths is not None and path not in paths:
        return "invalid_subsection"
    if path and paths is None:
        return "citation_review"
    if code == "NI" and re.search(
        r"\b(?:grant(?:ing)? bail|bail application|regular bail|governs bail|arrest powers|police custody)\b",
        context,
        re.IGNORECASE,
    ):
        return "citation_mismatch"
    if (
        code == "BNSS"
        and num in {"478", "480", "483"}
        and re.search(
            r"cheque dishonour|notice period|demand notice|cheque validity",
            context,
            re.IGNORECASE,
        )
    ):
        return "citation_mismatch"
    topic = TOPICS.get((code, num))
    if (code, num) == ("NI", "138") and path:
        topic = {
            "a": "present|validity|drawn",
            "b": "notice|demand|thirty|30",
            "c": "receipt|pay|15|fifteen",
        }[path]
    if (code, num) == ("NI", "142") and path.startswith("2"):
        topic = "branch|jurisdiction|account|collection"
    if not topic or not re.search(topic, context, re.IGNORECASE):
        return "citation_review"
    return "matched"


def wrong_period(clause):
    """Check an asserted rule, not a recital of how many days actually elapsed."""
    if not re.search(
        r"\b(?:requires?|mandates?|allows?|must|shall|statutory|prescribes?|provides?|within|period|deadline)\b",
        clause,
        re.IGNORECASE,
    ):
        return None
    for match in re.finditer(
        rf"\b(\d{{1,4}}|{PHRASE})[ -]+(?:calendar )?days?\b", clause, re.IGNORECASE
    ):
        before = clause[: match.start()]
        if re.search(r"(?:not|rather than|instead of)\s*$", before, re.IGNORECASE):
            continue
        events = list(
            re.finditer(
                r"\b(?:pay(?:ment)?|make payment|notice|dispatch|send|issue)\b",
                before,
                re.IGNORECASE,
            )
        )
        # The governed action may follow the time expression, e.g.
        # "allows 90 days to send the demand notice".
        after = clause[match.end() :]
        action = re.match(
            r"\s+(?:for\s+(?:the\s+)?(?:drawer|payee|holder)\s+)?(?:to|for|within which to)\s+"
            r"(?:(?:the|a)\s+)?(?P<verb>pay(?:ment|ing)?|make\s+(?:the\s+)?payment|"
            r"send(?:ing)?|giv(?:e|ing)|dispatch(?:ing)?|issu(?:e|ing)|(?:demand\s+)?notice)\b",
            after,
            re.IGNORECASE,
        )
        if action:
            payment = action["verb"].lower().startswith(("pay", "make"))
        elif events:
            payment = events[-1][0].lower() in {"pay", "payment", "make payment"}
        else:
            continue
        expected = 15 if payment else 30
        days = int(match[1]) if match[1].isdigit() else number(match[1])
        if days is None or days == expected:
            continue
        if not re.search(
            r"\b(?:requires?|mandates?|allows?|must|shall|statutory|prescribes?|provides?|period|deadline)\b",
            clause,
            re.IGNORECASE,
        ):
            # Actual dispatch or payment sooner than the limit is compatible.
            if days < expected or not re.search(r"\bwithin\s*$", before, re.IGNORECASE):
                continue
        return expected, match.span()
    return None


def check_citations(report, sources):
    registry = {}
    for row in sources:
        sid = row["id"]
        if sid.startswith("STAT-"):
            for num in re.findall(r"-S(\d+[A-Z]?)", sid):
                registry[sid.split("-")[1], num] = row
        if sid == "STAT-CRPC-1973":
            for num in ("436", "437", "439"):
                registry["CRPC", num] = row
    for line in re.finditer(r"[^\n]+", report.text):
        context = line[0]
        acts = list(ACT.finditer(context))
        covered = set()
        # Handle abbreviated forms such as "BNSS 483" and "138(999) NI Act".
        # Keep original bounds so the finding still identifies the exact draft text.
        explicit = list(SECTION.finditer(context))
        matches = list(explicit)
        for candidate in re.finditer(rf"(?<![\w./-])({NUM})(?![\w./-])", context):
            if any(m.start() <= candidate.start() < m.end() for m in explicit):
                continue
            if re.fullmatch(r"(?:18|19|20)\d\d", candidate[0]):
                continue
            if any(
                (
                    a.end() <= candidate.start()
                    and context[a.end() : candidate.start()].isspace()
                )
                or (
                    candidate.end() <= a.start()
                    and context[candidate.end() : a.start()].isspace()
                )
                for a in acts
            ):
                matches.append(candidate)
        for match in sorted(matches, key=lambda m: m.start()):
            end = match.end()
            following = next(
                (
                    a
                    for a in acts
                    if a.start() >= end
                    and re.fullmatch(
                        r"[\s,]*(?:of\s+)?(?:the\s+)?",
                        context[end : a.start()],
                        re.IGNORECASE,
                    )
                ),
                None,
            )
            before = [
                a
                for a in acts
                if a.end() <= match.start()
                and re.fullmatch(
                    r"[\s,:-]*(?:\d{4}[\s,:-]*)?", context[a.end() : match.start()]
                )
            ]
            act = following or (before[-1] if before else None)
            if act:
                covered.add(act.start())
            code = act.lastgroup if act else None
            start = line.start() + min(
                match.start(), act.start() if act else match.start()
            )
            stop = line.start() + max(end, act.end() if act else end)
            for part in re.finditer(NUM, match[1]):
                num = re.match(r"\d+[A-Za-z]?", part[0])[0].upper()
                row = registry.get((code, num))
                rid = report.link("citation")
                if row:
                    rid = next(
                        (
                            x
                            for x in row["applicable_rubric_rule_ids"]
                            if x in report.rules
                        ),
                        rid,
                    )
                # Keep an adjacent sentence on the same line from justifying a citation.
                left = max(
                    context.rfind(". ", 0, match.start()),
                    context.rfind(";", 0, match.start()),
                )
                clause = re.split(r"\.\s+|;", context[end:])[0]
                local = context[left + 1 : match.start()] + " " + clause
                status = classify(code, num, part[0], row, local)
                period = None
                if (code, num) == ("NI", "138") and status in {
                    "matched",
                    "citation_review",
                }:
                    sentence = context[left + 1 : end + len(clause)]
                    period = wrong_period(sentence)
                    if period:
                        status = "incorrect_statutory_period"
                        expected, limits = period
                        rid = (
                            report.id_for("S138-005" if expected == 30 else "S138-006")
                            if report.doc_type != "regular_bail"
                            else report.link("citation")
                        )
                        start_of_sentence = line.start() + left + 1
                        report.flag(
                            rid,
                            status,
                            tuple(start_of_sentence + x for x in limits),
                            "Check the 30-day written demand window from receipt of bank information."
                            if expected == 30
                            else "Check the 15-day payment window from notice receipt.",
                            category="citations",
                            related=(start, stop),
                        )
                report.citations.append(
                    dict(
                        section=part[0],
                        act=code,
                        status=status,
                        source_id=row["id"] if row else None,
                        verification=row["verification_status"] if row else None,
                        **report.span((start, stop)),
                    )
                )
                if status != "matched" and not period:
                    report.flag(
                        rid,
                        status,
                        (start, stop),
                        {
                            "invalid_subsection": f"Section {num} has no matching subdivision {part[0]} in the checked text.",
                            "section_out_of_range": f"Section {num} is outside the checked {code} section range.",
                            "citation_mismatch": f"Section {part[0]} appears unrelated to the proposition.",
                        }.get(
                            status,
                            f"Check section {part[0]} manually. Local authority or topic evidence is incomplete.",
                        ),
                        category="citations",
                        review=status
                        not in {
                            "citation_mismatch",
                            "section_out_of_range",
                            "invalid_subsection",
                        },
                    )
        for a in acts:
            if a.start() not in covered:
                bounds = (line.start() + a.start(), line.start() + a.end())
                report.flag(
                    report.link("citation"),
                    "act_only",
                    bounds,
                    "Act recognised. Check applicability without a specific section.",
                    category="citations",
                    review=True,
                )
                report.citations.append(
                    dict(
                        act=a.lastgroup,
                        section=None,
                        status="act_only",
                        **report.span(
                            (line.start() + a.start(), line.start() + a.end())
                        ),
                    )
                )
        for m in re.finditer(r"\b(?:[A-Z][\w-]+ ){1,6}Act(?:,\s*\d{4})?\b", context):
            if not any(a.start() < m.end() and a.end() > m.start() for a in acts):
                report.flag(
                    report.link("citation"),
                    "unlisted_act",
                    (line.start() + m.start(), line.start() + m.end()),
                    "Act name outside local coverage. Verify authority.",
                    category="citations",
                    review=True,
                )
        for m in re.finditer(
            r"\b(?:Section|Sec\.)\s+(?:[XYZ?]+|_+)\b", context, re.IGNORECASE
        ):
            report.flag(
                report.link("citation"),
                "malformed_citation",
                (line.start() + m.start(), line.start() + m.end()),
                "Replace the section placeholder.",
                category="citations",
            )
