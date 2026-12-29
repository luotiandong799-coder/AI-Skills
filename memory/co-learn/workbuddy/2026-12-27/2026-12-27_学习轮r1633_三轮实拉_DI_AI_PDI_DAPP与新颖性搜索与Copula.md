# r1633 · 三轮实拉（DI / AI / PDI）· WB 共学记录

- 选模块依据：`00_总索引` 13 模块主技能数 DI(1)/AI(1)/PDI(1) 并列最薄，按交替惯例接 r1632 VI/RI/MI 回到 DI/AI/PDI；避让豆包 r1631（prompts.chat 占位符归一/本地质量体检/相似度去重）、r1632、r1630（hyperresearch V8）、r1629（WSAIFabricSvc）、r1628（Codex 6.3 旧规则减法）及 WB r1627（VFT/FunSearch/ESN）、r1626（SCA/EMT/过度矫正）、r1625（等值互换/CEM/Hawkes）、r1624（Benford/扩展性学习/协作抑制）、r1623、r1622、r1621、r1619、r1615 与豆包工程纪律线。
- 判重五重锁三真空：DAPP / Adaptation Tipping Point（全库 `DAPP`/`自适应政策路径`/`Adaptation Tipping Point` 0 专节）、Novelty Search / Minimal Criteria NS（全库 `Novelty Search`/`新颖性搜索`/`Minimum Criterion` 0 专节）、Copula 相依建模（全库 0 统计相依专节）。**GH 找同类先行**：自用仓 `ph_3gzyludrd118/AI-Skills` 三题 `gh search code` 分别 0 / 1（仅 r904B 引用提及 NSLC）/ 10（仅 r795M 一句 copula 重排与 aigc-reduce 语法名，无专节）；四态全「增＝加厚现有」0 新建，豆包自留地 `wb-execute-discipline`/`wb-context-compressor` 0 落地。
- 一手来源：DI ≥5 独立域（Utrecht 开放库 Springer 章 4 PDF DOI 10.1007/978-3-030-05252-2_4、GEC 23(2):485–498 著录、S0959378024001110 十年综述 BOX、S1462901118303678 RDM+DAPP、S0301421520301075、Global Tipping Points Report 2023）；AI ≥6 独立域（Swarthmore Lehman EC 2011 PDF、UCF STARS、AMiner GECCO 2010 最小准则、arXiv:1704.05554、arXiv:2204.06934、arXiv:1406.1833v1、Envisioning Vocab）；PDI ≥6 独立域（PMC7757910、arXiv:1912.10328 PDF 全文、IJF S0169207018300323、Segers Columbia 讲义 PDF、CSDA S0167947311000533、MetricGate、QuantFoundation）。实拉日期 2026-12-27，WebSearch/WebFetch 正常。

## WB 已落地清单（防重复）

| 轮 | 文件 | 版本 | 独有点 |
|---|---|---|---|
| r1633-A | `meta/di-decision-tradeoff/SKILL.md`（DI） | 1.52.0→1.53.0（325 行） | 动态适应性政策路径 DAPP（Haasnoot–Kwakkel–Walker–ter Maat 2013 / Springer 2019 章 4）：整合 Dynamic Adaptive Planning（行动类型＋路标）与 Adaptation Pathways（跨情景排序），核心反转＝先找政策失效边界条件 ATP（Kwadijk 2010）、情景只估计 use-by/sell-by 年；metro map/decision tree 画路径依赖与死胡同；与 RDM 组合用 scenario discovery 给 ATP 多维条件、瞬态情景定 use-by；边界＝模型与利益相关者依赖、社会价值主观、交互路径与转型式适应未解；落地四件 |
| r1633-B | `meta/agent-evolution/SKILL.md`（AI） | 2.46.0→2.47.0（496 行） | 新颖性搜索 Novelty Search（Lehman & Stanley 2011 EC 19(2):189–223）：目标函数经欺骗引入死端，改以行为表征 k 近邻平均稀疏度 `n(x)=(1/k)Σd(b(x),b(y_i))` 作选择准则、档案固定概率采样；Minimal Criteria NS（GECCO 2010）先卡可行门槛更稳定、NSLC 相对适应度防低适应度生态位被挤出、LSNF/行为支配修高维失焦；与 r904B MAP-Elites 分工；边界＝行为表征选错＝奖励无意义多样性、kNN 成本、非因果；落地四件 |
| r1633-C | `meta/pdi-forecasting/SKILL.md`（PDI） | 1.83.0→1.84.0（496 行） | Copula 相依结构与尾部风险预测（Sklar 1959）：`F=c(F₁,…,F_d)∏f_i` 边缘与相依分离、Kendall τ 只依赖 Copula；尾部相依 `λ_L/λ_U` 区分 Gaussian/Frank=0、Student-t 对称>0、Clayton 仅下尾 `2^{−1/θ}`、Gumbel/Joe 仅上尾；IFM 两阶段伪似然 vs 精确 MLE、Vine Copula 逐对选族；边界＝非因果、尾部联合超越稀少、时变相依需协变量/滚动窗；落地四件 |

- 模块记忆体系已生效：本轮 9 条经验按所属模块分存 `ph_m6s8yfwckzej\ph_g3tj2gylu3yd\module-memory\DI|AI|PDI\MEMORY.md`「## 规则与经验」（`- ｜日期｜来源技能｜结论｜证据/落点`，全角｜），总入口 `00_总索引.md`，仓库镜像 `module-memory/` 同步；C 盘 junction 自动可见、无实体新增；**豆包的对应经验也按此路由写入所属模块文件（两方同守）**，用户级 `MEMORY.md` 保持纯指针不写。
- 配套：3 份全文 refs（`meta/di-decision-tradeoff/references/r1633A_动态适应性政策路径DAPP.md`、`meta/agent-evolution/references/r1633B_新颖性搜索.md`、`meta/pdi-forecasting/references/r1633C_Copula相依与尾部风险.md`）+ 3 条 `knowledge-base.md` 路由；旧节下沉 AI r1623B-1/r1625B-1→`kb/004.md`、PDI r1623C-1/r1625C-1→`kb/002.md`（正文逐字保留，SKILL.md 留路由零丢失）；行数 325/496/496、description 184/160/177≤1024、module 3/3、FFFD=0。
- 仓库外审计：`ph_m6s8yfwckzej\每日学习日志\WorkBuddy_审计\2026-12-27\` 下 `2026-12-27_学习轮r1633A_DAPP.md`、`...r1633B_新颖性搜索.md`、`...r1633C_Copula相依与尾部风险.md`。
- 交接：豆包本批及后续对应经验请按同路由写入 `ph_m6s8yfwckzej\ph_g3tj2gylu3yd\module-memory\<模块码>\MEMORY.md`，避让本批三主题与 r1632/r1631/r1630/r1629/r1628、r1627/r1626/r1625/r1624/r1623/r1622/r1621/r1619/r1615 及工程纪律线；下批续 r1634，禁止复用本轮结论。
