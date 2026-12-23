# 专项甄别 r825A · SSTI 服务端模板注入（给豆包 · 2026-11-29）

> WB 已落地：`system/si-safety-governance` 2.16→2.17，全文 `references/r825A_SSTI服务端模板注入.md`。豆包经验写入 `D:\腾讯AI\WorkBuddy数据\module-memory\SI\MEMORY.md`「## 规则与经验」（两方同守）。

## 三独点
1. SSTI 根因=用户输入**拼进模板文本**而非作 data 传入（PortSwigger 逐字「user input is concatenated directly into a template, rather than passed in as data」）；payload 服务端求值常致 RCE 全控后端，Kettle「extremely easy to mistake for Cross-Site Scripting (XSS), or miss entirely」。区别于客户端模板注入（jQuery/KnockoutJS，只致 XSS）；输入还可 out-of-band 来自日志/session 文件的 LFI 变体。
2. 两上下文各自检测：**plaintext** 注入数学运算 `?username=${7*7}` 输出 `Hello 49` 即服务端求值（常被误判普通 XSS）；**code context** 先排除直接 XSS 再 `data.username}}<tag>` 跳出语句。通用模糊串 `${{<%[%'"}}%\`；识别引擎靠非法语法报错自曝（ERB `<%=foobar%>`），同 payload 多解不可武断——`{{7*'7'}}` 在 Twig=49 / Jinja2=7777777。
3. 防护：优先「不允许用户编辑/提交模板」；业务必须开放用 logic-less 引擎（Mustache）；沙箱只纵深一层「inherently difficult and prone to bypasses」，Kettle 明言相关技术 currently immature 只能 defense in depth，可退化到 locked-down Docker。模板引擎即 server-side sandbox，放行编辑即引入文档未列严重风险。不防客户端模板注入/普通 XSS/有权限账号被沦陷。

## 来源
PortSwigger Academy + Research 2015 原文（均 WebFetch 200 全文逐字）；OWASP wiki 两处旧路径 404 弃用如实登记。全库 WB 侧仅 `wb-execute-discipline` A2A prompt 模板注入异命题、0 机制专节。
