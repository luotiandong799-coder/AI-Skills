---
name: web-scrape
description: 抓取公开网页并清洗为 Markdown、纯文本、HTML 或结构化 JSON，支持列表字段提取与批量采集。适用：读取/抓下指定 URL 或公开站点内容。不适用：需登录/付费墙/验证码页面（转 browser-automation）或社媒平台全网调研（转 agent-reach）。
module: KI
modules: KI,OI
version: 1.1.13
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

产出：每个页面一个文件（扩展名随 `--format` 变）+ `_report.md` 汇总（成功/失败、字符数、引擎、档位、耗时、失败原因）。

特性：失败不中断、礼貌间隔（默认 1.5s/页）、auto 档自动升档、支持 `--format`。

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

## 十四、Scrapling 三处工程机制（2026-12-13 实拉 GitHub 原文）

来源：`D4Vinci/Scrapling` 的 `docs/parsing/adaptive.md`（SHA `b91867fc`）、`docs/spiders/advanced.md`（SHA `4a901e43`）、`README.md`（SHA `32648b5c`）。以下均为**文档事实**（未在本机复现），版本以 main 分支 2026-12 为准。

### 判据一：页面改版免维护靠「存特征 + 相似度重定位」，不是靠写更稳的选择器

- **保存阶段**把元素不可再生特征入库：标签名、文本、属性名与值、兄弟标签名序列、路径标签名序列，外加**父节点**的标签名/属性/文本；键是「域名 + identifier」，默认 SQLite（`Selector` 未传 url 时域名记为 `default`）。
- **匹配阶段**把全页元素逐个与已存特征算相似度、取最高分返回。比较是模糊的，连 class 的书写顺序都参与打分。
- 用法：`page.css('#p1', auto_save=True)` 存档 → 改版后同一选择器 `page.css('#p1', adaptive=True)` 兜底重定位；手工路径 `page.save(el,'id')` → `page.retrieve('id')` → `page.relocate(dict)`，适用于任何选择方式（含 `find_by_text`）。
- **三个边界必须知道**：① 一次选择只保存**第一个**元素（逗号并联的选择器各自独立执行，不受此限）；② 站点换域名或改走 web.archive.org 镜像时，用 `adaptive_domain='example.com'` 归并，否则按新域丢弃旧档；③ 同 identifier 再存会**覆盖**，只留最新。
- 重定位错了：换更具体选择器重存，或改成保存**父节点**（带上下文）再 relocate。已知缺陷见文档 Troubleshooting（无匹配先 `retrieve()` 查有没有存上）。
- **提升层：工作流**——列表页/详情页改版，从「改代码+回归」降为「存一次 + 兜底重定位」；但它是**猜测**不是保证，关键字段仍要跑一次内容校验。

### 判据二：限速用「实测延迟收敛 + 被拦翻倍」，别拍一个固定 delay

- 参数：`autothrottle_enabled=False`（默认关）、`autothrottle_start_delay=5.0`、`autothrottle_max_delay=60.0`、`autothrottle_block_backoff=True`。
- 收敛方向：每个域把延迟**朝服务器实际响应耗时**移动（0.5s 响应的站稳定在约 0.5s 延迟，约等于 1 个请求在飞）；**尖峰立即生效、不取平均**，所以变慢快、恢复慢。
- 目标并发解析顺序：显式 `autothrottle_target_concurrency` → `concurrent_requests_per_domain` → 1；最终延迟 = 目标延迟 / 目标并发，因此通常不用设 target。
- **关键洞察**：429 / 403 / 验证页往往**比正常内容返回更快**，纯延迟模型会把"更快"读成"可以加速"。所以任何非 2xx 或 `is_blocked()` 命中的响应，一律把该域延迟**翻倍**（0.5→1→2→4…封顶 `max_delay`）；`429`/`503` 带 `Retry-After`（数字或 HTTP-date）时**按它来、不翻倍**。
- **三个坑**：① `max_delay` 同时是 `download_delay` / robots `Crawl-delay` 地板的上限，设小了会压过站方要求；② 学到的延迟**不进 checkpoint**，暂停恢复后每域回到 `start_delay`；③ 每域并发上限兼作调速目标，而"睡着"的请求仍占全局并发槽——不设每域上限就会挤占其他域预算；测得延迟含内部重试与浏览器渲染时间。
- **提升层：工作流 / 工具**——礼貌抓取的参数从"拍脑袋"变成"按对方真实速度自适应"，被拦时自动退避、恢复后自愈。

### 判据三：调解析逻辑用「按请求指纹回放」，不是反复打对方服务器

- `development_mode=True`：首跑正常抓，把每个响应按**请求指纹**落成 `{fingerprint}.json`（body 走 base64 保二进制，临时文件 + rename 原子写）；后续命中直接进 callback，**跳过** `download_delay`、限流与 `is_blocked()` 重试路径。
- 缓存失效键：`fp_include_kwargs` / `fp_include_headers` / `fp_keep_fragments` 任一改动 = 新请求。默认目录 `.scrapling_cache/{spider.name}/`，相对**运行时工作目录**（不是脚本所在目录），可用 `development_cache_dir` 覆盖。
- 统计照记：`cache_hits` / `cache_misses` 单列，且命中仍计入 `requests_count`、`response_bytes`、状态码分布；`robots_txt_obey=True` 时 robots 检查发生在缓存查找**之前**。
- 纪律：无自动过期，要新数据就删目录；**上线前必须关掉** `development_mode`（回放绕过限速与被拦重试，等于把礼貌抓取变成假象）。
- **提升层：工作流**——同一批页面调 N 次选择器只发 1 次请求，既省时间也降对方压力，与本技能「十一、合规红线」同向。

> 注：本技能的 `scripts/scrape.py` 尚未内置指纹回放缓存与 adaptive 存档，上面三条先作判据；要脚本化时按此改，别另造一套。

## r1311C-1 · 抓取结果要分两个问题：内容多旧（新鲜度）与条目是否还存在（活性）；缓存窗口 `maxAge` 只回答前者（来源：GitHub `firecrawl/firecrawl`·`skills/firecrawl-build-scrape/references/freshness-and-liveness.md`，SHA `b598ce89b03ccc64aead0a34bf1a762c25e97613`，2026-12-14 r1311C 经 GitHub 工具实拉全文；逐串命中 `Two separate questions. Keep them separate in code` / `Freshness — how old is this content? Controlled by maxAge` / `Liveness — is the thing the page describes still active?` / `Set maxAge explicitly when the feature has a real staleness bound` / `maxAge: 0 skips index reuse and takes the live scrape path` / `surfaces live-site failures that a reused copy would have masked`；全库 `cacheState` 0 / `cachedAt` 0 / `内容活性` 0）
- **★两个问题写进两个变量**：“这份内容有多旧”由缓存窗口决定（可自动）；“页面描述的东西还在不在”只能由应用按源站语义判断（不可自动）。把两者揉成一个“是否最新”的布尔值，等于让缓存替你判断业务状态。
- **★`maxAge` 三种用法**：省略＝让服务按域名自适应（多数读的正确默认）；显式给值＝该功能确实有过期上限；`0`＝跳过索引复用走现场抓。`0` 的代价是延迟，收益是**暴露被复用副本掩盖的站点故障**——只在对“过期会导致错误或昂贵决策”的读上这样花。
- **★解析类接口不吃这个旋钮**：不缓存的接口忽略客户端传入的窗口也不存结果，别在那里调参自我安慰。
- **与 `缓存失效键` 条分工**：那条管本地指纹回放的键与统计；本条管**服务端索引复用的窗口语义与两个问题的分离**，重叠约 30%。→ **提升层**：工作流（抓取语义分层）／可复用 Skill（新鲜度预算）。

## r1311C-2 · 验证“我拿到的是缓存还是现场”：命中状态、时间戳、来源 URL 三件证据；而 `url` 相等只能证明“可能没重定向”（来源：同上；逐串命中 `cacheState — "hit" or "miss", present only when index reuse was eligible` / `With maxAge: 0 the field is absent, which is itself the confirmation that no indexed copy was used` / `cachedAt — ISO timestamp of the reused copy, present on a "hit"` / `url — the URL the response came from` / `Differing values mean the request was redirected` / `Equal values are not proof that no redirect occurred, because url falls back to the requested URL when the engine reports none`）
- **★命中证据要看三件**：`cacheState`（hit/miss，只有在“有资格复用”时才出现）、`cachedAt`（复用副本的时间戳，仅 hit 时给）、`url`（响应真正来自哪个 URL）。三者一起才说明“我拿到的是哪一份、多旧、从哪来”。
- **★字段缺席也是一种证据**：设了 `maxAge: 0` 后 `cacheState` 缺席，本身就是“没有用索引副本”的确认——不要把“没这个字段”当成“没实现”。
- **★反向证据的不对称必须写清**：`url` 与请求 URL 不同＝一定发生过重定向；相同＝**不能**证明没重定向，因为引擎不上报时 `url` 会回落到请求 URL。→ 判据：**只把“不同”当证据，“相同”当过证据就等于把缺失当否定**。
- **提升层**：工具（响应元数据校验）／可复用 Skill（抓取证据三件套）。

## r1311C-3 · `200 + 内容非空` 只证明抓取成功，不证明条目仍有效：优先取源站 API 的状态字段，证据不足就停在 `unknown` 而不是猜 active（来源：同上；逐串命中 `200 plus non-empty content means the fetch succeeded, not that the item described by the page is still active` / `plenty of sites serve a full page for a removed record` / `Prefer a source-specific API or identifier where one exists` / `Those usually state a status that the rendered page only implies` / `keep the state unknown and stop before an expensive or irreversible step rather than assuming active`）
- **★状态码不是业务状态**：下架/删除的记录常常照样返回整页，抓取成功与“还在售/还在招/还生效”是两件事。→ 判据：**涉及“是否仍有效”的结论，必须有页面内的源站信号，不能拿 200 顶替**。
- **★能用源站 API/标识取状态就别读渲染页**：API 直接给状态，渲染页只能“暗示”。→ 判据：**同一事实有两个来源时，选那个“说”而不是“暗示”的**。
- **★不确定就 `unknown` 并停**：在昂贵或不可逆动作（下单、报名、删除、发布）之前，证据不充分时保持 unknown 并停手，而不是默认 active 往前冲。
- **与 `四·结构化提取` 分工**：那条管字段抽取的 schema；本条管**抽取结果之外的“存在性状态”判定与停手点**。→ **提升层**：工作流（存在性判定链）／可复用 Skill（不可逆动作前的证据闸）。触发词：200 not active、unknown state、source-specific API。

## r1340C-1 · 抓取结果的“状态”与“错误”分家：4xx/5xx 是结果、正文有界且标 truncated，错误只留给无法安全取回；来源字段不全就不许编造（来源：deepseek-harness `docs/subsystems/web.md`，SHA `2e81642262a508d1b4e157a6fdeca204790773e5`，2026-12-15 r1340C 经 GitHub 工具实拉全文；逐串命中 `A successful network fetch of a 404/500 returns a WebFetchResult with the status code and a bounded decoded body` / `HTTP status is part of the fetched resource state, not automatically a failure` / `WebError is reserved for failures to safely retrieve or represent the resource` / `the seam truncates sources[] and sets truncated` / `title, snippet, summary, and publishedAt are optional because not every provider returns them`）

- **★两种失败要分开**：`WebFetchResult` 里带 `statusCode` + 有界正文 + `truncated`，**404/500 是一次成功的取回**；`WebError` 只表示“没能安全取回或没法表示”（URL 非法、被策略挡、超长、超时、证书错、内容类型不支持）。判据：把 500 当异常抛出 ⇒ 模型看不到页面自带的错误说明与“该不该重试”的线索；把 DNS 失败当空正文 ⇒ 模型以为页面是空的。
- **★边界必须显式标出而不是静默**：正文被截就置 `truncated`；检索超上限就在返回路上截断 `sources[]` 并置 `truncated`——**上限由消费者定（默认 10），在回来的路上强制**，provider 自带 count 参数只是成本优化，不能替代强制截断。
- **★可选就是可选**：`WebSearchSource` 只有 `url` 必填，`title`/`snippet`/`summary`/`publishedAt` 允许缺；缺了显示 `title ?? hostname(url)`，**不要让适配器编一个**——“强制适配器补齐”等于让整层说谎。
- **★与既有条分工**：`wb-debug-loop` r1130B 讲“客户端 `Never Error` 把 4xx/5xx 变成成功、默认只回 body”这一**坏默认**；本条讲**正确形态**：状态码是资源状态的一部分、正文有界可标、错误词表只留给取回失败，重叠约 45%，独有增量 >50%。
- **提升层**：工具（抓取结果契约）／可复用 Skill（“状态 vs 错误”分家判据）。

## r1340C-2 · 一个能力两个操作，共用一套选择/中止/错误词表；平行方法对是有意为之（来源：同上，SHA `2e816422`；命中 `deliberately one ctx.web middle layer` / `one provider-selection policy owner, one abort/error vocabulary, and one product-facing "how this harness reaches the web" configuration API` / `that parallelism is intentional, not a missed extraction` / `Providers register capabilities, not tools`）

- **★合成一层的理由不是“代码像”而是“策略只能有一个主人”**：search 与 fetch 请求 schema 与业务逻辑毫无共享，但选择策略、中止/错误词表、产品面“怎么连网”的配置 API 必须唯一——拆成两套就会让“没配 provider”在两处给出不同形态，前端写两套分支。
- **★分层边界写死**：provider 只注册**能力**（`WebSearchProvider`/`WebFetchProvider`），**工具名、schema、提示指引、展示全在单一 consumer**；换 search provider 不改模型怎么问，换 fetch provider 不改模型怎么给 URL。
- **★平行方法对要接受**：`searchX`/`fetchX` 成对出现是设计代价，别为“去重”硬抽成通用 `run()`——两次操作的参数与失败面本来就不同。
- **判据**：给 search 与 fetch 各建一套注册表 ⇒ 同一能力两套错误码；把工具 schema 塞进 provider ⇒ 换后端就要改提示词。
- **提升层**：工作流（能力面收敛）／可复用 Skill（“唯一策略主人 + 操作并行”判据）。

## r1340C-3 · provider 选择在运行期解析、绝不依赖注册顺序；歧义即报错，不取第一个（来源：同上，SHA `2e816422`；命中 `Selection never depends on registration, config, or HMR order` / `multiple usable providers with no configured id is WEB_PROVIDER_AMBIGUOUS, not first-wins` / `Each operation reads the configured id when it runs` / `WEB_PROVIDER_CONFIGURED_MISSING`）

- **★选择是全序判定，不是“先注册先赢”**：配置 id 命中且可用 → 用它；配置了但未注册 → `CONFIGURED_MISSING`；注册了但不可用 → `CONFIGURED_UNAVAILABLE`；无配置且**恰好一个**可用 → 用它；无配置且多个可用 → **`AMBIGUOUS`（明确报错）**；无配置且无可用 → `UNAVAILABLE`。
- **★“每次操作运行时才读配置”**：保存设置后**下一次** search/fetch 就生效，不必重挂服务、不必重启——但要接受“同一步里前一个调用用旧配置”的事实。
- **★固定偏好只能有一条，且必须写明适用面**：本仓的例外是“无配置时，服务特定模型路由的搜索走 `deepseek-official`（无按次计费），其他路由走 `deepseek-search-api`”——**偏好带着路由条件，不是全局写死**。
- **判据**：先到先得 ⇒ 装第二个 provider 后线上行为静默改变；配置了不存在 id 却回落默认 ⇒ 用户以为在用自己的 key，其实在走平台额度。
- **提升层**：工具（选择秩）／可复用 Skill（“歧义即报错”的注册表判据）。

## r1340C-4 · 可用性检查必须廉价且不发网络；readiness 只决定“工具是否向模型声明”，不是选择输入（来源：同上，SHA `2e816422`；命中 `available(): boolean is a cheap LOCAL check (credential presence, parseable config) and must not make network calls` / `Readiness is not a selection input` / `treat a provider without ready() as ready, and answer true when selection fails` / `a model step that starts after a false answer neither declares nor dispatches the tool`）

- **★两档检查分工**：`available()` = 本地廉价判据（凭据在不在、配置能不能解析），**禁止发网络**；`ready(llmProvider)` = 只看“这条路由有没有可发送的凭据”，同样不发网络。探活写成真打请求 ⇒ 每个模型步骤都多一次往返。
- **★readiness 不参与选择**：它只决定“这一步要不要把 `web_search`/`web_fetch` 声明给模型并派发”；为 false 时**既不声明也不派发**，路由/凭据/注册集一变就重查。
- **★失败方向要选对**：只问“`search()`/`fetch()` 会选中的那一个”，无 `ready()` 视为就绪，**选择本身失败时答 true**——因为操作会带结构化 `WebError` 回来；反过来把失败答 false，会把“配置错了”伪装成“没这个能力”。
- **判据**：把 readiness 当选择依据 ⇒ 没凭据的 provider 反而被选中；把 available 写成真探活 ⇒ 离线时整条工具线都被判死。
- **提升层**：工具（能力声明门）／工作流（按路由的门控）／可复用 Skill（“声明门 vs 选择器”两分）。

## r1340C-5 · 取回请求故意最小化（不含超时/格式/提示/抽取参数）；跨源重定向要新一次调用，同源每跳重验（来源：同上，SHA `2e816422`；命中 `The request deliberately omits timeout, format, prompt, and extraction controls` / `cancellation is a direct execution argument, while presentation and higher-level LLM concerns belong outside safe retrieval` / `A cross-origin redirect requires a new tool call` / `repeats URL validation for every same-origin redirect hop`）

- **★请求只带 URL**：取消是执行期参数（signal），超时/格式/提示/抽取都不进取回请求——**取回阶段一旦接进 LLM 语义，抓回的东西就不再是“原始资源”**；展示与抽取留给上层。
- **★重定向按“同源/跨源”分治**：同源每跳重跑一次 URL 校验并限跳数；**跨源要新一次工具调用**（不让服务端悄悄把模型给的地址改写到别处）；重定向后返回 `url` 是**最终**地址（请求地址另存）。
- **★“不限目的地”是显式设计而非疏漏**：该 seam 明确不限制私网/回环/云元数据，隔离靠网络围栏、`tools/pre-execute` 策略或干脆不给 fetch 工具——**边界声明写在文档里，防护责任写在外层**。
- **★与既有条分工**：`browser-automation` 与 `si-safety` 讲“直连只发公网地址、解析与每次重定向各查一次、SSRF 打云元数据”；本条讲**该 seam 不做限制这一设计边界 + 跨源重定向必须换调用**，重叠约 50%，独有增量 >45%。
- **提升层**：工具（取回请求面）／安全（重定向分治）／可复用 Skill（“取回阶段不接 LLM 语义”判据）。

## r1439A-2 · 抓取交付是三条正交判据：请求成功 / 条目活性 / 交付合规；前两条过了也不等于拿得到能用的内容（来源：arXiv 2612.28703《LexBench-Web-Fetch》+ 开源框架 Webstone `github.com/lexmount/webstone`，v5.0.0 共 532 任务 8 类，2026-12-17 提交，2026-12-19 r1439A 实拉；与 r1311C-3「200+非空≠条目仍有效（活性）」分工：那条管第二轴，本条补第三轴与验收写法；逐串判重 `task-compliant` 0 · `验收范围` 0）
- **★第三轴：交付合规**。请求 200、条目也还活着，正文仍可能是导航壳、登录墙、被截断的首屏，或"要结构化记录却只给散文"。基准把载荷分四类验：**正文文本 / 结构化记录 / 资源链接 / 直接文件**，并分**两个范围**——main（主体内容）与 full（含附录、评论、附表）。同一页在两范围下合规性不同，"抓到了"必须注明按哪个范围。
- **★验收契约按任务写，不按 HTTP 写**：每类任务给程序化契约（字段齐全、条目数下限、文件类型与大小、链接可解析），而不是比文本相似度；只统计"请求成功"会系统性高估可用性。
- **判据**：拿到内容后三问——① 请求成功了吗 ② 页面描述的条目还存在吗 ③ 我拿到的是"这类任务要的载荷、在这个范围内完整"吗。第三问答不上标 `unknown`，不当已获取。
- **提升层**：工具（抓取验收）/ 工作流（三轴判定）。触发词：交付合规、main/full 范围、acceptance contract、JS 壳、登录墙、载荷类型。
## r1442C-3 · 抓取验收按"交付物契约"判，不按请求成功判：200 与文本长度都不构成可用性（来源：arXiv 2612.28703《LexBench-Web-Fetch: A Live-Web Content Acquisition Benchmark for Agent-Oriented Browsers and Web Tools》，2026-12-17 提交，532 任务 / 8 类 / v5.0.0，2026-12-19 r1442C 实拉；逐串判重 `LexBench` 1 处非本节轴 · `抓取基准` 0）
- **★"请求成功 ≠ 交付可用内容"是被独立基准量出来的**：5 种浏览器抓取配置在"请求成功"与"任务合规交付"之间差距显著，且**按任务类别差异巨大**（静态/动态/热门/受限页、长文、文档、内嵌媒体、直连媒体文件各自不同）。
- **★验收契约分四类交付物**：交付的**文本**、**结构化记录**、**资源链接**、**文件**，每类用任务特定契约程序化校验；并要在**两个范围**上分别判——只看主内容（main）与看全文（full），很多"抓到了"只满足前者。
- **★除状态码与文本相似度外要单列指标**：有效性（契约通过率）、延迟、成本三轴一起报，否则"快而空"会被记成好结果。
- **判据**：抓取任务收尾时逐项打勾——目标交付物是哪几类、验的是 main 还是 full、有没有程序化契约（不是人眼看"差不多"）、该类页面的通过率是多少。**提升层**：工作流（抓取验收）／工具（契约检查表）。触发词：LB-WF、交付契约、main/full、请求成功≠可用。

## r1484B-1 · 抓站先找站内搜索端点：通用引擎对单站 top-10 平均漏 64%（来源：arXiv 2612.26861 WebSearchActions）

- **来源**：arXiv 2612.26861，2026-12 提交，2026-12-20 r1484B 实拉 abs；逐串判重 `2612.26861` 0 · `SearchAction` 全库 0 · `站内搜索` 仅 caigou 采购验收泛提。
- **★做法**：站点若在页面里声明了 `schema.org/SearchAction`（一份"本站搜索 URL 模板"），就能直接拿它当检索入口做联邦式抓取，不必只靠通用搜索引擎。作者据此从 Web Data Commons 2024 版整理出 6,713,767 个域名上的 7,941,993 个已声明端点，实测 130,484 个可用。
- **★为什么值得做**：把通用引擎限定在单站检索时，该站**自身 top-10 结果平均有 64% 不在通用引擎结果里**——站内搜索能进到通用引擎没索引的页面。
- **★选站比检索更难**：同一需求该先打哪个站，是独立子任务；该基准（586 条查询）上 LLM 重排器 nDCG@10 = 0.669，词匹配基线 BM25 只有 0.276。判据：**多站抓取不要写成"一个搜索引擎轮着换"，要写成"先选站、再打站内端点"**；站内端点取不到时再退回通用引擎。**提升层**：工具（检索入口选择）/ 工作流（抓取路径）。

## r1534A-3 · 抓不到接口不要猜：让浏览器真走一遍抓 HAR，再让模型照真实流量生成客户端，抓包与生成分开 · 来源：GitHub `kalil0321/reverse-api-engineer`（README SHA `91904a71d396a1dcdfcbb325e550f886f87fbfcd`，MIT，2026-12-22 r1534A 经 GitHub 工具实拉；GitHub Trending 341★/日）
- **流程**：给"网站 + 要拿到什么" → 浏览器（人开或 agent 开）真的操作页面 → 网络流量存成 **HAR** → 模型读这份真实流量，写出**有类型**的客户端（Python / TS / JS / Go / Java / C# / PHP / Ruby / C / PowerShell 之一）+ README + `example_usage`。
- **★抓包与生成解耦**：同一份 HAR 可反复重生成（`engineer <run_id>`），换语言、换模型都不用重抓；反过来 chrome-mcp 模式复用真实登录态却**不落 HAR**，就失去重生成能力——要可复现就别省这一步落盘。
- **三模式按"谁开浏览器"分**：`manual`（人驱动、模型只生成）／`agent`（agent 自主抓，Playwright MCP 或真实 Chrome）／`engineer`（对已有抓包重生成）。选择依据是"能不能拿到登录态"与"要不要重跑"。
- **产物必须真跑一次**：交付含 `example_usage`，用 `run <run_id> --file api_client.py` 实际执行并核输出字段；生成代码在本地执行前先审阅（流量与页面内容都是不可信输入）。
- **边界**：强反爬站点会挡抓包或必须人工交互；这里利用的是站点自己已在用的接口，**不是绕过鉴权**——要登录/付费墙的内容仍不在本技能范围。
- **判重**：与 §r1439A-2 / §r1442C-3（交付三轴与契约验收）、§r1484B-1（站内搜索端点）分工——那几条管"抓回来的东西合不合格、先找哪个入口"，本条管**页面根本没有干净 DOM 可解析时，怎么从真实流量拿到结构化数据**；全库 `HAR` 0 命中、`抓包` 0 命中、`reverse-api` 0 命中。
- **★提升层**：工具（HAR → 客户端流水线）／工作流（抓包 → 生成 → 真跑三段验收）／可复用 Skill（先判该走接口还是解析 HTML）。触发词：HAR、reverse API、typed client、engineer run_id、抓包重生成。

## r1549B-1 · 文档站自己公布的 agent 检索端点：`agent:endpoint` 比 `llms.txt` 少爬一层（来源：pipedream.com/docs 首页 183,600 B 与 docs.dify.ai 首页 165,597 B，2026-12-23 r1549B 一手实拉；逐串命中 `Use this search API to find relevant content across this site with keywords or natural-language queries, instead of crawling individual pages. Results are returned in Markdown.` / `agent:endpoint` = `https://pipedream.com/docs/.well-known/search?q={query}` / `agent:method` = `GET` / `agentPointerHref` = `/docs/index.md` / `Fetch the complete documentation index at: /llms.txt` / `Use this file to discover all available pages before exploring further.`）

- **★三类入口别混：目录 / 单页 / 检索**。`llms.txt`（Dify 首页直接写"Fetch the complete documentation index at: /llms.txt"）和 `agentPointerHref` 给的是**目录**，还要逐页取；URL 后缀 `.md` 给**单页纯文本**；`<meta name="agent:endpoint">` 给**检索**——一次关键词查询直接回相关片段，且明说 "Results are returned in Markdown"。→ 判据：要"某个具体事实"，走检索端点；要"通读全站结构"，才用 llms.txt。
- **★抓站前先 grep `<head>` 的 `agent:` 三件套**：`agent:instructions`（怎么用）、`agent:method`（本例 `GET`）、`agent:endpoint`（`/docs/.well-known/search?q={query}`）。这是站点**主动写给 agent 的协议位**，比猜 `llms.txt` 存在与否可靠。
- **★省在哪：导航噪音**。同一份 pipedream 文档首页 183,600 B，正文只占不到 5,000 B，其余是 Mintlify 的 docsConfig、feature flags、navigation JSON；检索端点直接返片段，绕过整个壳。
- **判重**：`research/web-scrape` §261-263 已落 `.md` / `llms.txt`（**目录与单页层**），本条是**检索层**协议位与拿法，重叠约 50%、独有增量约 50%，按增量规则合并保留。
- **提升层**：工具（端点发现与调用）／工作流（先查协议位再决定爬法）。触发词：`agent:endpoint`、`.well-known/search`、`agentPointerHref`、`llms.txt` 只给目录。

## r1549B-2 · 一次检索拆"自包含目标 + 2–3 条短关键词"，再用 `session_id` 续查（来源：docs.openclaw.ai `tools/parallel-search`，6,318 B，2026-12-23 r1549B 一手实拉；逐串命中 `Natural-language description of the underlying question or goal (max 5000 chars). Should be self-contained.` / `Concise keyword search queries, 3-6 words each (1-5 entries, max 200 chars each). Provide 2-3 diverse queries for best results.` / `Session id from a previous result's sessionId. Pass it on follow-up searches in the same task to improve results.` / `Parallel uses it to tune the results.`）

- **★一个请求两个通道，写法完全不同**：`objective` 是**自包含**的自然语言目标（≤5,000 字符，不许出现"上面那个/刚才那条"这类指代）；`search_queries` 是喂检索器的关键词串（每条 3–6 词、最多 5 条、推荐 **2–3 条不同角度**、每条 ≤200 字符）。→ 判据：把整段问题当 query 丢进去是最常见的无效检索；关键词通道要的是**去语境化的短串**，目标通道才承载上下文。
- **★同任务续查带 `session_id`**：把上一轮结果里的 `sessionId` 传回来，"improve results" 是原话；长度上限付费 1,000 字符、免费 100 字符（超了就是截断，别指望长 ID）。
- **★`client_model` 传真实模型 slug**（如具体模型名）会让排序按该模型调优；不传则按默认策略——同一问题不同模型跑出不同排序，归因时要把这个字段算进去。
- **★`count` 1–40**，默认跟 `tools.web.search.maxResults`，没配就是 5；要靠"多给几条"提高命中率时记得这是显式参数，不是模型自觉。
- **判重**：全库 `search_queries` / `client_model` 0 命中；`objective` 命中处均为"任务目标"别义，重叠 <15%。
- **提升层**：工作流（查询构造模板）／工具（参数字段语义）／可复用 Skill（"检索三件套"：自包含目标、2–3 短查询、续查 ID）。触发词：`objective`、`search_queries`、`session_id`、`client_model`。
- **r1610C-4** 抓取失败语义与提取兜底：FetchResult 四态 success/empty/partial_failure/failure + 具名 failures，空结果与失败不混，部分失败保留健康源；result.collect 把重试留协程内；RSS 同主机串行、等待重试保留自己的槽、结果保配置顺序；Reddit 429 只重试一次；全文提取任何失败回退 feed 摘要，Firecrawl 60s/65s 超时不自动重试（来源：Horizon docs/scrapers.md + extractors.md，r1610-C 实拉；逐串命中 `A successful request with no new items still counts as successful` / `A feed waiting to retry keeps its slot` / `the feed content is used as a fallback`）

## r1612B-3 · 发现型抓取配额分账与跨 run 去重：关键词不是用户时间线的过滤器；回复扩展二次计费要设上限与点赞门槛

- **Twitter（Apify）：** `users` 取用户时间线（`source_mode: profiles`），`keywords` 是**独立**的 `source_mode: search` 搜索 run，**不是**对 users 时间线做过滤；每个关键词各起一个 run、各计一份 Apify 费用，二者可单独使用；Apify 模式下每个 profile/关键词 run 请求 `max(100, fetch_limit)` 条，**不是合并上限**（2 用户 + 1 关键词 = 3 个发现 run × 100 条）；合并结果先按时间窗过滤、再按 tweet ID 跨 run 去重。`fetch_reply_text: true` 再为重要推文起**第二次** Apify run 抓回复，`max_replies_per_tweet` 限制每条存多少回复（按互动分排序），`max_tweets_to_expand` 限制每轮扩展 run 数、`reply_min_likes` 设回复点赞门槛；评论存 `comments` 不混进正文。
- **OpenBB：** 跨 watchlist 按文章 URL 去重；跳过字段不全（缺 URL/title/date）和早于当前时间窗的行；某个 provider 调用失败仍继续抓其他 watchlist；可选依赖未装要报 source failure，不是空成功；**所有**尝试的源都失败时 CLI 失败。
- **判据：** 建发现任务先分“按人”与“按关键词”两条账；给每个独立 run 算配额；扩展抓取（回复/详情）单独设全局上限+质量门槛；跨 run 用稳定 ID（tweet ID / URL）去重；可选能力缺失要显形为失败。
- **来源：** GitHub `Thysrael/Horizon` `docs/scrapers.md`，12,263 B，SHA `cd40225051512d8119fa700db3c9f5c4dffa3860`，2026-12-25 r1612-B 经 GitHub MCP 实拉；逐串命中 `start separate search runs, independently of the configured users` / `This is not a combined limit` / `Each keyword adds an actor run and associated Apify usage` / `merged with deduplication by tweet ID across all runs` / `cap on reply expansion runs per pipeline cycle, to control Apify credit usage` / `Deduplicates duplicate news across watchlists by article URL`。
- **判重：** `max_tweets_to_expand` / `reply_min_likes` / `max_replies_per_tweet` / `fetch_limit` / `tweet ID` 全库 0 命中；`Apify` 1 处为旧条平台名；与 r1610C-4（FetchResult 四态/失败回退/RSS 同主机串行/Reddit 429）重叠约 30%，本条增量是**多发现维度独立计费、扩展 run 上限与点赞门槛、跨 run ID 去重**。**提升层**：工作流（发现任务配额分账）／工具（抓取参数语义）。触发词：keywords 独立 run、fetch_limit 非合并上限、reply expansion cap、reply_min_likes、按 tweet ID 去重、OpenBB URL 去重。

## r1612C-3 · 检索面的 categories 不是索引：`categories:["research"]` 只过滤普通网页搜索，不给摘要检索/相关工作扩展/全文段落；开发问答同理

- **先定检索面，再看查询**：Firecrawl `/search` 是**发现、排序、选源**，输入是 query 不是 URL；已知 URL 用 `/scrape`，需要点击/填表/分页再升 `/interact`。`/search` 与提取要概念分开，除非明确要抓搜索结果页；成本或延迟敏感时优先**选择性二次提取**，不要全量 hydration。要写清需要 snippets、URLs 还是 full result content，保持 query 契约稳定。
- **`categories:["research"]` 不是论文索引**：它只是把**普通网页搜索**过滤到研究相关站点（PubMed、bioRxiv、medRxiv、arXiv、出版商站点），返回的仍是**页面结果**——**没有摘要检索、没有相关工作扩展、没有全文段落**。要查正式发表的生物医学/临床/生命科学文献（PubMed/bioRxiv/medRxiv）或 arXiv 预印本，必须换**research paper index**，别用 `/search` 的 category 冒充。
- **`categories:["developer"]` 同理不是开发者索引**：搜 issues、pull requests、README、文档页要换 **developer index**；该 category 只是把普通网页搜索偏向开发者站点。
- **`/interact` 最小化原则**：能直接读就别用 `/interact`；必须交互时只保留解锁数据所需的最小浏览器流程；persistent profiles 仅在确实需要跨会话认证态时用；若需求变成完全开放式浏览器自动化，应评估换 browser sandbox，而不是硬堆 `/interact`。
- **判重**：`categories: ["research"]` / `research-affiliated` / `related-paper expansion` / `full-text passages` / `developer index` / `research paper index` 全库 0 命中；与既有 r1549B-1（agent 检索端点）/r1549B-2（搜索 query 字段）互补，本条只补**网页搜索 vs 专用索引的检索面边界**，重叠 <20%。**提升层**：工作流（选对检索面再组装查询）／可复用 Skill（检索面检查项）／工具（Firecrawl `/search` 参数语义）。触发词：Firecrawl search、categories research、research paper index、developer index、abstract search、related-paper expansion、selective hydration、interact escalation。

## r1615A-2 · 网页清洗的删改判据：冗余标签四条件齐才删、表格 covered cells 留空槽位、图表不从像素推数；盲评只认首跑（全文见 `references/knowledge-base.md` §r1615A-2；提升层：工作流／工具／可复用 Skill）
- 要点：冗余 benchmark 标签行须同时满足 presentation signal + 标签匹配 + 尾部空单元格 + 下一行有数据才丢；重复数据行与真空白行保留。跳过 controls / inactive panels / hidden UI copies，保留 active testimonial 与分隔的流式段落；删推荐旁读 aside，链接只包图片并留 caption。表格从共享 row/cell records 渲染；HTML 留 scope/caption/sections/spans，Markdown 为 covered cells 留空槽位；接受 ARIA table/row/cell roles，CSS grid 仅在行宽一致且有表头证据时当表。图表用 descriptions/axes/series/point labels，绝不从像素位置推数字。请求 Markdown/HTML 与纯文本可能选不同区域，`isArticle:false` 也可能有可读 `bodyText`；评测 manifest 先定死，通过线 ≥0.90 normalized token F1，只有首次 run 算盲评；feed 22 条空 byline 不能证明页面无作者。

## r1616B-1 · 富文本抽取按“复用目的”选字段：代码缩进、公式空位、线程去重与 HTML 边界（全文见 `references/knowledge-base.md` §r1616B-1；提升层：工具／工作流／可复用 Skill）
- 要点：复制代码用 `codeBlocks`，原链接/原缩进用 `html` 或结构化字段；Markdown 预览会把 brace-delimited 语言的 leading tabs 展开到 4 列（行内 tabs、未标语言、Make/Python 保留字面 tabs）。无原 TeX 时 MathML 保留空操作数位（空下标+上标 2 → `x^{2}`）与矩阵列位。X 线程按 status ID 去重、引用帖保留自己的 attribution/timestamp/media，重复文本但不同 ID 仍分开。alternate chart panels 读 `doc.charts`；页面输出按不可信处理，提取器不跑脚本不抓媒体，纯客户端内容取不到；`--strict-markdown` 仍 43/250 失败。
