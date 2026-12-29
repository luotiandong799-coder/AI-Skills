---
name: wb-code-review
description: 对 PR/diff 执行优先级化的严厉代码审查：找结构简化（code judo）、拦文件跨 1k 行与临时分支扩散，输出推定阻断项。适用：审查改动、深度代码质量审计或判能否合入。不适用：生成发布说明（转 wb-release-maintain）或验证构建产物能跑（转 wb-artifact-verification）。
version: 1.17.8
display_name: 严厉代码审查
display_name_en: Harsh Maintainability Review
agent_created: true
module: VI
modules: VI,EI
---

# 严厉代码审查（wb-code-review）

职责单一：**判断这段改动让代码库变好了还是变糟了**，并把"能合"的门槛写成可核对的清单。呈现顺序另见 `wb-release-maintain` 的 r1086C 小节（按审阅价值重排 diff）。

## r1087C · 审查的目标是"删复杂度"而不是"挪复杂度"：code judo、1k 行红线、推定阻断项（来源：GitHub `cursor/plugins`·`thermos/skills/thermo-nuclear-code-quality-review/SKILL.md`（SHA `ac76a2bc88bb2d895e83ab1788aa584a82346cfc`），2026-12-05 r1087C 经 GitHub connector 实拉；逐串命中 `code judo` / `Do not let a PR push a file from under 1k lines to over 1k lines` / `random spaghetti growth` / `thin abstractions, identity wrappers, or pass-through helpers` / `Presumptive blockers` / `Prefer a smaller number of high-conviction comments`）
- **★先找"code judo"：保留行为、让整类复杂度消失**：不是"这里能再干净点"，而是重排后整个分支/模式/层不再需要；目标形态是"事后看像本来就该这么写"。→ 判据：**重构只把代码挪了个位置、读者要记住的概念数量没减少，等于没简化**；宁可推倒重排，也不要精修一个本来就多余的方案。
- **★1k 行是红线：PR 把一个文件从 1k 以下推过 1k，默认要求先拆**：优先抽 helper / 子组件 / 模块 / 局部抽象；只有"结构上确有强理由且拆完仍清晰"才豁免。→ 判据：**文件体积是认知负担的代理指标**；一行行加进去时没人觉得痛，越线后所有人都在里面找不到东西。
- **★散落的一次性条件当设计问题，不当风格问题**：新加的 ad-hoc 分支插进无关流程（"随手一个 if"）要推到专用抽象、状态机、策略对象或独立模块；改完让周围更难推理，即使功能正确也要指出。→ 判据：**"能跑"只是底线**；spaghetti 的代价由下一个改动的人支付。
- **★偏爱直接、无聊、可维护，警惕"魔法"**：薄封装、identity wrapper、透传 helper、隐藏简单数据形状假设的泛型机制，都算质量问题。→ 判据：**抽象要自己挣饭吃**；调用链多一层却没说清任何事，就是纯成本。
- **★类型与边界：`any`/`unknown`/无谓 optional/满屏 cast 是"用静默默认掩盖不清的不变量"**：能显式建模就显式建模，能用共享契约就别用随手对象；靠 fallback 兜住的分支，先问边界该不该写清楚。→ 判据：**每个 cast 都在说"我知道得比你多"**，而没有地方把它记下来。
- **★逻辑放规范层，复用既有 canonical helper**：feature 逻辑漏进共享路径、实现细节穿透 API、放着现成工具不用另造近似品，都按架构漂移处理。→ 判据：**"在我这能用"与"在这个层该有"是两件事**；放错层一次，后面每次改动都要绕过它。
- **★审批门槛写成"推定阻断项"，行为正确不等于通过**：默认阻断——① 有明显 code judo 却保留了成堆偶然复杂度；② 文件跨过 1k 行；③ 新增 ad-hoc 分支把现有流程缠得更乱；④ 把 feature 检查撒进共享代码；⑤ 增加无谓抽象/包装/cast 让设计更绕；⑥ 重复既有 helper 或把逻辑放错层。作者能清楚论证才放行。→ 判据：**"测试都过了"不是审批理由**；把"默认阻断 + 可论证豁免"写下来，审查才不会退化成看心情。
- **★输出按结构优先级排序，宁少勿滥**：结构回归 → 错过的重大简化 → spaghetti/分支膨胀 → 边界/抽象/类型 → 文件大小 → 模块化 → 可读性；有大的结构问题时不要用一堆命名挑刺把版面占满。→ 判据：**十条低价值 nit 会稀释一条真问题**；高置信的少数意见才推得动改动。
- **提升层**：工作流（审查优先级与审批门槛）/ 可复用 Skill（审查清单与话术）。触发词：code judo、1k lines、spaghetti growth、thin abstraction、identity wrapper、presumptive blocker、canonical helper、high-conviction comments。

## r1097A · 阻断项"四件齐"才拦，没有阻断项是合法结论，别把"再找找"当评审（来源：loterio/prumo README 9,576B `862eaf70d0b2`，2026-12-05 r1097A 一手 raw 实拉；逐串命中 `Um achado só bloqueia se trouxer a regra violada, um cenário dentro do modelo, o efeito real e a classe` / `"Nada bloqueia" é um resultado válido` / `Os pedidos premiavam movimento. "Corrija estes N achados" ... "Ache mais" sempre acha mais`）

- **★一条意见要阻断了才叫阻断项，四件必须齐：违反的规则 + 威胁模型内的场景 + 真实影响 + 问题类**：缺任一件降级为建议，不占阻断名额。→ 判据：**只描述现象、说不出违反了哪条规则的意见，一律不算阻断**；"没有阻断项"是合法且应当敢写的结论。→ **提升层**：工作流。触发词：阻断四件、建议降级、没有阻断项。
- **★"再找找"式评审必然持续产出低价值发现**：请求写成"找更多问题"时，评审者总能找到更多（并发/边界代码尤其如此），轮次随之膨胀。→ 判据：**把请求从"找更多"改成"按契约判定是否阻断"，并给每类意见合并计数**；同一类反复出现时转熔断流程，而不是继续收集。→ **提升层**：工作流 / 可复用 Skill。触发词：找更多、评审膨胀、同类合并计数。

## r1102B · "为什么这样写"要查记录不猜代码：引作者原话、标自己的推断、说明记录没回答什么（来源：raw.githubusercontent.com/backnotprop/pstack/main/README.md 33,469B `b8f17c81b840`，2026-12-05 r1102B 一手 raw 实拉；逐串命中 `answers from the record, not the code: the commits and pr discussions that introduced it and each later change, and other sources when that trail is thin` / `cites what the authors wrote, marks its own inferences, and says what the record does not answer`）

- **★解释历史决策时，证据源顺序是"引入它的 commit / PR 讨论 → 后续每次改动 → 记录稀薄时才用其他来源"，不是读现在的代码反推**：代码只呈现"最后长成什么样"，不呈现"当时否掉了什么"。→ 判据：**从代码反推意图，等于用结果给原因编故事**——尤其当代码里有看似多余的兼容分支时，反推几乎必然得出"这是历史包袱"，而真实原因可能是某个已下线平台的约束。输出必须三件套：**引作者原话（不转述成自己的话）／明确标记哪句是自己的推断／明确说记录没回答什么**。第三件最容易被省，但它是防止"考古结论"被当成完整解释的唯一阀门。→ **提升层**：模型（证据纪律）/ 可复用 Skill（考古报告格式）。触发词：为什么这样写、commit 考古、PR 讨论、引作者原话、标记推断、记录没回答什么、不从代码反推意图。

## r1104B · 先写"什么不算发现"，nits 分类归档不占阻断版面；冻结工作树、只审 diff、一轮修完再让新评审复核（来源：raw.githubusercontent.com/mitchell-abbott/stewardkit/main/README.md 19,908B `aae78c7dc934`，2026-12-05 r1104B 一手 raw 实拉；逐串命中 `The Bar` / `7 Items` / `What Is NOT a Finding (Categorized Nits)` / `never one giant nits.md` / `freeze the working tree` / `diff-scoped read-only review` / `fix all kept findings in one round` / `re-review with a fresh reviewer until clean`）

- **★评审输出先分两桶：桶一是"门槛内"七类必须处理（bug / 错误告警 / 绕过安全规则 / 文档与代码矛盾 / 读文档的测试 / 测试-文档缺口 / 可自动化的人工步骤）；桶二是"门槛外"的分类小问题（措辞、格式、风格、推测性覆盖、可选重构），按类别分文件归档，绝不合成一个巨大的 nits.md**：→ 判据：**不先定义"什么不算发现"，评审就会用无限多的低价值项填满注意力**——作者无法判断哪些必须改、哪些可以拒绝；两桶分离后，门槛内可阻断，门槛外可延后且可拒绝，评审才可执行。与 §r1086C"宁少勿滥、按结构优先级排序"的分工：那条管排序，本条管**分类与准入**（什么有资格成为 finding）。→ **提升层**：可复用 Skill（评审分类法）/ 工作流（准入与归档）。触发词：The Bar、七类门槛、nits 分类、不算发现、不合并 nits.md、可拒绝。
- **★复核前先冻结工作树、只审本次 diff；所有保留意见一轮修完，再换一个新评审从头复核，直到干净**：原文的 sweep 是 `checkpoint commit → freeze → diff-scoped read-only review + separate triage → fix all kept in one round → fresh reviewer`。→ 判据：**边改边审会让评审对象一直移动**——评审说 A，作者改 B，下一轮又在看 C，永远收敛不了；冻结 + 只审 diff + 一次修完，把"评审-修复"从对话变成可收敛的循环；换新评审是为了不继承上一轮的假设。与 §r1102B 评审隔离上下文的分工：那条管评审者信息面，本条管**评审循环的时序与收敛条件**。→ **提升层**：工作流（冻结-一轮修-新评审）/ 工具（checkpoint）。触发词：freeze working tree、diff-scoped review、一轮修完、fresh reviewer、直到干净、评审对象漂移。

## r1108C · 双轴评审拆成两个互不可见的并行评审者：规范轴与规格轴分开，避免互相污染（来源：GitHub `mattpocock/skills` README 2026-12-05 r1108C 实拉（Trending 榜第 4，340k stars），逐字 `Two-axis review of the diff since a fixed point: Standards (does it follow the repo's coding standards, plus a Fowler smell baseline?) and Spec (does it faithfully implement the originating issue/spec?), run as parallel sub-agents so neither pollutes the other`）

- **★一次评审只问一个问题，两个问题就分两个 reviewer**：标准轴问"合不合本仓规矩 + 有没有 Fowler 那类坏味道"，规格轴问"是不是忠实实现了原始 issue/spec"。原文明确用 **parallel sub-agents** 跑，"so neither pollutes the other"。→ 判据：**同一个人同时看规范与需求，会拿"实现得挺优雅"去替"需求没实现"开脱，或反过来用"需求就这样"放过烂结构**；两轴分开后各自只对一个判据负责，冲突留给汇总者裁决。汇总时不是取平均，而是**任一轴红即整体不通过**。
- **★评审基线固定在"某个点"的 diff，不是浮动的工作树**：原文是 `the diff since a fixed point`。→ 判据：**必须先钉 base commit（或 tag）再开审**——否则评审者看到的是别人刚改过的内容，结论无法复现；与本文件 §r1104B"冻结工作树、只审 diff"配套：那条讲时序，本条讲**按什么轴切**。
- **★"坏味道基线"要外部化，不靠评审者临场发挥**：标准轴明确带上 Fowler smell baseline 作对照集。→ 判据：**评审清单必须是可指名的条目**（重复代码/过长函数/发散式变化/ shotgun surgery 等），否则每次审出来的"味道"都不一样，横向不可比。
- **提升层**：工作流（双轴并行 + 固定基点）/ 可复用 Skill（两套评审提示词）。触发词：双轴评审、Standards 轴、Spec 轴、parallel sub-agents、neither pollutes the other、fixed point diff、Fowler smell baseline、任一轴红即不通过。
## r1148B · Review Focus：spec 沉默不等于允许崩——列五类"spec 暗示但没任务测过、最可能咬人"的输入，每行给"输入/条件 + 合理预期行为"，并把测试钉进拥有该代码的任务（来源：obra/superpowers《writing-plans》10,053 字符，2026-12-07 r1148B 一手 raw 实拉）

- **原文事实**：`The five input classes or failure modes the spec implies but no task's tests exercise that are most likely to bite a person using this software — one line each, naming the input or condition and the behavior a reasonable person would expect, most likely first.`；`its silence on an input is not permission for that input to break the program`；`for each line, add the test that pins it to the task that owns the code`。
- **原文事实（自审五项，写在计划里自查而非派子代理）**：① spec 覆盖——逐节指到实现它的任务，列缺口；② 步骤扫描——不决定事的行是缺口，签名+测试已定的函数体是转录；③ 类型一致性——`clearLayers()` 与 `clearFullLayers()` 并存是 bug；④ Review Focus 每行有测试；⑤ 比例——计划远长于 spec、代码块占大头 ⇒ 退回签名+测试名+断言。`An empty section means you checked and found none, not that you skipped the check.`
- **判据**：① 评审关注点前置写在计划里一次，不留给评审者临场发挥；② 每条关注点必须有归属任务与钉住它的测试，否则只是担忧清单；③ 空白 Review Focus 只能表示"查过且没有"；④ 自审发现即改，不反复复审。
- 提升层：工作流（评审前置）/ 可复用 Skill（Review Focus 模板）。

## r1218A-1 · 读者负担是两轴：要追几层 + 要记多少可变状态；透传层删掉，状态按阶梯收窄（来源：GitHub `backnotprop/pstack`·`skills/principle-minimize-reader-load/SKILL.md`（SHA `19dd4876d6e92c04caa2729d37ac87ac126d20ed`），2026-12-10 r1218A 本轮实拉；逐串命中 `Reader load is the work a reader must do to understand code` / `two independent axes: layers to trace between the question and the answer, and hidden or mutable state to hold in their head` / `Collapse layers that only forward: wrappers with one caller, adapters with no second implementation, pass-through methods. Inline them.` / `Shrink state scope: returns over mutations, locals over fields, fields over module state, module state over globals. Derive instead of sync.` / `Name an invariant once at the boundary, not in every consumer.` / `can a new reader answer "where does X come from?" and "what can change X?" in under 30 seconds?`）

- **★读者负担拆成两个独立轴，评审时分开放行**：① 从问题到答案要追几层；② 读者脑子里要同时记住多少隐藏/可变状态。只压其中一个轴，另一个轴仍会把代码变得难读。→ 判据：**不要笼统说"这代码复杂"**，要指出是层数多还是状态面大。
- **★只转发不判断的层一律内联**：只有一个调用方的 wrapper、没有第二个实现的 adapter、原样转手的 pass-through method，都是纯成本。→ 判据：**删掉它之后复杂度消失＝透传；复杂度在 N 个调用处重新长出来＝它在挣位置**（与 §r1087C"身份包装/透传 helper 是推定阻断项"同向，本条给出可执行的删除判据）。
- **★状态范围按阶梯收窄：返回值 > 局部变量 > 字段 > 模块状态 > 全局**：能返回就别改写入参，能局部就别升字段，能派生就别双写同步；不变量只在边界命名一次，不要让每个消费者各记一份。→ 判据：**"这个值还能被谁改"的答案越长，读者负担越重**；双写同步是隐藏状态的高发区。
- **★30 秒测试是验收线**：让没看过这段代码的人回答"X 从哪来""什么能改 X"；两问都要在 30 秒内答出。答不出就继续砍层或砍状态，不要靠加注释补救。→ 判据：**注释解释的是读者已经看到的东西，砍层/砍状态才减少他必须记住的东西**。
- **与既有条目的分工**：§r1087C 已把薄抽象、identity wrapper、pass-through helper 列为推定阻断项；本条补**双轴分解、删除判据、状态阶梯与 30 秒验收**，重叠约 35%，独有增量 >65%。
- **提升层**：可复用 Skill（可读性评审透镜）/ 工作流（审查时的删层与收状态动作）。触发词：reader load、layers to trace、hidden state、mutable state、one-caller wrapper、no second implementation、pass-through method、returns over mutations、derive instead of sync、where does X come from、what can change X、under 30 seconds。

## r1218C-1 · 同一纠正出现两次就把它变成“下一次不可能再犯”的结构约束（全文见 references/knowledge-base.md）
## r1221A-2 · 小 diff 的爆炸半径：先找“它之所以安全的那一个事实”（全文见 references/knowledge-base.md）
## r1249B-1 · 复核要有"基线"：按内容指纹增量、已登记缺陷不重复报也不阻断合并（全文见 references/knowledge-base.md）
## r1278A-2 · 告警靠指纹跨运行认人、靠 category 与既有扫描器并存（全文见 references/knowledge-base.md）
## r1314A-1 · Git 扫描安全与失败重跑纪律：ref×tree 扇出不算诊断（全文见 references/knowledge-base.md）
## r1315A-1 · 公开面纪律：测试的方便不许冻成公开承诺，出口键全仓一个含义（全文见 references/knowledge-base.md）
## r1316A-2 · 边界审查四问：不变量只能原主执行，跨 owner 改动要解释四件事（全文见 references/knowledge-base.md）
## r1316C-1 · PR 评审四纪律：模板段填全、失败留在验证记录、本仓不要求 UI 截图（全文见 references/knowledge-base.md）
## r1317C-2 · 搬代码要带走的六样东西：事务、顺序、幂等、状态寿命、回调时序、副作用单一（全文见 references/knowledge-base.md）
## r1318C-1 · 规则本身要可执行：五问齐全、描述一句话说行为、正文唯一源（全文见 references/knowledge-base.md）
## r1419A-1 · 双轴评审：Standards 与 Spec 分两个并行子代理（全文见 references/knowledge-base.md）
## r1446C-3 · 注释审查按"会不会让人形成错误心智模型"分类：文件头注释不是唯一盲区（全文见 references/knowledge-base.md）
## r1450C-1 · 入口断言不是契约：审查要把"客户端能否自行校验"作为一等判据（全文见 references/knowledge-base.md）
## r1465B-3 · 按轨迹排序grep命中：已读降权可省六成成本（全文见 references/knowledge-base.md）
## r1467C-2 · 完成判定要换厂商，且真正的弱项是停不下来：三分之二轮次发生在实现已接受之后（全文见 references/knowledge-base.md）
## r1469B-1 · 评审先取意图再读 diff，结论落到行级（全文见 references/knowledge-base.md）
## r1500A-3 · 代码评审按运行流走而不是按 diff 顺序：一次一步、先路由再改（全文见 references/knowledge-base.md）
## r1523B-2 · 工具输出要自带"可定位"的形状：给 file:line、以（全文见 references/knowledge-base.md）
## r1534C-1 · 审查不能全靠语言驱动：选文件、打包、规则匹配这些"不许出错"的步骤交给工程（全文见 references/knowledge-base.md）
## r1537B-2 · 自动评审要跑在"有权限的一端"，被评审的一端拿不到凭据也拿不到宿主工具（全文见 references/knowledge-base.md）
## r1559B-1 · 评审里"必须不出错"的环节要沉成确定性工程，模型只做动态决策（全文见 references/knowledge-base.md）
## r1559B-2 · 大改动集的覆盖靠"捆扎 + 一桶一子 agent"，不靠叮嘱模型别漏（全文见 references/knowledge-base.md）
## r1570A-2 · 异步化三反模式：Promise 包装不解除阻塞、写后必须 await（全文见 references/knowledge-base.md）
## r1613A-2 · 优化 PR 快路径四问：命中先校验、保守剪枝 exact 复核、结构异常回退、协议协商双读（全文见 `references/knowledge-base.md` §r1613A-2；提升层：工作流／可复用 Skill）

## r1618A-1 · 单事件循环上的同步 I/O、无界 CPU 与可取消线程是 PR 阻断项（全文见 references/knowledge-base.md）
