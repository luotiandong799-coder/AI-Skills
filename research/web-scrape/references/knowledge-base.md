# web-scrape 知识库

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

## r1311C-1 · 新鲜度 vs 活性二分（KB 镜像）（来源：firecrawl `skills/firecrawl-build-scrape/references/freshness-and-liveness.md`，SHA b598ce89b03ccc64aead0a34bf1a762c25e97613，2026-12-14 实拉）
- **两个问题分开**：新鲜度=内容多旧（`maxAge` 可控，省略=按域名自适应，`0`=跳过索引复用走现场抓，代价是延迟、收益是暴露被缓存掩盖的故障）；活性=页面描述的条目是否仍存在（只能应用按源站语义判断）。
## r1311C-2 · 缓存命中三件证据（KB 镜像）

- **命中证据三件**：`cacheState`（hit/miss，仅“有资格复用”时出现；`maxAge:0` 时缺席本身就是“未用缓存”的确认）、`cachedAt`（复用副本时间戳，仅 hit）、`url`（响应真正来源）。`url` 与请求不同=一定重定向；相同**不能**证明没重定向（引擎不上报时回落到请求 URL）。
## r1311C-3 · 200≠仍有效（KB 镜像）

- **200 + 非空 ≠ 仍有效**：下架记录常仍返回整页；优先取源站 API 的状态字段；证据不足保持 `unknown`，在昂贵/不可逆动作前停手。全库 `cacheState`/`cachedAt`/`内容活性` 0 命中。
