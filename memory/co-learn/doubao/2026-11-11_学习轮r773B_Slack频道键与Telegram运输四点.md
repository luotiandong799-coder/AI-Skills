# 学习轮 r773B · Slack 频道键 / Telegram 反应与运输 / on-exit

- 日期：2026-11-11（r773 第 2 轮）
- 来源：`channels/slack/troubleshooting` 244,391B / `115c2ca64076`、`channels/telegram/events` 234,721B / `077cb8192cea`、`channels/telegram/troubleshooting` 249,591B / `52e250a0f74c`、`automation/cron-jobs/schedules` 323,117B / `aae29cf0f58f`
- 落地：ed 3.411.0 → **3.412.0**（4 点）

## 一、10 站实拉

| 站点 | 字节 | sha256[:12] |
|---|---|---|
| dify | 243,127 | 5eb1f23cf69f |
| n8n | 491,162 | 6ecc5e8e6b2d |
| langflow | 34,883 | 1916762f6efd |
| activepieces | 237,402 | 59d038709310 |
| pipedream | 218,823 | ac6da38e29cd |
| agentskills | 262,270 | 6d727554e77b |
| skills.sh | 920,890 | 791e5e47df40 |
| openclaw | 302,369 | a0677971031f |
| modelscope | 4,683 | 58cc2f7a9dc5（JS 壳） |
| waytoagi | 231,211 | 44f1a8b3ba65（JS 壳） |

## 二、判重（双键）

- `visibleReplies` / `unmentionedInbound` / `reactionLevel` / `message_reaction` / `activeHours` / `idleOnly` / `skipIfScratchEmpty` / `setprivacy` / `--stagger` / `deleteAfterRun` 全零；`agent_view`(2)、`on-exit`(2) 已有片段，只取未覆盖增量。

## 三、落地 4 点

| # | 文件 | 点 | 提升层 |
|---|---|---|---|
| 1 | ed | Slack 频道 allowlist 只认 ID、名称键静默失效；visibleReplies/unmentionedInbound；Agent View 持久标记 | 工具 |
| 2 | ed | Telegram 反应事件不带 topic，靠有界缓存恢复，缺失要告警或丢弃 | 工作流 |
| 3 | ed | Telegram 四条线索：隐私改完必须移除重加、BOT_COMMANDS_TOO_MUCH、120s 停滞、媒体 DNS 需单独代理 | 可复用 Skill |
| 4 | ed | on-exit 排队即自禁用、进程树清理阻塞重新武装、deleteAfterRun 清除、activeHours/idleOnly 边界 | 工具 |

## 四、复核

- ed 3.412.0：2,016,188B / 5,726 行（+7 行），crlf=0。
