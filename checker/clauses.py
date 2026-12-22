"""Local assertions in the original draft. Keep character offsets intact."""

import re

# A full stop in a date, currency prefix or common abbreviation is not a stop.
BOUNDARY = re.compile(
    r"[;!?]|\n(?![ \t]*(?:to the |by (?:registered|speed)|on \d|within \d|was (?:not |never )?|has not |to pay |INR |₹|Rs\.))"
    r"|(?<!\bRs)(?<!\bMr)(?<!\bMs)(?<!\bNo)(?<!\bDr)(?<!\bMrs)"
    r"(?<!\bJan)(?<!\bFeb)(?<!\bMar)(?<!\bApr)(?<!\bJun)(?<!\bJul)"
    r"(?<!\bSept)(?<!\bAug)(?<!\bSep)(?<!\bOct)(?<!\bNov)(?<!\bDec)(?<!\b[A-Z])\.(?=\s|$)"
    r"|\b(?:but|however|whereas|although|yet the)\b", re.I
)
OBJECTION = re.compile(
    r"\b(?:accused|drawer|defendant|respondent|applicant)\b.{0,45}?"
    r"\b(?:contend|allege|claim|argue|object|assert|submit|state|plead|say|said)(?:s|d|ed|ted)?\b"
    r"|\b(?:denied|disputed|incorrect|untrue|false)\s+that\b", re.I
)


def clauses(text):
    start = 0
    for stop in BOUNDARY.finditer(text):
        if stop.start() > start:
            yield start, stop.start()
        start = stop.end()
    if start < len(text):
        yield start, len(text)


def context(prefix, suffix):
    """Return the part of a bounded window belonging to the current assertion."""
    start = 0
    for stop in BOUNDARY.finditer(prefix):
        start = stop.end()
    prefix = prefix[start:]
    end = BOUNDARY.search(suffix)
    return prefix, suffix[:end.start()] if end else suffix


NOTICE = r"(?:(?:written|legal|statutory|demand|payment)\s+){0,4}notice"
DISPATCH = r"(?:sent|issued|dispatched|despatched|mailed|posted|given|forwarded)"
ACTION = rf"(?:{DISPATCH}|send|issue|d[ei]spatch|post|give|serve|mail|forward)"
NEGATIVE = (
    r"(?:(?:(?:has|had|have|was|were|did|is|could|would)\s+)?(?:not|never)"
    r"|(?:has|had|have|was|were|did|is|could|would)n['’]t|fail(?:ed|s)?\s+to)"
    r"(?:\s+(?:yet|ever|been|actually|duly|even|personally|so far|in fact|at all)){0,4}"
)
ARTICLE = r"(?:(?:a|the|any|such|said|requisite|mandatory)\s+){0,3}"
DENIED_NOTICE = re.compile(
    rf"\b(?:no\s+{ARTICLE}{NOTICE}\s+(?:(?:was|has|had|been|ever|duly)\s+){{0,4}}"
    rf"(?:{ACTION}|exists|went out)"
    rf"|{NOTICE}\s+{NEGATIVE}\s+{ACTION}"
    rf"|{NEGATIVE}\s+{ACTION}\s+{ARTICLE}{NOTICE}"
    rf"|{DISPATCH}\s+no\s+{ARTICLE}{NOTICE}"
    rf"|(?:without|failure to)\s+(?:sending|issuing|serving|dispatching|{ACTION})\s+{ARTICLE}{NOTICE})\b", re.I
)
VENUE = r"(?:(?:territorial|local|pecuniary|subject.matter)\s+){0,2}jurisdiction"
COURT_LIMITS = r"(?:the )?(?:local|territorial) limits of this (?:hon[.'’]?ble )?court"
DENIED_JURISDICTION = re.compile(
    rf"\b(?:(?:has no|have no|lacks?|without|no|{NEGATIVE}\s+(?:have|exercise|possess)"
    rf"|cannot\s+(?:exercise|assume|claim))\s+{VENUE}"
    rf"|jurisdiction\s+(?:is |was |has |does )?(?:absent|missing|not (?:been )?"
    rf"(?:stated|pleaded|established|averred|lie|exist|vest|made out))"
    rf"|jurisdiction\s*:\s*(?:none|nil|not applicable)"
    rf"|(?P<exclusion>outside|beyond|not\s+(?:(?:fall|lie|situated|located)\s+)?(?:in|within))\s+"
    rf"(?:{COURT_LIMITS}|(?:(?:the|this|hon.?ble|court['’]s|limits of|local limits of)\s+){{0,5}}{VENUE}))\b", re.I
)
JURISDICTION = re.compile(
    rf"\b(?:jurisdiction|within {COURT_LIMITS})\b", re.I)
VENUE_LINK = re.compile(r"\b(?:branch|account|collection|presentation|cause of action)\b", re.I)


def attributed(text, start, position):
    return OBJECTION.search(text, max(start, position - 180), position)


def denials(text, pattern):
    for start, end in clauses(text):
        for match in pattern.finditer(text, start, end):
            if attributed(text, start, match.start()):
                continue
            if pattern is DENIED_JURISDICTION and match["exclusion"]:
                subject = text[max(start, match.start()-160):match.start()]
                if re.search(r"\b(?:not|never)\s+(?:situated |located )?$", subject, re.I):
                    continue
                # The address of a party alone does not establish the banking venue.
                if not VENUE_LINK.search(subject) or re.search(
                    r"\b(?:resides?|lives?|residing|resident|address)\b[^,]*$", subject, re.I
                ):
                    continue
                # A contrasting drawee location can coexist with a positive
                # assertion about collection through the payee's account.
                if re.search(r"\b(?:drawer|drawee)\b", subject, re.I) and re.search(
                    r"\b(?:payee|complainant)\b[^.;\n]{0,100}\b(?:within|inside)\b"
                    r"[^.;\n]{0,50}\bjurisdiction\b", text, re.I
                ):
                    continue
            yield match


NOTICE_WORD = re.compile(r"\b(?:notice|written\s+(?:(?:registered|statutory|payment)\s+)?demand(?!\s+notice))\b", re.I)
HAND_DELIVERY = re.compile(
    r"\b(?:by\s+hand|in\s+person|personally|hand[- ]deliver(?:ed|y)|handed\s+(?:over\s+)?to)\b", re.I
)
DELIVERED = re.compile(r"\b(?:hand[- ]delivered|handed|delivered|served)\b", re.I)
SENT = re.compile(rf"\b{DISPATCH}\b|\bd[ei]spatch\b(?=\s*[:\-])", re.I)
DEMAND = re.compile(r"\b(?:demand(?:ing)?|payment)\b", re.I)
OTHER_OBJECT = re.compile(r"\b(?:cheque|memo|reply|response|summons|invoice|letter|acknowledg\w*)\b", re.I)


def dispatch_pair(text, start, end):
    """Link sender action and object in either order, excluding unrelated objects."""
    # Ordinary postal receipt alone does not prove when notice was sent.
    # Personal delivery states both events if no separate dispatch is given.
    actions = SENT if SENT.search(text, start, end) else DELIVERED
    if actions is DELIVERED and not HAND_DELIVERY.search(text, start, end):
        return None
    for action in actions.finditer(text, start, end):
        if attributed(text, start, action.start()):
            continue
        for notice in NOTICE_WORD.finditer(text, max(start, action.start()-180),
                                           min(end, action.end()+180)):
            left, right = sorted((action, notice), key=lambda m: m.start())
            gap = text[left.end():right.start()]
            if OTHER_OBJECT.search(gap) or re.search(r"\b(?:and|before|after|until|without)\b", gap, re.I):
                continue
            if re.search(r"\b(?:must|shall|should|will|may|can|to)\s+(?:have\s+)?be(?:en)?\s*$",
                         text[max(start, action.start()-40):action.start()], re.I):
                continue
            if actions is DELIVERED and re.search(
                rf"\b{NEGATIVE}\s+(?:personally\s+)?$",
                text[max(start, action.start()-65):action.start()], re.I
            ):
                continue
            if DENIED_NOTICE.search(text, max(start, left.start()-80), right.end()):
                continue
            return notice, action
    return None


def notice_signals(text):
    for start, end in clauses(text):
        pair = dispatch_pair(text, start, end)
        if pair:
            notice, action = pair
            demand = DEMAND.search(text, start, end)
            if not demand and start and text[start-1] == "\n":
                # Some generators put the statutory demand heading on its own line.
                previous = text.rfind("\n", 0, start-1) + 1
                if NOTICE_WORD.search(text, previous, start):
                    demand = DEMAND.search(text, previous, start)
            if demand:
                return True, [notice, demand, action]
    return True, []


VENUE_HEADING = re.compile(
    r"\s*(?:paragraph\s+\d+\s*[.:\-–—]\s*)?(?:territorial\s+)?jurisdiction"
    r"(?:\s+(?:u/s|under section)\s*142\s*\(2\))?\s*:?\s*$", re.I
)


def jurisdiction_signals(text):
    for start, end in clauses(text):
        venue = JURISDICTION.search(text, start, end)
        link = VENUE_LINK.search(text, start, end)
        if not venue and link and start and text[start-1] == "\n":
            # Accept the immediate body of a labelled venue section.
            previous = text.rfind("\n", 0, start-1) + 1
            if VENUE_HEADING.fullmatch(text, previous, start-1):
                venue = JURISDICTION.search(text, previous, start)
        if venue and link and not attributed(text, start, max(link.start(), venue.start())):
            return True, [venue, link]
    return True, []


# A reference to an act can negate it. Inspect what the verb refers to before
# overriding a completeness match, particularly for "presented the complaint".
DENIED_PRESENTATION = re.compile(
    rf"\b(?:{NEGATIVE}\s+(?:present(?:ed)?|deposit(?:ed)?|submit(?:ted)?)"
    rf"|(?:without|failure to)\s+(?:present(?:ing)?|deposit(?:ing)?)"
    rf"|no\s+(?:such\s+)?cheque\s+(?:was\s+|has been\s+)?(?:ever\s+)?(?:presented|deposited)"
    rf"|no\s+present(?:ation|ment)\s+of\s+{ARTICLE}cheque"
    rf"|present(?:ation|ment)\s+of\s+{ARTICLE}cheque\s+{NEGATIVE}\s+(?:made|effected)"
    rf"|(?:remained|was|is)\s+unpresented)\b", re.I
)
INSTRUMENT = re.compile(r"\b(?:cheque|check|instrument)\b", re.I)
NONPAYMENT = re.compile(
    r"\b(?:fail(?:ed|ure)\s+to\s+(?:pay|make\s+payment)|non[ -]?payment|"
    r"(?:not|never)\s+(?:paid|pay|(?:made|make)\s+payment)|no\s+payment|remain(?:s|ed)?\s+unpaid)\b", re.I
)
CURE_PERIOD = re.compile(r"\b(?:15|fifteen)(?:\s*\((?:15|fifteen)\))?[ -]+(?:calendar\s+)?days?\b", re.I)
FULL_PAYMENT = re.compile(
    r"\b(?:"
    r"(?:paid|remitted|tendered|settled|repaid|discharged)\s+(?:the\s+)?"
    r"(?:(?:full|entire|whole)\s+(?:cheque\s+)?(?:amount|sum|value|dues|liability)"
    r"|(?:cheque\s+)(?:amount|sum|value)|in\s+full)"
    r"|(?:the\s+)?(?:(?:full|entire|whole)\s+)?(?:cheque\s+)?(?:amount|sum|dues|payment)"
    r"\s+(?:was|were|has been|had been)\s+(?:fully\s+)?(?:paid|settled|remitted|received)(?:\s+in\s+full)?"
    r"|(?:made|received)\s+(?:the\s+)?(?:full|entire)\s+payment"
    r"|(?:paid|settled|discharged)\s+(?:the\s+)?(?:amount|dues|debt|balance)\s+in\s+full"
    r")\b", re.I
)
IN_TIME = re.compile(
    rf"\b(?:within|before\s+(?:the\s+)?(?:expiry|end)\s+of|during)\s+"
    rf"(?:the\s+)?(?:statutory\s+)?{CURE_PERIOD.pattern}", re.I
)


def nonpayment_signals(text):
    """Do not borrow a day count from an unrelated notice or filing sentence."""
    for start, end in clauses(text):
        failure = NONPAYMENT.search(text, start, end)
        period = CURE_PERIOD.search(text, start, end)
        if failure and period and not attributed(text, start, failure.start()):
            return True, [failure, period]
    return True, []


def contradictions(text):
    """Return the rule, original span and explanation for contrary assertions."""
    for start, end in clauses(text):
        for denied in DENIED_PRESENTATION.finditer(text, start, end):
            if attributed(text, start, denied.start()):
                continue
            subject = text[max(start, denied.start()-130):denied.start()]
            obj = text[denied.end():min(end, denied.end()+75)]
            if re.match(r"\s+(?:the\s+|a\s+)?(?:complaint|petition|notice|application|memo|cash)\b", obj, re.I):
                continue
            if not (INSTRUMENT.search(subject) or INSTRUMENT.search(denied[0])
                    or re.match(rf"\s+{ARTICLE}(?:cheque|instrument)\b", obj, re.I)):
                continue
            if re.match(r"\s+(?:again|a second time|for re-presentation)\b", obj, re.I):
                continue
            # A correction of the actor or route does not negate the event.
            continuation = text[end:end+100]
            if re.match(r"(?:but|however|whereas)\b", continuation, re.I):
                if re.search(r"[, ]\s*by\s+[^.;\n]+$", obj, re.I) and re.match(
                    r"but\s+by\b", continuation, re.I
                ):
                    continue
                if re.search(r"\bdeposited\b", denied[0], re.I) and re.match(
                    r"(?:but|however|whereas)[, ]+(?:(?:it|was|the|cheque|instead)\s+){0,5}"
                    r"presented\b", continuation, re.I
                ):
                    continue
            for rid in ("S138-004", "S138-012"):
                yield rid, denied.span(), "The draft denies presentation of the cheque."
        for payment in FULL_PAYMENT.finditer(text, start, end):
            before = text[max(start, payment.start()-90):payment.start()]
            if attributed(text, start, payment.start()) or re.search(
                r"\b(?:not|never|no|partial|part|if|unless|must be|should be|could be|to be|"
                r"shall be|will be|would be|may be|denies having)\s+(?:been\s+)?$", before, re.I
            ):
                continue
            window = IN_TIME.search(text, payment.end(), min(end, payment.end()+100))
            if not window:
                window = IN_TIME.search(text, max(start, payment.start()-120), payment.start())
            if not window:
                continue
            left, right = sorted((window, payment), key=lambda m: m.start())
            if re.search(r"\b(?:not|never|partial|fees?|costs?|interest|instal+ment|"
                         r"after|failed|unpaid|reply|filing|instead)\b",
                         text[left.end():right.start()], re.I):
                continue
            yield "S138-006", (left.start(), right.end()), "The draft states payment within the cure period."
