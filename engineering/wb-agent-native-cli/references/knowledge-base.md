# 知识库（wb-agent-native-cli）

> 正文保留常驻操作手册；本文件保存学习轮原文条目，按 rXXXX 或关键词检索。

> **[kb-split-v2] 2026-12-26 两层索引改造**：原有 48 节 / 116480 B 正文已**逐字外置**到 `kb/` 下 2 个分片（单片 ≤60000 B，节不被切断），本文件只保留原始说明 + 分片索引。查法：先在本表定位片号 → `Grep` 该片 → 读 1 节。原文字未改、只换路径。

## 分片索引

| 片 | 文件 | 节数 | 字节 | 首节 | 末节 |
|---:|---|---:|---:|---|---|
| 1 | `kb/001.md` | 22 | 56,884 | r1222C-3 · 网站对 agent 的可达性要打分，不是靠“应该能用”（来源：Deep | r1540C-3 · 命令面分三类、作用域各不同：指令可链但要分清"改下一条"还是"改整个会 |
| 2 | `kb/002.md` | 26 | 59,566 | r1546B-3 · 程序化工具面的契约：cell 之间不传变量、过期 runId 不等于没 | r1616C-1 · Agent 不点 UI：能力只定义一次，UI 与 agent 共用一个 |

## r1192B-2 · 临时资源清场要独立动作 + 对端确认：清理失败与业务动作分开报，已完成写入绝不重放（来源：raw.githubusercontent.com/jackwener/OpenCLI/main/README.md 24,207B，2026-12-09 r1192B 一手 raw 实拉；逐串命中 `Cleanup uses a dedicated action, so older extensions reject it without releasing the lease, and requires an extension acknowledgement` / `If cleanup fails or the extension is too old, a warning reports it separately from the site action` / `Retry explicit browser cleanup, or close a remaining one-shot adapter tab manually; do not repeat a completed site write` / `This opts into closing only the current lease's owned tab ... existing user pages and other sessions are preserved`）
- **★清场不是业务命令的收尾副作用，而是一条独立动作**：临时标签页/租约的关闭要走 `close` 这类专用动作，并等对端确认；老版本对端没有这个动作时会**拒绝请求且不释放租约**，不能假装清理成功。→ 判据：**"业务返回成功"不等于"临时资源已收干净"**——把清理做成隐藏收尾，失败时无人知道租约还挂着。
- **★业务结果与清理结果分开报，清理失败不回滚已完成业务**：站点动作已成功、清理失败或对端太旧时，另发一条警告；重试只重试显式清理，或让用户手动关掉残留的一次性标签页，**绝不用重跑业务动作来"顺便"清理**。→ 判据：**用重放已完成写入来修清理问题 = 把一次成功变成两次副作用**。
- **★只关本次租约拥有的临时页，用户页面与其它会话保持原样**：清场范围按 lease/owned tab 划，不能按"浏览器里所有页"划；这样清理才是可选的收尾，而不是破坏用户现场。→ 判据：**清场权限必须与创建权限同界**——谁开的临时资源谁关，未拥有的页面一律不碰。
- **与既有条目的边界**：仓库已有 r1069B 的"CLI 四约束（可组合/自描述/JSON/确定性）"、r1087B 的"隐式守护/双层超时/默认人读/危险默认显式关"与 r1070C 的"非交互优先/幂等重试/dry-run"；本条新增的是**清场独立动作、对端 ack、业务与清理分报、只重试清理不重放业务、owned-tab 边界**，重叠约 40%，独有增量 >60%。
- **提升层**：工具（清场动作与 ack 契约）/ 工作流（成功与清理分账）/ 可复用 Skill（租约边界）。

## r1253A-3 · 只人类能做的步骤，交给一个"向导脚本"并逐步确认；agent 不许自己端到端跑（来源：GitHub `mattpocock/skills`·`skills/engineering/wizard/SKILL.md`（SHA `c4294ad8`，2026-12-12 r1253A 经 GitHub MCP 实拉；逐串命中 `walks a human, step by step, through a manual procedure` / `opens each URL, says exactly what to click and copy, captures the values, writes them where they belong` / `shows how many stages are left` / `Don't run it end-to-end yourself: it opens browsers and blocks on human input. Trace it statically instead` / `ask_secret for anything secret` / `set_secret only the values CI actually needs` / `confirm before any irreversible action` / `A wizard is ephemeral by default`））
- **★把"只有人能做"的步骤固化成向导脚本，而不是每次口头重讲**：开哪个 URL、点哪几个菜单、复制哪个值、写进 `.env` 还是 CI secret——全部写成 `stage`，一屏一步、显示还剩几阶段。→ 判据：**同一个开通流程被讲第二遍就是浪费**；脚本化后，下一次是"跑脚本"而不是"再问一遍 AI"。
- **★先读仓库再定阶段，不许冷启动开问**：扫 `.env*`、README、`docker-compose*`、框架配置、`.github/workflows/*` 里的每个 `secrets.*` / `vars.*` 引用——**每一个被引用的 secret 都是向导必须产出的值**。→ 判据：**"CI 里少一个 secret"这类故障，在写阶段时就该被穷举掉**。
- **★每个值要能回答三件事才算定清楚**：人在哪里拿到它、它写到哪里（`.env` / GitHub secret / 两者 / 纯动作不产出值）、它是秘密还是公开（秘密必须走隐藏输入 `ask_secret`）。→ 判据：**说不清落点的值，最后一定落在聊天记录里**——那是最差的存放位置。
- **★库代码整块复用，只写阶段**：模板里 `STAGES` 标记以上的部分每个向导都相同（进度、确认门、跨平台开 URL、隐藏输入、幂等 `.env` upsert、`gh secret` 写入、收尾摘要），**永不手改**；agent 只负责替换阶段。→ 判据：**手改库代码会让每个向导各长一套 bug**；一致性本身就是可用性。
- **★agent 不许端到端自跑，改静态追踪验收**：向导会开浏览器并阻塞等人输入；正确做法是 `bash -n` + shellcheck + **逐条核对"阶段一列出的每个值都被捕获且落到声明的位置"、"每个 `set_secret` 名字与 CI 里的 `secrets.*` 完全一致"**。→ 判据：**"我跑过了"在需要人操作的脚本上是假证据**；静态追踪才是这里的一等验收。
- **★默认一次性，只有"要长期复用的开通路径"才入库**：一次性迁移/开通跑完即删；确需重复的，提交并 README 链接，让下一个人跑脚本而不是再问 AI。→ 判据：**把一次性脚本当资产囤积，等于给仓库加垃圾**。
- 与既有"把软件包成 agent CLI"的分工：那条是**给 agent 用的 CLI**；本条是**给人用的向导 CLI**，方向相反但同一套脚本化纪律，重叠约 20%，独有增量 >75%。
- 提升层：工具（wizard 模板与 helpers）/ 工作流（人工步骤脚本化） / 可复用 Skill（向导阶段设计法）。触发词：wizard、向导脚本、ask_secret、set_secret、幂等 upsert、静态追踪、一次性脚本。

## r1317A-3 · 壳层承担例行工作：不要把编排缺口变成用户清单（来源：GitHub `paperclipai/paperclip`·`rules/product-harness-responsibility.mdc`，SHA `429718158310ecfb624d860ce45f0e7563d9aa5c`，2026-12-14 r1317A 经 GitHub 工具实拉全文；逐串命中 `If the system knows the next step and can safely perform it under existing authority, the harness owns it` / `Implement routine retries, reconnection, lease maintenance and finalization in the owning service` / `Do not turn orchestration gaps into user checklists` / `Each control and detail must enable a real decision, resolve uncertainty or help use a result` / `Keep normal operation quiet` / `Never hide blockers or imply progress that has not occurred` / `Do not ask task users to certify infrastructure facts`；全库 `例行重试` 0 · `编排缺口` 0 · `用户清单` 0 · `基础设施事实` 0 · `certify` 9 处均为 EI 证书 CLI 语境）
- **★能做且有权做，就该壳层做**：重试、重连、租约续期、收尾落定属于**拥有该能力的服务**，不是用户的待办；系统知道下一步且能在既有权限内安全执行时，别把它变成"请用户确认""请用户手动重试"。→ 判据：**用户清单里出现"再点一次""确认网络"= 把内部缺口外包给了人**。
- **★每个控件都要换来一个真实决策**：一个按钮、一行详情必须让人**做出选择、消除不确定、或帮助使用结果**；内部瞬时状态与内部标识符不进默认视图。→ 判据：**只为"显得透明"而摆出来的信息 = 噪声，会稀释真正的阻塞信号**。
- **★常态要安静，阻塞不许藏**：正常运行时只给简短、有服务端观测依据的状态；**不许隐藏阻塞，也不许暗示尚未发生的进度**——假进度比没有进度更坏。
- **★不让用户为基础设施事实背书**：网络、租约、存储这些事实由系统自己取证并呈现，**不要求任务使用者去"确认"或"证明"**。→ 判据：**让用户确认基础设施 = 把系统责任转嫁给最没有证据的人**。
- **★改动范围只限被改的流程**：按本条只审"改过的流程"，**不要求顺带重设计无关部分**。→ 判据：**拿新规则去翻旧账 = 范围失控**。
- **分工**：r1286A-1 管会话选择器的精确优先与歧义即失败；本条管**壳层职责边界与默认视图纪律**，重叠约 20%。→ **提升层**：工作流（壳层职责清单）／工具（默认视图过滤与状态来源）／可复用 Skill（三问：这步系统能不能自己做、这个控件换来什么决策、用户在被要求为什么背书）。触发词：harness owns it、routine retries in owning service、orchestration gap to checklist、control enables a decision、quiet operation、no implied progress、certify infrastructure。

## r1419C-1 · CLI 的三条硬语义：非交互≠只读、只读有专属姿态、退出码编码"有没有动过状态"（来源：docs.openclaw.ai `cli/doctor/running` 38,078 B，2026-12-18 r1419C 实拉；逐串命中 `suppresses prompts, not writes` / `For read-only diagnosis, use` / `and names the blocker; no state migrations ran` / `left deferred at final validation exit` / `pending work can still exit` / `Scripted callers must still check the process exit status`）
- **★给 CLI 封壳时必须把"交互性"与"写权限"拆成两个正交维度**：`--non-interactive` 只压提示（prompts），**不阻止写**；真正的只读要走专属姿态（`--lint` / `--json` 之类），且官方明说"普通的非交互运行也可能复制旧配置、迁移状态"。→ 判据：**把 --non-interactive 当只读用，是整个封壳里最容易踩的坑**；agent 侧要默认走只读姿态，写必须是显式请求。
- **★退出码要编码"有没有动过状态"，不是只编码"成不成功"**：`2` = 无法解析配置/定位数据库目标，**一次迁移都没跑**，并点名阻塞项；`1` = 配置非法或有必需的迁移被延后到最终校验；`0` = 跑完且没有待办。→ 判据：**同一个 `1` 里混着"检查没通过"与"该做的没做"**，封壳层要按码分流：`2` 直接停手不再重试，`1` 读完报告错再决定。
- **★"打印完成"不等于成功**：进程退出状态必须单独查，因为检查完成后仍可能崩在收尾阶段。→ 判据：**日志里的完成行与退出码是两份证据**，只读日志抓不到尾部崩溃。
- **判重**：`非交互不等于只读`、`句柄泄漏` 全库 0 命中；与既有"超时≠同意"同向，本条补 CLI 姿态维度与退出码语义。
- **提升层**：工具（CLI 封壳契约）/ 可复用Skill。触发词：非交互≠只读、只读姿态、退出码 0/1/2、阻塞项点名、完成行不等于成功。

## r1439C-2 · 工具输出要带"可直接使用的句柄"：给符号名，别只给文本片段（来源：arXiv 2612.29124《SWELSP: Symbol-Indexed Navigation for Efficient Coding Agents》，2026-12-17 提交，2026-12-19 r1439C 实拉；逐串判重 `SWELSP` 0 · `symbol ident` 0）
- **★在既有输出上加标识，不改工作流**：把 LSP 的符号标识直接注入 bash 输出，agent 拿到 `符号名` 就能取定义/引用，不必再发一轮搜索、也不必读整段窗口。作者明确指出：**只提供导航工具不等于会用**，接进原有工作流才生效。
- **★省的是"中间搜索与窗口读"**：SWE-bench Multilingual API 成本 **−10.1%~21.3%**、SWE-QA **−19.8%~29.6%**，任务性能不掉；在 openhands 里每解决任务成本低于 Serena / AiderMap。
- **判据**：设计 CLI/工具输出时问"这条结果里有没有一个能直接拿去下一步的标识"（符号、ID、行锚、URL）；只给一段文本，等于让模型再花一次钱把它变成标识。
- **提升层**：工具（输出契约）/ 工作流（探索顺序）。触发词：符号标识、句柄、LSP 注入、中间搜索、窗口读。

## r1566B-1 · 子进程隔离"只隔离它点名的目录"：CODEX_HOME 独立而 HOME 共享，凭证失败必须是硬失败（来源：docs.openclaw.ai `plugins/codex-harness/auth` 246,109 B HTML / 6,762 字正文，2026-12-23 r1566B 一手实拉；逐串命中 `OpenClaw sets CODEX_HOME to a directory for each agent, so config, accounts, plugins, and threads stay separate from your ~/.codex` / `The app-server otherwise inherits the Gateway's environment` / `HOME is not isolated. Commands that Codex runs, such as gh, git, and cloud CLIs, can read your user config and tokens` / `Codex can also find $HOME/.agents/skills and $HOME/.agents/plugins/marketplace.json` / `CODEX_HOME and HOME can't be removed` / `If a token refresh fails, the turn fails rather than using another credential` / `When a subscription profile reaches its Codex limit, OpenClaw records the reset time and tries the next profile in the order for the same run` / `The model and runtime don't change` / `WebSocket app-servers don't receive Gateway environment keys`）
- **★"每 agent 独立 CODEX_HOME"只是半个隔离：HOME 是共享的。**配置、账号、插件、线程按 agent 分开，但**app-server 其余环境继承网关**，而 `HOME` 不被隔离——于是 Codex 跑的命令（`gh`、`git`、云 CLI）**能读到你的用户级配置与 token**，还能发现 `$HOME/.agents/skills` 与 `$HOME/.agents/plugins/marketplace.json`。task 级隔离被"HOME 共享"打穿。→ 判据：**别把"每 agent 独立 home"当安全边界**；要收紧就显式列 `clearEnv`（例如清掉 `CODEX_API_KEY`/`OPENAI_API_KEY`），但要记住 **`CODEX_HOME` 与 `HOME` 不能从清空列表里移除**——它们不是可选项，是运行时必需品。
- **★凭证失败是硬失败，不做"换一张卡再试"：**token 刷新失败**该轮直接失败，不静默改用别的凭据**；只有"订阅额度用尽"这类**可判定**的情况才换下一个 profile，且**同一轮内模型与运行时都不变**（只换账号，不换路径）。→ 判据：**"能跑通就行"的自动降级在凭证面是危险的**——用户以为走的是 A 账号，实际花了 B 的钱；额度轮转与凭证失效必须分成两条路。
- **★轮子换了要显式迁移，隔离的 agent 看不见你的个人 Codex 家目录：**孤立 agent 不会自动用你 `~/.codex` 里的 skills/plugins，要 `migrate --dry-run` → `apply`；**凭据必须走 `--include-secrets` 且指定归属 agent**。想在同一线程上继续，先 fork（独立进程不协调对同一线程的写）。→ 判据：**"我这有现成配置"对隔离实例不成立**，迁移是显式动作、有 dry-run、有归属人。
- **提升层**：工具（clearEnv 的边界与不可移除项）／工作流（凭证失败 vs 额度轮转两条路；迁移 dry-run）／可复用 Skill（"隔离=它点名的目录，其余继承"）。
- **判重**：全库 `HOME is not isolated` 0 · `token refresh fails` 0 · `clearEnv` 0；与 §r1543B（远端节点一次性 HOME/CODEX_HOME）分工：那条讲**远端节点整机零凭据**，本条讲**同机子进程的半个隔离**，重叠约 30%。

## r1566B-2 · 运行时准入是"探针"，不是版本号：受支持版本也可能被拒，安全补丁要单独看（来源：docs.openclaw.ai `install/node-compatibility` 234,543 B HTML / 4,623 字正文，2026-12-23 r1566B 一手实拉；逐串命中 `OpenClaw checks the version and then tests SQLite in that Node executable` / `A supported version is still refused if its SQLite library is unsafe or truncates text` / `node:sqlite in Node 22.23.x, 24.15.0, 25.9.0, and 26.0.0 silently cuts text at an embedded NUL character` / `Text truncation` / `SQLite before 3.51.3, 3.50.7 (3.50.x), or 3.44.6 (3.44.x) can corrupt a database when it resets the write-ahead log` / `Installers and updates also check the engines.node range of the release being installed` / `Prerelease builds of Node 24 and 26 are rejected` / `openclaw security audit reports runtime.node_security_patch for the Node that runs the audit, which can differ from the Gateway's`）
- **★版本进了白名单也要跑一次能力测试：**准入是两步——先看版本区间（`>=24.16.0 <25 || >=26.1.0`），**再在那个可执行文件里实测 SQLite**；**受支持版本仍可能因 SQLite 不安全或截断文本被拒**（链接系统 SQLite 时尤其）。预发布版 24/26 被拒，27 的开发构建反而接受。→ 判据：**"版本对"≠"能用"**；给任何"运行时依赖"设门，都要有一句**实测探针**（写一个含 NUL 的字符串读回来比对），而不是只比对版本号。
- **★"坏"是具体到补丁号的功能缺陷，不是笼统的旧：**Node 22.23.x / 24.15.0 / 25.9.0 / 26.0.0 的 `node:sqlite` 会在**内嵌 NUL 处静默截断**文本；SQLite 低于 3.51.3 / 3.50.7 / 3.44.6 在**重置 WAL 时可能损坏库**。修复点是 24.16.0 与 26.1.0。→ 判据：排障时**按"哪一版修了什么"定位**，别用"升到最新"糊过去——升级也可能越过 `engines` 区间。
- **★安全审计报的是"跑审计的那个运行时"，不是服务的那个：**`runtime.node_security_patch` 由**执行审计的 Node** 决定，**可能与网关实际使用的 Node 不同**。→ 判据：**审计结论要绑定"被测对象"**；跨进程/跨容器审计时，先确认审计器和被审对象是不是同一个运行时。
- **提升层**：工具（探针式准入与坏版本清单）／工作流（升级前查 engines 区间、审计结果对号）／可复用 Skill（"版本门 + 能力探针"双条件）。
- **判重**：全库 `truncates text` 与 `write-ahead log` 组合 0 · `node_security_patch` 0；与既有"升级/回滚"条款（§r1505A-2 状态库升级四不）分工：那条管**数据 schema**，本条管**运行时二进制**，重叠约 15%。

## r1567A-1 · 同轮重试：带"原请求 + 已完成尝试"，不重跑工具、不新增用户回合；只有 settled 才算送达（来源：docs.openclaw.ai `plugins/sdk-agent-harness/sessions-and-results`，1,720 词，2026-12-23 r1567A 实拉；逐串命中 `params.continuation carries recovery context` / `Do not run those tools again, and do not save the continuation as another user turn` / `Only settled delivery counts as sent` / `queued, suppressed, and unknown do not, even with a message ID`）
- **★重试上下文 = 最初请求 + 已完成尝试（含工具调用与结果）**；忽略它就只能从转录里自己拼，正确性靠转录完整性。
- **★两条禁令**：已完成工具**不再执行**（副作用翻倍）；continuation **不落成新用户回合**（同一请求出现两遍会被当成强调）。
- **★投递四态**：`sent` 才算送达；`queued`/`suppressed`/`unknown` 有 message ID 也不算；dry run 与被抑制的发送**不得压制后续回复**，报错时保留部分投递证据。
- **提升层**：工具（continuation 与投递事实）／工作流（重试规程）。触发词：continuation、不重跑工具、another user turn、settled delivery、suppressed。

## r1567B-1 · 多段发送"成功才记账"：失败保留已成功部分（部分成功是合法终态）；skipQueue＝重启后不重试；交接断言抛错即停剩余发送（来源：docs.openclaw.ai `plugins/sdk-channel-plugins/message-adapter` + `status-and-media`，2026-12-23 r1567B 实拉；逐串命中 `only after a send succeeds` / `throw partialError(error) to keep the sends that worked` / `skipQueue: true means the send is not retried after a restart` / `If it throws, stop every remaining send`）
- **★记账在成功之后**：每次确认发出才 `add(source, acceptedText)`，末尾 `result()`；失败抛 `partialError` 保留已发成功的部分（用户已看到，不能回滚也不能算全成功）。
- **★任一条可见发送成功即 `visibleReplySent: true`**，不因后续失败翻回 false。
- **★`skipQueue: true`＝宁可漏也不重复**；默认不要假定"失败会自动重发"。
- **★`assertDirectAdapterHandoff` 紧贴平台请求，抛错就停止剩余发送**（发送权已被接管，继续发＝重复）。
- **提升层**：工具／工作流／可复用 Skill。触发词：partialError、visibleReplySent、skipQueue、handoff 断言。

## r1567C-3 · 节点/沙箱生命周期：`worker run` 退出会停掉整个沙箱，一个 stateDir 只跑一个节点；回收会话≠删沙箱，删 profile 不搬文件（来源：docs.openclaw.ai `gateway/openshell-workers`，1,454 词，2026-12-23 r1567C 实拉；逐串命中 `worker run stops the entire sandbox when it exits or is cancelled` / `Run only one node per state directory` / `The node may still be running` / `There is no fallback to local files` / `Reclaiming a session does not delete the sandbox or the pairing`）
- **★退出即停机**：`worker run` 退出/取消会停掉**整个沙箱**，用专用沙箱；重连不必换 join target。
- **★一目录一节点**；**cleanup 报失败先查进程再重试**（节点可能还在跑）。
- **★节点文件不同步、无本地回退、并发写不合并**：改前先读，别当云盘。
- **★退役顺序**：停写手→拷出并校验→移除 file-transfer 绑定与 `agentWorkspace`→移除配对→删沙箱与 provider；只删 profile 不搬文件。
- **提升层**：工作流／工具／可复用 Skill。触发词：worker run 退沙箱、stateDir 唯一、cleanup 失败、无本地回退、退役顺序。

## r1568B-3 · "我发出去了"分三级证据：到达本机虚拟麦克风 ≠ 对方听见 ≠ 是这一句（来源：docs.openclaw.ai `plugins/google-meet/tool-and-modes`，1,068 词，2026-12-24 r1568B 一手实拉；逐串命中 `speechOutputVerified: true means the speech reached the local virtual microphone. Ask a second participant to confirm that they can hear it` / `outputGeneration / verifiedOutputGeneration: Equal values mean the current speech, not an older one, was confirmed` / `lastOutputLoopbackCorrelation: How closely the captured audio matches the assistant speech` / `speechReady: false means OpenClaw did not send the intro/test phrase` / `the default browser capture reports Isolated browser playback` / `leave closes tabs that OpenClaw opened. It leaves your own tabs open`）
- **★三级证据别混用**：① `speechReady`（有没有真发出去）② `speechOutputVerified`（**到达本机虚拟麦克风**，仅此而已）③ 对方是否听见（**只能问第二个人**）。把 ② 当 ③ 汇报＝谎报成功。
- **★"确认过"要对得上代次**：`outputGeneration` 与 `verifiedOutputGeneration` **相等**才说明确认的是**当前这句**；不等就是在确认一句旧话（典型失败：上一句的回路信号被当成本句的）。
- **★默认浏览器采集会报 `Isolated browser playback`**——音频根本没进对方通道，此时任何"已验证"都不成立。
- **★清理只关自己开的东西**：`leave` 只关它自己开的标签页，用户自己的标签一律留着。
- **提升层**：工具（三字段判读）／可复用 Skill（回声≠送达；代次要对齐）。触发词：speechOutputVerified、outputGeneration 对齐、Isolated browser playback、只关自己开的标签。
