"""Narrow checks where matching words independently can credit the wrong claim."""

import re
from decimal import Decimal

from .evidence import IDENT, MONEY, scaled_amount
from .numbers import PHRASE, number


PERCENT = rf"(?<![\w.])(?P<value>\d+(?:\.\d+)?|{PHRASE})[ \t-]*(?:%|per[ \t]*cent\b)"
RATE = re.compile(PERCENT, re.I)
INTERIM = re.compile(r"\binterim[ \t-]+compensation\b", re.I)
SECTION = re.compile(r"\b143A\b", re.I)
OTHER_RATE = re.compile(r"\b(?:interest|tax|penalty|discount|costs?|deposit|repaid)\b", re.I)


def compensation_rates(text):
    """Pair the rate with compensation in the same clause, in either order."""
    for clause in re.finditer(r"(?:[^.;!?\n]|\.(?=\d))+", text):
        start, end = clause.span()
        subjects = list(INTERIM.finditer(text, start, end))
        if not subjects:
            subjects = list(SECTION.finditer(text, start, end))
        if not subjects:
            continue
        for match in RATE.finditer(text, start, end):
            before = text[max(start, match.start()-90):match.start()]
            if re.search(r"\b(?:not|instead of|rather than|incorrectly)\s*$", before, re.I):
                continue
            # Interest or deposit rates can occur beside the requested award.
            if re.search(r"\b(?:interest|tax|penalty|discount|deposit|repaid)\b(?:\s+(?:at|of|rate|is|up to))*\s*$", before, re.I):
                continue
            if OTHER_RATE.match(text[match.end():min(end, match.end()+40)].lstrip()):
                continue
            closest = min(subjects, key=lambda s: abs(s.start() - match.start()))
            between = text[min(closest.end(), match.end()):max(closest.start(), match.start())]
            if len(between) > 100 or OTHER_RATE.search(between):
                continue
            yield match, (start, end)


CHEQUE_SUM = re.compile(
    r"\bcheque (?:amount|value)\b[ \t]*(?:is|of|[:=-])?[ \t]*" + MONEY, re.I
)
REQUEST_SUM = re.compile(
    r"\binterim[ -]compensation[ \t]*(?:of|at|for|[:=-])?[ \t]*" + MONEY, re.I
)


def compensation_amounts(text):
    """Compute a rupee limit only if the instrument and base are unambiguous."""
    bases = list(CHEQUE_SUM.finditer(text))
    if len(bases) != 1 or not REQUEST_SUM.search(text):
        return
    cheque_ids = {
        m[2] for m in re.finditer(IDENT, text, re.I) if m[1].lower() == "cheque"
    }
    if len(cheque_ids) > 1:
        return
    for request in REQUEST_SUM.finditer(text):
        if not all(m[1].strip(",") and len(m[1]) < 25 for m in (bases[0], request)):
            continue
        yield bases[0], request


def compensation_signals(text):
    subject = INTERIM.search(text)
    if not subject and not SECTION.search(text):
        return False, []
    rate = next(compensation_rates(text), None)
    if rate:
        return True, [subject, rate[0]]
    amounts = next(compensation_amounts(text), None)
    return True, list(amounts) if amounts else [subject, None]


def check_compensation(report):
    if report.doc_type != "sec138_complaint":
        return
    for base, request in compensation_amounts(report.text):
        requested, end = scaled_amount(report.text, request, 1)
        cheque, base_end = scaled_amount(report.text, base, 1)
        if requested * 5 > cheque:
            report.flag(
                "S138-014", "compensation_limit", (request.start(), end),
                "The requested amount exceeds 20% of the stated cheque amount.",
                related=(base.start(), base_end),
            )
    for match, (start, end) in compensation_rates(report.text):
        raw = match["value"]
        value = Decimal(raw) if raw[0].isdigit() else number(raw)
        if value is None:
            continue
        # Distinguish a smaller request from a claim about the statutory ceiling.
        prefix = report.text[max(start, match.start()-90):match.start()]
        limit = re.search(
            r"\b(?:statutory (?:ceiling|limit|maximum)(?: is| of)?|"
            r"caps? (?:the )?interim compensation at|"
            r"(?:permits?|allows?) interim compensation up to)\s*$",
            prefix, re.I,
        )
        if value == 20 or (value < 20 and not limit):
            continue
        citation = next(
            (c for c in report.citations if c["act"] == "NI"
             and (c["section"] or "").upper().split("(")[0].strip() == "143A"
             and start <= c["start"] < end), None
        )
        if citation and citation["status"] in {"matched", "citation_review"}:
            citation["status"] = "compensation_limit"
        report.flag(
            "S138-014", "compensation_limit", match.span(),
            "Section 143A caps interim compensation at 20% of the cheque amount.",
            category="citations" if citation else "consistency",
            related=(citation["start"], citation["end"]) if citation else None,
        )


TERM = re.compile(
    rf"\b(?P<years>\d{{1,3}}|{PHRASE})[ -]+years?\b", re.I
)
PUNISHMENT = re.compile(
    r"\b(?:punish(?:able|ment)|imprisonment|maximum (?:term|sentence)|"
    r"sentence (?:is|of|up to)|offen[cs]e carries|penalty of|punished with)\b", re.I
)
PROSECUTOR = re.compile(r"\b(?:public\s+)?prosecutor\b", re.I)
HEARING = re.compile(
    r"\b(?:heard|hearing|opportunity (?:of being heard|to be heard|to oppose))\b", re.I
)


def prosecutor_hearing(text):
    """Section 480(1) procedure is distinct from higher-court notice under 483."""
    if re.search(
        r"\b(?:section\s+(?:483|439)|(?:BNSS|CrPC)\s+(?:483|439)|"
        r"(?:483|439)\s+(?:BNSS|CrPC)|High Court|Sessions Judge|Court of Sessions?)\b",
        text, re.I,
    ):
        return False, []
    if re.search(r"\b(?:Cr\.?P\.?C|section\s+437)\b", text, re.I) and not re.search(r"\b480\b", text):
        return False, []
    trigger = re.search(
        r"\b(?:life imprisonment|imprisonment for life|death (?:sentence|penalty)|"
        r"punishable (?:with|by) death|death or (?:life|imprisonment))\b", text, re.I
    )
    if not trigger:
        for term in TERM.finditer(text):
            raw = term["years"]
            years = int(raw) if raw.isdigit() else number(raw)
            if years is None or years < 7:
                continue
            prefix = re.split(r"[\n.;]", text[max(0, term.start()-85):term.start()])[-1]
            suffix = text[term.end():term.end()+24]
            if re.search(r"\b(?:less than|under|below|aged|custody for)\s*$", prefix, re.I):
                continue
            if PUNISHMENT.search(prefix) or re.match(
                r"[\s’'-]*(?:of )?(?:imprisonment|sentence|in prison)\b", suffix, re.I
            ):
                trigger = term
                break
    if not trigger:
        return False, []
    for sentence in re.finditer(r"[^.;\n]+", text):
        prosecutor = PROSECUTOR.search(text, *sentence.span())
        hearing = HEARING.search(text, *sentence.span())
        if prosecutor and hearing and not re.search(
            r"\b(?:not|never|without|no|denied)\b.{0,36}\b(?:heard|hearing|opportunity)\b|\b(?:hearing|opportunity)\b.{0,20}\b(?:denied|refused|not given)\b",
            sentence[0], re.I,
        ):
            return True, [prosecutor, hearing]
    return True, []


ENTITY = re.compile(r"\b(?:company|pvt|ltd|private limited|firm|llp|corporation)\b|(?-i:\b[A-Z]\w+ Limited\b)", re.I)
CONTROL = re.compile(r"\bin[ -]charge of\b", re.I)
RESPONSIBLE = re.compile(r"\bresponsible (?:to|for)\b", re.I)
FAULT = re.compile(
    r"\b(?:with (?:the |his |her |their |[\w’']+['’]s )?(?:consent|connivance)|"
    r"consented to|connived (?:at|in|with)|attributable to .{0,42}neglect|"
    r"(?:due to|through|because of) .{0,40}neglect)\b", re.I,
)


def company_signals(text):
    entity = ENTITY.search(text)
    if not entity:
        return False, []
    for clause in re.finditer(r"[^.;\n]+", text):
        if re.search(r"\b(?:not|never|no|without|neither)\b.{0,45}\b(?:in[ -]charge|responsible|consent|connivance|neglect)\b", clause[0], re.I):
            continue
        charge = CONTROL.search(text, *clause.span())
        duty = RESPONSIBLE.search(text, *clause.span())
        if charge and duty and re.search(r"\b(?:business|operations|affairs|management)\b", clause[0], re.I):
            return True, [entity, charge, duty]
        fault = FAULT.search(text, *clause.span())
        if fault and re.search(r"\b(?:offen[cs]e|dishonou?r|cheque|commission)\b", clause[0], re.I):
            return True, [entity, fault]
    return True, []


FORM = re.compile(r"\bform[ \t-]*(?:no\.?[ \t]*)?(\d+[\w/-]*(?:\.\d+)?)", re.I)


def invalid_form(text):
    """Return a wrong demand form only when the draft lacks an exact 3 or 4."""
    forms = list(FORM.finditer(text))
    if any(m[1] in {"3", "4"} for m in forms):
        return None
    return next((m for m in forms if re.search(
        r"\b(?:demand|operational creditor|corporate debtor|default|IBC)\b",
        text[max(0, m.start()-160):m.end()+70], re.I
    )), None)
