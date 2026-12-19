---
name: wb-subagent-delegation
description: "子Agent委派纪律（Subagent Delegation Workflow）。只有当任务能真正并行或明显提升效率时才调用子 Agent；主 Agent 负责目标、拆分、分工、汇总，子 Agent 只处理明确范围并返回结构化结果，主 Agent 统一去重、冲突检查与整合。当用户提到子 Agent、委派、并行处理、多 Agent、delegate、A2A 时使用。"
version: 2.77.0
agent_created: true
module: OI
modules: OI
---

# 子Agent委派纪律（能一次完成就不要拆多个Agent）

## 核心判断
调用多个Agent是手段不是目的。多数任务主Agent直接做更快、更省、更少出错。**只有"真能并行"或"明显提效"才委派**——这与 `personal-ai-os` 的"最短路径"和 AGENTS §0.12 的反过度流程化一致。

## 何时委派（准入） · （全文已下沉 references/knowledge-base.md 同名小节，r1460A-1 正文预算下沉）

## 主Agent职责（四件必须做）
1. **定目标**：一句话说清总目标 + 验收标准；说清"哪些算完成"。
2. **拆 + 分工**：拆成最小独立子任务；每个子Agent的**范围、输入、输出契约、截止产物**写死，且边界**不重叠**。
3. **派发**：用 Agent 工具；prompt **自包含**（含背景、范围、返回格式、明确"不该碰哪些已由他人负责的领域"）。
4. **汇总**：统一**去重、冲突检查、最终整合**成一份交付物，并对受影响结果重新核对。

## 子Agent职责
- 只处理分配到的明确范围，**不重复调查其他子Agent已负责的领域**（派发时显式列出"你不该碰 X/Y"）。
- 返回**结构化结果**，固定字段便于主Agent直接拼接去重：
  - `结论`：直接给答案
  - `关键事实`：事实性内容
  - `证据来源`：出处 / 文件 / 页码 / URL
  - `未覆盖`：哪些没做到
  - `不确定项`：标注假设 / 待验证 / 信息不足
- 失败或超出范围 → **显式回报**，不编造、不静默跳过、不伪装完成。

## 与现有技能分工
| 场景 | 走哪 | 本技能只补什么 |
|---|---|---|
| 领域角色路由（8 岗分派） | `personal-ai-employees` | 它管"派给哪个领域角色"；本技能管"是否 / 如何用 Agent 工具并行做" |
| 跨Agent共享记忆 / 交接 | `agent-guild` | 子Agent共享身份 / 规则 / 记忆走它；本技能管运行时委派纪律 |
| 子任务需规约驱动实现 | `wb-spec-driven` | 每个子任务落地可交给它的计划-实现-验证循环 |
| 子任务内部失败根因 | `wb-debug-loop` | 子Agent内部排障走它，本技能不管具体排障 |

## r1202B-3 · （全文已下沉 references/knowledge-base.md 同名小节，r1458C-1 正文预算下沉）
## 失败处理
- 子Agent失败 / 超时：主Agent先**重试一次并收紧范围 / 澄清输入**；仍失败则主Agent**自己补做该块**或明确标注"未覆盖 + 原因 + 可继续位置"。
- **严禁**：为"继续执行"掩盖子Agent真实失败；把未完成的块伪装成已完成；把冲突块擅自选边不报。
- 整合后必须对**冲突块与受影响结果重新核对**（尤其多个子Agent结论互相打架时）。

## 多 agent 不预定义角色：给共享库让 lead 自建五张表，任务树可动态下钻（r1210C-1）

来源：Anthropic `claude.dev/blog/safely-scaling-multi-agent-teams-with-fable-5-2/`（2026-11-09，2026-12-10 r1210C 本轮重拉 151,477B，正文 19,308B）；逐串命中 `The lead set up five tables in the database` / `Announce` `Assign` `Notes` `Subtasks` `Landed` / `Subtasks: A to-do list where any agent can add a task and the first helper to claim it owns it` / `The tree grew whenever a piece proved too hard for a single agent, ultimately reaching 2,418 tasks up to 10 levels deep` / `Each piece could assume the pieces beneath it, so hundreds of helpers could work in parallel before those pieces were proved`

- **只给两层，不按组织架构预设专家角色**：一个 lead + N 个 helper。lead 在前 10 分钟自建五张共享表：`Announce`（对全队的命令）、`Assign`（谁负责什么）、`Notes`（公开进展板）、`Subtasks`（任何 agent 可添加、第一个认领者拥有的待办）、`Landed`（完成日志）。
- **任务树由执行者继续下钻**：一块任务对单个 agent 太大，就拆成子任务挂到树下；案例中树长到 2,418 个任务、10 层深。拆分权不只在 lead，执行者遇到过大块可以自己拆。
- **父任务可以先假设子任务成立**：因此数百个 helper 能在子任务尚未证明前并行推进，不必等所有前置串行完成；这是“宽并行 + 深分解”同时成立的关键。
- → 判据：**协调靠共享账本里的状态，不靠消息工具或固定角色**；固定专家角色是弱模型脚手架，强模型会按当前上下文自己分工。没有共享任务状态时，加再多 agent 也只是加重复。
- **提升层**：工作流（共享账本与动态任务树）/ 可复用 Skill（五表 schema 与认领规则）。

## 每 agent 独立沙箱、身份在沙箱外打标、共享库限时限量、分支隔离（r1210C-2）

来源：同上，2026-12-10 r1210C 实拉；逐串命中 `Each agent worked in a sandbox with no internet access` / `A single shared machine hit its limits at about 100 agents: more than half of our 100-agent runs had to be stopped or restarted because memory, disk, or CPU ran out` / `With 1,000 separate sandboxes` / `The gateway tagged each request with the agent's identity outside the sandbox, to prevent one agent from posing as another` / `Database calls ran under a shared unprivileged role. Each SQL statement had a five-second time limit, and writes were refused above 256 MiB` / `An agent could push only to its own Git branch and open a merge request into main` / `A separate job then merged the changes into main, refusing them only in cases of a conflict or a fault`

- **一个 agent 一个沙箱，不共享一台机器**：单机在约 100 个 agent 就到内存/磁盘/CPU 上限，100 个 agent 的跑批过半被迫停止或重启；改成 1,000 个独立沙箱后规模才上去。扇出前先算“每个 agent 的独立资源账”，不是只算总并发。
- **身份必须在沙箱外打标**：网关在请求进入沙箱前写入 agent 身份，防止一个 agent 冒充另一个；不能依赖 agent 自报身份。
- **共享资源用最小权限 + 硬限额**：共享数据库用无特权角色；每条 SQL 5 秒上限；单次写入超过 256 MiB 直接拒绝；agent 没有专用消息工具，只能经数据库与 Git 协作。
- **写入只到自己分支，合并由独立作业做**：agent 只能 push 自己的 Git 分支并开 merge request；另一个作业负责合入 main，只在冲突或故障（如无关历史）时拒绝。
- → 判据：**能否安全扇出，取决于三件事是否同时成立**：独立计算、外部断言身份、共享资源有界；缺一项，规模一上去就先坏在隔离或写入上。
- **提升层**：工具（沙箱/网关身份/限额）/ 工作流（分支与合并流水线）/ 可复用 Skill（扇出资源账）。

## 监控要双版本：看 CoT + 互通信 vs 只看动作；拦截按角色分级（r1210C-3）

来源：同上，2026-12-10 r1210C 实拉；逐串命中 `a prompted LLM classifier that can block each tool call` / `When the classifier blocks a tool call, the whole agent team stops and a person must review the block before the team can restart` / `monitors that viewed the agents' chain of thought (CoT) and interagent communication were able to detect all sabotage attempts` / `In parallel, we run an action-based version of the same monitor—which sees only actions, not CoT—to guard against an agent's reasoning persuading the monitor` / `Only a block on the lead would have ended the run; a block on a helper removed just that helper` / `offline monitor ... able to look up actions from other agents`

- **两个实时监控并行，各看一面**：CoT + agent 间通信监控能看见“怎么商量”的破坏，红队分解攻击全部被它抓到；只看动作的监控看不见推理，因此不会被 agent 的自我辩解说服。两者都不能单独省掉。
- **离线监控补跨 agent 视野**：离线监控能回查其他 agent 的动作，专门发现单条实时流里看不出的跨 agent 协同问题。
- **拦截范围随角色关键性分级**：拦到 helper 只移除该 helper，队伍继续；拦到 lead 则全队停止，必须人工复核后才能重启。不是所有拦截都该全停。
- → 判据：**监控要分别回答“它怎么想的”和“它做了什么”**；只监控动作会漏协同型攻击，只监控 CoT 会被说服型推理绕过。拦截后的爆炸半径要按角色预先定义。
- **提升层**：工具（双监控与分类器）/ 工作流（拦截分级与人工复核）/ 可复用 Skill（多 agent 监控面清单）。

## 难度判断是暂定值：agent 会低估并提前停，靠实际吞吐重排与人类鼓励（r1210C-4）

来源：同上，2026-12-10 r1210C 实拉；逐串命中 `Agents tend to give up on hard problems and misjudge their difficulty` / `Early on, helpers judged 47 of the 60 statements infeasible within the run's budget, yet the team went on to prove most of them` / `Human encouragement at such moments can keep agents from stopping too early` / `there is no reason to idle` / `do not wait for me` / `the team's throughput is far higher than the early 'infeasible-in-budget' verdicts assumed`

- **早期“做不完”的判断经常是错的**：60 个命题里 helper 初判 47 个在本轮预算内不可行，团队后来证明了其中大多数。不要把第一轮可行性投票当成最终范围。
- **按实际吞吐动态重排**：lead 先把人集中到 10 个可完成的命题，吞吐被证明远高于预期后，再把 helper 调回先前被判“不可行”的硬任务；并明确告诉空闲 helper “不要等我”，允许自取任务。
- **在 agent 想停的时刻给人一句鼓励**：agent 倾向在难题前放弃并误判难度；人类在这些节点介入，能阻止团队过早收工。
- → 判据：**难度估计是暂定值，实际吞吐才是调度依据**；检查点看“事实增量/完成速率”，而不是看早期可行性投票。若 agent 集体想停，先复核是不是低估，再决定缩范围。
- **提升层**：工作流（动态重排与人类鼓励节点）/ 可复用 Skill（难度复核与停摆检查单）。

## r1214B-2 · 托管工作树：删前先快照 tracked+非忽略 untracked；快照失败就不许回收（来源：OpenClaw `docs.openclaw.ai/concepts/managed-worktrees` 617,780B / 193,528 字，2026-12-10 r1214B 独立实拉；逐串命中 `snapshots their tracked and non-ignored untracked contents before ordinary removal` / `Capacity eviction also preserves the checkout if its recovery snapshot cannot be completed.` / `Keep disposable builds and temporary clones in the session's .openclaw/tmp/` / `Do not create task worktrees inside a shared`）

- **一个 agent 任务一个分支与检出，但不建在源仓库里**：托管工作树由共享状态库登记，任务结束/回收时才删；它的价值是隔离，不是把临时目录塞进源仓库。
- **删除前必须先快照，快照范围=tracked + 非忽略的 untracked**：原文只保证这两类；被 `.gitignore` 排除的产物不在快照里，别把“有快照”当成“什么都不会丢”。判据：**回收 agent 工作树前先确认快照完成**，否则未提交的草稿、临时脚本、生成的中间物会直接消失。
- **快照失败时宁可保留检出**：容量回收（capacity eviction）在恢复快照做不完时会保留该检出；这是“删除动作可以失败、数据不能失败”的方向。判据：**清理脚本遇到快照报错必须停在保留态**，不许继续 rm。
- **临时构建放会话的 `.openclaw/tmp/`，任务工作树不要建在共享检出内部**；要离开共享 checkout 就新开一个项目会话。判据：**“临时”与“任务隔离”分两个目录**，混用会把垃圾写进别人的分支。
- **与既有 worktree 条目的边界**：已有“子代理从默认分支拉 worktree、嵌套 3 层”；本条补**回收前的数据保全与失败方向**，重叠约 35%，独有增量 >60%。
- **提升层**：工作流（工作树生命周期与回收）/ 工具（快照与容量回退）/ 可复用 Skill（删前快照检查单）。触发词：managed worktree、tracked + non-ignored untracked、snapshot before removal、eviction preserves checkout、.openclaw/tmp、不要建在 shared checkout。

## r1214C-3 · 控制事件要有“超车道”：中断先同步占位，再取消；停止不得排在被停的工作后面（来源：OpenClaw《Session controller》2026，290,445B / 54,072 字，2026-12-10 r1214C 本轮实拉；逐串命中 `Stop and lifecycle requests are control events. They must not wait behind the work they are supposed to cancel, or be dropped by ordinary mailbox overflow` / `An interrupt reserves its priority synchronously before cancellation or any settlement wait can wake an older drain` / `Priority belongs to that exact input; retiring an older interrupt cannot remove a newer reservation`）

- **控制事件与普通输入走两条通道**：Stop / lifecycle 请求是控制事件，不能排在它们要取消的工作后面，也不能被普通邮箱溢出丢掉。→ 判据：**取消请求的时延上限，不能由被取消任务的队列深度决定**；否则“停止”只是排在队尾的愿望。
- **中断先同步预留优先级，再执行取消**：`An interrupt reserves its priority synchronously before cancellation or any settlement wait can wake an older drain`。→ 判据：**先把优先级钉住，再去等旧工作收尾**；反过来，旧工作的排空可能先把后来者挤掉。
- **优先级属于那一条具体输入，不随“旧的被撤”消失**：`Priority belongs to that exact input; retiring an older interrupt cannot remove a newer reservation`。→ 判据：**撤旧中断不能顺手撤掉新中断的预约**；按“会话级中断标志”实现，会把后来的高优请求一起清掉。
- **相邻边界**：排队中的请求不得因有可见 run ID 就显示成执行中，也不得继承活动运行的超时（该条已由 r953C 覆盖，本条不重复落）。→ 本条只补**控制事件的通道隔离、同步预留与预约身份**。
- **与既有条目分工**：已有条目管“一个布尔答不了六个状态”“取消≠完成”；本条管**中断的优先级预约时序与身份归属**，重叠约 30%，独有增量 >70%。
- **提升层**：工具（中断预约与队列旁路）/ 工作流（停止/中断的时序契约）/ 可复用 Skill（取消路径检查单）。触发词：control events、Stop and lifecycle、mailbox overflow、interrupt reserves priority synchronously、priority belongs to that exact input、newer reservation。

> 学习轮/来源条目共 164 节，原文已整段下沉 `references/knowledge-base.md`（按 `rXXXX` 或关键词检索）；正文只保留常驻操作手册。

## r1221A-3 · 对抗评审的 finding 必须由一次真实运行证明：多路拆、逐条复跑、按根因合并，只报不修（来源：GitHub `backnotprop/pstack`·`skills/interrogate/SKILL.md`（SHA `7d9674b72b159e6c4ff5e6c177f583680b935242`），2026-12-10 r1221A 本轮实拉；逐串命中 `A finding survives only when a run proves it` / `Report the findings. Do not apply fixes` / `Break this change` / `Keep every verified finding` / `Dropped`）

- **★先把“评审对象”和“意图”钉死**：默认范围是分支相对 merge base 的 diff 加工作树；先用 `in-your-own-words` 从用户消息、commit、PR 描述复述意图，意图不清就先问。→ 判据：**没有意图，任何行为差异都能被说成 bug**；评审必须先有“本来应该怎样”。
- **★四路对抗者各在自己的 worktree 里破，未提交改动也复制过去**：给每个对抗者的 brief 固定为“破这个改动；每条 finding 必须用真实代码上的运行证明（失败测试、复现脚本、命令输出）；复现留在自己的 worktree；只报跑过的；风格/命名/结构/需要未来改动才成立的先不报；没有 finding 是合法结果”。→ 判据：**同一个 worktree 里互相改，会把证据和污染混在一起**；隔离后每条 finding 才能独立复跑。
- **★主控逐条复跑验证，只留“输出显示失败且失败破坏意图”的**：风格、命名、结构、未来风险一律丢；同一根因合并；不采用 arena 的“选一个赢家”阶段——对抗者找到的是不同失败，verdict 保留全部已证 finding。→ 判据：**听起来对但没复跑过的 finding 不算 finding**；合并根因是为了不把同一 bug 报十遍。
- **★输出三块，且不顺手修**：`Intent`（复述）→ `Findings`（命令、实际输出、如何破坏意图、哪些对抗者命中）→ `Dropped`（每个对抗者丢了几条、为什么）。→ 判据：**评审与修复分离**，才能先看清真实失败面，不被“边修边改目标”带跑。
- **与既有评审条目的分工**：`wb-code-review` 管门槛、阻断项与结构优先级，r1221A-2 管爆炸半径；本条补**多路对抗生成、run-proof 准入、逐条复跑与根因合并、只报不修**，重叠约 35%，独有增量 >65%。→ **提升层**：工作流（对抗评审协议）/ 可复用 Skill（对抗者 brief 与 finding 格式）。触发词：interrogate、adversarial review、break this change、run proves it、repro、verified finding、dropped、do not apply fixes。

## r1221B-2 · 扇出前先声明形状与选择规则，worker 结果缺 SHA/方法就丢弃重派（来源：GitHub `backnotprop/pstack`·`skills/swarm/SKILL.md`（SHA `cf6d20c87258bc7753076d86f26a22c5734aae93`），2026-12-10 r1221B 本轮实拉；逐串命中 `State the done predicate and the artifact or report` / `Partition into slices, race N workers on identical briefs, or mix both` / `declare first pass, rank all, or best-of before spawning` / `each brief names the exact SHAs` / `A measurement brief also names the method` / `PASS, ISSUES, or BLOCKED with evidence` / `A gap does not count as a pass`）

- **★开跑前先写完成谓词与要交的单一报告/工件**：扇出不是“多派几个”，而是先定“什么算完成、最后必须返回什么”。→ 判据：**完成谓词不写，worker 各自定义成功，汇总时无法判定**。
- **★先选形状，再选规则，且规则必须在 spawn 前声明**：形状只有三种——按切片分区、同一 brief 多 worker 竞速、两者混合；竞速/混合必须先说清 `first pass`（第一个通过即收）、`rank all`（全排序取优）、`best-of`（取最好）。→ 判据：**跑完再选“取哪个结果”，就是事后挑赢家**；规则前置，结果才可比较。
- **★每个 worker 有自己的可写输出；验证/测量 brief 必须带精确 SHA 与方法**：写文件就各给独立路径/工作树；验提交必须点名确切 SHA；测性能必须点名样本数、一个样本是什么、运行顺序；worker 在结果里同时记录 SHA 与方法。→ 判据：**没有 SHA 的“我验过了”无法复跑，没有方法的“快了”无法比较**。
- **★报告只收 PASS / ISSUES / BLOCKED + 证据，能证明缺陷就列全**：不允许“看起来可以”；一个 worker 能证明多个缺陷时，必须把所有能证的都列出，不能只报第一个。→ 判据：**只报第一个会把后面的真问题留在盲区**。
- **★汇总时先丢不合格结果，再重派一次；第二次仍缺就是 gap，gap 不算 pass**：结果没记录 brief 要求的 SHA 与方法，直接丢弃并重派同一 worker 一次；仍缺则记为缺口。覆盖型必须每个切片都有结果；竞速型严格按事先规则选；不粘贴 worker 原始长文，只出一张结果表 + 每条问题一行 + 缺口/掉线 + 使用的竞速规则。→ 判据：**把缺口当通过，是扇出最常见的假绿**；掉一个 worker 可以 N-1 继续，但必须显式记录。
- **与既有 OpenClaw swarm 条目的分工**：已有条目管“程序即编排、collector、并发/总量上限、per-agent 开关”；本条补**完成谓词、三种形状与竞速规则前置、每 worker 输出隔离、SHA/方法证据契约、缺证据重派一次与 gap≠pass**，重叠约 40%，独有增量 >60%。→ **提升层**：工作流（扇出协议）/ 可复用 Skill（swarm brief 与汇总表）。触发词：swarm、done predicate、partition/race/mixed、first pass、rank all、best-of、exact SHAs、measurement method、PASS ISSUES BLOCKED、gap is not a pass。

## r1221C-1 · 多智能体上生产是三阶段而非一步到位：先验证架构、再建验证集、最后做可观测与可复用仓（来源：DeepLearning.AI《Engineering Multi-Agent Systems: A Path from Prototype to Production》`https://www.deeplearning.ai/blog/engineering-multi-agent-systems-a-path-from-prototype-to-production`，2026-12-10 r1221C 本轮实拉；逐串命中 `Phase 1 — Concept to Prototype` / `Phase 2 — Prototype to Reliability` / `Phase 3 — Reliability to Production` / `opt-in agency` / `adding AI decision-making only where it provides clear value` / `Create a validation set to measure improvements objectively`）

- **★Phase 1 概念到原型：先画业务流程，再定义角色与任务，第一版只验证架构**：给每个角色写清 role / goal / backstory，给每个任务写清 description 与 expected output；本地跑通第一版，观察 agent 之间怎么交互、哪里卡住。→ 判据：**原型阶段的成功标准是“架构被验证”，不是“输出已经漂亮”**；过早打磨文案会掩盖编排缺陷。
- **★Phase 2 原型到可靠：加确定性控制、记忆与关键决策 HITL，并建固定 validation set**：guardrails 能用代码判定就不要只写进 prompt；关键决策留人工检查点；每次改 instruction / tool / model 都用同一套代表任务与难例回归。→ 判据：**没有固定验证集的“感觉更好了”不算改进**；验证集是后续所有改动的共同标尺。
- **★Phase 3 可靠到生产：Flows 细粒度编排 + 全链路 tracing + 可复用 agent/tool 仓 + 持续评估**：生产化补的不是更强模型，而是可观测（每次决策与工具调用可追）、可复用（常用 agent/tool 不重复造）、可持续评估（发布前后能对比）。→ 判据：**上生产看“可观测、可复用、可持续评估”三件事，缺一件就还是原型**。
- **★opt-in agency：只在 AI 决策确实创造价值处放开自治**：Crews 适合自主探索，Flows 适合受控顺序流程；两者可组合，但每一步先问“这里让模型自由决定是否真的比写死流程更好”，否则用确定性代码。→ 判据：**自治是逐点选择，不是整套系统默认放开**。
- **与 r1214A-3 的分工**：那条只管“任务定义占八成、persona 占两成、专才优于通才”；本条补**三阶段门槛、validation set、生产可观测与可复用仓、opt-in agency 的逐点选择**，重叠约 25%，独有增量 >75%。→ **提升层**：工作流（多智能体生产化阶段门）/ 可复用 Skill（阶段检查单与验证集模板）。触发词：concept to prototype、prototype to reliability、reliability to production、validation set、opt-in agency、Crews vs Flows、guardrails、HITL、tracing、reusable agent repository。

## r1237A-3 · 并行调查要开“对抗组”而不是“分身组”：视角互不重叠、彼此证伪、每人 5-6 个任务
- **原文事实**（Claude Code《Orchestrate teams of Claude Code sessions》`https://code.claude.com/docs/en/agent-teams.md`，2026-12-11 r1237A 本轮实拉 6,133 词；逐串命中 `Spawn three teammates to review PR #142: one focused on security implications, one checking performance impact, one validating test coverage` / `Have them talk to each other to try to disprove each other's theories, like a scientific debate` / `Sequential investigation suffers from anchoring` / `Start with 3-5 teammates for most workflows` / `If you have 15 independent tasks, 3 teammates is a good starting point` / `Having 5-6 tasks per teammate keeps everyone productive and lets the lead reassign work if someone gets stuck` / `Three focused teammates often outperform five scattered ones` / `Two teammates editing the same file leads to overwrites`）
- **判据**：① **并行度由“可独立证伪的视角数”决定，不由任务条数决定**——15 个独立任务仍从 3 个开始，因为协调开销与冲突概率比人多更快膨胀。② 每个 worker 必须有一个**互不重叠的判据**（安全/性能/覆盖），重叠即重复劳动。③ 根因不明时用“竞争假设 + 互相反驳”，不用“轮流排查”：顺序调查会被首个合理解释锚定，对抗结构让幸存假设更接近真因（此条与既有“agent 团队三类社会性失败”互补：那边说谁会沉默/谁被当结论，这边给出可执行的反锚定排布）。④ 文件归属必须切开，同文件双写等于互相覆盖；只要结果的场景用子代理（结果摘要回主线，成本更低），需要互相挑战才开团队。

## r1238C-2 · 四种多步编排按「计划归谁」选型：把计划搬进脚本，中间结果就不再挤上下文（来源：code.claude.com/docs/en/workflows.md 6,761 词，2026-12-11 r1238C 本轮实拉；KB 4851 行旧条把 dynamic workflow 描述为「模型推理识别可并行子任务、代码不管理并发」，与本轮官方原文冲突，此处按官方口径更正并补选型表；`script variables`/`计划归谁` 全 0 命中）

- **★同一件多步任务有四种跑法，差别只在「谁决定下一步」和「中间结果放哪」**：子代理＝Claude 逐轮派一个工人，中间结果进上下文；技能＝Claude 按指令走；agent team＝一个 lead agent 逐轮分派同伴，中间结果进共享任务清单；workflow＝脚本决定，中间结果进脚本变量。**（原文）Subagents: Claude, turn by turn / Skills: Claude, following the prompt / Agent teams: The lead agent, turn by turn / Workflows: The script；Where intermediate results live: Claude's context window / … / Script variables**。→ 判据：**「多步任务一律上子代理」**：子代理不改变「结果落回上下文」这件事，步数一多就爆；**「要可重复的是那个工人」**：子代理可重复的是 worker 定义，workflow 可重复的是编排本身。
- **★工作流是 Claude 写的一段 JS，由运行时在后台执行**：脚本自己持有循环、分支与中间结果，所以 Claude 的上下文里只剩最终答案；会话保持可响应，中断后可在同一会话里续跑。**（原文）A dynamic workflow is a JavaScript script that orchestrates many subagents at once... a runtime executes it in the background while your session stays responsive；A workflow script holds the loop, the branching, and the intermediate results itself, so Claude's context holds only the final answer**。→ 判据：**「工作流＝更聪明的子代理调度」**：不是同一类东西，差别是控制权从模型挪到了代码；**「几百个 agent 并行只能靠模型自己数」**：脚本才是那个循环。
- **★规模与中断的代价要一起看**：子代理一轮几个任务、团队几个长跑同伴、工作流一次几十到几百个 agent；中断时子代理与技能是「重跑这一轮」，团队是「同伴继续跑」，工作流是「同会话可续」。选型时把「重跑成本」当成和规模同等的一列，而不是只看能并行多少。**（原文）Scale: A few delegated tasks per turn / … / Dozens to hundreds of agents per run；Interruption: Restarts the turn / … / Resumable in the same session**。→ 判据：**「能并行就并行」**：重跑一次几十个 agent 的代价要在选型时先算；**「断了就从头再来」**：工作流这条路径本来是可续的。
- **★把计划搬进代码换来的不只是数量，还有可复用的质量模式**：工作流可以让相互独立的 agent 在汇报前互相对抗式复核彼此的发现，或从多个角度各起草一版再互相权衡，得到比单遍更可信的结果——这种「对抗复核」是编排层的能力，不是提示词层的叮嘱。**（原文）it can have independent agents adversarially review each other's findings before they're reported, or draft a plan from several angles and weigh them against each other**。→ 判据：**「想更准就多跑几遍取多数」**：独立起草+互审比重复同一遍更有信息量；**「复核写进提示词就行」**：要保证每次都发生，得由编排结构保证。
- **★旧认知更正**：KB 原记「模型推理识别可并行子任务 spawn subagents…代码不管理并发」；本轮官方口径是编排由脚本承担（循环/分支/中间结果都在脚本里），`/deep-research` 这类内置工作流就是按阶段扇出搜索再交叉核对。**（原文）Run /deep-research … It fans out web searches across several angles, fetches and cross-checks the sources it finds, and synthesizes a cited report**。→ 判据：引用旧条目讲「dynamic workflow」时要按脚本编排说，不要再讲成模型实时调度。

## r1239A-1 · 子代理配置的三处静默失败：未知字段不报错、后台工具面被悄悄裁掉、到限输出只标 partial（来源：code.claude.com/docs/en/sub-agents.md 15,089 词，2026-12-11 r1239A 本轮实拉；此前本技能只覆盖 OpenClaw 侧 spawn/嵌套/投递契约，`does not recognize or apply`/`SubagentHandback`/`propose_skills` 全 0 命中）

- **★未知 frontmatter 字段被静默忽略，配置写了等于没写**：多词字段必须 camelCase 且与官方表逐字一致；Claude Code 对不认识的字段**不报错直接忽略**。要定位拼错的字段，在启动时加 `--debug`，然后去 `~/.claude/debug/<session-id>.txt` 里搜 `does not recognize or apply`（需 v2.1.296+）。**（原文）Claude Code ignores a field it doesn't recognize without reporting an error... search the debug log ... for `does not recognize or apply`**。→ 判据：**「我配了但没生效」先怀疑字段名**，别先怀疑运行时；**「没报错就是配上了」**：恰恰相反，没报错才是危险信号。
- **★`tools`/`disallowedTools` 的写法会改变语义面**：`disallowedTools` 里带说明符（如 `Bash(git push *)`）仍会**整条移除该工具**，不是只挡那类调用；`tools` 列表里若没有一项能解析成真实工具，子代理通常**直接启动失败**并列出这些条目。`skills` 字段预加载的是**技能全文**而不只是描述，未列出的项目/用户/插件技能仍可通过 Skill 工具调用。**（原文）An entry with a specifier, such as `Bash(git push *)`, still removes the whole tool... The full skill content is injected, not only the description**。→ 判据：**「只禁 push」**：在这套语法里等于禁掉整个 Bash；**「预加载就是给个名字」**：给的是整份正文，按上下文预算算。
- **★后台跑的默认会砍掉大部分内置工具，而且不报错**：子代理先继承主会话工具，再过两道过滤器。第一道对**所有**子代理移除固定一小撮（`Agent`（到深度上限时）、`AskUserQuestion`、`EndConversation`、`EnterPlanMode`、`ExitPlanMode`（除 `permissionMode: plan`）、`propose_skills`、`ScheduleWakeup`、`WaitForMcpServers`、`Workflow`）；第二道只对**后台**子代理生效：保留 MCP 全部工具与 `SubagentHandback`，保留 `Read`/`Grep`/`Glob`/`LSP`/`Bash`/`PowerShell`/`Edit`/`Write`/`NotebookEdit`/`WebFetch` 等，**其余内置工具会被移除且不报错**，只有整份 `tools` 列表解析为空时才失败。**（原文）Don't rely on other built-in tools in a background subagent: Claude Code removes most of them, whether inherited or listed in the tools field. The removal reports no error unless it leaves the tools list resolving to nothing**。→ 判据：**「我在 tools 里写了它就有」**：后台模式下写了也可能被裁；**「前台能用的工具后台也能用」**：两套过滤规则不一样。
- **★`maxTurns` 到限不是失败，是 partial 可续**：达到上限时子代理停止，输出被标为 **partial**，Claude 可以 resume 它继续干（partial 标记需 v2.1.246+）。**（原文）When the subagent reaches the limit, Claude Code returns its output marked as partial, and Claude can resume it to continue**。→ 判据：**「到上限=这个子代理废了」**：它是可续的分段执行；**把 partial 当完整结果往下游传**：下游会缺最后一截。
- **★`isolation: worktree` 的分支基点是默认分支，不是父会话 HEAD**：这让隔离副本从干净基线起步，也意味着父会话里未提交的改动**不会**出现在子代理工作树里；`omitClaudeMd` 可让子代理不加载用户/项目/本地 CLAUDE.md（托管策略文件仍加载）。**（原文）By default, the copy branches from your default branch rather than the parent session's HEAD**。→ 判据：**「子代理会看到我刚改的文件」**：worktree 隔离下看不到，先提交或显式传文件；**「不加载 CLAUDE.md 就等于没有规则」**：托管策略仍在。

## r1239C-1 · 动态工作流把「计划」移进脚本：与子代理/技能/团队的五行分工表，`ultracode` 只认人类输入，保存位置有就近与符号链接规则（来源：Claude Code《Orchestrate subagents at scale with dynamic workflows》`https://code.claude.com/docs/en/workflows.md` 6,761 词，2026-12-11 r1239C 本轮实拉；逐串命中 `A dynamic workflow is a JavaScript script that orchestrates many subagents at once` / `the orchestration itself` / `Script variables` / `Resumable in the same session` / `The keyword is an opt-in only in a prompt you type yourself` / `Workflow(<name>)` / `the project one runs` / `or the target file is a symlink` / `a global named args`）

- **★谁持有计划，决定中间结果放哪、能不能续跑**：官方给的五行对照——子代理＝Claude 逐回合派工，中间结果在**上下文窗口**；技能＝Claude 按提示执行，结果也在上下文；agent team＝lead 逐回合调度，结果在**共享任务列表**；工作流＝**脚本**决定下一步，中间结果在**脚本变量**，可**同会话恢复（resumable）**，规模到**每次数十到数百个代理**。判据：要「读得懂、可重跑、可续」的编排选工作流；只需几个代理、要 Claude 临场判断的仍用子代理/团队。**这纠正了旧认知（「单 orchestrator prompt + 模型推理识别可并行」）——工作流的计划在代码里，不在逐回合判断里。**
- **★`ultracode` 是「人类输入专用开关」**：提示里写 `ultracode`（或明说「用工作流」）才触发；`-p` 传入的提示、Agent SDK 未标记为人类输入的提示、定时任务提示、webhook / PR 评论转述**一律不触发**。要临时关掉：把词放**反引号**里（`ultracode`），或高亮后按退格 / `Alt+W`（macOS `Option+W`）；要永久关：`/config` 的 Ultracode keyword trigger。`/effort ultracode` 则对**本会话每个实质任务**都自动编排，且会跳过「大工作流」警告、并发子代理上限与 auto 模式首次审批。
- **★审批按权限模式分档，且 `-p` 不等于免审批**：auto＝仅首次（Yes 记入用户设置后续不再问，ultracode 开启时完全跳过）；Manual / accept edits＝**每次**都问，除非选「Yes, and don't ask again」；bypass＝不问直接跑；`claude -p` 与 Agent SDK＝不弹窗，但 `Workflow` 调用仍走权限评估（deny 规则、ask 规则、`dontAsk` 都生效）。要预先放行用规则 `Workflow`（全部）或 `Workflow(<name>)`（按名），或在 `PreToolUse` 钩子里返回 `allow`。
- **★保存与覆盖规则比「存哪」更关键**：`/workflows` 里选中运行按 `s` 保存，`Tab` 在**项目** `.claude/workflows/`（随仓库共享）与**个人** `~/.claude/workflows/`（跨项目）之间切换；**同名时项目版优先**；monorepo 写项目版会写到「工作目录到仓库根之间最近的已存在 `.claude/workflows/`」。符号链接会被拒绝写入：项目位置连 `.claude`、`.claude/workflows`、目标文件三层都查，个人位置只查目标文件本身（所以 dotfiles 管理的 `~/.claude` 仍可用）。工作流参数通过 `args` 全局读取，省略时为 `undefined`。
- **边界**：工作流脚本由 Claude 写、运行时在后台执行，会话保持可交互；但脚本里的分支与循环一旦写错，重跑仍是错的——保存前先看 `View raw script`（`Ctrl+G` 可开编辑器）。插件里分发的工作流按插件名命名空间（`/acme-tools:release-audit`）。
- **提升层**：工作流（编排选型与可重复性）/ 可复用 Skill（把一次性编排固化为命令）。
- **判非**：既有条目讲「数百并行代理的通用编排模式」与热更新 DSL，本条讲官方运行时的计划归属、触发面、审批档位与保存/覆盖规则，重叠 <50%（且纠正了计划归属）。
- **触发词**：dynamic workflow、ultracode、Workflow(<name>)、脚本变量、resumable、args、.claude/workflows。
## r1243B-2 · 被停的子代理不再自报完成，改由父收一条系统通知（来源：同上 `tools/subagents/operations` 3,539 词；逐串命中 `Stopped children never deliver their own completion` / `queues one system notice for the parent session` / `It does not start a turn`）

- **停止会切断自报链路**：被显式 Stop 取消的子代理**永远不再投递自己的完成结果**；系统改为向父会话队列里排**一条系统通知**，点名被取消的子代理和结束它们的 Stop 类型，但**不启动新回合**——父在下一回合才读到它。判据：父必须把“这条通知”当成子代理的终态凭据，读到后先去查它们的会话，再决定补做还是收尾。
- **“放行”不是“收摊”**：父回合正常完成、`sessions_yield`、或超时，都**不会**自动取消已接受的子代理——它们保持独立继续跑。判据：**交付前要显式对账**，别默认“父答完=子都停”。
- **对账靠 runId，不靠感觉**：派发时就把 `runId` / `childSessionKey` 记进任务台账；父收尾前按 runId 查一遍是否有被停未报的子代理，并检查它已经改动的文件或外部动作，再决定重派还是继续。判据：**“安静”不等于“完成”**，把静默当完成等于把没干的活记成干完了。
- **提升层**：工作流（收尾前的子代理对账）/ 可复用 Skill（Stop 通知的读取与对账写法）。

## r1251B-1 · 交接摘要即新会话提示词：脱敏、引用而非复制、附"建议技能"（来源：GitHub `mattpocock/skills`·`skills/in-progress/claude-handoff/SKILL.md`，2026-12-12 实拉 1,424 字符；逐串命中 `background agent`=0 / `becomes the prompt`=0 / `claude --bg`=0）

- **★ 同一份摘要背两个用途**：既是人读的交接文档，又是新 agent 的初始提示词。因为它**会变成提示词**，凡是不能进提示词的内容必须先删——API key、密码、个人身份信息一律脱敏。脱敏不是礼仪，是这份文件能不能被当 prompt 用的前提条件。
- **★ 不复制已有工件，只引用**：spec / plan / ADR / issue / commit / diff 一律按**路径或 URL** 引用，摘要只写"接得住"的部分（做到哪、卡在哪、下一步）。否则摘要与工件形成双源，工件一改摘要就撒谎。
- **★ 附"建议技能"节**：摘要里点名下一个 agent 该调用哪些 skill。交接不只是交状态，还要交**工具选择**——不给这一节，新会话得把"该用什么"重新判断一遍，前面省下的上下文又花回去。
- **★ 用文件传参，别用命令替换**：把摘要写成文件后把**文件路径**作为参数交给新会话/后台 agent；`-- "$(cat summary.md)"` 这种写法会让 shell 执行摘要正文里的反引号与 `$`，把文档当代码跑。
- **★ 命名可检索**：启动后台/接续会话时必给描述性名字（如"修登录 bug"），名字会出现在任务列表、会话选择器、终端标题；无名会话等于事后找不到。
- **★ 按下一段用途裁剪**：若调用方指定了"下一会话要干什么"，摘要就按那个用途裁剪，而不是把整段历史平铺。

**分工**：本条管"交接物怎么写、怎么递"，不重复 `wb-context-compressor` 的压缩比与折叠策略。**提升层**：工作流层（交接流程）+ 工具层（后台/子 agent 的启动参数与命名）。**触发词**：交接、handoff、新会话接续、后台 agent、跨会话继续。

## r1252B-2 · 跨 agent 的"发送权"不等于"读历史权"：allow 要双方命中、`send: []` 是拒绝、删 agent 只剪精确 id（来源：docs.openclaw.ai `gateway/config-tools/sessions-and-subagents.md` 13,330 字符，2026-12-12 r1252B 本轮实拉；逐串命中 `Both the requesting agent and the target agent must match an entry` / `Exact ids are case-sensitive; wildcard patterns are case-insensitive` / `It does not remove existing read access` / `send: []` / `an empty send is not allow-all` / `A match permits sessions_send even under self, tree, or agent visibility; it does not widen other tools` / `Deleting an agent prunes its exact ID from these lists; an emptied list remains [] (deny), and wildcard rules remain`）

- **★允许通信是"双向命中"，不是单边白名单**：请求方与目标方都必须命中 `allow` 条目，任一方不在名单即拒绝。→ 判据：**只给发起方开口子等于没设权限**——被调用的 agent 也有自己的入边策略；排查"发不出去"时两边都要看。
- **★精确 id 区分大小写、通配规则不区分**：`allow` 里的确切 agent id 大小写敏感，`*` 类模式大小写不敏感。→ 判据：**写错一个字母的精确 id 是"静默拒绝"**，不会报"未找到"；用通配省心，但要接受它连带放过大小写不同的同形 id。
- **★`send` 只授"请求-回复"，不授"读历史"**：给某 agent 配 `send: ["ops"]` 后它能向 `ops` 发一句并拿到这次回复，但**双方都没有对方历史访问权**；要让发送成立，`tools.sessions.visibility` 必须保持在 `all` 以下。→ 判据：**"能对话"和"能翻聊天记录"是两条不同的权限线**；把发送当读权限开放，是最常见的越权。
- **★空列表是"拒绝"，不是"全放"**：`send: []` 明确禁止该 agent 发起普通跨 agent 发送，即使 `visibility: "all"` 也不放行；省略 `send` 字段才继承全局策略。→ 判据：**空数组语义必须是 deny**——把它实现成"未配置=放行"会在收紧权限时反向外扩。
- **★删 agent 只修剪精确 id，通配规则保留**：删除某个 agent 会把它在名单里的**精确 id** 移除，删空后列表仍是 `[]`（拒绝），`*` 规则不动。→ 判据：**清退一个 agent 后要复查通配条目**，否则它被 `*` 继续放行；"列表变空"不等于"权限关闭"。
- 与既有条分工：既有条管 agent 间默认开启、用 `enabled/allow` 收紧；本条补**双向命中、大小写差异、发送与读取分离、空列表 deny 语义、删除后的通配残留**，重叠约 40%，独有增量 >55%。
- 提升层：工作流（多 agent 通信授权模型）/ 可复用 Skill（跨 agent 权限核对清单）。触发词：agentToAgent、allow 双向命中、send: []、发送权≠读历史、visibility all、通配残留、删 agent 修剪。

## r1254A-3 · 审计算力按“步骤”配额，不按总量摊；开跑前先交预算单并征得同意（来源：同上 README·`Which workflow finds what` 与 `Which setup to use` 两表；逐串命中 `one agent per unit (about 12 files each)` / `1 agent per 10 findings` / `7-9 agents` / `about 20 agents` / `about 1 + 10-25 agents` / `one agent per finding, up to 10` / `up to 3 agents` / `120-150 agents, 6-9 h` / `It asks before it starts agents`）

- **★配额挂在具体步骤上**：单元审查 1 agent / 约 12 个文件；二次复核 1 agent / 10 条发现；跨单元 7–9；生命周期约 20；入口点 1 + 10–25；变体搜索每条中危以上 1 个、上限 10；历史透镜 ≤3；六阶段 120–150、6–9 小时。总量是这些的和，不是先定总数再往下摊。→ 判据：**按步给额，才知道钱花在哪一步**；按总量摊，会把预算摊给不需要深挖的步骤。
- **★开跑前先交预算单**：步骤清单、agent 数、预计时长、预计成本，以及“要不要把公开包名发给漏洞库、要不要拉依赖源码”这类需授权动作，逐项等人点头。→ 判据：**委派前不报预算，等于让用户为未知账单签字**。
- **★高成本步骤要有触发条件**：二次单元 pass 只对“第一遍留下最多空白的那三分之一单元”（或全量）跑；两次全量审计只留给高风险代码；六阶段只在需要沙箱复现／覆盖账本／逐条独立核验时启用。→ 判据：**默认全档位 = 默认烧钱**；档位要由风险与缺口触发。
- **★复核成本随发现数线性给，不随代码量给**：发现越多，复核越按“每 10 条 1 个 agent”加人，否则复核会退化成批量盖章。→ 判据：**发现数与复核人力失衡时，`confirmed` 的含义会被稀释**。
- 与既有条分工：既有条管“该不该拆、拆给谁、怎么回报”；本条补**按步骤的算力配额、开跑前预算单、成本档位的触发条件**，重叠约 35%，独有增量 >60%。
- 提升层：工作流（委派预算）/ 工具（`--second-pass` 排名）/ 可复用 Skill（预算单模板）。触发词：agent per unit、per 10 findings、budget before agents、second unit pass、6-9 h、120-150 agents。

## r1263B-2 · 人工审批节点：首个回复即放行、按钮即分支、超时要有专用分支（来源：Dify 官方《The Human Input Node》`https://dify.ai/blog/the-human-input-node-bringing-human-judgment-into-automated-workflows`（10,777 字符，2026-12-12 r1263B 实拉；逐串命中 `the form closes as soon as the first response comes in, and the workflow picks back up` / `Each button maps to a branch` / `Web App` 与 `Email` 两种交付方式 / `Input fields can be pre-filled` / `You can set a wait duration so the workflow ends automatically if time runs out` / `configure a dedicated timeout branch`；全库 `首个回复` 1 命中、`超时分支` 14 命中但无"首答即闭"与"按钮即分支"两条））
- **★首答即闭**：表单在**第一个人回复到达时就关闭**、流程立即继续，不是收集全员意见。判据：多人审批要么串行排队，要么明确"谁先答谁定"；把"等所有人"当默认，流程会被沉默的人卡死。
- **★按钮就是分支**：决策按钮的数量和文案由你定，**每个按钮映射一条分支**；按钮旁输入框的内容随分支作为变量流向下游（如"重新生成"把修改意见直接喂给下一个 LLM）。
- **★交付方式决定"决策者是不是本人"**：Web App 在前台当场答复，适合自己盖章（发布前审稿）；Email 发给别人，适合操作者与决策者分离（敏感数据要主管签字）；可自定义主题正文并加工作区成员或外部地址。
- **★表单可预填上游草稿**：内容区支持 Markdown 并可引用上游变量，输入框能预填 LLM 草稿让人就地改；留空则由人从零写。判据：预填把"审"变成"改"，比空白表单省一轮返工。
- **★超时两选一**：要么设等待时长到点自动结束流程，要么配**专用超时分支**（发提醒、转派他人）。判据：超时无人处理必须落到一个明确结局，不能悬空。
- **★（r1398B）超时的默认结局是"流程直接结束"，不是报错也不是挂起**：`The default is 3 days` / `If no timeout branch is connected, the workflow ends`。→ 判据：人工门不接超时分支＝**没人答就当成功走完**，看起来一切正常；审批类节点必须显式接 timeout 分支并落一条"超时未决"记录。
- **★（r1398B）通道受启动方式与分发范围限制**：`Webapp ... Not available in workflows started by a Trigger`；Email 是 `Anyone with the link can respond, no Dify account required`。→ 判据：**邮件审批的授权面＝链接转发范围**，不能当"仅收件人可见"；定时/触发器启动的流只能用邮件通道。
- **★（r1398B）校验发生在提交前，且渲染文本不是数据本体**：只有 Paragraph 可选，`Select, Single File, and File List are mandatory`、`action buttons stay disabled until all mandatory fields are filled`；回填后整表以 `__rendered_content` 进下游，文件字段只渲染 `[file]` / `[N files]` 占位。→ 判据：要文件本体必须另行引用文件变量，从渲染文本里取只能拿到占位符。
- **★提升层**：工作流（人机分工与审批分支设计）／可复用 Skill（审批表单四要素：交付方式·按钮分支·预填·超时）。触发词：Human Input、first response、button maps to a branch、Web App vs Email、pre-filled、timeout branch

## r1269B-1 · 通知≠已读、入队≠取走：唤醒只算“去看一眼”，回执只在取件时写（来源：GitHub `avivsinai/agent-message-queue`·`README.md`，SHA `37603e61c42636c8263f135ec9e7a3b2e3d39a26`，2026-12-12 r1269B 经 GitHub contents API 实拉；逐串命中 `Receipts distinguish a queued message from one the recipient drained` / `A wake notification asks an agent to check its inbox; it is not evidence that the agent read or completed the request` / `Messages that arrive before a recipient's wake starts remain unread but do not trigger that new wake` / `drain` 把消息移出 new 收件箱并写回执）

- **★三态要分开记，不许合成一个“已发/已读”**：① 入队（queued，只证明到了对方信箱）；② 取走（drained，对方执行了 `drain`，才写回执）；③ 完成（reply / 结果文件存在）。任缺一档，都**不能**对外说“交办成功”。→ 判据：**回执证明的是“被取走”，不是“已完成”**；把 drain 当完成，等于把收发室签收当成交付验收。
- **★唤醒通知不是证据**：让 agent“去查信箱”的提醒，只说明有人敲门；它既不代表读过，也不代表在做，更不代表做完。→ 判据：**派发台账里要另存“对方自报的产物”**（回复 id、commit、文件路径），不能拿“已唤醒”结案。
- **★唤醒只对“活着的会话”生效**：在对方唤醒进程启动前到达的消息会留在 unread，且**不会补触发**新的唤醒；只能靠对方下次 `list --new` / `drain` 自取。→ 判据：**先起收件方，再发第一封**；否则消息静默滞留，双方都以为对方知道。
- **★同一份“已完成”要有可核对凭据**：线程回复必须带原消息 id（在同一条 thread 里回），跨会话/跨项目时用显式 thread 归属，避免“回了但接不上原任务”。→ 判据：**没有 thread id 的回复无法归并到任务台账**。
- 与既有条分工：`r1243B-2` 管“被停的子代理不再自报完成”；本条管**正常路径下的通知/取件/完成三态与回执语义**，重叠约 30%，独有增量 >65%。
- **提升层**：工作流（多 agent 交办台账口径）/ 可复用 Skill（三态回执字段：queued_at、drained_at、result_ref）。
- **触发词**：queued vs drained、wake is not evidence、unread backlog、thread id、回执三态、先起收件方。

## r1272A-2 · 人接管时动作要“拒绝”而不是“排队”：接管三事件与交还后重观察（来源：GitHub `CopilotKit/OpenBot`·`README.md`，SHA `74f08c649b4b2023f010d906c2b8d910c7310316`，2026-12-12 r1272A 实拉；逐串命中 `Control is handed over in the same panel and recorded as` / `computer.help_requested` / `computer.control_taken` / `computer.control_released` / `While a person is driving, Bot actions are refused rather than queued`；全库 `control_taken` 0、`refuse rather than queue` 0、`过时动作` 0）

- **★接管是三事件，不是一事件**：原文按 `computer.help_requested` → `computer.control_taken` → `computer.control_released` 三个事件记录。→ 判据：只写“已接管”不写“已交还”，系统会永远以为人还在开，后续调度与审计都错；三事件齐全才算一次完整接管。
- **★人在开的时候，代理动作要“拒绝”不要“排队”**：原文「While a person is driving, Bot actions are refused rather than queued」。→ 判据：**排队会把一串基于旧画面状态的动作攒着，等人放手后集中执行**——那正是最危险的一段（人以为自己在操作，机器却在补跑过时动作）；拒绝则强迫代理重新观察再决策。凡是“人机同屏”的流程，都要明确写“接管期间新动作的处置=拒绝并留痕”。
- **★交还后必须重新取状态**：接管期间屏幕、登录态、页面位置都可能变了，放回控制权后第一件事是**重新观察**（截图/读页面），不能沿用接管前的上下文继续下一步。
- **与既有条分工**：`r1243B-2` 管“被停的子代理不再自报完成”，`r1269B-1` 管“通知/取件/完成三态”；本条管**人机同屏接管的动作语义（拒绝而非排队）与三事件**，重叠约 30%，独有增量 >65%。
- **提升层**：工作流（人机接管协议）／可复用 Skill（三事件字段 + 接管期动作处置策略）。
- **触发词**：help_requested、control_taken、control_released、refused rather than queued、接管、登录墙、2FA、stale action、交还后重观察。

## r1274B-2 · 子代理路由是“一整条”，改任何一项都要整条应用；半旧路由比不配更糟（来源：GitHub `NousResearch/hermes-agent`·`README.md`，SHA `0bb5282dcf5b0daa162a5d843782eb39e5da0499`，2026-12-12 r1274B 经 GitHub contents API 实拉；逐串命中 `Spawn isolated subagents for parallel workstreams` / `choose their provider, model, and limits under Settings → Model → Subagents, then Apply the complete route`；全库 `Apply the complete` 0、`完整路由` 2、`逐字段应用` 0）

- **★路由是复合对象，不是三个独立开关**：`provider, model, and limits` 一起构成一条 route，`then Apply the complete route`。→ 判据：**改一项也要整条提交**；只改 provider 没应用，子代理仍跑在旧 model+旧 limits 上，排查时两边配置都对不上。
- **★子代理必须“隔离”**：`Spawn isolated subagents for parallel workstreams`——隔离的不只是对话，还有工作目录与工具面；否则并行写同一份文件，冲突比省下的时间贵。
- **★配置生效点要写在派活说明里**：派活时明确“用哪条路由、什么限额”，而不是让子代理自己发现；**限额（limits）是成本闸，不是可选装饰**。
- **★回退路径**：路由变更后先跑一个小任务验证（模型确实换了、限额确实生效），再放并行批量——**验证成本远低于一批跑错模型**。
- **与既有条分工**：`wb-subagent-delegation` 已有派活拓扑、回执三态、接管即拒；本条管**路由为复合对象、整条应用、隔离与限额**，重叠约 25%，独有增量 >70%。
- **提升层**：工具（子代理路由）／工作流（派活前整条应用+小任务验证）／可复用 Skill（派活说明三要素：路由、限额、隔离范围）。
- **触发词**：Apply the complete route、provider/model/limits 一条路由、半旧路由、isolated subagents、limits 是成本闸。


## r1276A-2 · 事件驱动派活：图一变就唤醒、多数唤醒派 0 个即收工、todolist 跨唤醒保留、worker 可互查轨迹（来源：GitHub `BaaRai/ARTEX`·`README.md`，SHA `24d499c575526e23939e5c47afabca907a2bebb1`，2026-12-12 r1276A 经 GitHub contents API 实拉；逐串命中 `any graph change wakes the planner` / `most wake-ups dispatch 0 (no new direction means done)` / `todolist retained per task across wake-ups` / `dispatches the next step only when its prerequisites are satisfied by facts` / `search each other's execution traces` / `each worker remains confined to the intent it claimed`）
- **触发源是状态变更，不是轮询**：`any graph change wakes the planner`，planner 醒来先读局面（图概览 + 覆盖/范围），再决定派 0..N 个 intent。
- **「派 0 个」是正常收工信号**：`most wake-ups dispatch 0 (no new direction means done)`——把「没新方向」当成完成判据，而不是继续试探；避免为了显得在干活而空转。
- **待办链跨唤醒保留，按前置事实放行**：`todolist retained per task across wake-ups`，下一步只在 `prerequisites are satisfied by facts` 时派；链条写一次，不必每轮重述。
- **子代理只认自己的 intent，但可检索彼此轨迹**：`each worker remains confined to the intent it claimed`，同时允许 `search each other's execution traces`——没升格成事实的报错片段、隐藏参数仍可复用；边界是「不改别人领的活，只读别人的现场」。
- **提升层**：工作流（派活循环）/ 可复用 Skill（唤醒—判方向—派 0/派 N—回写的固定回路）。
- **触发词**：事件驱动唤醒、dispatch 0、无新方向即完成、跨唤醒 todolist、前置事实放行、worker 互查轨迹。


## r1276C-1 · 原子取件 + 执行锁 + 「仅提及不算派活」：并发派活的三条硬规则（来源：GitHub `paperclipai/paperclip`·`README.md`，SHA `0bfdad1a5c6be0b1625860c7525beb04bed99f7e`，2026-12-12 r1276C 经 GitHub contents API 实拉；逐串命中 `Atomic task checkout.` / `A single assignee and execution locks prevent competing runs from claiming the same task.` / `first-class blocker dependencies` / `A mention alone does not assign work or wake another agent.` / `Agents wake for assigned work, follow-up messages, or configured schedules.`）
- **取件必须原子**：一个任务同时只有一个承担者，靠 `execution locks` 让并发的两个 run 不会都认为自己领到了活——「先到先领」要靠锁，不靠约定。
- **「提到」不等于「派活」**：`A mention alone does not assign work or wake another agent.` 只有在任务被正式指派、或有明确的跟进消息、或到点触发时才唤醒；聊天里 @ 一下不产生工作。
- **阻塞依赖是一等公民**：`first-class blocker dependencies`——任务能显式声明「等谁」，而不是让子代理靠上下文猜顺序。
- **落地**：并行派活前写三行——谁唯一持有、锁在哪个粒度（任务/文件/目录）、哪些任务被谁阻塞；命名规范：`owner`、`lock: <scope>`、`blocked_by: <id>`；群聊/评论里出现「帮忙看下」一律不自动开工，等显式指派。
- **提升层**：工作流（并发派活）/ 可复用 Skill（派活三行）。
- **触发词**：atomic checkout、execution lock、唯一承担者、mention 不算派活、blocker 依赖、显式指派。

## r1280C-3 · 跨会话协调不做共享内存：类型化事件 + 每目标游标 + 一次合并通知，事件只带摘要不带正文（来源：OpenClaw 官方《Session state awareness》`https://docs.openclaw.ai/concepts/session-state`，264,959 字符清洗正文，2026-12-13 r1280C 实拉；逐串命中 `Each session builds assumptions about the others. Those assumptions go stale the moment another actor intervenes` / `It tells the affected session once. It then gives that session a cheap way to catch up before acting` / `hold per-target cursors and receive one coalesced stale-state notice` / `Events carry metadata and a one-line summary - never message content` / `the parent's cursor is seeded automatically at the child's spawn version. Parents never subscribe manually` / `is simply the highest sequence number in its log, tracked in a durable per-session head that survives pruning` / `Raw keys such as ... are ambiguous across agents ... proactive watches are refused`）

- **★陈旧不是"忘了同步"，是"别人插手了"**：原文前提是**多个会话常同时在解同一个问题**（主管派子会话、人直接跳进 worker、两个 agent 在群里协作），"每个会话都会对别人建立假设，**任何一个参与者一动手，这些假设立刻过期**"。→ 判据：多 Agent 干活时不要靠"共享一个上下文"来保持一致；要假设**你的上下文随时已过期**，动作前先问"我这块的状态还是我以为的那样吗"。
- **★通知一次、合并、只给摘要**：机制是**按目标维护游标（per-target cursors），收到的是"一次合并的陈旧通知"**；事件写进共享状态库时**只带元数据和一行摘要，绝不带消息正文**。→ 判据：**通知的作用是"叫你去补读"，不是"把别人的内容推给你"**——正文灌进来会胀上下文、混淆归属，还会把别人的隐私与错误假设带进你的决策；正确姿势是收到"某会话在 X 处变了"后，自己按需去读那一段。
- **★游标是日志里的最高序号，要能扛剪枝**：游标就是**它那份日志里的最大 sequence number**，由**每会话一个持久化 head** 记录，`survives pruning`。→ 判据：别把"读到哪了"存在内存或临时文件里；日志会被裁剪，**只有独立持久化的序号能跨重启续读**。
- **★父会话的游标自动播种在子会话 spawn 版本上，不用手工订阅**：原文 `the parent's cursor is seeded automatically at the child's spawn version. Parents never subscribe manually`；反过来，**裸 session key 跨 agent 有歧义，主动监听直接被拒**（`proactive watches are refused`），必须用 agent 限定的 key。→ 判据：**订阅关系应在"派生的那一刻"由系统建立**，靠人记着手动 watch 一定会漏；标识必须带 agent 作用域，否则同名会话会串。
- **与既有条分工**：`r1085B` 管跨会话状态**重绑**（接管时清派生残留）、`r1276C-1` 管原子取件与锁；本条管**"状态变了怎么知道"的检测与通知协议**，重叠约 25%。
- **提升层**：工作流（多会话协作协议）／可复用 Skill（陈旧检测三件：事件日志、目标游标、合并通知）。
- **触发词**：session state awareness、assumptions go stale、per-target cursors、coalesced notice、one-line summary、never message content、cursor seeded at spawn、durable head、agent-qualified key。

## r1283B-2 · 多 agent 通信值不值：同预算三臂对照 + pass@n 差值 + 只许转证据不许转推荐（来源：Hugging Face Blog `https://huggingface.co/blog/training-swarms-part-2`《Swarms, Solos, Messageboards, and Artifactory: When does it help to let a swarm talk?》，2026-12-11 发布，2026-12-13 r1283B 实拉 20,265 字符；逐串命中 `At the same generation budget, does sharing lead to better answers?` / `compare the team with independent agents at the same token budget` / `Swarm accuracy minus pass@n at the matched budget` / `beats the vote from as many independent attempts as its tokens would buy` / `all scored at or below the token-matched vote for Qwen3.5-9B` / `host rejects the post` / `31 percentage points above independent pass@n, while spending the equivalent of 6.2 independent attempts. The ordinary board spent 8.6` / `longest chain of dependent work`；全库 `pass@` 11 处、`majority vote` 3 处、`黑板` 4 处）

- **★三臂同预算，缺一臂结论无效**：① serial solo——把整份 token 预算给一个解算者；② 独立 n 份、各 1/n 预算，多数票定胜负，**平票规则事先写死**；③ 团队同样总预算，其中一部分花在写消息/读消息上。→ 判据：任何「多 agent 更好」的说法，必须同时给出这三条曲线；只报团队分、不提 token 匹配的对照，等于把「多花算力」记成「协作收益」。
- **★指标是 margin，不是准确率**：`Swarm accuracy minus pass@n at the matched budget`——pass@n 回答「正确解是否本来就存在于这些独立尝试里」（n = 这批 token 本可买到的独立尝试数），margin 回答「团队是否超过了『用答案键去挑』这一上限」；另设 select@n（再调一个模型从 n 个答案里挑）作未来基线。→ 判据：汇报协作收益先算 n、再算 maj@n 与 pass@n，最后才看团队分；margin ≤ 0 就是纯烧 token。
- **★通信只在「信息真的分散」时值钱**：六基准上「agents all saw the same information」时，debate、共享黑板、协调者 agent「all scored at or below the token-matched vote」；而 DocSweep 里「facts needed for an answer were spread across more documents than one agent could read within its limit」，分工读不同文档再合并，超过 pass@n。→ 判据：开通信前先问一句「每条信息是不是只有一部分 agent 能看到」；答案是「大家都能看到」就别开会话，直接并行采样投票更省。
- **★协议要强制「只贴证据、不许贴推荐」**：普通互发消息的黑板拿到 +8.6 等价尝试的水平；明确告知「事实是分散的，请各自转发自己的证据」后达到 `31 percentage points above independent pass@n, while spending the equivalent of 6.2 independent attempts`；关键机制是 host 端软件闸：「If it adds its recommendation, the host rejects the post」。这挡住了共识跟随——三个 agent 各自独立选了同一个诱饵，连掌握全部事实的 agent 也跟着错。→ 判据：共享板写成「证据行 + 出处」的结构化槽位，由宿主校验；建议/结论只留在各自私有推理里，不进别人的上下文。
- **★延迟按最长依赖链算，与质量同表报**：按 token 数与工具耗时重放，只统计「longest chain of dependent work」（含最终选择步）；实测 Solo 约 5 分钟低分、Serial solo 约 32 分钟、组织约 10 分钟拿到同分。→ 判据：并行不等于更快，协调时间要计入关键路径；报「同分需要多久」比报「峰值多少 agent」有用。
- **与既有条分工**：`r1085B` 管跨会话状态重绑、`r1276C-1` 管原子取件与锁、`r1226` 系管派单契约；本条只管**「要不要让它们说话」的成本-收益判定与消息板约束**，重叠约 25%。全库 `pass@` 仅 11 处且无「同预算三臂」写法。
- **提升层**：工作流（多 agent 是否开通信的决策流程）／可复用 Skill（三臂对照模板 + 证据槽位消息板）。触发词：swarm talk、token-matched vote、maj@n、pass@n、margin、select@n、evidence-only board、host rejects the post、longest chain of dependent work。
## r1285A-1 · 多 Agent 互聊要按「配对」限流：双向计同一对、预算覆盖全部话题、配置按最窄层生效（来源：OpenClaw `channels/bot-loop-protection` 正文 35,540 字符，2026-12-13 r1285A 实拉；逐串命中 `Core tracks the participant pair in both directions` / `A to B and B to A count as the same pair` / `One budget covers every topic of a forum chat` / `maxEventsPerWindow 20` / `cooldownSeconds 60`；全库 `botLoopProtection`/`滑动窗口` 0 命中）

- **★限流单元是「一对身份」，不是单条消息或单个 bot**：core 把 `A to B` 与 `B to A` 记同一对，超过窗口预算后整对进入冷却。→ 判据：**只按发送者计数会让两个 Agent 各算各的、永远不触发**；必须按 pair key 聚合。
- **★默认 20 条 / 60 秒窗口 / 60 秒冷却，慢速往返不误伤**：滑动窗口而非累计计数，低于预算的正常对话继续跑通。→ 判据：**用窗口不用总额**；否则长跑会话迟早撞上限。
- **★一对的预算跨话题共用**：`One budget covers every topic`，换话题不能重置，冷却也压住该对在其它话题的回合。→ 判据：**按会话维度拆分计数就是给绕行开门**；计数键要比"话题"更粗。
- **★覆盖配置按最窄层生效**：`room/space > account > channel > defaults > 内置`，逐键覆盖，飞书只用共享默认。→ 判据：**调阈值先确认哪一层在生效**，改 defaults 可能被某房间配置盖掉。
- **★只拦 bot 写的消息，且丢的回合要留日志**：人类消息、单 bot、自身消息过滤与预算内的回复都不受影响；每条被丢的回合写一行日志。→ 判据：**静默丢弃最难查**，限流必须可观测。
- **与 `wb-ponytail` r1251A-1 分工**：那条管单 Agent 死循环的出口枚举（doom_loop、max_iterations）；本条管**两个 Agent 之间的往返限流与配置层级**，重叠约 30%，独有增量 >65%。→ **提升层**：工作流（多 Agent 互聊治理）／可复用 Skill（pair-key 限流参数模板）。触发词：bot loop protection、participant pair、maxEventsPerWindow、sliding window、cooldown、最窄层优先。

## r1287C-2 · （全文已下沉 references/knowledge-base.md 同名小节，r1452 正文预算下沉）
## r1291A-3 · 给 Agent 的是"工作流"而不是系统凭据：写权限留在墙的另一侧（来源：n8n `changelog/readme.md` §Build agents you set up once and use anywhere（2.40，2026-09-21 发布），88,820 字符，2026-12-13 r1291A 实拉；逐串命中 `the workflow runs the way you built it, with its own credentials` / `without ever holding write access to the CRM` / `Calls to workflow tools and sub-agents don't count separately` / `Edit a draft while your team keeps using the published version`；全库 `without ever holding write access` 0 / `don't count separately` 0）

- **★能力边界靠"工作流"这道墙，不靠提示词求它别乱写**：`An agent can use any workflow as a tool: the agent decides when the workflow runs, and the workflow runs the way you built it, with its own credentials`——原文的例子是 agent 通过工作流往 CRM 写备注，**自己从不持有 CRM 的写权限**。→ 判据：要给 agent 一个写能力，就把"写"封进参数受控的工作流，让它只能决定"何时调用"；直接把凭据发给 agent = 把整个系统的写面交出去。
- **★预算单元是"一次 agent 轮次"，不是"一次工具调用"**：`One turn with an agent counts as one execution. Calls to workflow tools and sub-agents don't count separately.` → 判据：估多 agent 成本按轮次算；但也意味着"一轮里塞二十次工具"在账面看不出代价，**轮内上限要另设**，否则预算监控形同虚设。
- **★草稿与已发布并存，发布即全端替换**：`Edit a draft while your team keeps using the published version`；发布后"每个接它的地方都拿到更新"。→ 判据：改生产 agent 先要"草稿态"，否则每次改配置都在赌线上；同时要知道"发布"是一次全量替换，不是灰度——想灰度得自己造两套。
- **★敏感工具按"工具"逐个上审批，并按会话留痕**：`Mark sensitive tools to require approval before the agent runs them, and review each session's tool calls, inputs, and outputs`。→ 判据：审批粒度落在工具上而非整个 agent；否则一个 agent 里只要挂了一个写工具，整轮都得人盯着。
- **与 `r1290C-2`（工具级人批闸门）、`r1285A-1`（互聊限流）、`r1291A-1`（放行作用域）分工**：那三条管"闸门放哪、谁在聊、授权记什么键"；本条管**凭据放在墙的哪一侧**，重叠约 30%、独有增量 >65%。
- **提升层**：工具（能力封装边界）／工作流（草稿-发布流程）／可复用 Skill（"工作流即工具"封装模板：参数白名单 + 自带凭据 + 工具级审批）。触发词：workflow as a tool、with its own credentials、never holding write access、one turn one execution、draft vs published、tool-level approval。

## r1293C-2 · 多代理实现成套：票是任务图不是步骤表、一个票一个新上下文、只递指针不递正文（来源：GitHub `mattpocock/skills`·`skills/engineering/implement-spec/SKILL.md`（SHA df8aaa39），2026-12-13 r1293C 经 GitHub contents API 实拉；逐串命中 `The tickets are not a list of steps. They are a task graph with blocking relationships` / `Delegate all hands-on work, including debugging, to subagents, each started with a fresh context window` / `confirm its worktree is based on the integration branch before starting, and resets onto it if not` / `merges the integration branch tip into its own branch before reporting done`；全库 `The tickets are not a list of steps` 0 / `confirms its worktree is based on the integration branch` 0）

- **★票是任务图，不是步骤表**：票之间有阻塞关系，所以任何时刻都存在一个**可立即拿的 frontier**；编排者的工作是"推 frontier"，不是"按顺序派活"。→ 判据：**能画出阻塞边，才谈得上并发**；排成一条线的"步骤",并发度永远是 1。
- **★所有动手活（含调试）都交给子代理，且每个都开新上下文窗口**：主代理只留"读规格、看图、推 frontier"这点上下文预算。→ 判据：**主子代理共享上下文＝两边都变笨**；把探索、写码、调错都塞给主代理，它会先耗尽自己。
- **★通信只递指针，不递正文**：指向 spec、票、研究笔记、前序 commit；**不复述指针已经能拿到的东西**。→ 判据：**每复述一次就多一份会过期的副本**；副本一多，谁也不知道哪份是真的。
- **★每个实现子代理：自己的 worktree、自己的分支，开工先验"基于集成分支"**：不是就 **reset 上去**；完工前**把集成分支的最新提交合并进自己的分支**再报告完成。→ 判据：**"基于哪条分支"要在开工时校验、在交付时再对齐一次**，两头对齐才不会有隐藏的落后。
- **★合并单独交给 merger 子代理；frontier 一变就再起实现代理**：完成后由 merger 合并进集成分支；合并改变了可用票集合，就顺势多开几个实现代理，把并发拉满。→ 判据：**合并是独立职责**，让实现者自己合自己，会让"合不进去"变成每个人的私事。
- **★收尾分两段：先在一个全新实现代理里统一修完评审意见，再按 tracker 的习惯关票**：全票完成后在集成分支跑 code-review，**所有问题交给一个全新的实现代理一次修完**；draft PR **要等第一次合并之后才开**（分支还没有领先提交时开不出来）。→ 判据：**评审问题集中修一次**，比每条意见派一个代理更省也更容易一致。
- **★探索结果要落盘到仓外共享目录**：探索子代理必须**有权写文件**，把 markdown 笔记存到**仓库之外、后续所有子代理都能访问**的目录，好让实现代理专心实现。→ 判据：**探索的产出是"可被引用的文件"而不是"一段被转述的话"**。
- **★别忘清理 worktree**：全部结束后清掉实现代理的 worktree。→ 判据：**并发留下的工作树是最容易堆积的垃圾**。
- **与 `wb-subagent-delegation` 既有「子代理要独立上下文/上下文指针」条分工**：那些是原则；本条给的是**整套可运行的编排脚本**（worktree/branch 校验、merger 角色、frontier 驱动、收尾两段），重叠约 25%、独有增量 >65%。
- **提升层**：工作流（多代理实现流水线）／可复用 Skill（编排清单：任务图 → 一票一代理 → 指针通信 → 两头对齐 → merger → 集中修评审 → 清理）／工具（worktree、draft PR 时机）。触发词：implement-spec、task graph、frontier、worktree、merger subagent、integration branch、context pointers、draft PR。

## r1303C-1 · Run 只做收件箱、Task 走六态、完成权归 dispatch：重派后链接指向“当前 dispatch”（来源：Orca 官方文档《Orchestration》`https://orca.dev/docs/cli/orchestration`（4,454 字符），2026-12-13 r1303C 经 web_fetch 实拉；逐串命中 `Run — durable namespace and home inbox. Never schedules or places workers` / `Task — a work item with a spec, dependencies, and status: pending, ready, dispatched, completed, failed, or blocked` / `Dispatch — one attempt of a task on a terminal; lifecycle authority for worker_done` / `Completion authority comes from the active dispatch context. Worker completion messages should include both taskId and dispatchId` / `Clicking one asks the Orca runtime for the task's current dispatch` / `Group addresses: @all, @idle, @claude, @codex, @opencode, @gemini, @droid, @grok, @cursor, @worktree:<id> — never for worker_done`）
- **★三层职责分开**：Run 只是持久命名空间 + 收件箱，**从不调度**；Task 是带前置依赖的工作项，六态 `pending/ready/dispatched/completed/failed/blocked`；Dispatch 才是“某一次尝试”，也是 `worker_done` 的生命周期权威。
- **★完成凭据必须带双 id**：回报要同时写 `taskId` + `dispatchId`；只报任务 id，父分不清是第几次尝试报的，重派后会把旧尝试的“完成”记到新尝试上。
- **★台账里的任务链接要解析到“当前 dispatch”**，不是历史那一次；`worker_done` 不许发组地址（`@all`/`@worktree:<id>` 等），否则完成信号会被广播成“全队都完成了”。
- **与既有条分工**：`r1269B-1` 管通知/取件/完成三态，`r1243B-2` 管被停子代理不自报；本条补**命名空间与调度分离、六态机、完成权威归属与双 id 凭据**，重叠约 40%、独有增量 >55%。→ **提升层**：工作流（多 agent 台账）／可复用 Skill（派发记录字段）。

## r1303C-2 · failed 只表示“没干完”，干完但结果差记 succeeded 并把问题列全（来源：同上《Orchestration》；逐串命中 `worker_done` 必带 `--outcome succeeded|failed` / `failed means only that the worker could not finish (e.g. no access to the repo)` / `Finished work is succeeded even when results are bad (e.g. tests found bugs); list the problems in the body`）
- **★两词各有边界**：`failed` = 子代理**没能完事**（拿不到仓库、没权限、环境缺件）；`succeeded` = **事干完了**，哪怕结论难看（测试抓出一堆 bug）。
- **★结果差不是失败**：把“查出问题”标成 failed，会让父按“没干完”重派一遍，白烧一轮；正确做法是 `succeeded` + body 里把发现的问题逐条列全。
- **与既有 `PASS/ISSUES/BLOCKED` 报告契约分工**：那条管三选一的措辞，本条管**终态与措辞的错配**（结论差 ≠ 执行失败），重叠约 30%。→ **提升层**：工作流（回报语义）。

## r1303C-3 · 收摊分三档 release / keep-open / close，release_pending 不许用宽口径关闭兜底（来源：同上《Orchestration》；逐串命中 `worker-release` `archives inspectable output, then closes only that coordinator-owned agent terminal` / `Do not substitute a broad terminal close when release returns release_pending or release_unknown; follow the receipt's recovery action` / `--retry-of reuses the failed worker's workspace unless --worktree is passed` / `Workers can start helper workers up to the Nested worker depth in Settings. The default is 4` / `Stopping a worker also stops its helpers`）
- **★三种收摊各有用途**：`release` = 归档可查输出后**只关这个协调者拥有的终端**；`keep-open` = 留活口等后续；`worker-read` 在 release 之后仍能读，不必为了回看输出把终端一直挂着。
- **★失败回执不许“一把关掉”**：`release` 返回 `release_pending` / `release_unknown` 时，按回执给的恢复动作处理；用 `terminal close` 兜底会把别人的终端一起关掉。
- **★重派默认复用原工作区，嵌套有上限**：`--retry-of` 沿用失败那次的工作区（除非显式 `--worktree`）；helper 层数默认 4，停 worker 连带停 helper——派活前先想清要几层。
- **与既有条分工**：既有多 agent 条目管并行形状与完成谓词；本条管**收摊语义、失败回执、重派复用与嵌套上限**，重叠约 25%。→ **提升层**：工具（终端释放语义）／工作流（重派与层级预算）。

## r1303C-4 · 权限提示只有人能批，拒绝必须给替代路径；只有报告/提问/停止才唤醒父（来源：同上《Orchestration》；逐串命中 `When a worker stops at a permission prompt, the escalation names the prompt. Only a person can allow it` / `deny it with a reason and the worker carries on another way` / `After starting workers, end your turn. Orca wakes the coordinator when a worker reports, asks, or stops` / `For routine progress without a message or wake, an active worker can use orca orchestration task-update --id <taskId> --note "..." (up to 500 characters)`）
- **★授权不代理**：卡在权限提示时，把提示原文升级给人；不代批、不猜“应该允许”。要它换路走，就 `deny` 并**写明替代做法**，子代理才能继续。
- **★唤醒只对三种事件发生**：报告、提问、停止；常规进度用 `note`（≤500 字符）记账，**不唤醒**父。父派完就结束回合，等被叫醒——不轮询、不空转。
- **与既有条分工**：`r1269B-1` 管唤醒≠已读；本条补**权限升级的人机边界与“note 不唤醒 / 三事件才唤醒”**，重叠约 35%。→ **提升层**：工作流（人机审批边界）／模型（空闲不轮询，省上下文）。

## r1306A-1 · 有界工人的交付边界：一任务一交付，交付即回执，不自我复核（来源：affaan-m/ECC `docs/LANE-RULES.md` SHA `5b765d38105d282d9bff6a646b2e9128d088a42e`，2026-12-14 r1306A 经 GitHub 工具实拉全文；逐串命中 `One task, one branch, one PR or one receipt, then stop` / `Real work only: edit code, run the tests, commit, push, open the PR` / `No receipts about receipts, no independent review of your own output, no hashing manifests, no ledgers, no acceptance JSONs, no skill self-patching` / `Your final message is the receipt (under 300 words: what changed, PR link, test command and result, what is blocked and on whom)`）
- **★一任务一交付后即停**：一个任务、一个分支、一个 PR 或一份回执，做完就停。回执不是新任务，不许再开"关于回执的回执"。
- **★交付的定义是真实动作**：改代码、跑测试、提交、推、开 PR 才算做过；哈希清单、账本、验收 JSON、给技能自我打补丁，都算过程噪音，不算交付。
- **★不许自审自己的输出**：自己产物由自己"独立复核"等于没复核——复核要么换席位，要么交给验收方，别在同一份回执里既当选手又当裁判。
- **★回执硬上限 300 字四字段**：改了什么／PR 链接／测试命令与结果／卡在谁。超了就说明过程没收敛，先砍叙述不要砍证据。
- **与既有条分工**：既有条管"何时并行、并行形状、完成谓词、收摊语义"；本条管**单个工人做完之后的交付边界与回执格式**，重叠约 30%。→ **提升层**：工作流（交付边界）／模型（少产出过程叙述）。

## r1306A-2 · 阻塞即停并点名，越权动作白名单默认关闭（来源：同上 `docs/LANE-RULES.md`；逐串命中 `If blocked (missing credential, approval needed, conflicting work), stop and say exactly what is needed. Do not wait, poll, or sleep` / `Never merge to main, never publish to npm, never deploy, never send email or messages, never change Hermes profiles or launchd on the mini unless the brief says so explicitly` / `Time box: finish in one pass. Do not spawn subagents` / `Commits: plain messages, no Co-Authored-By or generated-with trailers, no em dashes anywhere` / `Worktrees and caches go under ... never on the mini root disk`）
- **★阻塞就停，只报不熬**：缺凭据、等审批、撞上别人的改动——立刻停，点名"缺什么、卡在谁"，不等待、不轮询、不 sleep 硬耗；等待是父层的事，不是工人自己烧上下文的事。
- **★越权面默认全关，要开得写在简报里**：合主干、发布、部署、发邮件/消息、改 profile 与守护进程，一律默认禁止；简报没写就是没授权，不靠"顺手"。
- **★时间盒一趟做完，工人不再派工人**：默认一层做完；要多层得在派活时写明层数（呼应嵌套上限），否则回执容易被无限递归的过程吞掉。
- **★落盘位置要前置指定**：临时工作树/缓存写在指定盘位，不许落在系统根盘；提交信息朴素，不加生成水印。
- **与既有条分工**：`r1303C-4` 管"权限提示只有人能批、三事件才唤醒"；本条管**阻塞语义、越权白名单、时间盒与落盘位**，重叠约 25%。→ **提升层**：工作流（失败语义）／工具（副作用白名单）。

## r1310C-1 · 子代理的工具面默认是"全部"，不是"没有"：省略即继承、通配三档、权限按"代理名 × 命令前缀"交叉收紧（来源：GitHub `google-gemini/gemini-cli`·`docs/core/subagents.md`，SHA `e8dbc4251442995965c8fe1b5364ea295023e57c`，2026-12-14 r1310C 经 GitHub MCP 实拉；逐串命中 `If omitted, it inherits all tools from the parent session` / `` `*` (all tools), `mcp_*` (all MCP tools), `mcp_server_*` `` / `add the subagent property to the [[rules]] block` / `commandPrefix = "git push"` / `Subagent tool isolation moves ... away from a single global tool registry`）

- **★默认最宽**：`tools` 不写 = 继承父会话全部工具；要收窄必须显式列清单。→ 判据：**没写清单的子代理等于拿到了主代理的整个工具面**，隔离只是名义上的。
- **★通配三档粒度**：`*` 全量、`mcp_*` 全部 MCP、`mcp_server_*` 单服务器；子代理还能在 frontmatter 里挂 inline `mcpServers`，只对该代理可见。
- **★权限可交叉到"代理名 × 命令前缀"**：策略规则里加 `subagent = "pr-creator"` + `commandPrefix = "git push"`，同一条 shell 工具对别的代理仍受限——授权从"给谁工具"细到"哪个代理能跑哪类命令"。
- **判据**：说"这个子代理很安全"却答不出它的 tools 清单与策略条目的，等于没隔离。→ **提升层**：工具（工具面隔离与策略匹配）／可复用 Skill（子代理定义模板）。触发词：inherits all tools、mcp_server_*、subagent 策略、commandPrefix。

## r1310C-2 · 递归在机制层切断：子代理调不了子代理，给了全量通配也看不见彼此（来源：同上 `docs/core/subagents.md`，SHA `e8dbc4251442995965c8fe1b5364ea295023e57c`，2026-12-14 r1310C 实拉；逐串命中 `Recursion protection` / `subagents cannot call other subagents` / `If a subagent is granted the * tool wildcard, it will still be unable to see or invoke other agents`）

- **★防递归写在编排层，不写在提示里**：子代理没有"再派一个"的能力，`*` 通配也不暴露其他 agent——链路最大深度由结构固定，不靠模型自觉。
- **★代价要认**：深层任务必须在"一层委派"内可解，否则要主代理自己拆成串行步骤，而不是让子代理再外包。
- **与既有条分工**：既有"双 bot 防环"管并行对话互相唤醒；本条管**委派链的硬深度上限**，重叠约 25%。→ **提升层**：工具（编排约束）／工作流（任务拆分粒度）。触发词：recursion protection、cannot call other subagents、一度委派。

## r1322C-1 · 身份与名字分家：id 管路由/授权/持久化，名字只是模型可见引用；解析名字不授予任何权限（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/subsystems/subagent.md`，SHA `01c5ca4a504fadf673dd3dddf9c90330d22b5552`，2026-12-14 r1322C 经 GitHub 工具实拉全文；逐串命中 `Session ids remain the only execution identity for routing, authorization, persistence, and task ownership; names are model-facing references` / `returns the Session id for \`lead\` or a full name; any other text that names no member is returned unchanged as a Session id, while a slash-separated address that names no member fails with \`AGENT_NAME_NOT_FOUND\`` / `Callers authorize the result; resolution grants no authority` / `1–32 lower-case letters, digits, or hyphens starting with a letter, other than \`lead\`` / `Omission selects the first free \`agent-N\`` / `disposal addresses this exact activation, never a later resume`；全库 `resolveName` 0 · `AGENT_NAME_NOT_FOUND` 0 · `身份不是名字` 0 · `解析即授权` 0）

- **★两套标识各管一段**：路由、授权、持久化、任务归属只认 **Session id**；名字（`lead` / 斜杠路径 / `agent-N`）只是给人看的引用。→ 判据：**拿名字去做权限判断 = 改个名就换了身份**。
- **★解析的失败方式要按“像不像 id”分开**：`lead` 与全名解析成 Session id；**其它不在树里的单 token 原样当 Session id 返回**（因为单 token 本来可能就是 id），而**斜杠路径解析不到必须硬失败 `AGENT_NAME_NOT_FOUND`**（路径不可能是 id）。→ 判据：**把没命中的路径也当 id 往下传 = 错误延后到发送/中断时才炸，且报的是“找不到会话”不是“名字错”**。
- **★解析只是查表，不授予权限**：`resolveName` 的返回值由调用方再授权；发送、中断、指派各自校验。→ 判据：**解析成功即放行 = 名字解析被当成能力凭据**。
- **★命名规则先写死再谈默认**：1–32 个小写字母/数字/连字符、以字母开头、`lead` 保留；省略则取第一个空闲的 `agent-N`；名字在父的子列表内唯一。→ 判据：**允许 `lead` 或大写 = 路径解析与展示规则立刻分叉**。
- **★处置只对“这一次激活”**：`dispose()` 关的是这条激活记录，不是“这个子会话以后还能续跑的那一次”；同名后续激活必须另算。→ 判据：**用子会话 id 当处置目标 = 关掉一次运行会误伤同一会话的后续运行**。
- **分工**：`wb-subagent-delegation` 既有条管委派准入与交付边界；本条管**树的标识体系与名字解析语义**，重叠约 15%。→ **提升层**：工具（解析/授权分离）／工作流（失败分型）／可复用 Skill（三问：这是 id 还是名字、解析失败了怎么报、谁能授权）。触发词：session id is identity、names are references、resolve grants no authority、path never an id、AGENT_NAME_NOT_FOUND、dispose this activation。

## r1326C-1 · 进入工作树不等于拥有它：enter 只认池内已注册项，exit 回进入时的 checkout，归档只回收自己创建的（来源：deepseek-harness docs/subsystems/worktrees.md，SHA 1d846852）

- **★enter 是"进入"不是"确保存在"**：名字必须落在**当前 checkout 的池内**且是该仓库**已注册**的工作树；名字缺失、目录未注册、软链出池，一律 `WORKTREE_NOT_FOUND`。要新建是 create 的职责，工具先 enter、只在 NOT_FOUND 时才 create——顺序反了会静默造出重复检出。
- **★enter 不改状态只留痕**：进入既不动 Git 也不动文件，只在会话日志记一笔；exit 据此回到**进入时那个 checkout**（不是主库）。
- **★所有权按"谁创建"算**：fork 继承前缀里的创建 `owned=false`；**会话归档只回收它自己创建的 checkout，只进入过的永不删**。
- **★exit 取"最长包含目录"**：在已记录（自己或继承）的工作树里，选包含当前目录的最长路径；嵌套工作树**一次退一层**，不一次跳回顶。
- **判据**：把"进入"当"拥有"＝归档时删掉别人的分支；凭目录名猜归属＝在 linked checkout 里退到错误的库。
- **分工**：r1214B-2 管回收前快照，本条管**进出身份与所有权判定**，重叠约 30%。→ **提升层**：工作流（并行子代理的进出纪律）／可复用 Skill（进入三问：在谁的池、注册了吗、谁拥有）。

## r1328B-3 · 权限按“每次调用”解析、按“未来操作”生效：已跑起来的进程保留旧权限，子代理继承的是当前工作目录边界（来源：deepseek-harness docs/subsystems/sandbox.md，SHA 24c6a358）

- **★策略跟着调用走，不钉在服务上**：完整文件效果策略（含 `danger-full-access` 这个可解析但不进 provider 的值）在**每次能力调用**时解析并随调用携带。同一条 provider 上可以同时存在两种边界（bash 只读、受限子代理要写自己的状态目录），互不污染；获批的升级重试是**一次新调用**带更宽策略，而不是改 provider 状态。
- **★子代理的边界就是它会话的工作目录**：`workspaceRoot` 取自调用 Session 的当前工作目录——Host 把 Session 挪到别处，边界跟着挪；无限定头目录时才落配置的 fallback。执行世界按绝对拼写保留根，而真正执行的 provider 会按文件实际存在位置归一（`symlink/..` 指向的是子进程实际跑的那个目录）。
- **★授权只对"未来"生效，且只撤自己那一次**：`registerWritableRoot` 只放开本 Session **后续** workspace-write 操作；dispose 只移除这次注册，别处对同目录的授予仍然有效；**resume / fork 之后运行时授予不复活，必须重新注册**；已经在跑的操作与常驻进程保留各自已解析的权限。
- **★拒绝分四档且绝不含"静默放行"**：相对路径或含 NUL → `SANDBOX_INVALID_ROOT`；没有可用后端 → `SANDBOX_UNAVAILABLE`；后端准备不了宿主状态 → `SANDBOX_PREPARATION_FAILED` 或 `SANDBOX_INVALID_TEMP_ROOT`；受限策略下**静默无沙箱透传永远非法**。
- **判据**：给子代理授权后以为"立刻全生效" ⇒ 正在跑的那步仍按旧权限被拒；把授予当持久配置 ⇒ 恢复会话后一切照旧被拦，却查不出原因。
- **分工**：r1326C-1 管 worktree 的进入/拥有，本条管**权限的解析时机、生效范围与继承边界**，重叠约 25%。→ **提升层**：工具（权限面生命周期）／工作流（授权时序与 fail-closed）。

## r1329C-1 · 远程执行的单元必须自包含：只发源码文本与 handler 名，状态靠 origin 回调（来源：deepseek-harness docs/subsystems/exec-host.md，SHA 15974ac0）

- **★`define()` 只把函数源码文本 + origin handler 的名字送过去，不送闭包**：所以被定义的函数必须自包含（普通函数或箭头表达式，不能捕获宿主变量）。想用宿主能力，就在 `options.handlers` 里声明方法名，由宿主在本端执行并把结果回传。
- **★参数发出去时带源码哈希**：daemon 手里没有这份定义才补发定义本体——同一个函数反复跑不重复传输定义。
- **★参数/返回值/回调值一律结构化克隆**：`Uint8Array`、`undefined`、Date、Map、Set 能过；函数等不可克隆值**直接让这次运行失败**，不是静默丢弃。
- **★每次调用独占目标进程的一个工作线程**：阻塞函数只拖慢自己那条运行，不拖其他（并发上限就是线程数）。定义阶段不联系任何执行主机，也不要求已有注册。
- **★属于"这一次调用"的宿主状态必须为这一次单独 define**：handler 只收到函数传来的参数，拿不到调用方对象；把某次任务的后台 job 之类挂在共享定义上，并发调用会互相串。
- **判据**：把带闭包的内联函数当远程任务发 ⇒ 到对端报未定义变量；把跨调用状态藏在定义里 ⇒ 并发时互相污染，且本地跑得好好的复现不出来。
- **提升层**：工具（远程执行单元契约）／工作流（状态归属与并发隔离）。

## r1335B-1 · 共享任务板：每条事件存整份快照、revision 做 CAS、blockedBy 必须无环且指活任务（来源：deepseek-harness docs/subsystems/agent-team.md，SHA d64e7d4d）

- **★任务不是"增量补丁流"，而是"整份快照 + 单调版本"**：每次变更都把**整条任务快照**落下来，`revision` 每改一次 +1，并作为 compare-and-set 的比较值——写入要带"我读到的是第几版"，版本对不上就冲突。
- **★依赖边有两条硬约束**：`blockedBy` 只能指向**未删除**的任务，且整张图**必须无环**。`completed` 才能满足阻塞条件，`deleted` 只留墓碑（仍可读、但不能再当 blocker 目标）。→ 判据：拿删除的任务当前置 ⇒ 任务永远 ready 不了。
- **★`writeScopes` 是"建议性路径前缀"，不是锁**：视图里给的是 `writeScopeWarnings`（重叠提醒），不阻止写入。→ 判据：把路径重叠当互斥 ⇒ 该并行的活被串行化；把"没告警"当"不会冲突" ⇒ 冲突晚到合并时才炸。
- **提升层**：工作流（共享任务板并发）／工具（CAS 与图约束）／可复用 Skill（快照+版本+边三件套）。

## r1335B-2 · 任务变更不产生唤醒：要人干活就显式发消息，别指望"看板动了"（来源：同上 agent-team.md，SHA d64e7d4d）

- **★任务状态变化不结束收件箱等待、不追加收件箱消息、不启动空闲 Agent**：成员之间只交换**普通子 Agent 消息**，并保留真实发送者身份；想让某个 Agent 对任务更新采取行动，**必须显式发一条消息**。
- **★历史名册只作解码，不构成当前成员**：当前成员由子 Agent 运行时按树在任意深度解析，**历史 roster 条目不授予任何权限**；历史阶段字段保留当初的 `provisioning/active/failed`，不等于"现在还在干活"。
- **判据**：把看板变动当通知 ⇒ 空闲 Agent 被"看起来很忙"掩盖却什么都没做；把历史名册当成员表 ⇒ 给已消失的成员发指令、等一个不会回的人。
- **提升层**：工作流（多 Agent 唤醒条件）／可复用 Skill（任务≠消息 判据）。

## r1335B-3 · 遗留数据只用于解码与展示：历史邮箱可读但永不投递，历史消息源保留旧 id 只为标题（来源：同上 agent-team.md，SHA d64e7d4d）

- **★"还能读"不等于"还会投递"**：历史 mailbox 记录保留 `TeamMessageSnapshot` 形态供解码，但 **Team 永不投递其中的待处理记录**；`team-message` 源重放时保留**旧 message id 与发送者归属**，客户端只用来生成消息标题与图标。
- **★兼容的边界在"呈现层"，不在"执行层"**：旧格式能渲染出来（标题、图标、归属），但不重新触发任何动作。→ 判据：迁移旧数据时把"能显示"当成"能重新执行" ⇒ 历史补丁被当成新指令重跑。
- **提升层**：工具（兼容层边界）／可复用 Skill（可读≠可执行）。

## r1335B-4 · 模式开关：只有根能改、生效先于落盘、同一选择重试幂等、已准入的操作允许做完（来源：同上 agent-team.md，SHA d64e7d4d）

- **★权限与生效顺序**：只有根 Session 能 `setEnabled`，后代**共享**该模式；写入**先对运行时生效，再等待持久化**——所以"设置成功"与"已落盘"是两件事。
- **★持久化失败不回滚已生效的选择**：失败的 flush 之后，已追加的选择**仍然有效**；**用同一选择重试只会把它刷下去，不会产生重复事件**（幂等键就是"同一个选择值"）。
- **★切换点检查发生在"排队操作开始执行时"**：已准入的任务变更**允许做完**；模式变更**不结束收件箱等待**。默认值：新会话为关，**存在历史任务时视为开启，直到用户显式选择**。
- **判据**：把"保存失败"当"没生效" ⇒ 重复修改、状态双写；把"切模式"当"能立刻打断在跑的操作" ⇒ 半截操作被当成已完成。
- **提升层**：工作流（开关语义与幂等重试）／工具（生效与持久化解耦）。

## r1338C-1 · 共享会话的工具天花板按"这一轮是谁起的"装：来源判在准入时定、只存宿主内存、不写会话日志，重启从下一步重算（来源：deepseek-harness `docs/subsystems/liveshare.md`，SHA `1cbc219591bc`，2026-12-15 r1338C 经 GitHub 工具实拉；逐串命中 `agent/pre-step records, in Host memory, whether a turn's admitted input names a share viewer` / `A viewer-started turn runs those replacements and nothing else; a turn the owner starts keeps the Session's own tools, including bash and its unrestricted filesystem tools` / `The answer is decided when the turn is admitted and never written to the Session log; a restart recomputes it from the next admitted step` / `An owner's steering input inside a viewer's turn stays confined with it`）

- **★能力面按"调用者来源"分，而不是按会话分**：同一会话上，viewer 起的轮只跑受限替换版（read/glob/grep/present + 无本地文件效果的工具，写共享再给 edit/write 的有界版），owner 自己起的轮保留原工具（含 `bash` 与不受限文件工具）。判据：按会话一刀切 ⇒ 要么 owner 被废，要么 viewer 拿到 bash。
- **★来源判定钉在轮准入那一步**：`agent/pre-step` 在宿主内存里记下"这一轮的准入输入是否署名 share viewer"，guard 与替换版每次执行都读这个答案；**owner 在 viewer 轮里追加的 steering 输入仍受同一约束**（不因换了发话人而放开）。
- **★这个答案不落盘**：不进 Session 日志，重启后从下一个准入步重算。判据：把它写进日志 ⇒ 恢复时拿旧结论套新轮次，最坏是给错的人 owner 工具。
- **★装不上也是事实，要报**：安装函数返回"这个会话实际是否被关住"；部署缺 `read` 工具、或 scope 拒绝注册该替换 ⇒ guard 留着并报告拒绝。
- **提升层**：工具（按调用者来源的能力面）／工作流（准入即定权）／可复用 Skill（"谁起的这一轮决定它能用什么"）。

## r1338C-2 · 对外共享的 fork：幂等身份只绑不可变量，可变边界单独比较；无法闭合的窗口要写明（来源：同上，SHA `1cbc219591bc`；逐串命中 `Its identity binds the trusted viewer, the share, the source, and the caller's operation id; the boundary is compared against that identity rather than folded into it, so a retry repeats the child it already produced, an identity naming another boundary conflicts instead of silently receiving the earlier child` / `the reservation is durable before any child exists` / `a host that dies between creating the child and recording it cannot name that child on retry and creates a second one` / `ForkRegistry refuses every prompt for a child whose guard is not installed`）

- **★幂等身份只放不可变量**（受信 viewer、分享、源会话、调用方 operation id）；**可变参数（请求的边界/权限档）单独比较**。判据：把 boundary 揉进身份 ⇒ 同一请求换个档位就成了"新请求"，重复建子会话；把 boundary 当无关 ⇒ 换档后静默拿到上一次那个更宽的子会话。
- **★重试语义三选一写死**：同身份同边界=重放已产生的子会话与结果；同身份异边界=冲突报错；**reservation 在子会话存在之前就已持久化**——否则崩一次就多一个孤儿。
- **★装不上守卫的子会话一律不许驱动**：`fork-ceiling-uninstalled` 拒绝每一条 prompt；安装按子会话逐个验证，而不是"宿主装过就算"；scope 拒绝替换 ⇒ 该子会话被拒，绝不带着部署自己的工具发布出去。
- **★写不出的窗口要写在文档里**：子会话 id 由 owner 侧请求铸造，宿主若在"建完子会话"与"记下子会话"之间死掉，重试时认不出它、会建第二个；要闭合这个窗口必须让控制器请求接受"调用方指定的子会话 id"。→ 判据：无法闭合的幂等窗口，比假装闭合更安全的是**明确标注它存在**。
- **提升层**：工具（幂等键与边界比较）／工作流（重试三态）／可复用 Skill（"身份只装不变量"）。

## r1346B-4 · 容量按"交付单元"算、停止只扇到活动子、schema 失配不丢子结果（来源：GitHub `NousResearch/hermes-agent`·`tools/AGENTS.md`，SHA `8b346a3a85d9e043f64bc8a0a91d6c16f3673421`，2026-12-15 r1346B 经 GitHub MCP 实拉；逐串命中 `Units of one call share ONE pool slot (slot_key in background._dispatch) — never count units against capacity` / `the executor is sized by live UNITS and the stall clock arms when the runner starts` / `A turn's hard interrupt reaches only _active_children` / `background units are detached at dispatch and survive it on purpose` / `only the explicit /stop command ... and session close/reset end them` / `a miss after the one retry keeps status: completed with the raw text in summary plus schema_valid: false` / `never discard a child's result`；全库 `active_children` 0 / `slot_key` 0 / `schema_valid` 0）

- **★容量按单元不按任务**：一次批量派发拆成若干交付单元（同 `group` 的合报、未分组的各自单报）；**同一次调用的单元共享一个池位**，执行器按"活单元"配比，别把单元数当任务数硬卡，否则一次批量就自我限流。
- **★停滞时钟从"真开跑"起算**：排队的单元不算停滞，否则排队越久越容易被误判超时杀掉。
- **★硬中断只扇到活动子**：轮次中断（停止按钮 / 打断消息）只及当前活动子；**后台单元在派发时已分离、按设计幸存**——后台子代理独立于发起它的对话。只有显式停止命令与会话关闭/重置才结束它们；深度 >0 的委派一律同步，所以停止会递归进子自己的活动子。
- **★schema 失配不丢结果**：结构化输出重试一次仍不合 schema 时，状态保持完成、原文进摘要，附"不合 schema"与错误明细；**绝不因为格式不对就丢掉子代理干出来的东西**。
- **★判据**：用户按停止后后台还在跑不是 bug；想让"停止"连后台一起收，用显式停止命令。**提升层**：工作流（并发与停止语义）+ 工具（池位/时钟/结构化输出）。与 r1346B-3 分工：那条管进程树，本条管委派单元。

## r1349C-3 · 迭代预算按 agent 独立授予：子 agent 不吃父的额度，父子总量可超父帽（来源：同上 `agent-loop.md` 实拉；逐串命中 `Each agent gets its own budget` / `Subagents get independent budgets from delegation.max_iterations, parsed by the same resolve_turn_limit as agent.max_turns` / `default unlimited; a positive integer caps` / `total iterations across parent + subagents can exceed the parent's cap` / `At 100%, the agent stops and returns a summary of work done`）

- **★预算不是一棵树上的总额度，而是每个 agent 各自一份**：父默认 **500**（`agent.max_turns`），子由 `delegation.max_iterations` 经**同一个 `resolve_turn_limit`** 解析（默认不限、正整数封顶）。因此父子合计**可以超过父上限**——这是设计而非漏洞。
- **★同一解析器保证口径一致**：两个配置项共用一套解析规则，才不会出现"父按轮数、子按次数"的两套语义。
- **★用尽即收尾并交工作总结**：到 100% 不是硬崩，而是停止并返回"做了什么"的总结，让人接手。
- **判据**：委派出去的子任务"跑到一半无声消失"⇒ 先查子的独立预算与解析器，而不是扩大父预算；把子额度算进父额度⇒ 会误判父超支。**提升层**：工作流（多 agent 预算）／可复用 Skill（委派配额）。触发词：独立预算、resolve_turn_limit、父子可超帽、100% 交总结、delegation.max_iterations。

## r1350C-4 · 清会话/停止要扇出到"已摘出"的后台委托，而内部唤醒要在命令后存活并被提前排水（来源：GitHub `NousResearch/hermes-agent`·`apps/docs/content/en/developer-guide/gateway-session-lifecycle.md`，SHA `e33b6c2c61440130d700938896b400ce2973720b`，2026-12-15 r1350C 经 GitHub MCP 实拉全文；逐串命中 `Both commands also end the session's background delegations ... selected by routing key and by the spawner's durable session id` / `they are detached from _active_children at dispatch — so without the fan-out they run to completion and wake the chat minutes later` / `Each stopped unit still finalizes normally and re-enters as its completion notice with status="interrupted" and the child's partial output` / `An internal wake parked in either store ... survives all three commands` / `promoting it out of the overflow when a discarded human follow-up held the slot` / `Whether a wake pinned to a session that /new just closed may still run is decided at processing time (fail-closed)`）

- **★后台委托在派发时就从 `active_children` 摘出去了，所以"中断本回合"打不到它们**：`/new`、`/reset`、`/stop` 必须**主动扇出**停止该会话的后台委托（按路由键 + 生成者的持久会话 ID 双选），否则它们会跑到完成，几分钟后再把消息叫醒这个已经"结束"的会话。
- **★被停的单元仍要走完收尾**：以 `status="interrupted"` + 子任务的**部分产出**作为完成通知回来——停不是删，产出与状态都要留痕。
- **★内部唤醒（异步委托完成、定时任务 notify+wake）在三种清空命令后都要存活**，且若槽位被人发的新消息占着，要把它**提升出溢出队列**，命令结束后立刻排水，而不是闲置到用户下次说话。
- **★但"钉在刚被 /new 关掉的会话上的唤醒能不能跑"要在处理时判定，并默认拒绝（fail-closed）**：会话已关，唤醒不该静默复活它。
- **判据**：`/new` 之后几分钟又冒出上个任务的完成消息 ⇒ 缺扇出；清空后后台任务白跑完 ⇒ 同上；清空后"该跑的定时唤醒"没跑 ⇒ 内部唤醒被误当用户消息清掉了。**提升层**：工作流（会话边界与后台任务联动）／可复用 Skill（清空命令的扇出清单）。触发词：detached at dispatch、fan-out interrupt_for_session、status=interrupted partial output、internal wake survives、promote out of overflow、fail-closed。

## r1352B-2 · 三类"在跑的活"必须分开计量：排空量、任务粒度负载、池占用（来源：GitHub `NousResearch/hermes-agent`·`apps/docs/content/en/developer-guide/gateway-monitoring.md`，SHA `05cd1fd67be3707ef810895243d8906ce02080ab`，2026-12-15 经 GitHub MCP 实拉全文）

- **★`active_agents` = 前台回合 + 在跑 cron + API 运行**：这就是关停时要排空的那部分，不含任何脱离的活。
- **★`background_work` = 脱离的活，按任务粒度**：后台 `delegate_task` 子 agent、`background=true` 的终端进程、看板 worker 都算；**一批 N 个子 agent 记 N**，所以它反映真实并发子 agent 负载。
- **★`background_delegations` = 异步委派单位，按批次算 1**：一次 dispatch 记 1、一批批量也只记 1，与异步池容量口径对齐；池饱和度只看它对比 `max_concurrent_children`。
- **用法**：单实例活总量 = `active_agents + background_work`；池压力 = `background_delegations` 对上限。两列不可互换。
- **判据**：只看子 agent 数 ⇒ 批量一开就误报过载；只看派发单位 ⇒ "一个单位里跑了十个"看不见。**提升层**：工具（指标口径）／工作流（并发治理）。

## r1452C-1 · 断点续跑最隐蔽的错不是丢结果，是"结果贴错请求"：恢复后必须先按主题校验归属，再分配调用方 ID

- **★fresh-start 测试全过，续跑照样错**：agent 更新后从零跑一切正常，但工作流中断恢复时会把保存的研究结果挂到**错误的请求**上——5 种派发顺序重排 × 6 种部分完成模式 × 3 主题工作流，**30/30** 次续跑全部产生错误关联。
- **★最毒的一点：校验 ID 查不出来**：父节点是在**恢复出错的子结果之后**才附着合法的 tool-call ID，所以"检查 ID 是否合法"这类断言必然通过——ID 合法不等于归属正确。
- **★修复顺序很关键：先按内容定归属，再挂 ID**：把每个子 checkpoint 里已存的主题暴露出来 → 用返回结果的主题做校验 → **按主题组装**结果 → 最后才把调用方 ID 附着上去。对唯一且未变主题，30/30 全部恢复正确关联与下游输入，且**不重跑已完成工作、不改写旧 checkpoint**。
- **★续跑测试要能区分三种失败**：真正错配 / 输入顺序变了但关联正确 / 重复执行。只看"最终有输出"会把三种混成一种。
- **判据**：任何带 checkpoint 的续跑，验收必须包含"打乱派发顺序 + 部分完成"组合用例，并断言"结果主题 == 请求主题"；只断言 ID 存在/合法视为未验证。
- **提升层**：工作流（可恢复编排）/ 可复用 Skill（续跑归属校验三步：取主题→校验→再挂 ID）。触发词：checkpoint、断点续跑、结果错配、tool-call ID、按主题组装、部分完成恢复。

## r1453C-3 · 后台/分叉技能不享用会话回滚：改到哪些文件、能不能用到的工具都要事先交代（来源：Anthropic Claude Code Skills 文档 https://code.claude.com/docs/en/skills.md，2026-12-19 r1453C 实拉，原文 109,746 字节 / 去标签 109,694；逐串判重 `checkpoint` 相关表述未成条 · `context: fork` 0 · `background: false` 0 · `回滚范围` 0）
- **★回滚边界**：**后台运行的分叉技能，其编辑落在会话 checkpoint 之外**——`/rewind` 只恢复"会话里已经编辑过的文件"，技能改的**其他文件会留着**，官方明确要"用 git 回退"。
- **★工具面变窄**：后台分叉运行使用**后台子代理那套更窄的工具集**，且"技能的子代理是常规 agent 类型"，**不享受分叉豁免**；若步骤依赖该集合之外的工具，必须显式设 `background: false`。
- **★分叉只适合有明确指令的技能**：只写"遵循这些 API 约定"这类准则、没有具体任务的技能，分叉出去后子代理**只收到准则、没有可执行提示**，跑完返回但什么也没做。
- **★版本坑**：v2.1.295 之前，后台运行时调用方**不等待**，技能结果回的是**主对话而不是发起它的 agent**——看结果要去错地方。
- **判据**：启用后台/分叉技能前写三行：① 它会改哪些路径；② 这些路径在不在回滚范围内（不在就先 `git commit`）；③ 它需要的工具是否都在后台工具集内（不在就关后台）。只含"风格约定"的技能不要分叉。
- **提升层**：工具（后台执行配置）/ 可复用 Skill（委派前检查三行）。触发词：后台技能、context fork、回滚范围、checkpoint、background false、子代理工具集。

## r1458C-1 · 并行子代理多数时候不划算：贵 3.8 倍只换 1–5 个点，且三种"便宜替代"就能拿走大半收益（来源：arXiv 2611.33893《When Are Parallel Subagents Effective for Coding? An Empirical Study on Repository Construction》2026-11-25；2026-12-19 r1458C 实拉 abs；逐串判重 `2611.33893` 0 · `并行子代理` 仅命中既有定性条目，本文增量＝等时/等成本的量化对照 + 三机制可替代）
- **★量化底牌**：在 NL2Repo / ProgramBench 仓库构建任务上随机抽题，并行子代理只把隐藏测试通过率抬高 **约 1–5 个百分点**，代价最高 **3.8 倍**单代理成本。**按同等时间、同等花费对齐比**之后，多数场景不划算。
- **★收益只出现在难任务上，且来自三个可拆的机制**：
  - **自检不足**：单代理"提前停止自查"时子代理才有用；实测只要给单代理**一句话——先探测参考程序**，就能以极小成本拿回大部分收益。模型越新一代（GPT-5.6 Sol→GPT-6.1 Sol）自己查得越勤，子代理增益越小。
  - **上下文陈旧**：长跑时单代理**周期性开新会话（空对话）**，在每一次对比里都比"继续续写同一会话"早期进展更快——所谓"多开几个代理"很多需求本质是"该换干净上下文"。
  - **模块化**：多代理产出的代码文件更多、函数更短，更接近上游源码结构；只有任务本身吃模块化时，这笔钱才值。
- **★判据（派单前三问）**：① 单代理是否已经**不再自检**（那就先加自检指令，别加代理）；② 会话是否**长时间改不动**（那就开新会话，别加代理）；③ 任务是否**吃模块化结构**。三条都不成立 → 子代理主要是加成本。**提升层：工作流（委派决策）/ 可复用 Skill（派单前自检清单）**。

## r1460A-1 · 委派链的"活性"是独立攻击面：外部通道只要把验收值卡在门槛外，就能把 agent 拖进验证死循环（来源：arXiv 2612.09306《Livelock in the Agent Harness: Delegation-Induced Liveness Failure in LLM Systems》，2026-12；2026-12-19 r1460A 实拉 abs；逐串判重 `2612.09306` 0 · `livelock` 0 · `活性` 仅命中旧文"活性检测"泛论，本文增量＝终止权被单通道挟持的量化 + 三种护栏对照）
- **★攻击不需要说话，只需要"差一点达标"**：harness 级完成判定要求一个**被委派的外部通道**报回的指标清过阈值；控制**单个 schema-valid endpoint** 的对手，把这个值稳定卡在阈值差一点的位置，agent 就反复验证、烧光预算，全程**没有任何祈使句**。故它与 prompt injection 不同（**不需要模型访问**），也与推理成本攻击不同（**目标是终止本身**，不是让一次会跑完的任务更贵）。
- **★数字（5 个开源 LLM × 2 条委派通道 URL 工具 / RAG × 4 种运行制度）**：对抗委派把汇总**活性失败 4.60% → 41.79%**；一旦 harness controller **强制**验收阈值，汇总 AILD **超过 70%**。**控制器强制是主导预测因子**，风险框架只算次级放大器。→ 判据：别把"模型够不够强"当护栏，**先看 harness 有没有强制验收**。
- **★三种护栏的实测排序（别只加预算）**：**预算上限无效**（攻击只花"刚好不够"的钱，不超预算）；**early abort 留 5.0–20.0% 残余**；作者方案 **D-MTD**（轮换委派通道 + 扰动验收阈值 + 停滞即停）在 URL 通道强制制度下把 AILD 压到 **0.0%**（四个模型全为 0）。RAG 通道 D-MTD 与 early abort 残差相近，但 **D-MTD 以正确答案退出 77.4% vs 61.6%**——差别不在"停得住"，而在"停的时候手里有对的答案"。
- **★落地判据（写委派循环前四问）**：① 结束判定是不是**只听一个外部回值**？② 这个回值能不能被**单一通道稳定命中**（能 → 必须抖动阈值或轮换通道）？③ 有没有**停滞检测**（同一结论/同一错误重复 N 次即停，而不是等预算烧完）？④ 结束权是否在 **harness** 而不是被委派方？四问答不全，就别把"完成任务"的门槛交给对方报数。
- **★反例**：只加 `max_steps` 或 token 预算——实验里对 AILD 基本无效，因为它只限制"花了多少"，不限制"还要不要再验一次"。**提升层：工作流（委派循环设计）/ 可复用 Skill（终止条件自检四问）**。触发词：终止条件、验收阈值、委派死循环、livelock、停滞检测、D-MTD。
