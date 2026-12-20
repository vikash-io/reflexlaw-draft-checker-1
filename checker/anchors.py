"""Place omissions using the selected rubric's order, keeping actual text separate."""

import re


# Map optional checks onto their natural section when there is no separate
# template heading. These aliases never participate in the section-order score.
NEAR = {
    "LN-FMT-002": "compliance_period", "LN-GEN-009": "legal_basis",
    "LN-PAY-001": "facts", "LN-PAY-002": "facts", "LN-PAY-003": "legal_basis",
    "LN-PAY-004": "demand", "LN-NI-001": "demand", "LN-SERVICE-001": "date_and_dispatch",
    "LN-CTX-001": "demand", "LN-CTX-002": "demand", "LN-CTX-003": "legal_basis",
    "LN-CTX-004": "demand", "S138-009": "dishonour", "S138-010": "verification",
    "S138-012": "presentation", "S138-014": "prayer", "S138-015": "verification",
    "S138-017": "verification", "BAIL-006": "grounds", "BAIL-007": "grounds",
    "BAIL-008": "custody", "BAIL-011": "bond_and_sureties", "BAIL-014": "provision",
    "BAIL-015": "grounds", "BAIL-016": "provision", "BAIL-017": "grounds",
    "BAIL-018": "grounds", "BAIL-019": "custody", "BAIL-020": "grounds",
}
MARKERS = {
    "heading": r"legal notice",
    "date_and_dispatch": r"ref(?:erence)?\b|dispatch",
    "cause_title": r"in the court\b|cause title",
    "parties": r"parties|(?:from|to|sender|recipient|complainant|accused)(?=[ \t]*[:–-])",
    "case_details": r"case details|F\.?I\.?R\.?\b",
    "provision": r"provision|(?:regular )?bail application",
    "custody": r"custody|arrest date",
    "legal_basis": r"legal (?:basis|position)",
    "demand": r"demand|relief demanded",
    "nonpayment": r"non.payment|(?:the )?(?:drawer|accused) failed to pay",
    "limitation": r"limitation|filing date",
    "presentation": r"presented|presentation",
    "dishonour": r"dishonou?r|return memo",
    "prior_bail": r"prior bail|previous bail",
    "prayer": r"prayer|relief sought",
    "execution": r"place(?=[ \t]*[:–-])|signature|signed by|sd/-",
    "authentication": r"place(?=[ \t]*[:–-])|signature|signed by|sd/-",
    "verification": r"verification|affidavit",
}


# Numbered paragraph titles in the upstream skeletons. Only use these
# for placement, never as proof that an averment was actually made.
PARAGRAPH = r"paragraph\s+\d+\s*(?:[.:\-–—]|â€”)\s*"
TITLES = {
    "demand": r"[^\n]{0,55}\bdemand\b",
    "consequences": r"consequences\b",
    "nonpayment": r"failure to pay\b",
    "jurisdiction": r"territorial jurisdiction\b",
    "limitation": r"limitation\b",
    "grounds": r"[^\n]{0,40}\bgrounds for bail\b",
    "undertakings": r"(?:mandatory )?undertakings\b",
    "prior_bail": r"prior bail\b",
    "bond_and_sureties": r"[^\n]{0,40}\bbail bond\b",
}


class Anchors:
    def __init__(self, sections, text):
        self.text = text
        self.order = [s["section"] for s in sections]
        self.by_id = {s["rule_id"]: s["section"] for s in sections}
        self.found = {}
        for name in self.order:
            marker = MARKERS.get(name, name.replace("_", " "))
            if name in TITLES:
                marker = marker + "|" + PARAGRAPH + TITLES[name]
            match = re.search(
                r"^[ \t]*(?:\d+[.)][ \t]*)?(?:" + marker + r")(?!\w)[^\r\n]*",
                text, re.I | re.M,
            )
            if match:
                self.found[name] = match

    def locate(self, rid):
        name = self.by_id.get(rid, NEAR.get(rid))
        if name in self.found:
            line = self.found[name]
            return line.end(), "after", name, line.span()
        if name in self.order:
            for later in self.order[self.order.index(name) + 1:]:
                if later in self.found:
                    line = self.found[later]
                    return line.start(), "before", later, line.span()
        # No following template section. Avoid placing the omission inside
        # annexures. Include context even for an unstructured one-line draft.
        annex = re.search(r"(?im)^[ \t]*(?:annexures?|list of documents)\b[^\r\n]*", self.text)
        if annex:
            return annex.start(), "before", "annexures", annex.span()
        end = len(self.text.rstrip())
        return end, "after", "last_line", (self.text.rfind("\n", 0, end) + 1, end)
