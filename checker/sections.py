"""Recognise rendered section titles and keep body evidence inside their bounds."""

from dataclasses import dataclass
import re

from .anchors import PARAGRAPH, TITLES
from .clauses import clauses

# A numbered paragraph in the templates has a title. A numbered sentence
# inside a list of grounds/conditions is ordinary body text.
NUMBER = re.compile(rf"(?:{PARAGRAPH}|(?:\d+|[ivx]+)[.)][ \t]+)", re.I)
TITLE = re.compile(
    r"(?P<grounds>(?:brief facts\s*(?:&|and)\s*)?grounds(?: for (?:regular )?bail)?)"
    r"|(?P<undertakings>(?:mandatory |statutory )?undertakings?(?:\s+(?:u/s|under section)\s+[\w(). ]+)?)"
    r"|(?P<demand>(?:specific |relief )?demand(?:s|ed)?)"
    r"|(?P<prayer>prayer|relief sought)|(?P<jurisdiction>(?:territorial )?jurisdiction)"
    r"|(?P<facts>facts)|(?P<legal_basis>legal (?:basis|position))", re.I
)
NUMBERED_TITLES = {
    key: re.compile(pattern, re.I) for key, pattern in TITLES.items()
}
BOUNDARY_TITLE = re.compile(
    r"(?:[\w /&().-]{1,60}:|(?:verification|signature|affidavit|place|date|signed by|"
    r"consequences|annexures?|enclosures?|background|limitation|prior bail|"
    r"consequences of non-compliance|prior bail history|bond and sureties|conclusion|costs|sign.off|signature & counsel block|"
    r"verification / supporting affidavit)\s*$)", re.I
)


@dataclass(frozen=True)
class Section:
    key: str
    heading: tuple[int, int]
    body: tuple[int, int]


def sections(text):
    """Yield original offsets, including inline content following a colon."""
    pending = None
    for line in re.finditer(r"(?m)^[ \t]*([^\s\r\n][^\r\n]*)", text):
        raw = line[1].rstrip()
        prefix = NUMBER.match(raw)
        title = raw[prefix.end():] if prefix else raw
        name, colon, suffix = title.partition(":")
        match = TITLE.fullmatch(name.strip())
        key = match.lastgroup if match else None
        if not key and prefix and not name.endswith((".", "!", "?")):
            key = next((k for k, rgx in NUMBERED_TITLES.items() if rgx.match(name)), None)
        if not key and re.fullmatch(
            r"(?:specific |statutory )?demand\s+(?:for|to|&|and)\s+[^.!?]{1,70}", name, re.I
        ):
            key = "demand"
        # Support compact headings such as "Grounds — No risk of flight."
        if not key:
            inline = TITLE.match(title)
            if inline and (sep := re.match(r"[ \t]*[–—-][ \t]*", title[inline.end():])):
                key = inline.lastgroup
                suffix = title[inline.end()+sep.end():]
                colon = True
        if not key and not (BOUNDARY_TITLE.match(title) or re.match(PARAGRAPH, raw, re.I)):
            continue
        if pending:
            prev, heading = pending
            yield Section(prev, heading, (heading[1], line.start()))
        end = line.start(1) + len(raw) - (len(suffix) if colon else 0)
        pending = (key, (line.start(1), end)) if key else None
    if pending:
        key, heading = pending
        yield Section(key, heading, (heading[1], len(text)))


# A rejection of the conditions as a whole overrides isolated promises.
REJECT_ALL = re.compile(
    r"\b(?:(?:refus\w*|declin\w*|unwilling|unable)\s+to|will\s+not|cannot)\s+"
    r"(?:comply\s+with|accept|observe|give|provide|abide\s+by)\s+"
    r"(?:(?:any|all|of|the|these|such|mandatory|statutory|bail|above)\s+){0,6}"
    r"(?:undertakings|conditions)\b", re.I
)
LIST_ITEM = re.compile(r"\s*(?:(?:\(?[a-z0-9]+[.)]|[-*•])\s*)?(?:to\s+)?", re.I)
ATTEND = re.compile(r"\b(?:attend|appear|attending|appearing|attendance|appearance|present\s+(?:himself|herself|themselves))\b", re.I)
INTERFERENCE = re.compile(r"\b(?:tamper\w*|influenc\w*|threat\w*|induc\w*|intimidat\w*|interfer\w*)\b", re.I)
REPEAT = re.compile(r"\b(?:similar\s+offen[cs]es?|offen[cs]e\s+similar|repeat\w*)\b", re.I)
REFUSAL = re.compile(
    r"\b(?:refus\w*|declin\w*|unwilling|unable|unprepared|reject\w*|fails? to undertake|"
    r"(?:will|shall|does|can|do)\s+not\s+(?:undertake|agree|promise|commit\s+to|"
    r"attend|appear|refrain|avoid|comply)|cannot\s+(?:undertake|attend|appear|comply)|"
    r"(?:won|doesn|can|shan)['’]t\s+(?:attend|appear|undertake|agree|comply)|"
    r"(?:not|never)\s+(?:to\s+)?(?:attend|appear)|no\s+undertaking)\b", re.I
)
PROHIBITION = re.compile(
    r"\b(?:not|never|no|avoid\w*|refrain\w*|abstain\w*|desist\w*|without|"
    r"won['’]t|shan['’]t)\b", re.I
)
PLEDGE = re.compile(r"\b(?:undertak\w*|will|shall|agrees?|promises?|bound|pledges?|commits?)\b", re.I)


def undertaking_evidence(text, blocks):
    """Keep the direction of each promise. Non-interference is affirmative compliance."""
    bodies = [b.body for b in blocks if b.key == "undertakings"]
    found = [None, None, None]
    for start, stop in bodies or [(0, len(text))]:
        for a, b in clauses(text[start:stop]):
            left, right = start+a, start+b
            statement = text[left:right]
            if re.search(
                r"\b(?:prosecution|prosecutor|respondent|police|state)\b.{0,40}"
                r"\b(?:alleges?|claims?|asserts?|argues?|states?|submits?|contends?)\b"
                r"|\b(?:denied|untrue|incorrect|false)\s+that\b", statement, re.I
            ):
                continue
            rejection = REJECT_ALL.search(text, left, right)
            if rejection:
                return found, rejection.span()
            for i, pattern in enumerate((ATTEND, INTERFERENCE, REPEAT)):
                for action in pattern.finditer(text, left, right):
                    prefix = text[max(left, action.start()-140):action.start()]
                    # Scope a refusal to its own obligation. "Not to tamper"
                    # or "not to commit a similar offence" is required language.
                    if REFUSAL.search(text, max(left, action.start()-140), action.end()):
                        start_of_statement = left + len(statement) - len(statement.lstrip())
                        return found, (start_of_statement, left + len(statement.rstrip()))
                    if i == 0:
                        valid = PLEDGE.search(prefix) or (bodies and LIST_ITEM.fullmatch(prefix))
                    else:
                        # Do not carry a negation across a new positive promise.
                        local = re.split(r"\b(?:will|shall|undertakes?|agrees?)\b", prefix, flags=re.I)[-1]
                        valid = PROHIBITION.search(local)
                        if not valid and re.search(r"\b(?:will|shall)\s+(?:commit\s+(?:a\s+)?)?$",
                                                   prefix, re.I):
                            return found, action.span()
                    if valid:
                        found[i] = action
    return found, None


def undertaking_signals(text):
    """A refusal overrides earlier positive cues, including a partial promise."""
    active = re.search(r"\b(?:undertak\w*|(?:seven|7) years)\b|\b480\s*\(3\)", text, re.I)
    if not active:
        return False, []
    hits, refusal = undertaking_evidence(text, sections(text))
    return True, [] if refusal else hits
