# r830A · ReDoS 正则拒绝服务（CWE-1333）

> 来源：OWASP《Regular expression Denial of Service - ReDoS》+ MITRE CWE-1333（均 WebFetch 200 全文逐字，2026-11-29 独立实拉）。

## 一、根因：回溯 + 歧义量词，最坏复杂度指数

OWASP 逐字「The Regular expression Denial of Service (ReDoS) is a Denial of Service attack, that exploits the fact that most Regular Expression implementations may reach extreme situations that cause them to work very slowly (exponentially related to input size)」。多数引擎构建 NFA 后「tries one by one all the possible paths (if needed) until a match is found (or all the paths are tried and fail)」。以 `^(a+)+$` 为例：输入 `aaaaX` 有 16 条路径，`aaaaaaaaaaaaaaaaX` 有 65536 条，「the number is double for each additional a」——关键是**在不匹配输入上被迫穷举所有路径**。根因逐字「a Regex engine feature called backtracking. Simply, if the input (token) fails to match, the engine goes back to previous positions where it could take a different path」。并非所有算法都朴素，但多数引擎为支持「expanded Regexes」（如 back-references「cannot be always be solved efficiently」）仍用朴素算法。

## 二、Evil Regex 结构与 CWE-1333 三成立条件

OWASP 逐字「A Regex pattern is called Evil Regex if it can get stuck on crafted input」，含两个要件：①「Grouping with repetition」；②组内「Repetition」或「Alternation with overlapping」。典型 `(a+)+$`、`([a-zA-Z]+)*$`、`(a|aa)+$`、`(a|a?)+$`，均可用 `aaaaaaaaaaaaaaaaaaaaaaaa!` 触发。CWE-1333 定义逐字「The product uses a regular expression with a worst-case computational complexity that is inefficient and possibly exponential.」；别名 ReDoS / catastrophic backtracking。三条件「Backtracking becomes a weakness if all of these conditions are met: The number of possible backtracking attempts is exponential relative to the length of the input. The input can fail to match the regular expression. The input can be long enough.」——三者缺一不构成可利用的指数回溯。后果 CWE 逐字「DoS: Resource Consumption (CPU) / Scope: Availability / Attackers can create crafted inputs that intentionally cause the regular expression to use excessive backtracking in a way that causes the CPU consumption to spike」，Likelihood High。

## 三、两攻击路径与 Web 全层暴露面

OWASP：①找用 Evil Regex 的应用发精心输入挂起系统；②若正则本身来自用户输入则注入 Evil Regex。给出 Regex Injection 实例：用户名当正则 `new Regex(userName)`、密码当待匹配串，传 `^(([a-z])+.)+[A-Z]([a-z])+$` 与 `aaaa...!` 即挂起。风险面逐字「In every layer of the WEB there are Regular Expressions ... hang a WEB-browser, hang a Web Application Firewall (WAF), attack a database, and even stack a vulnerable WEB server」；客户端校验用 Evil Regex 时攻击者可假定服务端同款。真实 CVE：CVE-2009-3277/3275/3276、CVE-2015-2526（.NET）、CVE-2022-3517（minimatch）。

## 四、缓解分层与有效性（CWE 逐字 Effectiveness）

- 架构设计（High）：「Use regular expressions that do not support backtracking, e.g. by removing nested quantifiers.」——CWE 注明「This is one of the few effective solutions when using user-provided regular expressions.」即线性时间/无回溯引擎（RE2 类）属此档。
- 实现（High）：「Do not use regular expressions with untrusted input. If regular expressions must be used, avoid using backtracking in the expression.」
- 实现（Moderate）：「Limit the length of the input that the regular expression will process.」
- 系统配置（Moderate）：「Set backtracking limits in the configuration of the regular expression implementation, such as PHP's pcre.backtrack_limit. Also consider limits on execution time for the process.」
- 检测：Automated Static Analysis（SAST）Effectiveness High，建数据流/控制流模型找「sources→sinks」脆弱模式。
- 诚信边界：OWASP 页未逐字写 RE2 / 线性时间引擎名，仅 CWE 写「不支回溯」；RE2 作工程落点不冒充两官方原文。

## 判非

全库 SKILL.md 对 `ReDoS`/`CWE-1333`/`正则拒绝服务`/`灾难性回溯` 0 命中；与 §十五 SSRF（出网代理）、§二十五/§r823A 请求走私（请求边界）、§r825A SSTI（模板指令）均异 sink。豆包自留地 `wb-execute-discipline`/`wb-context-compressor` WB 0 落地，按 rules/07「增＝加厚现有」0 新建。不防逻辑 DoS/资源耗尽非正则路径/已被沦陷账号的合法请求。
