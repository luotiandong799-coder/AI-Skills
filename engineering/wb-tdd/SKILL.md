---
name: wb-tdd
description: 测试先行的红-绿循环：先与用户确认测试缝（seam），只在公开接口上写行为测试，拒绝实现耦合、同义反复与"先写全部测试再写实现"的横切；一次一个垂直切片，重构留给评审阶段。用于新功能、修 bug 要先有失败测试、或用户提到 TDD / 红绿重构 / 集成测试时。
version: 1.6.8
display_name: 测试先行
display_name_en: Test-Driven Development
agent_created: true
module: EI
modules: EI
---

# TDD（测试先行）

TDD 是 **红 → 绿** 的循环。本技能不重复"先写测试"这句口号，只定义让这个循环产出**值得留下的测试**的规则：什么是好测试、测试写在哪、哪些反模式必须拒绝、每一轮怎么走。每条规则在每一轮都适用——写之前和写的过程中查，不是写完再补。

## 一、先定缝，再写测试

**缝（seam）** 是你能从外部观察行为的公开边界：接口、命令、HTTP 路由、组件 props。测试只住在缝上，永远不伸手进内部。

- **缝要先确认再写**：动手前把"这次测哪些缝"写下来并与用户核对；未经确认的缝不写测试。测不完所有东西，先定缝才能把测试预算花在关键路径和复杂逻辑上，而不是每个边角。
- **每个缝写一行"能抓到什么 / 漏掉什么"**：例如"下单接口——能抓金额与库存校验，漏掉并发竞争"。没有这行说明还没想清这个缝值不值得测。
- **测试名用领域语言**：仓库有 `GLOSSARY.md` 先读，让测试名和接口词汇跟项目一致；测试读起来应该像一条规格——"用户能用有效购物车结账"，而不是"test_checkout_2"。

→ 判据：**测试在内部结构上，重构就红；测试在缝上，行为不变就绿**。**提升层**：工作流（测试预算分配）/ 可复用 Skill（缝清单格式）。

## 二、三种必须拒绝的测试

- **实现耦合**：mock 内部协作者、直接测私有方法、或绕过接口去查数据库/文件来断言。识别信号只有一个——**重构后行为没变，测试却红了**。这类测试把实现细节钉死，让重构付出假成本。→ **提升层**：模型（测试有效性判断）。
- **同义反复**：期望值用与被测代码相同的算法算出来（`expect(add(a,b)).toBe(a+b)`、同样方式手推的快照、常量断言自己等于自己），构造上必然通过，永远不可能与代码分歧。期望值必须来自独立真源：已知正确的字面量、手算样例、规格文档。详细形态见 `wb-execute-discipline` 的"最需要警惕的是同义反复"条，本条只负责在 TDD 循环里拦住它。→ **提升层**：模型（断言独立性）。
- **横切切片**：先把所有测试写完，再统一写实现。批量测试验证的是**想象出来的行为**——测的是形状不是用户行为，等实现完才发现测试对真实变化不敏感。改用**垂直切片**：一个测试 → 一个最小实现 → 下一轮，每个测试都是回应上一轮所学到的**曳光弹**。→ **提升层**：工作流（切片顺序）。

## 三、循环规则

1. **红先于绿**：先写会失败的测试，再写只够让它通过的最小代码；不提前为未来测试铺路，不加投机功能。
2. **一次一片**：一轮只碰一个缝、一个测试、一个最小实现。
3. **重构不属于这个循环**：重构归评审阶段（见 code-review 类流程），不塞进红→绿之间；把重构混进来会让"这轮到底在验证什么"失焦。

## 三·五、用两次假想改动验收每个测试（r1217C-2）

来源：GitHub `backnotprop/pstack`·`skills/principle-test-behavior-not-implementation/SKILL.md`（SHA `094b9427aa64294afd64d83e9495a5ee303631e0`），2026-12-10 r1217C 本轮实拉；逐串命中 `A test is a claim about what users of the code can observe through its interface` / `Private helpers, internal call order, and intermediate data are implementation` / `Break the behavior ... If the test still passes, it proves nothing` / `The usual causes are a loose assertion, an expected value computed by the code under test, and an assertion on data the test built itself` / `Change the internals and keep every observable result. If the test fails, it is pinned to the implementation` / `Keep a test that catches the first edit and survives the second` / `derive the expected value from the requirement` / `What an external service receives is behavior. A call to an internal helper is not` / `Pair "this never happens" with a case where it does happen` / `Assert the error type that callers branch on, not the message`；与既有“实现耦合/同义反复”重叠约 50%，本条补**正向验收判据与三类假通过成因**）

- **★每个测试都要过两次假想改动**：①**破坏行为**（错误值、跳过或重复副作用）——测试必须红；②**只改内部**且所有可观察结果不变——测试必须仍绿。→ 判据：**只过②不过①＝证明不了任何事；只过①不过②＝把实现钉死**；两条都过才留下，其余改写或删除。
- **★三类“假通过”必须点名**：断言太松（只查 truthy/只查长度）、**期望值由被测代码自己算出来**、**断言在测试自己构造的数据上**。→ 判据：期望值必须**从需求/规格独立推导**，不能用被测实现重算一遍。
- **★可观察面按“调用方能看到什么”划**：返回值、错误、可读回的状态、对外部系统的效果都是行为；私有 helper、内部调用顺序、中间数据是实现。→ 判据：**外部服务收到了什么是行为，调用内部 helper 不是**；测试通过公开接口、用具体输入驱动。
- **★否定断言要配正例，错误断言要断类型**：“这件事永远不会发生”必须配一个它确实发生的用例；错误断言断**调用方会分支的错误类型**，不断 message 文案。→ 判据：**只测“不会发生”无法区分“逻辑正确”与“根本没走到”**。
- **提升层**：模型（测试有效性判断）/ 可复用 Skill（两次改动验收清单）。触发词：test behavior not implementation、two imagined edits、break the behavior、change the internals、loose assertion、expected value computed by the code under test、pinned to the implementation、derive from the requirement、error type not message、never happens pair。

## 四、交付前自检

- [ ] 每个测试都能指出它守的那个缝，且缝已确认
- [ ] 没有 mock 内部协作者、没有测私有方法、没有旁路断言
- [ ] 期望值有独立来源，不是把实现重算一遍
- [ ] 是按"一测一实现"推进，不是先写一叠测试
- [ ] 重构没有被塞进红绿循环

来源：GitHub `mattpocock/skills`·`skills/engineering/tdd/SKILL.md`（SHA `01eadaa34e7c9a63a67d6dc3cce1cc81b0e49985`），2026-12-04 r1081C 一手实拉；逐串命中 `Tests verify behavior through public interfaces, not implementation details` / `Test only at pre-agreed seams` / `give each proposed seam a one-line note on what it catches and what it misses` / `The tell: the test breaks when you refactor but behavior hasn't changed` / `Tautological` / `Expected values must come from an independent source of truth` / `Horizontal slicing` / `Work in vertical slices instead: one test → one implementation → repeat, each test a tracer bullet` / `Red before green` / `Refactoring is not part of the loop`。

触发词：TDD、红绿重构、test-first、seam、测试缝、public interface、implementation-coupled、重构就红、tautological、期望值独立来源、horizontal slicing、vertical slice、tracer bullet、先写测试再写实现。

## r1255B-2 · 重写/重构的完成态是"与原件逐例行为相同"，不是"测试全绿"：先录原件、再判移植体，且禁止把录制答案回填（来源：GitHub `erkamyaman/rust-anything`·`README.md`（SHA `a75cf35bd173067046adc24388178fb375553b61`，2026-12-12 r1255B 经 GitHub MCP 实拉；README 自述 15.5K stars；逐串命中 `record runs the original ... saves what each call returns, throws and prints` / `every recorded case matches` / `the check for recorded answers pasted into the port` / `record --from-tests` / `--pin-clock` / `selftest ... check that diff and gate refuse each` / `cases --minimize` / `Error messages are ignored by default`））

- **★先录原件、再写移植体**：在生成输入与真实用例上记录原实现"返回什么、抛什么、打印什么"，逐例重放比对移植体，**每条一致**才算完。→ 判据：**自己另写断言只能证明"我认为它应该怎样"，录制才能证明"它实际怎样"**；改旧代码/换实现前，第一步是把现有行为变成可重放的语料，而不是先动刀。→ **提升层**：工具（record/replay）/ 工作流（先录后改）。
- **★门禁是合取不是析取**：行为逐例一致 **且** 格式化/静态检查/原有测试/unsafe 检查/桩检查全过 **且** "没有把录制答案直接粘进实现"的作弊检查过——任何一项单独通过都不算完。→ 判据：**"能编译""测试绿"是最低门槛，不是完成**；门禁要能同时拦住"行为变了"和"抄答案"。→ **提升层**：工具（gate）/ 可复用 Skill（完成定义清单）。触发词：done means same behavior、gate、行为一致、抄录制答案、pasted answers。
- **★用例从原件自己的测试里录，并把时钟与随机固定**：跑既有测试套件并记录它对被测单元的每次调用（`record --from-tests -- npx jest` / `pytest`）；日期、随机相关代码用 `--pin-clock` 在两侧固定时钟与随机，否则跨实现不可比。→ 判据：**现成测试套件是最真实的行为语料**，比手写用例便宜且覆盖更贴近调用方。→ **提升层**：工具（from-tests/pin-clock）/ 工作流（复用测试当语料）。触发词：from-tests、pin-clock、时钟固定、随机固定、用原测试当用例。
- **★验证器要自证：往沙盒里种错误移植体，确认门禁逐个拒绝**。→ 判据：**没被"故意错的样例"验过的门禁，不知道它到底拦什么**；每次改门禁逻辑，先跑一遍"种错→应拒"清单，全部拒绝才算门禁有效。→ **提升层**：工具（selftest）/ 可复用 Skill（门禁自证流程）。触发词：selftest、种错验证、门禁自证、验证器有效性。
- **★用例要能减，错误信息要显式选比**：`cases --minimize` 列出不增加新覆盖的冗余用例；错误消息默认不比较，要比就加 `--messages` 并在之后每次 diff/gate 都保持。→ 判据：**用例数量不等于覆盖**，冗余用例只增加跑批时间；而"错误类型对、消息不比对"是默认口径，报结论时要写明口径。→ **提升层**：工具（cases/--messages）/ 工作流（用例治理）。
- **★用新输入补录不到的分支，用改动检测看原件漂移**：录制只覆盖跑过的输入，需另跑一轮新输入比对两侧找出录制没覆盖的差异；原件若在改，重放录制并列出"现在答得不一样"的用例，CI 每次 push 都跑门禁。→ 判据：**一次录制是快照，持续等价靠"新输入 + 漂移重放"两件事**。→ **提升层**：工作流（持续等价）/ 工具（fuzz/drift）。触发词：补录不到、fuzz、drift、原件漂移、持续等价。

## r1280A-2 · 自适应跳过测试的前提是"文件级执行证据"：缺依赖记 null 不等于空影响集，缓存身份不兼容按缺失算（来源：OpenClaw 官方《Adaptive CI experiments》`https://docs.openclaw.ai/ci/adaptive-testing`，56,217 字符清洗正文，2026-12-13 r1280A 实拉；逐串命中 `Adaptive CI needs file-level execution evidence before it can safely skip tests` / `Missing or ambiguous dependency entries stay null ; they do not mean an empty impact set` / `A cache shared across incompatible runtime or pool identities is treated as missing` / `It does not copy test titles, errors, or log text` / `The pilot never skips a test or changes a required check`）

- **★先有"谁跑过、盖到哪些文件"的证据，才允许谈跳过**：`Adaptive CI needs file-level execution evidence before it can safely skip tests`。→ 判据：没有文件级执行记录时，"这次没改到那块"只是猜测；观测期只收集不改路由（`The pilot never skips a test`），先攒证据再谈省时间。
- **★缺依赖 ≠ 无依赖**：`Missing or ambiguous dependency entries stay null ; they do not mean an empty impact set`。→ 判据：**null 是"不知道"，不是"空集"**；把 null 当空集，会把真正受影响的文件排除出候选，这是最危险的一类误判。报告里必须把"无依赖"与"依赖未知"分成两列。
- **★缓存身份不兼容一律按缺失算**：`A cache shared across incompatible runtime or pool identities is treated as missing`。→ 判据：跨运行时/跨池复用缓存前，先比对**配置摘要、锁摘要、环境摘要**；三者任一变了就当没缓存，别拿旧结果冒充本次执行。
- **★证据包只带身份与结果，不带标题/报错/日志**：`It does not copy test titles, errors, or log text`。→ 判据：导出件只留仓库相对源身份、计数、结果、耗时、依赖树；标题、异常文本、原始日志不进包——既降体积，也降泄露面。
- **与既有条分工**：`r1217C-2` 管测试有效性（两次假想改动）、`r1255B-2` 管录制重放等价；本条管**跳过/选测的证据前提与"未知"语义**，重叠约 25%。
- **提升层**：工具（执行证据导出与缓存身份）／工作流（跳过前置门禁）。触发词：file-level execution evidence、null ≠ empty impact set、configDigest/lockDigest/environmentDigest、incompatible runtime or pool、observation export、pilot never skips。

## r1292C-2 · 想"跳过测试"先拿证据：null 不是空集、身份要冻结、超限宁可降级不许编（来源：OpenClaw `ci/adaptive-testing` 正文 27,436 字符，2026-12-13 r1292C 实拉；逐串命中 `cannot rewrite that frozen identity` / `version-2 observation payload` / `Each observed invocation uses a fresh Vite cache directory` / `Missing or ambiguous dependency entries stay null`；全库 `cannot rewrite that frozen identity` 0 / `version-2 observation payload` 0 / `Each observed invocation uses a fresh Vite cache directory` 0）

- **★跳测的前置是"文件级执行证据"，不是"看起来没改"**：自适应 CI 需要 file-level execution evidence 才能安全跳过；观察导出器**只读既有 reporter 日志**，不执行测试、不改路由、也不为必需检查提供证据；导出只含仓库相对的源身份、计数、结果、耗时、依赖，**不复制测试标题、错误与日志文本**。→ 判据：**证据链要能指到"哪个文件跑过、结果如何"**；拿"提交信息里没提到"当证据，是最常见的漏测来源。
- **★null 不等于空集**：`Missing or ambiguous dependency entries stay null`——它们**不表示"没有受影响文件"**；生成目录（如 worker 产物）下的依赖也一律导 null，历史图同样按 unknown 处理，于是这些文件继续留在 shadow 候选集里，直到有编译期投影可用。→ 判据：**"我没查到"必须与"我查到没有"分开编码**；把两者都写成空数组，选择器就会安心跳过该跑的东西。
- **★身份在运行开始就冻结，运行中改配置也改不动它**：run-start 回调先写一份**不完整导出**（`preExecution` 记下 checkout/配置身份与调用清单、结果 unknown、无依赖），完成时原子替换成终态并**保留那份快照**；执行期间改配置或 include 文件**不能被写回那个冻结身份**；终态缺失时，那份不完整快照仍可上传。→ 判据：**给证据打时间戳身份，而不是用"事后配置"解释"当时行为"**；否则同一份日志会被两套配置各解释一遍。
- **★超限时逐级降级，但绝不编依赖**：先换 version-2（共享 `dependencyPaths` 表 + 整数引用），仍超限就只保留终态与冻结快照、**把所有依赖置 null 并告警**，缺图时选择必须走保守策略。→ 判据：**降级要保"结论"、弃"精度"，且弃了要说出来**；悄悄用空集替代，等于把"证据缺失"翻译成"不用跑"。
- **★每次观测用全新缓存目录**：`Each observed invocation uses a fresh Vite cache directory`——这防住了依赖记录在配置/运行时之间串味，代价是优化器与 transform 缓存身份变化；所以要比较**成对作业的总耗时**（含冷缓存与产物上传），且 `capturePreparationMs` 不含最终序列化、文件写入与缓存未命中，**它不是完整采集开销**。→ 判据：**为了隔离而牺牲的性能，必须单独计价**；不然"采集很便宜"会成为一句自我安慰。
- **★观测身份只覆盖"声明过的输入"**：配置身份哈希的是原生配置依赖与生效设置，环境身份哈希的是显式白名单与 include 文件内容；文档自己写明——**这是观测身份，不是"所有环境输入都已覆盖"的承诺**，导出缺失仍是数据缺口。→ 判据：**可信度声明要连带写出它的边界**；说"已哈希环境"而不说"白名单内"，会被当成全环境等价。
- **与 `wb-tdd` 既有「红-绿-重构」「测试要能失败」条分工**：那些管单个测试怎么写；本条管**"允许不跑"的取证与降级纪律**，重叠约 20%、独有增量 >75%。
- **提升层**：工作流（选择性执行的取证门槛）／工具（观察导出与降级链）／可复用 Skill（跳测检查单：文件级证据 → null≠空集 → 冻结身份 → 逐级降级并告警 → 隔离成本单独计价 → 声明边界）。触发词：adaptive CI、file-level evidence、stay null、preExecution、frozen identity、version-2 payload、fresh cache。

## r1307C-3 · 先写"胜利条件"的 E2E：一条 happy + 至少一条失败路径，按能力门控而不能静默跳过（来源：GitHub `firecrawl/firecrawl`·`AGENTS.md`，SHA `93f2a1d39a7a5eeba69a28a10e7e25433506d3b1`，2026-12-14 r1307C 实拉；逐串命中 `Write some end-to-end tests that assert your win conditions` / `1 happy path` / `1+ failure path(s)` / `E2E ... is always preferred over unit testing` / `gate tests in the following manner` / `If it requires fire-engine: !process.env.TEST_SUITE_SELF_HOSTED` / `Don't try to pnpm start manually`；与既有「允许不跑」取证纪律重叠约 35%、独有增量 >60%）

- **★先写测试，断言的是"胜利条件"**：动手实现之前先写下"这次改动达成后，用户能看到什么"，测试直接断言那个可见结果（E2E 优先），而不是断言内部函数或实现细节。→ 判据：**说不出胜利条件的改动，还没想清楚要做什么**。
- **★最小测试集是"1 happy + ≥1 failure"**：一条正常路径，至少一条失败路径；只有当存在**代码路径显著不同**的多条正常路径时才多加。→ 判据：**没有失败路径的测试只证明了好天气**。
- **★按能力门控，不静默跳过**：测试要声明自己需要的能力（例如"需要专有抓取引擎""需要 AI key"），在不具备该能力的配置下**由条件判定不进入**，而不是跑挂、也不是标个 skip 混进绿色。→ 判据：**"skip"会让绿灯说谎，条件门控让"没能力就不算这轮的成绩"**。
- **★E2E 优先于单测**：跨组件/跨进程的真相只有端到端能证；单测留给纯函数与边界。
- **★环境一次起好，不手工逐个 start**：用项目提供的 harness（起 API + worker + 依赖）跑测试；手工起服务再跑，等于把环境差异当测试失败。
- **★落地**：每个改动先写"胜利条件"一句话 + 两条 E2E（happy/failure）+ 能力门控装饰；本地只跑相关用例，全量交给 CI。
- **提升层**：工作流（测试先行与门控）／可复用 Skill（胜利条件测试单）。触发词：win conditions、1 happy path、failure path、E2E over unit、gate not skip、harness、TEST_SUITE_SELF_HOSTED。

## r1308B-3 · CI 用“真执行器 + 假模型”：真 worker 与真 headless 浏览器，模型换脚本替身，绝不调付费 API（来源：GitHub `browser-use/browser-use`·`AGENTS.md`，SHA `4c296e9ab68ff251e6f088f135a3e360acb45842`，2026-12-14 r1308B 经 GitHub MCP 实拉；逐串命中 `Tests use a real REPL worker and a real headless Chrome, and a scripted FunctionModel instead of a provider` / `Never call paid APIs or create cloud browsers in tests; mock the cloud HTTP calls` / `tests/ci -m "not chrome"`；全库 `假模型` 0 / `FunctionModel` 0）
- **★真执行器 + 假模型**：执行链路（worker、headless 浏览器）用真的，模型调用换成脚本化替身（固定输出）——测的是接线与执行，不是模型聪不聪明。
- **★测试不许烧钱**：不调付费 API、不建云资源，云调用一律 mock；用标记（如 `not chrome`）把依赖外部二进制的用例分出单独矩阵。
- **★每条 bug 一个回归用例、修前必红**：先让它失败，再修；没红过的回归用例不算证据。
- **与既有条分工**：既有条管“胜利条件 E2E 与能力门控”；本条管**替身模型与零外部成本的分层跑法**。重叠约 30%。→ **提升层**：工作流（测试分层）／工具（mock 边界）。

## r1310A-3 · 测试的三条防腐：不为换绿缩被测面、抖动至少跑三次、只在自己的工作目录写（来源：同上 `docs/behavioral-evals.md`，SHA `823be20bf9372dce9ecb28aaf4739de6b701b409`，2026-12-14 r1310A 实拉；逐串命中 `Never override settings.tools.core to limit tools. Evals must run against the default toolset` / `Deflake: Run your eval at least 3 times locally to verify it does not fail due to model variance` / `Does not write to files outside rig.testDir` / `Restricting core tools` 列为 anti-pattern）

- **★不许改被测面来换绿**：把核心工具集缩到"能过的那几个"，等于自己出题自己判分；被测的必须是默认配置。
- **★抖动与失败要分开**：非确定性系统里跑一次挂就判失败是误判——本地至少 3 次，稳定通过才算通过，稳定挂才去修。
- **★写出边界写死**：只在自己的测试目录里落文件，越界写会把上一轮残留当成本轮结果。
- **与既有条分工**：既有"能力门控不 skip""假模型 + 真执行器"管环境与成本；本条管**测试诚实性**（被测面不可改、抖动判据、写入范围），重叠约 30%。
- **判据**：一次为过测试而改的配置，都会让下一次绿灯失去意义。→ **提升层**：工作流（测试诚实性）／工具（沙箱化写入）。触发词：default toolset、deflake 3 runs、testDir 边界、不许改被测面。

## r1313B-1 · 测试留存的四条判据：默认不写，留下必须回退即红、期望硬编码、最便宜层、规模匹配（来源：GitHub `stablyai/orca`·`docs/agents-md-refs/test-antipatterns.md`，SHA `b9816da026ca689922776b96b157bb50003b296a`，2026-12-14 r1313B 经 GitHub MCP 实拉；逐串命中 `Default to no test: prove a change by running it` / `The suite is deliberately small` / `Keep a test only if it fails when your change is reverted` / `its expected values are hardcoded (not computed by production code)` / `it lives at the one cheapest layer that owns the behavior` / `its size matches the change (a one-line fix gets about one case)`；全库 `回退即红` 0 / `最便宜层` 0 / `规模与改动匹配` 0）

- **★默认是不写测试，先用「跑一遍」证明改动**：套件刻意保持很小（安全、线格式、数据完整性、并发不变量、少数 golden E2E 旅程），新增测试需要一个理由。→ 判据：**说不出这条测试守住哪个会被回退破坏的行为，就别加**。
- **★留存四判据，缺一条就删**：① 改动被回退时它必须变红；② 期望值硬编码，**不能由生产代码算出来**；③ 落在拥有该行为的**最便宜那一层**；④ 规模与改动匹配——一行修复大约一个用例。→ 判据：四条里任何一条答不上，这条测试就是在给未来加维护费。
- **★「最便宜层」优先于「最像用户的层」**：同一契约只在真正拥有它的那一层测一次，不在共享层/IPC/渲染层/移动端/CLI 各测一遍。→ 判据：**改一处要改五个测试文件，说明契约被复制了五份**。
- **与 `r1307C-3`／`r1310A-3` 分工**：那两条管 E2E 胜利条件与防抖防腐；本条管**是否该存在这条测试**的门槛，重叠 <25%。
- **提升层**：工作流（测试准入）／可复用 Skill（四判据问句）。触发词：default to no test、fails when reverted、hardcoded expected、cheapest layer、size matches the change。

## r1313B-2 · 测试反模式清单：十六类「看着在测、其实没测」的写法（来源：GitHub `stablyai/orca`·`docs/agents-md-refs/test-antipatterns.md`，SHA `b9816da026ca689922776b96b157bb50003b296a`，2026-12-14 r1313B 经 GitHub MCP 实拉；逐串命中 `Reimplement production logic, or use it as the oracle` / `Assemble production pieces ... instead of calling the real entry point` / `Assert nothing meaningful: expect(true)` / `Assert only mock calls, mock-supplied values` / `Claim pixel, layout, or interaction coverage from static markup, happy-dom/jsdom` / `Re-test one contract per layer` / `Cartesian it.each` / `Copy inventories, manifests, exports, strings, registry lists, or counts` / `Assert copy or translations` / `Pin constants, defaults, versions, or schema values` / `Test third-party behavior` / `Count internal work ... or assert wall-clock timing` / `Reach into private state` / `Check persistence at a path the code never writes` / `Wait on real time or networks instead of fake clocks`；全库 `it.each` 2 / `私有状态` 11 / `空断言` 6，均无本清单的分类学）

- **★以生产代码当 oracle＝自我循环**：`expect(out).toBe(buildX(input))` 两边同一个实现，改坏了一起坏。→ 判据：**期望值必须来自规格/录制/手算，不能来自被测实现**。
- **★只断言 mock 等于只测自己的假设**：断言 mock 被调用、断言 mock 返回值、断言测试自己搭的 fixture；顺序无关时还去查 `mock.calls[i][j]`。→ 判据：**把 mock 全换成空实现，这条测试还过，它就是假的**。
- **★空断言与「未触发的输入」都算没测**：`expect(true)`、孤立 `toBeDefined()`、`expect(a || b)`、未固定的 `toThrow()`；以及 `it.each` 里那些改变不了任何行为的规模参数（1e3/1e4）和代码从没读过的字段。
- **★静态标记不能宣称像素/布局/交互覆盖**：从 HTML 标记、`happy-dom`/`jsdom`、或 Tailwind/`data-slot` 类名推断"布局对/交互对"。→ 判据：**要断言视觉就得有真渲染出的帧**。
- **★复制清单与计数是最快的腐化**：把注册表、manifest、导出项、字符串表、`registry.size).toBe(50)` 抄进断言；钉常量/默认值/版本/schema 值；断言文案与翻译。→ 判据：**清单会变，测试只会变红**；改成断言"能力存在"而不是"数量等于 N"。
- **★别测第三方，别数内部工作量**：Radix 焦点、zustand selector、zod、i18next 的行为不归你测；用 `String.prototype` 探针/Proxy 计数/读预算/墙钟计时来证明性能，全部不合格（性能只走下面的 perf contract）。→ 判据：**测别人的库＝把上游 bug 记在自己账上**。
- **★摸私有状态与测不存在的持久化都无效**：`obj['x']`、`*ForTests()`、测试专用子类；查一个代码从不写入的路径，或查能力开关而不查真实投递。
- **★等真实时间/网络＝不确定源**：用假时钟，不用 sleep 与真实请求。
- **★同一契约不在每层重测，参数化不做笛卡尔积**：`it.each` 不要做笛卡尔积，也不要在参数化体里分支，一个行为一个用例。
- **与既有「拒绝实现耦合/同义反复」条分工**：那条给原则，本条给**可逐条勾选的反模式清单**，重叠约 40%，独有增量（mock-only、静态标记宣称覆盖、复制计数、per-layer 重测、私有状态、假时钟）>60%。
- **提升层**：工具（评审时逐条勾）／可复用 Skill（十六类反模式清单）。触发词：oracle、mock-only assertion、expect(true)、static markup coverage、registry.size、pin constants、third-party behavior、count internal work、private state、fake clocks。

## r1313B-3 · 性能契约独立成文件：命名事故、层内计数、硬编码阈值、秒级假时钟、文件外禁数（来源：GitHub `stablyai/orca`·`docs/agents-md-refs/test-antipatterns.md`，SHA `b9816da026ca689922776b96b157bb50003b296a`，2026-12-14 r1313B 经 GitHub MCP 实拉；逐串命中 `The only tests allowed to count work` / `lives in a *.performance.test.{ts,tsx,mjs} file` / `pnpm test:perf:contracts` / `names, in a comment, the incident it guards (PR number)` / `fails when that fix is reverted (show it in the PR)` / `counts operations at the layer that owns the behavior` / `against hardcoded values, and never wall time` / `runs in seconds, with fake clocks` / `No test outside those files may count work` / `a perf contract may not test third-party behavior, reach into private state, or use test-only subclasses`；全库 `perf contract` 0 / `performance.test` 1（零散））

- **★「数工作量」只允许一种测试**：性能契约单独放在 `*.performance.test.*`，由独立 config 与 CI job 选择；其他任何测试都禁止数操作次数。→ 判据：**在普通单测里加计数器，就是让测试变成性能哨兵**。
- **★契约必须自证来历**：注释里写清它守住哪次事故（PR 号），并在 PR 里展示**把对应修复回退后它确实变红**。→ 判据：**说不出守住哪次事故的性能测试，是给未来随机变红**。
- **★在拥有该行为的层计数，且对硬编码值**：计"发出的帧数/存储发布次数/本进程监听器注册数/被准入的启动数"，绝不用墙钟毫秒。→ 判据：**墙钟阈值在 CI 机器上必然抖**。
- **★秒级完成 + 假时钟**：性能契约要能在几秒内跑完，且用假时钟推进，不 sleep。
- **★边界同样适用**：性能契约也不许测第三方行为、摸私有状态、用测试专用子类；老的按名列入 config 的回归测试不享受豁免。
- **与 `wb-tdd` 既有「抖动至少跑三次」条分工**：那条管模型随机性；本条管**性能断言的形态与准入**，重叠 <15%。
- **提升层**：工具（可机器执行的 perf 门）／工作流（事故驱动契约 + revert 演示）。触发词：perf contract、*.performance.test、pin the incident PR、count frames sent、hardcoded threshold、never wall time、fake clocks。

## r1314A-2 · CI 测试预算制：慢于 1 秒的真时钟必须登记昼夜套件或就地注释，禁"读文档断言措辞"的假测试（来源：GitHub `paperclipai/paperclip`·`rules/test-budget.mdc`，SHA `10c3a5e7cc45e97b33414ea804dcdeb365403e91`，2026-12-14 r1314A 经 GitHub 工具实拉全文；逐串命中 `No unbudgeted real-clock sleeps over 1 second in PR tests` / `nightly-only-suites.json` / `// test-budget:allow-sleep: <reason>` / `No brittle static prose-grep tests` / `readFileSync` / `Extend existing owner suites instead of adding tiny standalone embedded-Postgres files` / `Never demote suites covering ... approval gates, budget hard-stops` / `node scripts/check-test-budget.mjs`；全库 `nightly-only` 0 / `prose-grep` 0 / `owner suite` 0）
- **★预算是"超时即需许可"而非"超时即禁止"**：PR 测试禁用 >1s 的 `setTimeout`/`delay`/`page.waitForTimeout`，改假时钟、条件等待或直接调服务；确需真时钟（幂等超时、socket deadline）就在该行写 `// test-budget:allow-sleep: <理由>`，让它带着代价进评审。
- **★慢套件分仓不删**：soak、lease-expiry、重启恢复、保留清扫、压测登记到 `nightly-only-suites.json`，只在 master/发布验证/本地全量跑，不挡普通 PR。→ 判据：**慢不是罪，"悄悄拖慢每个 PR"才是**。
- **★禁"读文档断言措辞"**：用 `readFileSync` 读 markdown/skill 散文/tsx 只为断言某句话存在的测试，是脆弱且零信号的假测试；只有安全/授权/安全静态守卫可豁免。
- **★优先扩写"拥有该行为的套件"**：新增 ≤80 行、只为一条回归就起独立内嵌 Postgres 的文件，等于每文件付一次 worker 导入、转译、建库成本；确需进程/环境隔离时注释 `// test-budget:allow-standalone-db: <理由>`。
- **★控制面不变量永不降级**：公司隔离、看板/代理授权、原子检出、单负责人、审批闸、预算硬停、变更审计、密钥/CSRF/脱敏、遥测契约——这些套件不许挪进昼夜名单换速度。
- **★预算要有机检**：`check-test-budget.mjs`（`--base`/`--files`）校验昼夜名单完整性并对新改测试文件执行上述规则；评审按这五条直接 flag。→ 判据：**没有脚本的预算只是口号**。
- **分工**：`r1313B-3` 管性能契约的形态与准入；本条管**普通功能测试的时间/形态预算与名单治理**，重叠约 25%。→ **提升层**：工作流（CI 预算）／工具（预算脚本）／可复用 Skill（五条 flag 清单）。触发词：test budget、fake timers、nightly-only-suites、allow-sleep、prose-grep、owner suite、控制面不降级。
## r1315C-1 · 绿测试的三个前提：覆盖率的尽头是删死代码、只 mock 边界、验世界不验自述（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/testing.md`，SHA `465e2791d82d451da5d1888edf379040bb71a354`，2026-12-14 r1315C 经 GitHub 工具实拉全文；逐串命中 `An uncovered line is often dead code the gate flags for deletion, not a missing test to bolt on` / `Line coverage is necessary, never sufficient` / `Mock only the expensive or non-deterministic boundary` / `Verify the world, not the self-report` / `a keyword probe on the agent's own output lets a cheating agent pass` / `A spec passing only alone has a test defect` / `prove it: introduce the regression, watch red, revert` / `exposing failures tsx masks`；全库 `coverage gate` 0 · `self-report` 0 · `afterEach` 0）
- **★未覆盖的行多半是死代码**：每文件 100% 当门禁时，先问"这行还要不要"再决定补测试；行覆盖必要不充分——只证明行跑过，不证明功能按发布的样子工作。
- **★只 mock 昂贵或不确定的边界**（模型适配器、网络、时钟），下游全部真实：手搓替身只证明"桥能搬字节"，不证明发布工具的行为如断言。
- **★验世界，不验自述**：e2e 在外部再跑一次命令、再读一次文件；对 agent 自己的输出做关键词探针，等于给作弊放行；未触碰的文件必须字节一致。
- **★守卫要能被回归打红**：把回归真引进去、看它变红、再撤回；只加断言不算"守卫存在"——例如"默认导出顶掉具名导出"这类回归，要 `expect('default' in mod).toBe(false)` 这种断言才抓得住。
- **★测试自持资源**：测试内创建、`afterEach` 释放（失败/重试/超时也释放）；共享夹具放 `tests/harness.ts`，不要 import 另一个 `*.e2e.ts`（会重复注册 describe、重复真实调用）。
- **★单独跑才过的 spec 是测试缺陷**，不是"flaky runner"：只有进程被隔离，端口、可预测路径、外部命名空间、继承子进程都没隔离。
- **★真实入口=发布产物**：`bin` 要在纯 `node` 下跑构建产物（`lib/bin.js`），才能暴露 tsx 掩盖的问题（settle 竞态、模块解析、被吞的加载失败）；配置真缺时必须非零退出。
- **★真实接口至少跑一次**：无 key 测试只证明管道通，有 key 才证明真能用；self-skip 保护 CI，不是"可以不跑"的成本信号。
- **分工**：r1314A-2 管测试预算与慢套件；本条管**绿测试的可信度**。→ **提升层**：模型（验世界）／工具（发布产物冒烟）／工作流（覆盖率处置）／可复用 Skill（绿测试三问）。触发词：coverage gate、dead code not missing test、mock only the boundary、verify the world、prove the guard red、afterEach owns resources、built bin。

## r1316C-2 · 成功重试不等于通过：先前实质性失败必须穿过验收留在记录里（来源：GitHub `paperclipai/paperclip`·`.agents/skills/verify-paperclip/SKILL.md` 之 `Preserve failures through acceptance` 段，SHA `292fcf67c2a3b73fc4d5eebe1d2facb7fde53a4f`，2026-12-14 r1316C 经 GitHub 工具实拉全文；逐串命中 `A successful retry establishes that a later attempt succeeded` / `Retain earlier material failures in the verification record, including the failed requirement, relevant logs, and what changed before the retry` / `do not infer an infrastructure fault from a passing retry alone` / `Report recovery and resolution separately` / `Do not describe acceptance as complete while a relevant requirement remains unverified` / `instead of repeating retries until green` / `still marked blocked or not run`；全库 `重试到绿` 0 · `实质性失败` 0 · `恢复与解决` 0）
- **★重试成功只证明"后一次成了"**：先前**实质性失败**（失败的要求、相关日志、重试前改了什么）必须留在验证记录里；**删掉失败痕迹的"全绿"是最贵的一种假绿**。
- **★先判因果再报结论**：用聚焦对比或复现判断"这次失败是不是本次改动导致的"；必要时在可比条件下跑**未改动的基线**。
- **★原因不明就写不确定**：不许从"重试就过了"推断基础设施故障——**通过的重试不构成归因**。
- **★恢复与解决分开报**：后续通过能证明"恢复了"，但**不能解释先前为什么失败**；两句话不许合成一句。
- **★相关要求未验证时不得宣布验收完成**：改记"剩余缺口 + 下一次有区分力的检查"，**不要反复重试到绿**。
- **★边界**：只约束与改动行为/验收标准相关的失败；独立确认的基础设施故障可单列跟踪，但**被它挡住的检查仍标 `blocked` 或 `not run`**，不并入"通过"。
- **分工**：r1315C-1 管"绿测试的三个前提"；本条管**验证记录里失败证据的保留与归因纪律**，重叠约 30%。→ **提升层**：工作流（验证记录四字段：失败项/日志/重试前改动/缺口）／可复用 Skill（一问：这条绿是"后来成了"还是"本来就行"）。触发词：preserve failures、material failure retained、passing retry is not attribution、recovery vs resolution、blocked not run、retry until green。

## r1402C-1 · 付费副作用的证明契约：四态必须分清、被拒的结果也算"已买"、本地错误不许静默再买一次（来源：docs.openclaw.ai `help/testing/boundary-scenarios.md`，3,855 B，2026-12-17 r1402C 实拉；逐串命中 `Keep a paid provider result or never request it` / `Preflight predictable failures before calling` / `Distinguish not sent, uncertain, completed, and persisted; reconcile uncertainty` / `Exactly-once claims need proof retries cannot duplicate effects` / `Inject relevant failures and assert physical requests/usage, including rejected results` / `Local processing errors must not silently buy another call` / `preserve valid results without bypassing redaction, cancellation, or authority` / `A regression must fail on the original defect, not fixture setup; report unavailable baseline proof` / `Support cost/performance claims with comparable request counts, input/cached/output tokens, and latency; name model, route, and conditions` / `Live cache or billing claims need live evidence; label estimates`）

- **★付费结果要么留下、要么根本别发**：可预判的失败先在前置检查里挡掉，别拿真钱去试错。
- **★四态必须分开记：未发送 / 不确定 / 已完成 / 已持久化**；**不确定必须对账**，不能含糊地当成功或当失败。→ 判据：日志里只有"成功/失败"两态的系统，一定在重复计费或静默丢结果。
- **★"被拒绝的结果"也算买过**：断言物理请求与用量时**必须包含被拒响应**；只统计"成功次数"的账单是自欺。
- **★exactly-once 需要证明"重试不会重复副作用"**，不是声明一遍就成立；**本地处理错误绝不允许静默再买一次调用**，也不许为了"保住结果"绕过脱敏、取消与授权。
- **★证明要写清限界**：回归必须先在**原缺陷**上失败（不是 fixture 设置失败）；拿不到基线证明就如实写"不可得"，不要拿旁证顶替。
- **★成本/性能声明要可比的请求数、输入/缓存/输出 token 与延迟，并点名模型、路由与条件**；线上缓存或账单结论要线上证据，估算必须标注。
- **判据**：有人说"加了重试，成功率上去了" ⇒ 查四态里"不确定"有没有被吞；有人说"缓存命中率提升" ⇒ 查有没有同等口径的请求数与 token 分项。与库内 `wb-execute-discipline` 的幂等/重试条款（重叠约 35%）分工：那条管**请求侧不重复**，本条管**账单侧四态与证明限界**。
- **提升层**：工作流（付费调用的验收清单）／可复用 Skill（成本声明模板）。触发词：paid result、not sent/uncertain/completed/persisted、rejected results、exactly-once proof、baseline proof unavailable、label estimates。

## r1449C-2 · 把 bug 报告炼成可复用的"测试常识"：实例规则（期望＋适用上下文）→分组泛化→按执行上下文检索（来源：arXiv 2612.25981《Scaling Commonsense Test Oracles: Automatically Mining Testing Commonsense from Mobile App Bug Reports》，2026-12-17 提交，868 个 Android 应用 4,634 条真实 bug 报告，2026-12-19 r1449C 实拉；逐串判重 `2612.25981` 0 · `测试常识` 0 · `期望规则` 0）
- **★bug 报告里最值钱的不是复现步骤，是被违反的"理所当然"**：用户默认"点了保存就该存住""返回不该丢输入"——这类期望就是测试判据（oracle），但通常没人写下来。
- **★三步把它变成可复用资产**：①抽取**实例级规则**＝被违反的期望＋适用上下文；②把语义相近的规则分组，用模型泛化成通用规则，**但保留有意义的上下文条件**（泛化过度会丢掉"仅在离线时成立"这类限定）；③测试时按当前执行上下文检索相关规则，作为外部知识喂给检测环节。4,634 条报告 → **1,399 条泛化规则**；三种 GUI 检错技术、两种主干上加成后 **F1 提升 8–28 个百分点**，真阳性升、假阳性降。
- **判据**：自己的项目/工具出一类反复出现的毛病后，写成"期望＋成立条件"的规则卡，按场景检索复用；只写"要更稳"不算规则。规则库定期按新报告回归，泛化过头的条目要回退到带条件的实例级。
- **提升层**：可复用 Skill（期望规则库）/ 工作流（测试判据来源）。触发词：测试常识、oracle、期望规则、上下文条件、bug 报告挖掘。

## r1454C-1 · 生成测试时的两个旋钮里，"加推理"远比"调温度"有用；温度 0 还可能原样复读（来源：arXiv 2612.25263《Think harder, not hotter? Temperature and reasoning effort in LLM unit test generation》，2026-12-14；2026-12-19 r1454C 实拉摘要；逐串判重 `推理强度` 16 处均指"推理强度分级"泛述、无温度对照实验数据，`温度` 236 处多为技术名词，无本口径）
- **★实验规模**：6 个模型、107 个单函数 BugsInPy 缺陷、**41,730 次生成**，温度 0.0–1.0 × 推理档位，评测六个口径（行/分支覆盖率、变异分数、通过率、严格缺陷检出、绿灯缺陷检出）。
- **★温度影响很小**：多重校正后 36 个线性效应只剩 **5 个**成立，且都是两个模型上 **3–7 个点的下降**——高温没有换来检出提升，只是更不稳。
- **★推理档位影响大**：相对"无推理"，最高档在四个模型中的三个上**六项指标全升**；严格检出 **×1.8–4.2**（主要来自"生成的文件更干净"），绿灯检出 **×1.2–1.4**。
- **★同 token 预算下加推理优于加采样**：在严格口径的 20 组对比里，最低推理档有 **17 组**击败"多采几次不推理"；绿灯口径只有约一半——即"每个测试都必须能过"时，推理最划算。
- **★两个坑**：温度设 0 时，**六个模型里有一个会反复生成同一份文件**（换了 seed 也一样）；不同厂商的"档位"含义并不一致，别跨厂商类比。
- **判据**：要提升检出先升推理档，别先调温度；预算有限时优先"一档推理一次"而不是"同一档采多次"；跑测试生成别默认温度 0，先看会不会复读同一份文件。
- **提升层**：工具（生成参数）/ 工作流（先升档再增采样）。触发词：温度、推理档位、单元测试生成、复读、同预算对比。
## r1512C-3 · "覆盖映射"不是证据：测试证据要落到逐场景执行记录（来源：docs.openclaw.ai `concepts/qa-e2e-automation/scenario-coverage.md`，3,082 字符，2026-12-21 r1512C 实拉；逐串命中 `Static qa coverage output reports the taxonomy-to-scenario mapping` / `records the executed scenario` / `allow-failures` / `all-blank selection is rejected` / `including when a scenario fails` / `isolated gateway workers`）
- **★静态覆盖表只能证明"有映射"，证明"跑过"的是执行记录**：证据文件要逐条记 **执行的场景 / 命中的覆盖 ID / 渠道 / 实际用的驱动 / 结果**；渠道与驱动是报告维度，不许另造一套覆盖 ID。
- **★失败也必须落产物**：报告与摘要要在场景失败时照样写回（`including when a scenario fails`）；**任一场景失败即非零退出**，想"先拿产物"必须显式 `--allow-failures`——别让 CI 把失败当成功。
- **★选择参数的空值要在派发前拒**：给了场景列表就至少一个非空 ID，纯空白的选择在派发执行器之前就报错，不能"空选择=跑全部"地静默兜底。
- **★并行要隔离 worker**：默认并发 4 且**上限=选中场景数**，每个场景跑在独立 worker 里；要串行就 `--concurrency 1`，别靠"看起来是顺序的"假设。
- **提升层**：可复用 Skill（测试证据契约）／工作流（CI 退出码策略）。触发词：测试证据、覆盖率映射、qa-evidence、allow-failures、并发 worker、空选择。

## r1519C-1 · 评测分两档按阶段选：部署前轻评测看人眼，部署后指标化；缺陷必须入集并跑全量回归

- **来源**：n8n《Understand why to test》`https://docs.n8n.io/build/integrate-ai/test-and-improve-ai-workflows/understand-why-to-test.md`（6,453 B）+《Run quick evaluations》（7,803 B），2026-12-22 r1519C 实拉；逐串命中 `Light evaluation (pre-deployment)` / `Metric-based evaluation (post-deployment)` / `Building a clean, comprehensive dataset is hard` / `When you discover a bug, you can add the input that caused it to the dataset` / `it's important to run the whole dataset over the workflow again as a regression test to check that the fix hasn't inadvertently made something else worse` / `Since there are too many test cases to check individually, evaluations measure the quality of the outputs using a metric`）
- **★两档的差别不是精度，是阶段**：轻评测在部署前——数据集小、手造或 AI 造、**实际输出必需、期望输出可选、指标可选**，每轮迭代收益大；指标评测在部署后——数据集大、主要来自生产执行、**期望输出通常必需、指标必需**，每轮收益小。选错档：前期搭指标是浪费，后期靠人眼是没有回归网。
- **★轻评测的最小闭环四步**：建数据集（输入列 + 可选期望输出列 + 空的输出列）→ 接评测触发器逐行跑 → 用"设输出"把结果写回数据集 → 并排看。单行调试时把"最多处理行数"设成 1，别一上来跑全集。
- **★缺陷入集是硬规矩**：发现 bug 就把**引发它的那条输入**加进数据集；修的时候跑**全量**做回归，确认没有把别处弄坏。"修好了"只针对一条样例不算修好。
- **★期望输出可选的代价**：没有标准答案时人能评，但一旦要做自动比对/趋势追踪就必须补期望值——轻评测转指标评测的第一步是补标签，不是先写指标函数。
- **判据**：还在"逐条看输出对不对"⇒ 轻评测，别急着上指标；已经上线还在逐条肉眼看 ⇒ 缺回归网，先建集再谈指标。
- **提升层**：工作流（评测档位与回归闭环）／可复用 Skill（评测清单）。触发词：light evaluation、metric-based、defect to dataset、regression test、expected output optional。

## r1520A-2 · 别指望模型即席写出能跑的校验器：零样本写出的程序 68%–74% 根本跑不起来，检查项要模板化

- **来源**：同上（逐串命中 `Untrained models often write programs that fail to run (74% at 3B and 68% at 8B, zero-shot)` / `Zero-shot untrained programs score even lower, 7.2 at 3B and 5.2 at 8B` / `Training makes the programs usable` / `Only the Program Generator is trained` / `We train in two stages`）
- **★"让模型自己写校验脚本"不是提示工程能解决的**：零样本下 3B 有 **74%**、8B 有 **68%** 生成的校验程序**跑都跑不起来**（语法/接口/依赖错），得分比直接回答还低。→ 现成 Agent 里更该做的是**把校验器模板化**（固定骨架 + 只让模型填参数或断言），而不是每次让它现写一段检查代码。
- **★能跑 ≠ 有效，两个都要测**：原文把"程序可执行率"和"最终答对率"分开报；只测答对率会把"程序跑不起来 → 退回直接回答"的失败掩盖成"效果一般"。
- **★训练只改生成器、执行器用原模型**：换的是"写检查的那一端"，不是"答题的那一端"。对我们的映射：**检查逻辑与生成逻辑分开写、分开验**，别把校验规则塞进同一个生成步骤里。
- **判据**：自建校验脚本上线前先跑一次"空输入/畸形输入"，看它是否报错而非静默通过；连续两次以上校验脚本报错 ⇒ 停手改模板，不要再让模型现写。
- **提升层**：工具（校验器模板与接口）／工作流（可执行率与通过率分开测）。触发词：校验器模板、zero-shot 程序不可用、可执行率、生成器与执行器分离。

## r1530C-2 · 覆盖矩阵只证明"打算测什么"，证明力在证据文件：taxonomy→scenario→evidence 三段 · 来源：concepts/qa-e2e-automation/scenario-coverage，r1530 实拉

- **★覆盖率要分三层，别让一层冒充另一层**：`taxonomy.yaml` 定义语义覆盖项（coverage ID）→ `qa/scenarios/*` 把每个场景映射到覆盖项并持有执行元数据 → **真正证明力在 `qa-evidence.json`**（记录实际执行的场景、覆盖项、通道、**实际使用的 driver**、结果）。判据：**"我有覆盖矩阵"是计划，"我有证据文件"才是验收**；对外报覆盖时，必须指到证据，指不到就是自评。
- **★选择维度与报告维度不能互为词表**：通道与 driver 是**报告维度**，不是新的覆盖项词表、也不是场景准入轴；准入用"通道/provider 资格"算，不要退回成场景 ID 白名单。判据：**把"跑在哪个通道"写成覆盖项，覆盖表会指数膨胀而信息量为零**。
- **★空选择必须前置拒绝**：传了场景参数但全为空/全空白，要在派发 runner **之前**拒掉（混在有效 ID 之间的空白忽略）。判据：**"空集合当全跑"与"空集合当不跑"都危险**，显式报错才是唯一安全默认。
- **★计覆盖的账号要能对上执行**：报告里的覆盖项与证据里的实际 driver 不一致时，以证据为准并标降级（同一场景换 driver 就是另一份证据）。判据：**声称覆盖 ≠ 实际执行**，两者对不上时先修证据链再修报表。
- **提升层**：工作流（测试覆盖验收）/ 工具（证据文件结构）/ 可复用 Skill（覆盖口径写法）。触发词：taxonomy coverage IDs、scenario mapping、qa-evidence.json、report dimension vs eligibility axis、all-blank selection rejected、actual driver。

## r1532B-1 · 测试结果只有三种态，`null` 不是 pass：判定顺序、覆盖规则、以及"关键词不算证据" · 来源：docs.openclaw.ai `concepts/qa-e2e-automation/qa-reporting`（12,155 B），r1532B 实拉

- **★报告必须回答四问，"被阻塞"是独立一态**：`What worked` / `What failed` / `What stayed blocked` / `What follow-up scenarios are worth adding`。→ 判据：**"blocked" 不许并进 failed**——failed 是实现错、blocked 是外部条件没给到，处置人不同；把两者混在一起，修的人会去改不该改的代码。
- **★`null` 是"没记录到结果"，不是 pass**：原文 `A null result means no result was recorded, not a pass`。→ 判据：**缺结果一律当"未测"**；把空值当通过，等于给自己发了一张假合格的证。
- **★覆盖顺序写死：运行/传输失败压过 pass 与 skip，受控工具错误仍可 pass**：`Runtime and transport failures override passing or skipped outcomes; controlled tool errors remain passable`。→ 判据：**先判"是不是环境挂了"再判"断言过没过"**；反过来会让一次网络抖动把通过率打成 0。
- **★skip 要分三类，只有一类不拖垮门禁**：被登记的 `known-harness-gap` skip 在配对运行时通过时可让场景算通过，但**那一格仍标 `skip`**；意外 skip、以及两个运行时都 skip 的配对**仍然判失败**；抓取缺失标 `missing`。→ 判据：**"允许跳过"要白名单化并留下 skip 痕迹**，否则 skip 就是最便宜的通关方式。
- **★显式错误标记优先于文本关键词，反之不成立**：`Explicit tool-result error flags take precedence over keywords in returned text`，而**没有错误标记**的结果才退回文本检测；所以一次成功读取的文件里出现 "failed" 一词**不该**被判失败，也不会丢它成功覆盖的回执。→ 判据：**用结构化标记判成败，别用 grep 判**；关键词只能当没有标记时的兜底。
- **★失败步骤要附带同批日志里的哨兵发现**：流程场景失败时，失败步骤的详情里要列出该场景期间的网关日志哨兵命中（例：等待超时背后那条渠道 `final reply failed`）；但场景级详情不变，配对判定**不依赖**这段日志文本。→ 判据：**日志是解释，不是判据**。
- **★子进程异常退出要给退出码与信号，"正常关闭/被替换"不算故障**：就绪的网关子进程异常退出时同时报 exit code 与 signal 并附最近日志；有意关闭与替换要与运行期故障分开。→ 判据：**"谁杀的"要能分辨**，否则重启会被记成崩溃。
- **判重**：本条管**结果三态与覆盖顺序、null 语义、skip 三类、标记优先于关键词、失败附日志哨兵**；与 §r1280A-2（跳过测试需要文件级执行证据）、§r1292C-2（身份冻结）分工：那两条管"能不能跳过"，本条管**跑完怎么判**，重叠约 30%。
- **提升层**：工作流（测试判定与报告）／可复用 Skill（失败四问报告模板）。触发词：null 不是 pass、blocked 独立态、runtime failure overrides pass、known-harness-gap、unexpected skip 仍失败、explicit error flag 优先、日志哨兵、退出码与信号。

## r1534B-3 · 把可检查的要求编译成检查、失败只重试那一次调用：检查与修复要成对，重跑整个流程更差 · 来源：Hugging Face Blog《Programmatic Inference: Compiling Requests into Self-Verifying Programs》（IBM Research，Granite 4.1 + Mellea，2026-12-22 r1534B 实拉 237,767B）
- **要求分两类、用两种检查**：字数/条数/顺序/格式/关键词/禁止词这类**可用代码判**的，写成 Python validator；需要判断的（语气、专业性）交出**模型裁判**。请求里"说了或暗示了"的要求都要落成 check，而不是留在提示里祈祷。
- **失败只重试受影响的那次模型调用，并带失败反馈**：程序与其它调用的已完成工作都保留（多调用程序尤其重要）；给固定 attempt budget（示例 3 次），到顶返回最佳尝试。
- **检查与修复必须成对**：只加检查（不修）在同温度下 +2.0（3B）/ +1.9（8B）；再加局部修复 +2.3 / +1.7。而"重跑/重生成整个程序或整段答案"收益更小——**局部修复≈Best-of-N 的效果但更省 token**。
- **输出要带程序与轨迹**：说明查了什么、重试了哪次调用、哪条检查仍未满足——这是"自检可审计"，比一句"已核对"强。
- **轨迹的边界**：它**不能暴露程序漏掉或误读了哪条要求**；预算耗尽时返回的答案仍可能不达标。→ 判据：把"检查通过"当必要条件，不当充分条件。
- **反例（重要）**：把请求拆成任务、检查合并答案、再修失败任务的"评审 agent"，在 3B **低于**直接回答、8B 仅持平——泛化的"写完再审一遍"不如**在生成时就带检查的程序**。
- **判重**：与 §r1442C-3（交付契约验收）、wb-tdd 既有"先写测试"分工——那是开发期测试，本条是**运行期把用户要求变成 check + 局部修复**；全库 `Mellea` 0 命中、`自检轨迹` 0 命中、`程序化推理` 0 命中。
- **★提升层**：工作流（要求→检查→局部修复→轨迹交付）／可复用 Skill（五决策：Python 还是模型、查哪些、怎么查、要不要拆、怎么修）。触发词：programmatic inference、validator vs judge、local repair、attempt budget、自检轨迹。

## r1553C-2 · 测试态与运行态是两条路：一条同步带 pin data，一条异步立即返回；pin 只钉"会外呼的节点"（来源：docs.n8n.io `connect/connect-to-n8n-mcp-server/mcp-server-tools-reference.md`，340,509 B / 30,028 词，2026-12-23 r1553C 一手实拉；逐串命中 `Execute a workflow by ID. Returns the execution ID immediately without waiting for completion` / `manual tests the current version` / `production executes the published (active) version` / `returns an error listing the available trigger names instead of picking one` / `Executing workflows with multi-step forms or any kind of human-in-the-loop interactions isn't supported` / `Test a workflow using pin data to bypass external services` / `This tool executes workflows synchronously` / `Has an enforced MCP execution timeout, five minutes by default` / `true when more than 50 nodes ran` / `nodesWithoutSchema` / `use empty defaults` / `Renamed from prepare_test_pin_data`；全库 `nodeResults` 0 · `prepare_workflow_pin_data` 0）
- **★`execute_workflow` 是"点火"，`test_workflow` 是"试车"**：前者**立刻返回 `executionId` 不等待**，要看结果得再调 `get_workflow_execution`；后者**同步等完**，默认 MCP 超时 5 分钟、可把 `timeout` 提到 3,600 秒。
- **★跑哪一版由 `executionMode` 决定**：`manual` 跑**当前草稿**，`production` 跑**已发布版本**（且必须有已发布版本）。→ 判据：**"我改了代码但线上没变"先看这个参数**，不是缓存问题。
- **★多触发器不许替你挑**：只有"唯一且不需要输入"的触发器才会自动选中；多触发器或唯一触发器要输入（webhook/chat/form）时**直接报错并列出可选名**，必须显式给 `triggerNodeName`。多步表单与任何 human-in-the-loop 一律不支持。
- **★pin data 的边界是"会外呼的节点"**：`test_workflow` 只钉**触发器、带凭据节点、HTTP Request**；Set/If/Code 这类逻辑节点与无凭据 I/O（Execute Command、读写文件）**照常真跑**。→ 判据：**带副作用的节点不会被 pin 挡住**，测试前先想清楚它会真执行什么。
- **★pin 数据要先"问 schema"再编**：`prepare_workflow_pin_data` 只返回**需要 pin 的节点**及其输出 JSON Schema；没有 schema 的节点列在 `nodesWithoutSchema`，用空默认 `[{"json": {}}]` 顶上；`coverage` 给出四个计数（来自上次执行 / 来自节点定义 / 无 schema / 跳过），**覆盖率不是 100% 就说明你在拿空数据测逻辑**。
- **★结果被裁剪是默认行为**：`nodeResults` **最多 50 个节点**，超出时 `truncated: true` 且**丢掉最早的节点**；错误串会被脱敏并**截到 500 字符**加 `...`——排障别指望它给全量堆栈。
- **判重**：与 §r1532B-1（测试结果三态）分工——那条管**结果怎么判**，本条管**跑的是哪一版、哪些节点被替换成假数据**，重叠 <25%。→ **提升层**：工作流（测试与上线分路）／工具（pin data 与两级报告）／可复用 Skill（"pin 只挡外呼"检查项）。触发词：test_workflow、pin data、executionMode manual/production、triggerNodeName、nodeResults 50、truncated。
