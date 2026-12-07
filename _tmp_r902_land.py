import re, io, os
BASE = r'D:/腾讯AI/skills'

def rd(rel):
    return io.open(os.path.join(BASE, rel), encoding='utf-8').read()

def wr(rel, s):
    io.open(os.path.join(BASE, rel), 'w', encoding='utf-8', newline='\n').write(s)

# ---------------- SI r902A ----------------
si = rd('system/si-safety-governance/SKILL.md')
si = si.replace('version: 3.82.0', 'version: 3.83.0', 1)
si = si.replace(
    'XSS 跨站脚本（三类型·上下文输出编码·CSP backup·框架默认边界）；',
    'XSS 跨站脚本（三类型·上下文输出编码·CSP backup·框架默认边界）；SQL注入/CWE-89（参数化查询·结构部分allow-list·手工转义强烈不推荐·最小权限与视图·ORM JPQL/HQL）；',
    1)
si_sec = r'''
## r902A · SQL 注入（CWE-89）：不可信数据进了 SQL 语法，不是"值"进了"位"（SI · 2026-12-07 实拉，2 独立域官方全文交叉，3 独点；全文见 `references/r902A_SQL注入CWE89.md`）
- **★根因与表面形状**：OWASP 逐字「A SQL injection attack occurs when untrusted data (usually strings) becomes part of a query's SQL syntax, modifying the logic of the SQL request」，恶意数据源不止 HTTP（LDAP/邮件/第三方 REST/数据库自身）。CWE-89 是 Base 级「constructs all or part of an SQL command using externally-influenced input ... does not neutralize or incorrectly neutralizes special elements ... interpreted as SQL instead of ordinary user data」，与 §r896A CWE-78（数据进 shell 命令串）、§r825A SSTI（数据进模板文本）、§r820A XXE（数据进 XML 实体）是同一"数据当代码"族的不同 sink。三类经典后果：逻辑绕过（`name' OR 'a'='a` 让 WHERE 恒真、返回全表）、堆叠查询（分号后 `DELETE FROM items`、尾部 `--` 注释掉余句）、OS 命令（`'; exec master..xp_cmdshell 'dir' --`）；cookie 也不可信（CWE 示例 `$_COOKIE["mid"]` 被客户端改）。
- **★主防线=绑定值 + 结构 allow-list，手工转义强烈不推荐**：OWASP「Resolution: define the SQL structure separately from its data values, then bind those values through the database API」；参数占位符只代表**数据值**，「Parameter markers represent data values, not table names, column names, or SQL keywords such as `ASC` and `DESC`」——表名/列名/排序方向必须映射到应用自有的固定 allow-list（switch 到 `roomTable`/`floorTable`，default 抛异常），不能拼接用户文本。"Concatenating untrusted values into the query before preparing it defeats this protection"。OWASP 把手工转义标为 **STRONGLY DISCOURAGED**：SQL 转义规则不直白、方言各异、MySQL `NO_BACKSLASH_ESCAPES` 会改行为；CWE 更直白「denylisting is riddled with loopholes」「Manually escaping characters in input to SQL queries can help, but it will not make your application secure」——CWE 的"output encoding 最有效"指**输出上下文**通用原则，不可拿来给 SQL 拼接背书。存储过程只保护**外层调用**（「Binding procedure arguments protects the call, not dynamic SQL constructed inside the procedure」），内部动态 SQL 仍要参数化（PostgreSQL `EXECUTE ... USING` + `format('%I', ...)` 引用标识符，但引用不授予表权限）。ORM 同样中招：JPQL/HQL 注入（CWE-564 是 CWE-89 的 child）。
- **★纵深是最小权限，且报表四件**：OWASP「DO NOT ASSIGN DBA OR ADMIN TYPE ACCESS TO YOUR APPLICATION ACCOUNTS」，按"从零累加所需权限"而非"从全权往回削"；用 SQL view 把读权限收窄到字段/连接（如目录只暴露品名与零售价、隐去供应商成本），视图查询仍须参数化；DBMS 的 OS 账户也别用 root/system（MySQL 在 Windows 默认 system）。CWE 要求错误信息最小化（泄漏查询结构等于给攻击者试错反馈）、应用防火墙只 Moderate 且不可当全覆盖。输入验证是补充不替代绑定（「Validation of a value does not make it safe to concatenate into SQL」）。报四件=值是否绑定而非拼接/动态标识符是否应用自有 allow-list/应用与 DBMS 账户是否最小权限/存储过程与 ORM 内部查询是否同样审。
- 判非：与 §r896A CWE-78（shell 命令 sink）、§r825A SSTI（模板 sink）、§r820A XXE（XML sink）、§r808C 质量分配（写字段面）分工——那些 sink 不同；与 §r812A CORS/§r900A XSS 异命题（那些管浏览器端）。豆包自留地 WB 0 落地，0 新建。
- 来源：OWASP Cheat Sheet Series《SQL Injection Prevention Cheat Sheet》官方全文 WebFetch 200 逐字（Introduction/Basic/HQL/Stored Procedures/Primary Defenses/Allow-List/Manually escaping/Hardening/Testing）+ MITRE CWE-89 官方页 WebFetch 200 全文逐字（Base 定义/6 demonstrative examples/10 mitigations/detection methods），2026-12-07。
'''
si = si.rstrip('\n') + '\n' + si_sec
wr('system/si-safety-governance/SKILL.md', si)
wr('system/si-safety-governance/references/r902A_SQL注入CWE89.md', r'''# r902A · SQL 注入 CWE-89 一手全文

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
''')

# ---------------- AI r902B ----------------
ai = rd('meta/agent-evolution/SKILL.md')
ai = ai.replace('version: 2.8.0', 'version: 2.9.0', 1)
ai = ai.replace(
    'IRL 逆强化学习（从演示反推奖励·奖励歧义消歧·MaxEnt/GAIL/CIRL·奖励可迁移边界）；',
    'IRL 逆强化学习（从演示反推奖励·奖励歧义消歧·MaxEnt/GAIL/CIRL·奖励可迁移边界）；DDPG（连续动作确定性策略梯度·DQN trick+DPG·replay+target软更新tau·探索噪声·SB3视作TD3特例）；',
    1)
# 下沉 6 条纯路由行腾空间（原文早已在 references/knowledge-base.md，零信息丢失）
sink = re.compile(r'^## r902[4-9] 下沉条目（原文已下沉 references/knowledge-base\.md §r902[4-9]）\n\n', re.M)
n_sink = len(sink.findall(ai))
ai = sink.sub('', ai)
ai_sec = r'''
## r902B · DDPG 确定性策略梯度：把 DQN 的经验回放搬到连续动作域（AI · 2026-12-07 实拉，2 独立域一手交叉，3 独点；全文见 `references/r902B_DDPG确定性策略梯度.md`）
- **★定位=连续动作域的 actor-critic / model-free / 离策略**：arXiv:1509.02971 Lillicrap et al. 摘要逐字「We adapt the ideas underlying the success of Deep Q-Learning to the continuous action domain. We present an actor-critic, model-free algorithm based on the deterministic policy gradient that can operate over continuous action spaces.」；「robustly solves more than 20 simulated physics tasks, including classic problems such as cartpole swing-up, dexterous manipulation, legged locomotion and car driving」且「competitive with those found by a planning algorithm with full access to the dynamics of its derivatives」、可从 raw pixel 端到端学。SB3 官方逐字「combines the trick for DQN with the deterministic policy gradient, to obtain an algorithm for continuous actions」；动作空间表只有 Box ✅、Discrete/MultiDiscrete/MultiBinary/Dict ❌——与 §r863B DQN（离散价值）正交。DPG 定理出处 Silver et al. PMLR v32（2014）。
- **★四件套与其默认参数**：①经验回放「Collect experiences and store them into a ReplayBuffer」（off-policy 才能复用）；②target 双网络 Polyak 软更新——SB3 逐字 tau 是「the soft update coefficient ("Polyak update", between 0 and 1)」默认 0.005；③探索噪声必须与确定性策略配对「action_noise ... Required for deterministic policy (e.g., TD3). This can help for hard exploration problem.」，SB3 提供 NormalActionNoise 与 OrnsteinUhlenbeckActionNoise；④actor 输出确定性动作（非随机策略采样）。SB3 构造函数默认：learning_rate=0.001 / buffer_size=1e6 / learning_starts=100 / batch_size=256 / tau=0.005 / gamma=0.99 / train_freq=1 / gradient_steps=1 / n_steps=1 / action_noise=None / policy_kwargs→TD3Policy（net_arch、activation_fn=ReLU、n_critics=2）。SB3 明确「we treat DDPG as a special case of its successor TD3」「they share the same policies and same implementation」——实现层同一不等于机制等价。
- **★边界=它正是 TD3 三件套要修的对象**：§r825B TD3 逐字「TD3 is a direct successor of DDPG and improves it using three major tricks: clipped double Q-Learning, delayed policy update and target policy smoothing」——DDPG 的函数逼近误差 + Q 高估 + 自举误差累积是TD3 的动机，报「用了 DDPG」若不交代是否已上这三件套等于漏报风险。与 §r801C SAC（最大熵+squashed Gaussian+twin Q）、§r797C PPO（on-policy+clip）、§r817B MBPO（模型短分支）、§r898B HER（必须配离策略 DQN/DDPG/SAC/TD3）分工——那些改目标/采样/数据标签，DDPG 是连续确定性基线本身。报四件=连续动作/replay+target tau/探索噪声类型/是否已叠加 TD3 修正。
- 判非：DDPG 在库内此前仅作 TD3/SAC/HER/DoubleQ 的配套词出现（§r825B/§r801C/§r898B/§r863B），无机制专节；本条补底座，与那些不并存。豆包自留地 WB 0 落地。
- 来源：Stable-Baselines3 官方 DDPG 文档 WebFetch 200 全文逐字（构造签名/全部参数默认/动作空间表/action_noise/TD3Policy/net_arch/replay/target 更新）+ arXiv:1509.02971《Continuous control with deep reinforcement learning》(Lillicrap et al., 2015/2019 v6) 摘要 WebFetch 200 逐字，2026-12-07；OpenAI Spinning Up DDPG 页 WebFetch 本地回退禁用如实登记（其 DPG 引文经 SB3 官方 References 转录）。
'''
ai = ai.rstrip('\n') + '\n' + ai_sec
wr('meta/agent-evolution/SKILL.md', ai)
wr('meta/agent-evolution/references/r902B_DDPG确定性策略梯度.md', r'''# r902B · DDPG 确定性策略梯度一手全文

## 来源与诚信（≥2 独立域一手，2026-12-07）
- Stable-Baselines3 官方 DDPG 文档：https://stable-baselines3.readthedocs.io/en/master/modules/ddpg.html （WebFetch 200 全文逐字）
- arXiv:1509.02971《Continuous control with deep reinforcement learning》Lillicrap/Hunt/Pritzel/Heess/Erez/Tassa/Silver/Wierstra，2015-09-09 提交 / 2019-07-05 v6：https://arxiv.org/abs/1509.02971 （WebFetch 200 摘要逐字）
- 未取：OpenAI Spinning Up DDPG 页 WebFetch 本地回退禁用如实登记；其 DPG 论文链接（Silver et al. PMLR v32, https://proceedings.mlr.press/v32/silver14.pdf）经 SB3 References 转录，非本轮一手。

## SB3 逐字
- "Deep Deterministic Policy Gradient (DDPG) combines the trick for DQN with the deterministic policy gradient, to obtain an algorithm for continuous actions."
- "Note: we treat DDPG as a special case of its successor TD3."；"As DDPG can be seen as a special case of its successor TD3, they share the same policies and same implementation."
- 动作空间表：Discrete ❌ / Box ✅ / MultiDiscrete ❌ / MultiBinary ❌ / Dict ❌（Action）；Observation 全 ✅。
- Replay："Collect experiences and store them into a ReplayBuffer."；"Sample the replay buffer and do the updates (gradient descent and update target networks)"；`load_replay_buffer` / `save_replay_buffer` from pickle；`optimize_memory_usage` "Enable a memory efficient variant of the replay buffer at a cost of more complexity."
- tau："the soft update coefficient ("Polyak update", between 0 and 1)"，默认 0.005。
- action_noise："the action noise type (None by default), this can help for hard exploration problem"；"Action noise that will be used for exploration Required for deterministic policy (e.g., TD3). This can also be used in addition to the stochastic policy for SAC."；示例 `NormalActionNoise(mean=np.zeros(n_actions), sigma=0.1*np.ones(n_actions))`、`OrnsteinUhlenbeckActionNoise`；"Gaussian means that the unstructured Gaussian noise is used for exploration, gSDE (generalized State-Dependent Exploration) is used otherwise."
- 完整签名："class stable_baselines3.ddpg.DDPG(policy, env, learning_rate=0.001, buffer_size=1000000, learning_starts=100, batch_size=256, tau=0.005, gamma=0.99, train_freq=1, gradient_steps=1, action_noise=None, replay_buffer_class=None, replay_buffer_kwargs=None, optimize_memory_usage=False, n_steps=1, tensorboard_log=None, policy_kwargs=None, verbose=0, seed=None, device='auto', _init_setup_model=True)"
- "learning_rate for adam optimizer, the same learning rate will be used for all networks (Q-Values, Actor and Value function)"；"buffer_size – size of the replay buffer"；"learning_starts – how many steps of the model to collect transitions for before learning starts"；"batch_size – Minibatch size for each gradient update"；"gamma – the discount factor"；"train_freq – Update the model every train_freq steps ... (5, "step") or (2, "episode")"；"gradient_steps – How many gradient steps to do after each rollout ... Set to -1 means to do as many gradient steps as steps done in the environment during the rollout."；"n_step > 1, uses n-step return (with the NStepReplayBuffer) when updating the Q-value network. Note: it is only used when replay_buffer_class is None, and is not supported for Dict observation spaces yet."
- TD3Policy（DDPG 的 policy_kwargs 指向它）："class stable_baselines3.td3.policies.TD3Policy(observation_space, action_space, lr_schedule, net_arch=None, activation_fn=ReLU, features_extractor_class=FlattenExtractor, features_extractor_kwargs=None, normalize_images=True, optimizer_class=Adam, optimizer_kwargs=None, n_critics=2, share_features_extractor=False)"；"net_arch – The specification of the policy and value networks."；"share_features_extractor – Whether to share or not the features extractor between the actor and the critic (this saves computation time)"；"stable_baselines3.ddpg.MlpPolicy – alias of TD3Policy"。
- References 转录（非一手）：Deterministic Policy Gradient https://proceedings.mlr.press/v32/silver14.pdf；DDPG Paper arXiv:1509.02971；OpenAI Spinning Guide for DDPG。

## arXiv:1509.02971 摘要逐字
- "We adapt the ideas underlying the success of Deep Q-Learning to the continuous action domain. We present an actor-critic, model-free algorithm based on the deterministic policy gradient that can operate over continuous action spaces."
- "Using the same learning algorithm, network architecture and hyper-parameters, our algorithm robustly solves more than 20 simulated physics tasks, including classic problems such as cartpole swing-up, dexterous manipulation, legged locomotion and car driving."
- "Our algorithm is able to find policies whose performance is competitive with those found by a planning algorithm with full access to the dynamics of the domain and its derivatives."
- "We further demonstrate that for many of the tasks the algorithm can learn policies end-to-end: directly from raw pixel inputs."

## 判非与分工
- r825B TD3（SB3 逐字）"TD3 is a direct successor of DDPG and improves it using three major tricks: clipped double Q-Learning, delayed policy update and target policy smoothing"——DDPG 是高估病根所在，TD3 是修复，两者不可混措辞。
- 与 r801C SAC（最大熵/squashed Gaussian）、r797C PPO（on-policy/clip）、r817B MBPO（模型短分支）、r898B HER（离策略回放重标目标）、r863B DQN（离散价值）分工。DDPG 此前在库内仅作配套词，无机制专节，本条补底座。WB 0 新建。
''')

# ---------------- PDI r902C ----------------
pdi = rd('meta/pdi-forecasting/SKILL.md')
pdi = pdi.replace('version: 1.45.0', 'version: 1.46.0', 1)
pdi = pdi.replace(
    'ARFIMA长记忆（分数差分d·|d|<0.5·ACF缓慢拖尾·H=d+0.5·区别整数差分短记忆）；',
    'ARFIMA长记忆（分数差分d·|d|<0.5·ACF缓慢拖尾·区别整数差分短记忆）；小波多分辨率预测（cA/cD逐级分解·只留末级近似+全级细节·m+1分支·逆变换重构·时频紧支撑定位突变）；',
    1)
pdi_sec = r'''
## r902C · 小波多分辨率分析预测：把序列拆成近似与细节，各级独立预测再重构（PDI · 2026-12-07 实拉，2 独立域一手交叉，3 独点；全文见 `references/r902C_小波多分辨率预测.md`）
- **★分解机制=逐级高通/低通，末级近似 + 全级细节**：《计算机研究与发展》WDMPM 逐字「每级分解都将上一级得到的近似系数进一步分解为新的近似系数与细节系数，以实现对时序数据更深层次的表征分析」，D(Xᵀ,ψ,m)={X^(m)_A, X^(m)_D, X^(m−1)_D, …, X^(1)_D}；关键取舍「仅保留最终级 m 的近似系数序列，所有级别的细节系数序列均被保留用于后续建模」——低级近似是高级近似的冗余中间态。每条系数序列走**独立分支**，「共有 m 个细节系数序列和 1 个近似系数序列，共构建 m+1 个多元系数序列分支」；重构「采用与分解阶段相同的母小波基函数 ψ，通过逆离散小波变换将上述多尺度预测系数融合，生成统一长度的重构序列」，末了实例反归一化恢复原尺度，形成分解→预测→重构闭环。
- **★为什么要分解=时频紧支撑 vs 傅里叶全局压缩**：海南大学 UniWave（IEEE TII）官方逐字「传统的频域分析方法（如傅里叶变换）虽能提取周期性信息，却会丢失关键的时序定位信息，难以适应非平稳的工业动态」「小波变换在时域和频域均具有紧支撑特性，能够在保留频率信息的同时精确定位时序位置，从而有效适应工业流数据中频漂、突变等非平稳行为」；WDMPM 中文侧「将趋势与细节显式解耦，从而克服了 CNN 建模尺度固定以及 Transformer 类方法对多尺度结构隐式学习的局限」「解决了频域方法因全局压缩导致局部细节分辨率下降的问题」。分解前做逐样本可逆实例归一化（UniWave 的 RevIN）缓解分布偏移，各尺度分量滑窗切 Patch 聚焦短时波动/骤升等局部事件（Wavelet Patch），避免局部信息在全局聚合中被稀释。
- **★边界与常见错法**：WDMPM 贡献逐字批评「现有基于小波变换时序预测方法将小波系数简单拼接或仅保留近似分量的做法」——只留近似或拼接各系数丢掉尺度解耦意义，必须完整保留各级细节并分别处理、用可学习融合强调最有信息量的时频尺度。分解级数 m 与母小波 ψ 是必报超参（WDMPM 原文仅以符号给出、未在参数设置节披露具体取值，如实登记；WT 滤波器设计取决于所选小波基）。报四件=分解级数 m 与小波基 ψ/近似与细节的保留策略/各分支模型与融合方式/是否用同一 ψ 逆变换重构并反归一化。不防什么=不给有限样本覆盖保证（§r794C conformal）、不替趋势（§r898C）、变点（§r808C/§r851A）与临界慢化（§r889C）判定、频域全局压缩仍损局部。
- 判非：TFT 节（r838C）判重逐字对 `N-BEATS`/`Informer`/`Autoformer` 0 命中，小波此前仅在 r889C 作去趋势配套词出现、PDI 本体无专节；与 §r892C STL（加法分解工具、非预测）、§r894C TBATS（傅里叶谐波季节）、§r838C TFT（隐式学多尺度）、§r820C ARIMA（同频自相关）分工。豆包自留地 WB 0 落地。
- 来源：《计算机研究与发展》《基于小波分解与多尺度分块混合的多元时序预测》（WDMPM，crad.ict.ac.cn 官方页）WebFetch 200 全文逐字（§2.3 小波分解/§2.5 小波重构/摘要/引言/贡献/参数设置）+ 海南大学计算机学院官方新闻《UniWave: A Multi-Scale Wavelet Model for Long-Term Time Series Forecasting》(IEEE TII) WebFetch 200 全文逐字（多尺度分解/时频紧支撑/RevIN/Wavelet Patch/TME/七数据集实证），2026-12-07；IEEE Xplore 原文直链未取如实登记。
'''
pdi = pdi.rstrip('\n') + '\n' + pdi_sec
wr('meta/pdi-forecasting/SKILL.md', pdi)
wr('meta/pdi-forecasting/references/r902C_小波多分辨率预测.md', r'''# r902C · 小波多分辨率分析预测一手全文

## 来源与诚信（≥2 独立域一手，2026-12-07）
- 《计算机研究与发展》《基于小波分解与多尺度分块混合的多元时序预测》（WDMPM，作者：中科院计算所等）：https://crad.ict.ac.cn/article/cstr/32373.14.issn1000-1239.202660061 （WebFetch 200 全文逐字）
- 海南大学计算机科学与技术学院官方新闻《我院邱钊教授团队在工业信息学顶级期刊 IEEE TII 发表长时程时间序列预测研究成果》（UniWave）：https://cs.hainanu.edu.cn/info/1077/13270.htm （WebFetch 200 全文逐字，2026-09-03 发布）
- 未取：IEEE Xplore 原文 https://ieeexplore.ieee.org/document/11649527/ 正文未取，如实登记；量化数字按校方新闻稿口径引用，不普适化。

## WDMPM 逐字（中文）
- 摘要："To tackle this limitation, we propose a wavelet decomposition and multi-scale patch mixing (WDMPM) model for multivariate time-series forecasting. The method first explicitly decomposes each input sequence into multi-resolution components via the discrete wavelet transform, separating low-frequency trends from high-frequency details."
- §2.3 小波分解："提出的WDMPM采用离散小波变换进行多分辨率分解，通过逐级迭代采用高通与低通滤波器组提取不同尺度的小波系数，其滤波器设计取决于选取的小波基函数。每级分解都将上一级得到的近似系数进一步分解为新的近似系数与细节系数，以实现对时序数据更深层次的表征分析。"
- 分解式："D(Xᵀ,ψ,m)={X^(m)_A, X^(m)_D, X^(m−1)_D, …, X^(1)_D}，(1)"；"X^(i)_A∈R^(C×Lᵢ) 和 X^(i)_D∈R^(C×Lᵢ) 分别表示第 i 级的近似系数序列和细节系数序列，Lᵢ 为该级的小波系数数量。"
- 保留策略："为减少信息冗余并突出多尺度特性，仅保留最终级m的近似系数序列，所有级别的细节系数序列均被保留用于后续建模。"
- 分支："每个小波系数序列由独立的分辨率分支进行处理，每个分支包括深度可分离卷积、多尺度分块嵌入模块、2层Mixer模块以及预测模块。由于共有m个细节系数序列和1个近似系数序列，共构建m+1个多元系数序列分支。"
- §2.5 小波重构："重构模块是小波分解的逆过程，可以将经过各独立分支处理并预测得到的多分辨率系数序列重新合成为完整的未来时间序列。该模块为 Y=R_ψ(Y^(m)_A, Y^(m)_D, Y^(m−1)_D …, Y^(1)_D)，(18)"；"重构操作R_ψ(⋅)采用与分解阶段相同的母小波基函数ψ，通过逆离散小波变换将上述多尺度预测系数融合，生成统一长度的重构序列Y∈R^(C×T)。"；"最后对Y进行实例反归一化和置换维度操作，以恢复数据原有尺度与分布。"
- 贡献1："区别于现有基于小波变换时序预测方法将小波系数简单拼接或仅保留近似分量的做法，WDMPM完整保留并分别处理各层细节系数与近似系数，并通过可学习的多尺度注意力融合模块，使模型能够自适应地强调对预测任务最有信息量的时频尺度，避免了固定尺度组合带来的表示冗余或关键模式丢失。"
- 时频局部化："近年来一些研究者开始探索如何更好地将小波变换引入时序预测，利用其良好的时频局部化特性和多分辨率分解能力来显式处理时间序列中的多尺度结构。"
- 频域对比："本文提出的WDMPM不依赖频域变换，通过离散小波变换在时域内直接生成多分辨率子序列，将趋势与细节显式解耦，从而克服了CNN建模尺度固定以及Transformer类方法对多尺度结构隐式学习的局限……这一设计不仅避开了Transformer自注意力的2次复杂度，也解决了频域方法因全局压缩导致局部细节分辨率下降的问题，在保持线性复杂度的同时，实现了对局部波动与长期趋势更精细的时域协同建模。"
- 参数设置（如实登记缺项）："实验使用PyTorch库实现……采用Adam优化器进行训练，初始学习率为0.001。输入长度固定为96，预测步长为96，192，336，720，批大小设为128，引入Dropout与早停策略……"——**未给出分解级数 m 的具体数值、未指明小波基名称**；全文也**未出现 RevIN 术语**，仅作"归一化/实例反归一化"描述。

## UniWave 逐字（中文，IEEE TII）
- 总述："该论文提出了一种基于多尺度离散小波分解的长时程时间序列预测模型 UniWave，通过联合时频域分析与多尺度特征建模，有效解决了工业数据中普遍存在的非平稳性与多尺度波动难题。"
- "传统的频域分析方法（如傅里叶变换）虽能提取周期性信息，却会丢失关键的时序定位信息，难以适应非平稳的工业动态。"
- "UniWave引入多尺度离散小波分解（Multi-Scale Wavelet Decomposition）模块，对原始序列进行层次化的时频联合分解。通过递归分解，将信号逐层拆解为低频近似系数与高频细节系数，分别捕捉长期趋势与短期波动，实现了从长期趋势到短期波动的多粒度动态模式建模。"
- "与傅里叶变换不同，小波变换在时域和频域均具有紧支撑特性，能够在保留频率信息的同时精确定位时序位置，从而有效适应工业流数据中频漂、突变等非平稳行为。此外，UniWave在分解前引入可逆实例归一化（RevIN），通过逐样本的标准化处理缓解数据分布偏移对模型训练的影响。"
- Wavelet Patch："该模块对各小波尺度分量采用滑动窗口进行固定长度分块，将变长的多尺度子序列映射为结构统一的Patch令牌。这一设计使得模型能够聚焦于设备运行中的短时波动、生产温度骤升等局部事件，避免此类关键信息在全局聚合中被稀释。"
- TME："主分支通过时序池化与一维卷积提取局部上下文特征；调制分支生成动态权重向量，实现沿时序维度的自适应特征调制；残差分支保留原始Patch信息以维持梯度稳定性与长程趋势建模。"
- 实证（校方稿口径，不普适化）：七数据集 ETTh1/ETTh2/ETTm1/ETTm2/Weather/Electricity/Traffic；ETTm1/ETTm2 对 TimeXer MSE 降 6.5%/9.7%；对 WaveForM 在 Electricity/Traffic/Weather MSE 降 13.4%/32%/12.6%；1.28M 参数/1.56G FLOPs 优于 TimesNet 36.78M、Autoformer 10.54M；10% 缺失+5% 异常值污染下性能退化 <9%。

## 判非与分工
PDI 此前仅 r889C 把小波当作去趋势配套词，本体无专节；TFT r838C 判重对 N-BEATS/Informer/Autoformer 0 命中。与 r892C STL（分解非预测）、r894C TBATS（傅里叶谐波季节）、r838C TFT（隐式多尺度）、r820C ARIMA（同频自相关）分工。不给有限样本覆盖（r794C），不替趋势/变点/临界慢化判定。WB 0 新建。
''')

print('SI lines', si.count('\n'), 'AI lines', ai.count('\n'), 'PDI lines', pdi.count('\n'), 'AI sunk', n_sink)
for f in ['system/si-safety-governance','meta/agent-evolution','meta/pdi-forecasting']:
    s=rd(f+'/SKILL.md')
    print(f, re.search(r'^version:\s*(\S+)',s,re.M).group(1), 'desc', len(re.search(r'^description:\s*(.+)$',s,re.M).group(1)), 'FFFD', s.count('\ufffd'))
