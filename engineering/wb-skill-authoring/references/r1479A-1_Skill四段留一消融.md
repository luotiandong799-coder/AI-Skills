# r1479A-1 Skill 四段留一消融（全文）

来源：arXiv 2612.12725《What Makes an Agent Skill Effective?》，2026-12 提交。2026-12-20 r1479A 实拉摘要（全文 PDF 未读，数字均来自摘要原文）。

## 实验设计
- 两个模型：Claude Haiku 4.5、Claude Sonnet 5，均在 Claude Code 内。
- 两套任务：12 个 SWE-bench Lite 真实 GitHub issue；12 个专门构建、预先注入 QuixBugs 缺陷的仓库。
- 每个任务写一份含四段的 Skill：**procedure（操作步骤）、examples（示例）、validation and recovery advice（校验与恢复建议）**，另加不加 Skill 的基线，机械派生 6 种条件（完整 + 4 个各删一段 + 无 Skill），每配置 6 次试验，共 **1,728 次全记录运行**。

## 结果
- SWE-bench Lite：无 Skill 30.6% → 有 Skill **88.9%**（Haiku 4.5）；80.6% → **100%**（Sonnet 5）。
- 机理：Skill 主要**把 agent 引到需要修改的那个文件**；"the weaker model with a skill outperforms the stronger model without one"。
- 自建仓（issue 本身已点名受影响包）：Skill **无可测效果**。
- 单段删除对通过率影响**至多 6.9 个百分点**，"too little to resolve with 12 tasks"；但轨迹指标能分开：删 procedure 使**首次编辑目标文件的时间延迟最多（p<0.001）**，"because the procedure is what converts a located defect into a repair"。
- 作者结论："A skill's effectiveness therefore depends on the information it supplies, on an ordered plan that turns that information into action, and on whether its prescribed actions can be executed in the agent's environment."

## 落地用法
1. 写完 Skill 逐条问：这条信息模型原本知道吗（issue 里已写的不算）？
2. 有没有排成可照做的顺序（procedure 段）？没有就把散点改写成步骤。
3. 每步在当前环境能执行吗（工具存在、权限够、路径对）？
4. 用"首次编辑命中目标文件"的时机当轨迹指标，而不是只看最终成败（12 个任务量级下成败分辨不出单段贡献）。
