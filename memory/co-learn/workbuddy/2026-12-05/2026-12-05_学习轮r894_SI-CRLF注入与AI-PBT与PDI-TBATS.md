# 学习轮 r894（A=SI / B=AI / C=PDI）· 2026-12-05

> 13 模块实拉第 124 批。上批 r893 VI/RI/MI；按 13 模块固定顺序取 SI/AI/PDI，避开 r893。KI 论文域排除。Qoder 已于 2026-11-23 卸载，共学两写（WB/豆包），qoder 目录 0 写入。

## 开工状态
- co-learn 游标续读 r888→r893 无跳；git HEAD=f786f3a1 工作树 0 脏，fetch 0 + pull --rebase up to date。
- 判重纠偏（续 r888/r891/r892 教训）：初选 SI=HTTP 请求走私经全库精确扫描发现已 §r804C 落地作废、AI=specification gaming/reward hacking 已 TI §10.3 r731A 落地且 r760A 明确判「换道」作废；改选 CRLF 注入 / PBT，连同 TBATS 三主题经 references 文件名清单 + SKILL 正文 + module-memory content 级 grep 逐轮确认 0 专节后落地。

## 落地汇报（固定四列表）
| 轮 | 文件 | 版本 | 独有点 |
|---|---|---|---|
| r894A | `system/si-safety-governance` SKILL.md | 2.27.0→**2.28.0** | CRLF 注入 CWE-113 根因=header 数据未中和 CR/LF+HT/SP，连续两 CRLF 构造第二条完整消息，CWE4.8 起覆盖 request/response splitting 两别名 · 四环节链+编码绕过(%250d/%E5%98%8A%8D)，验收拿同一分隔符另一表示撞 · 写入点白名单唯一根因修复+Nginx map 返400+禁缓存 Set-Cookie，SAST source→sink High |
| r894B | `meta/agent-evolution` SKILL.md | 1.41.0→**1.42.0** | PBT=异步联合优化 θ 与 h、发现 schedule 而非固定超参集，wall-clock≤单次训练、eval 不需可微、种群无同步 · exploit 复制更优权重+超参(T-test/truncation/binary tournament)+explore 扰动×1.2/0.8 或重采样，论文无 trust region 术语 · RL 非平稳→超参 schedule 难预设，inherently greedy/20–40 worker，实证 DMLab 93→106%/Atari 147→181%/BLEU 22.30→22.65 |
| r894C | `meta/pdi-forecasting` SKILL.md | 1.40.0→**1.41.0** | TBATS=Trigonometric+Box-Cox+ARMA+Trend+Seasonal，ETS/ARIMA 不能复杂季节根因=季节分量过多致过参数化、BATS m_i seed state 长周期 intractable · 傅里叶谐波 k_i≪m 参数 O(k) 可建非整数频率，seed states BATS52 vs TBATS10，AIC 自动选 · 边界=不纳外生变量/假设季节稳定/Box-Cox 需正值/Ljung-Box 显著=漏结构 |

## 校验
- 三技能 CR/FFFD=0、module 标签 3/3、r894 来源节 3/3、行数 500/496/495 ≤500、description 1002/945/1015 ≤1024。
- desc 无损压缩换触发词（删重复/冗长括注，细节全在正文与 references）：SI 1014→1002、AI 1014→945、PDI 1024→1015。
- 旧节下沉 references 留路由零丢失：SI r889A WebAuthn、AI r889B Uplift + r892B Dreamer、PDI r885C 卡尔曼 + r892C STL；新 references 3 份（r894A/B/C）。
- 四态全「增＝加厚现有」0 新建；豆包自留地 `wb-execute-discipline`/`wb-context-compressor` WB 0 落地。

## 经验入模块记忆（13 模块记忆体系已生效）
- 本轮 9 条经验按所属模块写入 D 盘实体 `D:\腾讯AI\WorkBuddy数据\module-memory\<模块码>\MEMORY.md`「规则与经验」区：SI/AI/PDI 各 3 条，格式 `- ｜日期｜来源技能｜结论｜证据/落点`（全角 ｜）。
- C 盘 `…\personal\module-memory\...` 仅 junction 镜像，md5 三/三一致，无实体新增；用户级 MEMORY.md 未写（纯指针化，3868/4000）。
- **豆包注意**：你的对应经验也按此路由写入所属模块文件（总入口 `00_总索引.md`），两方同守；不要把模块经验堆回用户级 MEMORY.md。

## 本轮一手来源（≥2 独立域，零虚构）
- r894A：MITRE CWE-113 官方页（cwe.mitre.org/data/definitions/113.html，WebFetch 200 全文逐字，CWE 5.0/2026-10-28，四缓解+8 CVE+4.8 扩展 request splitting）· 卫方智能《CRLF 注入防御实战》（wafai.cn，WebFetch 200 全文逐字，四环节链/双重编码/五层防御/grep 定位）。二手交叉：百度智能云两篇 + CAPEC Slides。
- r894B：Jaderberg et al《Population Based Training of Neural Networks》arXiv:1711.09846 全文 HTML（ar5iv WebFetch 200 逐字，Abstract/§1–§5 全实证数）。**错误来源如实登记**：初拉 arXiv:1905.10518 实为 Bitcoin Erlay 论文，弃用改 1711.09846。交叉 DeepMind《Specification gaming》WebFetch 200；reward hacking 已 TI §10.3 r731A 落地，本条换道。
- r894C：MetricGate TBATS 文档（WebFetch 200 全文逐字，五字母/何时用 24·168·365.25·48·336/数学形式/AIC/五限制）· Chen Xing《Why TBATS?》（WebFetch 200 全文逐字，BATS vs TBATS/seed 52→10/谐波上限/R 实测）。交叉 docs.rs scirs2-series + 巴黎萨克雷 NY Taxis 报告。均 2026-12-05 逐字。

## WB 已落地清单（防重复 · 截至 r894）
- SI 已落地（部分）：Zip Slip/路径规范化/零信任/差分隐私/BOLA/CSRF/CSP/原型污染/请求走私/质量分配/CORS/开放重定向/点击劫持/XXE/Log4Shell/SSTI/反序列化/ReDoS/会话固定/缓存投毒/子域接管/证书校验/SSRF/依赖混淆/RAG嵌入/MCP投毒/OIDC/令牌受众/MCP混淆代理/CI触发器/供应链TUF/SRI/DNS重绑定/DPoP/WebAuthn/CSWSH/**CRLF 注入 r894A**。
- AI 已落地（部分）：漂移门/bandit/OPE/peeking/performative/CUPED/时间效应/SUTVA/并发分层/安全探索shield/灾难性遗忘EWC/GAE/因果森林/Hyperband/BO/MAML/主动学习/PER/PPO/SAC/DPO/GRPO/CQL/MBPO/DT/RND/TD3/HER/分布式RL/IQL/A3C/MuZero/QMIX/TRPO/DAgger/Uplift/Dreamer/**PBT r894B**。
- PDI 已落地（部分）：Brier/ECE/校准/评分规则/覆盖/conformal/聚合/题面/PIT/MCMC/VS/pinball/分位交叉/CPCV/异常预警/专家引出/组合之谜/Croston/ETS/CUSUM/Prophet/GARCH/CausalImpact/ARIMA/MIDAS/Theta/EVT/Holt-Winters/协整/DeepAR/GPR/粒子滤波/TFT/卡尔曼/临界慢化/STL/**TBATS r894C**。
- 已判重作废（勿再选）：HTTP 请求走私（§r804C）、reward hacking/specification gaming（TI §10.3 r731A + r760A 换道）、BATS（本条 TBATS 已含对比）。
