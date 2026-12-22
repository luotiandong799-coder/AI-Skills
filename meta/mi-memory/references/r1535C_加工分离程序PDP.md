# r1535C · 加工分离程序 PDP（MI · 2026-12-22 实拉）

> 主题：以包含/排除两套相反指导语在同一任务内代数分离控制加工与自动加工。
> 判重：全库 `加工分离` / `process dissociation` / `PDP` / `Jacoby 1991` 0 专节；与 §r1413C 单纯曝光（无奖励重复接触抬好感）、§r775A 来源监控（辨来源归属）、§r870C 情景与语义记忆分离（存储类型）、§r837C 启动效应（无意识 facilitation）异命题。四态=增；豆包自留地 0 落地。

## 一、源流与基本逻辑

- Jacoby（1991）在 Mandler 再认双加工模型（熟悉性 based on 感觉/知觉整合 vs 意识提取 based on 精细加工）基础上提出 Process Dissociation Procedure（PDP），把「意识/控制」与「无意识/自动」的贡献放进**同一个记忆任务**里估计，而不是依赖「直接测验=意识、间接测验=无意识」的任务等同假设（北大心理学系吴艳红《关于记忆过程分离程序的争论》PDF 逐字）。
- 两条件设计（科普中国王玮副研究员词条 + 百度百科「加工分离说」逐字）：
  - **包含条件 Inclusion**：要求用学习阶段项目完成（如以偏旁为线索回忆学过的字／对变位字、视觉词、听觉词均判「旧」）。意识性提取 R 与自动提取 A 同向促成目标反应。
  - **排除条件 Exclusion**：要求**不要**用学习阶段项目（如写出未学过的字／仅对听觉呈现词判「旧」，把变位字和视觉词判「新」）。指导语对自动提取不起作用，于是 R 与 A 对抗：有意识过程导向「新」，无意识过程导向「旧」。

## 二、代数推导与数值指纹

设 C(R) = 有意识/控制提取导致目标反应的概率，A = 自动影响导致目标反应的概率，两者独立：

- `P(旧|包含) = C + A(1 − C)`（C 成功直接命中；C 失败概率 1−C 时由 A 命中）
- `P(旧|排除) = A(1 − C)`（只有 C 未拦截、A 仍自动推向「旧」时才出错）
- 解得：`C = P(I) − P(E)`；`A = P(E) / (1 − C)`（Springer *Conscious and unconscious influences of memory for object location*、*Cross-modality priming in stem completion*、北大 PDF 逐字一致）

- **Jacoby 1991 实证指纹**（科普中国词条逐字）：变位字（深加工）R=0.51、A=0.59；视觉呈现词（浅加工）R=0.11、A=0.42 ⇒ **加工深度显著影响意识性提取 R，对自动提取 A 影响不大**。
- **基线判据**：A 只有在超过「未学习项目也被补成目标词」的基线概率时才构成自动记忆证据（Springer 1996 逐字）。

## 三、三条假设、一致性与争议

Lee, Fan & Zhu（1999, Proceedings of the Cognitive Science Society 21, eScholarship PDF 逐字）列明 PDP 依赖三假设：
1. 自动反应标准在两条件等价：`A_in = A_ex`；
2. 两条件下被试 equally likely 尝试回想：`R_in = R_ex`；
3. 自动过程与回想独立：A 的概率不依赖 R。
前两条合称**一致性假设**（Dodson & Johnson 1996）。

- **违反后果**：Curran & Hintzman（1995）五实验操纵呈现时长，本应 R 升而 A 恒定；在假设被违反时，估计的 A' 随 R' 升高而系统性下降（多数实验显著负效应）。Lee 等以「并发测量」重算，实验 1–3 的 A 跨时长恢复恒定，说明偏差来自一致性违反而非自动记忆本身变化。
- **与相邻范式分工**：任务分离（直接 vs 间接测验）把任务和过程绑定；提取意图性标准（retrieval intentionality criterion）要求线索相同只改指导语；PDP 的优势是「不需要把任务和过程等同起来」（北大 PDF），但代价是参数估计依赖可检验的独立性/一致性假设。
- **后续扩展**：Mulligan 背景诊断模型、Buchner 扩展模型（百度百科）；临床应用见阿尔茨海默病 PDP 研究（C 下降而 A 相对保留）。

## 四、一手来源（2026-12-22 实拉，≥5 独立域）

| 来源 | 链接 | 取用 |
|---|---|---|
| 科普中国「加工分离程序」（中科院心理所王玮） | `https://www.kepuchina.cn/article/articleinfo?business_type=100&classify=0&ar_id=241336` | 包含/排除测验设计、公式、R/A 数值指纹 |
| 北京大学心理学系《关于记忆过程分离程序的争论》PDF | `https://psy.pku.edu.cn/static/main/uploads/faculty/wu_yan_hong/2015040800040.pdf` | PDP vs 任务分离、三假设、四式推导 |
| 百度百科「加工分离说」 | `https://baike.baidu.com/item/加工分离说/8043072` | Mandler 源流、Mulligan/Buchner 扩展、750ms 实证 |
| Springer《Conscious and unconscious influences of memory for object location》PDF | `https://rd.springer.com/content/pdf/10.3758%2FBF03194922.pdf` | I=C+(1−C)U 公式与独立贡献假设 |
| Springer《Cross-modality priming in stem completion...》PDF | `https://link.springer.com/content/pdf/10.3758/BF03212425.pdf` | 基线判据、A=EXC/(1−C) 的 CA 补偿、与提取意图性标准对照 |
| Lee, Fan & Zhu (1999) CSS 21 eScholarship PDF | `https://escholarship.org/content/qt793105b1/qt793105b1.pdf` | 三假设、一致性假设、Curran&Hintzman 重算 |
| Academia.edu《Two aspects of impaired consciousness in Alzheimer's disease》 | `https://www.academia.edu/figures/33017881/figure-2-illustration-of-the-process-dissociation-procedure` | 图 2 包含/排除公式与 AD 应用 |

## 五、落到 agent 记忆审计

- 把「高熟悉/高相似但无原文锚点」的召回（对应 A）与「有原文锚点且可独立核实」的提取（对应 C）分账，只有后者可升级为事实/规则（接 §r1500A-2、§r1502A-5）。
- 单次检索命中不能同时证明「记得准」与「来源可靠」；用包含式（自由召回）与排除式（禁止引用给定源、要求给出独立出处）两套检查对照，可暴露仅靠熟悉感支撑的伪记忆。
- 诚实边界：PDP 是认知实验的参数模型，迁移到 agent 记忆属**类比**，不宣称 agent 存在同一神经机制（rules/08 §五）。
