# wb-code-review 知识库

> 正文新增评审节的原文与判据留档。

## r1218A-1 · 读者负担是两轴：要追几层 + 要记多少可变状态；透传层删掉，状态按阶梯收窄（来源：GitHub `backnotprop/pstack`·`skills/principle-minimize-reader-load/SKILL.md`（SHA `19dd4876d6e92c04caa2729d37ac87ac126d20ed`），2026-12-10 r1218A 本轮实拉；逐串命中 `Reader load is the work a reader must do to understand code` / `two independent axes: layers to trace between the question and the answer, and hidden or mutable state to hold in their head` / `Collapse layers that only forward: wrappers with one caller, adapters with no second implementation, pass-through methods. Inline them.` / `Shrink state scope: returns over mutations, locals over fields, fields over module state, module state over globals. Derive instead of sync.` / `Name an invariant once at the boundary, not in every consumer.` / `can a new reader answer "where does X come from?" and "what can change X?" in under 30 seconds?`）

- **两轴**：层数（问题到答案要追几层）+ 隐藏/可变状态（读者要同时记住多少）。
- **删透传**：单调用方 wrapper、无第二实现的 adapter、pass-through method 一律内联；删掉后复杂度消失＝透传，复杂度在 N 个调用处重生＝它挣位置。
- **状态阶梯**：返回值 > 局部 > 字段 > 模块状态 > 全局；能派生不双写，不变量只在边界命名一次。
- **30 秒验收**：新读者能答"X 从哪来""什么能改 X"才算过关；答不出继续砍层/砍状态，不靠加注释。
- **分工**：r1087C 已列薄抽象/身份包装为阻断项，本条补双轴、删除判据、状态阶梯与验收线。
- **提升层**：可复用 Skill / 工作流。