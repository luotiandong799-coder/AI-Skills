---
name: antigravity-slash-commands
version: 1.0.0
module: OI
modules: OI,EI
description: "Google Antigravity（反重力）客户端斜杠命令速查：19 条常用命令按 4 组讲清做什么、可用端（App/CLI/IDE/Web）与付费限制，附链式连写与 skill 斜杠名规则。适用：反重力 /plan /grill-me /swarm /btw /compact /learn 怎么用、有哪些斜杠命令、能不能串着用。不适用：Antigravity Python SDK 写 Agent 代码（转 google-antigravity-sdk）或查官方全文（转 antigravity-guide）。"
---

# Google Antigravity（反重力）斜杠命令速查（antigravity-slash-commands）

在 Antigravity App / CLI / IDE 扩展里输入 `/` 就能用的斜杠命令一页速查：每条做什么、可用在哪端、要不要付费、能不能串着写。

## 一、相邻分工与转交

| 需求 | 走哪里 |
| --- | --- |
| 反重力斜杠命令：做什么 / 可用端 / 付费限制 / 链式连写 / 自定义 skill 斜杠名 | 本技能 |
| 用 Google Antigravity Python SDK 写或调 Agent 代码 | `agent/google-antigravity-sdk` |
| 某条命令的官方完整说明或最新文档 | 客户端内发 `/antigravity-guide`，或用 `research/official-docs-retrieval` 实拉 antigravity.google/docs |
| 通用「动手前拷问需求」方法（不限反重力） | `agent/grill-me` |

## 二、用法三条（先看这个）

1. **怎么呼出**：在 Antigravity App、Mobile 或 CLI 的输入框打 `/` 弹出命令菜单，继续打字过滤；可以只发命令，也可以在命令后接任务文本（如 `/plan 重构鉴权中间件…`）。
2. **链式连写**：开头可把多个斜杠命令用空格或换行串起来（如 `/plan /grill-me 需求描述`），按输入顺序逐个激活，从第一个非命令词起算正式 prompt。
3. **自定义与隐藏**：已安装的 skill 自动出现在 `/` 菜单为 `/<skill-name>`（插件 skill 也直接用 skill 名，无 `plugin:` 前缀）；在该 SKILL.md frontmatter 写 `disable-slash-command: true` 可从菜单隐藏，但 agent 仍能自行发现使用；skill 不能覆盖内置命令与 `/plugin`。

## 三、19 条常用命令（按意图分 4 组，2026-12-31 官方核对）

| 分组 | 命令 | 做什么 | 可用端 |
| --- | --- | --- | --- |
| 先商量再动手 | `/plan` | 先读代码、澄清需求，出可审阅实施计划，同意前不改文件 | App, CLI, IDE |
| 先商量再动手 | `/grill-me` | 一次一问（每题附推荐答案）访谈需求、问清边界 | App, CLI, IDE |
| 先商量再动手 | `/plan /grill-me` | 连用：先访谈再出计划 | 同 `/plan` |
| 旁路小问 | `/btw` | 在只读分叉里答旁支问题，不打断主任务、不写入历史 | App, CLI, IDE |
| 旁路小问 | `/generative_ui` | 在侧栏或对话内生成可交互组件（示意图 / 图表 / 讲解卡） | 仅 App |
| 旁路小问 | `/antigravity-guide` | 用官方文档答「反重力怎么用、怎么配」 | App, CLI |
| 委托执行 | `/goal` | 不停顿推进，直到目标被验证完成 | App, CLI, IDE |
| 委托执行 | `/browser` | 交给浏览器子代理：开网页、点击、填表、截图、验收 | App, CLI, IDE |
| 委托执行 | `/automation` | 建长期循环后台任务（在 Automations 页管理） | App, Web |
| 委托执行 | `/schedule` | 本对话内定时唤醒（一次或 cron 周期） | App, CLI, IDE |
| 委托执行 | `/swarm` | 命名 agent + 验收者在共享看板协作（全计划） | App, CLI, Web |
| 委托执行 | `/run-workflow` | 写并跑编排脚本，多 agent 并行 / 分阶段执行（全计划） | App, CLI |
| 委托执行 | `/boost` | 难题多 agent 深度推理（竞态 / 算法 / 难 bug） | 仅付费；App, CLI, IDE |
| 委托执行 | `/teamwork` | 跨天团队项目 / 迁移 / 调研 | 仅付费；App, CLI, IDE |
| 会话与上下文 | `/compact` | 把当前对话压成检查点腾上下文，可附「保留某某重点」 | App, CLI |
| 会话与上下文 | `/diff` `/context` `/resume` `/agents` `/voice` | 审改动 / 看上下文占用 / 重开旧对话 / 管后台子代理 / 语音 | 仅 CLI |
| 调教与配置 | `/learn` | 把本次纠正沉淀成规则或 skill（先出提案，你批准才生效） | App, CLI, IDE |
| 调教与配置 | `/plugin` | 装 / 管插件、逛 Marketplace | App, CLI, IDE |
| 调教与配置 | `/agy-customizations` | 加载定制参考，让 agent 创建 / 修 / 解释 rules、skills、plugins、hooks、MCP | App, CLI, IDE |
| 调教与配置 | `/mcp-app-development` | 加载 MCP Apps 开发指南，做交互式 MCP App 插件 | 仅 App |

- 端缩写：App = Antigravity App；CLI = Antigravity CLI；IDE = VS Code / Visual Studio / Eclipse 扩展（独立 Antigravity IDE 与 VS Code 扩展同命令）；Web = Antigravity Web。Mobile（Android / iOS / iPadOS）的 `/` 菜单还会列出已装 skill 与工作流。
- 付费限制：`/boost`、`/teamwork` 仅付费套餐；`/swarm`、`/run-workflow` 全计划可用。
- 端限制：`/generative_ui`、`/mcp-app-development` 仅 App；`/automation` 仅 App 与 Web；`/compact`、`/run-workflow` 为 App + CLI；`/antigravity-guide` 为 App + CLI。

## 四、其余命令（速览，以官方为准）

- CLI 常用：`/diff`（审工作区改动）、`/context`（看上下文占用）、`/resume`（重开旧对话）、`/agents`（管后台子代理）、`/voice`（语音模式 / 口述）、`/keybindings`（改键位）、`/permissions`、`/effort`、`/statusline`、`/title`、`/credits`、`/changelog`。
- 其他：`/theme`（App、CLI）、`/usage`（CLI 与部分 IDE 扩展）。
- 完整表：`antigravity.google/docs/slash-commands`；一页速查（含快捷键与 CLI 启动参数）：`antigravity.google/docs/cheatsheet`；CLI 全量命令：`antigravity.google/docs/cli/reference`。

## 五、按场景直取

- 怕改错 → 先 `/plan`；需求还糊 → `/plan /grill-me 需求描述`。
- 想顺便问一句 → `/btw`（只读分叉，不打断、不写回历史）。
- 聊太长 → `/compact`（补一句「保留某某重点」）。
- 要多个 agent 并行或互查 → `/swarm`（全计划，共享看板）；跨天大项目 `/teamwork`、难题深挖 `/boost`（仅付费）。
- 要它盯到做完 → `/goal`；同对话定时 → `/schedule`；长期后台循环 → `/automation`。
- 把本次纠正沉淀成规则 → `/learn`；装插件 → `/plugin`；写规则 / skill / hooks / MCP → `/agy-customizations`。
- 网页自动化 → `/browser`；批量流水线 → `/run-workflow`；交互组件 → `/generative_ui`（仅 App）；问反重力官方用法 → `/antigravity-guide`。

## 六、来源与核验（2026-12-31）

- 用户投喂《Antigravity（反重力）日常速查卡》第 2 节「常用斜杠命令速查」（4 组 19 条），本技能逐条对照官方后写入。
- 官方实拉：`https://antigravity.google/docs/slash-commands/`（分组、可用端、链式连写、skill 斜杠命令与 disable-slash-command）、`https://antigravity.google/docs/cheatsheet`（一页速查）、`https://antigravity.google/docs/cli/reference`（CLI 全量命令入口）；投喂图与本表不一致处以官方为准。
