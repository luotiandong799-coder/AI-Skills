# 学习轮 r897B · reviewer 三旋钮、评审摘录不脱敏、PATH 三套规则、环境隐藏依赖

- 日期：2026-11-16（r897 第 2 轮）｜来源：`tools/exec`（64,013B）
- 落地：ed 3.784.0 → **3.785.0**（4 点）

## 一、10 站实拉

| 站点 | 字节 |
|---|---|
| dify | 234,767 |
| n8n | 492,235 |
| langflow | 34,883 |
| activepieces | 237,126 |
| pipedream | 213,843 |
| agentskills | 249,563 |
| skills.sh | 917,359 |
| openclaw | 305,103 |
| modelscope | 4,683（JS 壳） |
| waytoagi | 232,528（JS 壳） |

## 二、落地 4 点

| # | 点 | 提升层 |
|---|---|---|
| 1 | reviewer.thinking 独立档位；1,024 verdict + 有界 thinking；两阶段 timeoutMs 超时即人工；single-use 批准；ask=always 不持久 | 工具·工作流 |
| 2 | embedded reviewer 有界摘录按来源标注、不做 secret masking；gateway 先过 mutable-file 绑定（heredoc 等仍拒） | 工具·工作流 |
| 3 | PATH 三类 host 规则；env.PATH 被拒；daemon 最小 PATH；pathPrepend 对抗 zshenv；sandbox 内部前置 | 工具·工作流 |
| 4 | launcher 起前解析路径（symlink 不重定向在跑命令）；uv 项目约定写 AGENTS.md；macOS LaunchAgent LAN 权限/EHOSTUNREACH | 工作流·工具 |

## 三、复核

- ed **3.785.0**：4,523,216B / 8,218 行（+6），CRLF=0。
- 判重备注：6583/6624 已占 mode 映射、strictInlineEval、派发链绑定；8039–8151 已占内存/I-O/core limit；`verdict budget`/`reviewer.timeoutMs`/`excerpt`/`secret masking`/`pathPrepend`/`EHOSTUNREACH`/`uv run` 均 0 命中。
