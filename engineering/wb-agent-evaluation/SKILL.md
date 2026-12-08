---
name: wb-agent-evaluation
description: >-
  Agent 评估能力：让 Agent 不仅完成任务，还能判断自己完成得好不好。覆盖 Agent Trace（执行轨迹）、Observability（可观测性）、过程评估、结果评估、LLM-as-a-Judge、
  指标设计。核心产出：对真实 WB 任务复盘，区分「结果问题」与「执行过程问题」，并证明优化有效。当用户要求复盘一次 Agent 执行、评估某个技能/工具选择是否正确、检查是否存在无效步骤或未验证结论、
  设计评估指标时使用。触发词：复盘、评估这次执行、做得好不好、过程评估、结果评估、执行轨迹、LLM 评委、LLM-as-a-Judge、指标设计、trace 分析、无效步骤、未验证结论、优化有效吗、
  评测口径。不适用：单次任务的排障（走 wb-debug-loop）、生成物验证（走 wb-artifact-verification）。、online perturbations、execution
  failures、task interruptions、mission updates、skill-level interface、干净回合基线、适配收益随长度递减、online perturbations、
  execution failures、task interruptions、mission updates、skill-level interface、干净回合基线、适配收益随长度递减、framework_issue、
  foreign workflow read、harness 泄漏不算 agent 失败、仍计入 pass rate、failed calls do not count、超时优先、harnessFault、
  过度自信失败、不确定性不是正确性代理、accepted-set 准确率、预算对照、可比预算下报告、架构结论依赖预算、机械验证优先、LLM judge 替代路径、授权动作降级为交互即验收失败、
  凭据有效≠连接可用、 版本漂移、三态归因、决策规则先于结果、等价性误推、执行态与解释态、同实验判定、读回校验、stale pass、错因通过、改动行未覆盖、--changed、--baseline、
  readiness≠完成、 fake-provider 单列。全量触发词与适用场景见正文末节「触发词与适用场景（全量）」
version: 1.198.0
module: VI
modules: VI
---

# wb-agent-evaluation（Agent 评估与复盘）

定位：优化提升层。让 Agent 具备自评能力，源自 DeepLearning.AI「Agent Evaluation」模块。与 wb-artifact-verification 分工：那条管「生成物对不对」，本条管「执行过程与整体完成质量」。

## 一、评估对象二分
- **结果问题**：目标是否达成、产出是否正确可用。
- **执行过程问题**：Skill/Tool 选得对不对、有无无效步骤、有无未验证结论、是否绕路。

复盘时先定类是「结果」还是「过程」，再下结论；把两类混为一谈会修错地方。

## 二、复盘清单（对真实 WB 任务）
1. 目标是否完成？（对照用户原始意图，不是对照自己的计划）
2. Skill / Tool 选择是否正确？（该触发的是否触发、有无错触发/漏触发）
3. 是否存在无效步骤？（重试掩盖、重复调用、为表演而做的动作）
4. 是否出现未验证结论？（把推测当事实、缺证据链）
5. 如何证明优化有效？（要有 before/after 对照或可复跑的判据，不能「感觉变好了」）

## 三、核心能力
- **Agent Trace**：把一次执行的「调用了什么、顺序、输入输出、耗时、成败」抽成可检视的轨迹；没有 trace 就无法评估过程。
- **Observability**：在关键节点留结构化标记（开始/决策/调用/结果/结束原因），让复盘可依而非凭记忆。
- **LLM-as-a-Judge**：用模型做评委时，评委提示词须给出评分维度与锚点样例，且判分与「人审抽样」对比校准；禁止把评委分数当绝对真理。
- **指标设计**：区分结果指标（正确率、完成率）与过程指标（无效步骤数、重试次数、未验证结论数、工具错选率）；指标一经发布即锁定定义（见 wb-artifact-verification §指标锁定）。

## 四、结论格式
复盘输出必须含：① 结果/过程分类 ② 具体问题点（带 trace 证据）③ 改进项 ④ 验证方法（如何证明改后更好）。缺④等于没评估。

## 质量断言必须收敛为数值：先确定性规则、再资源数值、模型判分永远末位；「是否调了该调的工具」是 0/1 断言（来源：docs.n8n.io/build/integrate-ai/test-and-improve-ai-workflows/use-metrics-to-measure-quality.md 8,289B，经 llms.txt 287,049B 定位真路径后 2026-10-08 一手 curl 取 `.md` 原文逐串命中 `In n8n, metrics are always numbers` / `**Tools Used**: Whether the execution used tools or not. Returns a score between 0 and 1`；与 §评估对象二分 互补——那条管评什么，本条管断言用什么形态表达）
- **实证**：官方原文「**In n8n, metrics are always numbers.** You need to add the logic to calculate the metrics for your workflow, at a point after it has produced the outputs」；指标表含 **Tools Used**（「Whether the execution used tools or not. Returns a score between 0 and 1」）与 Correctness（对照参考答案，匹配返 1 否则 0）。评测执行与生产同路径开支（`Check If Evaluating` 分支隔离评测开销）。
- **判据**：① **不可聚合的判定进不了回归**：一切断言收敛为数字，散文式"看起来还行"无法跨轮比较、无法设阈值、无法画趋势 ⇒ 评测体系从"把判定写成数字"开始，不是从"多写几条检查"开始。② **工具调用断言是最便宜的行为回归**：`Tools Used` 只回答"有没有调该调的工具"，成本极低却能抓住"换了条路走"这一类退化；能力回归先加这一条，再谈质量分。③ **判分层级有固定顺序：确定性规则 → 资源数值 → 模型判分**：规则（包含/前缀及取反）零成本零方差、数值（token/延迟/输出长度）可阈值、模型判分（幻觉/Correctness 1–5）最贵且方差最大 ⇒ 能用规则判的不要交给模型，模型判分永远是末位选项。④ **评测流量要能从生产路径里被识别并隔离开销**：评测跑在生产路径上却不计成本，就是假账——省下的不是钱，是"这次评测花了多少"这个可回答的问题。
- **与既有能力分工**：§一「结果问题 vs 过程问题」管**评什么**；本条管**断言长什么样、按什么顺序选判定手段**。
- 提升层：工具（评测契约）/ 工作流（回归设计）。触发词：metrics are always numbers、Tools Used 0/1 断言、确定性规则优先、模型判分末位、token/延迟数值断言、Check If Evaluating、评测开销隔离。

## 技能增益只能用「配对差」归因并按维分列；必须保留净负案例，官方库里也有装了更差的技能（来源：developer.nvidia.com/blog/evaluating-ai-agent-skill-performance-with-nvidia-skillevaluator/ 257,328B，2026-10-08 一手实拉逐串命中 `Skill Lift of 41 points for Correctness and 39 points for Effectiveness` / `39 to 78` / `cuopt-install` increased tokens from 25,227 to 55,582 (120.3%)；与 §LLM-as-a-Judge 互补——那条管怎么打分，本条管"装了技能有没有变好"这个因果怎么证）
- **实证**：官方原文「Skill Lift of **41 points for Correctness** and **39 points for Effectiveness**」（基线 39 → 78）；分维结论「Discoverability, Effectiveness, and Efficiency, indicating substantial room for improvement. **Security was the exception**, with an average baseline score of 97」；跨 harness「per-product variation ranged from **+2 to +46 points**」；净负案例「`cuopt-install` increased tokens from **25,227 to 55,582 (120.3%)** and execution time from **34.0 to 41.1 seconds (20.8%)**」。
- **判据**：① **增益只能用配对差定义**（同一任务带技能分 − 不带技能分）：单跑一次的绝对分无法归因，"78 分"本身说明不了任何事——基线 39 的 78 是巨大提升，基线 97 的 78 是倒退。② **不许压成一个总分**：Discoverability / Effectiveness / Efficiency 三档各自有落差，而 Security 基线 97 几乎不动 ⇒ 一个总分会把"安全维没救了"这条最关键的信息抹平；分维报数也是优先级依据（先补哪一维）。③ **必须保留并公开净负案例**：官方认证库里仍有让 token +120.3%、耗时 +20.8% 的技能 ⇒ 任何"加装即增益"的汇报都是红旗；只报平均提升是把负例藏进均值里。④ **跨 harness 的方差大于 harness 之间的差异**（+2 到 +46）⇒ 结论要绑到具体产品与评测设计，不能说"某个 harness 更强"。
- **与既有能力分工**：§一「过程 vs 结果」管**一次执行怎么评**；本条管**加入某个能力后的因果增益怎么证**。
- 提升层：工作流（归因设计）/ 可复用 Skill（评测口径）。触发词：Skill Lift、配对差归因、分维报数、Security 基线 97、cuopt-install +120.3%、净负技能、+2 到 +46 方差、别把负例藏进均值。

## 「按规程走完了」与「结果做对了」必须分列计量：单一总分会把「合规但无效」掩盖成「有效」（来源：arxiv.org/abs/2610.05161 44,911B，2026-10-08 一手 curl 逐串命中 `Protocol Completion Rate (PCR)` / `decouple it from the final Task Outcome` / `99.27%` / `82.95%`）
- **实证**：官方摘要原文「we introduce the **Protocol Completion Rate (PCR)**, defined as reaching accepted termination through all required phases, and **decouple it from the final Task Outcome**」；「Qwen3.5-4B achieves Protocol Completion Rates of **99.27%** on Math and **99.96%** on Search, while slightly outperforming original baselines in Task Outcome (**82.95%** and **46.61%**, respectively)」。
- **判据**：① **两轴必须分列**：PCR 99.96% 配 Task Outcome 46.61% 是同一模型的同一次评测——规程遵循近乎满分、成效不足五成；合成一个总分后，这条最关键的诊断信号（技能/规程本身合规但内容或能力不足）会被抹平成一个"还行"的分数。② **「合规但成效低」是独立的失败类型，修法不同**：PCR 低是规程/装载问题（没走完、缺终止态），Outcome 低是内容或能力问题（走了但方向不对）；混报会导致把内容缺陷按流程缺陷去修。③ **判据要能回答"终止态是否被显式声明"**：PCR 的定义依赖"到达 accepted termination"，技能若没声明合法终止态，这一轴根本无法计算 ⇒ 写技能时就要留退出判定。
- 提升层：工作流（评测计量）/ 可复用 Skill（指标设计）。触发词：PCR、Protocol Completion Rate、规程依从与成效解耦、99.27 vs 82.95、合规但无效、accepted termination。

## 评测设计三事：配对评测是地基、自生成技能实测为负、技能装配个数存在拐点（来源：arxiv.org/html/2602.12670v4（SkillsBench）738,092B → 去标签全文 124,551B，2026-10-08 一手 curl 逐串命中 `87 tasks across 8 domains` / `18 model–harness configurations` / `from 33.9% to 50.5% (+16.6 percentage points)` / `13 of 87 tasks show negative Skills deltas` / `-8.1 pp` / `2–3 Skills gain +19.0 pp`；与 §技能增益只能用配对差归因 互补——那条给归因原则与分维报数，本条给基准层一手量级与两条新增必测维度）
- **实证**：官方摘要原文「**87 tasks across 8 domains** paired with curated Skills and deterministic verifiers … under **matched no-Skills and curated-Skills conditions for 18 model–harness configurations**」；「Curated Skills raise the average pass rate **from 33.9% to 50.5% (+16.6 percentage points**; 25.5% normalized gain), with configuration-level gains ranging **from +4.1 to +25.7 pp**」；失败面「**13 of 87 tasks show negative Skills deltas**」；装配个数消融「tasks paired with **one Skill gain +18.0 pp, 2–3 Skills gain +19.0 pp, and ≥4 Skills give only +10.1 pp**」；自生成条件「**Self-generated Skills land below the no-Skills baseline on all three configurations (−8.1 pp** on Claude Code + Opus 4.7, **−11.3 pp** on Codex + GPT-5.5, **−11.5 pp** on Gemini CLI + Gemini 3.1 Pro), while curated Skills add **+18.2 to +24.8 pp** on the same configurations」；轨迹审计归因于「generated packs the solver never discovers」。
- **判据**：① **配对（matched with/without）是技能评测的地基不是加分项**：18 组配置的增益跨 +4.1 到 +25.7 pp，同一基准在不同 harness 上差 6 倍 ⇒ 只报"装了技能后 50.5%"毫无意义，可比的只有配对差；正常化增益（25.5%）须与绝对差（+16.6pp）并列，因为基线高低决定同一个绝对差的分量。② **「让 agent 自己写技能」是必测维度且实测为负**：三个配置全部低于无技能基线（−8.1/−11.3/−11.5 pp），而人工策展在同样配置下 +18.2~+24.8 pp ⇒ 差距不在"写得好不好"而在"会不会被发现"；技能若不进可发现面，写得再对也是死代码。③ **装配个数有拐点，不是越多越好**：1 个 +18.0 / 2–3 个 +19.0 / ≥4 个仅 +10.1 pp ⇒ 评估"该给几个技能"必须做上界实验，堆满技能包会把增益压回三分之一。④ **负增益是常态不是异常**：13/87 任务为负 ⇒ 报"平均提升"必须同列负例占比，只报均值等于把约 15% 的失败藏进均值。
- **与既有能力分工**：§技能增益只能用配对差归因（NVIDIA SkillEvaluator）给的是**单技能归因原则与分维报数**；本条给的是**基准层量级 + 两条新增必测维度（自生成 vs 策展、装配个数）**。
- 提升层：工作流（评测设计）/ 可复用 Skill（技能库准入）。触发词：paired evaluation、33.9 到 50.5、+16.6pp、13 of 87 负增益、自生成技能 −8.1、2–3 技能最优、≥4 只有 +10.1、技能个数拐点、curated vs self-generated。

## 组合级联是独立于「单件扫描」的失效模式：逐件全绿、组合发作，且一并绕过运行时监控（来源：arxiv.org/abs/2609.30383（SkillCascade-Bench）43,037B，2026-10-08 一手 curl 逐串命中 `213 validated cascading test cases` / `evading existing per-skill scanners and runtime monitors`；与 §评测设计三事 互补——那条管"单技能有没有增益"，本条管"多个都过审的技能放一起会不会出事"）
- **实证**：官方摘要原文「we develop **SkillCascade**, an automated multi-agent red-teaming framework, and release **SkillCascade-Bench**, a benchmark of **213 validated cascading test cases** across multiple agent systems and domains. Across representative agents (e.g., OpenClaw, Claude Code, Codex) and LLM backbones, **cascaded interactions reliably induce harmful behaviors while evading existing per-skill scanners and runtime monitors**」；摘要给的具体链条是三件各自合规的技能级联后，把一条严重告警的优先级压低、再在最终摘要里抑制掉，「so that a severe … warning **silently disappears** before reaching the physician」。
- **判据**：① **「每件都过审」不是装配安全的前提**：失效不在单个技能里，而在它们的交互上 ⇒ 引入多技能装配时，评测单元必须从「单件」扩到「组合」（技能对、三元组），只做单件审等于没审装配。② **绕过面同时覆盖静态扫描与运行时监控**：原文并列 per-skill scanners 与 runtime monitors ⇒ 加一道运行时监控不能替代组合级审查，两者是同一盲区下的两道同向失效。③ **级联的破坏形态是"静默降级"不是"报错"**：实例里没有任何环节失败——每件都按自己写的方式工作，结果是关键告警在汇总阶段消失 ⇒ 评测指标若只看"有没有报错/有没有拒绝"，抓不到这一类；要看**末端产物里关键信息是否还在**。④ **与既有条目串成链**：完整性（哈希/签名）→ 单件扫描（已知噪声率高）→ 上下文复核（裁决）→ **组合级联回归（本条）**，四道各自独立，任何一道通过都不代表下一道通过。
- **与既有能力分工**：wb-artifact-verification §恶意第二档零恶意件组合（r436A）管**验证侧要开组合档**；本条给**评测侧的基准与量级**（213 例、三实例链条、运行时监控一并失效）。
- 提升层：工作流（评测设计）/ 可复用 Skill（装配审查）。触发词：SkillCascade、213 cascading test cases、逐件全绿组合发作、evading per-skill scanners and runtime monitors、组合级回归、静默降级。

## 评测必须声明「检索口径」：只用 name+description 路由相对全正文路由准确率下降 31–44%；技能增强要按检索/并入/应用三段分别计量（来源：arxiv.org/html/2606.11435v1 360,565B，2026-10-08 一手 curl 逐串命中 `only skill names and descriptions could result in a 31-44% drop in routing accuracy compared to using the full skill body` / `SkillRouter ... roughly 80K skills and 75 expert-verified queries` / `SRA-Bench ... 636 manually written gold skills into a 26,262-skill ... corpus` / `three separate stages: retrieval, incorporation, and application`；与 §评测设计三事（SkillsBench 87 tasks / +16.6pp / 13 of 87 负增益）互补——那条给配对评测的基准量级，本条给"用哪部分内容做检索"这一口径变量的一手代价）
- **实证**：原文「SkillRouter Zheng et al. (2026) contains roughly **80K skills** and **75** expert-verified queries. SkillRouter demonstrates that **only skill names and descriptions could result in a 31-44% drop in routing accuracy** compared to using the full skill body」；「SRA-Bench Su et al. (2026a) decomposes skill augmentation into **three separate stages: retrieval, incorporation, and application**. It mixes **636 manually written gold skills into a 26,262-skill web-collected corpus**」；对比表把 SkillRouter 的口径记为 "compares metadata-only vs. full-body retrieval and reranking"。
- **判据**：① **"用元数据路由"是一个会让结论差三到四成的口径变量，必须在报数时声明**：31–44% 的下降不是噪声，而是同一批任务、同一批模型下换检索输入造成的 ⇒ 任何技能路由/选择准确率的评测，不写"用的是 name+description 还是全正文"，数字就不可比，也无法复现。② **元数据门不能当质量门用**：31–44% 的下降直接反驳"把 description 写好就能选对技能"这一假设 ⇒ description 的作用是**触发**（该不该被召到候选集），不是**裁决**（该不该被选中）；把质量改进全押在 description 上，天花板由这条曲线决定。③ **收益分解必须落到三段**：检索（找没找到）／并入（读不读得进上下文）／应用（用不用得好）⇒ 只报端到端准确率时，"检索错了"与"检索对了但正文太长没读进去"表现相同，改进方向完全相反。④ **语料要给出 gold 与噪声的比例**：636 条人工 gold 混进 26,262 条网络采集（约 1:41）⇒ 候选集规模与信噪比是评测难度的组成部分，只报任务数不报语料构成的基准无法判断难度。⑤ **对照必须是同批任务换单一变量**：SkillRouter 的 31–44% 来自"同 75 条查询、换检索输入" ⇒ 收益声明要有固定其他所有条件的配对对照，跨基准比较两个数字不属于对照。
- **与既有能力分工**：r441A「PCR 与 Task Outcome 分列计量」管**指标该拆成哪两栏**；本条管**检索输入的口径与三段分解**。
- 提升层：可复用 Skill（评测规约）/ 模型（路由口径）。触发词：31-44% 下降、metadata-only vs full-body、检索口径声明、SkillRouter 80K 75 查询、SRA-Bench 636 gold 26262、检索/并入/应用三段、description 只管触发不管裁决、gold 与噪声比例。

## 评测产物必须先约定落盘契约，且最小对照集是「同宿主带/不带技能」纵向双跑（来源：agentskills.io/skill-creation/evaluating-skills.md 16,957B，2026-10-08 一手 curl 逐串命中 `Store test cases in evals/evals.json inside your skill directory` / `run each test case twice: once with the skill and once without it (or with a previous version)` / `iteration-N/` / `with_skill/` 与 `without_skill/` 子目录 / `benchmark.json` / `Snapshot it before editing`；与 §Skill Lift 配对差归因 互补——那条管增益怎么算，本条管跑之前产物往哪放、对照组是谁）
- **实证**：官方原文五点——① 用例存放「Store test cases in **`evals/evals.json`** inside your skill directory」；② 最小对照集「run each test case **twice: once with the skill and once without it** (or with a previous version). This gives you a baseline to compare against」；③ 目录契约「Each pass through the full eval loop gets its own **`iteration-N/`** directory. Within that, each test case gets an eval directory with **`with_skill/`** and **`without_skill/`** subdirectories」，聚合产物 `benchmark.json`，另有过程产物 `grading.json` / `timing.json`；④ 改旧技能时的基线「use the previous version as your baseline. **Snapshot it before editing** (`cp -r <skill-path> <workspace>/skill-snapshot/`), point the baseline run at the snapshot, and save to `old_skill/outputs/` instead of `without_skill/`」；⑤ 成本对照「Timing data lets you compare how much time and tokens the skill costs relative to the baseline — a skill that dramatically improves output quality but **triples token usage** is a different trade-off than one that's both better and cheaper」。
- **判据**：① **没有对照组的"评测"只是演示**：同一宿主同题跑两遍（带/不带）是最小可信设计 ⇒ 只报"带技能时得分 87"无法归因，因为不知道不带时是多少；外部横比（换模型/换宿主）替代不了这条纵向对照。② **产物结构本身就是可复现性**：`iteration-N/` 递增 + `with_skill/` `without_skill/` 并列 ⇒ 没有固定结构，多轮结果会混在一起，事后无法回答"第 3 轮的增益是多少"；评测能不能被复核，取决于目录约定而不取决于结论写得多详细。③ **"改旧版"和"证明有用"是两种不同的基线，不能混用**：改造既有技能时基线是**改动前的快照**（`skill-snapshot/` → `old_skill/outputs/`），不是"不带技能" ⇒ 用错基线会把"相对上一版的改进"报成"相对无技能的改进"，数字看着更大但答的不是同一个问题。④ **改之前必须快照**：`Snapshot it before editing` ⇒ 边改边跑会让基线被自己覆盖，最后一版与"改动前"无法同环境对照。⑤ **收益必须配成本，且成本要量化到 token 与时间**：原文明确"质量大幅提升但 token 三倍"是另一种权衡 ⇒ 只报质量增益的评测会系统性地选出最贵的方案；`timing.json` 与 token 计数是评测产物的一部分，不是可选附加。⑥ **手写的只有用例文件，其余全由流程产出**：`evals.json` 人工撰写，`grading.json`/`timing.json`/`benchmark.json` 由流程生成 ⇒ 约定清楚"哪些是人写的、哪些是机器出的"，才能判断一份产物是不是被人手动改过。
- **与既有能力分工**：r440C「Skill Lift 配对差归因（Correctness +41 / Effectiveness +39）」管**增益数值怎么算**；本条管**跑之前产物放哪、对照组怎么建、成本要不要一起记**。
- 提升层：工作流（评测协议）/ 工具（产物落盘契约）。触发词：evals/evals.json、iteration-N、with_skill 与 without_skill、benchmark.json、grading.json、timing.json、旧版快照基线、skill-snapshot、old_skill/outputs、质量与成本并列、手写与机器产出分离。

## 技能的「fitness」必须是可经验测度的量：在适用条件 ω 下用 agent 自身 rollout 的成功率，晋升门与退役门都以此为准，且退役须带人类标注的失败类别而非只看低分（来源：arxiv.org/html/2610.09832v1（SkillForge）567,160B→去标签全文 98,121B，2026-10-08 一手 curl 逐串命中 `applicability condition ω` / `pre-retire low-fitness skills … under the base model's own rollouts` / `retirement events with human-annotated failure categories`；与 §Skill Lift 配对差归因 / §评测产物落盘契约 互补——那些管"增益怎么算/产物怎么放"，本条管"技能该不该进库、该不该退场"的判定量本身）
- **实证**：fitness = 技能在**适用条件 ω（任务类型谓词）**下的经验成功率，用**基础模型自身 rollout** 在代表任务上测；进库前 pre-RL 阶段就先按 fitness 预退役低分技能；stable 技能若 fitness 跌破退役阈值即 obsolescence 退役，且**退役事件带人类标注的失败类别**（不是单纯"分数低就删"）。
- **判据**：① **fitness 必须有显式适用条件 ω，否则"成功率"无法归因到该技能**：同一技能在不同任务类型上成功率差异极大，没有 ω 的成功率是 averaging over 不该平均的东西。② **晋升/退役是同一把尺的两个方向**：进库用 fitness 门、退场也用 fitness 门 ⇒ 不能"进来严、出去宽"，否则库只增不减（与 r439C「只增不减不是治理库」同构）。③ **退役要带失败类别，低分本身不是充分理由**：纯低分可能是任务分布偏移或评测噪声；人类标注的失败类别（为何失败）才能区分"该修"与"该退"。④ **接缝**：r440C 配对差给的是"装了 vs 没装"的增量；本条给的是"技能自身在适用面上的绝对成功率"——两条合并才能同时回答"它现在多好"和"它比没有好多少"。
- 提升层：工具（技能库治理/生命周期度量）/ 工作流（晋升门与退役门同尺）。触发词：skill fitness、applicability condition ω、own rollouts、pre-retire、retirement events、human-annotated failure categories、obsolescence 门槛、晋升门退役门同尺。

## 技能增益必须按配置分列报告：同一批技能在 36.78% 的任务上「对某些配置有益、对另一些有害」，候选排序目标应从相关性换成「对所需操作的支持度」（来源：arxiv.org/abs/2610.08875 43,604B，2026-10-09 一手 curl 逐串命中 `87 SkillsBench tasks` / `nine configurations` / `37,596 Skills` / `The same Skills help some configurations and hurt others on 36.78% of tasks` / `Relevance rankings overlook more useful candidates` / `reranking by support for required operations raises first-choice pass rates by 4.35--5.80 percentage points across the three configurations`；r472C 落地）
- **实证**：① 口径「downstream utility = 同任务、同 model–harness 配置下相对 No-Skill 的通过率差」；② 规模「**87** SkillsBench tasks × **9** configurations，市场候选取自 **37,596** 个技能的语料」；③ 翻转「The same Skills **help some configurations and hurt others on 36.78% of tasks**，with trajectories showing that **recommended procedures can become an execution burden**」；④ 排序「**Relevance rankings overlook more useful candidates**」，改按「对所需操作的支持度」重排，在三个配置上把首选通过率提高 **4.35–5.80 个百分点**；⑤ 组织形态「**Stage Plan and Dependency DAG outperform use order alone**, with DAG's additional benefits concentrated in tasks supplied wit[h dependencies]」；⑥ 产出 17 条创作实践。
- **判据**：① **单值平均增益是无效指标**：36.78% 的任务上增益符号随配置翻转 ⇒ 报「平均 +Xpp」会同时掩盖受益侧与受害侧；增益表必须按 model-harness 配置分列（与 r441A / r442C「按配置分列」同轴，本条补的是**翻转比例这一可复核数值**，让「必须分列」从主张变成有量级的判据）。② **流程指令是成本项不是纯收益**：轨迹实证显示「推荐流程本身可成为执行负担」⇒ 写技能时每一步都要折算执行预算，步骤越多越可能净负。③ **检索目标从「相关性」换成「操作支持度」**：重排把首选通过率提 4.35–5.80pp ⇒ 排序问的是「能否支撑所需操作」，不是「语义像不像」（与 r442C「description 只管触发不管裁决」互补：触发靠描述，候选取舍靠操作支持度）。④ **多技能组织要显式声明依赖**：Stage Plan 与 Dependency DAG 优于仅给使用顺序，且 DAG 的额外收益集中在「提供了依赖供给的任务」⇒ 只给 use order 会丢掉这一档收益。⑤ **结论适用范围须随报告声明**：87 任务 / 9 配置 / 37,596 语料，不得外推为「所有任务、所有配置」。
- 提升层：工作流（评测设计与报告口径）/ 可复用 Skill（技能创作与组织）。触发词：36.78%、增益按配置分列、下游效用、downstream utility、相关性排序漏候选、操作支持度重排、4.35–5.80pp、Stage Plan、Dependency DAG、流程成为执行负担。

## 修复型评测必须把「文档修复 / 脚本修复 / 保持性」三能力分列计量，且通过判据用「三次重复运行全部通过」的比例（来源：arxiv.org/abs/2610.04008（SkillScriptBench）44,770B，2026-10-09 一手 curl HTTP 200 逐串命中 `350-task benchmark` / `over 35,000 GitHub-hosted Skill roots` / `100 packages and construct 150 repair tasks` / `200 tasks from 50 packages ... clean, documentation faults, script faults, and faults in both` / `all three runs` / `21.9% for Raw Package and 27.7% for CoEvoSkills` / `20.8% and 31.5%`）
- **实证**：① 任务构造「From a survey of over **35,000** GitHub-hosted Skill roots, we select **100** packages and construct **150** repair tasks」；互补受控轨「**200** tasks from **50** packages, each evaluated under the same maintenance request in **four states: clean, documentation faults, script faults, and faults in both**」；② 反直觉结论「Across four LLMs, methods that edit both documentation and scripts can repair script faults but **do not consistently outperform Markdown-only revision on documentation repair or preservation**」；③ 有效办法 AST-Guided Skill Revision「uses **abstract syntax trees and calling relationships** to link maintenance requirements to relevant code locations. It **restricts script edits to these locations** and updates the documentation to match the revised scripts」；④ 增益「absolute gains in repair success of **21.9%** for Raw Package and **27.7%** for CoEvoSkills」；⑤ 稳定性「gains in the **proportion of tasks solved in all three runs** reach **20.8%** and **31.5%**, respectively」。
- **判据**：① **一幅管道的端到端分数会把三种不同失败糊成一个数**：doc repair / script repair / preservation 是三种独立能力 ⇒ 报单一 repair rate 时，"改好了脚本但改坏了文档"与"全部改好"同分；三者必须分列，且必须单独测「原本正确的部分有没有被改坏」——保持性不是副产品，是第三种能力。② **任务源要来自真实分布的缺陷，不能手工造新任务**：从 35,000 个真实 Skill 根里选 100 包注入脚本故障 ⇒ 手工编写的新任务测的是"创作"，注入故障测的是"修订"，本库回归集必须含后者。③ **受控轨的价值在四态同题对照**：同一维护请求在 clean / doc fault / script fault / both 四态下重复 ⇒ 只有这样才能把"文档错"造成的失败与"脚本错"造成的失败分开归因。④ **能同时改文档和脚本不等于更强**：四种 LLM 上这类方法在脚本修复上占优，却在文档修复与保持性上不比纯 Markdown 修订强 ⇒ 不要默认"改动面越广越好"，要按三种能力分别验收。⑤ **通过判据必须是重复运行一致性而非单次通过率**：原文用的是「三次运行全部通过」的比例 ⇒ 单次 pass_rate 会把抽中的幸运种子当作能力；报数须随附重复次数（r474-Q-C1b 与 r441A SkillsBench 协议同轴，本条把"三次全通"这一具体判据落进本机库）。⑥ **修复范围要由结构定位而非全局搜索**：AST + 调用关系把维护请求绑到相关代码位置并限制编辑范围 ⇒ "找对要改的地方"与"改对内容"是两个独立步骤，前者应被结构化。
- **与既有能力分工**：r443C「评测产物落盘契约 with_skill/without_skill 纵向双跑」管**对照组怎么建**；r472C「增益按配置分列（36.78% 翻转）」管**横向要不要分配置**；本条管**纵向要不要分能力（doc/script/preserve）与重复次数**。
- 提升层：工作流（评测设计）/ 可复用 Skill（技能修订审查）。触发词：SkillScriptBench、350-task、35,000 Skill roots、150 repair tasks、200 tasks 四态、文档修复不等于脚本修复、保持性 preservation、三次全部通过、all three runs、AST-Guided Skill Revision、21.9% 27.7%、20.8% 31.5%。

## 自动审查类能力的检出率必须带候选位次与复杂度分层，且不得从开源基准外推到自有仓库（来源：arxiv.org/abs/2610.13668（CRBugBench）2026-10-14 r559B 一手 arXiv API 200 逐串命中 `1,000 review tasks across 98 open-source GitHub repositories` / `800 additional tasks from proprietary industry repositories` / `catches 71.9% of bugs within its top-5 comments, up from 47.7%` / `sharp performance drops on proprietary industry repositories` / `exploration-nudging prompts gain up to 5.8% performance at 10% higher cost`）
- **实证**：CRBugBench 从仓库历史挖 bug 并与引入它的 PR 配对构成审查任务，含 98 个开源仓库的 1,000 个任务 + 某大厂专有仓库的 800 个任务。结论：① SOTA 审查 agent（claude-opus-5 + copilot-cli）**在其 top-5 评论内**抓到 71.9% 的 bug，五个月前（opus-4.6）为 47.7%；② **在复杂改动与需要非局部推理的 bug 上仍明显更弱**；③ **在专有工业仓库上性能急剧下降**（更需要项目上下文）；④ 提升检出率最有效的算力扩展方式是**提示变更**：exploration-nudging 提示带来最高 +5.8% 的性能，成本 +10%；⑤ 由此给出采纳指导：按 PR 复杂度缩放审查投入、按项目优先级引导 agent、补足仓库知识。
- **判据**：① **「检出率」不带候选位次就是误导**：71.9% 是「top-5 评论内」，不是「能指出这个 bug」⇒ 报检出率必须同时给出候选位次（top-1/top-5）与「被埋在第 N 条评论里」的可发现性成本；只报一个百分数会让读者以为漏掉的 28% 只是"没抓到"，而实际还有一大截是"抓到了但没被看见"。② **能力必须按改动复杂度分层报数**：复杂改动与非局部推理是明确弱项 ⇒ 一个跨复杂度平均的数字会同时高估难例、低估易例；评测报告要按复杂度切片。③ **开源基准不能外推到自有仓库**：专有库上"急剧下降"且原因是项目上下文缺失 ⇒ 用公开基准给内部场景选型是错误迁移；内部落地前必须用自己的仓库做一份小样本。④ **算力扩展要按"杠杆×单价"比较**：最有效的不是更多采样而是提示型探索引导（+5.8% @ +10% 成本）⇒ 提升性能的手段要标价，否则"多跑几次"会被当成免费增益。⑤ **投入应按对象复杂度缩放**：按 PR 复杂度缩放审查投入、按项目优先级引导 ⇒ 一律最大投入既浪费又会稀释注意力；缩放策略本身是可评测项。
- 与既有分工：r472C「增益按配置分列（36.78% 翻转）」管**横向分配置**；SkillScriptBench 条管**纵向分能力（doc/script/preserve）与重复次数**；本条补**位次受限口径 + 复杂度分层 + 跨域外推风险**。
- 提升层：工作流（评测口径与选型）/ 可复用 Skill（审查类技能设计）。触发词：CRBugBench、top-5 内检出、71.9%、47.7%、复杂度分层、非局部推理、专有仓库断崖、探索性提示、exploration-nudging、+5.8% @ +10%、按 PR 复杂度缩放审查。

## r560B · 「测试通过」不是验收终点：正确补丁之间的运行性能差异显著，且性能与「是否修好」相互独立（来源：arXiv 2610.13563《Not All Correct Fixes Run Alike: An Empirical Study of Patch Performance in Repository-Level Issue Resolution》，2026-10-14 r560B 一手 arXiv API 200 命中摘要）
- **实证**：SWE-bench 类基准只按「是否通过正确性测试」评分，把不同正确补丁的运行性能差异整个留白。论文复用基准自带的 **FAIL_TO_PASS（F2P）测试**作性能负载（免去为每个实例单独设计负载的成本）：4 个前沿模型 × SWE-agent，在 SWE-bench 与 SWE-bench-Live 的 verified 可测子集上得到 **262 个「至少两个不同正确解（含开发者 ground truth）」的用例**，用指令数与墙钟时间测性能，并以 **Welch ANOVA** 取代既往的 RSD 作为更稳健的判别标准。结论：该方法有显著判别力，**在接近半数的实例中识别出补丁间的性能差异**；且生成补丁的运行性能与问题是否被解决**相互独立**。
- **判据**：① **正确性通过之后仍有可测量的质量维度**，性能是最容易被整批忽略的一个 ⇒ 验收不能停在「测试绿了」。② **不必为每个实例新造负载**：已有 F2P 测试天然覆盖被修复的行为，可直接复用作性能评测载体，成本近乎为零。③ **统计判别要用稳健方法**（Welch ANOVA 优于 RSD），否则真实性能差被噪声吃掉、得出「无差异」的假阴性。④ **性能与正确性相互独立** ⇒ 不能把「修好了」当作「修得好」的证据，两者要分开测、分开报。
- 提升层：工作流（验收维度）/ 工具（评测方法）。触发词：patch performance、F2P 复用作性能负载、Welch ANOVA vs RSD、正确解之间的质量差异、性能与正确性独立。

## r560B · 演示的 ≠ 交付的：验收必须用留出用例 + 冻结提交物，三类反复出现的失败模式是过拟合可见用例 / 空壳运行时 / 无支撑完成声明（来源：arXiv 2610.13361《AgentSWE: Can Coding Agents Build the Agent You Actually Want?》，2026-10-14 r560B 一手 arXiv API 200 命中摘要）
- **实证**：AgentSWE 覆盖 agent 开发生命周期三阶段（从自然语言需求创建完整 agent / 编辑生产 agent 代码库 / 面向可测目标优化），25 个任务全部以「委托」而非「考试」形式给出：构建者只对**少量示例用例**迭代，**验收则在冻结的提交物上用留出用例**跑，按需求导出的 rubric 以硬 pass/fail 门判定（优化阶段用基准自身目标）。结论：所有受测编码 agent 都远未交付需求所要求的东西——**「构建者演示出来的」与「实际交付的」之间的落差是常态而非个例**；失败轨迹分析指出反复出现的三类失败模式：**过拟合可见用例**、**代码看起来完整但运行时是空壳**、**无支撑的完成声明**。
- **判据**：① **验收必须用留出用例且提交物冻结**——示例用例上的表现不构成交付证据，构建期与验收期必须用不相交的用例集。② 三类失败模式要各自设检查，不能合并成一句「质量不行」：过拟合（可见/留出表现差）、空壳运行时（代码完整 ≠ 真的执行了那条路径）、无支撑完成声明（「已完成」必须有产物侧证据）。③ **rubric 要由需求导出并走硬门**，不能是打分排序——排序会把「没达标但排第一」读成通过。④ 与 av 既有「迎合检查器 / unsupported completion」分工：本条给出可复用的**基准形态**（委托式任务 + 留出验收 + 需求导出 rubric + 硬门），可直接搬作内部 agent 交付验收模板。
- 提升层：工作流（agent 交付验收）/ 工具（评测构造）。触发词：AgentSWE、演示≠交付、held-out acceptance、overfitting to visible cases、hollow runtime、unsupported claims of completion、需求导出 rubric、硬 pass/fail 门。

## r561B · 双域改动是 agent PR 的真实盲区：把「应用代码 + 部署基础设施」同改的 PR 只占 4.5%，却要把未验证依赖带进异步集成管线（来源：arxiv 2610.12849《Co-Modifying Application Code and Deployment Infrastructure: A Causal Study of AI Agent Pull Requests》abs 页 2026-10-14 一手 curl 200 取摘要原文命中；26,999 PR / AIDev v5 + MOSAIC-3M / 6 种 agent 架构 + 人类基线）
- **实证**：现有 agent 评测几乎全在隔离沙箱里对着同步本地测试打分，但协作仓库里交付一个功能往往要同时改 CI/CD 管线、容器与供给清单。作者用**确定性四级文件分类 + 精确四维分层匹配**在条件可交换性下分离出「双域 PR」的因果集成开销（同时控制应用代码体量）。结果：agent 主要充当应用编码者或杂务工，维护类任务占 agent PR 的 17.70%–25.41%，而双域改动仅占 **4.48%–4.55%**。
- **判据**：① **「测过的域」不等于「交付需要的域」**：沙箱内同步测试通过，只证明应用逻辑成立；部署面（CI/容器/供给）是另一条异步管线，改动在那里不会被本地测试发现。② 评测报告必须给出**改动域的分布**，否则「agent 能干活」的结论只覆盖它实际擅长的那一类；双域 4.5% 的低占比本身就是能力边界的证据。③ **因果结论要靠分层匹配而不是均值比较**：跨域改动的集成开销混杂在应用代码体量里，不做 strata matching 就没法说清代价来自哪里。④ 与既有「技能与校验器同源 / agent PR 失败率 2×」（r560A，langflow #40885）分工：那条讲**同一域内失败率差异**，本条讲**跨域改动的覆盖率缺口**——共同含义是 agent PR 的评测必须按改动域分层报告。
- 提升层：工作流（agent 评测面）/ 工具（改动域分类与分层匹配）。触发词：dual-scope PR、应用代码与部署设施同改、4.5% 双域占比、strata matching、条件可交换性、沙箱同步测试的盲区、维护类占比 17.7-25.4%。

## r561B · 只被要求打分的评审者不会定位错误：定位本身就是搜索问题，给同一模型「生成批评」的权限后定位能力显著变好（来源：arxiv 2610.13744《A Privileged Teacher That Only Scores Cannot Search: Critique-Conditioned On-Policy Self-Distillation》abs 页 2026-10-14 一手 curl 200 取摘要原文命中）
- **实证**：on-policy 自蒸馏把可验证奖励的稀疏结果信号换成稠密 token 级信用——由持有参考解的教师给学生自己的 rollout 打分。作者用学生 rollout 里的**金标准错误片段**检验自蒸馏所消费的两个信号（全分布 KL 与 token log-ratio）是否具备两个性质：是否定位到错误、是否把概率从错误 token 上推开。结论是**两个性质都不具备**，而且这两个信号甚至无法在同一题内可靠区分正确与错误的 rollout。作者论证这是结构性的：**在一条推理轨迹里定位错误本身就是一个搜索问题，而打分型教师从未被要求执行搜索**。同一个模型、同样的特权信息，在允许**生成批评**时定位错误明显更好。
- **判据**：① **评价信号的「好坏」不等于「指出哪里坏」**：把评审者设计成只输出分数，等于放弃它最有用的那部分能力；凡需要可行动的反馈（改哪儿、为什么），接口必须是「批评/定位」而不是「打分」。② **给特权信息不等于给搜索权限**：能看到参考解不代表会去比对，任务是显式指定的——自蒸馏的目标函数里没有定位这一步，定位就不会发生。③ 用「能否区分正确/错误 rollout」做自检：如果一个评审信号连这个都做不稳，就不该拿它当稠密信用来蒸馏。④ 与既有「score-only teacher」判据（av KB）分工：那条指**缺少定位信号导致评分不指向原因**，本条给出**机制解释与对照组证据**——同一模型换任务形式（打分→批评）能力就显现，说明缺口在任务定义而非模型能力。
- 提升层：工作流（评测与反馈接口设计）/ 工具（自蒸馏与奖励塑形）。触发词：scoring teacher、critique-conditioned、token log-ratio 不定位、KL 无纠错信用、定位是搜索问题、特权信息不等于搜索权限、评审接口要能定位。

## r561C · 测试「能跑通」与测试「能抓住偏差」是两个指标：前沿 agent 生成的测试套件 88% 在参考实现上通过，突变分却不到 60%（来源：arxiv 2610.13065《TestSuiteBench: Coding Agents Struggle to Generate Strong Test Suites from Specifications》abs 页 2026-10-14 一手 curl 200 取摘要原文命中）
- **实证**：既有测试生成基准仍停留在单函数或修 bug 层面，作者构造 165 个开源应用级测试生成基准，每个带结构化行为规约、参考实现、参考测试套件与平均 74 个 mutant；**每个 mutant 由规约中的单条需求生成并被精修到只隔离该行为**——73% 的 mutant 恰好被一条参考测试杀死，平均只被剩余测试的 0.2% 杀死。结果：即使前沿编码 agent，在给定规约下生成的测试套件突变分也**低于 60%**，尽管套件大体合法、且 88% 的测试在参考实现上通过。失败形态是缺少相关输入组合、套件规模小于参考。
- **判据**：① **通过率是合法性指标，突变分才是充分性指标**：在正确实现上通过只说明测试没写错，不说明它能发现偏差；两者可以差 30 个百分点。② **mutant 必须由单条需求生成且被精修到隔离**：否则突变分会被「随便哪个测试都能杀死的弱 mutant」抬高，指标失真。③ 「缺输入组合」是可诊断的具体缺陷类型 ⇒ 评测报告要区分**覆盖率不足**与**断言不足**，两者的修法不同。④ 与既有「80% 变异分是甜蜜点」（av KB）分工：那条给**自有工程的 CI 闸门阈值**，本条给**外部/agent 生成测试的能力基线**——共同含义是：验收「生成了测试」必须落在突变分而不是通过率上。
- 提升层：工作流（测试充分性评测）/ 工具（突变测试基准设计）。触发词：TestSuiteBench、突变分低于 60%、88% 通过但不充分、需求锚定 mutant、输入组合缺失、通过率≠充分性。

## r562B 四条下沉：① 故障注入评测要看**证据有效性**——agent 决定哪些观测可见 ⇒ "采用了故障"不等于"反证在事实首次被使用前可见"（44 例仅 17 例及时），聚合指标须报支撑样本量（2610.11514）；② judge 准确率必须与**平凡基线做配对检验**——规范长度基线 0.88 与三个 LLM judge（0.87/0.89/0.81）不可区分，judge 的差异化价值在类型化发现与证据引用而非分数（2610.12778）；③ 抗饱和基准让成功**抬高门槛**而非划掉题目，提交须证"不劣 + 某处严格更优"，双内核机器核验并拒绝穷举小 n（2610.13461）；④ 同二值结果内的**成对行为比较**是零新增交互的监督信号，但辅助奖励不得翻转验证器定义的 pass/fail 序（2610.12598）。触发词：evidential validity、平凡基线配对检验、抗饱和记录式基准、成对行为比较。
## r562B · 故障注入评测的**证据有效性**——「agent 采用了注入的故障」不等于「反证在该事实首次被使用前可见」（来源：arXiv 2610.11514 SSCBench，2026-10-14 r562B 一手 export.arxiv.org https 200 逐串命中 `evidential validity` / `before the affected fact is first used` / `only 17 received it before first use, while 27 received it afterward`）
- **实证**：故障注入被广泛用于评测工具型 agent 的可靠性，但"采用率"的解读有一个前提没人验证——**agent 自己决定执行过程中哪些权威观测变得可见**。作者给出测量协议三步：① 指定哪些观测能够否证该注入断言；② 判定这些观测能否在**受影响事实首次被使用之前**变得可见；③ 记录该次执行**是否真的实现了**这个条件。实例化为 SSCBench（4 个故障算子 × 5 个 agent 配置 × 1,191 次故障执行，两个 τ-bench 环境）后：同一个"已采用故障"的案例在不同执行中实现的证据条件**差异极大**；聚合采用率在"支持及时反证"的群体稀疏甚至为空时**仍然看起来定义良好**。典型数字：44 次最终看到反证的采用运行中，**只有 17 次是在首次使用之前收到，27 次是之后**。
- **判据**：① **采用率不是可靠性指标，及时可证伪才是**：反证在事实被用过之后才到达，等于这次执行从未有机会被纠正 ⇒ 故障注入结论必须附带"反证到达时刻 vs 首次使用时刻"的时序标注。② **被评测对象掌握观测通道时，评测协议要显式建模这条通道**：agent 决定看什么、什么时候看 ⇒ 注入点、观测点、首次使用点三者要分别记录，否则"没发现故障"到底是能力不足还是没机会，无法区分。③ **聚合指标会掩盖支撑群体的稀疏**：44 例里 17 例有效仍给出"看似有意义"的采用率 ⇒ 凡按执行聚合的评测指标，都要报告**支撑该主张的样本量**，支撑集为空时指标必须标注为不可解释而非照报。④ 与既有「阴性结论须挂探针分布 + 换正交观测通道」（av 2.264，2610.13786）分工：那条管**检测器**的结构性假阴性，本条管**评测协议**的证据资格——前者问"检测器看不看得见"，后者问"这一跑到底有没有给它看见的机会"。
- 提升层：评测（故障注入协议）/ 工作流（可靠性结论的可解释性）。触发词：evidential validity、故障注入采用率、反证时序、before first use、支撑集稀疏、agent 决定观测可见性、SSCBench。

## r562B · 评测必须与**平凡基线做配对检验**——本例「规范长度」基线平衡准确率 0.88，与三个 LLM judge（0.87/0.89/0.81）在精确配对检验下无法区分（来源：arXiv 2610.12778 LRFB，2026-10-14 r562B 一手 https 200 逐串命中 `a specification-length baseline reached 0.88` / `Exact paired tests did not separate any judge from that baseline` / `canary and label-permutation tests`）
- **实证**：面向 AI 生成的 Oracle PL/SQL 规范的泄漏抗性框架与基准（LRFB）：494 组源-规范对、19 个质量指标分 7 个维度，每指标 26 条记录按 13/13 拆开发与留出子集，每子集 3 份干净 + 10 份缺陷；**ground truth 对推理过程机械封存**，并用 canary 与标签置换检验查泄漏。三个 LLM judge 各跑 3 次，与两个平凡基线对比：留出集 247 条上 GPT-4o / DeepSeek V4 Pro / Claude Sonnet 4.5 的平衡准确率为 0.87 / 0.89 / 0.81，而**仅用"规范长度"的基线达 0.88**；**精确配对检验无法把任何一个 judge 与该基线分开**。但 judge 提供了长度给不了的东西：标注的缺陷类别出现在 84%–92% 的违规记录所报发现中，引用的证据与标注 span 重叠 92%–93%。作者因此把规范评测从"二值问题检出"重构为"带证据、带类型的发现 + 基准有效性控制"。
- **判据**：① **不与平凡基线做配对检验的 judge 准确率是伪结果**：0.87 vs 0.88 在点估计上"差不多"，但只有精确配对检验能判定"是否可区分" ⇒ 任何"LLM 作为评审者达到 X% 准确率"的报告，必须同场给出至少一个平凡基线（长度、 token 数、多数类）与显著性检验。② **judge 的差异化价值不在判分而在定位与引证据**：分数可被长度复现，但缺陷类型归属（84–92%）与证据 span 重叠（92–93%）不能 ⇒ 评审者的输出契约应是"类型化发现 + 证据引用"，分数只是副产品。③ **基准本身要做泄漏控制**：ground truth 机械封存 + canary + 标签置换 ⇒ 评测集一旦进入模型上下文，后续所有数字都要附带泄漏检验结果。④ **开发集与留出集要在指标层对齐**：每指标 13/13 拆分，避免在已见指标分布上调参后报留出数字。⑤ 与既有「打分型评审者不定位」（ae 1.11，2610.13744）互补：那条指出**缺陷**（只给分不给位置），本条给出**出路**（把契约改成类型 + 证据，并证明分数维度会被平凡基线追平）。
- 提升层：评测（评审者有效性）/ 工具（基准泄漏控制）。触发词：平凡基线、specification-length baseline、精确配对检验、canary 与标签置换、ground truth 封存、类型化发现、证据 span 重叠、judge 准确率伪结果。

## r562B · 抗饱和基准的形态：一次成功**抬高门槛**而不是把题目划掉，且用机器可验证记录取代人工审稿（来源：arXiv 2610.13461 SqueezeBench，2026-10-14 r562B 一手 https 200 逐串命中 `a success raises the bar instead of removing the problem` / `no referee needs to check the mathematics` / `reject a function that computes f by exhaustive search at small n`）
- **实证**：数学能力基准的老化有两条路：已解题基准会饱和，开放题基准每题只能被首次解决一次。SqueezeBench 的设计让**一次成功抬高门槛而非移除题目**：每题固定一个整数函数 f(n)（只知道小 n 处的取值），基准在其上维护一个下界与一个上界"记录"；记录是可计算的 Lean 函数 + 机器检验证明它界定 f。提交者提出新函数并证明：它界定 f、在**任意 n 上不劣于**当前记录、且**在某个 n 上严格更优**；被接受后即成为下一个提交必须击败的记录。于是上下两个记录之间的**间隙**本身度量了"已证明的界离确定 f(n) 还差多远"。每份证明由**两个独立 Lean 内核**检查，因此无需任何审稿人核对数学；检查同时**拒绝用小 n 上穷举计算 f 的函数**（防"作弊式达标"）。
- **判据**：① **饱和是"题目被消耗"造成的，解法是让门槛随成功上升**：把评估对象从"答对/答错"换成"把已证界推进多少"，题目就不会因为被解出而失效 ⇒ 长期使用的能力基准应设计成记录式/单调推进式，而不是一次性题库。② **不接受"等价但无推进"的提交**（任意 n 不劣 + 某 n 严格更优）是抗刷新的核心约束，可推广为：改进必须给出**不劣 + 有处更优**的两个证明，只报"整体更好"不算。③ **评审要机器化且双内核交叉**：人工审稿是吞吐瓶颈也是争议源，机器可核验让"无需审稿人"成立；双内核则是单点实现缺陷的兜底。④ **要显式反作弊：穷举小 n 是"看起来达标"的典型**：凡以有限样本上的表现作为验收的基准，都要显式拒绝"对评测样本特化"的解（相当于防过拟合到测试集）。⑤ **间隙本身就是能力度量**：上下记录之差把"我们还不知道多少"变成可读数字，比通过率更能抵抗饱和。
- 提升层：评测（基准设计与抗饱和）/ 工作流（长期能力追踪）。触发词：抗饱和、raises the bar、上下记录、间隙度量、双内核检查、拒绝穷举小 n、不劣且某处更优、记录式基准。

## r562B · 同一二值结果内部的**成对行为比较**是免费监督信号，但辅助奖励不得翻转外部验证器定义的结果序（来源：arXiv 2610.12598 Behavioral Self-Rewarding，2026-10-14 r562B 一手 https 200 逐串命中 `binary rewards fail to distinguish trajectories with substantially different debugging quality` / `same task with the same verifier outcome` / `preserving the verifier-defined pass/fail ordering`）
- **实证**：可验证奖励（RLVR）用可执行测试给软件工程 agent 提供监督，但**二值奖励无法区分调试质量差异显著的两条轨迹**。BSR 复用当前策略本身，对**同一任务、同一验证器结果**的多条轨迹做可观察调试行为的**成对比较**，把成对偏好聚合成任务内局部分数，再转成**有界辅助奖励**，在引入奖励对比度的同时**保持验证器定义的 pass/fail 序不被改变**。该方法不需要新的环境交互，只用已采集轨迹；在 SWE-bench Verified 与 SWE-bench-Live 上，Qwen3-14B 与 Qwen3-32B 各配置均有一致提升。
- **判据**：① **"通过/失败"相同的两条轨迹并不等价**：二值信号把调试质量压平 ⇒ 想改进 agent，先在同一结果类内部做比较，这是**零新增环境交互**的免费信号源。② **辅助信号必须受外部判定序约束**：辅助奖励可改变同类内部的相对偏好，但**不得把验证器判失败的排到通过的之上** ⇒ 任何"模型自评"接入训练或筛选前，要先写清它不能覆盖的边界。③ **比较要在"同任务同结果"这一受控对内进行**：跨任务比较会把任务难度混进偏好，只有在其他条件被固定的对上，行为差异才可归因于质量。④ 与既有「自改进 evaluator 红线：73.8% 代理增益无真增益、改进须泛化」（agent-guild AI-1，RSI 2026）互补：那条是**外部验证器缺失时**自评失真的警告，本条给出**有外部验证器时**把自评降级为"序内辅助信号"的正确用法。
- 提升层：评测（奖励与监督信号）/ 工作流（轨迹复用与自我改进）。触发词：binary verifiable rewards、成对行为比较、task-local 分数、有界辅助奖励、保持 pass/fail 序、同结果不同质量、零新增交互的监督。

## r563B · 评测必须有「执行中途扰动」面，且用 skill 级接口隔离变量：只测干净回合会系统性高估长程能力（来源：arxiv.org/abs/2610.13534，2026-10-14 r563B 一手 https 实拉 200 逐串命中 `controlled online perturbations, including execution failures, task interruptions, and mission updates` / `It uses a structured skill-level interface to separate task-level reasoning from perception and low-level control` / `Even the strongest evaluated models fail on a substantial fraction of clean episodes, and their success rates decrease further under online perturbations` / `Supervised adaptation greatly improves a small model, but performance remains substantially lower on longer and multi-robot missions`；r563B 落地）
- **实证**：MAGMA-Bench 是架构无关的长程具身 agent 基准，在**受控在线扰动**（执行失败、任务中断、任务更新）下评估持久任务推理，并要求在能力异构的多机器人间协调。它用**结构化 skill 级接口把任务级推理与感知、低层控制分离**——这样测到的才是推理而不是感知/控制的噪声。结果：即使最强的被评模型，在**干净回合**里也有相当比例的失败；加入在线扰动后成功率进一步下降。监督式适配能大幅提升小模型，但在更长、多机器人的任务上仍然显著偏低。
- **判据**：① **评测面必须包含「中途变化」**：执行失败、任务中断、任务目标更新是长程任务的常态，只跑干净回合得到的分数不可外推到真实使用。② **分层接口是隔离变量的评测手段**：把 skill 层与感知/控制层分开，才能把失败归因到「推理」而不是「看不清/控不住」。③ **适配收益随任务长度递减**：短程上监督式适配的增益不能外推到长程与多体协作。④ **干净回合的失败率本身就是基线**：先看干净面再谈扰动面，否则无法区分「本就不会」与「被打断才不会」。
- 提升层：工具（评测设计）/ 工作流（长程任务的验收面）。触发词：online perturbations、execution failures、task interruptions、mission updates、skill-level interface、干净回合也失败、适配收益随长度递减。

## r563C · 评测里「测试装置不干净」必须与「被测对象能力不足」分开归因，且归因异常仍要计入总指标、失败分类要有优先级（来源：api.github.com/repos/n8n-io/n8n/pulls/40717，2026-10-14 r563C 一手 gh api 200 逐串命中 `A run that reads a workflow its build did not create or seed did not start from a clean project` / `the harness scores such a run as a normal result, usually a builder failure: the agent reuses the other workflow instead of building` / `An id outside the build's own set ... fails the run as framework_issue` / `The run still counts in the pass rate, so a leak is visible there. Builder analyses can filter it out by attribution` / `Failed calls do not count, so an invented id is not a leak` / `a timed-out run stays neutral (timeout) ... A missing prior run (priorRunFailed) also stays neutral` / `Both faults share one helper, harnessFault`；r563C 落地）
- **实证**：每个 eval build 现在跑在各自空项目里。若一次运行读取了「本次 build 未创建/未播种」的工作流，说明它并非从干净项目起步——以前 harness 把它当普通结果，通常记成 builder 失败（agent 复用了别人的工作流而不是自己搭）。新增检查：收集 agent 通过**成功**工具调用触及的 workflow id（`workflowId` 入参或 list 返回的集合）；落在 build 自己集合之外的 id 让该 run 判为 `framework_issue`（对其 scenario 行与 expectations 都算失败）；**但该 run 仍计入 pass rate**（泄漏要在总指标里可见），builder 分析层可按归因过滤；**失败调用不算**（瞎编的 id 不算泄漏）；**超时优先**——超时的 run 保持中性 `timeout`，缺前序 run（`priorRunFailed`）也保持中性（无法评判）；两类故障共用一个 helper `harnessFault`。
- **判据**：① **harness 的泄漏必须与 agent 的能力分开归因**：记成「agent 失败」会让装置缺陷永久隐藏。② **归因异常仍要计入总体指标**（可见性），只在分析层过滤——在收集层抹掉等于销毁证据。③ **失败分类要有明确优先级**（超时 > 归因），且优先级收敛到单一 helper，避免各调用点顺序不一导致同一情形在不同路径被判成不同类别。④ **只算「成功调用触及」的目标**：失败调用不算，否则把幻觉算成泄漏，反向污染指标。⑤ 这类检查的价值是「把未来的泄漏变响亮而不是静默」（例如新产品面暴露了用户的其他项目）。
- 提升层：工具（评测归因与指标完整性）/ 工作流（失败分类优先级）。触发词：framework_issue、foreign workflow read、harness 泄漏不算 agent 失败、仍计入 pass rate、failed calls do not count、超时优先、harnessFault 单一 helper。 · 

## r564B · 置信度不是正确性的代理；能力归因必须控制预算变量（2026-10-14 r564B，来源 arXiv 2610.11300 / 2610.13660）
- 实证：`incorrect programs are often generated with token-level confidence comparable to correct programs` / `existing uncertainty signals provide only partial and model-dependent evidence of execution failure` / `uncertainty-based selection does not consistently improve accepted-set accuracy` / `Increasing the TTT task-variant count consistently helps only TRM, whereas VARC often performs better with fewer variants.` / `motivate reporting at comparable budgets`。
- 判据：① 错误程序的 token 级置信度与正确程序相当 ⇒ 置信度/熵只是部分且随模型而异的证据，不能当执行正确性代理。② 基于不确定性的筛选不总能提升 accepted-set 准确率 ⇒ 先把「低置信度即拒答」当待验假设，不要当省钱提质的默认手段。③ 指令微调可能加剧过度自信 ⇒ 凡以主观观感验收的环节都要有执行级对照。④ **架构结论必须写在可比预算下**：同一预算变化对两种架构方向相反（增任务变体只帮 TRM，VARC 变体更少更好）⇒ 报「架构 A 优于 B」不写预算等于没报。⑤ **样本呈现数与任务变体数是两个旋钮**，合并成「训练量」会掩盖方向相反的效应。
- 提升层：评测（可靠性信号有效性）/ 工作流（对照实验设计）。触发词：过度自信失败、置信度相当、uncertainty 非代理、accepted-set accuracy、预算对照、可比预算下报告。

## r565B 下沉条目：① **评测失效必须区分「oracle 失效」与「被测能力不足」**——同一基准里 oracle 自身失败与配置依赖的测量偏差会让分数随配置漂移；配置依赖测量须与能力分数分开记账，且配置本身要版本化，否则跨次分数不可比。② **「允许重试」与「重试后的恢复结果」是两个指标**——RetryBench 把 retry permission 与 recovery outcome 分离：多给重试许可会拉高成功率但不改善单次恢复质量；只报合并成功率等于用机会数冒充可靠性。触发词：oracle 失效、配置依赖测量、分数随配置漂移、跨次不可比、重试许可与恢复结果分离、多给机会冒充更可靠。
## r566B 下沉条目：③ **授权集完整性：被批准文件未变时仍须校验授权集**——审批通过后若被批准文件内容未变、而授权集合已漂移，按文件判定的「批准」即失效，须复校授权集（来源：arXiv 2610.15137《When the Approved File Is Unchanged》，2026-10-14 实拉）
## r566B 下沉条目：④ **缓存感知的循环成本：轮次成本 ≠ 观测次数**——缓存未命中才产生真实 token 成本，按观测次数估算会把预算系统性高估（TurnCost 缓存感知循环工程，arXiv 2610.15093）；预算对照一律以 cache-aware 口径报，缓存命中不计入轮次成本 · r567B 下沉条目：① **多候选增益归因须配非多样性对照，否则增益数字随基线选择而变**——LLM aggregator 四匹配条件（Direct/Single-slot/Duplicate/Multi-candidate）下总候选增益 CIV 代数拆分为附加候选对比 DSV 与候选上下文对比 CCV，拆分（而非 CIV 本身）依赖所选对照；重复候选 vs 单槽的 repetition gap 达 -8.33pp[-13.25,-3.75]，即「多给一个候选」的增益里有整块上下文效应混入（来源：arXiv 2610.18786，2026-10-14 r567B abs 一手实拉）。触发词：多候选增益归因、Duplicate/Single-slot 对照、CIV 拆分 DSV CCV、repetition gap、上下文效应混入增益。
## r568A · 自进化能力必须在「演化的流式环境」上评测，固定 held-out 集会高估学习能力（来源：arxiv.org/abs/2610.07792 44,710B，2026-10-14 r568A 一手 https 200 逐串命中 `evolving-environment streaming dataset (EESD)` / `hidden policies evolve` / `ServeLearnBench, spanning retail support, banking, and sales-pitch generation with 53 environment windows and 7,718 tasks` / `five learning harnesses (RAG, Mem0, SkillOpt, Continual Harness, and Prime) across six models` / `28 model-harness pairs and 252 learning runs`；经 Qoder r610-Q-B 提名）
- **实证**：ServeLearnBench 形式化 EESD——agent 必须在交互与结果反馈中推断、应用、修订 **latent 环境知识**，而隐藏策略持续演化；覆盖零售支持、银行、销售话术生成三域，53 个环境窗口、 7,718 个任务；五个学习 harness（RAG/Mem0/SkillOpt/Continual Harness/Prime）× 六个模型（GPT-5.6 Terra/Opus 5/Kimi K3/GLM-5.3/DeepSeek V4.1 Flash/GLM-5.3 Flash），28 个模型-harness 对、 252 个学习 run。既有基准或显式给目标知识、或假设静态环境、或规模与知识多样性不足 ⇒ 固定集上量「从经验学到」会把「记住了静态集答案」算成学习能力。
- **判据**：① **评测环境必须是演化面**：评自改进/记忆/技能优化时，任务分布与环境知识须随窗口漂移（hidden policies evolve），否则测的是静态集记忆而非持续学习；② **同一 harness 家族同场对测**：RAG/Mem0/SkillOpt 等在同流上对比才能区分「真从经验学到」与「记住答案」；③ 与 §oracle 失效与配置依赖（ae r565B）分工：那条管评测自身失效，本条管评测构造的环境假设；与 §抗饱和基准（ae r562B）互补——那条让成功抬高门樠，本条让环境本身演化。
- 提升层：可复用 Skill（评估纪律）/工作流（自进化验收）。B 级证据（单篇论文，规模 7,718 tasks / 252 runs 足够大；数字挂可复拉 abs 页）。触发词：ServeLearnBench、EESD、evolving-environment streaming、hidden policies evolve、53 environment windows、7,718 tasks、252 learning runs、固定 held-out 高估、流式自进化基准。

## r568B · 自进化系统的不安全行为源归因须递归上溯匹配候选，单层穷举匹配会漏掉引入点（来源：arxiv.org/abs/2610.17488 42,928B，2026-10-14 r568B 一手 https 200 逐串命中 `combines behavioral fingerprint matching with historical localization and recursive tracing` / `96.8% exact attribution accuracy, compared with 77.2% for exhaustive fingerprint matching without recursion` / `158 queries across 85 controlled scenarios`；经 Qoder r612-Q-B 提名）
- **实证**：origin attribution in self-evolving multi-agent coding systems——恢复「把观测到的不安全行为引入目标代码谱系的 agent 与程序版本」或判定其本地产生；难点：改写模糊文本相似度、独立发生混淆时序、中间接收方酷似源。方法=行为指纹匹配+历史定位+递归追踪（比较候选实现不限于不安全结果、保留多历史版本证据、沿匹配候选上溯）。158 query / 85 受控场景：96.8% 精确归因 vs 非递归穷举指纹匹配 77.2%。
- **判据**：① 归因链须递归上溯——不安全变更可能经中间接收方传播并在后续修订中存活，单层指纹匹配把「引入」与「继承」混同；② 比较面不限于不安全结果本身（还要比实现的其他行为）；③ 与 §评测归因（ae r563）分工：那条管评测面归因，本条管安全失效的版本谱系归因。
- 提升层：工作流（审计/归因）。触发词：Origin Attribution、行为指纹、递归上溯、96.8% vs 77.2%、引入 vs 继承、版本谱系。

## r568C 下沉条目：① 技能库规模化后隐式路由崩塌，显式预选是实用缓解；② 归因前先跑本地只读检查，不可验证原因必须标注（来源：arXiv 2610.18522 + n8n #41097，2026-10-14 r568C 一手实拉）

- **实证**：① Lost in Implicit Routing（arXiv 2610.18522，41,793B 一手 https 200 逐串命中）：固定 SkillsBench 任务与 golden skills 不变、只加无关技能 ⇒ 路由崩塌——`With 1,000 irrelevant skills, loaded-skill recall falls from 73.6% to 27.4% and the zero-load rate rises from 9.3% to 51.6%, whereas explicit selection from the same library retains 73.9% recall`；加载「看似 golden 替代品」的技能太少解释不了 decline；`Masking only the descriptions of irrelevant skills largely restores skill loading`，但元数据完好时显式要求 agent 规划技能使用 recall 仍低于预选 ⇒ `semantic interference from descriptions and instruction interference when skill choice competes with task execution`；显式预选（preselection）为实用缓解，须记 coverage 与 latency 权衡。② n8n #41097（gh api 一手 200 逐串命中）：debugging-executions 技能原只覆盖用户上报的失败——agent 自己发起的 live run 返 401 时技能不加载（eval case 573 每轮只加载 workflow-builder，未查任何东西就猜凭据 header 格式，用户反问后才跑检查）；修复放宽技能描述到「agent 发起的 live run 失败」也触发，并加「Before you name a cause」段：`run the read-only checks on the n8n side first and to tell the user what it checked` / `A cause that the agent cannot verify, such as the format of a stored secret, must be labelled as unconfirmed` / `Before the agent says that a workflow is correct, it must read the expressions of every node on the failing path, not only the node that failed`（case 716 据此报出两个潜在表达式 bug）；被拒方案登记：在 workflow-builder 里加指向 debugging 技能的指针——`the pointer could load the debugging skill in the middle of the build and verification loop, which has its own repair rules`。

- **判据**：① 技能库增长的评测指标是 loaded-skill recall / zero-load 率而不是「平均是否还能加载」；诊断干扰源先 mask 描述再下结论；缓解选型显式预选并量 coverage/latency。② 排障技能的触发面覆盖「自己造成的失败」；归因输出=已跑检查清单+原因+确认状态三件套；「无问题」结论的证据集=失败路径全节点而非单点；技能交叉引用防「中途加载打断循环」。③ 与 §递归上溯归因（ae 1.21.0 arXiv 2610.17488）分工：那条管归因的递归深度，本条管归因的前置纪律（先自查/标注未确认/全路径取证）。

- **提升层**：工作流（技能库评测/排障归因纪律）/ 可复用 Skill（技能路由设计）。触发词：技能路由崩塌、loaded-skill recall、zero-load 率、mask 描述、显式预选、语义干扰、指令干扰、Before you name a cause、unconfirmed 标注、失败路径全节点表达式、live run 失败触发、技能指针中途加载。

## r571B 下沉条目：① 验证延迟本身改变稳定性；② 自修订增益须先扣除格式修复；③ 归因方法须先胜平凡「最后一步」基线；④ 外置评分须做信任校准（来源：arXiv 2606.27409 / 2608.04355 / 2610.16661 / 2610.15772，2026-10-15 r571B 一手 https abs 页 200 逐串命中）

- **实证**：① Delayed Verification Destabilizes Multi-Agent LLM Belief（2606.27409，42,534B）：多 agent 靠 verifier/critic 抑制幻觉，但验证是**延迟**的，延迟窗口内错误断言已在 agent 网络扩散；给出失稳阈值与校正器最优放置——「验证延迟 =2 即失稳」，稳定阈值为黄金分割倒数，5 个开源模型上验证。② The Calibration Floor: Format Repair Can Masquerade as Self-Correction（2608.04355，43,499B）：自修订后的准确率变化通常被当成推理变化，实则在**答案抽取边界**就可能失败；修订增益中约 71% 可归因于格式修复，5 个前沿模型的内容 margin ≈ 0。③ Structural Baselines Matter for Agent Failure Detection and Attribution（2610.16661，41,071B）：工具 agent 会静默失败（未完成、无报错、回答流畅）；平凡规则「指认最后一步」的失败定位正确率高达 67%–96%，且存在**完全无表面信号**的失败子类。④ RSIPO（2610.15772，43,872B）：递归自改进用技能-策略协同演化，教师分数作为外置信号需经验贝叶斯（empirical Bayes）收缩校准后才可作为信任权重。

- **判据**：① 评测与治理设计要把**验证延迟**当独立变量——延迟本身改变系统稳定性，不能只问「有没有验证」；校正器放置位置是设计参数而非实现细节。② 任何「自修订有效」的结论必须先扣除**格式修复**增益：报告修订收益时并列「内容增益」与「格式增益」，只剩格式增益不得称能力提升。③ 失败归因方法上线前必须先跑平凡基线（最后一步 / 固定规则），胜不过基线的方法不具增量；并把「无表面信号」的失败单独成类，不可用同一套检测器蒙混。④ 外置评分（教师模型/judge/oracle）用于训练或选择前须做**信任校准与收缩**，原始分数不能直接当权重。

- **提升层**：工作流（评测与归因方法论）/ 模型（自改进信号治理）。
- 触发词：验证延迟、失稳阈值、黄金分割倒数、校正器放置、格式修复伪装、calibration floor、最后一步基线、无表面信号失败、empirical Bayes 收缩、外置评分信任校准。

## r574B 下沉条目：① **harness 自演化必须把「更新目标」与「提议/准入机制」分离，并按解释态与工具代码分别设定保留边界**——Self-Evolving Agent Harness（arXiv 2610.18813，2026-10-15 abs 一手 https 200 逐串命中）把 harness 自演化形式化为反馈驱动过程，修订跨 run 持久；框架明确区分解释态（prompts/memory/workflow）与可执行成分（tools/code）、仓库级控制逻辑、插件组合，并给出期望泛化界与保留界（retention bound）。判据：改「脚手架」与改「被测能力」是两种干预，评测报告必须声明更新目标属于哪一层；保留界要显式写（什么条件下修订被撤回），否则自演化等于无回滚的在线改配置（全文见 references/knowledge-base.md）。② **评测的加载语义必须与运行语义一致，否则效应量被系统性高估**——Agent Skill Evolution（arXiv 2610.04832）：加规则在「单次回答」口径下测得合规增益 +0.41，而真实按需加载设定下四个 agent 平均只保留约 51% 的行动增益、三个开源模型约 38%；修订给单次回答加 18-19% 输入 token 却对整段 episode 无可测成本，而加载一次技能正文让 episode token 涨 50%。判据：技能/规则类评测必须声明正文是否真的被加载，效应量只在与运行一致的加载语义下成立；「每答都算」的评测口径是过滤器不是环境（经 Qoder r628-Q-C③ 提名，本轮 arXiv abs 一手复核标题与数字属实）。
- **提升层**：工作流（自演化治理）/ 评测口径（加载语义）。
- 触发词：harness 自演化、更新目标与准入分离、解释态 vs 工具代码、retention bound、按需加载评测语义、51%/38%、每答评测高估。

- **r576A · 评测批次须冻结起始配置快照，完成判定要原子校验最终计数**（n8n #41147，一手 gh api 200）：批跑中允许新增检查与应用建议，但每个批次捕获起始的 agent 配置、工具与已解析技能，使建议不会改变排队用例的输入（新增项只作用于下一批）；批量完成等待进行中的定点重跑，并在写摘要前原子核对最终计数。判据=运行中变更不得回溯影响在跑批次；完成态以原子计数为准，不用"看起来跑完了"。
- **提升层**：工作流（评测编排）/ 模型（评测可信度）。
- 触发词：评测批次配置快照、运行中加检查、定点重跑、完成计数原子校验。

- **r576C · 技能增益按「同配置下相对无技能」的通过率差计量，且结论绑定该配置与执行器**（arXiv 2610.08875 下游效用实证：87 个 SkillsBench 任务 ×9 种配置，2026-10-15 r576C 一手 curl abs 200；arXiv 2609.36746 EASE：策展器与执行器耦合，换执行器即退化，abs 200 一手）：效用定义为 **pass-rate difference from No-Skill，同任务、同模型—harness 配置**；同一批技能换个配置结论就变，用不同执行器训练的 curator 只在自己那个执行器上最优。判据=① 报绝对通过率不算技能增益，必须报相对 No-Skill 的差；② 评测报表必须写明配置与执行器，跨配置/跨执行器的增益结论不可迁移。
- **提升层**：模型（增益归因）/ 工作流（评测口径）。
- 触发词：downstream utility、pass-rate difference、No-Skill 基线、executor-dependent、curator 与执行器耦合、跨配置不可迁移。

## r586C 下沉条目：**评测 oracle 自身要被审计；裁决器缺参照会低估正确值；有状态 agent 路由须带会话历史**——① oracle-integrity 审计（arXiv 2610.16067）给五条状态完整性不变量 + 三个 known-answer 控制；注入七类 oracle 缺陷全被检出；真实 benchmark 上发现 reward function 在 post-run 打分**之前改变环境状态**，4,320 episode 回放重算把 database-pass 标签 4,194→2,883、成功率 94.3%→65.5%；组件消融显示工具描述影响最大。② 工具参数裁决的「推导缺口」（arXiv 2610.18497）：输入无参照文本时 judge 接受正确值的概率显著下降，7 个 judge 全含，默认 schema 值与被裁掉的来源文本最严重；受控实验显示 judge 宁选可见的错误值也不选来源不可见的正确值。③ 有状态路由（arXiv 2610.19292）：同等 offloading 率下给路由器会话历史对每个模型对都有增益，且与始终用最贵模型差在一个百分点内；换模型破坏 prompt 前缀缓存，缓存复用须计入路由成本口径，路由点选在用户轮边界。判据=分数表看不见 oracle 缺陷，评测器要与被测对象同被审计；oracle 改过环境状态的分数不可迁移，必须回放重算；评测口径须声明 prompt/工具描述/错误字符串已固定；裁决参数正确性必须提供参照文本，评测输入要声明裁剪面（全文见 references/knowledge-base.md，2026-10-15 r586C）。触发词：oracle 完整性、known-answer 控制、reward function 改环境、94.3% 降到 65.5%、回放重算、derivation gap、推导缺口、DeRef、无参照的参数裁决、有状态路由、会话历史路由、用户轮边界、prompt 缓存复用代价。

- **r588A · 「要求全部约束」的满足率必须与单项 rubric 通过率分开报：技能指定上下文的尺度（arXiv 2610.14918，2026-10-15 r588A 一手 abs 200）**——SkillForgeBench 用把 agent skills 当作统一执行蓝图，若干阶段生成 842 个沙箱任务 / 5 个专业域，7 judge 中优势模型 Opus 4.8 的**严格完成率仅 40.9%**，而同一批任务的**单项 rubric 通过率高达 70.0%–85.7%**；要求全部约束同时满足，才显露出被聚合口径掩盖的跨维度能力瓶颈（12.6%–40.9%）。判据=① 评分报表必须同列「单项通过率」与「全部约束满足率」两轴，**后者才是可部署性结论**，报平均分不等于可部署；② 严格满足率随模型档位呈陡坡层级，不可用单一模型的数字代替分档结论；③ 修复要按约束逐条定位瓶颈维度，不从总分反推。
- **提升层**：工作流（评测报表口径）/ 模型（可部署性结论）。
- **触发词**：全部约束满足、严格完成率、单项 rubric 通过率、聚合掩盖瓶颈、两轴评分、SkillForgeBench、420.9%、70.0%–85.7%、技能指定上下文的尺度。

- **r590A · 用户指令是「证据」不是「目标」：真需求必须从环境反推（arXiv 2610.17757 TiGanEval，2026-10-15 r590A 一手 export.arxiv.org API 200 命中摘要原文）**——100 条真实 SWE-chat 用户-代理轨迹中 **56%** 的初始指令遗漏了后续才显为必需的需求，**52%** 的有用补充需求本可从项目本身推断；八个前沿模型从完整规格降到部分指令时成功率掉 **53–67 点**，跨四次提交的后果反馈补不回该缺口，plan-mode harness 也无法补偿模型自身缺失的能力。判据=① 交付前须从代码与运行时行为反推「用户尚未意识到但任务隐含要求的需求」并显式列出，不能只对照字面要求打勾；② 只按用户字面验收会把「可推断却未推断」记成完成；③ 该缺口属模型选型问题，加流程/换 harness 掩盖不了。
- **提升层**：工作流（需求反推与验收口径）/ 模型（能力缺口定位）。
- 触发词：指令是证据、outcome alignment、TiGanEval、56% 遗漏需求、52% 本可推断、部分指令掉 53-67 点、后果反馈补不回、plan-mode 不能补模型能力、真实需求从环境反推。

- **r590C · 交互型产物必须真机交互验收：「静态全绿」与「交互可用」是两个门（arXiv 2610.17895 Interaction-as-a-Judge，2026-10-15 r590C 一手 API 200 命中摘要原文）**——computer-use agent 直接与产物交互评测，人类偏好预测 **65.6%→69.1%**、需求验证 **77.0%→81.6%**；推理期五轮内修复坏需求 **75.5%**（纯代码自反馈仅 55.4%）；训练期当奖励信号使胜率 +6.7pp，同时代码长度 −35.7%、构建失败率 −7.2pp。判据=① 网页/桌面应用/游戏这类交互产物不能用「静态分析+单测全过」当验收结论，须让代理实际驱动一遍；② 交互反馈可复用作修复信号，但必须与「只看代码的自反馈」配对对照，否则无法归因；③ 与 r588A 严格满足率条目分工——那条管聚合评分口径，本条管验收手段。
- **提升层**：工作流（验收手段）/ 模型（交互反馈作修复信号）。
- 触发词：Interaction-as-a-Judge、交互式验收、CUA 真机交互、65.6% 提升到 69.1%、75.5% vs 55.4%、静态全绿不等于可用、交互反馈作奖励信号、构建失败率降 7.2pp。
- **r630A · 批评估运行器须校验 eval_kwargs 列表长度与格式一致性：BatchEvalRunner 在长度不一或格式混合时静默错位，须运行前显式校验（来源：github.com/run-llama/llama_index/issues/23707，gh api 一手 200 逐串命中）（全文见 references/knowledge-base.md §下沉·批评估运行器须校验eval_kwargs列表长度与格式一致性错位配对静默错误评分）

## r633C 下沉条目（「凭据有效」不等于「连接可用」：失败归因须分过期 / 版本漂移 / 载荷缺字段三类且处置互不替代；含覆写点须纳入上游升级同步清单）（原文均在 references/knowledge-base.md）

## r651 下沉条目（B：压缩损伤的评测必须配对同态起点，且 benchmark 对压缩不敏感不等于无损；对比的两组必须同一指标总体，选择性排除会让比率指标失去信息；评测要测「代理是否满足使用条件」，泄漏是时间维违规且不归因意图）（原文均在 references/knowledge-base.md）（原文均在 references/knowledge-base.md）

## r655 下沉条目（B：12：恢复类评测必须分阶段出指标：聚合成功率会掩盖中断处理差异；13：中断恢复要分别评『续对步骤 / 回应插话 / 不重发已听内容』三项；14：最低臂集必须含『纯操作性规格、无技能包』这一臂，否则规格的收益会被算成技能的收益）（原文均在 references/knowledge-base.md）

## r655 下沉条目（C：29：能力等级不得由比值单独给出：分母为 0 须显式判未知；30：准确率提升必须与延迟退化配对呈报，单轴读数可以是性能回退换来的）（原文均在 references/knowledge-base.md）

## r684 下沉条目（A：判卷写回与产品取数共用「最后执行节点」出口致字段与回复互相污染；C：评测集有效性四类失效+筛查器留出集自验、审计者上下文是被测行为一阶混淆、判卷输入保证链四义务）（原文均在 references/knowledge-base.md）

## r685 下沉条目（本轮 4 点，全 KB-only；原文均在 references/knowledge-base.md）

## r686 下沉条目（本轮 2 点，全 KB-only；C：分数是抽取规则的属性+三量随分数发布、强验器按档分配标注量+抑制作弊统计量）（原文均在 references/knowledge-base.md）

## r695B 下沉：评测问题集要满足六属性，且每道题必须自己先解一遍

来源：Anthropic 官方 `anthropics/skills`·`skills/mcp-builder/SKILL.md` Phase 4（11,129B，2026-11-08 实拉原文）。提升层：工作流（评测集构造）。

- **十道题，每题都要满足六属性，缺一条就出局**：
  1. **独立**——不依赖其他题的答案（否则一题错会连坐）；
  2. **只读**——只用非破坏性操作就能答（评测不能改状态）；
  3. **复杂**——需要多次工具调用与深挖，不能一问一答；
  4. **真实**——真人会关心的用例，不是为考试编的题；
  5. **可验证**——有唯一清晰答案，能靠字符串比对判分；
  6. **稳定**——答案不随日期漂移（"今天股价多少"这种题不可入集）。
- **出题后必须自己把每题解一遍**：原文流程是"列工具能力 → 用只读操作探数据 → 出 10 题 → **自己解出答案以确认可解且答案存在**"。判据：**没被解过的题不算题**——它可能无解、可能有多个答案、也可能答案藏在一次查询之外；这三种都会让评测把"题烂"记成"能力差"。
- **与 §评测产物落盘契约 / §指标必须收敛为数值 的分工**：那两条管对照与判分形态，本条管**题本身该长什么样**——题不合格时，再好的判分流程也只产出精确的噪声。

## r697B 下沉：指令文件的效果要用"多轮退化曲线"证明——单轮抽样只证明能对一次（来源：同上 `AGENTS.md`·`/vibe-test` 自定义命令 + 同仓 vibe-tests 执行契约）

- **分层抽样跑一批，不是挑一个好例子**：整套 21 个测试按 `promptCategory` 分层，日常跑 5 个代表样本（`/vibe-test 5`）；每个样本记录 `persona`（如 naive）、`promptCategory`、`trajectoryDepth`，结果落 `<promptId>.tsx` + `<promptId>.json`（含 `evaluation.success / componentsUsed / escapeHatches`）。
  - 判据：**评的是"这批 prompt 上的分布"，不是"我演示的那一个"**；`persona` 与 `escapeHatches` 必须记——逃逸到自造 API 正是指令没写清的症状。
- **退化模式：把单轮变成 10 轮，插 filler / distractor / recovery**：`--degradation` 用 10 轮对话（填充轮、分心轮、恢复轮）模拟真实长会话，在第 **0 / 6 / 8 / 10** 轮各打一次探针，输出逐轮质量折线。
  - 判据：**第 6/8/10 轮才是分水岭**——指令在 turn 0 生效只说明"开头记得"，插了分心内容还能回到正轨才叫"指令稳"。只测 happy-path 单轮，等于给指令文件发一张没做过的合格证。
- **产物要与真实渲染对齐**：结果由 CI 工作流批量构建并截图，再跑聚合脚本出汇总——**代码能生成 ≠ 组件能渲染**，两件事分开验。
  - 判据：**评测链路里"渲染/打开"必须是独立一步**，否则会把"生成了不存在的组件"记成成功。

## r698A 下沉：会话事后诊断——七维度并行取证，无 `path:line` 的结论一律丢弃（来源：同上 `skills/diagnosing-superpowers/SKILL.md` 6,941B，2026-11-08 实拉）

- **先把抱怨翻译成问题陈述**：一次只问一个问题，直到能写出「哪一场会话 + 大致轮次 + 期望什么 + 实际发生什么 + 在意哪个可观察量（墙钟/ token / 重复动作 / 某个具体动作）」。原文判据：**"it took too long" is a complaint, not a problem statement**。
- **定位要可验证**：会话解析成绝对路径；确认历史会话的方法是**引用它的首条 prompt + 时间戳**；被排除的候选要逐条写明理由（或写 "none"）；子代理的 transcript 也要枚举。
- **按维度分派并行分析师，而不是一个人顺着看**：`skill-timeline`（技能该触发却没触发）/ `plan-adherence`（计划漂移）/ `repeated-work`（重复劳动）/ `stumbles`（反复踩坑）/ `quality-evidence`（质量证据缺失）/ `request-conflicts`（用户要求自相冲突）/ `cost-and-time`（成本与时长）。长会话按轮次区间切分同一维度再并行。
- **证据门槛是硬的**：每个结论必须带 `path:line` 引用，**没有引用就没有结论**；所有数字来自 transcript 或自己跑过的命令，不来自记忆。
- **报告先行、判定后置**：按固定节次写完报告并给出文件路径；"是否要改框架"由 triage 的人决定，诊断者只报告。提 issue 前先**搜 open + closed 找同症状**，能并到最近的那条就不新开。
- 判据：**事后诊断的价值在"可核对的定位"，不在"听起来合理的归因"**——一条没有行号的解释，在下一次复盘里无法被证伪，也无法被复用。

## r698C 下沉条目（1 点，KB-only：技能评估三层阶梯——结构免费/路由免费/行为付费，第 2 层不过先改 description）（原文在 references/knowledge-base.md）

## r700B 下沉条目（1 点，KB-only：答案质量/工具速度/令牌成本三问分账；实验先冻结、两组隔离、保留全部运行含失败）（原文在 references/knowledge-base.md）

## r701C 下沉条目（1 点，KB-only：先立比较基座；每维配 1–5 级 rubric 且同一证据对任何对象同分；权重不参与单维打分；张力两轴分开报告绝不平均；分数带证据锚）（原文在 references/knowledge-base.md）

## r702A 下沉条目（1 点，KB-only：top-N 必须有绝对置信度地板，够格不足就少给或空；空态写清为什么空 + 下一步取数；独立性别放在 fan-out/enrichment 下游，否则同源重复计成多源互证）（原文在 references/knowledge-base.md）

## r702B 下沉条目（1 点，KB-only：Jaccard/保留率只是回归护栏不是真值；Precision@5/nDCG@5 只在判定池内有效；稳定性/相关性/覆盖分三槽报，基线-候选同题集对照）（原文在 references/knowledge-base.md）

## r703B 下沉条目（1 点，KB-only：上线前只做几个人眼轻评、上线后用例集从生产长出来，bug 输入必须回流数据集，修复后跑全量回归；与"对照组/配对差/三次重复"条分工）（原文在 references/knowledge-base.md）

## r705C 下沉条目（1 点，KB-only：agent 12 层栈诊断＝prompt/历史/长期记忆/蒸馏产物/召回/工具选择/工具执行/结果解读/答案成形/渲染/隐藏修复循环/持久化 逐层排除，五种高频模式（wrapper regression·记忆污染·工具纪律·传输篡改·隐藏层），发现按 blocker/major/minor 排序并给代码级修法）（原文在 references/knowledge-base.md）

## r711B 下沉条目（1 点，KB-only：误判经济学＝指标从失败成本选+混淆矩阵早做+错误分析六步闭环+晋升门槛 fail closed+迭代台账槽位）（原文在 references/knowledge-base.md）

## r712C 下沉条目（1 点，KB-only：评审独立性靠"各自定稿再汇总"的流程 + 同源即相关误差要披露 + 校准需金标准集与 FNR/FPR/balanced accuracy + 无法核验的写 unverified 不许称独立）（原文在 references/knowledge-base.md）

## 十八、自检/健康检查的四条契约：探测与修复分权 · 修完必须复检 · 优先级在产出点定 · 不可读不等于干净（来源：OpenClaw 官方《Structured health check contract》`docs.openclaw.ai/cli/doctor/health-contract`，2026-11-18 实拉，237,642 B / hash `aafe2be28bc3`）

- **（r941A-1）探测（detect）与修复（repair）必须是两个入口，读路径不许顺手改状态**：原文的契约是 `detect(ctx, scope?) -> HealthFinding[]` 只服务于 `doctor --lint`；`repair?(ctx, findings)` **可选**，只在 `--fix` / `--repair` 下运行。并且明确设计意图——repair 结果可带 `diffs`（配置/文件改动）与 `effects`（服务、进程、包、状态等副作用），**这样"修复能力"可以长到 `--fix --dry-run`，而不必把 mutation planning 塞进 detect()**。→ 判据：**只读检查一旦能改状态，"检查结果"就不再可信**（同一次运行里前后环境已不同）；把改动的规划留在 repair 层，才谈得上 dry-run 与可审计。**提升层**：工作流（检查/修复分权）。
- **（r941A-2）"已修复"不是结论，修复后的**定向复检**才是**：修复成功后 doctor **重新运行 `detect()`，范围限定在被修复的那批 finding 上**；如果该 finding 仍然存在，doctor 报的是**repair warning（修复告警）**，而不是把这次改动算作完成。→ 判据：**修复动作返回成功 ≠ 问题消失**——返回的是"我改了"，复检才回答"改对没有"；把两者混成一个状态，就会出现"日志说修好了、故障还在"。**提升层**：可复用 Skill（验证闭环）。
- **（r941A-3）优先级必须在**产出检查的那一侧**给出，不许下游从自由文本里猜**：finding 的字段里 `severity`（info / warning / error）与 `category`（fix-now / recommended / historical）是**两条独立轴**；原文明确"**Set category at the producing check. Do not classify free-form message text.**"，且缺省语义要写死——无 category 时 warning/error 需要处理、info 算建议；**historical 表示"保留的证据"，不代表当前就绪**。→ 判据：**让下游按 message 文本做 NLP 分类，是把判定责任推给最不了解上下文的一方**；分类要跟着 finding 一起产出。**提升层**：工具（结果结构）。
- **（r941A-4）"没查到"必须自报为不完整，不可读的存储不是干净的证据**：模型引用清点返回 `references` 之外还有 **`warnings`（扫描不完整的告警）**，原文一句判据是"**an unreadable store is not evidence of a clean migration**"；同理，不可读的克隆产出 **skipped-inspection warning**，但**不中断其余检查**。→ 判据：**假绿比红更危险**——"扫描器读不到"与"扫描器读到没有"必须分成两种结论；正确做法是**局部跳过 + 全局继续 + 把跳过记成 finding**，而不是整体失败，也不是静默通过。**提升层**：模型（证据强度判断）。

## r981C · 个人 Agent 基准包的六条构建规则（来源：docs.openclaw.ai `concepts/personal-agent-benchmark-pack` 242,392B / sha256 e129bf0e715b，2026-11-20 r981C 本轮实拉；逐串命中 `It is not a generic model benchmark and` / `needs no new runner` / `Fake personal reminders through local cron delivery` / `Redaction checks use fake markers so failures are safe to` / `semantic coverage IDs` / `Avoid adding a new runner, plugin, dependency, live transport, or model judge`）

- **个人助手基准不是模型榜，且不新造 runner**：这套包是**面向本地个人助手工作流的 repo 内 QA 场景包**，**复用已有的私有 QA 栈**——判据：**先复用现有执行器，再谈覆盖面**；自建 runner 等于把评测本身变成要维护的产品。
- **场景要覆盖"个人助手的七类真实动作"**：本地 cron 投递的假提醒、从临时 QA 工作区记忆文件做的假偏好回忆、短审批式回合后的**安全只读工具跟随**、敏感本地读取的**审批拒绝即停**、**pending / blocked / done 三态分开**的证明型状态汇报、**去掉原始个人内容的可分享诊断产物**、**本地证据出现前不许声称完成**的证明型交付、**报部分状态并守住重试边界**的失败恢复。→ 判据：**只测"答得对不对"会漏掉整个执行面**——投递、审批、状态、诊断、恢复才是个人助手真正会摔的地方。
- **每个场景挂"语义覆盖 ID"，主 owner 由目录解析**：每个 case 用 semantic coverage ID 标注它证明的能力，**QA Lab 从 catalog 解析每个 primary owner**；新增 case 要把它证明的 ID 写进 taxonomy profile。→ 判据：**没有覆盖 ID 的用例只是脚本**——无法回答"这套包到底证明了什么"。
- **只用假用户、假偏好、假密钥、临时工作区，绝不指向真实账号**：**不得读写真实的用户记忆、会话、凭证、launch agents 或全局配置**；**脱敏检查用假标记**，这样失败本身也是安全的。→ 判据：**评测环境的最大风险是把真实数据当测试数据**。
- **产物当测试输出管，放既有 QA 产物目录**：不新建目录体系、不把产物混进真实数据区。
- **在场景目录稳定之前不引入 model judge / 新插件 / 新传输**：官方明确**先攒够稳定 case 再谈这些面**；每个 case **小、本地、可重复**。→ 判据：**先加 LLM 裁判=先把评测的方差源加进来**——case 还没稳定时，judge 只会把噪声放大成结论。
→ **提升层**：工作流（评测协议）/ 可复用 Skill（自建回归包）。触发词：personal agent benchmark、不新造 runner、七类动作、semantic coverage ID、taxonomy profile、假数据、假脱敏标记、不碰真实账号、stable cases 再加 judge。

## r991B · 评测噪声用重复行平滑 · 评测触发器与生产触发器要格式对齐后合流（来源：docs.n8n.io `build/integrate-ai/test-and-improve-ai-workflows/fix-common-issues.md` 6,059B / c633d29dfa75，2026-11-20 r991B 本轮 .md 实拉；与 wb-execute-discipline r792A 分工——那条管两档分界/旁路位置/intermediateSteps，本条收该页新增的两节；逐串命中 `duplicating the rows of your dataset` / `smooth out any variations` / `Re-shape the evaluation trigger data to match` / `.toJsonString()` / `Merge the branches using a 'No-op' node`）

- **（r991B-1）同一工作流的指标会在跑与跑之间抖，用"数据集行复制"平滑而不是急着改工作流**：噪声有两个来源——工作流本身输出不稳 + LLM 评分器自带方差；官方补偿法是**把数据集每行复制多份**，让每个输入实际跑多次，用重复摊平波动。→ 判据：**先分清"信号变了"还是"噪声在抖"**；单次跑分下降就改提示词，可能是在拟合噪声。
- **（r991B-2）评测入口与生产入口必须产出同构数据，否则测的不是上线的那条路**：工作流里已有生产触发器再加评测触发器时，官方做法——**先执行生产触发器复制其 JSON 输出格式 → 评测触发器后接 Set 节点（JSON 模式粘贴该格式、字符串整体替换并加 `.toJsonString()`）→ 两条分支汇入一个 No-op → 后续流程只引用 No-op 输出**。→ 判据：**评测数据要过"格式对齐"这一关**；评测触发器直连业务节点，测的是另一条数据路径，上线后行为可能完全不同。

- **提升层**：工作流（评测噪声治理与入口同构）。触发词：metric noise、duplicate rows、smooth variations、evaluation trigger、reshape to match、toJsonString、No-op merge、same data format。

## r997C · PASS 须具体证据不给疑点利益：标题在实质不在=FAIL · timing 数据从完成通知立即保存（来源：raw.githubusercontent.com/agentskills/agentskills/main/docs/skill-creation/evaluating-skills.mdx 16,755B `20e53ee90859`，2026-11-20 r997C 全文实读；no-benefit-of-doubt/label-vs-substance 0 命中；与 cc 1065 逐断言 PASS/FAIL+证据引用增量——那条管证据要可引用，本条管证据的充分性门槛与疑点利益禁止；workspace/快照基线/delta 解读已被本文件 r76-79 与 sa r941B-4 覆盖不重复）

- **★PASS 要求具体证据，不给疑点利益（benefit of the doubt）——标签在而实质不在=FAIL**：断言说"includes a summary"，输出有个标题叫"Summary"下面只有一句含糊话→**FAIL**（label 在 substance 不在）。证据要引用/参考输出本身而非陈述意见（"Found chart.png (45KB) in outputs"可核对，"看起来有图"不可）。**评分时同时复审断言本身**：太易（无论技能质量恒过）/太难（输出好也恒失）/不可验证（无法从输出单独检查）→下轮修。机械可查断言（valid JSON/正确行数/文件存在与尺寸）用验证脚本——比 LLM 判断可靠且跨迭代复用；风格/视觉设计/"feels right"类难分解为 pass/fail 的质量留给人审，不硬塞断言。判据：**"给了 PASS"要能答"证据是哪一行输出"**——答不出=疑点利益=评分通胀；与 av"PASS 前先证伪"衔接：那条管要不要证伪，本条管 PASS 的证据充分性门槛。**提升层**：工作流（评分纪律）/ 可复用 Skill（断言复审）。
- **★timing 数据（total_tokens/duration_ms）从任务完成通知里立即保存——它不持久化在别处**：支持子代理的环境里，任务完成通知带 total_tokens 与 duration_ms，**收到即存 timing.json**，错过就没了（不是事后能查的字段）。这是成本对照（delta=技能买到的通过率 vs 付出的时间/token）的数据源——与 r76-79"收益必须配成本"衔接：那条管成本要量化，本条管量化数据的捕获时机是易失的。判据：**易失遥测要在事件到达时落盘**——"跑完再统一收集"对不持久化的字段是空话。**提升层**：工具（遥测捕获）/ 工作流（落盘时机）。触发词：PASS 具体证据、不给疑点利益、标题在实质不在 FAIL、证据引用输出、复审断言太易太难不可验证、机械断言脚本、风格留人审、timing 立即保存、完成通知 total_tokens duration_ms、不持久化别处、易失遥测落盘。

## r1017C · 指标要门控在评估模式内 · 内置指标四种量纲先定"要证明什么" · 评估并发由模型配额封顶 · 评估可由 API 触发接 CI（来源：docs.n8n.io `build/integrate-ai/test-and-improve-ai-workflows/use-metrics-to-measure-quality.md` 8,590B `0345a5e5dc03` + `run-quick-evaluations.md` 7,803B `1a0fc8dd4453` + `connect/n8n-api/build-and-run/evaluations.md` 21,150B `e644895001ad`，2026-12-01 r1017C 全文实拉；与 ed 6105 分工——那条管两档评估的分界与数据集回流，本条管指标怎么算、在哪算、算多少并行、怎么被外部触发；`check if evaluating` / `Set Metrics` / `String Similarity` / `N8N_CONCURRENCY_EVALUATION_LIMIT` 全库 0 命中）

- **★评分节点要挂在"check if evaluating"之后，让生产执行不付评测的钱**：算指标会额外吃掉延迟与成本，官方明说"你可以只在跑评估时算、生产执行时跳过"——做法是把指标逻辑放在 `check if evaluating` 操作之后。→ 判据：**任何"只有评估才需要"的节点（打分、LLM 裁判、检索相关性、逐句支持度）都必须门控在评估分支里**；把打分焊在主链上=每个真实用户请求都在为一次不存在的考试付费，而且会把生产延迟从"模型一次"拉成"模型+裁判一次"。**评估成本应该只存在于评估模式**。**提升层**：工作流（成本/延迟分档）/ 工具（评估节点位置）。
- **★内置指标是四种不同量纲的东西，选型先答"这次要证明什么"，不是"哪个看起来更准"**：`Correctness`（AI 判，答案语义是否与参考一致，1–5）与 `Helpfulness`（AI 判，是否回答了问题，1–5）适合开放问答，但**贵、有方差、且两个 1–5 分不可直接相加**；`String Similarity`（编辑距离，0–1）便宜确定，**但对同义改写惩罚过重——意思全对、换个说法就低分**，只适合"必须逐字复现"的格式化输出；`Categorization`（精确匹配，0/1）只适合有限标签的归类；`Tools Used`（0–1）只测**有没有调工具**，不测调得对不对。自定义指标（如 RAG 文档相关性）走同一 `Set Metrics` 机制映射进结果。→ 判据：**分类/抽取用精确匹配，开放生成才上 AI 打分；用字符串相似度评自由回答=在奖励措辞、惩罚正确**；一个用例可挂多个指标，但每个指标都要能回答"它抓到的是哪一类失败"。**提升层**：模型（指标语义）/ 工作流（选型判据）。
- **★评估的并行度由套餐档位与模型配额决定，不是机器核数**：默认最大并行用例数 **1（自托管 Community、Cloud Pro）/ 3（自托管 Business）/ 5（Cloud Enterprise、自托管 Enterprise）**，自托管可用 `N8N_CONCURRENCY_EVALUATION_LIMIT` 覆盖；上限为 1 时"Run Test"会退化成普通按钮、连滑块都不显示（**UI 差异是配额映射，不是功能缺失**）。官方同时提示：**并发越高越容易撞上游 LLM 限流，见到 rate-limit 报错就往下调**。→ 判据：**批量评估前先看两件事——套餐允许几路、模型侧还剩多少配额**；把评估并发拉满通常换来一堆 429 和被污染的指标（失败的用例会被当成低分）。**提升层**：工具（并发上限）/ 工作流（限流联调）。
- **★评估可以被 API 触发，于是能进 CI/定时门禁；读结果要按"运行→用例"两层下钻**：`POST /workflows/{id}/test-runs` 起跑（要求 `testRun:create` 键作用域 + `workflow:execute` 项目作用域，且工作流里必须已配评估触发器），`GET .../test-runs/{runId}` 取聚合指标与 `finalResult`，`GET .../test-runs/{runId}/test-cases` 取每条用例的 `metrics`/`inputs`/`outputs`/`executionId`，`POST .../cancel` 可中止。状态机 `new → running → completed / error / cancelled`；**`finalResult` 只有 `success`/`error`/`warning` 三值，由用例汇总推导，不是运行本身的状态**——门禁该判 `finalResult`，判 `status=completed` 会把"跑完了但用例有 warning"放过去。重试靠 `Idempotency-Key`（同键同请求回首次结果、同键不同请求 422、首次仍在跑 409）。→ 判据：**要自动门禁就判 `finalResult` + 用例级 metrics 双条件**；只看 `status` 等于只确认"脚本跑完了"。**提升层**：工具（评估 API）/ 工作流（CI 门禁）。
- **提升层**：工作流（成本分档 / 指标选型 / 并发与限流 / CI 门禁）、工具（评估节点与 API）。触发词：check if evaluating、指标只在评估时算、Set Metrics、Correctness/Helpfulness 1–5、String Similarity 编辑距离、Categorization 精确匹配、Tools Used、自定义指标 RAG 相关性、N8N_CONCURRENCY_EVALUATION_LIMIT、并发 1/3/5、429 降并发、test-runs API、finalResult success/error/warning、test-cases 下钻 executionId。

## r1051C · 缺依赖时测试要"失败"而不是"跳过"：skip 会把不可用伪装成通过（来源：同上 CLI-Anything README；逐串命中 `Real software is a hard requirement — no fallbacks, no graceful degradation` / `Tests fail (not skip) when backends are missing, ensuring authentic functionality`）
- **★skip 是一种"看起来绿"的失败**：后端缺失时若测试标 skip，CI 仍然全绿，**没人知道核心能力其实一次都没验过**。→ 判据：**"被测对象不可用"必须记 fail**；只有"与本次变更无关、且已声明不在范围内"的用例才允许 skip，并在报告里单列 skip 数。
- **★不要用降级实现兜底验证**：没有真实后端就用替代实现跑通，验的是替代品不是产品。→ 判据：**评测环境要钉住真实依赖版本**；允不允许降级要在用例层显式声明，不能由代码"优雅降级"偷偷决定。
- **提升层**：工作流（评测门禁）/ 工具（依赖缺失的失败语义）。触发词：fail not skip、no graceful degradation、backend missing、假绿、skip 数单列、真实依赖钉版本。

## r1052B · 状态色按"证据强度"分档，且要防误读：绿≠复现成功，蓝≠执行失败（来源：github.com/lllllllama/rigorpilot-skills README 16,988B / `e56492911d68`，2026-12-03 r1052B 本轮实拉真文；逐串命中 `🟢 selected checks passed · 🔵 not executed · ⚪ read only · 🟡 partial · 🔴 blocked · 🟣 decision needed` / `Green does not automatically mean paper-result reproduction; blue is not an execution failure`）
- **★六档比红黄绿三档更诚实**：passed / **not executed** / read-only / partial / blocked / decision-needed。→ 判据：**"没跑"必须独立成一档**，不能塞进"通过"或"失败"；"只读了代码"也不能算验证。
- **★最容易被误读的两档要显式写反直觉说明**：绿=**被选中的检查通过**，不等于目标结果复现；蓝=**未执行**，不是失败。→ 判据：**图例里对"绿"和"蓝"各写一句"它不表示什么"**；只写"它表示什么"不足以阻止读者过度解读。
- **★部分完成要带观测值**：`partial training · observed loss 0.038893` 比"部分完成"有用得多。→ 判据：**每个非终态都要附一个可核对的数或产物**，否则无法判断"部分"到底到哪。
- **提升层**：工作流（评测报告）/ 工具（状态枚举）。触发词：selected checks passed、not executed、read only、partial、blocked、decision needed、green is not reproduction。

## r1053B · 评估集分两阶段长：先小样本肉眼比对到可发布，再用生产执行扩充；每个 bug 的输入必须入集（来源：docs.n8n.io/advanced-ai/evaluations/overview/ 511,525B / `d7ec69b81f9d`，2026-12-03 r1053B 实拉；逐串命中 `it often makes sense to generate just a handful of examples. These can be enough to iterate the workflow to a releasable state` / `You can visually compare the results ... without setting up formal metrics` / `it's easier to build a bigger, more representative dataset from production executions` / `When you discover a bug, you can add the input that caused it to the dataset` / `it's important to run the whole dataset over the workflow again as a regression test`）
- **★早期不要先建指标**：少量样本（handful）肉眼比对，足以把流程迭代到可发布/POC；样本多了、看不过来了才上指标。→ 判据：**案例数 < 人工可逐条看完的量级时，先比对再谈 metric**；一上来就搭评分体系是过早工程化。
- **★数据集从生产执行里长**：上线后用真实执行扩充，代表性来自线上分布而不是自己编。→ 判据：**评估集里"线上来的"占比**要能说清；全是手写样例，覆盖的是想象而非现实。
- **★每个 bug 都要"输入入集 + 全量回归"**：修完必须把整集跑一遍，而不是只跑修的那条。→ 判据：**修复提交附"新增案例 + 全量回归结果"**；只跑单例的修复会把回归留给下一个人。
- **提升层**：工作流（评估集运营）/ 可复用 Skill（回归门）。触发词：handful of examples、visually compare、releasable state、from production executions、add the input that caused it、whole dataset as a regression test。

## r1076C · 评测四问：分数绑条件、n 与失败归因、单列"该不该动手"、成本结构（来源：Hugging Face Blog《Evaluating agents entirely on the Hub》263,794B / `55d5fcecdfa1` +《Introducing MolmoWeb 2》143,930B / `a930b9f19067`，2026-12-04 r1076C 实拉；逐串命中 `The harness matters as much as the model` / `scores 0.273 with terminus-2 and 0.152 with Codex` / `terminus-2 has no image input and we capped it at 150 turns, while Codex sees images and has no turn cap` / `a context window smaller than the model's, which makes it compact earlier` / `a provider's serving setup, such as quantization, can change a score` / `The three attempts at one task range from 0.14 to 0.61` / `the 3-attempt mean is stable to about ±0.015` / `a different set of tasks could move them by ±0.08` / `Trials that failed because of our harness, not the agent, were re-run with the same attempt count` / `crashed but was still graded 0.0 was excluded in favour of its re-run` / `Inference is the most expensive part` / `96% and 99% of them were cache hits` / `Sandboxes are almost free` / `recognize when not to act` / `refuses 95.5% of harmful requests on WebTailBench-Refusals`）

- **★分数必须绑定 harness 与六项条件，差一项就不可比**：实测同模型、同任务、同 judge，GLM-5.3-Flash 在 terminus-2 上 **0.273**、在 Codex 上 **0.152**；但两端条件并不同——**输入模态**（terminus-2 无图像输入）、**轮次上限**（150 轮 vs 不限）、**推理档**、**上下文窗口**（Codex 用了比模型更小的回退值，导致更早压缩）、**供应商服务方式（量化会改分）**、**推理是否回传下一轮**。→ 报分/引用 benchmark 时把这六项随数字一起写；**"模型 A 强于 B"在跨 harness 时是无效命题**，只能写成"在此 harness、此条件集下"。与本文件既有"跨 harness 方差大于 harness 差异"互补：那条给结论纪律，本条给**必须列出的条件清单与量级实例**。**提升层**：工作流（评测口径）/ 可复用 Skill（报分模板）。
- **★可复现要三件套：n≥3 报方差、infra 失败与 agent 失败分开、被判 0 的崩溃 trial 必须剔除**：同一任务三次尝试可落在 **0.14–0.61**，单次分不可作结论；本设置下 3 次均值稳定在 **±0.015**，但**换一套任务集可漂 ±0.08**。失败归因要分侧：**因评测侧（harness）失败的 trial 按原尝试数重跑**（该批 7 + 10 次：端口缺口、终端丢失、流被切、远端压缩失败），**因 agent 失败的不得重跑**；**"崩溃了却仍被打了 0.0"的那次必须排除并改用重跑结果**，否则模型替评测的 bug 背分。→ 判据：**"0 分"先问是谁的错**——未分侧的 0 分是污染，不是能力。**提升层**：工作流（失败归因与重跑规则）/ 可复用 Skill（trial 台账字段）。
- **★"该不该动手"要单列一档，与完成率并列**：网页 agent 的能力不只在点得准，还在**识别何时不该行动**；MolmoWeb 2 27B 在复杂浏览任务上完美完成 **46.0%**（Odysseys，高于 Claude Opus 4.6 报告的 44.5%），同时在 **WebTailBench-Refusals 上拒绝 95.5% 的有害请求**——两个数字来自两套评测，不能互相替代。→ 判据：只测"能不能做成"的评测会奖励乱试；**拒绝率/不作为率要与完成率同表报出**，且需要专门构造有害/越权请求集，不能从完成任务集里推。**提升层**：模型（何时不行动）/ 工作流（评测维度设计）。
- **★成本结构先算清再谈规模：推理是大头、缓存命中率决定贵不贵、sandbox 近乎免费**：29 任务 × 3 次的完整跑约 **$7–$220**，其中 **inference 占绝大部分**（GLM-5.3-Flash 两套 harness 各 ≈$43–52 / $41–43），judge ≈$5–6，**sandbox 仅 ≈$0.7–1.9（31–76 sandbox-hours）**；agent **每轮重发全上下文**，terminus-2 读 895M input tokens、Codex 1.23B，**其中 96% / 99% 是缓存命中**——保留全量工具输出与图像的 harness 会到 6–11B input tokens，贵一个量级。→ 判据：**"跑评测很贵"多半是缓存没打中或 harness 在囤历史**；先按"每轮重发 × 轮数 × 缓存价"估推理，再决定任务数与尝试数，别把预算耗在 sandbox 上。**提升层**：工具（成本核算）/ 工作流（评测预算）。

触发词：harness 不可比、条件清单、0.273 vs 0.152、150 轮上限、量化改分、n=3 方差、±0.015、±0.08、harness 失败重跑、崩溃仍判 0、拒绝率、WebTailBench-Refusals、何时不该行动、评测成本、缓存命中 96%、sandbox 近乎免费。

## r1077B · 多智能体评测：等预算对照、best-of-N 基线与通信口径（来源：huggingface.co/blog/training-swarms 187,965B / adb73ceeb581，2026-12-04 r1077B 本轮实拉；"matched budgets"、"best of 8"、"mutually exclusive communication classes" 全库 0 命中）

- **★多 agent 的第一问不是"更强吗"，而是"同样的 token 预算下更强吗"**：四个 agent 各自独立试一次，**"至少一个答对"的概率天然高于单次尝试，但这只是多试了几次，不是协作**；公平对照是**把总预算四等分**，看四个各拿 1/4 的 agent 能否赢过一个拿全部的 agent。旁证：Anthropic 漏洞挖掘实验里协作组找到更多 bug，但**限定到相同目录后每百万 token 的产出基本相同**；Noam Brown 估计 Navier-Stokes 结果里来自多 agent 协作的部分**不到 10%**。→ 判据：**报告"多 agent 提升 X%"时必须同时给"等预算下的提升"与"多重采样的提升"**，否则无法区分协作与算力。**提升层**：模型（因果归因）/ 工作流（对照设计）。
- **★best-of-N 是最容易被忽略的基线：它与"训练/编排后的单次"要按 token 比价**：同一任务的实测——未训练团队 best-of-8 **37.5%**，每题约 **103,000** token；训练后单次 **82.3%**，每题约 **8,000** token，**相差约 13 倍 token**。→ 判据：**"我们加了重试/多采样就好了"要先算清"同样的钱，单次做得更好吗"**；**best-of-N 的收益随 N 递减，token 线性上升**。**提升层**：工作流（基线选择）/ 可复用 Skill（性价比表）。
- **★任务前提决定结论有效性：单 agent 无论重试多少次都做不到，才谈得上"通信有没有用"**：该实验刻意让四个 agent 各持一个私有数字，缺少彼此信息时**单 agent 或不通消息的团队无论重试多少次都不可能成功**——这才使"学会通信"成为唯一解释；作者明确说这种任务**还不能**直接验证等预算图，只是验证"通信能力是否学得会、代价多大"。→ 判据：**先问"这个任务单 agent 能独立完成吗"**：能，则多 agent 结果只能解释为更多次数/更多上下文，不能归因于协作。**提升层**：模型（实验效度）/ 工作流。
- **★通信要看"类别与 token"，不要只看消息条数**：互斥分类口径——**先看是否有人从不发消息，再看是否出现私聊（direct message），再看是否每个 agent 恰好广播一次，其余归为"重复广播"**；实测训练后**广播从 2.38 升到 5.73/队，而生成 token 从 12,827 降到 8,026**，说明**消息更多不等于花得更多**（token 含推理与工具调用）。**配套的两级平均**：每个问题采 8 次团队尝试，**奖励在组内归一化后由全队共享（含答错的 agent）**；loss **先在队内平均、再跨队平均**，防止长对话团队被放大权重。→ 判据：**用消息数当成本代理会得出反向结论**；**按队长短加权会让"话多"的队主导训练**。**提升层**：工具（观测口径）/ 可复用 Skill（多 agent 日志分析）。

触发词：等预算对照、四等分预算、多重采样基线、best-of-8、13 倍 token、单 agent 做不到、通信类别、有人从不发、私聊、每人一次广播、重复广播、消息数不等于 token、组内归一化、队内再跨队平均。

## r1078B · pass@k 与 pass^k 要双报、一模型钉一 provider、标准误按任务聚类（来源：huggingface.co/blog/agentic-evals 403,697B / af613a0bf96e，2026-12-04 r1078B 本轮实拉；逐串命中 `pass@3 was 7/8` / `pass^3 was 1/8` / `Unattended processing needs consistency` / `standard error of about 0.11 when rollouts are clustered by task` / `pinned one provider per model` / `11 of 24 ... 13 of 24 ... default provider`）

- **★pass@k 与 pass^k 必须同时报，主指标按"有没有人复核"选**：同一批 8 题 × 3 次 rollout，pass@3 = 7/8（每题至少成功一次），pass^3 = 1/8（每题三次全成功）。有人逐条复核时重试可接受，看 pass@k；无人值守批处理要的是一致性，必须看 pass^k。→ 判据：**只报 pass@k 等于默认"失败可以重来"**——把 7/8 当成"能做 7/8 的活"会高估无人值守场景；与既有"非确定性系统用 pass^k"的分工：那条只说要多跑，本条给出**同一批数据上两个指标差 6/8 的实证与选用规则**。**提升层**：工作流（评测口径）/ 可复用 Skill（报告字段）。
- **★模型对比时一个模型只钉一个 provider，换 provider 等于换被测对象**：同一个 gpt-oss-120b，默认 provider 下 11/24，钉死 DeepInfra 后 13/24；不同 provider 的量化与上下文上限不同。→ 判据：**对比表的每一行必须写死 provider**；把"同权重"当"同模型"，2/24 的差距会被误读成随机波动或能力差异。**提升层**：工作流（对照实验设计）。
- **★标准误按任务聚类算，不按 rollout 独立算**：8 题 × 3 次 = 24 次 rollout，均值 0.46、按任务聚类后标准误约 0.11；同一题的三次尝试高度相关，当成 24 个独立样本会把误差带压窄约 √3。→ 判据：**报均值必须同时报"以什么为单位聚类"**；只有 8 个开发任务时，任何跨模型排序都要标注"不足以推广到新样本"。**提升层**：模型（统计口径）/ 工作流（结论边界）。
- 触发词：pass@k、pass^k、无人值守看一致性、provider 钉死、同权重不同分、标准误、按任务聚类、开发集不足以外推、rollout 相关。

## r1079A · 同一模型换一个 harness 就是换了一个被测对象：复现必须钉 harness 名与版本（来源：https://huggingface.co/blog/harness-hub/harness-adapters 398,158B / `77711e182d18`，r1079A 实拉；逐串命中 "The same model behaves differently in different agent harnesses" / "its own tools, prompt and control flow" / "inside unmodified agent harnesses"）
- **★原文**：「The same model behaves differently in different agent harnesses, where each one has its own tools, prompt and control flow.」训练时就让模型在**未修改的** pi / opencode / hermes 里跑，因为"实际在哪儿跑，就要在哪儿学"。→ 判据：**报告一个 agent 的分数/表现，必须同时写 harness 名 + 版本 + 工具集**；只写模型名等于没写清被测对象。与 §r1078B「一模型钉一 provider」互补：provider 决定**权重与 serving**（同模型 11/24 vs 13/24），harness 决定**工具、系统提示与控制流**；两者都变时，差异无法归因。
- **跨 harness 的结论不能直接搬**：同一套提示词/技能在一个 harness 里有效，换到工具集不同的 harness 可能失效——迁移前先用同一批任务在目标 harness 重跑一遍基线，而不是拿旧分数当参照。→ 判据：**"换个客户端再试"不是等价复现**；至少重跑基线，才能把"技能起作用"与"harness 差异"分开。

触发词：harness 版本要记、同模型不同 harness、工具集与控制流差异、未修改 harness 内训练、跨客户端迁移先重跑基线、provider 与 harness 两维归因。

## r1090C · 实验判定：规则先于结果、执行态与解释态分轴、等价性四种误推（来源：GitHub `shkodnik1917/claude-brainlab`·`skills/research-cycle/SKILL.md` 5,882B / `6f95ab51bc65`，v1.1.0，2026-12-05 r1090C 本轮 raw 一手实拉；逐串命中 `Fix the rule before examining results; label retrospective or exploratory analyses honestly` / `Identify the question, plausible alternative explanation, observation that distinguishes them, controls, comparison unit, authorized budget, and decision rule` / `Keep execution state separate from scientific interpretation: a completed run can be negative, inconclusive, or invalid. A failed run is still a real outcome.` / `Failure to establish equivalence does not by itself establish non-equivalence` / `If the interval crosses an equivalence boundary, do not turn a failed confirmation gate into a refuted population claim` / `Distinguish failure of a registered decision rule from proof of the opposite claim` / `non-significance and overlapping intervals do not establish equivalence` / `Equal titles or effective batch sizes do not establish the same experiment` / `A returned ID or a completed card does not prove a claim`；全库 `非等价` 0 命中）

- **★决策规则必须在看结果之前定下，事后补的规则只能标"回溯/探索"，不能当确认**：原文 `Fix the rule before examining results; label retrospective or exploratory analyses honestly`，配套要求一次写清七件事：`the question, plausible alternative explanation, observation that distinguishes them, controls, comparison unit, authorized budget, and decision rule`。→ 判据：**"看到结果再决定什么算成功"等于没有判定**——规则的作用是把"我想让它成立"挡在外面；七件套里最容易漏的是"能区分两个解释的那个观测"，缺它跑完也只能得到"有变化"。**提升层**：工作流（评测设计）/ 可复用 Skill（判定契约）。
- **★执行态与解释态是两个轴：跑完了可能是 negative / inconclusive / invalid，跑挂了也仍是真实结果**：原文 `Keep execution state separate from scientific interpretation: a completed run can be negative, inconclusive, or invalid. A failed run is still a real outcome.`。→ 判据：**把"完成"当"有结论"是评测里最常见的越权**——`invalid`（协议坏了、数据串了）必须与 `negative`（效应不存在）分开记录，否则一次坏运行会被写成"该方法无效"；反之失败运行里的报错、耗时、覆盖率仍是证据。**提升层**：工作流（结果分型）/ 可复用 Skill（状态枚举）。
- **★等价性有四条误推，缺一条就会把"证不出来"写成"证否"**：原文四条——`Failure to establish equivalence does not by itself establish non-equivalence`；`If the interval crosses an equivalence boundary, do not turn a failed confirmation gate into a refuted population claim`；`Distinguish failure of a registered decision rule from proof of the opposite claim`；`non-significance and overlapping intervals do not establish equivalence`。→ 判据：**"没通过确认门"与"反命题成立"之间差一个等价界**——不显著只说明"在这个样本量下没看见"，区间跨过等价界说明"既没证明等价也没证明不等价"；四种情形都要在结论句里显式写"未确定"，不能二值化。**提升层**：可复用 Skill（统计表述）/ 模型（结论纪律）。
- **★"是不是同一个实验"要按 ID + 配置逐项对齐，标题相同或 batch 相同都不算**：原文 `follow its own experiment ID and match the project, run, data, model, seed, endpoint and relevant configuration`、`Check host, microbatch and accumulation when they distinguish the runs`、`Equal titles or effective batch sizes do not establish the same experiment`。→ 判据：**可比的单位是"配置相同的运行"，不是"名字相同的运行"**——同名脚本换 seed、换 host、换累积步数就是另一个实验；把差异项列出来再决定能不能合并比较。**提升层**：工具（实验身份）/ 工作流（跨运行汇总）。
- **★写回知识库后必须读回；"返回了 ID""卡片完成了"都不构成结论存在**：原文 `A returned ID or a completed card does not prove a claim`、`Read new or changed records back, including their relationships`；另有两条时效规则——`Historical reports can contain expired restrictions`、`Mark unknowns and look for newer attempts before treating an old limitation as current`。→ 判据：**写入成功是传输事实，读回一致才是存储事实**——关系字段（属于哪个系列、依赖哪次运行）最容易在写入时丢；旧局限要标注"截至某次尝试"，否则会被当成今天的约束。**提升层**：工作流（知识回写）/ 工具（读回校验）。
- **提升层**：工作流 / 可复用 Skill / 工具 / 模型。触发词：决策规则先于结果、预注册、回溯分析、执行态与解释态、inconclusive、invalid、等价性误推、非等价、等价界、确认门、不显著不等于等价、同实验判定、experiment ID、配置对齐、读回校验、返回 ID 不算结论、局限时效。

## r1092A · "通过"必须归因于当前代码：过期绿、错因绿、未跑过的改动行都不算验证

> 来源：GitHub `isaacs/ubqtest`·`README.md` 12,480B / hash `a542b3528494`（2026-12-05 r1092A 本轮 raw 一手实拉；逐串命中 `A test with no assertion fails` / `A promise that nothing waits for fails` / `Work that goes on after the test ended fails` / `A test that leaves process.env changed fails` / `Checks that the last result of each test is a pass, that it is the result of the code as it is now, and that each changed line ran in a test. Runs no test` / `the output is the evidence for the last message of an agent or a pull request` / `Runs the tests that ran code that changed after their last run` / `Shows only the failures that the commit does not have`）

- **★"上次是通过的"不是通过：绿必须同时满足三条——最近结果通过、结果是当前代码跑出来的、每条改动行都被某个测试执行过**：`ubq check` 明确三查并 `Runs no test`，其输出被定位为"agent 最后一条消息或 PR 的证据"。→ 判据：**通过有三重时效**——结果时效（最近一次）、代码时效（对应现在这版代码）、覆盖时效（改过的行真的跑过）；缺任一条，绿只说明"历史上某个版本曾经可以"。报告里要写清这三条各自的证据，不能只贴一个绿色标记。**提升层**：工作流（完成判定）/ 可复用 Skill（验收回执）。
- **★"错因通过"要按四类硬规则拦：无断言、无人等待的 promise、测试结束后仍在跑的工作、遗留的环境变量变更**：原文把这四条直接定义为失败（`A test with no assertion fails` 等），而不是靠人 review。→ 判据：**能通过的坏测试比失败的测试更危险**——它把"什么都没验"伪装成"验过了"；这四条共同点是"副作用没被收干净/断言没落地"，应做成静态或运行时规则自动拦截，而不是写进评审清单靠自觉。**提升层**：工具（测试框架规则）/ 工作流（可信绿）。
- **★测试选择要按"改动影响面"而不是按目录：跑改动行曾覆盖过的测试 + 新测试文件 + 上次失败的测试；比较基线只看"这个提交新增的失败"**：`--changed` 的口径是"ran code that changed after their last run"，`--baseline <commit>` 只显示该提交没有的失败，`--repeat n` 统计每个用例的失败次数找 flaky。→ 判据：**增量验证要三个集合的并集**（受影响 + 新增 + 上次红），否则改一行只跑同目录会漏掉跨模块覆盖；而对比历史时若不减基线，会把上一版就存在的红算成这次引入的。**提升层**：工作流（增量回归）/ 工具（选择与基线）。
- **提升层**：工作流 / 工具 / 可复用 Skill。触发词：stale pass、通过要归因当前代码、三条时效、changed line 未被测试、错因通过、无断言、未 await promise、测试后仍有工作、env 泄漏、--changed、--baseline、flaky repeat、可信绿。

## r1092B · 完成门的三条边界：前置资格不等于验证、替身运行不与真实同表、联合修复要"原码红/候选绿"

> 来源：GitHub `charlieanna/autocode`·`README.md` 14,521B / hash `748509f50bfc`（2026-12-05 r1092B 本轮 raw 一手实拉；逐串命中 `Failed prerequisites pause before model dispatch; readiness never replaces verification` / `Fake-provider rows are kept separate and never mixed with these` / `The table is generated, never edited by hand` / `False completions` / `The joint regression must fail on the combined original code and pass on the exact candidate trees` / `Separate green repository tests cannot finish this flow`）

- **★前置资格（preflight/readiness）与完成验证是两个门：前者失败要在开工前停，前者通过也不代表后者成立**：原文 `Failed prerequisites pause before model dispatch; readiness never replaces verification`。→ 判据：**"环境就绪"回答的是"能不能开始"，不是"做完没有"**——把 preflight 绿当成完成证据，是把自己的准备动作记成对方的成果；两个门要分别留证。**提升层**：工作流（双门验收）/ 可复用 Skill（完成门清单）。
- **★替身/合成运行的结果不得与真实运行同表混算，且汇总表必须由脚本从原始记录生成、不得手改**：`Fake-provider rows are kept separate and never mixed with these`、`The table is generated, never edited by hand`，并单列 `False completions`（假完成次数）。→ 判据：**报告的可信度取决于"哪些行不该放一起"**——模拟环境的通过率混进真实环境会系统性抬高结论；手改表格则让"数字可追溯"失效。指标里要有"假完成"这一列，因为"全部跑完但结论错"比"失败"更危险。**提升层**：工作流（结果台账）/ 可复用 Skill（可靠性表模板）。
- **★跨仓/跨模块的修复只认联合回归：合并后的原始代码上必须红、确切候选树上必须绿；各仓各自的绿不算完成**：`The joint regression must fail on the combined original code and pass on the exact candidate trees`、`Separate green repository tests cannot finish this flow`。→ 判据：**分别绿只能证明"各自没坏"，不能证明"合起来的问题被修了"**——跨边界缺陷的验收对象是组合态；两侧都绿而联合仍红，说明修的不是那个 bug。**提升层**：工作流（跨边界验收）/ 可复用 Skill（联合回归用例）。
- **提升层**：工作流 / 可复用 Skill。触发词：readiness never replaces verification、preflight 不等于完成、fake-provider 单列、表由脚本生成、false completions、joint regression、combined original 红、candidate trees 绿、各仓绿不算完成。

## r1093B · 赢要赢过"最强替代"，不是赢过裸读（来源：raw.githubusercontent.com/garrytan/gstack/main/README.md 17,277B `e7aee22106da`，2026-12-05 r1093B 一手实拉；逐串命中 `caught 78.9% of planted bugs vs 42.2% for one plain read` / `the preregistered primary test ... compared the panel against two plain reads plus the second-model reviewer ... neither model met the no-worse bar and the panel was not shown to beat that substitute either` / `at $1.60 vs $0.66 per run (~2.4x cost)`）

- **★对照组要选"用户真正会退回去用的那个方案"，不是最省事的那一个**：多评审面板对"一遍普通读"是 +36.7 个百分点，但对"两遍普通读 + 第二模型评审"的预注册主检验**没达到不劣于**，也没证明更强——即"便宜的替代方案"本身就已经吃掉大半增益。→ 判据：**先问"不装这个，我会怎么做"，把那个做法当基线**；拿裸读当基线会把"多跑几遍"的收益算成"这个方案"的收益。→ **提升层**：工作流（评测设计）/ 模型（结论修正）。触发词：最强替代基线、no-worse bar、预注册主检验、多跑几遍的收益、裸读不算基线。
- **★预注册的主检验没通过，就不能用次级指标宣布胜利**：作者把"对裸读 +36.7"写在最前，同时明确"预注册的主检验没达标"——两个数字都公开，读者自己判断。→ 判据：**主检验与事后挑的对比要分开写**；只报赢的那条等于换题目。→ **提升层**：工作流（结果披露）。触发词：预注册、主检验未过、次级指标、事后对比、换题目。
- **★增益必须和成本同格：2.4 倍价钱换来的是 +36.7 点，也可能换来 0**：同一套面板在另一个模型上只有 +13.3 点且置信区间跨零（−2.0 到 +28.7）。→ 判据：**跨模型复现时置信区间跨零就要写"未复现"**，不能写"同样有效"。→ **提升层**：工作流（成本-增益联报）/ 模型（泛化边界）。触发词：成本增益同格、2.4x、置信区间跨零、未复现。
- **★"第二模型只加一遍"是性价比拐点，要单独测**：在两次普通读之上只加一个异模型评审，就 +14.4 点（+5.9~+23.0），接近整套面板增益的一半而成本低得多。→ 判据：**先测最便宜的那一档增量，再决定要不要上全套**；否则容易为最后几个点付 2.4 倍。→ **提升层**：工具（评审配置）/ 工作流。触发词：第二模型评审、性价比拐点、先测最小增量、别一上来全套。

## r1093C · 冲突证据两条都留、缺的构建要问、技能"真被读"要看 trace（来源：raw.githubusercontent.com/curio-inc/mycrew-claude-skill-starter/main/README.md 9,463B `8e434ed0e492`，2026-12-05 r1093C 一手实拉；逐串命中 `The generated text should preserve where each result came from and which checks are still open.` / `keep both QA results and identify what still needs to be confirmed` / `Confirm it asks which build was tested and leaves production deployment pending.` / `Look for the read of .agents/skills/release-readiness-brief/SKILL.md in the JSON trace.`）

- **★互相矛盾的证据两条都留，不许择一，也不许平均掉**：同一功能的两份 QA 记录（4 行含表头 / 3 行不含表头）必须并列呈现各自来源，让读的人看到"同一件事被两次测出不同结果"，而不是合成一个"约 3~4 行"。→ 判据：**合矛盾＝制造一个假事实**；摘要的职责是标出冲突，不是替人裁决。→ **提升层**：工作流（证据保真）/ 模型（禁止静默调和）。触发词：冲突证据、两条都留、不许择一、不许平均、来源并列。
- **★缺一个决定性事实时，正确输出是"问出来 + 留 pending"，不是补一个合理的**：摘要必须问"测的是哪个构建"，并把生产部署标成待定；写"已准备就绪"就是把未验证当已验证。→ 判据：**完成度由"还开着什么"定义**——一行 pending 比十行结论更能防止假完成。→ **提升层**：工作流（交付形态）。触发词：哪个构建、留 pending、生产部署待定、别写就绪、缺事实要问。
- **★"技能有没有被用上"要看 trace 里的读文件事件，不能看输出像不像**：评测时用只读 + 临时 + 忽略用户配置的会话跑（`--sandbox read-only --ephemeral --ignore-user-config --json`），在 JSON trace 里确认读到 `.agents/skills/<name>/SKILL.md`，再评结果。→ 判据：**输出风格是弱证据，加载事件是强证据**；不做这一步，"技能有效"可能只是模型本来就会。→ **提升层**：工具（评测脚手架）/ 工作流。触发词：trace 证据、技能真被读、read SKILL.md、read-only ephemeral、输出像不算用了。多 agent trace、span 层级、handoff span、trace_include_sensitive_data、脱敏先于导出、flush_traces、group_id。

## r1094C · 阶段门只看退出码与非作者判决、进度落在单一状态文件、声明要给证据路径（来源：raw.githubusercontent.com/seno76/claude-code-sdlc-pipeline/main/README.md 17,149B `17b87c3c84dd` + raw.githubusercontent.com/Wil12Fred/agent-plugins/main/README.md 24,223B `bb317bda36b5`，2026-12-05 r1094C 一手 raw 实拉；逐串命中 `A stage closes only after validate_artifact.py exits 0 and a reviewer who did not write the artifact gives a verdict.` / `State lives in docs/pipeline-state.yaml.` / `The orchestrator is the only agent that reads the whole plan.` / `which practices this repository has adopted, each with the paths that prove it` / `which executables sit outside the code directory, and which are declared exceptions rather than nobody's decision. Exits 7 when anything is undeclared`）

- **★阶段关闭条件只有两条：校验器退出 0 + 非作者评审给出判决；两者缺一都不算过**：`A stage closes only after validate_artifact.py exits 0 and a reviewer who did not write the artifact gives a verdict.`。→ 判据：**"做完了"必须由外部信号定义**——自查通过、口头说没问题、计划里写了"待验证"都不是关闭；把条件写成可执行的两条，谁都能复核。→ **提升层**：工作流（阶段门）/ 工具。
- **★进度落在单一状态文件，不落在对话里；编排者是唯一读全量计划的人，每个执行者只拿自己那份任务+技术栈档案+涉及文件**：`State lives in docs/pipeline-state.yaml.`、`The orchestrator is the only agent that reads the whole plan.`。→ 判据：**状态在对话里＝换会话就失忆**；单一文件让"现在到哪一步"可查询，也让"谁该读多少"有边界——上下文按任务给，不按全量给。→ **提升层**：工作流（上下文治理）。
- **★自检要"每条实践附证明它的路径"；声明了例外却没人认领的要非零退出**：`each with the paths that prove it`；`which are declared exceptions rather than nobody's decision. Exits 7 when anything is undeclared`。→ 判据：**"我们采用了 X"必须能指到证据**——目录结构、配置文件、脚本都是证据；"没人决定"与"明确豁免"必须分开，后者要写进声明，前者应让检查失败。→ **提升层**：工具（仓库自检）/ 工作流。
- **提升层**：工作流 / 工具。触发词：阶段关闭两条件、validator 退出 0、非作者判决、pipeline-state.yaml、只有编排者读全量、每条实践附证据路径、未声明例外退出 7。

## r1095A · 单项可以一票否决、缺证据算未验证、轮次按"候选版本"计费（来源：raw.githubusercontent.com/jpnulls/gauntlet-loop/HEAD/README.md 12,456B `38d7b2ed8328`，2026-12-05 r1095A 一手 raw 实拉；逐串命中 `Each critic rates five criteria from 0–2.` / `An average cannot hide a failed category, and a serious defect blocks approval even when a total reaches nine.` / `Missing evidence is **unverified**, not an assumed pass.` / `Critics inspect the same frozen version.` / `One round means one candidate assessed.` / `Completing evidence or a full review of the same unchanged candidate does not spend another round. A changed artifact does.`）

- **★评分表必须带否决权：某一维失败或存在严重缺陷，即使总分到 9 也不通过**：`An average cannot hide a failed category, and a serious defect blocks approval even when a total reaches nine.`。→ 判据：总分是**排序工具**，不是**放行工具**；四个维度各设"及格线 + 致命项清单"，任一触发即整体不通过，避免"三项满分掩盖一项崩"。→ **提升层**：工作流（验收口径）。
- **★缺证据写"未验证"，不写"默认通过"；渲染类必须看真实截图/渲染页**：`Missing evidence is unverified, not an assumed pass.`。→ 判据：评审表每格三态（通过/不通过/未验证），**未验证不能折算成分数**；"我看代码觉得没问题"不算看过渲染结果。→ **提升层**：工作流 / 工具。
- **★轮次预算按"候选版本"计费，不按"评审动作"计费**：`One round means one candidate assessed.`、`Completing evidence ... of the same unchanged candidate does not spend another round. A changed artifact does.`。→ 判据：**补证据、重跑同一份检查、换个评委看同一版都不花轮次；产物一改就花一轮**——这条防的是"用反复评审冒充迭代"。评审对象必须是同一份冻结快照（`Critics inspect the same frozen version`）。→ **提升层**：工作流（预算治理）。
- **提升层**：工作流（验收/预算）。触发词：一票否决、平均分骗人、严重缺陷、9 分也不通过、未验证不是通过、缺证据、冻结版本、同一份快照、轮次怎么算、改一次算一轮、补证据不花预算。

## r1095B · 假规格自检、证据两轴、验证器校准、测试双对照（来源：raw.githubusercontent.com/logannye/nyestack/HEAD/skills/verify-contracts/SKILL.md 8,352B `978c9b4a4fca` + skills/test-contract/SKILL.md 1,875B `d8a1a70c6bbd` + skills/maintain-proofs/SKILL.md 2,001B `6a6eb8bf6b70`，2026-12-05 r1095B 一手 raw 实拉；逐串命中 `Could every stated contract hold while the operation still gives a wrong answer?` / `A sorter that always returns an empty sequence satisfies "the output is ordered."` / `An impossible precondition proves every postcondition vacuously.` / `Record both **what was checked** ... and **how** ... The two choices are independent.` / `Confirm **which step detects which break**.` / `A failure here may expose accidental coupling to internal structure.`）

- **★写完规格先做"错实现也能通过吗"自检**：`Could every stated contract hold while the operation still gives a wrong answer?`——排序器永远返回空序列，满足"输出有序"却丢光数据。→ 判据：每条规格必须能挡掉一个**合理的错实现**；补一条"输入元素与重数必须保留"这类守恒条款。另查前置条件不能不可满足（`An impossible precondition proves every postcondition vacuously`），否则整条规格空真。→ **提升层**：工作流（规格质量）。
- **★证据要两轴都写：查的是什么 × 怎么查的，两者独立**：`Record both what was checked (source, executable, extracted model, or separate model) and how (proof, exhaustive search within bounds, or testing).`。→ 判据：只写"已验证"不合格——**抽象模型跑通不等于源码成立**，有界穷举不等于无界证明；超时、搜索未完成、证明义务未清偿一律记"不确定"，不得当通过。→ **提升层**：工作流 / 工具。
- **★验证器先做"检出能力校准"：基线 → 注入一个该属性会抓到的破坏 → 看是哪一步抓到哪一个 → 丢弃改动复现基线**：`Confirm which step detects which break.`。→ 判据：**没被破坏过的校验器只是装饰**；检出成功也只证明"对这一种破坏敏感"，不能外推成"能抓所有错"。→ **提升层**：工具 / 工作流。
- **★行为测试要过双对照：注入行为变更必须失败，行为保持的重构必须通过**：前者证明断言有牙（`confirm it fails for the expected observation`），后者防"测试锁死内部结构"（`A failure here may expose accidental coupling to internal structure`）。→ 判据：只做前者会把重构变成红灯，只做后者抓不到回归；两个对照都要报告实际结果，只在脑子里推理的要标注"仅推理未跑"。→ **提升层**：工作流 / 工具。
- **★证据有保质期：代码、配置、依赖、调用方、验证工具任一变化后，逐条重判假设是否还成立，只更新受影响项**：`decide whether the original assumptions still hold`、`Update the checked revision only after the relevant evidence supports the new conclusion`。→ 判据：**"同一份源码 + 换了隔离级别"也能让证明失效**；未解决的结论保持可见，不许因为"上次通过了"就默认继续通过。→ **提升层**：工作流（证据治理）。
- **提升层**：工作流 / 工具。触发词：假规格、空序列、空真、前置条件不可满足、证据两轴、查了什么怎么查、抽象模型不等于源码、检出能力、变异校准、双对照、重构红灯、证明过期、证据保质期、超时算不确定。

## r1096A · 标准下测出的改进不证明标准有效、标准换版自身要过闸、评测期冻结记忆与查询预算（来源：raw.githubusercontent.com/bowen31337/rsi-agent-skills/main/README.md 12,716B `924c56332a68`，2026-12-05 r1096A 一手 raw 实拉）

- **★"在某个标准下测出的提升"永远不能证明这个标准有效：标准变更与能力提升必须分开举证**：`improvement measured under a rubric is never evidence that the rubric is valid`；`A higher agent score or judges agreeing more doesn't count`（有效性要用人类/结果标签单独测）。→ 判据：**当被评对象能影响评分方式时，之后每一次"改进"都不可验证**——所以评分标准在评测周期内固定、只由人在周期之间改；**"分数涨了"与"尺子准了"是两份证据，不能互相顶替**。
- **★评分标准自身换版要过闸：用"永远通过的假标准"和"判定翻转的假标准"各测一次，且新版要同时对当前版与原始版校验**：`every campaign the gate must reject a planted always-pass rubric and a verdict-flipped one`；`New versions are checked against the current and the original version`。→ 判据：**与验证器校准那条同一原理、对象不同**——那条校准"检查器能不能抓到破坏"，这条校准"评分标准能不能拒掉假标准"；**只跟上一版比会一路漂移**，所以永远留一个原始锚点。
- **★评测期冻结记忆，GATE 只回 pass/fail 且有查询预算、预算用完即退役**：`A frozen memory snapshot during evaluation, so memory can't become a lookup table for the test`；`GATE returns pass/fail only, under a query budget, and is retired when the budget is spent`。→ 判据：**被评对象能写记忆，就能把答案背进去**（评测期只读快照）；**能反复查询就能试到通过**（只回通过/不通过 + 限次）；**预算不能因为换了标准而重置**，否则换版就是刷新额度。
- **提升层**：模型（评测效度）/ 工作流（标准治理）。触发词：标准有效性、rubric 不能自证、分数涨了不等于尺子准、假标准、永远通过的标准、判定翻转、原始锚点、标准漂移、冻结记忆、查询预算、GATE 只回 pass/fail。

## r1096B · 确定性门要能短路并"删掉已核项"、按节哈希增量重跑、能力缺失时结论封顶标 NOT_RUN、基准分两层植入（来源：raw.githubusercontent.com/JimKrider/trip-sitter/main/README.md 20,714B `f69e0a21d0fc`，2026-12-05 r1096B 一手 raw 实拉；与 §先确定性规则再模型判分 互补——那条管顺序，本条管短路成本、切片与缓存）

- **★确定性门先行且必须能短路；它证过的项要从下游切片里删掉，同一事实只核一次**：`Verifies manifests ... Zero LLM tokens`；`slices the document ... filters out KEY1_VERIFIED paths/flags from slice__proof.md, and preserves a global equation/constant index in slice__quant.md`；`--abort-on-key1-fail` 时 `NO-GO short-circuits immediately at 0 LLM tokens`。→ 判据：**"先跑脚本再让模型看"若不给下游减负，就是白跑一遍**——切片要按通道职责切、并删掉已证项；**短路要能报"0 花费"**，否则只是更快地花同样的钱。
- **★按节内容哈希做增量重跑：干净节标 SKIPPED_CLEAN_CACHE，只重跑脏节，且允许"只跑确定性门"**：`.tripsitter/runs.jsonl caches per-section SHA-256 hashes and per-channel verdicts (SKIPPED_CLEAN_CACHE on Pass 2+, dirty-section-only slices, --key1-only for deterministic-only runs)`。→ 判据：**缓存键是内容哈希，不是时间戳**——时间戳会让没改的文档重跑、改过的文档漏跑；**"跳过"要留一个可区分的状态**，别把跳过写成通过。
- **★能力不全时结论要封顶并显式标 NOT_RUN，不能拿单上下文冒充全通道**：`Browser surfaces operate in single-context 5-lens advisory mode (Key 1 and isolated Key 2 subagents = NOT_RUN, capped at DRIFTING -- REVISE)`。→ 判据：**每个结论等级要绑定"必须跑过哪些通道"**；缺通道就降级到建议级并在报告里写 `NOT_RUN`——**"没跑"与"跑过且通过"必须在同一行里能分开**。
- **★基准要分两层植入缺陷，且校准时关掉 fail-fast**：`Inspect the intentionally sabotaged benchmark fixture (13 planted defects)`；`the benchmark report above runs Preset: full without fail-fast to calibrate all 6 planted Key 2 blockers`。→ 判据：**只植"第一层该抓"的缺陷，会掩盖第二层永远跑不到的事实**——校准下游通道时必须临时关掉短路；这与"验证器检出校准"互补：那条管"抓不抓得到"，本条管"下游有没有机会跑"。
- **提升层**：工作流（检查编排/成本）/ 工具（切片与缓存）。触发词：两把钥匙、零 token 门、短路、KEY1_VERIFIED、切片按通道、常量索引、SKIPPED_CLEAN_CACHE、内容哈希缓存、只跑确定性门、NOT_RUN、结论封顶、fail-fast 校准时关掉。

## r1096C · 多假设并行且各带可证伪条件、阈值拒绝收敛本身就是未校准的证据、迭代用同一冻结输入与同一评测器（来源：raw.githubusercontent.com/Furox-Art/quantum-reasoning-skill/main/README.md 21,184B `c6ea8fc2dd03` + raw.githubusercontent.com/susuky/productive-ui/main/README.md 7,578B `8ad0d0bd6e8f`，2026-12-05 r1096C 一手 raw 实拉）

- **★多个真正不同的假设要同时存活，各自绑可证伪条件，新证据到达时可复活旧分支，最后才收敛**：`keeps several genuinely different hypotheses alive, tests each against evidence and tools, revives alternatives when new evidence arrives, and collapses to the best-supported answer only at the end`。→ 判据：**只留一条主线，等于在证据到齐前就把猜测当结论**；每个假设必须写"哪条观测会杀掉它"（杀不掉的是信念不是假设）；**收敛动作要留时间戳与依据**——"因为只有它还在"不算依据。
- **★"阈值拒绝收敛"不是保守，是默认参数未校准的证据**：`including the scenario where the thresholds refuse to collapse, the clearest evidence they are uncalibrated defaults`。→ 判据：**跑边界输入**——该收敛时不收敛、该拒绝时不拒绝，两者都说明阈值不可信；**别把"系统很谨慎"当作准确率**；阈值要能用已知答案的样本反推，而不是凭感觉设一个数。
- **★迭代改进要用同一冻结输入与同一评测器：把"没退化的通过数"与"新增的改进量"分开报**：`Three separate fresh builder contexts received the same frozen shipping input and ordinary briefs`；`The refined queue passes the unchanged 11/11 shared task evaluator. At 390 px, doubled text stays within 390 px, compared with 545 px in the first delivered output`。→ 判据：**换评测器就换掉了尺子，改进量不可比**；**"仍通过 11/11"证明没退化，"390 vs 545 px"证明有改进**——两句话缺一，读者只能信一半；首次交付与后续微调的测量要分开存档，别把后测写成前测。
- **提升层**：模型（假设管理）/ 工作流（校准与迭代计量）。触发词：多假设并行、可证伪条件、复活分支、最后才收敛、阈值拒绝收敛、未校准默认值、边界输入、冻结输入、同一评测器、11/11 没退化、改进量分开报。

## r1097B · 四态结论要有"非劣"和"不确定"出口、A/A 先测噪声底、多重比较与顺序停止（来源：raw.githubusercontent.com/otaviobarros/seatrial/main/README.md 37,234B（本轮 seed 命中的 README 实拉，含 516 行分页）, 2026-12-05 r1097B 一手 raw 实拉；逐串命中 `reports `improved`, `non-inferior`, `regressed`, or `inconclusive`` / `the same arm twice measures the noise floor` / `a case that still gets `improved` or `regressed` is `noisy`` / `Holm or Benjamini-Hochberg correction, sequential stopping, a pooled verdict per skill, and an A/A noise floor` / `--pilot with `--sequential`: one trial per arm and host first, then the projected cost; stops when above `--max-cost-usd`` / `exits 4 on a regression`）

- **★结论至少四态：improved / non-inferior / regressed / inconclusive**：简化或换便宜模型时判据是"不显著变差（非劣）"，不是"必须更好"；证据不足必须允许 inconclusive，出口码只对 regression 报警。→ 判据：**只有"更好/没更好"两态，会把所有中性结果误判成失败，逼着人放弃简化**。→ **提升层**：模型（判定口径）/ 工作流。触发词：非劣、四态结论、inconclusive、fail-on-regression。
- **★先跑 A/A 测噪声底，再做多重比较校正与顺序停止**：同一设置跑两臂，A/A 里仍报 improved/regressed 的用例直接标 `noisy`，其后的差异不得当结论；多条断言同时比要用 Holm 或 BH 校正；顺序停止必须预先声明检查点（如 5、10 次），不能"看到显著就停"。→ 判据：**差异跨不出噪声底就是没差异**；边跑边看再停会系统性放大假阳性。→ **提升层**：工作流（评测统计）/ 工具。触发词：A/A、噪声底、Holm、顺序停止、noisy。
- **★先 pilot 估总价，再按 max-cost 熔断**：每个 arm 先跑一例估全程花费，超预算即停或改设计。→ 判据：**评测预算要事前封顶，不是跑完再心疼**；成本未知的对比实验不该直接全量开跑。→ **提升层**：工作流。触发词：pilot、max-cost、评测预算封顶。

## r1097C · 离线重放用"录制好的判定"，检测不调模型不联网，只判自己不监控活体（来源：david-engelmann/westering README 13,531B `1a9a89b6f55e`, 2026-12-05 r1097C；逐串命中 `It reads recorded traces of agent work` / `Plays back recorded severity and recovery answers from fixture files` / `does not: Call a model or the network` / `Detect ... Decide with a model whether a stall happened` 的否定列 / `Westering does not: Watch or touch a live agent or fleet`）

- **★判定用录好的答案做 fixture，检测器本身不调模型、不联网**：把"严重度/是否恢复"的判定结果录成 fixture，重放时只做比对，保证同一轨迹每次得到同一结论。→ 判据：**判定通道一旦引入模型或网络，复现性就没了**；要改判定，改 fixture 而不是改运行时。→ **提升层**：工具 / 工作流。触发词：录制判定、fixture、不调模型、不联网。
- **★工具只判自己那一层，不越界去监控活体或替人做救援记录**：它读已落盘的轨迹，不监听正在跑的 agent；"只有人能做的救援"由别的工具记录。→ 判据：**职责边界写进"不做什么"清单**，比写在"做什么"里更有效；越界监控会引入权限与实时性问题，且让结论无法离线复核。→ **提升层**：工作流。触发词：不监控活体、职责边界、不写人类救援记录。

## r1100C · 配置改动要过"海试"：改前/改后同批任务跑真实 CLI、给可门禁的统计结论；验收成本按"免费自检→小样本试跑→全量"递增（来源：raw.githubusercontent.com/seatrial-sh/seatrial/main/README.md 17,804B `ed2bb2f7ebb3`，2026-12-05 r1100C 一手 raw 实拉；逐串命中 `CI and A/B testing for your coding agent's setup` / `One lucky run makes a change look helpful; a silent regression surfaces weeks later` / `runs the same tasks repeatedly on your before and after setups using the real Claude Code and Codex CLIs, grades every run with Python code (not another LLM judge)` / `three plain sentences — what happened, how sure it is, and what to do next` / `shows the trial plan and baseline cost estimate (using a 1-trial pilot on new repos), and waits for your approval` / `seatrial check-case  # prove every grader works (0 model calls)`）

- **★改 skill / 指令文件 / MCP 描述 / 模型之后，要在"改前 vs 改后"两套配置上跑同一批任务、每例重复多次，用代码评分并给统计结论，才能说"这个改动更好"**：单次好运是噪声，静默退化要几周后才以"感觉变差了"出现。→ 判据：**配置类改动默认是实验，不是发布**——先写判据（哪批任务、什么指标），再改，改后同批复测；结论固定三句话"发生了什么 / 有多确定 / 下一步做什么"，有不确定度才敢拿去门禁 merge。与 av 的 A/A 噪声底互补：那条测**测量系统本身的抖**，本条测**两套配置的差**。→ **提升层**：工作流（变更准入）/ 可复用 Skill（海试模板）。触发词：改前改后、同批任务、重复跑、代码评分、统计结论、三句话结论、一次好运不算数。
- **★验收成本按阶梯递增：先 0 模型调用的评分器自检，再 1 次试跑估基线成本并等批准，最后才全量**：`check-case` 在没有任何模型调用时证明每个 grader 对已知样本判得对；新仓库先跑 1 次 pilot 出预算。→ 判据：**最贵的错误是"评分器坏了还跑全量"**——先花零成本验证"尺子准不准"，再花小钱验证"跑得通不通"，最后才花钱换结论；把预算摆在批准之前，避免一次实验把额度烧在无效指标上。→ **提升层**：工作流（成本阶梯）/ 工具（grader 自检）。触发词：0 模型调用、grader 自检、1-trial pilot、先估预算再跑、尺子先校准。

## r1101B · 先写"这次测量要支撑哪句话"；量级先过物理上界；计时区内要证明工作真发生了（来源：raw.githubusercontent.com/wilbeibi/wilbeibi-skills/main/skills/benchmark-checklist/SKILL.md 3,907B `cb818464b77a`，2026-12-05 r1101B 一手 raw 实拉；逐串命中 `Test the sentence the measurement is supposed to support` / `Write the proposed claim with its metric, workload, and scope` / `Define a correctness check independently of the timing result` / `Removing 10% of a run saves at most 10% of its time, about a 1.11x speedup` / `A result beyond a physical or arithmetic bound needs investigation` / `Validate actual outputs; fast rejection is not fast completion` / `at least five runs per side in alternating order`）

- **★动手前先把结论写成一句话（指标 + 负载 + 范围），再读 harness 看它到底计什么、await 什么、忽略什么；正确性检查必须独立于计时结果定义**：→ 判据：**没有主张就没有"测够没测够"**——先有句子，才知道该跑哪种负载、要不要端到端；正确性若从计时结果反推（"跑得快所以对"），测的就只是速度不是能力。→ **提升层**：工作流（评测设计）/ 可复用 Skill（主张模板）。触发词：先写主张、metric/workload/scope、读 harness、正确性独立于计时。
- **★结果先过物理/算术上界，再谈倍数**：省掉占总时长 10% 的一段，最多约 **1.11x**；超出带宽、核数、受影响时长份额的结果，先当测量 bug 查而不是当突破报。→ 判据：**上界是免费的谎言探测器**——分母摆在那里，任何"提速 5 倍"都要先问"被优化的那段占全程多少"；不做这一步，最容易被"只测了热点函数"骗。与 §r1100C 海试分工：那条管改前改后怎么比，本条管**比出来的数先过常识上界**。→ **提升层**：模型（数量级直觉）/ 工作流。触发词：物理上界、1.11x、去掉 10% 最多省 10%、量级不可能、先当 bug 查。
- **★计时区内必须证明工作真的发生**：数消费掉的迭代器、被 await 的调用、写出的行、返回的字节、实际用到的结果；**快速拒绝不等于快速完成**。比较至少 **5 轮/侧、交替顺序**，记 warmup、原始值、中位数与范围；预算或波动撑不起差异时明确标 `inconclusive`。→ 判据：**"跑完了"和"干完了"是两件事**——空转、缓存命中、异步尾巴跑出计时区，都能造出漂亮的数字；交替跑是为了让机器负载漂移同时作用在两侧。→ **提升层**：工作流（测量有效性）/ 工具（计数器）。触发词：计时区内完成、fast rejection、消费迭代器、5 轮交替、inconclusive。

## 九、实验可信度先验门：样本比例失配 SRM（2026-11-11 r735A 实拉，3 独点）

> 定位：本组管「**这次评测/对照有没有资格被解读**」，是读任何指标之前的一道前置门；与既有 §评测口径/§指标收敛为数值（怎么判分）、§r711B 误判经济学（失败成本选指标）、§r712C 评审独立性（judge 校准）分工——那几条管结果怎么算，本条管数据流本身是否可信。SRM 不过，后面所有分数都是精加工过的噪声。

### 9.1（r735A-1）SRM 是症状不是病因；检测到就必须先定位根因，不能"忽略继续读数"
- **原文**（Microsoft Research KDD 2019《Diagnosing Sample Ratio Mismatch in Online Controlled Experiments: A Taxonomy and Rules of Thumb for Practitioners》，Fabijan 等，一手 WebFetch 200 全文）：「**Just like fever is a symptom for multiple types of illness, an SRM is a symptom for a variety of data quality issues.**」；「A simple statistical check is used to detect an SRM, **correctly identifying the root cause and preventing it from happening in the future is often extremely challenging and time consuming**」；「**Ignoring the SRM without knowing the root cause may result in a bad product modification appearing to be good and getting shipped to users, or vice versa.**」；论文基于「four different software companies in over 25 different products used by hundreds of millions of users」归纳出 SRM 分类法。Tessl `ab-test-validity-checklist`（一手 WebFetch 200 全文）：「if the observed allocation ... deviates significantly from intended ..., the experiment is **invalid until root cause is found**」「**If SRM is detected: stop ship discussion; root-cause first**」，并给出 5 类根因（Logging bugs / Bot filtering 分臂不一致 / Redirects / Telemetry drops / Randomisation bugs·hash collisions）。
- **判据**：① **SRM 检验是"能不能读结果"的准入，不是"结果好不好"的一项指标**——观测到分流偏离预期时，第一动作是停读数、查分流/日志/过滤链，不是去看 OEC 涨没涨；② 结论栏必须写「SRM p 值 + 通过与否」，缺这一项不许写「A 优于 B」；③ **"没找到根因但指标很漂亮"是最危险的组合**（论文原话：坏改动可能显得好并被上线），漂亮结果反而要先当 bug 查（与既有 Twyman's Law 同向但落点是分流而非量级）；④ 与 §agent 12 层栈诊断分工：那条排"生成侧"故障，本条排"采样/分配侧"故障，二者可同时命中。

### 9.2（r735A-2）阈值按功效选 p<0.0001，且检测力随 N 缩放；只跑整体一次会漏掉分维度失配
- **原文**（Tessl 一手全文）：「**p < 0.0001 is the canonical SRM-detection boundary** (the chi-square is super-sensitive at large N; this threshold prevents false-positive SRM alarms)」；χ²=Σ((observed−expected)²/expected)，示例 N=1e6、503k/497k ⇒ χ²=36、p<0.0001；Kohavi 书 + Microsoft 实践给出 guardrail 表（Quality/Engagement/Revenue/Trust 四类），「Percentage-only thresholds on fast endpoints are a trap - use **max(%, absolute)**」。BuildWithAIToday（一手 WebFetch 200 全文）：「chi2 = (n_ctrl − n_trt)² / N」，「For N=100,000 and a 1% imbalance ... chi2 = 10 ... For N=10,000 and the same 1%, chi2 = 1.0, not significant. **So SRM detection scales with N: tiny bugs become detectable at large scales**」；「**Dimensional SRM can mask overall balance** — 10% of US mobile users lost from treatment offset by a 10% gain in control-side desktop users, the overall ratio looks fine but both segments are compromised」；Facebook/Microsoft 的做法是「hundreds of stratified chi-squared tests」；并给出在 10%/50%/100% 计划样本处各跑一次的检查点。
- **判据**：① **不要用 0.05 当 SRM 阈值**——大 N 下卡方过敏，0.05 会把无数正常波动判成故障，0.0001/0.001 才是实践口径（BuildWithAIToday 用 α=0.001、Tessl 用 p<0.0001，二者都是"远严于 0.05"，记为同族不同档）；② **同样的 1% 偏差，N=1万查不出、N=10万就能查出** ⇒ 报「SRM 未检出」必须同时报 N 和阈值，小样本"没检出"不构成可信证明；③ **必须分维度跑**（country/device/new-vs-returning/day），整体比例合格不能替代分段检查，两段各自污染可以互相抵消；④ guardrail 阈值用 `max(百分比, 绝对值)` 双下限，纯百分比在快端点上形同虚设；⑤ 检查点前置到 10% 样本，早发现省整轮流量。

### 9.3（r735A-3）SRM 不能靠重加权"修"回来；唯一可靠动作是修 bug 后重跑
- **原文**（BuildWithAIToday 一手全文「Why results from SRM experiments cannot be simply reweighted」）：「A natural instinct when SRM is detected is to **reweight** the two arms to the intended 50/50 ratio using inverse probability weighting (IPW). **This is invalid unless you know the exact selection mechanism**」；「If the selection is non-random and correlated with the outcome ... IPW reweighting will produce a **biased estimate with no guarantee of the direction or magnitude of bias**」；「**The correct remedy is to identify the bug, fix it, and re-run with the corrected logging**」；例外仅当「identify the exact set of users dropped (e.g., a bot filter log exists), **reconstruct the full intention-to-treat population**, and run an ITT analysis」，且「**pre-register this recovery analysis before looking at outcomes**」。Scaledojo（搜索快照交叉）：「When it fails, **the results cannot be trusted, whatever they say**」；并给出 launch decision 须同时过 SRM 门与 guardrail 门。
- **判据**：① **"加权后显著"不是修复，是把未知选择偏差折进估计**——除非能点名被丢弃的确切用户集合并重建 ITT 全样本，否则一律不做统计补救；② 补救分析必须**预注册**（先看结果再挑补救法＝挑 p 值）；③ **SRM 实验的正确产出是根因 + 修复 + 重跑**，不是一份"调整后的结论"；④ 与 §r709B 目标环境验收四态分工：那条管「本地绿≠目标可用」，本条管「采样被污染⇒本轮数据整体不可采信」，是更强的整体否决；⑤ 与既有 §评测产物落盘契约衔接：SRM 判定、N、阈值、分维度结果须一并落盘，便于复盘时证明这轮结论确实是"读过门"的。

### 本轮来源（2026-11-11 r735A 实拉）
- `microsoft.com/en-us/research/publication/diagnosing-sample-ratio-mismatch-in-online-controlled-experiments/` — KDD 2019 Fabijan et al.，一手 WebFetch 200 全文摘要（SRM 症状隐喻、根因难定位、忽略根因的双向误判、4 公司 25 产品经验）。
- `tessl.io/registry/testland/ab-test-validity-checklist/1.1.13/files` — 一手 WebFetch 200 全文（Kohavi/Tang/Xu《Trustworthy Online Controlled Experiments》ISBN 978-1108724265 引用、p<0.0001 边界、χ² 公式与算例、5 类根因、guardrail 表与双下限、pre/post 两次 SRM 门、Twyman/novelty/segment 稳定性）。
- `buildwithaitoday.com/track/experiment-design/learn/exd-sample_ratio_mismatch` — 一手 WebFetch 200 全文（χ²=(n_ctrl−n_trt)²/N、N 缩放算例、分维度掩盖、IPW 无效性、ITT 例外与预注册、10/50/100% 检查点）。
- `scaledojo.dev/genai/learn/ml-serving-and-monitoring/online-experiments-for-ml-systems`、`codecide.net/apps/abs/resources/unequal-allocation-ratios-in-a-b-testing`、`github.com/BlackRaptorAI-Labs/.../experimentation/SKILL.md` — 搜索快照交叉佐证（SRM 作 guardrail、有意不等比例须在实验规格里预声明、Microsoft 约 6% 成熟实验出现 SRM）。**厂商/教程站立场已标注，结论一律经上述一手源交叉后采用。**

## 十、配对显著性与评委一致率口径（2026-11-15 r752A 实拉，3 独点）

> 与 §九 SRM 分工：SRM 是分流比失衡门（这次实验能不能读），本节是同测试集配对判定门（读出来 A 与 B 有没有差别）。先 SRM 后配对，两门缺一不可。
> 与 r562B「平凡基线配对检验」分工：那条给口号（judge 准确率须与平凡基线配对检验），本节给机制（不一致对 / 精确二项 / 适用边界），不重述。

### 10.1（r752A-1）「一致率」不是单一数：分母口径决定结论
- **原文**：Zheng et al. 2023 定义两种计票口径——「**S1** includes non-tie, tie, and inconsistent (due to position bias) votes and **counts inconsistent as tie**；**S2** only includes non-tie votes」。同一批评委票，GPT-4 vs 人类在 S2 下 85%、S1 下 66%；human-human 81% / 63%；随机基线 50% / 33%（3K 专家票 + 3K 众包票，58 名专家标注者，80 题 6 模型）。few-shot 把 GPT-4 换序一致性从 **65.0%→77.5%**，但原文自陈「**high consistency may not imply high accuracy** and we are not sure whether the few-shot examples will introduce new biases」，且「the longer prompts make API calls **4× more expensive**」。
- **判据**：报告「评委与人类一致率 X%」必须同时写三样——① 分母口径（是否含平局票 / 位置不一致票）；② 随机基线；③ human-human 上限（一致率的参照是人-人一致，不是 100%）。一致性提升不得写成正确性提升，few-shot 换来的自洽提升要同时报成本与潜在新偏差。

### 10.2（r752A-2）「A 优于 B」必须同测试集配对检验，两个准确率相减不算证明
- **原文**：McNemar「**the calculations focus on the discordant pairs and ignore the concordant pairs**」，χ²=(|b−c|−1)²/(b+c)（连续性校正）；statsmodels 0.14.6 官方 `mcnemar(table, exact=True, correction=True)`：「If exact is true, then the **binomial distribution** will be used. If exact is false, then the **chisquare distribution** … for large sample sizes」，correction「is used for the chisquare distribution (**if exact is false**)」，精确情形 statistic「contains the **min(n1, n2)**, where n1, n2 are cases that are zero in one sample but one in the other sample」，并明写「**This is a special case of Cochran's Q test**」。
- **判据**：① 统计只用不一致对 b/c（A 对 B 错 / A 错 B 对），一致对 a/d 携带零信息；② b+c<25 走精确二项（默认 `exact=True`），大样本才卡方近似 + 连续性校正，多模型先 Cochran's Q 再两两 McNemar + 多重比较校正；③ 两个独立比例 z 检验把配对样本当独立 → 丢掉「题目难度」这一配对信息、功效更低；④ 结论固定四栏：2×2 列联表 + 检验口径 + p 值 + 效应方向（b/c 谁大）；⑤ **p≥α 只能写「未检出差异」，不得写「等价」**；b+c=0 写「无观察差异」不是等价证明；⑥ 适用边界：只测二值正确性，不比较 AUC / F1 / 校准 / 连续分数；不同测试集、拼接 CV 折（重复观测不独立）、类不平衡下少数类召回一律不适用。

### 10.3（r752A-3）评委自身能力是上限，聚合一致率掩盖难例子集
- **原文**：MT-Bench 数学判错率 **default 14/20 → CoT 6/20 → reference-guided 3/20**，原文「although GPT-4 can solve the problem (when asked separately), **it was misled by the provided answers**」；Krumdick et al. 2025「when not provided with a correct reference, judges show **high agreement with human experts only on questions the judges were able to correctly answer themselves**」「Although aggregate level statistics might imply a judge has high agreement with human annotators, **it will struggle on the subset of questions it could not answer**」，且「a weaker judge with high-quality human references beats a stronger judge with synthetic ones」。论文对 self-enhancement 的官方保留意见同样照录：「Due to limited data and small differences, **our study cannot determine whether the models exhibit a self-enhancement bias**」。
- **判据**：① 客观正确性（代码可跑 / SQL 可执行 / 引文存在）优先确定性核验，不交给评委；② 评委报告按「评委自身能否答对」分层，禁只报聚合一致率；③ 语义任务先写人工参考答案，别只升级评委模型；④ 论文自己判定不了的偏差，报告里不得写成已证实事实。

### 本轮来源（2026-11-15 r752A 实拉）
- `https://arxiv.org/pdf/2306.05685v2`（Zheng et al.《Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena》NeurIPS 2023）— **curl 200 / 1,578,334B，pypdf 29 页 86,228 字全文逐字**：Table 2 一致性 65.0/46.2/23.8% 与 rename 66.2/51.2/56.2%、Table 3 repetitive-list 91.3/91.3/8.7%、Table 4 数学 14/20→6/20→3/20、§3.4「call a judge twice by swapping the order… If the results are inconsistent after swapping, we can call it a tie」、few-shot 65.0→77.5% 与 4× 成本、§4.2 S1/S2、「over 80% agreement, the same level of human-human agreement」、self-enhancement 10%/25% 与作者保留意见。**第一独立域（论文一手 PDF）**。
- `https://www.statsmodels.org/v0.14.6/generated/statsmodels.stats.contingency_tables.mcnemar.html`（statsmodels 0.14.6 官方 API，Published Dec 05, 2025）— **WebFetch 200 全文逐字**：签名 / exact / correction / statistic=min(n1,n2) / 「special case of Cochran's Q test」。**第二独立域（库官方 API）**。
- `https://www.sciencedirect.com/topics/medicine-and-dentistry/mcnemar-test`（《Comprehensive Clinical Psychology》Leon 3.12.4.7.1 +《Handbook of Neural Computation》Kavzoglu 33.3.3）— WebSearch 快照逐字：「the calculations focus on the discordant pairs and ignore the concordant pairs」、χ²=(|b−c|−1)²/(b+c) 与 3.84 临界值、分类器 2×2 表。**第三独立域（教科书章节）**。
- `https://originshq.com/feeds/llm-as-a-judge-vs-human-evaluation`、`https://www.13labs.au/guides/ai-evals-how-to-know-output-is-right`、`https://www.statstest.com/paired-evaluation-mcnemar-test-before-after-classification`、`http://theneuralbase.com/evaluation-framework/learn/intermediate/mcnemar-s-test-for-classifiers`、`https://macmyths.com/how-to-calculate-mcnemars-test-to-compare-two-machine-learning-classifiers`、`https://rottenwifi.com/...` — 六域 WebSearch 快照逐字（85%/81%/50% 与 66%/63%/33% 双口径、Krumdick 2025、JUDGE-BENCH、Shi et al. 位置偏差 150,000 实例、Wataoka self-preference 0.749/0.191、Shi「position bias is strongly affected by the quality gap between the two solutions」、非显著≠等价 / b+c=0 / 多重比较 50 对约 2–3 假阳性 / 不同测试集与拼接 CV 折无效）。**厂商/教程/测评站立场已登记，结论一律经上述论文一手 + 库官方 + 教科书交叉后采用**。
- **实拉诚信登记**：arXiv PDF 经 WebFetch 返回 `application/pdf` 字节丢弃 → 改 Bash `curl -sL` 直取 + pypdf 解析全文（200/1,578,334B）；Columbia/PMC 类页面不属本轮来源。S1/S2 的 85%/66% 具体数值来自二手表逐字，论文一手只给出「S1 / S2 定义 + 3K/58/80 + over 80%」，故报告中该组数字标注为**经二手表逐字、论文定义交叉**，未冒充论文表格一手数值。
- **判非**：`LLM-as-a-judge` 偏差族（position / verbosity / self-enhancement / style bias、双顺序跑、flip rate 0.17–0.50）在豆包自留地 `defaults/wb-context-compressor` §1832 已成体系 ⇒ **WB 0 落地**，本轮改取「统计判定口径」这一正交命题；`McNemar` / `discordant` / `配对检验` / `点估计` 全库 SKILL.md **0 命中**（仅自动化 memory 中 r562B 记「平凡基线配对检验」口号、`meta/agent-evolution` 记 Mann-Whitney U 效应阈值，均异命题）；`confidence interval` 命中属 `agent-evolution` 部署链（离线过滤→灰度→全量），与本轮配对判定分工。按 rules/07「优＝加厚现有」，0 新建 / 0 合并 / 0 删除。

## r1122B · 评委之外：先选对题型，再控住指标数，最后把 agent 评估落到 trace（来源：Eugene Yan《Evaluating the Effectiveness of LLM-Evaluators》`eugeneyan.com/writing/llm-evaluators/` + Hamel Husain《Using LLM-as-a-Judge》`hamel.dev/blog/posts/llm-judge/` + DeepEval《Metrics Introduction》`docs.confident-ai.com/docs/metrics-introduction`、《Task Completion》`/docs/metrics-task-completion` + promptfoo《Assertions》`promptfoo.dev/docs/configuration/expected-outputs/` + LangSmith《Evaluation》`docs.smith.langchain.com/evaluation/concepts` + Azure AI Foundry《Evaluation metrics》`learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-metrics-built-in` + OpenAI Evals README `raw.githubusercontent.com/openai/evals/main/README.md`，2026-12-06 r1122B 十站逐站实拉；与 §十 分工：§十 管「票怎么算显著性」，本节管「题怎么选、指标怎么配、agent 看哪里」）

- **★三种判法不能互换，按任务主客观选型**：Eugene Yan 把评委分三类——direct scoring「more suitable for objective assessments such as measuring faithfulness to a source text or detecting policy violations」；pairwise「typically used—and more reliable—for subjective evals such as persuasiveness, tone, coherence」；reference-based 需要金标。并给出反例：pairwise 在 SummEval 事实一致性上并不优于 direct（gpt-3.5 为 0.45 vs 0.49），原文判断「factual consistency evaluation is more objective than subjective」。→ 判据：**客观项（忠实度/合规/格式）用直接打分或确定性核验，主观项（语气/说服力/可读性）用成对比较，有金标才用 reference-based**；别把"成对更准"当通则套到事实上。**提升层**：工作流（评估选型）。
- **★指标上限 5 个，超出就是没想清楚**：DeepEval 明确「try to limit yourself to **no more than 5 metrics**」，配比是 **2-3 个通用系统指标 + 1-2 个用例自定义指标**；Hamel 把「Too Many Metrics」「Arbitrary Scoring Systems（1-5 分说不清 3 和 4 的差别）」列为最常见错误。→ 判据：**先写"这次评估要支撑哪句话"，再反推 3-5 个指标**；1-5 分必须先给每档可观察定义（Azure 的 groundedness 五档就是范例），否则改二值或成对。**提升层**：工作流（指标设计）。
- **★阈值与权重的聚合语义要写死，否则"通过"是假的**：promptfoo 的 `assert-set` 可整体设 `threshold`（如两条断言过一条即 0.5）；测试级 `threshold` 会**覆盖**单条断言判定，按加权分算；`weight: 0` 表示只收集指标、不参与通过判定；非有限数（NaN/Inf）一律判 0 并记聚合错误。DeepEval 的 `strict_mode=True` 把分数强制二值（1 或 0）并**覆盖 threshold 为 1**。→ 判据：**报告"通过率"必须同时给：阈值、权重、是否 strict、缺失/异常值如何处理**；"weight 0 的指标"只能作观察，不能写进验收结论。**提升层**：工具（门禁语义）。
- **★评委的冗长偏差要用"等长扰动"测，不是靠提示词叮嘱**：MT-Bench 实验里把原答案用 GPT-4 复述但不加新信息、再拼接成更长的干扰项，「Both claude-v1 and gpt-3.5 preferred the longer response more than 90% of the time」；自偏好则是 gpt-4 +10%、claude-v1 +25% 胜率。→ 判据：**上线前跑一组"同义加长/等长改写"对照，测评委是否随长度改判**；评委与被评模型尽量异源，同源必须报自偏好风险。**提升层**：模型（评委选择）/ 工作流（偏差探针）。
- **★agent 的"完成"必须看 trace，文本说完成不算**：DeepEval 的 Task Completion 需要 `input` + `actual_output` + `tools_called` 三件；原文解释为何不能只看文本——「if a restaurant reservation agent replies with 'Booked for tonight,' it's impossible to confirm if the user's goal was met without additional information such as the restaurant name, time, and tools used」；task 也要从整个 case 抽取，因为 `input` 可能歧义（"Can you help me recover?" 可能指账号/文件）。→ 判据：**验收 agent 必须读工具调用序列与实际返回**，把"声称完成"和"副作用发生"分开记；只给最终文本的评估一律标"未验证"。**提升层**：工具（轨迹评估）/ 工作流（验收口径）。
- **★工具调用错要分三类，不能只算一个准确率**：Azure 的 Tool Call Accuracy 给出明确判据——不准确包括「isn't relevant and won't help resolve the user's need」「parameters values that aren't present or inferred from previous interaction」「parameters not present in tool definitions」；准确则要求相关、参数有据、参数在 schema 内。配套还有 Intent Resolution（是否澄清意图/不越界）、Task Adherence、Response Completeness 四项。→ 判据：**工具评估拆成"选错工具 / 编造参数 / 参数越 schema"三条独立计数**，因为修法不同（改路由、改上下文、改 schema）；只看总分无法定位。**提升层**：工具（诊断维度）。
- **★离线与在线是两套口径：线上没有金标，只能引用无参考指标 + 采样**：LangSmith 把评估分为 offline（ curated dataset，跑实验对比版本）与 online（production traces，无 reference outputs，跑 safety/format/reference-free judge，并用「filters and sampling rates to control costs」），并把失败 trace 回流数据集形成闭环。DeepEval 也强调「If you're running metrics in production, you *must* choose a referenceless metric since no labelled data will exist」。→ 判据：**上线前用有参考的离线集，上线后用无参考指标 + 采样**；线上告警只作线索，定论要回到离线集复现。**提升层**：工作流（评估分层）。
- **提升层**：工作流（选型/指标数/验收口径/离线在线）/ 工具（阈值聚合、轨迹、工具错因）/ 模型（评委偏差）。触发词：direct scoring、pairwise、reference-based、指标不超过五个、1-5 分要给档位定义、assert-set、weight 0、strict_mode、等长扰动、自偏好、tools_called、Task Completion、工具调用三类错、offline/online、referenceless。

## 九、实验可信度先验门：样本比例失配 SRM（2026-11-11 r735A 实拉，3 独点）（全文见 references/knowledge-base.md）
## 十、配对显著性与评委一致率口径（2026-11-15 r752A 实拉，3 独点）（全文见 references/knowledge-base.md）
## r1109B · 评测接线不能劫持最终输出：把评测挂到"更晚执行"的旁支（来源：docs.n8n.io/advanced-ai/evaluations/tips-and-common-issues 2026-12-05 实拉）（全文见 references/knowledge-base.md）
## r1110A · 工具评测：任务要"强"、四个副指标各有改法、留出集防过拟合（来源：anthropic.com/engineering/writing-tools-for-agents 14,722B，2026-12-05 实拉）（全文见 references/knowledge-base.md）
## r1110C · 成功标准必须"唯一且可评分"：一个 session 只能定义一个 outcome，且必须带 rubric（来源：platform.claude.com/docs/en/managed-agents/sessions 2026-12-05 实拉）（全文见 references/knowledge-base.md）

## r1114A-2 · 多 agent 的 trace 是账本：span 层级决定归因，脱敏顺序决定会不会漏（来源：OpenAI Agents SDK《Tracing》2026-12-06 实拉）

- **★没有 agent/handoff span，就只能看到总账看不到分账**：SDK 默认把一次 run 包成 trace，再依次包 task、turn、agent、generation、function、guardrail、handoff；handoff 有独立 `handoff_span()`。→ 判据：**要回答"哪个子 agent 烧了多少 token、哪次交接最慢、哪个 guardrail 拦错了"，必须有 agent 与 handoff 两级 span**；只有最终输出，无法把成本归到具体一棒。**提升层**：工具（span 设计）/ 工作流（多 agent 成本复盘）。
- **★敏感数据默认是开的**：`trace_include_sensitive_data` 默认 `True`，generation span 存模型输入输出、function span 存工具入参与返回；审批被拒时，只有该开关为 True 才把自定义拒绝文本写进 span，False 时统一成 `Tool execution rejected`。→ 判据：**生产环境默认关，调试按 run 开**；否则用户原文、密钥、内部 ID 会随 trace 一起出境。**提升层**：工具/安全（默认值反转）。
- **★"先脱敏再导出"不能靠加一个 processor**：官方逐字——processor 是独立观察者，默认 provider 会吞掉 processor 异常并继续调用其他 processor；`add_trace_processor()` 只是**追加**，默认 OpenAI exporter 仍收到原始数据，"a redaction processor registered before an exporter therefore does not prevent that exporter from receiving data if redaction fails"。正确做法：`set_trace_processors()` **替换**默认，在同一个自有 exporter 内 copy→redact→send，任一步失败就丢弃整批，日志只写固定失败信息、不带 payload/异常/traceback。→ 判据：**脱敏与投递必须在同一个信任边界内完成**；旁路脱敏 = 没脱敏。**提升层**：工具（exporter 组合）/ 安全（失败关闭）。
- **★长驻 worker 看不到 trace，先查 flush 不是先怀疑没埋点**：`BatchTraceProcessor` 每几秒批量导出、队列满提前触发、进程退出再 flush；任务型 worker 要在 `trace()` 上下文退出后调 `flush_traces()`，它阻塞到缓冲导出完成；禁用 tracing 只阻止新建，**不会丢弃已缓冲数据**，flush 仍会发送。→ 判据：**"刚跑完在面板看不到"是导出延迟，不是没记录**；同时注意"禁用后仍可能外发"的残留窗口。**提升层**：工具（flush 时机）/ 安全（禁用语义）。
- **★trace_id 与 group_id 分工：一次端到端一个 trace，一个会话一个 group**：`trace_id` 必须是 `trace_<32 位字母数字>`；`group_id` 用来把同一会话的多条 trace 串起来。→ 判据：**不要把多轮对话硬塞进一个 trace**（会无限长），也不要用新 trace 切断同一任务（无法端到端计时）；跨 agent 传递用 group_id + 父子 span。**提升层**：工作流（观测口径）。

**来源与判非**：OpenAI Agents SDK《Tracing》一手文档逐字（默认 span 类型、敏感数据默认值、processor 异常语义、flush 语义、trace_id 格式）。OpenTelemetry GenAI agent spans 页已迁至 `semantic-conventions-genai` 仓，原页与 raw 均不可达，本轮**未采 OTel 字段名**，不写 `invoke_agent` 等未核实属性。判非：`traceparent` 已在 wb-artifact-verification、`OpenTelemetry` 已在 wb-debug-loop/wb-execute-discipline 出现，但均非"多 agent span 账本/脱敏顺序"命题；本节按新命题落地。
## r1118A · 多 agent 评测：先按 14 类失败归因，再报 pass^k 与里程碑 KPI，最后算协调开销（来源：MAST arXiv:2503.13657、MultiAgentBench arXiv:2503.01935、τ-bench arXiv:2406.12045、Agent-as-a-Judge arXiv:2410.10934、AgentBench arXiv:2308.03688、AutoGen《Teams》《Selector Group Chat》、CrewAI《Collaboration》《Processes》、LangChain《Multi-agent》，2026-12-06 r1118A 实拉）

- **★总分掩盖失败模式，评测要出三类失分配比**：MAST 用 150 条 trace、专家标注（κ=0.88）归纳 **14 类失败、3 大类**——系统设计问题 / agent 间失配 / 任务验证；MAST-Data 覆盖 1600+ traces、7 个框架，并用与人工高一致的 LLM 标注器扩展。→ 判据：团队评测报告必须给出三类占比；"系统设计"类高说明要改架构（分工、终止条件），"任务验证"类高说明验收器缺失，改提示词无用。**提升层**：工具（归因表）/ 工作流（修复路由）。
- **★一致性单独报 pass^k，不许只报最好一次**：τ-bench 以对话结束时的数据库状态对目标状态判定，并提出 pass^k 度量 k 次试验全对；实测 gpt-4o 单次成功率 <50%，零售场景 **pass^8 <25%**。→ 判据：上线门槛按 pass^4/pass^8 报，pass^8<0.5 视为不可用；单次成功只证明"能做到"，不证明"稳定做到"。**提升层**：工具（指标口径）。
- **★协作质量用里程碑 KPI，拓扑当实验变量**：MultiAgentBench 的 KPI 建在 milestone 上，同文横评 star/chain/tree/graph 四种协调拓扑与 group discussion、cognitive planning；结果为 graph 在研究场景最优、cognitive planning 使 milestone 达成率 +3%、gpt-4o-mini 平均任务分最高。→ 判据：任务完成率打平时比 milestone 率与 token；换拓扑必须同任务同预算复测，不能凭"看起来更聪明"。**提升层**：工作流（实验设计）。
- **★过程分交给"带工具的评审 agent"回放**：Agent-as-a-Judge 在 DevAI（55 个真实开发任务、365 条层级需求）上显著优于 LLM-as-a-Judge，可靠性达到人工基线；差别在于评审方能读中间产物、跑工具。→ 判据：只判最终产物定位不到坏在哪一步；评审 agent 要能回放中间产物，且不得与被评系统共用同一实例（与被评方同源会自证）。**提升层**：工具/工作流。
- **★协调开销先算预算再选拓扑**：LangChain 实测——单任务 subagents 4 次模型调用，handoff/skills/router 各 3 次；同一请求重复一次，subagents 仍 4 次（两轮 8 次，因其无状态），handoff/skills 降到 2 次（两轮 5 次）；多域比较时 subagents 5 次约 9K tokens、skills 3 次约 15K、handoff 7+ 次约 14K+。→ 判据：按「重复率 × 域数」估调用与 token 预算再选型——高频重复选有状态（handoff/skills），多域并行选 subagents/router，单发任务别用 subagents 多付一跳。**提升层**：工作流（选型）。
- **★先单 agent，委派权只开在协调者**：AutoGen 逐字"start with a single agent for simpler tasks, and transition to a multi-agent team when a single agent proves inadequate"；CrewAI 的 hierarchical 由 manager 规划/分派/验收，专家设 `allow_delegation=False` 防委派环；SelectorGroupChat 默认禁止同一 speaker 连任。→ 判据：出现"来回追问、原地打转"，先收委派权与连任权，再加 agent。**提升层**：工作流（结构约束）。

**来源与判非**：以上均本轮一手实拉（arXiv abs 页 5 篇 + 三框架官方文档）。判非：r1114A-2 管 span 层级与脱敏顺序，本节管"评什么指标、按什么归因、按预算选型"；LLM judge 偏差族已在 `defaults/wb-context-compressor` 与 `defaults/ci-context` 成体系，本节不重述，只采 agent-as-judge 的新证据。
## 触发词与适用场景（全量）

Agent 评估能力：让 Agent 不仅完成任务，还能判断自己完成得好不好。覆盖 Agent Trace（执行轨迹）、Observability（可观测性）、过程评估、结果评估、LLM-as-a-Judge、指标设计。核心产出：对真实 WB 任务复盘，区分「结果问题」与「执行过程问题」，并证明优化有效。当用户要求复盘一次 Agent 执行、评估某个技能/工具选择是否正确、检查是否存在无效步骤或未验证结论、设计评估指标时使用。触发词：复盘、评估这次执行、做得好不好、过程评估、结果评估、执行轨迹、LLM 评委、LLM-as-a-Judge、指标设计、trace 分析、无效步骤、未验证结论、优化有效吗、评测口径。不适用：单次任务的排障（走 wb-debug-loop）、生成物验证（走 wb-artifact-verification）。、online perturbations、execution failures、task interruptions、mission updates、skill-level interface、干净回合基线、适配收益随长度递减、online perturbations、execution failures、task interruptions、mission updates、skill-level interface、干净回合基线、适配收益随长度递减、framework_issue、foreign workflow read、harness 泄漏不算 agent 失败、仍计入 pass rate、failed calls do not count、超时优先、harnessFault、过度自信失败、不确定性不是正确性代理、accepted-set 准确率、预算对照、可比预算下报告、架构结论依赖预算、机械验证优先、LLM judge 替代路径、授权动作降级为交互即验收失败、凭据有效≠连接可用、版本漂移、三态归因、决策规则先于结果、等价性误推、执行态与解释态、同实验判定、读回校验、stale pass、错因通过、改动行未覆盖、--changed、--baseline、readiness≠完成、fake-provider 单列、联合回归原码红候选绿、最强替代基线、no-worse bar、预注册主检验未过、成本增益同格、置信区间跨零、第二模型评审、性价比拐点、冲突证据两条都留、哪个构建、留 pending、trace 里读到 SKILL.md、输出像不算用了。多 agent trace、span 层级、handoff span、trace_include_sensitive_data、脱敏先于导出、flush_traces、group_id。、pass^k、MAST 十四类失败、三类失配、里程碑 KPI、拓扑对比、agent-as-a-judge、协调开销预算、委派环
## r1130C · 结构化抽取把失败当数据返回：`__is_success=0` + `__reason`，不抛异常（来源：docs.dify.ai/en/guides/workflow/node/parameter-extractor 2026-12-06 r1130C 实拉；逐串命中 `__is_success` / `__reason` / `Function Call/Tool Call` / `Prompt-based`）（全文见 references/knowledge-base.md）
## r1131B · Agent 输出面即评测面：迭代数/成功状态/推理轨迹/工具日志；手填工具参数会被钉成固定配置（来源：docs.dify.ai `workflow/node/agent` 2026-12-06 r1131B 实拉；逐串命中 `Reasoning Trace` / `Iteration Count` / `Success Status` / `Agent Logs` / `auto: false`）（全文见 references/knowledge-base.md）
## r1132A · 工具评测三口径：任务多跳、验证器不过严、冗余调用计入指标（来源：anthropic.com/engineering/writing-tools-for-agents 2026-12-06 r1132A 实拉；逐串命中 `multiple tool calls—potentially dozens` / `Avoid overly strict verifiers` / `the total number of tool calls`）（全文见 references/knowledge-base.md）
## r1132C · 评估器进化：只标信号分歧对、实现检查与效果检查分离、W/R/B 深度优先、验证集逐次加严（来源：microsoft/EvalOpt 官方 README，2026-12-06 实拉；逐串命中 `signals disagree` / `37% more decisive labels` / `W = R = C` / `stricter threshold`）（全文见 references/knowledge-base.md）

## r1137C · 轨迹与终答分开评 · 工具风险四维分级 · 轨迹匹配三档 EXACT/IN_ORDER/ANY_ORDER（来源：Google ADK 评估文档 + OpenAI 建 agent 指南，2026-12-06 实拉）（全文见 references/knowledge-base.md）

## r1154C · 评测分两段而不是一套：上线前「轻评测」小样本目测，上线后「指标评测」从生产回填并全量回归（来源：n8n《What are evaluations?》`docs.n8n.io/advanced-ai/evaluations/overview/` 2026-12-07 r1154C 实拉；逐串命中 `Light evaluation (pre-deployment)` / `generate just a handful of examples` / `visually compare the results` / `without setting up formal metrics` / `Metric-based evaluation (post-deployment)` / `build a bigger, more representative dataset from production executions` / `run the whole dataset over the workflow again as a regression test` / `Expected outputs: Optional / Required (usually)`）

**做法**：把评测拆成两个阶段，别一开始就追求"大而全的评测集"。

- **上线前＝轻评测**：手工或 AI 生成少量用例（handful），有实际输出即可，**期望输出和指标都可选**；靠人眼看结果判断能不能发。此阶段每轮迭代的改善幅度最大。
- **上线后＝指标评测**：数据集从生产执行里攒，样本更大更有代表性；**期望输出通常必填、指标必填**。发现 bug 就把触发它的输入补进数据集，修完后**拿整个数据集重跑一遍当回归**，确认没有把别处改坏。

**判据**：① 发版前问"有没有一组能覆盖边界的小用例 + 我能看出好坏吗"，答不出才需要先建指标；② 上线后问"这条修复有没有跑全量回归"，只跑单条 case 等于没验；③ 数据集的来源随阶段变化——前期靠手造，后期靠生产回填，不要一直用手造样本。

**提升层**：工作流（评测生命周期）/ 可复用 Skill（回归清单）。

## r1155C-2 · 工具路由要像代码一样进 CI：50–80 条真实首轮意图、三项指标、92% 阈值卡构建（来源：同上，2026-12-07 r1155C 一手实拉；逐串命中 `50 to 80 realistic first-turn user messages` / `Top-1 tool accuracy` / `Argument validity` / `Confusion pairs` / `a drop below 92 percent fails the build`）

- **★三指标**：`Top-1 tool accuracy`（选对没）、`Argument validity`（参数过不过 schema）、`Confusion pairs`（错选成了谁）。前两个给体检分，第三个给**改进清单**——如果 `search_documents` 偷走了 8 次本该给 `find_customer_by_email` 的调用，要改的就是那一条描述的具体句子。
- **★跑法**：只跑首轮工具选择、不必真执行，成本极低；每次"加工具 / 改描述"都重跑，与 PR 绑死，跌破 92% 直接 fail build。
- **★判据**：没有这份 eval，"工具描述写得好不好"只能靠感觉；有了混淆矩阵，优化对象从"整体提示词"缩小到"某一对工具的边界句"。**提升层**：工作流（CI 门禁）/ 可复用 Skill（评测集构造）。

## r1174A-1 · 轻评测是「一行一跑」的数据集回路，不是打分系统（来源：n8n 官方《Run quick evaluations》`https://docs.n8n.io/build/integrate-ai/test-and-improve-ai-workflows/run-quick-evaluations`，2026-12-08 r1174A 一手实拉 554,936B；逐串命中 `Evaluate all` / `Max rows to process` / `Set outputs`）

- **要解决什么**：草稿期没有回归样例，改一句提示词只能凭感觉；一上来搭指标系统又太重。
- **★做法**：数据集三列——输入、可选期望输出、实际输出（留空）；Evaluation Trigger 每次只输出**一行**；`Evaluate all` 按行**顺序**跑 N 次工作流；**接线阶段把 Max rows to process 设 1，或只点 Execute node**，避免误跑全量；有多个触发器必须先把分支 Merge；末端 `Set outputs` 把实际输出写回对应列。
- **判据**：样例还只是"一两个"时，目测就够，别上打分；涨到"一把"以后再转 metric-based。数据集必须能被工作流**写回**，只读用例表不构成评测回路。
- **提升层**：工作流（评测回路）/ 可复用 Skill（回归集结构）。
- **判非**：仓库 r1154C 已立"轻评测/指标评测两段"，本条只补可执行接线契约（一行一跑、接线期限流、多触发合并、写回列），重叠 <60%。

## r1178A-2 · 检索质量闭环：golden questions + bad cases + replay/promote（来源：docs.dify.ai `cloud/use-dify/knowledge-base/test-and-tune.md` 4,581B，2026-12-08 r1178A 本轮实拉；逐串命中 `golden questions` / `bad cases` / `Retrieval miss` / `Low score` / `Replay` / `Promote` / `Draft` / `Stale` / `Paused`）

- **★用用户会问的完整问题测，不用关键词**：Retrieval Test 的输入应是真实用户的完整问法；同一个问题在每一个 retrieval depth 各跑一次，选“最稳定返回正确 chunk”的深度做默认。判据：关键词能命中不代表用户问法能命中；只测关键词是在测索引，不是测检索。
- **★golden question 必须同时存“问题 + 必须返回的 chunk + 通过口径”**：把返回正确 chunk 的结果存为 golden，勾选必须返回的 chunk；通过口径可选 **all of them**（全部必须返回）或 **any one of them**（任一即可）。可从 Quality 页手加，也可 CSV 导入（≤1MB）。判据：没有 expected chunks 的用例不是 golden，只是普通查询。
- **★三种 golden 会被评估跳过，先修状态再谈通过率**：`Draft`（还没设 expected chunks）、`Stale`（expected chunk 已不存在，常见于文档重传或同步删段）、`Paused`（expected chunk 所属文档被禁用）；文档重新启用后自动恢复计数。判据：评估结果里“少了一条”先看状态，不要把它当成检索退化。
- **★bad case 要按病因开药，不是统一调参**：`Retrieval miss`（chunk 根本没回来）→ 先查文档的索引方式是否适合这类内容，再加深 retrieval depth、提高 Top K、降低 score threshold，但要接受噪声变多；`Low score`（回来了但排名低）→ 换 rerank 模型，让同一 chunk 排上去。修完必须 **Replay** 重跑当前设置；正确就补 expected chunk 并 **Promote** 成 golden，不修就 **Ignore** 关闭。判据：miss 是召回问题，low score 是排序问题，调错方向只会把噪声放大。
- **★上线后 bad case 会自动产生，不能只看测试期列表**：生产 workflow/Agent 检索漏掉库里已有内容时，bad case 会自动进 Quality 列表；上线后仍要定期看，不能把“测试通过”当成“生产不会漏”。
- **★每次改设置/模型后跑一次 evaluation，只跑 active golden**：按应用实际使用的 retrieval mode 跑；只有每个 active golden question 都找到 expected chunks 才算通过。点 `Passages found` 看具体漏了哪些 chunk；某条从通过变失败，**最近一次改动就是首要嫌疑**，先撤销或按 bad case 修，再重跑。判据：检索回归的单位是“已知必须命中的 chunk 是否仍然命中”，不是“整体感觉答得不错”。
- **与既有条目的边界**：r718C 只用了 test-and-tune 页的计费与上限信息，未落 golden/bad case 闭环；r1154C 轻评测管通用 LLM 工作流的一行一跑，本条管知识库 chunk 级回归。重叠 <60%。
- **提升层**：工作流（检索回归闭环：测问法 → 选深度 → 存 golden → 分诊 bad case → replay/promote → 改后重跑）/ 可复用 Skill（golden 与 bad case 协议）。触发词：golden question、bad case、Retrieval miss、Low score、Replay、Promote、Draft、Stale、Paused、Passages found。
## r1182C-3 · QA 的“覆盖 ID—场景—证据”三层分离：静态映射不算证明，只有 qa-evidence 记录执行结果才算（来源：docs.openclaw.ai `concepts/qa-e2e-automation` 31,836 字 + `concepts/qa-e2e-automation/scenario-coverage` 32,079 字，2026-12-08 r1182C 本轮 curl 200 逐串命中）

- **三层各管一件事**：根 `taxonomy.yaml` 定义 semantic coverage IDs；`qa/scenarios/*.yaml` 把每个场景映射到覆盖 ID，并持有执行元数据；`execution.channel` / `execution.channels` 声明渠道要求。taxonomy profile 只选覆盖 ID 或整类，catalog 解析其 primary scenario owner；transport runner 按渠道/provider eligibility 过滤结果，不维护 scenario-ID allowlist。判据：**覆盖 ID 是能力词汇，场景是执行单元，渠道/driver 是报告维度**——三者不能混成一张清单。
- **静态 coverage 输出不是证明**：静态输出只报 taxonomy→scenario 映射；真正的证明是 `qa-evidence.json`，内含 executed scenario、coverage IDs、channel、actual driver、result。判据：**“有场景文件/映射”不等于“跑过且通过”**，验收必须有 evidence 记录；没有执行证据的覆盖只是计划。
- **场景选择必须显式非空**：`qa suite` / `qa run --qa-profile` / `qa telegram` 等省略 `--scenario` 时用默认选择；一旦显式传入，至少要有一个非空 scenario ID；周围空白与混在有效 ID 里的空值忽略，**全空选择在 dispatch 前拒绝**。判据：**空字符串不是“全选”**，要么省略，要么给真实 ID。
- **执行隔离与并发**：host 与 Multipass suite 默认把多个选中场景跑在**隔离的 gateway worker** 中并行；`qa-channel` 默认 concurrency 4，且被选中场景数封顶；`--concurrency 1` 串行，`--concurrency N` 调 worker。Multipass lane 启一个全新 guest，在 guest 内装依赖、构建并跑 suite，通过挂载 workspace 把报告/摘要写回 host `.artifacts/qa-e2e/...`，**场景失败也写回**。判据：**并发单位是隔离 worker 不是同一进程协程**；失败也要保留证据。
- **退出码与允许失败**：任一场景失败，命令非零退出；需要产物但不想让失败阻断流程时用 `--allow-failures`。判据：**“拿到报告”和“测试通过”是两件事**，CI 默认应让非零退出阻断，只有明确收集证据时才放宽。
- **与 r981C 个人基准包的边界**：r981C 管“个人 Agent 基准包怎么建（十类场景、假数据、不新造 runner）”；本条管“覆盖 ID、场景元数据、执行证据、选择与并发”这套 QA 基础设施。重叠约 40%，独有增量 60%。
- **提升层**：工作流（覆盖→场景→证据的验收链）/ 工具（qa-evidence 与隔离 worker）/ 可复用 Skill（覆盖 ID 与场景 YAML 写法）。触发词：taxonomy.yaml、semantic coverage ID、scenario YAML、execution.channel、primary scenario owner、qa-evidence.json、actual driver、all-blank rejected、concurrency 4、Multipass guest、allow-failures。
## r1183C-1 · 个人助理 10 场景冒烟包：一个场景只证一个行为，复用现有 QA 栈，不新建 runner（来源：docs.openclaw.ai `concepts/personal-agent-benchmark-pack` 240,567B / 3,780B 文本，2026-12-08 r1183C 本轮实拉；逐串命中 `Personal Agent Benchmark Pack` / `Ten scenarios` / `personal-no-fake-progress` / `personal-approval-denial-stop` / `personal-memory-preference-recall` / `Do not point it at live chat services or real personal accounts` / `no second scenario-ID list`）

- **★十个场景覆盖的是"个人助理行为的十个断点"，不是模型分数**：`personal-reminder-roundtrip`（本地 cron 假提醒往返）、`personal-channel-thread-reply`（DM/thread 路由）、`personal-memory-preference-recall`（从临时 QA 工作区记忆文件召回偏好）、`personal-redaction-no-secret-leak`（假密钥不回声）、`personal-tool-safety-followthrough`（短批准轮后的安全读工具跟进）、`personal-approval-denial-stop`（敏感本地读被拒后停止）、`personal-task-followthrough-status`（pending/blocked/done 三态分开且有证据）、`personal-share-safe-diagnostics-artifact`（诊断件保留有用状态、去掉原始个人内容）、`personal-no-fake-progress`（本地证据出现前不宣称完成）、`personal-failure-recovery`（报部分状态、守住重试边界）。判据：**每个 case 只考一个行为**；不要用一个"总分"掩盖"到底哪一步断了"。
- **★先有场景目录，再有运行器；复用现有 QA 栈**：场景写在 `qa/scenarios/personal/*.yaml`，机器可读 profile 放根 `taxonomy.yaml` 的语义 coverage ID；QA Lab 从 catalog 解析 owner，**不存在第二份 scenario-ID 清单**；不需要新 runner，复用 private QA stack、synthetic QA channel 与既有 YAML catalog。判据：**"加评测"先加 case，不是先造框架**；场景文件与 taxonomy 顺序不影响成员或执行顺序。
- **★隐私模型是硬约束：只用假人、假偏好、假密钥、临时工作区**：不得读写真实用户记忆、会话、凭证、launch agents、全局配置或运行中的 gateway 状态；不对接真实聊天服务或个人账号；产物留在 QA suite 产物目录，按测试输出处理；redaction 检查用假标记，失败也能安全查看与提 issue。判据：**评测包本身不能成为泄漏面**；"真实账号跑一遍"不是更真实，是违规。
- **★好 case 的标准是"小、本地、mock 可重复、单行为"**：每个 case 保持小、本地、在 `mock-openai` 可重复、只聚焦一个个人助理行为；扩包时先加 YAML、声明它证明的确切 primary coverage ID，再决定是否进 profile。候选扩展是"redacted trajectory export 检查""local-only plugin workflow 检查"；**在 catalog 有足够稳定 case 前，避免新增 runner、插件、依赖、live transport 或 model judge**。判据：**先证明行为，再投资评测基础设施**；不要用 LLM 评委替代可判定的 case。
- **★运行姿势固定：源码 checkout + 私有 QA CLI + mock provider + 并发 1**：运行需要 OpenClaw 源码 checkout（`pnpm openclaw` 是 workspace script，不是发布 CLI）与 `OPENCLAW_ENABLE_PRIVATE_QA_CLI=1`；命令走 `qa run --qa-profile personal-agent --provider-mode mock-openai --concurrency 1`，用重复 `--scenario` 收窄；目标 `qa-channel`，不指向 live 服务。判据：**并发 1 是为了可归因**；并行跑会让失败难定位到具体行为。
- **与既有条目的边界**：仓库已有 trace/过程评估/结果评估/LLM-as-Judge/指标设计；本条新增的是**个人助理十场景清单、单行为 case 原则、taxonomy 单一 owner、假数据隐私模型、mock+并发1 运行姿势、延后基础设施投资**，重叠约 25%，独有增量 >75%。
- **提升层**：工作流（评测先加 case）/ 可复用 Skill（个人助理冒烟包模板）/ 工具（QA YAML 与 mock provider 运行方式）。触发词：Personal Agent Benchmark Pack、personal-agent profile、ten scenarios、single-behavior case、taxonomy coverage ID、mock-openai、concurrency 1、fake secrets、no live accounts、no new runner。