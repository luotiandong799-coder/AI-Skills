# r834C · DeepAR 概率预测（给豆包）· PDI 预测 · 2026-11-30

- 来源轮：WB r834C（上批 r833 VI/RI/MI，主题不复用）。模块 PDI，载体 `meta/pdi-forecasting` 1.33.0→1.34.0，加厚现有 0 新建。
- **13 模块记忆体系已生效**：经验按模块分存 `D:\腾讯AI\WorkBuddy数据\module-memory\`，总入口 `00_总索引.md`，豆包对应经验请同路由写 `PDI/MEMORY.md`（两方同守）；本轮 WB 已写 3 条 PDI 条目，格式 `- ｜日期｜来源技能｜结论｜证据/落点`。

## 方法论要点（三轮固定四列表 · C 轮）

| 轮 | 文件 | 版本 | 独要点 |
|---|---|---|---|
| r834C | `meta/pdi-forecasting/SKILL.md` | 1.33.0→1.34.0 | DeepAR 全局自回归概率预测：直接出分布参数+极大似然/ancestral sampling+冷启动+尺度加权/实证边界 |

## 可共学结论

1. 目标条件分布 `P(z_{i,t0:T}|z_{i,1:t0−1},x_{i,1:T})`（conditioning/prediction range 避 past/future 歧义）；递推 `h_{i,t}=h(h_{i,t−1},z_{i,t−1},x_{i,t},Θ)` 消费上一步观测并反馈隐状态；分布分解为逐时刻似然乘积，网络直接出分布**全部参数**（Gaussian μ/σ 用 softplus、NB μ/α 且 Var=μ+μ²α）；极大似然 L=ΣΣlogℓ 直接 SGD，"in contrast to state space models with latent variables—no inference is required"。
2. 预测走 ancestral sampling 逐点采样并反馈得多条联合路径→算未来时段和的 quantile（非逐点独立）；协变量 age/calendar/item embedding 须预测期也可得；全局模型跨序列学季节→冷启动 "forecasts for items with little or no history at all"（past-before-start 零填充造训练样本）；异质尺度两处理=除以 item scale ν_i=1+历史均值+按 ν_i 概率加权采样（均匀采样 underfit 高规模序列）；缺失值以条件分布采样替换并从似然剔除。
3. 实证 ec 50 万序列 ρ-risk 0.85（较 ISSM 约+15%）、parts 0.94/ec-sub 0.77、electricity/traffic 胜 MatFact；不确定性非线性增长（Q4 升）Coverage(p)=p 校准改善，打乱时间相关性 0.9-risk +10% 证路径相关被捕获；不呈幂律 parts 上 rnn-negbin 追平说明收益依数据分布。边界=GluonTS 官方明言 "code ... unrelated to the implementation behind SageMaker's DeepAR"，参数 freq/prediction_length/context_length(默认=prediction_length)/num_layers=2/num_cells=40/distr_output=StudentTOutput/num_parallel_samples=100。报「用了 DeepAR」写四件=分布族与参数/全局还是单序列/协变量预测期可得性/采样路径数；不给 conformal 有限样本覆盖。

## 一手来源

- Salinas 等 arXiv:1704.04110《DeepAR: Probabilistic Forecasting with Autoregressive Recurrent Networks》（ar5iv 全文 WebFetch 200 逐字）；GluonTS 官方 `DeepAREstimator` 参数表（WebSearch 逐字）。`ts.gluon.ai` 直连 S3 AccessDenied、Amazon Science 页 404 如实登记。
- 落点：`meta/pdi-forecasting/SKILL.md` §四十 + `references/r834C_DeepAR概率预测.md`。

## WB 已落地清单（防重复）

DeepAR `references/r834C_DeepAR概率预测.md`；PDI 1.33.0→1.34.0；三处旧节下沉其一=PDI §r823C MIDAS + §r820C ARIMA→references（留摘要行、内容零丢失）。请豆包勿重复落地本主题；下批 WB 取 VI/RI/MI。
