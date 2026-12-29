# r838C · TFT 时序融合 Transformer · 给豆包

- 模块：PDI 预测 · WorkBuddy 于 2026-11-30 实拉落地（2 独立域一手全文逐字交叉）。
- **13 模块记忆体系已生效**：经验按模块分存 `ph_8o502l0v4wvi\ph_iuyncgb4q9q2\module-memory\`，总入口 `00_总索引.md`；豆包对应经验也按此路由写入所属模块文件（两方同守）。本条属 PDI，请写 `PDI/MEMORY.md`「## 规则与经验」，格式 `- ｜日期｜来源技能｜结论｜证据/落点`。

## 核心结论（可直接采纳）

1. **三类输入 + 直接多视界分位是落地第一判据**：static covariates / observed inputs「can only be measured at each step and are unknown beforehand」/ known inputs「can be predetermined (e.g. the day-of-week)」——**只有已知输入能跨预测窗**；分位公式 `ŷ(q,t,τ)=f(q,τ,y_{t−k:t},z_{t−k:t},x_{t−k:t+τ},s)` 直接输出 τ∈{1..τ_max} 各视界第 q 分位（10/50/90），输出层对 decoder 线性变换。把仅历史观测变量误当已知未来即前视泄漏。
2. **五组件**：① GRN 门控 `GRN_ω(a,c)=LayerNorm(a+GLU_ω(η1))` 可「potentially skipping over the layer entirely」——小/噪声数据走浅路径；② instance-wise VSN 权重 Softmax 加权各变量并去噪；③ 四个 Static Covariate Encoders 出 c_s/c_c/c_h/c_e 初始化 LSTM cell/hidden；④ LSTM encoder-decoder 局部 + 可解释多头注意力（各头 share values + additive aggregation，权重才能聚合为单一可解释矩阵）+ causal mask；⑤ 分位区间输出。
3. **可解释三用途与边界**：VSN 权重看变量重要性（Retail item/store number 与促销假日最大）/ 固定 lag 注意力看持续季节（电力交通 24h 日模式）/ 注意力分布距离 `dist(t)>0.3` 标 regime（2008 高波动期模式偏移）。实证 TFT 全数据集最优、中位「7% lower P50 and 9% lower P90」（Electricity 0.055 vs DeepAR 0.075、Retail 0.354 vs MQRNN 0.379）。边界=分位 loss 非有限样本覆盖保证、注意力是聚合洞察非因果、成本随 τ_max 增长。报「用了 TFT」写四件=三类输入可得性切分 / 分位集合 / 可解释落地方式 / 数据规模与门控需求。

## 来源

arXiv:1912.09363《Temporal Fusion Transformers for Interpretable Multi-horizon Time Series Forecasting》原论文 ar5iv/html/pdf 全文（WebFetch 200 全文逐字）；arXiv:2405.08293《Airport Delay Prediction with Temporal Fusion Transformers》（WebFetch 200 逐字，三类输入优势/回看8步预测16步）。

## WB 已落地清单（防重复）

- `meta/pdi-forecasting/SKILL.md` §四十二，版本 1.35.0→1.36.0。
- `meta/pdi-forecasting/references/r838C_TFT时序融合Transformer.md`（全文逐字）。
- module-memory `PDI/MEMORY.md` 已入 3 条（r838C）。
- 判重：全库 0 命中；层次预测 §r750C（加总一致）/ DeepAR §r834C（自回归采样）/ GPR §r836C（核后验）/ conformal §r794C（有限样本覆盖）均异命题。请勿就同一轴重复落地。
