# si-safety 知识库（原文摘录）

## r1151B · 注入命令的权限预检例外（来源：`code.claude.com/docs/en/skills.md`《Permission checks on injected commands》，2026-12-07 r1151B 一手实拉，110,704 字符）

`Injected commands never prompt for permission while the skill renders. Claude Code checks each one against your permission rules first. A command a deny rule matches aborts the invocation with Shell command permission check failed for pattern "...".` / `Outside auto mode, when a command's permission check returns anything other than allow, Claude Code aborts the invocation.` / `In auto mode, a command that would otherwise need your approval doesn't abort the invocation. The skill loads with an instruction telling Claude to run the command first, and Claude's own call then goes through auto mode's usual checks.` / `The invocation still aborts in a forked skill that sets agent, and in a session where Claude doesn't have the shell tool that runs injected commands.` / `Deny and ask rules: a command that one of them matches still aborts.` / `When the closest repository at or above the working directory looks bare, Claude Code ignores allowed-tools for a Bash command that contains git or that Claude Code can't parse.` / `PreToolUse hooks don't fire for injected commands that run as the skill loads.`

## r1152B

> 来源：Claude Code 官方文档 Sandboxing（`code.claude.com/docs/en/sandboxing.md`），2026-12-07 r1152B 实拉 111,673 字节，逐串命中。

- "Claude Code approves a command automatically, with no prompt, when the command runs inside the sandbox."
- "A command in a form that a `Bash` deny rule matches is still blocked."
- "Content-scoped ask rules like `Bash(git push *)` still force a prompt even for sandboxed commands."
- "**Excluded commands**: commands that match `excludedCommands` run unsandboxed."
- "**Unsandboxed retries**: Claude can ask to run a command unsandboxed, usually after it fails in the sandbox."
- "A `denyRead` entry doesn't stop the Read tool, and `allowedDomains` doesn't stop WebFetch/WebSearch."
## r1152C

> 来源：Claude Code 官方文档 Permissions（`code.claude.com/docs/en/permissions.md`）与 Hooks guide（`code.claude.com/docs/en/hooks-guide.md`），2026-12-07 r1152C 实拉，逐串命中。

- "Rules are evaluated in order: deny, then ask, then allow. The first match in that order determines the outcome, and rule specificity doesn't change the order."
- "Claude Code saves the rule to `.claude/settings.local.json` at the root of the git repository, resolved through the worktree."
- "Block edits to protected files: Stop Claude's Edit and Write tools from modifying sensitive files like `.env`, `package-lock.json`, or anything in `.git/`."
- "Claude receives feedback explaining why the edit was blocked, so it can adjust its approach."

## r1153C

> 来源：OpenClaw 官方文档 Author a policy file / Run and configure policy checks / Policy findings（`docs.openclaw.ai/cli/policy/*.md`），2026-12-07 r1153C 实拉 5,820B / 5,205B / 18,932B，逐串命中。

- "The plugin stays enabled even when `policy.jsonc` is missing, so doctor can report the missing artifact instead of silently skipping checks."
- "unsupported sections or keys fail as `policy/policy-jsonc-invalid` instead of being silently ignored"
- "`policy/sandbox-container-posture-unobservable`: A container posture rule is enabled for a backend that cannot observe it."
- "allowlists must stay equal or narrower, denylists must stay equal or broader, required booleans must keep their value, ordered strings may only move toward the stricter end of the configured order, and exact lists must match."
- "A top-level checked rule can satisfy a scoped baseline rule when it is equally or more restrictive."

## r1154C · API key 是「一个人的身份拷贝」不是「一份权限范围」：key 继承创建者全部权限，env 单 key 模式等于全站超管（来源：Langflow《API keys and authentication》`docs.langflow.org/api-keys-and-authentication` 1.13.x 2026-12-07 r1154C 实拉；逐串命中 `A Langflow API key adopts the privileges of the user who created it` / `including access to your flows, components, and Langflow database` / `In single-user environments, you are always a superuser` / `Superusers can only run their own flows` / `only a single API key can be used for the deployment` / `successful authentication grants superuser privileges` / `not multi-user environments`）

**做法**：发 key 前先决定"这个 key 代表谁"，而不是"这个 key 能干什么"。

- **权限跟着创建者走**：key 拿到的是创建者的全部权限（含其 flow、组件与数据库），没有独立的 scope 概念。单用户部署里创建者恒为 superuser，所以任何 key 都是超管。
- **多用户下超管也不是万能的**：superuser 只能运行自己的 flow，不能跑别人的；因此"用超管 key 代跑所有用户的 flow"这条路本身不通。
- **`LANGFLOW_API_KEY_SOURCE=env` 是单租户模式**：整个部署只认一个 key，认证通过即 superuser，只适合 CI/单租户自动化，**不能用于多用户环境**——否则所有人共享同一身份，审计与隔离同时失效。

**判据**：① 要给某个调用方最小权限，先建一个低权账号、再用它的身份发 key；不要指望"给 key 限 scope"；② 看到 env 单 key 模式就检查部署是不是单租户，答不上来就别开；③ 排障"为什么这个 key 能删别人的东西"时，先查它属于谁，而不是查角色配置。

**提升层**：治理（凭证即身份）/ 工具（key 发放与隔离）。

## r1155A-3 · 审批门放哪决定控制流形状：流程级 gate 会分叉，工具级 gate 只在调用点暂停（来源：Langflow《Human-in-the-Loop》`docs.langflow.org/human-in-the-loop` 2026-12-07 r1155A 实拉；逐串命中 `pauses a flow, creates a checkpoint, and waits for a human decision` / `resumes from the checkpoint using the selected branch` / `The previously completed steps are not executed again` / `one output branch per configured User Action` / `pauses when the agent tries to call that tool, but doesn't add a branch`）

- **★流程级 Human Input = 检查点 + 每个动作一条分支**：暂停时建 checkpoint，Approve/Reject 各自是一条输出分支，恢复时**已完成的步骤不重跑**。⇒ 适合"决策改变后续路径"（批准→提交，拒绝→退回修改），因为分支本身就是决策的落地。
- **★工具级 Requires approval = 单点闸门，不加分支**：只在该工具被调用前暂停，批准后原调用继续；控制流形状不变。⇒ 适合"路径不变、只问这次能不能做"（这条 git commit 要不要放行）。
- **★判据**：需要"批准后走 A、拒绝后走 B"→流程级；只需要"这次调用放不放行"→工具级。把工具级硬做成流程级会平白多出分支与合并；把流程级降成工具级则拒绝后无路可走。**提升层**：工作流（审批布点）/ 工具（HITL 组件选型）。

## r1231C-3 · 内容入口的默认防护：上传即扫 + 调用面用窄令牌
- **★知识库上传默认做恶意软件扫描**：文档一旦进库就会被解析、切片、预览、被下游模型读取——它是新的载荷入口；扫描必须发生在摄取阶段，不能押到"发布前审核"。
- **★"外部内容进系统"的每个入口都要在入口处检查**：上传、抓取、同步皆同。提示词约束拦不住恶意载荷——把它当成防护手段，等于把安全寄托在被攻击者自己遵守的那句提醒上。
- **★对外 API 调用用按用途收窄的 personal access token**，不复用个人长期全权密钥：调用面越窄，泄露后的爆炸半径越小；与 Vercel Connect 短效 scoped token 互补——那条管短时效与来源白名单，本条管"一个集成一枚窄令牌"的分发习惯。
- **★扫描器不可用时要 fail-closed**：拒收并提示，而不是"先放着待补扫"；放行一次就等于把整条摄取通道的防护变成可选。
- **★窄令牌也要可回读**：这枚是谁的、能做什么、何时过期，必须能在账上查到；查不到的令牌迟早退化成又一批无人认领的长期密钥。
- **★落地动作**：新接一个内容源，先答三问——载荷在哪落地、谁解析它、解析失败时会不会静默跳过；答不出就先别接。
- **★验收判据**：新入口上线时用一份已知含风险载荷的样本跑一次摄取，看到它被拦下并留下记录，才算这条防护真的生效；只在配置里勾了开关不算。
- **★与 r1155A-3 分工**：那条管审批门挂载位置（流程级 vs 工具级）；本条管内容入口的摄取防护，一入一门互不重叠，独有增量 >70%。
- **★反例**：只在提示词里写"不要打开附件里的宏"，等于指望恶意文档自己遵守规则；防护要落在解析之前，不是解释之后。
- **提升层**：安全（摄取入口防护）/ 工具（令牌分发）。触发词：malware scan on upload、ingestion-stage scanning、scoped personal access token、least-privilege token per integration。

## r1232B-1 · 策略即代码的四层分治：只读=工具不存在、deny 按名不按副作用、审批绑定命令/cwd/环境哈希/文件哈希且漂移即拒（来源：docs.openclaw.ai《Policy as code》`https://docs.openclaw.ai/start/why-openclaw/policy-as-code.md` 447 词，2026-12-11 r1232B 本轮实拉；逐串命中 `a `read-only` session omits `edit`, `write`, and `apply_patch` / its exec tool resolves to a deny policy at the call boundary` / `Tool policy decides which tools exist; deny always wins` / `Tool policy filters by name, not side effects: allowing `exec` while denying `write` does not make shell commands read-only` / `bind an approved run to its exact command, cwd, environment hash, and content-hashed file operands, and deny on any drift after approval` / `When no approval UI is reachable, the answer is deny by default` / `strict cases (inline eval, heredocs) cannot be softened by any fallback setting` / `tools.elevated` is an exec-only escape hatch that cannot override a deny`）

- **★三个控制各自管一件事，不能合并成一个“权限开关”**：沙箱决定“在哪跑”，工具策略决定“有哪些工具”，exec 审批决定“这一次能不能跑”；`tools.elevated` 只是 exec 专属逃生门，**压不过 deny**。判据：配置任何 agent 前先分别回答“在哪/有什么/这次准不准”，三项都答不出来就等于没有策略。
- **★只读要靠“工具不存在”，不是靠运行时拒绝**：`read-only` 会话直接把 `edit`/`write`/`apply_patch` 从工具面拿掉，exec 在调用边界解析为 deny。判据：**能力缺失比拒绝更可靠**——拒绝逻辑可能被绕过或软化，工具根本不在列表里则无从调用。
- **★deny 按工具名生效，不按副作用**：允许 `exec` 同时禁 `write`，并不能让 shell 变成只读；限制副作用是沙箱的责任。判据：**“我禁了写工具”不等于“它不能写”**——验收要拿一条经 shell 落盘的动作去撞。
- **★审批要把批准钉死在四要素上，任何漂移即拒**：批准绑定到确切命令、cwd、环境哈希、按内容哈希的文件操作数；批准后这四项任一变化就拒绝执行。判据：**“批准过一次”不等于“批准这一类”**——审批 UI 不在可达范围时默认拒，strict 形态（inline eval、heredoc）任何 fallback 设置都不能软化。
- **与既有审批条目的分工**：既有条目管“审批门放哪决定控制流形状”与执行身份；本条补**四要素绑定、漂移即拒、工具缺失式只读、deny 名称语义**，重叠约 40%，独有增量 >55%。
- **提升层**：工具（权限模式与审批绑定）/ 可复用 Skill（“在哪/有什么/这次准不准”三问检查单）。触发词：policy as code、read-only omits tools、deny wins、name not side effects、approval binding、cwd/env hash、drift deny、deny by default、inline eval heredoc。

## r1237B-2 · 权限规则的通配是“前缀锚定 + 尾部通配”，写宽一格就等于放行整段子命令
- **原文事实**（Claude Code《Configure permissions》`https://code.claude.com/docs/en/permissions.md`，2026-12-11 r1237B 本轮实拉 12,223 词；逐串命中 `Claude Code matches everything before the first `*` as written` / `Bash(git log * main)` / `Bash(git * main)` / `A `*` at the end, with a space before it, also matches the bare command` / `That holds only when the trailing `*` is the rule's only wildcard` / `The `:*` suffix is an equivalent way to write a trailing wildcard` / `Without `*` the match is exact`）
- **语义三条**：① 第一个 `*` 之前的部分必须原样前缀匹配，`*` 之后的部分按位匹配，不是正则、不跨位；② 末尾“空格 + `*`”同时匹配裸命令（`Bash(ls *)` 也放行 `ls`），但仅当它是规则里唯一的通配；③ `Bash(cmd:*)` 与 `Bash(cmd *)` 等价。
- **判据**：`Bash(git * main)` 会把**任意** git 子命令连同前面的选项一起放行（含 `-c core.fsmonitor=...` 这类可改行为的参数），所以“给某个子命令开口”要写成 `Bash(git log * main)`，不要图省事写成 `Bash(git * main)`。写规则后用“最坏参数”反测一遍：能在 `*` 位置塞进 `-c`/`--output=`/重定向的，就等于开了任意执行。

## r1237C-1 · 让“必须有人点确认”不可被绕过：工具级强制交互注解压过绕过式权限模式与 allow 规则
- **原文事实**（Claude Code《Connect Claude Code to tools via MCP》`https://code.claude.com/docs/en/mcp.md` 26,502 词，2026-12-11 r1237C 本轮实拉；逐串命中 `_meta["anthropic/requiresUserInteraction"]` / `The value must be the JSON Boolean true; any other value is ignored` / `even in acceptEdits, auto, and bypassPermissions permission modes` / `doesn't offer a "don't ask again" option` / `Allow rules that match the tool don't skip the prompt either` / `In dontAsk mode, or a -p run with nothing to answer the prompt, Claude Code denies the call instead` / `converted to a deny with the message `MCP tool requires user interaction; not supported via --permission-prompt-tool`` / `the permission prompt is itself the point, such as a consent or access-grant step where auto-approval would mean no human ever agreed`）
- **判据**：① 授权类动作（授予访问、同意条款、绑卡）不能靠“默认会弹窗”实现——要**在工具定义里声明强制人工确认**，否则 `auto`/`bypass` 模式或一条宽 allow 规则就会把它变成无人同意。② 强制确认的语义必须是“问不到人就拒绝”，而不是“问不到就放行”；非交互调用要把 allow 结果转成 deny。③ 只给单个工具加注解，同一服务器的其他工具保持常规行为——**按工具的爆炸半径分级**，不要整套服务器一刀切。④ 布尔值必须是字面 `true`，字符串 `"true"` 会被忽略（形似开、实为关是最坏的失败）。

## r1237C-3 · 粘贴文本的不可见字符净化要“剥得对、留得对”：剥离 tag/双向控制/零宽，保留连写控制符与 emoji 选择符，清理后按两种通知决定送或复核
- **原文事实**（Claude Code《Interactive mode》`https://code.claude.com/docs/en/interactive-mode.md` 8,910 词，2026-12-11 r1237C 本轮实拉；逐串命中 `Pasted text can carry Unicode characters that a terminal draws as nothing at all, such as tag characters, bidirectional controls, and zero-width spaces` / `Claude Code removes those characters when you press Enter, before sending anything` / `It cleans both the prompt and the contents of any collapsed pasted-text reference` / `Claude Code keeps the joiners that Persian and Indic scripts write and the selectors inside emoji sequences` / `Removed 3 invisible characters from your prompt` / `Removed 3 invisible characters · review your prompt · Enter to send` / `If the cleaned prompt would begin with `/`, Claude Code puts it in the input box for you to review and send instead`）
- **判据**：① **剥离清单**：Unicode tag 字符、双向控制符（含 RLO/LRO 这类可重排显示的）、零宽空格；这三类能让人“看到的字”和“真实指令”不一致。② **保留白名单**：波斯/印度文字的连写控制符（joiner）与 emoji 序列里的选择符——一刀切全删会把正常文字和 emoji 弄坏。③ **净化对象包含折叠粘贴引用**，不只输入框可见部分。④ 净化后**分流**：通知为“已移除 N 个”且输入框为空 ⇒ 已发送（这是静默改写，要接受它）；通知带 `review your prompt` ⇒ 未发送，需复核后回车；清理后若以 `/` 开头必须强制回填输入框复核，避免隐藏的斜杠命令被净化后显露执行。⑤ 判重与展示都以**清洗后**的文本为准，否则会制造“看起来一样、字节不同”的假差异。

## r1238C-1 · 往运行中会话推事件的第二把锁：注册要显式点名，审批权会顺带外溢给聊天对方（来源：code.claude.com/docs/en/channels.md 3,289 词，2026-12-11 r1238C 本轮实拉；此前 KB 的 sender allowlist 条目只覆盖 OpenClaw 的访问组/群授权，`--channels`/`permission relay`/`channelsEnabled` 全 0 命中，只补入站事件这一层）

- **★入站事件是「推」进正在跑的会话，不是另起一个云会话**：一个 channel 就是一台把事件推进你当前会话的 MCP server，可以是双向的（Claude 读完回同一个 channel）。事件只在会话开着时到达，要常开就得把 Claude 跑在后台进程或常驻终端里。终端上只看到工具调用与「已发送」确认，真正的回复出现在对方平台。**（原文）A channel is an MCP server that pushes events into your running Claude Code session... Events only arrive while the session is open, so for an always-on setup you run Claude in a background process or persistent terminal**。→ 判据：**「装上插件就等于随时能收到消息」**：会话没开就没有投递口；**「我在终端里能看到它回了什么」**：看不到正文，只有投递确认。
- **★注册要第二把锁：光在 `.mcp.json` 里不够，服务器还得在 `--channels` 里被点名**：`.mcp.json` 只证明「这台 MCP 可连」，`--channels` 才表示「这一场允许它往会话里注入」。提示词里的事件以 `<channel source="plugin:fakechat:fakechat">` 形式进入模型，用的是插件的 scoped server 名。**（原文）Being in .mcp.json isn't enough to push messages: a server also has to be named in --channels**。→ 判据：**「MCP 都连上了，为什么消息进不来」**：注入面与会话是分开两次授权的；**审计「谁能往会话里说话」要查启动命令行，不是查 mcp 配置**。
- **★审批权会顺着同一个白名单外溢：能通过 channel 回话的人，就能批准或拒绝你这场会话里的工具调用**：声明了 permission relay 能力的 channel 会把权限提示转发给对方，于是「谁在白名单里」等价于「谁握有工具审批权」。iMessage 的自聊默认直接绕过访问控制，其余联系人要 `/imessage:access allow` 手工加。**（原文）Anyone who can reply through the channel can approve or deny tool use in your session, so only allowlist senders you trust with that authority**。→ 判据：**「加个同事进白名单只是让他能发消息」**：不是，他同时拿到了「能不能执行这条命令」的票；**「自聊最安全」**：自聊是默认全通，不是最严。
- **★两级托管开关的失效方向不一样：`channelsEnabled` 是总闸，`allowedChannelPlugins` 只替换插件清单**：总闸关掉时连开发标志都挡；清单设成空数组只挡住官方清单里的插件，`--dangerously-load-development-channels` 仍能本地测试绕过——**要连开发标志一起挡，就别设 `channelsEnabled`**（不设即默认封禁）。用户在场次层面用 `--channels` 逐个 opt-in，两者都不能代替对方。**（原文）If you set an empty array, you block all channel plugins from the allowlist, but --dangerously-load-development-channels can still bypass that block... leave channelsEnabled unset instead**。→ 判据：**「白名单清空就彻底封死了」**：只封了清单这条路径；**「总闸开了就等于允许某个插件」**：总闸只是必要条件。
- **★非交互模式会主动砍掉要人操作的工具，避免整场卡死**：用 `-p` 跑 channel 时，需要终端输入的工具（多选提问、计划模式批准）被禁用，所以会话不会停在那儿等一个永远不会来的按键；另外 v2 MCP 运行时下，协商 `2026-07-28` 协议版本的 channel 服务器不会被注册。**（原文）When you run channels in non-interactive mode with -p, tools that need terminal input … are disabled so the session never stalls**。→ 判据：**「无人值守时模型会弹个选择框问我」**：在这条链路上它不会弹，而是直接不具备该工具；**「channel 配好了却没反应」**：先查协议版本协商，不是先查 token。


## r1246 下沉（自 SKILL.md 正文 400-490 行 · 2026-12-11）

## r1134B · 沙箱只围 shell：默认可读整机含凭证、文件工具与 MCP 都在箱外、原生 Windows 不沙箱（来源：Claude Code Docs《Configure the sandboxed Bash tool》`code.claude.com/docs/en/sandboxing` 2026-12-06 实拉；逐串命中 `The sandbox covers shell commands only` / `including credential files such as ~/.ssh and ~/.aws/credentials` / `No direct route out` / `run outside it` / `On native Windows, Claude Code runs commands unsandboxed`）

沙箱不是"agent 隔离"，是"shell 及其子进程的文件系统与网络围栏"。

- **默认边界**：读=整机大部分可读，含 `~/.ssh`、`~/.aws/credentials`；写=工作目录 + 每用户临时目录 + 显式追加目录；网络=无直连，走本机代理且允许域名初始为空。判据：沙箱挡的是"写坏"和"外联"，不挡"读走凭证"——凭证要另配 `denyRead` / `credentials`。
- **箱外运行**：内置 Read/Edit/Write/WebFetch/WebSearch 走权限规则；hooks、本地 MCP server、plugin monitors、LSP、status line、mods 的代码全部在沙箱外。判据：给 MCP/hook 加权限等于给整机加权限，别误以为它们在箱里。
- **平台差异**：macOS/Linux/WSL2 才有沙箱；原生 Windows 直接不沙箱运行。判据：Windows 上宣称"已隔离"是假安全感。
- **可验证性**：`touch ~/sandbox-probe` 应失败、`curl --noproxy '*'` 应解析失败；成功即说明没进箱。
- 提升层：工具 / 工作流。

## r1134C · 技能正文是“加载即执行”的工件：`!` 命令在模型看到内容前就跑（来源：Claude Code Docs《Extend Claude with skills》`code.claude.com/docs/en/skills` 2026-12-06 实拉；逐串命中 `Claude Code runs the command and replaces the line with its output before Claude sees the skill content` / `can run under the usual permission checks` / `disableSkillShellExecution` / `!` commands don’t run）

装第三方技能，等于装一段会在激活时执行的脚本。

- **`!`cmd`` 的语义是“注入前执行”**：技能被加载时，宿主先跑命令、把输出内联进正文，然后模型才看到内容。判据：技能正文里的 shell 不是示例，是激活即执行的代码；review 技能时必须逐条读 `!` 行，不能只看 description。
- **唯一的闸是常规权限检查 + 全局开关**：终端/VS Code/云端会话按权限规则放行；`disableSkillShellExecution` 可全局关掉所有技能（含自己的和插件的）的 `!` 执行。判据：环境里不需要动态取数的，直接关掉这个开关。
- **来源不同，执行面不同**：MCP server 提供的 skill 不执行 `!`、不解析 `@` 与占位符；Cowork 桌面会话把 `!` 行替换成禁用占位符。判据：同一技能在本地能跑，不代表在别人的宿主里也会跑——跨端交付前先确认。
- **推论**：技能包要像代码一样对待——来源可溯、版本可 pin、安装前读正文；“只有 Markdown”不等于“没有可执行面”。
- 提升层：工具 / 工作流。

## r1135C · 代码节点是“白名单式能力收缩”，不是“受限的通用运行时”（来源：Dify 官方《Code Execution》`docs.dify.ai/en/guides/workflow/node/code` 2026-12-06 实拉；逐串命中 `strictly isolated (sandboxed)` / `direct file system access, making network requests, or executing operating system-level commands` / `need to start a sandbox service` / `This service requires the use of Docker` / `The maximum number of retries is 10` / `The maximum retry interval is 5000 ms` / `automatically blocked by Cloudflare WAF`）

沙箱里“做不到”的能力，不是靠参数限制，而是根本没有这个 API。

- **★Python/JS 执行环境严格隔离：禁文件系统访问、禁网络请求、禁 OS 级命令**。→ 判据：任务需要读文件或调外部接口，就该换 HTTP/文件节点，别在 Code 里找“提权开关”；把 Code 当通用运行时，第一需求就会撞墙。
- **★本地部署必须自己起 Docker 沙箱服务**（`docker-compose -f docker-compose.middleware.yaml up -d`），官方原话是“确保恶意代码不被执行”。→ 判据：云托管把隔离当平台责任，自托管是用户责任；没起沙箱就等于在自己的宿主机上跑任意代码。
- **★失败重试是节点级策略，有硬上限：最多 10 次、间隔最大 5000ms**；异常还可配 Error Handling 走兜底分支。→ 判据：重试上限之内仍失败，说明是确定性错误，继续重试只是拖长工作流。
- **★危险代码会在保存时被 Cloudflare WAF 拦掉，表现为“存不进去”**，需到浏览器 Network 面板确认是被拦而非编辑器故障。→ 判据：遇到无法保存先看请求是否 403/WAF，别反复改代码。
- **提升层**：工具（执行面能力边界）/ 工作流（自托管前置与失败分支）。

## r1151B · 注入命令的权限预检有四个例外：auto 模式不中止、bare 仓忽略 allowed-tools、deny/ask 永远中止、fork 带 agent 仍中止（来源：Claude Code《Extend Claude with skills · Permission checks on injected commands》`code.claude.com/docs/en/skills.md` 2026-12-07 r1151B 一手实拉；逐串命中 `Injected commands never prompt for permission while the skill renders` / `A command a deny rule matches aborts the invocation` / `when a command's permission check returns anything other than allow, Claude Code aborts the invocation` / `In auto mode, a command that would otherwise need your approval doesn't abort the invocation` / `The skill loads with an instruction telling Claude to run the command first` / `When the closest repository at or above the working directory looks bare, Claude Code ignores allowed-tools for a Bash command that contains git or that Claude Code can't parse` / `The invocation still aborts in a forked skill that sets agent`）（全文见 references/knowledge-base.md）

- **★渲染期不弹框，只做规则预检**：技能加载时注入命令**从不询问权限**，直接按 permission rules 判定；deny 规则命中 → 中止并报 `Shell command permission check failed`。⇒ 判据：**"我没被弹框"不等于"它没执行"**——注入命令的放行发生在你看不见的地方，只能靠事后读技能正文与 `/status`。
- **★非 auto 模式下"非 allow 即中止"，auto 模式改成"加载 + 让模型自己跑"**：默认模式下权限检查返回任何非 allow 都中止整次调用；auto 模式下不中止，技能照常加载并在正文里附一条"先运行该命令"的指令，之后那次工具调用走 auto 分类器。⇒ 判据：**auto 模式把"渲染期执行"降级成"模型随后执行"**——危险命令在 auto 下不会被静默跑，但会被塞进上下文诱导模型去跑，风险从"自动执行"变成"提示注入面"。
- **★`allowed-tools` 有两个失效场景**：deny/ask 规则命中时预批准无效；工作目录向上最近的仓库看起来是 **bare**（`HEAD` 与 `refs`/`commondir` 同级）时，含 `git` 或无法解析的 Bash 命令**直接忽略 `allowed-tools`**。⇒ 落法：在 bare 仓/镜像目录里跑技能前先确认权限，别假设技能自带的 `Bash(git *)` 生效。
- **★fork 型技能仍会中止**：设了 `agent` 的 fork 技能里，auto 模式的豁免不适用；会话没有对应 shell 工具时同样中止。⇒ 判据：**隔离执行不等于放宽权限**，反而少一层回退。
- 提升层：工具（权限预检）/ 工作流（装前审查）。

## r1152B · 沙箱内的命令"免确认自动执行"，但三类规则仍然生效；沙箱之外才是常规权限流（来源：Claude Code《Sandboxing》`code.claude.com/docs/en/sandboxing.md` 2026-12-07 r1152B 实拉 111,673 字节；逐串命中 `Claude Code approves a command automatically, with no prompt, when the command runs inside the sandbox` / `A command in a form that a Bash deny rule matches is still blocked` / `Content-scoped ask rules like Bash(git push *) still force a prompt even for sandboxed commands` / `Excluded commands` / `Unsandboxed retries` / `A denyRead entry doesn't stop the Read tool, and allowedDomains doesn't stop WebFetch`）

- **★"开了沙箱"不等于"全放行"**：沙箱内命令**免确认自动执行**，但 ① 命中 `Bash` deny 规则的形式仍被拦；② 内容级 ask 规则（如 `Bash(git push *)`）即使沙箱内也强制确认；③ `excludedCommands` 命中的命令直接**在沙箱外跑**，回到常规权限流。⇒ 判据：免确认的收益要以"deny/ask 仍然写对"为前提，否则等于放宽。
- **★逃生口要有人工闸**：沙箱内失败后模型可请求"非沙箱重试"。⇒ 落法：这条永远手动拒绝或逐条审，不能配成自动同意，否则沙箱形同虚设。
- **★沙箱与内置工具是两套边界**：`denyRead` 不拦 `Read` 工具、`allowedDomains` 不拦 `WebFetch/WebSearch`。⇒ 判据：要拦"读凭证/访问外网"，沙箱配置与工具权限规则必须各配一遍。
- 提升层：工具（隔离）/ 工作流（权限设计）。

## r1152C · 权限规则按 deny → ask → allow 顺序求值、首个命中即定，规则写得多具体都不改变顺序（来源：Claude Code《Permissions》`code.claude.com/docs/en/permissions.md` 2026-12-07 r1152C 实拉 94,830 字节；逐串命中 `Rules are evaluated in order: deny, then ask, then allow` / `The first match in that order determines the outcome, and rule specificity doesn't change the order` / `saves the rule to .claude/settings.local.json`）

- **★顺序压过具体度**：一条宽泛的 deny 会压掉更具体的 allow。⇒ 判据：写 allow 之前先看有没有同域 deny；"我明明允许了"多半是被更早的 deny 命中。
- **★首个命中就结束**：不会继续找"更合适"的规则。⇒ 落法：规则集要按"先粗后细"排布时格外小心，粗规则放在 allow 侧会吞掉后面的细分。
- **★"不再询问"落盘位置固定**：选择后写入仓库根的 `.claude/settings.local.json`（经 worktree 解析）。⇒ 判据：团队共享的允许项要提到共享配置，别只存在个人本地文件里。
- 提升层：工具（权限）/ 工作流（规则治理）。

## r1152C-2 · 拦截要给"可执行的反馈"：PreToolUse 以 exit 2 挡住敏感文件编辑，并把原因写 stderr 交还模型（来源：Claude Code《Hooks guide》`code.claude.com/docs/en/hooks-guide.md` 2026-12-07 r1152C 实拉 67,100 字节；逐串命中 `Block edits to protected files` / `Stop Claude's Edit and Write tools from modifying sensitive files like .env, package-lock.json, or anything in .git/` / `Claude receives feedback explaining why the edit was blocked, so it can adjust its approach` / `exits with code 2 to block the edit`）

- **★拦截不是终点，反馈才是**：exit 2 拦下后，stderr 的内容会作为反馈给模型，让它换路径而不是原地重试。⇒ 判据：写拦截脚本必须输出"为什么 + 该怎么做"，只写 "Blocked" 等于制造死循环。
- **★保护清单要覆盖"生成物"**：示例明确保护 `.env`、`package-lock.json`、`.git/` 三类——密钥、锁文件、版本库元数据。⇒ 落法：锁文件被改往往意味着绕过包管理器，必须拦。
- **★拦在工具层而非提示层**：拦截放在 `PreToolUse`，不依赖模型自觉。⇒ 判据：能造成不可逆后果的写操作，一律用钩子兜底。
- 提升层：工具（钩子）/ 工作流（安全边界）。
## r1153C · 规则缺失、非法、不可观测都必须显式失败；证据要区分「显式设置」与「默认值」（来源：OpenClaw《Author a policy file》《Policy findings, repair, and exit codes》`docs.openclaw.ai/cli/policy/authoring.md` 5,820B / `.../findings.md` 18,932B 2026-12-07 r1153C 实拉；逐串命中 `The plugin stays enabled even when policy.jsonc is missing, so doctor can report the missing artifact instead of silently skipping checks` / `unsupported sections or keys fail as policy/policy-jsonc-invalid instead of being silently ignored` / `policy/sandbox-container-posture-unobservable` / `"explicit": true`）

**做法**：检查器的默认结果应是「未通过（缺失/不可判定）」，而不是「没发现问题=通过」。三类必须分开报：文件不存在、格式非法、后端根本观测不到该姿态（unobservable）。审计证据里同时记录该值是用户显式设置还是系统默认——默认值在未来版本可能变，把它当成用户意图是误判来源。

**落地判据**：任何「跳过检查」的路径都要留下 finding id，不许静默 continue；对无法观测的项写 `unobservable`，不写 `pass`。

**提升层**：工具（检查器契约）+ 工作流（审计证据分级）。
## r1153C · 规则版本对比只能单向前进：白名单只能等宽或更窄、黑名单只能等宽或更宽、必需布尔不得反转、有序项只能更严格、精确列表必须一致（来源：OpenClaw《Run and configure policy checks》`docs.openclaw.ai/cli/policy/running-checks.md` 5,205B 2026-12-07 r1153C 实拉；逐串命中 `allowlists must stay equal or narrower` / `denylists must stay equal or broader` / `required booleans must keep their value` / `ordered strings may only move toward the stricter end` / `exact lists must match` / `A top-level checked rule can satisfy a scoped baseline rule when it is equally or more restrictive`）

**做法**：把「改规则」当版本对比问题，而不是文本 diff。逐类判方向：允许清单变宽=放宽、拒绝清单变窄=放宽，两者都要拦；布尔开关只看是否保持；有序档位只允许往严格端走。作用域不同不算放宽——顶层同等或更严的规则可以满足下层的基线要求。

**落地判据**：review 权限/白名单改动时，先问「这条改动让哪类集合变宽了」，再谈具体值；只比较条目增删会漏掉「同名同值但作用域被缩小」这类隐性放宽。

**提升层**：工作流（规则评审判据）+ 可复用 Skill（策略对比）。

## r1154C · API key 是「一个人的身份拷贝」不是「一份权限范围」：key 继承创建者全部权限，env 单 key 模式等于全站超管（来源：Langflow《API keys and authentication》`docs.langflow.org/api-keys-and-authentication` 1.13.x 2026-12-07 r1154C 实拉；逐串命中 `A Langflow API key adopts the privileges of the user who created it` / `including access to your flows, components, and Langflow database` / `In single-user environments, you are always a superuser` / `Superusers can only run their own flows` / `only a single API key can be used for the deployment` / `successful authentication grants superuser privileges` / `not multi-user environments`）

**做法**：发 key 前先决定"这个 key 代表谁"，而不是"这个 key 能干什么"。

- **权限跟着创建者走**：key 拿到的是创建者的全部权限（含其 flow、组件与数据库），没有独立的 scope 概念。单用户部署里创建者恒为 superuser，所以任何 key 都是超管。
- **多用户下超管也不是万能的**：superuser 只能运行自己的 flow，不能跑别人的；因此"用超管 key 代跑所有用户的 flow"这条路本身不通。
- **`LANGFLOW_API_KEY_SOURCE=env` 是单租户模式**：整个部署只认一个 key，认证通过即 superuser，只适合 CI/单租户自动化，**不能用于多用户环境**——否则所有人共享同一身份，审计与隔离同时失效。

**判据**：① 要给某个调用方最小权限，先建一个低权账号、再用它的身份发 key；不要指望"给 key 限 scope"；② 看到 env 单 key 模式就检查部署是不是单租户，答不上来就别开；③ 排障"为什么这个 key 能删别人的东西"时，先查它属于谁，而不是查角色配置。

**提升层**：治理（凭证即身份）/ 工具（key 发放与隔离）。

## r1155A-3 · 审批门放哪决定控制流形状：流程级 gate 会分叉，工具级 gate 只在调用点暂停（来源：Langflow《Human-in-the-Loop》`docs.langflow.org/human-in-the-loop` 2026-12-07 r1155A 实拉；逐串命中 `pauses a flow, creates a checkpoint, and waits for a human decision` / `resumes from the checkpoint using the selected branch` / `The previously completed steps are not executed again` / `one output branch per configured User Action` / `pauses when the agent tries to call that tool, but doesn't add a branch`）

- **★流程级 Human Input = 检查点 + 每个动作一条分支**：暂停时建 checkpoint，Approve/Reject 各自是一条输出分支，恢复时**已完成的步骤不重跑**。⇒ 适合"决策改变后续路径"（批准→提交，拒绝→退回修改），因为分支本身就是决策的落地。
- **★工具级 Requires approval = 单点闸门，不加分支**：只在该工具被调用前暂停，批准后原调用继续；控制流形状不变。⇒ 适合"路径不变、只问这次能不能做"（这条 git commit 要不要放行）。
- **★判据**：需要"批准后走 A、拒绝后走 B"→流程级；只需要"这次调用放不放行"→工具级。把工具级硬做成流程级会平白多出分支与合并；把流程级降成工具级则拒绝后无路可走。**提升层**：工作流（审批布点）/ 工具（HITL 组件选型）。
