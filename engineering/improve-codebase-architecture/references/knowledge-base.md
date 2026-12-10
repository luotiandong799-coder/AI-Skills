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