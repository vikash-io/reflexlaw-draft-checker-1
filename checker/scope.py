"""Applicability and compound evidence specific to the three LAW-23 rubrics."""
import re

from .details import payment_fields
from .evidence import DATE, parse_date


def search(text, pattern):
    return re.search(pattern, text, re.I | re.M)


def cheque_demand(text):
    """A recovery notice may refer to the NI Act without making a statutory demand."""
    provision = r"(?:section|sec\.?|s\.|u/s|§)\s*138\b|\b138\s+(?:NI|N\.I\.)"
    return bool(
        search(text, rf"\b(?:notice|demand)\b[^.;\n]{{0,60}}(?:{provision})")
        or (search(text, r"\bcheque\b") and
            search(text, r"dishonou?r|returned unpaid|bounc(?:ed|e)|return memo") and
            search(text, rf"(?:{provision})|negotiable instruments|(?:pay|demand)[^.;\n]{{0,75}}\b(?:15|fifteen)(?:\s*\(fifteen\))?[ -]days"))
    )


def repayment(text):
    """A past advance by cheque or transfer does not specify how to repay."""
    active = search(text, r"\b(?:payment|outstanding|recover\w*|invoice|principal|repay\w*|salary|arrears)\b")
    return active, payment_fields(text)


def monetary_interest(text):
    active = next((m for m in re.finditer(r"\b(?:interest|damages|default charges|penalty)\b", text, re.I)
                   if not re.search(r"(?:third.party|ownership|public|in the|security|beneficial)\s+$",
                                    text[max(0, m.start()-22):m.start()], re.I)), None)
    return active, [active, search(text, r"contract|agreement|clause|section|statutory"),
                    search(text, r"\b(?:since|from|period|due dates?)\b")]


def operational_notice(text):
    active = search(text, r"operational creditor|corporate debtor")
    form = search(text, r"\bform[ \t-]*(?:no\.?[ \t]*)?3(?![\w/-]|\.\d)")
    if not form and search(text, r"\binvoice\b"):
        form = search(text, r"\bform[ \t-]*(?:no\.?[ \t]*)?4(?![\w/-]|\.\d)")
    return active, [form, search(text, r"default")]


def synopsis(text):
    title = search(text, r"^[ \t]*(?:\d+[.)]\s*)?synopsis\b")
    if not title:
        return search(text, r"complaint|138"), []
    # Stop at the formal complaint, so its prayer cannot fill the synopsis.
    stop = re.compile(r"^[ \t]*(?:in the court|cause title|(?:criminal )?complaint under)\b", re.I | re.M)
    boundary = stop.search(text, title.end())
    end = boundary.start() if boundary else len(text)
    groups = (r"parties|complainant|accused", r"cheque", r"dishonou?r|presentation|return",
              r"notice", r"cause of action|accrual", r"relief|prayer|summon",
              r"filed (?:through|by)|authori[sz]ed representative")
    return True, [title] + [re.compile(p, re.I).search(text, title.end(), end) for p in groups]


def contacts(text):
    # A dispatch method and an unrelated evidence affidavit are insufficient.
    active = search(text, r"complaint|138")
    contact = r"(?:e-?mail|mobile|whatsapp|messaging app)"
    party = search(text, rf"\baccused\b[^.;]{{0,100}}?{contact}|{contact}[^.;]{{0,85}}?\baccused\b")
    confirmation = search(text, rf"affidavit[^.;]{{0,160}}?(?:contact|particulars|{contact})|(?:contact|particulars|{contact})[^.;]{{0,110}}?affidavit")
    return active, [party, confirmation]


def special_hearing(text, attendance=False):
    provision = r"\b(?:65|70\s*\(\s*2\s*\))(?!\d)"
    # Avoid using an age, a rupee figure or an FIR number as an offence.
    active = search(text, rf"(?:BNS\b|sections?|u/s|s\.|offen[cs]es? under)\s*{provision}|{provision}\s+(?:of (?:the )?)?(?:BNS\b|Bharatiya Nyaya)")
    party = r"informant|authori[sz]ed (?:person|representative)" if attendance else r"(?:public )?prosecutor"
    duty = r"present|presence|attendance|attend(?:ed)?" if attendance else r"notice|notified|served"
    for clause in re.finditer(r"[^.;\n]+", text):
        who = re.compile(party, re.I).search(text, *clause.span())
        what = re.compile(rf"\b(?:{duty})\b", re.I).search(text, *clause.span())
        if who and what and not search(clause[0], r"\b(?:without|no|never|not|absent)\b"):
            return active, [who, what]
    return active, []


# LAW-23 BAIL-016 concerns a pending proceeding. The year printed in the
# statute's title is not the age of the matter.
PROCEDURE = re.compile(r"\b(?:BNSS|Bharatiya Nagarik Suraksha Sanhita|"
                       r"Cr\.?\s*P\.?\s*C|Code of Criminal Procedure)\b", re.I)
TRANSITION = re.compile(
    r"\b(?:savings?|saved|commencement|repeal|(?:section|sec\.?|u/s)\s*531|"
    r"531(?:\s*\(\w+\))*\s+(?:of (?:the )?)?BNSS)\b", re.I)
PENDING = re.compile(
    r"\b(?:investigation|application|appeal|trial|inquiry|proceedings?|case)\b"
    r"[^\n.;]{0,70}\bpending\b|\bpending\b[^\n.;]{0,70}"
    r"\b(?:investigation|application|appeal|trial|inquiry|proceedings?|case)\b", re.I)


def procedural_transition(text):
    provision = PROCEDURE.search(text)
    transition = TRANSITION.search(text)
    pending = PENDING.search(text)
    old_code = search(text, r"\b(?:Cr\.?\s*P\.?\s*C|Code of Criminal Procedure)\b")
    # A historical case reference warrants review, never an automatic choice
    # of procedure. Avoid treating unrelated numbers (including FIR 531) as law.
    earlier = search(text, r"\b(?:F\.?I\.?R\.?|case|crime|investigation|trial|appeal|inquiry|application)"
                           r"[^\n.;]{0,50}?(?:/|in |since |from )\s*(?:19\d\d|20[01]\d|202[0-4])\b")
    if not earlier:
        for match in re.finditer(DATE, text):
            day = parse_date(match[0])
            if day and day.isoformat() < "2024-07-01" and search(
                    text[max(0, match.start()-75):match.start()],
                    r"\b(?:FIR|case|investigation|trial|appeal|inquiry|application|arrest)\b[^\n]*$"):
                earlier = match
                break
    return transition or old_code or earlier, [provision, transition or pending]
