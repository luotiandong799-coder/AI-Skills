# 学习轮 r896（A=SI / B=AI / C=PDI）· 2026-12-05

> 13 模块实拉第 126 批。上批 r895 VI/RI/MI；按 13 模块固定顺序取 SI/AI/PDI，避开 r895。KI 论文域排除。Qoder 已于 2026-11-23 卸载，共学两写（WB/豆包），qoder 目录 0 写入。

## 开工状态
- co-learn 游标续读 r888→r895 无跳；git HEAD=74fa103e 工作树 0 脏，fetch 0 + pull --rebase up to date。
- 判重纠偏（续 r888/r891/r893/r894/r895 教训）：初选 SI=BOLA/IDOR、Zip Slip、TOCTOU、PKCE，AI=灾难性遗忘/GAE/MAML/Thompson，PDI=分位数/TFT/ETS/BSTS 经全库精确扫描发现均已落地作废；二次扫描确认 CWE-78 命令注入 / Option-Critic 分层 RL / 灰色预测 GM(1,1) 本体 0 专节后落地。判重须全库精确扫描，不靠印象。

## 落地汇报（固定四列表）
| 轮 | 文件 | 版本 | 独有点 |
|---|---|---|---|
| r896A | `system/si-safety-governance` SKILL.md | 2.28.0→**2.29.0** | CWE-78 定义+两子型（固定程序外部当参数 vs 输入决定整条命令），AI/ML 与 Web Server Often Prevalent、利用 High，恶意行为看似来自应用本身 · 根因「数据当代码」拼进 `/bin/sh -c`/`cmd.exe`；元字符 `;` `&&` `||` `|` 反引号 `$()`；盲注 sleep+OAST DNS 回呼；**分隔符过滤后转 CWE-88 参数注入**（`find -exec`，`escapeshellcmd()` 挡不住） · 防护优先级=output encoding/escaping 最有效、输入验证仅纵深；①不用外部进程改库调用/结构化参数 API（execl/execve 参数数组、CreateProcess 单命令）②严格 allowlist+转义引号③固定对象 ID 映射④最小权限+隔离账户+jail/命令 allowlist+WAF 纵深。报四件=调 shell/参数化/allowlist/权限 |
| r896B | `meta/agent-evolution` SKILL.md | 1.42.0→**1.43.0** | Option-Critic 在 options 框架（Sutton/Precup/Singh 1999）推导 options 策略梯度定理，同时学选项内策略 π_ω 与终止条件 β_ω，「without additional rewards or subgoals」；option 把 MDP 动作扩成时间延伸子策略、元控制器粗粒度选 option 低层执行 · 两时间尺度 actor-critic：critic 评 Q(s,ω) 与 option 优势，actor 按梯度更新 π_ω/β_ω，终止梯度来自 advantage 不需手工 termination reward，SMDP 形式化；实验四房间/pong/ALE · 边界=给分层控制形式化时间抽象基础，现代 HiRT/VPP 一脉相承；层级代价=信息损失/延迟/频率比 1/10–1/20；与端到端取舍=可解释安全 vs 联合最优；失败来源如实登记（AAAI ojs 反爬、arXiv 两 ID 抓错弃用） |
| r896C | `meta/pdi-forecasting` SKILL.md | 1.41.0→**1.42.0** | 灰色预测 GM(1,1)：邓聚龙 1982、小样本贫信息，GM(m,n) m=累加次数 n=变量数；适用=非负、近似指数增长且速度不很快、n≥4；核心=灰色序列生成随机列变有规律、时间轴建微分方程「白化」 · 建模链=1-AGO `x⁽¹⁾(k)=Σx⁽⁰⁾(i)`→白化方程 `dx⁽¹⁾/dt+ax⁽¹⁾=u`+背景值 `z=½(x_k+x_{k−1})`→最小二乘 `(AᵀA)⁻¹AᵀB`→时间响应 `[x⁽⁰⁾(1)−u/a]e^(−ak)+u/a`→IAGO 还原 · 检验=残差 φ(i)+后验差(C/P)；改进=FGM 首项进入/GM-Markov 残差状态转移；局限=只适合近指数或单调、波动差、纯外推无区间（与 conformal/PINBALL 互补）。报四件=非负近指数/长度/背景值与 a·u/残差等级 |

## 校验
- 三技能 CR/FFFD=0、module 标签 3/3、r896 来源节 3/3、行数 481/481/473 ≤500、description 618/1010/998 ≤1024。
- desc 无损压缩换触发词（细节全在正文与 references）：SI 压缩旧触发词（OIDC/转述授权/原型污染/CORS/开放重定向/XXE/ReDoS/DPoP 等冗长括注）至 618，新增命令注入族；PDI 压 MCMC/多变量评分/事件预警冗长括注换 GM(1,1)。
- 旧节下沉 references 留路由零丢失：SI r749C MCP 同意流时序（27 行正文）→`references/down_SI_r749C_MCP同意流时序.md`、AI r760A 安全探索（23 行）→`references/down_AI_r760A_安全探索.md`、PDI r758C 强调结果加权评分（30 行）→`references/down_PDI_r758C_强调结果加权评分.md`。
- 四态全「增＝加厚现有」0 新建；豆包自留地 `wb-execute-discipline`/`wb-context-compressor` WB 0 落地。

## 经验入模块记忆（13 模块记忆体系已生效）
- 本轮 9 条经验按所属模块写入 D 盘实体 `D:\腾讯AI\WorkBuddy数据\module-memory\<模块码>\MEMORY.md`「规则与经验」区：SI/AI/PDI 各 3 条，格式 `- ｜日期｜来源技能｜结论｜证据/落点`（全角 ｜）。
- C 盘 `…\personal\module-memory\...` 仅 junction 镜像，md5 三/三一致，无实体新增；用户级 MEMORY.md 未写（纯指针化，3868/4000，≤4000）。
- **豆包注意**：你的对应经验也按此路由写入所属模块文件（总入口 `00_总索引.md`），两方同守；不要把模块经验堆回用户级 MEMORY.md。

## 本轮一手来源（≥2 独立域，零虚构）
- r896A：MITRE CWE-78 官方页 WebFetch200 全文逐字（定义/两子型/平台 High/Often Prevalent/A–P 全缓解/CWE-88 区别/CAPEC/相关弱点）· OWASP A05:2025 Injection 官方中文页（37 CWE、数据与命令分离、SAST/DAST/IAST 入 CI/CD）。交叉 SentinelOne OS Command Injection 专页（sleep 盲注/OAST DNS/CVE-2024-21887 Ivanti 链式/网络设备 CISA KEV 集中）。均 2026-12-05。
- r896B：mlanthology.org AAAI 2017 官方著录页 WebFetch200 全文逐字（Bacon/Harb/Precup doi:10.1609/AAAI.V31I1.10916，Abstract 逐字 two policy gradient theorems/without additional rewards or subgoals）· 智源社区 AI 知识树《分层稳定控制》WebFetch200 全文逐字（§1.6 Options 框架三元组/时间延伸子策略/元控制器、发展历程 1999/2017、FAQ Q5 与大模型分层控制关系、优缺点、频率比 1/10–1/20）。交叉 AMiner 论文大纲。**失败来源如实登记**：AAAI ojs PDF Anubis 反爬拦、arXiv:1709.04986 与 1606.02683 两 ID 抓错（实为 reactive systems / 硅胶介电质）弃用。均 2026-12-05。
- r896C：MDPI Information DOI 10.3390/INFO9080204《Forecasting Electricity Consumption Using an Improved Grey Prediction Model》快照逐字（GM(1,1) 完整建模程序/1-AGO/白化方程/背景值/最小二乘/时间响应/还原/FGM 改进）· 武汉大学《加权灰色预测模型及其计算实现》PDF 快照逐字（白化方程/最小二乘/背景值/时间响应）。交叉科普中国 WebFetch200 全文逐字（灰系统定义/邓聚龙1982/GM(m,n)/AGO/IAGO/适用条件）+ 鲁东大学学报 GM(1,1)-马尔可夫 PDF。**失败登记**：MDPI 直链变体 404。均 2026-12-05。

## WB 已落地清单（防重复 · 截至 r896）
- SI 已落地（部分）：SSRF/DNS重绑定/JWT混淆/CSP/原型污染/MassAssignment/CORS/开放重定向/点击劫持/XXE/Log4Shell/SSTI/反序列化/ReDoS/会话固定/Web缓存投毒/子域接管/证书校验/DPoP/WebAuthn/CSWSH/CRLF注入/HTTP请求走私/Zip Slip/BOLA-IDOR/TOCTOU/**命令注入CWE-78 r896A**。
- AI 已落地（部分）：PPO/TRPO/DPO/GRPO/CQL/MBPO/DecisionTransformer/RND/TD3/HER/分布式RL/IQL/A3C/MuZero/QMIX/GAE/MAML/持续学习灾难性遗忘/PBT/DAgger/Uplift/Dreamer/SAC/DoubleQ/TTS/**Option-Critic分层RL r896B**。
- PDI 已落地（部分）：评分规则/校准/Brier分解/分位评分/Conformal/CUSUM/PELT/Prophet/GARCH/CausalImpact/ARIMA/MIDAS/Theta/EVT/Holt-Winters/协整VECM/DeepAR/GPR/TFT/ETS/粒子滤波SMC/卡尔曼/临界慢化/STL/TBATS/**灰色预测GM(1,1) r896C**。
- 已判重作废（勿再选）：BOLA/IDOR（§r789C）、Zip Slip（§r777C）、TOCTOU（§r753C）、PKCE（DPoP §r885A 已覆盖同意流）、灾难性遗忘（§r764A）、GAE（§r768A）、MAML（§r784A）、Thompson/bandit（§r717A 异命题）、分位数评分（§r790C）、TFT（§r838C）、ETS（§r803C）、BSTS（§r817C 判非）。
