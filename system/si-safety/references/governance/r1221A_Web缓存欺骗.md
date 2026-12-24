# r1221A · Web 缓存欺骗（Web Cache Deception, WCD）

> 来源等级：一手官方（PortSwigger Web Security Academy 全文 WebFetch 200 逐字）+ 多域独立交叉（payloadplayground / hacking-notes.jord4n.pro / hacktricks.wiki 中文 / 77169.net / CSDN）。实拉 2026-12-10，均逐字核对。
> 落点：`system/si-safety-governance/SKILL.md` §r1221A → 4.31.0；共学路由 SI。

## 一、定义与根因（PortSwigger 逐字）

> "Web cache deception is a vulnerability that enables an attacker to trick a web cache into storing sensitive, dynamic content. It's caused by discrepancies between how the cache server and origin server handle requests."

攻击链（官方逐字要点）："an attacker persuades a victim to visit a malicious URL, inducing the victim's browser to make an ambiguous request for sensitive content. The cache misinterprets this as a request for a static resource and stores the response. The attacker can then request the same URL to access the cached response, gaining unauthorized access to private information."

**一句话**：受害者带会话访问「动态路径 + 静态后缀」，源站仍返回私密动态体，缓存按静态规则存下，攻击者无凭证取回。判据 = authenticated store + unauthenticated read。

## 二、构造三步（官方逐字）

1. "Identify a target endpoint that returns a dynamic response containing sensitive information. Review responses in Burp, as some sensitive information may not be visible on the rendered page. Focus on endpoints that support the `GET`, `HEAD`, or `OPTIONS` methods as requests that alter the origin server's state are generally not cached."
2. "Identify a discrepancy in how the cache and origin server parse the URL path. This could be a discrepancy in how they: Map URLs to resources / Process delimiter characters / Normalize paths."
3. "Craft a malicious URL that uses the discrepancy to trick the cache into storing a dynamic response. ... Using Burp, you can then send a request to the same URL to fetch the cached response containing the victim's data. Avoid doing this directly in the browser as some applications redirect users without a session or invalidate local data, which could hide a vulnerability."

## 三、三类缓存规则与利用方向

### 3.1 静态扩展名（static extension）
> "Cache rules often target static resources by matching common file extensions like `.css` or `.js`. This is the default behavior in most CDNs."

利用 = 让 cache 看到静态后缀、origin 忽略。分隔符解码差异：用 encoded delimiter 加后缀给 cache 看而 origin 不看；"Make sure that you also test encoded non-printable characters, particularly `%00`, `%0A` and `%09`. If these characters are decoded they can also truncate the URL path."

### 3.2 静态目录（static directory）
> "Cache rules often target these directories by matching specific URL path prefixes, like `/static`, `/assets`, `/scripts`, or `/images`."

规范化差异例子（官方逐字）：`/static/..%2fprofile` —— "An origin server that decodes slash characters and resolves dot-segments would normalize the path to `/profile` and return profile information. A cache that doesn't resolve dot-segments or decode slashes would interpret the path as `/static/..%2fprofile`. If the cache stores responses for requests with the `/static` prefix, it would cache and serve the profile information."

关键约束（官方逐字）："each dot-segment in the path traversal sequence needs to be encoded. Otherwise, the victim's browser will resolve it before forwarding the request to the cache. Therefore, an exploitable normalization discrepancy requires that either the cache or origin server decodes characters in the path traversal sequence as well as resolving dot-segments."

- 探测 origin 规范化：对不可缓存资源（用 `POST` 等非幂等方法）发 `/aaa/..%2fprofile`；响应与 base 相同 → origin 解码 slash 且解析 dot-segment；404 → 未解码或未解析。
- 探测 cache 规范化：对已缓存静态资源发 `/aaa/..%2fassets/js/stockCheck.js`；不再缓存 → cache 映射前不规范化（说明有 `/assets` 前缀规则）；仍缓存 → 可能已规范化。目录前缀后加 traversal `/assets/..%2fjs/stockCheck.js` 反测。用 `/assets/aaa` 确认规则基于前缀（注意 404 有时不缓存，不能反证）。

### 3.3 精确文件名（file name）
> "Certain files such as `robots.txt`, `index.html`, and `favicon.ico` are common files found on web servers. They're often cached due to their infrequent changes. Cache rules target these files by matching the exact file name string."

探测 payload `/profile%2f%2e%2e%2findex.html`：缓存 → cache 规范化到 `/index.html`；不缓存 → cache 未解码 slash/未解析 dot-segment。
**方向相反（官方逐字）**："Because the response is only cached if the request matches the exact file name, you can only exploit a discrepancy where the cache server resolves encoded dot-segments, but the origin server doesn't."（静态目录是 origin 解析而 cache 不解析。两方向不可混。）

## 四、验证与确认（多域交叉）

- 二次请求看 MISS→HIT、`X-Cache` / `CF-Cache-Status` / `X-Cache-Status` 翻转、`Age` 递增 → 已缓存。
- `Cache-Control: no-store` / `Pragma: no-cache` 取 origin 基线体，与后续缓存体比对证明欺骗为真。
- 从真实静态资源反推规则：读 `Cache-Control` / `s-maxage` / `Vary`；对动态路径批量后缀 `css js png ico svg woff2 json txt pdf` 扫哪个命中缓存规则（Burp Param Miner "Web cache deception" 扫描同类）。
- 头号高危：泄露 CSRF / session / password-reset token → 账户接管；SPA 场景把用户输入拼进带鉴权头的 API 路径，`../` 重定向到 `/token.css` 被 CDN 缓存（hacktricks.wiki）。

## 五、防御（官方逐字五条）

1. "Always use `Cache-Control` headers to mark dynamic resources, set with the directives `no-store` and `private`."
2. "Configure your CDN settings so that your caching rules don't override the `Cache-Control` header."
3. "Activate any protection that your CDN has against web cache deception attacks. Many CDNs enable you to set a cache rule that verifies that the response `Content-Type` matches the request's URL file extension. For example, Cloudflare's Cache Deception Armor."
4. "Verify that there aren't any discrepancies between how the origin server and the cache interpret URL paths."
5. 应用层加固（中文一手）：敏感路径 `Vary: Cookie` / `Vary: Authorization`；框架路由锚定结尾（Django `^myprofile/?$`、Express 不混用静态托管与动态路由、Nginx 精确 `= /myprofile`）；CDN 敏感路径绕过缓存、Cookie 入缓存键；`X-Content-Type-Options: nosniff`。

**报四件**：动态资源是否 no-store/private；CDN 缓存规则是否覆盖 Cache-Control；Content-Type 与 URL 扩展名是否校验；origin/cache 路径解析差异是否消除。

## 六、边界与分工

- 与 §r834A Web 缓存投毒分工：WCP 是 unkeyed 输入诱导后端出恶意响应、被缓存分发给其他用户（投毒内容 + 分发手段）；WCD 是**受害者私密动态响应被误判为静态存下**、攻击者取回（欺骗缓存误分类）。命中面不同（keyed/unkeyed vs path-extension/prefix/filename）。
- 与 §r906A 路径遍历分工：那里是 Web 入参打到文件系统 API；WCD 借 path traversal 制造 cache/origin 的**规范化差异**，落点是缓存误存而非读文件。
- 与 XSS / CSRF / BOLA 分工：那些是攻击类型；WCD 是缓存层的信息泄露通道，可为它们放大 token 外泄。
- 声明不防：CDN 内部缓存投毒（§r753C 异命题）、HTTP 请求走私（§r804C）、源站鉴权缺失；会话未过期时缓存窗口内可反复取。

## 七、来源著录

- PortSwigger Web Security Academy《Web cache deception》官方全文（定义/构造三步/静态扩展名/静态目录/文件名/规范化检测/防御五条），WebFetch 200 逐字。
- payloadplayground《Web Cache Deception Cheat Sheet》全文（分隔符谱系/扩展名扫表/MISS→HIT 验证/五步利用流程）。
- hacking-notes.jord4n.pro《Cache Deception — Cheat Sheet》全文（静态扩展/目录/路径参数混淆/Cloudflare 按扩展缓存忽略 private 指令/Akamai 规则差异）。
- hacktricks.wiki 中文《缓存投毒与缓存欺骗》全文（SPA + `../` + 鉴权头 → CDN 缓存 JSON 令牌链）。
- 77169.net《Web 缓存欺骗攻击：路径混淆与 CDN 静态缓存滥用》全文（诱导手法/五步攻击/手工检测/分层防御）。
- CSDN《网页缓存欺骗(Web cache deception)》全文（三类缓存识别规则：扩展名/目录/固定文件名；解析差异二维表）。
