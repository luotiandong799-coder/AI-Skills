---
name: wb-max-token-saver
description: >-
  动作与 token 压缩、答案优先（已合并原 caveman 技能，**管输出侧：我 → 用户**；输入侧"读进来怎么取舍"不归本技能，走 `wb-context-compressor`）。每轮回复默认应用：先给结论（answer-first）、无空泛套话、无 AI 味填充、无重复开场白；工具输出 / 日志 / 长文本只保留与问题相关的要点，不原样堆砌；做长任务时控制上下文与工具调用的消耗（少读、按需读、不重复读）；完整文档 / 报告 / 分析任务按完整交付、不因"简短"缩水；结论必须基于已核实证据；安全警告 / 不可逆确认 / 多步顺序 / 用户要求澄清时临时恢复完整句式，之后立刻恢复压缩。触发词："caveman mode" / "use caveman" / "less tokens" / "省 token" / "降低调用成本" / "换便宜模型" / "模型降档" / "先强后弱" / "一次性成本" / "边际成本" / "减少轮数" / "换挡信号" / "热路径" / "别唠叨" / "正常模式" / "off"。关闭："stop caveman" / "normal mode" / "正常模式"。、裁剪保序、部分保留超预算、请求级开销双计、复合内容漏计、超大工具结果延迟注入、延迟加载命名空间封装
version: 1.221.0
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
## r1200B-2 · 工具输出外置：大结果不进上下文，只进本地索引，模型按需取片段（来源：GitHub `mksglu/context-mode` README 50,105B，2026-12-09 r1200B 实拉；逐串命中 `OUTPUT_CAP` 16,384 B / `REPLACE_TRIGGER_BYTES` 4,096 B / `STATE_BUDGET` 2,048 B / `Porter-stemmed` / `trigram` / `RRF_K` 60 / `ctx_resume`）

- **三道闸**：① PreToolUse 拦整文件 Read > **16,384B** 与 `cat`/`tail` 单文件倾倒；**带行范围的 Read 照常放行**；拦截时直接给出精确的 `ctx_execute` 替代调用。② PostToolUse 对 > **4,096B** 的输出整体入索引，只回最佳匹配块 + 一行 `ctx_search` 指针。③ 压缩后状态块 ≤ **2,048B**，每条长行变成 `ctx_resume(seq)` 指针，单次 resume 回复也 ≤2,048B。
- **索引契约**：按 ≤ **4,096B** 分块，Markdown 块不跨标题；SQLite FTS5 **双表**——Porter 词干表（词）+ trigram 表（路径、名称、词片段）；检索各表 BM25 后做 RRF 融合（`RRF_K`=60），snippet ≤ **800B**；返回空列表前先用索引词做拼写纠正。
- **Code Mode**：让 agent 写短脚本在沙箱里读数据，**只有脚本 print 的内容进上下文**（上限同样 16,384B）；超时 600s，超时杀整个进程组。
- → 判据：**别把"截断"当"外置"**——截断丢信息且不可回查；外置必须保留全量索引 + 稳定指针 + 可检索。
- **提升层**：工具（输出闸与索引）/ 工作流（大输出先脚本后上下文）。

## r1201A-3 · 先跑零模型信号，再谈付费调用；每一段都能停（来源：GitHub `ethanplusai/sellbird` README 17,720B，2026-12-09 r1201A 实拉；逐串命中 `three HTTP requests each, no model call` / `Every paid search shows its cost before it runs` / `stop at any step`）

- **零模型先行**：读公司官网提取购买信号走 **每家 3 次 HTTP 请求、0 次模型调用**；能靠确定性抓取拿到的信息，不先交给模型总结。
- **成本先显**：每一次付费检索在运行前显示价格；没有价签的付费调用不发起。
- **分段可停**：整条流水线可在任意一步停下（找到→读站→找人→验址→写发→回信），只要名单就 `export`，不必为了“跑完整”而多花后段成本。
- → 判据：**先问“这一步非模型不可吗”**——免费确定性信号能替代的，模型调用就是浪费；付费步骤必须先看到价，再决定是否继续。
- **提升层**：工作流（成本闸与分段停点）/ 工具（零模型抓取）/ 可复用 Skill（调用前成本检查单）。

## r1201C-2 · 工具目录分级披露：预算按上下文百分比给，超载服务器单独降级（来源：Hermes Agent 官方 Tool Search 文档 227,845B，2026-12-09 r1201C 实拉；逐串命中 `listing_max_tokens` / `threshold_pct` 5 / `Tier` 0-2 / `Degradation is per server` / `available_sources` / `each entry gets its own scope check`）

- **预算公式**：目录清单可用额度 = `min(threshold_pct% × 上下文长度, listing_max_tokens)`（默认 5% / 4,000 tokens）；不是固定字数，而是随模型窗口缩放。
- **三档披露**：0 档无延迟工具→全部直载；1 档桥接 + 全部延迟工具的“名称+短描述”清单（超预算退化为仅名称）；2 档只留“桥接 + 每服务器一行（名称+工具数）”，具体工具靠检索发现。
- **按服务器降级，不搞一刀切**：一个超大服务器（如 3,300 个工具、名字就 32K tokens）折叠成摘要行时，小服务器仍保留逐工具清单。
- **检索空结果要给“可达域”摘要**：每个无命中 query 附带 `available_sources`，避免词面没命中被误判成“没有这个能力”。
- **调用仍走真身检查**：批量里本地工具逐条拆开，每条各自过 scope/schema/hook/审批；模型用真名调延迟工具时先改写成桥接调用，不能绕过检查。
- → 判据：**“工具太多”先降目录可见度，不要删工具**——工具留着可检索，只是不常驻 schema。
- **提升层**：工具（目录披露）/ 工作流（按档降级）/ 可复用 Skill（工具预算配置单）。

## r1203A-2 · 把反复要回答的问题预编译成“心智模型页”：读它是一次数据库读，不再检索不再调模型（来源：GitHub `hindsightai/hindsight` README 26,042B，2026-12-10 r1203A 实拉；逐串命中 `A mental model is a standing answer to a question about a bank` / `rewrites it in the background` / `Reading one is a database read — no retrieval, no LLM call` / `boot with a page of settled knowledge`）

- 对每次会话都要重新查一遍的稳定问题（用户偏好、项目架构、约定），先定义成一个 **standing question**，把答案写成可读页并后台随新证据重写。
- 读取该页是 **DB read**：不走向量检索、不调 LLM；agent 启动直接拿“已定知识”，避免每轮重新发现。
- 页面可投影成普通 Markdown 存放，便于审阅与版本化；后台重写要有触发条件，不能每轮全量重算。
- → 判据：**“每次都搜一遍”与“先读已定结论”**是两种成本结构；高频稳定问题应预编译，长尾问题才走检索。
- **提升层**：工具（预编译页）/ 工作流（启动读页→例外才检索）/ 可复用 Skill（standing question 模板）。

## r1203B-3 · 观察树先给“可 ls/grep 的目录”，再决定要不要问：按实体分组、无 LLM、路径确定（来源：GitHub `hindsightai/hindsight`·`hindsight-docs/docs/developer/observations.mdx` 27,314B，2026-12-10 r1203B 实拉；逐串命中 `Observation Tree` / `one file per topic` / `an agent can \`ls\` and \`grep\` it` / `grouped by the entities the observations mention, with no LLM call` / `the same bank always gives the same paths` / `Open Knowledge Format`）

- 把观察导出成**文件夹式 Markdown 树**：一个主题一个文件，每个文件夹一个 `index.md` 说明里面有什么。
- 分组按观察提到的**实体**，**不调 LLM**；同一记忆库每次重建给出**相同路径**，可稳定引用与 diff。
- agent 可以先 `ls` / `grep` 看“这个库知道什么”，再决定要不要发起检索或提问；人也能直接浏览审计。
- 输出遵循 **Open Knowledge Format（OKF）**，外部工具可直接读；这是“先看目录再取内容”的渐进披露，不是把全库塞进上下文。
- → 判据：**“有没有相关知识”与“相关知识是什么”是两个问题**——先给目录回答前者，成本远低于先跑一次语义检索。
- **提升层**：工具（可浏览知识树）/ 工作流（ls/grep 预检→按需检索）/ 可复用 Skill（OKF 目录约定）。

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


## §"90% 视觉 + 10% 文字"：文字是元素，不是段落
来源：GitHub `anthropics/skills`·`skills/canvas-design/SKILL.md`（2026-11-18 实拉）

- **先写视觉哲学，再上画布**：给这场表达命名，用 4–6 段只谈空间/形/色/材质/尺度/节奏/构图/层级；哲学里不写文案、不写版式、不点名主题。主题作为"不外露的引用"织进形式——内行认得，外行只觉得好看。
- **文字占比是判据**：一旦成段，视觉就退化成背景；只留关键短语，字体要参与构图而不是排在图上。
- **精修第二遍只做减法**：不加新图形、不加新滤镜、不加新层级；直觉想"再画一个新东西"时停手，改问"怎么让已经有的更像成品"。
- **边界优先于创意**：所有元素在画布内、不重叠、留安全边距；出画与压字是执行失误，不是风格。
- **省话写法**：先给一句运动名 + 三条视觉规则（空间/色/字），比写十行版式描述更短也更能被正确执行。

> 学习轮/来源条目共 136 节，原文已整段下沉 `references/knowledge-base.md`（按 `rXXXX` 或关键词检索）；正文只保留常驻操作手册。

## r1208C · 抓取缓存要按“输出整形参数”分键：调大上限后不得复用旧的截断结果（来源：OpenClaw 发布说明 `https://docs.openclaw.ai/releases/2026.12.6`，2026-12-10 r1208C 逐字复拉；逐串命中 `web_fetch` / `no longer reuses a result cut short by a lower size limit` / `after you raise maxResponseBytes`）

- **★缓存键必须包含“会改变输出形状”的参数，不能只含 URL**：`maxResponseBytes` 决定抓下来的正文是否被截断；把上限调大后，若缓存仍按 URL 命中，就会把上次的短结果原样复用，看起来“参数没生效”。→ 判据：**凡是输出长度/格式/页数会变的上限，都要进缓存键**——URL 相同不等于结果相同，截断与否是结果的一部分。
- **★“截断结果”要标记为不完整，不能被当作完整内容继续消费**：缓存里存的是 cut short 的结果时，后续摘要/引用都要知道它不完整；调大上限应触发重取，而不是在旧短文本上继续加工。→ 判据：**先问“这份缓存是不是被截过”，再决定能不能复用**；不完整结果进入上下文，会把“没抓到”误报成“原文就这些”。
- **与既有 maxChars/maxCharsCap/maxResponseBytes 三层钳制分工**：那三层管“一次能取多少”；本条管“取过之后能不能复用”——上限是输入参数，缓存键是复用条件，两者必须同时正确。→ **提升层**：工具（缓存键设计）/ 工作流（重取判定）/ 可复用 Skill（抓取缓存验收单）。

## r1209C · 外部记忆召回默认整段注入，溢出才走“首尾预览+文件指针”，但中段相关性最高的部分会看不见（来源：Hermes Agent 官方 Memory 文档 `https://hermes-agent.nousresearch.com/docs/user-guide/features/memory`，2026-12-10 r1209C 实拉 366,504B；逐串命中 `External memory providers return their full prefetched context by default, up to a safety ceiling of 10× hooks.output_spill.max_chars` / `at least 100,000 characters` / `memory.prefetch_spill_enabled: true` / `replacing oversized recall with a head/tail preview and a file path` / `the relevance-ranked middle is no longer immediately visible to the model` / `Prefer your provider's own recall budget when available` / `Settings are captured at provider registration`）

- **★召回结果默认整段给，只有超过安全上限才溢出**：外部记忆 provider 默认返回完整预取上下文，上限是 `10× hooks.output_spill.max_chars`（至少 100,000 字符）；超过才落盘。→ 判据：**先让 provider 自己裁，再让宿主兜底**——宿主的上限是防爆闸，不是首选裁剪器。
- **★溢出用“首尾预览+文件路径”会丢掉中段，而中段常是相关性最高的部分**：`prefetch_spill_enabled: true` 把超长召回换成 head/tail preview + file path；省了回放上下文，但 `the relevance-ranked middle is no longer immediately visible to the model`。→ 判据：**按相关性排序的召回，截中间等于截掉答案**；要用溢出，先确认列表不是按分数排的，或让模型能按指针回读。
- **★优先用 provider 自己的召回预算**：原文 `Prefer your provider's own recall budget when available`；并且这些设置 `captured at provider registration`，改完要重启 provider 才生效。→ 判据：**预算该在召回侧裁，不该在展示侧砍**；在入口按相关性取 top-k，比在出口按位置砍头尾更不容易丢关键证据。
- **与 §r1208C 抓取缓存分键分工**：那条管“抓回来的网页能不能复用”；本条管**已召回的 memory 上下文怎么进窗口、溢出时砍哪一段**。→ **提升层**：工作流（召回预算与溢出策略）/ 工具（spill 阈值与指针）/ 可复用 Skill（召回溢出检查单）。

## r1222A-1 · Agentic FinOps：按「成功任务」计价，不按 token 账单决定去留（来源：Dify《Beyond the Token Bill: Tracking Real AI Agent Costs and Value》`https://dify.ai/blog/beyond-the-token-bill-tracking-real-ai-agent-costs-and-value`，2026-12-10 r1222A 实拉；逐串命中 `Cost per successful task = Total cost of all attempts ÷ Number of successful tasks` / `including failed runs, retries, and required human review` / `Retry and failure cost rate` / `Quality-adjusted cost` / `verified business outcomes` / `same task cohort, time period, and cost scope`）

- **★先定任务 cohort 与成功标准，再算钱**：同一任务范围、同一时间窗、同一成本口径；分母只数「达到事先约定业务标准」的任务（如已核准的财务分录、已解决的工单），不数技术跑完。还没把基础设施与人工成本并进来时，只能叫 **estimated model cost per successful task**，不能对外说全成本。→ 判据：**口径不一致的“降本”只是把成本挪到别的科目**。
- **★成本分子要覆盖六类投入，不能只算 prompt/completion token**：模型调用（含路由、多步推理、fallback、LLM 评审）、知识与检索（解析/索引/向量存储/查询/Agentic RAG 多轮）、工具与付费 API、基础设施与运行时、重试与失败（超时、废弃 run、恢复路径）、评估与人工复核（审批、升级、员工返工）。→ 判据：**换低价模型若引发重试或人工改写，单任务总成本反而更高**。
- **★六个指标各自绑定一个决策**：cost per run（平均消耗是否漂移）/ cost per successful task（产出是否经济）/ cost per business outcome（是否推动业务结果）/ cost per human intervention（还剩多少人工负担）/ retry and failure cost rate（可靠性是否在偷偷烧钱）/ quality-adjusted cost（同等质量下哪种配置更值）。→ 判据：**只报一个总账单，无法决定 scale / optimize / restrict / retire**。
- **★三层证据分开，不从活动量推 ROI**：系统活动（runs/messages/tokens/tool calls/latency）→ 任务结果（检索准确、工具成功、输出可用、守住政策）→ 业务结果（周转更快、处理量更高、单次服务成本更低）。三层要能用业务标识（ticket ID / transaction ID）串起来。→ 判据：**高活跃可能是反复失败**；活动量不是价值。
- **★按证据做四种组合动作**：稳定产出且单位成本可持续→scale；被重试/慢工具/超长上下文/过配模型拖累→optimize；标准任务经济但边缘案例不可靠→restrict scope；重复能力或维护费不划算→consolidate/retire。→ 判据：**每条结论都要能回到“哪个 workflow、哪个 owner、哪个版本、哪类请求”**。
- **与既有 token 压缩条目的分工**：既有条目管“怎么少花 token、怎么压缩输出”；本条管**花出去的钱怎么归因、按什么单位衡量、用哪个指标做去留决策**，重叠约 25%，独有增量 >75%。→ **提升层**：工作流（成本归因与组合治理）/ 可复用 Skill（成功任务成本表与六指标检查单）。触发词：cost per successful task、Agentic FinOps、cost per run、cost per business outcome、cost per human intervention、retry and failure cost rate、quality-adjusted cost、task cohort、verified business outcome。

## r1225A-2 · 同一模型换 harness，单任务 token 成本可差近三倍：质量对齐时必须连“每任务成本”一起报（来源：GitHub `MiniMax-AI/minimax-code`·`README.md` 2026-12-10 r1225A 本轮实拉；逐串命中 `running the same M4 checkpoint across eight mainstream coding harnesses on 230 tasks` / `while top-tier scores converge, per-task token cost varies nearly threefold` / `matching Claude Code's frontier quality using 57% fewer tokens` / `no harness scoring higher on fewer tokens` / `Pareto frontier`）

- **★harness 不是“薄包装”，它决定同一模型的成本**：同一 checkpoint、8 个主流 harness、230 个任务，顶尖分数会收敛，但每任务 token 成本相差近 3 倍。→ 判据：**只按模型选型、不按 harness 选型，等于把成本交给运气**；换 harness 要重测成本，不能沿用旧账。
- **★成本指标必须是“每任务”，不是“每百万 token 单价”**：单价相同，任务需要的轮数、重读量、工具回传量不同，最终账单差数倍。→ 判据：**报价单上的单价不能跨 harness 比较**；要在同一任务集上记 `tokens / accepted task`。
- **★质量与成本要画在同一条 Pareto 前沿上**：原文用“质量不低、token 更少”定义前沿，并给出 57% fewer tokens 的对照；只有质量不劣时，省 token 才算优势。→ 判据：**先过质量门，再谈省**；拿“更便宜”换“返工率上升”，不是前沿，是降级。
- **与既有性能对比条目分工**：已有条目管生产配置对齐、端到端占比、limiter、单主数字；本条补**harness 作为成本变量、每任务 token 指标、质量-成本 Pareto 前沿**，重叠约 40%，独有增量 >60%。→ **提升层**：工具（成本采集）/ 工作流（harness 选型）/ 可复用 Skill（每任务成本表）。触发词：same checkpoint、eight harnesses、per-task token cost、nearly threefold、Pareto frontier、57% fewer tokens、accepted task。

## r1225B-2 · 同一搜索能力按“调用位置”分两种计费：模型内触发只算回传 token，独立 API 按次收费（来源：deepseek-plugin.org/news《DeepSeek News, Official Dispatches & Fact-Check Watch》2026-12-10 本轮实拉；逐串命中 `server-side web search inside model calls becomes free` / `Effective 2026-11-18 12:00 UTC+8, server-side search and fetch triggered inside model calls incur $0 tool fee — only returned context tokens are billed` / `Standalone Search / Fetch APIs stay $0.75 per 1,000 successful requests` / `deepseek_web_search` / `deepseek_read_url`）

- **★先问“这次搜索是谁触发的”，再问单价**：同一个搜索能力，由模型在调用内触发时工具费为 0、只按回传的上下文 token 计费；作为独立 `/v1/tools/search` 调用时按 `$0.75/1,000` 成功请求计费。→ 判据：**成本对比必须写清入口**；拿独立 API 单价去估“模型内搜索”的成本，会高估到无法决策。
- **★“免工具费”不等于“免费”**：模型内搜索仍把结果作为 context token 计费，回传多少直接进账单。→ 判据：**省的是调用费，不是 token 费**；优化重点仍是“回传长度与相关性”，不是“多用搜索”。
- **★选型要按“任务形态”分流**：需要模型自己决定何时搜、边想边查 → 走模型内工具调用，成本随回传内容；需要固定批量、可缓存、独立重试的检索 → 走独立 API，成本按成功请求数，便于预算与限流。→ 判据：**同一能力两条计费曲线，按调用模式选，不按能力名选**。
- **与既有 token 经济学分工**：既有条目管输入/输出/缓存的价格比与压缩优先级；本条补**工具费与回传 token 费分离、按触发位置分账、两种入口的任务分流**，重叠约 25%，独有增量 >75%。→ **提升层**：工具（计费入口与预算）/ 工作流（搜索模式选型）/ 可复用 Skill（成本对比表）。触发词：server-side search、inside model calls、$0 tool fee、returned context tokens、standalone Search API、per 1,000 successful requests、billing boundary。

## r1230A-4 · 单任务总成本按六面算：换便宜模型可能是假省，重试与人工返工照样进账（来源：Dify《Beyond the Token Bill: Tracking Real AI Agent Costs and Value》2026-11-12，`https://dify.ai/blog/beyond-the-token-bill-tracking-real-ai-agent-costs-and-value` 2,673 词，2026-12-11 r1230A 实拉；逐串命中 `cost per successful task` / `Retries and failures` / `Evaluation and human review` / `total cost per completed task actually goes up` / `Application and workflow` / `Environment and change history`）

- **★只算 prompt/completion token 会漏掉大部分足迹**：一次任务可能跨多个模型、查知识库、调付费 API、重试失败步骤、停下来等人审批。完整成本六面：**模型**（路由、多步推理、回退、LLM 评估调用）/ **知识与检索**（解析、索引、向量存储、查询、Agentic RAG 多轮改写）/ **工具与 API**（付费搜索、CRM、支付、沙箱执行）/ **基础设施与运行时**（订阅、算力、数据库、日志保留、外部 tracing）/ **重试与失败**（重复调用、超时、放弃运行、错误恢复路径）/ **评估与人工复核**（质检、审批、升级、人工修不可用输出）。
- **★“更便宜”要在单任务总成本上验，不在单价表上判**：低价模型若引发重试、给 API 传坏参数、逼员工手改输出，**`total cost per completed task actually goes up`**。判据：**报“省了多少”之前先报单任务总成本与一次成功率**；只报月度账单是财务视角，不是运营视角。
- **★成本归因要能回答四问**：① 哪个应用/工作流产生了用量、共享 agent 被谁调用；② 哪个归属人与哪类任务（线索筛选、合规复核、订单分诊…）；③ 环境与变更历史——增长来自生产需求、沙箱测试，还是刚改了 prompt/版本；④ 依赖与执行状态——调了哪些模型与外部工具、是否按预期完成。
- **★同 token 量不等于同成本**：两个 token 消耗相同的 agent，运行成本可以差很多、业务结果更可能完全不同；**用“每完成一个任务的成本 + 可验证结果”作为续投判据**。
- **与既有条分工**：已有“质量与成本同画一条 Pareto 前沿”、缓存/工具费归因；本条补**六面全成本与单任务成本口径**，重叠约 35%，独有增量 >60%。
- **提升层**：工具（成本字段与单任务口径）/ 工作流（归因四问）/ 可复用 Skill（成本评审表）。触发词：cost per successful task、retries and failures、human review cost、cheaper model higher total、cost attribution four questions、environment and change history。

## r1233C-1 · 能把回合固化成脚本的判据：一次比较 + 双向证据 + 四连一致，改指令即作废（来源：OpenClaw 《Manage automations》`automation/cron-jobs/managing-jobs.md` 35,194 字，2026-12-11 r1233C 实拉；逐串命中 `Run this automation as a script?` / `entire alert decision is one comparison against one command's numeric output` / `At least two distinct alert readings must demonstrate that format` / `every recorded alert must match exactly` / `At least four more runs must agree after both outcomes have appeared` / `no compared run may lack its reading` / `Recording the outcome with automations (record_result) doesn't count as another tool call` / `A saved job timeout carries over unchanged if it is a whole number from 1 to 900 seconds` / `A parent-bound isolated agent turn gets no automatic offer`）

- **★可固化的形状只有一种：读一个数、比一个阈值、按固定模板说一句**：整个告警决策必须是"对一条命令的数值输出的一次比较"，比较方向、取用结果、返回回复都得被识别；出现例外分支、第二种决策或无法识别的措辞，就一直留在 agent 回合。
- **★模板证据要双向且可复现**：指令必须把**未换算的原始读数**按同一单位写进告警（如 `Alert if the salinity is above 3%.` 配 `Salinity: N%`，N 只在该处被声明为读数）；**至少两次不同的实际读数**演示同一模板，且**每一条记录的告警都与模板精确匹配**——只靠历史告警不能证明单位（温度读数可能是摄氏也可能是华氏）。
- **★一致性是计数出来的，不是感觉出来的**：**告警与安静两种结果都必须出现过**，之后**至少再有 4 次一致**，且**任何一次都不能缺读数**；每次运行记录的指令与工具版本必须同一，合格运行全部使用**同一个可重放的 `exec` 调用**且**只打印一个数字**（`record_result` 不算额外工具调用）；`command`/`workdir`/`env`/`timeoutSeconds` 原样保留，展示标题与 yield 间隔不影响判定。
- **★不给提议的五种情形**：condition trigger、`cron.triggers.enabled: false`、宿主执行被关、scratch 为空就跳过（脚本会照跑）、**绑定父会话的隔离回合**（headless 继承不到父的 workspace/cwd/沙箱/访问寿命）。
- **★固化不是"降级"而是"换载体"**：切换只把 agent 回合换成重复同一 `exec` 的脚本载荷，告警原文保留、调度与投递不变；**保存的超时必须是 1–900 的整数秒**才带过去，`0`/小数/更长都不提议，无超时则用脚本默认 300 秒；**编辑指令或工具即重置比较**，提议只对产生它的那个版本有效。
- → 判据：**"每次都这么判"和"判得一模一样"是两件事**——前者靠提示词，后者只能靠计数证据；**提升层**：工作流（把确定性判定下沉为脚本载荷）/ 工具（提议版本绑定与超时继承）/ 可复用 Skill（"触发词：scriptOffer、one comparison、two distinct readings、four more runs、1-900 integer timeout"）。

## r1237A-1 · 用量归因行给的是“覆盖多少用量”，不是“能省多少”；空闲期还有七个后台源在烧 token
- **原文事实**（Claude Code《Manage costs effectively》`https://code.claude.com/docs/en/costs.md`，2026-12-11 r1237A 本轮实拉 6,305 词；逐串命中 `Each row starts with a share of your recent usage, at least 10%` / `How to read the share: it tells you how much of your usage the row applies to, not how much the change saves` / `One request can count toward several rows, so the shares can add up to more than 100%` / `25% Trim ~/code/api/CLAUDE.md · 49k tokens per request` / `Stopped and re-created loops: Claude Code keys a row by the task's prompt, so a loop you stop and re-create stays one row` / `a one-line question in a session that has been open all day still draws usage for the whole conversation`）
- **判据**：① 优化排序用“该行为占近期用量的份额”排，不用“预计省多少”排——份额相加可超 100%，说明它是覆盖度而非预算，拿它当“省下 X%”会系统性高估收益。② 份额<10% 的行为官方不给建议行，说明**优先修大户、别修碎项**。③ 停在建的 loop 仍按原 prompt 归同一行，说明“改 prompt 内容”才真正消行，“换入口/换名字”只是换个壳继续烧。
- **空闲期七个后台源**（原文章节 `Why usage climbs in a long session` 逐条）：`Long context`（每请求全量重发，包括每个工具结果批次）/ `Cache misses`（间隔超过 cache lifetime 后首次消息全量重算）/ `Scheduled tasks`（空闲也触发，每次发全量上下文）/ `Background command check-ins`（后台命令无输出时仍逐次 check-in）/ `Cross-session messages`（可设 `crossSessionInbound: hold` 收件不投递）/ `Goal check-ins`（默认空闲最多 3 次，可 `CLAUDE_CODE_GOAL_CHECKIN_MINUTES=0` 关闭）/ `subagents 与 workflows` 与 `teammates`（各自独立请求、常驻即计费）。另 `Background token usage` 一节：会话回顾、空闲压缩、提示建议都是空闲消耗源，提示建议可关。
- **落地用法**：核算长期定时批的成本时，先扣“定时任务在空闲时段发的全量上下文”这一项再谈压缩收益；把无人值守的 loop 改成“无变化即静默退出”，而不是每轮照发。

## r1237B-1 · 缓存命中要按“两列清单”管：9 个动作破前缀、8 个动作不破；切模型/切 effort 都是重新计费
- **原文事实**（Claude Code《How Claude Code uses prompt caching》`https://code.claude.com/docs/en/prompt-caching.md`，2026-12-11 r1237B 本轮实拉 5,850 词；逐串命中 `Actions that invalidate the cache` / `Switching models` / `Changing effort level` / `Turning on fast mode` / `Connecting or removing an MCP server` / `Enabling or disabling a plugin` / `Denying an entire tool` / `Compacting the conversation` / `Accumulating many images` / `Upgrading Claude Code` / `Actions that keep the cache` / `Editing CLAUDE.md mid-session` / `Invoking skills and commands` / `Rewinding the conversation` / `opusplan … each plan-mode toggle is a model switch and starts a fresh cache`）
- **破缓存的 9 类**：换模型、改 effort、开/关 fast mode、增删 MCP server（工具定义进系统提示层）、启停插件（含 MCP 的插件）、按工具名整体 deny、压缩对话、图片累积到上限被批量剔除、升级版本。
- **不破缓存的 8 类**（可放心在中途做）：编辑仓库源文件、编辑根 CLAUDE.md（读入内存，改动要 `/clear` 或 `/compact` 才生效）、切权限模式（`opusplan` 除外）、切输出风格、调用 skill/命令（指令作为 user message 追加）、`/recap`、`/rewind`、spawn 子代理。
- **判据**：① 会话开头一次定好模型与 effort，中途别换；一次“看起来免费”的切换会换来一次全量重算。② 想丢掉走错的路，用 `/rewind` 回到已缓存的前缀，比 `/compact` 更省（压缩要另发一次读全历史的请求，冷缓存下最贵）。③ 判断某个操作贵不贵，先问“它改的是前缀里的哪一层”——只动对话尾部的一律便宜，动系统提示/工具定义的一律贵。

## r1238A-1 · 工具定义按需装载的四个旋钮：auto:N 阈值、每次只进 5 个、压缩即失忆、名字要能被搜到

- **原文事实**（Claude Code《Scale to many tools with tool search》`https://code.claude.com/docs/en/agent-sdk/tool-search.md` 1,528 词，2026-12-11 r1238A 实拉；逐串命中 `50 tools can use 10-20K tokens` / `Tool selection accuracy degrades with more than 30-50 tools loaded at once` / `Up to five of the most relevant tools are loaded into context by default` / `After that compaction, the agent searches for those tools again when it next needs them` / `Tool search adds one extra round-trip each time Claude searches for tools` / `With fewer than ~10 tools whose definitions fit comfortably in the context window, loading everything upfront is typically faster` / `until the definitions it can defer reach 10% of the model's context window` / `auto:5 activates when those definitions reach 5% of the context window` / `The SDK loads core built-in tools such as Bash, Read, and Edit upfront and doesn't count them toward the threshold` / `Maximum tools: 10,000 tools in your catalog` / `Names like search_slack_messages surface for a wider range of requests than query_slack`）
- **判据**：① 工具定义是**独立于对话的压力源**：50 个工具就吃 10–20K token，且超过 30–50 个后“选哪个工具”本身开始失准——所以工具多不是能力多，是两项成本同时上升。② **开启阈值按占比算而非按个数**：`auto` 在可延迟定义达到上下文 10% 时自动打开，`auto:N` 可调（5% 更早）。核心工具（Bash/Read/Edit）不计入阈值，别把它们算进预算。③ **每次只装 5 个**是最相关的上限，装进来的会一直可用，直到**消息压缩**把“发现它们的那段对话”压掉——压缩后工具缓存也失效，需要重新搜，这会额外多一次往返。④ 少于 ~10 个工具时预装更快：小工具面别硬上检索。⑤ **可检索性靠命名与描述**：`search_slack_messages` 比 `query_slack` 命中面更宽，描述里写“按关键词、频道、日期范围搜索”比“查询 Slack”更容易被搜到；工具目录上限 10,000，`alwaysLoad` 只留给高频小 server。


## r1240A-1 · 前缀缓存只认“前缀”：失效面与保缓存面必须分开记（来源：Claude Code《How Claude Code uses prompt caching》 https://code.claude.com/docs/en/prompt-caching ，2026-12-11 r1240A 实拉 6,743 词；逐串命中 `no per-file or per-segment caching` / `Denying an entire tool` / `Rewinding truncates back to a prefix that is already cached` / `ephemeral_1h_input_tokens`）

- **★缓存是“整段前缀精确匹配”，没有按文件或按段缓存**：每回合重发系统提示（核心指令+工具定义）、项目上下文（CLAUDE.md/auto memory/无 paths 的 rules）、全部历史；改动落在前缀任何位置，其后的全部重算。⇒ 判据：**别问“这个文件改了要不要重算”，要问“这次改动在第几层”**——只动会话层（追加消息/工具结果）不失效；动系统提示层（工具定义集合变了）整段归零。
- **★失效清单（按代价排序）**：换模型（每模型独立缓存，`opusplan` 进出计划模式=换模型）、改 effort、开/关 fast（两种速度各自缓存，首开把整段按 cache write 计费）、MCP server 连/断（tool search 延迟加载时不失效）、插件增删（skills/commands/agents/hooks 只追加不失效，带 MCP 的按 MCP 规则）、**整工具 deny**（裸名/`Bash(*)`/`mcp__*` 这类工具名位 glob；`Bash(rm *)` 这种带参数的 deny 不失效）、compact、图片/PDF 累积（按批淘汰最老，每批一次慢回合）、升级。
- **★保缓存清单**：改仓库文件、会话中改 CLAUDE.md（启动时读入内存）、切权限模式（除 opusplan）、换输出风格、调用 skill/command、`/recap`、`/rewind`、派子代理（父前缀不受影响）。
- **★TTL 是“按桶”而不是“按会话”**：主对话——订阅计划内 1h，计划外用额度/API key/云厂商 5m；子代理/工作流/teammate/压缩/会话标题——5m。控制项 `promptCacheTtl` / `subagentPromptCacheTtl`（或对应 env），取值只认 `5m`/`1h`；优先级 `FORCE_PROMPT_CACHING_5M` > 桶 env > 桶 setting > 子代理 `experimental.cacheTtl` > `ENABLE_PROMPT_CACHING_1H` > 默认。
- **★compact 与 rewind 的成本模型相反**：`/compact` 另发一条摘要请求（复用同一系统提示+历史+摘要指令），热缓存时只花“生成摘要”的钱，冷缓存（久未用后 resume 旧会话）最贵；`/rewind` 截回“已经在缓存里的前缀”，不新建前缀，通常比 compact 便宜。⇒ 判据：**要丢弃整条路径用 rewind，要保留结论压缩上下文用 compact，且放在任务自然断点**。
- **★验收看两个计数，不看感觉**：`claude -p "hello" --output-format json` 读 `usage.cache_creation.ephemeral_5m_input_tokens` / `ephemeral_1h_input_tokens`；`/usage` 的 `Prompt cache (main)` 行给命中率/未命中数/当前是否 warm，并点名最近一次 miss 的可能原因（如 `tool definitions changed`）；read:create 比持续偏低就是前缀在抖。
- 缓存范围：同机同目录才共享；并行同目录会话可互读；顺序会话还需启动时 git 快照一致；fork 继承父前缀，subagent 不继承（首请求不读父缓存）。
- 提升层：工具（成本预算）/ 工作流（会话编排）。触发词：前缀缓存、cache_creation、ephemeral_1h、rewind vs compact、整工具 deny、TTL 桶、tool definitions changed。

## r1245A-2 · 命令感知的工具输出过滤，以及“节省率必须在目标模型上实测”（来源：GitHub `JayPokale/Chisle` README 14,018 B，2026-12-11 r1245A 实拉；MIT；过滤比与三模型对照均为仓库已提交 benchmark）

- **★按命令类型定制过滤器，不搞通用压缩**：同一套规则对 `npm test` 与 `git log` 该保留的东西完全不同。官方过滤器的五个动作：去 ANSI 颜色码、折叠重复行、**省略中段但把全文落盘可回查**、**保留失败用例与其错误行**、按命令选模板。实测（原始字符 → 模型实际读到）：`npm test` 19,374 → 445（−98%）、失败的 `npm test` 16,107 → 309（−98%）、`git status` 485 → 92（−81%）、`git log -n 15` 6,561 → 3,784（−42%）；37 条真实命令合计只读到原始输出的 **28%**。→ 判据：**“失败原因”是唯一不能省的字段**——省掉通过行可以，省掉那一条 fail + error 等于把调试成本转嫁回下一轮。
- **★省略中段必须落盘，否则是截断不是压缩**：被省略的部分写进文件并给出指针，模型需要时再取。→ 判据：**能回查的省略才安全**；无法回查的省略会让模型在信息缺失时编造。
- **★节省率是模型相关的，弱模型上可能为负**：同一规则集、同一 13 prompts × 3 runs、以 billed output tokens 占“无规则集”基线的百分比计——Opus 5.5 上 **51%**、Sonnet 5.5 上 **61%**，但 Haiku 4.5 上同类规则集（ponytail）读到 **115%**，即比不加规则更贵，原因是规则触发的**隐藏思考**吃掉了省下的输出；accuracy 均以 156/156 为护栏。→ 判据：**别拿强模型上的节省率外推到弱模型**；换模型必须重测，且要看 billed tokens 而不是答案字数。
- **★计分口径要写死，否则数字不可比**：分子 = billed output tokens（不是可见答案 token、不是字符），分母 = 同一模型同 prompt 的无规则集基线，缓存命中不计入规则集自身成本，原始 transcript 全部入库（含失败场次）。→ 判据：**“省了 40%”必须能说清省的是哪个计数**。
- **★还有一笔账单：从不调用但每轮都付费的 tool schema**：`chisle tools` 直接列出“你付了 schema 费用却从没用过”的工具，据此下线或延迟暴露。→ 判据：**工具数量不是能力，是每轮固定成本**；先按真实调用统计再删，别按印象删。
- **与既有条分工**：已有条管 answer-first、大输出外置进本地索引、工具目录降可见度、每步重放历史的 O(n²) 账单；本条补**按命令类型的过滤器动作与四条实测比值**、**省略中段落盘可回查**、**弱模型上节省率为负的对照**、**billed tokens 计分口径**、**按调用统计审计 schema 成本**。重叠约 30%，独有增量 >65%。→ **提升层**：工具（命令感知过滤器与 schema 审计）/ 工作流（换模型必重测）/ 可复用 Skill（过滤五动作 + 计分口径）。触发词：Chisle、command-aware filter、npm test 19,374、隐藏思考、billed output tokens、chisle tools。

## r1247C-1 · 工具输出外置要按“字节阈值 + 固定拦截序 + 检索回流”三层落地，参数级阈值可照抄（来源：GitHub `mksglu/context-mode`·`README.md`（ELv2，36,294★，2026-12-11 r1247C 一手实拉 49,621 字符；同日 GitHub Trending 第 1，469 stars today）；逐串命中 `checks the call in a fixed order: the user's deny list, WebFetch, curl and wget, inline HTTP and build commands, then a full-file Read over OUTPUT_CAP (16,384 B) and one-file shell dumps such as cat or tail` / `A Read with a line range runs as usual` / `its reply names the exact ctx_* call to use` / `Output over REPLACE_TRIGGER_BYTES (4,096 B) goes into the index whole, and the agent gets the best-matching chunks and one ctx_search line for the rest` / `chunks of at most MAX_CHUNK_BYTES (4,096 B)` / `A Markdown chunk stays inside one heading section, and a code block that fits stays whole` / `a Porter-stemmed table for words and a trigram table for paths, names and parts of words` / `ranks each table with BM25 and joins the two lists with Reciprocal Rank Fusion ... RRF_K = 60` / `it tries a spelling fix from the indexed words` / `SNIPPET_MAX_BYTES (800 B)` / `STATE_BUDGET (2,048 B)` / `ctx_resume(seq) pointer` / `median reply is 99.4% smaller` / `The data is 1,039,898 B; the agent gets 254 B`）

- **★拦截不是“看到大就拦”，而是一张有序表 + 行范围豁免**：先用户 deny list，再 WebFetch，再 curl/wget，再内联 HTTP 与构建命令，最后才是整文件 Read 超过 `OUTPUT_CAP`(16,384 B) 与单文件 shell dump（cat/tail）。**带行范围的 Read 明确放行**（精确读本来就便宜），别把“分页读大文件”也赶进沙箱，否则只是把成本换了个地方。
- **★拦截回复必须点名“替代调用的完整参数”**：不是提示“建议用沙箱”，而是直接给出 `ctx_execute` 及 `{"language":"shell","code":"<命令>","intent":"<你要什么>"}`；WebFetch 则点名先 `ctx_index` 再 `ctx_search`。模型少一次猜接口，就少一轮往返。
- **★宿主已先执行完的工具走“事后替换”档**：输出超过 `REPLACE_TRIGGER_BYTES`(4,096 B) 就整段落索引，只回**最匹配的块** + 一行 `ctx_search` 提示；这样对不支持事前拦截的宿主也能降载。
- **★索引分块按“语义边界”而不是等长切**：单块 ≤ `MAX_CHUNK_BYTES`(4,096 B)，Markdown 块不跨标题小节，能装下的代码块保持完整；双 FTS5 表——Porter 词干表管词，trigram 表管路径、文件名与词内片段。
- **★检索层用 BM25 双表 + RRF 融合，空结果前先做拼写修正**：每表 BM25 排序后按 `1/(RRF_K+rank)`、`RRF_K=60` 融合；返回空列表前用索引词做一次拼写修正；单条片段 ≤ `SNIPPET_MAX_BYTES`(800 B)；检索范围分 session / worktree / 整项目三档。
- **★压缩后恢复用“状态块 + 指针”，不重放全文**：状态块 ≤ `STATE_BUDGET`(2,048 B)，长行变成 `ctx_resume(seq)` 指针回原行，单次恢复回复 ≤ `RESUME_CAP`(2,048 B)——恢复是“按需取行”，不是“把账本再灌一遍”。
- **量化基线（可当验收线）**：≥10 KB 原始输出的 36 行基准中位节省 **99.4%** 字节；1,039,898 B 的 JSON 经 Code Mode 只回 254 B；钩子开销 7.5–12.3 ms，20 次检索/8 文件 1.62 ms 中位。
- 分工：与 r1204A 的“拦截顺序 + 数据沙箱 + 零遥测哨兵”同源但本点补的是**参数级阈值、行范围豁免、双表融合与指针式恢复**；提升层：工具（外置管线）/ 工作流（读大文件前先选档）/ 可复用 Skill（阈值表）。触发词：OUTPUT_CAP、REPLACE_TRIGGER_BYTES、MAX_CHUNK_BYTES、RRF_K、ctx_resume、行范围豁免、事后替换。

## r1249A-3 · 记忆系统的小判断应下沉到“类型化决策模型”，别让大模型解析自由文本（来源：GitHub `hindsightai/hindsight`·`README.md`（MIT，70,487★，2026-12-11 r1249A 一手实拉 25,843 字符；同日 Trending 第 6）；逐串命中 `A decision model answers those directly, with a typed answer instead of text to parse` / `so Hindsight sends far fewer of them to your LLM` / `is this fact new, which of these memories matter for the question, could this change a page` / `hs-decide-1-flash` / `0.8B` / `hs-rerank-1` / `114M` / `hs-embed-1` / `384-dimensional vectors` / `disposition traits (skepticism, literalism, empathy)`）

- **★把“记忆维护中的三问”单独建模**：是否新事实、哪些记忆与问题相关、这条是否会改动某个页面——这三类判断高频、答案空间小，适合返回**枚举/结构体**而不是一段解释文本；让主模型只做“用判断结果”，不再逐条读写解释。
- **★类型化答案的直接收益是调用次数与解析成本双降**：原文明确“发送给 LLM 的次数大幅减少”；对个人 Agent 的可迁移做法是：任何“是/否/哪一个”的内部判断，优先定义成固定字段的输出契约（布尔、ID 列表、枚举），而不是让模型写一句自然语言再正则提取。
- **★判断模型、重排器、嵌入器分层承担，不混在一个大模型里**：0.8B 决策、114M 重排、112M 嵌入（384 维）；每层只解决一种子问题。设计自己的记忆/检索链路时，也应按“判断/排序/表示”拆开，避免一个提示词包办三种工作。
- **★记忆库带“倾向参数”，反思不假装中立**：每个 bank 可设 skepticism / literalism / empathy 等 disposition，直接影响 reflect 如何权衡记忆。个人使用时等价于给“复盘/评估”显式设定怀疑度与字面程度，而不是每次靠语气暗示。
- 分工：与 r1203A“观测证据化/心智模型直读”互补，本点补的是**判断层下沉、类型化输出契约、三层模型拆分与倾向参数**；提升层：工具（判断接口）/ 工作流（记忆维护链路）/ 可复用 Skill（三问输出契约）。触发词：typed answer、三问、枚举输出、判断/重排/嵌入分层、disposition。

## r1252C-3 · 长上下文是独立配额档：1M 窗口要"够格的凭证"，失败只出现在长会话，处置靠降窗与 fallback（来源：docs.openclaw.ai `gateway/troubleshooting/skills-and-model-providers.md` 8,248 字符，2026-12-12 r1252C 本轮实拉；逐串命中 `HTTP 429: rate_limit_error: Extra usage is required for long context requests` / `native 1M context window` / `legacy params.context1m: true` / `Requests fail only on long sessions/model runs that need the 1M context path` / `Configure fallback models so runs continue when Anthropic long-context requests are rejected`）

- **★长上下文不是一个"更大的窗口"，是一个单独的计费/准入档**：报错原文是 `Extra usage is required for long context requests`，返回 429 而不是"窗口超限"。→ 判据：**把它当容量问题去压缩历史，是修错方向**；它是资格问题，压得再短也不会通过 1M 路径。
- **★区分"原生 1M 模型"与"配置里残留的 context1m 开关"**：前者是模型本身能力，后者是老配置里遗留的 `params.context1m: true`，会继续把请求推上长上下文路径。→ 判据：**换到标准窗口模型后仍报 429，先查配置残留**，不要先怀疑账号。
- **★失败形态是"只在长会话/长 run 上失败"，短请求正常**：这是识别该问题最快的特征。→ 判据：**同一账号短任务全绿、长任务全红，且报的是 extra usage，就锁定这一档**；不要按"整体网络/限流"处理。
- **★处置是三步有顺序的：降窗 → 清残留 → 配 fallback**：先换标准窗口模型或删掉 legacy `context1m`，再为长上下文请求配 fallback 模型让 run 能继续。→ 判据：**只降窗不配 fallback，长任务会从"报错"变成"静默失败或半途中断"**；fallback 是让长任务有退路，不是掩盖错误。
- 与既有 token 成本条的分工：既有条算六类成本分子；本条补**长上下文这一独立档位的准入与失败形态**，重叠约 30%，独有增量 >65%。
- 提升层：工具（模型/凭证档位与 fallback 配置）/ 工作流（长任务失败定位顺序）。触发词：long context 429、extra usage、1M context、context1m、只长会话失败、降窗、fallback models。

## r1258A-3 · 长会话重启先量后切，状态卡死 60 行（来源：lean-agent-skills·`pahesilva1/lean-agent-skills` `cut-agent-context-cost/SKILL.md`（SHA `cb5b5af1e36ab039f1fb68d356435bd84d3986f1`，2026-12-12 r1258A 经 GitHub MCP 实拉）；逐串命中 `a long-running coordinator chat re-read about 640k tokens per message` / `After saving a 60-line state file and restarting with fresh context it re-read about 62k` / `measure, save state, restart, resume` / `Exit 3 = transcript not found` / `One restart message, one state file. Do not stack summaries on top of summaries.` / `The state file is a handoff, not a log`）

- **★先量每条消息的重读成本，再决定是否重启**：脚本读 transcript 的 `message.usage`（fresh input + cache read + cache write），超阈值以退出码 10 提示重启；不带 `--me` 时列出近 30 分钟所有会话，供协调者审计全部聊天。→ 判据：**"感觉很长"不是证据**；有数才谈压缩或重启。
- **★阈值分两档**：无人类直聊的协调会话默认 150k；有人类对话的会话可放宽到 250k，因为每次重启都要人多接一手。→ 判据：**重启成本由人付时阈值要放宽**。
- **★状态卡 ≤60 行、六段固定、查密**：角色 / 在跑任务与子代理（各返回什么、返到哪）/ 等人类拍板的事 / 有序下一步（具体到能直接开工）/ 当日规则（不在项目指令或技能里的才写）/ 关键路径；校验器超行、缺段、疑似密钥直接失败，密钥只写"存在哪"。→ 判据：**状态卡是交接不是日志**——仓库里有的只留路径。
- **★一次重启一张卡，不叠摘要**：禁止在旧摘要上再叠新摘要；重启后用同一量测复查（应是小数字），缺什么补进卡里留给下次。→ 判据：**摘要套摘要 = 误差复利**。
- **分工 + 提升层**：与既有"压缩恢复靠显式状态文件/单一状态源"重叠约 45%，独有增量 >50%（量测入口、双阈值、60 行六段契约、禁止叠摘要）。→ **提升层：工具（transcript 量测脚本）/ 工作流（量—存—重—续）/ 可复用 Skill（状态卡模板）**。
- 触发词：上下文重读成本、640k、重启阈值 150k/250k、60 行状态卡、六段、check-state、不叠摘要、transcript usage。

## r1259B-1 · "出站投影"与"存储历史"分层：超长工具参数用可见标记顶替、原文留档；被剥空的思考回合要补非空占位（来源：docs.openclaw.ai·`reference/transcript-hygiene`（2026-12-12 r1259B 实拉，正文 54,249 字符）；逐串命中 `Runtime transcript state stays in SQLite; provider-specific assistant-prefill stripping happens only while constructing outbound payloads` / `This deterministic request projection leaves stored history unchanged` / `OpenClaw replaces them with a visible [Saved tool arguments omitted ...] marker` / `The marker tells the model to use the paired tool result and avoid repeating completed actions` / `The original arguments remain in saved chat history` / `replaced with non-empty omitted-reasoning text so provider adapters do not drop the replay turn`）

- **★两类修改要分账：存储层 vs 出站投影层**：运行时历史留在 SQLite；provider 兼容性处理（剥 prefill、修工具 ID、配对修复）只在**构造请求 payload 时**做。→ 判据：**把兼容补丁写回历史，等于让一次厂商适配永久污染记录**；投影坏了改投影，历史坏了改历史。
- **★超长工具参数不删除，而是替换成可见省略标记**：参数超限时用 `[Saved tool arguments omitted ...]` 顶替，标记的用途是**告诉模型去读配对的工具结果、别把已完成的动作再做一遍**；原始参数仍留在保存的历史里，用户不用重开会话。→ 判据：**直接丢参数会让模型重复执行同一动作**；"省略 + 指路"才是无损压缩。
- **★剥掉内容必须留非空占位，保住回合形状**：无签名/空思考块在重放前被剥离；剥完如果该回合变空，要塞**非空的"推理已省略"文本**，否则 provider 适配器会整条丢掉这一回合。→ 判据：**"清空"与"删行"不同**——协议要求回合非空的地方，净化后要补位。
- **★配对修复允许合成，但只在"证明工具没跑"时**：工具调用与结果配对错位时移动切点保持成对；缺失结果可合成 Codex 风格的 aborted 输出，前提是有证据表明工具确实没执行。→ 判据：**没有证据的合成结果等于伪造执行记录**。
- **分工 + 提升层**：既有 r1183C-2 管裁剪（soft-trim/hard-clear）与投影重放；本条管**重放层的净化规则与"补位"语义**。与 r1183C-2 重叠约 30%，独有增量 >65%。→ **提升层：工具（请求投影）/ 工作流（工具输出治理）/ 可复用 Skill（超长结果处理模板）**。触发词：transcript hygiene、出站投影、Saved tool arguments omitted、非空占位、配对修复、aborted 合成、投影不改历史。

## r1259B-2 · 让上下文"前缀稳定"的三条工程守则，以及缓存掉线时先看证据再归因（来源：docs.openclaw.ai·`reference/prompt-caching`（2026-12-12 r1259B 实拉，正文 109,307 字符）；逐串命中 `OpenClaw splits the system prompt into a stable prefix and a volatile suffix at an internal cache-prefix boundary` / `Bundled MCP tool catalogs are sorted by server name, then tool name before tool registration, so listTools() order changes do not churn the tools block and bust prompt-cache prefixes` / `The session prompt rebuilds only at these points` / `Outside these points and exceptions, a changed prefix is a bug` / `order means object key order changed without a tracked field-value change; it is wire evidence, not proof that the provider rendered different tokens` / `a drop where only the cap changed reports prefix-match`）

- **★把提示切成"稳定前缀 + 易变后缀"**：工具定义、技能元数据、工作区文件排在边界之上并保持**字节一致**；时间戳、每轮运行元数据放边界之下，日常抖动就不会打断可复用前缀。→ 判据：**只要把"每轮都变"的东西放前面，缓存必然每次重建**；排序即优化。
- **★集合型内容先按稳定键排序再渲染**：MCP 工具目录按 server 名、再按 tool 名排序后再注册，动作枚举按策略过滤后排序——这样 `listTools()` 的发现顺序变化不会搅动工具块。→ 判据：**集合天然无序，不排序就是把随机顺序写进提示词**；无序遍历是缓存杀手。
- **★会话内前缀只允许在"重建点"变化**：新会话 / `-new` / `-reset`、显式压缩、工具配置变更。其他任何变化都算 bug——测试默认在断言（前缀一变即失败），网关也会打一条 `[prompt-cache] prefix changed within session outside a rebuild point` 警告。→ 判据：**把"前缀稳定"当成可测不变量**，而不是当成运气；没有断言就没有稳定。
- **★掉线归因先看证据类型，别一口咬定"历史被改写"**：`order` 只表示对象键序变了、被追踪的字段值没变，是**线上证据**而不是"provider 真的重算了不同 token"；只有输出上限（`max_tokens` 等）变化的掉线会被判成 `prefix-match`（上限不参与前缀键）；`cacheRead` 下降也不证明历史被重写——原生请求体曾连续保持字节一致仍出现掉读。→ 判据：**"缓存命中率掉了"是现象，不是结论**；先分清 键序 / 参数 / 历史改写 / 厂商侧可用性。
- **分工 + 提升层**：与既有 r958B-6（"缓存边界按哪段稳定来切"）重叠约 40%，与 r715B-2（最小可缓存长度）重叠约 15%；本条独有的是**集合排序稳定化、重建点白名单 + 断言、以及归因口径的三分**。→ **提升层：工作流（提示装配顺序）/ 工具（缓存观测字段）/ 可复用 Skill（掉线诊断清单）**。触发词：前缀稳定、stable prefix / volatile suffix、工具排序、重建点、changed prefix is a bug、order vs value、prefix-match、cacheRead 下降归因。

## r1260C-3 · 常驻上下文分三层放：偏好（每次都用）／技能（部分任务用）／提示词（只用这一次），冲突时听当次请求（来源：n8n《Preferences》`https://docs.n8n.io/build/agentic-context-management/preferences.md`（17,862 字符）与《Skills》40,085 字符，2026-12-12 r1260C 实拉；逐串命中 `for a rule that applies to every task` / `Use a skill for steps, checks, and reference material that only some tasks need` / `Keep instructions for the current task in your prompt` / `If a preference conflicts with something you ask for directly, the AI tool follows your request and tells you which preference it set aside` / `n8n applies every preference in scope at once` / `get_user_preferences` / `before they create or change anything in n8n` / `A client that passes a projectId receives that one project`）\`

- **★三层各管一段，放错层就是长期 token 税**：每任务都要遵守的规则进偏好；只有部分任务需要的步骤/检查/参考资料进技能；只对本次有效的指示留在提示词里。→ 判据：**凡是"只对这一个工作流成立"的，必须留在 prompt**——写进偏好等于给所有任务加一条噪声。
- **★冲突时的默认裁决：听当次请求，并说明搁置了哪条偏好**：偏好不是硬约束，被覆盖要显式告知，而不是静默服从。→ 判据：**偏好是默认值，不是否决权**——需要硬约束就得另设闸门（校验器/审批），别指望偏好文本。
- **★同作用域内所有偏好一次性全部生效，不做优先级排序**：助手收到"全局 + 本人 + 当前打开项目"的偏好；MCP 客户端收到"全局 + 本人 + 所有可读项目"并按项目分组，传 projectId 才收窄到单个项目。→ 判据：**"哪条覆盖哪条"这个问题在偏好层不存在**，冲突只能靠文本写得互不矛盾。
- **★两种消费面的读取时机不同**：助手每条消息都重读（改了下一句就生效）；MCP 客户端要主动调用 `get_user_preferences`，服务端要求它在创建或修改任何东西之前先调。→ 判据：**"改完立即生效"只对助手成立**，对 MCP 客户端要靠调用顺序保证。
- **分工 + 提升层**：与既有"常驻指令/偏好"条目重叠约 40%，独有增量 >50%——本条给的是**三层归属判据**、**冲突裁决默认值**、**同层全量生效**、**两消费面读取时机**。→ **提升层：模型（上下文预算）／可复用 Skill（指令放置检查表）。**
- 触发词：偏好/技能/提示词三层、只对一次生效的留 prompt、冲突听请求、搁置偏好、同作用域全量生效、get_user_preferences、projectId 收窄。

## r1267A-3 · 常驻索引冻结在"会话首条保留消息之前"：跨回合字节一致，只有新会话/压缩才刷新（来源：OpenClaw《Knowledge as memory provider》Knowledge index 小节，2026-12-12 r1267A 实拉；逐串命中 `The index selects records recorded at or before the session's first retained message` / `so it stays byte-identical across turns and refreshes after a new session or compaction` / `Records saved during the session appear after the next refresh` / `Read failures omit the index and never block the turn` / `Granting or revoking read access changes the index on the conversation's next turn` / `Knowledge adds it through before_prompt_build appendSystemContext` / `When every page fits, the remaining space lists more unfiled claims`；全库 `first retained message` 0、`refreshes after a new session` 0、`at or before the session` 0）
- **★常驻目录要"冻"在会话起点**：追加进系统提示的索引只选**会话首条保留消息之前**已记录的条目，所以**整段在轮与轮之间字节一致**——前缀缓存不会被"这轮刚存的一条"打破；**只有新会话或压缩之后才刷新**，会话中新存的条目**下一轮刷新才出现**。
- **★读失败就省略，不能阻塞回合**：索引取不到时**只是不加这段**，回合照常跑；**授予/撤销读权限在会话下一轮生效**——权限是数据，但它改的是下一轮的前缀，不是当轮。
- **★预算用满就继续填未归档项**：整份索引 ≤4,000 字符；**所有页都放得下时，剩余空间继续列未归档 claim**（不浪费前缀预算）；无授权会话、沙箱会话、无宿主记忆权限的 agent、未配 store 的 agent **一律不给索引**。
- **提升层**：模型（前缀缓存与提示稳定性）／工作流（注入时机 SOP）／可复用 Skill（常驻索引的冻结规则）。触发词：first retained message、byte-identical across turns、refreshes after a new session、read failures omit、appendSystemContext


## r1267C-3 · 字符预算按 UTF-16 码元算：代理对必须整对处理，切在代理对内部的偏移直接拒绝（来源：同页《Knowledge tools》offsets 小节，2026-12-12 r1267C 实拉；逐串命中 `Source text offsets count UTF-16 code units` / `Pages preserve surrogate pairs and may stop one unit before the cap` / `An offset inside a surrogate pair is refused` / `A preview may stop one unit before its cap; later source lines do not fill that gap` / `maxChars 256–65,536`；全库 `surrogate pair` 仅命中第三方库噪声、`code unit` 与本义无关）
- **★预算单位是 UTF-16 码元，不是"字符"也不是字节**：源文本偏移按 **UTF-16 code units** 计（`maxChars` 256–65,536）；**切片必须保住代理对（surrogate pair）**——**可以比上限少停一个码元**，但**不能把一个 emoji / 补充平面字符切成半个**；**落在代理对内部的偏移一律拒绝**。→ 判据：**按"码元"算预算时，"字符"是不均匀的**——emoji 占 2 个码元，按字符数估预算必然超。
- **★提前收尾留下的空隙不回填**：预览**可以在上限前一个码元停**，**后面的源行不会回来填这个空隙**（不为了让预算"用满"而破坏边界）。
- **★一致性要求覆盖所有预览面**：时间线摘要、claim 卡、相关陈述、证据摘录**都保代理对**，规则要统一，不能只有正文守。
- **提升层**：工具（偏移与切片契约）／模型（"字符≠码元"的估算直觉）／可复用 Skill（预算切片检查项）。触发词：UTF-16 code units、surrogate pairs、stop one unit before the cap、offset inside a surrogate pair is refused


## r1268A-1 · 失败批不自动重试：只由"人明确点一下"触发，退避另算（来源：OpenClaw 官方《Logbook plugin》`https://docs.openclaw.ai/plugins/logbook`（12,911 字符 main 正文，2026-12-12 r1268A 实拉；逐串命中 `Failed batches are retried only on that explicit action to avoid repeated model spend` / `If the request fails, the reason stays visible until a retry starts successfully or you leave and reopen` / `After three consecutive failures, Logbook backs off for ten capture ticks and then retries` / `Pending changes show Pausing capture or Resuming capture, rather than claiming the change is complete`；全库 `retried only on that explicit action` 0））
- **★失败批的重试权交给显式动作**：模型批处理失败后**不会自动重试**（原文理由：**avoid repeated model spend**——避免同一份失败反复烧钱）；只有用户按下 `Analyze now` 这类**明确动作**才重试。→ 判据：**"自动重试"是最贵的默认**；失败结果可以先留、不主动再花一次。
- **★失败原因要一直可见**：请求失败的原因**保持显示**，直到**重试成功**或**用户离开并重新打开**——不让"看起来在等"掩盖"已经失败"。
- **★退避不是重试**：同一动作**连败三次**才进入**10 个采集周期的退避**再自动恢复；退避只发生在"采集"这一层，**不等于给失败的模型批开自动重试**。→ 两层策略分开：**采集层可自动退避，模型层只能人工重试**。
- **★状态要说"正在做"而不是"已完成"**：暂停/恢复期间状态显示 **Pausing capture / Resuming capture**，**不提前宣称变更完成**。
- **提升层**：工作流（失败处理策略）／工具（重试入口设计）／可复用 Skill（"昂贵失败不自动重试"检查项）。触发词：retried only on explicit action、repeated model spend、reason stays visible、ten capture ticks、Pausing/Resuming


## r1268A-2 · 采样先去"零信息样本"：连续相同帧标 idle，不进模型批（来源：同页《Logbook plugin》捕获/排障两节，2026-12-12 r1268A 实拉；逐串命中 `Consecutive identical frames are marked idle and excluded from analysis` / `Consecutive identical frames are idle evidence and do not enter analysis batches` / `Change the visible screen before testing`；全库 `Consecutive identical frames` 0）
- **★同一画面重复采样 = 零新增信息**：周期性截图时**连续相同的帧被标为 idle 并从分析批排除**——省的是"送进模型的样本数"，不是"存不存本地"。
- **★排障顺序跟着改**：拍到了却**不生成卡片**时，第一怀疑是**画面一直没变**（"先换一个画面再测"），**不是模型挂了**。→ 判据：**"无产出"要先排除"输入无变化"**，再查下游。
- **提升层**：工具（采样前去重）／模型（"重复样本≠新证据"的直觉）／工作流（排障顺序）。触发词：idle evidence、excluded from analysis、do not enter analysis batches、change the visible screen

## r1274B-1 · 多步流水线塞进一个脚本、脚本经 RPC 调工具：上下文只为最终结果付费（来源：GitHub `NousResearch/hermes-agent`·`README.md`，SHA `0bb5282dcf5b0daa162a5d843782eb39e5da0499`，2026-12-12 r1274B 经 GitHub contents API 实拉；逐串命中 `Write Python scripts that call tools via RPC, collapsing multi-step pipelines into zero-context-cost turns`；全库 `zero-context` 0、`RPC 折叠` 0、`脚本内多步` 0；md 正文 `零上下文` 0）

- **★“零上下文成本”不是省 token，是换计费单位**：原文 `collapsing multi-step pipelines into zero-context-cost turns`——5 次工具调用在对话里要 5 次往返（每次把工具输出重新灌进上下文），写进一个脚本后**只有脚本和最终结果进上下文**。
- **★适用判据看“中间结果要不要人看”**：要人逐步确认、要看中间产物再决定下一步的，留在对话；**中间结果只是搬运用（取→筛→拼→写）的，整条下沉到脚本**。判据一句话：**中间态无人读 → 下沉；中间态要人判 → 留在对话**。
- **★脚本里调工具要 RPC，不要在脚本里再调模型**：`call tools via RPC` 意味着工具契约可以被脚本直接消费；脚本内不要再开“让模型看一眼”的步骤，否则上下文成本又回来了，只是搬到了子进程。
- **★失败面要显式**：脚本化后错误不再自然暴露在对话里——**必须让脚本把每一步的退出码/错误摘要写回最终输出**，否则“零上下文”会变成“零可见性”。
- **与既有条分工**：`wb-max-token-saver` 已有分块读、状态块、输出压缩；本条管**回合粒度（多步压成一回合）与中间态取舍**，重叠约 30%，独有增量 >65%。
- **提升层**：工作流（回合设计）／工具（RPC 调工具）／可复用 Skill（判断式：中间态无人读→下沉）。
- **触发词**：zero-context-cost、RPC 调工具、多步压一回合、中间态无人读、脚本化流水线、错误摘要回传。


## r1276B-1 · 被动开销账单：装进去的每个技能都在每次会话开头收费（Core-10 ≈2,180 tokens，比全量 65 个省 75%）（来源：GitHub `garrytan/gstack`·`README.md`，SHA `12bdc2bb4fc865b0ee49cb368ed095fd77578d16`，2026-12-12 r1276B 经 GitHub contents API 实拉（旧版 SHA `e7aee22106da` 为 r1093B 已采）；逐串命中 `Light footprint` / `Core-10 currently loads ~2,180 tokens of passive frontmatter at session start` / `~2,251 tokens including /gstack-upgrade` / `cutting passive overhead by 75% compared with all 65 shipped top-level skills` / `live CI-checked table in docs/context-bill.md`）
- **先分清两种成本**：激活成本（技能被读进上下文才付）与**被动成本**（每次会话开始就付的 frontmatter）——后者与用不用无关，装了就收。
- **实测口径**：只装 Core-10 十个技能时，会话启动的被动 frontmatter ≈**2,180 tokens**（含升级技能 ≈2,251）；全部 65 个顶层技能时是它的 4 倍（**省 75%**）。这张账由 CI 守护（`docs/context-bill.md`），不是估的。
- **落地**：技能库/插件清单要有一行「被动账单」——`估算 = 技能数 × 单条 frontmatter tokens`；新增技能先问「它值不值每次会话都付这笔钱」；活动技能与常驻技能分开存放，别把全量打包进默认安装。
- **提升层**：工具（上下文账本）/ 工作流（默认安装集分级 Core / opt-in pack）。
- **触发词**：passive overhead、frontmatter 账单、Core-10、2,180、装多有代价、默认安装集。


## r1278C-3 · 「先查索引再读文件」的门禁要有预算：一次拒绝、定向后放行、索引过期即不拦（来源：GitHub `Graphify-Labs/graphify`·`README.md`，SHA `c4ff173c91421d2f38a4cbf859de3cc9a2c4991d`，2026-12-12 r1278C 经 GitHub contents API 实拉；逐串命中 `makes Read and dedicated Grep share one denial per session unless a recent graph query has oriented the agent (default 30 minutes)` / `A graph marked needs_update never triggers a Grep denial.` / `Soft nudges are capped per session (GRAPHIFY_HOOK_NUDGE_CAP, default 5).` / `After a context compaction, a SessionStart hook (matcher compact) resets that budget, the subagents' budgets and the strict denial, since the compacted context no longer holds the earlier nudges.`）
- **索引优先的门禁不能变成「永远拦」**：Read 与专用 Grep 每会话**共享一次**拒绝额度——被拦一次后，要么去查索引，要么走全文读取，不会反复弹同一句。判据：**门禁的目标是改变路径，不是阻断工作**。
- **「定向过就放行」有明确时效**：最近一次索引查询（默认 30 分钟内）算已定向，此后读文件不再被拦；判据：**只有「还没看过地图」才该拦**，看过之后还拦就是纯损耗。
- **索引过期时不拦**：图被标记 `needs_update` 时永不触发拒绝——拿旧索引强迫人绕路，比直接读文件更贵。
- **软提示有配额**：每会话默认封顶 5 次，且**上下文压缩后必须重置**（压缩后的上下文已不持有先前的提示，否则额度早被记满、后面全失效）；子代理的额度单独算。
- **落地**：在自家流程里写同样的三档——无索引 → 提示一次并记录；已定向（近 30 分钟查过）→ 放行；索引过期 → 不拦只标 stale。所有配额在压缩/新会话时重置，并在提示里写明「已定向」与「仍无索引」两种状态的区别。
- **提升层**：工作流（索引优先门禁）/ 工具（会话级额度与时效）/ 可复用 Skill（三档门禁语义）。
- **触发词**：索引优先、一次拒绝、30 分钟定向、needs_update 不拦、nudge cap 5、压缩后重置额度。

## r1282B-1 · 读文档站先取索引再取页：站点给 agent 留检索口（`.well-known/search`）与页内 `agent:` 机读块，正文可 `.md` 追尾（来源：Pipedream `https://pipedream.com/docs/llms.txt` 36,485 字符 + `https://pipedream.com/docs/ai-tooling.md` 4,452 字符；n8n Docs 首页首行；2026-12-13 r1282B 逐站实拉；逐串命中 `Use this search API to find relevant content across this site with keywords or natural-language queries, instead of crawling individual pages` / `endpoint: https://pipedream.com/docs/.well-known/search?q={query}` / `Similar to how a sitemap helps search engines, llms.txt provides a structured index of all the pages in the docs` / `llms-full.txt flattens the entire docs site into a single file` / `Markdown versions of documentation pages are available by appending .md to page URLs`）

- **★文档站的三件套，按成本从低到高用**：① `llms.txt` 结构索引（每行 `- [标题](url.md): 一句话`，Pipedream 36,485 字符覆盖全站）；② 站点检索端点 `/.well-known/search?q={query}`（GET 返回 Markdown）；③ `llms-full.txt`（全站扁平成一个文件，可一次灌）。→ 判据：**先索引再定向，只有要跨页综合才拉全文**；索引本身是"地图"，不是内容。
- **★把"该怎么读我"写进内容里**：Pipedream 每个文档页顶部有 frontmatter 机读块 `agent: instructions / endpoint / method / documentation`，明确写"用本站搜索 API，别逐页爬"。→ 判据：内容侧自述读法，agent 侧就不用猜入口；我们自己的技能库/知识库也该在入口文件里写同一句。
- **★正文单页可 `.md` 追尾**：n8n 首行即 `For the complete documentation index, see llms.txt. Markdown versions of documentation pages are available by appending .md to page URLs`；Pipedream 每页可 `Ctrl+C` 复制为 Markdown、也可从 AI 菜单直送。→ 判据：**抓页优先抓 `.md` 版**，去标签的 HTML 既贵又易丢结构。
- **落地顺序**：查索引 → 命中就取单页 `.md` → 站点有检索端点就改成检索 → 只有"要综合多页"才拉 `llms-full`；顺序反过来就是拿最贵的路径做最轻的事。
- **与既有条分工**：库里已有 llms.txt / llms-full 提法 1,815 处（含 r486 系、r8003 系），本条只补三点独有增量：**检索端点替代爬页、页内 `agent:` 机读块、`.md` 追尾**，重叠约 40%。
- **提升层**：工具（取文路径选择）/ 工作流（索引→检索→单页→全文四级）。触发词：llms.txt 索引、llms-full、`.well-known/search`、`agent:` 块、`.md` 追尾、别逐页爬。
## r1284B-3 · 每个技能每轮都在付上下文税：按"从未调用 × 单位成本"排序关停（来源：Claude Code 官方《Extend Claude with skills》`docs.claude.com/en/docs/claude-code/skills`，400,972 字符，2026-12-13 r1284B 本轮实拉；逐串命中 `Every skill in the skill listing adds to your context on every turn` / `what each of your skills costs and how often it gets used` / `start with the ones that have the highest context cost`；全库 `skill-doctor` 0 命中）

- **★装了就付费，用不用都付**：`Every skill in the skill listing adds to your context on every turn`。→ 判据：**技能库不是越多越好**；先算"每轮固定成本 = 所有技能名单+描述"，再谈能力覆盖。
- **★关停顺序：先看"从未调用"，再看"单位成本最高"**：官方报告同时给**每个技能的成本与调用次数**，并明确 `start with the ones that have the highest context cost`。→ 判据：**按 成本×0 使用 排序清退**；只按数量删会误删高频重技能。
- **★未用的插件与未触发的技能要分开报**：报告同时列"未调用技能"与"近期未用插件"。→ 判据：**技能闲置 ≠ 插件闲置**，两者清理动作不同（关技能 vs 卸插件）。
- **★成本可见才谈治理**：官方提供 `/doctor` 估总量与最大贡献者、`/skill-doctor` 逐项成本与次数。→ 判据：**没有每项成本的清单就没有清理依据**；自建库也要能一键列出"每技能字符数 × 近 N 次调用"。
- **与既有条分工**：本技能既有条管命令输出压缩、工具输出外置与节省率分层；本条补**技能清单本身的常驻成本与清退排序**，重叠约 20%，独有增量 >75%。→ **提升层**：工作流（技能库定期盘点与清退）／可复用 Skill（成本×使用次数台账）。触发词：every turn context cost、skill-doctor、highest context cost first、never invoked、unused plugins。
## r1285B-2 · 技能正文按「模型会不会错」裁剪：没有这条指令它会不会做错，答否则删（来源：agentskills.io `skill-creation/best-practices.md` 15,386 字符，2026-12-13 r1285B 实拉；逐串命中 `Would the agent get this wrong without this instruction?` / `If the answer is no, cut it` / `Skills scoped too narrowly force multiple skills to load` / `a skill that also covers database administration is probably trying to do too much`；全库 `会不会做错` 0 命中）

- **★逐条过裁剪问句**：`Would the agent get this wrong without this instruction?`，答"不会"就删；不确定就测；整件事模型本来就能做好，说明这个技能没价值。→ 判据：**技能不是知识库**，写给模型猜不到的那部分（项目约定、非显然坑、具体 API）。
- **★"解释常识"是纯成本**：PDF 是什么、HTTP 怎么跑、迁移做什么——模型都知道；写了只挤占上下文。→ 判据：**删掉定义式段落**，换成一句"用 pdfplumber，扫描件退 pytesseract"。
- **★技能粒度像函数：要能独立交付一件连贯的事**：切太窄会让一次任务加载多个技能（开销 + 指令冲突），切太宽又难精确激活；查库 + 格式化算一个单元，再包数据库管理就过头。→ 判据：**一个技能一个动词性职责**，跨职责拆开或指向别的技能。
- **★从真实经验长出来，不从通用知识编**：做完一个真实任务后回捞"走通的步骤 / 你纠偏的地方 / 输入输出格式 / 你补的项目背景"；有现成 runbook、review 评论、修复 patch 时用它们合成，比"最佳实践文章"合成强。→ 判据：**没有一次真实执行就还没有技能**。
- **与既有条分工**：本技能既有条目管节省率分层与清单成本；本条管**正文内容取舍判据与粒度**，重叠约 25%，独有增量 >70%。→ **提升层**：工作流（技能瘦身）／可复用 Skill（裁剪四问）。触发词：cut test、would the agent get this wrong、coherent unit、real expertise、token 竞争。

## r1288B-1 · 批量生成的三档节流是参数化的，不是"一次发一批"（来源：Langflow《Batch Run》`docs.langflow.org/batch-run` 5,179 字符，2026-12-13 r1288B 实拉；逐串命中 `Rate-limit responses automatically reduce the batch size` / `batch_size` `Default=5` / `delay_between_batches` / `max_rate_limit_retries` `Default=3` / `If empty, all columns are formatted in TOML` / `model_response` / `A DataFrame with all original columns plus the model's response column`；全库 `Rate-limit responses automatically` 0）

- **★限流要能自动降批，而不是失败退出**：`Rate-limit responses automatically reduce the batch size`——撞到上游限流时这一批自动缩小继续跑。→ 判据：**批量作业的稳态是"自适应降速"**，把限流当致命错误会让整批停在半路，前面跑完的行也难对齐。
- **★三个旋钮要显式设，默认值不是最优**：`batch_size` 默认 **5**、`delay_between_batches` 默认 **0** 秒、`max_rate_limit_retries` 默认 **3**（每请求）。→ 判据：**不设批间延迟 + 不设重试次数 = 靠平台兜底**；免费/低档账户上应把 batch 降到 2–3、延迟 1–2 秒，把"限流重试"留给少数偶发。
- **★输入列名要给，否则整行按 TOML 拼**：`column_name` 为空时 `all columns are formatted in TOML`。→ 判据：**多列数据集不指定列，模型会收到一整段 TOML 而不是那句提示**——结果看似正常实则是格式问题，不是模型问题。
- **★输出是"原列 + 一列响应"，列名可配**：`output_column_name` 默认 `model_response`，产物 `batch_results` 是 `A DataFrame with all original columns plus the model's response column`。→ 判据：**批量结果必须保留原始列**（id/序号/标签），否则回写评测集时无法逐行对齐。
- **与 `r1288A-1` 分工**：那条管**单流程的轻评测机制（三列/串行/回写）**；本条管**批量跑的量控参数（批大小/批间延迟/限流重试/列契约）**，重叠 <25%。→ **提升层**：工具（批量组件参数）／工作流（批量节流配置单）。触发词：Batch Run、batch_size 5、delay_between_batches、max_rate_limit_retries 3、column_name 空走 TOML、model_response 列、batch_results。

## r1289A-2 · 入口闸门：在执行开始"之前"就拒掉请求（来源：docs.n8n.io `changelog/readme.md` §Webhook node: Only Run If（2.28，2026-06-23），85,388 字符，2026-12-13 r1289A 实拉；逐串命中 `rejects requests that don't match a condition before an execution starts` / `Filter out health checks, retries, or irrelevant events at the door` / `fewer no-op executions, less noise in your execution list, and saved execution quota`；全库 `Only run if` 0 / `before an execution starts` 0）

- **★过滤位置决定成本，差在"执行前"三个字**：`Only run if` 的语义是**在执行开始之前**拒掉不满足条件的请求，而不是让流跑起来再在 IF 节点里丢掉。→ 判据：**同一个判断写在哪一层，成本差一个数量级**——执行后过滤已经付了执行配额、执行记录和日志噪音，只有"没发生"的执行才真的便宜。
- **★入口闸要挡的是"不该来的三类"，不是"符合条件的"**：原文点名 health checks、retries、irrelevant events。→ 判据：**入口条件写成排除清单**（把探活、重放、无关事件挡在门外）；写成包含清单会随着上游新增事件类型悄悄放行，而排除清单默认拒绝。
- **★收益是三重的，不只是省钱**：执行数、执行列表信噪比、配额。→ 判据：**no-op 流的真实成本在排障信噪比**——几百条空跑记录会把真正失败的那条埋掉，事后找不到比多花配额更贵。
- **与既有"先判断后动作"分工**：既有条目讲的是**流内分支早退**（IF/Switch 分层）；本条讲**触发器层的准入**（请求还没变成一次执行），重叠 <20%。→ **提升层**：工作流（成本与信噪比）/ 工具（触发器参数）。触发词：Only run if、before an execution starts、health checks、no-op executions、入口排除清单、执行列表信噪比。

## r1290C-3 · 让 Agent 改配置：先取真实枚举值，再只补该改的节点（来源：docs.n8n.io `changelog/readme.md` §MCP server updates（n8n 2.21–2.29 汇总），88,820 字符，2026-12-13 r1290C 重拉；逐串命中 `placeholder IDs` / `only the nodes that need to change` / `credential that wasn't valid for a node`；全库 `placeholder IDs` 0 / `only the nodes that need to change` 0 / `more reliable credential assignment` 0）

- **★动态字段必须取活值，不能拿占位 ID 凑**：`Dynamic fields like Slack channels or Google Sheets tabs now resolve to live values, so nodes are configured with valid selections instead of placeholder IDs`。→ 判据：**"看起来配好了"最贵**——占位 ID 能写进配置、能过校验，只在运行时才炸；写接口要能列真实候选。
- **★更新要打局部补丁，不要整篇重写**：`Workflow updates now change only the nodes that need to change instead of rewriting the whole thing`。→ 判据：**整篇重写会顺手改掉没让改的字段**（格式、顺序、默认值），diff 里淹掉真正的改动；改一处就只提交一处。
- **★凭据分配要校验"对该节点有效"**：修的是 `the server could assign a credential that wasn't valid for a node`。→ 判据：**引用有效性要在写入时校验**（类型、作用域、目标资源），别等到执行时才 401。
- **★可读也要可回滚**：同一批更新支持读工作流设置、浏览版本历史并恢复旧版。→ 判据：**给 Agent 写权限的同时必须给读历史和回滚**，否则一次误改就只能人工重建。
- **★候选多时要"列出来再选"**：`list the credentials on your instance and pick the right one when several could apply, for example among five Gmail credentials`。→ 判据：**同名多份时猜一个是最坏策略**——先列候选（带 ID/归属/时间），再选。
- **与既有条分工**：`wb-max-token-saver` 既有条管**输出精简与增量回传**、`wb-execute-discipline` 管**执行前检查**；本条管**Agent 写接口的三条硬约束：活值枚举、局部补丁、引用有效性校验**，重叠约 25%、独有增量 >70%。→ **提升层**：工具（写接口设计）／工作流（Agent 改配置的读写回滚闭环）。触发词：dynamic fields live values、placeholder IDs、only the nodes that need to change、credential validity、list then choose、version history restore。

## r1301C-2 · 可重启会话边界：把“能接着干”落成五项持久化，重启先读、不靠对话记忆续命（来源：GitHub `addyosmani/agent-skills`·`skills/context-engineering/SKILL.md`，SHA `7c8084e595107679326e5beed531f2cd3a1a8b84`，2026-12-13 r1301C 实拉；全库 `可重启` 16 / `静默困惑` 0 / `上下文洪水` 0）

- **★边界文件只装五样**：①目标与验收 ②已定决策及理由 ③已完成/进行中/被否 ④未决问题 ⑤工件与文件路径。→ 判据：**换一个空会话只读这份文件，能否接着干**；答否则缺项。
- **★重启第一步是读边界，不是回忆**：新会话先读文件再开口；旧对话里的批准**不算**新动作的授权。→ 判据：**授权按动作重新取**，跨会话继承的只有约束与结论。
- **★困惑要显式化，不许静默猜**（confusion management 三档）：缺需求→停下来问；指令冲突→把冲突摆出来让用户选；超出范围→停手说明。→ 判据：**猜着往前做是最贵的错误**——错得越远，回滚越贵。
- **★先砍再护后压**（cut-first / protect / compress-before-drop）：先删无关材料，再标不可丢的（验收、路径、否定结论），最后才压缩表述；顺序颠倒会先丢证据。→ 判据：**压缩前必须有“不可丢清单”**。
- **★上下文洪水有硬阈值**：单任务注入超 ~5,000 行就拆，目标压到 ~2,000 行以内。→ 判据：**按行数先拦，再谈摘要质量**。
- **与 `wb-context-compressor` 分工**：那条管压缩算法与阈值触发；本条管**跨会话重启的持久化契约**，重叠约 30%、独有增量 >60%。→ **提升层**：工作流（重启交接）／工具（文件即状态）。触发词：restartable session、session boundary、confusion management、context flooding、cut first。

## r1302C-1 · 模型可见即入日志：改消息内容只能注册“纯投影”，不得就地改写（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/architecture.md`，SHA `adf116278886784c4fd629f4c4852b73976bd4c7`，2026-12-13 r1302C 实拉；逐串命中 `Model-visible means logged` / `Every model request must be reconstructable from the log` / `pure message projections`；全库 `重建请求` 0、`纯投影` 0）

- **★日志是模型的唯一事实源**：模型看到的每一轮都必须能从会话日志重建（`deriveMessages()` 从日志投影出历史），否则重放、重试、分叉、审计都会看到不同的历史。→ 判据：**改上下文先问“这一步进不进日志”**。
- **★新增“模型可见输入”必须新增事件类型**：不要靠运行时临时拼；拼出来的东西在重放里就没了。→ 判据：**能重放才算持久**。
- **★插件不许就地改消息**：要改已有内容，只能注册**纯消息投影**（同一份日志 + 同一套定义 → 同一结果）；离线读者要显式带上同一套定义。→ 判据：**同一输入两次投影必须一致**，否则日志不再是事实源。
- **与 `mi-memory`“回忆先摘”分工**：那条管记忆回收；本条管**上下文写入的可重建性**，重叠约 25%、独有增量 >70%。→ **提升层**：工作流（会话日志契约）／工具（投影接口）。触发词：model-visible means logged、deriveMessages、pure projection、reconstructable。

## r1308A-3 · 上下文余量按任务敏感度分级：大重构/多文件不许吃进最后 20%，单点编辑可高占用（来源：GitHub `affaan-m/ECC`·`AGENTS.md` 与 `docs/token-optimization.md`，SHA `77775009ddfee07b2068da82bb77e5b136a6616d` / `b6e00520e146ffe7ee9c14c6a9f54a15a30f8833`；逐串命中 `Avoid last 20% of context window for large refactoring and multi-file features` / `Lower-sensitivity tasks (single edits, docs, simple fixes) tolerate higher utilization` / `When NOT to compact: Mid-implementation of related changes / While debugging an active issue / During multi-file refactoring`）
- **★按敏感度定余量，不一刀切**：大重构、多文件改、长链推理——进入最后 20% 之前先把阶段成果落盘/压缩；单点编辑、文档、简单修复——允许用到更高占用。
- **★压缩时机的反向清单**：正在做一处相关的连续性改动、正在排查一个活 bug、正在多文件重构中途——这三种时候别压（压掉线索，回头重查更贵）。
- **判据**：**“快满了再压”是错的**：高敏任务吃到 80% 才动手，压缩本身就得在没余量的状态下做。
- **与既有条分工**：既有条管“先砍再护后压”与常驻成本清退；本条管**何时必须有富余、何时允许高占用**。重叠约 20%。→ **提升层**：工作流（上下文预算分级）／模型（少在缺余量时压缩）。

## r1309C-2 · 多评审 panel 的性价比只能对"同成本基线"算：赢一次 plain read 不等于值得（来源：同上 `garrytan/gstack`·`README.md`，SHA `12bdc2bb…`；逐串命中 `78.9% of planted bugs vs 42.2% for one plain read ... at $1.60 vs $0.66 per run (~2.4x cost)` / `the preregistered primary test compared the panel against two plain reads plus the second-model reviewer (74.4% at $1.61/run)` / `neither model met the no-worse bar and the panel was not shown to beat that substitute either, though swapping saves no money` / `+13.3 points, 95.2% range −2.0 to +28.7, crossing zero` / `41 of the 42 test bugs came from past gstack code reviews`）

- **★多评审确实更检出，但贵 2.4 倍**：panel 78.9% vs 一次普通通读 42.2%（+36.7 点），成本 $1.60 vs $0.66。→ 判据：先算"每多花的一美元买到几个点"，再谈值不值。
- **★对照一旦换成同成本的替代方案，增益就消失**：预注册的主对照是"两次普通通读 + 第二模型评审"（74.4%，$1.61）——与 panel 同价，panel **既没赢过它也没省钱**。→ 判据：**"比最便宜的基线强"是伪胜利**；真正要证明的是"同样的钱，这么花更好"。
- **★区间跨零就不能说赢**：在另一模型上 +13.3 点但 95.2% 区间 −2.0 ～ +28.7，跨零；且第二评审单加只 +14.4（下限 +5.9）在一边显著、另一边不显著。→ 判据：**报增益必须报区间**；跨零的增益只能写成"可能有用"，不能写成"有效"。
- **★自测有三处天然污染，必须自己先说出来**：42 个测试 bug 里 41 个来自自家历史评审（主场偏置）、评审由模型判而非人判、规模只有 30 个真 PR / 90 次。→ 判据：**自己测自己**时，把这三条写在结论同一段里，否则结论只能内部参考。
- **★"没重测"要标注**：`All results above were measured in November 2026, before the Dec 2 Core-10 and lean-preamble default`——默认配置换了、旧数就没再测。→ 判据：**改了默认配置，旧评测数字自动过期**。
- **与既有条分工**：本条管"多评审值不值"的对照与区间口径；`wb-artifact-verification` 管证据有效期与作废；`ei-reliability` r1309A-1 管重跑落在哪一版。重叠约 30%。
- **提升层**：工作流（评测对照与预算）／可复用 Skill（"贵 N 倍换多少点"的算式）。触发词：panel vs plain read、2.4x cost、同成本基线、preregistered primary test、区间跨零、home-field bias、旧数字随默认配置过期。

## r1317C-1 · 提示装配只刷新"运行时事实"一层：已接受的分节与工具定义不重跑（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/subsystems/system-prompt.md`，SHA `403cdbcb9847fc9c121bc241f47a8d8f47372d41`，2026-12-14 r1317C 经 GitHub 工具实拉全文；逐串命中 `PromptContext is the cache-safe counterpart to PromptSection` / `agent-loop logs their complete current snapshot after retained model history only when it changed or compaction removed it` / `Sections, tools, and interpolation variables retain the accepted assembly; their providers and waterfall do not rerun` / `Current suppression removes optional contexts, and missing required registrations are restored in registry order` / `required: true keeps an operational contribution when optional runtime context is suppressed` / `interpolate: false preserves literal text`；全库 `PromptContext` 0 · `cache-safe` 0 · `refreshContext` 0 · `运行时事实层` 0；`前缀缓存` 19 处属既有 r1237B / r1240A / r1259B 的稳定前缀与失效面，本条补"每步只刷哪一层"）

- **★易变事实放"动态上下文"，别塞进系统提示**：`PromptContext` 是 `PromptSection` 的 cache-safe 对应物——每次装配按 order 拼接，但**只在"变了或被压缩移除"时才把完整快照写进历史**；系统提示分节则保持字节稳定。→ 判据：**把每步都变的事实写进系统提示 = 每步都付一次前缀重建**。
- **★刷新只刷运行时事实层**：`refreshContext` 只重取运行时上下文 provider 的当前文本；**分节、工具定义、插值变量一律保留上一次已接受的装配**，它们的 provider 与 waterfall 不再跑。→ 判据：**一步重装整份提示 = 把"稳定"换成"每次都新"**。
- **★可选上下文可整体压制，必需的要按注册顺序补回**：`suppressRuntimeContext()` 只压可选项（多个压制器各自可撤），`required: true` 的操作性上下文仍保留；缺失的必需注册按注册顺序恢复。→ 判据：**压制一开把操作必需项也干掉 = 省了 token 丢了能力**。
- **★字面文本要关插值**：`interpolate: false` 保原文（例如形如变量的目录名）；否则路径里的 `{{...}}` 会被误当变量替换。
- **分工**：r1259B-2 / r1240A-1 管"稳定前缀 vs 易变后缀、哪些动作破缓存"；本条管**每步装配时只允许刷新哪一层**，重叠约 50%，独有增量约 50%（分层刷新白名单 + 快照仅在变更时落历史）。→ **提升层**：工具（装配层白名单）／工作流（提示改动先问"这层要不要每步重算"）／可复用 Skill（三问：这事实每步都变吗、它进的是分节还是上下文、刷新会不会带全量重跑）。触发词：cache-safe counterpart、runtime context snapshot、providers do not rerun、required context、interpolate false。

## r1319B-1 · 溢出落盘是降级不是失败：保头保尾、存不下就退回内联、别把成功调用变成错误（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/subsystems/spill.md`，SHA `5a6eb91c8dc3932ab56bd7afc4a4cc60b509180d`，2026-12-14 r1319B 经 GitHub 工具实拉全文；逐串命中 `replaces an over-maxInlineTokens text/image result with ordered head/tail content and a spill address` / `best-effort: a save failure keeps the original inline result rather than turning a successful call into an isError` / `The seam owns storage only: no retention policy, no tool-result replacement, no retrieval/search API`；全库 `落盘` 0 · `best-effort` 0 · `isError` 0 · `头尾` 0）

- **★超限替换成“有序头尾 + 地址”，不是砍中间了事**：超过 `maxInlineTokens` 的文本/图片结果换成按顺序保留的头段与尾段，同时附上落盘地址；正文中间被省掉但两头在场的推理链不断。→ 判据：**只留开头不带地址 = 上下文省了，信息永久丢了**。
- **★存不下就退回内联，绝不报错**：保存失败（权限、磁盘满、后端不可用）时**保留原内联结果**；把一次成功的工具调用改成 `isError`，是拿可用性换成本，亏本买卖。→ 判据：**为了省 token 让调用失败 = 优化变成了故障源**。
- **★存储只管存**：这一层不做保留策略、不做结果替换、不做检索 API；替换与否归消费方决策。→ 判据：**存储层顺手删旧件 = 别人还在引用的地址被清掉**。
- **★两套口径分开记**：预算按 token（`maxInlineTokens`），账按字节（落盘返回精确字节数）；别拿字节当预算、也别拿 token 当存储量。→ 判据：**口径混用 = 该落的没落、该留的被落**。
- **分工**：本技能既有节管节省率与装配刷新；`wb-tool-governance` r1319A-3 管就地裁剪；本条管**超限外置**，重叠约 20%。→ **提升层**：工具（落盘降级分支）／工作流（大输出先截后存）／可复用 Skill（三问：超没超、存不下退回了吗、地址带了吗）。触发词：spill policy、ordered head/tail、best-effort save、inline fallback、storage-only seam。

## r1319C-2 · 状态条投影不是定价：三个字段来自三个时刻，只作展示、不作门控或计费（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/subsystems/token-meter.md`，SHA `1aa56a8d2412ee44f1c2cd30123ec0693d54bc7d`，2026-12-14 r1319C 经 GitHub 工具实拉全文；逐串命中 `deliberately NOT one atomic request observation: each is a last-wins record of a different moment` / `Switching models can therefore pair a fresh capacity with the previous route's pressure until the next request reports usage` / `the value is a user-facing reference, not a billing or gating input` / `Response output is excluded, so this does not grow as the current turn streams` / `compaction reports no usage of its own`；全库 `投影` 0 · `projectedTokens` 0 · `last-wins` 0 · `原子观测` 0 · `门控` 0）

- **★三个字段是三次采样，不是一次观测**：压力、预测、窗口各是不同时刻的 last-wins 记录；切模型时**新的容量会与旧路由的压力配在一起**，直到下一次请求上报用量。→ 判据：**拿它当计费依据或压缩阈值 = 用一个根本不存在的观测下判断**。
- **★压力值不含输出，流式期间不会涨**：`pressureTokens` 是上次报的 prompt 大小（未缓存输入 + 缓存读 + 缓存写），排除响应输出；一边生成一边看它不动是正常的。→ 判据：**流式中数字不动就判定“没在花钱” = 看错了字段**。
- **★压缩会让压力值失真，所以要看预测值**：压缩自身不产生 usage，单看 `pressureTokens` 压完不动；`projectedTokens` 只估“自那次采样以来面的增减”，所以遮蔽一段能立刻反映。→ 判据：**只看压力值 = 压缩生效了却以为没生效**。
- **★要定价就调真正的测量接口**：投影只做展示，请求定价走 `measure()`；两套数字不许混着汇报。→ 判据：**投影当预算、测量当实账 = 同一份报告两个口径**。
- **分工**：r1318C-3 是字段分解口径；本条管**展示值与定价值的边界**，重叠约 20%；与 B-1 溢出落盘分工：那边管超限处置，这边管“看到多少”的置信度。→ **提升层**：工具（展示取投影、决策取测量）／工作流（压完看预测值）／可复用 Skill（两问：这是采样还是观测、这是展示还是定价）。触发词：last-wins projection、not atomic、billing not gating、output excluded、compaction no usage。

## r1345B-1 · 保护缓存前缀的政策层：改提示状态的命令默认延后到下一会话，压缩是唯一许可的中途变更（来源：GitHub `NousResearch/hermes-agent`·`AGENTS.md`，SHA `39b574ffeaec19424d348a73d7ec6d9d9a4509e5`，2026-12-15 r1345B 经 GitHub MCP 实拉全文；逐串命中 `Per-conversation prompt caching is sacred` / `Mutating past context, swapping toolsets, reloading memories or rebuilding the system prompt mid-conversation breaks the cached prefix and multiplies the user's cost; the ONE exception is context compression` / `Slash commands that change system-prompt state defer to the next session, with an opt-in --now (/skills install --now)` / `Every model tool is sent on every API call, so the bar for a new core tool is high` / `A change to the stock system prompt or tools[] fails tests/ci/test_prompt_surface.py until scripts/ci/prompt_surface.py render is committed with it`）
- **★机制层之外还有政策层**：r1240A-1 已列"什么会打散前缀"，本条补"允许谁去打散"——默认不允许；压缩是**唯一被许可**的中途变更（它本来整段重建，用成本换空间），其余一律不动。
- **★把"延后"写进命令语义，而不是写进说明**：凡会改系统提示状态的命令（装技能、换工具集、重载记忆），默认**下个会话生效**；要立刻生效必须显式传 `--now`。判据：用户敲完命令发现"这轮没变"是设计，不是 bug；反过来"随手改即时生效"才是把成本偷偷转给用户。
- **★每个工具都在每次请求里收费 ⇒ 新核心工具门槛要高**：能用"命令 + 技能"或"由能力探测门控的工具"解决的，不进常驻工具面（接 footprint 阶梯 r1345B-2）。
- **★改常驻提示或工具清单就要交可 diff 的渲染快照并走审批**：没有快照的提示改动无法评审，只能事后在账单里发现。
- **★提升层**：工作流（会话级变更策略）+ 工具（命令默认值与快照门禁）。触发词：cache prefix sacred、defer to next session、--now、prompt_surface snapshot。

## r1354C-5 · 压缩要绑"结果来源面"，不要全局一刀切：同一次运行里有的工具结果能压、有的必须原样保留

- **★压缩范围是按"来源面"声明的**：tokenjuice 这类 reducer 只压缩 OpenClaw 自己产出的 exec/bash 结果——覆盖嵌入式运行与 Codex app-server harness 下的动态工具；**原生 codex-rs 返回给模型的 shell 结果保持原样不改**（`Compaction scope` / `Native codex-rs shell results returned to the model stay unchanged`）。→ 判据：**同一个"shell 输出"在两条路径上的可压缩性不同**；接手别人的流程先确认结果是谁产出的。
- **★压缩插件挂在中间件契约上，不是改全局配置**：其接入点是 `agentToolResultMiddleware` 契约（`Contracts: agentToolResultMiddleware`）。→ 判据：**"在哪一层改"决定影响面**；中间件只作用于经过它的结果，比全局开关安全。
- **★推论（本技能落地口径）**：凡"要做结果压缩"，先列三行——来源面（谁产出）/ 契约点（在哪拦）/ 例外（哪些结果必须保留原文，如需要逐字引用的检索结果、需要复现的报错全文）。→ 判据：**例外先写，再开压缩**，否则复现链先被自己压断。
- **分工 + 提升层**：与 r1183C-2（soft-trim/hard-clear）、r1259B-1（出站投影省略标记）都不同——那两条管"怎么压"，本条管**压哪些来源面、以及例外白名单**（重叠约 30%）。**提升层：工具（中间件接入点）／工作流（例外清单先行）／可复用 Skill（压缩范围三行表）**。触发词：tokenjuice、agentToolResultMiddleware、compaction scope、codex-rs 原样保留、例外清单。
