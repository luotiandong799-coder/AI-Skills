# wb-tdd · 知识库（补充档案）

> 本文件为 SKILL.md 正文的增量知识档案，仅收录新增条目；执行以 SKILL.md 为准。

## r1255B-2 · 重写/重构的完成态是"与原件逐例行为相同"，不是"测试全绿"：先录原件、再判移植体，且禁止把录制答案回填（来源：GitHub `erkamyaman/rust-anything`·`README.md`（SHA `a75cf35bd173067046adc24388178fb375553b61`，2026-12-12 r1255B 经 GitHub MCP 实拉；README 自述 15.5K stars；逐串命中 `record runs the original ... saves what each call returns, throws and prints` / `every recorded case matches` / `the check for recorded answers pasted into the port` / `record --from-tests` / `--pin-clock` / `selftest ... check that diff and gate refuse each` / `cases --minimize` / `Error messages are ignored by default`）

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
