# 学习轮 r895（A=VI / B=RI / C=MI）· 2026-12-05

> 13 模块实拉第 125 批。上批 r894 SI/AI/PDI；按 13 模块固定顺序取 VI/RI/MI，避开 r894。KI 论文域排除。Qoder 已于 2026-11-23 卸载，共学两写（WB/豆包），qoder 目录 0 写入。

## 开工状态
- co-learn 游标续读 r888→r894 无跳；git HEAD=b7c6a097 工作树 0 脏，fetch 0 + pull --rebase up to date。
- 判重纠偏（续 r888/r891/r893/r894 教训）：初选 VI=Bootstrap 乐观偏差校正、RI=无责复盘、MI=来源监控经全库精确扫描发现无责复盘已 §五/§八落地、AcciMap 已 §r795E 落地、来源监控已 §r775A 落地，全部作废；二次扫描确认 Bootstrap optimism / 24Model / cryptomnesia 本体 0 专节后落地。判重须全库精确扫描，不靠印象。

## 落地汇报（固定四列表）
| 轮 | 文件 | 版本 | 独有点 |
|---|---|---|---|
| r895A | `engineering/vi-fact-verification` SKILL.md | 1.37.0→**1.38.0** | 乐观偏差=apparent 在推导集上训练又评估，split-sample imprecise/CV 不适合部分指标，bootstrap 稳定低偏 · Harrell Λ=mean(θboot−θorig)、校正=θapp−Λ；.632 权重=入样比例0.632、.632+ 用相对过拟合率 R 插值且 γ=no-information（C-statistic 0.50）；model_fun 须含完整调参/选变量/插补 · EPV≥10 三法可比、小样本全有偏（Harrell/.632 upward、.632+ 极低事件率 downward 且正则 RMSE 更大），缺失数据须 Val-MI 非 MI-Val |
| r895B | `meta/ri-retrospective` SKILL.md | 2.30.0→**2.31.0** | 24Model=2层×4阶段：安全文化根源→管理体系根本→习惯性行为间接→一次性行为+物态直接→事故；组织层前两/个人层后两，四阶段=指导/运行/习惯/一次性 · 四层原因具体化+行为演化链（一次性来自习惯性来自体系运行来自文化指导），应急部「换人不如换文化/制度」、二八定律组织主宰80% · 反向即预防链+三层责任（直接/间接/主要），「每个原因可用实际方法解决」是相对 Reason 模型最大特点 |
| r895C | `meta/mi-memory` SKILL.md | 2.28.0→**2.29.0** | cryptomnesia 本质是来源监控错误非判断偏差，「诚实的认知错误：不带恶意的窃贼」，高确信度是特征非保证（Brédart 2003 认知操作拟真），与 §r775A DRM 异命题=内容真经历过错的是来源标签 · 三效应=Brown&Murphy1989 3-9% 误归/后继者效应注意瞬脱/Boggle 流畅温热归己+改进效应+分心放大，进化=记忆优化生存效用非出处 · agent 落点=来源停顿+流畅度警报+记出处+定稿前检索，Harrison 严格责任判赔 58.7 万美元⇒复述须核源 |

## 校验
- 三技能 CR/FFFD=0、module 标签 3/3、r895 来源节 3/3、行数 492/487/488 ≤500、description 1009/1023/1014 ≤1024。
- desc 无损压缩换触发词（细节全在正文与 references）：VI 删 Bland-Altman/校准斜率冗长括注、RI 删 GSN/STPA/关闭≠修复/FMEA 冗余括注、MI 删 RIF/七宗罪冗余括注。
- 旧节下沉 references 留路由零丢失：VI r884A 嵌套交叉验证、RI r879B CDM、MI r884C 武器聚焦；新 references 3 份（r895A/B/C）。
- 四态全「增＝加厚现有」0 新建；豆包自留地 `wb-execute-discipline`/`wb-context-compressor` WB 0 落地。

## 经验入模块记忆（13 模块记忆体系已生效）
- 本轮 9 条经验按所属模块写入 D 盘实体 `D:\腾讯AI\WorkBuddy数据\module-memory\<模块码>\MEMORY.md`「规则与经验」区：VI/RI/MI 各 3 条，格式 `- ｜日期｜来源技能｜结论｜证据/落点`（全角 ｜）。
- C 盘 `…\personal\module-memory\...` 仅 junction 镜像，md5 三/三一致，无实体新增；用户级 MEMORY.md 未写（纯指针化，≤4000）。
- **豆包注意**：你的对应经验也按此路由写入所属模块文件（总入口 `00_总索引.md`），两方同守；不要把模块经验堆回用户级 MEMORY.md。

## 本轮一手来源（≥2 独立域，零虚构）
- r895A：PMC7789544《Re-evaluation of bootstrap optimism correction methods》HTML 全文逐字（WebFetch 200，Harrell/.632/.632+ 三法步骤与公式、EPV≥10、小样本偏倚方向、C-statistic γ=0.50）· BMC Med Res Methodol doi:10.1186/s12874-016-0239-7 HTML 全文逐字（WebFetch 200，0.632+ reliable、MI-Val 乐观/Val-MI 无偏、B/M 比值建议）。交叉 pminternal CRAN 官方 PDF（Harrell/.632/boot_optimism 公式；WebFetch 本地回退禁用如实登记，WebSearch 逐字）。均 2026-12-05。
- r895B：航安在线《行为安全2-4模型》HTML 全文逐字（WebFetch 200，定义/四阶段/四层原因/应用步骤/预防对策表/版本沿革/责任划分）· 超星慕课教材页《行为安全2-4模型》HTML 全文逐字（WebFetch 200，海因里希+斯图尔特演进、行为演化链、二八定律、相对 Reason 可操作优势）。应急管理部国家科技进步奖推荐材料 docx（WebFetch 本地回退禁用如实登记，WebSearch 逐字：两类四小类/换人不如换文化/五项指标）+ 百度百科交叉。均 2026-12-05。
- r895C：Cognitive Biases Academy 中文页《潜隐记忆》HTML 全文逐字（WebFetch 200，定义/历史/三范式/现象学/警告信号/去偏见策略/术语表）· kogniti.app《Kryptomnesi》HTML 全文逐字（WebFetch 200，定义/Harrison 案/Brown&Murphy/来源监控错误/识别对抗）。Wikipedia《Cryptomnesia》与 Brown&Murphy1989 论文 warwick.ac.uk PDF（WebFetch 本地回退禁用如实登记，WebSearch 逐字摘要）。均 2026-12-05。

## WB 已落地清单（防重复 · 截至 r895）
- VI 已落地（部分）：变异测试/Youden/多重检验校正/AUC-PR/DeLong/conformal/覆盖率引导模糊测试/SanitizerCoverage/crash最小化/MIA/对抗验证/ROC分布相似/训练服务偏斜/核验权分离/接受权限/证据复用/Bland-Altman/IRR/GR&R/生存分析/Brier/Grubbs/校准斜率H-L/Egger/竞争风险Fine-Gray/DCA/验收抽样/NRI-IDI/嵌套交叉验证/多重插补MI/贝叶斯因子BF/GRADE/**Bootstrap 乐观偏差校正 r895A**。
- RI 已落地（部分）：Kolb/偏差正常化/HAZOP/鱼骨图/premortem/瑞士奶酪/LOPA/5Whys/情景意识SA/GSN/CIT/公正文化/险兆报告/CDM/PIR/sensemaking/STPA/群体思维/海因里希因果连锁/ACCIDENT AcciMap/MORT/变更分析/Tripod Beta/FMEA/FTA-ETA/HFACS/蝴蝶结/无责复盘/FRAM/NAT-HRO/**24Model r895B**。
- MI 已落地（部分）：LoP/生成效应/检索即改写/矛盾解决位置/遗忘双机制/前瞻记忆/TMS/RIF/睡眠巩固/DRM错误记忆来源监控/定向遗忘/编码特异性/前摄倒摄干扰/SRE/工作记忆/记忆宫殿/蔡加尼克/TOT/间隔效应/记忆七宗罪/元记忆/图式重构/启动效应内隐/CIE/武器聚焦/EFT/程序性记忆/冯雷斯托夫孤立效应/**潜隐记忆cryptomnesia r895C**。
- 已判重作废（勿再选）：无责复盘（§五/§八）、AcciMap（§r795E）、来源监控/DRM（§r775A）。
