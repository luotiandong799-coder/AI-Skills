---
name: credential-scoping
display_name: 凭据按目的释放
version: 1.1.0
agent_created: true
module: SI
description: >-
  处理账号令牌/API key 时的纪律：凭据按"目的地"释放而不是把令牌交给调用方、撤销必须是条件删除、
  撤回权只属于释放者、登出前先问会打断什么、缓存键不能混进客户端元数据。当任务涉及登录态、令牌、
  OAuth/API key 的读取与传递，或出现"登出后请求还在跑""换了账号还拿到旧 token"这类问题时使用。
  触发词：凭据作用域、token 释放、撤销、登出、x-dsh-auth-token、缓存键、身份变化通知、reject、revoked。
---

# 凭据按目的释放

**一句话结论：令牌不该"发给调用方"，而该"按目的地一次性释放"——调用方拿到的是可直接发送的头，不是可以乱用的字符串；撤销必须带匹配条件，撤回权只属于放手的那一方。**

## r1342C-1 · 凭据按目的地释放：调用方拿"可直接发送的 headers"，拿不到令牌本身（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/subsystems/account.md`，SHA `51953d64474467102141db3ccf565c3aa45a8b8d`，2026-12-15 r1342C 经 GitHub MCP 实拉；逐串命中 `Consumers name the destination of one request and receive the headers that request carries; they never read the stored token, choose its header, or decide which origin may receive it` / `for any destination outside the configured inferenceOrigin` / `answers undefined while signed out, during credential removal` / `carry the token as x-dsh-auth-token`；全库 `resolveRequestCredential` 0 / `inferenceOrigin` 0）

- **★三方分工写死**：消费方只说"这一次请求去哪"，拿回**这一请求要带的头**；它不读存储的令牌、不选用哪个头名、不决定哪个源站能收到。
- **★释放函数只在本机（Host-only）跑**，并且**三处一律返回空**：已登出、正处凭据移除中、目的地不在配置的 `inferenceOrigin`——不给"先给再校验"的窗口。
- **★客户端观察态里不含凭据**：`account` 这个 Remote 命名空间只带状态，不带令牌；"能不能用"与"令牌是什么"从两条通路分开。
- **判据**：把 `x-dsh-auth-token` 直接交给上层拼接 ⇒ 令牌进了日志、进了缓存键、进了错误上报，一次误打就把长期凭据泄露出去。
- **与既有条分工**：`si-safety-governance` 的凭据治理六步管"审计—计划—退出码"；本条管**运行期按目的地释放的接口形态**，重叠约 30%。触发词：Host-only、inferenceOrigin、headers not token、no credential in Remote。

## r1342C-2 · 撤销是「条件删除」：只在存储的授权仍匹配那个令牌时才删，存储失败不许掩护拒绝（来源：同上；逐串命中 `whose reject() removes the stored grant only while it still matches that token` / `containing storage failures so the caller reports the destination's rejection`；全库 `条件删除` 0）

- **★删除要带身份条件**：`reject()` 删的是"**仍匹配该 token** 的那份授权"——期间用户重新登录换了新授权，旧请求的拒绝**不许**把新授权一起抹掉。
- **★删除失败不许吞掉"拒绝"这件事**：存储层的错误被就地收敛，好让调用方照实报告"是目的地拒绝了这次请求"，而不是变成一句"删凭据失败"的模糊错。
- **判据**：无条件删除 ⇒ 一次迟到的 401 会把刚登录好的账号踢下线；把存储错误当主要错误 ⇒ 真正原因（对方拒绝）永远查不到。
- **与既有条分工**：r1342B-5 管"断链不重放"；本条管**撤销动作的匹配条件**（删除的幂等身份），重叠约 15%。触发词：reject()、only while it matches、storage failure contained。

## r1342C-3 · 撤回权属于「释放者」：被替换的服务只撤回它自己放出去的凭据（来源：同上；逐串命中 `Its revoked signal aborts when the account signs out of the sign-in that token belongs to` / `once the deepseek-account/signed-out listeners have returned` / `a sign-out ends those requests even after the plugin that sent them has unloaded` / `A credential released by an account service that has since been replaced keeps an unaborted signal, because the replacement withdraws only the credentials it released`）

- **★`revoked` 的触发点在"监听器返回之后"**：登出（用户操作或被拒）先让 `signed-out` 的监听器跑完，再 abort 该次登录所属令牌的请求信号——顺序反了就会出现"正在收尾的清理被自己的请求打断"。
- **★信号比插件活得久**：带着该令牌发出的请求，**即使发它的插件已经卸载**也会被登出终止。
- **★撤回边界按"谁放出去的"划**：被替换掉的账号服务所释放的凭据**保持不 abort**，因为新服务只撤回自己释放的——换代不等于全量作废。
- **判据**：新服务上线就 abort 所有旧凭据 ⇒ 长跑请求被无故掐断；反过来只靠插件卸载清理 ⇒ 登出后仍有请求拿着旧令牌打接口。
- **与既有条分工**：r1342B-5 的"取消不撤销已完成效果"讲远端效果；本条讲**凭据信号的发起者归属**，重叠约 20%。触发词：revoked signal、after listeners return、outlives plugin、replacement withdraws its own。

## r1342C-4 · 有状态断点前先问「会打断什么」：运行任务报告 + 中断权归发起方（来源：同上；逐串命中 `registerRunningTaskReport(report) inside ctx.effect()` / `hasRunningAccountTasks() answers true while any report does, so the sign-out confirmation can warn about work the sign-out interrupts` / `The route plugin owns cancellation of that work after deepseek-account/signed-out` / `the plugin's failure callback for that request cancels the work`）

- **★"正在用这个账号干活"要能被问出来**：计费到账号的模型路由在 `ctx.effect()` 内登记一份运行任务报告；只要有报告说"在跑"，`hasRunningAccountTasks()` 就为真，登出确认就能**具体警告会打断什么**。
- **★中断权归发起方，不归账号服务**：`signed-out` 之后由**路由插件**取消那些工作；超寿命请求靠凭据的 `revoked` 结束，插件的失败回调收尾。
- **★没有报告就等于"没有在跑"**——这是明确的默认，不是未知：宁可让调用方显式登记，也不要服务去猜。
- **判据**：登出直接清凭据 ⇒ 用户看不见"正在跑的推理被掐了"；反过来账号服务替所有人取消 ⇒ 各插件不知道自己的工作被谁停了。
- **与既有条分工**：r1342A-3 的结算条件管事件生命周期；本条管**破坏性操作前的影响面申报**，重叠约 25%。触发词：running task report、sign-out warning、owner cancels、default no work。

## r1342C-5 · 缓存键与通知的元数据边界：凭据级缓存键排除客户端元数据，身份变化只在真变化时通知（来源：同上；逐串命中 `Use credentialHeaders ?? headers for credential-scoped cache keys to exclude client metadata` / `a profile read whose stable ID first becomes available or changes notifies only Host subscribers using watch(signal, true)` / `repeated IDs stay silent` / `The snapshot reuses that ID without issuing a profile request of its own, so an unknown ID leaves userId null instead of delaying the caller` / `Consumers key persistent browser storage by origin and userId and fall back to temporary storage for null`；全库 `credentialHeaders` 0 / `includeIdentityChanges` 0）

- **★缓存键用"凭据头"而不是"整包头"**：`credentialHeaders ?? headers`——客户端元数据（版本、locale、时区偏移）会变，混进键里会让同一凭据的缓存天天 miss。
- **★身份变化的通知只认真变化**：稳定的 profile ID **首次可用或真正改变**时才通知 `includeIdentityChanges` 的订阅者，**重复 ID 保持静默**，订阅者据此重读快照。
- **★不为拿 ID 多打一次请求**：快照复用"上次成功 profile 读到的 ID"，没有就返回 `null`，**不为了补 ID 而拖延调用方**；持久存储按 `origin + userId` 分键，`userId` 为 null 时退到临时存储。
- **判据**：拿"整包请求头"做键 ⇒ 同一个人切个时区就全量失效；把 null ID 当"要先查清" ⇒ 每次首屏都多等一次 profile。
- **与既有条分工**：`wb-max-token-saver`（490 行）的缓存段管 token 前缀缓存；本条管**凭据级缓存的键构成与身份通知条件**，重叠约 20%。触发词：credentialHeaders、exclude client metadata、repeat stays silent、null userId、origin+userId。

## 相邻技能

- `system/remote-exec-world`：跨机器执行时凭据仍按目的地释放。
- `system/si-safety-governance`：凭据审计与退出码（本技能讲运行期释放）。

## r1346A-5 · 秘密作用域的 fail-closed 只在"多 home 已置位"后生效：新宿主不置位=所有护栏静默关闭（来源：同上 `agent/AGENTS.md`，SHA `8602289b4e361852d97b8671488e13181deebfe9`；逐串命中 `agent/secret_scope.py::get_secret fails closed (UnscopedSecretError) only after set_multiplex_active(True)` / `the gateway, cron, migrate and serve set it. A new multi-home host must too, or every guard is silently off` / `Isolation is BETWEEN profiles; children inherit via copy_context` / `a child's UnscopedSecretError is a spawn-site bug, never grounds for an os.getenv fallthrough` / `Delegated children carry delegation_context.py::DELEGATED_CHILD_ENV_MARKER valued as the fenced Kanban board root, not a bare flag`；全库 `UnscopedSecretError` 0 / `DELEGATED_CHILD` 0）

- **★护栏先有"开关"才谈得上护栏**：秘密读取在**多 home 模式置位之后**才 fail-closed（抛 `UnscopedSecretError`）；gateway / cron / migrate / serve 四个入口都置位，**任何新的多 home 宿主必须自己置**，否则"读秘密必须先声明作用域"根本没执行——看着有护栏，实际全开。
- **★隔离的边界是"档与档之间"，不是"进程与进程之间"**：子进程靠 `copy_context` 继承父的档；子进程抛 `UnscopedSecretError` 说明**生成点漏了绑定**，是 spawn-site 的 bug，绝不能拿 `os.getenv` 兜底（一兜底，隔离就从结构性退化成约定性）。
- **★委派子进程的身份用"值"不用"标记"**：`DELEGATED_CHILD_ENV_MARKER` 的值是围栏看板根，而不是裸布尔——裸标记只能回答"是不是子"，带值才能回答"属于哪个围栏"。
- **★判据**：给新宿主接秘密时，检查单第一位是"它置位了吗"，不是"它读对了吗"；出现"该拒绝却读到了"的告警，先怀疑置位，再怀疑逻辑。
- **★提升层**：工具（秘密作用域）+ 工作流（新宿主接入清单）。与 r1342C-1 分工：那条管凭据按目的地释放，本条管**秘密作用域的激活条件与失败归因**。
