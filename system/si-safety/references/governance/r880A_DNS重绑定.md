# r880A SI · DNS 重绑定

> 学习轮 r880A · 2026-12-01 · 一手实拉存档 · 模块 SI · 主技能 system/si-safety-governance

## r880A · DNS 重绑定：同源策略认域名不认 IP，短 TTL 把可信名翻到内网

### 独点1 · 机制与与 SSRF 的分工
根因 = 同源策略（SOP）按 scheme/domain/port 定源、完全不看 IP。攻击者控制一个域名并把 TTL 设为 0 或极短：首次解析返回自己的公网 IP，让受害者浏览器加载恶意 JS；随后把 A 记录改指 `127.0.0.1` 或 `192.168.x.x`，同一域名在浏览器眼里仍是同源，JS 即可读取内网 / 路由器 / IoT / 本地服务的响应（这些服务常误把"只能内网访问"当作认证）。

PortSwigger slides 把它归为 "The unfashionable flaw — Web Spoofing: An Internet Con Game, DNS Rebinding"，搜索热度长期低迷但从未消失。

与 SSRF 分工：SSRF 是服务端代发未授权请求；重绑定是受害者浏览器被借道当代言人。二者可组合——DNS rebinding 本身就是 SSRF 的常见绕过手法（校验时公网 IP、实际请求时内网 IP）。

### 独点2 · HTTPS 能挡的原因与"SOP 的隐含契约"
HTTPS 能挡是因为证书绑定域名，IP 变化时 TLS 握手时对不上；但只把服务 bind 到 localhost 不是认证——那只是连接来源过滤，而重绑定恰恰是从"被允许的位置"发起请求。

unboundcompute 原文点破根假设：SOP 信任 hostname，并假设页面存活期内 hostname 一直指向同一台机器；而 DNS 天生允许一名多址，浏览器分不清合法迁移与恶意重绑定——"The browser is not broken. It is honoring a contract that DNS never promised to keep."

配合浏览器端口扫描：重绑定天然与浏览器端口扫描成对——扫描先告诉攻击者内网哪个端口有服务，重绑定再把"已发现的服务"变成脚本有权读取的目标，两半都只需要一个打开的标签页。

### 独点3 · 四道防线与边界
1. **服务端逐请求校验 Host 头**命中白名单，否则 403。浏览器发出的 Host 始终是攻击者域名（地址栏里的名字），JS 改不了；重绑定落地时服务看到不认识的 Host 直接拒。unbound 原文称这是 "single most important server side fix"，Transmission 的历史漏洞补丁即用此法。
2. **真认证**：要求攻击者页面没有的凭据；"binding to localhost is not authentication"。
3. **DNS 解析器过滤**：公网域名若返回 `192.168.x.x`/`10.x.x.x`/`127.0.0.1`/链路本地元数据地址，解析器丢弃或改写应答（dnsmasq 及多家企业 resolver 的 rebinding protection）。网络层兜底，不是逐服务修复。
4. **浏览器 PNA（Private Network Access，原 CORS-RFC1918）**：公网页面访问 RFC1918 私有 IP 先发 CORS 预检 OPTIONS，目标须显式回允许头；绝大多数路由器 / 媒体服务器 / IoT 不会配，预检失败攻击即失效。只管公网→内网，内网页互访不受限。

边界：PNA 主要在 Chrome 系主流覆盖，老浏览器 / 未打补丁的内网终端仍可中；2010 年前后家庭路由器 / IoT 大量出现，现代浏览器 PNA 普及后浏览器侧难度大幅提升，但在 SSRF 绕过场景仍是 CTF / 代码审计高频点。SSRF 场景的正确防御 = 解析拿全部 IP 列表 → 校验全部 IP 非私有/回环 → 固定该 IP 建 TCP 连接并手设 Host 头为原域名 → 不再二次解析。

报「已防 DNS 重绑定」四件 = Host 头是否逐请求白名单校验 / 是否有真认证而非网络位置 / DNS resolver 是否过滤私有应答 / 是否覆盖老浏览器与内网终端。

### 来源与判非（2026-12-01 全文逐字）
- PortSwigger《Hunting evasive vulnerabilities — Finding flaws that others miss》slides（James Kettle）："The unfashionable flaw / Web Spoofing: An Internet Con Game / DNS Rebinding" 及搜索热度图。
- unboundcompute《How DNS Rebinding Works and Reaches Inside Your Private Network》：Host 头校验single most important、Transmission、PNA、DNS contract 原文、port scanning 配对。
- CSDN《DNS 重绑定漏洞原理、攻击复现与防御》两篇：TTL=0/极短、SOP 只认域名不认 IP、HTTPS 证书校验、PNA 预检、SSRF 场景正确写法。
- wafai.cn《DNS重绑定攻击防御实战：Host校验与解析隔离》：unbound + Nginx + 应用代码三层防线、Host 头始终是攻击者域名。
- apviso glossary《DNS Rebinding》：短 TTL 换 IP、内网服务缺 Host 校验与认证、IoT/开发服务器/云元数据为目标。
- 与 §r849A SSRF（服务端代发）、§r862B CSRF（带 cookie 发请求）分工；豆包自留地 WB 0 落地。
