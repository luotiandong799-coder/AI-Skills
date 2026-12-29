#!/usr/bin/env python3
"""百炼路由自检：判死「把生图/TTS 当 MCP 调」与「URL 当成果」两类错。

用法：
  python3 scripts/dashscope_route_check.py --self-test
  python3 scripts/dashscope_route_check.py --plan plan.json      # 0=无违例，1=有违例
plan 形如 {"requests":[{"service":"...","url":"...","headers":{},"body":{},"poll_url":"","stream":false,"delivery":{"download":true,"reported":"path"}}]}
"""

import argparse
import json
import sys

MCP_SERVICES = {"EnhancedSearch", "WebSearch", "WebFetch", "WebParser", "CodeInterpreter"}
IMAGE_SERVICES = {"TextToImage", "WanTextToImage", "QwenImage"}
TTS_SERVICES = {"TTS", "QwenTTS", "CosyVoice"}
MCP_PREFIX = "/api/v1/mcps/"
AIGC_PREFIX = "/api/v1/services/aigc/"
TASK_PREFIX = "/api/v1/tasks/"
TTS_TEXT_LIMIT = 600
IMG_ENDPOINTS = ("/api/v1/services/aigc/text2image/image-synthesis",
                 "/api/v1/services/aigc/image-generation/generation")
TTS_ENDPOINT = "/api/v1/services/aigc/multimodal-generation/generation"


def _h(headers, name):
    for k, v in (headers or {}).items():
        if k.lower() == name.lower():
            return str(v)
    return None


def audit(plan):
    """返回 (violations, summary)。violations 形如 [(code, idx, detail)]。"""
    bad = []
    if not isinstance(plan, dict) or not isinstance(plan.get("requests"), list) or not plan["requests"]:
        return [("PLAN_INVALID", -1, "需要 {\"requests\": [ ... ]}")], {}
    counts = {"mcp": 0, "image": 0, "tts": 0}
    for i, r in enumerate(plan["requests"]):
        if not isinstance(r, dict):
            bad.append(("REQUEST_INVALID", i, "request 必须是对象"))
            continue
        svc = r.get("service")
        url = str(r.get("url") or "")
        if svc in MCP_SERVICES:
            counts["mcp"] += 1
            if MCP_PREFIX not in url:
                bad.append(("MCP_PATH_WRONG", i, "搜索/解析类必须走 %s<S>/mcp" % MCP_PREFIX))
            if not _h(r.get("headers"), "MCP-Protocol-Version") and r.get("expect_session", False):
                bad.append(("MCP_VERSION_HEADER_MISSING", i, "带会话的请求缺 MCP-Protocol-Version"))
        elif svc in IMAGE_SERVICES:
            counts["image"] += 1
            if MCP_PREFIX in url:
                bad.append(("MCP_PATH_FOR_MEDIA", i, "生图不在 MCP 路径，改 %s" % AIGC_PREFIX))
            elif not url.endswith(IMG_ENDPOINTS):
                bad.append(("IMAGE_ENDPOINT_WRONG", i, "应为 text2image/image-synthesis 或 image-generation/generation"))
            if str(_h(r.get("headers"), "X-DashScope-Async") or "").lower() != "enable":
                bad.append(("ASYNC_HEADER_MISSING", i, "缺 X-DashScope-Async: enable 会报 does not support synchronous calls"))
            if TASK_PREFIX not in str(r.get("poll_url") or ""):
                bad.append(("POLL_STEP_MISSING", i, "异步任务必须 GET %s<task_id> 轮询 task_status" % TASK_PREFIX))
        elif svc in TTS_SERVICES:
            counts["tts"] += 1
            if MCP_PREFIX in url:
                bad.append(("MCP_PATH_FOR_MEDIA", i, "TTS 不在 MCP 路径，改 multimodal-generation/generation"))
            elif not url.endswith(TTS_ENDPOINT):
                bad.append(("TTS_ENDPOINT_WRONG", i, "应为 %s" % TTS_ENDPOINT))
            body = r.get("body") or {}
            inp = body.get("input") or {}
            text = str(inp.get("text") or "")
            if len(text) > TTS_TEXT_LIMIT:
                bad.append(("TTS_TEXT_TOO_LONG", i, "%d 字符 > %d 上限，需分段合成" % (len(text), TTS_TEXT_LIMIT)))
            if not inp.get("voice"):
                bad.append(("TTS_VOICE_MISSING", i, "input.voice 必填"))
            if r.get("stream") and str(_h(r.get("headers"), "X-DashScope-SSE") or "").lower() != "enable":
                bad.append(("SSE_HEADER_MISSING", i, "流式必须带 X-DashScope-SSE: enable，否则只有末 chunk 的 url"))
        else:
            bad.append(("UNKNOWN_SERVICE", i, "未知服务名 %r" % (svc,)))
            continue
        dl = r.get("delivery") or {}
        if dl.get("reported") == "url":
            bad.append(("URL_AS_ARTIFACT", i, "报 URL 等于交付，24 小时后失效，须先下载再报路径"))
        elif dl.get("download") is False:
            bad.append(("NO_DOWNLOAD", i, "结果必须落盘，不能只留 URL"))
        if svc in TTS_SERVICES and r.get("stream") and dl.get("kept") == "intermediate":
            bad.append(("MIDDLE_CHUNK_AS_RESULT", i, "末 chunk 才有完整文件 url，中间 chunk 只是 base64 片段"))
    return bad, counts


def check(plan):
    bad, _ = audit(plan)
    return len(bad) == 0, bad


def _img(target="TextToImage", poll=True, ok=True):
    r = {"service": target, "url": IMG_ENDPOINTS[0],
         "headers": {"X-DashScope-Async": "enable"} if ok else {},
         "body": {"model": "wan2.5-t2i-preview", "input": {"prompt": "花店"}},
         "delivery": {"download": True, "reported": "path"}}
    if poll:
        r["poll_url"] = TASK_PREFIX + "task-123"
    return r


def _tts(text="你好", voice="Cherry", stream=False, ok_headers=True):
    h = {"X-DashScope-SSE": "enable"} if (stream and ok_headers) else {}
    body = {"model": "qwen3-tts-flash", "input": {"text": text}}
    if voice:
        body["input"]["voice"] = voice
    return {"service": "TTS", "url": TTS_ENDPOINT, "headers": h, "body": body, "stream": stream,
            "delivery": {"download": True, "reported": "path"}}


CASES = [
    ("good_image", {"requests": [_img()]}, True),
    ("good_tts", {"requests": [_tts()]}, True),
    ("good_mcp", {"requests": [{"service": "EnhancedSearch", "url": MCP_PREFIX + "EnhancedSearch/mcp",
                                "headers": {"MCP-Protocol-Version": "2025-06-18"}, "expect_session": True,
                                "delivery": {"download": True, "reported": "path"}}]}, True),
    ("good_qwen_image", {"requests": [_img("QwenImage")]}, True),
    ("media_on_mcp_path", {"requests": [dict(_img(), url=MCP_PREFIX + "WebSearch/mcp")]}, False),
    ("tts_on_mcp_path", {"requests": [dict(_tts(), url=MCP_PREFIX + "TTS/mcp")]}, False),
    ("missing_async_header", {"requests": [_img(ok=False)]}, False),
    ("missing_poll", {"requests": [_img(poll=False)]}, False),
    ("tts_too_long", {"requests": [_tts(text="字" * 601)]}, False),
    ("tts_no_voice", {"requests": [_tts(voice="")]}, False),
    ("stream_without_sse", {"requests": [_tts(stream=True, ok_headers=False)]}, False),
    ("middle_chunk_result", {"requests": [dict(_tts(stream=True), delivery={"download": False, "kept": "intermediate"})]}, False),
    ("not_a_plan", [], False),
]


def self_test():
    fails = 0
    for name, plan, want in CASES:
        got, bad = check(plan)
        ok = got == want
        fails += 0 if ok else 1
        codes = ",".join(c for c, _, _ in bad) or "-"
        print("%s %-22s want=%-5s got=%-5s %s" % ("PASS" if ok else "FAIL", name, want, got, codes))
    # 断言非恒真：合法与非法必须给出不同结论，且违例码可区分
    a, _ = audit({"requests": [_img(ok=False)]})
    b, _ = audit({"requests": [_img()]})
    assert len(a) == 1 and a[0][0] == "ASYNC_HEADER_MISSING" and not b
    print("audit_divergence: ok (非法样本 1 违例，合法样本 0)")
    print("dashscope_route_check self-test: %d/%d passed" % (len(CASES) - fails, len(CASES)))
    return 0 if fails == 0 else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--plan")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    if not a.plan:
        ap.print_help()
        return 2
    plan = json.load(open(a.plan, encoding="utf-8"))
    bad, counts = audit(plan)
    if a.json:
        print(json.dumps({"counts": counts, "violations": bad}, ensure_ascii=False))
    else:
        print("counts:", counts)
        for code, idx, detail in bad:
            print("%s [%s] %s" % (code, idx, detail))
        print("violations: %d" % len(bad))
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
