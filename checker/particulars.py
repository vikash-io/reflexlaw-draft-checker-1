"""Compound requirements. Match the evidence inside its own party or instrument."""
import re

from .evidence import DATE, MONEY, parse_date

PARTY = re.compile(
    r"^[ \t]*(?P<role>from|sender|client|my client|our client|to|recipient|addressee)(?: name)?"
    r"(?:[ \t]*[:,–—-][ \t]*|[ \t]+(?=(?-i:[A-Z]))|[ \t]*$)", re.I | re.M
)
BLOCK_END = re.compile(
    r"^[ \t]*(?:subject|sub|re|ref|dear|sir|madam|date|place|signature|facts|"
    r"notice|legal basis|demand|under instructions|on behalf|paragraph)\b", re.M | re.I
)
CONTACT = re.compile(
    r"\b[\w.+-]+@[\w.-]+\.\w{2,}\b|(?<!\d)(?:\+?91[ -]?)?[6-9](?:[ -]?\d){9}(?!\d)"
    r"|(?:\bpin(?:[ -]?code)?[ :–-]*|[A-Za-z][ ,–-]+)[1-9]\d{2}[ ]?\d{3}\b"
    r"|\b(?:address|residing at|office at|resident of|r/o)\s*[:,-]?\s*(?=\w)[^\n;]{5,90}"
    r"|\b(?:\d+[\w/-]*,?[ \t]+)?[\w.-]+(?:[ \t]+[\w.-]+){0,4}[ \t]+"
    r"(?:road|street|avenue|lane|nagar|marg|layout|colony|boulevard|cross|sector)\b", re.I
)
NAME = re.compile(r"[^\W\d_][\w.'’& -]{1,85}", re.UNICODE)
BLANK = re.compile(r"^(?:e-?mail|phone|mobile|name|sender|recipient|client|address|unknown|none|nil|n/?a|tbd|xxx+)\b", re.I)


def notice_parties(text):
    labels = list(PARTY.finditer(text))
    parties = {"sender": (None, None), "recipient": (None, None)}
    for i, label in enumerate(labels):
        role = "recipient" if label["role"].lower() in {"to", "recipient", "addressee"} else "sender"
        start = label.end()
        end = min(len(text), start + 420, labels[i+1].start() if i+1 < len(labels) else len(text))
        boundary = BLOCK_END.search(text, start, end)
        if boundary:
            end = boundary.start()
        while start < end and text[start].isspace():
            start += 1
        name = NAME.match(text, start, end)
        if not name or BLANK.match(name[0]) or "@" in text[name.end():name.end()+1]:
            continue
        contact = CONTACT.search(text, name.end(), end)
        if contact and re.search(r"(?:not (?:provided|known|available)|unknown|n/a|withheld)\b",
                                 contact[0], re.I):
            contact = None
        if contact or not parties[role][0]:
            parties[role] = name, contact
    return True, {f"{role} {key}": match for role, pair in parties.items()
                  for key, match in zip(("name", "address or contact"), pair)}


CHEQUE = re.compile(
    r"\bcheque[ \t]*(?:bearing[ \t]+)?(?:(?:no\.?|number|#)[ \t:=-]*\d+|[ :–-]*\d{5,})\b", re.I
)
DRAWER = re.compile(
    r"\b(?:drawer(?:'s)?(?: name)?|drawn by|cheque[^;\n]{0,90}?\bissued by)[ \t]*(?:[:–—-]|is\b)?[ \t]*"
    r"(?!(?:unknown|nil|unspecified|not|name|details|bank|number|no\.|information|N/A|TBD)\b)"
    r"(?:the[ \t]+)?(?:accused\b|(?-i:[A-Z])[\w.'-]+(?:[ \t]+(?-i:[A-Z])[\w.'-]+){0,5})"
    r"|\b(?:accused|drawer|defendant)\b[^.;\n]{0,55}\b(?:issued|drew|drawn)\b[^.;\n]{0,45}\bcheque\b", re.I
)
BANK = re.compile(
    r"\b(?:drawn on|drawee bank|bank name|bank[ \t]*:)[ \t]*[:–—-]?[ \t]*(?:the[ \t]+)?"
    r"(?!(?:bank|branch|the|unknown|not|nil|n/a|name|returned|memo|details|TBD|place)\b)"
    r"(?-i:[A-Z])[\w&.-]+(?:[ \t]+(?:of|and|(?-i:[A-Z])[\w&.-]+)){0,6}"
    r"|\b(?:drawn on|drawee bank)[ \t]*[:–—-]?[ \t]*bank of [a-z][\w.-]*", re.I
)
DATE_FIELD = re.compile(
    r"\b(?:cheque(?:\s+(?:bearing\s+)?(?:no\.?|number|#)?\s*\d+)?(?:\s+date[d]?)?"
    r"|date of (?:the )?cheque|drawn on|dated)[ \t:,-]*(" + DATE + ")", re.I
)
AMOUNT = re.compile(r"(?:\bcheque (?:amount|value)\s*[:=-]?\s*\d[\d,]*|" + MONEY + r")", re.I)
END = re.compile(r"^[ \t]*(?:prayer|jurisdiction|verification|signature|relief sought)\b", re.M | re.I)


def cheque_particulars(text):
    number = CHEQUE.search(text)
    stop = END.search(text, number.end() if number else 0)
    limit = stop.start() if stop else len(text)
    numbers = list(CHEQUE.finditer(text, 0, limit))
    # Keep repeated references to the same number together. Never borrow
    # the next instrument's bank, value or date to complete this one.
    units = {}
    for m in numbers:
        units.setdefault(re.search(r"\d+$", m[0])[0], m)
    entries = list(units.values())
    result = {}
    starts = [0]
    for previous, current in zip(entries, entries[1:]):
        between = text[previous.end():current.start()]
        boundary = max(between.rfind("\n"), between.rfind(";"), between.rfind(". "))
        starts.append(previous.end() + boundary + 1 if boundary >= 0 else current.start())
    starts.append(limit)
    for i, item in enumerate(entries or [None]):
        first, end = starts[i:i+2]
        begin = item.start() if item else first
        # An issue date or amount must concern a cheque, not an earlier loan.
        start = max(first, begin - 200)
        cutoff = re.compile(
            r"\b(?:presented|deposited|returned unpaid|return memo|dishonou?red|demand notice|"
            r"notice sent|filing date|statutory demand)\b", re.I
        ).search(text, begin, end)
        if cutoff:
            end = cutoff.start()
        dated = next((m for m in DATE_FIELD.finditer(text, start, end) if parse_date(m[1])
                      and ("cheque" in m[0].lower() or m.start() >= begin)), None)
        amount = next((m for m in AMOUNT.finditer(text, start, end)
                       if (m.start() >= begin or "cheque" in m[0].lower())
                       and not re.search(r"\b(?:interest|charges|costs|fee|compensation)\b",
                                         text[max(first,m.start()-28):m.start()], re.I)), None)
        details = {"number": item, "date": dated, "amount": amount,
                   "drawer": DRAWER.search(text, first, end),
                   "drawee bank": BANK.search(text, first, end)}
        prefix = f"cheque {i+1} " if len(entries) > 1 else ""
        result.update({prefix+k: v for k,v in details.items()})
    return True, result


FIR = re.compile(r"\bF\.?I\.?R\.?(?:\s+(?:no\.?|number))?[ \t:#-]*[A-Z/-]*\d[\w/-]*", re.I)
STATION = re.compile(r"\b(?:police station|P\.?S\.?\b)", re.I)
OFFENCE = re.compile(
    r"(?<![\w/-])(?:(?:sections?|sec\.?|u/s|s\.)[ \t]*)?\d{1,3}[a-z]?(?:[ \t]*\(\w+\))*[ \t]+"
    r"(?:(?:of )?(?:the )?)?(?:B\.?N\.?S\.?(?!\w)|IPC\b|Bharatiya Nyaya Sanhita|Indian Penal Code|"
    r"POCSO(?: Act)?|NDPS(?: Act)?|IT Act|Arms Act|SC/ST Act|Prevention of Corruption Act)"
    r"|\b(?:BNS|IPC|Bharatiya Nyaya Sanhita|Indian Penal Code|POCSO Act|NDPS Act|Arms Act)"
    r"[, :–-]*(?:\d{4}[ ,]*)?(?:(?:sections?|sec\.?|u/s)[ \t]*)?\d{1,3}[A-Z]?\b(?:[ \t]*\(\w+\))*", re.I
)


def fir_details(text):
    # A penal section in a discussion of precedent or bail conditions cannot
    # by itself establish what the FIR charges the applicant with.
    offence = None
    for match in OFFENCE.finditer(text):
        left = text.rfind("\n", 0, match.start()) + 1
        right = text.find("\n", match.end())
        context = text[left:right if right >= 0 else len(text)]
        if re.search(r"\b(?:judgment|precedent|distinguish\w*|case law|no charge|not charged|"
                     r"undertaking|not accused)\b", context, re.I):
            continue
        if (re.search(r"\b(?:F\.?I\.?R|offen[cs]es?|charg\w*|accused|booked|registered|"
                      r"alleg\w*|prosecution|penal|robbery|theft|cheating|hurt)\b", context, re.I)
                or context.strip().rstrip(".") == match[0]):
            offence = match
            break
    return True, {
        "court": re.search(r"\bcourt\b|magistrate|sessions judge", text, re.I),
        "FIR number": FIR.search(text),
        "police station": STATION.search(text),
        "offence provision": offence,
    }


CLASSIFICATION = re.compile(r"\b(?:non[ \-‑–]?bailable|bailable)\b", re.I)
HIGH = re.compile(r"\b(?:high court|courts? of sessions?|sessions? (?:court|judge))\b", re.I)
LOW = re.compile(r"\b(?:magistrate|JMFC|CJM|ACJM)\b", re.I)
APPLICATION = re.compile(
    r"\b(?:application|petition|motion|seeks?|prays?|grant|release|regular bail|bail under|bail u/s)\b", re.I
)
ROUTES = {
    ("BNSS", "478"): "bailable", ("BNSS", "480"): "lower", ("BNSS", "483"): "higher",
    ("CRPC", "436"): "bailable", ("CRPC", "437"): "lower", ("CRPC", "439"): "higher",
}


def bail_route(report):
    """Check the application provision separately from charges and bond conditions."""
    if report.doc_type != "regular_bail":
        return
    row = report.results["BAIL-014"]
    if row["status"] != "present":
        return
    text = report.text
    classes = list(CLASSIFICATION.finditer(text))
    stated = {"non-bailable" if m[0].lower().startswith("non") else "bailable" for m in classes}
    court = next((m for m in re.finditer(r"(?im)^[ \t]*(?:in the |before |court of |hon.ble |"
                                         r"high court|sessions? (?:judge|court)|judicial magistrate|"
                                         r"metropolitan magistrate|JMFC|CJM|ACJM).+", text)
                  if HIGH.search(m[0]) or LOW.search(m[0])), None)
    forum = ("higher" if HIGH.search(court[0]) else "lower") if court else None
    candidates = []
    charges = []
    for c in report.citations:
        if not c["section"]:
            continue
        section = re.sub(r"\s+", "", c["section"])
        if c["act"] == "BNS":
            charges.append(c)
        route = ROUTES.get((c["act"], section.split("(")[0]))
        if not route or c["status"] in {"invalid_subsection", "citation_mismatch"}:
            continue
        # Conditions, prior orders and cancellation powers are not a request for release.
        if "(" in section and section not in {"478(1)", "480(1)", "483(1)", "483(1)(a)",
                                               "436(1)", "437(1)", "439(1)", "439(1)(a)"}:
            continue
        left = text.rfind("\n", 0, c["start"]) + 1
        right = text.find("\n", c["end"])
        line = text[left:right if right >= 0 else len(text)]
        if re.search(r"\b(?:rejected|dismissed|previous|earlier|cancellation|undertakings?)\b", line, re.I):
            continue
        if APPLICATION.search(line) or re.match(r"(?i)^\s*(?:provision|bail section|under|u/s)\b", line):
            candidates.append((route, c))
    if not candidates:
        row["status"] = "missing"
        row["missing_fields"] = ["applicable bail provision"]
        report.flag("BAIL-014", "bail_provision_missing", classes[0].span(),
                    "Identify the bail provision used to seek release for the stated offence and court.",
                    category="completeness")
        return
    route, citation = candidates[0]
    span = citation["start"], citation["end"]
    row["evidence"].append(report.span(span))
    if court:
        row["evidence"].append(report.span(court.span()))
    for charge in charges:
        proof = report.span((charge["start"], charge["end"]))
        if charge.get("schedule_url"):
            proof["schedule_url"] = charge["schedule_url"]
        row["evidence"].append(proof)
    known = {c["bail_classification"] for c in charges if c.get("bail_classification")}
    conflict = None
    related = classes[0].span()
    if len(stated) == 1 and len(known) == 1 and known != stated and all(c.get("schedule_url") for c in charges):
        conflict = "The stated classification differs from the indexed BNSS First Schedule entry."
        related = charges[0]["start"], charges[0]["end"]
    elif len(stated) == 1 and route == "bailable" and "non-bailable" in stated:
        conflict = "The application invokes a bailable-offence provision for a non-bailable offence."
    elif route in {"lower", "higher"} and forum and forum != route and len(candidates) == 1:
        conflict = "The cited bail provision and the court in the cause title appear inconsistent."
        related = court.span()
    elif route == "lower" and stated == {"bailable"}:
        conflict = "The draft invokes a non-bailable-offence provision for a bailable offence."
    if conflict:
        report.flag("BAIL-014", "bail_provision_conflict", span, conflict, related=related)
    elif (not forum or len(stated) != 1 or len(known) != 1 or not charges
          or "offence provision" in report.results["BAIL-001"].get("missing_fields", [])
          or any(c["status"] != "matched" for c in charges)
          or any(c["status"] == "citation_mismatch" for c in report.citations)
          or re.search(r"\b(?:IPC|POCSO|NDPS|UAPA|PMLA|SC/ST Act|Arms Act)\b", text, re.I)
          or not all(c.get("schedule_url") for c in charges)
          or len({(c["act"], r) for r, c in candidates}) > 1
          or citation["act"] == "CRPC" or citation["status"] != "matched"
          or (route == "higher" and stated == {"bailable"})):
        report.flag("BAIL-014", "bail_provision_review", span,
                    "Confirm the forum, governing code and classification of each charged offence.",
                    related=related, review=True)
