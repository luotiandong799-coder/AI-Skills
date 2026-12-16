---
name: gateway-hardening
display_name: 网关与本地服务加固
version: 1.0.0
agent_created: true
module: SI
description: >-
  自建/自托管的 AI 网关、文档服务、本地 API 的加固口径：默认不公开可达、只对必要的三方可达；
  自带限流只覆盖"猜/灌/探"面而对认证后的工具调用不设吞吐配额；请求与响应体积有硬上限且超限即错误不是截断；
  令牌只在哈希里、只在安全 cookie 里、只在自有源上。
  当要部署一个会被 AI 客户端访问的服务、做安全评审、或出现"审计里 IP 全是代理""大响应被悄悄截断"这类问题时使用。
  触发词：暴露面、exposure model、per-IP throttle、rate_limited、1 MiB/10 MiB、truncation、audience-bound token、CSP、HSTS、trusted proxies。
---

# 网关与本地服务加固

**一句话结论：加固不是"多开几个开关"，而是先把暴露面收到"只有必要方能到"，再承认自带限流只防猜不防量、体积上限必须硬失败、令牌只在哈希与安全 cookie 里。**

## r1389B-1 · 暴露面先收窄：默认不必公开可达，只对三方可达

- **来源**：Pipedream《Security Hardening》（pipedream.com/docs/conduit/deploy/hardening，176,820 B，2026-12-17 r1389B 实拉；命中 `Nothing in Conduit requires public reachability` / `reachable by exactly three parties … browsers, their AI clients, and (if used) the identity provider` / `only the user's browser needs to reach the provider` / `set CONDUIT_TRUSTED_PROXIES so audit records and per-IP limits attribute requests to real clients`）。
- **★内部工具的正确默认是私网/VPN**：服务只需被三类主体访问——用户的浏览器、他们的 AI 客户端、（若用）推 SCIM 的身份提供商；公开可达是例外不是前提。
- **★身份登录不要求整站公网**：OIDC 是浏览器跳转，只要用户浏览器能到 IdP 即可，服务本身留在私网。
- **★前置代理必须声明可信代理**：否则审计记录与按 IP 限流会把所有人算成代理那一个 IP——**日志"全是一个 IP"先查这条**，不是先查攻击。
- **判据**：把服务挂公网只为"方便测试" ⇒ 暴露面从 3 方变成全网。**提升层**：工作流（部署前暴露面清单）。

## r1389B-2 · 自带限流只管"猜/灌/探"，认证后的工具调用不设吞吐配额

- **来源**：同上（命中 `Every surface where an unauthenticated caller could guess, flood, or probe is throttled per client IP` / `Password failures are counted per account and per IP` / `on the PostgreSQL tier those counters are shared across replicas` / `the other limiters are per-replica by design (≈N× …)` / `Conduit does not impose sustained throughput quotas on authenticated tool calls` / `rate_limited reason in the auth-failure metrics`）。
- **★限流对象是"未认证可猜面"**：登录与 IdP 重定向、全部 OAuth 端点（注册/授权/同意/令牌/设备批准）、失败的 MCP 认证、失败的 SCIM 认证、CSP 违规上报、CLI 下载；有效流量不受影响。
- **★计数作用域要分清**：密码失败按"账号+IP"计；认证失败计数在 PG 档**跨副本共享**（跑 N 个副本不会把猜解速率放大 N 倍），其他限流器按副本各算（集群上限≈N×）。
- **★别给 agent 加吞吐配额**：认证后的工具调用不做持续速率限制——合法的 agent 突发是业务不是滥用，量级型限制（RPS、地理规则）应放边缘；被限流的调用以 `rate_limited` 原因进失败指标，便于区分"猜解"与"业务高峰"。
- **判据**：高峰期限流误伤 agent ⇒ 是把"量"错当"猜"。**提升层**：工作流（限流分层：边缘管量、网关管猜）。

## r1389B-3 · 体积上限硬失败：预认证 1 MiB、认证面 10 MiB，超限是错误不是截断

- **来源**：同上（命中 `Requests on pre-authentication surfaces are capped at 1 MiB` / `Requests on authenticated surfaces … are capped at 10 MiB` / `Responses from upstreams … are capped when read` / `A body over its cap is an error, never a truncation — a short read cannot pass for a complete one anywhere in the gateway`）。
- **★两个档位**：未认证面 1 MiB；已认证面（MCP 端点、API、SCIM）10 MiB；上游响应在读取时封顶。
- **★超限必须报错**：截断会让"半个响应"冒充完整响应，下游无法分辨——这与"读取超时/分页"是两种语义，不能混用。
- **判据**：下游偶发"数据少一段"却无报错 ⇒ 查是否被静默截断。**提升层**：工具（网关默认值）／工作流（大响应的分页而非截断）。

## r1389B-4 · 令牌与浏览器面：只存哈希、只在安全 cookie、只信精确源

- **来源**：同上（命中 `HttpOnly, Secure, host-only cookie` / `no session token ever appears in a response body` / `256-bit random value stored only as a one-way hash` / `MCP tokens are additionally audience-bound` / `X-Content-Type-Options: nosniff, X-Frame-Options: DENY, and X-Robots-Tag: noindex` / `require the exact Conduit origin; sibling subdomains and merely CORS-allowed origins are not trusted` / `host-only: … does not request browser preload`）。
- **★会话只在 cookie 里**：HttpOnly+Secure+host-only，令牌绝不出现在响应体（防脚本、HAR、代理日志）。
- **★所有 bearer 都是 256-bit 随机且只存单向哈希**；MCP 令牌额外绑 audience（换服务即无效）；静态密钥（连接器凭据、客户端密钥、提供商 key）加密存、API 只写不读。
- **★浏览器面四条头必发**：`nosniff`、`X-Frame-Options: DENY`、`X-Robots-Tag: noindex`（私有网关不该被索引）、CSP 绑自有资产（外部源逐指令列举，图片是唯一例外）；CSP 违规上报要**丢弃无关报告**（浏览器扩展注入的、以及不在 base URL 内的——未认证端点谁都能投）。
- **★cookie 认证的 GET 只信精确 origin**：兄弟子域与"仅 CORS 允许"的源都不算；HSTS 只对本 host、不预加载。
- **判据**：把"同公司子域"当可信源 ⇒ 一个子域被控即全站被读。**提升层**：工具（安全默认头与 cookie 属性）／可复用 Skill（评审清单）。
