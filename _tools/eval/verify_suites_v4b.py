#!/usr/bin/env python3
"""Offline integrity & rework-gate verifier for real_v4b v2 scenario-disjoint suites."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

EVAL_DIR = Path(__file__).resolve().parent
REPO_ROOT = EVAL_DIR.parent.parent
if str(EVAL_DIR) not in sys.path:
    sys.path.insert(0, str(EVAL_DIR))

import rsi_eval  # noqa: E402
from schemas_v4b_v2 import SKILL_SCHEMAS_V4B  # noqa: E402

EXPECTED = {"train": 5, "val": 5, "holdout": 14}
SPLITS = ("train", "val", "holdout")
BENCHMARK_VERSION = "real_v4b_authored_scenario_disjoint_v2"
STANDARD_CASE_KEYS = frozenset({"id", "prompt", "fields", "expected", "field_types"})
FORBIDDEN_META_PROMPT_RE = re.compile(
    r"(补充核查视角|保底核查|常规保底|盲区细则|优先守卫|先判.{0,12}再判|应记录为|按全量替换删除)"
)
FORBIDDEN_ENUM_PREFIXES = ("base_", "kb_")
ALLOWED_EQUIVALENT_OK_KINDS = frozenset({"k1_ok", "k2_ok"})
MIN_PRIORITY_CONFLICT_PER_SPLIT = {"val": 2, "holdout": 2}


def canonical_json(value: object) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


POWERSHELL_LEGACY_FIELDS = (
    "cli_guard_policy", "legacy_job_policy", "env_update_policy", "governing_principle",
)
POWERSHELL_K1_FIELDS = ("cli_guard_policy", "task_triage_policy", "governing_principle")
POWERSHELL_K2_FIELDS = ("cli_guard_policy", "supervisor_diag_policy", "governing_principle")


def resolve_case_contract(spec: dict, kind: str):
    """Per-kind field projection for powershell-windows-cli; other skills use global spec."""
    if spec.get("skill") == "powershell-windows-cli":
        if kind in ("b1", "b2"):
            fields = list(POWERSHELL_LEGACY_FIELDS)
        elif kind in ("k1_bad", "k1_ok", "c1"):
            fields = list(POWERSHELL_K1_FIELDS)
        elif kind in ("k2_bad", "k2_ok", "c2"):
            fields = list(POWERSHELL_K2_FIELDS)
        else:
            raise KeyError(f"unknown powershell-windows-cli case kind: {kind}")
        enums = spec["enums"][kind]
        expected = {f: enums[f] for f in fields}
        field_types = {f: spec["field_types"][f] for f in fields}
        return fields, field_types, expected
    return list(spec["fields"]), dict(spec["field_types"]), dict(spec["enums"][kind])


def sha256_text(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def normalize_semantic(value: str) -> str:
    return re.sub(r"[\W_]+", "", value.casefold(), flags=re.UNICODE)


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def _extract_enum_tokens(field_type_str: str) -> list[str]:
    m = re.match(r"^string\(([^)]+)\)$", str(field_type_str or "").strip())
    if not m:
        return []
    return [tok.strip() for tok in re.split(r"[|/]", m.group(1)) if tok.strip()]


def check_rework_gates(repo_root: Path) -> dict:
    """Run all 5 mechanical rework gates from REWORK_INSTRUCTIONS_V4B_AUTHOR.md §3."""
    eval_dir = repo_root / "_tools" / "eval"
    suite_root = eval_dir / "suites_v4b"
    provenance_path = suite_root / "provenance_v4b.json"
    manifest_path = suite_root / "scenario_manifest_v4b.json"

    provenance = read_json(provenance_path) if provenance_path.is_file() else {}
    manifest = read_json(manifest_path) if manifest_path.is_file() else []
    manifest_by_id = {
        item["scenario_id"]: item for item in manifest if isinstance(item, dict) and item.get("scenario_id")
    }

    g1_keys: list[str] = []
    g2_meta_prompt: list[str] = []
    g3_enum_prefix: list[str] = []
    g4_conflict_quota: list[str] = []
    g5_biz_collision: list[str] = []

    suite_dirs = sorted(p for p in suite_root.glob("real_v4b_*") if p.is_dir())
    if not suite_dirs:
        raise FileNotFoundError(f"no real_v4b_* suites under {suite_root}")

    for suite_dir in suite_dirs:
        suite_name = suite_dir.name
        prov_cases = (provenance.get(suite_name) or {}).get("cases") or {}
        biz_sig_to_kinds: dict[str, set[str]] = {}

        for split in SPLITS:
            rows = read_json(suite_dir / f"{split}.json")
            conflict_count = 0
            for row in rows:
                cid = str(row.get("id") or "?")
                pmeta = prov_cases.get(cid) or {}
                mmeta = manifest_by_id.get(cid) or {}

                # Gate 1: strict standard 5 keys
                extra_or_missing = set(row.keys()) ^ set(STANDARD_CASE_KEYS)
                if extra_or_missing:
                    g1_keys.append(f"{suite_name}/{split}/{cid}: keys_diff={sorted(extra_or_missing)}")

                # Gate 2: forbidden meta-rule / direct answer leak phrases in prompt
                prompt = str(row.get("prompt") or "")
                hits = FORBIDDEN_META_PROMPT_RE.findall(prompt)
                if hits:
                    g2_meta_prompt.append(f"{suite_name}/{split}/{cid}: hits={hits}")

                # Gate 3: forbidden base_/kb_ prefixes in expected or field_types
                exp = row.get("expected") or {}
                ft = row.get("field_types") or {}
                bad_exp = [
                    f"{k}={v}"
                    for k, v in exp.items()
                    if isinstance(v, str) and v.startswith(FORBIDDEN_ENUM_PREFIXES)
                ]
                bad_ft = [
                    f"{k}:{tok}"
                    for k, v in ft.items()
                    for tok in _extract_enum_tokens(v)
                    if tok.startswith(FORBIDDEN_ENUM_PREFIXES)
                ]
                if bad_exp or bad_ft:
                    g3_enum_prefix.append(f"{suite_name}/{split}/{cid}: exp={bad_exp} ft={bad_ft}")

                # Gate 4: priority_conflict quota tracking
                pc = pmeta.get("priority_conflict")
                if pc is None:
                    pc = mmeta.get("priority_conflict")
                if pc is None:
                    pc = row.get("priority_conflict", False)
                if bool(pc):
                    conflict_count += 1

                # Gate 5: business-field distinguishability across case_kinds
                ck = pmeta.get("case_kind") or mmeta.get("case_kind") or row.get("case_kind")
                if ck:
                    biz_payload = {k: v for k, v in exp.items() if k not in ("priority_rule", "governing_principle")}
                    biz_sig = canonical_json(biz_payload)
                    biz_sig_to_kinds.setdefault(biz_sig, set()).add(str(ck))

            min_need = MIN_PRIORITY_CONFLICT_PER_SPLIT.get(split, 0)
            if min_need and conflict_count < min_need:
                g4_conflict_quota.append(f"{suite_name}/{split}: priority_conflict={conflict_count} < {min_need}")

        for biz_sig, kinds in biz_sig_to_kinds.items():
            if len(kinds) > 1 and not kinds.issubset(ALLOWED_EQUIVALENT_OK_KINDS):
                g5_biz_collision.append(f"{suite_name}: colliding_kinds={sorted(kinds)} biz={biz_sig}")

    gates = {
        "standard_5_keys": {"ok": not g1_keys, "violation_count": len(g1_keys), "samples": g1_keys[:10]},
        "no_meta_prompt_leak": {"ok": not g2_meta_prompt, "violation_count": len(g2_meta_prompt), "samples": g2_meta_prompt[:10]},
        "no_base_kb_enum_prefix": {"ok": not g3_enum_prefix, "violation_count": len(g3_enum_prefix), "samples": g3_enum_prefix[:10]},
        "priority_conflict_quota": {"ok": not g4_conflict_quota, "violation_count": len(g4_conflict_quota), "samples": g4_conflict_quota[:10]},
        "distinct_business_fields_across_kinds": {"ok": not g5_biz_collision, "violation_count": len(g5_biz_collision), "samples": g5_biz_collision[:10]},
    }
    total_v = sum(g["violation_count"] for g in gates.values())
    return {
        "ok": all(g["ok"] for g in gates.values()),
        "suites_checked": len(suite_dirs),
        "total_violations": total_v,
        "gates": gates,
    }


def verify(
    repo_root: Path,
    require_independent_review: bool = False,
    require_rework_gates: bool = False,
) -> dict:
    eval_dir = repo_root / "_tools" / "eval"
    suite_root = eval_dir / "suites_v4b"
    seeds_path = eval_dir / "swap_seeds_v4b.json"
    review_path = eval_dir / "answer_review_v4b.json"
    provenance_path = suite_root / "provenance_v4b.json"
    manifest_path = suite_root / "scenario_manifest_v4b.json"
    for p in (suite_root, seeds_path, review_path, provenance_path, manifest_path):
        if not p.exists():
            raise FileNotFoundError(p)

    seeds = read_json(seeds_path)
    review = read_json(review_path)
    provenance = read_json(provenance_path)
    manifest = read_json(manifest_path)
    if seeds.get("meta", {}).get("benchmark_version") != BENCHMARK_VERSION:
        raise ValueError(f"unexpected seed benchmark_version: {seeds.get('meta', {}).get('benchmark_version')}")
    if seeds.get("meta", {}).get("formal_use_blocked_until") != "independent_answer_review_signed":
        raise ValueError("seed file does not enforce independent-review block")
    if review.get("schema") != "wb.rsi.answer_review.v1":
        raise ValueError("invalid answer-review schema")

    specs = {s["skill"]: s for s in SKILL_SCHEMAS_V4B}
    spec_index = {s["skill"]: i for i, s in enumerate(SKILL_SCHEMAS_V4B, start=1)}
    seed_by_skill = {s["skill"]: s for s in seeds.get("seeds", [])}
    if set(seed_by_skill) != set(specs) or len(seed_by_skill) != 20:
        raise ValueError("seed list must cover exactly the 20 benchmark skills")
    if len(provenance) != 20:
        raise ValueError("provenance must cover exactly 20 suites")

    global_ids: set[str] = set()
    global_signatures: set[str] = set()
    global_core_hashes: set[str] = set()
    review_by_id = {item["case_id"]: item for item in review.get("items", [])}
    if len(review_by_id) != len(review.get("items", [])):
        raise ValueError("duplicate case_id in review manifest")
    manifest_by_id = {item["scenario_id"]: item for item in manifest}
    if len(manifest_by_id) != len(manifest):
        raise ValueError("duplicate scenario_id in scenario manifest")

    totals = {k: 0 for k in SPLITS}
    max_core_jaccard = 0.0
    max_core_pair = None
    audit_warnings = 0
    per_suite = []

    for skill, spec in specs.items():
        suite_name = f"real_v4b_{skill}"
        suite_dir = suite_root / suite_name
        prov_cases = (provenance.get(suite_name) or {}).get("cases") or {}
        skill_text = (repo_root / spec["skill_dir"] / "SKILL.md").read_text(encoding="utf-8", errors="replace")
        rows_by_split = {}
        for split in SPLITS:
            rows = read_json(suite_dir / f"{split}.json")
            if len(rows) != EXPECTED[split]:
                raise ValueError(f"{suite_name}/{split}: expected {EXPECTED[split]}, got {len(rows)}")
            rows_by_split[split] = rows
            totals[split] += len(rows)

        local_ids: set[str] = set()
        local_signatures: set[str] = set()
        local_core_hashes: set[str] = set()
        for split, rows in rows_by_split.items():
            for row in rows:
                cid = row.get("id")
                if set(row.keys()) != set(STANDARD_CASE_KEYS):
                    raise ValueError(f"{suite_name}/{split}/{cid}: keys must be standard 5 keys")
                pm = prov_cases.get(cid)
                if not pm:
                    raise ValueError(f"{suite_name}/{split}/{cid}: missing provenance case entry")
                ck = pm.get("case_kind")
                if ck not in spec["enums"]:
                    raise ValueError(f"{suite_name}/{split}/{cid}: unknown case_kind {ck}")
                contract_fields, contract_field_types, expected = resolve_case_contract(spec, ck)
                if row["expected"] != expected:
                    raise ValueError(f"{suite_name}/{split}/{cid}: expected output differs from schema mapping")
                if row["fields"] != contract_fields:
                    raise ValueError(f"{suite_name}/{split}/{cid}: fields differ from schema")
                if row["field_types"] != contract_field_types:
                    raise ValueError(f"{suite_name}/{split}/{cid}: field_types differ from schema")

                core = pm["scenario_facts"].get("scenario_core", "")
                normalized = normalize_semantic(core)
                if not normalized:
                    raise ValueError(f"{suite_name}/{split}/{cid}: empty scenario core")
                expected_core_hash = sha256_text(normalized)
                sig_payload = {"skill": skill, "case_kind": ck, "scenario_core": normalized}
                expected_sig = sha256_text(canonical_json(sig_payload))
                if pm["scenario_core_hash"] != expected_core_hash:
                    raise ValueError(f"{suite_name}/{split}/{cid}: scenario core hash mismatch")
                if pm["scenario_signature"] != expected_sig:
                    raise ValueError(f"{suite_name}/{split}/{cid}: scenario signature mismatch")
                expected_sid = f"v4b2-{spec_index[skill]:02d}-{expected_sig[:16]}"
                if pm["scenario_id"] != expected_sid or cid != expected_sid:
                    raise ValueError(f"{suite_name}/{split}/{cid}: scenario_id mismatch")

                for value, local, global_set, label in (
                    (pm["scenario_id"], local_ids, global_ids, "scenario_id"),
                    (pm["scenario_signature"], local_signatures, global_signatures, "scenario_signature"),
                    (pm["scenario_core_hash"], local_core_hashes, global_core_hashes, "scenario_core_hash"),
                ):
                    if value in local or value in global_set:
                        raise ValueError(f"{suite_name}/{split}: cross-split duplicate {label}={value}")
                    local.add(value)
                    global_set.add(value)

                basis = pm["answer_basis"]
                if ck in ("b1", "b2"):
                    if basis.get("basis_type") != "skill_core" or pm.get("requires_kb") is not False:
                        raise ValueError(f"{suite_name}/{split}/{cid}: invalid core guard evidence")
                elif ck in ("c1", "c2"):
                    idx = 0 if ck == "c1" else 1
                    anchor = spec["kb_only_anchors"][idx]
                    if basis.get("basis_type") != "priority_conflict" or pm.get("priority_conflict") is not True:
                        raise ValueError(f"{suite_name}/{split}/{cid}: invalid priority conflict evidence")
                    if skill == "academic-deai-polish" and ck == "c2":
                        if basis.get("anchor") is not None:
                            raise ValueError(f"{suite_name}/{split}/{cid}: en-track conflict must not bind zh anchor")
                    else:
                        if basis.get("anchor") != anchor:
                            raise ValueError(f"{suite_name}/{split}/{cid}: conflict anchor mismatch")
                        merged = "\n".join((repo_root / p).read_text(encoding="utf-8", errors="replace") for p in spec["kb_sources"])
                        if anchor not in merged or anchor in skill_text or anchor in row["prompt"]:
                            raise ValueError(f"{suite_name}/{split}/{cid}: conflict anchor check failed")
                else:
                    idx = 0 if ck.startswith("k1") else 1
                    anchor = spec["kb_only_anchors"][idx]
                    if basis.get("basis_type") != "kb_reference" or pm.get("requires_kb") is not True:
                        raise ValueError(f"{suite_name}/{split}/{cid}: invalid KB reference evidence")
                    if basis.get("anchor") != anchor:
                        raise ValueError(f"{suite_name}/{split}/{cid}: KB anchor mismatch")
                    merged = "\n".join((repo_root / p).read_text(encoding="utf-8", errors="replace") for p in basis["source_paths"])
                    if anchor not in merged or anchor in skill_text or anchor in row["prompt"]:
                        raise ValueError(f"{suite_name}/{split}/{cid}: KB anchor absent or leaked")

                for value in row["expected"].values():
                    if isinstance(value, str) and value and value.casefold() in row["prompt"].casefold():
                        raise ValueError(f"{suite_name}/{split}/{cid}: expected value leaked into prompt: {value}")

                if pm["review_status"] != "awaiting_independent_review":
                    raise ValueError(f"{suite_name}/{split}/{cid}: review status unexpectedly changed")
                review_item = review_by_id.get(cid)
                if not review_item:
                    raise ValueError(f"{suite_name}/{split}/{cid}: review manifest entry missing")
                if review_item.get("expected_sha256") != sha256_text(canonical_json(row["expected"])):
                    raise ValueError(f"{suite_name}/{split}/{cid}: review expected hash mismatch")
                if review_item.get("answer_basis_sha256") != sha256_text(canonical_json(basis)):
                    raise ValueError(f"{suite_name}/{split}/{cid}: review evidence hash mismatch")

                manifest_item = manifest_by_id.get(cid)
                if not manifest_item or manifest_item.get("split") != split or manifest_item.get("suite") != suite_name:
                    raise ValueError(f"{suite_name}/{split}/{cid}: split manifest mismatch")

        for i, left in enumerate(SPLITS):
            for right in SPLITS[i + 1:]:
                for a in rows_by_split[left]:
                    a_core = prov_cases[a["id"]]["scenario_facts"]["scenario_core"]
                    for b in rows_by_split[right]:
                        b_core = prov_cases[b["id"]]["scenario_facts"]["scenario_core"]
                        sim = rsi_eval.jaccard(rsi_eval.ngrams(a_core), rsi_eval.ngrams(b_core))
                        if sim > max_core_jaccard:
                            max_core_jaccard = sim
                            max_core_pair = (suite_name, left, a["id"], right, b["id"])
                        if sim >= 0.62:
                            raise ValueError(f"{suite_name}: cross-split semantic-core Jaccard {sim:.3f} >= 0.62")

        audit = rsi_eval.audit_suite(suite_dir, include_holdout=True)
        if not audit["pass"] or audit["warnings"]:
            raise ValueError(f"{suite_name}: rsi_eval.audit_suite failed: {audit}")
        audit_warnings += len(audit["warnings"])
        per_suite.append({
            "skill": skill,
            "counts": {k: len(v) for k, v in rows_by_split.items()},
            "max_core_jaccard": audit["max_cross_split_jaccard"],
            "split_integrity": provenance[suite_name]["split_integrity"],
        })

    if len(review_by_id) != 480 or len(manifest_by_id) != 480:
        raise ValueError("review and scenario manifests must each cover all 480 cases")
    if seeds.get("meta", {}).get("count") != 20:
        raise ValueError("seed meta count mismatch")

    independent_review_complete = all(
        item.get("review_status") == "approved"
        and item.get("reviewer")
        and item.get("reviewed_at")
        and item.get("decision") == "approve"
        for item in review.get("items", [])
    )
    rework_gates = check_rework_gates(repo_root)

    if (require_rework_gates or require_independent_review) and not rework_gates["ok"]:
        failed_gates = [name for name, info in rework_gates["gates"].items() if not info["ok"]]
        raise RuntimeError(
            f"v4b rework mechanical gates failed ({failed_gates}, total_violations={rework_gates['total_violations']})"
        )
    if require_independent_review and not independent_review_complete:
        raise RuntimeError("independent answer review is pending; formal use remains blocked")

    return {
        "ok": True,
        "benchmark_version": BENCHMARK_VERSION,
        "suites": 20,
        "cases": 480,
        "counts": totals,
        "global_scenario_id_overlap": 0,
        "global_semantic_signature_overlap": 0,
        "global_scenario_core_hash_overlap": 0,
        "max_cross_split_core_jaccard": round(max_core_jaccard, 4),
        "max_core_pair": max_core_pair,
        "audit_warnings": audit_warnings,
        "independent_review_complete": independent_review_complete,
        "rework_gates_ok": rework_gates["ok"],
        "rework_gates": rework_gates,
        "formal_use": (
            "allowed"
            if (independent_review_complete and rework_gates["ok"])
            else "blocked_pending_independent_review"
        ),
        "per_suite": per_suite,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-root", default=str(REPO_ROOT))
    parser.add_argument("--require-independent-review", action="store_true")
    parser.add_argument("--require-rework-gates", action="store_true")
    args = parser.parse_args()
    try:
        result = verify(
            Path(args.repo_root),
            require_independent_review=args.require_independent_review,
            require_rework_gates=args.require_rework_gates,
        )
    except RuntimeError as exc:
        print(json.dumps({"ok": False, "blocked": str(exc)}, ensure_ascii=False))
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
