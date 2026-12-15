"""Write reports/verification-summary.json from the rubric files (counts are computed, not typed)."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILES = ["legal_notice", "sec138_complaint", "regular_bail"]
rules, per_file = [], {}
for name in FILES:
    doc = json.loads((ROOT / f"rubrics/{name}.json").read_text(encoding="utf-8"))
    per_file[name] = {"version": doc["version"], "rules": len(doc["rubric"])}
    rules += doc["rubric"]


def tally(key):
    out = {}
    for r in rules:
        out[r[key]] = out.get(r[key], 0) + 1
    return dict(sorted(out.items()))


summary = {
    "generated_by": "tests/make_summary.py",
    "total_rules": len(rules),
    "unique_rule_ids": len({r["id"] for r in rules}),
    "rubric_files": per_file,
    "verification_status_counts": tally("verification_status"),
    "requirement_level_counts": tally("requirement_level"),
    "severity_counts": tally("severity"),
}
(ROOT / "reports/verification-summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print(json.dumps(summary, indent=2))
