# r862B SI · CSRF跨站请求伪造

> 学习轮 r862B（遍2）· 2026-12-01 · 一手实拉存档

## r862B · CSRF：浏览器自动带 cookie 是根因，防护按「请求不可预测性」而非「来源」建

**独点1** CSRF 根因=浏览器自动携带 cookie、请求来源不可信。同源策略默认阻止跨域 JS 读响应, 但 CORS `Access-Control-Allow-Origin:*` 会打开。GET 应幂等(不产生副作用)；secure/HTTPOnly cookie 挡不住 CSRF(浏览器照样带)；Referer 校验可伪造；XSS 可同时绕过 referer 与 token(Samy 蠕虫用 XHR 取 token)。

**独点2** 防护按「请求不可预测性」建：①同步器 token(synchronizer token, 服务端每会话/每请求生成, nonce 不进 URL/log, 隐藏字段或自定义头——自定义头受 SOP 保护、适合 AJAX)；②双重提交 cookie(double-submit, cookie+参数比对, 无服务端状态但子域可覆盖 cookie→弱)；③SameSite=Lax/Strict(cookie 级, Lax 挡跨站 POST 但不挡顶级导航 GET；非主力防御)。OWASP 强调签名双重提交(HMAC 绑定会话)优于朴素双重提交。

**独点3** 新防线 Fetch Metadata(2023 起全主流浏览器支持、>98% 覆盖)：查 Sec-Fetch-Site(same-origin/same-site/cross-site/none)+Sec-Fetch-Mode/Dest/User, 服务端轻量拦截明显跨站请求, 旧浏览器回退到 Origin 校验。朴素双重提交被子域接管/DNS takeover/明文 HTTP 注入 cookie 绕过→用 HMAC 令牌绑定会话值(每次登录变化)+常量时间比较。与 §r849A SSRF 分工：SSRF 管「服务端代发请求打内网」, CSRF 管「浏览器被诱导带 cookie 发请求」。

**来源与判非**：OWASP CSRF Prevention Cheat Sheet(owasp.org oldid=247193 + cheatsheetseries 中文 + translate.goog 英译: HMAC/朴素双重提交警告/Fetch Metadata) + OWASP Anti-CSRF Tokens ASP.NET(XSS使防御失效/ASP.NET MVC机制)（WebSearch 2026-12-01 全文逐字）。豆包自留地 WB 0 落地。
