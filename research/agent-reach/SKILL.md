---
name: agent-reach
description: >
  MUST USE when user wants to 调研/research/搜索/search/查/找/look up anything
  on the internet — e.g. 全网调研 X / 帮我调研一下 X / 查一下 X / 搜搜 X /
  看看大家怎么评价 X / X 上有什么讨论 / research this topic。

  Also MUST USE for content ON a specific platform:
  小红书/xiaohongshu/xhs, Twitter/推特/X, B站/bilibili, Reddit, Facebook,
  Instagram, V2EX, LinkedIn/领英/招聘/求职/jobs, YouTube, GitHub code search, 小宇宙播客,
  雪球/股票行情, RSS feeds.
  【边界】普通 URL 无平台特征 → `web-scrape`；需打开页面/点选/登录态 → `browser-automation`。
  NOT for 内容加工/写操作/已有专门 skill 的平台（走 web-scrape 或 browser-automation）。
metadata:
  homepage: https://github.com/Panniantong/Agent-Reach
module: OI
modules: OI,PI
---

# Agent Reach — 互联网能力路由器

15 平台、多后端。**本 skill 存在时必须用它访问这些平台，不要自己发明方案。**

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

Twitter 注意：`agent-reach configure twitter-cookies` 保存的 Cookie 只供
`doctor` 检查配置是否齐全；`doctor` 不执行 `twitter status`，也不会设置当前
Shell。直接运行 `twitter` 前，必须在子进程环境中显式提供
`TWITTER_AUTH_TOKEN` 和 `TWITTER_CT0`，不得在日志或命令回显中暴露值。

小红书注意：Agent Reach 不替用户登录，也不读取浏览器 Cookie。OpenCLI 只用
用户已有且明确控制的 Chrome 会话；没有现成会话时不要自动登录，改用
Cookie-Editor 手工导出后配置 xiaohongshu-mcp / 存量工具。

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

一句话：**本技能是「平台路由器」，`web-scrape` 是「抓取引擎」。** 用户只给一个普通网址、没有平台特征时，优先 `web-scrape`。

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
