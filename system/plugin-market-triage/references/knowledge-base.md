# plugin-market-triage 知识库

## r1159B-1 · manifest 路径三分：替换 / 追加 / 合并（来源：docs.claude.com/en/docs/claude-code/plugins-reference 2026-12 r1159B 实拉；逐串命中 `Replaces the default: commands, agents, outputStyles, experimental.themes, experimental.monitors` / `Adds to the default: skills` / `Own merge rules: hooks, MCP servers, and LSP servers` / `Claude Code v2.1.140 and later flags the ignored folder in /doctor`）

- **替换类**：写了 `commands` / `agents` / `outputStyles` / `experimental.themes` / `experimental.monitors` 的自定义路径后，**默认目录不再扫描**；要保留默认必须显式列出，如 `"commands": ["./commands/", "./extras/"]`。
- **追加类**：`skills` 永远扫默认 `skills/`，自定义目录与之并存。
- **合并类**：`hooks` / `mcpServers` / `lspServers` 按各自合并规则组合，不是覆盖。
- **判据**：**插件装了但某组件"消失"，先看 manifest 是否写了同名路径键**；v2.1.140+ 在 `/doctor`、`plugin list`、`/plugin` 详情页会标出被忽略的默认目录。
- **版本语义**：`version` 写了就锁该字符串，不写回退到 git commit SHA（每个 commit 都算新版本）；`dependencies` 可带 semver（`~2.1.0`）约束依赖插件。
- **提升层**：工具 + 治理。触发词：plugin.json 路径、替换默认目录、skills 追加、hooks 合并、v2.1.140、/doctor 忽略目录、version 锁版、git SHA 回退、dependencies semver。

## r1159B-3 · monitors 的生命周期与信任面（来源：同上《Monitors》；逐串命中 `starts the first time the named skill in this plugin is dispatched` / `Disabling a plugin mid-session does not stop monitors that are already running` / `delivers every stdout line to Claude as a notification` / `run unsandboxed at the same trust level as hooks`）

- **两种启动时机**：`when: "always"`（默认）会话启动与插件重载即起；`when: "on-skill-invoke:<skill>"` 首次派发该技能才起，懒启动省常驻进程。
- **禁用不停已启的进程**：中途禁用插件不会停掉已运行的 monitor，它们只随会话结束退出；要彻底停=重启会话。
- **每行 stdout = 一条通知**：直接进模型上下文，日志噪声会持续吃 token，脚本必须自己过滤。
- **无沙箱、与 hooks 同级信任**，命令支持 `${CLAUDE_PLUGIN_ROOT}` / `${user_config.*}` / 环境变量替换。判据：**装插件先查 `monitors/` 或 `experimental.monitors`**，不需要就整插件禁用并重启。
- **提升层**：工具 + 治理。触发词：plugin monitors、on-skill-invoke、懒启动、禁用不停、stdout 变通知、unsandboxed、monitors.json、experimental.monitors。