# r902A · SQL 注入 CWE-89 一手全文

## 来源与诚信（≥2 独立域一手，2026-12-07）
- OWASP Cheat Sheet Series《SQL Injection Prevention Cheat Sheet》：https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html （WebFetch 200 全文逐字）
- MITRE CWE-89《Improper Neutralization of Special Elements used in an SQL Command》：https://cwe.mitre.org/data/definitions/89.html （WebFetch 200 全文逐字，CWE 5.0 2026-10-28）

## OWASP 逐字
- "A SQL injection attack occurs when untrusted data (usually strings) becomes part of a query's SQL syntax, modifying the logic of the SQL request."
- 恶意数据源："an HTTP request ... an LDAP directory ... an incoming email ... a third party REST API service ... the database itself."
- Impact: "read data from the database, modify database data ... execute administration operations on the database ... recover the content of a given file ... and, in some cases, execute operating system commands."
- Resolution: "define the SQL structure separately from its data values, then bind those values through the database API: use parameterized queries for dynamic data values; use fixed application-owned choices for dynamic table names, column names, sort order (ASC, DESC), etc."
- ORM: "Applications using these frameworks might be vulnerable to injections of these query languages: JPQL injections (JPA); HQL injections (Hibernate)."
- 不安全示例（拼接）：`String query = "SELECT account_balance FROM user_data WHERE user_name = '" + request.getParameter("customerName") + "'";`——安全版 `...WHERE user_name = ?` + `statement.setString(1, customerName)`；"An input such as `tom' or '1'='1` is treated as the literal username to match, not as a condition added to the query. Parameter binding prevents this value from changing SQL syntax; it does not decide whether the caller may access the matching account."
- 存储过程："Binding procedure arguments protects the call, not dynamic SQL constructed inside the procedure."；PostgreSQL 文档 `EXECUTE ... USING` 绑值、`format('%I', ...)` 引用标识符；"Identifier quoting protects SQL syntax, but does not restrict which tables the application may select."
- Primary Defenses："parameterized queries ...; for structural parts that cannot be parameterized (table names, column names, sort direction), map user choices to a strict allow-list of fixed, application-owned values."；"Relying on manually escaping dynamic inputs is error-prone and is strongly discouraged."
- Allow-List："Parameter markers represent data values, not table names, column names, or SQL keywords such as ASC and DESC"；switch 把 PARAM 映射到 `roomTable`/`floorTable`，default `throw new InputValidationException("unexpected table name")`。
- Manually escaping (STRONGLY DISCOURAGED)："Do not manually escape untrusted values to construct SQL queries. Use parameterized queries instead."；三个失败原因="SQL escaping rules are not always straightforward; different SQL dialects have different rules; some databases have configuration which might affect the escaping behavior (such as MySQL NO_BACKSLASH_ESCAPES)."
- Least Privilege："Start from the ground up to determine what access rights your application accounts require"；"DO NOT ASSIGN DBA OR ADMIN TYPE ACCESS TO YOUR APPLICATION ACCOUNTS"；"Don't run your DBMS as root or system! ... MySQL runs as system on Windows by default!"；view 例="exposes product names and retail prices while omitting supplier costs"，且"Queries against views still require parameterization to prevent SQL injection."
- Input Validation："Input validation complements parameter binding; it does not replace it. Continue binding all data values, even when they pass type, length, or format checks."
- Testing："Preparing the outer call is not evidence that a procedure's internal SQL is safe."

## MITRE CWE-89 逐字
- Definition："The product constructs all or part of an SQL command using externally-influenced input from an upstream component, but it does not neutralize or incorrectly neutralizes special elements that could modify the intended SQL command when it is sent to a downstream component. Without sufficient removal or quoting of SQL syntax in user-controllable inputs, the generated SQL query can cause those inputs to be interpreted as SQL instead of ordinary user data."
- Base 级："a weakness that is still mostly independent of a resource or technology, but with sufficient details to provide specific methods for detection and prevention."；别名 SQL Injection / SQLi；Likelihood Of Exploit=High；SQL=Often Prevalent。
- Example 2：`name' OR 'a'='a` → "The addition of the: `OR 'a'='a` condition causes the WHERE clause to always evaluate to true ... returns all entries stored in the items table, regardless of their specified owner."
- Example 3：`name'; DELETE FROM items; --` → "Many database servers ... allow multiple SQL statements separated by semicolons to be executed at once."；尾部 `--` "specifies to most database servers that the remainder of the statement is to be treated as a comment and not executed."
- Example 4：`'; exec master..xp_cmdshell 'dir' --` 拆成三条：空结果查询 + shell 执行 dir + 注释。
- Example 5（cookie）："The programmer may have skipped any input validation on $id under the assumption that attackers cannot modify the cookie. However, this is easy to do with custom client code or even in the web browser."；修复用 `intval()`。
- Example 6（allowlist 缺陷）：连字符 `--` 是注释、撇号 `'` 是数据/命令分隔符，"a programmer may want to use a prepared statement or apply an encoding routine".
- Mitigation 1："Process SQL queries using prepared statements, parameterized queries, or stored procedures. These features should accept parameters or variables and support strong typing. Do not dynamically construct and execute query strings within these features using 'exec' or similar functionality, since this may re-introduce the possibility of SQL injection."
- Mitigation 3："Run your code using the lowest privileges ...; follow the principle of least privilege when creating user accounts to a SQL database ... execute-only for stored procedures."
- Mitigation 6："Assume all input is malicious. Use an 'accept known good' input validation strategy"；"Note that proper output encoding, escaping, and quoting is the most effective solution for preventing SQL injection, although input validation may provide some defense-in-depth."（注意：此处 output encoding 是通用输出上下文原则，OWASP 对 SQL 构造明确反对手工转义，二者按各自语境引用，不可互相背书。）
- Mitigation 8："error messages revealing the structure of a SQL query can help attackers tailor successful attack strings."
- Mitigation 9：应用防火墙 Effectiveness=Moderate，"might not cover all possible input vectors ... attack techniques might be available to bypass".
- Detection："Automated static analysis might not be able to recognize when proper input validation is being performed, leading to false positives ... might not be able to detect the usage of custom API functions or third-party libraries that indirectly invoke SQL commands, leading to false negatives."
- 关系：ChildOf CWE-943/CWE-74；ParentOf CWE-564（Hibernate HQL/SQL Query String Containing External Input）；MemberOf OWASP Top10 A03:2021/A05:2025、CWE Top25 2019–2025；CAPEC-66/7/108/109/110/470。

## 判非
与 r896A CWE-78（shell）、r825A SSTI（模板）、r820A XXE（XML）、r808C 质量分配（可写字段）异 sink；与 r812A CORS、r900A XSS 异命题。WB 0 新建。
