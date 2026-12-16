# 学习轮 r874B · ClickClack 配置分层、轻路径授权与出站配额

- 日期：2026-11-15（r874 第 2 轮）｜来源：`channels/clickclack`（31,148B，配置/目标/权限/排障节）
- 落地：ed 3.715.0 → **3.716.0**（6 点）

## 一、10 站实拉

| 站点 | 字节 |
|---|---|
| dify | 234,767 |
| n8n | 492,201 |
| langflow | 34,883 |
| activepieces | 235,783 |
| pipedream | 207,954 |
| agentskills | 249,563 |
| skills.sh | 906,052 |
| openclaw | 305,021 |
| modelscope | 4,683（JS 壳） |
| waytoagi | 231,513（JS 壳） |

## 二、落地 6 点

| # | 点 | 提升层 |
|---|---|---|
| 1 | `apiBaseUrl` 与 `baseUrl` 分工；WS ping 失效才重连 | 工具 |
| 2 | 账号已配置三件齐；`tokenFile` 优先；workspace 启动解析 | 工具 |
| 3 | `replyMode:"model"` 跳过 agent 流水线，需 `allowAgentIdOverride` 信任位 | 工具 |
| 4 | 命令菜单整体替换、best-effort、需 `commands:write`、失败不阻塞 | 工作流 |
| 5 | 关联证据只走 `agent` 模式；`X-Correlation-ID` 仅标识符 | 工具 |
| 6 | 三类 target；`mediaMaxMb` 三级回退 + 64 MiB 硬顶；`chn_` ≠ Discord ID | 工具 |

## 三、复核

- ed **3.716.0**：4,155,635B / 7,752 行（+8），CRLF=0，无软连字符。
- 未重复落：讨论频道收养/媒体 nonce/进度开关/门控/托管字段（r869A-C + r873A 已覆盖）。
