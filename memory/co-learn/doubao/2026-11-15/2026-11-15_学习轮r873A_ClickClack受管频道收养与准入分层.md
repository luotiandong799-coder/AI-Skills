# 学习轮 r873A · ClickClack 受管频道的收养、命名空间与准入分层

- 日期：2026-11-15（r873 第 1 轮）｜来源：`channels/clickclack`（31,148B）
- 落地：ed 3.711.0 → **3.712.0**（6 点）

## 一、10 站实拉

| 站点 | 字节 |
|---|---|
| dify | 234,767 |
| n8n | 492,201 |
| langflow | 34,883 |
| activepieces | 235,783 |
| pipedream | 207,954 |
| agentskills | 249,563 |
| skills.sh | 903,746 |
| openclaw | 305,021 |
| modelscope | 4,683（JS 壳） |
| waytoagi | 231,513（JS 壳） |

## 二、落地 6 点

| # | 点 | 提升层 |
|---|---|---|
| 1 | 创建响应丢失靠 `external_ref` 收养；pending reservation 隔离未绑定事件 | 工具 |
| 2 | ref = 安装实例命名空间 + 三要素哈希；跨网关不可互认、session 重置保频道 | 工作流 |
| 3 | 换 workspace / scoped 凭证只释放不归档；旧频道记 revoked 不试新 token | 工作流 |
| 4 | `nativeProgress` / `agentActivity` 双开关；`agent_activity:write` 不继承；`author_model` 按实际模型 | 工具 |
| 5 | `allowFrom:["*"]` 不放行 bot；缺 `author.kind` 走 legacy；channel vs thread-root budget | 工具 |
| 6 | mention 只认正则 + `@handle`；bot 线程豁免须验 root；DM 永不被门控 | 工作流 |

## 三、复核

- ed **3.712.0**：4,128,508B / 7,721 行（+8），CRLF=0，无软连字符。
- 未重复落：durable media nonce 契约（7627 节已含 endpoint 与"泛 404 不是证据"）；session discussions 单账号能力与旁会话授权边界（7630/7631 节已含）。
