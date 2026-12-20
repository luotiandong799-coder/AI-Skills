# r1479A-2 Skill 中性块与有害块归因（全文）

来源：arXiv 2612.15898《Agentic Skill Attribution via Causal Graph Discovery》，2026-12 提交。2026-12-20 r1479A 实拉摘要。

## 问题
"even carefully crafted skill documents can contain redundant or harmful chunks that degrade task performance"——即 Skill 变长以后，问题不是"不够全"而是"有负资产"。

## 方法（SACD）
- 把 agent-环境交互建模为异质图：任务上下文、skill chunk、agent 行为、任务成功四类节点。
- 收集 skill 级与 behavior 级**干预数据**，缓解 observational rollout 里的混杂。
- 用可微因果发现联合学习因果结构与机制。
- 两种用法：post-hoc 诊断（在已执行轨迹中判 chunk 有益/有害/中性）；pre-hoc 预测（执行前估 skill 诱导的行为与结果分布）。

## 数字
- 有害块移除：成功率平均 **+20.3%**。
- 中性块剪枝：文本压缩 **31.5%**，性能损失可忽略。
- pre-hoc 预测在行为与结果上稳定优于相关性基线与标准因果发现基线。

## 落地用法（个人 Skill 维护）
1. 三档标记：删掉会做错=有益；删掉照做=中性；留着会做错=有害。
2. 中性块压成一行或删；有害块优先删（过时参数、旧版本口径、与当前环境相反的指令）。
3. 每轮维护抽 3 个 chunk 做"删掉再跑同一任务"的对照，出现"删了更好"立即删。
