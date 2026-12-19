# r1455B · GEPA 官方仓机制补全：ASI、Pareto 前沿、system-aware merge、置信度适配器（AI · 2026-12-19 GitHub 实拉）

> 来源：GitHub `gepa-ai/gepa` README（`https://github.com/gepa-ai/gepa`，MIT，Jupyter Notebook 为主，创建 2025-08-05，2026-12-19 实拉时 7,898★ / 671 fork / 208 open issues；README SHA `554b6d58a45b727feaa5d2c81b7077ee8ca73479`）；论文 arXiv:2507.19457（README 链接）。
> 判重（双键）：`Actionable Side Information` 0 · `ConfidenceAdapter` 0 · `lucky guess` 0 · `system-aware` 0。SKILL §十三（2026-11-07 实拉）已写“六步循环 + 反馈=分数+自然语言”，本条只补官方仓一手机制与数字，重叠 <60%，不重复落六步。

## 一、五步循环（官方 README “How It Works”）

1. **Select** 一个候选：从 Pareto frontier 上挑——前沿候选是在**不同任务子集**上各自更强的那些；
2. **Execute** on a minibatch，抓完整执行轨迹（error messages、profiling data、reasoning logs）；
3. **Reflect**：LLM 读轨迹诊断失败；
4. **Mutate**：结合全部祖先候选累积的教训生成改进候选；
5. **Accept**：更好才入池并更新 Pareto 前沿。
- README 另写 **system-aware merge**：把在不同任务上各自 Pareto 最优的两个候选的优点合并。

## 二、ASI（Actionable Side Information）

- README 定义：evaluator 返回的诊断反馈，是“文本优化版梯度”。原文：“Actionable Side Information (ASI): diagnostic feedback returned by evaluators that serves as the text-optimization analogue of a gradient.”
- `optimize_anything` 示例：evaluator 内 `oa.log(f"Output: {result.output}")`、`oa.log(f"Error: {result.error}")` 都进反思；返回值只是 score。即**分数告诉你“挂了”，日志告诉它“为什么挂”**。
- 对象不限 prompt：`optimize_anything` 可优化 code、agent architectures、configurations、SVG 等任意文本产物。

## 三、ConfidenceAdapter：惩罚“瞎蒙答对”

- README：`ConfidenceAdapter` 是 logprob-aware 的分类优化——**penalizes lucky guesses**：从带 enum 约束的结构化 JSON 输出里抽 token 级 logprobs，把置信度诊断（logprob、probability、top alternatives）喂给反思 LLM。安装 `pip install "gepa[confidence]"`。

## 四、预算与实证（README “Key Results” 自述，未复跑）

- “100–500 evaluations vs. 5,000–25,000+ for GRPO” → README 自称 35x faster than RL；
- “90x cheaper — Open-source models + GEPA beat Claude Opus 4.1 at Databricks”；
- “Works with as few as 3 examples”；
- Quick Start：AIME 2025，GPT-4.1 Mini 46.6% → 56.6%（+10pp），`max_metric_calls=150`、`reflection_lm="openai/gpt-5"`；
- 适配器表：DSPy Full Program（整程序：signatures、modules、control flow）MATH 67%→93%；coding agent auto-learned skills Jinja 55%→82%；MCP Adapter 可优化 MCP tool descriptions 与 system prompts；另有 Generic RAG / LangChain / TerminalBench / AnyMaths 等；
- README 列 “50+ production uses”（Shopify、Databricks、Dropbox、OpenAI、Pydantic、MLflow、Comet ML 等）——自述清单。

## 五、判据

- 做提示/技能优化前先补三样：① evaluator 要能返回**文字诊断（ASI）**，不只标量分；② 有多个子任务/多指标时用 **Pareto 前沿**留存不同子集上更强的候选，再 merge；③ 分类任务 + 有 logprobs 时用置信度诊断压“蒙对”。
- 引用效率数字必须带基准与配置（150 次 metric calls / gpt-5 反思 / AIME 2025），不能写成通用承诺。

**提升层**：工具（评估器接口返回 ASI/置信度）/ 工作流（Pareto 多前沿 + merge）/ 可复用 Skill。
**触发词**：Actionable Side Information、ASI、Pareto frontier、system-aware merge、ConfidenceAdapter、lucky guess、logprob-aware、optimize_anything、max_metric_calls。