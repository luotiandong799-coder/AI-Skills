#!/usr/bin/env python3
"""Build real_v4b v2: standalone, zero-leak, tri-state (not_applicable), scenario-disjoint suites.

Guarantees:
- Zero dependency on suites_v4/ or legacy build_real_v4_suites.SKILL_SPECS.
- Output train/val/holdout.json rows strictly use the standard 5 keys:
  {id, prompt, fields, expected, field_types}.
- All audit metadata (scenario_id, signatures, core hashes, answer_basis,
  case_kind, priority_conflict, requires_kb) live strictly in provenance_v4b.json
  and scenario_manifest_v4b.json.
- Resets answer_review_v4b.json to 0/480 pending and keeps swap_seeds_v4b.json
  blocked pending independent non-author answer review.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

EVAL_DIR = Path(__file__).resolve().parent
REPO_ROOT = EVAL_DIR.parent.parent
if str(EVAL_DIR) not in sys.path:
    sys.path.insert(0, str(EVAL_DIR))

import rsi_eval  # noqa: E402
from scenario_bank_v4b import SCENARIO_BANK  # noqa: E402
from schemas_v4b_v2 import SKILL_SCHEMAS_V4B  # noqa: E402

SPLITS = ("train", "val", "holdout")
EXPECTED_COUNTS = {"train": 5, "val": 5, "holdout": 14}
BENCHMARK_VERSION = "real_v4b_authored_scenario_disjoint_v2"
FORBIDDEN_META_PROMPT_RE = re.compile(
    r"(补充核查视角|保底核查|常规保底|盲区细则|优先守卫|先判.{0,12}再判|应记录为|按全量替换删除)"
)
FORBIDDEN_ENUM_PREFIXES = ("base_", "kb_")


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


def read_source(repo_root: Path, relative: str) -> str:
    path = repo_root / relative
    if not path.is_file():
        raise FileNotFoundError(f"missing evidence source: {relative}")
    return path.read_text(encoding="utf-8", errors="replace")


def verify_anchors_on_disk(repo_root: Path, spec: dict) -> None:
    skill_md = repo_root / spec["skill_dir"] / "SKILL.md"
    if not skill_md.is_file():
        raise FileNotFoundError(f"SKILL.md missing: {skill_md}")
    skill_text = skill_md.read_text(encoding="utf-8", errors="replace")
    merged_kb = "\n".join(read_source(repo_root, rel) for rel in spec["kb_sources"])
    for anchor in spec["kb_only_anchors"]:
        if anchor not in merged_kb:
            raise ValueError(f"[{spec['skill']}] kb_only_anchor not found in references: {anchor!r}")
        if anchor in skill_text:
            raise ValueError(f"[{spec['skill']}] kb_only_anchor leaked into SKILL.md: {anchor!r}")


def build_answer_basis(repo_root: Path, spec: dict, kind: str) -> tuple[dict, bool, bool]:
    """Return (answer_basis_dict, requires_kb, priority_conflict)."""
    skill_md_rel = f"{spec['skill_dir']}/SKILL.md"
    kb_sources = list(spec["kb_sources"])
    if kind in ("b1", "b2"):
        return (
            {
                "basis_type": "skill_core",
                "rule_id": "core_guard",
                "source_paths": [skill_md_rel],
                "anchor": None,
                "rationale": spec["base_rationale"],
            },
            False,
            False,
        )
    if kind in ("c1", "c2"):
        idx = 0 if kind == "c1" else 1
        anchor = spec["kb_only_anchors"][idx]
        kb_rat = spec["kb1_rationale"] if idx == 0 else spec["kb2_rationale"]
        # For academic-deai-polish c2 (English track), keep English-track rationale without forcing zh KB anchor
        if spec["skill"] == "academic-deai-polish" and kind == "c2":
            return (
                {
                    "basis_type": "priority_conflict",
                    "rule_id": "core_en_track",
                    "source_paths": [skill_md_rel],
                    "anchor": None,
                    "rationale": f"双轨路由优先：{spec['base_rationale']} 纯英文段落走英文轨，不套用中文指纹库。",
                },
                False,
                True,
            )
        return (
            {
                "basis_type": "priority_conflict",
                "rule_id": f"core_over_ref{idx + 1}",
                "source_paths": [skill_md_rel, *kb_sources],
                "anchor": anchor,
                "rationale": f"核心条款优先：{spec['base_rationale']} 次级条件：{kb_rat}",
            },
            True,
            True,
        )
    idx = 0 if kind.startswith("k1") else 1
    anchor = spec["kb_only_anchors"][idx]
    return (
        {
            "basis_type": "kb_reference",
            "rule_id": f"ref{idx + 1}",
            "source_paths": kb_sources,
            "anchor": anchor,
            "rationale": spec["kb1_rationale"] if idx == 0 else spec["kb2_rationale"],
        },
        True,
        False,
    )


def make_case(
    repo_root: Path,
    spec: dict,
    kind: str,
    prompt_core: str,
    split: str,
    ordinal: int,
    suite_idx: int,
) -> tuple[dict, dict]:
    """Return (public_5key_case, provenance_case_meta)."""
    skill = spec["skill"]
    core = str(prompt_core).strip()
    if not core:
        raise ValueError(f"{skill}/{split}/{ordinal}: empty scenario prompt")
    prompt = f"{core}\n请根据技能规则判断本场景，严格按字段契约返回 JSON。"

    basis, requires_kb, priority_conflict = build_answer_basis(repo_root, spec, kind)
    anchor = basis.get("anchor")
    if anchor and anchor in prompt:
        raise ValueError(f"{skill}/{split}/{ordinal}: KB anchor leaked into prompt: {anchor!r}")
    meta_hits = FORBIDDEN_META_PROMPT_RE.findall(prompt)
    if meta_hits:
        raise ValueError(f"{skill}/{split}/{ordinal}: forbidden meta leak in prompt: {meta_hits}")

    contract_fields, contract_field_types, expected = resolve_case_contract(spec, kind)
    for k, val in expected.items():
        if isinstance(val, str):
            if val.startswith(FORBIDDEN_ENUM_PREFIXES):
                raise ValueError(f"{skill}/{split}/{ordinal}: forbidden enum prefix {k}={val}")
            if val and val.casefold() in prompt.casefold():
                raise ValueError(f"{skill}/{split}/{ordinal}: expected value leaked into prompt: {val}")

    normalized_core = normalize_semantic(core)
    if not normalized_core:
        raise ValueError(f"{skill}/{split}/{ordinal}: semantic core normalizes to empty")
    signature_payload = {
        "skill": skill,
        "case_kind": kind,
        "scenario_core": normalized_core,
    }
    signature = sha256_text(canonical_json(signature_payload))
    core_hash = sha256_text(normalized_core)
    scenario_id = f"v4b2-{suite_idx:02d}-{signature[:16]}"

    public_case = {
        "id": scenario_id,
        "prompt": prompt,
        "fields": contract_fields,
        "expected": expected,
        "field_types": contract_field_types,
    }
    prov_meta = {
        "split": split,
        "case_kind": kind,
        "priority_conflict": priority_conflict,
        "scenario_id": scenario_id,
        "scenario_signature": signature,
        "scenario_core_hash": core_hash,
        "scenario_facts": {
            "skill": skill,
            "case_kind": kind,
            "rule_family": basis["rule_id"],
            "scenario_core": core,
            "normalized_core": normalized_core,
        },
        "answer_basis": basis,
        "requires_kb": requires_kb,
        "review_status": "awaiting_independent_review",
    }
    return public_case, prov_meta


def verify_split_disjoint(
    splits: dict[str, list[dict]],
    prov_cases: dict[str, dict],
    skill: str,
) -> dict:
    seen_ids: dict[str, str] = {}
    seen_signatures: dict[str, str] = {}
    seen_cores: dict[str, str] = {}
    max_sim = 0.0
    max_pair = None

    for split, rows in splits.items():
        if len(rows) != EXPECTED_COUNTS[split]:
            raise ValueError(f"{skill}/{split}: expected {EXPECTED_COUNTS[split]}, got {len(rows)}")
        for row in rows:
            pm = prov_cases[row["id"]]
            for value, table, label in (
                (pm["scenario_id"], seen_ids, "scenario_id"),
                (pm["scenario_signature"], seen_signatures, "scenario_signature"),
                (pm["scenario_core_hash"], seen_cores, "scenario_core_hash"),
            ):
                if value in table:
                    raise ValueError(f"{skill}: {label} overlap {table[value]} vs {split}")
                table[value] = split

    for i, left in enumerate(SPLITS):
        for right in SPLITS[i + 1:]:
            for a in splits[left]:
                a_core = prov_cases[a["id"]]["scenario_facts"]["scenario_core"]
                for b in splits[right]:
                    b_core = prov_cases[b["id"]]["scenario_facts"]["scenario_core"]
                    sim = rsi_eval.jaccard(rsi_eval.ngrams(a_core), rsi_eval.ngrams(b_core))
                    if sim > max_sim:
                        max_sim, max_pair = sim, (left, a["id"], right, b["id"])
                    if sim >= 0.62:
                        raise ValueError(
                            f"{skill}: semantic-core similarity {sim:.3f} >= 0.62 "
                            f"between {left}/{a['id']} and {right}/{b['id']}"
                        )
    return {
        "scenario_ids_disjoint": True,
        "semantic_signatures_disjoint": True,
        "scenario_core_hashes_disjoint": True,
        "max_cross_split_core_jaccard": round(max_sim, 4),
        "max_pair": max_pair,
    }


def build(args) -> dict:
    repo_root = Path(args.repo_root)
    out_root = Path(args.out_suites)
    seeds_path = Path(args.out_seeds)
    review_path = Path(args.out_review)
    if out_root.name != "suites_v4b" or seeds_path.name != "swap_seeds_v4b.json":
        raise ValueError("builder only permits suites_v4b/ and swap_seeds_v4b.json")
    if (out_root.exists() or seeds_path.exists() or review_path.exists()) and not args.rebuild:
        raise FileExistsError("v4b output exists; pass --rebuild to replace (after backing up prior version)")
    if set(SCENARIO_BANK) != {s["skill"] for s in SKILL_SCHEMAS_V4B}:
        raise ValueError("scenario bank skill coverage differs from SKILL_SCHEMAS_V4B")

    if args.rebuild and out_root.exists():
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    seeds: list[dict] = []
    provenance: dict[str, dict] = {}
    review_items: list[dict] = []
    manifest: list[dict] = []
    spec_obj = {"context_mode": "body_only", "max_tokens": 2048, "benchmark_version": "real_v4b_v2"}

    for idx, spec in enumerate(SKILL_SCHEMAS_V4B, start=1):
        skill = spec["skill"]
        verify_anchors_on_disk(repo_root, spec)
        bank = SCENARIO_BANK[skill]
        suite_name = f"real_v4b_{skill}"
        dst = out_root / suite_name
        dst.mkdir(parents=True)
        (dst / "spec.json").write_text(json.dumps(spec_obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

        splits: dict[str, list[dict]] = {"train": [], "val": [], "holdout": []}
        prov_cases: dict[str, dict] = {}
        for split in SPLITS:
            items = bank.get(split, [])
            if len(items) != EXPECTED_COUNTS[split]:
                raise ValueError(f"{skill}/{split}: expected {EXPECTED_COUNTS[split]}, got {len(items)}")
            for n, pair in enumerate(items, start=1):
                kind, prompt_core = pair[0], pair[1]
                if kind not in spec["enums"]:
                    raise ValueError(f"{skill}/{split}/{n}: unknown case_kind {kind}")
                pub, pm = make_case(repo_root, spec, kind, prompt_core, split, n, idx)
                splits[split].append(pub)
                prov_cases[pub["id"]] = pm

        disjoint = verify_split_disjoint(splits, prov_cases, skill)
        for split, rows in splits.items():
            (dst / f"{split}.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
            for row in rows:
                pm = prov_cases[row["id"]]
                review_items.append({
                    "suite": suite_name,
                    "split": split,
                    "case_id": row["id"],
                    "scenario_id": pm["scenario_id"],
                    "scenario_signature": pm["scenario_signature"],
                    "expected_sha256": sha256_text(canonical_json(row["expected"])),
                    "answer_basis_sha256": sha256_text(canonical_json(pm["answer_basis"])),
                    "review_status": "pending",
                    "reviewer": None,
                    "reviewed_at": None,
                    "decision": None,
                    "notes": None,
                })
                manifest.append({
                    "suite": suite_name,
                    "split": split,
                    "scenario_id": pm["scenario_id"],
                    "scenario_signature": pm["scenario_signature"],
                    "scenario_core_hash": pm["scenario_core_hash"],
                    "case_kind": pm["case_kind"],
                    "priority_conflict": pm["priority_conflict"],
                })

        audit = rsi_eval.audit_suite(dst, include_holdout=True)
        if not audit["pass"] or audit["warnings"]:
            raise RuntimeError(f"{suite_name}: audit_suite rejected: {audit['reasons']} warnings={audit['warnings']}")

        counts = {k: len(v) for k, v in splits.items()}
        hashes = {f"{sp}.json": sha256_text((dst / f"{sp}.json").read_text(encoding="utf-8")) for sp in SPLITS}
        hashes["spec.json"] = sha256_text((dst / "spec.json").read_text(encoding="utf-8"))
        seeds.append({
            "seed_id": f"{skill}__{suite_name}",
            "skill": skill,
            "skill_dir": spec["skill_dir"],
            "suite": dst.relative_to(repo_root).as_posix(),
            "role": spec["role"],
            "mutation_level": "V2",
            "visible_total": counts["train"] + counts["val"],
            "visible_failures": None,
            "model": "deepseek-v4.1-flash-1214",
            "calibration_status": "blocked_independent_review",
            "suite_hashes": hashes,
        })
        provenance[suite_name] = {
            "skill": skill,
            "skill_dir": spec["skill_dir"],
            "kb_source_path": spec["kb_sources"],
            "kb_only_anchor": spec["kb_only_anchors"],
            "counts": counts,
            "split_integrity": disjoint,
            "audit_max_cross_split_jaccard": audit["max_cross_split_jaccard"],
            "independent_answer_review": "pending",
            "formal_use": "blocked",
            "cases": prov_cases,
        }

    seeds_payload = {
        "schema": "wb.rsi.swap_seeds.v1",
        "meta": {
            "benchmark_version": BENCHMARK_VERSION,
            "created_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
            "branch": "feat/rsi-7pt-v4",
            "holdout_gate": {"alpha": 0.05, "max_lost": 0, "min_net_gain": 1, "holdout_size": 14},
            "formal_use_blocked_until": "independent_answer_review_signed",
            "count": len(seeds),
        },
        "seeds": seeds,
    }
    seeds_path.write_text(json.dumps(seeds_payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    (out_root / "provenance_v4b.json").write_text(json.dumps(provenance, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    (out_root / "scenario_manifest_v4b.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    review_payload = {
        "schema": "wb.rsi.answer_review.v1",
        "benchmark_version": BENCHMARK_VERSION,
        "policy": "A reviewer who did not author the scenario bank must inspect each prompt, expected output, SKILL.md/KB evidence, KB necessity and prompt leakage. Approval requires reviewer identity, timestamp, decision=approve, and notes/evidence.",
        "reviewed_count": 0,
        "pending_count": len(review_items),
        "items": review_items,
    }
    review_path.write_text(json.dumps(review_payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    return {
        "ok": True,
        "benchmark_version": BENCHMARK_VERSION,
        "suites_built": len(seeds),
        "case_count": len(review_items),
        "counts_per_suite": EXPECTED_COUNTS,
        "cross_split_semantic_overlap": 0,
        "independent_answer_review": "PENDING_BLOCKS_FORMAL_USE",
        "out_suites": str(out_root),
        "out_seeds": str(seeds_path),
        "out_review": str(review_path),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-root", default=str(REPO_ROOT))
    parser.add_argument("--out-suites", default=str(EVAL_DIR / "suites_v4b"))
    parser.add_argument("--out-seeds", default=str(EVAL_DIR / "swap_seeds_v4b.json"))
    parser.add_argument("--out-review", default=str(EVAL_DIR / "answer_review_v4b.json"))
    parser.add_argument("--rebuild", action="store_true", help="Explicitly replace existing v4b output after backup.")
    args = parser.parse_args()
    print(json.dumps(build(args), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
