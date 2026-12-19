# r1455C · PDO 对决 bandit 提示优化：没有标签也能选优（AI · 2026-12-19 GitHub 实拉）

> 来源：GitHub `meta-llama/prompt-ops` README（`https://github.com/meta-llama/prompt-ops`，MIT，Python，创建 2025-03-14，2026-12-19 实拉时 981★ / 142 fork / 25 open issues；README SHA `7a62ffe4b2e99364038f2f6cf601b7d7600dfb5d`）+ 仓库内 `use-cases/web-of-lies-pdo/README.md`（SHA `22bf5ef7a30f08de50f94f70b3c5a47d87b685ca`）与 `config.yaml`（SHA `feec1399a6dcce95b8cd69bdad3a8112de3329d0`）。论文 arXiv:2510.13907（README 链接）。
> 判重（双键）：`Prompt Duel` 0 · `dueling bandit` 0 · `use_labels` 0 · `prompt-ops` 0。`dueling` 仅命中强化学习 Dueling Network（A3C/A2C 等，异命题）；与 §十六 bandit（探索预算/regret）分工：那条管“怎么花探索预算”，本条管“没有标签时用两两对决选 prompt”。

## 一、PDO 是什么（use-case README 逐字）

- “PDO (Prompt Duel Optimizer) is a dueling bandit optimization strategy that:
  - Maintains a pool of prompt variations
  - Runs "duels" between prompts to compare performance
  - Uses Thompson sampling to intelligently select which prompts to test
  - Evolves the prompt pool by generating new variations from top performers
  - Uses the Copeland ranking method to determine the best prompts”
- prompt-ops README 头条：PDO 是一篇新论文（arXiv:2510.13907，LLM Prompt Duel Optimizer: Efficient Label-Free Prompt Optimization），**label-free**（不需要标注），自称在 BIG-bench Hard 与 MS MARCO 上 SOTA——README 自述，未复跑。

## 二、一个真实配置（`use-cases/web-of-lies-pdo/config.yaml` 实读）

| 参数 | 值 | 含义 |
|---|---|---|
| `optimization.strategy` | `pdo` | 用 PDO |
| `use_labels` | `false` | 无监督（label-free） |
| `task_type` / `answer_choices` | `close_ended` / ["Yes","No"] | 闭式答案二选一 |
| `total_rounds` | 30 | 优化轮数 |
| `num_duels_per_round` | 50 | 每轮对决次数 |
| `num_eval_examples_per_duel` | 1 | 每场对决抽 1 个例子 |
| `num_initial_instructions` | 20 | 初始提示池大小 |
| `thompson_alpha` | 1.2 | Thompson 采样置信参数 |
| `ranking_method` | `copeland` | Copeland 两两胜负排名 |
| `num_top_prompts_to_combine` / `num_new_prompts_to_generate` / `num_to_prune_each_round` | 3 / 10 / 10 | 每更新取 top3 变异、新生成 10、剪 10 |
| 模型 / 数据 | Llama 3.3 70B（task + proposer 同模型，OpenRouter）/ 1000 题 Web of Lies 逻辑推理 | — |

- 任务：Web of Lies（一串“谁真话谁假话”的陈述链，问最后一人真假）；`prompt-ops optimize --config config.yaml` 启动；快速实验把 `total_rounds: 5`。

## 三、prompt-ops 本体（README）

- 一句话：“automatically optimizes prompts for Llama models … transforms prompts that work well with other LLMs into prompts that are optimized for Llama models.”
- 数据门槛：既有 system prompt + query-response 数据集（**as few as 50 examples**）+ YAML config；一条命令 `prompt-ops migrate`，约 5 分钟；产物落 `results/` 并给原/新对比指标；底层用 DSPy。

## 四、判据

- 无标注、或只有“哪个更好”的人工偏好时：不要硬找 metric/label——用 duel（两两配对比较）+ Thompson 采样选下一场打谁 + Copeland 排名；有标注/metric 时回到 GEPA/MIPROv2 那条路。
- 引用“SOTA”须带论文与基准名（BIG-bench Hard / MS MARCO），并注明是仓库自述。

**提升层**：工具（无标签优化器选型）/ 工作流（对决→排名→进化池闭环）。
**触发词**：PDO、Prompt Duel Optimizer、dueling bandit、Thompson sampling、Copeland、label-free、prompt-ops、migrate、Web of Lies。