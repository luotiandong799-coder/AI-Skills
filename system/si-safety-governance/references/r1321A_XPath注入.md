# r1321A · XPath 注入（CWE-643）：XML 无权限模型，注入成功即读整个文档

来源（2026-12-14 实拉，4 独立域逐字）：
- Fortify VulnCat 官方 `https://vulncat.fortify.com/zh-cn/detail?category=XPath%20Injection`（WebFetch 200 全文，CWE-643 映射）
- CyberGlossary 中文 `https://www.cyberglossary.org/zh/term/xpath-injection`
- GitHub langbyyi/CyberStrikeAI-SRC `skills/xpath-injection-testing/SKILL.md` v3.0（认证绕过/盲注/OAST/SAML 滥用攻击链）
- CSDN aisec.blog `https://aisec.blog.csdn.net/article/details/153587391`（Java VulnerableAuthenticator 拼接实例 + 盲注逐字符）

判重：全库标题级 0 命中；`r1277A` references 第 133 行明确「XPath 注入：全库 0 命中但在现代 JSON/参数化 API 中价值低于 HPP，本批不选，留待后续真空轮」——本轮兑现。与 XXE(r820A) 分工=XXE 是 DTD/实体读文件 + SSRF，XPath 注入是查询逻辑被拼改越权读节点；与 SQLi(r900A) 分工=SQL 有 GRANT/REVOKE 权限模型，XPath 没有。

## 独点 1 · 根因=无权限模型 + 无方言差异，一次注入读全文档
Fortify 逐字：触发两条件「数据从一个不可信赖的数据源进入程序」「数据用于动态构造一个 XPath 查询」。示例 `NSString *query = @"/accounts/account[actId='" + accountStr + @"']/email/text()";`，用户输入 `1' or '1' = '1` 使查询变 `/accounts/account[acctID='1' or '1' = '1']/email/text()`，恒真 → 逻辑等价 `//email/text()`，绕过「只返回已认证用户条目」的约束。
CyberStrikeAI-SRC 逐字：`XPath是W3C标准语言、无方言差异、无权限模型——一旦注入成功即可读取整个XML文档(无GRANT/REVOKE),危害面远超SQL注入`。
→ 判据：**漏洞面由「XML 无权限模型」决定，不由 payload 复杂度决定**；只挡引号不等于恢复权限边界。

## 独点 2 · 盲注是主战场：无 UNION / 无 schema 泄露，靠布尔与二分逐字符外带
CyberGlossary 示例：`substring(//secret,1,1)='a'` 布尔盲 XPath 外带；登录查询 `//user[name/text()='admin' or '1'='1' and password/text()='x']` 绕过认证。
CyberStrikeAI-SRC 列出盲注四法：二分 / 字符集二分 / 位运算 / 超时外带 / OAST；并标 XPath 1.0/2.0/3.1 差异与 XQuery 注入面（BaseX/eXist/MarkLogic）、XML 安全联动（XXE/XInclude/XSLT RCE）、SAML/SSO 的 XSW 签名包装滥用。
→ 判据：**XPath 注入比 SQLi 更依赖盲注**——没有 information_schema 可枚举，只能靠布尔/时间 oracle 逐位重建；出现 level shift/anomaly 时按时间戳定位更稳。

## 独点 3 · 防御=参数化 API 优先，转义是退路且必须配合白名单
Fortify/CyberGlossary 共同建议：参数化 XPath API（变量绑定）+ 严格白名单 + 敏感查询迁出 XML 存储。
实操坑：XPath 不像 SQL 有普及的 prepared statement，很多语言库只能手工把 `'` 双写成 `''`；但 `substring()` / `string-length()` / `contains()` 等函数同样是攻击面，只转义引号挡不住布尔盲注。
→ 判据：**「转义引号」≠「已参数化」**；能绑变量就绑变量，不能就输入白名单（枚举值/正则）+ 最小权限 XML 视图，与 §r820A XXE（禁 DTD/禁外部实体）是两道独立的门。

触发词：XPath 注入、XPath Injection、CWE-643、XML 注入、布尔盲注、XQuery 注入、无权限模型、参数化 XPath。
