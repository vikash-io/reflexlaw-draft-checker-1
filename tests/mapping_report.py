"""Compute the LAW-23 report from the mapping without needing the upstream files."""
from collections import Counter
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAPPING = ROOT / "integration/skeleton-rule-mapping.json"
REPORT = ROOT / "integration/SKELETON_COMPATIBILITY_REPORT.md"
LABELS = {
    "compatible": "Compatible",
    "partial": "Partial",
    "conflict_mandatory_vs_conditional": "Applicability conflict",
    "missing_rule_coverage_in_skeleton": "Missing coverage",
    "missing_variant": "Missing variant",
}


def summary(data):
    rows = data["mappings"]
    required = {s for s, flag in data["skeleton_sections_index"]["sections"].items() if flag}
    covered = {s for r in rows for s in r["covered_sections"]}
    filings = {s for r in rows for s in r.get("covered_filings", [])}
    return {
        "rules_mapped": len(rows),
        "compatibility_counts": dict(Counter(r["compatibility_status"] for r in rows)),
        "observed_coverage_counts": dict(Counter(r["observed_coverage"] for r in rows)),
        "required_sections_total": len(required),
        "required_sections_covered": len(required & covered),
        "required_sections_exceptions": len(required - covered),
        "accompanying_filings_indexed": len(data["accompanying_filings_index"]),
        "distinct_filings_linked": len(filings),
        "skeleton_assertions": len(data["skeleton_assertions"]),
        "upstream_changes_requested": sum(bool(r["required_upstream_change"]) for r in rows),
    }


def render(data):
    s = summary(data)
    sha = data["skeleton_commit_sha"]
    rows = data["mappings"]
    lines = [
        "# LAW-23 template compatibility",
        "",
        f"[Upstream revision {sha[:7]}](https://github.com/DEVA266/drafting-documents/tree/{sha}) · "
        "[Mapping](skeleton-rule-mapping.json) · [Rubric review](../reports/LAW23_REVIEW.md)",
        "",
        "Each rule gets one compatibility rating. A partial match needs more information. "
        "An applicability conflict means the template imposes a broader requirement than the rule. "
        "These ratings describe template prompts. They do not measure the accuracy of generated drafts.",
        "",
        "| Document | Rules | " + " | ".join(LABELS.values()) + " |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for key, name in [("legal_notice", "Notice"), ("sec138_complaint", "Complaint"),
                      ("regular_bail", "Bail"), (None, "Total")]:
        counts = Counter(r["compatibility_status"] for r in rows
                         if key is None or r["document_type"] == key)
        values = [sum(counts.values())] + [counts[k] for k in LABELS]
        lines.append(f"| {name} | " + " | ".join(map(str, values)) + " |")
    lines += [
        "",
        f"Rules overlap {s['required_sections_covered']} of {s['required_sections_total']} required "
        "ordered sections. The greeting and office-copy statement receive unscored review. "
        f"Separate links refer to {s['distinct_filings_linked']} of {s['accompanying_filings_indexed']} "
        "accompanying filings. Filings are excluded from the ordered-section calculation.",
        "",
        "## Notice periods",
        "",
        "| Variant | Template wording | Days |",
        "| --- | --- | ---: |",
    ]
    periods = next(r["periods_by_variant"] for r in rows if r["rule_id"] == "LN-GEN-006")
    for name, item in periods.items():
        lines.append(f"| {name.replace('_', ' ')} | {item['kind'].replace('_', ' ')} | "
                     f"{item.get('days', '—')} |")
    lines += ["", "## Rule review", "",
              "| Rule | Assessment | Evidence |", "| --- | --- | --- |"]
    for row in rows:
        label = LABELS[row["compatibility_status"]]
        lines.append(f"| {row['rule_id']} | {label} | {row['evidence']} |")
    lines += ["", "## Proposed upstream changes", "",
              f"These {s['upstream_changes_requested']} suggestions are local review notes. "
              "No changes were sent to the template owner.", ""]
    for row in rows:
        if row["required_upstream_change"]:
            lines.append(f"- **{row['rule_id']}** — {row['required_upstream_change']}")
    lines += ["", "## Reproduction", "",
              "Run `python tests/mapping_report.py` to refresh the summary and this report. "
              "For the wording checks, supply the pinned template checkout through "
              "`DEVA_DRAFTING_ROOT` or use the local snapshot described in the "
              "[manifest](skeleton-snapshot/MANIFEST.json). Run "
              "`python -m unittest discover -s tests -p 'test_mapping_wording.py' -v`. "
              "Tests requiring upstream content skip when both sources are absent."]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    data = json.loads(MAPPING.read_bytes())
    data["summary"] = summary(data)
    MAPPING.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    REPORT.write_text(render(data), encoding="utf-8")
