---
name: improve-codebase-architecture
description: 扫描代码库识别浅模块并提出深化重构候选，输出含 Mermaid 的可视化 HTML 架构报告。适用：提升代码可测试性与 AI 可导航性、排查模块化摩擦。不适用：单次 PR/diff 严厉审查（转 wb-code-review）或通用项目汇报页（转 visual-report-html）。
version: 1.12.2
display_name: 架构深化
display_name_en: Improve Codebase Architecture
agent_created: true
module: EI
modules: EI,TI
---

# Improve Codebase Architecture（架构深化）

把架构摩擦面暴露出来，提出 **deepening opportunities**：把浅模块做深的重构。目标是可测试性与 AI 可导航性。

本技能建立在共享设计词汇之上（**module / interface / depth / seam / adapter / leverage / locality**），及其原则（删除测试、「接口即测试面」、「一个 adapter = 假说缝，两个 = 真实缝」）。每条建议都用这些词，不要漂移到「组件 / 服务 / API / 边界」。

## 流程

### 1. 探查

**先定范围再扫：YAGNI。** 深化模块靠让未来改动更易，所以重点放在最近频繁变动的部分：

- 用户指定了方向（某模块/子系统/痛点）→ 直接采用，跳过下面的推断。
- 否则回看一段提交历史（`git log --oneline`）找热点文件/区域，让这些路径先抓住注意力；若改动分散无热点，再扩大网。

先读项目领域词汇表（如 `CONTEXT.md` 或 README 的领域术语）与所触区域的 ADR。

然后派一个子 agent 走读代码库，有机探索，记录你感到摩擦处：

- 理解一个概念是否要在许多小模块间跳？
- 哪些模块**浅**（接口复杂度接近实现）？
- 哪些纯函数仅为可测性抽出，但真正的 bug 藏在调用方式里（无 **locality**）？
- 紧耦合模块是否跨缝泄漏？
- 哪些部分无测试、或当前接口难测？

对怀疑浅的模块做 **删除测试**：删掉它会集中复杂度，还是仅搬动？「会集中」才是你要的信号。

### 2. 用 HTML 报告呈现候选

写一份**自包含 HTML** 到系统临时目录（`$TMPDIR`→`/tmp`→Windows `%TEMP%`），文件名 `<tmpdir>/architecture-review-<timestamp>.html`，每轮一个新鲜文件，不落仓库。打开给用户（`xdg-open`/`open`/`start`）并给绝对路径。

报告用 **Tailwind CDN** 布局、**Mermaid CDN** 画图（关系呈图状时用：调用图、依赖、序列），手写 CSS/SVG 做更编辑化的视觉（质量图、剖面、折叠动画）。每个候选一张卡：

- **Files**：涉及的文件/模块
- **Problem**：当前架构为何产生摩擦
- **Solution**：会改变什么的 Plain English 描述
- **Benefits**：用 locality 与 leverage 解释，测试如何变好
- **Before / After 图**：并排手绘，示意浅与深
- **Recommendation strength**：`Strong` / `Worth exploring` / `Speculative`，徽章呈现

结尾 **Top recommendation**：先攻哪个、为什么。

用领域词汇表命名模块（词汇表称「Order」就说「Order intake 模块」，不要说「FooBarHandler」或「Order 服务」）。

**ADR 冲突**：仅当摩擦真实到值得重开 ADR 才呈现；在卡上标清（如警示：「与 ADR-0007 冲突，但因…值得重开」）。不要列每个 ADR 禁止的理论重构。

写完后问用户：「想深入哪一个？」

### 3. 过选定候选

用户选定后，调用 `grill-me` 与它走决策树：约束、依赖、深化后模块的形状、缝后面是什么、哪些测试能存活。

决策 crystallize 时的内联副作用：

- 用词汇表没有的概念命名深化模块？→ 加进词汇表（惰性创建文件）。
- 对话中 sharpen 了模糊词？→ 当场更新词汇表。
- 用户以有分量的理由否决候选？→ 提议记一条 ADR：「要我把这记成 ADR，让未来架构评审不再重提吗？」仅当这理由未来探索者确实需要以避免重提时才提；跳过临时理由（「现在不值」）与不证自明的。
- 想探索深化模块的可选接口？→ 调用 `wb-spec-driven` 的设计两次并行子 agent 模式。

## 与现有体系衔接

- 报告前的「探查」阶段与 `wb-debug-loop` 的根因探查、`wb-spec-driven` 的信息收集互补。
- 选定候选后的决策走查可用 `grill-me` 或 `wb-spec-driven`。
- 不在此阶段直接写实现代码；先对齐再交 `wb-spec-driven` 的计划-实现-验证循环落地。

---

## r1217B-2 · 校验只在边界收口：边界外解析成领域类型，边界内信任类型；传输/框架类型不得出现在公共接口（来源：GitHub `backnotprop/pstack`·`skills/principle-boundary-discipline/SKILL.md`（SHA `95b2209ce7d15ddbca7c2bf6ef3626ffdc8d595e`），2026-12-10 r1217B 本轮实拉；逐串命中 `Concentrate guards at system boundaries` / `Inside, trust the types: no re-validation and no redundant nil checks` / `Parse raw data into domain types at the boundary` / `keep transport and framework types out of the public surface` / `Business logic lives in pure functions with no framework dependencies` / `The shell that calls them is thin` / `Is this data crossing a boundary right now? If not, the validation is redundant` / `Can this be a pure function the shell just calls? If yes, extract it`）

- **★校验密度应按“跨不跨边界”分布，而不是处处都校验**：CLI 参数、配置文件、外部 API、网络这些**系统边界**才做验证、类型收窄与错误处理；一旦进入内部，就**信任类型**——重复校验与冗余 nil 检查是噪声，会掩盖真正的契约缺口。→ 判据：**问“这份数据此刻正在跨边界吗？”** 答否则这次校验是多余的；答是才加守卫。
- **★边界处把 raw 解析成领域类型，并把传输/框架类型挡在公共接口之外**：边界内传的是 `Order` 这类领域对象，不是 HTTP request、ORM row、框架 DTO；公共接口一旦泄漏 transport type，调用方就被绑死在某个框架上。→ 判据：**看公共签名里有没有 `Request` / `Response` / `Row` / 框架句柄**——有就是边界没收干净。
- **★业务逻辑放进无框架依赖的纯函数，外壳保持薄**：纯函数承担规则与计算，shell 只做“取参→调用→回写”。→ 判据：**如果一段逻辑能写成 shell 直接调用的纯函数，就把它抽出来**；抽不出的部分才是真正需要框架的接线。
- **提升层**：可复用 Skill（边界校验与接口洁净度）/ 工作流（实现前先划边界再写逻辑）。触发词：boundary discipline、validate at boundary、trust internal types、no re-validation、redundant nil check、parse into domain types、transport types out、pure functions、thin shell、is this crossing a boundary。

## r1217B-3 · 先定数据形状再写逻辑：核心类型早定、按主路径选结构、共享状态先问“另一个 actor 改它会怎样”（来源：同上 `skills/principle-foundational-thinking/SKILL.md`（SHA `4571b23e34a5037d44c152d966e37650450c9724`），2026-12-10 r1217B 本轮实拉；逐串命中 `Get the data shape right before writing logic` / `Define core types early, trace every access pattern` / `choose structures that match the dominant paths` / `DRY the structure, not every line` / `Before sharing state between actors, ask what happens if another actor modifies it concurrently` / `If the answer is not "nothing", isolate` / `Scaffold first` / `after removing dead code` / `Keep commits small and single-purpose`）

- **★数据形状是逻辑的地基，核心类型要早定**：动手写逻辑前先定义核心类型、把**每一种访问模式**走一遍，再选与**主路径**匹配的数据结构；结构选对了，后面的代码会“变得显然”。→ 判据：**先在纸上跑三条最常用访问路径**（读多/写多/遍历），选不匹配就会在实现里用补丁还债。
- **★DRY 的是结构，不是每一行**：去重应发生在数据形状与结构层；为消灭几行相似代码而抽抽象，往往把两个本就不同的生命周期硬绑在一起。→ 判据：**两个东西只是“长得像”而不是“变化原因相同”，就不要合并**。
- **★共享状态前先做并发反问**：把状态交给多个 actor 前，问“另一个 actor 并发改它时会发生什么”；**答案不是“什么也不会发生”就隔离**（各自持有/显式 handoff/不可变快照），不要靠事后加锁补救。→ 判据：**“最后写入者赢”就是没隔离**；能隔离就不要共享。
- **★脚手架先行，但先删死代码**：对后续每个阶段都有用的东西（CI、测试、共享类型）先落地；清掉死代码再铺脚手架，提交保持小而单一目的。→ 判据：**脚手架阶段混入功能改动**，后面就分不清失败是地基还是功能引起的。
- **提升层**：工作流（实现前的数据建模与并发反问）/ 可复用 Skill（结构去重与脚手架顺序）。触发词：data shape before logic、core types early、trace access patterns、dominant paths、DRY the structure、concurrent modification、isolate、scaffold first、remove dead code、small single-purpose commits。

> 出处：改编自 [mattpocock/skills](https://github.com/mattpocock/skills)（MIT），已适配 WorkBuddy，去除 Claude 专有字段（disable-model-invocation 等）。
## 接口与深度的判定定义：深度是杠杆不是行数比，缝要等第二个 adapter 才切（来源：GitHub `mattpocock/skills`·`docs/engineering/codebase-design.md` 12,196B，2026-11-08 实拉 API 原文 · r692C）

- **interface 不止是类型签名**：调用方为了"用对"必须知道的一切都算——签名之外还有**不变量、顺序约束、错误模式、必需配置、性能特征**。判据：**只讨论签名的接口讨论是不完整的**，深化的收益常常就藏在那四项里。
- **depth 的定义是"每单位接口能换到多少行为"（杠杆），不是"实现行数 / 接口行数"**：后者会奖励往实现里灌水（行数越多显得越深），于是优化方向直接反了。判据：**问"调用方学 1 页接口能用到多少能力"，不问"里面藏了多少行"**。
- **locality 是深度的另一半收益**：改动、缺陷、验证都留在一处，一次修复覆盖全部调用方——这是维护者视角，和调用方视角的 leverage 成对。
- **一个 adapter = 假想的缝，两个 = 真的缝**：没有东西在缝两侧变化时不要先切缝，单 adapter 的缝只是多一层间接。判据：**报深化建议时必须同时点名第二个 adapter**，点不出就退回"暂不切"。
- **删除测试的正解**：想象删掉这个模块——复杂度**消失**说明它只是直通层（该删）；复杂度**分散重现到 N 个调用方**说明它确实在藏真复杂度（该留）。
- 与 §一个 adapter = 假说缝 的分工：那条只给了结论，本条给出**切缝时机与报建议时必须附的证据**。

## r694A 下沉：巡检的三条收口纪律——徽章纠偏、一候选一会话、没词汇先建词汇（来源：GitHub `mattpocock/skills`·`docs/engineering/improve-codebase-architecture.md` 11,764B，2026-11-08 实拉 API 原文）

- **全 `Speculative` = 这一轮什么也没发现**：这类技能的形态是"输出发现"，所以它会倾向于硬凑候选。判据：**读报告先看徽章分布**——全 `Speculative` 就当作空报告处理，不要为了让报告好看去挑一个来做。
- **一个候选一个会话，往后带候选不带报告**：报告只是临时文件；同一会话里同时堆着报告、grilling、词汇表编辑和代码改动，上下文会一起爆。选一个 grill 成决定 → 进 spec；其余转成票留待以后。判据：**跨会话携带的是那条候选的一句话，不是 HTML 文件**。
- **代码库没有共享词汇时，先建词汇再做巡检**：没有 `GLOSSARY.md` 的仓库上，候选会退回"重构 FooBarHandler"式的无意义命名；先跑一次建词汇的技能，报告质量会明显不同。判据：**候选无法用你自己的领域名词陈述时，先补词汇，不要先补候选**。
- **参考型技能不能当会话驱动**：只有词汇没有流程的技能单独交给新 agent，agent 会自己发明一套流程、重新探索代码、跑很久才开口。判据：**"词典"类技能只做被调用方，驱动方必须是有流程的那个**。
- **提升层**：工作流（巡检收口）+ 可复用 Skill（参考型 vs 驱动型）。
## §十二 r703C 简化审计：先定授权模式，再定覆盖范围，契约地图未完成不许排名单（来源：GitHub `tt-a1i/archify`·`.agents/skills/simplify-codebase/SKILL.md` 6,935B，2026-11-08 实拉）

- **先定授权模式**：**Survey**（审计 / 找候选 / 熵回收调研）只读，只出**排序后的证据**；**Change**（明确说"简化/删/合并/重构"）才动代码，且**每处删改都要能证明**、并验证幸存契约。
- **再定覆盖范围**：**Focused**（用户点名了子系统/符号/状态机/依赖/疑似重复）先把这个边界查透、再向外扩；**Broad**（跨仓库或多候选）必须先**分区并逐域交代**——**第一个看起来能删的东西不许结束调查**。
- **契约地图的完成标准**：范围内所有入口与授权边界枚举完、每条追到 owner 与**可观察契约**、**未检查或外部不可知的面一律登记为盲点**。地图没完成就排名单＝把"没看见"当成"不存在"。
- **删可达能力 / 受支持接口 / 持久化表示 / 兼容路径是产品决定**：先写清后果、取得方向，除非用户已经选了这条路。
- **行数减少只是证据、不是目标**：一次成功的简化可以以"这块本来就合理"收尾。
- **保护面不得顺手删**：授权与信任边界校验、安全隔离、可访问性底线、防数据丢失、存储格式兼容、能把系统降到静默的清理逻辑，都要改就单独立项授权。
## §十三 r704C 中途接管存量项目：切片优先，四轴差距登记，再向前修（来源：GitHub `affaan-m/ECC`·`skills/brownfield-retrospective/SKILL.md` 11,440B，2026-11-08 实拉）

存量项目不可能"从第一天重来"，但也别用"全仓 onboarding"当入场券——**切片优先**：任选一块能独立成立的范围就能开工，每个阶段都留一份**磁盘产物**，随时可从中间重入。

- **三步走**：①**审计现状**（这块实际长什么样、有哪些入口与依赖）；②**重建过去的决定**（为什么变成这样：从代码、提交、文档里反推，反推不出的标未知）；③**产出四轴差距登记（gap register）**：**思考**（当初没想清的问题）/ **编码实践**（缺的测试、守卫、边界）/ **缺失功能**（被跳过或半途而废的能力）/ **技术选型**（选了但已不合适的依赖与架构）。
- **四轴分开记，因为修法不同**：思考缺口靠补决策记录与验收标准；编码实践缺口靠补测试与 lint 守卫；缺失功能进 backlog 排序；技术选型缺口要先算迁移成本再动。
- **然后向前修**，不要回头重写：按正常流水线（计划 → 测试先行 → 评审）逐项推进；**切片边界内先做完一块再开下一块**，避免"审计了全仓、修好了零处"。
- 判据：差距登记里每一条都要能回答"**修它需要改什么、怎么验证修好了**"；答不出的条目是情绪不是差距。
## r707A 下沉：一次性原型只回答一个问题——先选对分支，再动手（来源：GitHub `mattpocock/skills`·`skills/engineering/prototype/SKILL.md` 2,931B + `LOGIC.md`/`UI.md`，2026-11-08 实拉）

- **原型是"用完就扔的代码，回答一个问题"**，问题的类型决定形态；**先分清问的是哪种**：
  - **"这套逻辑/状态模型对不对？"** → 逻辑原型：一个**可分享的单文件 HTML**，带自由操作按钮 + **分步引导式走查**，把纸面上难推演的分支跑一遍，**让非程序员也能驱动**。
  - **"应该长什么样？"** → UI 原型：同一路由上生成**几套截然不同的变体**，用 URL 参数切换 + 底部浮动条选。
- **选错分支 = 整个原型白做**：问题确实含混且联系不上人时，按周边代码判断（后端模块→逻辑；页面/组件→UI），并**在原型顶部写明这个假设**。
- **从第一天就标成 throwaway**：代码放在**它将来真正要用的位置旁边**（模块/页面旁），让上下文自然可见；**用完删**，不留在主线当"半成品资产"。
- 判据：**原型的产出是"一个决定"，不是"一版代码"**——跑完能回答那个问题就结束；回答不了说明问题没问对，不是要继续打磨。
## r1066B · 原型默认"无持久化 + 每步摊开全量状态"：持久化是被检验的对象，不是原型的依赖（来源：raw.githubusercontent.com/mattpocock/skills/main/skills/engineering/prototype/SKILL.md 2,931B `714de632d116`，2026-12-04 r1066B 一手 raw 实拉；逐串命中 `No persistence by default. State lives in memory. Persistence is the thing the prototype is _checking_, not something it should depend on.` / `Surface the state. After every action (logic) or on every variant switch (UI), print or render the full relevant state so the user can see what changed.` / `Trivial to run.` / `Skip the polish. No tests, no error handling beyond what makes the prototype _runnable_, no abstractions.`）
- **★原型里不要先接数据库**：持久化如果正是待验证的问题，把它当成依赖就等于用"已经假设它能用"去验证"它能不能用"。→ 判据：**要验持久化就设一个临时库/临时文件并命名"用完即清"**；其余原型状态一律放内存。
- **★每次操作后（逻辑）或每次切换变体（UI）都完整渲染相关状态**：用户要看的是"我这一步改变了什么"，不是最终画面。→ 判据：**只给结果不给状态**，用户无法判断是逻辑对了还是碰巧对了。
- **★启动成本必须为零思考**：一条任务运行器命令，或双击一个 HTML 文件。→ 判据：**需要读 README 才能跑起来的原型，等于没做**。
- **★跳过打磨**：不写测试、不做超出"能跑"的错误处理、不抽抽象。→ 判据：**原型里出现抽象层就是跑偏信号**——它在为"以后复用"优化，而原型明天就扔。
- **提升层**：工作流（验证型原型的观测面）。触发词：no persistence by default、state lives in memory、surface the state、trivial to run、skip the polish、prototype。
## r1066B · 原型的终点不是"删掉"而是"留证"：结论进主线，原型进废弃分支并挂上下文指针（来源：同上 `prototype/SKILL.md`；逐串命中 `Capture it when done.` / `Fold any validated decision into the real code, then capture the prototype itself as a **primary source**: commit it to a throwaway branch, out of main, and leave a context pointer to that branch on the implementation issue.` / `Capture the answer too (the verdict and the question it settled) in the issue or a commit.` / `The main branch keeps only the validated decision.`）
- **★产物分三份，去向各不相同**：① 被验证的决定 → 折进真实代码（进主线）；② 原型本体 → 提交到**废弃分支**（不进主线）；③ 答案（结论 + 它回答了哪个问题）→ 写进 issue 或 commit。→ 判据：**只留代码不留"它证明了什么"**，三个月后没人知道这段代码为什么长这样。
- **★"原型留着当参考"要有指针，否则等于垃圾**：在实现 issue 上挂一条指向废弃分支的 context pointer——这是"后人能找到"的唯一保证。→ 判据：**没有指针的废弃分支，和删掉没区别**，还多占了搜索噪声。
- **★主线只保留被验证的决定**，不保留探索过程与失败变体。→ 判据：**主线里出现"实验性/临时"命名的文件**，说明捕获环节没做，而不是纪律好。
- **提升层**：工作流（探索产物的归档）/ 可复用 Skill。触发词：capture it when done、primary source、throwaway branch、context pointer、verdict、main keeps only the validated decision。

## r1069C · 报告阶段不出接口、被否理由写成"防重开"的 ADR（来源：`mattpocock/skills` 的 `improve-codebase-architecture/SKILL.md` 6,028B `35b03a3db61e`，2026-12-04 r1069C 一手 raw 实拉；逐串命中 `Do NOT propose interfaces yet. After the file is written, ask the user: "Which of these would you like to explore?"` / `User rejects the candidate with a load-bearing reason? Offer an ADR ... "Want me to record this as an ADR so future architecture reviews don't re-suggest it?"` / `Only offer when the reason would actually be needed by a future explorer to avoid re-suggesting the same thing; skip ephemeral reasons ("not worth it right now") and self-evident ones`）

- **★候选报告只写到"问题 + 方向 + 收益"，接口设计留到用户选中之后再谈**：报告末尾用一句固定问句收口"这几个里你想深入哪个？"。→ 判据：**同时给 N 个候选各配一套接口，等于让用户在一堆未选方案里做接口评审**——注意力被细节吃掉，还会锚定在第一个看到的接口形状上；先选方向、再设计接口，决策粒度才对。
- **★被否决的候选，若理由是"承重的"，就把它写成 ADR——目的不是记录历史，是让下一次巡检不再提它**：提议话术固定为"要不要记成 ADR，好让以后的架构巡检不再重复建议这个？"。→ 判据：**同一个重构被反复提出，通常是"否决理由只存在于上次对话里"**；ADR 是给未来扫描器的输入，不是给人看的检讨。
- **★只给"未来探索者真的需要知道"的理由建档**：临时性理由（"现在不值得"）、自明理由（"这样会更复杂"）都不写。→ 判据：**ADR 里塞进一次性理由，等于把决策库变成情绪日志**——下次没人愿意读，真正承重的那条也被淹掉。
- **提升层**：工作流（评审报告的收口节奏与决策归档）。触发词：do not propose interfaces yet、which would you like to explore、load-bearing reason、re-suggest、ephemeral reason。

## r1218A-2 · 内部 API 换代要在同一波里迁完调用方并删旧接口：留下兼容层就是把迁移变成永久债（来源：GitHub `backnotprop/pstack`·`skills/principle-migrate-callers-then-delete-legacy-apis/SKILL.md`（SHA `57ddd7b27d06ba4ee9e2d3811880476a18b88df6`），2026-12-10 r1218A 本轮实拉；逐串命中 `Migrate callers and delete the old API in the same wave instead of preserving compatibility layers` / `Update tests to assert the new contract, and delete tests that only protect pre-refactor implementation details` / `No external users depend on backward compatibility` / `The project can absorb coordinated breaking changes` / `The new API is part of a simplification or refactor initiative`）

- **★同一波完成三件事：新接口落地 → 全部调用方迁完 → 旧接口删除**：不要把"迁调用方"拆成后续待办；旧接口只要还在，就会继续长出新调用方，兼容层从临时安排变成永久结构。→ 判据：**迁移的完成定义是"旧入口不存在"**，不是"新入口可用"；只加新不减旧，等于同时维护两套真相。
- **★测试也跟着换代，而不是给旧实现留纪念**：测试改成断言新契约；只保护重构前实现细节的测试直接删。→ 判据：**测试若在旧接口删除后仍能通过，它测的就不是对外行为**；保留它只会把旧形状钉死。
- **★三条适用前提必须同时成立**：没有外部用户依赖向后兼容；项目能承受一次协调好的破坏性变更；新接口属于简化/重构而非并行试验。→ 判据：**任一不成立就不许用"同波删除"**——公开 API、插件市场契约、带版本号的 SDK 需要弃用窗口与迁移指引，内部模块才可以一刀切。
- **★先问"谁在仓库外调用它"再决定兼容面**：`grep` 仓库内调用只能证明内部迁移完成，不能证明外部无依赖；有外部调用方时改为"新接口 + 弃用期 + 遥测确认零调用 + 删除"。→ 判据：**兼容层的存在理由是外部契约，不是作者怕改**；内部也留兼容层，通常只是没把调用方找全。
- **与既有条目的分工**：`wb-release-maintain` 的 r1215C 系列管平台迁移的资产表、双跑与切流；`wb-release-maintain` 的 expand-contract 管数据库列扩缩；本条管**内部代码 API 的同波迁移、测试换代、三条适用前提与外部调用方判定**，重叠约 25%，独有增量 >75%。
- **提升层**：工作流（重构波次与完成定义）/ 可复用 Skill（内部 API 换代检查单）。触发词：same wave、migrate callers、delete legacy API、compatibility layer、no external users、coordinated breaking change、tests assert new contract、implementation-detail tests、deprecation window、zero-call telemetry。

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

## r1312C-1 · 大规模改名交给脚本：唯一映射 + 默认干跑 + 后置断言 + 可逆，手改一律禁止（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/rescope.md`，SHA `07de1475133b875b23227ed0690c44a1d4be7a5e`，2026-12-14 r1312C 经 GitHub MCP 实拉；逐串命中 `scripts/rescope-vendor.ts owns the mapping above and performs the rename, so no reference is renamed by hand` / `pnpm run rescope-vendor # report what would change` / `pnpm run rescope-vendor:check # assert the post-state; runs in the hygiene gate` / `pnpm run rescope-vendor --apply --reverse # return to the upstream names`；全库 `renaming` 0 · `后置断言` 0 · `批量改名` 1（无四件套））

- **★映射表是唯一权威，执行权在脚本手上**：一张表（目录 → 旧名 → 新名 → 上游版本 → 角色）由脚本读，**没有任何引用靠手改**。→ 判据：**"我搜了一遍都改了"无法复算**；表能复算，手改不能；出现第二个改名者时，手改必然漏掉一处分歧。
- **★默认是干跑，写要显式**：不带参数只**报告将要改什么**，`--apply` 才真写。→ 判据：**"先看 diff 再落盘"不是靠自觉，是靠命令形态**——危险默认值设成"改"，一次误执行就是全仓改名。
- **★后置断言独立成命令并进 hygiene gate**：`--apply` 只管写，`:check` 专门断言"改完之后应该长什么样"，并作为 CI 门禁的一步。→ 判据：**"脚本跑完没报错"不等于"改对了"**；必须有一步只读检查，能对着最终状态说不。
- **★反向路径要留且能一键跑**：`--apply --reverse` 回到上游名。→ 判据：**批量改名的风险不在改，在改错后回不去**；反向不是"再写一遍正向脚本"，而是同一张表的逆运算。
- **★上游同步之后要重跑，不是"改过一次就记住"**：每次同步都要重新 apply，并接着跑它打印的重新生成步骤。→ 判据：**改名是同步流程的一步，不是一次性事件**；把它当成一次性，下一次同步就把旧名带回来。
- **分工**：`wb-release-maintain` 既有条管"改名降为非破坏性（按稳定 id 配对）"与外部工具名漂移三档；本条管**改名的执行机制**（谁拥有、怎么干跑、怎么断言、怎么回滚），重叠约 30%。
- **提升层**：工具（改名脚本四件套）／工作流（同步→apply→再生→check 的固定顺序）／可复用 Skill（改名操作单）。触发词：mass rename、唯一映射表、默认干跑、--apply、:check 门禁、--reverse、同步后重跑。

## r1312C-2 · 改名前先写"不动清单"：覆盖面按受控面划，不做全局替换（来源：同上 `docs/rescope.md`，SHA `07de1475…`，2026-12-14 r1312C 实拉；逐串命中 `What the rename does not touch` / `Directory names and upstream source versions` / `Dependency ranges` / `The Loader's cordis: builtin prefix` / `The cordis.yml configuration family` / `Upstream runtime identifiers` / `Product identifiers` / `Rewrite fixtures` / `Prose outside docs`；全库 `不动清单` 1 · `第三方声明` 0）

- **★"不动"要列成一张清单，而不是"注意别改错"**：目录名与上游源码版本、依赖区间、框架内置前缀（`cordis:` 是协议不是包名）、配置文件名族（`*.cordis.yml`/`*.cordis.snapshot.yml`/`cordis.patch.yml`）、上游运行时标识符（`Symbol.for('schemastery')`）、产品标识符（preset id、事件名、目录组名、locale/输入源 key）、测试夹具、`docs/` 之外的散文——这些**逐项写明"不改"**。→ 判据：**"哪些不能动"必须可枚举**；写成"小心一点"，执行时一定会踩到其中一个。
- **★替换面按文件类型分治，不是一把 `sed -i`**：源码导入/导出/声明/JSDoc 类型/代码围栏内要改；散文里只按 token 规则改且带审计例外；fixture 两种拼法都要留作测试数据。→ 判据：**同一个词在不同面上语义不同**——配置里的 `name:` 是插件标识，散文里的同名是普通词，一刀切必然改坏一处。
- **★协议前缀与产品 ID 最容易误伤**：`cordis:` 这类前缀长得像包名、preset id 长得像版本号；全局替换会把运行时行为一起改掉，而且测试可能照样绿。→ 判据：**先问"这个词是不是运行时契约的一部分"**，是就不进替换面。
- **★判据顺序**：先列受控面（哪些文件类型参与）→ 再列例外（哪些字面不改）→ 最后才写匹配规则；反过来写（先写正则再补例外）必然漏。→ 判据：**例外清单的长度是这个改名任务的风险表**。
- **分工**：`wb-code-review` 管 diff 里的意外改动；本条管**改名前就把"不该改"钉死**，重叠约 25%。
- **提升层**：工作流（受控面→例外→规则三段顺序）／工具（按文件类型的替换器）／可复用 Skill（不动清单模板）。触发词：不动清单、受控面、协议前缀不是包名、产品标识符、fixture 双拼法、散文 token 规则。

## r1312C-3 · 改名后必须再生派生物并把检查放进门禁：能跑 ≠ 一致（来源：同上 `docs/rescope.md`，SHA `07de1475…`，2026-12-14 r1312C 实拉；逐串命中 `follow it with the regeneration it prints: pnpm install for the lockfile` / `pnpm run gen-third-party-notices` / `pnpm run verify-translation-pairing --write for the bilingual pairs it touched` / `runs in the hygiene gate`；全库 `派生` 19 均为泛义，无"改名后再生三件"结构）

- **★改名必然让派生物过期，且它们不会自己更新**：锁文件、第三方声明、双语配对文档都是"从源码生成"的产物；源码名改了、派生物仍是旧名，构建可能照样通过、许可证页与译文却已经错。→ 判据：**列一张"谁从它生成"的清单**，改完逐个再生，而不是等 CI 报错。
- **★再生顺序跟着脚本打印走**：apply 之后按它给出的步骤依次执行（装锁文件 → 生成声明 → 写回双语配对），**顺序错会让后一步读到旧输入**。→ 判据：**把"下一步做什么"由工具打印而不是由人回忆**，是让流程可复算的最低成本。
- **★门禁只认最终状态**：`:check` 断言的是 post-state（改完应该长什么样），不检查"脚本有没有跑过"。→ 判据：**用产物状态做门禁、不用执行记录做门禁**——记录会丢，状态不会骗人。
- **★"能跑"是最弱的一致**：编译通过只证明引用解析成功，不证明第三方声明、译文、文档示例跟着变了。→ 判据：**改名的验收要按"派生面"逐项过**，不能拿"build 绿了"当交付。
- **分工**：`wb-release-maintain` 管发布前的门禁与回滚边界；本条管**改名这一类变更的派生面再生**，重叠约 30%。
- **提升层**：工作流（apply→再生→check 的固定链）／工具（派生物清单＋状态门禁）／可复用 Skill（改名验收四问）。触发词：派生面、lockfile、third-party notices、translation pairing、post-state check、能跑≠一致。

## r1313C-3 · 「零视觉改动」要被证明而不是被承诺：先建快照基线、机械改写走 codemod、范围外先写死（来源：GitHub `paperclipai/paperclip`·`DESIGN.md`，SHA `60390144af9f4cd0677bbc1cdaa177c56e7cc24e`，2026-12-14 r1313C 经 GitHub MCP 实拉；逐串命中 `Zero visual change is proven, not promised` / `Storybook visual snapshots are baselined before any refactor, and all snapshots match baseline after it` / `A change that alters rendered output must be intentional and human-approved` / `Mechanical rewrites (value extraction, renames) are done via committed codemod scripts in scripts/, not hand-edits` / `reviewable once, repeatable forever` / `Baseline scope for Run 1` / `Do NOT attempt a story for every feature component (~277) in this run` / `Simplification means fewer parts, same product` / `No visual redesign, no new colors or typefaces, no layout restructuring, no new dependencies`；全库 `零视觉改动` 0 / `快照基线` 5（零散）/ `codemod` 16（他处提法，无"必须提交脚本"纪律））

- **★「零改动」是断言，不是承诺**：重构前先把视觉快照建基线，重构后必须全部与基线一致；任何改变渲染的改动**必须是有意的、且经人批准**。→ 判据：**没有基线就没有"零改动"这句话**，只有"我觉得没变"。
- **★基线范围要写清，不许追求全量**：本轮只覆盖共享原语（每个补一条 story，约 24 个）与既有约 46 条 story；**明确不做 277 个功能组件的全覆盖**（那是后续任务）。→ 判据：**范围不写死，基线工作会无限膨胀并拖死重构**。
- **★机械改写（取值提取、改名）用提交进仓的 codemod 脚本，不手改**：`scripts/` 里的脚本可评审一次、永远可重跑；手改的等价操作无法复现也无法审。→ 判据：**同一类改写出现第二次，就该有脚本而不是第二双手**。
- **★先写"范围外"，再开工**：不做视觉重设计、不加新颜色字体、不重排布局、不引新依赖（快照工具除外）；组件合并在本轮只做"审计+建议"不真合并，文案改名另开一轮。→ 判据：**「简化＝零件更少、产品不变」**；一旦顺手换了字体，本轮的全部基线比对作废。
- **与 `r1312C-1`（改名四件套）分工**：那条管改名要生成映射表并后置断言；本条管**"零视觉改动"如何被证明、机械改写必须脚本化、范围外先声明**，重叠约 30%，独有增量（快照基线、基线范围上限、codemod 提交纪律、range-out 清单）>60%。
- **提升层**：工作流（重构前置基线）／工具（快照比对 + codemod 脚本）。触发词：proven not promised、visual snapshot baseline、human-approved render change、committed codemod、baseline scope、out of scope list、fewer parts same product。


## r1401B-3 · 性能要用"基线对照协议"证明：milestone 分冷/暖 cohort 出 p50/p90/p95、缺回执判失败、阶段耗时是重叠聚合不可相加（来源：docs.openclaw.ai `reference/session-start-measurement.md`，5,543 B，2026-12-17 r1401B 实拉；逐串命中 `with count, p50, p90, p95, and maximum milliseconds, split into fresh and warm cohorts` / `Missing receipts fail the run rather than silently shrinking the sample count` / `These are overlapping stage duration totals, not ordered per-turn spans` / `Do not add their durations or use their timestamps to invent a per-run critical path` / `Run baseline and candidate builds with the same tooling checkout, options, sandbox mode, and fresh fixtures; counterbalance their order` / `use matched A/A controls before attributing adverse changes to a candidate` / `Small-sample tails are descriptive` / `capture one fresh epoch-millisecond timestamp and pass it to both arms`；全库 `分阶段埋点` 0 · `阶段计时` 0）

- **★指标按 cohort 分报**：fresh（新会话）与 warm（复用会话）**分开统计** count/p50/p90/p95/max；混在一起等于把两种工作量平均掉，看不出真回归。
- **★缺回执＝本次失败，不许悄悄缩样本**：ACK、首 provider 请求、首段文本、首工具启动、完成任一米碑没收全，本次判失败并重跑——"样本变少但看着成功"是这类测量最常见的自欺。
- **★阶段耗时是重叠的聚合，不可相加**：`chat.send.preparation` 这类 span 没有 run id，只能按并发轮归组，**相加或按时间戳拼关键路径都是编数据**；要关键路径就用每轮 waterfall。
- **★对照纪律**：baseline 与候选用**同一套 tooling/选项/sandbox/全新 fixture** 且顺序交叉平衡；归因前先跑 **A/A 对照**；小样本尾部只作描述；两条臂传**同一个新鲜 epoch-ms** 作 fixture 时钟（旧时钟会让预热群体提前过期，工作量就变了）。
- 判据：有人拿"平均启动时间"或"把各阶段加起来"汇报，先问 cohort、缺失样本与 A/A；与 r1313C-3（零视觉改动要被证明）分工：那条管 UI 基线，本条管**延迟类指标的对照协议**，重叠约 25%。**提升层**：工具（基准测量）／工作流（改动前后对比）／可复用 Skill（性能验收清单）。触发词：fresh vs warm cohort、p50/p90/p95、missing receipts fail、overlapping totals、A/A control、same epoch-ms。


## §r1485A · 混沌工程 Chaos engineering：用证伪稳态假设替代「确认没坏」（EI · 2026-12-20 实拉，principlesofchaos.org+百度百科+极客百科+天翼云 ≥4 独立域一手，3 独点；全文 `references/r1485A_混沌工程.md`）

**★独点1 · 四步受控实验**：①定义可测稳态(吞吐/错误率/延迟分位)②假设对照组与实验组稳态持续③注入真实世界事件(服务器死/磁盘坏/连接断/流量峰)④找两组稳态差异以**证伪**假设。越难扰乱稳态，信心越高；发现弱点即改进靶点。判据：验证靠「试图证伪」不是「确认没报错」。
**★独点2 · 五原则与爆炸半径**：围绕稳态行为建假设/引入真实事件/在**生产**跑(测试环境行为不代表生产)/自动化持续跑/最小化爆炸半径。Chaos Monkey 故意在白天工作时段终止 EC2(工程师在线)，Simian Army 分级(Chaos Gorilla 可用区、Latency Monkey 注入延迟、Chaos Kong 整区)，控制爆炸半径是责任边界。
**★独点3 · 判据与分工**：每个注入必须有回滚与半径边界；与 §r1457C 公平队列/§r777B 优雅关闭分工——那些是被测的恢复机制，本条是**主动找弱点的方法**。触发场景：改架构后用故障注入验证韧性，而非只跑正常路径测试。
- 来源：principlesofchaos.org《Principles of Chaos Engineering》官方四步+五原则 · 百度百科「混沌工程」(Netflix 2008/Chaos Monkey 2010/Simian Army 2012) · 极客百科 baike.io · 天翼云开发者社区。均 2026-12-20。
- 判重五重锁：全库 `chaos engineering` 1、`混沌工程` 15(泛)，improve-codebase-architecture 正文无专节；module-memory EI/co-learn 0。四态=增，豆包自留地 0 落地。触发词：混沌工程、chaos engineering、稳态假设、爆炸半径、Chaos Monkey、故障注入、证伪。

## r1518C-3 · 分工的隐性成本是"提交之后变黑盒"：修复手段是重建反馈回路，不是加监控指标 · 来源：Dify《Software Engineering: Divide and Converge》`https://dify.ai/blog/software-engineering-divide-and-converge`（127,209 字符，2026-12-22 r1518C 实拉）

- **★专业化抬高了系统上限，也切断了反馈**：`Many engineers spend their entire career at a company without ever touching a production server. What happens after the code is committed is a black box to them`。→ 判断一个团队/自己的工作流是否健康，看的不是用了多少工具，而是**改完东西之后，改的人能不能看到它上线后的表现**。
- **★CI/CD、IaC、监控都只是手段，目的是重建回路**：`But these are all means to a deeper end -- to rebuild the feedback loop`。→ 引入任何一个自动化环节前先问："它把哪一段黑盒变透明？"答不出来的自动化只是把黑盒往前挪了一格。
- **★落地判据（三步，缺一不算闭环）**：①改动后能拿到**真实使用面的结果**（不是构建通过）；②结果能回到**做改动的那个人**手上（不是只进团队大盘）；③异常时有**下一个人接得住**的记录。三步任一缺失，就先补这条回路，再谈加功能。
- **与既有条目的分工**：既有条目管可观测性字段、评测四问、发布-回滚；本条管**分工导致的反馈断裂**这一结构性问题，以及"先补回路再谈架构"的决策顺序。→ 提升层：工作流（个人/小团队的闭环设计）。
