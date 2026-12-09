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
