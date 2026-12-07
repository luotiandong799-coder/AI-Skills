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