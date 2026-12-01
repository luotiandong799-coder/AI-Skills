# r875C SI · SRI子资源完整性

> 学习轮 r875C（遍3）· 2026-12-01 · 一手实拉存档

## r875C · SRI 子资源完整性：CSP 管"从哪加载"，SRI 管"字节是不是我要的那份"

**独点1** SRI(Subresource Integrity)=浏览器校验外链资源(CDN 上的 JS/CSS)哈希是否被篡改：在 `<script>`/`<link>` 的 `integrity` 属性写 `算法前缀-base64 摘要`(允许 sha256/384/512, 可多个空格分隔、命中任一即通过), 浏览器下载后哈希比对, 不符即丢弃。针对的威胁=攻击者控制 CDN 或中间人改文件→一处投毒波及所有引用站点。跨域取资源还须 CORS：`crossorigin="anonymous"` 是 integrity 的强制伴侣, CDN 不返回 `Access-Control-Allow-Origin` 会直接校验失败；漏写 crossorigin 时某些浏览器跳过 SRI→防护形同虚设。

**独点2** CSP 与 SRI 是串联的三道门而非替代：①CSP script-src 在发请求前按 nonce/hash 决定这个标签能不能发(allowed origin)；②CORS 匿名取资源；③SRI 在响应体到达后哈希校验字节("这个 CDN 的这份文件是不是我锁定的那份")；全过才执行。nonce + `strict-dynamic`(CSP L3)传播信任到可信代码插入的脚本, `object-src 'none'`/`base-uri 'none'` 分别堵插件执行与 base 注入。优先级：script-src 含 nonce/hash 时 `unsafe-inline` 被忽略；含 `strict-dynamic` 时所有 host/scheme 源被忽略——老引擎仍跑旧白名单, 新引擎执行最紧解释, 单一 header 无 fails-open。

**独点3** 生成与运维：`openssl dgst -sha384 -binary lib.js | openssl base64 -A` 拼 `sha384-` 前缀；构建工具可用 webpack-subresource-integrity 自动生成。固定版本第三方库手工加 SRI 足够；版本频繁更新须插件/服务端动态生成, 否则升级易漏改哈希。Trusted Types(`require-trusted-types-for 'script'`)守 DOM sink(innerHTML/eval/script.src), 是第三条正交防线(Chromium 先行)。边界：SRI 不防"源站自己发布了恶意但哈希正确的版本"(需锁定摘要+审计), 也不替 CSP 防内联注入。与 §r796K CSP 分工：那条管加载白名单, 本条管内容字节完整性。豆包自留地 WB 0 落地。

**来源与判非**：MDN Web Docs 子资源完整性(integrity 格式/sha256-384-512/CORS 要求) + subresource-integrity.com(CSP nonce+SRI+Trusted Types 三道门/优先级矩阵) + content-security-policy.com 指令速查 + CSDN Web安全防线(crossorigin 坑/openssl 生成) + csp-guide.com(CSP 与 SRI 互补)（WebSearch 2026-12-01 全文逐字）。
