# 学习轮 r777B · LINE 去重窗口与能力边界 / WhatsApp 看门狗 / 配置写入约束

- 日期：2026-11-11（r777 第 2 轮）
- 来源：`channels/line` 330,994B / `51643cdced5c`、`channels/whatsapp` 394,024B / `c629b8a43afb`、`gateway/configuration` 265,060B / `0ac48cec37fc`、`channels/slack` 261,936B / `233a79c8bd88`
- 落地：ed 3.423.0 → **3.424.0**（4 点）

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
| modelscope | 4,683 | 973342711d09（JS 壳） |
| waytoagi | 231,211 | 0b26ca4e6c03（JS 壳） |

子页 4 个全部 200。

## 二、判重（双键）

- `4096`/`dead-letter` 命中为既有入站去重与死字段落，本轮取"入队前裁剪、闲置超期、计数越界、500 依赖 redelivery"增量；`newsletter`、`OPENCLAW_CONFIG_PATH` 与 WhatsApp 双信号看门狗为新增。

## 三、落地 4 点

| # | 文件 | 点 | 提升层 |
|---|---|---|---|
| 1 | ed | LINE 去重窗口语义（入队前裁剪/超期保留/越上限）+ 500 依赖 redelivery | 工具 |
| 2 | ed | LINE 能力边界、凭证三源优先级、凭证文件拒符号链接、多账号 webhookPath | 工具 |
| 3 | ed | WhatsApp 双信号看门狗、离线补收 20 分钟上限、出站需活跃监听、newsletter 语义、代理变量 | 工作流 |
| 4 | ed | 配置写入只认常规文件，快照/备份可跟随符号链接，别名变动被拒 | 工作流 |

## 四、复核

- ed 3.424.0：2,123,701B / 5,811 行（+7 行），crlf=0。
