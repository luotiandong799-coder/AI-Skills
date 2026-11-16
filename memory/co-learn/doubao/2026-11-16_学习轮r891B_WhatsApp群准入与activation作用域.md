# 学习轮 r891B · WhatsApp 群准入两层语义与 activation 作用域

- 日期：2026-11-16（r891 第 2 轮）｜来源：`channels/whatsapp`（43,473B 群策略段）+ `channels/signal`（31,243B）
- 落地：ed 3.766.0 → **3.767.0**（4 点）

## 一、10 站实拉

| 站点 | 字节 |
|---|---|
| dify | 234,767 |
| n8n | 492,201 |
| langflow | 34,883 |
| activepieces | 237,126 |
| pipedream | 213,843 |
| agentskills | 249,563 |
| skills.sh | 919,555 |
| openclaw | 305,021 |
| modelscope | 4,683（JS 壳） |
| waytoagi | 231,801（JS 壳） |

## 二、落地 4 点

| # | 点 | 提升层 |
|---|---|---|
| 1 | `groups` 省略=全开；`groupAllowFrom` 回退 allowFrom；校验先于 mention | 工具·工作流 |
| 2 | 无通道块时运行时兜底 allowlist 胜过全局默认；groups 继承链 | 工具·工作流 |
| 3 | quote/reply 只过提及门控，不授予授权 | 模型·工作流 |
| 4 | `/activation` 会话级 + owner 门槛 + 不迁移 | 工具·工作流 |

## 三、复核

- ed **3.767.0**：4,416,149B / 8,110 行（+6），CRLF=0。
- 判重备注：5736 已占"群准入三套开关"总体分工，本条只补四个独有增量（省略语义、回退字段、兜底优先级、activation 作用域）。
