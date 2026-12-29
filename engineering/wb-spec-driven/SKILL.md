---
name: wb-spec-driven
description: 对 3 步以上实现或跨会话改造先立规约（constitution + spec 含验收与范围外），澄清缺口后再执行交付。适用：复杂编码/重构/多步工程任务。不适用：1-2 步简单修改（直接做）或纯头脑风暴追问（转 grill-me）。
version: 1.178.4
agent_created: true
module: EI
modules: EI,TI
---
# wb-spec-driven（多步实现：先立规约，再动手）
来源：deeplearning.ai The Batch issue-369 Spec-Driven Development（JetBrains / Paul Everitt）+ short-course《Spec-Driven Development with Coding Agents》+ Andrew Ng《AI Engineering skills map — Using Coding Agents》；合并已删 skill `task-implement` 的独有价值。方法论与 GitHub `obra/superpowers`（28.6 万星开发方法论：先问清需求、再拆计划、测试先行，本周热榜第 5 名，2026-09-13 核对）逐条对照一致，本技能即其等价实现，无需另装。

**核心判断：多步任务失败的根因很少是"不会写"，是"没先说清做什么算做完"。** 规约不是文档负担，是把验收标准提前到动手之前。

## 触发词（全量）
frontmatter description 放不下的尾部触发词在此完整保留（含 description 仍在列的条目），零删减。

长任务、按计划执行、自己跑完、交付给我、实现方案、重构、改造、批量修改、跨会话任务、交接、handoff、接手、新会话继续、陌生代码、先看全局、设计一页纸、可点地图、决策控件、不预选、先锁后计划、页面长胖、spec、验收标准、需求不明确、先澄清、防静默跳过、设计防呆、防错、执行前评审、评审计划、失败封闭、执行简报、失败处置、回滚还是提交、跳过还是重试、任务准入、交给 AI 多少自主权、实习生判据、错误代价、敏感数据、预算校验、中途提权、无人值守、人工关卡、HITL、不可逆操作、人在环中、可以拒绝、范围治理、静默缩水、分解不缩水、架构不变量、约束漂移、规划包络不等于 SLA、路线图别说成已交付、任务要自包含、委派失败、响应对不上号、并发等待、派活还是提问、谁能派活、委派死循环、问太多、角色重叠、验收写 golden 还是 rubric、一次通过算改进吗、评审带宽、diff 按逻辑分组、发现要分置信度、状态先声明后使用、运行期不许新建键、状态 schema、单次执行状态、随机键、默认不可复用、键的确定性、模板键、键函数被静默忽略、多来源谁生效、模糊度闸门、欠规格请求、提问的锅还是模型的锅、进生产前 triage、分流澄清还是升级模型、只打分不分流、状态容器、执行上下文、1MB 上限、序列化开销、大产物留引用、子执行隔离、可独立重跑、上层配置语义、继承还是触发、静态动态语义不同、管线级不跑、被忽略的参数、声明位置决定语义、该不该问、重要假设、多解并存、静默假设、问的成本、轮数平方、澄清策略、平均轮数、累计惩罚、先查再问、并发汇聚释放下界、barrier 无 PENDING 即释放、策略只许提前不许推后、stillRunning/timedOut/notDispatched 分账、signalsTruncated 明示、恢复形状八字段、apparent success masks misinterpretation、independent reviewer、structured wiki、元反思进化、搜索前沿停滞、检索整个进化史、先探活系统再提变异、孤立失败不揭示隐藏交互

## 一、先立规约（动手前，缺一不可）（原文已下沉 wb-spec-driven/references/knowledge-base.md §r349C 下沉）
## 二、执行节奏
```
计划一步 → 实现 → 检查 → 修正 → 计划下一步
```
不要一次规划全部再盲跑。每完成一个有意义的一步：
1. 对照 spec 判断是否朝目标前进
2. 追加一行进度到 `progress.md`（时间戳 + 一句话）
3. 根据新学到的信息调整下一步

### 自己做 vs 委派子 agent
- **自己做**：改动小、需要你已建立的完整上下文、委派比直接做更慢
- **委派**：工作自包含可一句话说清、需要干净上下文、多个独立块可并行、探索性调研
- 委派必须给三件套：明确目标（不是"帮我弄 X"，是"改 Y 达成 Z"）+ 相关上下文（读哪些文件、受什么约束）+ 要返回什么（高价值结论，不是倾倒全部）

### 复杂流程用 SOP 链式分解（artifact handoff），别压给一个 agent
来源：AWS Strands「Agent SOPs」官方博客（strandsagents.com/blog/introducing-strands-agent-sops，2026-09-22 r136 首读）。
把一整个开发周期塞给一个 agent 会让它 Lost focus、偏离预期行为。改用**聚焦 SOP 链**：每个 SOP 只做一件事，把发现浓缩成「聚焦产物」，作为下一步的精简输入。
- 例：codebase-summary（出文档）→ pdd（出规格）→ code-task-generator（出任务清单）→ code-assist（按已知架构/需求实现）。链路靠**工件交接**：上一步产物=下一步输入。
- 收益：**消除重复劳动**（不重复分析同一代码库/收集同一信息）+ **规模远超单体**（能自动化到单体难撑的量级）+ 每个组件可独立构建测试再串起来。
- 与 §4「委派子 agent」互补：委派是「同一目标给干净上下文」，SOP 链是「把目标切成有序切片、靠产物衔接」。跨 agent 编排时两者可叠加——每个 SOP 片交给一个子 agent，靠产物文件传递状态。

### 有测试框架时：红-绿-重构
来源：mattpocock/skills 的 `tdd` 技能。
项目已有测试框架 → **先写会失败的测试（红）→ 写最小实现让它通过（绿）→ 再重构（保持绿）**，一次只推进一个功能点或一个垂直切片的修复。测试先失败过，才证明它真的在测东西。
项目没有测试框架 → **不为此新建一套**（违反 wb-ponytail），改用第三节的独立验证 + 一次性的断言检查。

## 二·四、驱动循环：下一步做什么，不只实现 spec
来源：The Batch issue-370（2026-09-11，Andrew Ng《shaping the build》）。
**"把 spec 里的条目做完"是下限，不是交付。** 每轮循环结束时我要回答的是"下一步做什么才能推进项目"，而不是"spec 还剩几条没做"。

- **小批量频繁交付**：宁可多次交付小块可用成果，也不憋一个大的 —— 速度来自循环次数，不来自单次规模
- **下一小步的形态要显式选**：跑原型（验技术概念或用户需求）／MVP（拿给用户看价值）／加功能／投企业级（稳定性、规模）。选错形态比写错代码更贵
- **决策纳入六要素**：产品愿景、项目阶段、技术可行性、关键风险、投入、预算——权衡时至少说出影响决策的那两项
- **区分"该问人"与"该做实验"**：要用户偏好/优先级 → 问人；要技术事实（某方案可行不可行、性能够不够）→ 跑最小实验拿数据，别问人
- **成熟项目先定指标再管理**：没有度量就没法判断改进，先定义关键指标，再围绕它推进
- **没有 spec 就自己起草 spec**（走第一节），而不是"没人给需求就等着"

**衡量标准是创造的价值，不是任务完成数**：收尾自问"这解决了谁的什么问题"；若答案只是"清单打勾了"，说明该停下来重新对齐目标。

## 二·五、陌生代码：先上浮抽象层，再动手（全文见 references/knowledge-base.md）
## 三、验证：必须独立（全文见 references/knowledge-base.md）
## 三点五、组件级评估（agent / 生成型任务专用）（全文见 references/knowledge-base.md）
## 三点六、三层循环 · （全文已下沉 references/knowledge-base.md 同名小节，r1445B 正文预算下沉）
## 三·七、决策纪律：对抗性复核 + 成本加权检查（全文见 references/knowledge-base.md）
## 三·八、反空洞守卫：检查到零项 = 检查失败（全文见 references/knowledge-base.md）
## 三·九、设计防呆（poka-yoke）：让错误在结构上无法存活（全文见 references/knowledge-base.md）
## 三·十、执行前评审：三镜头 + 交叉核对 + 失败封闭（全文见 references/knowledge-base.md）
## 四、中途重新对齐（发现矛盾就停）（全文见 references/knowledge-base.md）
## 五、边界自限（软约束，靠自律）（全文见 references/knowledge-base.md）
## 六、交付（全文见 references/knowledge-base.md）
## 六·五、跨会话交接文档（全文见 references/knowledge-base.md）
## 反模式（全文见 references/knowledge-base.md）
## 与相邻技能的分工（全文见 references/knowledge-base.md）
## r1207A-2 · 实现不是终点：implement→converge 循环到机器可读（全文见 references/knowledge-base.md）
## 按需阅读（渐进披露，不要常驻加载）（全文见 references/knowledge-base.md）
## r9043 下沉条目（原文已下沉 references/knowledge-base.md §r9043）
## r9042 下沉条目（原文已下沉 references/knowledge-base.md §r9042）
## 数据/契约迁移必须自带三字段声明（breaking / release / down()），CI 只闸「声明在场」不闸语义；breaking=true 是 down() 的显式豁免位（来源：www.activepieces.com/docs/handbook/engineering/playbooks/database-migration.md 4,932B，2026-09-30 r322B 独立实拉；细则见 references/knowledge-base.md §r322B）
## r9041 下沉条目（原文已下沉 references/knowledge-base.md §r9041）
## r9040 下沉条目（原文已下沉 references/knowledge-base.md §r9040）
## r9039 下沉条目（原文已下沉 references/knowledge-base.md §r9039）
## r9038 下沉条目（原文已下沉 references/knowledge-base.md §r9038）
## r9037 下沉条目（原文已下沉 references/knowledge-base.md §r9037）
## r9036 下沉条目（原文已下沉 references/knowledge-base.md §r9036）
## r9035 下沉条目（原文已下沉 references/knowledge-base.md §r9035）
## r9034 下沉条目（原文已下沉 references/knowledge-base.md §r9034）
## r9033 下沉条目（原文已下沉 references/knowledge-base.md §r9033）
## r9032 下沉条目（原文已下沉 references/knowledge-base.md §r9032）
## r561C 下沉条目：**架构文档失修的解法是 Architecture as Code + 常驻 agent 起草 + 强制人工评审门**——可版本化只解决「能不能 diff」，不解决「谁来写」；agent 须从受版本控制的 C4 模型 + 类型化元素目录 + 插桩模板起草，每份草稿必经人审才被接受；评估要双轨（rubric 打分含 13 组源码重新生成配对 + 任务锚定实践者访谈）（全文见 references/knowledge-base.md，来源 arxiv 2610.13647 A-SAW）。触发词：A-SAW、Architecture as Code 仍需维护、C4 模型驱动起草、强制人工评审门、源码重新生成配对、双轨评估。
## r562B 下沉条目：委托给 agent 的迭代必须由**确定性规则**决定每轮是否继续，判定层（校验/比对/状态授予/变更分类）**零模型调用**，"verified"只能由已记录的测试证据挣得；委托程度用 draft gate / 破坏性变更委托 / run mode 三个正交开关表达而非单一自动化滑块；核心主张——**一次自主运行的价值只等于其背后确定性内核的价值**（全文见 references/knowledge-base.md，2026-10-14 r562B，来源 arXiv 2610.11725）。触发词：spec-code divergence、确定性内核、每轮确定性裁决、三开关十八形态、自主度上限。 · **r564B 下沉条目：改进机制不能只看搜索前沿的失败**——「选前沿候选 → 只看它的失败 → 一次 pass 变异」在生产系统上会停滞，因为**孤立失败不揭示复杂隐藏的交互**；元反思 = 选择性检索**整个进化史**的证据 + **先探活系统（probe the live system）再验证、再提出变异**（顺序是取证→验证→提案），消融须在 matched conditions 下逐组件做（全文见 references/knowledge-base.md，2026-10-14 r564B，来源 arXiv 2610.12794）。触发词：元反思进化、检索整个进化史、先探活系统、matched ablations。
## r565A 下沉条目：**清理/收尾路径的失败标志必须来自真实结果**——UpdateFlow 收尾一律硬编码 `unrecoverable=true`，良性收尾被记成错误、`success=false` 的收尾反而跳过重试并照走 `continue_on_error`；规格里要区分三类收尾（成功 / 良性包装 / 真失败），并规定每类对应的重试与继续策略，验收断言「良性收尾不进错误计数、真失败仍可重试」。触发词：收尾硬编码不可恢复、良性收尾被记错误、success=false 跳过重试、continue_on_error、收尾三态分类。
## r565B 下沉条目：**工具使用链要有「责任感知」的信用分配**——Of Errors and Echoes 指出工具调用失败的责任要按贡献分配而非按最后一次报错归属；规格层要求每条错误回执携带「谁引入了这个状态」（模型选错参数 / 工具返回错 / 环境变更三来源分账），验收断言「修掉上游引入者后同类失败消失」，否则修下游只是把责任搬走。触发词：责任感知信用分配、错误回执携带引入者、修复要命中引入点、修下游只是搬责任。
## r9031 下沉条目（原文已下沉 references/knowledge-base.md §r9031）
## r692B 下沉条目（1 点，KB-only：验收标准三种失效形态与证伪观察命名法）（原文在 references/knowledge-base.md）
## r693A 下沉条目（1 点，KB-only）（原文在 references/knowledge-base.md）
## r693B 下沉条目（1 点，KB-only）（原文在 references/knowledge-base.md）
## r703C 下沉条目（1 点，KB-only：验收标准两档深度（Quick Capture 3–7 条 / Full Brief 用于安全·数据·迁移·外部 API·合规）+ 每条六要素含"禁止的副作用"+ 禁无证据形容词 + 修订标 [revised] 且只重呈现变更项）（原文在 references/knowledge-base.md）
## r707B 下沉条目（1 点，KB-only：loop→workflow 规格＝按"可预测·高频·判断点少"选 loop，四词汇（trigger/checkpoint/push right/brief）按需用不当清单，事件触发优于排期，checkpoint 尽量后推让人只被问一次且材料齐备）（原文在 references/knowledge-base.md）
## r707C 下沉条目（1 点，KB-only：计划写作＝读者假设写死（会写惯用代码、只差你定过的决定）·先定文件结构与职责锁定分解·每任务写死文件名/签名/规格取值/证明测试·bite-sized+频繁提交·多子系统先拆成各自独立的计划）（原文在 references/knowledge-base.md）
## r711C 下沉条目（1 点，KB-only：目标书六件＝调研先于提问+执行型/探索型分型+三分领导的话+法与情报分家+防五种死法+暗卷+4000 字符上限）（原文在 references/knowledge-base.md）
## r714B 下沉条目（1 点，KB-only：计划即验证对＝每步一条可跑 verify + 台账默认 failing 只有退出 0 才翻 passing + 改行为四标签带 Before/After）（原文在 references/knowledge-base.md）
## r9030 下沉条目（原文已下沉 references/knowledge-base.md §r9030）
## r9029 下沉条目（原文已下沉 references/knowledge-base.md §r9029）
## r9028 下沉条目（原文已下沉 references/knowledge-base.md §r9028）
## r9027 下沉条目（原文已下沉 references/knowledge-base.md §r9027）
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
## r1137B · 一句话需求先扩成可验收 brief（八格）· riskiest first · the moment 当验收锚（来源：100x-engineer-skill 2026-12-06 实拉）（全文见 references/knowledge-base.md）
## r1148B · 计划的任务右尺寸（可独立测试且值得一个评审门；配置/脚手架/文档折进交付物）与步骤粒度（一动作一可检查结果）；计划=实施者无法独自决定的那部分决定，比代码长即转录（来源：obra/superpowers《writing-plans》2026-12-07 实拉）（全文见 references/knowledge-base.md）
## r1148B · spec 只归纳不访谈：六段模板（Problem/Solution/长编号 User Stories/Implementation Decisions/Testing Decisions/Out of Scope）+ 最高缝且缝越少越好（理想 1 个）+ 不写文件路径与代码，除非片段本身就是决策（来源：mattpocock/skills `to-spec` 2026-12-07 实拉）（全文见 references/knowledge-base.md）
## r1181B-1 · 模糊度不是一个形容词：加权清晰度公式 + ≤0.2 硬闸门 + 显式（全文见 references/knowledge-base.md）
## r1181B-2 · 评审按成本三段升级，收敛用本体相似度与病理模式判定（全文见 references/knowledge-base.md）
## r1243A-3 · 原型是"回答一个问题的丢弃代码"：先选问题分支，收尾把结论折进正式代码（全文已下沉 KB，见 `references/knowledge-base.md` 同名小节）

## r1244B-1 · （全文已下沉至 references/knowledge-base.md 同名小节，r1479B）

## 下沉批次（r1249C-1 · 长程目标书的目标七问 + 第零问：先自测海图，再写"哪条路 … 共 6 节，KB-only）（全文见 references/knowledge-base.md）

## r1301C-1 · 意图提取按“先猜后问、一次一问、确认即停”：把模糊请求压成六字段可签字复述（全文见 references/knowledge-base.md）
## r1313A-1 · 设计类规约先把形容词换成数字：SPEC 九段模板 + 形容词→数字映射（全文见 references/knowledge-base.md）
## r1396B-2 · 草稿/最新版/历史版三段：恢复版本是整篇替换草稿，头尾两版删不掉（全文见 `references/r1396B-2_版本控制边界.md`，本行仅留路由）
## r1438A-4 · 已下沉 `references/knowledge-base.md` 同名小节（2026-12-19 r1441 批，为新增小节腾位）
## r1439B-1 · （全文已下沉 references/knowledge-base.md 同名小节，r1451B 正文预算下沉）

## r1441C-1 · （全文已下沉 references/knowledge-base.md 同名小节，r1451B 正文预算下沉）

## r1445B-3 · 给 agent 的资产要"不执行就能读懂"：类/端口/单位全类型化（全文见 references/knowledge-base.md）
## r1446B-3 · 需求要带"允许多大波动"，超标时沿关系链追到源、算最小修正量（全文见 references/knowledge-base.md）
## r1451B-1 · "允许我假设什么"要写成机器可检的前提谓词：假设留给 agent 自己拍（全文见 references/knowledge-base.md）
## r1470C-3 · 用解读分歧定位澄清点（全文见 references/knowledge-base.md）
## r1479B-3 · 让模型只当"不可信解析器"：只准它输出结构化意图（全文见 references/knowledge-base.md）
## r1480C-1 · agent 交接要同时量"改得多不多"和"改得要紧不要紧（全文见 references/knowledge-base.md）
## r1513A-3 · 多步任务先发一条「内联计划」并默认继续；缺需求要停下问，不许自己发明（全文见 references/knowledge-base.md）
## r1613B-2 · 接口契约库存身份三元组：operation_id 随 artifact 变、operation_key 跨修订、declared_id 可重复；共享 Path Item 不可按 source_pointer 去重（全文见 `references/knowledge-base.md` §r1613B-2；提升层：工具／工作流）
