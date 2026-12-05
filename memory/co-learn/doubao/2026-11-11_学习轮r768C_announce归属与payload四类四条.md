# 学习轮 r768C · announce 归属 / webhook 三态 / payload 四类 / 排障五判据

- 日期：2026-11-11（r768 第 3 轮）
- 来源：`automation/cron-jobs/delivery` 309,578B / `d265e6fcf27c`、`automation/cron-jobs/payloads` 343,580B / `9d1700896568`、`automation/cron-jobs/troubleshooting` 249,642B / `a96900f0062e`
- 落地：ed 3.397.0 → **3.398.0**（4 点）

## 一、10 站实拉

| 站点 | 字节 | sha256[:12] |
|---|---|---|
| dify | 243,127 | 7c3530c00bd9 |
| n8n | 491,162 | 6ecc5e8e6b2d |
| langflow | 34,883 | 1916762f6efd |
| activepieces | 237,402 | c35eee204cb8 |
| pipedream | 218,823 | ac6da38e29cd |
| agentskills | 262,270 | 6d727554e77b |
| skills.sh | 925,680 | d9bc8177903d |
| openclaw | 302,319 | 4e298d8665ff |
| modelscope | 4,683 | 36729172d80c（JS 壳） |
| waytoagi | 231,398 | 507dc567df9c（JS 壳） |

子页：`delivery` 309,578B、`payloads` 343,580B、`troubleshooting` 249,642B。

## 二、判重（双键）

- `deliverySuppressionReason` / `idle freshness` / `consecutive failure` / `队列容量` / `account ownership` → 零。
- `failureDestination` 1 处、`cron partition` 2 处、`OPENCLAW_SKIP_CRON` 3 处（此前只提到开关，不含交互式 doctor 选择流程）→ 本轮取诊断语义为增量。
- `payload` 命中 93 处但多为通用词；四类 payload 与会话风格未单列 → 增量。

## 三、落地 4 点

| # | 文件 | 点 | 提升层 |
|---|---|---|---|
| 1 | ed | `announce` 投递即归属：确认后才进会话并写一条 assistant 消息、重试不重复、可在 turn 中提交、保序、新目标继承 sandbox、idle freshness 刷新条件、跨 agent/原生 payload/isolated/current/session 边界、创建会话绑定与 generation | 工作流 |
| 2 | ed | webhook 三态（delivered / Not delivered / Unknown 不重试）+ 空摘要 `deliverySuppressionReason:"empty"`；执行错误仍发 error event | 工具 |
| 3 | ed | payload 四类（system-event / message / command / script）+ `--message` 空白规则 + `--model` 校验 + `--fallbacks` 空串严格 + clear-* 互斥 + thinking 档位受模型限制 | 工具 |
| 4 | ed | 排障五判据：取消/重启不计连续失败；run ok 但 exec 失败看 diagnostics 且不暴露参数；账号归属 doctor 不修需显式 `--model ...@profileId`；队列容量先结算；默认分区需交互 doctor | 可复用 Skill |

## 四、复核

- ed 3.398.0：1,891,934B / 5,625 行（+7 行），crlf=0。
- 本批三轮：A 落 5 点（cc 3 + ed 2）、B 落 4 点、C 落 4 点，合计 13 点。
