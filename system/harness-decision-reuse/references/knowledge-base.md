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
