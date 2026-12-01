# r854B EI · 幂等键IdempotencyKey

> 学习轮 r854B（遍2）· 2026-12-01 · 一手实拉存档

## r854B · 幂等键：key持久化+指纹校验+进行中锁，三件套缺一即伪幂等

**独点1** 幂等=同一操作多次应用不改变首次结果。GET/DELETE 天然幂等；POST 须 Idempotency-Key 头(客户端生成 UUID v4, ≤255字符)。Stripe 按 key 缓存首次结果 ≥24h, 同 key 重放返回缓存响应(含错误/500)；同 key 不同参数→400 idempotency_error；并发同 key→409。重试窗口须 <24h, 超时后改查对象状态而非重试。

**独点2** 完整三件套(缺一即伪幂等)：①key 持久化+响应缓存(防重复副作用)；②请求指纹校验(request body hash, 防 bug 客户端同 key 不同 body 拿到错误缓存)；③in-progress 锁+TTL 租约(防并发重试双执行、崩溃后靠租约恢复)。存储三方案：完整响应(精确重放、占空间)/资源引用(存 ID 再查、轻)/标记+指纹(最省、响应须可重算)。

**独点3** 唯一约束建在(tenant_id, key)而非单 key(防跨租户冲突/探测)；认证、限流在幂等层之前, 其响应不附着 key。IETF draft：同 key 不同 payload→422、并发→409、缺失 key→400(Stripe 用400)。测试必须并发同发两个相同请求、断言只创建一个资源——串行测试证明不了竞态。与 §r847A durable execution 分工：幂等键管「跨请求重试不重复副作用」, 持久执行管「崩溃后事件历史重放」。

**来源与判非**：Stripe 官方 docs.stripe.com/error-low-level(24h/缓存 500/409/400) + pvega62 Stripe Concepts idempotency(三结果/UUID/derived key) + lobehub idempotency-key-patterns(Brandur Leach Postgres schema/IETF draft 三件套) + OpenReplay 幂等性详解（WebSearch 2026-12-01 全文逐字）。豆包自留地 WB 0 落地。
