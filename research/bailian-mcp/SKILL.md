---
name: bailian-mcp
description: 直连调用并排障阿里云百炼（Bailian/DashScope）托管 MCP（联网搜索增强/网页解析/代码解释器/生图/TTS）。适用：内置搜索报 402 需切通道、批量打额度或接入配置。不适用：自建本地 MCP 服务器（转 mcp-builder）或登录态网页操作（转 browser-automation）。生图走异步任务两段式、TTS 走一次同步返回 URL，均不在 MCP 路径下（见五·六）。
version: 1.1.2
module: KI
modules: KI,OI
agent_created: true
---

# research/bailian-mcp — 百炼托管 MCP 直连与额度

**一句话**：百炼的托管 MCP 是「普通 `sk-` 密钥 + Streamable HTTP」两件事，套餐的 `sk-sp-` 密钥进不去网关；调用靠裸 JSON-RPC 就能打，不需要装客户端。

## 一、什么时候用这条

| 情况 | 动作 |
|---|---|
| 内置 `web_search` 报 `HTTP 402 Insufficient Balance`（DeepSeek 搜索侧欠费） | 换本技能的 `EnhancedSearch` 通道；同时告知用户搜索侧要充值或改 `searchBaseURL` |
| 套餐里附赠的 MCP 额度要用来做调研 | 直接批量跑 `scripts/mcp-burn.mjs` |
| 只要读某个 URL 的正文 | 普通公开页先试内置 `web_fetch`（不花额度）；被反爬/需要正文清洗才用 `WebFetch` MCP |
| 要建自己的 MCP server | 走 `mcp-builder`，本技能只管**调用**别人的 |

**与 AGENTS §0.10 信息梯度的接线**：本技能是 L1/L2 的**替代通道层**——L1（内置搜索）失败或没钱时，若账号有百炼 MCP 额度，就地升到本技能；L3（平台）与 L4（浏览器）不变。

## 二、密钥类型矩阵（2026-12-05 本机实测）

| 密钥 | 形态 | 模型 API | 百炼 MCP 网关 | 备注 |
|---|---|---|---|---|
| Token Plan key | `sk-sp-...`（长 114，含 `.` 分段） | ✅ 只认 `https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | ❌ 一律 `401 InvalidApiKey` | 套餐订阅凭据，不是通用 DashScope key |
| 普通 DashScope key | `sk-` + 32 位 | ✅ | ✅ | MCP 调用**必须**用它 |
| 控制台加密串 | `o1_...` | 需解码 | 未知 | `bl config agent --key o1_...` 会解成 api-key |

实测证据（同一 `sk-sp-` key）：
- `POST https://dashscope.aliyuncs.com/api/v1/mcps/{EnhancedSearch,WebFetch,WebSearch,WebParser}/mcp` → `401 {"code":"InvalidApiKey"}`
- `POST https://token-plan.cn-beijing.maas.aliyuncs.com/api/v1/mcps/EnhancedSearch/mcp` → `404`（该域名不挂 MCP 路径）
- `bl mcp tools --server EnhancedSearch --url .../mcp --api-key <sk-sp>` → `401 InvalidApiKey`
- `bl mcp list` → `Profile "token-plan" does not support command "mcp list"`，回落 `default` profile 且报无 key

**结论**：想花掉套餐面板里那两个 MCP 额度（联网搜索增强版 10 次、网页解析 101 次），必须有**同账号的普通 `sk-` API Key**——控制台 API-KEY 页创建，或 `bl auth login --oauth` 拿到 AK/SK 后由 OpenAPI 侧生成。不要反复试 `sk-sp-`，那是死路。

## 三、装与登录

```powershell
# 装 CLI（只允许 npm；装到 D 盘，别进 C 盘）
npm install bailian-cli --global --prefix "ph_0oe3jmgrh9ot\bailian-cli" --no-audit --no-fund
& "ph_0oe3jmgrh9ot\bailian-cli\bl.cmd" --version        # 2026-12-05 实测 2.18.1

# 套餐 key：只能 --api-key，--console 不支持订阅计划
bl auth login --api-key <sk-sp-...>               # 写入 C:\Users\<u>\.bailian\config.json
bl auth status --output json                       # 只报 masked 字段
bl config show                                     # 看 base_url / config_file

# 要调 MCP：换成普通 key（或走 OAuth 让 CLI 拿到 AK/SK）
bl auth login --oauth --no-browser                 # 打印授权 URL，回调 URL 要粘回同一终端
bl auth login --api-key <sk-普通key> --config default
```

坑：
- `bl` 的 profile 是 `{ "<名字>": {...}, "active_config": "<名字>" }` 嵌套结构，取 key 要 `cfg[active_config].api_key`，不是 `cfg.api_key`。
- `bl config agent --agent qwen-code ...` 只写模型 provider 配置（`~/.qwen/settings.json` 的 `modelProviders`/`security.auth`），**不会**写 MCP 服务器；别指望它顺手把 MCP 配好。
- 用 PowerShell 跑含中文路径的 `.ps1` 会被 PS 5.1 按 ANSI 解码成乱码路径（`ph_0oe3jmgrh9ot` → `D:\鑵捐AI`）——要么脚本纯 ASCII，要么内联执行。
- 打印配置前务必脱敏：`sk-sp-` 里有点号，`sk-[A-Za-z0-9]{12,}` 这类正则**匹配不到**，要用 `sk-[A-Za-z0-9_.\-]{12,}`。

## 四、端点表（Streamable HTTP，`Authorization: Bearer <普通sk-密钥>`）



## 五、裸 JSON-RPC 调用配方（无需任何 MCP 客户端库）

依据 [MCP 2025-06-18 Transports](https://modelcontextprotocol.io/specification/2025-06-18/basic/transports)、[Lifecycle](https://modelcontextprotocol.io/specification/2025-06-18/basic/lifecycle)、[Tools](https://modelcontextprotocol.io/specification/2025-06-18/server/tools)、[Changelog](https://modelcontextprotocol.io/specification/2025-06-18/changelog)。

```js
const H = { 'Content-Type': 'application/json',
            'Accept': 'application/json, text/event-stream',   // 两个都要给
            'Authorization': `Bearer ${key}`,
            'MCP-Protocol-Version': '2025-06-18' }             // MUST：initialize 之后每个请求都带
// 1) POST initialize → 从响应头取 Mcp-Session-Id，从 result.protocolVersion 取协商版本回填到上面的头
// 2) POST notifications/initialized（带会话头；漏了后续 tools/list 会挂）
// 3) tools/list / tools/call 都带 Mcp-Session-Id + MCP-Protocol-Version
// 4) 用完 SHOULD 发 DELETE（带 Mcp-Session-Id）；服务端可 405，忽略即可
```

要点（每条都对应一个真实失败模式）：

- **响应两种形态都要会解**：POST 请求的回应可能是 `application/json`，也可能是 `text/event-stream`。SSE 要按空行切帧、取 `data:` 行再 `JSON.parse`，直接 parse 整个 body 会炸。
- **通知/响应的 POST 应回 `202` 且无 body**；只按 200 判成功会把 202 当异常。
- **会话过期的通用判据是 HTTP 404**（规范：服务端可随时终止会话，之后带该 ID 的请求必须 404；客户端收到 404 **MUST 重开新会话**，且新的 `initialize` **不能带旧会话头**）。百炼侧另有私有码 `11200055 MCP_SESSION_NOT_FOUND`，两者都要接。
- **缺会话头的请求应 400**；会话 ID 只允许可见 ASCII `0x21–0x7E`；大小写不敏感，但必须回传。
- **GET 是独立通道**：同一 endpoint 同时支持 POST 与 GET，GET 专用于服务端→客户端推送（日志、`notifications/tools/list_changed`、sampling/elicitation），`Accept` 只需 `text/event-stream`，不支持就 405；重连用 `GET + Last-Event-ID`，只重放该流。**只发 POST 的脚本会静默丢掉所有服务端通知**（比如工具列表变了）。
- **2025-06-18 已移除 JSON-RPC batching**：批量只能逐条 POST，别拼数组。
- **断连 ≠ 取消**：超时/放弃前要发 `notifications/cancelled {requestId}`，否则服务端可能仍在跑并**照常计入额度**。
- **工具结果两层错误都要判**：协议错误看 JSON-RPC `error`，执行错误看 `result.isError`（HTTP 仍是 200）。文本在 `result.content[].text`；`content` 还可能是 `image`/`audio`/`resource_link`/`resource`，只 `filter(type==='text')` 会静默丢内容。2025-06-18 新增 **`result.structuredContent`**：有 `outputSchema` 时服务端 MUST 符合、客户端 SHOULD 校验，且 SHOULD 同时在 `content` 放序列化 TextContent —— 所以「只取 text」目前侥幸能跑，但要以 `structuredContent` 为准。
- **`tools/list` 有分页**：必须带 `cursor` 跟到 `nextCursor` 为空，工具超过一页就会漏。
- 并发压到 3 左右；`11200051 MCP_HTTP_RATE_LIMIT`（429）带 Retry-After 就按它退避。

## 五·五、百炼私有 vs MCP 规范（别把前者当通用知识迁移）

| 主题 | MCP 规范 | 百炼网关实际 |
|---|---|---|
| 鉴权 | OAuth 2.1；服务端是 Resource Server，MUST 提供 RFC 9728 protected-resource metadata，401 带 `WWW-Authenticate`；客户端 MUST 走 PKCE + RFC 8707 `resource`；Bearer 每请求都带、**禁止进 query string** | **静态 `sk-` key 直接当 Bearer**；无 `.well-known` 发现链、无 refresh token |
| 端点 | 一个 endpoint 同支持 POST + GET | 按服务分路径 `/api/v1/mcps/<服务>/mcp`；旧式 `/sse` 走 GET |
| 开通 | 无此概念 | 必须先在 MCP 广场**开通**；旧实例要「取消开通→再开通」才升到 Streamable HTTP |
| 配置 | 无 | `type: sse ↔ /sse`、`streamableHttp ↔ /mcp`，配错报 `11200054/11200058` |
| 错误 | JSON-RPC error code | 另加 `112000xx` 数字码一整套 |
| 计费 | 无 | **按次计费**，额度用尽自动停（`11200051`） |

## 五·六、生图 / TTS 不在 MCP 路径（异步任务 vs 同步返回，两类契约）

description 里的「生图 / TTS」不挂 `/api/v1/mcps/<S>/mcp`，硬套第五节的 JSON-RPC 配方必然对不上：没有 `Mcp-Session-Id`、没有 `result.content`、也不按次计费。按顺序判：

1. **先判路径归属**：搜索/解析/代码解释器（EnhancedSearch / WebSearch / WebFetch / WebParser）走第四节 MCP 路径；生图、语音合成一律走 `/api/v1/services/aigc/...`，别再发 `initialize`、别带会话头。
2. **生图是异步任务两段式**：`POST /api/v1/services/aigc/text2image/image-synthesis`（Wan 系）或 `/api/v1/services/aigc/image-generation/generation`（Qwen-Image 系）必须带 `X-DashScope-Async: enable`——缺这个头报 `current user api does not support synchronous calls`；先取 `output.task_id`，再 `GET /api/v1/tasks/<task_id>` 轮询 `output.task_status`：`PENDING`（排队）→ `RUNNING` → `SUCCEEDED` / `FAILED`。`task_id` 与结果图 URL 都只活 24 小时，`SUCCEEDED` 当场下载落盘；查询接口默认 RPS 20，别贴身轮询。
3. **TTS 一次调用同步给 URL**：`POST /api/v1/services/aigc/multimodal-generation/generation`，`input.text` 上限 600 字符、`input.voice` 必填，完整音频在 `output.audio.url`（有效期 24 小时，`expires_at` 是 UNIX 秒）。要流式才加 `X-DashScope-SSE: enable`：中间 chunk 的 `audio.data` 是 base64 片段且 `url` 为空，只有最后一个 chunk 的 `url` 才是完整文件——拿中间 chunk 宣告成功是常见假成功。
4. **成功判据换一套**：这两路只看 HTTP `status_code` 与 `code`/`message`，不看 `result.isError`；`scripts/mcp-burn.mjs` 只打 search/fetch，它的计数不能当生图/TTS 额度依据。
5. **交付仍是落盘**：URL 是临时提货单不是成果，下载到本地再报路径（图片、wav 一样），满 24 小时链接全废。

可执行复核：`scripts/dashscope_route_check.py` 读一份请求计划 JSON，一次判死路径挂到 MCP、缺 `X-DashScope-Async`、少轮询段、TTS 超长/缺音色、把 URL 当成果。依据：[Wanx 文生图 API](https://help.aliyun.com/en/model-studio/text-to-image-api-reference)、[Qwen-Image 生成](https://www.alibabacloud.com/help/en/model-studio/qwen-image-generation-and-editing-api-reference)、[Qwen-TTS HTTP API](https://help.aliyun.com/zh/model-studio/qwen-tts-api)。

## 六、批量打满额度

```bash
node scripts/mcp-burn.mjs --key-file <存有sk-密钥的文件> \
     --out ph_0oe3jmgrh9ot/yt/tmp/mcp-burn --searches 10 --fetches 101 --conc 3 [--dry] [--seed-file urls.txt]
```

脚本行为（先跑 `--dry` 看计划，再真跑）：
1. 两个服务各 `initialize`（协商 `2025-06-18`）+ `tools/list`（**跟 nextCursor 翻完**），schema 落 `tools.json`；
2. 按 schema 自动挑工具名与参数名（query/url 类字段），不写死；
3. 跑满搜索次数，每次结果单独落 `search-*.md`，并从结果里正则收集 URL；
4. 用 URL 去重后跑网页解析，每页正文写 `pages/NNN.md`，超 400 KB 截断标注；
5. 全程 `manifest.jsonl` 记 `{kind,url/q,chars,isError,structured,nonText}`，只把**计数摘要**打到 stdout；
6. 超时前补发 `notifications/cancelled`（断连不等于取消，否则服务端仍在跑并计入额度）；会话 404 自动重连一次；收尾发 `DELETE`。

**纪律**：正文一律落盘，不整段搬进对话（AGENTS §3 工具输出沙箱）；要读结果就 `grep`/`read` 定点看，别 cat 整个 pages 目录。额度是次数计费，失败的那次也算消耗——先 `--dry` 再小样跑 1 次确认工具名/参数对，再放全量。

## 七、排障速查

| 现象 | 真因 | 处理 |
|---|---|---|
| `401 InvalidApiKey`（request_id 是 dashscope 格式） | 用了 `sk-sp-` 套餐 key | 换普通 `sk-` key；套餐 key 无法用于 MCP |
| `404` 且 body 空 | 路径挂错域名（token-plan 域名没有 MCP） | 回 `https://dashscope.aliyuncs.com/api/v1/mcps/<S>/mcp` |
| `400 Required parameter "model" missing` | 打到了 `/compatible-mode/v1` 的 chat 路由 | 去掉 compatible-mode 前缀 |
| `bl: Profile "token-plan" does not support command` | 该命令只吃普通 profile | `--config default` + 普通 key |
| HTTP **404**（带会话头时） | 规范口径的会话已终止（百炼另有 `11200055`） | 丢掉旧 sid 重新 `initialize`，新 initialize 不带旧会话头 |
| `11200054 MCP_PROTOCOL_ERROR` | `type` 与端点不匹配 | sse↔`/sse`、streamableHttp↔`/mcp` |
| `11200057 MCP_INIT_TIMEOUT` | 长连接被代理掐断 | 反向代理启用长连接 + 加大超时 |
| `11200058/11200059` | 方法/路径错或实例未部署 | MCP 管理页核对状态 |
| `11200051` | 超频或额度耗尽 | 降并发；额度用尽本月自动停 |
| `OAuth session file access failed / OAuth 会话文件访问失败` | 见下节「OAuth 排障实录」：**不是密钥、不是目录权限、不是超时**，是 CLI 在本机自身失败 | 别再重试 `--oauth`；直接 `bl auth login --api-key <普通 sk- 密钥>`（实测一次成功），密钥在控制台 API-KEY 页建 |

### OAuth 排障实录（2026-12-05 · Windows · bl 2.18.1）

`bl auth login --oauth` 连挂三次同一句 `OAuth session file access failed`，且**在浏览器回调到达之前就抛**（日志只到 `Waiting for the local OAuth callback`）。把它内部调的那段 PowerShell 抠出来看，才知道它**不是设置权限，而是校验权限**：要求目录属主 ∈ {当前用户, `S-1-5-18`, `S-1-5-32-544`}，且**每一条 Allow ACE 都必须落在这三者内**，否则 `exit 1`。

逐条假设与实测结果（都已验证，别重复走弯路）：

| 假设 | 手法 | 结论 |
|---|---|---|
| 递归改权限撞上 `timeout:1e4` | 手工跑 `Set-Acl` 计时 | ❌ 推翻。脚本不改权限；失败还在回调之前 |
| 配置目录带外来 ACE | 用它的原文脚本逐目录跑 | ❌ 推翻。`C:\Users\ph_brsq51eksdf5\.bailian`、其 `oauth` 子目录、`D:\…\home\.bailian` 全 **PASS** |
| 会话临时文件被 `nlink===1` / `ino`·`dev` 一致性卡住 | `openSync(O_CREAT\|O_EXCL,0o600)` 后 `fstat` 对 `lstat` | ❌ 推翻。`nlink=1`、`ino/dev` 一致，文件级也 **PASS** |
| `os.tmpdir()` 带外来 ACE | 对 `%TEMP%` 跑校验 | ⚠️ 确实 FAIL：`AppData\Local\Temp` 上有 `S-1-5-21-178232648-…-1321482515`（孤儿机器 SID）和 `S-1-5-21-…-1011`（另一本地用户）。但把 `TEMP`/`TMP` 换成干净目录**仍然失败** → 不是这条 |
| 用户根目录带外来 ACE | 对 `C:\Users\ph_brsq51eksdf5` 跑校验 | ⚠️ 确实 FAIL：有一条 `S-1-15-3-65536-…`（应用包 / AppContainer SID）。若 CLI 用系统 API 而非 `USERPROFILE` 解析配置根，就会撞这条 |
| 直接拦它碰了哪些路径 | `node --import` 预加载包 `fs`/`fs/promises` | ❌ 拦不到：core 在 import 时就把 `mkdir/open/rename` **解构成常量绑定**，事后打补丁无效，得上 loader hook |

**可复用判据**（不需要高级工具，一条命令看清某目录会不会被这类校验拒）：

```powershell
(Get-Acl <路径>).GetAccessRules($true,$true,[Security.Principal.SecurityIdentifier]) |
  Where-Object AccessControlType -eq 'Allow' |
  Select-Object IdentityReference,FileSystemRights,IsInherited
```

本机 `C:\Users\ph_brsq51eksdf5` 与 `%LOCALAPPDATA%\Temp` 都带外来 Allow 项 —— **任何采用「私有目录」式校验的程序在这台机器上都可能报"权限/文件访问失败"，先查这两条 ACE，别去动程序自己的目录权限。**

**改权限的两个坑（本机实测）**：
1. `SetAccessRuleProtection($true,$false)` 断开继承后，必须同批把 自己 / SYSTEM / Administrators 三条加回去，否则下一步就把自己锁在外面（本次就是这么把自己锁掉的，用 `icacls` 恢复）。
2. `Set-Acl` 的对象里若带 `SetOwner` 或 SACL，会报 `The process does not possess the 'SeSecurityPrivilege' privilege` —— 本机改属主/审计项走不通；**恢复用 `icacls <目录> /inheritance:r /grant:r "*<SID>:(OI)(CI)(F)" "*S-1-5-18:(OI)(CI)(F)" "*S-1-5-32-544:(OI)(CI)(F)"` 最稳**。

**结论口径**：额度没花成不是"没试"，是 `--oauth` 这条路被 CLI 自身卡死；已验证可用的替代是 `bl auth login --api-key <普通 sk- 密钥>`（一次通过并落盘）。

## 八、验证清单（改完必过）

1. `bl auth status --output json` 里 `authenticated: true` 且 `base_url` 与 key 类型匹配；
2. `tools/list` 返回非空工具数组，且 `tools.json` 落盘；
3. 一次真实 `tools/call` 的 `result.isError === false` 且 `content[0].text` 非空；
4. 百炼控制台额度面板数字**确实减少**（这是"真的花到了套餐额度"的唯一硬证据，别用"脚本跑通了"代替）；
5. `manifest.jsonl` 行数 == 计划调用数，无 `error` 字段残留。

---

**变更记录**
- v1.1.2（2026-12-30）：description 承诺的「生图 / TTS」正文零覆盖，新增《五·六 生图 / TTS 不在 MCP 路径》五条判据（异步任务两段式 vs 一次同步返回 URL）并落地 `scripts/dashscope_route_check.py`；依据为阿里云 Wanx / Qwen-Image / Qwen-TTS 三份 API 文档实拉。
- v1.1.0（2026-12-05）：按 MCP 2025-06-18 规范修正 5 处（`MCP-Protocol-Version` 头、会话过期以 HTTP 404 为准、单 endpoint POST+GET 与 202 语义、`structuredContent`/非 text 内容块、`tools/list` 分页与 `notifications/cancelled`）；新增「百炼私有 vs MCP 规范」对照表；`scripts/mcp-burn.mjs` 同步重写。依据来自 4 名队友的联网调研（`ph_0oe3jmgrh9ot\yt\outputs\2026-12-05_联网调研\`）。
- v1.0.0（2026-12-05）：首版。
