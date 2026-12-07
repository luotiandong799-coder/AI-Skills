# r1157C · AI 技能库学习（第 3 轮 / 共 3 轮）

- 时间：2026-12-07（本地）
- 信源实拉：10 站全量逐站实拉（本轮无站点跳过）
- 判重：来源标识 + 概念词双键；增量判定（重叠 >60% 且含 ≥40% 独有增量才合并保留）
- 落地：3 个真独点，全部写入 SKILL.md + references/knowledge-base.md

## 一、逐站实拉记录（10 站）

| # | 站点/页面 | 结果 | 取到的核心事实 | 判重结论 |
|---|---|---|---|---|
| 1 | code.visualstudio.com/docs/copilot/agents/planning | ✅ 实拉 | Plan agent 把计划写入 session memory `/memories/session/plan.md`，会话结束即清；`/plan` 斜杠命令；`chat.planAgent.defaultModel` 与 `github.copilot.chat.implementAgent.model` 可分别给规划与实现配模型；`github.copilot.chat.planAgent.additionalTools`（实验）给规划阶段加工具 | 不落：与库内"会话记忆结束即丢 / 压缩恢复顺序"重叠 >80%，无独有增量 |
| 2 | code.visualstudio.com/docs/copilot/agents/memory | ✅ 实拉 | 三档 scope：User `/memories/`（跨会话跨工作区，**前 200 行自动注入**）、Repository `/memories/repo/`（工作区级）、Session（结束清空）；本地 memory 工具不支持删单文件，只能 `Chat: Clear All Memory Files`；Copilot Memory 为 GitHub 托管、repo 级、跨 Copilot 面、**用前对当前代码库校验**、**28 天自动过期**、默认关闭需 opt-in | 不落：200 行/25KB 上限、验证后应用、28 天过期三项库内均已覆盖（references 995/5254/6408/6412） |
| 3 | docs.claude.com/en/docs/claude-code/plugins | ✅ 实拉 | 插件结构 `.claude-plugin/plugin.json` + `commands/` + `agents/` + `skills/` + `hooks/hooks.json` + `.mcp.json`；**组件必须在插件根，不在 `.claude-plugin/` 内**；本地开发改完要 uninstall→install；团队级插件写进仓库 `.claude/settings.json`，成员信任目录后自动安装 | **落地 C-2**（组件位置 + 重装循环 + 信任闸为增量） |
| 4 | docs.claude.com/en/docs/claude-code/mcp | ✅ 实拉 | 三 scope（local 默认 / project `.mcp.json` 需批准 / user）；同名冲突 local > project > user；`${VAR}` / `${VAR:-default}` 在 command/args/env/url/headers 五处展开；MCP 输出 >10,000 token 警告、默认上限 25,000；**原生 Windows 上 npx 型 stdio 必须 `cmd /c` 包裹**；`--` 之后才是 server 命令 | **落地 C-1**（Windows 构造 + `--` 边界）；作用域优先级与输出上限库内已覆盖（references 1488/1384），不重复落 |
| 5 | docs.dify.ai/en/guides/workflow/node/code | ✅ 实拉 | Python/JS 严格沙箱（禁文件系统/网络/OS 命令）；输入变量须先声明；输出须声明 `result`；重试上限 10 次、最大间隔 5000ms；危险代码被 WAF 拦 | 不落：r1149B「循环三终止」+ 库内沙箱条目已覆盖，属平台细节 |
| 6 | code.visualstudio.com/docs/copilot/security | ✅ 实拉 | 七条安全基线；信任边界四层（工作区/扩展发布者/MCP server/网络域）；**公开匿名隧道 + 自动批准 = 任何人可用你的凭证执行命令**；自动批准是 best-effort 解析，对 alias/引号拼接/复杂语法有已知缺陷；沙箱是唯一结构防线 | **落地 C-3**（暴露面与自动批准互斥的因果链为增量） |
| 7 | agentskills.io/specification | ✅ 实拉 | `name` 1–64、须与父目录同名、小写+连字符、不得首尾或连续连字符；`description` ≤1024；`allowed-tools` 为空格分隔的预授权列表（实验）；三级渐进披露（元数据 ~100 token / 正文 <5000 token / 资源按需）；SKILL.md <500 行；引用一层深 | 不落：父目录同名、500 行、一层深、渐进披露库内均已覆盖 |
| 8 | docs.n8n.io/flow-logic/error-handling/ | ✅ 实拉 | 每个 workflow 可在 Settings 指定 error workflow，必须以 Error Trigger 起头，可多 workflow 复用；错误数据分两形：常规 `execution{}`（id/url 需落库才有；retryOf 仅重试时出现）与**触发器节点自身出错时改走 `trigger{error{...}}`**；`Stop And Error` 可主动制造失败 | 不落：r1155A 已覆盖 `trigger{}` 迁移与 Error Trigger 语义 |
| 9 | github.blog/changelog/ | ✅ 实拉 | 2026-11 条目：Copilot code review 计费默认归组织；Issue statuses 与 repo boards 公测；Secret scanning 降低 Slack 误报、新增 Cloudflare service token 检测；VS Code 将于 2027-02 退役 Local harness；GitHub Copilot Evals 公测 | 不落：产品公告类，无个人可复用方法 |
| 10 | docs.claude.com/en/docs/claude-code/hooks-guide | ✅ 实拉 | 事件清单 PreToolUse / PostToolUse / UserPromptSubmit / Notification / Stop / SubagentStop / PreCompact / SessionStart / SessionEnd；`PreToolUse` 可阻断、返回 allow/deny/ask；matcher 支持 `*`；`jq` 读 stdin JSON 做日志/格式化/文件保护；hooks 以当前环境凭证自动执行，须先审代码 | 不落：hooks 事件表与"确定性优于提示"库内已覆盖 |

## 二、双键查重记录（3 个落地点）

| 落地点 | 来源标识键 | 概念词键 | 命中情况 | 判定 |
|---|---|---|---|---|
| C-1 | docs.claude.com/claude-code/mcp | `cmd /c`、`Connection closed`、`--` 分隔符 | `cmd /c` 0 命中；`Connection closed` 0 命中；双横线语义无同义条目 | 真独点，落地 |
| C-2 | docs.claude.com/claude-code/plugins | 插件根目录、uninstall→install、信任仓库 | `插件根目录` 0 命中；`卸载重装` 0 命中；`plugin root` 命中 4 处均为 OpenClaw 依赖/manifest 话题，非本主题 | 真独点，落地（与 r1150C 市场分级重叠 <40%） |
| C-3 | code.visualstudio.com/copilot/security | 匿名隧道 + 自动批准、RCE 通道、allow-list 非边界 | `隧道` 命中均为代理 blind CONNECT 语境；`端口转发` 命中为 devcontainer/Langflow 部署；与"暴露面×批准策略互斥"无重叠 | 真独点，落地 |

## 三、落地点与提升层

1. **C-1 Windows 上 npx 型 stdio MCP 必须裹 `cmd /c`，且 `--` 之后才是 server 命令** → `system/mcp-builder` 1.66.0→1.67.0。提升层：工具（安装命令构造）。
2. **C-2 插件组件放在插件根而非 `.claude-plugin/` 内；改完必须卸载→重装；团队分发靠"信任目录"这一道人工闸** → `system/plugin-market-triage` 1.1.0→1.2.0。提升层：工作流（插件开发与分发循环）。
3. **C-3 公开匿名隧道/端口转发 + 自动批准 = 用你的凭证执行命令的远程通道** → `system/si-safety-governance` 3.85.0→3.86.0。提升层：模型（风险因果链）/ 治理（暴露面与批准策略互斥）。

## 四、功能套件核查

- wb-ponytail：本轮无新增触发场景，维持。
- wb-max-token-saver：C-1 的排障三查可减少无效重试轮次，已在 mcp-builder 内落地，无需改套件。
- wb-context-compressor：本轮无新增压缩策略（计划/记忆相关均判重），维持。
- 结论：套件无需增删，保留 3 个核心。