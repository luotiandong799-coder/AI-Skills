# r904A · HTTP Host Header 攻击（Host header injection）

> SI · 2026-12-08 实拉。≥2 独立域一手：PortSwigger Web Security Academy《HTTP Host header attacks》官方全文 WebFetch 200 逐字 + GitHub securitycipher/penetration-testing-roadmap《Host Header Injection》一手 + cn-sec.com《渗透测试之HTTP报头攻击》中文一手交叉；unsafe.sh 打靶记录 + CSDN burp 靶场作为应用侧交叉。

## 一、Host 头是什么、为什么会成为攻击面
- 官方逐字："The HTTP Host header is a mandatory request header as of HTTP/1.1. It specifies the domain name that the client wants to access."
- 用途："The purpose of the HTTP Host header is to help identify which back-end component the client wants to communicate with." 同一 IP 多应用的两种场景：①虚拟主机（single web server hosts multiple websites，称 virtual hosts）②经中间件路由（load balancer / reverse proxy / CDN，所有域名解析到中间件 IP）。
- 根因逐字："HTTP Host header attacks exploit vulnerable websites that handle the value of the Host header in an unsafe way. If the server implicitly trusts the Host header, and fails to validate or escape it properly, an attacker may be able to use this input to inject harmful payloads that manipulate server-side behavior." 直接往 Host 注入 payload 的叫 "Host header injection"。
- 关键假设错误："HTTP Host header vulnerabilities typically arise due to the flawed assumption that the header is not user controllable." 现成 Web 应用常不知自己部署在哪个域名，需生成绝对 URL（如邮件里的链接）时从 Host 取：`<a href="https://_SERVER['HOST']/support">`。
- 官方强调："many of these vulnerabilities arise not because of insecure coding but because of insecure configuration of one or more components" —— 是配置问题不是代码问题，集成第三方技术时不懂安全含义所致。
- 可覆盖头："Even if the Host header itself is handled more securely ... the Host can potentially be overridden by injecting other headers"（如 X-Forwarded-Host，很多站点默认支持且不受同等审查）。

## 二、七类攻击（官方主题清单逐字）
1. Password reset poisoning（密码重置投毒）
2. Web cache poisoning（Web 缓存投毒）
3. Exploiting classic server-side vulnerabilities（把 Host 当 SQLi 等经典服务端漏洞入口）
4. Bypassing authentication（绕过认证/访问控制）
5. Virtual host brute-forcing（虚拟主机暴力枚举找内网 vhost）
6. Routing-based SSRF（基于路由的 SSRF）
7. Connection state attacks（连接状态攻击）

官方列出的 Host 可导致的问题："Web cache poisoning / Business logic flaws in specific functionality / Routing-based SSRF / Classic server-side vulnerabilities, such as SQL injection"。

## 三、密码重置投毒（头号高危 → 账户接管）
- 正常流程：用户提交邮箱 → 站点生成高熵 token 绑账号 → 发邮件含 `https://normal-website.com/reset?token=...` → 用户点链接改密 → token 销毁。安全性前提是"只有目标用户能看到自己邮箱"。
- 投毒机制：官方逐字——"If the URL that is sent to the user is dynamically generated based on controllable input, such as the Host header"，攻击者拿受害者邮箱替他提交重置请求，拦包把 Host 改成自己域（evil-user.net）；受害者收到的是**站点发出的真邮件、含有效 token**，但域名指向攻击者：`https://evil-user.net/reset?token=...`；受害者点击（或被杀毒软件预取）token 就送到攻击者服务器，攻击者拿 token 去真站改密登录。
- 社工放大："the attacker may seek to increase the probability of the victim clicking the link by first warming them up with a fake breach notification"。
- 即使控制不了重置链接，还能用 Host 往敏感邮件注入 HTML："email clients typically don't execute JavaScript, but other HTML injection techniques like dangling markup attacks may still apply"。

## 四、探测与绕过手法（GitHub 一手逐字）
- 常见手法：① `Host: evil.com` 直接指向攻击者域；② 覆盖 `X-Forwarded-Host: evil.com`（very common）；③ 重复 Host 头（servers may honour the 2nd）；④ Host + 端口/绝对 URL in request line；⑤ 其他路由头 `X-Host` / `X-Forwarded-Server` / `X-HTTP-Host-Override`。
- 识别思路（PortSwigger exploiting）：给任意/unrecognized Host 值看是否被反射、是否影响行为；用 Burp Repeater 随意改 Host 值仍成功触发功能即证据；Param Miner 找 unkeyed header 做缓存投毒。
- CWE 映射：CWE-644（Improper Neutralization of HTTP Headers for Scripting Syntax）+ CWE-20（Improper Input Validation）。

## 五、防御（官方六条逐字）
1. 首选："avoid using the Host header altogether in server-side code. Double-check whether each URL really needs to be absolute. You will often find that you can just use a relative URL instead."
2. 必须用绝对 URL 时："require the current domain to be manually specified in a configuration file and refer to this value instead of the Host header"（消除密码重置投毒）。
3. 必须用 Host 时："checking it against a whitelist of permitted domains and rejecting or redirecting any requests for unrecognized hosts"（如 Django `ALLOWED_HOSTS`）。
4. "Don't support Host override headers ... in particular X-Forwarded-Host. Remember that these may be supported by default."
5. 防路由攻击："configure your load balancer or any reverse proxies to forward requests only to a whitelist of permitted domains"。
6. 虚拟主机隔离："avoid hosting internal-only websites and applications on the same server as public-facing content"。

## 六、报"已防 Host 头攻击"四件事
① 服务端是否完全不用 Host 拼绝对 URL（相对 URL 优先）；② 必须用时是否白名单校验 + 未知 host 拒绝/重定向；③ 是否关掉 X-Forwarded-Host 等覆盖头；④ 内网 vhost 是否与公网隔离 + 负载均衡/反代是否有转发白名单。

## 七、判非（与既有节分工）
- 与 §r812A CORS 异命题（CORS 是浏览器跨源读响应，Host 注入是服务端信任头）。
- 与 §r834A Web 缓存投毒：Host 是**触发面之一**（unkeyed header），本节给 Host 这个面的完整手法与防御；缓存侧机制在 §r834A。
- 与 §r849A SSRF：routing-based SSRF 是 Host 头的七类利用之一，SSRF 出网治理在 §r849A。
- 与 §r894A CRLF 注入：CRLF 是往 header 里塞 CR/LF 结束头部，Host 注入是用 Host 值做信任输入，两者 sink 不同。
- 豆包自留地 WB 0 落地；SI 全库 0 专节（仅 §r834A/§r812A 配套词）。
