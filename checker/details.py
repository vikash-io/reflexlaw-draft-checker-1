"""Local supporting facts for venue, confinement and a demand for payment."""
import re

from .clauses import JURISDICTION, VENUE_HEADING, attributed, clauses
from .evidence import MONEY

# Capitalised names are conservative evidence, not a directory of real facilities.
NAME = r"(?-i:[A-Z][\w'’-]*)"
FACILITY = r"(?:prison|jail|gaol|detention cent(?:re|er)|police station|lock[ -]?up)"
SITE = re.compile(
    rf"\b(?!(?:in|to|at|the|a|this|central|district|sub|local|judicial|police|"
    rf"custody|current|place|remand|prison|jail|detention)\b){NAME}(?:[ \t]+{NAME}){{0,4}}[ \t]+{FACILITY}\b"
    rf"|\b{FACILITY}(?:[ \t]*[:,–-][ \t]*|[ \t]+(?:at|in)[ \t]+|[ \t]+)"
    rf"(?!(?:since|from|on|for|in|at|and|pending|during|under|until|where|the|with|after)\b){NAME}\b", re.I)
CONFINEMENT = re.compile(
    r"\b(?:custody|detained|confined|lodged|remanded|incarcerated|held|"
    r"place of detention|prison name|jail name|currently in|presently in|inmate of)\b", re.I)


def detention_site(text):
    for start, end in clauses(text):
        cue = CONFINEMENT.search(text, start, end)
        if cue and not re.search(r"\b(?:no longer|not|never|released|formerly)\b", text[start:end], re.I):
            site = SITE.search(text, cue.end(), end)
            if site:
                return site


BRANCH = re.compile(
    rf"\b(?!(?:the|a|this|its|said|bank|account|payee|drawer|drawee|local|"
    rf"collection|collecting|presenting|concerned|home|service|branch)\b){NAME}[ \t]+branch\b"
    rf"|\bbranch(?:[ \t]+(?:is |situated |located )*(?:at|in|of)|[ \t]*[:,–-])"
    rf"[ \t]*(?!(?:the|this|its|our|here|payee|drawee|bank|which|within|where|local)\b){NAME}\b", re.I)
ACCOUNT = re.compile(
    r"\b(?:payee|holder(?: in due course)?|complainant)\b.{0,85}?\baccount\b"
    r"|\baccount\b.{0,65}?\b(?:payee|holder|complainant)\b", re.I)
DIRECT = re.compile(
    r"\b(?:direct(?:ly)?|over the counter|otherwise than through an account|without (?:using )?an account)\b", re.I)
DRAWER = re.compile(r"\b(?:drawee|drawer|drawn on)\b", re.I)
LOCAL = re.compile(r"\b(?:within (?:the )?(?:local|territorial) limits of this (?:hon.?ble )?court|"
                   r"within|this court|this hon.?ble court|lies here|local limits|herein)\b", re.I)


def check_venue(report):
    """Preserve an affirmative allegation, but reserve full credit for its basis."""
    row = report.results.get("S138-008")
    if not row or row["status"] != "present":
        return
    text = report.text
    best = None
    previous = None
    for start, end in clauses(text):
        prior = previous
        previous = (start, end)
        if not JURISDICTION.search(text, start, end) and not (
                prior and VENUE_HEADING.fullmatch(text, *prior)):
            continue
        if attributed(text, start, end):
            continue
        # Keep the named account branch attached to a local-court statement.
        # Across a line break, require an explicit reference back to that branch.
        if (prior and BRANCH.search(text, *prior) and not BRANCH.search(text, start, end)
                and not JURISDICTION.search(text, *prior) and not attributed(text, *prior)):
            gap = text[prior[1]:start]
            refers_back = re.match(
                r"\s*(?:(?:the |said |this |above |aforesaid ){0,3}(?:bank )?branch|it)\b",
                text[start:end], re.I)
            if not gap.strip(" .\t") or (refers_back and re.fullmatch(r"[. \t]*\n[ \t]*", gap)):
                start = prior[0]
        direct = DIRECT.search(text, start, end)
        route = ACCOUNT.search(text, start, end)
        if direct:
            route = (re.compile(r"\b(?:present\w*|deliver\w*|encash\w*)\b", re.I).search(text, start, end)
                     and DRAWER.search(text, start, end))
        facts = {"branch location": BRANCH.search(text, start, end),
                 "account or direct presentation route": route,
                 "local court connection": LOCAL.search(text, start, end)}
        missing = [key for key, hit in facts.items() if not hit]
        if not missing:
            for hit in [*facts.values(), direct]:
                if hit:
                    row["evidence"].append(report.span(hit.span()))
            return
        if best is None or len(missing) < len(best[0]):
            best = missing, (start, end)
    if best is None:
        evidence = row["evidence"][0]
        best = ["territorial basis"], (evidence["start"], evidence["end"])
    missing, bounds = best
    row["missing_fields"] = missing
    report.flag("S138-008", "jurisdiction_review", bounds,
                "Confirm the territorial basis. Unverified " + ", ".join(missing) + ".",
                category="completeness", review=True)


REQUEST = re.compile(r"\b(?:pay|repay|remit|deposit|transfer|demand|make payment|payment instructions|amount payable)\b", re.I)
SUM = re.compile(MONEY, re.I)
RECIPIENT = re.compile(
    rf"\b(?:to|in favou?r of|payable to|beneficiary[ \t]*:|payee[ \t]*:)\s+"
    rf"(?:(?:the )?account of )?(?:(?:my|our) client|me|us|the (?:creditor|undersigned)|"
    rf"(?!(?:pay|remit|repay|transfer|deposit|the|a|an|bank|account|INR|Rs|you|your|court|avoid|settle)\b){NAME}"
    rf"(?:[ \t]+{NAME}){{0,4}})\b", re.I)
INSTRUCTIONS = re.compile(
    r"\b(?:bank transfer|wire transfer|account|cheque|draft|UPI|RTGS|NEFT|IMPS|DD|cash|remittance|"
    r"within\s+(?:\d+|\w+)\s+(?:working |calendar )?(?:days?|weeks?|months?)|by\s+\d[\d./-]+)\b", re.I)
CONSEQUENCES = re.compile(
    r"\b(?:failing|otherwise|in (?:the )?(?:event of|case of)|non[- ]?payment|default|"
    r"consequences|will|shall)\b.{0,110}?\b(?:action|proceedings|suit|litigation|remedies|court|costs)\b", re.I)


def payment_fields(text):
    """Keep the amount, beneficiary and instructions together, away from ledger entries."""
    best = {"demand amount": None, "payment recipient": None, "instructions or deadline": None}
    extra = re.compile(r"[ \t]*(?:beneficiary|payee|payment (?:mode|instructions)|mode of payment|deadline|"
                       r"amount payable|payable to|within|by (?:NEFT|IMPS|RTGS|bank transfer))\b", re.I)
    consequence = None
    for start, end in clauses(text):
        request = REQUEST.search(text, start, end)
        if not request or re.search(r"\b(?:previously|already|was paid|advanced|transferred|never|not to)\b",
                                    text[start:end], re.I):
            continue
        # Include immediately following instruction fields, never prior amounts.
        for _ in range(3):
            following = re.compile(r"[.; \t]*\n?[ \t]*").match(text, end).end()
            if not extra.match(text, following):
                break
            end = re.compile(r"[^;\n]*").match(text, following).end()
        amount = SUM.search(text, request.end(), end)
        fields = {"demand amount": amount if amount and re.search("[1-9]", amount[1]) else None,
                  "payment recipient": RECIPIENT.search(text, request.end(), end),
                  "instructions or deadline": INSTRUCTIONS.search(text, request.end(), end)}
        if sum(map(bool, fields.values())) > sum(map(bool, best.values())):
            best = fields
            consequence = CONSEQUENCES.search(text, request.start())
    return {**best, "consequences": consequence}
