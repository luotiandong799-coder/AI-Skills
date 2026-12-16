# r1159C 学习轮（2026-12-07）· 记忆三作用域 / output style 接管面 / 插件 channels 注入面

## 一、信源逐站实拉（10 次）

| # | 站点 | 结果 | 要点 |
|---|---|---|---|
| 1 | docs.claude.com/en/docs/claude-code/memory | ✅ 1,322 字符 | 四层记忆位置（enterprise/project/user/local deprecated）；`@path` 递归 import 最大 5 跳；代码块内不解析 import；向上递归到根；子树 CLAUDE.md 懒加载；`#` 快捷存、`/memory` 编辑、`/init` 生成 |
| 2 | code.visualstudio.com/docs/copilot/agents/memory（p1） | ✅ 1,598 字符 | memory tool（`github.copilot.chat.tools.memory.enabled`）；User/Repository/Session 三作用域表 |
| 3 | 同上（p2） | ✅ 1,397 字符 | **User 仅前 200 行自动加载**；Session 结束即清；Copilot Memory 仓库级、默认关、**用前校验**、**28 天过期**；只能 Clear All |
| 4 | code.visualstudio.com/docs/copilot/agents/planning | ✅ 1,600 字符 | Plan agent + todo list；Plan 把计划写进 session memory 的 `plan.md` |
| 5 | docs.claude.com/en/docs/claude-code/output-styles | ✅ 1,355 字符 | style 直接改系统提示并**排除编码指令**（`keep-coding-instructions`）；下个会话生效保缓存；`force-for-plugin` 覆盖用户设置、先加载者赢 |
| 6 | docs.claude.com/en/docs/claude-code/common-workflows | ✅ 598 字符（目录页） | resume / worktree 并行 / plan before edit / 子代理研究 / 管道化（均已覆盖） |
| 7 | docs.dify.ai/en/guides/workflow/node/knowledge-retrieval | ✅ 242 字符 | 检索节点四步链（无新方法） |
| 8 | docs.n8n.io/workflows/executions/ | ✅ 413 字符 | 仅**生产执行**计入配额、手动执行不计；执行数据可脱敏 |
| 9 | www.waytoagi.com | ✅ 63 字符 | 首页导航（无新方法） |
| 10 | www.deeplearning.ai/short-courses/ | ✅ 498 字符 | 课程目录：Agentic AI 9h55m、AI Prompting for Everyone 7h4m（无新方法） |

不可用：无。`concepts-agents`（Langflow）本轮仍 404。

## 二、双键查重

| 候选点 | 结果 | 处置 |
|---|---|---|
| CLAUDE.md 四层 / import / 子树懒加载 | r1152A、r1157B 已落 | 不落 |
| hooks 五类型 / PermissionDenied / PostToolBatch | r242B、r1151C 等 44 文件命中 | 不落 |
| Plan agent / todo list | 早期 r24x 已覆盖 | 不落 |
| VS Code 记忆三作用域 + 200 行 + 28 天过期 | mi-memory 0 命中该组合 | **落** |
| output style 排除编码指令 / 下会话生效 / force-for-plugin | `force-for-plugin` 全库 **0 文件**命中 | **落** |
| 插件 channels 消息注入 | plugin-market-triage 0 命中 | **落** |

## 三、落地点

| 轮 | 文件 | 独有点 | 提升层 |
|---|---|---|---|
| C-1 | meta/mi-memory（2.37.0→**2.38.0**） | 三作用域分工；User 前 200 行硬顶；Copilot Memory 28 天过期 + 用前校验 + 默认关；删除只能整组清 | 工具 + 工作流 |
| C-2 | defaults/wb-ponytail（1.105.0→**1.106.0**） | output style 改系统提示并默认关掉编码指令；下会话生效保缓存；`force-for-plugin` 静默覆盖用户设置、多插件先加载者赢；与 CLAUDE.md/--append-system-prompt 三分 | 工具 + 治理 |
| C-3 | system/plugin-market-triage（1.3.0→**1.4.0**） | channels 为第六类组件：绑定 mcpServers、外部消息注入会话、按不可信输入处理 | 工具 + 治理 |

## 四、套件核查

- `wb-ponytail`：新增 output style 接管面后，"精简输出"不再默认等于"改系统提示"，已注明保留验证纪律；本轮升版合理。
- `wb-max-token-saver`：200 行记忆硬顶与 28 天过期属上下文预算，已落 mi-memory，不重复。
- `wb-context-compressor`：本轮无新增，维持 4.24.0。