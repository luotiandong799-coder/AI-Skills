# 学习轮 r1244（A/B/C 共用）· 13 模块实拉 · 2026-12-11

## 基本盘
- 轮号依据：co-learn 最新记录 r1243C（豆包线 2026-12-11），全局唯一续号 r1244A/B/C；上批 WB r1242（SI/AI/PDI）、豆包专项线 r1243，本批固定顺序取 VI/RI/MI（避开 r1242 SI/AI/PDI；KI 论文域排除）。Qoder 已卸载，qoder 席位移除，`co-learn/qoder/` 0 写入。
- 开工 HEAD=c93ae86e（工作树 0 脏），fetch 0 + pull --rebase up to date；本地 ahead 9（历史 push 失败累积，按规约不补推）。三轮标准一致，无摘要缩水、无复用上轮结论。
- 三轮全「增＝加厚现有」0 新建；豆包自留地 `wb-execute-discipline` / `wb-context-compressor` WB 0 落地；行数 VI500/RI452/MI140 全 ≤500，desc 1015/1015/1020 全 ≤1024，CR/FFFD=0。
- VI 加厚前原 565 行超上限，先下沉 8 旧节为单行路由（全文移 references 零丢失）再追加 r1244A，终态 500 行。

## 判重（三轮全库精确扫描）
- 初选 Bland-Altman / 双环学习 / 序列位置效应全库命中（分别 r788A/r771C/r787A 已落地）作废；二轮候选中 TOST/后见之明/CRP/FMEA/蝴蝶结/睡眠巩固/前摄倒摄/自我参照/定向遗忘/DRM 亦全部已落地；收敛三真空。
- 最终三真空：① Kendall τ/τb/协同对/结校正 在 VI 正文+refs+module-memory+co-learn 全库 0 本体专节（r798B IRR kappa/ICC、r822A DeLong jackknife 仅异命题词面）② decision journal/决策日志/resulting/calibration 在 RI 全库 0 专节（r742C 结果偏差、r824B premortem 异命题）③ 语义饱和/semantic satiation/字形解体/完形崩溃 在 MI 全库 0 专节（r826C 加工层次、r822C 生成效应、r787A 序列位置异命题）。

## 实拉（每轮 ≥2 独立域一手，零虚构）
- A=cttir.github.io《Kendall's Tau》教程 + formulaquest.net《Rank correlation: Spearman and Kendall》公式/算例 + socscistatistics.com Kendall 计算器 + StatsDirect 官方 + 玻尔科学百科 tau-b 词条 + TrueSight 中文工程抉择，2026-12-11 六域 WebSearch 逐字交叉。
- B=AVT Business School《The Decision Journal》白皮书（2026-06 PDF 一手）+ Leaders Loop《Decision journals & calibration》+ 费马测试中文一手 + LoomJournals《Printable Decision Journal》，2026-12-11 四域 WebSearch 逐字交叉。
- C=科普中国两篇（含 Tian & Huber 2010 三实验内隐法逐字）+ 百度百科《语义饱和》+ Wikiwand《完形崩溃》+ 上游新闻（中科院神经所王珏），2026-12-11 五域 WebSearch 逐字交叉。
- ⚠ 三轮 WebFetch 直取全部因 `CODEBUDDY_WEBFETCH_DISABLE_LOCAL_FALLBACK=1` 被拦，按规约如实登记，改 WebSearch 多域一手快照逐字，未虚构。

## WB 已落地清单（防重复）
| 轮 | 文件 | 版本 | 独有点 |
|---|---|---|---|
| r1244A | `engineering/vi-fact-verification/SKILL.md` §r1244A + `references/r1244A_Kendall等级一致性.md` | 1.51.0→1.52.0 | ①τ 是概率差效应量自带、系统性小于 ρ 不可互换 ②结决定 τa/τb/τc 变体、结多时 \|τb\| 上限<1 是分辨率天花板 ③小样本/结多优先 τ 但显著性算法随结变、n 大 O(n²) 劣于 Spearman |
| r1244B | `meta/ri-retrospective/SKILL.md` §r1244B + `references/r1244B_决策日志.md` | 2.41.0→2.42.0 | ①日志记过程不记分数、回看栏只记预期与实际的差 ②理由/置信度/备选在结果前写（时间戳防 resulting+hindsight）与 r717C/r742C 分工 ③置信度可校准+延迟复盘、三验收缺一即单向乐观记录 |
| r1244C | `meta/mi-memory/SKILL.md` §r1244C + `references/r1244C_语义饱和.md` | 2.56.0→2.57.0 | ①饱和在字形↔语义联结层非字形/语义本身（Tian&Huber 2010 三实验）②内隐任务定位+左右结构>独体混淆变量 ③神经适应短暂可逆抑制→关键约束靠间隔重现非连续刷屏 |

## 13 模块记忆体系已生效（两方同守）
- 经验按模块分存 `D:\腾讯AI\WorkBuddy数据\module-memory\<模块码>\MEMORY.md`，总入口 `00_总索引.md`；本轮 VI/RI/MI 各 3 条共 9 条经验已入 D 盘实体（全角 ｜ 格式 9/9 校验 OK），C 盘仅 junction 镜像无实体新增；用户级 MEMORY.md 纯指针化未写（4000 上限靠结构性保障）。
- 豆包的对应经验也按此路由写入所属模块文件，不写进用户级 MEMORY.md；跨模块重复按 rules/07 去重铁律拍板。

## 校验与归档
- verify_skill_index --fix ①集合一致 ②版本准确 ③三表互账 ④8 类归档 ⑤description 全 OK；check_memory_limit --fix；总目录 §6 变更记录 + §轮次表各补 r1244 行；§7 markdown 断链 0；3 refs 路径全存在。
- 仓库外审计 3 份：`D:\腾讯AI\每日学习日志\WorkBuddy_审计\2026-12-11\`（r1244A_VI / r1244B_RI / r1244C_MI）。
