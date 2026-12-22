"""Local section lookup and conservative point-of-use checks."""

import json
import re
from functools import lru_cache
from pathlib import Path

from .numbers import PHRASE, number

ACTS = {
    "NI": r"N\.?\s*I\.?\s*Act|Negotiable Instruments Act",
    "BNSS": r"B\.?N\.?S\.?S\.?|Bharatiya Nagarik Suraksha Sanhita",
    "BNS": r"B\.?N\.?S\.?|Bharatiya Nyaya Sanhita",
    "CRPC": r"Cr\.?\s*P\.?\s*C\.?|Code of Criminal Procedure",
    "CPC": r"C\.?P\.?C\.?|Code of Civil Procedure",
    "CONTRACT": r"(?:Indian )?Contract Act",
    "TPA": r"Transfer of Property Act|TPA",
    "AC": r"Arbitration (?:and|&) Conciliation Act",
    "MSMED": r"MSMED Act|Micro,? Small and Medium Enterprises Development Act",
    "IBC": r"IBC|Insolvency and Bankruptcy Code",
    "INTEREST": r"Interest Act",
}
TOPICS = {
    ("NI", "138"): r"cheque|dishonour|notice|demand|debt|unpaid|complaint|payment",
    ("NI", "142"): r"jurisdiction|branch|court|limitation|cognizan|filing|complaint",
    ("NI", "118"): r"presum|consideration|negotiable instrument",
    ("NI", "139"): r"presum|holder|discharge|debt|liability",
    ("NI", "142A"): r"transfer|pending|drawer|jurisdiction|subsequent complaint",
    ("BNSS", "223"): r"examin|complain|cognizan|oath",
    ("BNSS", "531"): r"sav[ei]|repeal|pending|commencement|transition|CrPC",
    ("BNS", "65"): r"offen[cs]e|prosecutor|informant|hearing|rape",
    ("BNS", "70"): r"offen[cs]e|prosecutor|informant|hearing|rape",
    ("AC", "21"): r"arbitr|refer|commence|request|dispute",
    ("INTEREST", "3"): r"debt|interest|damages|written notice",
    ("CONTRACT", "73"): r"compensation|breach|loss|damage",
    ("CONTRACT", "74"): r"compensation|breach|penalty|liquidated",
    ("IBC", "8"): r"operational|demand|default|invoice|corporate debtor",
    ("MSMED", "2"): r"appoint|acceptance|supplier|enterprise",
    ("MSMED", "8"): r"memorandum|registration|platform",
    ("MSMED", "15"): r"payment|buyer|supplier|acceptance|forty.five|45",
    ("MSMED", "15A"): r"settlement|invoice|receivables|TReDS",
    ("MSMED", "16"): r"interest|bank rate|monthly rests",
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
PREFIX = r"(?:\b(?:sections?|secs?\.?|u\s*/\s*s\.?|ss?\.)|§§?)(?:\s*:)?\s*"
NUM = r"\d+(?:-?[A-Za-z]{1,2})?(?:[ \t]*\(\s*\w+\s*\))*"
JOIN = r"(?:\s*,\s*(?:and\s+)?|\s+(?:and|&|r/w|read with)\s+)"
SECTION = re.compile(
    PREFIX + rf"({NUM}(?:{JOIN}(?:{PREFIX})?(?!(?:18|19|20)\d\d\b){NUM})*)", re.I)
ACT = re.compile(
    r"\b(?:" + "|".join(f"(?P<{k}>{v})" for k, v in ACTS.items()) + r")(?!\w)",
    re.IGNORECASE,
)


# Only constrain paths checked in the India Code texts cited in LAW23_REVIEW.
# Unknown paths elsewhere remain review items, never inferred from frequency.
PATHS = {
    ("NI", "138"): {"a", "b", "c"},
    ("NI", "143A"): {"1", "1.a", "1.b", "2", "3", "4", "5", "6"},
    ("NI", "142"): {"1", "1.a", "1.b", "1.c", "2", "2.a", "2.b"},
    ("BNSS", "483"): {"1", "1.a", "1.b", "2", "3"},
}
LAST_SECTION = {"NI": 148, "BNSS": 531, "BNS": 358}
# Only reject subdivisions against an exhaustive list. Partial lists can
# confirm a reviewed path but never rule out another subdivision.
PATHS.update({
    ("NI", "141"): {"1", "2"}, ("NI", "142A"): {"1", "2", "3"},
    ("NI", "145"): {"1", "2"}, ("NI", "146"): set(), ("NI", "139"): set(),
    ("CPC", "80"): {"1", "1.a", "1.b", "1.bb", "1.c", "2", "3", "3.a", "3.b"},
    ("TPA", "106"): {"1", "2", "3", "4"},
    ("BNSS", "478"): {"1", "2"}, ("BNSS", "479"): {"1", "2", "3"},
    ("BNSS", "484"): {"1", "2"}, ("BNSS", "485"): {"1", "2", "3", "4"},
    ("BNS", "65"): {"1", "2"}, ("BNS", "70"): {"1", "2"},
})
REVIEWED = {
    ("NI", "118"): {"a"}, ("MSMED", "2"): {"b", "n"},
    ("INTEREST", "3"): {"1", "1.a", "1.b", "3", "3.a", "3.a.i", "3.a.ii"},
    ("IBC", "8"): {"1", "2", "2.a", "2.b", "2.b.i", "2.b.ii"},
    ("BNSS", "223"): {"1"}, ("BNSS", "531"): {"2", "2.a"},
    ("BNSS", "480"): {"1", "1.i", "1.ii", "3", "3.a", "3.b", "3.c"},
}
# A section number embedded in an ID can be a rule, a source year or
# a set of related sections. Index the statute separately in those cases.
MULTI = {
    "STAT-CRPC-1973": ("436", "437", "439"),
    "STAT-MSMED-2006-S2-S15-S16": ("2", "8", "15", "15A", "16"),
}


@lru_cache(maxsize=1)
def section_index():
    return json.loads(Path(__file__).with_name("section_index.json").read_text(encoding="utf-8"))


def lookup(code, number):
    """The contents page is evidence of numbering only, never of current force."""
    if not code:
        return "unattributed", None
    entry = section_index()[code]
    page = entry["pages"].get(number)
    if not page:
        return "not_indexed", entry["url"]
    state = "omitted_or_repealed" if number in entry["omitted"] else "listed"
    return state, f'{entry["url"]}#page={page}'


def authority_url(record, number):
    if not record:
        return None
    urls = record.get("review_evidence", {}).get("urls", [])
    if len(urls) > 1:
        page = {
            "CRPC": {"436": 152, "437": 153, "439": 155},
            "MSMED": {"2": 5, "8": 10}, "CONTRACT": {"74": 31},
            "NI": {"139": 28}, "BNS": {"70": 39},
        }.get(record["id"].split("-")[1], {}).get(number)
        if page:
            return next((u for u in urls if u.endswith(f"#page={page}")), urls[0])
    return record.get("official_source_url")


# Restrict carry-over to a complaint, a reviewed provision, and a local
# proposition. An explicit statute always takes precedence.
COMPLAINT_CUES = {
    "138(a)": r"present(?:ed|ation)|validity",
    "138(b)": r"notice|demand",
    "138(c)": r"fail(?:ed|ure) to pay|non.payment|fifteen days",
    "141": r"vicarious|directors?|partners?|company",
    "142(1)(b)": r"limitation|filing|cause of action",
    "142(2)": r"jurisdiction|collection branch|payee.s account",
}


def inferred_act(doc_type, part, clause):
    if doc_type != "sec138_complaint":
        return None
    if ACT.search(clause) or re.search(r"\b(?:Act|Code|IPC|Sanhita|Rules|Regulations)\b", clause, re.I):
        return None
    path = re.sub(r"\s+", "", part).lower()
    cue = COMPLAINT_CUES.get(path)
    if cue and re.search(rf"\b(?:{cue})\b", clause, re.I):
        return "NI"
    return None


# BNS section text page, BNSS First Schedule page, classification and topic.
# Only exact subdivisions checked in the indexed editions are included.
CHARGES = {
    "65(1)": (38, 178, "non-bailable", r"rape|offen[cs]e"),
    "65(2)": (38, 178, "non-bailable", r"rape|offen[cs]e"),
    "70(2)": (39, 179, "non-bailable", r"rape|offen[cs]e"),
    "115(2)": (51, 185, "bailable", r"hurt"),
    "303(2)": (89, 209, "non-bailable", r"theft|stol\w+"),
    "309(4)": (91, 210, "non-bailable", r"robbery"),
    "318(4)": (96, 212, "non-bailable", r"cheat\w*|dishonest\w*"),
}


# A charge recorded in the case history may be explained in the following
# allegation. Never borrow a topic from another citation or a defence denial.
ALLEGATION = re.compile(
    r"^\s*(?:[^.;\n]{0,25}\b(?:private complaint|complaint case)\b"
    r"(?:\s*(?:,|and|with)\s*(?:there is |involving )?no FIR)?\.\s*)?"
    r"(?:the\s+)?(?:police|prosecution|complainant|informant)\s+"
    r"(?:alleges?|says?|claims?|states?)\s+(?:that\s+)?([^.;\n]{1,360})", re.I
)
CHARGE_FACTS = {
    "303(2)": r"\b(?:took|removed|carried away)\b.{1,150}\bwithout (?:\w+ )?(?:consent|permission)\b",
    "309(4)": r"\b(?:took|seized|snatched)\b.{1,120}\b(?:by force|at knifepoint|at gunpoint)\b",
    "318(4)": r"\binduced\b.{1,90}\b(?:transfer|deliver|pay)\b.{1,110}\bnever intended\b",
}


def charge_support(part, topic, local, following):
    if re.search(rf"\b(?:{topic})\b", local, re.I):
        return True
    if not re.search(r"\b(?:FIR|police station|charge[ds]?|section recorded|allegation|offen[cs]e|booked)\b", local, re.I):
        return False
    if re.search(r"\b(?:not|no|never|denied|precedent|judgment|instead)\b", local, re.I):
        return False
    # Permit one intervening sentence about the procedure in a complaint case.
    match = ALLEGATION.match(following)
    if not match or ACT.search(match[1]) or SECTION.search(match[1]):
        return False
    claim = match[1]
    if re.search(r"\b(?:not|didn't|denied|neither|no|never(?! intended))\b", claim, re.I):
        return False
    return bool(re.search(rf"\b(?:{topic})\b", claim, re.I)
                or (part in CHARGE_FACTS and re.search(CHARGE_FACTS[part], claim, re.I)))


def citation_rule(report, code, number, part, row):
    if code == "BNS" and report.doc_type == "regular_bail":
        return "BAIL-001"
    if code == "NI" and report.doc_type == "sec138_complaint":
        path = re.sub(r"\s+", "", part).lower()
        for stem, rule in (("138(a)", "004"), ("138(b)", "005"), ("138(c)", "006"),
                           ("141", "013"), ("142(1)(a)", "001"), ("142(1)(b)", "007"), ("142(2)", "008")):
            if path.startswith(stem):
                return "S138-" + rule
    if row:
        for rid in row["applicable_rubric_rule_ids"]:
            if rid in report.rules:
                return rid
    return report.link("citation")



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
    if row.get("verification_status") != "official_excerpt":
        return "citation_review"
    path = ".".join(re.findall(r"\(\s*(\w+)\s*\)", part)).lower()
    paths = PATHS.get((code, num))
    if path and paths is not None and path not in paths:
        return "invalid_subsection"
    if path and paths is None and path not in REVIEWED.get((code, num), set()):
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
    if code == "BNSS" and num in {"478", "480", "483"}:
        lower = re.search(r"\b(?:magistrate|lower court)\b", context, re.I)
        higher = re.search(r"\b(?:high court|court of sessions?|sessions judge)\b", context, re.I)
        if re.search(r"\b(?:grant|seek\w*|apply|application for|release)\b", context, re.I):
            if (num == "480" and higher and not lower and path != "3") or (
                num == "483" and lower and not higher and path != "1.b"
            ):
                return "citation_review"
        if num == "478" and re.search(r"\bnon[- ]?bailable\b", context, re.I):
            return "citation_review"
    topic = TOPICS.get((code, num))
    if (code, num) == ("NI", "138") and path:
        topic = {
            "a": "present|validity|drawn",
            "b": "notice|demand|thirty|30",
            "c": "receipt|pay|15|fifteen",
        }[path]
    if (code, num) == ("NI", "142") and path.startswith("2"):
        topic = "branch|jurisdiction|account|collection"
    if (code, num) == ("NI", "142") and path == "1.b":
        topic = r"month|limitation|delay|fil(?:e|ing)|cause of action"
    if (code, num) == ("BNSS", "480") and path.startswith("3"):
        topic = r"condition|undertak|attend|tamper|evidence|influence|similar offen"
    if (code, num) == ("BNSS", "483") and path == "2":
        topic = r"informant|presence|attend|authori[sz]ed"
    if (code, num) == ("BNSS", "479"):
        topic = r"under[ -]?trial|detention|custody|maximum|half|third"
    if (code, num) == ("BNS", "70") and path != "2":
        return "citation_review"
    if not topic or not re.search(topic, context, re.IGNORECASE):
        return "citation_review"
    return "matched"


DURATION = re.compile(
    rf"\b(?P<count>\d{{1,4}}|{PHRASE}|an?)[ -]+(?:calendar )?"
    r"(?P<unit>days?|weeks?|months?|years?)\b", re.I,
)
ASSERTION = re.compile(
    r"\b(?:requires?|mandates?|allows?|permits?|must|shall|statutory|prescribes?|"
    r"provides?|period|deadline|time limit|gives? (?:the )?(?:payee|drawer|holder)|"
    r"(?:payee|drawer|holder) has)\b", re.I,
)
ACTION = re.compile(
    r"\s+(?:(?:time limit|deadline|period|window)\s+)?"
    r"(?:for\s+(?:the\s+)?(?:drawer|payee|holder)\s+)?(?:to|for|within which to)\s+"
    r"(?:(?:the|a)\s+)?(?P<verb>pay(?:ment|ing)?|make\s+(?:the\s+)?payment|"
    r"send(?:ing)?|giv(?:e|ing)|dispatch(?:ing)?|issu(?:e|ing)|serv(?:e|ing)|(?:demand\s+)?notice)\b",
    re.I,
)


# "30 days from receiving bank information to send notice": the event
# between the duration and the action establishes the start of the clock.
OFFSET = re.compile(r"^\s*,?\s*(?:from|following|after|of|upon|starting|counted|reckoned)\b", re.I)
OTHER_ACTION = re.compile(
    r"\b(?:to|for)\s+(?:fil(?:e|ing)|present(?:ing|ation)?|lodge|bring|institute)\b", re.I
)


def deadline_action(after):
    direct = ACTION.match(after)
    if direct or not OFFSET.match(after):
        return direct
    # Do not borrow a verb from a different deadline in the same sentence.
    tail = re.split(r"[;.!?]|\b(?:but|whereas|and then|while)\b", after[:180], maxsplit=1, flags=re.I)[0]
    next_period = DURATION.search(tail)
    return ACTION.search(tail, 0, next_period.start() if next_period else len(tail))


def wrong_period(clause, section=""):
    """Check the asserted notice/payment window, not elapsed time or filing."""
    asserted = ASSERTION.search(clause)
    for match in DURATION.finditer(clause):
        before = clause[:match.start()]
        after = clause[match.end():]
        if re.search(r"(?:not|rather than|instead of)\s*$", before, re.I):
            continue
        # Presentation and filing have their own clocks. A nearby reference
        # to notice does not make those limits notice deadlines.
        if re.match(r"\s+(?:to|for)\s+(?:fil(?:e|ing)|present|lodge|bring)", after, re.I):
            continue
        if re.search(
            r"\b(?:was|were|had been) (?:sent|issued|posted|dispatched|paid) (?:in|within)\s*$",
            before, re.I,
        ):
            continue
        action = deadline_action(after)
        if OFFSET.match(after) and OTHER_ACTION.search(after, 0, action.start() if action else 160):
            continue
        if action:
            payment = action["verb"].lower().startswith(("pay", "make"))
        else:
            events = list(re.finditer(
                r"\b(?:pay(?:ment)?|notice|dispatch|send|issue|complaint|filing|filed?|"
                r"present(?:ed|ation)?|validity)\b", before, re.I,
            ))
            if events:
                event = events[-1][0].lower()
            elif asserted and re.fullmatch(r"138\s*\([bc]\)", section, re.I):
                event = "notice" if section.lower().endswith("(b)") else "payment"
            else:
                continue
            if event not in {"pay", "payment", "notice", "dispatch", "send", "issue"}:
                continue
            payment = event in {"pay", "payment"}
        expected = 15 if payment else 30
        raw = match["count"].lower()
        if raw.isdigit():
            count = int(raw)
        elif raw in {"a", "an"}:
            count = 1
        else:
            count = number(raw)
        if count is None:
            continue
        unit = match["unit"].lower().rstrip("s")
        if unit == "day" and count == expected:
            continue
        if not asserted:
            if not re.search(r"\bwithin\s*$", before, re.I):
                continue
            if unit not in {"day", "week"} or count * (7 if unit == "week" else 1) <= expected:
                continue
        return expected, match.span()
    return None


# Test the triggering event independently of the number. An account of
# elapsed time in the facts is different from a statement of a statutory rule.
START_EVENT = re.compile(
    r"\b(?:from|after|following|since|(?<=days )of|(?<=day )of|starts?\s+on|begins?\s+on)\s+(?:the\s+)?"
    r"(?P<event>(?:date\s+(?:of\s+|on\s+which\s+))?(?:the\s+)?"
    r"(?:(?:cheque|instrument)(?:['’]s)?\s+(?:date|issuance|issue|presentation|"
    r"(?:(?:was|is)\s+)?(?:issued|drawn|presented))"
    r"|(?:issue|issuance|drawing|presentation|presentment)\s+of\s+(?:the\s+)?(?:cheque|instrument)"
    r"|(?:dispatch|despatch|posting|mailing|issuance|issue)\s+of\s+(?:the\s+)?(?:demand\s+)?notice"
    r"|(?:demand\s+)?notice\s+(?:date|dispatch|posting|issuance|(?:was\s+)?(?:sent|posted|issued))"
    r"|(?:bank\s+)?(?:return\s+)?memo\s+date"
    r"|(?:bank\s+)?(?:return\s+)?memo(?=\s+(?:to|for)\b|[.,;]|$)"
    r"|(?:the\s+)?cheque))\b", re.I
)


def wrong_trigger(sentence, section):
    """Flag explicit incompatible starting events in a Section 138 deadline."""
    if not (ASSERTION.search(sentence) or re.search(
        r"\b(?:under|runs?|starts?|begins?|calculated|counted|reckoned|within)\b", sentence, re.I
    )):
        return None
    for trigger in START_EVENT.finditer(sentence):
        before = sentence[:trigger.start()]
        if re.search(r"\b(?:not|rather than|instead of)\s*$", before, re.I):
            continue
        if re.search(r"\b(?:was|were|had been)\s+(?:sent|paid|issued|posted|dispatched)\b", before, re.I):
            continue
        if re.fullmatch(r"(?:the\s+)?(?:cheque|(?:bank\s+)?(?:return\s+)?memo)", trigger["event"], re.I):
            continue
        # A sentence may contain both limbs. Use the nearest expressed
        # duration and its action, falling back to the cited subdivision.
        durations = DURATION.finditer(sentence, max(0, trigger.start()-115), trigger.end()+115)
        duration = min(durations, key=lambda d: abs(d.start()-trigger.start()), default=None)
        if duration is None:
            continue
        right = sentence[trigger.end():trigger.end()+65]
        left = sentence[max(0, duration.start()-90):duration.start()]
        action = ACTION.match(right) or deadline_action(sentence[duration.end():])
        if re.search(r"\b(?:filing|file|presentation|present|validity)\b", left, re.I) and not action:
            continue
        if action:
            payment = action["verb"].lower().startswith(("pay", "make"))
        elif re.search(r"\(\s*[bc]\s*\)", section, re.I):
            payment = bool(re.search(r"\(\s*c\s*\)", section, re.I))
        else:
            events = list(re.finditer(r"\b(?:pay|payment|notice|demand|dispatch)\b", left, re.I))
            if not events:
                continue
            payment = events[-1][0].lower() in {"pay", "payment"}
        return (15 if payment else 30), trigger.span("event")
    return None


def check_citations(report, sources):
    registry = {}
    for row in sources:
        sid = row["id"]
        if row.get("kind") == "statute" and sid.startswith("STAT-"):
            for num in MULTI.get(sid, re.findall(r"-S(\d+[A-Z]?)", sid)):
                registry[sid.split("-")[1], num] = row
    # A statute-only caption in the upstream complaint may repeat the formal
    # heading. Require a matching heading in this document for topic support.
    heading = re.search(
        r"^[ \t]*(?:criminal[ \t]+)?complaint[ \t]+under[ \t]+(?:section|sec\.?)s?[ \t]+"
        r"138[ \t]+(?:read with|r/w|and)[ \t]+(?:(?:section|sec\.?)[ \t]+)?142[ \t]+"
        r"(?:of[ \t]+)?(?:the[ \t]+)?(?:" + ACTS["NI"] + r")\b", report.text, re.M | re.I
    ) if report.doc_type == "sec138_complaint" else None
    for line in re.finditer(r"[^\n]+", report.prose):
        context = line[0]
        acts = list(ACT.finditer(context))
        covered = set()
        # Handle abbreviated forms such as "BNSS 483" and "138(999) NI Act".
        # Keep original bounds so the finding still identifies the exact draft text.
        explicit = list(SECTION.finditer(context))
        matches = list(explicit)
        for candidate in re.finditer(rf"(?<![\w./-])({NUM})(?![\w/(-]|\.(?=\w))", context):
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
            start = line.start() + min(
                match.start(), act.start() if act else match.start()
            )
            stop = line.start() + max(end, act.end() if act else end)
            for part in re.finditer(NUM, match[1]):
                num = re.match(r"\d+(?:-?[A-Za-z]{1,2})?", part[0])[0].upper().replace("-", "")
                # Keep an adjacent sentence on the same line from justifying a citation.
                left = max(
                    context.rfind(". ", 0, match.start()),
                    context.rfind(";", 0, match.start()),
                )
                clause = re.split(r"\.\s+|;", context[end:])[0]
                local = context[left + 1 : match.start()] + " " + clause
                code = act.lastgroup if act else inferred_act(report.doc_type, part[0], local)
                row = registry.get((code, num))
                rid = citation_rule(report, code, num, part[0], row)
                local = ACT.sub(" ", local)
                if (heading and code == "NI" and act and not context[:match.start()].strip()
                        and re.fullmatch(r"138\s+(?:r/w|read with)\s+(?:section\s+)?142", match[1], re.I)
                        and re.fullmatch(r"[ \t.,]*(?:1881)?[ \t.]*", context[act.end():])):
                    local = heading[0]
                status = classify(code, num, part[0], row, local)
                listing, contents_url = lookup(code, num)
                charge = CHARGES.get(re.sub(r"\s+", "", part[0])) if code == "BNS" else None
                schedule = {}
                if charge:
                    page, schedule_page, category, topic = charge
                    schedule = {
                        "bail_classification": category,
                        "schedule_url": f'{section_index()["BNSS"]["url"]}#page={schedule_page}',
                    }
                    contents_url = f'{section_index()["BNS"]["url"]}#page={page}'
                    boundary = end + len(clause.rstrip("."))
                    following_text = ""
                    if context[boundary:boundary+1] == ".":
                        # Preserve the paragraph boundary for other citations, but
                        # allow an allegation immediately after a line-ending charge.
                        pos = line.start() + boundary + 1
                        following_text = report.prose[pos:pos+500]
                        if re.match(r"^[ \t]*\n[ \t]*\n", following_text):
                            following_text = ""
                    if not row and charge_support(re.sub(r"\s+", "", part[0]), topic, local, following_text):
                        status = "matched"
                    elif not row:
                        status = "citation_review"
                if listing == "omitted_or_repealed":
                    status = listing
                period = None
                if (code, num) == ("NI", "138") and status in {
                    "matched",
                    "citation_review",
                }:
                    sentence = context[left + 1 : end + len(clause)]
                    period = wrong_period(sentence, part[0])
                    if period:
                        status = "incorrect_statutory_period"
                    else:
                        period = wrong_trigger(sentence, part[0])
                        if period:
                            status = "incorrect_statutory_trigger"
                    if period:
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
                        act_inferred=bool(code and not act),
                        **schedule,
                        act=code,
                        status=status,
                        source_id=row["id"] if row else None,
                        source_url=authority_url(row, num) or contents_url,
                        section_lookup=listing,
                        rubric_id=rid,
                        section_verified=bool((charge or (row and row["verification_status"] == "official_excerpt"))
                                              and listing == "listed"
                                              and status not in {"invalid_subsection", "citation_review"}),
                        verification=row["verification_status"] if row else ("schedule_and_text" if charge else None),
                        **report.span((start, stop)),
                    )
                )
                if status != "matched" and not period:
                    report.flag(
                        rid,
                        status,
                        (start, stop),
                        {
                            "omitted_or_repealed": f"The contents mark section {num} omitted or repealed. Check the applicable edition.",
                            "unlisted_section": (
                                f"Section {num} is listed in the official contents. Review the provision and its use."
                                if listing == "listed" else
                                f"Section {num} is outside the local index. Check the original Act and amendments."
                            ),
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
                        rubric_id=report.link("citation"),
                        source_url=section_index()[a.lastgroup]["url"],
                        section_verified=False,
                        **report.span(
                            (line.start() + a.start(), line.start() + a.end())
                        ),
                    )
                )
        for m in re.finditer(r"\b(?:[A-Z][\w-]+ ){1,6}Act(?:,\s*\d{4})?\b", context):
            if not any(a.start() < m.end() and a.end() > m.start() for a in acts):
                report.citations.append(dict(
                    act=m[0], section=None, status="unlisted_act",
                    rubric_id=report.link("citation"), source_url=None, section_verified=False,
                    **report.span((line.start() + m.start(), line.start() + m.end())),
                ))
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
