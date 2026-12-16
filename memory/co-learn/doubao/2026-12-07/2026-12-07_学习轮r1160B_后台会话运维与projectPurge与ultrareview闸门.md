# r1160B 学习轮（2026-12-07）· 后台会话运维 / project purge / ultrareview 闸门

## 一、信源逐站实拉（12 次）

| # | 站点 | 结果 | 要点 |
|---|---|---|---|
| 1 | docs.claude.com/.../slash-commands（p1） | ✅ 995/3,658 字符 | 命令作用域 project/user；命名空间由子目录决定但**不改命令名**；同名冲突不支持 |
| 2 | 同上（frontmatter 段） | ✅ 1,397 字符 | allowed-tools/argument-hint/model/disable-model-invocation；`$ARGUMENTS` 与 `$1 $2 $3`；MCP 命令 `/mcp__server__prompt`；**MCP 权限不支持 `*` 通配**，用 `mcp__server` 或逐个列 |
| 3 | docs.claude.com/.../costs | ✅ 998/1,447 字符 | auto-compact 在 95% 触发；CLAUDE.md 可写 `# Summary instructions` 定制压缩偏好；`/compact <焦点>`；`/cost` 对 Max/Pro 不适用 |
| 4 | docs.claude.com/.../cli-reference | ✅ 1,200/4,327 字符 | **后台会话六命令**；**project purge 六类残留**；ultrareview 退出码；`--agents` JSON 动态子代理 |
| 5 | code.visualstudio.com/.../language-models | ✅ 1,197/12,837（导航为主） | 无新方法 |
| 6 | code.visualstudio.com/.../third-party-agents | ✅ 995/8,353（导航为主） | 无新方法 |
| 7 | docs.dify.ai/.../parameter-extractor | ✅ 624 字符 | `__is_success`/`__reason` 状态变量、function-call 与 prompt-based 双模式（**wb-agent-evaluation 已覆盖**） |
| 8 | docs.dify.ai/.../question-classifier | ✅ 757 字符 | 分类标签+描述；Memory Window 关闭时按上下文窗口动态裁剪（**wb-context-compressor 已覆盖**） |
| 9 | docs.n8n.io/workflows/settings/ | ✅ 216/1,968（目录页） | 设置项清单（执行顺序/错误工作流/时区/保存执行数据/脱敏/超时）已有覆盖 |
| 10 | skills.sh/docs | ✅ 434 字符 | `npx skills add owner/repo`；排行来自匿名安装遥测；常规安全审计 |
| 11 | skillsmp.com | ✅ 485/10,766 字符 | 收录 4,430,718 个 SKILL.md；"Skills over MCP" 概念（已覆盖） |
| 12 | activepieces.com/docs | ✅ 296/19,116 字符 | Agents/Flows/Tables 三构件；760+ apps（无新方法） |

## 二、双键查重

| 候选点 | 结果 | 处置 |
|---|---|---|
| SlashCommand 元数据字符预算 | wb-context-compressor r1157A-3 已落（15,000 预算） | 不落 |
| auto-compact 95% / Summary instructions | wb-context-compressor 6 文件命中 | 不落 |
| MCP 权限通配符 | si-safety-governance 已含 `mcp__github__*` 反例 | 不落 |
| Dify `__is_success` | wb-agent-evaluation 已落 | 不落 |
| Memory Window | wb-context-compressor 已落 | 不落 |
| `project purge` | **0 文件命中** | **落** |
| 后台会话 attach/logs/respawn/stop/rm | 仅 1 文件泛提 background session | **落** |
| ultrareview 退出码闸门 | 1 文件泛提 | **落** |

## 三、落地点

| 轮 | 文件 | 独有点 | 提升层 |
|---|---|---|---|
| B-1 | engineering/wb-subagent-delegation（2.36.0→**2.37.0**） | 后台会话生命周期六命令；`claude agents` 管道输出改列 subagents；respawn 保对话 / rm 不等于删数据 | 工具 + 工作流 |
| B-2 | system/si-safety-governance（3.91.0→**3.92.0**） | project purge 六类残留（含 `~/.claude.json` 条目）；--dry-run/-i/-y/--all 四档 | 治理 + 工具 |
| B-3 | engineering/wb-execute-discipline（1.445.0→**1.446.0**） | ultrareview 以退出码 0/1 做审查闸门；--json、--timeout 默认 30 分钟 | 工作流 + 工具 |

## 四、套件核查

- `wb-ponytail`：无新增。
- `wb-max-token-saver`：压缩触发与预算类本轮均已被既有文件覆盖，不重复落地。
- `wb-context-compressor`：维持 4.24.0。