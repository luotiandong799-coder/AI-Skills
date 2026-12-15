# r1357C · FEDformer 频域增强分解 Transformer（PDI · 2026-12-15 实拉）

> 全文支撑 SKILL.md §r1357C。来源：arXiv:2201.12740 PDF（arxiv.org/pdf/2201.12740.pdf，摘要+引言逐字）+ 阿里云开发者社区（developer.aliyun.com/article/983234）+ 达摩院 CSDN 论文笔记（damodev.csdn.net/6aa3c7731a35784c8420d99e.html）+ 腾讯云 ICML2022 时序论文汇总（cloud.tencent.com.cn/developer/article/2145678），4 独立域逐字，均 2026-12-15。论文=FEDformer: Frequency Enhanced Decomposed Transformer for Long-term Series Forecasting，ICML 2022（PMLR 162，Baltimore），阿里达摩院，代码 github.com/MAZiqing/FEDformer。

## 一、双动机（独点1）

动机①——Transformer 的 point-wise 预测丢全局视图。论文引言逐字：比较 ETTm1 真值与 vanilla Transformer 预测，`the predicted time series shared a different distribution from that of ground truth`；原因 `Since prediction for each timestep is made individually and independently, it is likely that the model fails to maintain the global property and statistics of time series as a whole.`

动机②——计算贵。摘要逐字 `not only computationally expensive but more importantly, are unable to capture the global view of time series (e.g. overall trend)`。

FEDformer 的两支解法（摘要逐字）：`combine Transformer with the seasonal-trend decomposition method, in which the decomposition method captures the global profile of time series while Transformers capture more detailed structures`；并 `exploit the fact that most time series tend to have a sparse representation in well-known basis such as Fourier transform, and develop a frequency enhanced Transformer`。复杂度 `linear complexity to the sequence length`（对序列长度线性）。

判据：不是「又一个注意力变体」，是**季节趋势分解（捕全局轮廓）+ 频域稀疏增强（捕细节）**两件事叠加；缺任一支都不是 FEDformer。

## 二、FEB/FEA 五步 + MOE Decomp（独点2）

Frequency Enhanced Block (FEB) 与 Frequency Enhanced Attention (FEA) 同流程（达摩院 CSDN + 阿里云逐字）：**频域投影 → 采样 → 学习 → 频域补全 → 投影回时域**。核心假设：一般信号在频域稀疏——`无论多长的信号输入，模型只需要在频域保留极少的点，就可以恢复大部分的信息`；保留点越多信息损失越少。频域上的随机采样是关键动作。

MOE Decomp（混合专家分解，阿里云逐字）：把序列分解为季节项 seasonal(S) 与趋势项 trend(T)，且**反复分解**非一次。编码器每层输入经 MOE Decomp：trend 被舍弃、seasonal 交下层学习并传给解码器。解码器每层分解：seasonal 经 Frequency Enhanced Attention 对编码器/解码器 seasonal 做**频域关联学习**，trend 逐层累加最终加回 seasonal 还原序列。

傅里叶基 vs 小波基（达摩院逐字）：傅里叶基**全局**、小波基**局部**；小波版 FEDformer 在更复杂数据集上更优，但运行时间更长。作者另指出 `无法直接理论证明在频域上应用各种神经网络结构能够得到更强的表征能力`，是实证发现。

判据：频域采样是核心，不是普通 self-attention；报 FEDformer 必须点「分解 + 频域」两支及 FEB/FEA 五步。

## 三、实证与边界（独点3）

摘要逐字：6 个基准数据集，`compared with state-of-the-art methods, FEDformer can reduce prediction error by 14.8% and 22.6% for multivariate and univariate time series, respectively`（多变量降 14.8%、单变量降 22.6%）。论文口径、相对当时 SOTA。

边界（达摩院 CSDN 逐字）：内存占用和运行时间比 Informer 和 Autoformer **更多**（虽复杂度线性，常数开销不低）。作者明说频域表征更强是实证观察而非理论证明。

判据：14.8%/22.6% 必须带「6 基准、相对当时 SOTA、分别多/单变量」口径，不写成普适。

## 四、分工与来源

vs §r1277C Autoformer（也走分解，但连接是时域自相关 R(τ) + Roll 聚合、非频域采样）/§r1246C Informer（ProbSparse 点级稀疏注意力+蒸馏）/§r1242C TimeMixer（多尺度 PDM/FMM 双向混）/§r1325C Crossformer（DSW 分块 + TSA router 跨维度）/§r1351C TCN（卷积归纳偏置+显式感受野）/§r1355C DCRNN（图扩散时空）。FEDformer 独有=频域稀疏表示 + MOE 反复分解 + FEB/FEA 五步。

触发词：FEDformer、2201.12740、frequency enhanced、Fourier、wavelet、MOE Decomp、FEB、FEA、sparse representation、linear complexity、ICML2022。

来源 URL：https://arxiv.org/pdf/2201.12740.pdf ；https://developer.aliyun.com/article/983234?ex=ecs ；https://damodev.csdn.net/6aa3c7731a35784c8420d99e.html ；https://cloud.tencent.com.cn/developer/article/2145678 。均 2026-12-15 实拉逐字；PDF 直链本地回退禁用如实登记（用 WebSearch 返回 PDF 摘要/引言逐字）。
