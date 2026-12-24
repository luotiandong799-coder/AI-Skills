# r898A · HSTS 严格传输安全（RFC 6797）

> 一手来源：IETF RFC 6797 官方全文（rfc-editor.org/rfc/rfc6797.html，WebFetch 200 逐字）；交叉域：Wikiwand/维基百科 HSTS 中文词条（WebFetch 200 逐字）、百度智能云 HSTS 配置指南（WebSearch 逐字）、GitCode HSTS 头配置实战（WebSearch 逐字）。均 2026-12-07 实拉。
> OWASP Cheat Sheet 直链返 404 如实登记，未纳入证据链。

## 一、定义与头语法（§6.1）
RFC 6797（2012-11，IETF）规定：服务器在 HTTPS 响应中发 `Strict-Transport-Security` 头（STS 头），指示 UA 对该 host **强制**执行 HSTS 策略。ABNF：
```
Strict-Transport-Security = "Strict-Transport-Security" ":"
                            [ directive ]  *( ";" [ directive ] )
directive = directive-name [ "=" directive-value ]
```
处理规则（§6.1 原文）：① 指令出现顺序无关；② 每条指令 MUST 只出现一次；③ 指令名大小写不敏感；④ UA MUST 忽略任何不符合语法的 STS 头；⑤ 遇到不认识的指令，UA MUST 忽略该指令而非整个头。
示例（§6.2）：`Strict-Transport-Security: max-age=31536000`、`... max-age=15768000 ; includeSubDomains`、`max-age="31536000"`（可加引号）。

## 二、三个指令
- **max-age（§6.1.1，REQUIRED）**：「specifies the number of seconds, after the reception of the STS header field, during which the UA regards the host ... as a Known HSTS Host」。值为 delta-seconds。灰度建议 3600 起、正式 31536000（1 年）以上。
- **includeSubDomains（§6.1.2，OPTIONAL，无值）**：策略扩展到该 host 域名的所有子域。§14.4 原文「Without the "includeSubDomains" directive, HSTS is unable to protect such Secure-flagged domain cookies」——漏配会留下非 HTTPS 子域做会话劫持入口。
- **max-age=0**：删除语义（§6.1.1/§5.3/§8.1）。§6.2 原文「max-age=0; includeSubDomains」与单独 `max-age=0` 效果完全相同，因为「the includeSubDomains directive's presence ... is ignored when max-age is zero」。§8.1：已知 host 则 UA MUST 移除缓存策略，未知则 MUST NOT 记录。

## 三、发送与处理铁律
- **必须走 TLS**：§7.1「When replying to an HTTP request that was conveyed over a secure transport, an HSTS Host SHOULD include ... an STS header field」；§7.2「An HSTS Host MUST NOT include the STS header field in HTTP responses conveyed over non-secure transport」。非加密传输设的头无效（§5.1）。
- **HTTP 请求应重定向**：§7.2 服务器收到明文 HTTP 请求 SHOULD 回 301 永久重定向，Location 把 scheme 改成 `https`。
- **UA 处理**（§8.1）：只在「安全传输 + 语法合规 + 无底层 TLS 错误/警告」时才记录/更新 Known HSTS Host；多个 STS 头只处理第一个；非安全传输上的头 MUST ignore；不合语法的头 MUST ignore。§8.5：`<meta http-equiv="Strict-Transport-Security">` MUST NOT 生效。
- **URI 改写**（§8.3 步骤5）：scheme→https；显式端口 80→443；非 80 端口保留；无端口不添加。
- **错误即终止**（§8.4）：连接 Known HSTS Host 时，底层安全传输出现任何 error（warning/fatal/任意级别）MUST 终止连接，用户不能点继续。

## 四、防护机理与局限
- 消除「HTTP→HTTPS 重定向链」的首次明文窗口，抵御被动网络攻击者窃取非 Secure cookie 会话标识（§2.3.1.1 原文）。
- **bootstrap MITM（§14.6）**：用户首次以 http URI 访问未知 HSTS Host，初次交互走不安全信道，仍可被劫——即 trust-on-first-use 弱点。RFC 未给强制解法（§2.4.1.1 NOTE）。
- **preload list（§12.3，非规范性）**：浏览器厂商预置 HSTS 站点列表，类似出厂内置根 CA，用于缓解 bootstrap；要求 max-age≥1 年、includeSubDomains，且**加入后难以撤回**（需等浏览器版本更新，周期数月）——上线前必须确认全站及所有子域 HTTPS 长期可用。注意 RFC 6797 并未定义名为 `preload` 的头指令。
- 其他边界：§2.3.2.1「HSTS is not a defense against phishing per se」；§14.5 可被用于 DoS；§14.7 NTP 被攻击/无实时钟时效果下降；§8.1.1 对 IP-literal/IPv4 地址不适用；§11.1 非合规 UA 直接忽略头。

## 五、落地报四件
① 头是否只在 HTTPS 响应发（非安全传输 MUST NOT）；② max-age 取值与是否 includeSubDomains（否则子域/Secure cookie 裸奔）；③ preload 前置=全站+全子域 HTTPS 长期可用且接受撤回困难；④ bootstrap 首访风险是否已用预加载/用户声明覆盖。

## 分工
与 §r880A DNS 重绑定（管域名解析到内网）、§r892A CSWSH（握手层 CSRF）、§r885A DPoP（令牌绑密钥）、§r896A CWE-78（OS 命令注入）异命题——本条管「传输降级：把 http 强制升级 https 并在证书错误时硬停」。
