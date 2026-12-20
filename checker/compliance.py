"""Distinguish stating a deadline from giving a basis for that deadline."""
import re

from .clauses import clauses
from .evidence import DATE, parse_date
from .numbers import UNITS, TENS, number

ACTION = re.compile(r"\b(?:demand(?:s|ed|ing)?|call(?:ed)? upon|require(?:d)?|please|must|"
                    r"you (?:shall|are to)|pay|remit|comply|vacate|respond|cease|compliance period)\b", re.I)
COUNT = r"(?:\d{1,5}|" + "|".join([*UNITS, *TENS]) + r")(?:[ -](?:" + "|".join(UNITS) + r"))?"
PERIOD = re.compile(
    rf"\bwithin\s+(?P<count>{COUNT})(?:\s*\((?:{COUNT})\))?[ -]+"
    rf"(?P<unit>(?:(?:business|calendar|working)\s+)?(?:days?|weeks?|months?|hours?))\b"
    rf"|\b(?:no later than|on or before|by)\s+(?P<date>{DATE})", re.I)
BASIS = re.compile(
    r"\b(?:under|as (?:per|required by|provided (?:in|by))|in accordance with|pursuant to|"
    r"in terms of|as (?:agreed|stipulated) (?:in|under))\s+(?:the )?"
    r"(?:(?:clause|article|term)\s+\d+(?:\.\d+)*|(?:written |signed )?(?:contract|agreement|lease))\b"
    r"|\b(?:clause\s+\d+(?:\.\d+)*|(?:the )?(?:agreement|contract|lease))\s+"
    r"(?:requires?|provides?|stipulates?|allows?|prescribes?)\b", re.I)


def key(period):
    if period["date"]:
        return parse_date(period["date"])
    raw = period["count"].lower()
    count = int(raw) if raw.isdigit() else number(raw)
    return (count, period["unit"].lower().rstrip("s")) if count else None


OBLIGATION = re.compile(
    r"\b(?:(?P<payment>pay|payment|repay|repayment|remit|remittance|refund)|"
    r"(?P<possession>vacate|vacating|possession)|(?P<response>respond|response|reply)|"
    r"(?P<cessation>cease|cessation|stop))\b", re.I)


def requests(text):
    for start, end in clauses(text):
        action = OBLIGATION.search(text, start, end)
        basis = BASIS.search(text, start, end)
        if not (basis and action) and not ACTION.search(text, start, end):
            continue
        for period in PERIOD.finditer(text, start, end):
            if key(period):
                yield period, basis, action.lastgroup if action else None


def deadline(text):
    periods = list(requests(text))
    active = bool(periods) or re.search(r"\b(?:demand|called upon|require you|compliance period)\b", text, re.I)
    return active, [p for p, _, _ in periods]


def check_basis(report, facts):
    row = report.results["LN-GEN-006"]
    if row["status"] != "present":
        return
    text = report.text
    statutory = report.results["LN-NI-001"]
    # Never borrow a time period from a different obligation in the facts.
    sourced = {(key(p), action): p for p, basis, action in requests(facts or "") if basis and action}
    for period, basis, action in requests(text):
        if report.statutory_demand:
            # Use only the same receipt-linked demand assessed for LN-NI-001.
            if (statutory["status"] == "present" and key(period) == (15, "day")
                    and any(period.start() <= e["start"] < period.end() for e in statutory["evidence"])):
                continue
        elif basis:
            row["evidence"].append(report.span(basis.span()))
            continue
        elif (key(period), action) in sourced:
            source = sourced[key(period), action]
            row.setdefault("source_evidence", []).append({
                "start": source.start(), "end": source.end(), "text": source[0]})
            continue
        report.flag("LN-GEN-006", "compliance_basis_review", period.span(),
                    "A deadline is stated. Confirm the applicable provision, contract term or other basis.",
                    category="completeness", review=True)
