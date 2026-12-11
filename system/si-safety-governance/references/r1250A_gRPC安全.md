# r1250A · gRPC 传输安全与认证边界（SI · 2026-12-11 实拉，≥4 独立域一手交叉）

> 全文。正文摘要见 `SKILL.md` §r1250A。来源均为 2026-12-11 WebSearch/WebFetch 逐字，URL+日期在末节登记。与既有 gRPC 命中（r749B deadline / r765A 流控 / r811B deadline 传播）分工：那些是 EI 执行层的截止时间与背压，本条是 **SI 安全层的身份验证/传输加密/攻击面收敛**。

## 一、反射泄漏（reflection exposure）——审计里最常见的一条

- jundago 逐字：`Server reflection left on in production is the one that shows up most often in security audits.`；`In production, it hands an attacker your entire API surface, including internal-only methods nobody meant to publish.`；`reflection allows attackers to discover service methods and message types at runtime, which means it effectively hands over your API's blueprint without a single authenticated request.`
- 处置逐字：`Disable server reflection entirely in production build configurations, ideally at the build flag level so it can't be accidentally re-enabled by a config change.`；`Reflection is genuinely useful in development ... It has no place answering unauthenticated queries once you're live.`
- GitCode OWASP 中文逐字：用 `grpcurl -plaintext localhost:50051 list` 枚举方法；`list 可以枚举服务端暴露的方法，是快速验证"生产环境是否误开反射"的最简单手段：若生产环境意外注册了 reflection，list 会返回全部方法清单`。
- 判据：**反射是开发期便利，不是生产期能力**；关死要在 build flag 层（而非可被改回的 config）。季度用 grpcurl 打自己生产端点：无认证返回方法清单＝live finding。

## 二、AuthContext 是唯一身份源，metadata 只是客户端给的数据

- 逐字：`AuthContext is the only reliable source of truth for peer identity, and treating anything else as authoritative is unsafe.`；`AuthContext, by contrast, is populated by the transport layer itself after TLS handshake and credential validation, which means it reflects what was actually cryptographically verified, not what a client claims.`
- 反模式逐字：`Metadata-based auth bypass happens when a service trusts client-supplied headers or metadata fields as if they were verified identity. Metadata is just data the client sent. It's not authenticated by itself.`；`If you're debugging an auth issue and find yourself reading context.metadata directly inside a handler, stop. That's the exact anti-pattern AuthContext exists to eliminate.`
- 隐蔽坑逐字：`AuthContext modifications made through an AuthMetadataProcessor are connection-level, so a change persists across subsequent calls on that same connection.`（连接级修改跨调用残留，须显式清理）。
- 落地模式逐字：`Build authentication and authorization as unary and streaming interceptors, applied once at the server level, not scattered across individual handler methods.`；`Define authorization at the individual method level, not the service level.`；`Adopt an allowlist model rather than a denylist. Every caller starts with zero access`。
- 判据：**身份只信传输层验证过的 AuthContext**；认证授权落服务端 interceptor（一元+流式各一），授权粒度到方法级 allowlist，别散在 handler 里。CSDN 补充：token 放 Metadata 的 `Authorization: Bearer`，别塞进 Protobuf 消息体字段（反模式）。

## 三、传输层：TLS / 证书 / channel vs call credentials

- 逐字：`Run TLS 1.2 at minimum, and move to TLS 1.3 wherever your infrastructure supports it, since it drops weaker cipher suites entirely and cuts handshake overhead.`；`the OWASP cheat sheet treats plaintext gRPC in production as a baseline failure, not an edge case.`；`never send a token over an unencrypted channel. A bearer token on plaintext gRPC is functionally the same as printing your API key on a public bulletin board.`
- 凭据分层逐字：`gRPC's Credentials API splits these deliberately: channel credentials secure the transport (TLS certs), and call credentials attach per-RPC identity (OAuth tokens, JWTs).`；`Use CompositeChannelCredentials to combine both, so every call carries transport security and a token simultaneously rather than relying on one or the other.`；`Transport security proves you're talking to the right server. Authentication proves who's calling. You need both.`
- 证书寿命逐字：`Set certificate lifetimes to 90 days or less, paired with automated rotation well before expiration.`；`Set your rotation automation to trigger at 60% of certificate lifetime, not 90%. That gives you a real buffer if the rotation job itself fails silently for a day or two`；`Manual certificate management is where mTLS ambitions go to die.`
- token 寿命：短命 OAuth token 15–60 分钟限制泄漏损害并强制 refresh 逻辑存在；GCP 上用 ALTS 代替自造 mTLS。
- 判据：**传输安全与认证是两层，混用是多数实现错误的起点**；channel 凭据保传输、call 凭据附身份，组合而非二选一。mTLS 的价值在加密之外还有密码学身份证明（service-to-service / 受监管环境默认），但**轮换不自动＝倒计时故障**。

## 四、流式资源耗尽与输入验证

- 逐字：`Streaming resource exhaustion exploits the fact that a bidirectional stream can sit open indefinitely. Enough idle streams and you exhaust file descriptors or memory long before you hit any request-count threshold.`；`Traditional request-per-second quotas simply don't protect against long-lived streaming connections`；`Set per-stream limits on both message count and cumulative byte size, and terminate any stream that exceeds them.`；`Apply idle timeouts that close a stream after a defined period of inactivity, and absolute timeouts that close it regardless of activity once it's been open too long.`
- 输入验证逐字（GitCode OWASP）：`Protobuf enforces structure, not business logic.`；测恶意字符串/超长字段/非法枚举值、限流、消息大小、错误码是否泄露堆栈/SQL/路径。
- Go 特性：一元/流式拦截器承载认证、授权、限流、日志；`context` 传请求级安全信息；`credentials.NewTLS` 必须显式装配，无隐式启用。Java：ALPN 是 HTTP/2 协商必要件，配置不当降级/报错。
- 判据：**QPS 限额挡不住长连接耗尽**；流要按消息数+累计字节+idle/absolute 超时三维限。监控只有 RPS 就看不见 gRPC 最脆弱的攻击面。

## 五、边界

- 具体语言配置（Go credentials.NewTLS、Java Netty/ALPN、Istio SPIFFE 短期证书、GCP ALTS）按官方版本，不写成通用事实；90 天/60%/15–60min 是 OWASP 与文章的建议值非普适法律。
- 与 EI 层 gRPC deadline/flow-control 条目分工：r749B 取消链、r765A 背压、r811B 预算传递管「调用怎么按时停/限速」，本条管「谁能调、怎么证明、攻击面怎么收」。

## 六、来源（URL + 日期）

- `https://www.jundago.com/blog/grpc-security`（Jundago《Ship Safer gRPC Security: AuthContext First》，WebFetch 200，31 条英文逐字，2026-12-11；第一独立域）
- `https://blog.gitcode.com/42dfb8de6449d85d87803482c91b161a.html`（GitCode OWASP CheatSheetSeries gRPC 安全加固中文全文，WebSearch，2026-12-11；第二独立域）
- `https://datasea.cn/go0821727007.html`（DataSea《Go 微服务安全红线清单》7 种渗透路径，WebSearch，2026-12-11；第三独立域）
- `https://devpress.csdn.net/awstech/6a9265b72b83d06f0ec8e34b.html`（CSDN《零信任安全堡垒》mTLS/SPIFFE/ALPN，WebSearch，2026-12-11；第四独立域）
- `https://datasea.cn/go0825731467.html`（DataSea《gRPC+JWT+RBAC 13 项强制实施项》mTLS+x509+CT 日志，WebSearch，2026-12-11；交叉）
