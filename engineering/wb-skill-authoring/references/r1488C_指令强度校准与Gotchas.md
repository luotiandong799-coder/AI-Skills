# r1488C-2/C-3 指令强度校准与 Gotchas 维护（agentskills 官方 best practices）

- 来源：同上文件（2026-12-20 读取）。
- Match specificity to fragility：灵活处给自由并解释 why；脆弱处写死——逐字 “Run exactly this sequence” / “Do not modify the command or add additional flags.”；同一技能内分段校准。
- Provide defaults, not menus：逐字 “pick a default and mention alternatives briefly rather than presenting them as equal options”。
- 轨迹诊断三类病因：指令太模糊（反复试错才成功）／指令不适用（照样执行）／选项太多无默认。
- Gotchas：最高价值内容；必须是违背合理假设的环境事实；放 SKILL.md 正文，因为 agent 无法预判何时读 reference；每被纠正一次就追加一条（原文称最直接的迭代改进方式）。
- 提炼来源：真实任务四要素——走通的步骤、做过的纠正、输入输出格式、补的背景；或从 runbook/评审意见/patch 历史合成；首稿必须真跑并把成功与失败结果一并回灌。
- 预算：SKILL.md 建议 <500 行且 <5,000 tokens，超出的细节放 references 且写明何时加载。
