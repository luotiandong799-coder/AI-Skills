**一句话结论：远端执行不是"在本地调个函数"，路径、通道、超时、断链处置四件事都必须按"另一个世界"来算——最容易犯的错是拿宿主路径去喂远端，和在断链后重放一次可能已经跑过的写操作。**

## r1342B-1 · 坐标只认执行世界：文件、可执行、cwd、沙箱根、LSP URL 全指远端（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/subsystems/ssh.md`，SHA `f644a95f092223dbb9e682271183a28513439a15`，2026-12-15 r1342B 经 GitHub MCP 实拉；逐串命中 `refer to the SSH host` / `canonicalize paths where the files exist, preserving filesystem interpretation of symlink/..` / `carries absolute execution-world spelling without trying to resolve remote paths on the Harness host`；全库 `坐标一致性` 0）

- **★五类坐标必须一起搬**：文件系统身份、可执行查找、进程 cwd、沙箱工作根、语言服务器文件 URL——只要有一类留在宿主，远端就会读到"看起来对、其实另一个文件"的东西。
- **★路径规范化只能在文件真正存在的地方做**，并且保留 `symlink/..` 的**文件系统解释**（先解链再上跳），不能在宿主机上"好心"拼一拼。
- **★策略解析器只带"绝对执行世界拼写"，不解析远端路径**：它负责说"要去哪"，不负责判断"那里有什么"。
- **判据**：在宿主上 `resolve` 远端路径 ⇒ 沙箱里所有相对路径和符号链接全部指错，且错得静默。
- **与既有条分工**：`wb-workspace-architecture` r1331A-3 管"可执行查找与挂载文件系统同一命名空间"（同世界内的查找规则）；本条管**跨世界时五类坐标的搬迁与规范化地点**，重叠约 45%。触发词：execution world、remote cwd、canonicalize where files exist、symlink/..

## r1342B-2 · 可移植性是「两个函数」的区别：`processPath()` 可用，`processPathFromHostPath()` 对远端永远不可用（来源：同上；逐串命中 `processPath() supplies a path usable by the paired subprocess provider` / `processPathFromHostPath() remains unavailable for SSH; installing a remote artifact does not make an arbitrary host path portable` / `takes the verified remote launch configuration: an installed script bootstrap or the helper executable's embedded worker`）

- **★"装好了"不等于"能拼路径"**：远端装了某产物，只是那台机器上有它；**宿主上的任意路径不会因此变得可移植**，`processPathFromHostPath()` 在远端形态下直接不可用。
- **★运行时只吃"已验证的远端启动配置"**：要么是安装过的脚本 bootstrap（带 `bootstrapPath` + `bootstrapHash`），要么是 helper 可执行文件内嵌的 worker——两条都要求先验摘要再启动。
- **判据**：用宿主的 `C:\...`/`/Users/...` 去拼一条远端命令行 ⇒ 命令在远端"文件不存在"，而日志里看起来是语法错误，排查方向一开始就错。
- **与既有条分工**：r1332B-3 管"存储位置与可读性分离"（host path 只答在哪）；本条管**路径能否跨世界交给进程**（可移植性判定），重叠约 35%。触发词：processPath、fromHostPath unavailable、artifact installed ≠ portable、bootstrapHash。

## r1342B-3 · 控制面与数据面分通道：每条流自己的窗口，但仍共享带宽与故障（来源：同上；逐串命中 `Administrative RPC uses the helper's SSH exec streams` / `Ordinary stdin, stdout, stderr, terminal output and optional fd 7 control traffic use separately authenticated forwarded Unix sockets` / `Each forwarded stream has its own SSH channel window; paused program output does not share the control or administrative window` / `All channels still share connection bandwidth and transport failure`）

- **★管理请求与程序数据走不同的通道**：管理 RPC 走 helper 的 exec 流；普通 stdin/stdout/stderr、终端输出、可选的 fd 7 控制帧走**各自单独认证的转发 socket**。
- **★窗口是分层的，链路是共享的**：每条转发流有自己的 SSH channel window，**一个被暂停的程序输出不会占掉控制/管理窗口**；但所有通道仍然共用同一条连接的带宽，也一起承受同一次传输故障。
- **判据**：把大输出和心跳塞进同一条流 ⇒ 程序一卡住，连"它是不是还活着"都问不出来。
- **与既有条分工**：`wb-harness-audit` 的通道/事件条目管进程内事件流；本条管**跨主机传输面分层**（窗口分层、故障不分层），重叠约 20%。触发词：channel window、admin vs data、paused output、shared bandwidth。

## r1342B-4 · 一次预留一次接受，两层 deadline 各管各的（来源：同上；逐串命中 `A process is reserved before its streams are connected, and launch is accepted at most once` / `done reports the direct result; waitForExit observes the remote managed range` / `Administrative deadlines bound individual RPC observations; they do not replace the execution deadline chosen by a Bash or ptc-runtime consumer` / `Remote waits can remain pending while other requests progress`）

- **★先占位、再连流、只接受一次 launch**：顺序反了就会出现"流连上了但进程没跑"，或者"同一个 launch 被接受两次"。
- **★两种"等"不能混**：`done` 报的是**直接结果**（顶层命令退出），`waitForExit` 观察的是**远端受管范围**（含遗留子进程）；要判断"这活真干完了"用后者。
- **★管理 deadline 与执行 deadline 是两笔账**：管理超时只约束单次 RPC 观察，**不替代消费者选的执行超时**；某个远端等待可以一直挂着，其它请求照常推进。
- **判据**：拿管理超时当执行超时 ⇒ 长任务被"管理超时"打断，或者反过来——管理请求永不超时，一条卡死的观察拖垮整个连接。
- **与既有条分工**：`wb-tool-governance` 的 `waitForExit()` 条目管"受管范围清空"的语义；本条管**预留/接受次序与两层 deadline 的分账**，重叠约 40%（只在增量部分合并）。触发词：reserved before streams、accepted once、done vs waitForExit、admin deadline。

## r1342B-5 · 断链不重放：pending 全失效、结局如实说「未确认」、摘要不符即拒连（来源：同上；逐串命中 `SSH loss invalidates pending operations` / `helper EOF, signals and lease expiry start remote cleanup` / `The client reports unconfirmed outcomes honestly and never reconnects to replay a possibly executed action` / `cancellation never replays an ambiguous mutation` / `cancellation, which does not undo completed remote effects` / `SHA-256 of that bundled helper; mismatches refuse the connection`；全库 `unconfirmed` 6 处均为通用"未确认"语境、无"断链不重放"条）

- **★断链即失效**：SSH 一断，所有 pending 操作作废；helper 的 EOF、信号、租约过期会启动**远端清理**——清理由远端发起，不由客户端"猜它死了"。
- **★永不重连重放**：客户端只能**如实报告 unconfirmed**，绝不为了"重试成功"再发一次可能已经执行过的动作；取消也只"停止等待"，**不撤销已完成的远端效果**。
- **★准入看摘要不看主机名**：`helperHash` 不匹配就拒绝连接；bootstrap 的 `bootstrapHash` 与 `bootstrapPath` 成对出现——信任建立在"这份字节是我验过的那份"上。
- **判据**：断链后自动重跑一次写操作 ⇒ 轻则重复上传，重则重复扣款/重复删除；这类事故在日志里通常表现为"成功两次"。
- **与既有条分工**：`wb-execute-discipline` 的重试条目管"失败可重试边界"；本条管**远端不确定结局的处置**（pending 失效 + 只报未确认），重叠约 30%。触发词：never replay、unconfirmed、pending invalidated、helperHash mismatch、cancel ≠ undo。

## 相邻技能

- `wb-workspace-architecture`：执行世界内的一致性（本技能讲跨世界）。
- `wb-tool-governance`：进程范围与超时的通用语义。
- `remote-desktop-access`：图形界面远程控制（本技能只讲命令行/文件/进程）。

## r1346B-2 · 子进程环境只经一个构建器：替"被服务的档"干活就剥掉发起档的残留（来源：GitHub `NousResearch/hermes-agent`·`tools/AGENTS.md`，SHA `8b346a3a85d9e043f64bc8a0a91d6c16f3673421`，2026-12-15 r1346B 经 GitHub MCP 实拉；逐串命中 `Every spawn goes through one env builder` / `a child that acts FOR the served profile ... uses served_profile_child_env(target_home=, inherit_credentials=)` / `launch-profile .env / TERMINAL_* residue dropped (strip_launch_profile_env), the target home pinned, only the target's own secrets overlaid` / `os.environ.copy() / dict(os.environ) pins the launch profile; contextvars do not cross process boundaries, so resolve before Popen` / `New threads from scoped code use agent.memory_provider.spawn_context_thread`；全库 `served_profile` 0 / `strip_launch_profile_env` 0）

- **★一个出口包所有 spawn**：终端、代码执行、后台进程、委派子、ACP/MCP stdio 子进程的环境都从同一个 builder 出；出现第二个拼环境的地方，等于给"继承了什么"开洞。
- **★替别人干活先剥自己的身份**：代表被服务档的子进程走 `served_profile_child_env(target_home=…, inherit_credentials=…)`——丢掉发起档的 `.env` 与 `TERMINAL_*` 残留、钉住目标 home、只覆盖目标自己的秘密。判据：`os.environ.copy()` 天生钉"发起者"，拿它替别人跑就是身份串味。
- **★作用域在 `Popen` 之前解析**：contextvars 不跨进程边界；新线程用带作用域的封装（`spawn_context_thread`），裸 `threading.Thread` 会丢作用域。
- **★信任也按档记**：MCP 服务器信任键在被服务的 home 上，第二个档绝不采用发起档对同名服务器的信任。
- **★判据**：多档环境里"同一条命令 A 档对、B 档读错 key"⇒ 先查环境构建器，不是查业务代码。**提升层**：工具（子进程环境）+ 工作流（多档接入单）。与 r1346A-5 分工：那条讲置位，本条讲"子进程该继承谁"。

## r1346B-3 · 终止进程树先信父：先让父自己回收子树，再补刀存活者（来源：同上 `tools/AGENTS.md`，SHA `8b346a3a85d9e043f64bc8a0a91d6c16f3673421`；逐串命中 `ProcessTerminationMixin._terminate_host_pid snapshots the descendants, SIGTERMs only the recorded parent, waits terminal.daemon_term_grace_seconds for it to exit and reap its own children, then SIGTERMs the snapshot survivors and SIGKILLs whatever ignored both` / `Never SIGTERM descendants before the parent: killing a browser's zygote mid-shutdown turns exit 0 into a SIGTRAP core dump` / `_stop_systemd_unit ... runs only after that PID kill`；全库 `先杀父` 0 / `daemon_term_grace_seconds` 0）

- **★顺序是"父 → 等 → 幸存者 → 顽固者"**：先给后代拍快照，只对**记录的父**发 SIGTERM，等它退出并回收子树（宽限期可配），再对快照幸存者 SIGTERM，两轮都不理的才 SIGKILL。判据：**先杀后代会把"优雅退出"变成崩溃**（浏览器 zygote 被提前杀掉，退出码从 0 变成 core dump）。
- **★"父已确认死亡"才轮到进程组/单元级手段**：systemd unit 停（杀整组）只在 PID 死亡或被回收后执行，绝不做活着的父收到的第一个信号。
- **★留下的孤儿要记账**：没交接的后台进程落在结果里（`orphaned_processes`），退出但没读的记为未读完成——别让"看起来没输出"掩盖一个还在跑的进程。
- **★判据**：脚本/浏览器/后台任务被中断后出现 core dump 或退出码异常 ⇒ 查终止顺序，不查业务。**提升层**：工具（进程树终止）+ 工作流（优雅停止）。与 r1345A-4 分工：那条讲增量重建的降级，本条讲进程侧的降级。

## r1347A-5 · 进程存活用"PID + 启动时间"，目录枚举是纯读绝不建目录（来源：GitHub `NousResearch/hermes-agent`·`hermes_cli/AGENTS.md`，SHA `e63c2da788f56a540e278f3151d8cd13401bb471`，2026-12-15 r1347A 经 GitHub MCP 实拉全文；逐串命中 `Process liveness is (pid, start_time) or the canonical matchers, never bare PID existence` / `Enumeration is a pure read: never mkdir a profile home from a served path` / `which refuse a deleted or missing named profile` / `key on hermes_home_key(), never a single flag`）

- **★裸 PID 存在 ≠ 同一个进程**：PID 会回收，判活必须 `(pid, start_time)` 或规范匹配器；"服务在不在跑"只走这一条，别自造扫描启发式（先读已有控制通道设计）。
- **★枚举是纯读，绝不顺手建目录**：列实例/工作区时目录已删或不存在就报"不存在"，写入另走带保护的建目录函数——"列一下"顺手 mkdir 会把误列变成半初始化实例。
- **★进程级"每实例槽位"按 home 键分组，不用单个全局标志**：一个布尔在多实例下必然串味。
- **判据**："重启后误判还在跑/杀错进程" ⇒ 查 PID 判活；"空实例被自动创建" ⇒ 查枚举路径里有没有 mkdir。

## r1347B-5 · 隔离边界用一张表双读：运行时拒绝与静态审计同源，跨边界值按声明类型重建（来源：GitHub `NousResearch/hermes-agent`·`plugins/AGENTS.md`，SHA `fa49dc66c24056d94ee9512f16b5ca0870b6b86e`，2026-12-15 r1347B 经 GitHub MCP 实拉全文；逐串命中 `What cannot cross is one table: plugin_isolation.HOST_UNSUPPORTED_CTX_METHODS (live gateway / adapter objects). The runtime refusal and the static audit ... both read it` / `Values keep the provider ABC's declared types across the wire ... or it arrives as Record/Opaque` / `A host never spawns a host ... and must not start while a module import holds its lock` / `The isolated party cannot opt out when an operator pins it: isolation_mode() / host_launcher() read through the managed overlay`）

- **★"哪些能力不能跨边界"只写一张表**：运行时拒绝与静态校验（CI/validate 命令）都读同一张表；写两份就会"跑起来报错但校验说没事"。
- **★跨边界的值必须按接口声明的类型重建**：否则不在基础类型里的对象退化成不透明记录，调用方拿到"看起来对、用起来不对"的值；核心若要对返回值做类型检查，该返回值必须是接口方法上标注过的数据类。
- **★宿主要防递归与竞态**：宿主不再生宿主（用环境标记降级为同进程）；有模块导入持锁期间不许起宿主。
- **★隔离方不能自选退出**：开关与启动器只读受管覆盖层（系统级 > 档级），绝不读裸用户配置，否则"被隔离的那一方"能把自己放出来。
- **判据**：隔离模式下出现"字段变空/类型不对" ⇒ 查跨边界类型重建；出现"明明配了隔离却不生效" ⇒ 查读取的是不是受管覆盖层。

## r1347C-4 · "一个进程就是那个档"是 bug 类：在飞状态按（home, job）键控，释放要用注册时的键（来源：GitHub `NousResearch/hermes-agent`·`cron/AGENTS.md`，SHA `295159e9c902eef43ec83adcef396df0b410c77b`，2026-12-15 r1347C 经 GitHub MCP 实拉全文；逐串命中 `Per-profile process assumptions are the bug class. One process ticks N homes, so anything keyed on "this process's profile" is wrong` / `in-flight state ... is keyed by _inflight_key(job_id) = (home key, job id) — two profiles legitimately carry a daily-brief` / `A claim is released under the key it was registered with ... Pass the registering home ... Never rebuild a home from a key half` / `Ticked-home state is reclaimed when a home leaves the set`）

- **★单进程服多档时，"进程级单例"必然串味**：在飞任务表、重试计数、并行池、失败退避都必须按 **(home 键, 任务 id)** 复合键存；两个档各有同名日常任务是完全合法的，裸 id 会让 A 的运行回答 B 的空闲问题。
- **★领取与释放必须同一个键**：领取发生在"某个档的作用域"里，释放若在主线程（作用域已退出）解析，就会解析到启动档——于是每个次级档的领取都泄漏，任务跳过窗口直到强制回收。**不要从复合键的一半重建 home 路径**（键做过规范化）。
- **★集合变化要回收**：本轮服务的 home 列表每轮重发布，离开集合的 home 的并行池要被回收，否则每个曾服务过的 home 永久留一个线程池。
- **判据**：多实例下出现"任务卡在运行中/幽灵任务/资源不释放" ⇒ 查键是不是裸 id、释放是不是在作用域外解析。

## r1348C-3 · 唯一写者 + 所有者栅栏（epoch）：接管先拿锁再 bump，顺序反了就把活着的写者踢出局（来源：GitHub `NousResearch/hermes-agent`·`apps/docs/content/en/developer-guide/session-storage.md`，SHA `f5c4a2568e9a43f5a9c06ebe7c1091cebf61e3d7`，2026-12-15 r1348C 经 GitHub MCP 实拉全文；逐串命中 `The agent's gateway is the only writer of canonical sessions` / `Out-of-process managed workers write through that owner (RuntimeSessionStore RPC), never by opening state.db for transcript writes themselves` / `The runtime_epoch row is the store's owner fence: the gateway captures it once at boot and every write is checked against it, so bumping it is a takeover` / `begin_runtime_epoch() refuses a bump while another process holds the agent's gateway.lock flock, because a stray bump leaves the running gateway permanently behind the fence` / `every write on that store then fails with stale_epoch until it restarts, and /reset does not recover it`；全库 `runtime_epoch` 0、`stale_epoch` 0）

- **★写入只许一条路**：网关是唯一规范会话写者；CLI/TUI/桌面/API/ACP/cron/bot/kanban 全是客户端，经会话权威接口提交输入；进程外托管 worker 只走所有者 RPC，**绝不自己打开库写转写**。
- **★栅栏用"启动时捕获一次 + 每次写校验"实现**：epoch 变 = 换主。
- **★只有锁持有者能 bump**：没有锁就 bump，正在跑的写者会**永久落在栅栏后面**，此后每次写都 `stale_epoch`，重启才恢复，复位操作救不回来。
- **★推论一：接管的顺序是"先拿锁，再 bump"**——反了就是把活着的写者踢出局。
- **★推论二："写失败但版本号很新"要查是不是别人在你不知情时 bump 过**。
- **判据**：多进程共享一个状态库时，先问"谁是唯一写者、栅栏在哪、谁有权抬栅栏"。**提升层**：工具（并发写控制）/工作流（多客户端架构）。触发词：single writer、RuntimeSessionStore RPC、runtime_epoch、owner fence、begin_runtime_epoch、stale_epoch、takeover。

## r1402B-3 · 搬迁的"放弃源"只有一种合法情形；派发是单向的，自动选机只重试"准备前"的失败（来源：同上页，同轮实拉；逐串命中 `Only a Gateway target may add abandonSource: true, and only when the exact source is a currently offline paired-device placement` / `That durable decision force-fences and destroys the remote owner, skips remote workspace reconciliation, and continues from the last Gateway-synced state without replay; unsynced files and in-flight work may be lost` / `Available, unknown, profile, and other-worker sources reject explicit abandonment` / `Dispatch is one-way; worker-to-local pull-back is not part of this RPC` / `Automatic selection first ranks worker-slot runtimes by admitted work relative to worker capacity, then by free slots after accounting for pending dispatches, and finally by device ID` / `Only host eligibility failures detected before workspace preparation begins are retried, after any failed allocation is cleaned up, with up to three ranked candidates total` / `A missing origin, unmatched mapping, or mapping to an unconfigured profile returns a typed INVALID_REQUEST without provisioning or falling back to another target` / `The caller supplies the exact observed generation, environment, and owner epoch; session authorization and those source facts are revalidated before the move commits`）

- **★"放弃源"是唯一可跳对账的通道**：只有**目标是网关**、且**精确源是当前离线配对设备**时才能 `abandonSource:true`；这一决定是**耐久**的——force-fence 并销毁远端 owner、跳过远端工作区对账、从最后一次网关同步态继续且**不重放**，**未同步文件与在途工作可能丢**。可用/未知/profile/其他 worker 来源一律拒绝显式放弃。
- **★派发单向**：`sessions.dispatch` 只负责"搬过去"，**worker→local 的拉回不在该 RPC 里**；别在同一个调用里假设有回流。
- **★自动选机有明确排序与重试边界**：先按"已接收工作量 / worker 容量"排，再按扣掉在途派发后的空闲槽位，最后按设备 ID；**只重试工作区准备开始前**的宿主资格失败（清理失败分配后，最多 3 个候选），其他错误立即返回、**已开始的工作不重放**。
- **★映射缺失不回落别处**：origin 缺失、映射未命中、映到未配置 profile → 类型化 `INVALID_REQUEST`，**不做供给、也不改投其他目标**（静默改投比报错危险）。
- **★搬迁提交前要复核源事实**：调用方须给精确的 generation / environment / owner epoch，**提交前重新校验会话授权与这些源事实**，否则并发的旧快照会把活着的会话搬走。
- **判据**：搬迁后"文件少了、在途任务丢了" ⇒ 是不是走了 abandonSource；"自动选机试了七八次" ⇒ 重试越过了准备前边界。与 `system/remote-exec-world` 既有 r1348C-3（唯一写者 + epoch 栅栏，重叠约 30%）分工：那条管**写权归属**，本条管**搬迁的目标约束与重试边界**。
- **提升层**：工作流（迁移预案）/ 工具（RPC 语义）。触发词：abandonSource、one-way dispatch、host eligibility、owner epoch。

## r1403A-2 · 运行槽是"有下限的弹性池"：默认 8 槽永不因限流而减，多出来的槽按内存与安静分钟恢复（来源：同上 `how-it-works.md`；逐串命中 `Up to eight jobs run at once. While all eight are busy and more are due, each time the queue is drained ... it starts one more job if at least 1 GiB of memory is free, up to 16` / `Running jobs are never stopped, and condition checks do not use these slots` / `A provider rate limit or overload can pause extra runs for that provider when automation and hook turns sharing its budget hold more than eight agent sessions. The eight default slots stay available` / `its occurrence waits without holding a slot or repeating a completed condition check` / `Each quiet minute restores one extra slot for the provider at the next queue drain` / `A Gateway warning records each reduction, and a restart clears the backoff` / `Running jobs fill freed default slots first, so only work above that floor uses extra slots`）

- **★扩容是"排空时 +1"而不是一次性拉满**：默认 8 并发，队列每排空一次（有作业结束或到期）且**至少 1 GiB 空闲内存**才多起一个，上限 16；内存读数取 Node 可用内存（**容器内存上限也算在内**）。
- **★限流只减"多出来的槽"，不碰地板**：provider 限流/过载时，若共享该预算的 automation 与 hook 回合已占 **>8 个 agent 会话**，可暂停该 provider 的额外运行；**默认 8 槽始终可用**；backoff 中的作业**等待时不占槽、也不重复已完成的条件检查**；缺省槽的释放优先被运行中的作业占回，只有超过地板的部分才用额外槽。
- **★恢复是时间函数**：每安静一分钟在下次排空时恢复**一个**额外槽；每次削减都写 Gateway 警告；**重启清 backoff**。**运行中的作业永不因降容被停**，条件检查不占槽。
- **★换 provider 就换账**：某个额外运行降级到另一 provider 后，此后**记在新 provider 头上**——不是跟着原作业走。
- **判据**：排队突然变长先看是地板打满还是额外槽被暂停；把"限流"当"系统崩溃"而重启，只会清掉 backoff 并把压力重新打回去。与 `system/remote-exec-world` 既有派发条款（重叠约 25%）分工：那条管"派给谁"，本条管"同时能跑几个"。
- **提升层**：工作流（容量排障）／可复用 Skill（并发池参数表）。触发词：eight default slots、1 GiB、up to 16、extra slot、quiet minute、backoff clears on restart。

## r1405B-1 · 工单派发默认"小步保守"：单趟最多三个 worker，每个执行者同时只准一张活跃卡（来源：docs.openclaw.ai `cli/workboard.md`，14,171 B，2026-12-17 r1405B 实拉；逐串命中 `One dispatch starts at most three workers by default` / `Each owner or agent may hold one active (running or claimed) card at a time, counted across boards` / `a board's maxActivePerOwner orchestration setting raises that limit` / `The per-owner limit still applies, so the effective number of starts can be lower`）

- **★两道上限叠加**：单趟 `dispatch` 默认**最多启动 3 个 worker**；每个 owner/agent **同时只能持一张 running 或 claimed 的卡，且跨 board 计算**；board 级的 `maxActivePerOwner` 可以抬高该板的上限。
- **★两层上限不互相替代**：`--max-starts` 只改单趟条数，**per-owner 限制照旧生效**，所以实际上车数可能更少；超限的卡**留给后续派发**，不排队、不抢占。
- **★跳过而非重排**：archived 与已被 claim 的卡直接跳过；空闲扫描**不改 ready 卡的历史**，既有计数与时间戳保留为历史值，新的启动用卡的 launch/attempt/execution 历史记账。
- **★派发循环六步定序**：把依赖就绪的子卡提为 `ready` → 清理过期 claim 与超时 worker → 选小批未 claim 的 ready 卡 → **workspace 与 target-worker 策略检查**后再 claim → 用有界卡上下文 + claim token 起 subagent → 把 run id、session key、执行状态与 worker 日志写回卡。
- **判重**：`maxActivePerOwner`、`at most three workers`、`startFailures`、`stranded_ready` 全库 0 命中，判为真独有（既有并发池纪律讲"池容量"，未涉及**逐卡内存量 + 跨板计数**）。
- **提升层**：工作流（多 worker 派发）／工具（dispatch 参数）。触发词：at most three workers、maxActivePerOwner、across boards、claim、max-starts 不覆盖 per-owner。

### r1405C-2 通道绑定具体度与就地升级

## r1405C-2 通道绑定的具体度阶梯与就地升级

来源：docs.openclaw.ai 的 `cli/agents.md` 路由绑定段。

**三层具体度，从宽到窄**：`channel:*` 匹配该通道全部账号；`channel:account` 只匹配单个账号；只写 `channel` 只匹配默认账号（除非 CLI 能安全解析出插件专属账号范围）。存储层还有一条易错规则：**没有 accountId 的绑定只匹配字面上叫 `default` 的账号**，而 `accountId: "*"` 才是通道级兜底，且它比显式账号绑定更不具体。

**比较按规范化账号 ID，不按大小写**：冲突检测、去重与移除都走规范化后的 ID，账号 ID 大小写不产生两条不同路由。

**升级而不是叠加**：同一 agent 已有不带 accountId 的通道绑定，之后再绑显式或可解析的 accountId 时，系统**就地升级那条已有绑定**，不新增重复。升级后该绑定只作用于新账号，默认账号需要时得显式再绑一条 `channel:default`。省略 `--agent` 时 `bind`/`unbind` 落在当前默认 agent 上——批量改绑前先确认默认 agent 是谁。

**用途**：把入站流量钉到指定 agent；若要每个 agent 暴露不同技能，另配默认技能与按 agent 技能两条配置项。

## r1524A-2 · 杀超时只杀得到"壳"：子进程要单独成组、按组发信号、留升级定时器，并给 stdout 管道加 drain 超时（来源：WaytoAGI 转载《Agent Sandbox 进程管理：子进程清理与跨平台实现》`https://www.waytoagi.com/kb/ai-agents/agent-sandbox-process-management`（245,781 B 页，2026-12-22 r1524A 实拉；逐串命中 `sh 确实被杀掉了，但那个 sleep 100 依然在宿主机后台活得好好的` / `child.kill() 只杀掉了最外层的 sh 外壳；里面的 sleep 100 没了父进程，会被操作系统（Linux 下的 init/PID 1 或 macOS 下的 launchd）直接"收养"` / `只要让拉起的子进程单独成组，以后它里面不管生出多少个孙子进程，默认都会继承同一个组号（PGID）` / `传入负数 -pid，表示把信号发给整个进程组，而不是单个进程` / `先发 SIGTERM 是"礼貌通知退出"……等一小段宽限期（比如 500ms）后必须补一发 SIGKILL` / `graceTimer deliberately NOT cleared: the SIGKILL escalation must be able to reach tree survivors after the direct child settles` / `如果里面派生的孙子进程继承了标准输出管道（stdout / stderr）一直不关，Node.js 的 close 事件就不会触发，外部的 await 就会永远卡在那里` / `taskkill /T /F`）；全库 `孤儿进程` 0 · `进程树` 0，与 §r1421（systemd unit 停整组）不同轴：那条讲"父已死才动组"，本条讲"超时清理时如何不漏孙进程"）

- **★根因**：`child.kill()` 只发给最外层 shell；shell 退出后其下的 `sleep`/死循环被 init 收养，脱离所有控制继续吃 CPU。→ 判据：杀完后仍能在 `ps` 里看到同名进程 = 清理失败，不是"偶发"。
- **★三步修法**：① `detached: true` 让子进程自建会话/进程组（自己当组长）；② `kill(-pid)` 对**整组**发信号；③ 先 `SIGTERM` 给宽限（如 500ms 收尾），再 `SIGKILL` 兜底，并吞掉 `ESRCH` 这类"组已消失"的竞争错误。
- **★升级定时器不能提前清掉**：最外层子进程先退出 ≠ 组内孙进程都死了；`graceTimer` 必须留着，让 `kill(-pid, 'SIGKILL')` 到时还能扫一遍幸存者。
- **★还有一处更隐蔽的挂死**：孙进程继承了 stdout/stderr 管道且不关闭 → 主进程的 `close` 事件不触发 → 上层 `await` 永久挂起。修法是 exit 之后另起一个受同样宽限期约束的 **pipe drain 超时**，到点强制销毁流并结算结果。
- **★跨平台**：Windows 没有 POSIX 进程组，改用 `taskkill /T /F`（/T 杀整棵树）。
- **提升层**：工具（进程清理实现）／工作流（沙箱超时策略）。触发词：孤儿进程、进程组 PGID、detached、kill(-pid)、SIGTERM 升级、graceTimer、pipe drain、taskkill /T。

## r1526B-3 · 会话级环境覆盖是"临时补丁"不是配置：替换非合并、重启即失、子会话拿副本、越权不设防（来源：GitHub `1jehuang/jcode`·`docs/HARNESS.md`「Session subprocess environment」，SHA `2933e0a5e464319b7811ec21697e33378cb80dcf`，2026-12-22 r1526B 经 GitHub MCP 重新实拉；逐串命中 `The map replaces, rather than merges with, previous overrides. An empty map clears it` / `Each accepted job keeps its own snapshot. Updating or clearing a session's map does not alter already accepted jobs or running processes` / `Forks, transfers, and swarm children receive independent copies of their parent's current overrides. Subsequent parent updates do not update existing children` / `Overrides are ephemeral and are explicitly lost on daemon restart or reload` / `Clients must reapply overrides before submitting resumed work` / `This is environment isolation, not a security sandbox or secret-redaction system` / `a command can print its environment into tool output`）

- **★覆盖语义是"整体替换"**：`SetSessionEnv` 传入的 map 替换旧 map，不合并；空 map 等于清空。判据：想"只加一个变量"却直接传增量，会把之前的其它覆盖一起抹掉——要么读旧 map 再合并后传，要么每次都传全量。
- **★生效边界在"任务被接受的那一刻"**：已接受/已在跑的任务各自保留自己的快照，事后改 map 不影响它们；要新值必须新起任务。
- **★子会话拿副本，不是引用**：fork/transfer/swarm children 各得一份父当前覆盖的独立副本，父后续更新不回流。判据：给 worker 配了 `PATH`/代理，父再改不会同步——要一致就在 spawn 前定稿。
- **★重启即失，且不提供 fail-closed**：覆盖不进 session JSON/日志/恢复记录，重连重启后必须重新施加；自动恢复可能在"没有覆盖"的状态下继续跑。判据：把"必须有覆盖才安全"的流程挂在这上面，就是在赌重启不发生。
- **★它是隔离不是沙箱**：不脱敏、不阻止子进程打印环境、同用户进程仍可读到。判据：任何"把密钥塞进会话环境就算安全"的设计都错，凭证只给可信命令与可信子 agent。
- **判重**：与 `remote-exec-world` 既有条（坐标指执行世界、断链不重放、进程组清理）互补——那几条管"在哪跑、断了怎么办"，本条管**会话级环境变量的生命周期与传播语义**；全库 `SetSessionEnv` 0、`ephemeral` 语境无重叠。
- **提升层**：工具（会话环境语义）／工作流（worker 环境定稿时机）／可复用 Skill（"覆盖 vs 配置"判别）。触发词：session env override、replace not merge、per-job snapshot、inherited copy、lost on restart、not a sandbox。

## r1530B-3 · 工作区是默认工作目录，不是沙箱：链接 worktree 要按注册校验、种子拷贝只认工作区内常规文件 · 来源：concepts/agent-workspace，r1530 实拉

- **★"在 workspace 里"不等于"被关在 workspace 里"**：工作区只是**默认 cwd**，相对路径按它解析，绝对路径照样能到宿主别处；要真隔离必须开沙箱，且沙箱开着而 `workspaceAccess` 不是 `rw` 时，工具实际跑在 `~/.openclaw/sandboxes` 下的沙箱工作区，不是你看到的那个目录。判据：**"文件都在工作区"这种信心必须来自沙箱配置，不能来自路径写法**。
- **★链接 worktree 的放行靠"当前注册"，不靠目录里有 `.git`**：工作区仓库已注册的 Git linked worktree 可以用，但**每次写入都重查注册并解析文件系统别名**；光放一个 `.git` 文件进去不会获得任何访问权。判据：**拷贝一份仓库目录不等于复制了访问权**——这条同时挡住了"把别人的工作树软链进来"这类操作。
- **★种子拷贝只认工作区内的常规文件**：沙箱种子复制会忽略指向工作区外的符号链接/硬链接别名，只接受常规文件。判据：**"种子里塞个软链就能把外部文件带进去"不成立**，但反过来也要知道：链接被静默忽略，缺文件时要查这里。
- **★工作区按记忆对待，且与配置/凭据/会话分开**：工作区应保持私有，配置、凭据、会话在另一个目录树里。判据：**把带凭据的配置文件放进工作区，等于把它交给文件工具与任何能读工作区的组件**。
- **提升层**：工具（边界与放行判据）/ 工作流（多 agent 工作区规划）/ 可复用 Skill（执行边界检查单）。触发词：default cwd not sandbox、workspaceAccess rw、linked worktree registration、copied .git no access、seed copies ignore symlinks、workspace as memory。

## r1531B-2 · worktree 的删除权只属于"仍持有注册"的那一方：路径消失就停、无法确认子进程灭绝就不执行 · 来源：concepts/mantis，r1531 实拉

- **★清理只走持有注册的那一方**：Git 不再持有某个 worktree 的注册后，工具**绝不**递归删那个目录；清理失败时把保留下来的唯一命名目录路径写进 `error.txt` 并报出来，由人先看现场、再用 Git 删。判据：**"目录还在"不等于"归我删"**——所有权由注册表判定，不由路径存在判定。
- **★注册还在而路径消失时，停止，不要重建**：owned 路径在注册仍在的情况下不见了，清理直接停下，而不是把路径重新造出来。判据：**重建会写到别人刚占的位置**，这是"删错"之外更隐蔽的一类破坏。
- **★中断时"保留现场"优于"强行收尾"**：命令结算、产物暂存、Git 移除共享同一份清理预算；预算耗尽，或无法确认命令派生的子进程已经停止，就保留 worktree 供检查。判据：**清理预算用光时的正确动作是留证据，不是加大力度**。
- **★平台验证不了"进程树灭绝"就不要在那儿跑**：默认本地命令执行器要求 Linux/macOS 的进程树所有权；在 Windows 上它会在启动命令**之前**拒绝该阶段，并保留已准备好的目录。判据：**能停掉自己启动的整棵进程树，才有资格谈"清理干净"**。
- **★预备目录创建失败，不能按路径名去删**：`git worktree add` 在注册之前失败时，工具保留那个唯一命名的空预备目录，而不是顺着路径删——因为该路径可能已被替换。判据：**注册尚未建立时，任何按路径的删除都是 TOCTOU 风险**。
- **★遗留目录只清点名的两个**：启动时只检查历史路径 `baseline` 与 `candidate`，且仅当"仍注册且存在"才用 Git 移除；该目录下其它注册或未注册条目一律不动。判据：**迁移清理必须按白名单点名，不能按"看起来像我们的"扫**。
- **判重**：`system/remote-exec-world` §r1530B-3 管"工作区非沙箱、链接 worktree 每次写入查注册"；本条管**清理与所有权归属、失败保留语义、平台能力前置判断**，重叠约 25%。全库 `worktree remove` 0 · `进程树` 仅在执行纪律里泛指。
- **提升层**：工具（worktree 生命周期与清理）／工作流（中断后的现场保留）／可复用 Skill（临时目录清理检查单）。触发词：owned by registration、path disappeared stop、retain for inspection、process-tree ownership、refuse before spawn、prepared dir not deleted by pathname、legacy paths allowlist。

## r1533B-1 · 任务预算要分三层记：步 / 子步 / 请求，且"用满"不等于"做完" · 来源：GitHub `NVIDIA/NOCA`·`agent/docs/guides/budgets-and-audit.md`（SHA `be0138b6647edb81a2a9189d27b53bbc5ff74834`），2026-12-22 r1533B 经 GitHub MCP 实拉

- **★三层额度各管一段，不能互换**：`max_steps` 管计划步（默认 400）、`max_substeps` 管**每个 executor** 的模型预测次数（默认 400）、`max_model_requests` 管整任务**所有**模型请求（planner/executor/vision/assessment/compaction 全算，默认不设上限）。判据：拿"步数"当"动作数"或反过来，预算永远对不上账。
- **★子步不是动作**：一次预测里点几个工具只算**一个子步**；最终答复、追问澄清、输出不合法后的重试**都算**子步；某次预测的 provider 全部重试失败**仍算一个子步**；**恢复后被批准过的工具重跑不占新预测**。原文 `A prediction that asks for several tools counts as one substep` / `Running a tool that was already approved, after a resume, does not use a new prediction`。判据：要比较两次运行，必须把**预测尝试数、成功响应数、实际动作数**分开数。
- **★并发不摊薄，而是各自满额**：每个并发 executor 都有**自己的** `max_substeps`，剩余额度**不在它们之间平分**；设了 `max_model_requests` 时会**预留一个请求给规划与收尾**。
- **★预算耗尽是一个失败态，不是成功态**：额度用完后该步以 `substep_budget_exhausted` 结束并走正常失败处理，原文 `The agent never reports success because a budget ran out` / `A cap prevents overspending but cannot promise that every branch finishes`。
- **★限额与恢复的方向不对称**：计数跨暂停、审批与重启累积；**调高限额不给运行中的任务加额度**，**调低则按更严的值生效**；无上限的任务恢复时可以接受一个 `max_model_requests`，且按**已用量**校验；进程在"已预留未发送"时崩溃，这个请求**仍可能被计入**。
- **判别**：给任意 agent 加预算，先写清"记的是预测还是动作"，再写清"改配置对在跑的任务有没有效"——这两条不写清，预算就是装饰。
- **提升层**：工具（预算记账口径）／工作流（长任务额度与恢复）／可复用 Skill（预算字段设计清单）。触发词：max_steps、max_substeps、max_model_requests、substep_budget_exhausted、预算恢复、并发额度。

## r1536C-1 · 提权不是"绕开沙箱"，是换执行面：四道门全过才成立，且它绕不过自己门外的那四件事（来源：docs.openclaw.ai `tools/elevated.md`，5,255 B，2026-12-22 r1536C 实拉；逐串命中 `Elevated mode lets it run commands outside the sandbox instead, with your approval rules` / `It cannot bypass a sandbox that the session creator's role requires` / `Elevated mode only changes behavior when the agent is sandboxed` / `Run outside the sandbox, and skip approvals if your exec policy already allows everything` / `skips approvals only when the effective policy is security full and ask off` / `Inline directive on the message (applies only to that message)` / `Session override (set by sending a directive-only message)` / `Global default (agents.defaults.elevatedDefault in config)` / `can only further restrict; both the global and per-agent gate must be true` / `the sender must match both global + per-agent` / `Every channel needs its own tools.elevated.allowFrom.<provider> entry` / `if exec is denied by tool policy, elevated cannot override it` / `It does not let the agent choose any host` / `The ! chat command (alias /bash) needs both tools.elevated and tools.bash.enabled`）

- **★先看有没有沙箱，再谈提权**：沙箱内 agent 的 `exec` 默认在沙箱里跑；提权让它**改在沙箱外、按你的审批规则跑**。原文限定 `Elevated mode only changes behavior when the agent is sandboxed`——**没沙箱时 exec 本来就在宿主上，提权什么也没改变**。→ 判据：**"我要提权"多半说明"我其实没有沙箱"**，先确认隔离层在哪。
- **★四档里只有 `full` 会跳审批，且有前置条件**：`on`（＝`ask` 别名）只是"出去跑、照常审批"；`full` **只有在生效策略本身就是 `security=full` 且 `ask=off` 时才跳过审批**，否则仍按常规审批走。→ 判据：**提权档位不等于审批档位**，"我开了 full 怎么还问我"是正常结果，不是配置失效。
- **★三道解析顺序，越近越优先**：① 消息内联指令（只对这一条生效）→ ② 会话覆盖（发一条只有指令的消息）→ ③ 全局默认 `agents.defaults.elevatedDefault`。**不带参数发 `/elevated` 只查当前档位**。
- **★四道门全过才成立，而且 per-agent 只能更严**：全局 `tools.elevated.enabled=true`；全局 `allowFrom`（**每个渠道各自一条 `tools.elevated.allowFrom.<provider>`，不写就等于该渠道不放行**）；per-agent `enabled` **只能进一步限制**（全局与 per-agent 必须同时为 true）；per-agent `allowFrom`（发送者要**同时**匹配全局与 per-agent）。发送者条目支持 `name:`/`username:`/`tag:`/`id:`/`from:`/`e164:` 前缀，无前缀按发送者 ID/E.164/From 匹配。→ 判据：**"开了但没生效"先按四道门逐道对**，最常见是漏了渠道那一条。
- **★它绕不过的四件事**：**工具策略拒了 `exec`，提权救不回来**；**会话创建者的角色要求沙箱时，提权不能在宿主或节点上跑**；**它不能自选主机**（只用配置好的 exec 目标）；**它与 `/exec` 是两条独立指令**（`/exec` 调会话级 host/security/ask/node，不需要提权）。→ 判据：**提权只改"在哪跑"，不改"能不能跑"**。
- **★`!`（`/bash`）是双开关**：需要 `tools.elevated` 与 `tools.bash.enabled` **同时**开着；关掉提权，`!` 一起失效。→ 判据：**共享同一个开关面的能力，要按"关一个会连带关什么"记账**。
- **与既有条分工**：`system/si-safety` r1232B-1 已定"`tools.elevated` 是 exec 专属逃生门、压不过 deny"；本条补**提权的四道门、三档解析、`full` 的前置条件与它明确管不到的四件事**（重叠约 45%）。**提升层**：工具（四道门与渠道粒度）／工作流（提权请求的分层排查顺序）／可复用 Skill（"提权前五问"：有沙箱吗、选的是哪档、策略本身是不是 full/off、四道门都过了吗、要的到底是提权还是 `/exec`）。触发词：elevated、/elevated on ask full off、elevatedDefault、allowFrom per-channel、per-agent 只能更严、cannot bypass role sandbox、exec-only escape hatch、! 与 /bash 双开关。

## r1537A-3 · 沙箱工作区是"一次带进、按清单带回"的搬运协议：进去的只有那一个提交，回来的有一张明确的白名单与体积上限（来源：docs.openclaw.ai `gateway/sandboxing/workspace-access.md`（8,376 B，2026-12-22 r1537A 实拉）；逐串命中 `Only the selected commit. Your Git configuration, credentials, other branches, and files listed in .worktreeinclude stay out, and the repository's setup script does not run` / `Files that you add on the host later enter only after git add` / `A changed file larger than 64 MiB is not saved` / `The limit for all changes together is 768 MiB` / `These paths stay in the sandbox and are lost with it` / `Use .openclaw/tmp/ for temporary files. Do not change TMPDIR, TMP, or TEMP` / `fetches use --depth=64, and GitHub fetches also use --filter=blob:none` / `git log <base>..<branch> can be wrong` / `Publishing is refused until the refresh is finished` / `Sandboxes get read-only copies of the skills the agent can use`；全库 `768 MiB` 0 · `refresh_base` 0 · `worktreeinclude` 0）

- **三个档位决定"能看见什么"，不是"能写什么"**：`none` 沙箱自带可写工作区、看不到 agent 工作区；`ro` 挂到 `/agent` 只读且写类工具关闭；`rw` 挂到 `/workspace` 可写。**角色要求沙箱时 `rw` 会被降成 `ro` 并记警告**，客人永远改不了共享工作区。
- **进去的只有"那一个提交"**：Git 配置、凭据、其他分支、`.worktreeinclude` 里列的文件都不进去，仓库的 setup 脚本也不跑；宿主后来新增的文件要 `git add` 之后才进得去。子模块改动无法在宿主侧暂存。文件名必须是合法 UTF-8。
- **回来的有白名单与上限**：编辑与新增文件会回写（含被忽略的报告），但 `.git`、`dist/`/`.cache` 忽略文件、`.openclaw/tmp|tools|.pnpm-store|sandbox-skills`、各类缓存目录永远留在沙箱里、随沙箱消失；单文件变更 >64 MiB 不保存，全部变更合计 >768 MiB 不保存（远端 worker 与发布到 GitHub 时大文件直接报错）。临时文件统一放 `.openclaw/tmp/`，不要改 `TMPDIR/TMP/TEMP`。
- **私有检出的历史是短的，`git log` 会骗人**：拉取用 `--depth=64`，GitHub 再叠 `--filter=blob:none`；文件内容与 `git diff <base> <branch>` 是全的，但 `git log <base>..<branch>` 可能缺。要看全史得先从 origin 取基再加深两侧分支。**这解释了"本地明明有提交、远端日志里没有"的假象**，先怀疑克隆形态再怀疑丢提交。
- **更新基线是显式三步而不是随手 merge**：先提交有未暂存改动的文件、结束未完成的 PR 准备 → 跑刷新动作拿回 `baseCommit` 与冲突清单 → 解冲突后带 `conflictsResolved: true` 与该 `baseCommit` 再跑一次 → 测试 + 自动评审 → 才能发布。**刷新未完成前发布被拒**；降级 OpenClaw 前必须先完成刷新，旧版本收不了尾。
- **技能在沙箱里是只读副本**：`none` 放在沙箱工作区的 `skills`；`rw` 时工作区技能在 `/workspace/skills`，其他技能在 `/workspace/.openclaw/sandbox-skills/skills`。想在沙箱里"改技能再立刻生效"是不成立的，得走宿主侧。

## r1538C-3 · 仓库工作树里的"自动准备脚本"是在宿主上跑的：只有直接连接的管理员能触发，且失败会连同分支一起删（来源：docs.openclaw.ai `concepts/managed-worktrees.md`（39,501 B，2026-12-22 r1538C 实拉）；逐串命中 `An executable .openclaw/worktree-setup.sh in the source repository can prepare a new worktree. It runs on the host, so only a directly connected administrator (operator.admin) can request it, for trusted repositories` / `These skip it: other Control UI chats, suggested tasks ... sandboxed sessions, required cloud profiles, and sessions_spawn children` / `OPENCLAW_SOURCE_TREE_PATH` / `OPENCLAW_WORKTREE_PATH` / `It has 120 seconds. A nonzero exit removes the worktree and branch` / `Snapshots include these files, except inside node_modules` / `Keep patterns narrow, or you can copy build outputs and caches`）

- **这是"仓库决定、宿主执行"的口子**：脚本放在被检出的仓库里、却在**宿主**上执行——所以在不可信仓库上开它会直接变成任意命令执行。限制条件只有两条：必须是**直接连接的管理员**发起、仓库必须可信；沙箱会话、子代理、建议任务等路径**一律跳过**。
- **失败即回收**：超 120 秒或非零退出，工作树与分支一起删掉，只回显最近输出与退出码/信号。→ 判据：把依赖下载、服务启动、交互式提示这类"可能挂住"的动作写进脚本，等于给自己埋一个"建了又被删"的循环。
- **环境只给两个变量**：源检出路径与目标工作树路径；子模块要在脚本里显式初始化（即使开了递归）。
- **复制清单要窄**：`.worktreeinclude` 用 gitignore 语法把被忽略的未跟踪文件带进新工作树，模式写宽了会把构建产物和缓存一起搬进去；快照包含这些文件但**不含 `node_modules` 内部**，恢复后要重装依赖。

## r1543B-3 · 云会话的耐久性看"上一次保存的工作区"，中断的回合永不重放（来源：docs.openclaw.ai `gateway/cloud-workers/session-lifecycle`，15,597 B，2026-12-23 实拉）
- **★状态单位是"上次保存的工作区"**：网关重启、机器丢失、跨机移动、断连之后，**一律从上次保存的工作区续**，**被中断的回合不会重放**；要接着做就再发一条消息。→ 判据：**"它是不是白干了"看有没有保存，不看有没有回话**。
- **★工作区同步是白名单，不是整棵树**：回传只含**已跟踪文件、暂存文件、`.worktreeinclude` 文件、消息引用到的 `.artifacts/` 报告与截图**；空目录不保留；一批缓存目录**永不回传**（`.cache/vitest/`、`.cache/openclaw/bun/`、`.cache/ms-playwright/`、`.local/share/pnpm/store/`、`artifacts/task-environment/local/share/pnpm/store/`、`.artifacts/vitest-workers/`、`.artifacts/dist-artifacts.lock/`）。**别把 `.env` 放会话工作区**，改了 `.gitignore`/`.worktreeinclude` 可能让原本被忽略的文件变成可复制。
- **★技能是每轮只读副本，用完即删**：后台命令**不能依赖这些路径**；技能内部的符号链接只允许指向同一技能内的文件，**目录链接、断链、指进 Git 或依赖目录的链接一律拒绝**，硬链接只在内置技能与 Nix store 里可用。
- **★保存未完成就发消息会被排队，别重发**；两边都改了同名文件时**保留网关版本**，聊天里给文件清单与一个 Git ref：`git show :<path>` 看远端版本（路径不存在=远端删了它）、`git checkout -- <path>` 取远端版本；ref 不存在说明通知已过期、**不要再改这个文件**。
- **★拆除要分级看状态，超时不等于已释放**：`draining`/`reconciling` 要**等到 `reclaimed`** 再重置或删除；`environments.destroy {force:true}` 会**丢弃机器上未保存的工作**；**客户端超时、lease 缺失、not found 都不能证明机器已删**；断连后最多等 45 秒才释放；删除检出会话前会先把工作树存到 `refs/openclaw/snapshots/`，仓库型会话删除会连检查点一起删。
- **判重**：回传白名单七类缓存、技能只读副本与链接限制、`git show :<path>` 冲突处理、reclaim 状态机全库 0 命中。**提升层**：工作流（跨机续做的语义）／工具（同步白名单与拆除状态机）／可复用 Skill（"上次保存点"式交接）。

## r1544A-3 · 目的地可以被"钉死"，而验证 profile 的四步清单不能替代一次真跑（来源：docs.openclaw.ai `gateway/cloud-workers/verify-the-profile` 1,875 B 与 `.../placement-and-machine-selection` 5,691 B，2026-12-23 实拉）
- **★目的地可被强制，且失败不回退**：operator 设 `cloudWorkers.requiredProfile` 后 Control UI **不再给选择器**，指定其他目标直接拒；**准备失败时第一条消息保持未发送**，只有重试或停止两个选项，**永不回退到网关主机**。需要沙箱的会话**不能用配对设备 profile**——设备工作区不约束其 OS 账号。
- **★"列表里没有"不是"已删除"**：`crabbox list` 只读；机器从列表消失**不能证明它被删除**，要加 `--retained` 才能找到清理未确认的机器；`warmup` 才建机器、`stop`/`release` 才删。
- **★四步自检不替代第五步真跑**：校验配置与插件（`config validate --json`、`plugins inspect --runtime`）、应用变更、确认 profile 出现在 `environments.list` 的 `profiles` 里——**这三步都不算通过**，还要真派发一个回合、改一个文件确认回到网关、取消后重派、停掉后在 provider 控制台确认机器已消失。
- **★配置生效的边界**：`cloudWorkers` 下的改动免重启，但**运行中的 worker 保留旧设置**（要新建会话才用新值）；`gateway.reload.mode: "off"` 时直接改文件必须手动 `gateway restart`；Codex 还需 `gateway.nodes.commands.allow` 含 `codex.exec-server.stdio.v1` 且无对应 deny。
- **判重**：`requiredProfile`、`--retained`、"列表空≠已删"三处增量未覆盖；与 `remote-exec-world` 既有小节分工：那批讲**会话在远端怎么活、怎么拆**，本条讲**怎么选目的地、怎么证明它真的能用**。**提升层**：工作流（验证顺序）／工具（list/retained/describe）／可复用 Skill（"配置正确≠链路可用"的四步+一跑）。

## r1544B-1 · 云会话的"工作对象"三选一，而模型永远不离开网关（来源：docs.openclaw.ai `gateway/cloud-workers/dispatching-a-session`，4,025 B，2026-12-23 实拉）
- **★三种工作对象语义不同，别混着理解**：**新工作区**是空目录、**不拷本地文件**（默认）；**GitHub 仓库**由 worker 取指定分支、**网关侧什么都不 clone**；**网关文件夹**必须是 Git checkout，worker 拿到的是**带未提交提交的托管 worktree**。
- **★首条消息的耐久边界**：worker 启动期间首条消息**排队等待且能扛网关重启**；setup 中选 Stop 则**消息不发送**（要 Retry 才发）；启动失败或超时的通知会**明确说明消息是否已发**，Retry 会先检查已有 worker；失败 worker 待清理时**先停掉再起新的**；会话有活跃回合时 `sessions.dispatch` 返回 busy。
- **★模型永远跑在网关，只有命令与文件工具在 worker**：worker 不可用时这些调用**直接失败，绝不在网关主机上代跑**；设备 profile 设 `settings.inference: "worker"` 会被拒，必须设 `"gateway"`；未声明云能力的 runtime 根本不提供云目的地。
- **★子会话（`sessions_spawn`）的三个硬约束**：子会话看不到父对话，**整个任务要写进 `task`**（背景、期望输出、小段摘录）；只接受 `task`/`label`/`agentId`/`model`/`runTimeoutSeconds`，**不能带附件也不能选目录**；**"已接受"不是答案**，要等完成消息，事后读 `sessions_history` 前先看 `truncated`、`contentTruncated`、`droppedMessages` 再决定能否引用原文。
- **判重**：`sessions_spawn` 字段面在 `ci-context`/`wb-max-token-saver` KB 有部分条目，但**"接受≠答案"与三个截断标志的判读顺序**、以及**模型不离开网关、worker 挂就失败**这三处为新增量；与 r1544A-3 分工：那条讲**选目的地与验证**，本条讲**派下去之后跑在哪、返回什么算数**。**提升层**：工作流（派发与回收）／工具（worktree 与 history）／可复用 Skill（"子任务回执"的验收写法）。

## r1545A-2 · 拆除是状态机，不是一次 Stop：四态、45 秒与"没删掉"的证据

来源：docs.openclaw.ai `gateway/cloud-workers/session-lifecycle.md`（15,573 B，2026-12-23 r1545A 实拉）。

- **先停回合再停机器**：先 `Stop` 或 `/stop`，再从 placement 芯片选 `Stop cloud device…`；网关会先保存工作区再移除机器。
- **placement 四态**：`draining` / `reconciling` 时要**等 `reclaimed`** 再去 reset 或 delete 会话；environment 处于 `draining`/`destroying` 时**机器可能仍然存在**，错误会一直挂着，可以重试 Stop。只有 `reclaimed` 之后，下一条消息才会启动替代机器（前提是 profile 还在）。
- **Stop 期间机器断连等 45 秒**后强制释放，下一条消息从最后一次保存的工作区继续。
- **三条"看似删了其实没删"的证据否定**：`lease` 缺失、本地认领缺失、`not found` 报错，都**不能证明机器已删**；超时（客户端 10s 或 `--timeout`）也不证明已释放。要回 provider 控制台核对租约。
- **API 回收**：`sessions.reclaim` 需 `operator.write`，取消运行中与排队工作、保存工作区、移除机器，返回 `reclaimed` 或 `local`（本来就没有活跃 worker）。
- **`environments.destroy` 带 `"force": true` 是最后手段**：把 placement 标记为 failed 并**丢弃机器上未保存的工作**，非管理员不要用。
- **判据**：拆除类操作只认 terminal state（`reclaimed`）与 provider 侧租约，不认返回码与"命令没报错"。
- **提升层**：工具（回收 API 与状态字段）/ 工作流（拆除时序）/ 可复用 Skill（"结果不明先看 placement 再重试"的检查项）。


## r1551A-1 · WSL2 网关连 Windows Chrome：两个 loopback 不是同一个，CDP 端口绝不能出本机（来源：docs.openclaw.ai `tools/browser-wsl2-windows-remote-cdp-troubleshooting`，14,778 B，2026-12-23 r1551A 一手实拉；逐串命中 `The Gateway runs in WSL2 on 127.0.0.1:18789` / `Chrome 136 and later need a separate data directory` / `Do not expose the CDP port on 0.0.0.0, a LAN address, or a tailnet address: CDP grants control of the browser session` / `If chrome.exe answers only on [::1], use v4tov6` / `a portproxy rule forwards to itself, or Chrome listens on the other loopback address` / `the user profile does not work across WSL2 and Windows` / `the HTTP endpoint answered, but the DevTools WebSocket could not be opened`）
- **★跨世界的第一原则：两边的 127.0.0.1 不是同一台机器**。WSL2 里的 `127.0.0.1` 是 WSL 自己，Windows 的 `127.0.0.1:9222` 必须写成 WSL 可达的 Windows 主机地址（或 IPv4 映射），`cdpUrl` 填哪个地址，就得先在 WSL 里 `curl` 通那个地址。
- **★按层定位，别在传输层查应用层**：L1 Windows 侧 `chrome.exe --remote-debugging-port=9222`（**Chrome 136+ 必须另给 `--user-data-dir`**）→ L2 WSL 侧 `curl <win-host>:9222/json/version` → L3 配置 `attachOnly: true` 的 remote profile → L4 Control UI 源与 token/配对 → L5 `browser --profile remote open`。`start`/`tabs` 都失败才是 CDP 不通；只有 `open`/`navigate` 失败是导航策略或页面问题。
- **★portproxy 自环是最隐蔽的坑**：`curl` 返回空或 `other side closed`，常见原因是 portproxy 规则把 `127.0.0.1:9222` 又转回自己，或 Chrome 只监听在 `[::1]`——后者用 `netsh interface portproxy add v4tov6 ... connectaddress=::1`；先 `netstat -ano | findstr :9222` 与 `netsh interface portproxy show all` 对一遍 PID 再改配置。
- **★安全红线**：CDP 端口等于浏览器会话控制权，只绑 loopback 或单机转发，**不上 0.0.0.0 / 局域网 / tailnet**；`user` profile 跨 WSL2 与 Windows 不成立，一律 remote profile。
- **★报错先归类再修**：`control-ui-insecure-auth` 是 UI 源/安全上下文问题、`token_missing` 是鉴权配置、`pairing required` 是设备审批——三者都不是 CDP 传输故障；`attachOnly … websocket … not reachable` 表示 HTTP 通了但 DevTools WebSocket 没开；远控后视口/深色模式/语言不对，`browser --profile remote stop` 重启 profile 而不是改页面。
- **提升层**：工具（`cdpUrl`/`attachOnly`/portproxy 三条配置面）／工作流（五层自下而上定位）／可复用 Skill（"跨执行世界先证通地址，再改配置"的检查表）。

## r1552C-2 · 复制节点到另一个环境：配置跟着走，环境依赖在目标处重新判定（来源：docs.dify.ai `en/cloud/use-dify/build/orchestrate-node`，187,125 B HTML，2026-12-23 r1552C 一手实拉；逐串命中 `its configuration moves with it, but the availability of anything that depends on the surrounding environment is re-evaluated at the destination` / `Workflow-specific resources` / `Workspace-specific resources, such as integrations and knowledge bases` / `Pasting across workflows or Dify instances requires the Dify page to be served over HTTPS or accessed via a loopback address` / `They can't read each other's variables, but where parallel branches converge, the downstream node can read from all of them` / `A single execution path can have up to 30 nodes on Sandbox, or up to 100 on Professional and Team` / `The count starts at the Start or trigger node and skips nodes inside Iteration and Loop`）

- **★跨环境搬配置，只有"配置"是可移植的**：节点复制过去，**参数一起走**，但**依赖环境的可用性在目标处重新判定**——流程级资源（变量）、工作区级资源（集成、知识库）在目标环境可能根本不存在。→ 判据：搬完必须逐个核"它引用的东西在目标环境存在吗"，别把"粘贴成功"当"能跑"。
- **★跨实例粘贴有硬前提**：页面必须是 **HTTPS 或 loopback（localhost/127.0.0.1）**，否则粘贴直接不可用。
- **★串行与并行的变量可见性不同**：串行链上每个节点能读**前面任意节点**的变量；并行分支**彼此读不到对方的变量**，但在**汇合点下游**能一次读到所有分支的输出。→ 判据：并行分支之间要传值，必须显式汇合，不能指望"隔壁分支先算完"。
- **★路径长度有预算且循环体不计**：单条执行路径上限 30 个节点（沙箱）/ 100（付费），**从 Start 或触发节点起算，Iteration 与 Loop 内部的节点不计数**。→ 判据：编排过胖先看是不是把可并行的都串起来了。
- **判重**：与 `ci-context` 的"配置重估"不同族——那条讲配置漂移的判定，本条讲**跨环境复制后依赖重判**与并行分支可见性。
- **提升层**：工作流（跨环境搬运验收）／可复用 Skill（配置可移植、依赖不可移植）。触发词：节点复制、跨实例、re-evaluated、loopback、并行分支变量、路径节点上限。

## r1556C-1 · 远端机器的边界是"只收命令与文件操作"：模型、提示、转录、工具策略一个都不下沉（来源：docs.openclaw.ai `gateway/cloud-workers/security-model`，222,076 B 页 / 正文 329 词，2026-12-23 r1556C 实拉；逐串命中 `Turns run on the Gateway` / `The remote machine receives only commands and file operations` / `Model credentials stay on the Gateway` / `Crabbox AWS machines with an instance role are rejected` / `Each dispatch creates a credential for one session. The Gateway stores only its hash` / `A stale worker that reconnects is refused` / `Enrollment is single-use` / `Setup commands should not contain credentials` / `Tokens are not written to command arguments, remote URLs, .git/config, or transcripts` / `Repository hooks do not run` / `OpenClaw does not change provider firewalls` / `Allow always ... up to 30 days or until the Gateway restarts`）
- **★"算在哪跑"与"数据放哪"是两件事**：回合、模型、提示、转录、工具策略**全部留在 Gateway**，远端只收**命令与文件操作**；模型凭证**绝不发给 worker**，且**带 instance role 的 AWS 机器直接被拒**（那台机器自己就能取到云凭证）。→ 判据：**把活外包给远端 ≠ 把上下文外包**；"远端能看到 prompt"是设计错误，不是配置项。
- **★worker 凭证是"一次派发一张、只存哈希、过期即拒"**：每次派发新建一份只服务一个会话的凭证，Gateway **只存其哈希**；**重连的旧 worker 一律拒绝**。→ 判据：**"这台机器昨天授权过"不构成今天可用**；凭证与会话同生命，不与会话同生死的授权就是长期后门。
- **★enrollment 单次使用，失败或超时即吊销**：setup 凭证一次只登记一台设备/一个环境；**setup 命令本身不该包含凭据**（要用 `setup secrets` 单独投递）。→ 判据：**把 token 写进安装命令行**，等于在 shell 历史、进程列表、日志里各留一份。
- **★远端发布走控制面，token 不进四处**：GitHub 发布在 Gateway 侧执行；token **不写进命令行参数、remote URL、`.git/config`、转录**，且**仓库 hooks 不运行**。→ 判据：**"远端机器能推代码"是不需要的能力**；谁持有令牌谁在控制面做，远端只交文件。
- **★出站网络不归编排层管**：`Outbound network access is your provider's policy`，编排层**不改云厂商防火墙**。→ 判据：**"沙箱/网关替我挡网络"是幻觉**，出站限制必须在云侧配。
- **提升层**：工具（凭证一次性 + 哈希存储 + 过期拒绝）／工作流（控制面发布、secrets 单独投递）／可复用 Skill（"远端只拿命令与文件，不拿模型与令牌"）。
- **判重**：库内 `worker credentials` 0 · `stores only its hash` 0 · `GitHub publication` 0；与既有"placement/派发/会话存活"条款分工：那些管**派到哪台、断了怎么办**，本条管**哪些东西永远不下沉**，重叠约 25%。

## r1566A-1 · 隔离随装配而来：失败即降级 + CLI 容器同信任 + 三条硬边界（来源：docs.openclaw.ai `install/docker/compose-operations`，251,761 B HTML / 7,854 字正文，2026-12-23 r1566A 一手实拉）

- **失败即降级**：沙箱设置脚本跑不完时把 `agents.defaults.sandbox.mode` 设为 `off`，流程仍以成功结束。→ 验收动作固定为"回读 sandbox.mode"，不以退出码为准。
- **同信任容器**：`openclaw-cli` 与网关共享 `network_mode: service:` + `pid: service:`，可经 127.0.0.1 直连、可向网关进程发信号；停网关连带停 CLI。→ 自建 compose 两键成对；不把 CLI 当低权限旁路。
- **硬边界**：宿主 docker socket 不得挂进 agent 沙箱；容器以 UID 1000 跑，挂载目录属主不一致会被判 suspicious ownership 而拒绝加载插件；只修出错目录，不递归 chown 整个挂载项目。
- **提升层**：工具／工作流／可复用 Skill（"可选安全项失败即降级"是通用默认风险）。

## r1567C-1 · 远端子机不导入宿主凭证：环境里只许放"占位符"，撤权靠解除 provider 而不是停任务（来源：docs.openclaw.ai `gateway/openshell-workers` 320,864 B HTML / 1,454 词，2026-12-23 r1567C 一手实拉；逐串命中 `The node does not start if the credentialEnv variable is missing or holds a literal key. It must hold an OpenShell openshell:resolve:env:… placeholder` / `Keep real keys in OpenShell providers, never in the image, sandbox environment, workspace, node config or Gateway worker profile` / `Workers never import host credentials, whatever autoProviders says` / `Never put credential placeholders into a model conversation` / `Revoke a credential: detach the provider in OpenShell. Stopping a turn does not revoke it`）

- **★"环境变量里放钥匙"这个习惯要在远端执行面上废掉**：节点启动前会校验 `credentialEnv`——**变量缺失、或里面是字面钥匙，节点直接不启动**，它必须是 `openshell:resolve:env:…` 形态的**占位符**，真钥匙留在 provider 里。→ 判据：**运行时只拿引用、不拿凭证**；把 key 塞进镜像、沙箱环境、工作区、节点配置或 Gateway 的 worker profile 都算违规。
- **★"不导入宿主凭证"是硬约定，配置开关改不了**：`Workers never import host credentials, whatever autoProviders says`。→ 判据：**别指望某个开关让远端"顺便"用上宿主登录态**——那正是凭证外溢的主路径。
- **★占位符不许进对话**：占位符能被消费方解析成真凭证，**写进模型对话等于把兑换券贴出来**。→ 判据：模型上下文里出现 `openshell:resolve:env:` 这类串，即视为泄密级问题。
- **★撤销≠停任务**：撤凭证要在 OpenShell 里**解除 provider 绑定**；**停掉一轮任务不会撤销凭证**。→ 判据：应急时的正确动作是"解绑 + 轮换"，不是"先停下来看看"。
- **提升层**：工具（占位符校验）／工作流（凭证轮换与撤销顺序）／可复用 Skill（"引用而非持有"）。
- **判重**：`openshell:resolve:env` 0 · `import host credentials` 0；与 §r1566A-2（状态目录含明文 token，当凭据对待）分工：那条管**本机落盘**，本条管**远端运行时怎么拿凭证**，重叠 <20%。

## r1567C-2 · 一个共享沙箱里的会话彼此不隔离；"节点起来了"不等于"模型能调通"；--required 是全局开关（来源：同上 `gateway/openshell-workers` 1,454 词，2026-12-23 r1567C 一手实拉；逐串命中 `Sessions on one node share its OpenShell user and sandbox. They are not isolated from each other` / `A started node does not prove that a model call works` / `Test egress policy, TLS inspection and credential revocation with your own image and gateway before production` / `--required affects every session on this Gateway. Turns are blocked while the worker or its model is unavailable` / `Without it, you choose the worker per session`）

- **★同一节点上的会话共享用户与沙箱，彼此并不隔离**：隔离粒度是**节点**，不是会话。→ 判据：**把"多会话"当成"多安全域"是错的**；需要互不影响的场景要**分节点 + 分 stateDir**，不是多开会话。
- **★启动成功只是进程事实，不是能力事实**：节点起来**不能证明模型调用可用**；出口策略、TLS 检查、凭证撤销都要**用自己的镜像与网关先验一遍**再上生产。→ 判据：验收清单里必须有"真实一次调用成功"的一条，不能只看进程在跑。
- **★`--required` 把 worker 变成全局依赖**：一旦设了，**这台网关上的每个会话都必须走它**，worker 或其模型不可用时**整轮被阻断**；不设则按会话选。→ 判据：**给"某个会话要隔离"而打开全局 required，等于给所有会话加了一个单点故障**。
- **★轮换与降级都有顺序**：换凭证＝改 OpenShell 后重启节点；改模型设置**不会覆盖既有节点配置**，要停节点、换新的私有 `stateDir` 再配对；降级前必须先结束或停掉轮次、回收 worker 会话、移除 worker profile，再删配置字段。→ 判据：**"改完配置重启一下"在节点侧不成立**，配置是绑在 stateDir 上的。
- **提升层**：工作流（隔离粒度与验收清单）／工具（required 语义）／可复用 Skill（"进程活着≠能力可用"）。
- **判重**：`share its OpenShell user` 0 · `does not prove that a model call works` 0；与 §r1566A-1（装配即隔离、共享 namespace）分工：那条管**本机容器装配**，本条管**远端节点的隔离粒度与可用性证明**，重叠约 25%。

## r1568A-1 · "跑在哪"不是隔离也不是凭证：profile 缺失就失败、绝不悄悄回落到本机（来源：docs.openclaw.ai `gateway/config-cloud-workers` 1,685 词，2026-12-24 r1568A 一手实拉；逐串命中 `This chooses where sessions run. It is not a sandbox and does not provide credentials` / `If the profile is missing or its worker is offline, turns fail with an error. They never run on the Gateway instead` / `The Gateway still starts without the profile, so you can enroll or repair the worker` / `Existing sessions stay on their current worker when you change it` / `A device profile must leave settings.inference unset or set to "gateway"` / `Users do not need permission to manage cloud workers`）

- **原文要点**：`requiredProfile` 让每个 agent 会话都跑在同一个 profile 上，留空则按会话选；设了之后 Control UI 藏起 destination/machine 选择器；**profile 缺失或 worker 离线时该轮直接报错，绝不改在网关本机跑**；网关**仍会启动**，以便你去 enroll/repair；**改 profile 不影响已存在的会话**（它们留在原来的 worker 上）；device profile 必须让 `settings.inference` 留空或为 `"gateway"`；页面明写"这只决定会话跑在哪，它不是沙箱也不提供凭证"。
- **判重**：`never run on the Gateway instead` 0 命中、`It is not a sandbox` 0 命中；`requiredProfile` 5 文件（均指"必填配置项"层面，无"失败不回落"语义）。与 §r1556C-1（远端只收命令·模型不下沉）重叠约 25%——那条讲**能力下沉边界**，本条讲**位置回落姿态**。与 §r1567C-2（节点起来≠模型可用）分工：那条是"验收藏"，本条是"配置失败时的默认行为"。
- **提升层**：工作流（失败姿态）／可复用 Skill（位置≠隔离≠凭证）。触发词：requiredProfile、不回落本机、不是沙箱不给凭证、既有会话不迁移、inference 必须 gateway。

## r1568A-2 · 工作区持久性三态：默认"改动拷回"、`retained-disk` 留在子机且窗口是硬上限（来源：同上，2026-12-24 r1568A 一手实拉；逐串命中 `By default, accepted changes are copied back to the Gateway` / `retained-disk keeps the repository on the worker's own disk between turns` / `computeWindowSeconds is how long the machine may run, in whole seconds. Activity does not extend it` / `Use Move to Gateway before you stop, archive, delete, or fork the session` / `Changing the profile does not convert existing workspaces` / `Ready workers and suspendAfter do not apply` / `OpenClaw does not start a replacement when the lifetime ends`）

- **三态**：① `mirrored`（默认）——**被接受的改动会被拷回网关**，子机是临时草稿纸；② `retained-disk`——仓库留在子机自己的盘上，靠 `computeWindowSeconds` 给窗口；③ 无盘一次性机器。
- **硬窗口**：`computeWindowSeconds` 是整秒、**活动不延长**、provider 可能设更低上限；`retained-disk` 还需要 repository session + bundled 安装 + Linux azure-sandbox 后端 + `warmImage: false`；此时 `readyWorkers` / `suspendAfter` 失效。
- **唯一搬迁动作**：**停 / 归档 / 删 / fork 之前先 Move to Gateway**（连文件与 git 历史一起拷回，然后移除子机盘）；冷启动后重连也要 provider 支持。
- **换 profile 不转换既有工作区**——想改持久性＝新会话，不是改配置。
- **寿命**：`ttl` 与 `idleTimeout` 取**先到者**结束机器，策略还可再缩短（常规上限 4h、可放宽到 24h）；**到期不会自动补一台**。
- **判重**：`workspaceDurability` 0 命中、`suspendAfter` 0 命中；`retained-disk` 3 文件、`Move to Gateway` 3 文件（均为该词条的零散提及，无三态与硬窗口表述）；`durability` 27 文件讲的多是**记忆/存储持久性**与 Task Flow 的 managed/mirrored 同步，与"临时算力上的仓库归属"不是一回事，重叠约 15%。
- **提升层**：工作流（临时算力上的持久性契约）／工具（三态参数）。触发词：workspaceDurability、retained-disk、computeWindowSeconds、Move to Gateway、换 profile 不搬运、ttl 与 idleTimeout 取先到。

## r1568A-3 · setup 阶段的密钥：授权单元是"主机白名单"，命令只看得到占位符（来源：同上，2026-12-24 r1568A 一手实拉；逐串命中 `Give setup commands access to up to 16 secrets from the shared store` / `Each entry must exist in the store with explicit allowed_hosts. Inline values and env, file, or exec references are rejected` / `Commands see a placeholder, not the secret` / `The Gateway inserts the real value only in HTTPS requests to the allowed hosts` / `Allow only hosts you trust, because a service can return the secret in its response` / `Repositories can request these names but cannot grant themselves access` / `OPENCLAW_*, proxy, certificate, and runner variable names are reserved`）

- **四道匝口**：来源只认 store（**inline 值、`env`/`file`/`exec` 引用一律拒**）；每条必须带**显式 `allowed_hosts`**；一次 setup 最多 16 条；`OPENCLAW_*`、proxy/certificate/runner 变量名保留不可占用。
- **注入形态**：**命令看到的是占位符**，真实值只在"发往白名单主机的 HTTPS 请求"时由网关代入；因此 setup 脚本里 `echo $TOKEN` 拿不到真值，而 `curl https://$TOKEN@allowed-host` 这类写法会把钥匙送出去——工具必须尊重给定的 proxy/cert 设置。
- **爆炸半径由 host 列表决定**：页面明说"只允许你信任的主机，因为**服务可以把 secret 原样放进响应返回**"。白名单宽＝钥匙交出去了。
- **仓库只能申请名字，不能自授权**：`.git` 里的文件无权提升权限；缺条目或缺 host 时 setup **失败并给修复提示**（不是静默降级）。
- **判重**：`setupSecrets` 3 文件（配置项提及）、`placeholder, not the secret` 0、`allowed hosts` 8 文件（OpenShell 侧同一概念）。与 §r1567C-1（远端只放 openshell 占位符）重叠约 40%——**增量正是"授权单元＝host 白名单＋store-only＋16 条上限＋保留名"这套 setup 期规则**，故按增量合并落地，不另起主题。
- **提升层**：工具（注入边界）／工作流（setup 失败即修）／可复用 Skill（授权单元＝主机）。触发词：setupSecrets、allowed_hosts、占位符注入、保留变量名、仓库不能自授权。

## r1568C-2 · 容器里"命令找不到"多半是登录 shell 把 PATH 重置了，不是没装（来源：docs.openclaw.ai `install/docker/sandbox-and-troubleshooting`，422 词，2026-12-24 r1568C 一手实拉；逐串命中 `OpenClaw runs commands with sh -lc (login shell), which sources /etc/profile and may reset PATH` / `Set docker.env.PATH to prepend your custom tool paths, or add a script under /etc/profile.d/ in your Dockerfile`）

- **根因**：命令是用 **`sh -lc`（登录 shell）** 跑的，登录 shell 会 **source `/etc/profile`**，PATH 可能被重置——于是 Dockerfile 里 `ENV PATH=...` 装好的工具在运行时"凭空消失"。
- **两个正解**：① `docker.env.PATH` 显式**前置**自定义路径；② 镜像里放 `/etc/profile.d/xxx.sh`。**运行时 `export` 一次无效**（每条命令都是一个新 shell）。
- **判据**：`command -v xxx` 直接失败但 `ls /opt/xxx/bin` 有文件 → 就是 PATH 问题，不要去重装。
- **判重**：`sh -lc` 8 文件、`login shell` 4 文件（均在审批/命令段绑定语境内，讲"命令怎么匹配"，无 PATH 重置机制）；`profile.d` 0。重叠约 20%。
- **提升层**：工具（PATH 传递）／工作流（容器排障顺序：PATH→归属→资源）。触发词：sh -lc、/etc/profile 重置 PATH、docker.env.PATH、profile.d、命令找不到。

## r1568C-3 · 沙箱"权限错误"改归属、"构建被杀"是资源不足：两类根因各有唯一正解（来源：同上，2026-12-24 r1568C 一手实拉；逐串命中 `Set docker.user to a UID:GID that matches your mounted workspace ownership, or chown the workspace folder` / `A local source image build needs at least 6 GB RAM` / `exit 137` / `Containers are auto-created per session on demand` / `Image missing or sandbox container not starting`）

- **权限错误＝归属错位**：把 `docker.user` 设成与挂载工作区一致的 `UID:GID`，或 `chown` 工作区；`chmod 777` 只是把问题藏起来（以后更难查，且扩大了写入面）。
- **`exit 137` ＝ OOM 被杀**，不是"命令写错"：本地源码构建需 **≥6 GB 内存**，换更大机器类或改用预构建镜像；同一上限下重试必然再死。
- **"容器起不来"先二分**：容器是**按会话按需自动创建**的，第一步永远是补镜像（官方 sandbox setup 脚本，或自定义 `docker.image`），而不是反复重启。
- **判重**：`docker.user` 0、`UID:GID` 0、`profile.d` 0；`exit 137` 库内 0 专节。与 §r1566A-1（装配失败会降级成关沙箱）重叠约 20%——那条讲失败姿态，本条讲三个根因各自的唯一正解。
- **提升层**：工具（归属与资源参数）／工作流（排障二分：归属／资源／镜像）。触发词：docker.user UID:GID、chown 工作区、chmod 777 藏问题、exit 137、6 GB、按会话自动建容器。

## r1569A-3 · 会话归属解析要分五态：查不到 ≠ 无权 ≠ 走默认，混为一谈会把"重试一下"变成"永久拒绝"（来源：docs.openclaw.ai `plugins/sdk-channel-plugins/sessions-and-bindings`，880 词，2026-12-24 r1569A 一手实拉；逐串命中 `You cannot tell right now, for example during an adapter restart. The caller should retry` / `The identity is invalid or not authorized, for example because the account was removed or disabled` / `Use OpenClaw's generic resolution` / `Binding ids are local to a channel and account` / `Omit the scope only for intentional global cleanup` / `fallbackAgentId is used when that plugin has no active inbound claim handler`）
- **★五态必须分开**：`agent`（智能体拥有该路由）／`plugin`+`fallbackAgentId`（插件拥有，插件无活跃入口处理器时落到 fallback）／`unavailable`（**现在查不出**，例如适配器重启中——调用方应**重试**）／`null`（身份**无效或未授权**，如账号被移除/禁用——**拒绝**）／`undefined`（走**通用兜底解析**）。把 `unavailable` 当 `null`＝把临时故障升级成永久封禁；把 `null` 当 `unavailable`＝无限重试一个死账号。
- **★binding id 只在"频道+账号"内唯一**：改/解绑必须带 `scope=该会话`；**省略 scope 只用于刻意的全局清理**——否则一次"清理"会跨账号误伤。
- **★插件拥有的目标没有 agentId**，别用 agentId 是否存在来判断"有没有人管"。
- **提升层**：工作流（错误分流）／工具（契约判读）／可复用 Skill（五态分流表）。触发词：unavailable 就重试、null 即拒绝、undefined 走通用兜底、binding 作用域、fallbackAgentId。

## r1572B-3 · 常驻主机的四个"看起来是细节、其实是必配"的项（来源：docs.openclaw.ai `install/raspberry-pi`，1,029 词，2026-12-24 r1572B 一手实拉；逐串命中 `SD cards are slow and wear out. Use a USB SSD` / `On a headless Pi, enable lingering once so the service survives logout` / `If the Gateway times out while starting, raise the limit in a systemd drop-in` / `Treat the pairing link and JSON output as credentials: do not share them in logs or support requests` / `Reduce swappiness for low-RAM devices`）
- **★无头机器的服务要"linger"才活得下去**：`sudo loginctl enable-linger "$(whoami)"` 只做一次，否则**用户登出即杀服务**——表现为"昨天还好、今天连不上"。
- **★启动超时要改 drop-in，不是改默认值**：机器慢（低配/小内存）时先抬 systemd 的启动超时（drop-in 覆盖），再去怀疑程序本身。判据：**超时是配置问题，不是性能结论**。
- **★存储介质决定寿命**：SD 卡**又慢又会被写坏**，常驻主机用 **USB SSD**；低内存机器同时把 `vm.swappiness` 调低（减少无谓换页），并留 swap 给 1–2 GB 机型兜底。
- **★配对链接与配对 JSON 就是凭据**：文档明写**按凭据对待，不得进日志、不得贴进求助帖**。远程协助时最常犯的错就是把这两样贴出去。
- **★硬件下限要先算再买**：1 GB RAM / 1 核 / 500 MB 磁盘 / 64 位系统是底线，2 GB+ 与 16 GB 存储才叫可用；512 MB 型号直接判不可用——模型在云上跑，本地只负责网关与工具。
- **判重**：`TimeoutStartSec` 0 命中 · `swappiness` 0 命中 · `USB SSD` 0 命中 · `linger` 13 处中仅 wb-execute-discipline KB 提到 `loginctl enable-linger`（未讲"登出即死"的表现与排障顺序）。重叠约 25%。**提升层**：工作流（常驻主机交付清单）／可复用 Skill（凭据不进日志的清单化）。
- 触发词：enable-linger、登出即死、TimeoutStartSec drop-in、SD 卡写坏换 SSD、swappiness、配对链接是凭据。

## r1577B-3 · 本地免凭据操作的前提是"服务真的没在跑"：端口空闲且无 owner（来源：docs.openclaw.ai `releases/2026.12.15`，1,231,235 B / 33,919 词，2026-12-24 r1577B 一手实拉；逐串命中 `devices approve without a token or password when the CLI confirms the default local Gateway is stopped` / `The port must be free and no Gateway owner can be active, even on another port`）

- **★"免密"不是配置项，是一个可验证的状态**：CLI 能自证默认本地网关已停止时，设备列举/审批才免 token 与密码。判据：任何免凭据入口都必须**先证明目标服务处于停止态**，否则退回带凭据路径——免密是状态的副产品，不是权限的默认值。
- **★三个条件要同时成立**：用默认本地连接（不指定 URL）、端口空闲、**没有任何 gateway owner 活着（占着别的端口也算有）**。判据：报"端口被占/已存在实例"时不要换端口硬连，先清残留进程。
- **★与"远程免 token"分清楚**：远程侧那套免 token 只在特定代理身份与两类请求上成立（见 §r825C），本地这套的前提是"服务停着"，两者的边界完全不同，不能互相类推。
- **判重**：`免 token` 命中处为 §r825C 远程 Tailscale 语义，本条讲**本地停止态**，重叠约 40%，独有增量为"停止态自证 + 三条件同时成立 + 端口/owner 区分"，按增量判定合并保留。**提升层：工具（本地鉴权边界）／安全（免密前置）**。
- 触发词：本地免密、devices approve、端口空闲、无 owner、停止态自证。

## r1578A-4 · 没有 deadline 的安静命令：拿句柄收结果，不要再跑一遍

- 要点（来源：同上 `releases/2026.12.13`；逐串命中 `Keeps quiet commands without a process deadline running` / `When background work is supported, callers waiting for results get a handle after two minutes` / `Use it to collect the result or wait for completion instead of running the command again` / `Deadlines still apply`）：无超时的长命令不会自己收尾，等待方在固定窗口（此例 2 分钟）后**拿到的是句柄，不是结果**。判据——**① 句柄是"同一件事的取件凭证"**：用它取结果或等完成；**② 重跑＝另起一个进程**，副作用翻倍（重复写、重复提交），而且第一个还在跑，两者会互相踩；**③ 超时策略仍在**：没有进程级 deadline 不等于没有调用方等待上限，等待上限到期应转"后台继续 + 稍后取件"，不是取消重来。反例：等不到输出就 Ctrl-C 再敲一遍同样的命令。**提升层：工具（进程句柄语义）／工作流（长任务取件）**。触发词：无输出、静默命令、等了很久、拿 handle 取结果、重跑同一条命令。

## r1579C-4 · 检索前置两闸：deadline 与空输入（docs.openclaw.ai `releases/2026.12.9`，12,255 词，2026-12-24 r1579C 一手实拉）

- 要点（来源：docs.openclaw.ai `releases/2026.12.9`，12,255 词，2026-12-24 r1579C 一手实拉；逐串命中 `LanceDB starting recall searches after the deadline expired` / `queries succeeding silently`）：① **deadline 是启动闸门**：剩余预算已不够就不要发起，否则必然超时还占资源——“已经来不及”与“做不完”是两件事，前者不该开工；② **空/空白查询必须报错**，不能返回空结果，否则调用方会把“没输东西”读成“库里没有”；③ 两者都属**发起前**的输入与预算校验，不在超时后补救；④ 报告要能区分“超时未回”“输入为空”“确实无匹配”。反例：空查询返回 0 条，下游据此判定知识库为空。**提升层：工具（检索前置校验）／输出校验（空与无匹配分离）**。触发词：deadline 闸门、空查询静默成功、无匹配、发起前校验。
