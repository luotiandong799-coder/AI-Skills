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

### r1052B · 自动发现的配置只能拿到"无害子集"：仓库里的配置文件不得成为提权入口（来源：agent-browser.dev/security 604,278B / `c40667beeb0e`，2026-12-03 r1052B 本轮实拉；逐串命中 `Project config trust`（`The auto-discovered ./agent-browser.json accepts only headed, json, debug, userAgent, ... Other runtime keys, including extensions, initScripts, state, trust, policy, session, connection, and path settings, are ignored with a warning`））

- **★"自动发现"和"显式加载"必须是两个信任级**：从工作目录自动读到的 `./agent-browser.json`（可能来自别人的仓库）只放行**外观/输出类**键；`initScripts`、`extensions`、`state`、`policy`、`session`、`connection`、`path` 一律忽略并告警。→ 判据：**自动加载的配置只能影响"看起来怎样"，不能影响"执行什么"**；能注入脚本、扩展、连接目标、路径的键，只能来自用户显式指定（`--config` / 环境变量）的可信文件。
- **★忽略要"可见地忽略"**：不是静默丢弃，而是打 warning。→ 判据：**被拒绝的配置项要出现在日志/响应里**，否则用户以为自己配的功能生效了。

### r1054B · 外部内容边界要带"不可预测 nonce"，而且只能算纵深防御（来源：agent-browser.dev/security 23,788B / `20e4cfe4ac9f`，2026-12-03 r1054B 本轮 `.md` 实拉；逐串命中 `Content boundary markers (--content-boundaries)` / `the per-process CSPRNG nonce makes this impractical to predict` / `Content boundaries are defense-in-depth` / `A sufficiently capable adversarial page could attempt to mimic the boundary format`）

- **★边界标记必须是"随机不可猜"的，不能是固定字符串**：页面内容用 `--content-boundaries` 包裹时，标记内含**进程级 CSPRNG nonce**——恶意页可以照着格式伪造 `<page_content>`，但猜不到 nonce。→ 判据：**凡是"用标记区分可信/不可信"的方案，先问标记可不可预测**；固定标签（`<document>`、`===END===`）只能防误读，防不了伪造。
- **★边界只是纵深防御的一层，要照实标注**：原文明确它是 defense-in-depth，依赖编排层尊重结构标记；能力足够强的对手仍可尝试模仿格式（nonce 让其不现实）。→ 判据：**不要把"打了边界"当作"内容已隔离"**；真正的隔离是"读不可信内容的模型没有工具权限"，边界标记只降低误判概率。

### r1054C · 外部扩展的错误按"出口"分级脱敏：对外一条 ≤240 字符的干净消息，对内保留原文（来源：agent-browser.dev/plugins.md 14,198B / `6008e10ffd46`；逐串命中 `reads one JSON request from stdin and writes one JSON response to stdout` / `omits plugin response error text and unsupported protocol values from diagnostics` / `at most 240 characters with no control, bidi, or line-separator characters` / `Raw \`error\` text and plugin stderr stay redacted` / `does not sandbox them`）

- **★插件是"单请求单响应"的本地可执行文件，能力必须自报**：stdin 读一个 JSON 请求、stdout 写一个 JSON 响应；manifest 声明 capabilities，没有 manifest 时必须显式 `--capability`，**不按 README 猜它能干什么**。→ 判据：**引入外部扩展先让它自报能力面，再决定给不给它位置**；"装上了"不等于"知道它能碰什么"。
- **★什么放核心、什么做成插件，分界线是"变更速度 + 依赖面"**：验证码、云浏览器、vault、厂商登录这类带第三方 API/凭据/快速变化对抗的，放插件；浏览器驱动这类稳定原语留核心。→ 判据：**每加一个依赖就问"它多久变一次、坏了会不会拖垮核心"**；答案越不稳定，越该隔离在进程边界外。

### r1055A · 回放文件不是第二个凭据库：只存占位符，秘密值一律打码（来源：agent-browser.dev/network 30,752B / `5c9b0d2051d8`，2026-12-03 r1055A 实拉；逐串命中 `It never saves cookies, authorization, or token and CSRF headers. Each run reads cookies from the live session` / `A value typed into a secret field is stored as {{secret}} and listed in redactedSteps` / `Values shorter than three characters are still params but are not replaced inside request URLs and bodies` / `Any request that carried the value ... is dropped from the flow` / `a credential query parameter, such as token, access_token, csrf, auth, apikey, signature or password` / `pagination cursors like pageToken are kept`）

- **★认证材料不进回放文件，只从活会话取**：保存的流程**从不写 cookie、`authorization`、token 与 CSRF 头**，每次运行读当前浏览器的 cookie。→ 判据：**回放文件能否被单独拿走复用**——能，就说明它把凭据复制了一份；"为了方便离线跑"而存 auth 头是红线。
- **★输入值只有两种归宿：参数占位符或打码**：`fill/type/inserttext` 的每个值要么变成命名 param（文件里只留 `{{name}}`，运行时 `--param` 传入），要么进 `redactedSteps`；密钥字段判定不只看 `type=password`，还包括 `autocomplete` 的 `current-password/new-password/one-time-code/cc-*`，以及 name/id/label/placeholder/aria-label 含 `pass/secret/otp/pin/cvv/card`。→ 判据：**"字段没标 password 就不算密码"是漏判**——按语义信号多路判定。

### r1055B · 页面自报的工具目录：按 origin 分流，发现不等于授权（来源：agent-browser.dev/webmcp 7,319B / `9d9698dda7d7`，2026-12-03 r1055B 实拉；逐串命中 `[cross-origin <origin>] when the tool comes from an embedded frame on another origin` / `Before invoking a cross-origin tool, confirm that its origin matches the user's task` / `Discovery does not execute tools or grant authority` / `A one-time status: "ready" update with tools: [] clears previously advertised tools` / `status: "unavailable" invalidates them when observation fails` / `These labels are provenance cues, not a prompt-injection security boundary`）

- **★工具按"注册帧的 origin"分流，跨域工具要单独过任务匹配**：同源工具可直接用，`[cross-origin …]` 来自嵌入帧的工具**必须先确认其 origin 与用户任务一致**；同名的多帧工具要用 frame id 消歧。→ 判据：**"页面上有这个工具"不等于"这个任务该用它"**——来源不同就是另一个信任域。
- **★发现（discovery）零授权**：列举工具不执行、不授予权限；`readOnlyHint`/`untrustedContentHint` 之类页面自述不能绕过宿主的确认策略；域名过滤只限制可见 origin 与执行，不替代隔离。→ 判据：**目录是"候选清单"不是"能力凭证"**；看到工具就自动调用=把页面文本提升成了指令。

### r1055C · CDP 鉴权头只发"命令点名的端点"：跳过就丢弃，https 目标不降级明文（来源：agent-browser.dev/cdp-mode 12,336B / `079255223e50`，2026-12-03 r1055C 实拉；逐串命中 `Headers go only to the endpoint they were given for` / `AGENT_BROWSER_CDP_HEADERS follows AGENT_BROWSER_CDP` / `If the endpoint a command names is skipped because the session stays attached to another, its headers are dropped rather than sent to the attached endpoint` / `For an https:// CDP URL, discovery keeps the encryption of the input ... there is no fallback to an unencrypted scheme` / `Only pass --cdp-headers with http:// or ws:// targets on networks you trust`）

- **★鉴权头的生命周期绑定"它被给的那个端点"**：`--cdp-headers` 只发给同一条命令点名的端点；环境变量版本跟随 `AGENT_BROWSER_CDP`；**若命令指定端点被跳过（会话已连别处），头被丢弃，绝不转发给已连端点**。→ 判据：**"连接没切过去但头发出去了"是最隐蔽的凭据外泄**——头与会话必须同源，不能"顺手复用"。
- **★加密按输入保持，不静默回退**：`https://` 的 CDP URL 发现与握手都走 `https/wss`，没有明文回退；`http/ws` 才需要额外信任前提。→ 判据：**"连不上就降级"是安全反模式**——降级必须由人显式决定，不能由重试逻辑决定。

### r1056A · 动作策略按"定位器 + 动作"双检查，策略装载失败一律全阻（来源：agent-browser.dev/security 23,788B / `20e4cfe4ac9f`，2026-12-03 r1056A 本轮实拉；逐串命中 `A find command is checked as two actions` / `A command that loads a URL before it reads the page is checked as navigate too: a11y <url>, vitals <url>, and diff url` / `A missing or invalid policy file blocks every command until it is fixed` / `an empty allow list falls back to default` / `Pending confirmations auto-deny after 60 seconds`）

- **★组合命令要拆成"零件级"检查**：`find role button click` 被算作两次判定——定位器（`getbyrole/getbytext/getbylabel/getbyplaceholder/getbyalttext/getbytitle/getbytestid/nth`）加其上的动作（`click/fill/check/hover/gettext`）。→ 判据：**只按整条命令名做白名单，会被 `find … click` 这类组合绕过**；策略必须覆盖"动词的每个组成部分"。
- **★"读页面"也可能先导航**：`a11y <url>`、`vitals <url>`、`diff url` 在读取前会加载 URL，因此同时按 `navigate` 检查。→ 判据：**分类要按"实际副作用"而非命令字面**；名字像 read 的命令也可能发起导航。

### r1056B · "添加插件"本身就是一次执行：manifest 探针先跑一遍代码，来源形态决定你拿到的是什么（来源：agent-browser.dev/plugins 14,198B / `6008e10ffd46`，2026-12-03 r1056B 本轮实拉；逐串命中 `During add, agent-browser runs the package once and asks for plugin.manifest` / `name → npm package` / `@scope/name → scoped npm package` / `owner/repo → GitHub repository` / `--project` to write ./agent-browser.json instead (only used with --config)`）

- **★安装动作会执行代码，审查必须发生在 add 之前**：`plugin add <ref>` 解析引用后**会把包跑一次**，向它要 `plugin.manifest`；没有 manifest 才退回手工 `--capability ... --no-manifest`。→ 判据：**"先装上再说"在插件体系里等于先执行一次陌生代码**——装前确认包名、发布者、版本，必要时在隔离环境里先跑；不要把 add 当纯配置写入。
- **★引用形态决定信任面**：裸名=**npm 包**、`@scope/name`=**作用域 npm 包**、`owner/repo`=**GitHub 仓库**。→ 判据：**同名不同源是抢注的入口**——写清"我要的是 npm 还是 GitHub"，核对 owner；只在文档里写裸名，等于把来源交给解析规则。

### r1057B · 切到外部浏览器时必须剥离"本地启动凭据"：attach 模式忽略启动设置，继承值一律丢弃（来源：agent-browser.dev/sessions 22,924B / `3115c1249cfd`，2026-12-03 r1057B 本轮 `.md` 重新实拉；逐串命中 `are ignored for a session attached over --cdp, --auto-connect or a provider` / `appear in lifecycle.settings.changes with effect: "ignored"` / `Values of the sensitive ones (--state, --profile, --extension, --proxy and its credentials, --executable-path, --args) inherited from before the switch are dropped` / `a state file or proxy credentials from a local launch are never applied to an external browser` / `An empty --provider resets a provider session to a local launch` / `--cdp-headers values are credentials of an endpoint, not a target, and go only to the endpoint they were given for`）

- **★连接的瞬间是"信任边界切换"，不是"参数继续沿用"**：一旦会话挂到 `--cdp` / `--auto-connect` / provider 上，`--profile`、`--args`、`--executable-path`、`--extension`、`--proxy`、`--state` 这类**只描述"本地自启浏览器"的设置全部被忽略**，在 `lifecycle.settings.changes` 里标 `effect: "ignored"`。→ 判据：**别指望"先本地调好再连远端"把配置带过去**；要按目标浏览器重新声明它能接受的设置，读 `effect` 确认是真生效还是被忽略。
- **★切换前继承的敏感值会被主动丢弃，这是防泄漏而不是不便**：`--state`、`--profile`、`--extension`、`--proxy`（含其凭据）、`--executable-path`、`--args` 在切换后**不再沿用**，原文明确目的是"本地启动的状态文件或代理凭据永远不会被应用到外部浏览器"。→ 判据：**跨环境切换必须默认"凭据不跟随"**；如果业务确实需要，应在目标侧用目标侧的方式重新提供，而不是让旧值静默漂过去。

### r1058B · 仓库里的项目配置是不可信输入：自动发现只认 12 个良性键，其余"忽略并告警"（来源：agent-browser.dev/configuration 27,797B / `bccd2f9fb2ee`，2026-12-03 r1058B 本轮 `.md` 实拉；逐串命中 `The auto-discovered ./agent-browser.json accepts only headed, json, debug, userAgent, hideScrollbars, annotate, colorScheme, maxOutput, screenshotQuality, screenshotFormat, and idleTimeout` / `Other runtime keys, including extensions, initScripts, state, trust, policy, session, connection, and path settings, are ignored with a warning` / `The $schema metadata key is ignored silently` / `Put advanced settings in ~/.agent-browser/config.json or load a trusted file with --config`）

- **★配置分层要写死优先级，且"就近文件"必须降权**：四级为 `~/.agent-browser/config.json`（最低）< `./agent-browser.json`（项目）< `AGENT_BROWSER_*` 环境变量 < CLI flags（最高）。→ 判据：**"项目里有个配置文件"不等于它该有全部权限**——工作目录可能来自 clone/下载，层级越高越可信，不能反过来。
- **★自动发现的项目配置只允许"良性展示键"**：仅 11 个（headed/json/debug/userAgent/hideScrollbars/annotate/colorScheme/maxOutput/screenshotQuality/screenshotFormat/idleTimeout）；`extensions`、`initScripts`、`state`、`trust`、`policy`、`session`、`connection`、路径类设置**一律忽略并告警**；`$schema` 静默忽略。→ 判据：**能被仓库文件改写的只应是"看起来怎样"，不能是"加载什么代码/复用哪份状态/连到哪里"**；`initScripts`/`extensions` 这类等于任意代码执行入口，必须走用户级或显式 `--config`。

### r1058C · 安全告警要"只提醒不阻塞"，且它的静默条件必须写清（来源：agent-browser.dev/security 23,788B / `20e4cfe4ac9f`，2026-12-03 r1058C 本轮 `.md` 实拉；逐串命中 `reads the browser version and compares it with the Stable Channel Update for Desktop posts on the Chrome Releases blog` / `the command response includes a warning with the CVE count and up to three IDs` / `The warning appears once per browser version in each session. It never blocks a command` / `If the blog cannot be reached within a few seconds, or no CVEs are listed for later releases, nothing is shown` / `a proxy that requires a custom CA blocks it and no warning appears` / `Cloud provider sessions are not checked` / `AGENT_BROWSER_NO_VERSION_CHECK=1`）

- **★版本安全告警是"带 CVE 计数的 warning"，不是门禁**：把驱动中的 Chrome/Chromium/HeadlessChrome 版本与 Chrome Releases 的 Stable 公告比对，落后且后续版本修过 CVE 时在响应里给 `warning`（计数 + 最多 3 个 ID）；**每会话每个版本只出现一次，且从不阻塞命令**。→ 判据：**"没有 warning"不等于"版本安全"**——它只是没到提醒条件；把告警当审批门或当通过证书都错。
- **★静默有四种条件，排障时要能分辨"没查到"与"没问题"**：博客几秒内不可达、后续版本未列 CVE、自定义 CA 代理挡住请求、cloud provider 会话不检查（非 Chrome 系产品也不查）。→ 判据：**在需要版本合规证据的场景，不能依赖这条 warning 的存在性**；要么显式记录关闭原因，要么用独立清单核对。

### r1059A · 插件故障信息分级脱敏：只放行"可公开的一句话"（来源：agent-browser.dev/plugins 14,198B / `6008e10ffd46`，2026-12-03 r1059A 实拉；逐串命中 `omit plugin response error text` / `may opt in to one public message with userMessage` / `at most 240 characters with no control, bidi, or line-separator characters` / `Raw error text and plugin stderr stay redacted` / `Generic plugin run keeps plugin error text` / `Only stdout is parsed`）

- **★核心集成默认抹掉插件的错误原文**：`credential.resolve` / `browser.launch` / `launch.mutate` 的诊断不含插件 `error` 文本与不支持的协议值；插件只能主动用 `userMessage` 放行**一条**公开消息——trim 后非空、≤240 字符、无控制/双向/行分隔符。→ 判据：**故障信息要按"给谁看"分级**，插件不该能把任意文本注入宿主错误流。
- **★同一插件在不同入口的可见度不同**：`plugin run` 是开发者命令，保留详细错误；核心路径只给脱敏结论。→ 判据：**排障去 `plugin run`，不要把详细错误硬塞回核心路径**，否则凭据/内部路径会漏进用户可见输出。

### r1059B · 会话设置的"生效语义"与安全设置的落盘：隔离不能因重启而丢（来源：agent-browser.dev/sessions 22,924B / `3115c1249cfd`，2026-12-03 r1059B 实拉；逐串命中 `A setting you omit keeps its running value` / `A setting equal to the running value does nothing` / `apply in place` / `relaunch the browser` / `lifecycle.settings.changes` / `written before a new value takes effect` / `idle expiry, a crash, a kill or an upgrade does not silently drop containment` / `the daemon refuses to start and names the file` / `which stays installed after a failed launch so containment is never widened`）

- **★设置变更分三类，先判"这条属于哪类"再改**：省略=保持运行值；与运行值相同=**空操作**（每条命令都带同一个 `--profile` 不会反复重启）；超时/`--action-policy`/`--confirm-actions`/`--no-auto-dialog`/pin **就地生效**；`--profile`/`--args`/`--headed`/`--proxy`/`--state`/`--allowed-domains` 会**重启浏览器但 daemon 不重启**。→ 判据：**"改了参数没反应"先看它是否属于就地生效类**，别急着重启整个会话。
- **★每次变更都要能审计**：生效的变更逐条打 stderr，JSON 里 `lifecycle.settings.changes` 标 `applied: true/false`；启动失败时保留旧的 launch 设置。→ 判据：**"以为设上了"是配置类事故的主因**——以 `changes` 为准，不以命令退出码为准。

### r1059C · 预览端点的准入是"同源 + 回环"，不是"有端口就能连"（来源：agent-browser.dev/streaming 12,743B / `73f62007a22c`，2026-12-03 r1059C 实拉；逐串命中 `The Origin must have the same host and port as the Host the client connected to` / `that host must be localhost, 127.0.0.1 or [::1]` / `a file:// page (browsers send Origin: null) ... get a 403` / `a proxy that rewrites Host to the stream address fails the check` / `Sec-Fetch-Site: cross-site` / `Anything else gets a 403 with no CORS headers`）

- **★WebSocket 升级要过"Origin == Host 且 Host 是回环"双条件**：`Origin` 的 host:port 必须与客户端连接的 `Host` 一致，且该 host 只能是 `localhost`/`127.0.0.1`/`[::1]`（服务端本身只听 127.0.0.1）；`file://` 页面的 `Origin: null`、其他端口、其他 origin 一律 **403**。→ 判据：**"端口开着"不等于"谁都能连"**；本机任意网页都别想静默接管浏览器画面与输入。
- **★反代必须保留原始 Host，改写 Host 等于自断通路**：自定义 viewer 只有在其页面与 WebSocket 同 authority 时才能用；把 `Host` 改写成流地址的反代会过不了校验。→ 判据：**代理要转发原 Host，不是重写成后端地址**；改了就表现为 403，而不是"连上了但没画面"。

### r1060B · 告警必须走带外通道，不能让页面控制的 JSON 伪造（来源：agent-browser.dev/changelog 100,569B / `951ab4c7a03c`（v0.44.0 Security 条目），2026-12-03 r1060B 实拉；逐串命中 `Daemon warnings travel out of band, so page-controlled JSON can no longer forge postActionWarning or sessionSetupWarning` / `MCP tool arguments can no longer be read as global CLI flags` / `flag-shaped values in fields that are not passed literally are refused`）

- **★daemon 告警与动作结果必须分通道**：`postActionWarning` / `sessionSetupWarning` 这类字段若和页面返回的 JSON 混在同一响应体里，恶意页面可以伪造"操作成功但有警告"来误导上层。现在告警带外传输，页面数据无法写入该字段。→ 判据：**任何"可信状态字段"都不能由不可信内容所在的同一通道承载**；设计输出协议时，把 status/warning/error 放独立信封，页面内容只进 data。
- **★MCP 工具参数不能被解析成全局 CLI flag**：历史实现把工具参数拼回命令行，攻击者可在字段值里塞 `--config`、`--allowed-domains` 之类改变宿主策略；现在 flag 形状的值在非字面传递字段中直接拒绝。→ 判据：**"参数透传"等于把工具调用降级成命令注入**；工具层必须做类型化字段白名单，拒绝以 `-` 开头的策略型值。

### r1060C · 参数化的硬保证：值永不落地，密钥按"信号 + 编码 + 位置"三重擦除（来源：agent-browser.dev/network 30,752B / `5c9b0d2051d8`（Saved flows → Params / Redaction），2026-12-03 r1060C 实拉；逐串命中 `a step never stores it as a literal` / `with source: typed` / `The step keeps a {{name}} placeholder and the file keeps no copy of the value` / `secret fields are redacted whatever their length` / `Any request that carried the value, as is or form-encoded, percent-encoded or JSON-escaped, is dropped` / `A value is encoded for where it lands`）

- **★录制的输入一律变参数，文件里不留字面值**：键入值成为 `{{name}}`，来源标注 `typed`（用户输入）/ `query`（URL 查询值）/ `response`（从先前响应里取的 id 或 session key）；复用必须显式传参。短于 3 字符的值仍是参数，但**不在 URL/body 里替换**以免误伤无关文本；secret 字段不受长度限制一律脱敏。→ 判据：**"模板里没有密码"要靠结构保证，不靠人记得删**；参数化顺带让同一流程可换城市/关键词复用。
- **★密钥识别看字段信号，不看字段名是否显眼**：`type=password`、`autocomplete=current-password/new-password/one-time-code/cc-*`，以及 name/id/label/placeholder/aria-label/selector 中含 `pass/secret/otp/pin/cvv/card` 都算 secret；粘贴进 secret 字段的整段内容也按 secret 处理。→ 判据：**无 label 的输入框也要覆盖**——读的是字段自身属性，不只是命令文本。

### r1061A · 归属不明的历史登录态：保留、核实、移出托管目录，绝不"按最新/按像的"加载（来源：agent-browser.dev/sessions 22,924B / `3115c1249cfd`，2026-12-03 r1061A 本轮 `.md` 实拉；逐串命中 `Preserve the files, including any backups` / `Verify each file's owner from your own records. If you cannot confirm ownership, keep the file preserved and do not load it.` / `Move each reported ambiguous file to a secure location outside the managed sessions directory` / `Keep its filename and suffix, including .json.enc or .json.enc.previous` / `Encrypted files require the original AGENT_BROWSER_ENCRYPTION_KEY in the daemon's environment` / `display suggests ... could not be confirmed` / `reports it rather than picking one`）

- **★"看起来像我的"不是归属证据**：当历史状态文件无法唯一对应到当前会话（旧的默认命名、多份备份、display 只能"暗示"），工具**报告而不挑一个**；处置顺序写死：① 原样保留文件和备份；② 用自己的记录核对每个文件属主，**核不实就不加载**；③ 把每个被报为 ambiguous 的文件移到托管目录之外的安全位置；④ 确认属主后才 `state load <path>` 显式加载。→ 判据：**登录态是凭据不是缓存**——自动挑一个等于把别人的账号登进你的会话；"先保留"永远优于"先清理"。
- **★移动时必须保留原文件名与后缀**：`.json.enc` 与 `.json.enc.previous` 的后缀是解密/回滚语义的一部分，改名会让加密文件再也读不出来；加密状态还依赖 daemon 环境里的**原始** `AGENT_BROWSER_ENCRYPTION_KEY`，换 key 等于把文件作废。→ 判据：**迁移加密状态要"文件 + 后缀 + 原 key"三件套一起保留**；只搬文件不搬 key 是最常见的"备份了但恢复不了"。

### r1061B · 本地预览端口不是鉴权边界：Origin/Host 校验只挡浏览器，不带 Origin 的客户端一路放行（来源：agent-browser.dev/streaming 12,743B / `73f62007a22c`，2026-12-03 r1061B 本轮 `.md` 实拉；逐串命中 `The Origin must have the same host and port as the Host the client connected to, and that host must be localhost, 127.0.0.1 or [::1]` / `a file:// page (browsers send Origin: null) and any other origin get a 403` / `a proxy that rewrites Host to the stream address fails the check` / `Clients that send no Origin header, such as a server-side WebSocket client, are not restricted` / `Requests marked Sec-Fetch-Site: cross-site or same-site are refused` / `Anything else gets a 403 with no CORS headers`）

- **★这层校验的威胁模型是"别的网页来连"，不是"本机别的进程来连"**：WebSocket 升级要求 `Origin` 的 host+port 与 `Host` 一致，且 host 只能是 `localhost`/`127.0.0.1`/`[::1]`；`file://` 页面（`Origin: null`）与非回环源一律 403；反代改写 `Host` 会失败。但**不带 `Origin` 的服务端客户端不受限**。→ 判据：**回环 + Origin 校验只防 CSRF/DNS-rebinding 类浏览器越权，不构成认证**；把本地端口当"只有我能连"是错的，同机任意进程都能连。
- **★HTTP API 的同源规则更细，且拒绝时不带 CORS 头**：`GET` 需要同源 `Origin`/`Referer`，或两者都无且 `Host` 为回环；`POST`/`OPTIONS` 必须带匹配回环 `Host` 的同源 `Origin`/`Referer`；`Sec-Fetch-Site: cross-site|same-site` 直接拒；其余 403 且**不返回 CORS 头**（别的源读不到响应）。→ 判据：**"浏览器打不开"与"别人读不到"是两件事**——无 CORS 头是防读取，403 是防调用，验收要分别断言。

### r1061C · 凭据送进登录态时的四条最小暴露面：stdin 不进 argv、列表/详情不回显、provider 一次性不落盘、字段被替换就失败（来源：agent-browser.dev/commands 75,000B 量级 / 本节逐串取自 `## Auth vault` 段，2026-12-03 r1061C 本轮 `.md` 实拉；逐串命中 `--password-stdin: read password from stdin (recommended to avoid shell history exposure)` / `auth list  # List saved profiles (names and URLs only)` / `auth show <name>  # Show profile metadata (no passwords)` / `Credential provider plugins run out-of-process over the agent-browser.plugin.v1 stdio JSON protocol` / `They return credentials to the daemon for a single login and agent-browser does not save those credentials locally` / `If a selected credential field is replaced or redirects focus before entry, the command fails without submitting`）

- **★密码只走 stdin，不进命令行**：`--password <pass>` 存在但官方把 `--password-stdin` 标为推荐，理由是 **shell history 暴露**。→ 判据：**argv 是公开面**（history、`ps`、进程审计、CI 日志都会留），凭据类参数一律走 stdin/文件描述符/环境注入；"本地跑一下无所谓"是把长期凭据写进永久历史。
- **★列举与详情按"够用就好"分两级，任何路径都不回显密码**：`auth list` 只给**名字与 URL**，`auth show` 只给**元数据（明确 no passwords）**。→ 判据：**凭据库的读接口要按用途裁剪字段**——"列个账号"不需要 secret；能一次导出全量 secret 的接口，等于把整库的泄露面开到一次误操作。

### r1063A · 恢复键是文件名的一部分：字符集即注入面，路径穿越在入口就被拒（来源：同上 `agent-browser.dev/sessions`；逐串命中 `Session and restore names accept Unicode letters and numbers, hyphens, and underscores only` / `café-東京_7 is valid, while my session is rejected because it contains a space` / `agent-browser --session "../bad" --restore open example.com    # path traversal` / `agent-browser --session "foo/bar" ... # slashes` / `agent-browser session id --scope worktree --prefix my-project`）

- **★会话名/恢复键只允许 Unicode 字母、数字、`-`、`_`**：空格、斜杠、`..` 一律拒绝，官方直接把 `../bad` 标成 path traversal。→ 判据：**任何会进文件名的用户输入都要用白名单字符集**，而不是"过滤掉几个危险字符"；状态文件按 `v2@.<restore-key>.<session-id>.json` 命名，键里一个斜杠就能改写入目录。
- **★键要"生成"而不是"手拼"**：用 `session id --scope worktree --prefix <name>` 产出稳定键，作用域绑到工作树，避免同名项目互相覆盖。→ 判据：**稳定标识由工具生成、调用方只提供人类可读前缀**；手拼字符串是路径穿越与碰撞的共同来源。

### r1064B · 旁路观测服务的边界默认是"本机"：跨机必须显式 origin、非法配置直接拒启（来源：agent-browser.dev/dashboard.md 7,244B / `247f50da643f`，2026-12-03 r1064B `.md` 实拉；逐串命中 `Local loopback origins are allowed automatically over IPv4 and IPv6 without an access token` / `use a comma-separated list of exact origins with --allowed-origins` / `this lets the dashboard reject cross-origin requests and DNS-rebinding attacks` / `Every configured origin must be valid, and custom ports must be integers from 1 to 65535. Unknown options, missing values, invalid ports, and malformed origins fail without starting the server` / `The command prints private tokenized access URLs only for external origins` / `Its unguessable token stays in the initial URL fragment, then the browser stores it in a Secure, host-bound, same-site cookie` / `the external token is never written to a loopback cookie` / `Configure the reverse proxy to redact cookies from logs` / `the server proxies per-session tabs, status, and stream traffic internally, so session ports do not need to be exposed`）

- **★默认只信回环**：IPv4/IPv6 的 localhost 自动放行且不要 token；一旦经反代或端口转发暴露，必须显式列出**精确 origin**（逗号分隔、端口 1–65535 整数）。→ 判据：**"能访问"和"被授权访问"必须分开**——靠 URL 猜不出边界，白名单要写死到 origin。
- **★配置错误要拒绝启动，不要"尽力启动"**：未知选项、缺值、端口非法、origin 畸形一律不启动。→ 判据：**安全配置的解析失败必须 fail-closed**；带着半个白名单跑起来，比不跑更危险。

### r1064C · 三类"写别人文件"的加固姿势：凭据文件防穿越、加密库强写先备份、不可信 XML 走安全解析器（来源：同上 `CLI-Anything/README.md` 变更记录；逐串命中 `Sketch CLI token-file handling was hardened against path traversal and symlink escapes (#304)` / `Rekordbox CLI merged (#252) with guarded SQLCipher write paths, backup-required forced writes` / `XML/SVG/ODF/MLT/MusicXML/CSL parsing now routes untrusted input through defusedxml (#296)`）

- **★存放 token 的路径必须同时挡"路径穿越"和"符号链接逃逸"**：只做 `..` 过滤不够，链接可以指向白名单目录之外。→ 判据：**校验要在解析后的真实路径上做**（先解析到最深已存在祖先，再比较根），与既有"绑定校验两次"同源。
- **★对加密数据库的写入要"带守卫 + 强制写必须先备份"**：路径受守卫，`--force` 类操作前先产备份。→ 判据：**强写是恢复手段不是常规路径**；没有备份的强制写入，失败一次就是数据丢失。

### r1124C · 交付物的凭据边界：桩进库、值走实例、单向同步、装到对目录（来源：LangFlow《Import and export flows》`docs.langflow.org/concepts-flows-import` + n8n《Push and pull》`docs.n8n.io/source-control-environments/using/push-pull/` + 《External secrets》`docs.n8n.io/external-secrets/` + Pipedream《Connected Accounts》`pipedream.com/docs/connected-accounts/` + SkillHub《安装与优先源配置》`skillhub.cn/install/skillhub.md` + SkillsMP 首页，2026-12-06 r1124C 逐站实拉；逐串命中 `If you enter the literal key into a component's API key field, then Save with my API keys exports the literal key value` / `exports only the variable name` / `Credential stubs - ID, name and type` / `n8n's implementation of source control is opinionated. It resolves merge conflicts for credentials and variables automatically. n8n can't detect conflicts on workflows` / `n8n pushes the current saved version, not the published version` / `Don't make edits on the production instance and push them` / `must use --dir ... otherwise ... won't be recognized` / `it does not certify that every skill is safe or high quality`）

- **★交付物只能带"凭据桩"，值必须留在实例侧**：LangFlow 导出时，字段里写的是**字面 key 就连值一起导出**，写成全局变量则**只导出变量名**；n8n 推 Git 只带 credential stub 的 `ID / name / type`。→ 判据：**"能不能安全分享"取决于字段里放的是值还是引用**——交付前逐个字段检查"这是引用还是明文"；导入端缺同名变量时，正确动作是补变量，不是把值填回去。→ **提升层**：工具 / 工作流（交付契约）。触发词：凭据桩、只导变量名、字面值泄露、导入补变量。
- **★跨环境的差异用"各接各的库"解决，不用"多份密钥文件"**：n8n 明确源控**不支持不同实例使用不同凭据**，官方给的路子是每个实例接不同的 external secrets vault / 项目环境（dev、prod 各一套 token）。→ 判据：**把 dev/prod 密钥写进同一份交付物，等于把两套权限绑在一起**——环境差异应落在实例配置，交付物只描述"需要哪些变量名"。→ **提升层**：工作流（环境治理）/ 工具。触发词：实例侧注入、一环境一 vault、变量名清单、不要多份密钥文件。

### r1125B · 脱敏是视图层，不是数据层：五条覆盖盲区与一条 fail-closed（来源：n8n《Execution data redaction》`docs.n8n.io/workflows/executions/execution-data-redaction/`，2026-12-06 r1125B 实拉；逐串命中 `n8n replaces the actual data payload ... with a redacted indicator` / `redaction doesn't encrypt or change execution data in the database` / `Redaction controls the visibility of execution data when users view executions` / `n8n fully redacts all output data for that node`）

- **★脱敏保的是"元数据"，删的是"载荷"**：开启后 status/timing/node names 仍可见，`item.json` 被替换为空对象、`item.binary` 被移除。判据：**脱敏只能回答"哪一步、多久、成没成"，回答不了"数据对不对"**——所以"开了脱敏"不等于"排障能力保留"，关键链路的正确性校验要另放（断言、计数、哈希）。
- **★错误信息也被脱敏，只剩错误类型 + HTTP 状态码**：`NodeApiError` 之类仍保留，message/stack 中的业务数据被抹掉。判据：**排障表要按"错误类型 × 状态码"建索引**，不能只靠人读 message；否则脱敏一开，历史经验全部失效。

### r1110A · 代码执行模式的隐私边界：中间结果默认不进上下文 + PII 令牌化往返（来源：anthropic.com/engineering/code-execution-with-mcp 5,535B，2026-12-05 实拉）

- **★中间结果默认留在执行环境**：agent 只看脚本显式写出的内容；这与直接调用工具、把每次返回值灌进上下文是两种默认值。→ 判据：先定"哪些字段允许进模型"，其余在执行环境内过滤/聚合/只回统计量（如"1 万行里 37 条 pending"）。
- **★PII 令牌化由客户端拦截，不靠模型自律**：MCP client 把 email/phone/name 换成 `[EMAIL_1]`/`[PHONE_1]`/`[NAME_1]`，模型只见令牌；令牌在另一次工具调用时由 client 查表还原，真实值全程不经模型。→ 判据：敏感字段的可见性由 client 决定；"提示词叮嘱模型别记 PII"不是控制。

### r1110B · 凭据绑定签发者：换授权服务器必须重新注册（来源：modelcontextprotocol.io/specification/2026-07-28/changelog 2,339B，2026-12-05 实拉）

- **★持久化凭据必须按 issuer 建档，禁止跨 AS 复用**：规范原文要求 clients **MUST** key persisted credentials by the issuer identifier、**MUST NOT** reuse them with a different authorization server、AS 变更时 **MUST** re-register。→ 判据：凭据存储的主键是 `issuer + client_id`，不是 `client_id`；把一套凭据指向新 AS，等于把身份交给不认识的签发者。
- **★授权响应要带 `iss`，兑换前必须比对**：AS **SHOULD** 按 RFC 9207 返回 `iss`；client **MUST** 在兑换授权码前校验 `iss` 与记录的 issuer 一致。→ 判据：不做这一步就会有 mix-up 攻击面——攻击者用自己的 AS 发码，client 拿受害者 AS 的凭据去兑换。

### r1111A · 征询分两路：表单只收非机密，机密必须走带外 URL（来源：modelcontextprotocol.io/specification/2026-07-28/client/elicitation 5,954B，2026-12-05 实拉）

- **★两种模式的数据暴露面不同**：form 模式的数据经 client 传输、可被 client 校验与展示；URL 模式只有 URL 本身进 client，其余数据不经 client。→ 判据：先定"这条信息 client 该不该看见"，再选模式；按"哪个好实现"选，等于把凭据路径交给实现便利性。
- **★机密字段硬禁止走表单**：servers **MUST NOT** 用 form 请求 passwords、API keys、access tokens、payment credentials；这类交互 **MUST** 用 URL 模式。一般联系方式（姓名、邮箱、用户名）不在硬禁之列，但仍须可复核、可拒绝。→ 判据：凡是"拿到就能授权/扣款"的值，一律 out-of-band；把 token 塞进表单，等于让它穿过模型上下文与日志。

### r1111B · 高危写盘别让模型直接写：决策与执行分离 + 乐观并发 + 有界损失（来源：docs.openclaw.ai/concepts/memory-architecture 7,281B / concepts/dreaming 5,429B，2026-12-05 实拉）

- **★模型只出操作决策，写入器在模型调用外执行**：整合轮返回 add/merge/supersede 这类**操作决策**，不是替换后的正文；写入器按 schema 校验后应用到现有文件，合并时血缘/来源行由代码转移，**模型不拥有来源记录**。→ 判据：提示注入可以操纵"决策"，但操纵不了执行器的校验、预算与并发检查；让模型直接产出整篇正文，等于把校验点全放在生成侧。
- **★乐观并发：内容哈希在原子替换前再校验一次**：构建整合输入时捕获目标文件内容哈希，真正 rename 前重新比对；期间被编辑器、另一会话改过则**本轮放弃重写**，改走 append 回退。→ 判据：纯文本文件无法要求所有编辑者共享锁，CAS + 回退是既不丢别人写入、又能自动化的唯一组合；只在开头校验等于没校验。

### r1246A · XS-Leaks 跨站泄漏：同源策略挡住「读内容」，没挡住「观察行为差异」——把跨域接口变成 1-bit oracle 逐字符拼出用户数据（SI · 2026-12-11 实拉，≥2 独立域一手交叉，3 独点；全文见 `references/r1246A_XSLeaks跨站泄漏.md`）

- **原理论证与 oracle 定义**（xsleaks.dev 官方 wiki 逐字）：`Cross-site leaks (aka XS-Leaks, XSLeaks) are a class of vulnerabilities derived from side-channels built into the web platform` / `The pieces of information used for an XS-Leak usually have a binary form and are referred to as "oracles"` / `infer sensitive information about users, such as their data in other web applications`；与 CSRF 的分工逐字 `instead of allowing other websites to perform actions on behalf of a user, XS-Leaks can be used to infer information about a user`。**根因逐字**：`Oftentimes applications are vulnerable to some cross-site information leaks without having done anything wrong`，浏览器层难根治因 `doing so would break existing websites`，故防御多是**站点 opt-in 的响应头**。→ 判据：**「同源策略 protecting 了我的数据」不等于「别人看不出我的数据」**；XS-Leaks 是读不到 body 但能观测 onload/onerror、frame 数、缓存命中、加载耗时这类行为差异。
- **XS-Search 四步与九类 oracle**（OWASP 速查表 + 微信安全长文逐字交叉）：① 定义 Hit/Miss（`<script>`/`Image` 的 onerror=404→Miss、onload=200→Hit，浏览器自动带 Cookie）；② 逐字符爆破（`?q=h`→Hit、`?q=ha`→Hit、`?q=hb`→Miss，_lock 已锁定前缀_）；③ 部分匹配歧义用「长字符串回退」优先取更长；④ 在**攻击者域**上下文外带结果。九向量=XS-Search / Error Events / Frame Counting(`window.length`) / Navigation 重定向链 / Cache Probing / ID Attribute / PostMessage 监听 / CORB/CORP 阻断差异 / Timing(clock·network·execution·connection pool)。→ 判据：**一次 oracle 只拿 1 bit，靠高频相似请求拼全串**；看到 `?search=` 这类 query endpoint 要自问「每天几十万次相似请求会漏什么」。

## r1251C-2 · 安全发现的四段契约与三分裁决：写"攻击路径"不写"有风险"，判不了就标 conditional（来源：GitHub `cloudflare/security-audit-skill`·README，2026-12-12 实拉；逐串命中 `Holds if`=0 / `primitives` 仅 skills-security-check 3 次且异义 / `second check`=3 且异义）

- **★ 一条 finding 必须自带五段**：攻击者是谁、**穿过代码的路径**、缺失的是哪个控制、影响是什么、怎么修。写"存在注入风险"是结论不是发现；没有路径就没有可核实性，也修不准。
- **★ 每条都要过"独立第二检查"**，并由它给裁决：`confirmed` / `unclear`（标出来，不硬判）。**发现者永不自查**——自查只会重复自己的假设。
- **★ 支持条件不在仓库内时，写 `conditional` + `Holds if: …`**：严重度按"该条件对攻击者有利"来定，并显式写出它依赖的那个外部事实；不要把外部未知压成一个假装确定的等级。
- **★ `primitives` 单独一类**：真实弱点但**需要另一个缺陷配合才成害**（如能读到密文 + 能拿到密钥）。链式 pass 专门找这种配对；把它混进普通 findings，严重度会算错。
- **★ 只归 owner 的"facts"单列**：只有仓库外的代码或配置能回答的问题，写成"事实 + 位置"，交回负责人；补到答案（或把那个仓库也给 agent）后**重跑 cross-unit pass**，不要靠猜补齐。
- **★ 被驳回的也要列**：`refuted` 与 `not security` 连同理由一起进报告——这是"检查检查者"的入口；只列命中项的报告无法验证漏报与误报。
- **★ 定性先于行动**：这类审计默认**不跑代码**，findings 是"强线索"而非证明；实测多数 high 为真、约一半 medium/low 是噪声或夸大 → 先确认再动手，且报告与基线默认私有（里面全是未修缺陷）。

**分工**：本条管"发现怎么写、怎么裁决、怎么交回"，不重复 `skills-security-check` 的扫描项与 `wb-artifact-verification` 的交付物门禁。**提升层**：工作流层（审计报告契约）+ 模型层（严重度定级与条件化表述）。**触发词**：安全发现、findings、误报裁决、攻击路径、conditional、primitive、threat model。

## r1257C-1 · hands not keys

- 目标=密码根本不进上下文（agent 只发“登录某账号”，密码/TOTP 由本地保险箱盲填；令牌以 [REDACTED] 回填快照；流式输出脱敏）；权限按账号三档 autonomous/read-only/paused + 每账号独立 profile + 全局急停；policy.yaml 哈希锁进 OS Keychain；audit.jsonl 只记元数据。判据：密钥贴进对话即泄漏路径；可被 agent 改的权限文件=没有权限。提升层：工具/工作流/可复用Skill。触发词：零明文、盲登录、TOTP 盲填、账号 bay、三档权限、policy SHA-256。

## r1258C-1 · 审批两层与门

免审批=请求侧 tools.exec.* 与主机侧 approvals 文档同时放开；有效策略压过后端 bypassPermissions；任何模式无脚本预检，命令原文即唯一依据；break-glass 也要两层同放；先用 cautious/deny-all 预置再逐项放开。提升层：工作流/可复用 Skill。触发词：两层策略、无脚本预检。

## r1259A-2 · allowed-tools 是本回合临时免审批而非白名单，仓库技能可自授权

- 见 `SKILL.md` 同名小节；要点：allowed-tools 是本回合临时免审批而非白名单，仓库技能可自授权。

## r1260A-1 · deny 规则按名字形态传播，allow 不是白名单
别名/未限定名/同步前缀三种 deny 规则的连带封禁范围；allow 规则只跳过确认不限制其它技能；权限规则与设置项两套名字匹配口径不同。

## r1260B-3 · 执行数据可见性随凭据权限传播，含子工作流与 API/MCP
用了你无权凭据的执行对你隐藏数据只留状态耗时；子工作流用该凭据会把隐藏传染给父级；API 与 MCP 读取同规则；脱敏与权限隐藏是两件事。

## r1052B · 自动发现的配置只能拿到"无害子集"：仓库里的配置文件不得成为提权入口（来源：agent-browser.dev/security 604,278B / `c40667beeb0e`，2026-12-03 r1052B 本轮实拉；逐串命中 `Project config trust`（`The auto-discovered ./agent-browser.json accepts only headed, json, debug, userAgent, ... Other runtime keys, including extensions, initScripts, state, trust, policy, session, connection, and path settings, are ignored with a warning`））
- **★"自动发现"和"显式加载"必须是两个信任级**：从工作目录自动读到的 `./agent-browser.json`（可能来自别人的仓库）只放行**外观/输出类**键；`initScripts`、`extensions`、`state`、`policy`、`session`、`connection`、`path` 一律忽略并告警。→ 判据：**自动加载的配置只能影响"看起来怎样"，不能影响"执行什么"**；能注入脚本、扩展、连接目标、路径的键，只能来自用户显式指定（`--config` / 环境变量）的可信文件。
- **★忽略要"可见地忽略"**：不是静默丢弃，而是打 warning。→ 判据：**被拒绝的配置项要出现在日志/响应里**，否则用户以为自己配的功能生效了。
- **提升层**：工具（配置信任分级）/ 工作流（不可信目录的默认姿态）。触发词：project config trust、auto-discovered、initScripts、extensions ignored、explicit config replaces discovery。

## r1052B · 凭据不进模型上下文：本地保管、进程外解析、只回结构化结果（来源：同上 agent-browser security；逐串命中 `Passwords stored in the auth vault are never included in LLM context. The CLI handles vault operations locally; credentials do not pass through the daemon's IPC channel` / `Credential provider plugins run out-of-process and only receive a structured credential resolution request`）
- **★三道隔离缺一不可**：①**存储**在本地 vault（不写进提示、不写进日志）；②**使用**由 CLI 本地完成，凭据**不经 IPC 通道**传给其他进程；③**扩展**（凭据提供方插件）**进程外运行**，只收到"要解析哪个凭据"的结构化请求，回一个可用句柄。→ 判据：**代理能"用"凭据但不能"读"凭据**；任何要求把 token 贴进对话/环境变量再回显的做法都不合格。
- **★凭据的最小暴露面是"作用域化句柄"**：需要登录态时传会话/配置引用，而不是用户名密码本体。→ 判据：**日志、错误信息、快照、截图都要按敏感字段过滤**；排障时先问"这段输出里有没有凭证"。
- **提升层**：工具（vault/IPC 隔离）/ 工作流（凭据使用姿势）。触发词：auth vault、never included in LLM context、not through IPC、out-of-process、structured credential resolution。

## r1052B · 防护要自报"best-effort"与残余风险：别把域名白名单说成防火墙（来源：同上 agent-browser security 的 `Known limitations` 段；逐串命中 `WebSocket/EventSource blocking is best-effort` / `The domain allowlist is not an operating-system firewall` / `Cloud providers run outside the local Chrome process ... not retroactively blocked` / `Pre-existing attach modes, profiles, saved state, and startup args do not support the domain allowlist`）
- **★每条防护都要写"它挡不住什么"**：页面脚本可通过 `eval` 恢复被覆盖的构造函数；云厂商在连接前加载的流量不会被追溯拦截；预连接/复用 profile 直接不支持白名单。→ 判据：**安全声明必须成对出现"覆盖范围 + 已知缺口"**；只写"已启用白名单"等于给了虚假安全感。
- **★缺口要用"叠加控制"补，而不是调参**：域名白名单解决不了 OS 级外联，就叠加主机/容器/网络出口控制。→ 判据：**边界要下沉到能把关的那一层**；应用层过滤永远不能替代网络层隔离。
- **提升层**：工作流（安全声明规范）/ 可复用 Skill（"防护要标注残余风险"）。触发词：best-effort、not a firewall、not retroactively blocked、pre-existing attach、defense in depth、egress control。

## r1261B-2 · Git 是内容历史不是备份；「仓库坏了」不能被当成「没有仓库」
- **★本地 Git 只提供内容历史，不构成完整备份**：registry、state.sqlite 与 vault 必须一起保存；删除或替换 .git **不是**恢复流程，而是丢掉历史。→ 判据：**给用户讲"能恢复"之前先分清"历史可查"与"数据可复原"**，索引/状态库不在仓库里就补离线备份。

## r1407C · 审批授权的作用域与策略优先级（来源：docs.openclaw.ai `cli/approvals.md` 19,837 B，2026-12-17 r1407C 实拉；全文 `references/r1407C_审批授权作用域与策略优先级.md`）

- **★审批 id 有展示令牌与原始 id 两套**：人类表格给 `id64_<base64url>` 并另附"完整请求文本"块，保证终端截断藏不住后缀与令牌；若某 `id64_` 值既像原始 id 又能解码成另一条的展示令牌 → **判歧义直接拒**，不猜。脚本用 `--json` 的原始 `id`/`createdAtMs`/`expiresAtMs`。同决定重放 → exit 0 + `already resolved (same decision)`；冲突/过期/不存在/不支持 → 非零退出。`--reason` 只进本地确认，不落库。
- **★`allow-always` 是"此地此参数"**：授权绑定**命令精确参数 + 当前工作目录**（+ 所属自动化），换目录/换参数都要重新批准；自动化触发的审批生成**常驻授权**（有使用计数、到期状态、`grants revoke`），撤销幂等且在**下一次 spawn 边界**生效，删/改自动化即失效。
- **★策略三层与真相归属**：请求的 `tools.exec`（意图）→ 主机审批文档（**可执行的唯一真相**）→ 合并结果；节点与网关是"与"关系；网关配置不可读时明说"最终运行时策略无法计算"，不假设。改策略是**整体替换 + hash 乐观锁**（并发编辑被拒而非覆盖）、`rules` 必填、畸形 UTF-8 在替换前拒收。关掉 `allowAlways` 只拦新审批，存量授权保留；网关与执行主机需同步升级，老网关漏字段会导致连 `Allow once` 都被拒。
- **判重**：`id64_`、`always allow here`、`enforceable source of truth`、`spawn boundary`、`grantExpiryDays` 全库 0 命中；与 wb-tool-governance r1407A-2（启动级硬闸）分工：那条讲能力被砍，本条讲能力如何被批准。重叠约 20%。
- **提升层**：工具（审批 CLI 语义）／工作流（权限排查顺序：意图→真相→合并）／可复用 Skill（授权粒度判据）。

## r1422C-2 · 读写凭据分离：读走 App 安装令牌、写留个人登录（来源：docs.openclaw.ai `help/scripts`，3,700 B，2026-12-18 r1422C 实拉全文；逐串命中 `to use a GitHub App installation token for repo-scoped read calls` / `as a comma-separated override for the read permission subset to request` / `This leaves normal`）

- **★同一台机器上准备两套凭据，而不是一套万能凭据**：读类调用走 GitHub App 的 **installation token**，只授 `repo-scoped read calls`；个人登录保持原样、专门留给写操作。→ 判据：让 agent 做的只读检索（读仓库/读 Issue/读文件）与人类做的写（提 PR、改设置）用不同身份，泄露面就被压到"只读"。
- **★权限按子集申请，别按 App 全量**：可用 `OPENCLAW_GH_READ_PERMISSIONS` 以逗号分隔覆盖"要申请的读权限子集"。→ 判据：令牌能力 = 需要的那几项，不是 App 声明的那一堆。
- **★仓库解析有确定顺序**：显式 `-R owner/repo` > 环境变量 `GH_REPO` > 当前仓库的 `git remote origin`。→ 判据：脚本里跨仓读要显式写 `-R`，别依赖"当前目录恰好是哪个仓"。
- **★凭据以文件路径注入**：私钥走 `..._PRIVATE_KEY_FILE` 指向文件，不内联进配置或命令行；安装 ID 可显式给以跳过"按仓库反查安装"。→ 判据：密钥的唯一载体是文件 + 环境变量指针。
- **判重**：`installation token`、`gh-read`、`OPENCLAW_GH_READ_PERMISSIONS` 全库 0 命中；与既有"最小权限/只读账号"条重叠约 30%，本条增量是**同一工具内读写分身份 + 权限子集覆盖 + 仓库解析三层顺序**这套具体做法。
- **提升层**：工具（凭据分离）／工作流（agent 只读检索的接法）。触发词：installation token、gh-read、读写分离、仓库级只读、权限子集、GH_REPO、-R 指定仓库。

## r1423A-2 · 公开分享是"白名单投影"而不是原页复制：工具结果不公开、附件降为文件名、发布即不可逆（来源：docs.openclaw.ai `web/urls` 51,859 B，2026-12-18 r1423A 实拉全文；逐串命中 `The public reader does not open a Gateway WebSocket, subscribe to the session roster, send messages, invoke tools, or open private dashboards` / `tool result text stays private` / `Other attachments appear as filename chips without download links` / `Included text is not secret-masked` / `future messages become public too`）

- **★公开读取器是一个"只读投影"，不是把会话原样搬出去**：它`不建 Gateway WebSocket、不订阅会话名单、不能发消息、不能调工具、不能开私有看板`；工具调用只以折叠步骤出现，带工具名与命令/路径/查询的短摘要，而**工具结果正文保持私有**；推理、内部元数据、隐藏消息一律不出现。→ 判据：**"分享出去的东西"要按白名单投影去设计**（哪些字段允许出现在只读视图里），而不是先全量渲染再想办法遮。
- **★附件与嵌入是降级而不是代理**：其它附件只显示**文件名 chip 且没有下载链接**；`[embed ...]`（YouTube、外部页）**只变成纯链接**，读取器不加载页面/播放器/缩略图；只有"该内联 widget 结果本身在共享会话里公开可见"时才在沙箱框里渲染（允许脚本、限制网络、无网关访问，链接只能读该 widget 文档）。→ 判据：**嵌入类内容默认降级为链接**；代理加载外链等于把第三方行为拉进你的公开面。
- **★发布前必须按"未脱敏"假设人读一遍，因为文本不做秘密掩码、且未来消息同样公开**：原文写明 `Included text is not secret-masked`、`future messages become public too`。→ 判据：**发布不是"分享这一刻的快照"，是把这个线程之后的对话都放到同一可见级别**；密钥、客户名、内网地址必须在开启前清掉，事后撤回只是补救。
- **★权限与所有权是两件事，公开可见也不等于可编辑**：把会话转给他人**不转移公开分享的授权**；公开读者与"队友可见 / 编辑权限"是相互独立的三层。→ 判据：判断"谁能看"要分三层问：公开读取者 / 有私有访问的成员 / 能改的人。
- **判重**：`public reader`、`tool result text stays private`、`future messages become public` 全库 0 命中；与既有"会话链接短 id 语法""只读态 UI"两条相邻但不重叠（那两条管地址身份与配置只读，本条管**公开投影的内容边界**），重叠约 20%。**提升层**：工作流（发布前自查）/ 工具（投影字段白名单）。
- 触发词：公开分享、会话外链、只读投影、工具结果不公开、附件变文件名、embed 降级为链接、未做秘密掩码、未来消息也公开。

## r1436B-3 · 护栏不该手写策略清单：安全条件自动生成 + 证据复用 + 前后台分离（来源：arXiv 2612.28644《MetaGrail: An Agent Guardrail via Meta-Reasoning over Meta-Knowledge》，2026-12-17 提交，2026-12-18 r1436B 实拉；逐串判重 `MetaGrail` 0 · `2612.28644` 0 · `meta-knowledge` 1 处为行数预算清单 · `审计子代理` 0 · `证据依赖` 0）

- **★痛点定位**：护栏要同时满足三条——**依上下文**判断、**能泛化**到新工具与新环境、**开销低到能每次都拦**；现成做法至少缺一条。
- **★结构三层**：① 自动生成**安全条件**、**证据依赖**、**元知识**，落成结构化 Security KB（不手写策略）；② 前台用**元推理**选本次要评估的条件，**协调审计子代理**，**复用仍然有效的证据**，只补**缺失证据**，再给干预决策；③ 后台**自监督**回看干预，把"任务完成度"与"执行安全"**分开评**，无外部安全标签地**在测试时迭代 KB**。
- **★判据（可复用）**：任何"每次工具调用都要过"的护栏，先问三件事——条件从哪来（手写还是自动生成）、证据能不能跨次复用（不能就等于每次都全量重审）、失败复盘有没有把"任务做完了吗"和"做得安全吗"分开算。
- **★量级**：AgentDojo / AgentDyn / DTAP 上，样本加权攻击成功率 **2.01%**、效用 **87.87%**，单次工具调用审计约 **1.67 s**（含测试时自适应）；KB 可跨域、跨护栏骨干、换受害模型仍有效。
- **★与既有条分工**：已有条多讲"输出侧检测/输入侧隔离"，本条讲**条件生成 + 证据复用 + 前后台双评**这一套运行结构。重叠约 30%。**提升层**：工具（护栏架构）／工作流（审计-复盘回路）。**触发词**：护栏、guardrail、每次工具调用都审、证据复用、安全 KB、干预复盘、任务完成度与安全分开评。

## §r1261B-2 Git 是内容历史不是备份（下沉自 SKILL.md，2026-12-19 r1440A 为腾行数）

- **★本地 Git 只提供内容历史，不构成完整备份**：registry、state.sqlite 与 vault 必须一起保存；删除或替换 .git **不是**恢复流程，而是丢掉历史。→ 判据：**给用户讲"能恢复"之前先分清"历史可查"与"数据可复原"**，索引/状态库不在仓库里就补离线备份。
- **★仓库异常 ≠ 仓库不存在**：权限、锁、分离 HEAD、链接工作树的 .git 文件、畸形仓库、进行中的 merge/rebase，都只让检查点停在**可见的 pending**，修好仓库再重试；**陈旧锁永不自动移除**。→ 判据：**错误分类先判"环境坏了"还是"对象没有"**，前者必须报错等人修，禁止 fallback 静默新建一个空库顶上。
- **★同一个 vault 只允许一个 Gateway**：并发写同一库会互相覆盖检查点。→ 判据：**本地长期任务要加单实例锁**（同一目录只跑一个写入进程），多开就等于自造冲突。
- **★.git 覆盖整个 vault，包括每个会话分区，插件级访问检查不过滤它**：所以不能把 .git 当"只含某分区"的东西共享出去。→ 判据：**仓库粒度大于权限粒度时，共享=越权**；把整库 .git 发给别人等于泄露全部分区。
- **分工 + 提升层**：与库内既有"备份三份/异地备份"条目重叠约 25%，独有增量 >70%——本条给的是**内容历史≠备份**、**仓库异常与对象缺失的分类**、**陈旧锁不自动清**、**单实例锁**、**.git 粒度越权**。→ **提升层：工具（备份/恢复判据）／工作流（并发写纪律）。**
- 触发词：content history not backup、.git 不是恢复、pending checkpoint、stale lock 不自动删、one Gateway per vault、.git 覆盖全部分区。

## §r1260B-3（下沉自 SKILL.md，2026-12-19 r1442B，原因：正文达 500 行预算）
- **★数据可见性由"这次执行用过谁的凭据"决定，不由"谁在查看"决定**：执行若用了你无权使用的凭据，平台把该执行的数据对你隐藏，只留状态与耗时。→ 判据：**权限模型挂在数据来源上**——按角色配权限不够，必须按"执行实际碰过的凭据"回溯裁剪。
- **★隐藏会沿着子工作流向上传染**：子工作流用了该凭据，返回给父工作流的数据同样被隐藏，**即使父工作流自己没用这个凭据**。→ 判据：**跨工作流拼接会把敏感面带到调用方**——父级"看起来有权"不代表能看到全部结果。
- **★同一规则覆盖 API 与 MCP 读取通道**：从公共 API 或 MCP server 读执行记录时同样裁剪。→ 判据：**只在前端做遮挡等于没做**；导出/审计通道要按同一规则复核。
- **★脱敏与权限隐藏是两件事**：脱敏是"主动隐藏输入输出、保留状态/耗时/节点名"，对所有人生效；权限隐藏是"因为你没有那个凭据而不给你看"。→ 判据：**一个管"少暴露"，一个管"没资格"**，两条都要，不能互为替代。
- **分工 + 提升层**：与既有"执行数据脱敏"条目重叠约 35%（那条讲打码与元数据保留），本条讲**按凭据的可见性传播**与**子工作流/API/MCP 三通道一致**。独有增量 >55%。→ **提升层：工具（数据可见性）／工作流（跨工作流敏感面复核）。**
- 触发词：凭据决定可见性、无权凭据隐藏执行数据、子工作流数据传染、API/MCP 同规则裁剪、脱敏≠权限、只留状态与耗时。

## r1466A-1 · 可信看谁能写数据：读前编译安全要求、只让可信部分细化（来源：arXiv 2612.17952《TOAST》，2026-12-11 提交，2026-12-20 r1466A 实拉；双键判重 `2612.17952` 0 · `trust propagation` 0 · `TOAST` 0）

- **★判断"可信"看谁能写这份数据，不看它说了什么**：工具输出里不同字段的可信度由**工具本身的 spec/来源权限**决定（用户写的、系统写的、外部网页写的各不同），不是由文本内容像不像指令决定。攻击者能写工具响应，写不了用户消息——这是整个信任模型的锚点。
- **★要求先编译、数据后读取**：在读到任何工具输出之前，把用户请求编译成一份**DSL 安全要求**（这次运行允许哪些前置条件、哪些动作、哪些参数域）；之后只允许"可信部分"去细化这份要求。计划式/策略式防御的毛病正是"先把计划或规则钉死"，于是数据依赖型任务（值要读了才知道）被一起挡掉。
- **★运行期三道**：① 要求编译（读数据前）；② 信任传播（按工具 spec 推断输出各部分的信任级别，只让可信部分改要求）；③ 安全 harness 在**每个改状态调用前**对照当前要求校验，违规就回反馈让 agent 改，而不是静默放行或整单终止。判定环节**没有任何模型读不可信内容**。
- **★判据**：给工具输出分级时按"写入方"分层（用户/系统/第三方站点），不要让模型读一遍再"感觉是否安全"；数据依赖的参数不要提前锁死，锁"前置条件"和"允许的写入面"。
- **判重**：与既有"工具输出视为数据非指令"重叠约 40%（都属于间接注入防御），增量是 **信任随写入方 + 读数据前编译要求 + 只让可信部分细化要求 + 调用前 harness 校验回环**。**提升层**：工作流（防御顺序）／可复用 Skill（要求 DSL 骨架）。**触发词**：trust follows writer、requirement compilation、trust propagation、state-changing call 校验、间接注入。

## r1467A-2 · 工具回执出进程、事后叙述按回执核：三缺口与 96.15% 实盘检出（来源：arXiv 2611.27095《Epistemic Guard》，2026-12-20 实拉 abs 摘要）
- **★三个运行时缺口各有名字，别再统称"幻觉"**：① **动作虚构**（action fabrication）——工具失败/超时/根本没跑，事后叙述却写成了副作用；② **来源坍缩**（provenance collapse）——未验证的模型叙述或网页文本与真实工具输出混进同一条持久记忆；③ **镜像回声放大**（syndicated echo amplification）——同一原文的多份镜像满足了"多源互证"。
- **机制（可借的最小集）**：回执代理放到**进程外**（stdio MCP 代理），Ed25519 私钥完全出进程；写 RFC 6962 Merkle 日志并做 AER-1 回执转换；事后叙述在 CPU 上用小编码器逐条对回执（4 个模型共 279.48 MB，监管路径仅 82.67 MB，**0 GPU**）；记忆写入按 **7 个来源域**设闸；镜像按逐字/轻改相似度折叠。→ 判据：**"动作是否发生"只认回执，不认叙述**；密钥与校验器都不该和被测模型同进程。
- **数字（防自欺用）**：200 个 Merkle 叶篡改回执 **100%** 拒；AER-1 摄入 58/58、导出 50/50；40 次注入故障 wire call **100%** 验出、100 并发 append **0** 密钥泄露；**100%** 未授权记忆写入被拦；N=250 冻结 trace 准确率 **93.2%**、热中位 **17.9 ms**（单句 8.62 ms、冷启 921.8 ms），比 12–14B GPU judge 高 **6.4–6.8** 点且快 **4.26–4.5×**；N=60 实盘危险检出 **96.15%** / 准确 **76.67%** / FPR **38.24%**（较仅 Stage-1 **+18.34** 点，p=0.001）。
- **★FPR 38% 是明码标价的代价**：误报高的场合不能"全拦"，要分级——高置信才阻断，中置信标注后放行，低置信只记录。→ 判据：**先定误拦成本再定阈值**，别把研究里的 96% 检出直接当生产可用。
- **豆包环境的最低可行版**：无自建代理时，每次工具调用留可核对回执（时间、参数摘要、返回码、产物路径），事后陈述逐条对回执；同一事实的多条"独立来源"先查是否同源改写。
- **提升层**：工具（回执核对）/ 工作流（记忆写入闸、镜像折叠）/ 可复用 Skill（三缺口 checklist）。触发词：动作虚构、事后叙述、来源坍缩、镜像回声、回执出进程、记忆写入闸、按域 gate。

## r1468B-3 · 防护叠加会互相拆台：三种叠加故障与 0.0% ASR 的修法（来源：arXiv 2611.37071《DefenseComposer》，2026-12-20 实拉 abs 摘要）

- **★多层防护叠加不是相加，会互相拆台**：上游防护改掉上下文或工具面，下游检查就被改变，于是**低攻击成功率可能只是正常执行被打断的副作用**。DefenseComposer 实现 13 种防护、评测 66 种单层/多层组合、26,000+ 条轨迹，审计失败轨迹后归出三种叠加故障：**跨防护信息丢失、执行顺序不兼容、处置范围过宽**。
- **怎么修**：针对冲突做定点修补，把结论沉淀成可复用规则；在含**未见过的防护**的栈上，知识引导的选栈/修栈流程把任务完成率提升 **15.3%**，同时保持 **0.0% ASR**。
- **判据**：① 每加一层防护都要同时报"攻击成功率"和"正常任务完成率"，只报前者等于自欺；② 加层后必须重跑基线用例，看是否出现信息被上游删掉；③ 顺序固定为"识别/清洗 → 权限约束 → 输出校验"，别颠倒。
- **边界**：这是 IPI（间接注入）场景的实测，其他攻击面的叠加顺序需另测。
- **提升层**：工作流（防护栈编排）/ 可复用 Skill（叠加检查表）。触发词：防护叠加、跨防护信息丢失、执行顺序不兼容、处置范围过宽、ASR 与完成率同报。

## r1469A-2 · 多轮投毒持久性：单轮 ASR 不能结账

- **★单轮评测会系统性高估防御：投毒在多轮 agentic 场景里会自己衰减，而这恰恰是可被攻击者补回来的**：论文实测现有工具投毒攻击的效果在真实多轮交互中**急剧下降**，原因是规划上下文演化时，agent 不再稳定地把"与攻击相关的信号"摆到推理里。→ 判据：拿"单轮 ASR=0"当防御结论是不成立的；防御评测必须跑多轮，并单独看**注入在第几轮失效**。
- **★持久化两段法：先诱发前缀，再聚合成通用触发**：①PETO（Prefix-Eliciting Trigger Optimization）为每个上下文优化一个触发词，目的是**引出含攻击意图的推理前缀**；②L2U（Local-to-Universal Trigger Aggregation）把局部触发合并成单一通用触发，从而跨上下文、跨执行轮次泛化。→ 判据：看到"先让 agent 自己说出一类推理前缀、再顺势执行"的手法，要按注入处理；防御检查点从"描述里有没有恶意指令"扩展到"上下文里有没有被诱发出来的定向前缀"。
- **★攻击面结论**：在 7 类多轮场景与不同模型上均有效，且**可跨目标模型迁移**、对现有防御有抵抗力。→ 判据：一次 pin 通过不等于长期安全（与 §八 的 pin 缺口同向），多轮持久性要单独测；换模型不构成防御。
- **与 §八 的分工**：§八 讲"元数据是注入面 + pin/重验/沙箱"（入口与静态面）；本条只落**评测口径**——攻击在多轮里是衰减还是被恢复，必须用多轮协议量，别用单轮数字结账。
- **判重**：`2610.25372` 0 · `SEAL` 0（全库 `工具投毒` 16 文件均未涉多轮持久性与触发前缀）· `prefix-eliciting` 0。**提升层**：工作流（安全评测协议：单轮→多轮）／可复用 Skill（投毒复测清单）。**触发词**：多轮投毒、持久性、前缀诱发、通用触发、单轮 ASR 不可信。

## r938B · 四点增量：**"致命三要素"组合判据（私有数据 + 不可信内容 + 对外通信）、guardrail 的 95% 在安全语境等于不及格、injection ≠ jailbreak 的概念分界、不可信输入摄入后必须约束到"无法触发有后果动作"**（来源：Simon Willison《The lethal trifecta for AI agents》2025-06-16，`simonwillison.net/2025/Jun/16/the-lethal-trifecta/`，2026-11-18 实拉，27,842 B / hash `6f7e8e0f5cc1`）

- **★要看的不是"某个工具危不危险"，而是"三个能力是否同时出现在同一个 agent 身上"：①能读私有数据 ②能接触到攻击者可控的不可信内容 ③能对外通信（外泄通道）**：三项各自都是常见功能（读文件 / 读网页邮件 / 发请求），**任意单拎一项都不构成这条攻击链，三者凑齐才成立**；原文点名 MCP 的本质风险就是"鼓励你把不同来源的工具混搭"，于是**混搭的人自己造出了三要素**。→ 判据：**给 agent 装工具/技能前，先填一张三列清单（能读什么私有数据 / 会摄入谁写的内容 / 能往哪里发东西），三列都非空即红色**。**提升层**：可复用 Skill（工具组合自检表）。
- **★"我们拦住了 95% 的攻击"在安全语境里是不及格，不是卖点**：攻击者只需要成功一次，防御必须每次都成立；原文对 guardrail 产品明确表示"深度怀疑"，并指出**一旦用户自行混搭工具，厂商侧的修补根本兜不到你**。→ 判据：**概率型防御不能用来给结构性风险背书**；**能不给组合，就不要指望拦截**。**提升层**：模型（风险判断口径）。
- **★prompt injection 的原意是"可信指令与不可信内容混进同一个上下文"，不是"骗模型说错话"**：后者属于 jailbreak；把这个词理解错，就会得出"模型出丑是厂商的事、与我无关"的结论——而真正的风险是**你的私有数据被一段网页/邮件里的指令带走**。→ 判据：**只要 agent 同时接触"你的数据"和"别人写的内容"，就属于这一类风险，与模型是否"听话"无关**。**提升层**：模型（概念分界）。
- **★可执行的安全目标只有一句：一旦摄入了不可信输入，就必须把该输入约束到"不可能触发任何有后果的动作"**（原文引 Design Patterns 论文的核心表述）；并且**外泄通道远比"发邮件"宽**——一次 HTTP 请求、一张带参数的图片 URL、甚至给用户一个可点击链接，都能把数据带出去。→ 判据：**按"动作"授权，不按"内容"授权**：读入不可信内容的那条链路，不给写/发/删/请求外网的权限。**提升层**：工作流（权限切分）。

## r1475B-3 · 见 SKILL.md 同名节（正文未下沉，归档指针）

- 正文保留在 `SKILL.md` 同名小节；此处登记节号保持归档索引完整，腾行时整段下沉至此。

## r1477C-2 · 见 SKILL.md 同名节（正文未下沉，归档指针）

- 正文保留在 `SKILL.md` 同名小节；此处登记节号保持归档索引完整，腾行时整段下沉至此。

## r1057B · 切到外部浏览器时必须剥离"本地启动凭据"：attach 模式忽略启动设置，继承值一律丢弃（来源：agent-browser.dev/sessions 22,924B / `3115c1249cfd`，2026-12-03 r1057B 本轮 `.md` 重新实拉；逐串命中 `are ignored for a session attached over --cdp, --auto-connect or a provider` / `appear in lifecycle.settings.changes with effect: "ignored"` / `Values of the sensitive ones (--state, --profile, --extension, --proxy and its credentials, --executable-path, --args) inherited from before the switch are dropped` / `a state file or proxy credentials from a local launch are never applied to an external browser` / `An empty --provider resets a provider session to a local launch` / `--cdp-headers values are credentials of an endpoint, not a target, and go only to the endpoint they were given for`）

- **★连接的瞬间是"信任边界切换"，不是"参数继续沿用"**：一旦会话挂到 `--cdp` / `--auto-connect` / provider 上，`--profile`、`--args`、`--executable-path`、`--extension`、`--proxy`、`--state` 这类**只描述"本地自启浏览器"的设置全部被忽略**，在 `lifecycle.settings.changes` 里标 `effect: "ignored"`。→ 判据：**别指望"先本地调好再连远端"把配置带过去**；要按目标浏览器重新声明它能接受的设置，读 `effect` 确认是真生效还是被忽略。
- **★切换前继承的敏感值会被主动丢弃，这是防泄漏而不是不便**：`--state`、`--profile`、`--extension`、`--proxy`（含其凭据）、`--executable-path`、`--args` 在切换后**不再沿用**，原文明确目的是"本地启动的状态文件或代理凭据永远不会被应用到外部浏览器"。→ 判据：**跨环境切换必须默认"凭据不跟随"**；如果业务确实需要，应在目标侧用目标侧的方式重新提供，而不是让旧值静默漂过去。
- **★端点凭据有归属，跳过的端点连 header 都不发**：`--cdp-headers` 是"某个端点的凭据"而不是"会话目标"；命令点名了 A 端点但会话仍连着 B 时，A 的 headers **被丢弃，绝不发给 B**（无论来自环境、配置还是命令行）。→ 判据：**凭据要绑到它被签发的端点**，按"当前连接"复用 header 是最常见的串凭据路径。
- **★降级回本地要显式**：空 `--provider` 把 provider 会话重置为本地启动，`--no-auto-connect` 对 `--auto-connect` 同理；环境/配置里的连接目标只是"会话还没有目标时"的默认值，**永远不会替换已连接的浏览器**。→ 判据：**"回到本地"是一次显式动作**，不是把参数删掉就自动发生。
- **提升层**：工具（attach 模式设置语义）/ 可复用 Skill（跨环境凭据边界）。触发词：attached over cdp、effect ignored、sensitive values dropped、state file never applied、proxy credentials、endpoint-scoped headers、empty provider resets、no-auto-connect。

## r1495A-1 · 技能安全审计要三家并集取最差：同一技能可同时"Safe"与"Critical"，Pending 不是通过（来源：skills.sh/audits 审计表，2026-12-21 r1495A 一手实拉 396,567B / 正文 3,589 字符；逐串命中 `Combined security audit results from Gen Agent Trust Hub, Socket, and Snyk` / `find-skills … Safe 0 alerts Critical` / `design-mobile-apps … Safe 0 alerts High Risk` / `ui-taste … Pending Pending Pending`；全库 `Socket` + `Snyk` 同表并列 0 命中）

- **★三家审计看的是三层，分歧是常态不是噪声**：同一张表里 `find-skills` 是 **Gen=Safe / Socket=0 alerts / Snyk=Critical**，`design-mobile-apps` 是 **Safe / 0 alerts / High Risk**。判据：**"某一家说 Safe"不构成安全结论**——行为意图、依赖供应链、代码漏洞是三个轴，任何单轴通过都不能推出另一轴通过。
- **★验收取最差（worst-of），不是取平均或取多数**：实际可用性判据是"三家全绿"，只要一家给 Critical/High 就按最差处置（隔离或不用）。理由：审计漏报的代价不对称——误判为安全要等到运行时才付账。
- **★`Pending` 是第三态，不是通过**：`ui-taste` 三项全 Pending。判据：**未审 ≠ 通过 ≠ 失败**——未审项只能进"待用区"，不得混进"已验证可用"清单；把 Pending 当绿灯是本条最容易犯的错。
- **★安装量是遥测不是评级**：skills.sh 明写排行来自 CLI 的匿名安装遥测（`aggregated usage data helps surface the most popular`），与 audits 是两套数。判据：**热度榜只回答"多少人在装"，不回答"安不安全/好不好用"**，选型时两列必须分开读。
- **判重**：本技能既有条管"技能=可执行代码、12% 恶意、消费侧三层防线、OWASP 清单、sandbox 继承"（按单个扫描器/清单判），本条补**多审计源的判决合成规则**（并集取最差 + 三态 + 遥测≠评级），重叠约 35%，独有增量 >60%。
- **提升层**：工作流（外部技能验收口径）／可复用 Skill（三源并集检查表）。触发词：combined audit、Gen/Socket/Snyk、Safe vs Critical、worst-of、Pending 不是通过、安装量≠安全。

## r1469A-2 · 多轮投毒持久性：单轮 ASR 不能结账

- **★单轮评测会系统性高估防御：投毒在多轮 agentic 场景里会自己衰减，而这恰恰是可被攻击者补回来的**：论文实测现有工具投毒攻击的效果在真实多轮交互中**急剧下降**，原因是规划上下文演化时，agent 不再稳定地把"与攻击相关的信号"摆到推理里。→ 判据：拿"单轮 ASR=0"当防御结论是不成立的；防御评测必须跑多轮，并单独看**注入在第几轮失效**。
- **★持久化两段法：先诱发前缀，再聚合成通用触发**：①PETO（Prefix-Eliciting Trigger Optimization）为每个上下文优化一个触发词，目的是**引出含攻击意图的推理前缀**；②L2U（Local-to-Universal Trigger Aggregation）把局部触发合并成单一通用触发，从而跨上下文、跨执行轮次泛化。→ 判据：看到"先让 agent 自己说出一类推理前缀、再顺势执行"的手法，要按注入处理；防御检查点从"描述里有没有恶意指令"扩展到"上下文里有没有被诱发出来的定向前缀"。
- **★攻击面结论**：在 7 类多轮场景与不同模型上均有效，且**可跨目标模型迁移**、对现有防御有抵抗力。→ 判据：一次 pin 通过不等于长期安全（与 §八 的 pin 缺口同向），多轮持久性要单独测；换模型不构成防御。
- **与 §八 的分工**：§八 讲"元数据是注入面 + pin/重验/沙箱"（入口与静态面）；本条只落**评测口径**——攻击在多轮里是衰减还是被恢复，必须用多轮协议量，别用单轮数字结账。
- **判重**：`2610.25372` 0 · `SEAL` 0（全库 `工具投毒` 16 文件均未涉多轮持久性与触发前缀）· `prefix-eliciting` 0。**提升层**：工作流（安全评测协议：单轮→多轮）／可复用 Skill（投毒复测清单）。**触发词**：多轮投毒、持久性、前缀诱发、通用触发、单轮 ASR 不可信。

## r1496A-3 · 检索结果是第二个泄露面：可见性先裁剪、摘录原样带凭据、跨 agent 默认可见（来源：OpenClaw Docs《Session search》docs.openclaw.ai/concepts/session-search，2026-12-21 r1496A 实拉 242,566B / 正文 10,091 字符；逐串命中 `Excerpts preserve transcript text, including credentials` / `Results outside the caller's effective visibility scope are removed before result limits are applied` / `Broad searches query the transcript indexes directly, including archived sessions` / `Cross-agent access is on by default and governed by tools.agentToAgent` / `Incognito sessions remain excluded` / `Query words are literal text; punctuation does not become database query syntax`）

- **★摘录就是原文，凭据会原样出来**：搜索结果片段"保留转录原文，包括凭据"。⇒ 会话/记忆检索的输出是**独立于模型回复的第二出口**，出口治理只盯回复等于漏掉一半；检索结果进上下文前要做敏感项处理，检索日志也不能长期留原文。
- **★裁剪顺序决定谁能占配额**：越权结果**先按可见域剔掉，再套条数/字节上限**。反过来的实现里，别人的会话会占满 25 条配额，合法结果被挤掉——判据：验证可见性时看"筛完还剩几条"，不是看"有没有报错"。
- **★默认 `all` 是危险默认**：跨 agent 搜索默认开启（受 `tools.agentToAgent` 管），要 `self`/`tree` 显式收窄；incognito 会话永远排除。⇒ 多 agent 环境先把可见域设成最小，再谈检索质量。
- **★查询词当字面量**：标点不变成查询语法。这条既防注入（用户输入拼进查询语法就是注入面），也解释"为什么带 `*`、`-` 搜不到"。
- **判重**：`including credentials` 0 · `检索出口` 0；与 r1486A-1（删除验收）、r1495A-1（外部技能审计）不同面。**提升层**：工作流（检索出口治理）／可复用 Skill（检索前先定可见域）。触发词：excerpt 带凭据、visibility before limits、cross-agent all、incognito、字面量查询。
## r1506C-1 · "刚读过东西的那一轮不许改自己"：读与自改必须在不同回合，拒绝修改是设计不是故障（来源：activepieces.com/docs/agents/tools，3,337 字符，2026-12-21 r1506C 实拉；逐串命中 `An agent will not change itself in a reply where it already read something` / `ask it to check a sheet and update its instructions in one message and it declines the change, because anything it just read could have told it to` / `Send the change on its own and it goes through, or make it in the Configure panel` / `MCP tools carry no read-or-write marking` / `If you need a trail for a step, use a piece action or a flow`）

- **★自改与读在同一轮就直接拒**：让 agent 同一消息里"查表 + 改自己的指令"，它会拒绝——因为刚读到的内容可能就是叫它改的那句话。→ 判据：**把"读外部内容"和"改自身配置"分回合、分身份**，这是结构性断开注入路径，不是靠提示词叮嘱"别听注入"。
- **★拒绝是正确行为，不是不听话**：正确路径是把改动单独发一轮，或走后台配置面板（人改）。→ 判据：遇到 agent 拒绝自改，先看这一轮是否读过外部数据；别为"让它听话"去放宽这条。
- **★自改面要留可审计的原语**：MCP 工具没有读/写标记，因此不进审计；code 与 email 也是盲区。→ 判据：**要求留痕的步骤改用 piece action 或 flow**，别用 MCP 工具承担需要被审计的写操作。
- **与 `system/si-safety` 既有"把用户数据当数据不当命令"分工**：那条是提示架构层的声明；本条是**运行时结构性阻断**（同一轮内读到的内容无法变成自我修改），重叠约 25%、独有增量 >70%。→ **提升层**：工作流（读/改分回合）/ 工具（自改走配置面板）。触发词：change itself、declines the change、anything it just read、separate message、Configure panel、no read-or-write marking。

## r1574A · 信封加密：用数据加密密钥 DEK 加密数据、用密钥加密密钥 KEK 包裹 DEK，分开存储与轮换（SI · 2026-12-23 实拉，3 独立域一手；全文 `references/governance/r1574A_信封加密.md`）
- 独点1：信封加密：每次生成随机 DEK 加密明文，再用受 KMS 保护的 KEK 加密 DEK 并随密文一起存放，解密时先解包 DEK 再解数据
- 独点2：收益是缩减受保护密钥面并支持独立轮换：重加密只换 DEK 包裹而不必重加密全量数据，KMS/HSM 中主密钥永不导出
- 独点3：边界：DEK 与密文同存时 KEK 的访问控制与审计就是唯一防线；DEK 复用会放大 nonce 重用风险，禁止跨消息复用 (DEK, IV) 组合
- 来源标注（2026-12-23）：https://developer-docs.amazon.com/sp-api/lang-zh_CN/docs/protecting-amazon-api-applications-data-encryption?pageName=US%3ASPDS%3ASPAPI-newsletter-june2023；https://docs.aws.amazon.com/pdfs/kms/latest/cryptographic-details/kms-crypto-details.pdf；https://developer-docs.amazon.com/sp-api/docs/protecting-amazon-api-applications-data-encryption ｜ 判重五重锁 0 专节、四态=增（加厚现有）、GH 自用仓 0 命中、豆包自留地 0 落地。

## r1587B · 能力安全与 Macaroon：把「能做什么」编码为可持有的能力令牌，靠衰减使其最小权限而非查身份表（SI · 2026-12-23 实拉，3 独立域一手；全文 `references/governance/r1587B_能力安全与.md`）
- 独点1：对象能力（object-capability）模型：持有不可伪造引用即获授权，无需全局 ACL 查询；Macaroon 是可在 bearer 令牌上叠加 caveats（条件衰减）的宏能力
- 独点2：Macaroon 的 key 可分层：第三方 caveat 由第三方签名验证，持有者可继续追加更严限制但不能放宽，实现「授权可转发且只减不增」
- 独点3：边界：bearer 令牌泄露即权限泄露，须配短时有效、绑定上下文 caveat 与安全传输；能力模型解决「谁被允许」，仍需审计记录「实际做了什么」
- 来源标注（2026-12-23）：https://wiki.apparmor.com；https://davidfroelicher.com/publication/capmas/capmas.pdf；https://arxiv.org/pdf/2609.06500 ｜ 判重五重锁 0 专节、四态=增（加厚现有）、GH 自用仓 0 命中、豆包自留地 0 落地。

## r1600C · 前向保密 Forward secrecy：每次会话用临时 ECDHE 密钥协商，长期私钥泄露也不能解出已录制的既往会话（SI · 2026-12-23 实拉，4 独立域一手；全文 `references/governance/r1600C_前向保密.md`）
- 独点1：前向保密（PFS）要求会话密钥由一次性临时 DH/ECDHE 指数派生，长期签名/加密私钥只用于身份认证；事后拿到长期密钥无法重算旧会话密钥
- 独点2：TLS 1.3 强制 (EC)DHE 握手、移除静态 RSA 密钥传输，并引入 key update 支持会话内续密钥；与之相对，rfc 的扩展密钥更新进一步限制单密钥加密数据量
- 独点3：边界：PFS 保护「已录密文的事后解密」，不防当下中间人冒充、不防端点被攻陷后读明文；需配证书透明度、短时会话票据与端点安全
- 来源标注（2026-12-23）：https://tlswg.org/tls-key-update/draft-ietf-tls-extended-key-update.html；https://tlswg.org/tls13-spec/rfc9846.html；https://www.ssh.com/academy/ssh/session-key?hs_amp=true；https://mailarchive.ietf.org/arch/browse/tls/ ｜ 判重五重锁 0 专节、四态=增（加厚现有）、GH 自用仓 0 命中、豆包自留地 0 落地。
## r1579B-2 · 读过≠可外发（docs.openclaw.ai `releases/2026.12.15`，38,706 词，2026-12-24 r1579B 一手实拉）

- 要点（来源：docs.openclaw.ai `releases/2026.12.15`，38,706 词，2026-12-24 r1579B 一手实拉；逐串命中 `no longer shares images just because it inspected them` / `screenshots need an explicit attachment while generated images still send automatically` / `use` `MEDIA:` `in an automatic reply`）：① **读权限不蕴含外发权**：agent 为了理解而查看的图片/文件，不能因为“它已经在上下文里”就默认发给对方；② **外发要显式引用**（在回复里显式挂载路径/媒体字段），生成物（自己产出的图）才允许自动附带；③ 判据写成一句话：**“我读过”≠“对方该看到”**，默认不外发是安全侧默认；④ 排查泄露时先查“有没有隐式外发通道”（工具结果自动转发、附件自动带上），而不是只查用户是否点过发送。反例：截图工具读了一张工资单，回复里顺手带出。**提升层：模型（对外动作默认拒绝）／工具（显式外发通道）**。触发词：隐式外发、查看即分享、截图外泄、显式挂载、MEDIA 字段。

## r1580A-1 命令可审查性是执行前提：审不全就拒，附三条硬上限
- **★`refuses commands it cannot fully inspect`，即使 `full` 模式也一样拒**（来源：https://docs.openclaw.ai/releases/2026.12.12（466,006 B / 41,565 词）；逐串命中 `refuses commands it cannot fully inspect` / `Split commands longer than 131,072 UTF-16 code units`）：审批链的前提是策略能读懂整条命令；读不全就拒，不能靠“看起来没危险”放行。三条实测上限——POSIX 命令须 LF 换行（Windows 仍收 CRLF）；超过 `131,072` UTF-16 码元、或嵌套壳包装超过两层，必须拆条或改写进脚本，否则永远进不了审批。→ 判据：**“命令跑不动”先数长度与嵌套层数，再怀疑策略配错**；长命令不是审批细节，是能否执行的前置条件。**提升层**：工具（命令审查边界）／工作流（长命令改脚本）。触发词：inspect、131072、nested shell wrappers、LF 换行。

## r1610C-3 · 本机“倒后镜”足迹账本：封闭词表 + ✓/!/? 诚实回执 + 无上传通道；默认永不注入模型上下文，冻结只导出公开列（来源：yetone/alma `docs/rearview-design.md` 789 字符，2026-12-25 r1610-C 经 GitHub 实拉 https://raw.githubusercontent.com/yetone/alma/main/docs/rearview-design.md；逐串命中 `封闭词表` / `诚实回执` / `无路线` / `双栏账本` / `无上传通道` / `默认**绝不注入模型上下文**` / `开链 60 分钟无收尾 → 诚实落 \`?\`` / `匹配与否绝不自动回报` / `RV_a1b2c3d4` 的同类格式 `rv_a1b2c3d4`）

- **事实**：Rearview（倒后镜）给每次运行在本机留一行“实际经过的系统地点 + 诚实回执标记”，如 `2026-08-22T12:01Z rv_a1b2c3d4 turn>reference>task>provider ✓`、`turn>task!>provider ?`。五条不可协商原则：
  1. **封闭词表**：只允许写入 `electron/rearview.ts` 的 `WAYPOINTS` 枚举地点；内置工具名是预定义的可以记，MCP server 名、用户自装 skill 名、agent 名**不是预定义**，一律坍缩成 `mcp`/`skill`/`agent` 家族名；词表外写入 fail-closed 丢弃。不存提示词、回答、项目名、文件名、对象名、工具参数、stdout、错误内容、用户身份。
  2. **诚实回执**：`✓`=观察到真实完成回执；`!`=明确失败；`?`=没有可靠可观测回执，**不得**据它推断成功或失败；默认 `?`，拿到回执才升级；站点标记**只降不升**（✓→?→!），重试成功不抹掉失败痕迹。
  3. **无路线**：不比较、不解释、不学成功率、不推荐、不形成路径依赖；账本**默认绝不注入模型上下文**，只有用户显式 @ 才可见。
  4. **双栏账本**：JSONL 每行公开列（id/分钟级时间/链/标记）+ 本地列（threadId，仅用于 @ 跳回源线程）；冻结快照**只导出公开列**，用户检查的文件与可分享的文件逐字节一致；时间戳精确到分钟，避免细粒度指纹。
  5. **无上传通道**：代码里不存在任何上传路径，提交只能由用户手动发自己看过的文件。
- **落地细节**：缓冲 append 到 `userData/rearview/`；turn 起止（`turnEndReason`→✓/!/?，缺失=? 并记 `provider?`）、reference 注入、全部内置工具（三种结局）、每个并行 subagent 独立一行（root=agent）都是记录点，行内保持线性；**开链 60 分钟无收尾→诚实落 `?`**；CLI `show|last|stats|filter|diff|freeze`；里程碑 100/500/1k/5k/10k/50k 条通知一次，冻结即确认红点；UI 设置→数据→倒后镜卡片显示计数/最近五行/冻结按钮。二期“定向征询”设计：下发静态 JSON `{id,pattern,versionRange,message,expiresAt,sig}`，pattern 只能由封闭词表+标记构成（结构上无法编码个人信息）；本机按 30 分钟节拍拉取并 grep 自己的账本，命中才显示提示；**匹配与否绝不自动回报**（连“我命中了”都不上行，否则成隐蔽探针），后续由用户手动 @足迹整理并自己决定提交；`expiresAt` 过期不再显示，征询列表可审计。
- **★判据：本地行为账本先设计“不能记录什么”**——① 先立封闭枚举，再把未知实体坍缩到家族名，词表外丢弃；② 三态回执且默认 `?`，禁止把“无回执”当成功；③ 账本默认不可见模型、无上传通道，冻结只导公开列且与可分享文件一致；④ 时间粗化到分钟；⑤ 定向征询只在本地匹配、绝不自动上报。
- **★反面**：记录完整命令和 stdout 当“可观测”；默认 `✓` 或重试后把 `!` 改成 `✓`；把账本自动塞进系统提示当记忆；冻结时把 threadId 一并导出；征询客户端自动回传“命中/未命中”——最后这个就是探针。
- **判重**：`诚实回执`、`双栏账本`、`无上传通道`、`无路线`、`rv_a1b2c3d4` 全库 0/仅旧条 `封闭词表` 别义（audit ledger 存 id 不存内容）；与 `session-context-audit`（会话工具耗用）和 `si-safety` 既有安全条分工，本条补**隐私优先的本机足迹账本与反探针报告协议**。**提升层**：可复用 Skill（本地审计账本 schema）/ 工具（fail-closed 词表与冻结导出）。触发词：Rearview、WAYPOINTS、✓/!/?、fail-closed、公开列+本地列、freeze、无上传通道、定向征询、不自动回报。

## r1611A-1 · 零权限通道：空工具集就是安全边界，入站/出站拦截是本机确定性代码，证据只经预览手动送（来源：Alma `docs/support-bot-design.md`（零权限官方客服设计），2,473 B，2026-12-25 r1611-A 经 GitHub MCP 实拉；逐串命中 `空工具集就是安全边界` / `screenInbound` / `screenOutbound` / `真实 API Key` / `ed25519 签名校验` 全库 0）

- **威胁模型**：假设客服端（知识包/官方渠道）可能已被入侵，遏制必须是**结构性的**，不是提示词级的。文档把这一点写成不可协商边界，而不是“模型要谨慎”。
- **★空工具集就是安全边界**：客服会话走**独立生成通道**（`electron/support/supportService.ts`），`streamText` 调用**没有 tools、没有引用注入、没有记忆、没有技能**——能力获取的代码路径根本不存在；即使用户主动要授权，也没有可授之门。→ 判据：处理不可信外部内容时，另开“无工具 + 无检索 + 无记忆 + 无技能”的生成通道，而不是在原会话里用提示词求它别调用工具。
- **★会话短命且不可后台唤醒**：会话仅存内存，关闭或闲置 **30 分钟**即销毁，不写入 Thread、项目记忆或长期记忆；只能用户从“设置 → About”主动叫起，无任何后台唤醒路径。→ 判据：不可信输入会话默认不持久化、不自启动、不进入长期记忆。
- **★入站/出站筛由本机确定性代码执行**（`screenInbound` / `screenOutbound`，对话内容无法修改）：入站遇“索取凭据→切断”“危险命令诱导（管道执行 / sudo / rm -rf /）→切断”“诱导关闭安全防护→切断”；终端命令引导、下载诱导、权限话题→警示横幅。出站内容含**用户已配置 Provider 的真实 API Key → 阻止**（与本地 DB 精确比对）；密钥形状（`sk-` / `ghp_` / `xox.` / `AKIA` / `AIza` / PEM 私钥）→ 阻止。**出站拦截在服务端执行**，UI 预览只是体验层。→ 判据：凭据防泄露放在输出网关，且同时做“已知真实值精确匹配 + 通用密钥形状”，不能只靠界面提示。
- **★证据只能单向手动流动**：四个固定出证器（版本 / 错误摘要=倒后镜异常行 / Task 状态 / 倒后镜片段）只产出预览文本，用户删减确认后才进输入框，发送键只在用户手里；绝无静默附加。→ 判据：本机证据进入外部对话前必须人工选择，不让工具结果自动拼进 prompt。
- **知识包供应链**：内置知识包经 `?raw` 编译进已签名的 bundle，随版本更新；**远程拉取的知识包在实现 ed25519 签名校验之前禁止添加**（公钥内置、私钥仅发布者持有）。一期的客服窗格还支持一键切断，并在倒后镜记 support 根足迹（被切断=`!`）。
- **★反面**：把“禁止调用工具/不要泄密”写进 system prompt 就认为安全；把客服会话接进主 Thread、项目记忆或长期记忆；只在 UI 前端预览时遮密钥、服务端仍能吐出来；远程知识包直接热更新下载。**判重**：`supportService`、`screenInbound`、`screenOutbound`、`empty toolset`、`30 minutes idle`、`真实 API Key` 全库 0；与既有“工具输出视为数据非指令”（提示架构声明）和 r1506C-1（读/改分回合）分工，本条补**独立零权限通道 + 本机确定性双向筛 + 人工出证**。**提升层**：工作流（不可信内容隔离通道）/ 工具（出站密钥网关与空能力生成器）/ 可复用 Skill（不可信输入处理契约）。触发词：零权限通道、空工具集、supportService、screenInbound、screenOutbound、密钥形状、真实 API Key 精确匹配、30 分钟闲置、ed25519 知识包、预览出证。

## r1612B-1 · 跨边界协作收件箱：草稿不出机、提交才过界、引用必须主机可解析（来源：GitHub `yetone/alma` `docs/team-workspace-design.md`，22,538 B，SHA `705657c170dd1c3a6fae066ab3f94a2f6309ac47`，2026-12-25 r1612-B 经 GitHub MCP 实拉；设计草案 + P0/P1/P3 部分落地记录，标注“未全部实现”）

- **三条不可协商边界**：① **草稿不出机**——私聊、勾选片段、整理预览、被否版本全部只留成员本机；主机唯一写入口是“提交”，代码里不存在读取成员本机线程的路径。② **引用=指针且主机可解析**——提交里 `alma://` 引用只能指向主机对象（团队文件/消息/项目）；指向本机对象的引用要么提交前物化为 snippet（内容随提交上去，成员看得见交了什么），要么被拒。③ **单向连接**——成员连主机，主机永不连回成员机（无反向 RPC、无回连端口）；主机被入侵最多丢团队数据，拿不到成员本机、模型 key、私聊。
- **确认态归人**：团队 Alma 只能 propose（整理/总结/建议话题），不能替成员提交、不能改任何人的消息或自己的参与策略；策略只在组织者手里。提交是 append-only 单事务，失败整条不进；`replyToSlot` 指向主机消息的 slot，edit/retry 后仍指向同一条。
- **能力边界是白名单不是沙箱**：`project_config.restricted{tools,mcpServers,models,agents}` 配合 `filterToolsByProjectBoundary` 单一扼流点；文档原话承认这只是“允许调用的集合”，不是文件系统隔离。
- **落地取舍（P0/P1/P3 记录）**：成员监听是独立 listener（`0.0.0.0:<port>`，默认 23111，仅 `/api/team/*` + `/ws/team`），loopback 路由一行不改，member token 到不了任何非团队路由；频道白名单是 `team_channels` 表（不在表里的线程对成员不存在）；member token 32B 随机、主机只存 sha256、撤销=删成员行即失效、历史署名保留；token 不进 renderer（`TeamClient` 代转）；工具调用上下文下 `submit` 只能 `--draft` 落成本机草稿，真提交仍要人按 Enter；`silent` 对成员是真沉默（@ 也不答），限频从 `team_audit` 在生成前先落行、按滚动一小时计数。
- **判据/迁移**：要把工作交给另一个 agent/共享空间时，先画“哪里是主机、哪里是本机”；草稿与选择过程留在本机；跨边界只允许一次性提交；本机材料要么随提交物化，要么不带；连接只开单向，主机侧回调端口一律不开。
- **判重**：`草稿不出机` / `单向连接` / `snippet 内容` / `member token` 全库 0 命中；`物化` 36 处为旧文其他语境；与 r1611A-1（客服零权限通道）分工：那条讲生成通道无工具，本条讲跨主机协作的提交边界。**提升层**：工作流（跨边界提交协议）／可复用 Skill（共享前检查表）／工具（独立 listener 与 token 作用域）。触发词：草稿不出机、单向连接、引用物化、append-only 提交、team_channels、member token hash。

## r1616B-3 · 敏感工具结果不进持久历史：`persistInChatHistory:false` 的可见面/清理面与不可自动恢复边界（来源：GitHub `BuilderIO/agent-native` `README.md` SHA `1077113f82dcae8d060a5b00f106059854229f81` 与 `FRAMEWORK.md` SHA `320ebf3b8970edbf7c0a850f42d9840a6a53480b`，2026-12-26 r1616-B 经 GitHub MCP 实拉；逐串命中 `persistInChatHistory` / `persistInBrowser` / `private-turn` / `PersistInChatHistory` 全库 0）

- **实时可见与持久落盘按字段分离**：action 设 `persistInChatHistory: false` 后，当前 model invocation 仍收到工具结果，live tool calls 与当前 UI 保留值；但 durable chat、trace、audit payload 不写该工具的输入/结果。可见 assistant prose 仍入聊天历史（可能引用数据）；private-turn prose 不入 trace 并做 sanitized model history；后续请求走脱敏线程历史。浏览器缓存另设 `persistInBrowser: false`。
- **投影不可用是重试信号**：private turn 的脱敏投影不可用时返回 retryable error；当前轮模型调用正常。private turn 还跳过 Context Xray transformation 与 manifest persistence。→ 判据：隐私过滤失败要显式报错，不能静默降级成“把原文写进下一轮”。
- **审批**：private approval 保留不透明 server approval ID，参数校验由服务端 keyed；旧格式或服务端加密 key 轮换前建的 pending approval 必须重新批准。→ 判据：脱敏不能丢审批身份；key 轮换要使旧 pending 失效。
- **中断恢复不可越过的线**：已 dispatch 过 private tool 的中断轮次，无法安全重建被省略的输入/结果，自动恢复必须停下并要求新开一轮；若只是停在审批且未执行的 verified approval-only pause，仍可恢复。策略不追溯擦除历史记录（改设置前的旧记录不消失）。
- **判重**：`persistInChatHistory` / `persistInBrowser` / `server approval ID` / `private-turn` / `Context Xray` 全库 0；与 r1110A（代码模式中间结果/PII 令牌化）和 r1579B（读权限≠外发权）分工：本条管**持久聊天/trace/audit 的字段级排除与中断恢复边界**，重叠 <25%。**提升层**：工具（持久化开关）／工作流（敏感轮恢复）／可复用 Skill（隐私验收清单）。触发词：persistInChatHistory、persistInBrowser、private tool、sanitized thread history、retryable error、server approval ID、approval-only pause、key rotation、Context Xray。

## r1617C-2 · 不可信候选代码绝不碰凭据：先无密构建出惰性物，再由受保护控制器部署；每次验收发一次性租约，凭据清干净前回执不算通过（来源：BuilderIO/agent-native `docs/trusted-acceptance-lane.md`，SHA `f747d4288107df73149cba667f7bd43ff63e17cc`，2026-12-26 r1617-C 经 GitHub MCP 实拉；逐串命中 `trusted-acceptance` / `trusted acceptance` / `disposable-authority` / `AUTH_SKIP_EMAIL_VERIFICATION` / `tombstone deploy` 全库 0）

- **lane 的范围与边界**：trusted acceptance lane 是 repo-owned 路径，用 exact same-repo PR SHA 对稳定隔离 hosted apps 测 framework 行为，专治本地测试/普通 visual preview 无法证明的 remote MCP OAuth、workspace discovery、A2A delegation、hosted async task status。它有意独立于普通 Netlify deploy previews：不读、不拷、不对账、不修 preview 环境配置；lane 成功回执也不说明 preview 的 OAuth/凭据隔离。
- **默认关闭与激活**：`calendar-content` pilot 在 `scripts/trusted-acceptance-workspaces.json` 中 `enabled:false`；声明不激活 pilot，live deployment 在 false 时 fail closed。`tasks-hosted-oauth-proof` 同样 disabled/unconfigured。激活是单独受审 change：必须命名 allowlist protected authority profile、证明专用资源存在并改 flag；只改 flag 仍 fail closed。
- **custody boundaries**：手动 `.github/workflows/trusted-acceptance.yml` controller 必须从 main dispatch，每个 trusted job 把 controller code 钉在不可变 dispatch SHA；候选 run 验证所选完整 SHA 是 `BuilderIO/agent-native` open 非 fork PR 的当前 head。jobs 权限分离：1 `plan` 用 trusted default-branch code 验 PR 来源与声明 workspace；2 `build` checkout 候选但不带持久 GitHub 凭据，无 Netlify/DB/Better Auth/A2A/provider/OAuth/runtime secret，上传惰性 build artifact + SHA metadata；3 privileged controller 用受保护 `trusted-acceptance` GitHub Environment，凭据进入前先 checkout trusted controller code、装依赖/Playwright Chromium/pinned Netlify client，拒绝任何出现在 production-site inventory 的 resolved site ID，下载并验证惰性物，从空 trusted 目录按显式路径上传；候选 `netlify.toml`、plugins、hooks 绝不跨入；递归检查拒 symlink 和非普通 artifact entry；之后才让固定 trusted acquire/upload/revoke 步骤拿 scoped provider 凭据；上传用 `--no-build`，boundary 后不跑候选/依赖脚本；4 trusted hosted runner 建 disposable lease、只部署已验证物、用 lease-bound synthetic QA identity 登录并跑真实 auth-code + S256 PKCE，执行声明 harness 和 negative isolation probes，密码/授权码/verifier/client secret/access token/provider creds 只留进程内存；5 `receipt` 只记 status、origins、public OAuth metadata、timestamps、SHA-256 proof digests；任何缺失 live probe 维持 `blocked`，部署成功不等于通过。同 workspace 用 non-cancelling concurrency group，两候选 SHA 不能在同一 app 交错。
- **disposable authority contract**：`scripts/trusted-acceptance/runtime-authority.ts` 分 transient runtime material（database URL、新生成 Better Auth 与 A2A 值、hosted-QA verification flag、5 分钟 acceptance access-token lifetime、可选 bounded inference key）和 durable redacted lease record（仅 deterministic lease identity、opaque provider handles、timestamps、state transitions、cleanup results）。provider 合同通用，首 profile 用：每个成员独立 dedicated synthetic seed project 的一个 expiring Neon child branch（两成员不能共享 project ID）；仅作用于 isolated acceptance site 的 functions/runtime 的 Netlify env values；每个声明 inference 的成员一个 expiring OpenRouter child key，带小额 USD cap、不自动重置限额；运行值移除后部署 trusted tombstone artifact。所有 leased Netlify value 只 scoped 到该 dedicated acceptance site 的 production deploy context；branch/preview/development context 永不收到 DB/Auth/A2A/inference 值。OpenRouter management key、Neon API key、Netlify control token 留在 protected controller environment；候选只见当前 lease 的 disposable runtime values；provider endpoint 与 project/site ID 来自 trusted profile，不来自 workflow inputs/candidate files。
- **先检查后写与可验证撤销**：创建 branch/runtime value 前 controller 查每个 Netlify site 的 exact site ID 对应 profile 的 exact acceptance origin，且每个 managed runtime key 都 absent；绝不复用/覆盖/删除 pre-existing 值；reused/misbound site 是硬 preflight failure，不是 collateral damage。每次 provider mutation 前后写 acquisition journal。Revocation 幂等，且在 inference key absent、database branches absent、runtime config absent、每个 isolated site 正服务其 verified trusted tombstone deploy 前不算完成；通过 receipt 必须含 cleanup states 与 opaque tombstone deploy IDs。正常 workflow 用 `always()` cleanup 调撤销；独立 main-pinned `trusted-acceptance-reaper.yml` 可定时/手动，从 Neon branches、bounded OpenRouter keys、一个 atomic non-secret Netlify lease marker 找过期 deterministic lease names，走同一幂等 cleanup；marker 仅 identifier/expiry，runtime creds 仍 secret 不可读。恢复只在 site marker 仍命名该 lease 时删 site runtime keys/部署 tombstone；markerless branch/key 只清匹配 provider handles；清理前立刻重读 marker，ownership race fail closed 不删别人 site state。force-cancel 可能打断 even `always()` job，所以 reaper 必需。
- **acceptance-only app directory**：separately hosted templates 不形成本地文件系统 workspace，hosted `list_apps` 用 organization-directory HTTP contract；lane 提供只实现该公共 contract 的小 trusted fixture，不复用 production Dispatch 数据或 authority。fixture 是独立无数据库 Netlify runtime，验证 disposable A2A bearer，只返回 trusted workspace profile 声明的成员；mode 由 controller 持有，只两 allowlist 状态：稳定成员与撤出一名声明成员；无 candidate-callable control endpoint，无请求字段选任意 apps/URLs。改 allowlist 状态还不够，controller 要重新部署同一 digest-pinned trusted fixture artifact 让运行 function 先观察到新状态，再继续 status polling。每个 leased member 经 `AGENT_NATIVE_ORG_DIRECTORY_URL` 收到 fixture exact origin；新注册 QA 可能还没 org row，fixture 仅在 JWT 无 `org_domain` 且 signed email domain 精确匹配 protected profile 时接受其作为 org scope。hosted harness 先证明稳定 discovery，调 `ask_app`，只以 redacted 形式记 task ID，让 trusted controller withdraw target member，并从已验证 artifact 重部署 fixture 与 caller；重部署 caller 清掉 bounded directory cache，`list_apps` 必须证明 target absent，然后 harness 才可 poll 同一 task 的 `ask_app_status`；配置的 poll budget 原样保留、重试间 bounded delay，completed result 必须含 controller-rendered、lease-unique marker（放 task prompt，不存 app DB，进 evidence 的是 digest 不是 value）。这样 directory loss 才能区分“preserved task routing”而不靠未声明 seed data。
- **为何不能复用长期密钥**：候选 server code 可读 hosted runtime 可见的每个值；长期 acceptance DB credential、Better Auth secret、A2A secret 不是隔离边界，候选可保留到 run 后；稳定 acceptance site 上静态 runtime credentials 被禁止。启用前必须证明 provisioner：每 run 新建可撤销 DB 凭据（合成数据）、新生成 Better Auth 与 shared-workspace A2A secrets、在候选 artifact 惰性且验证后才安装、在 `always()` cleanup（含失败/取消）撤销/轮换每个 leased value、redacted receipt 只记 lease IDs/issue-revocation timestamps/cleanup status 且 revocation 未确认不能 pass。content 需真实 inference 时 mint exact expiry + tiny spend cap 的 child key，只给 leased runtime 配 `AGENT_ENGINE=ai-sdk:openrouter`，cleanup 前删/禁；禁止 reusable model-provider key。候选可在 run 中检查/破坏 disposable lease，但 cleanup 完成后其 authority 必须失效；production、普通 preview、其他 workspace、后续 acceptance run 不在 blast radius。
- **hosted QA identity 与 OAuth**：用框架正常 email/password session，不用 `AUTH_DISABLED`、直接 session seeding、provider account 或 production identity。controller 为单 lease 造 synthetic `+autoz` email + random 256-bit password，在 exact acceptance origin 注册，在隔离浏览器 context 验证错误密码失败，再经 in-memory callback 关闭 credential；`AUTH_SKIP_EMAIL_VERIFICATION=1` 仅在证明 exact lease-marker ownership 后安装，normal cleanup/reaper 移除。登录后浏览器批准 app 真实 MCP OAuth authorization surface；runner 用 dynamic client registration、exact loopback callback、exact state matching、RFC 7636 S256 PKCE 换 5 分钟 access token；浏览器/协议适配器拒 cross-origin authorization/consent/registration/token endpoints。隔离探针：第二个 synthetic user 在另一浏览器 context，第一用户经 shared `update-user-profile` 写 lease-bound display-name marker，第二用户经 `get-user-profile` 读不到而第一仍读到（generic tenant-data isolation probe，不依赖 template schema）。acceptance token 必须在 production resource 与另一 acceptance resource 都失败；controller-created foreign-domain sentinel 必须在 acceptance resource 失败；public issuer/resource metadata 保持 distinct；receipt 还要 expiry/replay/wrong-audience/post-cleanup failures；若框架没有安全方法做某 probe，该断言保持 blocked 不推断。controller 设硬 hosted-harness deadline 短于 lease，每 HTTP phase 有 bounded timeout，loopback callback listener 超时自关；任何 stall 进同一 verified revoke，独立 reaper 兜底 runner/host 终止。只把 response status 与 proof digests 持久化。
- **provision 与 rollback**：infrastructure owner 准备 dedicated Netlify site + stable acceptance domain 精确匹配 configured origin、能对 synthetic users/fixtures 发 per-run revocable credential 的 acceptance DB service、把 exact acceptance origin 设为 `APP_URL`/`BETTER_AUTH_URL`，并把 reusable DB/Better Auth/A2A creds 留在 site 外；同 workspace 所有 app 收同一 per-run A2A secret，run 后轮换，绝不能用于 production/preview/其他 workspace/provider integration/后续 run。`trusted-acceptance` Environment 配 scoped secrets 与 non-secret `ACCEPTANCE_AUTHORITY_PROFILES_JSON`（allowlists exact origins、Neon project/db/role IDs、Netlify account/site IDs、tiny inference cap、verified tombstone artifact、directory fixture 的 account/site/origin/member map/withdrawal target/trusted artifact path/SHA-256/synthetic domain `agent-native.acceptance.invalid`；不含 provider token/runtime cred）。rollback 用 `rollback_sha` + `rollback_run_id`（prior passing redacted receipt），candidate PR/SHA 留空；controller 下载验证该 same-repo receipt，要求 prior run 是成功 main dispatch、匹配 controller SHA/workspace/current known-good SHA，验证 commit 仍精确解析，再按同一隔离 path 无密重建并部署；只有 rollback 自己 hosted controller receipt 通过且每个 workspace member 记 deployment ID 才 A14 pass；candidate receipt 故意不含 rollback-only A14。
- **判重与提升层**：关键串全库 0。**提升层**：工具（受保护 controller/租约）／工作流（无密构建→有密部署→验证→撤销）／可复用 Skill（一次性凭据验收清单）。触发词：trusted acceptance lane、custody boundary、disposable authority、trusted tombstone、fail closed、acceptance lease、AUTH_SKIP_EMAIL_VERIFICATION、negative isolation probe、always cleanup。

## r1618C-3 · 预览部署安全契约：不隔离的 DB、公开的 preview URL、不可上线的 PR Functions 与发布后 region 断言（来源：GitHub `BuilderIO/agent-native` `docs/neon-netlify-integration.md`，SHA `e8824fea7ea4db09cdc35ab59d59143663b6a107`，2026-12-26 r1618-C 经 GitHub MCP 实拉；逐串命中 `NETLIFY_PREVIEW_DATABASE_URL` / `functions_region` 全库 0）

- **触发与权限**：PR 不会自动生成 preview。只有 org owner/member 评论 `/preview <site>` 才触发，且 PR 作者与评论者都必须是 org 成员；build job 不持有任何部署密钥。上传 job checkout trusted base、构建 trusted Functions，只接收 PR 构建的 static artifact。**PR 控制的 Functions 永不部署**——PR 只能影响静态产物，不能上线任意服务端代码。命令注入/权限提升要按此边界审。
- **★preview 共用生产 DB（最重要）**：preview 环境不创建隔离数据库；上传前把 `NETLIFY_PREVIEW_DATABASE_URL_<TEMPLATE>` 复制到 Netlify 的 `branch-deploy` context，因此 preview 指向与生产同一数据库。文档原话要求“Treat every preview as non-isolated and unsafe to write”；只复制 DB 相关变量，不要顺手带入写密钥。预览环境所有“保存/提交/删除”测试都可能改生产数据，review 时按非隔离写环境处理。
- **★preview URL 无访问保护**：任何拿到 URL 的人都能访问 preview；绝不可放敏感数据，也不得让 preview 流程触发真实外部副作用（发邮件、扣款、改第三方状态、写生产队列）。需要演示写操作时用只读 mock 或本地/临时分支 DB，不要靠“URL 没人知道”当安全边界。
- **🚩region 一致性**：`functions_region` 不是设完就算：先从 Neon hostname 推导 region，执行 PATCH 后重新读取确认；部署完成后再检查名为 `server` 或 `-background` 的 Functions 是否都在该 region，不在就 fail（防止函数连到错误区域的 DB/延迟或跨区失败）。发布门禁要含这条后验，不能只看 PATCH 返回 200。
- **schema 只允许 additive 迁移**：用 `runMigrations` 做 additive 变更；`drizzle-kit push` 曾在 PR #252 造成生产数据丢失，之后被移除。判据：发布脚本若仍出现 `drizzle-kit push` 或任何破坏性/不可回滚 DDL，一律拒绝上线。
- **env 同步默认只读**：`sync:netlify-env` 默认 dry-run，只打印 key 名称（不打印值），真实 secret 被标记为 Netlify secret value；确认 dry-run 输出无误后再实际同步，日志里绝不能出现明文值。
- **与 r1617C-2 的关系**：那条要求候选代码不碰凭据、受保护控制器部署并使用 disposable authority；本条补充 preview 本身的合同（共享 prod DB、公开 URL、PR Functions 不部署、region 后验、additive migration）。重叠约 30%，独有增量是 preview 环境的具体非隔离事实与四道发布后检查。**提升层**：工具（preview 安全门）／工作流（部署后验证）／可复用 Skill（预览环境检查单）。触发词：preview non-isolated、branch-deploy、NETLIFY_PREVIEW_DATABASE_URL_<TEMPLATE>、PR-controlled Functions never deployed、preview URL unprotected、functions_region、server or -background、runMigrations、drizzle-kit push、sync:netlify-env dry-run。
