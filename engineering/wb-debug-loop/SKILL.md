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
version: 1.431.0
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
