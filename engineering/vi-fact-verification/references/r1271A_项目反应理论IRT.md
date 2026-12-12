# r1271A · 项目反应理论 IRT（VI · 2026-12-12 实拉，全文逐字 + 判非）

> 定位：本条管「用项目级概率模型做测验/量表验证，测量精度随能力 θ 变化」，与 VI 既有 CTT 系指标（Kappa/ICC/α、CFA/测量不变性、Bland-Altman）互补——CTT 用一个整体信度概括全测验，IRT 把精度写成 θ 的函数。判重全库「项目反应理论/IRT模型/项目特征曲线/测验信息函数/计算机自适应/难度参数/区分度参数/猜测参数/三参数模型」全 0 专节（IRT=51 命中均 first 子串；Rasch 1 处标题属 PDI 语境）。

## 一、来源（≥2 独立域一手，2026-12-12 WebSearch 逐字）

1. PedagogyPath《Item Response Theory for Educators》https://www.pedagogypath.com/item-response-theory-for-educators — 英文一手，1PL/2PL/3PL 公式与参数解释、CAT、GRE/GMAT/TOEFL/NAEP/PISA 均 IRT 校准。
2. 语雀 agufish《CAT 计算机自适应测试系统》https://www.yuque.com/agufish/tech/hdd0kaqo838928rl — 中文一手，IRT 作为 CAT 数学基础、三模型公式、ICC 曲线。
3. 知经 knowecon《心理测量学》https://knowecon.com/wiki/心理测量学 — 中文，Lord/Rasch 1950-60s 发展史、参数不变性、信息函数、与 CTT 对比。
4. Grokipedia《Item response theory》https://grokipedia.com/page/Item_response_theory — 英文，四条核心假设（单维/局部独立/单调/参数不变）、Birnbaum 2PL/3PL 史、DIF。
5. 中国国家图书馆《计算机自适应英语能力测试模型设计与效度验证》http://mylib.nlc.cn/allSearch/searchDetail?...fid=006805486 — 中文学术，CALT、项目/样本独立性、二元与多元计分模型（GRM/PCM/GPCM）。

## 二、核心模型（逐字公式）

- 1PL/Rasch（难度 b only）：P(X_ij=1|θ_j,b_i) = 1/(1+e^(−(θ_j−b_i))) = σ(θ_j−b_i)。 ability=difficulty 时 50%；高 1 logit ≈73%；高 2 logit ≈88%。
- 2PL（+区分度 a）：P = σ(a_i(θ_j−b_i))。a 高=曲线陡、在 b 附近区分锐利；a 低=曲线近平、任何能力段都分不出人。
- 3PL（+猜测 c）：P = c_i + (1−c_i)σ(a_i(θ_j−b_i))。选择题有蒙对地板概率（k 选项 ≈1/k），选择题标准形式。
- 多元计分：等级反应 GRM / 部分学分 PCM / 广义部分学分 GPCM（有序或多类别反应）。

## 三、独有点（本轮落 SKILL 的三条）

1. **CTT 的单一信度 vs IRT 的 θ-函数精度**：CTT 用一个信度系数概括整测验，IRT 的测量精度是能力 θ 的函数——某能力水平上信息量越大该水平误差越小。→ 判据：报"测验准不准"之前先问"对哪段能力准"；同一测验对不同 θ 段精度不同，一个整体数字会掩盖这个差异。信息函数 I(θ) 是该 θ 上测量精度的直接表达。
2. **参数不变性（item/ability invariance）是 IRT 相对 CTT 的关键优势**：题目难度/区分度估计不依赖施测样本的能力分布；能力 θ 估计不依赖所施测的具体题目，同一受试者参加不同测验的 θ 在同一量尺上可比。→ 判据：这正是 CAT 能"题不同仍可比较"的前提；CTT 的分数则绑在具体试卷上。注意不变性是模型假设+拟合充分时的性质，拟合差时不成立。
3. **CAT=IRT 驱动的选题 + 四假设门槛**：CAT 按当前 θ 估计从题库选信息量最大的下一题，用最少题达到同等精度（GRE/GMAT/TOEFL/百词斩词汇测试均其简化版）。成立靠四假设：单维性（同一卷测单一特质）、局部独立性（给定 θ 后反应独立）、单调性（θ 越高答对概率越高）、参数不变性。→ 判据：四假设不成立（多维/题间耦合/猜测主导）时套 IRT 参数会得到看似精确实则无效的 θ；先验假设再看参数。

## 四、与既有条目的分工

- 与 §Kappa/ICC/α（r798B 评分者间信度）、§CFA/测量不变性（r1248A）：那些属经典测量理论，ROP 用整体一致/结构效验；本条用项目级概率模型与 θ-函数精度，是验证层的方法论扩张，不是替代。
- 与 §Bland-Altman（相关非一致）：那验两方法一致性；本条验测验项目质量与能力估计。
- 边界：IRT 适用性依赖样本量与模型拟合（1PL 需大样本稳、3PL 猜测参数易不稳），本条给的是"何时用/读懂参数/验假设"，不是参数估计算法（MML/EAP 属实现层，未纳入）。
