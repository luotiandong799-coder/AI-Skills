# r834A · Web 缓存投毒（Web Cache Poisoning）· SI · 2026-11-30

> 一手：PortSwigger Web Security Academy《Web cache poisoning》主页 + 《Exploiting cache design flaws》页（均 WebFetch 200 全文逐字）；PortSwigger Research《Practical Web Cache Poisoning》（2018，WebFetch 200 全文逐字）。Cloudflare `developers.cloudflare.com/cache/concepts/cache-poisoning/` 返回 404 如实登记。
> 判重：全库 SKILL.md / module-memory / co-learn 对 `Web cache poisoning`/`缓存投毒` 0 机制专节（§十三 r753C 是 CI 构建缓存跨工作流投毒，异命题）；豆包自留地 WB 0 落地，按 rules/07「增＝加厚现有」0 新建。

## 定义与两阶段（独点1）
- 官方逐字："Web cache poisoning is an advanced technique whereby an attacker exploits the behavior of a web server and cache so that a harmful HTTP response is served to other users."
- 两阶段："First, the attacker must work out how to elicit a response from the back-end server that inadvertently contains some kind of dangerous payload. Once successful, they need to make sure that their response is cached and subsequently served to the intended victims."
- 缓存机制：cache 位于 server 与 user 间保存响应，后续等价请求直接从 cache 取、不经后端。cache key = 请求组件的预定义子集（通常 request line + `Host`），不在 key 中的组件称 **unkeyed**；key 匹配即视为等价，"the other components of the request are ignored altogether by the cache"。
- 是分发手段非独立攻击："The poisoned cache is more a means of distribution than a standalone attack"；可分发 XSS / JavaScript injection / open redirection。
- 危害取决于两因素："What exactly the attacker can successfully get cached"（payload 危害）与 "The amount of traffic on the affected page"（流量）。缓存时长不决定危害——"An attack can usually be scripted in such a way that it re-poisons the cache indefinitely."
- Research 定义逐字："The objective of web cache poisoning is to send a request that causes a harmful response that gets saved in the cache and served to other users."；根因 "any difference in the response triggered by an unkeyed input may be stored and served to other users."
- Research 明言本方法非唯一："you can also use HTTP Response Splitting and Request Smuggling - but it is the most reliable."（与 §二十五 r804C 请求走私分工）

## 构造三步与 unkeyed 输入（独点2）
1. **识别并评估 unkeyed inputs**：手动加随机 header 观察响应差异（反射或触发不同响应），用 Burp Comparer 比对；`Param Miner`（BApp）自动化 "Guess headers"。Research 真实案例中发现的 unkeyed 头：`X-Forwarded-Host`、`X-Host`、`X-Forwarded-Server`、`X-Forwarded-Scheme`、`X-Original-URL`、`X-Rewrite-URL`、cookie（`language=pl`/`language=en`）。`X-Original-URL`/`X-Rewrite-URL` 源自 Symfony←Zend，"a huge number of PHP applications unwittingly support these headers"。
2. **诱导后端出有害响应**：unkeyed 输入被反射且未净化、或用于动态生成数据即为入口；评估去向——HTML 反射（XSS）、`<script src>` 脚本导入、Open Graph URL、canonical link、重定向目标、内部路由、JS 加载的数据源、能否与其他 unkeyed 输入组合。
3. **让响应被缓存**：是否缓存取决于 file extension / content type / route / status code / response headers。`Age` 与 `max-age` 分别给当前响应年龄与过期年龄，"tell us the precise second we should send our payload"；`CF-Cache-Status` 指示 Cloudflare 是否考虑缓存。验证=不带恶意头重发 + 在另一台机器的浏览器直接取 URL。
- **cache buster 是必需项**："Cached responses can mask unkeyed inputs, so if you're trying to manually detect or explore unkeyed inputs, a cache-buster is crucial."；审计线上站点时 "accidentally poisoning other visitors is a perpetual hazard"，Param Miner 给所有出站请求加固定值 cache buster 以自观测而不影响他人。
- 复现失败排查（2021 更新）：Burp/浏览器复现差异多在 keyed 部分——Param Miner 的 `Add fcbz cachebuster`、或服务端把 `Accept-Encoding` 纳入 cache key（Burp `Remove unsupported encodings` 改写该头）。
- 链式攻击：单头无用但组合可成害——`X-Forwarded-Host: xyz` 只改 Set-Cookie domain、"By itself this is useless"；`X-Forwarded-Scheme: nothttps` 只出固定 HTTPS 重定向；两者组合 `X-Forwarded-Host: attacker.com + X-Forwarded-Scheme: nothttps` → 任意域重定向，"possible to steal CSRF tokens from a custom HTTP header by redirecting a POST request"。
- 真实案例（Research）：Red Hat Open Graph XSS、Unity `X-Host` 脚本导入、data.gov `data-site-root` → i18n JSON 投毒 SVG onload、Mozilla SHIELD 配置 URL 劫持（NGINX 缓存、影响 Firefox 数千万日活）、Goodhire/HubSpot `X-Forwarded-Server` 内部路由混淆、Cloudflare blog/Ghost 隐藏路由污染（Safari HSTS / Edge 302-to-HTTPS 绕过 mixed-content）、Drupal `X-Original-URL` 内部缓存污染外部缓存（2018-05-29 披露、2018-08-01 协调补丁）。
- `Vary` 双重角色：主页称 "specifies a list of additional headers that should be treated as part of the cache key even if they are normally unkeyed"（如 `User-Agent`），可被攻击者利用做定向污染（已知受害者 UA 则只影响该 UA）；Research 指其局限 "in practice, the Vary header is only used in a rudimentary way, CDNs like Cloudflare ignore it outright"。

## 防御与边界（独点3）
- 最稳："The definitive way to prevent web cache poisoning would clearly be to disable caching altogether."；Research "The most robust defense against cache poisoning is to disable caching."（承认对部分站点不现实）。
- 只缓存纯静态："restricting it to purely static responses is also effective, provided you are sufficiently wary about what you class as 'static'"——须防攻击者诱后端取恶意版静态资源。
- 不从 header/cookie 取输入："avoiding taking input from headers and cookies is an effective way to prevent cache poisoning"，但 "it's hard to know if other layers and frameworks are sneaking in support for extra headers" ⇒ "auditing every page of your application with Param Miner to flush out unkeyed inputs"。
- 已发现 unkeyed 输入：理想 "outright disable them"；否则 "strip the inputs at the cache layer, or add them to the cache key"；部分缓存支持 `Vary`、部分支持自定义 cache key（可能限企业版）。
- 其他：若因性能要把某物排除出 cache key，"rewrite the request instead"；拒收 fat `GET`（第三方技术可能默认允许）；修客户端漏洞——"some of your clients may have a cache at their end ... client-side vulnerabilities like XSS in HTTP headers should never be ignored"；第三方技术默认配置须审（"only as secure as your weakest point"）。
- **声明不防**：CI 构建缓存投毒（§十三 r753C，不同缓存层与威胁模型）、HTTP response splitting / request smuggling（Research 列为另外两种投毒路径，§二十五 r804C）、应用本身鉴权缺失、无缓存的客户端侧漏洞。
- 验收四件：cache key 含哪些组件 / unkeyed 输入是否已审计 / 是否剥离或入键 / 是否只缓存静态。

## 与相邻节分工
§十三 r753C 管 CI 构建缓存跨工作流投毒；§r812A CORS 管跨源读响应；§r815A 开放重定向常作投毒载荷；§二十五 r804C 请求走私是另一类缓存/边界攻击（Research 列为并列投毒路径而非本节内容）。
