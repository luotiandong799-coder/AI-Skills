---
name: wb-tdd
description: 测试先行的红-绿循环：先与用户确认测试缝（seam），只在公开接口上写行为测试，拒绝实现耦合、同义反复与"先写全部测试再写实现"的横切；一次一个垂直切片，重构留给评审阶段。用于新功能、修 bug 要先有失败测试、或用户提到 TDD / 红绿重构 / 集成测试时。
version: 1.3.0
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
