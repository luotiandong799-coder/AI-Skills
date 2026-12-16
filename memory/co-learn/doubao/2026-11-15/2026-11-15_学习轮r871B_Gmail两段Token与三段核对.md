# 学习轮 r871B · Gmail 入站的两段 token、三段核对与 watcher 故障域

- 日期：2026-11-15（r871 第 2 轮）｜来源：`automation/cron-jobs/gmail`（13,429B）
- 落地：ed 3.706.0 → **3.707.0**（5 点）

## 一、10 站实拉

| 站点 | 字节 |
|---|---|
| dify | 234,767 |
| n8n | 492,201 |
| langflow | 34,883 |
| activepieces | 235,783 |
| pipedream | 207,954 |
| agentskills | 249,563 |
| skills.sh | 906,697 |
| openclaw | 305,021 |
| modelscope | 4,683（JS 壳） |
| waytoagi | 231,513（JS 壳） |

## 二、落地 5 点

| # | 点 | 提升层 |
|---|---|---|
| 1 | pushToken/hooks.token 各管一跳；per-message session 不限工具面 | 工具 |
| 2 | `ownership:"explicit"` 开显式 fleet，须补每渠道 main 绑定 | 工作流 |
| 3 | transport ≠ 准入 ≠ 完成；SENT 排除导致自测无效 | 工作流 |
| 4 | 续订只补一次；shutdown 等在途；端口三连失败停重启不停续订 | 工作流 |
| 5 | fan-out 200 上限；Gmail 体量按 maxBytes 派生封顶 32 MiB | 工具 |

## 三、复核

- ed **3.707.0**：4,090,188B / 7,682 行（+7），CRLF=0，无软连字符。
- 另读 `automation/imap`（11,775B）：reader 权限矩阵、四级证据阶梯、令牌旁路已被 5651/5653/5761 覆盖，本轮不落。
