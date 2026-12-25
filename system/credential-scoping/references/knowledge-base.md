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

## r1346C-3 · 多档环境里作用域 miss 返回"默认"，绝不回落 `os.environ`：一回落就是静默放开（来源：同上 `gateway/AGENTS.md`，SHA `e131239b9e9a8f43242c2375aa095f4b4b9f37b5`；逐串命中 `Multiplex profile-scoped env reads MUST fail closed — never borrow from os.environ` / `Scope installed + multiplex active → a scoped miss returns the default, NEVER os.environ (a leaked allowlist skips the allow-all check and silently rejects every secondary-profile sender)` / `Never re-implement the reader in an adapter (the try get_secret / except UnscopedSecretError: os.getenv shape drifts into a fallback-after-miss leak)` / `the CREDENTIALS and the AUTHORIZATION flags are read scope-aware`；全库 `allow_bots` 0 / `get_scoped_secret` 0）

- **★`os.environ` 里装的是"默认档"，不是"当前档"**：多档模式下它恒等于默认档的值；所以带作用域的读取**未命中时返回默认值**（例如"不许别的 bot 参与"），**绝不能回落 `os.environ`**。
- **★回落的后果是静默放开**：一份泄漏到进程环境的白名单，会让"允许谁"的检查被跳过——现象是**所有次级档的消息被无声拒收**，而日志里什么都看不出来。判据：**"没能读到"应该更严，而不是更像默认**。
- **★读取只准走共享实现，不准在适配器里重写**：`try: get_secret / except UnscopedSecretError: os.getenv(...)` 这个形状**必然漂移**成"miss 后回落"的泄漏；凭据与授权开关（白名单、allow-all、群策略、bot 互认）都必须经同一个读取器；测试断言每个入口只经它读。
- **★作用域按"档的活动"绑定，不按"轮"**：驱逐、释放、关停、后续回调、媒体投递这些"没有回合在栈上"的路径同样要重新进档作用域，否则次级档的清理会写进默认档。
- **★判据**：多档下"配置明明写了却被忽略"，先查这条读取有没有回落；审计清单里把"miss 后回落到环境变量"列为一类缺陷。**提升层**：工具（作用域读取）+ 工作流（授权开关清单）。与 r1346A-5 分工：那条管"护栏有没有通电"，本条管"读不到时该更严还是更松"。

## r1347A-2 · 秘密只进 `.env`、非秘密进配置文件，且 `set` 按名字路由到该去的文件（来源：GitHub `NousResearch/hermes-agent`·`hermes_cli/AGENTS.md`，SHA `e63c2da788f56a540e278f3151d8cd13401bb471`，2026-12-15 r1347A 经 GitHub MCP 实拉全文；逐串命中 `\.env = SECRETS ONLY` (keys, tokens, passwords)` / `Non-secret settings go in config.yaml; if internal code needs an env mirror, bridge it in code` / `route any bare name registered in OPTIONAL_ENV_VARS ... to \.env ... never to the top level of config.yaml`；全库 `OPTIONAL_ENV_VARS` 0）

- **★按"是不是秘密"分家，不按"是不是运行时可变"分家**：`.env` 只装 key/token/口令；超时、路径、开关这类非秘密一律进配置文件；内部代码确实需要环境变量镜像时**在代码里显式桥接并登记来源**，不让人往 `.env` 里塞设置。
- **★`set` 命令要按登记表决定落点**：参数是裸秘密名就写 `.env`，绝不写配置文件顶层；"配了不生效"多半是写错了文件。
- **★废弃旧名要警告并指向唯一规范名**：旧环境变量标记 deprecated、加载时 warn，规范值改到配置文件键；**不留"两份都能生效"**，否则读取顺序变成隐式规则。
- **判据**：出现"改了没反应" ⇒ 先问该键归 `.env` 还是配置文件；出现"秘密进了配置" ⇒ 写入路由错了。

## r1348A-3 · 凭据分三类：秘密字符串 / **文件类凭据** / 非秘密设置——文件类要按执行后端供给，缺文件报 setup_needed（来源：GitHub `NousResearch/hermes-agent`·`apps/docs/content/en/developer-guide/creating-skills.md`，SHA `527b18d6493910773f6ed4d9345f0997522bdda0`，2026-12-15 r1348A 经 GitHub MCP 实拉全文；逐串命中 `Skills that use OAuth or file-based credentials can declare files that need to be mounted into remote sandboxes` / `Mounted into Docker containers as read-only bind mounts` / `Synced into Modal sandboxes (at creation + before each command, so mid-session OAuth works)` / `Missing files trigger setup_needed`；全库 `credential_files` 0、`required_credential_files` 0）

- **★除了"秘密 vs 设置"，还有第三类：文件**：OAuth token、client secret、service account JSON、证书天生是磁盘文件；每项声明 `path`（相对宿主配置根）+ `description`（谁生成、怎么生成）。
- **★文件类要按执行后端分别供给**：本地后端直接用；容器后端以**只读** bind mount 挂入；远程沙箱在**创建时**同步、并在**每条命令前再同步一次**——会话中途才完成的 OAuth 才不会失效。
- **★缺文件不是崩溃，是 `setup_needed`**：加载时探测存在性，缺就提示去跑设置脚本；不要把"凭据还没拿"当成错误。
- **★"字符串还是文件"是选型问题**：简单 API key 走环境变量；OAuth/证书/服务账号走文件通道——把 JSON 塞进环境变量会同时丢掉轮换与最小权限。
- **判据**：技能/插件要第三方账号 ⇒ 先问凭据形态，再问容器与远程沙箱怎么拿到它。**提升层**：工具（凭据通道）/ 工作流（跨后端供给）。触发词：required_credential_files、OAuth token 文件、read-only bind mount、before each command、setup_needed、凭据三类。
## r1387B-1 · 令牌不透明且每请求解析：撤销即时生效、成员资格按请求判定，外发令牌一律不收 · 来源：Pipedream《How MCP Authorization Works》`https://pipedream.com/docs/conduit/use/mcp-authorization.md`（23,433 B，2026-12-17 r1387B 实拉；逐串命中 `its tokens are never given to MCP clients, and externally issued tokens are not accepted at` / `Opaque, not JWTs. A Conduit token carries no claims to inspect or mis-validate` / `a random 256-bit value that Conduit resolves on every request` / `every request re-validates the bearer and that the caller is still in the workspace` / `only a one-way hash is stored, so a database dump contains nothing replayable` / `The grant ends when its holder leaves the workspace` / `Joining another workspace later never extends a grant approved this way` / `Revoking a client or a user's sessions takes effect on the next request, because every request resolves the token`；全库 `Conduit token` 0、`resolves on every request` 0）

- **★授权服务器自持令牌，身份提供方只负责"认证人"**：Conduit 是 OAuth 2.1 授权服务器本身（不是透传到 IdP），IdP 的令牌**永不交给 MCP 客户端**，**外部签发的令牌在 `/mcp` 一律不被接受**。判据：**"网关校验 JWT"与"授权服务器自己发令牌"是两种形态**——后者是"任何请求都回源解析"，前者要 trust 上游 issuer。
- **★不透明令牌没有 claims 可误读**：随机 256-bit 值，每次请求由服务器解析；**权限判定不在客户端侧**。判据：拿到 JWT 就忍不住 decode 出来当授权依据，正是误用面。
- **★撤销即时生效靠"每请求解析"**：撤客户端或撤用户会话**在下一次请求就生效**——不是等 token 过期。
- **★成员资格是请求时判定，不是签发时快照**：授权**随持有人离开 workspace 即结束**；**后来加入另一个 workspace 不会扩展旧授权**；被移出 workspace 会在会话中途终止该端点访问。
- **★库存储只存单向哈希**：数据库被拖走也没有可重放的凭据。
- **★分工+提升层**：与既有 `wb-context-compressor` KB「MCP 授权工程」（OAuth 2.1 + DCR + issuer/audience/expiry 签名校验）分工——那条管 JWT 校验面，本条管**不透明令牌 + 每请求解析 + 成员资格判定**，重叠约 35%。**提升层：工具（授权服务器形态）／工作流（撤销与成员变更的生效路径）**。触发词：opaque not JWT、resolves on every request、externally issued tokens not accepted、grant ends when holder leaves、revoke next request。

## r1387B-2 · 受众绑定是双向隔离、scope 只是上限：token 进不了管理面，Web 会话也重放不成 MCP bearer（来源：同上；逐串命中 `A token minted for MCP (RFC 8707 resource binding) is valid at /mcp and nowhere else — it cannot drive the management API or the web UI, and a web session cannot be replayed as an MCP bearer` / `Scopes are only a limit on the application` / `Conduit still checks your live role and access policies on every listing and direct call` / `so selecting a scope cannot grant a connector or admin action you could not otherwise use` / `The token works at that URL alone: it is refused at /mcp and at the workspace's URL` / `a token from any other authorization ... is refused at the toolkit's URL`；全库 `双向隔离` 0、`重放不成` 0）

- **★受众绑定（RFC 8707）是双向的**：为 MCP 铸的令牌**只在 `/mcp` 有效**，驱动不了管理 API 与 Web UI；反过来，**Web 会话也不能当 MCP bearer 重放**。判据：只写"token 绑定资源 URI"不够——要同时断言**另一条通道不接受这类凭据**。
- **★更细的绑定按 URL 落地**：toolkit 的 URL 只认该 toolkit 的令牌，`/mcp` 与 workspace URL 上的令牌到这里都被拒 → **拿到哪条 URL 就只走哪扇门**。
- **★scope 只是"申请上限"，不是授权**：每次列举与直调仍查**实时角色与访问策略**，所以**选了 scope 也给不了你本来没有的连接器或管理动作**。判据：把 scope 当"能开就开" ⇒ 把上限误当权限；scope 扩张≠越权可行。
- **★管理权限默认不勾选**：实例级管理员能力要显式 opt-in（默认未勾），工作区工具仍留在该授权的 workspace 内。
- **★分工+提升层**：与 `system/credential-scoping` r1342C-1（按目的地释放）同向，本条给出**凭据受众的反向断言**；与 `si-safety-governance` 的权限分级重叠约 20%。**提升层：工具（凭据受众面）／可复用 Skill（授权检查双向清单）**。触发词：RFC 8707、audience-bound、web session replay、scope is only a limit、live role checked every call。

## r1387B-3 · 轮换要留"在途请求"与"漏收响应"两条宽限：旧件多活几分钟、重放的刷新拿回同一份替换（来源：同上；逐串命中 `Access tokens last 24 hours; clients refresh silently with refresh tokens that are rotated on every use` / `A refresh replaces the access token as well as the refresh token: the access token it replaces keeps working for 5 more minutes, so requests already under way with it finish` / `A replaced refresh token keeps working for 30 seconds and returns the same replacement, so a client that missed a refresh response stays connected instead of being asked to sign in again` / `Authorization codes are single-use and expire in 10 minutes` / `expire after 90 days of disuse`；全库 `keeps working for 5 more minutes` 0、`same replacement` 0）

- **★轮换不是"立刻掐旧的"，是"给在途请求一条尾巴"**：刷新同时换 access 与 refresh，**被换掉的 access 再活 5 分钟**，让已经在飞的请求跑完——否则每次刷新都在制造 401 尖峰。
- **★漏收响应要能"重放拿回同一份替换"**：被替换的 refresh **再活 30 秒**，且**返回同一个替换件**——客户端丢了刷新响应不用重新登录；**多副本客户端同时刷新也不会互踢**。判据：轮换实现若"旧 refresh 立即失效"，就会把网络抖动升级成登录中断。
- **★码一次性 + 闲置过期把"长期凭据"缩到最小**：授权码**用一次即废、10 分钟过期**；refresh **90 天不用即失效**。
- **★判据三问**：刷新后旧件还能用多久？漏收响应能不能拿回同一份？长期不用的凭据会不会自己死？
- **★分工+提升层**：与既有「短期 access token + 轮换」条目分工——那条只说"要轮换"，本条给出**两条宽限窗口的数值语义与顺序**，重叠约 30%。**提升层：工具（令牌生命周期）／工作流（刷新失败排障：先看宽限窗）**。触发词：5 more minutes、same replacement、30 seconds、single-use code、90 days of disuse。
## r1388B-1 · 权限要分成两个互不重叠的面：角色管"谁管理控制台"，访问策略管"谁的 AI 客户端能用哪些工具"；同名组不跨面生效 · 来源：Pipedream《Access Control》`https://pipedream.com/docs/conduit/configure/access-control.md`（18,006 B，2026-12-17 r1388B 实拉；逐串命中 `Roles govern who administers Conduit; groups and policies govern which tools each person's AI client can use` / `Conduit has two separate permission systems, and keeping them apart answers most access questions before they're asked` / `The two never overlap` / `A group named "Admins" on the policies page is just a group — putting someone in it grants tools, not console access — and holding an admin role grants no tools beyond what policy allows`；全库 `角色与策略分离` 0、`管理面与使用面` 0）

- **★管理面与使用面是两个系统，不是一个系统的两种视图**：角色决定"能不能改配置、管人、建连接器、读审计"；策略决定"这个人的 AI 客户端能调哪些连接器与工具"。**两者不互通**。
- **★同名不等于同权**：策略页上的 `Admins` 组只是"一个组"，加入它＝拿到工具，不拿到控制台；反过来，管理员角色也不会额外送工具。判据：用户说"我被设成管理员却还是调不了这个工具"（或反向），答案就在这条。
- **★提升层：可复用 Skill（权限问答的第一分诊）／工作流（排障按面定位）**。触发词：roles vs access policies、two separate permission systems、the two never overlap、管理员调不了工具。

## r1388B-2 · 角色变更受"秩级不变式"约束：不能改/删更高秩者、不能授高于自己的角色、不能改自己、不能把工作区清到无 admin 或 owner；越权时"什么都不应用"（来源：同页；逐串命中 `An admin cannot change the role of, or remove, someone who outranks them, and cannot grant a role above their own` / `Nobody changes their own role` / `A change that would leave the workspace with no admin or owner is refused` / `is refused with nothing applied — including a SCIM push, which surfaces as a sync error` / `Instance admins cannot be renamed or removed from inside a workspace — not by an owner, not by a SCIM push` / `Offboarding someone who operates the instance means removing their instance role first`；全库 `不能授高于自己` 0、`秩级` 0）

- **★四条硬不变式**：① 不能改/删**秩级更高**的人，也不能授**高于自己**的角色；② **没人能改自己的角色**；③ 任何会让工作区**没有 admin 或 owner** 的变更直接拒绝；④ **实例管理员在工作区内不可改名、不可被移除**（owner 也不行），要下线先摘实例角色。
- **★拒绝必须是原子**：被拒的变更**什么都不应用**，连 SCIM 推送也一样，只表现为一次**同步错误**。判据：部分应用＝权限模型被半改，比不改更危险。
- **★秩级落在每个写入口，不只 UI**：UI、API、内置管理工具、SCIM 推送都走同一套秩级检查。判据：只在界面上拦，就是留了 API 后门。
- **★提升层：可复用 Skill（权限变更检查表）／工作流（下线与降级的顺序）**。触发词：outranks、cannot grant above their own、leave with no admin or owner、nothing applied、sync error。

## r1388B-3 · 授权要随"最后一次授予者的当前权限"衰减：管理员被降级/被移除后，他发过的邀请按新权限封顶或失效；重发即作废旧链并退避（来源：同页；逐串命中 `Joining by invite gives the invite's role, but never more than the admin who last sent it could grant when it's accepted` / `an invite from an admin since demoted gives at most their new role, and one from an admin since removed no longer works until another admin resends it` / `Removing someone, or changing their role, ends any invite they still hold to the workspace` / `resending an invite sends a new link and stops the old one working` / `Each resend of the same invite waits longer after the last send (1 minute, then 5 and 30 minutes, 2 hours, and a day from then on)` / `A workspace holds at most 200 invites`；全库 `最后一次授予者` 0）

- **★授权不是一个快照，而是"授予者当下权限"的函数**：邀请兑现时的上限＝**最后一次发送它的管理员此刻**能授的角色；发送者被降级→按新角色封顶；发送者被移除→**旧邀请失效**，要另一个管理员重发才可用。
- **★状态变化要连带回收**：某人被移除或改了角色，**他手上仍未兑现的邀请一并终止**。
- **★链接类授权三条卫生**：重发＝**新链生效、旧链立刻作废**；重发间隔递增（1 分钟→5→30 分钟→2 小时→1 天）防刷邮箱；单工作区有硬上限（200 个邀请），并按管理员与工作区分别限流。
- **★提升层：工作流（邀请与撤销的生命周期）／可复用 Skill（链接式授权的卫生清单）**。触发词：admit as the sender could、demoted gives at most their new role、resend stops the old one working、200 invites。

## r1393C-3 · 定时任务的权限锚在"创作者"，改配置即失效：改投递账号不等于改创建者授权

- **来源**：同上（逐串命中 `the job has no recorded creator channel` / `a later change to its prompt, tools, schedule, or other executable behavior was made without fresh creator authorization (for example, an operator edit from the CLI), which clears the recorded origin` / `The run fails before model/tool execution` / `the error does not show whether the account is still configured` / `status counts these jobs as reauthorizationRequired` / `Recovery: re-save the job's tool cap from the creator's authenticated turn in that conversation` / `the delivery --account does not change creator authority` / `plugin not loaded differs from account not listed, and no scope means there was no scoped registry to check`）。
- **★授权按"创建者来源"记账**：任务记的是"谁在哪个会话里授权了这个工具上限"；后续任何改动（prompt/工具/调度/可执行行为，含 CLI 侧运维编辑）**清空该 origin**，任务进入 `reauthorizationRequired`，运行在调模型/工具**之前**就失败。
- **★修法与误判**：恢复只能回到**原创建者会话**用其本人身份重存一次工具上限；改 `delivery --account` 只换投递账号，**不改创建者权限**。
- **★三种"账号不可用"要分开**：`plugin not loaded`（插件没加载）/ `account not listed`（账号不在清单）/ `no scope`（压根没有作用域注册表可查）；只在作用域注册表里出现的账号**不构成**运行授权。
- **判据**：定时任务突然"什么都没跑就失败"，先查是不是被改过配置导致 origin 被清；别拿换账号或换管理员会话去试。
- **提升层**：安全（授权锚点）+ 工作流（定时任务运维）。

## r1395B-3 · 项目变量：加密+只能轮换、输入面脱敏但输出面不脱敏、删除不级联

- **来源**：activepieces.com/docs/flows/project-variables（4,367 B，同轮实拉；逐串命中 `A variable's value is encrypted at rest and never displayed in the variables list or the edit dialog` / `Rotate value` / `Run details show REDACTED in place of the value in a step's input` / `If a step returns the value in its output, the run details show that output in plain text` / `Deleting a variable doesn't touch the flows that reference it` / `will fail at runtime the next time it runs` / `Names can only contain letters, numbers, and underscores` / `You can't rename a variable later` / `API keys cannot reveal a value` / `VARIABLE_VALUE_REVEALED`）
- **★值不可见、只能轮换**：变量值静态加密，列表与编辑框都不显示；要换值只能 `Rotate value`（改名=删+建，名字只允许字母数字下划线）。→ 判据：**密钥类值靠"轮换"而不是"编辑"来换**，这也让"谁改过值"天然留痕。
- **★脱敏只覆盖输入面**：运行详情里**步骤输入**显示 `REDACTED`，但**某步把值 return 到输出，输出就是明文**。→ 判据：变量一旦被某步原样返回（日志、通知、HTTP 响应），脱敏即刻失效；排查时要沿"输出面"再查一遍，别只看输入面板。
- **★删除变量不级联**：删掉后引用它的流程原样保留，**下一次运行才失败**。→ 判据：删前先搜 `{{variables['NAME']}}` 全量引用并替换，否则故障延迟到下一个触发周期才炸。
- **★谁能读明文**：仅 Editor/Admin 用登录会话调 reveal 端点可取；**API key 不能 reveal**；开了审计的平台每次 reveal 记 `VARIABLE_VALUE_REVEALED`。
- **★凭据走 connection，变量只装普通值**：API key/webhook URL/渠道 id/开关这类"要复用的普通值"才进变量，件的鉴权走该件的 connection。
- **提升层**：工具（平台密钥面与审计）＋工作流（轮换与删除的安全顺序）。
- 判重：`system/skills-security-check` r1229A-2 讲「受保护值在出口边界替换、agent 读取时省略」；本条讲平台变量**输入面脱敏但输出面明文**这半个缺口，以及轮换/删除的级联语义，轴在"同一平台内脱敏覆盖面"。

## r1397A-3 · 分享委派动作不委派身份（来源：docs.langflow.org/authorization，52,400 B）
- 执行主体＝被授权调用者；变量/文件/嵌套流程/消息在其命名空间解析，依赖须其拥有或另共享。
- 撤销只拦新跑与需重检的续跑（含 HITL），不改变在跑主体、不终止在跑工作。
- 公开入口＝匿名不持久化主体，隔离命名空间，不继承 owner 凭据/变量/文件/Memory；不能提交图数据或 tweak。
- HITL 检查点主体必须匹配当前准入主体，无兼容读→升级前排空/取消暂停的公开任务。

## r1397B-2 · 外部密钥库三条边界（来源：docs.n8n.io External secrets，782,100 B）
- 只在凭据字段解析；表达式字段会静默解析成空。
- 项目库仅该项目凭据可引用；全局库在个人项目仅 owner/admin 可用。
- Auto Detect 的所有库共用一个 IAM 身份与权限；要分级须每库一个 IAM 用户 + ARN 限定。
- 版本门槛：多库 2.10.0+、项目库 2.11.0+、项目编辑可用 2.13.0+；多环境靠库环境 + 每环境 token。


## r1401B-1 · 秘密只在出网那一刻存在：子进程拿 sentinel、放行按精确主机、撤销先栅栏再关连接（来源：docs.openclaw.ai `gateway/secrets/secret-store-and-egress.md`，30,323 B，2026-12-17 r1401B 实拉；逐串命中 `puts the existing authenticated sentinel in the subprocess environment, then a Gateway-owned loopback proxy replaces it in request URLs, headers, and streamed bodies immediately before egress` / `a protected value is inert until a supported config field references it with a SecretRef` / `A secret with no allowed hosts is never substituted` / `Hostnames are stored lowercase in ASCII/punycode form and matched exactly; wildcards, suffix matching, and ports are not supported` / `Revocation immediately fences the grant before its connections are closed` / `A failed Worker closes protected egress and requires a Gateway restart` / `an oversized snapshot fails visibly instead of injecting a partial environment` / `Gateway-hosted exec captures the store snapshot on its first execution in a run`；全库 `写后不可读` 0 · `partial environment` 0 · `sentinel 替换` 0）

- **★明文只活在一个点上**：子进程环境里只有 sentinel，由宿主侧回环代理在**URL、header、流式 body 出网前一刻**换成真值——进程里没有明文可漏，日志/堆栈/转写都抓不到。
- **★放行按精确主机**：主机名小写 + ASCII/punycode 归一、**精确匹配**，不支持通配、后缀匹配、端口；**没绑主机就永不替换**（宁可不给，也不给到错的域）。
- **★写后不可读**：protected 类值存进去后 list/get/界面都不再返回，也没有 reveal 接口；只有在被配置字段以 SecretRef 引用前它是**惰性**的。
- **★失败必须朝更严倒**：代理 worker 挂掉＝**关闭受保护出网**并要求重启；快照超预算＝**整包失败**，绝不注入"部分环境"（半套环境比没有更能骗人）。
- **★撤销是"先栅栏（fence grant）再关连接"**：反序会让在途请求带着尚未撤销的授权跑完。
- **★快照按首次执行捕获**：同一轮里后加的凭据要下一轮才生效——改完值别在同一轮验证。
- 判据：审计"密钥会不会漏"只问三处——**替换点在不在出网前、主机白名单写没写、失败是 fail-open 还是 fail-closed**；与 r1342C-1（按目的地释放）分工：那条管"谁拿到头"，本条管"明文活在哪一刻"，重叠约 35%。**提升层**：工具（出口代理形态）／工作流（凭据接入检查单）／可复用 Skill（fail-closed 清单）。触发词：sentinel、egress proxy、allowed hosts exact match、write-only secret、fence before close、fail closed egress、partial environment。

## r1402A-3 · 秘密"只在校验生效面"：未启用面的坏引用不阻塞启动，未映射 owner 必须失败（来源：docs.openclaw.ai `gateway/secrets/runtime-model.md`，10,857 B，2026-12-17 r1402A 实拉；逐串命中 `SecretRefs are validated only on effectively active surfaces` / `Inactive surfaces: unresolved refs do not block startup/reload; they emit a non-fatal SECRETS_REF_IGNORED_INACTIVE_SURFACE diagnostic` / `Web search provider-specific keys not selected by tools.web.search.provider` / `Sandbox SSH auth material ... active only when the effective sandbox backend is ssh` / `The Gateway starts, records the owner as configured-unavailable, and emits a redacted degradation warning` / `Gateway ingress auth, structurally invalid refs or resolved values, owners that require startup to stop on failure, and refs whose runtime owner is not mapped still fail startup` / `An eligible failed owner keeps its last-known-good value ... only when its ref identities, provider definitions, and complete non-secret owner contract are unchanged` / `A strict failure rejects the reload and preserves the active snapshot` / `Sentinels reduce plaintext exposure across the model-call chain, but they are not process isolation` / `OPENCLAW_SECRET_SENTINELS=off ... disables neither exact-value redaction registration nor protected-store sealing` / `Unknown sentinel-shaped values block requests before network activity`）

- **★校验口径按"生效面"，不是按"配置文件里出现的所有引用"**：只有被实际选中的 provider、实际启用的账户、实际生效的 sandbox backend 才算 active；**未启用面上的未解析引用不阻塞启动/重载**，只发非致命 `SECRETS_REF_IGNORED_INACTIVE_SURFACE`。→ 判据：一升级就因"某把没用的旧 key"启动不了，是把 inactive 当 active 了。
- **★降级粒度是 owner 类**：可隔离 owner（模型/技能、媒体/TTS/cron、auth profile、per-agent memory、sandbox SSH、频道账户、插件路由）冷启失败 → 记 **configured-unavailable** + 脱敏告警；而网关入站鉴权、结构性非法 ref、必须停机的 owner、**无映射 owner 一律失败**。隔离 owner **永不回落**到低优先凭据源。
- **★重载是单快照原子发布**：逐 owner 校验后**一次换版**；失败 owner 仅当 ref 身份 + provider 定义 + 完整非秘密 owner 契约**三同**时留 LKG 并标 stale，否则 cold；严格失败**拒绝重载并保活动快照**。
- **★sentinel 的边界要写明**：它降低调用链上的明文暴露，**但不是进程隔离**——真值仍在同进程内存、最终 adapter 边界出现；未走 SecretRef 的明文环境凭据不在保护内。`OPENCLAW_SECRET_SENTINELS=off` 只关**铸造**，不关精确值脱敏登记与受保护存储封印。→ 判据：拿 sentinel 当"进程里没有明文"来写安全结论，是错的。
- **★未知 sentinel 形状值在出网前把请求挡下**：宁可拒发，也不把未解析的 sentinel 转给上游。
- **判重**：r1401B-1 讲替换点/精确主机/失败朝向（重叠约 40%）；本条讲**校验面、降级粒度与重载原子性**，并补"sentinel 不是隔离"的边界声明。
- **提升层**：工作流（凭据上线检查单加"生效面判定"）／工具（超时与降级语义）。触发词：active surface、configured-unavailable、SECRETS_REF_IGNORED_INACTIVE_SURFACE、not process isolation。

## r1404C-3 · 技能环境的注入是"运行内、宿主机、用后即弃"：沙箱收不到，Docker env 还会被元数据看见（来源：docs.openclaw.ai `tools/skills.md` 55,039 B 与 `tools/skills-config.md` 19,856 B，2026-12-17 r1404C 实拉；逐串命中 `skills.entries.<key>.env` and `skills.entries.<key>.apiKey` are added to the environment of commands and CLI backends the run starts` / `The Gateway's own process.env is not changed` / `After the run ends, child processes started later no longer receive them` / `Env injection is scoped to the host agent run, not the sandbox` / `a skill that depends on GEMINI_API_KEY will fail with apiKey not configured unless the sandbox is given the variable separately` / `Users with Docker daemon access can inspect sandbox.docker.env values through Docker metadata` / `Use a mounted secret file, a custom image, or another delivery path when that exposure is not acceptable`）

- **★注入对象是"该轮起的子进程"，不是网关自己**：`env`/`apiKey` 只加进本轮命令与 CLI 后端的环境，**网关 `process.env` 不变**；**轮次结束即撤**，之后起的子进程拿不到——判据：靠"启动时导出一次"实现注入，会让后续所有子进程长期持有密钥。
- **★作用域是宿主运行，不是沙箱**：沙箱里这两个字段**完全无效**，依赖 `GEMINI_API_KEY` 的技能会报 `apiKey not configured`；沙箱必须**另行给变量**（如 `sandbox.docker.env`）。
- **★沙箱 env 有旁路暴露**：能访问 Docker daemon 的人可通过 **Docker 元数据**读到 `sandbox.docker.env` 的值；不可接受时改用**挂载密钥文件 / 自定义镜像 / 其它投递路径**。
- **★CLI 后端两种物料形态**：无库选择时会话把合格技能**物化成临时 Claude Code 插件**经 `--plugin-dir` 传入；有库选择时改用提示目录 + **固定修订路径**，并**省略 `--plugin-dir`** 以免 Claude 原生别名与库命令身份冲突。
- **判重**：`process.env is not changed` 0 命中；与 `credential-scoping` 既有"凭据作用域"条款重叠约 35%（那条讲凭据归属，本条讲**注入生命周期、沙箱盲区与 Docker 暴露面**），独有增量 ≥40%，合并保留。
- **提升层**：工具（技能 env/apiKey 注入点）／工作流（沙箱密钥投递选型）。触发词：host run only、process.env unchanged、dropped after run、apiKey not configured、docker metadata leak、--plugin-dir。

### r1406C-2 显式目标不借凭据

## r1406C-2 显式目标不借凭据，窄例外必须"逐字节同源"

来源：docs.openclaw.ai 的 `cli/resume.md` 目标与认证段。

**默认规则**：显式给目标时，通常必须显式给 token 或密码；**不跨目标借用凭据，也不借用 TLS pin**。

**唯一例外，四个条件缺一不可**：从控制台复制的交接载荷，其 Gateway URL 与**当前 profile 某个已配置目标逐字节一致**时才可复用——① 该 profile 的交互认证与 SecretRef；② 该 profile 已存的**同源**设备认证；③ TLS pin 只在"精确本地目标"或"精确 `gateway.remote.url`"时复用；④ 公共 origin **永远不继承**本地监听器的 pin，需要就显式传指纹。

**不一致就按显式策略拒**：host、port、path、profile、query、fragment 任一不符即拒绝；**从不扫描其他 profile** 去找匹配。

**环境变量不跨界**：交接连接会忽略 `OPENCLAW_GATEWAY_TOKEN`/`OPENCLAW_GATEWAY_PASSWORD` 这类环境回退，避免 shell 里为另一个 Gateway 准备的凭据流进被选目标。判据：**凭据跟着 origin 走，不跟着人走**；"同一台机器"不等于"同一个信任域"。
## r1416B-1 · 全局覆盖凭据的三处默认：环境变量方式官方不推荐、无 token 端点只能调一次、持久化默认关（来源：https://docs.n8n.io/administer/manage-credentials/credential-overwrites.md，5,435B，2026-12-18 r1416B 实拉；逐串命中 `This approach isn't recommended. Environment variables aren't protected in n8n, so the data can leak to users.` / `Without an auth token, the endpoint can only be called once for security reasons.` / `When disabled, overwrites remain in memory on the process that loaded them and n8n doesn't propagate them to workers or preserve them across restarts.` / `Credentials can extend other credentials.`；全库 `credential overwrite` 1 文件且仅一句，本条为增量补全）
- **★覆盖 = 字段被平台值接管，用户看不到却自动生效**：`CREDENTIALS_OVERWRITE_DATA` 全局下发，Editor 默认隐藏被覆盖字段，用户点 "Connect" 走 OAuth 即可——client secret 不进用户视野。
- **★三条默认各有代价**：① **环境变量方式官方明示不推荐**（`Environment variables aren't protected in n8n`，可泄漏给用户）；② 走 REST 端点时**若没配 `CREDENTIALS_OVERWRITE_ENDPOINT_AUTH_TOKEN`，端点只能被调用一次**（安全默认，二次调用被拒，要重复下发就必须带 token）；③ `CREDENTIALS_OVERWRITE_PERSISTENCE` 默认关——覆盖只活在**加载它的那个进程内存**里，不广播给 worker、重启即失，多实例必须显式打开并靠 `reload-overwrite-credentials` 事件下发。
- **★父凭据一处配、子凭据全继承**：`googleSheetsOAuth2Api` extends `googleOAuth2Api`，在父上写参数，所有子凭据自动用。
- **判据**：接管凭据前先问三句——用哪条通道下发（env 还是端点）？端点有没有 token？重启/多 worker 后还在吗？三问答不清就先别宣称"已集中管理"。
- **与既有条分工**：既有 n8n 凭据条只有一句"全局设、用户不可见"；本条补**通道安全默认、一次性调用、持久化边界与继承**，重叠约 20%。
- **提升层**：工具（凭据下发通道）／工作流（多实例一致性）。
- 触发词：凭据覆盖、CREDENTIALS_OVERWRITE、端点只能调一次、重启就没了。

## r1416B-2 · 跑的人是谁：触发跑＝最后发布者；个人凭据进团队项目别人只能看名字，项目凭据才不受发布者变动影响（来源：https://docs.n8n.io/administer/manage-credentials/use-personal-credentials-in-projects.md，6,922B，2026-12-18 r1416B 实拉；逐串命中 `For a triggered run (schedule, webhook, app event, and so on), it's the person who last published the workflow.` / `They keep working on a schedule even if the publisher's own access changes later.` / `n8n disables **Execute** and **Publish** for them` / `Agents use project credentials only`；全库 `acting user` 0、`最后发布者` 0）
- **★两种跑的"人"不一样**：手工跑＝点执行的那个人；**定时/Webhook/应用事件跑＝最后一次发布这个流程的人**。所以"发布者换岗/权限被收"会连带定时任务失效。
- **★项目凭据与个人凭据的寿命不同**：项目持有的凭据对该项目每一次运行都有效，**发布者本人权限后来变了也照跑**；个人凭据带进团队项目"只有你和被直接分享的人能跑"，别人在节点上只看到名字与归属（`Jane's Slack account`），且 `Execute` / `Publish` 被禁用。
- **★Agent 只用项目凭据**：AI agent 与 Slack/Teams 集成还不能用个人凭据——把定时任务挂在个人凭据上等于给它埋一个"换人即断"的定时炸弹。
- **判据**：交接或离职前，先查有没有"定时任务正跑在某个人的个人凭据上"；有就改成项目凭据，别等它某天静默失败。
- **与既有条分工**：r1393C-3 讲"授权锚在创建者、改配置清空 origin"；本条讲**运行身份＝最后发布者**与凭据归属决定可见性，重叠约 30%。
- **提升层**：安全（运行身份归属）／工作流（交接检查）。
- 触发词：谁在跑、最后发布者、定时任务断了、个人凭据、项目凭据。


## r1418B-2 · 会话级永久许可只有宿主能发；审批策略快照用哈希做乐观并发

- **★`participant-session-grant` 作用域只能由网关发放**：`plugin.approval.request` 与 `exec.approval.request` **都拒绝**携带该作用域——插件不能给自己发"本会话永久允许"。没有这项能力时，待审请求只给 **Allow once** 与 **Deny** 两个选项；已记录的会话授权会显示成 `allow-always` 决定但不带作用域。
- **★新字段按需下发，不破坏旧解码器**：`hasReviewEvidence`、`canDecide` 与证据字段只在客户端显式请求（`includeParticipation` / `includeReviewEvidence`）或声明 `approval-review-evidence` 能力时出现；普通投影、事件、列表与历史形状不变。
- **★审批策略快照是乐观并发**：`exec.approvals.set` 带 `baseHash`；**已有快照必须提供 `get` 返回的那个哈希**，过期或缺失一律拒存；只在快照不存在时允许省略哈希。默认本地 CLI 总是带上自己观测到的哈希。
- **判据**：插件文档里写"可以申请会话级允许"就是错的——那条作用域不归插件；改写审批策略前先 `get`，拿哈希再 `set`，否则并发覆盖会被拒（这是保护，不是故障）。
- **提升层**：工具（作用域发放权、并发写保护）／工作流（审批策略变更流程）。
- 触发词：会话级允许、allow-always 作用域、插件自批、baseHash、审批策略并发。

## r1421B-1 · 审批与提醒的投递纪律：内容最小化 · 每发必校 · 静默而非排队

- **★锁屏文本只给"有事要批"，不给细节**：审批推送用通用文案，**命令、工作目录、提示词、插件细节一律不进推送载荷**；点开跳到需要登录的 `/approve/<id>` 页面。→ 判据：**通知是"喊人"，不是"传话"**；把命令原文塞进锁屏，等于把执行面暴露给任何一个路过屏幕的人。
- **★每次发送前重校一次授权，撤销即停投**：发送前复查配对设备的当前审批作用域、操作员角色、用户档案与审批可见性；**被撤销或降级的浏览器不用退订就停止收到审批推送**。→ 判据：**订阅不是授权**——订阅只说明"这个设备想收"，能不能收要按发送那一刻的权限算。
- **★偏好从不授予权限**：通知偏好只决定"要不要打扰"，每次投递仍重查设备、角色、档案与会话可见性；**没有权威会话归属的多用户事件宁可抑制，也不广播给所有 operator**。
- **★安静时段是丢弃不是攒着**：`quiet hours` 抑制匹配的发送，**不排队等时段结束再补发**——过期提醒比没提醒更坏。同类去重：自动化失败只算"定时任务失败"一条，**不再为同一 run 另发一条后台任务失败**；"Agent 完成"要等真正完成，**父任务等子任务不算完成**，且当前正在看该会话的设备不收这条推送（切走或隐藏后恢复）。
- **与既有条分工**：r1418B-2 讲审批作用域归宿主、策略快照用哈希并发；本条讲**推送侧的载荷最小化与逐次重校**，重叠约 20%。
- **提升层**：工具（投递前校验）/ 工作流（通知分级与去重）/ 可复用 Skill（敏感操作通知模板）。
- 触发词：锁屏通用文案、载荷不含命令、发送前重校、撤销即停投、偏好不授权、安静时段不补发、同 run 只报一次。
## r1425A-3 · 出口哨兵：真值不进日志，但未知哨兵形状必须拒发

- **★凭据在解析时铸成进程内不透明哨兵，只有出程那一刻才换成真值**：模型 provider 凭据（SecretRef 支撑）在 model-auth 解析时铸成 `oc-sent-v2.<authenticated-ciphertext>.end` 形态的进程内哨兵；**auth storage、stream options、SDK 配置、日志、错误对象与多数运行期内省看到的都是它**；只有受保护的 model fetch 与本地 provider 健康检查在**每个请求离开进程前**把已知哨兵替换进 URL 与 header 值。
- **★未知哨兵形状的值在发网络前直接拒绝请求**：宁可不发，也不把未解析的哨兵转给 provider；同时把已解析真值登记为**精确值日志脱敏**（纵深防御）。
- **★哨兵不是进程隔离**：真值仍在同进程内存、并在最终适配层边界出现；未走 SecretRef 的明文环境变量完全不在该机制内。关闭开关（`OPENCLAW_SECRET_SENTINELS=off`/`0`/`false`）**只停铸造，不停精确值脱敏与受保护子进程的存储封印**。
- **★同一引用后面轮换了值，保存偏好不会重读**：只改显示或 agent 偏好时可复用活动快照；在同一个 SecretRef 背后换了真值，必须显式触发一次 reload 才生效。
- **判重**：`oc-sent-v2` 全库 0 命中；r1402A-3 讲"只在生效面校验 + owner 类降级三态"，本条讲**出口注入点与拒发**，重叠约 20%。**提升层**：工具（凭据注入时机）/ 工作流（密钥卫生检查单）。
- 触发词：出口哨兵、oc-sent-v2、未知哨兵拒发、精确值日志脱敏、哨兵不是进程隔离、OPENCLAW_SECRET_SENTINELS、轮换后 reload。

## r1501B-3 · 本地优先工具要交一张「哪一步在哪跑」的边界表，默认开启的云同步必须可见可关，本地 MCP 不开放端口（来源：GitHub `fastrepl/anarlog` 的 `README.md`「What runs where」与「CLI and MCP」段，SHA `82f7a3610cbd298cad58e6a8d36ce787cf403d98`，2026-12-21 r1501B 经 GitHub MCP 实拉；逐串命中 `Audio capture and recording | Your device` / `Notes and transcript storage | Local SQLite plus local files` / `With Pro, CloudSync is on by default and starts once encryption setup finishes; turn it off in Settings → Sync` / `The local server opens no port and sends no meeting data to Anarlog's servers` / `anarlog claims no SOC 2, ISO 27001, or HIPAA`）
- **★边界表按"环节"列，不按"功能"列**：采集 / 转录 / 存储 / 摘要与对话 / 同步 / 分享，每一行写清"在本机 / 在你选的 provider / 在厂商云"，以及可选项的开与关。用户判断隐私风险看的是这张表，不是隐私政策长文。
- **★默认开启的云能力必须同时满足三条**：显式可见（设置里有入口）、可单独关、**有前置条件**（如加密初始化完成后才启动）——三条缺一条，"默认开"就等于默认泄露。
- **★本地 MCP 的承诺要可核**：不监听端口、不向厂商服务器发数据、只读本地库；这三句要能被 `netstat` 与配置文件验证，不能只在文案里写。
- **★能力声明要主动写"我没有什么"**：明说无 SOC 2 / ISO 27001 / HIPAA、云在哪个区域、哪些是可选付费能力——把缺口写在前面比被追问后承认成本低得多。
- **判重**：库内 `哪一步在哪跑` 0、`不开端口` 0、`SOC 2` 0；与 `credential-scoping` 既有"凭据作用域"重叠约 30%（那条管密钥能碰什么，本条管**数据在哪个环节离开本机**）。**提升层**：工作流（交付物附边界表）／可复用 Skill（默认开关三条件）。
- 触发词：数据流边界表、runs where、默认开启的云同步、加密完成才启动、本地 MCP 不开端口、无 SOC2 主动披露。

## r1502B-3 · 执行期看到的是"本 run 第一次执行时拍下的环境快照"：之后存的凭据下一轮才生效，两类访问模式的外泄面完全不同（来源：docs.openclaw.ai `gateway/secrets/secret-store-and-egress`，30,835 字符，2026-12-21 r1502B 实拉；逐串命中 `captures the store snapshot on its first execution in a run` / `apply from the next reply` / `storing a credential does not refresh an already-captured exec snapshot` / `write-only after saving` / `no reveal RPC` / `remain visible to admins` / `do not reach Codex native shell` / `never injected into subprocess environments` / `64 KiB`；全库 `already-captured` 0 · `首次执行捕获` 0）

- **★快照时点决定"改了看起来没生效"**：Gateway 托管 exec 在本 run **第一次执行时**捕获 store 快照；此后新增、替换、删除、宿主机改动都从**下一次回复**生效——"存了凭据"不刷新已捕获快照。→ 判据：改完凭据立刻重试同一条命令，看到的可能还是旧环境；必须新开一轮再验，别把时序问题当成配置错。
- **★两种访问模式不是同一类东西**：`kind: secret` 保存即**写后不可读**（列表/界面/CLI 都不返回，没有 reveal 接口），在被 SecretRef 引用或被目的地绑定的出口代理使用前是**惰性**的；`kind: env` 对管理员**可见**、可被列表/读取返回，并以明文注入 Gateway 托管命令——**agent 能打印、外传、落盘**。→ 判据：要"agent 用得上"只能选 env 类，同时接受它不再保密。
- **★env 类明文不会跨到所有子环境**：不进入 Codex 原生 shell、Codex 沙箱 exec-server、ACP 子进程（如 Claude Code）、OpenClaw 沙箱 exec、远程 node——这些路径各自装配子环境。→ 判据：回答"这个变量 agent 能不能读到"必须指明**哪条执行路径**，笼统答"注入了"是错的。
- **★单值 64 KiB 上限**、名字沿用环境变量文法；`secret` 类默认**从不**注入子进程环境，只有显式开启默认关闭的出口代理后才以进程内 sentinel 出现。
- **与既有条分工**：既有条管 sentinel 形态、出网白名单与撤销顺序；本条管**执行期快照时点**与**两类访问模式的可读性差异**，重叠约 30%，独有增量 >65%。
- **提升层**：工作流（凭据变更后的验证时序）／工具（访问模式选型）／可复用 Skill（凭据变更检查单）。触发词：store snapshot、next reply、write-only、no reveal RPC、agent-readable env、64 KiB。
## r1506A-1 · 读侧可见性跟随凭据可用性：看得见"跑过"，看不见"跑出什么"（来源：docs.n8n.io《Understand executions》，2026-12-21 r1506A 实拉；逐串命中 `If an execution used a credential you can't use, n8n hides its data from you` / `You still see the execution's status and timing` / `This includes data that came back from a sub-workflow that used the credential, even when the parent workflow doesn't use it itself` / `The same rules apply to executions you read through the public API or the n8n MCP server`）

- **★缺凭据只藏数据、不藏状态与耗时**：用了你没有的凭据的执行，数据对你隐藏，但**状态与耗时照常可见**。→ 判据：排障时"跑没跑、跑多久"和"它处理了什么"是两条独立可见度；看见 Failed 与时长，不等于有资格读输入输出。
- **★遮蔽沿子流程向下传染，与父流自己用没用凭据无关**：`even when the parent workflow doesn't use it itself`。→ 判据：父流全用自有凭据也可能整段被遮；查"为什么这条全看不见"要往嵌套里查，别只盯父流节点。
- **★三个入口同一套规则**：界面、public API、n8n MCP server 一致。→ 判据：**换接口不能绕过遮蔽**；给 agent 接 MCP 时，这条直接决定它读到的是空还是数据，别在提示词里许"能看全部执行记录"。
- **与 `si-safety-governance` §r1289A-3（三向分离：看得见用了谁 ≠ 能跑 ≠ 能看它产出的数据）分工**：那条管授权面分离与发布前核对；本条补**半遮蔽形态（状态可见/数据不可见）**、**子流程向下传染**、**API 与 MCP 同规则**，重叠约 45%，独有增量 >50%。→ **提升层**：工作流（排障先分状态面与数据面）／工具（API／MCP 读执行数据的预期）。触发词：execution data hidden、status and timing、sub-workflow data、public API、n8n MCP server、半遮蔽。

## r1506C-1 · 多跳 MCP 的凭据有两条路：静态全局变量 header（服务身份）vs 运行时透传入站 `Authorization`（调用者身份）（来源：docs.langflow.org/mcp-client，15,972 字符，2026-12-21 r1506C 实拉；逐串命中 `You can use global variables in header values by entering the global variable name as the header value` / `If this server is nested inside a Langflow flow that runs as an MCP server, you can propagate the incoming request's x-api-key or Authorization header directly to this server at runtime`）

- **★两条路是两种身份语义，选错就变成"代所有人签"**：header 里填全局变量＝**一个服务凭据**给所有调用者用；透传入站的 `x-api-key` / `Authorization`＝**沿用调用者身份**。→ 判据：多用户场景优先透传；只要写死一份全局凭据，下游就分不清是谁在调，权限与审计一起失真。
- **★透传只在"嵌套在本系统 MCP server 内"时成立**：它是运行时条件，不是默认行为。→ 判据：加一层嵌套就要重验一次"身份还传得下去吗"，跳数变化会悄悄把调用者身份换成服务身份。
- **★凭据配置面在组件层，可被全局变量引用**：这决定了轮换方式——换全局变量即换全链路凭据（一次改动影响所有引用者）。→ 判据：改前先查引用者清单，别在共享变量上做定点轮换。
- **与 §r1506A-1（读侧可见性跟随凭据可用性）与 §r1502B-3（执行期快照）分工**：那两条管"能不能看"与"何时生效"，本条管**多跳调用时用谁的身份**，重叠约 30%、独有增量 >60%。→ **提升层**：工具（多跳凭据配置）／工作流（加跳数即重验身份）。触发词：global variables in header、x-api-key propagation、nested MCP server、caller identity、service credential。


## r1507B-2 · 委托令牌的三道闸：一次性短时、权限只取签发者子集、绑定"用户×环境"两维（来源：pipedream.com/docs/connect/managed-auth/tokens，2,201 字符，2026-12-21 r1507B 实拉；逐串命中 `Connect tokens currently have a 4-hour expiry, and can only be used once` / `Always pass scope when you create a Connect token` / `A Connect token can only get scopes that your API client also has` / `Tokens are scoped to end users and environments` / `you pass an external_user_id and an environment` / `it will be saved for that external_user_id in the specified environment` / `webhook_uri`）

- **★委托令牌的权限上限是签发者自身权限的子集，不会更大**：令牌能拿到的 scope 只能 ≤ 调用方 API client 自己拥有的那部分，且要**每次签发时显式列**、只列前端真正要用的那一个（如 `connect:accounts:write`）。→ 判据：**"给子流程/子 agent 发令牌"不能顺手发全量 scope**；默认收紧到本步必需，签发者没有的权限连授都授不出去。
- **★绑定必须写满两维：操作者 × 环境**：令牌创建时就钉死 `external_user_id` 与 `environment`，之后用该令牌连成的账号只落在"这个用户 × 这个环境"格子里。→ 判据：少绑一维就串——只绑用户会在测试/生产间串号，只绑环境会串用户；**绑定维度是设计决定，不是实现细节**。
- **★短时 + 一次性是配套的**：4 小时过期且只能用一次；用完即废，泄漏窗口≈一次点击。→ 判据：前端拿令牌换连接的场景一律用一次性短票，别发长效 key 到浏览器。
- **★连接流程要有回调面**：签发时可带 `webhook_uri` 接收连接状态与错误，UI 不必轮询。→ 判据：异步授权一定要留一个服务端可收的状态通道，否则"用户说连上了但系统没记录"无从排查。
- **与 §r1397A-3（分享只委派动作不委派身份）、§r1506C-1（多跳凭据两身份）分工**：那两条管"谁是执行主体"，本条管**令牌的权限上限与绑定维度怎么设**，重叠约 35%、独有增量 >55%。→ **提升层**：工具（令牌签发参数）／工作流（授权链路设计）。触发词：4-hour expiry、used once、scope subset、API client also has、external_user_id、environment、webhook_uri、一次性短票。

## r1508C-3 · 定时任务的权限既不放大也不自动恢复：手动启动不带调用者的额外权限，重新启用不等于恢复授权（来源：docs.openclaw.ai `automation/cron-jobs/payloads`，24,312 字符，2026-12-21 r1508C 实拉；逐串命中 `Starting a job manually does not give it the caller's extra permissions` / `Re-enabling does not restore revoked access` / `runs with that linked person's current role and identity scopes` / `If policy metadata is missing, an authenticated operator must explicitly reauthorize the job, or its creator must recreate it with a fresh tool cap` / `Jobs that predate an explicit tool policy keep their behavior until their policy is edited` / `It never exceeds the original scopes, and the tool cap, sandbox, and tool denials still apply` / `A script payload cannot be combined with a condition trigger on the same job` / `Connection time counts against the script timeout and each call against the tool budget` / `jobs use the owning agent’s session queue and context, and do not extend daily or idle reset freshness`；全库 `reauthorize` 0 · `tool cap` 0）

- **★"我手动跑一下"不是提权手段**：手动启动**不会**把调用者多出来的权限带给任务；任务始终按它记录的创建者/绑定身份（`that linked person's current role and identity scopes`）执行，且**不超过原始 scope**，工具上限、沙箱、工具禁用继续生效。→ 判据：任务里做不成的事，手动跑一次也做不成；要扩权只能改任务本身的策略。
- **★重新启用 ≠ 恢复授权**：停用再开**不会**把已撤销的访问恢复回来；策略元数据缺失时，必须由认证操作者**显式重新授权**，或创建者用新的工具上限重建任务。→ 判据：任务"开了但不干活"先查授权状态，别反复开关。
- **★老任务不会自动升级到新策略**：在显式工具策略出现之前创建的任务**保持原行为，直到它的策略被编辑**。→ 判据：收紧权限后要主动巡检历史任务，指望"平台统一收口"会留洞。
- **★脚本型任务的两条隐性成本**：`连接时间`计入脚本超时（不是只有执行时间），每次工具调用计入工具预算；脚本 payload **不能**与条件触发放在同一个任务里。→ 判据：脚本里先建连接再干活的写法会吃掉超时额度，重网络任务要预留连接时间。
- **★定时任务借宿在主 agent 的会话队列与上下文里，但不刷新"新鲜度"**：它使用所属 agent 的 session queue/context，却**不会延长** daily / idle reset 的新鲜度。→ 判据：别把"每小时跑一次"当成"会话永不过期"；跨任务依赖的上下文该落文件就落文件。
- **与 §r1507B-2（委托令牌三道闸）分工**：那条管令牌本身的时效与范围，本条管**长期任务的身份与权限在生命周期里怎么漂移**。→ **提升层**：工作流（长驻任务的授权巡检）/ 工具（任务身份与预算）。触发词：cron job permissions、manual start、re-enabling、reauthorize、tool cap、original scopes、script timeout、condition trigger、idle reset。

## r1509C-1 · 凭据只能由人写进库：agent 有提案权没有写值权，且只拿得到 SecretRef（来源：docs.openclaw.ai `tools/secrets.md`，11,209 字符，2026-12-21 r1509C 实拉；逐串命中 `The value never appears in the chat, the session transcript, the tool result, or the model's context` / `the agent receives only entry metadata and its store SecretRef` / `Subagent and ACP worker sessions do not receive it` / `There is deliberately no action that writes a value the agent supplies` / `Requests are protected-secret only` / `an env value is readable through list, so requesting one would break the promise` / `The request is bound to the requesting agent run` / `if that authority closes before you answer, the pending prompt is cancelled and the write is refused` / `Deleted entries are purged after 30 days` / `The agent must report current hosts instead of its proposal`；全库 `SecretRef` 仅 2 处且为网关侧语义、`no action that writes a value the agent supplies` 0）

- **★写值权只在人手里**：`secrets` 只有 `request` / `list` / `delete` 三个动作，**故意没有"写入 agent 提供的值"这个动作**；人把值敲进可信提示框，Gateway 直写共享 secret store，值不进对话、不进 transcript、不进工具结果、不进模型上下文，agent 只拿到元数据与 `SecretRef`。→ 判据：任何"让模型把密钥写进文件/命令"的做法都绕过了这条边界。
- **★只给主会话，不给子会话**：该工具在 primary agent 会话可用，**subagent 与 ACP worker 会话拿不到**；默认开启、无专用配置键，要关就按普通工具 deny（如 `tools.deny: ["secrets"]`）。
- **★只能请求"受保护秘密"，不能请求 env**：`request` 只接受 protected-secret——`env` 值本来就能被 `list` 读出，请求它等于破了遮罩提示的承诺。请求会**阻塞等人**，默认 15 分钟、可调 30–3600 秒；请求**绑定发起它的 agent run**，人还没答而该权限已关闭时，提示被取消、写入被拒。
- **★主机清单是"提议"，落库的是"人看到的+"**：agent 可提 `allowedHosts`；省略时替换请求沿用该条目**当前**主机、新条目从空表起、显式空表保持空。提交时保存的是界面显示/人改过的那份，**即使等待期间有别的写入改了条目**。空表只关闭 egress 替换，不妨碍 config 里的 SecretRef 解析；egress 还需代理启用——**绝不用"把明文塞进命令/URL/日志"绕过缺代理或缺权限**。
- **★提交即定局，后续失败不回滚**：写入 commit 后请求不能再提交；之后运行时刷新失败**不会撤销该写入**，正确动作是修好报错再 `secrets reload`，不是重提。返回的 `currentPolicy` 是**当前主机清单**而非不可变审批凭证——`missing` / `kind_changed` / `unavailable` 都不撤销已存结果，agent 必须报"当前"而不是自己的提案；序列化超 512 字符时只报 `allowedHostCount`。
- **★删除是软删除**：`delete` 按名软删，**30 天后才清除**；web/TUI/Apple 的请求输入都是单行（多行凭据走 CLI `--value-file`），TUI 里主机清单只读、要改去 Control UI；local 模式（`openclaw chat` / `tui --local`）**无法满足 store 绑定请求**，会给出"去跑 `openclaw secrets store` 或用带 Gateway 的 Control UI"的阻断提示。**提升层**：工具（凭据写入边界）／工作流（请求凭据的标准动作序列）。触发词：secrets 工具、人肉写值、SecretRef、subagent 不给、protected-secret only、15 分钟、绑定 run、currentPolicy 非凭证、30 天软删、local 模式不满足。

## r1510B-3 · 凭据面清单必须"代码生成 + CI 校验"，生成失败宁可失败也不发半份（来源：docs.openclaw.ai `reference/secretref-credential-surface`，11,867 字符，2026-12-21 r1510B 实拉；逐串命中 `strictly user-supplied credentials that OpenClaw does not mint or rotate` / `Out of scope: runtime-minted or rotating credentials, OAuth refresh material, and session-like artifacts` / `generated from the source target registry and checked against ... in CI; do not hand-edit entries` / `Source generation fails if a present channel secret-contract artifact cannot load, rather than publishing an incomplete list` / `A plugin without that optional artifact contributes no channel targets` / `This generation check does not change runtime SecretRef owner-isolation behavior`）

- **★谁算"可被引用"的凭据，先划线**：只收**用户自己提供、系统不代为铸造/轮换**的那类；**运行时铸造/轮换的、OAuth refresh 材料、类会话产物**明确排除。判据：一个凭据如果会被系统自动换新，就不该让你用引用指向它（引用会指向已轮换的旧值）。
- **★清单由注册表生成、CI 比对，禁止手改**：支持面来自源目标注册表，并与仓库里的矩阵 JSON 做 CI 校验；手改条目会被校验打回。这条的意义是**防止"文档说支持、代码其实不支持"的漂移**。
- **★生成失败＝发布失败**：只要有一个"存在的"渠道密钥契约产物加载不了，生成就直接失败，**不允许发布一份不完整的清单**（宁缺毋滥）；而插件**没有**这个可选产物时，合法地贡献零个目标——"缺"与"坏"要区别对待。
- **★生成校验不改运行时隔离**：清单是"哪些字段接受引用"的静态事实，不改变运行期 owner 隔离策略；别拿"它在清单里"当作"我能读它"的依据。
- **提升层**：工具（凭据引用面盘点）／工作流（新增可引用凭据时的落地顺序：改注册表→跑 CI→再写文档）。触发词：SecretRef、凭据面、credential surface、user-supplied、runner-minted、OAuth refresh、矩阵校验、生成式文档、清单漂移。

## r1510C-3 · 文档与示例里的密钥要用"明显假的描述性占位符"：真实前缀、PEM 头尾、日志里的 bearer 都会被密钥扫描器判成泄露（来源：docs.openclaw.ai `reference/secret-placeholder-conventions`，1,066 字符，2026-12-21 r1510C 实拉；逐串命中 `Use placeholders that are human-readable but do not resemble real secrets` / `Prefer descriptive values like `example-openai-key-not-real`` / `For shell snippets, prefer `${OPENAI_API_KEY}` over inline token-like strings` / `Literal PEM private-key header or footer text` / `Prefixes that resemble live credentials, e.g. `sk-...`, `xoxb-...`, `AKIA...`` / `Realistic-looking bearer tokens copied from runtime logs`）
- **★占位符要"人看得懂、机器不误判"**：写 `example-openai-key-not-real`、`example-discord-bot-token`，并带上用途（provider/渠道/认证类型）；shell 片段优先写 `"${OPENAI_API_KEY}"` 而不是塞一串像 token 的字符。
- **★四类写法在文档里一律禁用**：PEM 私钥的头/尾行；像真凭据的前缀（`sk-`、`xoxb-`、`AKIA`）；从运行日志里拷出来的"看着像真的" bearer token；以及把真实值截断几位当"示意"。
- **★写文档/写技能示例时同样适用**：示例越像真的越容易被扫描器拦、被复制到生产。判据：**宁可假得明显，也不要真得像**。
- **提升层**：工具（文档与示例审查）／工作流（发布前扫占位符）。触发词：占位符、placeholder、示例密钥、secret scanning、PEM、sk-、xoxb、AKIA、bearer token、文档泄露。

## r1515B-1 · 批准的对象是"将要执行的那一份"：参数被改写、策略列表被增删替换，都必须重新审批（来源：docs.openclaw.ai `releases/2026.12.13`，2026-12-22 r1515B 逐站重拉后深挖子页，逐串命中 `Rechecks trusted tool policies when a plugin changes a tool's inputs so approval for the original request cannot carry over to a different action` / `Fixes missing approval prompts when a delegated agent could expand automatic approvals by editing the agent list by position, removing an override or replacing the list`）

- **★批的是"那一次调用"，不是"那个工具名"**：插件可以在请求发出前改写工具入参，审批若只绑"工具名 + 首次参数"，改写后的动作就带着旧批准溜过去。规则：**审批的键必须包含实际执行参数**；参数在批准后被任何一层改写 → 批准失效，按新参数重新征询。
- **★"改策略"本身是高危动作，必须单独过审批**：自动批准的边界写在配置里（agent 列表、override、白名单），那么"编辑这份列表"就等于间接放开全部审批。真实漏洞：**按位置寻址**（第 N 条）删掉 override、整表替换、或在列表里塞进一个更宽松的 agent。规则：①策略结构的增删改本身就是受审动作；②引用一律用**稳定 ID**，不用位置/序号；③"列表被整体替换"与"逐项删除"同等对待，都要审。
- **★批准后的失效条件要写死**：执行参数变、策略表变、被委派者身份变、目标路径变——任一变化即视为新请求。判据：问一句"用户当初看到的那个东西，和现在要执行的东西是不是同一份"，答否就必须重新问。
- **提升层**：工具（审批键绑定执行参数与稳定 ID）／可复用 Skill（"改策略=高危操作"清单）。触发词：参数被改写、旧批准沿用、按位置删除、整表替换、自动批准被放大、repair by position、approval carry over。

## r1515B-3 · 权限按"调用者身份 + 接收方身份"解析：相对路径与同会话都不是豁免（来源：docs.openclaw.ai `releases/2026.12.13` + `2026.12.14`，2026-12-22 r1515B 实拉，逐串命中 `Fixes relative workspace attachments bypassing the sender's read permissions` / `Leaves out local files the requesting room cannot read when a reply goes back to that room in the same session` / `Prevents read-only chats from changing managed skills and keeps Skill Workshop suggestions in chat history without applying them` / `giving the hooks read-only access`）

- **★相对路径是权限绕过的经典缺口**：附件写成工作区内的相对路径时，若直接按"工作区可读"放行，就绕过了**发送者本人的读权限**。规则：文件读取一律**先解析成规范绝对路径，再按发起者身份校验**；"在同一个工作区/同一个会话里"不构成豁免。
- **★回传也要按接收方过滤**：回复回到某个房间时，把该房间读不到的本机文件带出去同样是泄露。规则：**发送前按接收方身份再过一遍**，读不到就只发文本 + 失败说明，不静默丢文件也不硬发。
- **★只读不是"少个按钮"，是写路径被切断**：只读会话不得修改受管资产（技能/配置）；助手给出的修改建议**只进对话历史，不落盘**——"建议"与"应用"必须分开两个动作。收尾钩子在被取消的运行里应拿到**只读**权限而不是全失效（清点要读，不要写）。
- **提升层**：工具（路径规范化 + 双身份校验）／工作流（建议与应用的分离、只读边界）。触发词：相对路径绕过、sender local、会话内豁免、只读会话改文件、建议未应用、钩子只读、接收方过滤。

## r1515C-3 · 派生即继承：fork、跨房间共享、委派给外部 agent 都不解除原有约束（来源：docs.openclaw.ai `releases/2026.12.11`，2026-12-22 r1515C 实拉，逐串命中 `Keeps room and sender restrictions on tools in effect when you fork a chat, share a session across rooms or connect a chat to an ACP agent` / `Prevents queued system events submitted through the SDK from starting after their Gateway shuts down or the submitting device loses access`）

- **★"复制上下文"不等于"重置权限"**：把一段对话 fork 出去、把会话共享到另一个房间、或把会话接到外部 agent，工具/发送者/房间的限制都必须**跟着复制**。否则一次 fork 就是一次洗白：受限上下文变成不受限上下文。
- **★约束的传递是"交集"，不是"取新"**：派生对象的有效权限 = 原约束 ∩ 新环境约束，任一为空则该动作不可做；不要"以新环境为准"。
- **★排队中的动作要复检授权时效**：SDK 提交的系统事件在排队期间可能跨过网关重启、提交设备失权——执行前必须重新校验"提交者现在还有没有这个权"，失权即丢弃，而不是"已经排上了就跑"。
- **★判据**：任何"把工作挪到别处继续"的动作（fork／share／delegate／replay）都要带三样东西——约束、身份、过期时间；缺一样就按最严处理。
- **提升层**：工作流（派生对象权限继承与复检）／工具（队列执行前的授权再校验）。触发词：fork 后失约束、共享会话权限、委派 ACP、约束交集、排队事件失权、replay 前复检。

## r1516A-3 · 标识符解析只许"精确命中或报错"：容错截断/模糊匹配会把写操作落到别人身上（来源：docs.openclaw.ai `releases/2026.12.17`，2026-12-22 r1516A 实拉；逐串命中 `Rejects malformed agent IDs that could change another agent's identity, bindings, credentials, files or sessions` / `Surrounding spaces and differences in ASCII letter case still work` / `Fixes saved conversation searches returning another agent's chats when a nested filter contains a malformed agent ID. The Gateway now reports an invalid request instead of dropping characters to find a match`）

- **★ID 解析是权限边界，不是输入美化**：一个畸形 agent ID 若被"尽力匹配"到另一个真实对象，后果是**身份、绑定、凭据、文件、会话**五样一起被改/被读——不是"查无此项"，而是"改错人"。
- **★归一化白名单只有两条**：首尾空白、ASCII 大小写差异。除此之外（截字符、去分隔符、前缀/模糊/编辑距离匹配）**一律报错**。一手证据：官方明确把"丢字符去凑一个匹配（dropping characters to find a match）"当缺陷修掉，改成整请求报错。
- **★检索接口也必须同规则**：嵌套过滤器（`scope.agentId` 之类）里的畸形 ID 若降级成模糊搜索，返回的是**别人的数据**——读接口的越界同样算越权。规则：检索参数校验与写操作同一套，不因为"只是查询"就放宽。
- **★空值语义写死，别让"省略"与"空串"等价**：可省略字段 → 用默认路由；显式传空/空白 → 报错。否则"我没指定"和"我指定了个空"会走成同一条路，事后无法归因。
- **★判据**：任何对外暴露的 ID 入口（CLI 参数、API 字段、会话标签、Skill 名）都要有一条"畸形 ID 必须 400/报错"的测试用例，且断言**没有对象被修改**。
- **提升层**：工具（标识符校验与归一化白名单）／可复用 Skill（ID 输入规范）。触发词：畸形 ID、兜底匹配、丢字符、改错 agent、scope.agentId、省略与空串、ID 归一化白名单。

## r1516B-1 · 白名单"解析后为空"必须拒绝：不能退化成"未配置"，也不能用房间级放行顶替成员级（来源：docs.openclaw.ai `releases/2026.12.3`（95,324 字符），2026-12-22 r1516B 实拉；逐串命中 `Blocks outbound WhatsApp direct messages and actions when the configured allowlist contains only invalid entries. An empty or unset list behaves as before` / `Enforces Matrix's group sender allowlist even when it has no usable entries. Allowing the room alone no longer lets its members trigger the agent` / `Keeps a linked sender's assigned role from the time a channel message arrives, including when they forward a large batch at once`）

- **★"空"有三种，授权决策完全不同**：① **未配置**（`raw_count==0`）→ 按旧行为/默认策略；② **显式空**（人为写空）→ 明确定为"无人可入"；③ **解析后为空**（写了条目但全是无效/过期/拼错）→ **必须拒绝**。前两种可以宽松，第三种一旦被当成第一种，就等于"配置写错了 ⇒ 全体放行"。
- **★一手证据与规则**：官方原文 `contains only invalid entries` 时直接**阻断出站消息与动作**，且明确 `An empty or unset list behaves as before`——即把第三种与第一/二种分开处理。规则：解析函数必须返回 `(raw_count, valid_count, invalid_items[])`，`valid_count==0 && raw_count>0` ⇒ fail-closed 并列出无效项。
- **★房间级放行 ≠ 成员级放行**：`Allowing the room alone no longer lets its members trigger the agent`——两个门要分别判定，"这个群里允许用"不等于"这个群里任何人都能用"。成员名单无有效项时仍拒。
- **★身份要按"消息到达时刻"快照绑定**：`the time a channel message arrives`，一次批量转发里几十条消息不能因为后到的状态变化而换了角色判定。规则：权限上下文随消息落库（sender + role + 判定时刻），处理阶段只读不改判。
- **提升层**：工具（白名单解析与空集语义）／可复用 Skill（三态空值：未配置／显式空／解析后空）。触发词：全无效条目、invalid entries、allowlist 空、fail-closed 空集、房间放行、成员放行、角色快照。

## r1517B-1 · 授权检查放在入口、只查一次：飞行中复查会把已批准的操作打成"空决定"（来源：docs.openclaw.ai `releases/2026.12.1`，954,148 字符，2026-12-22 r1517B 实拉；逐串命中 `Checks exec approval run authority once when an approval request starts so granted approvals are not refused or dropped while in-flight work finishes` / `Checks node dispatch run authority once at caller entry so an already-started node command is not refused if the calling run closes mid-flight` / `Stops started node plugin approvals from being cancelled or turned into null decisions mid-flight by redundant re-checks` / `Checks system-agent approval authority once at request start so human-approved config or plugin changes are still applied if the requesting run finishes first`）

- **★授权判定绑在"请求开始"这一刻**：exec 审批、节点派发、系统 agent 配置改动都在入口处校验一次运行权限，之后按已授予的权限走完——飞行中调用方 run 结束、绑定变化，都不该让已批准的动作被拒。
- **★冗余复查比不复查更坏**：同一次审批被反复校验，会把已开始的批准**取消或改写成 null 决定**——人点了"允许"，系统在自己复查时把它抹掉。
- **★判据**：出现"批准了但没执行""批准记录为空"，先查同一条审批链路上有几处在复查权限，而不是查用户是不是点错了。
- **★提升层**：工具（审批生命周期）／可复用 Skill（授权检查点清单：入口一次、执行体不再判定）。触发词：approve once at request start、in-flight recheck、null decision、run closed mid-flight。

## r1518A-1 · 批准要给到期日：新连接或新写权限一到，旧批准就作废（来源：make.com `/blog/ai-agent-accountability`，250,452 字符，2026-12-22 r1518A 实拉；逐串命中 `Record what the agent may do, with the approver's name and an end date beside it, and treat any new connection or new write access as the end of that approval` / `Then ask when each agent's scope was last approved. If nobody knows, it has already expired` / `someone other than the person who built it` / `they should be able to stop the agent or send its work back without being penalized for slowing things down` / `If rejecting an output is not an option, you have a scapegoat in waiting`）

- **★批准不是一个状态，是一段有起止的租期**：每条授权记下三样——能力范围、批准人、**到期日**；没有到期日的授权在系统里和永久授权没区别。
- **★scope 扩张＝旧批准立即终止**：新增一个连接、新增一处写权限，都必须重新批准；不允许"在旧批准下顺手扩权"。
- **★一句判据**：问"这个 agent 的权限上次是什么时候批准的"——**没人答得出，就等于已过期**，先收权再跑。
- **★谁能说不**：批准人必须不是建造者本人，且退回/叫停**不会因为"拖慢进度"被追责**；退回不是选项时，那个"owner"只是替罪的人。
- **★提升层**：工作流（授权台账四列：能力/批准人/批准日/到期日）／可复用 Skill（到期判定问句）。触发词：approval expiry、end date、new write access resets approval、scope 扩张重批、能说不的人。

## r1522C-2 · 凭证"用得到但拿不到"：注入点必须落在 Agent 安全边界之外，环境变量只是出站时的占位符（来源：同上 WaytoAGI 常驻 Agent 架构分析第 7.3 节 `凭证：Agent 用得到，但拿不到`（747,605 B，2026-12-22 r1522C 实拉；逐串命中 `Agent 发出不带凭证的请求，代理注入真实凭证后再转发` / `代理放在 Agent 安全边界外，负责注入凭证、维护白名单、记录审计日志` / `Envoy 的 credential_injector、mitmproxy、Squid、LiteLLM` / `无网络的容器加代理的 Unix socket，或只通过 vsock 连接代理的虚拟机` / `环境变量类在沙箱里只是占位符，请求出站时才替换成真实值` / `用 allowed_hosts 限定目标主机、用 injection_location 限定只替换请求头或请求体` / `mcp_oauth（可自动刷新）、static_bearer、environment_variable`）；全库 `credential_injector` 0 · `allowed_hosts` 0 · `injection_location` 0，与 §r1510C-3（占位符写法）、§r1397B-2（外部密钥库边界）非同轴）

- **★默认形态：Agent 发"不带凭证的请求"，代理在出站时注入**。凭证只存在于 Agent 安全边界之外的代理里，代理同时负责白名单与审计日志。→ 判据：**Agent 进程里能 `env` 出来的密钥，迟早会被写进日志、上下文或子进程**；能不给就不给。
- **★网络隔离要"物理到不通"**：无网络容器 + 代理 Unix socket，或只经 vsock 连代理的虚拟机。→ 判据：只在应用层"记得别访问外网"等于没隔离；隔离要体现为"根本没有路由"。
- **★沙箱里的环境变量只是占位符，出站才替换成真值**：并配两条收窄——`allowed_hosts` 限定可发往哪些主机，`injection_location` 限定只替换请求头或只替换请求体。→ 判据：能替换到任意位置，就等于凭证明文可被拼进 URL 或正文而外泄。
- **★凭证按"终端用户"分仓，三类形态够用**：`mcp_oauth`（可自动刷新，适合会过期的第三方授权）、`static_bearer`（长期令牌）、`environment_variable`（占位符注入）；每个用户一个仓、创建会话时引用。→ 判据：多人/多账号场景共用一个凭证仓，等于把 A 的权限借给 B。
- **与 §r1510C-3 分工**：那条管"文档里怎么写假占位符"，本条管**运行时真凭证放在哪、怎么进请求**。→ **提升层**：工具（注入代理与白名单）／工作流（凭证边界设计）／可复用 Skill（凭证边界自查四问：进程里有没有、能不能发到任意主机、替换位置是否受限、是否按用户隔离）。触发词：凭证边界、注入代理、credential_injector、vsock、Unix socket、allowed_hosts、injection_location、vault、mcp_oauth。

## r1524B-1 · 读到不可信内容就在会话上打持久污点标记：跨回合、跨重启、跨分叉都保留，被污染线程连"装连接器"都先拦住（来源：同上《从第一性原理构建 Personal Agent》`https://www.waytoagi.com/kb/ai-agents/personal-agent-first-principles`，2026-12-22 r1524B 实拉；逐串命中 `来自邮件和网页的不可信文本在每次调用时都会被包进一个全新的 64 位随机标签，正文中任何匹配的标签相似物都会被重写，因为静态标签一旦邮件里包含闭合标签就会失效` / `读取任何外部来源还会在 SQLite 中给对话设置一个污点标记，该标记会在后续回合、重启和分叉后依然存在，因为第 2 回合读过的页面到第 6 回合仍在上下文中` / `一旦某个线程被污染，安装连接器、监视器或技能的工具就会在创建任何审批卡片之前被阻止` / `保存记忆等持久写入会经过一个单独的、无历史检查，任何错误都会失败关闭为一张受污染的审批卡片` / `系统提示词适合表达语气和偏好，所以实际的限制现在都放在 SQLite 或运行时代码里` / `因为一旦你点了卡片上的"批准"，运行时就会把 approved 传为 true，所以返回 requiresApproval true 会把一次本地文件读取变成我可能不小心确认的普通审批提示`）；全库 `污点` 0，与 §r1523C-2 及 `si-safety-governance` 的"输入过滤"不同轴：那类管"内容本身"，本条管"这条会话此后还能做什么"）

- **★围栏必须每次随机化**：不可信文本每次调用都包进**全新的 64 位随机标签**，并把正文里相似标签重写掉——静态标签只要邮件正文里出现同款闭合串就失效。
- **★污点要落库、不能只在上下文里说**：读过外部来源 → 在 SQLite 给**该会话**打标记，后续回合、重启、分叉都保留（因为第 2 轮读的页面到第 6 轮仍在窗口里）。→ 判据：污点只存在提示词里 = 一次压缩或重启就洗白。
- **★污染的后果是"降权"，不是"提醒"**：装连接器/监视器/技能这类动作**在创建审批卡之前就被拦**；持久写入走另一条**不看历史**的检查，任何异常都 fail-closed 成需要审批的卡片。
- **★"禁止"必须写成 `requiresApproval=false`**：把本该无条件阻止的本地文件 URL 交给审批流程，用户点一次"批准"就放行了——因为批准本身会把 `approved` 传成 `true`。→ 判据：高危动作要么 hard-block，要么明确审批；别让它落进"可批准"的通道。
- **★语气归提示词，限制归代码**：系统提示词写风格偏好；真正的边界放在 SQLite 与运行时代码（提示词在 9 万 token、夹着乱 HTML 时就不管用了）。
- **★提升层**：工具（污点与围栏机制）／工作流（降权路径）。触发词：污点标记、taint、64 位随机围栏、fail-closed、hard-block vs 审批、限制写进代码。

## r1526C-2 · 凭据优先级写死成一条链：已存 profile 胜过环境变量、显式顺序未列的 profile 永不尝试、并发改动则拒绝删除（来源：docs.openclaw.ai `auth-credential-semantics`，285,636 B，2026-12-22 r1526C 逐站实拉后深挖子页；逐串命中 `A saved profile therefore wins over an environment variable for the same provider` / `Putting a new key in an environment variable or` / `replace an old saved key: requests still try the saved key first, so a stale saved key keeps failing` / `To rotate a key, update the saved profile as described` / `A stored profile omitted from the explicit order is never tried` / `A valid session pin is tried first even when it is omitted from the order` / `A stored override omitted from the explicit order is never tried. Checks report it with` / `Removing a key is rejected if its binding or credential changed concurrently`）

- **★"换了 key 还是不生效"的根因是优先级不是缓存**：同一 provider 下**已存 profile 优先于环境变量**，把新 key 写进环境变量不会顶掉旧 profile——旧的照样先被尝试、照样继续失败。轮换必须改 profile 本身。
- **★显式顺序是白名单，不是偏好**：写进 `order` 之外的已存 profile **永不尝试**；检查时还会显式报告"它被顺序排除"。判据：配了顺序就等于关掉了顺序外的所有凭据。
- **★唯一例外是会话 pin**：有效 pin 即使不在顺序里也先试，之后才回落到同 provider 的有序候选；冷却/停用只影响对应的那一个 profile，不连坐。
- **★并发改动要拒绝删除**：删除 key 时若绑定或凭据已被并发修改，直接拒绝——按旧读快照删掉别人刚换的凭据，比删不掉更糟。
- **判重**：本技能既有条讲作用域 fail-closed、轮换宽限窗口、缓存键；本条讲**解析优先级与删除的并发保护**，重叠 <25%。全库 `saved profile wins` 0、`never tried` 语境无重叠。
- **提升层**：工具（凭据解析链）／工作流（轮换排障顺序：先看存的是哪份）／可复用 Skill（轮换检查单）。触发词：saved profile vs env、stale saved key、explicit order、session pin、reject removal、concurrent change。

## r1526C-3 · 替换凭据先落到"非活跃 profile"：不进轮转、不可 pin、不复制，跑通一次无工具测试回合再问是否切换（来源：同上 `auth-credential-semantics`；逐串命中 `When setup replaces a credential, it saves the new one under a separate, inactive profile ID` / `An inactive replacement never enters normal rotation, cannot be pinned, and is never copied to another agent` / `After one successful tool-free test turn, setup asks whether to activate it` / `Declining, or a failed test, keeps the current connection` / `Saving an API key can activate a profile listed ahead of a subscription profile` / `If that moves a configured model to metered API-key access` / `Setting or clearing an agent's stored auth order reports affected billing routes`）

- **★新旧凭据并存，新件先"待激活"**：替换不是原地覆盖，而是另存一个非活跃 profile——不进轮转、不可 pin、不复制给别的 agent。回滚只需不激活，不用再找旧 key。
- **★激活的唯一门票是一次"无工具"的成功测试回合**：先证明凭据本身能用，再问是否切换；拒绝或测试失败都保持原连接。判据：没跑过真实调用的新凭据不许进轮转。
- **★换 key 会改计费路径，必须事前报**：保存 API key 可能让排在前面的订阅 profile 失去优先，把某个模型从订阅额度切到按量 API 计费；显式改 auth order 要报出受影响的路由。判据：任何凭据写入的返回里都应能回答"哪些模型/agent 的计费口径变了"。
- **判重**：与 C-2（解析优先级）互补：C-2 管"读哪一份"，本条管**写入替换的生命周期与计费影响**；全库 `inactive replacement` 0、`affected billing routes` 0。
- **提升层**：工作流（凭据替换与回滚）／工具（非活跃 profile 与计费路由报告）／可复用 Skill（凭据变更检查单）。触发词：inactive profile、tool-free test turn、declining keeps current、metered API-key access、billing routes。

## r1529B-3 · 借第三方 CLI 的登录态但不碰它的 token：隔离临时目录 + 禁掉它的原生执行工具；密钥来源优先级必须写死（两家默认相反）（来源：GitHub `openhackai/OpenHack`·`README.md`（SHA `f28a45807bf8508aabd9eca37a87c2c4ef5243e6`），2026-12-22 r1529B 经 GitHub MCP 实拉；逐串命中 `Subscription adapters invoke the provider CLI in an isolated temporary directory with its native execution tools disabled. They reuse the CLI's authentication without copying its login tokens` / `Subscription requests can be slower because each tool round invokes the CLI again` / `An API key in the environment takes precedence over a saved key` / `They are not returned by the dashboard API or included in reports` / `Saved API keys are local plaintext in credentials.json, with owner-only file permissions where supported`；全库 `不复制 token` 0 · `原生执行工具` 0）

- **★要用某个 CLI 的订阅额度，就复用它的"登录态"而不是"token 文件"**：把官方 CLI 当子进程调用，工作目录给一个隔离的临时目录，并**关掉它自带的执行/写入工具**，让它只负责推理。判据：**复制的 token 是永久资产，登录态只是当下的一次授权**——复制会扩大凭据留存面并绕过原 CLI 的轮换；关掉原生工具则把"谁能动手"收回编排方。代价要认：每轮工具调用都要重起一次 CLI，比直接调 API 慢。
- **★密钥来源优先级不存在"通用默认"，必须在配置里写死并做检查**：同一天两条一手事实方向相反——OpenHack 是"环境变量里的 key 优先于已保存的 key"，OpenClaw（§r1526C-2）是"已存 profile 优先于环境变量，先试旧 key 会一直失败"。判据：**优先级是产品决策，不是自然规律**；接一个陌生工具前先实测"两个来源同时存在时谁赢"，把结论写进技能，别按上一家的记忆套。
- **★密钥只影响出站，不回流到任何"可读面"**：密钥不出现在仪表盘 API 的返回里、不进报告文件，落盘权限收到仅属主；同时承认一个现实——本机明文存 `credentials.json` 是这类工具的常态，所以真正的边界在"谁能读那个文件"。判据：**验证密钥安全只问三句：谁能读到、会不会被回传、轮换要改几处**。
- **提升层**：工具（凭据来源与隔离调用）/ 工作流（第三方 CLI 接入检查单）/ 可复用 Skill（优先级与回流面清单）。触发词：reuse login without copying tokens、isolated temp dir、native tools disabled、env key vs saved profile precedence、keys not returned in reports、owner-only file permissions。

## r1531A-1 · 会话续接链接"能指路不能带钥匙"：载荷只放会话键＋地址、短 ID 权威而 slug 只装饰、歧义给候选不猜 · 来源：concepts/session-attachment，r1531 实拉

- **★续接串是"路标"，凭据必须另走一条路**：控制台复制出来的 `resume` 命令只带一段不透明、带版本的载荷，里面仅编码 `agent:<agentId>:<rest>` 这个会话键与该 Gateway 的 WebSocket URL；不含 token、密码、设备凭据。键长度上界 512 个"用户可见字符"，字母表是 URL-safe 的，所以在 POSIX shell、PowerShell、`cmd.exe` 里都无需加引号即可粘贴。终端侧独立完成认证。判据：**一个可粘贴串忘记清除就等于把凭据留在聊天记录里**——凡是会进聊天框、工单、截图的字符串，都不许装秘密。
- **★短 ID 权威，显示 slug 只是装饰**：短形式取会话 UUID 前 8–32 位小写十六进制、去横线；slug 仅在同前缀出现多义时，用"完全相同的 slug"打破平局。CLI 短链里 `agentId` 段也只是装饰——Gateway 按 short ID 解析，不受该段约束。判据：**把人类可读的部分当权威，等于让改名/拼错直接指向错会话**。
- **★歧义不猜：最多给 10 个最近候选，让调用方去要更长的前缀**：解析失败返回的是有界候选集，不是"最像的那个"。判据：**自动纠错在会话维度上的代价是"你读/写进了别人的会话"**，所以宁可让用户多打几个字符。
- **★凭据按 origin 绑定，且"同机不同协议"不共享**：URL 或 gateway shorthand 权威地选定一个归一化 origin，OpenClaw 绝不复用另一 origin 的配置凭据或设备 token；免密续接只在显式 WS URL 与 profile 的 mode/URL **逐字节一致**时才复用（本地/public origin 仅本地模式可用，远端仅 `gateway.remote.url` 可用），不搜其他 profile，host/port/path 任一不符就退回显式凭据。公共 origin 不继承本地 listener 的 TLS pin，要单独 `--tls-fingerprint`。判据：**"同一台机器"不是信任边界，"同一 origin"才是**。
- **★隧道与 query 是两个静默失效点**：走 SSH 隧道的只读检查会抑制已存设备凭据——回环传输识别不出远端 origin，显式凭据仍可用；带 query 的 Gateway URL 产不出免密命令，因为认证与设备 scope 不认 query，且控制台不会替你剥掉它。判据：**"能连上"和"用的是哪套身份"是两件事**，隧道/反代场景必须显式声明身份来源。
- **★限流不要当成凭据坏了**：失败分类是"结构化优先、文本兜底"，`rate-limited` 表示失败次数过多触发临时锁定，正确动作是等锁定过期，**不要旋转凭据**；`scope-mismatch` 是 token 有效但缺 scope，走 scope 升级而不是换 token；`auth-rejected` 才考虑轮换。
- **判重**：`session-context-audit` §417 已管"交接载荷里没有凭据"这一条，本条只取其增量——短 ID 权威／slug 装饰、歧义给有界候选、凭据按 origin 隔离、隧道与 query 两处静默失效、限流≠凭据失效。全库 `shortId` 0 · `byte-for-byte` 0 · `rate-limited` 0。
- **提升层**：工具（续接链接与短链设计）／工作流（多客户端接同一会话的凭据边界）／可复用 Skill（会话交接检查单）。触发词：credential-free handoff、short ID authoritative、slug decorative、ambiguous prefix returns candidates、tokens do not cross origins、loopback suppresses device auth、query-routed URL、rate-limited not rotate。

## r1524B-2 · 读到不可信内容就在会话上打持久污点标记：跨回合、跨重启、跨分叉都保留，被污染线程连"装连接器"都先拦住（来源：同上《从第一性原理构建 Personal Agent》`https://www.waytoagi.com/kb/ai-agents/personal-agent-first-principles`，2026-12-22 r1524B 实拉；逐串命中 `来自邮件和网页的不可信文本在每次调用时都会被包进一个全新的 64 位随机标签，正文中任何匹配的标签相似物都会被重写，因为静态标签一旦邮件里包含闭合标签就会失效` / `读取任何外部来源还会在 SQLite 中给对话设置一个污点标记，该标记会在后续回合、重启和分叉后依然存在，因为第 2 回合读过的页面到第 6 回合仍在上下文中` / `一旦某个线程被污染，安装连接器、监视器或技能的工具就会在创建任何审批卡片之前被阻止` / `保存记忆等持久写入会经过一个单独的、无历史检查，任何错误都会失败关闭为一张受污染的审批卡片` / `系统提示词适合表达语气和偏好，所以实际的限制现在都放在 SQLite 或运行时代码里` / `因为一旦你点了卡片上的"批准"，运行时就会把 approved 传为 true，所以返回 requiresApproval true 会把一次本地文件读取变成我可能不小心确认的普通审批提示`；全库 `污点` 0，与 §r1523C-2 及 `si-safety-governance` 的"输入过滤"不同轴：那类管"内容本身"，本条管"这条会话此后还能做什么"）

- **★围栏必须每次随机化**：不可信文本每次调用都包进**全新的 64 位随机标签**，并把正文里相似标签重写掉——静态标签只要邮件正文里出现同款闭合串就失效。
- **★污点要落库、不能只在上下文里说**：读过外部来源 → 在 SQLite 给**该会话**打标记，后续回合、重启、分叉都保留（因为第 2 轮读的页面到第 6 轮仍在窗口里）。→ 判据：污点只存在提示词里 = 一次压缩或重启就洗白。
- **★污染的后果是"降权"，不是"提醒"**：装连接器/监视器/技能这类动作**在创建审批卡之前就被拦**；持久写入走另一条**不看历史**的检查，任何异常都 fail-closed 成需要审批的卡片。
- **★"禁止"必须写成 `requiresApproval=false`**：把本该无条件阻止的本地文件 URL 交给审批流程，用户点一次"批准"就放行了——因为批准本身会把 `approved` 传成 `true`。→ 判据：高危动作要么 hard-block，要么明确审批；别让它落进"可批准"的通道。
- **★语气归提示词，限制归代码**：系统提示词写风格偏好；真正的边界放在 SQLite 与运行时代码（提示词在 9 万 token、夹着乱 HTML 时就不管用了）。
- **★提升层**：工具（污点与围栏机制）／工作流（降权路径）。触发词：污点标记、taint、64 位随机围栏、fail-closed、hard-block vs 审批、限制写进代码。

## r1533C-3 · 凭据只以"引用"存在且沙箱只见令牌：后端不可用直接失败不回落明文，轮换按"代"过渡，迁移失败保留源 · 来源：GitHub `NVIDIA/NOCA`·`docs/credential-storage.md`（SHA `7302ba9ac47a70e9c298709c41165770ad3ba0c9`），2026-12-22 r1533C 经 GitHub MCP 实拉；逐串命中 `Locked, unavailable, denied, or unsupported backends fail without an unlock prompt or plaintext fallback` / `References contain no secret or resource name` / `A native sandbox receives only its service token, without the host reference, backend configuration, OAuth keys, or vault command` / `Linux service verifiers admit both generations during transition` / `Failure retains the source until verified replacement` / `references_detected` does not prove runtime or remote migration

- **★引用不是密钥的别名，而是位置指针**：形如 `ncu1:<namespace>:<family>:<resource hash>:<generation>`，**不含密钥、也不含资源名**；元数据、列表、健康检查、日志与错误一律不出现密钥值，只有显式 `--raw` 才揭示。
- **★后端不可用就失败，绝不回落**：锁定/不可用/被拒绝/不支持时**直接报错**，**不弹解锁、不回退明文**；宿主**从不代用户调用解锁或提示**。判据：任何"读不到就退回环境变量/明文文件"的降级都是漏洞。
- **★沙箱只拿服务令牌**：沙箱内**没有宿主引用、后端配置、OAuth 密钥或 vault 命令**；解除链接即删令牌文件与配置；老 agent/不支持的运行时**直接要求升级**而不是宽松放行。
- **★轮换按"代"过渡，不是一刀切**：新代生成 → 客户端更新 → **过渡期新旧两代都被接受** → 用活跃令牌过一遍 TLS 校验后再 `--clients-updated` 退役旧代；**先停旧的会把还没更新的客户端锁在门外**。
- **★迁移顺序固定**：不可变目标 + **非密钥**暂存引用 → 回读比对 → 加密恢复副本 + 迁移日志 → **原子改写引用** → 验证解析器 → 删旧源；**失败保留源直到替换被验证**，中断的确认留下可恢复的 `staging`。
- **★三条不许自欺的边界**：①运行中的进程可能把已解析凭据留在内存，**锁库不等于撤回内存**；②删掉旧明文文件**不保证物理擦除**；③`references_detected` **只证明本地有引用，不证明运行时或远端已迁移**。
- **提升层**：工具（凭据引用与代际轮换）／工作流（迁移与回滚顺序）／可复用 Skill（凭据落位验收清单）。触发词：credential reference、ncu1、代际轮换、沙箱令牌、迁移保留源、staging。

## r1539B-3 · "无痕"只关掉"进会话记录"这一条路，工具落盘、provider、运行者视角、诊断库都还在（来源：docs.openclaw.ai `concepts/session.md`（13,871 B，2026-12-22 r1539B 实拉）；逐串命中 `The session lives only in memory. It ends after 24 hours or when the Gateway restarts, whichever comes first. Activity does not extend it` / `On the Codex runtime, the Codex app-server still writes each message you submit to its own diagnostic log database (\`logs_2.sqlite\` ...), including messages in incognito threads. Codex offers no setting that turns this log off` / `The agent's tools work as usual. A tool that writes a file, or a request to save something, still leaves data behind` / `Your model provider still processes your messages` / `The person who runs the Gateway can still see live sessions` / `Message content stays out of ordinary logs. OpenClaw still records audit metadata without content` / `Agent session tools and transcript search never show incognito threads. The automatic memory flush does not run for them` / `Incognito sessions are never searchable`）

- **★无痕保证的只有三件**：不落会话库、不进检索/会话工具、不触发自动记忆沉淀（flush）；它**不保证**"没留下痕迹"。→ 判据：把"开无痕"当成"这条消息不会被任何地方记住"就是误用。
- **★四个它关不掉的出口要逐条说清**：① 工具照常工作——写文件、存草稿、发消息都真的发生了；② 模型 provider 照常处理消息（云端仍可见）；③ 运行网关的人仍能看到**正在进行的**会话；④ 仍会写审计元数据（时间、谁、哪个会话），只是不含正文。
- **★换运行时，无痕可能直接失效**：Codex runtime 的 app-server 会把提交的每条消息写进自己的诊断库 `logs_2.sqlite`（含无痕会话），**没有开关能关**。→ 判据：要求"绝不落盘"时唯一可行做法是换回主运行时；换来换去前先查"这个运行时自己的日志写哪"。
- **★无痕会话 24 小时或网关重启即结束，且活动不能续期**：结束时进行中的工作直接停、不归档。→ 判据：长任务别放在无痕里跑，重启一次就全丢。
- **★"无痕"也要配"别写到盘上"的纪律**：真正敏感的内容要么不交给 agent（连读都别给），要么明确指定"只读不写、不落文件、不发消息"。→ 判据：先划动作边界，再谈会话级隐身；隐身挡不住工具副作用。
- **判重**：`system/si-safety` 只说"无痕会话不参与跨 agent 检索"（检索域一角），本条讲**隐私边界与四个未关闭出口**，重叠约 20%；全库 `logs_2.sqlite` 0 命中、`无痕` 0 命中。
- **提升层**：模型无关的安全边界认知（工作流）/ 可复用 Skill（隐私开关验收清单）。触发词：incognito、logs_2.sqlite、24 hours、activity does not extend、tools still write、provider still processes、gateway operator sees live sessions、audit metadata without content。

## r1543B-2 · 把会话放到别人机器上跑，凭据一律不外发：临时 HOME、带凭据的 HTTP 被拦、Allow always 有到期条件（来源：docs.openclaw.ai `plugins/codex-harness/placement`，5,355 B，2026-12-23 实拉）
- **★"整会话远程"与"单命令远程"是两件事**：`remote-exec` 放置**把整个会话搬到别的机器**，与 `node_exec`、`tools.exec.host: "node"`（只跑一条命令）不同；批准放置等于**把该节点 OS 账号能碰的文件与进程全交出去**，workspace 只是工作目录**不是沙箱**，要隔离就让节点跑在独立低权限账号下。
- **★凭据面明确为零**：设备**拿不到** provider、cloud、GitHub 凭据，Codex 在那里用**临时 `HOME` 与 `CODEX_HOME`**；**带 authorization/cookie/API key 的 HTTP 请求在网关侧被拦**，这类请求必须在网关机器上跑；消息体积上限 **64 MiB**。
- **★"永远允许"其实有到期条件**：`Allow always` 只覆盖**同一会话、同一节点、同一工作区**，且**30 天、网关重启、移动会话、重新配对、改环境**任一发生即失效，而且**不是每次都给这个选项**。
- **★Full access 不是绕过审批**：只有当**节点自身的 `tools.exec` 策略与 exec 审批也允许 full access** 时才跳过提示；**本地 deny 永远优先**，本地 ask 或 allowlist 必须有人确认；网关与节点要同时支持该检查。
- **★失败不回退、断连即终止**：连接丢失或回合取消会**结束远端进程**，要重新开始新回合；云端失败**绝不回退到网关或 SSH**；`/btw` 在该模式下不可用。
- **判重**：`remote-exec` 与单命令的区分、临时 HOME/CODEX_HOME、Allow always 到期五条件、Full access 双重允许全库 0 命中；与既有"workspace=cwd 非沙箱"结论互补——那条讲**边界性质**，本条讲**跨机放置时凭据与审批能撑多久**。**提升层**：工具（放置与审批）／工作流（跨机执行时的凭据纪律）／可复用 Skill（远程放置前检查清单）。

## r1544A-1 · 云派发的权限是四档梯度，"只读就绪"不等于"有权分配与拆除"（来源：docs.openclaw.ai `gateway/cloud-workers/troubleshooting`，17,086 B，2026-12-23 实拉）
- **★四档梯度，别按"能看见"推"能动手"**：发现 profile 只需 `operator.read`；派发/迁移到合格配对设备、迁回网关、回收 = `operator.write`；**派发到具名云 profile = `operator.write` + 管理员权限，或角色里给会话已验证创建者 `workerProfiles` 授权**；setup、迁到 profile、无目标的项目 profile 查找、profile 配置、基础设施配对、Connect machine、原生环境生命周期、直接 `execNode`、隐身会话、任意 host/node 路径 = **`operator.admin`**。
- **★"doctor 过了"证明的是只读就绪，不证明有权分配或拆除**：provider 授权在 doctor 通过后仍可能失败，要看被拒的**具体动作**与 provider 要求；`directLeases: deny` 会挡掉不在 `directLeaseAllow` 里的 provider。
- **★排障前置两条只读检查**：`environments.list` 看环境错误、`sessions.describe` 看失败放置的 `recoveryError` 与 `terminalReason`；**不要改状态数据库绕过 recovery 阻断，也不要绕过证书或校验和验证**。
- **★超时语义**：`openclaw gateway call` 默认 10 秒，客户端超时**不代表派发失败**（服务端继续），相同请求再发一次会 join 同一个派发——所以先查再重派，不要连点。
- **★环境记录损坏的正确顺序**：停网关 → 去 provider 控制台确认机器是否还在 → 修正记录 → 重启；**机器可能还存在时绝不删那条记录行**；派发失败后 provider 清理在后台继续，日志出现 `cleanup will retry` 说明清理失败，要先对账该租约。
- **判重**：`workerProfiles`、`terminalReason` 全库 0 命中；与 r1543B-2（放置即交出账号）分工：那条讲**放上去之后能碰什么**，本条讲**谁有权把会话放上去、失败后怎么收**。**提升层**：工作流（权限与排障顺序）／工具（describe/list 两个只读入口）／可复用 Skill（"看到了≠能做"的权限自检）。

## r1544C-2 · 把修复交给外部编码 agent 时，它会用"你的账号 + 你自己的权限"且不被限制（来源：docs.openclaw.ai `cli/triage`，6,595 B，2026-12-23 实拉）
- **★交互终端里 `openclaw triage` 会不问自启**：它探测并**直接启动第一个找到的编码 agent**；加了 `--json`、`--non-interactive` 或**没有终端**时，只保存诊断并打印命令，让你自己决定。想在脚本里用它，必须显式带这两个参数之一。
- **★权限不是被收紧的，是被继承的**：该 agent **用你自己的账号、你自己那套权限设置运行**，并被要求"无需再确认地修好安装"，**triage 不限制它能做什么**。等同于把一次无审批的修复权交给第三方 agent——只在你能接受该账号全部能力时使用。
- **★探测顺序与降级**：Codex(`codex`) → Claude Code(`claude`) → Pi → OpenCode → Muse → Grok → Cursor(`cursor-agent`)；用 `--agent` 指定；**Claude Code 会在支持时以 safe mode 启动**（不带自定义 hooks、插件、skills、MCP server 或项目指令）——这也是"干净复现"的借用手法。
- **★`--run` 是与外部 agent 互斥的第二条路**：用 OpenClaw 自己的模型跑一轮修复，**不能与 `--json`／`--non-interactive`／`--agent` 同时用**。
- **★另外两个开关**：`--no-export` 跳过诊断归档；`--update-result <file>` 把"更新失败"留下的失败文件一并纳入诊断。
- **判重**：`triage` 在技能库仅有纪律条文提及、无本条语义；与 `credential-scoping` 既有条目分工：那批讲**给谁开什么权限**，本条讲**把权限原样转交给外部 agent 的后果**。**提升层**：工具（triage 三模式）／工作流（诊断交接）／可复用 Skill（"委派前先看它会用谁的权限"）。

## r1545A-3 · 移动会话要带乐观并发令牌：三元组、原值重试、离线设备弃源

来源：docs.openclaw.ai `gateway/cloud-workers/session-lifecycle.md`（15,573 B，2026-12-23 r1545A 实拉）。

- **权限两档**（补齐派发四档的移动面）：移到网关或合格的配对设备 = `operator.write`；移到已配置的云 profile = `operator.admin`。
- **`sessions.move` 必须带 `expected`**：从 `sessions.describe` 读 `generation`、`environmentId`、`activeOwnerEpoch`，原样放进 `expected`；**任何一项过期，调用直接被拒**。成功终态：网关侧为 `local`，worker 侧为 `active`。
- **重试只能用原值**：失败后按 `placementMove.retry` 里给的 `expected`、`target` 重发（可带 `abandonSource`），**不许换成"更新后的值"或另一个 target**；若重试被拒，先重读 placement，可能恢复已经完成。
- **弃掉离线设备**：Gateway 目标加 `"abandonSource": true` 才能继续；这会丢掉设备上未保存的工作，且**不证明那台设备已停止工作**。
- **移动会打断当前回合**且不重放，移完要重发；换 OS 或机器规格等于换机器；移动中网关重启就重选 `Move session…`；源设备断连则先重连并升级，再 `Retry move`——**移动失败不等于云端机器已释放**。
- **retained-disk 只能靠 Move to Gateway 退役**：Stop、archive、delete 与其它移动目标一律被拒；移动前必须先 commit 或 unstage 已 stage 的改动，否则移动失败。
- **判据**：把"移动"写成带前置读值的三段式（读 describe → 带 expected → 按 retry 原值重发），不要盲调。
- **提升层**：工具（`sessions.move` 契约）/ 工作流（移动与重试时序）/ 可复用 Skill（"乐观并发 + 原值重试"模板）。

## r1547A-2 · 别人插话进你的回合，用的是你的权限（来源：docs.openclaw.ai `concepts/queue-steering`，10,966 字符，2026-12-23 r1547A 实拉；逐串命中 `A steered message runs with the permissions of the person who started the turn` / `If Bob steers Alice's turn, he can influence actions that Alice may take and he may not` / `allowCollaborativeSteering` / `defaults to true` / `collaborativeSteeringFallback: "reject"` / `Matching display names or a shared token do not prove that two senders are the same person` / `It does not change the running turn's permissions, tools, model, approval destination` / `A request in plain language to stop is not a stop`）

- **★协作 steer = 权限借用**：同一会话里别人可以把消息插进**正在跑的回合**，而这条消息**按回合发起者的权限执行**——Bob 能借 Alice 的身份做 Alice 能做、Bob 不能做的事。`allowCollaborativeSteering` **默认 true**，多人共用一个会话时这是默认敞开的。
- **★关掉之后的三种落法要写清**：别人的消息→安静排队成自己的回合（带自己的身份与权限）；再配 `collaborativeSteeringFallback: "reject"`→直接拒收、要求用 followup 重发；Discord 服务器频道/线程里别人的消息**无论如何都另起回合**。
- **★身份别靠猜**：显示名相同、共享 token 都不等于同一个人；共享口令场景下要双方都具备管理身份才算同一主体。
- **★steer 改不动的东西**：不改变运行中回合的权限、工具、模型、审批去向与个人上下文；也不能替别人回答或取消一个待答问题。
- **★"说停"不是停**：自然语言说停止不算停止，必须走显式停止命令；steer 也不会中断已跑起来的工具。
- **★"已发送"不等于"已读"**：消息出现在界面或被确认，不代表模型已经读到；取消一条还在等待的 steer 要按那条消息自己的 runId，且重发必须换新 ID。
- **提升层**：工作流（多人会话的权限边界）／可复用 Skill（"共享会话=共享权限"检查项）。

## r1549C-3 · 同为"秘密"，两套系统的保证不一样：一套承诺不进上下文，另一套明说会留在 transcript（来源：docs.openclaw.ai `plugins/onepassword`，12,118 B，2026-12-23 r1549C 一手实拉；逐串命中 `A successful` get `value reaches the model and stays in tool results and saved transcripts without masking` / `Agents can list and read only the slugs you register, never a whole vault` / `Each slug has an` auto `,` approve `, or` deny `policy` / `Every access attempt is recorded, including the reason the agent gave`；对照本技能 r1509C-1 的 `The value never appears in the chat, the session transcript, the tool result, or the model's context`）

- **★两句"密钥不进上下文"不是同一件事**：secrets store 承诺值**不进** chat / transcript / tool result / model context（agent 只拿 SecretRef）；1Password 插件的 `get` **会把值交给模型**，并明说 `stays in tool results and saved transcripts without masking`。→ 判据：引用"我们的密钥不进上下文"时必须点名**哪套系统**，混用就是把弱保证当强保证。
- **★1Password 侧的护栏靠"范围 + 策略 + 审计"**：agent 只能列/读你注册的 slug，永远拿不到整库；每个 slug 有 `auto` / `approve` / `deny`；每次访问都记录（含 agent 给的理由，理由别写敏感信息），审计里不落密文与 token。
- **★取到值之后的残余面要自己管**：值进了模型，后续工具调用与回复都可能带上它 → 分享 transcript 前人工过一遍，别默认它会自动打码。
- **提升层**：工作流（按"会不会进模型"选哪套取秘密）／工具（slug 与三态策略）／可复用 Skill（取秘密前先问：这会进模型吗）。触发词：`onepassword` slug、auto/approve/deny、without masking、SecretRef 对比。

## r1566C-3 · 远端接入的密钥状态机与"不可逆升级"：四种状态各自对应一种修法，v1→v2 是单向门（来源：docs.openclaw.ai `cli/id` 252,180 B HTML / 8,612 字正文，2026-12-23 r1566C 一手实拉；逐串命中 `keys_missing` / `key_mismatch` / `binding_superseded` / `needs_link_code` / `Local access keeps working in all these cases` / `If another copy of this claw is serving remote access, stop the Gateway on the old computer` / `Do not unlink a v1 claw: that retires its name permanently` / `Every remote device must sign in and be approved again, and nodes must be paired again` / `You cannot go back to v1 after the switch` / `Compare the address and kit ID with the downloaded file name` / `Confirm within two minutes` / `Review paused automations before you turn them back on`）

- **★密钥异常是"状态"不是"错误"：四种状态各配一种处置，且本地访问全程不受影响。**`keys_missing`（密钥文件没了）与 `key_mismatch`（密钥不是你设备信任的那对）→ **按目录恢复原密钥，或整体换新密钥**；`binding_superseded`（发现目录里有更新的密钥，说明你恢复了旧备份、或别人用了恢复包）→ **同样换新密钥**，不能把旧密钥硬塞回去；`needs_link_code` → 新密钥待发布，`publish --code <link-code>`。而**这四种状态下本地访问都照常可用**。→ 判据：**"远端连不上"不等于"整个网关坏了"**；先把状态读出来，别一上来就重装——重装会同时抹掉"到底是哪一种"的证据。
- **★接管前必须先停旧实例：**若另一份拷贝还在提供远端访问，**先在旧机器上停掉网关**，新拷贝 5 分钟内接管。→ 判据：**同一身份两个实例同时在线 = 未定义行为**，"等它自己超时"不是处置。
- **★升级是单向门：先备份名字，再换身份。**v1→v2 在控制台做；**不要在 v1 上"解绑"——解绑会永久退役这个名字**；切换后**地址与本地访问不变**，但**每台远端设备都必须重新登录并被批准、节点必须重新配对、成员角色保留、拿到新恢复包**，且**切过去就回不到 v1**。→ 判据：**凡"换身份/换密钥体系"的操作，先问"能不能退回去"，不能退就按"一次性切换"准备清单**（设备重批、节点重配、恢复包落盘）。
- **★切换过程本身要防"换错对象"：**确认**新恢复包文件名里的地址与 kit ID 与实际一致**，不一致就取消；**2 分钟内确认**，超时用"重新登录"并保住已存恢复包；**逐台设备打开地址后被批准时要先比对代码**；切换后**先复核被暂停的自动化再重新开启**。→ 判据：**换密钥类操作要自带"核对锚点"**（名字/指纹/ID 与实际值逐字比对）和**明确的超时窗口**——这两样是防"批错设备、换错对象"的唯一手段。
- **提升层**：工具（状态机诊断与 `publish --code`）／工作流（单向升级清单、逐台核对）／可复用 Skill（"密钥异常先读状态、不可逆操作先列清单"）。
- **判重**：全库 `binding_superseded` 0 · `retires its name` 0 · `link code` 0；与 §r1549C-3（秘密读取的两套保证）分工：那条管**秘密被读时的落点**，本条管**身份密钥坏了/换了怎么处置**，重叠 <15%。

## §r1574A-2 · 同一状态目录只许一个所有者：`--local` 与常驻服务争用即报错退出，不许"并行共写"（来源：docs.openclaw.ai `releases/2026.11.8` 正文 7,687 词，2026-12-24 r1574A 一手实拉。逐串命中 `exits with an error while a Gateway owns the same state directory` / `stop the Gateway through its service owner and wait for it to release the state directory` / `concurrent local runs sharing a state directory now fail` / `leave the running Gateway using stale credentials`）

（全文见 `references/knowledge-base.md` §r1574A-2，本行仅留路由）
- 要点：**两个进程共写同一 state dir 会刷新共享 OAuth 凭据**，让常驻进程拿着过期凭据继续跑——所以更新脚本要**去掉本地模式改用常驻通道**；确需本地执行先**按服务归属停掉常驻进程并等它释放目录**；没有常驻进程时默认仍走本地。判据：先问"谁拥有 state dir"，再决定在不在进程内跑。提升层：工具／工作流。

## §r1575C-3 · 凭据轮换 ≠ 换账号：缓存失效按身份判、不按凭据值判（全文见 `references/knowledge-base.md` §r1575C-3，本行仅留路由）

- 要点（来源：docs.openclaw.ai `releases/2026.11.12`，4,413 词，2026-12-24 r1575C 一手实拉；逐串命中 `Real credential changes still trigger a single model-list refresh, while same-account OAuth token rotations keep the learned catalog`）：真凭据变更（换 key / 换账号）才触发**一次**模型目录刷新；同账号的 OAuth token 轮换**保留已学目录**——因为身份没变。判据：缓存失效的键是**账号身份**，不是凭据字符串；用凭据值当键会让每次 token 轮换都变成一次冷启动，且刷新风暴里的"一次"也会变成多次。**提升层：工具（缓存键设计）／工作流（凭据变更后的刷新策略）**。

## §r1577B-4 · 重置设置会连凭据与设备令牌一起清掉：排障先从"补那个缺失的"开始（全文见 `references/knowledge-base.md` §r1577B-4，本行仅留路由）

- 要点（来源：docs.openclaw.ai `releases/2026.12.15`，1,231,235 B / 33,919 词，2026-12-24 r1577B 一手实拉；逐串命中 `Replacing setup clears saved setup credentials and device tokens and may require device approval again` / `check for a missing Gateway token before replacing an invalid setup code`）：换 setup code 不是"重连一下"，它会**清掉已保存的 setup 凭据与设备 token，并可能要求重新审批设备**。判据——**① 先判定缺失项**（例如只是缺 gateway token、或只是码过期），**② 再做最小修复**，只有确认凭据本身失效才重置；**③ 重置后要预期"设备要重新审批"这一步**，别当成故障。**提升层：工具（凭据生命周期）／可复用 Skill（排障顺序模板）**。

## r1578C-4 · 凭证跟着「它被授权的那一个目标」走：换仓库/换域要显式另给，不得复用

- 要点（来源：同上；逐串命中 `Keeps saved ClawHub credentials on your configured registry` / `To verify or update a skill from another private registry, select that registry or supply credentials for it`）：保存的凭据绑定的是**当时那个目标**（某 registry / 某站点 / 某账号域），不是"我这个人的身份"。判据——**① 凭据查找的键是（目标 + 账号），不是只有账号**；换了目标就查不到，而不是"沿用上一次的成功凭据"；**② 换目标是显式动作**：先选目标、再给该目标的凭据，UI/CLI 都要让人看见"现在用的是哪个目标"；**③ 不得静默回落到默认目标**——那会把 A 域的密钥发给 B 域（内网 registry 场景直接是凭据外泄）；**④ 迁移/搬家后要重设目标地址**（配置里的 publicUrl 之类会指回旧机器）。反例：私仓 A 失败后自动用公仓凭据重试。**提升层：工具（凭据作用域键）／可复用 Skill（凭据-目标绑定检查项）**。触发词：换仓库、换 registry、凭据复用、目标域、密钥外泄。

## r1580B-3 撤销设备须连带吊销其未消费的一次性令牌
- 要点（来源：https://docs.openclaw.ai/releases/2026.12.11（56,392 B / 4,700 词）；逐串命中 `Revokes outstanding setup tokens tied to a paired device`）：移除已配对设备时，如果只删设备记录，**与它关联、尚未消费的 setup token 仍然有效**，中断的配对流程可以拿它重新配对。→ 判据：撤销一个主体时，必须扫它派生出的所有短期凭据（一次性 token、邀请码、未完成流程的句柄）并一起作废；撤销验收看“旧令牌再用一次是否被拒”，不是看设备列表里少了一行。**提升层**：工具（撤销覆盖面）／工作流（撤销验收用例）。触发词：pairing、setup token、revoke、paired device、中断配对。

## r1581A-1 · 换 token 后旧设备令牌被当成“猜密码”，自己的自动重连把客户端锁死（来源：docs.openclaw.ai `releases/2026.12.8`，50,218 B / 4,503 词，2026-12-24 r1581A 一手实拉；逐串命中 `stale browser device tokens after a Gateway token or password change being counted as password guesses and locking out non-loopback clients` / `now pause automatic reconnects, clear the retired credential, and prompt you to pair again`）

- **★认证失败要按原因分桶，不能一律计入“猜密码”**：Gateway token/密码换掉后，浏览器里那个**已退役的设备令牌**还会自动重连；每次握手失败都被记进“认证失败”限流桶（60 秒 10 次锁 5 分钟），于是**自家客户端把自家非回环客户端锁在门外**。
- 正确处置是三件事一起做：**① 检测到“凭据已退役/需重配对”就不要计入猜测桶**；**② 立刻暂停自动重连**（否则锁定会被自己不断刷新）；**③ 清掉退役凭据并提示重新配对**，而不是拿旧令牌反复试。
- 判据：看到“某客户端突然被锁”时，先问**是谁在失败**——同一 IP+同一凭据作用域高频失败，可能是轮换后的旧凭据在自我攻击。反例：只调大阈值（把 10 次放宽到 100 次），等于给猜测攻击也一起放宽。
- **提升层：工具（失败计数分桶与客户端退避）／工作流（凭据轮换后的客户端行为清单）**。触发词：凭据轮换、设备令牌、锁定、失败计数、自动重连、PAIRING_REQUIRED。

## r1581A-2· 解析报错本身就是泄密通道：畸形配置的诊断里带着原始密钥（来源：同上，逐串命中 `Keeps raw credential values from malformed JSON file SecretRef providers out of ` / `replacing parser diagnostics with a provider-specific error` / `Existing logs are not scrubbed`）

- **★报错文案要按“输出面”设计，不是按“好排查”设计**：JSON 写坏的 SecretRef provider，其**解析器诊断会把原文片段带进 `secrets audit` 的 findings、JSON 输出与 CLI 日志**——一个“帮你查配置”的功能把密钥抄进了三处。
- 修法是把**解析器诊断换成 provider 级错误**（只说“哪个 provider、哪类错”），不回显值、不回显片段。判据：凭据类组件的所有错误路径都要过一遍“这条消息会不会被贴进 issue/日志/截图”。
- **★修复不追溯**：`Existing logs are not scrubbed`——代码改好只管新事件，**已经写进历史日志的密钥仍然在**。→ 上线这类修复时默认“已经漏过”，评估要不要轮换，而不是只发版。反例：以为打了补丁就安全，把旧日志继续归档外发。
- **提升层：工具（错误消息分级）／可复用 Skill（凭据组件的输出面检查表）**。触发词：secrets audit、SecretRef、畸形配置、日志泄露、脱敏边界、历史日志。

## r1581B-5 · 限流是“能力级”的：只有聊天模型撞限额时，转录仍走首选账号，不得把录音发去备用账号（来源：docs.openclaw.ai `releases/2026.12.14`，38,366 B / 3,227 词，2026-12-24 r1581B 一手实拉；逐串命中 `Keeps OpenAI transcription on your preferred account when only a chat model hits its rate limit, instead of sending the recording to a backup account`）

- **★限额的粒度是“模型/能力”，不是“账号”**：某个聊天模型撞了速率限制，不代表同一账号下的转录能力也不可用。把整个账号降级到备用账号，等于**为了绕开一个限额，把用户的录音发给了另一个账户**。
- 判据：**降级前先问“到底是哪一项能力被限”**；只对命中的那项换路，其余保持首选账号不动。
- 更严的一条：**换账号是数据外发动作**，不是纯路由动作——涉及录音、附件、私有文本的能力，换账号必须由人显式同意，不能因为限流自动发生。
- 反例：`on 429 → use backup account for everything`；正解：`on 429(model=chat) → retry/continue chat only`，转录路径不变。
- **提升层：工具（限流作用域）／工作流（降级顺序：同账号换模型 → 等 → 人确认换账号）**。触发词：限流、429、限额、备用账号、转录、数据外发、降级范围。


## r1582B-3 · 撤销设备≠结束成员资格；无发送者的事件不得继承前成员权限（来源：docs.openclaw.ai/releases/2026.12.19.md（130,102 B / 12,087 词，2026-12-24 r1582B 一手实拉）；逐串命中 `Stops events without a sender from using a former member’s permissions in older sessions when OpenClaw ID was their only way to sign in` / `Removing a device alone does not end membership` / `A separate sign-in can still grant access under its own permissions` / [#230130]）

- **★撤销的粒度是三层，不是一件事**：**设备**（登录入口）／**会话**（历史上下文）／**成员资格**（是否还在这个空间里）。原文：**移除一台设备本身不结束成员资格**，另一次登录仍按它自己的权限给访问。→ 判据：用户说“把他踢掉”时，先问踢的是哪一层；只删设备 = 只关了一扇门。
- **★“无发送者”的事件必须按最小权限处理**：老会话里存在**没有 sender** 的事件（系统事件、迁移事件、历史注入）。它们**不得沿用前成员的权限**——原文修的就是“无 sender 事件借用前成员权限”。→ 判据：**授权主体缺失 ⇒ 不继承任何人的权限**，不是“沿用上下文里的人”。
- **★默认动作是拒绝而不是回退**：身份解析不出来时，宁可不给访问（原文：受影响设备在读到新配对记录前**显示为不可用**），也不要拿旧缓存顶上。
- **★与 r1387B-1 的增量（重叠约 45%）**：那条管“成员资格按请求判定、离开即失效”——是**实时判定**；本条补**撤销粒度的分层**（设备/会话/成员资格互不等价）与**授权主体缺失时的归属**（sender-less 事件不继承）。
- **提升层**：工作流（撤销三层）／工具（sender-less 的授权判定）／可复用 Skill（撤权检查表）。触发词：移除设备、成员资格、sign-out、sender-less、老会话、继承权限。

## r1583B-1 · 凭据绑 registry 域：跨域验证/更新必须显式切域并出示该域凭据

（来源：docs.openclaw.ai/releases/2026.12.11（Skills 段，ClawHub 凭据与私有 registry 条，56,392 B / 4,700 词，2026-12-24 r1583B 实拉）；逐串命中 `saved ClawHub credentials`／`another private registry`）

- **实证**：保存的 ClawHub 凭据此前会被带去打另一个私有 registry；修法是**凭据留在配置的那个 registry 上**，验证或更新别的私有 registry 必须**先选中该 registry，或提供该域的凭据**。
- **★判据**：凭据是**域（registry/租户/环境）绑定**的，不是“登录态”绑定的。跨域操作只有两条合法路径：显式切换域，或出示该域自己的凭据。**复用默认域凭据去打别的域＝把 token 送给第三方**。
- **★失败形态**：跨域时若静默沿用旧凭据，症状往往不是 401，而是对方 registry 收到你的 token（泄露）后**返回一个看似正常的 404/403**，你以为“权限不够”，实际已经泄露。
- **★落地三件**：①凭据按域存（key 里带 registry 标识，不能只有一个“当前 token”）；②跨域时 UI 强制选域（默认项不得是“当前登录的那个”）；③日志里记录“用了哪个域的凭据”，事后可审计。
- **★判据问法**：这个 token 发给哪些主机？如果答案是“看配置”，就已经越界了——必须能枚举出唯一域。
- **提升层**：工具（凭据作用域）／工作流（跨域操作流程）／可复用 Skill（凭据域检查项）。触发词：registry、私有源、token 复用、npmrc、pip.conf。

## r1583C-4 · 轮换父密钥不失效派生配对：撤销要按角色最小化，清空设备会连可信配对一起删

（来源：docs.openclaw.ai/releases/2026.12.15（Security · Gateway connections 段，轮换共享密钥后的配对复查条）；逐串命中 `after rotating a shared secret`／`independently paired CLI and node tokens remain valid`／`Clearing all devices`）

- **实证**：轮换共享密钥之后，**独立配对的 CLI 与 node token 仍然有效**；指引要求复查并撤销配对；**删除无法识别的设备，或只撤销受影响的那一个 node 角色**；**清空所有设备会连可信配对一起删掉**。
- **★判据**：**轮换 ≠ 失效**。轮换只换掉“由该密钥派生/校验的那条链”，独立配对出来的凭据走的是另一条信任根——把它当已失效，就是留了一扇没关的门。
- **★撤销要按角色最小化**：撤销的单位是**角色/设备**，不是“全部”。全清是核按钮：它会把**仍然可信**的配对一起删掉，造成“安全动作反而造成可用性事故”，下次只能重新配对。
- **★落地顺序**：①列出所有配对与角色 ②标出“依赖被轮换密钥”的那些 ③只撤这些 ④剩下的逐个复核 ⑤记录“为什么保留”。
- **★同一原则的推广**：换主密码/换 API key/换签名证书/换 SSH CA 之后，都必须问“哪些凭据是从它派生的、哪些是独立建立的”。
- **提升层**：工具（凭据谱系）／工作流（轮换后复查）／可复用 Skill（派生 vs 独立判定）。触发词：轮换、配对、revoke、token。

## r1586A-5 · 状态刷新只依赖本域凭据：跨域 await 会让"缺一个 key"表现成"登录转圈"（来源：openclaw releases 2026.12.14 §Models and Providers（PR #223724）；逐串命中 `Fixes provider sign-in and account status refreshes waiting for unrelated web search or fetch credentials` / `waiting for unrelated web search or fetch credentials`）

- 登录态/账号状态刷新只需要**本域凭据**；一旦它 await 了 web search、fetch 的 key，"搜索 key 没配"就会表现成"状态页一直转圈"。
- 规则：每个能力域**独立依赖、独立超时**；跨域只共享结果缓存，不共享 await 链。
- 判据：把无关域的 key 删掉，状态页应仍正常显示，由该域单独报"未配置"。
- 排障顺序：状态页卡住 → 先查它的依赖图有没有跨域边（谁在 await 别人），再看网络与凭据本身。
- 与 r1387B-3（轮换宽限窗）分工：那条管令牌时间语义，本条管依赖边界，重叠约 20%。
- **提升层**：工具（依赖图）／工作流（卡顿排障）。触发词：account status refresh、unrelated credentials、跨域 await、依赖最小化。

## r1587B-1 · 打码要覆盖机器可读通道：--json 里不再给完整 hook/push token（来源：openclaw releases 2026.12.11 §Security and Privacy；逐串命中 `Masks tokens in Gmail webhook setup summaries, so scripts reading --json no longer receive full hook or push tokens`）

- **只在给人看的摘要里打码，等于把凭据交给了最会自动扩散的读者**：摘要里显示 ***，脚本读的 `--json` 里仍是完整 hook token 或 push token，明文就会被落进日志/流水线工件。
- **规则**：所有输出通道（人类摘要／`--json`／日志／错误体）走同一份脱敏函数；"机器读的所以给全量"是例外，不是默认。
- **判据**：`--json` 输出 grep 不到明文；同一命令的人类输出与 `--json` 输出并排比，敏感字段同规则打码。
- **与输入面脱敏条分工**：r1395B-3 管平台变量输入面脱敏、输出面明文；本条管同一次输出的多通道打码一致性，重叠约 40%。
- **提升层**：工具（输出脱敏）／可复用 Skill（脱敏通道清单）。触发词：--json、setup summary、hook token、push token、打码通道。

## r1587C-3 · 定时监视用谁的身份读：CLI 创建的走 agent bot，渠道内发起的走本人账号（来源：openclaw releases 2026.12.19 §Automations and Scheduling；逐串命中 `Lets dashboard watches you create from a paired command-line client read Discord through the scheduled agent’s bot instead of your account` / `Watches requested from a channel or limited to conversation participants still use the owning account`）

- **同一件事用哪个身份去读，取决于从哪发起、面向谁**：从配对命令行建的 dashboard watch 用 scheduled agent 的 bot 身份读 Discord，而不是你的个人账号；从渠道里发出的、或限定参与者的 watch 仍用 owner 账号。
- **规则**：代理身份的选取写清触发入口（CLI/agent 自动建 vs 渠道内人工发起）与受众范围（限定参与者=用本人）；改身份前先问“这次读取代表谁”。
- **判据**：建两个 watch（CLI 建 vs 渠道内建），断言读 Discord 的身份分别为 bot 与 owner。
- **提升层**：工具（身份选取）／可复用 Skill（watch 身份检查）。触发词：dashboard watch、bot 身份、paired CLI、owning account、watch 用谁的身份。

## r1589A-3 · 凭据预检只查解析后实际会用到的备份（来源：openclaw releases 2026.12.20 §Models and Providers；逐串命中 `Checks credentials for the backup models your automatically selected agent actually uses` / `flagging an unused shared backup`）

- **事实**（#231097）：`openclaw models status --check` 在「隐式 agent 提供主模型」时，只检查自动选中 agent **实际会用到**的备份模型的凭据——既不会漏掉必需的登录，也不会把用不到的共享备份标成问题；共享设置的展示界面不变。
- **★判据：预检的检查集合 = 解析后实际会走的那条路径的集合**（与执行同源）。比执行集大 → 误报（用户被赶去修一条根本不会走的路）；比执行集小 → 漏报（到用时才炸）。别为了省事「全量都检一遍」。
- **提升层**：工具（凭据预检）／工作流（预检集合与执行同源）。触发词：backup models、credential check、unused shared backup、precheck scope。

## r1589A-6 · 未就绪≠未认证：列表没加载出来提示刷新，不弹登录（来源：openclaw releases 2026.12.20 §Models and Providers；逐串命中 `Fixes unnecessary sign-in prompts when you choose a native model in chat or the model picker just after a Gateway restart` / `If the model list cannot load, OpenClaw suggests refreshing it instead`）

- **事实**（#230928）：Gateway 刚重启后，在聊天或模型选择器里选 native model 不再弹多余的登录提示；若模型列表加载不了，改为提示「刷新一下」。
- **★判据：认证提示的触发条件只能是「确认凭据缺失/失效」**。「刚重启」「列表加载失败」「状态没就绪」都是暂态，应提示刷新或重试。把未就绪误报成未登录，会把用户赶去走一遍毫无用处的登录流程。
- **提升层**：工具（登录/认证提示的触发条件）／可复用 Skill（报错前先分暂态 vs 真失效）。触发词：sign-in prompt、model list cannot load、refresh、transient。

## r1589C-4 · 配对记录写入未确认时不沿用旧配对；等写进程停后再读一次（来源：openclaw releases 2026.12.19 §Security and Privacy+Other Bug Fixes；逐串命中 `Stops the Gateway from relying on outdated device pairings when it can’t confirm that a change was saved.` / `Affected devices can appear unavailable until OpenClaw reads fresh pairing records.` / `OpenClaw waits for the process to stop and checks the saved pairing again before allowing access.`）

- **事实**（#230198）：Gateway 没法确认配对变更已保存时，不再沿用旧设备配对——受影响设备会显示为不可用，直到读到新的配对记录。（#229689）配对变更保存中数据库进程停掉后，设备可以重连而无需重启 Gateway 或重新配对：OpenClaw 会**等该进程停下、再检查一次已保存的配对**才放行。
- **★判据：写未确认 → 不读旧值当准**（宁可报设备不可用）；恢复路径是「等写者退出 + 重读盘上记录」，不是「沿用内存里旧配对」或「重新配对」。
- **提升层**：工具（配对缓存一致性）／安全（设备身份边界）。触发词：outdated device pairings、can’t confirm that a change was saved、checks the saved pairing again。

## r1590B-1 · 点名了的认证 profile 缺失就报错：不得回落到 provider-wide key 换账号上传（来源：openclaw releases 2026.12.8 §Models and Providers；逐串命中 `Fixes audio transcription entries with an explicit authentication profile silently falling back to a different provider-wide API key.` / `Configured profiles now take precedence, and a missing named profile exits with an error instead of uploading under another account.`）

- **事实**（#214028）：显式指定了认证 profile 的音频转录条目，过去会静默回落到该 provider 的另一个 API key；现在已配置的 profile 优先；**点名了却找不到该 profile 时直接报错**，不再改用另一个账号上传。
- **★判据：显式选择 > 默认回退**——叫得出名字的 profile 就必须用它；找不到要报错，不能退到 provider-wide key（＝换了个账号把数据发出去）。
- **判重**：与 r1589A-3（预检只查实际用到的备份）、r1589B-2（精确名赢过别名）同族不同面：本条讲「点名的 profile 缺失时 fail-closed，而非回退通用 key」。触发词：explicit authentication profile、provider-wide API key、missing named profile exits with an error。

## r1592A-6 · 角色权限不足的提示叫人找管理员改角色，别叫人重新配对（来源：openclaw releases 2026.12.15 §Native Apps（PR #219029）；逐串命中 `your role limits access / ask an administrator to change it instead of pairing again`）

- **事实**（#219029）：Gateway 报告「你的角色限制了访问」时，iOS 设置页现在提示去找管理员改角色，而不是让你重新配对。
- **★判据：报错给的下一步动作必须对准真实根因**——角色权限不足和配对失效是两回事；引导重配只会白折腾一轮还复现同一错误。凭据/配对类报错要能区分「身份不对」与「身份对但授权不够」。
- **提升层**：工具（错误指引）／治理（权限边界）。触发词：role limits access、ask an administrator、instead of pairing again、角色权限不足。

## r1595B-3 · 撤销设备访问要连带作废其媒体链接与插件读 cookie；网络层登录不等于管理与文件权限（来源：openclaw releases 2026.12.12 §Security and Privacy（PR #216815）；逐串命中 `Revoking a device’s access also retires its saved media links and plugin read cookies / Tailscale or trusted-proxy sign-in alone no longer grants administration or file access`）

- **事实**（#216815）：**撤销设备的访问权时，它保存的媒体链接和插件读 cookie 也一并作废**；仅靠 Tailscale 或 trusted-proxy 登录不再授予管理或文件访问；登录策略变更或 Gateway 降级后需重新登录。
- **★判据：撤权要撤干净，网络身份 ≠ 应用授权**——① 撤销设备 = 撤销它派生出的全部凭据（媒体直链、插件读 cookie），不留「设备被踢、链接还能开」的后门；② 处在可信网络/代理后只算「进门」，不自动带来管理或文件权限；③ 策略变更后旧会话要重新登录。
- **提升层**：安全边界（撤权联动、授权分层）。触发词：Revoking a device’s access、retires its saved media links and plugin read cookies、Tailscale or trusted-proxy sign-in alone、no longer grants administration or file access。

## r1596C-2 · 密钥别放会话 worktree：worker 改 ignore 规则，能让先前被排除的文件下一轮进入派发范围（来源：openclaw releases 2026.12.18 §Security and Privacy（PR #224271）；逐串命中 `keep secrets outside the session worktree / Changes a worker makes to ignore rules can make previously excluded files eligible for the next dispatch, even if they stay private during the current one`）

- **事实**（#224271）：指南明确**密钥要放在会话 worktree 之外**——worker 对 ignore 规则的改动，会让**之前被排除的文件在下一次派发时变得可见/可用**，即使本轮它们仍是私有的。
- **★判据：隔离边界不能由被隔离者改**——① 靠 `.gitignore` 之类「规则文件」挡敏感文件，规则本身若可被工作进程改写，挡不住下一轮；② 真密钥放 worktree 外（环境变量/密钥库）；③ 每轮派发前按「当前规则」重算可见集，别默认沿用上一轮结论。
- **提升层**：安全边界（工作区隔离）/ 可复用 Skill（密钥放置）。触发词：keep secrets outside the session worktree、ignore rules、eligible for the next dispatch、stay private during the current one。

## r1597C-4 · 收回设备的最后一个批准角色时，立即吊销其配对凭据，不等自然过期（来源：openclaw releases 2026.12.16 §Security and Privacy（PR #226165）；逐串命中 `Removing a device’s last approved role now revokes its matching setup credentials immediately instead of leaving them valid until they expire.`）

- **事实**（#226165）：把某设备**最后一个已批准角色移除**时，会**立刻吊销与之匹配的配对/初始化凭据**，而不是让其**继续有效到自然过期**。
- **★判据：撤权与吊销同步**——① 角色/成员/设备被撤到零权限时，**绑定它的 token、配对码、安装凭据当场吊销**；② 不留"到过期为止还有效"的宽限窗；③ 撤权后顺手核对该凭据的签发记录，防残留副本继续用。
- **提升层**：安全边界（凭据生命周期）/ 工具（撤销）。触发词：last approved role、revokes its matching setup credentials immediately、instead of leaving them valid until they expire。


## r1603C-3 · Dify 多 key 池与自定义模型的密钥生命周期：至少两 key 才保存/重复加 key 加权/切回保留；同名同类型挂已有模型、删唯一 key 连模型删、移除模型留 key（来源：Dify docs 2026-12-25 r1603-C 实拉 `https://docs.dify.ai/en/cloud/use-dify/workspace/model-providers.md` 7,041B `5a310152ddc1`；逐串命中 `at least two keys` / `Add a higher-quota or faster key more than once` / `attaches the new key to that model instead of creating a duplicate` / `Deleting its only key removes the model too` / `re-add the model later without re-entering its keys`）
- **★负载均衡的配置边界**：同一模型 `Configure > Load Balancing > Add credential` 配多 key，**至少启用 2 把 key 才能 Save**（只开 1 把存不了）；把更高额度/更快的 key **重复添加多次**即可给它加权（轮询按加入次数分配）；切回 single key 随时可以，**原来的 load balancing 配置会保留**供以后复用。轮询与命中限流休息 1 分钟是 r615C 已学旧点，此处只补配置边界（不重复占独点）。
- **★自定义模型与 key 是“模型挂在唯一 key 上”的关系**：`Add Model` 时若名字与类型和已有模型相同，Dify **把新 key 挂到那个模型上而不新建重复模型**；固定模型列表的 provider 不提供 `Add Model`。只为某个自定义模型配了 1 把 key 时，**删掉这把唯一 key 会把模型一起删掉**；反过来**移除该模型后 key 仍保留在 Manage Credentials**，以后可免重填三要素重新加回。
- **判据**：① 删 key 前确认它是不是某自定义模型的唯一 key，别把删 key 当纯轮换；② 迁移或临时删模型不清 key 库，重加即可；③ 需要长期保留的模型至少备两把 key 或别删最后一把。
- **判重**：r615C/r642A 仅记 round-robin 与限流冷却 1 分钟（概念重叠约 35%）；本条的加权重复 key、≥2 key 保存线、切回保留、模型同名挂已有、删唯一 key 删模型、移除模型留 key 均为 ≥40% 独有增量，故合并保留增量落地。
- **提升层**：工具（模型凭据池配置）／可复用 Skill（删 key 前检查单）。触发词：Load Balancing at least two keys、same key twice weight、switch back keeps setup、add model same name attaches key、deleting only key removes model、removed model keeps keys。

## r1604A-2 · 成员角色/移除的生效时点：改角色下一次操作生效、移除立刻断权且保留其产物，Owner 只能靠转让交接（来源：Dify docs 2026-12-25 r1604-A 实拉 `https://docs.dify.ai/en/cloud/use-dify/workspace/team-members-management.md` 3,742B `c048d73a5885`；逐串命中 `takes effect on the member's next action, even if they're currently signed in` / `This revokes the member's workspace access right away` / `The apps and knowledge bases they created stay in the workspace` / `The Owner can't be removed` / `Once verified, the chosen member becomes the new Owner and the previous Owner becomes a Normal member` / `A role change and a removal also apply to the member's personal access tokens` / `from each token's next use`）
- **★角色变更从“下一次操作”生效，不追溯已登录会话**：Owner 或 Admin 改成员角色后，对方即使当时仍登录着，也从**下一次操作**按新角色校验；角色变更与移除同样作用于该成员的 **personal access tokens**，自每枚 token **下一次使用**起生效。
- **★移除与资产归属分开算**：移除成员**立即撤销工作区访问权**，但**其创建的应用与知识库留在工作区**；Owner 不能被移除。转让所有权只能由 Owner 发起、需邮件验证码，验证后新 Owner 上任、**原 Owner 自动降为 Normal 成员**。另：Owner/Admin/Editor 都能创建知识库，但某库“谁能看见/使用”由该库自己的权限设置决定。
- **判据**：离岗/降权要把「移除成员 + PAT 清理/轮换 + 其应用/知识库交接」拆成三件事做；不要承诺“改角色就立刻吊销在线会话”，也别以为“转让后自己还是管理员”。
- **判重**：全库 `personal access tokens` 有旧条但均未提角色变更/移除的生效时点，`next action` / `ownership transfer` / `becomes a Normal member` / `apps and knowledge bases stay` 0 命中；与既有 PAT 最小权限条重叠约 20%，本条只补生命周期生效时点与资产归属。
- **提升层**：工作流（成员离岗与权限回收）／可复用 Skill（角色变更与令牌作用域核对）。触发词：role change next action、personal access tokens next use、remove revokes access right away、apps stay in workspace、Owner can't be removed、ownership transfer Normal member。

## r1604A-3 · 邀请链接 72 小时过期、重发/撤销只有最新链接有效；成员席位按套餐 1/3/50（来源：同上 `team-members-management.md` 3,742B `c048d73a5885`；逐串命中 `Links expire after 72 hours` / `An expired invitation drops off the list` / `Resend invitation` / `Revoke invitation` / `Only the newest link works` / `Sandbox`: 1 member / `Professional`: 3 members / `Team`: 50 members）
- **★邀请链接是一条会过期、会被覆盖的状态**：发送后对方在成员列表显示 `Invited` 直到接受；链接 **72 小时**过期，过期邀请**自动从成员列表消失**（不是被删），需重新用 Add 邀请。重发（Resend invitation）或撤销（Revoke invitation）后，**只有最新那条链接有效**。
- **★席位跟套餐走**：Sandbox 1 人、Professional 3 人、Team 50 人，扩容去 Settings > Billing 升级。
- **判据**：对方说“链接打不开”先查是否超 72 小时或被新链接覆盖；别翻旧邮件，直接回 Members 重新 Add；列表里少了未接受的人先按过期处理。
- **判重**：全库 `Resend invitation` / `Only the newest link works` / `Team size limits` / `An expired invitation` 0 命中（唯一 `72 hours` 在发布验证语境，与邀请无关）；与成员角色条（r1604A-2）分工：那条管变更/移除，本条管邀请入口状态机与席位。
- **提升层**：工具（Dify 成员邀请）／工作流（邀请链接排障与席位规划）。触发词：expire after 72 hours、expired invitation drops off the list、only the newest link works、Sandbox 1 Professional 3 Team 50。


## r1604C-1 · Dify PAT 两个 scope 不对称：Manage workspaces 压过 Resources 选中的 app 范围，且永远不能管成员（来源：Dify docs 2026-12-25 r1604-C 实拉 `https://docs.dify.ai/en/cloud/use-dify/workspace/personal-account-management.md` 6,616B `a40566262c29`；逐串命中 `With Resources set to a few apps, the token can still create, import, export, and change any other app there` / `Only what Resources covers, such as finding, running, and testing apps, stays limited to the apps you selected` / `A Selected token covers only the apps you picked, so it can't run or test the apps your agent creates` / `Agent knowledge bases can only be read` / `Whatever its scopes, the token can't list or manage workspace members` / `Within its scopes, it can do only what your role allows in each workspace` / `If you're removed from a workspace, the token can't reach that workspace anymore`；全库 `Manage workspaces` / `Agent knowledge bases can only be read` / `can't list or manage workspace members` 0 命中）

- **★两个 scope 不是同一层的尺**：Resources 管“用”——find / see inputs / run / upload a file for a run / test drafts / check progress / stop runs / answer Human Input / test single nodes / read runs and node steps，只对所选 app 生效；Manage workspaces 管“改”——选中工作区后**覆盖该工作区所有 app，不管 Resources 选了哪些**，可建删/导入导出 DSL/发布/回滚、改环境变量/name/icon/description/web app settings and access/Service API access，管 App API keys、模型与工具凭据、默认模型与模型设置、自定义 API tools/MCP servers/workflow tools、Marketplace、知识库建改删及按文本加文档。**只有 Resources 覆盖的 find/run/test 仍受所选 app 限制**。
- **★会建 app 的 agent 不能配 Resources=Selected**：原文 `If your agent also builds apps, choose All. A Selected token covers only the apps you picked, so it can't run or test the apps your agent creates.` → 判据：让 agent 建 app 再自测，Resources 必选 All；只跑现成应用则 Resources 选对应 app、Manage workspaces 选 None。
- **★硬顶两条**：无论 scope 怎么开，token 不能 list/manage workspace members；知识库可 create/change/delete 并按文本加文档，但 **Agent knowledge bases can only be read**。且 token 在每个工作区只能做该成员角色允许的事，成员被移出工作区后 token 不能再进该工作区。
- **提升层**：工具（Dify PAT 授权模型）／可复用 Skill（发 PAT 前按“用/改”两栏定 scope）。触发词：Resources、Manage workspaces、Selected token、Agent knowledge bases can only be read、can't list or manage workspace members。

## r1604C-2 · Dify PAT 生命周期：改 name/scopes 复用同一 token 且下次使用生效；Expiration 不可改；替换=复制新周期→切任务→删旧；删 token 立断未来调用但在途 run 跑完（来源：同上 `personal-account-management.md` 6,616B `a40566262c29`；逐串命中 `After you change a token's name or scopes, the job keeps the same token, and the new scopes apply from its next use` / `This cannot be changed later` / `Choose Never only for a job with no end date` / `duplicate it with a new period, switch the job to the new one, then delete the old one` / `A deleted token stops working at once, though a run already under way still finishes`；全库 `new scopes apply from its next use` / `deleted token stops working at once` / `run already under way still finishes` 0 命中）

- **★改名/改 scope 不重发 token**：`the job keeps the same token, and the new scopes apply from its next use.` → 收权同理，改完 scope 要等对方下一次调用才生效；要立即断走 delete 或移出工作区。别把“已改 scope”当“已断权”。
- **★Expiration 只在创建时定**：`This cannot be changed later.`；`Never` 只给没有结束日期的任务；任务会跑过有效期就在到期前替换。
- **★替换顺序不能反**：`duplicate it with a new period, switch the job to the new one, then delete the old one.`（复制出新周期 → 切任务 → 删旧），避免先删旧出现空窗。
- **★删除=不再有未来调用，不取消在途**：`A deleted token stops working at once, though a run already under way still finishes.` → 事故止血靠删/移出，但中止已跑的 run 要单独去 stop。
- **提升层**：工作流（令牌轮换/收权时序）／可复用 Skill（PAT 生命周期检查表）。触发词：duplicate with a new period、new scopes apply from its next use、Expiration cannot be changed、deleted token stops working at once、run already under way still finishes。

## r1604C-4 · Dify 个人账号跨工作区：同邮箱的 GitHub/Google/验证码自动并成一个账号；角色按工作区不同，资料与改邮箱全局生效，单工作区换邮箱只能邀成独立账号（来源：同上 `personal-account-management.md` 6,616B `a40566262c29`；逐串命中 `Accounts with matching email addresses are linked automatically` / `Your role and permissions are set per workspace. You might be an Owner in one workspace and an Editor in another` / `Your profile remains consistent across all of them` / `Changes apply across all workspaces you belong to` / `Changing your email address affects all workspaces` / `invite the new email as a separate user account` / `changes the Dify interface only and does not affect your apps or content`；全库 `matching email addresses are linked automatically` / `Owner in one workspace and an Editor in another` / `invite the new email as a separate user account` 0 命中）

- **★同邮箱自动并号**：GitHub / Google / 邮箱验证码首登自动建号；`Accounts with matching email addresses are linked automatically`，例如先用 GitHub 登 `you@company.com`、再用同邮箱验证码登录 → 同一账号，不是两个用户。
- **★资料与角色分开**：personal account 跨所有所属 workspace；每个 workspace 有自己的团队、应用、计费；**角色与权限按 workspace 设**（可一个 Owner、另一个 Editor）；profile/姓名/头像/邮箱/登录方式跨工作区一致；Display Language 只改 Dify 界面，不影响应用和内容。
- **★改邮箱是账号级动作**：`Changes apply across all workspaces you belong to`；改邮箱影响所有工作区。若只想换某一个工作区的邮箱，只能让那个工作区**把新邮箱当独立账号邀请**（`invite the new email as a separate user account`）。
- **提升层**：工具（Dify 账号/工作区模型）／可复用 Skill（跨工作区身份与邮箱变更检查）。触发词：matching email addresses are linked automatically、Owner in one workspace Editor in another、changing email affects all workspaces、separate user account、Display Language。

## r1605B-1 · Dify 数据源授权两条入口与 API Key/OAuth 矩阵：授权一次，pipeline 与 agent 知识库共用；OAuth 有 Default 一键与 Custom 自填两档（来源：Dify docs 2026-12-25 r1605-B 实拉 `https://docs.dify.ai/en/cloud/use-dify/knowledge/knowledge-pipeline/authorize-data-source.md` 5,801B `e7a5fb946a06`；逐串命中 `Data sources authorized here serve both knowledge pipelines` / `Use it for data sources without a default client` / `The API key will be securely encrypted` / `Save and Authorize` / `Add OAuth`）
- **★入口有两处**：① 编排 knowledge pipeline 时选数据源节点，右侧面板点 **Connect**；② **Integrations > Data Source** 找到数据源授权——这里授权过的数据源**同时**供 knowledge pipelines 和 agent knowledge base sources 使用。只在某个 pipeline 节点里授权不等于全局，想跨 agent 复用就去 Integrations。
- **★授权方式矩阵**：Notion 同时支持 API Key + OAuth；Jina Reader、Firecrawl 只支持 API Key；Google Drive、Dropbox、OneDrive 只支持 OAuth。
- **★API Key 流程**：Data Source 页 → Configure → Add API key → 填 Authorization Name + API Key → Save；文档明确 key 会被加密存储（securely encrypted）。完成后即可在 knowledge pipelines 与 agent knowledge base sources 里选 Jina Reader 等。
- **★OAuth 两档客户端**：Default 用 Dify 预配置维护的参数，一键加凭据；Custom 由你在第三方平台注册自己的 OAuth 应用并填 Client ID / Client Secret（入口：Configure → Add OAuth 右侧设置图标 → Custom → Save and Authorize），适用于无默认客户端或有特定安全/合规要求。授权流程：Configure → Add OAuth → 审权限范围 → Allow Access。
- **判据**：先按矩阵选授权方式，别给只支持 OAuth 的网盘找 API Key；要 agent 也能用同一数据源就在 Integrations 授权。
- **判重**：全库 `Add OAuth` / `Save and Authorize` / `Data sources authorized here serve both knowledge pipelines` / `The API key will be securely encrypted` 0 命中；与 r1605A-1（Notion 同步知识库）不同——本条管数据源连接器授权入口与 OAuth 客户端差异。重叠 <15%。
- **提升层**：工具（Dify 数据源授权入口）／工作流（连接器选型与授权路径）。触发词：Integrations Data Source、Connect node、Add OAuth、Custom OAuth Client ID Secret、Default OAuth、API key encrypted。

## r1611C-1 · OAuth 凭据生命周期与单写者：credentials.json/host.json 分离、owner-only 原子写、文件锁串行刷新
- **来源**：Thysrael/Horizon `docs/chatgpt.md`，6,927 B，SHA `e62fb7e2776064487ba4c7e2c0ae309cd14331ae`，2026-12-25 r1611-C 经 GitHub MCP `get_file_contents` 实拉；逐串命中 `HORIZON_CHATGPT_AUTH_DIR` / `file lock serializes refreshes` / `network failures retain saved credentials` 全库 0。
- **存储布局**：默认认证目录 `~/.config/horizon/chatgpt/`（或 `$XDG_CONFIG_HOME/horizon/chatgpt/`），`HORIZON_CHATGPT_AUTH_DIR` 可覆盖。`credentials.json` 存账号注册与 token；`host.json` 存本安装的稳定 host ID。两者必须留在仓库外。
- **★写入与刷新**：凭据写入是原子的，Unix 上仅属主可读（owner-only）；**文件锁跨线程、跨进程串行刷新**。access token **1 小时**过期，临近过期前刷新并保存新的 refresh token；当前 refresh token 有效期 **30 天**，每次成功刷新再获得 30 天。被吊销或过期需重新登录；**网络失败保留已保存凭据**（网络错不等于登出）。
- **★账号固定**：`ai.chatgpt_account` 可选填 `horizon-chatgpt accounts` 里的已保存 client ID，让配置绑定所选注册；不填则新 run 用当前 active account。切换账号后要重新选模型；CLI 在所有 AI stage 保持该账号；staged MCP 运行把所选 registration ID 留在 run metadata，切 active account 不会重定向已有运行。
- **★登出**：尝试吊销可再生会话、清本地 token，但保留账号注册与 host ID 以便重连；**若远端吊销无法确认，命令必须报告**。`status` / `models` / `check` 都支持 `--account CLIENT_ID`。
- **判据 / 反面**：把 `credentials.json` / `host.json` 提交进仓库；多个线程/进程各自刷新同一 refresh token；网络断开就删本地凭据；登出只清本地却把“已吊销”当事实。**判重**：上述三串全库 0（`owner-only` 19 处为其他语境，无本条 OAuth 分离存储与文件锁刷新）；与 `credential-scoping` 既有按目的释放/撤销条目分工，本条补 **OAuth 客户端凭据的磁盘存储、刷新与单写者**。**提升层**：工具（凭据存储与锁）/ 工作流（刷新周期）/ 可复用 Skill（登出与交接契约）。触发词：credentials.json、host.json、HORIZON_CHATGPT_AUTH_DIR、owner-only、atomic write、file lock、refresh token 30 days、network failure、logout revocation。

## r1618A-2 · 沙箱包住不可信子进程之前：先保证可信运行时不能被写坏，凭据只留父进程，隔离验收要正面证明（来源：GitHub `omnigent-ai/omnigent` `docs/CLAUDE_SANDBOX_TESTING.md`，SHA `5ea5d22c41c07ee8f7d12f76978dfa0b8fa2f3e0`，9,601 B，2026-12-26 r1618-A 经 GitHub MCP 实拉；逐串命中 `OMNIGENT_CLAUDE_CLI_E2E` / `link-mode = "copy"` / `distutils-precedence.pth` / `apiKeyHelper` 仅旧文其他系统语境，本条核心串 0）

- **测试形态与范围**：真实 system 与 SDK-bundled Claude 二进制对本地 TLS fake Anthropic streaming server 跑集成测试，用 synthetic credentials、不需 Anthropic 账号；真实 CLI case 默认跳过，必须 `OMNIGENT_CLAUDE_CLI_E2E=1`（精确值）。需要 bubblewrap、libseccomp、tmux、两个 Claude CLI；串行跑以避免 loopback 443 端口冲突；Docker 默认 security profile 通常阻止 bwrap 所需 mount/PID/network namespace 与私有 `/proc`。
- **★启动 fail-closed 的写授权边界**：若 sandbox write grants 覆盖 Omnigent 的 Python 解释器、运行库或框架代码/imports，启动直接拒绝——被包含的命令不能污染下次启动前已使用的可信代码。须把 Omnigent 装在 write grants 之外的独立安装/虚拟环境；在可写 workspace 里的 editable install 可因此被拒。用户自建的、指向可信运行时文件的硬链（即使另一头在 grant 外）也触发 fail-closed；依赖装成副本或 CoW clone，repo 的 uv 安装使用 `link-mode = "copy"`。
- **★trusted probe 与 `.pth` 白名单**：launcher 用 `python -I` 启动可信探针，不搜 `PYTHONPATH` 与 user site，故启动所需依赖必须装在 runtime environment。探针只接受已知 `distutils-precedence.pth`、coverage startup 行和被审查过的 setuptools editable finder；其它可执行 `.pth`（包括 `import _virtualenv`）在 CLI 启动前 fail closed；装了带不支持 startup hook 的包要重建标准 venv+copy 依赖。自动 skill overlay 只暴露 bundled skills 及其 supporting files，隐藏原 bundle 的 credentials-bearing 根配置与 MCP 配置（`config.yaml`、`.mcp.json`）。
- **★覆盖矩阵要按入口逐项验**：Native Bash、Inline Skill shell expansion、`SessionStart` command hook、plugin stdio MCP、`apiKeyHelper` child、SDK startup（`-v` 与 main）、sandboxed tmux shell、public CLI（inference/Bash/`sys_os_shell` callback round trip）、public terminal tools（`sys_terminal_launch`/`sys_terminal_send`）。SDK forwarding shim 记录环境后 exec 真 CLI：`-v` 与 main 都必须收到 session placeholder + private HOME，既无继承的 host bearer token 也无真实 provider key；`apiKeyHelper` 子进程也一样。真实 provider credential 只留在受信任 parent。
- **★会话级代理能力**：CLI relay 先要求 session-specific proxy capability 才解析/转发凭据；Claude 启动后从私有 runtime 目录里 0600 的显式 settings 文件读取 authenticated proxy URL；该 capability 不进 CLI 初始 env、命令行参数或序列化 sandbox policy，Claude 启动的命令继承 scoped proxy。共享 loopback 回归测试要求未认证客户端在 credential resolution 或上游流量前得到 `407`（即使开了 automatic model access）。macOS 上 baseline Seatbelt 阻止 process-argument sysctl 与其它进程 PID 信息；sibling-sandbox probe 验证即使旁路 sandbox 有一般网络权限，也无法从命令进程环境里恢复该 proxy URL。
- **★验收探针的判据**：containment probe 必须先正面证明 entry point 已运行，再检查：私有文件被拒、子进程无真凭据、直连网络被阻、授权外没有写。Linux 用 private `/tmp`，未授权的临时写成功或拒绝都可接受，但 host 对应路径必须不存在；workspace 写成功要同时证明被允许的执行仍可用。macOS 用 Seatbelt：credential boundary 明确拒绝 `com.apple.SecurityServer` 与 `securityd`/`secd`/`keychain` 服务名，且不声称隔离所有 IPC；Keychain 测试只造唯一 synthetic item，不读真实凭据；直连网络探针从“原允许网络”的策略起跑，验证装 relay 后直连被移除。
- **边界与反例**：此 containment 只对启用 `os_env` sandbox 的 `claude-sdk` 生效；不设 `os_env` 或 `sandbox.type: none` 时 skills/hooks/local MCP commands 可不被包含。CLI wrapper 只包含 Claude 进程及其子进程；`sys_os_shell` callback 走 Omnigent 另行 sandbox 的 OS 环境；terminal tools 走单独 sandboxed tmux 进程树；注册的 in-process Python 工具在 parent 跑、remote MCP 在别处跑，二者都不被 CLI wrapper contained。测试只验证 CLI 互操作与 OS containment，不验证 live Anthropic 认证、OAuth refresh、Fargate kernel 或 `claude-native`。注意与旧 r1237A 的 Claude Code 内置 Bash sandbox 说明区分：那里 `apiKeyHelper` 等在沙箱外跑，本条是 Omnigent 的 CLI wrapper 设计。
- **判重与提升层**：`OMNIGENT_CLAUDE_CLI_E2E` / `link-mode = "copy"` / `distutils-precedence.pth` / `securityd` 仅旧文或 0 命中；与 r1542C-3（审批/沙箱三字段联动）互补：那条管开关组合，本条管启动写授权、凭据边界与验收探针。**提升层**：工具（fail-closed 启动探针）／工作流（containment 验收矩阵）／可复用 Skill（凭据隔离检查单）。触发词：fail-closed launch、write grants、hard links、link-mode copy、trusted probe -I、`.pth` allowlist、proxy capability、407 before credential resolution、apiKeyHelper placeholder、Seatbelt SecurityServer、containment probe。
