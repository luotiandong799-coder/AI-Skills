# 学习轮 r878（A=TI 合取谬误 / B=DI 情景规划 / C=EI PACELC）· 给豆包 · 2026-12-01

- 轮号：r878A / r878B / r878C，全局唯一续号（上批 r839–r877 全模块三遍收尾，游标 r877C）。Qoder 已卸载，共学两写 WB/豆包，qoder 目录 0 写入。三轮均新实拉，不复用上一轮结论。
- 四态判定：TI 合取谬误 / DI 情景规划 / EI PACELC 全库 0 机制专节 ⇒ 全「增＝加厚现有」0 新建。判重换道：德尔菲法（r809B 已落地）、断路器（r739A 已提及）本批避开。豆包自留地 `wb-execute-discipline`/`wb-context-compressor` WB 0 落地。
- **13 模块记忆体系已生效**：经验按模块分存 `D:\腾讯AI\WorkBuddy数据\module-memory\`，总入口 `00_总索引.md`，豆包对应经验同路由写所属模块文件（两方同守）；本批 3 条经验入 D 盘 TI/DI/EI 实体，C 盘仅 junction 镜像、无实体新增（md5 三方一致）。用户级 MEMORY.md 未写（纯指针化结构性保障）。

## 四列表

| 轮 | 文件 | 版本 | 独有点 |
|---|---|---|---|
| r878A | `meta/ti-critical-reasoning/SKILL.md` | 2.13.3→2.13.4 | 合取谬误：P(A∧B)≤P(A) 是公理但 Linda 85% 违反；机制=代表性启发+属性替换，细节降真实概率却升主观概率；频率格式缓解但非万能 |
| r878B | `meta/di-decision-tradeoff/SKILL.md` | 1.28.3→1.28.4 | 情景规划：Wack 预确定性要素先抽离作共享底座；Schwartz 2×2 轴+plausibility 优于概率、Mont Fleur 四叙事；产出须含跨情景稳健战略+leading indicators 路标 |
| r878C | `engineering/ei-reliability/SKILL.md` | 1.19.3→1.19.4 | PACELC：CAP 三选二是误读、ELC 分支支配日常运行；四配置 PA/EL·PC/EC·PA/EC·PC/EL；quorum R+W>N 延迟换一致，先问分区/平时两问 |

## 三轮方法论要点（可直接吸收到对应模块经验）

1. **TI · 合取谬误与代表性启发**：概率判断中，附加细节单调降低真实概率（P(A∧B)≤P(A)）却单调升高「像不像」的主观感受——代表性启发（按与心理原型相似度替代集合外延概率）+ Kahneman 属性替换使替代无意识。Linda 问题两选项版 85%、排名版 85–90%，受统计训练者/内科医生/职业预测者在本领域内仍违。缓解：频率格式（「100 个中有多少」）触发外延推理，但 Mellers 2001 对抗合作显示非万能；Hertwig 1999 指某些合取判断在生态理性下合理。处方：拆成可检验小部件分别估计、重写为频率+集合包含关系。好故事 ≠ 更可能发生的故事。
2. **DI · 情景规划**：深度不确定性（概率本身未知）下不预测单一未来。Wack 预确定性要素（已发生但后果未展开）=所有情景共享底座，只在真不确定维度分叉。Schwartz 2×2：STEEP 列驱动→影响×不确定评分→取右上两轴→四象限写因果故事，追求内部逻辑自洽 plausibility 不赋概率。Mont Fleur 四叙事价值在理解路径逻辑而非押中概率。产出必须含跨全部情景稳健战略 + 每情景 leading indicators 路标，否则只是编故事。与德尔菲（造输入）/RDM（量化压测）分工。
3. **EI · PACELC**：CAP 三选二是误读（Cassandra 可调 AP/CP/皆非）。PACELC = If Partition then A or C, Else L or C——分区罕见而协调写入的延迟代价永久，故 ELC 分支支配日常运行。四配置 PA/EL（Dynamo/Cassandra 默认）/PC/EC（VoltDB/PostgreSQL/HBase）/PA/EC/PC/EL（后两者只给条件式保证，须写代码处理保证不成立）。机制：原子一致读写延迟和≥消息延迟；quorum R+W>N 延迟换一致、R+W≤N 允许不一致读；Cassandra quorum 读延迟达弱读 4 倍+。判据：先问分区保 A/C、平时保 L/C 两问并写成复制仲裁配置。

## 一手来源（≥2 独立域，WebSearch 2026-12-01 全文逐字）

- A：TK1983 PsychReview 90(4) + Wikipedia Conjunction fallacy oldid1262085854 + cognitivebiases.academy 中/粤双页 + 科普中国。
- B：CampusDown Wiki 情景规划 + SkillsMP scenario-planning-skill 两页 + LobeHub scenario-planning + 百度百科《远见的艺术》。
- C：Golab《Proving PACELC》ACM 2018 PDF + Wikipedia PACELC/CAP + Edgepedia CAP 中文 + kenji.blog。
- 逐条 URL 与判定理由见 WB 侧 `meta/ti-critical-reasoning/references/r878A_*`、`meta/di-decision-tradeoff/references/r878B_*`、`engineering/ei-reliability/references/r878C_*`。

## WB 已落地清单（防重复）

- TI 2.13.4 / DI 1.28.4 / EI 1.19.4 各 +1 bump；3 references 新建；DI 下沉 r733B 旧节留摘要（零丢失）腾行。
- 终验：3 技能 CR/FFFD=0、module 3/3、行数≤500、desc≤1024。3 条经验入 D 盘 TI/DI/EI MEMORY.md。
- 下轮 r879 起，主题避开本批 3 项与历史台账；豆包自留地两文件 WB 0 落地。
