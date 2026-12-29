---
name: harness-decision-reuse
description: 把已结算的动作、参数与结论固化为决策图实现决策复用，仅遇新语义才重推理。适用：token 消耗高、同一资料反复读或长任务harness 瘦身。不适用：单次回复去废话（转 wb-max-token-saver）或 EDG 证书执行框架（转 execution-intelligence）。
version: 1.7.7
module: OI
modules: OI
---

# system/harness-decision-reuse

## 一句话

省 token 的正解不是「少干活」，而是**同一决策只推理一次**：把已结算的动作与参数固化成可复用图，后续走复现；只有出现新语义才回原推理。

## 论文实测（照抄数字，不放大）

- DeepSeek Harness / HumanEval 98 题：成功率 71.43% → **85.71%**；Tokens/task 96.28k → **11.62k（−87.93%）**
- Codex 基线保持 **90.82%**，66.72k → 47.02k（−29.54%）——**同一方法在不同 harness 上收益差极大，省多少取决于基线里重复推理的密度**
- MBPP 消融：比 single-use graphs 低 **26.91%**，比 retained callbacks 低 **19.52%**

## 机制拆成可执行五件套

1. **Executable Decision Graph**：节点存四样——精确动作、字面参数、因果依赖、公开守卫（guard）。守卫必须能被别人复核，不许写「上次就是这样」。
2. **Guarded Decision Reuse**：从上次执行留下的 receipt（证据）激活，不重新推理。
3. **Certified Callback Substitution**：走原生接口执行，并记录「移除了哪个慢回调」，可审计。
4. **RSI + validation**：用训练反馈迭代配置，部署版本由 validation 选，不许自评自选。
5. **回退三条件**：新语义决策 / 证据不足 / selector 弃权 → 回原 actor。硬套缓存是主要失败模式。

## 落到本机工作流

- 同一事实**第二次核验必须给理由**（文件已变更、结论冲突、时效过期），否则直接引用首次结论并写明出处。
- 反复出现的检索路径、账套口径、字段名、项目根目录，写成可复用清单——这就是决策图。
- 压成本时先量「整任务成功率 + tokens/task」，两个数一起报；只报省 token、不报正确率的优化一律不采纳。
- 决策图随代码/配置版本化：接口或参数一变，受影响的节点整片作废，不逐条打补丁。

## 风险

- 复用陈旧决策 = 错误按图传播；守卫里必须写清「什么情况下不得复用」。
- 小型任务图化收益低、维护成本高；只在同类步骤 ≥3 次出现时才固化。

## 决策图复用的正确性前提：封闭性（hermeticity）与内容寻址缓存键（r773A 实拉）

> 来源（≥2 独立域一手）：`bazel.build/basics/hermeticity`（Bazel 官方文档，WebFetch 200 全文）；`bazel.virtuslab.com/book/2~3~1`（Bazel Knowledge Hub 独立一手，逐字 "Hermeticity breaks into two pieces: isolation from the host machine and stable identity of the inputs themselves"）；`hermetiq.com/blog/what-is-hermeticity`（独立一手，cache correctness 论证逐字）；`reproducible-builds.org`（可复现构建官方站）。与 §机制五件套的分工：那节讲「图里存什么、怎么复用」，本节讲「复用命中凭什么是对的」——缓存正确性，不是缓存机制。

- **r773A-1 ★缓存键必须覆盖全部真实输入，否则命中是「猜」不是「证」**：Bazel Knowledge Hub 逐字「If something outside that recorded set can influence the output, Bazel is no longer reusing a proven result when it hits the cache. **It is reusing a guess.**」；「**A cache miss costs time. A false cache hit spreads a bad result.**」——隐藏输入比普通 miss 危险，错误缓存条目进共享远端后所有开发者一起复用。Bazel 官方两要素逐字 **Isolation**（"treat tools as source code"，不依赖宿主装了什么版本）+ **Source identity**（"use this hash to identify changes to the build's input"）。⇒ 落到决策图：节点的 key 不是动作名，而是**全部真实输入的哈希**——动作 + 字面参数 + 工具/技能版本 + 环境配置 + 引用文件内容；任何一项未纳入 = 该项变化时仍命中旧决策 = 错误按图传播。守卫只写「什么情况不得复用」还不够，必须写「什么变了就必须换 key」。
- **r773A-2 ★封闭性是频谱不是布尔，partial  adoption 付出成本却拿不到保证**：Bazel 官方列非封闭来源逐字「Actions or tooling that create files non-deterministically, usually involving **build IDs or timestamps**」「System binaries that differ across hosts」「Writing to the source tree during the build」；独立一手逐字「**Half a hermetic build gives you the cost without the guarantee.**」「Every cache miss you can't explain is a hermeticity violation waiting to be found.」⇒ 决策图里三类隐蔽输入对应：① 输出含时间戳/随机数 → 结果不可复现，禁止作为可复用节点；② 依赖「本机恰好装了某工具/某路径」→ 换机即错，须显式声明工具版本为 key 一部分；③ 复用过程改写了源数据 → 同一输入第二次走图结果不同。判据：无法解释的 miss 视为封闭性违例信号，先查隐藏输入而非直接重算。
- **r773A-3 ★验证动作是「零次空重建 + 跨机 hash 比对 + 逐 action 沙箱」**：Bazel 官方排障逐字「Ensure null sequential builds: If you run `make` and get a successful build, running the build again **should not rebuild any targets**. If you run each build step twice or on different systems, compare a hash of the file contents and get results that differ, **the build is not reproducible**.」「Execute a build within a docker container that contains nothing but the checked-out source tree and explicit list of host tools」「Enable strict **sandboxing** at the per-action level, since actions in a build can be stateful」。⇒ 决策图三检验：① 同一 spec 连跑两次，第二次应零重推理（只走复用）；② 两台机器/两个会话跑同一决策，比对输出 hash，不同即非封闭；③ 每个复用节点在沙箱内执行，禁止读未声明文件——读不到即暴露隐藏依赖。与 §风险「陈旧决策按图传播」互补：那条讲 guard 失效，本条讲 key 不完备与封闭性违例。
- **归属与判非**：`hermetic` / `cache key` / `内容寻址` / `content-address` 在 OI 各技能 SKILL.md 本体 0 命中（机检 4 目标技能）；与 `execution-intelligence` §r715A「机检天花板 / 变更参数重判」异命题（那条管断言可机检性，本条管缓存命中的正确性前提）；豆包自留地 `wb-execute-discipline` / `wb-context-compressor` WB 0 落地。加厚现有 1 技能，0 新建 / 0 合并 / 0 删除。

### 本轮来源（2026-11-19 r773A 实拉）
- `https://bazel.build/basics/hermeticity`（Bazel 官方文档，WebFetch 200 全文逐字；isolation + source identity 两要素、非封闭来源清单、null sequential builds 排障、逐 action sandboxing）
- `https://bazel.virtuslab.com/book/2~3~1`（Bazel Knowledge Hub，独立一手；"reusing a guess" / "A false cache hit spreads a bad result" / hidden inputs broader than source files）
- `https://www.hermetiq.com/blog/what-is-hermeticity`（独立一手；cache/parallelism/reproducibility 均建立在封闭性之上、"half a hermetic build" 成本论）
- `https://reproducible-builds.org/`（可复现构建官方站；确定性 → 环境记录 → 可重建校验三步）

## r1314C-1 · 决策单：每个开放问题都带"推荐 + 爆炸半径 + 落点 + 状态"，状态是四态机；同类合并只在逐对核验后做（来源：GitHub `paperclipai/paperclip`·`doc/design/DECISION-SHEET.md`，SHA `9203ba9ca1860704cd76b9d22cc364aa2d7e368c`，2026-12-14 r1314C 经 GitHub 工具实拉全文；逐串命中 `Every open question ... each with a recommendation, blast radius, and where it lands` / `PENDING → APPROVED / OVERRIDDEN (with note) / DEFERRED` / `One shared constant IF values are truly identical; verify per-pair first, keep semantically distinct ones separate` / `only #f8fafc/#111827 is byte-identical across files` / `semantically distinct → untouched`；全库 `decision sheet` 0 / `决策单` 0）
- **★一行一个决策**：编号 / 决策 / 推荐 / 爆炸半径 / 落点 / 状态；状态四态 **PENDING → APPROVED / OVERRIDDEN（带注）/ DEFERRED**。谁批准、谁推翻、谁推迟都要留字——只在对话里"定了"不算决策。
- **★爆炸半径要可核**：写"零像素 / 3 个文件 / 只改名"这类可验证的量，不写"影响不大"；批准后贴提交号，让决策能被代码反查。
- **★同类只在"真是同一个东西"时才合并**：先逐对核验。实例：三处对比色常量里只有一对字节完全相同 → 提共享常量；其余主题色、合成背景、解析兜底语义不同 → 原样保留。判据：**"值一样"不等于"意思一样"；合并语义不同的常量，是把两件事绑死**。
- **★推翻与推迟都要写理由**：DEFERRED 写留给哪个后续动作、何时重开；OVERRIDDEN 写被推翻的原推荐，否则下一轮会有人再提同一个方案。
- **★决策单是 Run 级交付物**：它把多份审计的开放问题（§8、§6…）收口到一处拍板，避免"每份文档各提一堆问题、没人定"。
- **分工**：本技能既有节管"已结算决策的复用"；本条管**决策形成期的记录与拍板机**，重叠约 20%。→ **提升层**：工作流（决策收敛）／可复用 Skill（决策单六列 + 四态机）。触发词：decision sheet、blast radius、PENDING/APPROVED/OVERRIDDEN/DEFERRED、line each、verify per-pair、semantically distinct。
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

## r1319C-1 · 测量快照必带三件：消费版本戳、脱离不可变、带符号增量；锚点复用有前提（全文见 references/knowledge-base.md）
## r1323A-2 · 能缓存的前提是"完整"，不是"有结果"；不完整观测可用不可存（全文见 references/knowledge-base.md）
## r1324A-2 · 失败单元停在前缀：读面降级不整体失败，缓存行留在停止处（全文见 references/knowledge-base.md）
## r1435A-3 · 经验要存成"带角色、关系、适用边界的锚点"，复用时先反向接地（全文见 references/knowledge-base.md）
## r1435C-1 · 运行时控制器：从"残余失败"反推放置点，本地策略按下游任务价值逐个装（全文见 references/knowledge-base.md）
## r1437C-3 · 分数是 harness 的函数：一次只改一个设置、同时读四个行为，才知（全文见 references/knowledge-base.md）
## r1438A-2 · "温室沙箱"里的能力是虚高：换一个单变量偏移的环境就掉一半（全文见 references/knowledge-base.md）
## r1438C-1 · 别审"策略代码"，审"每一个决策"：策略-机制分离让在线自演化可无人值守（全文见 references/knowledge-base.md）
## r1447B-2 · harness 自演化要留"版本×轨迹×分数"的历史图谱（全文见 references/knowledge-base.md）
## r1452A-2 · 经验≠证据：沉淀下来的"教训"要先过跨案例结果资格化，只有 Active（全文见 references/knowledge-base.md）
## r1522A-1 · 状态放哪：表格型状态与键值变量不是一回事，容量上限触发的是"写失败"而不是（全文见 references/knowledge-base.md）
## r1523B-3 · 自主度是要"买"的：先选能解决问题的最低自主等级，再用 4（全文见 references/knowledge-base.md）
## r1529B-2 · 复用的有效期由"输入快照"决定：partial 是独立结论态（全文见 references/knowledge-base.md）
## r1534B-1 · 分数低先判是"执行/交付损耗"还是"能力缺口"：同权重下换（全文见 references/knowledge-base.md）
## r1534C-3 · 把"流程约束"与"执行模型"拆成两层：同一条审查流水线，可以换谁来跑（全文见 references/knowledge-base.md）
## r1552C-1 · 已审定答案库是"快车道"不是缓存：命中即直出，阈值定错会用错答案答对问题（全文见 references/knowledge-base.md）
## r1559B-3 · 元数据式新鲜度判定有"中段盲区"：缓存失效只能是尽力而为（全文见 references/knowledge-base.md）
## r1562B-1 · 策略写法决定"整轮降级"：一个写错名字的 deny 就能把原生工具全拿走（全文见 references/knowledge-base.md）
## r1563A-1 · 预置执行上下文的三条"不传递"：路径不授权后续轮、准备态绑定请求者与模型（全文见 references/knowledge-base.md）
## r1563C-2 · 后台补全的隔离规格与"保存的文本≠模型看到的历史（全文见 references/knowledge-base.md）
## r1567A-2 · "算不算结算"靠执行事实上报：没开始≠失败，也不许从展示文本推断（全文见 references/knowledge-base.md）
