"""Evidence from draft content, with offsets preserved for the original report."""

import re

from .anchors import PARAGRAPH
from .details import detention_site
from .evidence import DATE, MONEY, date_fields, parse_date
from .clauses import clauses
from .sections import NUMBER

# A header can locate a section or carry a citation. Its text alone cannot
# establish a date, amount, allegation or promise. Keep field values, including
# inline bodies, and leave real sentences in numbered lists intact.
HEADER = re.compile(
    r"(?:advocate letterhead|office record retention|sign.off|signature|"
    r"date (?:of notice|& (?:mode|addressee))|mode of dispatch|addressee details|salutation|"
    r"subject line|document title|sender / client header|court title|cause title|"
    r"memo of parties|(?:application|complaint) heading|verification|"
    r"authority & client instruction|paragraph \d+)\b", re.I
)
LABEL = re.compile(
    r"(?:facts|background|legal (?:position|basis)|debt|liability|presentation|"
    r"limitation|cause of action|prior bail(?: history)?|criminal antecedents|"
    r"bail history|bond (?:and|&) sureties|grounds(?: for bail)?|prayer|"
    r"applicant particulars|custody status|particulars of (?:debt|cheque)|"
    r"consequences(?: of non.compliance)?|mode of (?:dispatch|payment)|"
    r"statutory (?:demand|notice)|agreement|transaction|date|signature|"
    r"(?:legally )?enforceable debt(?: and liability)?|(?:prior |previous )?bail applications?|"
    r"(?:legal |statutory )?basis|filing date|arrest date|cheque date|presentation date)", re.I
)
ASSERTION = re.compile(
    r"\b(?:is|am|was|were|has|have|had|shall|will|hereby|agrees?|"
    r"undertakes?|requests?|seeks?|alleges?|presented|deposited|filed|issued|"
    r"paid|made|received|executed|supplied|delivered|breached|drew|signed|"
    r"arrested|resides?|states?|applies|prays?|called upon)\b", re.I
)
LINE = re.compile(r"(?m)^[ \t]*([^\s\r\n][^\r\n]*)")
VALUE = re.compile(DATE + "|" + MONEY, re.I)
FIELD_LABELS = {
    "date of notice", "signature", "mode of dispatch", "criminal antecedents",
    "prior bail", "prior bail history",
}


def body_text(text):
    fragments = []
    cursor = 0
    for line in LINE.finditer(text):
        raw = line[1].rstrip()
        prefix = NUMBER.match(raw)
        start = prefix.end() if prefix else 0
        title = raw[start:]
        # Preserve the body after a colon or a spaced long dash.
        divider = re.search(r":|[ \t]+[–—][ \t]+", title)
        name = (title[:divider.start()] if divider else title).strip()
        if divider and not prefix and (name.lower().endswith("date") or name.lower() in FIELD_LABELS):
            continue
        if not (prefix or LABEL.fullmatch(name) or HEADER.match(name)):
            continue
        if not LABEL.fullmatch(name) and (
            name.endswith((".", "!", "?")) or ASSERTION.search(name) or VALUE.search(name)
        ):
            continue
        if prefix and not re.match(PARAGRAPH, raw, re.I) and not divider:
            # Named parties and supported codes also occur in numbered clauses.
            if re.search(r"\b(?:applicant|complainant|accused|respondent)\s+\w+"
                         r"|\b(?:regular )?bail application (?:u/s|under)\b", name, re.I):
                continue
        end = line.start(1) + (start + divider.end() if divider else len(raw))
        fragments.extend((text[cursor:line.start(1)], " " * (end-line.start(1))))
        cursor = end
    fragments.append(text[cursor:])
    return "".join(fragments)


def find(text, pattern):
    return re.search(pattern, text, re.M | re.I)


def together(text, *patterns):
    """All signals must be in the same assertion, with original character spans."""
    compiled = [re.compile(p, re.I) for p in patterns]
    for start, end in clauses(text):
        matches = [p.search(text, start, end) for p in compiled]
        if all(matches):
            return matches
    return []


def material_facts(text):
    event = (r"\b(?:issued|sold|supplied|advanced|lent|executed|entered into|paid|purchased|delivered|"
             r"agreed|remained|failed|defaulted|sent|published|withheld|breached|terminated|engaged|"
             r"employed|leased|hired|owed|received|incurred)\b")
    detail = (r"\b(?:agreements?|invoice|transaction|contract|loan|cheque|salary|arrears|goods|"
              r"services?|client|tenant|property|amount|payment|debt|dues|statement|possession|rent|you)\b")
    dishonour = together(text, r"\bcheque\b", r"\b(?:returned unpaid|dishonou?red)\b")
    return True, together(text, event, detail) or together(text, detail, DATE) or dishonour


def legal_basis(text):
    basis = find(text, r"\b(?:breach of (?:the |a |an )?(?:contract|agreement|duty|clause|terms)|"
                       r"(?:liable|obliged|entitled|bound) (?:to|under|for|by)|"
                       r"(?:contravenes?|violates?|constitutes?|attracts?|breaches?)\s+\w+|"
                       r"(?:under|pursuant to|as per)\s+(?:the )?(?:section|clause|article|rule)\s+\d+|"
                       r"(?:section|sec\.?|u/s)\s*\d+\w*[^;\n]{0,75}\b(?:requires?|applies|provides?|mandates?))\b")
    return True, [basis]


def notice_execution(text):
    date = next((m for m in re.finditer(
        r"(?im)^[ \t]*(?:date(?: of (?:the )?notice)?|dated|notice dated)[ \t:.,-]*(" + DATE + ")", text)
        if parse_date(m[1])), None)
    signature = find(text, r"^[ \t]*(?:(?:signature(?: of [\w ]+)?|signed by|sd/-)[ \t:–-]+[^\W\d_][^\n]*"
                           r"|(?:advocate|counsel)[ \t:–-]+[^\W\d_][^\n]*|[\w .'-]+,[ \t]*(?:advocate|counsel)\b)")
    method = find(text, r"\b(?:(?:registered |speed |ordinary )?post(?:al)?|courier|e-?mail|RPAD|WhatsApp|hand delivery)\b")
    return True, {"notice date": date, "authentication": signature, "delivery method": method}


def payment_basis(text):
    active = find(text, r"\b(?:payments?|outstanding|recover\w*|invoice|principal|repay\w*|salary|arrears)\b")
    transaction = find(text, r"\b(?:loan|invoice|transaction|contract|agreement|supply|salary|arrears|rent|fees)\b")
    amount = next((m for m in re.finditer(MONEY, text, re.I)
                   if any(ch.isdigit() for ch in m[1]) and not re.search(
                       r"\b(?:charges?|interest|costs?|penalty)\s*[:=-]?\s*$", text[max(0,m.start()-30):m.start()], re.I)), None)
    if amount is None:
        amount = find(text, r"\b(?:principal|outstanding balance|invoice amount|salary due)"
                            r"[ \t]*[:=][ \t]*\d[\d,]*(?:\.\d+)?(?![\w/])")
    return active, {"underlying transaction": transaction, "payment amount": amount}


def cheque_demand(text):
    cheque = find(text, r"\bcheque\b")
    active = cheque or find(text, r"\b138\b")
    request = together(text, r"\b(?:pay|remit|make payment|demand payment|demand that)\b",
                       r"\b(?:15|fifteen)(?:\s*\((?:15|fifteen)\))?[ -]+days?\b",
                       r"\b(?:receipt|receiving|service|delivery|served|received)\b",
                       MONEY + r"|\b(?:cheque|said|entire|aforesaid) (?:sum|amount)\b")
    if request:
        action = request[0]
        if re.search(r"(?:\bnot|\bnever|\bno)\s+(?:to\s+)?$", text[max(0,action.start()-24):action.start()], re.I):
            request = []
    return active, [cheque, *request] if request else []


def debt(text):
    return True, together(text, r"\b(?:debt|liability|loan|dues)\b",
                          r"\b(?:enforceable|discharge|repayment)\b",
                          r"\b(?:issued|delivered|received|owes?|alleges?|due|incurred|exists?|outstanding|"
                          r"arose|admits?|acknowledg\w*|no dispute|towards|drawn|in discharge)\b")


def event_dates(text):
    """Reuse the chronology parser instead of accepting a nearby unrelated date."""
    dates = {}
    pattern = re.compile(DATE)
    for key, value, (start, end) in date_fields(text):
        if value is not None and key in {"cheque", "presentation", "service", "filing", "accrual", "arrest"}:
            dates.setdefault(key, pattern.fullmatch(text, start, end))
    return dates


def presentation(text):
    dates = event_dates(text)
    return True, {"cheque date": dates.get("cheque"), "presentation date": dates.get("presentation")}


def validity(text):
    _, evidence = presentation(text)
    return find(text, r"\bcheque\b"), evidence


def limitation(text):
    dates = event_dates(text)
    return True, {"filing date": dates.get("filing"),
                  "service or accrual date": dates.get("service") or dates.get("accrual")}


def custody(text):
    identity = find(text, r"^[ \t]*(?:applicant|petitioner)(?: name)?[ \t:–-]+[^\W\d_][\w .'-]+"
                         r"|^[ \t]*[\w .'-]+[ \t]+(?:\.{2,}|–|-)[ \t]*(?:applicant|petitioner)\b")
    status = find(text, r"\b(?:(?:judicial |police )?custody (?:since|from|at|in|for)|"
                        r"(?:in|to|under) (?:judicial |police )?custody|"
                        r"(?:detained|lodged|confined|remanded) (?:in|at|to|since)|custody status[ \t]*:\s*\w+)\b")
    return True, {"applicant": identity, "arrest date": event_dates(text).get("arrest"),
                  "custody status": status, "place of detention": detention_site(text)}


def antecedents(text):
    return True, together(
        text, r"\b(?:antecedents?|criminal (?:history|record|cases?)|convictions?|pending cases?|prior cases?)\b",
        r"\b(?:no(?!\.)|none|nil|never|without|clean|absent|pending (?:against|before)|"
        r"convicted|acquitted|discharged|registered|FIR|Crime No)\b")


def bond(text):
    active = find(text, r"\b(?:bonds?|surety|sureties)\b")
    for start, end in clauses(text):
        if find(text[start:end], r"\b(?:not|never|unable|refuses?|cannot|won't|unwilling)\b"):
            continue
        pledge = re.compile(r"\b(?:will|shall|ready|willing|prepared|undertakes?|can|able|offers?|agrees?)\b"
                            r"[^;\n]{0,54}\b(?:furnish|execute|provide|offer|post)\b"
                            r"[^;\n]{0,75}\b(?:bonds?|surety|sureties)\b", re.I).search(text, start, end)
        if pledge:
            return active, [pledge]
    return active, []


def prior_bail(text):
    return True, together(
        text, r"\bbail\b",
        r"\b(?:first (?:regular )?bail (?:application|petition|request)|"
        r"no (?:other |previous |prior |earlier )*(?:regular )?bail (?:application|petition|request)|"
        r"never (?:applied|moved)|dismissed|rejected|withdrawn|disposed of|"
        r"(?:application|petition) (?:is |remains )?pending|denied|granted)\b")


def bail_provision(text):
    # Distinguish applying for release from reciting conditions, cancellation
    # powers or a previous order. The forum check uses the parsed citation.
    for line in re.finditer(r"[^\n]+", text):
        if find(line[0], r"\b(?:undertakings?|cancellation|previous|earlier|rejected|dismissed)\b"):
            continue
        if not find(line[0], r"\b(?:bail|release|application|petition|provision)\b"):
            continue
        for code, section in ((r"B\.?N\.?S\.?S\.?|Bharatiya Nagarik Suraksha Sanhita",
                               r"478|480|483"),
                              (r"Cr\.?\s*P\.?\s*C\.?|Code of Criminal Procedure", r"436|437|439")):
            act = rf"(?:{code})(?!\w)"
            number = rf"\b(?:{section})(?:[ \t]*\(1\)(?:[ \t]*\(a\))?)?(?!\w|[ \t]*\()"
            match = re.compile(
                rf"(?:{number}[ \t,]+(?:of (?:the )?)?{act}|"
                rf"{act}[ ,:-]+(?:\d{{4}}[ ,:-]+)?(?:(?:section|sec\.?|u/s)\s*)?{number})", re.I
            ).search(text, *line.span())
            if match:
                return True, [match]
    return True, []


def allegations(text):
    # A party named in the caption does not establish a role in the allegations.
    return True, together(text, r"\b(?:alleg\w*|prosecution|accusation|FIR)\b",
                          r"\b(?:applicant|petitioner|accused)\b")


def check_role(report):
    row = report.results.get("BAIL-004")
    if not row or row["status"] != "present":
        return
    for start, end in clauses(report.text):
        if not any(start <= e["start"] < end for e in row["evidence"]):
            continue
        line = report.text[start:end]
        if find(line, r"\b(?:alleges?|alleged|accused of|charged with|committed|assisted|"
                      r"participated in|involved in)\s+(?:a |an |the )?(?:non[- ]?)?bailable offence\b") and not find(
                      line, r"\b(?:by|namely|involving|consisting of|section|u/s)\b"):
            report.flag("BAIL-004", "role_review", (start, end),
                        "Confirm the alleged conduct and the applicant's role. The allegation only classifies the offence.",
                        category="completeness", review=True)


# Only the body is evidence for these checks. The original remains available
# for structural checks, citation attribution and insertion anchors.
RULES = {
    "LN-GEN-002": material_facts, "LN-GEN-004": legal_basis,
    "LN-GEN-007": notice_execution, "LN-PAY-001": payment_basis, "LN-NI-001": cheque_demand,
    "S138-003": debt, "S138-004": presentation, "S138-007": limitation, "S138-012": validity,
    "BAIL-002": custody, "BAIL-003": bail_provision, "BAIL-004": allegations,
    "BAIL-009": antecedents, "BAIL-012": bond, "BAIL-013": prior_bail,
}

BODY_RULE_IDS = frozenset(RULES) | {"LN-GEN-005", "LN-FMT-001", "LN-FMT-003"}
