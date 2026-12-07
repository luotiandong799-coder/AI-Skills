# r900A · XSS 跨站脚本（CWE-79）：同一份输入落进不同上下文，需要的编码完全不同

> SI · 2026-12-07 实拉，≥3 独立域一手交叉（PortSwigger Web Security Academy + MDN Web Docs + OWASP）。零虚构，逐字来源见末节。
> 定位：与 §r796K CSP（XSS 的纵深第二层）、§二十二 CSRF（XSS 可击穿 CSRF 防护）、§r812A CORS（被信子域 XSS 放大）、§r894A CRLF（响应头拆分）分工——那些都把 XSS 当配套词或别的漏洞面，本章第一次给 XSS 本体专节：类型学 + 上下文相关输出编码 + 现代框架边界。

## 一、三类型：按"恶意脚本从哪来"分，不是按严重程度分

PortSwigger 逐字给出三分法（OWASP 同样承认第三类 DOM based，由 Amit Klein 2005 提出）：

- **Reflected XSS（反射型）**：恶意脚本来自当前 HTTP 请求——"arises when an application receives data in an HTTP request and includes that data within the immediate response in an unsafe way"。OWASP 别名 Non-Persistent / Type-I，"carried out through a single request / response cycle"；靠钓鱼链接/邮件投递，用户点恶意链接后脚本在其会话上下文执行。
- **Stored XSS（存储型 / persistent / second-order / Type-II）**：恶意脚本来自网站数据库——"arises when an application receives data from an untrusted source and includes that data within its later HTTP responses in an unsafe way"。来源不限于 HTTP 提交（评论/昵称/订单联系人），还可来自 SMTP 邮件、社交媒体帖子、网络监测的包数据；受害者请求存储信息时执行。OWASP 明言 stored XSS "particularly insidious because the indirection caused by the data store makes it more difficult to identify the threat and increases the possibility that the attack will affect multiple users"。
- **DOM-based XSS**：漏洞在客户端 JS 而非服务端——"arises when an application contains some client-side JavaScript that processes data from an untrusted source in an unsafe way, usually by writing the data back to the DOM"。典型 sink：`results.innerHTML = 'You searched for: ' + search`；payload `<img src=1 onerror='...'>`。OWASP 把它归为 Client XSS 的子集（Stored vs Reflected × Server vs Client 矩阵）。

补充类型：**Blind XSS**（OWASP）——persistent XSS 的一种，payload 存到服务端后由后台 admin 打开才触发，"hard to confirm in the real-world scenario"，常用 XSS Hunter 探测。

判据：**分类问的是"数据从哪个源进来、在哪个环节被拼进响应"**——请求即回（反射）/先存后取（存储）/纯客户端 DOM 写入（DOM-based），三者防护的落脚点不同。

## 二、能做什么、影响多大：取决于被冒用户的权限

PortSwigger 逐字列出攻击者可：冒充受害者用户、执行用户能执行的任何动作、读用户能访问的任何数据、窃取登录凭证、网页篡改（virtual defacement）、注入木马功能。影响分级（原文）：
- 全是匿名用户的宣传册站点 → 影响通常很小；
- 存敏感数据（银行交易/邮件/医疗记录）→ 通常严重；
- 被冒用户有 elevated privileges → 通常 critical，可完全控制应用与全部用户数据。

OWASP 最严重形态=泄露 session cookie 导致会话劫持与账户接管。反例警告：**"read-only" / "brochureware" 站点同样可能有严重反射型 XSS**——不要因"只读"就判无风险。

## 三、找与测：唯一输入 + 定位回显点 + 判上下文

PortSwigger 手工测试法（reflected/stored）：
1. 往每个入口提交一个短而唯一的随机字母串；
2. 找出该串在 HTTP 响应里出现的所有位置；
3. 逐位置测试"工艺化输入能否执行任意 JS"；
4. 由此确定 XSS 发生的**上下文（context）**，再选合适 payload。

DOM-based（URL 参数）类似：放唯一输入 → 浏览器开发者工具在 DOM 里搜该串 → 逐位置测可利用性。但**非 URL 源（如 document.cookie）或非 HTML sink（如 setTimeout）的 DOM XSS，没有替代品只能审 JS 代码**，极耗时；Burp Scanner 用静态+动态分析自动化。

PoC 细节：传统用 `alert()`（短、无害、明显）；但 **Chrome 92（2021-07-20）起跨源 iframe 不能调用 `alert()`**，构造高级 XSS 时改用 `print()`（PortSwigger 已同步修改 lab）。

判据：**测试产出必须包含"入口 → 回显位置 → 上下文 → 可执行 payload"四段**，只报"参数里有 `<script>`"不算验证。

## 四、防：输出编码按上下文分，CSP 只是最后防线

PortSwigger 四条组合措施 + MDN 主防御两条，合并为：

1. **入口过滤**（filter input on arrival）：按预期/合法输入尽量严格过滤。
2. **出口编码**（encode data on output）——核心。MDN 逐字："characters in the input string that potentially make it dangerous are escaped, so they are treated as text instead of being treated as part of a language like HTML"。**按输出上下文选择不同编码**（PortSwigger：HTML、URL、JavaScript、CSS 编码的组合）：
   - **HTML 元素文本上下文**：`<>` 编码为实体即可（Django/React 模板默认做：`&lt;` `&gt;` `&#x27;` `&quot;` `&amp;`）；
   - **HTML 属性上下文**：必须给属性加引号。MDN 反例 `<div class={{ my_class }}>` 未加引号 → `some_id onmouseover=alert(1)` 注入新属性；加引号 `<div class="{{ my_class }}">` 即挡。`onblur` 等事件处理器属性、`iframe.src` 天然不安全；无引号属性值 + 反引号 `onmouseover=alert(\`XSS\`)` 仍可执行（模板默认不转义反引号）；
   - **JavaScript / CSS 上下文**：把输入插进 `<script>` / `<style>` 标签内几乎总是不安全，需 JS Unicode 转义；
   - **URL 上下文**：URL 编码。
   - 判据：**"同一串输入安全与否取决于落在哪个上下文"**，换上下文必须换编码方案；不能一刀切地"全局 escape 一次"。
3. **净化（sanitization）**：当确实要把输入当 HTML 插入时（Django `safe` / React `dangerouslySetInnerHTML` 会关掉编码），用可信第三方库移除 `<script>`/内联事件处理器——MDN 推荐 DOMPurify（OWASP 也推荐）。浏览器侧用 Trusted Types API 保证输入经过净化函数。
4. **响应头**：对不含 HTML/JS 的响应，用 `Content-Type` 与 `X-Content-Type-Options` 保证浏览器按预期解析；关掉 HTTP TRACE（OWASP：即使 document.cookie 不可用也能借 TRACE 偷 cookie）。
5. **CSP 是 backup，不是替代**：MDN 逐字——"if the first defense fails and executable input makes it into a page, then a properly configured CSP should prevent the browser from executing it"；推荐 strict CSP（nonce/hash）；同时禁内联事件处理器、`javascript:` URL、`eval()` 类 API。与 §r796K 一致：**CSP 不替代输入净化**（PortSwigger 也明言"the CSP can be circumvented"）。

## 五、现代框架的边界：默认编码≠绝对安全

MDN：大多数现代模板引擎自动做输出编码（Django 五字符转换、React JSX 值自动编码）——"use a well-regarded templating engine which performs robust output encoding, and read its documentation to understand any caveats"。但自动编码只覆盖它设计的上下文：一旦用 `safe` / `dangerouslySetInnerHTML` 绕过、或落进属性未加引号、或进 `<script>`/`<style>`，保护即失效。**框架默认安全是"起点"不是"终点"**。

## 六、判非与分工

- 与 §r796K CSP：那条是"XSS 纵深第二层"（本条第 4 点引用它），本条是 XSS 本体的类型学 + 上下文编码；不并存。
- 与 §二十二 CSRF：CSRF 条有铁律"XSS 可击穿所有 CSRF 防护须先治 XSS"，本条给的是"治 XSS"的具体方法；按"合"分工。
- 与 §r812A CORS：那条讲被信任子域有 XSS 会放大 CORS 信任关系；本条讲 XSS 自身。
- 与 §r894A CRLF / §r896A CWE-78：CRLF 是响应头拆分、命令注入是服务端 shell——XSS 是客户端脚本注入，三者是不同注入面。
- 与 §r827A 反序列化 CWE-502：服务端对象重建 vs 客户端脚本执行，异命题。

## 来源（一手，逐字核验）

1. **PortSwigger Web Security Academy**《What is cross-site scripting (XSS) and how to prevent it?》https://portswigger.net/web-security/cross-site-scripting ——WebFetch 200 全文逐字（定义/how it works/三类型逐字定义/confirm with alert() 与 Chrome 92 改 print()/能做什么/影响分级/手工测试四步/CSP/dangling markup/四条预防/FAQ XSS vs CSRF vs SQLi）。第一独立域，权威机构一手。
2. **MDN Web Docs**《Cross-site scripting (XSS)》https://developer.mozilla.org/en-US/docs/Web/Security/Attacks/XSS ——WebFetch 200 全文逐字（same-origin policy 被 subvert/两个必要条件/浏览器端与服务端两例/四类文档上下文/未加引号属性注入/DOMPurify 净化/strict CSP/defense summary checklist）。第二独立域，官方开发者文档一手。
3. **OWASP**《Cross Site Scripting (XSS)》https://owasp.org/www-community/attacks/xss/ ——WebFetch 200 全文逐字（注入型定义/反射 vs 存储 vs blind/Amit Klein 2005 DOM/矩阵分类/后果/HTTP TRACE 风险/两个 JSP 例子）。第三独立域交叉。

均 2026-12-07 实拉。Wikipedia XSS 词条未单独抓取（PortSwigger/MDN/OWASP 已足三域）。
