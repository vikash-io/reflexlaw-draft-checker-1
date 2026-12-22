"""Resolve line wrapping without changing any extracted character offsets."""

import re

LABEL = re.compile(r"^\s*(?:[\w /.-]{1,40}:\s|[•●]|\d{1,3}[.)]\s|[A-Z][A-Z ]{3,}$)")
END = re.compile(r"""(?:[?!;:]|(?<!\bNo)(?<!\bRs)(?<!\bMr)(?<!\bMs)(?<!\bDr)\.)["'”)]?$""", re.I)


def phrases(facts):
    # Require context on both sides of the break in one source line. Do
    # not drop words or punctuation to obtain a match.
    result = set()
    for row in facts.splitlines():
        tokens = row.split()
        result.update(zip(tokens, tokens[1:], tokens[2:]))
    return result


def reflow(text, locations, facts=None):
    """A shared phrase can resolve a wrap. Length alone applies only to PDFs."""
    pdf = bool(locations and locations[0].startswith("page "))
    if not pdf and not facts:
        return text
    lines = text.split("\n")
    known = phrases(facts) if facts else set()
    result = [lines[0]]
    for i, line in enumerate(lines[1:], 1):
        prev = lines[i-1].rstrip()
        left, right = prev.split()[-2:], line.split()[:2]
        confirmed = (tuple(left + right[:1]) in known or tuple(left[-1:] + right) in known)
        continuation = (pdf and len(prev) >= 52 and not prev.isupper()
                        and not re.match(r"^(?:from|to|respondent|applicant|accused|complainant|court)\s*:", prev, re.I))
        same_block = not locations or (i < len(locations) and locations[i] == locations[i-1])
        wrap = (same_block
                and (confirmed or continuation) and line.strip() and not END.search(prev)
                and not re.match(r"^(?:F\.?I\.?R\.?\s+(?:No\.?|number)|Case No\.?)\s", line, re.I)
                and not LABEL.match(line))
        result.extend((" " if wrap else "\n", line))
    return "".join(result)
