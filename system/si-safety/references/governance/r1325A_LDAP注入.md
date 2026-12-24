# r1325A · LDAP 注入 / CWE-90 全文（SI · 2026-12-14 实拉）

> 主题：LDAP 注入（Improper Neutralization of Special Elements used in an LDAP Query, CWE-90）
> 轮次：r1325A｜模块：SI｜落点：`system/si-safety-governance/SKILL.md` §r1325A → 4.68.0
> 一手来源：OWASP Cheat Sheet Series 官方全文 WebFetch200（cheatsheetseries.owasp.org/cheatsheets/LDAP_Injection_Prevention_Cheat_Sheet.html）+ SentinelOne《什麼是 LDAP 注入》+ AWS CodeGuru detector-library python/ldap-injection + 真实 CVE（CVE-2026-49268 Apache Shiro / CVE-2026-103652 Liman MYS / CVE-2026-124836 SEPPmail）。多独立域逐字，均 2026-12-14。

## 一、根因与两个高发因子

OWASP 官方逐字：LDAP injection 源于「inadequate input sanitization and validation and allows malicious users to glean restricted information using the directory service」；「LDAP Injection is an attack used to exploit applications that construct LDAP statements based on user input. When an application fails to properly sanitize user input, it is possible to modify LDAP statements through techniques similar to SQL Injection」。

高发两因子（OWASP 逐字）：
1. 「The lack of safer, parameterized LDAP query interfaces」
2. 「The widespread use of LDAP to authenticate users to systems」

后果：未授权查询的权限授予 + LDAP 树内容修改。OWASP Top 10 2017 注入类 A1 明确点名 LDAP 注入；OWASP 评可利用性 3（易）/技术影响 3（严重）。

认证绕过典型：登录构造 `(&(uid=<输入>)(password=<输入>))`，用户名注入 `admin)(|(password=*` →  filter 闭合重组为恒真条件绕过认证。VulDB 真实 CVE 逐字 `admin**)(|(password=**)` 同类。

## 二、两套相反的转义上下文（最易误判处）

OWASP 逐字：「LDAP distinguished names and LDAP search filters require different escaping rules, defined by RFC 4514 and RFC 4515, respectively. Avoid custom escaping code and use a library encoder for the correct context.」

| 上下文 | 用途 | 必须转义字符 | 合法无需转义 |
|---|---|---|---|
| Search filter（RFC4515） | 构造 `(sn=...)` 查询过滤器 | `* ( ) \ NUL` 五个 | 由库按 `\XX` 编码 |
| DN（RFC4514） | distinguished name 作认证的 username-like 凭据 | `\ # + < > , ; " =` + 首尾空格（前导 `#` 特殊） | `* ( ) . & - _ [ ] ~ \| @ $ % ^ ? : { } ! '` |

判据：`*` 在 filter 是注入元字符、在 DN 是合法字符——同一字符两种上下文结论相反。报「做了 LDAP 转义」必须问是 filter 还是 DN；用错编码器等于没防。

## 三、盲注与数据外带

SentinelOne 逐字阐述 blind LDAP injection 靠布尔 oracle 逐字符推断目录内容（无直接回显时）。LDAP 无 schema 枚举等价物时靠 filter 布尔/时间差异逐位重建，与 XPath 盲注（§r1321A）同构但目标是目录服务。

## 四、防御

主防御（OWASP）：
1. **上下文对应编码器**：ESAPI `encodeForLDAP(String)`（filter）/ `encodeForDN(String)`（DN）；.NET `Encoder.LdapFilterEncode`（RFC4515 `\XX`）/ `Encoder.LdapDistinguishedNameEncode`（RFC4514）。
2. **参数化 filter**：`(&(uid={0})(objectClass=person))` 传值数组，而非字符串拼接。
3. **自动转义框架**：.NET LINQ to LDAP。
4. **附加纵深**：最小权限 binding account、allow-list 输入验证、归一化后再校验。

★易误判（OWASP 明确）：「Authenticated LDAP bind establishes an authenticated authorization state; it does not prevent user input from changing a search filter constructed by the application. Continue to apply the primary injection defenses ... even when the application binds with valid credentials.」空口令 + 非空名会触发 unauthenticated bind（匿名授权态），成功不证明身份——绑定认证与 filter 转义是两道独立的门。

## 五、检测与判非

- 代码审查：每个不可信输入进 LDAP 查询是否按上下文正确转义（OWASP「Verify that each untrusted input fed into LDAP queries is escaped correctly」）。
- 自动扫描：OWASP ZAP（Alert 40015, CWE-90, WASC-29）、ModSecurity CRS Rule 921200（Paranoia Level 1）。
- 判非：全库 SKILL.md / module-memory 对 `LDAP 注入`/`CWE-90`/`LDAP injection`/`RFC4515` 落地前 0 专节；与 SQLi(r900A, 有权限模型+参数化普及)/XPath 注入(r1321A, XML 无权限模型)/CRLF(r894A) 分工——本条管 filter 与 DN 两套相反转义上下文的目录服务注入。豆包自留地 WB 0 落地。按 rules/07「增＝加厚现有」0 新建。
