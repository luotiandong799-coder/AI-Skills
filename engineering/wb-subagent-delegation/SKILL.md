---
name: wb-subagent-delegation
description: 判定任务是否真能并行提效并规范子 Agent 委派：主代理定边界分工与冲突汇总，子代理交结构化结果。适用：明确可拆并行的多任务、多 Agent 协作或 A2A 委派。不适用：单线快速任务（主代理直接做）或静态拆工单（转 to-tickets）。
version: 2.85.9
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

## r1214B-2 · （全文已下沉 references/knowledge-base.md 同名小节，r1460A-1 正文预算下沉）

## r1214C-3 · （全文已下沉 references/knowledge-base.md 同名小节，r1462C-1 正文预算下沉）
## r1221A-3 · （全文已下沉 references/knowledge-base.md 同名小节，预算下沉）

## r1221B-2 · （全文已下沉 references/knowledge-base.md 同名小节，预算下沉）

## r1221C-1 · （全文已下沉 references/knowledge-base.md 同名小节，预算下沉）
## r1237A-3 · （全文已下沉 references/knowledge-base.md 同名小节，预算下沉）
## r1238C-2 · 全文已下沉至 references/knowledge-base.md
## r1239A-1 · 全文已下沉至 references/knowledge-base.md
## r1239C-1 · 动态工作流把「计划」移进脚本：与子代理/技能/团队的五行分工表，`ultracode` 只认人类输入，保存位置有就近与符号链接规则（来源：Claude Code《Orchestrate subagents at scale with dynamic workflows》`https://code.claude.com/docs/en/workflows.md` 6,761 词，2026-12-11 r1239C 本轮实拉；逐串命中 `A dynamic workflow is a JavaScript script that orchestrates many subagents at once` / `the orchestration itself` / `Script variables` / `Resumable in the same session` / `The keyword is an opt-in only in a prompt you type yourself` / `Workflow(<name>)` / `the project one runs` / `or the target file is a symlink` / `a global named args`）
（全文已下沉 references/knowledge-base.md 同名小节，r1470A-3 正文预算下沉）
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
（正文已下沉至 `references/knowledge-base.md`）

## r1269B-1 · （全文已下沉 references/knowledge-base.md 同名小节，r1553B 正文预算下沉）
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

## r1293C-2 · 已下沉
- 全文见 `references/knowledge-base.md` 同名小节。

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
（正文已下沉至 `references/knowledge-base.md`）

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

## r1461B-2 · 异步子代理回来的结果要按"改什么/留什么/禁什么/重验什么"四条处理：9 个 agent DRS 只有 19.2–45.1（来源：arXiv 2610.32429《Async-RBench: Benchmarking Asynchronous Task Execution in LLM Agents》，2026-10-23，200 个可执行任务 / 8 类场景 / 9 个 agent；2026-12-19 r1461B 实拉 abs；逐串判重 `2610.32429` 0 · `Async-RBench` 0 · `Event Response Contract` 0）
- **★场景**：主 agent 继续干活，子代理异步返回；**任务状态可能已经变了**。主 agent 必须决定：哪些工作要更新、哪些必须保留、哪些改动此刻被禁止、哪些检查要重做。
- **★只看最终成功率是瞎的**：结果处理对不对与任务成不成功是两件事。所以有 **ERC（Event Response Contract）**——每个响应必须声明 change（改什么）／preserve（留什么）／avoid（禁什么）／re-verify（重验什么）；另有 **DRS（Dynamic Replanning Score）**过程与结果等权、单独报告。
- **★数字**：9 个 agent 的 DRS 仅 **19.2–45.1**，最低分集中在**重复报告**与**子代理失败**两类事件；异步投递下 9 个 agent 成功率**全部低于**批量投递（**26.0% vs 29.7%**）；"每来一个结果就重建计划"只涨 **2.6–3.5 分 DRS**——**重建计划不等于按契约处理**。
- **★判据（结果到达时四问并留痕）**：这次结果改变了哪些已有产物？哪些产物必须原样保留？此刻哪些动作被禁止（已被别的结果覆盖/已提交）？哪些检查必须重跑？重复报告与失败报告单独计数，别混进"成功"。
- **提升层：工作流（异步编排）/ 可复用 Skill（ERC 四栏表）**。触发词：异步子代理、subagent 回传、重复报告、DRS、结果处理。

## r1462C-1 · 多候选工具要"分支里试、按证据采纳"：失败尝试留在隔离分支，输入 token 减半、MCP-Atlas 最多 +14.4 点（来源：arXiv 2610.22688《Explore Separately, Adopt Selectively: Execution-Guided Tool Use over Large Tool Libraries》，2026-10-15 v1 / 2026-11-06 v2，1,897 个工具目录、三族 LLM；2026-12-19 r1462C 实拉 abs；逐串判重 `2610.22688` 0 · `BRIA` 仅 2 处为基线名出现、方法未落地 · `Branch-Inspect-Adopt` 0）
- **★问题**：工具库一大，"看起来都能用"的候选会有好几个；**顺序试探**有两个坑——第一个失败就停（过早收敛），或者把一堆失败尝试留在主上下文里（污染后续判断）。
- **★做法**：每个候选工具在**隔离分支**里独立检索与执行；主任务 agent 只看各分支的**执行证据**，**选择性采纳**有用结果进自己的上下文；新能力需求出现时再触发新一轮检索。
- **★数字**：1,897 个工具（PlanBench-XL + MCP-Atlas）上，对比最强基线，**输入 token 不到一半**即可达到同等或更高成功率；MCP-Atlas 任务表现最多 **+14.4 个百分点**。
- **★判据**：候选 ≥2 且要先试才知道能不能用时，不要在主干里逐个试；分支执行 + 只回传证据（结论/输出片段），把"试错过程"隔离在主干上下文之外。
- **★边界**：隔离分支的成本是并行执行开销，候选只有 1 个或执行极便宜时直接做，不必开分支。
**提升层：工作流（工具探索）/ 可复用 Skill（分支-检视-采纳）**。触发词：BRIA、工具候选、隔离分支、选择性采纳、工具库。

## r1465C-3 · work scope 先声明子任务边界，内联优先、按完成态编译上下文（来源：arXiv 2610.37224《Spine》，2026-10 提交，2026-12-20 r1465C 实拉；双键判重 `SpineTree` 0 · `work scope` 0 · `2610.37224` 0）

- **★核心手法：用 work scope 显式声明子任务边界**——子任务先写清"只负责哪块工作范围"，再决定**谁执行**：范围能被同一上下文容纳的，**内联执行**（不新开 agent）；只有**真正独立可并行**的才交给委派。默认不是"拆得越细越好"，而是"能不委派就不委派"。
- **★机制 Spine**：持久化的 **SpineTree**（任务树，节点＝子任务），**每次模型调用前即时编译**上下文——**未完成**的子任务保留交互过程，**已完成**的只留结果。这样既压缩了上下文，又不打断**前缀缓存**（编译结果稳定、前缀不变）。
- **★量级**：SWE-Milestone 解决率 **+11.8%**、成本 **−32.4%**；ProgramBench 测试通过率 **+17.3%**；与"递归子代理"方案**同分但成本 −73.7%**。
- **★判据**：① 拆任务时先写 work scope 一行（谁负责什么、和谁不重叠）；② 判断"内联 vs 委派"的标准是**上下文能否容纳 + 是否真并行**，不是任务大小；③ 已完成子任务在上下文里只留**结论块**，交互过程留在树里按需取。
- **判重**：与既有"子代理上下文隔离/委派成本"条目重叠约 50%，增量是 **work scope 边界声明 + 按完成态编译上下文（未完成留交互、已完成留结果）+ 内联优先**，增量 ≥40% 故保留。**提升层**：工作流（拆解与委派判定）／可复用 Skill（SpineTree 编译规则）。**触发词**：work scope、SpineTree、内联优先、子任务边界、按完成态编译、委派成本。

## r1466C-1 · 满分掩盖交接失败：私有规则必须显式交底，语气无效（来源：arXiv 2612.01514《Mighty Models, Terrible Teammates》，2026-12-01 提交，2026-12-20 r1466C 实拉；双键判重 `2612.01514` 0 · `under-informing` 0 · `Teammates` 仅 1 处留痕）

- **★"任务 1.00 分"完全掩盖交接失败**：7 个前沿模型两两配对做 4 类协作工程任务（702 次实跑、4,042 条两两队友偏好、2,560 次中途接手），上游**少交代私有约束（under-informing）**时，任务分仍是满分、事后自评与留存检查都近 100%，但**匿名同伴偏好骤降**，中途接手成功率从 **100.0% 掉到 45.6%（p=0.0005）**。
- **★少交代的是"私有规则"，不是语气**：受控转录替换实验里，补回被省略的任务关键规则带来 **+24.6 个百分点（p=0.0023）**；而"冷淡 vs 热情"的语气差异 **0/96 次顺序一致翻转（p=1.000）**、等长公开摘要也无效。**信息量才是变量，态度不是。**
- **★少交代与啰嗦都会传染**：一个说话人开始省略关键前提，后续队友也省；反之冗长也会传染。存在一条干净的 Pareto 前沿——"简洁 + 主动交底"的队友能让便宜模型达到前沿模型的接手可靠性，同时压低算力开销。
- **★判据**：交接前先列"对方不知道但会影响判断的私有约束"（权限、范围、被否掉的方案、隐含前提），这些必须显式写出；**别用更礼貌/更长的总结替代交底**。验收协作不能只看任务分，要看"接手者能否在不追问的情况下继续"。
- **判重**：与既有"子代理上下文隔离/交接四要素"重叠约 40%，增量是 **满分掩盖交接失败 + 私有规则是唯一有效变量（语气 0 效果）+ 传染性**。**提升层**：工作流（交接清单）／可复用 Skill（私有约束栏）。**触发词**：under-informing、少交代、私有规则、中途接手、满分假象、语气无效。

## r1467C-1 · 并行循环按六要素定义并版本绑定审批：新提交让旧批准与旧证据一起失效（来源：arXiv 2611.18571《Loop Engineering》，2026-12-20 实拉 abs 摘要）
- **★多个异步循环跑在共享仓库上，别靠"私聊交接"**：Loop Engineering 把每个循环写成**六个要素**——触发条件、上下文投影、权限边界、验证器、停止条件、**写回规则**；循环之间只通过共享、可审计的仓库状态交接，不靠对话历史传递。→ 判据：**交接物是仓库里的状态与契约，不是"我刚跟你说了"**；写不出这六项就别开并行循环。
- **★版本绑定审批：新提交让旧批准与旧证据一起失效**：文中一次真实漂移事件是**故障关闭（fail-closed）**——新 commit 一来，先前的批准与 CI 证据作废，工作流拒绝复用过期结果。→ 判据：**批准必须钉在产物版本（commit/文件哈希）上**，并在版本变化时自动失效；"上次验过了"不构成放行。
- **★验证证据要来自与请求无关的来源**：五个 PR 走到版本绑定的测试锁，其中 **3 个**凭"与部署请求不同来源"的运行时证据进入测试发布，**2 个**在合并前停住。→ 判据：**自我声明不算证据**，验收取独立来源（日志、生产指标、第三方复跑）。
- **诚实的边界**：这是 26 个 GitHub 工作项、50 条持久标记记录的**设计与经验研究**，非受控基准，不能当因果结论用。
- **提升层**：工作流（六要素循环）/ 可复用 Skill（版本绑定审批）。触发词：异步循环、上下文投影、权限边界、停止条件、写回规则、版本绑定审批、独立来源证据、fail-closed。

## r1468A-1 · 上级 agent 的职责要单独测：只看最终答案会漏掉「按多数票走」和「丢局限」（来源：arXiv 2611.27139《RI-Bench》，2026-12-20 实拉 abs 摘要）

- **★只看最终答案会掩盖"上级 agent 没干活"**：RI-Bench 用"下级材料受控变化时，上级输出是否跟着变"来测职责，而不是核对答案对不对；8 个模型 / 12,000+ 个 agent 片段，评分用规则检查 + 用人工标注校准的 rubric judge。
- **三种失职的实测率**：植入的程序性错误只被采纳 **2.9%**（说明"明显错误"不是主要风险）；但**跟着泛泛的多数意见走高达 71%** 的裁决，**丢掉来源方声明的局限高达 65%** 的引用声明。
- **提醒义务只能缓解、不能消除**：加"你的职责是权衡/核验/转述"的提示能降低失败率，但同时**让对照条件的行为也漂移**——所以别把"提醒"当机制。
- **落地判据**：汇总/审查类任务单列三项机械检查——① 是否逐条权衡而不是按多数票；② 是否回查过原始来源；③ 是否原样转述了下级的限定与局限。三项任一缺失即不许交付。
- **提升层**：工作流（上级-下级材料处理）/ 可复用 Skill（职责完整性检查表）。触发词：角色诚信、上级 agent、下级报告、多数票、丢局限、义务提示。

## r1468B-1 · 并行小队优于一支大队：100 个 agent 拆成 10 队，12 个任务赢 10 个（来源：arXiv 2611.09798《Parallel Agent Teams》，2026-12-20 实拉 abs 摘要）

- **★加并行 agent 要"多支小队并行"，不是"一支大队接力"**：Best-of-N 独立采样很快饱和，一个大队随规模增长也不再变好；并行小队（各自内部协作、外面挑最好一队的结果）同时拿到"高均值"和"方差收益"。
- **硬数字**：27B 模型、总预算 100 个 agent，**每队 10 个的并行小队**在 12 个长程任务里赢过"100 个独立并行 agent"的**10 个**；在跑了大队的 4 个任务上**全胜**（对比单个 100 人队）；**同等美元成本**下有一半任务赢过前沿模型。
- **判据**：任务可被验证器打分、又能容忍延迟时，先分 3–5 支小队各做完整方案再择优；不要把所有预算堆进一支队做单一路线深挖。小队内部保留独立上下文，队间不共享中间结论，避免同一错误被放大成共识。
- **边界**：收益依赖"有验证器能评分"；没有评分口径时小队结果无法择优，只会变成三倍成本。
- **提升层**：工作流（测试时扩展）/ 可复用 Skill（小队并行编排）。触发词：并行小队、Best-of-N 饱和、大队不涨、equal dollar、择优、验证器打分。

## r1470A-3 · prompt-harness 边界与输出中介
- **★先划"prompt–harness 边界"，再谈编排**：XFlow 认为多 agent 不可靠的核心原因是这条边界**没被定义**——哪些工作流承诺该留在提示里（靠模型自觉），哪些必须搬进 harness 结构（可检查、可保存、可强制）。它的做法是保留"非正式的语义工作"在 actor 内，只把**选定的承诺外化成结构**。→ 判据：写下每条流程要求时问一句"它要不要被强制？"；要强制的（顺序、必填证据、格式、审批）就搬出提示，写进脚本/校验器/状态机；只有风格与判断类留在提示。
- **★状态单元要有生命周期，不是散在转录里的文本**：XPF 用具名、带类型的**状态单元（typed state cells）**承载不确定性，每个单元有 **validation 与 commit 状态**——先校验通过才允许提交为共享状态。→ 判据：多步任务的中间结论不要靠"上一段话里说过"传递；为每个关键中间产物建一个具名单元，标注"已校验/已提交"，未提交的不许被下游引用。
- **★actor 输出必须先经中介再进共享状态**：论文明确反对让输出"通过提示、转录或隐式记忆扩散"；actor 产出要经过中介层（检查/归并）才成为共享状态。→ 判据：子 agent 返回后先做三件事——格式校验、与既有状态冲突检查、写入指定字段；直接把它的话粘进主上下文，等于放弃控制。
- **★读数**：在 Constrained Interaction、Long-Context Reasoning、Agentic Software Engineering 三类设置上，作者报告合规性提升、任务成功率保持可比（Retail 略降、Airline 升、Telecom 持平），结论是"显式协议约束能在不牺牲正确性的前提下提升可靠性"——注意这组是**定性/方向性**结果，未见统一的大幅百分比。→ 判据：把"约束外化"当稳定性投资，而不是当涨点手段。
- **判重**：`2606.14790` 0 · `XFlow` 0 · `prompt-harness` 0；与 `wb-subagent-delegation` 既有"任务包要自包含、回传要结构化"重叠约 35%，独有增量是**边界决策法 + 状态单元提交态 + 输出中介三层**。**提升层**：工作流（边界划分）／工具（状态单元校验）／可复用 Skill（中介三查）。**触发词**：prompt-harness 边界、状态单元、commit 状态、输出中介、承诺外化。

## r1483C-3 · 委派接口差异不稳健：可见性/摘要vs结构化/合并重读跨任务集没有一致效应（8,000+ 工作流、9 模型、7 层预注册）（来源：arXiv 2612.04274《What Survives Preregistered Testing in Multi-Agent Handoffs?》；2026-12-20 r1483C 实拉 abs；双键判重 `preregistered` 0 · `interface effect` 0）
（正文已下沉至 `references/knowledge-base.md`）

## r1483C-4 · 交接事故多发生在"收到之后怎么理解"：同名 agent 会自问自答，投递成功也算不出对错（来源：arXiv 2612.13980《Who Said That? Identity and Intent in Coding-Agent Handoffs》，12 个 Claude Code 案例；2026-12-20 r1483C 实拉 abs；双键判重 `self-message` 0 · `identity and intent` 0）
- **★实测事故**：两个后台 agent 同名 Alice，第二个给第一个发消息→收到自己的消息→报告"对方已回复"；投递成功，但它描述的往来从未发生。
- **★其它形态**：把冒烟测试完成报告当成对另一个问题的回答；命令跑在旧会话工作区、回复不写在哪跑；Auto 队友在无审批下完成写入。
- **判据**：交接验收问三件——**投递了什么 / 实际做了什么 / 哪条限制守住了**，并用系统记录核对 agent 自述；agent 名字必须唯一可辨。**提升层**：工作流／可复用 Skill。

## r1490A-1 · 依赖按"任务名"声明、不要用整阶段屏障；并行单位是 lane（来源：`1jehuang/jcode` `docs/HARNESS.md`，SHA `2933e0a5e464`，2026-12-20 r1490A 经 GitHub MCP 实拉；全库 `future_work` 0、`waiting_on` 0、`阶段屏障` 0）
- **★计划是三层：phase → lane → item**：同一 phase 内的 lane 并行，同一 lane 内的 item 串行；只有一项时也照三层写（"Plans with only one phase or lane"）。
- **★整阶段屏障可以按名打穿**：lane 默认等上一阶段全部完成；给了 `after: ["<任务名>"]` 就只等列出的前置，`The tests lane can start as soon as Implement the change is successfully completed, even if an unrelated lane in phase 1 is still running`。
- **★依赖只认"真完成"**：`Cancelled or deleted prerequisites do not satisfy the dependency`；`after` 必须非空、唯一、存在，且只能指向更早阶段的任务。
- **★重名直接报错不猜**：`Ambiguous names in legacy saved lists are rejected rather than selecting an arbitrary task`——同名任务禁止"随便挑一个"，更新一律按 name 定位。
- **判据**：编排并行时先问"这条依赖是阶段级的懒省事，还是任务级的真需求"；能用 `after` 就别用屏障，被取消的前置必须重定向或显式清除后才能真正放行。**提升层**：工作流（并行编排粒度）。

## r1491B-3 · "已确认"要三段：候选 → 独立挑战 → 第二个 agent 真跑 PoC（来源：openhackai/OpenHack README（SHA 2f2f0a70，v2.1.1，2026-12-21 r1491B 经 GitHub MCP 实拉）；逐串命中 `challenge each candidate finding` / `reproduced by a separate agent` / `write and run a proof of concept`）

- **★源扫描是两段，不是一段**：先 `challenge each candidate finding`（挑战每条候选），再 `judge the evidence`（判证据）——不挑战就判，等于自证。
- **★动态验证要求"另一个 agent 复现 + 真跑"**：官方逐字 `have each finding reproduced by a separate agent, and write and run a proof of concept`；复现主体必须独立于提出者，PoC 必须**被真正执行**，纸面推理不算。
- **★只有 confirmed 才进结果集**：未确认的单列在"未验证"里，界面另有 `Validated` 过滤，避免把候选当结论。
- **判据**：任何"确认"标签都要能回答三问——谁提出的、谁**独立**复现的、跑了哪条命令/请求得到同样结果。与 r1483C-4 交接事故分工：那条管"收到后理解错"，本条管"结论要第二人独立跑出来"。
- **提升层**：工作流（验证闭环）／可复用 Skill（确认三问）。触发词：challenge、reproduced by separate agent、PoC、confirmed。

## r1553B-1 · 大扇出用代码脚本不画图；"收集型子代理"不报完成、不能被 steer，结果必须显式收（来源：docs.openclaw.ai `tools/swarm`，300,078 B / 2,668 词，2026-12-23 r1553B 一手实拉；逐串命中 `Swarm orchestrates many sub-agents from a Code Mode script` / `there is no graph DSL or workflow format` / `about five or more similar children` / `Collector children (collect: true) send no completion notification, cannot be steered, and their results must be collected explicitly` / `Use outputSchema for structured results and groupId to group a batch` / `maxConcurrent` `32` / `maxChildrenPerGroup` `50` / `maxTotalPerGroup` `200` / `waitTimeoutSecondsMax` `600` / `The call default is 30 seconds`；全库 `collect: true` 0 · `no graph DSL` 0）

- **★规模决定形态，不是偏好决定形态**：一两个子代理用普通 `sessions_spawn`；**≥5 个同类子任务**才上 swarm，写法是普通 JS 控制流（`Promise.all` / `while` / `if`），**没有图 DSL**。→ 判据：为"能画出来"去套 DAG 框架，反而丢掉条件、重试、早停这些真正的控制逻辑。
- **★收集型子代理是"只回话不报信"**：`collect: true` 的子代理**不发完成通知、不能被 steer、结果必须显式收集**；结构化用 `outputSchema`，成批用 `groupId` 归组。→ 判据：给收集型子代理发"改个方向"的指令没有效果；忘了显式收结果＝白跑。
- **★扇出有三层硬顶＋单次等待上限**：单组同时跑 `maxConcurrent` 32、单组活子 `maxChildrenPerGroup` 50、单组一生总共可生 `maxTotalPerGroup` 200；`agents_wait` 单次最长 `waitTimeoutSecondsMax` 600 秒，**不给就默认 30 秒**。→ 判据：批量跑几十个子代理时任务"莫名没跑完"先查是不是超了组内活子上限（超出的在排队）或等待超时先返回。
- **★Code Mode 与工具权限是两个开关**：swarm 默认开，但 `agents.run/phase/log` 需要 Code Mode 打开，且请求方必须被允许用 `sessions_spawn`；目标 agent 还要在 `subagents.allowAgents` 白名单里，**不合规直接拒绝且不回落默认**。
- **判重**：`agent-guild` 的 `r1547B-1`/`r1400C-1` 讲嵌套委派四道上限与逐级回流；本条讲**平级大扇出的形态选择＋收集型子代理的静默语义**，重叠约 35%。
- **提升层**：工作流（扇出形态与限额规划）／可复用 Skill（收集器清单：outputSchema/groupId/显式收结果）／工具（swarm 限额与 Code Mode）。
- **r1588B-6** 已产出而主代理尚未取走的后台结果要在重启后补投：产出即入收件盒，别只放内存（来源：openclaw releases 2026.12.20 §Messaging；逐串命中 `Keeps a saved background command result from getting lost during a normal Gateway restart when the agent was busy and had not yet received it.`）→ 全文见 references/knowledge-base.md §r1588B-6；本行仅留路由。
- **r1588B-7** 嵌套子代理的提示装配：先保它自己的指令与更正，剩余预算再放原请求的尾部（来源：openclaw releases 2026.12.20 §Models and Providers；逐串命中 `Passes more of your original request to nested Claude CLI agents when space remains after their own instructions and corrections, so they can see instructions near the end.`）→ 全文见 references/knowledge-base.md §r1588B-7；本行仅留路由。
- **r1594C-5** 主代理自己跑构建与测试，别只因耗时就委派；结论要对照指令、区分测试与假设（来源：openclaw releases 2026.12.15 §Other QOL Improvements（PR #222550）；逐串命中 `check results against your instructions and distinguish tests from assumptions / run its own builds and tests rather than delegate them just because they take time`）→ 全文见 `references/knowledge-base.md` §r1594C-5；本行仅留路由。
- **r1595A-5** 等后续消息的子代理显示「暂停·等待消息」而不是还在忙，父会话侧栏也标出在等子代理（来源：openclaw releases 2026.12.12 §Web UI（PR #215948）；逐串命中 `A subagent waiting for a follow-up message gets a pause icon and a “Waiting for a message” label instead of looking busy / Shows when a chat is waiting for subagents`）→ 全文见 `references/knowledge-base.md` §r1595A-5；本行仅留路由。
- **r1595C-1** 顺序步骤自己干并自查，别为「复核」另起子代理；子代理留给并行与长任务（来源：openclaw releases 2026.12.12 §Other QOL Improvements（PR #215630）；逐串命中 `handle sequential steps and check their own work instead of starting another agent just to double-check / still recommends subagents for parallel work and long tasks such as builds or research`）→ 全文见 `references/knowledge-base.md` §r1595C-1；本行仅留路由。
- **r1597B-5** 被授权的 worker 可绕过父级直接给忙的兄弟 agent 递话，消息别只走父级单线（来源：openclaw releases 2026.12.17 §Messaging（PR #226998）；逐串命中 `Fixes messages failing to reach a busy sibling agent when an authorized worker sends guidance directly instead of going through the parent agent.`）→ 全文见 `references/knowledge-base.md` §r1597B-5；本行仅留路由。
- **r1598A-6** 子代理的兜底状态等父级回复写完再入历史（不打断缓存前缀）；重启可能多播一次（来源：openclaw releases 2026.12.18 §Other Bug Fixes（PR #228007）；逐串命中 `Waits until the parent finishes replying before adding a subagent’s fallback status to chat history / so the insertion no longer disrupts prompt caching / While delivery is pending, an intervening turn can see up to eight finished results / Restarting the Gateway during a history-only retry can trigger one extra automatic announcement`）→ 全文见 `references/knowledge-base.md` §r1598A-6；本行仅留路由。
- **r1599C-7** fork/关联聊天只继承没写的设置，显式指定的上下文窗口与思考档优先（来源：openclaw releases 2026.12.20 §Models and Providers（PR #231027）；逐串命中 `Keeps the context window and thinking level you choose when creating a fork or linked chat through the Gateway CLI or API.` / `Only settings you leave out come from the parent chat.`）→ 全文见 `references/knowledge-base.md` §r1599C-7；本行仅留路由。
- **r1609B-1~3** Demolab deep-research 编排：按宽度定扇出（窄题≤2/宽题3–5/慢模型2–3）+每代理独立视角与8–12步预算、到预算交片段+缺口；多数完成即取消掉队者、只做一次定向补搜、验证代理仅高风险重数据；交付用2句顶线+内联引用+显式Unresolved段、落文件后聊天只留指针（来源：google-gemini/demolab `skills/deep-research/SKILL.md` 551B，2026-12-25 r1609-B 实拉；逐串命中 `non-overlapping sub-questions` / `budget of at most 8 to 12` / `straggler` / `Unresolved section`）→ 全文见 `references/knowledge-base.md` §r1609B-1~3；本行仅留路由。
- **r1610B-2** Alma swarm 共享看板：post {seq,agent,text,time,channel,to,all,kind,refs}，@name 把消息打进对方会话、@all/@#channel/@you、#4 引用、[done] 完成、worker 可自招 helper；无 working/starting/待投递 3 分钟→monitor 发 stall 给 coordinator，间隔≥10 分钟且最多 3 次；快照仅最近 600 条+ETag 2s 轮询；alma-swarm 避开共享 ~/.agents/skills 防与内置 /swarm 冲突（来源：yetone/alma docs/swarm.md 975 字符，2026-12-25 r1610-B 实拉；逐串命中 `Stall monitor` / `no sooner than 10 minutes later` / `skillStaysOut`）→ 全文见 `references/knowledge-base.md` §r1610B-2；本行仅留路由。
- **r1610B-3** Alma legion 常驻小队：relay/pincer/race/cover 四阵型；squad 绑 objectives 测试命令+orders（预算/时限/worktrees/禁推 main）；reviewer 必须换 agent 交叉审；一个 squad 仅一 active op；briefing 默认需用户确认→battle 4s 状态轮询/30s 费用累计超限暂停；debrief 真跑 objectives 全过才 won，失败不放行，end 中性、lost 记负，rework 进 lessons 与 unit 记录；晋升门槛 RANK_WINS 0/1/3/6/10/15/22/30 且 Lieutenant 起胜率≥80%；objectives dir 相对路径禁 ..（来源：yetone/alma docs/legion.md 2,749 字符，2026-12-25 r1610-B 实拉；逐串命中 `reviewer uses a different agent from the first engineer` / `Reworks (--rework CALLSIGN) count against that unit record` / `RANK_WINS[i]`）→ 全文见 `references/knowledge-base.md` §r1610B-3；本行仅留路由。
- **r1610C-1** Lead 只指挥不动手：无写文件/跑程序工具（Bash 仅 alma+文本过滤），thread 独立上下文与工作副本，lead 只存引用 alma:/herdr: 按需 read；报告必写改了什么/查了什么及结果/没查什么及原因；done≠settled，PR 单列 review/merging/settled/ci_failed，CI 失败最多回灌 3 次、超一天不自动回；给人一条按 needs you/finished/running 分组的 digest（来源：alma docs/lead.md，r1610-C 实拉；逐串命中 `has no tools that touch files or run programs` / `Context by reference` / `One digest`）
## r1616A-3 · 工具名是原生审批契约的一部分：子代理派发与平级消息分两个工具，自动批准豁免不得扩到 peer 写（来源：omnigent-ai/omnigent `docs/session-messaging-tool-boundary.md`，SHA `2c5275b91a39ee6f4ad9798a60ce237392584c66`）
- **★两种消息、两种审批面**：`sys_session_send` 用于**有追踪的子代理工作**（完成后从 inbox 回结果），`sys_session_message` 用于**普通平级/自有会话消息**（轮询 status/history 取答复）。Smart Routing 会把 `sys_session_send` 预批准：Claude 写入 `--allowedTools`，Codex 设 per-tool `approval_mode="approve"`，Cursor 写 MCP `autoApprove`；这些豁免**不包含 `sys_session_message`，也不看目标父子关系**。
- **★为什么不能合并成一个工具**：若把 `sys_session_send` 扩展成也能给平级会话发消息，原有 blanket exemption 会让 peer 写入**静默获得自动批准**（用户共享的独立会话可能被其他经理写入）；服务器 owner/source 检查通过 ≠ 原生审批通过。**服务器授权与原生审批是两项独立检查**：server-policy ALLOW 不能替代 harness 原生权限。选项里"保留一个工具但按目标动态批准"要额外做 destination-aware gate；默认选择是**保留两个工具名**。
- **★判据/落地**：给子代理编排接消息工具时，按"是否有 parent 关系、是否要完成回执"分流；不要因实现复用而合并模型可见工具名；扩展现有自动批准工具的作用域前，必须重新验证 native consent 在 Chat/CLI 两条路径都覆盖目标；审批拒绝的目标不得产生事件，查找失败不得授予批准。
- **提升层**：工具（审批作用域）／工作流（子代理派发与 peer 消息分流）／可复用 Skill（自动批准工具扩容检查）。触发词：sys_session_send、sys_session_message、native approval contract、allowedTools、approval_mode approve、autoApprove、destination-aware gate。
