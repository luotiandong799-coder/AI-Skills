# wb-harness-audit · 学习轮知识库

> **[kb-split-v2] 2026-12-26 两层索引改造**：原有 68 节 / 120517 B 正文已**逐字外置**到 `kb/` 下 3 个分片（单片 ≤60000 B，节不被切断），本文件只保留原始说明 + 分片索引。查法：先在本表定位片号 → `Grep` 该片 → 读 1 节。原文字未改、只换路径。

## 分片索引

| 片 | 文件 | 节数 | 字节 | 首节 | 末节 |
|---:|---|---:|---:|---|---|
| 1 | `kb/001.md` | 37 | 59,219 | r1199A-1 · 三面体检：prompt-audit 查指令、/doctor 查安装、h | r1337C-6 · 多步写按"先建后删、先撤权再删行"排序，任何一步被拒就整单不落；并发用 |
| 2 | `kb/002.md` | 30 | 55,370 | r1338A-1 · 外发结果不是一个布尔值：confirmed／failed／partia | r1586B-4 · 预览/试跑必须零副作用：备份副本上测试不得写主库与生产日志，只读预览不 |
| 3 | `kb/003.md` | 1 | 6,058 | r1617B-2 · 停止条件是六层系统不是几个常数：看“推进”不看时钟，防看门狗误杀；同一 | r1617B-2 · 停止条件是六层系统不是几个常数：看“推进”不看时钟，防看门狗误杀；同一 |

## r1272A-1 · 审计先行：审计行写不成，动作就不许发生（来源：GitHub `CopilotKit/OpenBot`·`README.md`，SHA `74f08c649b4b2023f010d906c2b8d910c7310316`，2026-12-12 r1272A 经 GitHub contents API 实拉；逐串命中 `The gateway is the only way in` / `writes the audit row, and only then calls the computer` / `There is no path that acts without the record existing first` / `every refusal carries the rule that caused it` / `resolves the target from a server-held snapshot`；全库 `审计先行` 0、`先落审计` 0、`audit row` 仅 3 处且均为“审批决策要留一行”用法）
- **★顺序不变量：解析目标 → 评估策略 → 写审计行 → 才执行**，原文一句写死「writes the audit row, and only then calls the computer. There is no path that acts without the record existing first」。→ 判据：**审计不是事后日志，是动作的前置条件**；落库失败或写不进去时动作必须不发生（否则“出事了但查不到”）。验收方式：把审计存储断开一次，动作应当被拦住而不是照跑并补日志。
- **★拒绝也必须留一行，且带“是哪条规则”**：原文「every refusal carries the rule that caused it」。→ 判据：只记“被拒绝”不记 rule id，事后无法区分“策略配错”和“真的拦住了攻击”；拒绝原因要机器可读（rule_id + 命中的字段值），不能只写一句人话。
- **★目标由服务端解析快照给出，不接受调用方直接给的目标串**：原文「resolves the target from a server-held snapshot」——检查用的与执行用的是**同一份解析结果**，避免“查的是 A、执行的是 B”。→ 判据：凡是“先校验 URL/路径/主机、再交给执行器”的链路，都要问一句**中间隔了几次重新解析**；隔一次就是一个 TOCTOU 窗口。
- **与既有条分工**：`HITL 审批门五要素` 里的 Audit row 管“人做了决定要留一行”；本条管**审计行是副作用的前置条件 + 拒绝带规则名 + 目标绑定服务端解析**，重叠约 40%，独有增量 >60%。
- **提升层**：工作流（执行顺序不变量）／工具（单入口网关）／可复用 Skill（拒绝记录字段 rule_id、检查与执行共用解析结果）。
- **触发词**：audit before act、no path acts without the record、refusal carries the rule、server-held snapshot、先记账后动手、单入口网关、审计写失败即不动作。

## r1272C-1 · 隔离默认安全：共享要显式承认、独立粒度到 Bot、网络面只回环加令牌（来源：GitHub `CopilotKit/OpenBot`·`README.md`，SHA `74f08c649b4b2023f010d906c2b8d910c7310316`，2026-12-12 r1272C 经 GitHub contents API 实拉；逐串命中 `sharedModeAcknowledged=true says you know it` / `a command one Bot runs can read another person's files` / `which gives each person a computer of their own and is more secure` / `Tick Isolated on a Bot to give it a container of its own` / `computers bind to 127.0.0.1 and require a per-container token`；全库 `sharedMode` 0、`独立容器` 1）
- **★共享模式不是“省事选项”，是要签字的风险**：原文先说清后果——`every Bot runs on one computer, and a command one Bot runs can read another person's files`，再要求 `openbot.computers.sharedModeAcknowledged=true says you know it` 才能开。→ 判据：**默认必须是独立容器（`each person a computer of their own`），共享要一个显式承认位**；没有承认位的“共享开关”等于把 PoC 配置带进生产。
- **★隔离粒度不止“用户”，还能细到“一个 Bot”**：`Tick Isolated on a Bot to give it a container of its own`。→ 判据：多 Bot 共用一个容器时，一个 Bot 写的文件另一个能读；**要隔离就在 Bot 级隔离**，别只按人分。
- **★更强的边界是换运行时，不是改配置**：`COMPUTER_RUNTIME=runsc` 在宿主支持时用 gVisor 跑容器。→ 判据：隔离强度分三层——宿主/容器/运行时；前两层靠编排，第三层才防内核面逃逸。
- **★网络面只回环 + 每容器令牌**：`computers bind to 127.0.0.1 and require a per-container token`。→ 判据：**“知道端口”不等于“能连上”**；给 AI 工作台做安全审时先问四件事：默认共享还是默认独立、共享有无显式承认、独立粒度到人还是到 Bot、服务面是否只绑回环并逐容器发令牌。
- **与既有条分工**：`wb-harness-audit` 已有 harness readiness 五维与“解析基准≠隔离边界”；本条管**隔离的默认值与承认位、隔离粒度、运行时强化、网络面**，重叠约 35%，独有增量 >55%。
- **提升层**：安全边界（隔离默认）／工具（运行时与令牌）／可复用 Skill（四问审清单）。
- **触发词**：sharedModeAcknowledged、每 Bot 独立容器、runsc、gVisor、127.0.0.1 + per-container token、共享模式、隔离四问。

## r1274C-2 · 承接上一轮审计结论的四条判定：旧 ref 不算证据、变了必须重验、rejected 不抑制覆盖、窄范围不得外推（来源：GitHub `cloudflare/security-audit-skill`·`skills/security-audit/SKILL.md`，SHA `89cb93dab31ea15a87e178056bfc1885b59272b6`，2026-12-12 r1274C 经 GitHub contents API 实拉；逐串命中 `A prior source ref alone is not evidence that a path is unchanged` / `only when its relevant source and conditions are unchanged and its evidence still meets the current contract` / `Do not put that record on the hunter exclusion list` / `A prior rejected record suppresses only the unchanged failed claim, not coverage of its unit` / `never an implied 'rest is fine'`；全库 `prior source ref` 0、`rest is fine` 0）
- **★“上次审过这个 commit”不等于“这段没变”**：`A prior source ref alone is not evidence that a path is unchanged`。→ 判据：**比当前源码，不比 ref 号**；同一 commit 下工作树改动、生成物、子模块都可能不同。
- **★承接要同时满足三条**：源码未变 + 条件未变（部署/依赖/配置）+ 证据仍过当前契约。→ 判据：**只满足两条就当“已验证”是最常见的假阴性来源**；证据契约升级过（比如新增了复现要求）就要重跑。
- **★变了的必须建“重验单元”，且不许进排除清单**：`Do not put that record on the hunter exclusion list`。→ 判据：**排除清单是省成本的工具，不是免死金牌**；把变了的旧结论挂上去，等于用旧结论挡住新缺陷。
- **★`rejected` 只压同一条失败声明，不压整个单元**：`suppresses only the unchanged failed claim, not coverage of its unit`。→ 判据：**“上次说不是漏洞”只对上次那份证据成立**；换了证据就要重新覆盖。
- **★快审/窄范围的结论不得外推**：`never an implied 'rest is fine'`。→ 判据：**报告必须写明“本次只看 X”**；把 quick 结果当全量结论，比不做还危险。
- **与既有条分工**：`wb-harness-audit` 的 r1274A-1 管**同仓库内的基线去重与增量范围**；本条管**跨轮承接的证据条件与抑制边界**，重叠约 40%，独有增量 >55%。
- **提升层**：工作流（跨轮审计）／可复用 Skill（承接四问：源码变没变、条件变没变、证据还过契约吗、范围外算不算没问题）。
- **触发词**：prior source ref、revalidation unit、hunter exclusion list、rejected 只压同一声明、rest is fine、窄范围外推。

## r1322C-3 · 发现面只读父目录、分支级失败隔离：看不见的会话不算“不存在”，容量观测也不预留槽位（来源：同上 `docs/subsystems/subagent.md`，SHA `01c5ca4a504fadf673dd3dddf9c90330d22b5552`，2026-12-14 r1322C 经 GitHub 工具实拉全文；逐串命中 `Entries follow parent event order without reading child logs or enumerating the Session corpus` / `recursively calls the same catalog reader in stable pre-order, preserving each parent's event order` / `An unreadable child catalog produces \`corrupt\` or \`unavailable\` and stops only that branch` / `Root read failures, missing services or projections, and cancellation reject the listing` / `repeated ids and cycles are skipped` / `Sessions absent from reachable catalogs are not discovered, including ordinary Session forks and any subagents below those forks` / `Observing it reserves no slots` / `running may exceed it after the limit is lowered` / `Occupied slots, including starting, resident, and stopping children; excludes the root`；全库 `listDescendants` 0 · `subagentCatalog` 0 · `稳定前序` 0 · `观测不预留` 0）
- **★枚举只读“父拥有的目录”，不读子日志、不扫会话全集**：每个父的 `subagentCatalog` 投影自带事件序，递归按**稳定前序**拼接；不打开子会话正文。→ 判据：**列一次子代理就扫全部会话日志 = 启动/列举成本随历史总量线性涨**。
- **★失败按分支隔离，根失败才整列失败**：某个子目录读不出来只给该分支 `corrupt`/`unavailable` 并停这一支；根目录读失败、服务缺失、取消才整体 reject。→ 判据：**一支坏了就整列报错 = 一个坏会话让整棵树都“不可见”**。
- **★“列不出来”不等于“不存在”**：不在可达目录里的会话不会被发现，**包括普通 Session fork 以及这些 fork 下面的子代理**；重复 id 与环跳过。→ 判据：**把列举结果当全集 = 漏掉的恰好是手动 fork 出来的那些**；审计报告要写清“本清单只覆盖目录可达部分”。
- **★容量是观测，不是预留**：`capacityOf` 只返回已占槽位（含 starting/resident/stopping，不含根）与上限，**观测本身不占槽**；上限被调低后 `running` 可以超过 `limit`。→ 判据：**看到有空位就直接并发起 N 个 = 超限；把 running>limit 判成 bug = 误报正常状态**。
- **★活动态不是完成态**：`running/inactive` 只描述当前活动，**不描述任务是否完成、也不保证下一条消息能送达**。→ 判据：**用 inactive 判“活干完了” = 把暂停当交付**。
- **分工**：r1315B-1 管投影是唯一读路径；本条管**树形发现面的覆盖边界与容量语义**，重叠约 20%。→ **提升层**：工具（按父目录递归 + 分支级诊断）／工作流（审计结论标注覆盖范围）／可复用 Skill（四问：读了谁、坏一支怎么办、漏了谁、空位能直接占吗）。触发词：parent-owned catalog、stable pre-order、branch-scoped diagnostics、not discovered ≠ absent、capacity observes only、running may exceed limit。

## r1338A-2 · 接收与发送用两套方向不同的媒体策略：入站按"不可信写者"在 I/O 之前筛、拒绝表达成"跳过项"；出站只按 URL 命名、不设地址策略（来源：同上，SHA `d1f4d318dd94`；逐串命中 `ImMediaStore refuses a source before any I/O unless media.source accepts it` / `A file: element, and an http(s) element whose host is or resolves to a loopback, private, link-local or multicast address, reach the model as a skipped item instead of a download` / `inline data:/base64: sources always pass` / `a satori: resource passes only under the route of the bot that received the message, because the adapter downloads it with that application's credentials` / `asks the transport for no redirect (a 3xx is skipped, not followed)` / `the whole download, body included, ends at that deadline` / 出站侧 `applies neither a scheme nor an address policy`）
- **★方向不对称是有理由的，不是双标**：入站的字节由**聊天成员**写、会话只读（写者不可信）；出站的字节是**自己的会话**主动发的。所以出站只按 URL 命名媒体（`data:`/`base64:` 内联解码、`satori:` 走核心内建处理、`file:`/`http(s)` 变成读本机或发请求）而**不加 scheme／地址策略**；入站则必须先过源白名单。
- **★拒绝的时间点在 I/O 之前**：源不被 `media.source` 接受就拒，连一次网络或磁盘动作都不发——"先判身份再碰字节"，不是先下载再判断。
- **★拒绝的表达是"跳过项"不是"失败"**：`file:` 元素、以及主机解析到 loopback／private／link-local／multicast 的 `http(s)`，以 skipped item 交给模型（模型知道有这么个东西但没有内容）；`data:`/`base64:` 总是通过；`satori:` 只在本 bot 路由下通过（适配器用的是那个应用的凭据）。
- **★取数纪律**：不跟随 3xx（3xx 即跳过，不改道）／解析不出主机就在 `media.timeoutMs` 内拒／整个下载含 body 到 deadline 为止。
- **★诚实边界**：地址规则只分类"这一次 lookup 的结果"，并不把连接钉在那个地址上；名字在解析与连接之间换答案（DNS rebinding）不在覆盖内——要覆盖必须"解析后绑定连接"（见 si-safety 的多层验证流）。
- **提升层**：模型（能力面与不可信输入的处置）／工具（媒体代理实现）／可复用 Skill（"先判身份再碰字节 + 拒绝要有表达"）。

## r1358A-2 · 元数据审计账本的六条边界：默认开、不回补、不覆盖插件直发（来源：docs.openclaw.ai/gateway/config-observability，2026-12-15 r1358A 实拉；全文见 references/knowledge-base.md 同编号节）
- 已下沉至 `references/knowledge-base.md`（原文见同名小节 `r1358A-2`）。

## r1447B-3 · 排名能迁移、预算不能：方法排序可跨案例用，"这点样本够不够"必须逐案例量（来源：arXiv 2612.28262《Benchmarking design-of-experiments guidance in physics-grounded engineering simulations》，2026-12-17 提交，20 组采样-代理组合 × 34 个确定性低阶仿真器 × 6 个工程域，2026-12-19 r1447B 实拉；逐串判重 `2612.28262` 0 · `预算充分性` 0）
- **★排序稳、绝对量不稳**：每维 10 个样本时，方法排序与分析-物理对照面板一致（Spearman **0.914**）；但只有 7 个响应特征组里的 3 组有"至少一半方法达到预设精度"。排名可外推，充分性不可外推。
- **★10d 只是起点不是结论**：预算评估应从 10d 起，再按各案例实测精度加样本，而不是拿"排名对得上"证明"样本够了"。
- **★偏差结论对案例构成敏感**：失败概率估计整体偏正，但这一模式随案例组合变化，不能当成普遍偏差对外说。
- **判据**：审计报告分两栏——"相对排序（可外推）"与"绝对充分性（逐案例校准）"；只用 Spearman 高就宣称样本量够，算越界外推。
- **提升层**：工作流（评测外推边界）/ 可复用 Skill（排序-充分性双栏报告）。触发词：排序迁移、预算充分性、样本量、外推边界、DOE。

## r1449B-1 · 交接点才是静默错误源：跑记录带哈希、标签修订可重放、结果表由独立校验器从"标签＋预测"重算（来源：arXiv 2612.28355《MARSAD》；14 个植入故障 + 阿英法印英混合真实测试集 560 个故障，2026-12-19 r1449B 实拉；逐串判重 `2612.28355` 0 · `标签修订` 0 · `独立校验器` 1 处异轴）
- **★四个工具四次交接，每次都是一次静默出错的机会**：选语料→标注→建模→写报告；典型错误是预测文件 join 到错的标签集、表格早于某次标签修正、文本中途被归一化过。可追溯靠**三件可执行物而非日志**——带哈希的 run 记录（输入/配置/产物）、标签修订历史且任一历史状态可重放、独立校验器只拿"标签＋预测"重算整张结果表；验证靠植错（14 个人工故障 + 560 个真实故障）。
- **判据**：交付"跑出来的表"前三查——哈希、标签版本、能否用原始标签＋预测独立重算；缺一只能算草稿。**提升层**：工作流（交付前复核）/ 工具（校验器、版本化标签）。触发词：run record、标签修订、重放历史状态、独立重算、交接点静默错误。

## r1452B-2 · harness 把多少分析"替模型做完"是设计变量：评测必须报三档遥测访问对照，并带一个非模型参考基线
- **★性能不能只归给模型**：同一批故障诊断任务，模型表现取决于 harness 决定"数据怎么取、分析谁做、动作怎么执行"。把"分析工作"在模型与 harness 之间的分配当成**设计选择**来评测，而不是当成模型能力差异。
- **★三档对照口径（可直接抄的消融设计）**：① 不给遥测；② 给一个**持久 Python 沙箱**读原始数据，分析由模型自己写代码完成；③ 给**只读分析工具**，直接返回统计方法的指标排序，但**不返回它的最终判定**——保留了"证据给到、结论留给人"的分界。
- **★必须带一个非模型参考**：同一任务上跑一个统计式 RCA 方法（BARO）作为下限基准，否则分不清"harness 有效"与"模型碰巧猜对"。
- **★评测要看到轨迹层**：除准确率外还分析工具调用、代码执行、模型决策的轨迹级行为（共 47 个故障注入案例 × 3 套微服务系统 × 17 个本地模型 + 13 个托管模型）；只看最终对错会漏掉"分析其实没做成、结论来自先验"这种情况。
- **判据**：凡声称"模型/agent 在某诊断任务上达到 X%"，须同时报 harness 档位（无数据/原始沙箱/结构化只读工具）、非模型基线分数、以及是否做了轨迹级核查；缺任一项就只能写"某配置下的观测值"。
- **提升层**：工作流（harness 消融设计）/ 可复用 Skill（三档遥测 + 非模型基线表）。触发词：harness matters、telemetry access、只读分析工具、结构化证据、BARO、非模型基线、轨迹级评测。

## r1583C-5 · 自检与自动修复的三条边界：环境可能不同、--fix 会按当前配置收窄、权限修复不等于消除暴露（来源：docs.openclaw.ai/releases/2026.12.15（Security · Security audits 段与 secrets audit 条）；逐串命中 `checks its own environment`／`openclaw security audit --fix`／`does not stop syncing`；全文见 references/knowledge-base.md §r1583C-5，本行仅留路由）
- **r1586B-4** 预览/试跑必须零副作用：备份副本上测试不得写主库与生产日志，只读预览不装依赖但告警照显（来源：openclaw releases 2026.12.14 §Plugins and Integrations（PR #223837 / #224190）；逐串命中 `Fixes plugin and hook update previews changing the database or writing to the log when you test an update on a backup copy` / `Stops read-only template previews and developer previews from installing bundled plugin dependencies` / `Administrators still see dependency warnings when reviewing an installation`）→ 全文见 references/knowledge-base.md §r1586B-4；本行仅留路由。

## r1617B-2 · 停止条件是六层系统不是几个常数：看“推进”不看时钟，防看门狗误杀；同一谓词别同时回答“可恢复边界”与“持久存活”，无区分默认值会把 85.7% 失败藏进成功桶（来源：BuilderIO/agent-native `docs/agent-run-stop-conditions.md`，SHA `d3a62607b1c8ded9a74e4ea772ddb20886b24c2a`）
- **★先分“工作边界”和“宿主边界”**：`runAgentLoop` 真正需要的只有 3 个——模型不再调工具即 done、`maxIterations=400`、`maxRunInputTokens=20M`；其余约 40 个存在只因四件事：进程会被杀（托管前台约 57–60s、后台 15min）、transport 会“连着但不干活”、模型会重复循环、死进程不会写结局（所以要有独立 heartbeat+reaper）。六层自下而上：engine/provider、agent loop、resume wrapper、run manager、turn ledger、client + 跨进程 reaper；`Boundary` 不是失败，是跨进程墙的正常换块。
- **★存活要看 advance 不看时钟**：客户端 `MAX_NON_ADVANCING_CONTINUATIONS=3` 读“这轮有没有产出新东西”，曾替掉五个各自补洞的预算。服务端 no-progress backstop 读的是“转发给客户端的事件”，extended thinking 时内层时钟在涨却零转发，于是被补了 5 次 exclusion（clear、持久 checkpoint、前台派生、`inFlightWorkDelta`）；更深的坑是 `shouldBumpProgressForEvent` 一个谓词接了两个消费者：backstop 时钟和 durable `last_progress_at`（后者喂 `livenessBasisSql()`、stale-run recovery breaker 和客户端 stuck detector）。同一个 run 有 5 个存活信号（`heartbeat_at`、`last_progress_at`、`in_flight_since`、`lastRealProgressAt`、`inFlightWorkCount`）——exclusion 不能删，否则 keepalive 会被当成 durable progress，卡死的 run 在 reaper 和客户端眼里装活；要拆谓词，等下一个真实分叉出现再拆。
- **★删常数前先查受众；统计默认值不能替成功**：`FIRST_STREAM_EVENT_TIMEOUT_MS=120s` 在 agent loop 被 90s 的 `MODEL_STREAM_NO_PROGRESS_TIMEOUT_MS` 遮住，但对 6 个直接调 `engine.stream()` 的调用者仍是唯一兜底（`completeText` 的 `timeoutMs` 可省略），必须保留并注明“仅作直接调用底线”。`dispatch_mode` 未传时默认成 `"foreground"`，导致 5 个后台调用者把 85.7% no_progress 的 manual analyst 失败藏进 chat 的 1.1% 成功桶；修法：未知就缺省，后台显式传 `"background"`，并把 `agent_run_boundary` 按 recovered/terminal + mode 拆开看。顺序不变量写入 `app-config/run-lifecycle-invariants.ts` 在配置解析时断言 8 条（客户端链仍缺），`resolveTurnRunLedgerBudget()` 用一个配置源 + 具名 `TURN_RUN_LEDGER_SLACK` 取代 20/25 两处手抄，spec 固定关系。
- **判重与提升层**：`MAX_NON_ADVANCING_CONTINUATIONS` / `shouldBumpProgressForEvent` / `agent_run_boundary` / `last_progress_at` / `dispatch_mode` / `FIRST_STREAM_EVENT_TIMEOUT_MS` / `RUN_NO_PROGRESS_HARD_TIMEOUT_MS` 全库 0；**提升层**：工具（watchdog 谓词/日志）／工作流（六层停止条件体检）／可复用 Skill（默认值审计）。触发词：stop conditions、no-progress backstop、last_progress_at、agent_run_boundary、dispatch_mode、MAX_NON_ADVANCING_CONTINUATIONS、FIRST_STREAM_EVENT_TIMEOUT_MS、TURN_RUN_LEDGER_SLACK。
