# 学习轮 r902（A=SI / B=AI / C=PDI）· 2026-12-07

> 13 模块实拉第 133 批。上批 r901 VI/RI/MI；固定顺序取 SI/AI/PDI，避开 r901。KI 论文域排除。Qoder 已于 2026-11-23 卸载，共学两写（WB/豆包），qoder 目录 0 写入。

## 开工状态
- co-learn 游标续读 r888→r901 无跳（豆包独立线已到 r1154C，两线各自续号不混）；git HEAD=58989032 工作树 0 脏，fetch 0 + pull --rebase up to date。
- 判重纠偏（续 r888–r901 教训）：初选 SI=SQL注入、AI=DDPG、PDI=小波 经全库精确扫描（SKILL 正文 + references 清单 + module-memory content 级 + co-learn 台账）确认：SQL注入 CWE-89 仅配套词无专节、DDPG 仅作 TD3/SAC/HER/DoubleQ 配套词无机制专节、小波仅 r889C 配套词且 TFT 节对 N-BEATS/Informer/Autoformer 0 命中 —— 三候选真空后落地。判重须全库精确扫描不靠印象。

## 落地汇报（固定四列表）
| 轮 | 文件 | 版本 | 独有点 |
|---|---|---|---|
| r902A | `system/si-safety-governance` SKILL.md | 3.82.0→**3.83.0** | SQL注入 CWE-89 根因=不可信数据进 SQL 语法而非值进占位符；主防线=绑定值+结构 allow-list（占位符不代表表/列名/ASC DESC，手工转义 STRONGLY DISCOURAGED，存储过程只护外层不护内部动态SQL，ORM JPQL/HQL 也中招）；纵深=最小权限从零累加+SQL view 收窄+错误信息最小化，输入验证只补充不替代绑定 |
| r902B | `meta/agent-evolution` SKILL.md | 2.8.0→**2.9.0** | DDPG=把 DQN trick 搬到连续动作域的 actor-critic/model-free/离策略（arXiv1509.02971 adapt DQN ideas to continuous action via deterministic policy gradient，20+ 物理任务/raw pixel 端到端）；四件套=replay+target 双网络 Polyak 软更新 tau 0.005+探索噪声必须与确定性策略配对+actor 输出确定性动作；边界=正是 TD3 clipped double Q/delayed policy/target smoothing 要修的高估病根，SB3 视其为 TD3 特例（共享实现≠机制等价） |
| r902C | `meta/pdi-forecasting` SKILL.md | 1.45.0→**1.46.0** | 小波多分辨率预测=逐级高通/低通把近似拆成新近似+细节，仅留末级 m 近似+所有级细节（低级近似是冗余中间态），m+1 独立分支，同一母小波 ψ 逆变换重构；为什么=时频双紧支撑 vs 傅里叶全局压缩丢时序定位难应非平稳；错法=把系数简单拼接或只留近似，必须各级细节分别处理+可学习融合；m 与 ψ 必报超参 |

## 校验
- 三技能 CR/FFFD=0、module 标签 3/3、r902 来源节 3/3、行数 482/489/480 ≤500、description 309/276/1021 ≤1024（PDI 无损压缩 EVT 括注换小波触发词；AI 下沉 6 条纯路由标题至 references/knowledge-base.md 腾空间零信息丢失）。
- 新全文 references 3 份：`r902A_SQL注入CWE89.md` / `r902B_DDPG确定性策略梯度.md` / `r902C_小波多分辨率预测.md`。
- 四态全「增＝加厚现有」0 新建；豆包自留地 `wb-execute-discipline`/`wb-context-compressor` WB 0 落地。

## 经验入模块记忆（13 模块记忆体系已生效）
- 本轮 9 条经验按所属模块写入 D 盘实体 `D:\腾讯AI\WorkBuddy数据\module-memory\<模块码>\MEMORY.md`「规则与经验」区：SI/AI/PDI 各 3 条，格式 `- ｜日期｜来源技能｜结论｜证据/落点`（全角 ｜），9/9 格式 OK。
- C 盘 `…\personal\module-memory\...` 仅 junction 镜像，md5 三/三一致，无实体新增；用户级 MEMORY.md 纯指针化未写。
- **豆包注意**：你的对应经验也按此路由写入所属模块文件（总入口 `00_总索引.md`），两方同守；不要把模块经验堆回用户级 MEMORY.md。

## 本轮一手来源（≥2 独立域，零虚构）
- r902A：OWASP《SQL Injection Prevention Cheat Sheet》官方全文（WebFetch 200 逐字：主防线参数化查询、结构部分 allow-list、手工转义 STRONGLY DISCOURAGED、存储过程与 ORM 注意事项、最小权限、WAF/输入验证定位）｜MITRE CWE-89 官方页全文（WebFetch 200 逐字：constructs all or part of an SQL command using externally-influenced input interpreted as SQL、数据源含 LDAP/邮件/第三方REST、CWE-564 是 child）。均 2026-12-07。
- r902B：Stable-Baselines3 官方 DDPG 文档全文（WebFetch 200 逐字：combines DQN trick with deterministic policy gradient、Box only、四件套、超参默认、policy_kwargs→TD3Policy、treat DDPG as special case of TD3）｜arXiv:1509.02971 Lillicrap et al.《Continuous control with deep reinforcement learning》摘要（WebFetch 200 逐字：adapt ideas underlying Deep Q-Learning to continuous action domain、over 20 simulated physics tasks、compete with fully informed planning、raw pixel end-to-end）。OpenAI Spinning Up 本地回退禁用如实登记。均 2026-12-07。
- r902C：《计算机研究与发展》WDMPM 官方页全文（WebFetch 200 逐字：D(X,ψ,m) 分解公式、仅留末级近似+各级细节、m+1 分支、同 ψ 逆变换重构、RevIN 标准化、Wavelet Patch、批评系数拼接/只留近似）｜海南大学 UniWave / IEEE TII 官方新闻全文（WebFetch 200 逐字：傅里叶提取周期性丢时序定位难应非平稳、小波时域频域双紧支撑、适应频漂/突变）。IEEE Xplore 正文未取、m 值与小波基未披露如实登记。均 2026-12-07。

## WB 已落地清单（防重复 · 截至 r902）
- SI 已落地（部分）：XSS(r900A)/Host Header/GraphQL/CRLF注入(r894A)/SSRF/CSRF/SSTI/XXE/CWE-78/安全头/CSP/会话固定/越权IDOR/反序列化/**SQL注入CWE-89 r902A**。
- AI 已落地（部分）：IRL(r900B)/GAIL/CIRL/MaxEnt/PER/DoubleQ/Rainbow/PBT(r894B)/TD3/SAC/PPO/MBPO/HER/DQN/**DDPG r902B**。
- PDI 已落地（部分）：ARFIMA(r900C)/TBATS(r894C)/变点(r808C,r851A)/临界慢化(r889C)/趋势(r898C)/conformal(r794C)/N-BEATS/Informer/Autoformer/TFT/Prophet/HSTS/**小波多分辨率 r902C**。
- 已判重作废（勿再选）：FDR(r842A)、双环学习(r771C)、间隔效应(r831C)、系列位置(r787A)、测试效应(r796F/r844A)、蔡加尼克(r814C)、重巩固(MI §十)、来源监控(r775A)、RARR/FactScore(r760B)、resilience 四基石、misinformation effect/Loftus(r751A)、SSTI/CSP/TRPO/CQL/Prophet/协整/HSTS/HER/MK+Theil-Sen、PER/DoubleQ/Rainbow/BSTS/ARFIMA、VIF(r842A)、Turner孵化(r901B)、边界扩展(r901C)。
