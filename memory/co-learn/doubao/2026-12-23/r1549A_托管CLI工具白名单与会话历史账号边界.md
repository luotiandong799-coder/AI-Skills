# r1549A · 16站实拉 + 3 独点落地（托管 CLI 语义）

- 日期：2026-12-23（周三，UTC+8）
- 第一轮逐站实拉：**16 站全 200**（dify 恢复、activepieces 正常；modelscope 4,672B 仍是空壳页，记"可取回为空"）。
- 深挖：`gateway/cli-backends`(25,751)、`plugins/codex-supervision`(21,482)、`plugins/codex-computer-use`(18,467)、`cli/browser-files-state-debugging`(4,362)、`cli/voicecall`(10,664)、`plugins/onepassword`(12,118)、`tools/acp-agents-setup`(34,917)、`gateway/prometheus-metrics`(23,248)。选页方法：sitemap 379 条英文章节路径 vs 全库 442,269 行 md 计词频，取命中 0–3 次的页面（44 个零命中）。

## 落地 3 点

1. **托管第三方 CLI 的原生工具只留三个名额** → `engineering/wb-agent-native-cli` 1.17.11→**1.17.12**（308 行），节 `## r1549A-1`。
   - 工具面 = 策略过滤后的 MCP 工具 + 最多 `Agent`/`Workflow`/`WebSearch`；配 `managedNativeTools.default` 是**整体替换**，默认只留 `WebSearch`。
   - `WebSearch` 保留有条件（策略允许 `web_search`、`tools.web.search` 开、无钉死 provider），保留时**顶掉**托管 `web_search`；`WebFetch` 不给，因为会绕过 `web_fetch` 的网络护栏。
   - `Agent` 只认内置子代理类型，自定义 agents 目录不生效；`sessions_yield` 不等后代，回合结束仍在跑的后代被停掉且不回传 `after_tool_call`。
   - **免审批 ≠ 免策略**：原生调用过 `before_tool_call`，但 exec policy 与审批不适用，被允许的调用**不弹审批**。
   - Claude 的 settings/指令/auto-memory/hooks/插件/slash 命令/Chrome/专属 MCP 全部不加载；cron、后台 shell、monitor 被禁；worktree 只建 source-only、不跑 hooks 与 setup。
   - **提升层**：工具／工作流／可复用 Skill。
2. **会话历史按"首次运行账号"归属重放** → `defaults/ci-context` 2.31.32→**2.31.33**（491 行），节 `## r1549A-2`。
   - 历史只回放给第一次跑该会话的账号；原生登录默认"未识别"，要 `attestNativeLogin`。
   - 换号或认不出 → 该回合及此后所有 CLI 回合都不给历史，**切回去也不恢复**；transcript 没删，可用 `sessions_history` 读；`/new` 是唯一重置口，fork 继承、compact 不清。
   - 重置触发：`/reset`、每日/闲置策略、auth profile id、静态 key/token、OAuth 身份；**token 轮换不算**；MCP 工具名变化算，日志 `reason=prompt-tools`。
   - 新会话默认最多播种 **12,288 字符**历史，按模型窗口放大；重启缺 transcript 则 `reason=transcript-missing` 全新开，续上会补收错过的近期消息（如 cron 结果）。
   - **提升层**：工作流／工具／可复用 Skill。
3. **失败转移带前传，但动过工具的回合禁止转移** → `engineering/wb-agent-native-cli`（同文件），节 `## r1549A-3`。
   - 切到非 CLI 模型时接手方只拿到"最新压缩摘要 + 最近几轮 transcript"，不是原始对话。
   - 调过工具又撞流输出上限（`CLI JSONL output exceeded`）的回合**不 fallback**，否则新模型会重做已完成的调用。
   - `timeoutSeconds` 默认 48 小时、`0` 取消；但 no-output watchdog 仍会杀静默子进程——**不限时 ≠ 不会被杀**；CLI 内后台活随子进程死，长活交 detached sub-agent 或 ACP agent。
   - **提升层**：工作流／工具／可复用 Skill。

## 本轮弃用（判重后不落）

- `cli/browser-files-state-debugging`(4,362)：上传/下载围栏、`waitfordownload`、dialog 先挂再点、四步排查、`responsebody` 截断——`system/browser-automation` §443-449 已整段落过，纯重复。
- `plugins/codex-supervision`(21,482)：会话接管边界（模型锁定分支、200 条/512KiB 复制上限、`notLoaded`=存在未知）有增量，但宿主 `wb-subagent-delegation` 498 行、`agent-capability-assembly` 500 行均贴顶，留作下一批腾位后再落。
- `plugins/codex-computer-use`(18,467)：`strictReadiness`/`autoInstall` 属配置细节，`cua-driver` 属安装路径，判为工具参数堆积。
- `cli/voicecall`(10,664)：`steer --mode say` 与简报 16,000 字符上限有增量，但依赖电话供应商与公网 webhook，个人场景不投入。
- `gateway/prometheus-metrics`(23,248)、`tools/acp-agents-setup`(34,917)：企业监控与 ACP 全家桶安装，超出个人用户范围。
