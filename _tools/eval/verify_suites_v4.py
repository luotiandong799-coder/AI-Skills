#!/usr/bin/env python3
"""Strict anti-clone, KB-blind-spot provenance, and audit_suite verifier for suites_v4."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

EVAL_DIR = Path(__file__).resolve().parent
REPO_ROOT = EVAL_DIR.parent.parent
if str(EVAL_DIR) not in sys.path:
    sys.path.insert(0, str(EVAL_DIR))

import rsi_eval  # noqa: E402

MAX_LEGACY_JACCARD = 0.45


def sha256_bytes(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _load_legacy_index(legacy_suites_root: Path) -> tuple[set[str], list[tuple[str, set[str]]]]:
    """Collect file SHA-256s and 4-gram sets from all real_v3_* and legacy suites under _tools/eval/suites/."""
    legacy_shas: set[str] = set()
    legacy_ngrams: list[tuple[str, set[str]]] = []
    if not legacy_suites_root.is_dir():
        return legacy_shas, legacy_ngrams
    for sdir in sorted(p for p in legacy_suites_root.iterdir() if p.is_dir()):
        for sp in ("train", "val", "holdout"):
            fp = sdir / f"{sp}.json"
            if not fp.is_file():
                continue
            legacy_shas.add(sha256_bytes(fp))
            try:
                rows = json.loads(fp.read_text(encoding="utf-8"))
            except Exception:
                continue
            if not isinstance(rows, list):
                continue
            for row in rows:
                if isinstance(row, dict) and row.get("prompt"):
                    ng = rsi_eval.ngrams(str(row["prompt"]), 4)
                    if ng:
                        legacy_ngrams.append((f"{sdir.name}/{sp}/{row.get('id', '?')}", ng))
    return legacy_shas, legacy_ngrams


def verify_suites_v4(repo_root: Path = REPO_ROOT) -> dict:
    eval_dir = repo_root / "_tools" / "eval"
    seeds_path = eval_dir / "swap_seeds_v4.json"
    suites_v4 = eval_dir / "suites_v4"
    provenance_path = suites_v4 / "provenance_v4.json"
    legacy_root = eval_dir / "suites"
    protected_path = eval_dir / "protected_tasks.json"

    seeds_data = json.loads(seeds_path.read_text(encoding="utf-8"))
    provenance = json.loads(provenance_path.read_text(encoding="utf-8"))
    protected_skills = {
        t.get("skill")
        for t in (json.loads(protected_path.read_text(encoding="utf-8")).get("tasks") or [])
        if isinstance(t, dict)
    }

    legacy_shas, legacy_ngrams = _load_legacy_index(legacy_root)

    suites_checked = 0
    missing_files: list[str] = []
    count_mismatches: list[str] = []
    clone_violations: list[str] = []
    kb_anchor_errors: list[str] = []
    audit_errors: list[str] = []
    schema_errors: list[str] = []
    file_hashes: dict[str, dict[str, str]] = {}
    max_legacy_jaccard_overall = 0.0
    max_legacy_pair: list[str] | None = None
    seen_skills: set[str] = set()

    if seeds_data.get("schema") != "wb.rsi.swap_seeds.v1":
        schema_errors.append(f"unexpected swap_seeds_v4.json schema: {seeds_data.get('schema')}")

    for seed in seeds_data.get("seeds", []):
        suite_rel = str(seed.get("suite") or "")
        suite_name = Path(suite_rel).name
        skill_name = str(seed.get("skill") or "")
        skill_dir_rel = str(seed.get("skill_dir") or "")
        sdir = repo_root / suite_rel if suite_rel.startswith("_tools/") else suites_v4 / suite_name
        suites_checked += 1

        if skill_name in seen_skills:
            schema_errors.append(f"duplicate skill in swap_seeds_v4: {skill_name}")
        seen_skills.add(skill_name)
        if skill_name in protected_skills:
            schema_errors.append(f"protected skill forbidden in v4: {skill_name}")
        if skill_name == "local-file-dedup":
            schema_errors.append("saturated skill local-file-dedup must be excluded from v4")

        prov = provenance.get(suite_name) or {}
        expected_counts = prov.get("counts") or {}
        hashes: dict[str, str] = {}

        # Hard Gate A: file existence, counts, anti-clone SHA + 4-gram Jaccard < 0.45
        for sp in ("train", "val", "holdout"):
            fp = sdir / f"{sp}.json"
            if not fp.is_file():
                missing_files.append(f"{suite_name}/{sp}.json")
                continue
            fsha = sha256_bytes(fp)
            hashes[f"{sp}.json"] = fsha
            if fsha in legacy_shas:
                clone_violations.append(f"CLONE_DETECTED_EXACT_SHA: {suite_name}/{sp}.json")
            rows = json.loads(fp.read_text(encoding="utf-8"))
            want_n = {"train": 5, "val": 5, "holdout": 14}[sp]
            if len(rows) != want_n:
                count_mismatches.append(f"{suite_name}/{sp}.json: {len(rows)} != {want_n}")
            if expected_counts.get(sp) is not None and len(rows) != expected_counts[sp]:
                count_mismatches.append(f"{suite_name}/{sp}.json provenance count mismatch")

            for row in rows:
                ng = rsi_eval.ngrams(str(row.get("prompt") or ""), 4)
                if not ng:
                    continue
                for leg_id, leg_ng in legacy_ngrams:
                    sim = rsi_eval.jaccard(ng, leg_ng)
                    if sim > max_legacy_jaccard_overall:
                        max_legacy_jaccard_overall = sim
                        max_legacy_pair = [f"{suite_name}/{sp}/{row.get('id')}", leg_id]
                    if sim >= MAX_LEGACY_JACCARD:
                        clone_violations.append(
                            f"CLONE_DETECTED_JACCARD({sim:.3f}>={MAX_LEGACY_JACCARD}): {suite_name}/{sp}/{row.get('id')} ~ {leg_id}"
                        )
                        break

        spec_fp = sdir / "spec.json"
        if spec_fp.is_file():
            hashes["spec.json"] = sha256_bytes(spec_fp)
        else:
            missing_files.append(f"{suite_name}/spec.json")
        file_hashes[suite_name] = hashes

        # Hard Gate B: kb_source_path & kb_only_anchor real disk check (in references/, NOT in SKILL.md)
        kb_sources = prov.get("kb_source_path")
        kb_anchors = prov.get("kb_only_anchor")
        if isinstance(kb_sources, str):
            kb_sources = [kb_sources]
        if isinstance(kb_anchors, str):
            kb_anchors = [kb_anchors]
        if not kb_sources or not kb_anchors:
            kb_anchor_errors.append(f"{suite_name}: missing kb_source_path or kb_only_anchor in provenance_v4.json")
        else:
            skill_md = repo_root / (prov.get("skill_dir") or skill_dir_rel) / "SKILL.md"
            if not skill_md.is_file():
                kb_anchor_errors.append(f"{suite_name}: missing SKILL.md at {skill_md}")
            else:
                skill_text = skill_md.read_text(encoding="utf-8")
                merged_kb = []
                for src_rel in kb_sources:
                    src_norm = str(src_rel).replace("\\", "/")
                    if "/references/" not in src_norm:
                        kb_anchor_errors.append(f"{suite_name}: kb_source_path not under references/: {src_norm}")
                    src_p = repo_root / src_norm
                    if not src_p.is_file():
                        kb_anchor_errors.append(f"{suite_name}: kb_source_path missing on disk: {src_norm}")
                    else:
                        merged_kb.append(src_p.read_text(encoding="utf-8", errors="replace"))
                kb_blob = "\n".join(merged_kb)
                for anc in kb_anchors:
                    if not anc or not isinstance(anc, str):
                        kb_anchor_errors.append(f"{suite_name}: empty kb_only_anchor")
                        continue
                    if anc not in kb_blob:
                        kb_anchor_errors.append(f"{suite_name}: kb_only_anchor NOT in references/: {anc!r}")
                    if anc in skill_text:
                        kb_anchor_errors.append(f"{suite_name}: kb_only_anchor PRESENT in SKILL.md (not blind spot): {anc!r}")

        # Hard Gate C: rsi_eval.audit_suite(include_holdout=True) -> pass=True, warnings=[]
        if sdir.is_dir():
            audit = rsi_eval.audit_suite(sdir, include_holdout=True)
            if not audit.get("pass"):
                audit_errors.append(f"{suite_name}: audit_suite failed: {audit.get('reasons')}")
            if audit.get("warnings"):
                audit_errors.append(f"{suite_name}: audit_suite warnings non-empty: {audit.get('warnings')}")

    ok = (
        suites_checked == 20
        and len(seen_skills) == 20
        and not missing_files
        and not count_mismatches
        and not clone_violations
        and not kb_anchor_errors
        and not audit_errors
        and not schema_errors
    )
    report = {
        "ok": ok,
        "suites_checked": suites_checked,
        "distinct_skills": len(seen_skills),
        "max_legacy_4gram_jaccard": round(max_legacy_jaccard_overall, 4),
        "max_legacy_pair": max_legacy_pair,
        "missing_files": missing_files,
        "count_mismatches": count_mismatches,
        "clone_violations": clone_violations[:20],
        "kb_anchor_errors": kb_anchor_errors[:20],
        "audit_errors": audit_errors[:20],
        "schema_errors": schema_errors[:20],
        "provenance_verified_count": len(provenance),
    }
    (suites_v4 / "integrity_v4.json").write_text(
        json.dumps({"report": report, "hashes": file_hashes}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return report


def main() -> int:
    report = verify_suites_v4(REPO_ROOT)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
