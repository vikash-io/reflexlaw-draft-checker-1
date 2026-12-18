"""English whole-rupee amounts with Indian and international scale words."""

import re
from decimal import Decimal

UNITS = {
    name: i
    for i, name in enumerate(
        "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
    )
}
TENS = dict(
    zip(
        "twenty thirty forty fifty sixty seventy eighty ninety".split(),
        range(20, 100, 10),
    )
)
SCALES = {
    "thousand": 1000,
    "lakh": 100000,
    "lac": 100000,
    "million": 1000000,
    "crore": 10000000,
}
NUM_WORD = (
    "(?:" + "|".join([*UNITS, *TENS, "hundred", *(key + "s?" for key in SCALES)]) + ")"
)
PHRASE = rf"{NUM_WORD}(?:[ -]+(?:and +)?{NUM_WORD}){{0,20}}\b"
WRITTEN = re.compile(
    rf"\b(?:rupees?|INR|Rs\.?)\s+(?P<after>{PHRASE})|(?P<before>\b{PHRASE})\s+rupees?\b",
    re.IGNORECASE,
)


def number(phrase):
    total = group = 0
    previous = None
    scale_limit = float("inf")
    for word in re.split(r"[ -]+", phrase.lower()):
        if word == "and":
            continue
        if word in UNITS:
            if previous == "unit" or (previous == "ten" and UNITS[word] >= 10):
                return None
            group += UNITS[word]
            previous = "unit"
        elif word in TENS:
            if previous in ("unit", "ten"):
                return None
            group += TENS[word]
            previous = "ten"
        elif word == "hundred":
            if not 1 <= group <= 9:
                return None
            group *= 100
            previous = "hundred"
        else:
            scale = SCALES[word.rstrip("s")]
            if scale >= scale_limit or not group:
                return None
            total += group * scale
            scale_limit = scale
            group = 0
            previous = "scale"
    return total + group


def written_amounts(text):
    # A parenthesised expansion inherits the adjoining numeric currency.
    for pair in re.finditer(
        rf"(?:₹|INR\b|Rs\.?|rupees)\s*[\d,]+(?:\.\d+)?(?:/-)?\s*\(\s*({PHRASE})(?:\s+only)?\s*\)",
        text,
        re.IGNORECASE,
    ):
        value = number(pair[1])
        if value is not None:
            yield Decimal(value), pair.span(1)
    for m in WRITTEN.finditer(text):
        value = number(m["after"] or m["before"])
        if value is None or re.match(
            r"\s+(?:and\s+)?\w+\s+paise", text[m.end() :], re.IGNORECASE
        ):
            continue
        yield Decimal(value), m.span()
