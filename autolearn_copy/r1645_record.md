# r1645 提交与留痕记录

- commit: aa97dbb55b668a915e119cea22d8b29dae6e07aa
- branch: main
- subject: learn(r1645): OR非折叠性与CBC联合分析及横向阅读SIFT 3独点
- push: 仅尝试 1 次失败（`fatal: could not read Username for 'https://github.com': No such device or address`；`push_exit=128`）；未重试、未强推；pure patch 在 ~/Doubao/chats/auto-learn/r1645.patch；待本机实例/WB 并入

## 改动文件清单
M	"00_\345\201\232\345\211\215\351\242\204\350\257\273_\345\205\261\345\255\246\344\270\211\346\226\271\347\272\252\345\276\213.md"
M	"00_\346\200\273\347\233\256\345\275\225_\346\211\200\346\234\211AI\345\205\245\345\217\243.md"
M	engineering/vi-fact-verification/SKILL.md
M	engineering/vi-fact-verification/references/knowledge-base.md
A	"engineering/vi-fact-verification/references/r1645C_\346\250\252\345\220\221\351\230\205\350\257\273LateralReading\344\270\216SIFT.md"
A	"memory/co-learn/doubao/2026-12-27/2026-12-27_\345\255\246\344\271\240\350\275\256r1645_\344\270\211\350\275\256\345\256\236\346\213\211_TI_DI_VI_OR\351\235\236\346\212\230\345\217\240\346\200\247\344\270\216CBC\350\201\224\345\220\210\345\210\206\346\236\220\344\270\216\346\250\252\345\220\221\351\230\205\350\257\273SIFT.md"
M	meta/di-decision-tradeoff/SKILL.md
M	meta/di-decision-tradeoff/references/knowledge-base.md
A	"meta/di-decision-tradeoff/references/r1645B_\351\200\211\346\213\251\345\236\213\350\201\224\345\220\210\345\210\206\346\236\220ChoiceBasedConjoint.md"
M	meta/ti-critical-reasoning/SKILL.md
M	meta/ti-critical-reasoning/references/knowledge-base.md
A	"meta/ti-critical-reasoning/references/r1645A_OR\351\235\236\346\212\230\345\217\240\346\200\247Noncollapsibility.md"
M	"module-memory/00_\346\212\200\350\203\275\345\210\206\347\261\273\346\200\273\350\241\250.md"
M	module-memory/DI/MEMORY.md
M	module-memory/TI/MEMORY.md
M	module-memory/VI/MEMORY.md

## 留痕全文
# 2026-12-27 学习轮 r1645｜三轮实拉｜TI / DI / VI｜OR 非折叠性 · CBC 联合分析 · 横向阅读与 SIFT

> 轮号：**r1645**（上一轮 r1644，2026-12-27；本轮 = r1644+1）。环境：云主机 `vm`。仓库：`/home/user/Doubao/chats/auto-learn/AI-Skills`，HEAD 起始 `f529242`（`main` 已含 r1644，领先 `origin/main`）。
> 同步：本地仓已存在，先 `git pull --ff-only origin main` 返回 Already up to date（未强推、未改写历史）；未再 `clone`。
> 预读：已依次读仓库根 `00_做前预读_共学三方纪律.md`（AFSS v1.0/判重 0/机检/提交纪律）、`memory/co-learn/doubao/00_做前预读_指针.md`、`00_DeepLearningAI每日学习规则.md`、`memory/co-learn/doubao/00_换号继承_先读我.md`，并读继承包落地指针与最新留痕 `memory/co-learn/doubao/2026-12-27/2026-12-27_学习轮r1644_*.md`。
> 轮转：固定顺序 `TI→DI→EI→VI→RI→MI→KI（论文域排除）→CI→OI→PI→SI→AI→PDI`。上一轮 r1644 使用 `EI / RI / MI`；从顺序头取“最近一轮未用到”的下一组 3 个模块 = **TI / DI / VI**（与 r1643 同组；r1644 的 EI/RI/MI 不重复）。

## 一、判重基线（写前）

- 全库扫描：`git grep -I -i -l` 覆盖 **7,989** 个文本文件；近 3 日（2026-12-25/26/27）豆包 + workbuddy 留痕共 **126** 份（doubao 73/29/14；workbuddy 0/10/0；WB 近 3 日无新增“不落地判非清单”）。
- **双键 0 命中（写前）**：
  - TI：`noncollapsibility` = 0；`non-collapsibility` = 0。
  - DI：`choice-based conjoint` = 0；`part-worth` = 0。
  - VI：`lateral reading` = 0；`click restraint` = 0。
- 旁查：`collapsibility` 0、`proximal causal` 0、`非折叠性` 0；`conjoint` 0、`discrete choice experiment` 0、`离散选择实验` 0；`SIFT method` 0、`vertical reading` 0、`横向阅读` 0；`CRAAP` 3（旧信息源评估清单，非本条独点）；`CBC` 70（同形缩写，弃用为判重键）。
- 旧点边界：r1637A Lord 悖论、r1635A 表2 谬误、r1643A sensemakr、r1634A BWM、r1643B SMAA、r1625A Even Swaps、r1489A 确认偏误、r1535A 三角互证、r1624A Benford 均与本次三条不同题；见 `r1645_sources/dedup_before.txt`。
- 近 3 日轮次：r1641 TI/DI/VI、r1642 EI/RI/MI、r1643 TI/DI/VI、r1644 EI/RI/MI；本轮 r1645 = TI/DI/VI（延续已确认的“取上轮未用”轮转）。

## 二、信源实拉总表（逐站 URL / HTTP / 字节 / SHA1 前 12 位）

- 本轮共 **76** 条抓取记录（web 65 + GitHub Search 6 + repo API 5）：**HTTP 200×44**、403×13、503×14、203×2、000×2、404×1。采用 **42** 条（34 条页面/PDF + 6 条 GitHub Search + 2 条 repo API，全部 HTTP 200）；其余 34 条失败/弃用单列 §七。
- 原始响应 `.bin`、解析文本 `.txt` 与 TSV 均在 `~/Doubao/chats/auto-learn/r1645_sources/`（`fetch_web.tsv` 41 条、`fetch_web2.tsv` 24 条、`gh_search.tsv` 6 条、`gh_repos.tsv` 5 条）。SHA1-12 为响应原始字节 SHA1 前 12 位。

### TI · OR/HR 非折叠性 Noncollapsibility（11 条）

| ID | URL | HTTP | 字节 | SHA1-12 | 采用内容/判读 |
|---|---|---:|---:|---|---|
| T3 | https://pmc.ncbi.nlm.nih.gov/articles/PMC6322247/ | 200 | 151050 | `ddb3824a9630` | Huitfeldt 2019 PMC6322247：非折叠性≠混杂；随机试验反例 25% 男/75% 女，两层因果 OR 均 3、整体因果 OR 2.83（任意加权平均层 OR=3，无权重可折叠）；RR 标准化 .25/.667→.428；CCF 定义 |
| T7 | https://cameronpatrick.com/post/2023/07/logit-rd-rr/ | 200 | 163245 | `4876be21f4c0` | Patrick 2023：RCT 未调整 OR 0.73→调整后 0.67（p .074→.045）；边际 RD/OR 与 marginaleffects，说明非折叠性可改变 OR 与显著性 |
| T8 | https://rpsychologist.com/odds-ratio | 200 | 240612 | `701d0637d16e` | R Psychologist：severity 分层条件 OR=3.00 vs 边际 2.33；RD/RR 为分层加权平均、OR 不是；同一 OR 随基线风险→不同 RD/RR |
| T9 | https://ftp.cs.ucla.edu/pub/stat_ser/r369.pdf | 200 | 161765 | `94e43040d11e` | Greenland & Pearl 2011 R-369r5：图模型/CCF collapsibility 框架；OR/HR 非折叠、RD/RR 可折叠的链接函数解释 |
| T12 | https://www.cambridge.org/core/journals/research-synthesis-methods/article/effect-modification-and-noncollapsibility-together-may-lead-to-conflicting-treatment-decisions-a-review-of-marginal-and-conditional-estimands-and-recommendations-for-decisionmaking/0008B92A12D5D0533468ADEE07E3BDEF | 200 | 2001402 | `e2c9cc778eda` | Phillippo 2025 RSM 16(2)：效应修饰+非折叠性可致条件/边际排名冲突；例条件选 B（d=-4 vs -3）、边际选 C（Δ=-2.36 vs -2.49），75% 人群 B 更好；建议并报/冲突分层 |
| T14 | https://github.com/vincentarelbundock/marginaleffects | 200 | 219042 | `94d6f00613fe` | marginaleffects GitHub ★662；预测/斜率/边际均值/比较的 R 实现（g-computation 工具） |
| T15 | https://raw.githubusercontent.com/vincentarelbundock/marginaleffects/main/README.md | 200 | 1151 | `374b272ea7dc` | marginaleffects README（1,151B） |
| T16 | https://pmc.ncbi.nlm.nih.gov/articles/PMC8259440/ | 200 | 200178 | `2d2751d67449` | Schuster 2021 BMC Med Res Methodol 21:136：10% change-in-estimate 模拟；未调整/多变量/IPW 是不同 estimand；仅预测结局协变量也会改 OR；建议用 IPW/设计期定混杂 |
| T17 | https://pmc.ncbi.nlm.nih.gov/articles/PMC9014627/ | 200 | 237221 | `bc86d864b31a` | Morris 2022 Trials：RCT 协变量调整实操；两层各 20 人表 2 例：层内 OR 均 9、合并边际 5.4；A 层×3→边际 6 |
| T18 | https://pmc.ncbi.nlm.nih.gov/articles/PMC8530151/ | 200 | 154297 | `08f1102dab98` | Whitcomb & Naimi 2021 Am J Epidemiol：非折叠性定义/量化；RR 在效应修饰/层间不等时也非完全可折叠；先查效应修饰 |
| T19 | https://pmc.ncbi.nlm.nih.gov/articles/PMC7986756/ | 200 | 424740 | `18ded92c0e41` | Daniel, Zhang & Farewell 2021 Biometrical J 63(3)：conditional≠adjusted；非折叠非偏倚；不同协变量集 OR 不可比；RD/RR 可折叠；SE 不能跨 estimand 比 |

### DI · 选择型联合分析 CBC（13 条）

| ID | URL | HTTP | 字节 | SHA1-12 | 采用内容/判读 |
|---|---|---:|---:|---|---|
| D1 | https://sawtoothsoftware.com/help/lighthouse-studio/manual/what-is-choice-based-conjoint.html | 200 | 66837 | `86367c1a6299` | Sawtooth CBC 定义：每 task 3–6 concepts、典型 10 tasks；level balance+near orthogonality；None；CBC 信息多/data sparse/单选择不告诉距离 |
| D2 | https://sawtoothsoftware.com/conjoint-analysis | 200 | 164741 | `5b3c5aa67c27` | Sawtooth conjoint 概览：常见 8–20 choice tasks；part-worth 仅同属性可比；attribute importance 公式/和为 100%；市场模拟器 |
| D3 | https://sawtoothsoftware.com/help/lighthouse-studio/manual/cbc-tutorial.html | 200 | 312321 | `7679802b54c6` | Sawtooth CBC Tutorial：choice task 构造、fixed holdout、repeat task、random design 操作 |
| D5 | https://content.sawtoothsoftware.com/assets/0891a76f-93d3-4838-a38d-8ac0a2cda519 | 200 | 356391 | `c98a88e5a43e` | Sawtooth CBC advanced design PDF：base 10 attrs/15 levels、advanced 100；Green & Srinivasan 约 6 attr 上限；prohibited pairs |
| D6 | https://content.sawtoothsoftware.com/assets/dd3f6a38-285f-441f-a88c-678d7c8aaffb | 200 | 314509 | `8c034a432247` | Orme Sample Size PDF：nta/c≥500；500 为最低线、主效应宜≥1000 次/水平；常见 150–1,200；每组 200；4 组 800；探索 30–60 |
| D8 | https://sprig.com/guides/how-to-run-conjoint-analysis | 200 | 117316 | `e62bd1a40d44` | Sprig guide：3–6 attrs×3–5 levels；Murphy 2005 hypothetical/actual ratio≈1.35；price coeff≠WTP；None 误读；样本量例 56 人 |
| D9 | https://www.qualtrics.com/support/conjoint-project/getting-started-conjoints/getting-started-choice-based/conjoint-analysis-white-paper/ | 200 | 87643 | `96629435acdb` | Qualtrics white paper：传统 2–8 features×2–7 levels；随机设计/公式；prohibited pairs 例 |
| D10 | https://cran.r-project.org/web/packages/cregg/index.html | 200 | 1168 | `6828c336343b` | CRAN cregg 包页（1,168B） |
| D11 | https://github.com/leeper/cregg | 200 | 294886 | `912fd3062275` | GitHub leeper/cregg ★51（AMCE/MM 联合分析 R 包） |
| D12 | https://raw.githubusercontent.com/leeper/cregg/master/README.md | 200 | 10595 | `15f55501e04f` | cregg README（10,595B） |
| D13 | https://cran.r-project.org/web/packages/support.CEs/index.html | 200 | 6594 | `3512d528a7a7` | CRAN support.CEs 包页（支持 DCE 设计/估计） |
| D16 | https://findresearcher.sdu.dk/ws/files/142858968/A_User_s_Guide_to_the_Galaxy_of_Conjoint_Analysis_and_Compositional_Preference_Measurement.pdf | 200 | 420908 | `6601a555acbb` | SDU conjoint guide PDF：CBC 占 82%（Sawtooth 2016）；Green & Srinivasan 6 属性上限；组成式偏好测量 |
| D18 | https://cran.r-project.org/web/packages/support.CEs/support.CEs.pdf | 200 | 185892 | `c04ef1357bf5` | support.CEs 手册 PDF（185,892B） |

### VI · 横向阅读 Lateral Reading 与 SIFT（10 条）

| ID | URL | HTTP | 字节 | SHA1-12 | 采用内容/判读 |
|---|---|---:|---:|---|---|
| V2 | https://ed.stanford.edu/news/stanford-scholars-observe-experts-see-how-they-evaluate-credibility-information-online | 200 | 41234 | `c05aa7bea5f8` | Stanford GSE 2017-10-24：45 人（10 历史学家/10 fact-checker/25 本科生）；fact-checker 最快最准；click restraint；lateral reading |
| V3 | https://www.aft.org/ae/spring2025/caulfield_wineburg | 200 | 89034 | `91cce67c790a` | AFT 2025 Caulfield & Wineburg：SIFT 四步；13 研究近 10,000 人；7 小时教学→技巧使用×6/适当语境×5；30 秒 context |
| V5 | https://pmc.ncbi.nlm.nih.gov/articles/PMC7615324/ | 200 | 162866 | `c8ec547fddae` | Kozyreva et al 2023 PMC7615324：critical ignoring 三策略；lateral reading 是其一；个人策略 vs 平台责任 |
| V13 | https://files.eric.ed.gov/fulltext/EJ1405236.pdf | 200 | 486967 | `4c692acbcd24` | Brodsky et al ERIC EJ1405236：CTRL-F N=2,278；配对 316 vs 287；延迟 994；偏好/使用↑、一致性↑、增益维持；人口学差异 |
| V15 | https://www.gse.harvard.edu/ideas/usable-knowledge/18/06/digital-native-digital-expert | 200 | 422032 | `a79b55c32271` | Harvard GSE 2018：fact-checker 横向阅读+click restraint；花时间看搜索结果顺序；vertical reading 陷阱；数字原住民≠专家 |
| V18 | https://human.libretexts.org/Bookshelves/Philosophy/A_Dam_Good_Argument_(Delf_Drummond_and_Kelly_Eds.)/04%3A_Working_with_Sources/4.07%3A_Four_Moves_and_a_Habit | 200 | 150490 | `ef1fbf99c8d2` | LibreTexts《Four Moves and a Habit》：SIFT/Stop-Investigate-Find-Trace、lateral reading 教学定义 |
| V19 | https://www.unlv.edu/sites/default/files/media/document/2026-12/Sources-The-SIFT-Method.pdf | 200 | 325029 | `1249b15c8bfd` | UNLV SIFT PDF（教学卡；6 行短文本） |
| V21 | https://guides.lib.lsu.edu/ENG1001/SIFT | 200 | 34888 | `3b3457ed8564` | LSU LibGuides SIFT：步骤与检索示例 |
| V22 | https://libanswers.snhu.edu/faq/398592 | 200 | 89953 | `7006af184e6e` | SNHU FAQ：SIFT 说明 |
| V26 | https://pmc.ncbi.nlm.nih.gov/articles/PMC12488950/ | 200 | 207144 | `95f705e2d0f3` | PMC12488950：意大利高中 N=2,288；COR 视频总准确率效应不显著（ATE .0279 [−.116,.172], p=.747）；自报 lateral β=.215、click β=.177；中介 5.2%/4%；总效应 n.s. |


### GitHub 找同类（Search API + 仓库元数据）

| ID | 查询/URL | HTTP | 字节 | SHA1-12 | 结果 |
|---|---|---:|---:|---|---|
| G1 | noncollapsibility odds ratio — https://api.github.com/search/repositories?q=noncollapsibility%20odds%20ratio&sort=stars&order=desc&per_page=5 | 200 | 55 | `119407a3b745` | `noncollapsibility odds ratio`：total_count=0；无同题仓 |
| G2 | choice-based conjoint — https://api.github.com/search/repositories?q=choice-based%20conjoint&sort=stars&order=desc&per_page=5 | 200 | 28101 | `a332010f4629` | `choice-based conjoint`：total_count=77；top `choicery/ConjointHB.jl`★24 MIT、`marcotav/choice-based-conjoint`★13、`jhelvy/cbcTools`★11、`jhelvy/formr4conjoint`★10 |
| G3 | conjoint analysis R — https://api.github.com/search/repositories?q=conjoint%20analysis%20R&sort=stars&order=desc&per_page=5 | 200 | 29887 | `0815fc41dbd6` | `conjoint analysis R`：total_count=83；top `yhoriuchi/projoint`★26、`MarcLinderGit/hb_lighthouse_report_in_R`★5、`ninohardt/echoice2`★2 |
| G4 | lateral reading fact checking — https://api.github.com/search/repositories?q=lateral%20reading%20fact%20checking&sort=stars&order=desc&per_page=5 | 200 | 55 | `119407a3b745` | `lateral reading fact checking`：total_count=0；无同题仓 |
| G5 | SIFT fact checking — https://api.github.com/search/repositories?q=SIFT%20fact%20checking&sort=stars&order=desc&per_page=5 | 200 | 26700 | `ab887389a5ad` | `SIFT fact checking`：total_count=9；top `onezion12344/double-check-agent`★2、`hmzainjamil/fact-check-skill`★1（均 0–2★ agent 仓，非成熟教学/评测实现） |
| G6 | noncollapsibility — https://api.github.com/search/repositories?q=noncollapsibility&sort=stars&order=desc&per_page=5 | 200 | 55 | `119407a3b745` | `noncollapsibility`：total_count=0；无同题仓 |

| ID | repo | HTTP | 字节 | SHA1-12 | 仓库元数据 |
|---|---|---:|---:|---|---|
| GR1 | vincentarelbundock/marginaleffects — https://api.github.com/repos/vincentarelbundock/marginaleffects | 200 | 6214 | `5efdd9f105c8` | `vincentarelbundock/marginaleffects` ★662 forks=72；R 包的预测/斜率/边际均值/比较实现（TI 工具同类） |
| GR2 | leeper/cregg — https://api.github.com/repos/leeper/cregg | 200 | 4928 | `c3817cdefb75` | `leeper/cregg` ★51 forks=8；联合分析 AMCE/MM R 包（DI 外部同类） |
| GR3 | choicery/ConjointHB.jl — https://api.github.com/repos/choicery/ConjointHB.jl | 403 | 280 | `4ed94058427c` | API 403 rate limit（未采信） |
| GR4 | jhelvy/cbcTools — https://api.github.com/repos/jhelvy/cbcTools | 403 | 281 | `c0a17d4944e8` | API 403 rate limit（未采信） |
| GR5 | yhoriuchi/projoint — https://api.github.com/repos/yhoriuchi/projoint | 403 | 280 | `94bf9c229d4b` | API 403 rate limit（未采信） |

**GitHub 检索结论**：
- TI：`noncollapsibility` 两种查询均 0 仓；同题工程实现集中在 `marginaleffects`（★662；边际化/标准化/比较工具），没有专门的 noncollapsibility 教材仓，支持“本地技能缺此专节”的判定。
- DI：`choice-based conjoint` 77 仓、`conjoint analysis R` 83 仓；`choicery/ConjointHB.jl`（★24 MIT）、`yhoriuchi/projoint`（★26）、`jhelvy/cbcTools`（★11）、`leeper/cregg`（★51）证明该方法是成熟工具，但本地仓此前 0 同题专节；本轮以 Sawtooth/D8 原始教材 + R 包同一手为依据落地。
- VI：`lateral reading fact checking` 0 仓；`SIFT fact checking` 9 仓最高仅 ★2（多为 agent 工具仓，无成熟教学/评测实现）；同题研究在 PMC/ERIC/大学指南，检查后仍判“本地 VI 此前无 lateral reading/SIFT 专节”。
- 限流：repo API 前 2 次 200、后 3 次 403（GitHub core rate limit，未重试）；Search API 6 次全部 200。

## 三、深挖来源与核验（关键数值/机制）

### TI · 非折叠性（r1645A）
- **无混杂也发生**：T17 表 2 的 40 人两层（strata）RCT：A 层对照死亡 5/5、治疗 9/1；B 层对照 1/9、治疗 9/1；A、B 各自条件 OR 都＝9；合并 2×2 表边际 OR＝5.4。治疗在层内随机平衡、log OR 无效应修饰；若 A 层样本×3，条件 OR 仍 9、边际 OR 变 6，说明边际 OR 依赖层权重（T17）。
- **“校正后 OR 变了”不等于混杂**：T16 的单变量→多变量→IPW 模拟表明三者是不同 estimand；仅预测结局的协变量也会改 OR；所谓 10% change-in-estimate 可高估/低估混杂、甚至假报混杂。T7 的 RCT 例中未调整 OR 0.73（95%CI .51–1.03，p=.074）→ 校正后 0.67（.45–.99，p=.045），变化可来自非折叠性。
- **机制与度量边界**：T19 指出 `conditional` 与 `adjusted` 不应等同；logit 链接非线性/凹使 OR 边际化向 1，RD/RR 的 identity/log CCF 可折叠；Cox HR 也非折叠（T18/T19）。T18 补充 RR 在层间效应异质时也“非完全可折叠”，先查 effect modification。
- **决策冲突**：T12（Res Synth Methods 2025;16(2)）worked example：条件效应 `d_AB=-4`、`d_AC=-3` 选 B；边际 `Δ_AB=-2.36`、`Δ_AC=-2.49` 选 C（C 总体平均事件概率 0.077 vs B 0.087）；但 75% 个体在 B 上更好。建议并报条件/边际、冲突则按少数效应修饰因子分层决策。
- **可操作**：先写 estimand → 识别 OR/HR 非折叠 → 校正前后 OR 变化拆混杂/非折叠/抽样 → 要总体效应用 g-computation/IPW 标准化报边际 OR＋RD/RR；不要用同一模型系数变化判混杂。

### DI · 联合分析 CBC（r1645B）
- **任务/设计**：D1 称每个 choice task 一般 3–6 个完整 concepts、典型约 10 tasks；D2 称常见 8–20 tasks；D8 建议 3–6 属性×3–5 水平。Sawtooth 采用 level balance + near orthogonality 的 careful random design（不是随手随机），可加 None；fixed holdout 检验预测（D1/D3/D9）。D9 列 prohibited pairs 例（Amazon Echo＋Google Assistant）。
- **输出**：MNL/HB 得 part-worth（HB 是常用金标准）；utility 只可同属性内比较（D2）；attribute importance＝该属性 part-worth range ÷ 各属性 range 之和×100%，受所设 level range 影响，不可跨研究横比（D2/D8）。D8 称 simulation share 必须含 None，且只是配置集内相对份额，非绝对需求预测。
- **样本量**：D6（Orme）与 D8 都引 Johnson/Orme 规则 `nta/c ≥ 500`（a 不含 none；主效应 c＝最大属性水平数；两两交互 c＝最大乘积）。D8 例：水平 4/3/3/3、3 选/task、12 tasks → 56 人。D6：500 是最低值不是目标；主效应水平宜 ≥1,000 次；常见 150–1,200；每组 ≥200；4 组≥800；探索 30–60；D8 建议先用 de Bekker-Grob 2015 的 DCE 功效法算最小效应。
- **边界**：stated≠revealed；D8 引 Murphy et al 2005 的 contingent valuation 元分析 median hypothetical/actual ratio≈1.35 且右偏，最坏于不熟悉/社会赞许/无预算约束；价格系数只在测试价格范围有效，不是 WTP 曲线；D5 说 Sawtooth 10 属性/15 水平（advanced 100）超过上限，D5 引 Green & Srinivasan 约 6 属性。
- **工具**：R `cregg`（★51，AMCE/MM）、`support.CEs`（DCE 设计/估计）；外部同类还有 `ConjointHB.jl`、`projoint`、`cbcTools`。
- **本地落盘**：`meta/di-decision-tradeoff` v1.59.0（361 行，≤500），新 reference 56 行，KB 路由 1 条，module-memory +3 条。

### VI · 横向阅读与 SIFT（r1645C）
- **原始研究**：V2/V15 的 Wineburg & McGrew 研究：45 人（10 历史学家、10 职业 fact-checker、25 Stanford 本科生）；对 AAP vs ACPeds 等真实网页任务，fact-checker 最快/最准，历史学家与学生多 vertical reading 并被 .org/专业外观骗；fact-checker 读得少但学得多，并做 click restraint（先看搜索结果列表再点）。V6 的 TCRecord 页 200 但正文是 SEO 垃圾，弃用；以 V2/V15/V13 实抓正文为准。
- **SIFT 四步**：Stop / Investigate the source / Find better coverage / Trace claims, quotes, and media to original context（V3/V18/V19/V21/V22）；核心是横向开新标签重建 context，而非只看原站自证。
- **正面证据**：V3 称 13 项研究、近 10,000 名参与者（美/加/瑞典/英）、7 小时教学后 fact-checking 技巧使用×6、适当语境引用×5；30 秒 context 搜索可改变判断。V13 加拿大 CTRL-F N=2,278 中学生；配对子样本 316 vs 287、延迟后测 994；lateral reading 偏好/使用与一致性提升、增益维持至延迟后测；效果随人口学特征而非实施差异变化。
- **反例/边界**：V26 意大利 N=2,288 高中生态化随机实验：约 19 分钟 COR 视频对识别科学错误信息的准确率总效应不显著（ATE=.0279，95%CI −.116~.172，p=.747）；但自报 lateral reading（β=.215，t=3.502）与 click restraint（β=.177，t=2.396）者更准；COR 通过两行为的中介仅 5.2%[1.7%,10%]/4%[0.8%,8%]，总效应不显著。结论：一次视频不足以改变行为，需多次练习/行为验收。
- **Critical ignoring（V5）**：三策略 self-nudging、lateral reading、do-not-feed-the-trolls；对低质内容不投入注意力，但个人策略不能代替平台治理。
- **本地落盘**：`engineering/vi-fact-verification` v1.90.0（499 行，≤500），新 reference 56 行，KB 路由 1 条，module-memory +3 条。

## 四、本轮独点（每模块 1 个真独点 + 3 个可用判据要点）

- **TI r1645A｜OR/HR 非折叠性 Noncollapsibility**：OR/HR 的条件估计与边际估计是不同 estimand；无混杂/无效应修饰/随机化平衡也可出现（T17：层内 OR=9 vs 合并 5.4；T8：3.00 vs 2.33）；校正前后 OR 变化不能直接当混杂（T16/T7）；决策排名可冲突（T12：条件选 B、边际选 C，75% 个体 B 更好）。**提升层**：模型/工作流/可复用 Skill。**触发词**：`noncollapsibility`、`non-collapsibility`、`非折叠性`、`conditional estimand`、`marginal estimand`、`change-in-estimate`、`边际 OR`、`条件 OR`。
- **DI r1645B｜选择型联合分析 Choice-Based Conjoint**：用被迫取舍的 choice task 分解 part-worth；3–6 属性×3–5 水平、8–20 tasks/3–6 concepts、level balance＋near orthogonality、None、fixed holdout；importance 由 part-worth range 占比而来且依赖水平范围；样本量 `nta/c≥500` 下限（500 最低、宜 1,000/水平、150–1,200、每组 200、4 组 800）；stated 非 revealed，价格系数≠WTP。**提升层**：工具/工作流/可复用 Skill。**触发词**：`choice-based conjoint`、`CBC`、`联合分析`、`part-worth`、`attribute importance`、`discrete choice experiment`、`DCE`、`nta/c`。
- **VI r1645C｜横向阅读 Lateral Reading 与 SIFT**：先离开原站查作者/机构/其他来源（lateral reading），用 click restraint 先看搜索结果列表再点；SIFT 四步 Stop→Investigate→Find→Trace 回原始语境；45 人原始研究显示 fact-checker 最快最准、学生/历史学家易被 vertical reading 骗；证据边界：V3 正面汇总 vs V26 2,288 人 COR 视频总效应不显著、仅自报行为有中介 5.2%；验收看行为与准确率，不看自信。**提升层**：模型/工作流/可复用 Skill。**触发词**：`lateral reading`、`横向阅读`、`click restraint`、`点击克制`、`SIFT`、`fact-checking`、`source credibility`、`critical ignoring`。

## 五、落盘清单（精确本轮回改）

| 文件 | 变更 |
|---|---|
| `meta/ti-critical-reasoning/references/r1645A_OR非折叠性Noncollapsibility.md` | 新增（54 行，AFSS v1.0；11 个 HTTP 200 来源 + GitHub 检索） |
| `meta/ti-critical-reasoning/SKILL.md` | v2.27.0 → v2.28.0；尾部追加 1 行路由；498 行（≤500） |
| `meta/ti-critical-reasoning/references/knowledge-base.md` | 追加 1 条 KB 路由 |
| `module-memory/TI/MEMORY.md` | 追加 3 条独点行（176 行） |
| `meta/di-decision-tradeoff/references/r1645B_选择型联合分析ChoiceBasedConjoint.md` | 新增（56 行；13 个 HTTP 200 来源 + GitHub 检索） |
| `meta/di-decision-tradeoff/SKILL.md` | v1.58.0 → v1.59.0；尾部追加路由＋3 条摘要＋来源行；361 行（≤500） |
| `meta/di-decision-tradeoff/references/knowledge-base.md` | 追加 1 条 KB 路由 |
| `module-memory/DI/MEMORY.md` | 追加 3 条独点行（216 行） |
| `engineering/vi-fact-verification/references/r1645C_横向阅读LateralReading与SIFT.md` | 新增（56 行；10 个 HTTP 200 来源 + GitHub 检索） |
| `engineering/vi-fact-verification/SKILL.md` | v1.89.0 → v1.90.0；尾部追加 1 行路由；499 行（≤500） |
| `engineering/vi-fact-verification/references/knowledge-base.md` | 追加 1 条 KB 路由 |
| `module-memory/VI/MEMORY.md` | 追加 3 条独点行（317 行） |
| 根表 3 张（`module-memory/00_技能分类总表.md`、`00_总目录_所有AI入口.md`、`00_做前预读_共学三方纪律.md`） | 由 `module_classify.py --fix` + `verify_skill_index.py --fix` 同步版本/索引 |

## 六、收尾机检（三项缺一不许 commit）

- `python3 _tools/skill_gap_audit.py`：**exit 0**，126 个 SKILL.md，硬缺口 0，软告警 0；通过 frontmatter / name / description / 本地引用 / 重复标题 / KB 同步。
- `python3 _tools/module_classify.py --check`：**exit 0**，十三模块分类一致，13 模块主标签 126 个 / 全库 126 个 SKILL.md。
- `python3 _tools/verify_skill_index.py`：**exit 0**，磁盘 126 技能，§3/§4/附录C 各 126 条，版本不符 0、差异 0；集合/版本/三表互账/8 类归档/description/旧路径全部 [OK]。
- 附加：`python3 _tools/two_layer_audit.py` 全量 7150 个 md，已拆自洽 53，HARD 0 / WARN 0（exit 0）；`--staged` 增量扫描 7150 md、已拆自洽 2，HARD 0 / WARN 0（exit 0）；`git diff --cached --check` exit 0（无空白错误）。
- 结论：三项门禁＋两层索引审计＋staged diff check **全通过**；本轮 commit 记录见下。

## 七、失败/弃用记录（34 条，不含已采用 42 条）

| ID | URL | HTTP | 字节 | SHA1-12 | 处置 |
|---|---|---:|---:|---|---|
| T1 | https://pubmed.ncbi.nlm.nih.gov/33314251/ | 203 | 5590 | `89a849908aa5` | PubMed 203 challenge 页（仅 5,590B/157 字），弃用；改用 PMC 版 |
| T2 | https://onlinelibrary.wiley.com/doi/full/10.1002/bimj.201900297 | 403 | 5359 | `7e3abe045493` | WAF/出版商 403（付费墙/自保护），弃用或用替代镜像 |
| T4 | https://academic.oup.com/aje/advance-article-pdf/doi/10.1093/aje/kwaa267/36677472/kwaa267.pdf | 403 | 5447 | `1d1a434a7d0a` | WAF/出版商 403（付费墙/自保护），弃用或用替代镜像 |
| T5 | https://bmcmedresmethodol.biomedcentral.com/articles/10.1186/s12874-021-01316-8 | 503 | 8738 | `a8ce89cca470` | 站点 503/Cloudflare 拒连，弃用（有替代则用替代） |
| T6 | https://trialsjournal.biomedcentral.com/articles/10.1186/s13063-022-06097-z | 503 | 8739 | `a3bb9e06c583` | 站点 503/Cloudflare 拒连，弃用（有替代则用替代） |
| T10 | http://jakewestfall.org/misc/pang2013.pdf | 503 | 95 | `93142bb03de5` | 站点 503/Cloudflare 拒连，弃用（有替代则用替代） |
| T11 | https://onlinelibrary.wiley.com/doi/10.1002/bimj.202000305 | 403 | 5348 | `a2fd0d85f89e` | WAF/出版商 403（付费墙/自保护），弃用或用替代镜像 |
| T13 | https://journals.sagepub.com/doi/full/10.1177/0049124121995548 | 503 | 91 | `24b9a495b95c` | 站点 503/Cloudflare 拒连，弃用（有替代则用替代） |
| D4 | https://portal.findresearcher.sdu.dk/files/142858968/A_User_s_Guide_to_the_Galaxy_of_Conjoint_Analysis_and_Compositional_Preference_Measurement.pdf | 403 | 5756 | `853961ec3fb1` | WAF/出版商 403（付费墙/自保护），弃用或用替代镜像 |
| D7 | https://www.qresearchsoftware.com/what-sample-sizes-do-you-need-for-conjoint-analysis | 403 | 5461 | `989a5e1e9502` | WAF/出版商 403（付费墙/自保护），弃用或用替代镜像 |
| D14 | https://link.springer.com/article/10.1007/s40271-015-0118-z | 503 | 8739 | `93d847e23228` | 站点 503/Cloudflare 拒连，弃用（有替代则用替代） |
| D15 | https://pubmed.ncbi.nlm.nih.gov/26245064/ | 203 | 5590 | `c2efdd8e0c57` | PubMed 203 challenge 页（仅 5,590B/157 字），弃用；改用 PMC 版 |
| V1 | https://stacks.stanford.edu/file/druid%3Ayk133ht8603/Wineburg%20McGrew_Lateral%20Reading%20and%20the%20Nature%20of%20Expertise.pdf | 503 | 98 | `9d435e55b549` | 站点 503/Cloudflare 拒连，弃用（有替代则用替代） |
| V4 | https://journals.sagepub.com/doi/pdf/10.1177/23328584211038937 | 503 | 91 | `24b9a495b95c` | 站点 503/Cloudflare 拒连，弃用（有替代则用替代） |
| V6 | https://www.tcrecord.org/Content.asp?ContentId=22806 | 200 | 7095 | `ef3fb5958e44` | HTTP 200 但正文为无关 SEO 页/无效内容，弃用 |
| V7 | https://academicworks.cuny.edu/context/gc_etds/article/5864/viewcontent/Brodsky_Dissertation_4_6_22_FINAL_V2.pdf | 403 | 5701 | `56bc4881a14d` | WAF/出版商 403（付费墙/自保护），弃用或用替代镜像 |
| V8 | https://pisa.hku.hk/pisaseminar2025/reading-literacy/vigilance.html | 503 | 98 | `9d435e55b549` | 站点 503/Cloudflare 拒连，弃用（有替代则用替代） |
| V9 | https://hapgood.us/2019/06/19/sift-the-four-moves/ | 403 | 548 | `0004d4f82b54` | WAF/出版商 403（付费墙/自保护），弃用或用替代镜像 |
| V10 | https://stacks.stanford.edu/file/druid%3Afv751yt5934/SHEG%20Evaluating%20Information%20Online.pdf | 000 | 0 | `-` | curl 000 网络失败，弃用 |
| V11 | https://journals.sagepub.com/doi/full/10.1177/23328584211038937 | 503 | 91 | `24b9a495b95c` | 站点 503/Cloudflare 拒连，弃用（有替代则用替代） |
| T20 | https://www.shturl.cc/c37950be0d7428c21fc900d0fd84afc0 | 000 | 0 | `-` | curl 000 网络失败，弃用 |
| D17 | https://cran.r-project.org/web/packages/cregg/cregg.pdf | 404 | 992 | `02635c5ab3d9` | 404（URL 失效），弃用 |
| D19 | https://raw.githubusercontent.com/leeper/cregg/main/README.md | 200 | 10595 | `15f55501e04f` | HTTP 200 但正文为无关 SEO 页/无效内容，弃用 |
| V12 | https://cognitiveresearchjournal.springeropen.com/articles/10.1186/s41235-021-00291-4 | 503 | 8738 | `c5207faa92ff` | 站点 503/Cloudflare 拒连，弃用（有替代则用替代） |
| V14 | https://news.stanford.edu/stories/2017/10/fact-checkers-outperform-historians-evaluating-online-information | 403 | 5531 | `c6b698f17bae` | WAF/出版商 403（付费墙/自保护），弃用或用替代镜像 |
| V16 | https://journals.sagepub.com/doi/full/10.1177/23328584231176451 | 503 | 91 | `24b9a495b95c` | 站点 503/Cloudflare 拒连，弃用（有替代则用替代） |
| V17 | https://journals.sagepub.com/doi/full/10.1177/23328584231192106 | 503 | 91 | `24b9a495b95c` | 站点 503/Cloudflare 拒连，弃用（有替代则用替代） |
| V20 | https://crln.acrl.org/index.php/crlnews/article/download/26143/34084 | 503 | 95 | `93142bb03de5` | 站点 503/Cloudflare 拒连，弃用（有替代则用替代） |
| V23 | https://stacks.stanford.edu/file/druid:yk133ht8603/Wineburg%20McGrew_Lateral%20Reading%20and%20the%20Nature%20of%20Expertise.pdf | 503 | 91 | `24b9a495b95c` | 站点 503/Cloudflare 拒连，弃用（有替代则用替代） |
| V24 | https://academicworks.cuny.edu/cgi/viewcontent.cgi?article=5864&context=gc_etds | 403 | 5458 | `d1edc7259fa8` | WAF/出版商 403（付费墙/自保护），弃用或用替代镜像 |
| V25 | http://hapgood.us/2019/06/19/sift-the-four-moves/ | 403 | 548 | `0004d4f82b54` | WAF/出版商 403（付费墙/自保护），弃用或用替代镜像 |
| GR3 | https://api.github.com/repos/choicery/ConjointHB.jl | 403 | 280 | `4ed94058427c` | GitHub core API 403 限流（未采信） |
| GR4 | https://api.github.com/repos/jhelvy/cbcTools | 403 | 281 | `c0a17d4944e8` | GitHub core API 403 限流（未采信） |
| GR5 | https://api.github.com/repos/yhoriuchi/projoint | 403 | 280 | `94bf9c229d4b` | GitHub core API 403 限流（未采信） |

- 主要替代：T5/T6（BMC 503）改用 PMC8259440/PMC9014627；T4（AJE 403）改用 T12/Schuster 等；V1/V4/V11/V16/V17/V23（Sage/Cloudflare 503）改用 ERIC V13 与 PMC V26 等；V6 TCRecord 200 为 SEO 垃圾页弃用。
- 未重试原则：对 403/503 只做有限替代；未反复撞站；GitHub core API 403 后不重试；所有 GitHub Search 已成功。

## git format-patch -1 --stdout 输出

```diff
From aa97dbb55b668a915e119cea22d8b29dae6e07aa Mon Sep 17 00:00:00 2001
From: doubao <doubao@local>
Date: Sun, 27 Dec 2026 14:02:05 +0800
Subject: [PATCH] =?UTF-8?q?learn(r1645):=20OR=E9=9D=9E=E6=8A=98=E5=8F=A0?=
 =?UTF-8?q?=E6=80=A7=E4=B8=8ECBC=E8=81=94=E5=90=88=E5=88=86=E6=9E=90?=
 =?UTF-8?q?=E5=8F=8A=E6=A8=AA=E5=90=91=E9=98=85=E8=AF=BBSIFT=203=E7=8B=AC?=
 =?UTF-8?q?=E7=82=B9?=
MIME-Version: 1.0
Content-Type: text/plain; charset=UTF-8
Content-Transfer-Encoding: 8bit

---
 ...11\346\226\271\347\272\252\345\276\213.md" |   6 +-
 ...\346\234\211AI\345\205\245\345\217\243.md" |  10 +-
 engineering/vi-fact-verification/SKILL.md     |   4 +-
 .../references/knowledge-base.md              |   2 +
 ...\257\273LateralReading\344\270\216SIFT.md" |  56 +++++
 ...45\220\221\351\230\205\350\257\273SIFT.md" | 196 ++++++++++++++++++
 meta/di-decision-tradeoff/SKILL.md            |   8 +-
 .../references/knowledge-base.md              |   2 +
 ...210\206\346\236\220ChoiceBasedConjoint.md" |  56 +++++
 meta/ti-critical-reasoning/SKILL.md           |   4 +-
 .../references/knowledge-base.md              |   2 +
 ...5\217\240\346\200\247Noncollapsibility.md" |  54 +++++
 ...06\347\261\273\346\200\273\350\241\250.md" |   6 +-
 module-memory/DI/MEMORY.md                    |   3 +
 module-memory/TI/MEMORY.md                    |   3 +
 module-memory/VI/MEMORY.md                    |   3 +
 16 files changed, 401 insertions(+), 14 deletions(-)
 create mode 100644 "engineering/vi-fact-verification/references/r1645C_\346\250\252\345\220\221\351\230\205\350\257\273LateralReading\344\270\216SIFT.md"
 create mode 100644 "memory/co-learn/doubao/2026-12-27/2026-12-27_\345\255\246\344\271\240\350\275\256r1645_\344\270\211\350\275\256\345\256\236\346\213\211_TI_DI_VI_OR\351\235\236\346\212\230\345\217\240\346\200\247\344\270\216CBC\350\201\224\345\220\210\345\210\206\346\236\220\344\270\216\346\250\252\345\220\221\351\230\205\350\257\273SIFT.md"
 create mode 100644 "meta/di-decision-tradeoff/references/r1645B_\351\200\211\346\213\251\345\236\213\350\201\224\345\220\210\345\210\206\346\236\220ChoiceBasedConjoint.md"
 create mode 100644 "meta/ti-critical-reasoning/references/r1645A_OR\351\235\236\346\212\230\345\217\240\346\200\247Noncollapsibility.md"

diff --git "a/00_\345\201\232\345\211\215\351\242\204\350\257\273_\345\205\261\345\255\246\344\270\211\346\226\271\347\272\252\345\276\213.md" "b/00_\345\201\232\345\211\215\351\242\204\350\257\273_\345\205\261\345\255\246\344\270\211\346\226\271\347\272\252\345\276\213.md"
index 29f53c1..57759ae 100644
--- "a/00_\345\201\232\345\211\215\351\242\204\350\257\273_\345\205\261\345\255\246\344\270\211\346\226\271\347\272\252\345\276\213.md"
+++ "b/00_\345\201\232\345\211\215\351\242\204\350\257\273_\345\205\261\345\255\246\344\270\211\346\226\271\347\272\252\345\276\213.md"
@@ -135,7 +135,7 @@
 | 2.8.0 | `engineering/multimodal-intelligence/SKILL.md` |
 | 1.28.0 | `engineering/pi-perception/SKILL.md` |
 | 1.3.1 | `engineering/to-tickets/SKILL.md` |
-| 1.89.0 | `engineering/vi-fact-verification/SKILL.md` |
+| 1.90.0 | `engineering/vi-fact-verification/SKILL.md` |
 | 1.287.11 | `engineering/wb-agent-evaluation/SKILL.md` |
 | 1.17.18 | `engineering/wb-agent-native-cli/SKILL.md` |
 | 2.607.4 | `engineering/wb-artifact-verification/SKILL.md` |
@@ -159,7 +159,7 @@
 | 1.19.2 | `engineering/wb-workspace-architecture/SKILL.md` |
 | 1.23.4 | `engineering/wb-xlsx-delivery/SKILL.md` |
 | 2.46.0 | `meta/agent-evolution/SKILL.md` |
-| 1.58.0 | `meta/di-decision-tradeoff/SKILL.md` |
+| 1.59.0 | `meta/di-decision-tradeoff/SKILL.md` |
 | 1.0.9 | `meta/doc-for-agents/SKILL.md` |
 | 1.22.13 | `meta/knowledge-governance/SKILL.md` |
 | 1.19.0 | `meta/mi-memory/SKILL.md` |
@@ -170,7 +170,7 @@
 | 1.0.0 | `meta/shendeng-psychology/SKILL.md` |
 | 1.15.18 | `meta/skill-hardline-and-curator/SKILL.md` |
 | 1.0.0 | `meta/thinking-model-router/SKILL.md` |
-| 2.27.0 | `meta/ti-critical-reasoning/SKILL.md` |
+| 2.28.0 | `meta/ti-critical-reasoning/SKILL.md` |
 | 1.1.0 | `media/image-processor/SKILL.md` |
 | 1.0.1 | `media/image-to-editable-pptx/SKILL.md` |
 | 1.11.0 | `media/pi-audio/SKILL.md` |
diff --git "a/00_\346\200\273\347\233\256\345\275\225_\346\211\200\346\234\211AI\345\205\245\345\217\243.md" "b/00_\346\200\273\347\233\256\345\275\225_\346\211\200\346\234\211AI\345\205\245\345\217\243.md"
index 1ec0c31..c1d6f63 100644
--- "a/00_\346\200\273\347\233\256\345\275\225_\346\211\200\346\234\211AI\345\205\245\345\217\243.md"
+++ "b/00_\346\200\273\347\233\256\345\275\225_\346\211\200\346\234\211AI\345\205\245\345\217\243.md"
@@ -49,9 +49,9 @@
 | --- | --- | --- | --- |
 | `agent/` | 4 | 跨 agent 协作 / 拷问 / 提示词库 / 输入原则 | `agent/agent-guild` 1.215.19 · `agent/ai-input-enhancement` 1.6.0 · `agent/grill-me` 1.6.1 · `agent/prompt-library-40` 1.0.0 |
 | `defaults/` | 6 | 默认长期开启 / 上下文与存储审计 / 事件工作流 | `defaults/ci-context` 2.32.0 · `defaults/wb-context-compressor` 4.111.3 · `defaults/wb-flow-automation` 1.32.18 · `defaults/wb-max-token-saver` 1.237.5 · `defaults/wb-ponytail` 1.118.3 · `defaults/wb-storage-audit` 1.17.44 |
-| `engineering/` | 33 | 工程方法（调试 / 规格 / 验证 / 评审门 / 发布 / 技能工程 / QA / 教学 / 蒸馏 / 架构 / 工单） | `engineering/agent-capability-assembly` 1.48.26 · `engineering/agent-event-wiring` 1.18.37 · `engineering/data-insight-analysis` 1.2.5 · `engineering/distill-cat` 2.2.1 · `engineering/ei-reliability` 3.97.0 · `engineering/execution-intelligence` 1.12.0 · `engineering/improve-codebase-architecture` 1.12.2 · `engineering/multimodal-intelligence` 2.8.0 · `engineering/pi-perception` 1.28.0 · `engineering/to-tickets` 1.3.1 · `engineering/vi-fact-verification` 1.89.0 · `engineering/wb-agent-evaluation` 1.287.11 · `engineering/wb-agent-native-cli` 1.17.18 · `engineering/wb-artifact-verification` 2.607.4 · `engineering/wb-code-review` 1.17.8 · `engineering/wb-debug-loop` 1.471.16 · `engineering/wb-doc-file-intel` 1.24.6 · `engineering/wb-execute-discipline` 1.562.16 · `engineering/wb-harness-audit` 1.28.2 · `engineering/wb-instruction-prior` 1.15.9 · `engineering/wb-job-search` 1.4.1 · `engineering/wb-questionnaire` 1.0.0 · `engineering/wb-release-maintain` 1.225.7 · `engineering/wb-review-gate` 1.4.54 · `engineering/wb-skill-authoring` 1.544.1 · `engineering/wb-skill-sync` 1.1.23 · `engineering/wb-spec-driven` 1.178.4 · `engineering/wb-subagent-delegation` 2.85.9 · `engineering/wb-tdd` 1.6.8 · `engineering/wb-teaching` 1.6.0 · `engineering/wb-ui-visual-qa` 1.41.6 · `engineering/wb-workspace-architecture` 1.19.2 · `engineering/wb-xlsx-delivery` 1.23.4 |
+| `engineering/` | 33 | 工程方法（调试 / 规格 / 验证 / 评审门 / 发布 / 技能工程 / QA / 教学 / 蒸馏 / 架构 / 工单） | `engineering/agent-capability-assembly` 1.48.26 · `engineering/agent-event-wiring` 1.18.37 · `engineering/data-insight-analysis` 1.2.5 · `engineering/distill-cat` 2.2.1 · `engineering/ei-reliability` 3.97.0 · `engineering/execution-intelligence` 1.12.0 · `engineering/improve-codebase-architecture` 1.12.2 · `engineering/multimodal-intelligence` 2.8.0 · `engineering/pi-perception` 1.28.0 · `engineering/to-tickets` 1.3.1 · `engineering/vi-fact-verification` 1.90.0 · `engineering/wb-agent-evaluation` 1.287.11 · `engineering/wb-agent-native-cli` 1.17.18 · `engineering/wb-artifact-verification` 2.607.4 · `engineering/wb-code-review` 1.17.8 · `engineering/wb-debug-loop` 1.471.16 · `engineering/wb-doc-file-intel` 1.24.6 · `engineering/wb-execute-discipline` 1.562.16 · `engineering/wb-harness-audit` 1.28.2 · `engineering/wb-instruction-prior` 1.15.9 · `engineering/wb-job-search` 1.4.1 · `engineering/wb-questionnaire` 1.0.0 · `engineering/wb-release-maintain` 1.225.7 · `engineering/wb-review-gate` 1.4.54 · `engineering/wb-skill-authoring` 1.544.1 · `engineering/wb-skill-sync` 1.1.23 · `engineering/wb-spec-driven` 1.178.4 · `engineering/wb-subagent-delegation` 2.85.9 · `engineering/wb-tdd` 1.6.8 · `engineering/wb-teaching` 1.6.0 · `engineering/wb-ui-visual-qa` 1.41.6 · `engineering/wb-workspace-architecture` 1.19.2 · `engineering/wb-xlsx-delivery` 1.23.4 |
 | `media/` | 9 | 图像 / 音视频 / 生图 / 取证 / 科研绘图 / 可编辑 PPT 与 Visio | `media/image-processor` 1.1.0 · `media/image-to-editable-pptx` 1.0.1 · `media/pi-audio` 1.11.0 · `media/rg-ffmpeg-tools` 1.9.1 · `media/scientific-figure-plotting` 1.2.0 · `media/visio-image-rebuilder` 1.2.0 · `media/wb-media-forensics` 1.6.1 · `media/wb-ppt-production` 1.22.2 · `media/wb-visual-gen` 1.50.1 |
-| `meta/` | 13 | 仓库元信息 / 治理 / 进化 / 推理 / 决策 / 预测 / 心理洞察 | `meta/agent-evolution` 2.46.0 · `meta/di-decision-tradeoff` 1.58.0 · `meta/doc-for-agents` 1.0.9 · `meta/knowledge-governance` 1.22.13 · `meta/mi-memory` 1.19.0 · `meta/pdi-forecasting` 1.83.0 · `meta/personal-ai-employees` 1.21.8 · `meta/personal-ai-os` 3.5.2 · `meta/ri-retrospective` 2.71.0 · `meta/shendeng-psychology` 1.0.0 · `meta/skill-hardline-and-curator` 1.15.18 · `meta/thinking-model-router` 1.0.0 · `meta/ti-critical-reasoning` 2.27.0 |
+| `meta/` | 13 | 仓库元信息 / 治理 / 进化 / 推理 / 决策 / 预测 / 心理洞察 | `meta/agent-evolution` 2.46.0 · `meta/di-decision-tradeoff` 1.59.0 · `meta/doc-for-agents` 1.0.9 · `meta/knowledge-governance` 1.22.13 · `meta/mi-memory` 1.19.0 · `meta/pdi-forecasting` 1.83.0 · `meta/personal-ai-employees` 1.21.8 · `meta/personal-ai-os` 3.5.2 · `meta/ri-retrospective` 2.71.0 · `meta/shendeng-psychology` 1.0.0 · `meta/skill-hardline-and-curator` 1.15.18 · `meta/thinking-model-router` 1.0.0 · `meta/ti-critical-reasoning` 2.28.0 |
 | `research/` | 12 | 调研 / 平台检索 / 知网全流程 / 单篇精读 / 知识图谱 / 实验设计 | `research/agent-reach` 1.6.3 · `research/bailian-mcp` 1.1.1 · `research/citation-fabrication-guard` 1.1.2 · `research/cnki-researcher` 2.0.0 · `research/ki-knowledge-graph` 1.1.7 · `research/last30days-cn` 3.4.0-cn · `research/local-semantic-search` 1.15.2 · `research/paper-close-reading` 1.0.0 · `research/user-centric-research` 1.0.1 · `research/wb-experiment-design` 1.7.4 · `research/wb-hv-research` 1.0.0 · `research/web-scrape` 1.1.13 |
 | `system/` | 32 | 系统 / 文件 / GitHub / 浏览器与 Windows 自动化 / 微信通道 / 安全治理 | `system/automation-delivery-contract` 1.40.34 · `system/browser-automation` 2.9.10 · `system/bsk-drive-logged-in-browser` 1.4.0 · `system/computer-use-windows` 1.2.2 · `system/credential-scoping` 1.23.53 · `system/edge-pwa-shortcut` 1.0.0 · `system/file-semantic-filing` 1.0.2 · `system/gateway-hardening` 1.18.43 · `system/git-repo-recovery` 1.2.3 · `system/github` 1.0.0 · `system/github-ssh-over-443` 1.2.1 · `system/harness-decision-reuse` 1.7.7 · `system/local-file-dedup` 1.2.0 · `system/mcp-builder` 1.92.5 · `system/plugin-market-triage` 1.18.18 · `system/powershell-windows-cli` 1.3.0 · `system/prompt-surface` 1.5.47 · `system/remote-desktop-access` 1.1.1 · `system/remote-exec-world` 1.10.28 · `system/rule-gate-authoring` 1.23.34 · `system/session-context-audit` 1.23.5 · `system/si-safety` 1.68.6 · `system/skills-security-check` 1.0.3 · `system/smart-message-autoreply` 1.10.8 · `system/wb-tool-governance` 1.23.25 · `system/wechat-desktop-claw-automatic-control` 1.1.2 · `system/win-native-app-automation` 1.3.2 · `system/windows-agent-workstation` 1.2.3 · `system/windows-automation` 1.1.0 · `system/windows-migrate-to-d-via-junction` 1.0.0 · `system/windows-ops-experience` 1.0.2 · `system/workbuddy-claw-wechat-send` 1.0.1 |
 | `writing/` | 17 | 写作 / 文档 / 去 AI 味 / 简历 / 采购 / 合同 / 供应链本科论文 | `writing/academic-deai-polish` 2.3.0 · `writing/academic-humanizer-zh` 1.0.1 · `writing/aigc-reduce` 1.0.3 · `writing/caigou-procurement` 2.15.2 · `writing/cangjie-skill` 2.5.4 · `writing/career-ops-resume` 1.0.0 · `writing/contract-clause-review` 1.0.0 · `writing/defensive-writing-audit` 1.1.1 · `writing/humanizer-zh` 1.7.0 · `writing/resume-ai-help` 2.1.0 · `writing/supply-chain-thesis-master` 1.8.0 · `writing/thesis-logic` 2.0.0 · `writing/visual-report-html` 1.5.4 · `writing/wb-content-origin` 1.1.0 · `writing/wb-doc-writing` 1.64.4 · `writing/wb-outreach` 1.3.0 · `writing/workplace-expression` 1.0.0 |
@@ -95,7 +95,7 @@
 | 2.8.0 | `engineering/multimodal-intelligence/SKILL.md` |
 | 1.28.0 | `engineering/pi-perception/SKILL.md` |
 | 1.3.1 | `engineering/to-tickets/SKILL.md` |
-| 1.89.0 | `engineering/vi-fact-verification/SKILL.md` |
+| 1.90.0 | `engineering/vi-fact-verification/SKILL.md` |
 | 1.287.11 | `engineering/wb-agent-evaluation/SKILL.md` |
 | 1.17.18 | `engineering/wb-agent-native-cli/SKILL.md` |
 | 2.607.4 | `engineering/wb-artifact-verification/SKILL.md` |
@@ -119,7 +119,7 @@
 | 1.19.2 | `engineering/wb-workspace-architecture/SKILL.md` |
 | 1.23.4 | `engineering/wb-xlsx-delivery/SKILL.md` |
 | 2.46.0 | `meta/agent-evolution/SKILL.md` |
-| 1.58.0 | `meta/di-decision-tradeoff/SKILL.md` |
+| 1.59.0 | `meta/di-decision-tradeoff/SKILL.md` |
 | 1.0.9 | `meta/doc-for-agents/SKILL.md` |
 | 1.22.13 | `meta/knowledge-governance/SKILL.md` |
 | 1.19.0 | `meta/mi-memory/SKILL.md` |
@@ -130,7 +130,7 @@
 | 1.0.0 | `meta/shendeng-psychology/SKILL.md` |
 | 1.15.18 | `meta/skill-hardline-and-curator/SKILL.md` |
 | 1.0.0 | `meta/thinking-model-router/SKILL.md` |
-| 2.27.0 | `meta/ti-critical-reasoning/SKILL.md` |
+| 2.28.0 | `meta/ti-critical-reasoning/SKILL.md` |
 | 1.1.0 | `media/image-processor/SKILL.md` |
 | 1.0.1 | `media/image-to-editable-pptx/SKILL.md` |
 | 1.11.0 | `media/pi-audio/SKILL.md` |
diff --git a/engineering/vi-fact-verification/SKILL.md b/engineering/vi-fact-verification/SKILL.md
index 053064f..da751e6 100644
--- a/engineering/vi-fact-verification/SKILL.md
+++ b/engineering/vi-fact-verification/SKILL.md
@@ -3,7 +3,7 @@ name: vi-fact-verification
 description: 核验事实、来源、数据与验收结论：按来源独立性分级并给出真/误导/夸大/缺证据/假判定。适用：核实论断是否成立、数据是否支撑结论或验收结果是否过关。不适用：代码/脚本生成物跑通测试（转 wb-artifact-verification）或学术参考文献 DOI 核查（转 citation-fabrication-guard）。
 module: VI
 modules: VI,EI
-version: 1.89.0
+version: 1.90.0
 ---
 
 # VI · 事实与结果验证（Verification Intelligence）
@@ -495,3 +495,5 @@ version: 1.89.0
 - 独点2：IntHout 2014 模拟（2–20 研究）：5% 水平 HKSJ 错误率最多翻倍、DL 可超 30%；689 个 Cochrane 元分析中 DL 显著 315 个，其中 25.1% 在 HKSJ 下不显著（反向仅 14 个），≤5 研究且样本量比>5 时更甚；Röver 2015 推荐 mKH，Langan 2018/19 推荐 REML τ² 且 HKSJ 覆盖 94–96%，但罕见事件 OR 可低至 85%；Jackson 2017 警告 HKSJ 可因 q<1 反而更窄、建议并报常规随机效应；Friede 2017：2 研究+异质性时 HKSJ/mKH CI 极宽不可判定。
 - 独点3：判据＝审随机效应元分析→核 k/τ²估计器/是否 test="knha"→用 metafor::rma(yi,vi,method="REML",test="knha") 复算→q<1 时并报 test="adhoc" 或 mKH→报合并效应、HKSJ CI、t/F、k、τ²/I²、估计器/变体及结论是否翻转；反模式＝DL/z 默认直接宣称显著、事后换方法、固定效应套 HKSJ、k=2 或罕见事件硬下结论；触发词：HKSJ、Hartung-Knapp、Sidik-Jonkman、Knapp-Hartung、mKH、knha、test="adhoc"、metafor、DerSimonian-Laird、REML、随机效应元分析、异质性方差、τ²不确定性。
 - 来源标注（2026-12-27）：https://pmc.ncbi.nlm.nih.gov/articles/PMC4015721/；https://arxiv.org/pdf/1508.01227；https://eprints.whiterose.ac.uk/134365/1/Langan_et_al_2018_Research_Synthesis_Methods.pdf；https://pmc.ncbi.nlm.nih.gov/articles/PMC5628734/；https://pmc.ncbi.nlm.nih.gov/articles/PMC5516158/；https://wviechtb.github.io/metafor/reference/misc-recs.html；https://www.jstatsoft.org/article/view/v036i03/v36i03.pdf；https://github.com/wviechtb/metafor ｜ 判重双键全库 `HKSJ`/`Hartung-Knapp` 0 命中；GitHub `Hartung Knapp` 6 仓/`metafor` 890 仓（wviechtb 327★）、`guido-s/meta` 107★；豆包自留地 0 落地
+
+## r1645C · 横向阅读 Lateral Reading 与 SIFT：先离开原站查来源、click restraint 克制点击（VI · 2026-12-27 实拉，10 站实拉含 GitHub 检索；全文 `references/r1645C_横向阅读LateralReading与SIFT.md`）
diff --git a/engineering/vi-fact-verification/references/knowledge-base.md b/engineering/vi-fact-verification/references/knowledge-base.md
index 08809fd..7c1f450 100644
--- a/engineering/vi-fact-verification/references/knowledge-base.md
+++ b/engineering/vi-fact-verification/references/knowledge-base.md
@@ -25,3 +25,5 @@
 ## r1641C · PET-PEESE：用精度效应检验选择 PET/PEESE，条件校正发表偏倚（正文见 `references/r1641C_PET-PEESE精度效应校正.md`；零丢失，保留路由不掉链）
 
 ## r1643C · HKSJ（Hartung–Knapp–Sidik–Jonkman）随机效应元分析：少研究改用 t_{k−1} 与异质性残差方差校正（正文见 `references/r1643C_HKSJ随机效应元分析.md`；零丢失，保留路由不掉链）
+
+## r1645C · 横向阅读 Lateral Reading 与 SIFT：先离开原站查来源、click restraint 克制点击（正文见 `references/r1645C_横向阅读LateralReading与SIFT.md`；零丢失，保留路由不掉链）
diff --git "a/engineering/vi-fact-verification/references/r1645C_\346\250\252\345\220\221\351\230\205\350\257\273LateralReading\344\270\216SIFT.md" "b/engineering/vi-fact-verification/references/r1645C_\346\250\252\345\220\221\351\230\205\350\257\273LateralReading\344\270\216SIFT.md"
new file mode 100644
index 0000000..7df6210
--- /dev/null
+++ "b/engineering/vi-fact-verification/references/r1645C_\346\250\252\345\220\221\351\230\205\350\257\273LateralReading\344\270\216SIFT.md"
@@ -0,0 +1,56 @@
+# r1645C · 横向阅读 Lateral Reading 与 SIFT：先离开原站查来源，用 click restraint 克制点击（VI · 2026-12-27 实拉）
+
+> 定位：面对不熟悉的网站/社交帖，先别在原页内做“看起来可不可信”的纵向评审；先开新标签查来源/机构/作者/说法的外部证据（lateral reading），并用 click restraint 先看搜索结果再决定点哪个。SIFT 把动作缩成 Stop→Investigate→Find→Trace 四步（V2；V3；V15）。
+> 相邻分工：§r1489A 确认偏误、§r1535A 三角互证、§r1624A Benford 数字异常检测。本条专管 web 来源与主张的快速外查流程/行为证据，不替代深度事实核验。
+
+## 一、定义与原始研究
+
+- **Wineburg & McGrew（2019）专家/新手研究（V2；V15；摘要片段见 V6）**：45 名受试者＝10 名 PhD 历史学家＋10 名职业 fact-checker＋25 名 Stanford 本科生；在 live web 上完成 source credibility 任务（如 AAP vs ACPeds 霸凌信息、教师任期诉讼金主、最低工资）。
+- **发现（V2；V15）**：fact-checker 最快、最准确；历史学家/学生多 **vertical reading**（留在原站看 logo、About、.org、参考文献），容易被 ACPeds 这类来源骗；fact-checker **lateral reading**：快速扫原站后打开多个新标签，先查“谁在背后/别人怎么说”，读得少但学得多。
+- **click restraint（V2；V15）**：fact-checker 花时间浏览搜索结果列表，先看 URL/摘要/排序，知道首条不一定最权威、排序受 SEO 影响，再选择点击；学生易乱点首条。
+- **SIFT（V3；V18；V19；V21；V22）**：Stop（先问我知道什么/我是不是被情绪推着）→ Investigate the source（快速查发布者/作者资质、动机、记录）→ Find better coverage（横向开新标签看其他可靠来源/是否被证伪）→ Trace claims, quotes, and media to the original context（回原始论文/报道/图片/视频语境，看原话是否支持被转述的结论）。核心是重建 context，不是“我觉得像不像真的”。
+- **Critical ignoring（V5）**：lateral reading 是“选择性忽略”的三策略之一（另两个为 self-nudging、do-not-feed-the-trolls）；对低质来源先不看原页、先去外部验证，避免把注意力预算浪费在错误来源；同时个人策略不能替代平台侧治理。
+
+## 二、证据强度与边界
+
+- **正面证据（V3）**：Caulfield & Wineburg 书摘称 13 项研究、近 10,000 名参与者（美/加/瑞典/英）；7 小时教学后 fact-checking 技巧使用增 6 倍、引用适当语境增 5 倍；30 秒的 context 搜索可改变判断。
+- **大规模课堂证据（V13）**：加拿大 CTRL-F，2,278 名中学生；教师配对子样本 316 vs 287 对照；994 人延迟后测；后测 lateral reading 偏好与使用高于对照、偏好-使用一致性增加、增益维持到延迟后测；效果随人口学特征变、不随实施差异变；干预前“偏好”很少转化为“使用”。
+- **负面/边界证据（V26）**：意大利高中生态化随机实验，2,288 人；视频约 19 分钟，三种干预（COR/认知偏差/接种）对识别科学错误信息的准确率均无显著提升（COR ATE 0.0279，95%CI −0.116~0.172，p=.747）；但自报采用 lateral reading/click restraint 者准确率更高（β=0.215，t=3.502；click restraint β=0.177，t=2.396），COR 有 5.2%[1.7%,10%] 的小中介；总效应仍不显著；课堂分心、参与差异与行为采纳比例不足会吞掉效果。
+- **推论**：短期一次视频/讲座≠技能；要练到搜索行为改变（开新标签、查来源、click restraint），并用观察行为/判断准确率验收，别只问“你觉得有用吗/更自信了吗”。V13 也显示偏好先于使用，需要教学把偏好变成行为。
+
+## 三、操作判据（事实核验时）
+
+1. **Stop**：先写下 claim＋来源＋我现在的情绪/第一印象；问“我对这个网站/账号/作者真的知道什么？”不知道就进第 2 步，别先把原页读完再评判（V3）。
+2. **Investigate source**：用新标签搜“组织/作者名＋身份/资助/争议/ownership”；优先独立第三方（官方记录、监管、行业报道、事实核查）；不要只看网站自述 About/logo/域名后缀（V2；V15）。
+3. **Find better coverage＋click restraint**：用关键短语加引号/日期搜；看 ≥2–3 个相互独立来源是否一致/反驳；先读搜索结果 URL＋摘要，别点第一条；区分“换汤不换药转载”与独立佐证；只有单一来源时标“仅一源”（V3；V18）。
+4. **Trace original**：点开原文链接/论文/报告/视频原片；核对原作者、日期、样本、原话、图片是否被裁剪/错配；对二手引述回到原始语境再判断（V3；V21；V22）。
+5. **决定核验深度**：熟悉且低风险来源可停；不熟悉/高争议/影响行动 → 多做来源外查和原始材料核对；无法外查就降级为“未核实/有限证据”，不要用页面专业外观补信心；不值得核验的低质内容别投入（critical ignoring，V5）。
+6. **教学/评估**：用真实网页任务测行为（是否开新标签、是否查来源、是否点首条、最终判断准确率），给即时反馈与重复练习；多次/7 小时教学优于一次性视频（V3；V13；V26）；记录自报与实测行为差异，别用“自信提升”当效果。
+
+## 四、常见误区
+
+- **把“网站看起来专业/是 .org”当可信**：这正是 V2/V15 中历史学家和学生被骗的线索；来源可信度要外部证据，不是网站自证。
+- **只做 vertical reading**：在原站内越读越能自圆其说，像“合理性分析”；先离开原站（V3）。
+- **只做“事实感觉判断”**：SIFT 的四步是行为，不是问自己“像不像真的”；先做移动再判断（V3）。
+- **把 lateral reading 当万能**：需要基本搜索技能（引号、关键词、来源评估）；V26 显示没有真正采纳行为时干预无效；高风险 claim 仍需原始材料/多源交叉。
+- **忽视注意力成本**：对明显低质的 clickbait/垃圾站，正确动作是不投入；但 critical ignoring 不取消平台责任（V5）。
+
+## 五、来源（2026-12-27 实拉均 HTTP 200；失败站未采信）
+
+- V2 Stanford GSE (2017-10-24). *Stanford scholars observe 'experts' to see how they evaluate the credibility of information online*（41,234B，`c05aa7bea5f8`）：https://ed.stanford.edu/news/stanford-scholars-observe-experts-see-how-they-evaluate-credibility-information-online
+- V3 Caulfield & Wineburg (2025). *Learning to Verify*（AFT 书摘；89,034B，`91cce67c790a`）：https://www.aft.org/ae/spring2025/caulfield_wineburg
+- V5 Kozyreva, Wineburg, Lewandowsky & Hertwig (2023). *Critical Ignoring as a Core Competence for Digital Citizens.* PMC7615324（162,866B，`c8ec547fddae`）：https://pmc.ncbi.nlm.nih.gov/articles/PMC7615324/
+- V13 Brodsky et al. (2023). *Instruction Increases Canadian Students' Preference for and Use of Lateral Reading Strategies to Fact-Check Online Information.* ERIC EJ1405236 PDF（486,967B，`4c692acbcd24`）：https://files.eric.ed.gov/fulltext/EJ1405236.pdf
+- V15 Harvard GSE (2018). *From Digital Native to Digital Expert*（422,032B，`a79b55c32271`）：https://www.gse.harvard.edu/ideas/usable-knowledge/18/06/digital-native-digital-expert
+- V18 LibreTexts. *Four Moves and a Habit*（150,490B，`ef1fbf99c8d2`）：https://human.libretexts.org/Bookshelves/Philosophy/A_Dam_Good_Argument_(Delf_Drummond_and_Kelly_Eds.)/04%3A_Working_with_Sources/4.07%3A_Four_Moves_and_a_Habit
+- V19 UNLV Libraries. *Evaluating Sources: The SIFT Method*（PDF；325,029B，`1249b15c8bfd`）：https://www.unlv.edu/sites/default/files/media/document/2026-12/Sources-The-SIFT-Method.pdf
+- V21 LSU LibGuides. *SIFT Method*（34,888B，`3b3457ed8564`）：https://guides.lib.lsu.edu/ENG1001/SIFT
+- V22 SNHU Library. *What is SIFT?*（89,953B，`7006af184e6e`）：https://libanswers.snhu.edu/faq/398592
+- V26 *The impact of interventions against science disinformation in high school students*（PMC12488950；207,144B，`95f705e2d0f3`）：https://pmc.ncbi.nlm.nih.gov/articles/PMC12488950/
+- GitHub 检索：`lateral reading fact checking`＝0 仓、`SIFT fact checking`＝9 仓（多为 0–2★ agent/tool 仓，无成熟教学/评测实现）；本地仓 0 同题专节。
+
+## 六、判重与落地
+
+- 写前全库（7,989 个文本文件；近 3 日豆包/WB 126 份留痕）双键 `lateral reading`＝0、`click restraint`＝0；旁查 `SIFT method`＝0、`vertical reading`＝0、`横向阅读`＝0；`CRAAP` 3 命中为旧信息源评估清单，不作为本条独点。
+- **提升层**：模型（来源可信度分流）/ 工作流（SIFT 四步外查单）/ 可复用 Skill（核验操作卡）。
+- **触发词**：lateral reading、横向阅读、click restraint、点击克制、SIFT、Stop-Investigate-Find-Trace、fact-checking、source credibility、vertical reading、source evaluation、CRAAP、critical ignoring、信息素养、事实核查、来源核实。
diff --git "a/memory/co-learn/doubao/2026-12-27/2026-12-27_\345\255\246\344\271\240\350\275\256r1645_\344\270\211\350\275\256\345\256\236\346\213\211_TI_DI_VI_OR\351\235\236\346\212\230\345\217\240\346\200\247\344\270\216CBC\350\201\224\345\220\210\345\210\206\346\236\220\344\270\216\346\250\252\345\220\221\351\230\205\350\257\273SIFT.md" "b/memory/co-learn/doubao/2026-12-27/2026-12-27_\345\255\246\344\271\240\350\275\256r1645_\344\270\211\350\275\256\345\256\236\346\213\211_TI_DI_VI_OR\351\235\236\346\212\230\345\217\240\346\200\247\344\270\216CBC\350\201\224\345\220\210\345\210\206\346\236\220\344\270\216\346\250\252\345\220\221\351\230\205\350\257\273SIFT.md"
new file mode 100644
index 0000000..07b4a35
--- /dev/null
+++ "b/memory/co-learn/doubao/2026-12-27/2026-12-27_\345\255\246\344\271\240\350\275\256r1645_\344\270\211\350\275\256\345\256\236\346\213\211_TI_DI_VI_OR\351\235\236\346\212\230\345\217\240\346\200\247\344\270\216CBC\350\201\224\345\220\210\345\210\206\346\236\220\344\270\216\346\250\252\345\220\221\351\230\205\350\257\273SIFT.md"
@@ -0,0 +1,196 @@
+# 2026-12-27 学习轮 r1645｜三轮实拉｜TI / DI / VI｜OR 非折叠性 · CBC 联合分析 · 横向阅读与 SIFT
+
+> 轮号：**r1645**（上一轮 r1644，2026-12-27；本轮 = r1644+1）。环境：云主机 `vm`。仓库：`/home/user/Doubao/chats/auto-learn/AI-Skills`，HEAD 起始 `f529242`（`main` 已含 r1644，领先 `origin/main`）。
+> 同步：本地仓已存在，先 `git pull --ff-only origin main` 返回 Already up to date（未强推、未改写历史）；未再 `clone`。
+> 预读：已依次读仓库根 `00_做前预读_共学三方纪律.md`（AFSS v1.0/判重 0/机检/提交纪律）、`memory/co-learn/doubao/00_做前预读_指针.md`、`00_DeepLearningAI每日学习规则.md`、`memory/co-learn/doubao/00_换号继承_先读我.md`，并读继承包落地指针与最新留痕 `memory/co-learn/doubao/2026-12-27/2026-12-27_学习轮r1644_*.md`。
+> 轮转：固定顺序 `TI→DI→EI→VI→RI→MI→KI（论文域排除）→CI→OI→PI→SI→AI→PDI`。上一轮 r1644 使用 `EI / RI / MI`；从顺序头取“最近一轮未用到”的下一组 3 个模块 = **TI / DI / VI**（与 r1643 同组；r1644 的 EI/RI/MI 不重复）。
+
+## 一、判重基线（写前）
+
+- 全库扫描：`git grep -I -i -l` 覆盖 **7,989** 个文本文件；近 3 日（2026-12-25/26/27）豆包 + workbuddy 留痕共 **126** 份（doubao 73/29/14；workbuddy 0/10/0；WB 近 3 日无新增“不落地判非清单”）。
+- **双键 0 命中（写前）**：
+  - TI：`noncollapsibility` = 0；`non-collapsibility` = 0。
+  - DI：`choice-based conjoint` = 0；`part-worth` = 0。
+  - VI：`lateral reading` = 0；`click restraint` = 0。
+- 旁查：`collapsibility` 0、`proximal causal` 0、`非折叠性` 0；`conjoint` 0、`discrete choice experiment` 0、`离散选择实验` 0；`SIFT method` 0、`vertical reading` 0、`横向阅读` 0；`CRAAP` 3（旧信息源评估清单，非本条独点）；`CBC` 70（同形缩写，弃用为判重键）。
+- 旧点边界：r1637A Lord 悖论、r1635A 表2 谬误、r1643A sensemakr、r1634A BWM、r1643B SMAA、r1625A Even Swaps、r1489A 确认偏误、r1535A 三角互证、r1624A Benford 均与本次三条不同题；见 `r1645_sources/dedup_before.txt`。
+- 近 3 日轮次：r1641 TI/DI/VI、r1642 EI/RI/MI、r1643 TI/DI/VI、r1644 EI/RI/MI；本轮 r1645 = TI/DI/VI（延续已确认的“取上轮未用”轮转）。
+
+## 二、信源实拉总表（逐站 URL / HTTP / 字节 / SHA1 前 12 位）
+
+- 本轮共 **76** 条抓取记录（web 65 + GitHub Search 6 + repo API 5）：**HTTP 200×44**、403×13、503×14、203×2、000×2、404×1。采用 **42** 条（34 条页面/PDF + 6 条 GitHub Search + 2 条 repo API，全部 HTTP 200）；其余 34 条失败/弃用单列 §七。
+- 原始响应 `.bin`、解析文本 `.txt` 与 TSV 均在 `~/Doubao/chats/auto-learn/r1645_sources/`（`fetch_web.tsv` 41 条、`fetch_web2.tsv` 24 条、`gh_search.tsv` 6 条、`gh_repos.tsv` 5 条）。SHA1-12 为响应原始字节 SHA1 前 12 位。
+
+### TI · OR/HR 非折叠性 Noncollapsibility（11 条）
+
+| ID | URL | HTTP | 字节 | SHA1-12 | 采用内容/判读 |
+|---|---|---:|---:|---|---|
+| T3 | https://pmc.ncbi.nlm.nih.gov/articles/PMC6322247/ | 200 | 151050 | `ddb3824a9630` | Huitfeldt 2019 PMC6322247：非折叠性≠混杂；随机试验反例 25% 男/75% 女，两层因果 OR 均 3、整体因果 OR 2.83（任意加权平均层 OR=3，无权重可折叠）；RR 标准化 .25/.667→.428；CCF 定义 |
+| T7 | https://cameronpatrick.com/post/2023/07/logit-rd-rr/ | 200 | 163245 | `4876be21f4c0` | Patrick 2023：RCT 未调整 OR 0.73→调整后 0.67（p .074→.045）；边际 RD/OR 与 marginaleffects，说明非折叠性可改变 OR 与显著性 |
+| T8 | https://rpsychologist.com/odds-ratio | 200 | 240612 | `701d0637d16e` | R Psychologist：severity 分层条件 OR=3.00 vs 边际 2.33；RD/RR 为分层加权平均、OR 不是；同一 OR 随基线风险→不同 RD/RR |
+| T9 | https://ftp.cs.ucla.edu/pub/stat_ser/r369.pdf | 200 | 161765 | `94e43040d11e` | Greenland & Pearl 2011 R-369r5：图模型/CCF collapsibility 框架；OR/HR 非折叠、RD/RR 可折叠的链接函数解释 |
+| T12 | https://www.cambridge.org/core/journals/research-synthesis-methods/article/effect-modification-and-noncollapsibility-together-may-lead-to-conflicting-treatment-decisions-a-review-of-marginal-and-conditional-estimands-and-recommendations-for-decisionmaking/0008B92A12D5D0533468ADEE07E3BDEF | 200 | 2001402 | `e2c9cc778eda` | Phillippo 2025 RSM 16(2)：效应修饰+非折叠性可致条件/边际排名冲突；例条件选 B（d=-4 vs -3）、边际选 C（Δ=-2.36 vs -2.49），75% 人群 B 更好；建议并报/冲突分层 |
+| T14 | https://github.com/vincentarelbundock/marginaleffects | 200 | 219042 | `94d6f00613fe` | marginaleffects GitHub ★662；预测/斜率/边际均值/比较的 R 实现（g-computation 工具） |
+| T15 | https://raw.githubusercontent.com/vincentarelbundock/marginaleffects/main/README.md | 200 | 1151 | `374b272ea7dc` | marginaleffects README（1,151B） |
+| T16 | https://pmc.ncbi.nlm.nih.gov/articles/PMC8259440/ | 200 | 200178 | `2d2751d67449` | Schuster 2021 BMC Med Res Methodol 21:136：10% change-in-estimate 模拟；未调整/多变量/IPW 是不同 estimand；仅预测结局协变量也会改 OR；建议用 IPW/设计期定混杂 |
+| T17 | https://pmc.ncbi.nlm.nih.gov/articles/PMC9014627/ | 200 | 237221 | `bc86d864b31a` | Morris 2022 Trials：RCT 协变量调整实操；两层各 20 人表 2 例：层内 OR 均 9、合并边际 5.4；A 层×3→边际 6 |
+| T18 | https://pmc.ncbi.nlm.nih.gov/articles/PMC8530151/ | 200 | 154297 | `08f1102dab98` | Whitcomb & Naimi 2021 Am J Epidemiol：非折叠性定义/量化；RR 在效应修饰/层间不等时也非完全可折叠；先查效应修饰 |
+| T19 | https://pmc.ncbi.nlm.nih.gov/articles/PMC7986756/ | 200 | 424740 | `18ded92c0e41` | Daniel, Zhang & Farewell 2021 Biometrical J 63(3)：conditional≠adjusted；非折叠非偏倚；不同协变量集 OR 不可比；RD/RR 可折叠；SE 不能跨 estimand 比 |
+
+### DI · 选择型联合分析 CBC（13 条）
+
+| ID | URL | HTTP | 字节 | SHA1-12 | 采用内容/判读 |
+|---|---|---:|---:|---|---|
+| D1 | https://sawtoothsoftware.com/help/lighthouse-studio/manual/what-is-choice-based-conjoint.html | 200 | 66837 | `86367c1a6299` | Sawtooth CBC 定义：每 task 3–6 concepts、典型 10 tasks；level balance+near orthogonality；None；CBC 信息多/data sparse/单选择不告诉距离 |
+| D2 | https://sawtoothsoftware.com/conjoint-analysis | 200 | 164741 | `5b3c5aa67c27` | Sawtooth conjoint 概览：常见 8–20 choice tasks；part-worth 仅同属性可比；attribute importance 公式/和为 100%；市场模拟器 |
+| D3 | https://sawtoothsoftware.com/help/lighthouse-studio/manual/cbc-tutorial.html | 200 | 312321 | `7679802b54c6` | Sawtooth CBC Tutorial：choice task 构造、fixed holdout、repeat task、random design 操作 |
+| D5 | https://content.sawtoothsoftware.com/assets/0891a76f-93d3-4838-a38d-8ac0a2cda519 | 200 | 356391 | `c98a88e5a43e` | Sawtooth CBC advanced design PDF：base 10 attrs/15 levels、advanced 100；Green & Srinivasan 约 6 attr 上限；prohibited pairs |
+| D6 | https://content.sawtoothsoftware.com/assets/dd3f6a38-285f-441f-a88c-678d7c8aaffb | 200 | 314509 | `8c034a432247` | Orme Sample Size PDF：nta/c≥500；500 为最低线、主效应宜≥1000 次/水平；常见 150–1,200；每组 200；4 组 800；探索 30–60 |
+| D8 | https://sprig.com/guides/how-to-run-conjoint-analysis | 200 | 117316 | `e62bd1a40d44` | Sprig guide：3–6 attrs×3–5 levels；Murphy 2005 hypothetical/actual ratio≈1.35；price coeff≠WTP；None 误读；样本量例 56 人 |
+| D9 | https://www.qualtrics.com/support/conjoint-project/getting-started-conjoints/getting-started-choice-based/conjoint-analysis-white-paper/ | 200 | 87643 | `96629435acdb` | Qualtrics white paper：传统 2–8 features×2–7 levels；随机设计/公式；prohibited pairs 例 |
+| D10 | https://cran.r-project.org/web/packages/cregg/index.html | 200 | 1168 | `6828c336343b` | CRAN cregg 包页（1,168B） |
+| D11 | https://github.com/leeper/cregg | 200 | 294886 | `912fd3062275` | GitHub leeper/cregg ★51（AMCE/MM 联合分析 R 包） |
+| D12 | https://raw.githubusercontent.com/leeper/cregg/master/README.md | 200 | 10595 | `15f55501e04f` | cregg README（10,595B） |
+| D13 | https://cran.r-project.org/web/packages/support.CEs/index.html | 200 | 6594 | `3512d528a7a7` | CRAN support.CEs 包页（支持 DCE 设计/估计） |
+| D16 | https://findresearcher.sdu.dk/ws/files/142858968/A_User_s_Guide_to_the_Galaxy_of_Conjoint_Analysis_and_Compositional_Preference_Measurement.pdf | 200 | 420908 | `6601a555acbb` | SDU conjoint guide PDF：CBC 占 82%（Sawtooth 2016）；Green & Srinivasan 6 属性上限；组成式偏好测量 |
+| D18 | https://cran.r-project.org/web/packages/support.CEs/support.CEs.pdf | 200 | 185892 | `c04ef1357bf5` | support.CEs 手册 PDF（185,892B） |
+
+### VI · 横向阅读 Lateral Reading 与 SIFT（10 条）
+
+| ID | URL | HTTP | 字节 | SHA1-12 | 采用内容/判读 |
+|---|---|---:|---:|---|---|
+| V2 | https://ed.stanford.edu/news/stanford-scholars-observe-experts-see-how-they-evaluate-credibility-information-online | 200 | 41234 | `c05aa7bea5f8` | Stanford GSE 2017-10-24：45 人（10 历史学家/10 fact-checker/25 本科生）；fact-checker 最快最准；click restraint；lateral reading |
+| V3 | https://www.aft.org/ae/spring2025/caulfield_wineburg | 200 | 89034 | `91cce67c790a` | AFT 2025 Caulfield & Wineburg：SIFT 四步；13 研究近 10,000 人；7 小时教学→技巧使用×6/适当语境×5；30 秒 context |
+| V5 | https://pmc.ncbi.nlm.nih.gov/articles/PMC7615324/ | 200 | 162866 | `c8ec547fddae` | Kozyreva et al 2023 PMC7615324：critical ignoring 三策略；lateral reading 是其一；个人策略 vs 平台责任 |
+| V13 | https://files.eric.ed.gov/fulltext/EJ1405236.pdf | 200 | 486967 | `4c692acbcd24` | Brodsky et al ERIC EJ1405236：CTRL-F N=2,278；配对 316 vs 287；延迟 994；偏好/使用↑、一致性↑、增益维持；人口学差异 |
+| V15 | https://www.gse.harvard.edu/ideas/usable-knowledge/18/06/digital-native-digital-expert | 200 | 422032 | `a79b55c32271` | Harvard GSE 2018：fact-checker 横向阅读+click restraint；花时间看搜索结果顺序；vertical reading 陷阱；数字原住民≠专家 |
+| V18 | https://human.libretexts.org/Bookshelves/Philosophy/A_Dam_Good_Argument_(Delf_Drummond_and_Kelly_Eds.)/04%3A_Working_with_Sources/4.07%3A_Four_Moves_and_a_Habit | 200 | 150490 | `ef1fbf99c8d2` | LibreTexts《Four Moves and a Habit》：SIFT/Stop-Investigate-Find-Trace、lateral reading 教学定义 |
+| V19 | https://www.unlv.edu/sites/default/files/media/document/2026-12/Sources-The-SIFT-Method.pdf | 200 | 325029 | `1249b15c8bfd` | UNLV SIFT PDF（教学卡；6 行短文本） |
+| V21 | https://guides.lib.lsu.edu/ENG1001/SIFT | 200 | 34888 | `3b3457ed8564` | LSU LibGuides SIFT：步骤与检索示例 |
+| V22 | https://libanswers.snhu.edu/faq/398592 | 200 | 89953 | `7006af184e6e` | SNHU FAQ：SIFT 说明 |
+| V26 | https://pmc.ncbi.nlm.nih.gov/articles/PMC12488950/ | 200 | 207144 | `95f705e2d0f3` | PMC12488950：意大利高中 N=2,288；COR 视频总准确率效应不显著（ATE .0279 [−.116,.172], p=.747）；自报 lateral β=.215、click β=.177；中介 5.2%/4%；总效应 n.s. |
+
+
+### GitHub 找同类（Search API + 仓库元数据）
+
+| ID | 查询/URL | HTTP | 字节 | SHA1-12 | 结果 |
+|---|---|---:|---:|---|---|
+| G1 | noncollapsibility odds ratio — https://api.github.com/search/repositories?q=noncollapsibility%20odds%20ratio&sort=stars&order=desc&per_page=5 | 200 | 55 | `119407a3b745` | `noncollapsibility odds ratio`：total_count=0；无同题仓 |
+| G2 | choice-based conjoint — https://api.github.com/search/repositories?q=choice-based%20conjoint&sort=stars&order=desc&per_page=5 | 200 | 28101 | `a332010f4629` | `choice-based conjoint`：total_count=77；top `choicery/ConjointHB.jl`★24 MIT、`marcotav/choice-based-conjoint`★13、`jhelvy/cbcTools`★11、`jhelvy/formr4conjoint`★10 |
+| G3 | conjoint analysis R — https://api.github.com/search/repositories?q=conjoint%20analysis%20R&sort=stars&order=desc&per_page=5 | 200 | 29887 | `0815fc41dbd6` | `conjoint analysis R`：total_count=83；top `yhoriuchi/projoint`★26、`MarcLinderGit/hb_lighthouse_report_in_R`★5、`ninohardt/echoice2`★2 |
+| G4 | lateral reading fact checking — https://api.github.com/search/repositories?q=lateral%20reading%20fact%20checking&sort=stars&order=desc&per_page=5 | 200 | 55 | `119407a3b745` | `lateral reading fact checking`：total_count=0；无同题仓 |
+| G5 | SIFT fact checking — https://api.github.com/search/repositories?q=SIFT%20fact%20checking&sort=stars&order=desc&per_page=5 | 200 | 26700 | `ab887389a5ad` | `SIFT fact checking`：total_count=9；top `onezion12344/double-check-agent`★2、`hmzainjamil/fact-check-skill`★1（均 0–2★ agent 仓，非成熟教学/评测实现） |
+| G6 | noncollapsibility — https://api.github.com/search/repositories?q=noncollapsibility&sort=stars&order=desc&per_page=5 | 200 | 55 | `119407a3b745` | `noncollapsibility`：total_count=0；无同题仓 |
+
+| ID | repo | HTTP | 字节 | SHA1-12 | 仓库元数据 |
+|---|---|---:|---:|---|---|
+| GR1 | vincentarelbundock/marginaleffects — https://api.github.com/repos/vincentarelbundock/marginaleffects | 200 | 6214 | `5efdd9f105c8` | `vincentarelbundock/marginaleffects` ★662 forks=72；R 包的预测/斜率/边际均值/比较实现（TI 工具同类） |
+| GR2 | leeper/cregg — https://api.github.com/repos/leeper/cregg | 200 | 4928 | `c3817cdefb75` | `leeper/cregg` ★51 forks=8；联合分析 AMCE/MM R 包（DI 外部同类） |
+| GR3 | choicery/ConjointHB.jl — https://api.github.com/repos/choicery/ConjointHB.jl | 403 | 280 | `4ed94058427c` | API 403 rate limit（未采信） |
+| GR4 | jhelvy/cbcTools — https://api.github.com/repos/jhelvy/cbcTools | 403 | 281 | `c0a17d4944e8` | API 403 rate limit（未采信） |
+| GR5 | yhoriuchi/projoint — https://api.github.com/repos/yhoriuchi/projoint | 403 | 280 | `94bf9c229d4b` | API 403 rate limit（未采信） |
+
+**GitHub 检索结论**：
+- TI：`noncollapsibility` 两种查询均 0 仓；同题工程实现集中在 `marginaleffects`（★662；边际化/标准化/比较工具），没有专门的 noncollapsibility 教材仓，支持“本地技能缺此专节”的判定。
+- DI：`choice-based conjoint` 77 仓、`conjoint analysis R` 83 仓；`choicery/ConjointHB.jl`（★24 MIT）、`yhoriuchi/projoint`（★26）、`jhelvy/cbcTools`（★11）、`leeper/cregg`（★51）证明该方法是成熟工具，但本地仓此前 0 同题专节；本轮以 Sawtooth/D8 原始教材 + R 包同一手为依据落地。
+- VI：`lateral reading fact checking` 0 仓；`SIFT fact checking` 9 仓最高仅 ★2（多为 agent 工具仓，无成熟教学/评测实现）；同题研究在 PMC/ERIC/大学指南，检查后仍判“本地 VI 此前无 lateral reading/SIFT 专节”。
+- 限流：repo API 前 2 次 200、后 3 次 403（GitHub core rate limit，未重试）；Search API 6 次全部 200。
+
+## 三、深挖来源与核验（关键数值/机制）
+
+### TI · 非折叠性（r1645A）
+- **无混杂也发生**：T17 表 2 的 40 人两层（strata）RCT：A 层对照死亡 5/5、治疗 9/1；B 层对照 1/9、治疗 9/1；A、B 各自条件 OR 都＝9；合并 2×2 表边际 OR＝5.4。治疗在层内随机平衡、log OR 无效应修饰；若 A 层样本×3，条件 OR 仍 9、边际 OR 变 6，说明边际 OR 依赖层权重（T17）。
+- **“校正后 OR 变了”不等于混杂**：T16 的单变量→多变量→IPW 模拟表明三者是不同 estimand；仅预测结局的协变量也会改 OR；所谓 10% change-in-estimate 可高估/低估混杂、甚至假报混杂。T7 的 RCT 例中未调整 OR 0.73（95%CI .51–1.03，p=.074）→ 校正后 0.67（.45–.99，p=.045），变化可来自非折叠性。
+- **机制与度量边界**：T19 指出 `conditional` 与 `adjusted` 不应等同；logit 链接非线性/凹使 OR 边际化向 1，RD/RR 的 identity/log CCF 可折叠；Cox HR 也非折叠（T18/T19）。T18 补充 RR 在层间效应异质时也“非完全可折叠”，先查 effect modification。
+- **决策冲突**：T12（Res Synth Methods 2025;16(2)）worked example：条件效应 `d_AB=-4`、`d_AC=-3` 选 B；边际 `Δ_AB=-2.36`、`Δ_AC=-2.49` 选 C（C 总体平均事件概率 0.077 vs B 0.087）；但 75% 个体在 B 上更好。建议并报条件/边际、冲突则按少数效应修饰因子分层决策。
+- **可操作**：先写 estimand → 识别 OR/HR 非折叠 → 校正前后 OR 变化拆混杂/非折叠/抽样 → 要总体效应用 g-computation/IPW 标准化报边际 OR＋RD/RR；不要用同一模型系数变化判混杂。
+
+### DI · 联合分析 CBC（r1645B）
+- **任务/设计**：D1 称每个 choice task 一般 3–6 个完整 concepts、典型约 10 tasks；D2 称常见 8–20 tasks；D8 建议 3–6 属性×3–5 水平。Sawtooth 采用 level balance + near orthogonality 的 careful random design（不是随手随机），可加 None；fixed holdout 检验预测（D1/D3/D9）。D9 列 prohibited pairs 例（Amazon Echo＋Google Assistant）。
+- **输出**：MNL/HB 得 part-worth（HB 是常用金标准）；utility 只可同属性内比较（D2）；attribute importance＝该属性 part-worth range ÷ 各属性 range 之和×100%，受所设 level range 影响，不可跨研究横比（D2/D8）。D8 称 simulation share 必须含 None，且只是配置集内相对份额，非绝对需求预测。
+- **样本量**：D6（Orme）与 D8 都引 Johnson/Orme 规则 `nta/c ≥ 500`（a 不含 none；主效应 c＝最大属性水平数；两两交互 c＝最大乘积）。D8 例：水平 4/3/3/3、3 选/task、12 tasks → 56 人。D6：500 是最低值不是目标；主效应水平宜 ≥1,000 次；常见 150–1,200；每组 ≥200；4 组≥800；探索 30–60；D8 建议先用 de Bekker-Grob 2015 的 DCE 功效法算最小效应。
+- **边界**：stated≠revealed；D8 引 Murphy et al 2005 的 contingent valuation 元分析 median hypothetical/actual ratio≈1.35 且右偏，最坏于不熟悉/社会赞许/无预算约束；价格系数只在测试价格范围有效，不是 WTP 曲线；D5 说 Sawtooth 10 属性/15 水平（advanced 100）超过上限，D5 引 Green & Srinivasan 约 6 属性。
+- **工具**：R `cregg`（★51，AMCE/MM）、`support.CEs`（DCE 设计/估计）；外部同类还有 `ConjointHB.jl`、`projoint`、`cbcTools`。
+- **本地落盘**：`meta/di-decision-tradeoff` v1.59.0（361 行，≤500），新 reference 56 行，KB 路由 1 条，module-memory +3 条。
+
+### VI · 横向阅读与 SIFT（r1645C）
+- **原始研究**：V2/V15 的 Wineburg & McGrew 研究：45 人（10 历史学家、10 职业 fact-checker、25 Stanford 本科生）；对 AAP vs ACPeds 等真实网页任务，fact-checker 最快/最准，历史学家与学生多 vertical reading 并被 .org/专业外观骗；fact-checker 读得少但学得多，并做 click restraint（先看搜索结果列表再点）。V6 的 TCRecord 页 200 但正文是 SEO 垃圾，弃用；以 V2/V15/V13 实抓正文为准。
+- **SIFT 四步**：Stop / Investigate the source / Find better coverage / Trace claims, quotes, and media to original context（V3/V18/V19/V21/V22）；核心是横向开新标签重建 context，而非只看原站自证。
+- **正面证据**：V3 称 13 项研究、近 10,000 名参与者（美/加/瑞典/英）、7 小时教学后 fact-checking 技巧使用×6、适当语境引用×5；30 秒 context 搜索可改变判断。V13 加拿大 CTRL-F N=2,278 中学生；配对子样本 316 vs 287、延迟后测 994；lateral reading 偏好/使用与一致性提升、增益维持至延迟后测；效果随人口学特征而非实施差异变化。
+- **反例/边界**：V26 意大利 N=2,288 高中生态化随机实验：约 19 分钟 COR 视频对识别科学错误信息的准确率总效应不显著（ATE=.0279，95%CI −.116~.172，p=.747）；但自报 lateral reading（β=.215，t=3.502）与 click restraint（β=.177，t=2.396）者更准；COR 通过两行为的中介仅 5.2%[1.7%,10%]/4%[0.8%,8%]，总效应不显著。结论：一次视频不足以改变行为，需多次练习/行为验收。
+- **Critical ignoring（V5）**：三策略 self-nudging、lateral reading、do-not-feed-the-trolls；对低质内容不投入注意力，但个人策略不能代替平台治理。
+- **本地落盘**：`engineering/vi-fact-verification` v1.90.0（499 行，≤500），新 reference 56 行，KB 路由 1 条，module-memory +3 条。
+
+## 四、本轮独点（每模块 1 个真独点 + 3 个可用判据要点）
+
+- **TI r1645A｜OR/HR 非折叠性 Noncollapsibility**：OR/HR 的条件估计与边际估计是不同 estimand；无混杂/无效应修饰/随机化平衡也可出现（T17：层内 OR=9 vs 合并 5.4；T8：3.00 vs 2.33）；校正前后 OR 变化不能直接当混杂（T16/T7）；决策排名可冲突（T12：条件选 B、边际选 C，75% 个体 B 更好）。**提升层**：模型/工作流/可复用 Skill。**触发词**：`noncollapsibility`、`non-collapsibility`、`非折叠性`、`conditional estimand`、`marginal estimand`、`change-in-estimate`、`边际 OR`、`条件 OR`。
+- **DI r1645B｜选择型联合分析 Choice-Based Conjoint**：用被迫取舍的 choice task 分解 part-worth；3–6 属性×3–5 水平、8–20 tasks/3–6 concepts、level balance＋near orthogonality、None、fixed holdout；importance 由 part-worth range 占比而来且依赖水平范围；样本量 `nta/c≥500` 下限（500 最低、宜 1,000/水平、150–1,200、每组 200、4 组 800）；stated 非 revealed，价格系数≠WTP。**提升层**：工具/工作流/可复用 Skill。**触发词**：`choice-based conjoint`、`CBC`、`联合分析`、`part-worth`、`attribute importance`、`discrete choice experiment`、`DCE`、`nta/c`。
+- **VI r1645C｜横向阅读 Lateral Reading 与 SIFT**：先离开原站查作者/机构/其他来源（lateral reading），用 click restraint 先看搜索结果列表再点；SIFT 四步 Stop→Investigate→Find→Trace 回原始语境；45 人原始研究显示 fact-checker 最快最准、学生/历史学家易被 vertical reading 骗；证据边界：V3 正面汇总 vs V26 2,288 人 COR 视频总效应不显著、仅自报行为有中介 5.2%；验收看行为与准确率，不看自信。**提升层**：模型/工作流/可复用 Skill。**触发词**：`lateral reading`、`横向阅读`、`click restraint`、`点击克制`、`SIFT`、`fact-checking`、`source credibility`、`critical ignoring`。
+
+## 五、落盘清单（精确本轮回改）
+
+| 文件 | 变更 |
+|---|---|
+| `meta/ti-critical-reasoning/references/r1645A_OR非折叠性Noncollapsibility.md` | 新增（54 行，AFSS v1.0；11 个 HTTP 200 来源 + GitHub 检索） |
+| `meta/ti-critical-reasoning/SKILL.md` | v2.27.0 → v2.28.0；尾部追加 1 行路由；498 行（≤500） |
+| `meta/ti-critical-reasoning/references/knowledge-base.md` | 追加 1 条 KB 路由 |
+| `module-memory/TI/MEMORY.md` | 追加 3 条独点行（176 行） |
+| `meta/di-decision-tradeoff/references/r1645B_选择型联合分析ChoiceBasedConjoint.md` | 新增（56 行；13 个 HTTP 200 来源 + GitHub 检索） |
+| `meta/di-decision-tradeoff/SKILL.md` | v1.58.0 → v1.59.0；尾部追加路由＋3 条摘要＋来源行；361 行（≤500） |
+| `meta/di-decision-tradeoff/references/knowledge-base.md` | 追加 1 条 KB 路由 |
+| `module-memory/DI/MEMORY.md` | 追加 3 条独点行（216 行） |
+| `engineering/vi-fact-verification/references/r1645C_横向阅读LateralReading与SIFT.md` | 新增（56 行；10 个 HTTP 200 来源 + GitHub 检索） |
+| `engineering/vi-fact-verification/SKILL.md` | v1.89.0 → v1.90.0；尾部追加 1 行路由；499 行（≤500） |
+| `engineering/vi-fact-verification/references/knowledge-base.md` | 追加 1 条 KB 路由 |
+| `module-memory/VI/MEMORY.md` | 追加 3 条独点行（317 行） |
+| 根表 3 张（`module-memory/00_技能分类总表.md`、`00_总目录_所有AI入口.md`、`00_做前预读_共学三方纪律.md`） | 由 `module_classify.py --fix` + `verify_skill_index.py --fix` 同步版本/索引 |
+
+## 六、收尾机检（三项缺一不许 commit）
+
+- `python3 _tools/skill_gap_audit.py`：**exit 0**，126 个 SKILL.md，硬缺口 0，软告警 0；通过 frontmatter / name / description / 本地引用 / 重复标题 / KB 同步。
+- `python3 _tools/module_classify.py --check`：**exit 0**，十三模块分类一致，13 模块主标签 126 个 / 全库 126 个 SKILL.md。
+- `python3 _tools/verify_skill_index.py`：**exit 0**，磁盘 126 技能，§3/§4/附录C 各 126 条，版本不符 0、差异 0；集合/版本/三表互账/8 类归档/description/旧路径全部 [OK]。
+- 附加：`python3 _tools/two_layer_audit.py` 全量 7150 个 md，已拆自洽 53，HARD 0 / WARN 0（exit 0）；`--staged` 增量扫描 7150 md、已拆自洽 2，HARD 0 / WARN 0（exit 0）；`git diff --cached --check` exit 0（无空白错误）。
+- 结论：三项门禁＋两层索引审计＋staged diff check **全通过**；本轮 commit 记录见下。
+
+## 七、失败/弃用记录（34 条，不含已采用 42 条）
+
+| ID | URL | HTTP | 字节 | SHA1-12 | 处置 |
+|---|---|---:|---:|---|---|
+| T1 | https://pubmed.ncbi.nlm.nih.gov/33314251/ | 203 | 5590 | `89a849908aa5` | PubMed 203 challenge 页（仅 5,590B/157 字），弃用；改用 PMC 版 |
+| T2 | https://onlinelibrary.wiley.com/doi/full/10.1002/bimj.201900297 | 403 | 5359 | `7e3abe045493` | WAF/出版商 403（付费墙/自保护），弃用或用替代镜像 |
+| T4 | https://academic.oup.com/aje/advance-article-pdf/doi/10.1093/aje/kwaa267/36677472/kwaa267.pdf | 403 | 5447 | `1d1a434a7d0a` | WAF/出版商 403（付费墙/自保护），弃用或用替代镜像 |
+| T5 | https://bmcmedresmethodol.biomedcentral.com/articles/10.1186/s12874-021-01316-8 | 503 | 8738 | `a8ce89cca470` | 站点 503/Cloudflare 拒连，弃用（有替代则用替代） |
+| T6 | https://trialsjournal.biomedcentral.com/articles/10.1186/s13063-022-06097-z | 503 | 8739 | `a3bb9e06c583` | 站点 503/Cloudflare 拒连，弃用（有替代则用替代） |
+| T10 | http://jakewestfall.org/misc/pang2013.pdf | 503 | 95 | `93142bb03de5` | 站点 503/Cloudflare 拒连，弃用（有替代则用替代） |
+| T11 | https://onlinelibrary.wiley.com/doi/10.1002/bimj.202000305 | 403 | 5348 | `a2fd0d85f89e` | WAF/出版商 403（付费墙/自保护），弃用或用替代镜像 |
+| T13 | https://journals.sagepub.com/doi/full/10.1177/0049124121995548 | 503 | 91 | `24b9a495b95c` | 站点 503/Cloudflare 拒连，弃用（有替代则用替代） |
+| D4 | https://portal.findresearcher.sdu.dk/files/142858968/A_User_s_Guide_to_the_Galaxy_of_Conjoint_Analysis_and_Compositional_Preference_Measurement.pdf | 403 | 5756 | `853961ec3fb1` | WAF/出版商 403（付费墙/自保护），弃用或用替代镜像 |
+| D7 | https://www.qresearchsoftware.com/what-sample-sizes-do-you-need-for-conjoint-analysis | 403 | 5461 | `989a5e1e9502` | WAF/出版商 403（付费墙/自保护），弃用或用替代镜像 |
+| D14 | https://link.springer.com/article/10.1007/s40271-015-0118-z | 503 | 8739 | `93d847e23228` | 站点 503/Cloudflare 拒连，弃用（有替代则用替代） |
+| D15 | https://pubmed.ncbi.nlm.nih.gov/26245064/ | 203 | 5590 | `c2efdd8e0c57` | PubMed 203 challenge 页（仅 5,590B/157 字），弃用；改用 PMC 版 |
+| V1 | https://stacks.stanford.edu/file/druid%3Ayk133ht8603/Wineburg%20McGrew_Lateral%20Reading%20and%20the%20Nature%20of%20Expertise.pdf | 503 | 98 | `9d435e55b549` | 站点 503/Cloudflare 拒连，弃用（有替代则用替代） |
+| V4 | https://journals.sagepub.com/doi/pdf/10.1177/23328584211038937 | 503 | 91 | `24b9a495b95c` | 站点 503/Cloudflare 拒连，弃用（有替代则用替代） |
+| V6 | https://www.tcrecord.org/Content.asp?ContentId=22806 | 200 | 7095 | `ef3fb5958e44` | HTTP 200 但正文为无关 SEO 页/无效内容，弃用 |
+| V7 | https://academicworks.cuny.edu/context/gc_etds/article/5864/viewcontent/Brodsky_Dissertation_4_6_22_FINAL_V2.pdf | 403 | 5701 | `56bc4881a14d` | WAF/出版商 403（付费墙/自保护），弃用或用替代镜像 |
+| V8 | https://pisa.hku.hk/pisaseminar2025/reading-literacy/vigilance.html | 503 | 98 | `9d435e55b549` | 站点 503/Cloudflare 拒连，弃用（有替代则用替代） |
+| V9 | https://hapgood.us/2019/06/19/sift-the-four-moves/ | 403 | 548 | `0004d4f82b54` | WAF/出版商 403（付费墙/自保护），弃用或用替代镜像 |
+| V10 | https://stacks.stanford.edu/file/druid%3Afv751yt5934/SHEG%20Evaluating%20Information%20Online.pdf | 000 | 0 | `-` | curl 000 网络失败，弃用 |
+| V11 | https://journals.sagepub.com/doi/full/10.1177/23328584211038937 | 503 | 91 | `24b9a495b95c` | 站点 503/Cloudflare 拒连，弃用（有替代则用替代） |
+| T20 | https://www.shturl.cc/c37950be0d7428c21fc900d0fd84afc0 | 000 | 0 | `-` | curl 000 网络失败，弃用 |
+| D17 | https://cran.r-project.org/web/packages/cregg/cregg.pdf | 404 | 992 | `02635c5ab3d9` | 404（URL 失效），弃用 |
+| D19 | https://raw.githubusercontent.com/leeper/cregg/main/README.md | 200 | 10595 | `15f55501e04f` | HTTP 200 但正文为无关 SEO 页/无效内容，弃用 |
+| V12 | https://cognitiveresearchjournal.springeropen.com/articles/10.1186/s41235-021-00291-4 | 503 | 8738 | `c5207faa92ff` | 站点 503/Cloudflare 拒连，弃用（有替代则用替代） |
+| V14 | https://news.stanford.edu/stories/2017/10/fact-checkers-outperform-historians-evaluating-online-information | 403 | 5531 | `c6b698f17bae` | WAF/出版商 403（付费墙/自保护），弃用或用替代镜像 |
+| V16 | https://journals.sagepub.com/doi/full/10.1177/23328584231176451 | 503 | 91 | `24b9a495b95c` | 站点 503/Cloudflare 拒连，弃用（有替代则用替代） |
+| V17 | https://journals.sagepub.com/doi/full/10.1177/23328584231192106 | 503 | 91 | `24b9a495b95c` | 站点 503/Cloudflare 拒连，弃用（有替代则用替代） |
+| V20 | https://crln.acrl.org/index.php/crlnews/article/download/26143/34084 | 503 | 95 | `93142bb03de5` | 站点 503/Cloudflare 拒连，弃用（有替代则用替代） |
+| V23 | https://stacks.stanford.edu/file/druid:yk133ht8603/Wineburg%20McGrew_Lateral%20Reading%20and%20the%20Nature%20of%20Expertise.pdf | 503 | 91 | `24b9a495b95c` | 站点 503/Cloudflare 拒连，弃用（有替代则用替代） |
+| V24 | https://academicworks.cuny.edu/cgi/viewcontent.cgi?article=5864&context=gc_etds | 403 | 5458 | `d1edc7259fa8` | WAF/出版商 403（付费墙/自保护），弃用或用替代镜像 |
+| V25 | http://hapgood.us/2019/06/19/sift-the-four-moves/ | 403 | 548 | `0004d4f82b54` | WAF/出版商 403（付费墙/自保护），弃用或用替代镜像 |
+| GR3 | https://api.github.com/repos/choicery/ConjointHB.jl | 403 | 280 | `4ed94058427c` | GitHub core API 403 限流（未采信） |
+| GR4 | https://api.github.com/repos/jhelvy/cbcTools | 403 | 281 | `c0a17d4944e8` | GitHub core API 403 限流（未采信） |
+| GR5 | https://api.github.com/repos/yhoriuchi/projoint | 403 | 280 | `94bf9c229d4b` | GitHub core API 403 限流（未采信） |
+
+- 主要替代：T5/T6（BMC 503）改用 PMC8259440/PMC9014627；T4（AJE 403）改用 T12/Schuster 等；V1/V4/V11/V16/V17/V23（Sage/Cloudflare 503）改用 ERIC V13 与 PMC V26 等；V6 TCRecord 200 为 SEO 垃圾页弃用。
+- 未重试原则：对 403/503 只做有限替代；未反复撞站；GitHub core API 403 后不重试；所有 GitHub Search 已成功。
diff --git a/meta/di-decision-tradeoff/SKILL.md b/meta/di-decision-tradeoff/SKILL.md
index b673f29..3c1971f 100644
--- a/meta/di-decision-tradeoff/SKILL.md
+++ b/meta/di-decision-tradeoff/SKILL.md
@@ -3,7 +3,7 @@ name: di-decision-tradeoff
 description: 面向 ≥2 个可行方案做结构化权衡：加权矩阵、等值互换（Even Swaps）、Pros&Cons、Pre-Mortem、机会成本、ICE/RICE 与最优停止/37% 法则。适用：帮我选、对比方案、排优先级（不替用户拍需授权的重大决定）。不适用：单论断因果/真伪分析（转 ti-critical-reasoning）或概率预测（转 pdi-forecasting）。
 module: DI
 modules: DI,TI
-version: 1.58.0
+version: 1.59.0
 ---
 
 # DI · 决策权衡分析（Decision Intelligence）
@@ -353,3 +353,9 @@ version: 1.58.0
 - 独点2：置信因子 p_i^c=P_ξ(u(ξ_i,w_i^c)≥u(ξ_k,w_i^c))；低 p_i^c 说明指标精度不足不能选，应先补测量。Monte Carlo 误差：95% 置信 ±A 需 K=1.96²/(4A²)（A=.01→9,604 次），中心权重需再除 a_i；精度只随迭代数不随维数增长；holistic 排名加权需 metaweights，综述批评其人为、只限初筛。
 - 独点3：判据＝多方案多准则且权重部分/未知或指标有分布→先固定尺度与效用函数→查 p_i^c 低者先补数据→按 K 公式采样（R 包 smaa，约束权重配 hitandrun）→并报 b_i^r 表/中心权重/置信因子/敏感性；反模式＝把 a_i 当胜率、忽略缩放随方案集变化、用默认 metaweights 压成一个分数；触发词：SMAA、SMAA-2、stochastic multicriteria acceptability analysis、随机多准则可接受性分析、rank acceptability index、central weight vector、confidence factor、holistic acceptability、metaweights、feasible weight space。
 - 来源标注（2026-12-27）：https://fenix.tecnico.ulisboa.pt/downloadFile/563568428722236/Artigo%20Inv%205_2005.pdf；https://cran.r-project.org/web/packages/smaa/smaa.pdf；https://cran.r-project.org/web/packages/smaa/index.html；https://github.com/gertvv/rsmaa；https://github.com/alfonsomateoscaballero/DR-SMAA ｜ 判重双键全库 `SMAA`/`stochastic multicriteria acceptability analysis` 0 命中；GitHub `SMAA multicriteria` 2 仓/`stochastic multicriteria acceptability analysis` 1 仓；豆包自留地 0 落地
+
+## r1645B · 选择型联合分析 Choice-Based Conjoint：用被迫取舍反推 part-worth 与属性权重（DI · 2026-12-27 实拉，10 站实拉含 GitHub 检索；全文 `references/r1645B_选择型联合分析ChoiceBasedConjoint.md`）
+- 独点1：CBC 每个 task 展示 3–6 个完整概念（常见 8–20 tasks；3–6 属性×3–5 水平），按 level balance＋near orthogonality 的 controlled random design，加 None 与 fixed holdout；MNL/HB 分解 part-worth。utility 只能同属性内比，importance＝(属性最高−最低 part-worth range)/各属性 range 之和×100%，受 level range 左右（D1/D2/D8）。
+- 独点2：样本量经验规则 `nta/c≥500`（a 不含 none；主效应 c＝最大属性水平数；交互 c＝最大两属性水平乘积；D8 例 4/3/3/3 水平、3 选、12 tasks→56 人）；D6 称 500 是最低线、宜 ≥1000 次/水平，常见 150–1,200，分组每组 ≥200、4 组≥800；D8 推荐按最小可检测效用差做 DCE 功效计算。
+- 独点3：判据＝适用组合/配置间取舍且 3–6 可交易属性→定属性/水平（避开 prohibited pairs）→8–20 tasks/3–6 concepts/加 None/1 repeated＋2 holdout→样本按 power 或 `nta/c≥500`→报 part-worth、range/importance、holdout、None share；反模式＝把 importance 当客观真值、把价格系数当 WTP 曲线、把 stated share 当销量预测、把 3–6 属性硬扩到 20、不报 None；触发词：CBC、choice-based conjoint、联合分析、part-worth、attribute importance、discrete choice experiment、DCE、HB、nta/c。
+- 来源标注（2026-12-27）：https://sawtoothsoftware.com/help/lighthouse-studio/manual/what-is-choice-based-conjoint.html；https://sawtoothsoftware.com/conjoint-analysis；https://content.sawtoothsoftware.com/assets/dd3f6a38-285f-441f-a88c-678d7c8aaffb；https://sprig.com/guides/how-to-run-conjoint-analysis；https://github.com/leeper/cregg ｜ 判重双键全库 `choice-based conjoint`/`part-worth` 0 命中；GitHub `choice-based conjoint` 77 仓/`conjoint analysis R` 83 仓；豆包自留地 0 落地
diff --git a/meta/di-decision-tradeoff/references/knowledge-base.md b/meta/di-decision-tradeoff/references/knowledge-base.md
index d3c3af0..a2981cf 100644
--- a/meta/di-decision-tradeoff/references/knowledge-base.md
+++ b/meta/di-decision-tradeoff/references/knowledge-base.md
@@ -29,3 +29,5 @@
 ## r1641B · 理性疏忽 Rational Inattention：注意力是稀缺资源，信息结构本身也是选择（正文见 `references/r1641B_理性疏忽RationalInattention.md`；零丢失，保留路由不掉链）
 
 ## r1643B · SMAA 随机多准则可接受性分析：权重/指标不确定下的排名可接受度与置信因子（正文见 `references/r1643B_SMAA随机多准则可接受性分析.md`；零丢失，保留路由不掉链）
+
+## r1645B · 选择型联合分析 Choice-Based Conjoint：用被迫取舍反推 part-worth 与属性权重（正文见 `references/r1645B_选择型联合分析ChoiceBasedConjoint.md`；零丢失，保留路由不掉链）
diff --git "a/meta/di-decision-tradeoff/references/r1645B_\351\200\211\346\213\251\345\236\213\350\201\224\345\220\210\345\210\206\346\236\220ChoiceBasedConjoint.md" "b/meta/di-decision-tradeoff/references/r1645B_\351\200\211\346\213\251\345\236\213\350\201\224\345\220\210\345\210\206\346\236\220ChoiceBasedConjoint.md"
new file mode 100644
index 0000000..0684ad3
--- /dev/null
+++ "b/meta/di-decision-tradeoff/references/r1645B_\351\200\211\346\213\251\345\236\213\350\201\224\345\220\210\345\210\206\346\236\220ChoiceBasedConjoint.md"
@@ -0,0 +1,56 @@
+# r1645B · 选择型联合分析 Choice-Based Conjoint：用被迫取舍反推 part-worth 与属性权重（DI · 2026-12-27 实拉）
+
+> 定位：CBC 把产品/方案拆成“属性×水平”，让受访者在若干完整组合中选择（或选 None），用离散选择模型分解各水平 part-worth utilities，再推属性重要性与市场模拟。核心不是“各属性重要吗”的直接打分，而是让受访者在必须放弃某属性时暴露边际取舍（D1；D2；D8）。
+> 相邻分工：§r1634A BWM 用 best/worst 成对比较求准则权重；§r1643B SMAA 处理权重/指标不确定的排名可接受度；§r1625A Even Swaps 做方案等价互换。本条专管**偏好数据采集与分解**（调查实验/选择实验）。
+
+## 一、机制与输出
+
+- **任务结构（D1；D3）**：每个 task 展示 3–6 个完整概念（D1 称典型约 10 个 tasks；D2 称常见 8–20 个 choice tasks）；每个概念由每个 attribute 取一个 level 组成。软件用 **careful random design**：每版 level balance＋near orthogonality，不是随手随机；可加 “None: I wouldn't choose any” 选项；可加 fixed holdout 任务检验内部/预测效度。
+- **属性规模（D8；D5；D9）**：D8 建议 3–6 个属性×3–5 个水平；属性超过 6–10 个时受访者会忽略属性或用启发式；Sawtooth base 最多 10 属性/15 水平，advanced 可到 100（D5）；D9 说传统 2–8 特征×2–7 水平；D5 引 Green & Srinivasan（1990）约 6 个为全剖面上限。
+- **估计与输出（D1；D2；D12）**：离散选择 logit（MNL/probit）＋ HB 估计个体级 part-worth；latent class 为替代；HB 是当前常见金标准；固定 holdout 查预测。part-worth 越高越偏好；**utility 只能在同一属性内比较，不能跨属性比大小**（D2）；attribute importance＝该属性最高−最低 part-worth 的 range ÷ 各属性 range 之和×100%，总和 100%，但极依赖你选的 level range，不能当市场事实（D2；D8）。
+- **市场模拟与 None（D2；D8）**：utilities 可转成份额；不把 None 份额算进去会高估 demand；simulated share 只相对展示的 configurations，不是绝对需求预测。
+
+## 二、样本量与设计
+
+- **Johnson/Orme 经验规则（D6；D8）**：`nta/c ≥ 500`。n＝respondents，t＝tasks/人，a＝alternatives/task（不含 none），c＝analysis cells；只查主效应时 c＝最大属性水平数；查两两交互时 c＝最大两属性水平数之积。D8 例：水平 4/3/3/3、3 个 alternative/task、12 tasks → n ≥ 500×4/(3×12)＝55.6 → 56 人。
+- **D6 的校准**：500 是“最小值”不是目标；最好让每主效应水平出现 ≥1,000 次；总样本常见 150–1,200；做组间比较每组 ≥200；4 组 segmentation 至少 800；无分组定量研究建议 ≥300；探索性 30–60。D8 建议用 de Bekker-Grob 等（2015）的 DCE 功效法：先定最小可检测效用差/效应量、显著性、power、参数数，再算样本。
+- **设计规则（D1；D3；D8；D9）**：平衡（各 level 出现次数相近）、近正交、避免 prohibited pairs（如 Amazon Echo×Google Assistant，D9）；3–6 属性、3–5 水平先定；用一个重复 task 检一致性、用 fixed holdout 检预测；问卷长度先做计时预测试。
+- **招募（D8）**：按品类购买行为筛人（“过去 12 个月是否买过”），不要按“对产品有没有兴趣”；样本和水平范围决定可外推边界，别用一般人群替代真实决策者。
+
+## 三、边界与常见误读
+
+- **stated ≠ revealed**：CBC 是假设性选择，不是真实购买；D8 引 contingent valuation 文献（Murphy et al. 2005）median hypothetical/actual ratio≈1.35 且右偏，在不熟悉、社会赞许、无预算约束时高估更重；不要写“预测真实销量”。
+- **价格系数不是 WTP 曲线**：只在测试过的价格水平与配置范围内有效；D8 说把 conjoint 价格敏感性当 willingness-to-pay 是最常见误读。
+- **attribute importance 是设计的函数**：拉大某属性水平范围会提高它的 importance；不能跨研究/跨问卷直接比较，也不能说“该属性客观上最重要”（D2；D8）。
+- **主效应可加性**：默认 main effects only；若属性间有交互（如速度×存储），不加显式交互设计/模型，特定组合预测会偏（D8）；交互会耗任务和样本。
+- **信息过载与 sparse data**：CBC 每个 task 信息多、每选一次只给一个选择；选择不告诉比未选项多喜欢多少；个体级 part-worth 依赖 HB/层级跨人借用（D1）。
+- **None 选项**：没有 None 会把模型变成 “conditional on buying”，分不清强偏好与勉强选；None 措辞要像真实替代，不能像退出问卷；None 率本身有信息，模拟必须纳入（D8）。
+
+## 四、可用判据
+
+1. **适用判断**：要测组合/配置间取舍（产品设计、定价、服务包、政策方案），有 3–6 个可交易属性 → CBC；只求准则权重且无配置 → 先用 BWM/AHP/SMAA，别硬套 conjoint。
+2. **设计前**：定决策问题→3–6 属性×3–5 水平（避开不可组合对）→8–20 tasks、3–6 concepts/task、加 None、加 1 repeated＋2 holdout→预测试疲劳/完成时间。
+3. **样本**：先用最小可检测效应/功效或 `nta/c ≥ 500` 下限；按最终要报告的组别算每组 ≥200；不要拿总样本做未预设的细分。
+4. **分析**：MNL/logit 或 HB；报 part-worth、各属性 utility range/importance、holdout 预测；市场模拟必报 None share 与配置集范围。
+5. **报告话术**：“在测试属性水平与样本下，配置 A 相对 B 的模拟份额为…；价格系数只代表该范围内的 trade-off，不支持真实需求预测/WTP 曲线”；不把 importance 当客观真值，不拿跨研究数值横比。
+
+## 五、来源（2026-12-27 实拉均 HTTP 200；失败站未采信）
+
+- D1 Sawtooth Software. *What Is Choice-Based Conjoint (CBC) Analysis?*（66,837B，`86367c1a6299`）：https://sawtoothsoftware.com/help/lighthouse-studio/manual/what-is-choice-based-conjoint.html
+- D2 Sawtooth Software. *Conjoint Analysis*（164,741B，`5b3c5aa67c27`）：https://sawtoothsoftware.com/conjoint-analysis
+- D3 Sawtooth Software. *CBC Tutorial*（312,321B，`7679802b54c6`）：https://sawtoothsoftware.com/help/lighthouse-studio/manual/cbc-tutorial.html
+- D5 Sawtooth Software. *CBC Advanced Design*（PDF；356,391B，`c98a88e5a43e`）：https://content.sawtoothsoftware.com/assets/0891a76f-93d3-4838-a38d-8ac0a2cda519
+- D6 Orme, B. *Sample Size Issues for Conjoint Analysis*（PDF；314,509B，`8c034a432247`）：https://content.sawtoothsoftware.com/assets/dd3f6a38-285f-441f-a88c-678d7c8aaffb
+- D8 Sprig. *How to Run Conjoint Analysis*（117,316B，`e62bd1a40d44`）：https://sprig.com/guides/how-to-run-conjoint-analysis
+- D9 Qualtrics. *Conjoint Analysis White Paper*（87,643B，`96629435acdb`）：https://www.qualtrics.com/support/conjoint-project/getting-started-conjoints/getting-started-choice-based/conjoint-analysis-white-paper/
+- D10/D11/D12 `leeper/cregg`（51★，R 包；CRAN 1,168B，`6828c336343b`；GitHub 294,886B，`912fd3062275`）：https://cran.r-project.org/web/packages/cregg/index.html ｜ https://github.com/leeper/cregg ｜ https://raw.githubusercontent.com/leeper/cregg/master/README.md
+- D13 `support.CEs` R 包（6,594B，`3512d528a7a7`）：https://cran.r-project.org/web/packages/support.CEs/index.html
+- D16 SDU *A User's Guide to the Galaxy of Conjoint Analysis and Compositional Preference Measurement*（PDF；420,908B，`6601a555acbb`）：https://findresearcher.sdu.dk/ws/files/142858968/A_User_s_Guide_to_the_Galaxy_of_Conjoint_Analysis_and_Compositional_Preference_Measurement.pdf
+- D18 `support.CEs` 手册（PDF；185,892B，`c04ef1357bf5`）：https://cran.r-project.org/web/packages/support.CEs/support.CEs.pdf
+- GitHub 检索：`choice-based conjoint` 77 仓（`choicery/ConjointHB.jl` 24★ MIT、`marcotav/choice-based-conjoint` 13★、`jhelvy/cbcTools` 11★）；`conjoint analysis R` 83 仓（`yhoriuchi/projoint` 26★ 等）；本地仓 0 同题专节。
+
+## 六、判重与落地
+
+- 写前全库（7,989 个文本文件；近 3 日豆包/WB 126 份留痕）双键 `choice-based conjoint`＝0、`part-worth`＝0；旁查 `conjoint`＝0、`discrete choice experiment`＝0、`离散选择实验`＝0；`CBC` 70 命中为同形缩写（加密/新闻等），弃用为判重键。
+- **提升层**：工具（设计/样本量算术）/ 工作流（从决策问题到模拟的六步）/ 可复用 Skill（CBC 审查单）。
+- **触发词**：choice-based conjoint、CBC、conjoint analysis、联合分析、选择型联合分析、part-worth、part-worth utility、attribute importance、holdout task、none option、choice task、hierarchical Bayes、HB、MNL、CMCE、discrete choice experiment、DCE、nta/c、样本量。
diff --git a/meta/ti-critical-reasoning/SKILL.md b/meta/ti-critical-reasoning/SKILL.md
index 65f4eba..b843a84 100644
--- a/meta/ti-critical-reasoning/SKILL.md
+++ b/meta/ti-critical-reasoning/SKILL.md
@@ -1,7 +1,7 @@
 ---
 name: ti-critical-reasoning
 description: 执行因果推理与批判性思考：Pearl 阶梯与 do-calculus、DAG/后门前门、因果发现、DiD/RDD/IV/中介、贝叶斯因子与证伪偏差检查。适用：辨别相关与因果、评估真实贡献、反事实推演或审论证强度。不适用：多方案权衡选型（转 di-decision-tradeoff）。
-version: 2.27.0
+version: 2.28.0
 module: TI
 modules: TI,EI
 ---
@@ -494,3 +494,5 @@ Barrios 三条 takeaway 逐字：①「The bias is arithmetic」——TWFE 是
 - 独点2：robustness value RV_q=½(sqrt(f_q⁴+4f_q²)−f_q²)，f_q=q|f_{Y~D|X}|；RV_q 与 RV_{q,α} 应并列报告。Darfur 例估计 0.097（SE 0.023，t=4.18，df=783），处理偏 R²=2.2%、RV=13.9%、RVα=7.6%；female 基准（12%/1% 残差方差）1×/3× 调整后估计 0.075/0.030，3× CI 下界 −0.006。
 - 独点3：判据＝先判 OLS 观察性因果表述→报处理偏 R²、RV、RVα→选有领域理由的强基准协变量做 1×/2×/3× kd/ky 边界→极端场景（混杂解释 100% 结局残差时只需处理偏 R² 归零）→声明线性/非线性边界；反模式＝把 RV 当已排除混杂、用弱协变量刷稳健、拿 OVB-RV 套 E-value 风险比尺度或 RCT/IV；触发词：sensemakr、robustness value、RV、omitted variable bias、partial R²、Cinelli–Hazlett、benchmark covariates、ovb_minimal_reporting、遗漏变量偏误、未观测混杂敏感性分析。
 - 来源标注（2026-12-27）：https://escholarship.org/content/qt0pg6471b/qt0pg6471b_noSplash_0809a8000017215cf16cf67fb4d738e7.pdf?t=rhi25k；https://cran.r-project.org/web/packages/sensemakr/vignettes/sensemakr.html；https://raw.githubusercontent.com/carloscinelli/sensemakr/master/README.md；https://cran.r-project.org/web/packages/sensemakr/sensemakr.pdf；https://github.com/carloscinelli/sensemakr；https://github.com/nlapier2/PySensemakr ｜ 判重双键全库 `sensemakr`/`robustness value` 0 命中；GitHub 同类 `sensemakr` 15 仓/`omitted variable bias sensitivity` 11 仓；豆包自留地 0 落地
+
+## r1645A · 非折叠性 Noncollapsibility：OR/HR 条件与边际估计不是同一把尺，变化不等于混杂（TI · 2026-12-27 实拉，9 站实拉含 GitHub 检索；全文 `references/r1645A_OR非折叠性Noncollapsibility.md`）
diff --git a/meta/ti-critical-reasoning/references/knowledge-base.md b/meta/ti-critical-reasoning/references/knowledge-base.md
index 0baa620..80c379b 100644
--- a/meta/ti-critical-reasoning/references/knowledge-base.md
+++ b/meta/ti-critical-reasoning/references/knowledge-base.md
@@ -158,3 +158,5 @@
 ## r1641A · 检察官谬误 Prosecutor's Fallacy：把 P(E|H) 当成 P(H|E) 的条件概率倒置（正文见 `references/r1641A_检察官谬误ProsecutorsFallacy.md`；零丢失，保留路由不掉链）
 
 ## r1643A · sensemakr 稳健性值 RV：未观测混杂需同时解释处理与结局多大残差方差才能推翻结论（正文见 `references/r1643A_sensemakr稳健性值RV.md`；零丢失，保留路由不掉链）
+
+## r1645A · 非折叠性 Noncollapsibility：OR/HR 条件与边际估计不是同一把尺，变化不等于混杂（正文见 `references/r1645A_OR非折叠性Noncollapsibility.md`；零丢失，保留路由不掉链）
diff --git "a/meta/ti-critical-reasoning/references/r1645A_OR\351\235\236\346\212\230\345\217\240\346\200\247Noncollapsibility.md" "b/meta/ti-critical-reasoning/references/r1645A_OR\351\235\236\346\212\230\345\217\240\346\200\247Noncollapsibility.md"
new file mode 100644
index 0000000..b0956bc
--- /dev/null
+++ "b/meta/ti-critical-reasoning/references/r1645A_OR\351\235\236\346\212\230\345\217\240\346\200\247Noncollapsibility.md"
@@ -0,0 +1,54 @@
+# r1645A · OR/HR 非折叠性 Noncollapsibility：条件与边际估计量不是同一把尺，变化不等于混杂（TI · 2026-12-27 实拉）
+
+> 定位：非折叠性（noncollapsibility）指条件于某协变量的效应度量与跨层合并的边际效应度量不相等；即使无混杂、无效应修饰、随机化完全平衡也可发生。本条目管 **OR/HR 等非线性链接效应度量的解释与决策**，不把条件/边际差当混杂偏倚（T16；T17；T18；T19）。
+> 相邻分工：§r1637A Lord 悖论（变化分数 vs ANCOVA）管分析选择；§r1635A 表2 谬误管同一模型多个系数；§r1643A sensemakr 管未观测混杂敏感性（OLS 残差方差）。本条管“效应度量本身的尺度性质”。
+
+## 一、定义、机制与数值例
+
+- **定义（T18）**：非折叠性＝条件于某因素的度量 ≠ 跨该因素层合并的边际度量，且可在**无混杂**时发生；它是度量/估计量性质，不是偏倚。T19：logit 链接的 OR、Cox 的 HR 都非折叠；identity 链接的 RD、log 链接的 RR 的 characteristic collapsibility function（CCF）线性、可折叠；T18 补充：层间效应异质/效应修饰时 RR 也非“完全可折叠”，先查效应修饰。
+- **机制（T19）**：`logit(E[Y|D]) ≠ E[logit(Y|D)]`；logit（以及补充 log-log）链接非线性/凹，Jensen 不等式使边际 OR 被拉向 1。边际与条件 OR 是不同 estimand，不是谁加权平均谁。
+- **数值例 1（T17 表 2）**：40 人、两层各 20（每层治疗/对照各 10）。A 层对照死亡赔率 5/5=1，B 层 1/9；两层条件 OR 都＝9；合并边际 OR＝5.4。不是效应修饰（log OR 相同），也不是混杂（层内随机平衡）。若 A 层人数扩 3 倍，条件 OR 仍 9，边际 OR 变为 6。
+- **数值例 2（T8）**：抑郁试验按严重度分层，各层条件 OR＝3.00，合并边际 OR＝2.33；整组 RD/RR 是分层值的加权平均，OR 不是。
+- **“conditional”≠“adjusted”（T19）**：调整不同协变量集得到不同的条件估计量；观察性研究中调整前后差异混合了混杂、非折叠性与抽样变异（另见 T16）。
+
+## 二、后果：变化量准则与治疗决策冲突
+
+- **change-in-estimate 10% 判据在 logistic 回归可误导（T16）**：单变量→多变量 OR 变化可完全来自非折叠性（仅预测结局的协变量也会改变 OR）；模拟显示会高估/低估混杂，甚至在无混杂时假报混杂。建议在设计期按专业先验定混杂集；要量化混杂，比较未调整估计与 IPW（边际）模型，而不是 nested logistic 系数差。
+- **条件/边际可给相反排名（T12）**：效应修饰＋非折叠性下，条件与边际可为不同决策问题。worked example：条件效应 `d_AB=-4` vs `d_AC=-3`（选 B）；边际 `Δ_AB=-2.36` vs `Δ_AC=-2.49`（选 C，总体平均事件概率 `0.077` vs `0.087`）；但 75% 人群在 B 上更好。不是“谁算错了”，而是“对个体最有效”与“最小化总体事件数”冲突。
+- **决策建议（T12）**：先明确决策目标（个体/同层条件效应 vs 总体平均事件概率）；两者并报，排名一致才可做单决策；排名冲突则按少数关键效应修饰因子分层决策，建模时仍校正全部效应修饰因子。时间-事件边际 HR 可随时间变化、边际生存曲线可交叉。
+
+## 三、边界与常见误区
+
+- **非折叠性≠混杂；OR 变化≠混杂被校正**：边际 OR 受协变量分布影响（T17；T18）；条件 OR 也不是“真值”，只是给定协变量集的条件 estimand（T19）。
+- **每个协变量集一个条件 OR**：meta 分析合并不同协变量集的 OR 不可比（T19）；RCT 中基线协变量调整提高效率，但 OR 改变可纯因非折叠，不能拿条件/边际 SE 大小直接比精度/功效（apples vs oranges，T19）。
+- **与 RD/RR 的边界**：无效应修饰时 RD/RR 可按层加权平均；T18 提醒层间 RR 不等时 RR 也非完全可折叠，先查 effect modification。报告时应区分“条件 on X 的 OR”“标准化边际 OR”“RD/RR”。
+- **森林图/论文写法**：不要写“多变量校正后 OR 减弱 13% 说明有混杂”；这是混杂+非折叠混合。要可比：用 g-computation/IPW 给标准化边际 OR、RD、RR，并说明目标人群协变量分布。
+
+## 四、可用判据（读论文/做自己的二元/生存分析）
+
+1. **先写 estimand**：目标人群是谁？个体/同层决策（条件 on X）还是政策/总体平均（marginal over X）？把问题对应到 estimand 再选模型。
+2. **看度量**：logistic/Cox 的 OR/HR → 非折叠；RD/RR（无效应修饰）→ 可折叠。出现 `OR ≠ 加权平均层 OR` 先想到非折叠，不先判混杂或造假。
+3. **看到“校正前后 OR 差 10%/变显著/变弱”**：先分三因（混杂、非折叠、抽样变异）；不以 single change-in-estimate 判混杂；设计期用 DAG/专业先验定混杂集。
+4. **需要总体效应**：用 g-computation/IPW/标准化给边际 OR、RD、RR 与 95%CI；需要个体/同层决策：报条件 OR 及协变量集；同一文并列两套而非混用。
+5. **做治疗/政策排序**：同时查条件与边际排序是否冲突；若冲突，报告方向（哪个对多数个体好 vs 哪个总体事件少），按少数关键效应修饰因子分层决策；不要只挑一个模型。
+6. **报告话术**：“条件 OR（校正 X）＝…；标准化边际 OR＝…；两者差异是混杂与非折叠性共同作用；在目标人群 X 分布下边际 RD＝…”；并声明模型/协变量集/目标人群。
+
+## 五、来源（2026-12-27 实拉均 HTTP 200；失败站未采信）
+
+- T3 Huitfeldt, Stensrud & Suzuki (2019). *On the collapsibility of measures of effect in the counterfactual causal framework.* Emerg Themes Epidemiol 16:1（151,050B，`ddb3824a9630`）：https://pmc.ncbi.nlm.nih.gov/articles/PMC6322247/
+- T7 Patrick, C. (2023). *Logistic regression, risk ratios, risk differences, and the odds ratio.*（163,245B，`4876be21f4c0`）：https://cameronpatrick.com/post/2023/07/logit-rd-rr/
+- T8 R Psychologist. *Understanding Odds Ratios and Risk Ratios*（互动文章；240,612B，`701d0637d16e`）：https://rpsychologist.com/odds-ratio
+- T9 Greenland & Pearl (2011). *Adjustments and their Consequences – Collapsibility Analysis using Graphical Models.* UCLA Cognitive Systems Laboratory Technical Report R-369r5（PDF；161,765B，`94e43040d11e`）：https://ftp.cs.ucla.edu/pub/stat_ser/r369.pdf
+- T12 Phillippo, Remiro-Azócar, Heath, Baio, Dias & Welton (2025). *Effect modification and non-collapsibility together may lead to conflicting treatment decisions.* Res Synth Methods 16(2)（2,001,402B，`e2c9cc778eda`）：https://www.cambridge.org/core/journals/research-synthesis-methods/article/effect-modification-and-noncollapsibility-together-may-lead-to-conflicting-treatment-decisions-a-review-of-marginal-and-conditional-estimands-and-recommendations-for-decisionmaking/0008B92A12D5D0533468ADEE07E3BDEF
+- T16 Schuster, Twisk & ter Riet (2021). *Noncollapsibility and its role in quantifying confounding bias in logistic regression.* BMC Med Res Methodol 21:136（200,178B，`2d2751d67449`）：https://pmc.ncbi.nlm.nih.gov/articles/PMC8259440/
+- T17 Morris, Walker, Williamson & White (2022). *Planning a method for covariate adjustment in individually randomised trials: a practical guide.* Trials（237,221B，`bc86d864b31a`）：https://pmc.ncbi.nlm.nih.gov/articles/PMC9014627/
+- T18 Whitcomb & Naimi (2021). *Defining, Quantifying, and Interpreting “Noncollapsibility” in Epidemiologic Studies of Measures of “Effect”.* Am J Epidemiol（154,297B，`08f1102dab98`）：https://pmc.ncbi.nlm.nih.gov/articles/PMC8530151/
+- T19 Daniel, Zhang & Farewell (2021). *Making apples from oranges: Comparing noncollapsible effect estimators and their standard errors after adjustment for different covariate sets.* Biometrical Journal 63(3)（424,740B，`18ded92c0e41`）：https://pmc.ncbi.nlm.nih.gov/articles/PMC7986756/
+- T14/T15 `marginaleffects`（R 包，662★；219,042B，`94d6f00613fe`）：https://github.com/vincentarelbundock/marginaleffects ｜ README（1,151B，`374b272ea7dc`）：https://raw.githubusercontent.com/vincentarelbundock/marginaleffects/main/README.md
+- GitHub 检索：`noncollapsibility odds ratio`＝0 仓、`noncollapsibility`＝0 仓（API 200，55B，`119407a3b745`）；同题外部实现集中在 `marginaleffects`（边际化/比较工具），无专门 noncollapsibility 教材仓。
+
+## 六、判重与落地
+
+- 写前全库（7,989 个文本文件；另扫近 3 日豆包/WB 126 份留痕）双键 `noncollapsibility`＝0、`non-collapsibility`＝0；旁查 `collapsibility`＝0、`proximal causal`＝0、`非折叠性`＝0；`CRAAP` 3 命中为信息源评估词，与本条无关。
+- **提升层**：模型（estimand 与度量分层）/ 工作流（调整前后 OR 差异的三因拆解）/ 可复用 Skill（边际化报告单）。
+- **触发词**：noncollapsibility、non-collapsibility、非折叠性、odds ratio、hazard ratio、conditional estimand、marginal estimand、change-in-estimate、10% rule、IPW、standardization、g-computation、边际 OR、条件 OR、效应修饰、治疗排名冲突、OR 校正后变化。
diff --git "a/module-memory/00_\346\212\200\350\203\275\345\210\206\347\261\273\346\200\273\350\241\250.md" "b/module-memory/00_\346\212\200\350\203\275\345\210\206\347\261\273\346\200\273\350\241\250.md"
index b5c1d68..313b027 100644
--- "a/module-memory/00_\346\212\200\350\203\275\345\210\206\347\261\273\346\200\273\350\241\250.md"
+++ "b/module-memory/00_\346\212\200\350\203\275\345\210\206\347\261\273\346\200\273\350\241\250.md"
@@ -15,11 +15,11 @@
 - `engineering/wb-instruction-prior` · 1.15.9 · 标签 TI,EI,SI
 - `meta/shendeng-psychology` · 1.0.0 · 标签 TI,DI,EI
 - `meta/thinking-model-router` · 1.0.0 · 标签 TI,DI,RI,EI
-- `meta/ti-critical-reasoning` · 2.27.0 · 标签 TI,EI
+- `meta/ti-critical-reasoning` · 2.28.0 · 标签 TI,EI
 
 ### DI 决策｜多方案权衡（1 个主模块技能）
 
-- `meta/di-decision-tradeoff` · 1.58.0 · 标签 DI,TI
+- `meta/di-decision-tradeoff` · 1.59.0 · 标签 DI,TI
 
 ### EI 执行｜计划/约束/复用/验收（18 个主模块技能）
 
@@ -44,7 +44,7 @@
 
 ### VI 验证｜事实/正确性/完成度（10 个主模块技能）
 
-- `engineering/vi-fact-verification` · 1.89.0 · 标签 VI,EI
+- `engineering/vi-fact-verification` · 1.90.0 · 标签 VI,EI
 - `engineering/wb-agent-evaluation` · 1.287.11 · 标签 VI
 - `engineering/wb-artifact-verification` · 2.607.4 · 标签 VI
 - `engineering/wb-code-review` · 1.17.8 · 标签 VI,EI
diff --git a/module-memory/DI/MEMORY.md b/module-memory/DI/MEMORY.md
index 4b5b2d8..b338605 100644
--- a/module-memory/DI/MEMORY.md
+++ b/module-memory/DI/MEMORY.md
@@ -211,3 +211,6 @@
 - ｜2026-12-27｜meta/di-decision-tradeoff v1.58.0（r1643B）｜SMAA/SMAA-2：对准则不确定分布 fχ 与可行权重空间 W（无偏好取均匀）积分；a_i=P(i最优)，b_i^r=P(i排第r)（b_i^1=a_i），k-best=Σ_{r≤k}b_i^r；中心权重 w_i^c=支持 i 的权重重心，权重是尺度因子/权衡比非重要性百分比｜证据：Tervonen & Figueira 综述 PDF + CRAN smaa 手册；落 references/r1643B_SMAA随机多准则可接受性分析.md §一 → SKILL §r1643B
 - ｜2026-12-27｜meta/di-decision-tradeoff v1.58.0（r1643B）｜置信因子 p_i^c=P_ξ(u(ξ_i,w_i^c)≥u(ξ_k,w_i^c))，低则指标精度不足先补数据；MC 误差 K≥1.96²/(4A²)（A=.01→9,604 次），中心权重需再除 a_i；精度只随迭代数不随维数；holistic 的 metaweights 被综述批评为人为、只限初筛｜证据：综述 §3.1/§5.2/§7 + smaa 手册；落 §二
 - ｜2026-12-27｜meta/di-decision-tradeoff v1.58.0（r1643B）｜判据=多方案多准则且权重部分/未知或指标有分布→固定尺度/效用函数→查 p_i^c→按 K 采样（R 包 smaa + hitandrun 处理线性约束）→并报 b_i^r/中心权重/置信因子/敏感性；反模式=把 a_i 当胜率、忽略缩放随方案集变化、默认 metaweights 压成一个分数；触发词=SMAA、SMAA-2、stochastic multicriteria acceptability analysis、rank acceptability index、central weight vector、confidence factor、feasible weight space｜证据：综述 + CRAN + GitHub rsmaa/DR-SMAA；落 §三–§五
+- ｜2026-12-27｜meta/di-decision-tradeoff v1.59.0（r1645B）｜CBC=让受访者在完整属性组合的 choice task 中选优（或 None），用 MNL/HB 分解 part-worth；典型 3–6 属性×3–5 水平、8–20 tasks、3–6 concepts/task、level balance+near orthogonality 的 controlled random design + fixed holdout；utility 仅同属性内可比，importance=各属性 part-worth range 占全部 range 之和×100%，受 level range 左右｜证据：Sawtooth D1/D2/D3/D5/D6 + Sprig D8；落 references/r1645B_选择型联合分析ChoiceBasedConjoint.md §一
+- ｜2026-12-27｜meta/di-decision-tradeoff v1.59.0（r1645B）｜样本量：`nta/c≥500`（a 不含 none；主效应 c=最大属性水平数，交互 c=最大两属性水平乘积）；D8 例 4/3/3/3 水平×3 选×12 tasks→56 人；D6 称 500 是最低线、宜每主效应水平≥1000 次代表，常见 150–1,200，分组每组≥200、4 组≥800；D8 推荐先定最小可检测效用差用 DCE 功效计算｜证据：Orme D6 第 7 章 + D8 样本量节 + de Bekker-Grob 2015（转引）；落 §二
+- ｜2026-12-27｜meta/di-decision-tradeoff v1.59.0（r1645B）｜判据=适用组合/配置间取舍且有 3–6 可交易属性→定属性/水平（避 prohibited pairs）→8–20 tasks/3–6 concepts/None/1 repeated+2 holdout→按 power 或 nta/c≥500 取样本→报 part-worth、range/importance、holdout、None share；反模式=把 importance 当客观真值、把价格系数当 WTP 曲线、把 stated share 当销量预测、无 None、属性硬扩到 20；触发词=CBC、choice-based conjoint、联合分析、part-worth、attribute importance、discrete choice experiment、DCE、HB、nta/c｜证据：D8 边界/误读节 + D2 utilities 节 + D1 任务结构；落 §三/四
diff --git a/module-memory/TI/MEMORY.md b/module-memory/TI/MEMORY.md
index a3ab973..4801e5a 100644
--- a/module-memory/TI/MEMORY.md
+++ b/module-memory/TI/MEMORY.md
@@ -171,3 +171,6 @@
 - ｜2026-12-27｜meta/ti-critical-reasoning v2.27.0（r1643A）｜Cinelli–Hazlett 2020 把 OVB 改写为偏 R² 参数化：|bias|=sqrt(R²_{Y~Z|D,X}·R²_{D~Z|X}/(1−R²_{D~Z|X}))·sd(Y⊥X,D)/sd(D⊥X)；单个线性混杂精确、多个/非线性混杂保守，不要求设定处理选择机制或混杂分布（仍属 OLS 遗漏变量框架）｜证据：JRSS-B 82(1):39–67 eScholarship PDF；落 references/r1643A_sensemakr稳健性值RV.md §一 → SKILL §r1643A
 - ｜2026-12-27｜meta/ti-critical-reasoning v2.27.0（r1643A）｜RV_q=½(sqrt(f_q⁴+4f_q²)−f_q²)，f_q=q|f_{Y~D|X}|；Darfur 例估计 0.097（SE .023，t=4.18，df=783），处理偏 R²=2.2%、RV=13.9%、RVα=7.6%；female 基准（12%/1% 残差方差）1×/3× 调整后估计 0.075/0.030，3× CI 下界 −0.006；最小报告=处理偏 R²+RV+RVα+有理由的基准边界｜证据：论文表1 + CRAN vignette/README；落 §二
 - ｜2026-12-27｜meta/ti-critical-reasoning v2.27.0（r1643A）｜判据=仅用于 OLS 观察性因果表述；报处理偏 R²/RV/RVα；选强基准协变量做 1×/2×/3× kd/ky 边界；反模式=把 RV 当已排除混杂、用弱协变量刷稳健、把 RV 与 E-value 混口径或套 RCT/IV；触发词=sensemakr、robustness value、RV、omitted variable bias、partial R²、Cinelli–Hazlett、benchmark covariates、遗漏变量偏误｜证据：同上 + PySensemakr/GitHub 检索；落 §三–§五
+- ｜2026-12-27｜meta/ti-critical-reasoning v2.28.0（r1645A）｜非折叠性=条件效应与跨层边际效应不等，可在无混杂/无效应修饰/随机化平衡时发生；logit OR、Cox HR 非折叠，identity/log link 的 RD/RR 线性可折叠；机制是 logit(E[Y|D])≠E[logit]，边际 OR 向 1 衰减｜证据：Huitfeldt 2019 PMC6322247 + Daniel 2021 PMC7986756 + Whitcomb 2021 PMC8530151；落 references/r1645A_OR非折叠性Noncollapsibility.md §一
+- ｜2026-12-27｜meta/ti-critical-reasoning v2.28.0（r1645A）｜change-in-estimate 10% 判据在 logistic 可误判（仅预测结局的协变量也改 OR）；T17 例两层条件 OR 都 9、合并边际 OR 5.4（A 层扩 3 倍→6）；T8 例各层 OR=3.00 vs 边际 2.33；T12 例条件排序选 B 而边际排序选 C（75% 人群 B 更好）｜证据：Schuster 2021 PMC8259440 + Morris 2022 PMC9014627 + Phillippo 2025 RSM；落 §二
+- ｜2026-12-27｜meta/ti-critical-reasoning v2.28.0（r1645A）｜判据=先写 estimand（个体/同层条件 vs 总体边际）→看度量（OR/HR 非折叠）→遇校正前后 OR 变化先拆混杂/非折叠/抽样→要总体效应用 g-computation/IPW 标准化并报边际 OR/RD/RR→排序冲突时报告方向并按关键效应修饰因子分层；反模式=把 OR 变化当混杂、横比不同协变量集 OR、比条件/边际 SE 功效；触发词=noncollapsibility、non-collapsibility、非折叠性、conditional estimand、marginal estimand、change-in-estimate、边际 OR、条件 OR｜证据：同上 + T19 + Greenland & Pearl R-369；落 §三/四
diff --git a/module-memory/VI/MEMORY.md b/module-memory/VI/MEMORY.md
index 381996c..5fee607 100644
--- a/module-memory/VI/MEMORY.md
+++ b/module-memory/VI/MEMORY.md
@@ -312,3 +312,6 @@
 - ｜2026-12-27｜engineering/vi-fact-verification v1.89.0（r1643C）｜HKSJ：随机效应权重 w_i=1/(s_i²+τ̂²)，点估计 μ̂=Σw_i y_i/Σw_i 不变；q=[1/(k−1)]Σw_i(y_i−μ̂)²，SE_HKSJ=sqrt(q/Σw_i)，CI=μ̂±t_{k−1,1−α/2}SE_HKSJ；mKH 用 q*=max(1,q)；metafor::rma(..., test="knha"/"hksj")，test="adhoc" 限制 SE 不小于未调整｜证据：Röver 2015 arXiv + IntHout 2014 PMC4015721 + metafor 文档；落 references/r1643C_HKSJ随机效应元分析.md §一 → SKILL §r1643C
 - ｜2026-12-27｜engineering/vi-fact-verification v1.89.0（r1643C）｜IntHout 2014：5% 水平 HKSJ 错误率最多翻倍、DL 可超 30%；689 个 Cochrane 元分析 DL 显著 315 个中 25.1% 在 HKSJ 下不显著（反向 14）；Röver 推荐 mKH；Langan 推荐 REML 且 HKSJ 覆盖 94–96%，罕见事件 OR 可低至 85%；Jackson 2017 警告 q<1 时 CI 反更窄、建议常规随机效应当敏感性；Friede 2017 两研究+异质性 CI 极宽不可判定｜证据：PMC4015721 + arXiv 1508.01227 + White Rose PDF + PMC5628734 + PMC5516158；落 §二
 - ｜2026-12-27｜engineering/vi-fact-verification v1.89.0（r1643C）｜判据=审随机效应元分析→核 k/τ²估计器/是否 test="knha"→metafor::rma(yi,vi,method="REML",test="knha") 复算→q<1 并报 test="adhoc" 或 mKH→报合并效应/HKSJ CI/t/F/k/τ²/I²/估计器/变体及结论是否翻转；反模式=DL/z 默认宣称显著、事后换方法、固定效应套 HKSJ、k=2/罕见事件硬下结论；触发词=HKSJ、Hartung-Knapp、Sidik-Jonkman、mKH、knha、metafor、DerSimonian-Laird、REML、随机效应元分析｜证据：V4/V5/V6/V17/V10/V14/V22/V15 + GitHub metafor/meta；落 §三–§五
+- ｜2026-12-27｜engineering/vi-fact-verification v1.90.0（r1645C）｜横向阅读 lateral reading=离开原站开新标签查来源/作者/机构/主张，而非留在原站 vertical reading；Wineburg & McGrew 2019 45 人（10 历史学家/10 职业 fact-checker/25 本科生）中 fact-checker 最快最准，学生易被 ACPeds 类 .org/专业外观骗｜证据：Stanford GSE V2 + Harvard GSE V15 + PMC7615324；落 references/r1645C_横向阅读LateralReading与SIFT.md §一
+- ｜2026-12-27｜engineering/vi-fact-verification v1.90.0（r1645C）｜SIFT 四步=Stop→Investigate the source→Find better coverage→Trace claims/quotes/media to original context；click restraint=先看搜索结果 URL/摘要/排序再点（首条不一定最权威、SEO 影响排序）；critical ignoring=对低质来源先不投入注意力（self-nudging、lateral reading、do-not-feed-trolls）｜证据：AFT V3 + LibreTexts V18 + UNLV V19 + LSU V21 + SNHU V22 + Kozyreva 2023；落 §一
+- ｜2026-12-27｜engineering/vi-fact-verification v1.90.0（r1645C）｜证据边界：V3 称 13 研究近 10,000 人、7 小时教学技巧使用×6/适当语境×5；V13 加拿大 N=2,278 CTRL-F、配对 316 vs 287、延迟 994 人增益维持；V26 意大利 N=2,288 约 19 分钟视频 COR 总效应不显著（ATE .0279，95%CI −.116~.172，p=.747），但自报 lateral reading 与准确率相关（β=.215）且中介仅 5.2%；判据=Stop→Investigate→Find→Trace，先看搜索结果再点，回原始材料；反模式=把 .org/专业外观当可信、只做 vertical reading、把一次视频当学会、用自信当效果；触发词=lateral reading、横向阅读、click restraint、SIFT、fact-checking、source credibility、critical ignoring｜证据：V3/V13/V26；落 §二/三/四
-- 
2.34.1
```
