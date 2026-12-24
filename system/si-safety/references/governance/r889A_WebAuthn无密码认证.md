# r889A SI · WebAuthn / FIDO2 无密码认证

> 学习轮 r889A · 2026-12-04 · 一手实拉存档 · 模块 SI · 主技能 system/si-safety-governance

## 独点1 根因：密码是「可phishing/可重放/服务端存共享秘密」，WebAuthn 换成公私钥+源绑定

密码认证的三大结构性缺陷：可钓鱼（假站骗取后可复用）、可撞库（一处泄露跨站复用）、服务端必须存可验证的秘密（数据库成攻击目标）。WebAuthn（W3C + FIDO 规范）由浏览器 API 让服务器用公钥密码学注册/认证：为每个网站创建一对 credential（私钥安全存用户设备，公钥+随机 credential ID 送服务器），服务器只拿公钥。「The server can then use that public key to prove the user's identity.」「The fact that the server receives no secret has far-reaching implications for the security of users and organizations. Databases are no longer as attractive to hackers, because the public keys aren't useful to them.」FIDO2 = WebAuthn（浏览器 API）+ CTAP（客户端到认证器协议），passkey 是其上的通行凭据。注册凭证 challenge 必须是服务端随机字节以防重放（"a randomly generated string from the server as a challenge to prevent replay attacks"）。与 §r838A 证书校验（TLS 层验「是对的人」）、§r885A DPoP（应用层把令牌绑到密钥）分工：那两条解决传输/令牌层，本条解决「登录凭据本身」——换掉密码原语。

## 独点2 防钓鱼的关键不是「多一步」而是 credential 绑定 origin：repurposing 跨站失效

WebAuthn 三大属性首条即 **Scoped**：「A keypair is only useful for a specific origin, like browser cookies. A keypair registered at 'webauthn.guide' cannot be used at 'evil-webauthn.guide', mitigating the threat of phishing.」绑定靠 `rp.id` ——「The id must be a subset of the domain currently in the browser」，注册时的 rp.id 与认证时浏览器给出的 origin/callerOrigin 必须匹配，认证器只对本源签 assertion；钓鱼站域名不同，即使诱导用户在假页触发 ceremony，拿到的 assertion 也绑着真站 rpId、在假站无效，用户交互被诱导也无法跨站复用。认证断言由私钥签名、服务器用注册的公钥验签 + 验 challenge（防重放）+ 验 origin/rpId（防跨站）+ 验 signCount（防克隆），四件缺一不可。FIDO 官方原文「FIDO standards use standard public key cryptography techniques to provide phishing-resistant authentication」「Unlike passwords, passkeys are always strong and phishing-resistant」—— phishing-resistant 是设计属性（源绑定+公钥），不是「比密码多一个因素」的加成。

## 独点3 两种形态（同步 vs 设备绑定）与「无共享秘密」的诚信边界

FIDO 官方定义：「Passkeys can be securely synced across a user's devices, or bound to a particular device (device-bound passkeys).」同步态靠跨设备凭据管理器/厂商账户恢复，便利性高但把「凭据可得性」托付给 provider 账户安全；设备绑定态（硬件安全密钥）原文「offer the highest security assurance」，凭据不可导出、抗远程攻击最强但丢失不可恢复。多因素判定：「the passkeys are kept on a user's devices (something the user 'has') and — if the RP requests User Verification — can only be exercised by the user with a biometric or PIN (something the user 'is' or 'knows')」——UV 是 RP 可选请求，不是天然强制。「no shared secrets」指服务端无秘密可偷，不代表端点无风险：XSS/RCE 仍能在用户已解锁设备时滥用已存在的凭据（与 §r885A 客户端不可信代码同源）。诚信边界：FIDO 引 Verizon DBIR 称密码致 80% breaches、Yubico 称 phishing 暴露降 99.99%——均为厂商/报告立场数据，不可当独立因果结论；监管承认度原文「some regulatory regimes still have to evolve to recognize passkeys as one of the officially listed forms of multi-factor authentication」。报「用了 passkey」四件=synced 还是 device-bound/是否请求 UV/rp.id 取值与校验/是否验 signCount。

## 来源与判非
- 一手1 webauthn.guide《Guide to Web Authentication》WebFetch 200 全文逐字（W3C+FIDO 规范定位、Scoped 属性、rp.id 子集、challenge 防重放、注册流程与 publicKeyCredentialCreationOptions 字段）。
- 一手2 FIDO Alliance 官方 Passkeys 页（fidoalliance.org/fido2/）WebFetch 200 全文逐字（passkey 定义、public key cryptography phishing-resistant、FIDO2=WebAuthn+CTAP、synced vs device-bound、UV 双因素、no shared secrets、regulatory caveat、80%/99.99% 立场数据标注）。
- 辅助：developers.google.com/identity/passkeys WebFetch 失败（本地回退禁用 CODEBUDDY_WEBFETCH_DISABLE_LOCAL_FALLBACK=1）如实登记、未冒充全文，与落地无关。
- 判非：全库 SKILL.md/module-memory 对 `WebAuthn`/`FIDO2`/`passkey`/`rp.id`/`phishing-resistant`/`无密码认证` **0 专节**（`§r838A` 证书校验管 TLS 验人、`§r885A` DPoP 管令牌绑密钥、`§r862B` CSRF 管浏览器带 cookie，均异命题）；豆包自留地 WB 0 落地。按 rules/07「优＝加厚现有」，0 新建/0 合并/0 删除。
