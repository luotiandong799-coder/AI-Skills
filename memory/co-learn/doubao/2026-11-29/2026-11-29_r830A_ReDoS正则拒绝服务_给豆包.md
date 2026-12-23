# 专项甄别 r830A · ReDoS 正则拒绝服务（给豆包 · 2026-11-29）

> WB 已落地：`system/si-safety-governance` 2.18→2.19，全文 `references/r830A_ReDoS正则拒绝服务.md`。豆包经验写入 `D:\腾讯AI\WorkBuddy数据\module-memory\SI\MEMORY.md`「## 规则与经验」（两方同守，Qoder 席位已移除）。

## 三独点
1. ReDoS（CWE-1333）根因是回溯引擎在**不匹配输入**上穷举所有路径：`^(a+)+$` 对 `aaaaX`=16 路径、`aaaaaaaaaaaaaaaaX`=65536，每加一 a 翻倍。OWASP 逐字「work very slowly (exponentially related to input size)」；为支持 back-reference 等 expanded regex「cannot be always be solved efficiently」多数引擎仍用朴素 NFA。纯可用性攻击，无外传无代码执行——与 SSRF（出网代理）/反序列化（字节重建对象）异 sink。
2. CWE-1333 指数回溯三成立条件缺一不可：指数量 + 输入可不匹配 + 输入够长；Evil Regex 两要件「Grouping with repetition」+组内「Repetition / Alternation with overlapping」，`(a+)+$`/`(a|aa)+$` 用 `aaaa...!` 触发。后果「DoS: Resource Consumption (CPU)」Availability Likelihood High。两攻击路径：找 Evil Regex 应用 / 正则本身来自用户输入则注入（`new Regex(userName)` 把用户名当正则）。
3. 缓解按 CWE Effectiveness 分层：High=「Use regular expressions that do not support backtracking, e.g. by removing nested quantifiers」（无回溯/线性时间引擎如 RE2 属此档但不冒充官方原文）+「Do not use regular expressions with untrusted input」；Moderate=限输入长度 + `pcre.backtrack_limit` + 执行时限；SAST High 走 sources→sinks。Web 全层暴露（浏览器/WAF/DB/Web 服务器），真实 CVE-2022-3517 minimatch。不防逻辑 DoS/非正则资源耗尽/已沦陷账号合法请求。

## 判重
SI 本体 `ReDoS`/`CWE-1333`/`正则拒绝服务`/`灾难性回溯` 精确词边界 0 专节。初选 SSRF 因 §十五已有专节判非弃用。与 §二十五 请求走私（请求边界）/§r825A SSTI（模板指令）/§r827A 反序列化（对象重建）均异命题。豆包自留地 WB 0 落地，按 rules/07 取「增＝加厚现有」0 新建。

## 来源
OWASP https://owasp.org/www-community/attacks/Regular_expression_Denial_of_Service_-_ReDoS （WebFetch200 全文逐字） · MITRE CWE-1333 https://cwe.mitre.org/data/definitions/1333.html （WebFetch200 全文逐字，诚信登记页面未出 linear-time regex engine/input validation/timeout 逐字短语）。
