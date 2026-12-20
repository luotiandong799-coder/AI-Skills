---
name: agent-reach
version: 1.6.3
description: "MUST USE when user wants to 调研/搜索/查/找 any topic on the internet（全网调研 X、查一下 X、看看大家怎么评价 X、X 上有什么讨论）。Also MUST USE for content on a specific platform: 小红书, Twitter/推特/X, B站/bilibili, Reddit, Facebook, Instagram, V2EX, LinkedIn/领英, YouTube, GitHub code search, 小宇宙播客, 雪球, RSS feeds. 边界：普通 URL → web-scrape；需打开页面/登录态 → browser-automation。"
metadata:
  homepage: https://github.com/Panniantong/Agent-Reach
module: OI
modules: OI,PI
---

# Agent Reach — 互联网能力路由器

14 渠道（5 默认 + 6 可选 + 3 实验）、多后端。**本 skill 存在时必须用它访问这些平台，不要自己发明方案。**

## 常驻规则（全程适用）

1. **体检按需，不默认跑**：只在「任务确实需要该平台」且「登录态 / 后端状态会影响结果」时才跑
   `agent-reach doctor --json`。单平台简单查询、零配置通道（Exa/Jina/V2EX/bili-cli/gh）直接执行，不先体检。
   `active_backend` 有值时按它选命令组；`active_backend: null`
   表示 Doctor 为避免触发浏览器 Cookie 读取或远端写入而没有做实时验证，不代表后端不存在。
2. **默认静默，不声明工具**：干活时不说「正在使用 agent-reach 的 X 平台 / Y 后端」。
   只有三种情况才说明：① 用户主动问数据来源；② 多后端结果冲突需解释；③ 后端/权限差异影响结果。
3. **失败按 references 里的重试链处理**，不要瞎猜命令。
4. **平台数量按任务分级，不默认全网并行**：
   - 简单问题 / 单一明确来源 → **单源优先**（1 个通道）；
   - 需要交叉验证 → **2 个来源**；
   - 社区舆情 / 全网调研 / 多角度综合分析 → **多平台并行**。
   不因为出现"全网""调研"就无脑堆全部平台。
5. **不默认检查更新**：仅在「用户要求更新」「当前任务涉及版本问题」「检测到明显版本兼容异常」时才跑
   `agent-reach check-update`。普通任务不额外调用。发现新版**只提示、不自动更新**，由用户授权后再动。

## 上游能力分级与信任边界（2026-12-02 实拉 `Panniantong/Agent-Reach` README + `docs/install.md`；仓库 116,475 stars / MIT / Python 3.10+，视频号所称 114.8k 为其拍摄时快照）

- **★平台×动作 = 一条"首选 → 备选"的有序工具列表，能力与实现解耦**：原文——"每个平台的每个动作都有一个按顺序尝试的工具列表。比如读 B站视频先用 bili-cli，失败了自动换 B站公开接口；读网页先用 Jina Reader，再用 Exa"，且"换工具只是调整这个列表，Agent 的用法不变"。→ 判据：命令层只承诺语义（search/read/subtitle），后端失效是列表内换档而不是改写调用方；新增平台只加一条列表，不动上游技能。
- **★渠道是三级稳定性承诺，不是一张平表**：**默认**（装好即用、可去掉，如 bilibili/v2ex/github/youtube/web）/ **可选**（要登录或额外 Key，说一句"帮我加上 XX"才装：小红书、雪球、boss、小宇宙、LinkedIn、Reddit）/ **实验**（能用但反爬更严，"可能随时失效"：Twitter、Facebook、Instagram）。→ 判据：实验渠道先给可替代路径、不承诺结果；"昨天能今天不行"的正确答案是等级与反爬，不是当成 bug 猛重试。
- **★凭据边界 = 专用浏览器 + 单站复制 + 只读**：登录态平台用 Agent Reach 自己的浏览器后台运行、不弹窗；首次用某站只复制 Chrome 里**这一个站**的登录，原浏览器不变、**不读密码库**；能力面只到搜索与读取——"不发帖、不评论、不点赞、不私信"；复制来的通常是主账号，建议换小号；Key 在本地终端 `agent-reach configure groq-key` 填，不发在聊天里。→ 判据：任何"帮我登录 / 给我密码 / 贴 Cookie"都转成用户本人操作，不由 Agent 代持。
- **★安装与排障只认官方 release + JSON 契约**：PyPI 上叫 `agent-reach` 的包**不是本项目**，网盘转载包同样不装，唯一入口是 `raw.githubusercontent.com/Panniantong/Agent-Reach/main/docs/install.md`（`uv tool install .../releases/latest/download/agent-reach.zip` 后 `agent-reach setup`）；1.6+ 每条命令输出**单个 JSON**，读 `ok` / `result` / `error.hint`，失败照 `error.hint` 的原文命令执行、不自造替代命令；`agent-reach version` 是三态判据（输出 JSON=1.6+、纯文本 `Agent Reach v1.5.0`=旧版、not found=未装）；`setup` 产出的 `installation_report.markdown` 必须**原样转述**，不改写、不重排、不加料。
- **★状态收口在一个目录，卸载可逆**：渠道工具、各站登录、设置全在 `~/.agent-reach/`，不散落；升级（`agent-reach update` 一次更新程序+各渠道工具+skill）、迁移、删除都只动这里；卸载要**先列出将删项、用户确认后再删**，且只删它自己装的东西。

**提升层**：工具（平台后端阶梯、JSON 错误契约）/ 工作流（凭据代持边界、可逆安装卸载）/ 可复用 Skill（能力分级声明、安装器即文档）。触发词：Agent Reach 安装/升级/卸载、doctor 状态、渠道等级、实验渠道失效、登录复制、小号、Groq Key、PyPI 同名包、installation_report、error.hint。

## 排障与版本治理：错误码即动作、doctor 九态、回滚配方（2026-12-02 经 GitHub 工具实读 `llms.txt` 3,079B / `docs/troubleshooting.md` 6,453B / `docs/install.md`；同日云主机实装 1.6.1 并跑 doctor/check 复核）

- **★错误码是"下一步动作"的枚举，不是错误描述**：`NEED_SETUP`（缺工具/Key/浏览器连接→`doctor` 看 problems，再 `add <channel>`）、`NEED_LOGIN`（用户本人 `login`，**不得删凭据去修连接或平台验证错误**）、`UPSTREAM_BROKEN`（**不要循环重试**；查 pinned 版本与上游 message，仍坏就带 message 提 issue）、`TIMEOUT`（加大 `--timeout` 或配代理）、`RATE_LIMITED`（**顶层没有 `retry_after_seconds` 字段**，秒数在 `error.hint` 里写作 "Wait N seconds before retrying this channel."，照此等待，**不换账号也不手动换后端继续打**——这是反封禁边界；程序自身的后端阶梯只各试一次）、`NOT_FOUND` / `BAD_INPUT`（用 `agent-reach channels` 取合法动作）。每条失败都带 `error.hint`，通常就是下一条命令。
- **★doctor 是九态（不是七态）+ 一个回归位，且按固定优先级判定**：`not_added` → `needs_setup`（缺工具/setup 报错）→ 有 24h 新鲜证据时按失败归因：全 `NEED_LOGIN`→`needs_login`、全 `RATE_LIMITED`→`cooldown`、全 `PLATFORM_BLOCKED`→**`needs_user_action`**（注意状态名不是 PLATFORM_BLOCKED）、其余→`broken`；全通过→`search_ready`（`check --search` 限定）或 `ready`；无新鲜证据→`unverified`。另有 `regressed: true` = 上次通过、本次失败。→ 判据：`search_ready` 不等于全动作可用，读/字幕要各自 `check <channel>`；`needs_user_action` 才对应"停手找用户"。
- **★验收证据是逐动作 + 指纹绑定的，换环境即作废**：源码 `fresh_actions()` 里每条动作证据绑 fingerprint（版本 + 代码签名 + channel + profile + proxy + session_revision + 渠道工具版本），超出 24h（`CHECK_FRESH_SECONDS`）失效；`RATE_LIMITED` 的证据只保 1 小时。→ 判据：换代理、换登录 profile、升级程序或渠道工具后，之前的 `ready` 会自动退回 `unverified`，必须重跑 `check`，不能拿旧结论当已验收。
- **★`ok` 是"这条命令至少一条后端路径通"，不是每个后端都通**：`check` 的 `results[].attempts` 逐后端记录（如 github 先 `gh` 得 `NEED_SETUP` 再回落 `github-api` 成功；web 的 jina 报 `UPSTREAM_BROKEN` 而 exa 成功，通道仍判 `ready`）。→ 判据：看 `results[].passed/verified` 与 `attempts`，别只看顶层 `ok`；失败动作的 `error.code` 才是归因。
- **★保存的会话不是认证证据，阻塞要分两级**：`login` 打开的专用窗口里存下的状态**不等于已登录**，验收必须 `check <channel> --search`；`PLATFORM_BLOCKED` = 停手、让用户看官方页，`BUSY` = 另一个 Reach 命令正占用同一浏览器、排到之后（单浏览器是串行资源）。Boss 需已存在的 CDP 页并 `browser bind`，只有显式 `--new-browser` 才开它自己的持久 profile，**不得清风控锁或换 profile 硬闯**。
- **★升级可回滚，坏版本按"程序+工具+skill 一起对齐"回退**：`uv tool install --force .../tags/v<previous>.zip` + `agent-reach update --sync-only`；有测试版本的渠道工具保持 pinned，其余取 floor/exclude 内最新；移除的默认渠道**跨更新保持移除**（`add` 才回来）；发现新版时任何 JSON 都带 `meta.update={current,latest,notes}`——先告知用户、同意后再更新。端口冲突（9222 被别的自动化浏览器占用）用 `configure browser-port 9333` 迁移，**不关别人的工具**。
- **★技能只有一份真本，其余是链接**：真本在 `~/.agents/skills/agent-reach/SKILL.md`，`setup`/`update` 把它链接进机器上其它 AI 的技能目录，`skill link <dir>` 增接、`skill unlink <dir>` 让某 AI 不再被 setup/update 触碰；Windows 不允许链接时退化为副本并由 update 刷新。→ 判据：改内容只改真本，不逐份改副本。

**提升层**：工具（错误码路由、doctor 状态机、端口/回滚）/ 工作流（验收口径、反封禁边界、共存优先）/ 可复用 Skill（单真本 + 链接分发）。触发词：NEED_LOGIN、NEED_SETUP、UPSTREAM_BROKEN、RATE_LIMITED、error.hint、doctor、search_ready、needs_user_action、regressed、fresh_actions、fingerprint、attempts、BUSY、update --sync-only、browser-port、skill link/unlink。

## 1.6.1 回归类：空成功、登录复制假成功、上游原话透传（2026-12-09 经 GitHub 工具实拉 `CHANGELOG.md` / `llms.txt`，仓库 commit `8d9ecc1`；本 skill 早前读的是 1.6.0 文档与 1.6.1 实测，以下三条是 1.6.1 补丁的增量修订）

- **★`ok: true` 不等于有结果：空 `items` 必须按失败处理**：1.6.1 修的是"明明能查却报错"和"显示成功但内容是空的"两类回归（全网搜索、Reddit、小红书、B站）。→ 判据：验收看**非空 `items` + 目标字段有值**（笔记正文/评论、B站字幕、网页正文），不能只看顶层 `ok`；空结果先查后端是否被反爬降级或返回 HTML，不要把它当"该平台没内容"。
- **★登录复制的"0 条"是失败，不是成功**：1.6.1 规定浏览器后台没开时不再记"复制了 0 条"；手动 `login <渠道> --import-existing` 一条都没复制到会明确报错。→ 判据：看到"复制 0 条 / 已保存会话"一律不算登录成功，必须 `check <channel> --search` 拿到真实搜索结果；复制失败就如实告诉用户，不要假装成功。
- **★上游错误原话透传，不用自己的建议覆盖**：1.6 起平台报错保留上游原始 message 与 help，由 Agent 用平台名告诉用户"哪个平台暂时不可用"；只有 `NEED_LOGIN` 仍给 Reach 自己的专用浏览器登录步骤。→ 判据：不要改写上游错误为"网络问题/反爬"等自编归因；用户要的是平台名 + 原话 + 下一条命令。

**提升层**：工具（结果验收口径、登录复制契约、错误透传）/ 工作流（空成功排查、登录态验收）。触发词：空结果、成功但空、复制 0 条、import-existing、上游原话、1.6.1。

## 路由表

| 用户意图 | 分类 | 详细文档 |
|---------|------|---------|
| 网页搜索/代码搜索 | search | [references/search.md](references/search.md) |
| 小红书/推特/B站/V2EX/Reddit/Facebook/Instagram | social | [references/social.md](references/social.md) |
| 招聘/职位/LinkedIn | career | [references/career.md](references/career.md) |
| GitHub/代码 | dev | [references/dev.md](references/dev.md) |
| 网页/文章/RSS | web | [references/web.md](references/web.md) |
| YouTube/B站/播客字幕 | video | [references/video.md](references/video.md) |
| 雪球/股票行情 | finance | [references/finance.md](references/finance.md) |

## 零配置快速命令

```bash
# Exa 网页搜索
mcporter call exa.web_search_exa query="query" numResults=5

# 通用网页阅读
curl -s "https://r.jina.ai/URL"

# GitHub 搜索
gh search repos "query" --sort stars --limit 10

# YouTube 字幕（注意：B站不要用 yt-dlp，失败重试链见 video.md）
yt-dlp --write-sub --write-auto-sub --skip-download -o "/tmp/%(id)s" "URL"

# V2EX 热门
curl -s "https://www.v2ex.com/api/topics/hot.json" -H "User-Agent: agent-reach/1.0"

# B站搜索（bili-cli，无需登录）
bili search "query" --type video -n 5
```

## 需登录态的平台（按 doctor 的 active_backend 选命令）

Twitter 注意：1.6 起已移除 `configure twitter-cookies`，登录统一走
`agent-reach login twitter` 的专用浏览器；不要把旧 Cookie 配置流程当现行做法。

小红书注意：1.6 起登录态由 Agent Reach 自己的专用浏览器承载，首次用某站时
只读复制本机 Chrome 里**这一个站**的登录（原浏览器不变、不读密码库），不弹窗、
不占用户浏览器；没有现成会话时让用户本人运行 `agent-reach login xiaohongshu`，
不得自动登录、不得索要 Cookie 或密码。复制来的通常是主账号，建议换小号。

```bash
# Twitter 搜索（twitter-cli 首选；失败重试链见 social.md）
twitter search "query" -n 10

# Reddit（无零配置路径：OpenCLI 或 rdt-cli，必须登录态）
opencli reddit search "query" -f yaml   # 桌面
rdt search "query" --limit 10            # 存量/服务器

# 小红书（桌面首选 OpenCLI）
opencli xiaohongshu search "query" -f yaml

# Facebook / Instagram（桌面 OpenCLI，复用浏览器登录态）
opencli facebook search "query" -f yaml
opencli facebook groups -f yaml
opencli instagram search "query" -f yaml       # 搜用户
opencli instagram user USERNAME -f yaml        # 读指定用户最近帖子
```

## 环境检查

```bash
# 检查可用 channel 与每个平台当前激活的后端
agent-reach doctor --json
```

## OpenCLI 适配器发现

路由表没有覆盖用户需要的平台或命令时，先用 `opencli list` 查已有适配器，再用
`opencli <平台> --help` 查看公开命令。发现适配器只证明命令存在，不证明登录态或
目标内容可用；仅在用户任务明确需要该平台时执行只读命令，并以实际非空内容验收。

## 相邻分工（避免与 web-scrape / browser-automation 抢同一条触发词）

| 需求 | 走哪 |
|---|---|
| 平台内容 / 全网调研 / 社交与视频与行情（本技能路由表覆盖的 15 平台） | **本技能** |
| 普通网页、文档站、列表页 → Markdown，或批量列表页出结构化字段 | `web-scrape`（本地引擎，三档难度 + `--fields`） |
| 需要打开页面、点选、填表、复用真实登录态 | `browser-automation` |
| 只有关键词、要全网搜（且内置 `web_search` 报 402 欠费 / 要消耗百炼「联网搜索增强版 MCP」额度） | `bailian-mcp`（`EnhancedSearch` MCP 直连） |

一句话：**本技能是「平台路由器」，`web-scrape` 是「抓取引擎」，`bailian-mcp` 是「云端搜索替代通道」。** 用户只给一个普通网址、没有平台特征时，优先 `web-scrape`。

## 工作区规则

**不要在 agent workspace 创建文件。** 使用 `/tmp/` 存放临时输出，`~/.agent-reach/` 存放持久数据。

## 详细文档

根据用户需求，阅读对应的详细文档：

- [搜索工具](references/search.md) — Exa AI 搜索
- [社交媒体](references/social.md) — 小红书, Twitter, B站, V2EX, Reddit, Facebook, Instagram（多后端/登录态命令组）
- [职场招聘](references/career.md) — LinkedIn
- [开发工具](references/dev.md) — GitHub CLI
- [网页阅读](references/web.md) — Jina Reader, RSS
- [视频播客](references/video.md) — YouTube, B站, 小宇宙
- [金融行情](references/finance.md) — 雪球股票行情、搜索、热门内容

## 配置渠道

如果某个 channel 需要配置，获取安装指南：
https://raw.githubusercontent.com/Panniantong/agent-reach/main/docs/install.md

用户只需提供 cookies，其他配置由 agent 完成。


## §r1485C · Actor 模型：共享可变状态的替代（OI · 2026-12-20 实拉，Hewitt1973+Agha1986+Lingenic+IMT课件 ≥4 独立域一手，3 独点；全文 `references/r1485C_Actor模型.md`）

**★独点1 · 三原语与无共享状态**：actor 有地址/行为/邮箱，三原语 send/create/become；处理一条消息时可发送、创建 actor、改自己的行为。★没有两块内存被共同触碰⇒按构造无数据竞争，锁在数学上不必要；消息异步、保证送达但跨 actor 无序，计算位置透明(地址不含位置)⇒可迁移/重启。判据：多 agent 协作用消息+隔离状态，别共享可变状态再上锁。
**★独点2 · 监督树容错**：「Let It Crash」——父监督 actor 自动重启失败子 actor 而不拖垮应用；对比线程共享内存模型死锁/竞态/锁争用(线程大量时间等锁)。Erlang/OTP、Akka 为落地实现；ActorRef 是位置无关引用，本地/远程/迁移对调用方透明。判据：把恢复单元显式化为监督层级。
**★独点3 · 诚实边界**：无界非确定性(走出 ω-连续域理论，must-equivalence 依赖公平假设难证)；有损网络无法真正实现「保证送达」，真实系统满足比理论更弱的模型，公平性下证的结论不自动迁移；跨 actor 顺序要靠协议重建；RPC 语义需 client 记住在等回复。判据：别把 actor 模型当万能并发药——共享内存对性能关键代码有时更合适。
- 来源：Hewitt/Bishop/Steiger IJCAI 1973《A Universal Modular ACTOR Formalism》· Agha 1986 配置操作理论 + Agha/Mason/Smith/Talcott JFP 1997 · Lingenic Actor Model 条目 · IMT France《Programmation Concurrente CM7》课件。均 2026-12-20。
- 判重五重锁：全库 `Actor model` 3、`Actor模型` 10(多为泛称)，agent-reach 正文无此节；module-memory OI/co-learn 0 专节。四态=增，豆包自留地 0 落地。触发词：Actor 模型、Hewitt、Agha、mailbox、位置透明、监督树、Let It Crash、share nothing。
