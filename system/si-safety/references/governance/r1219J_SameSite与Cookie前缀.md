# r1219J · r1219J_SameSite与Cookie前缀

轮次：r1219J｜模块：system｜日期：2026-12-10

## 正文节（已加厚 SKILL.md）

## r1219J · SameSite 与 Cookie 前缀：跨站带不带、谁能设、发给谁，三件事分层锁（SI · 2026-12-10 实拉，≥2 独立域一手交叉，3 独点；全文见 `references/r1219J_SameSite与Cookie前缀.md`）
- **★SameSite 三值 = CSRF 第一道闸**：MDN 逐字——Strict「仅同站请求发送，跨站链接进来也不发」；Lax「跨站子资源不发，但从外站点链接进源站会发」，是未设置时的现代默认，「足以用户跟踪但挡掉许多 CSRF」；None「跨站同站都发」，必须同时 `Secure`，否则浏览器拒绝（逐字报错 `rejected because it has the "SameSite=None" attribute but is missing the "secure" attribute`）。→ 判据：会话 cookie 默认 Lax；确需跨站（嵌入/单点）用 None+Secure 并另配 CSRF token。
- **★site 的定义会反直觉**：web.dev 逐字「The 'site' is the combination of domain suffix and the part of domain immediately preceding it」，由 Public Suffix List 决定——`www.web.dev` 请求 `static.web.dev` 是同站；但 `your-project.github.io` 与 `my-project.github.io` 因 github.io 是公共后缀，算**跨站**。→ 判据：判断同站/跨站查 PSL，别按「看起来同一个域」猜；多租户共享后缀平台尤其要验。
- **★前缀把来源锁成安全边界**：MDN 逐字——`__Secure-` 必须由安全页(HTTPS)设置且带 `Secure`；`__Host-` 额外禁 `Domain` 且 `Path=/`，「guarantees such cookies are only sent to the host that set them」，是最接近「来源即安全边界」的 cookie。`HttpOnly` 挡 JS 读（缓解 XSS，但 XSS 发起的请求仍会带 cookie）；`Partitioned`(CHIPS) 须配 `Secure`；省略 `Domain` 即 host-only 更严；`Path` 逐字「not intended as a security measure」。→ 报四件：SameSite 取值、是否 Secure/HttpOnly、前缀与 Domain/Path、site 判定依据。与 §CSRF/§XSS 分工：那些是攻击类型，本条是 cookie 侧的最小权限配置。
- 来源：MDN《Set-Cookie header》英文全文（Domain/Expires/HttpOnly/Partitioned/Path/SameSite/Cookie prefixes 全属性）；web.dev《SameSite cookies explained》简繁双页（site 定义/PSL/github.io 例/Strict-Lax 语义/RFC6265bis）；MDN 中文《Set-Cookie》（None+Secure 报错原文）；MDN《Document.cookie》（__Secure-/__Host- 前缀约束）。均 2026-12-10 逐字。

## 判重与来源说明

本报告为 2026-12-10 一手实拉逐字记录，≥2 独立域交叉；所有 URL 与逐字片段已在正文节来源行列出。
