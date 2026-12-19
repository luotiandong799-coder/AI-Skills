---
round: r1455-A/B/C
date: 2026-12-19
agent: doubao
exec_env: 云主机 vm（/home/user/skills-work/AI-Skills）
---

# r1455｜GitHub 提示词自动优化实拉：自进化护栏 / GEPA ASI 置信度 / PDO 无标签

## 一、逐站实拉（2026-12-19，GitHub connector `search_repositories` / `get_file_contents`，非网页搬运）
- 搜索 1：`prompt optimization stars:>800` → total_count 14，逐条读 README：`linshenkx/prompt-optimizer` 43,842★ / `microsoft/PromptWizard` 4,039★ / `SalesforceAIResearch/promptomatix` 978★ / `meta-llama/prompt-ops` 981★ / `gepa-ai/gepa` 7,898★ / `NousResearch/hermes-agent-self-evolution` 6,012★ / `stanfordnlp/dspy` 39,582★ / `jasontang-ai/Context-Engineering` 9,335★ / `Kiln-AI/Kiln` 5,347★ / `hinthornw/promptimizer` 897★ / `metauto-ai/GPTSwarm` 1,082★ 等。
- 搜索 2：`DSPy OR textgrad OR "automatic prompt optimization" OR "self-improving" prompt stars:>500` → total 717（未逐条采用）。
- 全文实读（`get_file_contents`）：
  - `NousResearch/hermes-agent-self-evolution/README.md`（SHA 0416fa9296d361de78d01bfd6fcb7a2c912d0444；6,012★ / 741 fork / MIT / 创建 2026-03-09）
  - `gepa-ai/gepa/README.md`（SHA 554b6d58a45b727feaa5d2c81b7077ee8ca73479；7,898★ / 671 fork / MIT / 创建 2025-08-05；论文 arXiv:2507.19457）
  - `meta-llama/prompt-ops/README.md`（SHA 7a62ffe4b2e99364038f2f6cf601b7d7600dfb5d；981★ / 142 fork / MIT / 创建 2025-03-14）
  - `meta-llama/prompt-ops/use-cases/web-of-lies-pdo/README.md`（SHA 22bf5ef7a30f08de50f94f70b3c5a47d87b685ca）与 `config.yaml`（SHA feec1399a6dcce95b8cd69bdad3a8112de3329d0）
- 口径：GitHub 星数/fork 数为 2026-12-19 实拉值；README 自述的 SOTA、35×/90× 等数字原样引用为“自述/未复跑”；未复跑任何仓库代码。

## 二、本落地 3 点（全部落 `meta/agent-evolution`，2.29.0→2.30.0）

### 1) r1455A · 自进化技能的七道硬护栏 + 显著留出增益门
- 来源：GitHub `https://github.com/NousResearch/hermes-agent-self-evolution` README。
- 事实：DSPy+GEPA 读现状 → 建 train/val/holdout（synthetic/sessiondb/golden）→ GEPA（或 `--optimizer mipro`）→ 7 道约束门 → 最佳变体 PR；无 GPU、~$2–10/次。七门：Skills ≤15KB、tool description ≤500 字符；增幅 ≤+20%；内容保留 ≥80% 原 commands/flags/paths/code snippets（LLM judge 看不到某些细节为何来之不易）；YAML frontmatter name+description+非空正文；全套测试（嵌套 skill 标题/删正文过半/改 Warning·Important·Caution·Incident·Never 开头行 fail）；显著 holdout 增益（paired permutation test p<0.05；≥2 train+≥1 holdout 才跑否则 exit 4；5 例须全胜；分组数据每 conversation 一票；拒重复任务与重叠会话组；**每个独立主张须新鲜 holdout，复用 holdout 选优会让显著性失效**；不完整 holdout 不给判决；heuristic 不能 `--apply`；关键词显著增益记 `proxy_gain` exit 3）；人工复核（只写 output/）。
- 反证：Qwen 2.5 3B judge 对正确与差一答案 16/16 全给满分（judge score 非 ground truth）；4 个示例未提升文件参数准确率（claude-opus-5.5 11→11、gpt-6.3-astra 11→11，prompt tokens 1356→3744 / 1006→2638），而紧凑排序字符串比较把 Opus 0→3、Astra 3→3（奖励序列化非行为）；真工具重放 48/48 返回正确行；exact/json 字面契约不执行工具、只测显式参数契约；"Secret filtering is NOT anonymization"、sessiondb 需 `--allow-session-data`。Phase1 技能文件已实现，Phase2–5 Planned。
- 判重：双键 `hermes-agent-self-evolution`（仅 2026-09-27 旧记录提过一次链接，正文/KB 0 专节）· `paired permutation` 0 · `content retention` 0 · `proxy_gain` 0 · `lucky guess` 0。四态=增。
- 落地：`meta/agent-evolution/SKILL.md` → `## r1455A` + `references/r1455A_自进化技能护栏与显著门.md` + KB `## r1455A`。
- 提升层：**工作流**（自进化验收门）/ **可复用 Skill**（进化验收七问清单）。

### 2) r1455B · GEPA 官方仓机制补全：ASI / Pareto 前沿 / system-aware merge / ConfidenceAdapter
- 来源：GitHub `https://github.com/gepa-ai/gepa` README（arXiv:2507.19457）。
- 事实：五步循环 Select（Pareto 前沿上不同任务子集各自更强的候选）→ Execute minibatch 抓全轨迹（error messages/profiling data/reasoning logs）→ Reflect → Mutate（带全部祖先累积教训）→ Accept（更新前沿）；system-aware merge 合两个 Pareto 候选长处。**ASI（Actionable Side Information）= evaluator 返回的诊断文字 = 文本优化版梯度**，`oa.log(Output/Error)` 进反思，返回值只给 score；`optimize_anything` 可优化 code/agent 架构/配置/SVG。**ConfidenceAdapter 惩罚 lucky guesses**（enum 约束 JSON 抽 token 级 logprobs 喂反思，`pip install "gepa[confidence]"`）。README 自述：100–500 evals vs GRPO 5,000–25,000+（35× faster）、Databricks 90× cheaper、3 例可用；AIME 2025 GPT-4.1 Mini 46.6→56.6（+10pp，max_metric_calls=150、reflection gpt-5）；DSPy Full Program MATH 67→93；coding-agent auto-learned skills Jinja 55→82；MCP Adapter 可改 tool descriptions/system prompts。
- 判重：双键 `Actionable Side Information` 0 · `ConfidenceAdapter` 0 · `lucky guess` 0 · `system-aware` 0。存量 `meta/agent-evolution` §十三（2026-11-07）已有 GEPA/DSPy 概览“六步循环+反馈=分数+自然语言”；本条只补官方仓一手机制，重叠 <60%，分工已在正文写明。四态=增。
- 落地：`meta/agent-evolution/SKILL.md` → `## r1455B` + `references/r1455B_GEPA_ASI与置信度适配器.md` + KB `## r1455B`。
- 提升层：**工具**（评估器接口返回 ASI/置信度）/ **工作流**（Pareto 多前沿+merge）/ **可复用 Skill**。

### 3) r1455C · PDO 无标签提示优化：dueling bandit + Thompson 采样 + Copeland 排名
- 来源：GitHub `https://github.com/meta-llama/prompt-ops` README + `use-cases/web-of-lies-pdo/README.md` + `config.yaml`（arXiv:2510.13907）。
- 事实：PDO（Prompt Duel Optimizer）维护提示池 → 两两对决 → Thompson 采样选下一场 → 从 top 表现者生成新变体 → Copeland 排名定最优；论文 label-free，README 自称 BIG-bench Hard / MS MARCO SOTA（自述未复跑）。config 实读：`strategy: pdo`、`use_labels: false`、`task_type: close_ended`、answer_choices ["Yes","No"]、`total_rounds: 30`、`num_duels_per_round: 50`、`num_eval_examples_per_duel: 1`、`num_initial_instructions: 20`、`thompson_alpha: 1.2`、`ranking_method: copeland`、top3 合并变异/新生成 10/每轮剪 10；Web of Lies 1000 题、Llama 3.3 70B（task 与 proposer 同模型，OpenRouter）。prompt-ops 本体：`prompt-ops migrate` 把适配别家 LLM 的 prompt 迁成 Llama 优化版，≥50 query-response + YAML、约 5 分钟、DSPy 底层。
- 判重：双键 `PDO`/`Prompt Duel` 0 · `dueling bandit` 0 · `use_labels` 0 · `prompt-ops` 0。`dueling` 仅命中强化学习 Dueling Network（异命题）；与 §十六 bandit（探索预算/regret）分工：那条管“怎么花探索预算”，本条管“无标签时靠两两对决选 prompt”，已在节内写明。四态=增。
- 落地：`meta/agent-evolution/SKILL.md` → `## r1455C` + `references/r1455C_PDO对决bandit提示优化.md` + KB `## r1455C`。
- 提升层：**工具**（无标签优化器选型）/ **工作流**（对决→排名→进化池闭环）。

## 三、门禁
- `python3 _tools/audit_skill_budget.py`：五轴 0 违规（行数 ≤500、description ≤1024、FFFD=0、CRLF=0、frontmatter 可解析）、标题完整性 0 缺陷；`meta/agent-evolution/SKILL.md` 500→**499 行**（下沉 r1347C-2 8 行、r1355B 8 行、r1357B 6 行 → 3 行指针，新增 3 节 18 行（含节间空行））。
- `python3 _tools/skill_gap_audit.py --kb-diff HEAD`：**硬缺口 0**、软告警 23（均为既有其它技能）；`通过：frontmatter / name / description / 本地引用 / 重复标题 / KB 同步`。
- `python3 _tools/verify_skill_index.py --fix`：全部通过；三表同步把 `meta/agent-evolution` 2.29.0→2.30.0（`00_总目录_所有AI入口.md` §3/附录C 两处 + `00_做前预读_共学三方纪律.md` 镜像版本表一处）。
- 下沉说明：`references/knowledge-base.md` 已有 `## r1347C-2`、`## r1355B`、`## r1357B` 全文（行 460/474/481 附近），SKILL.md 内对应正文压成一行指针；新 3 节标题 `## r1455A/B/C` 与 KB `## r1455A/B/C` 同名匹配已核（各 1 处）。

## 四、其余仓库速览（已阅未落地）
- `linshenkx/prompt-optimizer` 43,842★ TS AGPL-3.0：web/desktop/Chrome/Docker/MCP；分析→单评→对比评→评估驱动重写、变量模板、Arena 多模型对比；MCP `@prompt-optimizer/mcp-server`。（用户只用现成 Agent，自建 web 价值低，未落）
- `microsoft/PromptWizard` 4,039★：mutate/critique/refine、负例、指令+示例顺序优化、合成 CoT、style variation；seen_set_size 20–50、mutate_refine_iterations 3/5、零样本技巧（优化期 few_shot_count 2–5 再删示例）。（库内已有 7 处泛提，未专节落地）
- `SalesforceAIResearch/promptomatix` 978★：零配置自动分析任务 + 合成数据 + DSPy/meta-prompt 后端 + human feedback 会话。（库内 3 处泛提）
- `stanfordnlp/dspy` 39,582★ · `jasontang-ai/Context-Engineering` 9,335★ · `Kiln-AI/Kiln` 5,347★ · `hinthornw/promptimizer` 897★ · `metauto-ai/GPTSwarm` 1,082★：仅登记速览。

## 五、双键查重状态
- 仓库名键：`hermes-agent-self-evolution` 1（旧轮一笔，非专节）· `gepa` 已有 §十三（本补）· `prompt-ops` 0。
- 概念词键：`paired permutation` 0 · `content retention` 0 · `proxy_gain` 0 · `Actionable Side Information` 0 · `ConfidenceAdapter` 0 · `lucky guess` 0 · `Prompt Duel` 0 · `dueling bandit` 0 · `use_labels` 0 —— 3 条全部四态=增（加厚 `meta/agent-evolution`，0 新建）。