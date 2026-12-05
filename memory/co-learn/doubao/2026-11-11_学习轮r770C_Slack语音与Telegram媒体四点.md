# 学习轮 r770C · Slack 语音边界 / 附件下载证据 / 媒体五类 / Telegram 相册与富消息

- 日期：2026-11-11（r770 第 3 轮）
- 来源：`channels/slack/media` 259,352B / `a515536c8457`、`channels/telegram/media` 249,987B / `1302c694e922`、`channels/telegram/rich-messages` 259,803B / `d4ec5cade71a`；另实拉 `channels/access-groups` 261,602B / `ffc46d216a53`（基础已由 r756A 覆盖，不重复落地）
- 落地：ed 3.403.0 → **3.404.0**（4 点）

## 一、10 站实拉

| 站点 | 字节 | sha256[:12] |
|---|---|---|
| dify | 243,127 | 7c3530c00bd9 |
| n8n | 491,162 | 6ecc5e8e6b2d |
| langflow | 34,883 | 1916762f6efd |
| activepieces | 237,402 | aa0ddb6babf6 |
| pipedream | 218,823 | ac6da38e29cd |
| agentskills | 262,270 | 6d727554e77b |
| skills.sh | 925,680 | c47eb8ac6044 |
| openclaw | 302,369 | a0677971031f |
| modelscope | 4,683 | de9c0ee2b97e（JS 壳） |
| waytoagi | 231,398 | 5755e0c19001（JS 壳） |

## 二、判重（双键）

- `richMessages` / `album` / `audio clip` / `message.senders` / `download-file` / `files.info` / `attachment placeholder` 全零。
- `accessGroups` 2 处（r756A 已讲"命名名单本身不授权"），`[[audio_as_voice]]` 12 处（Telegram 语音已覆盖）→ 本轮只取 Slack 语音边界、附件下载证据链、媒体五类路由、Telegram 相册与富消息契约。

## 三、落地 4 点

| # | 文件 | 点 | 提升层 |
|---|---|---|---|
| 1 | ed | Slack：Slackbot 听写不外发、audio clip 下载+归一+转写、files:read、无字幕语音靠 spoken mention pattern、先授权后转写、失败即丢弃、echo 后置 | 工具 |
| 2 | ed | Slack 附件下载：fileId 来源、threadId 必须线程内共享、files.info 新鲜证据、过期 URL 重查、返回既有工件、取消/撤销不产出、清理只删自建 | 工作流 |
| 3 | ed | Slack 媒体五类：audio/image/PDF/其他/线程根文件，per-file mediaMaxMb 20MB，PDF 不自动转视觉 | 可复用 Skill |
| 4 | ed | Telegram：相册 ≤10 张按序分组、caption 首张、超限另发、带按钮独立发；富消息默认 HTML 子集、richMessages 10.3 契约、实体解码一次、caption 仍 1024 | 工具 |

## 四、复核

- ed 3.404.0：1,935,817B / 5,670 行（+8 行），crlf=0。
