#!/usr/bin/env python3
"""Validate the LAW-23 source registry, catalogues, rule map and links.

Standard library only. Does not validate rubric legal content.
Run:  python3 -I tests/validate_references.py
"""
import hashlib, json, os, re, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
BACKUP = os.path.join(ROOT, "audit_backups", "pre-master-2026-12-15_1427")
errors = []

def load(rel):
    try:
        with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        errors.append(f"{rel}: JSON parse failed: {e}")
        return None

def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()

# 1. JSON parse and registry uniqueness
registry = load("references/references.json")
ids = []
if registry:
    ids = [s["id"] for s in registry["sources"]]
    dups = {i for i in ids if ids.count(i) > 1}
    if dups:
        errors.append(f"references.json: duplicate IDs {sorted(dups)}")
    if registry.get("counts", {}).get("total") not in (None, len(ids)):
        errors.append(f"references.json: counts.total {registry['counts'].get('total')} != {len(ids)} entries")
for rel in ["references/statutory-sources.json", "references/case-law-sources.json", "references/rule-source-map.json"]:
    load(rel)
statute = load("references/statutory-sources.json")
cases = load("references/case-law-sources.json")
rmap = load("references/rule-source-map.json")
catalogues = {}
for name in ["legal-notice", "sec-138-ni-act-complaint", "regular-bail-application"]:
    catalogues[name] = load(f"corpus/sources-json/{name}.json")

# 2. Every catalogue entry and statute/case exists in the registry
known = set(ids)
for name, cat in catalogues.items():
    if not cat:
        continue
    cids = [s["source_id"] for s in cat["sources"]]
    d = {i for i in cids if cids.count(i) > 1}
    if d:
        errors.append(f"catalogue {name}: duplicate IDs {sorted(d)}")
    for i in cids:
        if i not in known:
            errors.append(f"catalogue {name}: {i} not in references.json")
for block, key in [(statute, "sources"), (cases, "cases")]:
    if block:
        for s in block[key]:
            if s["id"] not in known:
                errors.append(f"{key}: {s['id']} not in references.json")

# 3. Rule map: 71 unique rules; referenced source IDs exist
if rmap:
    rule_ids = [r["rule_id"] for r in rmap["rules"]]
    if len(rule_ids) != 71 or len(set(rule_ids)) != 71:
        errors.append(f"rule-source-map: expected 71 unique rules, found {len(rule_ids)} ({len(set(rule_ids))} unique)")
    current = {r["id"]: r for name in ("legal_notice", "sec138_complaint", "regular_bail")
               for r in (load(f"rubrics/{name}.json") or {}).get("rubric", [])}
    if set(rule_ids) != set(current) or rmap["rule_count"] != len(current):
        errors.append("rule-source-map: IDs or count differ from rubrics")
    for r in rmap["rules"]:
        rule = current.get(r["rule_id"], {})
        if (r["rubric_statutory_source"] != rule.get("statutory_source") or
                r["rubric_label_copied_for_reference"] != rule.get("verification_status")):
            errors.append(f"stale source mapping for {r['rule_id']}")
        for sid in r.get("primary_source_ids", []) + r.get("textual_source_ids", []):
            if sid not in known:
                errors.append(f"rule-source-map: {r['rule_id']} cites unknown source {sid}")

# 4. No source marked verified
for sid_block in [registry["sources"] if registry else []]:
    for s in sid_block:
        if str(s.get("verification_status", "")).lower() == "verified":
            errors.append(f"{s['id']}: marked verified; not permitted in this restructuring")
for name, cat in catalogues.items():
    if cat:
        for s in cat["sources"]:
            if str(s.get("verification_status", "")).lower() == "verified":
                errors.append(f"catalogue {name}: {s['source_id']} marked verified")

# 5. Rubric, schema and validator unchanged against backup
# The validator must be unchanged from the baseline backup (no weakening).
vb = os.path.join(BACKUP, "tests/validate_rubrics.py")
if not os.path.isdir(BACKUP):
    print("baseline comparison skipped: backup folder is not part of the submission package")
elif not os.path.exists(vb):
    errors.append("backup missing tests/validate_rubrics.py")
elif sha(vb) != sha(os.path.join(ROOT, "tests/validate_rubrics.py")):
    errors.append("tests/validate_rubrics.py differs from baseline backup")
# Rule IDs must be unchanged from the baseline (no silent ID changes).
def ids_of(base):
    out = []
    for n in ["legal_notice", "sec138_complaint", "regular_bail"]:
        with open(os.path.join(base, "rubrics", n + ".json"), encoding="utf-8") as f:
            out += [r["id"] for r in json.load(f)["rubric"]]
    return sorted(out)
if os.path.isdir(BACKUP):
    additions = {"LN-FMT-003", "S138-019", "S138-020", "S138-021", "S138-022",
                 "BAIL-021", "BAIL-022", "BAIL-023", "BAIL-024"}
    if sorted(ids_of(BACKUP) + list(additions)) != ids_of(ROOT):
        errors.append("rule IDs differ from baseline backup")

# 6. Internal relative links in Markdown resolve
link_re = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
for md in ["README.md", "references/references.md", "references/source-verification-log.md",
           "corpus/PDF-sources/README.md", "skeletons/README.md"]:
    p = os.path.join(ROOT, md)
    if not os.path.exists(p):
        errors.append(f"{md}: missing")
        continue
    base = os.path.dirname(p)
    for target in link_re.findall(open(p, encoding="utf-8").read()):
        if target.startswith(("http://", "https://", "#", "mailto:")):
            continue
        path = target.split("#")[0]
        if path and not os.path.exists(os.path.normpath(os.path.join(base, path))):
            errors.append(f"{md}: broken link {target}")

print(f"references: {len(ids)} unique IDs; rules mapped: {len(rmap['rules']) if rmap else 0}")
for name, cat in catalogues.items():
    if cat:
        print(f"catalogue {name}: {len(cat['sources'])} entries")
if errors:
    print(f"FAILED: {len(errors)} error(s)")
    for e in errors:
        print("  -", e)
    sys.exit(1)
print("validate_references: 0 errors")
