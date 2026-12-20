"""Reusable checks for the skeleton integration layer.

Each function returns a list of error strings (empty list = pass).
Section checks use the index stored inside the mapping file, so they do not
need the skeleton snapshot. Path and checksum checks need the snapshot, which
is excluded from the submission package (licence unknown).
"""
import hashlib
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SNAPSHOT = "integration/skeleton-snapshot"


def template_root(root=ROOT):
    """Override the excluded snapshot with a pinned upstream checkout."""
    return Path(os.environ.get("DEVA_DRAFTING_ROOT") or root / SNAPSHOT)


def snapshot_present(root=ROOT):
    # Skip only a deliberately excluded snapshot. Invalid checkouts must fail.
    return bool(os.environ.get("DEVA_DRAFTING_ROOT")) or any(
        (root / SNAPSHOT / "skeletons").rglob("*.json")
    )


def template_path(path, root=ROOT):
    return template_root(root) / Path(path).relative_to(SNAPSHOT)


def check_rule_ids(mapping, rule_ids):
    errs, seen = [], {}
    for m in mapping["mappings"]:
        if m["rule_id"] not in rule_ids:
            errs.append(f"unknown rule id in mapping: {m['rule_id']}")
        seen[m["rule_id"]] = seen.get(m["rule_id"], 0) + 1
    for rid, n in seen.items():
        if n > 1:
            errs.append(f"duplicate mapping for {rid} ({n} entries)")
    missing = sorted(set(rule_ids) - set(seen))
    if missing:
        errs.append(f"rules without any mapping: {missing}")
    return errs


def check_paths_exist(mapping, root=ROOT):
    """Needs the snapshot. Returns errors for missing files."""
    errs = []
    for m in mapping["mappings"]:
        for p in m["skeleton_files"]:
            if not template_path(p, root).is_file():
                errs.append(f"{m['rule_id']}: skeleton path missing: {p}")
    return errs


def check_sections_exist(mapping, index):
    errs = []
    for m in mapping["mappings"]:
        for c in m["covered_sections"]:
            if c not in index:
                errs.append(f"{m['rule_id']}: covered section not in skeleton index: {c}")
    return errs


def check_required_sections(mapping, index):
    covered = {c for m in mapping["mappings"] for c in m["covered_sections"]}
    excepted = {e["section"] for e in mapping["required_section_exceptions"]}
    errs = []
    for sec, required in index.items():
        if required and sec not in covered and sec not in excepted:
            errs.append(f"required section neither covered nor excepted: {sec}")
    for sec in excepted:
        if sec in covered:
            errs.append(f"section listed as exception but also covered: {sec}")
        if sec not in index:
            errs.append(f"exception refers to unknown section: {sec}")
    return errs


def check_critical_mapped(mapping, rubric_rules):
    mapped = {m["rule_id"] for m in mapping["mappings"]}
    return [f"critical rule not mapped: {r['id']}" for r in rubric_rules
            if r["severity"] == "critical" and r["id"] not in mapped]


def check_assertions(mapping, rule_ids, rubric_levels):
    errs = []
    for a in mapping["skeleton_assertions"]:
        for rid in a["related_rule_ids"]:
            if rid not in rule_ids:
                errs.append(f"{a['id']}: unknown related rule {rid}")
        if a["classification"] == "unsupported_mandatory":
            if a["related_rule_ids"]:
                errs.append(f"{a['id']}: unsupported assertion must not cite a rule")
            if not a["human_review_required"]:
                errs.append(f"{a['id']}: unsupported assertion needs human review")
        if a["classification"] == "conflicts_with_conditional_rule":
            for rid in a["related_rule_ids"]:
                if rubric_levels.get(rid) == "mandatory":
                    errs.append(f"{a['id']}: marked conflicts_with_conditional_rule but {rid} is mandatory")
    return errs


def check_conflicts_flagged(mapping):
    errs = []
    for m in mapping["mappings"]:
        if m["compatibility_status"] == "conflict_mandatory_vs_conditional":
            if not m["human_review_required"]:
                errs.append(f"{m['rule_id']}: conflict without human review flag")
            if not m["required_upstream_change"]:
                errs.append(f"{m['rule_id']}: conflict without a requested upstream change")
    return errs


def check_status_separation(mapping):
    """Local work and pending upstream changes must be labelled separately."""
    errs = []
    for m in mapping["mappings"]:
        if m.get("local_status") != "completed_local_mapping":
            errs.append(f"{m['rule_id']}: local_status missing")
        expected = "pending_upstream_change" if m.get("required_upstream_change") else "no_upstream_change_requested"
        if m.get("upstream_status") != expected:
            errs.append(f"{m['rule_id']}: upstream_status should be {expected}")
    return errs


def check_manifest_structure(root=ROOT):
    man = json.loads((root / SNAPSHOT / "MANIFEST.json").read_text(encoding="utf-8"))
    errs = []
    if len(man["files"]) != 11:
        errs.append(f"manifest lists {len(man['files'])} files, expected 11")
    if not man.get("commit_sha") or len(man["commit_sha"]) != 40:
        errs.append("manifest lacks a full commit SHA")
    for f in man["files"]:
        if not f.get("sha256") or len(f["sha256"]) != 64:
            errs.append(f"manifest entry lacks sha256: {f.get('path')}")
    return errs


def check_manifest_checksums(root=ROOT):
    """Needs the snapshot files."""
    errs = []
    man = json.loads((root / SNAPSHOT / "MANIFEST.json").read_text(encoding="utf-8"))
    for f in man["files"]:
        p = template_path(f["path"], root)
        if not p.is_file():
            errs.append(f"manifest file missing: {f['path']}")
            continue
        if hashlib.sha256(p.read_bytes()).hexdigest() != f["sha256"]:
            errs.append(f"checksum mismatch: {f['path']}")
    return errs
