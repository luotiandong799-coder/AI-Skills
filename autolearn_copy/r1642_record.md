# r1642 提交与留痕记录

- commit: 50442a3b087bfdac89a2b4cb8902fe40b9773742
- branch: main
- subject: learn(r1642): fsyncgate、重大事件审核SEA与动作记忆效应 3独点
- push: 尝试 1 次失败（exit 128：fatal: could not read Username for 'https://github.com': No such device or address），未重试；未强推；pure patch 在 ~/Doubao/chats/auto-learn/r1642.patch；待本机实例/WB 并入

## 改动文件清单
M	"00_\345\201\232\345\211\215\351\242\204\350\257\273_\345\205\261\345\255\246\344\270\211\346\226\271\347\272\252\345\276\213.md"
M	"00_\346\200\273\347\233\256\345\275\225_\346\211\200\346\234\211AI\345\205\245\345\217\243.md"
M	engineering/ei-reliability/SKILL.md
M	engineering/ei-reliability/references/knowledge-base.md
A	"engineering/ei-reliability/references/r1642A_fsync\345\244\261\350\264\245\344\270\215\345\217\257\351\207\215\350\257\225FsyncGate.md"
A	"memory/co-learn/doubao/2026-12-27/2026-12-27_\345\255\246\344\271\240\350\275\256r1642_\344\270\211\350\275\256\345\256\236\346\213\211_EI_RI_MI_fsyncgate\344\270\216\351\207\215\345\244\247\344\272\213\344\273\266\345\256\241\346\240\270\344\270\216\345\212\250\344\275\234\350\256\260\345\277\206\346\225\210\345\272\224.md"
M	meta/mi-memory/SKILL.md
M	meta/mi-memory/references/knowledge-base.md
A	"meta/mi-memory/references/r1642C_\345\212\250\344\275\234\350\256\260\345\277\206\346\225\210\345\272\224EnactmentEffect.md"
M	meta/ri-retrospective/SKILL.md
M	meta/ri-retrospective/references/knowledge-base.md
A	"meta/ri-retrospective/references/r1642B_\351\207\215\345\244\247\344\272\213\344\273\266\345\256\241\346\240\270SEA.md"
M	"module-memory/00_\346\212\200\350\203\275\345\210\206\347\261\273\346\200\273\350\241\250.md"
M	module-memory/EI/MEMORY.md
M	module-memory/MI/MEMORY.md
M	module-memory/RI/MEMORY.md

## 留痕全文
# 2026-12-27 学习轮 r1642｜EI / RI / MI｜fsyncgate · 重大事件审核 SEA · 动作记忆效应

- 轮号：r1642（最新留痕 r1641 ⇒ +1）；今日目录 `memory/co-learn/doubao/2026-12-27/`。
- 模块：固定顺序 TI→DI→EI→VI→RI→MI→KI→CI→OI→PI→SI→AI→PDI（KI 排除）；上轮 r1641 用 TI/DI/VI，本轮从固定顺序头扫未被上轮用到的下一组 3 个为 **EI / RI / MI**。
- 四件套预读：`00_做前预读_共学三方纪律.md`、`00_DeepLearningAI每日学习规则.md`、`memory/co-learn/doubao/00_做前预读_指针.md`、`memory/co-learn/doubao/00_换号继承_先读我.md` 已逐份读；格式参照 `2026-12-27_学习轮r1641_三轮实拉_TI_DI_VI_...md`。
- 同步与并发：`git pull --ff-only` 返回 Already up to date；HEAD=`0e35dbd`（r1641），本地领先 `origin/main` 10 个提交；提交前将再复核 HEAD 防并发插入。

## 判重基线

- 写前 `r1642_sources/dedup_before.txt` + `dedup_head_final.txt`：对 HEAD `0e35dbd` 的 tracked 文本文件 1,244 个扫描；近 3 日（12-25/26/27）豆包与 workbuddy 留痕共 123 份；三主题双键均 **0 命中**。
- EI：`fsyncgate`＝0、`fsync 失败`＝0；旁查 `data_sync_retry` / `fsync 错误处理`＝0；`fsync` 旁查 18 个文件仅为正常 checkpoint 写、原子发布、Elasticsearch refresh 等，不覆盖 fsync 失败语义。
- RI：`significant event audit` / `significant event analysis` / `重大事件审核` / `显著事件分析`＝0。**换题记录**：原候选 CDM 全库 `关键决策法` 10 命中、`认知任务分析` 1 命中且旧 `r879B_关键决策法CDM.md` 已在库 → 弃用；改试 CISD 实拉多站后查得 `r1636C` 已明确提及 `critical incident stress debriefing` → 防重叠弃用，最终 SEA 0 命中。
- MI：`enactment effect`＝0、`动作记忆效应`＝0；旁查 `subject-performed task` / `动作效应` / `SPT效应`＝0；`enactment` 唯一命中为 sensemaking 词形，不涉及动作记忆。
- 近期留痕与 GitHub 外检同步对照（见下表）均无同题已落地条目。

## 信源实拉表（2026-12-27，python urllib 原始响应存 `~/Doubao/chats/auto-learn/r1642_sources/`）

| ID | 模块 | URL | HTTP | 字节 | SHA1前12 | 结果 |
|---|---|---|---:|---:|---:|---|
| E1 | EI | https://wiki.postgresql.org/wiki/Fsync_Errors | 200 | 26,361 | 419f172a8197 | 核心：PG Wiki Fsync Errors（Linux<4.13/errseq、OS 差异、其他 DB 修复） |
| E2 | EI | https://www.postgresql.org/docs/current/runtime-config-error-handling.html | 200 | 17,638 | 06db098d0282 | 核心：data_sync_retry 默认 off / PANIC / WAL 恢复唯一安全 |
| E3 | EI | https://danluu.com/fsyncgate/ | 200 | 566,926 | ee565c734b30 | 核心：Craig Ringer 2018-03-28 原文 + fsyncgate 梳理 |
| E5 | EI | https://www.postgresql.org/message-id/CAMsr%2BYGz%2B9cEs88aq0hBbFvz1pFNGBVPNd1qsJNLkgJLhpDFag%40mail.gmail.com | 200 | 41,826 | 81c6fcf200a1 | 核心：pgsql mailing list 正式帖（Re: Postgres, fsync, and OSs） |
| E6 | EI | https://lwn.net/Articles/752063/ | 200 | 99,447 | fd8f517d4923 | 核心：LWN 752063 PostgreSQL fsync surprise |
| E7 | EI | https://www.usenix.org/system/files/atc20-rebello.pdf | 200 | 410,371 | beb1cab66061 | 核心：USENIX ATC 2020（ext4/XFS/Btrfs + 5 应用实测） |
| E8 | EI | https://git.postgresql.org/gitweb/?p=postgresql.git;a=commit;h=9ccdd7f66e3324d2b6d3dec282cfa9ff084083f1 | 200 | 18,394 | 0fdc69288186 | 核心：commit 9ccdd7f（2018-11-19 PANIC on fsync() failure） |
| E9 | EI | https://lwn.net/Articles/724307/ | 200 | 74,545 | 22bda85e5cc1 | 补充：LWN 724307（fsync 错误丢失背景） |
| E10 | EI | https://www.usenix.org/conference/atc20/presentation/rebello | 200 | 30,682 | 4162bea2199b | 补充：USENIX ATC 2020 报告页 |
| G3 | EI | https://github.com/go-filesystems/lockedfs | 200 | 253,394 | 34023ce86bdc | 外部同类：lockedfs（fsyncgate latch，0★ BSD-3-Clause） |
| S1 | RI | https://learn.nes.nhs.scot/66567 | 200 | 40,178 | e5c4bf7bbc7f | 核心：NES Turas Learn（LEA/SEA 定义、PAcE、参与方式） |
| S2 | RI | https://pmc.ncbi.nlm.nih.gov/articles/PMC12258299/ | 200 | 151,810 | b4f2b6eb1445 | 核心：BMJ Open Qual 2025 Delphi（15 条质量指标） |
| S4 | RI | https://pmc.ncbi.nlm.nih.gov/articles/PMC2744665/ | 200 | 202,914 | 7c9131525f5a | 核心：191 份 SEA 报告内容分析（286→191；伤害/险兆/学习/行动） |
| S6 | RI | https://gmpcb.org.uk/general-practice/gp-excellence/resources/significant-event-audit-guidance-primary-care-teams/ | 200 | 238,257 | 330bd67b4e70 | 核心：GM PCB/NPSA SEA guidance（七阶段清单） |
| S7 | RI | https://gmpcb.org.uk/wp-content/uploads/RCGP-Report-and-Learn-Patient-Safety-Guide.pdf | 200 | 1,431,695 | e2e10cbd7fd2 | 补充：RCGP 实践指南（不是所有事件都需 SEA / 分享） |
| S8 | RI | https://www.appraisal.nes.scot.nhs.uk/resources/toolkit/scottish-medical-appraisal-revalidation-toolkit/supporting-information/review-of-significant-events/ | 200 | 53,966 | 9bb97cc61f92 | 补充：NES appraisal Review of Significant Events |
| S10 | RI | https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=EXT_ID:18462290&format=json&resultType=core | 200 | 4,965 | 6c66435cbb26 | 核心：Europe PMC 记录 Bowie 2008（27 研究综述） |
| M1 | MI | https://bradyrtroberts.ca/uploads/Roberts%20et%20al.,%202022.pdf | 200 | 2,511,159 | a354fab9ba51 | 核心：Psych Bull 2022 元分析（145 行为 / 7 影像 / 31 患者） |
| M2 | MI | https://pmc.ncbi.nlm.nih.gov/articles/PMC4681778/ | 200 | 221,623 | 1e87a78ca129 | 核心：Front Psychol 2015 边界条件（pure-list / action sequences） |
| M4 | MI | https://www.danielhorschler.com/docs/MulliganEtAl-2022-Metamemory.pdf | 200 | 313,836 | b9428ea6082d | 核心：JEP:LMC 2022 动作记忆与元记忆（JOL 分辨率/反应性） |
| M5 | MI | https://uwaterloo.ca/news/arts-research/actions-speak-louder-words-when-it-comes-memory | 200 | 45,169 | 11f5380dd595 | 补充：UWaterloo News 2022-09-12 报道 |
| M9 | MI | https://pmc.ncbi.nlm.nih.gov/articles/PMC12350561/ | 200 | 189,736 | fd88a53c4fd7 | 核心：Psychol Res 2025 动态动作视频（SPT/EPT 编码×再认） |

- 总计 54 个抓取记录（含 GitHub API/仓库页）：HTTP **200×40**、403×8、503×4、202×1、203×1；采用 **22 站**为核心依据（上表），G1/G2 另作外部参照；其余为候选弃用/重复/非正文/失败，未采信。
- 失败/非正文样例：E4 ACM 403（5,271B / 07797d06c466）；S3 PubMed 203（5,590B / 415e7d1457de）；S5 403；S9 503；R14/R16/R17/R19/R20 403；R23 503；均未作核心依据。重复 M3（2,511,159B / a354fab9ba51）与 M1 同文；M6 DOI 页仅 1,031B。

### GitHub 外部同类检索（api.github.com/search/repositories，2026-12-27）

| 模块 | query | HTTP | SHA1前12 / 字节 | total_count | 前 3 结果（stars，截断） |
|---|---|---|---:|---:|---|
| EI | fsync postgres | 200 | b3ba8c3c62f5 / 59,739 | 3 | CNTRUN/Termux-command(119★); HaikAsatryan/pg-bench-real(2★,MIT); miki-przygoda/weir(1★) |
| EI | fsync failure database | 200 | 7dd8d7f8403b / 12,373 | 2 | codeROCK-IZZY/lsm-storage-engine(0★,MIT); selin-karaman/crash-resilient-wal-engine(0★) |
| EI | fsync durability | 200 | 6e7f3fbfdf8a / 26,317 | 57 | Aditya-1304/kvred(19★); amrrdev/klog(6★); agherzan/syncit(5★) |
| EI | fsyncgate | 200 | c570dc2e69cf / 5,565 | 1 | go-filesystems/lockedfs(0★,BSD-3-Clause；README: latch first failed fsync) |
| RI | critical decision method | 200 | dbcb5fc58694 / 133,075 | 59 | Aastha2104/Parkinson-Disease-Prediction(200★); jettbrains/-L-(182★); Aryia-Behroziuan/neurons(103★)（均无关） |
| RI | cognitive task analysis | 200 | 628e0e0952b8 / 67,983 | 144 | Aryia-Behroziuan/References(82★); MikeMpapa/CogBeacon(18★); INK-USC/procedural-extraction(9★)（均无关） |
| RI | significant event audit | 200 | ef9978e140d3 / 47,127 | 9 | cinntra/Food-and-Beverage-ERP(4★); CoachLife/Coaching(3★); nooreyad/Order-Audit(0★)（ERP/审计噪音） |
| RI | learning event analysis | 200 | 719a020656c3 / 119,316 | 754 | abusufyanvu/6S191_MIT_DeepLearning(277★); jettbrains/-L-(182★); USTCPCS/CVPR2018_attention(180★)（ML 噪音） |
| MI | enactment effect memory | 200 | 119407a3b745 / 55 | 0 | — |
| MI | subject performed task memory | ERR | da39a3ee5e6b / 0 | — | HTTP 403（匿名限流） |
| MI | enactment effect | 200 | 3e5f9e3ee5fc / 71,761 | 3 | NestieGuilas/Google-Musurment-controller(7★); NestieGuilas/Additional-terms(2★); blkpvnthr/CIRCUIT_2023_BYTES(1★)（均无关） |
| MI | action memory | ERR | da39a3ee5e6b / 0 | — | HTTP 403（匿名限流） |

- 仓库页实拉（HTTP 200）：G1 https://github.com/Aditya-1304/kvred（295,866B / 30bc7a537fa1，19★，Rust Redis 兼容、AOF `KVRED_FSYNC=always/everysec/none`）；G2 https://github.com/agherzan/syncit（211,925B / fe1cf7647a26，5★，durable file/dir sync）；G3 https://github.com/go-filesystems/lockedfs（253,394B / 34023ce86bdc，0★，BSD-3-Clause）。
- GitHub 结论：EI 有可用参照 G1/G2/G3；RI/MI 无可用同类仓库，本地仓亦无同主题专节。

## 深挖来源

- **EI（fsyncgate）**：E3 抽取 Craig Ringer 2018-03-28 原文：XFS 第一次 fsync 返回 EIO 后清 AS_EIO 坏页标，checkpoint 重试 fsync 成功 → 推进 redo、截断 WAL、数据实际未落盘；TL;DR 要求 fsync 失败 PANIC，并指出 fsync success 只保证「自上次 fsync 以来」不保证「自上次成功 fsync」。E2 逐字核对 `data_sync_retry`：默认 off → PANIC-level error 并使 DB crash；某些 OS 写回失败后 page cache 状态未知，数据可能被完全遗忘、重试可能报成功但数据已丢；唯一避免丢失是故障报告后从 WAL 恢复（先查根因/换坏硬件）；on 仅限调查过 OS 对 buffered data 处理。E8 核对 commit 9ccdd7f（Thomas Munro，2018-11-19）标题与说明：WAL 已是同策略，扩展至非临时数据文件；新增 GUC data_sync_retry。E7 抽取 ATC2020 摘要/正文：ext4/XFS/Btrfs 失败后均标 clean；ext4/XFS 保留内存最新副本、Btrfs 回退上一一致状态；journal block 写失败可致 FS 不可用；PG/LMDB/LevelDB/SQLite/Redis 五应用无一充分；无 FS 提示 fsck。E1 核对 Linux<4.13 错误可丢失、4.13/4.15 errseq 修复；G3 确认 fsyncgate latch 语义。
- **RI（SEA/LEA）**：S6 逐条提取 NPSA/NES 七阶段清单；S1 提取 LEA 前身 SEA、回溯性教育活动、结构化团队会议、事件含出错/险兆/良好照护、PAcE（People-Activity-Environment）分析、全员含非临床、直接参与者牵头/撰写、非追责、书面报告分享复核；S2 提取 Delphi：首轮 29 项→17+1→16→15 条最终共识，24 邀请 10（37.5%）完成全周期，30–60 分钟、定期+临时、全体可提名、会前指引、纳入 locums/registrars、会议不含患者代表（可事后反馈）、编号 actions+负责人+timeframe、下次会首查上次 action、五项最低报告字段、档案、偏好 learning event analysis 名称、practice nurses 需鼓励；S4 提取 286 提交/95（33%）不合格/191 纳入，伤害 48（25.1%）、险兆 109（57.1%）、非安全 34（17.8%），个人知识技能 32.5%、沟通 30.4%、患者行为 28.9%，学习点 95.3% 但常非特异、行动 80.1%、非医疗人员参与伤害后改变少（p<0.05）；S10 提取 Bowie 2008 27 项研究：沟通/团队/认知收益、情绪共鸣增改变承诺、诉讼/报复/尴尬/保密顾虑、缺稳健标准方法致 reliability 受质疑、医疗影响证据 severely limited、「chasm」、障碍与促进因素、可能不适合严重/复杂安全事件；S7 提取「Not all incidents need a SEA」及区域/国家分享。
- **MI（enactment effect）**：M1 提取 145 项行为研究（443 效应）、7 神经影像、31 患者研究；行为总体 g=1.06（t(142)=16.5，p<.001，95%CI[0.93,1.18]）；SPT vs VT g=1.23（t(120)=17.9，95%CI[1.09,1.36]）；within g=1.27 vs between g=0.79（p<.001）；EPT g=0.51（p<.001）、IT g=0.54（p=.005），均显著低于 VT；测试格式/指导语/保持间隔/实物存在未可靠调节；Egger sandwich B=1.11, SE=.30, p<.001 提示发表偏倚；神经影像运动皮层、顶下小叶；计划+身体动作两成分；AD/ASD/Parkinson 患者仍获益。M2 提取边界：再认常有效应；自由回忆混列有效应、纯列很少；复杂动作序列（折纸青蛙）未必优于观察；计划/运动难完全分离。M4 提取 JOL resolution：EPT/VT 高于 SPT，SPT 与零无显著差异；逐项 JOL 削弱 enactment effect（JOL reactivity）；支持 nonstrategic accounts。M9 提取 2025 动态连续动作视频：实验 1（N=48）SPT 编码优于 EPT；实验 2（N=60）编码×再认方式交互，EPT 编码下 EPT 再认优于 SPT 再认，SPT 编码下两再认方式无显著差异。M5 提取 60 年研究综述报道，辅助向公众说明。

## 本轮独点（每模块 1 个，共 3 个）

### r1642A（EI）fsync 失败不可重试：fsyncgate 与「重试成功≠已落盘」
- 一手来源：E1 https://wiki.postgresql.org/wiki/Fsync_Errors ；E2 https://www.postgresql.org/docs/current/runtime-config-error-handling.html ；E3 https://danluu.com/fsyncgate/ ；E7 https://www.usenix.org/system/files/atc20-rebello.pdf ；E8 https://git.postgresql.org/gitweb/?p=postgresql.git;a=commit;h=9ccdd7f66e3324d2b6d3dec282cfa9ff084083f1
- 可用判据：先识别 fsync/fdatasync EIO 非瞬态可重试错误→默认 fail-stop（停止 checkpoint/写入，crash/restart 后从 WAL/副本恢复）→核对内核/文件系统语义（Linux<4.13、ext4/XFS/Btrfs 标 clean、data_sync_retry 默认 off）→告警+注入 EIO 演练→禁止把第二次 fsync 返回 0 当第一次已持久化；参照 lockedfs 的 fsyncgate latch。
- 提升层：工作流 / 可复用 Skill。
- 触发词：fsyncgate、fsync 失败、fsync EIO、data_sync_retry、PANIC on fsync、write-back error、dirty page、checkpoint 失败、WAL recovery、durability、持久化失败、重试假成功。
- 写法：reference 46 行；SKILL 版本 3.95.0→**3.96.0**（498 行）；压缩 r1632B、r1634B 为单行路由（全文 `references/r1632B_自稳定SelfStabilization.md`、`references/r1634B_灰故障GrayFailure.md` 均已验证存在）；KB 追加 1 条路由。

### r1642B（RI）重大事件审核 SEA：七阶段团队学习与「学习事件分析」的证据边界
- 一手来源：S1 https://learn.nes.nhs.scot/66567 ；S2 https://pmc.ncbi.nlm.nih.gov/articles/PMC12258299/ ；S4 https://pmc.ncbi.nlm.nih.gov/articles/PMC2744665/ ；S6 https://gmpcb.org.uk/general-practice/gp-excellence/resources/significant-event-audit-guidance-primary-care-teams/ ；S10 https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=EXT_ID:18462290&format=json&resultType=core
- 可用判据：定位为团队学习/质量改进（非追责），只用于日常/非复杂事件与险兆，严重/复杂事件另走 RCA/调查→按七阶段与 PAcE/contributory factors 组织→30–60 分钟、定期+临时、全体临床/行政可提名、避开医疗主导→报告五项最低字段+编号行动/负责人/时限→下次会首查上次行动→多维验收（差报告率、学习点特异性、非临床参与、行动落实），别只报会议次数。
- 提升层：工作流 / 可复用 Skill。
- 触发词：significant event audit、significant event analysis、SEA、learning event analysis、LEA、重大事件审核、重大事件分析、PAcE、contributory factors、primary care incident review、团队学习事件分析。
- 写法：reference 43 行；SKILL 版本 2.69.0→**2.70.0**（497 行）；压缩 r1634C、r1638C 为单行路由（全文 `references/r1634C_病死率与死亡率讨论会MM.md`、`references/r1638C_PEARLS医疗模拟复盘.md` 均已验证存在）；KB 追加 1 条路由。

### r1642C（MI）动作记忆效应 Enactment Effect：执行动作优于阅读，但「做>看」取决于设计与测验
- 一手来源：M1 https://bradyrtroberts.ca/uploads/Roberts%20et%20al.,%202022.pdf ；M2 https://pmc.ncbi.nlm.nih.gov/articles/PMC4681778/ ；M4 https://www.danielhorschler.com/docs/MulliganEtAl-2022-Metamemory.pdf ；M9 https://pmc.ncbi.nlm.nih.gov/articles/PMC12350561/
- 可用判据：执行/观察/阅读/想象分账存（actor/action/object/context/outcome/time/source）→技能类保留执行轨迹、参数、结果并优先重放→按最终任务（再认/混列/简单短语 vs 纯列自由回忆/复杂序列）先做小规模延迟测验→验收用延迟回忆/实际执行而非自评信心（SPT 的 JOL 分辨率≈0）→未执行只标 proposed；不把 learning by doing 当无条件定律。
- 提升层：工作流 / 可复用 Skill。
- 触发词：enactment effect、subject-performed task、SPT、experimenter-performed task、EPT、verbal task、VT、action memory、动作记忆效应、执行动作记忆、learning by doing、JOL、学习判断。
- 写法：reference 40 行；SKILL 版本 1.17.0→**1.18.0**（497 行）；压缩 r1635C、r1637C 为单行路由（全文 `references/r1635C_目的地记忆DestinationMemory.md`、`references/r1637C_情绪消退偏差FadingAffectBias.md` 均已验证存在）；KB 追加 1 条路由。

## 落盘清单

- 新增：`engineering/ei-reliability/references/r1642A_fsync失败不可重试FsyncGate.md`（46 行）；`meta/ri-retrospective/references/r1642B_重大事件审核SEA.md`（43 行）；`meta/mi-memory/references/r1642C_动作记忆效应EnactmentEffect.md`（40 行）。
- 改动：EI `SKILL.md` 3.96.0/498 行、RI `SKILL.md` 2.70.0/497 行、MI `SKILL.md` 1.18.0/497 行（均追加新路由，正文 ≤500 行）；三 `references/knowledge-base.md` 各追加 1 条路由；`module-memory/EI|RI|MI/MEMORY.md` 各追加 3 条独点行。
- 三张根表（脚本 `--fix` 同步）：`module-memory/00_技能分类总表.md`、`00_总目录_所有AI入口.md`、`00_做前预读_共学三方纪律.md`。
- 留痕：本文件 `memory/co-learn/doubao/2026-12-27/2026-12-27_学习轮r1642_三轮实拉_EI_RI_MI_fsyncgate与重大事件审核与动作记忆效应.md`。
- 写前双键全部 0 命中；写入后新文件自然含新关键词，判重依据为写前 HEAD `0e35dbd` 扫描记录（`r1642_sources/dedup_before.txt`、`dedup_head_final.txt`）。

## 收尾机检

- `python3 _tools/skill_gap_audit.py`：126 个 SKILL.md，硬缺口 **0** · 软告警 **0**，通过（frontmatter / name / description / 本地引用 / 重复标题 / KB 同步）。
- `python3 _tools/module_classify.py --check`：十三模块分类一致（13 模块主标签 **126** / 全库 **126**），通过；已先 `--fix` 重生成 `module-memory/00_技能分类总表.md`。
- `python3 _tools/verify_skill_index.py`：磁盘 126 技能；§3/§4/附录C 集合/版本/互账均 0 差异；8 类归档、description 非空、旧路径扫描全部通过；已先 `--fix` 同步 `00_总目录_所有AI入口.md`、`00_做前预读_共学三方纪律.md`。
- 附加：提交前再跑 `two_layer_audit.py --staged` 与 `git diff --cached --check`；本轮只精确暂存本轮文件，commit 后生成 `r1642.patch`。

## git format-patch -1 --stdout 输出

```diff
From 50442a3b087bfdac89a2b4cb8902fe40b9773742 Mon Sep 17 00:00:00 2001
From: doubao <doubao@local>
Date: Sun, 27 Dec 2026 10:51:07 +0800
Subject: [PATCH] =?UTF-8?q?learn(r1642):=20fsyncgate=E3=80=81=E9=87=8D?=
 =?UTF-8?q?=E5=A4=A7=E4=BA=8B=E4=BB=B6=E5=AE=A1=E6=A0=B8SEA=E4=B8=8E?=
 =?UTF-8?q?=E5=8A=A8=E4=BD=9C=E8=AE=B0=E5=BF=86=E6=95=88=E5=BA=94=203?=
 =?UTF-8?q?=E7=8B=AC=E7=82=B9?=
MIME-Version: 1.0
Content-Type: text/plain; charset=UTF-8
Content-Transfer-Encoding: 8bit

---
 ...11\346\226\271\347\272\252\345\276\213.md" |   6 +-
 ...\346\234\211AI\345\205\245\345\217\243.md" |  10 +-
 engineering/ei-reliability/SKILL.md           |  20 ++--
 .../references/knowledge-base.md              |   2 +
 ...7\257\351\207\215\350\257\225FsyncGate.md" |  47 ++++++++
 ...60\345\277\206\346\225\210\345\272\224.md" | 108 ++++++++++++++++++
 meta/mi-memory/SKILL.md                       |  20 ++--
 meta/mi-memory/references/knowledge-base.md   |   2 +
 ...346\225\210\345\272\224EnactmentEffect.md" |  41 +++++++
 meta/ri-retrospective/SKILL.md                |  20 ++--
 .../references/knowledge-base.md              |   2 +
 ...344\273\266\345\256\241\346\240\270SEA.md" |  44 +++++++
 ...06\347\261\273\346\200\273\350\241\250.md" |   6 +-
 module-memory/EI/MEMORY.md                    |   3 +
 module-memory/MI/MEMORY.md                    |   3 +
 module-memory/RI/MEMORY.md                    |   3 +
 16 files changed, 293 insertions(+), 44 deletions(-)
 create mode 100644 "engineering/ei-reliability/references/r1642A_fsync\345\244\261\350\264\245\344\270\215\345\217\257\351\207\215\350\257\225FsyncGate.md"
 create mode 100644 "memory/co-learn/doubao/2026-12-27/2026-12-27_\345\255\246\344\271\240\350\275\256r1642_\344\270\211\350\275\256\345\256\236\346\213\211_EI_RI_MI_fsyncgate\344\270\216\351\207\215\345\244\247\344\272\213\344\273\266\345\256\241\346\240\270\344\270\216\345\212\250\344\275\234\350\256\260\345\277\206\346\225\210\345\272\224.md"
 create mode 100644 "meta/mi-memory/references/r1642C_\345\212\250\344\275\234\350\256\260\345\277\206\346\225\210\345\272\224EnactmentEffect.md"
 create mode 100644 "meta/ri-retrospective/references/r1642B_\351\207\215\345\244\247\344\272\213\344\273\266\345\256\241\346\240\270SEA.md"

diff --git "a/00_\345\201\232\345\211\215\351\242\204\350\257\273_\345\205\261\345\255\246\344\270\211\346\226\271\347\272\252\345\276\213.md" "b/00_\345\201\232\345\211\215\351\242\204\350\257\273_\345\205\261\345\255\246\344\270\211\346\226\271\347\272\252\345\276\213.md"
index 3d4907e..33b921f 100644
--- "a/00_\345\201\232\345\211\215\351\242\204\350\257\273_\345\205\261\345\255\246\344\270\211\346\226\271\347\272\252\345\276\213.md"
+++ "b/00_\345\201\232\345\211\215\351\242\204\350\257\273_\345\205\261\345\255\246\344\270\211\346\226\271\347\272\252\345\276\213.md"
@@ -129,7 +129,7 @@
 | 1.18.37 | `engineering/agent-event-wiring/SKILL.md` |
 | 1.2.5 | `engineering/data-insight-analysis/SKILL.md` |
 | 2.2.1 | `engineering/distill-cat/SKILL.md` |
-| 3.95.0 | `engineering/ei-reliability/SKILL.md` |
+| 3.96.0 | `engineering/ei-reliability/SKILL.md` |
 | 1.12.0 | `engineering/execution-intelligence/SKILL.md` |
 | 1.12.2 | `engineering/improve-codebase-architecture/SKILL.md` |
 | 2.8.0 | `engineering/multimodal-intelligence/SKILL.md` |
@@ -162,11 +162,11 @@
 | 1.57.0 | `meta/di-decision-tradeoff/SKILL.md` |
 | 1.0.9 | `meta/doc-for-agents/SKILL.md` |
 | 1.22.13 | `meta/knowledge-governance/SKILL.md` |
-| 1.17.0 | `meta/mi-memory/SKILL.md` |
+| 1.18.0 | `meta/mi-memory/SKILL.md` |
 | 1.83.0 | `meta/pdi-forecasting/SKILL.md` |
 | 1.21.8 | `meta/personal-ai-employees/SKILL.md` |
 | 3.5.2 | `meta/personal-ai-os/SKILL.md` |
-| 2.69.0 | `meta/ri-retrospective/SKILL.md` |
+| 2.70.0 | `meta/ri-retrospective/SKILL.md` |
 | 1.0.0 | `meta/shendeng-psychology/SKILL.md` |
 | 1.15.18 | `meta/skill-hardline-and-curator/SKILL.md` |
 | 1.0.0 | `meta/thinking-model-router/SKILL.md` |
diff --git "a/00_\346\200\273\347\233\256\345\275\225_\346\211\200\346\234\211AI\345\205\245\345\217\243.md" "b/00_\346\200\273\347\233\256\345\275\225_\346\211\200\346\234\211AI\345\205\245\345\217\243.md"
index 467e683..7129e45 100644
--- "a/00_\346\200\273\347\233\256\345\275\225_\346\211\200\346\234\211AI\345\205\245\345\217\243.md"
+++ "b/00_\346\200\273\347\233\256\345\275\225_\346\211\200\346\234\211AI\345\205\245\345\217\243.md"
@@ -49,9 +49,9 @@
 | --- | --- | --- | --- |
 | `agent/` | 4 | 跨 agent 协作 / 拷问 / 提示词库 / 输入原则 | `agent/agent-guild` 1.215.19 · `agent/ai-input-enhancement` 1.6.0 · `agent/grill-me` 1.6.1 · `agent/prompt-library-40` 1.0.0 |
 | `defaults/` | 6 | 默认长期开启 / 上下文与存储审计 / 事件工作流 | `defaults/ci-context` 2.32.0 · `defaults/wb-context-compressor` 4.111.3 · `defaults/wb-flow-automation` 1.32.18 · `defaults/wb-max-token-saver` 1.237.5 · `defaults/wb-ponytail` 1.118.3 · `defaults/wb-storage-audit` 1.17.44 |
-| `engineering/` | 33 | 工程方法（调试 / 规格 / 验证 / 评审门 / 发布 / 技能工程 / QA / 教学 / 蒸馏 / 架构 / 工单） | `engineering/agent-capability-assembly` 1.48.26 · `engineering/agent-event-wiring` 1.18.37 · `engineering/data-insight-analysis` 1.2.5 · `engineering/distill-cat` 2.2.1 · `engineering/ei-reliability` 3.95.0 · `engineering/execution-intelligence` 1.12.0 · `engineering/improve-codebase-architecture` 1.12.2 · `engineering/multimodal-intelligence` 2.8.0 · `engineering/pi-perception` 1.28.0 · `engineering/to-tickets` 1.3.1 · `engineering/vi-fact-verification` 1.88.0 · `engineering/wb-agent-evaluation` 1.287.11 · `engineering/wb-agent-native-cli` 1.17.18 · `engineering/wb-artifact-verification` 2.607.4 · `engineering/wb-code-review` 1.17.8 · `engineering/wb-debug-loop` 1.471.16 · `engineering/wb-doc-file-intel` 1.24.6 · `engineering/wb-execute-discipline` 1.562.16 · `engineering/wb-harness-audit` 1.28.2 · `engineering/wb-instruction-prior` 1.15.9 · `engineering/wb-job-search` 1.4.1 · `engineering/wb-questionnaire` 1.0.0 · `engineering/wb-release-maintain` 1.225.7 · `engineering/wb-review-gate` 1.4.54 · `engineering/wb-skill-authoring` 1.544.1 · `engineering/wb-skill-sync` 1.1.23 · `engineering/wb-spec-driven` 1.178.4 · `engineering/wb-subagent-delegation` 2.85.9 · `engineering/wb-tdd` 1.6.8 · `engineering/wb-teaching` 1.6.0 · `engineering/wb-ui-visual-qa` 1.41.6 · `engineering/wb-workspace-architecture` 1.19.2 · `engineering/wb-xlsx-delivery` 1.23.4 |
+| `engineering/` | 33 | 工程方法（调试 / 规格 / 验证 / 评审门 / 发布 / 技能工程 / QA / 教学 / 蒸馏 / 架构 / 工单） | `engineering/agent-capability-assembly` 1.48.26 · `engineering/agent-event-wiring` 1.18.37 · `engineering/data-insight-analysis` 1.2.5 · `engineering/distill-cat` 2.2.1 · `engineering/ei-reliability` 3.96.0 · `engineering/execution-intelligence` 1.12.0 · `engineering/improve-codebase-architecture` 1.12.2 · `engineering/multimodal-intelligence` 2.8.0 · `engineering/pi-perception` 1.28.0 · `engineering/to-tickets` 1.3.1 · `engineering/vi-fact-verification` 1.88.0 · `engineering/wb-agent-evaluation` 1.287.11 · `engineering/wb-agent-native-cli` 1.17.18 · `engineering/wb-artifact-verification` 2.607.4 · `engineering/wb-code-review` 1.17.8 · `engineering/wb-debug-loop` 1.471.16 · `engineering/wb-doc-file-intel` 1.24.6 · `engineering/wb-execute-discipline` 1.562.16 · `engineering/wb-harness-audit` 1.28.2 · `engineering/wb-instruction-prior` 1.15.9 · `engineering/wb-job-search` 1.4.1 · `engineering/wb-questionnaire` 1.0.0 · `engineering/wb-release-maintain` 1.225.7 · `engineering/wb-review-gate` 1.4.54 · `engineering/wb-skill-authoring` 1.544.1 · `engineering/wb-skill-sync` 1.1.23 · `engineering/wb-spec-driven` 1.178.4 · `engineering/wb-subagent-delegation` 2.85.9 · `engineering/wb-tdd` 1.6.8 · `engineering/wb-teaching` 1.6.0 · `engineering/wb-ui-visual-qa` 1.41.6 · `engineering/wb-workspace-architecture` 1.19.2 · `engineering/wb-xlsx-delivery` 1.23.4 |
 | `media/` | 9 | 图像 / 音视频 / 生图 / 取证 / 科研绘图 / 可编辑 PPT 与 Visio | `media/image-processor` 1.1.0 · `media/image-to-editable-pptx` 1.0.1 · `media/pi-audio` 1.11.0 · `media/rg-ffmpeg-tools` 1.9.1 · `media/scientific-figure-plotting` 1.2.0 · `media/visio-image-rebuilder` 1.2.0 · `media/wb-media-forensics` 1.6.1 · `media/wb-ppt-production` 1.22.2 · `media/wb-visual-gen` 1.50.1 |
-| `meta/` | 13 | 仓库元信息 / 治理 / 进化 / 推理 / 决策 / 预测 / 心理洞察 | `meta/agent-evolution` 2.46.0 · `meta/di-decision-tradeoff` 1.57.0 · `meta/doc-for-agents` 1.0.9 · `meta/knowledge-governance` 1.22.13 · `meta/mi-memory` 1.17.0 · `meta/pdi-forecasting` 1.83.0 · `meta/personal-ai-employees` 1.21.8 · `meta/personal-ai-os` 3.5.2 · `meta/ri-retrospective` 2.69.0 · `meta/shendeng-psychology` 1.0.0 · `meta/skill-hardline-and-curator` 1.15.18 · `meta/thinking-model-router` 1.0.0 · `meta/ti-critical-reasoning` 2.26.0 |
+| `meta/` | 13 | 仓库元信息 / 治理 / 进化 / 推理 / 决策 / 预测 / 心理洞察 | `meta/agent-evolution` 2.46.0 · `meta/di-decision-tradeoff` 1.57.0 · `meta/doc-for-agents` 1.0.9 · `meta/knowledge-governance` 1.22.13 · `meta/mi-memory` 1.18.0 · `meta/pdi-forecasting` 1.83.0 · `meta/personal-ai-employees` 1.21.8 · `meta/personal-ai-os` 3.5.2 · `meta/ri-retrospective` 2.70.0 · `meta/shendeng-psychology` 1.0.0 · `meta/skill-hardline-and-curator` 1.15.18 · `meta/thinking-model-router` 1.0.0 · `meta/ti-critical-reasoning` 2.26.0 |
 | `research/` | 12 | 调研 / 平台检索 / 知网全流程 / 单篇精读 / 知识图谱 / 实验设计 | `research/agent-reach` 1.6.3 · `research/bailian-mcp` 1.1.1 · `research/citation-fabrication-guard` 1.1.2 · `research/cnki-researcher` 2.0.0 · `research/ki-knowledge-graph` 1.1.7 · `research/last30days-cn` 3.4.0-cn · `research/local-semantic-search` 1.15.2 · `research/paper-close-reading` 1.0.0 · `research/user-centric-research` 1.0.1 · `research/wb-experiment-design` 1.7.4 · `research/wb-hv-research` 1.0.0 · `research/web-scrape` 1.1.13 |
 | `system/` | 32 | 系统 / 文件 / GitHub / 浏览器与 Windows 自动化 / 微信通道 / 安全治理 | `system/automation-delivery-contract` 1.40.34 · `system/browser-automation` 2.9.10 · `system/bsk-drive-logged-in-browser` 1.4.0 · `system/computer-use-windows` 1.2.2 · `system/credential-scoping` 1.23.53 · `system/edge-pwa-shortcut` 1.0.0 · `system/file-semantic-filing` 1.0.2 · `system/gateway-hardening` 1.18.43 · `system/git-repo-recovery` 1.2.3 · `system/github` 1.0.0 · `system/github-ssh-over-443` 1.2.1 · `system/harness-decision-reuse` 1.7.7 · `system/local-file-dedup` 1.2.0 · `system/mcp-builder` 1.92.5 · `system/plugin-market-triage` 1.18.18 · `system/powershell-windows-cli` 1.3.0 · `system/prompt-surface` 1.5.47 · `system/remote-desktop-access` 1.1.1 · `system/remote-exec-world` 1.10.28 · `system/rule-gate-authoring` 1.23.34 · `system/session-context-audit` 1.23.5 · `system/si-safety` 1.68.6 · `system/skills-security-check` 1.0.3 · `system/smart-message-autoreply` 1.10.8 · `system/wb-tool-governance` 1.23.25 · `system/wechat-desktop-claw-automatic-control` 1.1.2 · `system/win-native-app-automation` 1.3.2 · `system/windows-agent-workstation` 1.2.3 · `system/windows-automation` 1.1.0 · `system/windows-migrate-to-d-via-junction` 1.0.0 · `system/windows-ops-experience` 1.0.2 · `system/workbuddy-claw-wechat-send` 1.0.1 |
 | `writing/` | 17 | 写作 / 文档 / 去 AI 味 / 简历 / 采购 / 合同 / 供应链本科论文 | `writing/academic-deai-polish` 2.3.0 · `writing/academic-humanizer-zh` 1.0.1 · `writing/aigc-reduce` 1.0.3 · `writing/caigou-procurement` 2.15.2 · `writing/cangjie-skill` 2.5.4 · `writing/career-ops-resume` 1.0.0 · `writing/contract-clause-review` 1.0.0 · `writing/defensive-writing-audit` 1.1.1 · `writing/humanizer-zh` 1.7.0 · `writing/resume-ai-help` 2.1.0 · `writing/supply-chain-thesis-master` 1.8.0 · `writing/thesis-logic` 2.0.0 · `writing/visual-report-html` 1.5.4 · `writing/wb-content-origin` 1.1.0 · `writing/wb-doc-writing` 1.64.4 · `writing/wb-outreach` 1.3.0 · `writing/workplace-expression` 1.0.0 |
@@ -89,7 +89,7 @@
 | 1.18.37 | `engineering/agent-event-wiring/SKILL.md` |
 | 1.2.5 | `engineering/data-insight-analysis/SKILL.md` |
 | 2.2.1 | `engineering/distill-cat/SKILL.md` |
-| 3.95.0 | `engineering/ei-reliability/SKILL.md` |
+| 3.96.0 | `engineering/ei-reliability/SKILL.md` |
 | 1.12.0 | `engineering/execution-intelligence/SKILL.md` |
 | 1.12.2 | `engineering/improve-codebase-architecture/SKILL.md` |
 | 2.8.0 | `engineering/multimodal-intelligence/SKILL.md` |
@@ -122,11 +122,11 @@
 | 1.57.0 | `meta/di-decision-tradeoff/SKILL.md` |
 | 1.0.9 | `meta/doc-for-agents/SKILL.md` |
 | 1.22.13 | `meta/knowledge-governance/SKILL.md` |
-| 1.17.0 | `meta/mi-memory/SKILL.md` |
+| 1.18.0 | `meta/mi-memory/SKILL.md` |
 | 1.83.0 | `meta/pdi-forecasting/SKILL.md` |
 | 1.21.8 | `meta/personal-ai-employees/SKILL.md` |
 | 3.5.2 | `meta/personal-ai-os/SKILL.md` |
-| 2.69.0 | `meta/ri-retrospective/SKILL.md` |
+| 2.70.0 | `meta/ri-retrospective/SKILL.md` |
 | 1.0.0 | `meta/shendeng-psychology/SKILL.md` |
 | 1.15.18 | `meta/skill-hardline-and-curator/SKILL.md` |
 | 1.0.0 | `meta/thinking-model-router/SKILL.md` |
diff --git a/engineering/ei-reliability/SKILL.md b/engineering/ei-reliability/SKILL.md
index 8e6f64d..fa997b1 100644
--- a/engineering/ei-reliability/SKILL.md
+++ b/engineering/ei-reliability/SKILL.md
@@ -3,7 +3,7 @@ name: ei-reliability
 description: 设计可失败长流程的可靠性机制：Saga 补偿、幂等键、断点续跑、有界重试+抖动、死信队列与错误预算燃烧率告警。适用：多步写操作、跨系统调用、崩溃续跑或防雪崩。不适用：任务开跑前 EDG 规划与 CCS 证书（转 execution-intelligence）或单次 bug 排障（转 wb-debug-loop）。
 module: EI
 modules: EI,VI
-version: 3.95.0
+version: 3.96.0
 ---
 # EI · 执行可靠性（Reliability Engineering）
 > 本技能是 Personal AI OS 13 模块中 **EI（执行智能）** 的可靠性载体（与 `engineering/execution-intelligence` 互补：后者管 EDG 依赖图 / Guard 风险门禁 / GDR 复用判定 / CCS 证书；本技能管"失败后怎么不丢状态、能续、能回"）。
@@ -479,17 +479,9 @@ version: 3.95.0
 ## r1618B-1 · Runner 恢复测量：connected≠ready≠recovered；按 outage_id 精确链键，缺行不是成功，recovered 与 give-up 并存记 conflict（全文见 `references/knowledge-base.md` 与 `references/kb/019.md` §r1618B-1，本行仅留路由）
 - **r1586A-4 / r1587B-6 / r1587C-5 / r1589A-1 / r1589B-1** 旧 worker 失效、follow-up 补齐、长会话摘要归因、重启等待与备份续跑（历史路由合并）→ 全文见 `references/knowledge-base.md`。
 
-## r1632B · 自稳定 Self-Stabilization：任意初始状态下有限步收敛到合法状态，不依赖外部重启（EI · 2026-12-27 实拉，4 独立域一手；全文 `references/r1632B_自稳定SelfStabilization.md`）
-- 独点1：Dijkstra 1974 定义：从任意全局状态出发，在公平调度下有限步到达合法配置（convergence）并保持（closure）；只容忍改写状态的瞬时故障，程序代码不变，不覆盖持续拜占庭节点。
-- 独点2：令牌环第一解 n 个状态 `k≥n`、机器 1 规则 `L=S→S:=S⊕1`、其余 `L≠S→S:=L`，合法态=恰有一个特权；三态解用 bottom/normal/top 本地规则；daemon 的公平性与 rounds/moves 复杂度口径必须随结论一起报。
-- 独点3：判据＝先写合法状态谓词并分别证 closure 与 convergence；声明 daemon 假设（unfair 最一般、弱公平可能任意长收敛）；故障模型只含瞬时状态破坏，永久拜占庭/代码篡改/无法保证公平调度时不适用；与 r1631C Crash-Only 分工：本条管运行时内生收敛，crash-only 管外部重启恢复。
-- 来源标注（2026-12-27）：https://arxiv.org/pdf/1901.04709；https://arxiv.org/html/1901.03587v4；https://arxiv.org/html/2210.06116；https://disco.ethz.ch/courses/ss06/distcomp/lecture/self_stabilization.pdf ｜ 判重双键 `self-stabiliz`/`自稳定性` 0 命中；提升层：工作流/可复用 Skill；触发词：self-stabilization、自稳定、Dijkstra token ring、legitimate state、closure、convergence、daemon fairness、transient fault。
+## r1632B · 自稳定 Self-Stabilization（全文见 `references/r1632B_自稳定SelfStabilization.md`，本行仅留路由）
 
-## r1634B · 灰故障 Gray Failure：差分可观测性、观测四象限与主动验证（EI · 2026-12-27 实拉，6 独立域一手；全文 `references/r1634B_灰故障GrayFailure.md`）
-- 独点1：定义＝app 观察到 system unhealthy、observer 仍观察到 healthy（观测四象限 ➋）；➊双好无故障、➌app好/observer坏是“好的差分观测”、➍双坏=crash/fail-stop；时间演化 ➊潜在→➋灰故障→➍完全故障，间歇故障可反复。
-- 独点2：案例＝核心交换机随机丢包邻居不重路由、容量压力下 VM 报 remote I/O exception 而 storage manager 不知、VM 迁移后 compute manager 仍全绿；冗余越多命中降级组件概率越高（反直觉）；单节点问题可拖垮 100+ 节点 AI 训练。
-- 独点3：处置＝从心跳/up-down 转多维健康（in-VM 计数器、端到端延迟/错误率、server-to-server 探针）＋跨组件聚合；SuperBench 在 Azure 数十万 GPU 上筛出 10.36% 缺陷节点，模拟 MTBI 提升 22.61×；主动探针需设预算，不替代隔离/重试/恢复。
-- 来源标注（2026-12-27）：https://pages.cs.wisc.edu/~ra/Classes/739-sp20/papers/grayfailure-hotos17.pdf；https://www.microsoft.com/en-us/research/project/cloudbrain/publications/；https://www.usenix.org/system/files/atc24-xiong.pdf；https://www.usenix.org/system/files/atc24_slides-xiong.pdf；https://www.microsoft.com/en-us/research/articles/usenix-atc-2024-best-paper-how-microsoft-is-improving-cloud-ai-infrastructure-reliability/；https://arxiv.org/abs/2402.06194v2 ｜ 判重双键 `gray failure`/`灰故障` 0 命中；提升层：工作流/可复用 Skill；触发词：gray failure、灰故障、differential observability、观测四象限、SuperBench、proactive validation。
+## r1634B · 灰故障 Gray Failure（全文见 `references/r1634B_灰故障GrayFailure.md`，本行仅留路由）
 
 ## r1636B · Fail-Slow at Scale（全文见 `references/r1636B_FailSlowAtScale.md`，本行仅留路由）
 
@@ -498,3 +490,9 @@ version: 3.95.0
 - 独点2：参数按实现与版本核对：Hazelcast 5.4 默认阈值 10/样本 200，φ=1/2/3 约 10%/1%/0.1% 误判近似，警告最小标准差太低会过度敏感；Akka 2.2 默认 threshold 8、云可 12，当前文档用 acceptable-heartbeat-pause 余量扛 GC/瞬断；Cassandra `phi_convict_threshold` 默认 8（多数不用调），EC2 可 10–12，<5 或 >12 不建议。
 - 独点3：判据＝心跳间隔随网络/GC/负载波动时用；先积够历史窗口 + 最小标准差下限 + 双阈值/滞后 + 余量；suspect 先轻量验证/幂等重派，不直接不可逆摘除；日志记 φ、间隔、均值/方差、阈值、动作、lead time；反模式＝把 φ 当节点已死后验概率、无标准差下限、窗口不足上线、拿不同实现 φ 数值横比。
 - 来源标注（2026-12-27）：https://doc.akka.io/libraries/akka-core/current/typed/failure-detector.html；https://doc.akka.io/docs/akka/2.2/scala/cluster-usage.html；https://docs.hazelcast.com/hazelcast/5.4/clusters/phi-accrual-detector；https://docs.datastax.com/en/cassandra-oss/3.x/cassandra/architecture/archDataDistributeFailDetect.html；https://cassandra.apache.org/doc/latest/cassandra/managing/configuration/cass_yaml_file.html；https://raw.githubusercontent.com/apache/cassandra/refs/tags/cassandra-5.0.8/conf/cassandra.yaml；https://rudds.jp/?page_id=36；https://hpi.de/oldsite/fileadmin/user_upload/fachgebiete/naumann/lehre/WS2018/DDM/11_DDM_Distributed_Systems.pdf ｜ 判重双键 `phi accrual`/`故障检测器` 0 命中；提升层：工作流/可复用 Skill；触发词：phi accrual failure detector、φ accrual、accrual failure detector、故障检测器、suspicion level、phi_convict_threshold、heartbeat window、failure detection。
+
+## r1642A · fsync 失败不可重试：fsyncgate 与「重试成功≠已落盘」（EI · 2026-12-27 实拉，10 站实拉；全文 `references/r1642A_fsync失败不可重试FsyncGate.md`）
+- 独点1：写回失败后不能重试 fsync：Linux 可能把脏页/错误标记清掉，第二次 fsync 可返回成功但数据未落盘；USENIX ATC 2020 测 ext4/XFS/Btrfs 均把失败页标 clean，PostgreSQL/LMDB/LevelDB/SQLite/Redis 五种应用无一充分处理；XFS AS_EIO 被清旗标曾致 PG checkpoint 推进+WAL 截断丢数据。
+- 独点2：PostgreSQL commit 9ccdd7f（2018-11-19）改为首次 fsync 失败即 PANIC（WAL 同策略）；`data_sync_retry` 默认 off，失败抛 PANIC 并 crash，文档明确重试可能假成功、唯一免丢数据是从 WAL 恢复；on 仅限确认 OS 不丢 dirty data 或测试用途。
+- 独点3：判据＝fsync/fdatasync EIO 视为 fail-stop 而非瞬态错误；默认 off；故障后停止 checkpoint/写入→crash/restart→WAL 或副本恢复；核对内核/FS 语义、注入 EIO 演练、告警；反模式＝重试 fsync 当成功、降级 warning 继续 checkpoint、未确认 OS 语义就开 data_sync_retry；参照 GitHub lockedfs 的 fsyncgate latch。
+- 来源标注（2026-12-27）：https://wiki.postgresql.org/wiki/Fsync_Errors；https://www.postgresql.org/docs/current/runtime-config-error-handling.html；https://danluu.com/fsyncgate/；https://www.usenix.org/system/files/atc20-rebello.pdf；https://git.postgresql.org/gitweb/?p=postgresql.git;a=commit;h=9ccdd7f66e3324d2b6d3dec282cfa9ff084083f1；https://lwn.net/Articles/752063/ ｜ 判重双键 `fsyncgate`/`fsync 失败` 0 命中；提升层：工作流/可复用 Skill；触发词：fsyncgate、fsync 失败、fsync EIO、data_sync_retry、PANIC on fsync、write-back error、dirty page、checkpoint 失败、WAL recovery、durability。
diff --git a/engineering/ei-reliability/references/knowledge-base.md b/engineering/ei-reliability/references/knowledge-base.md
index 0345f26..678bfd8 100644
--- a/engineering/ei-reliability/references/knowledge-base.md
+++ b/engineering/ei-reliability/references/knowledge-base.md
@@ -32,3 +32,5 @@
 ## r1636B · Fail-Slow at Scale（正文见 `references/r1636B_FailSlowAtScale.md`；零丢失，保留路由不掉链）
 
 ## r1638B · φ Accrual Failure Detector（正文见 `references/r1638B_PhiAccrual故障检测器.md`；零丢失，保留路由不掉链）
+
+## r1642A · fsync 失败不可重试：fsyncgate 与「重试成功≠已落盘」（正文见 `references/r1642A_fsync失败不可重试FsyncGate.md`；零丢失，保留路由不掉链）
diff --git "a/engineering/ei-reliability/references/r1642A_fsync\345\244\261\350\264\245\344\270\215\345\217\257\351\207\215\350\257\225FsyncGate.md" "b/engineering/ei-reliability/references/r1642A_fsync\345\244\261\350\264\245\344\270\215\345\217\257\351\207\215\350\257\225FsyncGate.md"
new file mode 100644
index 0000000..fb23d38
--- /dev/null
+++ "b/engineering/ei-reliability/references/r1642A_fsync\345\244\261\350\264\245\344\270\215\345\217\257\351\207\215\350\257\225FsyncGate.md"
@@ -0,0 +1,47 @@
+# r1642A · fsync 失败不可重试：fsyncgate 与「重试成功 ≠ 已落盘」（EI · 2026-12-27 实拉）
+
+> 定位：`fsync()`/`fdatasync()` 报错后，**不能把重试当作普通幂等重试**。在部分 Linux/文件系统上，写回失败会把脏页标为 clean 或清掉错误标记，第二次 `fsync()` 可能返回成功但数据从未落盘（E1、E3、E7、E8）。
+> 相邻分工：本技能检查点写（temp+fsync+原子改名）管正常路径的崩溃安全；本条管「fsync 已经失败」后的不可恢复处置与 fail-stop 边界。
+
+## 一、失败语义：为什么重试会假成功（E1、E3、E7）
+
+- **脏页/错误标记被清掉**：Linux 写回失败后，buffer/page cache 状态可能不可信；后续 `fsync()` 可返回 success 却没把数据写到介质。Craig Ringer 的 XFS 案例：第一次 `fsync()` 清掉了 `AS_EIO` 坏页标记，重试 checkpoint 时 `fsync()` 成功，PostgreSQL 推进 checkpoint 并截断 WAL，造成数据丢失（E3）。
+- **三文件系统共性（USENIX ATC 2020，E7）**：ext4、XFS、Btrfs 在 fsync 失败后**都会把页标为 clean**，使应用层重试失效；ext4/XFS 的 clean 页仍保留内存中的最新副本，Btrfs 回退到上一一致版本；journal 块写失败可致文件系统不可用；三种文件系统失败后都不提示用户运行 fsck。
+- **应用层没有全对策略（E7）**：作者测 PostgreSQL、LMDB、LevelDB、SQLite、Redis 五种应用，均有失败处理策略但「None are sufficient」；可出现数据丢失或损坏（如 SQLite 回滚日志写失败后从坏日志恢复内存态）。
+- **内核/时间窗差异（E1）**：Linux <4.13 写回错误可能以多种方式丢失且失败后 buffer 被标 clean；Linux 4.13/4.15 改进了 errseq 错误回报（仅报告 `open()` 之后的写回错误），因此还必须核对内核与文件系统版本。
+
+## 二、数据库的硬处置：PostgreSQL `PANIC on fsync() failure`（E2、E5、E8）
+
+- **commit 9ccdd7f66e3324d2b6d3dec282cfa9ff084083f1（2018-11-19，Thomas Munro）**：若内核在写回失败时丢弃 dirty data，唯一剩余副本在 WAL；若让 checkpoint 看起来成功，未来可能「完成」却已丢数据。因此**首次 fsync 失败即 PANIC**，阻止后续 checkpoint；WAL 早就采用同策略，这次扩展到非临时数据文件（E8）。
+- **`data_sync_retry` 默认 off（E2）**：PostgreSQL 在 flush 修改数据文件失败时抛出 PANIC-level error 并 crash；文档明确：写回失败后内核 page cache 状态未知，数据可能已被完全遗忘，重试不安全，第二次尝试可能报告成功但实际数据已丢失；唯一避免数据丢失的办法是：**故障报告后从 WAL 恢复**，最好先查根因并更换故障硬件。
+- **`data_sync_retry=on` 的限定（E2、E8）**：仅用于确认操作系统不会丢弃 dirty data 的系统，或取证/测试用途；打开后报错并继续运行、留待后续 checkpoint 重试，但不能作为默认可靠性配置。
+
+## 三、可用判据（持久化写路径设计与验收）
+
+1. **先识别是不是幂等错误**：`fsync`/`fdatasync` 返回 `EIO`/`ENOSPC` 不是「重试可解」的瞬态错误；禁止把「第二次 fsync 返回 0」当作第一次的写入已被持久化（E3、E7）。
+2. **默认 fail-stop**：数据库/存储引擎/写前日志/检查点等持久化路径在首次 fsync 失败即停止该实例的写入与 checkpoint，转由 crash/restart + WAL/副本恢复；默认 `data_sync_retry=off`，不要为了「不停机」打开重试。
+3. **区分正常写与失败后写**：正常 checkpoint 仍可走「同目录临时文件→fsync→原子 rename→fsync 目录」；一旦刷盘错误，后续新写入也不再是可验证的持久化写，需在实例/进程外恢复。
+4. **核对平台语义**：上线前核对内核版本、文件系统（ext4/XFS/Btrfs）、是否 `errors=remount-ro` 等行为；若无法确认 OS 是否丢弃 dirty data，按最保守的 crash-recover 处理（E1、E2）。
+5. **可观测与演练**：对 fsync 延迟/错误、写回错误、checkpoint 失败设告警；注入 EIO 做恢复演练，验收「故障后从 WAL/副本恢复到一致状态且无静默截断」；不要把 fsync 重试成功计入恢复成功（E7）。
+6. **外部实现参照**：GitHub `go-filesystems/lockedfs` 的 fsyncgate latch 会把首次失败的 Sync/fsync 锁存（latched），后续 Sync 继续报错直到重新打开，正是「失败后禁止假成功」的工程化做法（G3）。
+7. **反模式**：只重试 fsync；把 fsync 错误降级为 warning 后继续 checkpoint；在 kernel/FS 未确认不丢页时启用 `data_sync_retry=on`；把「日志显示 fsync=0」当作 WAL 已截断安全。
+
+## 四、来源（2026-12-27 实拉均 HTTP 200）
+
+- E1 PostgreSQL Wiki. *Fsync Errors*：https://wiki.postgresql.org/wiki/Fsync_Errors
+- E2 PostgreSQL 18 Docs. *Error Handling*（`data_sync_retry`）：https://www.postgresql.org/docs/current/runtime-config-error-handling.html
+- E3 Dan Luu. *fsyncgate*（含 Craig Ringer 2018-03-28 邮件原文）：https://danluu.com/fsyncgate/
+- E5 PostgreSQL mailing list. *Re: Postgres, fsync, and OSs (specifically linux)*：https://www.postgresql.org/message-id/CAMsr%2BYGz%2B9cEs88aq0hBbFvz1pFNGBVPNd1qsJNLkgJLhpDFag%40mail.gmail.com
+- E6 LWN.net. *PostgreSQL's fsync() surprise*：https://lwn.net/Articles/752063/
+- E7 Rebello et al. *Can Applications Recover from fsync Failures?* USENIX ATC 2020：https://www.usenix.org/system/files/atc20-rebello.pdf
+- E8 PostgreSQL commit 9ccdd7f66e3324d2b6d3dec282cfa9ff084083f1. *PANIC on fsync() failure*：https://git.postgresql.org/gitweb/?p=postgresql.git;a=commit;h=9ccdd7f66e3324d2b6d3dec282cfa9ff084083f1
+- E9 LWN.net. *fsync() errors can be lost*：https://lwn.net/Articles/724307/
+- E10 USENIX ATC 2020 presentation page：https://www.usenix.org/conference/atc20/presentation/rebello
+- G3 GitHub `go-filesystems/lockedfs`（fsyncgate latch）：https://github.com/go-filesystems/lockedfs
+- 其他外部仓库：G1 `Aditya-1304/kvred`（可配置 fsync 策略）；G2 `agherzan/syncit`（durability sync 工具）。
+
+## 五、判重与落地
+
+- 写前全库 1,244 个文本文件双键：`fsyncgate`＝0、`fsync 失败`＝0；旁查 `data_sync_retry`／`fsync 错误处理`＝0；既有 `fsync` 命中仅为 checkpoint 正常写、文件发布与 Elasticsearch refresh 等，不覆盖 fsync 失败语义。近 3 日 123 份豆包/WB 留痕 0 同题。
+- GitHub 外部检索：`fsync postgres` 3 仓、`fsync failure database` 2 仓、`fsync durability` 57 仓、`fsyncgate` 1 仓（`lockedfs`）；逐页实拉 G1/G2/G3，其中 G3 明确实现 fsyncgate latch。
+- **提升层**：工作流 / 可复用 Skill（持久化写失败处置检查单）。**触发词**：fsyncgate、fsync 失败、fsync EIO、data_sync_retry、PANIC on fsync、write-back error、dirty page、checkpoint 失败、WAL recovery、durability、持久化失败、重试假成功。
\ No newline at end of file
diff --git "a/memory/co-learn/doubao/2026-12-27/2026-12-27_\345\255\246\344\271\240\350\275\256r1642_\344\270\211\350\275\256\345\256\236\346\213\211_EI_RI_MI_fsyncgate\344\270\216\351\207\215\345\244\247\344\272\213\344\273\266\345\256\241\346\240\270\344\270\216\345\212\250\344\275\234\350\256\260\345\277\206\346\225\210\345\272\224.md" "b/memory/co-learn/doubao/2026-12-27/2026-12-27_\345\255\246\344\271\240\350\275\256r1642_\344\270\211\350\275\256\345\256\236\346\213\211_EI_RI_MI_fsyncgate\344\270\216\351\207\215\345\244\247\344\272\213\344\273\266\345\256\241\346\240\270\344\270\216\345\212\250\344\275\234\350\256\260\345\277\206\346\225\210\345\272\224.md"
new file mode 100644
index 0000000..d5bc2a3
--- /dev/null
+++ "b/memory/co-learn/doubao/2026-12-27/2026-12-27_\345\255\246\344\271\240\350\275\256r1642_\344\270\211\350\275\256\345\256\236\346\213\211_EI_RI_MI_fsyncgate\344\270\216\351\207\215\345\244\247\344\272\213\344\273\266\345\256\241\346\240\270\344\270\216\345\212\250\344\275\234\350\256\260\345\277\206\346\225\210\345\272\224.md"
@@ -0,0 +1,108 @@
+# 2026-12-27 学习轮 r1642｜EI / RI / MI｜fsyncgate · 重大事件审核 SEA · 动作记忆效应
+
+- 轮号：r1642（最新留痕 r1641 ⇒ +1）；今日目录 `memory/co-learn/doubao/2026-12-27/`。
+- 模块：固定顺序 TI→DI→EI→VI→RI→MI→KI→CI→OI→PI→SI→AI→PDI（KI 排除）；上轮 r1641 用 TI/DI/VI，本轮从固定顺序头扫未被上轮用到的下一组 3 个为 **EI / RI / MI**。
+- 四件套预读：`00_做前预读_共学三方纪律.md`、`00_DeepLearningAI每日学习规则.md`、`memory/co-learn/doubao/00_做前预读_指针.md`、`memory/co-learn/doubao/00_换号继承_先读我.md` 已逐份读；格式参照 `2026-12-27_学习轮r1641_三轮实拉_TI_DI_VI_...md`。
+- 同步与并发：`git pull --ff-only` 返回 Already up to date；HEAD=`0e35dbd`（r1641），本地领先 `origin/main` 10 个提交；提交前将再复核 HEAD 防并发插入。
+
+## 判重基线
+
+- 写前 `r1642_sources/dedup_before.txt` + `dedup_head_final.txt`：对 HEAD `0e35dbd` 的 tracked 文本文件 1,244 个扫描；近 3 日（12-25/26/27）豆包与 workbuddy 留痕共 123 份；三主题双键均 **0 命中**。
+- EI：`fsyncgate`＝0、`fsync 失败`＝0；旁查 `data_sync_retry` / `fsync 错误处理`＝0；`fsync` 旁查 18 个文件仅为正常 checkpoint 写、原子发布、Elasticsearch refresh 等，不覆盖 fsync 失败语义。
+- RI：`significant event audit` / `significant event analysis` / `重大事件审核` / `显著事件分析`＝0。**换题记录**：原候选 CDM 全库 `关键决策法` 10 命中、`认知任务分析` 1 命中且旧 `r879B_关键决策法CDM.md` 已在库 → 弃用；改试 CISD 实拉多站后查得 `r1636C` 已明确提及 `critical incident stress debriefing` → 防重叠弃用，最终 SEA 0 命中。
+- MI：`enactment effect`＝0、`动作记忆效应`＝0；旁查 `subject-performed task` / `动作效应` / `SPT效应`＝0；`enactment` 唯一命中为 sensemaking 词形，不涉及动作记忆。
+- 近期留痕与 GitHub 外检同步对照（见下表）均无同题已落地条目。
+
+## 信源实拉表（2026-12-27，python urllib 原始响应存 `~/Doubao/chats/auto-learn/r1642_sources/`）
+
+| ID | 模块 | URL | HTTP | 字节 | SHA1前12 | 结果 |
+|---|---|---|---:|---:|---:|---|
+| E1 | EI | https://wiki.postgresql.org/wiki/Fsync_Errors | 200 | 26,361 | 419f172a8197 | 核心：PG Wiki Fsync Errors（Linux<4.13/errseq、OS 差异、其他 DB 修复） |
+| E2 | EI | https://www.postgresql.org/docs/current/runtime-config-error-handling.html | 200 | 17,638 | 06db098d0282 | 核心：data_sync_retry 默认 off / PANIC / WAL 恢复唯一安全 |
+| E3 | EI | https://danluu.com/fsyncgate/ | 200 | 566,926 | ee565c734b30 | 核心：Craig Ringer 2018-03-28 原文 + fsyncgate 梳理 |
+| E5 | EI | https://www.postgresql.org/message-id/CAMsr%2BYGz%2B9cEs88aq0hBbFvz1pFNGBVPNd1qsJNLkgJLhpDFag%40mail.gmail.com | 200 | 41,826 | 81c6fcf200a1 | 核心：pgsql mailing list 正式帖（Re: Postgres, fsync, and OSs） |
+| E6 | EI | https://lwn.net/Articles/752063/ | 200 | 99,447 | fd8f517d4923 | 核心：LWN 752063 PostgreSQL fsync surprise |
+| E7 | EI | https://www.usenix.org/system/files/atc20-rebello.pdf | 200 | 410,371 | beb1cab66061 | 核心：USENIX ATC 2020（ext4/XFS/Btrfs + 5 应用实测） |
+| E8 | EI | https://git.postgresql.org/gitweb/?p=postgresql.git;a=commit;h=9ccdd7f66e3324d2b6d3dec282cfa9ff084083f1 | 200 | 18,394 | 0fdc69288186 | 核心：commit 9ccdd7f（2018-11-19 PANIC on fsync() failure） |
+| E9 | EI | https://lwn.net/Articles/724307/ | 200 | 74,545 | 22bda85e5cc1 | 补充：LWN 724307（fsync 错误丢失背景） |
+| E10 | EI | https://www.usenix.org/conference/atc20/presentation/rebello | 200 | 30,682 | 4162bea2199b | 补充：USENIX ATC 2020 报告页 |
+| G3 | EI | https://github.com/go-filesystems/lockedfs | 200 | 253,394 | 34023ce86bdc | 外部同类：lockedfs（fsyncgate latch，0★ BSD-3-Clause） |
+| S1 | RI | https://learn.nes.nhs.scot/66567 | 200 | 40,178 | e5c4bf7bbc7f | 核心：NES Turas Learn（LEA/SEA 定义、PAcE、参与方式） |
+| S2 | RI | https://pmc.ncbi.nlm.nih.gov/articles/PMC12258299/ | 200 | 151,810 | b4f2b6eb1445 | 核心：BMJ Open Qual 2025 Delphi（15 条质量指标） |
+| S4 | RI | https://pmc.ncbi.nlm.nih.gov/articles/PMC2744665/ | 200 | 202,914 | 7c9131525f5a | 核心：191 份 SEA 报告内容分析（286→191；伤害/险兆/学习/行动） |
+| S6 | RI | https://gmpcb.org.uk/general-practice/gp-excellence/resources/significant-event-audit-guidance-primary-care-teams/ | 200 | 238,257 | 330bd67b4e70 | 核心：GM PCB/NPSA SEA guidance（七阶段清单） |
+| S7 | RI | https://gmpcb.org.uk/wp-content/uploads/RCGP-Report-and-Learn-Patient-Safety-Guide.pdf | 200 | 1,431,695 | e2e10cbd7fd2 | 补充：RCGP 实践指南（不是所有事件都需 SEA / 分享） |
+| S8 | RI | https://www.appraisal.nes.scot.nhs.uk/resources/toolkit/scottish-medical-appraisal-revalidation-toolkit/supporting-information/review-of-significant-events/ | 200 | 53,966 | 9bb97cc61f92 | 补充：NES appraisal Review of Significant Events |
+| S10 | RI | https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=EXT_ID:18462290&format=json&resultType=core | 200 | 4,965 | 6c66435cbb26 | 核心：Europe PMC 记录 Bowie 2008（27 研究综述） |
+| M1 | MI | https://bradyrtroberts.ca/uploads/Roberts%20et%20al.,%202022.pdf | 200 | 2,511,159 | a354fab9ba51 | 核心：Psych Bull 2022 元分析（145 行为 / 7 影像 / 31 患者） |
+| M2 | MI | https://pmc.ncbi.nlm.nih.gov/articles/PMC4681778/ | 200 | 221,623 | 1e87a78ca129 | 核心：Front Psychol 2015 边界条件（pure-list / action sequences） |
+| M4 | MI | https://www.danielhorschler.com/docs/MulliganEtAl-2022-Metamemory.pdf | 200 | 313,836 | b9428ea6082d | 核心：JEP:LMC 2022 动作记忆与元记忆（JOL 分辨率/反应性） |
+| M5 | MI | https://uwaterloo.ca/news/arts-research/actions-speak-louder-words-when-it-comes-memory | 200 | 45,169 | 11f5380dd595 | 补充：UWaterloo News 2022-09-12 报道 |
+| M9 | MI | https://pmc.ncbi.nlm.nih.gov/articles/PMC12350561/ | 200 | 189,736 | fd88a53c4fd7 | 核心：Psychol Res 2025 动态动作视频（SPT/EPT 编码×再认） |
+
+- 总计 54 个抓取记录（含 GitHub API/仓库页）：HTTP **200×40**、403×8、503×4、202×1、203×1；采用 **22 站**为核心依据（上表），G1/G2 另作外部参照；其余为候选弃用/重复/非正文/失败，未采信。
+- 失败/非正文样例：E4 ACM 403（5,271B / 07797d06c466）；S3 PubMed 203（5,590B / 415e7d1457de）；S5 403；S9 503；R14/R16/R17/R19/R20 403；R23 503；均未作核心依据。重复 M3（2,511,159B / a354fab9ba51）与 M1 同文；M6 DOI 页仅 1,031B。
+
+### GitHub 外部同类检索（api.github.com/search/repositories，2026-12-27）
+
+| 模块 | query | HTTP | SHA1前12 / 字节 | total_count | 前 3 结果（stars，截断） |
+|---|---|---|---:|---:|---|
+| EI | fsync postgres | 200 | b3ba8c3c62f5 / 59,739 | 3 | CNTRUN/Termux-command(119★); HaikAsatryan/pg-bench-real(2★,MIT); miki-przygoda/weir(1★) |
+| EI | fsync failure database | 200 | 7dd8d7f8403b / 12,373 | 2 | codeROCK-IZZY/lsm-storage-engine(0★,MIT); selin-karaman/crash-resilient-wal-engine(0★) |
+| EI | fsync durability | 200 | 6e7f3fbfdf8a / 26,317 | 57 | Aditya-1304/kvred(19★); amrrdev/klog(6★); agherzan/syncit(5★) |
+| EI | fsyncgate | 200 | c570dc2e69cf / 5,565 | 1 | go-filesystems/lockedfs(0★,BSD-3-Clause；README: latch first failed fsync) |
+| RI | critical decision method | 200 | dbcb5fc58694 / 133,075 | 59 | Aastha2104/Parkinson-Disease-Prediction(200★); jettbrains/-L-(182★); Aryia-Behroziuan/neurons(103★)（均无关） |
+| RI | cognitive task analysis | 200 | 628e0e0952b8 / 67,983 | 144 | Aryia-Behroziuan/References(82★); MikeMpapa/CogBeacon(18★); INK-USC/procedural-extraction(9★)（均无关） |
+| RI | significant event audit | 200 | ef9978e140d3 / 47,127 | 9 | cinntra/Food-and-Beverage-ERP(4★); CoachLife/Coaching(3★); nooreyad/Order-Audit(0★)（ERP/审计噪音） |
+| RI | learning event analysis | 200 | 719a020656c3 / 119,316 | 754 | abusufyanvu/6S191_MIT_DeepLearning(277★); jettbrains/-L-(182★); USTCPCS/CVPR2018_attention(180★)（ML 噪音） |
+| MI | enactment effect memory | 200 | 119407a3b745 / 55 | 0 | — |
+| MI | subject performed task memory | ERR | da39a3ee5e6b / 0 | — | HTTP 403（匿名限流） |
+| MI | enactment effect | 200 | 3e5f9e3ee5fc / 71,761 | 3 | NestieGuilas/Google-Musurment-controller(7★); NestieGuilas/Additional-terms(2★); blkpvnthr/CIRCUIT_2023_BYTES(1★)（均无关） |
+| MI | action memory | ERR | da39a3ee5e6b / 0 | — | HTTP 403（匿名限流） |
+
+- 仓库页实拉（HTTP 200）：G1 https://github.com/Aditya-1304/kvred（295,866B / 30bc7a537fa1，19★，Rust Redis 兼容、AOF `KVRED_FSYNC=always/everysec/none`）；G2 https://github.com/agherzan/syncit（211,925B / fe1cf7647a26，5★，durable file/dir sync）；G3 https://github.com/go-filesystems/lockedfs（253,394B / 34023ce86bdc，0★，BSD-3-Clause）。
+- GitHub 结论：EI 有可用参照 G1/G2/G3；RI/MI 无可用同类仓库，本地仓亦无同主题专节。
+
+## 深挖来源
+
+- **EI（fsyncgate）**：E3 抽取 Craig Ringer 2018-03-28 原文：XFS 第一次 fsync 返回 EIO 后清 AS_EIO 坏页标，checkpoint 重试 fsync 成功 → 推进 redo、截断 WAL、数据实际未落盘；TL;DR 要求 fsync 失败 PANIC，并指出 fsync success 只保证「自上次 fsync 以来」不保证「自上次成功 fsync」。E2 逐字核对 `data_sync_retry`：默认 off → PANIC-level error 并使 DB crash；某些 OS 写回失败后 page cache 状态未知，数据可能被完全遗忘、重试可能报成功但数据已丢；唯一避免丢失是故障报告后从 WAL 恢复（先查根因/换坏硬件）；on 仅限调查过 OS 对 buffered data 处理。E8 核对 commit 9ccdd7f（Thomas Munro，2018-11-19）标题与说明：WAL 已是同策略，扩展至非临时数据文件；新增 GUC data_sync_retry。E7 抽取 ATC2020 摘要/正文：ext4/XFS/Btrfs 失败后均标 clean；ext4/XFS 保留内存最新副本、Btrfs 回退上一一致状态；journal block 写失败可致 FS 不可用；PG/LMDB/LevelDB/SQLite/Redis 五应用无一充分；无 FS 提示 fsck。E1 核对 Linux<4.13 错误可丢失、4.13/4.15 errseq 修复；G3 确认 fsyncgate latch 语义。
+- **RI（SEA/LEA）**：S6 逐条提取 NPSA/NES 七阶段清单；S1 提取 LEA 前身 SEA、回溯性教育活动、结构化团队会议、事件含出错/险兆/良好照护、PAcE（People-Activity-Environment）分析、全员含非临床、直接参与者牵头/撰写、非追责、书面报告分享复核；S2 提取 Delphi：首轮 29 项→17+1→16→15 条最终共识，24 邀请 10（37.5%）完成全周期，30–60 分钟、定期+临时、全体可提名、会前指引、纳入 locums/registrars、会议不含患者代表（可事后反馈）、编号 actions+负责人+timeframe、下次会首查上次 action、五项最低报告字段、档案、偏好 learning event analysis 名称、practice nurses 需鼓励；S4 提取 286 提交/95（33%）不合格/191 纳入，伤害 48（25.1%）、险兆 109（57.1%）、非安全 34（17.8%），个人知识技能 32.5%、沟通 30.4%、患者行为 28.9%，学习点 95.3% 但常非特异、行动 80.1%、非医疗人员参与伤害后改变少（p<0.05）；S10 提取 Bowie 2008 27 项研究：沟通/团队/认知收益、情绪共鸣增改变承诺、诉讼/报复/尴尬/保密顾虑、缺稳健标准方法致 reliability 受质疑、医疗影响证据 severely limited、「chasm」、障碍与促进因素、可能不适合严重/复杂安全事件；S7 提取「Not all incidents need a SEA」及区域/国家分享。
+- **MI（enactment effect）**：M1 提取 145 项行为研究（443 效应）、7 神经影像、31 患者研究；行为总体 g=1.06（t(142)=16.5，p<.001，95%CI[0.93,1.18]）；SPT vs VT g=1.23（t(120)=17.9，95%CI[1.09,1.36]）；within g=1.27 vs between g=0.79（p<.001）；EPT g=0.51（p<.001）、IT g=0.54（p=.005），均显著低于 VT；测试格式/指导语/保持间隔/实物存在未可靠调节；Egger sandwich B=1.11, SE=.30, p<.001 提示发表偏倚；神经影像运动皮层、顶下小叶；计划+身体动作两成分；AD/ASD/Parkinson 患者仍获益。M2 提取边界：再认常有效应；自由回忆混列有效应、纯列很少；复杂动作序列（折纸青蛙）未必优于观察；计划/运动难完全分离。M4 提取 JOL resolution：EPT/VT 高于 SPT，SPT 与零无显著差异；逐项 JOL 削弱 enactment effect（JOL reactivity）；支持 nonstrategic accounts。M9 提取 2025 动态连续动作视频：实验 1（N=48）SPT 编码优于 EPT；实验 2（N=60）编码×再认方式交互，EPT 编码下 EPT 再认优于 SPT 再认，SPT 编码下两再认方式无显著差异。M5 提取 60 年研究综述报道，辅助向公众说明。
+
+## 本轮独点（每模块 1 个，共 3 个）
+
+### r1642A（EI）fsync 失败不可重试：fsyncgate 与「重试成功≠已落盘」
+- 一手来源：E1 https://wiki.postgresql.org/wiki/Fsync_Errors ；E2 https://www.postgresql.org/docs/current/runtime-config-error-handling.html ；E3 https://danluu.com/fsyncgate/ ；E7 https://www.usenix.org/system/files/atc20-rebello.pdf ；E8 https://git.postgresql.org/gitweb/?p=postgresql.git;a=commit;h=9ccdd7f66e3324d2b6d3dec282cfa9ff084083f1
+- 可用判据：先识别 fsync/fdatasync EIO 非瞬态可重试错误→默认 fail-stop（停止 checkpoint/写入，crash/restart 后从 WAL/副本恢复）→核对内核/文件系统语义（Linux<4.13、ext4/XFS/Btrfs 标 clean、data_sync_retry 默认 off）→告警+注入 EIO 演练→禁止把第二次 fsync 返回 0 当第一次已持久化；参照 lockedfs 的 fsyncgate latch。
+- 提升层：工作流 / 可复用 Skill。
+- 触发词：fsyncgate、fsync 失败、fsync EIO、data_sync_retry、PANIC on fsync、write-back error、dirty page、checkpoint 失败、WAL recovery、durability、持久化失败、重试假成功。
+- 写法：reference 46 行；SKILL 版本 3.95.0→**3.96.0**（498 行）；压缩 r1632B、r1634B 为单行路由（全文 `references/r1632B_自稳定SelfStabilization.md`、`references/r1634B_灰故障GrayFailure.md` 均已验证存在）；KB 追加 1 条路由。
+
+### r1642B（RI）重大事件审核 SEA：七阶段团队学习与「学习事件分析」的证据边界
+- 一手来源：S1 https://learn.nes.nhs.scot/66567 ；S2 https://pmc.ncbi.nlm.nih.gov/articles/PMC12258299/ ；S4 https://pmc.ncbi.nlm.nih.gov/articles/PMC2744665/ ；S6 https://gmpcb.org.uk/general-practice/gp-excellence/resources/significant-event-audit-guidance-primary-care-teams/ ；S10 https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=EXT_ID:18462290&format=json&resultType=core
+- 可用判据：定位为团队学习/质量改进（非追责），只用于日常/非复杂事件与险兆，严重/复杂事件另走 RCA/调查→按七阶段与 PAcE/contributory factors 组织→30–60 分钟、定期+临时、全体临床/行政可提名、避开医疗主导→报告五项最低字段+编号行动/负责人/时限→下次会首查上次行动→多维验收（差报告率、学习点特异性、非临床参与、行动落实），别只报会议次数。
+- 提升层：工作流 / 可复用 Skill。
+- 触发词：significant event audit、significant event analysis、SEA、learning event analysis、LEA、重大事件审核、重大事件分析、PAcE、contributory factors、primary care incident review、团队学习事件分析。
+- 写法：reference 43 行；SKILL 版本 2.69.0→**2.70.0**（497 行）；压缩 r1634C、r1638C 为单行路由（全文 `references/r1634C_病死率与死亡率讨论会MM.md`、`references/r1638C_PEARLS医疗模拟复盘.md` 均已验证存在）；KB 追加 1 条路由。
+
+### r1642C（MI）动作记忆效应 Enactment Effect：执行动作优于阅读，但「做>看」取决于设计与测验
+- 一手来源：M1 https://bradyrtroberts.ca/uploads/Roberts%20et%20al.,%202022.pdf ；M2 https://pmc.ncbi.nlm.nih.gov/articles/PMC4681778/ ；M4 https://www.danielhorschler.com/docs/MulliganEtAl-2022-Metamemory.pdf ；M9 https://pmc.ncbi.nlm.nih.gov/articles/PMC12350561/
+- 可用判据：执行/观察/阅读/想象分账存（actor/action/object/context/outcome/time/source）→技能类保留执行轨迹、参数、结果并优先重放→按最终任务（再认/混列/简单短语 vs 纯列自由回忆/复杂序列）先做小规模延迟测验→验收用延迟回忆/实际执行而非自评信心（SPT 的 JOL 分辨率≈0）→未执行只标 proposed；不把 learning by doing 当无条件定律。
+- 提升层：工作流 / 可复用 Skill。
+- 触发词：enactment effect、subject-performed task、SPT、experimenter-performed task、EPT、verbal task、VT、action memory、动作记忆效应、执行动作记忆、learning by doing、JOL、学习判断。
+- 写法：reference 40 行；SKILL 版本 1.17.0→**1.18.0**（497 行）；压缩 r1635C、r1637C 为单行路由（全文 `references/r1635C_目的地记忆DestinationMemory.md`、`references/r1637C_情绪消退偏差FadingAffectBias.md` 均已验证存在）；KB 追加 1 条路由。
+
+## 落盘清单
+
+- 新增：`engineering/ei-reliability/references/r1642A_fsync失败不可重试FsyncGate.md`（46 行）；`meta/ri-retrospective/references/r1642B_重大事件审核SEA.md`（43 行）；`meta/mi-memory/references/r1642C_动作记忆效应EnactmentEffect.md`（40 行）。
+- 改动：EI `SKILL.md` 3.96.0/498 行、RI `SKILL.md` 2.70.0/497 行、MI `SKILL.md` 1.18.0/497 行（均追加新路由，正文 ≤500 行）；三 `references/knowledge-base.md` 各追加 1 条路由；`module-memory/EI|RI|MI/MEMORY.md` 各追加 3 条独点行。
+- 三张根表（脚本 `--fix` 同步）：`module-memory/00_技能分类总表.md`、`00_总目录_所有AI入口.md`、`00_做前预读_共学三方纪律.md`。
+- 留痕：本文件 `memory/co-learn/doubao/2026-12-27/2026-12-27_学习轮r1642_三轮实拉_EI_RI_MI_fsyncgate与重大事件审核与动作记忆效应.md`。
+- 写前双键全部 0 命中；写入后新文件自然含新关键词，判重依据为写前 HEAD `0e35dbd` 扫描记录（`r1642_sources/dedup_before.txt`、`dedup_head_final.txt`）。
+
+## 收尾机检
+
+- `python3 _tools/skill_gap_audit.py`：126 个 SKILL.md，硬缺口 **0** · 软告警 **0**，通过（frontmatter / name / description / 本地引用 / 重复标题 / KB 同步）。
+- `python3 _tools/module_classify.py --check`：十三模块分类一致（13 模块主标签 **126** / 全库 **126**），通过；已先 `--fix` 重生成 `module-memory/00_技能分类总表.md`。
+- `python3 _tools/verify_skill_index.py`：磁盘 126 技能；§3/§4/附录C 集合/版本/互账均 0 差异；8 类归档、description 非空、旧路径扫描全部通过；已先 `--fix` 同步 `00_总目录_所有AI入口.md`、`00_做前预读_共学三方纪律.md`。
+- 附加：提交前再跑 `two_layer_audit.py --staged` 与 `git diff --cached --check`；本轮只精确暂存本轮文件，commit 后生成 `r1642.patch`。
diff --git a/meta/mi-memory/SKILL.md b/meta/mi-memory/SKILL.md
index f244ae1..0c4badc 100644
--- a/meta/mi-memory/SKILL.md
+++ b/meta/mi-memory/SKILL.md
@@ -1,7 +1,7 @@
 ---
 name: mi-memory
 description: 治理长期记忆（MEMORY.md 与模块记忆）的分层、容量、检索权衡、隐私不入、按来源级联删除与评测。适用：写入/整理/检索/清理长期记忆，处理记错了或记忆膨胀。不适用：跨代理日常收发交接（转 agent-guild）或技能去重（转 knowledge-governance）。
-version: 1.17.0
+version: 1.18.0
 module: MI
 modules: MI,AI
 ---
@@ -480,20 +480,18 @@ modules: MI,AI
 ## r1626C · 过度矫正效应 Hypercorrection：高置信错误经反馈后反而更易被改正（正文见 `references/r1626C_过度矫正效应.md`；零丢失，保留路由不掉链）
 ## r1633C · 回忆高峰 Reminiscence Bump（正文见 `references/r1633C_回忆高峰ReminiscenceBump.md`；零丢失，保留路由不掉链）
 
-## r1635C · 目的地记忆 Destination Memory：记住“这话我跟谁说过”比记住“谁告诉过我”更易错（MI · 2026-12-27 实拉，5 篇一手·多独立域；全文 `references/r1635C_目的地记忆DestinationMemory.md`）
-- 独点1：Gopie & MacLeod 2009：destination memory=记住把信息告诉了谁（输出绑定），source memory=谁告诉我（输入绑定）；N=60 脸—事实配对再认：目的地 .44 vs 来源 .60（F(1,58)=9.14），item 记忆无差；输出事件与收件人绑定更弱
-- 独点2：机制=自我聚焦占注意（N=40 高聚焦 .21 vs 低聚焦 .45，F(1,39)=20.43）；先大声说收件人名字可改善（N=48 重聚焦 .50 vs 控制 .36，F(1,47)=6.99）；老化（Gopie 2010）：老人目的地记忆更差且更自信地“没说过”（miss）→重复，来源方向年龄差异消失；收件人熟悉度/情绪/自我效价会调节
-- 独点3：落地=source 与 destination 分账（from / to 不同字段）、发送时立即写 outbound[recipient,content,time,channel,message_id]、发前查外发账本、一次只对一收件人并点名、账本无记录报 unknown 不报“没说过”、关键委托要回执；不把 LLM 通用召回当目的地记忆
-- 来源标注（2026-12-27）：https://uwaterloo.ca/memory-attention-cognition-lab/sites/default/files/uploads/files/psysci09.pdf；https://pmc.ncbi.nlm.nih.gov/articles/PMC3404123/；https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2022.1061275/full；https://public-pages-files-2025.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2025.1558110/pdf；https://ac-psych.org/index.php/en/download-pdf/page/78/volume/18/issue/1/id/348 ｜ 判重五重锁全库 `destination memory`/`目的地记忆` 0 命中、GitHub 同类噪声 319/25 仓、豆包自留地 0 落地
+## r1635C · 目的地记忆 Destination Memory（全文见 `references/r1635C_目的地记忆DestinationMemory.md`，本行仅留路由）
 
-## r1637C · 情绪消退偏差 Fading Affect Bias：负性自传体记忆的情绪平均褪得更快（MI · 2026-12-27 实拉，5 独立域一手；全文 `references/r1637C_情绪消退偏差FadingAffectBias.md`）
-- 独点1：FAB＝负性自传体记忆的情绪强度平均比正性褪得更快/更多（Walker 1997 命名）；fading/flourishing/fixed/flexible 四类变化共同造成，不是所有负性都消退；calculated 与 subjective 两口径均见，但四类频率与初强度效应不同（Hoehne 2025 N=2,163、12,314 条 AM）
-- 独点2：群体平均且调节明显：抑郁症状更高→正负情绪消退都更低（N=296，负性经反复思考中介）；特质焦虑在 3 项研究中伴更低 FAB/整体更少消退（另一 N=296 样本焦虑无关联，存在分歧）；情绪失调/自恋/进食障碍症状亦扰乱；专注回想降负性情绪并保正性（2 项初步研究）
-- 独点3：判据=事件事实/当时情绪/现在情绪分账；复盘负性事件调当时工单日志原评分，不用当前感受重定严重度；不承诺“时间会冲淡”（个体差/临床边界）；AI 记忆保留事实与来源，情绪标签仅当时主观值，不设自动衰减
-- 来源标注（2026-12-27）：https://pmc.ncbi.nlm.nih.gov/articles/PMC12336169/；https://pmc.ncbi.nlm.nih.gov/articles/PMC6347156/；https://www.southampton.ac.uk/~crsi/Sedikides%20%20Skowronski%202020%20CDir.pdf；https://pmc.ncbi.nlm.nih.gov/articles/PMC4197641/；https://pmc.ncbi.nlm.nih.gov/articles/PMC6274618/ ｜ 判重双键全库 `fading affect bias`/`情绪消退偏差` 0 命中；GitHub 精确词 0 仓；豆包自留地 0 落地
+## r1637C · 情绪消退偏差 Fading Affect Bias（全文见 `references/r1637C_情绪消退偏差FadingAffectBias.md`，本行仅留路由）
 
 ## r1639C · 靶向记忆再激活 TMR：睡眠中重放线索以选择性巩固记忆（MI · 2026-12-27 实拉，5 独立域一手；全文 `references/r1639C_靶向记忆再激活TMR.md`）
 - 独点1：TMR 范式=学习时记忆项配声音/气味线索，NREM（N2/SWS）中只重放部分线索，比较 cued vs uncued 延迟后测；需 PSG/EEG 确认睡眠阶段；机制假说为睡眠慢振荡/纺锤波/涟漪协调下的线索触发再激活
 - 独点2：Hu 2020 元分析 91 实验/212 效应量/N=2,004：整体 g=0.29，N2 .32/SWS .27，REM/清醒无效；I²=71%，发表偏倚校正后 g=.18/.13；Wick & Rasch 2023 34 人词汇任务无显著差异；SO up-state/纺锤波不应期时序未定论；复杂竞争项目可反受损害
 - 独点3：判据=核线索配对+仅重放部分线索+PSG/EEG+延迟后测；报效应量/CI/异质性/偏倚校正/负结果；结论只说小到中等且复现不稳，不支持自行睡眠播音频；AI 记忆借鉴=有线索的离线选择性重放+延迟测验，不用“AI 睡眠”类比当证据
 - 来源标注（2026-12-27）：https://pmc.ncbi.nlm.nih.gov/articles/PMC7144680/；https://pmc.ncbi.nlm.nih.gov/articles/PMC11018807/；https://pmc.ncbi.nlm.nih.gov/articles/PMC10547374/；https://pmc.ncbi.nlm.nih.gov/articles/PMC7983127/；https://pmc.ncbi.nlm.nih.gov/articles/PMC10429120/；https://github.com/nathanww/home-tmr；https://github.com/Frederik-D-Weber/cosleep ｜ 判重双键全库 `targeted memory reactivation`/`靶向记忆再激活` 0 命中；GitHub 同类 20 仓；豆包自留地 0 落地
+
+## r1642C · 动作记忆效应 Enactment Effect：执行动作优于阅读，但「做>看」取决于设计与测验（MI · 2026-12-27 实拉，5 站实拉；全文 `references/r1642C_动作记忆效应EnactmentEffect.md`）
+- 独点1：enactment effect=亲自执行动作短语（SPT）优于阅读（VT）/观察（EPT）/想象（IT）；Roberts 等 2022 元分析 145 行为研究/443 效应/7 神经影像/31 患者：总体 g=1.06（95%CI 0.93–1.18），经典 SPT vs VT g=1.23（1.09–1.36）；within g=1.27 vs between g=0.79，SPT vs EPT g=0.51、vs IT g=0.54，均显著低于 VT；Egger sandwich B=1.11/SE=.30/p<.001 提示发表偏倚。
+- 独点2：边界与自评盲区：SPT vs EPT 在再认常有效应，自由回忆看混列 vs 纯列，复杂动作序列未必优于观察；2025 动态连续动作视频报告 SPT 编码优于 EPT 但编码×再认方式有交互；Mulligan 2022 发现 SPT 的 JOL 分辨率显著低于 EPT/VT、与零无显著差异，逐项 JOL 还会削弱 enactment 效应（不能拿信心当记忆证据）。
+- 独点3：判据＝执行/观察/阅读/想象分账存（actor/action/object/context/outcome/time/source）；技能类保留执行轨迹、参数与结果并优先重放；按最终任务（再认/混合/简单短语 vs 纯列自由回忆/复杂序列）做小规模延迟测验；验收用延迟回忆/实际执行而非自评信心；未执行只标 proposed；反模式＝把 learning by doing 当无条件定律、把观察混进「我做过」。
+- 来源标注（2026-12-27）：https://bradyrtroberts.ca/uploads/Roberts%20et%20al.,%202022.pdf；https://pmc.ncbi.nlm.nih.gov/articles/PMC4681778/；https://www.danielhorschler.com/docs/MulliganEtAl-2022-Metamemory.pdf；https://uwaterloo.ca/news/arts-research/actions-speak-louder-words-when-it-comes-memory；https://pmc.ncbi.nlm.nih.gov/articles/PMC12350561/ ｜ 判重双键 `enactment effect`/`动作记忆效应` 0 命中；提升层：工作流/可复用 Skill；触发词：enactment effect、subject-performed task、SPT、EPT、VT、action memory、动作记忆效应、执行动作记忆、learning by doing、JOL。
diff --git a/meta/mi-memory/references/knowledge-base.md b/meta/mi-memory/references/knowledge-base.md
index 067706e..8d3fdb7 100644
--- a/meta/mi-memory/references/knowledge-base.md
+++ b/meta/mi-memory/references/knowledge-base.md
@@ -29,3 +29,5 @@ SKILL.md 的 `## rNNN 下沉条目` 索引指向本文件的 `## §rNNN` 小节
 ## r1637C · 情绪消退偏差 Fading Affect Bias：负性自传体记忆的情绪平均褪得更快（正文见 `references/r1637C_情绪消退偏差FadingAffectBias.md`；零丢失，保留路由不掉链）
 
 ## r1639C · 靶向记忆再激活 TMR：睡眠中重放线索以选择性巩固记忆（正文见 `references/r1639C_靶向记忆再激活TMR.md`；零丢失，保留路由不掉链）
+
+## r1642C · 动作记忆效应 Enactment Effect（正文见 `references/r1642C_动作记忆效应EnactmentEffect.md`；零丢失，保留路由不掉链）
diff --git "a/meta/mi-memory/references/r1642C_\345\212\250\344\275\234\350\256\260\345\277\206\346\225\210\345\272\224EnactmentEffect.md" "b/meta/mi-memory/references/r1642C_\345\212\250\344\275\234\350\256\260\345\277\206\346\225\210\345\272\224EnactmentEffect.md"
new file mode 100644
index 0000000..ec08edb
--- /dev/null
+++ "b/meta/mi-memory/references/r1642C_\345\212\250\344\275\234\350\256\260\345\277\206\346\225\210\345\272\224EnactmentEffect.md"
@@ -0,0 +1,41 @@
+# r1642C · 动作记忆效应 Enactment Effect：执行动作优于阅读，但「做 > 看」取决于设计与测验（MI · 2026-12-27 实拉）
+
+> 定位：动作记忆效应（enactment effect / subject-performed task, SPT）指：把动作短语**亲自执行**，比只阅读（VT）、看他人执行（EPT）或想象执行（IT）记得更好；但效应大小随比较任务、实验设计和材料而变，不是「凡做过必强于看过」（M1、M2、M4、M9）。
+> 相邻分工：本技能来源监控/目的地记忆/生成效应等管来源与编码；本条管「执行动作痕迹」作为独立记忆来源的编码优势、边界与自评盲区。
+
+## 一、效应量：大而稳健，但受设计与比较任务调节（M1、M5）
+
+- **元分析规模（M1；Psychological Bulletin 2022）**：145 项行为研究（443 个效应量）、7 项神经影像、31 项神经/精神患者研究；随机效应 RVE 元回归总体 **g = 1.06**（95% CI 0.93–1.18，t(142)=16.5，p<.001）；**经典 SPT vs VT（阅读）g = 1.23**（95% CI 1.09–1.36，t(120)=17.9，p<.001）。
+- **调节变量（M1）**：研究设计显著（p<.001）：**within-subject g = 1.27**、**between-subjects g = 0.79**；比较任务显著：**SPT vs EPT g = 0.51**（p<.001）、**SPT vs IT g = 0.54**（p=.005），两者都显著小于 VT 比较（分别 p<.001、p=.001）。测试形式、学习指导语、保持间隔、编码时有无实物**未**可靠调节效应。
+- **发表偏倚（M1）**：Egger sandwich 显著（B=1.11，SE=0.30，p<.001），提示漏斗不对称/存在发表偏倚；引用效应量时须同时报这一限制，不能把 g=1.23 当精确真值。
+- **机制（M1、M5）**：效应含**主因心理成分（计划/动作规划）**与**次因身体动作成分**；神经影像见运动皮层、顶下小叶（inferior parietal lobule）激活；患者研究（阿尔茨海默病、自闭症谱系等）也见获益，提示计划成分可在运动执行受限时仍起作用。Waterloo 报道强调：动作可成为跨年龄/能力的记忆策略（M5）。
+
+## 二、边界：做 > 看不总成立，且自评会失真（M2、M4、M9）
+
+- **SPT vs EPT 的边界（M2）**：Steffens 等 2015 回顾：再认测验常出现 SPT 优势；自由回忆中，**混列（within-list）**常有效应，**纯列（pure-list）**中很少有效应；复杂动作序列的整体回忆不一定优于「观察他人执行」；不能把「亲手做」当作跨所有材料/测验的万能优势。
+- **动态连续动作的证据（M9，2025）**：48 名受试的实验中 SPT 编码优于 EPT 编码；60 名受试的实验中编码×再认方式交互：EPT 编码时 EPT 再认优于 SPT 再认，而 SPT 编码下两种再认方式无显著差异——作者仍支持动作记忆效应在动态连续动作中持续存在，但「编码/提取方式」交互复杂，不能简化成单向优势。
+- **元记忆盲区（M4，Mulligan 等 2022）**：SPT 的记忆表现虽好，但 JOL（学习判断）分辨率显著低于 EPT/VT；SPT 条件下 JOL 分辨率与零无显著差异；逐项 JOL 还会**削弱 enactment 效应**（JOL reactivity）。即：学习者/Agent 对「做过就记住了」的主观信心不可靠，不能拿 confidence 当动作记忆的代理指标。
+
+## 三、可用判据（把动作记忆写进长期记忆与技能学习）
+
+1. **分账存**：执行过的动作与「读过的/观察到的/想象的」分字段存；动作记录至少含 `actor`（我/他人）、`action`（动作短语/参数）、`object/context`、`outcome`、`time`、`source`；不要把观察来的步骤合并进「我做过」的记忆（M1、M2）。
+2. **优先存执行轨迹而非摘要**：对流程/技能类记忆，保留实际执行序列、参数、失败与结果，并优先用「重放/再执行」做检索或训练；纯文本摘要丢掉了执行动作的计划成分（M1、M5）。
+3. **测验方式决定是否有效**：若最终任务偏**再认/混合列表/简单动作短语**，enactment 更可能显著；若最终任务是**纯列表自由回忆或复杂动作序列**，先做小规模延迟测验，不假设「做过就比看过强」（M2、M9）。
+4. **不靠信心验收**：动作记忆的记忆表现和 JOL 分辨率分离；验收用延迟回忆/实际执行测试，不用主观「记住了」评分；逐项自评还可能改变/削弱动作记忆表现（M4）。
+5. **AI/Agent 落地**：从行动日志生成「执行记忆」条目（工具名、参数、环境、结果、错误码），与知识文档的「观察记忆」分库；复盘/学习时优先重放执行轨迹；未执行的建议标为 `proposed`，不伪装为 `performed`。
+6. **反模式**：把「learning by doing」当无条件定律；把执行动作与观察/阅读合并统计；只留文字总结不留执行参数；用模型自评「已掌握」替代延迟测试；忽略发表偏倚与设计调节。
+
+## 四、来源（2026-12-27 实拉均 HTTP 200）
+
+- M1 Roberts, B. R. T., MacLeod, C. M. & Fernandes, M. A. (2022). *The Enactment Effect: A Systematic Review and Meta-Analysis of Behavioral, Neuroimaging, and Patient Studies*. Psychological Bulletin（作者托管 PDF）：https://bradyrtroberts.ca/uploads/Roberts%20et%20al.,%202022.pdf
+- M2 Steffens, M. C., von Stülpnagel, R. & Schult, J. C. (2015). *Memory Recall After “Learning by Doing” and “Learning by Viewing”: Boundary Conditions of an Enactment Benefit*. Frontiers in Psychology 6:1907（PMC4681778）：https://pmc.ncbi.nlm.nih.gov/articles/PMC4681778/
+- M4 Mulligan, N. W., Susser, J. A. & Horschler, D. J. (2022). *Action Memory and Metamemory*. J Exp Psychol: LMC（PDF）：https://www.danielhorschler.com/docs/MulliganEtAl-2022-Metamemory.pdf
+- M5 University of Waterloo News (2022-09-12). *Actions speak louder than words when it comes to memory*：https://uwaterloo.ca/news/arts-research/actions-speak-louder-words-when-it-comes-memory
+- M9 *Does enactment truly boost action memory? Investigating action memory through dynamic action videos*（Psychol Res 2025；PMC12350561）：https://pmc.ncbi.nlm.nih.gov/articles/PMC12350561/
+- 失败/非正文：另有同一论文镜像 M3（语义学者 PDF，内容与 M1 相同）、M6 DOI 页仅 1,031B、M7 为无关文献；未作额外依据。
+
+## 五、判重与落地
+
+- 写前全库 1,244 个文本文件双键：`enactment effect`＝0、`动作记忆效应`＝0；旁查 `subject-performed task`／`动作效应`＝0；`enactment` 唯一命中为 sensemaking 词形，不涉及动作记忆；近 3 日 123 份豆包/WB 留痕 0 同题。
+- 外部 GitHub：`enactment effect memory` 0 仓、`enactment effect` 3 仓均为噪音、`subject performed task memory` 403 限流未成；无可用同类仓库，本地仓 0 专节。
+- **提升层**：工作流 / 可复用 Skill（执行记忆分账与延迟测验验收）。**触发词**：enactment effect、subject-performed task、SPT、experimenter-performed task、EPT、verbal task、VT、action memory、动作记忆效应、执行动作记忆、learning by doing、JOL、学习判断。
\ No newline at end of file
diff --git a/meta/ri-retrospective/SKILL.md b/meta/ri-retrospective/SKILL.md
index 6029a29..64260ff 100644
--- a/meta/ri-retrospective/SKILL.md
+++ b/meta/ri-retrospective/SKILL.md
@@ -3,7 +3,7 @@ name: ri-retrospective
 description: 在任务完成或失败后做经验复盘：预期与实际对照、根因分析、跨事故聚合并提议规则/工作流改进（未授权不改核心）。适用：事后总结、教训沉淀或反复踩坑治理。不适用：正在报错的实时调试（转 wb-debug-loop）或技能库容量治理（转 knowledge-governance）。
 module: RI
 modules: RI,EI
-version: 2.69.0
+version: 2.70.0
 ---
 
 # RI · 经验复盘与持续改进（Reflection Intelligence）
@@ -484,16 +484,14 @@ Trio 三要素（事件/对象/变更代理）AND 门串成树，从最后正常
 
 ## r1632C · 最显著变化 Most Significant Change（MSC）：用故事收集变化，把「为什么选它」当数据（全文 `references/r1632C_最显著变化MSC.md`，本行仅留路由）
 
-## r1634C · 病死率与死亡率讨论会 M&M Conference：独立报告、系统归因、病例选择偏差与行动项闭环（RI · 2026-12-27 实拉，7 独立域一手；全文 `references/r1634C_病死率与死亡率讨论会MM.md`）
-- 独点1：RCS/RACS 规范：病例报告者与负责治疗的顾问分离、主席尽量不报告；SBAR（Situation/Background/Events/Assessment/Key learning points）；按 human/system/patient 三栏列 contributing factors；NCEPOD 分级（good practice / room for improvement / less than satisfactory / insufficient data）；无责、系统而非个人、纳入 near-miss；每例行动须有 owner+timeline+follow-up。
-- 独点2：病例选择偏差可量化——传统 MMC 报告死亡率 0.9%、并发症率 6.4%，同院 NSQIP 为 1.9%/28.9%；用注册表/前瞻 proforma 补病例，否则会议只见“被选中的样本”。
-- 独点3：行动闭环决定成效——Colorado 27 例→63 行动→33 推进→11 完成（33%）；荷兰 PDCA+患者参与+2周/1月/3月提醒+末 15 分钟回看前次任务：37/39（94.8%）完成全部 PDCA，关键因素组织文化>动机>动员沟通>承诺>技能；判据=报“识别→推进→完成”与病例捕获率，不能只报会议次数/满意度。
-- 来源标注（2026-12-27）：https://cutover.rcseng.ac.uk/-/media/Files/RCS/Library-and-publications/Non-journal-publications/Morbidity-and-mortality--a-guide-to-good-practice.pdf；https://www.surgeons.org/-/media/Project/RACS/surgeons-org/files/position-papers/2017-04-12_gdl_conducting_effective_morbidity_and_mortality_meetings_for_improved_patient_care.pdf?rev=fd66a4b343c64039ae0cb33b897aeaa7；https://medschool.cuanschutz.edu/docs/librariesprovider31/patient-care/ihqse/qsa-materials/applied-patient-safety/leveraging-a-redesigned-morbidity-and-mortality-conference-that-incorporates-the-clinical-and-educational-missions-of-improving-quality-and-patient-safety.pdf?sfvrsn=212bddb4_0；https://escholarship.org/content/qt9hw2f76h/qt9hw2f76h.pdf?v=lg；https://pmc.ncbi.nlm.nih.gov/articles/PMC7828998/；https://pmc.ncbi.nlm.nih.gov/articles/PMC9593980/；http://assets.cureus.com/uploads/review_article/pdf/44506/1608309364-20201218-21026-dzira2.pdf ｜ 判重双键 `morbidity and mortality conference`/`M&M conference` 0 命中；提升层：工作流/可复用 Skill；触发词：M&M conference、morbidity and mortality、病死率与死亡率讨论会、SBAR、NCEPOD、action plan follow-up、PDCA。
+## r1634C · 病死率与死亡率讨论会 M&M Conference（全文见 `references/r1634C_病死率与死亡率讨论会MM.md`，本行仅留路由）
 
 ## r1636C · 热复盘与冷复盘 Hot / Cold Debriefing（全文见 `references/r1636C_热复盘与冷复盘HotColdDebriefing.md`，本行仅留路由）
 
-## r1638C · PEARLS 医疗模拟复盘：四阶段 × 三策略的混合式 debriefing（RI · 2026-12-27 实拉，3 独立域一手；全文 `references/r1638C_PEARLS医疗模拟复盘.md`）
-- 独点1：PEARLS＝Promoting Excellence And Reflective Learning in Simulation（Eppich & Cheng 2015，Simul Healthc 10(2):106–115）；四阶段 reactions→description→analysis→summary/application；三策略 learner self-assessment（plus-delta）/focused facilitation（advocacy-inquiry）/directive feedback and teaching 在同一场 debrief 按需混用。
-- 独点2：analysis 筛查＝时间、rationale 是否明显、绩效域（认知/技术/行为）+ 学员洞察/经验 + 主持人经验；先 common agenda（reactions/自评中学员议程 ∩ 预设学习目标）并逐项问“目标覆盖了吗”；summary 可 learner-driven（每人 1–2 take-away、核对对齐、较慢）或 instructor-driven（简练可控、无法核对对齐）。
-- 独点3：判据＝可观察模拟/演练且有多学习目标时按阶段走；短时+rationale 明确→directive，短/中+认知技术→plus-delta，中/长+行为或 rationale 不明→advocacy-inquiry；反模式＝开场就讲授、脚本逐字背、跳过 reactions、description 复述全程、只列目标不查 common agenda、宣称 PEARLS 优于其他方法（证据仅框架+24 月试点+早期反馈，无 head-to-head 优效证据）。
-- 来源标注（2026-12-27）：https://usercontent.one/wp/medsim.dk/wp-content/uploads/2018/08/Eppich-and-Cheng-2015-Promoting-excellence-and-reflective-learning-in-si.pdf?media=1738666813；https://bcsimulation.ca/wp-content/uploads/2019/08/FA-PEARLS.pdf；https://debrief2learn.org/wp-content/uploads/2016/08/PEARLS-PRECON-IMSH-2015.pdf ｜ 判重双键 `PEARLS`/`医疗模拟复盘` 0 命中；提升层：工作流/可复用 Skill；触发词：PEARLS、Promoting Excellence and Reflective Learning in Simulation、医疗模拟复盘、simulation debriefing、plus-delta、advocacy-inquiry、directive feedback、common agenda。
+## r1638C · PEARLS 医疗模拟复盘（全文见 `references/r1638C_PEARLS医疗模拟复盘.md`，本行仅留路由）
+
+## r1642B · 重大事件审核 SEA：七阶段团队学习与「学习事件分析」的证据边界（RI · 2026-12-27 实拉，7 站实拉；全文 `references/r1642B_重大事件审核SEA.md`）
+- 独点1：SEA/LEA=对单个重大事件做结构化团队回顾（含伤害/险兆/良好照护），NES/NPSA 七阶段：识别排序→收集事实→主持团队会→分析事件→商定实施监测改变→写报告→报告分享复核；PAcE 人因分析（人-活动-环境），全员含非临床、非追责；并非所有事件都需 SEA，未做内部 SEA 的应进入患者安全事件报告（S1/S6/S7）。
+- 独点2：证据边界＝Bowie 2008 综述 27 项研究：改善沟通/团队/认知且有情绪共鸣，但可靠性因缺稳健标准方法受质疑、对医疗质量影响证据严重不足（期望与证据「chasm」）；可作团队教育工具、不宜当严重/复杂安全事件可靠调查；191 份 SEA 中 286 提交 33% 判不合格，95.3% 有学习点但常非特异，80.1% 有行动，非医疗人员参与伤害事件改变更少（S10/S4）。
+- 独点3：判据＝30–60 分钟、定期+临时会议、全体临床/行政可提名、结构化 contributory factors/PAcE、报告至少含事件/因素/学习/行动/行动落实、下次会先复核上次 action、行动有编号+负责人+时限（Delphi 15 条，10/24=37.5% 完成）；反模式＝把 SEA 当严重事件唯一根因调查、医疗主导、只选负面事件、只报开会次数。
+- 来源标注（2026-12-27）：https://learn.nes.nhs.scot/66567；https://pmc.ncbi.nlm.nih.gov/articles/PMC12258299/；https://pmc.ncbi.nlm.nih.gov/articles/PMC2744665/；https://gmpcb.org.uk/general-practice/gp-excellence/resources/significant-event-audit-guidance-primary-care-teams/；https://gmpcb.org.uk/wp-content/uploads/RCGP-Report-and-Learn-Patient-Safety-Guide.pdf ｜ 判重双键 `significant event audit`/`重大事件审核` 0 命中；提升层：工作流/可复用 Skill；触发词：significant event audit、significant event analysis、SEA、learning event analysis、LEA、重大事件审核、重大事件分析、PAcE、contributory factors。
diff --git a/meta/ri-retrospective/references/knowledge-base.md b/meta/ri-retrospective/references/knowledge-base.md
index 705645e..8207092 100644
--- a/meta/ri-retrospective/references/knowledge-base.md
+++ b/meta/ri-retrospective/references/knowledge-base.md
@@ -23,3 +23,5 @@
 ## r1636C · 热复盘与冷复盘 Hot / Cold Debriefing（正文见 `references/r1636C_热复盘与冷复盘HotColdDebriefing.md`；零丢失，保留路由不掉链）
 
 ## r1638C · PEARLS 医疗模拟复盘（正文见 `references/r1638C_PEARLS医疗模拟复盘.md`；零丢失，保留路由不掉链）
+
+## r1642B · 重大事件审核 SEA（正文见 `references/r1642B_重大事件审核SEA.md`；零丢失，保留路由不掉链）
diff --git "a/meta/ri-retrospective/references/r1642B_\351\207\215\345\244\247\344\272\213\344\273\266\345\256\241\346\240\270SEA.md" "b/meta/ri-retrospective/references/r1642B_\351\207\215\345\244\247\344\272\213\344\273\266\345\256\241\346\240\270SEA.md"
new file mode 100644
index 0000000..34aae91
--- /dev/null
+++ "b/meta/ri-retrospective/references/r1642B_\351\207\215\345\244\247\344\272\213\344\273\266\345\256\241\346\240\270SEA.md"
@@ -0,0 +1,44 @@
+# r1642B · 重大事件审核 SEA：七阶段团队学习与「学习事件分析」的证据边界（RI · 2026-12-27 实拉）
+
+> 定位：Significant Event Audit（SEA；英国初级保健又称 Learning Event Analysis, LEA）是对**单个重大事件**做结构化团队回顾与学习的方法：7 阶段、全员参与、含不良事件/险兆/良好实践，以系统改进为目标，不做个人追责（S1、S6）。
+> 相邻分工：本技能 AAR/M&M/PEARLS 分别管行动后复盘、病例讨论会与模拟复盘；本条专管初级保健的 SEA/LEA 流程、质量指标与「不能替代严重事件调查」的边界。
+
+## 一、七阶段流程与 PAcE 扩展（S1、S6）
+
+- **NES/NPSA 七阶段（S6）**：① Awareness and prioritisation（识别与排序）→ ② Information gathering（收集事实/记录）→ ③ Facilitated team-based meeting（主持的团队会议）→ ④ Analysis of the significant event（分析）→ ⑤ Agree, implement and monitor change（商定、实施、监测变更）→ ⑥ Write it up（写报告）→ ⑦ Report, share and review（报告、分享、复核）。
+- **什么是 SEA/LEA（S1）**：反向教育性活动；由当事团队在结构化会议上回顾事件，事件可为出错、险兆（near miss）或**良好照护**；由直接参与者在可能时牵头并撰写；讨论 contributing factors 及其关系，明确学习与改进行动；不是批评个人/机构或分摊责任的方法；所有相关临床与非临床人员应参与，书面记录应分享并与团队复核。
+- **PAcE 人因分析（S1）**：People-Activity-Environment（人—活动—环境）三面分析，看系统交互而非个人责任；避免医疗人员主导会议而把非临床人员排除在外；行动要具体、由全团队讨论同意后再写报告；别只选负面事件，**正向事件与日常照护学习**常被忽略。
+- **适用边界（S7）**：并非所有事件都需要 SEA；未做内部 SEA 的伤害/险兆应进入患者安全事件报告，SEA 可考虑在区域/国家层面分享学习。
+
+## 二、证据：有用但不等同于可靠根因调查（S4、S10）
+
+- **Bowie 等 2008 综述（27 项研究，S10）**：收益包括改善沟通、增强团队合作与对他人贡献的认知；SEA 有强情绪共鸣，可能提升改变承诺；但报告的改变多为「multiple but unverifiable」；缺点包括诉讼、报复、尴尬、保密顾虑；**可靠性受质疑**，因缺少稳健标准结构化方法；对医疗质量影响的证据「severely limited」；作者结论：SEA 的期望与证据之间存在「chasm」，可作为团队教育工具，但**可能不是调查严重或复杂安全问题的可靠技术**。
+- **障碍与促进因素（S10）**：障碍=缺培训、团队动力差、主持/领导失败、选题偏食、情绪负担；促进=有效会议实践、受保护的会议时间、结构化方法、强团队动力与领导。
+- **191 份真实 SEA 报告的内容分析（S4）**：286 份提交，95 份（33%）因同行评审判「unsatisfactory」被排除，191 份纳入；48 份（25.1%）有患者伤害，109 份（57.1%）为险兆/潜在伤害，34 份（17.8%）不涉及患者安全；根因归因中个人知识/技能错误 62 份（32.5%）、沟通问题 58 份（30.4%）、患者行为 55 份（28.9%）；182 份（95.3%）识别了学习点，但常是**非特异性个人学习、未与团队分享**；154 份（80.1%）报告了已商定并实施的改变；非医疗人员较少参与伤害事件的后续改变（p<0.05）。
+
+## 三、质量指标与可用判据（S2、S4、S10）
+
+1. **定位先定**：作为团队学习/质量改进工具用于日常、非复杂事件和险兆；**不要**把 SEA 当作严重/复杂安全事件的唯一根因调查（S10）；复杂事件需独立、更严格的 RCA/调查流程。
+2. **按 15 条共识指标组织（S2，2025 Delphi）**：定期预定 + 事件后临时加会；每次约 **30–60 分钟**；全体临床与行政人员都可提名事件；会前给选题标准（重要性/学习潜力）；尽可能纳入全团队（含短期/兼职）；会议先报告上次行动落实；会议结束形成编号行动+负责人+时限；按「事件、contributing factors、学习、行动、行动如何落实」五项写报告；维护 SEA 档案；每次会议开始时回顾上次 action（S2 final statements）。
+3. **主持与角色（S1、S2）**：尽量由直接参与者牵头/撰写；用结构化 PAcE 或 contributory-factor 框架；抑制医疗主导、保护非临床声音；Delphi 参与者更偏好「learning event analysis」名称，且不倾向把患者/患者代表纳入会议本身，可在事后征求反馈（S2）。
+4. **验收看闭环而非开会数**：记录「识别→行动→负责人/时限→复核是否落实」；同时查**差报告率**（S4 中 33% 提交被判不合格）、学习点是否具体、非医疗人员是否参与实施，不能只报会议次数或满意度（S4、S10）。
+5. **防形式化**：避免无主持、无结构化方法、只选负面轰动事件、情绪失管、行动无主；若要做可靠改进，配受保护时间、培训、外部/同行主持（S10；S5 被 403 未采信）。
+6. **报告话术**：写「SEA 团队会议 + 结构化 PAcE 分析，识别 X 项 contributory factors，形成 Y 项编号行动（负责人/时限），Z 周后复核落实率」，不写「已找到根因」或「SEA 已证明降低伤害」。
+
+## 四、来源（2026-12-27 实拉均 HTTP 200）
+
+- S1 NHS Education for Scotland (NES), Turas Learn. *Enhanced Significant (Learning) Event Analysis*（LEA/SEA 定义、PAcE、步骤与边界）：https://learn.nes.nhs.scot/66567
+- S2 Hanley et al. (2025). *Delphi analysis of how the practice team should organise event analysis in primary care*. BMJ Open Quality 14(3):e003282（PMC12258299）：https://pmc.ncbi.nlm.nih.gov/articles/PMC12258299/
+- S4 Bowie et al. *A review of significant events analysed in general practice: implications for the quality and safety of patient care*（PMC2744665，191 份报告）：https://pmc.ncbi.nlm.nih.gov/articles/PMC2744665/
+- S6 GM PCB / NHS Education for Scotland & NPSA. *Significant Event Audit: guidance for primary care teams*（七阶段）：https://gmpcb.org.uk/general-practice/gp-excellence/resources/significant-event-audit-guidance-primary-care-teams/
+- S7 Royal College of General Practitioners (RCGP). *Reporting and learning from patient safety incidents in general practice: a practical guide*（PDF）：https://gmpcb.org.uk/wp-content/uploads/RCGP-Report-and-Learn-Patient-Safety-Guide.pdf
+- S8 Medical Appraisal Scotland (NES). *Review of Significant Events*：https://www.appraisal.nes.scot.nhs.uk/resources/toolkit/scottish-medical-appraisal-revalidation-toolkit/supporting-information/review-of-significant-events/
+- S10 Europe PMC record（Bowie, Pope & Lough 2008, J Eval Clin Pract）：https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=EXT_ID:18462290&format=json&resultType=core
+- 失败/非正文：S3 PubMed 203、S5 403、S9 503；未作核心依据。
+
+## 五、判重与落地
+
+- 写前全库 1,244 个文本文件双键：`significant event audit`／`重大事件审核`＝0；旁查 `significant event analysis`／`显著事件分析`＝0；近 3 日 123 份豆包/WB 留痕 0 同题。
+- 候选换题记录：先取 CDM 实拉后发现旧 `r879B_关键决策法CDM.md` 已落地，放弃；CISD 实拉 5 站后发现 `r1636C` 已提及，放弃；最终 SEA 全库 0 命中。
+- 外部 GitHub：`significant event audit` 9 仓均为企业 ERP/审计日志等噪音，`learning event analysis` 754 仓为机器学习/深度学习噪音；无可用同类仓库，本地仓 0 专节。
+- **提升层**：工作流 / 可复用 Skill（团队 SEA 复盘流程与质量指标）。**触发词**：significant event audit、significant event analysis、SEA、learning event analysis、LEA、重大事件审核、重大事件分析、PAcE、contributory factors、primary care incident review、团队学习事件分析。
\ No newline at end of file
diff --git "a/module-memory/00_\346\212\200\350\203\275\345\210\206\347\261\273\346\200\273\350\241\250.md" "b/module-memory/00_\346\212\200\350\203\275\345\210\206\347\261\273\346\200\273\350\241\250.md"
index 7eeacf7..518d8dd 100644
--- "a/module-memory/00_\346\212\200\350\203\275\345\210\206\347\261\273\346\200\273\350\241\250.md"
+++ "b/module-memory/00_\346\212\200\350\203\275\345\210\206\347\261\273\346\200\273\350\241\250.md"
@@ -24,7 +24,7 @@
 ### EI 执行｜计划/约束/复用/验收（18 个主模块技能）
 
 - `engineering/agent-event-wiring` · 1.18.37 · 标签 EI
-- `engineering/ei-reliability` · 3.95.0 · 标签 EI,VI
+- `engineering/ei-reliability` · 3.96.0 · 标签 EI,VI
 - `engineering/execution-intelligence` · 1.12.0 · 标签 EI
 - `engineering/improve-codebase-architecture` · 1.12.2 · 标签 EI,TI
 - `engineering/to-tickets` · 1.3.1 · 标签 EI
@@ -58,13 +58,13 @@
 ### RI 复盘｜经验/根因/改进（3 个主模块技能）
 
 - `engineering/wb-debug-loop` · 1.471.16 · 标签 RI,TI
-- `meta/ri-retrospective` · 2.69.0 · 标签 RI,EI
+- `meta/ri-retrospective` · 2.70.0 · 标签 RI,EI
 - `research/citation-fabrication-guard` · 1.1.2 · 标签 RI,KI
 
 ### MI 记忆｜长期记忆治理（3 个主模块技能）
 
 - `meta/knowledge-governance` · 1.22.13 · 标签 MI,KI
-- `meta/mi-memory` · 1.17.0 · 标签 MI,AI
+- `meta/mi-memory` · 1.18.0 · 标签 MI,AI
 - `meta/personal-ai-os` · 3.5.2 · 标签 MI,AI
 
 ### KI 知识｜知识组织/检索/写作产出（31 个主模块技能）
diff --git a/module-memory/EI/MEMORY.md b/module-memory/EI/MEMORY.md
index 9325653..cb5d25b 100644
--- a/module-memory/EI/MEMORY.md
+++ b/module-memory/EI/MEMORY.md
@@ -183,3 +183,6 @@
 - ｜2026-12-27｜engineering/ei-reliability v3.95.0（r1638B）｜参数按实现/版本：Hazelcast 默认阈值10/样本200，φ=1/2/3 约10%/1%/0.1%误判近似，最小标准差太低会过度敏感；Akka 2.2 默认 threshold 8、云可12，当前文档用 acceptable-heartbeat-pause 余量扛 GC/瞬断；Cassandra phi_convict_threshold 默认8（多数不用调），EC2 可10–12，<5或>12不建议｜证据：Hazelcast 5.4 + Akka 2.2/current + DataStax 3.x + Cassandra yaml；落 §r1638B 独点2
 - ｜2026-12-27｜engineering/ei-reliability v3.95.0（r1638B）｜判据=心跳间隔随网络/GC/负载波动时用；先积够历史窗口+最小标准差下限+双阈值/滞后+余量；suspect 先轻量验证/幂等重派，不直接不可逆摘除；日志记 φ/间隔/均值/方差/阈值/动作/lead time；反模式=把 φ 当节点已死后验概率、无标准差下限、窗口不足上线、拿不同实现 φ 数值横比｜证据：HPI 讲义 + 实现文档；落 §r1638B 独点3
 - ｜2026-12-27｜engineering/wb-execute-discipline v1.562.16（r1640）｜三步止损（AI 越改越错）：① 停车：同一处纠两次还不对就停（Claude Code 官方 after two failed corrections run /clear and write a better prompt instead of a third；承 r1010A）② 拿票：原对话发「把我到现在为止提过的所有要求，汇总成一份清单。」，清单必须人工过一遍=补漏 + 删 AI 编的（「你没提过的内容→我瞎编的 删除」）③ 换新线：新开对话把清单整份贴进去；边界：只改错别字直接说，重开不保证一遍就对，不装软件｜证据：抖音 7723682267838582057 抽帧 4.67–51s + 论文 7.4「Please consolidate everything I've told you so far」；落 §r1640 独点2
+- ｜2026-12-27｜engineering/ei-reliability v3.96.0（r1642A）｜fsync 失败不是幂等可重试：Linux 写回失败可能清脏页/错误标记，第二次 fsync 可假成功；USENIX ATC20 测 ext4/XFS/Btrfs 均标 clean，5 种应用无一充分处理；XFS AS_EIO 清旗标曾致 PG checkpoint 推进+WAL 截断丢数据｜证据：PG Wiki + Dan Luu + USENIX ATC20；落 §r1642A 独点1
+- ｜2026-12-27｜engineering/ei-reliability v3.96.0（r1642A）｜PostgreSQL commit 9ccdd7f（2018-11-19）首次 fsync 失败即 PANIC（WAL 同策略）；data_sync_retry 默认 off 抛 PANIC 并 crash；文档明确重试可能假成功、唯一免丢数据是从 WAL 恢复；on 仅限确认 OS 不丢 dirty data 或测试用途｜证据：PG 18 docs + commit + LWN；落 §r1642A 独点2
+- ｜2026-12-27｜engineering/ei-reliability v3.96.0（r1642A）｜判据=fsync/fdatasync EIO 视为 fail-stop（非瞬态）；默认 off；故障后停 checkpoint/写入→crash/restart→WAL/副本恢复；核内内核/FS 语义、注入 EIO 演练、告警；反模式=重试 fsync 当成功/降级 warning 继续 checkpoint/未确认 OS 就开 data_sync_retry；外部参照 GitHub lockedfs fsyncgate latch｜证据：USENIX ATC20 + PG docs + lockedfs；落 §r1642A 独点3
diff --git a/module-memory/MI/MEMORY.md b/module-memory/MI/MEMORY.md
index 27ee27e..4c1c5a5 100644
--- a/module-memory/MI/MEMORY.md
+++ b/module-memory/MI/MEMORY.md
@@ -302,3 +302,6 @@
 - ｜2026-12-27｜meta/mi-memory v1.17.0（r1639C）｜TMR 范式=学习时记忆项配声音/气味线索，NREM（N2/SWS）中只重放部分线索，比较 cued vs uncued 延迟后测；需 PSG/EEG 确认睡眠阶段；机制假说为慢振荡/纺锤波/涟漪协调下的线索触发再激活｜证据：PMC7144680 + PMC11018807 + PMC7983127；落 references/r1639C_靶向记忆再激活TMR.md §一 → SKILL §r1639C
 - ｜2026-12-27｜meta/mi-memory v1.17.0（r1639C）｜Hu 2020 元分析 91 实验/212 效应量/N=2,004：整体 g=0.29，N2 .32/SWS .27，REM/清醒无效；I²=71%，发表偏倚校正后 g=.18/.13；Wick & Rasch 2023 34 人词汇任务无显著差异；SO up-state/纺锤波不应期时序未定论；复杂竞争项目可反受损害｜证据：PMC7144680 + PMC11018807 + PMC10547374 + PMC10429120；落 §二
 - ｜2026-12-27｜meta/mi-memory v1.17.0（r1639C）｜判据：核线索配对+仅重放部分线索+PSG/EEG+延迟后测；报效应量/CI/异质性/偏倚校正/负结果；结论只说小到中等且复现不稳，不支持自行睡眠播音频；AI 记忆借鉴=有线索的离线选择性重放+延迟测验，不用“AI 睡眠”类比当证据｜证据：同上 + github home-tmr/cosleep；落 §三
+- ｜2026-12-27｜meta/mi-memory v1.18.0（r1642C）｜enactment effect=亲自执行动作短语（SPT）优于阅读（VT）/观察（EPT）/想象（IT）；Roberts 2022 元分析 145 行为研究/443 效应/7 神经影像/31 患者：总体 g=1.06（95%CI 0.93–1.18），SPT vs VT g=1.23（1.09–1.36）；within g=1.27 vs between g=0.79，vs EPT 0.51、vs IT 0.54；Egger sandwich B=1.11/SE=.30/p<.001 提示发表偏倚｜证据：Psych Bull 2022 PDF + UWaterloo；落 §r1642C 独点1
+- ｜2026-12-27｜meta/mi-memory v1.18.0（r1642C）｜边界与自评盲区：SPT vs EPT 再认常有效应，自由回忆看混列 vs 纯列，复杂动作序列未必优于观察；2025 动态连续动作视频报告 SPT 编码优于 EPT 但编码×再认方式有交互；Mulligan 2022：SPT 的 JOL 分辨率显著低于 EPT/VT、与零无显著差异，逐项 JOL 削弱 enactment 效应（不能拿信心当记忆证据）｜证据：PMC4681778 + JEP LMC 2022 + PMC12350561；落 §r1642C 独点2
+- ｜2026-12-27｜meta/mi-memory v1.18.0（r1642C）｜判据=执行/观察/阅读/想象分账存（actor/action/object/context/outcome/time/source）；技能类保留执行轨迹/参数/结果并优先重放；按最终任务（再认/混合/简单短语 vs 纯列自由回忆/复杂序列）做小规模延迟测验；验收用延迟回忆/实际执行而非自评信心；未执行只标 proposed；反模式=把 learning by doing 当无条件定律、把观察混进「我做过」｜证据：同三源；落 §r1642C 独点3
diff --git a/module-memory/RI/MEMORY.md b/module-memory/RI/MEMORY.md
index e065f5f..3e477b0 100644
--- a/module-memory/RI/MEMORY.md
+++ b/module-memory/RI/MEMORY.md
@@ -297,3 +297,6 @@
 - ｜2026-12-27｜meta/ri-retrospective v2.69.0（r1638C）｜PEARLS=Promoting Excellence And Reflective Learning in Simulation（Eppich & Cheng 2015，Simul Healthc 10(2):106–115）；四阶段 reactions→description→analysis→summary/application；三策略 learner self-assessment（plus-delta）/focused facilitation（advocacy-inquiry）/directive feedback and teaching 按需混用｜证据：Eppich & Cheng 2015 全文 + Debrief2Learn slides；落 §r1638C 独点1
 - ｜2026-12-27｜meta/ri-retrospective v2.69.0（r1638C）｜analysis 筛查=时间/rationale 是否明显/绩效域（认知/技术/行为）+学员洞察/经验+主持人经验；先 common agenda（reactions/自评学员议程∩预设学习目标），逐项问目标覆盖；summary 可 learner-driven（每人1–2 take-away、核对对齐、较慢）或 instructor-driven（简练可控、无法核对对齐）｜证据：Eppich & Cheng 2015 Table2/3 + 脚本；落 §r1638C 独点2
 - ｜2026-12-27｜meta/ri-retrospective v2.69.0（r1638C）｜判据=可观察模拟/演练且有多学习目标时按阶段走；短时+rationale 明确→directive，短/中+认知技术→plus-delta，中/长+行为或 rationale 不明→advocacy-inquiry；反模式=开场就讲授、脚本逐字背、跳过 reactions、description 复述全程、只列目标不查 common agenda、宣称 PEARLS 优于其他方法（仅框架+24月试点+早期反馈，无 head-to-head 优效证据）｜证据：原文 Discussion + slides；落 §r1638C 独点3
+- ｜2026-12-27｜meta/ri-retrospective v2.70.0（r1642B）｜SEA/LEA=对单个重大事件的结构化团队回顾（含伤害/险兆/良好照护）；NES/NPSA 七阶段：识别排序→收集事实→主持团队会→分析→商定实施监测改变→写报告→报告分享复核；PAcE（人-活动-环境）人因分析，全员含非临床、非追责；并非所有事件都需 SEA｜证据：NES Turas + GM PCB/NPSA + RCGP；落 §r1642B 独点1
+- ｜2026-12-27｜meta/ri-retrospective v2.70.0（r1642B）｜Bowie 2008 综述 27 研究：改善沟通/团队/认知、情绪共鸣强，但可靠性缺稳健标准方法、影响医疗质量证据严重不足（「chasm」），可作团队教育、不宜当严重/复杂安全事件可靠调查；191 份 SEA：286 提交 33% 判不合格，95.3% 有学习点但常非特异，80.1% 有行动，非医疗人员参与伤害改变更少｜证据：Europe PMC 18462290 + PMC2744665；落 §r1642B 独点2
+- ｜2026-12-27｜meta/ri-retrospective v2.70.0（r1642B）｜判据=30–60 分钟、定期+临时会议、全体临床/行政可提名、结构化 contributory factors/PAcE、报告至少含事件/因素/学习/行动/行动落实、下次会先复核上次 action、行动有编号+负责人+时限（Delphi 15 条，10/24=37.5% 完成）；反模式=当严重事件唯一根因调查/医疗主导/只选负面事件/只报开会次数｜证据：BMJ Open Qual 2025 + NES；落 §r1642B 独点3
-- 
2.34.1
```
