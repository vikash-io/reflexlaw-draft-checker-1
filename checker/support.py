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
from .evidence import DATE, IDENT, MONEY, NAME, date_fields
from .numbers import TENS, UNITS, WRITTEN, number, PHRASE
from .phrasing import DIRECTIVE, drafting_words, source_vocabulary

STOP = frozenset(
    """a an the and or but of to in on at by for from with as is are was were be been
    being has have had do does did this that these those which who whom whose it its
    am my me please only he she they him her them his their hers theirs i we us our you your said such same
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
    "non-payment non-receipt deny nothing unavailable unverified".split()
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
    text = text.replace("’", "'")
    # "No." in a numbered document is not a denial.
    text = re.sub(r"\bno[.](?=\s*[A-Z0-9/-]*\d)", "number", text, flags=re.I)
    # Retain the object of a negative statement, even for words which
    # normally belong to legal boilerplate (e.g. a denied payment).
    text = re.sub(r"\bcharge[- ]sheet\b", "chargesheet", text, flags=re.I)
    for pattern in (SECTION, ACT, TYPED, DURATION, WRITTEN):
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
    negated = any(w in NEGATION for w in words) or bool(re.search(
        r"\b(?:unaware|avoid|refrain from|remains? due|against witness|remain(?:s)? outstanding)\b", lowered
    ))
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
        self.raw = facts.casefold()
        self.names = {**party_names(facts), **party_names(draft)}
        self.entities = entity_words(facts) | entity_words(draft)
        # Split independent assertions before assigning negation. Retain
        # coordinated objects such as "no reply or payment" in the same clause.
        self.clauses = [
            part for s in SPLIT.split(facts)
            for part in re.split(r"\b(?:but|although|whereas|and (?=says?\b|there (?:is|was)\b))\b",
                                 s, flags=re.I) if part.strip()
        ]
        self.sentences = [tokens(s, self.names, self.entities) for s in self.clauses]
        self.polarity_clauses = self.sentences + [
            tokens(part, self.names, self.entities)
            for s in self.clauses if re.search(r",\s+(?:and )?(?:refrain|avoid|no|undertakings)\b", s, re.I)
            for part in re.split(r",\s+(?:and )?(?=refrain|avoid|no|undertakings)", s, flags=re.I)
        ]
        self.vocab = set().union(*(s[0] for s in self.sentences)) if self.sentences else set()
        self.roles = {r for s in self.sentences for r in s[1]}
        self.numbers = set().union(*(s[3] for s in self.sentences)) if self.sentences else set()
        self.expanded = {stem(w) for w in source_vocabulary(facts)}
        self.expanded.update(stem(w) for w in WORD.findall(facts) if "-" in w and any(c.isdigit() for c in w))
        if re.search(r"\bcheque\b", self.raw) and re.search(r"\b(?:payee|payable to)\b", self.raw):
            self.roles.add("payee")
        self.events = {}
        for k, v, span in date_fields(facts):
            if k == "date" and re.search(r"\bfor dispatch\b[^.\n]*$", self.raw[:span[0]]):
                k = "notice"
            if v:
                self.events.setdefault(k, set()).add(v)
        self.source_words = set(WORD.findall(self.raw))
        self.positive_payment = bool(re.search(
            r"\b(?:paid|credited|repaid|received) (?:the |an? |only |agreed |advance of )*"
            r"(?:INR|Rs\.?|₹|in full|payment)\b", self.raw, re.I,
        ))
        self.negative_payment = bool(re.search(
            r"\b(?:no (?:money|payment)|nothing (?:has been )?paid|(?:did|has) not pay|unpaid|not been paid)\b",
            self.raw,
        ))

    def period_language(self, sentence):
        """Recognise statutory units only in their own context, and check elapsed claims."""
        lower = sentence.casefold()
        if "cheque" not in self.raw:
            return sentence
        if re.search(r"\b(?:payment|pay|receipt|received|cause of action)\b", lower):
            lower = re.sub(r"\bfifteen[ -]days?\b", "", lower)
        if re.search(r"\b(?:dispatch|notice|demand|bank information)\b", lower):
            lower = re.sub(r"\bwithin (?:the )?thirty[ -]days?\b", "", lower)
        if re.search(r"\b(?:filing|accrual|limitation)\b", lower):
            lower = re.sub(r"\bone[ -](?:calendar[ -])?month\b", "", lower)
        info, sent = (self.events.get(k, set()) for k in ("bank_info", "notice"))
        if len(info) == len(sent) == 1 and "bank information" in lower:
            days = (next(iter(sent)) - next(iter(info))).days
            def elapsed(m):
                stated = 30 if m[1] == "thirtieth" else number(m[1])
                return "" if stated == days else m[0]
            lower = re.sub(rf"\b(thirtieth|{PHRASE}) days? after\b", elapsed, lower)
        # Preserve casing, in particular for the party order guard.
        return sentence if lower == sentence.casefold() else lower

    def status_conflict(self, text):
        """Check status changes even when only legal or form vocabulary remains."""
        if re.search(r"\b(?:not|never|neither|no|cannot|unable|inability|if|whether)\b", text):
            return None
        if (re.search(r"\bcomplaint (?:has been |was |is )filed\b", text)
                and re.search(r"\b(?:no complaint has been filed|no filing date|propos\w* (?:to file|filing))\b", self.raw)):
            return "filing status"
        if (re.search(r"\bfirst (?:regular )?(?:bail )?application\b", text)
                and re.search(r"\b(?:reject\w* (?:\w+ )?bail|prior application|earlier application|"
                              r"recalls? (?:a |an )?(?:magistrate )?bail application)\b", self.raw)
                and not re.search(r"\bfirst (?:regular )?(?:bail )?application\b", self.raw)):
            return "previous application"
        if (re.search(r"\b(?:offer|provide|furnish|arrange)\w*\b.{0,40}\bsuret(?:y|ies)\b", text)
                and re.search(r"\b(?:without sureties|surety availability is unknown|unable to (?:arrange|furnish) (?:a )?surety)\b", self.raw)):
            return "surety availability"
        if (re.search(r"\b(?:paid in full|fully paid|fully repaid)\b", text)
                and re.search(r"\b(?:outstanding|unpaid|shortfall)\b", self.raw)
                and not re.search(r"\b(?:paid in full|fully paid|fully repaid)\b", self.raw)):
            return "payment status"
        return None

    def gaps(self, sentence):
        """Words in the sentence that the facts do not support, or [] if supported."""
        adjusted = self.period_language(sentence)
        content, roles, negated, numbers = tokens(adjusted, self.names, self.entities)
        if adjusted != sentence:
            roles = tokens(sentence, self.names, self.entities)[1]
        lower = sentence.casefold().strip()
        conflict = self.status_conflict(lower)
        if conflict:
            return [conflict]
        # In an endorsement or caption the party and city can change order.
        # Match the entire block against known values, never just a prefix.
        if re.fullmatch(r"[\w'’.-]+(?: [\w'’.-]+){0,4}\s+(?:deponent:\s*)?"
                        r"[\w'’.-]+(?: [\w'’.-]+){0,5}\s+unsigned(?: and unsworn)?", lower):
            if all(w in self.source_words
                   for w in WORD.findall(lower) if w not in {"deponent","unsigned","and","unsworn"}):
                return []
        if lower.endswith(" v") and lower[:-2] in self.names:
            return []
        if re.match(r"^(?:first|second) accused:", lower) and lower.endswith(", managing director"):
            roles = [r for r in roles if r not in {"@managing","@director"}]
        extra = self.expanded | {stem(w) for w in drafting_words(sentence)}
        missing = sorted(content - self.vocab - extra)
        surface = {stem(w): w for w in WORD.findall(sentence)}
        problems = [surface.get(w, w) for w in missing]
        problems += sorted({r for r in roles if r not in self.roles and not r.startswith("@")})
        if "both payslips" in self.raw and re.search(r"\btwo payslips\b", lower):
            numbers.discard("2")
        problems += sorted(numbers - self.numbers)
        if problems:
            return problems
        # A date, party or shared amount alone cannot justify a reversal of
        # payment status. Keep these verbs even when the content set is empty.
        positive = re.search(r"\b(?:paid|payment (?:was |has been )?(?:made|received)|repaid)\b", lower)
        denied = re.search(r"\b(?:no|never|neither|not|nothing|nor)\b", lower)
        if positive and not denied and self.negative_payment and not self.positive_payment:
            return ["payment status"]
        if self.positive_payment and not self.negative_payment and re.search(
            r"\b(?:no payment (?:was |has been )?(?:received|made)|(?:has not|never|not) paid|did not pay)\b", lower
        ):
            return ["payment status"]
        # Guards apply against the facts sentences this claim relies on.
        # Prefer the closest supporting sentence. An unrelated negative elsewhere
        # in the file cannot negate a more specific affirmative statement.
        matched = content & self.vocab
        overlap = max((len(matched & s[0]) for s in self.sentences), default=0)
        related = [s for s in self.polarity_clauses if overlap and len(matched & s[0]) == overlap
                   and overlap * 2 >= len(matched)]
        wanted = [r for r in dict.fromkeys(roles) if r in self.roles]
        for i, first in enumerate(wanted):
            for second in wanted[i + 1:]:
                same = any(_in_order([first, second], s[1]) for s in self.sentences)
                swapped = any(_in_order([second, first], s[1]) for s in self.sentences)
                if swapped and not same:
                    return [f"{first.lstrip('@')} and {second.lstrip('@')} in reverse order"]
        if related and not any(negated == s[2] for s in related):
            # Do not import negation from an adjacent fact into a request,
            # undertaking, caption or inference supported by separate evidence.
            if not re.search(r"\b(?:never|not|didn['’]t|cannot|hasn['’]t)\b", lower):
                if re.match(r"^(?:i (?:ask|offer|am willing|undertake)|please release)\b", lower) and re.search(
                    r"\b(?:execute|provide|accept|furnish|sign|on)\b.{0,30}\b(?:bond|surety)\b", lower
                ):
                    return []
                if DIRECTIVE.match(lower) or re.match(r"^i, .{1,80}, (?:will|propose to) verify\b", lower):
                    return []
                if re.fullmatch(r"[\w ,.-]+(?:proposed (?:application|filing)|counsel review only) on "+DATE, lower):
                    return []
                if " and no " in lower and all(
                    not self.gaps(part) for part in re.split(r"\s+and (?=no )", sentence, flags=re.I)
                ):
                    return []
                if "unpaid" in lower and (self.negative_payment or "outstanding" in self.raw):
                    return []
                if re.search(r"\b(?:credited|payment .{0,40}was made)\b", lower) and self.positive_payment:
                    return []
                if "neither" in lower and "nor" in lower and "not reply" in self.raw and self.negative_payment:
                    return []
            return ["negation"]
        return []


def _in_order(wanted, roles):
    it = iter(roles)
    return all(any(r == w for r in it) for w in wanted)
