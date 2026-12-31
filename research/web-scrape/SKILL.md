---
name: web-scrape
description: 抓取公开网页并清洗为 Markdown、纯文本、HTML 或结构化 JSON，支持列表字段提取与批量采集。适用：读取/抓下指定 URL 或公开站点内容。不适用：需登录/付费墙/验证码页面（转 browser-automation）或社媒平台全网调研（转 agent-reach）。
module: KI
modules: KI,OI
version: 1.1.14
---

# 网页抓取

把网页变成干净的 Markdown / 文本 / HTML / 结构化字段，供阅读、摘要、入库。

**相邻分工（避免与 `agent-reach` 抢同一条触发词）**
| 需求 | 走哪 |
|---|---|
| 普通网页 / 文档站 / 列表页 → Markdown，或批量列表页出结构化字段 | **本技能**（本地引擎，三档难度 + `--fields`，无需登录） |
| 平台内容（小红书 / 推特 / B站 / V2EX / Reddit / LinkedIn / YouTube / 雪球） | `agent-reach`（平台路由 + 登录态后端） |
| 全网调研（多平台并行收集再汇总） | `agent-reach` |
| 需要打开页面、点选、填表、复用登录态 | `browser-automation` |
| 本地引擎被反爬 / 要用服务端清洗正文 / 要消耗百炼「网页解析 MCP」额度 / 批量打满解析次数 | `bailian-mcp`（`WebFetch` MCP 直连 + `scripts/mcp-burn.mjs`，正文只落盘） |

一句话：**本技能是「抓取引擎」，`agent-reach` 是「平台路由器」，`bailian-mcp` 是「云端替代通道」。**

## 一、输出格式（`--format`）

| 格式 | 用途 |
|---|---|
| `markdown` **默认** | 正文 Markdown，喂模型、入库、阅读 |
| `text` | 纯文本，只要文字不要标记 |
| `html` | 原始 HTML，自己解析时用 |

## 二、三档难度（`--tier`）

| 档位 | 典型特征 | 引擎链 | 速度 |
|---|---|---|---|
| `easy` | 静态 HTML、文档站、博客 | scrapling/fast → simple | 秒级 |
| `medium` | JS 渲染、无限滚动、异步加载 | scrapling/dynamic → crawl4ai | 十秒级 |
| `hard` | Cloudflare、403、指纹检测 | scrapling/stealth → crawl4ai | 慢 |

## 三、三种策略（`--strategy`）

| 策略 | 行为 | 适合 |
|---|---|---|
| `adaptive` **默认** | 查难度记忆 → 无记录则**预检一次** → 直接挑档 | 绝大多数 |
| `ascending` | easy → hard，失败才升级 | 站点简单、想最省 |
| `descending` | hard → easy，从重手段开始 | **必须拿到**、不想来回试 |

```
python scripts/scrape.py "URL" # adaptive
python scripts/scrape.py "URL" --strategy descending # 从高到低
python scripts/scrape.py "URL" --strategy descending --optimize
```

### adaptive 的预检

发一个请求（只读前 32KB），看信号直接跳档：

| 信号 | 判定 |
|---|---|
| 403/429/503、`cf-ray` 头、"Just a moment" | → `hard` |
| `<div id="app"></div>`、`__nuxt`、`__next_data__` | → `medium` |
| 源码正文 ≥250 字符 | → `easy` |
| 判不出来 | 退回 ascending 逐级 |

成本约一次 HTTP 请求，远低于「逐级试错三次」。

### `--optimize`：成功后自动往轻档收敛

先用重手段拿到 → 反向试更轻档位 → **可行就改用并更新记忆**。长期自动收敛到最省。
轻档内容不足时自动保留重档结果，不影响正确性。代价是多一次请求。

## 四、结构化提取（`--fields`）

抓列表页、目录页时用，直接出 JSON：

```
python scripts/scrape.py "URL" \
--selector "li.item" \
--fields "name=h2,url=a::attr(href),desc=.desc"
```

```json
[{"name": "Cursor", "url": "https://cursor.com/", "desc": "AI 编程编辑器"}, ...]
```

- `--selector` 指定**列表容器**，每个匹配元素产出一条记录
- 字段语法：`名称=CSS选择器`，属性用 `a::attr(href)`，文本用 `h2` 或 `h2::text`
- 复用难度策略拿 HTML，因此 **JS 渲染页同样有效**
- 零 LLM 成本（纯 CSS 提取）；Crawl4AI 的 LLM 抽取要 $0.01–0.03/页，能用 CSS 就别上

## 五、批量抓取

```
python scripts/batch.py "https://a.com/" "https://b.com/" --out-dir ./out
python scripts/batch.py --file urls.txt --out-dir ./out --delay 2
python scripts/batch.py --file urls.txt --out-dir ./out --strategy descending --optimize
```

产出：每个页面一个文件（扩展名随 `--format` 变）+ `_report.md` 汇总（成功/退化/失败三态、字符数、CJK 数、档位、耗时、退化或失败原因）。

特性：失败不中断、礼貌间隔（默认 1.5s/页）、auto 档自动升档、支持 `--format`、短内容按退化处理（见五·A）。

### 五·A 批量退化闸门

来源：2026-12-31 本库实跑实测。单页 `scrape.py` 对「拿到内容但短于阈值」的页面返回 `(short)` 标签且退出码 0，批量环节旧口径只看子进程退出码，于是 11 个字的空壳页在报告里记 ✅、汇总写「成功 1 / 失败 0」、整批退出码 0 —— 下游会把没抓到的页面当已完成。

五条判据：

1. **先分三态再谈成功**：`ok` / `degraded` / `failed` 三态由字符数与 `(short)` 标签判定，禁止只分「成/败」。
2. **短内容不得记成功**：退化行在报告里打 ⚠️ 并写明原因（内容短于阈值，或 CJK 不足），汇总行单列「退化」数；要恢复旧口径必须显式加 `--allow-short`。
3. **退出码分档**：0 = 全 ok，1 = 有 failed，2 = 无 failed 但有 degraded；failed 优先于 degraded。
4. **阈值两边同源**：批量必须能透传 `--min-length`（与单页命令同一语义），否则阈值只在单页生效、两边口径漂移；中文页另可用 `--cjk-min` 卡空壳。
5. **报告行必须可机读**：失败原因压成单行（换行会撕裂表格行、破坏下游 grep），CJK 计数单列一栏。

退出条件三条同时成立才算交付：每个 ⚠️ 行已逐条复核（内容确为列表页就加 `--allow-short` 显式豁免，否则升 `--tier` 重抓）、报告无跨行断行、`scripts/batch.py` 的 `--self-test` 全绿。

## 六、安装（有坑，按顺序来）

```
Scrapling（默认引擎，必装）
pip install scrapling curl_cffi browserforge msgspec playwright patchright
scrapling install # 浏览器，medium/hard 档需要

Crawl4AI（可选：整站爬取、最高质量 Markdown）
pip install -U crawl4ai && crawl4ai-setup && crawl4ai-doctor
```

⚠️ **四个实测踩过的坑**：

1. **只装 `pip install scrapling` 依赖不全** —— 即使只用静态模式也会连带要一堆包，而且是**层层暴露**：`curl_cffi` → `browserforge` → `msgspec` → `playwright` → `patchright`。报错只提示当前缺的那个，**必须一次补齐**。
2. **不要装 `scrapling[all]`** —— 实测会把 0.4.15 **降级到 0.2.99**。
3. **`stealth` 模式额外需要 camoufox** —— `pip install camoufox && camoufox fetch`。
4. **包可能莫名消失** —— 多轮 pip 装依赖时实测遇到过 scrapling 被卸载。症状：突然报 `No module named 'scrapling'`，且日志显示最终用了 `simple` 引擎。重装即可。

浏览器实在装不上也能用：脚本自动降级到无浏览器的 `simple` 模式，**静态页照样抓**。

## 七、执行流程

1. **确认能抓**：检查 `robots.txt`，确认公开页面，不抓登录/付费墙内容。
2. **直接跑 adaptive**：`python scripts/scrape.py "<url>"`
3. **检查结果**：
   - 内容空/缺正文 → `--tier medium` 或 `--wait 3`
   - 报 403 → `--tier hard`
   - 混着广告 → `--selector "article"`
   - 要列表数据 → `--selector` + `--fields`
4. **批量时**：`--delay` 至少 1.5 秒，别并发开太猛。

## 八、抓不动了怎么办

按顺序试，别一上来就上最重的手段：

1. `--tier medium` / `--tier hard`
2. `--wait 3` 等 JS 加载完
3. `--proxy http://host:port` 换出口 IP
4. `--cookie "session=xxx"`（**仅限你有权访问的页面**）
5. `--selector ".content"`
6. 仍失败 → 对方防护强，**停止尝试**，换来源或用官方 API

### 403 误拦诊断（来源：GitHub `lobuhi/byp4xx` 方法论合规子集，2026-09-16 实拉）

报 403 先别急着换档/换 IP——先判断是**误拦**还是**真拒绝**：

- **仅限自己有权访问的页面**。先自问：这个页面我本来有权访问吗？没有 → 停止，这是访问控制，不是抓取问题。
- 有权访问 → 用 URL 规范化变体排除 WAF/CDN 误拦（一次只改一个变量，避免混淆成因）：
  1. 尾部斜杠：`/path` ↔ `/path/`
  2. 大小写变体：`/Path` / `/PATH`
  3. 路径编码：`%2e`、`%2f`、`..;`
- 仍 403 → 才走 `--tier hard` / `--proxy`（换出口 IP 验证是否为 IP 级误拦）。
- **禁止**：默认凭据尝试、`X-Custom-IP-Authorization` / `X-Forwarded-For` 伪造来源头等**突破访问控制**手段——与「十一、合规红线」冲突，一律不用。

### 判「未达」前先穷举同主族镜像通道，未达计数记在通道级不是站级（来源：2026-09-28 r314-Q-B 实拉实证）

一个主站被 WAF 挡 ≠ 该处内容拿不到。实证：`make.com/en/help` 与 release-notes 带浏览器 UA 仍 **403**、`help.make.com` 连接 **000**（本栈曾连续 ≥6 轮据此判 Make「未达」），但 **`community.make.com/t/<id>.json` 与 `/search.json?q=` 完全无 WAF**，直接取到发布栏与功能专题全文；同理 **`docs.activepieces.com` `fetch failed`**，但 **`api.github.com/repos/<org>/<repo>/contents/docs` + raw .mdx** 拿到全部规则原文。同类通道还有：SPA 壳站从前端 bundle 挖 API 基址（`skillhub.cn` → `api.skillhub.cn` 匿名可读）、无 /api 的站读首页 SSR/RSC 内嵌 JSON（`skills.sh` 全量榜单）、`raw.githubusercontent` 不通时改 `/contents`、`/readme` 的 base64。

- **未达判定门槛**：任一站写「未达」前至少探这 4 条通道——①同域 `.json` / Discourse API，②上游 GitHub 仓库文档树（+ raw），③前端 bundle 里的 API 基址，④SSR payload / 内嵌 JSON；全灭才写未达，并把已探通道逐条列出。
- **计数口径**：连续 N 次未达 → 淘汰信源，按**通道级**计数不按站级——否则"站活着、只是主路径被挡"会被误杀（Make 即此例）。
- **更正义务**：既往轮次若据 403 判过某站不可达，重新打通时要在产出里点名旧结论并更正。

## 九、站点难度记忆

探测结果按域名记在 `scripts/.tier-cache.json`（已归一化：去 www、去端口、小写）。
下次同站点直接跳档，不做无谓试探。

```
python scripts/scrape.py --show-cache # 看各站用什么档
python scripts/scrape.py --clear-cache # 清空（站点改版后清一次）
python scripts/scrape.py "URL" --no-cache # 本次忽略记忆
```

已知某站难搞时，首次就 `--tier hard`，直接记档跳过探测。

## 十、MCP 接入（让 Agent 自己会爬）

配好后直接说「把这个网站抓下来」。两个引擎都自带 MCP server：

**Scrapling**

```json
{"mcpServers": {"scrapling": {"command": "python", "args": ["-m", "scrapling.mcp_server"]}}}
```

**Crawl4AI**

```json
{"mcpServers": {"crawl4ai": {"command": "python", "args": ["-m", "crawl4ai.mcp"]}}}
```

**MCP 适合交互式探索，脚本适合批量与可复现任务** —— 难度档位控制、难度记忆、批量报告只有脚本有，MCP 没有。两者可同时配。

## 十一、合规红线（不可跳过）

- **先看 `robots.txt`**，被明确禁止的路径不抓。
- **控制频率**：单站点 1–3 秒一页，不要高并发把对方拖垮。
- **不抓付费墙、登录后内容**，不用于绕过学术数据库访问限制。
- **不抓个人隐私数据**。
- 反爬绕过只用于**自己有权访问的公开页面**的技术兼容，不是用来突破访问控制的。

## 十二、常见失败与处理

| 现象 | 原因 | 处理 |
|---|---|---|
| 内容为空/只有导航 | JS 渲染 | `--tier medium` + `--wait 3` |
| 403 / "Just a moment" | 反爬拦截 | 先走「八、403 误拦诊断」（限自己有权访问的页），再 `--tier hard` 或 `--proxy` |
| 超时 | 页面太重 | 加大 `--timeout` |
| Markdown 混着广告 | 正文提取失败 | `--selector "article"` |
| `Executable doesn't exist` | 浏览器未装 | `scrapling install`（不装也能抓静态页） |
| `No module named 'xxx'` | 依赖缺失 | 按第六节安装命令补齐 |
| `--fields` 没匹配到 | 选择器错误 | 先用 `--format html` 看真实结构 |
| 引擎标签带 `(short)` | 内容短于阈值 | 见下 |

### 关于 `(short)` 标记

列表页、卡片页、目录页**内容天然短**。若所有档位都拿到了内容只是短于阈值，脚本会返回最长结果并在引擎标签后加 `(short)`，而不是直接报错。

看到 `(short)` 时：
- 内容本身是对的 → 忽略，或调低 `--min-length`
- 内容确实残缺 → 换 `--selector` 或升档重试

完全拿不到任何内容（各档位都异常）才会真正报错。


## 十三、抽取判据与云端通道（2026-12-05 联网实测补充）

来源：[trafilatura](https://trafilatura.readthedocs.io/en/latest/) · [readability](https://github.com/mozilla/readability) · [Scrapling](https://scrapling.readthedocs.io/) · [crawlee](https://crawlee.dev/) · [Firecrawl](https://github.com/mendableai/firecrawl) · [Tavily API](https://docs.tavily.com/documentation/api-reference/endpoint/search)（Jina Reader 全站 `fetch failed`，其计费口径**未取证**，不写数字）。

### 判据一：SPA 壳看「汉字数」，不看字符数

`lxml.text_content()` 会把 `<script>` 里的 JS/JSON 一起算进来。实测掘金首页 **79,965 字节 → text_content 得 41,598 字符，但汉字数 0**；先剔除 `//script|//style|//noscript` 后只剩 691 字符。

```python
from lxml import html
doc = html.fromstring(raw)
for n in doc.xpath('//script|//style|//noscript'):
    n.getparent().remove(n)
text = " ".join(doc.text_content().split())
cjk = sum(1 for ch in text if "\u4e00" <= ch <= "\u9fff")
```

→ **判据：`cjk < 200` 即判「未渲染/空壳」，直接升 `--tier medium`，不要按内容长度升档。**

### 判据二：同站重抓看「每 KB 汉字数」相对基线

静态中文站（oschina / people / sina / ruanyifeng）剔噪后 **每 KB HTML 的汉字数稳定落在 10–40**。

→ **判据：同站重抓若 `cjk/KB` 跌到基线的 1/3 以下 → 判被截断或掉进验证页**，升档重试，别当正文用。

### 判据三：编码对错看 `\ufffd`，汉字数会骗人

把 UTF-8 页面强行按 `gb18030` 解码，汉字数从 **10,121 涨到 13,935**（看着像"解出来了"），但同时产出 **858 个 `\ufffd`**。

→ **判据：`\ufffd` 出现即解码错，一律按 `meta charset` 解码**；不要用"可读汉字变多"当成功信号。（GBK 真样本本轮未采到，标未取证。）

这条与仓库既有机器门同源：`_tools/audit_skill_budget.py` 的第 ③ 轴就是「FFFD（U+FFFD 乱码替换符）= 0」，跑它只需要一个带 PyYAML 的 Python（本机 `Appdata\Local\Doubao\...\python\python.exe` 3.13 有，dsh 自带的 3.12 没有）。**抓完正文要落进技能/文档时，先跑一次机检再谈内容对错。**

### 判据四：文档站首次就走 `.md` / `llms.txt`

Firecrawl、Tavily 一类文档站在 URL 后加 `.md`，或读站点根 `/llms.txt`，直接拿纯 Markdown。实测 `docs.tavily.com/.../endpoint/search` 走 HTML 被导航噪音截断，改 `.md` + `llms.txt` 才拿到完整参数表（batch 上限 20、`failed_results` 语义、432/434 错误码全在里面）。

→ **判据：文档站首次就加 `.md`；返回 200 但只有导航 → 立即改 `.md` 重试一次，再考虑升档。**

### 判据五：开工先测本地解析依赖在不在

本机实测：`python` 只有 `lxml`，`trafilatura / scrapling / bs4 / curl_cffi` **全部 ModuleNotFoundError** —— 也就是说「L1 本地解析」默认不可用。

```bash
python -c "import trafilatura" 2>&1 || echo "L1 不可用：先按第六节装依赖，或直接走 L0/L2"
```

### 退化顺序（每级最多重试 1 次即换路，别在原地空转）

| 级 | 通道 | 用它的条件 | 失败判据 |
|---|---|---|---|
| **L0** | 内置 `web_fetch` | 普通公开页第一选择，**不花任何额度** | 403/反爬/空正文/需登录 |
| **L1** | 本地 trafilatura / scrapling(HTTP 档) / lxml | 依赖已装（见判据五）、批量同构页面 | 依赖缺失，或 `cjk<200` |
| **L2** | 云端解析 | L0/L1 都拿不到正文 | 见下表额度口径 |
| **L3** | 浏览器（`--tier medium/hard` → `browser-automation`） | JS 渲染、点选、登录态 | 仍空 → 如实报告，不编造 |

**L2 内部的先后与额度**（次数/credits 计费，失败也可能照扣）：

| 服务 | 免费额度 | 限流 | 关键坑 |
|---|---|---|---|
| Tavily | 1,000 credits/月，**支持 keyless 试跑 search/extract** | 100 RPM | `basic` 1 credit / **5 个成功 URL**；批量上限 20 |
| Firecrawl | 1,000 credits/月 | `/scrape` 10 次/分、`/crawl` 2 次/分；浏览器并发 2 | **403/404 错误状态页照扣 1 credit** |
| 百炼 `WebFetch` MCP | 按套餐次数（见 `research/bailian-mcp`） | 并发压到 3 | `401` 是**密钥问题不是抓取问题**；`11200051` 降并发；会话 404 重新 initialize |

→ **判据：L0/L1 没失败不要先花额度；要上云端先用 Tavily keyless 试一次（零成本、一批 20 URL），空了再上 Firecrawl，最后才动用按次计费的百炼额度。**

## 十四、Scrapling 三处工程机制（2026-12-13 实拉 GitHub 原文）（全文见 references/knowledge-base.md）
## r1311C-1 · 抓取结果要分两个问题：内容多旧（新鲜度）与条目是否还存在（活性）（全文见 references/knowledge-base.md）
## r1311C-2 · 验证“我拿到的是缓存还是现场”：命中状态、时间戳、来源 URL 三件证据（全文见 references/knowledge-base.md）
## r1311C-3 · `200 + 内容非空` 只证明抓取成功，不证明条目仍有效：优先取源站（全文见 references/knowledge-base.md）
## r1340C-1 · 抓取结果的“状态”与“错误”分家：4xx/5xx 是结果、正文有界且标（全文见 references/knowledge-base.md）
## r1340C-2 · 一个能力两个操作，共用一套选择/中止/错误词表；平行方法对是有意为之（全文见 references/knowledge-base.md）
## r1340C-3 · provider 选择在运行期解析、绝不依赖注册顺序；歧义即报错（全文见 references/knowledge-base.md）
## r1340C-4 · 可用性检查必须廉价且不发网络；readiness（全文见 references/knowledge-base.md）
## r1340C-5 · 取回请求故意最小化（不含超时/格式/提示/抽取参数）（全文见 references/knowledge-base.md）
## r1439A-2 · 抓取交付是三条正交判据：请求成功 / 条目活性 / 交付合规（全文见 references/knowledge-base.md）
## r1442C-3 · 抓取验收按"交付物契约"判，不按请求成功判：200（全文见 references/knowledge-base.md）
## r1484B-1 · 抓站先找站内搜索端点：通用引擎对单站 top-10 平均漏 64%（全文见 references/knowledge-base.md）
## r1534A-3 · 抓不到接口不要猜：让浏览器真走一遍抓 HAR（全文见 references/knowledge-base.md）
## r1549B-1 · 文档站自己公布的 agent 检索端点：`agent:endpoint（全文见 references/knowledge-base.md）
## r1549B-2 · 一次检索拆"自包含目标 + 2–3 条短关键词"，再用（全文见 references/knowledge-base.md）
## r1612B-3 · 发现型抓取配额分账与跨 run 去重：关键词不是用户时间线的过滤器（全文见 references/knowledge-base.md）
## r1612C-3 · 检索面的 categories 不是索引：`categories:["re（全文见 references/knowledge-base.md）
## r1615A-2 · 网页清洗的删改判据：冗余标签四条件齐才删、表格 covered（全文见 references/knowledge-base.md）
## r1616B-1 · 富文本抽取按“复用目的”选字段：代码缩进、公式空位、线程去重与 HTML（全文见 references/knowledge-base.md）
