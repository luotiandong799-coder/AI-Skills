# wb-harness-audit · 学习轮知识库

## r1199A-1 · 三面体检：prompt-audit 查指令、/doctor 查安装、harness-audit 查旧模型假设（来源：`docs.claude.com/en/docs/claude-code/skills` 768,171B，2026-12-09 r1199A 实拉；逐串命中 `outdated or conflicting instructions` / `v2.1.283 or later` / `Flag agent harness code written for older models` / `such as loop limits, subagents, or context management` / `and propose fixes as a diff` / `v2.1.335 or later`）

- **三面各管一段，不能互相替代**：`prompt-audit` 查指令过期/冲突；`/doctor` 查安装健康；`harness-audit` 查 harness 代码按旧模型写死（循环上限、子代理、上下文管理）。
- **体检输出 diff，不自动改**：第三面只提修复建议；改不改由人定，避免自动改坏运行骨架。
- **版本前置**：`harness-audit` 需 v2.1.335+，`prompt-audit` 需 v2.1.283+；版本不够先升级再体检。
- **提升层**：工作流（体检分工）/ 工具（三条命令）。触发词：三面体检、prompt-audit、harness-audit、/doctor、旧模型假设、loop limits、subagents、context management、propose fixes as a diff。

## r1199A-2 · 成本/延迟优化：7 天证据窗口 + 一次只改一个变量（来源：同上，2026-12-09 r1199A 实拉；逐串命中 `measured over the last 7 days` / `prompt caching, trimming unneeded input and output tokens, batch processing, effort, and model choice` / `one change at a time` / `Find where the time goes in existing Claude API code` / `Claude proposes changes it can make itself and reports the rest as advice` / `v2.1.247 or later` / `v2.1.319 or later`）

- **证据窗口固定最近 7 天**：usage 只认 7 天实测，不凭单次感觉。
- **成本只改一个变量**：在 prompt caching、裁输入输出 token、batch、effort、model choice 中一次选一个；多变量同改无法归因。
- **延迟先定位时间去向**：`latency-optimize` 先找时间花在哪，再提改法。
- **能自己改的直接改，其余只给建议**：不要把“建议”伪装成“已优化”。
- **提升层**：工作流（单变量实验）/ 工具（usage 7 天窗口）。触发词：cost-optimize、latency-optimize、7 天窗口、一次一个变量、prompt caching、batch、effort、model choice。

## r1251A-3 · 运行位置要拆成两句话：搬工具还是搬整个 agent；搬不动的地方应当报错而不是静默降级（来源：同上 PraisonAI README 72,843 字符同轮实拉；逐串命中 `Thinking stays on your machine` / `tools_run_on=` / `run_on=` / `only shell, file and code tools move` / `Your own tools (check_db) still run on this machine` / `TypeError: Agent(run_on='e2b') is not valid` / `run_on= places the whole agent -- model calls, loop and tools -- on a managed runtime` / `praisonai managed ps` / `auto_shutdown` / `idle_timeout_s` / `.praisonai/environment.yaml`）

- **★"在哪跑"必须拆成三处分别声明**：**思考**（模型调用）、**工具**（shell/文件/代码执行）、**自建工具**（自己写的业务函数）。`tools_run_on="docker"` 只搬后两类里的通用工具，思考与自建工具留在本机（自建工具仍读写本机文件）；`run_on="docker"` 才把模型调用、循环、工具整包搬走。判据：**一句话说"跑在云上"是不可审计的**——必须能回答"模型在哪、shell 在哪、我自己的函数在哪"。
- **★放置位置不合法要当场报错，不能悄悄降级**：把"整个 agent"放到一个只能执行命令、不能承载 agent loop 的运行时（如 `run_on="e2b"`），库直接抛 `TypeError` 并给出替代写法（"只搬工具用 `tools_run_on='e2b'`"）。判据：**"命名了一个干不了这活的地方"是类型错误，不是偏好**；静默降级的后果是"以为搬走了，其实还在本机跑"，权限与隔离假设全部失效。
- **★共享沙箱让多步之间能交接文件**：`AgentFlow(tools_run_on="docker")` 让整个流程**共用一个沙箱**，第 1 步写的 `/workspace/note.txt` 第 2 步能直接读。判据：**多步协作必须声明"是否共用一个执行空间"**，否则每步各起一个容器，文件传不过去。
- **★临时沙箱要能自己收尸**：空闲自动关闭（`auto_shutdown` / `idle_timeout_s`）、起完拍一张 post-setup 快照复用（下次跳过拉镜像与装依赖）、提供 `ps` 列在跑的沙箱与 `stop --all` 回收；环境定义随仓库走（`.praisonai/environment.yaml`）。判据：**没有回收命令的沙箱一定会攒垃圾**；没有快照复用，每次都要重装一遍。
- 落地动作：自建/托管执行前先写三行归属表（思考/工具/自建工具）；不支持的运行时组合直接报错；共享沙箱声明在流程级；配回收与快照。
- 提升层：工具（运行时归属）/ 工作流（沙箱生命周期）。触发词：tools_run_on、run_on、思考留在本机、自建工具仍在本地、runtime cannot host agent loop、shared sandbox、auto_shutdown、idle_timeout、environment.yaml。
