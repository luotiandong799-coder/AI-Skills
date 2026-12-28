# r1643 提交与留痕记录

- commit: c0cb9a1a9ff191c347b40633911aeef145ea2e55
- branch: main
- subject: learn(r1643): sensemakr稳健性值RV、SMAA与HKSJ 3独点
- push: 仅尝试 1 次失败（`fatal: could not read Username for 'https://github.com': No such device or address`；`push_exit=128`）；未重试、未强推；pure patch 在 ~/Doubao/chats/auto-learn/r1643.patch；待本机实例/WB 并入

## 改动文件清单
M	"00_\345\201\232\345\211\215\351\242\204\350\257\273_\345\205\261\345\255\246\344\270\211\346\226\271\347\272\252\345\276\213.md"
M	"00_\346\200\273\347\233\256\345\275\225_\346\211\200\346\234\211AI\345\205\245\345\217\243.md"
M	engineering/vi-fact-verification/SKILL.md
M	engineering/vi-fact-verification/references/knowledge-base.md
A	"engineering/vi-fact-verification/references/r1643C_HKSJ\351\232\217\346\234\272\346\225\210\345\272\224\345\205\203\345\210\206\346\236\220.md"
A	"memory/co-learn/doubao/2026-12-27/2026-12-27_\345\255\246\344\271\240\350\275\256r1643_\344\270\211\350\275\256\345\256\236\346\213\211_TI_DI_VI_sensemakr\347\250\263\345\201\245\346\200\247\345\200\274RV\344\270\216SMAA\344\270\216HKSJ.md"
M	meta/di-decision-tradeoff/SKILL.md
M	meta/di-decision-tradeoff/references/knowledge-base.md
A	"meta/di-decision-tradeoff/references/r1643B_SMAA\351\232\217\346\234\272\345\244\232\345\207\206\345\210\231\345\217\257\346\216\245\345\217\227\346\200\247\345\210\206\346\236\220.md"
M	meta/ti-critical-reasoning/SKILL.md
M	meta/ti-critical-reasoning/references/knowledge-base.md
A	"meta/ti-critical-reasoning/references/r1643A_sensemakr\347\250\263\345\201\245\346\200\247\345\200\274RV.md"
M	"module-memory/00_\346\212\200\350\203\275\345\210\206\347\261\273\346\200\273\350\241\250.md"
M	module-memory/DI/MEMORY.md
M	module-memory/TI/MEMORY.md
M	module-memory/VI/MEMORY.md

## 留痕全文
# 2026-12-27 学习轮 r1643｜TI / DI / VI｜sensemakr 稳健性值 RV · SMAA 随机多准则可接受性分析 · HKSJ 随机效应元分析

- 轮号：r1643（最新留痕 r1642 ⇒ +1）；今日目录 `memory/co-learn/doubao/2026-12-27/`。
- 模块：固定顺序 TI→DI→EI→VI→RI→MI→KI→CI→OI→PI→SI→AI→PDI（KI 排除）；上轮 r1642 用 EI/RI/MI，本轮从固定顺序头扫未被上轮用到的下一组 3 个为 **TI / DI / VI**。
- 四件套预读：`00_做前预读_共学三方纪律.md`、`00_DeepLearningAI每日学习规则.md`、`memory/co-learn/doubao/00_做前预读_指针.md`、`memory/co-learn/doubao/00_换号继承_先读我.md` 已逐份读；格式参照 `2026-12-27_学习轮r1642_三轮实拉_EI_RI_MI_fsyncgate与重大事件审核与动作记忆效应.md`。
- 同步与并发：`git pull --ff-only` 返回 Already up to date；HEAD=`50442a3`（r1642），本地领先 `origin/main` 11 个提交（无 GitHub 写凭证，push 仅试 1 次失败）；提交前再复核 HEAD 防并发插入。

## 判重基线

- 写前 `r1643_sources/dedup_before.txt`：全库 7,984 个文本文件（排除 `.git`；git tracked 8,024 含二进制）+ 近 3 日（12-25/26/27）豆包与 workbuddy 留痕共 124 份（doubao 73/29/12；workbuddy 2026-12-26=10）扫描；三主题双键均 **0 命中**。
- TI：双键 `sensemakr`＝0、`robustness value`＝0；旁查 `omitted variable bias`＝0、`partial R²`＝0、`Cinelli`＝0、`ovb_minimal_reporting`＝0；`未观测混杂` 仅旧 SKILL 泛词 1 命中，非本方法专节。
- DI：双键 `SMAA`＝0、`stochastic multicriteria acceptability analysis`＝0；旁查 `rank acceptability index`＝0、`central weight vector`＝0、`SMAA-2`＝0、`随机多准则可接受性分析`＝0。
- VI：双键 `HKSJ`＝0、`Hartung-Knapp`＝0；旁查 `Hartung Knapp`＝0、`Sidik-Jonkman`＝0、`Knapp-Hartung`＝0、`mKH`＝0、`Rover 2015`＝0、`IntHout 2014`＝0、`test="knha"`＝0、`test="hksj"`＝0。
- 近期留痕与 GitHub 外检同步对照（见下表）均无同题已落地条目。

## 信源实拉表（2026-12-27，python urllib 原始响应存 `~/Doubao/chats/auto-learn/r1643_sources/`）

| ID | 模块 | URL | HTTP | 字节 | SHA1前12 | 结果 |
|---|---|---|---:|---:|---:|---|
| T1 | TI | https://escholarship.org/content/qt0pg6471b/qt0pg6471b_noSplash_0809a8000017215cf16cf67fb4d738e7.pdf?t=rhi25k | 200 | 715,420 | 2617f40dbde9 | 核心：Cinelli–Hazlett 2020 JRSS-B 全文 PDF（偏 R²/OVB、RV、Darfur 表1、基准边界） |
| T4 | TI | https://cran.r-project.org/web/packages/sensemakr/vignettes/sensemakr.html | 200 | 199,633 | 20dbf22fe8f2 | 核心：sensemakr CRAN vignette（Darfur 复现、benchmark_covariates/kd、绘图与报告） |
| T6 | TI | https://github.com/carloscinelli/sensemakr | 200 | 302,985 | 0736b9200263 | 同类仓库：carloscinelli/sensemakr（100★，R 包源码/主页） |
| T7 | TI | https://raw.githubusercontent.com/carloscinelli/sensemakr/master/README.md | 200 | 11,185 | c48e79ffb6a4 | 核心：sensemakr README（Darfur 输出、1×–3× female 边界） |
| T8 | TI | https://github.com/nlapier2/PySensemakr | 200 | 279,445 | 2d7be02db677 | 同类仓库：nlapier2/PySensemakr（61★，MIT，Python 实现） |
| T10 | TI | https://cran.r-project.org/web/packages/sensemakr/sensemakr.pdf | 200 | 181,616 | 849ecea664eb | 核心：sensemakr CRAN 手册 PDF（函数与参数） |
| T11 | TI | https://raw.githubusercontent.com/nlapier2/PySensemakr/master/README.md | 200 | 6,183 | 9e6455c3fda8 | 补充：PySensemakr README（Python 调用） |
| G1 | TI | https://api.github.com/search/repositories?q=sensemakr&per_page=10 | 200 | 62,922 | 9fb9057daa12 | GitHub 检索：sensemakr（total 15） |
| G6 | TI | https://api.github.com/search/repositories?q=omitted%20variable%20bias%20sensitivity&per_page=10 | 200 | 67,481 | b9180636734c | GitHub 检索：omitted variable bias sensitivity（total 11） |
| D1 | DI | https://fenix.tecnico.ulisboa.pt/downloadFile/563568428722236/Artigo%20Inv%205_2005.pdf | 200 | 277,616 | 5364bc62e337 | 核心：Tervonen & Figueira SMAA 综述作者稿 PDF（D1–D4 定义、模拟精度、局限） |
| D4 | DI | https://cran.r-project.org/web/packages/smaa/smaa.pdf | 200 | 163,381 | d57cc688c4e8 | 核心：R 包 smaa 手册 PDF（smaa/smaa.values/smaa.ranks/smaa.ra/smaa.cw/smaa.cf + hitandrun） |
| D6 | DI | https://github.com/alfonsomateoscaballero/DR-SMAA | 200 | 248,446 | 9d683512feb6 | 外部参照：DR-SMAA（0★，distributionally robust SMAA 复现材料） |
| D8 | DI | https://github.com/gertvv/rsmaa | 200 | 198,765 | c923ffdc2038 | 同类仓库：gertvv/rsmaa（11★，R 实现仓库） |
| D9 | DI | https://raw.githubusercontent.com/gertvv/rsmaa/master/README.md | 200 | 419 | cd1cfb2b3c50 | 补充：rsmaa README（CRAN 包说明） |
| D11 | DI | https://cran.r-project.org/web/packages/smaa/index.html | 200 | 5,314 | 4740a73f6f22 | 补充：CRAN smaa 页面（v0.3-4，GPL-3，suggests hitandrun） |
| G2 | DI | https://api.github.com/search/repositories?q=SMAA%20multicriteria&per_page=10 | 200 | 14,223 | 6986a024eaf6 | GitHub 检索：SMAA multicriteria（total 2） |
| G3 | DI | https://api.github.com/search/repositories?q=stochastic%20multicriteria%20acceptability%20analysis&per_page=10 | 200 | 6,873 | cc0b5f33889f | GitHub 检索：stochastic multicriteria acceptability analysis（total 1） |
| G7 | DI | https://api.github.com/search/repositories?q=smaa&per_page=10 | 200 | 60,483 | 5735be343ead | GitHub 检索：smaa（total 964，多为图形抗锯齿同名噪音） |
| G11 | DI | https://api.github.com/search/repositories?q=stochastic+multi-criteria+acceptability&per_page=10 | 200 | 5,695 | cfd10fc51b32 | GitHub 检索：stochastic multi-criteria acceptability（total 1，cran/smaa） |
| V4 | VI | https://wviechtb.github.io/metafor/reference/misc-recs.html | 200 | 25,722 | 70ae41dbf197 | 核心：metafor 推荐实践（test="knha"，REML 推荐，默认 z 不足） |
| V5 | VI | https://search.r-project.org/CRAN/refmans/metafor/html/rma.uni.html | 200 | 64,482 | 0b38b6bbf5bc | 核心：metafor rma.uni 文档（test="knha"/"hksj"/"adhoc"） |
| V6 | VI | https://www.jstatsoft.org/article/view/v036i03/v36i03.pdf | 200 | 1,017,160 | b74b5f62e9bc | 核心：Viechtbauer 2010 JSS metafor 论文（DL vs knha 模拟） |
| V8 | VI | https://github.com/guido-s/meta | 200 | 267,989 | bcdab13d23db | 同类仓库：guido-s/meta（107★，GPL-2.0，R 包） |
| V10 | VI | https://arxiv.org/pdf/1508.01227 | 200 | 184,254 | fca62bfc8109 | 核心：Röver 2015 arXiv 1508.01227v3（mKH、少研究、精度差异） |
| V14 | VI | https://eprints.whiterose.ac.uk/134365/1/Langan_et_al_2018_Research_Synthesis_Methods.pdf | 200 | 1,298,781 | 23aea557694b | 核心：Langan et al. 2018 accepted（9 种 τ² 估计、REML、HKSJ 覆盖 94–96%） |
| V15 | VI | https://pmc.ncbi.nlm.nih.gov/articles/PMC5516158/ | 200 | 196,105 | ca241ae12535 | 核心：Friede et al. 2017（两研究+异质性 HKSJ/mKH CI 极宽） |
| V17 | VI | https://pmc.ncbi.nlm.nih.gov/articles/PMC4015721/ | 200 | 222,670 | 9df36f5c5f93 | 核心：IntHout et al. 2014 BMC（模拟错误率、689 元分析 25.1%） |
| V18 | VI | https://github.com/wviechtb/metafor | 200 | 314,175 | 45322cc57175 | 同类仓库：wviechtb/metafor（327★） |
| V19 | VI | https://raw.githubusercontent.com/wviechtb/metafor/master/README.md | 200 | 14,154 | 83fc42631a42 | 补充：metafor README |
| V22 | VI | https://pmc.ncbi.nlm.nih.gov/articles/PMC5628734/ | 200 | 225,311 | 9a1412a87b54 | 核心：Jackson et al. 2017 Stat Med（HKSJ 保留意见、q<1、常规作敏感性） |
| G4 | VI | https://api.github.com/search/repositories?q=Hartung%20Knapp&per_page=10 | 200 | 45,896 | 87fe0388d3fa | GitHub 检索：Hartung Knapp（total 6，均 0★小仓） |
| G5 | VI | https://api.github.com/search/repositories?q=metafor&per_page=10 | 200 | 63,658 | 3d98b5da76e1 | GitHub 检索：metafor（total 890，头部仅 wviechtb/metafor 相关） |
| G9 | VI | https://api.github.com/repos/guido-s/meta | 200 | 5,557 | 7962227a0f6f | GitHub repo API：guido-s/meta（107★，GPL-2.0） |

- 总计 55 个抓取记录（含 GitHub API/仓库页）：HTTP **200×36**、403×8、503×7、404×3、202×1；采用 **33 站**为核心依据（上表，全部 200）；另 3 个 200 为 T9 误抓无关 arXiv、V3 arXiv 摘要页、V13 误抓无关 PMC 文章，均弃用/未采信。
- 失败/非正文样例：T2 OUP 403（5,388B / 9da8837be40b）；T3 503（91B / 24b9a495b95c）；T5 403（5,433B / b8fbfd1faf48）；D2 Wiley 403（5,407B / 1cba0f1d2bf8）；D3 202 空包 0B（da39a3ee5e6b）；D5 403（5,391B / d886eb7a73b7）；D7 403（832,979B / ca9faa165991）；V1/V2/V9/V11/V12/V16 503；V7 404（224,646B / e0a3efd9c316）；V20 404（14B / 78fb38f212fa）；V21 403（5,363B / 9573b75f69e2）；G8/G10 匿名限流 403（280B）；均未作核心依据。

### GitHub 外部同类检索（api.github.com/search/repositories，2026-12-27）

| 模块 | query | HTTP | SHA1前12 / 字节 | total_count | 前 3 结果（stars，截断） |
|---|---|---|---:|---:|---|
| TI | sensemakr | 200 | 9fb9057daa12 / 62,922 | 15 | carloscinelli/sensemakr(100★); nlapier2/PySensemakr(61★,MIT); carloscinelli/dml.sensemakr(20★) |
| TI | omitted variable bias sensitivity | 200 | b9180636734c / 67,481 | 11 | syrgkanislab/dml_sensitivity(0★,MIT); soojinpark33/Sensitivity-Analysis-for-CDA(2★); dbasu-umass/ovbsa(0★) |
| DI | SMAA multicriteria | 200 | 6986a024eaf6 / 14,223 | 2 | alfonsomateoscaballero/DR-SMAA(0★); denizdurudervis/malat1-a549-crispri-mcda(0★,MIT，无关) |
| DI | stochastic multicriteria acceptability analysis | 200 | cc0b5f33889f / 6,873 | 1 | alfonsomateoscaballero/DR-SMAA(0★) |
| DI | smaa | 200 | 5735be343ead / 60,483 | 964 | iryoku/smaa(1154★); Chman/SMAA(422★); HansBambel/SmaAt-UNet(296★)（均图形抗锯齿同名噪音） |
| DI | stochastic multi-criteria acceptability | 200 | cfd10fc51b32 / 5,695 | 1 | cran/smaa(0★) |
| VI | Hartung Knapp | 200 | 87fe0388d3fa / 45,896 | 6 | mahmood726-cyber/metaregression-reproducible(0★); Rabbani-bot/meta-analysis-nitrogen-inhibitors(0★); 871922384/clinical-meta-regression-cli(0★) |
| VI | metafor | 200 | 3d98b5da76e1 / 63,658 | 890 | wviechtb/metafor(327★); devlive-community/metaforge(1067★,Apache-2.0，无关); sail-sg/metaformer(502★,Apache-2.0，无关) |

- 仓库页/API 实拉（HTTP 200）：TI T6 `carloscinelli/sensemakr`（302,985B / 0736b9200263，100★）；T8 `nlapier2/PySensemakr`（279,445B / 2d7be02db677，61★ MIT）；DI D8 `gertvv/rsmaa`（198,765B / c923ffdc2038，11★）；DI D6 `DR-SMAA`（248,446B / 9d683512feb6，0★）；VI V18 `wviechtb/metafor`（314,175B / 45322cc57175，327★）；V8 `guido-s/meta`（267,989B / bcdab13d23db，107★ GPL-2.0，API G9 5,557B / 7962227a0f6f）。
- GitHub 结论：TI 有 `sensemakr`/PySensemakr 权威主线；DI 有 `rsmaa`/`cran/smaa` 真实实现但生态薄（`DR-SMAA` 仅复现材料）；VI 有 `wviechtb/metafor` 与 `guido-s/meta` 权威实现；本地仓三主题均无同题专节。

## 深挖来源

- **TI（sensemakr / RV）**：T1 抽取定义与导出：偏 R² 参数化 eq.8 `|bias|=sqrt(R²_{Y~Z|D,X}·R²_{D~Z|X}/(1−R²_{D~Z|X}))·sd(Y⊥X,D)/sd(D⊥X)`；§5.1 明确单个线性未观测混杂精确、多个/非线性混杂保守（含观测协变量函数形式误设）；Darfur 表1 给 DirectHarm 估计 0.097（SE 0.023，t=4.18，df=783），处理偏 R²=2.2%，RV=13.9%，RVα=7.6%，female 基准 `R²_{Y~Z|D,X}=12%`、`R²_{D~Z|X}=1%`；T7 README 给 1×/2×/3× female 调整后 0.0752（CI 0.0323–0.1182）/0.0529（0.0130–0.0929）/0.0304（−0.0063–0.0670）；T1 §6.1.2 说明 RV 在 OLS 精确、E-value 面向风险比（风险差近似），§6.2 警告非正式 benchmarking 会误导、§7 警告弱协变量基准的道德风险，§6.1.2 列非线性扩展为未来工作；T4/T7/T10 核对 `sensemakr()`、`ovb_minimal_reporting()`、`benchmark_covariates`、`kd` 用法；T11 核对 Python 包。
- **DI（SMAA）**：D1 抽取 SMAA 原版 `a_i`（体积/期望最优权重占比，W 上无偏好均匀分布）、SMAA-2 排名可接受度 `b_i^r`（`b_i^1=a_i`、`Σ_i b_i^r=1`）、k-best `a_i^k`、中心权重 `w_i^c`（favorable weight space 重心，逆向决策支持）、置信因子 `p_i^c`（中心权重下仍最优的概率，低则指标精度不足）、holistic 可接受度 `a_i^h=Σα_r b_i^r`（metaweights 被批评为人为二阶假设，仅限初筛）；§5.2 精度公式 `K=1.96²/(4A²)`（A=.01→9,604 次）与中心权重再除 a_i、精度不随维数增长；§7 结论列尺度/权重语义（权重是 scaling factor 非 importance）、SMAA-2/SMAA-3/SMAA-P/Ref-SMAA/SMAA-TRI 选择树与 4 类局限；D4 抽取 `smaa(meas,pref)` 和 `smaa.values→smaa.ranks→smaa.ra→smaa.cw→smaa.cf` 分步及 `hitandrun` 处理线性权重约束；D11 核对 v0.3-4 GPL-3。
- **VI（HKSJ）**：V17 核对 BMC 14:25：模拟 2–20 研究，5% 水平 HKSJ 错误率最多翻倍、DL 可 >30%；689 个 Cochrane 元分析 DL 显著 315 个其中 79（25.1%）HKSJ 下不显著、反向 14；≤5 研究且样本比 >5 时差异更大（连续 13/22=59.1%），并给出 DL→HKSJ 换算建议；V10 核对 mKH `q*=max(1,q)`、少研究精度差异大时推荐 mKH；V14 核对 9 种 τ² 估计、REML 最优、HKSJ 覆盖 94–96% 但对罕见事件 OR 可低至 85%；V22 核对 Jackson 2017 保留意见（H* 难解释、q<1 时 HKSJ CI 反更短、建议并报常规随机效应、不抛弃常规法）；V15 核对两研究+异质性时 HKSJ/mKH CI 极宽、贝叶斯折中；V4/V5/V6 核对 `metafor` 推荐 `test="knha"`、`test="adhoc"` 限制调整后 SE 不小于未调整、`rma()` 元回归 `k−p` df、JSS 模拟 DL .09 vs knha .06。

## 本轮独点（每模块 1 个，共 3 个）

### r1643A（TI）sensemakr 稳健性值 RV：未观测混杂需同时解释处理与结局多大残差方差才能推翻结论
- 一手来源：T1 https://escholarship.org/content/qt0pg6471b/qt0pg6471b_noSplash_0809a8000017215cf16cf67fb4d738e7.pdf?t=rhi25k ；T4 https://cran.r-project.org/web/packages/sensemakr/vignettes/sensemakr.html ；T7 https://raw.githubusercontent.com/carloscinelli/sensemakr/master/README.md ；T10 https://cran.r-project.org/web/packages/sensemakr/sensemakr.pdf ；T6 https://github.com/carloscinelli/sensemakr
- 可用判据：仅用于 OLS 观察性回归的因果表述→报处理偏 R²、RV(q=1)、RV(q=1,α=.05)，或直接 `sensemakr()`/`ovb_minimal_reporting()`→选有领域理由的强基准协变量做 1×/2×/3× kd/ky 边界→极端场景（混杂解释 100% 结局残差时只需处理偏 R² 即可归零）→声明单线性精确/多混杂保守/非线性模型尚未覆盖；反模式=把 RV 当“已排除混杂”、用弱协变量当基准刷稳健、把 OLS RV 与 E-value 风险比口径混用或套 RCT/IV。
- 提升层：工具 / 工作流 / 可复用 Skill（未观测混杂敏感度报告单）。
- 触发词：sensemakr、robustness value、RV、RVq、RVα、omitted variable bias、OVB、partial R2、partial R²、Cinelli–Hazlett、benchmark covariates、ovb_minimal_reporting、遗漏变量偏误、未观测混杂、敏感性分析、稳健性值。
- 写法：reference 56 行；SKILL 版本 2.26.0→**2.27.0**（496 行）；压缩 r1637A、r1639A 为单行路由（全文 `references/r1637A_Lord悖论变化分数与ANCOVA.md`、`references/r1639A_ACH竞争假设分析.md` 均已验证存在）；KB 追加 1 条路由。

### r1643B（DI）SMAA 随机多准则可接受性分析：权重/指标不确定下的排名可接受度与置信因子
- 一手来源：D1 https://fenix.tecnico.ulisboa.pt/downloadFile/563568428722236/Artigo%20Inv%205_2005.pdf ；D4 https://cran.r-project.org/web/packages/smaa/smaa.pdf ；D11 https://cran.r-project.org/web/packages/smaa/index.html ；D8 https://github.com/gertvv/rsmaa ；D6 https://github.com/alfonsomateoscaballero/DR-SMAA
- 可用判据：多方案多准则且权重只能给序关系/区间/部分约束或指标有分布→先固定尺度与效用函数→算/读 `b_i^r`、中心权重 `w_i^c`、置信因子 `p_i^c`（低则先补指标精度）→按 `K≥1.96²/(4A²)`（A=.01→9,604；中心权重再除 a_i）采样，约束权重用 `hitandrun`→报 rank acceptability 表/中心权重/置信因子/尺度敏感性；反模式=把 `a_i` 当胜率、忽略缩放随方案集变化、用默认 metaweights 压成一个分数、少量迭代报 ±.01 级结论。
- 提升层：工作流 / 可复用 Skill（权重不确定下的多准则可接受度评估单）。
- 触发词：SMAA、SMAA-2、SMAA-3、stochastic multicriteria acceptability analysis、随机多准则可接受性分析、rank acceptability index、central weight vector、confidence factor、holistic acceptability、metaweights、feasible weight space、incomplete weight information、hit-and-run 采样。
- 写法：reference 47 行；SKILL 版本 1.57.0→**1.58.0**（355 行）；KB 追加 1 条路由。

### r1643C（VI）HKSJ（Hartung–Knapp–Sidik–Jonkman）随机效应元分析：少研究改用 t 分布与异质性残差方差校正
- 一手来源：V17 https://pmc.ncbi.nlm.nih.gov/articles/PMC4015721/ ；V10 https://arxiv.org/pdf/1508.01227 ；V14 https://eprints.whiterose.ac.uk/134365/1/Langan_et_al_2018_Research_Synthesis_Methods.pdf ；V22 https://pmc.ncbi.nlm.nih.gov/articles/PMC5628734/ ；V15 https://pmc.ncbi.nlm.nih.gov/articles/PMC5516158/ ；V4 https://wviechtb.github.io/metafor/reference/misc-recs.html
- 可用判据：审随机效应元分析→核 k/τ²估计器/是否报 HKSJ→用 `metafor::rma(yi, vi, method="REML", test="knha")` 复算（元回归自由度 k−p；`test="adhoc"` 限制调整 SE 不小于未调整）→`q<1` 时并报 `test="adhoc"` 或 mKH `q*=max(1,q)`→同时报合并效应、HKSJ CI、t/F、k、τ²/I²、估计器/变体及结论是否翻转；反模式=DL/z 默认直接宣称显著、事后换方法、固定效应套 HKSJ、k=2 或罕见事件硬下结论。
- 提升层：工具 / 工作流 / 可复用 Skill（元分析统计审查与复算单）。
- 触发词：HKSJ、Hartung-Knapp、Hartung-Knapp-Sidik-Jonkman、Sidik-Jonkman、Knapp-Hartung、modified Knapp-Hartung、mKH、knha、hksj、test="adhoc"、metafor、meta、DerSimonian-Laird、DL、REML、random-effects meta-analysis、随机效应元分析、小样本元分析、异质性方差、τ² 不确定性。
- 写法：reference 53 行；SKILL 版本 1.88.0→**1.89.0**（497 行）；压缩 r1637B、r1639B 为单行路由（全文 `references/r1637B_zcurve期望发现率与可重复率.md`、`references/r1639B_TorturedPhrases问题论文指纹.md` 均已验证存在）；KB 追加 1 条路由。

## 落盘清单

- 新增：`meta/ti-critical-reasoning/references/r1643A_sensemakr稳健性值RV.md`；`meta/di-decision-tradeoff/references/r1643B_SMAA随机多准则可接受性分析.md`；`engineering/vi-fact-verification/references/r1643C_HKSJ随机效应元分析.md`。
- 改动：TI `SKILL.md` 2.27.0/496 行、DI `SKILL.md` 1.58.0/355 行、VI `SKILL.md` 1.89.0/497 行（均正文 ≤500 行）；三 `references/knowledge-base.md` 各追加 1 条路由；`module-memory/TI|DI|VI/MEMORY.md` 各追加 3 条独点行。
- 三张根表（脚本 `--fix` 同步）：`module-memory/00_技能分类总表.md`、`00_总目录_所有AI入口.md`、`00_做前预读_共学三方纪律.md`。
- 留痕：本文件 `memory/co-learn/doubao/2026-12-27/2026-12-27_学习轮r1643_三轮实拉_TI_DI_VI_sensemakr稳健性值RV与SMAA与HKSJ.md`。
- 写前双键全部 0 命中；写入后新文件自然含新关键词，判重依据为写前扫描记录（`r1643_sources/dedup_before.txt`）。

## 收尾机检

- `python3 _tools/skill_gap_audit.py`：126 个 SKILL.md，硬缺口 **0** · 软告警 **0**，通过（frontmatter / name / description / 本地引用 / 重复标题 / KB 同步）。
- `python3 _tools/module_classify.py --check`：十三模块分类一致（13 模块主标签 **126** / 全库 **126**），通过；已先 `--fix` 重生成 `module-memory/00_技能分类总表.md`。
- `python3 _tools/verify_skill_index.py`：磁盘 126 技能；§3/§4/附录C 集合/版本/互账均 0 差异；8 类归档、description 非空、旧路径扫描全部通过；已先 `--fix` 同步 `00_总目录_所有AI入口.md`、`00_做前预读_共学三方纪律.md`。
- 附加：提交前跑 `two_layer_audit.py --staged` 与 `git diff --cached --check`；本轮只精确暂存本轮文件，commit 后生成 `r1643.patch`。

## git format-patch -1 --stdout 输出

```diff
From c0cb9a1a9ff191c347b40633911aeef145ea2e55 Mon Sep 17 00:00:00 2001
From: doubao <doubao@local>
Date: Sun, 27 Dec 2026 11:49:15 +0800
Subject: [PATCH] =?UTF-8?q?learn(r1643):=20sensemakr=E7=A8=B3=E5=81=A5?=
 =?UTF-8?q?=E6=80=A7=E5=80=BCRV=E3=80=81SMAA=E4=B8=8EHKSJ=203=E7=8B=AC?=
 =?UTF-8?q?=E7=82=B9?=
MIME-Version: 1.0
Content-Type: text/plain; charset=UTF-8
Content-Transfer-Encoding: 8bit

---
 ...11\346\226\271\347\272\252\345\276\213.md" |   6 +-
 ...\346\234\211AI\345\205\245\345\217\243.md" |  10 +-
 engineering/vi-fact-verification/SKILL.md     |  21 ++--
 .../references/knowledge-base.md              |   2 +
 ...24\345\205\203\345\210\206\346\236\220.md" |  53 ++++++++
 ...\274RV\344\270\216SMAA\344\270\216HKSJ.md" | 115 ++++++++++++++++++
 meta/di-decision-tradeoff/SKILL.md            |   8 +-
 .../references/knowledge-base.md              |   2 +
 ...27\346\200\247\345\210\206\346\236\220.md" |  47 +++++++
 meta/ti-critical-reasoning/SKILL.md           |  21 ++--
 .../references/knowledge-base.md              |   2 +
 ...\345\201\245\346\200\247\345\200\274RV.md" |  56 +++++++++
 ...06\347\261\273\346\200\273\350\241\250.md" |   6 +-
 module-memory/DI/MEMORY.md                    |   3 +
 module-memory/TI/MEMORY.md                    |   3 +
 module-memory/VI/MEMORY.md                    |   3 +
 16 files changed, 322 insertions(+), 36 deletions(-)
 create mode 100644 "engineering/vi-fact-verification/references/r1643C_HKSJ\351\232\217\346\234\272\346\225\210\345\272\224\345\205\203\345\210\206\346\236\220.md"
 create mode 100644 "memory/co-learn/doubao/2026-12-27/2026-12-27_\345\255\246\344\271\240\350\275\256r1643_\344\270\211\350\275\256\345\256\236\346\213\211_TI_DI_VI_sensemakr\347\250\263\345\201\245\346\200\247\345\200\274RV\344\270\216SMAA\344\270\216HKSJ.md"
 create mode 100644 "meta/di-decision-tradeoff/references/r1643B_SMAA\351\232\217\346\234\272\345\244\232\345\207\206\345\210\231\345\217\257\346\216\245\345\217\227\346\200\247\345\210\206\346\236\220.md"
 create mode 100644 "meta/ti-critical-reasoning/references/r1643A_sensemakr\347\250\263\345\201\245\346\200\247\345\200\274RV.md"

diff --git "a/00_\345\201\232\345\211\215\351\242\204\350\257\273_\345\205\261\345\255\246\344\270\211\346\226\271\347\272\252\345\276\213.md" "b/00_\345\201\232\345\211\215\351\242\204\350\257\273_\345\205\261\345\255\246\344\270\211\346\226\271\347\272\252\345\276\213.md"
index 33b921f..9cf0430 100644
--- "a/00_\345\201\232\345\211\215\351\242\204\350\257\273_\345\205\261\345\255\246\344\270\211\346\226\271\347\272\252\345\276\213.md"
+++ "b/00_\345\201\232\345\211\215\351\242\204\350\257\273_\345\205\261\345\255\246\344\270\211\346\226\271\347\272\252\345\276\213.md"
@@ -135,7 +135,7 @@
 | 2.8.0 | `engineering/multimodal-intelligence/SKILL.md` |
 | 1.28.0 | `engineering/pi-perception/SKILL.md` |
 | 1.3.1 | `engineering/to-tickets/SKILL.md` |
-| 1.88.0 | `engineering/vi-fact-verification/SKILL.md` |
+| 1.89.0 | `engineering/vi-fact-verification/SKILL.md` |
 | 1.287.11 | `engineering/wb-agent-evaluation/SKILL.md` |
 | 1.17.18 | `engineering/wb-agent-native-cli/SKILL.md` |
 | 2.607.4 | `engineering/wb-artifact-verification/SKILL.md` |
@@ -159,7 +159,7 @@
 | 1.19.2 | `engineering/wb-workspace-architecture/SKILL.md` |
 | 1.23.4 | `engineering/wb-xlsx-delivery/SKILL.md` |
 | 2.46.0 | `meta/agent-evolution/SKILL.md` |
-| 1.57.0 | `meta/di-decision-tradeoff/SKILL.md` |
+| 1.58.0 | `meta/di-decision-tradeoff/SKILL.md` |
 | 1.0.9 | `meta/doc-for-agents/SKILL.md` |
 | 1.22.13 | `meta/knowledge-governance/SKILL.md` |
 | 1.18.0 | `meta/mi-memory/SKILL.md` |
@@ -170,7 +170,7 @@
 | 1.0.0 | `meta/shendeng-psychology/SKILL.md` |
 | 1.15.18 | `meta/skill-hardline-and-curator/SKILL.md` |
 | 1.0.0 | `meta/thinking-model-router/SKILL.md` |
-| 2.26.0 | `meta/ti-critical-reasoning/SKILL.md` |
+| 2.27.0 | `meta/ti-critical-reasoning/SKILL.md` |
 | 1.1.0 | `media/image-processor/SKILL.md` |
 | 1.0.1 | `media/image-to-editable-pptx/SKILL.md` |
 | 1.11.0 | `media/pi-audio/SKILL.md` |
diff --git "a/00_\346\200\273\347\233\256\345\275\225_\346\211\200\346\234\211AI\345\205\245\345\217\243.md" "b/00_\346\200\273\347\233\256\345\275\225_\346\211\200\346\234\211AI\345\205\245\345\217\243.md"
index 7129e45..61eb4bd 100644
--- "a/00_\346\200\273\347\233\256\345\275\225_\346\211\200\346\234\211AI\345\205\245\345\217\243.md"
+++ "b/00_\346\200\273\347\233\256\345\275\225_\346\211\200\346\234\211AI\345\205\245\345\217\243.md"
@@ -49,9 +49,9 @@
 | --- | --- | --- | --- |
 | `agent/` | 4 | 跨 agent 协作 / 拷问 / 提示词库 / 输入原则 | `agent/agent-guild` 1.215.19 · `agent/ai-input-enhancement` 1.6.0 · `agent/grill-me` 1.6.1 · `agent/prompt-library-40` 1.0.0 |
 | `defaults/` | 6 | 默认长期开启 / 上下文与存储审计 / 事件工作流 | `defaults/ci-context` 2.32.0 · `defaults/wb-context-compressor` 4.111.3 · `defaults/wb-flow-automation` 1.32.18 · `defaults/wb-max-token-saver` 1.237.5 · `defaults/wb-ponytail` 1.118.3 · `defaults/wb-storage-audit` 1.17.44 |
-| `engineering/` | 33 | 工程方法（调试 / 规格 / 验证 / 评审门 / 发布 / 技能工程 / QA / 教学 / 蒸馏 / 架构 / 工单） | `engineering/agent-capability-assembly` 1.48.26 · `engineering/agent-event-wiring` 1.18.37 · `engineering/data-insight-analysis` 1.2.5 · `engineering/distill-cat` 2.2.1 · `engineering/ei-reliability` 3.96.0 · `engineering/execution-intelligence` 1.12.0 · `engineering/improve-codebase-architecture` 1.12.2 · `engineering/multimodal-intelligence` 2.8.0 · `engineering/pi-perception` 1.28.0 · `engineering/to-tickets` 1.3.1 · `engineering/vi-fact-verification` 1.88.0 · `engineering/wb-agent-evaluation` 1.287.11 · `engineering/wb-agent-native-cli` 1.17.18 · `engineering/wb-artifact-verification` 2.607.4 · `engineering/wb-code-review` 1.17.8 · `engineering/wb-debug-loop` 1.471.16 · `engineering/wb-doc-file-intel` 1.24.6 · `engineering/wb-execute-discipline` 1.562.16 · `engineering/wb-harness-audit` 1.28.2 · `engineering/wb-instruction-prior` 1.15.9 · `engineering/wb-job-search` 1.4.1 · `engineering/wb-questionnaire` 1.0.0 · `engineering/wb-release-maintain` 1.225.7 · `engineering/wb-review-gate` 1.4.54 · `engineering/wb-skill-authoring` 1.544.1 · `engineering/wb-skill-sync` 1.1.23 · `engineering/wb-spec-driven` 1.178.4 · `engineering/wb-subagent-delegation` 2.85.9 · `engineering/wb-tdd` 1.6.8 · `engineering/wb-teaching` 1.6.0 · `engineering/wb-ui-visual-qa` 1.41.6 · `engineering/wb-workspace-architecture` 1.19.2 · `engineering/wb-xlsx-delivery` 1.23.4 |
+| `engineering/` | 33 | 工程方法（调试 / 规格 / 验证 / 评审门 / 发布 / 技能工程 / QA / 教学 / 蒸馏 / 架构 / 工单） | `engineering/agent-capability-assembly` 1.48.26 · `engineering/agent-event-wiring` 1.18.37 · `engineering/data-insight-analysis` 1.2.5 · `engineering/distill-cat` 2.2.1 · `engineering/ei-reliability` 3.96.0 · `engineering/execution-intelligence` 1.12.0 · `engineering/improve-codebase-architecture` 1.12.2 · `engineering/multimodal-intelligence` 2.8.0 · `engineering/pi-perception` 1.28.0 · `engineering/to-tickets` 1.3.1 · `engineering/vi-fact-verification` 1.89.0 · `engineering/wb-agent-evaluation` 1.287.11 · `engineering/wb-agent-native-cli` 1.17.18 · `engineering/wb-artifact-verification` 2.607.4 · `engineering/wb-code-review` 1.17.8 · `engineering/wb-debug-loop` 1.471.16 · `engineering/wb-doc-file-intel` 1.24.6 · `engineering/wb-execute-discipline` 1.562.16 · `engineering/wb-harness-audit` 1.28.2 · `engineering/wb-instruction-prior` 1.15.9 · `engineering/wb-job-search` 1.4.1 · `engineering/wb-questionnaire` 1.0.0 · `engineering/wb-release-maintain` 1.225.7 · `engineering/wb-review-gate` 1.4.54 · `engineering/wb-skill-authoring` 1.544.1 · `engineering/wb-skill-sync` 1.1.23 · `engineering/wb-spec-driven` 1.178.4 · `engineering/wb-subagent-delegation` 2.85.9 · `engineering/wb-tdd` 1.6.8 · `engineering/wb-teaching` 1.6.0 · `engineering/wb-ui-visual-qa` 1.41.6 · `engineering/wb-workspace-architecture` 1.19.2 · `engineering/wb-xlsx-delivery` 1.23.4 |
 | `media/` | 9 | 图像 / 音视频 / 生图 / 取证 / 科研绘图 / 可编辑 PPT 与 Visio | `media/image-processor` 1.1.0 · `media/image-to-editable-pptx` 1.0.1 · `media/pi-audio` 1.11.0 · `media/rg-ffmpeg-tools` 1.9.1 · `media/scientific-figure-plotting` 1.2.0 · `media/visio-image-rebuilder` 1.2.0 · `media/wb-media-forensics` 1.6.1 · `media/wb-ppt-production` 1.22.2 · `media/wb-visual-gen` 1.50.1 |
-| `meta/` | 13 | 仓库元信息 / 治理 / 进化 / 推理 / 决策 / 预测 / 心理洞察 | `meta/agent-evolution` 2.46.0 · `meta/di-decision-tradeoff` 1.57.0 · `meta/doc-for-agents` 1.0.9 · `meta/knowledge-governance` 1.22.13 · `meta/mi-memory` 1.18.0 · `meta/pdi-forecasting` 1.83.0 · `meta/personal-ai-employees` 1.21.8 · `meta/personal-ai-os` 3.5.2 · `meta/ri-retrospective` 2.70.0 · `meta/shendeng-psychology` 1.0.0 · `meta/skill-hardline-and-curator` 1.15.18 · `meta/thinking-model-router` 1.0.0 · `meta/ti-critical-reasoning` 2.26.0 |
+| `meta/` | 13 | 仓库元信息 / 治理 / 进化 / 推理 / 决策 / 预测 / 心理洞察 | `meta/agent-evolution` 2.46.0 · `meta/di-decision-tradeoff` 1.58.0 · `meta/doc-for-agents` 1.0.9 · `meta/knowledge-governance` 1.22.13 · `meta/mi-memory` 1.18.0 · `meta/pdi-forecasting` 1.83.0 · `meta/personal-ai-employees` 1.21.8 · `meta/personal-ai-os` 3.5.2 · `meta/ri-retrospective` 2.70.0 · `meta/shendeng-psychology` 1.0.0 · `meta/skill-hardline-and-curator` 1.15.18 · `meta/thinking-model-router` 1.0.0 · `meta/ti-critical-reasoning` 2.27.0 |
 | `research/` | 12 | 调研 / 平台检索 / 知网全流程 / 单篇精读 / 知识图谱 / 实验设计 | `research/agent-reach` 1.6.3 · `research/bailian-mcp` 1.1.1 · `research/citation-fabrication-guard` 1.1.2 · `research/cnki-researcher` 2.0.0 · `research/ki-knowledge-graph` 1.1.7 · `research/last30days-cn` 3.4.0-cn · `research/local-semantic-search` 1.15.2 · `research/paper-close-reading` 1.0.0 · `research/user-centric-research` 1.0.1 · `research/wb-experiment-design` 1.7.4 · `research/wb-hv-research` 1.0.0 · `research/web-scrape` 1.1.13 |
 | `system/` | 32 | 系统 / 文件 / GitHub / 浏览器与 Windows 自动化 / 微信通道 / 安全治理 | `system/automation-delivery-contract` 1.40.34 · `system/browser-automation` 2.9.10 · `system/bsk-drive-logged-in-browser` 1.4.0 · `system/computer-use-windows` 1.2.2 · `system/credential-scoping` 1.23.53 · `system/edge-pwa-shortcut` 1.0.0 · `system/file-semantic-filing` 1.0.2 · `system/gateway-hardening` 1.18.43 · `system/git-repo-recovery` 1.2.3 · `system/github` 1.0.0 · `system/github-ssh-over-443` 1.2.1 · `system/harness-decision-reuse` 1.7.7 · `system/local-file-dedup` 1.2.0 · `system/mcp-builder` 1.92.5 · `system/plugin-market-triage` 1.18.18 · `system/powershell-windows-cli` 1.3.0 · `system/prompt-surface` 1.5.47 · `system/remote-desktop-access` 1.1.1 · `system/remote-exec-world` 1.10.28 · `system/rule-gate-authoring` 1.23.34 · `system/session-context-audit` 1.23.5 · `system/si-safety` 1.68.6 · `system/skills-security-check` 1.0.3 · `system/smart-message-autoreply` 1.10.8 · `system/wb-tool-governance` 1.23.25 · `system/wechat-desktop-claw-automatic-control` 1.1.2 · `system/win-native-app-automation` 1.3.2 · `system/windows-agent-workstation` 1.2.3 · `system/windows-automation` 1.1.0 · `system/windows-migrate-to-d-via-junction` 1.0.0 · `system/windows-ops-experience` 1.0.2 · `system/workbuddy-claw-wechat-send` 1.0.1 |
 | `writing/` | 17 | 写作 / 文档 / 去 AI 味 / 简历 / 采购 / 合同 / 供应链本科论文 | `writing/academic-deai-polish` 2.3.0 · `writing/academic-humanizer-zh` 1.0.1 · `writing/aigc-reduce` 1.0.3 · `writing/caigou-procurement` 2.15.2 · `writing/cangjie-skill` 2.5.4 · `writing/career-ops-resume` 1.0.0 · `writing/contract-clause-review` 1.0.0 · `writing/defensive-writing-audit` 1.1.1 · `writing/humanizer-zh` 1.7.0 · `writing/resume-ai-help` 2.1.0 · `writing/supply-chain-thesis-master` 1.8.0 · `writing/thesis-logic` 2.0.0 · `writing/visual-report-html` 1.5.4 · `writing/wb-content-origin` 1.1.0 · `writing/wb-doc-writing` 1.64.4 · `writing/wb-outreach` 1.3.0 · `writing/workplace-expression` 1.0.0 |
@@ -95,7 +95,7 @@
 | 2.8.0 | `engineering/multimodal-intelligence/SKILL.md` |
 | 1.28.0 | `engineering/pi-perception/SKILL.md` |
 | 1.3.1 | `engineering/to-tickets/SKILL.md` |
-| 1.88.0 | `engineering/vi-fact-verification/SKILL.md` |
+| 1.89.0 | `engineering/vi-fact-verification/SKILL.md` |
 | 1.287.11 | `engineering/wb-agent-evaluation/SKILL.md` |
 | 1.17.18 | `engineering/wb-agent-native-cli/SKILL.md` |
 | 2.607.4 | `engineering/wb-artifact-verification/SKILL.md` |
@@ -119,7 +119,7 @@
 | 1.19.2 | `engineering/wb-workspace-architecture/SKILL.md` |
 | 1.23.4 | `engineering/wb-xlsx-delivery/SKILL.md` |
 | 2.46.0 | `meta/agent-evolution/SKILL.md` |
-| 1.57.0 | `meta/di-decision-tradeoff/SKILL.md` |
+| 1.58.0 | `meta/di-decision-tradeoff/SKILL.md` |
 | 1.0.9 | `meta/doc-for-agents/SKILL.md` |
 | 1.22.13 | `meta/knowledge-governance/SKILL.md` |
 | 1.18.0 | `meta/mi-memory/SKILL.md` |
@@ -130,7 +130,7 @@
 | 1.0.0 | `meta/shendeng-psychology/SKILL.md` |
 | 1.15.18 | `meta/skill-hardline-and-curator/SKILL.md` |
 | 1.0.0 | `meta/thinking-model-router/SKILL.md` |
-| 2.26.0 | `meta/ti-critical-reasoning/SKILL.md` |
+| 2.27.0 | `meta/ti-critical-reasoning/SKILL.md` |
 | 1.1.0 | `media/image-processor/SKILL.md` |
 | 1.0.1 | `media/image-to-editable-pptx/SKILL.md` |
 | 1.11.0 | `media/pi-audio/SKILL.md` |
diff --git a/engineering/vi-fact-verification/SKILL.md b/engineering/vi-fact-verification/SKILL.md
index 49d0769..053064f 100644
--- a/engineering/vi-fact-verification/SKILL.md
+++ b/engineering/vi-fact-verification/SKILL.md
@@ -3,7 +3,7 @@ name: vi-fact-verification
 description: 核验事实、来源、数据与验收结论：按来源独立性分级并给出真/误导/夸大/缺证据/假判定。适用：核实论断是否成立、数据是否支撑结论或验收结果是否过关。不适用：代码/脚本生成物跑通测试（转 wb-artifact-verification）或学术参考文献 DOI 核查（转 citation-fabrication-guard）。
 module: VI
 modules: VI,EI
-version: 1.88.0
+version: 1.89.0
 ---
 
 # VI · 事实与结果验证（Verification Intelligence）
@@ -481,20 +481,17 @@ version: 1.88.0
 ## r1633B · statcheck：APA 统计量—自由度—p 值复算成一致性筛查（正文见 `references/r1633B_statcheck统计报告一致性.md`；零丢失，保留路由不掉链）
 ## r1635B · 脆性指数 Fragility Index：用事件翻转次数检验二分类 RCT 显著结果的稳健性（正文见 `references/r1635B_脆性指数FragilityIndex.md`；零丢失，保留路由不掉链）
 
-## r1637B · z-curve：用显著 z 值分布估计期望发现率 EDR 与可重复率 ERR（VI · 2026-12-27 实拉，5 独立域一手；全文 `references/r1637B_zcurve期望发现率与可重复率.md`）
-- 独点1：z-curve 对一组显著 z 值拟合“零效应+多功效”混合模型，估计 EDR（选择前所有检验平均功效）、ERR（选择后显著结果平均功效），并与 ODR（报告集合显著比例）对照；ODR≫EDR＝选择性报告/低功效信号；`zcurve()` 默认 EM，支持 KD2 密度/censored EM，相关结果用 `zcurve_clustered()`
-- 独点2：社会心理两样本 k=678/2,208：ODR=90%/89% 而 EDR=16%[5,32]%/14%[7,23]%；ERR=44%[35,52]%/51%[45,56]%，高于 OSC 实际复现 25%[13,37]%；EDR 低≠造假，不能给单篇下真假判决；不区分方向、假定统一 α、小集合不稳、模拟误差可达约 4 个百分点
-- 独点3：落地=先划集合与纳入排除→核足够多可转 z 显著结果（仅 1–2 篇不跑）→`zcurve(z, method="EM", bootstrap=1000)` 或聚类版→报 k/显著 n/ODR/EDR/ERR/Soric FDR/File Drawer R/95%CI/模型→结论只写集合层面，行动走预注册/全量报告/复现；与 §r1633B statcheck、§r1635B 脆性指数分工
-- 来源标注（2026-12-27）：https://fbartos.github.io/zcurve/；https://pure.uva.nl/ws/files/260102122/Galley_MP_2021_2720_Bartos-1.pdf；https://cran.r-project.org/web/packages/zcurve/zcurve.pdf；https://replicationindex.com/2020/01/10/z-curve-2-0/；https://raw.githubusercontent.com/FBartos/zcurve/master/README.md ｜ 判重双键全库 `z-curve`/`expected discovery rate` 0 命中；GitHub `FBartos/zcurve` 14★；豆包自留地 0 落地
-
-## r1639B · Tortured phrases 问题论文指纹：同义替换固定术语的语言层初筛（VI · 2026-12-27 实拉，4 独立域一手；全文 `references/r1639B_TorturedPhrases问题论文指纹.md`）
-- 独点1：tortured phrases＝成熟术语被逐词同义替换成怪异搭配（counterfeit consciousness→artificial intelligence，profound neural organization→deep neural network）；Cabanac 2021 查 Microprocessors and Microsystems 1,078 篇，伴引用不存在文献/图片复用/异常编辑周期，2021-06-17 前 0 篇 PubPeer 评论
-- 独点2：PPS 用 276 条指纹（2022）识别 1,694 篇；公开列表 2,088 疑似、744 已标；2023-10 已标记 11,945 篇；2025 正则复核 2,455 篇与 PPS 重叠 1,948（58%），top200 人工复核 48 误报/52 漏报——只作线索不作判决
-- 独点3：判据=同一段≥2 条怪搭配才提高警觉；反推标准术语+PPS/指纹表核对；结合引用/图像/编辑周期/PubPeer 多信号；只写“命中可疑短语建议人工核查”，不写造假；可用 scienceverse 备份表离线扫
-- 来源标注（2026-12-27）：https://arxiv.org/pdf/2107.06751；https://arxiv.org/pdf/2210.04895；https://arxiv.org/html/2402.03370v1；https://peerreviewcongress.org/abstract/screening-articles-for-tortured-phrases-with-a-regular-expressions-based-detector；https://github.com/scienceverse/problematic-paper-screener-backup；https://github.com/giladfeldman/torturedcheck ｜ 判重双键全库 `tortured phrases`/`论文工厂` 0 命中；GitHub 同类 5/2 仓；豆包自留地 0 落地
+## r1637B · z-curve：用显著 z 值分布估计期望发现率 EDR 与可重复率 ERR（正文见 `references/r1637B_zcurve期望发现率与可重复率.md`；零丢失，保留路由不掉链）
+## r1639B · Tortured phrases 问题论文指纹：同义替换固定术语的语言层初筛（正文见 `references/r1639B_TorturedPhrases问题论文指纹.md`；零丢失，保留路由不掉链）
 
 ## r1641C · PET-PEESE：用精度效应检验选择 PET/PEESE，条件校正发表偏倚（VI · 2026-12-27 实拉，7 独立域一手；全文 `references/r1641C_PET-PEESE精度效应校正.md`）
 - 独点1：PET＝WLS `effect_i=μ_PET+αSE_i+e_i`（权重 `1/SE_i²`）检验 H0:μ_PET=0；PEESE＝WLS `effect_i=μ_PEESE+α₂SE_i²+e_i` 取截距；条件规则＝PET 拒绝 H0→报 PEESE，不拒绝→报 PET；与只查漏斗不对称的 Egger 检验分工。
 - 独点2：边界＝k<10、真实效应异质性大、原始样本量相近且小则偏倚（van Aert 2019）；只有少数研究、全小样本、极高异质性时表现差（Stanley 2016，但常规元分析更差）；2025 相关性元分析显示典型条件下近乎消除选择偏倚且 Type I 守住名义水平，但条件切换抬高 RMSE；p-hacking 极端场景可严重负偏（博客预警）。
 - 独点3：落地＝效应方向统一并报每个 effect_i/SE_i→k 足够才做→PET 与 PEESE 两回归同权重复算→预先固定 α/单双尾（原文建议 10%，全小样本时单尾 α=.10）与方向规则→并报常规元分析/Egger/k/I²/τ²/敏感性→结论只写“在该元回归假设下”；触发词：PET-PEESE、precision-effect test、precision-effect estimate with standard error、发表偏倚、publication selection bias、漏斗图不对称、Egger、元回归。
 - 来源标注（2026-12-27）：https://gwern.net/doc/statistics/meta-analysis/2013-stanley.pdf；https://journals.plos.org/plosone/article/file?id=10.1371%2Fjournal.pone.0215052&type=printable；https://www.hendrix.edu/uploadedFiles/Departments_and_Programs/Business_and_Economics/AMAES/Limitations%20of%20PET-PEESE.pdf；https://www.cambridge.org/core/journals/research-synthesis-methods/article/reducing-the-biases-of-the-conventional-metaanalysis-of-correlations/BDFE8B7111DB22CCCE8E14B4B93D24EA；https://replicationindex.com/2025/07/02/beyond-carter-et-al-2019-p-hacking-in-small-samples/；https://github.com/rmetaverse/pubBias；https://github.com/alisoncholland/Meta-analysis-code ｜ 判重双键全库 `PET-PEESE`/`精度效应估计` 0 命中；GitHub 同类 48 仓；豆包自留地 0 落地
+
+## r1643C · HKSJ（Hartung–Knapp–Sidik–Jonkman）随机效应元分析：少研究改用 t_{k−1} 与异质性残差方差校正（VI · 2026-12-27 实拉，14 站实拉含 GitHub 3；全文 `references/r1643C_HKSJ随机效应元分析.md`）
+- 独点1：HKSJ 不改合并点估计 μ̂=Σw_i y_i/Σw_i（w_i=1/(s_i²+τ̂²)），但加异质性残差二次型 q=[1/(k−1)]Σw_i(y_i−μ̂)²，SE_HKSJ=sqrt(q/Σw_i)，CI=μ̂±t_{k−1,1−α/2}SE_HKSJ；mKH 用 q*=max(1,q) 防 CI 短于常规；metafor 用 test="knha"/"hksj"，test="adhoc" 限制 SE 不小于未调整。
+- 独点2：IntHout 2014 模拟（2–20 研究）：5% 水平 HKSJ 错误率最多翻倍、DL 可超 30%；689 个 Cochrane 元分析中 DL 显著 315 个，其中 25.1% 在 HKSJ 下不显著（反向仅 14 个），≤5 研究且样本量比>5 时更甚；Röver 2015 推荐 mKH，Langan 2018/19 推荐 REML τ² 且 HKSJ 覆盖 94–96%，但罕见事件 OR 可低至 85%；Jackson 2017 警告 HKSJ 可因 q<1 反而更窄、建议并报常规随机效应；Friede 2017：2 研究+异质性时 HKSJ/mKH CI 极宽不可判定。
+- 独点3：判据＝审随机效应元分析→核 k/τ²估计器/是否 test="knha"→用 metafor::rma(yi,vi,method="REML",test="knha") 复算→q<1 时并报 test="adhoc" 或 mKH→报合并效应、HKSJ CI、t/F、k、τ²/I²、估计器/变体及结论是否翻转；反模式＝DL/z 默认直接宣称显著、事后换方法、固定效应套 HKSJ、k=2 或罕见事件硬下结论；触发词：HKSJ、Hartung-Knapp、Sidik-Jonkman、Knapp-Hartung、mKH、knha、test="adhoc"、metafor、DerSimonian-Laird、REML、随机效应元分析、异质性方差、τ²不确定性。
+- 来源标注（2026-12-27）：https://pmc.ncbi.nlm.nih.gov/articles/PMC4015721/；https://arxiv.org/pdf/1508.01227；https://eprints.whiterose.ac.uk/134365/1/Langan_et_al_2018_Research_Synthesis_Methods.pdf；https://pmc.ncbi.nlm.nih.gov/articles/PMC5628734/；https://pmc.ncbi.nlm.nih.gov/articles/PMC5516158/；https://wviechtb.github.io/metafor/reference/misc-recs.html；https://www.jstatsoft.org/article/view/v036i03/v36i03.pdf；https://github.com/wviechtb/metafor ｜ 判重双键全库 `HKSJ`/`Hartung-Knapp` 0 命中；GitHub `Hartung Knapp` 6 仓/`metafor` 890 仓（wviechtb 327★）、`guido-s/meta` 107★；豆包自留地 0 落地
diff --git a/engineering/vi-fact-verification/references/knowledge-base.md b/engineering/vi-fact-verification/references/knowledge-base.md
index 878ed37..08809fd 100644
--- a/engineering/vi-fact-verification/references/knowledge-base.md
+++ b/engineering/vi-fact-verification/references/knowledge-base.md
@@ -23,3 +23,5 @@
 ## r1639B · Tortured phrases 问题论文指纹：同义替换固定术语的语言层初筛（正文见 `references/r1639B_TorturedPhrases问题论文指纹.md`；零丢失，保留路由不掉链）
 
 ## r1641C · PET-PEESE：用精度效应检验选择 PET/PEESE，条件校正发表偏倚（正文见 `references/r1641C_PET-PEESE精度效应校正.md`；零丢失，保留路由不掉链）
+
+## r1643C · HKSJ（Hartung–Knapp–Sidik–Jonkman）随机效应元分析：少研究改用 t_{k−1} 与异质性残差方差校正（正文见 `references/r1643C_HKSJ随机效应元分析.md`；零丢失，保留路由不掉链）
diff --git "a/engineering/vi-fact-verification/references/r1643C_HKSJ\351\232\217\346\234\272\346\225\210\345\272\224\345\205\203\345\210\206\346\236\220.md" "b/engineering/vi-fact-verification/references/r1643C_HKSJ\351\232\217\346\234\272\346\225\210\345\272\224\345\205\203\345\210\206\346\236\220.md"
new file mode 100644
index 0000000..f14436f
--- /dev/null
+++ "b/engineering/vi-fact-verification/references/r1643C_HKSJ\351\232\217\346\234\272\346\225\210\345\272\224\345\205\203\345\210\206\346\236\220.md"
@@ -0,0 +1,53 @@
+# r1643C · HKSJ（Hartung–Knapp–Sidik–Jonkman）调整：随机效应元分析少研究时不要用 DL 正态 CI，改用 t 分布与加权残差方差（VI · 2026-12-27 实拉）
+
+> 定位：HKSJ 是随机效应元分析的**推断校正**：合并点估计仍用逆方差随机效应权重，但标准误乘以异质性残差二次型 `sqrt(q)`，参考分布由标准正态改为 `t_{k−1}`（元回归为 `t_{k−p}`），以反映 `τ²` 估计的不确定性。它不改变点估计，专治 DerSimonian–Laird（DL）在少研究/异质性下的假阳性与过窄置信区间。
+> 相邻分工：§r1219D 元分析异质性 Q/I² 管“有没有/多强异质性”；§r1641C PET-PEESE 与 §r831A Egger 管发表偏倚；本条专管**随机效应合并效应 CI/检验的小样本与 τ² 不确定性校正**，不重复异质性检验或发表偏倚校正。
+
+## 一、方法定义与常用变体
+
+- **随机效应模型（V17 §Methods；V10 §Background）**：研究 i 的效应 `y_i ~ N(μ, s_i²+τ²)`；权重 `w_i=1/(s_i²+τ̂²)`；合并估计 `μ̂=Σw_i y_i / Σw_i`；常规正态（DL/Wald）标准误 `SE_normal=sqrt(1/Σw_i)`，用 `z` 或正态分位构 CI。
+- **HKSJ 标准误与检验（V10；V14 §2；V22 §2）**：`q = [1/(k−1)] Σ w_i (y_i−μ̂)²`；`SE_HKSJ = sqrt(q / Σw_i)`；`t = (μ̂−μ0)/SE_HKSJ ~ t_{k−1}`；CI 为 `μ̂ ± t_{k−1,1−α/2} SE_HKSJ`。所以 CI 同时受 `sqrt(q)` 与更重的 `t` 尾部影响；`q>1` 时比常规更宽，`q<1` 时可能反而更窄（V22 §3.2）。
+- **修正 mKH（V10；V15）**：令 `q*=max{1,q}`，保证 CI 永不短于常规正态 CI，更保守；Röver 2015 推荐在只有少数研究且研究精度/样本量差异大时使用 mKH，因为标准 HKSJ 在这种情况下会超出名义错误率。
+- **元回归推广**：`k−p` 自由度（p=模型系数个数，含截距），个体系数用 t 分布、Omnibus 检验用 `F(m, k−p)`；`metafor` 文档明确 `test="knha"`（等价 `test="hksj"`）即 Hartung/Sidik–Jonkman/Knapp–Hartung 方法（V4；V5；V6 §3.4）。
+- **`test="adhoc"`**：Knapp–Hartung 方法加“调整后 SE 不得小于未调整 SE”的限制（对应 Jackson et al. 2017 §4.3 的约束缩放因子 H 方案；V5）。注意它与 Röver 的 `q*=max(1,q)` 目标相近但实现口径不同，报告时要写清用了哪一个（V5；V10）。
+- **实现**：R `metafor::rma(yi, vi, method="REML", test="knha")` 或 `test="hksj"`；`meta` 包也提供 HK 选项（V4；V8；V19）。**只用于随机/混合效应模型**，不要用于固定效应模型（V6 §3.4；V4）。
+
+## 二、证据强度与边界（按来源分层）
+
+- **IntHout et al. 2014（V17，BMC Med Res Methodol 14:25）**：模拟 2–20 项研究、多种样本量组合与 I²=0–0.9；α=5% 时 HKSJ 第一类错误率**最多约翻倍**，而 DL 可**超过 30%**；689 个 Cochrane 元分析经验数据：DL 显著 315 个，其中 79 个（**25.1%**）在 HKSJ 下不再显著，反向只有 14 个；在 ≤5 研究且最大/最小样本量比 >5 时差异更大（连续结局 13/22=59.1% 由显著变不显著）。结论：HKSJ 可作为常规默认，但 **≤5 研究且样本量极不均衡仍需额外谨慎**。
+- **Röver, Knapp & Friede 2015（V10，arXiv:1508.01227v3）**：标准 HKSJ 在研究精度相近时表现好，但研究标准误差异大时名义错误率超标；mKH 更保守、错误率更接近名义水平，尤其在少研究且精度差异大时；明确推荐 mKH。
+- **Langan et al. 2018/2019（V14，Research Synthesis Methods）**：比较 9 种异质性方差估计；DL 在小研究/罕见二分类事件下负偏，PM 在样本量差异大时正偏；推荐 **REML** 估计 τ²；HKSJ 的 95%CI 覆盖在 SMD 各场景为 **94–96%** 且对 τ² 估计器不敏感；但**罕见事件 OR（事件率 .05）小到中等样本时 HKSJ 覆盖可低至 85%**，所有方法都差，不能宣称 HKSJ 万能。
+- **Jackson et al. 2017（V22，Stat Med 36:3923–3934）**：系统列出对 HKSJ 的保留意见——缩放因子 `H*` 分布复杂、某些数据集中 HKSJ 的 CI 会比常规随机效应更短（把 `q<1` 当“更保守”会误判）；结论是 HKSJ 可作为常规方法的合适替代，但提倡者需准备辩护，且**用常规随机效应分析（而非共同效应分析）做敏感性分析**；不主张完全抛弃常规方法。
+- **Friede et al. 2017（V15，Biometrical Journal 59:658–671）**：只有 **2 项研究且有异质性**时，标准正态覆盖差，HKSJ/mKH 通常给出非常宽、无法下结论的 CI；贝叶斯随机效应区间（覆盖合理先验）是折中——说明 k=2 时不能靠 HKSJ 得到可用结论。
+- **`metafor` JSS 论文（V6）**：k=13 示例用随机无关调节变量重复模拟，DL 正则检验经验第一类错误约 .09，`knha=TRUE` 约 .06；`metafor` 推荐实践（V4）明确：默认 `test="z"` 在 k 小或异质性下可能不名义，**强烈建议 `test="knha"`**，并推荐 REML 估 τ²。
+- **推论边界**：HKSJ 不消除异质性、不修复发表偏倚/研究偏倚、不替代原始研究质量评估；k 很小（尤其 k=2）或罕见事件时只能报“不确定/需更多证据”，不能靠换检验强行显著。
+
+## 三、可用判据（读元分析/自己做合并时）
+
+1. **先看设计与 k**：随机/混合效应？研究报告了几个研究（k）、每个 yes/no；k<10（尤其 ≤5）或样本量差异大时，看到只报 DL/z 正态 CI 就应要求 HKSJ/ mKH 复算；k=2 有异质性直接标注“CI 很宽/不可判定”。
+2. **查 τ² 估计与软件口径**：是否用 REML（推荐）或 DL/PM；是否报 τ²、I²、Q；是否说明用的是 `knha`/`hksj`、`adhoc` 还是 mKH（`q*=max(1,q)`）。
+3. **复算**：用 `metafor::rma(yi, vi, method="REML", test="knha")`（或 `test="hksj"`）；若发现 `q<1`、HKSJ CI 短于常规，改用/并报 `test="adhoc"` 或 mKH 并解释；同时报常规随机效应结果作敏感性分析（Jackson 2017 建议）。
+4. **看效应方向与尺度**：OR/RR/HR 先取 log 再合并，CI 反变换回原尺度；不要把 log 尺度结果直接当原尺度；罕见事件/零事件核查连续性校正与估计器。
+5. **报告六件**：合并效应 + HKSJ CI + t/F 统计量 + k + τ²/I² + τ² 估计器/调整变体；多模型对比（常规 vs HKSJ/mKH）并明确结论是否翻转。
+6. **反模式**：软件默认 DL/z 直接报“显著”；事后看到不显著才换 HKSJ 却不预先声明；把 HKSJ 当“已处理所有异质性”；对固定效应模型套 HKSJ；用 k=2 的 HKSJ 宽 CI 中心硬下显著结论；对罕见事件 OR 小样本宣称 HKSJ 覆盖可靠。
+
+## 四、来源（2026-12-27 实拉均 HTTP 200；失败站未采信）
+
+- V17 IntHout, Ioannidis & Borm (2014). *The Hartung-Knapp-Sidik-Jonkman method for random effects meta-analysis is straightforward and considerably outperforms the standard DerSimonian-Laird method.* BMC Med Res Methodol 14:25（PMC4015721，222,670B）：https://pmc.ncbi.nlm.nih.gov/articles/PMC4015721/
+- V10 Röver, Knapp & Friede (2015). *Hartung-Knapp-Sidik-Jonkman approach and its modification for random-effects meta-analysis with few studies.* arXiv:1508.01227v3（PDF，184,254B）：https://arxiv.org/pdf/1508.01227
+- V14 Langan et al. (2018 accepted). *A comparison of heterogeneity variance estimators in simulated random-effects meta-analyses.* Research Synthesis Methods（White Rose 作者稿 PDF，1,298,781B）：https://eprints.whiterose.ac.uk/134365/1/Langan_et_al_2018_Research_Synthesis_Methods.pdf
+- V22 Jackson, Law, Rücker & Schwarzer (2017). *The Hartung-Knapp modification for random-effects meta-analysis: a useful refinement but are there any residual concerns?* Stat Med 36(25):3923–3934（PMC5628734，225,311B）：https://pmc.ncbi.nlm.nih.gov/articles/PMC5628734/
+- V15 Friede, Röver, Wandel & Neuenschwander (2017). *Meta-analysis of two studies in the presence of heterogeneity with applications in rare diseases.* Biometrical Journal 59(4):658–671（PMC5516158，196,105B）：https://pmc.ncbi.nlm.nih.gov/articles/PMC5516158/
+- V4 `metafor` 官方 *Some Recommended Practices*（25,722B）：https://wviechtb.github.io/metafor/reference/misc-recs.html
+- V5 `metafor` `rma.uni` 参考文档（`test="knha"/"hksj"/"adhoc"`，64,482B）：https://search.r-project.org/CRAN/refmans/metafor/html/rma.uni.html
+- V6 Viechtbauer (2010). *Conducting meta-analyses in R with the metafor package.* J Stat Softw 36(3):1–48（JSS PDF，1,017,160B）：https://www.jstatsoft.org/article/view/v036i03/v36i03.pdf
+- V18/V19 GitHub `wviechtb/metafor`（327★）与 README：https://github.com/wviechtb/metafor ；https://raw.githubusercontent.com/wviechtb/metafor/master/README.md
+- V8/G9 GitHub `guido-s/meta`（107★，GPL-2.0，仓库页 267,989B；API 5,557B）：https://github.com/guido-s/meta
+- 检索：G4 GitHub API `Hartung Knapp` 6 仓（`metafor` 890 仓头部为 `wviechtb/metafor`）；G5 `metafor` 63,658B
+- 失败/非正文：V1/V2/V9/V11/V12/V16 BMC 503、V7 旧仓库 404、V20 404、V21 JOSPT 403；V13 抓到无关 PMC 文章（PMC4015726），弃用。
+
+## 五、判重与落地
+
+- 写前全库（7,984 个文本文件，排除 `.git`；另核近 3 日豆包/WB 124 份留痕）双键 `HKSJ`＝0、`Hartung-Knapp`＝0；旁查 `Hartung Knapp`＝0、`Sidik-Jonkman`＝0、`Knapp-Hartung`＝0、`mKH`＝0、`Rover 2015`＝0、`IntHout 2014`＝0、`test="knha"`＝0、`test="hksj"`＝0。
+- 外部 GitHub：`Hartung Knapp` 6 仓（多为 0–1★ 复现/教学仓），`metafor` 890 仓（`wviechtb/metafor` 327★ 为权威实现），`guido-s/meta` 107★ GPL-2.0；本地仓无同主题专节（§r1219D 只讲 Q/I²，§r1641C 只讲 PET-PEESE 发表偏倚）。
+- **提升层**：工具 / 工作流 / 可复用 Skill（元分析统计审查与复算单）。**触发词**：HKSJ、Hartung-Knapp、Hartung-Knapp-Sidik-Jonkman、Sidik-Jonkman、Knapp-Hartung、modified Knapp-Hartung、mKH、knha、hksj、test="adhoc"、metafor、meta、DerSimonian-Laird、DL、REML、random-effects meta-analysis、随机效应元分析、小样本元分析、异质性方差、τ² 不确定性。
\ No newline at end of file
diff --git "a/memory/co-learn/doubao/2026-12-27/2026-12-27_\345\255\246\344\271\240\350\275\256r1643_\344\270\211\350\275\256\345\256\236\346\213\211_TI_DI_VI_sensemakr\347\250\263\345\201\245\346\200\247\345\200\274RV\344\270\216SMAA\344\270\216HKSJ.md" "b/memory/co-learn/doubao/2026-12-27/2026-12-27_\345\255\246\344\271\240\350\275\256r1643_\344\270\211\350\275\256\345\256\236\346\213\211_TI_DI_VI_sensemakr\347\250\263\345\201\245\346\200\247\345\200\274RV\344\270\216SMAA\344\270\216HKSJ.md"
new file mode 100644
index 0000000..3fcc499
--- /dev/null
+++ "b/memory/co-learn/doubao/2026-12-27/2026-12-27_\345\255\246\344\271\240\350\275\256r1643_\344\270\211\350\275\256\345\256\236\346\213\211_TI_DI_VI_sensemakr\347\250\263\345\201\245\346\200\247\345\200\274RV\344\270\216SMAA\344\270\216HKSJ.md"
@@ -0,0 +1,115 @@
+# 2026-12-27 学习轮 r1643｜TI / DI / VI｜sensemakr 稳健性值 RV · SMAA 随机多准则可接受性分析 · HKSJ 随机效应元分析
+
+- 轮号：r1643（最新留痕 r1642 ⇒ +1）；今日目录 `memory/co-learn/doubao/2026-12-27/`。
+- 模块：固定顺序 TI→DI→EI→VI→RI→MI→KI→CI→OI→PI→SI→AI→PDI（KI 排除）；上轮 r1642 用 EI/RI/MI，本轮从固定顺序头扫未被上轮用到的下一组 3 个为 **TI / DI / VI**。
+- 四件套预读：`00_做前预读_共学三方纪律.md`、`00_DeepLearningAI每日学习规则.md`、`memory/co-learn/doubao/00_做前预读_指针.md`、`memory/co-learn/doubao/00_换号继承_先读我.md` 已逐份读；格式参照 `2026-12-27_学习轮r1642_三轮实拉_EI_RI_MI_fsyncgate与重大事件审核与动作记忆效应.md`。
+- 同步与并发：`git pull --ff-only` 返回 Already up to date；HEAD=`50442a3`（r1642），本地领先 `origin/main` 11 个提交（无 GitHub 写凭证，push 仅试 1 次失败）；提交前再复核 HEAD 防并发插入。
+
+## 判重基线
+
+- 写前 `r1643_sources/dedup_before.txt`：全库 7,984 个文本文件（排除 `.git`；git tracked 8,024 含二进制）+ 近 3 日（12-25/26/27）豆包与 workbuddy 留痕共 124 份（doubao 73/29/12；workbuddy 2026-12-26=10）扫描；三主题双键均 **0 命中**。
+- TI：双键 `sensemakr`＝0、`robustness value`＝0；旁查 `omitted variable bias`＝0、`partial R²`＝0、`Cinelli`＝0、`ovb_minimal_reporting`＝0；`未观测混杂` 仅旧 SKILL 泛词 1 命中，非本方法专节。
+- DI：双键 `SMAA`＝0、`stochastic multicriteria acceptability analysis`＝0；旁查 `rank acceptability index`＝0、`central weight vector`＝0、`SMAA-2`＝0、`随机多准则可接受性分析`＝0。
+- VI：双键 `HKSJ`＝0、`Hartung-Knapp`＝0；旁查 `Hartung Knapp`＝0、`Sidik-Jonkman`＝0、`Knapp-Hartung`＝0、`mKH`＝0、`Rover 2015`＝0、`IntHout 2014`＝0、`test="knha"`＝0、`test="hksj"`＝0。
+- 近期留痕与 GitHub 外检同步对照（见下表）均无同题已落地条目。
+
+## 信源实拉表（2026-12-27，python urllib 原始响应存 `~/Doubao/chats/auto-learn/r1643_sources/`）
+
+| ID | 模块 | URL | HTTP | 字节 | SHA1前12 | 结果 |
+|---|---|---|---:|---:|---:|---|
+| T1 | TI | https://escholarship.org/content/qt0pg6471b/qt0pg6471b_noSplash_0809a8000017215cf16cf67fb4d738e7.pdf?t=rhi25k | 200 | 715,420 | 2617f40dbde9 | 核心：Cinelli–Hazlett 2020 JRSS-B 全文 PDF（偏 R²/OVB、RV、Darfur 表1、基准边界） |
+| T4 | TI | https://cran.r-project.org/web/packages/sensemakr/vignettes/sensemakr.html | 200 | 199,633 | 20dbf22fe8f2 | 核心：sensemakr CRAN vignette（Darfur 复现、benchmark_covariates/kd、绘图与报告） |
+| T6 | TI | https://github.com/carloscinelli/sensemakr | 200 | 302,985 | 0736b9200263 | 同类仓库：carloscinelli/sensemakr（100★，R 包源码/主页） |
+| T7 | TI | https://raw.githubusercontent.com/carloscinelli/sensemakr/master/README.md | 200 | 11,185 | c48e79ffb6a4 | 核心：sensemakr README（Darfur 输出、1×–3× female 边界） |
+| T8 | TI | https://github.com/nlapier2/PySensemakr | 200 | 279,445 | 2d7be02db677 | 同类仓库：nlapier2/PySensemakr（61★，MIT，Python 实现） |
+| T10 | TI | https://cran.r-project.org/web/packages/sensemakr/sensemakr.pdf | 200 | 181,616 | 849ecea664eb | 核心：sensemakr CRAN 手册 PDF（函数与参数） |
+| T11 | TI | https://raw.githubusercontent.com/nlapier2/PySensemakr/master/README.md | 200 | 6,183 | 9e6455c3fda8 | 补充：PySensemakr README（Python 调用） |
+| G1 | TI | https://api.github.com/search/repositories?q=sensemakr&per_page=10 | 200 | 62,922 | 9fb9057daa12 | GitHub 检索：sensemakr（total 15） |
+| G6 | TI | https://api.github.com/search/repositories?q=omitted%20variable%20bias%20sensitivity&per_page=10 | 200 | 67,481 | b9180636734c | GitHub 检索：omitted variable bias sensitivity（total 11） |
+| D1 | DI | https://fenix.tecnico.ulisboa.pt/downloadFile/563568428722236/Artigo%20Inv%205_2005.pdf | 200 | 277,616 | 5364bc62e337 | 核心：Tervonen & Figueira SMAA 综述作者稿 PDF（D1–D4 定义、模拟精度、局限） |
+| D4 | DI | https://cran.r-project.org/web/packages/smaa/smaa.pdf | 200 | 163,381 | d57cc688c4e8 | 核心：R 包 smaa 手册 PDF（smaa/smaa.values/smaa.ranks/smaa.ra/smaa.cw/smaa.cf + hitandrun） |
+| D6 | DI | https://github.com/alfonsomateoscaballero/DR-SMAA | 200 | 248,446 | 9d683512feb6 | 外部参照：DR-SMAA（0★，distributionally robust SMAA 复现材料） |
+| D8 | DI | https://github.com/gertvv/rsmaa | 200 | 198,765 | c923ffdc2038 | 同类仓库：gertvv/rsmaa（11★，R 实现仓库） |
+| D9 | DI | https://raw.githubusercontent.com/gertvv/rsmaa/master/README.md | 200 | 419 | cd1cfb2b3c50 | 补充：rsmaa README（CRAN 包说明） |
+| D11 | DI | https://cran.r-project.org/web/packages/smaa/index.html | 200 | 5,314 | 4740a73f6f22 | 补充：CRAN smaa 页面（v0.3-4，GPL-3，suggests hitandrun） |
+| G2 | DI | https://api.github.com/search/repositories?q=SMAA%20multicriteria&per_page=10 | 200 | 14,223 | 6986a024eaf6 | GitHub 检索：SMAA multicriteria（total 2） |
+| G3 | DI | https://api.github.com/search/repositories?q=stochastic%20multicriteria%20acceptability%20analysis&per_page=10 | 200 | 6,873 | cc0b5f33889f | GitHub 检索：stochastic multicriteria acceptability analysis（total 1） |
+| G7 | DI | https://api.github.com/search/repositories?q=smaa&per_page=10 | 200 | 60,483 | 5735be343ead | GitHub 检索：smaa（total 964，多为图形抗锯齿同名噪音） |
+| G11 | DI | https://api.github.com/search/repositories?q=stochastic+multi-criteria+acceptability&per_page=10 | 200 | 5,695 | cfd10fc51b32 | GitHub 检索：stochastic multi-criteria acceptability（total 1，cran/smaa） |
+| V4 | VI | https://wviechtb.github.io/metafor/reference/misc-recs.html | 200 | 25,722 | 70ae41dbf197 | 核心：metafor 推荐实践（test="knha"，REML 推荐，默认 z 不足） |
+| V5 | VI | https://search.r-project.org/CRAN/refmans/metafor/html/rma.uni.html | 200 | 64,482 | 0b38b6bbf5bc | 核心：metafor rma.uni 文档（test="knha"/"hksj"/"adhoc"） |
+| V6 | VI | https://www.jstatsoft.org/article/view/v036i03/v36i03.pdf | 200 | 1,017,160 | b74b5f62e9bc | 核心：Viechtbauer 2010 JSS metafor 论文（DL vs knha 模拟） |
+| V8 | VI | https://github.com/guido-s/meta | 200 | 267,989 | bcdab13d23db | 同类仓库：guido-s/meta（107★，GPL-2.0，R 包） |
+| V10 | VI | https://arxiv.org/pdf/1508.01227 | 200 | 184,254 | fca62bfc8109 | 核心：Röver 2015 arXiv 1508.01227v3（mKH、少研究、精度差异） |
+| V14 | VI | https://eprints.whiterose.ac.uk/134365/1/Langan_et_al_2018_Research_Synthesis_Methods.pdf | 200 | 1,298,781 | 23aea557694b | 核心：Langan et al. 2018 accepted（9 种 τ² 估计、REML、HKSJ 覆盖 94–96%） |
+| V15 | VI | https://pmc.ncbi.nlm.nih.gov/articles/PMC5516158/ | 200 | 196,105 | ca241ae12535 | 核心：Friede et al. 2017（两研究+异质性 HKSJ/mKH CI 极宽） |
+| V17 | VI | https://pmc.ncbi.nlm.nih.gov/articles/PMC4015721/ | 200 | 222,670 | 9df36f5c5f93 | 核心：IntHout et al. 2014 BMC（模拟错误率、689 元分析 25.1%） |
+| V18 | VI | https://github.com/wviechtb/metafor | 200 | 314,175 | 45322cc57175 | 同类仓库：wviechtb/metafor（327★） |
+| V19 | VI | https://raw.githubusercontent.com/wviechtb/metafor/master/README.md | 200 | 14,154 | 83fc42631a42 | 补充：metafor README |
+| V22 | VI | https://pmc.ncbi.nlm.nih.gov/articles/PMC5628734/ | 200 | 225,311 | 9a1412a87b54 | 核心：Jackson et al. 2017 Stat Med（HKSJ 保留意见、q<1、常规作敏感性） |
+| G4 | VI | https://api.github.com/search/repositories?q=Hartung%20Knapp&per_page=10 | 200 | 45,896 | 87fe0388d3fa | GitHub 检索：Hartung Knapp（total 6，均 0★小仓） |
+| G5 | VI | https://api.github.com/search/repositories?q=metafor&per_page=10 | 200 | 63,658 | 3d98b5da76e1 | GitHub 检索：metafor（total 890，头部仅 wviechtb/metafor 相关） |
+| G9 | VI | https://api.github.com/repos/guido-s/meta | 200 | 5,557 | 7962227a0f6f | GitHub repo API：guido-s/meta（107★，GPL-2.0） |
+
+- 总计 55 个抓取记录（含 GitHub API/仓库页）：HTTP **200×36**、403×8、503×7、404×3、202×1；采用 **33 站**为核心依据（上表，全部 200）；另 3 个 200 为 T9 误抓无关 arXiv、V3 arXiv 摘要页、V13 误抓无关 PMC 文章，均弃用/未采信。
+- 失败/非正文样例：T2 OUP 403（5,388B / 9da8837be40b）；T3 503（91B / 24b9a495b95c）；T5 403（5,433B / b8fbfd1faf48）；D2 Wiley 403（5,407B / 1cba0f1d2bf8）；D3 202 空包 0B（da39a3ee5e6b）；D5 403（5,391B / d886eb7a73b7）；D7 403（832,979B / ca9faa165991）；V1/V2/V9/V11/V12/V16 503；V7 404（224,646B / e0a3efd9c316）；V20 404（14B / 78fb38f212fa）；V21 403（5,363B / 9573b75f69e2）；G8/G10 匿名限流 403（280B）；均未作核心依据。
+
+### GitHub 外部同类检索（api.github.com/search/repositories，2026-12-27）
+
+| 模块 | query | HTTP | SHA1前12 / 字节 | total_count | 前 3 结果（stars，截断） |
+|---|---|---|---:|---:|---|
+| TI | sensemakr | 200 | 9fb9057daa12 / 62,922 | 15 | carloscinelli/sensemakr(100★); nlapier2/PySensemakr(61★,MIT); carloscinelli/dml.sensemakr(20★) |
+| TI | omitted variable bias sensitivity | 200 | b9180636734c / 67,481 | 11 | syrgkanislab/dml_sensitivity(0★,MIT); soojinpark33/Sensitivity-Analysis-for-CDA(2★); dbasu-umass/ovbsa(0★) |
+| DI | SMAA multicriteria | 200 | 6986a024eaf6 / 14,223 | 2 | alfonsomateoscaballero/DR-SMAA(0★); denizdurudervis/malat1-a549-crispri-mcda(0★,MIT，无关) |
+| DI | stochastic multicriteria acceptability analysis | 200 | cc0b5f33889f / 6,873 | 1 | alfonsomateoscaballero/DR-SMAA(0★) |
+| DI | smaa | 200 | 5735be343ead / 60,483 | 964 | iryoku/smaa(1154★); Chman/SMAA(422★); HansBambel/SmaAt-UNet(296★)（均图形抗锯齿同名噪音） |
+| DI | stochastic multi-criteria acceptability | 200 | cfd10fc51b32 / 5,695 | 1 | cran/smaa(0★) |
+| VI | Hartung Knapp | 200 | 87fe0388d3fa / 45,896 | 6 | mahmood726-cyber/metaregression-reproducible(0★); Rabbani-bot/meta-analysis-nitrogen-inhibitors(0★); 871922384/clinical-meta-regression-cli(0★) |
+| VI | metafor | 200 | 3d98b5da76e1 / 63,658 | 890 | wviechtb/metafor(327★); devlive-community/metaforge(1067★,Apache-2.0，无关); sail-sg/metaformer(502★,Apache-2.0，无关) |
+
+- 仓库页/API 实拉（HTTP 200）：TI T6 `carloscinelli/sensemakr`（302,985B / 0736b9200263，100★）；T8 `nlapier2/PySensemakr`（279,445B / 2d7be02db677，61★ MIT）；DI D8 `gertvv/rsmaa`（198,765B / c923ffdc2038，11★）；DI D6 `DR-SMAA`（248,446B / 9d683512feb6，0★）；VI V18 `wviechtb/metafor`（314,175B / 45322cc57175，327★）；V8 `guido-s/meta`（267,989B / bcdab13d23db，107★ GPL-2.0，API G9 5,557B / 7962227a0f6f）。
+- GitHub 结论：TI 有 `sensemakr`/PySensemakr 权威主线；DI 有 `rsmaa`/`cran/smaa` 真实实现但生态薄（`DR-SMAA` 仅复现材料）；VI 有 `wviechtb/metafor` 与 `guido-s/meta` 权威实现；本地仓三主题均无同题专节。
+
+## 深挖来源
+
+- **TI（sensemakr / RV）**：T1 抽取定义与导出：偏 R² 参数化 eq.8 `|bias|=sqrt(R²_{Y~Z|D,X}·R²_{D~Z|X}/(1−R²_{D~Z|X}))·sd(Y⊥X,D)/sd(D⊥X)`；§5.1 明确单个线性未观测混杂精确、多个/非线性混杂保守（含观测协变量函数形式误设）；Darfur 表1 给 DirectHarm 估计 0.097（SE 0.023，t=4.18，df=783），处理偏 R²=2.2%，RV=13.9%，RVα=7.6%，female 基准 `R²_{Y~Z|D,X}=12%`、`R²_{D~Z|X}=1%`；T7 README 给 1×/2×/3× female 调整后 0.0752（CI 0.0323–0.1182）/0.0529（0.0130–0.0929）/0.0304（−0.0063–0.0670）；T1 §6.1.2 说明 RV 在 OLS 精确、E-value 面向风险比（风险差近似），§6.2 警告非正式 benchmarking 会误导、§7 警告弱协变量基准的道德风险，§6.1.2 列非线性扩展为未来工作；T4/T7/T10 核对 `sensemakr()`、`ovb_minimal_reporting()`、`benchmark_covariates`、`kd` 用法；T11 核对 Python 包。
+- **DI（SMAA）**：D1 抽取 SMAA 原版 `a_i`（体积/期望最优权重占比，W 上无偏好均匀分布）、SMAA-2 排名可接受度 `b_i^r`（`b_i^1=a_i`、`Σ_i b_i^r=1`）、k-best `a_i^k`、中心权重 `w_i^c`（favorable weight space 重心，逆向决策支持）、置信因子 `p_i^c`（中心权重下仍最优的概率，低则指标精度不足）、holistic 可接受度 `a_i^h=Σα_r b_i^r`（metaweights 被批评为人为二阶假设，仅限初筛）；§5.2 精度公式 `K=1.96²/(4A²)`（A=.01→9,604 次）与中心权重再除 a_i、精度不随维数增长；§7 结论列尺度/权重语义（权重是 scaling factor 非 importance）、SMAA-2/SMAA-3/SMAA-P/Ref-SMAA/SMAA-TRI 选择树与 4 类局限；D4 抽取 `smaa(meas,pref)` 和 `smaa.values→smaa.ranks→smaa.ra→smaa.cw→smaa.cf` 分步及 `hitandrun` 处理线性权重约束；D11 核对 v0.3-4 GPL-3。
+- **VI（HKSJ）**：V17 核对 BMC 14:25：模拟 2–20 研究，5% 水平 HKSJ 错误率最多翻倍、DL 可 >30%；689 个 Cochrane 元分析 DL 显著 315 个其中 79（25.1%）HKSJ 下不显著、反向 14；≤5 研究且样本比 >5 时差异更大（连续 13/22=59.1%），并给出 DL→HKSJ 换算建议；V10 核对 mKH `q*=max(1,q)`、少研究精度差异大时推荐 mKH；V14 核对 9 种 τ² 估计、REML 最优、HKSJ 覆盖 94–96% 但对罕见事件 OR 可低至 85%；V22 核对 Jackson 2017 保留意见（H* 难解释、q<1 时 HKSJ CI 反更短、建议并报常规随机效应、不抛弃常规法）；V15 核对两研究+异质性时 HKSJ/mKH CI 极宽、贝叶斯折中；V4/V5/V6 核对 `metafor` 推荐 `test="knha"`、`test="adhoc"` 限制调整后 SE 不小于未调整、`rma()` 元回归 `k−p` df、JSS 模拟 DL .09 vs knha .06。
+
+## 本轮独点（每模块 1 个，共 3 个）
+
+### r1643A（TI）sensemakr 稳健性值 RV：未观测混杂需同时解释处理与结局多大残差方差才能推翻结论
+- 一手来源：T1 https://escholarship.org/content/qt0pg6471b/qt0pg6471b_noSplash_0809a8000017215cf16cf67fb4d738e7.pdf?t=rhi25k ；T4 https://cran.r-project.org/web/packages/sensemakr/vignettes/sensemakr.html ；T7 https://raw.githubusercontent.com/carloscinelli/sensemakr/master/README.md ；T10 https://cran.r-project.org/web/packages/sensemakr/sensemakr.pdf ；T6 https://github.com/carloscinelli/sensemakr
+- 可用判据：仅用于 OLS 观察性回归的因果表述→报处理偏 R²、RV(q=1)、RV(q=1,α=.05)，或直接 `sensemakr()`/`ovb_minimal_reporting()`→选有领域理由的强基准协变量做 1×/2×/3× kd/ky 边界→极端场景（混杂解释 100% 结局残差时只需处理偏 R² 即可归零）→声明单线性精确/多混杂保守/非线性模型尚未覆盖；反模式=把 RV 当“已排除混杂”、用弱协变量当基准刷稳健、把 OLS RV 与 E-value 风险比口径混用或套 RCT/IV。
+- 提升层：工具 / 工作流 / 可复用 Skill（未观测混杂敏感度报告单）。
+- 触发词：sensemakr、robustness value、RV、RVq、RVα、omitted variable bias、OVB、partial R2、partial R²、Cinelli–Hazlett、benchmark covariates、ovb_minimal_reporting、遗漏变量偏误、未观测混杂、敏感性分析、稳健性值。
+- 写法：reference 56 行；SKILL 版本 2.26.0→**2.27.0**（496 行）；压缩 r1637A、r1639A 为单行路由（全文 `references/r1637A_Lord悖论变化分数与ANCOVA.md`、`references/r1639A_ACH竞争假设分析.md` 均已验证存在）；KB 追加 1 条路由。
+
+### r1643B（DI）SMAA 随机多准则可接受性分析：权重/指标不确定下的排名可接受度与置信因子
+- 一手来源：D1 https://fenix.tecnico.ulisboa.pt/downloadFile/563568428722236/Artigo%20Inv%205_2005.pdf ；D4 https://cran.r-project.org/web/packages/smaa/smaa.pdf ；D11 https://cran.r-project.org/web/packages/smaa/index.html ；D8 https://github.com/gertvv/rsmaa ；D6 https://github.com/alfonsomateoscaballero/DR-SMAA
+- 可用判据：多方案多准则且权重只能给序关系/区间/部分约束或指标有分布→先固定尺度与效用函数→算/读 `b_i^r`、中心权重 `w_i^c`、置信因子 `p_i^c`（低则先补指标精度）→按 `K≥1.96²/(4A²)`（A=.01→9,604；中心权重再除 a_i）采样，约束权重用 `hitandrun`→报 rank acceptability 表/中心权重/置信因子/尺度敏感性；反模式=把 `a_i` 当胜率、忽略缩放随方案集变化、用默认 metaweights 压成一个分数、少量迭代报 ±.01 级结论。
+- 提升层：工作流 / 可复用 Skill（权重不确定下的多准则可接受度评估单）。
+- 触发词：SMAA、SMAA-2、SMAA-3、stochastic multicriteria acceptability analysis、随机多准则可接受性分析、rank acceptability index、central weight vector、confidence factor、holistic acceptability、metaweights、feasible weight space、incomplete weight information、hit-and-run 采样。
+- 写法：reference 47 行；SKILL 版本 1.57.0→**1.58.0**（355 行）；KB 追加 1 条路由。
+
+### r1643C（VI）HKSJ（Hartung–Knapp–Sidik–Jonkman）随机效应元分析：少研究改用 t 分布与异质性残差方差校正
+- 一手来源：V17 https://pmc.ncbi.nlm.nih.gov/articles/PMC4015721/ ；V10 https://arxiv.org/pdf/1508.01227 ；V14 https://eprints.whiterose.ac.uk/134365/1/Langan_et_al_2018_Research_Synthesis_Methods.pdf ；V22 https://pmc.ncbi.nlm.nih.gov/articles/PMC5628734/ ；V15 https://pmc.ncbi.nlm.nih.gov/articles/PMC5516158/ ；V4 https://wviechtb.github.io/metafor/reference/misc-recs.html
+- 可用判据：审随机效应元分析→核 k/τ²估计器/是否报 HKSJ→用 `metafor::rma(yi, vi, method="REML", test="knha")` 复算（元回归自由度 k−p；`test="adhoc"` 限制调整 SE 不小于未调整）→`q<1` 时并报 `test="adhoc"` 或 mKH `q*=max(1,q)`→同时报合并效应、HKSJ CI、t/F、k、τ²/I²、估计器/变体及结论是否翻转；反模式=DL/z 默认直接宣称显著、事后换方法、固定效应套 HKSJ、k=2 或罕见事件硬下结论。
+- 提升层：工具 / 工作流 / 可复用 Skill（元分析统计审查与复算单）。
+- 触发词：HKSJ、Hartung-Knapp、Hartung-Knapp-Sidik-Jonkman、Sidik-Jonkman、Knapp-Hartung、modified Knapp-Hartung、mKH、knha、hksj、test="adhoc"、metafor、meta、DerSimonian-Laird、DL、REML、random-effects meta-analysis、随机效应元分析、小样本元分析、异质性方差、τ² 不确定性。
+- 写法：reference 53 行；SKILL 版本 1.88.0→**1.89.0**（497 行）；压缩 r1637B、r1639B 为单行路由（全文 `references/r1637B_zcurve期望发现率与可重复率.md`、`references/r1639B_TorturedPhrases问题论文指纹.md` 均已验证存在）；KB 追加 1 条路由。
+
+## 落盘清单
+
+- 新增：`meta/ti-critical-reasoning/references/r1643A_sensemakr稳健性值RV.md`；`meta/di-decision-tradeoff/references/r1643B_SMAA随机多准则可接受性分析.md`；`engineering/vi-fact-verification/references/r1643C_HKSJ随机效应元分析.md`。
+- 改动：TI `SKILL.md` 2.27.0/496 行、DI `SKILL.md` 1.58.0/355 行、VI `SKILL.md` 1.89.0/497 行（均正文 ≤500 行）；三 `references/knowledge-base.md` 各追加 1 条路由；`module-memory/TI|DI|VI/MEMORY.md` 各追加 3 条独点行。
+- 三张根表（脚本 `--fix` 同步）：`module-memory/00_技能分类总表.md`、`00_总目录_所有AI入口.md`、`00_做前预读_共学三方纪律.md`。
+- 留痕：本文件 `memory/co-learn/doubao/2026-12-27/2026-12-27_学习轮r1643_三轮实拉_TI_DI_VI_sensemakr稳健性值RV与SMAA与HKSJ.md`。
+- 写前双键全部 0 命中；写入后新文件自然含新关键词，判重依据为写前扫描记录（`r1643_sources/dedup_before.txt`）。
+
+## 收尾机检
+
+- `python3 _tools/skill_gap_audit.py`：126 个 SKILL.md，硬缺口 **0** · 软告警 **0**，通过（frontmatter / name / description / 本地引用 / 重复标题 / KB 同步）。
+- `python3 _tools/module_classify.py --check`：十三模块分类一致（13 模块主标签 **126** / 全库 **126**），通过；已先 `--fix` 重生成 `module-memory/00_技能分类总表.md`。
+- `python3 _tools/verify_skill_index.py`：磁盘 126 技能；§3/§4/附录C 集合/版本/互账均 0 差异；8 类归档、description 非空、旧路径扫描全部通过；已先 `--fix` 同步 `00_总目录_所有AI入口.md`、`00_做前预读_共学三方纪律.md`。
+- 附加：提交前跑 `two_layer_audit.py --staged` 与 `git diff --cached --check`；本轮只精确暂存本轮文件，commit 后生成 `r1643.patch`。
diff --git a/meta/di-decision-tradeoff/SKILL.md b/meta/di-decision-tradeoff/SKILL.md
index e8ba749..b673f29 100644
--- a/meta/di-decision-tradeoff/SKILL.md
+++ b/meta/di-decision-tradeoff/SKILL.md
@@ -3,7 +3,7 @@ name: di-decision-tradeoff
 description: 面向 ≥2 个可行方案做结构化权衡：加权矩阵、等值互换（Even Swaps）、Pros&Cons、Pre-Mortem、机会成本、ICE/RICE 与最优停止/37% 法则。适用：帮我选、对比方案、排优先级（不替用户拍需授权的重大决定）。不适用：单论断因果/真伪分析（转 ti-critical-reasoning）或概率预测（转 pdi-forecasting）。
 module: DI
 modules: DI,TI
-version: 1.57.0
+version: 1.58.0
 ---
 
 # DI · 决策权衡分析（Decision Intelligence）
@@ -347,3 +347,9 @@ version: 1.57.0
 - 独点2：离散选择广义多项 logit＝P(i|x)∝exp((U(i,x)+α(i))/λ)，α(i) 由先验与动作标签决定（≠只看当期效用的标准 logit）；重复选项会被合并，且信念一阶随机占优改善下单调性不总成立（Matějka & McKay 2015）。
 - 独点3：判据＝先判是否重复/多信息渠道，再写清状态 x、动作 y、收益 U、先验 g、成本 λ（或容量 κ）→用比较静态看 λ/收益/先验如何改变关注→报告模拟/校准而非宣称测出真实认知极限；as-if 模型对新的快速一次性决策（A2 易违背）解释力弱；触发词：rational inattention、理性疏忽、有限注意力、注意力预算、Shannon mutual information、Blackwell experiment、generalized logit、广义多项 logit、sticky information、DRIPs。
 - 来源标注（2026-12-27）：https://home.cerge-ei.cz/matejka/RIsurvey.pdf；http://home.cerge-ei.cz/matejka/logit_fm_am.pdf；https://arxiv.org/pdf/1802.09869v1；https://www.aeaweb.org/articles?id=10.1257/jel.20211524；https://martinonline.org/daniel/apphd_files/Econ_278H_Lecture_03_RI_General_Costs.pdf；https://github.com/afrouzi/DRIPs.jl；https://github.com/choongryulyang/DRIPs.m ｜ 判重双键全库 `rational inattention`/`理性疏忽` 0 命中；GitHub `rational inattention` 26 仓；豆包自留地 0 落地
+
+## r1643B · SMAA 随机多准则可接受性分析：权重/指标不确定下的排名可接受度与置信因子（DI · 2026-12-27 实拉，10 站实拉含 GitHub 4；全文 `references/r1643B_SMAA随机多准则可接受性分析.md`）
+- 独点1：SMAA/SMAA-2 把准则不确定分布 fχ 与可行权重空间 W（无偏好取均匀分布）积分成可接受度 a_i（最优权重占比）、排名可接受度 b_i^r（排第 r 的比例，b_i^1=a_i）、k-best 累计与中心权重 w_i^c=支持 i 的权重重心；权重是尺度因子/权衡比而非“重要性百分比”。
+- 独点2：置信因子 p_i^c=P_ξ(u(ξ_i,w_i^c)≥u(ξ_k,w_i^c))；低 p_i^c 说明指标精度不足不能选，应先补测量。Monte Carlo 误差：95% 置信 ±A 需 K=1.96²/(4A²)（A=.01→9,604 次），中心权重需再除 a_i；精度只随迭代数不随维数增长；holistic 排名加权需 metaweights，综述批评其人为、只限初筛。
+- 独点3：判据＝多方案多准则且权重部分/未知或指标有分布→先固定尺度与效用函数→查 p_i^c 低者先补数据→按 K 公式采样（R 包 smaa，约束权重配 hitandrun）→并报 b_i^r 表/中心权重/置信因子/敏感性；反模式＝把 a_i 当胜率、忽略缩放随方案集变化、用默认 metaweights 压成一个分数；触发词：SMAA、SMAA-2、stochastic multicriteria acceptability analysis、随机多准则可接受性分析、rank acceptability index、central weight vector、confidence factor、holistic acceptability、metaweights、feasible weight space。
+- 来源标注（2026-12-27）：https://fenix.tecnico.ulisboa.pt/downloadFile/563568428722236/Artigo%20Inv%205_2005.pdf；https://cran.r-project.org/web/packages/smaa/smaa.pdf；https://cran.r-project.org/web/packages/smaa/index.html；https://github.com/gertvv/rsmaa；https://github.com/alfonsomateoscaballero/DR-SMAA ｜ 判重双键全库 `SMAA`/`stochastic multicriteria acceptability analysis` 0 命中；GitHub `SMAA multicriteria` 2 仓/`stochastic multicriteria acceptability analysis` 1 仓；豆包自留地 0 落地
diff --git a/meta/di-decision-tradeoff/references/knowledge-base.md b/meta/di-decision-tradeoff/references/knowledge-base.md
index 88e240e..d3c3af0 100644
--- a/meta/di-decision-tradeoff/references/knowledge-base.md
+++ b/meta/di-decision-tradeoff/references/knowledge-base.md
@@ -27,3 +27,5 @@
 ## r1638A · Dynamic Adaptive Policy Pathways（DAPP）（正文见 `references/r1638A_DAPP动态适应政策路径.md`；零丢失，保留路由不掉链）
 
 ## r1641B · 理性疏忽 Rational Inattention：注意力是稀缺资源，信息结构本身也是选择（正文见 `references/r1641B_理性疏忽RationalInattention.md`；零丢失，保留路由不掉链）
+
+## r1643B · SMAA 随机多准则可接受性分析：权重/指标不确定下的排名可接受度与置信因子（正文见 `references/r1643B_SMAA随机多准则可接受性分析.md`；零丢失，保留路由不掉链）
diff --git "a/meta/di-decision-tradeoff/references/r1643B_SMAA\351\232\217\346\234\272\345\244\232\345\207\206\345\210\231\345\217\257\346\216\245\345\217\227\346\200\247\345\210\206\346\236\220.md" "b/meta/di-decision-tradeoff/references/r1643B_SMAA\351\232\217\346\234\272\345\244\232\345\207\206\345\210\231\345\217\257\346\216\245\345\217\227\346\200\247\345\210\206\346\236\220.md"
new file mode 100644
index 0000000..03c738a
--- /dev/null
+++ "b/meta/di-decision-tradeoff/references/r1643B_SMAA\351\232\217\346\234\272\345\244\232\345\207\206\345\210\231\345\217\257\346\216\245\345\217\227\346\200\247\345\210\206\346\236\220.md"
@@ -0,0 +1,47 @@
+# r1643B · SMAA 随机多准则可接受性分析：给不完整权重/不确定指标下的方案排可接受度，而不是强行算唯一权重（DI · 2026-12-27 实拉）
+
+> 定位：SMAA（Stochastic Multi-criteria Acceptability Analysis）处理**准则测量不确定 + 权重未知/部分已知**的多准则决策：不逼决策者给唯一权重，而是对可行权重空间与指标分布做积分，算“哪个方案在多大比例的可能世界里最好/排第几、典型支持者偏什么权重、指标精度够不够区分”。
+> 相邻分工：本技能 §r1634A BWM、AHP 类方法要求明确/成对偏好输入后算权重；§r1638A DAPP 管深不确定下的时序路径；SMAA 专管**静态多方案在权重/指标双重不确定下的可接受度画像**（SMAA-2/SMAA-3 与扩展），不替代价值推导，也不替决策者拍板。
+
+## 一、模型与核心指标（Tervonen & Figueira 综述，D1）
+
+- **设定**：n 个方案、m 个准则；准则测量 `ξ_ij` 可为不确定分布（密度 `fχ(ξ)`），权重 `w` 落在可行权重空间 `W={w_j≥0, Σw_j=1}`（可加序关系/区间等部分偏好约束；完全无偏好时取 `W` 上均匀分布 `f_W(w)=1/vol(W)`，D1 §3.1）。方案 i 的加性效用 `u(ξ_i,w)=Σ_j w_j u_ij(ξ_ij)`，`u_ij` 须先标准化（partial value function）。
+- **可接受度指数 `a_i`**（原版 SMAA）：`a_i=∫∫_{W_i(ξ)} fχ(ξ) fW(w) dw dξ`，其中 `W_i(ξ)={w∈W: u(ξ_i,w)≥u(ξ_k,w) ∀k}`；即方案 i 在参数空间中“成为最优”的比例。`a_i=0` 表示在假设偏好模型下永不被视为最优（随机非有效）；`a_i` 越大越强。
+- **排名可接受度 `b_i^r`（SMAA-2）**：`b_i^r=P(rank(i,ξ,w)=r)`，即方案 i 在随机参数下排第 r 的比例；`0≤b_i^r≤1`，`b_i^1=a_i`，且对每个 r 有 `Σ_i b_i^r=1`。`k`-best 可接受度 `a_i^k=Σ_{r=1}^k b_i^r` 用于大方案集分阶段淘汰弱方案（D1 §3.2.1–3.2.2）。
+- **中心权重向量 `w_i^c`**：`w_i^c=∫∫_{W_i(ξ)} fχ(ξ) f_W(w) w dw dξ / a_i`，即支持方案 i 的“典型决策者”权重（favorable weight space 的期望重心）。用途是**逆向决策支持**：先给方案，反过来看什么偏好会导向它，帮助发现隐藏假设（D1 §3.1.2）。
+- **置信因子 `p_i^c`**：`p_i^c=P_{ξ}[u(ξ_i,w_i^c)≥u(ξ_k,w_i^c) ∀k]`；即固定 i 的中心权重时，指标测量不确定性下 i 仍最优的概率。低 `p_i^c` 表示准则数据精度不足以区分方案，不能选；若它看起来有吸引力，应收紧指标测量误差后再做（D1 §3.1.3）。
+- **整体可接受度 `a_i^h`**：把 `b_i^r` 用非负、归一、随 rank 非增的 metaweights `α_r` 加权 `a_i^h=Σ_r α_r b_i^r`。综述明确批评 metaweights 是“第二阶”人为假设、无认知决策依据；仅限无分析师/自动决策或大方案集初筛，且需警惕额外假设（D1 §3.2.3、§7–8）。
+
+## 二、计算精度与边界
+
+- **Monte Carlo 积分**：`a_i,b_i^r,w_i^c,p_i^c` 都由抽样估计。95% 置信、误差限 ±A 所需 rank acceptability 迭代数 `K=1.96²/(4A²)`；A=0.01 时需 **9,604** 次；中心权重还需 `K=1.96²/(a_i 4A²)`（a_i 越小需越多）。**精度只取决于迭代数，不取决于问题维数**（D1 §5.2 eq.48–49）。
+- **复杂度**：计算量随 K、方案数、准则数增长；权重上界/部分偏好约束会显著改变采样难度；SMAA 家族有多次实现/扩展（SMAA-2/SMAA-3/SMAA-P/Ref-SMAA/SMAA-TRI），见综述决策树（D1 §5.3、§7）。
+- **尺度不是无关紧要**：SMAA-2 的效用/尺度选择影响 `a_i`；准则缩放若随方案集变化，新增一个方案就可能改变最小/最大值进而大幅改变可接受度。权重是**尺度因子/权衡比例**，不是“重要性百分比”；若效用函数形状难定义、只有序数或阈值不确定性，考虑 SMAA-3/SMAA-O/SMAA-TRI（D1 §3.1.1、§7）。
+- **不能代替最终决定**：SMAA 给的是“在给定模型与不确定性分布下哪些方案可接受/在哪个排名区间”，不是客观唯一答案；`a_i` 接近的方案应保留，低 `b_i^r` 的弱方案可淘汰；不要用未经论证的 metaweights 强行压成一个“最优”。（D1 §3.2.3、§7）
+
+## 三、可用判据（多准则选型/评审时）
+
+1. **先判是否适合**：≥2 方案、≥2 准则、准则值有测量误差/区间/分布或权重只能给序关系/部分信息，且目标是筛选/排序 → SMAA-2；若能给唯一权重且指标精确，直接用加权数组或 BWM/等值互换更省。
+2. **写清模型**：列出方案、准则、标准化方式（`smaa.pvf`/领域效用函数）、指标分布来源、可行权重空间约束、目标（选优 vs 淘汰）；缺指标分布就做确定性敏感性分析，不要伪造分布。
+3. **抽样规模达门槛**：先设误差目标 A，按 `K=1.96²/(4A²)`（A=.01→≥9,604）与 `K=1.96²/(a_i 4A²)` 取大者；R 包 `smaa(meas, pref)` 或分步 `smaa.values`→`smaa.ranks`→`smaa.ra`→`smaa.cw`→`smaa.cf`；线性权重约束优先用 `hitandrun` 采样（D4；D11）。
+4. **报四件而不是一个总分**：rank acceptability 表/图（看 `b_i^1` 到 `b_i^3` 的稳定度）、中心权重 `w_i^c`（看支持该方案的权衡是否违反领域直觉）、置信因子 `p_i^c`（低则先补指标精度）、必要时的 k-best 淘汰；整体可接受度只在明确 metaweights 理由时附报。
+5. **做假设敏感性**：切换分布/约束（无偏好 vs 有区间偏好）、改变尺度/效用形状、去掉弱方案，看 `a_i,b_i^r` 是否翻转；若结论对尺度或分布极敏感，只报“不可区分”而非强排。
+6. **反模式**：把 `w_i^c` 当真实权重；把 `a_i=.4` 说成 40% 概率真赢；忽略缩放/新方案对可接受度的影响；用 holistic acceptability 暗地加 metaweights；用少量迭代（如 1,000）就报 ±.01 级结论；用 SMAA 掩盖完全缺失的准则值。
+
+## 四、来源（2026-12-27 实拉均 HTTP 200；失败站未采信）
+
+- D1 Tervonen, T. & Figueira, J. R. *A survey on stochastic multicriteria acceptability analysis methods*（作者稿 PDF，2006-01-31，277,616B；期刊版 J Multi-Criteria Decis Anal 15(1-2):1–14）：https://fenix.tecnico.ulisboa.pt/downloadFile/563568428722236/Artigo%20Inv%205_2005.pdf
+- D4 `smaa` R 包手册 PDF（163,381B，函数 `smaa`/`smaa.ra`/`smaa.cw`/`smaa.cf` 与 `hitandrun` 配合）：https://cran.r-project.org/web/packages/smaa/smaa.pdf
+- D11 CRAN `smaa` 包页（v0.3-4，GPL-3，5,314B）：https://cran.r-project.org/web/packages/smaa/index.html
+- D8 GitHub `gertvv/rsmaa`（11★，R 实现仓库，198,765B）：https://github.com/gertvv/rsmaa
+- D9 `gertvv/rsmaa` README（419B，说明 CRAN 包与 itest 目录）：https://raw.githubusercontent.com/gertvv/rsmaa/master/README.md
+- D6 GitHub `alfonsomateoscaballero/DR-SMAA`（0★；distributionally robust SMAA 复现材料，248,446B，外部同类参照非理论依据）：https://github.com/alfonsomateoscaballero/DR-SMAA
+- G2/G3/G11 GitHub API 检索：`SMAA multicriteria` 2 仓、`stochastic multicriteria acceptability analysis` 1 仓、`stochastic multi-criteria acceptability` 1 仓（均指向 `DR-SMAA`/`cran/smaa` 等）
+- G7 GitHub API 检索 `smaa` 964 仓（头部多为 GPU 抗锯齿同名项目，与多准则 SMAA 无关，不能计入同类）
+- 失败/非正文：D2 Wiley 403、D3 202 且 0B、D5 403、D7 ScienceDirect 403、G8 403；未采信。
+
+## 五、判重与落地
+
+- 写前全库（7,984 个文本文件，排除 `.git`；另核近 3 日豆包/WB 124 份留痕）双键 `SMAA`＝0、`stochastic multicriteria acceptability analysis`＝0；旁查 `rank acceptability index`＝0、`central weight vector`＝0、`SMAA-2`＝0、`随机多准则可接受性分析`＝0。
+- 外部 GitHub：`SMAA multicriteria` 2 仓、`stochastic multicriteria acceptability analysis` 1 仓（均为小/0★），`smaa` 964 仓但绝大多数是图形抗锯齿同名噪音；本地仓 0 专节。
+- **提升层**：工作流 / 可复用 Skill（权重不确定下的多准则可接受度评估单）。**触发词**：SMAA、SMAA-2、SMAA-3、stochastic multicriteria acceptability analysis、随机多准则可接受性分析、rank acceptability index、central weight vector、confidence factor、holistic acceptability、metaweights、feasible weight space、incomplete weight information、hit-and-run 采样。
\ No newline at end of file
diff --git a/meta/ti-critical-reasoning/SKILL.md b/meta/ti-critical-reasoning/SKILL.md
index 107ad27..65f4eba 100644
--- a/meta/ti-critical-reasoning/SKILL.md
+++ b/meta/ti-critical-reasoning/SKILL.md
@@ -1,7 +1,7 @@
 ---
 name: ti-critical-reasoning
 description: 执行因果推理与批判性思考：Pearl 阶梯与 do-calculus、DAG/后门前门、因果发现、DiD/RDD/IV/中介、贝叶斯因子与证伪偏差检查。适用：辨别相关与因果、评估真实贡献、反事实推演或审论证强度。不适用：多方案权衡选型（转 di-decision-tradeoff）。
-version: 2.26.0
+version: 2.27.0
 module: TI
 modules: TI,EI
 ---
@@ -480,20 +480,17 @@ Barrios 三条 takeaway 逐字：①「The bias is arithmetic」——TWFE 是
 ## r1633A · James–Stein 悖论：p≥3 时样本均值可被联合收缩一致支配（正文见 `references/r1633A_JamesStein悖论.md`；零丢失，保留路由不掉链）
 ## r1635A · 表2谬误 Table 2 Fallacy：同一多变量模型的协变量系数不是同一型因果效应（正文见 `references/r1635A_表2谬误Table2Fallacy.md`；零丢失，保留路由不掉链）
 
-## r1637A · Lord 悖论：同一份前后测数据，变化分数与 ANCOVA 可给出相反结论（TI · 2026-12-27 实拉，5 独立域一手；全文 `references/r1637A_Lord悖论变化分数与ANCOVA.md`）
-- 独点1：Lord 1967 原例：两位统计员用同一份体重前后测数据——统计员1比较初末均值称无差异；统计员2做 ANCOVA（随访体重~暴露+基线）称截距差显著；Tennant 2026 所示变化分数 `E[ΔY|X]` 与随访条件基线 `E[Y1|X,Y0]` 对应不同 estimand，观察数据偏倚可反号
-- 独点2：Pearl 2016 因果重释：基线若在暴露前且影响两者＝混杂（餐厅选择例，应调整基线）；若暴露影响基线（Lord 原例性别→初始体重），基线是中介一部分，ANCOVA 给控制直接效应而非总效应；Tennant 等：观察数据里 X 影响 Y0 时两法都不能可靠估外生变化因果效应，变化分数宜留给可信自然实验
-- 独点3：判据=先写 estimand→画时间序/DAG（基线混杂 vs 中介 vs 事后变量）→核查随机化/平行趋势/测量误差/时变混杂→变化分数与基线校正双报告→报 N/基线差/模型/效应量与 CI；不按 p 值选模型、不把条件效应当总效应
-- 来源标注（2026-12-27）：https://ftp.cs.ucla.edu/pub/stat_ser/r436.pdf；https://arxiv.org/pdf/2302.01822v2；https://cosx.org/2013/09/causality7-lord-paradox；https://solomonkurz.netlify.app/blog/2023-06-19-causal-inference-with-change-scores/；https://hausetutorials.netlify.app/posts/2020-04-11-causal-inference-and-lords-paradox-change-score-or-covariate/ ｜ 判重双键全库 `Lord's paradox`/`变化分数` 0 命中；GitHub 同类 `pwgtennant/lords-paradox`、`m-clark/lords-paradox`；豆包自留地 0 落地
-
-## r1639A · ACH 竞争假设分析：假设×证据矩阵、诊断性证据与“反驳优先”（TI · 2026-12-27 实拉，3 独立域一手；全文 `references/r1639A_ACH竞争假设分析.md`）
-- 独点1：Heuer 1999 八步——列互斥假设→假设×证据矩阵记 C/I/N→删无诊断性证据→先看最少反证而非最多支持→写缺失证据/欺骗可能→设未来观察；对所有假设都一致者无诊断价值
-- 独点2：Mandel 2018 随机对照 50 名英国情报分析员：ACH 未提高准确率（方向偏对照 d=.45、p=.13），但校准+等权聚合把 MAE .23→.09（−61%，单校准 −35%）；边界=假设漏项/粗格并列/耗时
-- 独点3：判据=≥2 个互斥解释才用；矩阵含缺失证据与来源可靠性；按反证最少排序并保留弱假设；关键证据敏感性+未来触发；与校准/独立聚合合用；不得宣称 ACH 已被证实有效
-- 来源标注（2026-12-27）：https://www.govinfo.gov/content/pkg/GOVPUB-PREX3-PURL-gpo587/pdf/GOVPUB-PREX3-PURL-gpo587.pdf；http://all.net/journal/deception/ciabook2/www.cia.gov/csi/books/19104/art11.html；https://www.cambridge.org/core/journals/judgment-and-decision-making/article/boosting-intelligence-analysts-judgment-accuracy-what-works-what-fails/1530E9DAE8F42B2E8FC2B5FE374DB50F；https://github.com/Burton/Analysis-of-Competing-Hypotheses；https://github.com/danielneustadter/ach-workbench ｜ 判重双键全库 `analysis of competing hypotheses`/`竞争假设分析` 0 命中；GitHub 同类 22/280 仓；豆包自留地 0 落地
+## r1637A · Lord 悖论：同一份前后测数据，变化分数与 ANCOVA 可给出相反结论（正文见 `references/r1637A_Lord悖论变化分数与ANCOVA.md`；零丢失，保留路由不掉链）
+## r1639A · ACH 竞争假设分析：假设×证据矩阵、诊断性证据与“反驳优先”（正文见 `references/r1639A_ACH竞争假设分析.md`；零丢失，保留路由不掉链）
 
 ## r1641A · 检察官谬误 Prosecutor's Fallacy：把 P(E|H) 当成 P(H|E) 的条件概率倒置（TI · 2026-12-27 实拉，6 独立域一手；全文 `references/r1641A_检察官谬误ProsecutorsFallacy.md`）
 - 独点1：检察官谬误＝transposed conditional：混淆 Pr(E|Hd) 与 Pr(Hd|E)；Fenton–Neil 例：Pr(E|Hd)=1/100 且先验 Pr(Hd)=10/11 时，后验 Pr(Hd|E)=10/11≈91%，不是 1%；Doheny 的 1 in 40 million 随机匹配与 Jones 的 1 in 3 million 都是把证据概率说成被告无罪概率。
 - 独点2：三类概率错误要分开：检察官谬误（翻转条件）、基准率谬误（忽略先验）、辩护律师谬误（盯基准率忽略其他证据）；冷命中数据库 DNA 匹配的 LR 还要乘数据库搜索比 1/(1−φ)，不能直接用单个随机匹配概率；Sally Clark 的 1 in 73 million 错在把两次 SIDS 当独立相乘。
 - 独点3：判据=先拆 Pr(E|Hp)、Pr(E|Hd)、先验赔率、LR 四件→按 Posterior odds=Prior odds×LR 复算→查独立性/多重比较/数据库选择→专家只报 LR、不越权报后验（Cuellar 2025）→随机匹配率不等于实验室错误率或判决结论；触发词=prosecutor's fallacy、检察官谬误、transposed conditional、条件概率倒置、随机匹配概率、likelihood ratio、基准率谬误、defense attorney's fallacy。
 - 来源标注（2026-12-27）：https://pmc.ncbi.nlm.nih.gov/articles/PMC4581007/；https://gwern.net/doc/statistics/2006-duckworth.pdf；https://arxiv.org/pdf/2502.03217.pdf；https://arxiv.org/pdf/2106.05328v1.pdf；https://plato.stanford.edu/entries/legal-probabilism/；https://github.com/cboettig/prosecutors-fallacy ｜ 判重双键全库 `prosecutor's fallacy`/`检察官谬误` 0 命中；旁查 `transposed conditional`/`条件概率倒置` 0；GitHub 同类 3 仓；豆包自留地 0 落地
+
+## r1643A · sensemakr 稳健性值 RV：未观测混杂需同时解释处理与结局多大残差方差才能推翻结论（TI · 2026-12-27 实拉，9 站实拉含 GitHub 检索 2；全文 `references/r1643A_sensemakr稳健性值RV.md`）
+- 独点1：Cinelli–Hazlett 2020 偏 R² 参数化：|bias|=sqrt(R²_{Y~Z|D,X}·R²_{D~Z|X}/(1−R²_{D~Z|X}))·sd(Y⊥X,D)/sd(D⊥X)；单个线性混杂精确、多个/非线性混杂保守，无需设定处理选择函数形式或未观测混杂分布，但仍是 OLS 遗漏变量框架。
+- 独点2：robustness value RV_q=½(sqrt(f_q⁴+4f_q²)−f_q²)，f_q=q|f_{Y~D|X}|；RV_q 与 RV_{q,α} 应并列报告。Darfur 例估计 0.097（SE 0.023，t=4.18，df=783），处理偏 R²=2.2%、RV=13.9%、RVα=7.6%；female 基准（12%/1% 残差方差）1×/3× 调整后估计 0.075/0.030，3× CI 下界 −0.006。
+- 独点3：判据＝先判 OLS 观察性因果表述→报处理偏 R²、RV、RVα→选有领域理由的强基准协变量做 1×/2×/3× kd/ky 边界→极端场景（混杂解释 100% 结局残差时只需处理偏 R² 归零）→声明线性/非线性边界；反模式＝把 RV 当已排除混杂、用弱协变量刷稳健、拿 OVB-RV 套 E-value 风险比尺度或 RCT/IV；触发词：sensemakr、robustness value、RV、omitted variable bias、partial R²、Cinelli–Hazlett、benchmark covariates、ovb_minimal_reporting、遗漏变量偏误、未观测混杂敏感性分析。
+- 来源标注（2026-12-27）：https://escholarship.org/content/qt0pg6471b/qt0pg6471b_noSplash_0809a8000017215cf16cf67fb4d738e7.pdf?t=rhi25k；https://cran.r-project.org/web/packages/sensemakr/vignettes/sensemakr.html；https://raw.githubusercontent.com/carloscinelli/sensemakr/master/README.md；https://cran.r-project.org/web/packages/sensemakr/sensemakr.pdf；https://github.com/carloscinelli/sensemakr；https://github.com/nlapier2/PySensemakr ｜ 判重双键全库 `sensemakr`/`robustness value` 0 命中；GitHub 同类 `sensemakr` 15 仓/`omitted variable bias sensitivity` 11 仓；豆包自留地 0 落地
diff --git a/meta/ti-critical-reasoning/references/knowledge-base.md b/meta/ti-critical-reasoning/references/knowledge-base.md
index a32a53b..0baa620 100644
--- a/meta/ti-critical-reasoning/references/knowledge-base.md
+++ b/meta/ti-critical-reasoning/references/knowledge-base.md
@@ -156,3 +156,5 @@
 ## r1639A · ACH 竞争假设分析：假设×证据矩阵、诊断性证据与“反驳优先”（正文见 `references/r1639A_ACH竞争假设分析.md`；零丢失，保留路由不掉链）
 
 ## r1641A · 检察官谬误 Prosecutor's Fallacy：把 P(E|H) 当成 P(H|E) 的条件概率倒置（正文见 `references/r1641A_检察官谬误ProsecutorsFallacy.md`；零丢失，保留路由不掉链）
+
+## r1643A · sensemakr 稳健性值 RV：未观测混杂需同时解释处理与结局多大残差方差才能推翻结论（正文见 `references/r1643A_sensemakr稳健性值RV.md`；零丢失，保留路由不掉链）
diff --git "a/meta/ti-critical-reasoning/references/r1643A_sensemakr\347\250\263\345\201\245\346\200\247\345\200\274RV.md" "b/meta/ti-critical-reasoning/references/r1643A_sensemakr\347\250\263\345\201\245\346\200\247\345\200\274RV.md"
new file mode 100644
index 0000000..08eab13
--- /dev/null
+++ "b/meta/ti-critical-reasoning/references/r1643A_sensemakr\347\250\263\345\201\245\346\200\247\345\200\274RV.md"
@@ -0,0 +1,56 @@
+# r1643A · sensemakr 稳健性值 RV：未观测混杂需同时解释处理与结局多大残差方差才能推翻结论（TI · 2026-12-27 实拉）
+
+> 定位：Cinelli–Hazlett（2020）把传统遗漏变量偏误（OVB）改写为“偏 R² 参数化”：用未观测混杂与结局、处理的两个偏 R² 刻画偏误，并给出可例行报告的 robustness value（RV）、处理偏 R²、极端场景与基于观测协变量的正式基准边界（T1；T4；T7）。
+> 相邻分工：本技能 §r1637A 关系/因果重释、§r1635A 表2 谬误管估计量与系数解释；E-value 管风险比尺度的敏感度；本条专管 **OLS 观察性回归** 的未观测混杂敏感度量化、报告格式与边界。
+
+## 一、偏 R² 参数化与核心公式
+
+- **两个敏感度参数**（T1 §4）：`R²_{Y~Z|D,X}`＝未观测混杂 Z 在控制处理 D 与观测协变量 X 后解释结局残差方差的比例；`R²_{D~Z|X}`＝Z 在控制 X 后解释处理残差方差的比例。偏 R² 对 Z~D 与 D~Z 对称（`R²_{Z~D|X}=R²_{D~Z|X}`）。
+- **偏误公式（T1 eq.8）**：`|bias| = sqrt( R²_{Y~Z|D,X} · R²_{D~Z|X} / (1 − R²_{D~Z|X}) ) · sd(Y⊥X,D)/sd(D⊥X)`。直觉：Z 与结局的关联作用被封顶（偏 R²≤1），Z 与处理的关联通过 `1/(1−R²_{D~Z|X})` 可无限放大。
+- **无需另一套分布假设**：不需要设定处理选择机制的函数形式，也不需要设定未观测混杂的分布；作者指出对**单个线性未观测混杂精确**，对多个/可能非线性的未观测混杂以及观测协变量函数形式误设则给出**保守**结果（T1 §5.1、§6.1.1）。但整体仍是 OLS 线性回归的遗漏变量偏误框架，不能自动推广到非线性模型或任意因果识别设计（T1 §6.1.2 明言非线性模型留待未来）。
+- **与 p 值/t 值脱钩**：稳健性由处理对结局的偏 R²（等价于 `f_{Y~D|X}=|t|/sqrt(df)`）决定，是识别问题，不能靠增大样本量解决（T1 §4.2.1）。
+
+## 二、Robustness Value（RV）与最小报告
+
+- **定义（T1 §4.3.1）**：设混杂与处理、结局的关联强度相同，即 `R²_{Y~Z|X,D}=R²_{D~Z|X}=RV_q`，则使点估计相对减少 `100q%` 所需的共同强度为 `RV_q = ½( sqrt(f_q⁴+4f_q²) − f_q² )`，其中 `f_q=q|f_{Y~D|X}|`。`RV_q` 越接近 1 越稳健，越接近 0 越脆弱。
+- **考虑抽样不确定性（T1 eq.19–20）**：`f_{q,α}=q|f_{Y~D|X}| − |t_{α,df−1}|/sqrt(df−1)`；若 `f_{q,α}<0` 则 `RV_{q,α}=0`，否则代入同一二次式。`RV_{q,α}` 比 `RV_q` 更保守，常用于“置信区间是否跨 0”的判定。
+- **Darfur 例（T1 §5.1 表1；T7 包输出）**：处理 `directlyharmed` 对 `peacefactor` 的 OLS 估计 0.097（SE 0.023，t=4.18，df=783），处理偏 R²=2.2%，`RV(q=1)`=13.9%，`RV(q=1,α=.05)`=7.6%。解读：同时解释处理与结局各至少 13.9% 残差方差的混杂才能把点估计解释到 0；若只要“失去显著性”，共同强度 7.6% 即可。
+- **极端场景**：若混杂解释结局 100% 残差方差（`R²_{Y~Z|D,X}=1`），只需解释处理 2.2% 残差方差即可把估计打到 0（等于处理偏 R²；T1 §4.3.2、§5.3）。
+- **最小报告建议（T1 表1）**：回归表至少并报处理对结局的偏 R²、`RV(q=1)`、`RV(q=1,α=0.05)`，再附上有领域理由的基准边界；不能只报 t/p 或只报“稳健/不稳健”。
+- **观测协变量基准（T1 §4.4）**：把未观测混杂强度限制为某观测协变量 X_j 的 `k_D` 倍（对处理）与 `k_Y` 倍（对结局）；Darfur 例以 `female` 为基准（`R²_{Y~Z|D,X}=12%`、`R²_{D~Z|X}=1%`）。`sensemakr` 的 1×/2×/3× `female` 边界把调整后估计从 0.097 拉到 0.075/0.053/0.030，3× 时 95%CI 下界已到 −0.006（T7 README；T1 表1 注）。
+- **R/Python 实现**：R 用 `sensemakr(model, treatment="d", benchmark_covariates="female", kd=1:3)`；`summary()` 给偏 R²/RV/边界，`ovb_minimal_reporting()` 生成最小报告表；Python 有 `PySensemakr`（T4；T7；T8；T11）。
+
+## 三、边界、误区与反模式
+
+- **不是“证明无混杂”**：RV 只回答“多强的混杂足以推翻/动摇结论”，仍需领域知识判断这种强度的混杂是否可信；不能把 RV 写成交互式“已排除混杂”（T1 §6.1.3、§7）。
+- **非正式基准化有风险（T1 §6.2）**：直接把观测协变量统计量当混杂强度校准，即使在“你知道 Z 类似 X”的理想情形也会误导，因为观测协变量的关联本身可能受遗漏 Z 影响；必须用 §4.4 的正式偏 R² 边界，并论证所选基准协变量确属处理/结局的强预测因子。**弱协变量当基准会让边界显得好看**，是明确警告的道德风险（T1 §7）。
+- **与 Oster（2019）和 E-value 的区别**：T1 §6.3 批评 Oster 的“proportional selection on observables”不满足识别所需的最小准则；E-value 面向风险比尺度、对风险差是近似，而 RV 在 OLS 线性模型内是精确的偏 R² 尺度（T1 §6.1.2）。两者不可互换口径。
+- **模型边界**：非线性模型（logit/probit/生存模型等）的 RV 扩展作者列为未来工作；RCT/IV/DiD 等不同识别设计不应把本 OLS RV 当作主要敏感度工具；有交互/中介/时变处理时，先回到 §r1637A 明确 estimand。
+- **不宣称因果**：结果措辞应是“在 OLS + 无未观测混杂的假设下，若存在同时在处理与结局上解释 ≥X% 残差方差的混杂，结论会被推翻/失去显著性；基准协变量边界显示…”而非“混杂已被控制”。
+
+## 四、可用判据（读论文/做自己的观察性回归时）
+
+1. **先判适用**：观察性 OLS 回归且作者做因果表述 → 要求报处理偏 R²、RV 与 RVα；仅预测/描述性模型可免，但不得写成因果。
+2. **复算三件**：从回归表取估计、SE、df，核对 `f=|t|/sqrt(df)`、`RV_q=½(sqrt(f_q⁴+4f_q²)−f_q²)`、`RV_{q,α}`；或直接 `sensemakr()`/`ovb_minimal_reporting()` 复现（T4；T7；T10）。
+3. **报两档 RV**：点估计 RV 与显著性 RVα 都报；如果 RVα 远小于 RV（如 13.9%→7.6%），说明“失去显著性”比“归零”容易得多。
+4. **做基准必须交代理由**：选处理分配或结局的主要驱动协变量（先验领域理由），报告 `kd/ky` 乘数边界与调整后估计/CI；不得从一堆弱协变量里挑一个让结果好看。
+5. **极端场景 + 领域判断**：若 `R²_{Y~D|X}` 很小（如 2.2%）、或 RV 很小，结论应标“脆弱/高度依赖无混杂假设”；若 RV 大且 3× 基准仍跨不过 0，才可说“对该强度范围的混杂稳健”。
+6. **报告话术**：写“点估计 0.097（95%CI…）；处理偏 R²=2.2%，RV=13.9%，RVα=7.6%；1× female 边界调整后估计 0.075（CI 0.032–0.118），3× 边界 0.030（CI −0.006–0.067）”，并声明基准选择理由、线性假设与 OLS 边界。
+
+## 五、来源（2026-12-27 实拉均 HTTP 200；失败站未采信）
+
+- T1 Cinelli, C. & Hazlett, C. (2020). *Making sense of sensitivity: extending omitted variable bias.* JRSS-B 82(1):39–67（eScholarship 作者稿 PDF，715,420B）：https://escholarship.org/content/qt0pg6471b/qt0pg6471b_noSplash_0809a8000017215cf16cf67fb4d738e7.pdf?t=rhi25k
+- T4 `sensemakr` CRAN vignette（199,633B）：https://cran.r-project.org/web/packages/sensemakr/vignettes/sensemakr.html
+- T7 `carloscinelli/sensemakr` README（11,185B，含 Darfur 输出与 1×–3× 边界）：https://raw.githubusercontent.com/carloscinelli/sensemakr/master/README.md
+- T10 `sensemakr` CRAN 手册 PDF（181,616B）：https://cran.r-project.org/web/packages/sensemakr/sensemakr.pdf
+- T6 GitHub `carloscinelli/sensemakr`（100★，R 包源码/主页，302,985B）：https://github.com/carloscinelli/sensemakr
+- T8 GitHub `nlapier2/PySensemakr`（61★，MIT；Python 实现，279,445B）：https://github.com/nlapier2/PySensemakr
+- G1 GitHub API 检索 `sensemakr`（15 仓，62,922B）：https://api.github.com/search/repositories?q=sensemakr&per_page=10
+- G6 GitHub API 检索 `omitted variable bias sensitivity`（11 仓，67,481B）：https://api.github.com/search/repositories?q=omitted%20variable%20bias%20sensitivity&per_page=10
+- 失败/非正文：T2 OUP 403（5,388B）、T3 503（91B）、T5 403（5,433B）；未作核心依据。T9 为误抓 arXiv 无关文，弃用。
+
+## 六、判重与落地
+
+- 写前全库（7,984 个文本文件，排除 `.git`；另核近 3 日豆包/WB 124 份留痕）双键 `sensemakr`＝0、`robustness value`＝0；旁查 `omitted variable bias`＝0、`partial R²`＝0、`Cinelli`＝0、`ovb_minimal_reporting`＝0；`未观测混杂` 仅旧 SKILL 泛词 1 命中，非本方法专节。
+- 外部 GitHub：`sensemakr` 15 仓（`carloscinelli/sensemakr` 100★、`nlapier2/PySensemakr` 61★ MIT、`carloscinelli/dml.sensemakr` 20★、`resonance1/sensemakr-stata` 14★）；`omitted variable bias sensitivity` 11 仓；本地仓 0 命中。
+- **提升层**：工具 / 工作流 / 可复用 Skill（未观测混杂敏感度报告单）。**触发词**：sensemakr、robustness value、RV、RVq、RVα、omitted variable bias、OVB、partial R2、partial R²、Cinelli–Hazlett、benchmark covariates、ovb_minimal_reporting、遗漏变量偏误、未观测混杂、敏感性分析、稳健性值。
\ No newline at end of file
diff --git "a/module-memory/00_\346\212\200\350\203\275\345\210\206\347\261\273\346\200\273\350\241\250.md" "b/module-memory/00_\346\212\200\350\203\275\345\210\206\347\261\273\346\200\273\350\241\250.md"
index 518d8dd..33b745c 100644
--- "a/module-memory/00_\346\212\200\350\203\275\345\210\206\347\261\273\346\200\273\350\241\250.md"
+++ "b/module-memory/00_\346\212\200\350\203\275\345\210\206\347\261\273\346\200\273\350\241\250.md"
@@ -15,11 +15,11 @@
 - `engineering/wb-instruction-prior` · 1.15.9 · 标签 TI,EI,SI
 - `meta/shendeng-psychology` · 1.0.0 · 标签 TI,DI,EI
 - `meta/thinking-model-router` · 1.0.0 · 标签 TI,DI,RI,EI
-- `meta/ti-critical-reasoning` · 2.26.0 · 标签 TI,EI
+- `meta/ti-critical-reasoning` · 2.27.0 · 标签 TI,EI
 
 ### DI 决策｜多方案权衡（1 个主模块技能）
 
-- `meta/di-decision-tradeoff` · 1.57.0 · 标签 DI,TI
+- `meta/di-decision-tradeoff` · 1.58.0 · 标签 DI,TI
 
 ### EI 执行｜计划/约束/复用/验收（18 个主模块技能）
 
@@ -44,7 +44,7 @@
 
 ### VI 验证｜事实/正确性/完成度（10 个主模块技能）
 
-- `engineering/vi-fact-verification` · 1.88.0 · 标签 VI,EI
+- `engineering/vi-fact-verification` · 1.89.0 · 标签 VI,EI
 - `engineering/wb-agent-evaluation` · 1.287.11 · 标签 VI
 - `engineering/wb-artifact-verification` · 2.607.4 · 标签 VI
 - `engineering/wb-code-review` · 1.17.8 · 标签 VI,EI
diff --git a/module-memory/DI/MEMORY.md b/module-memory/DI/MEMORY.md
index a8652f8..4b5b2d8 100644
--- a/module-memory/DI/MEMORY.md
+++ b/module-memory/DI/MEMORY.md
@@ -208,3 +208,6 @@
 - ｜2026-12-27｜meta/di-decision-tradeoff v1.57.0（r1641B）｜RI 三假设=A1 可选任意 Blackwell 实验 f(y|x)、A2 主体最优选信息、A3 成本 C(f)=λI(y;x)（互信息，λ 为边际信息成本）；静态目标 max_f E[U(y,x)]−λI(y;x)，一阶条件给广义 logit p(y|x)=p(y)e^{U(y,x)/λ}/∫p(z)e^{U(z,x)/λ}dz；λ↑→反应更钝｜证据：Mackowiak–Matějka–Wiederholt RI Review PDF；落 references/r1641B_理性疏忽RationalInattention.md §一 → SKILL §r1641B
 - ｜2026-12-27｜meta/di-decision-tradeoff v1.57.0（r1641B）｜离散选择广义多项 logit=P(i|x)∝exp((U(i,x)+α(i))/λ)，α(i) 由先验与动作标签决定（≠只看当期效用的标准 logit）；重复选项会被合并；信念一阶随机占优改善下单调性不总成立（Matějka & McKay 2015）｜证据：AER 2015 作者版 PDF；落 references/r1641B_理性疏忽RationalInattention.md §二
 - ｜2026-12-27｜meta/di-decision-tradeoff v1.57.0（r1641B）｜判据=先判重复性/信息渠道→写清 x、y、U、先验 g、成本 λ（或 κ）→比较静态看 λ/收益/先验如何改变关注→报告模拟/校准不宣称测出认知极限；as-if 模型对新的快速一次性决策（A2 易违背）解释力弱；触发词=rational inattention、理性疏忽、有限注意力、注意力预算、Shannon mutual information、Blackwell experiment、generalized logit、sticky information、DRIPs｜证据：RI Review + Matějka & McKay 2015 + GitHub DRIPs.jl/DRIPs.m；落 references/r1641B_理性疏忽RationalInattention.md §三
+- ｜2026-12-27｜meta/di-decision-tradeoff v1.58.0（r1643B）｜SMAA/SMAA-2：对准则不确定分布 fχ 与可行权重空间 W（无偏好取均匀）积分；a_i=P(i最优)，b_i^r=P(i排第r)（b_i^1=a_i），k-best=Σ_{r≤k}b_i^r；中心权重 w_i^c=支持 i 的权重重心，权重是尺度因子/权衡比非重要性百分比｜证据：Tervonen & Figueira 综述 PDF + CRAN smaa 手册；落 references/r1643B_SMAA随机多准则可接受性分析.md §一 → SKILL §r1643B
+- ｜2026-12-27｜meta/di-decision-tradeoff v1.58.0（r1643B）｜置信因子 p_i^c=P_ξ(u(ξ_i,w_i^c)≥u(ξ_k,w_i^c))，低则指标精度不足先补数据；MC 误差 K≥1.96²/(4A²)（A=.01→9,604 次），中心权重需再除 a_i；精度只随迭代数不随维数；holistic 的 metaweights 被综述批评为人为、只限初筛｜证据：综述 §3.1/§5.2/§7 + smaa 手册；落 §二
+- ｜2026-12-27｜meta/di-decision-tradeoff v1.58.0（r1643B）｜判据=多方案多准则且权重部分/未知或指标有分布→固定尺度/效用函数→查 p_i^c→按 K 采样（R 包 smaa + hitandrun 处理线性约束）→并报 b_i^r/中心权重/置信因子/敏感性；反模式=把 a_i 当胜率、忽略缩放随方案集变化、默认 metaweights 压成一个分数；触发词=SMAA、SMAA-2、stochastic multicriteria acceptability analysis、rank acceptability index、central weight vector、confidence factor、feasible weight space｜证据：综述 + CRAN + GitHub rsmaa/DR-SMAA；落 §三–§五
diff --git a/module-memory/TI/MEMORY.md b/module-memory/TI/MEMORY.md
index 92140d1..a3ab973 100644
--- a/module-memory/TI/MEMORY.md
+++ b/module-memory/TI/MEMORY.md
@@ -168,3 +168,6 @@
 - ｜2026-12-27｜meta/ti-critical-reasoning v2.26.0（r1641A）｜检察官谬误＝transposed conditional：混淆 Pr(E|Hd) 与 Pr(Hd|E)；Fenton–Neil 例 Pr(E|Hd)=1/100、先验 Pr(Hd)=10/11 时后验 Pr(Hd|E)=10/11≈91% 而非 1%；Doheny 的 1 in 40 million 与 Jones 的 1 in 3 million 都是把证据概率说成被告无罪概率｜证据：PMC4581007 + arXiv 2106.05328v1 + Duckworth 2006；落 references/r1641A_检察官谬误ProsecutorsFallacy.md §一 → SKILL §r1641A
 - ｜2026-12-27｜meta/ti-critical-reasoning v2.26.0（r1641A）｜三类概率错误分开：检察官谬误（翻转条件）、基准率谬误（忽略先验）、辩护律师谬误（盯基准率忽略其他证据）；冷命中 DNA 匹配 LR 须乘数据库搜索比 1/(1−φ)；Sally Clark 的 1 in 73 million 错在把两次 SIDS 当独立相乘｜证据：SEP Legal Probabilism §1.2/§2.2.2；落 references/r1641A_检察官谬误ProsecutorsFallacy.md §二
 - ｜2026-12-27｜meta/ti-critical-reasoning v2.26.0（r1641A）｜判据：拆 Pr(E|Hp)/Pr(E|Hd)/先验赔率/LR 四件→按 Posterior odds=Prior odds×LR 复算→查独立性/多重比较/库搜索→专家只报 LR、不越权报后验（Cuellar 2025）→随机匹配率≠实验室错误率或判决；触发词=prosecutor's fallacy、检察官谬误、transposed conditional、条件概率倒置、随机匹配概率、likelihood ratio、基准率谬误、defense attorney's fallacy｜证据：T4/T6/T7/T8/T11 + GitHub cboettig/prosecutors-fallacy；落 references/r1641A_检察官谬误ProsecutorsFallacy.md §三
+- ｜2026-12-27｜meta/ti-critical-reasoning v2.27.0（r1643A）｜Cinelli–Hazlett 2020 把 OVB 改写为偏 R² 参数化：|bias|=sqrt(R²_{Y~Z|D,X}·R²_{D~Z|X}/(1−R²_{D~Z|X}))·sd(Y⊥X,D)/sd(D⊥X)；单个线性混杂精确、多个/非线性混杂保守，不要求设定处理选择机制或混杂分布（仍属 OLS 遗漏变量框架）｜证据：JRSS-B 82(1):39–67 eScholarship PDF；落 references/r1643A_sensemakr稳健性值RV.md §一 → SKILL §r1643A
+- ｜2026-12-27｜meta/ti-critical-reasoning v2.27.0（r1643A）｜RV_q=½(sqrt(f_q⁴+4f_q²)−f_q²)，f_q=q|f_{Y~D|X}|；Darfur 例估计 0.097（SE .023，t=4.18，df=783），处理偏 R²=2.2%、RV=13.9%、RVα=7.6%；female 基准（12%/1% 残差方差）1×/3× 调整后估计 0.075/0.030，3× CI 下界 −0.006；最小报告=处理偏 R²+RV+RVα+有理由的基准边界｜证据：论文表1 + CRAN vignette/README；落 §二
+- ｜2026-12-27｜meta/ti-critical-reasoning v2.27.0（r1643A）｜判据=仅用于 OLS 观察性因果表述；报处理偏 R²/RV/RVα；选强基准协变量做 1×/2×/3× kd/ky 边界；反模式=把 RV 当已排除混杂、用弱协变量刷稳健、把 RV 与 E-value 混口径或套 RCT/IV；触发词=sensemakr、robustness value、RV、omitted variable bias、partial R²、Cinelli–Hazlett、benchmark covariates、遗漏变量偏误｜证据：同上 + PySensemakr/GitHub 检索；落 §三–§五
diff --git a/module-memory/VI/MEMORY.md b/module-memory/VI/MEMORY.md
index cc8d109..381996c 100644
--- a/module-memory/VI/MEMORY.md
+++ b/module-memory/VI/MEMORY.md
@@ -309,3 +309,6 @@
 - ｜2026-12-27｜engineering/vi-fact-verification v1.88.0（r1641C）｜PET=WLS effect_i=μ_PET+αSE_i+e_i（权重 1/SE_i²）检验 H0:μ_PET=0；PEESE=WLS effect_i=μ_PEESE+α₂SE_i²+e_i 取截距；条件规则=PET 拒绝 H0→报 PEESE，不拒绝→报 PET；与只查漏斗不对称的 Egger 检验分工｜证据：Stanley & Doucouliagos 2014 PDF；落 references/r1641C_PET-PEESE精度效应校正.md §一 → SKILL §r1641C
 - ｜2026-12-27｜engineering/vi-fact-verification v1.88.0（r1641C）｜边界=k<10、真实效应异质性大、原始样本量相近且小则偏倚（van Aert 2019）；只有少数研究、全小样本、极高异质性时表现差（Stanley 2016，但常规元分析更差）；2025 相关性元分析显示典型条件下近乎消除选择偏倚且 Type I 守住名义水平，但条件切换抬高 RMSE；p-hacking 极端场景可严重负偏（博客预警）｜证据：PLOS ONE e0215052 + Stanley 2016 + RSM 2025 + Replicability-Index 2025；落 §二
 - ｜2026-12-27｜engineering/vi-fact-verification v1.88.0（r1641C）｜落地=效应方向统一并报每个 effect_i/SE_i→k 足够才做→PET/PEESE 两回归同权重复算→预先固定 α/单双尾（原文建议 10%，全小样本时单尾 α=.10）与方向规则→并报常规元分析/Egger/k/I²/τ²/敏感性→结论只写“在该元回归假设下”；触发词=PET-PEESE、precision-effect test、precision-effect estimate with standard error、发表偏倚、publication selection bias、漏斗图不对称、Egger、元回归｜证据：V1/V2/V3/V6/V7 + GitHub pubBias/Meta-analysis-code；落 §三
+- ｜2026-12-27｜engineering/vi-fact-verification v1.89.0（r1643C）｜HKSJ：随机效应权重 w_i=1/(s_i²+τ̂²)，点估计 μ̂=Σw_i y_i/Σw_i 不变；q=[1/(k−1)]Σw_i(y_i−μ̂)²，SE_HKSJ=sqrt(q/Σw_i)，CI=μ̂±t_{k−1,1−α/2}SE_HKSJ；mKH 用 q*=max(1,q)；metafor::rma(..., test="knha"/"hksj")，test="adhoc" 限制 SE 不小于未调整｜证据：Röver 2015 arXiv + IntHout 2014 PMC4015721 + metafor 文档；落 references/r1643C_HKSJ随机效应元分析.md §一 → SKILL §r1643C
+- ｜2026-12-27｜engineering/vi-fact-verification v1.89.0（r1643C）｜IntHout 2014：5% 水平 HKSJ 错误率最多翻倍、DL 可超 30%；689 个 Cochrane 元分析 DL 显著 315 个中 25.1% 在 HKSJ 下不显著（反向 14）；Röver 推荐 mKH；Langan 推荐 REML 且 HKSJ 覆盖 94–96%，罕见事件 OR 可低至 85%；Jackson 2017 警告 q<1 时 CI 反更窄、建议常规随机效应当敏感性；Friede 2017 两研究+异质性 CI 极宽不可判定｜证据：PMC4015721 + arXiv 1508.01227 + White Rose PDF + PMC5628734 + PMC5516158；落 §二
+- ｜2026-12-27｜engineering/vi-fact-verification v1.89.0（r1643C）｜判据=审随机效应元分析→核 k/τ²估计器/是否 test="knha"→metafor::rma(yi,vi,method="REML",test="knha") 复算→q<1 并报 test="adhoc" 或 mKH→报合并效应/HKSJ CI/t/F/k/τ²/I²/估计器/变体及结论是否翻转；反模式=DL/z 默认宣称显著、事后换方法、固定效应套 HKSJ、k=2/罕见事件硬下结论；触发词=HKSJ、Hartung-Knapp、Sidik-Jonkman、mKH、knha、metafor、DerSimonian-Laird、REML、随机效应元分析｜证据：V4/V5/V6/V17/V10/V14/V22/V15 + GitHub metafor/meta；落 §三–§五
-- 
2.34.1
```
