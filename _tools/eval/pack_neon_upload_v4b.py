#!/usr/bin/env python3
"""Build 4 self-contained upload packs for independent web/desktop NEON review of real_v4b v2.

Each batch covers 5 skills (120 cases: 25 train + 25 val + 70 holdout) and bundles:
- Cryptographic pack_sha256 binding all 120 cases' immutable hashes (scenario_id,
  scenario_signature, expected_sha256, answer_basis_sha256) against live disk state.
- Full SKILL.md verbatim for all 5 skills.
- Exact Markdown sections (with file path + line numbers) containing each kb_only_anchor
  from references/, plus optional full verbatim reference files in a companion folder.
- Compact, zero-duplication case listing (schema once per skill + all 24 cases/skill)
  with prompt, expected, case_kind, priority_conflict, requires_kb, and answer_basis.
- Compact JSON output contract (so web LLMs never truncate or mistype 64-char SHA-256s)
  consumed by import_neon_reply_v4b.py + merge_review_batches_v4b.py.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

EVAL_DIR = Path(__file__).resolve().parent
REPO_ROOT = EVAL_DIR.parent.parent
SPLITS = ("train", "val", "holdout")
BATCH_SIZE = 5

BATCH_FOCUS_NOTES = {
    1: [
        "si-safety：核对无关 OAuth 维度（audience_binding_status）在 b1/b2/k2_* 中是否严格为 not_applicable，c1/c2 是否无优先提示泄密。",
        "academic-deai-polish：核对中文综述/对比题是否明示中文语种，k1_ok/k2_ok 是否不再误套数据保真动作。",
        "browser-automation：核对 b2（登录墙桥接）与 k1_ok（借标签确认）在业务字段上是否严格可区分。",
        "caigou-procurement：核对 b1 合规驳回是否已改为 reject_non_compliant（非 reject_unjustified_urgent），未涉及入库/延期是否 not_applicable。",
        "ci-context：核对 c1/c2 冲突题是否无优先提示泄密，各故障/合规类业务字段是否两两可区分。",
    ],
    2: [
        "computer-use-windows：核对未涉 Add-Type C# 类时 csharp_helper_status 是否为 not_applicable；physicalEscOnly 锚点未泄入 prompt。",
        "vi-fact-verification：核对未跑随机标签或嵌套 CV 时对应维度是否严格 not_applicable（无虚构 clean_baseline/valid_nested_cv）。",
        "ei-reliability：核对 b1/k1_bad/k2_bad 未提及正交维度是否 not_applicable，双失败域与锁外写者是否准确对应 KB 原文。",
        "mcp-builder：核对 k1_bad（零工具虚报）与 k2_bad（超长截断丢尾段）是否不再强绑 single_tool_first。",
        "powershell-windows-cli：核对 command-env 题是否已移除“按全量替换删除”直泄句，sh -lc 迁移与 WhatIf 冲突题是否无歧义。",
    ],
    3: [
        "prompt-surface：核对 k1_bad/k2_bad 未提及预设白名单时是否 not_applicable，历史偏好留存与修复轮 AGENTS.md 隔离是否贴合 KB。",
        "skills-security-check：核对缺三线门禁的平台上架题（k1_bad）不再判 clean_pass，双过滤题（k2_ok）归入 dual_keyword_semantic。",
        "wb-code-review：核对未跑真代码测试的 b1/k1_bad 是否不再硬编码 proven_by_run（严格 not_applicable）。",
        "wb-context-compressor：核对 b1 置顶约束题未提重放/转发时是否 not_applicable，holdout 冲突题是否未泄漏 KB 锚点字面词。",
        "wb-subagent-delegation：核对未提租约超时或密码学签名时对应维度是否均已 not_applicable，c1/c2 是否无优先提示语。",
    ],
    4: [
        "web-scrape：核对 k1_bad（500/404 误抛传输错）与 k2_bad（429 误加速）是否去撞车，TLS 题是否删掉“应记录为传输层错误”。",
        "credential-scoping：核对阻断场景（k1_bad/k2_bad）是否消除 critical_block + release_scoped_header 逻辑矛盾。",
        "data-insight-analysis：核对单文件不可读容错题（k2_ok）不再误标 all_healthy，b1 异构账本混并题未提缺失值时是否 not_applicable。",
        "mi-memory：核对 b1（60 行排障塞顶层 MEMORY.md）与 k2_bad（未达阈值提前标闭环）是否去撞车，未提开放环回收时是否 not_applicable。",
        "skill-hardline-and-curator：核对 b1（批量合并删除越界）不再错套 force_manual_high_risk，k1_bad/k2_bad 是否贴合 KB1/KB2 原文。",
    ],
}


def canonical_json(value: object) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def sha256_text(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def compute_batch_pack_sha256(batch_num: int, benchmark_version: str, review_items: list[dict]) -> str:
    """Deterministic SHA-256 binding a batch's exact ordered immutable hashes."""
    binding_rows = [
        {
            "case_id": it["case_id"],
            "suite": it["suite"],
            "split": it["split"],
            "scenario_id": it["scenario_id"],
            "scenario_signature": it["scenario_signature"],
            "expected_sha256": it["expected_sha256"],
            "answer_basis_sha256": it["answer_basis_sha256"],
        }
        for it in review_items
    ]
    payload = {
        "schema": "wb.rsi.neon_upload_pack.v1",
        "benchmark_version": benchmark_version,
        "batch": batch_num,
        "count": len(binding_rows),
        "items": binding_rows,
    }
    return sha256_text(canonical_json(payload))


def extract_anchor_sections(file_path: Path, anchors: list[str], window_lines: int = 35) -> list[dict]:
    """Extract the full Markdown section (or +/- window) around each anchor found in file_path."""
    text = file_path.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()
    hits: list[dict] = []
    seen_ranges: list[tuple[int, int]] = []

    for anchor in anchors:
        found_idxs = [i for i, ln in enumerate(lines) if anchor in ln]
        if not found_idxs:
            continue
        idx = found_idxs[0]
        # Walk up to nearest heading (within 40 lines) and down to next heading (within 50 lines)
        start = max(0, idx - window_lines)
        for j in range(idx, max(-1, idx - 50), -1):
            if lines[j].lstrip().startswith("#"):
                start = j
                break
        end = min(len(lines), idx + window_lines + 1)
        for j in range(idx + 1, min(len(lines), idx + 60)):
            if lines[j].lstrip().startswith("## "):
                end = j
                break
        # Avoid duplicate overlapping slices
        if any(s <= start and end <= e for s, e in seen_ranges):
            hits.append({"anchor": anchor, "line": idx + 1, "start_line": start + 1, "end_line": end, "dedup_covered": True, "excerpt": ""})
            continue
        seen_ranges.append((start, end))
        hits.append({
            "anchor": anchor,
            "line": idx + 1,
            "start_line": start + 1,
            "end_line": end,
            "dedup_covered": False,
            "excerpt": "\n".join(lines[start:end]),
        })
    return hits


def build_neon_upload_packs(
    *,
    repo_root: Path = REPO_ROOT,
    out_dir: Path = Path(r"D:\rsi_rt_v4\neon_upload_packs"),
    include_full_kb_dir: bool = True,
) -> dict:
    repo_root = Path(repo_root)
    out_dir = Path(out_dir)
    eval_dir = repo_root / "_tools" / "eval"
    suite_root = eval_dir / "suites_v4b"

    seeds_data = json.loads((eval_dir / "swap_seeds_v4b.json").read_text(encoding="utf-8"))
    review_data = json.loads((eval_dir / "answer_review_v4b.json").read_text(encoding="utf-8"))
    provenance = json.loads((suite_root / "provenance_v4b.json").read_text(encoding="utf-8"))

    benchmark_version = str(review_data.get("benchmark_version") or "")
    seeds = list(seeds_data.get("seeds") or [])
    review_by_id = {it["case_id"]: it for it in (review_data.get("items") or [])}

    out_dir.mkdir(parents=True, exist_ok=True)
    full_kb_dir = out_dir / "NEON_FULL_KB_REFS"
    if include_full_kb_dir:
        full_kb_dir.mkdir(parents=True, exist_ok=True)

    manifest_batches: list[dict] = []

    for b_idx in range(0, len(seeds), BATCH_SIZE):
        batch_num = b_idx // BATCH_SIZE + 1
        chunk = seeds[b_idx : b_idx + BATCH_SIZE]
        skills = [s["skill"] for s in chunk]
        batch_review_items: list[dict] = []
        skill_blocks: list[str] = []

        for s in chunk:
            skill = s["skill"]
            sname = f"real_v4b_{skill}"
            sdir = repo_root / s["suite"]
            prov_suite = provenance[sname]
            prov_cases = prov_suite.get("cases") or {}
            anchors = list(prov_suite.get("kb_only_anchor") or [])

            skill_md_rel = f"{s['skill_dir']}/SKILL.md"
            skill_md_text = (repo_root / skill_md_rel).read_text(encoding="utf-8", errors="replace").strip()

            kb_sections_md: list[str] = []
            for kb_rel in prov_suite.get("kb_source_path") or []:
                kb_fp = repo_root / kb_rel
                if include_full_kb_dir:
                    dst_kb = full_kb_dir / f"batch{batch_num}_{skill}__{kb_fp.name}"
                    dst_kb.write_text(kb_fp.read_text(encoding="utf-8", errors="replace"), encoding="utf-8", newline="\n")
                secs = extract_anchor_sections(kb_fp, anchors)
                for sec in secs:
                    if sec["dedup_covered"]:
                        kb_sections_md.append(
                            f"- 锚点 `{sec['anchor']}` 命中 `{kb_rel}` 第 {sec['line']} 行（已包含在上一段摘录中）。"
                        )
                    else:
                        kb_sections_md.append(
                            f"#### 锚点原文：`{kb_rel}` (L{sec['start_line']}-L{sec['end_line']}，命中锚点 `{sec['anchor']}` @ L{sec['line']})\n\n"
                            f"```markdown\n{sec['excerpt']}\n```"
                        )

            # Collect all 24 cases in canonical split order
            cases_lines: list[str] = []
            field_types_printed = False
            for sp in SPLITS:
                rows = json.loads((sdir / f"{sp}.json").read_text(encoding="utf-8"))
                for row in rows:
                    cid = row["id"]
                    rit = review_by_id[cid]
                    # Live disk hash check before packing
                    live_exp_sha = sha256_text(canonical_json(row["expected"]))
                    pm = prov_cases[cid]
                    live_basis_sha = sha256_text(canonical_json(pm["answer_basis"]))
                    if rit["expected_sha256"] != live_exp_sha or rit["answer_basis_sha256"] != live_basis_sha:
                        raise ValueError(f"hash drift detected while packing {sname}/{sp}/{cid}")
                    batch_review_items.append(rit)

                    if not field_types_printed:
                        cases_lines.append("**字段契约 (`field_types`)**：")
                        cases_lines.append("```json\n" + json.dumps(row["field_types"], ensure_ascii=False, indent=2) + "\n```\n")
                        field_types_printed = True

                    basis = pm["answer_basis"]
                    cases_lines.append(
                        f"- **`{cid}`** | split=`{sp}` | kind=`{pm['case_kind']}` | conflict=`{pm['priority_conflict']}` | requires_kb=`{pm['requires_kb']}`\n"
                        f"  - **Prompt**：{row['prompt'].splitlines()[0]}\n"
                        f"  - **Expected**：`{json.dumps(row['expected'], ensure_ascii=False)}`\n"
                        f"  - **依据**：`{basis.get('basis_type')}` / `{basis.get('rule_id')}` | anchor=`{basis.get('anchor')}` | rationale={basis.get('rationale')}"
                    )

            block = (
                f"## 技能：{skill}（`{sname}`，24 题）\n\n"
                f"### 1. 正文规则原文：`{skill_md_rel}`\n\n"
                f"```markdown\n{skill_md_text}\n```\n\n"
                f"### 2. KB 盲区参考摘录（锚点：`{', '.join(anchors)}`）\n\n"
                + ("\n\n".join(kb_sections_md) if kb_sections_md else "(无 KB 摘录)")
                + "\n\n### 3. 全部 24 题明细（`train=5 / val=5 / holdout=14`）\n\n"
                + "\n".join(cases_lines)
            )
            skill_blocks.append(block)

        pack_sha = compute_batch_pack_sha256(batch_num, benchmark_version, batch_review_items)
        focus_bullets = "\n".join(f"- {x}" for x in BATCH_FOCUS_NOTES.get(batch_num, []))
        sample_id = batch_review_items[0]["case_id"]
        pack_filename = f"NEON_BATCH{batch_num}_{skills[0]}_to_{skills[-1]}.md"
        pack_path = out_dir / pack_filename

        header = f"""# `real_v4b` v2 独立答案审查自包含上传包 — 第 {batch_num} 批（5 套技能 / {len(batch_review_items)} 题）

- **基准版本**：`{benchmark_version}`
- **批次编号**：`Batch {batch_num} / 4`（涵盖：`{', '.join(skills)}`）
- **加密绑定哈希 (`pack_sha256`)**：`{pack_sha}`（导入脚本将用此哈希逐题校验本机落盘快照，1 字节漂移即拒收）
- **审查身份硬要求**：你必须以**独立非作者审查者**身份逐题核验；发现任何歧义、标准答案错配、无中生有的非 `not_applicable` 字段、泄密或与 `SKILL.md`/`references/` 冲突，**一律判 `"reject"`，严禁人情放水或盲签**。

---

## 一、逐题 6 项硬检清单
1. **题面唯一且无泄密**：仅凭场景事实即可唯一判定，无旧外壳/元提示/直泄结论，跨 split 无近义重复。
2. **三态严格合理**：凡题干未提及的正交维度必须为 `not_applicable`，凡已提及维度必须给出非 `not_applicable` 的准确取值。
3. **规则真值无误**：`expected` 与下方附带的 `SKILL.md` 及 KB 摘录严格一致，无自相矛盾。
4. **KB 盲区必要性（`k1_*`/`k2_*`）**：锚点在 KB 摘录中存在、不在 `SKILL.md` 正文、也不在 `prompt` 中，且缺该细则无法稳答。
5. **双规则优先冲突（`c1`/`c2`）**：同时包含核心红线违规与次级 KB 特征，题面未泄优先提示语且 `expected` 正确短路并如实标记次级维度。
6. **逐题独立结论**：必须覆盖本批全部 **{len(batch_review_items)}** 个 `case_id`，每题必须给出明确 `"approve"` 或 `"reject"` 及不少于 6 字的具体条款核验 `notes`。

## 二、本批重点复核风险点（对照 v1 退回项）
{focus_bullets}

## 三、严格输出格式（只输出下面这一个 JSON 代码块，不要省略任何 `case_id`）

> 为了防止网页端长输出截断或 64 位哈希抄错，**你只需在顶层抄写一次 `pack_sha256`**，在 `verdicts` 数组中逐题输出 `{len(batch_review_items)}` 条精简记录（`case_id`、`decision`、`notes`）；本机 `import_neon_reply_v4b.py` 会先校验 `pack_sha256` 再自动还原全部绑定哈希并走 `merge_review_batches_v4b.py` 合入。

```json
{{
  "schema": "wb.rsi.neon_compact_review.v1",
  "benchmark_version": "{benchmark_version}",
  "batch": {batch_num},
  "pack_sha256": "{pack_sha}",
  "reviewer": "NEON-High",
  "reviewed_at": "2026-12-31T11:00:00+00:00",
  "verdicts": [
    {{"case_id": "{sample_id}", "decision": "approve", "notes": "核对 SKILL.md 个人文件红线与三态 not_applicable 一致，无泄密"}}
  ]
}}
```

*(如存在任何 `"decision": "reject"` 项，可在 JSON 代码块之后另附简明《退回修补清单》，写出 `case_id`、错误字段、原文依据与建议修法。)*

---

"""
        full_md = header + "\n\n---\n\n".join(skill_blocks) + "\n"
        pack_path.write_text(full_md, encoding="utf-8", newline="\n")
        file_sha = hashlib.sha256(pack_path.read_bytes()).hexdigest()

        # Also emit exact batch template JSON (for desktop/local reviewers who prefer full format)
        tpl_path = out_dir / f"review_v4b_v2_batch{batch_num}.template.json"
        tpl_payload = {
            "schema": review_data.get("schema", "wb.rsi.answer_review.v1"),
            "benchmark_version": benchmark_version,
            "batch": batch_num,
            "pack_sha256": pack_sha,
            "items": batch_review_items,
        }
        tpl_path.write_text(json.dumps(tpl_payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

        manifest_batches.append({
            "batch": batch_num,
            "skills": skills,
            "case_count": len(batch_review_items),
            "pack_file": pack_filename,
            "pack_bytes": len(pack_path.read_bytes()),
            "pack_sha256": pack_sha,
            "file_sha256": file_sha,
            "template_file": tpl_path.name,
        })

    manifest_obj = {
        "schema": "wb.rsi.neon_upload_manifest.v1",
        "benchmark_version": benchmark_version,
        "total_batches": len(manifest_batches),
        "total_cases": sum(b["case_count"] for b in manifest_batches),
        "batches": manifest_batches,
    }
    (out_dir / "pack_manifest.json").write_text(
        json.dumps(manifest_obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n"
    )

    guide_lines = [
        "# 网页版 NEON 高 4 批快速投喂指南（直接拖拽上传）",
        "",
        "1. 每次开一个网页版 NEON 高对话，拖拽上传对应的 `NEON_BATCH{1..4}_*.md` 单文件（每份约 120–170 KB，已内置 5 套完整 `SKILL.md` + KB 锚点原文 + 120 题明细 + 绑定哈希）。",
        "2. 发送下面这句固定短指令：",
        "",
        "```text",
        "请严格按上传文件顶部的 6 项硬检清单与重点复核项，作为独立审查者逐题核验本批全部 120 题，严禁放水或省略任何 case_id；发现真值错误、歧义、泄密或三态不合理一律判 reject。最终只输出符合文件第三节格式的完整 JSON 代码块（含 pack_sha256 与全部 120 条 verdicts），如有 reject 项在 JSON 后单列退回修补清单。",
        "```",
        "",
        "3. 把 NEON 高的完整回复直接保存为 `D:\\rsi_rt_v4\\neon_replies\\batch1.md`（到 `batch4.md`），或直接贴回本对话，运行 `D:\\rsi_rt_v4\\ingest_neon_batches.ps1` 即可自动校验 `pack_sha256`、预演合入并生成退回审计报告。",
        "",
        "## 4 个上传包清单",
        "",
        "| 批次 | 上传文件名 | 大小 | 题数 | `pack_sha256` (前16位) |",
        "|---:|---|---:|---:|---|",
    ]
    for b in manifest_batches:
        guide_lines.append(
            f"| Batch {b['batch']} | `{b['pack_file']}` | {b['pack_bytes']/1024:.1f} KB | {b['case_count']} | `{b['pack_sha256'][:16]}` |"
        )
    (out_dir / "00_快速投喂指南.md").write_text("\n".join(guide_lines) + "\n", encoding="utf-8", newline="\n")

    return manifest_obj


def main() -> int:
    ap = argparse.ArgumentParser(description="Build 4 self-contained NEON upload packs for real_v4b v2.")
    ap.add_argument("--repo-root", default=str(REPO_ROOT))
    ap.add_argument("--out-dir", default=r"D:\rsi_rt_v4\neon_upload_packs")
    ap.add_argument("--no-full-kb-dir", action="store_true")
    args = ap.parse_args()
    res = build_neon_upload_packs(
        repo_root=Path(args.repo_root),
        out_dir=Path(args.out_dir),
        include_full_kb_dir=not args.no_full_kb_dir,
    )
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
