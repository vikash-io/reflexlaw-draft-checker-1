"""Decide whether a reworded draft sentence is supported by the source facts.

Exact sentence matching flags every paraphrase. This module accepts a
sentence when each content word it asserts occurs in the facts, and reports
the words that do not. It deliberately ignores:

- function words and drafting boilerplate (legal formulae carry no new fact);
- dates, amounts and identifiers, which compare() checks as typed values;
- statutory durations such as "15 days", which the chronology checks cover.

Guards keep the protections of exact matching: party roles map to the names
declared in the draft and must appear in the facts in the same order, and a
sentence may not drop or add a negation relative to the facts it relies on.
"""

import re

from .citations import ACT, SECTION
from .evidence import DATE, IDENT, MONEY, NAME
from .numbers import TENS, UNITS

STOP = frozenset(
    """a an the and or but of to in on at by for from with as is are was were be been
    being has have had do does did this that these those which who whom whose it its
    he she they him her them his their hers theirs i we us our you your said such same
    there here then than so also any all each both other into upon within under over
    after before since until till per via about against between through during without
    shall will would should may might must can could hereby herein hereinafter thereof
    therein thereby whereas namely viz respectively duly kindly further furthermore
    accordingly therefore hence however above below aforesaid mentioned stated submitted
    respectfully humbly it's no nos number dated bearing drawn sum amount rs inr rupees""".split()
)

# Drafting vocabulary: forms, procedure and legal characterisation. These words
# state how a fact is framed, not a new fact, so the facts need not repeat them.
LEGAL = frozenset(
    """court hon'ble honourable learned magistrate judge sessions judicial first class
    metropolitan jurisdiction jurisdictional local limits cause action arose arise arisen
    accrue accrued legally enforceable debt liability discharge statutory statute
    notice demand legal section sections act code sanhita rule rules clause proviso
    complaint complaints file filed filing present prayer pray grant granted relief seek
    sought summon summons try trial offence offences punishable cognizance application
    applicant regular bail bond surety sureties undertaking condition conditions
    memo return dishonour dishonoured unpaid cheque instrument issue issued bank branch account
    payment pay paid payable period days day months month weeks week years year
    within receipt received respondent petitioner complainant accused drawer payee
    holder course state prosecution date place signature counsel advocate allege alleged allegation allegations case
    matter herein facts fact following kind ref subject sub re""".split()
)

ROLES = frozenset(
    "applicant accused complainant drawer payee petitioner respondent sender recipient".split()
)
NEGATION = frozenset(
    "not no never neither nor nil failed fail fails refused refuses denied denies "
    "non-payment non-receipt unpaid".split()
)
DURATION = re.compile(
    r"\b\d{1,3}\s*(?:\(\w+\)\s*)?(?:days?|weeks?|months?|years?)\b", re.IGNORECASE
)
TYPED = re.compile(rf"{DATE}|{MONEY}|{IDENT}", re.IGNORECASE)
WORD = re.compile(r"[A-Za-z][\w'-]*|\d+")
SPLIT = re.compile(r"(?:[!?;\n]|(?<!\bNo)(?<!\bRs)(?<!\bMr)(?<!\bMs)\.(?=\s|$))+", re.IGNORECASE)


def stem(word):
    word = word.casefold().removesuffix("'s")
    for suffix, keep in (("ies", "y"), ("ation", ""), ("ment", ""), ("ing", ""),
                         ("ed", ""), ("es", ""), ("s", "")):
        if word.endswith(suffix) and len(word) - len(suffix) >= 3:
            return word[: len(word) - len(suffix)] + keep
    return word


def party_names(text):
    """Map each declared party name (casefolded) to its role."""
    names = {}
    for m in re.finditer(NAME, text):
        role = m[1].casefold()
        if role in ROLES or role in {"to", "from"}:
            name = re.sub(r"^(mr|mrs|ms|dr)\.?\s+", "", m[2].strip(" .").casefold())
            if len(name) > 2:
                names[" ".join(name.split())] = {"to": "recipient", "from": "sender"}.get(role, role)
    return names


def entity_words(text):
    """Capitalised words seen mid-sentence: likely names, not sentence starts."""
    found = {m[1].casefold() for m in re.finditer(r"(?<=[^\s.!?:;])[ \t]+([A-Z][a-z]+)\b", text)}
    return found - STOP - LEGAL - ROLES


def tokens(text, names, entities=frozenset()):
    """Return (content stems, parties in order, negated, numbers) for one sentence."""
    text = re.sub(r"^\s*(?:\(?\d{1,3}[.)]|\(?[a-z]{1,4}\))\s+", " ", text)  # list numbering
    for pattern in (SECTION, ACT, TYPED, DURATION):
        text = re.sub(pattern, " ", text)
    order = []
    # Mask declared party names first (same length, so offsets keep their order).
    for name, role in sorted(names.items(), key=lambda item: -len(item[0])):
        pattern = re.compile(r"(?<!\w)" + re.escape(name) + r"(?!\w)", re.IGNORECASE)
        for m in pattern.finditer(text):
            order.append((m.start(), role))
        text = pattern.sub(lambda m: " " * len(m[0]), text)
    # Named entities keep their order, so swapping two names changes the sentence.
    for m in re.finditer(r"\b[A-Z][a-z]+\b", text):
        if m[0].casefold() in entities:
            order.append((m.start(), "@" + m[0].casefold()))
    lowered = text.casefold()
    words = [w.removesuffix("'s") for w in WORD.findall(lowered)]
    negated = any(w in NEGATION for w in words)
    for m in re.finditer(r"\b(" + "|".join(ROLES) + r")\b", lowered):
        order.append((m.start(), m[1]))
    roles = [role for _, role in sorted(order)]
    numbers = {w for w in words if w.isdigit()} | {
        str(UNITS.get(w, TENS.get(w))) for w in words if w in UNITS or w in TENS
    }
    content = {
        stem(w) for w in words
        if w not in STOP and w not in LEGAL and w not in NEGATION and w not in ROLES
        and not w.isdigit()
    }
    return content, roles, negated, numbers


class Facts:
    def __init__(self, facts, draft):
        self.names = {**party_names(facts), **party_names(draft)}
        self.entities = entity_words(facts) | entity_words(draft)
        self.sentences = [
            tokens(s, self.names, self.entities) for s in SPLIT.split(facts) if s.strip()
        ]
        self.vocab = set().union(*(s[0] for s in self.sentences)) if self.sentences else set()
        self.roles = {r for s in self.sentences for r in s[1]}
        self.numbers = set().union(*(s[3] for s in self.sentences)) if self.sentences else set()
        self.surface = {}
        for w in WORD.findall(facts):
            self.surface.setdefault(stem(w), w)

    def gaps(self, sentence):
        """Words in the sentence that the facts do not support, or [] if supported."""
        content, roles, negated, numbers = tokens(sentence, self.names, self.entities)
        missing = sorted(content - self.vocab)
        surface = {stem(w): w for w in WORD.findall(sentence)}
        problems = [surface.get(w, w) for w in missing]
        problems += sorted({r for r in roles if r not in self.roles and not r.startswith("@")})
        problems += sorted(numbers - self.numbers)
        if problems:
            return problems
        # Guards apply against the facts sentences this claim relies on.
        related = [s for s in self.sentences if content and len(content & s[0]) * 2 >= len(content)]
        wanted = [r for r in dict.fromkeys(roles) if r in self.roles]
        for i, first in enumerate(wanted):
            for second in wanted[i + 1:]:
                same = any(_in_order([first, second], s[1]) for s in self.sentences)
                swapped = any(_in_order([second, first], s[1]) for s in self.sentences)
                if swapped and not same:
                    return [f"{first.lstrip('@')} and {second.lstrip('@')} in reverse order"]
        if related and negated != any(s[2] for s in related):
            return ["negation"]
        return []


def _in_order(wanted, roles):
    it = iter(roles)
    return all(any(r == w for r in it) for w in wanted)
