# 学习轮 r886A · 浏览器 Profile 敏感状态与 SSRF/Relay 认证

- 日期：2026-11-16（r886 第 1 轮）｜来源：`gateway/security/browser-control`（7,264B）
- 落地：ed 3.750.0 → **3.751.0**（4 点）

## 一、10 站实拉

| 站点 | 字节 |
|---|---|
| dify | 234,767 |
| n8n | 492,201 |
| langflow | 34,883 |
| activepieces | 237,126 |
| pipedream | 213,843 |
| agentskills | 249,563 |
| skills.sh | 924,795 |
| openclaw | 305,021 |
| modelscope | 4,683（JS 壳） |
| waytoagi | 231,513（JS 壳） |

## 二、落地 4 点

| # | 点 | 提升层 |
|---|---|---|
| 1 | 浏览器 profile 是敏感状态 / 快照只遮蔽三类字段 | 安全·工具 |
| 2 | SSRF blockedHostnames 先于 DNS 与 allow；动作期仍受守卫 | 安全·工具 |
| 3 | Relay v2 八维绑定证明、失败永不降级 | 安全·工具 |
| 4 | 扩展配对模式存扩展存储；native-host 新 nonce/4KiB/origin | 工具·安全 |

## 三、复核

- ed **3.751.0**：4,350,341B / 8,016 行（+6），CRLF=0。
- 判重备注：5593 已占控制面共享密钥、5877 已占附件下载不继承私网豁免、5829 已占 `bind` 容器 auto。
