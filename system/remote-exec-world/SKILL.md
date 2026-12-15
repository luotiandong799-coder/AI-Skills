---
name: remote-exec-world
display_name: 跨执行世界作业纪律
version: 1.0.0
agent_created: true
module: SI
description: >-
  在一台机器上指挥另一台机器干活（SSH/云主机/容器）时的纪律：坐标必须指执行世界、宿主路径不等于可移植路径、
  控制面与数据面分通道、一次预留一次接受、断链后绝不重放可能已执行的动作。当任务要在远端跑命令/读写文件、
  本地与云主机来回切、或出现"路径明明存在却读不到""断了重跑会不会重复执行"这类疑问时使用。
  触发词：云主机、远端执行、SSH、执行世界、路径不可移植、断链重放、unconfirmed、通道分离、远端 deadline。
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
