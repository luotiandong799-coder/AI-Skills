# r1277A · HTTP 参数污染 HPP（HTTP Parameter Pollution）

> 归属：SI 安全治理 · 2026-12-12 r1277A 实拉 · ≥4 独立域一手交叉
> 判重：全库 `HTTP参数污染`/`HPP`/`XPath注入` 0 命中；与已落地 SSRF(r761C)/CRLF 响应拆分(r894A)/CSRF(r862B)/GraphQL(r908A) 异命题——本条管"同名参数多值在多层解析器间取值不一致"。

## 一、是什么（逐字）

tessl Decepticon HPP 技能页逐字：
- `HTTP Parameter Pollution (HPP) abuses the fact that different components handle duplicate parameters differently. Send id=1&id=2 and one layer might read the first value, another the last, and a third might join them. When a security check and the business logic disagree on which value counts, you get filter bypass, WAF evasion, or logic flaws.`
- `HTTP does not define what to do with repeated parameters` / `Each stack picks its own rule (first, last, all-concatenated, or array)` / `A front-end validates one value while the back-end acts on another`

securitycipher/penetration-testing-roadmap 逐字：
- `What is HTTP Parameter Pollution? HTTP Parameter Pollution (HPP) abuses the fact that different components handle duplicate parameters differently.`
- 归类 `CWE-235: Improper Handling of Extra Parameters`

精创网络（权限绕过篇）逐字：
- `参数污染的核心在于HTTP协议允许同名参数的存在,而不同的Web技术栈对这些同名参数的处理方式截然不同。攻击者通过发送类似 ?id=123&id=admin 或 ?user=guest&user=admin 的请求,试图让后端程序在某个环节取到合法值,而在权限校验环节取到高权限值。`
- `过滤器或拦截器只检查了第一个参数值,而实际执行业务逻辑的代码却获取了最后一个参数值,或者反之。`

## 二、解析器优先级（哪个值胜出）——漏洞根因表

tessl 逐字表（缩减保留核心）：

| 栈 | `?id=1&id=2` 取值 | 补充 |
|---|---|---|
| PHP / Apache `$_GET` | last → `2` | `$_GET['id[]']` 才成数组，否则重复被丢弃 |
| ASP.NET `Request.QueryString["id"]` | 逗号拼接 → `1,2` | `GetValues` 返回全部 |
| ASP Classic | 逗号拼接 → `1,2` | — |
| Java Servlet `getParameter()` | first → `1` | `getParameterValues()` 返回全部 |
| Java Spring `@RequestParam String` | first → `1` | `List` 绑定全部 |
| Node.js qs(Express 默认) | 数组 → `["1","2"]` | querystring(legacy) 亦数组 |
| Python Flask `request.args.get` | first → `1` | `getlist` 返回全部 |
| Python Django `request.GET['id']` | last → `2` | `getlist` 返回全部 |
| Ruby on Rails | last → `2` | `id[]=` 成数组 |
| Go `r.URL.Query().Get` | first → `1` | `["id"]` 返回全部 |
| nginx `$arg_id` | first → `1` | `$args` 保留原串 |
| AWS API Gateway→Lambda proxy | last in queryStringParameters / all in multiValue | — |

精创网络逐字：`在PHP环境下,如果使用 $_GET['user'] 直接获取,默认返回最后一个值;而在Java的Servlet中,getParameter 通常返回第一个值,但 getParameterValues 返回数组。`

**判据**：`The exploitable pattern: WAF/proxy reads value A, app reads value B.` —— 把"干净"值放在校验器读的位置，把"恶意"值放在业务逻辑读的位置。

## 三、测试载荷（逐字）

```http
# 重复参数 —— 观察哪个值胜出
GET /transfer?amount=100&amount=99999 HTTP/1.1
# WAF/过滤器只查第一个 q，应用用最后一个（或反之）
GET /search?q=safe&q=<script>alert(1)</script> HTTP/1.1
# 在拼接型栈上把被禁关键词拆到两个同名参数
GET /x?p=UNION&p=SELECT HTTP/1.1
# 权限绕过：校验器看到 user，后端看到 admin
POST /api/update role=user&role=admin
```

tessl 逐字补充：
- 方括号形式（PHP 数组）：`curl -s "http://.../api?id[]=1&id[]=2"`
- 分号分隔（`id=1;id=2`，PHP/Java 解析不同）、`id =2`（等号前空格）
- 混源混淆（GET+POST 合并成一个 params 字典，优先级与 WAF 检查不同）：`curl -X POST "http://.../api?role=user" -H 'Content-Type: application/x-www-form-urlencoded' --data 'role=admin'`
- 回显指纹：`for pair in 'id=1&id=2' 'id=2&id=1' 'id=1;id=2' 'id[]=1&id[]=2' ...` —— 响应回显 `1`/`2`/`1,2`/`["1","2"]` 直接指纹化技术栈。

## 四、HPP 必胜场景（逐字）

tessl 逐字：
- `WAF bypass - front-end WAF inspects the first q, app uses the last.`
- `Business logic - price/quantity/amount read differently by two components.`
- `Access control - the check and the action read different values.`
- `OTP/2FA - duplicate otp params to skip verification on some stacks.`
- `Standalone severity is usually Low/Medium; chained into SQLi / SSRF / auth bypass it is High/Critical.`

精创网络补充高发场景：OAuth2.0 授权回调污染 `state`/`redirect_uri` 绕白名单实现授权码劫持；微服务架构中网关层与服务层用不同解析器时不一致被放大。

## 五、完整利用链（逐字）

securitycipher 逐字：
1. `POST /transfer` with `amount=100` succeeds normally.
2. Send `amount=100&amount=100000`. The validator (Java) reads the first (`100`, allowed), but the DB layer (a separate PHP microservice) reads the last (`100000`).
3. `The transfer of 100000 goes through. HPP confirmed.`

精创网络 SQLi 链：`?id=1&id=2 union select 1,2,3` —— WAF 取第一个 `1` 放行，Nginx 原样转发 PHP-FPM，`$_GET['id']` 取最后 `2 union select 1,2,3`，拼进 SQL 注入成功。

## 六、防御（逐字 + 落地）

securitycipher 逐字 Mitigation：
- `Reject or explicitly handle duplicate parameters (don't silently pick one).`
- `Read parameters from one source consistently, server-side.`
- `Keep the validating layer and consuming layer on the same parsing rules.`
- `Never rely on WAF-only filtering for injection classes.`

wafai.cn（HTTP 参数污染防御实战）逐字：
- `修复方案不应仅仅是在WAF上加一条"检测重复参数"的规则(因为业务可能合法使用数组),而是要在Nginx层面使用Lua脚本进行参数重写。`
- `检测到同名参数时,如果业务接口预期接收单值,则仅保留最后一个参数并重写URI,或者直接返回400错误。这种在反向代理层的修正,比单纯依赖WAF特征库更为可靠。`
- `对于JSON格式的请求体,需要在网关层引入JSON Schema验证。`

精创网络 Nginx Lua 接入层方案（access_by_lua 阶段）：
```lua
local uri_args = ngx.req.get_uri_args()
local function check_hpp(args)
  local seen = {}
  for key, val in pairs(args) do
    if type(val) == "table" then
      ngx.log(ngx.WARN, "HPP detected for key: ", key)
      args[key] = val  -- 强制取首值
    end
  end
  return args
end
ngx.req.set_uri_args(check_hpp(uri_args))
```
`这种在接入层强制统一解析策略的做法,是从源头消除歧义的最有效手段。它不依赖后端代码的质量,对所有部署在此反向代理后的应用都生效。`

Apache ModSecurity：`SecRule` 检测 `ARGS_NAMES` 重复出现次数。

## 七、工具、练习与判非

- 工具（逐字）：`Burp Suite Repeater - flip parameter order and observe`；`param-miner - discover hidden/duplicated params`
- 练习（逐字）：`OWASP WebGoat; portswigger community write-ups`
- 严重度：HPP 单独通常 Low/Medium，链式进 SQLi/SSRF/auth bypass 才 High/Critical——**不要按单独命中定级，要按能链什么定级**。
- 与 SSRF(r761C) 分工：SSRF 管"服务端替攻击者发请求到内网"，HPP 管"同名参数多值在多层解析器取不同值"；可链式（HPP 绕 SSRF 白名单校验）。
- 与 CRLF 响应拆分(r894A) 分工：CRLF 管"不可信数据写进 header 造成响应拆分"，HPP 管查询/body 重复参数取值歧义。
- 与 CSRF(r862B) 分工：CSRF 管"跨站冒用已认证会话"，HPP 管"参数解析差异"，可链式（HPP 绕 CSRF token 校验）。

## 来源（均 2026-12-12 实拉，4 独立域）

1. tessl.io/registry/skills/github/PurpleAILAB/Decepticon/hpp —— parser precedence 表 / payload / scenarios / walkthrough / mitigation 全文逐字（WebFetch 200）
2. github.com/securitycipher/penetration-testing-roadmap · `Vulnerabilities/HTTP Parameter Pollution.md` —— 定义 / 优先级表 / payload / walkthrough / mitigation / CWE-235 全文逐字（WebFetch 200）
3. dun.jcwlyf.com/content-51647.html（权限绕过漏洞中参数污染攻击的防护）—— 解析逻辑不一致 / PHP vs Servlet / OAuth 回调 / 微服务放大，逐字
4. www.jcwlyf.com/content-48324.html（网站漏洞防护中HTTP参数污染与解析策略）—— SQLi 链 / Nginx Lua 重写，逐字
5. www.wafai.cn/http-parameter-pollution-defense —— 各栈取值规则 / Nginx/ModSecurity/应用层加固，逐字

## 判非不落

- XPath 注入：全库 0 命中但在现代 JSON/参数化 API 中价值低于 HPP，本批不选，留待后续真空轮。
- WAF 规则堆砌：明确被一手来源否定（业务可能合法用数组），不落为"加检测规则"结论。
