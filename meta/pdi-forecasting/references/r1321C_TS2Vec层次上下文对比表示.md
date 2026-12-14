# r1321C · TS2Vec：Contextual Consistency + 层次对比，任意语义粒度的时序表示

来源（2026-12-14 实拉，4 独立域逐字）：
- Bohrium 论文页 `https://www.bohrium.com/paper-details/ts2vec-towards-universal-representation-of-time-series/864995008430735629-68893`（摘要逐字）
- 腾讯云开发者 `https://cloud.tencent.com.cn/developer/article/2117182`（北大+微软 AAAI 2022，样本构造/层次对比/损失函数逐字）
- CSDN devpress 深度解析 `https://devpress.csdn.net/v1/article/detail/128415415`（dilated CNN + maxpool 窗口 2 + NT-Xent 逐字）
- GitHub boly0110/ts2vec_pp（Paddle 复现，时间尺度对比损失 + 实例级对比损失 + 岭回归）

** arXiv 号纠偏：正确为 arXiv:2106.10466（腾讯云给 `https://arxiv.org/pdf/2106.10466.pdf`，CSDN 同）。早期候选记录里的 2010.12806 系误记，本轮按一手核准并作废旧号（避免重演 Decision Diffuser 的论文号误判）。**

判重：全库标题 0 专节；`r1277C` references 第 56 行明确「TS2Vec / TimesFM：全库 0 命中，但属表示学习/基础模型方向，与 Autoformer 的分解+自相关异轴，本批不选」——本轮兑现。与 Informer(r1246C)/Autoformer(r1277C)/TiDE(r1281C) 分工=那些是预测 backbone，本条是**自监督表示学习框架**，输出可作任意下游任务输入。

## 独点 1 · 正样本对=Contextual Consistency，不是 subseries/temporal/transformation
腾讯云逐字：以往三类正样本构造 `Subseries consistency`（序列与子序列）/ `Temporal consistency`（相邻片段）/ `Transformation consistency`（缩放打乱），在 level shifts、anomalies 下「显然不具有正样本对具有相似性的性质」。
TS2Vec 核心逐字：`两个不同增强视图的时间序列，在相同时间步的表示距离更接近`。两法：① **Timestamp Masking**——FC 把每时间步映射成向量后随机 mask 部分时间步，再用 CNN 抽表示；② **Random Cropping**——取有公共部分的两个子序列互为正样本。
→ 判据：**正样本对齐的是「同一时间戳」，不是「长得像的两段」**；这是它能在突变/异常下仍有效的根因。

## 独点 2 · 层次对比=逐点表示 + maxpool 逐级变粗 + 每层双 loss
CSDN 逐字：编码器用空洞卷积网络（Dilated CNN），输出等长特征序列 Z；按 2 的幂划分（每 2 点、每 4 点…），组内取 max 形成长度减半的新序列，重复到长度 1；每层算 NT-Xent。
腾讯云逐字：循环用 maxpool 在时间维聚合（窗口 2），每次聚合后算对应时间步聚合向量距离，粒度不断变粗最终到 instance-level。
两类 loss：① **Temporal Contrastive Loss**——同时间步近、异时间步远；② **Instance-wise Contrastive Loss**——batch 内随机负采样，正样本对近、负样本对远。最终 loss 每层融合后都算。
→ 判据：**不是只出整序列一个 embedding**；逐点 / 子窗口 / 实例三粒度由同一编码器给出，任意子序列表示 = 对应时间戳表示做简单聚合（Bohrium 摘要逐字）。

## 独点 3 · 下游三用法与实证边界
腾讯云逐字：分类=maxpool 取 instance 表示 + SVM；预测=末时间步表示 + FC 映射未来；异常检测=对末点 mask 前后表示算距离、超阈值判异常。
Bohrium 摘要逐字：`TS2Vec在125个UCR数据集和29个UEA数据集上实现了比现有无监督时间序列表示sota的显著改进`；预测对比了 Informer、N-BEATS、TCN 等。
边界：表示质量强依赖增强视图与正样本假设；无强时序结构时层次聚合退化为普通对比学习；本条是表示层，不替代预测 backbone 的不确定性校准。
→ 判据：**用 TS2Vec 先问下游是要实例级还是逐点级表示**；异常检测用法是「mask 前后距离」而非重建误差，与预测任务不同源。

触发词：TS2Vec、Contextual Consistency、Timestamp Masking、Random Cropping、层次对比学习、dilated CNN、Temporal Contrastive Loss、Instance-wise Contrastive Loss、通用时序表示。
