"""Apply the LAW-23 rules, preserve evidence and score each rule once."""

import json
import re
from bisect import bisect_right
from pathlib import Path

from .citations import check_citations
from .evidence import compare
from .rules import RULES

WEIGHTS = {"critical": 3, "major": 2, "minor": 1}
LINKS = {
    "legal_notice": {
        "default": "LN-GEN-002",
        "citation": "LN-GEN-004",
        "name": "LN-GEN-001",
        "money": "LN-PAY-002",
        "notice": "LN-NI-001",
        "cheque_id": "LN-NI-001",
        "memo": "LN-NI-001",
        "service": "LN-SERVICE-001",
        "date": "LN-GEN-007",
    },
    "sec138_complaint": {
        "default": "S138-003",
        "citation": "S138-008",
        "name": "S138-001",
        "money": "S138-002",
        "cheque_id": "S138-002",
        "cheque": "S138-002",
        "memo": "S138-009",
        "bank_info": "S138-005",
        "notice": "S138-005",
        "service": "S138-006",
        "filing": "S138-007",
        "presentation": "S138-004",
    },
    "regular_bail": {
        "default": "BAIL-004",
        "citation": "BAIL-003",
        "name": "BAIL-002",
        "money": "BAIL-011",
        "fir_id": "BAIL-001",
        "case_id": "BAIL-001",
        "arrest": "BAIL-008",
        "custody": "BAIL-008",
    },
}


def data(folder, name):
    root = Path(__file__).resolve().parent
    path = root / ("sources" if folder == "references" else folder) / name
    if not path.exists():
        path = root.parent / folder / name
    return json.loads(path.read_text(encoding="utf8"))


class Report:
    def __init__(self, kind, text, locations):
        self.doc_type, self.text, self.locations = kind, text, locations
        self.lines = [0] + [m.end() for m in re.finditer("\n", text)]
        self.doc = data("rubrics", kind + ".json")
        self.rules = {r["id"]: r for r in self.doc["rubric"]}
        self.results, self.findings, self.citations = {}, [], []

    def link(self, key):
        if key in {
            "complainant",
            "accused",
            "drawer",
            "payee",
            "applicant",
            "petitioner",
            "to",
            "from",
            "sender",
            "recipient",
            "client",
            "respondent",
        }:
            key = "name"
        if (
            self.doc_type == "legal_notice"
            and key in {"amount", "cheque amount"}
            and re.search(
                r"section\s*138|negotiable instruments", self.text, re.IGNORECASE
            )
        ):
            return "LN-NI-001"
        if key in {
            "principal",
            "paid",
            "balance",
            "amount",
            "loan amount",
            "cheque amount",
        }:
            key = "money"
        mapping = LINKS[self.doc_type]
        return mapping.get(key, mapping["default"])

    def id_for(self, rid):
        return rid if rid in self.rules else self.link("notice")

    def span(self, bounds):
        start, end = bounds
        line = bisect_right(self.lines, start)
        return {
            "start": start,
            "end": end,
            "text": self.text[start:end],
            "line": line,
            "location": self.locations[line - 1] if self.locations else f"line {line}",
        }

    def flag(
        self,
        rid,
        kind,
        bounds,
        message,
        category="consistency",
        review=False,
        related=None,
    ):
        rule = self.rules[rid]
        item = {
            "rubric_id": rid,
            "severity": rule["severity"],
            "category": category,
            "kind": kind,
            "message": message,
            "span": self.span(bounds),
            "review_only": review,
        }
        if related:
            item["related_span"] = self.span(related)
        if kind == "missing":
            item["span"]["role"] = "insertion_anchor"
        self.findings.append(item)

    def completeness(self):
        for rid, rule in self.rules.items():
            scope, *patterns = RULES[rid]
            active = scope is None or re.search(
                scope, self.text, re.IGNORECASE | re.MULTILINE
            )
            if rid == "LN-NI-001" and not re.search(
                r"cheque|\b138\b", self.text, re.IGNORECASE
            ):
                active = False
            if rid == "S138-017" and not re.search(
                "affidavit", self.text, re.IGNORECASE
            ):
                active = False
            matches = [
                re.search(p, self.text, re.IGNORECASE | re.MULTILINE) for p in patterns
            ]
            hits = [m for m in matches if m]
            state = "present" if all(matches) else "missing"
            if not active:
                state = "applicability_unknown"
            if rid.startswith("LN-PAY") and re.search(
                r"section\s*138|negotiable instruments", self.text, re.IGNORECASE
            ):
                state = "not_applicable"
            self.results[rid] = {
                "rubric_id": rid,
                "severity": rule["severity"],
                "status": state,
                "requirement": rule["requirement_level"],
                "description": rule["description"],
                "applies_when": rule["applies_when"],
                "evidence": [self.span(m.span()) for m in hits],
            }
            if state == "missing":
                end = len(self.text.rstrip())
                self.flag(
                    rid,
                    "missing",
                    (end, end),
                    rule["description"],
                    category="completeness",
                    review=rule["requirement_level"] == "conditional",
                )
        # Only order explicit section headings. Narrative mentions need not be in template order.
        previous = None
        for section in self.doc["ordered_sections"]:
            name = section["section"]
            heading = {
                "cause_title": r"in the court|cause title",
                "execution": r"signature|signed by",
                "authentication": r"signature|signed by",
                "legal_basis": r"legal basis|legal position",
                "nonpayment": r"non.payment",
            }.get(name, name.replace("_", " "))
            match = re.search(
                r"^[ \t]*(?:" + heading + r")\b(?=\s*[:.\-]|\s*$| of\b)",
                self.text,
                re.IGNORECASE | re.MULTILINE,
            )
            if not match:
                continue
            if previous and match.start() < previous.start():
                self.flag(
                    section["rule_id"],
                    "section_order",
                    match.span(),
                    f"Template places {name} after {previous[0].strip()}. Confirm local format.",
                    category="completeness",
                    review=True,
                    related=previous.span(),
                )
            else:
                previous = match

    def finish(self, has_facts, warnings):
        pending = {f["rubric_id"] for f in self.findings if f["review_only"]}
        failures = {f["rubric_id"] for f in self.findings if not f["review_only"]}
        base = {
            k
            for k, v in self.results.items()
            if v["status"] in {"missing", "present"}
            and v["requirement"] != "conditional"
        }
        eligible = base | failures | pending
        total = lost = 0
        for rid, row in self.results.items():
            row["scored"] = rid in eligible
            row["review_required"] = (
                rid in pending
                or rid in failures
                or row["requirement"] == "conditional"
                or row["status"] == "applicability_unknown"
            )
            row["deduction"] = (
                WEIGHTS[row["severity"]]
                if rid in failures
                else (WEIGHTS[row["severity"]] / 2 if rid in pending else 0)
            )
            if row["scored"]:
                # A newly triggered review must never improve a weak score.
                row["possible"] = (
                    WEIGHTS[row["severity"]]
                    if rid in base or rid in failures
                    else row["deduction"]
                )
                total += row["possible"]
                lost += row["deduction"]
        # Partial extraction is an explicit uncertainty, never a clean pass.
        if warnings:
            total += 0.5
            lost += 0.5
        return {
            "review_required": bool(
                warnings
                or self.findings
                or any(row["review_required"] for row in self.results.values())
            ),
            "ingestion_warnings": warnings,
            "partial_extraction": bool(warnings),
            "document_type": self.doc_type,
            "rubric_version": self.doc["version"],
            "overall_score": round(100 * (total - lost) / total, 2) if total else None,
            "scoring": {
                "extraction_deduction": 0.5 if warnings else 0,
                "review_weight_fraction": 0.5,
                "possible": total,
                "deducted": lost,
                "weights": WEIGHTS,
                "scored_rules": len(eligible),
                "total_rules": len(self.rules),
            },
            "interpretation": "Heuristic screening score. Review applicability, source support and legal effect.",
            "fidelity": "checked" if has_facts else "skipped_no_facts",
            "rules": list(self.results.values()),
            "citations": self.citations,
            "findings": self.findings,
        }


def evaluate(kind, text, facts=None, locations=None, warnings=None):
    report = Report(kind, text, locations)
    report.completeness()
    check_citations(report, data("references", "statutory-sources.json")["sources"])
    compare(report, facts)
    return report.finish(facts is not None, warnings or [])
