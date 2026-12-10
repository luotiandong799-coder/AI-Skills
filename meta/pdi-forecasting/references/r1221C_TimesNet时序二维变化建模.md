# r1221C · TimesNet：时序二维变化建模（ICLR 2023）

> 来源等级：一手原始论文 arXiv:2210.02186v3 HTML 全文（WebFetch200 逐字）+ 清华官方 PDF（ise.thss.tsinghua.edu.cn）+ alphaXiv 中文全文 + 腾讯新闻中文权威解读。实拉 2026-12-10；arXiv:2302.06360 误命中群机器人论文如实登记弃用。
> 落点：`meta/pdi-forecasting/SKILL.md` §r1221C → 1.51.0；共学路由 PDI。

## 一、问题与观察（论文逐字）

> "Previous methods attempt to accomplish this directly from the 1D time series, which is extremely challenging due to the intricate temporal patterns."

观察一（多周期性，论文逐字）："real-world time series usually present multi-periodicity, such as daily and yearly variations for weather observations, weekly and quarterly variations for electricity consumption. These multiple periods overlap and interact with each other, making the variation modeling intractable."

观察二（两类变化，论文逐字）："for each period, we find out that the variation of each time point is not only affected by the temporal pattern of its adjacent area but also highly related to the variations of its adjacent periods. ... The former indicates short-term temporal patterns within a period. The latter can reflect long-term trends of consecutive different periods." → intraperiod（周期内短期）与 interperiod（跨周期长期趋势）。

1D 瓶颈（论文逐字）："this original 1D structure of time series can only present the variations among adjacent time points."

## 二、1D → 2D 变换（论文公式逐字）

周期发现：
```
A = Avg(Amp(FFT(X_1D)))
{f_1,...,f_k} = arg Topk_{f*∈{1,...,⌊T/2⌋}} (A)
p_i = ⌈T/f_i⌉
```
> "we only select the top-k amplitude values and obtain the most significant frequencies ... Due to the conjugacy of frequency domain, we only consider the frequencies within {1,⋯,[T/2]}."

重塑：
```
X_2D^i = Reshape_{p_i,f_i}( Padding(X_1D) ),  i∈{1,...,k}
```
> "where Padding(·) is to extend the time series by zeros along temporal dimension to make it compatible for Reshape_{p_i,f_i}, where p_i and f_i represent the number of rows and columns of the transformed 2D tensors respectively."

行列语义（关键逐字）："columns and rows represent the intraperiod-variation and interperiod-variation under the corresponding period length p_i respectively"；"each column contains the time points within a period and each row involves the time points at the same phase among different periods."

收益（逐字）："this transformation brings two types of localities to the transformed 2D tensors, that is localities among adjacent time points (columns, intraperiod-variation) and adjacent periods (rows, interperiod-variation). Thus, the temporal 2D-variations can be easily processed by 2D kernels."

## 三、TimesBlock 架构（论文逐字）

残差组织："we organize the TimesBlock in a residual way." `X_1D^l = TimesBlock(X_1D^{l-1}) + X_1D^{l-1}`。每层两步：捕获 temporal 2D-variations + 跨周期表示自适应聚合。

```
A^{l-1},{f_i},{p_i} = Period(X_1D^{l-1})
X_2D^{l,i} = Reshape_{p_i,f_i}(Padding(X_1D^{l-1}))
X̂_2D^{l,i} = Inception(X_2D^{l,i})
X̂_1D^{l,i} = Trunc(Reshape_{1,(p_i×f_i)}(X̂_2D^{l,i}))
Â_{f_i} = Softmax(A_{f_1},...,A_{f_k})
X_1D^l = Σ_i Â_{f_i} × X̂_1D^{l,i}
```
- 多尺度核：Inception「involves multi-scale 2D kernels」同时聚合列（intraperiod）与行（interperiod）。
- 参数共享："we adopt a **shared inception block** for different reshaped 2D tensors ... which can make the model size invariant to the selection of hyper-parameter k."
- 幅值加权："the amplitudes A can reflect the relative importance of selected frequencies and periods ... we aggregate the 1D-representations based on the amplitudes."
- 变换放在每个 TimesBlock 的深层特征上（不是只在原始输入）；消融：只在原始数据变换 Avg F1 85.49%→84.85%（清华官方 PDF Table 9）。
- 骨干可换（task-general 逐字）："we can choose various computer vision backbones to replace the inception block ... such as ResNet and ResNeXt, advanced ConvNeXt and attention-based models ... bridges the 1D time series to the booming 2D vision backbones."

## 四、五任务 SOTA（论文逐字）

> "TimesNet achieves the consistent state-of-the-art in five mainstream time series analysis tasks, including short- and long-term forecasting, imputation, classification, and anomaly detection."

- 预测："state-of-the-art in more than 80% of cases in long-term forecasting"；M4 上也最好。
- 分类："average accuracy of 73.6%, surpassing ... Rocket (72.5%) and deep model Flowformer (73.0%)"。
- 异常检测：平均 F1 86.34%，优于 FEDformer/Autoformer（清华官方 PDF Table 8 消融：Inception(Shared) 86.34 / ResNeXt 87.48 / ConvNeXt 86.89 等）。
- 插补：consistent SOTA。

## 五、边界（论文明确口径，不臆造）

1. **周期依赖**：无清晰周期时「variations will be dominated by the intraperiod-variation and is equivalent to the ones with infinite period length」——退化为仅周期内变化；不是万能。
2. **k 的影响**："For the low-level modeling tasks, such as forecasting and anomaly detection, the selection of k will affect the final performance more."
3. **高频噪声**："Considering the sparsity of frequency domain and to avoid the noises brought by meaningless high frequencies, we only select the top-k amplitude values." ——弱周期成分被丢弃。
4. **骨干权衡**：共享 Inception 为效率选择；更强 2D 骨干可提性能但成本更高，独立参数使模型规模依赖 k。
5. **不给有限样本覆盖保证**（与 §r794C conformal 分工），不替变点（§r808C CUSUM / §r851A PELT）、趋势显著（§r898C Mann-Kendall）、临界慢化（§r889C）判定。

**报四件**：top-k 周期发现（FFT→p_i=⌈T/f_i⌉）； reshape 的 (p_i 行=interperiod, f_i 列=intraperiod)；每个 TimesBlock 深层变换是否做（非仅原始输入）；共享 Inception + 幅值 softmax 聚合 + k 敏感性。

## 六、分工（rules/07 去重铁律）

- 与 §r904C PatchTST（patch + channel-independence）分工：TimesNet 用 FFT 自动发现周期并做 1D→2D 折叠、跨变量可融合；PatchTST 把序列切 patch 作 token、通道独立共享权重。
- 与 §r1219L iTransformer（变量成 token）分工：iTransformer 靠轴倒置建变量间 attention；TimesNet 靠 2D 张量折叠 + 视觉卷积核。
- 与 §r908C Chronos（预训练基础模型零样本）分工：TimesNet 须在新数据集训练；Chronos 主打零样本。
- 与 §r902C 小波多分辨率预测分工：小波是显式时频分解+多分支独立预测+同母小波重构；TimesNet 是 FFT 选周期+统一 2D backbone+幅值加权融合，无重构步骤。
- 与 §r906C N-BEATS/N-HiTS 分工：那些是 MLP 双残差 + 多速率采样插值；TimesNet 引入 2D 视觉骨干。
- 与通用时序模型区别：TimesNet 是 **task-general backbone**（五任务通用），不是只做预测。
- 全库判重：`pdi references/r902C:27` 的 TimesNet 仅作参数对比基线词面（36.78M），无专节；SKILL 正文 / module-memory 全库 0 专节。豆包自留地 0 落地；四态 = 增（加厚现有 meta/pdi-forecasting），0 新建。

## 七、来源著录

- arXiv:2210.02186v3《TimesNet: Temporal 2D-Variation Modeling for General Time Series Analysis》HTML 全文（Wu/Hu/Liu/Zhou/Wang/Long，清华 BNRist；摘要/观察/公式/行列语义/TimesBlock/Softmax 聚合/五任务 SOTA/边界逐字），WebFetch200。
- 清华官方 PDF ise.thss.tsinghua.edu.cn/~mlong/doc/TimesNet-iclr23.pdf（Table 8 消融/Table 9 架构消融：Transform raw data 85.49→84.85；共享 vs 独立 inception 口径）。
- alphaXiv《TimesNet: 时序二维变化建模用于通用时间序列分析》中文全文（四步方法论/FFT 周期提取/2D locality）。
- 腾讯新闻《时序分析五边形战士！清华提出 TimesNet…ICLR 2023》全文（多周期性观察/周期内 vs 周期间/1D→2D 折叠示意/FFT 周期提取）。
