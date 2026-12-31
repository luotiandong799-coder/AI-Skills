#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
web-scrape 批量抓取：多 URL 顺序抓取，失败不中断，礼貌间隔，产出每页文件 + _report.md 汇总。

用法示例：
    python batch.py "https://a.com/" "https://b.com/" --out-dir ./out
    python batch.py --file urls.txt --out-dir ./out --delay 2
    python batch.py --file urls.txt --out-dir ./out --strategy descending --optimize
    python batch.py --self-test        # 离线契约自测，不联网

三态判定（单页 scrape 的 (short) 不再被批量环节吞掉）：
    ok        内容长度 >= --min-length（默认沿用 scrape.py 的 200），报告记 ✅
    degraded  拿到内容但短于阈值（scrape 引擎标签带 (short)），或 --cjk-min 未达标，
              报告记 ⚠️ 并写明退化原因 —— 不得记「成功」
    failed    各档位都没拿到可用内容，报告记 ❌

退出码：0 = 全部 ok；1 = 有 failed；2 = 无 failed 但有 degraded（默认按退化处理，不冒充成功）。
只有显式加 --allow-short 才恢复「短内容也算成功」的旧口径（列表页/卡片页确认过才用）。
"""
import argparse
import datetime
import json
import os
import re
import subprocess
import sys
import time

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SCRAPE = os.path.join(BASE_DIR, "scrape.py")

EXT = {"markdown": "md", "text": "txt", "html": "html", "json": "json"}

# scrape.py 首行契约：# ok | 档位=<tier>[(short)] | 字符数=<N> | 耗时=<x>s | 域名记忆=<domain>
META_RE = re.compile(r"档位=([A-Za-z0-9_\-]+)(\(short\))?")
CHARS_RE = re.compile(r"字符数=(\d+)")


def _read_urls(args):
    urls = list(args.urls or [])
    if args.file:
        with open(args.file, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#"):
                    urls.append(line)
    return urls


def _safe_name(url, index):
    host = url.split("//")[-1].split("/")[0]
    name = "".join(ch if (ch.isalnum() or ch in ".-_") else "_" for ch in host)
    return f"{index:03d}_{name}"


def cjk_count(text):
    """CJK 字符计数：判「中文正文是否真渲染出来」（纯英文页 cjk=0 属正常）。"""
    return sum(1 for ch in text if "\u4e00" <= ch <= "\u9fff")


def one_line(text, limit=180):
    """错误串压成单行：多行 stderr 会撕裂 Markdown 表格行，也让下游 grep 失效。"""
    flat = re.sub(r"\s*\n+\s*", " ; ", (text or "").strip())
    flat = re.sub(r"\s{2,}", " ", flat)
    return flat if len(flat) <= limit else flat[: limit - 1] + "…"


def parse_meta(first_line):
    """解析 scrape.py 首行契约；解析不出档位时返回 found=False，由调用方按 ok 处理。"""
    out = {"found": False, "tier": "", "short": False, "declared_chars": None}
    if not first_line.startswith("# ok"):
        return out
    m = META_RE.search(first_line)
    if not m:
        return out
    out["found"] = True
    out["tier"] = m.group(1)
    out["short"] = bool(m.group(2))
    cm = CHARS_RE.search(first_line)
    out["declared_chars"] = int(cm.group(1)) if cm else None
    return out


def _run_one(url, args, out_dir):
    cmd = [sys.executable, SCRAPE, url,
           "--strategy", args.strategy,
           "--format", args.format]
    if args.tier:
        cmd += ["--tier", args.tier]
    if args.optimize:
        cmd.append("--optimize")
    if args.selector:
        cmd += ["--selector", args.selector]
    if args.fields:
        cmd += ["--fields", args.fields]
    if args.delay:
        cmd += ["--wait", str(args.delay)]
    if args.timeout:
        cmd += ["--timeout", str(args.timeout)]
    if getattr(args, "min_length", None):
        cmd += ["--min-length", str(args.min_length)]
    if args.no_cache:
        cmd.append("--no-cache")
    t0 = time.time()
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8",
                              errors="replace", timeout=args.timeout + 60)
        elapsed = round(time.time() - t0, 2)
        if proc.returncode == 0:
            body = proc.stdout
            meta = parse_meta(body.splitlines()[0] if body else "")
            content = "\n".join(body.splitlines()[2:]) if meta["found"] else body
            ext = EXT.get(args.format, "md")
            fname = _safe_name(url, 0) + "." + ext
            path = os.path.join(out_dir, fname)
            with open(path, "w", encoding="utf-8") as f:
                f.write(content)
            cjk = cjk_count(content)
            why = ""
            if meta["short"]:
                why = "short"
            elif getattr(args, "cjk_min", 0) and cjk < args.cjk_min:
                why = "cjk_low"
            return {"url": url, "status": "degraded" if why else "ok", "why": why,
                    "file": fname, "chars": len(content), "cjk": cjk,
                    "elapsed": elapsed, "tier": meta["tier"], "err": ""}
        return {"url": url, "status": "failed", "why": "", "file": "", "chars": 0, "cjk": 0,
                "elapsed": elapsed, "tier": "",
                "err": one_line((proc.stderr or proc.stdout)[-300:])}
    except Exception as e:
        return {"url": url, "status": "failed", "why": "", "file": "", "chars": 0, "cjk": 0,
                "elapsed": round(time.time() - t0, 2), "tier": "", "err": one_line(str(e))}


def tally(results, allow_short=False):
    """三态计数与退出码：failed 优先（1），其次 degraded（2），全 ok 才 0。"""
    ok_n = sum(1 for r in results if r["status"] == "ok")
    deg_n = sum(1 for r in results if r["status"] == "degraded")
    fail_n = sum(1 for r in results if r["status"] == "failed")
    if allow_short:
        ok_n, deg_n = ok_n + deg_n, 0
    code = 1 if fail_n else (2 if deg_n else 0)
    return {"ok": ok_n, "degraded": deg_n, "failed": fail_n, "exit": code}


MARK = {"ok": "✅", "degraded": "⚠️", "failed": "❌"}
REASON = {"short": "内容短于阈值", "cjk_low": "CJK 不足（疑似未渲染/空壳）"}


def render_report(results, min_length=None, allow_short=False):
    c = tally(results, allow_short)
    head = [
        f"# 批量抓取报告 | {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"- 总数: {len(results)} | 成功: {c['ok']} | 退化: {c['degraded']} | 失败: {c['failed']}"
        f" | 阈值: min_length={min_length or '默认'}"
        + (" | --allow-short 已开（短内容计入成功）" if allow_short else ""),
        "",
        "| # | URL | 状态 | 档位 | 字符数 | CJK | 耗时 | 文件 | 退化/失败原因 |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    rows = []
    for i, r in enumerate(results):
        status = r["status"]
        mark = MARK[status]
        if status == "degraded":
            mark += " " + (r.get("why") or "degraded")
            reason = REASON.get(r.get("why"), "退化")
        elif status == "failed":
            reason = r.get("err", "")
        else:
            reason = ""
        rows.append(
            f"| {i+1} | {r['url']} | {mark} | {r.get('tier') or '?'} | {r.get('chars', 0)} "
            f"| {r.get('cjk', 0)} | {r['elapsed']}s | {r.get('file', '')} | {one_line(reason)} |"
        )
    return head + rows


def main(argv=None):
    ap = argparse.ArgumentParser(prog="batch.py",
                                 description="批量网页抓取（三态判定：ok / degraded / failed）")
    ap.add_argument("urls", nargs="*")
    ap.add_argument("--file", default=None, help="URL 列表文件（每行一个，# 注释）")
    ap.add_argument("--out-dir", default="./out")
    ap.add_argument("--delay", type=float, default=1.5, help="礼貌间隔秒数/页")
    ap.add_argument("--format", choices=["markdown", "text", "html"], default="markdown")
    ap.add_argument("--tier", choices=["easy", "medium", "hard"], default=None)
    ap.add_argument("--strategy", choices=["adaptive", "ascending", "descending"], default="adaptive")
    ap.add_argument("--optimize", action="store_true")
    ap.add_argument("--selector", default=None)
    ap.add_argument("--fields", default=None)
    ap.add_argument("--timeout", type=int, default=25)
    ap.add_argument("--min-length", type=int, default=None,
                    help="内容长度阈值，透传给 scrape.py（默认 200）；不到阈值记 degraded 而非成功")
    ap.add_argument("--cjk-min", type=int, default=0,
                    help="CJK 字符下限；>0 时不足判 degraded（中文页空壳/未渲染）")
    ap.add_argument("--allow-short", action="store_true",
                    help="显式恢复旧口径：短内容计入成功（仅列表页/卡片页确认过时用）")
    ap.add_argument("--no-cache", action="store_true")
    ap.add_argument("--self-test", action="store_true", help="离线契约自测（不联网）")
    args = ap.parse_args(argv)

    if args.self_test:
        return self_test()

    urls = _read_urls(args)
    if not urls:
        ap.error("需要 URL 或 --file")
    os.makedirs(args.out_dir, exist_ok=True)

    results = []
    for i, url in enumerate(urls):
        print(f"[{i+1}/{len(urls)}] {url}")
        res = _run_one(url, args, args.out_dir)
        results.append(res)
        msg = f"  -> {res['status']}" + (f"({res['why']})" if res["why"] else "")
        msg += f" | 档位={res['tier'] or '?'} | 字符数={res['chars']} | {res['elapsed']}s"
        if res["err"]:
            msg += f" | {res['err']}"
        print(msg)
        if i < len(urls) - 1 and args.delay > 0:
            time.sleep(args.delay)

    c = tally(results, args.allow_short)
    report = os.path.join(args.out_dir, "_report.md")
    with open(report, "w", encoding="utf-8") as f:
        f.write("\n".join(render_report(results, args.min_length, args.allow_short)) + "\n")
    print(f"\n汇总: 成功={c['ok']} 退化={c['degraded']} 失败={c['failed']} 退出码={c['exit']}")
    print(f"报告: {report}")
    return c["exit"]


def self_test():
    """离线契约自测：meta 解析 / 三态映射 / 退出码优先级 / 报告单行化，全为真断言。"""
    checks = []

    m = parse_meta("# ok | 档位=easy(short) | 字符数=11 | 耗时=0.01s | 域名记忆=x")
    assert m["found"] and m["tier"] == "easy" and m["short"] is True and m["declared_chars"] == 11, m
    checks.append("meta_short_parsed")

    m2 = parse_meta("# ok | 档位=medium | 字符数=4211 | 耗时=1.9s")
    assert m2["found"] and m2["tier"] == "medium" and m2["short"] is False, m2
    checks.append("meta_ok_parsed")

    assert parse_meta("✗ 抓取失败: x")["found"] is False
    assert parse_meta("")["found"] is False
    checks.append("meta_failure_or_empty_not_ok")

    assert cjk_count("正文 ab 内容") == 4 and cjk_count("english only") == 0
    checks.append("cjk_count")

    flat = one_line("# [easy] 失败: 404\n# [medium] 失败: 404\n# [hard] 失败: 404")
    assert "\n" not in flat and flat.count(" ; ") == 2, flat
    checks.append("err_one_line")

    ok = {"url": "u1", "status": "ok", "why": "", "file": "a.md", "chars": 900, "cjk": 300,
          "elapsed": 0.2, "tier": "easy", "err": ""}
    deg = {"url": "u2", "status": "degraded", "why": "short", "file": "b.md", "chars": 11, "cjk": 4,
           "elapsed": 0.3, "tier": "easy", "err": ""}
    bad = {"url": "u3", "status": "failed", "why": "", "file": "", "chars": 0, "cjk": 0,
           "elapsed": 0.4, "tier": "", "err": "404 Client Error"}

    assert tally([ok])["exit"] == 0 and tally([ok])["ok"] == 1
    checks.append("all_ok_exit0")

    t = tally([ok, deg])
    assert t["exit"] == 2 and t["degraded"] == 1 and t["ok"] == 1, t
    checks.append("short_degrades_exit2")

    assert tally([ok, deg, bad])["exit"] == 1, "failed 必须优先于 degraded"
    checks.append("failed_beats_degraded")

    t2 = tally([ok, deg], allow_short=True)
    assert t2["exit"] == 0 and t2["ok"] == 2 and t2["degraded"] == 0, t2
    checks.append("allow_short_restores_old")

    rows = "\n".join(render_report([ok, deg, bad], min_length=200))
    assert "✅" in rows and "⚠️ short" in rows and "❌" in rows, rows
    assert "退化: 1 | 失败: 1" in rows, "汇总行必须单列退化数"
    for line in rows.splitlines():
        if line.startswith("| "):
            assert line.count("|") == 10, line
    checks.append("report_rows_single_line")

    print(json.dumps({"SELFTEST_BATCH": "OK", "checks": checks}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
