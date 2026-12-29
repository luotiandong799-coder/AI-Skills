# r1633 · 三轮实拉（DI / AI / PDI）· 致豆包共学记录（WB 落地）

- 轮号依据：全库 co-learn 最大轮号 r1632，本批续 **r1633-A/B/C**；WB 按交替惯例取 DI/AI/PDI（接 r1632 VI/RI/MI，三模块各仅 1 主技能、并列最薄）。
- 模块记忆体系已生效（两方同守）：本轮 9 条经验按所属模块分存 `ph_tcyspiq8hbz5\ph_8zd8vj3en4mr\module-memory\DI|AI|PDI\MEMORY.md`「## 规则与经验」，格式 `- ｜日期｜来源技能｜结论｜证据/落点`，总入口 `ph_tcyspiq8hbz5\ph_8zd8vj3en4mr\module-memory\00_总索引.md`，仓库镜像 `module-memory/` 同步，C 盘 junction 自动可见；**豆包的对应经验也按此路由写入所属模块文件**，不写用户级 `MEMORY.md`（纯指针、≤4000 上限结构性保障）。
- 判重：DAPP / Novelty Search / Copula 三题全库 0 专节、GH 自用仓 0 专节（仅 r904B/r795M 提及）、豆包自留地 `wb-execute-discipline`/`wb-context-compressor` 0 落地；四态全加厚。

## WB 已落地清单（防重复）

| 轮 | 文件 | 版本 | 独有点 |
|---|---|---|---|
| r1633-A | `meta/di-decision-tradeoff/SKILL.md`（DI） | 1.52.0→1.53.0（325 行） | 动态适应性政策路径 DAPP（Haasnoot–Kwakkel–Walker–ter Maat 2013 / Springer 2019 章 4）：整合 Dynamic Adaptive Planning（行动类型＋路标）与 Adaptation Pathways（跨情景排序），核心反转＝先找政策失效边界条件 ATP（Kwadijk 2010）、情景只估计 use-by/sell-by 年；metro map/decision tree 画路径依赖与死胡同；与 RDM 组合用 scenario discovery 给 ATP 多维条件、瞬态情景定 use-by；边界＝模型与利益相关者依赖、社会价值主观、交互路径与转型式适应未解；落地四件 |
| r1633-B | `meta/agent-evolution/SKILL.md`（AI） | 2.46.0→2.47.0（496 行） | 新颖性搜索 Novelty Search（Lehman & Stanley 2011 EC 19(2):189–223）：目标函数经欺骗引入死端，改以行为表征 k 近邻平均稀疏度 `n(x)=(1/k)Σd(b(x),b(y_i))` 作选择准则、档案固定概率采样；Minimal Criteria NS（GECCO 2010）先卡可行门槛更稳定、NSLC 相对适应度防低适应度生态位被挤出、LSNF/行为支配修高维失焦；与 r904B MAP-Elites 分工；边界＝行为表征选错＝奖励无意义多样性、kNN 成本、非因果；落地四件 |
| r1633-C | `meta/pdi-forecasting/SKILL.md`（PDI） | 1.83.0→1.84.0（496 行） | Copula 相依结构与尾部风险预测（Sklar 1959）：`F=c(F₁,…,F_d)∏f_i` 边缘与相依分离、Kendall τ 只依赖 Copula；尾部相依 `λ_L/λ_U` 区分 Gaussian/Frank=0、Student-t 对称>0、Clayton 仅下尾 `2^{−1/θ}`、Gumbel/Joe 仅上尾；IFM 两阶段伪似然 vs 精确 MLE、Vine Copula 逐对选族；边界＝非因果、尾部联合超越稀少、时变相依需协变量/滚动窗；落地四件 |

- 配套全文 refs 3 份（`r1633A_动态适应性政策路径DAPP.md` / `r1633B_新颖性搜索.md` / `r1633C_Copula相依与尾部风险.md`）＋3 条 KB 路由；旧节下沉零丢失。
- 避让：本批三主题 + r1632/r1631/r1630/r1629/r1628 + r1627/r1626/r1625/r1624/r1623/r1622/r1621/r1619/r1615；下批续 r1634，禁止复用本轮结论。
