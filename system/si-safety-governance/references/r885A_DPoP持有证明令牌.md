# r885A SI · DPoP持有证明令牌

> 学习轮 r885A · 2026-12-02 · 一手实拉存档（IETF RFC 9449 官方 normative 全文 + Okta 官方开发者文档交叉）

## r885A · DPoP 持有证明令牌：bearer 谁拿到都能用，sender-constrained 把令牌绑到密钥

**独点1 · 根因与定位**

bearer token 是「持有即授权」，泄露面真实存在：CRIME / BREACH / Heartbleed / Cloudbleed，以及 OAuth 实现层的各类窃取攻击。DPoP（Demonstrating Proof of Possession，RFC 9449，IETF Standards Track，2023-09）在**应用层**做 sender-constraining：客户端生成公私钥对，每个请求用私钥签一个 DPoP proof JWT 放 `DPoP` 头，授权服务器把签发的令牌绑到公钥的 SHA-256 JWK thumbprint（`cnf.jkt`）；资源服务器必须同时验令牌 + 验 proof + 验「proof 公钥 == 令牌绑定公钥」，全过才授权。

原文逐字（§2 Objectives）：「The primary aim of DPoP is to prevent unauthorized or illegitimate parties from using leaked or stolen access tokens, by binding a token to a public key upon issuance and requiring that the client proves possession of the corresponding private key when using the token.」

与 mTLS（RFC 8705）/ Token Binding 分工：那两条绑在 TLS 层，用户代理里 TLS 客户端认证 UX 差、HTTP token binding 缺支持，故 SPA / 动态下载到浏览器执行的应用用不了；DPoP 在应用层，SPA 与原生 App 都可用。DPoP 可与任意客户端认证方式配合，但 DPoP 本身不用于客户端认证。

**独点2 · proof 六 claim 各绑一维**

§4.2 原文逐字（payload MUST contain at least）：
- `jti`：Unique identifier for the DPoP proof JWT；须 ≥96 bit 伪随机或 UUIDv4，服务端用于 replay detection。
- `htm`：The value of the HTTP method of the request to which the JWT is attached.
- `htu`：The HTTP target URI ... without query and fragment parts.
- `iat`：Creation timestamp of the JWT.
- `ath`（令牌出现时 MUST）：Hash of the access token——base64url(SHA-256(ASCII(access token)))。
- `nonce`（服务端下发 DPoP-Nonce 时 MUST）：A recent nonce provided via the DPoP-Nonce HTTP header.

§4.2 交付范围原文：「Of the HTTP request, only the HTTP method and URI are included in the DPoP JWT; therefore, only these two message parts are covered by the DPoP proof. ... This design approach of using only a minimal subset of the HTTP header data is to avoid the substantial difficulties inherent in attempting to normalize HTTP messages.」——故 DPoP **不保证载荷/头完整性**（§11.7 原文：「DPoP does not ensure the integrity of the payload or headers of requests」），完整性靠 TLS。

`ath` 的必要性原文（§4.2）：无 ath 时，持有两个资源所有者令牌 AT1/AT2 的客户端若用同一密钥，捕获到作用于 AT1 的签名可被换成 AT2 重放、改变请求的权利与访问；ath 也被签名覆盖，故把 access token 值绑到密钥持有者。`ath` 单独不防 proof 重放、也不绑到具体请求，仍须查时间窗与 htm/htu。

§4.3 校验要求包含：htm 匹配当前请求方法、htu 匹配当前请求 URI（忽略 query/fragment）、iat 或服务端 nonce 时间在可接受窗内、公开密钥匹配令牌绑定密钥。

§6.1 `cnf.jkt` 原文：「jkt: JWK SHA-256 Thumbprint confirmation method. The value of the jkt member MUST be the base64url encoding of the JWK SHA-256 Thumbprint (according to RFC 7638) of the DPoP public key (in JWK format) to which the access token is bound.」§6.2 introspection：令牌可带 `cnf` 结构，RS 不向 introspection 端点发 proof、由 AS 返回绑定元数据后 RS 本地自验；`token_type` 若为 DPoP 则必须是 DPoP 值。

Okta 实现交叉（developer.okta.com/docs/guides/dpop/nonoktaresourceserver/main，WebFetch/WebSearch 2026-12-02 全文逐字）：「Resource servers must require and track the incoming DPoP proof JWT's jti claim (in the HTTP request) and not accept that claim more than once. Every DPoP proof JWT should have a unique value.」——规范里 jti 去重是“can be used”，Okta 视为必须。JWT 头 `typ: dpop+jwt`、`alg: RS256`（不得 none 或对称算法）、`jwk` 放公钥；DPoP-Nonce 每 24h 换、旧值生成后继续工作 3 天。

**独点3 · 三条最易踩的陷阱**

① **预生成攻击**（§11.2 原文）：控制客户端者可挑未来 `iat` 预签一批 proof 外带到无密钥机器，「all that is actually being proved in DPoP protocol interactions is possession of a DPoP proof -- not of the proof-of-possession key」。对策：不可预测的服务端 nonce——「When server-provided nonces are used, possession of the proof-of-possession key is being demonstrated -- not just possession of a DPoP proof」；`ath` 把预生成 proof 限制在 access token 生命周期；不用 nonce 的部署不该发长期 DPoP 令牌，改用短期 access token + refresh token。

② **Bearer 降级**（§7.2 原文）：「Protected resources simultaneously supporting both the DPoP and Bearer schemes ... MUST reject a DPoP-bound access token received as a bearer token.」否则盗到令牌改走 Bearer 头即绕过证明。

③ **客户端上下文不可信代码**（§11.4 原文）：XSS / 远程代码包含使 DPoP 安全不再保证——「If the private key ... cannot be exported, e.g., in a hardware or software security module, the adversary cannot exfiltrate the key ... The adversary can, however, create new DPoP proofs as long as the client is online」。Okta SPA 实践：SubtleCrypto 生成 non-exportable 密钥、IndexedDB 存 CryptoKeyPair 引用（查询返回引用非原始密钥），降低外泄面但不挡在线滥用；登出须显式清理 keyset。

其它：§11.1 重放——服务端只接受有限时间窗（秒/分钟级）内的 proof，同 URI 记忆 jti 去重，多机无共享状态时单用途检查不完全可行，追踪 jti 须拒超大 jti 或只存 hash 防内存耗尽；§11.3 nonce 降级——「A server MUST NOT accept any DPoP proofs without the nonce claim when a DPoP nonce has been provided to the client.」；§10 `dpop_jkt` 授权请求参数把授权码绑到 DPoP 密钥（值为公钥 JWK thumbprint，与 cnf.jkt 同值），可与 PKCE 叠加防授权码注入，但仅当每个授权请求用唯一 DPoP 密钥才有等价防护；§10.1 PAR 场景 dpop_jkt 与 DPoP 头两种传密钥方式都须支持、同时用时 thumbprint 不匹配即拒。

**判非**

全库 SKILL.md / module-memory 对 `DPoP`/`持有证明`/`proof of possession`/`sender-constraining`/`cnf`/`jkt`/`ath`/`dpop_jkt` 0 专节（§23 转述授权防伪三角是授权来源真伪、§14 OIDC 信任策略管 Condition 块，均异命题）；豆包自留地 WB 0 落地。按 rules/07「优＝加厚现有」，0 新建 / 0 合并 / 0 删除。与 §r795K JWT 验签、§r838A 证书校验分工：那两条管「验签与验人」，本条管「令牌绑到持有密钥 + 重放检测」。

## 一手来源

- IETF RFC 9449（datatracker.ietf.org/doc/rfc9449 + rfc-editor.org/rfc/rfc9449.pdf + datatracker.ietf.org/doc/rfc9449?include_text=1，WebFetch 200 全文逐字：Abstract / §2 Objectives / §4.1-4.2 DPoP 头与六 claim / §4.3 校验 / §6.1-6.2 cnf.jkt 与 introspection / §7.1-7.2 DPoP 方案与 bearer 降级 / §8-9 两种 nonce / §10-10.1 dpop_jkt 与 PAR / §11.1-11.9 安全考虑）——第一独立域·官方标准一手。
- Okta Developer（developer.okta.com/docs/guides/dpop/nonoktaresourceserver/main + blog/2024/09/05/dpop-oauth + blog/2024/09/10/angular-dpop-jwt + blog/2024/10/23/dpop-oauth-node，WebFetch/WebSearch 2026-12-02 全文逐字：jti 强制 / iat 阈值 / DPoP-Nonce 24h 轮换旧值 3 天 / use_dpop_nonce 握手 / non-exportable 密钥 / htu+htm 约束）——第二独立域·厂商实现一手。
- Auth0 文档页（auth0.com/docs/secure/tokens/token-binding/dpop）WebFetch 404，如实登记不采信。
