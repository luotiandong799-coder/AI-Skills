# 学习轮 r780C · Discord 媒体 SSRF / 账号 reason 行 / 语音转写双输入 / 长轮询游标

- 日期：2026-11-11（r780 第 3 轮）
- 来源：`channels/discord/troubleshooting` 253,647B / `d5ef9c67fe7c`、`channels/telegram/media` 249,987B / `1302c694e922`、`channels/telegram/transports` 250,224B / `7d860646d492`
- 落地：ed 3.433.0 → **3.434.0**（4 点）

## 一、10 站实拉

| 站点 | 字节 | sha256[:12] |
|---|---|---|
| dify | 243,127 | 18bee566fcff |
| n8n | 491,162 | 6ecc5e8e6b2d |
| langflow | 34,883 | 1916762f6efd |
| activepieces | 240,087 | 246f35cfa3d1 |
| pipedream | 218,823 | ac6da38e29cd |
| agentskills | 262,270 | 6d727554e77b |
| skills.sh | 915,848 | 9f1865d6f63a |
| openclaw | 302,369 | a0677971031f |
| modelscope | 4,683 | e7f51ec05e72（JS 壳） |
| waytoagi | 231,211 | 78215719786b（JS 壳） |

## 二、判重（双键）

- `album` 零命中但 Telegram 相册 10 张已在 r770C（5670 段）覆盖 → 弃用该点。
- `preserve-symlinks`（r773A 5718）、Telegram webhook 保留路径（r772A 5658）、`[[audio_as_voice]]` 出站切换已有 → 只取增量。
- 新增命中：`allowIpv6UniqueLocalRange`、`starting account (reason`、语音转写"原文判提及"、长轮询游标提交点。

## 三、落地 4 点

| # | 文件 | 点 | 提升层 |
|---|---|---|---|
| 1 | ed | Discord 附件/贴纸下载不继承 `browser.ssrfPolicy` 私网豁免，需 `allowedHostnames`/IPv6 ULA 白名单 | 工具 |
| 2 | ed | `[account] starting account (reason: …)` 六类原因；reconnect/resume 不算重启；stall 标签不等于重启 | 工作流 |
| 3 | ed | 语音转写双输入：喂模型按"机器生成不可信"，提及判定用原文；`[[audio_as_voice]]` 才发语音条 | 可复用 Skill |
| 4 | ed | 长轮询游标在提交进 durable ingress queue 后才前移；webhook 以 Telegram secret 头为认证边界、`publicOrigin` 不替代映射 | 工作流 |

## 四、复核

- ed 3.434.0：2,186,223B / 5,881 行（+7），CRLF=0。
