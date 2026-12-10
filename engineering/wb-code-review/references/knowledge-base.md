# wb-code-review 知识库

> 正文新增评审节的原文与判据留档。

## r1218A-1 · 读者负担是两轴：要追几层 + 要记多少可变状态；透传层删掉，状态按阶梯收窄（来源：GitHub `backnotprop/pstack`·`skills/principle-minimize-reader-load/SKILL.md`（SHA `19dd4876d6e92c04caa2729d37ac87ac126d20ed`），2026-12-10 r1218A 本轮实拉；逐串命中 `Reader load is the work a reader must do to understand code` / `two independent axes: layers to trace between the question and the answer, and hidden or mutable state to hold in their head` / `Collapse layers that only forward: wrappers with one caller, adapters with no second implementation, pass-through methods. Inline them.` / `Shrink state scope: returns over mutations, locals over fields, fields over module state, module state over globals. Derive instead of sync.` / `Name an invariant once at the boundary, not in every consumer.` / `can a new reader answer "where does X come from?" and "what can change X?" in under 30 seconds?`）

- **两轴**：层数（问题到答案要追几层）+ 隐藏/可变状态（读者要同时记住多少）。
- **删透传**：单调用方 wrapper、无第二实现的 adapter、pass-through method 一律内联；删掉后复杂度消失＝透传，复杂度在 N 个调用处重生＝它挣位置。
- **状态阶梯**：返回值 > 局部 > 字段 > 模块状态 > 全局；能派生不双写，不变量只在边界命名一次。
- **30 秒验收**：新读者能答"X 从哪来""什么能改 X"才算过关；答不出继续砍层/砍状态，不靠加注释。
- **分工**：r1087C 已列薄抽象/身份包装为阻断项，本条补双轴、删除判据、状态阶梯与验收线。
- **提升层**：可复用 Skill / 工作流。
## r1218C-1 · 同一纠正出现两次就把它变成“下一次不可能再犯”的结构约束（来源：GitHub `backnotprop/pstack`·`skills/correct/SKILL.md`（SHA `c45e06f48a0982ae19f92c6e83a8cd05988097a3`），2026-12-10 r1218C 本轮实拉；逐串命中 `The operator keeps correcting agents in this repo for the same mistakes` / `A class counts once it has happened twice` / `Eliminate it with architecture` / `Enforce it with types so the bad state can't be written` / `a lint or CI check whose error names the file, type, or function to use instead` / `Test the behavior` / `Write docs or agent rules last` / `Prove each new check fails on a real past mistake` / `keep a table ... that pairs each rule with what enforces it` / `If the rule was already there and nothing enforces it, that's a repeat`）

- **★先按“错误类”归档，不按单条修**：读最近提交、回滚、review 评论、agent 指令文件、解释 workaround 的注释，把同类错误合并；**一类出现两次才算类**，单次口误不立规矩。→ 判据：**按单条修只会得到一堆一次性补丁**；按类修才能回答“这类事以后怎么不再发生”。
- **★按“最高能生效的层级”修，顺序固定**：① 架构消除（每块状态一个所有者、每件事一条支持路径、隐藏内部让错误 import 直接失败、删掉旧做法与死代码）；② 类型约束（让坏状态写不出来）；③ lint/CI 检查（报错信息直接点名“改用哪个文件/类型/函数”，存量普遍时只拦新增）；④ 行为测试（修/删“行为坏了仍通过、只改内部就失败”的测试）；⑤ 文档/agent 规则最后写，只写判断类事项。→ 判据：**文档放最后，是因为跳过它没有任何东西会失败**；能用架构或类型挡住的事，不要退化成“再叮嘱一遍”。
- **★每个新检查必须在真实历史错误上先失败**：拿一条过去确实发生过的错误证明这道闸能拦住它，再合并；本地与 CI 跑同一条命令。→ 判据：**没在真实错误上失败过的检查，只是看起来有用**；先证明它能红，再相信它会红。
- **★规则表要与执行器成对**：在 agent 指令文件里维护“规则 ↔ 由什么强制执行”的对照。用户再次纠正时：修错并补规则；若规则本来就有却没人执行，这就是 repeat，必须在同一次改动里补到最高层级。→ 判据：**只写规则不写执行器，等于把纪律交给记性**；规则一旦挡不住，就删掉它，别留成装饰。
- **★例外必须可追踪**：只能写在触发的代码行上，带原因、到期日、人工批准。→ 判据：**无到期日的例外会永久化**，最后没人知道它为什么存在。
- **与既有代码审查条目的分工**：`wb-code-review` 的 r1218A-1 管“读代码时降低读者负担”；本条管**把重复出现的纠正升级为架构/类型/lint/测试约束，并用真实历史错误验证闸门**，重叠约 25%，独有增量 >75%。→ **提升层**：工作流（纠错升级路径）/ 可复用 Skill（错误类→执行器检查单）。触发词：correct、mistake classes、happened twice、architecture first、error names the fix、prove the check fails、rule table、exception expiry。
