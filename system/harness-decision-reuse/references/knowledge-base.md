# harness-decision-reuse · 知识库

## r1314C-1 · 决策单与四态拍板（来源：GitHub `paperclipai/paperclip`·`doc/design/DECISION-SHEET.md`，SHA `9203ba9ca1860704cd76b9d22cc364aa2d7e368c`，2026-12-14 r1314C 经 GitHub 工具实拉全文）
- 一行一个决策：编号 / 决策 / 推荐 / 爆炸半径 / 落点 / 状态（PENDING → APPROVED / OVERRIDDEN 带注 / DEFERRED）；批准后贴提交号，让决策能被代码反查。
- 爆炸半径写可核的量（零像素、N 个文件、只改名），不写"影响不大"；DEFERRED 写留给哪个后续动作与何时重开，OVERRIDDEN 写被推翻的原推荐。
- 同类合并先逐对核验：只有字节完全相同才提共享常量（实例：三处对比色里仅一对 `#f8fafc`/`#111827` 全同）；语义不同（主题色、合成背景、解析兜底）保留独立。
- 决策单是 Run 级交付物：把多份审计的开放问题收口到一处拍板，避免"每份文档各提一堆问题、没人定"。
## r1315C-2 · 复用前人审计结论要分三层：已验事实 / 不可映射比例 / 候选草案（来源：GitHub `paperclipai/paperclip`·`doc/design/PRIOR-ART.md`，SHA `695f805e4676751ab77cfaff7ce4e0a59bd6ee0a`，2026-12-14 r1315C 经 GitHub 工具实拉全文；逐串命中 `Its code never merged to master, but its findings are directly reusable` / `only 6 exact-value swaps possible out of ~220 audited drift sites` / `do not force-fit near-misses onto existing tokens` / `candidates for the human scale decision, NOT current master state` / `Master's current values differ — verify in the audit` / `learned the hard way`；全库 `prior art` 0 · `前人审计` 0 · `候选非现状` 0）
- **★先读"没合并的上一轮"**：代码不进主干不等于结论作废——把它的实测发现当本轮规划输入，能省掉重复踩坑；但要标清"分支/未进主干"，避免下游当已发布行为。
- **★把"不可映射比例"当硬输入**：220 处漂移只有 6 处能不改像素地同值替换 → 规划时就预期"要新铸大量对象"，不要硬套近似值（近似映射会改像素）。比例是别人实测出来的，直接当预算。
- **★结论分三层、各带标记**：①已验事实（带 commit 号）②集群/差距清单（可复核）③草拟规则（**候选，不是现状**，且现状值可能不同）。→ 判据：把草案当现状用，等于用别人的提案覆盖自己的现实。
- **★"踩过的坑"单列一行**：例如构建期内联会把字面量烘死 → 可调项必须放非内联块。这类坑只有真踩过的人写得出来，复用时优先继承，别再验一遍。
- **★接手前先问三句**：上一轮做过什么、哪些结论带 commit、哪些只是候选？答不出就说明这份 prior art 还没读懂。
- **分工**：r1314C-1 管决策单四态与拍板；本条管**复用他人结论时的证据分层**。→ **提升层**：工作流（接手前读 prior art）／可复用 Skill（三层标注模板）／模型（区分事实与提案）。触发词：prior art、unmerged findings、not same-value-mappable、candidates not current state、baked literals。

## r1317B-3 · 廉价变更令牌只证"没变"：相等可复用、不等不证明变了、列表不读正文（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/subsystems/persistence.md`，SHA `73ff865358113648f52848de189b3cad6c7664c2`，2026-12-14 r1317B 经 GitHub 工具实拉全文；逐串命中 `equal revisions may be treated as an unchanged log; unequal revisions promise nothing, and write-ownership churn never changes one` / `session-query keys its cold-read cache on it` / `it plays no part in open, read, or resume` / `Session listing does not use either field to open cold logs: it reads headers plus identity-checked projection-cache hints only, so a cache or Session-format upgrade never turns startup into a body scan`；全库 `change token` 0 · `body scan` 0）

- **★令牌语义是单向的**：相等 → 可以当"没变"并直接复用；不等 → **什么都不承诺**（可能只是重写或租约变动），必须真读。→ 判据：**把"不等"当"变了"会触发无谓的全量重读**，把"不等"当"没事"会复用陈旧结果。
- **★revision 只在"同一后端实例 + 同一 id"内可比**：跨进程、跨机器、跨后端比 revision 是无效比较；缓存键要把实例身份与会话 id 一起纳入。
- **★列表只读头 + 身份校验过的投影缓存提示**：列目录不为打开冷日志正文；否则一次缓存冷掉或格式升级，启动就退化成全量正文扫描。→ 判据：**启动耗时随历史总量线性增长 = 列表在读正文**。
- **★令牌不进主路径**：它只服务派生只读模型的缓存判定，不参与 open / read / resume 的正确性判断；让主路径依赖它，就是在用一个"只证没变"的量做"证明变了"的事。
- **分工**：r773A 管"缓存键要覆盖全部真实输入"（正向完备）；本条管**廉价令牌能证明什么、不能证明什么**（反向不完备），重叠约 30%。→ **提升层**：工具（rev 比较点与缓存键）／工作流（启动不做正文扫描）／可复用 Skill（三问：这个令牌可比吗、不等意味着什么、列表读了几具正文）。触发词：opaque revision、equal may be unchanged、unequal promises nothing、ownership churn、no body scan、not in open/read/resume。

## r1318B-2 · 作用域层读不建层、回收按整层空、等值不等于同一条目（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/subsystems/scope.md`，SHA `71ffe8a74b29d8784cc1aa5dcde0e9e71768c0e4`，2026-12-14 r1318B 经 GitHub 工具实拉全文；逐串命中 `Reads do not create layers: peek(undefined) means no overlay` / `merge() materializes insertion-ordered global named entries followed by scoped shadows` / `reclaim a scoped layer only when its complete ScopeLayer is empty` / `Registrations use one context for both visibility and Cordis effect ownership` / `AnonymousEntries<V> gives every append a unique identity so equal values remain independent` / `Iteration stays live within one nonempty table generation; draining the table detaches existing iterators from later insertions` / `Both return idempotent exact-entry undos`；全库 `整层为空` 0 · `迭代代际` 0 · `惰性创建` 1 处属命名概念、语境异 · `等值` 3 处属数值相等，语境异）

- **★读不建层，写才建**：查一个未出现过的作用域只返回“没有覆盖层”（`peek` 不创建），只有 `merge()` 才按插入序把全局命名项和分作用域影子项一起物化。→ 判据：**一次查询把层建出来 = 读操作在悄悄改内存形状**。
- **★回收按“整层空”，不按“某张表空”**：一层可能聚了多张命名/匿名表，只有**整层全部为空**才能回收该作用域状态，否则会连带丢掉兄弟表。→ 判据：**看到一张表空了就回收 = 隔壁表的数据跟着没了**。
- **★可见性与生命周期共用一个上下文**：注册既决定“谁能看见”，也决定“谁负责销毁”；撤销要先同步收一个 undo，再发可选通知，并返回**精确的 disposer**（嵌套组合效果要用它，公共 `dispose()` 才是并发调用者共等的静默边界）。→ 判据：**可见性一套、销毁另一套 = 迟早有注册没人收**。
- **★等值不等于同一条目**：匿名条目每次追加都给**唯一身份**，两条内容一模一样也各自独立；撤销是**幂等**且精确到条目。→ 判据：**按值去重匿名条目 = 删掉一条会连带删掉同值的另一条**。
- **★迭代有代际边界**：迭代只在**当前非空表的这一代**内保持实时；表被排空后，既有迭代器与后续插入脱钩（不会看到新来的）。→ 判据：**清空后仍给老迭代器喂新数据 = 读者看到不存在的顺序**。
- **分工**：r1317B-3 管廉价令牌与列表只读头；本条管**作用域层的创建/回收/身份/迭代边界**，重叠约 25%。→ **提升层**：工具（peek 不建层、整层回收判定）／工作流（注册即认领销毁责任）／可复用 Skill（三问：读会不会建层、回收看的是哪一层、等值是不是同一条）。触发词：peek no overlay、whole-layer empty reclaim、one context two roles、anonymous unique identity、generation-bounded iteration、idempotent exact undo。

## r1319C-1 · 测量快照必带三件：消费版本戳、脱离不可变、带符号增量；锚点复用有前提（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/subsystems/token-meter.md`，SHA `1aa56a8d2412ee44f1c2cd30123ec0693d54bc7d`，2026-12-14 r1319C 经 GitHub 工具实拉全文；逐串命中 `logRevision` is the number of durable events consumed for every field in the measurement` / `equal to the next unread event seq` / `The snapshot is immutable and does not grow when the underlying replay fold advances` / `Signed repricing of current surface content relative to the baseline anchor` / `preserves growth and shrinkage relative to a matching anchor, repricing both sides under the same route` / `reused only when the latest successful call's canonical request envelope matches requestHeader and its total is no lower than that call's full route-priced anchor`；全库 `logRevision` 0 · `surfaceDelta` 0 · `锚点复用` 0）

- **★没有版本戳的测量不可比**：`logRevision` 记录这次测量消费掉的持久事件数，等于下一条未读事件的 seq；任何“这是哪一刻的数”必须能答出来。→ 判据：**拿两个没版本戳的数字做前后对比 = 自己在比不同时刻**。
- **★快照脱离且不可变**：底层重放折叠继续前进，已发出的快照不跟着长；引用出去的是值，不是活对象。→ 判据：**把活引用当历史快照 = 事后读到的数被别人改过**。
- **★增量必须带符号**：`surfaceDeltaTokens` 正负都保留，增长与收缩两侧在同一路由下重新定价；别只记“涨了多少”。→ 判据：**只记绝对增量 = 压缩省下的部分被算成新增**。
- **★锚点复用三个前提**：最新成功调用的规范请求信封与本次相同、其总量不低于该调用的完整路由定价锚、路由一致；任一不满足就整体重算；后来的成功请求替换更早的锚。→ 判据：**拿旧锚套新信封 = 系统性少算，且越用越偏**。
- **分工**：r1318C-3 管用量字段三段不相交；本条管**测量快照的可比性与锚点复用条件**，重叠约 20%。→ **提升层**：工具（快照带版本戳）／工作流（前后对比先对齐版本）／可复用 Skill（三问：哪一刻、可不可变、锚还能用吗）。触发词：logRevision、detached immutable snapshot、signed surface delta、anchor reuse preconditions。
