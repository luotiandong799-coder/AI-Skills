#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""test_miner.py — 自动造题（受控 RSI 五段式 · 段② 前半）

只出「候选题」，绝不判自己出的题是否合格；合格性由独立验题器 test_validator.py 判。
- 输入：目标技能 + 候选目录（name/description 快照，来自某套 routing 套件的 catalog）
- 可选：--seed-failures <failure_triage.json>，把已知「模型错」的题当种子写同机理变体
- 输出：wb.rsi.test_candidates.v1（候选题，未验证）

用法：
  python _tools/eval/test_miner.py --suite _tools/eval/suites/<suite> --n 30 --out <cand.json>
  python _tools/eval/test_miner.py --self-test
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import rsi_eval as R  # noqa: E402

SCHEMA = "wb.rsi.test_candidates.v1"

MINER_SYS = ("你是「技能路由评测出题器」。你只负责出候选题，不负责判定题是否合格——"
             "合格性由独立验题流程判定。只输出一个合法 JSON 对象，不要解释、不要 Markdown 围栏。")
BODY_MINER_SYS = ("你是「技能正文执行评测出题器」。你只负责出候选题，不负责判定题是否合格——"
                  "合格性由独立验题流程判定。只输出一个合法 JSON 对象，不要解释、不要 Markdown 围栏。")


def _derive_target_from_suite(suite_dir: Path, spec: dict) -> str:
    t = str(spec.get("target") or "").strip()
    if t:
        return t
    m = re.match(r"^(?:route\d*|body_v\d+[a-z\d]*|real_v\d+[a-z\d]*)_(.+)$", suite_dir.name)
    if not m:
        raise ValueError(f"cannot derive target from suite name: {suite_dir.name}")
    return m.group(1)


def _body_schema(suite_dir: Path, spec: dict) -> tuple[list[str], dict]:
    fields = list(spec.get("fields") or [])
    field_types = dict(spec.get("field_types") or {})
    if fields and field_types:
        return fields, field_types
    for sp in ("train", "val", "holdout"):
        f = suite_dir / f"{sp}.json"
        if not f.exists():
            continue
        for c in R.load_json(f):
            if not fields:
                fields = list(c.get("fields") or [])
            for k, v in (c.get("field_types") or {}).items():
                field_types.setdefault(k, v)
            if fields and field_types:
                return fields, field_types
    if not fields:
        raise ValueError(f"body suite {suite_dir.name} has no fields/field_types to mine against")
    return fields, field_types


def build_body_miner_messages(target: str, skill_text: str, fields: list[str], field_types: dict,
                              n: int, seeds: list[dict] | None = None,
                              existing_prompts: list[str] | None = None) -> list[dict]:
    parts = [
        f"目标技能：{target}",
        "=== 技能正文开始 ===\n" + skill_text + "\n=== 技能正文结束 ===",
        "每题必须输出同一组字段：" + "、".join(f"{k}({field_types.get(k, '按技能规则确定')})" for k in fields),
    ]
    if existing_prompts:
        parts.append("已出过的题（禁止雷同）：\n" + "\n".join(f"- {p[:120]}" for p in existing_prompts[:15]))
    if seeds:
        sl = [f"- 题：「{str(s.get('prompt', ''))[:150]}」" for s in seeds[:10]]
        parts.append("已知失败种子（写同机理变体：换场景、换措辞，不要照抄原题）：\n" + "\n".join(sl))
    parts.append(
        f"请出 {n} 条新的中文场景题，要求：\n"
        "1) 每题是一个 15~160 字的自然业务场景，含足以按技能正文唯一判定的全部事实；\n"
        "2) 不要提到「技能」「正文」「规则编号」「这道题」等元词；\n"
        "3) expected 是对象，键必须与上述字段完全一致，值必须是技能正文明确规定的字面枚举/布尔值；\n"
        "4) 至少覆盖不同分支与边界陷阱（例如默认值/未命中兜底、例外条件、并列规则的优先级），不要出重复题；\n"
        "5) 每题附 why：一句「为什么 expected 唯一由正文决定」（≤40 字）。\n"
        '只输出 JSON：{"items":[{"prompt":"...","expected":{...},"why":"..."}]}'
    )
    return [{"role": "system", "content": BODY_MINER_SYS}, {"role": "user", "content": "\n\n".join(parts)}]


def parse_body_candidates(raw: str | None, fields: list[str]) -> list[dict]:
    obj = R.parse_json_object(raw)
    if not isinstance(obj, dict):
        return []
    items = obj.get("items")
    if not isinstance(items, list):
        return []
    out: list[dict] = []
    seen: set[str] = set()
    for it in items:
        if not isinstance(it, dict):
            continue
        p = re.sub(r"\s+", " ", str(it.get("prompt", "")).strip())
        exp = it.get("expected")
        if len(p) < 6 or p in seen or not isinstance(exp, dict):
            continue
        if any(k not in exp for k in fields):
            continue
        if any(not isinstance(exp.get(k), (str, bool, int, float)) for k in fields):
            continue
        seen.add(p)
        out.append({"prompt": p, "expected": {k: exp[k] for k in fields}, "why": str(it.get("why", ""))[:300]})
    return out


def _mine_body(suite_dir: Path, skill_dir: Path, spec: dict, n: int, model: str,
               seeds: list[dict] | None, offline_runner=None, chunk: int = 5) -> dict:
    target = _derive_target_from_suite(suite_dir, spec)
    fields, field_types = _body_schema(suite_dir, spec)
    skill_path = Path(skill_dir) / "SKILL.md"
    skill_text = skill_path.read_bytes().decode("utf-8")
    fm, body = R.split_frontmatter(skill_text)
    _ = fm
    existing = _load_existing_prompts(suite_dir)
    seen = list(existing)
    seen_ng = [R.ngrams(p) for p in existing]
    cands: list[dict] = []
    errors: list[str | None] = []
    usages: list[dict] = []
    remaining = max(1, int(n))
    guard = 0
    max_calls = max(12, (int(n) + chunk - 1) // chunk + 3)
    while remaining > 0 and guard < max_calls and len(cands) < n:
        guard += 1
        k = min(chunk, remaining)
        msgs = build_body_miner_messages(target, body, fields, field_types, k,
                                         seeds=seeds, existing_prompts=seen[-15:])
        if offline_runner is not None:
            raw, err, usage = offline_runner(msgs), None, {}
        else:
            cfg = R.load_model_cfg(model)
            raw, usage, err = R.call_llm(msgs, cfg, max(8000, min(20000, k * 2400)))
        errors.append(err)
        usages.append(usage)
        got = parse_body_candidates(raw, fields) if not err else []
        for c in got:
            ng = R.ngrams(c["prompt"])
            if c["prompt"] in seen or any(R.jaccard(ng, x) >= 0.78 for x in seen_ng):
                continue
            seen.append(c["prompt"])
            seen_ng.append(ng)
            cands.append(c)
        remaining = max(0, n - len(cands))
    return {"schema": SCHEMA, "created_at": dt.datetime.now().isoformat(timespec="seconds"),
            "suite": suite_dir.name, "target": target, "mode": "body_only", "fields": fields,
            "field_types": field_types, "model": model, "n_requested": n,
            "candidates": cands[:n], "llm_error": next((e for e in errors if e), None),
            "usage": {"calls": usages}}


def catalog_for_target(full_catalog: list[dict], target: str, k: int = 4) -> list[dict]:
    """target + 与它 description 最相近的 k 个邻居（4-gram Jaccard，确定性排序）。"""
    by = {c["name"]: c for c in full_catalog}
    if target not in by:
        raise ValueError(f"target {target!r} not in catalog ({len(full_catalog)} items)")
    tg = R.ngrams(str(by[target].get("description", "")))
    sims = []
    for c in full_catalog:
        if c["name"] == target:
            continue
        sims.append((R.jaccard(tg, R.ngrams(str(c.get("description", "")))), c["name"]))
    sims.sort(key=lambda x: (-x[0], x[1]))
    return [by[target]] + [by[n] for _s, n in sims[:k]]


def _load_existing_prompts(suite_dir: Path, limit: int = 20) -> list[str]:
    out: list[str] = []
    for sp in R.SPLITS:
        f = suite_dir / f"{sp}.json"
        if f.exists():
            try:
                for c in R.load_json(f):
                    out.append(str(c.get("prompt", "")))
            except Exception:  # noqa: BLE001
                pass
    return out[:limit]


def build_miner_messages(target: str, catalog: list[dict], n: int,
                         seeds: list[dict] | None = None,
                         existing_prompts: list[str] | None = None) -> list[dict]:
    by = {c["name"]: c for c in catalog}
    lines = "\n".join(f"- {c['name']}: {c.get('description', '')}" for c in catalog)
    parts = [
        f"目标技能：{target}\n目标 description：{by.get(target, {}).get('description', '')}",
        "候选目录（评分时模型只能看到下列 name + description）：\n" + lines,
    ]
    if existing_prompts:
        ex = "\n".join(f"- {p[:120]}" for p in existing_prompts[:15])
        parts.append("已出过的题（禁止雷同；4-gram Jaccard ≥0.78 会被验题器判重）：\n" + ex)
    if seeds:
        sl = []
        for s in seeds[:10]:
            sl.append(f"- 题：「{str(s.get('prompt', ''))[:150]}」 期望={s.get('expected_sel', '?')} 模型却选={s.get('got_sel', '?')}")
        parts.append("已知失败种子（写同机理变体：换场景、换措辞，不要照抄原题）：\n" + "\n".join(sl))
    parts.append(
        f"请出 {n} 条新的用户请求题，要求：\n"
        "1) 每题是一个用户口吻的自然请求（10~120 字），不出现「技能」「路由」等元词，不照抄 description；\n"
        "2) 每题必须有唯一最佳答案，expected 必须是候选目录里的 name 或 none；\n"
        f"3) 配比：expected=目标技能 ≥{max(1, n // 2)} 条；expected=目录其他技能 ≥{max(1, n // 4)} 条；expected=none ≥2 条；\n"
        "4) 【难度】只出「边界陷阱题」：题面要埋邻近技能的典型关键词或场景（粗心模型会顺手选邻居），"
        "但把各条 description 的「适用 / 不适用（转 …）」边界读完后答案只能唯一；"
        "题面【不许】自己写排除句（如「别用 pywinauto」「不用打开微信」「不要选联系人」「只发纯文本」「不是给某个好友」），"
        "也不能把 description 的原话抄进题面——唯一性必须靠 description 的边界句来判；"
        "优先出「看着像目标技能、但按 description 的「不适用」条其实不适用」的题（expected=none 或目录里别的技能）；"
        "「题面原词直接命中 description」的送分题不要出（验题器会用基线模型实跑，太易直接弃，too_easy）；\n"
        "5) 每题附 why：一句「为什么这是唯一最佳、其他为什么不行」（≤30 字）。\n"
        '只输出 JSON：{"items":[{"prompt":"...","expected":"...","why":"..."}]}'
    )
    return [{"role": "system", "content": MINER_SYS}, {"role": "user", "content": "\n\n".join(parts)}]


def parse_candidates(raw: str | None, names: set[str]) -> list[dict]:
    obj = R.parse_json_object(raw)
    if not isinstance(obj, dict):
        return []
    items = obj.get("items")
    if not isinstance(items, list):
        return []
    out: list[dict] = []
    seen: set[str] = set()
    for it in items:
        if not isinstance(it, dict):
            continue
        p = re.sub(r"\s+", " ", str(it.get("prompt", "")).strip())
        e = str(it.get("expected", it.get("selected", ""))).strip()
        if len(p) < 6 or p in seen:
            continue
        if e not in names and e != "none":
            continue
        seen.add(p)
        out.append({"prompt": p, "expected": e, "why": str(it.get("why", ""))[:300]})
    return out


def mine(suite_dir: Path, skill_dir: Path, n: int, model: str, seeds: list[dict] | None = None,
         catalog_k: int = 4, offline_runner=None, out_path: Path | None = None,
         chunk: int = 5) -> dict:
    """读 catalog → 选小目录 → 分批 LLM 出题 → 解析（不验证）。分批避免单次输出被 max_tokens 截断。"""
    suite_dir = Path(suite_dir)
    spec = R.load_json(suite_dir / "spec.json")
    full = spec.get("catalog") or []
    if spec.get("mode") != "routing" or not full:
        # 正文执行（body_only）套件：按技能正文 + 固定字段契约出同构场景题
        rep = _mine_body(suite_dir, Path(skill_dir), spec, n, model, seeds,
                         offline_runner=offline_runner, chunk=chunk)
        if out_path:
            R.save_json(Path(out_path), rep)
        return rep
    m = re.match(r"^route\d*_(.+)$", suite_dir.name)
    if not m:
        raise ValueError(f"cannot derive target from suite name: {suite_dir.name}")
    target = m.group(1)
    catalog = catalog_for_target(full, target, k=catalog_k)
    names = {c["name"] for c in catalog}
    existing = _load_existing_prompts(suite_dir)
    seen = list(existing)
    seen_ng = [R.ngrams(p) for p in existing]
    cands: list[dict] = []
    errors: list[str | None] = []
    usages: list[dict] = []
    remaining = max(1, int(n))
    guard = 0
    # 上限跟着 n 走：原来写死 12 → n=72 只跑到 60 条就停（真跑踩到）
    max_calls = max(12, (int(n) + chunk - 1) // chunk + 3)
    while remaining > 0 and guard < max_calls and len(cands) < n:
        guard += 1
        k = min(chunk, remaining)
        msgs = build_miner_messages(target, catalog, k, seeds=seeds, existing_prompts=seen[-15:])
        if offline_runner is not None:
            raw, err, usage = offline_runner(msgs), None, {}
        else:
            cfg = R.load_model_cfg(model)
            # deepseek-v4.1-flash-1214 带 reasoning（实测 5 题要 ~4900 completion tokens，其中大半是思考），
            # 3000/6000 都会被 finish_reason=length 截断 → 给足预算（max_tokens 只是上限，不额外花钱）
            raw, usage, err = R.call_llm(msgs, cfg, max(12000, min(20000, k * 2400)))
        errors.append(err)
        usages.append(usage)
        got = parse_candidates(raw, names) if not err else []
        for c in got:
            ng = R.ngrams(c["prompt"])
            if c["prompt"] in seen or any(R.jaccard(ng, x) >= 0.78 for x in seen_ng):
                continue
            seen.append(c["prompt"])
            seen_ng.append(ng)
            cands.append(c)
        remaining = max(0, n - len(cands))
    rep = {"schema": SCHEMA, "created_at": dt.datetime.now().isoformat(timespec="seconds"),
           "suite": suite_dir.name, "target": target, "model": model, "n_requested": n,
           "catalog": catalog, "candidates": cands[:n], "llm_error": next((e for e in errors if e), None),
           "usage": {"calls": usages}}
    if out_path:
        R.save_json(Path(out_path), rep)
    return rep


def self_test() -> int:
    ok = True

    def ck(name, cond):
        nonlocal ok
        print(("[PASS] " if cond else "[FAIL] ") + name)
        ok = ok and bool(cond)

    cat = [{"name": "a-skill", "description": "处理 alpha 事务的流程 适用：alpha 请求 不适用：beta"},
           {"name": "b-skill", "description": "处理 beta 事务的流程 适用：beta 请求 不适用：alpha"},
           {"name": "c-skill", "description": "完全无关的画画技能"},
           {"name": "d-skill", "description": "写周报的技能"}]
    sub = catalog_for_target(cat, "a-skill", k=1)
    ck("catalog_for_target_keeps_target_first", sub[0]["name"] == "a-skill")
    ck("catalog_for_target_picks_neighbor", sub[1]["name"] == "b-skill" and len(sub) == 2)
    msgs = build_miner_messages("a-skill", sub, 12)
    ck("miner_messages_have_catalog_and_json_contract",
       "a-skill" in msgs[1]["content"] and "items" in msgs[1]["content"])
    raw = json.dumps({"items": [
        {"prompt": "帮我处理一下 alpha 的那件事", "expected": "a-skill", "why": "只有 a 说 alpha"},
        {"prompt": "帮我处理一下 alpha 的那件事", "expected": "a-skill", "why": "dup"},
        {"prompt": "帮我画一张猫的简笔画", "expected": "c-skill", "why": "ok"},
        {"prompt": "x", "expected": "a-skill", "why": "too short"},
        {"prompt": "随便一个请求", "expected": "not-in-catalog", "why": "bad label"},
        {"prompt": "今天天气怎么样啊", "expected": "none", "why": "none ok"},
    ]}, ensure_ascii=False)
    parsed = parse_candidates(raw, {"a-skill", "b-skill", "c-skill", "d-skill"})
    ck("parse_candidates_dedupes_and_filters", len(parsed) == 3 and parsed[2]["expected"] == "none")
    ck("parse_candidates_allow_none", any(p["expected"] == "none" for p in parsed))
    body_raw = json.dumps({"items": [
        {"prompt": "月报要按本地日历日统计花费，但没有给时区", "expected": {"tz_policy": "require_iana_timezone"}, "why": "ok"},
        {"prompt": "月报要按本地日历日统计花费，但没有给时区", "expected": {"tz_policy": "require_iana_timezone"}, "why": "dup"},
        {"prompt": "太短", "expected": {"tz_policy": "require_iana_timezone"}, "why": "too short"},
        {"prompt": "缺少一个字段的题面示例", "expected": {}, "why": "missing field"},
    ]}, ensure_ascii=False)
    bparsed = parse_body_candidates(body_raw, ["tz_policy"])
    ck("parse_body_candidates_requires_all_fields", len(bparsed) == 1 and bparsed[0]["expected"]["tz_policy"] == "require_iana_timezone")
    return 0 if ok else 1


def main() -> int:
    ap = argparse.ArgumentParser(description="自动造题器（只出候选题，不判合格）")
    ap.add_argument("--suite")
    ap.add_argument("--skill-dir")
    ap.add_argument("--n", type=int, default=30)
    ap.add_argument("--model", default="deepseek-v4.1-flash-1214")
    ap.add_argument("--catalog-k", type=int, default=4)
    ap.add_argument("--seed-failures", help="failure_triage JSON（取 actionable_model_failures 当种子）")
    ap.add_argument("--out")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return self_test()
    if not args.suite or not args.skill_dir:
        ap.error("--suite 与 --skill-dir 必填（或 --self-test）")
    seeds = None
    if args.seed_failures:
        tri = R.load_json(Path(args.seed_failures))
        act = set(tri.get("actionable_model_failures") or [])
        seeds = [{"prompt": it["prompt"], "expected_sel": (it.get("expected") or {}).get("selected"),
                  "got_sel": (it.get("got") or {}).get("selected") if isinstance(it.get("got"), dict) else it.get("got")}
                 for it in tri.get("items", []) if it.get("id") in act]
    rep = mine(Path(args.suite), Path(args.skill_dir), args.n, args.model, seeds=seeds,
               catalog_k=args.catalog_k, out_path=Path(args.out) if args.out else None)
    print(json.dumps({"target": rep["target"], "n_requested": rep["n_requested"],
                      "n_candidates": len(rep["candidates"]), "llm_error": rep["llm_error"]},
                     ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())