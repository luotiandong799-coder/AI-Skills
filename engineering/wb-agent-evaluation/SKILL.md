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
version: 1.216.0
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

## 八、覆盖清单是“发现工具”，不是“验收门”（r1202C-2）

来源：OpenClaw QA `qa-reporting`（200 / 41122 字，2026-12-09 r1202C 实拉），原文 `Treat coverage output as a discovery aid, not a gate replacement`。

- **用途分离**：`coverage` 用来找“有没有对应用例、该跑哪个”，`coverage --match <改动点>` 按场景元数据/文档引用/代码引用/覆盖 ID/插件/ provider 需求匹配出 `qa suite --scenario` 目标。
- **不能代替验收**：覆盖表里有这一行，不等于该行为被真实跑过；选中场景仍需正确的 provider 模式、真实传输、外部环境或发布通道。
- **判据**：把“覆盖到了”当“验证过了”是最常见的假绿；覆盖只回答“该跑什么”，证据文件才回答“跑成什么样”。
- **提升层**：工作流（选测范围）/ 模型（评测口径）。

## 九、`null` 不是 pass；不同 attempt 的通过行不能互相补洞（r1202C-3）

来源同上，原文 `a null result means no result was recorded, not a pass`、`Passing rows from different attempts cannot fill each other's gaps`。

- **空值语义**：未记录结果 = `null`/missing，**不是通过**；只有显式 `pass` 才算过。
- **重试语义**：重试保留原始观测与产物，但**有效计数只认被选中的那次 attempt**；不能从多次尝试里挑通过的行拼成一份“全绿”。
- **错误判定优先级**：工具结果里显式的 error 标志优先于返回文本里的关键词；显式 error 块一律算失败；无 error 标志时才做文本错误检测（避免一次成功读取因为正文含 “failed” 被误判）。
- **提升层**：模型（证据判定）/ 工作流（重试与验收）。

## 十、模型指纹：主动开放题 + 词对似然，能认模型也能认小版本漂移（r1212B-2）

来源：WaytoAGI 转载《如何判断一个大模型是哪个模型》（全文见 `references/knowledge-base.md`）。

- **指纹靠主动探针**：在同一组开放题上让候选模型各答一遍，建“模型×题×多份回答”参考库；不要拿历史流量当样本（prompt 分布与采样参数不可控）。
- **十题同框**：30 道候选题、每题 4 份，按“模型间差异 ÷ 自身不稳定”排序选 10 道；一次请求装十题，用 `[[1]]…[[10]]` 切分，确保同一采样上下文；换批新样本复核规则，防止第一轮 AUC 0.92、第二轮掉到 0.48 的过拟合。
- **打分**：统计参考回答的词频与相邻词对频率并平滑 → 待测回答逐词打分 → 按词数取平均 → 十题相加 softmax；相近模型加两两对决，至少两次请求再看结论。
- **三态结论**：一致 / 不一致 / 判不准；证据不足不许硬给名字。
- **新模型看新颖度**：库内 0.01–0.03、新模型 0.16/0.24，阈值 0.10；但小版本静默更新看“得分差/标志短语出现率的时间变化点”，6–8 份样本九成以上检出，单看新颖度约三成。
- **提升层**：模型（版本识别）/ 工作流（探针建库→检测→三态归因）/ 可复用 Skill（指纹协议）。触发词：模型指纹、主动探针、十道题、四份样本、[[1]]、按词平均对数似然、词对频率、softmax、判不准、新颖度 0.10、静默小版本、变化点。

## r1217B-1 · 性能数字先过“可比性”再谈快慢：两侧同生产配置、微基准要报端到端占比、说不清 limiter 就判 inconclusive（来源：GitHub `backnotprop/pstack`·`skills/benchmark-checklist/SKILL.md`（SHA `88546fa684c003625a13d61b975ced97b8fcb90e`）+ `skills/principle-explain-the-number/SKILL.md`（SHA `7ff00fcf8805872cfb500308ed2bdf5fdd5d6b8b`），2026-12-10 r1217B 本轮实拉；逐串命中 `Run every side the way production runs it` / `If one side runs on defaults, you compared configurations, not implementations` / `A limiter that is a setting ... means that side is untuned` / `If you cannot tune it, do not pick a winner from that run` / `narrowing the claim to the code as it ships today does not fix this, because they adopt the option, not today's settings` / `measure the end-to-end path a user waits on` / `A helper that takes 1% of a request can make the request at most 1% faster` / `Call the verdict inconclusive when you claim a difference but cannot name the limiter, when a side ran untuned, or when you could not check questions 4 and 7` / `Keep a PR body to one primary number`）

- **★“两侧同生产配置”是可比性的前置条件，不是细枝末节**：每一侧都要按生产环境跑——release 构建、生产 flag 与环境、批处理与事务设置、连接池、缓存冷热、同版本同数据；**只有一侧跑默认值，比较的是配置而不是实现**。→ 判据：**若 limiter 本身是一个设置（逐行提交、debug 构建、缺索引），那一侧就是未调优**；先调优再复测，调不了就不许从这次跑里选赢家。**把结论缩窄成“按今天上线配置”也救不了**——用户采用的是那个选项，不是今天的设置。
- **★微基准必须报“占端到端多少”**：任何局部提速都要在旁边测用户真正等待的端到端路径（真实数据规模与并发），并给出微结果占整体的比例。→ 判据：**一个只占请求 1% 的 helper，无论它快多少倍，整个请求最多快 1%**；不报占比的“提速 N 倍”没有决策价值。
- **★三种情况必须判 `inconclusive` 并点名缺口**：声称有差异但说不清 limiter；任一侧未调优；无法核对“有没有报错/工作是否真在计时区内发生”。→ 判据：**“说不清为什么快”就不是可信的差异**——limiter 要来自运行期 profile 或计数器，读代码猜的不算；缺口要写出来，不许用模糊的“大致更好”糊过去。
- **★PR 正文只放一个主数字，跑次/范围/limiter 放链接产物**：主结论先写 faster / slower / no measurable difference / inconclusive，再给单位、跑次、范围与 limiter。→ 判据：**正文堆五个数字等于没有结论**；把支撑证据放 notes 或 artifact，评审者才能复核而不被淹没。
- **与 r1101B 的分工**：r1101B 已覆盖“先写主张、物理上界、5 轮交替、计时区内工作真发生”；本条补**生产配置对齐、端到端占比、limiter 缺失即 inconclusive、单主数字**，重叠约 45%，独有增量 >55%。
- **提升层**：工作流（性能声明的可比性门）/ 可复用 Skill（性能报告模板）。触发词：was it tuned、production parity、compared configurations、untuned side、cannot tune no winner、end-to-end share、1% helper、inconclusive、cannot name the limiter、one primary number。

## 触发词与适用场景（全量）

Agent 评估能力：让 Agent 不仅完成任务，还能判断自己完成得好不好。覆盖 Agent Trace（执行轨迹）、Observability（可观测性）、过程评估、结果评估、LLM-as-a-Judge、指标设计。核心产出：对真实 WB 任务复盘，区分「结果问题」与「执行过程问题」，并证明优化有效。当用户要求复盘一次 Agent 执行、评估某个技能/工具选择是否正确、检查是否存在无效步骤或未验证结论、设计评估指标时使用。触发词：复盘、评估这次执行、做得好不好、过程评估、结果评估、执行轨迹、LLM 评委、LLM-as-a-Judge、指标设计、trace 分析、无效步骤、未验证结论、优化有效吗、评测口径。不适用：单次任务的排障（走 wb-debug-loop）、生成物验证（走 wb-artifact-verification）。、online perturbations、execution failures、task interruptions、mission updates、skill-level interface、干净回合基线、适配收益随长度递减、online perturbations、execution failures、task interruptions、mission updates、skill-level interface、干净回合基线、适配收益随长度递减、framework_issue、foreign workflow read、harness 泄漏不算 agent 失败、仍计入 pass rate、failed calls do not count、超时优先、harnessFault、过度自信失败、不确定性不是正确性代理、accepted-set 准确率、预算对照、可比预算下报告、架构结论依赖预算、机械验证优先、LLM judge 替代路径、授权动作降级为交互即验收失败、凭据有效≠连接可用、版本漂移、三态归因、决策规则先于结果、等价性误推、执行态与解释态、同实验判定、读回校验、stale pass、错因通过、改动行未覆盖、--changed、--baseline、readiness≠完成、fake-provider 单列、联合回归原码红候选绿、最强替代基线、no-worse bar、预注册主检验未过、成本增益同格、置信区间跨零、第二模型评审、性价比拐点、冲突证据两条都留、哪个构建、留 pending、trace 里读到 SKILL.md、输出像不算用了。多 agent trace、span 层级、handoff span、trace_include_sensitive_data、脱敏先于导出、flush_traces、group_id。、pass^k、MAST 十四类失败、三类失配、里程碑 KPI、拓扑对比、agent-as-a-judge、协调开销预算、委派环

> 学习轮/来源条目共 100 节，原文已整段下沉 `references/knowledge-base.md`（按 `rXXXX` 或关键词检索）；正文只保留常驻操作手册。

## r1213B-1 · 审计缺口要按五个证据面补：执行记录答“输入是什么”，trace 答“跨服务怎么走”，audit events 答“人做了什么”（来源：n8n《Production AI Playbook: Audit & trace for AI agents》2026-11-24，80,956B，2026-12-10 r1213B 实拉；逐串命中 `audit gap` / `custom executions data` / `workflow.execute span` / `node.execute` / `audit events` / `version history`）

- **审计缺口的定义**：今天打开工作流解释不了一个月前的决定——prompt 已改两次、订单记录已变、没人记下是哪次运行做的决定。**不可重建的决定，只能靠记忆辩护**；补缺口靠“保留决定背后的证据”，不是把当前工作流再读一遍。
- **五类证据面各答一个不同问题，不能互相替代**：
  1. **saved execution**：单次运行的节点输入/输出与模型日志，回答“它当时看到了什么、回了什么”。成功状态也可能藏着不被数据支持的回复——要拿 lookup 结果与回复对照。
  2. **custom execution data**：给每次运行打 `caseId` / `decision` 等检索标签（`$execution.customData.set(...)`，`getAll()` 读回）；键 ≤50 字符、值 ≤255、每次运行 ≤10 条，写前要校验，超限走 Stop and Error 而不是静默截断。
  3. **OpenTelemetry traces**：`workflow.execute` span 记工作流版本、execution ID、mode、status；`node.execute` 记节点名/类型/item 数；失败带异常与栈。回答“时间花在哪、哪步失败、跨服务/子工作流怎么串”。
  4. **audit events**：工作流创建/更新/发布/下线、登录成功失败、凭据变更；AI 节点另记工具调用、模型响应、模型错误。回答“人做了什么”。
  5. **version history**：保存或恢复产生版本；设置变更不产生版本；Starter 24h / Pro 5d / Enterprise 全量；命名版本不自动清理；**不覆盖 settings / credentials / variables / data tables / sub-workflows**。
- **取数要按用途分流**：查载荷用 execution；查耗时、失败点、跨系统调用链用 trace（它有自己的保留期，execution 被清理后仍可查）；查“谁改的、谁批的”用 audit events；查“当时跑的是哪版代码”用 version history。**只有一层证据就下结论，等于把审计做成猜测。**
- **item count 是会骗人的**：一个 item 可以装空数组，AI 子节点成功调用后也可能报 0 items；要判断实际内容必须回 execution 看 payload。
- → 判据：**问“这个决定一个月后还能不能重建”**；答不出“输入、版本、调用链、人的动作”四件事，就还没过审计线。
- **提升层**：工具（证据字段与检索键）/ 工作流（按用途选证据面）/ 可复用 Skill（审计证据面清单）。触发词：audit gap、saved execution、custom executions data、caseId、decision tag、workflow.execute、node.execute、traceparent、audit events、version history、item counts。

## r1213C-3 · 跨服务 trace 要“接得上、等得回、抽得整”：traceparent 继承、Wait 新 trace link 回旧 span、按 trace ID 整条采样（来源：n8n《Production AI Playbook: Audit & trace for AI agents》2026-11-24，80,956B，2026-12-10 r1213C 本轮重拉；逐串命中 `the workflow joins the caller's trace` / `forwards the same trace ID with a new span ID` / `resumed workflow can start a new trace with a link back to the earlier span` / `Search by n8n.execution.id` / `n8n samples by trace ID` / `keeps a trace in full or drops it entirely` / `Treat it as a secret` / `take the reviewer’s identity from an authenticated login`）

- **接得上**：入站请求带有效 `traceparent` 时，用它的 trace ID 与 parent span ID，工作流直接加入调用方 trace；出站开启注入后，HTTP 节点转发**同一 trace ID、新的 span ID**，下游被埋点的服务把工作记进同一条 trace；子工作流 span 挂在父工作流 span 下。→ 判据：**跨系统只对时间不够，必须能从一个入口追到下游**。
- **等得回**：经过 Wait 恢复的那一段可以开**新 trace**，但必须用 link 指回之前的 span；按 `n8n.execution.id` 搜能把两段都找回来。没有 link 就会把一次业务拆成两条互不相认的时间线，审计断在等待点。
- **抽得整**：n8n 按 **trace ID** 采样，一条 trace 要么整条保留、要么整条丢弃；降低采样率会让部分执行完全不出现。→ 判据：**先问“调查能不能容忍缺 trace”，再决定采样率**；为了省存储把关键链路抽没，等于把审计能力换成磁盘。
- **审批恢复 URL 是 secret**：`resumeUrl` 带签名查询串，谁拿到谁能批准；要当秘密保管并限制 resume 端点访问。生产环境的审批人身份必须来自**已认证登录**，不能信请求体里的 `approver` 字段；`approved` 缺失/非布尔、`approver` 缺失都要校验失败。
- **与 r1213B-1 分工**：B-1 管“选哪几个证据面回答哪类问题”，本条管“跨服务是否同一条 trace、等待恢复是否接回、采样是否整条、审批恢复是否授权到人”。
- **提升层**：工作流（跨服务/等待恢复审计）/ 工具（span link 与采样）/ 可复用 Skill（审批恢复检查单）。触发词：traceparent、joins the caller's trace、new span ID、link back、n8n.execution.id、samples by trace ID、full or drop、resumeUrl、Treat it as a secret、authenticated login、approver field。

## r1214C-1 · 成本要按“成功任务”结账：六本账、一条公式、三种证据层级（来源：Dify《Beyond the Token Bill》2026，122,033B / 18,197 字，2026-12-10 r1214C 本轮实拉；逐串命中 `measure cost per successful task` / `Cost per successful task = Total cost of all attempts ÷ Number of successful tasks` / `a workflow can be marked as successful while still producing an inaccurate or unusable answer` / `your total cost per completed task actually goes up` / `Always match the same task cohort, time period, and cost scope` / `label it estimated model cost per successful task`）

- **六本账，不是一张 token 单**：完整成本视图覆盖 Models（路由/多步推理/回退/LLM 评审）、Knowledge and retrieval（解析/索引/向量存储/检索/Agentic RAG 迭代）、Tools and APIs（付费搜索/CRM/订单/支付/沙箱代码）、Infrastructure and runtime（平台/算力/数据库/日志留存/外部 tracing）、Retries and failures（重复调用/超时/废弃运行/恢复路径）、Evaluation and human review（质检/审批/升级/人工返修）。→ 判据：**只看 prompt+completion token，等于把最贵的返工与人工漏在账外**。
- **公式的分母只算“达标”的任务**：`Cost per successful task = Total cost of all attempts ÷ Number of successful tasks`；分子含该任务批次内所有尝试（失败、重试、必要人工复核），分母只数达到约定业务标准的任务（如已入账的凭证、已解决的工单）。→ 判据：**“跑完没报错”不能进分母**；无错误但答案不可用，仍是失败。
- **便宜模型可能更贵**：换成低价模型后若重试变多、参数传错、员工要手工改写，`total cost per completed task` 反而上升。→ 判据：**比价要比“完成一个任务的总成本”，不是单价表**；先查低价配置是否制造了额外重试与复核。
- **三层证据分开记**：System activity（runs/messages/tokens/tool calls/latency）→ Task outcomes（检索准不准、工具是否有效执行、输出可不可用）→ Business outcomes（周转更快、处理量更大、单次服务成本更低）。→ 判据：**活跃度高不等于 ROI 高**，它也可能只是反复试错；三层要能逐层对上。
- **比较必须同批次、同周期、同成本范围**：只把模型成本估算与已验证的业务结果配对时，指标名要写成 `estimated model cost per successful task`；把基础设施与人工也算进去后，才能叫全成本。→ 判据：**口径不写清，就会把“把活转给人”当成“成本下降”**。
- **与既有 cost-per-success 条目的分工**：已有条目给公式与分布报告；本条补**六类成本边界、分母的业务达标定义、低价模型的反向陷阱、三层证据与口径标签**，重叠约 40%，独有增量 >60%。
- **提升层**：工作流（成本口径与批次对照）/ 工具（逐次归因与人工复核记录）/ 可复用 Skill（成本复盘表）。触发词：cost per successful task、six cost areas、task cohort、verified business outcome、estimated model cost、cheaper model retries、system activity / task outcome / business outcome。

## r1215A-1 · 一次可重建运行：以 run record 为最小观测单元，而不是“翻日志”（来源：Dify《AI agent monitoring and evaluation》2026-11-13 / 11-18 更新，119,322B / 15,692 字，2026-12-10 r1215A 本轮实拉；逐串命中 `Start With One Reconstructable Run` / `A useful run record connects the request to the agent and release, trigger source, workflow, user or system context, model and knowledge operations, tool calls, approvals, timing, usage, and final outcome` / `The objective is not to capture private chain-of-thought. It is to retain inspectable inputs, outputs, actions, dependencies, and workflow decisions` / `collection, redaction, access, sampling, and retention` / `Technical completion and task success must remain separate`）

- **最小观测单元是“一次可重建运行”，不是一张日志表**：一条 run record 要连接 **request → agent 与 release 版本 → 触发源 → 工作流 → 用户/系统上下文 → 模型与知识操作 → 工具调用 → 审批 → 时序与用量 → 最终结果** 十段。→ 判据：**换一个人，只拿这条记录，能不能在不问执行者的情况下重建这次运行**；缺任何一段都不算完整。
- **不抓私有思维链，只留可检查的痕迹**：保留输入、输出、动作、依赖、工作流分支决定即可；不要为了“看懂”去存模型内部推理。→ 判据：**记录里应能回答“它做了什么、依据哪份输入、走了哪条分支”，而不是“它当时在想什么”**。
- **三层观测各答一问**：run 层看单次任务、来源、模型、知识、工具、审批、时序与结果；workflow 层看路径、节点输入输出、失败态；agent/portfolio 层看跨运行的稳定性与退化。→ 判据：**只有 run 层会漏掉系统性退化，只有总分则找不到单次根因**。
- **成功状态 ≠ 任务成功**：`Technical completion and task success must remain separate`——流程跑完只证明技术完成；答案是否可用、是否被人工返修，要另设业务判据。→ 判据：**监控面板上“成功率 100%”必须能和“人工返修率”对上**，对不上就是口径错。
- **采集、脱敏、访问、采样、保留是监控设计的一部分**：prompt、检索文档、工具参数、用户消息都可能含机密；设计阶段就要定谁可看、看多久、怎么脱敏、采样多少。→ 判据：**先写保留与访问规则，再开采集**；事后补脱敏通常已经泄露。
- **与既有 trace / audit 条目的分工**：已有条目管跨服务 trace 接续、采样完整性与审计字段；本条管**run record 的十段内容边界、三层观测分工、技术完成与任务成功的分离、以及采集治理前置**，重叠约 30%，独有增量 >70%。
- **提升层**：工作流（观测设计与排障入口）/ 工具（run record 字段与检索键）/ 可复用 Skill（运行重建检查单）。触发词：reconstructable run、run record、trigger source、agent and release、approvals、timing and usage、technical completion、task success、redaction、retention。


## r1215B-1 · 断言要按“带/不带技能”的二维结果做差分，不按总分：双过删、双败查、只带技能过才是增值、反被拖累是回归（来源：agentskills.io《Evaluating skill output quality》2026-12-10 r1215B 本轮实拉 248,480B / 96,294 字；逐串命中 `Remove or replace assertions that always pass in both configurations` / `These don't tell you anything useful` / `They inflate the with-skill pass rate without reflecting actual skill value` / `Investigate assertions that always fail in both configurations` / `Study assertions that pass with the skill but fail without` / `This is where the skill is clearly adding value` / `Understand why — which instructions or scripts made the difference?`）

- **把每条断言放进二维格子，而不是只看总分**：横轴是“带技能是否通过”，纵轴是“不带技能是否通过”。四个格子各有处置：**双过**（带也过、不带也过）→ 删或换，它对技能价值零信息，只会把带技能的通过率抬高；**双败**（两边都失败）→ 先查断言本身，常见是断言写坏、用例太难、或检查对象错了；**带过不带败**→ 这才是技能真正增值处，要追是哪条指令、哪个脚本、哪个示例起了作用；**带败不带过**（本条按二维逻辑推出的第四格）→ 视为回归，先回滚或定位新增指令的副作用，不能当“模型随机”放过。
- **双过不是“稳”，是“没测到”**：一条在裸模型上本来就过的断言，无法证明技能带来任何东西。→ 判据：**删掉这条断言后，带技能的通过率会不会掉**；不会掉，它就只是分母。
- **双败不是“技能差”，先怀疑尺子**：两边都过不了的断言，要么问的是模型根本做不到的事，要么用例超出技能职责，要么断言在检查一个输出里不存在的东西。→ 判据：**先修断言/改用例，再改技能**；不修尺子就改技能，只会把技能写成为一条坏断言服务。
- **只带技能过的那一格要写成“归因句”**：不要只记“+1”，要写“因为 SKILL.md 第几步要求先校验再执行 / 因为脚本 X 处理了边界 / 因为示例 Y 给了默认”。→ 判据：**说不出是哪条指令起的作用，就无法在下次改动时保护它**。
- **跨次不稳先当歧义处理**：同一用例有时过有时不过（高 stddev），先怀疑用例 flaky 或指令歧义，加示例、收紧措辞；不要用“多跑几次取平均”掩盖。
- **与既有评测条目的分工**：r916A 已给“断言后置、2–3 例起步、上一版快照、delta 成本收益、stddev 高先修歧义”；本条补**二维差分四格与每格处置**，重叠约 45%，独有增量 >55%。
- **提升层**：工作流（断言组合诊断）/ 可复用 Skill（评测断言组合表）。触发词：always pass in both、always fail in both、pass with the skill but fail without、inflate the pass rate、which instructions or scripts、regression quadrant、assertion portfolio。

## r1215B-2 · 断言只写“可客观判定”的：程序可校验 > 可观察可数，模糊与脆断言都不算；风格/设计留给人工复核（来源：agentskills.io《Evaluating skill output quality》2026-12-10 r1215B 本轮实拉；逐串命中 `programmatically verifiable` / `specific and observable` / `countable` / `too vague to grade` / `too brittle; correct output with different wording would fail` / `Not everything needs an assertion` / `These are better caught during human review` / `Reserve assertions for things that can be checked objectively`）

- **优先程序化校验**：能由脚本判的（JSON 合法性、行数、字段存在、文件尺寸、schema）一律交给脚本，比 LLM 判更稳、还能跨 iteration 复用。→ 判据：**能用代码判的，不要请模型判**。
- **其次可观察、可数**：图有没有坐标轴标签、报告是否至少 3 条建议、输出是否含某类文件——具体、能指向产物里的一个事实。→ 判据：**断言要能被第三个人拿产物复核，不用问作者**。
- **两类坏断言要拆**：`The output is good` 这类**太虚**，无法评分；`必须出现某句原话` 这类**太脆**，措辞不同但正确的输出会被误杀。→ 改法：把“好”拆成可数事实；把“原话”改成“语义/结构/要素”检查。
- **不是所有质量都要变成 PASS/FAIL**：文风、视觉设计、整体“对不对味”很难拆成断言，应留给人工复核（或盲评），不要硬编一条永远判不准的规则。→ 判据：**断言只覆盖可客观判定的部分，主观部分单列复核**。
- **与 r1215B-1 分工**：B-1 管“哪些断言该留、该删、该查”，本条管“一条断言本身该怎么写才算尺子”；两条合起来才是断言组合的入口与出口。
- **提升层**：可复用 Skill（断言写法模板）/ 工作流（脚本判机械项 + 人工判主观项）。触发词：programmatically verifiable、specific and observable、countable、too vague to grade、too brittle、reserve assertions、human review。

## r1215C-2 · 迁移 AI 步骤的验收：先定“匹配”再跑，按结构/决策/分类而非逐字，且同时比对运行历史（来源：Activepieces《How to Migrate From Gumloop to Activepieces by Hand》2026-12-10，180,193B / 19,394 字，2026-12-10 r1215C 本轮实拉；逐串命中 `Agree the pass criteria before the first run, not after you've seen the results` / `Text generated by a language model will never match word for word, so define what is acceptable: same structure, same decision, same classification` / `Compare run history as well as outputs` / `A copy that produces the right answer but fails intermittently, or retries silently, isn't ready` / `point the rebuilt copy at a test destination so the two don't overwrite each other or send duplicate emails`）

- **验收标准必须在第一次双跑之前定死**：跑完再定“算不算匹配”，人会不自觉把标准往已看到的结果上调。→ 判据：**先写通过次数与每类输出的匹配定义，再开始跑**。
- **AI 步骤永远不可能逐字一致，匹配要按语义层定义**：允许的等价是 **同结构 / 同决策 / 同分类**；确定性记录（写表的字段）才要求逐字段一致。→ 判据：**拿“文字一样”当 AI 步骤的验收条件，等于永远不通过**。
- **除了最终输出，还要比运行历史**：答对但间歇失败、或静默重试的副本不算就绪；这类问题只在日志里看得到。→ 判据：**双跑要同时看 output diff 与 run history 的失败/重试记录**。
- **写外部系统的副本先指测试目的地**：否则新旧两套会互相覆盖，或给客户发重复邮件；读入侧则要把同一批真实提交路由到两边。→ 判据：**双跑前先隔离写副作用，只共享读输入**。
- **与 r1215B-1 的分工**：B-1 是“带技能/不带技能”的能力差分；本条是“旧平台/新平台”的迁移等价验收，重叠在“对照跑”这一层约 35%，独有增量是 AI 输出的匹配口径与运行历史并比 >65%。
- **提升层**：工作流（迁移验收口径）/ 可复用 Skill（双跑验收表）。触发词：pass criteria before the first run、same structure same decision same classification、never match word for word、compare run history、fails intermittently、retries silently、test destination。

## r1216B-3 · 嵌套工作流的“第几次”必须是一等维度：同一子流程一次案例跑多次，每次都要按序可辨（来源：Dify《Smoother Approvals, Clearer Visibility: What’s New in Dify》2026-12-09，9,635 字，2026-12-10 r1216B 本轮实拉；逐串命中 `Even when a workflow runs the same nested workflow several times on one case, every pass appears clearly in order` / `the step-by-step view ... now travels straight into your external monitoring tool` / `you can see what went into that specific step, where it stumbled, what the AI replied, and the usage behind it` / `Export app and agent traces to any standard observability tool via OpenTelemetry` / `organize activity by business function or stage` / `Following the retirement of Langfuse’s older data-receiving endpoint and the move to Langfuse v4` / `with no broken visibility and no need to rebuild dashboards`）

- **★同一子流程在同一个案例里跑多次时，只按 workflow id 归并会把多次执行压成一次**：客服案例里 ticket review 子流程可能对一张工单跑好几遍；追踪必须把“第几次调用”当作独立维度，按序展示每次的输入、卡点、AI 回复与用量。→ 判据：**trace 身份 = 父运行 + 子调用序号 + 步骤**，不能只有 workflow 名；否则你看到的是“一个结果”，不是“哪一遍出错”。
- **★追踪要能回答“这一具体步骤吃了什么、在哪卡住”**：原文要求外部监控里直接看到 `what went into that specific step, where it stumbled, what the AI replied, and the usage behind it`，不用切回 Dify 控制台。→ 判据：**观测数据要细到步骤级输入/输出/用量**，只给总耗时和最终状态无法定位子流程问题。
- **★用标准协议外送，不锁死某一个后端**：OpenTelemetry 把 app 与 agent 的执行记录、时序、状态、AI 用量送到任意标准平台；还能按业务功能或阶段分组（如线上客服 vs 内部测试）。→ 判据：**生产与测试要在同一套观测里分得开**；否则一条测试流量会把线上基线搅乱。
- **★观测后端的端点退役也是兼容契约**：Langfuse 旧的数据接收端点退役、迁到 v4，Dify 内置集成要保证既有设置继续工作、不重建看板。→ 判据：**升级观测后端先问“现有看板与告警会不会断”**；只改 endpoint 不管兼容，等于把可观测性清零。
- **与既有 trace 条目的分工**：已有条目管 run record 十段、三层观测、技术完成≠任务成功；本条补**嵌套调用的“第几次”维度、步骤级输入/输出/用量、OTel 标准外送与业务阶段分组、观测后端端点迁移的兼容契约**，重叠约 40%，独有增量 >60%。
- **提升层**：工具（OTel 导出与分组）/ 工作流（嵌套调用追踪）/ 可复用 Skill（子流程追踪检查单）。触发词：nested workflow tracing、every pass in order、which invocation、step-level input output usage、OpenTelemetry、business function grouping、Langfuse v4 endpoint retirement、no rebuild dashboards。

## r1216C-3 · AI 生成测试用例：schema 只证形状，需求核对才证正确；通过后再转可执行脚本（来源：n8n《AI Test Case Generation for Production QA Pipelines》2026-11-26，12,915 字，2026-12-10 r1216C 本轮实拉；逐串命中 `Validating the outputs for format, completeness, and correctness` / `Converting to executable scripts translates the validated, structured test steps into actual automation code (such as PyTest, Jest, or Playwright)` / `A JSON schema can check whether generated output has required fields and whether those fields contain the expected data types` / `A separate requirements-based validation check evaluates whether the generated steps and expected results match the application's requirements` / `Ambiguous acceptance criteria can cause the model to invent assumptions` / `test_name, precondition, steps, and expected_result` / `Some AI tools can prioritize tests based on what was changed`）

- **★生成测试用例是五段流水线，不是“让模型写几条”**：喂应用信息（提示词/需求/源码/用户流程）→ 生成场景（步骤/条件/预期）→ 校验格式与正确性 → 转成可执行脚本（PyTest/Jest/Playwright）→ 跑测试并汇总报告。→ 判据：**没转成可执行脚本、没真跑过的，只是测试想法**；生成物必须能进 runner 才算用例。
- **★两道校验必须分开：schema 证形状，需求核对证语义**：JSON schema 只查必填字段与数据类型；`requirements-based validation` 另查步骤与预期结果是否匹配应用需求，并可能需人工复核。原文明确 `Ambiguous acceptance criteria can cause the model to invent assumptions`。→ 判据：**schema 全绿不等于用例正确**；需求含糊时先补验收标准，不然模型会自己编假设。
- **★用例要落成四字段结构，才能被校验与执行**：`test_name`、`precondition`、`steps`、`expected_result`；四字段稳定，才能做 schema 校验、转脚本、算覆盖。→ 判据：**没有前置条件与预期结果的“步骤”，无法判定通过还是失败**。
- **★回归要按“改了什么”排优先级，不是平均跑全量**：用变更组件、需求描述、现有测试覆盖、历史缺陷与历史结果四类输入，优先跑受影响区域。→ 判据：**改动驱动回归**；全量重跑成本高，随机抽样又会漏掉刚改的那块。
- **★覆盖矩阵要显式列边界，别只写 happy path**：API 至少覆盖合法请求、缺必填、类型错、鉴权无效、边界值；端到端至少覆盖表单校验、导航、错误提示、流程中断、多步事务。→ 判据：**每条主流程配至少一条失败/边界路径**；只测成功路径的套件会在真实输入下集体失灵。
- **与既有评估条目的分工**：已有条目管 schema 有效性与语义质量分离、技术完成≠任务成功；本条补**测试用例生成五段流水线、schema/需求两段校验、四字段用例结构、变更驱动回归优先级、API 与 E2E 覆盖矩阵**，重叠约 45%，独有增量 >55%。
- **提升层**：工作流（生成→双校验→转脚本→跑回归）/ 可复用 Skill（测试用例生成检查单与覆盖矩阵）/ 工具（PyTest/Jest/Playwright 执行）。触发词：test case generation、test_name precondition steps expected_result、JSON schema validation、requirements-based validation、ambiguous acceptance criteria、executable scripts、changed components、regression prioritization、boundary values、multi-step transactions。
## r1218C-3 · 测一个数之前先写“哪个结果会改变决定”，测完把运行次数/波动/上限一起带走（来源：GitHub `backnotprop/pstack`·`skills/principle-explain-the-number/SKILL.md`（SHA `7ff00fcf8805872cfb500308ed2bdf5fdd5d6b8b`），2026-12-10 r1218C 本轮实拉；逐串命中 `Write the decision before you run` / `Name the result that would change it, and the noise floor` / `Stop when the run-to-run spread is larger than the effect` / `Ask "why not double?"` / `Name the resource or code path that bounds the result, from a profile or counters taken during a run` / `List what else the number could be measuring` / `Keep the run count, the spread, and the limiter with the number`）

- **★跑之前先写下“哪个结果会改变决定”和噪声底**：没有预设判定线的测量，跑完只会围着数字找解释；当运行间波动大于待测效应时直接停，不要继续加样本硬凑显著。→ 判据：**先有决定，才有测量**；否则测的是“能不能讲出一个故事”。
- **★问一句“为什么没有翻倍”**：结果受哪个资源或代码路径限制，必须来自运行期 profile/计数器，不能靠读代码猜。→ 判据：**说不出上限的数，不能用来比较优劣**；上限也解释了“继续优化还值不值”。
- **★列出这个数还可能在测什么，并逐条用证据排除**：报错、被跳过/被缓存的工作、根本没跑到的代码、只调了一侧、噪声、小到可忽略的片段。→ 判据：**“变快了”可能只是“少干了”**；不排除替代解释，速度提升就是误归因。
- **★数字必须和运行次数、波动范围、limiter 一起保存**：单个均值不可复核，也不能判断下次变化是否超出噪声。→ 判据：**只留一个数等于把测量变成传闻**；三件套齐了，别人才能重跑与质疑。
- **与 `wb-agent-evaluation` 既有条目的分工**：既有条目已管 limiter 必须来自运行期、噪声底、三态结论；本条补**跑前预注册判定线与效应量、`why not double` 的上限追问、替代解释清单、数字三件套**，重叠约 50%，独有增量 >50%。→ **提升层**：工作流（测量前置与归因）/ 可复用 Skill（数字说明模板）。触发词：explain the number、write the decision first、noise floor、why not double、limiter、what else it could be measuring、run count and spread。

## r1221A-1 · 长跑/无人值守任务留一份可审计决策台账：一行一决策、证据用指针、追加不改写（来源：GitHub `backnotprop/pstack`·`skills/show-me-your-work/SKILL.md`（SHA `81f9dc16b7964f00d0044b99bef5259af9db7584`），2026-12-10 r1221A 本轮实拉；逐串命中 `one row per decision` / `Evidence is a pointer, not prose` / `Append-only. A wrong call gets a new row that supersedes it` / `Audit the log against the transcript` / `Cross-model review of the trail`）

- **★台账固定六列，一行只记一个决策**：`ts / phase / decision / why / evidence / result`；evidence 只放能解析的指针（commit SHA、PR 号、`file:line`、artifact/trace/screenshot 路径），不写段落；result 必须是谓词态（`tests green`、`reverted`、`pixel-diff 0`、`INCONCLUSIVE`、`open`）。→ 判据：**点不开、对不上的证据，等于把结论写成传闻**。
- **★只记决策点与检查点，不记每个动作**：选定的分叉、带验证结果的单元完成、转向/回滚及其触发、暴露的阻塞、修好的闸门；循环任务按迭代各一行；琐碎自明动作跳过。新 run 接旧台账时首行 `phase=start`，并写明它没写的那段 `ts` 范围。→ 判据：**流水账会淹没真正需要复核的转折点**。
- **★追加不改写；错判用新行覆盖**：错误调用只能新增一行说明“原行作废 + 实际发生了什么 + 可解析指针”，历史行永久保留。→ 判据：**能改历史就能伪造一致性**；审计要看的正是“当时为什么那么想、后来怎么纠偏”。
- **★交付前拿台账对 transcript 逐段审计，再做跨模型复核**：每个 run 从其 `start` 行到下一个他 run 的 `start` 行为止；逐行核对是否真发生、evidence 是否能解析到所声称的内容；漏记的分叉/回滚/放弃要补行。然后让另一厂商模型的子代理只读台账与 transcript，标出弱证据、未证明的验证、事后看冒险的选择、用户会漏看的缺口；结尾用 `Attention` + `reviewed by <model>` 呈现，`No flags` 合法但模型名不能省。→ 判据：**自审不算复核**；没有独立读者，台账只会重复作者的盲区。
- **与既有 trace/observability 条目的分工**：已有条目管工具调用、时序、输入输出与指标；本条补**决策/理由/证据指针/谓词结果、追加式纠偏、对 transcript 的审计与跨模型复核**，重叠约 30%，独有增量 >70%。→ **提升层**：工作流（长跑任务的可审计交接）/ 可复用 Skill（决策台账模板与复核清单）。触发词：decisions.tsv、one row per decision、evidence pointer、result predicate、append-only、supersede、audit against transcript、reviewed by、Attention。

## r1221C-2 · 指标必须绑定决策，评估分四维，修错先定位层级（来源：Dify《How to Monitor and Evaluate AI Agents in Production》`https://dify.ai/blog/ai-agent-monitoring-and-evaluation`，2026-12-10 r1221C 本轮实拉；逐串命中 `Choose Metrics That Lead to Decisions` / `Each metric should inform a decision` / `Technical completion and task success must remain separate` / `Outcome evaluation` / `Trajectory evaluation` / `Policy evaluation` / `Operational evaluation` / `Where should the fix live`）

- **★六组指标各绑一个决策，没决策的指标不建**：可靠性（success / timeout / tool failure / retries→执行路径是否可靠）、性能（端到端时延 / 节点耗时→用户在哪等）、质量（完成度 / grounding / 相关性 / 规则遵守→是否达到任务标准）、行为与安全（被拒动作 / 异常工具使用 / 审批变化→是否越界）、成本（token / 模型花费 / 工具费→成本为何变）、业务结果（解决率 / 采纳 / 周期→是否创造有用结果）。→ 判据：**没有绑定决策的指标是仪表盘装饰**；先问“这个数变了我要做什么”，答不出就删。
- **★评估四维分开：outcome / trajectory / policy / operational**：结果对不对、路径是否用了对的工具且步骤可接受、是否守住数据与审批边界、是否满足时延/成本/可靠性/升级限制；离线用代表任务+难题+历史失败+高风险场景，线上用生产交互+抽样复核+用户反馈+下游结果，自动 evaluator 必须用领域专家校准。→ 判据：**只看最终答案流畅度，会把“走错路径但碰巧答对”当成成功**。
- **★坏结果先定位该修哪一层，再动手**：task definition（目标与约束是否清楚）/ knowledge（信息是否最新且检索正确）/ model or routing（选的模型是否适合）/ tool（参数与返回是否可靠）/ workflow（分支、校验、审批是否按预期）/ permissions（是否被误拦、越权或身份错）/ evaluation（测试是否反映业务要求）。→ 判据：**不要默认“再加一句 prompt”**；prompt patch 堆在数据、工具、权限问题上是负债。
- **★改进环要有 owner 与 release reference**：business owner 定可接受结果，technical owner 维护 agent / workflow / integration，domain reviewer 在自动评分不足时给 ground truth；监控供证据，生命周期决定 keep / improve / limit / retire。→ 判据：**没有 owner 和上线版本锚点的改进环会停摆**；每条改动要能对到“哪个 release 前后、哪类请求”。
- **与 r1215A-1 的分工**：那条管 run record 十段、三层观测、技术完成≠任务成功；本条补**六组指标到决策的映射、四维评估、七层修错定位、owner + release reference**，重叠约 45%，独有增量 >55%。→ **提升层**：工作流（生产评估与归因）/ 可复用 Skill（指标-决策表与修错层级表）。触发词：metrics lead to decisions、outcome/trajectory/policy/operational evaluation、where should the fix live、prompt patch、release reference、ground truth、keep/improve/limit/retire。

## r1222A-2 · 审计缝隙：一次决策要同时留下执行载荷、跨服务 trace、操作审计与版本证据（来源：n8n《Production AI Playbook: Audit & trace for AI agents》`https://blog.n8n.io/production-ai-playbook-audit-trace-for-ai-agents/`，2026-11-24，2026-12-10 r1222A 实拉；逐串命中 `the workflow in front of you today cannot explain a decision it made last month` / `custom executions data` / `traceparent` / `Version history` / `Audit events record what people did to it` / `retention based on how far back an investigation may need to go`）

- **★先承认审计缝隙：今天的 workflow 解释不了上个月的决策**：prompt 改过两次、订单记录已变、没人记下是哪次 run 做的决定——只靠当前配置复盘，等于用现在的代码给过去的输出背书。→ 判据：**决策不可重建 = 只能凭记忆辩护**；审计要从“保留证据”设计，不是出事后再翻日志。
- **★四类记录分工，不能用一种替代另一种**：执行载荷（每个 node 收到/返回什么，查“回复是否有数据支持”）、trace span（跨 workflow/服务的时间、状态、父子关系，查“时间花在哪、哪步失败”）、操作审计事件（谁创建/修改/发布/登录/改凭据）、版本历史（当时跑的是哪一版定义）。→ 判据：**trace 能定位，但不能代替 payload；版本历史能证明改动，但不能证明这次 run 的输入**。
- **★用可检索的决策标签，把“找得到”变成审计能力**：给每次执行写 `caseId` / `decision` 等业务键，键长 ≤50、值长 ≤255、每次执行 ≤10 条，写前先校验；用精确匹配筛出“批准退款”的所有 run。→ 判据：**标签键要选团队真实会搜的业务 ID**；先写超长值再截断，会把审计线索变成脏数据。
- **★跨服务追一条链，靠 trace context 而不是靠时间猜**：入口带 `traceparent` 就加入调用方 trace，出站 HTTP 继续透传同 trace ID + 新 span ID；子 workflow span 挂在父 span 下；等待人工后恢复的 run 可能开新 trace，但要用 link 指回原 span。→ 判据：**按 execution ID 搜两次，才能把挂起前后两段接上**；只按时间排序会把并发 run 混在一起。
- **★“成功”状态不等于“工作真的发生”**：工具返回空字符串时，执行和 span 仍可能报成功；AI 子节点成功调用后 item count 也可能为 0。空结果要返回明确消息（如 `No order found`），审计时同时看 payload 与 span，不只看状态码。→ 判据：**空数组/零计数是可疑信号，不是成功证据**。
- **★保留期按“可能追多久”倒推，并让执行/trace/审计三套对齐**：执行数据保存载荷，trace 保存跨服务活动，审计事件保存人的操作；采样按 trace ID 整条保留或整条丢弃，低采样会让部分执行没有 trace。上线前先验证目标端保留与访问控制。→ 判据：**保留期短于调查窗口，等于审计能力有天花板**；审批恢复 URL 当秘密处理，审批人身份取认证登录而不是请求体自报。
- **与 r1221A-1 决策台账的分工**：那条管长跑任务的决策/理由/证据指针与追加纠偏；本条管**生产系统里四类审计记录怎么分工、trace 怎么跨服务接、保留期怎么定**，重叠约 35%，独有增量 >65%。→ **提升层**：工作流（生产审计与取证）/ 工具（trace context 与执行标签）/ 可复用 Skill（审计证据包检查单）。触发词：audit gap、execution payload、traceparent、custom executions data、audit events、version history、retention horizon、resume URL secret、empty success。

## r1222C-1 · 流程评估要跑数据集，路由要拿概率而不是散文（来源：Langflow《Langflow 1.14 released》`https://www.langflow.org/blog/langflow-1-14/`，2026-12-08，2026-12-10 r1222C 实拉；逐串命中 `runs a flow against a dataset of test cases and scores every answer` / `returns probabilities instead of generated text` / `follow the most likely route by the returned probabilities` / `The API contract is now frozen` / `An unknown value returns 422`）

- **★流程评估=同一数据集重跑并逐答打分，不是改完 prompt 凭感觉**：Evaluations 让 flow 跑一个 test cases 数据集，对每个答案打分；改完客服 bot 的 prompt 后，用同一批客户问题再跑一遍，比较前后。→ 判据：**没有固定数据集与逐例分数的“优化”无法证明有效**；数据集、评分口径、改动版本三样要一起留。
- **★路由用概率模型，不用生成式散文**：decision model 只回答一个固定问题（如“这条消息该哪个团队处理”），返回每个选项的概率而不是生成文本；组件把概率以 JSON 交给下游，Smart Router 用同一模型按概率走最可能路线。→ 判据：**需要“走哪条路”时，要的是可比较的数值分布，不是一段解释**；概率可用于设放行门与人工复核带（阈值由业务定，不要照搬别人的数）。
- **★接口契约冻结后，参数位置与非法值要显式报错**：Workflow API 转正后契约冻结；`POST /api/v2/workflows` 支持 `sync` / `stream` / `background`；sync 与完成的 background 返回 `outputs` 和 `session_id`；background 返回 `job_id`，可查结果、停任务、读事件；`stream_protocol` 未注册返回 422；`globals` 只在 sync 传，stream/background 带 `globals` 也返回 422。→ 判据：**冻结的契约要敢拒绝，不能静默忽略错参数**；错误码是调用方的修复指针。
- **与既有评估条目的分工**：既有条目讲 golden set、trace-to-dataset、LLM judge、统计功效；本条补**flow 级数据集重跑 + 概率决策模型作为路由门 + 冻结 API 的 422 纪律**，重叠约 45%，独有增量 >55%。→ **提升层**：工作流（评估-路由闭环）/ 工具（概率 JSON 与 API 契约）/ 可复用 Skill（改前改后同集对照）。触发词：evaluations dataset、score every answer、decision model probabilities、Smart Router、frozen API contract、stream_protocol 422、globals only sync。
