# r1635A · 决策场理论 DFT：偏好是随时间累积的随机状态，阈值决定选择与时延（DI · 2026-12-27 实拉）

> 判重五重锁：全库 `决策场理论`/`Decision Field Theory` 0 专节；GH 自用仓 `luotiandong799-coder/AI-Skills` `gh search code` 0 命中；四态=增（加厚现有）；豆包自留地 `wb-execute-discipline`/`wb-context-compressor` 0 落地。

## 一手来源（≥4 独立域，实拉日期 2026-12-27）
1. Roe, Busemeyer & Townsend (2001)《Multialternative Decision Field Theory: A Dynamic Connectionist Model of Decision Making》, *Psychological Review* 108(2):298–319，Indiana University 原版 PDF：`https://jbusemey.pages.iu.edu/Roe_Psy_Rev.pdf`
2. Busemeyer & Johnson (2003)《Computational models of decision making》, Handbook of Judgment and Decision Making 章，IU 原版 PDF：`https://jbusemey.pages.iu.edu/ComputationalMOdels.pdf`
3. Busemeyer & Townsend (1992)《Fundamental derivations from decision field theory》, *Mathematical Social Sciences* 23(2):147–177，IU 原版 PDF：`https://jbusemey.pages.iu.edu/B&T_1992.pdf`
4. Busemeyer & Townsend (1993)《Decision field theory: a dynamic-cognitive approach to decision making in an uncertain environment》, *Psychological Review* 100(3):432–459, DOI 10.1037/0033-295X.100.3.432，CiNii 著录：`https://cir.nii.ac.jp/crid/1363951794293973760?lang=en`
5. 中文百科词条（描述性对照）：`https://www.wikiwand.com/zh/dictionary/决策场理论`

## 独点1 · 动态随机累积，不是静态效用排序
- 原文逐字：`A new state of preference P(t + 1) is formed at each moment from the previous preference state P(t) and the new input valence vector, V(t), according to the following linear stochastic difference equation: P(t+ 1) = SP(t) + V(t+ 1).`
- `The dynamic behavior of this model is determined by two factors: the initial preference state P(0) at time t = 0, and the feedback matrix S.` 初始状态可承载现状偏差/习惯/历史记忆；新题常设 `P(0)=0`。
- 效用项 `V(t)` 由三部分组成：各选项在属性上的主观评价 `m_i`、随时刻波动的注意权重 `W`（原文 `The attention weights vary from moment to moment due to changes and fluctuations in attention to the attributes over time`）、以及选项间比较产生的瞬时效价。
- 理论定位是**描述性认知过程模型，不是规范性「应该选什么」理论**：它同时给出选择概率与决策时长（Busemeyer & Townsend 1993 摘要列 9 类现象：随机占优违背、强随机传递性违背、选项独立性违背、序列位置效应、速度—准确性权衡、选择概率与决策时间负相关、时间压力下偏好转向、回避冲突慢于趋近冲突、选择与出售价之间的偏好倒置）。

## 独点2 · 两种停止规则把「截止时间」与「证据门槛」分开
- 原文逐字：外部控制停止时间 `Externally controlled stopping time`＝到指定时刻 `t` 选当时偏好最高的选项（如 `Pr[A | {A,B,C} at time t] = Pr[P_A(t) and P_C(t)]`）；内部控制停止＝`as soon as the strength of preference for an option crosses a threshold, and the first option to exceed the threshold is then chosen`，选择概率与决策时间由**首次通过时间分布**（first passage time distribution）给出（Busemeyer & Townsend 1992 / Busemeyer & Diederich 2000 有解析式，多选项可 Monte Carlo 模拟）。
- 阈值 `θ` 是速度—准确性的唯一主旋钮：Busemeyer & Johnson 2003 原文 `If θ is set to a low threshold, then only a weak preference is required to make a choice. In this case, decisions are made very quickly... likely to lead to a choice with bad unforeseen outcomes`，`For more serious decisions, θ is set to a very high threshold`；`Impulsive individuals may tend to use lower thresholds, while perspicacious individuals may tend to use higher thresholds`。`θ` 在 0.20–8.0 范围内，决策时间与选择概率随阈值单调上升。
- Diederich (1997) 多属性版：先处理重要维度、后处理次要维度；短期限低阈值时只看最重要维度，**期限拉长后新增属性若与最重要维度冲突，可反转演化中的偏好方向**（原文 `this additional processing can reverse the direction of the evolving preference state`）。

## 独点3 · 上下文效应与落地四件
- MDFT 用同一套原理解释三效应：相似性效应（违反不相关选项独立性）、吸引效应（被支配诱饵提升目标）、折中效应（原文 `the compromise is chosen more frequently than either of the extremes`，且由新增**竞争性**而非被支配选项引发）；加权加性效用模型与 Thurstone 模型是 MDFT 特例，并可模拟 EBA 搜索过程。
- 落地四件：① 列选项×属性主观评价矩阵与初始偏好 `P(0)`（显式写现状偏差）；② 逐轮注意力权重与效价采样（不假定一次定权），用 `P(t+1)=SP(t)+V(t+1)` 或蒙特卡洛累积偏好轨迹；③ 明确停止规则＝外部截止时刻还是内部阈值 `θ`，高 stakes 调高 `θ`、时间压力调低 `θ`，并同时报「选谁」与「需要多久/多少信息才收敛」；④ 汇报偏好反转与上下文（诱饵/排序/时间压力）敏感性，不把单次路径当稳定排序。
- 与既有分工：r1378B 贝叶斯决策与期望效用、r1537A 最优停止/秘书问题给规范解与最优停止点；DFT 补**偏好在审议中随时间随机演化、阈值与注意力波动如何改变选择**，是描述性过程层而非规范层。与 r1621A 因果与证据决策理论正交。
