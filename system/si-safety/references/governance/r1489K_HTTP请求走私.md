# r1489K · HTTP 请求走私 Request Smuggling（SI · 2026-12-20 实拉）

> 判重五重锁：SKILL 节标题 + refs 目录（53 篇无同名，有 SSRF/CORS/CRLF 等但无 request smuggling）+ module-memory/SI + co-learn 全库 0 专节；四态=增（加厚现有 si-safety-governance）。与 r1351A 文件上传、r1325A LDAP 注入正交：本条专管"前后端对请求边界解析不一致"的 CWE-444。

## 一、根因与变体
- OWASP WSTG-INPV-16：HTTP 请求走私源于前端（反向代理/负载均衡/API 网关）与后端对请求如何解析不一致——两个或多个 HTTP parser 对"请求从哪开始到哪结束"分歧，攻击者注入/夹带隐藏请求被乱序处理（owasp.org/www-project-web-security-testing-guide/latest/.../16-Testing_for_HTTP_Request_Smuggling）。CWE-444 = inconsistent interpretation of HTTP requests。
- 经典成因是 Content-Length(CL) 与 Transfer-Encoding(TE) 冲突；RFC 9112 规定同时出现两者应作为错误处理（TE 覆盖 CL、该组合"might indicate an attempt to perform request smuggling"），服务器执行该规则不一致或畸形 header 解析不同即产生 desync（penetrationtestservices.com/vulnerabilities/http-request-smuggling）。
- 主要变体（按"前端用X/后端用Y"读）：

| 变体 | 前端 | 后端 | 检测思路 |
|---|---|---|---|
| CL.TE | Content-Length | Transfer-Encoding | 时序探测：后端等下一 chunk 而挂起 |
| TE.CL | Transfer-Encoding | Content-Length | 时序探测：后端等更多 body 字节 |
| TE.TE | Transfer-Encoding | Transfer-Encoding | 一方被混淆 header 欺骗而忽略 TE |
| CL.0 / 0.CL | 后端完全忽略 body | — | 差异探测 |
| H2.CL / H2.TE | HTTP/2 降级到 HTTP/1.1 时夹带 CL/TE | — | 现代高赏金类 |
| CSD（客户端 desync） | 浏览器可触发 | 不需后端 TE | Tomcat CVE-2024-21733 |

- **现代攻击面**：HTTP/2→HTTP/1.1 转换层、明文 H2C 升级、header 规范化不一致、降级时禁 headers 被重新引入、跨协议边界连接复用（OWASP）。纯 HTTP/2 降级本身不必然漏洞，当转换重构的 HTTP/1.1 请求违反后端解析假设才 desync（OWASP）。

## 二、检测与危害
- **时序探测（PortSwigger HTTP Desync Attacks）**：CL.TE 用 `Transfer-Encoding: chunked` + 短 `Content-Length: 41` + 未闭合 chunk，前端只转发蓝色部分、后端等下一 chunk size 而超时→可观察延迟；TE.CL 反过来用 `0` 终止 chunk 让后端等 X。同步服务器（TE.TE/CL.CL）会拒绝或无害处理（portswigger.net/kb/papers/z7ow0oy8/http-desync-attacks.pdf）。
- **差异确认**：夹带一个会改变下一响应的请求（如 `GET /404`），受害者请求在同一后端连接上被污染→返回 404 即证实 socket poisoning。攻击与受害请求应先尽量相似以免路由到不同后端（PortSwigger）。
- **先时序后差异**：TE.CL 探测若先执行可能用 X 污染后端 socket 伤害真实用户，故总是先跑 CL.TE 探测排除该可能（PortSwigger）。生产测试需书面授权，用自己第二个会话作"受害者"（penetrationtestservices.com；awarexone/Agentic-Bug-Hunter request-smuggling.md）。
- **危害链**：捕获他人请求/会话令牌（New Relic 密码窃取 $3k）、共享缓存投毒持久化 XSS/重定向、绕过前端 ACL 触达 admin 路由、WAF/edge 绕过（后端看到 WAF 未检视的请求）、凭证劫持（OWASP；awarexone）。真实赏金：Basecamp H2 smuggling $7.5k、Cloudflare Transform Rules hex-escape $6k、Mail.ru $5k、Tomcat CVE-2024-21733/2023-45648 各 $4.66k（awarexone）。

## 三、防御（SI 落地）
- ①**全链路 HTTP/2**、后端不降级 HTTP/1.1（HTTP/2 长度语义无歧义）；②**拒绝歧义请求**：前端拒绝同时含 CL 与 TE 的请求、转发前规范化 header；③前后端尽量同软件同配置使解析一致；④风险不可除时**禁用到后端的连接复用**，使夹带片段无法附着到他人请求（securelayer7.net PDF；penetrationtestservices.com；web-security.readthedocs.io/en/latest/web/webvuln/other/httpSmuggling.html）。
- **逐端点测试**：同一域不同端点常路由到不同后端，须逐端点单独测（PortSwigger）。
- **与 r1355A TOCTOU / r1489 前各注入分工**：那些是单请求内的解析/处理缺陷，请求走私是跨请求边界的 desync，防护点在代理/后端配置而非应用代码。

## 来源（≥5 独立域一手逐字，均 2026-12-20 检索）
1. OWASP WSTG-INPV-16 https://owasp.org/www-project-web-security-testing-guide/latest/4-Web_Application_Security_Testing/07-Input_Validation_Testing/16-Testing_for_HTTP_Request_Smuggling
2. Web Security 中文文档 https://web-security.readthedocs.io/en/latest/web/webvuln/other/httpSmuggling.html
3. PortSwigger HTTP Desync Attacks 论文 https://portswigger.net/kb/papers/z7ow0oy8/http-desync-attacks.pdf
4. Penetration Test Services 解读 https://penetrationtestservices.com/vulnerabilities/http-request-smuggling
5. SecureLayer7 PDF https://securelayer7.net/learn-pdf/web-exploitation/what-is-http-request-smuggling.pdf
6. Agentic-Bug-Hunter request-smuggling.md（赏金实例）https://github.com/awarexone/Agentic-Bug-Hunter/blob/82f4512ec432765297c36e6b3ef7dc3fe5a58be2/skills/johnwick/references/request-smuggling.md
