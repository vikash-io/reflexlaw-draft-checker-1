"""Apply the LAW-23 rules, preserve evidence and score each rule once."""

import json
import re
from bisect import bisect_right
from pathlib import Path

from .anchors import Anchors, PARAGRAPH
from .statutory import check_compensation, invalid_form
from .citations import check_citations
from .evidence import compare
from .prose import reflow
from .details import check_venue
from .rules import RULES
from . import body, complaint, compliance
from .particulars import bail_route
from .scope import cheque_demand
from .validation import EXECUTION, validate_content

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
        "accrual": "S138-007",
        "payment_expiry": "S138-007",
        "filing_deadline": "S138-007",
        "presentation": "S138-004",
    },
    "regular_bail": {
        "default": "BAIL-004",
        "citation": "BAIL-003",
        "name": "BAIL-002",
        "money": "BAIL-011",
        "fir_id": "BAIL-001",
        "fir": "BAIL-001",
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
    def __init__(self, kind, text, locations, facts=None):
        self.doc_type, self.text, self.locations = kind, text, locations
        self.prose = reflow(text, locations, facts)
        self.statutory_demand = kind == "legal_notice" and cheque_demand(text)
        self.lines = [0] + [m.end() for m in re.finditer("\n", text)]
        self.doc = data("rubrics", kind + ".json")
        self.rules = {r["id"]: r for r in self.doc["rubric"]}
        self.results, self.findings, self.citations = {}, [], []

    def link(self, key):
        if key == "place":
            return EXECUTION[self.doc_type]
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
            self.statutory_demand
            and key in {"amount", "cheque amount", "balance", "paid", "principal"}
        ):
            return "LN-NI-001"
        if key in {
            "principal",
            "paid",
            "balance",
            "amount",
            "loan amount",
            "paid_total",
            "shortfall",
            "unit_price",
            "monthly_pay",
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
        anchors = Anchors(self.doc["ordered_sections"], self.text)
        content = body.body_text(self.text)
        for rid, rule in self.rules.items():
            source = content if rid in body.BODY_RULE_IDS else self.text
            detector = RULES[rid]
            if callable(detector):
                active, matches = detector(source)
            else:
                scope, *patterns = detector
                active = scope is None or re.search(
                    scope, self.text, re.IGNORECASE | re.MULTILINE
                )
                matches = [
                    re.search(p, source, re.IGNORECASE | re.MULTILINE)
                    for p in patterns
                ]
            missing_fields = []
            if isinstance(matches, dict):
                missing_fields = [field for field, match in matches.items() if not match]
                matches = list(matches.values())
            if rid == "LN-NI-001" and not re.search(
                r"cheque|\b138\b", self.text, re.IGNORECASE
            ):
                active = False
            if rid == "S138-017" and not re.search(
                "affidavit", self.text, re.IGNORECASE
            ):
                active = False
            hits = [m for m in matches if m]
            state = "present" if matches and all(matches) else "missing"
            if not active:
                state = "applicability_unknown"
            if rid.startswith("LN-PAY") and self.statutory_demand:
                state = "not_applicable"
            self.results[rid] = {
                "rubric_id": rid,
                "severity": rule["severity"],
                "presence": "present" if matches and all(matches) else "missing",
                "statutory_source": rule.get("statutory_source"),
                "status": state,
                "requirement": rule["requirement_level"],
                "description": rule["description"],
                "applies_when": rule["applies_when"],
                "evidence": [self.span(m.span()) for m in hits],
            }
            if missing_fields:
                self.results[rid]["missing_fields"] = missing_fields
            if state == "missing":
                form = invalid_form(self.text) if rid == "LN-CTX-002" else None
                if form:
                    self.flag(
                        rid, "invalid_demand_form", form.span(),
                        "Check Rule 5. Use Form 3 or an invoice with a Form 4 notice.",
                        category="completeness",
                    )
                    continue
                offset, side, section, context = anchors.locate(rid)
                self.flag(
                    rid,
                    "missing",
                    (offset, offset),
                    rule["description"] + (" Missing " + ", ".join(missing_fields) + "." if missing_fields else ""),
                    category="completeness",
                    review=rule["requirement_level"] == "conditional",
                    related=context,
                )
                self.findings[-1]["span"].update(placement=side, relative_to=section)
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
                rf"^[ \t]*(?:{PARAGRAPH}|(?:\d+|[ivx]+)[.)][ \t]+)?"
                + r"(?:" + heading + r")\b(?=[ \t]*[:.–—\-]|[ \t]*$| of\b)",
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
        # Treat unknown applicability as unassessed weight. It earns no
        # credit and is reported separately from actual deductions.
        unknown = []
        excluded = []
        total = lost = unresolved = 0
        for rid, row in self.results.items():
            weight = WEIGHTS[row["severity"]]
            # Preserve the binary content check even for a rule whose legal
            # applicability needs a person. Reconcile section/denial overrides.
            if row["status"] in {"present", "missing"}:
                row["presence"] = row["status"]
            issue = rid in failures or rid in pending
            row["scored"] = issue or row["status"] in {"present", "missing"}
            row["review_required"] = (
                issue
                or row["status"] == "applicability_unknown"
                or (row["requirement"] == "conditional" and row["scored"])
            )
            row["deduction"] = (
                weight
                if rid in failures or (row["scored"] and row["status"] != "present")
                else (weight / 2 if rid in pending else 0)
            )
            row["outcome"] = (
                "failed" if rid in failures else
                "review" if rid in pending else
                row["status"]
            )
            if not row["scored"]:
                if row["status"] == "not_applicable":
                    excluded.append(rid)
                else:
                    unknown.append(rid)
                    unresolved += weight
                continue
            row["possible"] = weight
            total += weight
            lost += row["deduction"]
        assessed = total
        if warnings:
            total += 0.5
            lost += 0.5
        earned = total - lost
        count = len(self.rules) - len(excluded)
        scored = count - len(unknown)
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
            "overall_score": round(100 * earned / (total + unresolved), 2)
            if total + unresolved
            else None,
            "scoring": {
                "extraction_deduction": 0.5 if warnings else 0,
                "review_weight_fraction": 0.5,
                "possible": total,
                "deducted": lost,
                "weights": WEIGHTS,
                "scored_rules": scored,
                "automated_score": round(100 * earned / total, 2) if total else None,
                "coverage_percent": round(100 * scored / count, 2) if count else None,
                "weighted_coverage_percent": round(
                    100 * assessed / (assessed + unresolved), 2
                )
                if assessed + unresolved
                else None,
                "earned": earned,
                "overall_possible": total + unresolved,
                "unassessed_weight": unresolved,
                "unresolved_rule_ids": unknown,
                "excluded_rule_ids": excluded,
                "total_rules": len(self.rules),
            },
            "interpretation": "Overall score counts earned weight against all non-excluded rules. Unresolved weight is reported separately from errors. Check applicability and legal effect.",
            "fidelity": "checked" if has_facts else "skipped_no_facts",
            "completeness": {
                state: [rid for rid, row in self.results.items() if row["presence"] == state]
                for state in ("present", "missing")
            },
            "rules": list(self.results.values()),
            "citations": self.citations,
            "findings": self.findings,
        }


# Upstream skeleton identifiers. Reports and rule lookups stay canonical.
DOCUMENT_TYPES = {
    **{name: name for name in LINKS},
    "sec_138_ni_act_complaint": "sec138_complaint",
    "regular_bail_application": "regular_bail",
}


def evaluate(kind, text, facts=None, locations=None, warnings=None):
    report = Report(DOCUMENT_TYPES.get(kind, kind), text, locations, facts)
    report.completeness()
    validate_content(report)
    if report.doc_type == "sec138_complaint":
        complaint.check_order(report)
        complaint.check_notice_amount(report)
        check_venue(report)
    elif report.doc_type == "legal_notice":
        compliance.check_basis(report, facts)
    body.check_role(report)
    check_citations(report, data("references", "statutory-sources.json")["sources"])
    bail_route(report)
    check_compensation(report)
    compare(report, facts)
    return report.finish(facts is not None, warnings or [])
