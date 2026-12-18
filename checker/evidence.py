"""Extract labelled facts and compare dates using calendar months."""

import calendar
import re
from collections import defaultdict
from datetime import datetime, timedelta
from decimal import Decimal

from .numbers import written_amounts

DATE = r"\b(?:\d{4}[-/.]\d{1,2}[-/.]\d{1,2}|\d{1,2}[-/. ](?:\d{1,2}|[a-zA-Z]{3,9})[-/. ]\d{4})\b"
EVENTS = {
    "bank_info": r"(?:the )?bank (?:informed|notified|advised) (?:the )?(?:complainant|payee|holder|client|us) (?:of|about|that) (?:the )?(?:cheque (?:was )?)?dishonou?r(?:ed)?|(?:complainant|payee|holder) (?:was )?(?:informed|notified) (?:by (?:the )?bank )?of (?:the )?dishonou?r by (?:the )?bank|received (?:the )?(?:bank.s )?(?:intimation|information|notification) (?:of|about) (?:cheque )?dishonou?r(?: from (?:the )?bank)?|bank information received|(?:memo|dishonour information) received|received (?:the )?(?:bank )?(?:return )?memo",
    "service": r"notice (?:was )?(?:served|received|delivered)|service of notice|received (?:the )?notice",
    "notice": r"notice(?: (?:was )?(?:sent|issued|dispatched))?|dispatch",
    "presentation": r"presented|presentation|deposited",
    "memo": r"memo|dishonou?red?|returned unpaid",
    "cheque": r"cheque(?:\s+(?:bearing\s+)?(?:no\.?|number)?\s*[:#-]?\s*\d{4,})?",
    "filing": r"filing|filed|complaint",
    "arrest": r"arrest(?:ed)?",
    "custody": r"custody|remand(?:ed)?",
    "agreement": r"agreement|contract",
}
MONEY = r"(?:₹|INR\b|Rs\.?|rupees)\s*([\d,]+(?:\.\d+)?)"
LABEL = r"(outstanding(?: balance)?|balance|principal|payments? received|cheque amount|amount|loan amount|paid)"
IDENT = r"\b(cheque|F\.?I\.?R\.?|case|invoice)\s*(?:bearing\s+)?(?:no\.?|number|#|:|(?=\d{5,}\b))\s*[:#-]?\s*([A-Z0-9/-]*\d[A-Z0-9/-]*)"
NAME = r"(?im)^[ \t]*(applicant|petitioner|accused|complainant|drawer|payee|sender|recipient|from|to|client|respondent|name)(?: name)?[ \t]*[:\-][ \t]*([^\n,;:|()]{2,80})"
SEPARATOR = r"(?:\s+(?:date|dated|on|of|is|since|at|was|the))*[ \t:,-]*$"


def parse_date(raw):
    value = re.sub(r"[./ -]", "-", raw)
    for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%d-%b-%Y", "%d-%B-%Y"):
        try:
            return datetime.strptime(value, fmt).date()
        except ValueError:
            pass
    return None


def amounts(text):
    for m in re.finditer(
        LABEL + r"[ \t]*[:=][ \t]*(\d[\d,]*(?:\.\d+)?)", text, re.IGNORECASE
    ):
        key = m[1].lower()
        if key.startswith("outstanding"):
            key = "balance"
        if key.startswith("payment"):
            key = "paid"
        yield key, Decimal(m[2].replace(",", "")), m.span(2)
    for m in re.finditer(MONEY, text, re.IGNORECASE):
        if not m[1].strip(","):
            continue
        prefix = text[max(0, m.start() - 45) : m.start()]
        label = re.search(LABEL + r"[\s:=\-]*$", prefix, re.IGNORECASE)
        key = label[1].lower() if label else "amount"
        if key.startswith("outstanding"):
            key = "balance"
        if key.startswith("payment"):
            key = "paid"
        yield key, Decimal(m[1].replace(",", "")), m.span()

    for value, span in written_amounts(text):
        prefix = text[max(0, span[0] - 60) : span[0]]
        # Preserve the numeric field's role in "Principal: ₹5,000 (Rupees ...)".
        prefix = re.sub(
            r"(?:(?:₹|INR\b|Rs\.?|rupees)\s*)?[\d,]+(?:\.\d+)?(?:/-)?\s*\(\s*$",
            "",
            prefix,
            flags=re.IGNORECASE,
        )
        label = re.search(LABEL + r"[\s:=\-]*$", prefix, re.IGNORECASE)
        key = label[1].lower() if label else "amount"
        if key.startswith("outstanding"):
            key = "balance"
        if key.startswith("payment"):
            key = "paid"
        yield key, value, span


def fields(text):
    for m in re.finditer(
        r"(?im)^[ \t]*(?:place(?: of (?:issue|filing))?|location|city)[ \t]*[:\-][ \t]*([^\n;]{1,100})",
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
        if key == "date" and re.search(r"\bOn\s+$", prefix, re.IGNORECASE):
            suffix = re.split(r"[.;\n]", text[m.end() : m.end() + 120])[0]
            if re.search(
                r"bank (?:informed|notified|advised).*dishonou?r", suffix, re.IGNORECASE
            ):
                key = "bank_info"
            elif re.search(
                r"(?:sent|dispatched|issued) (?:the |a )?(?:demand )?notice",
                suffix,
                re.IGNORECASE,
            ):
                key = "notice"
            elif re.search(
                r"(?:received|was served with) (?:the |a )?(?:demand )?notice",
                suffix,
                re.IGNORECASE,
            ):
                key = "service"
        yield key, parse_date(m[0]), m.span()
    yield from amounts(text)


def month_after(day, n):
    year, month = divmod(day.year * 12 + day.month - 1 + n, 12)
    return day.replace(
        year=year,
        month=month + 1,
        day=min(day.day, calendar.monthrange(year, month + 1)[1]),
    )


def compare(report, facts):
    text = report.text
    known = defaultdict(set)
    if facts:
        for key, value, _ in fields(facts):
            known[key].add(value)
    seen = defaultdict(dict)
    for key, value, span in sorted(fields(text), key=lambda item: item[2][0]):
        rid = report.link(key)
        if value is None:
            report.flag(rid, "invalid_date", span, "Invalid calendar date.")
            continue
        if key == "amount" and len(seen[key]) and value not in seen[key]:
            report.flag(
                rid,
                "amount_variation",
                span,
                "Different amounts without a shared label. Verify their roles.",
                related=next(iter(seen[key].values())),
                review=True,
            )
        if (
            key not in ("date", "amount", "paid")
            and seen[key]
            and value not in seen[key]
        ):
            report.flag(
                rid,
                "conflict",
                span,
                f"Different {key} values. Confirm the same event or party is intended.",
                related=next(iter(seen[key].values())),
            )
        seen[key][value] = span
        if facts:
            pool = known[key]
            if not pool and isinstance(value, Decimal):
                pool = {
                    x
                    for values in known.values()
                    for x in values
                    if isinstance(x, Decimal)
                }
            if not pool and (key in EVENTS or key == "date"):
                pool = known["date"]
            literal = text[slice(*span)].casefold() in facts.casefold()
            if value not in pool and (pool or not literal):
                report.flag(
                    rid,
                    "fact_conflict" if known[key] else "unsupported_fact",
                    span,
                    f"Check {key} against the supplied facts.",
                    category="fidelity",
                )
    if (
        report.doc_type == "legal_notice"
        and report.results["LN-PAY-002"]["status"] == "not_applicable"
    ):
        seen.pop("principal", None)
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
    elif seen["principal"] and seen["balance"]:
        report.flag(
            report.link("balance"),
            "arithmetic_incomplete",
            next(iter(seen["balance"].values())),
            "No unique principal, payment and balance. Check the ledger.",
            review=True,
        )
    dates = {k: next(iter(v)) for k, v in seen.items() if k in EVENTS and len(v) == 1}

    def warn(key, kind, message, rid=None):
        report.flag(rid or report.link(key), kind, seen[key][dates[key]], message)

    for first, second in [
        ("cheque", "presentation"),
        ("presentation", "memo"),
        ("cheque", "memo"),
        ("memo", "bank_info"),
        ("memo", "notice"),
        ("bank_info", "notice"),
        ("notice", "service"),
        ("service", "filing"),
        ("arrest", "custody"),
        ("agreement", "notice"),
    ]:
        if first in dates and second in dates and dates[first] > dates[second]:
            warn(second, "chronology", f"{second} precedes {first}.")
    if facts:
        review_claims(report, facts)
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
    if report.doc_type == "regular_bail":
        return
    if "notice" in dates and ({"bank_info", "memo"} & dates.keys()):
        base = "bank_info" if "bank_info" in dates else "memo"
        if (dates["notice"] - dates[base]).days > 30:
            warn(
                "notice",
                "notice_late" if base == "bank_info" else "check_receipt",
                "Over 30 days from bank information receipt."
                if base == "bank_info"
                else "Over 30 days after memo. Obtain actual bank information receipt date before deciding.",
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
                report.id_for("S138-012"),
            )
    if "service" in dates and "filing" in dates and dates["service"].year < 9999:
        cause = dates["service"] + timedelta(days=16)
        if dates["filing"] < cause:
            warn(
                "filing",
                "premature",
                "Review filing before the 15-day payment window expired.",
            )
        elif dates["filing"] > month_after(cause, 1):
            warn(
                "filing",
                "late_filing",
                "Review filing beyond one month from accrual, holidays and any condonation.",
            )


def review_claims(report, facts):
    """Compare ordered statements, including negation, roles and short numbers."""
    split = r"(?:[!?;\n]|(?<!\bNo)(?<!\bRs)(?<!\bMr)(?<!\bMs)\.(?=\s|$))+"

    def normalize(sentence):
        sentence = re.sub(
            r"^(?:facts|grounds|background|allegations)\s*:\s*",
            "",
            sentence.strip(),
            flags=re.IGNORECASE,
        )
        return tuple(
            word
            for word in re.findall(r"[\w'-]+", sentence.casefold())
            if word not in {"a", "an", "the"}
        )

    sources = {normalize(s) for s in re.split(split, facts, flags=re.IGNORECASE)}
    start = 0
    for boundary in re.finditer(split + r"|\Z", report.text, re.IGNORECASE):
        sentence = report.text[start : boundary.start()]
        span = (start + len(sentence) - len(sentence.lstrip()), boundary.start())
        start = boundary.end()
        words = normalize(sentence)
        if not words or words in sources:
            continue
        # Boilerplate and typed fields have their own detectors. Do not skip
        # a whole sentence just because it mentions a court or section.
        if re.fullmatch(
            r"\s*(?:legal notice|in the court of .+|(?:regular bail application|complaint)(?: under .+)?|(?:ref|signature|place|date|subject)\s*:.*)\s*",
            sentence,
            re.IGNORECASE,
        ):
            continue
        if re.match(
            r"^\s*(?:prayer|demand|consequences|legal basis)\s*:",
            sentence,
            re.IGNORECASE,
        ) and not re.search(
            r"\b(?:applicant|accused|complainant|drawer|payee|respondent|petitioner)\b",
            sentence,
            re.IGNORECASE,
        ):
            continue
        if len(words) < 2:
            continue
        # Skip only a complete, labelled value. Narrative after a known
        # amount or date still needs its own support.
        if re.fullmatch(r"\s*[\w .-]{1,32}\s*[:=]\s*.+", sentence):
            if any(not sentence[end:].strip() for _, _, (_, end) in fields(sentence)):
                continue
        report.flag(
            report.link("claim"),
            "unsupported_claim",
            span,
            "No matching statement in source facts. Check additions, role changes, negation or paraphrasing.",
            category="fidelity",
        )
