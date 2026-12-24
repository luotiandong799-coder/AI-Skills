# r892A · CSWSH 跨站 WebSocket 劫持（SI · 2026-12-04 实拉）

> 全文归档。正文摘要见 `../SKILL.md` r892A 节。两独立域一手逐字：PortSwigger Web Security Academy + MDN WebSockets 官方。

## 定义与根因

PortSwigger 逐字：「Cross-site WebSocket hijacking (also known as cross-origin WebSocket hijacking) involves a cross-site request forgery (CSRF) vulnerability on a WebSocket handshake. It arises when the WebSocket handshake request relies solely on HTTP cookies for session handling and does not contain any CSRF tokens or other unpredictable values.」——CSWSH 本质是 WebSocket **握手上的 CSRF**，成立条件=握手只靠 cookie 维持会话、无 token/不可预测值。

攻击者自建域上的页面可向易受攻击应用发起跨域 WebSocket 连接，应用把连接当**受害者会话上下文**处理。攻击者页面可经该连接收发任意消息。PortSwigger 逐字：「unlike regular CSRF, the attacker gains two-way interaction with the compromised application」——这是 CSWSH 与常规 CSRF 的关键差异：**双向交互**。

## 独点1 · 双向交互 = 既能冒充操作，也能读回敏感数据

常规 CSRF 只能单向「写」（发请求触发动作）；CSWSH 因 WebSocket 全双工，攻击者在受害者连接上下文里能：
1. **冒充受害者做未授权操作**：若应用用客户端生成的 WebSocket 消息执行敏感动作，攻击者跨域构造对应消息触发。
2. **读取敏感数据**：若应用用服务端 WebSocket 消息回传敏感数据，攻击者截获这些消息拿到受害者数据；有时只需「静待传入消息」即可拿到敏感数据。
PortSwigger 逐字：「Retrieve sensitive data that the user can access. Unlike with regular CSRF, cross-site WebSocket hijacking gives the attacker two-way interaction」。

## 独点2 · Sec-WebSocket-Key 不是防护，判定只看会话凭证是否仅 cookie

PortSwigger 逐字：`Sec-WebSocket-Key` 头「contains a random value to prevent errors from caching proxies, and is not used for authentication or session handling purposes.」——不要把握手里的随机 key 误当 CSRF token。判定握手是否可被 CSRF：**只看会话凭证是不是只有 cookie**（示例握手 `Cookie: session=...` 无其他 token 即疑似易受攻击）。攻击前提是普通 CSRF 三条件（相关动作+cookie 会话+无不可预测参数）在握手上成立。

## 独点3 · 防御：Origin 白名单（不可预测 token 作纵深），且 Origin 检查只防浏览器

MDN 逐字：「All browsers send an `Origin` header. You can use this header for security (checking for same origin, automatically allowing or denying, etc.) and send a 403 Forbidden if you don't like what you see. **This is effective against Cross Site WebSocket Hijacking (CSWH)**」。但 MDN 同时警告：「non-browser agents can send a faked `Origin`. Most applications reject requests without this header.」——Origin 检查挡浏览器侧跨域页面，非浏览器客户端可伪造，故缺 Origin 头应拒。

纵深=在握手里加不可预测 CSRF token（PortSwigger 判定条件即「是否含 token 或其他不可预测值」）。注意边界：①Origin 校验仅防浏览器发起的跨站连接，不能替代认证授权；②WebSocket 建连后消息层仍需各自授权，「握手可信」不等于「每条消息可执行任意动作」；③与 §r862B CSRF（表单/HTTP 请求层）、§r838A 证书校验、§r795K JWT 验签分工——那几条管 HTTP 请求/凭据层，本条专管 WebSocket 握手的跨站劫持面。

## 来源与判非

- **一手1** PortSwigger Web Security Academy《Cross-site WebSocket hijacking》(portswigger.net/web-security/websockets/cross-site-websocket-hijacking，WebFetch 200 全文逐字：定义/双向交互影响/判定条件/Sec-WebSocket-Key 非认证用途/含 lab)——**第一独立域·官方教材一手**。
- **一手2** MDN《Writing WebSocket servers》(developer.mozilla.org/en-US/docs/Web/API/WebSockets_API/Writing_WebSocket_servers，WebFetch 200 全文逐字：客户端握手/Origin 头用于防 CSWH/非浏览器可伪造 Origin/Sec-WebSocket-Accept 派生)——**第二独立域·官方文档一手**。
- **判非**：全库 `SKILL.md` / `module-memory` 对 `WebSocket` / `CSWSH` / `跨站WebSocket劫持` / `Origin 头校验` **0 专节**（`WebSocket` 命中仅在浏览器自动化/上下文压缩等异命题文件，非 SI 攻击面）；`§r862B CSRF` 管 HTTP 请求层 CSRF、`§r838A 证书校验` 管 TLS 身份，均异命题。豆包自留地（wb-execute-discipline / wb-context-compressor）WB 0 落地。按 rules/07 四态判「增＝加厚现有 `si-safety-governance`」，0 新建 / 0 合并 / 0 删除。来源日期 2026-12-04 逐字。
