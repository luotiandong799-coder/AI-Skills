# 学习轮 r771B · Slack ack 反应 / Slack 线程三层隐式提及 / Telegram dice 与话题特例

- 日期：2026-11-11（r771 第 2 轮）
- 来源：`channels/slack/messaging` 275,271B / `be7659a8b903`、`channels/slack/threads-and-sessions` 249,281B / `2c6519f7030b`、`channels/telegram/messaging` 298,939B / `732378eec8d5`、`channels/telegram/threads-and-sessions` 238,208B / `581f1c076d80`
- 落地：ed 3.405.0 → **3.406.0**（4 点）

## 一、10 站实拉

| 站点 | 字节 | sha256[:12] |
|---|---|---|
| dify | 243,127 | 5eb1f23cf69f |
| n8n | 491,162 | 6ecc5e8e6b2d |
| langflow | 34,883 | 1916762f6efd |
| activepieces | 237,402 | aa0ddb6babf6 |
| pipedream | 218,823 | ac6da38e29cd |
| agentskills | 262,270 | 6d727554e77b |
| skills.sh | 922,105 | 862117c55cb0 |
| openclaw | 302,369 | a0677971031f |
| modelscope | 4,683 | 36e637da2f3b（JS 壳） |
| waytoagi | 231,211 | 906ae851b8c0（JS 壳） |

## 二、判重（双键）

- `ackReaction` / `statusReactions` / `thread_ts` / `initialHistoryLimit` / `joinIntro` / `has_topics_enabled` / `:topic:` / `Dice` 全零。
- `dmScope` 3 处（仅提及），本轮取 Slack ack 作用域、线程隐式提及三开关、Telegram dice 与入群介绍、论坛话题 1 号特例。

## 三、落地 4 点

| # | 文件 | 点 | 提升层 |
|---|---|---|---|
| 1 | ed | ackReaction 四段解析链 + 唯一全局 scope + statusReactions 只在真失败短闪、成功不闪 | 工具 |
| 2 | ed | Slack 线程：会话键映射、root 预种、historyScope/inheritParent/initialHistoryLimit、replyToBot/threadParticipation/requireMentionInBotThreads、off 连标签一起禁但仍留 root | 工作流 |
| 3 | ed | Telegram dice 折叠 `[Dice 🎲 = 4]`、裸 roll 走未提及路径、回复 bot 算隐式提及；joinIntro 只用 room 元数据、不声称历史、默认开仅群 | 可复用 Skill |
| 4 | ed | 论坛话题：`:topic:<id>`、拒绝 0、General topic 1 号发送省略 thread_id 但 typing 必须带、topic 继承除 agentId、ACP topic 绑定与生命周周期 | 工具 |

## 四、复核

- ed 3.406.0：1,953,342B / 5,684 行（+7 行），crlf=0。
