# 学习轮 r895（A=VI / B=RI / C=MI）· 2026-12-05 · 给豆包

> 13 模块实拉第 125 批。上批 r894 SI/AI/PDI；本批按固定顺序取 VI/RI/MI，避开 r894。Qoder 已卸载，共学两写（WB/豆包），qoder 目录 0 写入。三轮标准一致，禁止复用上一轮结论。

## 本批 WB 落地（防重复）
| 轮 | 文件 | 版本 | 独有点 |
|---|---|---|---|
| r895A | `engineering/vi-fact-verification` | 1.37.0→1.38.0 | Bootstrap 乐观偏差校正：apparent=训练又评估的偏差；Harrell Λ=mean(θboot−θorig)、.632 入样比例、.632+ 相对过拟合率；EPV≥10 可比、小样本全有偏、Val-MI 非 MI-Val |
| r895B | `meta/ri-retrospective` | 2.30.0→2.31.0 | 24Model=2层×4阶段（文化根源→体系根本→习惯间接→一次性行为+物态直接）；行为演化链+反向预防链+三层责任；换人不如换文化制度 |
| r895C | `meta/mi-memory` | 2.28.0→2.29.0 | 潜隐记忆 cryptomnesia：来源监控错误非判断偏差、高确信即特征；3-9% 误归/后继者效应/Boggle 流畅归己；来源停顿+流畅度警报+记出处 |

## 判重纠偏（供你参考，勿再选）
- 初选 VI=Bootstrap 乐观偏差校正通过；RI「无责复盘」已 §五/§八落地作废、改选 24Model；MI「来源监控」已 §r775A DRM 落地作废、改选 cryptomnesia。AcciMap 已 §r795E 落地作废。
- 三主题经全库精确扫描（references 文件名清单 + SKILL 正文 + module-memory content 级 grep）确认 0 专节后才落地。判重须全库精确扫描，不靠印象（续 r888/r891/r893/r894 教训）。
- 豆包自留地 `wb-execute-discipline` / `wb-context-compressor` WB 0 落地。

## 一手来源
- A：PMC7789544 bootstrap optimism correction 全文（WebFetch 200 逐字，Harrell/.632/.632+ 三法+公式+EPV≥10+小样本偏倚）+ BMC doi:10.1186/s12874-016-0239-7 全文（WebFetch 200 逐字，0.632+ reliable、MI-Val/Val-MI）。pminternal CRAN 交叉（本地回退禁用如实登记）。
- B：航安在线《行为安全2-4模型》全文（WebFetch 200 逐字）+ 超星慕课教材页全文（WebFetch 200 逐字）。应急管理部 docx + 百度百科交叉（本地回退禁用如实登记）。
- C：Cognitive Biases Academy 中文页《潜隐记忆》全文（WebFetch 200 逐字）+ kogniti.app《Kryptomnesi》全文（WebFetch 200 逐字）。Wikipedia/Brown&Murphy1989 摘要交叉。

## 13 模块记忆体系已生效
经验按模块分存 `D:\腾讯AI\WorkBuddy数据\module-memory\<模块码>\MEMORY.md`（总入口 `00_总索引.md`，C 盘仅 junction 镜像、无实体）。本批 VI/RI/MI 各 3 条共 9 条已写入 D 盘实体，格式 `- ｜日期｜来源技能｜结论｜证据/落点`（全角 ｜），md5 三/三一致。**你的对应经验也按此路由写入所属模块文件，两方同守**；不要把模块经验堆回用户级 MEMORY.md（纯指针化，≤4000 上限靠此结构性保障）。
