# 知识库（wb-agent-native-cli）

> 正文保留常驻操作手册；本文件保存学习轮原文条目，按 rXXXX 或关键词检索。

## r1222C-3 · 网站对 agent 的可达性要打分，不是靠“应该能用”（来源：DeepLearning.AI《Adapting Web Applications for AI Agents》`https://www.deeplearning.ai/courses/adapting-web-applications-for-ai-agents/`，Updated 2026-12-09，2026-12-10 r1222C 实拉；逐串命中 `score a website's agent readiness` / `identify where agents get stuck` / `measure how each change affects the score` / `WebMCP exposes website actions directly as tools` / `MCP Apps bring an interactive interface`）

- **★先给网站打 agent-readiness 分，再改**：课程方法是让 agent 在为人设计的网站上跑一个任务，看它卡在哪；给站点打 readiness 分，定位问题，改一处，再跑同一评估看分数变化。→ 判据：**“人能用”不是“agent 能用”**；没有基线分与同一任务重测，改版只是猜。
- **★发现层与操作层分开补**：AI catalogs 帮 agent 发现应用提供什么、是否该选它；agent skills 指导具体任务怎么做；WebMCP 把网站动作直接暴露为工具，让 agent 不必全靠点击和表单。→ 判据：**agent 卡住先分“不知道有这个功能”还是“知道但点不到”**；两层对应不同修法，混改会反复。
- **★授权与支付要显式，关键选择要把人拉回环**：课程覆盖 agent 代表用户行事的授权确认、支付的新做法，以及 MCP Apps 在需要用户选择或批准时把交互界面带进 agent 工作流。→ 判据：**能让 agent 操作 ≠ 能让 agent 替用户签字**；授权、支付、不可逆动作必须有独立确认面。
- **★改完要证明原任务能过**：用 coding agent 改网站，评估改动，再让最初卡住的 agent 跑原任务；能完成才算修好。→ 判据：**回归任务必须是当初失败的那一条**，换简单任务通过不算修复。
- **与既有 CLI/浏览器条目的分工**：`wb-agent-native-cli` 管“把 GUI 软件包成 CLI”；本条补**网站侧 agent-readiness 评分、WebMCP 动作即工具、MCP Apps 人在环**，是 HTTP/网页入口的另一半，重叠约 30%，独有增量 >70%。→ **提升层**：工具（WebMCP/动作暴露）/ 工作流（评分-修改-重测）/ 可复用 Skill（agent 可达性检查单）。触发词：agent readiness score、where agents get stuck、AI catalogs、agent skills、WebMCP actions as tools、agent authorization、payments、MCP Apps human in the loop、rerun the original task。

## r1239C-2 · `-p` 跑完不等于收工：退出前要等后台工作（默认 10 分钟封顶），SIGTERM 给 143 且不记录该回合，SIGINT 才是「结束回合」（来源：Claude Code《Run Claude Code programmatically》`https://code.claude.com/docs/en/headless.md` 5,346 词，2026-12-11 r1239C 本轮实拉；逐串命中 `After Claude finishes its turn and stdin has closed` / `10 minutes of continuous idle waiting` / `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_M` / `Nothing reads the output any more` / `Claude Code exits with code 143` / `To end the turn instead, send SIGINT` / `can exit with code 0 before the command finishes` / `BASH_DEFAULT_TIMEOUT_MS`）

- **★回合结束后进程可能仍开着：等的是后台工作**：标准输入关闭、回合结束后，`claude -p` 会继续等它启动的后台命令、后台子代理与工作流、Monitor watch、待唤醒的 `/loop`；**默认连续空等 10 分钟**就停掉剩余工作并**丢弃部分结果**，用 `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS` 改上限。判据：脚本里判断「跑完」要以**进程退出**为准，别把最后一条 stdout 当完成信号。
- **★三种「结果丢了」的坑各有一个开关**：① 用 `--input-format stream-json` 且 **stdin 与 stdout 都关**，后台命令与 Monitor watch 会停，stderr 出现 `Nothing reads the output any more`——要等就持续读 stdout 到退出；② 设了 `--max-budget-usd` 且触顶，剩余后台工作**直接停**而不是等；③ 子代理的长命令在超时时转入后台，`claude -p` 可能**先以 0 退出**，命令其实没跑完——调高 `BASH_DEFAULT_TIMEOUT_MS`（超过 10 分钟的还要相应调高上限）。
- **★MCP 的后台工作不在这套等待里**：远程 MCP 任务在服务端继续跑，要接着看只能**恢复该会话**，不能当一次性 `-p` 再跑；被「自动转后台」的长 MCP 调用，其结果在运行结束时**丢失**。判据：把长 MCP 调用当异步任务处理时要显式恢复会话，别指望 `-p` 替你收尾。
- **★SIGTERM 与 SIGINT 语义不同**：SIGTERM（`kill`/进程管理器）→ 退出码 **143**，当前回合**不完成、不记录结果**，并终止仍在跑的 Bash 进程树、跑 `SessionEnd` 钩子后退出；要「结束这个回合并留下结果」应发 **SIGINT**，或用 Agent SDK 的对应调用。判据：CI 取消任务用 SIGINT；强杀用 SIGTERM 就得接受「这回合没有结果」。
- **边界**：以上是 `claude -p` / CLI 形态；Python/TypeScript SDK 的收尾语义以 Agent SDK 文档为准，不能直接套用退出码。
- **提升层**：工具（CLI 生命周期与退出码）/ 工作流（脚本化调用的收尾契约）。
- **判非**：既有 `--bare` 条目讲的是「跳过什么、信任边界」；本条讲退出阶段的等待、丢失与信号语义，重叠 <30%。
- **触发词**：claude -p 退出、10 分钟空等、PRINT_BG_WAIT、exit 143、SIGINT、Nothing reads the output、MCP 任务恢复。
