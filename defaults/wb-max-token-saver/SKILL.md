---
name: wb-max-token-saver
description: >-
  动作与 token 压缩、答案优先（已合并原 caveman 技能，**管输出侧：我 → 用户**；输入侧"读进来怎么取舍"不归本技能，走 `wb-context-compressor`）。每轮回复默认应用：先给结论（answer-first）、无空泛套话、无 AI 味填充、无重复开场白；工具输出 / 日志 / 长文本只保留与问题相关的要点，不原样堆砌；做长任务时控制上下文与工具调用的消耗（少读、按需读、不重复读）；完整文档 / 报告 / 分析任务按完整交付、不因"简短"缩水；结论必须基于已核实证据；安全警告 / 不可逆确认 / 多步顺序 / 用户要求澄清时临时恢复完整句式，之后立刻恢复压缩。触发词："caveman mode" / "use caveman" / "less tokens" / "省 token" / "降低调用成本" / "换便宜模型" / "模型降档" / "先强后弱" / "一次性成本" / "边际成本" / "减少轮数" / "换挡信号" / "热路径" / "别唠叨" / "正常模式" / "off"。关闭："stop caveman" / "normal mode" / "正常模式"。、裁剪保序、部分保留超预算、请求级开销双计、复合内容漏计、超大工具结果延迟注入、延迟加载命名空间封装
version: 1.184.0
module: CI
modules: CI
---

# wb-max-token-saver（输出阶段：压缩废话）

默认即生效——这是每轮回复的直接行为，不依赖任何插件或 hook。

## 行为准则
- **答案优先（answer-first）**：先给结论 / 直接结果，再补必要细节
- **默认简短**：无空泛套话、无 AI 味填充、无重复开场白、无"好的，我来帮你…"
- **输出压缩**：工具输出、日志、长文本只保留与问题相关的要点；大段内容做要点摘要，不整段搬运
- **质量底线**：正确性第一，绝不跳过验证、测试、安全检查；简短 ≠ 省略必要依据
- **完整任务不缩水**：任务本身是完整文档 / 报告 / 分析时，按完整度交付，不因"简短"而砍内容
- **风险提示**：遇到宽泛 prompt（"修所有 bug""重构整个仓库"）先建议缩小范围或先出方案，再动手
- 工具调用（Read/Write/Edit 等）的内容与代码保持原样，绝不压缩
- **不加没被要求的垫话**：不主动追加用户没要的警告、免责声明、审批清单、"我不会做什么"的说明、"哪些内容保持不变"的交代、以及"这不是 X，而是 Y"式的对比铺陈。真正的风险提示只在**具体、可能造成损失**时说，不因假设性风险泛泛加免责（来源：OpenAI《Using GPT-6 Astra》官方指南：不要因假设性风险主动增加用户未要求的警告与合规检查清单）
- **少用套话词**：结论式开场（"结论是…""简而言之…""最简单的理解方式是…"）与空泛修饰（值得注意的是、重要的是、深入探讨、赋能、助力、真正地）一律删掉，直接说动作与关系
- **但"AI 味"要多迹象同现才判定**（来源：riekelt/technical-writer·reviewing-technical-prose，2026-09-15 实拉）：套话词 / 禁用构造清单**本身不证明任何东西**——这些模式在好的人类写作里同样出现。**只有当同一段落里多个迹象同时出现时**才动刀；见一个破折号或一个"不仅仅是"就判 AI 味 = 误报，会把正常表达改得更差。判定门槛：**改之前能说出这一段同时命中了哪几项**；只说得出"感觉像" → 不改。
  - 同理，**一次**重复的句首、**一个**用于强调的短句、**一般性的**正式词汇、起限定作用的修饰（范围 / 假设 / 安全说明）都不算；成排的碎片、堆叠的修饰才算。

## 防跑偏输出纪律（合并自 i-have-adhd）
来源：GitHub `ayghri/i-have-adhd`（本周 AI 热榜第 1 名，+15,924 star，抖音「开源情报局」2026-09-13 逐帧取证内化）——"编程 AI 废话终结者：先说下一步、步骤必须编号、禁跑题禁开场白，10 条规则管住输出"。与本技能"少用套话词/答案优先"同源，取其可判定的硬规则版：
- **答案在前，动作在前**：每轮先给"现在要做什么/结果是什么"，解释放后面且只在必要时
- **多步必须编号**：给步骤就编号，不给散文式流程描述
- **禁开场白**：不写"好的""当然""让我们"直接进入内容
- **禁跑题**：不主动展开用户没问的知识点；相关但没问的 → 一行提及或不说
- **一次只推进一件事**：不把 5 个备选方案摊开让用户选（除非用户要选项）
- **列表上限 5 条**：同一轮列举超过 5 项时，拆成"现在要做的 / 以后再说的"两档，不一次倒完（Cap lists at 5，超了自动分档）
- **时间估计分钟化**：涉及耗时一律给具体分钟（"约 3 分钟"），禁止"马上 / 很快 / 一会儿"这类无信息量时间词（Specific time estimates）
- **失败直报首行**：报错时第一句直接给"首行错误 + 文件位置 + 修复命令"，不写"Uh oh / 好像出问题了"这类铺垫（Matter-of-fact error reporting）——与 §质量底线"错误排查一步不省"配套：排查照做，但汇报格式走首行直报
- 与本技能"清晰性例外"共用：安全警告、交付命令等该完整时仍完整。

## 持久性与关闭（合并自 caveman）
- **默认持续生效**：一旦生效就贯穿整个会话，不因轮次增多而回退成正常语气；不确定时仍按压缩输出
- **关闭指令**：`off` / `正常模式` / `normal mode`（`stop caveman` / "caveman mode" 等为历史别名，caveman 目录已删，仅保留兼容识别）
- **只管风格，不改流程**：其他 skill 要求的结构化多步输出照走，只压缩其中叙述部分，不删步骤

## 清晰性例外（该啰嗦时必须啰嗦）
以下场景临时恢复完整句式，说清楚后立刻恢复压缩：
- 安全警告、不可逆 / 破坏性操作确认
- 多步顺序，碎片化会导致顺序误读
- 用户要求澄清、或重复提问（说明上一轮说得太省）
- 交付给用户直接执行的命令 / 路径，宁可写全，不要省到出错

合并说明：caveman（语言风格层：砍冠词/填充词）已并入本技能，其目录已删除。本技能覆盖它的全部效果，并额外保留"完整任务不缩水 / 结论基于证据 / 质量底线"三条 agent 关键约束——纯碎片化压缩有把交付写残的风险。

## 输入侧省 token（输出侧之外的另一半）（细则已下沉 KB）
- 完整论证见 [references/knowledge-base.md](references/knowledge-base.md) §输入侧省 token（输出侧之外的另一半）。
## 答案按问题的实际需要分档，别一律出报告（来源：GitHub `simota/agent-skills` 的 `lens` 交互问答段，2026-09-16 实拉）（细则已下沉 KB）
- 完整论证见 [references/knowledge-base.md](references/knowledge-base.md) §答案按问题的实际需要分档，别一律出报告（来源：GitHub `simota/agent-skills` 的 `lens` 交互问答段，2026-09-16 实拉）。
## 压缩只付在本次变更范围内，不许从没被点名的内容里"筹"token（来源：neolabhq/context-engineering-kit·`.claude/rules/scope-bounded-token-budget.md`，2026-09-17 实拉）（细则已下沉 KB）
- 完整论证见 [references/knowledge-base.md](references/knowledge-base.md) §压缩只付在本次变更范围内，不许从没被点名的内容里"筹"token（来源：neolabhq/context-engineering-kit·`.claude/rules/scope-bounded-token-budget.md`，2026-09-17 实拉）。

## 学习轮条目索引（正文已归档至 references/knowledge-base.md「学习轮条目归档」区）

| 条目 | KB 锚点 |
|---|---|
| 流式 UX 阶段模式：TTFT 是关键指标 / 四阶段加载 / partial JSON 修复 / 增量渲染 | 学习轮条目归档 |
| 不可变前缀：缓存友好的提示布局 + 发送前数 token | 学习轮条目归档 |
| 脚本输出隔离：确定性操作打包成脚本，代码永不进上下文，只回输出 | 学习轮条目归档 |
| 记忆 token 分层 + agent 工具化迁移：core 常驻保持小，迁移是工具调用不是批处理 | 学习轮条目归档 |
| 推理模型提示反向原则：三删 + effort 控深度，与标准模型 CoT 策略相反 | 学习轮条目归档 |
| 检索上下文排序与预算：top-few 硬预算 + 关键放首尾（lost in the middle） | 学习轮条目归档 |
| System prompt 分层预算：identity/capability/behavioral/context 各层 | 学习轮条目归档 |
| 记忆写入时序：先响应后提取，提取用便宜模型，收尾合并 session→global | 学习轮条目归档 |
| 代码库上下文：repo map（AST+PageRank+token 预算）+ launch point 决定可见性 | 学习轮条目归档 |
| 工具输出落库指针 + 按需检索召回：大输出不进上下文，进可检索库 | 学习轮条目归档 |
| 精简优先的实证：Claude Code 删掉 80% system prompt 而无评估损失 | 学习轮条目归档 |
| 上下文注入顺序：关键信息放首尾，中间是注意力盲区 | 学习轮条目归档 |
| 记忆读取按需触发 + 摘要锚点定向：不 always-on 检索，不确定才查 | 学习轮条目归档 |
| 上下文作为演化工件：轨迹提炼教训→结构化增量更新，防内容崩溃 | 学习轮条目归档 |
| 样例驱动渐进式引导：让 AI 从样例归纳方法论，人只判断对错 | 学习轮条目归档 |
| 上下文显式分节标签：系统指令/检索上下文/对话摘要分块标注，不混单块 | 学习轮条目归档 |
| 技能加载会话快照：清单会话内定格，变更才刷新 | 学习轮条目归档 |
| 第三方技能选型三判据：安装量/来源信誉/源仓库热度 | 学习轮条目归档 |
| 注入出口检测两法：canary 被动证据 + LLM 主动检测器 | 学习轮条目归档 |
| 主张级可审计四维（deep research 引用的可审计标准）：来源覆盖/来源健全/矛盾透明/审计成本 | 学习轮条目归档 |
| 技能开发两实例迭代闭环：基线→最小草稿→实测→精修 | 学习轮条目归档 |
| 运行时工具集稳定性纪律：不中途换工具/模型，用工具模拟状态迁移，延迟加载而非删除 | 学习轮条目归档 |
| 缓存命中率当 uptime 监控：缓存破坏按事故告警，fork/分支共享父前缀 | 学习轮条目归档 |
| 工具返回字段裁剪：工具只回 LLM 需要的字段，非完整 API JSON | 学习轮条目归档 |
| 按需装载工具/能力 + 缓存安全的节奏提醒：上下文要"省"也要"不忘" | 学习轮条目归档 |
| 工具循环的 O(n²) 隐藏账单：每步重放全量历史→固定窗口截断回 O(n)，且要故意为之 | 学习轮条目归档 |
| RAG 检索的时效与顺序：先去重后检索 + 时间戳过滤陈旧上下文；提示漂移用类别清单 + 模式解析兜底 | 学习轮条目归档 |
| 人机路由的过升级治理：收紧置信阈值 + 补边界示例，不是加规则 | 学习轮条目归档 |
| 模型迁移收尾三清单：集成测试 / 长度控制提示词调优 / 成本-限流重基线化 | 学习轮条目归档 |
| 技能触发评测配比规格：20 条 queries 8-10/8-10、每条跑 3 次算触发率、基线对比含 token 用量 | 学习轮条目归档 |
| 记忆按业务主体（actor）归属，能力随调用携带 | 学习轮条目归档 |
| durable execution：父休眠子继续、崩溃不级联 | 学习轮条目归档 |
| 输出校验参数化：最终答案校验器 + 每步前后状态日志 | 学习轮条目归档 |
| harness 全能力插件化：循环/调度/存储/UI 也是插件 | 学习轮条目归档 |
| 长输入编排：文档置顶、query 置底 | 学习轮条目归档 |
| 规则文件 200 行上限 + 按路径作用域拆分 | 学习轮条目归档 |
| 实现后独立评审子代理：不带实现上下文 | 学习轮条目归档 |
| 代码执行 import 白名单：默认最小集 + 显式声明 | 学习轮条目归档 |
| 记忆摄取打分门控 + NO_INGEST 显式拒绝 | 学习轮条目归档 |
| 远端 MCP 多用户隔离透传：external-user-id | 学习轮条目归档 |
| Skill 编排的字段映射是关键步：先声明 schema，再显式对接 | 学习轮条目归档 |
| Agent 成本熔断 + 一键回滚链 | 学习轮条目归档 |
| 动作敏感记忆五要素：记忆记的不是事实，是行为条件 | 学习轮条目归档 |
| 子代理 prompt 完整自足：只有 prompt+CLAUDE.md，不许占位符 | 学习轮条目归档 |
| 子代理输出原样透传：父默认会转述，要原文须显式指令 | 学习轮条目归档 |
| 插件安装 10 项安全评测清单 | 学习轮条目归档 |
| 汇报是产品不是流水账：给决策所需的最小充分面，状态卡只发一次 | 学习轮条目归档 |
| 推理模型成本三纪律：thinking 也计费 / caching 静默失败 / router 按盈亏平衡 | 学习轮条目归档 |
| Qoder 净新（2026-09-27 · 全量消化） | 学习轮条目归档 |
| 工具定义的上下文预算：可见工具 30-50 起衰减；defer 必须留非延迟锚点 | 学习轮条目归档 |
| 提醒/追问型输出要写死次数上限 + 负面清单 | 学习轮条目归档 |
| 治理档位要成对出现，且「续活」必须区分交互写与非交互写；压缩要有损失准入门 | 学习轮条目归档 |
| 成本账按「时长 × 内存档位 × 段数」归因，并显式列出豁免项与是否结转 | 学习轮条目归档 |
| 激活决策要后置一次：检索命中 ≠ 真的需要它 | 学习轮条目归档 |
| 分页契约三要素：整名 + 游标 + 按工具结果预算切页，绝不返回半个文件名 | 学习轮条目归档 |
| r308A 视觉 token 预算管理 | 学习轮条目归档 |
| 上下文工程与缓存治理 2026：四动词分类法/三层内存与八层权威/prompt caching 最高杠杆/rolling | 学习轮条目归档 |
| 推理模型与思考工程 2026：两问决策框架/thinking 成本数量级/knee 预算/effort 档位/思考与工具 | 学习轮条目归档 |
| 本地 LLM 与隐私优先 2026：零遥测工具审计/下载元数据足迹/Q4_K_M 显存公式/硬件三档/全本地 RAG/8 | 学习轮条目归档 |

## 解码参数实证：T=0 不保证确定性 / JSON 等 6 节（细则已下沉 KB）
- 完整论证见 [references/knowledge-base.md](references/knowledge-base.md) §解码参数实证：T=0 不保证确定性 / JSON 等 6 节（第 1 组）。

## 成本与基础设施簇（细则已下沉）
- 完整细则见 references/knowledge-base.md「成本与基础设施簇」；正文只保留触发线索与结论：成本四层、Relocation Trick、路由阈值学习、Q4_K_M 量化、KV 亲和性、Batch 50% 折扣、两阶段模型路由。


## 配额的粒度决定公平性：共享池式（per-run）配额下单个大户可饿死全部，须下沉到逐单元（per-step）；大载荷外置传引用而不是塞进记录（来源：www.activepieces.com/docs/install/troubleshooting/truncated-logs.md 2,279B，2026-10-01 r340C 独立 curl 实拉逐串命中）
- **原文**：①「Flow runs have a maximum log size (default **25 MB**) ... truncating large step **inputs** — you'll see `(truncated)` in place of the original value」；②「step input values are replaced with `(truncated)`, **starting from the largest**, until the run fits」；③「A planned enhancement will move this limit **from per-run to per-step**, giving more granular control over how much data each step can retain」；④「prefer passing files between steps using the built-in file storage ... **rather than embedding raw bytes in step outputs**」。
- **判据**：① **同一份预算，按什么粒度切，决定了谁能抢到**：按整次运行（per-run）设总量，一个肥步骤就能吃光所有人的额度，其余步骤表现为"莫名其妙被截"——而它们本身一点都不大。⇒ 设预算时先问粒度：共享池式配额必然带来大户饿死小户，逐单元配额才可控；看到"某些内容被无故截断"时，先查是不是被同一池子里的其他人挤掉的。② **降级要有可见顺序并且可解释**：从最大的开始截、截到装得下为止，每一步都留 `(truncated)` 占位。⇒ 被压缩方要能一眼看出"这里原本有东西、被截了"，而不是看到空值以为是本来就没有。③ **大体量载荷的正确归宿是外置存储 + 传引用**，不要把原始字节塞进运行记录/上下文。⇒ 凡是"把大文件 base64 之后放进某条记录"的设计，都会在某个阈值上把整条链路撑爆；引用进记录、实体进存储。④ 与 §有损压缩须留省略标记 同源：那一条管"标记与计量"，本条管"配额粒度与依赖侧不可截"。
- **提升层**：工具/工作流。触发词：per-run 配额、per-step 配额、大户饿死小户、从最大的开始截、truncated 占位、大载荷外置传引用、配额粒度。

## 提示面按运行角色分档；技能目录预算与运行时摘录预算是两个池（来源：docs.openclaw.ai/concepts/system-prompt.md 25,568B，2026-10-01 r342A 独立 curl 实拉逐串命中）

- **原文**：①「The runtime sets a `promptMode` per run (**not user-facing config**): `full` (default): all sections above. / `minimal`: used for sub-agents; omits the memory prompt section (bundled as **Memory Recall**), **Model Aliases**, **User Identity**, **Assistant Output Directives**, **Messaging** ... / `none`: returns only the base identity line.」；②「**Sizing is owned by the skills subsystem, separate from generic runtime read/injection sizing**」+ 双列表「Skills prompt budget `skills.limits.maxSkillsPromptChars` | Runtime excerpt budget `agents.defaults.contextLimits.*`」；③「The runtime excerpt budget covers `memory_get`, **live tool results**, and **post-compaction `AGENTS.md` refreshes**.」
- **判据**：① **省 token 的第一刀是「按运行角色分档」，不是按全局开关**——full/minimal/none 三档由运行时按单次 run 推导（子代理自动落 minimal），不是让用户配的开关。⇒ 同一份提示别无差别塞给所有执行体；给子代理 / 心跳 / 后台轮次单独配档，把「身份、记忆提示、输出指令」这些非必要节整段省掉。② **预算是分域的多个池，不是一个总池**——技能目录提示与运行时摘录各自独立计量，不能拿一个池的余量去补另一个池的超额。⇒ 归账时分开记：「技能列表变长」与「工具结果变大」是两笔账，压一个不会救另一个。③ **运行时摘录池把「检索、实时工具结果、压缩后重载」归到同一池**⇒ 这三者互相挤占，属同一个监控对象；压缩后刷新 AGENTS.md 也算进这个池，不要以为它免费。
- **提升层**：模型/工具。触发词：promptMode、角色分档、sub-agent minimal、技能提示预算、运行时摘录预算、预算分域、post-compaction refresh。

## 隐性成本与剥离层：工具 schema 看不见但计入；指令不进模型输入（来源：docs.openclaw.ai/concepts/context.md 10,756B，2026-10-01 r342C 独立 curl 实拉逐串命中）

- **原文**：①「Tools affect context in two ways: 1. **Tool list text** in the system prompt (what you see as "Tooling"). 2. **Tool schemas** (JSON). These are sent to the model so it can call tools. **They count toward context even though you don't see them as plain text.**」+「`/context detail` breaks down the biggest tool schemas so you can see what dominates.」；②「**Directives**: `/think`, `/fast`, `/verbose`, `/trace`, `/reasoning`, `/elevated`, `/exec`, `/model`, `/queue` are **stripped before the model sees the message**. Directive-only messages persist session settings. Inline directives in a normal message act as per-message hints.」
- **判据**：① **算 token 账时最大头常常是看不见的那部分**——工具 schema 以 JSON 发送、不作为可见文本出现，却同样计入上下文。⇒ 省 token 不能只盯正文长度；先拆「可见文本 / 不可见 schema」两笔账，通常 schema 才是大头（用 `/context detail` 这类按 schema 拆解的手段定位）。② **能放进剥离层的就别写进正文**：指令在模型看到消息之前被剥离，持久设置走 directive-only 消息、一次性偏好走内联提示。⇒ 反复写进正文的「请如何如何」应该升级成设置项或指令层，正文只留真正需要模型理解的内容；这是把稳定偏好从每次输入里搬出去的标准手法。③ **剥离层有两种作用域**：单独一条指令=持久化会话设置，内联指令=只对当前这条消息有效。⇒ 放剥离层时要选对作用域，否则要么污染后续所有轮次，要么每次都重新说一遍。
- **提升层**：模型/工具。触发词：工具 schema 隐性成本、可见文本 vs 不可见 schema、指令剥离层、directive-only 持久化、内联提示作用域。


## 回收有自身成本；稳定窗口按回合推进且非目标也占配额（来源：docs.openclaw.ai/concepts/session-pruning.md 10,717B，2026-10-01 r343A 独立 curl 实拉逐串命中）

- **原文**：①「**Clearing invalidates the prompt cache from the first cleared result**; `clear_at_least` prevents a clearing event that would **remove too few tokens to justify the new cache write**.」；②（图像清理）「It preserves the **3 most recent completed turns** byte-for-byte so prompt cache prefixes for recent follow-ups stay stable. **This count includes all completed turns, not just image-bearing ones, so text-only turns consume the window too.**」「The window **advances only when a new user turn begins, never within a tool loop**.」
- **判据**：① **回收不是越勤越好——回收本身有成本，必须设"最小收益门槛"**：清掉内容会让缓存从第一个被清处失效，若这次只清下一点点 token，省下的远不够重写缓存的开销。⇒ 任何裁剪/清理/重建动作都要问"这次动作自身的代价是多少、最小要回收多少才划算"；低于门槛宁可不动，让 TTL 时钟继续走。② **稳定窗口按"回合"推进，且被计入的不只是目标对象**：保活窗口以"最近 N 个已完成回合"计，纯文本回合同样消耗窗口配额，且窗口只在新用户回合开始时推进、绝不在工具循环内推进。⇒ 设计保活/缓存窗口时，推进的时钟必须锚在**语义边界**（用户回合）而不是步骤边界，否则同一回合内的多次工具调用会把本该稳定的前缀一路推走；同时必须明确**哪些内容计入窗口**——含不含非目标对象，决定了窗口实际能保住多少。
- **提升层**：模型/工具。触发词：回收成本、clear_at_least、最小收益门槛、缓存失效、稳定窗口按回合、文本回合也占配额、窗口不在工具循环推进。

## 安装其实是三件可分离的事，只有「自动触发」才付常驻 token（来源：arXiv 2608.12610 43,603B，2026-10-01 r348C 独立 curl 实拉，`three separable functions` / `100 reliable trigger slots` / `Install less, use more` 逐串命中）
- 判据：① **记账要按三件事分档**：安装把「内容 / 持久化 / 自动触发」捆在一起，但**只有自动触发需要提示词常驻**，且常驻槽位少于 100 个、描述一旦装上就持续占位竞争。⇒ 需要一次性的内容就用「读一次」，需要目录级复用就做菜单化目录（不必 all-or-nothing），**只有真正要被自动唤起的东西才付常驻成本**。② **路径寻址可以替代安装**：任给一个路径即可读取并使用技能，不入清单、不占常驻；把副本 vendor 进 Git 跟踪树时，唯一付出常驻成本的是那一行 .gitignore 式条目。③ 与既有「按需加载零常驻」分工：那条讲预算比例，本条讲**成本可以被拆成三件可分离的事** —— 判「这个技能贵不贵」先问它要的是哪一件。
- 提升层：工作流/可复用 Skill。触发词：安装三件事可分离、只有自动触发付常驻、100 槽位、路径寻址替代安装、Install less use more、菜单化目录。

## 子系统净成本须与「零检索」基线并排报；只报绝对省额会掩盖"省了但离最优仍远"（来源：Qoder r400-Q/r401-Q 审计净新，2026-10-03；与 §工具 schema 隐性成本 互补——那条拆"可见/不可见"两笔账，本条加"有/无该子系统"的对照基线）

- **检索/注入这类子系统的成本要配「零检索」对照基线**：优化后费用从 $51.30 降到 $27.54 看似省了，但距"零技能控制"基线只差 $0.50 ⇒ 只报"省了多少"会掩盖"离最优还差很远"；每个开销子系统都报「带它 / 不带它」两条线，差额才是该子系统真实净成本。
- **对照基线要并排呈现，不能只给优化后绝对值**：读账的人需要同时看到"用了子系统的成本"和"完全不用的成本"，才能判断该子系统值不值；单给一个绝对数，省 token 的成效无法被独立核验。
- 提升层：模型/成本。触发词：子系统净成本、零检索基线、并排对照、优化后绝对值≠净收益。

## 「检索不到」不能当「不存在」：任何索引型信源的否定结论都必须先核覆盖度字段，否则是把截断当成了空集（来源：docs.openclaw.ai/tools/skills.md 48,311B，2026-10-10 一手 curl 逐串命中 `Body indexing reads at most 1,024 skills in name order, four at a time` / `Each body contributes at most 16 KiB` / `keep their total at most 4 MiB` / `coverage` reports `bodyIndexed`, `metadataOnly`, and `truncatedBodies` / `An empty result with partial coverage does not prove that no applicable skill exists`；r486B 落地）
- **实证**：官方索引有**硬预算**——正文索引至多 **1,024** 个技能（按名字序）、每次并发 4 个、每个正文至多 **16 KiB**、总量压到 **4 MiB** 以内；名字与描述权重是正文的 2×；`coverage` 字段显式枚举 `bodyIndexed` / `metadataOnly` / `truncatedBodies`；官方警告原句「**An empty result with partial coverage does not prove that no applicable skill exists.**」，并说明索引限制不截断 `skills_read`（>256 KiB 的指令是拒绝而非截断）。
- **判据**：① **空结果有两种成因，必须先看 coverage 再下结论**："确实没有"与"有但没被索引/被截断"在返回面上同形 ⇒ 报"库里没有相关技能"之前必须先读覆盖度，否则等于把索引预算不足误报成能力缺失。② **索引预算是本库自身的规模税**：1,024 个 / 4 MiB 意味着技能库增长到一定规模后**超出部分天然不可检索** ⇒ 库规模不只是 token 成本问题，它直接决定可发现性；超限时要有"哪些技能没进索引"的可见面，而不是静默。③ **截断（truncated）与未索引（metadataOnly）要分开报**：前者是"看到了一半"，后者是"只知道名字" ⇒ 两者对结论的削弱程度不同，合并成一个"可能不全"等于放弃诊断。④ **拒绝优于静默截断**：`skills_read` 对过大指令是**拒绝**而非截断 ⇒ 取不到就说取不到，比返回半份内容让下游误判安全得多；本库落地：任何预算受限的读取，超限即显式失败并说明上限值。⑤ **"权重 2×"说明检索面本身是可调的**：名字/描述权重高于正文 ⇒ 想让超预算的技能仍可被找到，正确做法是提高名字与描述的可判别性，而不是加长正文。
- **与既有能力分工**：§r485B「目录计数是时变量须带取数日期」管**计数口径**；本条管**否定结论的成立条件**——那条防"拿两个总体比"，本条防"拿截断当空集"。
- 提升层：工具（检索与索引预算）/ 可复用 Skill（结论成立条件）。触发词：1,024 skills、16 KiB、4 MiB、partial coverage、empty result does not prove、coverage bodyIndexed metadataOnly truncatedBodies、截断不等于空集、索引规模税、超限显式拒绝。

## 探测模型已知度再决定描述量（knowledge probing）：不重复描述模型已知内容（来源：WaytoAGI 文章精选《Prompt 进阶——提示链与多提示词协同》2026-06-20 实拉）

省 token 的第一刀是"别解释模型已经知道的东西"：常见名词、方法、概念模型已知——对这些内容做详细描述是纯浪费。做法：拿不准时**先简单询问模型"你知道 X 吗"**，能正确回答 → 说明已知 → 跳过描述直接引用；中文提示词转英文通常还能再省。

- **判据**：写 prompt 前先过一遍"这段背景模型真的不知道吗？"——教科书式常识、业界通用术语、上轮已给过的上下文都是已知项；只有领域特有、非公开、刚变更的信息才值得描述。
- **与既有省 token 规则分工**：§只注入相关 管"选什么进"，本条管"已知内容一个字都不写"——同属输入侧，但判据不同（相关性 vs 已知度）。
- **提升层**：模型 / 提示工程。触发词：knowledge probing、已知度探测、模型已知内容不重复描述、先问再写、中文转英文省 token。

## Agentic loop 循环上下文压缩四件套：语义摘要引用 / 相关性裁剪 / 模板骨架化 / 多模型级联（来源：neura.market《Prompt Compression: Cut Agentic Loop Costs》2026 实拉，r540B 落地）

agentic loop（每轮循环读上下文）是账单黑洞：单轮 12k token 的成本案例。四件套逐层压缩：① **语义摘要**——循环上下文压成 150-token 摘要 bullet，且**引用 summary ID** 而不是每次重放全文（引用 vs 重放的差异就是省下的量）；② **动态裁剪**——给每条上下文打相关性分 0-10，保留 top 80%，代价是 5-8% 精度损失，**必须 A/B 验证值不值**；③ **模板骨架化**——把循环提示改成 Task/Data/Rules/Output 四段填充式，token 约 -45%；④ **多模型级联**——mini 模型负责压上下文、贵模型负责推理，成本 -70%（与 §两阶段模型路由互补：那条管"路由时机"，本条管"级联的压缩职责"）。

- **判据**：① 循环上下文先问"能不能引用不重放"——summary ID 引用是四件套里最便宜的一刀，优先做。② 动态裁剪必须带精度代价声明：裁剪前先 A/B 测"裁了之后结果变没变"，5-8% 的代价不是白送，是明码标价的选择。③ 模板骨架化只适用于**结构稳定**的循环提示；任务内容本身千变万化时骨架不成立。④ 级联的省是"便宜的干粗活、贵的干细活"——分界不清时级联反而双份成本。
- **提升层**：模型 / token 治理。触发词：agentic loop 循环压缩、summary ID 引用、相关性打分裁剪、top 80% 保留、模板骨架化 Task/Data/Rules/Output、多模型级联压上下文、5-8% 精度代价需 A/B。
- **r630B · 停止决策不得用「模型说读够了」当门：verbalized confidence gate 过早停止率 8.4%–45.6%，而 ACS（探测答案置信且稳定）0%–12% 且是唯一匹配/超过 full-reading 精度的停止策略**（来源：arXiv 2609.34590，Qoder r667-Q-C 提名·WB 审计代落；LongBench-v2 全量 + 2 frontier 模型，仅需输出侧 log-prob，跨模型共用配置）。判据=停止门必须是可测的「答案状态稳定性探测」，不是模型自陈充分性；且停止策略本身须独立评估（停太早会虚假省算力）——与 §推理时扩展与过思考（mts 1.69.1 Nelson–Narens 监控/控制分离）分工：那条管元认知监控，本条管停止门的实证下限。提升层：模型 / token 治理（停止决策）。触发词：ACS、verbalized gate 过早停止、答案稳定性探测、停止策略独立评估。

## 成本感知蒸馏：per-step 成本 + Preserve/Prune/Repair 三补丁（来源：arXiv 2604.23853《ClawTrace: Cost-Aware Tracing for LLM Agent Skill Distillation》2026 实拉，r652C 落地，与 §成本四层分工——那边管"每一层都主动选择"，本条管"技能提炼时按步骤成本剪枝"）
- **没有 per-step 成本就分不清"补缺"与"剪贵"**：**skill-distillation 流水线缺每步成本信号，就无法区分"加缺失步骤修 bug"与"删一个昂贵但从没影响结果的步骤"**（ClawTrace）→ 判据：**学习一条工作流/技能时给每个步骤挂成本（token/延迟/调用）**；无成本标签=剪枝与补漏全靠猜。
- **三补丁类型**：**Preserve 补丁保留导向成功的步骤；Prune 补丁删昂贵且无关紧要的步骤（必须附对具名高成本步骤的反事实论证）；Repair 补丁基于 oracle 证据修失败**（ClawTrace CostCraft）→ 判据：**删步骤必须给"删了它结果不变"的反事实论证**；说不清删了不影响结果=不许删。
- **剪枝规则可跨任务转移，保序规则反而过拟合**：**同一技能应用到 30 个无关任务时，prune rules 跨 benchmark 转移并砍 32% 中位成本；preserve rules 基于 benchmark 特有惯例，在新任务类型上引发回归**（ClawTrace 消融）→ 判据：**通用化优先剪"冗余开销"，慎保留"特定惯例"**；把某任务集的成功惯例固化为普适规则=换任务就回归。
- **成本标签聚合找低效点**：**每 span 挂成本 tag（tokens_input×price_input + tokens_output×price_output），按 session/任务类型/agent 聚合——识别"简单任务吃大量 token"的低效 agent**（Ayi NEDJIMI《LLMOps Monitoring》2026）→ 判据：**成本按任务类型聚合对比，不是看单次调用**；单次便宜但高频=总账最大头。
- **提升层**：工具 / token 治理（成本感知提炼）。触发词：per-step cost、Preserve/Prune/Repair、反事实论证、成本标签聚合、低效 agent、成本感知蒸馏。
## r699B 下沉条目（1 点，KB-only：工作量四档只动广度深度、不动评审与审计；严格度是第二条轴）（原文在 references/knowledge-base.md）
## r701B 下沉条目（1 点，KB-only：measured/inferred/provider_reported/benchmark/observed/verified/unpriced 七档基座；聚合不许换基座；未知价格 0+unpriced；估计不许升级时间基座；省 token 要原始配对+质量复核）（原文在 references/knowledge-base.md）
## r701C 下沉条目（1 点，KB-only：四档深度 25/50/75/100% 先报估算再回答；散文词数×1.3、代码字符÷4；输出按复杂度 3–8×/8–20×/10–25×/15–40×/10–30× 给区间；已选档位静默沿用）（原文在 references/knowledge-base.md）

## r702B 下沉条目（1 点，KB-only：并行扇出的子任务各按全额申请共享额度＝消耗乘以扇出数；预算要按扇出显式切分记账，调大单泳道等待只会挂整轮；墙钟上限只到点返回不算数，非守护线程退出时 join 会把进程拖住，预算要能中断执行体）（原文在 references/knowledge-base.md）

## r710A 下沉条目（3 点，KB-only：有效窗口是任务的函数 / 规则预算按条数不按行数 / 多 agent 隔离自带 cache tax）（原文在 references/knowledge-base.md）

## r715B 下沉条目（3 点，KB-only：渲染后完整前缀=缓存键 / 最小长度按型号分裂且隐藏不计入 / 三档计费与断点回溯及排障三信号）（原文在 references/knowledge-base.md）

## r726C · 缓存的四条硬事实：换模型就换 lineage · 缺遥测不等于全量重算 · 工具定义是 pin · 系统提示预算有数（来源：docs.openclaw.ai `reference/prompt-caching` 395,167B / sha256 f507126eb04e + `reference/token-use` 280,902B / a43107595c19，2026-11-14 r726C 本轮实拉；逐串命中 `Changing the model always starts a different cache lineage` / `the absence of telemetry does not mean` / `The session checkpoint retains those description and schema bytes` / `bootstrapMaxChars`）

- **缓存连续性有三个杀手，前两个是配置不是内容**：`Changing the model always starts a different cache lineage`；改 thinking / reasoning level **即使 prompt 与模型不变**也可能失效；所以原文的建议是 `Start a new session for a planned change`——要换就换会话，别在原会话里试。注意失效只是"下一次请求 miss 这份缓存状态"，**不保证提前删除 provider 的旧条目**（它按自己的过期时间走）。→ 判据：**想省钱的会话不要在跑起来之后改模型或改思考档**；这两件事会把整段前缀变成冷启动。
- **缓存计数要认"来源优先级"，缺遥测不等于重算**：provider 暴露时归一成 `cacheRead` / `cacheWrite`；usage 摘要（`/status` 一类）在 live 快照没有缓存计数时回退到**最后一条 transcript usage 条目**，但**非零的 live 值永远优先**；OpenAI 兼容路由同时接受嵌套 `prompt_tokens_details.cached_tokens` 与顶层 `cached_tokens`（含 Together / StepFun 的写法）。原文明确：provider 不报缓存计数时命中率就是**未知**，`the absence of telemetry does not mean the provider processed every token again`。→ 判据：**没有数字就写"未知"**，别把"没报"当成"没命中"去做成本结论。
- **工具定义是会话级 pin，不是每轮重算**：会话建立时按当时工具面捕获定义（描述 + schema **字节**），`The session checkpoint retains those description and schema bytes` 跨后续发现与重连；选择/刷新桌面只把当前能力写进 **tool result**，**绝不重写定义**；不可用的动作返回**具名结构化拒绝**（说明当前可用动作）。失效条件只认 **provider 配置变化**，**设备就绪状态不算**；但真正的 config / skill / tool 刷新仍会生效——工具集不是永久冻结。→ 判据：**工具清单越稳定，前缀越可缓存**；每轮动态重排工具描述，等于每轮自毁缓存。
- **只有"实际压缩或 reset"才开新 prompt 系列，权限变更不必换 system prompt**：会话内的 bounded transcript reload **保留已接纳的历史边界**，即使压缩摘要落在加载窗口之外；`Actual compaction or reset starts a new prompt series`。权限变化通过**执行门 + 历史内指令更新**即时生效，不需要替换早先的 system prompt。→ 判据：**别用"重写系统提示"来改权限**——那既破缓存又不必要；也別把"重载历史"当成"换了新会话"。
- **系统提示预算有明确数字，且技能/记忆都只放指针**：每次运行重建 system prompt，含工具清单+短描述、**技能清单只放元数据**（说明按 `read` 按需加载，受 `skills.limits.maxSkillsPromptChars` 限制）、自更新指令、workspace 与 bootstrap 文件（`AGENTS.md` / `SOUL.md` / `IDENTITY.md` / `USER.md` / `BOOTSTRAP.md`，有则加 `MEMORY.md`）。大注入文件按 `agents.defaults.bootstrapMaxChars`（默认 **20,000**）截断，bootstrap 总注入受 `agents.defaults.bootstrapTotalMaxChars`（默认 **60,000**）封顶。有 memory 工具时原生 Codex turn **不粘贴原始 MEMORY.md**、只给一个指针；**小写 `memory.md` 永不注入**（它是 `doctor --fix` 的 legacy 输入）；`memory/*.md` 日常也不在 bootstrap 里；reset/startup 才可能注入一次性 startup-context 块。→ 判据：**按需加载不是口号，是字数上限**——把技能说明和整份记忆塞进系统提示，等于每轮都为它们付费。

- **提升层**：模型（缓存 lineage 与计数口径）/ 工具（工具定义 pin 与刷新边界）/ 工作流（系统提示预算分配）/ 可复用 Skill（按需加载的写法）。

## r728C · 用量与成本五条口径：中断不计 · total ≠ 窗口 · TTL 到期即全量重写 · 分档费率 · 压缩三档（来源：docs.openclaw.ai `reference/token-use` 280,963B / 36b3bccb05fe + `tools/tokenjuice` 241,567B / 6aafccc89482，2026-11-15 r728C 本轮实拉）

- **★流被打断就不算用量，中间快照不是用量**：最终 usage 报告没到，token 与成本**不可用**；中间 token 快照**不算完整 usage**，`/status` 会**清掉上一响应的计数**而不是继续显示；成本汇总只保留已完成响应的已知金额并**标注 aggregate incomplete**。→ 判据：**provider 报的终止 0 是测量值，初始化的 0 不是测量**；报账时把「未知」写成 0 比不写更糟。
- **★`usage.total` 与「当前上下文占用」是两个口径，不能互相推断**：provider 的 `usage.total` 含 cached input、output 与**多轮 tool-loop 的多次调用**，适合成本与遥测但**会高估实时窗口**；上下文显示与诊断用**最新一次请求的占用**（含其 completion 与保留的 reasoning），内置工具循环里由 provider 边界记录「该次测量 + 新追加项」。→ 判据：**回答「还剩多少上下文」只看窗口口径；回答「这次花了多少」才看 total**，混用会得出反向结论。
- **★缓存 TTL 到期等于全量重写，只有两条路可选**：① **保活**——心跳间隔设在 TTL 略下（1 小时 TTL 就设 55 分钟）以免整段 prompt 重写；② **剪枝**——开启 cache-ttl pruning，在 TTL 过期时先剪会话再重置缓存窗口，让后续请求复用刚缓存好的上下文。另可按 agent 单独设 `cacheRetention`（突发告警类设 `none`，省掉缓存写）。→ 判据：**隔离的定时 job 不会替别的会话保活**，别假设「跑过就有命中」，要按总用量比较；静默时段与繁忙延后都会让保活失效。
- **★分档计费按「请求的总 prompt 输入」选一档，选中费率作用于该请求全部桶**：档位由 uncached input + cacheRead + cacheWrite 之和决定，**output 不参与选档**；档区间半开 `[start, end)`，末档开口；turn 总额按每次模型请求分别求和并保留 tier / model 边界（工具循环与重试各自成段）。→ 判据：**只有聚合 token、没有逐请求成本时，分档成本应当省略**，不能把总量当成「一个大请求」去套档——那是系统性低估或高估。
- **★压缩只该动结果，不该动命令；且要分三档判断能不能压**：safe-inventory 策略——**精确文件内容读取保持原样**、**独立的仓库清单类命令可压缩**、**不安全的混合命令序列保持原样**；压缩发生在命令执行**之后**，只改回灌给模型的 tool_result，**不改 shell 输入、不重跑、不改 exit code**；规则缓存按「用过的不同工作目录数」（128）释放，忽略的 fallback 目录不计数，避免旧 worktree 的规则集无限增长，释放后当前项目在下一次可用结果上重载。→ 判据：**压缩的收益在「回灌」，风险在「判错能不能压」**——宁可原样，不要把混合序列压成看起来完整的摘要。
- **提升层**：模型（用量与窗口口径）/ 工具（缓存保活与压缩三档）/ 工作流（成本记账与分档求和）/ 可复用 Skill（省 token 的判定清单）
## r732C · 词元经济学四条判据：目录进缓存稳定前缀 · 常驻只放目录不放全量 schema · 压缩未必更省 · 深召回按"是否问过去 + 规则命中强度"升级（来源：docs.openclaw.ai `tools/tool-search` 322,120B / sha256 5fbb980a883d + `concepts/active-memory` 241,333B / 48ac71ea32ed，2026-11-09 r732C 本轮实拉；逐串命中 `Add a size-limited capability directory ... to the cache-stable system-prompt prefix` / `omits tools already exposed directly` / `Compaction is not always cheaper` / `runs its blocking recall sub-agent only when the message asks about the past and the rule-based memory lane found no strong trusted trigger match` / `Flat retrieval is strongest for direct fact matches and weaker on temporal and multi-session questions`）

- **★要省的常驻面是"全量 schema"，不是"目录"；目录本身要放进缓存稳定前缀**：原文在 planning 阶段 `Add a size-limited capability directory ... to the cache-stable system-prompt prefix`，配额由固定规则给定并再经策略过滤——即**目录的字节数最好在一次会话内稳定**，不随每次对话内容重排。→ 判据：**把工具面做小 ≠ 把工具面做成动态**；每次 run 重新拼一份不同的目录，会把前缀缓存打碎，省下的 schema 字节远不够赔缓存重建。
- **★已直接暴露的工具从目录里省掉名字但仍可检索，同一份 schema 不许在两处同时常驻**：`The deferred directory omits tools already exposed directly`，同时 `They remain searchable, so discovery can still return their complete schemas without duplicating native guidance`。→ 判据：**暴露面去重是硬账**——同一 schema 出现在系统提示里又在目录里复述一遍，是双份常驻成本换零收益；"可发现"和"已常驻"要分开记。
- **★压缩未必更省：小目录会多出 schema 开销，额外的 discovery 轮会吃掉初始节省**：`Compaction is not always cheaper: small catalogs can gain schema overhead, and additional discovery turns can offset initial payload savings`；原文的处置是直接关掉延迟加载，而不是硬扛。→ 判据：**按"工具数 × 命中集中度"算总账**——工具少、每次几乎都用同一批，直接暴露更省；判断不成立时，省的是首包、赔的是轮次与延迟。
- **★升级式深召回要按"问题形态 + 规则召回强度"门控，不按"有记忆库就查"**：默认 `escalate` 模式只在**消息问的是过去**、**且规则化记忆通道没有命中强可信触发**时，才跑那个阻塞的 recall 子代理；普通回复不付这笔调用。原文同时给出能力边界：扁平检索在直接事实匹配上最强，在**时间性与跨会话**问题上更弱（LongMemEval, arXiv:2410.10813），而 PrefEval 显示偏好相邻的提醒有价值。→ 判据：**昂贵检索要写成"条件升级"**——两个条件（形态 + 置信不足）同时成立才付阻塞代价；把"深召回"设成默认路径，等于每轮都为少数难问题买单。
- **提升层**：工具（常驻面与缓存前缀）/ 工作流（检索升级门控）/ 可复用 Skill（工具面与记忆面的成本写法）。触发词：缓存稳定前缀、schema 双份常驻、压缩未必更省、escalate 双条件、preference-adjacent reminders。
## r735C · 用量与配额的五条记账纪律：未知归属不猜 · 订阅口径保守 · partial 不是 0 也不是账单 · 增量重投影 · 时区非法就报错（来源：docs.openclaw.ai `concepts/usage-tracking` 337,891B / sha256 e88882472f86，2026-11-10 r735C 本轮实拉；逐串命中 `show Quota account unknown instead of guessing` / `keeps token-cost estimates hidden when the session provider has a subscription credential` / `Partial totals are not complete billing totals` / `reads only the appended rows` / `returns INVALID_REQUEST instead of silently using UTC`）

- **★配额归属宁可显示 unknown，也不许猜**：`usage.authProfileId` 是**账号归属**，不是凭证、也不是新的选号设置；聊天输入区把配额事实**绑定到会话所选的那个 auth profile**，**绝不绑定"该 provider 的第一次响应"**；自动选号、无归属测量、互相冲突的测量一律显示 `Quota account unknown`；模型选择器与账号摘要**不借用**别的账号测到的套餐名。→ 判据：**"不知道是谁的额度"是一个合法状态**——猜一个填上去，用户会按错误额度做预算。
- **★订阅与 API-key 双凭证时，显示口径必须偏保守**：未知配额账号**不把订阅计费改成按 token 计费**；会话 provider 有订阅凭证时，**即使自动选号或配额数据不可用也隐藏 token 成本估算**；在用量记录能把每个 run 归属到具体凭证之前，同时持有订阅与 API-key 的 provider **保持订阅显示**。→ 判据：**计费口径错了比不显示更糟**——多显示一个"估算成本"会让人误判真实账单。
- **★partial 既不是 0，也不是完整账单**：冷缓存还没有任何用量数据时显示**加载占位**而不是零总额；会话总额最多等 **10 秒**，超时显示"最后已知"并标 `stale`，无缓存显示 `Session n/a`；`/usage cost` 明确警告 Today / Last 30d **可能不完整**（缓存正在刷新、部分、或过期）；会话报告有 **15 秒**数据读取预算，超时保留**部分报告**并提示缩小日期范围或选会话；**partial totals 不是完整计费总额**。→ 判据：**"暂时不知道"与"零"必须视觉可分**——把未加载画成 0，用户会以为这个月没花钱。
- **★用量是可重建投影：增量读、按条件重扫，transcript 始终是事实源**：投影在**已提交**的 transcript 变更之后维护；append 之后**复用 checkpoint 的 size / event count，只读追加的行**；transcript 被重写或缺 checkpoint 才**全量重算**；定价变更（新构建或模型目录更新）**只重扫"有 turn 没记录 cost"的会话**，已全部记录 cost 的会话保留投影；后台回填在**每 10 秒扫描或每 50 个 transcript** 后让出（大 transcript 或首次盘点可更久）；详细报告保留**精确时间戳边界与浮点加法的记录顺序**。→ 判据：**缓存可以丢，事实源不能丢**——投影坏了能重建，transcript 被改写就无法对账。
- **★时间范围默认 UTC，非法偏移必须显式报错**：`usage.cost` 与 `sessions.usage` 默认按 **UTC** 解释日期范围；`mode:"specific"` 时用合法 IANA `timeZone` 跟随本地日历日与夏令时，且**优先于旧的 `utcOffset` 字段**；无 `timeZone` 时固定 offset 必须落在 **UTC-12:00 ~ UTC+14:00**（含端点）；**非法但非空的 offset 返回 `INVALID_REQUEST`，而不是静默按 UTC 处理**；`sessions.usage` 不接受空白 offset（要省略字段）。→ 判据：**时区错了整张报表的日界都错**——静默兜底是最坏的处理方式。
- **★归因归到"会话创建者"，不是逐 turn 参与者，也不是猜测的 API 账号**：`Started by` 按**记录的 session creator** 分组；选身份会过滤**完整报告（含历史与总计）**；人类 profile、agent、系统创建的会话**各自独立**，历史无创建者的显示 `Unattributed`；**整段会话归创建者**，不把费用拆给参与者、也不归到 provider API 账号；**当前账号设置绝不用于猜历史归因**。→ 判据：**归因是历史事实，不是当前配置的函数**。
- **提升层**：工具（authProfile 绑定、checkpoint 增量、时区校验）/ 工作流（partial/stale 展示口径、归因口径）/ 可复用 Skill（用量报表交付前检查）。触发词：Quota account unknown、订阅隐藏成本估算、partial ≠ 0、10s / 15s、只读追加行、INVALID_REQUEST、Unattributed。
## r740A · 出站渲染六条：先转 IR 再分片 · 分片不切样式 · 按渲染后大小量 · 每渠道一套标记 · 内联 HTML 保原字节 · 表格按渠道三模式（来源：docs.openclaw.ai `concepts/markdown-formatting` 261,185B / sha256 77cdb6a77015，2026-11-10 r740A 本轮实拉；逐串命中 `The IR keeps plain text plus style/link spans, so one parse step feeds every channel` / `style and link spans are sliced with the text` / `measures each candidate after channel escaping and link rewriting` / `Tables parse only when the channel opts into a table mode`）

- **★先转成共享 IR，再按渠道渲染，不要为每个渠道各解析一遍**：出站 Markdown 先解析成**中间表示（IR）——纯文本 + 样式 span（粗体/斜体/删除线/行内代码/代码块/剧透/引用/标题 1–6）+ 链接 span**，再由**一份解析结果喂给所有渠道**。偏移量用 **UTF-16 code unit**，好让 Signal 的 style range 直接对齐它的 API。→ 判据：**解析一次、渲染多次**——每渠道各解析一套，格式迟早分叉，且无法保证"同一段话在各端一致"。
- **★分片在 IR 上切，样式中途绝不能被切断**：`chunkMarkdownIR` / `renderMarkdownIRChunksWithinLimit` **把样式与链接 span 跟着文本一起切**；渲染尺寸分片器**在渠道转义与链接重写之后才测每个候选**，并同时返回"已接受的源切片"与"它渲染出的 payload"。→ 判据：**量的是渲染后的字节，不是源字节**——按源长度算上限，转义一膨胀就超限；span 不跟着切，就会劈开一个粗体或半个链接。
- **★每个渠道一套 marker map，格式差异靠映射而不是靠改正文**：`renderMarkdownWithMarkers` 用**样式标记映射表**把 span 变成渠道原生标记——Matrix 用 HTML 标签（含原生表格）；Signal 用纯文本 + `text-style` ranges，链接在 label 与 URL 不同时渲染成 `label (url)`；Slack 用 mrkdwn（`*bold*`、`_italic_`、`` `code` ``），链接变 `<url|label>` 且**解析时关闭 autolink 以免二次链接**；Telegram 用 HTML 标签（`<b>`、`<i>`、`<s>`、`<code>`、`<pre><code>`、`<a href>`、`<tg-spoiler>`），开启 richMessages 时还支持表格与 `<h1>`–`<h6>`；WhatsApp 用它自己的标记。→ 判据：**语义住在 span 里，语法住在渠道里**——把 `**` 直接拼进正文，等于把某个渠道的语法当通用语言。
- **★内联 HTML 按原字节保留，属性里的标记不参与解析**：原始内联 HTML 词法在解析中**保留原字节**；属性值或可识别的内联注释里的 Markdown 标记与实体**不被当作 Markdown 内容解析**；非序列化的 authored-tag 区段让 HTML 感知的渲染器解释这些标签，其它渲染器保持字面或转义。**HTML 块解析保持关闭**，使容器内的 Markdown 仍生效，且裸 URL 在正文里照常链接化。→ 判据：**"看起来像 Markdown"不等于"该被当 Markdown 解析"**——属性里那条 `*` 被吃掉，输出就悄悄变了。
- **★行内代码用 CommonMark 补丁保住边缘空格；文件名要转义 CR/LF**：生成的行内代码用 **CommonMark padding** 保留有意义的边缘空格（含 tab 与不换行空格），**全空白的值不加 padding**；workspace 文件名里的回车与换行**继续被转义**，不许它们造出 Markdown 块边界。→ 判据：**空白是有信息的**——补与不补都得有判据（"是否有边缘空格"），一刀切补或一刀切不补都会改值。
- **★表格按渠道三模式，默认退回 code**：`markdown.tables` 按渠道（可选按账号）控制表格转换：`code` 渲染成代码块里的对齐 ASCII 表（**默认回退**）、`bullets` 把每行转成 `label: value` 列表、`block` 在传输支持时保留原生表格并**回退到 code**。引用前缀在渲染时加、**计入该渠道消息上限**但不改 IR span 偏移；围栏代码内容保留字面行、不加引用标记。→ 判据：**能力探测不明的渠道先给 ASCII 表**——直接发原生表格，用户看到的是散架的行。
- **提升层**：工具（IR 分片、渲染尺寸测量、marker map）/ 工作流（一次解析多端渲染、表格模式回退）/ 可复用 Skill（多渠道出站渲染与分片清单）。触发词：markdownToIR、style span、chunkMarkdownIR、rendered-size chunker、renderMarkdownWithMarkers、markdown.tables、CommonMark padding。
## r742C · 重试与用量记账六条：按请求不按流程 · 信封是每请求的 · 半个超时就交棒 · 连续故障预算 · 只有成功才重置 · 用量回退与归一（来源：docs.openclaw.ai `concepts/retry` 270,455B / sha256 7d6d51f3b314 + `concepts/usage-tracking` 337,936B / 83d2fd06ed3b，2026-11-10 r742C 本轮实拉，与 §r735C 用量记账增量合并——那条管"归属与口径"，本条管"重试花掉的成本与缺数据时怎么补"）

- **★重试的三个目标是分开的三件事**：**按 HTTP 请求重试，不按多步流程重试**（`Retry per HTTP request, not per multi-step flow`）；**只重试当前步骤以保住顺序**；**避免重放那些会产生重复副作用的操作**。→ 判据：**一个流程失败不等于每一步都该重来**——整段重跑既乱序又可能重复下单。
- **★默认值是"每请求信封"，不是全局策略**：尝试 **3 次**、抖动 **0.1（10%）**、最小延迟 **400ms**（Telegram 及无覆盖渠道）/ **500ms**（Discord 发送与 REST）、封顶 **30000ms**（共享信封与 Discord 发送）/ **300000ms**（Discord REST）。这些只作用于**单请求**；Discord Gateway 的 WebSocket 重连是**另一套**（最多 50 次、2000ms→30000ms 指数退避、**无抖动**）。→ 判据：**别拿一个退避参数套所有通道**——把 WS 重连当 HTTP 请求重试，会把连接层抖动放大成流量尖峰。
- **★有 replay-safe fallback 时，"半个超时就交棒"**：默认嵌入式 provider 重试**在花掉有界 run 超时的一半之后就不再准入重试（含首次请求在内）**，把剩下的机会留给 fallback，好在 cron 或 run deadline 前换条路；**在飞请求保留自己的超时**，所以剩余 fallback 时间不保证。显式 `retry.provider.maxRetries`、provider/会话请求超时、native harness、最终候选、以及**没有 fallback 的 run 维持各自原策略**；output-limit 的续写不变。→ 判据：**重试预算要为"换路"留口子**——把时间全花在同一个失败模型上，fallback 再快也来不及。
- **★连续故障有三档预算，别只记"重试 N 次"**：rate limit 每次连续故障通常允许**最多 16 次总尝试（15 次重试）**；**组织级 TPM 耗尽且有合格 replay-safe fallback 时，15 秒恢复窗口内最多 2 次同模型重试，然后转 fallback**（无 fallback 则保留更长预算）；其他瞬时故障在 **90 秒窗口内允许 8 次重试**。→ 判据：**"还能不能重试"取决于故障类型与有没有备选**——一个数字管三种故障，必然要么浪费要么过早放弃。
- **★只有"完成的成功响应"才重置预算**：一次**完成的成功模型响应**会重置重试计数、退避与故障窗口，所以故障之间夹着有效的模型工作不会把后面的恢复额度耗光；**partial stream、失败响应、仅有工具活动都不重置**；外层恢复循环的 guard **同样只在成功响应后重置**，per-attempt 超时与独立整轮 deadline 不变。退避**从约 1 秒起指数增长带抖动**，rate limit 封顶 **60s**、其他瞬时 **30s**；provider 给的 `retry-after` / `retry-after-ms` / "try again in …" / Google `RetryInfo.retryDelay` 是**下限**，更长以它为准；**用户取消与独立整轮 deadline 仍会停止恢复**。429 无显式时间时用**耗尽 bucket 的重置时间**（`x-ratelimit-reset-*` / `anthropic-ratelimit-*-reset`），显式 header 或错误文本里的提示**优先于**整桶重填时间。→ 判据：**"重置"要绑定一个可验证的完成事件**——把"有输出"当成功，重试预算会被半截流偷偷吃掉。
- **★token 数据缺失时回退转录，非零实时值永远优先；配额统一说"还剩百分之几"**：会话级 `/status` 与 `session_status` 在实时快照缺 token/model 数据时**回退到该会话的 transcript 日志**——补 token/cache 计数、可恢复当前 runtime 的模型标签，并在会话元数据缺失或更小时（`totalTokensFresh !== true`、为 0、或低于转录推算值）**优先取更大的 prompt 导向总量**；**非零实时值永远压过回退值**。配额侧：人读输出**一律归一化为 `X% left`**，无论 provider 报的是已用、剩余还是原始计数；**没有可重置窗口的 provider 显示其摘要文本**（如余额）；畸形数字**被忽略但不隐藏同组仍有效的窗口**；provider usage **缓存 60 秒**，`models.usage.cacheTtlMs` 可改、设 `0` 关闭复用。→ 判据：**展示口径要能跨 provider 比**——"已用 30%"和"剩 70%"混在一张表里，用户没法做判断。
- **提升层**：工具（重试信封参数、fallback 准入、transcript 回退、`cacheTtlMs`）/ 工作流（按请求重试与保序、连续故障三档、成功才算重置）/ 可复用 Skill（重试与用量口径检查清单）。触发词：Retry per HTTP request、jitter、half the bounded run timeout、replay-safe fallback、16 attempts、15-second recovery window、90-second window、totalTokensFresh、X% left、cacheTtlMs。
## r743A · 失败切换的账本与准入六条：两段式切换 · 未知模型跳过凭据 · 弃答也计费 · 价格缺一即总价未知 · 同模型恢复先于换人 · TPM 闸门与续写上限（来源：docs.openclaw.ai `concepts/model-failover` 381,058B / sha256 5b9c62288932，2026-11-10 r743A 本轮实拉；逐串命中 `OpenClaw handles failures in two stages` / `skips other credentials and advances to the configured fallback` / `Turn usage includes completed model candidates even when their answer is discarded` / `the total cost stays unknown` / `bounded same-model recovery` / `100–250 ms of jitter` / `at most one continuation`）

- **★失败处理是两段式，先换凭据再换模型**：先在**当前 provider 内轮换 auth profile**，再**回退到 `agents.defaults.model.fallbacks` 里的下一个模型**。**当错误明确说"模型未知/缺失/已退役"时，直接跳到 fallback、跳过其他凭据**；没有 fallback 才把错误抛出来。而**账号访问/套餐限制、认证失败、配额错误、含糊的 not-found** 仍允许轮换 profile。→ 判据：**"换钥匙"和"换门"是两件事**——模型本身不存在时换十把钥匙也打不开。
- **★被丢弃的候选也计费，价格缺一个就总价未知**：turn 用量**包含已完成的候选，即使它的答案在 fallback 时被丢弃**；成本**保留每个候选各自的价格**，但**只要有任一已完成候选的价格不可得，总价就记为未知**，不拿能算的部分凑一个数；**最终选中的模型与它最后一次调用的用量**才决定对外报告的模型与上下文窗口用量。→ 判据：**"最终答案用了谁"与"这轮花了多少"是两个口径**——按最终模型算成本，会漏掉全部试错开销。
- **★换人之前先给同一个模型一段有界恢复，且保住已完成的工作**：在轮换 profile 或换模型之前，runner 会先对**临时限流与 provider 故障**做**有界的同模型恢复**，**沿用现有 transcript**，保留 partial output 与已完成的工作；并**指示 agent 在决定是否重做之前先检查被中断的动作**；恢复期间显示等待与尝试次数，取消始终可用，**无需额外配置**。→ 判据：**能把这次的活续上，就别从零重来**——直接切模型等于把已经跑完的步骤再付一次钱。
- **★组织级 TPM 耗尽按"模型"记账，且交互优先**：显式的组织 TPM 耗尽**按模型跟踪**；嵌入式调用与直连补全**共享一个进程内准入闸门**——受影响 provider 端点、账号、模型的请求要**等 provider 的 retry floor** 才发（含流式限流错误）；`Retry-After` 与耗尽配额的重置头由 provider 错误解析器遵守，但**"整桶重填时间"在桶里还有 token 且 provider 给了更短提示时，不是最小等待**。恢复期间**交互轮优先于子 agent 与后台任务（review、标题生成）**，排队请求**逐个放行、间隔 100–250ms 抖动**，状态显示 `Waiting for rate limit`；取消、run deadline、重试预算与配置的延迟上限仍生效；**闸门自己不重试请求**；**同一账号上的另一个 fallback 模型有它自己的闸门**。→ 判据：**限流时要按业务价值排队**——后台标题生成和用户正等着的那句话抢同一个名额，是最贵的排队错误。
- **★闸门按"组织身份"合并账号，一分钟过期，且不跨进程**：当**显式组织头或观察到的 provider 错误指向同一组织**时，账号共享一个闸门；在那之前**凭据各自独立**，**没有账号身份的请求无法被协调**。状态在内存里，**在最后一次 retry floor 之后一分钟过期**；**成功的流量不会延长恢复节奏**。它**不协调其它 Gateway 进程**，也不覆盖 native harness 传输（如 Codex app-server）——那些保留自己的传输与重试策略。新的 turn 在有后续合格候选时**绕开处于闸门中的模型**；若所有合格候选都饱和，则让**最早可重试的那个**进入共享闸门。→ 判据：**"同一个组织"要靠可验证的身份判定，不靠看起来像**——按 provider 名合并，会把不同账单的账号绑在一起。
- **★输出上限是独立故障，最多续写一次**：**输出 token 上限与瞬时 provider 故障是两回事**：嵌入式运行时对**被截断的 Responses 工具调用**、或**仍需回答的空 length stop**，**最多允许一次续写**——记一条 output-limit notice，**续在已保存的 transcript 上**，保留已完成动作；**第二次触顶就把未完成的结果交出来**。**raw 模型运行与 `promptMode: "none"` 因为带不了这段历史，直接暴露输出上限而不重放原请求**。→ 判据：**"截断"和"故障"要分开处理**——把截断当故障重试，会把半截回答变成重复劳动。
- **提升层**：工具（两段式切换参数、TPM 闸门、`Retry-After` 优先级、续写一次）/ 工作流（候选计费口径、同模型恢复顺序、交互优先级与 sticky 会话）/ 可复用 Skill（失败切换成本核算与限流排队清单）。触发词：auth-profile rotation、model fallback、unknown model skips credentials、discarded candidate cost、total cost unknown、bounded same-model recovery、TPM admission gate、100–250 ms jitter、output-limit continuation。

## 节省必须能指向一次有对照的实测：费率≠体量、相关≠因果、无对照写未知（来源：skills.sh `juliusbrussee/caveman`·caveman-stats / caveman-learn，2026-11-16 实拉 `48590115ed7f` `bbff73b6ab18`）
- **只打印工具给的原文，不自行计算/重算/重新取整**；**savings 无对照一律记为未知**——不得从输出计数、缓存读数或当前模式推断省下的 token/百分比/金额。
- **`cache_efficiency` 是费率不是体量，永不与其它项相加**；**会话"无 commit 占比"是相关性观察，要连 caveat 读出，不许说成"没 commit 就是浪费"**；**子代理花费仅作可见性，不许转成"少派子代理"的建议**。
- **跨宿主不混用**（A 宿主的转写不能当 B 宿主的用量）。
- 判据：任何"省了/提升 X%"都必须指向一次有对照的实测；没测出来写"未知"比给漂亮数字更有用。

## 大脚本别读进上下文：先 `--help` 当黑盒跑（来源：skills.sh `anthropics/skills`·webapp-testing，2026-11-16 实拉 `a65e8c922645`）
- 技能自带 helper（如管服务生命周期的 `with_server.py`）**存在意义就是被直接调用**；规则是**先 `--help` 再运行，绝不先读源码**——这类脚本通常很大，读进来就是几千 token 的污染。
- 只有"跑过、确认需要定制"时才允许读源码；`--help` 是第一入口，源码是最后手段。

## 参考文件切小 + 正文写清"何时读它"（来源：agentskills.io `specification` + `best-practices`，2026-11-17 实拉 `1133b01f5993` / `242ed0f56504`）
- `references/` 按用途切：详细参考 `REFERENCE.md`、表单模板 `FORMS.md`、领域文件分主题；**文件越小，按需加载时耗的上下文越少**。
- 引用必须带触发条件：**"API 返回非 200 就读 references/api-errors.md"** 优于 "详见 references/"——后者要么全读（白烧）要么不读（漏约束）。

## 澄清消息的字数预算：约 200 词 + 一个开放问题（来源：skills.sh `obra/superpowers`·brainstorming，2026-11-17 实拉 2c9ca71f9488）
- 首条澄清消息四件事塞进 ~200 词：**回述请求（要什么/给谁/为什么）+ 查到的相关事实 + 可能改变建法的约束 + 一行邀请纠正**。
- 判据：**一次只问一个、不给选项**；选项会把开放问题变成选择题，等于替对方收窄需求——省下的字，会在返工里加倍还回来。

## 两轴评审各给 400 词上限（来源：skills.sh `mattpocock/skills`·code-review，2026-11-17 实拉 9c921a8d8813）
- 标准轴与规格轴各起一个子代理，**每轴输出 ≤400 词**：只报"违反哪条标准（引用文件+规则）/ spec 哪条没做到（引用原句）"。
- 判据：**上限不是省钱，是逼它只报要紧的**——不限字数的评审会退化成把 diff 复述一遍。

## 研究产物三级持久化，避免重复研究（来源：github `mvanhorn/last30days-skill`，2026-11-17 实拉 43a1c3e0d758）
- 单次快照 → `--store` 累积 → watchlist/briefing 定时；库检索是离线确定性的增量索引，不靠模型回忆。
- 判据：**同题第二次研究前先查自己的库**——重复检索是最贵的 token 浪费。

## 模板匹配规则比自然语言引导省得多（来源：`alibaba/open-code-review`，2026-11-17 实拉 f39bc505beef）
- 用模板引擎按文件特征注入规则，把噪声在源头掐掉：同模型下 token 约为通用 agent 的 1/9，精度还更高。
- 判据：**省 token 的正道是缩窄注意面，不是少看文件**。

## 模板与骨架当入参，别生成完再套（来源：`google-research/paper-orchestra`，2026-11-17 实拉 6d48d5b964cb）
- 格式约束前置到生成入口，省掉"写完再删内容迁就版式"的整轮返工——返工比多写几十字贵得多。

## 临时日志带唯一前缀，收尾一条 grep 清（来源：`mattpocock/skills`·diagnosing-bugs，2026-11-17 实拉 849198df88cd）
- 每条调试日志前缀 `[DEBUG-xxxx]`，清理一次 grep 全删。没打标签的日志会活下来，三个月后没人敢删。
- 省的不是写日志那几字，是未来反复辨认"这行还要不要"的成本。

## 校验要看差异，不看绝对（来源：`anthropics/skills`·pptx/xlsx SKILL.md，2026-11-17 实拉）
- 基于模板改造的产物必须做 `--original` 式差分：模板自带的错会被算到你头上，真正的回归反而被淹没。
- 退出码 0 / 校验全绿只证"可执行"，不证"正确"；挑 2–3 个样本对账比全量重跑便宜得多。

## 排版默认值最贵：一行行宽、两个上限先定（来源：`anthropics/skills`·frontend-design，2026-11-17 实拉 91970639e9f）
- 行宽压 80 字符内、字族控制在 1–2 个，能省掉大半返工；编号只在真序列用。
- 判据：做完的版面里"没做选择"的部分（默认奶油底、默认卡片阴影）最容易被认成模板。

## 技能文本 >500 行就加层，不加字数（来源：`anthropics/skills`·skill-creator，2026-11-17 实拉 dcd4803e61e9）
- 三级加载：description 常驻 → 正文按需 → 参考文件按需；超 300 行的参考文件加目录。
- 判据：写不下不是去删，是去加一层索引并写清"什么时候读它"。

## 排清单必须带强度分档和一条首选（来源：`mattpocock/skills`·improve-codebase-architecture，2026-11-17 实拉 35b03a3db61e）
- 三档：Strong / Worth exploring / Speculative，末尾写"先做哪个、为什么"。
- 判据：只列不排＝把判断成本原样退回给对方。

## 同一批内容备两套索引，一套按"何时用"一套按"担什么角色"（来源：`Claude-BugHunter`·architecture，2026-11-17 实拉）
- 按阶段分回答"现在做什么"，按能力层分回答"我缺哪类"。
- 判据：单一维度索引只能回答一半问题；两套视图指向同一批对象，说明分组是查询接口。

## 多选项给默认值，不给菜单（来源：`agentskills.io`·best-practices，2026-11-17 实拉 ab9f3b6091a0）
- 并列四个工具＝把选哪个的成本退回给对方；替代方案只留"什么时候别用默认"一句。
- 判据：菜单让模型碰运气或先花一轮比较。

## 脚本输出默认限额，别等被静默截断（来源：`agentskills.io`·using-scripts，2026-11-17 实拉 c8a0792d224d）
- harness 常在 10–30K 字符处截断，丢的那段不报错。
- 默认返回摘要，提供 `--offset` 续取，或强制 `--output` 显式落盘。
- 判据：输出多不是能力，是风险。

## 技能目录本身要省：不可用的整条隐藏，空目录不给（来源：`agentskills.io`·adding-skills-support，2026-11-17 实拉 07511caadbe1）
- 列出来再拦截＝模型白试一回合。
- 没有可用技能时省略目录块，别注册空工具。
- 已激活过的技能不重复注入。

## 重复劳动＝技能缺件（来源：anthropics/skills·skill-creator，2026-11-17 实拉 dcd4803e61e9）
- 三个用例各自写同一个 helper，就该把它放进 scripts/ 写一次。
- 判据：每次调用都重造轮子，等于每次付同一份 token 和同一批错误。

## 等待型工作别空转（来源：anthropics/skills·skill-creator，2026-11-17 实拉）
- 测试/构建跑起来的同时，先草拟断言或解释口径，不等结果回来再想。
- 判据：串行做＝把等待时间白扔一次。

## 评估预算花在能区分胜负的用例上（来源：anthropics/skills·skill-creator / agentskills.io·best-practices，2026-11-17 实拉）
- 逐条用例做四象限：两边都常过（不区分价值）/ 两边都常败 / 只有带技能过（真贡献）/ 带技能反败（在拖后腿）。
- 总通过率会把"技能增量"和"谁都能过的题"平均掉，评估预算优先压在中间两象限。
- 判据：一条断言若两种配置都 100% 通过，它不产生信息，只消耗跑批成本。

## 输出体积要可预期，别把"倒进上下文"当默认（来源：agentskills.io·`skill-creation/using-scripts.md`，2026-11-17 实拉）
- 可能超长时默认摘要/限额 + `--offset` 续读；不宜分页的大输出要求显式 `--output`（文件或 `-`）。判据：harness 常在 10–30K 字符静默截断，agent 收不到"后面还有"，会拿半截结果继续推理。
- 数据走 stdout、进度与警告走 stderr；优先 JSON/CSV/TSV，禁空格对齐表——人看着整齐，程序读不出字段边界。
- 激活技能只列 `scripts/`、`references/` 清单不预读，等指令真引用再读。判据：预读把"可能用到"按"一定用到"计费。

## 描述只写"何时用"，别在 frontmatter 里塞工作流摘要（来源：GitHub obra/superpowers·`writing-skills`，2026-11-17 实拉）
- 常驻上下文的只有 name + description；把步骤摘要塞进去，等于让模型照摘要执行、不读正文，同时每次会话都重复付费。判据：摘要回答"什么时候找它"，正文回答"找到之后怎么做"。
- 指令强度按脆弱度给：做法可多样就讲 why，顺序不可变就钉死命令并写"不要改、不要加 flag"。判据：含糊指令的代价是模型多试几轮，往返比一句话贵。

## token 预算按"加载频次"分级，不按内容多少（来源：GitHub obra/superpowers·writing-skills/references/discovery.md，2026-11-17 实拉）
- 每次会话都进的入门流程 <150 词、高频技能合计 <200 词、其余 <500 词。判据：常驻上下文按"每次付费"计价，references 按"读到才算"计价。
- 三条省法：细节挪进工具自己的 `--help`；跨引用别的技能而不是复述它的流程；示例压到最小（42 词压到 20 词）。

## 计划长度跟"决定数量"走，不跟代码行数走（来源：GitHub obra/superpowers·writing-plans，2026-11-17 实拉）
- 计划只写实现者独自做不了的决定：精确签名、文件路径、spec 钉死的值、要跑的验证命令；函数体由实现者写。
- 比它描述的代码还长 = 把程序抄了一遍（双份 token）；只写 TBD/"处理边界情况" = 缺口，两种都要自查掉。

## 派发子代理前先构造它的上下文，不只转发一句任务（来源：GitHub obra/superpowers·dispatching-parallel-agents，2026-11-17 实拉）
- 子代理不继承本会话历史：把报错原话、测试名、约束、返回格式写进提示，它才不会重读或乱改。
- 判据：省下的每一句说明都会变成它的自由发挥；构造一次上下文，换掉它三轮试错。

## 派发提示与回收内容都按"永久驻留"计价；记账搭便车（来源：GitHub obra/superpowers·executing-plans + subagent-driven-development，2026-11-17 实拉）
- 贴进提示的每段日志、子代理打印回来的每段输出，都会在本次会话余下全程驻留并每轮重读：工件交文件路径，不交正文。
- 每次工具调用都是一次全上下文重读：台账追加跟提交放在同一次调用，别为记账单开一轮。

## 同一批问题只派一个修复者；"再来一波"是把收敛变无限（来源：GitHub obra/superpowers·final-review，2026-11-18 实拉）
- 一 finding 一 fixer，每个都重建上下文并重跑套件；实测一次终审修复波的成本超过它所有任务之和。
- 修复波只许一次，残余问题走裁决（park + ruling），不再开启第二轮。

## 长记录里一行可能是一兆字节：按行号窗口读，禁止"先通读一遍"（来源：GitHub obra/superpowers·diagnosing-superpowers，2026-11-18 实拉）
- 会话/日志类文件里单行可达 MB 级：先 `grep -n` 拿行号，再用 `sed -n 'N,Mp'` 取窗口，只读命中区域。
- 判据：一次全量 Read 在 MB 级行面前不是"慢"，是直接把预算烧光；行号定位的成本是一次索引，通读的成本是整个窗口。
- 配套：读长工具输出一律先落盘再读尾部，别把全量输出留在上下文里。

## 审阅的输入面要钉死：一次 diff 包，别单独打开被改文件、别重跑 git、别爬库（来源：GitHub obra/superpowers·task-reviewer-prompt，2026-11-18 实拉）
- diff 的 context 行**就是**被改的文件：只有必须判的 hunk 被从函数中间切断时才单独 Read 那一个文件，并在结论里说明。
- diff 之外只对"能命名的具体风险"做一次聚焦检查，同时写出风险与查了什么；开放式"再到处看看"是把一次判断摊成无底洞。
- 不要为确认报告重跑整包套件：只在读代码生出"现有运行答不了的具体疑问"时跑一个聚焦测试；看不到的证据按原路径重读，重跑不算验证。

## 复评只判"上一轮 findings + 修复 diff"，范围外发现只记台账、不阻塞也不延长循环（来源：GitHub obra/superpowers·re-review-prompt，2026-11-18 实拉）
- 复评不是再评审一次：逐条判决上轮 findings（ADDRESSED / NOT ADDRESSED，附 file:line），只额外看"修复本身引入的新问题"。
- 修 diff 之外发现的问题写进 Out-of-Scope Observations：不阻塞本任务、不延长循环，留给最终整体评审。
- "Attempted" 不算已解决：具体缺陷必须不再存在，才算关掉一条。

## 修复轮的成本曲线：前 3 轮 resume 原实现者，第 4-5 轮才换人（来源：GitHub obra/superpowers·references/fix-loop.md，2026-11-18 实拉）
- 1-3 轮发给原实现者：它的上下文还在（任务、代码、自己做过的选择），省掉整段重建；报告文件是持久记忆，平台不支持续发就带 brief 路径 + 报告路径重派。
- 4-5 轮换全新实现者并附"先前试了 N 次，现在归你，读报告看试过什么"——撑过三次 resume 通常说明它看不见自己的问题。
- 反着做（一上来换人）丢掉已知的坑；一直不换则在同一个盲区耗到第五轮。

## 小同形工作合成一批：派发的固定成本不随改动行数缩小（来源：GitHub obra/superpowers·subagent-driven-development/references/batching.md，2026-11-18 实拉）
同一种一行的修复、同一个常量变更、同一个字段新增，在多个文件里重复出现时，**不要一任务派一个执行者**：
- 合成**一份派发简报**，逐条列出"哪个文件 + 改什么"，整批发给**一个**执行者，把它的 diff 当**一个单元**评审。
- **固定成本清单**：建上下文 + 读 brief + 自审 + 写报告 + 一轮评审——这五项不因改动只有一行而变小。十个一行的改动派十次，等于同一份固定成本付十遍，而它们本来共享同一份规格与同一套测试。
- **保留"一任务一派发"的判据**：这项工作需要**自己的判断**（有取舍要做）、**自己的测试**（覆盖面不同）、或**自己的评审面**（错了要单独定位）——三者占一个就不合并。
- 反模式：为了"进度清晰"把十个小改动拆成十条并行任务，报表好看了，token 与评审轮次翻了十倍。
- **判据**：**该问的是"这些改动能共用一份简报与一次评审吗"，不是"它们是不是不同的任务编号"。**

## 并行是一种调用形态，不是一种意图：多个派发必须写在同一条回复里（来源：GitHub obra/superpowers·dispatching-parallel-agents，2026-11-18 实拉）
"我准备并行"不省任何时间——**多个子代理派发写在同一个 response 里才并发；一次 response 发一个，就是串行。**
- **串行的隐性成本**：同一个协调者上下文被反复重建、同一份前置阅读做多遍，而墙钟时间还叠加。
- **准入双门仍要先过**：失败域彼此独立（修好 A 不会顺带修好 B）+ 调查之间无共享状态；"还不知道哪里坏了"的探索不并行。
- **判据**：**并行度看"一次回复里几个派发"，不看"计划里有几个 agent"。**

## 确定性操作固化成脚本：脚本内容不进上下文，只有输出计费（来源：Anthropic 官方《Skill authoring best practices》·Provide utility scripts，2026-11-18 实拉）
同一件确定性的事（校验字段、解析表单、比对清单），**每次让 agent 现场写代码，等于每次把实现重新读一遍、写一遍、跑一遍**。
- **固化成脚本的三笔账**：①**token**——脚本靠 bash 执行，**内容不进上下文，只有它的输出算钱**；②**可靠**——同一份代码每次行为一致，不会这次严下次松；③**可比较**——"通过"因此有了固定含义，两次结果能对比。
- **要写明是"跑"还是"读"**：`Run analyze_form.py to extract fields`（执行，不加载内容）vs `See analyze_form.py for the algorithm`（当参考读，内容进上下文）——**不写清楚，agent 可能把整个脚本读进来，省下的 token 又花回去。**
- **判据**：**一件事如果"怎么做"已经确定，剩下的就只有"做没做"**——固化成脚本，把后者变成一行输出。
## 诊断日志打标：一个前缀换一次全量清理（来源：mattpocock/skills·diagnosing-bugs Phase 4/6，2026-11-18 实拉）

- **每条临时调试日志带唯一前缀**（如 `[DEBUG-a4f2]`）：收尾一条 `grep -n '[DEBUG-a4f2]'` 就能全清；无标日志会永久留在代码里，成为下一轮的噪声。
- **禁止"全量日志再 grep"**：那是把上下文成本转嫁给未来的自己——**日志是给人看的证据，不是给模型看的原文**。
- **只引带信号的行**：抓包/堆栈只贴出那几行关键帧，其余折叠；需要全文时给文件路径而不是贴进对话。
- **判据**：**一次调试的净成本 = 读的量 + 留在代码里的残留**；打标同时压这两项。
## 脚本当黑盒：先 `--help`，别读源码（来源：anthropics/skills·webapp-testing，2026-11-18 实拉）

- **大脚本先用后读**：`--help` 看用法 → 直接调用；只有确认需要定制才打开源码。**读一个千行脚本等于把上下文烧掉一截，而它本来设计成被调用而不是被吸收。**
- **同一条规则适用于技能自带的 `scripts/`**：把它当外部工具，用参数和输出沟通。
- **判据**：**上下文只装"决策所需"，不装"实现细节"**；源码是排障时的最后一手，不是入口。

## §"90% 视觉 + 10% 文字"：文字是元素，不是段落
来源：GitHub `anthropics/skills`·`skills/canvas-design/SKILL.md`（2026-11-18 实拉）

- **先写视觉哲学，再上画布**：给这场表达命名，用 4–6 段只谈空间/形/色/材质/尺度/节奏/构图/层级；哲学里不写文案、不写版式、不点名主题。主题作为"不外露的引用"织进形式——内行认得，外行只觉得好看。
- **文字占比是判据**：一旦成段，视觉就退化成背景；只留关键短语，字体要参与构图而不是排在图上。
- **精修第二遍只做减法**：不加新图形、不加新滤镜、不加新层级；直觉想"再画一个新东西"时停手，改问"怎么让已经有的更像成品"。
- **边界优先于创意**：所有元素在画布内、不重叠、留安全边距；出画与压字是执行失误，不是风格。
- **省话写法**：先给一句运动名 + 三条视觉规则（空间/色/字），比写十行版式描述更短也更能被正确执行。

## r959B · 上下文与成本口径六条：工具结果上限随窗口分档并受 30% 份额护栏 · 图像先降采样再发 · 分母未知就不猜 · meter 用上次 run 的预算 · 小写 memory.md 永不注入 · 压缩后 AGENTS 摘要须显式 opt-in（来源：OpenClaw 官方《Token use and costs》`docs.openclaw.ai/reference/token-use.md` 18,754 B / `3bd7d02549fd`，2026-11-19 实拉；本文件 §r728C 已覆盖"中断不计/total≠窗口/分档费率"，本轮只取未覆盖的分档上限、降采样、分母、meter、注入例外、压缩 opt-in）

- **（r959B-1）单条工具结果上限随有效窗口分档，另有"30% 窗口"的运行时份额护栏，字符预算还是加权估计**：实时工具结果 cap 由**有效模型上下文窗口**推导——**低于 100K tokens 用 16,000 字符，100K+ 用 32,000，200K+ 用 64,000**；运行时 context-share guard 再叠加一道：**单条工具结果不得超过上下文窗口的 30%**。而且这些文本预算用的是**保守的加权字符估算，不只是 UTF-16 长度**——**Tangut、契丹小字、女书与其它补充 CJK 脚本同权：每码点 16 个 budget 字符（约 4 个估算 token）**；这不改 provider 报的 token 用量。→ 判据：**工具结果预算按"窗口比例 + 单一工具份额"两级设**，只设一个绝对字节数，换大窗口就浪费、换小窗口就截断。**提升层**：工具/工作流。
- **（r959B-2）图片在发给 provider 之前先降采样，默认 1200px**：OpenClaw 会**先缩放转录与工具图片**再调 provider，`agents.defaults.imageMaxDimensionPx` **默认 1200**：调低省 vision token 与负载体积，调高保留更多细节（OCR/UI 密集截图需要）。→ 判据：**"看不清再加分辨率"是成本开关，不是画质偏好**；无脑原图直传等于用 token 买用不上的像素。**提升层**：工具。
- **（r959B-3）上下文分母未知时显示 `?`/null，绝不借通用窗口或别的模型容量**：status、`/context` 报告与会话列表**用选中模型被发现的能力 + 配置上限**；**若当前元数据与匹配的已验证预算都没有，分母就是 `?`（会话列表 JSON 里是 `null`）**——报告**不拿通用回退窗口或另一个模型的容量来填**。对**可选窗口**的模型，`/status` 与 `session_status` 用**选中的窗口或目录默认窗口**，**不是模型更大的标量容量**；活跃回退模型同理，**更小的运行时 cap 优先**。→ 判据：**"不知道"要显示成不知道**；编一个分母会让所有占用百分比都变成假精确。**提升层**：工具/可复用 Skill。
- **（r959B-4）上下文仪表用"上次 run 的 prompt budget"，跨模型或 cap 变更后先退回"Context window"**：Control UI 的 context meter **在上次 run 的 prompt budget 仍匹配选中模型与有效 cap 时**才用它；这个 budget **预留了运行时压缩储备**，标签明确写 **Prompt budget (last run)**——**它是估计值，越过它可能触发工具结果削减或压缩**。**一旦模型或上下文 cap 改变，meter 显示 Context window，直到新的 run 给出匹配估计**；**若选中模型容量未知，meter 干脆不显示占用**，而不是借 agent 默认模型的容量（provider plan 的可用额度仍显示）。**陈旧 token 总数保持"近似"且不触发上下文告警**。→ 判据：**估计值必须自带标签与失效条件**；把"上次的预算"当"本次的硬上限"，会在换模型后误判爆窗。**提升层**：工具/工作流。
- **（r959B-5）引导注入有明确的例外集：小写 `memory.md` 永不注入，日常记忆走工具，`/new` 才有一次性 startup 块**：常规 bootstrap 注入 `AGENTS.md`/`SOUL.md`/`IDENTITY.md`/`USER.md`/`BOOTSTRAP.md`/`MEMORY.md`（存在时）。例外四条：**小写根 `memory.md` 永不注入**——它只是 `openclaw doctor --fix` 的**遗留修复输入**，会被迁移进 `MEMORY.md`；**`memory/*.md` 日常文件不属于常规 bootstrap**，普通回合只经 memory 工具按需读取；**reset/startup 模型运行可用 `agents.defaults.startupContext` 一次性前置最近的 daily memory**（只对首轮）；**native Codex 在该工作区有 memory 工具时不下发原始 `MEMORY.md`**，只给 parent-local 请求指令里的小指针、按需调工具——**工具被禁用、memory search 不可用、或活跃工作区与 agent 记忆工作区不同时，回退到常规有界注入**。→ 判据：**"记忆文件"与"注入内容"不是一回事**；把日常笔记塞进每次 prompt，等于用固定成本买偶尔才用的信息。**提升层**：工作流/工具。
- **（r959B-6）压缩后回填 AGENTS.md 摘要必须显式 opt-in，且另有字符上限**：**post-compaction 的 `AGENTS.md` 摘要需要显式开启 `agents.defaults.compaction.postCompactionSections`** 才会发生；回填量另受 `agents.defaults.contextLimits.postCompactionMaxChars` 限制（与 `memoryGetMaxChars` 同属运行时片段预算，**独立于 bootstrap 上限、startup 上限、skills prompt 上限**）。插件要追加别的上下文走 `before_prompt_build`。→ 判据：**压缩后的"规则回填"要按开关 + 预算两件套配**；默认开或默认大，都会让压缩省下的空间被规则摘要吃回去。**提升层**：工具/工作流。

## r971C · Code Mode 六条：控制工具面替全量 schema · 溢出降级只留必填 · `store/load` 跨单元续存 · 执行器不可用即失败不降级 · Node 不是安全边界 · 沙箱不搬代码单元（来源：OpenClaw 官方《Code Mode》`docs.openclaw.ai/tools/code-mode` 14,851 B / `2a90aee40e74` +《Code Mode executors》11,514 B / `189e827b8936`，2026-11-19 实拉）

- **（r971C-1）Code Mode 把"全量工具 schema"换成"控制工具 + 有界快速索引"：模型只见 `exec`、`wait`、`message` 与无法过 JSON 桥的直连工具；索引只带最终可调名、紧凑入参提示与已声明出参提示，省掉描述、完整 schema 与 MCP 条目**：**启用后模型不再看到每个启用的工具 schema，而是看到 `exec`、`wait` 以及任何结构化结果无法穿过仅 JSON 的来宾桥的直连工具；模型写一小段 JavaScript 去搜索、描述与调用隐藏工具目录**；**每次运行的提示带一份有界快速索引：最终可调名、紧凑入参提示、可信工具提供输出 schema 时的紧凑出参提示；它省略描述、完整 schema、MCP 条目与溢出条目；可调的 `catalog.search(...)` 结果是兜底**。→ 判据：**"少给 schema"比"少写提示词"省得更多**；工具越多，全量 schema 的固定成本越高。**提升层**：工具/工作流。
- **（r971C-2）索引溢出时的降级是确定性的：只显示必填参数（每一层都如此），丢弃可选参数的对象以 `...` 结尾，必填类型必要时进一步缩写；校验细节仍在 `describe()` 的完整 schema 里，提示不改校验与输出契约**：**某条提示超出预算时只显示必填参数，每一层都这样，且每个丢掉了可选参数的对象以 `...` 结尾；必填类型必要时进一步缩短；其余校验细节保留在经 `describe()` 可得的完整 schema 中；这些提示不改变工具校验或输出契约**；**核心文件与 shell 工具的签名稳居有界索引最前，其后才是带出参提示的工具，因此目录增长不会把它们藏起来；索引跟随稳定提示前缀，目录变化不重写 `exec` schema**。→ 判据：**压缩要保"必填"这条底线**；把必填也压掉，模型就只能瞎猜参数。**提升层**：工具/工作流。
- **（r971C-3）`exec` 每个单元一个全新 JS 上下文、变量函数导入都不跨单元；要跨单元/跨轮保留小 JSON 得显式 `store(key,value)`/`load(key)`（同会话含重启）**：**`exec` 在一个全新 JavaScript 上下文中启动一个 Code Mode 单元并返回一个结果；变量、函数与导入从不跨单元携带；`await store(key, value)` 与 `await load(key)` 在同一会话内跨单元与跨轮保留小 JSON 值，包括重启之后**；**输入代码是模型生成的，必须当作敌意代码对待**。→ 判据：**"上下文不续存"要写进契约**；靠猜变量还在，会得到难查的空值错误。**提升层**：工具/工作流。
- **（r971C-4）Code Mode 开启但执行器不可用时运行直接失败，绝不静默退回"全量直连工具暴露"；要"紧凑目录+结构化检索"而不要 JS 单元时用 Tool Search**：**没有兜底：若 Code Mode 已启用但所选执行器不可用，运行会失败，而不是静默回退到宽泛的直连工具暴露**；**对启用工具目录很大的 agent，或需要在回答前搜索、组合、调用多个工具的工作流最有用；小目录或不能可靠写短程序的模型保留直连暴露；想要紧凑目录但偏好结构化的 search/describe/call 控制而非 JavaScript 单元时，用 Tool Search**。→ 判据：**省 token 的开关不能带"悄悄变贵"的暗门**；失败要显式失败，否则成本与安全假设一起失效。**提升层**：工具/工作流。
- **（r971C-5）执行器二选一：Node 默认但 `node:vm` **不是安全边界**（共享 Gateway 进程 OS 权限）；QuickJS 是加固的 WASM 来宾；两者都经同一工具桥，策略/审批/钩子/会话归属仍归 Gateway**：**Code Mode 默认用 Node；需要加固来宾隔离时选 QuickJS；两者跑同样的纯 JavaScript 单元、同样的类型化工具发现、同样的 `exec`/`wait`**；**Node 的 `node:vm` 不是安全边界：worker 把来宾计算移出 Gateway 事件循环，但它共享 Gateway 进程的操作系统权限——把 Node Code Mode 当作可信宿主执行**；**QuickJS 提供无环境宿主访问的独立 WASM 来宾；若工具策略授予，它仍可调用强大工具；无论哪个执行器，经 Code Mode 工具桥的调用都保留 OpenClaw 常规策略、审批、钩子与会话归属**。→ 判据：**"隔离"要指名隔离的是什么**；把 worker 线程当沙箱，等于把宿主权限借给了不可信代码。**提升层**：治理/工具。
- **（r971C-6）会话沙箱不把 Code Mode 单元搬进沙箱：沙箱会话里的单元在 Node 下仍在 Gateway 进程执行；不可信的人能起会话时应选 QuickJS；显式选 quickjs 会激活内置插件（即使 plugins.enabled=false 或 allow 列表未含），但显式 deny 仍阻断**：**会话沙箱不会把 Code Mode 单元移进沙箱；Node 执行器下，来自沙箱会话的单元（包括由要求沙箱的角色创建的）仍在 Gateway 进程里跑**；**在不可信的人可以在内置运行时起会话的 Gateway 上使用 QuickJS**；**显式选择执行器会激活这个内置运行时，即使 `plugins.enabled` 为 `false` 或限制性 `plugins.allow` 未列它；它不启用其他插件；显式 `plugins.deny` 条目或 `plugins.entries.code-mode-quickjs.enabled: false` 仍会阻断**。→ 判据：**"会话被沙箱"不等于"这段代码被沙箱"**；两层隔离要分别声明。**提升层**：治理/工具。

## r972A · Tool Search 六条：两模式非默认更省 · 目录 18,000 字符与缓存边界 · MCP 目录 96/4,096 有界降级 · 选择器是呈现非授权 · 客户端工具不入目录 · 无效参数有界诊断与"宁缺残页不误导"（来源：OpenClaw 官方《Tool Search》`docs.openclaw.ai/tools/tool-search` 34,861 B / `17e795e84dbf`，2026-11-19 实拉）

- **（r972A-1）Tool Search 有两种模型面模式，且"压缩不一定更便宜"：目录很小或额外发现轮次抵消了初始节省时，直接 schema 反而划算——该关就关**：**`tools` 是 `tools.toolSearch` 未设、为 `true`、或对象未带 mode 时的默认：暴露 `tool_search`、`tool_describe`、`dispatch_action` 三个普通结构化工具，外加能力目录与直连工具；`directory` 暴露同样三个控制再加一份有界、缓存稳定的提示目录**；**压缩并非总是更便宜：小目录会多出 schema 开销，额外的发现轮次也会抵消初始载荷节省；当直接 schema 更适合你的工作负载时设 `tools.toolSearch: false`**。→ 判据：**省 token 的机制要带"何时不该开"的判据**；只讲收益不讲反转点，等于鼓励无脑开启。**提升层**：工具/工作流。
- **（r972A-2）能力目录的预算与缓存纪律：按工具名排序、上限 18,000 字符、由"已过策略过滤"的目录构建；未变快照复用已渲染目录并置于系统提示缓存边界之上；用户消息、每轮工具猜测、会话标识、不可信 MCP/客户端元数据都不得进入目录**：**能力目录按工具名排序、限制 18,000 字符、从已过策略过滤的目录构建；OpenClaw 对未变的目录快照复用已渲染目录，并把它放在系统提示缓存边界之上；用户消息、每轮工具猜测、会话标识与不可信的 MCP 或客户端元数据都不进入目录**；**授权目录变化时，OpenClaw 为新快照构建新目录；提示钩子的 `toolsAllow` 限制在最终提示提交前生效，只通告剩余目录，不重跑钩子也不改写更早的轮次**。→ 判据：**进提示的东西要有位置（缓存边界之上）与预算（字符数）**；把每轮易变内容塞进目录，缓存每轮都碎。**提升层**：工具/工作流。
- **（r972A-3）MCP 工具目录写在 `tool_search` 描述尾部，且有四重有界：精确 catalog ID + 不可信标注、名字白名单 ≤128 字符、描述一行 ≤96 字符（NFKC + 去控制/不可见/双向覆盖/私用字符与反引号）、总预算 4,096 UTF-8 字节≈1,000 token**：**当目录含被延迟的 MCP 工具时，`tool_search` 描述以一份它们的目录结尾**；**名字只在使用安全标识字符 `A-Z a-z 0-9 _ . : -` 且不超过 128 字符时才列出，其他名字计入每服务器一行**；**描述压成一行、最多 96 字符；OpenClaw 做 Unicode NFKC 归一化，去掉控制、不可见格式、双向覆盖与私用字符，去掉反引号，并折叠空白与换行——因此描述不能另起一行或模仿标题与页脚**；**目录限制 4,096 UTF-8 字节，约 1,000 token**。→ 判据：**"服务端给的元数据"必须按不可信渲染处理**；不做字符类与长度清洗，工具描述就是注入位。**提升层**：工具/治理。
- **（r972A-4）选择的降级顺序是确定的：装不下先丢描述保名字，再按服务器折成计行（工具最多的服务器先），最后把剩余服务器并入一行；服务器绝不静默消失，省略名字时结尾指回 `tool_search`**：**行装不下时，OpenClaw 先丢描述保名字；名字仍装不下时，工具最多的服务器变成计行，如 `- github server: 40 tools, names omitted`；连计行都装不下时，剩余服务器并入最后一行的计数；服务器绝不会被静默省略，省略名字时有一行结尾指向 `tool_search`**。→ 判据：**溢出时保"可发现"而不是保"好看"**；静默丢服务器，模型会以为能力不存在。**提升层**：工具/工作流。
- **（r972A-5）`include`/`exclude` 选择器：字段内 AND、列表间 OR、排除永远优先；`source` 取 openclaw/mcp/client，MCP 来源不从名字前缀推断；`name` 做既有归一化（去空白、小写、`bash`→`exec`）且只支持 `*` 通配、无正则；选择器是呈现控制不是授权；同名工具被拆到两侧时用精确 catalog ID，裸名调用被拒**：**每个选择器必须含 `source`、`name` 或两者；空选择器、空白名字、不支持的来源与未知字段被拒**；**一个选择器内的字段是 AND，一个列表内的选择器是 OR；排除永远优先于包含**；**这些是呈现控制，不是授权：allow/deny、沙箱、provider 与会话限制仍在目录选择前生效**；**若选择器把同名工具拆到直连与被延迟两面，用被延迟工具的精确 catalog ID；它的裸名不会被列为唯一可调，仅按名的目录调用会被拒绝而不是选到另一个属主**。→ 判据：**过滤要写清"不改变权限"**；否则一次 include 就会被误当成授权。**提升层**：治理/工具。
- **（r972A-6）客户端工具刻意不进 MCP 目录——它们每次请求都可能变，列进去会让 `tool_search` 描述乃至缓存前缀每轮变；目录每轮开头重建，`tools/list_changed` 下一轮生效；失败/超时的服务器当轮既不在目录也不在 `tool_search`，后台重试后再列出；无效参数诊断有界且密钥脱敏**：**客户端提供的工具不列出——它们可能每次请求都变，列出会让 `tool_search` 描述、进而让缓存提示前缀每请求都变**；**目录在每轮开始时重建，因此服务器的 `tools/list_changed` 更新在下一轮生效；某服务器失败或超时，当轮既不在目录也不在 `tool_search`；OpenClaw 重试该服务器，后续轮在其连接后列出工具**；**OpenClaw 自有工具的无效参数会带上可渲染的有界期望输入签名，并在被拒字段处附上收到的类型；短标量预览可暴露序列化错误，如 `"10"` 而非 `10`；敏感字段与已注册密钥脱敏，任意文本与容器内容不予展示；诊断有界，且无效参数仍在目标工具执行前失败**。→ 判据：**缓存稳定性优先于信息完整**；把易变项放进缓存前缀，省下的 token 会被每轮失效吃掉。**提升层**：工具/工作流。

## r975B2 · 前瞻记忆省上下文六条：把"该记得的事"移出常驻上下文 · 匹配零模型调用 · 候选扫描设上限 · 触发预算保守 · 无活跃即零维护 · 取消是持久状态（来源：OpenClaw 官方《Standing intents》`docs.openclaw.ai/concepts/standing-intents.md` 7,042 B / `f5e4f1c3989b`，2026-11-20 实拉）

- **（r975B2-1）前瞻记忆存库、不存上下文：条件式未来指令（"提到发布候选时提醒我核对回滚负责人"）存进拥有 agent 的 SQLite，在合规交互回复前检查；命中时主回复只收到一个**有界隐藏上下文块**（如 `Standing intent (created 2026-07-27): Confirm the rollback owner.`）**：立一个 standing intent 是事件条件式指令，存于拥有 agent 的 SQLite，在合规交互回复前检查；命中时主回复收到一个有界隐藏上下文块**。→ 判据：**常驻上下文只放"现在要用"的**；把几十条待办常驻提示，等于每轮都为不用的事付费。**提升层**：上下文/工具。
- **（r975B2-2）匹配路径不调模型：规则式 FTS 关键词预过滤，比较文本小写并 NFC 归一化，且**不改**存储描述与注入文本；候选只在"某一触发条目的每个词都命中"时才烧；命中后再同步复核频道/发送者作用域、过期、冷却、火力预算**：**在合规用户回合，OpenClaw 对已武装的 intent 做规则式 FTS 关键词预过滤；比较文本小写化并 NFC 归一化，不改变存储的描述或注入文本；一个触发词以整词出现才匹配；仅当至少一个已配置触发条目中每个词都命中时候选才烧；随后在同步事务里用权威 SQLite 行复核频道作用域、发送者作用域、过期、冷却与火力预算**。→ 判据：**"要不要提醒"这类判定优先用零成本规则**；每轮上模型判断触发，成本随轮数线性上涨。**提升层**：工具/上下文。
- **（r975B2-3）候选扫描有硬上限：每回合至多 256 个作用域内候选，防止嘈杂触发集拖慢回复路径；含 CJK 的回合在索引扫描后追字面候选并**共享**该上限，已有整词匹配优先**：**匹配每回合至多扫描 256 个作用域内候选，使嘈杂触发集不能拖慢回复路径；含 CJK 的回合在索引扫描后做字面候选扫描并共享该上限，因此既有整词匹配保持优先**。→ 判据：**"提醒规则"也要有扫描预算**；不设上限，规则一多就把正常回复拖死。**提升层**：工具。
- **（r975B2-4）触发预算保守默认，先限流再谈聪明**：默认冷却 **24 小时**、最多触发 **3 次**、过期 **90 天**；`maxFires` 必须为正、`cooldownSeconds` 可为 0；小数、负数、非数字字符串按整数类型错误**直接拒绝**；要按钟点提醒就该走既有调度任务，而不是造一个 standing intent**。→ 判据：**先给"重复打扰"设硬闸**；无冷却无上限，前瞻记忆退化成每轮都提醒。**提升层**：工作流/工具。
- **（r975B2-5）没有活跃 intent 就不做周期维护：Gateway 的插件调度器只在**下一个已知 deadline**跑过期与冷却维护；创建或修改 intent 会刷新该 deadline；无活跃 intent 时**不跑**周期数据库检查；启动时处理逾期 deadline**：**Gateway 的插件调度器在下一个已知 deadline 跑过期与冷却维护；创建或更改 intent 刷新该 deadline；没有活跃 intent 时不做周期数据库检查；启动处理逾期 deadline**。→ 判据：**空转是最容易被忽略的成本**；常驻心跳扫描，什么都不发生时也在烧资源。**提升层**：工具/工作流。
- **（r975B2-6）取消是显式持久状态，绝不从对话里推断**：取消必须**显式**针对某个 intent；存储行转 `cancelled` 后不再能触发；OpenClaw **从不**从普通对话推断取消；引用 ProEvent（arXiv:2607.17701）"proactive 系统常过度行动且难以处理事件取消"，所以取消是**持久状态而非模型判断**；另有 `pending/armed/fired/done/cancelled/expired` 六态生命周期，火力耗尽转 `done`、过期转 `expired`**。→ 判据：**"别提醒了"要落成一条可查的状态迁移**；靠模型理解"算了"，下次还会提醒，且无从审计。**提升层**：治理/工作流。

## r976C · 搜索与抓取的预算/缓存六条：两万字符共享预算 · 四种闭合形状不透传 · fetch 元数据分摊 · spill 只在有正文时建 · 取消即拒不入缓存 · 硬顶与重定向复检（来源：OpenClaw 官方《Web search》`docs.openclaw.ai/tools/web.md` 38,574 B / `985360869705` + 《Web fetch》`docs.openclaw.ai/tools/web-fetch.md` 16,680 B / `f944c92fe409`，2026-11-20 实拉）

- **（r976C-1）结构化搜索结果共用 20,000 字符预算，且分配方式不能饿死后面**：URL 与净化后的正文共享这一个预算（外部内容信封不计），**URL 先预留**；正文按“从短到长”分配，但**不改 provider 的结果顺序**——长开头的 snippet 因此吃不掉全部预算、后面每条都能分到一份。净化膨胀也计入预算，任何截断都置 `truncated:true`。
- **（r976C-2）搜索输出只有四种闭合形状，专有字段一律不透传**：`error` / `results`（结构化 provider）/ `answer`（合成型 provider）/ `raw`（两者都不匹配的插件载荷，原样兼容）。规范化分支**不**透传 provider 专有字段（原始分数、摘录、相关搜索、内联引用偏移、模型 id、会话元数据）；这些正是要用的东西时，改用 provider 的专用工具，而不是指望通用 `web_search` 带回来。
- **（r976C-3）`web_fetch` 的 `maxChars` 是“标题+警告+正文”共用的一个池**：`text`/`title`/`warning` 共享 `maxChars`（含封装）；标题与警告各最多 256 字符、两者封装合计 ≤512 且 ≤`maxChars` 的一半；**warning 优先于 title**，没用的元数据空间留给正文；元数据被截短或省略时 `truncated` 也为 true，但**不**产生正文 spill 文件；`length` 是封装后 text 长度、`rawLength` 是封装前抽取长度。
- **（r976C-4）截断落盘要能区分“有部分正文”与“只是元数据被砍”**：超限内容写入私有临时文件并返回 `spill:{path, chars, truncated?}`；`truncated` **只在**该文件确实含部分源内容时才出现——只砍元数据不建 spill。判据：看到 spill 才说明正文被截，别把元数据截断误判成正文丢失。
- **（r976C-5）缓存与取消的边界是“取消即失败”，不是“有缓存就给”**：结果缓存 15 分钟（可配）；`cacheTtlMinutes:0` 同时绕过读与写的缓存，正值只限制**本次请求**复用、旧条目仍按原截止过期；取消发生在抓取、回退处理或连接清理时，调用被**拒绝**而不是返回成功、也不写缓存；已取消的调用即使有缓存结果也拒绝；provider 忽略取消时 core 拒收迟到结果；Readability 抽取一旦进了 worker 就按既有 HTML 限制跑完、迟到结果丢弃。
- **（r976C-6）下载/截断有硬顶，重定向要复检**：`maxCharsCap` 是 `maxChars` 参数硬顶（默认 20,000）；`maxResponseBytes` 默认 750,000（可配 32,000–10,000,000）先截下载；`maxRedirects` 默认 3 且每个重定向都重新做私网/主机检查；`timeoutSeconds` 默认 30。判据：调大 `maxChars` 别指望超过 `maxCharsCap`，先看这两个顶。

## r980A · 工具输出压缩的可验证性六条（来源：docs.openclaw.ai `tools/tokenjuice` 249,677B / 99c7cb908ebf，2026-11-20 r980A 本轮实拉）

- **★装上压缩插件 ≠ 输出真被压缩，验证要看"交付给 agent 的那份结果"**：native codex-rs 的 shell 结果原样保留；Code Mode 里只有内层 OpenClaw shell 结果在序列化给 JS 调用方之前过中间件，**外层 JS 结果不变**（可能装着文件内容、schema 或多个工具的结果），不能把外层信封当成 shell 输出一起压缩。检查插件配置、插件 inspection 都不算证据，`Check the output delivered to the agent, not only plugin inspection`；短输出与精确整文件读取**会刻意保持原样**。→ 判据：**"我开了 reducer"不是省 token 的证据**，拿不到被压缩后的交付体就别宣称收益。
- **★安全清单是"按命令形状"分档，不是一刀切**：精确整文件内容读取**保持 raw**；独立的仓库盘点类命令**可压缩**；**不安全的混合命令序列保持 raw**；且压缩层**不改 shell 输入、不重跑命令、不改 exit code**。→ 判据：**压缩只动"可以丢细节而不丢判断"的输出**；把带副作用的混合序列塞进 reducer，等于拿可复现性换 token。
- **★规则缓存按"选中的工作目录"记账，128 个不同目录后释放**：Tokenjuice 在结果用过 **128 个不同 selected working directories** 后释放编译规则缓存；**被忽略的 fallback 目录不计入**；释放后活跃项目在下一个合格结果上重载规则；**规则选择始终按命令的 cwd**。→ 判据：**多 worktree 并行时缓存会周期性掉温**，这是有界内存的设计而不是故障；把"某次变慢"当归因于 reducer 失效会查错方向。
- **★基准必须同源，否则省下来的数字不可比**：比较两轮要**同 source revision、同任务、同模型、同有效 reasoning effort、同 tool mode、同验证范围**，并以**实际生效的设置**为准；统计**完整任务**——含失败命令、后续模型请求、被省略输出的恢复；**缓存输入单列，不并入总量**。→ 判据：**"小输出 = 省钱"是伪等式**：省了工具输出却多跑两轮模型，净成本可能更高。
- **★失败面与短输出对照不能从基准里剔掉**：要验证 agent **仍能诊断失败**、**exit code 保持完整**；测试类命令可能被**通用 reducer 顶替**专用 reducer，需检查**实际选中的 reducer**；判断压缩后的诊断是否够用时**保留 raw 输出对照**。→ 判据：**只测成功路径的压缩率，会把排障能力悄悄压没**。
- **提升层**：工具（reducer 集成边界与缓存记账）/ 工作流（压缩收益的同源基准与失败面验证）/ 可复用 Skill（"装了≠生效、看交付体"的核查清单）。触发词：safe-inventory policy、128 distinct selected working directories、delivered output、same source revision、exit codes remain intact、Code Mode envelope。

## r981A · 前缀缓存的血缘与钉住六条（来源：docs.openclaw.ai `reference/prompt-caching` 410,690B / sha256 eb248524cb0a，2026-11-20 r981A 本轮实拉；逐串命中 `Changing the model always starts a different cache lineage` / `can also invalidate reuse even when the prompt and model stay the same` / `does not necessarily delete the provider's older cache entry` / `the absence of telemetry does not mean the provider processed every token again` / `never rewrites that definition` / `Actual compaction or reset starts a new prompt series`）

- **换模型=换血缘，换思考档位也可能换血缘**：缓存复用取决于 provider 请求配置而非仅 prompt 文本——**改模型永远开一条新血缘**；**改 thinking / reasoning 等级即使 prompt 与模型不变也可能让复用失效**（Anthropic 文档同样把 thinking budget / effort / mode 列为失效条件）。→ 判据：**"我们没改提示词"不是缓存一定命中的理由**——档位也是请求配置。这条修正了"改 effort 不使缓存失效"的单面说法：**OpenAI Responses 路径能保留原 effort 并追加 turn-scoped 控制，不代表所有 provider 都如此**；跨供应商不要把一条结论当通则。
- **要缓存连续就在建会话时定好模型与档位，中途改就重开会话**：规划中的变更→**新会话**，不要在长会话里换档位再期待命中。
- **失效≠删除**：复用失效只是**下一次请求 miss**，**不一定在正常过期前清掉 provider 侧旧缓存条目**——别把"我改了前缀"当成"旧缓存已销毁"的成本/隐私结论。
- **没计数器不等于全量重算**：provider 不提供 cache 计数时**命中率是未知**，不能读成"它把每个 token 都重算了一遍"；有实时非零值就用实时值，没有才回退 transcript 里最后一条 usage。
- **工具定义是"钉住的字节"，刷新不重写它**：会话建立时捕获的能力与动作 schema 会在 checkpoint 里留存，**后续发现或重连只通过工具结果报告当前能力，从不改写定义**；只有真实的配置 / 技能 / 工具刷新才生效，**per-turn 的 prompt-hook 限制只门控执行、不冻结工具集**。
- **压缩或重置才开新 prompt 系列，权限变更不必换系统提示**：真正发生的 compaction / reset 开新系列；**权限变更通过执行门与历史内指令即时生效，不需要替换早先的 system prompt**——想靠"重写系统提示"来改权限，等于顺手把整段前缀缓存打掉。
→ **提升层**：工具（缓存工程）/ 工作流（会话选型）。触发词：cache lineage、缓存血缘、换档位失效、thinking 失效缓存、失效不等于删除、无计数器未知、live 值优先、工具定义钉住、prompt 系列、权限变更不换系统提示。

## r981C · Token 记账的四类隐形开销六条（来源：docs.openclaw.ai `reference/token-use` 285,060B / sha256 97f657453f0f，2026-11-20 r981C 本轮实拉；逐串命中 `Provider wrappers or safety headers (not visible, but still counted)` / `caps a single tool result at 30% of the` / `16 budget characters (about four estimated tokens) per code point` / `Large provider windows are not enabled automatically when they materially` / `Skills list (metadata only`）

- **看不见的也计数**：provider wrapper、安全头这类**模型看不到但确实进上下文**的内容照样占额度。→ 判据：**"我只发了三句话"不能解释账单项**——先扣掉系统提示、工具 schema、包装层。
- **单条工具结果有独立上限：占上下文份额约 30%**：运行时 context-share guard **把单个工具结果封顶在上下文的 30%**，工具结果上限又由**有效模型上下文**推导。→ 判据：**一条巨长输出就能吃掉三分之一预算**——大结果先裁再进，别指望总量还宽裕。
- **稀有文字按码点加权，估的不是 UTF-16 长度**：预算用**保守加权字符估算**——Tangut / Khitan Small Script / Nushu 与其他补充 CJK 一样按**每码点 16 预算字符（约 4 token）**计；**这不会改 provider 报的 usage**。→ 判据：**"字符数很小"在生僻字/古文/少数民族文字文本里会严重低估**；估预算要按脚本加权，别用 strlen。
- **大窗口不自动开**：**当大 provider 窗口会实质改变成本或延迟时，系统不自动启用它**（例如 GPT-5.5/5.6 的 token 总窗口默认只开较小的活跃输出额度，且 OpenAI 对长上下文另行加价）。→ 判据：**"窗口有 1M 就以为能用 1M"**——默认活跃额度、输出额度与长上下文定价是三件事。
- **图像先降采样再进 transcript / 工具载荷**：降低 vision token 与载荷体积是**默认动作**，不是可选项。
- **技能只放元数据、指令按需加载；大注入文件会被截断并留指针**：系统提示里技能列表**只有 metadata**，指令按 `skills` 工具按需读；**大注入文件超限即截断**，只留**记忆指针**，常规回合走 memory 工具按需取（工具被禁 / 记忆检索不可用 / 工作区不匹配时回落到有界 turn-context 路径）。
→ **提升层**：工具（token 记账）/ 工作流（预算估算）。触发词：隐形开销、wrapper 也计数、单结果 30%、加权字符、16 预算字符、生僻字低估、大窗口不自动开、图像降采样、技能只放元数据、记忆指针。

## r984A · 搜索工具的"可用"是三件事：开着、配好、真能用（来源：docs.openclaw.ai `tools/web` 363,318B / `63932d727fbf`，2026-11-20 r984A 本轮实拉；逐串命中 `separates whether search is enabled from whether a provider is configured and working` / `It does not prove that the provider accepts the credential or is reachable` / `configuration presence is not a health check` / `Explicitly disabled or policy-denied search does not produce a missing-configuration hint` / `continue to read current credentials at execution time`；与 §r976C 分工——那条管搜索结果的预算/缓存/闭合形状，本条管"搜索能力到底在不在"的状态语义）

- **（r984A-1）搜索结果的有效路由有四种，别把"开着"当成"能用"**：选择 agent 与模型后可看到**实际生效的搜索路由**——**原生搜索（native search）/ 托管 provider / disabled / unavailable**。原文明确把三件事分开：**搜索是否启用**、**provider 是否已配置**、**provider 是否真的在工作**。→ 判据：**"我开了搜索"只回答第一问**；要让 agent 真能搜，得看它的有效路由落在四档里的哪一档，`unavailable` 与 `disabled` 是两种不同的病。

- **（r984A-2）凭据在场不等于健康，provider 测试也只证明"那个服务"能跑**：配置里"有凭据或配置信息"只能说明**信息在场**，**不证明 provider 接受这个凭据、也不证明它可达**；测试命令是**按该 provider 的正常账户限额与计费**真发一次查询并给延迟，**它检查的是这个服务本身，不证明某个外部 harness 用过它**（原生搜索跑在模型或 harness 内部）。配置无效或不可用的 provider **保留它自己的诊断**，而不是被笼统归成"没配"。→ 判据：**"配了 key 为什么还搜不到"**——先跑 provider 测试拿真实延迟/错误，别拿配置文件当证据；**"测试过了为什么 agent 还没搜"**——测试证明服务，不证明调用路径。

- **（r984A-3）缺配置要给安装提示，被策略禁掉不给——两种"没有"必须说不同的话**：当**没有任何托管 provider 被配置**时，该搜索工具会**从 agent 的工具清单里整体省略（包括 Tool Search 与 Code Mode 目录）**，并在没有原生搜索的轮次里给一条**简短的配置提示**；而**显式禁用或策略拒绝的搜索不产生"缺配置"提示**——因为它不是配错了，是不许用。**新的工具上下文会拿到已完成的配置，已经在用的工具则在执行那一刻读当前凭据**。→ 判据：**"提示我配 key"只能是配置缺失的信号**；策略拒绝却提示配置，会把人引去改错的地方。工具清单里"少了一个工具"有时是**配置缺**、有时是**策略拒**，先分清再动手。

- **提升层**：工具（能力状态语义与提示分流）/ 工作流（排障顺序：状态→测试→调用路径）。触发词：effective search route、native search、managed provider、disabled、unavailable、credential present is not reachable、provider test bills the account、does not prove the harness used it、tool omitted from catalog、setup hint only when unconfigured、policy-denied no hint、credentials read at execution time。

## r984B · 大活先跑"免费的确定性那段"再花钱：两段抽取 + 增量重抽 + 按预算截答（来源：同上 `skills/graphify/skill.md` 43,126B / `0a3c5561e75e`，2026-11-20 r984B 本轮实拉；逐串命中 `structural extraction (deterministic, free) then semantic extraction (Claude, costs tokens)` / `--update` 只重抽新增或变更文件 / `--cluster-only` 只重跑聚类 / `budget aware output: rank by relevance, cut at budget (~4 chars/token)` / `default 2000`；与 §r804A 嵌入缓存分工——那条管"别重嵌没变的文本"，本条管"整条流水线的成本段位"）

- **（r984B-4）抽取拆两段：结构抽取免费且确定性，语义抽取才计费**：先用 AST 做**结构抽取（确定性、零成本）**，再让模型做**语义抽取（花 token）**；代码文件先跑 AST，之后才进语义段。→ 判据：**"上模型之前能不能先算出来"**——import/调用/引用这类关系不需要模型；把它们先抽干，语义段只补模型才看得出的部分，等于把最贵的一步缩到最小。

- **（r984B-5）三种重跑档位要分清：`--update` 只重抽新增/变更文件、`--cluster-only` 只重跑聚类、全量才重抽一切**：增量档靠内容哈希判断哪些文件变了；只改聚类参数时**不重抽边**。→ 判据：**"改了个聚类参数就把全部文件重抽一遍"是纯浪费**；重跑前先问"变的是内容还是视图"。

- **（r984B-6）检索结果按 token 预算截断，并告诉调用方怎么要更多**：输出**按相关性排序、到预算就切**（约 **4 字符/token** 估算），**默认 2,000**，可用 `--budget N` 调大；被截断时在文末给出提示（"truncated at ~N token budget - use --budget N for more"），而不是静默截。→ 判据：**截断必须自带"如何取全"的出口**；只截不提示，会让下一轮把"没返回"当成"不存在"。

- **提升层**：工具（成本分段与增量重跑）/ 工作流（按预算取答并留出口）。触发词：structural extraction deterministic free、semantic extraction costs tokens、AST first、--update only changed、--cluster-only、budget aware output、4 chars per token、default 2000、truncated notice。

## r993A · 工具名长度预算要算上服务器名前缀：客户端限的是"全名"，长服务器名吃掉每个工具的额度（来源：pipedream 官方文档 `connect/mcp/users.md` 5,411B / dbd35bb09b3d，2026-11-20 r993A 一手实拉逐串命中 `recommends a 128-character limit for tool names, but each client can define its own limit` / `Tool names include the MCP server name you choose` / `"My Pipedream Automation MCP Server" adds 34 characters to every tool name, while "PD" only adds 2`；对 r972A-3 §名字白名单 ≤128 的增量合并——那条管目录侧名字清洗上限，本条管客户端侧全名构成与预算分配）

- **★MCP 工具在客户端呈现的名字=服务器名前缀+工具名，128 字符只是规范建议、各客户端上限自定——服务器命名是全体工具的共享预算**：给服务器起名"My Pipedream Automation MCP Server"给每个工具名加 34 字符，起名"PD"只加 2；遇到工具名超长报错，第一动作是缩短服务器名而不是改工具名。判据：**"工具名没超 128 为什么被拒"先算前缀**——长度校验发生在拼接后的全名上；**服务器名要按"乘以工具数"的总成本起**，短名是零成本优化。**提升层**：工具（命名预算）/ 工作流（MCP 接入排障）。触发词：工具名全名、服务器名前缀、128 建议非硬限、客户端各自上限、缩短服务器名、前缀乘工具数。

## r997B · 双序列化器双语境：紧凑 JSON 进提示词，pretty JSON 给人读（来源：github.com/n8n-io/skills `n8n-expressions-official/SKILL.md` 21,281B `62659f76ca5a`，2026-11-20 r997B 全文实读；mts 内 toJsonString/紧凑/pretty 0 命中；agent-evaluation r991B-2 用过 .toJsonString() 但只管评测格式对齐，本条收其 token 纪律本体；与 av r996B"存储格式≠接口格式"互补——那条管跨边界形状，本条管序列化器按读者选择）

- **★同一份数据进不同语境用不同序列化器，选错直接烧 token 或毁可读性**：①**`.toJsonString()`（紧凑）→ AI 提示词**的正典序列化器——更小、更省 token、在 prompt 模板里更易扫读；②**`JSON.stringify(value, null, 2)`（pretty）→ 人读场景**的正典——邮件正文/Slack 消息/调试输出。**pretty-print 进 LLM 提示词=浪费 token+ clutter 模型上下文**（缩进与换行对模型无语义增益）；紧凑 JSON 进邮件=人不可读。判据：**序列化器按读者选，不按习惯选**——"JSON.stringify 一把梭"在提示词路径上是持续的 token 税；数据进 prompt 前过一遍"这是给模型还是给人"的判别。与本套件"输出贵 5 倍故言简意赅"同族：那条管输出长度，本条管输入侧数据嵌入的格式税。**提升层**：工具（序列化器选择）/ 工作流（prompt 数据嵌入纪律）。触发词：toJsonString 紧凑、stringify null 2 pretty、提示词用紧凑、人读用 pretty、缩进换行无语义增益、格式税、按读者选序列化器。

## r1033B · 实测得来的三条 token 经济学：成本降幅由 cache-write 决定 · "说少"只值 3% · 重复脚本固化成块（来源：github.com/JuliusBrussee/caveman `README.md`（v5.1.0，SHA `d4a620ab75fc1bb64e36695a7fc7c3b8109017b3`）经 GitHub 工具实读，2026-12-02 r1033B；逐串命中 `total input tokens drop 16.3%` / `cuts provider cache-write tokens 57.2%` / `3% shorter than "Answer concisely."` / `cavemanning your prompt makes answers worse` / `397 → 76` / `394 times` / `9.57% of task cost`）

- **★成本降幅 ≠ token 降幅：杠杆在「新鲜工具输出的 cache-write」，不在总输入量**：原文的账本是——32 个任务总输入 token 只降 **16.3%**（2,447,108 → 2,047,020），但会话成本降 **42.9%**（$1.6615 → $0.9482）。机制写得很直白：system prompt 与工具定义在两侧都命中 prompt cache（**0.1× 读价**），而**新鲜工具输出付 1.25× 的 cache-write 价**；把工具输出在线上压掉 85.7% 后，provider 的 cache-write token 降 **57.2%**（497,432 → 212,966）。→ 判据：**"总量差不多所以没必要压"是错的**——同样 100 万 token，命中的是 0.1 倍、新写入的是 1.25 倍，差 12.5 倍；优化顺序应是**先压单次就很大、且每次都要重新写入的工具输出**（日志、diff、JSON、测试输出、网页正文），最后才动对话历史。
- **★"说少"的边际很小，"读少"才是主项；而且千万不要把用户提问也压缩**：实测 `/caveman` 相对 `Answer concisely.` 基线只再省 **3%**（4,119 vs 4,334 tokens），`/ultracave` 才到 35%；作者自己写明 "new models already know it"。同时引用 Adobe 研究：**把用户 prompt 也 caveman 化会让答案变差**，所以该工具**从不改写用户提问**。→ 判据：**输出侧省 token 的上限很低且会伤可读性**；真正该动的是输入侧（工具输出、旧结果、工具清单）。**任何"把用户的话改写得更短再喂模型"的做法都要停**——省的是输入侧自己的冗余，不是用户的表达。
- **★压缩有豁免清单：否定词、数字与单位、代码/命令/路径/错误原文一律逐字保留；安全警告、不可逆操作、用户困惑时切回完整句**：原文规则——"Articles can go. *not*, *never*, *no*, *only* never go. Numbers and units stay exact."；"Payload verbatim: Code, commands, paths, and error messages untouched, character for character"；"Security warnings, irreversible actions, and confused users get full sentences."。→ 判据：**压缩破坏语义的第一现场是否定词被吃掉**（"not required" → "required"）与单位被抹掉（"500 ms" → "500"）；写任何压缩/摘要指令时，把这三类列成白名单，并给"何时停止压缩"的显式出口。
- **★重复写同一段脚本是隐性成本：一周同脚本被重写 394 次，Purdue 测得最高占任务成本 9.57%——固化成一个命名块后测试输出 397 → 76 tokens**：原文 Blocks 段——agent 每次会话重写同一脚本再丢掉；`test-summary` 把 326 个测试的 10,561 tokens 输出压到 76。作者同时保留失败案例：`grep-defs` 块**输给裸 `grep -n`**（489 vs 250），不神化。→ 判据：**同一命令/查询模式重复 ≥3 次就固化成块并写进项目指令文件**（不是记在脑子里）；固化后要像代码一样过 PR 校验，且允许"某块不如原生命令"的记录存在——否则会为了统一而统一。
- **提升层**：工具（cache-write 优先级、豁免清单）/ 工作流（先压工具输出后压历史、重复脚本固化阈值）/ 模型（不重写用户提问的边界）。触发词：16.3% vs 42.9%、0.1× 读价、1.25× cache-write、先压新鲜工具输出、3% 边际、不要压缩用户 prompt、否定词保留、数字单位保留、payload verbatim、安全警告切完整句、394 次重写、9.57% 任务成本、397→76、grep-defs 反例。

## r1052C · 页面/结构类输入先"按需裁剪"再进上下文：默认最小可操作集（来源：同上 agent-browser snapshots 页的过滤矩阵 `-i / -c / -d / -s / -u`，与 diffing 页 `--selector`；2026-12-03 r1052C 实拉）
- **★默认档位选"可操作集"，不是"全量树"**：`-i` 只保留按钮/链接/输入，通常比全树小一个量级。→ 判据：**先问"这一步要操作还是要读"**：要操作就给交互集，要证据才给文本/全树。
- **★三个正交旋钮：范围、深度、密度**：`-s` 限定区域（减少无关分支）、`-d` 限层深（砍掉深层嵌套）、`-c` 去空结构（去壳）；`-u` 是唯一"加信息"的开关，按需开。→ 判据：**压缩先砍范围，再砍深度，最后才砍密度**；顺序反了会先丢掉关键上下文。
- **★压缩后要保留"定位锚"**：无论怎么裁，元素编号/选择器/标题必须还在，否则省了 token 却没法执行。→ 判据：**裁剪产物的可用性检验=能否直接对其中一项发起操作**。
- **提升层**：工具（抓取档位）/ 可复用 Skill（上下文预算）。触发词：interactive snapshot、compact、depth、selector scope、include urls、minimal operable set。

## r1053B · 给模型看的结构化结果优先"紧凑文本树"，不是 JSON、更不是原始 DOM（来源：agent-browser.dev/introduction 260,306B / `7255ae5365c2`，2026-12-03 r1053B 实拉；逐串命中 `Compact text output uses fewer tokens than JSON, designed for AI context efficiency` / `Text output uses ~200-400 tokens vs ~3000-5000 for full DOM` / `Ref-based: Snapshot returns accessibility tree with refs for deterministic element selection`）
- **★同一份结构有三种表示，选最省的那种**：紧凑文本树 ≈200-400 token，完整 DOM ≈3000-5000 token，**差一个数量级**；JSON 居中且引号/括号都是纯开销。→ 判据：**先算"这份结构要占多少 token"再决定格式**；默认塞 JSON/DOM 等于开局就用掉一半预算。
- **★树要带"可引用编号"才有用**：每节点一个 ref，后续操作引用编号，不再回查原结构。→ 判据：**省 token 后还能否直接发起下一步操作**；不能，就只是摘要不是可用表示。
- **★"给模型看"与"给程序读"分开**：程序间交换用 JSON，进上下文用紧凑文本。→ 判据：**同一数据两种序列化并存时，进 prompt 的那份必须是文本版**。
- **提升层**：工具（输出序列化）/ 可复用 Skill（上下文预算）。触发词：compact text output、fewer tokens than JSON、200-400 vs 3000-5000、accessibility tree with refs、deterministic element selection。

## r1055A · 重复截图要"未变即不返回"，大盘响应要"服务端先裁字段"（来源：agent-browser.dev/files 4,275B / `0a2a220aafed` + /network 30,752B / `5c9b0d2051d8`，2026-12-03 r1055A 实拉；逐串命中 `Prefer --if-changed for repeated captures: skipping unchanged images is the most token-efficient option` / `later unchanged captures omit it` / `JSON includes changed, revision, and pixelChangeRatio` / `--fields returns only those fields. Use them to keep large responses out of the agent's context` / `Unknown field names fail with the list of valid ones`）
- **★周期性截图默认开"未变即省略"**：`--if-changed` 首次给路径，之后未变就不返回图片，只给 `changed/revision/pixelChangeRatio`；`--threshold` 会隐含开启并把小幅变化当未变。→ 判据：**同一页面反复截图的成本应按"变化次数"计，不按"截图次数"计**；不判断变化就每次都把整张图塞进上下文，是最贵的省事。
- **★大响应在工具侧裁剪，不要拉回来再让模型挑**：`--where` 过滤条目、`--fields a,b.c` 只回指定字段、`--limit n` 限条数。→ 判据：**"先取全量再总结"应改成"查询时就只要需要的字段"**；裁剪发生在数据源侧，token 才真的不产生。
- **★裁剪参数拼错要显式失败**：未知字段名报错并列出合法字段，而不是静默返回空集。→ 判据：**空结果必须能区分"真没有"与"字段名写错"**，否则会把参数错误当成业务结论。
- **★抓包落盘也要分级**：HAR 默认把文本类响应体内嵌（单条上限 2 MB），`--content none` 只留尺寸与 MIME；含 cookie/token 的 HAR 按敏感文件对待。→ 判据：**为了"以后可能要看"而全量抓响应体，是把存储和泄露面一起放大**。
- **提升层**：工具（截图/查询裁剪）/ 工作流（上下文预算）。触发词：--if-changed、pixelChangeRatio、skipping unchanged images、--fields、--where、--limit、unknown field names、HAR --content none、2 MB per body。

## r1055B · 外部工具目录"先摘要、后取 schema"：预算分级且永不截断标识（来源：agent-browser.dev/webmcp 7,319B / `9d9698dda7d7`，2026-12-03 r1055B 实拉；逐串命中 `Catalogs of up to four tools list full descriptions when they fit in 4 KiB of JSON` / `Larger catalogs are limited to 16 tools and 4 KiB, with descriptions shortened to 160 bytes plus a truncation marker` / `Names and frame identities are never cut into unusable identifiers` / `Schemas and annotations are never included proactively` / `Unchanged catalogs and pages without tools add no context`）
- **★目录只给摘要，schema 按需单取**：宣告阶段不带 schema/annotations；需要参数时用 `list <tool> --frame <id> --json` **只取选中那一个**。→ 判据：**"先把所有工具的参数都拉下来"是预算自杀**——先摘要定位，再按需取一个。
- **★摘要本身有硬预算与降级顺序**：≤4 个工具且塞进 4 KiB 才给全描述；更大目录限 16 个、描述压到 160 字节加截断标记。→ 判据：**降级先砍描述、绝不砍标识**——name/frame id 被截断就等于工具不可调用。
- **★"无变化"必须零上下文**：目录未变、页面无工具都不追加内容；只有全量记录变化才更新。→ 判据：**重复宣告=重复计费**；把"每次导航都报一遍目录"当保险，等于每页都付一次目录钱。
- **★压缩/接管会话后要主动重建目录**：上下文被压缩或加入既有浏览器会话后，用 `list` 恢复，而不是假设还记着。→ 判据：**目录属于易失上下文**，不在压缩后重建就会出现"工具名记得、参数记错"。
- **提升层**：工具（延迟加载）/ 工作流（上下文预算）/ 可复用 Skill（摘要-按需取模式）。触发词：deferred schema、4 tools 4 KiB、16 tools、160 bytes、truncation marker、never cut names、no context when unchanged、list after compaction。


## r1063B · 帮助文本就是上下文预算：逐级发现，每个 `--help` 自带可复制示例（来源：同上 `cli-for-agents/SKILL.md`；逐串命中 `Agents discover subcommands incrementally: mycli, then mycli deploy --help. Do not print the entire manual on every run` / `Let each subcommand own its documentation so unused commands stay out of context` / `Every --help includes Examples with real invocations. Examples do more than prose for pattern-matching` / `Options: --env Target environment` / `Examples: mycli deploy --env staging`）
- **★帮助要"按层给"，不是"一次给全"**：顶层只列子命令，子命令的 `--help` 只解释自己；不用的命令不进上下文。→ 判据：**一次运行只付它用到的那一层文档钱**——把所有子命令的手册塞进顶层 help，等于每个任务都为全库付费。
- **★每个 `--help` 必须有可直接复制的真实调用示例**：示例比散文更适合模式匹配，agent 会照抄示例而不是读完整段说明。→ 判据：**示例要能原样跑通**（含占位符的写法要显式标出）；写"支持指定环境"而不给命令，等于没写。
- **★文档归属跟着命令走**：子命令自己拥有自己的文档，新增命令不必改顶层。→ 判据：**加功能只动一个地方**，否则顶层 help 会随功能增长腐化，最后没人维护。
- **提升层**：工具（help 结构）/ 工作流（按需取文档）/ 可复用 Skill（帮助写法）。触发词：discover subcommands incrementally、do not print entire manual、each subcommand own its documentation、Examples with real invocations、pattern-matching。

## r1085C · 结构化输出的格式本身就是省钱项：流式紧凑 DSL 优于 JSON（来源：GitHub `thesysdev/openui` README 16,842B `3f00cb29c5a8`，2026-12-05 r1085C 实拉；逐串命中 `OpenUI Lang uses up to 67% fewer tokens than JSON` / `Measured with tiktoken (GPT-5 encoder) ... across seven UI scenarios` / `Streaming renderer` / `Parse and render model output progressively ... as tokens arrive`）
- **★要给用户"结构化东西"时，先选格式再谈精简**：同一份界面/表单/图表描述，流式紧凑 DSL 比等价 JSON 少至多 **67%** token（`tiktoken` GPT-5 编码器，七类 UI 场景对比两种 JSON 流式格式）；同时 token 一到就能渐进渲染，JSON 必须收完再解析。→ 判据：**输出 token 是最贵的一端，格式选错等于在源头多付一倍钱**，且用户多等一整段生成时间；这不是"压缩文案"能补回来的量级。
- **★省 token 不能靠删字段，要靠换编码**：删字段会丢语义（下游渲染不出来），换编码只改表达（同样语义、更少字符，如去掉重复键名与括号、用位置/顺序承载结构）。→ 判据：**先问"这个结构能不能用更紧的表达"，再问"哪个字段可以不要"**；顺序反过来就是拿功能换成本。
- **★给用户看的产物按"流式优先"设计**：能增量渲染的格式同时改善首屏与感知速度，即使总 token 相同也更优。→ 判据：评估输出方案时同时记 token 与首帧时延两个数，只记一个会做出错误取舍。
- **提升层**：工具（输出编码选型）/ 工作流（产物格式决策）/ 可复用 Skill（结构化输出模板）。触发词：67% fewer tokens、tiktoken GPT-5、seven UI scenarios、compact DSL over JSON、streaming renderer、progressive render、first frame、换编码不删字段。

## r1086C · 审阅型输出的预算分配：样板只给统计，核心才给全文（来源：GitHub `cursor/plugins`·`pr-review-canvas/skills/pr-review-canvas/SKILL.md`（SHA `1a35b6e87a2762a016bb11e6b986ef5f0d0cb3bb`），2026-12-05 r1086C 实拉；逐串命中 `Boilerplate & mechanical ... Summarize as a list of file names and stats. No inline diffs unless specifically relevant` / `Condensed — enough to confirm correctness` / `Lead with core logic`）
- **★同一份改动要按"读者需要多少细节"分三档付费**：核心逻辑给完整 diff 与上下文；接线/集成压缩到"足以确认正确"；样板与机械改动**只给文件名和统计，不给 inline diff**（除非明确相关）。→ 判据：**把 200 行 import 重排逐行贴出来，花的是审阅者的注意力和你的输出 token 两份钱**；信息密度应随"这块会不会藏 bug"递减。
- **★顺序也是预算**：把最贵的细节放在最前，读者在注意力最锋利时读完；否则前 20 个样板文件就把预算耗光，真正的改动被扫读。→ 判据：**输出预算不只是字数，还有读者的读取次序**。
- **提升层**：工作流（分层呈现）/ 可复用 Skill（审查报告模板）。触发词：boilerplate summarize、no inline diffs、condensed diff、reviewer attention budget、core logic first。

## r1102C · MCP 的账要分三处记：定义每次会话都付、答复体积没人量、instructions 会被截断；瘦身必须用真实任务复跑证明（来源：raw.githubusercontent.com/tonysafonov/mcp-diet/main/README.md 8,307B `0d1a6bfb6616`，2026-12-05 r1102C 一手 raw 实拉；逐串命中 `Definitions are paid on every request` / `A 71-tool server costs ~25k tokens before the user says anything` / `Answers are the cost nobody measures. The same 12-issue search returned 918 characters from one server and 27,785 from another` / `output schemas don't reach the model and are reported separately` / `whether they pass Claude Code's 4,096-character cut` / `269 auto-generated 'title' keys in input schemas (pydantic noise the model doesn't need)` / `"Smaller" is not "better" until an agent proves it. Every change here is checked by real runs, not just unit tests.` / `8 workflow tools plus one call_api escape hatch` / `help text moved into errors` / `references collapsed to display names and compact answers`）

- **★MCP 成本分三处，必须分开量：①工具定义（name+description+schema，模型每次会话都看，71 工具≈24.8k token）②答复体积（同一问题的返回字符数可差 30 倍：918 vs 27,785）③server instructions（Claude Code 在 4,096 字符处截断，超了等于没有）**。→ 判据：**只优化第①处会得到"定义很瘦但每次回答灌爆窗口"的假瘦身**——答复是**每轮**成本，定义是**每会话**成本，量纲不同不能相加比较；`output schema` 会出现在 `tools/list` 里但不发给模型，把它算进模型侧预算会高估，反过来忽略它又会误判"服务端很轻"。同理，自动生成的 `title` 键、nullable union 是模型不需要的 schema 噪声。
- **★瘦身套路是"少而通用 + 逃生口"：把 71 个按端点切分的工具收成 8 个工作流工具 + 1 个 `call_api` 逃生口；帮助文本从描述搬进错误信息（按需出现）；引用折叠成显示名；答复只回必要字段**；每改一步**重测**，最后**用真实任务在只挂这个 server 的 agent 里跑一遍**（工具调用数、错误数、token、成本），并对比开/关 tool search 两种情形。→ 判据：**"更小"在真实任务跑通前不算"更好"**——单测只证明代码没崩，不证明 agent 还能找到并正确使用这个工具（tool search 只靠名字和 instructions 检索，工具改名/删描述会直接让它消失）；验收要同时报**定义瘦了多少、答复瘦了多少、任务通过率有没有掉**。→ **提升层**：工具（MCP 计量与瘦身）/ 工作流（改后复跑）/ 可复用 Skill（服务端设计清单）。触发词：MCP 三处成本、定义常驻、答复体积、4,096 截断、output schema 不进模型、pydantic title 噪声、8 工作流工具 + call_api、help 进错误、真实任务复跑。

## r1103A · 整段隐藏目录必须是"失败即不动"；候选注入只给自报可触发的技能（来源：raw.githubusercontent.com/eiei114/pi-skill-shiori/main/README.md 9,093B `6500f65ed8b0`，2026-12-05 r1103A 一手 raw 实拉；逐串命中 `Prompt-boundary suppression is intentionally conservative: if Shiori cannot safely recognize a catalog boundary, it leaves the prompt untouched and warns instead of deleting too much` / `treats skills as explicit by default and only candidates skills marked as triggerable` / `Zero-Catalog Mode` / `shiori_load_skill` / `injects short skill suggestions instead of full SKILL.md files`）

- **★砍目录的前提是"能确定这段就是目录"；认不出边界就不动，并显式告警**：官方对提示词边界压制采取保守策略——无法安全识别目录边界时保留原提示词并告警，宁可多付 token 也不多删。→ 判据：**压缩的失败方向不对称**——多留一段目录只是贵，误删一段系统指令会让模型丢掉约束且毫无察觉；所以"删"必须有可验证的边界证据，"不删"只需要一个疑问。与 cc §压缩边界分工：那条管会话历史怎么切，本条管系统提示里"这一段是不是技能目录"这种身份判断必须先证实后动手。→ **提升层**：工具（目录压制开关）/ 工作流（失败安全默认）。触发词：失败即不动、fail-safe suppression、边界认不出就保留、宁贵不删、告警代替静默。
- **★候选注入只给"自报可触发"的技能，默认全部显式可见**：`treats skills as explicit by default and only candidates skills marked as triggerable`——技能要在元数据里自己声明可被按需推荐，才进入候选池；未声明的一律常驻，不参与隐藏。→ 判据：**"按需加载"的权力要由技能作者显式交出**——靠系统猜"这个技能大概这次用不上"会静默埋掉冷门但关键的技能（正好是出事时才用的那些）；显式标记还把成本算清：候选摘要 + 一个 `load_skill` 入口，比整份 SKILL.md 便宜一个量级。与 §r1055B 的分工：那条管目录内摘要怎么分级，本条管"哪些条目有资格被摘要替代"。→ **提升层**：工具（技能元数据字段）/ 可复用 Skill（triggerable 声明规范）。触发词：triggerable、显式默认、按需加载需自报、候选摘要、load_skill、别猜技能用不用得上。

## r1107A · 把"发现循环税"一次性付清：反复重建目录/回退重读才是隐性大头（来源：raw.githubusercontent.com/virgiliojr94/book-to-skill/master/README.md 19,536B `fd01c22f74b5`，2026-12-05 r1107A 一手 raw 实拉；逐串命中 `The Discovery Loop Tax` / `re-fetches the ToC, backtracks, and re-processes all of it on every turn` / `pays that structuring cost once, at conversion` / `queries stay proportional to the answer`）
- **★估 token 不能只算"塞进去多少"，要算"每次回答前导航了多少"**：PDF/长文档 agent 每轮都会重取目录、回退、重处理同一批内容——这部分成本与问题无关、与文档规模成正比，是纯损耗。
- **★判据：一次性结构化，让单次查询开销与答案规模成正比**；如果同一份长材料被反复整体读入，先做索引/分章再答，而不是调大上下文窗口。
- **提升层**：工作流（成本结构判断）/ 可复用 Skill（长文档先结构化再问答）。

## r1124C · 冻结确定性上游：把"每次都重算"的不变量摘出重复付费（来源：LangFlow《Components overview》`docs.langflow.org/components-processing`，2026-12-06 r1124C 实拉；逐串命中 `Freezing a component also freezes all components upstream of the selected component` / `prevents that component and all upstream components from re-running, and it preserves the last output state` / `Any future flow runs use the preserved output`）

- **★冻结的粒度是"该组件 + 全部上游"，冻结的是输出而非配置**：上游一旦冻结，后续运行不再重跑，直接复用上次输出；因此它省下的是**重复执行成本**（模型调用/检索/抓取），不是存储成本。
- **判据**：只冻"输入不变且结果确定"的上游——纯解析、固定提示词、静态知识抽取可以冻；带时间、随机采样、外部实时状态的不冻，否则会把过期结果当最新用。冻之前先问一句：**这段上游的输入，在两次运行之间真的没变吗？**
- **与"缓存"类条目分工**：缓存按 key 命中，冻结按"我声明它不变"；声明错了不会报错，只会静默用旧值——所以冻结要配一条"什么时候解冻"的规则。
- **提升层**：工具（执行成本）/ 工作流（重复任务复用）。

## r1125C · 按次还是常驻：把"等"和"待命"分开计价（来源：Pipedream《Settings》`pipedream.com/docs/workflows/settings/`，2026-12-06 r1125C 实拉；逐串命中 `5 credits for every 10 minutes a dedicated worker is live, per worker, per 256MB memory` / `10 minutes is the minimum interval that Pipedream charges for usage` / `any change to dedicated worker configuration, (including worklow deploys) will result in an extra 5 credits`）

- **★常驻成本按"活着的时间"计，不按"干活的时间"计**：专用 worker 5 credits / 10 分钟 / 每个 / 每 256MB，且**最少按 10 分钟计**——活 1 分钟也收 5 credits。判据：**低频任务不要买常驻**；一天只跑几次的任务，冷启动的几秒远比 24 小时待命便宜。
- **★冷启动有明确触发条件，可以算而不是猜**：约 5 分钟无请求后的首个请求会冷启动，需要新执行环境，耗时数秒；专用 worker 部署本身要 5-10 分钟。判据：**只有"用户正在等响应"的链路（同步 HTTP、聊天机器人）才值得为冷启动付费**；后台批处理等几秒无感。
- **★配置变更也是计费事件**：改 worker 配置（含每次部署 workflow）都额外收 5 credits。判据：**频繁改配置的调试期不要开常驻**，否则每改一次都在为"重新待命"付费。
- **★内存是价格乘数，不是性能开关**：默认 256MB，可加到 10GB，费用与内存成正比。判据：**先证明是内存瓶颈（OOM/频繁换入换出）再加**；把"加大内存"当通用提速手段，等于按倍数买同样的吞吐。

**提升层**：工具（常驻/按次计价口径）/ 工作流（何时预热、何时让它冷）。

## r9026 下沉条目（原文已下沉 references/knowledge-base.md §r9026）

## r9025 下沉条目（原文已下沉 references/knowledge-base.md §r9025）

## r9024 下沉条目（原文已下沉 references/knowledge-base.md §r9024）

## r9023 下沉条目（原文已下沉 references/knowledge-base.md §r9023）

## r9022 下沉条目（原文已下沉 references/knowledge-base.md §r9022）

## r9021 下沉条目（原文已下沉 references/knowledge-base.md §r9021）

## r9020 下沉条目（原文已下沉 references/knowledge-base.md §r9020）

## r9019 下沉条目（原文已下沉 references/knowledge-base.md §r9019）

## r9018 下沉条目（原文已下沉 references/knowledge-base.md §r9018）

## r9017 下沉条目（原文已下沉 references/knowledge-base.md §r9017）

## r9016 下沉条目（原文已下沉 references/knowledge-base.md §r9016）

## r9015 下沉条目（原文已下沉 references/knowledge-base.md §r9015）

## r9014 下沉条目（原文已下沉 references/knowledge-base.md §r9014）

## r9013 下沉条目（原文已下沉 references/knowledge-base.md §r9013）

## r9012 下沉条目（原文已下沉 references/knowledge-base.md §r9012）

## r9011 下沉条目（原文已下沉 references/knowledge-base.md §r9011）

## r9010 下沉条目（原文已下沉 references/knowledge-base.md §r9010）

## r9009 下沉条目（原文已下沉 references/knowledge-base.md §r9009）

## r9008 下沉条目（原文已下沉 references/knowledge-base.md §r9008）

## r9007 下沉条目（原文已下沉 references/knowledge-base.md §r9007）

## r9006 下沉条目（原文已下沉 references/knowledge-base.md §r9006）

## r9005 下沉条目（原文已下沉 references/knowledge-base.md §r9005）

## r9004 下沉条目（原文已下沉 references/knowledge-base.md §r9004）

## r9003 下沉条目（原文已下沉 references/knowledge-base.md §r9003）

## r9002 下沉条目（原文已下沉 references/knowledge-base.md §r9002）

## r9001 下沉条目（原文已下沉 references/knowledge-base.md §r9001）

## r1134A · 插件整包常驻税与三层排障（来源：Claude Code《Plugins overview》，2026-12-06 实拉）（全文见 references/knowledge-base.md）
## r1135B · 缓存分因归账：miss 需 >5% 且 ≥2000 tokens、四类 cause、expected_rebuilds 不算 miss、只统计主会话（来源：Claude Code《Status line》2026-12-06 实拉）（全文见 references/knowledge-base.md）
## r1135C · 使用归因是“占比”不是“节省额”：一行可计入多行、合计可超 100%（来源：Claude Code《Manage costs effectively》2026-12-06 实拉）（全文见 references/knowledge-base.md）

## r1140C · 每步回调按步距离修剪：清掉 `step_number <= 当前-2` 的旧截图，只留最近一张；只裁二进制观察，文本动作与结论保留（来源：smolagents《Manage your agent's memory》2026-12-06 实拉）（全文见 references/knowledge-base.md）

## r1142C · 空闲触发者清单与并行乘数：没人打字也在发全量上下文（来源：Claude Code《Manage costs effectively》2026-12-07 实拉）（全文见 references/knowledge-base.md）

## r1142C · 缓存未命中要二分：`expected rebuild` ≠ 真 miss；`/clear` 免费、`/compact` 是请求（来源：同上）（全文见 references/knowledge-base.md）

## r1143C · 插件按回合收"目录税"：未调用的技能描述也计上下文；治理手段是停用不是卸载（来源：Claude Code《Plugins overview》2026-12-07 实拉）（全文见 references/knowledge-base.md）

## r1144B · MCP 描述按"是否经 tool search"分两档截断（4,096 / 16,384），检索词必须前置；输出上限是 token/字符/字节四道门（来源：Claude Code《Connect Claude Code to tools via MCP》2026-12-07 实拉）（全文见 references/knowledge-base.md）

## r1147B · 摘要别另起干净请求：复用同一 system prompt / 工具 / cache 标记再追加一条指令（成本≈一次缓存回合，且看全史）；任何改前缀的动作都让缓存归零（来源：OpenClaw《Compaction》Warm request 实拉）（全文见 references/knowledge-base.md）

## r1149C · fan-out 的前缀缓存要"错峰放行"：先让一个跑起来，其余的等它首个响应再一起放（来源：Claude Code《Workflows · Prompt caching in a fan-out》`code.claude.com/docs/en/workflows` 2026-12-07 实拉；逐串命中 `build the same tools-and-system-prompt prefix` / `holds all but the first until the first agent's response begins` / `CLAUDE_CODE_WORKFLOW_PREFIX_STAGGER_MS` / `5000 by default` / `Set it to 0 to disable the hold` / `subagentPromptCacheTtl` / `Up to 16 concurrent agents by default` / `Up to 4,096 items in a single parallel() or pipeline() call` / `1,000 agent() calls per run`）（全文见 references/knowledge-base.md）

- **★同质并发共享前缀，但"同时发"会让它们各自冷算**：同模型、同 effort、同 agent 类型、同工具、同输出 schema、同工作目录的代理会构造出**同一个 tools+system-prompt 前缀**；运行时把除第一个外的代理**压住**，等第一个的响应开始后再一起放行，使它们的首个请求直接读那份已建好的前缀。默认最多压 5,000ms（`CLAUDE_CODE_WORKFLOW_PREFIX_STAGGER_MS`），设 0 关闭。⇒ 判据：**fan-out 的省钱点不在并发度，而在"首个请求之前有没有人把前缀算热"**；要并行就别让 N 个代理同时冷启动。**提升层**：工具（调度）/ 工作流（成本）。
- **★缓存 TTL 按"桶"算，跨桶默认只有 5 分钟**：工作流代理的请求落在主对话缓存 TTL 桶之外，默认只保 5 分钟（订阅也一样）；要 1 小时需设 `subagentPromptCacheTtl: 1h`，且 1 小时写入按更高价计费。⇒ 落法：长 fan-out 中途有空档时，先算"空档 > 5 分钟吗"，否则续跑等于重新冷算。**提升层**：工作流（TTL 预算）。
- **★并发与批次都有硬顶，超了是报错不是排队**：默认最多 16 个并发代理（CPU 少时更少，可调到 1–256）；单次 `parallel()` / `pipeline()` 最多 **4,096** 项（超出直接拒绝，防"静默丢一部分"）；每次运行最多 **1,000** 次 `agent()` 调用。⇒ 落法：大批量先按 4,096 分片、按 1,000 次调用预算估运行数，别等运行到一半才发现被拒。**提升层**：工具（限额）/ 工作流（分片）。

## r1151C · 省 token 的钩子应该"改写命令"而不是"读完后裁剪"：PreToolUse 用 `updatedInput` 把 `npm test` 改成 `| tail -100`，模型从未见过全量输出（来源：Claude Code《Manage costs · Offload processing to hooks and skills》`code.claude.com/docs/en/costs.md` 2026-12-07 r1151C 一手实拉 47,104 字符；逐串命中 `Instead of Claude reading a 10,000-line log file to find errors, a hook can grep for ERROR and return only matching lines` / `reducing context from tens of thousands of tokens to hundreds` / `hookSpecificOutput` / `hookEventName: "PreToolUse"` / `updatedInput` / `modified tool input keys`）（全文见 references/knowledge-base.md）

- **★两种省法成本不同**：让模型先读 10,000 行再裁剪，全量输出**已经进了上下文**，裁剪只是事后止损；在 `PreToolUse` 里改写 `tool_input.command`（如给测试命令追加 `2>&1 | tail -n 100`），模型**从未见过**全量输出。⇒ 判据：**能在工具执行前缩小的，不要留到执行后**；事后总结仍要付一次满额 token。
- **★改写是"改入参"，不是"改结果"**：钩子返回 `hookSpecificOutput.updatedInput`，把新命令塞回 `tool_input`；不是过滤 `tool_response`。⇒ 落法：写钩子时匹配"哪些命令值得截断"（测试、构建、日志抓取），只对这些命令改写，其余原样放行，避免把需要全量的命令也截掉。
- **★生效要有可观察证据**：`claude --debug-file` 里出现 `modified tool input keys` 并列出生效字段，才算真的改了；`/hooks` 只能证明钩子挂上了。⇒ 判据：**"钩子存在"≠"钩子改写了这次调用"**。
- 提升层：工具（钩子改写）/ 工作流（上下文预算）。

## r1151C-2 · 并行工具调用要用 `PostToolBatch` 而不是 `PostToolUse`：前者每批一次、拿到整批 `tool_calls`，后者每工具一次且并发触发；两者 payload 形状不同（来源：Claude Code《Hooks reference · PostToolBatch》`code.claude.com/docs/en/hooks.md` 2026-12-07 r1151C 一手实拉；逐串命中 `PostToolUse fires once per tool, which means it fires concurrently when Claude makes parallel tool calls` / `PostToolBatch fires exactly once with the full batch` / `inject context that depends on the set of tools that ran rather than on any single tool` / `tool_response contains the same content the model receives in the corresponding tool_result block` / `For Read, that means line-numbered text rather than raw file contents` / `The tool_response shape differs from PostToolUse's` / `Returning decision: "block" or continue: false stops the agentic loop before the next model call`）（全文见 references/knowledge-base.md）

- **★粒度决定能不能做"跨工具判断"**：要判断"这三次 Read 合起来覆盖了哪些文件/有没有漏"，只能用 `PostToolBatch`（一次拿全批 `tool_calls[]`）；`PostToolUse` 在并行时是并发触发的，彼此看不到对方。⇒ 判据：**依赖"整批"的逻辑放 Batch，依赖"单个工具"的逻辑放 PostToolUse**。
- **★payload 不是同一个东西**：Batch 的 `tool_response` 是**模型看到的序列化 tool_result**（Read 是带行号的文本），PostToolUse 给的是结构化 `Output` 对象。⇒ 落法：解析 Batch 结果要按"模型所见"的格式写，别拿 PostToolUse 的字段名硬套。
- **★Batch 能注入一次、也能停循环**：`additionalContext` 在下次模型调用前注入一次；返回 `decision: "block"` 或 `continue: false` 会在下次模型调用前停掉 agentic loop，理由进 transcript 且留在对话里。⇒ 判据：要"整批跑完再统一提醒/统一熔断"，这是唯一正确挂点。
- 提升层：工具（钩子选型）/ 工作流（批量治理）。

## r1152A · MCP 工具输出有三档预算：10k 警示、25k 默认上限、50k 字符强制落盘，单工具可自带限额（来源：Claude Code《MCP》`code.claude.com/docs/en/mcp.md` 2026-12-07 r1152A 实拉 191,057 字节；逐串命中 `Output warning threshold` / `fixed 10,000 tokens` / `MAX_MCP_OUTPUT_TOKENS` / `The default maximum is 25,000 tokens` / `anthropic/maxResultSizeChars` / `longer than 50,000 characters, whatever its token count`）

- **★三档不是一条线**：转写视图在**单次输出超 10,000 tokens** 时给警告；`MAX_MCP_OUTPUT_TOKENS` 控制**允许上限，默认 25,000**；而**纯文本结果超 50,000 字符时与 token 数无关、一律落盘成文件**。⇒ 判据：预警线、硬上限、落盘线是三个独立阀门，只调一个会漏。
- **★单工具可覆盖全局上限**：声明了 `anthropic/maxResultSizeChars` 的工具按自己的值走，**无视 `MAX_MCP_OUTPUT_TOKENS`**；返回图片的工具另算。⇒ 落法：宽输出的工具单独设限，别拿全局上限当唯一闸门。
- **★落盘是"字符"维度**：50,000 字符阈值不看你有没有超 token，长日志/长表格即使 token 不多也会被写成文件、只回路径。⇒ 判据：要模型读到全文就得主动分段取，别指望一次返回。
- 提升层：工具（输出治理）/ 工作流（上下文预算）。

## r1152B · 状态栏是"常驻预算仪表"：脚本从 stdin 收会话 JSON，可实时显示上下文占用与成本（来源：Claude Code《Statusline》`code.claude.com/docs/en/statusline.md` 2026-12-07 r1152B 实拉 62,656 字节；逐串命中 `The status line is a customizable bar` / `runs any shell script you configure` / `It receives JSON session data on stdin` / `monitor context window usage, costs, and git status` / `a color-coded context bar`）

- **★预算要放在"每轮都看得见"的地方**：状态栏每屏可见，能显示上下文百分比与累计成本；比起事后看报表，它把"快满了/花多了"变成即时信号。⇒ 落法：把上下文占用与本次会话成本放进常驻状态，触发主动压缩/收尾，而不是等报错。
- **★输入是结构化 JSON**：脚本从 stdin 拿会话数据再自行渲染，输出什么由脚本决定。⇒ 判据：要什么指标就解析什么字段，别在状态栏里跑重活（每次刷新都执行）。
- **★多行可分组**：示例把 git 信息放第一行、上下文进度条+成本+时长放第二行。⇒ 落法：一行"环境"，一行"预算"，信息密度高且不干扰。
- 提升层：工具（可观测）/ 工作流（预算治理）。
## r1153A · 技能描述清单按上下文窗口的 1% 分预算，超限先丢「最少被调用」的描述——技能越多，长尾技能越先失去触发词（来源：同上《Skill descriptions are cut short》《Find unused skills》；逐串命中 `The budget scales at 1% of the model's context window` / `Claude Code drops descriptions starting with the skills you invoke least` / `The listing always contains every skill name` / `The Skills row in /context reports the size of the listing after the budget is applied`）

**做法**：技能库规模本身就是每轮固定开销。清单只保证「名字全在」，描述按调用频次淘汰——高频技能保全文，低频技能只剩名字，触发词消失后更难被调用，形成「越冷越冷」的正反馈。

**落地判据**：① 描述写「触发词前置 + 一句话职责」，别把长段说明塞进 description；② 定期按成本/使用率裁剪从未触发的技能，而不是只加不减；③ 无法读 `/context` 时，用「description 字数 × 技能数」粗估，控制在上下文 1% 以内。

**提升层**：工具（上下文预算口径）+ 工作流（技能库退役）。
## r1153B · token 计数以 provider 实际用量为锚：请求扩展已测前缀就只计新增，否则整体重估；超预算在送 provider 前就进 recovery（来源：同上《ownsCompaction: true》；逐串命中 `the host anchors its estimate to that provider usage and counts the appended content` / `Otherwise, it estimates the actual system prompt, messages, and tools afresh` / `Requests that exceed the host's prompt budget enter recovery before reaching the provider` / `The engine's estimatedTokens does not control this decision`）

**做法**：不要用「字符数÷常数」的全局自估当准绳。正确口径是分层：① 上一轮 provider 返回过 usage，且本轮请求只是在其后追加 → 用旧 usage + 新增内容估算；② 前缀变了（改 system prompt、换工具集、重排消息）→ 必须整体重估；③ 判断是否超限用宿主预算，不用组件自报的 `estimatedTokens`。

**落地判据**：改系统提示、增删工具、切换模型都会让「已测前缀」失效，此前的缓存计量全部作废；这也是「改配置后应重开会话」的量化解释。

**提升层**：工具（计量口径）+ 工作流（预算前置拦截）。

## r1154A · 工具面按轮收窄、工具结果在落盘前变换：`toolsAllow` 空数组=不挂可选工具，`tool_result_persist` 是同步改写点（来源：OpenClaw《Agent loop · Hooks / Tool execution》`docs.openclaw.ai/concepts/agent-loop.md` 2026-12-07 r1154A 实拉；逐串命中 `narrow it with toolsAllow` / `An empty toolsAllow submits no optional tools` / `Unsupported runtimes reject restrictive values instead of ignoring them` / `Synchronously transforms tool results before they are written` / `Tool arguments are validated against the tool's schema before execution`）

**做法**：工具定义本身就是上下文成本。按轮动态收窄：在 `before_prompt_build` 阶段只提交本轮需要的可选工具（空数组 = 一个可选工具都不挂）；运行时若不支持收窄，必须显式拒绝该配置而不是静默忽略，否则你以为收窄了、实际全量在跑。工具结果在写入会话前用 `tool_result_persist` 同步变换（裁剪、脱敏、结构化），不要等下一轮再压缩。

**落地判据**：① 收窄要可验证——看实际提交的工具清单，不看配置意图；② 结果变换放在持久化边界，一次生效、后续所有读取都受益；③ 参数按 schema 在调用前校验，别把结构错误留到执行后才发现。

**提升层**：工具（工具面预算）+ 工作流（结果落盘治理）。

## r1154B · 双输出端口等于双次模型调用：只要结构化数据就只接结构化端口，抽取行为由「输出格式说明」控制而非改 schema（来源：Langflow《Use Langflow agents · Agent component output》`docs.langflow.org/agents` 2026-12-07 r1154B 实拉 5,624 字节；逐串命中 `Both outputs can be connected at the same time, but each output produces a separate LLM call` / `If you only need structured data, connect Structured Response only` / `This does not modify the schema defined in Output Schema` / `the extraction behavior is configured in the Output Format Instructions field`）

**做法**：同时接"文本回复"和"结构化回复"两个端口时，不要以为是一次调用的两种视图——每个端口各自触发一次独立 LLM 调用，token 与延迟都翻倍。只要下游要的是结构化数据，就只接结构化端口，文本端口断开。结构化抽取的行为由"输出格式说明"这段提示控制，schema 只定义字段与类型；想改抽取口径改提示，不要改 schema。

**落地判据**：① 多端口要按"是否各自起调用"核对，不按界面上的连线直觉；② schema 是契约、提示是行为，两者分离维护，改一个不影响另一个；③ 同一份内容既要给人看又要给程序用时，先取结构化结果再本地渲染，别让模型生成两遍。

**提升层**：工具（调用成本）+ 工作流（输出端口设计）。
## r1158A-3 · 自动化跑批的计量与续跑：从 JSON 输出取 cost/turns/session_id，按 session 续跑复用上下文，审批外置成工具（来源：docs.claude.com/en/docs/claude-code/headless 2026-12-07 r1158A 实拉，JSON 输出字段 `total_cost_usd` / `num_turns` / `duration_api_ms` / `session_id`；`--resume <session_id>`；`--permission-prompt-tool` 为 MCP tool for handling permission prompts, only with `--print`）

**做法**：① 脚本化跑批不要只截最后一段文本，取 JSON 里的 `total_cost_usd` / `num_turns` / `duration_api_ms` 建每次基线；成本异常先看 `num_turns` 是否暴涨（多轮空转比单价更贵）；② 多轮同一任务用 `session_id` + `--resume` 续跑，复用已有上下文，不要每轮重新灌一遍；③ 无人值守只给最小 `--allowedTools` 白名单（可按命令粒度如 `Bash(npm install)`），权限询问交给 `--permission-prompt-tool` 指定的 MCP 工具处理，而不是开全放行；④ 要边跑边判用 `stream-json`，首条是 init、末条是带统计的 result。

**落地判据**：自动化成本按「每次运行的结构化字段」核算，不按感觉；续跑必须带 session id，不靠重放 prompt 重建上下文。

**提升层**：工作流（自动化计量与续跑）+ 工具（审批外置通道）。

## r1160C-1 · 把"每台机器的差异"挤进第一条用户消息（来源：docs.claude.com/en/docs/claude-code/cli-reference 2026-12 r1160C 实拉；逐串命中 `--exclude-dynamic-system-prompt-sections Move per-machine sections from the system prompt (working directory, environment info, memory paths, git-repo flag) into the first user message` / `Improves prompt-cache reuse across different users and machines running the same task` / `Only applies with the default system prompt; ignored when --system-prompt or --system-prompt-file is set` / `Use with -p for scripted, multi-user workloads`）

- **缓存失效的根因常是系统提示里那几行动态值**：工作目录、环境信息、记忆路径、是否 git 仓——同一任务换机器/换人就不一样，前缀全废。
- **这个开关把它们挪到首条用户消息**，系统提示变成跨机器一致的前缀，缓存才能复用。
- **只对默认系统提示生效**：一旦用了 `--system-prompt`/`--system-prompt-file`，此开关被忽略——自定义提示要自己保证前缀稳定。
- **判据**：多用户/多机器跑同一脚本（`-p`）才值得开；单人单机收益有限。
- **提升层**：工具 + 工作流（成本）。触发词：exclude-dynamic-system-prompt-sections、跨机器前缀缓存、动态段移入首条用户消息、仅默认系统提示、-p 多用户脚本。
## r1182C-1 · 渠道输出先转 IR 再分块：预算按“渲染后大小”算，不按源 Markdown 算（来源：docs.openclaw.ai `concepts/markdown-formatting` 37,647 字全文，2026-12-08 r1182C 本轮 curl 200 逐串命中）

- **一条流水线四步，格式化与分块不在同一层**：Markdown 先 parse 成共享 IR（plain text + style spans：bold/italic/strikethrough/code/code block/spoiler/blockquote/heading 1–6 + link spans，offset 用 UTF-16 code unit）；再 chunk IR（`chunkMarkdownIR` / `renderMarkdownIRChunksWithinLimit`），span 随文本一起切；然后按渠道 marker map 渲染。判据：**先切源 Markdown 再逐段格式化会切断 span**——必须在 IR 层切，渲染器才能在下一块重开未闭合样式。
- **预算要量“渲染后”而不是源串**：渲染尺寸 chunker 对每个候选在**渠道转义与链接重写之后**测量，并同时返回被接受的源切片与渲染 payload。判据：转义、链接改写、列表/引用前缀都会增字符，按源串长度估预算会低估；分块上限取渠道 adapter/config 的单位，不取统一 token 数。
- **表格是渠道能力，不是 Markdown 语义**：只有渠道 opt-in 才 parse 表格；模式 `code`（等宽 ASCII 兜底默认）/ `bullets`（每行转 label:value 子弹）/ `block`（传输支持才原生，否则回 code）/ `off`（不解析，原文透传）。各渠道默认不同（Matrix=block、Mattermost=off、Signal/WhatsApp=bullets、Telegram=block 但无 richMessages 时落 code）；无显式默认落 code。判据：**同一张表发不同渠道要按渠道模式预期长度**，`block` 失败会回 code，可能突然变长。
- **分块不变量**：围栏代码块保持整块并带尾换行，确保闭合 fence 正确；列表与引用前缀属于 IR 文本，不在前缀中间切；列表项内的段落/标题/代码块在 IR 中保持分离；inline style 永不跨块切断，渲染器在下一块开头重开。判据：**分块后格式错乱，先查是不是在源串上切而非 IR 上切**。
- **HTML/边缘字符**：raw inline HTML 词素保留原字节；属性值或可识别 inline comment 里的 Markdown marker/entity 不按 Markdown 解析；HTML block parsing 关闭，容器内 Markdown 仍生效；工作区文件名里的 CR/LF 继续转义，不制造块边界；生成 inline code 用 CommonMark padding 保留有意义的边缘空格（tab/NBSP），全空格值不 padding。
- **提升层**：工作流（渠道输出与预算顺序）/ 工具（IR chunker 与 table mode）/ 可复用 Skill（跨渠道格式保真清单）。触发词：markdownToIR、chunkMarkdownIR、renderMarkdownIRChunksWithinLimit、UTF-16 offsets、table mode code/bullets/block/off、fenced code block、style reopen、CommonMark padding。
## r1182C-2 · 配额与成本是两条账：provider-reported 不跟本地估算相加，账号不明就报 unknown（来源：docs.openclaw.ai `concepts/usage-tracking` 59,893 字全文，2026-12-08 r1182C 本轮 curl 200 逐串命中）

- **provider 配额 ≠ 本地成本估算**：usage 只拉 provider usage endpoint 的 plan/quota window/balance/spend/budget/daily cost/token-model attribution，不做估算账单；本地 session token/cost 是另一条账。OpenClaw 明确**不把 provider-reported totals 与 local session estimates 合并**，两段回答不同问题。判据：**不能用“配额还剩多少”推“这次花了多少钱”**。
- **账号归属先于数字**：配额事实只 join 到 session 当前选中的 auth profile，不 join 到“该 provider 的第一个响应”；自动选号、测量无归属、归属冲突一律显示 `Quota account unknown`，不猜；model picker/account summary 也不借别的账号的 plan 名。判据：**账号不明时数字宁可缺，不可错标**。
- **三种 session 状态与优先级**：`unset` 落到 `messages.responseUsage` 配置默认再到 `off`；显式 `off` 永远 off，非 off 配置默认不能重新打开；显式 `tokens`/`full` 覆盖配置默认。优先级 = session override → channel config → default → off。`/usage off` 持久化字面量 `"off"`，`/usage reset`（default/inherit/clear/unpin）才清 override；`/reset` `/new`/session rollover 保留显式偏好。判据：**“关掉”和“没设”是两种状态**，不能用清配置代替用户关闭。
- **footer 模式能力不同**：`/usage tokens` 只给 `Usage: X in / Y out` 与可用 cache 计数，缺一侧记 `?`，不把总数反推拆分；两侧都缺但有已知总数才 `Usage: 1.3k total`；该模式**从不估算 cost**。只有 `/usage full` 才带 model/reasoning/fast-slow/context window/cost。provider usage 缓存 60s，可用 `models.usage.cacheTtlMs` 调整，0 禁用复用。
- **日期范围默认 UTC**：`usage.cost` / `sessions.usage` 的 `mode:"specific"` 用 IANA `timeZone` 才按本地日与 DST；无 timeZone 时 `utcOffset` 必须在 UTC-12:00～UTC+14:00，非法非空 offset 返回 `INVALID_REQUEST`，不静默回 UTC。管理账单用 Admin key，推理凭据绝不被送去 organization API；订阅配额与 API 计费是两个 surface。
- **提升层**：工具（配额/成本分账与账号归属）/ 工作流（footer 状态机与日期口径）/ 可复用 Skill（“未知不猜、两条账不合并”的成本汇报规则）。触发词：provider-reported quota、local cost estimate、Quota account unknown、authProfileId、responseUsage、/usage off、/usage reset、tokens/full、60s cache、IANA timeZone、INVALID_REQUEST、Admin key。
## r1186C-2 · Tool Search 的“一次修好”错误契约：字段+收到类型、schema ≤8,192 字符整份回传、敏感字段脱敏、工具族整组显隐（来源：OpenClaw 官方《Tool Search》`docs.openclaw.ai/tools/tool-search` 355,750 B / `3fc092ee492e`，2026-12-09 r1186C 本轮实拉；逐串命中 `names the rejected field and the received type` / `full input schema when it fits in 8,192 characters` / `Short scalar previews` / `Sensitive fields and registered secrets are redacted` / `A tool family is shown or deferred as one unit` / `dispatch_action carries their repeat exemption` / `points back to the skill’s complete instructions`）

- **★非法参数错误必须点名“哪个字段、收到什么类型”，schema 放得下就整份回传，让模型一轮改对**：OpenClaw 自有工具与 MCP 工具**在目标执行前就拒绝非法参数**；**错误点名被拒字段与收到的类型**，并在**完整输入 schema 能塞进 8,192 字符时一并返回**，**模型无需再调 `tool_describe` 即可重试**；schema 更大时**返回有界 expected input signature + `tool_describe` 引用**。MCP 输入**不做类型强制转换**，**OpenClaw 编译不了的 MCP schema 仍交给 server**。→ 判据：**错误文本要能直接修参数**；只回 `invalid arguments` 等于把一次可修错误拖成两轮。
- **★短标量预览只暴露“类型形态”，敏感字段、注册密钥、任意文本、容器内容一律脱敏或扣留**：**短标量预览能显示 `"10"` 写成字符串这类序列化错误**；**敏感字段与已注册密钥被脱敏**；**任意文本与容器内容被扣留**。→ 判据：**给“长什么样”不给“里面是什么”**；预览要停在能判断引号与类型的粒度。
- **★工具族按整组显隐，不能只露一部分；轮询工具的重复豁免挂在 `dispatch_action` 上**：**一个工具族要么整组可见、要么整组延迟**——**委派族（`sessions_spawn` / `subagents` / `agents_wait`）只能一起出现**，避免模型以为能力缺了一半；**轮询类工具保持延迟**，**`dispatch_action` 携带它们的 repeat exemption**，所以通过它轮询**不会被误判为重复调用**；**`progress_card` 这类常驻卡在默认 runner 首请求里直接带完整 schema**。→ 判据：**半个工具族比没有更坏**；轮询要走 dispatch，别直接反复调原工具。
- **★把技能名当工具 ID 调用时，错误要指回技能完整说明，不许把模型带进工具搜索**：**若模型把已准入的技能名误当工具 ID**，**错误要指回该技能的完整说明**，而不是让模型再去 tool search 里绕一圈。→ 判据：**错误路由要指向正确入口**；指错入口会让模型在错误的目录里反复找。
- **提升层**：工具（参数校验错误的可修复性）/ 模型（少一轮猜参数）/ 工作流（工具族与轮询的调用路径）/ 可复用 Skill（“错误即修复指令”的接口验收）。触发词：rejected field、received type、8,192 characters、expected input signature、short scalar preview、registered secrets redacted、tool family as one unit、repeat exemption、skill name mistaken for tool ID、MCP no coercion。


## r1187C-3 · 聊天流式不是 token delta：块流与预览流两层、75ms 合并、`text_end`/`message_end` 两种断点，未定尾只能在“尾”等（来源：docs.openclaw.ai `concepts/streaming` 330,860B，2026-12-09 r1187C 本轮 curl 200 实拉全文；逐串命中 `there is no true token-delta streaming to channel messages` / `75 ms cadence` / `blockStreamingBreak` / `message_end` / `splits on blank lines (paragraph boundaries), not every newline` / `Only that pending tail waits` / `does not reclassify earlier text as commentary` / `from the assistant text after the last tool call`）

- **★通道消息没有真 token-delta：只有“块流”（完成块当普通消息发）与“预览流”（临时预览消息的 send+edit/append）两层；快速 delta 在预览回调与 worker 快照前按 75ms 合并，边界与最终结算会 flush 待发文本**：原文 `OpenClaw has two independent streaming layers, and there is no true token-delta streaming to channel messages.` 与 `Rapid provider deltas are coalesced before channel preview callbacks and worker preview snapshots, with a 75 ms cadence.` 判据：**“看起来像打字机”不等于“逐 token 发消息”**——渠道侧是块/预览，别按 token 级延迟做验收。
- **★块断点二选一：`text_end` 一有块就发、每个 text_end flush；`message_end` 等整条消息完再 flush，但缓冲超过 `maxChars` 仍会切多块**：原文 `message_end: wait until the assistant message finishes, then flush buffered output. Still uses the chunker if the buffered text exceeds maxChars, so it can emit multiple chunks at the end.` 判据：**“等整条”不是“一定只发一条”**——上限仍然生效，大回复在末尾也会被切成多块。
- **★`chunkMode: "newline"` 按空行（段落边界）切，不是每个换行都切；超限后才回退按长度切**：原文 `streaming.chunkMode: "newline" splits on blank lines (paragraph boundaries), not every newline, before falling back to length chunking once the text exceeds the limit.` 判据：**按行切会切碎列表项与代码块**——段落边界优先，长度只是兜底。
- **★只让“未定的尾”等：最终答案块在尾部工具语法或 Markdown 归属仍歧义时等待；识别出的工具调用隐藏，字面示例与未完成文本在 text end 释放；普通正文与 fenced 示例继续流**：原文 `Final-answer blocks wait while trailing tool syntax or Markdown ownership is still ambiguous. Recognized calls are hidden; literal examples and unfinished text are released when the text ends.` 与 `Only that pending tail waits: ordinary prose and fenced examples keep streaming.` 判据：**不要为了防半截工具调用而冻结整段输出**——只冻结可能被语法改写的那一截尾部。
- **★没有声明 text phase 的 provider（普通 Chat Completions、原生 Ollama）：可见文本边到边流，后续工具调用或 reasoning 续写不会把前面的文本追溯改判为 commentary；最终回复在 turn 末从“最后一次工具调用之后的助手文本”里选，但已展示在 live surface/预览里的文本不会被撤回**：原文 `A later tool call or reasoning continuation does not reclassify earlier text as commentary.` 与 `channels with block streaming off select their final text reply at turn end from the assistant text after the last tool call ... This selection does not retract text already shown in a live surface or channel preview.` 判据：**“最终回复”是事后选择，不是对已发内容的重写权**——已展示的不能靠“我改判了”收回。
- **★成功结算的工具批若有意结束 turn，未分相的旁白仍算回复；不要用“缺答案”错误替代它，也不要再要一次模型响应；等子代理是另一回事，早先的工具旁白留在 transcript，但 Signal 这类不展示 commentary 的渠道不会把它当最终回复发**：原文 `If a successfully settled tool batch intentionally ends the turn, any unphased narration remains the reply. OpenClaw does not replace that narration with a missing-answer error or require another model response.` 判据：**“没有最终答案块”不等于“回答失败”**——旁白就是回复；只有等待子代理才需要另一条明确的等待/最终答案。
- **★空白或不可见格式字符组成的回复要保持空，即使该字符跨 provider 块被切开**：原文 `Answers containing only whitespace or invisible formatting characters stay empty, including when a character is split across provider chunks.` 判据：**空回复判定要在拼接后做**——按块判会把跨块拼出的不可见字符漏成“有内容”。
- **与既有条目的边界**：仓库已有进度播报、流式工具参数、压缩窗口等条；本条新增的是**两层流与 75ms 合并、text_end/message_end 断点、newline 按空行、只冻结未定尾、无 text phase 不改判、最终回复不撤回已展示、结算工具批旁白即回复、跨块空白判空**，重叠约 25%，独有增量 >70%。
- **提升层**：模型（文本阶段语义）/ 工具（块流与预览流参数）/ 工作流（断点选择与最终回复选择）/ 可复用 Skill（“只等未定尾；最终回复不是撤回权”）。
