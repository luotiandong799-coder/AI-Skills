# 学习轮 r771C · Slack 事件不可信上下文 / Block Kit 上限 / 链接档案身份 / 企业网格

- 日期：2026-11-11（r771 第 3 轮）
- 来源：`channels/slack/events` 238,836B / `3a649a35e97a`、`channels/slack/rich-messages` 261,924B / `06e1a0d017aa`、`channels/slack/access-control` 278,432B / `c39f60551380`、`channels/slack/enterprise-grid` 276,959B / `d809b03c320c`
- 落地：ed 3.406.0 → **3.407.0**（4 点）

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
| modelscope | 4,683 | ab9031aa56d9（JS 壳） |
| waytoagi | 231,211 | 3cd28e03e9a1（JS 壳） |

## 二、判重（双键）

- `data_visualization` / `data_table` / `channel-create` / `Enterprise Grid` / `relay mode` / `presence polling` / `invalid_blocks` 全零。
- `assign_owner` 2 处、`app_context` 1 处、`emoji-list` 1 处仅有零散提及；本轮取事件不可信上下文、图表上限与回落、链接档案 per-turn 权限、企业网格边界。

## 三、落地 4 点

| # | 文件 | 点 | 提升层 |
|---|---|---|---|
| 1 | ed | Slack 事件全部转系统事件，但 topic/purpose 与 app_context 是不可信上下文；省略 app_context 清空 turn | 工作流 |
| 2 | ed | `data_visualization` 五道上限 + 每消息两块 + invalid_blocks 回落完整文本；`data_table` 替代 legacy table | 工具 |
| 3 | ed | 显示名不是身份；只有链接档案的已验证发送者带 operator 权限且每请求前重查；channel-create 需 channels:manage/写邀请 scope 并重装 | 可复用 Skill |
| 4 | ed | 企业网格一次安装覆盖多工作区、按工作区限定策略键、企业账号不支持 relay | 工具 |

## 四、复核

- ed 3.407.0：1,962,307B / 5,691 行（+7 行），crlf=0。
