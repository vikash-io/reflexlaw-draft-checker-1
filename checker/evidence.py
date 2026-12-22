"""Extract labelled facts and compare dates using calendar months."""

import calendar
import re
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from decimal import Decimal

from .citations import ACT, SECTION
from .clauses import (
    DELIVERED, DENIED_NOTICE, DISPATCH, NEGATIVE, NOTICE_WORD, OBJECTION, context, dispatch_pair,
)
from .numbers import UNITS, TENS, written_amounts

MONTH = r"(?i:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|jun(?:e)?|jul(?:y)?|aug(?:ust)?|sep(?:t(?:ember)?)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)\.?"
DAY = r"\d{1,2}(?i:st|nd|rd|th)?"
DATE = rf"\b(?:\d{{4}}[-/.]\d{{1,2}}[-/.]\d{{1,2}}|{DAY}[-/. ](?:\d{{1,2}}|{MONTH}),?[-/. ]\d{{4}}|{MONTH}\s+{DAY},?\s+\d{{4}})\b"
METHOD = (
    r"(?:[ \t]+(?:by|via|through|using|per)[ \t]+(?:the[ \t]+)?"
    r"(?:(?:registered|certified|speed|ordinary|express|first[- ]class)[ -]+)?"
    r"(?:post|mail|courier|e-?mail|RPAD)(?:[ \t]+(?:A\.?D\.?|with acknowledgement due))?)?"
)
EVENTS = {
    "bank_info": r"(?:date of )?receipt of (?:the )?bank(?:'s)? (?:information|intimation|notification)(?: of (?:cheque )?dishonou?r)?|(?:date of )?receipt of (?:the )?(?:bank (?:return )?memo|(?:bank )?information (?:of|about) dishonou?r)|(?:the )?bank (?:informed|notified|advised) (?:the )?(?:complainant|payee|holder|client|us) (?:of|about|that) (?:the )?(?:cheque (?:was )?)?dishonou?r(?:ed)?|(?:complainant|payee|holder) (?:was )?(?:informed|notified) (?:by (?:the )?bank )?of (?:the )?dishonou?r by (?:the )?bank|received (?:the )?(?:bank.s )?(?:intimation|information|notification) (?:of|about) (?:cheque )?dishonou?r(?: from (?:the )?bank)?|bank information received|(?:memo|dishonour information) received|received (?:the )?(?:bank )?(?:return )?memo",
    "service": r"(?:receipt|delivery|service) of (?:the )?(?:statutory |demand |legal )*notice|notice (?:was )?(?:served|received|delivered)|service of notice|received (?:the )?notice",
    "notice": rf"dispatch of (?:the )?(?:demand |legal |statutory )*notice|(?:notice(?: (?:was )?{DISPATCH})?|dispatch){METHOD}",
    "presentation": r"presented|presentation|deposited",
    "memo": r"memo|dishonou?red?|returned unpaid",
    "cheque": r"cheque(?:\s+(?:bearing\s+)?(?:no\.?|number)?\s*[:#-]?\s*\d{4,})?",
    "filing": r"filing|filed|complaint|instituted|lodged",
    "fir": r"F\.?I\.?R\.?(?: (?:was )?(?:registered|recorded|lodged))?",
    "accrual": r"cause of action (?:arose|accrued)|accrual",
    "arrest": r"arrest(?:ed)?",
    "custody": r"custody|remand(?:ed)?",
    "agreement": r"agreement|contract",
}
MONEY = r"(?:₹|\bINR\b|\bRs\.?|\brupees)\s*([\d,]+(?:\.\d+)?)"
SCALE = re.compile(r"[ \t]*(lakhs?|lacs?|crores?|thousands?|millions?)\b", re.I)
MULTIPLIERS = {"lakh": 100000, "lac": 100000, "crore": 10000000, "thousand": 1000, "million": 1000000}


def scaled_amount(text, match, group):
    amount = Decimal(match[group].replace(",", ""))
    scale = SCALE.match(text, match.end())
    if scale:
        return amount * MULTIPLIERS[scale[1].casefold().rstrip("s")], scale.end()
    return amount, match.end()


LABEL = r"(?:principal|payments? received|cheque amount|amount|loan amount|paid)"
IDENT = r"\b(cheque|F\.?I\.?R\.?|case|invoice)\s*(?:bearing\s+)?(?:no\.?|number|#|:|(?=\d{5,}\b))\s*[:#-]?\s*([A-Z0-9/-]*\d[A-Z0-9/-]*)"
NAME = r"(?im)^[ \t]*(applicant|petitioner|accused|complainant|drawer|payee|sender|recipient|from|to|client|respondent|name)(?: name)?[ \t]*[:\-][ \t]*([^\n,;:|()]{2,80})"
SEPARATOR = r"(?:\s+(?:date|dated|on|of|is|since|at|was|the))*[ \t:,-]*$"


def parse_date(raw):
    raw = re.sub(r"(?<=\d)(st|nd|rd|th)\b", "", raw, flags=re.IGNORECASE)
    raw = re.sub(r"\bSept\b", "Sep", raw, flags=re.IGNORECASE)
    value = re.sub(r"[.,/ \t-]+", "-", raw)
    for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%d-%b-%Y", "%d-%B-%Y", "%b-%d-%Y", "%B-%d-%Y"):
        try:
            return datetime.strptime(value, fmt).date()
        except ValueError:
            pass
    return None


BALANCE = (
    r"(?:outstanding(?: (?:balance|amount|sum|dues))?|(?:net |remaining )?balance|amount outstanding)"
    r"(?: (?:due|payable))?"
)
AMOUNT_ROLE = re.compile(
    rf"\b(?P<label>{BALANCE}|{LABEL})"
    r"(?:[ \t]+(?:of|is|was|at|amounting to|stands at))?[ \t:=\-]*$", re.I
)


PAYMENT_REQUEST = re.compile(
    r"(?:^\s*(?:demand\s*:\s*)?(?:please\s+|kindly\s+)?"
    r"|\b(?:called upon|required|directed|instructed|requested|asked|ordered|demanded|"
    r"call upon you|require you|request you|direct you)\s+to\s+"
    r"|\b(?:demand|require|request|direct|insist|ask|order)\s+(?:that\s+)?"
    r"(?:you|the\s+(?:recipient|addressee|debtor|drawer))\s+(?:(?:shall|must|should)\s+)?"
    r"|\byou\s+(?:shall|must|will)\s+)"
    r"(?:(?:immediately|kindly|forthwith|promptly)\s+)?"
    r"(?:pay|remit|transfer|deposit|repay|refund)\b"
    r"|\b(?:payment demanded|demand(?:\s+for)?\s*[:\-]|demand payment of)"
    r"\s*(?:(?:the\s+)?(?:amount|sum)\s+of\s+)?$", re.I
)
EXTRA = re.compile(
    r"\b(?:instal+ments?|partial|part[ -]payment|costs?|fees?|interest|charges?|"
    r"settlement|plus|including|towards|advance|penalt(?:y|ies)|damages|compensation)\b", re.I
)


def requested_balance(prefix, suffix):
    before, after = context(prefix, suffix)
    request = PAYMENT_REQUEST.search(before)
    if not request or OBJECTION.search(before) or re.search(
        r"\b(?:not|never|previously|earlier|had|was|were)\s+(?:hereby\s+)?$",
        before[:request.start()], re.I
    ):
        return False
    tail = before[request.end():]
    if re.search(MONEY, tail, re.I) or re.search(
        r"\b(?:paid|not|never|previously|earlier|was|instead|received|deposit as)\b", tail, re.I
    ):
        return False
    return not EXTRA.search(tail + " " + after)


def amount_role(prefix, suffix=""):
    before, after = context(prefix, suffix)
    if re.search(r"\b(?:(?:outstanding|remaining|unpaid) principal|salary arrears|outstanding salary|net dues)(?: of| is| total| totalling)?\s*$", before, re.I):
        return "balance"
    if re.search(r"\b(?:payments?|credits?|receipts?)\s+(?:in )?total(?:led|ing|ling| of)?\s*[:=]?\s*$"
                 r"|\btotal (?:payments?|credits?)(?: of)?\s*[:=]?\s*$", before, re.I):
        return "paid_total"
    if re.search(r"\b(?:(?:advance|instal+ment|credits?|payments?) of|(?:first|second|part) payment)\s*$",
                 before, re.I) and not re.search(r"\b(?:demand|require|request|seek)\b", before, re.I):
        return "paid"
    if re.search(r"\b(?:paid|received|credited)\s+"
                 r"(?:(?:only|the|an?|agreed|advance|partial|of|both|two|payments?|credits)[ ,:]+)+$",
                 before, re.I):
        return "paid"
    if re.search(r"\b(?:paid|credited|received|payments? of|credits? of)\b.{0,70}?" + MONEY +
                 rf"(?:\s+on\s+{DATE})?\s*(?:,|and|plus)\s*$", before, re.I):
        return "paid"
    if re.search(r"\bleaving\s*$", before, re.I) and re.match(r"\s+(?:due|unpaid|outstanding)\b", after, re.I):
        return "shortfall"
    if re.search(rf"\bfor {MONTH}\b.{{0,20}}\bfull\s*$", before, re.I) and re.match(r"\s+remains due\b", after, re.I):
        return "shortfall"
    label = AMOUNT_ROLE.search(prefix)
    if label:
        key = label["label"].lower()
        if re.fullmatch(BALANCE, key, re.I):
            return "balance"
        if key.startswith("payment"):
            return "paid"
        if key != "amount":
            return key
    # Distinct economic roles may appear in the same sentence or ledger.
    if re.match(r"\s*(?:each\b|per\s+(?:item|piece|unit)\b)", after, re.I):
        return "unit_price"
    if re.search(r"\b(?:monthly (?:take-home )?(?:salary|pay|wage)|salary per month)(?: is| of)?\s*$", before, re.I):
        return "monthly_pay"
    if (re.search(r"\b(?:paid|received|credited)\s+(?:(?:an?|the|agreed|partial|first|second)\s+)*$", before, re.I)
            or re.match(r"\s*(?:advance|instal+ment|part[- ]payment)\b", after, re.I)
            or re.search(rf"\b(?:paid|received|credited)\s+{MONEY}(?:\s+on\s+{DATE})?\s*(?:,|and|plus)\s*$", before, re.I)):
        return "paid"
    if requested_balance(prefix, suffix):
        return "balance"
    return "amount"


def amounts(text):
    for m in re.finditer(
        rf"\b(?:{BALANCE}|{LABEL})(?:[ \t]*[:=][ \t]*|[ \t]+(?:of|is)[ \t]+)"
        r"(?P<value>\d[\d,]*(?:\.\d+)?)(?![\w/])", text, re.I
    ):
        key = amount_role(text[m.start():m.start("value")])
        amount, stop = scaled_amount(text, m, "value")
        yield key, amount, (m.start("value"), stop)
    for m in re.finditer(MONEY, text, re.IGNORECASE):
        if not m[1].strip(","):
            continue
        prefix = text[max(0, m.start() - 280):m.start()]
        amount, stop = scaled_amount(text, m, 1)
        yield amount_role(prefix, text[stop:stop+120]), amount, (m.start(), stop)

    for value, span in written_amounts(text):
        prefix = text[max(0, span[0] - 280) : span[0]]
        # Preserve the numeric field's role in "Principal: ₹5,000 (Rupees ...)".
        prefix = re.sub(
            r"(?:(?:₹|INR\b|Rs\.?|rupees)\s*)?[\d,]+(?:\.\d+)?(?:/-)?\s*\(\s*$",
            "",
            prefix,
            flags=re.IGNORECASE,
        )
        yield amount_role(prefix, text[span[1]:span[1]+120]), value, span


SERVICE = re.compile(r"\b(?:received|served|delivered|receipt|service|delivery)\b", re.I)
OTHER_EVENT = re.compile(
    r"\b(?:filed|presented|returned|replied|paid|refused|acknowledged|signed|dated|due)\b", re.I
)


def notice_event(prefix, suffix, fallback):
    """Attach the date to an actual notice event, not every date near 'notice'."""
    before, after = context(prefix, suffix)
    leading = re.search(r"\bon\s*$", before, re.I)
    if leading and re.search(r"\bbank (?:informed|notified|advised).*dishonou?r", after, re.I):
        return "bank_info"
    if fallback not in {"date", "notice", "service"}:
        return fallback
    if not NOTICE_WORD.search(before) and not (leading and NOTICE_WORD.search(after)):
        return fallback
    if re.search(r"\bnotice\s+dated\s*$", before, re.I):
        return "date"
    # Only look forward when the date introduces the event. A second date
    # belongs to its own predicate, e.g. "sent on X and delivered on Y".
    event = before
    if leading and not NOTICE_WORD.search(before):
        event = re.split(DATE, after, maxsplit=1)[0]
    if OBJECTION.search(event) or DENIED_NOTICE.search(event) or re.search(
        rf"\b{NEGATIVE}\s+(?:received|served|delivered|hand[- ]delivered)\b", event, re.I
    ):
        return "date"
    pair = dispatch_pair(event, 0, len(event))
    action = pair[1].start() if pair else -1
    service = [m.start() for m in SERVICE.finditer(event)]
    if pair and DELIVERED.fullmatch(pair[1][0]):
        if not OTHER_EVENT.search(event, pair[1].end()) and not re.search(DATE, event[pair[1].end():]):
            return "personal_delivery"
    if service and service[-1] > action:
        if not OTHER_EVENT.search(event, service[-1]):
            return "service"
    if pair and not OTHER_EVENT.search(event, pair[1].end()):
        if event != before or not re.search(DATE, event[pair[1].end():]):
            return "notice"
    # Allow the object to follow the date ("sent on X to the drawer a
    # statutory demand notice") only when an action precedes the date.
    if not pair and leading and NOTICE_WORD.search(after):
        joined = before + " " + re.split(DATE, after, maxsplit=1)[0]
        forward = dispatch_pair(joined, 0, len(joined))
        if forward and forward[1].end() <= len(before):
            return "notice"
    if fallback == "notice" and not re.fullmatch(
        r"\s*(?:(?:written|legal|statutory|demand)\s+)*notice(?:\s+date)?\s*[:\-]?\s*",
        before, re.I
    ):
        return "date"
    return fallback


def fields(text):
    for m in re.finditer(
        r"(?im)^[ \t]*(?:place(?: of (?:issue|filing))?|location|city)[ \t]*[:\-][ \t]*([^\n;]{1,100}?)(?=\.\s|[;\n]|$)",
        text,
    ):
        yield "place", " ".join(m[1].strip(" .").casefold().split()), m.span(1)
    # Restrict prose names to explicit roles followed by title-cased words.
    prose = r"\b(?i:(applicant|accused|complainant|drawer|payee|petitioner|respondent))\s+(?:Mr\. |Ms\. |Mrs\. )?([A-Z][a-z]+(?: [A-Z][a-z]+){1,3})\b"
    for m in re.finditer(prose, text):
        yield m[1].lower(), m[2].casefold(), m.span(2)
    for m in re.finditer(NAME, text):
        name = re.sub(r"^(mr|mrs|ms|dr)\.?\s+", "", m[2].casefold())
        yield m[1].lower(), " ".join(name.strip(". ").split()), m.span(2)
    for m in re.finditer(IDENT, text, re.IGNORECASE):
        if not re.fullmatch(DATE, m[2], re.IGNORECASE):
            yield m[1].lower().replace(".", "") + "_id", m[2].upper(), m.span(2)
    yield from date_fields(text)
    yield from amounts(text)


# Use the governing verb for an event date. "Deposited the cheque on"
# gives presentation, while "deposited the cheque dated" gives its date.
PRESENTED = re.compile(
    r"\b(?:presented|deposited)\s+(?:(?:the|said|above|a|this)\s+)*(?:it|cheque)"
    r"(?:\s+(?:no\.?|number)\s*[\w/-]+)?"
    r"(?:\s+(?:via|through|at|with|for)\s+[^;!?\n]{1,145}?)?\s+on\s*$", re.I
)
BANK_RECEIPT = re.compile(
    r"\b(?:received (?:the )?bank(?:'s)? (?:dishonou?r )?(?:information|intimation|email|notification)"
    r"|(?:first )?(?:information|intimation|notification) from (?:her|his|the|their) bank "
    r"(?:was |came )?(?:an? )?(?:email|message|letter) received"
    r"|bank (?:informed|notified|advised) (?!the (?:drawer|accused))[\w'-]+(?: [\w'-]+)?)\s+on\s*$", re.I
)
RETURNED = re.compile(r"\bbank returned (?:it|the cheque)(?: unpaid)?(?: for [^.;\n]{1,55})? on\s*$", re.I)
SAME_DAY = re.compile(
    r"^\s*(?:for\s+[^.;\n]{1,60}?)?\s*(?:and\s+(?:informed|notified)\s+[\w'-]+"
    r"|\.\s+[\w'-]+ received (?:the )?bank (?:information|intimation|notification))"
    r"\s+(?:on )?(?:that|the same) day\b", re.I
)
RECEIVED = re.compile(
    r"^\s*(?:(?:[\w'-]+(?: [\w'-]+)?|both) received it|delivery to [\w'-]+(?: [\w'-]+)? (?:is|was) confirmed) on\s*$", re.I
)


def narrative_event(prefix, key, previous):
    before, _ = context(prefix, "")
    if re.search(r"\b(?:never|did not|has not|was not|denies|denied)\b", before, re.I) or OBJECTION.search(before):
        return key
    if re.search(r"\b(?:last (?:date|day)|deadline|time limit) (?:for filing|to file)"
                 r"(?: the complaint)?(?: is| was| falls on)?\s*[:\-]?\s*$", before, re.I):
        return "filing_deadline"
    if key == "date":
        if re.search(r"\b(?:judicial custody|remanded)(?: at [^.;\n]{1,80})? (?:since|from|on)\s*$", before, re.I):
            return "custody"
        if re.search(r"\bproposed application on\s*$", before, re.I):
            return "filing"
        if re.search(r"\b(?:it|cheque) was returned(?: unpaid)? on\s*$", before, re.I):
            return "memo"
        if re.search(r"\b(?:first )?bank (?:information|intimation) (?:was |came )?(?:the |an? )?(?:email )?received on\s*$"
                     r"|\breceived (?:the )?bank information of dishonou?r on\s*$", before, re.I):
            return "bank_info"
        if re.search(r"\b(?:payment (?:period|window)|(?:15|fifteen)[ -]days?(?: (?:period|for payment))?)"
                     r"(?: (?:expired|ended|elapsed|expires|ends))?(?: on)?\s*[:\-]?\s*$", before, re.I):
            return "payment_expiry"
        if re.search(r"\b(?:(?:unadjusted|ordinary|filing|limitation) )+(?:deadline|last date)"
                     r"(?: (?:is|was|falls on))?\s*[:\-]?\s*$", before, re.I):
            return "filing_deadline"
    if key in {"date", "cheque"} and PRESENTED.search(before):
        return "presentation"
    if (key == "date" and BANK_RECEIPT.search(before)
            and (previous == "memo" or re.search(r"\b(?:dishonou?r|return(?:ed)?|bank information)\b", prefix, re.I))):
        return "bank_info"
    if key == "date" and RETURNED.search(before):
        return "memo"
    if key == "date" and re.search(r"\b(?:proposes? to file|proposed filing|filed the complaint) on\s*$", before, re.I):
        return "filing"
    # Do not attach a pronoun to an unrelated earlier date.
    if key == "date" and previous == "notice" and RECEIVED.fullmatch(before):
        return "service"
    return key


def date_fields(text):
    """Yield calendar events independently of money, people and identifiers."""
    last, previous = 0, None
    for m in re.finditer(DATE, text):
        prefix = text[max(0, m.start() - 90) : m.start()]
        key = next(
            (
                k
                for k, v in EVENTS.items()
                if re.search(r"\b(?:" + v + r")" + SEPARATOR, prefix, re.IGNORECASE)
            ),
            "date",
        )
        key = notice_event(text[max(0, m.start()-320):m.start()], text[m.end():m.end()+240], key)
        gap = text[max(last, m.start()-300):m.start()]
        adjacent = re.match(
            r"^(?:,\s*with (?:a )?copy to [\w'-]+(?: [\w'-]+)?)?\s*\.\s*[^.;\n]*$", gap, re.I
        )
        # A copy recipient or a reminder to retain postal proof does not
        # introduce another transaction. Never skip an intervening event.
        if previous == "notice" and re.fullmatch(
            r"(?:,\s*(?:(?:with a copy to|copying) [\w' -]+|the \w+ day after (?:first )?bank information))?"
            r"\.\s*(?:(?:preserve|retain|keep) (?:the |all )?(?:email|postal|dispatch|proof|receipt|and| )+\.\s*)?"
            r"[^.;\n]*", gap, re.I
        ):
            adjacent = True
        prior = previous if adjacent or (previous == "memo" and m.start() - last <= 220) else None
        suffix = text[m.end():m.end()+200]
        key = narrative_event(text[max(0, m.start()-300):m.start()], key, prior)
        last, previous = m.end(), key
        day = parse_date(m[0])
        if key == "memo" and day and SAME_DAY.match(suffix):
            yield "bank_info", day, m.span()
        if key == "personal_delivery":
            # Keep both timing checks tied to the same original date span.
            if day is not None:
                yield "notice", day, m.span()
            key = "service"
        yield key, day, m.span()


def month_after(day, n):
    year, month = divmod(day.year * 12 + day.month - 1 + n, 12)
    return day.replace(
        year=year,
        month=month + 1,
        day=min(day.day, calendar.monthrange(year, month + 1)[1]),
    )


def instruments(text, items):
    """Associate amounts and dates with the preceding numbered cheque.

    Only a described instrument establishes a separate transaction. A bare
    number later in the prayer is a reference, not a new instrument.
    """
    bindings = {}
    described = set()
    current = None
    last = 0
    for key, value, span in items:
        gap = text[last : span[0]]
        if current and (
            gap.count("\n") > 1
            or re.search(
                r"\b(?:prayer|signature|total|charges|interest|costs|balance|principal)\b",
                gap,
                re.IGNORECASE,
            )
        ):
            current = None
        if key == "cheque_id":
            reference = re.search(
                r"\b(?:same|said|aforesaid)\s+cheque\b[^.\n]*(?:no\.)?\s*$",
                gap,
                re.IGNORECASE,
            )
            current = None if reference else value
        elif current and key in {
            "amount",
            "cheque amount",
            "cheque",
            "presentation",
            "memo",
            "bank_info",
            "notice",
            "service",
        }:
            if key in {"amount", "cheque amount", "cheque"}:
                described.add(current)
            bindings[span] = current
        elif key not in {"date"}:
            current = None
        last = span[1]
    return bindings, described


def scoped_key(key, span, bindings):
    if span in bindings:
        return (bindings[span], "amount" if key == "cheque amount" else key)
    return key


def payment_date(text, span):
    match = re.match(rf"(?:\s+(?:was|were)\s+(?:made|received|paid|credited))?\s+on\s+({DATE})", text[span[1]:span[1]+45], re.I)
    return parse_date(match[1]) if match else None


def payment_support(facts, source, known):
    """Derive only a single identifiable ledger. Never deduplicate by amount alone."""
    paid = [(value, span) for key, value, span in source if key == "paid"]
    dated = defaultdict(set)
    for value, span in paid:
        day = payment_date(facts, span)
        if day:
            dated[day].add(value)
    if not paid or len(known["invoice_id"]) > 1 or known["cheque_id"]:
        return dated
    if re.search(r"\b(?:disputed|reversed|refunded|not paid|not received|chargeback)\b", facts, re.I):
        return dated
    if len(known["monthly_pay"]) == 1:
        # Anchor each salary shortfall to an explicit pay month, including zero receipts.
        salary = next(iter(known["monthly_pay"]))
        periods = {}
        for m in re.finditer(rf"\bfor ({MONTH})\b([^.;\n]+)", facts, re.I):
            row = m[2]
            amounts_paid = [v for v, (a, _) in paid if m.start(2) <= a < m.end(2)]
            if re.search(r"\b(?:received nothing|received no pay|no payment)\b", row, re.I):
                amounts_paid.append(Decimal(0))
            month = m[1].lower()[:3]
            if len(amounts_paid) != 1 or month in periods or amounts_paid[0] > salary:
                return dated
            periods[month] = salary - amounts_paid[0]
        if periods and not known["balance"]:
            for period, value in periods.items():
                known["shortfall", period].add(value)
            known["shortfall"].update(periods.values())
            known["balance"].add(sum(periods.values()))
        return dated
    # An undated repeated amount may be a re-statement, not a second credit.
    if len({(payment_date(facts, span), v) for v, span in paid}) != len(paid):
        return dated
    if len(paid) > 1 and any(not payment_date(facts, span) for _, span in paid) and not re.search(
        r"\b(?:two|both|multiple|separate) (?:payments|credits|instal+ments)\b", facts, re.I
    ):
        return dated
    total = sum(v for v, _ in paid)
    if known["paid_total"] and known["paid_total"] != {total}:
        return dated
    known["paid_total"].add(total)
    base = known["principal"] or known["loan amount"]
    if not base and re.search(r"\b(?:invoice|agreement|contract|fee|price|debt|bill)\b", facts, re.I):
        base = known["amount"]
    if len(base) == 1 and not known["balance"] and next(iter(base)) >= total:
        known["balance"].add(next(iter(base)) - total)
    return dated


def compare(report, facts):
    text = report.prose
    known = defaultdict(set)
    source_spans = defaultdict(dict)
    items = sorted(fields(text), key=lambda item: item[2][0])
    bindings, described = instruments(text, items)
    mentions = Counter(v for k, v, _ in items if k == "cheque_id")
    if len(described) > 1:
        # A lone complaint filing date applies to every instrument in it.
        filing = {
            value: span
            for key, value, span in items
            if key == "filing" and value is not None
        }
    else:
        filing = {}
    if facts:
        source = sorted(fields(facts), key=lambda item: item[2][0])
        source_bindings, _ = instruments(facts, source)
        for key, value, span in source:
            for field in (key, scoped_key(key, span, source_bindings)):
                known[field].add(value)
                source_spans[field][value] = span
        dated_payments = payment_support(facts, source, known)
        # Derive these events from a unique source receipt, never the draft
        # or a mere dispatch. An explicitly supplied date takes precedence.
        if (report.doc_type == "sec138_complaint" and len(known["service"]) == 1
                and len(known["cheque_id"]) <= 1):
            service = next(iter(known["service"]))
            if service and service.year < 9999:
                accrual = service + timedelta(days=16)
                for key, day in (("payment_expiry", accrual - timedelta(days=1)),
                                 ("accrual", accrual), ("filing_deadline", month_after(accrual, 1))):
                    if not known[key]:
                        known[key].add(day)
    seen = defaultdict(dict)
    groups = defaultdict(lambda: defaultdict(dict))
    for key, value, span in items:
        rid = report.link(key)
        if value is None:
            report.flag(rid, "invalid_date", span, "Invalid calendar date.")
            continue
        group = bindings.get(span)
        bucket = groups[group] if group and len(described) > 1 else seen
        slot = "amount" if group and key == "cheque amount" else key
        previous = bucket[slot]
        if previous and value not in previous and key not in {"date", "paid", "shortfall"}:
            # Independent, described cheques can legitimately differ.
            separate = (
                key == "cheque_id"
                and value in described
                and all(v in described for v in previous)
            )
            if not separate:
                uncertain = key == "amount" and (not group or mentions[group] < 2)
                report.flag(
                    rid,
                    "amount_variation" if uncertain else "conflict",
                    span,
                    "Different amounts without a shared label. Verify their roles."
                    if uncertain
                    else f"Different {key} values"
                    + (
                        f" for cheque {group}."
                        if group
                        else ". Confirm the same event or party is intended."
                    ),
                    related=next(iter(previous.values())),
                    review=uncertain,
                )
        previous[value] = span
        if facts:
            field = scoped_key(key, span, bindings)
            if key == "shortfall":
                before, _ = context(text[max(0, span[0]-200):span[0]], "")
                period = re.search(rf"\bfor ({MONTH})\b", before, re.I)
                if period:
                    field = (key, period[1][:3].lower())
            if not known[field]:
                field = key
            pool = known[field]
            if key == "paid":
                pool = dated_payments.get(payment_date(text, span), pool)
            if not pool and isinstance(value, Decimal) and key not in {"paid_total", "shortfall"}:
                pool = {
                    x
                    for values in known.values()
                    for x in values
                    if isinstance(x, Decimal)
                }
            if not pool and (key in EVENTS or key == "date") and key not in {"service", "accrual"}:
                pool = known["date"]
            # Compare complete values only. A short identifier cannot be
            # substantiated by its occurrence inside a different number.
            literal = not pool and key not in {"payment_expiry", "filing_deadline", "accrual", "service"} and re.search(
                r"(?<!\w)" + re.escape(text[slice(*span)]) + r"(?!\w)", facts, re.I
            )
            if value not in pool and (pool or not literal):
                report.flag(
                    rid,
                    # An unlabelled date has no counterpart to conflict with.
                    "fact_conflict" if known[key] and key != "date" else "unsupported_fact",
                    span,
                    f"Check {key} against the supplied facts.",
                    category="fidelity",
                )
                if len(source_spans[field]) == 1:
                    a, b = next(iter(source_spans[field].values()))
                    report.findings[-1]["source_span"] = {
                        "start": a, "end": b, "text": facts[a:b],
                        "line": facts.count("\n", 0, a) + 1,
                    }
    # A stated ledger is still checkable in a statutory demand. Exclude
    # ordinary recovery clauses from grading, never suppress arithmetic.
    if all(len(seen[k]) == 1 for k in ("principal", "paid", "balance")):
        principal, paid, balance = (
            next(iter(seen[k])) for k in ("principal", "paid", "balance")
        )
        if principal - paid != balance:
            report.flag(
                report.link("balance"),
                "arithmetic",
                seen["balance"][balance],
                "Principal less payment differs from balance. Review charges and adjustments.",
            )
    elif not report.statutory_demand and seen["principal"] and len(seen["balance"]) == 1:
        report.flag(
            report.link("balance"),
            "arithmetic_incomplete",
            next(iter(seen["balance"].values())),
            "No unique principal, payment and balance. Check the ledger.",
            review=True,
        )
    check_dates(report, seen, require_notice=not groups)
    for group in groups.values():
        if len(filing) == 1:
            group["filing"] = filing
        check_dates(report, group)
    if facts:
        review_claims(report, facts)
    check_short_windows(report)


def check_dates(report, seen, require_notice=True):
    dates = {k: next(iter(v)) for k, v in seen.items() if k in EVENTS and len(v) == 1}

    def warn(key, kind, message, rid=None, *, reference, deadline=None, review=False):
        report.flag(rid or report.link(key), kind, seen[key][dates[key]], message,
                    related=seen[reference][dates[reference]], review=review)
        item = report.findings[-1]
        item["elapsed_days"] = (dates[key] - dates[reference]).days
        if deadline:
            item["boundary_date"] = deadline.isoformat()

    for first, second in [
        ("cheque", "presentation"),
        ("presentation", "memo"),
        ("cheque", "memo"),
        ("memo", "bank_info"),
        ("memo", "notice"),
        ("bank_info", "notice"),
        ("notice", "service"),
        ("service", "filing"),
        ("accrual", "filing"),
        ("arrest", "custody"),
        ("agreement", "notice"),
    ]:
        if first in dates and second in dates and dates[first] > dates[second]:
            warn(second, "chronology", f"{second} precedes {first}.", reference=first)
    if report.doc_type == "regular_bail":
        return
    if report.doc_type == "legal_notice" and not report.statutory_demand and not (
        "bank_info" in dates or "cheque" in dates
    ):
        return
    if "notice" in dates:
        # A printed date remains useful for ordering. It cannot establish
        # dispatch or start a late-notice finding by itself.
        start = seen["notice"][dates["notice"]][0]
        label = report.text[report.text.rfind("\n", 0, start)+1:start]
        if re.fullmatch(r"\s*(?:(?:written|demand|legal|statutory)\s+)*notice(?: date)?\s*[:-]?\s*", label, re.I):
            del dates["notice"]
    if report.doc_type == "sec138_complaint" and require_notice:
        row = report.results["S138-005"]
        if row["status"] == "present":
            # A demand allegation does not prove either endpoint of its window.
            target = row["evidence"][0]
            anchor = (target["start"], target["end"])
            for key, label in (("bank_info", "receipt of the bank's dishonour information"),
                               ("notice", "dispatch of the demand notice")):
                options = seen.get(key, {})
                if key in dates:
                    when = report.span(options[dates[key]])
                    when["event"] = key
                    row["evidence"].append(when)
                    continue
                if (key == "bank_info" and not options and "notice" in dates and "memo" in dates
                        and (dates["notice"] - dates["memo"]).days > 30):
                    continue  # The existing memo warning below already covers this.
                other = "notice" if key == "bank_info" else "bank_info"
                span = next(iter(options.values()), next(iter(seen.get(other, {}).values()), anchor))
                report.flag(
                    "S138-005", "notice_timing_review", span,
                    f"Cannot verify the 30-day period. Confirm the date of {label}.",
                    related=anchor if span != anchor else None, review=True,
                )
                report.findings[-1]["event"] = key
    if "notice" in dates and ({"bank_info", "memo"} & dates.keys()):
        base = "bank_info" if "bank_info" in dates else "memo"
        if (dates["notice"] - dates[base]).days > 30:
            warn(
                "notice",
                "notice_late" if base == "bank_info" else "check_receipt",
                "Over 30 days from bank information receipt."
                if base == "bank_info"
                else "Over 30 days after memo. Obtain actual bank information receipt date before deciding.",
                reference=base, review=base == "memo",
                deadline=dates[base] + timedelta(days=30) if base == "bank_info" else None,
            )
    if "presentation" in dates and "cheque" in dates:
        start = dates["cheque"]
        if (
            start.year < 9999
            and dates["presentation"] > month_after(start, 3)
            and start.isoformat() >= "2012-04-01"
        ):
            warn(
                "presentation",
                "presentment_review",
                "Beyond three calendar months. Verify bank and instrument validity.",
                report.id_for("S138-012"), reference="cheque",
                deadline=month_after(start, 3), review=True,
            )
            if report.doc_type == "sec138_complaint":
                warn("presentation", "validity_review",
                     "Confirm the instrument's actual validity before crediting timely presentation.",
                     "S138-004", reference="cheque", review=True)
    if "service" in dates and "accrual" in dates and dates["service"].year < 9999:
        expected = dates["service"] + timedelta(days=16)
        if expected != dates["accrual"]:
            warn("accrual", "check_accrual", "Check the stated cause of action against notice receipt and the 15-day payment period.",
                 reference="service", deadline=expected, review=True)
    if "service" in dates and "filing" in dates and dates["service"].year < 9999:
        cause = dates["service"] + timedelta(days=16)
        if dates["filing"] < cause:
            warn(
                "filing",
                "premature",
                "Review filing before the 15-day payment window expired.",
                reference="service", deadline=cause,
            )
        elif dates["filing"] > month_after(cause, 1):
            warn(
                "filing",
                "late_filing",
                "Review filing beyond one month from accrual, holidays and any condonation.",
                reference="service", deadline=month_after(cause, 1), review=True,
            )


def check_short_windows(report):
    text = report.text
    for m in re.finditer(
        r"\b(?:payment|pay|notice|within|period)\b.{0,25}?\b(\d+)\s+days?\b",
        text,
        re.IGNORECASE,
    ):
        # A demand to pay is different from reporting the date of a response.
        if (
            report.doc_type == "sec138_complaint"
            and "pay" in m[0].lower()
            and int(m[1]) < 15
        ):
            report.flag(
                "S138-006",
                "short_payment_window",
                m.span(),
                "Check the full 15-day window from receipt before asserting default.",
                review=True,
            )


DOC_TITLE = re.compile(
    r"^\s*(?:(?:regular\s+)?bail application|application for (?:regular )?bail|"
    r"(?:criminal\s+)?complaint|legal notice)\b", re.I
)


def title_claim(sentence, title, grounds):
    """Skip a bare heading and its legal citation. Preserve any factual tail."""
    reason = grounds.search(sentence, title.end())
    if reason:
        return reason.end()
    pos = title.end()
    # Consume only known citation syntax, never arbitrary text after 'under'.
    connector = re.compile(
        r"\s*(?:under\b|of\b|the\b|read with\b|r/w\b|and\b|[,:(–—-]|\)|(?:18|19|20)\d\d\b)\s*", re.I
    )
    while pos < len(sentence):
        while pos < len(sentence) and sentence[pos].isspace():
            pos += 1
        token = SECTION.match(sentence, pos) or ACT.match(sentence, pos) or connector.match(sentence, pos)
        if not token:
            break
        pos = token.end()
    return pos


def review_claims(report, facts):
    """Compare ordered statements, including negation, roles and short numbers."""
    split = r"(?:[!?;\n]|(?<!\bNo)(?<!\bRs)(?<!\bMr)(?<!\bMs)\.(?=\s|$))+"

    def normalize(sentence):
        sentence = re.sub(r"(?<=[A-Za-z])-[ \t]+(?=[A-Za-z])", "-", sentence)
        sentence = re.sub(
            r"^(?:facts|grounds|background|allegations|subject|sub|re)\s*[:–-]\s*",
            "",
            sentence.strip(),
            flags=re.IGNORECASE,
        )
        # Restrict paraphrases to matching tenses, prepositions and counts.
        # Preserve negations, identifiers, parties, and all other qualifiers.
        sentence = re.sub(r"\blived in\b", "resided in", sentence.casefold())
        sentence = re.sub(r"\blives in\b", "resides in", sentence)
        sentence = re.sub(r"\b(?:works|is employed) as (?:a|an)\b", "is a", sentence)
        sentence = re.sub(
            r"\b([a-z]+)(?= (?:children|child|dependants?|dependents?|siblings?)\b)",
            lambda m: str(UNITS.get(m[1], TENS.get(m[1], m[1]))),
            sentence,
        )
        return tuple(
            word
            for word in re.findall(r"[\w'-]+", sentence.casefold())
            if word not in {"a", "an", "the"}
        )

    sources = {normalize(s) for s in re.split(split, facts, flags=re.IGNORECASE)}
    from .support import Facts

    support = Facts(facts, report.prose)
    request_label = re.compile(
        r"^\s*(?:prayer|demand|consequences|legal basis|relief sought)\s*[:–-]", re.I
    )
    grounds = re.compile(
        r"\b(?:because(?: of)?|since|as(?= (?:his|her|their|the|he|she|they|it)\b)|given that|considering that|"
        r"owing to|due to|on account of|by virtue of|on (?:the )?(?:grounds?|basis) (?:that|of)|"
        r"in (?:the )?(?:view|light) of(?: the fact that)?|by reason of|"
        r"considering|based on|having regard to|taking into account)\s+",
        re.I,
    )
    subject_label = re.compile(r"^\s*(?:subject|sub|re)\s*[:–-]", re.IGNORECASE)
    start = 0
    for boundary in re.finditer(split + r"|\Z", report.prose, re.IGNORECASE):
        origin = start
        sentence = report.prose[start : boundary.start()]
        span = (start + len(sentence) - len(sentence.lstrip()), boundary.start())
        start = boundary.end()
        words = normalize(sentence)
        # Empty PAGE and NUMPAGES fields in Word often extract as "Page  of".
        if re.fullmatch(r"\s*page\s+(?:\d+\s+)?of(?:\s+\d+)?\s*", sentence, re.I):
            continue
        if not words or words in sources:
            continue
        # A subject is a potential claim, even when it ends in a typed
        # field. Exempt a short document title only if it has no assertion.
        if subject_label.match(sentence):
            if re.fullmatch(
                r"(?:regular )?bail application|application for (?:regular )?bail|legal notice|recovery of (?:invoice dues|dues|debt|outstanding amounts)|cheque dishonour|complaint under section 138(?: ni act)?",
                " ".join(words),
            ):
                continue
            if not support.gaps(subject_label.sub("", sentence)):
                continue
            report.flag(
                report.link("claim"),
                "unsupported_claim",
                span,
                "Check the statement in the subject against the supplied facts.",
                category="fidelity",
            )
            continue
        title = DOC_TITLE.match(sentence)
        if title:
            offset = title_claim(sentence, title, grounds)
            claim = sentence[offset:].rstrip()
            if claim and normalize(claim) not in sources and support.gaps(claim):
                report.flag(
                    report.link("claim"), "unsupported_claim",
                    (origin + offset, origin + offset + len(claim)),
                    "Check the factual statement in the document heading against the source facts.",
                    category="fidelity",
                )
            continue
        # Boilerplate and typed fields have their own detectors. Do not skip
        # a whole sentence just because it mentions a court or section.
        if re.fullmatch(
            r"\s*(?:in the court of .+|(?:ref|signature|place|date)\s*:.*)\s*",
            sentence,
            re.IGNORECASE,
        ):
            continue
        request = request_label.match(sentence)
        if request:
            # Isolate asserted grounds from the requested remedy. Compare the
            # ground independently so an identical fact need not repeat the prayer.
            cause = grounds.search(sentence, request.end())
            if cause:
                claim = sentence[cause.end():].rstrip()
                if normalize(claim) in sources or not support.gaps(claim):
                    continue
                if claim:
                    report.flag(
                        report.link("claim"), "unsupported_claim",
                        (origin + cause.end(),
                         origin + cause.end() + len(claim)),
                        "The factual reason for this request is absent from the supplied facts.",
                        category="fidelity",
                    )
                    continue
            # A nominal assertion can carry facts without a subject or a
            # finite verb, e.g. a medical diagnosis or a family bereavement.
            if not re.search(
                r"\b(?:diagnos\w*|hospitali[sz]\w*|illness|disease|medical grounds?|"
                r"death|bereavement|dependent\w*|disability|pregnan\w*|sole breadwinner|"
                r"applicant|accused|complainant|drawer|payee|respondent|petitioner|"
                r"his|her|their|he|she|they|has|had|was|were|owns?|died|suffered)\b",
                sentence, re.I,
            ):
                continue
        if len(words) < 2:
            continue
        # Skip only a complete, labelled value. Narrative after a known
        # amount or date still needs its own support.
        if re.fullmatch(r"\s*[\w .-]{1,32}\s*[:=]\s*.+", sentence):
            if any(not sentence[end:].strip() for _, _, (_, end) in fields(sentence)):
                continue
        gaps = support.gaps(sentence)
        if not gaps:
            continue
        report.flag(
            report.link("claim"),
            "unsupported_claim",
            span,
            "Not supported by the source facts: " + ", ".join(gaps)
            + ". Check additions, role changes, negation or paraphrasing.",
            category="fidelity",
        )
