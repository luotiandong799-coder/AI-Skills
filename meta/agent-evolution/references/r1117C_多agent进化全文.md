# r1117C 多 agent 进化全文（下沉自 SKILL.md · 2026-12-13 r1281 守 500 行上限，零删减）

## r1117C · 多 agent 进化：档案库 + 双模型分工 + 可验证适应度 + 变异多样性（AI · 2026-12-06 实拉）

> 定位：本节管「一组 agent 怎么越用越强，而不是越用越像」。与 `meta/pdi-forecasting` r1117B 分工：那条管一次预测的合成；本条管**跨轮次的策略进化**。

**C1 · 进化的是"种群 + 档案库"，不是单个最优个体**
DGM（arXiv:2505.22954）逐字：「the DGM maintains an **archive of generated coding agents**. It grows the archive by **sampling an agent from it** and using a foundation model to create a new, interesting, version of the sampled agent. This open-ended exploration forms **a growing tree of diverse, high-quality agents** and allows the **parallel exploration of many different paths** through the search space」。EvoPrompt（ICLR 2024）同样「**starts from a population of prompts** and iteratively generates new prompts」。
- 判据：技能/agent 迭代要留**多版本档案**（含失败版本），新版本从档案中采样祖先再改，而不是把当前版本改到面目全非、丢掉可回退的支线。
- 判据：并行探索多条路线（不同提示风格、不同工具组合）并存，比单线反复微调更容易跳出局部最优。
- **提升层**：工作流（版本谱系）/ 可复用 Skill（档案目录规范）。

**C2 · 适应度必须可自动验证，否则进化就是自嗨**
DGM 明确其方法与 Gödel machine 的分野：后者要求「repeatedly modifies itself in a **provably beneficial** manner」，但「proving that most changes are net beneficial is **impossible in practice**」；DGM 改为「**empirically validates each change using coding benchmarks**」，并报告 SWE-bench 20.0%→50.0%、Polyglot 14.2%→30.7%。AlphaEvolve 同理：「verifies, runs and scores the proposed programs using **automated evaluation metrics**… an **objective, quantifiable** assessment」。
- 判据：给 agent 或技能做"自我改进"前，先有**可执行的评分器**（跑测试、跑基准、跑校验脚本）；没有评分器的改进只能叫改写，不能叫进化。
- 判据：每次改动的收益要在**同一套基准**上对比，且保留改动前的分数；只报"感觉更好了"不算验证。
- 反例：让 agent 反复"优化"自己的提示词，却没有任何可运行的评价集 → 大概率越改越啰嗦。

**C3 · 快慢分工：广度靠快模型，深度靠强模型**
AlphaEvolve 的架构逐字：用 ensemble，「our **fastest and most efficient model** (Gemini Flash) **maximizes the breadth of ideas explored**, while our **most powerful model** (Gemini Pro) provides **critical depth** with insightful suggestions」。EvoPrompt 则把 LLM 当作**进化算子**（变异/交叉），在离散的自然语言空间里生成新个体。
- 判据：探索阶段要**多、杂、便宜**（高温度、多采样、短输出）；收敛阶段要**少、准、贵**（低温度、强约束、长推理）。两阶段用同一套参数=要么探索不足，要么精修不够。
- 判据：在只有单一模型的现实条件下（如本机只跑豆包），用**参数分层**近似双模型：高温多采样产生候选，低温逐条精修与打分。
- 反例：全程用最强模型跑二十个候选 → 成本爆炸且多样性反而下降。

**C4 · 变异来源要多样，否则会收敛到同一种风格**
DGM 的多样性来自"从档案中采样**不同的祖先**"；EvoPrompt 的多样性来自进化算子（遗传算法/差分进化）对种群的重组；两者都不是"在同一条思路上继续加细节"。
- 判据：每轮新个体至少要有一个**结构差异**（换角色设定、换工具、换输出格式、换检索源），只在措辞上改的同族个体不计入多样性。
- 判据：监控"个体间相似度"——当所有 agent 的产出趋于同一种结构与口吻时，说明变异源枯竭，应引入外部样本或换祖先。
- 反例：五个 agent 都由同一份提示改几个形容词而来 → 投票时高度相关（与 PDI r1117B 的 α、DI r1117A 的独立性同一机制）。

**C5 · 自我改进必须有边界：沙箱 + 人工监督 + 可回滚**
DGM 明确：「All experiments were done with **safety precautions** (e.g., **sandboxing, human oversight**)」。AlphaEvolve 也把 evaluator 与生成器分离，由外部评估码判定，而非让生成器自评。
- 判据：自动改写技能文件/配置时，必须满足三条——改动有 diff、可一键回滚、关键改动有人抽检；生成者不得同时充当唯一的验收者。
- 判据：限制可改范围（只改提示与流程，不改权限与网络出口），越界即拒。
- 反例：让 agent 自动 push 未经评估的技能改动 → 一次坏变异污染整个库，且难以定位来源。
- **提升层**：安全（治理边界）/ 工作流（评审与回滚）。

来源：Zhang et al.《Darwin Gödel Machine: Open-Ended Evolution of Self-Improving Agents》(arXiv:2505.22954)（档案库、采样祖先、开放树、benchmark 实证验证、SWE-bench/Polyglot 数字、sandboxing 与 human oversight）；Guo et al.《EvoPrompt》(arXiv:2309.08532, ICLR 2024)（prompt 种群、LLM 作进化算子、BBH 最高 +25%）；Google DeepMind《AlphaEvolve》（快模型拓广度/强模型给深度、automated evaluators、program database 与分布式控制循环）。
