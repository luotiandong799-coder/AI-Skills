#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""failure_miner.py — 失败分类器（RSI 五段式 · 段①「发现问题」的前半）

职责：把一次评测的失败按类型拆开，避免把「基础设施错误 / 题面歧义」算成模型能力问题。
- 判分仍由 rsi_eval.score_case 唯一负责（本模块不判分，只分类 + 留证据）。
- 只读 train / val（可见集）；holdout 永远不进失败挖掘。
- 确定性分类零 API：TRUNCATED→infra_truncation；JSON_PARSE_FAIL→format_error；其余 error→infra_error；
  路由错选 → 可选 --judge-model 把「模型错 / 题面歧义 / 期望写错」分开（默认关闭，不调模型）。

用法：
  python _tools/eval/failure_miner.py --suite _tools/eval/suites/<suite> --skill-dir <技能目录> \
      --model deepseek-v4.1-flash-1214 [--judge-model qwen4-max] [--out <triage.json>] [--self-test]

输出：wb.rsi.failure_triage.v1 JSON（by_type 汇总 + 每条失败的类型/证据/建议动作）。
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import rsi_eval as R  # noqa: E402

SCHEMA = "wb.rsi.failure_triage.v1"
TYPES = ("model_error", "prompt_defect", "label_ambiguity", "expected_wrong",
         "infra_truncation", "infra_error", "format_error", "random_fluctuation")

ACTION = {
    "model_error": "挖题素材：可据此造同类变体题 / 改稿候选",
    "label_ambiguity": "人工复核题面，不计入模型能力，禁止据此改 description",
    "expected_wrong": "修正或废弃题目，不计入模型能力",
    "infra_truncation": "基础设施问题（max_tokens/截断），不计入模型能力",
    "infra_error": "基础设施问题（网络/HTTP/超时），不计入模型能力",
    "format_error": "输出格式不合规（JSON 解析失败），单列观察，不计入模型能力",
    "random_fluctuation": "多次复测后再定性",
    "prompt_defect": "提示/description 缺陷，可定位优化方向",
}

ADJ_SYS = ("你是「路由题面审计员」。只依据给出的技能 description 清单，判断用户请求的【唯一最佳】技能。\n"
           "你要回答的只有一件事：原期望答案 expected 是否明显最合适？模型选的 got 是否也有 description 依据？\n"
           "只输出一个 JSON 对象："
           "{\"verdict\":\"model_wrong|ambiguous|expected_wrong\",\"reason\":\"一句话\"}\n"
           "verdict 定义：model_wrong=期望答案明显最合适、模型选错（算模型能力问题）；"
           "ambiguous=期望合理但 got 也有 description 依据（题面歧义）；"
           "expected_wrong=期望答案本身不合理。")


def deterministic_type(res: dict) -> str | None:
    """确定性分类：只看 error / status，不调模型。"""
    err = res.get("error")
    if err:
        e = str(err)
        if "TRUNCATED" in e:
            return "infra_truncation"
        if e == "JSON_PARSE_FAIL":
            return "format_error"
        return "infra_error"
    return None


def collect_failures(suite_dir: Path, skill_dir: Path, model: str, workers: int = 4,
                     offline_runner=None) -> list[dict]:
    """只跑 train/val（绝不碰 holdout），收集失败条目。"""
    suite_dir = Path(suite_dir)
    live = (Path(skill_dir) / "SKILL.md").read_bytes().decode("utf-8")
    out: list[dict] = []
    for split in ("train", "val"):
        r = R.run_suite_cases(live, suite_dir, split, model, workers, offline_runner=offline_runner)
        cases = {c["id"]: c for c in R.load_json(suite_dir / f"{split}.json")}
        for res in r["results"]:
            if res["pass"]:
                continue
            c = cases[res["id"]]
            out.append({
                "suite": suite_dir.name, "split": split, "id": res["id"],
                "prompt": c.get("prompt", ""),
                "expected": c.get("expected"),
                "got": res.get("output") or {"raw": (res.get("raw") or "")[:200]},
                "error": res.get("error"),
                "mismatches": res.get("mismatches") or [],
            })
    return out


def adjudicate(item: dict, catalog: list[dict], judge_cfg: dict | None, votes: int = 3) -> dict:
    """让独立 judge 把路由错选分成 model_wrong / ambiguous / expected_wrong。

    同一输入重复投 votes 票（默认 3）：单票实测会抖（同一题 t4，20:37 判 model_error，
    20:50 判 label_ambiguity），所以取多数票；平票按 ambiguous（保守：不当成可挖的模型错）。
    """
    if judge_cfg is None:
        return {"verdict": None, "reason": "no judge model (adjudication skipped)", "votes": {}}
    lines = [f"- {x['name']}: {x['description']}" for x in catalog]
    exp = (item.get("expected") or {}).get("selected")
    got = (item.get("got") or {}).get("selected") if isinstance(item.get("got"), dict) else item.get("got")
    user = ("可用技能清单：\n" + "\n".join(lines) +
            f"\n\n用户请求：「{item['prompt']}」\n原期望答案：{exp}\n模型实际选择：{got}\n只输出 JSON。")
    msgs = [{"role": "system", "content": ADJ_SYS}, {"role": "user", "content": user}]
    tally: dict[str, int] = {}
    reasons: list[str] = []
    bad = 0
    for _ in range(max(1, int(votes))):
        raw, _usage, err = R.call_llm(msgs, judge_cfg, 2000)  # qwen4-max 是 reasoning 型，预算给足
        if err:
            bad += 1
            continue
        obj = R.parse_json_object(raw) or {}
        v = str(obj.get("verdict", "")).strip()
        if v not in ("model_wrong", "ambiguous", "expected_wrong"):
            bad += 1
            continue
        tally[v] = tally.get(v, 0) + 1
        if obj.get("reason"):
            reasons.append(str(obj.get("reason", ""))[:200])
    if not tally:
        return {"verdict": "unjudged", "reason": f"judge error: {bad} bad call(s)", "votes": tally}
    top_count = max(tally.values())
    winners = [k for k, n in tally.items() if n == top_count]
    verdict = winners[0] if len(winners) == 1 else "ambiguous"
    return {"verdict": verdict, "reason": reasons[0] if reasons else "", "votes": tally}


def mine(suite_dir: Path, skill_dir: Path, model: str, judge_model: str | None = None,
         workers: int = 4, offline_runner=None, judge_votes: int = 3) -> dict:
    """失败分类总入口（幂等、可复跑）。"""
    suite_dir = Path(suite_dir)
    spec = R.load_json(suite_dir / "spec.json") if (suite_dir / "spec.json").exists() else {}
    is_routing = spec.get("mode") == "routing"
    catalog = spec.get("catalog", []) if is_routing else []
    judge_cfg = None
    if judge_model:
        judge_cfg = R.load_model_cfg(judge_model) if offline_runner is None else {"id": judge_model}
    fails = collect_failures(suite_dir, skill_dir, model, workers, offline_runner)
    items: list[dict] = []
    by_type: dict[str, int] = {}
    for f in fails:
        t = deterministic_type(f)
        verdict = None
        if t is None and is_routing and judge_cfg is not None:
            adj = adjudicate(f, catalog, judge_cfg, votes=judge_votes)
            verdict = adj.get("verdict")
            t = {"model_wrong": "model_error", "ambiguous": "label_ambiguity",
                 "expected_wrong": "expected_wrong"}.get(str(verdict), None)
            f["judge_reason"] = adj.get("reason")
            f["judge_votes"] = adj.get("votes")
        if t is None:
            t = "model_error" if not f.get("error") else "infra_error"
            if is_routing and judge_cfg is None:
                t = "unclassified_routing_mismatch"
        f["type"] = t
        f["action"] = ACTION.get(t, "待人工判定")
        by_type[t] = by_type.get(t, 0) + 1
        items.append(f)
    rep = {"schema": SCHEMA, "created_at": dt.datetime.now().isoformat(timespec="seconds"),
           "suite": suite_dir.name, "model": model, "judge_model": judge_model,
           "total_failures": len(items), "by_type": by_type, "items": items,
           "actionable_model_failures": [x["id"] for x in items if x["type"] == "model_error"]}
    return rep


def self_test() -> int:
    ok = True

    def ck(name, cond):
        nonlocal ok
        print(("[PASS] " if cond else "[FAIL] ") + name)
        ok = ok and bool(cond)

    ck("deterministic_truncation", deterministic_type({"error": "TRUNCATED: finish_reason=length"}) == "infra_truncation")
    ck("deterministic_parse", deterministic_type({"error": "JSON_PARSE_FAIL"}) == "format_error")
    ck("deterministic_http", deterministic_type({"error": "HTTP 500"}) == "infra_error")
    ck("deterministic_none", deterministic_type({"pass": False, "error": None}) is None)

    it = {"prompt": "p", "expected": {"selected": "a"}, "got": {"selected": "b"}}
    cat = [{"name": "a", "description": "x"}, {"name": "b", "description": "y"}]
    orig_call = R.call_llm
    seq = iter([json.dumps({"verdict": "ambiguous", "reason": "r1"}),
                json.dumps({"verdict": "model_wrong", "reason": "r2"}),
                json.dumps({"verdict": "ambiguous", "reason": "r3"})])
    R.call_llm = lambda *a, **k: (next(seq), {}, None)  # type: ignore[assignment]
    try:
        adj = adjudicate(it, cat, {"id": "m"}, votes=3)
    finally:
        R.call_llm = orig_call  # type: ignore[assignment]
    ck("adjudicate_majority_vote", adj["verdict"] == "ambiguous" and adj["votes"] == {"ambiguous": 2, "model_wrong": 1})

    seq2 = iter([json.dumps({"verdict": "model_wrong"}),
                 json.dumps({"verdict": "ambiguous"})])
    R.call_llm = lambda *a, **k: (next(seq2), {}, None)  # type: ignore[assignment]
    try:
        adj2 = adjudicate(it, cat, {"id": "m"}, votes=2)
    finally:
        R.call_llm = orig_call  # type: ignore[assignment]
    ck("adjudicate_tie_is_ambiguous", adj2["verdict"] == "ambiguous")
    return 0 if ok else 1


def main() -> int:
    ap = argparse.ArgumentParser(description="失败分类器（只读 train/val；不判分）")
    ap.add_argument("--suite")
    ap.add_argument("--skill-dir")
    ap.add_argument("--model", default="deepseek-v4.1-flash-1214")
    ap.add_argument("--judge-model", default=None, help="可选：独立 judge（如 qwen4-max）把路由错选分成 模型错/歧义/期望错")
    ap.add_argument("--judge-votes", type=int, default=3, help="judge 重复投票次数（多数票；平票按 ambiguous）")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--out")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return self_test()
    if not args.suite or not args.skill_dir:
        ap.error("--suite 与 --skill-dir 必填（或 --self-test）")
    rep = mine(Path(args.suite), Path(args.skill_dir), args.model, args.judge_model, args.workers,
               judge_votes=args.judge_votes)
    if args.out:
        R.save_json(Path(args.out), rep)
    print(json.dumps({k: rep[k] for k in ("suite", "model", "judge_model", "total_failures", "by_type",
                                          "actionable_model_failures")}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())