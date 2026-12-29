---
name: remote-exec-world
display_name: 跨执行世界作业纪律
version: 1.10.28
agent_created: true
module: SI
modules: SI
description: 规范跨机执行（SSH/云主机/容器）：坐标只认执行世界、路径不可移植、控制/数据面分离与断链禁重放写操作。适用：远端跑命令/读写文件或排「路径存在却读不到/断链重跑」。不适用：图形化远程桌面选型（转 remote-desktop-access）。
---

# 跨执行世界作业纪律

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

## r1348C-3 · 唯一写者 + 所有者栅栏（epoch）：接管先拿锁再 bump（全文见 references/knowledge-base.md）
## r1402B-3 · 搬迁的"放弃源"只有一种合法情形；派发是单向的（全文见 references/knowledge-base.md）
## r1403A-2 · 运行槽是"有下限的弹性池"：默认 8 槽永不因限流而减（全文见 references/knowledge-base.md）
## r1405B-1 · 工单派发默认"小步保守"：单趟最多三个 worker（全文见 references/knowledge-base.md）
## r1405C-2 通道绑定的具体度阶梯与就地升级（全文见 references/knowledge-base.md）
## r1524A-2 · 杀超时只杀得到"壳"：子进程要单独成组、按组发信号、留升级定时器，并给（全文见 references/knowledge-base.md）
## r1526B-3 · 会话级环境覆盖是"临时补丁"不是配置：替换非合并、重启即失、子会话拿副本（全文见 references/knowledge-base.md）
## r1530B-3 · 工作区是默认工作目录，不是沙箱：链接 worktree 要按注册校验（全文见 references/knowledge-base.md）
## r1531B-2 · worktree 的删除权只属于"仍持有注册"的那一方：路径消失就停（全文见 references/knowledge-base.md）
## r1533B-1 · 任务预算要分三层记：步 / 子步 / 请求，且"用满"不等于"做完（全文见 references/knowledge-base.md）
## r1536C-1 · 提权不是"绕开沙箱"，是换执行面：四道门全过才成立（全文见 references/knowledge-base.md）
## r1537A-3 · 沙箱工作区是"一次带进、按清单带回"的搬运协议：进去的只有那一个提交（全文见 references/knowledge-base.md）
## r1538C-3 · 仓库工作树里的"自动准备脚本"是在宿主上跑的：只有直接连接的管理员能触发（全文见 references/knowledge-base.md）
## r1543B-3 · 云会话的耐久性看"上一次保存的工作区"，中断的回合永不重放（全文见 references/knowledge-base.md）
## r1544A-3 · 目的地可以被"钉死"，而验证 profile 的四步清单不能替代一次真跑（全文见 references/knowledge-base.md）
## r1544B-1 · 云会话的"工作对象"三选一，而模型永远不离开网关（全文见 references/knowledge-base.md）
## r1545A-2 · 拆除是状态机，不是一次 Stop：四态、45 秒与"没删掉"的证据（全文见 references/knowledge-base.md）
## r1551A-1 · WSL2 网关连 Windows Chrome：两个 loopback（全文见 references/knowledge-base.md）
## r1552C-2 · 复制节点到另一个环境：配置跟着走，环境依赖在目标处重新判定（全文见 references/knowledge-base.md）
## r1556C-1 · 远端机器的边界是"只收命令与文件操作"：模型、提示、转录（全文见 references/knowledge-base.md）
## r1566A-1 · 隔离是"装配的产物"，装配失败会被降级成"关掉沙箱"，而 CLI（全文见 references/knowledge-base.md）
## r1567C-1 · 远端子机不导入宿主凭证：环境里只放占位符（字面钥匙＝节点拒绝启动）（全文见 references/knowledge-base.md）
## r1567C-2 · 隔离粒度是节点不是会话；节点起来≠模型可用；`--required` 让（全文见 references/knowledge-base.md）
## r1568A-1 · "跑在哪"不是隔离也不是凭证：profile 缺失就失败（全文见 references/knowledge-base.md）
## r1568A-2 · 工作区持久性三态：默认"改动拷回"、`retained-disk（全文见 references/knowledge-base.md）
## r1568A-3 · setup 阶段的密钥：授权单元是"主机白名单"，命令只看得到占位符（全文见 references/knowledge-base.md）
## r1568C-2 · 容器里"命令找不到"多半是登录 shell 把 PATH 重置了，不是没装（全文见 references/knowledge-base.md）
## r1568C-3 · 沙箱"权限错误"改归属、"构建被杀"是资源不足：两类根因各有唯一正解（全文见 references/knowledge-base.md）
## r1569A-3 · 会话归属解析要分五态：查不到 ≠ 无权 ≠ 走默认（全文见 references/knowledge-base.md）
## r1572B-3 · 常驻主机的四个"看起来是细节、其实是必配"的项（全文见 references/knowledge-base.md）
## r1577B-3 · 本地免凭据操作的前提是"服务真的没在跑"：端口空闲且无 owner（全文见 references/knowledge-base.md）
## r1578A-4 · 没有 deadline 的安静命令：拿句柄收结果，不要再跑一遍（全文见 references/knowledge-base.md）
## r1579C-4 · 检索类操作的两道前置边界：deadline 已过不启动新查询（全文见 references/knowledge-base.md）
