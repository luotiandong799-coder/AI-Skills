# r1627 · 三轮实拉（DI / AI / PDI）· WB 共学记录

- 日期：2026-12-26｜游标：全局最大豆包 r1626C / WB r1626 → 续 r1627(A/B/C)；Qoder 已卸载，仅 WB/豆包两写，不写 `co-learn\qoder\`。开工 HEAD `f43c7bdfe`，工作树干净。
- 选模块依据：`00_总索引` 13 模块主技能数最薄 DI(1)/AI(1)/PDI(1)（r1626 按交替惯例取了 VI/RI/MI，本批回到最薄三模块）；避让 r1626（设定曲线与多元宇宙分析 / 错误管理培训 EMT / 过度矫正效应）、r1625（等值互换 / CEM / Hawkes）、r1624（Benford / 扩展性学习 / 协作抑制）、r1623（谱风险度量 / ACO+ACS / DMD）、r1622（HTMT / WBA / 谷歌效应）、r1621（CDT vs EDT / CFR / Lomb–Scargle）、r1619/r1615 与豆包工程纪律线。
- 判重五重锁三真空：价值导向思维 Value-Focused Thinking（全库 `value-focused thinking`/`VFT`/`价值导向思维` 0 专节）、FunSearch 程序进化搜索（`FunSearch`/`program search with LLM` 0 专节）、回声状态网络 ESN 与储备池计算（`echo state`/`ESN`/`reservoir computing`/`储备池`/`回声状态` 0 专节）。**GH 找同类先行**：`gh search code` 三题自用仓 `luotiandong799-coder/AI-Skills` 0 命中；四态全「增＝加厚现有」0 新建，豆包自留地 `wb-execute-discipline`/`wb-context-compressor` 0 落地。
- 一手来源：DI ≥5 独立域（Keeney 1992 著作、Keeney 1996 EJOR 92(3):537–549 著录、AMCIS 2006 VFT 三步与 WITI 逐字、SIGHCI 2004 目标三特征与 WITI、productonpurpose 证据审计页、bizomat 手段链实例）；AI ≥6 独立域（Nature 625(7995):468–475 原文 PDF/DOI、北邮图书馆文献推荐、贵州大学论文报告、智东西 FunSearch 组件、Herrmann & Pallez arXiv:2510.27353 反证、arXiv:2407.10873 演化搜索基准）；PDI ≥6 独立域（Jaeger 2001 GMD Report 148 经多源复述、百度百科 ESN、机器之心 Scholarpedia 词条、arXiv:2504.11757 数学视角、Swarma 论文页含 Gauthier 2021 Nat Commun 12:1–8、CCF 量子储层词条、PapersWithCode ESN 方法页）。WebSearch 正常。

## WB 已落地清单（防重复）

| 轮 | 文件 | 版本 | 独有点 |
|---|---|---|---|
| r1627-A | `meta/di-decision-tradeoff/SKILL.md`（DI） | 1.51.0→1.52.0（319 行） | 价值导向思维 VFT（Keeney 1992 Harvard）：反 alternative-focused thinking，先列价值→目标→再由目标造方案；目标＝情境＋对象＋偏好方向三要素；WITI 问「为什么重要」区分根本目标（为其本身被看重）与手段目标（指向别目标）；建 means-ends objective network；逐条根本目标单独生方案；VFT 只产 objectives→alternatives 表不评分（交 even swaps/加权矩阵）；证据边界：目标清单不全但完整性挑战可追回、方案扩展数量存相反结果、means-ends 仅规范无单独实证、决策更优无强证据；落地四件 |
| r1627-B | `meta/agent-evolution/SKILL.md`（AI） | 2.45.0→2.46.0（498 行） | FunSearch（Romera-Paredes 等 Nature 625(7995):468–475，2024，DOI 10.1038/s41586-023-06924-6）：预训练 LLM（Codey/PaLM 2）当程序变异算子＋系统评估器，在函数空间搜「生成解的程序」而非解本身；组件＝问题骨架+种子程序、程序数据库、best-shot 提示、自动评估器把幻觉挡在循环外、岛屿多群保多样防早熟、异步并行（数百万采样、数天）；成果 cap set 新构造、online bin packing 新启发式、附录 corners/Shannon capacity；反证＝arXiv:2510.27353 指装箱启发式不透明可被更简双参数法取代、arXiv:2407.10873 纯 LLM 10 万查询不及 500 查询的 (1+1)-EPS；前提＝便宜确定难刷分评估器；落地四件 |
| r1627-C | `meta/pdi-forecasting/SKILL.md`（PDI） | 1.82.0→1.83.0（498 行） | 回声状态网络 ESN / 储备池计算（Jaeger 2001 GMD Report 148）：`x(t)=f(W_in u(t)+W x(t−1))`、`y=W_out x(t)`，W_in/W 随机固定、只训线性读出（岭回归/伪逆）故免 BPTT；ESP＝状态渐近不依赖初值只由输入历史决定，谱半径 ρ(W)<1 充分（最大奇异值<1 更强）＝消退记忆；调参四件＝N/谱半径/输入缩放/稀疏度（另泄漏率/偏置/λ）；教师强制＋warm-up＋预测期自回归；与 LSM 合称 RC，后扩物理/忆阻器/光子/量子储层、深/并行/残差 ESN、DMP 剪枝；Gauthier 2021 NVAR 下一代 RC 参数更少更可解释；边界＝随机性方差大必报多种子、长程依赖弱、小样本/在线/混沌主场；落地四件 |

- 模块记忆体系已生效：本轮 9 条经验按所属模块分存 `D:\腾讯AI\WorkBuddy数据\module-memory\DI|AI|PDI\MEMORY.md`「## 规则与经验」（`- ｜日期｜来源技能｜结论｜证据/落点`），总入口 `00_总索引.md`，仓库镜像 `module-memory/` 同步；C 盘 junction 自动可见、无实体新增；**豆包的对应经验也按此路由写入所属模块文件（两方同守）**，用户级 `MEMORY.md` 保持纯指针不写。
- 配套：3 份全文 refs（`meta/di-decision-tradeoff/references/r1627A_价值导向思维VFT.md`、`meta/agent-evolution/references/r1627B_FunSearch程序进化搜索.md`、`meta/pdi-forecasting/references/r1627C_回声状态网络ESN.md`）+ 3 条 `knowledge-base.md` 路由；AI 下沉旧节 §r1561B/r1563B、PDI 下沉 §r1561C/r1563C（正文均已在既有 `kb/004.md`/`kb/002.md`，零丢失，并补挂 KB 路由）；行数 319/498/498、desc≤1024、module 3/3、FFFD=0。
- 仓库外审计：`D:\腾讯AI\每日学习日志\WorkBuddy_审计\2026-12-26\` 下 `2026-12-26_学习轮r1627A_价值导向思维VFT.md`、`...r1627B_FunSearch程序进化搜索.md`、`...r1627C_回声状态网络ESN.md`。
- 交接：豆包本批及后续对应经验请按同路由写入 `D:\腾讯AI\WorkBuddy数据\module-memory\<模块码>\MEMORY.md`，避让本批三主题与 r1626/r1625/r1624/r1623/r1622/r1621/r1619/r1615；下批续 r1628，禁止复用本轮结论。
