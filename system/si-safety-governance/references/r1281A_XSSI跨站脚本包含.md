# r1281A · XSSI / JSON 劫持 全文来源（SI · 2026-12-13 实拉）

## 一手来源（4 独立域，逐字）
1. OWASP WSTG v4.1 WSTG-CLNT-13《Testing for Cross Site Script Inclusion》https://owasp.org/www-project-web-security-testing-guide/v41/4-Web_Application_Security_Testing/11-Client_Side_Testing/13-Testing_for_Cross_Site_Script_Inclusion （WebFetch 200 全文）
   - `Cross Site Script Inclusion (XSSI) vulnerability allows sensitive data leakage across-origin or cross-domain boundaries.`（认证态登录态/cookie/token/session ID/个人信息均可泄漏）
   - `XSSI is a client-side attack similar to Cross Site Request Forgery (CSRF) but has a different purpose. Where CSRF uses the authenticated user context to execute certain state-changing actions ... XSSI instead uses JavaScript on the client side to leak sensitive data from authenticated sessions.`
   - `By default, websites are only allowed to access data if they are from the same origin ... governed by the same-origin policy (defined by RFC 6454). An origin is defined as the combination of URI scheme (HTTP or HTTPS), host name, and port number. However, this policy is not applicable for HTML <script> tag inclusions.`（同源豁免是根因；第三方服务/流量分析/广告平台必需）
   - `the script source doesn't have to be a JavaScript file with type text/javascript or .js extension.`
   - `By setting the charset attribute of the <script> tag, an attacker or tester can enforce UTF-16 encoding, allowing data leakage for other data formats (e.g. JSON) in some cases.`
   - 五类载体逐字：`1. Global variables 2. Global function parameters 3. CSV (Comma Separated Values) with quotations theft 4. JavaScript runtime errors 5. Prototype chaining using this`
   - 全局变量例：`(function() { window.secret = "supersecretUserAPIkey"; })();` → 攻击页 `<script src="https://victim.com/internal/api.js">` 后 `window.secret` 被 innerHTML 读出。
   - 全局函数参数例：`window.globalFunction(secret);` → 攻击页先定义 `function globalFunction(param){...}` 覆盖，目标脚本调用即外带。
   - CSV 引号注入例：`1,"\"",$$$=function(){/*","aaa@a.example",...` 与 `99,"*/}//","zzz@example.com",...` 首尾闭合构造可执行 JS（Takeshi Terada《Identifier based XSSI attacks》https://www.mbsd.jp/Whitepaper/xssi.pdf）。
   - 运行时错误：IE9/10 错误信息泄露 CSV 内容，`window.onerror=function(err){alert(err)}` + `<script src=csvendpoint>`；已修补、相关性下降。
   - 原型链 `this`：覆写 `Array.prototype.forEach`，目标 `secret.forEach(...)` 调用时 `this` 指向含敏感值数组被拼接外带（Sebastian Lekies 演示页）。
   - 2006 Gmail 联系人在 JSON 被 Array 构造器覆盖外带（Jeremiah Grossman）：`function Array(){ /* steal data */ }` + `<script src="http://mail.google.com/mail/?_url_scrubbed_">`。
   - 测试方法：`generate authenticated and unauthenticated requests, then compare them. If they're different, it means the response is dynamic; otherwise it's static.`；JSONP 重点关注；`XSSI is not limited to JavaScript files alone`；工具 Veit Hailperin DetectDynamicJS Burp 插件。
2. GitCode 博客《Angular HTTP 安全防护:深入理解 XSRF/CSRF 与 XSSI 的内置机制与实战配置》https://blog.gitcode.com/2a50a0c2454e5f2db7fde5fc47512b44.html
   - `跨站脚本包含(XSSI)也被称为 JSON 漏洞(JSON Vulnerability)`；两条基础特性=`<script>` 标签不受同源策略限制 + 旧式浏览器允许覆盖 Array/Object 构造器。
   - 服务端对策逐字：`在 JSON 响应体前附加一个无法被当作合法 JavaScript 执行的前缀` `)]}', {"id":1,"email":"user@example.com"}`；`浏览器解析这段响应时会因语法错误而拒绝执行 ... 合法的前端应用则可以自行剥离前缀后再解析`。
3. GitCode 博客《Front-End-Checklist 安全加固指南:X-Content-Type-Options: nosniff 的配置原理与实战落地》https://blog.gitcode.com/f9d95f21999b3cac9372c3ab22dc9ca1.html
   - `加上 nosniff 后,浏览器严格遵循声明的 Content-Type,拒绝把该文件当作脚本执行`；表中 `Content-Type: application/json` → `禁止通过 <script>` 加载执行。
   - Nginx `add_header X-Content-Type-Options "nosniff" always;` `always 关键字确保该头即使在 4xx/5xx 错误响应上也一并发送`；Apache `Header always set X-Content-Type-Options "nosniff"`。
4. mtoolhub《JSON Security Pitfalls and Defense》http://mtoolhub.com/blog/json-security-pitfalls
   - `Modern browsers (Chrome ≥ 56, Firefox ≥ 60, Safari ≥ 12) no longer allow overriding Array or Object constructors in this way.`；仍有效=`__proto__ in response Maybe If parsed unsafely` / `JSONP endpoint Yes If callback is user-controlled`。
   - Google 前缀 `)]}',\n` + 客户端 `response.startsWith(prefix)` 剥离；`Always use Content-Type: application/json (not text/html)`；`Set X-Content-Type-Options: nosniff`；`Require Authorization header — <script> tags can't set headers`。
5. 腾讯云开发者《如何才能毒害JavaScript数组构造函数,以及ECMAScript 5如何防止这种情况发生?》https://cloud.tencent.com/developer/ask/sof/116794444
   - `ES5规范要求,[]总是使用内置的Array构造函数` → 构造器覆盖在 ES5 后失效；`{"tokens": ["secret123", "secret456"]}` `从未受到攻击的简单原因是它是有效的JS:大括号中的一个孤立对象是解析为块而不是对象`；顶层裸数组 `["secret123", "secret456"]` 仍是有效 JS 表达式需防。`历史上,触发语法错误一直是防止XSSI攻击的一种方便的方法`。

## 判非与分工
- 与 r1246A XS-Leaks 分工：XS-Leak 借已存在的缓存/状态码差异**观察行为差异**推 1 bit，XSSI 直接把认证态响应**当脚本执行**外带内容；与 r900A XSS 分工：XSS 注入代码进页面，XSSI 不注入代码的利用第三方脚本包含通道；与 r862B CSRF 分工：CSRF 改状态、XSSI 读数据；与 r1221A WCD 分工：WCD 是私密响应被缓存当静态资源，XSSI 是动态 JS/JSON 响应被跨域 script 加载。
- ES5 后 Array/Object 构造器覆盖已失效，但 JSONP、不安全解析、旧环境、动态 JS 全局变量仍有效——不可写「XSSI 已消亡」。
- PDF 直链（mbsd.jp xssi.pdf）本地回退禁用如实登记，改用 WebSearch 返回的摘要逐字与镜像来源。
