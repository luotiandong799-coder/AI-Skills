# wb-workspace-architecture 细则下沉 · 知识库

## r1236C-1 · 浅克隆边界是共享的：链接工作树跟着基库一起浅；修浅只能在维护窗口里做，且未修完不能撤边界

来源：docs.openclaw.ai `concepts/managed-worktrees` 27,442 词，2026-12-11 r1236C 本轮实拉；逐串命中 `Linked worktrees share the base's shallow boundary.` / `Do not run git fetch or git pull with --depth, --shallow-since, or --shallow-exclude in a managed base or its linked worktrees.` / `Git has no repository setting that prevents an explicit depth fetch, so an already-running agent can still make the shared clone shallow until an operator repairs it.` / `The shallow boundary is removed only after complete history arrives, with Git's shallow lock held for the maintenance operation.`

- **一个基库一套历史边界**：所有链接工作树共享基库的浅边界——基库被弄浅，所有工作树跟着浅，工作树里“历史不全”不是它自己的问题。
- **禁止在受管基库/工作树里带深度拉取**：不要用 `--depth`、`--shallow-since`、`--shallow-exclude`；要某个 ref 就整取，blob 过滤器照样生效。
- **Git 拦不住**：没有仓库级设置能阻止显式深度拉取，所以“已经跑起来的 agent”仍可能把共享克隆弄浅，只能靠人工修。
- **修浅是维护窗口操作**：整史拉取可能耗时数分钟并一直持有 checkout 生命周期租约，失败会留浅（含认证失败）；只有完整历史到齐、且持有 Git shallow 锁时，才移除浅边界；上游本身是浅的，原边界保持不变。
- **落地口径**：工作区“历史不全”先看基库边界，不要在工作树里反复 fetch 补历史；要修就停下来做一次整史维护，不要边跑边补。
- **提升层**：工具（clone/worktree 配置）/ 工作流（维护窗口与租约）。触发词：shallow boundary、linked worktree、--depth、checkout lifecycle lease。

## r1237A-2 · shell 沙箱默认继承全部环境变量（含密钥），且它对文件工具/网络工具/钩子/MCP 一律无效，默认还是 fail-open
- **原文事实**（Claude Code《Configure the sandboxed Bash tool》`https://code.claude.com/docs/en/sandboxing.md`，2026-12-11 r1237A 本轮实拉 15,406 词；逐串命中 `Environment variables | Inherited from Claude Code, including any secrets in its environment` / `CLAUDE_CODE_SUBPROCESS_ENV_SCRUB` / `The sandbox covers shell commands only` / `command hooks, local MCP servers, plugin monitors, LSP servers, and helper commands such as your status line command and apiKeyHelper run with your full access` / `By default, when the platform doesn't support the sandbox or the dependency check at startup fails, Claude Code runs commands without sandboxing` / `sandbox.failIfUnavailable` / `Network | No direct route out. Connections go through a proxy on your machine ... which start empty`）
- **判据**：① **边界三问**——挡不挡文件、挡不挡网络、挡不挡环境变量。大多数“沙箱”只做前两项，环境继承这条缝会把 `ANTHROPIC_API_KEY`/云凭证直接递给被沙箱的子进程；要做的是子进程环境清洗（`CLAUDE_CODE_SUBPROCESS_ENV_SCRUB`）或干脆不把密钥放进父进程环境。② **覆盖错位**：只包 shell 的边界，对 Read/Write/WebFetch/hooks/MCP/LSP/状态栏脚本全量放行，所以“已开沙箱”不等于“整体受控”，整体隔离必须把进程本身放进容器或 VM。③ **默认方向是 fail-open**：平台不支持或依赖检查失败就退化为无沙箱执行，需要“安全门”语义时必须显式设 `failIfUnavailable`，否则一次依赖缺失就静默降级。④ 网络侧默认 allowlist 为空、无直连、只走本机代理；验证方法：`curl --noproxy '*' https://example.com` 应报 DNS 失败，`touch ~/sandbox-probe` 应报 `Operation not permitted`——**在 `!` 提示符里自己敲是测不出来的，那里通常不走沙箱**。
