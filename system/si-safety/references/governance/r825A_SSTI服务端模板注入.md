# r825A · SSTI 服务端模板注入（SI · 2026-11-29 一手实拉全文）

> 主题：server-side template injection（SSTI）。落地：SKILL.md §三十二（2.16.0→2.17.0）。
> 判重：全库 SKILL.md + module-memory + co-learn 对 `SSTI`/`server-side template`/`模板注入`/`template injection` 命中仅 `wb-execute-discipline` §A2A「标准化 payload 替代 prompt 模板注入」一句（异命题、豆包自留地 WB 0 落地）。按 rules/07 四态判「增＝加厚现有」0 新建。

## 一手来源（≥2 独立域，均 WebFetch 200 全文逐字）

1. PortSwigger Web Security Academy《Server-side template injection》
   https://portswigger.net/web-security/server-side-template-injection — 2026-11-29 取，全文逐字。
2. PortSwigger Research《Server-side template injection》(James Kettle, 2015-08-05, updated 2025-09-03)
   https://portswigger.net/research/server-side-template-injection — 2026-11-29 取，全文逐字。
3. OWASP wiki 旧路径 `wiki.owasp.org/index.php/Server_Side_Template_Injection` 返回 404、`owasp.org/www-community/attacks/Server_Side_Template_Injection` 返回 404 → 弃用，如实登记，不冒充全文。

## 定义与根因（逐字）

- Academy: "Server-side template injection is when an attacker is able to use native template syntax to inject a malicious payload into a template, which is then executed server-side."
- "Template engines are designed to generate web pages by combining fixed templates with volatile data. Server-side template injection attacks can occur when user input is concatenated directly into a template, rather than passed in as data."
- "Server-side template injection payloads are delivered and evaluated server-side, potentially making them much more dangerous than a typical client-side template injection."
- Research (Kettle): "Unsafely embedding user input in templates enables Server-Side Template Injection, a frequently critical vulnerability that is extremely easy to mistake for Cross-Site Scripting (XSS), or miss entirely. Unlike XSS, Template Injection can be used to directly attack web servers' internals and often obtain Remote Code Execution (RCE), turning every vulnerable application into a potential pivot point."
- 根因对照（Academy）：安全写法 `$output = $twig->render("Dear {first_name},", array("first_name" => $user.first_name) );`（用户值只作 data）；不安全写法 `$output = $twig->render("Dear " . $_GET['name']);`（模板本身被动态拼接）。「In some ways, this is similar to SQL injection vulnerabilities occurring in poorly written prepared statements.」

## 影响（独点 1）

- Academy: "At the severe end of the scale, an attacker can potentially achieve remote code execution, taking full control of the back-end server and using it to perform other attacks on internal infrastructure."；即使拿不到完整 RCE，也常可读服务器敏感数据与任意文件。
- Research: "Template Injection can arise both through developer error, and through the intentional exposure of templates in an attempt to offer rich functionality, as commonly done by wikis, blogs, marketing applications and content management systems."；"many template engines offer a 'sandboxed' mode for this express purpose"；"Generic exploits are demonstrated for five of the most popular template engines, including escapes from sandboxes whose entire purpose is to handle user-supplied templates in a safe way."
- 出 band 来源：Research 明写输入可能来自 out-of-band，"it may occur as a Local File Include (LFI) variant, exploitable through classic LFI techniques such as code embedded in log files, session files, or /proc/self/env"。

## 两上下文检测 + 引擎识别（独点 2）

- Academy 两上下文（各自检测法不同）：**Plaintext context**——模板原生语法被渲染成 HTML，常被误判成普通 XSS；注入数学运算验证，如 `?username=${7*7}` 输出 `Hello 49` 即服务端求值。**Code context**——用户输入落在模板表达式内部（变量名），先确认无直接 XSS，再用 `data.username}}<tag>` 跳出语句并注入 HTML，若输出 `Hello Carlos<tag>` 即存在 SSTI。
- Research 对应：plaintext 用 template-agnostic payload `smarty=Hello ${7*7}` / `freemarker=Hello ${7*7}` 一次探测多引擎；code context 用 `personal_greeting=username}}<tag>` 跳出。
- 通用模糊串（Academy）：`${{<%[%'"}}%\`，抛异常即说明注入的模板语法可能被服务端解释。
- **识别引擎**：提交非法语法让报错自曝（Academy 举 ERB `<%=foobar%>` 报 `(erb):1:in <main>': undefined local variable or method foobar' ... /usr/lib/ruby/2.5.0/erb.rb`）；Research 用 Burp decision tree 语言特定 payload。
- **单 payload 多成功不可武断**（Research 逐字）："the probe {{7*'7'}} would result in 49 in Twig, 7777777 in Jinja2, and neither if no template language is in use."；Academy 同句 Twig=49 / Jinja2=7777777。

## 防护（独点 3）

- Academy: "The best way to prevent server-side template injection is to not allow any users to modify or submit new templates."；业务必须开放时优先 "logic-less" 引擎（如 Mustache），"Separating the logic from presentation as much as possible can greatly reduce your exposure to the most dangerous template-based attacks"。
- 沙箱只算纵深一层："sandboxing untrusted code is inherently difficult and prone to bypasses"；Research: "Many modern technologies designed to prevent templates from doing harm are currently immature and should not be relied on except as a defense in depth measure."；Academy 补一招 "accept that arbitrary code execution is all but inevitable and apply your own sandboxing by deploying your template environment in a locked-down Docker container"。
- Research 定性："Template engines are server-side sandboxes. As a result, allowing untrusted users to edit templates introduces an array of serious risks, which may or may not be evident in the template system's documentation."

## 落地判据与边界

- 报「用了模板引擎」须写三件：用户输入是 data 还是拼进模板文本 / 是否开放给用户编辑模板 / 沙箱与容器隔离层级。
- 不防：客户端模板注入（jQuery/KnockoutJS，Research 明写本文只管 server-side）、普通 XSS、开发者有意赋予的可信模板权限被账号沦陷滥用（Academy 承认 "this clearly poses a huge security risk if an attacker is able to compromise an account with such privileges"）。
- 与 §十五 SSRF 分工：SSRF 管服务器出网，SSTI 管模板语法被当指令执行；与 §二十二 CSRF / §二十三 协作授权防伪 / §8.3 pickle 加载均是不同 sink。
