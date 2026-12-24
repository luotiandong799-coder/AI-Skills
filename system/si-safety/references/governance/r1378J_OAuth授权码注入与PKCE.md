# §r1378J · OAuth 授权码注入与 PKCE（2026-12-16 实拉）

## 来源（≥2 独立域一手）

- IETF RFC 9700《Best Current Practice for OAuth 2.0 Security》PDF（2026-12-16）
- oauth.net/2/pkce（PKCE, RFC 7636，2026-12-16）
- FreeBuf《当 OAuth 遇上信任危机：从配置错误到会话劫持的完整路径》（2026-12-16）

## 方法论独点

### 独点1

授权码注入防御：public client 必须 PKCE、confidential 推荐；PKCE=随机 code_verifier 派生 code_challenge 随授权请求发、换 token 时发原 verifier，确保只有发起方完成流程。★PKCE 不是客户端认证、不替代 client secret，是独立一层；S256 是唯一不在授权请求暴露 verifier 的方法。

### 独点2

RFC 9700（OAuth 2.0 安全 BCP）：PKCE challenge/OIDC nonce 必须 transaction-specific 且安全绑定到客户端与发起事务的用户代理；AS 须检测常量值、强制 token 端点正确使用 code_verifier、缓解降级攻击（带 verifier 但授权请求无 challenge 则拒）；implicit grant 因 access token 在授权响应泄露且无标准化 sender-constraining 应弃用，改用 code 流程。

### 独点3

纵深四层（FreeBuf 案例）：协议层 PKCE S256 + state 服务端生成 session 存并严格比对（防 CSRF）+ redirect URI 精确白名单禁通配符/子域继承 + scope 最小；令牌层 JWT 算法白名单拒 alg=none/RSA≥2048/AT≤1h/RT≤7d 且轮换；客户端 HttpOnly Cookie 优先避 localStorage + CSP + SameSite；运行时 IP 突变/地理围栏/实时吊销。state 防 CSRF、PKCE 防注入，二者不互替。

## 判重与落点

- 五重判重（标题/定位/refs/module-memory/co-learn）锁真空；四态=增（加厚现有）。
- IETF RFC9700+oauth.net PKCE+FreeBuf 逐字；落 SKILL §r1378J → 4.71.1
