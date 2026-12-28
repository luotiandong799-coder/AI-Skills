# r1644 提交与留痕记录

- commit: f529242fe7f8141f2786080432ed6e37a972af1a
- branch: main
- subject: learn(r1644): Kingman/VUT队列近似·Howie八步与Etsy引导式复盘·meta-d′元认知效率 3独点
- push: 仅尝试 1 次失败（`fatal: could not read Username for 'https://github.com': No such device or address`；`push_exit=128`）；未重试、未强推；pure patch 在 ~/Doubao/chats/auto-learn/r1644.patch；待本机实例/WB 并入

## 改动文件清单
M	"00_\345\201\232\345\211\215\351\242\204\350\257\273_\345\205\261\345\255\246\344\270\211\346\226\271\347\272\252\345\276\213.md"
M	"00_\346\200\273\347\233\256\345\275\225_\346\211\200\346\234\211AI\345\205\245\345\217\243.md"
M	engineering/ei-reliability/SKILL.md
M	engineering/ei-reliability/references/knowledge-base.md
A	"engineering/ei-reliability/references/r1644A_KingmanVUT\351\230\237\345\210\227\350\277\221\344\274\274.md"
A	"memory/co-learn/doubao/2026-12-27/2026-12-27_\345\255\246\344\271\240\350\275\256r1644_\344\270\211\350\275\256\345\256\236\346\213\211_EI_RI_MI_KingmanVUT\344\270\216HowieEtsy\345\244\215\347\233\230\344\270\216meta-d\345\205\203\350\256\244\347\237\245\346\225\210\347\216\207.md"
M	meta/mi-memory/SKILL.md
M	meta/mi-memory/references/knowledge-base.md
A	"meta/mi-memory/references/r1644C_meta-d\345\205\203\350\256\244\347\237\245\346\225\210\347\216\207M-ratio.md"
M	meta/ri-retrospective/SKILL.md
M	meta/ri-retrospective/references/knowledge-base.md
A	"meta/ri-retrospective/references/r1644B_Howie\345\205\253\346\255\245\344\272\213\345\220\216\350\260\203\346\237\245\344\270\216Etsy\345\274\225\345\257\274\345\274\217\345\244\215\347\233\230.md"
M	"module-memory/00_\346\212\200\350\203\275\345\210\206\347\261\273\346\200\273\350\241\250.md"
M	module-memory/EI/MEMORY.md
M	module-memory/MI/MEMORY.md
M	module-memory/RI/MEMORY.md

## 留痕全文
# 2026-12-27 学习轮 r1644｜EI / RI / MI｜Kingman/VUT 队列近似 · Howie 八步与 Etsy 引导式复盘 · meta-d′ 元认知效率

- 轮号：r1644（最新留痕 r1643 ⇒ +1）；今日目录 `memory/co-learn/doubao/2026-12-27/`。
- 模块：固定顺序 TI→DI→EI→VI→RI→MI→KI→CI→OI→PI→SI→AI→PDI（KI 排除）；上轮 r1643 用 TI/DI/VI，本轮从顺序头扫未被上轮用到的下一组 3 个为 **EI / RI / MI**。
- 四件套预读：`00_做前预读_共学三方纪律.md`、`00_DeepLearningAI每日学习规则.md`、`memory/co-learn/doubao/00_做前预读_指针.md`、`memory/co-learn/doubao/00_换号继承_先读我.md` 已逐份读；格式参照 `2026-12-27_学习轮r1643_三轮实拉_TI_DI_VI_sensemakr稳健性值RV与SMAA与HKSJ.md`。
- 同步与并发：既有仓 `git pull --ff-only` 因本地/远端分叉失败（远端先新增 r1632 又 Revert）；未强推、未丢弃本地提交，采用 `git -c user.name=doubao -c user.email=doubao@local merge --no-ff origin/main` 生成 merge commit `88cf14f`（r1632 增删已回退，树零差异）；r1643 commit `c0cb9a1` 仍在历史。提交前复核 HEAD 防并发插入。
- GitHub 学习：本地仓同步搜同类（三主题 0 命中，外部同类见下）；外部 GitHub Search API + 仓库页/README 同步实拉，记录全部落在 `r1644_sources/gh_search*.tsv` 与 `fetch_web3.tsv`。

## 判重基线

- 写前 `r1644_sources/dedup_before.txt` / `dedup_head_final.txt`（HEAD `88cf14f`）：全库 7,988 个文本文件（排除 `.git`）+ 近 3 日（12-25/26/27）豆包与 workbuddy 留痕共 125 份（doubao 73/29/13；workbuddy 2026-12-26=10）扫描；三主题双键均 **0 命中**。
- EI：双键 `Kingman`＝0、`VUT equation`＝0；旁查 `Kingman's formula`＝0、`VUT 方程`＝0；既有 Little's Law 提及不涉及本公式。
- RI：双键 `Howie guide`＝0、`debriefing facilitation guide`＝0；旁查 `infinite hows`＝0、`calibration document`＝0；`blame-aware` 2 命中（旧 SKILL 一行 + 2026-12-06 r1122C 留痕 1 处）仅作旧路由/目的论引用，不作为新独点；中文键 `无限追问` 在 WB 技能库 1 命中，弃用为判重键。
- MI：双键 `metacognitive efficiency`＝0、`HMeta-d`＝0；旁查 `meta-d′`＝0、`meta-d'`＝0、`M-ratio`＝0、`元认知效率`＝0、`type-2 SDT`＝0；`meta-d` 无撇号 10 命中均为 meta-data/meta-discourse 等无关词（`meta_d` 5 命中为 meta_data/变量名）。
- 近期留痕（3 日共 125 份）与 GitHub 外检对照均无同题已落地条目；候选弃用：`metastable`（r809C）、`coordinated omission`（3 命中）、`5 Whys`（r831B）、`JOL/FOK`（r835C）、`reconsolidation`（r751A）。

## 信源实拉表（2026-12-27，原始响应存 `~/Doubao/chats/auto-learn/r1644_sources/`）

| ID | 模块 | URL | HTTP | 字节 | SHA1前12 | 结果 |
|---|---|---|---:|---:|---:|---|
| E1 | EI | https://www.informs-sim.org/wsc15papers/076.pdf | 200 | 857,357 | ade5ff45fa1a | 核心：Babin & Greenwood WSC 2015 全文（Kingman/VUT、M/M/1 精确、截断指数） |
| E2 | EI | https://cs.wmich.edu/alfuqaha/spring17/cs6570/lectures/QueueingPart2-rev5.pdf | 200 | 445,054 | a5e746db4318 | 核心：WMU CS6570 讲义（G/G/1、G/G/m 队列近似） |
| E3 | EI | https://mgkay.github.io/ise754f26/1-introduction/1-intr-3.html | 200 | 5,397,790 | a8765476fffa | 核心：ISE754 系统性能估计（变异/利用率/周期） |
| E4 | EI | https://projectproduction.org/technical-conference/beyond-variability-designing-and-controlling-capital-project-production-systems/ | 200 | 189,299 | 99abf265831f | 核心：PPI Beyond Variability（边界、有效过程时间、ρ>1） |
| E5 | EI | http://www.columbia.edu/~ww2040/interpolation_OR_1989.pdf | 200 | 834,219 | 9b03acf7d7b6 | 核心：Whitt 1989 GI/G/1 均值插值近似（背景） |
| E6 | EI | https://engineersuniverse.com/studios/industrial/queuing-theory-guide | 200 | 136,409 | b9112228132a | 核心：Queuing Theory Guide（VUT、M/M/1 数值表、利用墙） |
| R1 | RI | https://www.kitchensoap.com/2014/11/14/the-infinite-hows-or-the-dangers-of-the-five-whys/ | 200 | 104,779 | 3b7743f96324 | 核心：Allspaw《The Infinite Hows》（四步访谈、Why 批判） |
| R6 | RI | https://github.com/etsy/DebriefingFacilitationGuide | 200 | 204,478 | b1a210c8bace | 同类仓库：etsy/DebriefingFacilitationGuide（255★，CC-BY-SA-4.0） |
| R8 | RI | https://uploads-ssl.webflow.com/62b736053d21d0538c6fbcaf/62d45a62fc49d729baf5fa51_Howie-the-Post-Incident-Guide.pdf | 200 | 2,866,148 | 225f4abec697 | 核心：Howie 指南 PDF（八步、校准文档、2–5 主题、action meeting） |
| R9 | RI | https://www.jeli.io/howie/welcome | 200 | 73,979 | 79d1892926dc | 核心：PagerDuty/Jeli Howie Guide（定义、绩效公式、blame-aware） |
| R10 | RI | https://surfingcomplexity.blog/2021/12/08/the-howie-guide-how-to-get-started-with-incident-investigations | 200 | 99,737 | ae0ba515b98f | 补充：Hochstein 评述（Howie 入门） |
| R11 | RI | https://sreference.com/learning-from-incidents/ | 200 | 27,498 | 23f221c8d167 | 补充：Etsy/Google 复盘结构交叉参考 |
| R12 | RI | https://www.toddpigram.com/2014/11/the-infinite-hows-or-dangers-of-five.html | 200 | 99,620 | bbd51f08df0e | 补充：Infinite Hows 转载/摘录 |
| R13 | RI | https://github.com/bigbighd604/DebriefingFacilitationGuideCN | 200 | 186,372 | 638ee33801e6 | 同类仓库：Etsy 指南中文翻译（0★） |
| R14 | RI | https://raw.githubusercontent.com/etsy/DebriefingFacilitationGuide/master/README.md | 200 | 1,091 | 769eee4aa6d1 | 原文：Etsy 指南 README |
| R15 | RI | https://github.com/etsy/DebriefingFacilitationGuide/tree/master/guide | 200 | 178,673 | fdc6f7dc864d | 原文：Etsy 指南目录页 |
| R16 | RI | https://raw.githubusercontent.com/bigbighd604/DebriefingFacilitationGuideCN/master/README.md | 200 | 153 | af1d19774089 | 补充：中文译本 README |
| R17 | RI | https://raw.githubusercontent.com/etsy/DebriefingFacilitationGuide/master/guide/03-introduction.md | 200 | 15,594 | 37310aafd07b | 核心：Etsy 引言（HOW not WHY、New View） |
| R18 | RI | https://raw.githubusercontent.com/etsy/DebriefingFacilitationGuide/master/guide/04-structure-and-preparation.md | 200 | 16,149 | 2ba5cd14a554 | 核心：会前/后勤（中立 facilitator、co-facilitator、note-taker、邀请全员） |
| R19 | RI | https://raw.githubusercontent.com/etsy/DebriefingFacilitationGuide/master/guide/05-the-art-of-asking-questions.md | 200 | 16,482 | 3d1716d3a6cc | 核心：提问术（descriptions、提问矩阵、两个成功指标） |
| R20 | RI | https://raw.githubusercontent.com/etsy/DebriefingFacilitationGuide/master/guide/06-conclusion.md | 200 | 905 | 0a2a65d73b02 | 核心：结论（学习优先、非追责） |
| M1 | MI | https://www.columbia.edu/~bsm2105/type2sdt/metad.pdf | 200 | 350,784 | cbc21c7e0525 | 核心：Maniscalco & Lau 2012（meta-d′ 定义、27 人数字） |
| M2 | MI | https://www.frontiersin.org/articles/10.3389/fnhum.2014.00443/full | 200 | 795,578 | b9f21fe633a8 | 核心：Fleming & Lau 2014（bias/sensitivity/efficiency、M-ratio） |
| M5 | MI | https://github.com/smfleming/HMeta-d | 200 | 214,845 | bf8f3dcb87ae | 同类仓库：smfleming/HMeta-d（78★ MIT，已 deprecated） |
| M6 | MI | https://raw.githubusercontent.com/smfleming/HMeta-d/master/README.md | 200 | 4,385 | 1a1c226aef64 | 核心：HMeta-d README（deprecated、JAGS 3.4.0 兼容限制） |
| M7 | MI | https://metacoglab.github.io/hmetad_tutorial/index.pdf | 200 | 2,164,011 | ac6fd849bca3 | 核心：hmetad 教程论文（首抓超时，curl 重试成功；对数链接、meta-Δ、可辨识性警告） |
| M9 | MI | https://github.com/metacoglab/hmetad | 200 | 312,470 | 002b04949433 | 同类仓库：metacoglab/hmetad（R/brms/Stan 当前推荐） |
| M10 | MI | https://www.the-ecg.org/metadpy/ | 200 | 50,571 | 5cee16f689cd | 补充：metadpy 文档（MLE/Bayesian） |
| M11 | MI | https://github.com/embodied-computation-group/metadpy | 200 | 320,481 | 2d4d6e7f1383 | 同类仓库：embodied-computation-group/metadpy（24★ GPL-3.0） |
| M12 | MI | https://raw.githubusercontent.com/embodied-computation-group/metadpy/master/README.md | 200 | 11,823 | f94eeb208e88 | 核心：metadpy README（输入列、输出 dprime/meta_d/m_ratio/m_diff） |
| M13 | MI | https://columbia.edu/~bsm2105/type2sdt/metad_rs.pdf | 200 | 1,158,541 | 42138a4586f2 | 核心：Maniscalco & Lau 2014（response-specific meta-d′、UV-SDT） |
| M15 | MI | https://metacoglab.github.io/hmetad/articles/parameterization.html | 200 | 25,153 | cec026df60cc | 核心：hmetad 参数化（M-ratio log link、ordered transform） |
| M16 | MI | https://metacoglab.github.io/hmetad/articles/history.html | 200 | 9,861 | c4e07f3aba39 | 补充：hmetad 历史（小样本层级估计、Stan 诊断） |
| M17 | MI | https://metacoglab.github.io/hmetad/index.html | 200 | 50,821 | bb52e5aba97c | 补充：hmetad 首页（安装/回归公式） |
| G-EI7 | EI | https://github.com/VividCortex/approx-queueing-theory | 200 | 216,536 | 6009470a88e5 | 同类仓库：VividCortex/approx-queueing-theory（11★） |
| G-EI8 | EI | https://raw.githubusercontent.com/VividCortex/approx-queueing-theory/master/README.md | 200 | 3,477 | d17ae108b814 | 补充：approx-queueing-theory README（M/M/n Erlang C/Gunther/Sakasegawa） |
| G-EI9 | EI | https://github.com/HankerZheng/Basic-Calculator-for-Queueing-Theory | 200 | 198,579 | 1e5496b0ee6c | 同类仓库：HankerZheng 队列计算器（27★） |
| G-EI10 | EI | https://raw.githubusercontent.com/HankerZheng/Basic-Calculator-for-Queueing-Theory/master/README.md | 200 | 566 | c8826268ed85 | 补充：队列计算器 README（仅 M/M/c、M/M/c/c） |

- 总计 62 个抓取记录（35 条首抓 + 11 条二批 + 4 条 GitHub 页/README + 12 条 GitHub Search API）：HTTP **200×50**、403×5、503×4、404×1、203×1、ERR×1；采用上表 38 条一手/同类页面 + 12 条 Search API 记录为核心依据，其余非 200 全部未采信。
- 失败/弃用：403×5＝R2 O'Reilly、R7 GitHub repo API、M3 OUP PDF、M4 OUP HTML、M8 cran.r-universe；503×4＝E7（Kingman 公式 Wikipedia 页）、R3 Code as Craft、R4 Etsy PDF 外部镜像、R5 gbppr；404×1＝E8 DOI；203×1＝M14 PubMed（5,590B / c6e44641ac5f）；ERR×1＝M7 首抓超时 0B（随后 `curl -L` 重试 200）。另 R19 源 URL 校正为 `.../05-the-art-of-asking-questions.md`（上表 R19 行 URL 以此为准）。

### GitHub 外部同类检索（api.github.com/search/repositories，2026-12-27）

| ID | 模块 | query | HTTP | 字节 / SHA1前12 | total | 前 3 结果（stars） |
|---|---|---|---|---:|---:|---|
| G-EI1 | EI | kingman queueing | 200 | 18,732 / 5364bdc8056d | 3 | sanh2o/public-toilet-gender-queue-asymmetry(0★); sanh2o/open-calc-patterns-systems(0★); sanh2o/hospital-er-bed-queue-physics(0★) |
| G-EI2 | EI | queueing theory kingman | 200 | 55 / 119407a3b745 | 0 | — |
| G-EI3 | EI | VUT equation queue | 200 | 55 / 119407a3b745 | 0 | — |
| G-EI4 | EI | queueing theory | 200 | 59,705 / 002913b57f1e | 880 | queue-theory/queue-theory(2259★); HankerZheng/Basic-Calculator-for-Queueing-Theory(27★); TeachingReps/Stochastic-Processes(5★) |
| G-EI5 | EI | queueing G/G/1 | 200 | 54,613 / 010fd2863c1e | 20 | rileym/gg1Sim(1★); davtran87/GG1-Analysis(0★); atamazian/gg1-sim(0★) |
| G-EI6 | EI | factory physics | 200 | 57,222 / 2286e13cbe0b | 108 | malgaroshy-maker/factoryforge(61★); niviso/My-Factory(4★); mahdieslaminet/4G-5G-Mobile-Signal-Coverage-in-a-Factory(25★) |
| G-RI1 | RI | infinite hows | 200 | 61,063 / 53fdc690b59f | 567 | dwyl/learn-aws-lambda(1046★); mrleolink/SimpleInfiniteCarousel(185★); renellc/Unity3D-InfinitelyScrollingScrollRect(40★)（均为噪音） |
| G-RI2 | RI | debriefing facilitation | 200 | 58,593 / bb7188e78cf4 | 11 | etsy/DebriefingFacilitationGuide(255★,CC-BY-SA-4.0); DrDeathLabs/cybertabletop(13★); bigbighd604/DebriefingFacilitationGuideCN(0★) |
| G-RI3 | RI | incident review howie | 200 | 55 / 119407a3b745 | 0 | — |
| G-MI1 | MI | metacognitive efficiency | 200 | 61,658 / cc19c818ea2e | 10 | embodied-computation-group/metadpy(24★,GPL-3.0); DobyRahnev/sensory_noise_metacognitive_efficiency(2★,MIT); fcojaviermillar/dispositional-architecture-metacognitive-efficiency-abm(0★) |
| G-MI2 | MI | HMeta-d | 200 | 15,500 / 577b85aef808 | 3 | metacoglab/HMeta-d(78★,MIT); Tomfersil/CpHMetaD_Tutorial(1★); kitdouble/Hmetad(0★) |
| G-MI3 | MI | metadpy | 200 | 16,995 / 6456ad256078 | 3 | embodied-computation-group/metadpy(24★,GPL-3.0); LegrandNico/metadpy(0★,GPL-3.0); anducnguyen/metadpy_pyro(0★,Apache-2.0) |

- GitHub 结论：EI 无 Kingman/VUT 专库，只有队列计算器/近似实现（VividCortex 11★、HankerZheng 27★）与 0–1★ G/G/1 仿真教学仓；RI 有 `etsy/DebriefingFacilitationGuide` 255★ CC-BY-SA-4.0 及 0★ 中文译版，Howie 指南在 PagerDuty 文档；MI 有 `metacoglab/HMeta-d` 78★ MIT、`embodied-computation-group/metadpy` 24★ GPL-3.0 与 hmetad R 包；本地仓三主题均无同题专节。

## 深挖来源

- **EI（Kingman/VUT 队列近似）**：E1 抽取 G/G/1 等待近似与 M/M/1 精确退化（`Lq=ρ²/(1−ρ)`，80% 利用率队内 3.2 人）；E6 给 `Wq≈(ρ/(1−ρ))×((Ca²+Cs²)/2)×ts` 与 M/M/1 表（ρ=.50/.80/.90/.95/.99 → L=1/4/9/19/99）并称 utilization trap；E4 给边界（稳定/单台或可聚合/ρ<1/有限矩/一致单位，约 ρ>0.65 最准；`te` 含故障/换型/返工/中断；ρ≥1 分母失效，过载队列按 Bc=μ−λ 线性增长；多台/有限缓冲/优先级/阻塞/批转移/返工回路/共享资源需专门近似或仿真；零变异能力失衡仍积压）；E3/E5 补充变异与 GI/G/1 插值背景；E2 给 G/G/1、G/G/m 近似框架。
- **RI（Howie 八步 + Etsy 引导）**：R8/R9 给作者（Laura Maguire、Nora Jones、Vanessa Huerta Granda；Jeli→PagerDuty）、八步 Assign→Identify→Analyze→Interview→Calibrate→Meet→Report→Distribute、绩效公式 Error Reduction+Insight Generation、blame-aware 定义、校准文档为 interim findings 且会议只优先 2–5 个主题、action items meeting 与 learning review 分开、基础标签 `narrative`/`participant follow-up`；R1 给 Infinite Hows 四步（先请故事且不先回放数据刷新记忆→复述确认→标关键节点→逐节点重建所见/预期/选项/求助）与 Why 的单链/个人归因批判；R18/R19 给 Etsy 后勤（中立 facilitator 不直接卷入 + co-facilitator + note-taker；邀请时间线全员；时间线由最接近事件者先建；开场 HOW not WHY；descriptions not explanations）与两个成功指标（至少 1 人学到改变未来工作的事；至少一半愿再参加）；R11 为二手摘要仅作交叉参考。
- **MI（meta-d′ / M-ratio）**：M1 给 meta-d′ 的最大似然定义、type-2 ROC 逻辑与 27 人数字（mean d′=1.78、meta-d′=1.37、t(26)=3.0, p=.006、mean ratio=.77、r=.68）；M2 区分 bias/sensitivity/efficiency，给 M-ratio 与 M-diff、d′ 很小时比值极端（用差值或 log）、phi/gamma/AUROC2 的偏差/表现混淆；M6/M16 给 HMeta-d（MATLAB/JAGS，MATLAB 须 JAGS 3.4.0，已被 hmetad 取代）；M7/M9/M15/M17 给 hmetad（R/brms/Stan、多层公式、M-ratio 默认 log link、`allow_negative_values=TRUE`、ordered transform、试次级/response-specific/meta-Δ、可辨识性与收敛诊断警告、Guggenmos 2021/Rausch 2026/Xue 2021）；M10–M12 给 metadpy（试次级 DataFrame、MLE `dprime/meta_d/m_ratio/m_diff`、PyMC NUTS、GPL-3.0）；M13 给 response-specific meta-d′ 与 UV-SDT 歧义。
- 备查：E4 明确未给 ρ=0.8/0.9/0.95/0.99 的数值表，该组数字取自 E6；M1 图 3 注写 p=.009、正文写 p=.006，本留痕以正文 `t(26)=3.0, p=.006` 为准并保留原文差异。

## 本轮独点（每模块 1 个，共 3 个）

### r1644A（EI）Kingman/VUT 队列近似：等待≈变异×利用×服务时间，ρ→1 时等待爆炸
- 一手来源：E1 https://www.informs-sim.org/wsc15papers/076.pdf ；E2 https://cs.wmich.edu/alfuqaha/spring17/cs6570/lectures/QueueingPart2-rev5.pdf ；E3 https://mgkay.github.io/ise754f26/1-introduction/1-intr-3.html ；E4 https://projectproduction.org/technical-conference/beyond-variability-designing-and-controlling-capital-project-production-systems/ ；E5 http://www.columbia.edu/~ww2040/interpolation_OR_1989.pdf ；E6 https://engineersuniverse.com/studios/industrial/queuing-theory-guide
- 可用判据：稳定单队列/可聚合队列→用事件时间戳量 `ρ`、`Ca²=Var(到达间隔)/均值²`、`Ce²=Var(有效服务时间)/均值²`、`te`（含故障/换型/返工/中断）→算 `E[Wq]≈((Ca²+Ce²)/2)×(ρ/(1−ρ))×te`（M/M/1 时精确，ρ=.8 得 Lq=3.2/L=4）→先判断 ρ<1；若 ρ≥1 停止套公式，按 Bc=μ−λ 报线性积压并限流/加容量→先保 slack，再降到达/服务变异（限流、削峰、标准化、减故障/返工、WIP cap），最后加容量→只承诺均值，不承诺 p95；多服务台/有限缓冲/优先级/阻塞/返工回路/共享资源改用 G/G/m 修正或仿真；反模式＝把 ρ→1 当效率、用纯触摸时间、把 M/M/1 表套有限/优先级队列、忽略 burstiness。
- 提升层：工具 / 工作流 / 可复用 Skill（容量-等待自检单）。
- 触发词：Kingman、VUT equation、VUT 方程、G/G/1、G/G/m、utilization wall、利用率墙、ρ/(1−ρ)、SCV、Ca²、Ce²、有效过程时间、队列等待、Little's Law、排队论、容量规划。
- 写法：reference 45 行；SKILL 版本 3.96.0→**3.97.0**（500 行）；压缩 r1638B 为单行路由（全文 `references/r1638B_PhiAccrual故障检测器.md` 已验证存在）；KB 追加 1 条路由。

### r1644B（RI）Howie 八步事后调查与 Etsy 引导式复盘：校准文档前置、问 how 不问 why
- 一手来源：R1 https://www.kitchensoap.com/2014/11/14/the-infinite-hows-or-the-dangers-of-the-five-whys/ ；R8 https://uploads-ssl.webflow.com/62b736053d21d0538c6fbcaf/62d45a62fc49d729baf5fa51_Howie-the-Post-Incident-Guide.pdf ；R9 https://www.jeli.io/howie/welcome ；R14/R17–R20 https://github.com/etsy/DebriefingFacilitationGuide ；R6 https://github.com/etsy/DebriefingFacilitationGuide
- 可用判据：单一可核实机制用 §r831B 5 Whys；多主体/信息不全/重复事件用 Howie+Etsy→按严重度裁剪八步（Assign→Identify→Analyze→Interview→Calibrate→Meet→Report→Distribute）→会前把 calibration document（已看数据/访谈/初步主题，interim 非最终报告）发给参与者校正→会议只优先讨论 2–5 个主题→action items meeting 与 learning review 分开，只把候选行动先记 parking lot→开场声明 HOW not WHY；用 Infinite Hows 四步访谈（先请故事且不先回放数据刷新记忆→复述确认→标关键节点→逐节点重建当事人所见/预期/选项/求助）→Etsy 配置中立外部 facilitator + co-facilitator + note-taker，邀请时间线全员，时间线由最接近事件者先建；用两个成功指标验收（至少 1 人学到一件会改变未来工作的事 + 至少一半愿再参加）；反模式＝blame-aware 只当口号、会上日志突袭、修复项占满学习会、缺 note-taker、把 2–5 主题讨论变成 20 页逐字读稿。
- 提升层：工具 / 工作流 / 可复用 Skill（事后调查与引导会 SOP）。
- 触发词：Howie、How we got here、事后调查、Post-Incident Guide、Infinite Hows、Debriefing Facilitation Guide、Etsy 复盘、blame-aware、校准文档、calibration document、learning review、action items meeting、2–5 themes、问 how 不问 why、引导式复盘、事故访谈。
- 写法：reference 49 行；SKILL 版本 2.70.0→**2.71.0**（499 行）；压缩 4 处单行路由间空白分隔（不删正文），r1642B 保留原条目；KB 追加 1 条路由。

### r1644C（MI）meta-d′ 元认知效率：type-2 ROC 剥离任务表现，M-ratio=meta-d′/d′
- 一手来源：M1 https://www.columbia.edu/~bsm2105/type2sdt/metad.pdf ；M2 https://www.frontiersin.org/articles/10.3389/fnhum.2014.00443/full ；M7 https://metacoglab.github.io/hmetad_tutorial/index.pdf ；M9 https://github.com/metacoglab/hmetad ；M10–M12 https://github.com/embodied-computation-group/metadpy ；M13 https://columbia.edu/~bsm2105/type2sdt/metad_rs.pdf
- 可用判据：有逐试次二选一/多选辨别（或可判分回忆）+ 至少 2–3 级信心→算/报 `d′`、`c`（反应偏差）、`meta-d′`、`M-ratio=meta-d′/d′`（附区间；1=理想，0.7≈70% 效率、约 30% 证据在生成信心时丢失），必要时报 `M-diff`；`d′` 很小时比值不稳，用 M-diff 或 log 比值；样本小/比较组别用层级贝叶斯（hmetad 的 R/brms/Stan，或 metadpy 的 PyMC NUTS），查 Rhat/ESS；把「记得/选对」与「知道自己记得」分开验收——d′ 正常但 M-ratio 明显<1 时改反馈/校准/延迟判断/停止规则或加检索/核验，而非堆 prompt；反模式＝把平均信心高或一次自评当元认知效率、用 raw confidence–accuracy/phi/gamma 替代、忽略总体信心 bias、d′≈0 仍拿比值做组统计、把 meta-d′ 当意识或元认知的万能真值。
- 提升层：工具 / 工作流 / 可复用 Skill（记忆评测双指标：d′ + M-ratio）。
- 触发词：meta-d′、meta-d prime、meta_d、meta-d′/d′、M-ratio、M-diff、metacognitive efficiency、元认知效率、元认知灵敏度、type-2 SDT、type-2 ROC、信心校准、confidence accuracy、HMeta-d、hmetad、metadpy、meta-Δ、response-specific meta-d′。
- 写法：reference 46 行；SKILL 版本 1.18.0→**1.19.0**（499 行）；压缩 r1639C 为单行路由（全文 `references/r1639C_靶向记忆再激活TMR.md` 已验证存在）；KB 追加 1 条路由。

## 落盘清单

- 新增：`engineering/ei-reliability/references/r1644A_KingmanVUT队列近似.md`；`meta/ri-retrospective/references/r1644B_Howie八步事后调查与Etsy引导式复盘.md`；`meta/mi-memory/references/r1644C_meta-d元认知效率M-ratio.md`。
- 改动：EI `SKILL.md` 3.97.0/500 行、RI `SKILL.md` 2.71.0/499 行、MI `SKILL.md` 1.19.0/499 行（均正文 ≤500 行）；三 `references/knowledge-base.md` 各追加 1 条路由；`module-memory/EI|RI|MI/MEMORY.md` 各追加 3 条独点行。
- 三张根表（脚本 `--fix` 同步）：`module-memory/00_技能分类总表.md`、`00_总目录_所有AI入口.md`、`00_做前预读_共学三方纪律.md`。
- 留痕：本文件 `memory/co-learn/doubao/2026-12-27/2026-12-27_学习轮r1644_三轮实拉_EI_RI_MI_KingmanVUT与HowieEtsy复盘与meta-d元认知效率.md`。
- 写前双键全部 0 命中；写入后新文件自然含新关键词，判重依据为写前扫描记录（`r1644_sources/dedup_before.txt` / `dedup_head_final.txt`）。

## 收尾机检

- `python3 _tools/skill_gap_audit.py`：126 个 SKILL.md，硬缺口 **0** · 软告警 **0**，通过（frontmatter / name / description / 本地引用 / 重复标题 / KB 同步）。
- `python3 _tools/module_classify.py --check`：十三模块分类一致（13 模块主标签 **126** / 全库 **126**），通过；已先 `--fix` 重生成 `module-memory/00_技能分类总表.md`。
- `python3 _tools/verify_skill_index.py`：磁盘 126 技能；§3/§4/附录C 集合/版本/互账均 0 差异；8 类归档、description 非空、旧路径扫描全部通过；已先 `--fix` 同步 `00_总目录_所有AI入口.md`、`00_做前预读_共学三方纪律.md`。
- 附加：提交前跑 `two_layer_audit.py --staged` 与 `git diff --cached --check`；本轮只精确暂存本轮文件；push 仅试 1 次，失败即生成 `r1644.patch` 与 `r1644_record.md`，待本机实例/WB 并入。

## git format-patch -1 --stdout 输出

```diff
From f529242fe7f8141f2786080432ed6e37a972af1a Mon Sep 17 00:00:00 2001
From: doubao <doubao@local>
Date: Sun, 27 Dec 2026 12:51:07 +0800
Subject: [PATCH] =?UTF-8?q?learn(r1644):=20Kingman/VUT=E9=98=9F=E5=88=97?=
 =?UTF-8?q?=E8=BF=91=E4=BC=BC=C2=B7Howie=E5=85=AB=E6=AD=A5=E4=B8=8EEtsy?=
 =?UTF-8?q?=E5=BC=95=E5=AF=BC=E5=BC=8F=E5=A4=8D=E7=9B=98=C2=B7meta-d?=
 =?UTF-8?q?=E2=80=B2=E5=85=83=E8=AE=A4=E7=9F=A5=E6=95=88=E7=8E=87=203?=
 =?UTF-8?q?=E7=8B=AC=E7=82=B9?=
MIME-Version: 1.0
Content-Type: text/plain; charset=UTF-8
Content-Transfer-Encoding: 8bit

---
 ...11\346\226\271\347\272\252\345\276\213.md" |   6 +-
 ...\346\234\211AI\345\205\245\345\217\243.md" |  10 +-
 engineering/ei-reliability/SKILL.md           |  14 +-
 .../references/knowledge-base.md              |   1 +
 ...37\345\210\227\350\277\221\344\274\274.md" |  45 +++++++
 ...44\347\237\245\346\225\210\347\216\207.md" | 125 ++++++++++++++++++
 meta/mi-memory/SKILL.md                       |  14 +-
 meta/mi-memory/references/knowledge-base.md   |   1 +
 ...237\245\346\225\210\347\216\207M-ratio.md" |  46 +++++++
 meta/ri-retrospective/SKILL.md                |  12 +-
 .../references/knowledge-base.md              |   1 +
 ...74\345\274\217\345\244\215\347\233\230.md" |  49 +++++++
 ...06\347\261\273\346\200\273\350\241\250.md" |   6 +-
 module-memory/EI/MEMORY.md                    |   3 +
 module-memory/MI/MEMORY.md                    |   3 +
 module-memory/RI/MEMORY.md                    |   3 +
 16 files changed, 311 insertions(+), 28 deletions(-)
 create mode 100644 "engineering/ei-reliability/references/r1644A_KingmanVUT\351\230\237\345\210\227\350\277\221\344\274\274.md"
 create mode 100644 "memory/co-learn/doubao/2026-12-27/2026-12-27_\345\255\246\344\271\240\350\275\256r1644_\344\270\211\350\275\256\345\256\236\346\213\211_EI_RI_MI_KingmanVUT\344\270\216HowieEtsy\345\244\215\347\233\230\344\270\216meta-d\345\205\203\350\256\244\347\237\245\346\225\210\347\216\207.md"
 create mode 100644 "meta/mi-memory/references/r1644C_meta-d\345\205\203\350\256\244\347\237\245\346\225\210\347\216\207M-ratio.md"
 create mode 100644 "meta/ri-retrospective/references/r1644B_Howie\345\205\253\346\255\245\344\272\213\345\220\216\350\260\203\346\237\245\344\270\216Etsy\345\274\225\345\257\274\345\274\217\345\244\215\347\233\230.md"

diff --git "a/00_\345\201\232\345\211\215\351\242\204\350\257\273_\345\205\261\345\255\246\344\270\211\346\226\271\347\272\252\345\276\213.md" "b/00_\345\201\232\345\211\215\351\242\204\350\257\273_\345\205\261\345\255\246\344\270\211\346\226\271\347\272\252\345\276\213.md"
index 9cf0430..29f53c1 100644
--- "a/00_\345\201\232\345\211\215\351\242\204\350\257\273_\345\205\261\345\255\246\344\270\211\346\226\271\347\272\252\345\276\213.md"
+++ "b/00_\345\201\232\345\211\215\351\242\204\350\257\273_\345\205\261\345\255\246\344\270\211\346\226\271\347\272\252\345\276\213.md"
@@ -129,7 +129,7 @@
 | 1.18.37 | `engineering/agent-event-wiring/SKILL.md` |
 | 1.2.5 | `engineering/data-insight-analysis/SKILL.md` |
 | 2.2.1 | `engineering/distill-cat/SKILL.md` |
-| 3.96.0 | `engineering/ei-reliability/SKILL.md` |
+| 3.97.0 | `engineering/ei-reliability/SKILL.md` |
 | 1.12.0 | `engineering/execution-intelligence/SKILL.md` |
 | 1.12.2 | `engineering/improve-codebase-architecture/SKILL.md` |
 | 2.8.0 | `engineering/multimodal-intelligence/SKILL.md` |
@@ -162,11 +162,11 @@
 | 1.58.0 | `meta/di-decision-tradeoff/SKILL.md` |
 | 1.0.9 | `meta/doc-for-agents/SKILL.md` |
 | 1.22.13 | `meta/knowledge-governance/SKILL.md` |
-| 1.18.0 | `meta/mi-memory/SKILL.md` |
+| 1.19.0 | `meta/mi-memory/SKILL.md` |
 | 1.83.0 | `meta/pdi-forecasting/SKILL.md` |
 | 1.21.8 | `meta/personal-ai-employees/SKILL.md` |
 | 3.5.2 | `meta/personal-ai-os/SKILL.md` |
-| 2.70.0 | `meta/ri-retrospective/SKILL.md` |
+| 2.71.0 | `meta/ri-retrospective/SKILL.md` |
 | 1.0.0 | `meta/shendeng-psychology/SKILL.md` |
 | 1.15.18 | `meta/skill-hardline-and-curator/SKILL.md` |
 | 1.0.0 | `meta/thinking-model-router/SKILL.md` |
diff --git "a/00_\346\200\273\347\233\256\345\275\225_\346\211\200\346\234\211AI\345\205\245\345\217\243.md" "b/00_\346\200\273\347\233\256\345\275\225_\346\211\200\346\234\211AI\345\205\245\345\217\243.md"
index 61eb4bd..1ec0c31 100644
--- "a/00_\346\200\273\347\233\256\345\275\225_\346\211\200\346\234\211AI\345\205\245\345\217\243.md"
+++ "b/00_\346\200\273\347\233\256\345\275\225_\346\211\200\346\234\211AI\345\205\245\345\217\243.md"
@@ -49,9 +49,9 @@
 | --- | --- | --- | --- |
 | `agent/` | 4 | 跨 agent 协作 / 拷问 / 提示词库 / 输入原则 | `agent/agent-guild` 1.215.19 · `agent/ai-input-enhancement` 1.6.0 · `agent/grill-me` 1.6.1 · `agent/prompt-library-40` 1.0.0 |
 | `defaults/` | 6 | 默认长期开启 / 上下文与存储审计 / 事件工作流 | `defaults/ci-context` 2.32.0 · `defaults/wb-context-compressor` 4.111.3 · `defaults/wb-flow-automation` 1.32.18 · `defaults/wb-max-token-saver` 1.237.5 · `defaults/wb-ponytail` 1.118.3 · `defaults/wb-storage-audit` 1.17.44 |
-| `engineering/` | 33 | 工程方法（调试 / 规格 / 验证 / 评审门 / 发布 / 技能工程 / QA / 教学 / 蒸馏 / 架构 / 工单） | `engineering/agent-capability-assembly` 1.48.26 · `engineering/agent-event-wiring` 1.18.37 · `engineering/data-insight-analysis` 1.2.5 · `engineering/distill-cat` 2.2.1 · `engineering/ei-reliability` 3.96.0 · `engineering/execution-intelligence` 1.12.0 · `engineering/improve-codebase-architecture` 1.12.2 · `engineering/multimodal-intelligence` 2.8.0 · `engineering/pi-perception` 1.28.0 · `engineering/to-tickets` 1.3.1 · `engineering/vi-fact-verification` 1.89.0 · `engineering/wb-agent-evaluation` 1.287.11 · `engineering/wb-agent-native-cli` 1.17.18 · `engineering/wb-artifact-verification` 2.607.4 · `engineering/wb-code-review` 1.17.8 · `engineering/wb-debug-loop` 1.471.16 · `engineering/wb-doc-file-intel` 1.24.6 · `engineering/wb-execute-discipline` 1.562.16 · `engineering/wb-harness-audit` 1.28.2 · `engineering/wb-instruction-prior` 1.15.9 · `engineering/wb-job-search` 1.4.1 · `engineering/wb-questionnaire` 1.0.0 · `engineering/wb-release-maintain` 1.225.7 · `engineering/wb-review-gate` 1.4.54 · `engineering/wb-skill-authoring` 1.544.1 · `engineering/wb-skill-sync` 1.1.23 · `engineering/wb-spec-driven` 1.178.4 · `engineering/wb-subagent-delegation` 2.85.9 · `engineering/wb-tdd` 1.6.8 · `engineering/wb-teaching` 1.6.0 · `engineering/wb-ui-visual-qa` 1.41.6 · `engineering/wb-workspace-architecture` 1.19.2 · `engineering/wb-xlsx-delivery` 1.23.4 |
+| `engineering/` | 33 | 工程方法（调试 / 规格 / 验证 / 评审门 / 发布 / 技能工程 / QA / 教学 / 蒸馏 / 架构 / 工单） | `engineering/agent-capability-assembly` 1.48.26 · `engineering/agent-event-wiring` 1.18.37 · `engineering/data-insight-analysis` 1.2.5 · `engineering/distill-cat` 2.2.1 · `engineering/ei-reliability` 3.97.0 · `engineering/execution-intelligence` 1.12.0 · `engineering/improve-codebase-architecture` 1.12.2 · `engineering/multimodal-intelligence` 2.8.0 · `engineering/pi-perception` 1.28.0 · `engineering/to-tickets` 1.3.1 · `engineering/vi-fact-verification` 1.89.0 · `engineering/wb-agent-evaluation` 1.287.11 · `engineering/wb-agent-native-cli` 1.17.18 · `engineering/wb-artifact-verification` 2.607.4 · `engineering/wb-code-review` 1.17.8 · `engineering/wb-debug-loop` 1.471.16 · `engineering/wb-doc-file-intel` 1.24.6 · `engineering/wb-execute-discipline` 1.562.16 · `engineering/wb-harness-audit` 1.28.2 · `engineering/wb-instruction-prior` 1.15.9 · `engineering/wb-job-search` 1.4.1 · `engineering/wb-questionnaire` 1.0.0 · `engineering/wb-release-maintain` 1.225.7 · `engineering/wb-review-gate` 1.4.54 · `engineering/wb-skill-authoring` 1.544.1 · `engineering/wb-skill-sync` 1.1.23 · `engineering/wb-spec-driven` 1.178.4 · `engineering/wb-subagent-delegation` 2.85.9 · `engineering/wb-tdd` 1.6.8 · `engineering/wb-teaching` 1.6.0 · `engineering/wb-ui-visual-qa` 1.41.6 · `engineering/wb-workspace-architecture` 1.19.2 · `engineering/wb-xlsx-delivery` 1.23.4 |
 | `media/` | 9 | 图像 / 音视频 / 生图 / 取证 / 科研绘图 / 可编辑 PPT 与 Visio | `media/image-processor` 1.1.0 · `media/image-to-editable-pptx` 1.0.1 · `media/pi-audio` 1.11.0 · `media/rg-ffmpeg-tools` 1.9.1 · `media/scientific-figure-plotting` 1.2.0 · `media/visio-image-rebuilder` 1.2.0 · `media/wb-media-forensics` 1.6.1 · `media/wb-ppt-production` 1.22.2 · `media/wb-visual-gen` 1.50.1 |
-| `meta/` | 13 | 仓库元信息 / 治理 / 进化 / 推理 / 决策 / 预测 / 心理洞察 | `meta/agent-evolution` 2.46.0 · `meta/di-decision-tradeoff` 1.58.0 · `meta/doc-for-agents` 1.0.9 · `meta/knowledge-governance` 1.22.13 · `meta/mi-memory` 1.18.0 · `meta/pdi-forecasting` 1.83.0 · `meta/personal-ai-employees` 1.21.8 · `meta/personal-ai-os` 3.5.2 · `meta/ri-retrospective` 2.70.0 · `meta/shendeng-psychology` 1.0.0 · `meta/skill-hardline-and-curator` 1.15.18 · `meta/thinking-model-router` 1.0.0 · `meta/ti-critical-reasoning` 2.27.0 |
+| `meta/` | 13 | 仓库元信息 / 治理 / 进化 / 推理 / 决策 / 预测 / 心理洞察 | `meta/agent-evolution` 2.46.0 · `meta/di-decision-tradeoff` 1.58.0 · `meta/doc-for-agents` 1.0.9 · `meta/knowledge-governance` 1.22.13 · `meta/mi-memory` 1.19.0 · `meta/pdi-forecasting` 1.83.0 · `meta/personal-ai-employees` 1.21.8 · `meta/personal-ai-os` 3.5.2 · `meta/ri-retrospective` 2.71.0 · `meta/shendeng-psychology` 1.0.0 · `meta/skill-hardline-and-curator` 1.15.18 · `meta/thinking-model-router` 1.0.0 · `meta/ti-critical-reasoning` 2.27.0 |
 | `research/` | 12 | 调研 / 平台检索 / 知网全流程 / 单篇精读 / 知识图谱 / 实验设计 | `research/agent-reach` 1.6.3 · `research/bailian-mcp` 1.1.1 · `research/citation-fabrication-guard` 1.1.2 · `research/cnki-researcher` 2.0.0 · `research/ki-knowledge-graph` 1.1.7 · `research/last30days-cn` 3.4.0-cn · `research/local-semantic-search` 1.15.2 · `research/paper-close-reading` 1.0.0 · `research/user-centric-research` 1.0.1 · `research/wb-experiment-design` 1.7.4 · `research/wb-hv-research` 1.0.0 · `research/web-scrape` 1.1.13 |
 | `system/` | 32 | 系统 / 文件 / GitHub / 浏览器与 Windows 自动化 / 微信通道 / 安全治理 | `system/automation-delivery-contract` 1.40.34 · `system/browser-automation` 2.9.10 · `system/bsk-drive-logged-in-browser` 1.4.0 · `system/computer-use-windows` 1.2.2 · `system/credential-scoping` 1.23.53 · `system/edge-pwa-shortcut` 1.0.0 · `system/file-semantic-filing` 1.0.2 · `system/gateway-hardening` 1.18.43 · `system/git-repo-recovery` 1.2.3 · `system/github` 1.0.0 · `system/github-ssh-over-443` 1.2.1 · `system/harness-decision-reuse` 1.7.7 · `system/local-file-dedup` 1.2.0 · `system/mcp-builder` 1.92.5 · `system/plugin-market-triage` 1.18.18 · `system/powershell-windows-cli` 1.3.0 · `system/prompt-surface` 1.5.47 · `system/remote-desktop-access` 1.1.1 · `system/remote-exec-world` 1.10.28 · `system/rule-gate-authoring` 1.23.34 · `system/session-context-audit` 1.23.5 · `system/si-safety` 1.68.6 · `system/skills-security-check` 1.0.3 · `system/smart-message-autoreply` 1.10.8 · `system/wb-tool-governance` 1.23.25 · `system/wechat-desktop-claw-automatic-control` 1.1.2 · `system/win-native-app-automation` 1.3.2 · `system/windows-agent-workstation` 1.2.3 · `system/windows-automation` 1.1.0 · `system/windows-migrate-to-d-via-junction` 1.0.0 · `system/windows-ops-experience` 1.0.2 · `system/workbuddy-claw-wechat-send` 1.0.1 |
 | `writing/` | 17 | 写作 / 文档 / 去 AI 味 / 简历 / 采购 / 合同 / 供应链本科论文 | `writing/academic-deai-polish` 2.3.0 · `writing/academic-humanizer-zh` 1.0.1 · `writing/aigc-reduce` 1.0.3 · `writing/caigou-procurement` 2.15.2 · `writing/cangjie-skill` 2.5.4 · `writing/career-ops-resume` 1.0.0 · `writing/contract-clause-review` 1.0.0 · `writing/defensive-writing-audit` 1.1.1 · `writing/humanizer-zh` 1.7.0 · `writing/resume-ai-help` 2.1.0 · `writing/supply-chain-thesis-master` 1.8.0 · `writing/thesis-logic` 2.0.0 · `writing/visual-report-html` 1.5.4 · `writing/wb-content-origin` 1.1.0 · `writing/wb-doc-writing` 1.64.4 · `writing/wb-outreach` 1.3.0 · `writing/workplace-expression` 1.0.0 |
@@ -89,7 +89,7 @@
 | 1.18.37 | `engineering/agent-event-wiring/SKILL.md` |
 | 1.2.5 | `engineering/data-insight-analysis/SKILL.md` |
 | 2.2.1 | `engineering/distill-cat/SKILL.md` |
-| 3.96.0 | `engineering/ei-reliability/SKILL.md` |
+| 3.97.0 | `engineering/ei-reliability/SKILL.md` |
 | 1.12.0 | `engineering/execution-intelligence/SKILL.md` |
 | 1.12.2 | `engineering/improve-codebase-architecture/SKILL.md` |
 | 2.8.0 | `engineering/multimodal-intelligence/SKILL.md` |
@@ -122,11 +122,11 @@
 | 1.58.0 | `meta/di-decision-tradeoff/SKILL.md` |
 | 1.0.9 | `meta/doc-for-agents/SKILL.md` |
 | 1.22.13 | `meta/knowledge-governance/SKILL.md` |
-| 1.18.0 | `meta/mi-memory/SKILL.md` |
+| 1.19.0 | `meta/mi-memory/SKILL.md` |
 | 1.83.0 | `meta/pdi-forecasting/SKILL.md` |
 | 1.21.8 | `meta/personal-ai-employees/SKILL.md` |
 | 3.5.2 | `meta/personal-ai-os/SKILL.md` |
-| 2.70.0 | `meta/ri-retrospective/SKILL.md` |
+| 2.71.0 | `meta/ri-retrospective/SKILL.md` |
 | 1.0.0 | `meta/shendeng-psychology/SKILL.md` |
 | 1.15.18 | `meta/skill-hardline-and-curator/SKILL.md` |
 | 1.0.0 | `meta/thinking-model-router/SKILL.md` |
diff --git a/engineering/ei-reliability/SKILL.md b/engineering/ei-reliability/SKILL.md
index fa997b1..7d47dd5 100644
--- a/engineering/ei-reliability/SKILL.md
+++ b/engineering/ei-reliability/SKILL.md
@@ -3,7 +3,7 @@ name: ei-reliability
 description: 设计可失败长流程的可靠性机制：Saga 补偿、幂等键、断点续跑、有界重试+抖动、死信队列与错误预算燃烧率告警。适用：多步写操作、跨系统调用、崩溃续跑或防雪崩。不适用：任务开跑前 EDG 规划与 CCS 证书（转 execution-intelligence）或单次 bug 排障（转 wb-debug-loop）。
 module: EI
 modules: EI,VI
-version: 3.96.0
+version: 3.97.0
 ---
 # EI · 执行可靠性（Reliability Engineering）
 > 本技能是 Personal AI OS 13 模块中 **EI（执行智能）** 的可靠性载体（与 `engineering/execution-intelligence` 互补：后者管 EDG 依赖图 / Guard 风险门禁 / GDR 复用判定 / CCS 证书；本技能管"失败后怎么不丢状态、能续、能回"）。
@@ -485,14 +485,16 @@ version: 3.96.0
 
 ## r1636B · Fail-Slow at Scale（全文见 `references/r1636B_FailSlowAtScale.md`，本行仅留路由）
 
-## r1638B · φ Accrual Failure Detector：心跳间隔拟合 + 连续怀疑度，应用按阈值判定可疑（EI · 2026-12-27 实拉，9 独立域一手；全文 `references/r1638B_PhiAccrual故障检测器.md`）
-- 独点1：accrual failure detector 不输出 trust/suspect 二值，而对每节点给连续 suspicion level `phi=-log10(1-F(t))`；F 为历史心跳到达间隔的正态 CDF（均值/标准差由固定滑动窗口估计）；网络变慢/不稳时均值方差变大，必须沉默更久才升疑；φ 越大越可疑，阈值解释权归应用。
-- 独点2：参数按实现与版本核对：Hazelcast 5.4 默认阈值 10/样本 200，φ=1/2/3 约 10%/1%/0.1% 误判近似，警告最小标准差太低会过度敏感；Akka 2.2 默认 threshold 8、云可 12，当前文档用 acceptable-heartbeat-pause 余量扛 GC/瞬断；Cassandra `phi_convict_threshold` 默认 8（多数不用调），EC2 可 10–12，<5 或 >12 不建议。
-- 独点3：判据＝心跳间隔随网络/GC/负载波动时用；先积够历史窗口 + 最小标准差下限 + 双阈值/滞后 + 余量；suspect 先轻量验证/幂等重派，不直接不可逆摘除；日志记 φ、间隔、均值/方差、阈值、动作、lead time；反模式＝把 φ 当节点已死后验概率、无标准差下限、窗口不足上线、拿不同实现 φ 数值横比。
-- 来源标注（2026-12-27）：https://doc.akka.io/libraries/akka-core/current/typed/failure-detector.html；https://doc.akka.io/docs/akka/2.2/scala/cluster-usage.html；https://docs.hazelcast.com/hazelcast/5.4/clusters/phi-accrual-detector；https://docs.datastax.com/en/cassandra-oss/3.x/cassandra/architecture/archDataDistributeFailDetect.html；https://cassandra.apache.org/doc/latest/cassandra/managing/configuration/cass_yaml_file.html；https://raw.githubusercontent.com/apache/cassandra/refs/tags/cassandra-5.0.8/conf/cassandra.yaml；https://rudds.jp/?page_id=36；https://hpi.de/oldsite/fileadmin/user_upload/fachgebiete/naumann/lehre/WS2018/DDM/11_DDM_Distributed_Systems.pdf ｜ 判重双键 `phi accrual`/`故障检测器` 0 命中；提升层：工作流/可复用 Skill；触发词：phi accrual failure detector、φ accrual、accrual failure detector、故障检测器、suspicion level、phi_convict_threshold、heartbeat window、failure detection。
+## r1638B · φ Accrual Failure Detector（全文见 `references/r1638B_PhiAccrual故障检测器.md`，本行仅留路由）
 
 ## r1642A · fsync 失败不可重试：fsyncgate 与「重试成功≠已落盘」（EI · 2026-12-27 实拉，10 站实拉；全文 `references/r1642A_fsync失败不可重试FsyncGate.md`）
 - 独点1：写回失败后不能重试 fsync：Linux 可能把脏页/错误标记清掉，第二次 fsync 可返回成功但数据未落盘；USENIX ATC 2020 测 ext4/XFS/Btrfs 均把失败页标 clean，PostgreSQL/LMDB/LevelDB/SQLite/Redis 五种应用无一充分处理；XFS AS_EIO 被清旗标曾致 PG checkpoint 推进+WAL 截断丢数据。
 - 独点2：PostgreSQL commit 9ccdd7f（2018-11-19）改为首次 fsync 失败即 PANIC（WAL 同策略）；`data_sync_retry` 默认 off，失败抛 PANIC 并 crash，文档明确重试可能假成功、唯一免丢数据是从 WAL 恢复；on 仅限确认 OS 不丢 dirty data 或测试用途。
 - 独点3：判据＝fsync/fdatasync EIO 视为 fail-stop 而非瞬态错误；默认 off；故障后停止 checkpoint/写入→crash/restart→WAL 或副本恢复；核对内核/FS 语义、注入 EIO 演练、告警；反模式＝重试 fsync 当成功、降级 warning 继续 checkpoint、未确认 OS 语义就开 data_sync_retry；参照 GitHub lockedfs 的 fsyncgate latch。
 - 来源标注（2026-12-27）：https://wiki.postgresql.org/wiki/Fsync_Errors；https://www.postgresql.org/docs/current/runtime-config-error-handling.html；https://danluu.com/fsyncgate/；https://www.usenix.org/system/files/atc20-rebello.pdf；https://git.postgresql.org/gitweb/?p=postgresql.git;a=commit;h=9ccdd7f66e3324d2b6d3dec282cfa9ff084083f1；https://lwn.net/Articles/752063/ ｜ 判重双键 `fsyncgate`/`fsync 失败` 0 命中；提升层：工作流/可复用 Skill；触发词：fsyncgate、fsync 失败、fsync EIO、data_sync_retry、PANIC on fsync、write-back error、dirty page、checkpoint 失败、WAL recovery、durability。
+
+## r1644A · Kingman/VUT 队列近似：等待≈变异×利用×服务时间，ρ→1 时等待爆炸（EI · 2026-12-27 实拉，6 站一手 + GitHub 同类；全文 `references/r1644A_KingmanVUT队列近似.md`）
+- 独点1：稳定 G/G/1 的 Kingman/VUT 近似 `E[Wq] ≈ ((Ca²+Ce²)/2)×(ρ/(1−ρ))×te`（V=变异、U=利用因子、T=有效过程时间）；M/M/1 时精确（ρ=0.8 得 Lq=3.2、系统内 L=4）；L=ρ/(1−ρ) 在 ρ=.90/.95/.99 时为 9/19/99，利用率越接近 1 等待双曲爆炸。
+- 独点2：边界＝稳定、单台或可聚合、ρ<1、有限矩、一致单位；约 ρ>0.65 重交通最准；`te` 必须含故障/换型/返工/中断；ρ≥1 分母失效、队列按 Bc=μ−λ 线性增长，ρ=1 后小故障无法自愈；多服务台/有限缓冲/优先级/阻塞/返工回路/共享资源需专门近似或仿真；零变异的确定性能力差也会积压。
+- 独点3：判据＝用事件时间戳量 ρ、Ca²、Ce² 与有效 `te`，先判稳定；先保 slack、再降到达/服务变异（限流、削峰、标准化、减故障/返工、WIP cap），最后加容量；只承诺均值不承诺 p95；反模式＝把 ρ 推到 1 当效率、用纯触摸时间、把 M/M/1 表套有限队列/优先级、忽略 burstiness；agent 任务/工具/审核队列同样适用。
+- 来源标注（2026-12-27）：https://www.informs-sim.org/wsc15papers/076.pdf；https://cs.wmich.edu/alfuqaha/spring17/cs6570/lectures/QueueingPart2-rev5.pdf；https://mgkay.github.io/ise754f26/1-introduction/1-intr-3.html；https://projectproduction.org/technical-conference/beyond-variability-designing-and-controlling-capital-project-production-systems/；https://www.columbia.edu/~ww2040/interpolation_OR_1989.pdf；https://engineersuniverse.com/studios/industrial/queuing-theory-guide ｜ 判重双键 `Kingman`/`VUT equation` 均 0 命中；提升层：工具/工作流/可复用 Skill；触发词：Kingman、VUT equation、VUT 方程、G/G/1、G/G/m、utilization wall、利用率墙、SCV、Ca²、Ce²、有效过程时间、容量规划。
diff --git a/engineering/ei-reliability/references/knowledge-base.md b/engineering/ei-reliability/references/knowledge-base.md
index 678bfd8..921e92a 100644
--- a/engineering/ei-reliability/references/knowledge-base.md
+++ b/engineering/ei-reliability/references/knowledge-base.md
@@ -34,3 +34,4 @@
 ## r1638B · φ Accrual Failure Detector（正文见 `references/r1638B_PhiAccrual故障检测器.md`；零丢失，保留路由不掉链）
 
 ## r1642A · fsync 失败不可重试：fsyncgate 与「重试成功≠已落盘」（正文见 `references/r1642A_fsync失败不可重试FsyncGate.md`；零丢失，保留路由不掉链）
+## r1644A · Kingman/VUT 队列近似：等待≈变异×利用×服务时间，ρ→1 时等待爆炸（正文见 `references/r1644A_KingmanVUT队列近似.md`；零丢失，保留路由不掉链）
diff --git "a/engineering/ei-reliability/references/r1644A_KingmanVUT\351\230\237\345\210\227\350\277\221\344\274\274.md" "b/engineering/ei-reliability/references/r1644A_KingmanVUT\351\230\237\345\210\227\350\277\221\344\274\274.md"
new file mode 100644
index 0000000..14b5ca2
--- /dev/null
+++ "b/engineering/ei-reliability/references/r1644A_KingmanVUT\351\230\237\345\210\227\350\277\221\344\274\274.md"
@@ -0,0 +1,45 @@
+# r1644A · Kingman/VUT 队列近似：等待≈变异×利用×服务时间，ρ→1 时等待爆炸（EI · 2026-12-27 实拉）
+
+> 模块标签：EI｜类别：engineering/ei-reliability｜定位：用 Kingman（1961）重交通 G/G/1 近似（工厂物理称 VUT 方程）把平均排队等待写成「变异 × 利用 × 有效服务时间」，给容量与延迟决策一个可手算的敏感度尺。
+> 相邻分工：§r809C 管负载丢弃/保护性 TTL 与 LIFO 降级；§r1642A 管 fsync 持久化失败；§r1638B 管故障检测。本条专管 **稳定单队列/可聚合队列的平均等待与利用率墙**，不替代离散事件仿真与尾延迟压测。
+
+## 一、公式与关键量
+
+- **Kingman/VUT 方程（E1；E2；E6）**：对稳定 G/G/1，`E[Wq] ≈ ((Ca² + Ce²)/2) × (ρ/(1−ρ)) × te`；周期时间 `CT = te + E[Wq]`。VUT 记法：`V = (Ca² + Ce²)/2`（到达间隔与有效服务时间的平方变异系数均值）、`U = ρ/(1−ρ)`（利用因子）、`T = te`（有效过程时间）。
+- **各量的定义（E3；E6）**：`ρ = 到达率/有效服务率`；`Ca² = Var(到达间隔)/均值²`，`Ce² = Var(有效服务时间)/均值²`（SCV）；`te` 是含故障、换型、返工、等待/中断的**有效过程时间**，不是理论触摸时间（E4）。
+- **M/M/1 特例（E1）**：当 `Ca²=Ce²=1` 时 Kingman 方程精确，`Lq = ρ²/(1−ρ)`；80% 利用率下 M/M/1 的平均队内人数为 3.2（E1 表 2/正文）。可见同一平均到达率下，等待由**变异与利用率相乘**放大，不是只由均值决定。
+- **利用因子不是线性的（E6 表）**：M/M/1 系统内人数 `L=ρ/(1−ρ)`：ρ=0.50→1.0，0.80→4.0，0.90→9.0，0.95→19.0，0.99→99.0。把利用率从 80% 推到 95%，人数从 4 跳到 19；再往 99% 是 99 倍服务台占用，任何小扰动都放大成排队。
+
+## 二、边界与硬限制
+
+- **成立条件（E4）**：稳定、近似平稳、单服务台或可合理聚合为一个服务台的队列；`ρ<1`；相关矩有限；一致的计量边界。作者经验：在重交通（约 ρ>0.65）最准确，但此时对 SCV 误差最敏感；需要尾部/方差结论时只能做近似，精确分布要仿真（E1 也明言 Kingman 只给平均队内人数，均值以外的尾部需要更高矩/仿真）。
+- **有效过程时间口径（E4）**：`te` 必须把故障、换型、返工、 interruption 等算进去；到达变异性要在**被分析的作业边界**测量；只量“纯操作时间”或拿上游平滑后的到达率套下游，会低估等待。若系统由多道工序/共享资源/网络组成，先确定聚合边界或改用离散事件仿真。
+- **ρ≥1 无稳态（E4）**：Kingman 方程分母 `1−ρ` 给出负值或无穷，说明模型不适用而不是“等得久一点”。过载时队列按 `Bc=μ−λ`（或相对 `1−ρ`）线性增长；任何 `ρ=1` 的系统连一次小故障都无法靠余量恢复。容量缓冲不是可选项。
+- **不能直接平移的场景（E4；E6）**：多服务台、有限缓冲、优先级/抢占、阻塞、批量转移、返工回路、共享资源；这些需要 G/G/m 修正或仿真（E2 给 G/G/m 的近似形式，阻塞制另需专门公式）。同样，别把 M/M/1 的公式原样套到有限队列、放弃顾客或优先级队列（E6 明示）。
+- **零变异的反例（E4）**：流程 A=20 m³/h、B=15 m³/h，都是确定值（SCV≈0）却有 `Bc=5` 的净积压；容量差本身就产生线性排队。反过来，能力够但变异高，也会把均值等待抬高。
+
+## 三、可用判据与反模式
+
+1. **先判是否稳定**：先算有效 `ρ` 与 `te`；若 `ρ≥1` 或系统在观察窗内持续堆积，停止套公式，改为审批/入口限流、加容量或降到达；报告线性积压速度而不是给等待一个有限估算。
+2. **用事件时间戳量三件**：`ρ`、`Ca²`、`Ce²`；分母用有效服务时间（包含失败/重试/返工/换型/中断）；同时看 p50/p95 等待与实际在制数。报告输入和测量窗口，不把公式当尾延迟估计器（E1 只刻画均值；E4 建议重尾/复杂用仿真）。
+3. **决策顺序**：先保 slack（不把目标利用率设到 100%）；再降变异性（平滑到达、标准化作业、拆批/并批、减少故障/返工、限制并发/WIP、削峰），最后才加容量；`U` 已高时，降 `Ce²/Ca²` 往往比加同样容量更便宜（E6：容量是手段，等待是结果）。
+4. **反模式**：把利用率当效率 KPI 推到 ρ≈1；用“平均服务时间”代替 `te`、忽略故障/返工；把 `L=ρ/(1−ρ)` 当所有队列的精确值；对过载队列仍套分母；忽视到达 burstiness 只看长期平均值；只看均值而承诺 p95；用公式给多服务台、有限缓冲或优先级队列做容量定稿。
+5. **迁移到 agent/工具系统**：把 agent 并发度、工具调用队列、人工审核队列视为队列：统计到达 SCV、服务时间 SCV（含重试/等待）、`ρ`；限制同时进行的任务数（WIP cap）以保持 slack；高峰时先降并发/削减功能（对应 r809C），不要把所有排队都归因于“机器慢”。验收用端到端等待 p95 与超时率，不用“平均响应时间”单指标。
+
+## 四、来源（2026-12-27 实拉，核心 E1–E6 均 HTTP 200；失败站未采信）
+
+- E1 Babin & Greenwood, WSC 2015, *Incorporating Truncated Exponential Distributions in Queueing Models with Adjustable Service-Rate Control*（PDF，857,357B）：https://www.informs-sim.org/wsc15papers/076.pdf
+- E2 Western Michigan University CS 6570 讲义 *Chapter 2: More on Queueing Theory*（PDF，445,054B；G/G/1、G/G/m 与排队近似）：https://cs.wmich.edu/alfuqaha/spring17/cs6570/lectures/QueueingPart2-rev5.pdf
+- E3 ISE 754 Logistics Engineering, *1.3 System Performance Estimation*（HTML，5,397,790B；VUT/变异与排队）：https://mgkay.github.io/ise754f26/1-introduction/1-intr-3.html
+- E4 Project Production Institute, *Beyond Variability: Designing and Controlling Capital Project Production Systems*（HTML，189,299B；边界 0.65、有效过程时间、ρ>1 与仿真边界）：https://projectproduction.org/technical-conference/beyond-variability-designing-and-controlling-capital-project-production-systems/
+- E5 Ward Whitt, *An Interpolation Approximation for the Mean Workload in a GI/G/1 Queue*（PDF，834,219B；Kingman 上下界与插值，补充）：http://www.columbia.edu/~ww2040/interpolation_OR_1989.pdf
+- E6 EngineersUniverse, *Queuing Theory Guide: M/M/1, M/M/c, Little's Law, and Kingman's Equation*（HTML，136,409B；利用墙与 M/M/1 数值表）：https://engineersuniverse.com/studios/industrial/queuing-theory-guide
+- G-EI7/8 `VividCortex/approx-queueing-theory`（GitHub，11★；Erlang C/Gunther/Sakasegawa 近似工具，非 Kingman 精确实现）：https://github.com/VividCortex/approx-queueing-theory
+- G-EI9/10 `HankerZheng/Basic-Calculator-for-Queueing-Theory`（GitHub，27★；M/M/c、M/M/c/c 计算器）：https://github.com/HankerZheng/Basic-Calculator-for-Queueing-Theory
+- GitHub API 检索（2026-12-27）：`kingman queueing` 3 仓（均 0★）；`queueing theory kingman` 0；`VUT equation queue` 0；`queueing theory` 880（顶部 queue-theory/queue-theory 2259★ 未核实为队列理论，不采信）；`queueing G/G/1` 20（多为 0–1★ 仿真教学仓）；`factory physics` 108。记录见 `r1644_sources/gh_search*.tsv`。
+
+## 五、判重与落地
+
+- 写前全库（7,988 个文本文件，排除 `.git`；另核近 3 日豆包/WB 留痕）双键 `Kingman`＝0、`VUT equation`＝0；旁查 `VUT 方程`＝0、`Kingman's formula`＝0；模块 EI 的 SKILL/KB 亦 0 命中。旧文只出现过 Little's Law 的提及，没有本公式/边界条目。
+- 外部 GitHub：无成熟 Kingman/VUT 精确实现；找到的是队列计算器/近似工具（VividCortex 11★、HankerZheng 27★、G/G/1 仿真教学仓 0–1★），只作工具参照，不当作学术依据。
+- **提升层**：工具 / 工作流 / 可复用 Skill（容量-等待自检单）。**触发词**：Kingman、VUT equation、VUT 方程、G/G/1、G/G/m、utilization wall、利用率墙、ρ/(1−ρ)、SCV、Ca²、Ce²、有效过程时间、队列等待、Little's Law、排队论、容量规划。
diff --git "a/memory/co-learn/doubao/2026-12-27/2026-12-27_\345\255\246\344\271\240\350\275\256r1644_\344\270\211\350\275\256\345\256\236\346\213\211_EI_RI_MI_KingmanVUT\344\270\216HowieEtsy\345\244\215\347\233\230\344\270\216meta-d\345\205\203\350\256\244\347\237\245\346\225\210\347\216\207.md" "b/memory/co-learn/doubao/2026-12-27/2026-12-27_\345\255\246\344\271\240\350\275\256r1644_\344\270\211\350\275\256\345\256\236\346\213\211_EI_RI_MI_KingmanVUT\344\270\216HowieEtsy\345\244\215\347\233\230\344\270\216meta-d\345\205\203\350\256\244\347\237\245\346\225\210\347\216\207.md"
new file mode 100644
index 0000000..5530609
--- /dev/null
+++ "b/memory/co-learn/doubao/2026-12-27/2026-12-27_\345\255\246\344\271\240\350\275\256r1644_\344\270\211\350\275\256\345\256\236\346\213\211_EI_RI_MI_KingmanVUT\344\270\216HowieEtsy\345\244\215\347\233\230\344\270\216meta-d\345\205\203\350\256\244\347\237\245\346\225\210\347\216\207.md"
@@ -0,0 +1,125 @@
+# 2026-12-27 学习轮 r1644｜EI / RI / MI｜Kingman/VUT 队列近似 · Howie 八步与 Etsy 引导式复盘 · meta-d′ 元认知效率
+
+- 轮号：r1644（最新留痕 r1643 ⇒ +1）；今日目录 `memory/co-learn/doubao/2026-12-27/`。
+- 模块：固定顺序 TI→DI→EI→VI→RI→MI→KI→CI→OI→PI→SI→AI→PDI（KI 排除）；上轮 r1643 用 TI/DI/VI，本轮从顺序头扫未被上轮用到的下一组 3 个为 **EI / RI / MI**。
+- 四件套预读：`00_做前预读_共学三方纪律.md`、`00_DeepLearningAI每日学习规则.md`、`memory/co-learn/doubao/00_做前预读_指针.md`、`memory/co-learn/doubao/00_换号继承_先读我.md` 已逐份读；格式参照 `2026-12-27_学习轮r1643_三轮实拉_TI_DI_VI_sensemakr稳健性值RV与SMAA与HKSJ.md`。
+- 同步与并发：既有仓 `git pull --ff-only` 因本地/远端分叉失败（远端先新增 r1632 又 Revert）；未强推、未丢弃本地提交，采用 `git -c user.name=doubao -c user.email=doubao@local merge --no-ff origin/main` 生成 merge commit `88cf14f`（r1632 增删已回退，树零差异）；r1643 commit `c0cb9a1` 仍在历史。提交前复核 HEAD 防并发插入。
+- GitHub 学习：本地仓同步搜同类（三主题 0 命中，外部同类见下）；外部 GitHub Search API + 仓库页/README 同步实拉，记录全部落在 `r1644_sources/gh_search*.tsv` 与 `fetch_web3.tsv`。
+
+## 判重基线
+
+- 写前 `r1644_sources/dedup_before.txt` / `dedup_head_final.txt`（HEAD `88cf14f`）：全库 7,988 个文本文件（排除 `.git`）+ 近 3 日（12-25/26/27）豆包与 workbuddy 留痕共 125 份（doubao 73/29/13；workbuddy 2026-12-26=10）扫描；三主题双键均 **0 命中**。
+- EI：双键 `Kingman`＝0、`VUT equation`＝0；旁查 `Kingman's formula`＝0、`VUT 方程`＝0；既有 Little's Law 提及不涉及本公式。
+- RI：双键 `Howie guide`＝0、`debriefing facilitation guide`＝0；旁查 `infinite hows`＝0、`calibration document`＝0；`blame-aware` 2 命中（旧 SKILL 一行 + 2026-12-06 r1122C 留痕 1 处）仅作旧路由/目的论引用，不作为新独点；中文键 `无限追问` 在 WB 技能库 1 命中，弃用为判重键。
+- MI：双键 `metacognitive efficiency`＝0、`HMeta-d`＝0；旁查 `meta-d′`＝0、`meta-d'`＝0、`M-ratio`＝0、`元认知效率`＝0、`type-2 SDT`＝0；`meta-d` 无撇号 10 命中均为 meta-data/meta-discourse 等无关词（`meta_d` 5 命中为 meta_data/变量名）。
+- 近期留痕（3 日共 125 份）与 GitHub 外检对照均无同题已落地条目；候选弃用：`metastable`（r809C）、`coordinated omission`（3 命中）、`5 Whys`（r831B）、`JOL/FOK`（r835C）、`reconsolidation`（r751A）。
+
+## 信源实拉表（2026-12-27，原始响应存 `~/Doubao/chats/auto-learn/r1644_sources/`）
+
+| ID | 模块 | URL | HTTP | 字节 | SHA1前12 | 结果 |
+|---|---|---|---:|---:|---:|---|
+| E1 | EI | https://www.informs-sim.org/wsc15papers/076.pdf | 200 | 857,357 | ade5ff45fa1a | 核心：Babin & Greenwood WSC 2015 全文（Kingman/VUT、M/M/1 精确、截断指数） |
+| E2 | EI | https://cs.wmich.edu/alfuqaha/spring17/cs6570/lectures/QueueingPart2-rev5.pdf | 200 | 445,054 | a5e746db4318 | 核心：WMU CS6570 讲义（G/G/1、G/G/m 队列近似） |
+| E3 | EI | https://mgkay.github.io/ise754f26/1-introduction/1-intr-3.html | 200 | 5,397,790 | a8765476fffa | 核心：ISE754 系统性能估计（变异/利用率/周期） |
+| E4 | EI | https://projectproduction.org/technical-conference/beyond-variability-designing-and-controlling-capital-project-production-systems/ | 200 | 189,299 | 99abf265831f | 核心：PPI Beyond Variability（边界、有效过程时间、ρ>1） |
+| E5 | EI | http://www.columbia.edu/~ww2040/interpolation_OR_1989.pdf | 200 | 834,219 | 9b03acf7d7b6 | 核心：Whitt 1989 GI/G/1 均值插值近似（背景） |
+| E6 | EI | https://engineersuniverse.com/studios/industrial/queuing-theory-guide | 200 | 136,409 | b9112228132a | 核心：Queuing Theory Guide（VUT、M/M/1 数值表、利用墙） |
+| R1 | RI | https://www.kitchensoap.com/2014/11/14/the-infinite-hows-or-the-dangers-of-the-five-whys/ | 200 | 104,779 | 3b7743f96324 | 核心：Allspaw《The Infinite Hows》（四步访谈、Why 批判） |
+| R6 | RI | https://github.com/etsy/DebriefingFacilitationGuide | 200 | 204,478 | b1a210c8bace | 同类仓库：etsy/DebriefingFacilitationGuide（255★，CC-BY-SA-4.0） |
+| R8 | RI | https://uploads-ssl.webflow.com/62b736053d21d0538c6fbcaf/62d45a62fc49d729baf5fa51_Howie-the-Post-Incident-Guide.pdf | 200 | 2,866,148 | 225f4abec697 | 核心：Howie 指南 PDF（八步、校准文档、2–5 主题、action meeting） |
+| R9 | RI | https://www.jeli.io/howie/welcome | 200 | 73,979 | 79d1892926dc | 核心：PagerDuty/Jeli Howie Guide（定义、绩效公式、blame-aware） |
+| R10 | RI | https://surfingcomplexity.blog/2021/12/08/the-howie-guide-how-to-get-started-with-incident-investigations | 200 | 99,737 | ae0ba515b98f | 补充：Hochstein 评述（Howie 入门） |
+| R11 | RI | https://sreference.com/learning-from-incidents/ | 200 | 27,498 | 23f221c8d167 | 补充：Etsy/Google 复盘结构交叉参考 |
+| R12 | RI | https://www.toddpigram.com/2014/11/the-infinite-hows-or-dangers-of-five.html | 200 | 99,620 | bbd51f08df0e | 补充：Infinite Hows 转载/摘录 |
+| R13 | RI | https://github.com/bigbighd604/DebriefingFacilitationGuideCN | 200 | 186,372 | 638ee33801e6 | 同类仓库：Etsy 指南中文翻译（0★） |
+| R14 | RI | https://raw.githubusercontent.com/etsy/DebriefingFacilitationGuide/master/README.md | 200 | 1,091 | 769eee4aa6d1 | 原文：Etsy 指南 README |
+| R15 | RI | https://github.com/etsy/DebriefingFacilitationGuide/tree/master/guide | 200 | 178,673 | fdc6f7dc864d | 原文：Etsy 指南目录页 |
+| R16 | RI | https://raw.githubusercontent.com/bigbighd604/DebriefingFacilitationGuideCN/master/README.md | 200 | 153 | af1d19774089 | 补充：中文译本 README |
+| R17 | RI | https://raw.githubusercontent.com/etsy/DebriefingFacilitationGuide/master/guide/03-introduction.md | 200 | 15,594 | 37310aafd07b | 核心：Etsy 引言（HOW not WHY、New View） |
+| R18 | RI | https://raw.githubusercontent.com/etsy/DebriefingFacilitationGuide/master/guide/04-structure-and-preparation.md | 200 | 16,149 | 2ba5cd14a554 | 核心：会前/后勤（中立 facilitator、co-facilitator、note-taker、邀请全员） |
+| R19 | RI | https://raw.githubusercontent.com/etsy/DebriefingFacilitationGuide/master/guide/05-the-art-of-asking-questions.md | 200 | 16,482 | 3d1716d3a6cc | 核心：提问术（descriptions、提问矩阵、两个成功指标） |
+| R20 | RI | https://raw.githubusercontent.com/etsy/DebriefingFacilitationGuide/master/guide/06-conclusion.md | 200 | 905 | 0a2a65d73b02 | 核心：结论（学习优先、非追责） |
+| M1 | MI | https://www.columbia.edu/~bsm2105/type2sdt/metad.pdf | 200 | 350,784 | cbc21c7e0525 | 核心：Maniscalco & Lau 2012（meta-d′ 定义、27 人数字） |
+| M2 | MI | https://www.frontiersin.org/articles/10.3389/fnhum.2014.00443/full | 200 | 795,578 | b9f21fe633a8 | 核心：Fleming & Lau 2014（bias/sensitivity/efficiency、M-ratio） |
+| M5 | MI | https://github.com/smfleming/HMeta-d | 200 | 214,845 | bf8f3dcb87ae | 同类仓库：smfleming/HMeta-d（78★ MIT，已 deprecated） |
+| M6 | MI | https://raw.githubusercontent.com/smfleming/HMeta-d/master/README.md | 200 | 4,385 | 1a1c226aef64 | 核心：HMeta-d README（deprecated、JAGS 3.4.0 兼容限制） |
+| M7 | MI | https://metacoglab.github.io/hmetad_tutorial/index.pdf | 200 | 2,164,011 | ac6fd849bca3 | 核心：hmetad 教程论文（首抓超时，curl 重试成功；对数链接、meta-Δ、可辨识性警告） |
+| M9 | MI | https://github.com/metacoglab/hmetad | 200 | 312,470 | 002b04949433 | 同类仓库：metacoglab/hmetad（R/brms/Stan 当前推荐） |
+| M10 | MI | https://www.the-ecg.org/metadpy/ | 200 | 50,571 | 5cee16f689cd | 补充：metadpy 文档（MLE/Bayesian） |
+| M11 | MI | https://github.com/embodied-computation-group/metadpy | 200 | 320,481 | 2d4d6e7f1383 | 同类仓库：embodied-computation-group/metadpy（24★ GPL-3.0） |
+| M12 | MI | https://raw.githubusercontent.com/embodied-computation-group/metadpy/master/README.md | 200 | 11,823 | f94eeb208e88 | 核心：metadpy README（输入列、输出 dprime/meta_d/m_ratio/m_diff） |
+| M13 | MI | https://columbia.edu/~bsm2105/type2sdt/metad_rs.pdf | 200 | 1,158,541 | 42138a4586f2 | 核心：Maniscalco & Lau 2014（response-specific meta-d′、UV-SDT） |
+| M15 | MI | https://metacoglab.github.io/hmetad/articles/parameterization.html | 200 | 25,153 | cec026df60cc | 核心：hmetad 参数化（M-ratio log link、ordered transform） |
+| M16 | MI | https://metacoglab.github.io/hmetad/articles/history.html | 200 | 9,861 | c4e07f3aba39 | 补充：hmetad 历史（小样本层级估计、Stan 诊断） |
+| M17 | MI | https://metacoglab.github.io/hmetad/index.html | 200 | 50,821 | bb52e5aba97c | 补充：hmetad 首页（安装/回归公式） |
+| G-EI7 | EI | https://github.com/VividCortex/approx-queueing-theory | 200 | 216,536 | 6009470a88e5 | 同类仓库：VividCortex/approx-queueing-theory（11★） |
+| G-EI8 | EI | https://raw.githubusercontent.com/VividCortex/approx-queueing-theory/master/README.md | 200 | 3,477 | d17ae108b814 | 补充：approx-queueing-theory README（M/M/n Erlang C/Gunther/Sakasegawa） |
+| G-EI9 | EI | https://github.com/HankerZheng/Basic-Calculator-for-Queueing-Theory | 200 | 198,579 | 1e5496b0ee6c | 同类仓库：HankerZheng 队列计算器（27★） |
+| G-EI10 | EI | https://raw.githubusercontent.com/HankerZheng/Basic-Calculator-for-Queueing-Theory/master/README.md | 200 | 566 | c8826268ed85 | 补充：队列计算器 README（仅 M/M/c、M/M/c/c） |
+
+- 总计 62 个抓取记录（35 条首抓 + 11 条二批 + 4 条 GitHub 页/README + 12 条 GitHub Search API）：HTTP **200×50**、403×5、503×4、404×1、203×1、ERR×1；采用上表 38 条一手/同类页面 + 12 条 Search API 记录为核心依据，其余非 200 全部未采信。
+- 失败/弃用：403×5＝R2 O'Reilly、R7 GitHub repo API、M3 OUP PDF、M4 OUP HTML、M8 cran.r-universe；503×4＝E7（Kingman 公式 Wikipedia 页）、R3 Code as Craft、R4 Etsy PDF 外部镜像、R5 gbppr；404×1＝E8 DOI；203×1＝M14 PubMed（5,590B / c6e44641ac5f）；ERR×1＝M7 首抓超时 0B（随后 `curl -L` 重试 200）。另 R19 源 URL 校正为 `.../05-the-art-of-asking-questions.md`（上表 R19 行 URL 以此为准）。
+
+### GitHub 外部同类检索（api.github.com/search/repositories，2026-12-27）
+
+| ID | 模块 | query | HTTP | 字节 / SHA1前12 | total | 前 3 结果（stars） |
+|---|---|---|---|---:|---:|---|
+| G-EI1 | EI | kingman queueing | 200 | 18,732 / 5364bdc8056d | 3 | sanh2o/public-toilet-gender-queue-asymmetry(0★); sanh2o/open-calc-patterns-systems(0★); sanh2o/hospital-er-bed-queue-physics(0★) |
+| G-EI2 | EI | queueing theory kingman | 200 | 55 / 119407a3b745 | 0 | — |
+| G-EI3 | EI | VUT equation queue | 200 | 55 / 119407a3b745 | 0 | — |
+| G-EI4 | EI | queueing theory | 200 | 59,705 / 002913b57f1e | 880 | queue-theory/queue-theory(2259★); HankerZheng/Basic-Calculator-for-Queueing-Theory(27★); TeachingReps/Stochastic-Processes(5★) |
+| G-EI5 | EI | queueing G/G/1 | 200 | 54,613 / 010fd2863c1e | 20 | rileym/gg1Sim(1★); davtran87/GG1-Analysis(0★); atamazian/gg1-sim(0★) |
+| G-EI6 | EI | factory physics | 200 | 57,222 / 2286e13cbe0b | 108 | malgaroshy-maker/factoryforge(61★); niviso/My-Factory(4★); mahdieslaminet/4G-5G-Mobile-Signal-Coverage-in-a-Factory(25★) |
+| G-RI1 | RI | infinite hows | 200 | 61,063 / 53fdc690b59f | 567 | dwyl/learn-aws-lambda(1046★); mrleolink/SimpleInfiniteCarousel(185★); renellc/Unity3D-InfinitelyScrollingScrollRect(40★)（均为噪音） |
+| G-RI2 | RI | debriefing facilitation | 200 | 58,593 / bb7188e78cf4 | 11 | etsy/DebriefingFacilitationGuide(255★,CC-BY-SA-4.0); DrDeathLabs/cybertabletop(13★); bigbighd604/DebriefingFacilitationGuideCN(0★) |
+| G-RI3 | RI | incident review howie | 200 | 55 / 119407a3b745 | 0 | — |
+| G-MI1 | MI | metacognitive efficiency | 200 | 61,658 / cc19c818ea2e | 10 | embodied-computation-group/metadpy(24★,GPL-3.0); DobyRahnev/sensory_noise_metacognitive_efficiency(2★,MIT); fcojaviermillar/dispositional-architecture-metacognitive-efficiency-abm(0★) |
+| G-MI2 | MI | HMeta-d | 200 | 15,500 / 577b85aef808 | 3 | metacoglab/HMeta-d(78★,MIT); Tomfersil/CpHMetaD_Tutorial(1★); kitdouble/Hmetad(0★) |
+| G-MI3 | MI | metadpy | 200 | 16,995 / 6456ad256078 | 3 | embodied-computation-group/metadpy(24★,GPL-3.0); LegrandNico/metadpy(0★,GPL-3.0); anducnguyen/metadpy_pyro(0★,Apache-2.0) |
+
+- GitHub 结论：EI 无 Kingman/VUT 专库，只有队列计算器/近似实现（VividCortex 11★、HankerZheng 27★）与 0–1★ G/G/1 仿真教学仓；RI 有 `etsy/DebriefingFacilitationGuide` 255★ CC-BY-SA-4.0 及 0★ 中文译版，Howie 指南在 PagerDuty 文档；MI 有 `metacoglab/HMeta-d` 78★ MIT、`embodied-computation-group/metadpy` 24★ GPL-3.0 与 hmetad R 包；本地仓三主题均无同题专节。
+
+## 深挖来源
+
+- **EI（Kingman/VUT 队列近似）**：E1 抽取 G/G/1 等待近似与 M/M/1 精确退化（`Lq=ρ²/(1−ρ)`，80% 利用率队内 3.2 人）；E6 给 `Wq≈(ρ/(1−ρ))×((Ca²+Cs²)/2)×ts` 与 M/M/1 表（ρ=.50/.80/.90/.95/.99 → L=1/4/9/19/99）并称 utilization trap；E4 给边界（稳定/单台或可聚合/ρ<1/有限矩/一致单位，约 ρ>0.65 最准；`te` 含故障/换型/返工/中断；ρ≥1 分母失效，过载队列按 Bc=μ−λ 线性增长；多台/有限缓冲/优先级/阻塞/批转移/返工回路/共享资源需专门近似或仿真；零变异能力失衡仍积压）；E3/E5 补充变异与 GI/G/1 插值背景；E2 给 G/G/1、G/G/m 近似框架。
+- **RI（Howie 八步 + Etsy 引导）**：R8/R9 给作者（Laura Maguire、Nora Jones、Vanessa Huerta Granda；Jeli→PagerDuty）、八步 Assign→Identify→Analyze→Interview→Calibrate→Meet→Report→Distribute、绩效公式 Error Reduction+Insight Generation、blame-aware 定义、校准文档为 interim findings 且会议只优先 2–5 个主题、action items meeting 与 learning review 分开、基础标签 `narrative`/`participant follow-up`；R1 给 Infinite Hows 四步（先请故事且不先回放数据刷新记忆→复述确认→标关键节点→逐节点重建所见/预期/选项/求助）与 Why 的单链/个人归因批判；R18/R19 给 Etsy 后勤（中立 facilitator 不直接卷入 + co-facilitator + note-taker；邀请时间线全员；时间线由最接近事件者先建；开场 HOW not WHY；descriptions not explanations）与两个成功指标（至少 1 人学到改变未来工作的事；至少一半愿再参加）；R11 为二手摘要仅作交叉参考。
+- **MI（meta-d′ / M-ratio）**：M1 给 meta-d′ 的最大似然定义、type-2 ROC 逻辑与 27 人数字（mean d′=1.78、meta-d′=1.37、t(26)=3.0, p=.006、mean ratio=.77、r=.68）；M2 区分 bias/sensitivity/efficiency，给 M-ratio 与 M-diff、d′ 很小时比值极端（用差值或 log）、phi/gamma/AUROC2 的偏差/表现混淆；M6/M16 给 HMeta-d（MATLAB/JAGS，MATLAB 须 JAGS 3.4.0，已被 hmetad 取代）；M7/M9/M15/M17 给 hmetad（R/brms/Stan、多层公式、M-ratio 默认 log link、`allow_negative_values=TRUE`、ordered transform、试次级/response-specific/meta-Δ、可辨识性与收敛诊断警告、Guggenmos 2021/Rausch 2026/Xue 2021）；M10–M12 给 metadpy（试次级 DataFrame、MLE `dprime/meta_d/m_ratio/m_diff`、PyMC NUTS、GPL-3.0）；M13 给 response-specific meta-d′ 与 UV-SDT 歧义。
+- 备查：E4 明确未给 ρ=0.8/0.9/0.95/0.99 的数值表，该组数字取自 E6；M1 图 3 注写 p=.009、正文写 p=.006，本留痕以正文 `t(26)=3.0, p=.006` 为准并保留原文差异。
+
+## 本轮独点（每模块 1 个，共 3 个）
+
+### r1644A（EI）Kingman/VUT 队列近似：等待≈变异×利用×服务时间，ρ→1 时等待爆炸
+- 一手来源：E1 https://www.informs-sim.org/wsc15papers/076.pdf ；E2 https://cs.wmich.edu/alfuqaha/spring17/cs6570/lectures/QueueingPart2-rev5.pdf ；E3 https://mgkay.github.io/ise754f26/1-introduction/1-intr-3.html ；E4 https://projectproduction.org/technical-conference/beyond-variability-designing-and-controlling-capital-project-production-systems/ ；E5 http://www.columbia.edu/~ww2040/interpolation_OR_1989.pdf ；E6 https://engineersuniverse.com/studios/industrial/queuing-theory-guide
+- 可用判据：稳定单队列/可聚合队列→用事件时间戳量 `ρ`、`Ca²=Var(到达间隔)/均值²`、`Ce²=Var(有效服务时间)/均值²`、`te`（含故障/换型/返工/中断）→算 `E[Wq]≈((Ca²+Ce²)/2)×(ρ/(1−ρ))×te`（M/M/1 时精确，ρ=.8 得 Lq=3.2/L=4）→先判断 ρ<1；若 ρ≥1 停止套公式，按 Bc=μ−λ 报线性积压并限流/加容量→先保 slack，再降到达/服务变异（限流、削峰、标准化、减故障/返工、WIP cap），最后加容量→只承诺均值，不承诺 p95；多服务台/有限缓冲/优先级/阻塞/返工回路/共享资源改用 G/G/m 修正或仿真；反模式＝把 ρ→1 当效率、用纯触摸时间、把 M/M/1 表套有限/优先级队列、忽略 burstiness。
+- 提升层：工具 / 工作流 / 可复用 Skill（容量-等待自检单）。
+- 触发词：Kingman、VUT equation、VUT 方程、G/G/1、G/G/m、utilization wall、利用率墙、ρ/(1−ρ)、SCV、Ca²、Ce²、有效过程时间、队列等待、Little's Law、排队论、容量规划。
+- 写法：reference 45 行；SKILL 版本 3.96.0→**3.97.0**（500 行）；压缩 r1638B 为单行路由（全文 `references/r1638B_PhiAccrual故障检测器.md` 已验证存在）；KB 追加 1 条路由。
+
+### r1644B（RI）Howie 八步事后调查与 Etsy 引导式复盘：校准文档前置、问 how 不问 why
+- 一手来源：R1 https://www.kitchensoap.com/2014/11/14/the-infinite-hows-or-the-dangers-of-the-five-whys/ ；R8 https://uploads-ssl.webflow.com/62b736053d21d0538c6fbcaf/62d45a62fc49d729baf5fa51_Howie-the-Post-Incident-Guide.pdf ；R9 https://www.jeli.io/howie/welcome ；R14/R17–R20 https://github.com/etsy/DebriefingFacilitationGuide ；R6 https://github.com/etsy/DebriefingFacilitationGuide
+- 可用判据：单一可核实机制用 §r831B 5 Whys；多主体/信息不全/重复事件用 Howie+Etsy→按严重度裁剪八步（Assign→Identify→Analyze→Interview→Calibrate→Meet→Report→Distribute）→会前把 calibration document（已看数据/访谈/初步主题，interim 非最终报告）发给参与者校正→会议只优先讨论 2–5 个主题→action items meeting 与 learning review 分开，只把候选行动先记 parking lot→开场声明 HOW not WHY；用 Infinite Hows 四步访谈（先请故事且不先回放数据刷新记忆→复述确认→标关键节点→逐节点重建当事人所见/预期/选项/求助）→Etsy 配置中立外部 facilitator + co-facilitator + note-taker，邀请时间线全员，时间线由最接近事件者先建；用两个成功指标验收（至少 1 人学到一件会改变未来工作的事 + 至少一半愿再参加）；反模式＝blame-aware 只当口号、会上日志突袭、修复项占满学习会、缺 note-taker、把 2–5 主题讨论变成 20 页逐字读稿。
+- 提升层：工具 / 工作流 / 可复用 Skill（事后调查与引导会 SOP）。
+- 触发词：Howie、How we got here、事后调查、Post-Incident Guide、Infinite Hows、Debriefing Facilitation Guide、Etsy 复盘、blame-aware、校准文档、calibration document、learning review、action items meeting、2–5 themes、问 how 不问 why、引导式复盘、事故访谈。
+- 写法：reference 49 行；SKILL 版本 2.70.0→**2.71.0**（499 行）；压缩 4 处单行路由间空白分隔（不删正文），r1642B 保留原条目；KB 追加 1 条路由。
+
+### r1644C（MI）meta-d′ 元认知效率：type-2 ROC 剥离任务表现，M-ratio=meta-d′/d′
+- 一手来源：M1 https://www.columbia.edu/~bsm2105/type2sdt/metad.pdf ；M2 https://www.frontiersin.org/articles/10.3389/fnhum.2014.00443/full ；M7 https://metacoglab.github.io/hmetad_tutorial/index.pdf ；M9 https://github.com/metacoglab/hmetad ；M10–M12 https://github.com/embodied-computation-group/metadpy ；M13 https://columbia.edu/~bsm2105/type2sdt/metad_rs.pdf
+- 可用判据：有逐试次二选一/多选辨别（或可判分回忆）+ 至少 2–3 级信心→算/报 `d′`、`c`（反应偏差）、`meta-d′`、`M-ratio=meta-d′/d′`（附区间；1=理想，0.7≈70% 效率、约 30% 证据在生成信心时丢失），必要时报 `M-diff`；`d′` 很小时比值不稳，用 M-diff 或 log 比值；样本小/比较组别用层级贝叶斯（hmetad 的 R/brms/Stan，或 metadpy 的 PyMC NUTS），查 Rhat/ESS；把「记得/选对」与「知道自己记得」分开验收——d′ 正常但 M-ratio 明显<1 时改反馈/校准/延迟判断/停止规则或加检索/核验，而非堆 prompt；反模式＝把平均信心高或一次自评当元认知效率、用 raw confidence–accuracy/phi/gamma 替代、忽略总体信心 bias、d′≈0 仍拿比值做组统计、把 meta-d′ 当意识或元认知的万能真值。
+- 提升层：工具 / 工作流 / 可复用 Skill（记忆评测双指标：d′ + M-ratio）。
+- 触发词：meta-d′、meta-d prime、meta_d、meta-d′/d′、M-ratio、M-diff、metacognitive efficiency、元认知效率、元认知灵敏度、type-2 SDT、type-2 ROC、信心校准、confidence accuracy、HMeta-d、hmetad、metadpy、meta-Δ、response-specific meta-d′。
+- 写法：reference 46 行；SKILL 版本 1.18.0→**1.19.0**（499 行）；压缩 r1639C 为单行路由（全文 `references/r1639C_靶向记忆再激活TMR.md` 已验证存在）；KB 追加 1 条路由。
+
+## 落盘清单
+
+- 新增：`engineering/ei-reliability/references/r1644A_KingmanVUT队列近似.md`；`meta/ri-retrospective/references/r1644B_Howie八步事后调查与Etsy引导式复盘.md`；`meta/mi-memory/references/r1644C_meta-d元认知效率M-ratio.md`。
+- 改动：EI `SKILL.md` 3.97.0/500 行、RI `SKILL.md` 2.71.0/499 行、MI `SKILL.md` 1.19.0/499 行（均正文 ≤500 行）；三 `references/knowledge-base.md` 各追加 1 条路由；`module-memory/EI|RI|MI/MEMORY.md` 各追加 3 条独点行。
+- 三张根表（脚本 `--fix` 同步）：`module-memory/00_技能分类总表.md`、`00_总目录_所有AI入口.md`、`00_做前预读_共学三方纪律.md`。
+- 留痕：本文件 `memory/co-learn/doubao/2026-12-27/2026-12-27_学习轮r1644_三轮实拉_EI_RI_MI_KingmanVUT与HowieEtsy复盘与meta-d元认知效率.md`。
+- 写前双键全部 0 命中；写入后新文件自然含新关键词，判重依据为写前扫描记录（`r1644_sources/dedup_before.txt` / `dedup_head_final.txt`）。
+
+## 收尾机检
+
+- `python3 _tools/skill_gap_audit.py`：126 个 SKILL.md，硬缺口 **0** · 软告警 **0**，通过（frontmatter / name / description / 本地引用 / 重复标题 / KB 同步）。
+- `python3 _tools/module_classify.py --check`：十三模块分类一致（13 模块主标签 **126** / 全库 **126**），通过；已先 `--fix` 重生成 `module-memory/00_技能分类总表.md`。
+- `python3 _tools/verify_skill_index.py`：磁盘 126 技能；§3/§4/附录C 集合/版本/互账均 0 差异；8 类归档、description 非空、旧路径扫描全部通过；已先 `--fix` 同步 `00_总目录_所有AI入口.md`、`00_做前预读_共学三方纪律.md`。
+- 附加：提交前跑 `two_layer_audit.py --staged` 与 `git diff --cached --check`；本轮只精确暂存本轮文件；push 仅试 1 次，失败即生成 `r1644.patch` 与 `r1644_record.md`，待本机实例/WB 并入。
diff --git a/meta/mi-memory/SKILL.md b/meta/mi-memory/SKILL.md
index 0c4badc..a0cb918 100644
--- a/meta/mi-memory/SKILL.md
+++ b/meta/mi-memory/SKILL.md
@@ -1,7 +1,7 @@
 ---
 name: mi-memory
 description: 治理长期记忆（MEMORY.md 与模块记忆）的分层、容量、检索权衡、隐私不入、按来源级联删除与评测。适用：写入/整理/检索/清理长期记忆，处理记错了或记忆膨胀。不适用：跨代理日常收发交接（转 agent-guild）或技能去重（转 knowledge-governance）。
-version: 1.18.0
+version: 1.19.0
 module: MI
 modules: MI,AI
 ---
@@ -484,14 +484,16 @@ modules: MI,AI
 
 ## r1637C · 情绪消退偏差 Fading Affect Bias（全文见 `references/r1637C_情绪消退偏差FadingAffectBias.md`，本行仅留路由）
 
-## r1639C · 靶向记忆再激活 TMR：睡眠中重放线索以选择性巩固记忆（MI · 2026-12-27 实拉，5 独立域一手；全文 `references/r1639C_靶向记忆再激活TMR.md`）
-- 独点1：TMR 范式=学习时记忆项配声音/气味线索，NREM（N2/SWS）中只重放部分线索，比较 cued vs uncued 延迟后测；需 PSG/EEG 确认睡眠阶段；机制假说为睡眠慢振荡/纺锤波/涟漪协调下的线索触发再激活
-- 独点2：Hu 2020 元分析 91 实验/212 效应量/N=2,004：整体 g=0.29，N2 .32/SWS .27，REM/清醒无效；I²=71%，发表偏倚校正后 g=.18/.13；Wick & Rasch 2023 34 人词汇任务无显著差异；SO up-state/纺锤波不应期时序未定论；复杂竞争项目可反受损害
-- 独点3：判据=核线索配对+仅重放部分线索+PSG/EEG+延迟后测；报效应量/CI/异质性/偏倚校正/负结果；结论只说小到中等且复现不稳，不支持自行睡眠播音频；AI 记忆借鉴=有线索的离线选择性重放+延迟测验，不用“AI 睡眠”类比当证据
-- 来源标注（2026-12-27）：https://pmc.ncbi.nlm.nih.gov/articles/PMC7144680/；https://pmc.ncbi.nlm.nih.gov/articles/PMC11018807/；https://pmc.ncbi.nlm.nih.gov/articles/PMC10547374/；https://pmc.ncbi.nlm.nih.gov/articles/PMC7983127/；https://pmc.ncbi.nlm.nih.gov/articles/PMC10429120/；https://github.com/nathanww/home-tmr；https://github.com/Frederik-D-Weber/cosleep ｜ 判重双键全库 `targeted memory reactivation`/`靶向记忆再激活` 0 命中；GitHub 同类 20 仓；豆包自留地 0 落地
+## r1639C · 靶向记忆再激活 TMR（全文 `references/r1639C_靶向记忆再激活TMR.md`，本行仅留路由）
 
 ## r1642C · 动作记忆效应 Enactment Effect：执行动作优于阅读，但「做>看」取决于设计与测验（MI · 2026-12-27 实拉，5 站实拉；全文 `references/r1642C_动作记忆效应EnactmentEffect.md`）
 - 独点1：enactment effect=亲自执行动作短语（SPT）优于阅读（VT）/观察（EPT）/想象（IT）；Roberts 等 2022 元分析 145 行为研究/443 效应/7 神经影像/31 患者：总体 g=1.06（95%CI 0.93–1.18），经典 SPT vs VT g=1.23（1.09–1.36）；within g=1.27 vs between g=0.79，SPT vs EPT g=0.51、vs IT g=0.54，均显著低于 VT；Egger sandwich B=1.11/SE=.30/p<.001 提示发表偏倚。
 - 独点2：边界与自评盲区：SPT vs EPT 在再认常有效应，自由回忆看混列 vs 纯列，复杂动作序列未必优于观察；2025 动态连续动作视频报告 SPT 编码优于 EPT 但编码×再认方式有交互；Mulligan 2022 发现 SPT 的 JOL 分辨率显著低于 EPT/VT、与零无显著差异，逐项 JOL 还会削弱 enactment 效应（不能拿信心当记忆证据）。
 - 独点3：判据＝执行/观察/阅读/想象分账存（actor/action/object/context/outcome/time/source）；技能类保留执行轨迹、参数与结果并优先重放；按最终任务（再认/混合/简单短语 vs 纯列自由回忆/复杂序列）做小规模延迟测验；验收用延迟回忆/实际执行而非自评信心；未执行只标 proposed；反模式＝把 learning by doing 当无条件定律、把观察混进「我做过」。
 - 来源标注（2026-12-27）：https://bradyrtroberts.ca/uploads/Roberts%20et%20al.,%202022.pdf；https://pmc.ncbi.nlm.nih.gov/articles/PMC4681778/；https://www.danielhorschler.com/docs/MulliganEtAl-2022-Metamemory.pdf；https://uwaterloo.ca/news/arts-research/actions-speak-louder-words-when-it-comes-memory；https://pmc.ncbi.nlm.nih.gov/articles/PMC12350561/ ｜ 判重双键 `enactment effect`/`动作记忆效应` 0 命中；提升层：工作流/可复用 Skill；触发词：enactment effect、subject-performed task、SPT、EPT、VT、action memory、动作记忆效应、执行动作记忆、learning by doing、JOL。
+
+## r1644C · meta-d′ 元认知效率：type-2 ROC 剥离任务表现，M-ratio=meta-d′/d′（MI · 2026-12-27 实拉，7 站一手 + GitHub 同类；全文 `references/r1644C_meta-d元认知效率M-ratio.md`）
+- 独点1：meta-d′＝与观察到的 type-2 ROC（信心区分自身对/错）最大似然拟合的“理想 type-1 SDT 观察者”的 d′；与 d′ 同尺度，理想时 meta-d′=d′；M-ratio=meta-d′/d′（1=理想，0.7≈70% 效率、约 30% 证据在生成信心时丢失）；d′ 很小时比值不稳，改用 M-diff=meta-d′−d′ 或 log 比值；原始 confidence–accuracy 相关/phi/gamma 受总体信心 bias 污染，一次自评拆不开 bias/sensitivity/efficiency。
+- 独点2：Maniscalco & Lau 2012 的 27 人空间 2IFC：平均 d′=1.78、meta-d′=1.37（t(26)=3.0, p=.006）、平均 M-ratio=.77、d′–meta-d′ r=.68；HMeta-d（MATLAB/JAGS，须 JAGS 3.4.0）已 deprecated；推荐 hmetad（R/brms/Stan，多层+试次级+response-specific+meta-Δ，M-ratio 默认 log link 保证非负）；Python 用 metadpy（MLE+PyMC NUTS）；注意模型可辨识性/收敛诊断警告。
+- 独点3：判据＝必须试次级正确性+至少 2–3 级信心；先报 d′/c 再报 meta-d′/M-ratio（附区间），d′≈0 时不拿比值做组统计；小样本用层级贝叶斯并查 Rhat/ESS；反模式＝拿平均信心或一次自评当元认知、忽略 bias、把 meta-d′ 当意识真值；AI 记忆评测分开验收“记得”与“知道自己记得”，M-ratio 低时加检索/核验而非堆 prompt。
+- 来源标注（2026-12-27）：https://www.columbia.edu/~bsm2105/type2sdt/metad.pdf；https://www.frontiersin.org/articles/10.3389/fnhum.2014.00443/full；https://metacoglab.github.io/hmetad_tutorial/index.pdf；https://github.com/metacoglab/hmetad；https://github.com/embodied-computation-group/metadpy ｜ 判重双键 `metacognitive efficiency`/`HMeta-d` 均 0 命中；提升层：工具/工作流/可复用 Skill；触发词：meta-d′、M-ratio、M-diff、metacognitive efficiency、元认知效率、type-2 ROC、HMeta-d、hmetad、metadpy、meta-Δ。
diff --git a/meta/mi-memory/references/knowledge-base.md b/meta/mi-memory/references/knowledge-base.md
index 8d3fdb7..b396881 100644
--- a/meta/mi-memory/references/knowledge-base.md
+++ b/meta/mi-memory/references/knowledge-base.md
@@ -31,3 +31,4 @@ SKILL.md 的 `## rNNN 下沉条目` 索引指向本文件的 `## §rNNN` 小节
 ## r1639C · 靶向记忆再激活 TMR：睡眠中重放线索以选择性巩固记忆（正文见 `references/r1639C_靶向记忆再激活TMR.md`；零丢失，保留路由不掉链）
 
 ## r1642C · 动作记忆效应 Enactment Effect（正文见 `references/r1642C_动作记忆效应EnactmentEffect.md`；零丢失，保留路由不掉链）
+## r1644C · meta-d′ 元认知效率：type-2 ROC 剥离任务表现，M-ratio=meta-d′/d′（正文见 `references/r1644C_meta-d元认知效率M-ratio.md`；零丢失，保留路由不掉链）
diff --git "a/meta/mi-memory/references/r1644C_meta-d\345\205\203\350\256\244\347\237\245\346\225\210\347\216\207M-ratio.md" "b/meta/mi-memory/references/r1644C_meta-d\345\205\203\350\256\244\347\237\245\346\225\210\347\216\207M-ratio.md"
new file mode 100644
index 0000000..687b435
--- /dev/null
+++ "b/meta/mi-memory/references/r1644C_meta-d\345\205\203\350\256\244\347\237\245\346\225\210\347\216\207M-ratio.md"
@@ -0,0 +1,46 @@
+# r1644C · meta-d′ 元认知效率：用 type-2 ROC 剥离任务表现，量出信心相对正确率的灵敏度（MI · 2026-12-27 实拉）
+
+> 模块标签：MI｜类别：meta/mi-memory｜定位：Maniscalco & Lau（2012, 2014）的 meta-d′ 模型与 Fleming & Lau（2014）的元认知效率 M-ratio；把「信心能否区分自己答对/答错」从任务正确率（d′）、总体信心倾向（bias）中剥离出来，是比原始 confidence–accuracy 相关更干净的元认知指标。
+> 相邻分工：§r835C 管 JOL/FOK 等前瞻性自评（学习时的预测）；§r1642C 管动作记忆效应；本条管**逐试次正确/错误 + 信心评分的事后 type-2 SDT 指标**，不把「高信心」直接等同于「懂」。
+
+## 一、构念与公式
+
+- **三级分离（M2）**：元认知 **bias** = 总体信心水平（与任务表现无关）；**sensitivity** = 信心区分正确/错误 trial 的能力；**efficiency** = 给定任务表现水平下的元认知灵敏度（相对量）。三个概念可独立变化：一个人可以「整体信心很高」但「信心与正确率几乎无关」。
+- **meta-d′ 定义（M1）**：只取一轮辨别的 confidence rating，构造 type-2 ROC（横轴：错误且高信心中被误报的比例；纵轴：正确且高信心中命中比例；多个信心等级形成多个点）；`meta-d′` 是**与观察到的 type-2 ROC 最大似然拟合的「理想 type-1 SDT 观察者」所具有的 d′**。理想观察者 `meta-d′=d′`；`meta-d′<d′` 表示信心没有把 type-1 证据用满。
+- **M-ratio 与 M-diff（M2）**：`M-ratio = meta-d′/d′`，1=理想，0.7 表示 70% 元认知效率（约 30% 可用于判断的感觉证据在生成信心时丢失）；`M-diff = meta-d′−d′`。当 `d′` 很小的时候，原始比值会出现极端值并伤及组统计功效，此时用 M-diff 或对 M-ratio 取 log（M2 原文建议）。
+- **为何不用简单相关（M2）**：Pearson/phi/gamma 混淆信心偏差（bias，爱打高分的人）；直接算 type-2 d′ 又错在假定正确/错误 trial 的内部信号等方差且高斯（M2 引 Galvin 等证明 type-2 分布不等方差、非高斯）。AUROC2 去偏但仍受任务表现 d′ 影响；meta-d′ 把 d′ 放在同一尺度上比较，因此能分离「效率」。
+- **试次级信息是硬门槛（M1；M2）**：必须保留每个 trial 的刺激/反应/正确性/信心等级；仅有总正确率 + 平均信心（或一次性自评）无法拆 bias/sensitivity/efficiency（M2）。meta-d′ 只估计「元认知灵敏度」，不能区分「试次级信心标准波动」与「信心所用的证据有额外噪声」；也不能把 meta-d′ 当意识/主观体验的直接读数（M2 末尾提醒）。
+
+## 二、实证数字与估计器现状
+
+- **原始实证（M1）**：27 名被试空间 2IFC 任务；平均 `d′=1.78`、平均 `meta-d′=1.37`，配对 t(26)=3.0，p=.006；平均 `meta-d′/d′=0.77`；d′ 与 meta-d′ 相关 r=.68（p=.0001）。也就是说即便实验室简单辨别任务，平均也只用到约 77% 可得证据——高信心不等于高效率。
+- **HMeta-d（M5/M6）**：Fleming 2017 的 MATLAB/JAGS 层级贝叶斯工具箱（`fit_meta_d_mcmc` / `fit_meta_d_mcmc_group`），在心理实验常见小样本上比单被试拟合更可靠；**已标记 deprecated**，官方建议改用 R 包 hmetad；MATLAB matjags 与 JAGS 4.x 不兼容，MATLAB 需 JAGS 3.4.0（R rjags 下可用 JAGS 4.x）。
+- **hmetad（M7/M9/M15/M16/M17，当前推荐）**：R 包，基于 brms 自定义 family + Stan；公式语法可写多层/复杂设计（如 `N ~ condition + (condition | participant)`）；支持 trial-level 预测变量、response-specific meta-d′、替代信号分布、以及 meta-Δ（表现校正的元认知偏差，O’Neill et al. 2026）；默认把 M-ratio 建模为**对数链接**以约束 `0≤M≤∞`（`allow_negative_values=TRUE` 改用恒等链接可放宽），type-2 criteria 用 positive ordered transform；Stan 的诊断比旧实现完善。
+- **Python 替代 metadpy（M10–M12）**：输入为试次级 DataFrame（`Stimuli`、`Responses`、`Accuracy`、`Confidence`，`nTrial` 可选；正确性可从刺激/反应推出）；`metadpy.mle.metad` 返回 `dprime, meta_d, m_ratio, m_diff`，另有基于 PyMC≥5/PyTensor 的层级 NUTS 估计；README 示例模拟 200 trials、d=1、c=0、meta-d=1.5、4 级信心；GPL-3.0。
+- **模型警报（M7 引言；M13）**：hmetad 论文明确引用 Guggenmos 2021、Rausch et al. 2026、Xue et al. 2021，提醒「meta-d′ 能分离元认知因素」这一假设并非自动成立；绝对 vs 相对 criterion 模型（`meta-c=c` vs 相对固定）选择会影响拟合，Rausch 2026 认为不能随意选；response-specific meta-d′ 与 UV-SDT 可互相生成对方典型数据，ROC 解释需谨慎（M13）。旧实现收敛诊断有限、只支持简单设计（M7）。
+
+## 三、可用判据与反模式
+
+1. **什么时候值得算**：任务是可重复的二选一/多选辨别或回忆，逐试次记录正确性 + 信心（至少 2–3 个信心等级），且想回答「信心是否真的跟踪正确/错误」而非「大家普遍多有信心」。样本小或要比较组/条件时优先用层级贝叶斯（hmetad/hmetad 或 metadpy 的 hmetad，不要只用逐被试 MLE）。
+2. **报告顺序**：先报 `d′`（任务表现）与 `c`（反应偏差）→ 再报 `meta-d′`、`M-ratio`（附区间）、必要时 `M-diff`；d′ 接近 0 时不要拿 M-ratio 做组统计，改用 M-diff/log 比值或先把任务难度调到可测区；附 Rhat/ESS/后验密度图，样本/分级数只够拟合时不要硬跑复杂层级模型。
+3. **验收判据**：若 `meta-d′≈d′` 且 M-ratio≈1，说明信心几乎用满当前证据，接下来的改进应放在任务/记忆本身；若 d′ 正常但 M-ratio 明显<1，说明「记得/选对」与「知道自己选对」脱节，改反馈/校准/延迟判断/停止规则比继续加知识更有效；若总体信心高但 M-ratio 低，就是「自信但不准」，不能以自评信心当记忆可靠性。
+4. **反模式**：用「平均信心很高」当作会做；用一次自评/问卷代替试次级 meta-d′；用 raw confidence–accuracy 相关或 gamma/phi 替代；忽略 d′/bias 就直接比较两组的 M-ratio；在 d′ 很小的条件下迷信比值；把 meta-d′ 当意识或元认知的万能真值（存在模型假设与可辨识性争议）；样本量不足且不报收敛诊断。
+5. **AI 记忆评测迁移**：构造可判分的回忆/检索试次（问题唯一答案，模型给信心 1–4 或概率桶）；同批试次计算 d′、c、meta-d′、M-ratio（可用 metadpy 的 MLE 做小规模自检，样本充足再用层级模型），至少看 M-diff 的 bootstrap/贝叶斯区间；把「记住事实」与「知道自己记得」分开验收；不要把「模型口头说很确定」当作已校准，改用 M-ratio 低就加检索/核验/降置信，而不是继续堆 prompt。
+
+## 四、来源（2026-12-27 实拉，M1/M2/M5–M7/M9–M13/M15–M17 均 HTTP 200；M7 首抓超时后 curl 重试成功）
+
+- M1 Maniscalco & Lau, *A signal detection theoretic approach for estimating metacognitive sensitivity from confidence ratings*, Consciousness and Cognition 21 (2012) 422–430（PDF，350,784B；meta-d′ 定义、type-2 ROC、27 人数字 1.78/1.37/.77）：https://www.columbia.edu/~bsm2105/type2sdt/metad.pdf
+- M2 Fleming & Lau, *How to measure metacognition*, Frontiers in Human Neuroscience 8:443 (2014)（HTML，795,578B；bias/sensitivity/efficiency、M-ratio/M-diff/log、phi/gamma/AUROC2 的混淆）：https://www.frontiersin.org/articles/10.3389/fnhum.2014.00443/full
+- M5/M6 Fleming, *HMeta-d*（GitHub 78★ MIT；README 4,385B 明示 deprecated、MATLAB/JAGS 3.4.0 兼容）：https://github.com/smfleming/HMeta-d
+- M7 O’Neill & Fleming, *Quantifying metacognition with the hmetad package in R*（PDF，2,164,011B；M-ratio 对数链接、ordered transform、meta-Δ、Guggenmos/Rausch/Xue 警告）：https://metacoglab.github.io/hmetad_tutorial/index.pdf
+- M9/M15/M16/M17 `metacoglab/hmetad`（GitHub；parameterization/history/index 页面，M-ratio 约束与 brms/Stan 历史）：https://github.com/metacoglab/hmetad
+- M10–M12 `metadpy`（文档 50,571B + 仓库 320,481B GPL-3.0 + README 11,823B；Python MLE/PyMC NUTS、`dprime/meta_d/m_ratio/m_diff`）：https://www.the-ecg.org/metadpy/ ｜ https://github.com/embodied-computation-group/metadpy
+- M13 Maniscalco & Lau（2014 章节），*Signal Detection Theory Analysis of Type 1 and Type 2 Data: Meta-d′, Response-Specific Meta-d′, and the Unequal Variance SDT Model*（PDF，1,158,541B）：https://columbia.edu/~bsm2105/type2sdt/metad_rs.pdf
+- GitHub API 检索（2026-12-27）：`metacognitive efficiency` 10 仓（metadpy 24★ GPL-3.0 居首；DobyRahnev/sensory_noise_metacognitive_efficiency 2★ MIT）；`HMeta-d` 3 仓（metacoglab/HMeta-d 78★ MIT、CpHMetaD_Tutorial 1★、kitdouble/Hmetad 0★）；`metadpy` 3 仓（24★/0★/0★）。记录见 `r1644_sources/gh_search.tsv`。
+- 失败/弃用：M3/M4 OUP 论文页 403、M8 cran.r-universe 403、M14 PubMed 203；均未采信，核心证据取 M1/M2 与官方 README/教程 PDF。
+
+## 五、判重与落地
+
+- 写前全库（7,988 个文本文件；近 3 日豆包/WB 留痕）双键 `metacognitive efficiency`＝0、`HMeta-d`＝0；旁查 `meta-d'`/`meta-d′`＝0、`元认知效率`＝0；`meta-d` 无撇号 10 命中均为 meta-data/meta-discourse 等无关词（`meta_d` 5 命中为 meta_data/变量名），不构成同题。MI 方向已有 §r835C JOL/FOK 与 §r1642C 动作记忆自评盲区，无 meta-d′/M-ratio 条目。
+- 外部 GitHub：`metacognitive efficiency` 10 仓（metadpy 24★、sensory_noise_metacognitive_efficiency 2★）、`HMeta-d` 3 仓（metacoglab/HMeta-d 78★ MIT）、`metadpy` 3 仓；无与仓库内容重合的本地 skill。实现推荐 hmetad（R/Stan）；Python 端用 metadpy；旧 HMeta-d 仅作复现。
+- **提升层**：工具（M-ratio/meta-d′ 计算与报告）/ 工作流（记忆评测双指标：d′ + M-ratio）/ 可复用 Skill。**触发词**：meta-d′、meta-d prime、meta_d、meta-d′/d′、M-ratio、M-diff、metacognitive efficiency、元认知效率、元认知灵敏度、type-2 SDT、type-2 ROC、信心校准、confidence accuracy、HMeta-d、hmetad、metadpy、meta-Δ、response-specific meta-d′。
diff --git a/meta/ri-retrospective/SKILL.md b/meta/ri-retrospective/SKILL.md
index 64260ff..7b7b329 100644
--- a/meta/ri-retrospective/SKILL.md
+++ b/meta/ri-retrospective/SKILL.md
@@ -3,7 +3,7 @@ name: ri-retrospective
 description: 在任务完成或失败后做经验复盘：预期与实际对照、根因分析、跨事故聚合并提议规则/工作流改进（未授权不改核心）。适用：事后总结、教训沉淀或反复踩坑治理。不适用：正在报错的实时调试（转 wb-debug-loop）或技能库容量治理（转 knowledge-governance）。
 module: RI
 modules: RI,EI
-version: 2.70.0
+version: 2.71.0
 ---
 
 # RI · 经验复盘与持续改进（Reflection Intelligence）
@@ -483,15 +483,17 @@ Trio 三要素（事件/对象/变更代理）AND 门串成树，从最后正常
 ## r1626B · 错误管理培训 EMT：主动探索＋明确错误鼓励＋元认知反思，把犯错变成可迁移经验（RI · 2026-12-26 实拉，≥5 独立域一手；全文 `references/r1626B_错误管理培训EMT.md`）
 
 ## r1632C · 最显著变化 Most Significant Change（MSC）：用故事收集变化，把「为什么选它」当数据（全文 `references/r1632C_最显著变化MSC.md`，本行仅留路由）
-
 ## r1634C · 病死率与死亡率讨论会 M&M Conference（全文见 `references/r1634C_病死率与死亡率讨论会MM.md`，本行仅留路由）
-
 ## r1636C · 热复盘与冷复盘 Hot / Cold Debriefing（全文见 `references/r1636C_热复盘与冷复盘HotColdDebriefing.md`，本行仅留路由）
-
 ## r1638C · PEARLS 医疗模拟复盘（全文见 `references/r1638C_PEARLS医疗模拟复盘.md`，本行仅留路由）
-
 ## r1642B · 重大事件审核 SEA：七阶段团队学习与「学习事件分析」的证据边界（RI · 2026-12-27 实拉，7 站实拉；全文 `references/r1642B_重大事件审核SEA.md`）
 - 独点1：SEA/LEA=对单个重大事件做结构化团队回顾（含伤害/险兆/良好照护），NES/NPSA 七阶段：识别排序→收集事实→主持团队会→分析事件→商定实施监测改变→写报告→报告分享复核；PAcE 人因分析（人-活动-环境），全员含非临床、非追责；并非所有事件都需 SEA，未做内部 SEA 的应进入患者安全事件报告（S1/S6/S7）。
 - 独点2：证据边界＝Bowie 2008 综述 27 项研究：改善沟通/团队/认知且有情绪共鸣，但可靠性因缺稳健标准方法受质疑、对医疗质量影响证据严重不足（期望与证据「chasm」）；可作团队教育工具、不宜当严重/复杂安全事件可靠调查；191 份 SEA 中 286 提交 33% 判不合格，95.3% 有学习点但常非特异，80.1% 有行动，非医疗人员参与伤害事件改变更少（S10/S4）。
 - 独点3：判据＝30–60 分钟、定期+临时会议、全体临床/行政可提名、结构化 contributory factors/PAcE、报告至少含事件/因素/学习/行动/行动落实、下次会先复核上次 action、行动有编号+负责人+时限（Delphi 15 条，10/24=37.5% 完成）；反模式＝把 SEA 当严重事件唯一根因调查、医疗主导、只选负面事件、只报开会次数。
 - 来源标注（2026-12-27）：https://learn.nes.nhs.scot/66567；https://pmc.ncbi.nlm.nih.gov/articles/PMC12258299/；https://pmc.ncbi.nlm.nih.gov/articles/PMC2744665/；https://gmpcb.org.uk/general-practice/gp-excellence/resources/significant-event-audit-guidance-primary-care-teams/；https://gmpcb.org.uk/wp-content/uploads/RCGP-Report-and-Learn-Patient-Safety-Guide.pdf ｜ 判重双键 `significant event audit`/`重大事件审核` 0 命中；提升层：工作流/可复用 Skill；触发词：significant event audit、significant event analysis、SEA、learning event analysis、LEA、重大事件审核、重大事件分析、PAcE、contributory factors。
+
+## r1644B · Howie 八步事后调查与 Etsy 引导式复盘：校准文档前置、问 how 不问 why（RI · 2026-12-27 实拉，8 站一手 + GitHub 同类；全文 `references/r1644B_Howie八步事后调查与Etsy引导式复盘.md`）
+- 独点1：Howie（Maguire/Jones/Huerta Granda，Jeli→PagerDuty）= `Assign→Identify→Analyze→Interview→Calibrate→Meet→Report→Distribute` 八步工具箱，可按严重度/成熟度裁剪；`Performance Improvement = Error Reduction + Insight Generation`；blame-aware 替代 blameless；会前把 calibration document（interim findings，含已审数据/访谈对象/初步主题）发给参与者校正；会中只优先讨论 2–5 个主题（正文可 20 页）；action items meeting 与 learning review 分离，先学习再定行动；基础标签仅 `narrative` / `participant follow-up`。
+- 独点2：Allspaw《The Infinite Hows》四步访谈＝先请故事且不先回放记录“刷新记忆”→复述确认→标关键节点→逐节点重建当事人当时所见/预期/选项/求助；Etsy 指南＝中立外部 facilitator + co-facilitator + note-taker、邀请时间线上所有人、时间线由最接近事件者建、开场声明 HOW not WHY、追求 descriptions 非 explanations；成功指标＝至少 1 人学到一件会改变未来工作的事 + 至少一半参与者愿再参加。
+- 独点3：判据＝单一可核实机制用 §r831B 5 Whys，多主体/信息不全/重复事件用 Howie+Etsy；小事件可合并访谈/校准/会议但保留会前时间线+邀请全员+开场规则+2–5 主题+行动分账；反模式＝blame-aware 只当口号、会上拿日志突袭、让修复项占满学习会、缺 note-taker；AI 任务按调用时间线重建关键节点并分账学习/修复。
+- 来源标注（2026-12-27）：https://www.kitchensoap.com/2014/11/14/the-infinite-hows-or-the-dangers-of-the-five-whys/；https://uploads-ssl.webflow.com/62b736053d21d0538c6fbcaf/62d45a62fc49d729baf5fa51_Howie-the-Post-Incident-Guide.pdf；https://www.jeli.io/howie/welcome；https://github.com/etsy/DebriefingFacilitationGuide ｜ 判重双键 `Howie guide`/`debriefing facilitation guide` 均 0 命中；提升层：工具/工作流/可复用 Skill；触发词：Howie、How we got here、Infinite Hows、Debriefing Facilitation Guide、Etsy 复盘、blame-aware、calibration document、2–5 themes、learning review、action items meeting、引导式复盘。
diff --git a/meta/ri-retrospective/references/knowledge-base.md b/meta/ri-retrospective/references/knowledge-base.md
index 8207092..25bc445 100644
--- a/meta/ri-retrospective/references/knowledge-base.md
+++ b/meta/ri-retrospective/references/knowledge-base.md
@@ -25,3 +25,4 @@
 ## r1638C · PEARLS 医疗模拟复盘（正文见 `references/r1638C_PEARLS医疗模拟复盘.md`；零丢失，保留路由不掉链）
 
 ## r1642B · 重大事件审核 SEA（正文见 `references/r1642B_重大事件审核SEA.md`；零丢失，保留路由不掉链）
+## r1644B · Howie 八步事后调查与 Etsy 引导式复盘：校准文档前置、问 how 不问 why（正文见 `references/r1644B_Howie八步事后调查与Etsy引导式复盘.md`；零丢失，保留路由不掉链）
diff --git "a/meta/ri-retrospective/references/r1644B_Howie\345\205\253\346\255\245\344\272\213\345\220\216\350\260\203\346\237\245\344\270\216Etsy\345\274\225\345\257\274\345\274\217\345\244\215\347\233\230.md" "b/meta/ri-retrospective/references/r1644B_Howie\345\205\253\346\255\245\344\272\213\345\220\216\350\260\203\346\237\245\344\270\216Etsy\345\274\225\345\257\274\345\274\217\345\244\215\347\233\230.md"
new file mode 100644
index 0000000..41e2aff
--- /dev/null
+++ "b/meta/ri-retrospective/references/r1644B_Howie\345\205\253\346\255\245\344\272\213\345\220\216\350\260\203\346\237\245\344\270\216Etsy\345\274\225\345\257\274\345\274\217\345\244\215\347\233\230.md"
@@ -0,0 +1,49 @@
+# r1644B · Howie 八步事后调查与 Etsy 引导式复盘：用「如何」叙事替代「为何」审判（RI · 2026-12-27 实拉）
+
+> 模块标签：RI｜类别：meta/ri-retrospective｜定位：Howie（Maguire/Jones/Huerta Granda，Jeli→PagerDuty，2021）给事后调查的 8 步工作流与校准文档/行动会分工；Allspaw《The Infinite Hows》与 Etsy《Debriefing Facilitation Guide》（2016）给「问 how 不问 why」的访谈与会议引导法。
+> 相邻分工：§r831B 5 Whys 在**单链机制可核实**时仍可用；§r1581B 无责复盘管 Just Culture/语言；§r1642B SEA 管重大事件团队学习；SKILL 末尾旧路由已有一行「blame-aware/what-how」提示。本条专管 **Howie 8 步闭环 + 校准文档 + 引导式会议操作规程**，不重复旧条的目的论。
+
+## 一、Howie 八步：把「学习」与「整改」分开
+
+- **八步主干（R8；R9）**：`Assign 指派 → Identify 识别数据 → Analyze 分析 → Interview 访谈 → Calibrate 校准文档 → Meet 学习评审会 → Report 写「How we got here」报告 → Distribute 分发并整合行动`。Howie 是 “how we got here process” 的缩写；作者明说它是**工具箱而非硬性清单**，可按事件严重度、组织成熟度和调查员经验裁剪（R9：flexible toolbox；R8 Appendix A 可调）。
+- **绩效公式（R9）**：`Performance Improvement = Error Reduction + Insight Generation`。行业过度看重 MTTR 等 error reduction 指标，忽略 insight generation；Howie 把「生成洞见」当成与「减少错误」并列的产出，否则调查只剩修 ticket。
+- **blame-aware 替代 blameless（R8 §Opening；R9 Glossary）**：作者认为 “blameless” 太理想化，改为 blame-aware：承认人都在约束下工作、承认我们容易指责并点名，然后越过它继续学习；不把「无责」当口号，也不假装组织没有责任结构。
+- **校准文档（calibration document，R8 L1288–1342）**：会前由调查员把已看数据、访谈摘要、初步主题写成** interim 文档**（不是最终报告）发给参与者校正/补充，目的在避免会上突袭式对质并让讨论更快进入深水区；文档可长，但会议只优先讨论**前 2–5 个主题**（R8 L1342、L1586：even if the calibration document goes through 20 pages, discuss top 2–5 themes）。
+- **行动项另开会（R8 L1772–1810；R8 L2411–2435）**：把学习评审与 action items/countermeasures meeting 拆开；理由：早期看起来紧迫的修复项，在完整时间线展开后可能变成伪命题；学习会只记录候选 action（parking lot），另会再评估「是否值得做/谁负责/何时完成」。报告里的 action items 仍要写回并分发，但不要用行动清单取代学习。
+- **时间线标签（R8 L573–618）**：调查员读访谈 transcript 后给关键事件打标签建时间线；基础标签只有两个——`narrative`（进入故事/时间线）与 `participant follow-up`（需补访的人）；其他标签可按组织自定义（如 detection/diagnosis/repair/hypothesis/communication/mitigation），先少后多，别把标签体系做成负担。
+- **报告与分发（R8 L1930–1966）**：最终报告以「我们是如何走到这里的」叙事为主，附校准反馈与行动项；分发不是发个 PDF 完事，要收集反馈、追踪行动项并把学习沉淀到后续调查/培训。
+
+## 二、Infinite Hows 与 Etsy 引导会：具体怎么问
+
+- **为何不用「Why」（R1）**：五为什么是线性/还原论，根因是**问到哪里停止是自己选的**（Leveson/Dekker 引文）；「为什么」容易滑向「人应该更小心/人的错误」，让调查停在个人属性上；「如何」才邀请叙事（narrative/story）并还原多个必要条件（R1 L157–160、L245–275）。
+- **Infinite Hows 四步访谈（R1 L157–160）**：① 先请对方讲自己的故事，**不要先回放数据/记录去“刷新记忆”**；② 把故事复述给对方确认；③ 标出关键节点（critical junctures）；④ 在每个节点逐步重建“当时世界在当事人眼里是什么样”：看到/没看到哪些线索、当时知道什么、预期如何发展、以为有哪些选项、如何求助、心理状态与心智模型（R1 L166–190；Klein 问题清单）。
+- **Etsy 提问矩阵（R19）**：对方说观察→问**线索**（你看到/听到/闻到什么让你觉得不对劲）；说判断→问**如何知道/何时注意/什么提示**；说决定→问**考虑过哪些选项/过去做过没**；说“我知道”→问**怎么知道/谁告诉你的/以前见过吗**；说心理状态→问**当时还有什么外部因素**；说“通常都这样”→问**平常工作是什么样/总这样吗**；说行动→问**当时还有别的做法吗/受了什么压力**；说求助→问**是什么让你在那个时点、找那个团队求助**。目标是**描述（descriptions）而非解释（explanations）**；解释常是防御性的、会赶走学习（R19）。
+- **会前与会中后勤（R18 L38–50、L103–194）**：① **不要独自引导**：理想配置 neutral facilitator（最好不直接卷入事件）+ co-facilitator + 专职 note-taker；② 邀请**时间线上被提到的所有人**，每个相关团队至少一名代表；③ 时间线由最接近事件的人先建，引导者事先熟悉并准备开放问题；④ 开场白明确说：这次看 **HOW** 不是 **WHY**、要走过整条时间线、欢迎大家随时提问、这是学习不是追责；⑤ 会上探索「情节背后的故事」，避免把 debrief 变成修复/辩论会。
+- **成功标准（R19 L247–260）**：Etsy 两个极简指标——(a) 至少**一个人**学到一件会改变其未来工作的事；(b) 至少**一半**参与者说愿意再参加下一次 debrief。够朴素、可在会后立即测，不用等季度 OKR。
+- **Howie 评审会议程（R8 L1578–1623）**：开场说明 blame-aware 与会议目的 → 按时间线/校准文档走「故事」（让参与者校正事实与视角）→ 讨论 2–5 个主题（每个主题用证据/引述支撑）→ what's been done / what remains → 下一步与 action meeting 安排；meeting 的文档与最终报告共享同一套叙事骨架，避免会上一套、报告另一套。
+
+## 三、判据、反模式与迁移
+
+1. **先判方法**：事实链单一、机制可核实（如配置一位输错、一个幂等漏洞）且只需防再发→用 §r831B 5 Whys/因果链；多主体、多决策点、时间压力/信息不全、症状反复→用 Howie + Etsy 引导式复盘，别用 5 Whys 硬压成一条线。
+2. **按规模裁剪但不跳过关键质控**：小事件可合并访谈/校准/会议为一次 60 分钟会；**至少**保留：会前时间线 + 邀请被提到的人 + 开场 HOW 规则 + 会后 2–5 主题/行动分账。不要因为「小」就省掉校准文档/时间线，否则会议易变吐槽会。
+3. **反模式**：把「blame-aware」当无责口号；问「为什么」把参与者逼成辩护律师；会上抛出未经校准的日志突袭；用「修复项」占领整场；把 2 小时会变成 20 页逐字读稿；调查员单人既引导又疯狂记笔记（至少设 note-taker）；把行动项当调查终点；只统计开会次数/报告数量，不测「是否有人学到会改变行为的事」。
+4. **AI agent 迁移**：对自动任务跑一次「Howie 式复盘」——收集工具调用/消息/重试/人工介入的时间线，先复述故事再标关键节点（哪次工具返回、哪条指令、哪次超时让人/agent 选了这条路）；校准文档 = 给相关人/上游 agent 的 interim 摘要；学习会与修复会分开；用 Etsy 两问验收；动作项设 owner/期限/复核，而不是把「加一条 prompt」当根因结案。
+5. **不要把旧目标论当新意**：本条新增的是 Howie 的 8 步/校准文档/行动会分工、Etsy 的引导配置/提问矩阵/两个成功指标、Infinite Hows 的四步访谈；「blameless→blame-aware」「问 what/how 不问 why」只在操作层引用，不单独算独点（旧路由已有）。
+
+## 四、来源（2026-12-27 实拉，R1/R8/R9/R14/R17–R20 等 HTTP 200；失败站未采信）
+
+- R1 John Allspaw, *The Infinite Hows (or, the Dangers Of The Five Whys)*, Kitchen Soap, 2014-11-14（HTML，104,779B；四步访谈、Why 批判、Dekker/Leveson 引文）：https://www.kitchensoap.com/2014/11/14/the-infinite-hows-or-the-dangers-of-the-five-whys/
+- R8 L. Maguire, N. Jones, V. Huerta Granda, *Howie: The Post-Incident Guide*（Jeli，PDF，2,866,148B；8 步、calibration document、2–5 themes、action items meeting、tags、blame-aware）：https://uploads-ssl.webflow.com/62b736053d21d0538c6fbcaf/62d45a62fc49d729baf5fa51_Howie-the-Post-Incident-Guide.pdf
+- R9 PagerDuty Ops Guide, *Howie Guide*（HTML，73,979B；Howie 定义、Performance Improvement 公式、blame-aware 词汇表）：https://www.jeli.io/howie/welcome
+- R10 Lorin Hochstein, *The Howie Guide: how to get started with incident investigations*（HTML，99,737B；对照评论）：https://surfingcomplexity.blog/2021/12/08/the-howie-guide-how-to-get-started-with-incident-investigations
+- R11 SREference, *Learning from Incidents*（HTML，27,498B；Etsy/Google 复盘结构性摘要，仅作交叉参考）：https://sreference.com/learning-from-incidents/
+- R14/R17–R20 Etsy, *Debriefing Facilitation Guide*（raw README 1,091B + intro 15,594B + structure 16,149B + asking questions 16,482B + conclusion 905B；neutral facilitator/co-facilitator/note-taker、邀请时间线全员、HOW not WHY、提问矩阵、两个成功指标）：https://github.com/etsy/DebriefingFacilitationGuide
+- R6 `etsy/DebriefingFacilitationGuide`（GitHub，255★，CC-BY-SA-4.0）：https://github.com/etsy/DebriefingFacilitationGuide
+- R13 `bigbighd604/DebriefingFacilitationGuideCN`（GitHub，0★，中文翻译）：https://github.com/bigbighd604/DebriefingFacilitationGuideCN
+- GitHub API 检索（2026-12-27）：`debriefing facilitation` 11 仓（etsy 255★、中文翻译 0★）；`infinite hows` 567 仓但前五为无关噪声；`incident review howie` 0。记录见 `r1644_sources/gh_search.tsv`。
+
+## 五、判重与落地
+
+- 写前全库（7,988 个文本文件；近 3 日豆包/WB 留痕 125 份）双键 `Howie guide`＝0、`debriefing facilitation guide`＝0；旁查 `infinite hows`＝0、`calibration document`＝0；`blame-aware` 仅旧 SKILL 一行 + 2026-12-06 r1122C 留痕 1 处提及，无 Howie/Etsy 操作规程。中文键 `无限追问` 在 WB 技能库有 1 命中，已弃用为判重键、正文只在标题译名处出现。
+- 外部 GitHub：`debriefing facilitation` 11 仓，核心 `etsy/DebriefingFacilitationGuide` 255★ CC-BY-SA-4.0 + 中文翻译 0★；`Howie` 指南由 PagerDuty 文档托管；本地仓除旧路由一行外无同题专节。
+- **提升层**：工具 / 工作流 / 可复用 Skill（事后调查与引导会 SOP）。**触发词**：Howie、How we got here、事后调查、Post-Incident Guide、Infinite Hows、Debriefing Facilitation Guide、Etsy 复盘、blame-aware、校准文档、calibration document、learning review、action items meeting、2–5 themes、问 how 不问 why、引导式复盘、事故访谈。
diff --git "a/module-memory/00_\346\212\200\350\203\275\345\210\206\347\261\273\346\200\273\350\241\250.md" "b/module-memory/00_\346\212\200\350\203\275\345\210\206\347\261\273\346\200\273\350\241\250.md"
index 33b745c..b5c1d68 100644
--- "a/module-memory/00_\346\212\200\350\203\275\345\210\206\347\261\273\346\200\273\350\241\250.md"
+++ "b/module-memory/00_\346\212\200\350\203\275\345\210\206\347\261\273\346\200\273\350\241\250.md"
@@ -24,7 +24,7 @@
 ### EI 执行｜计划/约束/复用/验收（18 个主模块技能）
 
 - `engineering/agent-event-wiring` · 1.18.37 · 标签 EI
-- `engineering/ei-reliability` · 3.96.0 · 标签 EI,VI
+- `engineering/ei-reliability` · 3.97.0 · 标签 EI,VI
 - `engineering/execution-intelligence` · 1.12.0 · 标签 EI
 - `engineering/improve-codebase-architecture` · 1.12.2 · 标签 EI,TI
 - `engineering/to-tickets` · 1.3.1 · 标签 EI
@@ -58,13 +58,13 @@
 ### RI 复盘｜经验/根因/改进（3 个主模块技能）
 
 - `engineering/wb-debug-loop` · 1.471.16 · 标签 RI,TI
-- `meta/ri-retrospective` · 2.70.0 · 标签 RI,EI
+- `meta/ri-retrospective` · 2.71.0 · 标签 RI,EI
 - `research/citation-fabrication-guard` · 1.1.2 · 标签 RI,KI
 
 ### MI 记忆｜长期记忆治理（3 个主模块技能）
 
 - `meta/knowledge-governance` · 1.22.13 · 标签 MI,KI
-- `meta/mi-memory` · 1.18.0 · 标签 MI,AI
+- `meta/mi-memory` · 1.19.0 · 标签 MI,AI
 - `meta/personal-ai-os` · 3.5.2 · 标签 MI,AI
 
 ### KI 知识｜知识组织/检索/写作产出（31 个主模块技能）
diff --git a/module-memory/EI/MEMORY.md b/module-memory/EI/MEMORY.md
index cb5d25b..4078bab 100644
--- a/module-memory/EI/MEMORY.md
+++ b/module-memory/EI/MEMORY.md
@@ -186,3 +186,6 @@
 - ｜2026-12-27｜engineering/ei-reliability v3.96.0（r1642A）｜fsync 失败不是幂等可重试：Linux 写回失败可能清脏页/错误标记，第二次 fsync 可假成功；USENIX ATC20 测 ext4/XFS/Btrfs 均标 clean，5 种应用无一充分处理；XFS AS_EIO 清旗标曾致 PG checkpoint 推进+WAL 截断丢数据｜证据：PG Wiki + Dan Luu + USENIX ATC20；落 §r1642A 独点1
 - ｜2026-12-27｜engineering/ei-reliability v3.96.0（r1642A）｜PostgreSQL commit 9ccdd7f（2018-11-19）首次 fsync 失败即 PANIC（WAL 同策略）；data_sync_retry 默认 off 抛 PANIC 并 crash；文档明确重试可能假成功、唯一免丢数据是从 WAL 恢复；on 仅限确认 OS 不丢 dirty data 或测试用途｜证据：PG 18 docs + commit + LWN；落 §r1642A 独点2
 - ｜2026-12-27｜engineering/ei-reliability v3.96.0（r1642A）｜判据=fsync/fdatasync EIO 视为 fail-stop（非瞬态）；默认 off；故障后停 checkpoint/写入→crash/restart→WAL/副本恢复；核内内核/FS 语义、注入 EIO 演练、告警；反模式=重试 fsync 当成功/降级 warning 继续 checkpoint/未确认 OS 就开 data_sync_retry；外部参照 GitHub lockedfs fsyncgate latch｜证据：USENIX ATC20 + PG docs + lockedfs；落 §r1642A 独点3
+- ｜2026-12-27｜engineering/ei-reliability v3.97.0（r1644A）｜Kingman/VUT 队列近似：稳定 G/G/1 的 `E[Wq] ≈ ((Ca²+Ce²)/2)×(ρ/(1−ρ))×te`；M/M/1 时精确，ρ=0.8 得 Lq=3.2/L=4；L=ρ/(1−ρ) 在 .90/.95/.99 为 9/19/99；V=变异、U=利用因子、T=有效时间｜证据：WSC 2015 Babin/Greenwood + WMU 讲义 + EngineersUniverse；落 §r1644A 独点1
+- ｜2026-12-27｜engineering/ei-reliability v3.97.0（r1644A）｜边界：稳定/单台或可聚合/ρ<1/有限矩；ρ>0.65 重交通最准；te 必含故障/换型/返工/中断；ρ≥1 分母失效，队列按 Bc=μ−λ 线性增长，ρ=1 后无法自愈；多服务台/有限缓冲/优先级/阻塞/返工回路/共享资源需专门近似或仿真；零变异能力失衡也积压｜证据：PPI Beyond Variability；落 §r1644A 独点2
+- ｜2026-12-27｜engineering/ei-reliability v3.97.0（r1644A）｜判据=用事件时间戳量 ρ/Ca²/Ce²/有效 te，先判稳定；先保 slack、再降到达/服务变异（限流/削峰/标准化/减故障返工/WIP cap）、最后加容量；只承诺均值不承诺 p95；反模式=把 ρ 推 1 当效率/用纯触摸时间/套 M/M/1 到有限或优先级队列/忽略 burstiness；agent 队列同用｜证据：同上 + E4；落 §r1644A 独点3
diff --git a/module-memory/MI/MEMORY.md b/module-memory/MI/MEMORY.md
index 4c1c5a5..89f1fb3 100644
--- a/module-memory/MI/MEMORY.md
+++ b/module-memory/MI/MEMORY.md
@@ -305,3 +305,6 @@
 - ｜2026-12-27｜meta/mi-memory v1.18.0（r1642C）｜enactment effect=亲自执行动作短语（SPT）优于阅读（VT）/观察（EPT）/想象（IT）；Roberts 2022 元分析 145 行为研究/443 效应/7 神经影像/31 患者：总体 g=1.06（95%CI 0.93–1.18），SPT vs VT g=1.23（1.09–1.36）；within g=1.27 vs between g=0.79，vs EPT 0.51、vs IT 0.54；Egger sandwich B=1.11/SE=.30/p<.001 提示发表偏倚｜证据：Psych Bull 2022 PDF + UWaterloo；落 §r1642C 独点1
 - ｜2026-12-27｜meta/mi-memory v1.18.0（r1642C）｜边界与自评盲区：SPT vs EPT 再认常有效应，自由回忆看混列 vs 纯列，复杂动作序列未必优于观察；2025 动态连续动作视频报告 SPT 编码优于 EPT 但编码×再认方式有交互；Mulligan 2022：SPT 的 JOL 分辨率显著低于 EPT/VT、与零无显著差异，逐项 JOL 削弱 enactment 效应（不能拿信心当记忆证据）｜证据：PMC4681778 + JEP LMC 2022 + PMC12350561；落 §r1642C 独点2
 - ｜2026-12-27｜meta/mi-memory v1.18.0（r1642C）｜判据=执行/观察/阅读/想象分账存（actor/action/object/context/outcome/time/source）；技能类保留执行轨迹/参数/结果并优先重放；按最终任务（再认/混合/简单短语 vs 纯列自由回忆/复杂序列）做小规模延迟测验；验收用延迟回忆/实际执行而非自评信心；未执行只标 proposed；反模式=把 learning by doing 当无条件定律、把观察混进「我做过」｜证据：同三源；落 §r1642C 独点3
+- ｜2026-12-27｜meta/mi-memory v1.19.0（r1644C）｜meta-d′=与观察到的 type-2 ROC 最大似然拟合的“理想 type-1 SDT 观察者”d′，与 d′ 同尺度（理想时相等）；M-ratio=meta-d′/d′（1=理想，0.7=70% 效率、约 30% 证据丢失）；d′ 很小时比值不稳，改用 M-diff=meta-d′−d′ 或 log 比值；raw confidence–accuracy/phi/gamma 受 bias 污染，一次自评拆不开 bias/sensitivity/efficiency｜证据：Maniscalco & Lau 2012 + Fleming & Lau 2014；落 §r1644C 独点1
+- ｜2026-12-27｜meta/mi-memory v1.19.0（r1644C）｜Maniscalco & Lau 2012：27 人空间 2IFC，平均 d′=1.78、meta-d′=1.37（t(26)=3.0, p=.006）、M-ratio=.77、r=.68；HMeta-d（MATLAB/JAGS，须 JAGS 3.4.0）deprecated；推荐 hmetad（R/brms/Stan，多层+试次级+response-specific+meta-Δ，M-ratio 默认 log link）；Python 用 metadpy（MLE+PyMC NUTS）；注意模型可辨识性/收敛诊断｜证据：M1/M2/hmetad 教程 + hmetad/hmetad history + metadpy README；落 §r1644C 独点2
+- ｜2026-12-27｜meta/mi-memory v1.19.0（r1644C）｜判据=逐试次正确性+至少 2–3 级信心；先报 d′/c 再报 meta-d′/M-ratio（附区间），d′≈0 时不拿比值做组统计；小样本用层级贝叶斯并查 Rhat/ESS；反模式=拿平均信心或一次自评当元认知/忽略 bias/把 meta-d′ 当意识真值；AI 记忆评测分开验收“记得”与“知道自己记得”，M-ratio 低时加检索/核验而非堆 prompt｜证据：Fleming & Lau 2014 + hmetad 论文；落 §r1644C 独点3
diff --git a/module-memory/RI/MEMORY.md b/module-memory/RI/MEMORY.md
index 3e477b0..a8aa2c8 100644
--- a/module-memory/RI/MEMORY.md
+++ b/module-memory/RI/MEMORY.md
@@ -300,3 +300,6 @@
 - ｜2026-12-27｜meta/ri-retrospective v2.70.0（r1642B）｜SEA/LEA=对单个重大事件的结构化团队回顾（含伤害/险兆/良好照护）；NES/NPSA 七阶段：识别排序→收集事实→主持团队会→分析→商定实施监测改变→写报告→报告分享复核；PAcE（人-活动-环境）人因分析，全员含非临床、非追责；并非所有事件都需 SEA｜证据：NES Turas + GM PCB/NPSA + RCGP；落 §r1642B 独点1
 - ｜2026-12-27｜meta/ri-retrospective v2.70.0（r1642B）｜Bowie 2008 综述 27 研究：改善沟通/团队/认知、情绪共鸣强，但可靠性缺稳健标准方法、影响医疗质量证据严重不足（「chasm」），可作团队教育、不宜当严重/复杂安全事件可靠调查；191 份 SEA：286 提交 33% 判不合格，95.3% 有学习点但常非特异，80.1% 有行动，非医疗人员参与伤害改变更少｜证据：Europe PMC 18462290 + PMC2744665；落 §r1642B 独点2
 - ｜2026-12-27｜meta/ri-retrospective v2.70.0（r1642B）｜判据=30–60 分钟、定期+临时会议、全体临床/行政可提名、结构化 contributory factors/PAcE、报告至少含事件/因素/学习/行动/行动落实、下次会先复核上次 action、行动有编号+负责人+时限（Delphi 15 条，10/24=37.5% 完成）；反模式=当严重事件唯一根因调查/医疗主导/只选负面事件/只报开会次数｜证据：BMJ Open Qual 2025 + NES；落 §r1642B 独点3
+- ｜2026-12-27｜meta/ri-retrospective v2.71.0（r1644B）｜Howie（Maguire/Jones/Huerta Granda，Jeli→PagerDuty）八步：Assign→Identify→Analyze→Interview→Calibrate→Meet→Report→Distribute，是可按严重度/成熟度裁剪的工具箱；Performance Improvement=Error Reduction+Insight Generation；blame-aware 替代 blameless；会前 calibration document（interim findings）给参与者校正；会中只优先谈 2–5 个主题；action items meeting 与 learning review 分离；基础标签 narrative/participant follow-up｜证据：Howie PDF + PagerDuty/Jeli Howie Guide；落 §r1644B 独点1
+- ｜2026-12-27｜meta/ri-retrospective v2.71.0（r1644B）｜Allspaw《The Infinite Hows》四步：先请故事且不先回放记录刷新记忆→复述确认→标关键节点→逐节点重建当事人所见/预期/选项/求助；Etsy 指南：中立外部 facilitator+co-facilitator+note-taker、邀请时间线全员、时间线由最接近事件者先建、开场 HOW not WHY、追求 descriptions 非 explanations；成功指标=至少 1 人学到会改变未来工作的事 + 至少一半愿再参加｜证据：Kitchen Soap + Etsy Debriefing Facilitation Guide；落 §r1644B 独点2
+- ｜2026-12-27｜meta/ri-retrospective v2.71.0（r1644B）｜判据=单一可核实机制用 §r831B 5 Whys，多主体/信息不全/重复事件用 Howie+Etsy；小事件可合并访谈/校准/会但保留会前时间线+邀请全员+开场规则+2–5 主题+行动分账；反模式=blame-aware 当口号/会上日志突袭/修复项占满学习会/缺 note-taker；AI 任务按调用时间线重建关键节点并把学习与修复分开｜证据：Howie Appendix A + R8/R19；落 §r1644B 独点3
-- 
2.34.1
```
