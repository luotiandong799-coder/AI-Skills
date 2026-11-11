# 学习轮 r777C · Teams 回复落点与文件权限 / Discord 转发与论坛线程回执

- 日期：2026-11-11（r777 第 3 轮）
- 来源：`channels/msteams/messaging` 269,903B / `0725ac65bd8e`、`channels/msteams` 262,989B / `6e2fd3172a1d`、`channels/discord/messaging` 258,658B / `8f729f47b31e`、`channels/discord/threads-and-sessions` 251,149B / `0115e897ef57`
- 落地：ed 3.424.0 → **3.425.0**（4 点）

## 一、10 站实拉

| 站点 | 字节 | sha256[:12] |
|---|---|---|
| dify | 243,127 | 18bee566fcff |
| n8n | 491,162 | 6ecc5e8e6b2d |
| langflow | 34,883 | 1916762f6efd |
| activepieces | 240,087 | 3fde865e91ec |
| pipedream | 218,823 | ac6da38e29cd |
| agentskills | 262,270 | 6d727554e77b |
| skills.sh | 920,747 | 88f548e5c823 |
| openclaw | 302,369 | a0677971031f |
| modelscope | 4,683 | e483e6a7f8ec（JS 壳） |
| waytoagi | 231,211 | 1c2353027c1f（JS 壳） |

子页实拉：`channels/telegram` 263,750B / `26aeb9a3a6c8`、`channels/discord` 268,948B / `df4cd27ec2a2`、`gateway/security` 259,278B / `aa01c52051ef`、`channels/msteams` 262,989B / `6e2fd3172a1d`；加挖 `channels/msteams/messaging`、`channels/discord/messaging`、`channels/discord/threads-and-sessions`、`gateway/security/rate-limiting`、`gateway/security/prompt-injection`、`channels/telegram/transports`、`channels/msteams/authentication`、`gateway/security/secrets-and-storage`。
404 记录（勿原样重试）：`channels/telegram/message-behavior`、`channels/discord/message-behavior`、`gateway/security/audit`；真实路径为 `.../messaging`、`gateway/security/audit-checks`。

## 二、判重（双键）

- `sharePointSiteId`/`Graph 权限` 零命中；`forwarded` 仅命中长粘贴对照，命令分类未落；`thread-create`/`failedChunkDelivery` 零命中。
- 限流（128 并发槽等）已在 r759C 落地、注入竞技数据已在 r758C 落地、Telegram 保留路径已在 r770B 落地——本轮均不重复，改取 Teams/Discord 增量。

## 三、落地 4 点

| # | 文件 | 点 | 提升层 |
|---|---|---|---|
| 1 | ed | Teams `replyStyle` 四级解析 + 由 `requireMention` 推出的隐式默认 + 线程根回挂 | 工具 |
| 2 | ed | Teams 频道文件需 Graph 权限与 `sharePointSiteId`、Graph 动作逐请求复核、取消不回滚 | 工作流 |
| 3 | ed | Discord 转发文字不算命令、元数据剥离、群 DM 默认关、slash 会话键、announce 折叠 | 工具 |
| 4 | ed | Discord 论坛线程投递回执语义（delivered/unknown、空线程无回执、historyLimit） | 工作流 |

## 四、复核

- ed 3.425.0：2,130,746B / 5,818 行（+7 行），crlf=0。
