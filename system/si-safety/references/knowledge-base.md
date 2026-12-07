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
