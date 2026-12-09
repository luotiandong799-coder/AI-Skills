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
version: 1.200.0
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

## 五、用执行轨迹修指令，而不是凭感觉改提示（r1199C-2）

来源：`help.make.com/make-ai-agent-new-best-practices`（2026-01-19，2026-12-09 r1199C 实拉）

- **失败后先取三样证据**：当前 instructions、输出 Metadata 里的 execution steps（每步 role / tool / data）、Reasoning 里的逐步决策（若可用）。
- **让模型基于这三样重写 instructions**：把“现状指令 + 实际执行步骤 + 每步想法”一起交给 LLM 改写；把新指令放回后**用同一输入复跑**，不行就重复，直到达到预期。
- **结构先于措辞**：instructions 用标题 / 项目符号 / 编号分节；可让 LLM 改写成 Markdown，但改完要人工核对冗余与流程是否一致。
- → 判据：**多数错误来自“指令含糊 / 误导”，不是模型能力**；只把提示改得“读起来更顺”不算修好，必须同输入 before/after 复跑。

## 六、可评测性是一道前置门槛：不是"能跑"就能"评"（r1200A-1）

来源：LangFlow docs `evaluations`（2026-12-09 r1200A 实拉，逐串命中 `Chat Input` / `Chat Output` / `without pausing for human approval` / `Output to score` / `lfx serve has no database`）

- **四个硬前提**：① 必须有 Chat Input 与 Chat Output；② 流程必须一路跑到输出，**不能中途暂停等人审批**；③ 必须有数据库，`lfx serve` 没有数据库因此不支持评测；④ 多输出时必须用 `Output to score` 指定评哪一个输出。
- **先探测后批量**：Setup 会先跑数据集前几行做可评性探测；不能评时**直接点名被哪条要求阻断**，不是等整批跑完才报错。
- → 判据：**"流程能运行"不等于"流程可评测"**；批量前先用一行 smoke 验证四项前提，四项缺一就整批空跑。
- **提升层**：工作流（评测入口门槛）/ 可复用 Skill（先探测后批量）。

## 七、计分不是单指标：多方法取平均过阈值，比较跑是版本序列（r1200A-2）

来源：LangFlow docs `evaluations` 评分与 Setup 段（2026-12-09 r1200A 实拉，逐串命中 `Pass when the average score` / `An errored row fails` / `neither passed nor failed` / `left out of the average` / `2 to 8 flow versions` / `Edits made after the evaluation run starts`）

- **三件套**：一个评测连接**一个 flow、一个 dataset、一个 scoring method**（可选多个评分方法）。
- **聚合规则**：每个方法给 0~1；行分是所选方法的**平均**；平均达到阈值才算 pass，默认阈值 **0.5**。
- **三种边界不能混**：出错行必 fail；**没有任何方法能评的行既非 pass 也非 fail**（不能并进失败率）；需要 Expected output 的方法在该行没有 expected 时**从平均里剔除**，不是记 0。
- **版本比较**：`Compare with other models` 一次跑 **2~8 个 flow 版本**，串行执行；某个版本失败**不阻断**后面的版本。运行可选 `Latest (current saved draft)` 或历史快照；**评测开始后再编辑不影响该次运行**。
- → 判据：**先锁定三件套、方法与阈值再开跑**；跨版本比较必须同 dataset、同 scoring、同阈值，且把"无法评分"单列。
- **提升层**：工作流（评测口径）/ 可复用 Skill（可比性检查表）。

## 触发词与适用场景（全量）

Agent 评估能力：让 Agent 不仅完成任务，还能判断自己完成得好不好。覆盖 Agent Trace（执行轨迹）、Observability（可观测性）、过程评估、结果评估、LLM-as-a-Judge、指标设计。核心产出：对真实 WB 任务复盘，区分「结果问题」与「执行过程问题」，并证明优化有效。当用户要求复盘一次 Agent 执行、评估某个技能/工具选择是否正确、检查是否存在无效步骤或未验证结论、设计评估指标时使用。触发词：复盘、评估这次执行、做得好不好、过程评估、结果评估、执行轨迹、LLM 评委、LLM-as-a-Judge、指标设计、trace 分析、无效步骤、未验证结论、优化有效吗、评测口径。不适用：单次任务的排障（走 wb-debug-loop）、生成物验证（走 wb-artifact-verification）。、online perturbations、execution failures、task interruptions、mission updates、skill-level interface、干净回合基线、适配收益随长度递减、online perturbations、execution failures、task interruptions、mission updates、skill-level interface、干净回合基线、适配收益随长度递减、framework_issue、foreign workflow read、harness 泄漏不算 agent 失败、仍计入 pass rate、failed calls do not count、超时优先、harnessFault、过度自信失败、不确定性不是正确性代理、accepted-set 准确率、预算对照、可比预算下报告、架构结论依赖预算、机械验证优先、LLM judge 替代路径、授权动作降级为交互即验收失败、凭据有效≠连接可用、版本漂移、三态归因、决策规则先于结果、等价性误推、执行态与解释态、同实验判定、读回校验、stale pass、错因通过、改动行未覆盖、--changed、--baseline、readiness≠完成、fake-provider 单列、联合回归原码红候选绿、最强替代基线、no-worse bar、预注册主检验未过、成本增益同格、置信区间跨零、第二模型评审、性价比拐点、冲突证据两条都留、哪个构建、留 pending、trace 里读到 SKILL.md、输出像不算用了。多 agent trace、span 层级、handoff span、trace_include_sensitive_data、脱敏先于导出、flush_traces、group_id。、pass^k、MAST 十四类失败、三类失配、里程碑 KPI、拓扑对比、agent-as-a-judge、协调开销预算、委派环

> 学习轮/来源条目共 100 节，原文已整段下沉 `references/knowledge-base.md`（按 `rXXXX` 或关键词检索）；正文只保留常驻操作手册。
