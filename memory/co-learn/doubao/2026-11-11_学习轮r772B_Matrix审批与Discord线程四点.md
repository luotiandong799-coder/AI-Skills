# 学习轮 r772B · Matrix 审批结构键 / 直聊修复 / Discord 线程历史

- 日期：2026-11-11（r772 第 2 轮）
- 来源：`channels/matrix/rich-messages` 233,467B / `d234aa369f11`、`channels/matrix/accounts-and-homeservers` 254,095B / `e24bd9210293`、`channels/discord/threads-and-sessions` 251,149B / `0115e897ef57`、`channels/discord/setup` 262,178B / `80fab9c0b57c`
- 未取到：`channels/matrix/push-rules`、`channels/matrix/matrix-presentation`、`channels/matrix/matrix-migration` 均 404（不编造）
- 落地：ed 3.408.0 → **3.409.0**（4 点）

## 一、10 站实拉

| 站点 | 字节 | sha256[:12] |
|---|---|---|
| dify | 243,127 | 5eb1f23cf69f |
| n8n | 491,162 | 6ecc5e8e6b2d |
| langflow | 34,883 | 1916762f6efd |
| activepieces | 237,402 | 59d038709310 |
| pipedream | 218,823 | ac6da38e29cd |
| agentskills | 262,270 | 6d727554e77b |
| skills.sh | 922,105 | 862117c55cb0 |
| openclaw | 302,369 | a0677971031f |
| modelscope | 4,683 | cc3c85d1d9f2（JS 壳） |
| waytoagi | 231,211 | 74b9a4d27511（JS 壳） |

## 二、判重（双键）

- `com.openclaw.approval` / `execApprovals` / `com.openclaw.presentation` / `direct repair` / `dangerouslyAllowPrivateNetwork` / `dmHistoryLimit` / `applicationId` / `Send Messages in Threads` 全零；`m.direct` 1 处、`historyLimit` 4 处仅零散。

## 三、落地 4 点

| # | 文件 | 点 | 提升层 |
|---|---|---|---|
| 1 | ed | 审批挂 `com.openclaw.approval`、长提示只挂第一块、execApprovals 四字段与三类授权差异 | 工具 |
| 2 | ed | `direct repair` 三步只改 `m.direct` 不删房；多账号 defaultAccount/提升/私有网 SSRF 开关 | 工作流 |
| 3 | ed | Discord 历史由平台拥有、不建归档、线程用精确频道、inheritParent 默认 false、model-only 回落 | 可复用 Skill |
| 4 | ed | 上线三件 ID + Send Messages in Threads 权限 + token SecretRef + applicationId 跳过限流 REST | 工具 |

## 四、复核

- ed 3.409.0：1,984,516B / 5,705 行（+7 行），crlf=0。
