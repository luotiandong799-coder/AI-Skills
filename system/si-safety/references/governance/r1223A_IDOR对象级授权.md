# r1223A · IDOR / BOLA 失效对象级授权（SI · 2026-12-10 实拉）

> 一手 ≥2 独立域，零虚构。核心源：OWASP API Security Top 10 2023 官方 API1:2023 全文逐字（WebFetch 200）；Authgear / Safeguard.sh / SentinelOne / Pentrova.ai 多域交叉。均 2026-12-10。

## 一句话定义（OWASP 官方逐字）
"Attackers can exploit API endpoints that are vulnerable to broken object-level authorization by manipulating the ID of an object that is sent within the request. Object IDs can be anything from sequential integers, UUIDs, or generic strings. Regardless of the data type, they are easy to identify in the request target (path or query string parameters), request headers, or even as part of the request payload."

IDOR（Insecure Direct Object Reference）= 客户端传入标识符直接定位内部对象、服务端未验证调用者是否有权，攻击者改 ID 越权读/改/删。BOLA（Broken Object Level Authorization，API1:2023，自 2019 版起稳居 API Top1）= 同一缺陷在 API 侧的叫法。IDOR 命名"可篡改的引用"，BOLA 命名"服务端漏掉的对象级授权"——同一 bug 两面（Pentrova 逐字）。

## 三个独点（正文加厚口径）

### 独点1：为什么在 API 里极其常见 + BOLA≠BFLA 判据
- OWASP 逐字："This issue is extremely common in API-based applications because the server component usually does not fully track the client's state, and instead, relies more on parameters like object IDs, that are sent from the client to decide which objects to access. The server response is usually enough to understand whether the request was successful."（服务端不跟踪客户端状态、依赖客户端 ID 决定访问哪个对象 → 拿响应即知成功与否，探测成本极低。）
- **★BOLA vs BFLA 判据（OWASP 逐字）**："Comparing the user ID of the current session (e.g. by extracting it from the JWT token) with the vulnerable ID parameter isn't a sufficient solution to solve BOLA. This approach could address only a small subset of cases. In the case of BOLA, it's by design that the user will have access to the vulnerable API endpoint/function. The violation happens at the object level, by manipulating the ID. If an attacker manages to access an API endpoint/function they should not have access to - this is a case of Broken Function Level Authorization (BFLA) rather than BOLA."
  - 即：BOLA = 有权访问该端点但改 ID 越权到别人的对象（对象级）；BFLA = 根本无权访问该功能/端点（功能级）。会话 user_id 与 ID 参数简单比对只能覆盖很小子集，不是解。
  - CWE 对应：CWE-639（Authorization Bypass Through User-Controlled Key，IDOR 主项）→ 上层 CWE-284（不当访问控制）/ CWE-285（Improper Authorization）；SQL 实现更具体为 CWE-566（用户可控 SQL 主键绕过授权）；SentinelOne：2025 CWE Top25 收录 CWE-639。

### 独点2：攻击面四处 + UUID 不是修复（最易被误判的点）
- 标识符可能出现在：URL path（`/invoices/1042`）、query（`/order_id=7001`）、body（`{"org_id":"acme"}`）、header/token（错把未验证 header 当授权范围依据）。Authgear 逐字：只要 client 能影响被读/改资源，服务端就必须对该资源重新验权，"即便呼叫者已登录，也即便 UI 已隐藏该链接"。
- **★随机 UUID 不是修复，只是加固（Safeguard 逐字）**："No. Random UUIDs make record IDs harder to guess, which OWASP recommends, but they do not fix broken object level authorization. If the server never checks that the caller may access that record, anyone who obtains a valid ID can read it. The ownership check is the control."
  - 三态对照（Safeguard）：顺序整数无校验→枚举读全部；随机 UUID 无校验→拿到一个有效 ID 即可读；随机 UUID 有校验→他人有效 ID 被拒。
  - ID 泄露比想象频繁：列表接口返回他人 ID、分享链接/邮件/截图、日志/分析/报错、前员工/合作方/其他租户已知 ID。→ 只要 ID 一旦外泄，唯一拦住访问的就是授权校验。
- OWASP 三攻击场景：①电商 `/shops/{shopName}/revenue_data.json`，改 shopName 遍历数千店铺销售数据；②车企远程控制，VIN 未校验归属→操控他人车辆；③文档存储 GraphQL `deleteReports` mutation 用 reportKeys 删他人文档（ GraphQL 同样要对象级校验）。

### 独点3：防御——scope-in-query + 单一策略层 + 两账户测试（OWASP 官方逐字）
OWASP "How To Prevent" 四条逐字：
1. "Implement a proper authorization mechanism that relies on the user policies and hierarchy."
2. "Use the authorization mechanism to check if the logged-in user has access to perform the requested action on the record in every function that uses an input from the client to access a record in the database."
3. "Prefer the use of random and unpredictable values as GUIDs for records' IDs."（注意：这是第三条的加固，不是第一条的替代。）
4. "Write tests to evaluate the vulnerability of the authorization mechanism. Do not deploy changes that make the tests fail."
- **★scope-in-query 优于先取后查（Pentrova）**：把授权条件写进查询本身，无权对象根本不被加载——`Invoice.query.filter_by(id=invoice_id, tenant_id=current_user.tenant_id).filter(Invoice.visible_to(current_user)).first()`；"missing" 与 "not yours" 返回同一个 404（403 只对存在的对象返回会确认 ID 真实）。先 fetch 后 `if owner_id != ...: abort` 也能用，但下个端点更容易忘写、且对象已被加载。
- 多租户两层：先 tenant 条件断跨客户泄露，再 owner/team/sharing 条件断同客户内用户间泄露。调用者身份必须来自已验证 token 的 session，永远不从 URL/body/`X-Account-Id` 取（那些只是另一个攻击者可控 ID）。
- **★单一策略层 + 默认拒绝（Pentrova）**：决策收进一个 `can(user, action, obj)` 函数/仓库层，所有 handler/resolver 必过；未显式允许的动作/对象类型一律拒绝（deny by default）；OPA/Cedar 等策略引擎是规模化同构做法。覆盖写、列表、GraphQL resolver 而不只是读。
- 两账户测试进 CI：user A 建记录、user B 请求该记录、期望被拒；测试失败的改动禁止合并（对齐 OWASP 第 4 条）。

## 与本技能其他节的分工
- vs §r834A Web 缓存投毒（unkeyed 输入投毒缓存再分发）/ §r1221A Web 缓存欺骗（缓存误分类私密页）：那两条是缓存层，本条是对象级授权层。
- vs §r808C 质量分配 MassAssignment：那条是客户端塞入不该可写的字段，本条是用客户端 ID 越权触达他人对象。
- vs §r862B CSRF：CSRF 是借用户身份发非本意请求，本条是LoggedIn 用户主动改 ID 触达无权对象；BFLA 见 OWASP API5 另条。
- vs skills-security-check 的 ctx 会话填充 IDOR：那是 Agent 内部上下文越权面，本条是 Web/API 对象级授权通用原理。

## 一手来源（逐字）
1. **OWASP 官方**《API1:2023 Broken Object Level Authorization》https://owasp.org/API-Security/editions/2023/en/0xa1-broken-object-level-authorization/ ——WebFetch 200 全文逐字（定义/Is the API Vulnerable 与 BOLA-BFLA 判据/三攻击场景/How To Prevent 四条/CWE-285+CWE-639）。第一独立域，权威一手。
2. **Authgear**《不安全直接物件参照(IDOR):范例与防护(含 API 建议)》https://www.authgear.com/zh-hant/post/idor-insecure-direct-object-reference ——IDOR/BOLA 同义、标识符四处、"即便已登录/UI 隐藏也要验权"逐字。第二独立域。
3. **Safeguard.sh**《Do random UUIDs stop IDOR and BOLA in an API?》https://www.safeguard.sh/resources/blog/do-uuids-stop-idor-in-apis ——"UUID 不是修复"逐字、三态对照、ID 泄露渠道、两账户测试/403 vs 404。第三独立域。
4. **SentinelOne**《什么是不安全的直接物件参照(IDOR)》https://www.sentinelone.com/tw/cybersecurity-101/cybersecurity/insecure-direct-object-reference ——CWE-639→284→566 分类链、四攻击面、IDOR 利用四步。第四独立域。
5. **Pentrova.ai**《How to Prevent BOLA》https://pentrova.ai/blog/broken-object-level-authorization-prevention ——IDOR vs BOLA 命名分工、scope-in-query 代码、单一策略层、默认拒绝、两账户测试逐字。第五独立域。

均 2026-12-10 实拉。OWASP 官方 WebFetch 200 逐字为准，其余域只取与之一致处；无虚构。
