#!/usr/bin/env python3
"""mcp-burn.mjs 离线自测：不发真实请求、不花百炼额度。

覆盖四类真实失败模式（都是 v1.1.0 重写后没真跑过留下的）：
1. 模块加载：node --check 必须过（旧版第 37 行嵌套单引号直接 SyntaxError）；
2. --dry 计划输出（文档第六节「先跑 --dry 看计划」）；
3. 响应解析：裸 JSON + SSE（含 CRLF）；structuredContent 优先于 text；
4. 会话过期：带旧 Mcp-Session-Id 的 tools/call 收 404 后，必须重新 initialize
   （且新 initialize 不带旧会话头）再重试成功；tools/list 跟 nextCursor 翻页；
5. 落盘不丢：两条共享前缀的中文查询（离线查询一/二）文件名不得相撞覆盖。

用法：python3 research/bailian-mcp/scripts/test_mcp_burn.py
退出码 0 = 全过；非 0 = 有断言失败或找不到 node。
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE / "mcp-burn.mjs"

FAILS = []


def check(cond, msg):
    print(("[PASS] " if cond else "[FAIL] ") + msg)
    if not cond:
        FAILS.append(msg)


def find_node():
    exe = shutil.which("node")
    if exe:
        return exe
    cands = [
        r"C:\Program Files\nodejs\node.exe",
        r"C:\Program Files (x86)\nodejs\node.exe",
        str(Path.home() / "AppData/Roaming/npm/node.exe"),
    ]
    for c in cands:
        if Path(c).exists():
            return c
    return None


def run(argv, env=None, timeout=90):
    e = dict(os.environ)
    e.pop("DASHSCOPE_API_KEY", None)
    e.pop("WB_DATA_ROOT", None)
    e.pop("MCP_BURN_SEARCH_URL", None)
    e.pop("MCP_BURN_FETCH_URL", None)
    if env:
        e.update(env)
    p = subprocess.run(argv, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout, env=e)
    return p.returncode, p.stdout, p.stderr


# --------------------------------------------------------------------------
# 本地 mock MCP 服务端（Streamable HTTP 最小实现）
# --------------------------------------------------------------------------
class State:
    def __init__(self, kind):
        self.kind = kind
        self.seq = 0
        self.sessions = {}            # sid -> {"expired": bool}
        self.init_count = 0
        self.init_with_session_header = 0
        self.expired_404 = 0
        self.paginated = 0
        self.call_count = 0
        self.protocol_version_seen = set()


STATES = {"search": State("search"), "fetch": State("fetch")}


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *a):
        pass

    def _send(self, code, body=b"", headers=None, ctype="application/json"):
        if isinstance(body, str):
            body = body.encode("utf-8")
        self.send_response(code)
        if body:
            self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        for k, v in (headers or {}).items():
            self.send_header(k, v)
        self.end_headers()
        if body:
            self.wfile.write(body)

    def _state(self):
        if self.path.startswith("/search"):
            return STATES["search"]
        if self.path.startswith("/fetch"):
            return STATES["fetch"]
        return None

    def do_DELETE(self):
        # 规范允许服务端对 DELETE 回 405，客户端应忽略
        self._send(405)

    def do_POST(self):
        st = self._state()
        if st is None:
            self._send(404)
            return
        n = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(n) if n else b"{}"
        try:
            msg = json.loads(raw.decode("utf-8"))
        except Exception:
            self._send(400, b"bad json")
            return
        sid = self.headers.get("Mcp-Session-Id")
        pv = self.headers.get("MCP-Protocol-Version")
        if pv:
            st.protocol_version_seen.add(pv)
        method = msg.get("method")
        rid = msg.get("id")

        if method == "initialize":
            if sid:
                st.init_with_session_header += 1
                self._send(400, b'{"error":"initialize must not carry old session"}')
                return
            st.init_count += 1
            new_sid = f"{st.kind}-s{st.init_count}"
            st.sessions[new_sid] = {"expired": False}
            body = {"jsonrpc": "2.0", "id": rid, "result": {
                "protocolVersion": "2025-06-18",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": f"{st.kind}-mock", "version": "0"},
            }}
            self._send(200, json.dumps(body), headers={"Mcp-Session-Id": new_sid})
            return

        if method in ("notifications/initialized", "notifications/cancelled"):
            self._send(202)
            return

        # 以下方法必须带有效会话
        if not sid or sid not in st.sessions:
            self._send(400, b'{"error":"missing or unknown session"}')
            return
        if st.sessions[sid]["expired"]:
            st.expired_404 += 1
            self._send(404)
            return

        if method == "tools/list":
            cursor = (msg.get("params") or {}).get("cursor")
            if st.kind == "search":
                if not cursor:
                    tools = [{"name": "enhanced_search", "inputSchema": {
                        "type": "object", "properties": {"query": {"type": "string"}},
                        "required": ["query"]}}]
                    res = {"tools": tools, "nextCursor": "page2"}
                else:
                    tools = [{"name": "extra_search_tool", "inputSchema": {
                        "type": "object", "properties": {"query": {"type": "string"}}}}]
                    res = {"tools": tools}
                    st.paginated += 1
            else:
                res = {"tools": [{"name": "web_fetch", "inputSchema": {
                    "type": "object", "properties": {"url": {"type": "string"}},
                    "required": ["url"]}}]}
            self._send(200, json.dumps({"jsonrpc": "2.0", "id": rid, "result": res}))
            return

        if method == "tools/call":
            params = msg.get("params") or {}
            args = params.get("arguments") or {}
            st.call_count += 1
            if st.kind == "search":
                # 第一次 tools/call 模拟「服务端已终止会话」→ 404
                if st.expired_404 == 0 and st.call_count == 1:
                    st.sessions[sid]["expired"] = True
                    st.expired_404 += 1
                    self._send(404)
                    return
                q = args.get("query", "")
                payload = {"jsonrpc": "2.0", "id": rid, "result": {"content": [
                    {"type": "text",
                     "text": f"{q} 命中 https://example.test/page-a 与 https://example.test/page-b"}]}}
                # 故意用 CRLF 的 SSE 帧，检验解析器兼容
                sse = "event: message\r\ndata: " + json.dumps(payload, ensure_ascii=False) + "\r\n\r\n"
                self._send(200, sse, ctype="text/event-stream")
                return
            url = args.get("url", "")
            if st.call_count == 1:
                payload = {"jsonrpc": "2.0", "id": rid, "result": {
                    "content": [{"type": "text", "text": "plain-text-fallback"}],
                    "structuredContent": {"title": "Mock", "body": f"STRUCTURED BODY for {url}"},
                }}
            else:
                payload = {"jsonrpc": "2.0", "id": rid, "result": {
                    "content": [{"type": "text", "text": f"PAGE BODY for {url}"}]}}
            self._send(200, json.dumps(payload, ensure_ascii=False))
            return

        self._send(400, b'{"error":"unsupported method"}')


def start_mock():
    srv = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    return srv, srv.server_address[1]


def main():
    src = SCRIPT.read_text(encoding="utf-8")
    # 0) 源码契约：三个 bug 的痕迹必须消失（旧源码会在这几条上失败）
    check("ltrimStart" not in src, "源码不含不存在的 String.prototype.ltrimStart")
    check("trimStart().startsWith('{')" in src, "JSON 响应判别改用标准 trimStart()")
    check("async reconnect()" in src and "search.reconnect()" in src and "fetcher.reconnect()" in src,
          "会话 404 的重试接上了真重连（reconnect）")
    check("createHash('sha256')" in src and "Buffer.from(q).toString('hex').slice(0, 16)" not in src,
          "搜索落盘文件名用全串哈希（旧版取 UTF-8 前 8 字节，中文查询共享前 2-3 字就撞名互相覆盖）")

    node = find_node()
    check(bool(node), f"找到 node 可执行文件：{node}")
    if not node:
        print("\nRESULT: FAIL (node not found)")
        return 1

    # 1) 模块加载（旧版在这里 SyntaxError: missing ) after argument list）
    rc, out, err = run([node, "--check", str(SCRIPT)])
    check(rc == 0, f"node --check 通过（rc={rc}）{'' if rc == 0 else err[-300:]}")

    tmp = Path(tempfile.mkdtemp(prefix="mcp_burn_test_"))

    # 2) --dry 计划输出
    dry_out = tmp / "dry"
    rc, out, err = run([node, str(SCRIPT), "--dry", "--out", str(dry_out),
                        "--searches", "3", "--fetches", "5", "--conc", "2"])
    ok_dry = False
    try:
        plan = json.loads(out)
        ok_dry = (rc == 0 and plan.get("queries") == 3 and plan.get("maxSearches") == 3
                  and plan.get("maxFetches") == 5 and plan.get("conc") == 2
                  and plan.get("seeds") == 0 and plan.get("PROTOCOL") == "2025-06-18")
    except Exception:
        plan = None
    check(ok_dry, f"--dry 输出计划 JSON 正确（rc={rc}）")

    # 3) 缺密钥且非 --dry → 明确退出码 2
    rc, out, err = run([node, str(SCRIPT), "--out", str(tmp / "nokey")])
    check(rc == 2 and "NO_KEY" in err, f"缺密钥时 rc=2 且提示 NO_KEY（rc={rc}）")

    # 4) 离线 mock 端到端
    srv, port = start_mock()
    try:
        key_file = tmp / "key.txt"
        key_file.write_text("sk-offline-selftest\n", encoding="utf-8")
        seeds = tmp / "seeds.txt"
        seeds.write_text("https://example.test/seed1\n", encoding="utf-8")
        queries = tmp / "queries.txt"
        queries.write_text("离线查询一\n离线查询二\n", encoding="utf-8")
        out_dir = tmp / "run"
        env = {
            "MCP_BURN_SEARCH_URL": f"http://127.0.0.1:{port}/search",
            "MCP_BURN_FETCH_URL": f"http://127.0.0.1:{port}/fetch",
        }
        rc, stdout, stderr = run([node, str(SCRIPT), "--key-file", str(key_file),
                                  "--out", str(out_dir), "--searches", "2", "--fetches", "3",
                                  "--conc", "1", "--seed-file", str(seeds),
                                  "--query-file", str(queries)], env=env)
        check(rc == 0, f"mock 端到端退出码 0（rc={rc}）stderr={stderr[-200:]}")
        check("searches ok=2/2 fails=0" in stdout, "两次搜索均成功（含 404 重连后重试那次）")
        check("fetches ok=3/3 fails=0" in stdout, "三次网页解析均成功")

        # tools/list 分页翻完 + 协议版本
        tools = json.loads((out_dir / "tools.json").read_text(encoding="utf-8"))
        names_search = [t["name"] for t in tools["EnhancedSearch"]["tools"]]
        names_fetch = [t["name"] for t in tools["WebFetch"]["tools"]]
        check(names_search == ["enhanced_search", "extra_search_tool"], f"搜索 tools/list 跟 nextCursor 翻完两页：{names_search}")
        check(names_fetch == ["web_fetch"], f"解析工具列表正确：{names_fetch}")
        check(tools["EnhancedSearch"]["protocol"] == "2025-06-18" and tools["WebFetch"]["protocol"] == "2025-06-18",
              "协商协议版本记为 2025-06-18")

        # manifest 行数与种类
        lines = [json.loads(x) for x in (out_dir / "manifest.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
        kinds = [x["kind"] for x in lines]
        check(kinds.count("search") == 2 and kinds.count("fetch") == 3, f"manifest 记录 2 搜索 + 3 解析：{kinds}")
        check(all(not x.get("isError") for x in lines if x["kind"] in ("search", "fetch")), "manifest 无 isError 残留")
        check(any(x.get("structured") for x in lines if x["kind"] == "fetch"), "structuredContent 优先于 text（首批解析记 structured=true）")

        # 落盘文件
        search_files = sorted(out_dir.glob("search-*.md"))
        page_files = sorted((out_dir / "pages").glob("*.md"))
        check(len(search_files) == 2, f"搜索正文落盘 2 个 search-*.md（实际 {len(search_files)}）")
        heads = sorted(f.read_text(encoding="utf-8").splitlines()[0] for f in search_files)
        check(heads == ["# 离线查询一", "# 离线查询二"], f"两条共享前缀的中文查询各自落盘不互相覆盖：{heads}")
        check(len(page_files) == 3, f"解析正文落盘 3 个 pages/NNN.md（实际 {len(page_files)}）")
        pages_blob = "\n".join(p.read_text(encoding="utf-8") for p in page_files)
        check("URL: https://example.test/seed1" in pages_blob, "seed 文件里的 URL 也被解析落盘")
        check("STRUCTURED BODY for https://example.test/" in pages_blob, "SSE/JSON 解析出的结构化正文进入 pages 文件")
        check("plain-text-fallback" not in pages_blob, "有 structuredContent 时不用 content 里的 text 兜底")

        # 会话过期恢复：真重连
        ss, fs = STATES["search"], STATES["fetch"]
        check(ss.init_count == 2, f"搜索会话 404 后重开了一次 initialize（init_count={ss.init_count}）")
        check(ss.init_with_session_header == 0 and fs.init_with_session_header == 0,
              "重开 initialize 不带旧 Mcp-Session-Id")
        check(ss.expired_404 >= 1, f"mock 确实下发过 404 会话过期（{ss.expired_404} 次）")
        check(ss.paginated >= 1, "重连后 tools/list 仍分页翻完")
        check("2025-06-18" in ss.protocol_version_seen and "2025-06-18" in fs.protocol_version_seen,
              "请求头带 MCP-Protocol-Version: 2025-06-18")
    finally:
        srv.shutdown()
        srv.server_close()

    print("\nRESULT:", "PASS" if not FAILS else f"FAIL ({len(FAILS)} failed)")
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())
