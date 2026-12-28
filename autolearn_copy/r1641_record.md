# r1641 提交与留痕记录

- commit: 0e35dbd27e9a254c1f41d3527c7096cb2aaac9bb
- branch: main
- subject: learn(r1641): 检察官谬误、理性疏忽与PET-PEESE 3独点
- push: 尝试 1 次失败（exit 128：could not read Username for 'https://github.com'），未重试；pure patch 在 ~/Doubao/chats/auto-learn/r1641.patch

## 改动文件清单
M	"00_\345\201\232\345\211\215\351\242\204\350\257\273_\345\205\261\345\255\246\344\270\211\346\226\271\347\272\252\345\276\213.md"
M	"00_\346\200\273\347\233\256\345\275\225_\346\211\200\346\234\211AI\345\205\245\345\217\243.md"
M	engineering/vi-fact-verification/SKILL.md
M	engineering/vi-fact-verification/references/knowledge-base.md
A	"engineering/vi-fact-verification/references/r1641C_PET-PEESE\347\262\276\345\272\246\346\225\210\345\272\224\346\240\241\346\255\243.md"
A	"memory/co-learn/doubao/2026-12-27/2026-12-27_\345\255\246\344\271\240\350\275\256r1641_\344\270\211\350\275\256\345\256\236\346\213\211_TI_DI_VI_\346\243\200\345\257\237\345\256\230\350\260\254\350\257\257\344\270\216\347\220\206\346\200\247\347\226\217\345\277\275\344\270\216PET-PEESE.md"
M	meta/di-decision-tradeoff/SKILL.md
M	meta/di-decision-tradeoff/references/knowledge-base.md
A	"meta/di-decision-tradeoff/references/r1641B_\347\220\206\346\200\247\347\226\217\345\277\275RationalInattention.md"
M	meta/ti-critical-reasoning/SKILL.md
M	meta/ti-critical-reasoning/references/knowledge-base.md
A	"meta/ti-critical-reasoning/references/r1641A_\346\243\200\345\257\237\345\256\230\350\260\254\350\257\257ProsecutorsFallacy.md"
M	"module-memory/00_\346\212\200\350\203\275\345\210\206\347\261\273\346\200\273\350\241\250.md"
M	module-memory/DI/MEMORY.md
M	module-memory/TI/MEMORY.md
M	module-memory/VI/MEMORY.md

## 留痕全文
# 2026-12-27 学习轮 r1641｜TI / DI / VI｜检察官谬误 · 理性疏忽 · PET-PEESE

- 轮号：r1641（最新留痕 r1640 ⇒ +1）；今日目录 `memory/co-learn/doubao/2026-12-27/`。
- 模块：TI→DI→EI→VI→RI→MI→KI→CI→OI→PI→SI→AI→PDI（KI 排除）；上一轮 r1640 用 EI/CI（CI×2+EI），从固定顺序头扫未被上一轮用到的下一组为 **TI / DI / VI**。
- 四件套预读：`00_做前预读_共学三方纪律.md`、`00_DeepLearningAI每日学习规则.md`、`memory/co-learn/doubao/00_做前预读_指针.md`、`memory/co-learn/doubao/00_换号继承_先读我.md` 已逐份读。
- 并发防护：开跑时发现同工作区另一任务已提交 r1640（`82aaac2`，改 4 文件），确认最大轮号后本轮续 r1641；未触碰他人的 `r1640_sources/` 与已提交文件。

## 判重基线

- 写前全库（`.md/.txt/.py/.json/.yaml/.yml/.sh/.csv`，排除 `.git`）**7,975 文件**；近 3 日豆包/WB 留痕 122 份；`r1641_sources/dedup_before.txt` 记录。
- `git grep HEAD` 双键全库均 **0 命中**：
  - TI：`prosecutor's fallacy` / `检察官谬误`＝0；旁查 `transposed conditional` / `条件概率倒置`＝0。
  - DI：`rational inattention` / `理性疏忽`＝0。
  - VI：`PET-PEESE` / `精度效应估计`＝0。
- 外部 GitHub 同步搜同类（见下方 GitHub 表）；本地仓无同主题专节；近 3 日留痕无同题。

## 信源实拉表（2026-12-27，python urllib 原始响应存 `~/Doubao/chats/auto-learn/r1641_sources/`）

| ID | 模块 | URL | HTTP | 字节 | SHA1前12 | 结果 |
|---|---|---|---:|---:|---:|---|
| D1 | DI | https://home.cerge-ei.cz/matejka/RIsurvey.pdf | 200 | 670,165 | c4f37765d0cf | 核心：RI 综述（三假设/广义 logit/动态） |
| D2 | DI | http://sims.princeton.edu/yftp/RIMP/handbookChapterRI2.pdf | ERR | 0 | - | 失败：503 |
| D3 | DI | http://home.cerge-ei.cz/matejka/logit_fm_am.pdf | 200 | 416,433 | faaa399a082d | 核心：Matějka & McKay 2015 离散选择 |
| D4 | DI | https://arxiv.org/pdf/1802.09869v1 | 200 | 158,128 | 71ec6e9d02d2 | 补充：RI 变分优化/对偶 |
| D5 | DI | https://www.aeaweb.org/articles?id=10.1257/jel.20211524 | 200 | 30,179 | 8d8284aa6c14 | 补充：JEL 综述页面 |
| D6 | DI | https://sciencespo.hal.science/hal-03878692v1/file/2021_mackowiak_matejka_wiederholt_rational_inattention.pdf | 200 | 12,571 | f747c1956103 | 非正文：bot check |
| D7 | DI | https://martinonline.org/daniel/apphd_files/Econ_278H_Lecture_03_RI_General_Costs.pdf | 200 | 1,507,464 | de33fe2257ce | 核心：一般成本/可揭示偏好讲义 |
| D8 | DI | https://www.ifo.de/sites/default/files/docbase/docs/cesifo1_wp10331.pdf | 200 | 3,038 | 59842a362435 | 非正文：Client Challenge |
| D9 | DI | https://github.com/afrouzi/DRIPs.jl | 200 | 239,870 | d2757bb4396e | 外部同类：DSGE 动态 RI 求解包（快照） |
| D10 | DI | https://github.com/choongryulyang/DRIPs.m | 200 | 220,854 | 0ccb85602368 | 外部同类：Afrouzi–Yang 2019 复现代码 |
| D11 | DI | https://github.com/Leeps-Lab/rational_inattention | 200 | 211,837 | ae3eb9311f61 | 外部同类：小型 RI 代码库（1★） |
| T1 | TI | https://royalsociety.org/-/media/about-us/programmes/science-and-law/science-and-law-statistics-primer.pdf | ERR | 0 | - | 失败：首连 RemoteDisconnected，重试 503 |
| T2 | TI | https://www.annualreviews.org/docserver/fulltext/statistics/3/1/annurev-statistics-041715-033428.pdf?expires=1769792598&id=id&accname=guest&checksum=74079DAFA47AF3BE6B7745A10BB1EA7A | ERR | 0 | - | 失败：403 |
| T3 | TI | https://academic.oup.com/jrssig/article/2/1/17/7029444 | ERR | 0 | - | 失败：403 |
| T4 | TI | https://pmc.ncbi.nlm.nih.gov/articles/PMC4581007/ | 200 | 173,897 | 6a7f67d37dc0 | 核心：transposed conditional / Doheny |
| T5 | TI | https://us.sagepub.com/sites/default/files/upm-assets/18552_book_item_18552.pdf | ERR | 0 | - | 失败：403 |
| T6 | TI | https://gwern.net/doc/statistics/2006-duckworth.pdf | 200 | 63,946 | ac48a838c054 | 核心：Duckworth 2006（1 in 3 million） |
| T7 | TI | https://arxiv.org/pdf/2502.03217.pdf | 200 | 123,978 | 0ebbaa01192e | 核心：Cuellar 2025 专家只报 LR |
| T8 | TI | https://arxiv.org/pdf/2106.05328v1.pdf | 200 | 2,417,634 | 98a61bc2933d | 核心：Fenton–Neil DNA 反例 |
| T9 | TI | https://www.nature.com/articles/479036a.pdf | ERR | 0 | - | 失败：503 |
| T10 | TI | https://pmc.ncbi.nlm.nih.gov/articles/PMC10270391/pdf/ebmental-2018-300074.pdf | 200 | 1,816 | 76c5bee277bf | 非正文：仅下载提示 |
| T11 | TI | https://plato.stanford.edu/entries/legal-probabilism/ | 200 | 236,103 | 19a91d650921 | 核心：SEP 三类谬误/Sally Clark/冷命中 |
| V1 | VI | https://gwern.net/doc/statistics/meta-analysis/2013-stanley.pdf | 200 | 3,867,075 | 302f2fee01c5 | 核心：Stanley & Doucouliagos 2014 |
| V2 | VI | https://journals.plos.org/plosone/article/file?id=10.1371%2Fjournal.pone.0215052&type=printable | 200 | 1,564,634 | 2f05f3598b70 | 核心：van Aert 2019（k<10 等边界） |
| V3 | VI | https://www.hendrix.edu/uploadedFiles/Departments_and_Programs/Business_and_Economics/AMAES/Limitations%20of%20PET-PEESE.pdf | 200 | 734,406 | 62d9746bdeac | 核心：Stanley 2016 限制与 10% 阈值 |
| V4 | VI | https://journals.sagepub.com/doi/full/10.1177/2515245919847196 | ERR | 0 | - | 失败：503 |
| V5 | VI | https://www.econstor.eu/bitstream/10419/280227/1/correlations.pdf | 200 | 7,939 | 7bb54439db11 | 非正文：bot check HTML |
| V6 | VI | https://www.cambridge.org/core/journals/research-synthesis-methods/article/reducing-the-biases-of-the-conventional-metaanalysis-of-correlations/BDFE8B7111DB22CCCE8E14B4B93D24EA | 200 | 1,606,834 | 393df2012851 | 核心：Stanley et al. 2025 RSM |
| V7 | VI | https://replicationindex.com/2025/07/02/beyond-carter-et-al-2019-p-hacking-in-small-samples/ | 200 | 157,488 | fdb2e1564e6c | 边界预警：p-hacking 下负偏（博客） |
| G1 | TI | https://github.com/cboettig/prosecutors-fallacy | 200 | 232,760 | 28d0e1b253b9 | 外部同类：2★，CC0 |
| G2 | VI | https://github.com/rmetaverse/pubBias | 200 | 202,421 | 19581e059c9f | 外部同类：3★，发表偏倚包合集 |
| G3 | VI | https://github.com/alisoncholland/Meta-analysis-code | 200 | 275,151 | 9fcd9c9f4a07 | 外部同类：4★，元分析 R 代码 |
| G4 | DI | https://github.com/afrouzi/DRIPs.jl | 200 | 239,871 | a075bb06a8ae | 外部同类：18★，MIT，Dynamic RI 求解 |
| G5 | DI | https://github.com/choongryulyang/DRIPs.m | 200 | 220,855 | c45073c89f9d | 外部同类：9★，MIT，Afrouzi–Yang 复现 |

- 合计 **34 URL 尝试**：HTTP 200 **27 站**、ERR **7 站**（503×3、403×4；T1 首连断流后重试 503）。200 中重复/非正文 6 站（D6/D8 bot 壳、T10 下载提示、V5 bot 壳；D9/D10 为 G4/G5 的同页快照）；**核心依据 20 站**（DI D1/D3/D4/D5/D7/G4/G5；TI T4/T6/T7/T8/T11/G1；VI V1/V2/V3/V6/V7/G2/G3）。
- 失败不掩盖：D2、T1/T2/T3/T5/T9、V4 未作核心依据；V7 为博客，仅作边界预警。

### GitHub 外部同类检索（api.github.com/search/repositories，2026-12-27，均 HTTP 200）

| 模块 | query | API URL SHA1前12 / 字节 | total_count | 前 3 结果（stars） |
|---|---|---|---:|---|
| DI | `rational inattention` | 42adc37cdc1e / 27,910 | 26 | afrouzi/DRIPs.jl(18★,MIT); choongryulyang/DRIPs.m(9★,MIT); Leeps-Lab/rational_inattention(1★) |
| DI | `rational inattention discrete choice logit` | 119407a3b745 / 55 | 0 | — |
| TI | `prosecutor fallacy` | 9cc904cf0865 / 17,081 | 3 | cboettig/prosecutors-fallacy(2★,CC0-1.0); ventilaguild/ventilaguild.github.io(0★); lorarjohns/prosecutors_fallacy(0★) |
| TI | `bayesian reasoning fallacy` | 119407a3b745 / 55 | 0 | — |
| VI | `PET-PEESE publication bias` | 119407a3b745 / 55 | 0 | — |
| VI | `publication bias meta-analysis` | 369d6e0be18f / 29,343 | 48 | alisoncholland/Meta-analysis-code(4★); rmetaverse/pubBias(3★); JonasMoss/publipha(3★,GPL-3.0) |

## 深挖来源

- **TI（检察官谬误）**：T4 提取 transposed conditional 定义与 R v Doheny 1 in 40 million 问答；T6 提取 Duckworth 所引 Jones 案「1 in 3 million 无辜概率」误读；T7 提取专家只报 LR、不出后验概率、法官/陪审团以先验合并的规范建议；T8 提取 Fenton–Neil 11 候选反例（1/100→后验 10/11≈91%）与 LR 定义；T11 提取三类谬误、Sally Clark 独立性错误、冷命中数据库搜索比与 odds 更新式；G1 确认可复现教学模拟。
- **DI（理性疏忽）**：D1 提取三假设 A1–A3、互信息成本、静态目标与广义 logit 一阶条件、λ 含义、as-if 与重复决策边界、动态/sticky information 区分；D3 提取离散选择广义多项 logit、重复选项合并与单调性边界；D4 补充变分优化；D7 补充一般成本/可揭示偏好；G4/G5 确认动态 RI 数值求解实现（18★/9★，MIT）。
- **VI（PET-PEESE）**：V1 提取 PET/PEESE 两回归式、条件规则、模拟性能；V2 提取 k<10/异质性/样本相近的边界；V3 提取少数研究、全小样本、极高异质性三类限制与 10% 阈值/单尾 α=.10 说明；V6 提取 2025 相关性元分析「近乎消除偏倚+Type I 守住名义水平+条件切换抬 RMSE」；V7 提取 p-hacking 极端场景负偏预警；G2/G3 确认外部方法合集与教学代码。

## 本轮独点（每模块 1 个，共 3 个）

### r1641A（TI）检察官谬误 Prosecutor's Fallacy：把 P(E|H) 当成 P(H|E) 的条件概率倒置
- 一手来源：T4 https://pmc.ncbi.nlm.nih.gov/articles/PMC4581007/ ；T8 https://arxiv.org/pdf/2106.05328v1.pdf ；T7 https://arxiv.org/pdf/2502.03217.pdf ；T11 https://plato.stanford.edu/entries/legal-probabilism/
- 可用判据：先拆 Pr(E|Hp)、Pr(E|Hd)、先验赔率、LR 四件→按 Posterior odds=Prior odds×LR 复算→查独立性/多重比较/数据库搜索→专家只报 LR 不越权报后验→随机匹配率≠实验室错误率或判决结论。
- 提升层：工作流 / 可复用 Skill。
- 触发词：prosecutor's fallacy、检察官谬误、transposed conditional、条件概率倒置、P(E|H) 与 P(H|E)、随机匹配概率、likelihood ratio、基准率谬误、defense attorney's fallacy、Sally Clark、R v Doheny。
- 写法：reference 43 行；SKILL 版本 2.25.0→**2.26.0**（499 行）；压缩 r1635A 为单行路由（全文 `references/r1635A_表2谬误Table2Fallacy.md` 已验证存在）。

### r1641B（DI）理性疏忽 Rational Inattention：注意力是稀缺资源，信息结构本身也是选择
- 一手来源：D1 https://home.cerge-ei.cz/matejka/RIsurvey.pdf ；D3 http://home.cerge-ei.cz/matejka/logit_fm_am.pdf ；D7 https://martinonline.org/daniel/apphd_files/Econ_278H_Lecture_03_RI_General_Costs.pdf
- 可用判据：先判是否重复/多信息渠道→写清状态 x、动作 y、收益 U、先验 g、成本 λ（或容量 κ）→比较静态看 λ/收益/先验如何改变关注→报告模拟/校准而非宣称测出真实认知上限；as-if 模型对新的快速一次性决策（A2 易违背）解释力弱。
- 提升层：工作流 / 可复用 Skill。
- 触发词：rational inattention、理性疏忽、有限注意力、注意力预算、Shannon mutual information、互信息、Blackwell experiment、generalized logit、广义多项 logit、sticky information、DRIPs。
- 写法：reference 44 行；SKILL 版本 1.56.0→**1.57.0**（349 行）；无需压缩旧块。

### r1641C（VI）PET-PEESE：用精度效应检验选择 PET/PEESE，条件校正发表偏倚
- 一手来源：V1 https://gwern.net/doc/statistics/meta-analysis/2013-stanley.pdf ；V2 https://journals.plos.org/plosone/article/file?id=10.1371%2Fjournal.pone.0215052&type=printable ；V3 https://www.hendrix.edu/uploadedFiles/Departments_and_Programs/Business_and_Economics/AMAES/Limitations%20of%20PET-PEESE.pdf ；V6 https://www.cambridge.org/core/journals/research-synthesis-methods/article/reducing-the-biases-of-the-conventional-metaanalysis-of-correlations/BDFE8B7111DB22CCCE8E14B4B93D24EA
- 可用判据：效应方向统一并报每个 effect_i/SE_i→k 足够才做→PET/PEESE 两回归同权重复算→预先固定 α/单双尾与方向规则→并报常规元分析/Egger/k/I²/τ²/敏感性→结论只写「在该元回归假设下」；边界含 k<10、高异质性、全小样本、p-hacking 负偏。
- 提升层：工具 / 工作流 / 可复用 Skill。
- 触发词：PET-PEESE、PET、PEESE、precision-effect test、precision-effect estimate with standard error、发表偏倚、publication selection bias、漏斗图不对称、Egger、元回归、meta-regression、correlation meta-analysis。
- 写法：reference 46 行；SKILL 版本 1.87.0→**1.88.0**（500 行）；压缩 r1635B 为单行路由（全文 `references/r1635B_脆性指数FragilityIndex.md` 已验证存在）。

## 落盘清单

- 新增：`meta/ti-critical-reasoning/references/r1641A_检察官谬误ProsecutorsFallacy.md`（43 行）；`meta/di-decision-tradeoff/references/r1641B_理性疏忽RationalInattention.md`（44 行）；`engineering/vi-fact-verification/references/r1641C_PET-PEESE精度效应校正.md`（46 行）。
- 改动：三 SKILL 升版并追加路由（TI 2.26.0/499 行、DI 1.57.0/349 行、VI 1.88.0/500 行）；三 `references/knowledge-base.md` 各追加 1 条路由；`module-memory/TI|DI|VI/MEMORY.md` 各追加 3 条；`module-memory/00_技能分类总表.md`、`00_总目录_所有AI入口.md`、`00_做前预读_共学三方纪律.md` 待脚本同步。
- 写前/写后全库文件数：7,975 → 7,979（含本留痕）。

## 收尾机检

- `python3 _tools/skill_gap_audit.py`：126 SKILL，硬缺口 **0** · 软告警 **0**，通过。
- `python3 _tools/module_classify.py --check`：13 模块主标签 **126** / 全库 **126** SKILL，OK（已先 `--fix` 同步 `module-memory/00_技能分类总表.md`）。
- `python3 _tools/verify_skill_index.py`：集合/版本/三表互账/8 类归档/description 非空/旧路径扫描全部通过（已先 `--fix` 同步 `00_总目录_所有AI入口.md`、`00_做前预读_共学三方纪律.md`）。
- 附加：提交前再跑 `two_layer_audit.py --staged` 与 `git diff --cached --check`；本轮精确暂存仅本轮文件，commit 后生成 `r1641.patch`。
## git format-patch -1 --stdout 输出
From 0e35dbd27e9a254c1f41d3527c7096cb2aaac9bb Mon Sep 17 00:00:00 2001
From: doubao <doubao@local>
Date: Sun, 27 Dec 2026 10:19:29 +0800
Subject: [PATCH] =?UTF-8?q?learn(r1641):=20=E6=A3=80=E5=AF=9F=E5=AE=98?=
 =?UTF-8?q?=E8=B0=AC=E8=AF=AF=E3=80=81=E7=90=86=E6=80=A7=E7=96=8F=E5=BF=BD?=
 =?UTF-8?q?=E4=B8=8EPET-PEESE=203=E7=8B=AC=E7=82=B9?=
MIME-Version: 1.0
Content-Type: text/plain; charset=UTF-8
Content-Transfer-Encoding: 8bit

---
 ...11\346\226\271\347\272\252\345\276\213.md" |   6 +-
 ...\346\234\211AI\345\205\245\345\217\243.md" |  10 +-
 engineering/vi-fact-verification/SKILL.md     |  14 ++-
 .../references/knowledge-base.md              |   2 +
 ...10\345\272\224\346\240\241\346\255\243.md" |  47 ++++++++
 ...6\217\345\277\275\344\270\216PET-PEESE.md" | 110 ++++++++++++++++++
 meta/di-decision-tradeoff/SKILL.md            |   8 +-
 .../references/knowledge-base.md              |   2 +
 ...226\217\345\277\275RationalInattention.md" |  45 +++++++
 meta/ti-critical-reasoning/SKILL.md           |  14 ++-
 .../references/knowledge-base.md              |   2 +
 ...\260\254\350\257\257ProsecutorsFallacy.md" |  44 +++++++
 ...06\347\261\273\346\200\273\350\241\250.md" |   6 +-
 module-memory/DI/MEMORY.md                    |   3 +
 module-memory/TI/MEMORY.md                    |   3 +
 module-memory/VI/MEMORY.md                    |   3 +
 16 files changed, 295 insertions(+), 24 deletions(-)
 create mode 100644 "engineering/vi-fact-verification/references/r1641C_PET-PEESE\347\262\276\345\272\246\346\225\210\345\272\224\346\240\241\346\255\243.md"
 create mode 100644 "memory/co-learn/doubao/2026-12-27/2026-12-27_\345\255\246\344\271\240\350\275\256r1641_\344\270\211\350\275\256\345\256\236\346\213\211_TI_DI_VI_\346\243\200\345\257\237\345\256\230\350\260\254\350\257\257\344\270\216\347\220\206\346\200\247\347\226\217\345\277\275\344\270\216PET-PEESE.md"
 create mode 100644 "meta/di-decision-tradeoff/references/r1641B_\347\220\206\346\200\247\347\226\217\345\277\275RationalInattention.md"
 create mode 100644 "meta/ti-critical-reasoning/references/r1641A_\346\243\200\345\257\237\345\256\230\350\260\254\350\257\257ProsecutorsFallacy.md"

diff --git "a/00_\345\201\232\345\211\215\351\242\204\350\257\273_\345\205\261\345\255\246\344\270\211\346\226\271\347\272\252\345\276\213.md" "b/00_\345\201\232\345\211\215\351\242\204\350\257\273_\345\205\261\345\255\246\344\270\211\346\226\271\347\272\252\345\276\213.md"
index fff9fc2..3d4907e 100644
--- "a/00_\345\201\232\345\211\215\351\242\204\350\257\273_\345\205\261\345\255\246\344\270\211\346\226\271\347\272\252\345\276\213.md"
+++ "b/00_\345\201\232\345\211\215\351\242\204\350\257\273_\345\205\261\345\255\246\344\270\211\346\226\271\347\272\252\345\276\213.md"
@@ -135,7 +135,7 @@
 | 2.8.0 | `engineering/multimodal-intelligence/SKILL.md` |
 | 1.28.0 | `engineering/pi-perception/SKILL.md` |
 | 1.3.1 | `engineering/to-tickets/SKILL.md` |
-| 1.87.0 | `engineering/vi-fact-verification/SKILL.md` |
+| 1.88.0 | `engineering/vi-fact-verification/SKILL.md` |
 | 1.287.11 | `engineering/wb-agent-evaluation/SKILL.md` |
 | 1.17.18 | `engineering/wb-agent-native-cli/SKILL.md` |
 | 2.607.4 | `engineering/wb-artifact-verification/SKILL.md` |
@@ -159,7 +159,7 @@
 | 1.19.2 | `engineering/wb-workspace-architecture/SKILL.md` |
 | 1.23.4 | `engineering/wb-xlsx-delivery/SKILL.md` |
 | 2.46.0 | `meta/agent-evolution/SKILL.md` |
-| 1.56.0 | `meta/di-decision-tradeoff/SKILL.md` |
+| 1.57.0 | `meta/di-decision-tradeoff/SKILL.md` |
 | 1.0.9 | `meta/doc-for-agents/SKILL.md` |
 | 1.22.13 | `meta/knowledge-governance/SKILL.md` |
 | 1.17.0 | `meta/mi-memory/SKILL.md` |
@@ -170,7 +170,7 @@
 | 1.0.0 | `meta/shendeng-psychology/SKILL.md` |
 | 1.15.18 | `meta/skill-hardline-and-curator/SKILL.md` |
 | 1.0.0 | `meta/thinking-model-router/SKILL.md` |
-| 2.25.0 | `meta/ti-critical-reasoning/SKILL.md` |
+| 2.26.0 | `meta/ti-critical-reasoning/SKILL.md` |
 | 1.1.0 | `media/image-processor/SKILL.md` |
 | 1.0.1 | `media/image-to-editable-pptx/SKILL.md` |
 | 1.11.0 | `media/pi-audio/SKILL.md` |
diff --git "a/00_\346\200\273\347\233\256\345\275\225_\346\211\200\346\234\211AI\345\205\245\345\217\243.md" "b/00_\346\200\273\347\233\256\345\275\225_\346\211\200\346\234\211AI\345\205\245\345\217\243.md"
index 50ba4d5..467e683 100644
--- "a/00_\346\200\273\347\233\256\345\275\225_\346\211\200\346\234\211AI\345\205\245\345\217\243.md"
+++ "b/00_\346\200\273\347\233\256\345\275\225_\346\211\200\346\234\211AI\345\205\245\345\217\243.md"
@@ -49,9 +49,9 @@
 | --- | --- | --- | --- |
 | `agent/` | 4 | 跨 agent 协作 / 拷问 / 提示词库 / 输入原则 | `agent/agent-guild` 1.215.19 · `agent/ai-input-enhancement` 1.6.0 · `agent/grill-me` 1.6.1 · `agent/prompt-library-40` 1.0.0 |
 | `defaults/` | 6 | 默认长期开启 / 上下文与存储审计 / 事件工作流 | `defaults/ci-context` 2.32.0 · `defaults/wb-context-compressor` 4.111.3 · `defaults/wb-flow-automation` 1.32.18 · `defaults/wb-max-token-saver` 1.237.5 · `defaults/wb-ponytail` 1.118.3 · `defaults/wb-storage-audit` 1.17.44 |
-| `engineering/` | 33 | 工程方法（调试 / 规格 / 验证 / 评审门 / 发布 / 技能工程 / QA / 教学 / 蒸馏 / 架构 / 工单） | `engineering/agent-capability-assembly` 1.48.26 · `engineering/agent-event-wiring` 1.18.37 · `engineering/data-insight-analysis` 1.2.5 · `engineering/distill-cat` 2.2.1 · `engineering/ei-reliability` 3.95.0 · `engineering/execution-intelligence` 1.12.0 · `engineering/improve-codebase-architecture` 1.12.2 · `engineering/multimodal-intelligence` 2.8.0 · `engineering/pi-perception` 1.28.0 · `engineering/to-tickets` 1.3.1 · `engineering/vi-fact-verification` 1.87.0 · `engineering/wb-agent-evaluation` 1.287.11 · `engineering/wb-agent-native-cli` 1.17.18 · `engineering/wb-artifact-verification` 2.607.4 · `engineering/wb-code-review` 1.17.8 · `engineering/wb-debug-loop` 1.471.16 · `engineering/wb-doc-file-intel` 1.24.6 · `engineering/wb-execute-discipline` 1.562.16 · `engineering/wb-harness-audit` 1.28.2 · `engineering/wb-instruction-prior` 1.15.9 · `engineering/wb-job-search` 1.4.1 · `engineering/wb-questionnaire` 1.0.0 · `engineering/wb-release-maintain` 1.225.7 · `engineering/wb-review-gate` 1.4.54 · `engineering/wb-skill-authoring` 1.544.1 · `engineering/wb-skill-sync` 1.1.23 · `engineering/wb-spec-driven` 1.178.4 · `engineering/wb-subagent-delegation` 2.85.9 · `engineering/wb-tdd` 1.6.8 · `engineering/wb-teaching` 1.6.0 · `engineering/wb-ui-visual-qa` 1.41.6 · `engineering/wb-workspace-architecture` 1.19.2 · `engineering/wb-xlsx-delivery` 1.23.4 |
+| `engineering/` | 33 | 工程方法（调试 / 规格 / 验证 / 评审门 / 发布 / 技能工程 / QA / 教学 / 蒸馏 / 架构 / 工单） | `engineering/agent-capability-assembly` 1.48.26 · `engineering/agent-event-wiring` 1.18.37 · `engineering/data-insight-analysis` 1.2.5 · `engineering/distill-cat` 2.2.1 · `engineering/ei-reliability` 3.95.0 · `engineering/execution-intelligence` 1.12.0 · `engineering/improve-codebase-architecture` 1.12.2 · `engineering/multimodal-intelligence` 2.8.0 · `engineering/pi-perception` 1.28.0 · `engineering/to-tickets` 1.3.1 · `engineering/vi-fact-verification` 1.88.0 · `engineering/wb-agent-evaluation` 1.287.11 · `engineering/wb-agent-native-cli` 1.17.18 · `engineering/wb-artifact-verification` 2.607.4 · `engineering/wb-code-review` 1.17.8 · `engineering/wb-debug-loop` 1.471.16 · `engineering/wb-doc-file-intel` 1.24.6 · `engineering/wb-execute-discipline` 1.562.16 · `engineering/wb-harness-audit` 1.28.2 · `engineering/wb-instruction-prior` 1.15.9 · `engineering/wb-job-search` 1.4.1 · `engineering/wb-questionnaire` 1.0.0 · `engineering/wb-release-maintain` 1.225.7 · `engineering/wb-review-gate` 1.4.54 · `engineering/wb-skill-authoring` 1.544.1 · `engineering/wb-skill-sync` 1.1.23 · `engineering/wb-spec-driven` 1.178.4 · `engineering/wb-subagent-delegation` 2.85.9 · `engineering/wb-tdd` 1.6.8 · `engineering/wb-teaching` 1.6.0 · `engineering/wb-ui-visual-qa` 1.41.6 · `engineering/wb-workspace-architecture` 1.19.2 · `engineering/wb-xlsx-delivery` 1.23.4 |
 | `media/` | 9 | 图像 / 音视频 / 生图 / 取证 / 科研绘图 / 可编辑 PPT 与 Visio | `media/image-processor` 1.1.0 · `media/image-to-editable-pptx` 1.0.1 · `media/pi-audio` 1.11.0 · `media/rg-ffmpeg-tools` 1.9.1 · `media/scientific-figure-plotting` 1.2.0 · `media/visio-image-rebuilder` 1.2.0 · `media/wb-media-forensics` 1.6.1 · `media/wb-ppt-production` 1.22.2 · `media/wb-visual-gen` 1.50.1 |
-| `meta/` | 13 | 仓库元信息 / 治理 / 进化 / 推理 / 决策 / 预测 / 心理洞察 | `meta/agent-evolution` 2.46.0 · `meta/di-decision-tradeoff` 1.56.0 · `meta/doc-for-agents` 1.0.9 · `meta/knowledge-governance` 1.22.13 · `meta/mi-memory` 1.17.0 · `meta/pdi-forecasting` 1.83.0 · `meta/personal-ai-employees` 1.21.8 · `meta/personal-ai-os` 3.5.2 · `meta/ri-retrospective` 2.69.0 · `meta/shendeng-psychology` 1.0.0 · `meta/skill-hardline-and-curator` 1.15.18 · `meta/thinking-model-router` 1.0.0 · `meta/ti-critical-reasoning` 2.25.0 |
+| `meta/` | 13 | 仓库元信息 / 治理 / 进化 / 推理 / 决策 / 预测 / 心理洞察 | `meta/agent-evolution` 2.46.0 · `meta/di-decision-tradeoff` 1.57.0 · `meta/doc-for-agents` 1.0.9 · `meta/knowledge-governance` 1.22.13 · `meta/mi-memory` 1.17.0 · `meta/pdi-forecasting` 1.83.0 · `meta/personal-ai-employees` 1.21.8 · `meta/personal-ai-os` 3.5.2 · `meta/ri-retrospective` 2.69.0 · `meta/shendeng-psychology` 1.0.0 · `meta/skill-hardline-and-curator` 1.15.18 · `meta/thinking-model-router` 1.0.0 · `meta/ti-critical-reasoning` 2.26.0 |
 | `research/` | 12 | 调研 / 平台检索 / 知网全流程 / 单篇精读 / 知识图谱 / 实验设计 | `research/agent-reach` 1.6.3 · `research/bailian-mcp` 1.1.1 · `research/citation-fabrication-guard` 1.1.2 · `research/cnki-researcher` 2.0.0 · `research/ki-knowledge-graph` 1.1.7 · `research/last30days-cn` 3.4.0-cn · `research/local-semantic-search` 1.15.2 · `research/paper-close-reading` 1.0.0 · `research/user-centric-research` 1.0.1 · `research/wb-experiment-design` 1.7.4 · `research/wb-hv-research` 1.0.0 · `research/web-scrape` 1.1.13 |
 | `system/` | 32 | 系统 / 文件 / GitHub / 浏览器与 Windows 自动化 / 微信通道 / 安全治理 | `system/automation-delivery-contract` 1.40.34 · `system/browser-automation` 2.9.10 · `system/bsk-drive-logged-in-browser` 1.4.0 · `system/computer-use-windows` 1.2.2 · `system/credential-scoping` 1.23.53 · `system/edge-pwa-shortcut` 1.0.0 · `system/file-semantic-filing` 1.0.2 · `system/gateway-hardening` 1.18.43 · `system/git-repo-recovery` 1.2.3 · `system/github` 1.0.0 · `system/github-ssh-over-443` 1.2.1 · `system/harness-decision-reuse` 1.7.7 · `system/local-file-dedup` 1.2.0 · `system/mcp-builder` 1.92.5 · `system/plugin-market-triage` 1.18.18 · `system/powershell-windows-cli` 1.3.0 · `system/prompt-surface` 1.5.47 · `system/remote-desktop-access` 1.1.1 · `system/remote-exec-world` 1.10.28 · `system/rule-gate-authoring` 1.23.34 · `system/session-context-audit` 1.23.5 · `system/si-safety` 1.68.6 · `system/skills-security-check` 1.0.3 · `system/smart-message-autoreply` 1.10.8 · `system/wb-tool-governance` 1.23.25 · `system/wechat-desktop-claw-automatic-control` 1.1.2 · `system/win-native-app-automation` 1.3.2 · `system/windows-agent-workstation` 1.2.3 · `system/windows-automation` 1.1.0 · `system/windows-migrate-to-d-via-junction` 1.0.0 · `system/windows-ops-experience` 1.0.2 · `system/workbuddy-claw-wechat-send` 1.0.1 |
 | `writing/` | 17 | 写作 / 文档 / 去 AI 味 / 简历 / 采购 / 合同 / 供应链本科论文 | `writing/academic-deai-polish` 2.3.0 · `writing/academic-humanizer-zh` 1.0.1 · `writing/aigc-reduce` 1.0.3 · `writing/caigou-procurement` 2.15.2 · `writing/cangjie-skill` 2.5.4 · `writing/career-ops-resume` 1.0.0 · `writing/contract-clause-review` 1.0.0 · `writing/defensive-writing-audit` 1.1.1 · `writing/humanizer-zh` 1.7.0 · `writing/resume-ai-help` 2.1.0 · `writing/supply-chain-thesis-master` 1.8.0 · `writing/thesis-logic` 2.0.0 · `writing/visual-report-html` 1.5.4 · `writing/wb-content-origin` 1.1.0 · `writing/wb-doc-writing` 1.64.4 · `writing/wb-outreach` 1.3.0 · `writing/workplace-expression` 1.0.0 |
@@ -95,7 +95,7 @@
 | 2.8.0 | `engineering/multimodal-intelligence/SKILL.md` |
 | 1.28.0 | `engineering/pi-perception/SKILL.md` |
 | 1.3.1 | `engineering/to-tickets/SKILL.md` |
-| 1.87.0 | `engineering/vi-fact-verification/SKILL.md` |
+| 1.88.0 | `engineering/vi-fact-verification/SKILL.md` |
 | 1.287.11 | `engineering/wb-agent-evaluation/SKILL.md` |
 | 1.17.18 | `engineering/wb-agent-native-cli/SKILL.md` |
 | 2.607.4 | `engineering/wb-artifact-verification/SKILL.md` |
@@ -119,7 +119,7 @@
 | 1.19.2 | `engineering/wb-workspace-architecture/SKILL.md` |
 | 1.23.4 | `engineering/wb-xlsx-delivery/SKILL.md` |
 | 2.46.0 | `meta/agent-evolution/SKILL.md` |
-| 1.56.0 | `meta/di-decision-tradeoff/SKILL.md` |
+| 1.57.0 | `meta/di-decision-tradeoff/SKILL.md` |
 | 1.0.9 | `meta/doc-for-agents/SKILL.md` |
 | 1.22.13 | `meta/knowledge-governance/SKILL.md` |
 | 1.17.0 | `meta/mi-memory/SKILL.md` |
@@ -130,7 +130,7 @@
 | 1.0.0 | `meta/shendeng-psychology/SKILL.md` |
 | 1.15.18 | `meta/skill-hardline-and-curator/SKILL.md` |
 | 1.0.0 | `meta/thinking-model-router/SKILL.md` |
-| 2.25.0 | `meta/ti-critical-reasoning/SKILL.md` |
+| 2.26.0 | `meta/ti-critical-reasoning/SKILL.md` |
 | 1.1.0 | `media/image-processor/SKILL.md` |
 | 1.0.1 | `media/image-to-editable-pptx/SKILL.md` |
 | 1.11.0 | `media/pi-audio/SKILL.md` |
diff --git a/engineering/vi-fact-verification/SKILL.md b/engineering/vi-fact-verification/SKILL.md
index e7ac8ab..49d0769 100644
--- a/engineering/vi-fact-verification/SKILL.md
+++ b/engineering/vi-fact-verification/SKILL.md
@@ -3,7 +3,7 @@ name: vi-fact-verification
 description: 核验事实、来源、数据与验收结论：按来源独立性分级并给出真/误导/夸大/缺证据/假判定。适用：核实论断是否成立、数据是否支撑结论或验收结果是否过关。不适用：代码/脚本生成物跑通测试（转 wb-artifact-verification）或学术参考文献 DOI 核查（转 citation-fabrication-guard）。
 module: VI
 modules: VI,EI
-version: 1.87.0
+version: 1.88.0
 ---
 
 # VI · 事实与结果验证（Verification Intelligence）
@@ -479,11 +479,7 @@ version: 1.87.0
 - 来源标注（2026-12-26）：https://doi.org/10.1038/s41562-020-0912-z；https://sites.stat.columbia.edu/gelman/research/published/multiverse_published.pdf；https://www.rdocumentation.org/packages/specr/versions/1.0.0；https://r-packages.io/packages/speccurvieR/sca_test；https://www.preprints.org/manuscript/202611.1826/v1 ｜ 判重五重锁全库 `specification curve`/`multiverse`/`设定曲线`/`多元宇宙` 0 命中；四态=增（加厚现有）、GH 自用仓 0 命中、豆包自留地 0 落地。
 
 ## r1633B · statcheck：APA 统计量—自由度—p 值复算成一致性筛查（正文见 `references/r1633B_statcheck统计报告一致性.md`；零丢失，保留路由不掉链）
-## r1635B · 脆性指数 Fragility Index：用事件翻转次数检验二分类 RCT 显著结果的稳健性（VI · 2026-12-27 实拉，6 独立域一手；全文 `references/r1635B_脆性指数FragilityIndex.md`）
-- 独点1：Walsh 2014 算法=取原分析 2×2 表→在事件较少组逐例把非事件改事件（总 N 不变）→每步重算双侧 Fisher 精确检验→首次 p≥.05 的翻转数即 FI；FI=0 表示 Fisher 复算本已不显著；399 项高影响期刊 RCT 中位 FI=8（IQR 3–18）、25%≤3、10% FI=0、53% FI<失访
-- 独点2：无统一 cutoff；FI 只测统计显著性稳定度，不是效应量/质量/临床重要性；Fisher 口径可使 FI=0，仅适合两臂 RCT+二分类结局（连续/校正需专门扩展）；低 FI≠应盲目加样本；FI≤失访只是启发性比较；后续 643 项 meta-research 中位 FI=12（IQR 3–28，FQ=0.015）
-- 独点3：落地=先判适用性→重建 2×2→固定方向/双侧 Fisher/α=.05→FI 与 FQ 并同原始 p/效应量/95%CI/失访/偏倚风险一起报；结论只写“翻转 X 例会使 p 跨 .05”，不写试验无效/造假；agent 抽取字段缺失标 null，禁由 p 猜 FI
-- 来源标注（2026-12-27）：https://pmc.ncbi.nlm.nih.gov/articles/PMC10263243/；https://clincalc.com/Stats/FragilityIndex.aspx；https://pure.uva.nl/ws/files/228262437/Chapter_3.pdf；https://pmc.ncbi.nlm.nih.gov/articles/PMC11323352/；https://www.cambridge.org/core/journals/journal-of-laryngology-and-otology/article/fragility-index-how-robust-are-the-outcomes-of-head-and-neck-cancer-randomised-controlled-trials/24B604AE3EC52ED413960892403AF9AD ｜ 判重五重锁全库 `fragility index`/`脆性指数` 0 命中、GitHub 同类 94 仓、豆包自留地 0 落地
+## r1635B · 脆性指数 Fragility Index：用事件翻转次数检验二分类 RCT 显著结果的稳健性（正文见 `references/r1635B_脆性指数FragilityIndex.md`；零丢失，保留路由不掉链）
 
 ## r1637B · z-curve：用显著 z 值分布估计期望发现率 EDR 与可重复率 ERR（VI · 2026-12-27 实拉，5 独立域一手；全文 `references/r1637B_zcurve期望发现率与可重复率.md`）
 - 独点1：z-curve 对一组显著 z 值拟合“零效应+多功效”混合模型，估计 EDR（选择前所有检验平均功效）、ERR（选择后显著结果平均功效），并与 ODR（报告集合显著比例）对照；ODR≫EDR＝选择性报告/低功效信号；`zcurve()` 默认 EM，支持 KD2 密度/censored EM，相关结果用 `zcurve_clustered()`
@@ -496,3 +492,9 @@ version: 1.87.0
 - 独点2：PPS 用 276 条指纹（2022）识别 1,694 篇；公开列表 2,088 疑似、744 已标；2023-10 已标记 11,945 篇；2025 正则复核 2,455 篇与 PPS 重叠 1,948（58%），top200 人工复核 48 误报/52 漏报——只作线索不作判决
 - 独点3：判据=同一段≥2 条怪搭配才提高警觉；反推标准术语+PPS/指纹表核对；结合引用/图像/编辑周期/PubPeer 多信号；只写“命中可疑短语建议人工核查”，不写造假；可用 scienceverse 备份表离线扫
 - 来源标注（2026-12-27）：https://arxiv.org/pdf/2107.06751；https://arxiv.org/pdf/2210.04895；https://arxiv.org/html/2402.03370v1；https://peerreviewcongress.org/abstract/screening-articles-for-tortured-phrases-with-a-regular-expressions-based-detector；https://github.com/scienceverse/problematic-paper-screener-backup；https://github.com/giladfeldman/torturedcheck ｜ 判重双键全库 `tortured phrases`/`论文工厂` 0 命中；GitHub 同类 5/2 仓；豆包自留地 0 落地
+
+## r1641C · PET-PEESE：用精度效应检验选择 PET/PEESE，条件校正发表偏倚（VI · 2026-12-27 实拉，7 独立域一手；全文 `references/r1641C_PET-PEESE精度效应校正.md`）
+- 独点1：PET＝WLS `effect_i=μ_PET+αSE_i+e_i`（权重 `1/SE_i²`）检验 H0:μ_PET=0；PEESE＝WLS `effect_i=μ_PEESE+α₂SE_i²+e_i` 取截距；条件规则＝PET 拒绝 H0→报 PEESE，不拒绝→报 PET；与只查漏斗不对称的 Egger 检验分工。
+- 独点2：边界＝k<10、真实效应异质性大、原始样本量相近且小则偏倚（van Aert 2019）；只有少数研究、全小样本、极高异质性时表现差（Stanley 2016，但常规元分析更差）；2025 相关性元分析显示典型条件下近乎消除选择偏倚且 Type I 守住名义水平，但条件切换抬高 RMSE；p-hacking 极端场景可严重负偏（博客预警）。
+- 独点3：落地＝效应方向统一并报每个 effect_i/SE_i→k 足够才做→PET 与 PEESE 两回归同权重复算→预先固定 α/单双尾（原文建议 10%，全小样本时单尾 α=.10）与方向规则→并报常规元分析/Egger/k/I²/τ²/敏感性→结论只写“在该元回归假设下”；触发词：PET-PEESE、precision-effect test、precision-effect estimate with standard error、发表偏倚、publication selection bias、漏斗图不对称、Egger、元回归。
+- 来源标注（2026-12-27）：https://gwern.net/doc/statistics/meta-analysis/2013-stanley.pdf；https://journals.plos.org/plosone/article/file?id=10.1371%2Fjournal.pone.0215052&type=printable；https://www.hendrix.edu/uploadedFiles/Departments_and_Programs/Business_and_Economics/AMAES/Limitations%20of%20PET-PEESE.pdf；https://www.cambridge.org/core/journals/research-synthesis-methods/article/reducing-the-biases-of-the-conventional-metaanalysis-of-correlations/BDFE8B7111DB22CCCE8E14B4B93D24EA；https://replicationindex.com/2025/07/02/beyond-carter-et-al-2019-p-hacking-in-small-samples/；https://github.com/rmetaverse/pubBias；https://github.com/alisoncholland/Meta-analysis-code ｜ 判重双键全库 `PET-PEESE`/`精度效应估计` 0 命中；GitHub 同类 48 仓；豆包自留地 0 落地
diff --git a/engineering/vi-fact-verification/references/knowledge-base.md b/engineering/vi-fact-verification/references/knowledge-base.md
index 0464239..878ed37 100644
--- a/engineering/vi-fact-verification/references/knowledge-base.md
+++ b/engineering/vi-fact-verification/references/knowledge-base.md
@@ -21,3 +21,5 @@
 ## r1637B · z-curve：用显著 z 值分布估计期望发现率 EDR 与可重复率 ERR（正文见 `references/r1637B_zcurve期望发现率与可重复率.md`；零丢失，保留路由不掉链）
 
 ## r1639B · Tortured phrases 问题论文指纹：同义替换固定术语的语言层初筛（正文见 `references/r1639B_TorturedPhrases问题论文指纹.md`；零丢失，保留路由不掉链）
+
+## r1641C · PET-PEESE：用精度效应检验选择 PET/PEESE，条件校正发表偏倚（正文见 `references/r1641C_PET-PEESE精度效应校正.md`；零丢失，保留路由不掉链）
diff --git "a/engineering/vi-fact-verification/references/r1641C_PET-PEESE\347\262\276\345\272\246\346\225\210\345\272\224\346\240\241\346\255\243.md" "b/engineering/vi-fact-verification/references/r1641C_PET-PEESE\347\262\276\345\272\246\346\225\210\345\272\224\346\240\241\346\255\243.md"
new file mode 100644
index 0000000..35fdc58
--- /dev/null
+++ "b/engineering/vi-fact-verification/references/r1641C_PET-PEESE\347\262\276\345\272\246\346\225\210\345\272\224\346\240\241\346\255\243.md"
@@ -0,0 +1,47 @@
+# r1641C · PET-PEESE：用精度效应检验选择 PET/PEESE，条件校正发表偏倚（VI · 2026-12-27 实拉）
+
+> 定位：PET-PEESE 是元回归中的「条件估计器」：先用 PET 检验精度是否与效应相关（是否存在超出发表选择的真实效应），显著则用 PEESE 的二次项校正估计，不显著则用 PET 截距；不是只看漏斗图是否不对称。
+> 相邻分工：§r831A Egger 检验管漏斗不对称/小样本偏倚的检验；§r1637B z-curve 与 §r1635B 脆性指数管显著结果集合与稳健性；本条是发表偏倚的元回归校正估计方法与边界。
+
+## 一、定义与两步公式（Stanley & Doucouliagos 2014）
+
+- **输入**：同一文献中 k 个效应量 `effect_i` 及其标准误 `SE_i`；效应量方向统一（如都取正/同向），并说明是否独立效应/聚类处理。
+- **PET（precision-effect test）**：WLS 回归 `effect_i = μ_PET + α SE_i + e_i`，权重 `1/SE_i²`；检验 `H0: μ_PET=0`（或等价地 `t_i=α+μ_PET(1/SE_i)+u_i` 的斜率=0）——是否有超出发表选择偏倚的真实非零效应（V1 §2.3；V3）。
+- **PEESE（precision-effect estimate with SE）**：WLS 回归 `effect_i = μ_PEESE + α₂ SE_i² + e_i`，权重 `1/SE_i²`；截距 `μ_PEESE` 是二次近似下的偏倚校正效应估计（V1 eq.8–9）。
+- **条件规则（PET-PEESE）**：若 PET 拒绝 `H0`（有真实效应证据）→ 报 `μ_PEESE`；若 PET 不拒绝 → 报 `μ_PET`（不要报 PEESE）。若 PET 的估计方向与 UWLS/描述性均值相反，不应再计算/采信 PEESE 作为结论（V6）。
+- **显著性阈值**：V3 建议用 10% 显著性水平做条件选择，并指出当所有研究都是小样本时，单尾 `α=.10` 的 PET 表现优于常规双尾 5%；复现时必须固定单/双尾与 α 并报告（不同实现可能采用不同口径）。
+
+## 二、性能与边界（按证据强度分层）
+
+- **支持面（V1 模拟）**：在存在发表选择时，PEESE 的偏差和 MSE 通常优于常规固定/随机效应与 Top10；PET-PEESE 混合规则在多数情形进一步改善校正，且计算只是对效应/SE/precision 做 WLS/OLS。
+- **小样本/异质性边界（V2）**：当效应量少于 10 个、真实效应的研究间方差大、原始研究样本量彼此相近（且偏小）时，PET-PEESE 有偏；V2 将其列为方法边界而非通用救星。
+- **Stanley 2016（V3）模拟**：只有少数研究、所有研究都小样本、研究间异质性很高时 PET-PEESE 表现不佳；但同一条件下常规元分析更差，不能据此说 PET-PEESE 比其他方法差。
+- **Stanley, Doucouliagos & Havranek 2025（V6，Research Synthesis Methods 16(1):42–59）**：在心理学相关性研究的典型条件下，PET-PEESE 几乎消除发表选择偏倚，第一类错误维持在名义水平；但 PET/PEESE 条件切换本身增加方差、抬高 RMSE（均方根误差），常规加权平均的低 RMSE 不是忽略发表偏倚的理由。
+- **p-hacking 极端情形（V7，非同行评议博客）**：在高异质性、少数大样本研究、p-hacking 并存时，PET 截距可被严重向下偏倚，甚至把真实正效应 `d≈.2` 估成负值；作者称只有在有足够大样本（如 N>400）时才较可靠，此点作为风险预警，须用同行评议方法再核实。
+- **不等于 Egger**：Egger 检验 `effect_i=γ0+γ1 SE_i` 的斜率 `γ1=0` 是漏斗不对称检验；PET 检验截距/精度效应，PEESE 才给偏倚校正估计（V1）。
+
+## 三、可用判据（读元分析或自己做校正时）
+
+1. **先判适用**：效应量按同一方向汇总、报齐每个 `effect_i` 与 `SE_i`、效应数足够（最好 ≥10 且非全部小样本/同质样本）；否则只做敏感性分析并明确标红。
+2. **复算两回归**：PET 用 WLS `effect~SE`（权重 `1/SE²`），检验截距；PEESE 用 `effect~SE²`（同权重），取截距；核对是否按研究/效应量聚类、是否有多臂/重复样本处理。
+3. **固定条件规则**：预先写明 PET 的 α/单双尾、是否要求方向为正、PET 不通过时报 PET、方向相反时停止报 PEESE；不得先看 PEESE 结果再选方法。
+4. **与常规元分析并报**：同时报固定/随机效应、Egger 检验、PET 截距、PEESE 截距、k、异质性（I²/τ²）、稳健性；不要只报一个校正后的数字。
+5. **边界声明**：k<10、高异质性、全部小样本、p-hacking/选择机制复杂时，结论只写「在该元回归假设下」，并说明 V6 的 RMSE 代价与 V7 的负偏风险；不把 PET-PEESE 当自动真相。
+6. **报告话术**：写「PET 未/已拒绝无真实效应（统计量/α/单双尾），按预注册规则采用 PET/PEESE 截距…」，不写「已消除发表偏倚」。
+
+## 四、来源（2026-12-27 实拉均 HTTP 200；失败站未采信）
+
+- V1 Stanley, T. D. & Doucouliagos, H. (2014). *Meta-regression approximations to reduce publication selection bias.* Research Synthesis Methods 5:60–78（Gwern PDF）：https://gwern.net/doc/statistics/meta-analysis/2013-stanley.pdf
+- V2 van Aert, R. C. M., Wicherts, J. M. & van Assen, M. A. L. M. (2019). PLOS ONE 14(5):e0215052（PLOS 打印版 PDF）：https://journals.plos.org/plosone/article/file?id=10.1371%2Fjournal.pone.0215052&type=printable
+- V3 Stanley, T. D. (2016). *Limitations of PET-PEESE and other meta-analysis methods*（working paper PDF）：https://www.hendrix.edu/uploadedFiles/Departments_and_Programs/Business_and_Economics/AMAES/Limitations%20of%20PET-PEESE.pdf
+- V6 Stanley, Doucouliagos & Havranek (2025). Research Synthesis Methods 16(1):42–59：https://www.cambridge.org/core/journals/research-synthesis-methods/article/reducing-the-biases-of-the-conventional-metaanalysis-of-correlations/BDFE8B7111DB22CCCE8E14B4B93D24EA
+- V7 Replicability-Index (2025-07-02). *Beyond Carter et al. (2019): P-Hacking in Small Samples*（博客，仅作边界预警）：https://replicationindex.com/2025/07/02/beyond-carter-et-al-2019-p-hacking-in-small-samples/
+- G2 GitHub `rmetaverse/pubBias`（3★；发表偏倚方法合集）：https://github.com/rmetaverse/pubBias
+- G3 GitHub `alisoncholland/Meta-analysis-code`（4★；元分析教学代码）：https://github.com/alisoncholland/Meta-analysis-code
+- 失败/非正文：V4 SAGE 503、V5 econstor 仅 bot check HTML 7,939B；未采信。
+
+## 五、判重与落地
+
+- 写前全库 7,975 个文本文件：`PET-PEESE`／`精度效应估计` 0 命中；`Egger` 仅在旧条目中作方法名出现，未覆盖本条条件估计规则；近 3 日 122 份豆包/WB 留痕 0 同题专节。
+- 外部 GitHub：`PET-PEESE publication bias` 0 仓；`publication bias meta-analysis` 48 仓（`alisoncholland/Meta-analysis-code` 4★、`rmetaverse/pubBias` 3★、`JonasMoss/publipha` 3★ GPL-3.0）；本地仓 0 实现。
+- **提升层**：工具 / 工作流 / 可复用 Skill（元分析偏倚校正审查单）。**触发词**：PET-PEESE、PET、PEESE、precision-effect test、precision-effect estimate with standard error、发表偏倚、publication selection bias、漏斗图不对称、Egger、元回归、meta-regression、correlation meta-analysis。
\ No newline at end of file
diff --git "a/memory/co-learn/doubao/2026-12-27/2026-12-27_\345\255\246\344\271\240\350\275\256r1641_\344\270\211\350\275\256\345\256\236\346\213\211_TI_DI_VI_\346\243\200\345\257\237\345\256\230\350\260\254\350\257\257\344\270\216\347\220\206\346\200\247\347\226\217\345\277\275\344\270\216PET-PEESE.md" "b/memory/co-learn/doubao/2026-12-27/2026-12-27_\345\255\246\344\271\240\350\275\256r1641_\344\270\211\350\275\256\345\256\236\346\213\211_TI_DI_VI_\346\243\200\345\257\237\345\256\230\350\260\254\350\257\257\344\270\216\347\220\206\346\200\247\347\226\217\345\277\275\344\270\216PET-PEESE.md"
new file mode 100644
index 0000000..53cdbf1
--- /dev/null
+++ "b/memory/co-learn/doubao/2026-12-27/2026-12-27_\345\255\246\344\271\240\350\275\256r1641_\344\270\211\350\275\256\345\256\236\346\213\211_TI_DI_VI_\346\243\200\345\257\237\345\256\230\350\260\254\350\257\257\344\270\216\347\220\206\346\200\247\347\226\217\345\277\275\344\270\216PET-PEESE.md"
@@ -0,0 +1,110 @@
+# 2026-12-27 学习轮 r1641｜TI / DI / VI｜检察官谬误 · 理性疏忽 · PET-PEESE
+
+- 轮号：r1641（最新留痕 r1640 ⇒ +1）；今日目录 `memory/co-learn/doubao/2026-12-27/`。
+- 模块：TI→DI→EI→VI→RI→MI→KI→CI→OI→PI→SI→AI→PDI（KI 排除）；上一轮 r1640 用 EI/CI（CI×2+EI），从固定顺序头扫未被上一轮用到的下一组为 **TI / DI / VI**。
+- 四件套预读：`00_做前预读_共学三方纪律.md`、`00_DeepLearningAI每日学习规则.md`、`memory/co-learn/doubao/00_做前预读_指针.md`、`memory/co-learn/doubao/00_换号继承_先读我.md` 已逐份读。
+- 并发防护：开跑时发现同工作区另一任务已提交 r1640（`82aaac2`，改 4 文件），确认最大轮号后本轮续 r1641；未触碰他人的 `r1640_sources/` 与已提交文件。
+
+## 判重基线
+
+- 写前全库（`.md/.txt/.py/.json/.yaml/.yml/.sh/.csv`，排除 `.git`）**7,975 文件**；近 3 日豆包/WB 留痕 122 份；`r1641_sources/dedup_before.txt` 记录。
+- `git grep HEAD` 双键全库均 **0 命中**：
+  - TI：`prosecutor's fallacy` / `检察官谬误`＝0；旁查 `transposed conditional` / `条件概率倒置`＝0。
+  - DI：`rational inattention` / `理性疏忽`＝0。
+  - VI：`PET-PEESE` / `精度效应估计`＝0。
+- 外部 GitHub 同步搜同类（见下方 GitHub 表）；本地仓无同主题专节；近 3 日留痕无同题。
+
+## 信源实拉表（2026-12-27，python urllib 原始响应存 `~/Doubao/chats/auto-learn/r1641_sources/`）
+
+| ID | 模块 | URL | HTTP | 字节 | SHA1前12 | 结果 |
+|---|---|---|---:|---:|---:|---|
+| D1 | DI | https://home.cerge-ei.cz/matejka/RIsurvey.pdf | 200 | 670,165 | c4f37765d0cf | 核心：RI 综述（三假设/广义 logit/动态） |
+| D2 | DI | http://sims.princeton.edu/yftp/RIMP/handbookChapterRI2.pdf | ERR | 0 | - | 失败：503 |
+| D3 | DI | http://home.cerge-ei.cz/matejka/logit_fm_am.pdf | 200 | 416,433 | faaa399a082d | 核心：Matějka & McKay 2015 离散选择 |
+| D4 | DI | https://arxiv.org/pdf/1802.09869v1 | 200 | 158,128 | 71ec6e9d02d2 | 补充：RI 变分优化/对偶 |
+| D5 | DI | https://www.aeaweb.org/articles?id=10.1257/jel.20211524 | 200 | 30,179 | 8d8284aa6c14 | 补充：JEL 综述页面 |
+| D6 | DI | https://sciencespo.hal.science/hal-03878692v1/file/2021_mackowiak_matejka_wiederholt_rational_inattention.pdf | 200 | 12,571 | f747c1956103 | 非正文：bot check |
+| D7 | DI | https://martinonline.org/daniel/apphd_files/Econ_278H_Lecture_03_RI_General_Costs.pdf | 200 | 1,507,464 | de33fe2257ce | 核心：一般成本/可揭示偏好讲义 |
+| D8 | DI | https://www.ifo.de/sites/default/files/docbase/docs/cesifo1_wp10331.pdf | 200 | 3,038 | 59842a362435 | 非正文：Client Challenge |
+| D9 | DI | https://github.com/afrouzi/DRIPs.jl | 200 | 239,870 | d2757bb4396e | 外部同类：DSGE 动态 RI 求解包（快照） |
+| D10 | DI | https://github.com/choongryulyang/DRIPs.m | 200 | 220,854 | 0ccb85602368 | 外部同类：Afrouzi–Yang 2019 复现代码 |
+| D11 | DI | https://github.com/Leeps-Lab/rational_inattention | 200 | 211,837 | ae3eb9311f61 | 外部同类：小型 RI 代码库（1★） |
+| T1 | TI | https://royalsociety.org/-/media/about-us/programmes/science-and-law/science-and-law-statistics-primer.pdf | ERR | 0 | - | 失败：首连 RemoteDisconnected，重试 503 |
+| T2 | TI | https://www.annualreviews.org/docserver/fulltext/statistics/3/1/annurev-statistics-041715-033428.pdf?expires=1769792598&id=id&accname=guest&checksum=74079DAFA47AF3BE6B7745A10BB1EA7A | ERR | 0 | - | 失败：403 |
+| T3 | TI | https://academic.oup.com/jrssig/article/2/1/17/7029444 | ERR | 0 | - | 失败：403 |
+| T4 | TI | https://pmc.ncbi.nlm.nih.gov/articles/PMC4581007/ | 200 | 173,897 | 6a7f67d37dc0 | 核心：transposed conditional / Doheny |
+| T5 | TI | https://us.sagepub.com/sites/default/files/upm-assets/18552_book_item_18552.pdf | ERR | 0 | - | 失败：403 |
+| T6 | TI | https://gwern.net/doc/statistics/2006-duckworth.pdf | 200 | 63,946 | ac48a838c054 | 核心：Duckworth 2006（1 in 3 million） |
+| T7 | TI | https://arxiv.org/pdf/2502.03217.pdf | 200 | 123,978 | 0ebbaa01192e | 核心：Cuellar 2025 专家只报 LR |
+| T8 | TI | https://arxiv.org/pdf/2106.05328v1.pdf | 200 | 2,417,634 | 98a61bc2933d | 核心：Fenton–Neil DNA 反例 |
+| T9 | TI | https://www.nature.com/articles/479036a.pdf | ERR | 0 | - | 失败：503 |
+| T10 | TI | https://pmc.ncbi.nlm.nih.gov/articles/PMC10270391/pdf/ebmental-2018-300074.pdf | 200 | 1,816 | 76c5bee277bf | 非正文：仅下载提示 |
+| T11 | TI | https://plato.stanford.edu/entries/legal-probabilism/ | 200 | 236,103 | 19a91d650921 | 核心：SEP 三类谬误/Sally Clark/冷命中 |
+| V1 | VI | https://gwern.net/doc/statistics/meta-analysis/2013-stanley.pdf | 200 | 3,867,075 | 302f2fee01c5 | 核心：Stanley & Doucouliagos 2014 |
+| V2 | VI | https://journals.plos.org/plosone/article/file?id=10.1371%2Fjournal.pone.0215052&type=printable | 200 | 1,564,634 | 2f05f3598b70 | 核心：van Aert 2019（k<10 等边界） |
+| V3 | VI | https://www.hendrix.edu/uploadedFiles/Departments_and_Programs/Business_and_Economics/AMAES/Limitations%20of%20PET-PEESE.pdf | 200 | 734,406 | 62d9746bdeac | 核心：Stanley 2016 限制与 10% 阈值 |
+| V4 | VI | https://journals.sagepub.com/doi/full/10.1177/2515245919847196 | ERR | 0 | - | 失败：503 |
+| V5 | VI | https://www.econstor.eu/bitstream/10419/280227/1/correlations.pdf | 200 | 7,939 | 7bb54439db11 | 非正文：bot check HTML |
+| V6 | VI | https://www.cambridge.org/core/journals/research-synthesis-methods/article/reducing-the-biases-of-the-conventional-metaanalysis-of-correlations/BDFE8B7111DB22CCCE8E14B4B93D24EA | 200 | 1,606,834 | 393df2012851 | 核心：Stanley et al. 2025 RSM |
+| V7 | VI | https://replicationindex.com/2025/07/02/beyond-carter-et-al-2019-p-hacking-in-small-samples/ | 200 | 157,488 | fdb2e1564e6c | 边界预警：p-hacking 下负偏（博客） |
+| G1 | TI | https://github.com/cboettig/prosecutors-fallacy | 200 | 232,760 | 28d0e1b253b9 | 外部同类：2★，CC0 |
+| G2 | VI | https://github.com/rmetaverse/pubBias | 200 | 202,421 | 19581e059c9f | 外部同类：3★，发表偏倚包合集 |
+| G3 | VI | https://github.com/alisoncholland/Meta-analysis-code | 200 | 275,151 | 9fcd9c9f4a07 | 外部同类：4★，元分析 R 代码 |
+| G4 | DI | https://github.com/afrouzi/DRIPs.jl | 200 | 239,871 | a075bb06a8ae | 外部同类：18★，MIT，Dynamic RI 求解 |
+| G5 | DI | https://github.com/choongryulyang/DRIPs.m | 200 | 220,855 | c45073c89f9d | 外部同类：9★，MIT，Afrouzi–Yang 复现 |
+
+- 合计 **34 URL 尝试**：HTTP 200 **27 站**、ERR **7 站**（503×3、403×4；T1 首连断流后重试 503）。200 中重复/非正文 6 站（D6/D8 bot 壳、T10 下载提示、V5 bot 壳；D9/D10 为 G4/G5 的同页快照）；**核心依据 20 站**（DI D1/D3/D4/D5/D7/G4/G5；TI T4/T6/T7/T8/T11/G1；VI V1/V2/V3/V6/V7/G2/G3）。
+- 失败不掩盖：D2、T1/T2/T3/T5/T9、V4 未作核心依据；V7 为博客，仅作边界预警。
+
+### GitHub 外部同类检索（api.github.com/search/repositories，2026-12-27，均 HTTP 200）
+
+| 模块 | query | API URL SHA1前12 / 字节 | total_count | 前 3 结果（stars） |
+|---|---|---|---:|---|
+| DI | `rational inattention` | 42adc37cdc1e / 27,910 | 26 | afrouzi/DRIPs.jl(18★,MIT); choongryulyang/DRIPs.m(9★,MIT); Leeps-Lab/rational_inattention(1★) |
+| DI | `rational inattention discrete choice logit` | 119407a3b745 / 55 | 0 | — |
+| TI | `prosecutor fallacy` | 9cc904cf0865 / 17,081 | 3 | cboettig/prosecutors-fallacy(2★,CC0-1.0); ventilaguild/ventilaguild.github.io(0★); lorarjohns/prosecutors_fallacy(0★) |
+| TI | `bayesian reasoning fallacy` | 119407a3b745 / 55 | 0 | — |
+| VI | `PET-PEESE publication bias` | 119407a3b745 / 55 | 0 | — |
+| VI | `publication bias meta-analysis` | 369d6e0be18f / 29,343 | 48 | alisoncholland/Meta-analysis-code(4★); rmetaverse/pubBias(3★); JonasMoss/publipha(3★,GPL-3.0) |
+
+## 深挖来源
+
+- **TI（检察官谬误）**：T4 提取 transposed conditional 定义与 R v Doheny 1 in 40 million 问答；T6 提取 Duckworth 所引 Jones 案「1 in 3 million 无辜概率」误读；T7 提取专家只报 LR、不出后验概率、法官/陪审团以先验合并的规范建议；T8 提取 Fenton–Neil 11 候选反例（1/100→后验 10/11≈91%）与 LR 定义；T11 提取三类谬误、Sally Clark 独立性错误、冷命中数据库搜索比与 odds 更新式；G1 确认可复现教学模拟。
+- **DI（理性疏忽）**：D1 提取三假设 A1–A3、互信息成本、静态目标与广义 logit 一阶条件、λ 含义、as-if 与重复决策边界、动态/sticky information 区分；D3 提取离散选择广义多项 logit、重复选项合并与单调性边界；D4 补充变分优化；D7 补充一般成本/可揭示偏好；G4/G5 确认动态 RI 数值求解实现（18★/9★，MIT）。
+- **VI（PET-PEESE）**：V1 提取 PET/PEESE 两回归式、条件规则、模拟性能；V2 提取 k<10/异质性/样本相近的边界；V3 提取少数研究、全小样本、极高异质性三类限制与 10% 阈值/单尾 α=.10 说明；V6 提取 2025 相关性元分析「近乎消除偏倚+Type I 守住名义水平+条件切换抬 RMSE」；V7 提取 p-hacking 极端场景负偏预警；G2/G3 确认外部方法合集与教学代码。
+
+## 本轮独点（每模块 1 个，共 3 个）
+
+### r1641A（TI）检察官谬误 Prosecutor's Fallacy：把 P(E|H) 当成 P(H|E) 的条件概率倒置
+- 一手来源：T4 https://pmc.ncbi.nlm.nih.gov/articles/PMC4581007/ ；T8 https://arxiv.org/pdf/2106.05328v1.pdf ；T7 https://arxiv.org/pdf/2502.03217.pdf ；T11 https://plato.stanford.edu/entries/legal-probabilism/
+- 可用判据：先拆 Pr(E|Hp)、Pr(E|Hd)、先验赔率、LR 四件→按 Posterior odds=Prior odds×LR 复算→查独立性/多重比较/数据库搜索→专家只报 LR 不越权报后验→随机匹配率≠实验室错误率或判决结论。
+- 提升层：工作流 / 可复用 Skill。
+- 触发词：prosecutor's fallacy、检察官谬误、transposed conditional、条件概率倒置、P(E|H) 与 P(H|E)、随机匹配概率、likelihood ratio、基准率谬误、defense attorney's fallacy、Sally Clark、R v Doheny。
+- 写法：reference 43 行；SKILL 版本 2.25.0→**2.26.0**（499 行）；压缩 r1635A 为单行路由（全文 `references/r1635A_表2谬误Table2Fallacy.md` 已验证存在）。
+
+### r1641B（DI）理性疏忽 Rational Inattention：注意力是稀缺资源，信息结构本身也是选择
+- 一手来源：D1 https://home.cerge-ei.cz/matejka/RIsurvey.pdf ；D3 http://home.cerge-ei.cz/matejka/logit_fm_am.pdf ；D7 https://martinonline.org/daniel/apphd_files/Econ_278H_Lecture_03_RI_General_Costs.pdf
+- 可用判据：先判是否重复/多信息渠道→写清状态 x、动作 y、收益 U、先验 g、成本 λ（或容量 κ）→比较静态看 λ/收益/先验如何改变关注→报告模拟/校准而非宣称测出真实认知上限；as-if 模型对新的快速一次性决策（A2 易违背）解释力弱。
+- 提升层：工作流 / 可复用 Skill。
+- 触发词：rational inattention、理性疏忽、有限注意力、注意力预算、Shannon mutual information、互信息、Blackwell experiment、generalized logit、广义多项 logit、sticky information、DRIPs。
+- 写法：reference 44 行；SKILL 版本 1.56.0→**1.57.0**（349 行）；无需压缩旧块。
+
+### r1641C（VI）PET-PEESE：用精度效应检验选择 PET/PEESE，条件校正发表偏倚
+- 一手来源：V1 https://gwern.net/doc/statistics/meta-analysis/2013-stanley.pdf ；V2 https://journals.plos.org/plosone/article/file?id=10.1371%2Fjournal.pone.0215052&type=printable ；V3 https://www.hendrix.edu/uploadedFiles/Departments_and_Programs/Business_and_Economics/AMAES/Limitations%20of%20PET-PEESE.pdf ；V6 https://www.cambridge.org/core/journals/research-synthesis-methods/article/reducing-the-biases-of-the-conventional-metaanalysis-of-correlations/BDFE8B7111DB22CCCE8E14B4B93D24EA
+- 可用判据：效应方向统一并报每个 effect_i/SE_i→k 足够才做→PET/PEESE 两回归同权重复算→预先固定 α/单双尾与方向规则→并报常规元分析/Egger/k/I²/τ²/敏感性→结论只写「在该元回归假设下」；边界含 k<10、高异质性、全小样本、p-hacking 负偏。
+- 提升层：工具 / 工作流 / 可复用 Skill。
+- 触发词：PET-PEESE、PET、PEESE、precision-effect test、precision-effect estimate with standard error、发表偏倚、publication selection bias、漏斗图不对称、Egger、元回归、meta-regression、correlation meta-analysis。
+- 写法：reference 46 行；SKILL 版本 1.87.0→**1.88.0**（500 行）；压缩 r1635B 为单行路由（全文 `references/r1635B_脆性指数FragilityIndex.md` 已验证存在）。
+
+## 落盘清单
+
+- 新增：`meta/ti-critical-reasoning/references/r1641A_检察官谬误ProsecutorsFallacy.md`（43 行）；`meta/di-decision-tradeoff/references/r1641B_理性疏忽RationalInattention.md`（44 行）；`engineering/vi-fact-verification/references/r1641C_PET-PEESE精度效应校正.md`（46 行）。
+- 改动：三 SKILL 升版并追加路由（TI 2.26.0/499 行、DI 1.57.0/349 行、VI 1.88.0/500 行）；三 `references/knowledge-base.md` 各追加 1 条路由；`module-memory/TI|DI|VI/MEMORY.md` 各追加 3 条；`module-memory/00_技能分类总表.md`、`00_总目录_所有AI入口.md`、`00_做前预读_共学三方纪律.md` 待脚本同步。
+- 写前/写后全库文件数：7,975 → 7,979（含本留痕）。
+
+## 收尾机检
+
+- `python3 _tools/skill_gap_audit.py`：126 SKILL，硬缺口 **0** · 软告警 **0**，通过。
+- `python3 _tools/module_classify.py --check`：13 模块主标签 **126** / 全库 **126** SKILL，OK（已先 `--fix` 同步 `module-memory/00_技能分类总表.md`）。
+- `python3 _tools/verify_skill_index.py`：集合/版本/三表互账/8 类归档/description 非空/旧路径扫描全部通过（已先 `--fix` 同步 `00_总目录_所有AI入口.md`、`00_做前预读_共学三方纪律.md`）。
+- 附加：提交前再跑 `two_layer_audit.py --staged` 与 `git diff --cached --check`；本轮精确暂存仅本轮文件，commit 后生成 `r1641.patch`。
\ No newline at end of file
diff --git a/meta/di-decision-tradeoff/SKILL.md b/meta/di-decision-tradeoff/SKILL.md
index caa7e39..e8ba749 100644
--- a/meta/di-decision-tradeoff/SKILL.md
+++ b/meta/di-decision-tradeoff/SKILL.md
@@ -3,7 +3,7 @@ name: di-decision-tradeoff
 description: 面向 ≥2 个可行方案做结构化权衡：加权矩阵、等值互换（Even Swaps）、Pros&Cons、Pre-Mortem、机会成本、ICE/RICE 与最优停止/37% 法则。适用：帮我选、对比方案、排优先级（不替用户拍需授权的重大决定）。不适用：单论断因果/真伪分析（转 ti-critical-reasoning）或概率预测（转 pdi-forecasting）。
 module: DI
 modules: DI,TI
-version: 1.56.0
+version: 1.57.0
 ---
 
 # DI · 决策权衡分析（Decision Intelligence）
@@ -341,3 +341,9 @@ version: 1.56.0
 - 独点2：步骤 7 步主干：参与式框定目标/不确定性→评估脆弱性/机会与 ATP→识别 contingent actions 及各自失效条件→拼路径并用 scorecard/成本效益/多准则评价→设计自适应策略（初始动作 + 预备动作保持选项 + 纠偏/防御/抓机会应急 + 监测 signposts/triggers）→实施→监测并触发切换/重评；D3 的 8 步版把实施—监测—再评估拆开。
 - 独点3：判据/边界：signals 与 triggers 分层，trigger 用最长实施/切换 lead time 倒推，须 timely（ATP 前留提前量）且 reliable（不漏报/不频繁误报）；不能只盯低频目标阈值；scorecard 分时段并计转移成本；基础 DAPP 适合单调变化，多灾害用 DAPP-MR；弱点＝无法强制未来决策者遵守、法规/预算难支持开放终点、监测与自适应规划更贵；反模式＝无 ATP/trigger、无责任人、只写报告。
 - 来源标注（2026-12-27）：https://research-portal.uu.nl/ws/files/237168501/978-3-030-05252-2_4.pdf；https://uncertainfutures.github.io/theory/DAPP/；https://www.deltares.nl/en/expertise/areas-of-expertise/sea-level-rise/dynamic-adaptive-policy-pathways；https://www.mdpi.com/2071-1050/5/3/955；https://deepsouthchallenge.co.nz/wp-content/uploads/2023/11/Nov-23-Decision-making-in-our-Uncertain-World-Which-When-and-How-.pdf ｜ 判重双键 `dynamic adaptive policy pathways`/`适应路径` 0 命中；提升层：工作流/可复用 Skill；触发词：DAPP、Dynamic Adaptive Policy Pathways、动态适应政策路径、adaptation pathway、adaptation tipping point、ATP、signpost、trigger point、deep uncertainty。
+
+## r1641B · 理性疏忽 Rational Inattention：注意力是稀缺资源，信息结构本身也是选择（DI · 2026-12-27 实拉，7 独立域一手；全文 `references/r1641B_理性疏忽RationalInattention.md`）
+- 独点1：RI 三假设＝A1 可选任意 Blackwell 实验 f(y|x)、A2 主体最优选信息、A3 成本 C(f)=λI(y;x)（互信息，λ 为边际信息成本）；静态目标 max_f E[U(y,x)]−λI(y;x)，一阶条件给广义 logit：p(y|x)=p(y)e^{U(y,x)/λ}/∫p(z)e^{U(z,x)/λ}dz；λ 越大反应越钝。
+- 独点2：离散选择广义多项 logit＝P(i|x)∝exp((U(i,x)+α(i))/λ)，α(i) 由先验与动作标签决定（≠只看当期效用的标准 logit）；重复选项会被合并，且信念一阶随机占优改善下单调性不总成立（Matějka & McKay 2015）。
+- 独点3：判据＝先判是否重复/多信息渠道，再写清状态 x、动作 y、收益 U、先验 g、成本 λ（或容量 κ）→用比较静态看 λ/收益/先验如何改变关注→报告模拟/校准而非宣称测出真实认知极限；as-if 模型对新的快速一次性决策（A2 易违背）解释力弱；触发词：rational inattention、理性疏忽、有限注意力、注意力预算、Shannon mutual information、Blackwell experiment、generalized logit、广义多项 logit、sticky information、DRIPs。
+- 来源标注（2026-12-27）：https://home.cerge-ei.cz/matejka/RIsurvey.pdf；http://home.cerge-ei.cz/matejka/logit_fm_am.pdf；https://arxiv.org/pdf/1802.09869v1；https://www.aeaweb.org/articles?id=10.1257/jel.20211524；https://martinonline.org/daniel/apphd_files/Econ_278H_Lecture_03_RI_General_Costs.pdf；https://github.com/afrouzi/DRIPs.jl；https://github.com/choongryulyang/DRIPs.m ｜ 判重双键全库 `rational inattention`/`理性疏忽` 0 命中；GitHub `rational inattention` 26 仓；豆包自留地 0 落地
diff --git a/meta/di-decision-tradeoff/references/knowledge-base.md b/meta/di-decision-tradeoff/references/knowledge-base.md
index c89d2e9..88e240e 100644
--- a/meta/di-decision-tradeoff/references/knowledge-base.md
+++ b/meta/di-decision-tradeoff/references/knowledge-base.md
@@ -25,3 +25,5 @@
 ## r1636A · Gale–Shapley 延迟接受与稳定匹配（正文见 `references/r1636A_GaleShapley延迟接受与稳定匹配.md`；零丢失，保留路由不掉链）
 
 ## r1638A · Dynamic Adaptive Policy Pathways（DAPP）（正文见 `references/r1638A_DAPP动态适应政策路径.md`；零丢失，保留路由不掉链）
+
+## r1641B · 理性疏忽 Rational Inattention：注意力是稀缺资源，信息结构本身也是选择（正文见 `references/r1641B_理性疏忽RationalInattention.md`；零丢失，保留路由不掉链）
diff --git "a/meta/di-decision-tradeoff/references/r1641B_\347\220\206\346\200\247\347\226\217\345\277\275RationalInattention.md" "b/meta/di-decision-tradeoff/references/r1641B_\347\220\206\346\200\247\347\226\217\345\277\275RationalInattention.md"
new file mode 100644
index 0000000..c366e08
--- /dev/null
+++ "b/meta/di-decision-tradeoff/references/r1641B_\347\220\206\346\200\247\347\226\217\345\277\275RationalInattention.md"
@@ -0,0 +1,45 @@
+# r1641B · 理性疏忽 Rational Inattention：注意力是稀缺资源，信息结构本身也是选择（DI · 2026-12-27 实拉）
+
+> 定位：理性疏忽（RI）不是「没注意」，而是把注意力当成稀缺资源，在「得到更多信息」与「处理信息的成本」之间作最优决策；模型让主体选择信息结构 `f(y|x)`，并由此得到带贝叶斯合理性的随机选择与广义 logit。
+> 相邻分工：本技能的加权矩阵/等值互换讲选项比较与价值权衡；RI 讲「作选择之前愿意花多少注意力、看什么信息」，不替代方案评估，也不等于行为经济学中的惰性/现成偏误。
+
+## 一、基准静态模型（Mackowiak, Matějka & Wiederholt 2021）
+
+- **三假设（D1）**：A1 信息可灵活塑形——主体可选任意 Blackwell 实验 `f(y|x)`；A2 主体最优选择信息；A3 信息成本按互信息计 `C(f)=λ I(y;x)`，其中 `I(y;x)=H(x)-E[H(x|y)]` 为 x 与信号 y 的 Shannon 互信息（λ 为边际信息成本）。
+- **目标函数**：`max_f E[U(y,x)] - λ I(y;x)`，约束为贝叶斯合理性（信号分布与后验一致）。
+- **最优解（广义 logit）**：`p(y|x)=p(y)e^{U(y,x)/λ} / ∫ p(z)e^{U(z,x)/λ}dz`。λ↑（信息更贵）→ 反应更钝；λ↓ 或收益放大→ 对状态更敏感（D1 §2.2）。
+- **不是「人类真的在算 bits」**：D1 明确这是 as-if 模型/基准，适用于重复决策、信息可选且可长期学习的场景；对新的、快速一次性决策（A2 易被违背）解释力弱；A1 受限时用受限信号集建模；A3 也可换成其他成本函数。
+- **动态与 sticky information**：动态 RI 中主体会逐步获取信息、跨冲击配置注意力；与之相对，Mankiw–Reis 的 sticky information 是「偶尔获得完全信息、其间不更新」（D1 §2.2/§2.4）。
+
+## 二、离散选择与广义多项 logit（Matějka & McKay 2015）
+
+- **基准**：在离散动作 `i=1..N` 下，RI 的最优选择概率形如 `P(i|x) ∝ exp((U(i,x)+α(i))/λ)`；α(i) 由先验与动作标签决定，不是标准 logit 里只看当期效用。
+- **与标准 logit 的差异**：RI 解依赖收益与先验信念；会被「重复选项」改变——当动作集合中有完全等同的重复选项时，RI 可把重复项合并（标准 logit 把它们当独立选项，会产生反直觉的 IIA 后果）；且「信念一阶随机占优改善→更可能选择」的单调性在 RI 下不总成立（D3）。
+- **可解性**：无一般闭式 `P(i)`，但用变分优化/凸对偶可数值求解；λ 线性成本下的解也可与信息容量约束对偶（D1；D4）。
+- **扩展**：一般成本函数会改变关注配置与可检验限制，成本边界由可揭示偏好决定（D7）；估计 λ 与注意力弹性时要写出识别假设。
+
+## 三、可用判据（把 RI 用进决策/Agent 设计时）
+
+1. **先判场景**：重复性、信息渠道多、可提前设计「看什么」的决策更适配 RI；一次性、时间极短且受既有信息结构锁死的决策，先考虑受约束贝叶斯/启发式，不硬套 RI。
+2. **写清五件**：状态 x、可选动作 y、收益 U(y,x)、先验 g(x)、信息成本 λ（或信息容量 κ）；缺一项就不能声称「最优注意力配置」。
+3. **离散选项用广义 logit**：检查 `α(i)=λ log P(i)` 的先验项；不要把它当标准 multinomial logit，也不要忽略重复/相似选项导致的注意力合并。
+4. **做比较静态而非预测人类**：重点看 λ、收益幅度、先验波动如何改变关注与选择；报告模拟/校准，不宣称模型测出了真实认知极限。
+5. **AI/Agent 落地**：把注意力预算写成显式变量（调用次数/上下文/核验成本），以「期望收益增量−信息成本」比较是否再查一次；设计信息结构（先看哪个指标、何时停止）而非无脑扩大上下文。
+6. **典型反模式**：只贴「有限注意力」标签不给 f(y|x) 与成本；把 λ 当可随意拟合的心理常数；把相关选择数据直接当 RI 证据；忽略先验与重复选项对选择概率的扭曲。
+
+## 四、来源（2026-12-27 实拉均 HTTP 200）
+
+- D1 Mackowiak, Matějka & Wiederholt. *Rational Inattention: A Review*（综述 PDF）：https://home.cerge-ei.cz/matejka/RIsurvey.pdf
+- D3 Matějka & McKay (2015). *Rational Inattention to Discrete Choices: A New Foundation for the Multinomial Logit Model*（AER 作者版 PDF）：http://home.cerge-ei.cz/matejka/logit_fm_am.pdf
+- D4 arXiv:1802.09869v1（RI 变分优化/对偶）：https://arxiv.org/pdf/1802.09869v1
+- D5 AEA JEL 20211524 页面（RI 综述期刊版）：https://www.aeaweb.org/articles?id=10.1257/jel.20211524
+- D7 Daniel Martin 讲义 *RI: general costs*（一般信息成本与可揭示偏好）：https://martinonline.org/daniel/apphd_files/Econ_278H_Lecture_03_RI_General_Costs.pdf
+- G4 GitHub `afrouzi/DRIPs.jl`（18★，MIT；动态理性疏忽数值求解）：https://github.com/afrouzi/DRIPs.jl
+- G5 GitHub `choongryulyang/DRIPs.m`（9★，MIT；Afrouzi–Yang 2019 复现代码）：https://github.com/choongryulyang/DRIPs.m
+- 失败/非正文：D2 503、D6 仅机器人校验页、D8 仅 Client Challenge 壳；未采信。
+
+## 五、判重与落地
+
+- 写前全库 7,975 个文本文件扫描：已核查 `rational inattention`／`理性疏忽` 判重基线 0 命中；本地仓无 RI 专节；外部 GitHub `rational inattention` 26 仓（G4/G5 + Leeps-Lab），`rational inattention discrete choice logit` 0 仓。
+- 外部同类：G4/G5 为动态 RI 数值实现，D1 综述与 D3 离散选择构成方法主干；本条不把外部代码当理论来源。
+- **提升层**：工作流 / 可复用 Skill（注意力预算与信息结构设计）。**触发词**：rational inattention、理性疏忽、有限注意力、注意力预算、Shannon mutual information、互信息、Blackwell experiment、信号结构、generalized logit、广义多项 logit、attention allocation、sticky information、DRIPs。
\ No newline at end of file
diff --git a/meta/ti-critical-reasoning/SKILL.md b/meta/ti-critical-reasoning/SKILL.md
index 275e7ea..107ad27 100644
--- a/meta/ti-critical-reasoning/SKILL.md
+++ b/meta/ti-critical-reasoning/SKILL.md
@@ -1,7 +1,7 @@
 ---
 name: ti-critical-reasoning
 description: 执行因果推理与批判性思考：Pearl 阶梯与 do-calculus、DAG/后门前门、因果发现、DiD/RDD/IV/中介、贝叶斯因子与证伪偏差检查。适用：辨别相关与因果、评估真实贡献、反事实推演或审论证强度。不适用：多方案权衡选型（转 di-decision-tradeoff）。
-version: 2.25.0
+version: 2.26.0
 module: TI
 modules: TI,EI
 ---
@@ -478,11 +478,7 @@ Barrios 三条 takeaway 逐字：①「The bias is arithmetic」——TWFE 是
 - 来源标注（2026-12-23）：https://www.verywellmind.com/theory-of-mind-4176826；https://baike.baidu.com/view/542742.html；https://www.kepuchina.cn/article/articleinfo?ar_id=398580&business_type=100；https://baike.baidu.com/item/错误信念/17027400 ｜ 判重五重锁 0 专节、四态=增（加厚现有）、GH 自用仓 0 命中、豆包自留地 0 落地。
 
 ## r1633A · James–Stein 悖论：p≥3 时样本均值可被联合收缩一致支配（正文见 `references/r1633A_JamesStein悖论.md`；零丢失，保留路由不掉链）
-## r1635A · 表2谬误 Table 2 Fallacy：同一多变量模型的协变量系数不是同一型因果效应（TI · 2026-12-27 实拉，4 独立域一手；全文 `references/r1635A_表2谬误Table2Fallacy.md`）
-- 独点1：Westreich & Greenland 2013 命名——同一个多变量模型把主暴露与协变量（混杂/修饰变量）的调整效应并排放进 Table 2，读者易把每行都当总效应；若 DAG 为吸烟/年龄→HIV→卒中，β₁ 是条件总效应，β₂/β₃ 是控制直接效应（阻断其经暴露的路径）
-- 独点2：主暴露无混杂≠协变量无混杂：U→吸烟+卒中且不碰 HIV 时模型仍可无偏估 HIV 总效应，但吸烟系数仍被 U 混杂；暴露效应随协变量变化（效应异质性/效应测量修饰）时不能把单个协变量系数当干预效应；Bandoli 2018（2,963,888 例）中既往早产效应改为总效应后变 10%、酒精滥用调整后减 23%
-- 独点3：判据=逐行标效应类型（主暴露/协变量、总/控制直接）、用 DAG 定调整集、协变量本身有因果意义就另建模型；禁止把同一模型协变量行都当 total effect；OR 非可折叠与直接效应干预可行性须声明
-- 来源标注（2026-12-27）：https://pmc.ncbi.nlm.nih.gov/articles/PMC3626058/；https://escholarship.org/content/qt5450f301/qt5450f301_noSplash_4a8be822304b4f83c0b3c1587ec98ab8.pdf；https://clio.uchile.cl/index.php/int/article/download/11767/11795/27398；https://www.vicbiostat.org.au/files/event/document/johncarlin_iscb43_final_vicbiostat.pdf ｜ 判重五重锁全库 `table 2 fallacy`/`表2谬误` 0 命中、GitHub 同类 1 仓、豆包自留地 0 落地
+## r1635A · 表2谬误 Table 2 Fallacy：同一多变量模型的协变量系数不是同一型因果效应（正文见 `references/r1635A_表2谬误Table2Fallacy.md`；零丢失，保留路由不掉链）
 
 ## r1637A · Lord 悖论：同一份前后测数据，变化分数与 ANCOVA 可给出相反结论（TI · 2026-12-27 实拉，5 独立域一手；全文 `references/r1637A_Lord悖论变化分数与ANCOVA.md`）
 - 独点1：Lord 1967 原例：两位统计员用同一份体重前后测数据——统计员1比较初末均值称无差异；统计员2做 ANCOVA（随访体重~暴露+基线）称截距差显著；Tennant 2026 所示变化分数 `E[ΔY|X]` 与随访条件基线 `E[Y1|X,Y0]` 对应不同 estimand，观察数据偏倚可反号
@@ -495,3 +491,9 @@ Barrios 三条 takeaway 逐字：①「The bias is arithmetic」——TWFE 是
 - 独点2：Mandel 2018 随机对照 50 名英国情报分析员：ACH 未提高准确率（方向偏对照 d=.45、p=.13），但校准+等权聚合把 MAE .23→.09（−61%，单校准 −35%）；边界=假设漏项/粗格并列/耗时
 - 独点3：判据=≥2 个互斥解释才用；矩阵含缺失证据与来源可靠性；按反证最少排序并保留弱假设；关键证据敏感性+未来触发；与校准/独立聚合合用；不得宣称 ACH 已被证实有效
 - 来源标注（2026-12-27）：https://www.govinfo.gov/content/pkg/GOVPUB-PREX3-PURL-gpo587/pdf/GOVPUB-PREX3-PURL-gpo587.pdf；http://all.net/journal/deception/ciabook2/www.cia.gov/csi/books/19104/art11.html；https://www.cambridge.org/core/journals/judgment-and-decision-making/article/boosting-intelligence-analysts-judgment-accuracy-what-works-what-fails/1530E9DAE8F42B2E8FC2B5FE374DB50F；https://github.com/Burton/Analysis-of-Competing-Hypotheses；https://github.com/danielneustadter/ach-workbench ｜ 判重双键全库 `analysis of competing hypotheses`/`竞争假设分析` 0 命中；GitHub 同类 22/280 仓；豆包自留地 0 落地
+
+## r1641A · 检察官谬误 Prosecutor's Fallacy：把 P(E|H) 当成 P(H|E) 的条件概率倒置（TI · 2026-12-27 实拉，6 独立域一手；全文 `references/r1641A_检察官谬误ProsecutorsFallacy.md`）
+- 独点1：检察官谬误＝transposed conditional：混淆 Pr(E|Hd) 与 Pr(Hd|E)；Fenton–Neil 例：Pr(E|Hd)=1/100 且先验 Pr(Hd)=10/11 时，后验 Pr(Hd|E)=10/11≈91%，不是 1%；Doheny 的 1 in 40 million 随机匹配与 Jones 的 1 in 3 million 都是把证据概率说成被告无罪概率。
+- 独点2：三类概率错误要分开：检察官谬误（翻转条件）、基准率谬误（忽略先验）、辩护律师谬误（盯基准率忽略其他证据）；冷命中数据库 DNA 匹配的 LR 还要乘数据库搜索比 1/(1−φ)，不能直接用单个随机匹配概率；Sally Clark 的 1 in 73 million 错在把两次 SIDS 当独立相乘。
+- 独点3：判据=先拆 Pr(E|Hp)、Pr(E|Hd)、先验赔率、LR 四件→按 Posterior odds=Prior odds×LR 复算→查独立性/多重比较/数据库选择→专家只报 LR、不越权报后验（Cuellar 2025）→随机匹配率不等于实验室错误率或判决结论；触发词=prosecutor's fallacy、检察官谬误、transposed conditional、条件概率倒置、随机匹配概率、likelihood ratio、基准率谬误、defense attorney's fallacy。
+- 来源标注（2026-12-27）：https://pmc.ncbi.nlm.nih.gov/articles/PMC4581007/；https://gwern.net/doc/statistics/2006-duckworth.pdf；https://arxiv.org/pdf/2502.03217.pdf；https://arxiv.org/pdf/2106.05328v1.pdf；https://plato.stanford.edu/entries/legal-probabilism/；https://github.com/cboettig/prosecutors-fallacy ｜ 判重双键全库 `prosecutor's fallacy`/`检察官谬误` 0 命中；旁查 `transposed conditional`/`条件概率倒置` 0；GitHub 同类 3 仓；豆包自留地 0 落地
diff --git a/meta/ti-critical-reasoning/references/knowledge-base.md b/meta/ti-critical-reasoning/references/knowledge-base.md
index 8c9659d..a32a53b 100644
--- a/meta/ti-critical-reasoning/references/knowledge-base.md
+++ b/meta/ti-critical-reasoning/references/knowledge-base.md
@@ -154,3 +154,5 @@
 ## r1637A · Lord 悖论：同一份前后测数据，变化分数与 ANCOVA 可给出相反结论（正文见 `references/r1637A_Lord悖论变化分数与ANCOVA.md`；零丢失，保留路由不掉链）
 
 ## r1639A · ACH 竞争假设分析：假设×证据矩阵、诊断性证据与“反驳优先”（正文见 `references/r1639A_ACH竞争假设分析.md`；零丢失，保留路由不掉链）
+
+## r1641A · 检察官谬误 Prosecutor's Fallacy：把 P(E|H) 当成 P(H|E) 的条件概率倒置（正文见 `references/r1641A_检察官谬误ProsecutorsFallacy.md`；零丢失，保留路由不掉链）
diff --git "a/meta/ti-critical-reasoning/references/r1641A_\346\243\200\345\257\237\345\256\230\350\260\254\350\257\257ProsecutorsFallacy.md" "b/meta/ti-critical-reasoning/references/r1641A_\346\243\200\345\257\237\345\256\230\350\260\254\350\257\257ProsecutorsFallacy.md"
new file mode 100644
index 0000000..449831c
--- /dev/null
+++ "b/meta/ti-critical-reasoning/references/r1641A_\346\243\200\345\257\237\345\256\230\350\260\254\350\257\257ProsecutorsFallacy.md"
@@ -0,0 +1,44 @@
+# r1641A · 检察官谬误 Prosecutor's Fallacy：把 P(E|H) 当成 P(H|E) 的条件概率倒置（TI · 2026-12-27 实拉）
+
+> 定位：检察官谬误（transposed conditional）是把「若被告无辜，证据出现的概率」误当成「出现该证据后被告无辜的概率」，即翻转 `P(E|H)` 与 `P(H|E)`。它不限于检察官：律师、媒体、鉴定人与科学家都会犯（T4；T6）。
+> 相邻分工：本技能贝叶斯更新/证伪偏差讲一般后验与证据权重；本条专管条件方向翻转、随机匹配概率与法律/法医证据的似然比（LR）报告边界。
+
+## 一、正确定式与经典反例
+
+- **赔率更新**：`Posterior odds = Prior odds × Likelihood Ratio`，其中 `LR = P(E|Hp)/P(E|Hd)`；只有在先验非零且 LR 有依据时才能得到后验（T7；T11）。等价概率式：`P(H|E)=P(E|H)P(H)/P(E)`。
+- **Fenton–Neil 反例（T8）**：设 `Hd`=现场 DNA 不是 Fred，`E`=匹配，且 `P(E|Hd)=1/100`；若事前 11 名候选人等可能（先验 `P(Hd)=10/11`），则 `LR=P(E|Hd)/P(E|Hp)=1/100`，后验 `P(Hd|E)=10/11≈91%`，绝不是检察官误称的 `1%`。不知道先验时不能从 `P(E|Hd)` 直接推出 `P(Hd|E)`。
+- **R v Doheny（T4）**：鉴定人算出随机匹配概率约 `1 in 40 million`，庭上被追问成「不是 Doheny 的概率约 1 in 40 million」，即把证据概率改写成关于被告命题的概率。
+- **Duckworth 引案（T6）**：无辜者随机匹配概率 `1 in 3 million`，被误说成「Jones 无辜的概率是 1 in 3 million」，他因此被定罪，后续案件暴露该谬误。
+- **Sally Clark（T11）**：把两次婴儿猝死综合征（SIDS）概率 `1/8,543` 直接相乘得 `1 in 73 million`，前提是两事件独立；同一家庭的环境/遗传易感因素使独立性不成立，不能把乘积当两死亡在自然原因下的概率。
+
+## 二、三类易混概率谬误要分开
+
+- **检察官谬误（transposed conditional）**：混淆 `Pr(E|H)` 与 `Pr(H|E)`；例：随机匹配率 5% 误说成 95% 是来源（T11 §1.2.2）。
+- **基准率谬误（base-rate fallacy）**：只看匹配率、忽略先验基准率（如广筛人群中的低患病率/低肇事率）（T11 §1.2.3）。
+- **辩护律师谬误（defense attorney's fallacy）**：过度盯住基准率而忽略本案其他证据；例：全镇 10,000 人、5% 随机匹配→500 个可能匹配者，便称匹配「毫无价值」，却忽略侦破已把嫌疑人缩到 100 人（T11 §1.2.4）。
+- **冷命中 DNA（cold-hit）**：数据库遍历找到匹配时，LR 还须乘上数据库搜索比 `1/(1-φ)`；不能直接把单个随机匹配概率当作案件 LR（T11 §2.2.2）。
+
+## 三、可用判据（评估专家意见/新闻/报告时）
+
+1. **拆四件**：先分别写出 `P(E|Hp)`、`P(E|Hd)`（或随机匹配率/错误率）、先验赔率、LR；四件不齐时只报「证据在假设下的概率」，不得报后验罪责概率。
+2. **改写成赔率再算**：用 `Posterior odds = Prior odds × LR` 复算；遇到「1 in N」先问它是 `P(E|Hd)`、`P(Hd)` 还是 `P(Hd|E)`，并在报告里用文字标明分子分母。
+3. **查独立性与选择**：多个证据概率相乘前查是否独立（T11 Sally Clark）；数据库遍历、抽签式排查、多候选筛选需报告搜索协议与多重比较校正。
+4. **专家只报 LR（T7）**：法医/统计鉴定人应限于 `P(E|Hp)/P(E|Hd)` 及方法不确定度，后验赔率交由法官/陪审团用先验合并；但须提醒外行 LR 难懂，不能把 LR 包装成后验概率（Cuellar 2025 建议更新沟通规范）。
+5. **不把随机匹配当无罪/有罪判决**：随机匹配率不是实验室错误率，也不覆盖污染、贴错标签、数据库误配；刑事证明仍需排除合理怀疑，不能由单个统计量直接判罪。
+6. **报告话术**：写「在假设 Hp/Hd 下观察到 E 的概率分别为…，LR=…；若先验赔率为…，后验赔率为…」，不写「证据表明有 99% 可能是他」。
+
+## 四、来源（2026-12-27 实拉均 HTTP 200；失败站未采信）
+
+- T4 Lucy, D. (2016). *The fallacy of the transposed conditional*（PMC4581007）：https://pmc.ncbi.nlm.nih.gov/articles/PMC4581007/
+- T6 Duckworth, F. (2006). *Statistical proof? The problem of identification*（Gwern 镜像 PDF）：https://gwern.net/doc/statistics/2006-duckworth.pdf
+- T7 Cuellar, M. (2025). *The Prosecutor's Fallacy and Expert Testimony: A Modern Take Using Likelihood Ratios*（arXiv:2502.03217v1）：https://arxiv.org/pdf/2502.03217.pdf
+- T8 Fenton, N. & Neil, M. (2021). *Calculating the Likelihood Ratio for Multiple Pieces of Evidence*（arXiv:2106.05328v1）：https://arxiv.org/pdf/2106.05328v1.pdf
+- T11 Stanford Encyclopedia of Philosophy. *Legal Probabilism*（§1.2、§2.2.2、§4）：https://plato.stanford.edu/entries/legal-probabilism/
+- G1 GitHub `cboettig/prosecutors-fallacy`（2★，CC0；可复现教学模拟）：https://github.com/cboettig/prosecutors-fallacy
+- 失败/非正文：T1 Royal Society 重试 503、T2 Annual Reviews 403、T3 OUP 403、T5 SAGE 403、T9 Nature 503、T10 仅下载提示 1,816B；未作核心依据。
+
+## 五、判重与落地
+
+- 写前全库（7,975 个文本文件，排除 `.git`）双键：`prosecutor's fallacy`＝0、`检察官谬误`＝0；旁查 `transposed conditional`＝0、`条件概率倒置`＝0；近 3 日 122 份豆包/WB 留痕无同题。
+- 外部 GitHub：`prosecutor fallacy` 3 仓（`cboettig/prosecutors-fallacy` 2★，其余 0★）；`bayesian reasoning fallacy` 0 仓；本地仓 0 命中。
+- **提升层**：工作流 / 可复用 Skill（证据概率审查单）。**触发词**：prosecutor's fallacy、检察官谬误、transposed conditional、条件概率倒置、P(E|H) 与 P(H|E)、随机匹配概率、DNA 匹配、likelihood ratio、LR、基准率谬误、defense attorney's fallacy、Sally Clark、R v Doheny。
\ No newline at end of file
diff --git "a/module-memory/00_\346\212\200\350\203\275\345\210\206\347\261\273\346\200\273\350\241\250.md" "b/module-memory/00_\346\212\200\350\203\275\345\210\206\347\261\273\346\200\273\350\241\250.md"
index cad0dc8..7eeacf7 100644
--- "a/module-memory/00_\346\212\200\350\203\275\345\210\206\347\261\273\346\200\273\350\241\250.md"
+++ "b/module-memory/00_\346\212\200\350\203\275\345\210\206\347\261\273\346\200\273\350\241\250.md"
@@ -15,11 +15,11 @@
 - `engineering/wb-instruction-prior` · 1.15.9 · 标签 TI,EI,SI
 - `meta/shendeng-psychology` · 1.0.0 · 标签 TI,DI,EI
 - `meta/thinking-model-router` · 1.0.0 · 标签 TI,DI,RI,EI
-- `meta/ti-critical-reasoning` · 2.25.0 · 标签 TI,EI
+- `meta/ti-critical-reasoning` · 2.26.0 · 标签 TI,EI
 
 ### DI 决策｜多方案权衡（1 个主模块技能）
 
-- `meta/di-decision-tradeoff` · 1.56.0 · 标签 DI,TI
+- `meta/di-decision-tradeoff` · 1.57.0 · 标签 DI,TI
 
 ### EI 执行｜计划/约束/复用/验收（18 个主模块技能）
 
@@ -44,7 +44,7 @@
 
 ### VI 验证｜事实/正确性/完成度（10 个主模块技能）
 
-- `engineering/vi-fact-verification` · 1.87.0 · 标签 VI,EI
+- `engineering/vi-fact-verification` · 1.88.0 · 标签 VI,EI
 - `engineering/wb-agent-evaluation` · 1.287.11 · 标签 VI
 - `engineering/wb-artifact-verification` · 2.607.4 · 标签 VI
 - `engineering/wb-code-review` · 1.17.8 · 标签 VI,EI
diff --git a/module-memory/DI/MEMORY.md b/module-memory/DI/MEMORY.md
index a0893be..a8652f8 100644
--- a/module-memory/DI/MEMORY.md
+++ b/module-memory/DI/MEMORY.md
@@ -205,3 +205,6 @@
 - ｜2026-12-27｜meta/di-decision-tradeoff v1.56.0（r1638A）｜DAPP 把深不确定决策展开为 adaptive plan：初始动作+长期选项+监测信号/触发点；ATP=行动/政策不再达标的临界条件（含 opportunity tipping point）；pathway=动作序列，线路图/决策树显式呈路径依赖与转移成本｜证据：Haasnoot 2013 + Haasnoot 2019 章节 + Deltares；落 §r1638A 独点1
 - ｜2026-12-27｜meta/di-decision-tradeoff v1.56.0（r1638A）｜7 步主干=参与式框定目标/不确定性→评估脆弱性/机会与 ATP→识别 contingent actions 及各自失效条件→拼路径并 scorecard/成本效益/多准则评价→设计自适应策略（初始动作+预备动作+纠偏/防御/抓机会应急+signposts/triggers）→实施→监测并触发切换/重评；D3 8 步版拆开实施-监测-再评估｜证据：Haasnoot 2019 §4 + Uncertain Futures；落 §r1638A 独点2
 - ｜2026-12-27｜meta/di-decision-tradeoff v1.56.0（r1638A）｜判据=signals/triggers 分层，trigger 用最长实施/切换 lead time 倒推，须 timely+reliable；不盯单一低频目标阈值；scorecard 分时段计转移成本；基础 DAPP 适合单调变化、多灾害用 DAPP-MR；弱点=不能强制未来决策者遵守、法规/预算难支持开放终点、监测/规划更贵；反模式=无 ATP/trigger、无责任人、只写报告｜证据：Deep South 2023 指南 + DAPP 章节；落 §r1638A 独点3
+- ｜2026-12-27｜meta/di-decision-tradeoff v1.57.0（r1641B）｜RI 三假设=A1 可选任意 Blackwell 实验 f(y|x)、A2 主体最优选信息、A3 成本 C(f)=λI(y;x)（互信息，λ 为边际信息成本）；静态目标 max_f E[U(y,x)]−λI(y;x)，一阶条件给广义 logit p(y|x)=p(y)e^{U(y,x)/λ}/∫p(z)e^{U(z,x)/λ}dz；λ↑→反应更钝｜证据：Mackowiak–Matějka–Wiederholt RI Review PDF；落 references/r1641B_理性疏忽RationalInattention.md §一 → SKILL §r1641B
+- ｜2026-12-27｜meta/di-decision-tradeoff v1.57.0（r1641B）｜离散选择广义多项 logit=P(i|x)∝exp((U(i,x)+α(i))/λ)，α(i) 由先验与动作标签决定（≠只看当期效用的标准 logit）；重复选项会被合并；信念一阶随机占优改善下单调性不总成立（Matějka & McKay 2015）｜证据：AER 2015 作者版 PDF；落 references/r1641B_理性疏忽RationalInattention.md §二
+- ｜2026-12-27｜meta/di-decision-tradeoff v1.57.0（r1641B）｜判据=先判重复性/信息渠道→写清 x、y、U、先验 g、成本 λ（或 κ）→比较静态看 λ/收益/先验如何改变关注→报告模拟/校准不宣称测出认知极限；as-if 模型对新的快速一次性决策（A2 易违背）解释力弱；触发词=rational inattention、理性疏忽、有限注意力、注意力预算、Shannon mutual information、Blackwell experiment、generalized logit、sticky information、DRIPs｜证据：RI Review + Matějka & McKay 2015 + GitHub DRIPs.jl/DRIPs.m；落 references/r1641B_理性疏忽RationalInattention.md §三
diff --git a/module-memory/TI/MEMORY.md b/module-memory/TI/MEMORY.md
index a031d09..92140d1 100644
--- a/module-memory/TI/MEMORY.md
+++ b/module-memory/TI/MEMORY.md
@@ -165,3 +165,6 @@
 - ｜2026-12-27｜meta/ti-critical-reasoning v2.25.0（r1639A）｜Heuer 1999 八步：列互斥假设→假设×证据矩阵记 C/I/N→删无诊断性证据→先看最少反证而非最多支持→写缺失证据/欺骗可能→设未来观察；对所有假设都一致者无诊断价值｜证据：CIA Tradecraft Primer PDF + Heuer Ch7；落 references/r1639A_ACH竞争假设分析.md §一 → SKILL §r1639A
 - ｜2026-12-27｜meta/ti-critical-reasoning v2.25.0（r1639A）｜Mandel 2018 随机对照 50 名英国情报分析员：ACH 未提高准确率（方向偏对照 d=.45、p=.13），校准+等权聚合把 MAE .23→.09（−61%，单校准 −35%）；边界=假设漏项/粗格并列/耗时｜证据：JDM 13(6):607–621 原文；落 references/r1639A_ACH竞争假设分析.md §二
 - ｜2026-12-27｜meta/ti-critical-reasoning v2.25.0（r1639A）｜判据：≥2 互斥解释才用；矩阵含缺失证据与来源可靠性；按反证最少排序并保留弱假设；关键证据敏感性+未来触发；与校准/独立聚合合用；不宣称 ACH 已被证实有效｜证据：同上 + CIA Primer + GitHub ACH/workbench；落 references/r1639A_ACH竞争假设分析.md §三
+- ｜2026-12-27｜meta/ti-critical-reasoning v2.26.0（r1641A）｜检察官谬误＝transposed conditional：混淆 Pr(E|Hd) 与 Pr(Hd|E)；Fenton–Neil 例 Pr(E|Hd)=1/100、先验 Pr(Hd)=10/11 时后验 Pr(Hd|E)=10/11≈91% 而非 1%；Doheny 的 1 in 40 million 与 Jones 的 1 in 3 million 都是把证据概率说成被告无罪概率｜证据：PMC4581007 + arXiv 2106.05328v1 + Duckworth 2006；落 references/r1641A_检察官谬误ProsecutorsFallacy.md §一 → SKILL §r1641A
+- ｜2026-12-27｜meta/ti-critical-reasoning v2.26.0（r1641A）｜三类概率错误分开：检察官谬误（翻转条件）、基准率谬误（忽略先验）、辩护律师谬误（盯基准率忽略其他证据）；冷命中 DNA 匹配 LR 须乘数据库搜索比 1/(1−φ)；Sally Clark 的 1 in 73 million 错在把两次 SIDS 当独立相乘｜证据：SEP Legal Probabilism §1.2/§2.2.2；落 references/r1641A_检察官谬误ProsecutorsFallacy.md §二
+- ｜2026-12-27｜meta/ti-critical-reasoning v2.26.0（r1641A）｜判据：拆 Pr(E|Hp)/Pr(E|Hd)/先验赔率/LR 四件→按 Posterior odds=Prior odds×LR 复算→查独立性/多重比较/库搜索→专家只报 LR、不越权报后验（Cuellar 2025）→随机匹配率≠实验室错误率或判决；触发词=prosecutor's fallacy、检察官谬误、transposed conditional、条件概率倒置、随机匹配概率、likelihood ratio、基准率谬误、defense attorney's fallacy｜证据：T4/T6/T7/T8/T11 + GitHub cboettig/prosecutors-fallacy；落 references/r1641A_检察官谬误ProsecutorsFallacy.md §三
diff --git a/module-memory/VI/MEMORY.md b/module-memory/VI/MEMORY.md
index b0af57d..cc8d109 100644
--- a/module-memory/VI/MEMORY.md
+++ b/module-memory/VI/MEMORY.md
@@ -306,3 +306,6 @@
 - ｜2026-12-27｜engineering/vi-fact-verification v1.87.0（r1639B）｜tortured phrases＝成熟术语被逐词同义替换成怪异搭配（counterfeit consciousness→artificial intelligence，profound neural organization→deep neural network）；Cabanac 2021 查 Microprocessors and Microsystems 1,078 篇，伴引用不存在文献/图片复用/异常编辑周期，2021-06-17 前 0 篇 PubPeer 评论｜证据：arXiv 2107.06751 + 2210.04895；落 references/r1639B_TorturedPhrases问题论文指纹.md §一 → SKILL §r1639B
 - ｜2026-12-27｜engineering/vi-fact-verification v1.87.0（r1639B）｜PPS 用 276 条指纹（2022）识别 1,694 篇；公开列表 2,088 疑似、744 已标；2023-10 已标记 11,945 篇；2025 正则复核 2,455 篇与 PPS 重叠 1,948（58%），top200 人工复核 48 误报/52 漏报——只作线索｜证据：arXiv 2210.04895 + 2402.03370 + PRC 2025 摘要；落 §二
 - ｜2026-12-27｜engineering/vi-fact-verification v1.87.0（r1639B）｜判据：同段≥2 条怪搭配才提高警觉；反推标准术语+PPS/指纹表核对；结合引用/图像/编辑周期/PubPeer 多信号；只写“命中可疑短语建议人工核查”，不写造假；可用 scienceverse 备份表离线扫｜证据：PRC 2025 + arXiv 2107.06751 + GitHub backup；落 §三
+- ｜2026-12-27｜engineering/vi-fact-verification v1.88.0（r1641C）｜PET=WLS effect_i=μ_PET+αSE_i+e_i（权重 1/SE_i²）检验 H0:μ_PET=0；PEESE=WLS effect_i=μ_PEESE+α₂SE_i²+e_i 取截距；条件规则=PET 拒绝 H0→报 PEESE，不拒绝→报 PET；与只查漏斗不对称的 Egger 检验分工｜证据：Stanley & Doucouliagos 2014 PDF；落 references/r1641C_PET-PEESE精度效应校正.md §一 → SKILL §r1641C
+- ｜2026-12-27｜engineering/vi-fact-verification v1.88.0（r1641C）｜边界=k<10、真实效应异质性大、原始样本量相近且小则偏倚（van Aert 2019）；只有少数研究、全小样本、极高异质性时表现差（Stanley 2016，但常规元分析更差）；2025 相关性元分析显示典型条件下近乎消除选择偏倚且 Type I 守住名义水平，但条件切换抬高 RMSE；p-hacking 极端场景可严重负偏（博客预警）｜证据：PLOS ONE e0215052 + Stanley 2016 + RSM 2025 + Replicability-Index 2025；落 §二
+- ｜2026-12-27｜engineering/vi-fact-verification v1.88.0（r1641C）｜落地=效应方向统一并报每个 effect_i/SE_i→k 足够才做→PET/PEESE 两回归同权重复算→预先固定 α/单双尾（原文建议 10%，全小样本时单尾 α=.10）与方向规则→并报常规元分析/Egger/k/I²/τ²/敏感性→结论只写“在该元回归假设下”；触发词=PET-PEESE、precision-effect test、precision-effect estimate with standard error、发表偏倚、publication selection bias、漏斗图不对称、Egger、元回归｜证据：V1/V2/V3/V6/V7 + GitHub pubBias/Meta-analysis-code；落 §三
-- 
2.34.1

