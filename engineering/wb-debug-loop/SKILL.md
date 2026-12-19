---
name: wb-debug-loop
description: >-
  有纪律的排障循环（诊断 bug / 报错 / 性能回归的根因）。当出现报错、崩溃、白屏、500、失败、失败原因、找不到原因、查不出、定位、排查、排障、根因、复现、回归、性能变慢、卡顿、内存泄漏、
  超时、内存溢出、debug、troubleshooting、root cause、stack trace、崩溃日志、模型行为、幻觉、选型、补丁、修复验证、patch、变体、这算 bug 吗、加固算修复吗、
  兜底不是修复、重试掩盖、静默降级、缓解不是修复、改指令算修了吗、装了不生效、静默失败、幻影字段、声明但未写入。不适用：只是"该不该写这段代码"的取舍（走 wb-ponytail）、多步实现任务的规划与交付（走
  wb-spec-driven）、任务级"点名目标全量覆盖 / 失败换路攻坚"纪律（走 wb-execute-discipline）、卡住运行恢复、同标识嵌套事件开合计数、completion
  event replaced、stayed in Running、partial success 映射、NodeStart 优先级、僵尸运行、重放安全按操作分面、502 禁重放创建类、Retry-After
  不是重放许可、custom retry 重置耗尽预算、进程级共享态清理归属、cleanup 越界清 startup 态、concurrent invocations race、跳过非本职钩子、
  overlapping invocations 回归测试、过期注释 thread-local、失败汇总逐项带原因、理由与标记同检查器产出、validateProps 同源、不怪 schema
  接受的引用、每步 invalid 理由、误导性原因比没原因更贵、原因清单逐条可达、把读者引向没坏的东西、原因按目标形态裁剪、错误文案是契约、词面回归测试、按 ID watch 改名不触发、403
  不进 404 分支、TTL seconds*1000、absolute deletion date、valid date in the future、7-day minimum、alreadyDeleted、
  audience human、AI 孪生动作、消费者退出生产者仍跑、关闭要传播到下层流、shield 异步关闭、后台清理任务只跑在 leader 内存定时器。全量触发词与适用场景见正文末节「触发词与适用场景（全量）」
version: 1.460.0
agent_created: true
module: RI
modules: RI,TI
---

# wb-debug-loop（排障：按纪律走，不靠猜）

来源：mattpocock/skills 的 `diagnose` 技能（重现 → 最小化 → 假设 → 工具 → 修复 → 回归测试）+ 通用调试纪律。提纯为本地循环。

**核心判断：改不动的 bug，几乎都是"还没复现就先改了"。** 定位是证据工作，不是灵感工作。

> 正文预算管理：「数据钉定（input pinning）与局部执行（partial execution）：」（全文已零删减下沉 references/knowledge-base.md §下沉·数据钉定（input pinning）与局部执行（partial execution）：）
> 正文预算管理：「读侧先行的灰度升级律；原文已下沉 references/knowledge-base.m」（全文已零删减下沉 references/knowledge-base.md §下沉·读侧先行的灰度升级律；原文已下沉 references/knowledge-base.m）
## 守卫读不懂载荷时须「阻塞」而非「跳过」：序列化失败属 fail-closed 于工具门，跳过等于默认放行（全文见 references/knowledge-base.md §下沉·守卫读不懂载荷；触发词：守卫读不懂阻塞、序列化失败阻塞、PreToolUse 跳过改阻塞、v2.1.288）

## 为「不丢数据」而加的持久化兜底层，在多进程共享时会自己变成丢数据源；显式配置会取消平台自动保护并把唯一性责任转移给编排方（全文见 references/knowledge-base.md §下沉·多进程共享事件日志；触发词：多进程共享日志、并发追加损坏、兜底层自伤、唯一性归编排方）

## r1212A-1 · 安装失败先分五阶段再修：命令→取包→构建→写入→加载；四件证据同框，构建授权只给到包（全文见 references/knowledge-base.md §r1212A-1；触发词：Do not reinstall yet、五个安装阶段、allowBuilds、装完但列表没有、profile 装错、safe repair record）

## r1217A-2 · 两次修同一道门仍失败：先写下"共享前提"并专门证伪，看失败分布而不是失败幅度（来源：GitHub `backnotprop/pstack`·`skills/principle-attack-the-premise/SKILL.md` SHA `b5042111923c99c03c87b637ce3609a0a286533d`，2026-12-10 r1217A 实拉）

- **触发条件比"三次修复"更早**：原文 `When two or more fixes that share one premise have failed the same gate, suspect the premise, not the fixes.` 判据：**两次修都卡在同一道门、且都默认了同一句话，就停止写第三个修**——不是"再试一次"，是前提可能错了。
- **把前提写成一句人话**：原文 `Write the premise down: the one sentence every failed fix assumed.` 判据：**写不出这一句，说明你还没定位到共同假设**，此时继续修只是在换皮。
- **先做一次"前提为假时会不同"的观察**：原文 `Find an observation that would come out differently if the premise were false, and make it.` 判据：**这条观察要先于下一次修复执行**，不能边修边找证据；与"3–5 条可证伪假设"分工：那条管单次 bug 的候选排序，本条管**多次修复共同默认的那一句**。
- **看失败分布，不只看失败多大**：原文 `Look at how the failures are distributed, not only at how large they are.` 判据：**同一部分总落在输的一侧 = 结构性错位**；此时 `change what puts it there instead of adding a mechanism that cleans up after it`——改"是什么把它放那儿"的机制，别再加一层清理补丁。
- **前提未写下并测过，不许开下一个修**：原文 `Do not start the next fix before the premise is written down and tested.` 判据：**这是门，不是建议**。
- **提升层**：模型（根因层从"修法"上移到"假设"）/ 工作流（重复失败的分诊门）/ 可复用 Skill（前提证伪记录）。触发词：attack the premise、same premise、failed the same gate、write the premise down、falsifying observation、failure distribution、losing side、next fix。

## 触发词与适用场景（全量）

有纪律的排障循环（诊断 bug / 报错 / 性能回归的根因）。当出现报错、崩溃、白屏、500、失败、失败原因、找不到原因、查不出、定位、排查、排障、根因、复现、回归、性能变慢、卡顿、内存泄漏、超时、内存溢出、debug、troubleshooting、root cause、stack trace、崩溃日志、模型行为、幻觉、选型、补丁、修复验证、patch、变体、这算 bug 吗、加固算修复吗、兜底不是修复、重试掩盖、静默降级、缓解不是修复、改指令算修了吗、装了不生效、静默失败、幻影字段、声明但未写入。不适用：只是"该不该写这段代码"的取舍（走 wb-ponytail）、多步实现任务的规划与交付（走 wb-spec-driven）、任务级"点名目标全量覆盖 / 失败换路攻坚"纪律（走 wb-execute-discipline）、卡住运行恢复、同标识嵌套事件开合计数、completion event replaced、stayed in Running、partial success 映射、NodeStart 优先级、僵尸运行、重放安全按操作分面、502 禁重放创建类、Retry-After 不是重放许可、custom retry 重置耗尽预算、进程级共享态清理归属、cleanup 越界清 startup 态、concurrent invocations race、跳过非本职钩子、overlapping invocations 回归测试、过期注释 thread-local、失败汇总逐项带原因、理由与标记同检查器产出、validateProps 同源、不怪 schema 接受的引用、每步 invalid 理由、误导性原因比没原因更贵、原因清单逐条可达、把读者引向没坏的东西、原因按目标形态裁剪、错误文案是契约、词面回归测试、按 ID watch 改名不触发、403 不进 404 分支、TTL seconds*1000、absolute deletion date、valid date in the future、7-day minimum、alreadyDeleted、audience human、AI 孪生动作、消费者退出生产者仍跑、关闭要传播到下层流、shield 异步关闭、后台清理任务只跑在 leader 内存定时器、durable system task、跨进程取消、幽灵取消、调度冲突三档、控制台缓冲上限、8MiB 淘汰、64KiB 截断、跨域 iframe 日志、console --json、console --clear、对话框自动接受、confirm 需显式、no-auto-dialog、dialog warning

## r1214B-3 · 修错组件比改措辞重要：先定位 knowledge / instructions / skill / tools / permissions 哪一层，再发布重测（来源：Dify《AI agent lifecycle management》`dify.ai/blog/ai-agent-lifecycle-management` 111,209B / 11,064 字，2026-12-10 r1214B 独立实拉；逐串命中 `identify the affected requests and the source of the problem` / `Update the relevant knowledge, instructions, or tool, then retest before publishing` / `A run that completes without an error may still give the wrong answer or take an unhelpful step` / `revise its prompt, skill, knowledge, or tools`）

- **报错消失不等于修好**：原文 `A run that completes without an error may still give the wrong answer or take an unhelpful step`；先按计划期定的验收标准核对“代表性结果”，再谈修复。
- **先定位“哪个组件造成了这个行为”**：同一症状可能来自知识过期、指令含糊、技能边界、工具返回错、权限过大五类；原文要求 `identify the affected requests and the source of the problem`，再 `Update the relevant knowledge, instructions, or tool, then retest before publishing`。判据：**不许把所有坏行为都归因成“prompt 不够好”**——改错层会让问题换个地方复发。
- **修复要按组件改，不按措辞改**：Dify 给的动作面是 `revise its prompt, skill, knowledge, or tools`，并在 Preview 里看草稿、再发布新版本；发布前必须重测同一批代表性用例。
- **有时最优解是收窄而不是加强**：原文 `Sometimes the best improvement is to narrow the agent's scope or hand more requests to a person.` 判据：**当失败集中在超出能力边界的请求上，缩范围比加提示更可靠**。
- **与既有“修因不修症 / 四层上下文”的分工**：那些条管“别用兜底掩盖”和“上下文的哪一层变了”；本条管**行为组件的归属判定与发布前重测**，重叠约 40%，独有增量 >60%。
- **提升层**：工作流（缺陷分诊到组件）/ 可复用 Skill（五组件分诊表+发布前重测清单）。触发词：source of the problem、knowledge/instructions/skill/tools/permissions、no error but wrong answer、retest before publishing、narrow scope or hand to human。

> 学习轮/来源条目共 208 节，原文已整段下沉 `references/knowledge-base.md`（按 `rXXXX` 或关键词检索）；正文只保留常驻操作手册。

## r1222B-2 · 容错不是重试：先分四层故障，再选重试/熔断/检查点/隔离（来源：n8n《How Fault Tolerance Supports Reliable AI Workflows》`https://blog.n8n.io/fault-tolerance/`，2026-11-27，2026-12-10 r1222B 实拉；逐串命中 `what if the component reports success` / `Retrying may produce another plausible mistake` / `Valid JSON doesn't prove that a customer ID exists` / `checkpoints can preserve earlier mistakes` / `fallback models meet the same acceptance criteria` / `Monitor incorrect outcomes alongside execution errors`）

- **★先分清“有备用”与“真容错”**：冗余只是有备件；容错要能检测故障、把工作改道、并让替代件拿到所需状态。高可用允许短暂中断，容错要求穿过故障继续正确运行。两者都要先消除共享单点（两台服务器共用同一数据库，数据库挂了都救不了）。→ 判据：**没有检测+改道+状态转移的“双机”只是摆设**。
- **★按操作选恢复模式，不默认重试**：瞬时故障用有界重试 + 指数退避 + jitter，次数与总等待都封顶；写操作配幂等键，防重试重复已成功动作。持续故障用熔断：连续失败后暂停调用，等待后只放少量探测，熔断打开时必须有显式响应（排队/降级/转人工），不能静默卡住。→ 判据：**重试管瞬时、熔断管持续、检查点管已完成的进度**；三种模式混用会把故障放大。
- **★检查点要能活过它所防的故障，并记录“下一步安全动作”**：只存“处理到哪”不够，要能识别已完成工作和下一安全步骤；检查点本身要持久化到故障域之外。→ 判据：**检查点跟着进程一起死，等于没有**；恢复后先验证保存状态，再继续。
- **★隔离舱按故障风险切资源，不按团队切**：独立 worker pool / 并发上限可防慢 API 拖垮无关流程；但独立队列若仍共享同一内存或数据库连接，保护有限。→ 判据：**隔离边界要覆盖真正会一起耗尽的那一层**。
- **★AI agent 的故障分四层，错误不都报在错误里**：LLM（编事实、误读指令、选错工具；重试可能再给一个“看起来合理”的错答案）；工具/API（超时前已部分成功）；状态（过期记录/上下文腐烂；检查点可能把早期错误一起保存）；安全（检索内容里的恶意指令；权限与审批必须独立于基础设施健康）。→ 判据：**HTTP 200 只证明调用完成，不证明业务动作正确**；静默错误要和执行错误一起监控。
- **★设计容错工作流先定“允许做什么、怎么验成功”**：执行有界（步骤序列/显式停止条件/工具调用、时长、花费上限）；工具契约精确（名称、目的、必填输入、期望输出、敏感参数不由模型控制、最小权限）；结果先验业务规则（合法 JSON 不等于客户 ID 存在、退款金额合规）；在恢复边界保存已验证状态、动作 ID、确认结果，不确定的结果先对账再重放；测试超时/畸形响应/部分成功，fallback 模型必须过同一验收标准，并定义人工升级点。→ 判据：**没验过恢复路径的容错只是纸面设计**。
- **与既有重试/熔断/持久执行条目的分工**：既有条目散落讲 retry/backoff、熔断三态、checkpoint；本条把它们收成**按故障层选模式 + 静默成功验证 + fallback 同验收**的一页判据，重叠约 50%，独有增量 >50%。→ **提升层**：工作流（容错架构选择）/ 可复用 Skill（故障分层与恢复检查单）。触发词：fault tolerance vs redundancy、bounded retry、jitter、circuit breaker open response、checkpoint next safe step、bulkhead、silent success、partial success、valid JSON not business validity、fallback same acceptance criteria。

## r1229C-3 · 坏结果先查 agent 之外的三处：上游节点传了残缺输入、分支路由走错、校验器放行了本该拒的输出；盯住 agent 改提示会修错层（来源：Dify《How to Monitor and Evaluate AI Agents in Production》`https://dify.ai/blog/ai-agent-monitoring-and-evaluation` 118,960B / 14,255 字，2026-12-11 r1229C 本轮实拉；逐串命中 `At the workflow level, tracing should expose the relevant path, inputs, outputs, timing, and failure state` / `The root cause may sit outside the agent` / `an upstream node may pass incomplete data` / `a branch may route incorrectly` / `or a validator may accept an output it should reject`）

- **★workflow 层 trace 必须能看到 path / inputs / outputs / timing / failure state 五样**：少了任一，就只能看见“最后那个答案不对”，看不见它从哪一步开始不对。→ 判据：**没有分步输入输出的记录，agent 就成了唯一的嫌疑人**。
- **★三处 agent 外的故障源按顺序排查**：① 上游节点传了残缺数据（下游 Agent 拿到的是不完整输入，不是它判断错）；② 分支路由走错（该走的没走、不该走的走了）；③ 校验器放行了本该拒的输出（门太宽）。→ 判据：**同一个坏结果，先证明这三处干净，再谈改提示词**；否则改的是接收端，坏的是发射端。
- **★“校验器放行”是一类独立 bug，不是 agent 的幻觉**：原文点名 `a validator may accept an output it should reject`。→ 判据：**发现坏输出绕过了校验，修校验规则（或收紧断言），不是加一句“请不要输出错的内容”**；靠提示词堵门，门等于没装。
- **与 `r1214B-3` 的分工**：那条管 agent 内部五组件（knowledge/instructions/skill/tools/permissions）的归属判定；本条管**agent 之外的上下游与校验门**，重叠约 40%，独有增量 >60%。→ **提升层**：工作流（分步证据定位）/ 可复用 Skill（三处外因排查单）。触发词：root cause may sit outside the agent、upstream node、incomplete data、branch route incorrectly、validator accept output、workflow-level trace、path inputs outputs timing failure state。

## r1230B-2 · 两种“假成功”：空返回让工具失败在 trace 里消失，传输层 200 不代表执行成功（来源：n8n《Production AI Playbook: Audit & trace for AI agents》2026-11-24，`https://blog.n8n.io/production-ai-playbook-audit-trace-for-ai-agents/` 3,886 词，2026-12-11 r1230B 独立重拉；逐串命中 `an empty string gives the agent nothing to report` / `can still report success` / `empty HTTP 200` / `Check the execution status`）

- **★空返回是“静默失败”的源头**：查不到订单的工具返回空字符串时，**执行记录与 span 仍可报成功**；agent 拿不到可陈述的事实，只能猜或沉默。原文要求让工具返回明确文本 **`"No order found"`**。判据：**空结果 / 未命中 / 无权限都要有可读文本**，不能让“没东西”长得像“成功了”。
- **★调用方看到的状态码不是执行结果**：失败发生在最后响应节点之前时，客户端可能收到**空 HTTP 200**，也可能收到 500，取决于版本与用的是 Test URL 还是生产 URL。原文：**`Check the execution status in n8n instead of trusting the curl response.`**
- **★排查顺序固定为三段**：① 看执行状态（成功/失败/等待）；② 看那一步的日志与返回载荷（是否空、是否缺字段）；③ 再看 trace 的时序与失败点。**先看状态码会把人带到错误的层**。
- **与既有条分工**：r1213B-1 管“证据面分工与 item count 会骗人”，r967B-1 管“异步 API 的 200 只是准入占位”；本条补**工具空返回与最终响应前失败这两类假成功**，重叠约 40%，独有增量 >50%。
- **提升层**：工具（返回哨兵文本）/ 工作流（排查顺序）/ 可复用 Skill（假成功清单）。触发词：No order found、empty string success、empty HTTP 200、check execution status、not the curl response。

## r1231A-1 · 自愈提案的三条契约：只由生产失败触发、只交审阅不自动发、越界清单要一并给（来源：n8n《Introducing self-healing workflows》2026-12-01，`https://blog.n8n.io/introducing-self-healing-workflows/`，2026-12-11 r1231A 本轮实拉；逐串命中 `Investigate and draft a fix` / `Never publishes automatically` / `Fix ready` / `Needs attention` / `Could not fix`）

- **★触发面只有生产失败**：手动测试与评估运行不触发自愈——边评估边改流程，等于把“被测对象”和“修”混成一件事，改完说不清是评估还是修复带来的变化。
- **★交付物是审查收据，不是“已修好”**：提案必须附受影响节点的 diff 与“已验证 / 未验证”清单，以 Inbox 审阅形式送达；**绝不自动发布**。
- **三态审阅标签固定**：`Fix ready`（有可审补丁）/ `Needs attention`（有方向但需人补信息）/ `Could not fix`（说清卡在哪）——第三种必须有，否则“做不了”只能靠沉默表达。
- **越界清单是权限问题不是能力问题**：不新建或修改凭据与数据表、不跨项目修、业务规则变更 / 账号过期 / 上游服务宕机一律交人。
- **成本与版本门槛要标出来**：调查消耗该 plan 的 AI credits（自托管用自己 provider token）；该机制自 n8n 2.50.5 预览版起可用。
- **与 r358C / r359A 的分工**：那两条管失败恢复技术与调试手法；本条管“AI 起草补丁时的人机审阅契约与越界清单”，重叠约 40%，独有增量 >60%。
- **提升层**：工作流（自愈流程的人工闸）/ 可复用 Skill（审查收据模板：diff + 已验证/未验证 + 三态）。触发词：self-healing workflows、draft a fix、never publishes automatically、Fix ready、Needs attention、Could not fix。

## r1231B-2 · "模型变笨"先查 harness：压缩阈值换窗口崩塌与静默环境坑
- **★三类 harness 故障长得像能力下降**：turn_mismatch 在长任务上突降、压缩循环失控（runaway compaction）、rollout 停在异常精确的 token 整数结尾——出现任一先查工具链，别先归因模型。
- **★压缩余量按绝对值设，换窗口就塌**：为 1M 窗口设的 65k headroom 挪到 131k 窗口把阈值压到 32k，19 次试验压缩 452 次、72% 时间在压缩、86 次里 41 次超时；清零多余余量才恢复。→ 判据：**余量按窗口比例算，换模型/换窗口后重算阈值，并实测"压缩时间占比"**。
- **★两侧账本口径不一致会静默丢样本**：一次无工具请求被 harness 记成 agent step、采集代理标成 auxiliary，两边错位 → 训练侧拒收约 12% 长任务 rollout，直到对齐 auxiliary step 口径才恢复；跨系统对账必须显式约定"这一步算谁的一步"。
- **★环境故障不响铃，只掉分**：验证器 60s 上限遇上中位 68s、p99 232s 的成功校验 → 负载一高超时从 0 涨到 63%；testbed 未进 PATH 批量报 "No module named pytest"；grader 抛异常不写 reward 文件，坏补丁被静默放过而不是判 0；sandbox 标签超 100 字符导致 704 次 rollout 一步没跑。
- **★落地动作**：长任务回归前先跑 harness 健康三查；任一项不通过，结论只能标"工具链未验证"，不得写成模型性能对比。
- **提升层**：工作流（排障假设清单先 harness 后模型）/ 可复用 Skill（harness 健康三查：阈值是否随规模重算、对账口径是否一致、失败是否都落成显式分数）。触发词：runaway compaction、turn_mismatch、compaction headroom、verifier timeout、silent grader crash。

## r1232C-1 · 轨迹导出包是一份“可交付证据”，不是顺手 dump：审批门+私聊回执+只认“已结算”结果+硬上限（来源：docs.openclaw.ai《Trajectory bundles》`https://docs.openclaw.ai/tools/trajectory.md` 1,668 词，2026-12-11 r1232C 本轮实拉；逐串命中 `Trajectory bundles can contain prompts, model messages, tool schemas, tool results, runtime events, and local paths, so the chat command always runs through exec approval. Approve the export once when you intend to create the bundle; do not use allow-all` / `In group chats, OpenClaw sends the approval prompt and export result to the owner privately instead of posting trajectory details back to the shared room. The room receives only a status notice that distinguishes confirmed, pending, and suppressed private delivery` / `Absolute paths and `~` paths are rejected` / `Native tool results include `success` only for a settled outcome. A tool that is still running or has an unknown outcome omits `success`; it is not recorded as a successful completion` / `model.fallback_step`, including the source model, next model, failure reason/detail, chain position, and whether the chain advanced, succeeded, or was exhausted` / `Each session keeps a rolling 10 MiB runtime window. Global retention removes complete runs older than 14 days, then the oldest remaining runs to target a 512 MiB total` / `persisted runtime records are capped at 256 KiB each` / `workspace paths, replaced with `$WORKSPACE_DIR`` / `A process crash before a flush can lose the pending diagnostic events`）

- **★导出的东西本身就带敏感面，所以导出必须过一次审批，且只能“这一次批准”**：包里含 prompt、模型消息、工具 schema、工具结果、运行时事件、本地路径——原文明确要求单次批准、不许 allow-all。判据：**“分享一段轨迹”等于“分享一次输入与输出”**，先把包里有什么列清再批。
- **★群聊里回执走私聊，房间只收状态通知**：审批提示与导出结果私下发给 owner，群里只发一条状态提示，且要区分 `confirmed / pending / suppressed` 三种私下投递结果。判据：**协作场景的默认是“不把轨迹细节回流到共享频道”**——包括“被抑制”也要让房间知道发生了抑制，否则等于静默失败。
- **★结果码只认“已结算”**：工具仍在运行或结果未知时**不写 success**，也不升级成“成功完成”。判据：**“没有 success 字段”≠“失败”**，读轨迹时要把这两种分开统计，否则会把手上的活当成失败的活。
- **★降级链要记“走到第几环、是否越过、是否耗尽”**：`model.fallback_step` 记源模型、下一模型、失败原因、链中位置与推进/成功/耗尽状态。判据：**多模型降级排障不看最终谁答的，看链在哪一环断的**。
- **★上限与保留是硬数**：单会话滚动 10 MiB 运行时窗口，全局保留“先删 14 天以上的完整运行，再删最旧的直到总量 512 MiB”，单条持久记录封顶 256 KiB，导出接受 SQLite 运行时库最多 50 MiB；工作区路径替换成 `$WORKSPACE_DIR`。判据：**“导全量”要写清截断与替换规则**——被替掉的路径与被丢的旧事件都要在报告里显式标注。
- **与既有条目的分工**：既有条目管“脱敏保留骨架、换掉载荷”和“运行记录十段”；本条补**审批与投递面、未结算结果的语义、降级链字段、容量上限与崩溃丢事件的已知缺口**，重叠约 45%，独有增量 >50%。
- **提升层**：工具（轨迹采集与导出接口）/ 工作流（排障取证与共享边界）/ 可复用 Skill（“先列包内容再批导出”检查单）。

## r1254C-3 · 账本式闭环：入口锁范围、失败回上游、出口三段证据齐了才许出结论（来源：GitHub `aels/redcat`·`README.md`（SHA `5cf01299ebbe7656b3eb5da600db848df1351f4c`，2026-12-12 r1254C 经 GitHub MCP 实拉）；逐串命中 `scope locked` 写前 0 / `RECON <-> ENUMERATE <-> VALIDATE -> EXPLOIT` / `append-only case ledger` / `SHA-256 hashed artifacts` / `every confirmed finding has observation + reproduction + impact` / `no provisional verdicts may remain` / `verify --report`）

- **★入口闸：范围（目标/深度/时间窗/边界规则）一次性锁定前不许任何动作**，锁定后本次会话不可改。→ 判据：**范围漂移是越界最常见的起点**；把它当“执行细节”而不是前置条件，后面所有证据都不可信。
- **★每个观察先写成假设，再用证据判真判假；判假就回上游**（观察↔枚举↔验证 之间留回边），不是继续往下走。→ 判据：**流水线式“这步失败就跳过”会把失败藏进最终报告**；回边才是闭环。
- **★账本 append-only，证据件按 SHA-256 入账**：改过的证据无法冒充原件；每条确认发现必须有 observation（看到什么）+ reproduction（怎么复现）+ impact（影响是什么）三段。→ 判据：**三段缺一即不算确认**；“我觉得有风险”只能进疑似栏。
- **★出口闸：`verify --report` 不通过就阻断结论**；账本里残留任何 provisional 裁决也不许出报告。→ 判据：**结论前先让机器证明证据链完整**，比人自查可靠。
- **★“确认”与“疑似”分两栏**：疑似不进结论段，只进待办段，并写明“缺哪一段证据”。→ 判据：**混栏会把待查项读成已证事实**。
- 与 r1217A-2（共享前提专项证伪）重叠约 40%；独有增量是**入口锁范围、失败回边、哈希账本、出口三段闸、provisional 禁残留、确认/疑似分栏**，>55%。
- 提升层：工作流（闭环顺序）/ 可复用 Skill（账本与报告模板）/ 工具（哈希入账与校验）。触发词：scope locked、回边、append-only、SHA-256、observation/reproduction/impact、verify --report、provisional。

## r1255C-2 · 性能优化只改"慢的那 5%"：按自时间排序、跨边界只一次、每 5 条调用留出防特判，加速必须高过 A/A 噪声带（来源：GitHub `EL4CTEO/fast-anything`·`README.md`（SHA `050988d645f886b129b3c8e7983697af79cd2740`，2026-12-12 r1255C 经 GitHub MCP 实拉；逐串命中 `Rewrite the 5% that's slow` / `total and self time` / `is under 2% of the run is marked "time is in callees/I/O"` / `ports the outermost loop it can, so the app crosses into Rust once instead of millions of times` / `Every 5th call is held out from the agent` / `up to 500 real calls, plus edge cases (NaN, ±infinity, -0.0, empty, non-ASCII, bigger inputs)` / `A/A noise control` / `a failed replay switches that port back to the original` / `Inconclusive exits successfully` / `--calibrate`））

- **★先按"自时间"排序再决定改哪里**：profile 同时给总时间与自时间；一个函数自身代码（含移植会覆盖的 helper）占比 <2%，就标"时间在 callees/IO"，因为数据库、网络与库调用不会被改写加速。→ 判据：**先证明时间花在你能改的代码里，再动刀**；否则优化的是"看起来慢"的函数。→ **提升层**：工具（profile 排序）/ 模型（收益判断）。触发词：自时间、total vs self、callees/IO、2% 阈值、只改热点。
- **★跨边界要一次，不要百万次**：把最外层循环整体移过去，让应用只跨一次语言/进程边界；逐次调用会被序列化与桥接开销吃掉收益。→ 判据：**先问"这次优化跨几次边界"**，再问快多少。→ **提升层**：工作流（外层循环整体迁移）/ 模型（开销结构）。
- **★真实调用 + 边界用例 + 留出调用**：最多 500 条真实调用，另加 NaN、±infinity、-0.0、空值、非 ASCII、更大输入；**每第 5 条调用不展示给改写者**，防止只对见过的样本特判。→ 判据：**留出集是防作弊，不是可选项**；没有留出，等价证明会被"背答案"绕过。→ **提升层**：工具（录制与留出）/ 可复用 Skill（边界用例清单）。
- **★只在"全部用例一致且不更慢"时启用**：任一用例不匹配就不启用；单次调用更慢就保持关闭；保留一个环境变量随时切回原件。→ 判据：**性能优化的第一优先级仍是正确**，"快但偶尔错"不算优化。→ **提升层**：工作流（启用闸门）/ 工具（开关）。
- **★加速必须高过 A/A 噪声带与预算**：同版本跑两遍测噪声（A/A 对照）；录制源过期、重放失败、稳定输出不一致、慢于噪声带且超百分比预算 → 判失败并自动回退；落在噪声带内或原件输出本身不稳 → 判 **inconclusive**（不算失败，也不算通过）。→ 判据：**不设 A/A，就会把机器抖动记成优化**；报告要区分"通过/失败/测不出"三态。→ **提升层**：工具（bench/check）/ 工作流（CI 三态门禁）。
- **★先校准测量工具自身开销**：profiler 有开销时用 `--calibrate` 量化；设备端（如 Android simpleperf）的计时不与主机计时混比。→ 判据：**测得的提升必须先减去测量本身的成本**。→ **提升层**：工具（校准）/ 模型（测量误差）。

## r1282B-3 · 取证/审计类排障按"证据强度×成本"分三档：无 OS 级沙箱不得升档，产物写目标目录之外（来源：同 `cloudflare/security-audit-skill`·`README.md` 的 `Which setup to use` 与 `Choose a workflow` 段，SHA `fb9ea87ae968`；同批 n8n/Pipedream 实拉佐证"只读单 pass 是默认档"；逐串命中 `One read-only reviewer, one pass` / `120-150 agents, 6-9 h` / `It must disable external networking, use a sanitized allowlisted environment, enforce resource limits, and allow writes only to assigned scratch paths` / `an unspecified output directory defaults to ~/security-audit-skill/ /run- ` / `writes inside the target repository only when you explicitly select a directory that version control ignores` / `advise.cjs --repo` reads a repository and prints which steps to run, the estimate, and what to ask the user）

- **★三档按"证据强度换成本"分**：① 单点评审＝一个只读 reviewer、一遍（默认档）；② 变更评审＝CI 内单 pass 只读 reviewer，输出评论/SARIF；③ 深审＝隔离子代理复现 + 覆盖账本 + 独立校验，**120–150 个 agent、6–9 小时**。→ 判据：**默认永远是只读单 pass**，升档必须先说清"要证明什么、为什么单 pass 不够"。
- **★升档有硬前提，缺一项就降档**：深审要求 OS 强制沙箱——禁外网、净化后的白名单环境、资源上限、只允许写指定 scratch 路径。原文写明缺这些"就不能跑"。→ 判据：**没有隔离环境时不是"先跑再说"，而是退回只读档并说明证据等级下降**。
- **★产物不落目标仓**：默认输出到 `~/security-audit-skill/<run>`；只有显式指定、且被版本控制忽略的目录才写进目标仓。→ 判据：**取证会写文件，写错位置就把证据污染成改动**。
- **★只能仓外回答的问题单列移交**：`NEEDS-VALIDATION.md` 把"需要 owner 才能答"的项与仓内已证 findings 分开；开工前 `advise.cjs --repo` 先打印"该跑哪几步 + 估算 + 要向用户确认什么"。
- **与既有条分工**：`r1217A-2` 管账本三段（observation/reproduction/impact）与出口闸；本条管**查多深的分档选择、升档前置条件、产物落点与移交清单**，重叠约 30%。
- **提升层**：工作流（分档与前置检查）/ 可复用 Skill（三档选择表 + 降档说明模板）。触发词：unit review、diff review、six-phase、120-150 agents、OS 沙箱前提、scratch 路径、产物仓外、`advise.cjs`。
## r1285C-1 · 认证失败要按「状态桶 + 稳定原因码」分诊：过期不等于要重新登录，配额耗尽也不是掉登录（来源：OpenClaw `auth-credential-semantics` 正文 75,855 字符，2026-12-13 r1285C 实拉；逐串命中 `Credentials rejected and takes precedence over expiry information` / `Provider-reported quota exhaustion and temporary rate-limit errors remain usage or connection results, not sign-out instructions` / `Externally managed credentials remain identified as such` / `reasonCode`；全库 `reasonCode` 0 命中）

- **★结果先分桶再读原因码**：状态桶固定为 `ok / auth / rate_limit / billing / timeout / format / unknown / no_model`，未进模型调用的检查另带稳定 `reasonCode`（`missing_credential`、`expired`、`refresh_failed`、`unresolved_ref`、`ineligible_profile`、`no_model` 等）。→ 判据：**只报"失败"无法分层修**；先看桶，再看码。
- **★OAuth access-token 过期 ≠ 登录失效**：token 到期只说明短期令牌过期，页面不得由此推断需要重新登录；只有"缺少 OAuth 凭据"才显示 Sign in again；刷新标记但结果不明时只能说 Sign-in unavailable。→ 判据：**别把"token 过期"直接翻译成"让用户重登"**，那是两种修复动作。
- **★提供商拒绝优先于过期信息**：`Credentials rejected and takes precedence over expiry information`。→ 判据：**同时出现两种信号时按更硬的那个分类**，避免用户白重登。
- **★配额耗尽与限流是"用量/连接"结果，不是登出指令**：`remain usage or connection results, not sign-out instructions`。→ 判据：**限流报错不要触发换账号**，先降速或换时段。
- **★外部托管的凭据不能因为"别的工具在管"就判健康**：`Externally managed credentials remain identified as such`。→ 判据：**托管来源要单独标出**，健康判定只认本地证据。
- **与 `r1283B-3`（来源链三档）、`wb-harness-audit` r1285A-2（壳选择）分工**：那条管记忆来源可信度、A-2 管壳怎么选；本条管**运行时凭据失败的诊断分类**，重叠 <20%，独有增量 >75%。→ **提升层**：工作流（故障分诊表）／可复用 Skill（桶+码对照）。触发词：status bucket、reasonCode、token expired vs sign-in、quota exhaustion、externally managed。

## r1286B-2 · 安全重启是「先预检、排空再合并一次」，超时强制；手动信号已换成 SIGUSR2（来源：OpenClaw《Restart and supervision》`docs.openclaw.ai/cli/gateway/restart-and-supervision` 290,446 字符，2026-12-13 r1286B 实拉；逐串命中 `--safe asks the running Gateway to preflight active work and schedule one coalesced restart after that work drains` / `The wait is bounded to 5 minutes; when the budget expires the restart is forced` / `--safe cannot combine with --force or --wait` / `Manual restart signals now use SIGUSR2` / `records running root sessions and aborts work promptly rather than waiting for active replies to finish` / `Queued heartbeat wakes settle as gateway-draining`；全库 `SIGUSR2` 仅 2 处旧记）

- **★`--safe` 的语义是「预检 + 排空 + 只重启一次」**：它让**正在运行的服务自己**先检查活跃工作，等工作排空后**合并调度一次重启**；等待有界 **5 分钟**，超预算就强制重启。→ 判据：**重启不该撞上正在跑的活**，批量改配置后也只该重起一次。

- **★三个重启参数互斥**：`--safe` 不能与 `--force` 或 `--wait` 同用；`--skip-deferral` 只能配 `--safe`（跳过排空闸）。→ 判据：**"安全"和"立刻"是两种意图**，同时给等于没定义。

- **★手动重启信号换成 `SIGUSR2`**：`SIGUSR1` 现在启动 Node inspector，**不再重启**；更新脚本里发旧信号只会静默不生效。→ 判据：**信号语义变了要扫脚本**，优先用服务感知的 `gateway restart`。

- **★提交关停后不再等回复，而是标记待恢复并快速中止**：`Once shutdown commits, the Gateway records running root sessions and aborts work promptly rather than waiting for active replies to finish`；队列里的心跳唤醒结算为 `gateway-draining`，**不能在排空中的运行时里再开一回合**；正在跑的唤醒被中止，只有正在写的最终回复保留很短的持久化宽限。→ 判据：**"优雅关停"= 记下待恢复 + 尽快中止**，不是无上限等模型写完。

- **★服务加载或 PID 存在都不等于在服务**：这条留给下一条（`wb-harness-audit` r1286B-3）展开；此处只记：`--safe` 需要能确认"活着的服务主"，确认不了就不动进程。

- **与 `wb-execute-discipline` 的 SIGUSR2 旧记、`ei-reliability` 的 gateway 重启补跑分工**：旧记只记"信号名"，`r1240C-2` 管启动期重排与补跑；本条补**安全重启的三段语义（预检/排空/合并一次）与关停时的中止策略**，重叠约 30%，独有增量 >65%。→ **提升层**：工作流（改配置后的重启姿势）／工具（信号与互斥参数）／可复用 Skill（重启检查单：谁能确认服务主 → 排空预算 → 只重起一次）。触发词：--safe、coalesced restart、5 minutes forced、--skip-deferral、SIGUSR2、SIGUSR1 inspector、gateway-draining、abort rather than wait。

## r1292A-1 · 把修复外包给编码 agent：给预算、用指标判改进、认“退出≠修好”（来源：OpenClaw `cli/triage` 正文 13,046 字符，2026-12-13 r1292A 实拉；逐串命中 `bounded repair prompt` / `A successful agent exit does not change the original updater failure into a successful update` / `using the number of error findings to measure improvement` / `Updates using --yes, JSON output, or a session without a TTY never start a repair agent`；全库 上述四条均 0）

- **★先收集证据，再交给 agent，而不是让它自己现场勘查**：`openclaw triage` 先产出一份**只读**诊断归档，然后把一段 `bounded repair prompt` 交给本机已装的编码 agent；prompt 里带版本、平台、运行时版本、按优先级排序的 Doctor findings 与 repair hints、归档路径。→ 判据：**诊断与修复要分两段**；让修复者先跑一遍排查，会把同一份环境噪声采两遍，还会让它在坏现场里越改越乱。
- **★预算写死在数字上**：失败记录 ≤ 4 KiB、整个 prompt ≤ 8 KiB、只允许**一个修复回合**、总 10 分钟／单回合 5 分钟／**40 次工具调用**；超了就把安装标记为未修复。→ 判据：**外包修复必须带上限**，否则一个跑飞的 agent 会把你原本还能救的状态改烂。
- **★用可测指标判改进，不用"它说修好了"**：修复回合前后各跑一次 lint，`using the number of error findings to measure improvement`；一开始就健康则直接输出 already resolved、根本不起推理；回合后错误数变多就报未修复。→ 判据：**先定指标再开工**；无指标的"修好了"只是又一条待验证的断言。
- **★成功退出不等于修好**：`A successful agent exit does not change the original updater failure into a successful update`——更新失败场景下，即使 lint 全清也不算成功，必须拿到一次**完成的更新结果**并核对安装包／Git 运行时、findings、网关安装与就绪。→ 判据：**验收看的是被修的那个对象的终态**，不是修复进程的退出码。
- **★一次干净的健康检查不许擦掉失败记录**：`A healthy Doctor check does not erase the failed attempt`；prompt 里保留原错误、前后版本、恢复状态，且排在当前 findings 之前；缺重启裁决时保持 unknown。→ 判据：**证据的时序不能倒**——现在健康不代表刚才没坏，把历史失败留在 prompt 前面，agent 才不会只修表象。
- **★没有终端、用了 `--yes`、或输出 JSON 时，绝不自启修复 agent**：`Updates using --yes, JSON output, or a session without a TTY never start a repair agent`，只留诊断并打印显式 opt-in 命令；交互场景下默认也改成**超时即跳过**（30 秒无回答就打印一条手工下一步），不再"超时即同意"。→ 判据：**自治的默认值必须是"不做"**，让"没人看着"成为最安全的分支。
- **★启动第三方 agent 时要卸掉它的项目级自定义**：Claude Code 用 `--safe-mode` 起，禁用自定义 hooks、plugins、skills、MCP servers 与项目指令，只保留认证与内置工具，避免项目启动钩子（如依赖安装）拖住修复。→ 判据：**修复会话要跑在"干净壳"里**；否则你请来的修理工先被仓库里的钩子改了一遍环境。
- **★给 shell 真路径，给 prompt 相对路径**：诊断归档与打印的交接命令保留真实绝对路径，prompt 里路径显示为相对 `~` 或状态目录；标识符（电话、邮箱、用户/会话 ID、token）在多处一致地替换成**不含哈希的有序占位符**。→ 判据：**脱敏与可用要分两条通道**：人/agent 读的那份脱敏，机器执行的那份保真。
- **与 `wb-debug-loop` 既有"按证据强度×成本分档"条分工**：那条管取证的档位；本条管**把修复外包出去时的预算、指标与验收**，重叠约 20%、独有增量 >75%。
- **提升层**：工作流（外包修复的交接协议）／工具（triage + 编码 agent 的桥接）／可复用 Skill（外包修复检查单：只读归档 → 有界 prompt → 单回合预算 → 前后指标 → 终态验收 → 自治默认关）。触发词：triage、bounded repair prompt、40 tool calls、error findings、successful agent exit、--safe-mode、opt-in。

## r1301C-3 · 遥测要自证：先写 2–4 个“值班会问的问题”，再人为制造一次故障、只用遥测定位（来源：GitHub `addyosmani/agent-skills`·`skills/observability-and-instrumentation/SKILL.md`，SHA `7cfd593d226bf66bdd557a2f248e6f95780d618e`，2026-12-13 r1301C 实拉；全库 `制造故障` 0 / `仅凭遥测` 0 / `先定义问题` 0）

- **★先有问题再埋点**：动手前写下 2–4 个排障时会问的问题（首次成功率、失败原因分布、依赖是否变慢），每个信号必须对应其中一问。→ 判据：**答不出问题的信号是噪声**；先埋后想等于把日志变成垃圾场。
- **★信号按问题选**：指标回答“有没有/多频繁”，trace 回答“时间花在哪一跳”，日志回答“这一例为什么”。→ 判据：**用日志回答聚合问题=每次都要重算**。
- **★相关 ID 在边界生成，入口点要单独打**：同一日志汇被定时器、重放接口、手工 CLI 共写时，相关 ID 只标识“某一次运行”，不标识“从哪进来”；在 run 起点同时写 `entryPoint` 并按同一通道透传。→ 判据：**靠字段相关性反推入口=把归因建立在巧合上**。
- **★告警只报症状，原因进看板**：错误率、p99、队列积压才呼叫；CPU/磁盘/单 pod 重启只上看板。每条告警带三行 runbook（是什么、先查什么、找谁）。→ 判据：**会自愈的告警要删**，噪声会训练人忽略真告警。
- **★验收是“自证”而非“已埋”**：staging 人为制造一次故障，然后**只用遥测**定位到它，不读源码；四个探针——字段结构化可查、指标序列出现且值合理、trace 跨服务无断 span、告警真触发且 runbook 链接可用。→ 判据：**没被故障验证过的可观测性等于没有**。
- **与 `wb-debug-loop` 分工**：那条管“坏了怎么修”；本条管“下次能不能快”，重叠约 20%、独有增量 >70%。→ **提升层**：工作流（可诊断性验收）／可复用 Skill（自证探针单）。触发词：observability、on-call questions、entryPoint、symptom-based alert、runbook、induce a failure。

## r1307A-2 · 判 bug 之前先验两件事：断言与意图；"缺失"常是承重的，指不出显形行就是前提未验证（来源：同上 `NousResearch/hermes-agent`·`AGENTS.md`，SHA `39b574ffeaec19424d348a73d7ec6d9d9a4509e5`，2026-12-14 r1307A 实拉；逐串命中 `Before you call it a bug, verify the claim AND the intent (\`git log -p -S "<symbol>"\`)` / `the isolation is often the design (profiles are islands on purpose)` / `an absence can be load-bearing` / `a fix that cannot point to the line where the bug manifests has an unverified premise`；全库 `git log -S` 0 / `load-bearing absence` 0）

- **★立案三关，任一关不过就不许改**：①**断言关**——能在当前主干上复现，并指出**它实际显形的那一行**；②**意图关**——`git log -p -S "<symbol>"` 查这个符号/这段"缺失"当初是谁、为什么这么写；③**归因关**——补丁要能解释"为什么这行会坏"，而不是"这样写更稳"。→ 判据：**指不出显形行的修复，前提未验证**；说不清当初意图的修复，很可能在拆别人的设计。
- **★"缺失是承重的"**：没有报错、没有校验、没有默认值、没有共享状态、彼此隔离——这些"没有"经常是有意设计（隔离就是目的，不是遗漏）。→ 判据：**把"没有"当 bug 补上，等于拆掉别人故意留的墙**；先问"如果这里什么都不做，系统会怎样"，再问"该不该补"。
- **★重复隔离不是冗余**：两个看起来一样但各自独立的实现/配置/profile，往往是被刻意隔开的（改一处影响另一处才是 bug）。→ 判据：**"合并去重"在隔离面上是风险动作**，先看有没有跨面共享状态的代价。
- **★解释"当初为什么这么写"比解释"现在为什么坏"更能防回归**：意图一旦落成文字（这条日志/这行注释），下次同形态的"疑似 bug"就能直接判非。
- **落地**：排障记录里固定三栏——复现与显形行、意图证据（commit/符号历史）、为何这样补；三栏空一栏就停在"疑似"，不进修复。
- **提升层**：工作流（排障立案前置门）／可复用 Skill（bug 立案三关检查单）。触发词：git log -S、意图核查、承重的缺失、load-bearing absence、显形行、前提未验证、隔离是设计、profile 是有意隔开的岛。

## r1307B-1 · 修复准入：七种"容错机器"一律拒绝，规模必须与错因成正比（来源：GitHub `thedotmack/claude-mem`·`docs/merge-rubric.md`，SHA `c868488939ebcda82ccfb1bd036fda0e380a33e4`，2026-12-14 r1307B 经 GitHub MCP 实拉；逐串命中 `does it correct the logic at the root cause, or does it notice a failure and arrange to survive it` / `A guard's defining property: after it fires, the failure still exists and is now quieter` / `Any module whose line count dwarfs the logic error it addresses` / `the bug must still exist on current main`；与既有「兜底不是修复/缓解不是修复」重叠约 45%、独有增量 >55%）

- **★先把"bug"的定义收紧到可证伪**：bug = **今天真实存在的错误行为**（错输出、丢数据、崩溃、错状态码、永不匹配的路径、从未被传的 flag）。→ 反面清单：功能新增、加固（说不出用户今天撞到的错误行为＝"给没伤的伤口穿甲"）、性能/成本调优、可观测性（**记日志不是修**）、提示词调优（**加强指令是缓解**，且作者通常自己承认"不能消除问题"）、**已被修过的重复修复**（当前主线上不存在＝no-op 穿着 `fix:` 前缀）。
- **★七种"容错机器"，判据只有一句：这段条件是在根因处纠正逻辑，还是察觉失败后设法存活？** 后者一律拒：①**guard**（`try/catch` 记日志继续、永不抛的包装、"best-effort by design"、容忍 N 次后丢弃的计数）——守卫的定义性特征是"触发之后失败仍在，只是更安静"；②**熔断**（失败预算、冷却态、隔离账本、持久重启配额：唯一职责是记住坏到什么程度的**状态**）；③**回退**（X 坏了换 Y、首源空时换次源、真实内容缺时合成占位、在更差输入上继续跑的降级模式）——回退存在本身就是"X 坏了且没人修 X"的承认；④**重试**（当韧性加的重试循环：对确定性失败重试＝慢速失败，对瞬时失败重试＝掩盖使之要紧的那个缺陷）；⑤**fail-open / fail-soft**（优雅降级、永不阻塞、吞掉并告警：错误必须响亮地浮出来，否则下一次排障要付利息）；⑥**自愈**（孤儿清扫、内存轮询回收进程、启动扫进程表、卡死自重启：这些在**生产里管理** bug，而不是把它从代码里删掉）；⑦**截断**（封顶、切片、静默丢数据让症状变小——输出太大/错/重复要修**生产者**；按显式 `limit` 参数在正确位置截断属语义，不算截断）。
- **★允许并鼓励的三种 diff**：**删掉**上面任一项（删一个重试、一个回退、一个静默 catch 是最好的补丁）；把静默容忍改成边界处**响亮的带类型错误**（fail-fast 迁移）；纯正确性（对排序、对路径展开、对引号、对 flag、对操作顺序、对 WHERE 里那一列）。
- **★"第二系统"禁令**：修复必须活在**有 bug 的那个系统里**。新增后台进程/轮询/定时清扫、新增锁/标记/状态文件、与既有路径并排的"backstop"生命周期管理器或恢复模块、**env 变量驱动的备用模式**（保留旧坏行为作逃生舱＝作者自己都不信这个修复）、行数远超它所修的错（一个错误比较不需要 350 行账本来变对）——全部按原样驳回。**测试豁免**：回归测试属于修复本身，不算第二系统。
- **★规模比**：一行错别 ≈ 一行改动 + 测试；一行缺陷夹在 400 行 diff 里，那多出来的 399 行必是七种伪装之一——先指认是哪一种，再拒。半份合格就把那**一半**重提，不接受"整体虽大但大部分是对的"。
- **与既有条分工**：既有"兜底不是修复/缓解不是修复"是口号级判据；本条给的是**可枚举的拒绝清单 + 第二系统禁令 + 规模比**，重叠约 45%、独有增量 >55%。→ **提升层**：工作流（补丁准入评审）／可复用 Skill（修复准入检查单：bug 定义 → 七伪装 → 第二系统 → 规模比）。触发词：merge rubric、guard、circuit breaker、fallback、fail-open、self-healing、truncation、second system、escape hatch、fix scale、no-op wearing fix prefix。

## r1310B-2 · 验收前先把环境归零：不卸旧版、不清缓存，你测的是缓存里的旧包（来源：同上 `docs/release-confidence.md`，SHA `7b6bd06249049075c3ddc7f0a7026f9c77ec8431`，2026-12-14 r1310B 实拉；逐串命中 `Uninstall any existing global version: npm uninstall -g` / `Clear npx cache (optional but recommended): npm cache clean --force` / `Install the preview version` / `Verify version`）

- **★受测环境的身份必须先确定**：卸载既有全局版本 → 清包缓存 → 装目标版本 → **先跑 `--version` 确认装的是哪个**，四步之后才开始验收。
- **★"可选但推荐"的步骤恰恰是最容易骗人的一步**：缓存命中会让"装了新版"变成"跑着旧包"，症状是"改了没生效"式假 bug。
- **★验收轨迹要写版本号**：每份验收记录带被验版本；版本对不上，结论整体作废。
- **判据**：说"我装的是最新版"而不出示 `--version` 输出的，等于没装。→ **提升层**：工作流（验收前置）／工具（安装与缓存边界）。触发词：卸载旧版、cache clean、--version 确认、环境归零。

## r1314C-2 · 缺陷类规则库的写法：一条规则 = 一个真实发过（或差点发版）的缺陷类 + 一条判定问句 + 一条明确边界；判定只看"消费者能不能看出来"（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/defensive-patterns/general.md`，SHA `7bf80d79dc9508167f6d8465fc5cadf4a300a037`，2026-12-14 r1314C 经 GitHub 工具实拉全文；逐串命中 `a class of defect that actually shipped or nearly shipped here` / `The judged condition is whether ...` / `The boundary is ...` / `Surface each independent fact (`timedOut`, `signal`, `exitCode`) on its own` / `A discriminated union or an explicit enum value`；全库 `判定问句` 0 / `正交结果` 0）
- **★规则必须来自事故**：每条写成"这类缺陷真的上线过或差点上线"，规则就是防它复发的那一句。没有事故来源的规则只是风格偏好，会挤掉真正的红线。
- **★每条必带判定问句，且问"审查者能看见的形状"**：不是"你怎么杀的进程"，而是"这几个事实能不能各自独立为真、能不能不进入别的分支就读到"。→ 判据：**问句问不到可见面，就等于没有判据**。
- **★每条必写边界（什么不算、什么豁免）**：如"等失败的超时预算不算依赖时序""只为节奏服务的延迟不算""纯基础设施、无外部输入的在进程内代码不适用"。
- **★正反例成对，并写明"错的在什么条件下才炸"**：`queueMicrotask(()=>{if(!ready)refresh()})` 轻载正常、忙载或批处理变化时丢刷新；`setTimeout(()=>setMounted(true),0)` 等一个从未被排序的渲染。→ 判据：**只写"别这么做"不写"何时会炸"，下一个人照样会写**。
- **★三个可直接套的高发实例**：①**正交结果各自直报**——超时、信号、退出码各自独立暴露，绝不把一个标志塞进另一个分支（"被信号截断"被读成"干净成功"）；②**一个值只承载一个事实**——未知 / 查过为空 / 无法判定用三态判别式，不用一个 `null` 兼表三义；③**时序不承载正确性**——正确性来自具名调用点与显式状态，不来自回调落在事件循环哪一格。
- **★规则绑"消费者跨越的那条边界"，不绑每个函数**：内部 helper 可以抛，公共 API 必须归一（把 provider 抛错 / 结束块 / 包装层缺陷归一成终端 finish 块），让调用方只看公共契约就能说出失败来源。
- **分工**：本技能既有节管复现与定位流程；`wb-tdd` 管测试准入；本条管**缺陷类规则的写法与判定问句库**。→ **提升层**：模型（判据化）／工作流（评审问句）／可复用 Skill（"事故→判定→边界"三段式规则模板）。触发词：defect class、judged condition、boundary is、orthogonal outcomes、timedOut/signal/exitCode、one value one fact、timing does not carry correctness。
## r1315A-3 · 宿主会改写你的命令：跨平台语义陷阱与 EDR 静态评分（来源：GitHub `stablyai/orca`·`docs/agents-md-refs/cross-platform-support.md`，SHA `955b4a7beb1d9bbacfcb89851b73cc55df0abe1b`，2026-12-14 r1315A 经 GitHub 工具实拉全文；逐串命中 `--shell picks the shell a terminal is; --command is typed into whatever shell the host spawned` / `MSYS rewrites the /c` / `under --, wsl.exe expands $name in every argument` / `behavioural EDR scores each of those, and being signed does not clear them` / `the interactive login shell prints the distro banner to stdout` / `Never hardcode e.metaKey`；全库 `EDR` 0 · `ExecutionPolicy Bypass` 0 · `EncodedCommand` 3（均在守卫 deny 清单，非本条语境））
- **★平台差异一律运行时判定**：快捷键不硬编码 `metaKey`（Mac 用 `⌘`、其他用 `Ctrl+`），路径用 `path.join`/`Join-Path`，不假设 `/` 或 `\`；标签也跟着平台换。
- **★"选 shell"和"发命令"是两条通道**：`--shell` 决定这个终端**是什么** shell；`--command` 只是把文本**键入**宿主已经生成的那个 shell。用"选 shell"的方式传命令，会静默多出一层子进程——排障先分清走的是哪条。
- **★命令看起来对、行为不对，先怀疑宿主改写**：Git Bash(MSYS) 面板里 `cmd.exe /c` 的 `/c` 会被改写成路径；`wsl --` 之后的参数里 `$name` 会被展开成空，脚本被悄悄改写；解析 `wsl.exe` 的 stdout 时必须走"捕获式登录壳"，否则 distro 横幅混进输出。
- **★脚本要过 EDR 静态评分**：`-ExecutionPolicy Bypass`、`-EncodedCommand`、每次操作新起解释器、运行期 `Add-Type` 编译，都会被行为评分逐项记账，**签名也不会清除**——优先写成静态、一次性、可读的脚本。
- **落地**：排障清单加一问"这条命令在它真正的宿主里是什么语义"；写 Windows 自动化时先避开上面四种写法，再谈功能。
- **分工**：`wb-execute-discipline` 管作用域与不可逆边界；本条管**命令在具体宿主上的真实语义**。→ **提升层**：工具（跨平台命令构造）／工作流（平台陷阱排查清单）／可复用 Skill（"宿主改写了什么"三问）。触发词：metaKey、Join-Path、--shell vs --command、MSYS /c、wsl $ 展开、EDR 行为评分、Add-Type、login shell banner。

## r1317B-2 · 崩溃恢复是读者的事：持久层只交回物理有效前缀，补尾由恢复方在写所有权下做（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/subsystems/persistence.md`，SHA `73ff865358113648f52848de189b3cad6c7664c2`，2026-12-14 r1317B 经 GitHub 工具实拉全文；逐串命中 `Repair is the reader's job: resume (agent-loop) reads the stored log through its write handle, computes interruptedTurnClosers — missing tool errors, any open step/end, and a synthetic turn/end { reason: { kind: 'interrupted' } } — and appends them through the same handle as an ordinary batch` / `Repair therefore writes only under write ownership` / `a concurrent open(id, 'write') rejects with SessionAlreadyOwnedError instead of racing repair against a live turn` / `Read-only observers ... balance an interrupted cold log with the same closers in memory only, writing nothing back`；全库 `single-writer` 0 · `撕裂` 0 · `turn/end` 1 处属 r1317A-2 的取消原因记账、语境异）

- **★恢复不是"能打开就行"，要补齐三类收尾**：缺失的 tool error、任何 open 的 `step/end`、以及合成的 `turn/end{interrupted}`，按普通批次追加；缺这三样，后续回合会看到"上一步工具没有结果"的幻觉上下文。
- **★补尾只能由写所有权持有者做**：恢复方通过该会话的写句柄补；并发的第二个 write open 直接 `SessionAlreadyOwnedError`，**不是排队等锁**——否则就会与活着的回合抢写。
- **★只读观察者只在内存里配平**：读句柄可以把冷日志配平成可读回合，但**一个字节都不回写**；观察与修复是两条路径，混在一起等于让只读方偷偷改历史。
- **★恢复写入也是"普通批次"**：走同一条 append + flush 通道，不搞特权写入；这意味着恢复动作同样要过 durability barrier，崩在恢复中也不会留下半个补尾。
- **分工**：r1317A-2 管正常路径的取消原因与运行区间记账；本条管**崩溃后修复的归属与写权限**，重叠约 30%。→ **提升层**：工作流（恢复三件套）／工具（写所有权闸门）／可复用 Skill（一问：谁有权补这条尾巴）。触发词：repair is the reader's job、interruptedTurnClosers、write ownership、SessionAlreadyOwnedError、in-memory balancing、no privileged write。

## r1318B-3 · 超时只在“确实在等”的那段计时，自带超时与外部取消分开归因，重试要成为可见的新回合（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/subsystems/llm-streaming.md`，SHA `5746c4d93b8dc68001a2b53a835d41dcd6c4e542`，2026-12-14 r1318B 经 GitHub 工具实拉全文；逐串命中 `The watchdog arms only while iterator next() is outstanding` / `uses one stable signal for the whole request` / `maps its own expiry to TIMEOUT, and keeps an earlier caller abort as ABORTED` / `Both shipping remote adapters expose positive finite streamIdleTimeoutMs with a five-minute default` / `One adapter call is one provider attempt` / `Adapters disable library retries` / `Agent-level recovery opens another durable numbered turn`；全库 `稳定信号` 0；`看门狗` 3 处属运行预算超时叙述、语境异；`ABORTED` 4 处属补位合成输出，语境异）

- **★看门狗只在 `next()` 悬空时上弦**：计时覆盖的是“我正在等下一个事件”，不是整个请求生命周期；拿到事件就解除，下一次等待再上弦。→ 判据：**把整段耗时当流空闲 = 把干活时间误判成卡死**。
- **★一个请求只用一个稳定信号**：超时、取消、失败都通过同一个 signal 传播，不得每次重试/每次等待换一个新 signal（换信号会让下游监听者跟丢）。→ 判据：**信号在请求内变化 = 监听者收到的是别人家的取消**。
- **★自己的到期与别人的取消必须分开归因**：看门狗到期映射为 `TIMEOUT`；调用者先前的 abort 保持 `ABORTED`，不许被后面的超时覆盖。→ 判据：**两种终止混成一个码 = 复盘时分不清“我们太慢”还是“用户不等了”**。
- **★超时必须是一个正的有界值**：远程流给有限空闲阈值（示例默认 5 分钟），不允许“无限等”或 0 值冒充关闭。→ 判据：**没有上界的等待 = 一次网络抖动就永久挂住**。
- **★重试不藏在底层**：一次适配器调用只算一次供应商尝试，库级自动重试关闭；恢复要由上层**开一个新的、持久编号的回合**，让重试在日志里可见、可计价。→ 判据：**底层偷偷重试 = 账单与失败次数都对不上**。
- **分工**：r1317A-2 管取消原因与运行区间记账；本条管**等待期计时、终止归因与重试可见性**，重叠约 25%。→ **提升层**：工具（看门狗上弦条件与终止码）／工作流（恢复开新回合而非库内重试）／可复用 Skill（三问：这段在等吗、谁终止的、重试看得见吗）。触发词：watchdog arms on next()、one stable signal、own expiry TIMEOUT、earlier abort ABORTED、finite idle timeout、one call one attempt、new numbered turn。

## r1323B-1 · 拼写错误必须炸得很响：组合子重抛 fatal，`null` 只留给子级失败；code 由引擎给、退出码分四档（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/subsystems/workflow.md`，SHA `3ff585b05146ff68928e78bde433450507796673`，2026-12-14 r1323B 经 GitHub 工具实拉全文；逐串命中 `The `parallel()`/`pipeline()` combinators RE-THROW fatal errors instead of mapping the item to `null`` / `a typo'd option must kill the script loudly, never dissolve into something that reads as an ordinary child failure` / `The per-item `null` is reserved for child-run failures (a non-`completed` stop reason) and ordinary in-stage script errors` / `the engine reports its code as `WorkflowResult.errorCode`` / `a run that settled as `error` without one ... fails with `RUN_FAILED`` / `when the calling step itself was aborted, the tool runtime's `AbortError` `ABORTED` result applies instead`；全库 `fatal` 24 处均属三桶分类与评分门槛短路，`重抛` 9 处属子进程退出码与跨层归因，`per-item` 12 处属批事务/评测配对，均无“组合子必须重抛 fatal、per-item null 只留子失败”的判据）

- **★组合子不许把 fatal 溶进 `null`**：脚本里的 hook 误用——坏参数、未知或延迟的 `agent()` 选项、超出结构化输出子集的 schema、触顶上限、接缝启动失败、取消——一律抛 `fatal: true`；`parallel()` / `pipeline()` **必须重抛**，不许映射成"这一项返回 null"。→ 判据：**一个拼错的选项溶进项级 null**＝报告里出现"某子任务失败"，人花半天查子任务，其实是自己写错了参数。
- **★`null` 的语义面要收窄并写死**：per-item `null` 只表达两件事——子运行没到 `completed`、以及阶段内的普通脚本错误；其余一律走 fatal。→ 判据：**"任何异常都变 null"**＝错误分类退化成"有没有值"，重试/降级全都无从判断。
- **★失败码由引擎给，缺省由消费者补，谁都不许自拟**：fatal 结束时 `WorkflowResult.errorCode` 带上引擎码（如触顶 `AGENT_CAP`）；脚本自身异常或引擎运行时失败（没有码）→ `RUN_FAILED`；`cancelled` → `CANCELLED`；**调用步自身被中止**时以工具运行时的 `AbortError`/`ABORTED` 覆盖。→ 判据：**把"没码"当"成功的一部分"**＝工具层报 `isError` 却给不出可分流的原因。
- **★`stopReason` 是闭集，非 completed 一定带 error**：`completed | cancelled | error` 由引擎拥有、消费者只可穷举；`value` 只在 `completed` 时有意义，非 completed 必须带 `error` 并映射成 `isError` 结果，**禁止把部分输出当成功返回**。→ 判据：**"跑了一半也算完成"**＝下游把残缺产物当成品入库。
- **分工**：r626A 管跨层重抛保留 stage、`wb-artifact-verification` r524C 管致命项短路计分；本条管**组合子对 fatal 的传播义务与 per-item null 的语义边界**，重叠约 25%。→ **提升层**：工具（错误分流与码映射）／工作流（并行阶段别吞错）／可复用 Skill（三问：这是配置错还是子级错、该重抛还是该变 null、失败码从哪来）。触发词：rethrow fatal、per-item null reserved、errorCode engine-owned、AGENT_CAP、RUN_FAILED、CANCELLED、ABORTED、closed stopReason union。

## r1326B-3 · 转换类失败先分四码再谈换后端：unsupported-format / unavailable / invalid-request / output-too-large，对外只给分类不带诊断（来源：deepseek-harness docs/subsystems/office-kit.md，SHA 35fcc126）

- **★四个码回答四个不同问题**：`unsupported-format`＝这个后端根本不支持该输入（如 poppler 收非 PDF）；`unavailable`＝后端跑不起来（请求或兜底项不可用）；`invalid-request`＝引擎拒绝了这次选择/格式/工作表；`output-too-large`＝选出内容超出张数/单张/总量限额。混成一个"转换失败"，排障只能靠猜。
- **★超限不是故障**：图像渲染按张数、单张字节、总字节三重限额；超限报 `output-too-large` 并**按限额裁剪或要求缩小选择**，不是重试。
- **★对外只给分类原因**：尺寸与引擎失败只暴露分类码，**不带内部诊断**；诊断留日志。
- **★排障顺序写死**：先核对请求（格式/选择/限额）→ 再确认后端可用 → 最后才怀疑引擎；**不允许用"换个后端再试"当第一手段**。
- **判据**：把 `invalid-request` 当引擎故障＝永远修不好的重试循环；把超限当失败＝调用方反复重跑同一超大选择。
- **分工**：r1326B-2 管后端选择与不换后端，本条管**失败分类与排障顺序**，重叠约 25%。→ **提升层**：工作流（失败分类驱动的排障）／可复用 Skill（四码判据）。

## r1328A-3 · MCP 失败码先答“结果是否已知”，列表刷新失败保留旧代际：重试前先判这一问（来源：deepseek-harness docs/subsystems/mcp.md，SHA a2a93941）

- **★错误码的第一职责是回答"这次到底做没做"**：server 返回的 `isError` 与请求本身失败都统一抛 `McpToolError`，但 code 区分结果已知/未知——`MCP_TOOL_ERROR`（server 说这次失败了，结果已知）、`MCP_CONNECTION_CLOSED`（连接中途断，结果未知）、`MCP_TIMEOUT`（等超时，结果未知）。
- **★未知一律当"可能已执行"**：连接断/超时这类结果未知的失败，重试前必须先想副作用；只有结果已知的失败才允许直接重试同一请求。
- **★刷新失败保留旧代际，不空掉工具集**：工具列表刷新（legacy 通知或现代订阅触发）失败时，**沿用上一版工具代际**；不会因为一次发现失败让调用方面对一个空工具箱。
- **★富内容不支持要出文本诊断，不静默丢**：图像走附件面，其他不支持的富内容生成显式文本说明；策略失败与被替换结果仍以工具注册表为准，不由 MCP 客户端改写。
- **判据**：把所有失败都当"没执行" ⇒ 重放写操作；刷新失败就清空工具 ⇒ 一次抖动引发连锁不可用。
- **分工**：r1326B-3 管转换类四码，r1323B-1 管致命错误重抛，本条管**MCP 失败码的"结果已知性"与发现失败的回退代际**，重叠约 20%。→ **提升层**：工作流（重试前的副作用判定）／工具（发现失败不降能力）。

## r1328B-1 · 拒绝≠故障：先用 runner 失败规则剥掉“命令根本没跑”，再用本后端自己的 denial 方言判拦截（来源：deepseek-harness docs/subsystems/sandbox.md，SHA 24c6a358）

- **★两类失败必须先分家**：runner 失败 = 沙箱在自己的外壳里就挂了，**被包的命令根本没执行**；denial = 沙箱正常工作、把某次文件效果拦住了。两者的处置完全不同：前者是基础设施故障，后者是边界生效。
- **★判 runner 失败要三件套，退出码不单独作证**：① 非零退出（若规则给了 `allowedExitCodes` 就用它收窄）；② 先按**整行精确相等**（大小写不敏感）剔除 `informationalLines`，良性 runner 提示不能自己证明失败；③ 在剩余 stderr 的**单行内**匹配 `fatalSignatures`（大小写不敏感）。仅凭退出码永远不能判定 runner 失败。
- **★denial 只用本后端的方言，绝不取并集**：`denialSignatures` 是选中后端自己吐的字符串（bwrap 只读绑定下是 EROFS 文本、Landlock 是 EACCES、Seatbelt 是 EPERM）。用跨后端并集去匹配，会把"这个后端从来不会产生的拒绝"也算成可能，归因直接失真。
- **★分类不重写 stderr**：命中行原样留作错误详情，分类只做判定不改字节——否则用户看到的错误信息被二次加工，复现时对不上原文。
- **判据**：把 denial 当任务失败 ⇒ 反复改命令却永远改不动（边界本来就不许）；把 runner 失败当 denial ⇒ 让人去查权限，实际是沙箱没装起来。
- **分工**：r1326B-3 管转换类四码，r1328A-3 管 MCP 失败码结果已知性，本条管**沙箱两类失败的分诊顺序与方言匹配**，重叠约 15%。→ **提升层**：工作流（失败归因顺序）／可复用 Skill（denial vs runner 双判据）。

## r1329A-3 · 配置写失败只有两类：conflict 可重读重试、rejected 重试无用；且 secret 永不回读（来源：deepseek-harness docs/subsystems/settings.md，SHA 78968880）

- **★每个远程读都强制 `redactSecrets: true`**：标了 `role('secret')` 的字段根本不会随响应回来。所以客户端手里的视图**天然是不完整的**，写侧必须提供"不重述密钥"的路径式编辑（mutate），否则整份 replace 会把密钥写成空。
- **★拒绝分两类，处置相反**：`settings/conflict` = 修订号过期（别人先写了），**重读后重试有效**；`settings/rejected` = 内容/校验不过（provider 拒收），**原样重试永远失败，必须改内容**。
- **★provider 未挂载是第三种独立失败**：不是 conflict 也不是 rejected，重试写操作没有意义，要么等 provider 起来，要么换写入路径。
- **判据**：把三类都当"写失败"塞进同一个有限重试循环 ⇒ 真冲突被重试掩盖成"偶发"、真拒绝被重试放大成"服务不稳"、无 provider 被重试拖成超时。
- **提升层**：模型（失败归因分档）／工作流（重试策略分流）。

## r1329C-3 · 已发出的运行永不重放：取消与断线不回滚已完成副作用，进行中不换注册（来源：deepseek-harness docs/subsystems/exec-host.md，SHA 15974ac0）

- **★只有"还没发出去"的工作可以重连一次**：队列里未发送的条目在连接恢复后允许再试一次；**已经发出的 run 绝不重放**——重放等于把副作用做两遍。连接在第一次调用时打开、关闭后下次调用再开，但在途 run 随连接关闭而失败，不补跑。
- **★取消/连接失败不回滚已完成的副作用**：只能如实报"做了一部分"，不能宣称撤销。
- **★进行中的 run 不会切到同 handle 的新注册**：替换注册只影响之后的 run；否则一次执行会跨两套语义。
- **★与 r1328A-3 的增量关系**（重叠约 45%：都讲"结果未知要先想副作用"）：那一条管 MCP 失败码归类，本条补**重试边界的三种状态**——未发送可重连、已发送不可重放、在途不换注册；后者是前者的执行侧落地。
- **判据**：把断线当"没执行"再发一遍 ⇒ 副作用翻倍；把取消当"撤销" ⇒ 记录与事实不符；把重试当万能 ⇒ 幂等性被悄悄丢弃。
- **提升层**：工作流（重试边界）／模型（结果未知时的推断纪律）。

## r1336B-3 · 错误合成三规则：主因保码、次因附言、无码降级聚合；错误码空间开放必须容忍未知码（来源：同上，SHA 647fd292）

- **★有码失败叠加 teardown 失败时，保留主因的 `name`/`code`，把 teardown 追加到 message**：否则“进程挂了”会顶掉“查询为什么失败”。
- **★无码失败（如用户取消）与 teardown 一起时，以 `AggregateError` 浮出且不带 `error.info`**：没有码就不伪造码。
- **★`code` 空间是开放的**（provider 与消费者都会加码），消费者**必须容忍不认识的码**，并用 `code` 路由而不是解析 message 文案；底层错误保留自己的码并**加操作数前缀**（如 `FS_NOT_FOUND` → LSP 侧仍是该码，message 前缀标明操作）。
- **判据**：把外层 teardown 当主因 ⇒ 真因被替换、监控指标指向错误组件；用 message 前缀判类型 ⇒ 服务端改一句文案就全线失灵。
- **提升层**：工具（错误合成与码路由）／可复用 Skill（主因/次因判定）／工作流（告警归因）。

## r1336B-4 · 只读查询才允许“换新进程重试一次”，条件是干净退出；路径相对化只认 provider 给的权威工作区 URI（来源：同上，SHA 647fd292）

- **★重试谓词是两个而不是一个**：传输类失败（启动失败／服务退出／协议破框／消息超限）**且旧进程干净 teardown**，才对**只读**查询在新进程上重试一次；写操作一律不重试（与 r1329C-3“已发出的 run 不重放”一致）。
- **★相对化位置必须用 `resolvedWorkspaceUri`**：那是 provider 归一化后的工作区 `file:` URI；拿请求里的根（可能经符号链接、可能不同平台）套宿主路径规则，会把工作区内的文件算成“工作区外”。
- **判据**：按“失败了”就重试 ⇒ 脏退出的残留被复用、副作用被再做一遍；用请求根算相对路径 ⇒ 符号链接下凭空产生越界判定。
- **提升层**：工作流（重试谓词）／工具（权威坐标）。

## r1337A-1 · 失败是结果对象上的字段，异常通道只留给"调用方用错契约"；八类失败正交且各归其位（来源：deepseek-harness `docs/subsystems/ptc-runtime.md`，SHA `7c02957e8c54f9b7eff5ec2b7790449bdf85e5dc`，2026-12-15 r1337A 经 GitHub 工具实拉全文；逐串命中 `An error is a FIELD on a resolved result, never a rejection of run()` / `reporting a failed program is the caller's job, not an exception path` / `only Service Definition contract misuse rejects, with PtcRuntimeError` / `a budget expiry is not an exception, an abort is not a timeout, and a substrate death (e.g. OOM) is neither`）

- **★两条通道各管一类事**：**被调用对象的失败**（程序抛错/解析或转换失败、超预算、超输出上限、非法控制流量、沙箱起不来、执行基质死亡）一律作为**已 resolve 结果上的 `error` 字段**返回；**只有调用方违约**（请求形态不合法、请求了 provider 不支持的选项、Service Definition 误用）才 reject。→ 上层拿到的每个 `run()` 结果都可直接决策，不必先猜"这次是不是抛了"。
- **★八类 `kind` 不许合并**：`exception` / `timeout` / `abort` / `worker-exit` / `invalid-output` / `output-limit` / `protocol` / `sandbox-unavailable`。**与 r1314C-2 的分工**：那条要求"超时/信号/退出码各自直报"（形状层）；本条补**归属层**——输出非法、输出超限、协议违例、沙箱不可得**不属于上面任何一条**，硬塞进 `exception` 会让重试策略与告警归因全错（重叠约 35%，独有增量 65%）。
- **★`message` 的用途是回喂模型自纠**（`suitable for feeding back to a model to self-correct`）：失败文案是给模型的输入，不是给日志的修辞——写清"哪条预算、哪个上限、哪个选项不被支持"。
- **判据**：把"算太久"塞进异常通道 ⇒ 上层无法区分超时与算错、重试与降级都做错；把 `invalid-output` 当成功 ⇒ 下游拿渲染后的字符串冒充真值；只报"失败"不报 kind ⇒ 监控只能看总量。
- **提升层**：工作流（重试/降级/告警决策）／工具（结果契约与异常边界）／可复用 Skill（失败通道划分判据）。

## r1341C-1 · 插件五概念骨架：服务按 key 认领、依赖用 inject 声明、注册即可逆效果（来源：deepseek-harness docs/cordis-primer.md，SHA 2e5a48745cf9）

- **★插件是“实现 Service 的对象”**：可以是有 `inject` 与 `apply(ctx)` 的函数，也可以是生命周期被 Cordis 挂进当前上下文的 `Service` 子类——形态不同，契约同一个。
- **★上下文是服务仓库**：一个服务从上下文里认领稳定键 `ctx.<key>`（`ctx.tools`/`ctx.llm`/`ctx.sessions`），其他插件按 key 查找而不是 import 具体实现。→ 换实现、加装饰、跑测试都不动调用方。
- **★依赖用 `inject` 声明，加载顺序由服务需求表达**：声明了必需服务的插件会一直等到那些服务存在，不靠手工 boot 序列。
- **★注册是可逆效果**：prompt 分节、工具 schema、adapter、provider、listener 都经 `ctx.effect()` 或 `ctx.on()` 装入，使 reload 与 teardown 可预期地回卷。
- **判据**：用手工排序“先起 A 再起 B” ⇒ 顺序一改就白屏；import 具体实现 ⇒ 该能力不可替换、测试必须带全依赖；注册不留 disposer ⇒ 重载后重复注册。
- **提升层**：工作流（插件依赖与启动归因）／可复用 Skill（“按 key 查找、按需求排序、注册必可逆”）。

## r1341C-2 · 五种派发模式是事件公开契约：await 与否、顺序、有无返回值三轴定死（来源：同上，SHA 2e5a48745cf9）

- **★五模式逐项**：`emit` 不 await、按注册序观察、无返回值；`waterfall` 不 await、按注册序、有返回值；`parallel` await、全部并行观察、无返回值；`serial` await、按注册序、有返回值；`bail` 不 await、按注册序直到某个 listener 交出 bail 值、有返回值。
- **★模式属于事件的公开契约**，新事件用 `@mode` 标注，生成目录据此校验“声明”与“派发点”一致——写错模式在文档层就被抓出来。
- **★一个事件只能用与它契约一致的方法派发**：用 `emit` 求结果永远拿不到，用 `parallel` 表达“按序”纯属假设。
- **判据**：靠 listener 注册顺序隐式表达优先级 ⇒ 后装插件永远垫底且不可见；把 `serial` 与 `waterfall` 混用 ⇒ 短路语义与顺序语义互相污染。
- **分工**：`wb-harness-audit` 的多条讲的是“某个具体事件（如 `workspace/session-activity` 准入）怎么用 waterfall 组成可组合询问”，本条讲模式表本身与契约校验，重叠约 30%。
- **提升层**：工具（事件契约与派发方法对应）／工作流（“事件没触发/返回值丢了”的排查第一问）／可复用 Skill。

## r1341C-3 · waterfall 是 around-middleware：不调 next 即短路，只有“必须先跑”才用 prepend（来源：同上，SHA 2e5a48745cf9）

- **★签名与传播**：listener 收 `(...args, next)`；调 `next()` 把可能被包裹的结果交给下一个服务，值经 `next()` 的返回值冒泡；不调 `next()` 直接 return 就是短路。
- **★协作式 listener 的默认写法是“改共享的 request/decision 对象再委托”**；也可以整体替换结果，下游只看到替换后的值。
- **★短路是单决策事件的设计**：拥有决策的 policy listener 可以不调 `next()`；只注解或只观察的 listener **必须委托**，否则后续策略全部消失。
- **★`prepend: true` 只在“必须早于普通注册”时使用**，不是通用优先级手段。
- **判据**：观察型 listener 忘了 `next()` ⇒ 表现为“某些策略时灵时不灵”，且日志里没有任何错误；用 `prepend` 到处插队 ⇒ 注册序语义失效、审计无法解释顺序。
- **提升层**：工作流（策略链排查）／可复用 Skill（“拦截者负责委托、决策者负责短路”）。

## r1341C-4 · Loader 配置插值有明确作用域与时点：config 对插件上下文、disabled 每次 mount 对 loader 上下文（来源：同上，SHA 2e5a48745cf9）

- **★`!!js` 被解析成表达式节点**：只有声明为表达式的片段参与求值。
- **★`config` 的求值时点**：在声明的注入激活之后、对**该插件自己的上下文**（`ctx.serviceName`）插值——所以它能读到刚注入的服务。
- **★`disabled` 的求值时点**：在**每次 mount 决策**时、对 loader 上下文插值——环境变了就重新判定。
- **★Include 保留嵌套 row 表达式直到目标激活**；其余 entry 元数据保持字面（不是模板）。
- **★环境选择插件用 overlay**，不要把环境判断写进每个 entry 的 `disabled` 表达式。
- **判据**：把 `config` 表达式当加载器上下文求值 ⇒ 注入还没激活、读到 undefined；只算一次 `disabled` ⇒ 热重载/换环境后仍然禁用。
- **提升层**：工具（配置插值作用域）／工作流（“插件读不到配置/服务”的两问：作用域对不对、时点对不对）。

## r1341C-5 · 能力按域归插件、拦截走事件、直调走方法；拆卸顺序靠“同一 effect 内”保证（来源：同上，SHA 2e5a48745cf9）

- **★行为按域封装**：工具流水线事件归 `ctx.tools`、模型流归 `ctx.llm`、活体 agent 协同归 `ctx.agents`。
- **★拦截与策略优先用事件，直接能力调用优先用服务方法**：反过来做，后装插件无法参与策略，策略也无法被审计。
- **★每个注册都要 disposer**：从 `ctx.effect()` 返回，或用 Cordis 的 helper 自动给。
- **★拆卸顺序重要时把相关工作放进同一个 effect**：同一 effect 的清理按预期顺序 unwind；散在多个 effect 里就变成“谁先卸载看运气”。
- **判据**：拿服务方法做“策略” ⇒ 拦截点不可组合、不可枚举；用散装 `ctx.on()` 装一个整体功能 ⇒ 半卸载状态（监听还在、provider 已走）。
- **提升层**：工作流（插件分层与拆卸）／可复用 Skill（“事件管拦截、方法管直调、生命周期同一 effect”）。

## r1345B-3 · 判"这是 bug"之前先证主张与意图：隔离常是设计、缺席可能承重、指不出行号就是前提未证（来源：同上；逐串命中 `Before you call it a bug, verify the claim AND the intent (git log -p -S "<symbol>"): the isolation is often the design (profiles are islands on purpose), an absence can be load-bearing, and a fix that cannot point to the line where the bug manifests has an unverified premise` / `Never give up on the right solution`）
- **★两步验证**：**主张**（真能复现吗）+ **意图**（这块为什么长这样）。查意图用 `git log -p -S "<符号>"` 顺历史看它是被谁、为什么加进来的——只看当前代码永远看不出"故意缺席"。
- **★三类"像 bug 其实是设计"**：隔离（各档故意互不可见）、缺席（某段校验或某层封装是承重的，删了才出事）、重复（两处相似是为解耦/独立演进）。
- **★指不出"bug 在哪一行显形"的修复，前提一律算未验证**：定位不到显形点，说明机制还没找到，改完只是把症状挪了个位置。
- **★判据**：报告能写"第 N 行/第 M 步出现 X，期望 Y"才立案；只能写"感觉不对 / 应该更好"的，先降级为待观察，不许直接改。
- **★提升层**：工作流（立案门槛）+ 可复用 Skill（两步验证问句）。触发词：verify intent、git log -S、isolation is design、load-bearing absence。与 r1310B-2（验收前先把环境归零）分工：那条管复现环境，本条管"结论该不该成立"。

## r1346A-1 · 相位即文件：先给 bug 命名阶段，再决定改哪个文件（来源：GitHub `NousResearch/hermes-agent`·`agent/AGENTS.md` 10,559 B，SHA `8602289b4e361852d97b8671488e13181deebfe9`，2026-12-15 r1346A 经 GitHub MCP 实拉全文；逐串命中 `Each phase of an iteration is its own sibling, so a change to (say) overflow handling touches one ~600-line file` / `turn_preflight*` / `turn_response_intake` / `turn_empty_response` / `Find the phase with search_files for def X, file_glob="turn_*.py"` / `INLINE_TOOL_EXECUTORS`；全库 `INLINE_TOOL_EXECUTORS` 0 / `turn_empty_response` 0）

- **★一个阶段一个兄弟文件，改动面是"一个 ~600 行文件"**：一次迭代被切成 preflight（工前闸）→ iteration_prep → request_assembly/api_request → api_call → api_error → response_intake/response_check → empty_response → tool_round/tool_validation → overflow → truncation → context_compaction → recovery/recovery_autorecover → retry_state → stop_gates → liveness → usage → final_response/finalizer/summary。判据：**改"溢出怎么处理"不该动主循环文件**；要动主循环，说明这条逻辑还没从循环里拆出来。
- **★先命名相位，再谈修法**："模型返回空内容"到底算 response_intake（收就异常）还是 empty_response（收进来但空）决定改哪、以及该不该重试——相位判错，修法必错位（与 r1314A-3 的循环层/适配器层之争同源）。
- **★定位靠"符号 + 文件名模式"，不靠通读**：`search_files` 搜 `def X`、`file_glob="turn_*.py"`，先拿到相位文件再读，别在一个 10 万行的 `conversation_loop.py` 里 grep 关键词。
- **★新增工具走注册表，不打 if 链**：agent 级工具（todo/memory 一类）由执行器经 `INLINE_TOOL_EXECUTORS` 表拦截，加一个就是注册一行；写 `if name == ...` 链等于把分发表塞回热路径。
- **★判据**：报告里先写"这事发生在哪个相位 / 哪个文件"，再写根因；写不出相位的，按 r1345B-3 降级为待观察。**提升层**：工作流（定位纪律）+ 可复用 Skill（相位清单）。触发词：phase sibling、turn_preflight、empty_response、response_intake、INLINE_TOOL_EXECUTORS。与 r1345B-3 分工：那条管"该不该立案"，本条管"立案后改哪"。

## r1347B-2 · 注册表发现是"副作用 + 幂等短路"：读之前要显式发现，中途加载必须强制重扫（来源：GitHub `NousResearch/hermes-agent`·`plugins/AGENTS.md`，SHA `fa49dc66c24056d94ee9512f16b5ca0870b6b86e`，2026-12-15 r1347B 经 GitHub MCP 实拉全文；逐串命中 `discover_plugins() runs only as a side effect of importing tools/schemas.py` / `Code that reads plugin state without importing tools/schemas.py first must call discover_plugins() explicitly (idempotent)` / `A non-forced discover_plugins() short-circuits on _discovered: every mid-run load path ... runs discover_plugins(force=True)` / `Never emit that event from an RPC`）

- **★"已注册"是隐式副作用，不是事实**：发现逻辑常挂在某个模块导入上；任何"读注册表现状"的代码没经过那条导入路径，就会看到空表——此时必须**显式调用一次发现**（且该函数要幂等）。
- **★中间态加载走强制重扫**：首次扫描后有 `_discovered` 短路，中途装/启/更/重载插件若不强制重扫，新能力永远不出现。**"装完没反应"多数是短路没绕开**。
- **★激活摘要要按生效时机分级**：钩子立即生效、工具与提示下一会话生效、MCP 服务器要等显式 reload；把这三档混成一句"已安装"，用户必然在下一轮问"为什么没变"。
- **判据**：诊断"插件/技能装了不生效"时，先查发现是否被短路、再看摘要说的生效档位，别先怀疑代码。

## r1348C-4 · 写竞争的"短超时 + 预算 + 抖动"三件套：确定性退避会让所有写者同间隔重试，形成护航（来源：GitHub `NousResearch/hermes-agent`·`apps/docs/content/en/developer-guide/session-storage.md`，SHA `f5c4a2568e9a43f5a9c06ebe7c1091cebf61e3d7`，2026-12-15 r1348C 经 GitHub MCP 实拉全文；逐串命中 `Short SQLite timeout (1 second) instead of the default 30s` / `Time-budgeted application-level retry with random jitter (20-150ms for the first 2s, then 250ms-1s): 20s for routine writes, 60s for transcript writes, 0.5s for observation-only activity writes` / `BEGIN IMMEDIATE transactions to surface lock contention at transaction start` / `This avoids the "convoy effect" where SQLite's deterministic internal backoff causes all competing writers to retry at the same intervals` / `Periodic WAL checkpoints every 50 successful writes (PASSIVE mode)` / `logs a WARNING naming the process that held the lock ... read from /proc/locks`；全库 `护航` 0、`SQLITE_BUSY` 0）

- **★默认 30s 超时是错误默认**：多进程共享一个库时用 1s 超时，把"等"从驱动层挪到应用层——**应用层才知道这次写值不值得等**。
- **★预算按用途分档**：常规 20s、必须成功的转写 60s、只写观测数据 0.5s（观测失败不该拖住回合）。
- **★抖动是必需的**：SQLite 内部退避是确定性的，所有写者会在**同一间隔**重试（护航效应）；加 20–150ms 起步、2s 后 250ms–1s 的随机抖动才能散开。
- **★`BEGIN IMMEDIATE` 把锁竞争提前到事务开始**，别等到提交才失败。
- **★每 50 次成功写做 PASSIVE checkpoint**，防止 WAL 无限增长。
- **★失败要指名持锁者**：Linux 上读 `/proc/locks` 按字节偏移解码（`state.db-shm` 120=WAL 写、121=checkpoint、123–127=读槽；主库 1GiB 待定页=回滚日志 PENDING/RESERVED/SHARED）——**扫打开的文件描述符没用，每个进程都开着库**。
- **判据**：`database is locked` 出现，先查预算与抖动，再查谁持锁。**提升层**：工具（写重试策略）/工作流（并发诊断）。触发词：convoy effect、1s timeout、time-budgeted retry、random jitter、BEGIN IMMEDIATE、PASSIVE checkpoint、/proc/locks、session_persistence_failed:locked。

## r1349B-3 · 回合结束事件直接内联「失败四字段」，别让消费者去拼逐次错误（来源：同上 `observer-hooks.md` 实拉；逐串命中 `Every on_session_end also carries four failure fields` / `failure_class` / `failure_retryable` / `failure_resets_at` / `failure_attempts` / `a closed set (rate_limit, billing, auth_permanent, server_error, overloaded, timeout, context_overflow, ...)` / `A turn that recovers after retries ... has all four null` / `a fallback switch starts a new count` / `Reconnects inside one request ... count as that one request` / `never carry provider response text`）

- **★四字段各管一件事**（闭集）：`failure_class` = 分类器判因，`failure_retryable` = 分类器自己的可重试结论，`failure_resets_at` = 供应商明确给出的限额重置时刻（epoch 秒），`failure_attempts` = **最后失败的那条路由上**发出的失败请求数——含 repair、client rebuild、auto-recovery 等待之后的重试；**切换 fallback 重新计数**；同一请求内的重连（流断了重开、5xx 后改非流式重发）只算一次。
- **★状态组合要读得懂**：重试后恢复（两次 429 后拿到答案）= 四字段全 `null`；重试等待期间被打断 = `interrupted: true` 且无失败类；本地原因失败（进程关停、持久化失败）也全 `null`，此时读 `turn_exit_reason`。
- **★四字段永不携带供应商响应正文**——只有分类名与计数，避免把错误页/PII 带进遥测。
- **判据**：要回答"这一回合到底因何失败、重试了几次"时，**不该让下游把 N 条 `api_request_error` 拼起来算**；结束事件给结论，逐次事件给过程。**提升层**：工具（错误遥测口径）／工作流（失败归因）。触发词：failure_class、failure_attempts、fallback 重计数、恢复后全 null、本地失败读 turn_exit_reason。
## r1349B-4 · 工具生命周期用四态观察值，blocked/cancelled 也必须发 post 事件以闭合跨度（来源：同上 `observer-hooks.md` 实拉；逐串命中 `status is the observer-grade lifecycle outcome` / `ok` / `error` / `blocked` / `cancelled` / `post_tool_call is emitted for blocked and cancelled paths so telemetry plugins can close spans cleanly` / `pre_tool_call ... Before guardrail-approved tool dispatch` / `transform_tool_result ... before the result is appended to model context`）

- **★四态定义**：`ok` 正常完成；`error` 跑了但返回/抛出错误；`blocked` 被 `pre_tool_call` 拦下；`cancelled` 正常完成前被取消。这个 `status` 是**观察级生命周期结果**，不等于工具内部返回值。
- **★被拦下和取消也要发 `post_tool_call`**：否则下游跨度永远开着，轨迹里出现"调了但没结束"的幽灵调用；`post_tool_call` 必须覆盖派发、取消、拦截、出错四条出口。
- **★钩子边界三段要一致**：`pre_tool_call` 在 guardrail 放行之后、派发之前；`post_tool_call` 在派发/取消/拦截/出错之后；`transform_tool_result` 在 `post_tool_call` 之后、结果进模型上下文之前——**这是唯一允许改结果内容的窗口**，观察者不许在这里改。
- **★身份字段贯穿**：`tool_call_id`（供应商给的 id，有才给）、`turn_id`、`api_request_id`、`session_id`、`task_id` 五个都要带上，才能和 provider 事件、回合事件对上。
- **判据**：轨迹里工具调用"有开始没结束"⇒ 先查 blocked/cancelled 路径有没有发 post；想把"被策略拦下"记成"工具报错"⇒ 归因会错到工具侧。**提升层**：工具（工具遥测）／工作流（守卫与观测协同）。触发词：status 四态、blocked、cancelled、闭合跨度、transform_tool_result 窗口。

## r1349C-1 · 「空转三连」是独立失败类 incomplete_response：先判不完整再切源，吃光预算只给一次有界 grace（来源：GitHub `NousResearch/hermes-agent`·`apps/docs/content/en/developer-guide/agent-loop.md`，SHA `296e3da51e4e664c2240d06f0eac9c8fdde0abac`，2026-12-15 r1349C 经 GitHub MCP 实拉全文；逐串命中 `A Codex Responses turn that stalls on reasoning-only output (three consecutive continuations with no visible text or tool call) also fails over to the next fallback with reason incomplete_response` / `if the stall consumed the iteration budget, the fallback gets exactly one bounded grace call` / `On 401/403, attempt credential refresh before failing over`）

- **★把"没有产出"单列成一类失败，而不是当成"还没说完"**：连续 **3 次**继续调用后，既没有可见文本也没有工具调用（只有 reasoning）⇒ 判 `incomplete_response`，切下一个 fallback。判据是**可见产出**（text 或 tool_calls），不是 token 数、也不是"还在想"。
- **★空转吃光预算时，新源只给"一次有界宽限"**：已经耗尽迭代预算的空转不允许 fallback 无限续命，只放行一次 grace call；成功就继续，失败就收尾。
- **★鉴权错误先刷凭据再切源**：401/403 走"credential refresh → 仍失败才 failover"，别把可修的令牌问题当模型故障。
- **★辅助任务各有独立 fallback 链**：vision / compression / title 各自配 `auxiliary.*`，主链挂了不影响辅助路径。
- **判据**：日志里"一直在推理、迟迟没有答案"却记成 `timeout` 或"成功" ⇒ 归因错档；判断"这轮算不算跑完"要先看有没有可见产出。**提升层**：工作流（失败分类与切源）／可复用 Skill（空转判据）。触发词：incomplete_response、空转三连、reasoning-only、一次 grace、401 先刷凭据。
## r1349C-5 · 中断即弃响应、并发工具按「原始调用顺序」回插、交互型工具强制串行（来源：同上 `agent-loop.md` 实拉；逐串命中 `runs the actual HTTP call in a background thread while monitoring an interrupt event` / `The API thread is abandoned (response discarded)` / `No partial response is injected into conversation history` / `Results are reinserted in the original tool call order regardless of completion order` / `tools marked as interactive (e.g., clarify) force sequential execution`）

- **★可中断调用是"主线程等、API 线程跑"**：主线程同时等三件事——响应就绪、中断事件、超时；用户发新消息、`/stop`、收到信号都算中断。
- **★中断后丢弃整个响应，绝不把半截塞进历史**：API 线程被弃、响应作废；这样历史里不会出现"说到一半的 assistant 消息"，下一次请求的前缀仍然干净。
- **★多个工具并发跑，但结果按原始调用顺序回插**：完成顺序 ≠ 回插顺序；按完成顺序写会打乱 id 与调用的一一对应，provider 侧直接对不上。
- **★交互型工具（如 `clarify`）强制串行**：它们要等人，混在并发池里会卡住同批其它工具，也会让审批/提问顺序错乱。
- **判据**：并发工具后历史里 `tool_call_id` 与结果错位 ⇒ 回插顺序错了；"用户打断后模型接着半句话往下说" ⇒ 半截响应被写进了历史。**提升层**：工作流（并发与中断语义）／工具（结果回插）。触发词：interruptible call、丢弃响应、原始调用顺序回插、交互型串行、半截不入历史。

## r1350B-3 · 执行型中间件的四条失败语义：`next_call` 恰好一次、前抛继续、后抛保结果不重跑、下游失败不得转成功（来源：GitHub `NousResearch/hermes-agent`·`apps/docs/content/en/developer-guide/middleware.md`，SHA `b4d4174acafaa82741c19791eed57c2b3466a2a4`，2026-12-15 r1350B 经 GitHub MCP 实拉全文；逐串命中 `Execution middleware should call next_call(...) exactly once unless it is intentionally short-circuiting execution` / `If execution middleware raises before calling next_call(...), Hermes treats that as middleware failure and continues with the remaining middleware chain and base execution` / `If execution middleware calls next_call(...) successfully and then raises during post-processing, Hermes preserves the downstream result and does not run the provider or tool a second time` / `Hermes does not convert downstream failure into a successful None result`）

- **★"抛在哪一步"决定后果，三种位置三种语义**：**调用前**抛 = 当作中间件自身失败，链继续、基础执行照跑（不因装饰层坏掉就停摆）；**调用成功后**抛 = 保留下游结果、**绝不重跑**（后处理炸了不能导致同一个工具有副作用地执行第二次）；短路（不调 `next_call`）是唯一允许的"不执行"方式，且必须是有意的。
- **★下游失败原样传播，不许被"翻译成成功的空值"**：把 provider/工具错误折成 `None` 或空结果，会让上层把失败当成功继续走，错误延后到更难查的地方爆发。
- **★链式语义**：多个插件注册同种执行中间件时按注册顺序嵌套成一条链，每层决定是否调下一层——**顺序就是语义**，短路点位置决定后面谁跑不到。
- **判据**：一次工具调用在日志里出现两次副作用 ⇒ 查有没有"后抛重跑"；错误被吞成空结果 ⇒ 查中间件有没有把异常转成 `None`。**提升层**：工作流（包装层失败语义）／可复用 Skill（中间件契约检查表）。触发词：next_call exactly once、raises before next_call、preserves downstream result、no second run、not convert to None。

## r1350B-4 · 同因失败只报一次 WARNING 之后降 DEBUG，插件重载才重置——装饰层不能把日志淹掉（来源：GitHub `NousResearch/hermes-agent`·`apps/docs/content/en/developer-guide/middleware.md`，SHA `b4d4174acafaa82741c19791eed57c2b3466a2a4`，2026-12-15 r1350B 经 GitHub MCP 实拉全文；逐串命中 `A callback that fails the same way on every call (typically a signature naming a field the middleware does not send) is reported once at WARNING — the message lists the fields it does provide — and identical repeats go to DEBUG` / `so a mis-declared middleware cannot flood the log; a plugin reload resets the report` / `a callback without **kwargs receives only the fields its signature names`）

- **★装饰层最典型的故障是"签名点错字段"，它会每次调用都错**：因此第一次报 WARNING（且**把实际提供的字段名列出来**，让人一眼看出该写哪个名字），相同重复降为 DEBUG，**插件重载时重置**才开始重新提醒。
- **★与 fail-open 的分工**：r1349B-1 那条管"失败不能挡住主流程"，本条管"失败不能刷屏"——两条合起来才是可用的装饰层：既不中断，也不淹没。
- **★签名容错规则顺带定下**：回调不带 `**kwargs` 就只收到签名点名的字段 ⇒ 载荷以后加字段不会破坏旧回调，但**加了字段而回调没改签名，就永远收不到**——这正是"同因失败"的来源。
- **判据**：日志里同一条错误刷了几百行 ⇒ 缺"一次 WARNING + 降级"；改了签名仍收不到新字段 ⇒ 没写 `**kwargs`。**提升层**：工作流（日志降噪）／可复用 Skill（回调签名纪律）。触发词：reported once at WARNING、identical repeats to DEBUG、plugin reload resets、fields it does provide、**kwargs。

## r1352A-3 · 压缩失败冷却按失败类分梯：超时停摆 60→300→900 秒，输出截断单独计数（来源：GitHub `NousResearch/hermes-agent`·`apps/docs/content/en/developer-guide/context-compression-and-caching.md`，SHA `a338d3e786870e261693cf81d7c2d7c21f43a4c6`，2026-12-15 经 GitHub MCP 实拉全文）

- **★冷却阶梯按同一类失败累计**：超时与停摆共用一个计数器，`60s → 300s → 900s`（且不短于配置的摘要超时）；`finish_reason=length`（输出撞上限、原文仍完整）**单独一个计数器**走同一组台阶——否则"后来才到的异步委派完成"会每 30 秒重发同一条注定被截断的请求。
- **★其余失败类保持平频 30s**：JSON 解码失败、流被关、空内容属确定性／环境类，30 秒平冷却即可，不要跟着升梯。
- **★冷却要落 `state.db`**：进程重启后仍然生效，避免"重启即重置重试节奏"。
- **三条路可绕过冷却但各有边界**：手动 `/compress`（force，顺手清冷却）；同回合 `fallback_chain` 换路由重试（被取消的主路由自己的停摆冷却不得压住它）；provider 证明溢出（见下条）。
- **判据**：日志里同一会话每 30 秒一条摘要失败 ⇒ 缺按类计数；重启后立刻又炸 ⇒ 冷却没落盘。**提升层**：工作流（重试节奏）／工具（冷却表）。

## r1352A-4 · 反复停摆降到确定性摘要；持续过载三次后才允许有界丢中段（来源：GitHub `NousResearch/hermes-agent`·`apps/docs/content/en/developer-guide/context-compression-and-caching.md`，SHA `a338d3e786870e261693cf81d7c2d7c21f43a4c6`，2026-12-15 经 GitHub MCP 实拉全文）

- **★第二次停摆不再等 LLM**：同一轮里停摆类失败已 ≥1 时，重试阶梯最后一格是"跳过摘要 LLM、写静态兜底摘要"，仍走同一套 lease／fence／watermark 提交流水线——而不是"这轮先不压、下轮再撞一次静默流"。每次真正提交压缩会重置阶梯，所以每个压缩周期只给 LLM 路由一次停摆机会。
- **★过载是"中止并保原文"**：摘要调用报 overloaded／at capacity／HTTP 529，且主模型一次性重试也失败 ⇒ 中止压缩、原文一字不动，`failure_class=summary_overload_failure`，等容量恢复后 `/compress` 再试；鉴权、配额、网络、空内容失败同样中止。
- **★但持续过载要降级**：同一会话连续 3 次过载中止后，过载不再算终局，改为提交确定性兜底摘要（`summary_overload_degraded`）——用"有界丢中段"换掉"撑到 `compression_exhausted` 后网关整会话重置"。
- **判据**："每次过载都保原文、最后整段会话被重置" ⇒ 缺持续过载降级；"一停摆就静默丢中段" ⇒ 少了第一次机会。**提升层**：工作流（降级阶梯）／可复用 Skill（失败处置表）。

## r1352B-3 · 缺席检测必配显式状态；调度器要看两条年龄，不是一条（来源：GitHub `NousResearch/hermes-agent`·`apps/docs/content/en/developer-guide/gateway-monitoring.md`，SHA `05cd1fd67be3707ef810895243d8906ce02080ab`，2026-12-15 经 GitHub MCP 实拉全文）

- **★死掉的进程不会自己发 0**：`up == 0`（显式失败）与 `absent_over_time(up[5m])`（整箱消失/停发）必须两条都配，缺席窗口要**大于上报间隔 + collector 重试余量**，否则正常抖动就被判死。
- **★调度器要两条年龄**：`heartbeat_age` 看线程是否还在转，`last_success_age` 看它有没有真的成功过——只看心跳，会把"空转但每 30 秒跳一下"的调度器判成健康。
- **★补跑要单独计数**：滞后窗口折叠后补跑一次，用单调递增的 `catch_up_occurrences` 增量证明"确实补过"，而不是靠日志推断。
- **判据**：告警只有 `up == 0` ⇒ 断电/停发这类最常见故障永远不报；只有心跳 ⇒ 空转算健康。**提升层**：工具（告警口径）／工作流（巡检清单）。

## r1352B-4 · 死亡归因按最强证据排序；证据过期一律报 unknown，不报 ok（来源：GitHub `NousResearch/hermes-agent`·`apps/docs/content/en/developer-guide/gateway-monitoring.md`，SHA `05cd1fd67be3707ef810895243d8906ce02080ab`，2026-12-15 经 GitHub MCP 实拉全文）

- **★上一个生命周期怎么死的，按证据强度排序**：cgroup 内 OOM → 看门狗在高内存压力下杀死 → 看门狗（泛指）→ 主机 OOM → 疑似 OOM（最后一次心跳已 critical）→ unclean → none → unknown。OOM 计数只在"死去那轮的最后心跳 ≤15 分钟"时才比较，且容器/systemd 重启会把 cgroup 计数清零，此时只能降级为主机口径。
- **★过期证据要降级为 unknown**：心跳超过 150 秒没更新，内存压力一律 `unknown`，不能沿用上一次的 `ok`。
- **★看门狗触发当刻不上报，由下一次启动携带**：进程硬退 + emitter 异步，那一瞬的记录发不出去；所以要查"上一次死因"就去下一次启动的 `previous_exit` 里找，而不是等一条永远不会来的告警。
- **判据**：把"没收到告警"当"没出事" ⇒ 硬退类故障全漏；把 stale 指标当当前值 ⇒ 压力判断滞后一整个心跳周期。**提升层**：模型（证据链归因）／工具（生命周期台账）。

## r1396B-1 · 平台的"兜底值"把失败变成不可见：三档策略里只有 Fail Branch 留证据（来源：docs.dify.ai《Handle Errors》`https://docs.dify.ai/en/cloud/use-dify/build/predefined-error-handling-logic.md`，4,400 字节，2026-12-17 r1396B 实拉；逐串命中 `The default behavior. When a node fails, the whole workflow stops` / `The default value must match the node's output type` / `When a node fails, trigger a separate flow to handle the error` / `LLM, HTTP, Code, and Tool` / `When child nodes fail inside loops and iterations, these control flow nodes have their own error behaviors`）

- **★三档的差别不是"停或不停"，是"失败还在不在账上"**：`None`＝整个流程停、拿到原始错误；`Default Value`＝塞备用值、流程继续跑；`Fail Branch`＝拉出一条橙色支路专门处理错误（发通知、换方案、记日志、调备份服务）。→ 判据：**选了 Default Value 就等于把错误对调用方隐去**——用户只看到"稍后再试"，日志里什么都没有；这类节点必须外部再写一条错误记录，否则故障量永远估不出来。
- **★备用值必须与节点输出类型同型**：官方硬要求 `must match the node's output type`（输出字符串就得给字符串）。给错类型不是"更保险"，而是又一个失败点。
- **★策略不是全局开关，按节点类型才有**：现成错误处理只覆盖 `LLM / HTTP / Code / Tool` 四类节点；循环/迭代里**子节点失败有自己的那套错误行为**（父节点的策略不接管）。→ 判据：把"根节点设了兜底"当成"整条链都兜住了"，是评估范围错误；批处理失败要单独看迭代节点的口径。
- **判重**：与 `wb-flow-automation` r1394B-1「Make 五处理器选型（Skip/Resume/Retry/Commit/Rollback）」重叠约 45%（同属策略选型），独有增量 >55%（本条是"证据可见性 + 类型同型 + 按节点/子流作用域"三轴）。与本节「兜底不是修复/静默降级」分工：那两条给判据，本条给**平台里兜底落到哪一行、什么时候算没记账**。
- **提升层**：工作流（错误面评审）／工具（Dify 三档语义）。触发词：Fail Branch、Default Value、error handling、兜底值静默、Loop 子节点错误、输出类型同型。

## r1397A-4 · 错误细节按执行主体分档：自家人看堆栈、外人看固定文案，"无权限"与"不存在"回同一句（来源：docs.langflow.org/authorization，52,400 B，2026-12-17 r1397A 实拉；逐串命中 `Only the flow owner can submit graph data or component-parameter tweaks. A non-owner receives the same not-found response as a caller without access` / `Owner-only execution retains detailed component errors for debugging. Delegated and public execution returns a stable generic workflow error without a component traceback or provider detail` / `Server logs and telemetry keep the original exception` / `Webhook request data is the one trusted server-generated tweak and is mapped only to the published Webhook Component`）

- **★同一个失败要有三张脸**：owner 执行留**组件级 traceback 与 provider 细节**；delegated / public 只回**稳定的通用错误**（不含栈、不含供应商信息）；**原文只进服务端日志与遥测**。→ 判据：对外错误必须是"可复现的固定文案"，识别信息全走日志，别把内部实现透给外部主体。
- **★"不存在"与"无权限"回同一个 not-found**：拒答不确认资源是否存在（防枚举/探测）；代价是排查时只能靠服务端日志分辨这两类。
- **★唯一可信的入参改写是服务端自己生成的**（webhook 请求数据），且只映射到已发布的那一个 Webhook 组件；公开方不能提交图数据或参数微调。→ 判据：凡"调用方能自己写进来的参数"都不许当可信输入。
- **判重**：本节 r1396B-1 讲兜底值把失败**隐去**（错误没了）；本条讲错误**分级可见**（对内留全、对外收窄）＋存在性不泄露，重叠约 40%、独有增量 60%。
- **提升层**：工作流（对外错误面）／可复用 Skill（错误对外口径三档：自用全量、协作通用、公开固定）。

## r1400A-3 · 录制式调试：默认每跑即录、任意停点双向步进、按值判定“哪段不会再执行”（来源：GitHub `Zaneris/passenger`·`README.md`，SHA `b4727aa72a1a4ed75fb0c106b9841a7e946f9861`，2026-12-17 r1400A 经 GitHub MCP 实拉；逐串命中 `Every program you debug records as it runs, with nothing to turn on` / `Step Back and Step Forward walk the calls your code made, with their arguments, return values and exceptions` / `async methods followed across threads` / `about 0.27 µs a recorded call` / `a snapshot point captures a running program's stack and values at a line without stopping it` / `the editor grays the code ahead that the values say won't run` / `with the values its locals will take`）

- **★录制是默认态，不是开关**：一旦在调试器下运行就全程记录每次调用（参数、返回值、异常，async 跨线程照样跟），所以“事后想回看”不需要事先埋点。
- **★回退是双向的**：任意停点都能 Step Back 看“怎么走到这里”，也能 Step Forward 回去——不是重跑一遍，是读已记录的轨迹。
- **★能用值证明的“不会执行”要直接标出来**：按当前局部值把后续不可能走到的代码灰显，并列出各变量将取的值——把“猜分支”换成“算分支”。
- **★不打断的采样点**：`snapshot point` 在某行抓栈与值但不暂停程序，适合高频路径上看现场。
- **★开销要可核**：录制约 0.27 µs/调用，所以可以默认开；只有敏感到这一档才关。
- **判据**：靠“再加一行日志再跑一次”定位 ⇒ 缺的是录制不是日志；复盘时说不清“当时参数是什么” ⇒ 现场没被记下来。**提升层**：工具（录制式调试）／工作流（排障从“埋点”转向“回看”）。触发词：step back、snapshot point、recorded calls、按值灰显、不可达代码。
- **判重**：`wb-artifact-verification` 的“失败瞬间快照/重放判据”管失败现场与重放，本条管**运行期全程记录 + 双向步进 + 按值判定不可达**，重叠 <40%。

## r1400A-4 · （全文已下沉 references/knowledge-base.md 同名小节，r1444A 正文预算下沉）
## r1433A-1·2 · 结算层失败不吞答案、读失败不证写失败（来源：docs.openclaw.ai `codex-harness-reference/timeouts.md` 一手 10,650B；全文见 references/knowledge-base.md 同名节）
- **★三层完成分开**：原生完成／投影持久化／交付是三件事；有完整最终答案就按“降级成功”保住它并退役陈旧写，超时或断连永不升级为成功；结算事件必须报“卡在哪一阶段+耗时+预算”（`turn.settlement_warning`）。
- **★读侧三件降级**：陈旧页可读、失败按调用者隔离（新调用者自带预算与鉴权，旧调用者保持失败）、连续 2 次源失败才起 5s→60s 有界退避；**超时或断连都不证明原生工作已停**。提升层：工作流（完成判定）／工具（只读降级契约）。

## r1444A-1 · 归因结论必须配"空效应对照"：在"该变量不该起作用"的条件下同样强烈，就不是定位而是通用扰动（来源：arXiv 2612.29082《Specific or Generic? Localising Order Effects in LLM Judgements Across Two Cognitive Paradigms》，2026-12-17 提交，4 个开源权重模型 × 2 个认知范式，2026-12-19 r1444A 实拉；逐串判重 `空效应` 0 · `null effect` 0 · `2612.29082` 0）
- **两个范式各配一个理论预测"无效应"的对照**：相似性判断（交换被比较两项）与陪审团判断（辩方证据接在控方陈述之后）；**加了对照，全部结论翻案**——单独看像"干净定位"的干预，在"本不该有效应"处响应同样强；多数"类人陪审团反转"被判定为测量假象（从模型自身评分分布直接读，再用 logit lens/activation patching）。
- **规则**：任何"是 X 导致了这次失败/偏差"的归因，必须附一个空效应对照（把 X 换到不适用场景/去掉 X 的等价输入），对照响应强度 ≥ 主实验的 50% 即判"通用扰动"，归因作废、只能写"与该变量同现"。
- **反例提醒**：只报主实验的"定位成功"最有欺骗性——干预在应无效应处也响应，说明抓到的是全局噪声（采样波动、格式变化），不是机制。
