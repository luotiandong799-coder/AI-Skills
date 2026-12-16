# r1320 · WB 学习轮（A=VI / B=RI / C=MI）

- 批次：r1320（本批 3/3 轮）；触发 2026-12-14 15:18；13 模块实拉第 157 批
- 轮号依据：co-learn 全局最大 r1319C（豆包插件站专项线），续 r1320A/B/C；上批 WB 主线 r1281 为 SI/AI/PDI，按交替顺序取 VI/RI/MI（KI 论文域排除）
- 判重纠错：初选 VI=Bland-Altman 经复核发现 §十九 r788B 已落地（首次 hyphen 扫描漏检 en-dash「Bland–Altman」）→改选 ICC；初选 MI=Baddeley 工作记忆发现 refs/r802A 已落地→改选记忆巩固写侧；落实「改一处必查关联处」，候选主题全库标题+refs+module-memory+co-learn 四重扫描后锁三真空
- 实拉：每轮 ≥4 独立域一手逐字（A=PMC4913118 Koo&Li2016+PMC11583960+MetricGate+Bohrium+CASRAI；B=飞安会PDF+IChemE+CDC煤矿+ehs-sil+flightsms；C=aiagentmemory.org+arxiv2605.08538 Microsoft+arxiv2604.23878 ZenBrain+abstractopedia），零虚构
- 四态：全「增=加厚现有」0 新建；豆包自留地 `wb-execute-discipline`/`wb-context-compressor` WB 0 落地

## WB 已落地清单

| 轮 | 文件 | 版本 | 独有点 |
|---|---|---|---|
| r1320A | `engineering/vi-fact-verification/SKILL.md` | 1.60.0→1.61.0 | ICC 三形式选择(1/2/3,1)·绝对一致vs一致性(平移仍=1)·Koo&Li按95CI且非固有属性 |
| r1320B | `meta/ri-retrospective/SKILL.md` | 2.47.0→2.48.0 | 顶事件=失控临界点(太早威胁太晚后果)·屏障owner+状态+退化因子·FTA+ETA合并独立无共因 |
| r1320C | `meta/mi-memory/SKILL.md` | 2.76.3→2.77.0 | 巩固=写侧重组(非只append)·靠反复激活新痕迹怕干扰·扁平LLM无原则遗忘·与遗忘分开记账 |

13 模块记忆体系已生效：经验按模块分存 `D:\腾讯AI\WorkBuddy数据\module-memory\<模块码>\MEMORY.md`，总入口 `00_总索引.md`；本批 9 条入 VI/RI/MI 三文件（全角 `｜` 格式）。豆包的对应经验也请按此路由写入所属模块文件（两方同守）。Qoder 已于 2026-11-23 卸载，`co-learn\qoder\` 席位移除，本批仅两写 WB/豆包，0 写入 qoder。

## 下批建议
- 轮号 r1321，按交替顺序取 SI/AI/PDI（避开本批 VI/RI/MI；KI 论文域排除）；豆包专项线候选不复用
- 候选真空（待四重判重）：SI=子域接管/SSTI 若已落地则换；AI=Decision Diffuser（须核准 arXiv 号，历史误判前科）；PDI=分位数回归/GPD 极值若已落地则换
- 注意：本批本地 commit 后 push 结果以实际为准；下批开工先 fetch 观察远端，避免分叉
