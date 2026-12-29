#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""千问 Token Plan 决策模型（decision-model）薄封装。

用途：批量结构化判定（分类 / 打分 / 是否概率），一次请求并行多条，
输出纯 JSON（choice / confidence / probabilities），无自然语言包裹。

不接入 models.json 的原因：它是 /compatible-mode/v1/systemone 专用端点，
返回 answers 而非 choices[].message，WorkBuddy 聊天模型协议不兼容。

用法：
  # 1) 直接传请求体
  python decision_model.py --json '{"state":{...},"questions":{...}}'
  # 2) 从文件读
  python decision_model.py --file req.json
  # 3) 命令行快速模式：多条文本二分类
  python decision_model.py --items a.txt --criteria '{"pass":"正常","spam":"广告"}'

字段参考：model 固定 decision-model；question type 支持 choice/noul/score。
密钥由 key= 参数、环境变量 QWEN_TP_KEY 或本机 ~/.dsh/.credentials.yaml 的 QWEN_TOKEN_PLAN_CN_API_KEY 提供（2026-12-30 移除硬编码 Key，§0.6 密钥不入仓）。
"""
import argparse
import json
import os
import pathlib
import sys
import urllib.error
import urllib.request

ENDPOINT = "https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/systemone"
DEFAULT_KEY = ""  # 不内置明文密钥，统一走 _resolve_key()


def _local_credential_key():
    cred = pathlib.Path.home() / ".dsh" / ".credentials.yaml"
    try:
        lines = cred.read_text("utf-8").splitlines()
    except OSError:
        return ""
    in_refs = False
    for ln in lines:
        s = ln.strip()
        if s == "refs:":
            in_refs = True
            continue
        if in_refs:
            if ln and not ln.startswith(" "):
                break
            if s.startswith("QWEN_TOKEN_PLAN_CN_API_KEY:"):
                return s.split(":", 1)[1].strip().strip('"').strip("'")
    return ""


def _resolve_key(key=None):
    k = key or os.environ.get("QWEN_TP_KEY") or os.environ.get("QWEN_TOKEN_PLAN_CN_API_KEY") or _local_credential_key()
    if not k:
        raise RuntimeError("缺少千问 Token Plan 密钥：请设置环境变量 QWEN_TP_KEY、传 key=... 或在 ~/.dsh/.credentials.yaml 配置 QWEN_TOKEN_PLAN_CN_API_KEY")
    return k


def call(payload, key=None, timeout=120):
    key = _resolve_key(key)
    payload.setdefault("model", "decision-model")
    req = urllib.request.Request(
        ENDPOINT,
        json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        {
            "Authorization": "Bearer " + key,
            "Content-Type": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "ignore")[:500]
        hint = {401: "检查 API Key", 422: "请求体校验失败，看返回字段"}.get(
            e.code, "退避后重试" if e.code in (429, 529) else "见返回正文"
        )
        raise SystemExit("HTTP %s: %s (%s)" % (e.code, body, hint))


def build_from_items(path, criteria, instructions):
    with open(path, encoding="utf-8") as f:
        lines = [ln.strip() for ln in f if ln.strip()]
    state = {"items": [{"id": i + 1, "text": t} for i, t in enumerate(lines)]}
    qs = {}
    for i in range(len(lines)):
        qs["c%d" % (i + 1)] = {
            "type": "choice",
            "instructions": (instructions or "`items` 中 id 为 {id} 的条目属于哪一类？").format(
                id=i + 1
            ),
            "criteria": criteria,
        }
    return {"state": state, "questions": qs}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", help="完整请求体 JSON 字符串")
    ap.add_argument("--file", help="请求体 JSON 文件路径")
    ap.add_argument("--items", help="多条文本文件，每行一条")
    ap.add_argument("--criteria", help='二分类标准，如 {"pass":"正常","spam":"广告"}')
    ap.add_argument("--instructions", help="问题模板，可用 {id} 占位")
    ap.add_argument("--key", help="覆盖套餐 Key")
    ap.add_argument("--raw", action="store_true", help="输出原始返回而非精简结果")
    a = ap.parse_args()

    if a.json:
        payload = json.loads(a.json)
    elif a.file:
        with open(a.file, encoding="utf-8") as f:
            payload = json.load(f)
    elif a.items:
        payload = build_from_items(a.items, json.loads(a.criteria), a.instructions)
    else:
        ap.error("需 --json / --file / --items 之一")

    res = call(payload, a.key)
    if a.raw:
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return

    answers = res.get("answers", {})
    out = {}
    for k, v in answers.items():
        row = {"type": v.get("type")}
        if "choice" in v:
            row["choice"] = v["choice"]
        if "noul" in v:
            row["noul"] = round(v["noul"], 4)
        if "score" in v:
            row["score"] = round(v["score"], 3)
        if "confidence" in v:
            row["confidence"] = round(v["confidence"], 4)
        out[k] = row
    print(json.dumps(out, ensure_ascii=False, indent=2))
    usage = res.get("usage", {})
    if usage:
        print("# tokens=%s latency=%sms" % (usage.get("input_tokens"), res.get("latency_ms")),
              file=sys.stderr)


if __name__ == "__main__":
    main()
