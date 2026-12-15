"""Validate every rubric against the schema, plus checks JSON Schema cannot express.

Run from anywhere: python3 tests/validate_rubrics.py   (needs: pip install jsonschema)
"""
import json
import re
import sys
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parent.parent
RULE_ID = re.compile(r"\b(?:S138|BAIL|LN-[A-Z]+)-\d{3}\b")


def main():
    schema = json.loads((ROOT / "schemas/rubric.schema.json").read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema)
    errors, owner, docs = [], {}, {}

    files = sorted((ROOT / "rubrics").glob("*.json"))
    if not files:
        errors.append("no rubric files found")
    for path in files:
        doc = docs[path.name] = json.loads(path.read_text(encoding="utf-8"))
        for e in validator.iter_errors(doc):
            errors.append(f"{path.name}: {e.json_path}: {e.message}")
        if doc.get("document_type") != path.stem:
            errors.append(f"{path.name}: document_type does not match the file name")
        for rule in doc.get("rubric", []):
            rid = rule.get("id")
            if rid in owner:
                errors.append(f"{path.name}: duplicate id {rid} (also in {owner[rid]})")
            owner[rid] = path.name
            if "notice_subtype" in rule and doc.get("document_type") != "legal_notice":
                errors.append(f"{path.name}: {rid}: notice_subtype is for legal_notice only")

    for name, doc in docs.items():
        for ref in sorted(set(RULE_ID.findall(json.dumps(doc))) - owner.keys()):
            errors.append(f"{name}: refers to unknown rule {ref}")

    for e in errors:
        print("ERROR", e)
    print(f"{len(docs)} files, {len(owner)} rules, {len(errors)} errors")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
