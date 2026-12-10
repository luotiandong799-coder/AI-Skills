---
name: wb-tdd
description: 测试先行的红-绿循环：先与用户确认测试缝（seam），只在公开接口上写行为测试，拒绝实现耦合、同义反复与"先写全部测试再写实现"的横切；一次一个垂直切片，重构留给评审阶段。用于新功能、修 bug 要先有失败测试、或用户提到 TDD / 红绿重构 / 集成测试时。
version: 1.1.0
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
