#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""rsi_loop.py — 受控 RSI 主循环（五段式 · 段⑤）

读历史 → 失败分类（failure_miner）→ 自动造题（test_miner）→ 独立验题（test_validator）
→ 动态挑战集 → 自动改稿（rsi_eval.auto_mutate）→ 独立门禁判决（rsi_eval.promote，默认 dry-run）
→ 记录 → 下一轮 / 停止条件。

不放松任何既有门禁：holdout 零退化、alpha=0.05、--apply 仍需 --approve-by、CAS+回滚照旧。
停止条件（同类：AgentDevel stopping / hiveloom budget）：达轮数上限、生成/验证不足、
连续被门禁拒绝 ≥ max_rejects、改稿失败、或已晋升。

用法：
  python _tools/eval/rsi_loop.py --skill-dir <skill> --suite _tools/eval/suites/<route-suite> --rounds 1 --n 24
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
import types
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import rsi_eval as R  # noqa: E402
import failure_miner as FM  # noqa: E402
import test_miner as TM  # noqa: E402
import test_validator as TV  # noqa: E402

CHALLENGE_ROOT = HERE / "challenge_suites"
LOOP_LEDGER = HERE / "ledger" / "loop_runs.jsonl"
LOOP_ART = HERE / "ledger" / "loop_artifacts"


def _save_artifact(ts: str, name: str, obj: dict) -> str:
    """把本轮的候选题 / 验题报告落盘（排障与审计用，不参与门禁）。"""
    d = LOOP_ART / ts
    d.mkdir(parents=True, exist_ok=True)
    p = d / name
    R.save_json(p, obj)
    return str(p)


def append_loop_ledger(entry: dict) -> None:
    LOOP_LEDGER.parent.mkdir(parents=True, exist_ok=True)
    with open(LOOP_LEDGER, "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")


def seeds_from_triage(tri: dict) -> list[dict]:
    """只拿 model_error 当种子（label_ambiguity 不是能力缺口）。"""
    act = set(tri.get("actionable_model_failures") or [])
    out = []
    for it in tri.get("items", []):
        if it.get("id") in act or it.get("type") == "model_error":
            got = it.get("got")
            g = got.get("selected") if isinstance(got, dict) else got
            exp = it.get("expected")
            e = exp.get("selected") if isinstance(exp, dict) else exp
            out.append({"prompt": it.get("prompt", ""), "expected_sel": e, "got_sel": g})
    return out


def _gate_summary(rep: dict) -> list[dict]:
    out = []
    for g in rep.get("gates", []):
        if isinstance(g, dict):
            out.append({"stage": g.get("stage"), "pass": g.get("pass")})
        else:
            out.append({"stage": str(g)[:120]})
    return out


def resolve_min_holdout(args) -> int:
    mh = getattr(args, "min_holdout", None)
    if mh is not None:
        return int(mh)
    return 12 if str(getattr(args, "mutation_level", "V1")).upper() == "V2" else 0


def run_round(args, rnd: int) -> dict:
    skill_dir = Path(args.skill_dir).resolve()
    seed_suite = Path(args.suite).resolve()
    skill_text = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
    ts = dt.datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:19]
    exp_id = str(uuid.uuid4())
    mlevel = str(getattr(args, "mutation_level", "V1")).upper()
    rec: dict = {"round": rnd, "started_at": dt.datetime.now().isoformat(timespec="seconds"),
                 "experiment_id": exp_id, "mutation_operator": mlevel, "steps": {}}

    pre_suite = getattr(args, "challenge_suite", None)
    if pre_suite:
        # 接入预先建好并完成基线难度校准的正文/行为挑战集（跳过 routing 专用造题链）
        suite_dir = Path(pre_suite).resolve()
        aud = R.audit_suite(suite_dir)
        counts = {sp: len(R.load_json(suite_dir / f"{sp}.json")) if (suite_dir / f"{sp}.json").exists() else 0
                  for sp in ("train", "val", "holdout")}
        rec["steps"]["challenge_suite"] = {"suite_dir": str(suite_dir), "counts": counts, "audit_pass": aud["pass"],
                                           "audit_reasons": aud["reasons"], "preset": True}
        if not aud["pass"]:
            rec["outcome"] = "stop_suite_audit_failed"
            return rec
    else:
        tri = FM.mine(seed_suite, skill_dir, args.model, args.judge_model, args.workers,
                      judge_votes=getattr(args, "judge_votes", 3))
        rec["steps"]["triage"] = {"total_failures": tri["total_failures"], "by_type": tri["by_type"],
                                  "actionable": tri["actionable_model_failures"]}
        seeds = seeds_from_triage(tri)

        cand = TM.mine(seed_suite, skill_dir, args.n, args.model, seeds=seeds, catalog_k=args.catalog_k)
        rec["steps"]["mine"] = {"target": cand["target"], "n_candidates": len(cand["candidates"]),
                                "llm_error": cand.get("llm_error"),
                                "artifact": _save_artifact(ts, f"r{rnd}_candidates.json", cand)}
        if not cand["candidates"]:
            rec["outcome"] = "stop_mine_empty"
            return rec

        val = TV.validate(cand["candidates"], cand["catalog"], skill_text, args.model, args.judge_model,
                          trials=args.trials)
        from collections import Counter
        rc_counter = Counter(r["reason"].split(":")[0] for r in val["rejected"])
        rec["steps"]["validate"] = {"total": val["total_candidates"], "accepted": val["counts"]["accepted"],
                                    "rejected": val["counts"]["rejected"], "reject_kinds": dict(rc_counter),
                                    "artifact": _save_artifact(ts, f"r{rnd}_validation.json", val)}
        if len(val["accepted"]) < args.min_accepted:
            rec["outcome"] = f"stop_too_few_accepted({len(val['accepted'])}<{args.min_accepted})"
            return rec

        suite_dir = CHALLENGE_ROOT / dt.datetime.now().strftime("%Y%m%d_%H%M%S") / f"route_{cand['target']}"
        asm = TV.assemble_challenge_suite(val["accepted"], cand["catalog"], cand["target"], suite_dir)
        rec["steps"]["challenge_suite"] = asm
        if not asm["audit_pass"]:
            rec["outcome"] = "stop_suite_audit_failed"
            return rec

    mut = R.auto_mutate(skill_dir, suite_dir, args.model, args.proposer_model, args.workers,
                        args.max_attempts, args.max_edits,
                        mutation_level=mlevel, mutate_max_tokens=int(getattr(args, "mutate_max_tokens", 8000)),
                        experiment_id=exp_id)
    rec["steps"]["mutate"] = {"status": mut.get("status"), "candidate_path": mut.get("candidate_path"),
                              "candidate_sha256": mut.get("candidate_sha256"), "last_error": mut.get("last_error"),
                              "modified_sections": mut.get("modified_sections"),
                              "dataset_version": mut.get("dataset_version"),
                              "visible_failures": (mut.get("visible_failures") or {}).get("count")}
    if not mut.get("candidate_path"):
        rec["outcome"] = f"stop_mutate_{mut.get('status')}"
        rec["finished_at"] = dt.datetime.now().isoformat(timespec="seconds")
        return rec

    min_holdout = resolve_min_holdout(args)
    pa = types.SimpleNamespace(
        skill_dir=str(skill_dir), candidate=mut["candidate_path"], suite=str(suite_dir),
        model=args.model, workers=args.workers, alpha=args.alpha, max_lost=args.max_lost,
        min_net_gain=args.min_net_gain, val_max_lost=args.val_max_lost,
        val_min_net_gain=args.val_min_net_gain, retention_min=args.retention_min,
        max_growth=args.max_growth, gate_split="val", apply=bool(args.apply),
        approve_by=args.approve_by, answer_model_label=None,
        baseline_answers=None, candidate_answers=None,
        experiment_id=exp_id, mutation_level=mlevel, hypothesis=mut.get("hypothesis"),
        strict_holdout=bool(getattr(args, "strict_holdout", False)), min_holdout=min_holdout,
        num_comparisons=int(getattr(args, "num_comparisons", 1) or 1), gate_relaxed=False)
    rc, rep = R.promote(pa)
    rec["steps"]["promote"] = {"rc": rc, "decision": rep.get("decision"), "applied": rep.get("applied"),
                               "experiment_summary": rep.get("experiment_summary"), "gates": _gate_summary(rep)}
    if rep.get("rolled_back"):
        rec["outcome"] = "rolled_back"
    elif rep.get("applied"):
        rec["outcome"] = "promoted"
    elif rc == 0:
        rec["outcome"] = "proposed_pass"
    elif rc in (7, 8):
        rec["outcome"] = f"stop_holdout_guard_rc{rc}"
    else:
        rec["outcome"] = f"rejected_rc{rc}"
    rec["finished_at"] = dt.datetime.now().isoformat(timespec="seconds")
    return rec


def run_loop(args) -> dict:
    mlevel = str(getattr(args, "mutation_level", "V1")).upper()
    min_holdout = resolve_min_holdout(args)
    args.min_holdout = min_holdout
    # V2 预检：目标卷若为 routing（模型看不到正文），零 LLM 调用直接停止
    target_for_v2 = Path(getattr(args, "challenge_suite", None) or args.suite).resolve()
    spec_p = target_for_v2 / "spec.json"
    spec0 = R.load_json(spec_p) if spec_p.exists() else {}
    if mlevel == "V2" and spec0.get("mode") == "routing":
        return {"rounds_run": 0, "stop_reason": "stop_v2_routing_body_invisible",
                "milestone": R.v2_milestone_status(), "history": []}

    history: list[dict] = []
    consecutive_rejects = 0
    stop_reason = "max_rounds"
    for r in range(1, args.rounds + 1):
        rec = run_round(args, r)
        history.append(rec)
        pr = (rec.get("steps", {}).get("promote") or {})
        es = pr.get("experiment_summary") or {}
        append_loop_ledger({"ts": rec["started_at"], "round": r, "outcome": rec.get("outcome"),
                            "experiment_id": rec.get("experiment_id"), "mutation_operator": mlevel,
                            "p_value": es.get("p_value"), "regression_count": es.get("regression_count"),
                            "decision": pr.get("decision"), "suite": (rec.get("steps", {}).get("challenge_suite") or {}).get("suite_dir"),
                            "steps": {k: (v if not isinstance(v, dict) or len(json.dumps(v, ensure_ascii=False)) < 2000
                                          else {"summary": "see loop ledger"}) for k, v in rec["steps"].items()}})
        out = rec.get("outcome", "")
        if out in ("promoted", "proposed_pass"):
            stop_reason = out
            break
        if out.startswith("stop_") or out == "rolled_back":
            stop_reason = out
            break
        if out.startswith("rejected_rc"):
            consecutive_rejects += 1
            if consecutive_rejects >= args.max_rejects:
                stop_reason = f"max_consecutive_rejects({consecutive_rejects})"
                break
    return {"rounds_run": len(history), "stop_reason": stop_reason, "milestone": R.v2_milestone_status(), "history": history}


def main() -> int:
    ap = argparse.ArgumentParser(description="受控 RSI 主循环（五段式）")
    ap.add_argument("--skill-dir", required=True)
    ap.add_argument("--suite", required=True)
    ap.add_argument("--rounds", type=int, default=1)
    ap.add_argument("--n", type=int, default=24)
    ap.add_argument("--catalog-k", type=int, default=4)
    ap.add_argument("--model", default="deepseek-v4.1-flash-1214")
    ap.add_argument("--judge-model", default="qwen4-max")
    ap.add_argument("--judge-votes", type=int, default=3, help="失败分类 judge 重复票数（多数票；平票按 ambiguous）")
    ap.add_argument("--proposer-model", default=None)
    ap.add_argument("--trials", type=int, default=1)
    ap.add_argument("--min-accepted", type=int, default=12)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--max-attempts", type=int, default=3)
    ap.add_argument("--max-edits", type=int, default=2)
    ap.add_argument("--max-rejects", type=int, default=2)
    ap.add_argument("--alpha", type=float, default=0.05)
    ap.add_argument("--max-lost", type=int, default=0)
    ap.add_argument("--min-net-gain", type=int, default=1)
    ap.add_argument("--val-max-lost", type=int, default=0)
    ap.add_argument("--val-min-net-gain", type=int, default=-99)
    ap.add_argument("--retention-min", type=float, default=0.8)
    ap.add_argument("--max-growth", type=float, default=0.2)
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--approve-by", default=None)
    ap.add_argument("--mutation-level", choices=["V1", "V2"], default="V1")
    ap.add_argument("--mutate-max-tokens", type=int, default=8000)
    ap.add_argument("--min-holdout", type=int, default=None, help="跑 holdout 前最低题量预检；默认 V2=12、V1=0（保持原行为）")
    ap.add_argument("--strict-holdout", action="store_true")
    ap.add_argument("--num-comparisons", type=int, default=1)
    ap.add_argument("--challenge-suite", default=None, help="预建且已过基线难度校准的挑战集目录（跳过 routing 造题链）")
    args = ap.parse_args()
    res = run_loop(args)
    print(json.dumps({"rounds_run": res["rounds_run"], "stop_reason": res["stop_reason"],
                      "outcomes": [h.get("outcome") for h in res["history"]],
                      "milestone": res.get("milestone")}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())