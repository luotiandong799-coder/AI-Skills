# r1242A · postMessage 双向 origin 锁（SI · 2026-12-11 实拉全文与判非）

> 主技能 `system/si-safety-governance/SKILL.md` §r1242A。≥2 独立域一手：MDN 官方文档 + HackTricks 全文，Fluid Attacks / PentesterLab 交叉。

## 一手来源逐字

**MDN — Window: postMessage() method（WebFetch 200 全文，官方一手）**
- `targetOrigin`：「Specifies the origin the recipient window must have in order to receive the event. In order for the event to be dispatched, the origin must match exactly (including scheme, hostname, and port). If omitted, it defaults to `"/"`, which is the origin that is calling the method.」
- 「Always provide a specific `targetOrigin`, not `*`, if you know where the other window's document should be located. Failing to provide a specific target could disclose data to a malicious site.」
- `event.origin`：「This string is the concatenation of the protocol and "://", the host name if one exists, and ":" followed by a port number... Note that this origin is not guaranteed to be the current or future origin of that window, which might have been navigated to a different location since postMessage was called.」
- Security concerns：「If you do not expect to receive messages from other sites, do not add any event listeners for message events. This is a completely foolproof way to avoid security problems.」「always verify the sender's identity using the `origin` and possibly `source` properties」「Having verified identity, however, you still should always verify the syntax of the received message.」「Always specify an exact target origin, not `*`, when you use postMessage to dispatch data to other windows. A malicious site can change the location of the window without your knowledge, and therefore it can intercept the data sent using postMessage.」
- Notes：「Failure to check the `origin` and possibly `source` properties enables cross-site scripting attacks.」扩展里 `source` 恒为 null；web 页只能用 `*` 广播给扩展但 discouraged；`file:` 也要求 `*`。

**HackTricks — PostMessage Vulnerabilities（WebFetch 200 全文，独立域一手）**
- 「targetOrigin can be `*` or an exact origin such as https://company.com. With an exact origin, the browser delivers the message only if the target window currently has that origin. With `*`, the message can be delivered regardless of the target window's current origin.」
- 「if a page can be framed (no effective X-Frame-Options or CSP frame-ancestors protection) and sends a sensitive message with a wildcard targetOrigin, an attacker may navigate the iframe to an attacker-controlled origin and receive the message there. Note that if the page can be iframed but the targetOrigin is set to a URL and not to a wildcard, this trick won't work.」
- 「Do not use event.isTrusted as sender authorization. It indicates whether the browser dispatched the event rather than whether JavaScript called dispatchEvent; it does not prove that a MessageEvent came from a trusted origin or genuine user action. Validate event.origin, and where relevant event.source, instead.」
- 「The use of indexOf() for origin validation in PostMessage events may be susceptible to bypassing」`"https://app-sj17.marketo.com".indexOf("https://app-sj17.ma")`；`search()`/`match()` 隐式转正则、`.` 通配；子串方案检查 `http:` 可被 `javascript:print()//http:` 骗过。
- 「If a receiver only checks event.origin (e.g., trusts any *.trusted.com) you can often find a "relay" page on that origin that echoes attacker-controlled params via postMessage」；「A strict event.origin check only works if the trusted origin cannot run attacker JS」。
- opaque origin：sandbox 无 allow-same-origin → `"null"`；popup 继承 sandbox；`e.origin == window.origin` 两边都 `"null"` 却不同源。
- 「A check of event.source alone is also insufficient. A frame's WindowProxy remains the same object when its document navigates」；可建立即删除的 iframe 令 source=null。
- CAPIG：`capig-events.js` 只在 `window.opener` 存在时注册，存 `host: event.origin` 后拼 `${host}/sdk/${pixel_id}/iwl.js` → origin trust 升级成 script-src。
- partner iframe 一处 XSS 即成桥，特权 listener 里 `target.innerHTML = html` 即同域 DOM XSS。
- 修复：「If you do not expect... do not add any event listeners for message events」；严格 `event.origin` 全等 + source + 消息形状；扩展用 `runtime.sendMessage`。

**交叉域**：Fluid Attacks SAST-AIDOS《Javascript Postmessage Wildcard Origin》（2026-05-21 更新）；PentesterLab Glossary《postMessage Vulnerability》。

## 三独点

1. 发送端 `targetOrigin` 精确匹配（scheme/host/port 全等），`*` 与防 frame 是两道独立门。
2. 接收端 `origin` 全等 + `source` + 消息结构；六种伪校验（indexOf/正则/origin==/source/isTrusted/URL 子串）逐个判非。
3. 可信源不是边界：trusted relay、partner XSS、origin→script-src pivot；不监听最稳。

## 判非与分工

- 不重复 §r1219J SameSite/Cookie 前缀（跨站**请求**带不带 cookie）、§r796K CSP（页面能加载什么）、§r800C 原型污染（消息喂 `__proto__` 是下游 sink）。
- 豆包自留地 `wb-execute-discipline` / `wb-context-compressor` 本轮 0 落地。
