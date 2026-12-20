"""Evidence for the complaint caption, party details and demand in the notice."""
import re
from collections import Counter

from .clauses import clauses, attributed
from .evidence import amounts
from .particulars import NAME, BLANK, CONTACT

COURT = re.compile(r"^[ \t]*(?:(?:in|before) the (?:hon['’]?ble )?court\b|"
                   r"(?:court of|(?:chief )?(?:judicial|metropolitan) magistrate)\b)[^\n]*", re.I | re.M)
HEADING = re.compile(
    r"^[ \t]*(?:(?:criminal|private|cheque dishonou?r|section 138)\s+)?complaint\b"
    r"(?=[ \t]*(?:under|u/s|for|in respect of|pursuant to|[–—:-]|$))[^\n]*", re.I | re.M)
ROLE = re.compile(
    r"^[ \t]*(?:\d+[.)][ \t]*)?(?P<role>complainant|accused)"
    r"(?:[ \t]+(?:no\.?[ \t]*)?\d+)?(?:[ \t]+name)?[ \t]*(?:[:–—-][ \t]*|$)"
    r"|[ \t]*(?:\.{2,}|[–—-])[ \t]*(?P<suffix>complainant|accused)[ \t]*$", re.I | re.M)
STOP = re.compile(r"^[ \t]*(?:versus|vs\.?|paragraph|prayer|verification|signature|place|"
                  r"the (?:complainant|accused)|cheque|facts|respectfully|memo of parties|u/s|between|and|complaint case)\b", re.I | re.M)
STANDING = re.compile(
    r"\b(?:complainant\b[^.;\n]{0,80}?\b(?:payee|holder in due course)|"
    r"(?:payee|holder in due course)\b[^.;\n]{0,65}?\bcomplainant)\b", re.I)
INVALID = re.compile(r"\b(?:unknown|nil|none|n/a|unspecified|not (?:given|provided|known|available))\b", re.I)


def _parties(text):
    # A postal address belongs only to the party in this block. Never use an
    # email, the next party's address, a bank branch or the place of signing.
    labels = list(ROLE.finditer(text))
    for i, label in enumerate(labels):
        role = (label["role"] or label["suffix"]).lower()
        start = label.end()
        end = labels[i+1].start() if i+1 < len(labels) else len(text)
        if label["suffix"]:
            # A postfixed role closes a party block. Walk back through its
            # address lines, stopping at the separator, the court or the prior role.
            end = label.start()
            lower = max(0, end - 500, labels[i-1].end() if i else 0)
            start = end
            while start > lower:
                line = text.rfind("\n", lower, start - 1) + 1
                line = max(lower, line)
                if (STOP.match(text, line, start) or COURT.match(text, line, start)
                        or HEADING.match(text, line, start) or ROLE.match(text, line, start)):
                    break
                start = line
        end = min(end, start + 500)
        for boundary in (STOP, HEADING, COURT):
            stop = boundary.search(text, start, end)
            if stop:
                end = stop.start()
        while start < end and text[start].isspace():
            start += 1
        name = NAME.match(text, start, end)
        if name and (BLANK.match(name[0]) or INVALID.search(name[0])):
            name = None
        address = None
        if name:
            # Inline care-of and residence phrases can begin inside NAME.
            for hit in CONTACT.finditer(text, start, end):
                if (hit.start() > start and "@" not in hit[0] and not INVALID.search(hit[0])
                        and not re.fullmatch(r"[+\d -]+", hit[0])):
                    address = hit
                    break
        yield role, label, name, address


def parties(text):
    fields = {}
    counts = Counter()
    for role, _, name, address in _parties(text):
        counts[role] += 1
        prefix = role if counts[role] == 1 else f"{role} {counts[role]}"
        fields[prefix + " name"] = name
        fields[prefix + " address"] = address
    for role in ("complainant", "accused"):
        fields.setdefault(role + " name", None)
        fields.setdefault(role + " address", None)
    fields["payee or holder standing"] = next(
        (m for m in STANDING.finditer(text) if not re.search(r"\b(?:not|never|denies)\b", m[0], re.I)), None)
    return True, fields


def caption(text):
    fields = {"court": COURT.search(text), "complainant": None, "accused": None}
    for i, label in enumerate(ROLE.finditer(text)):
        role = (label["role"] or label["suffix"]).lower()
        key = role if fields[role] is None else f"{role} at position {i+1}"
        fields[key] = label
    fields["complaint heading"] = HEADING.search(text)
    return True, fields


def check_order(report):
    row = report.results["S138-019"]
    if row["status"] != "present":
        return
    court, *parties, title = row["evidence"]
    # Either party may lead the memo. Both must follow the court and precede the heading.
    for party in parties:
        if party["start"] < court["start"]:
            early, late = party, court
        elif title["start"] < party["start"]:
            early, late = title, party
        else:
            continue
        report.flag("S138-019", "section_order", (early["start"], early["end"]),
                    "Check the caption order. Place the court first, then both parties, then the complaint heading.",
                    category="completeness", review=True, related=(late["start"], late["end"]))
        break


REQUEST = re.compile(
    r"\b(?:demand(?:s|ed|ing)?(?!\s+notice)|(?:call(?:ed|ing)? upon|requir(?:ed|ing|es)|"
    r"direct(?:ed|ing|s)|ask(?:ed|ing|s))\b.{0,70}?\b(?:pay|remit|make payment)|"
    r"to (?:pay|remit)|payment (?:of|for)|pay(?:ment)? requested|amount demanded)\b", re.I)
CHEQUE_SUM = re.compile(r"\b(?:face value of (?:the )?cheque|(?:cheque|instrument)[ -](?:amount|sum|value)"
                        r"|amount (?:of|covered by|due under) (?:the |said )*cheque)\b", re.I)
FOLLOW = re.compile(r"\s*(?:(?:the |this |said |that )*notice\b|it (?:demanded|required|called)|"
                    r"demanding|calling upon|amount demanded|demand for|requiring)", re.I)


def check_notice_amount(report):
    row = report.results["S138-005"]
    if row["status"] != "present":
        return
    text = report.text
    notice = row["evidence"][0]
    spans = iter(clauses(text))
    start, end = next((a, b) for a, b in spans if a <= notice["start"] < b)
    # Do not use the original cheque recital as evidence of what the notice demanded.
    instrument = report.results["S138-002"]["evidence"]
    values = [(value, span) for _, value, span in amounts(text[:start])
              if any(e["start"] <= span[0] < e["end"] for e in instrument)]
    candidates = [(start, end)]
    following = next(spans, None)
    if following and FOLLOW.match(text, *following):
        candidates.append(following)
    for a, b in candidates:
        request = REQUEST.search(text, a, b)
        if not request or attributed(text, a, request.start()) or re.search(
                r"\b(?:not|never|no|without|failed to)\b", text[a:request.end()], re.I):
            continue
        target = CHEQUE_SUM.search(text, request.start(), b)
        sums = [(value, (a+i, a+j)) for _, value, (i, j) in amounts(text[a:b])
                if a+i >= request.end() and not re.search(
                    r"\b(?:interest|costs|charges|fees)\b.{0,25}$", text[request.end():a+i], re.I)]
        if len({v for v, _ in sums}) > 1:
            # Multiple line items may include fees. Do not equate the first one with principal.
            continue
        if sums and len(values) == 1 and sums[0][0] != values[0][0]:
            report.flag("S138-005", "demand_amount_conflict", sums[0][1],
                        "The amount demanded differs from the identified cheque amount.",
                        related=values[0][1])
            return
        if target or (sums and len(values) == 1):
            if target:
                row["evidence"].append(report.span(target.span()))
            if sums and len(values) == 1:
                row["evidence"].extend(report.span(span) for span in (values[0][1], sums[0][1]))
            return
    row.setdefault("missing_fields", []).append("demand for the cheque amount")
    report.flag("S138-005", "demand_amount_review", (start, end),
                "Confirm that the notice demanded payment of the dishonoured cheque amount.",
                category="completeness", review=True)
