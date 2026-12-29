# 网关与本地服务加固

**一句话结论：加固不是"多开几个开关"，而是先把暴露面收到"只有必要方能到"，再承认自带限流只防猜不防量、体积上限必须硬失败、令牌只在哈希与安全 cookie 里。**

> **[kb-split-v2] 2026-12-26 两层索引改造**：原有 72 节 / 144787 B 正文已**逐字外置**到 `kb/` 下 3 个分片（单片 ≤60000 B，节不被切断），本文件只保留原始说明 + 分片索引。查法：先在本表定位片号 → `Grep` 该片 → 读 1 节。原文字未改、只换路径。

## 分片索引

| 片 | 文件 | 节数 | 字节 | 首节 | 末节 |
|---:|---|---:|---:|---|---|
| 1 | `kb/001.md` | 31 | 59,225 | r1389B-1 · 暴露面先收窄：默认不必公开可达，只对三方可达 | r1514C-3 · 短期凭据绑定签发者生命周期，不只靠 TTL（来源：同页；逐串命中 `F |
| 2 | `kb/002.md` | 23 | 58,192 | r1517B-2 · 解释器的启动期变量与选项是审批盲区：`BASH_ENV`/`ENV`  | r1566C-2 · 崩溃重启要退避并熔断，"五连败"后停手；健康一分钟才清零（来源：doc |
| 3 | `kb/003.md` | 18 | 27,287 | r1567B-3 · 渠道账号健康要分三档，重连给两分钟宽限；"必须人去修"才叫 block | r1611C-2 · 把 OAuth 会话搬到长期调度机：目的机 init 生成自己的 ho |

## r1397A-1 · 声明式权限不等于生效：RBAC 表在、API 照样 200，但没有执行插件就全放行（来源：docs.langflow.org/authorization，52,400 B，2026-12-17 r1397A 实拉；逐串命中 `Role-based access control on this page requires a plugin` / `without that plugin, all requests pass regardless of roles or shares` / `Langflow seeds three built-in system roles ... These roles cannot be deleted` / `Role assignments take effect only after an enforcement plugin is registered` / `Without a plugin, API responses succeed but access is not restricted` / `Write an audit log row for every authorization decision and share-administration action`）
- **★权限被拆成两层：角色/赋值/分享是数据模型，判定靠执行插件**。平台把表建好、接口给你调，但"谁来判"是插件——两层可以只装上面那层。
- **★缺执行器时是"无声 fail-open"**：所有请求照常通过，创建角色、分配角色、查分享全部返回成功，**唯独访问没被限制**。→ 判据：配完 RBAC 必须拿一个**应当被拒**的账号实测一次 403/拒答，测不到拒绝就等于没配；平台的成功响应不是验收证据。
- **★系统角色是策略同步的起点、不可删**：三个内置角色供插件对齐用，删它们等于改基线。
- **★审计要覆盖"判定"与"授权管理动作"**：每次授权决策、每次分享管理都写一行——只记业务操作会漏掉"谁在什么时候放开了谁"。
- **判重**：`engineering/agent-capability-assembly` r1392C-3 讲护栏 fail-open（审批没人接就放行）；本条讲**声明面与执行面分离**——声明本身完全正常、缺的是执行器，而且平台不报错。
- **提升层**：工具（平台 RBAC 语义）／工作流（上线验收必含"拒一次"）／可复用 Skill（权限上线检查单）。

## r1397A-2 · 审计与变更同一事务：事件写不进就回滚；删资源不删事件，排除清单只改未来（来源：docs.langflow.org/audit-logging，56,361 B，同轮实拉；逐串命中 `records an append-only history of flow and project changes: who made the change, which resource it was, when it happened, and whether it succeeded` / `saves a flow or project change and its event in the same database transaction. If the event cannot be saved, the change is rolled back` / `By default, events are stored for 90 days` / `Cleanup deletes according to the event's time` / `Deleting a flow, project, user, or API key does not delete its associated events` / `LANGFLOW_AUDIT_EXCLUDE_EVENTS=project:delete,flow:*,*:delete` / `The setting does not delete events that were already stored` / `Another user can view events for flows they own and events they made themselves`）
- **★审计不是异步旁路，是变更的一部分**：事件与变更**同一事务**，事件写不进就**回滚变更**。→ 判据：审计表写失败时业务是否还能提交；能提交的"审计"只是日志，不是留痕。
- **★一条事件记四件事**：谁、哪个资源、什么时候、**成功与否**；同一 HTTP 请求的多条事件共享一个请求 id，成功事件还列出被写入的字段名——回滚要能按请求 id 聚合。
- **★保留与清理按"事件时间"算，默认 90 天**；改保留天数只影响将来的清理，不追溯。
- **★实体删除不级联删事件**：删流程/项目/用户/API key 都不删它的事件——留痕的价值就在实体已经不在时。
- **★排除清单只影响未来事件，且不删历史**（`flow:*`、`*:delete` 这种通配可整类关掉）。
- **★可见性按"拥有或本人"**：别人只能看到自己拥有的流程的事件、以及自己做过的事件；流程删除后又没装执行插件时，前所有者只能看自己做过的那部分。→ 判据：**审计可见性 ≠ 审计完整性**，安全事件取证要找平台侧而不是问前 owner。
- **提升层**：工作流（留痕设计四问：同事务吗、记成败吗、删实体留痕吗、谁能看）／可复用 Skill（审计制度检查单）。

## r1398A-1 · 请求级参数覆盖默认全开：UI 上的"API"标记只是生成示例，服务端照样收别的字段（来源：docs.langflow.org/deployment-tweaks-policy，35,411 B，2026-12-17 r1398A 实拉；逐串命中 `By default, a caller can change almost any field, not only the fields marked API` / `The API button adds marked fields to the generated code snippets, but it does not stop the server from accepting other tweaks` / `permissive (default)` `declared` `off` / `If a flow marks none, it behaves like permissive` / `Callers can still send the chat input (input_value) and session_id` / `Additional MCP fields are tweaks, so they are refused` / `A refused tweak fails the run with 422 ... The extra keys are not applied` / `Existing servers keep the default permissive behavior until you set this variable`）
- **★"标了 API"不等于"只收 API 字段"**：编辑器里的 API 按钮只把字段写进示例代码，**不阻止服务端接受其他参数**；默认 permissive 下"几乎所有组件字段"都能被调用方改。→ 判据：交付 API 前先问"调用方还能改哪些没标的字段"，答不出来就是没设策略。
- **★三档策略：permissive（默认）/ declared / off**；`declared` 只放行标了 API 的字段——但**某个流一个字段都没标时会退回 permissive**。→ 判据：**白名单的空集必须当拒绝处理**，否则"声明式"在没标字段的流上等于全开，是比不配更危险的假安全。
- **★off 只关 tweaks，不关输入**：`input_value` 与 `session_id` 不算 tweak，仍可传；但**带附加字段的 MCP 工具在 off 下会被 422 拒**。→ 判据：按调用形态选档（纯提示词工具可用 off，带附加字段的只能 declared/permissive），别一刀切关死。
- **★拒绝是"全有或全无 + 指名"**：422 `TWEAKS_REFUSED` 列出被拒字段，且"extra keys are not applied"——不会部分生效。→ 判据：看到 422 先按 `fields` 逐项剔，别以为"改小一点就能过"。
- **★升级不改默认**：老部署不设变量一直是宽松档——安全基线要显式写进部署清单，别指望版本升级自动收紧。
- **判重**：`r1397A-1` 讲"权限表在、执行插件不在"，本条讲**同一层的参数覆盖面**——权限放行之后的"能改什么"仍默认全开，重叠 <30%。
- **提升层**：工具（API 覆盖语义）／工作流（上线清单加"钉策略档 + 标满 API 字段 + 拒一次验证"）／可复用 Skill（API 暴露面检查单）。

## r1405A-2 · 打包边界是硬约束：只准常规文件、限大小层数条目、确定性产物拒覆盖、包脚本与生命周期钩子一律拒（来源：同上批次实拉 `cli/templates.md`；逐串命中 `regular files only` / `at most 1 MiB per file, 20 MiB across bundled dependencies, 4,096 entries per folder, 4,096 selected bundled files in total, and 16 directory levels` / `Links, nonregular files, unsafe portable paths, overlapping bundled directories` / `Project validation rejects package scripts and lifecycle hooks` / `build` creates a deterministic `.tgz` and refuses to overwrite an existing file`）
- **★依赖选择有六条硬顶**：只用**常规文件**、单文件 ≤1 MiB、内置依赖合计 ≤20 MiB、单目录 ≤4,096 条目、全局选中文件 ≤4,096、目录深度 ≤16 层；`.git` 与 `node_modules` 一律排除（大小写不敏感）；**链接、非常规文件、不安全可移植路径、重叠打包目录、技能身份或落地路径冲突**直接拒。
- **★构建可控**：`create` **拒绝合并进非空目录**；`build` 产出**确定性 .tgz** 并**拒绝覆盖已有文件**；`validate` 与 `build` 接受项目目录符号链接但先解析到真实根。
- **★包脚本是攻击面，校验期就拒**：项目校验**拒绝 package scripts 与生命周期钩子**——打包物不该在收件方机器上"装的时候自动跑"。
- **★审核后改字节=拒装**：Build 与 Add **保留可执行位**，并**拒绝审核后对源字节、可执行位或目录成员的改动**；其余权限位在打包/安装时归一化。
- **判重**：`refuses to overwrite` 库内 10 处（安装器不覆盖语义），本条独有增量是**确定性产物 + 六条边界顶 + 审核后不可变**三项组合（独有 ≥50%）；判为合并保留。
- **提升层**：工具（打包器参数）／工作流（分发前体检）。触发词：regular files only、20 MiB、4,096 entries、16 directory levels、deterministic tgz、post-review drift、lifecycle hooks rejected。

## r1405C-3 身份文件导入的三道硬边界
来源：docs.openclaw.ai 的 `cli/agents.md` 身份文件与 set-identity 段。
**编码是原子门**：身份文件必须是合法 UTF-8，编码非法时导入直接失败，**已保存的身份一点不动**——不写半份、不覆盖。

**头像路径不得逃出工作区**：头像按工作区根解析，即使绕符号链接也不能越界；本地工作区内的头像文件限 2 MB，而 `http(s)` URL 与 `data:` URI 不吃这条本地体积限制（别拿它当绕过体积上限的正当手段，只是口径不同）。

**参数只选目标，不改持久配置**：`--workspace` 与 `--identity-file` 只用来选 agent 或身份文件，**不会**写 `agents.entries.*.workspace`；要真正搬家得改配置项再按重启提示确认。同一个工作区命中多个 agent 时命令直接失败、要求改传 `--agent`，不替你挑。显式空值或纯空白被拒；非空源路径会保留首尾空格，需要精确选中就得在 shell 里加引号。

**JSON 输出两个字段别混**：`workspace` 是本次解析出的身份目录（来自 `--workspace`、身份文件的父目录，或 agent 自身工作区），只有在完全靠命令行标志提供身份、没有身份目录时才为 null；`storedWorkspace` 才是该 agent 持久化的工作区。

## r1406A-2 归档的环境证明闸：拿不到"环境已消失"的证据就不许归档
来源：docs.openclaw.ai 的 `cli/sessions.md` 归档段。

**云 worker 会话的归档是"先收环境再落状态"**：存在活跃 placement 时，Gateway 依次**停 worker → 核对它的工作区 → 回收环境**，全部完成才归档。

**没有证据就拒绝**：placement 仍在过渡，或者失败了但**拿不出环境已经消失的证据**，会话就**保持未归档**——正确动作是等 placement 稳定后重试，而不是反复重发归档。

**阻塞要报点，不要硬等**：回复、终端或 worker 停不下来时，归档**报出阻塞点并保留会话与其已保存文件**；按错误里的恢复步骤处理后才能再归档。管理员可凭错误里给的 run 或 claim ID 到日志里查卡住的清理。

**判据**：归档成功 = 环境确已回收 + 状态已改；只改状态而环境还在飘，会把"已归档"变成一句谎话。

## r1507B-1 · 隔离优先于密度：并发度就是隔离开关，调高并发等于把"单任务故障域"换成"共享命运域"（来源：activepieces.com/docs/install/guarantees/reserved-resources.md，3,806 字符，2026-12-21 r1507B 实拉；逐串命中 `Every flow runs alone in its own worker, with a guaranteed slice of CPU and memory that nothing else can take` / `We chose this: isolation over density` / `The worker is OOM-killed with MEMORY_LIMIT_EXCEEDED, the run is requeued and retried elsewhere` / `About 300 MB of a 1 GB budget is overhead for a warm process with pieces loaded` / `Running AP_WORKER_CONCURRENCY higher packs multiple flows into one container and reintroduces the shared fate it removes` / `a single OOM takes down all in-flight jobs in that container` / `To handle larger work, split it into multiple flows`；全库 `isolation over density` 0 · `共享命运` 0）
- **★同一台机器上"能跑几个"和"出事死几个"是同一个旋钮**：并发度 1 时每个容器只跑一个任务，OOM 只杀自己这个 job，其余在飞任务不受影响；并发度一提，多个任务塞进同一容器、共用同一个 CPU/内存上限，**一次 OOM 带走容器里全部在飞任务**。→ 判据：把并发度当"故障域开关"而不是"吞吐旋钮"；本地同时跑多 agent/多任务时，一个进程跑多个任务＝共享命运，要隔离就一个任务一个进程。
- **★内存预算要先扣常驻开销**：1 GB 配额里约 300 MB 是热身进程 + 已加载插件的固定开销，真正属于任务的是剩下的部分。→ 判据：算"这个任务要多少内存"用**可用额 = 配额 − 常驻**，别拿总配额当任务预算，否则压着上限跑必然 OOM。
- **★任务变大先拆任务，不要先加并发**：官方给的扩容路径是"拆成多个流程（一个流程用 webhook 调另一个，或每个只处理更小的一批）"，而不是提高单容器并发。→ 判据：先拆再并；用并发换吞吐会同时把隔离保证退掉。
- **与 `si-safety`（沙箱/权限面）分工**：那条管"能碰到什么"，本条管**资源与故障域怎么切**（同机多任务的 OOM 半径）。→ **提升层**：工作流（并发与故障域设计）／工具（容器资源上限语义）。触发词：isolation over density、AP_WORKER_CONCURRENCY、MEMORY_LIMIT_EXCEEDED、shared fate、300 MB overhead、split into multiple flows。

## §r1566C-2 · 崩溃重启＝退避序列＋五连败熔断＋健康一分钟清零；归属不可判定就停手，修复要按层（全文见 `references/knowledge-base.md` §r1566C-2，本行仅留路由）
- 要点：**1/2/4/8 秒退避、连续五次快速失败停手、健康一分钟才清零**；**不接管自管实例**；**捆绑运行时坏了重装应用，全局 CLI 修不了**。提升层：工具／工作流／可复用 Skill。

## r1580B-4 网络特权选项：同意只是放行，告警不消
- 见 references/knowledge-base.md §r1580B-4（网络特权需显式同意、重建重确认、同意后审计仍标记）。

## r1585C-1 · 撤销的粒度必须与被授予的粒度一致：移设备不等于退成员，无发送者事件默认拒绝（来源：docs.openclaw.ai/releases/2026.12.19.md（130,102 B / 12,087 词，2026-12-24 r1585C 实拉），Security and Privacy 段；逐串命中 `Stops events without a sender from using a former member’s permissions in older sessions` / `Removing a device alone does not end membership` / `A separate sign-in can still grant access under its own permissions`；全文见 references/knowledge-base.md §r1585C-1，本行仅留路由）
- **r1587B-3** 配对批准默认只给 DM 访问，owner 要显式 --owner（来源：openclaw releases 2026.12.11 §Security and Privacy；逐串命中 `Changes openclaw pairing approve to grant DM access only by default. Add --owner during approval if you want to make the sender the first command owner`）→ 全文见 references/knowledge-base.md §r1587B-3；本行仅留路由。
- **r1588A-2** 配置保存前用「拟生效值」做安全预检：命令行 override 不当免检，离线写不在覆盖内（来源：openclaw releases 2026.12.20 §Security and Privacy；逐串命中 `Stops a running Gateway from saving a network setting that would prevent it from restarting with authentication off. / The check uses the proposed bind address even if a command-line override keeps the current listener local. / Offline configuration writes are not covered.`）→ 全文见 references/knowledge-base.md §r1588A-2；本行仅留路由。
- **r1590A-6** 显式写出的 `:22` 不能被默认值归一化吞掉（来源：openclaw releases 2026.12.8 §Native Apps；逐串命中 `Fixes saved Linux Gateway SSH profiles dropping an explicitly entered `:22`, which could silently connect through a different port from your OpenSSH host alias.`）→ 全文见 `references/knowledge-base.md` §r1590A-6；本行仅留路由。
- **r1590C-3** 路径匹配按「段」精确：/hooks/j 不能撞上设备加入的 j 段限流（来源：openclaw releases 2026.12.8 §Plugins and Integrations；逐串命中 `Fixes the Gateway device-join handler intercepting unrelated hook, plugin, canvas, and Control UI HTTP paths containing a `j` segment (such as `/hooks/j`) and charging them against the device-join rate limit.`）→ 全文见 `references/knowledge-base.md` §r1590C-3；本行仅留路由。
- **r1591B-4** recover-lock 要穷尽锁的位置：漏掉系统临时目录里的旧锁，照样挡住 Doctor 并让更新回滚（来源：openclaw releases 2026.12.11 §Updates and Maintenance；逐串命中 `Fixes `openclaw gateway recover-lock` missing old Linux locks in the system temporary directory that can block Doctor and roll back updates.`）→ 全文见 `references/knowledge-base.md` §r1591B-4；本行仅留路由。
- **r1591C-3** 配置变更同时重载插件和频道时别互相等：两条重载串成串行会把回话/频道重启卡到 5 分钟（来源：openclaw releases 2026.12.20 §Plugins and Integrations；逐串命中 `Fixes replies and channel restarts stalling for up to five minutes when a configuration change reloads both a plugin and a channel.`）→ 全文见 `references/knowledge-base.md` §r1591C-3；本行仅留路由。
- **r1592C-4** 什么都还没发就失败的 WebSocket 升级要回 HTTP 503，不能静默断开——客户端才知道这是可重试的失败（来源：openclaw releases 2026.12.12 §Plugins and Integrations（PR #209853）；逐串命中 `HTTP 503 instead of a silent disconnect / fails before the Gateway has sent or queued anything`）→ 全文见 `references/knowledge-base.md` §r1592C-4；本行仅留路由。
- **r1611B-1** 配置模板里未设置的 ${VAR} 保留字面量、绝不换成空串，错误要往下游炸出来（来源：Thysrael/Horizon docs/configuration.md 41,276 B，2026-12-25 r1611-B 经 GitHub MCP 实拉；逐串命中 `Unset variables are left as` / `fail loudly downstream`）→ 全文见 references/knowledge-base.md §r1611B-1；本行仅留路由。
- **r1611C-2** 把 OAuth 会话搬到长期调度机：目的机先 init 生成自己的 host ID，本地完成 OAuth 后只经 SSH/受保护通道传 credentials.json，保留目的机 host.json 与 owner-only 权限，后续刷新由目的机单一凭据库负责，并在实际调度容器里跑一次 check（来源：同上 docs/chatgpt.md；逐串命中 `Let the destination own subsequent token refreshes` / `Avoid using the copied session from two independent credential stores` / `from the actual scheduled account/container before scheduling a digest`）→ 全文见 references/knowledge-base.md §r1611C-2；本行仅留路由。
