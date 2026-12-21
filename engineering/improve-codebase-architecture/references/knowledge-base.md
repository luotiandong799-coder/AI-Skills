# improve-codebase-architecture 知识库

> r1217B-2 / r1217B-3 两节原文留档；正文只保留常驻操作手册。

## r1217B-2 · 校验只在边界收口：边界外解析成领域类型，边界内信任类型；传输/框架类型不得出现在公共接口（来源：GitHub `backnotprop/pstack`·`skills/principle-boundary-discipline/SKILL.md`（SHA `95b2209ce7d15ddbca7c2bf6ef3626ffdc8d595e`），2026-12-10 r1217B 本轮实拉；逐串命中 `Concentrate guards at system boundaries` / `Inside, trust the types: no re-validation and no redundant nil checks` / `Parse raw data into domain types at the boundary` / `keep transport and framework types out of the public surface` / `Business logic lives in pure functions with no framework dependencies` / `The shell that calls them is thin` / `Is this data crossing a boundary right now? If not, the validation is redundant` / `Can this be a pure function the shell just calls? If yes, extract it`）

- **边界才校验**：CLI/配置/外部 API/网络做验证、类型收窄与错误处理；内部信任类型，不重复校验、不做冗余 nil 检查。判据：这份数据此刻是否正在跨边界？
- **边界解析成领域类型**：raw 在边界转成 Order 等领域对象；公共签名出现 Request/Response/Row/框架句柄＝边界没收干净。
- **纯函数 + 薄壳**：业务规则放无框架依赖的纯函数，shell 只做取参→调用→回写；能抽成纯函数就抽。
- **提升层**：可复用 Skill / 工作流。触发词：boundary discipline、validate at boundary、trust internal types、parse into domain types、transport types out、pure functions、thin shell。

## r1217B-3 · 先定数据形状再写逻辑：核心类型早定、按主路径选结构、共享状态先问“另一个 actor 改它会怎样”（来源：同上 `skills/principle-foundational-thinking/SKILL.md`（SHA `4571b23e34a5037d44c152d966e37650450c9724`），2026-12-10 r1217B 本轮实拉；逐串命中 `Get the data shape right before writing logic` / `Define core types early, trace every access pattern` / `choose structures that match the dominant paths` / `DRY the structure, not every line` / `Before sharing state between actors, ask what happens if another actor modifies it concurrently` / `If the answer is not "nothing", isolate` / `Scaffold first` / `after removing dead code` / `Keep commits small and single-purpose`）

- **数据形状先行**：先定核心类型、走遍每种访问模式、按主路径选结构；结构对了实现会变显然。
- **DRY 结构不 DRY 每行**：只长得像但变化原因不同的东西不合并。
- **共享状态先做并发反问**：另一个 actor 并发改它会怎样？答案不是"什么都不会"就隔离；最后写入者赢＝没隔离。
- **脚手架先行但先删死代码**：CI/测试/共享类型先落地；提交小而单一目的，功能改动不混进脚手架。
- **提升层**：工作流 / 可复用 Skill。触发词：data shape before logic、core types early、dominant paths、DRY the structure、concurrent modification、isolate、scaffold first、remove dead code。
## r1218A-2 · 内部 API 换代要在同一波里迁完调用方并删旧接口：留下兼容层就是把迁移变成永久债（来源：GitHub `backnotprop/pstack`·`skills/principle-migrate-callers-then-delete-legacy-apis/SKILL.md`（SHA `57ddd7b27d06ba4ee9e2d3811880476a18b88df6`），2026-12-10 r1218A 本轮实拉；逐串命中 `Migrate callers and delete the old API in the same wave instead of preserving compatibility layers` / `Update tests to assert the new contract, and delete tests that only protect pre-refactor implementation details` / `No external users depend on backward compatibility` / `The project can absorb coordinated breaking changes` / `The new API is part of a simplification or refactor initiative`）

- **同波三步**：新接口落地 → 全部调用方迁完 → 旧接口删除；完成定义是旧入口不存在。
- **测试换代**：断言新契约；只保护重构前实现细节的测试删除。
- **三条前提**：无外部向后兼容用户；能承受协调破坏；属于简化/重构。缺一改用弃用窗口。
- **先查仓库外调用**：外部有调用方→新接口+弃用期+遥测零调用+再删。
- **分工**：平台迁移（r1215C）与数据库 expand-contract 各管一面，本条管内部代码 API 同波换代。
- **提升层**：工作流 / 可复用 Skill。
## r1218B-2 · 写代码前先画两个形状，用“状态单一所有者 / 任务一条路径 / 调用方知道最少”选一个（来源：GitHub `backnotprop/pstack`·`skills/architect/SKILL.md`（SHA `0c1a1338ff46497bf9086abab9dd9c44d244cd66`），2026-12-10 r1218B 本轮实拉；逐串命中 `trace every system the change touches` / `sketch two different shapes for it (types, signatures, module boundaries)` / `each piece of state has one owner` / `each task has one way to do it` / `callers need to know least` / `Redesign instead of patching if workarounds repeat`）

- **★非平凡改动先追系统接触面，再画形状**：把这次改动会碰到的每个系统都追一遍，然后用类型、签名、模块边界画出**两个不同形状**——不是一段散文方案，而是能看出状态放哪、调用怎么走、边界切在哪的具体草图。→ 判据：**直接开写会把错误形状锁进代码**；先画两个，才有比较对象。
- **★三个选形判据按顺序过**：① 每块状态只有一个所有者；② 每件事只有一种做法；③ 调用方需要知道的最少。→ 判据：**三条同时满足才选**；只满足“代码少”或“看起来简单”的形状不算。单一所有者防双写与漂移，一条路径防同类逻辑分叉，最少知识防抽象泄漏。
- **★workaround 重复出现就是重画信号**：同一个绕法出现第二次，不要再打补丁，回到形状层重画。→ 判据：**补丁数量是形状错误的计数器**；每次绕过都在给错误结构付利息。
- **★大而争议的设计不要一个人画**：改用并列方案评审（arena 类方法），让多个形状正面对撞后再选。→ 判据：**争议大说明约束没被摆全**；单人草图容易只优化自己熟悉的那一维。
- **与既有条目的分工**：`improve-codebase-architecture` 的 r1069C 管“先出候选报告、选中后再谈接口”；r1218A-2 管“新接口落地后同波迁调用方并删旧接口”；本条管**动手前用两个形状和三条判据做选形**，重叠约 25%，独有增量 >75%。→ **提升层**：工作流（写前设计动作）/ 可复用 Skill（选形检查单）。触发词：architect this、sketch two shapes、one owner、one way、callers know least、workarounds repeat、design before code。

## r1218B-3 · 新需求不是补丁：按“它一开始就存在”重画，再一次交付（来源：GitHub `backnotprop/pstack`·`skills/principle-redesign-from-first-principles/SKILL.md`（SHA `5ca5246cbb0fa08884ce17b0d22c117ae1ad67b8`），2026-12-10 r1218B 本轮实拉；逐串命中 `don't bolt it onto the existing design` / `Redesign as if the requirement had been a foundational assumption from the start` / `Read all affected files and understand the current design` / `if we were writing this from scratch with this new requirement, what would we build?` / `Propagate the change through every reference: types, docs, examples, rationale sections` / `Think about the whole redesign, then deliver it incrementally` / `preserving option value`）

- **★先读全部受影响文件，再问“如果一开始就有这个需求，我们会怎么建”**：不是把新需求塞进现有结构，而是把它当原始假设重画一遍。→ 判据：**“能塞进去”不等于“结构对”**；塞进去通常保住旧形状、牺牲新需求的自然表达。
- **★变更要沿所有引用传播，不止改主实现**：类型、文档、示例、理由说明（rationale）四处都要跟着改。→ 判据：**只改代码不改示例与理由，等于留下四份互相矛盾的解释**；下一轮维护会按旧文档把新结构改回去。
- **★整体先想完，再增量交付**：重画要在脑子里/纸面上闭合（状态、边界、调用、迁移），交付可以分步。→ 判据：**边写边想整体，会出现前半段按旧结构、后半段按新结构的缝合线**；增量是交付节奏，不是设计节奏。
- **★适用边界**：这条用于“把新需求整合进既有设计”，目标是保住未来选择权（option value）；一次性原型、明确要保留旧契约的兼容改造不适用。→ 判据：**原型是回答一个问题，不需要重画生产结构**；有外部兼容契约时先走弃用期，不能直接重画。
- **与 r1218A-3 的分工**：A-3 管“计划内重写按可验证终态收敛、过渡代码带删除日期”；本条管**需求整合时先做整体重画、再把变更传播到全部引用**，重叠约 30%，独有增量 >70%。→ **提升层**：工作流（需求整合顺序）/ 可复用 Skill（重画传播检查单）。触发词：redesign from first principles、don't bolt on、foundational assumption、from scratch、propagate every reference、rationale、option value、deliver incrementally。

## r1293C-1 · 深度=接口上的杠杆，不是行数比：删除测试、接口即测试面、两个适配器才算真缝（来源：GitHub `mattpocock/skills`·`skills/engineering/codebase-design/SKILL.md`（SHA 3f63c814），2026-12-13 r1293C 经 GitHub contents API 实拉；逐串命中 `The deletion test` / `depth-as-leverage` / `The interface is the test surface` / `Depth is a property of the interface, not the implementation`；全库 `The deletion test` 0 / `depth-as-leverage` 0 / `The interface is the test surface` 0）

- **★"接口"比签名大得多**：调用方为了正确用它必须知道的一切——类型签名，**外加不变量、顺序约束、错误形态、必需配置、性能特征**；所以别用 `API`、`signature` 这些只指类型面的词。→ 判据：**没写不变量与错误形态的"接口文档"，只是半个接口**；剩下半个靠人猜。
- **★深度是接口的属性，不是实现的属性**：深模块=小接口后面压着大量行为；"深"衡量的是**调用方（或测试）每学一单位接口能撬动多少行为**。深模块内部完全可以由小的、可 mock 可替换的部件组成——它们只是不在接口上；**模块可以有内部缝（自有测试用）和外部缝（接口所在）**。→ 判据：**别拿"实现里的部件多"当"不够深"**；深度看出口，不看内脏。
- **★删除测试**：想象把这个模块删掉——**复杂度随之消失，它就是直通管道；复杂度在 N 个调用方处重新长出来，它就配得上存在**。→ 判据：一条不需要争论的判据，比"我觉着这层有用"硬得多。
- **★接口就是测试面**：调用方与测试**跨同一道缝**；如果你必须"绕过接口去测"，那多半是模块形状错了。→ 判据：**要测到接口里面，说明那件事本来就该在接口外面**。
- **★一个适配器只是假想的缝，两个才算真的**：没有东西真在缝两侧变化，就不要引入这道缝。→ 判据：**为"将来可能换实现"预留的抽象，是最贵的空头支票**。
- **★好接口让测试变自然的三条**：依赖用**传入**而不是内部创建；**返回结果**而不是制造副作用；**面积小**（方法少则测试少，参数少则搭建简单）。→ 判据：**难测通常不是测试的问题，是接口形状的问题**。
- **★明确否掉"深度=实现行数/接口行数"**：那个比值**奖励往实现里灌水**；这里用"深度=杠杆"。同样否掉把 "boundary" 当术语（与 DDD 的限界上下文打架），要说 **seam** 或 **interface**。→ 判据：**一个指标如果靠注水就能变好，它测的不是质量**。
- **提升层**：模型（模块设计词汇）／可复用 Skill（深模块评审清单：删除测试 → 接口含不变量与错误形态 → 接口即测试面 → 两适配器才留缝）／工具（内部缝 vs 外部缝）。触发词：deep module、depth as leverage、seam、adapter、deletion test、interface is the test surface、bounded context。

## r1312C-1 · 批量改名四件套：唯一映射/默认干跑/后置断言/可逆（来源：deepseek-harness docs/rescope.md，SHA 07de1475…，2026-12-14 实拉）
- 一张表（目录→旧名→新名→上游版本→角色）由脚本读，禁止手改引用；默认只报告 `--apply` 才写；`:check` 独立断言 post-state 并进 hygiene gate；`--apply --reverse` 一键回上游名。
- 上游同步后必须重跑 apply 并接着再生，改名是同步流程的一步不是一次性事件。
- 与 wb-release-maintain「改名降为非破坏性（稳定 id 配对）」分工，重叠约 30%。触发词：mass rename、唯一映射表、默认干跑、:check 门禁、--reverse。

## r1312C-2 · 改名前写"不动清单"，覆盖面按受控面划（同上 SHA 07de1475…）
- 不动项：目录名/上游版本、依赖区间、内置前缀（`cordis:` 是协议）、配置文件名族、运行时标识符（`Symbol.for`）、产品 ID（preset/事件名/目录组名/locale key）、测试夹具、`docs/` 外散文。
- 替换面按文件类型分治（源码导入/声明/JSDoc/代码围栏要改；散文按 token 规则带审计例外；fixture 双拼法保留）；顺序＝受控面→例外→规则。
- 协议前缀与产品 ID 最易误伤且测试可能照样绿。触发词：不动清单、受控面、协议前缀不是包名、fixture 双拼法。

## r1312C-3 · 改名后再生派生物、门禁只看最终状态（同上 SHA 07de1475…）
- 派生物：lockfile / third-party notices / 双语配对；按脚本打印的顺序再生（装锁→生成声明→写回配对）。
- 门禁断言 post-state 而非执行记录；"build 绿了"不等于一致，验收按派生面逐项过。触发词：派生面、post-state check、能跑≠一致。

## r1313C-3 · 零视觉改动要被证明（KB 镜像）（来源：同上 `DESIGN.md` `## Enforcement` / `## Out of scope`，SHA `60390144af9f4cd0677bbc1cdaa177c56e7cc24e`）

- ★重构前建视觉快照基线，重构后全部匹配；改变渲染必须有意且经人批准。
- ★基线范围写死：只覆盖共享原语（约 24 条 story）+ 既有约 46 条；明确不做 277 个功能组件全覆盖。
- ★机械改写（取值提取、改名）用提交进仓的 codemod 脚本，不手改；可评审一次、永远可重跑。
- ★先写范围外：不重设计、不加颜色字体、不重排、不引新依赖、组件合并只审计不合并；简化＝零件更少、产品不变。
- 提升层：工作流（重构前置基线）/ 工具（快照比对 + codemod）。


## r1401B-3 · 性能要用"基线对照协议"证明：milestone 分冷/暖 cohort 出 p50/p90/p95、缺回执判失败、阶段耗时是重叠聚合不可相加（来源：docs.openclaw.ai `reference/session-start-measurement.md`，5,543 B，2026-12-17 r1401B 实拉；逐串命中 `with count, p50, p90, p95, and maximum milliseconds, split into fresh and warm cohorts` / `Missing receipts fail the run rather than silently shrinking the sample count` / `These are overlapping stage duration totals, not ordered per-turn spans` / `Do not add their durations or use their timestamps to invent a per-run critical path` / `Run baseline and candidate builds with the same tooling checkout, options, sandbox mode, and fresh fixtures; counterbalance their order` / `use matched A/A controls before attributing adverse changes to a candidate` / `Small-sample tails are descriptive` / `capture one fresh epoch-millisecond timestamp and pass it to both arms`；全库 `分阶段埋点` 0 · `阶段计时` 0）

- **★指标按 cohort 分报**：fresh（新会话）与 warm（复用会话）**分开统计** count/p50/p90/p95/max；混在一起等于把两种工作量平均掉，看不出真回归。
- **★缺回执＝本次失败，不许悄悄缩样本**：ACK、首 provider 请求、首段文本、首工具启动、完成任一米碑没收全，本次判失败并重跑——"样本变少但看着成功"是这类测量最常见的自欺。
- **★阶段耗时是重叠的聚合，不可相加**：`chat.send.preparation` 这类 span 没有 run id，只能按并发轮归组，**相加或按时间戳拼关键路径都是编数据**；要关键路径就用每轮 waterfall。
- **★对照纪律**：baseline 与候选用**同一套 tooling/选项/sandbox/全新 fixture** 且顺序交叉平衡；归因前先跑 **A/A 对照**；小样本尾部只作描述；两条臂传**同一个新鲜 epoch-ms** 作 fixture 时钟（旧时钟会让预热群体提前过期，工作量就变了）。
- 判据：有人拿"平均启动时间"或"把各阶段加起来"汇报，先问 cohort、缺失样本与 A/A；与 r1313C-3（零视觉改动要被证明）分工：那条管 UI 基线，本条管**延迟类指标的对照协议**，重叠约 25%。**提升层**：工具（基准测量）／工作流（改动前后对比）／可复用 Skill（性能验收清单）。触发词：fresh vs warm cohort、p50/p90/p95、missing receipts fail、overlapping totals、A/A control、same epoch-ms。

## r1518C-3 · 分工的隐性成本是"提交之后变黑盒"：修复手段是重建反馈回路，不是加监控指标 · 来源：Dify《Software Engineering: Divide and Converge》`https://dify.ai/blog/software-engineering-divide-and-converge`（127,209 字符，2026-12-22 r1518C 实拉）

- **★专业化抬高了系统上限，也切断了反馈**：`Many engineers spend their entire career at a company without ever touching a production server. What happens after the code is committed is a black box to them`。→ 判断一个团队/自己的工作流是否健康，看的不是用了多少工具，而是**改完东西之后，改的人能不能看到它上线后的表现**。
- **★CI/CD、IaC、监控都只是手段，目的是重建回路**：`But these are all means to a deeper end -- to rebuild the feedback loop`。→ 引入任何一个自动化环节前先问："它把哪一段黑盒变透明？"答不出来的自动化只是把黑盒往前挪了一格。
- **★落地判据（三步，缺一不算闭环）**：①改动后能拿到**真实使用面的结果**（不是构建通过）；②结果能回到**做改动的那个人**手上（不是只进团队大盘）；③异常时有**下一个人接得住**的记录。三步任一缺失，就先补这条回路，再谈加功能。
- **与既有条目的分工**：既有条目管可观测性字段、评测四问、发布-回滚；本条管**分工导致的反馈断裂**这一结构性问题，以及"先补回路再谈架构"的决策顺序。→ 提升层：工作流（个人/小团队的闭环设计）。
