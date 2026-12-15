# r1325C · Crossformer 全文（PDI · 2026-12-14 实拉）

> 主题：Crossformer（ICLR 2023 Oral，显式跨维度依赖的多变量时序预测 Transformer）
> 轮次：r1325C｜模块：PDI｜落点：`meta/pdi-forecasting/SKILL.md` §r1325C → 1.60.0
> 一手来源：OpenReview 官方 PDF（openreview.net/pdf/1d793d6ba7c00ecfe98128614d58e2493255bd89.pdf）摘要+引言逐字 + 腾讯云开发者《时序必读论文10｜ICLR23 Crossformer》DSW/TSA/HED 全文逐字 + 贵州大学 ACMIS 学术报告页（ICLR2023, 上海交大/上海 AI Lab, Yunhao Zhang & Junchi Yan）+ GitCode 开源实现页 + Google Scholar 引用页。多独立域逐字，均 2026-12-14。PDF 直链本地回退禁用如实登记（用 WebSearch 返回 OpenReview PDF 正文逐字）。

## 一、原论文摘要逐字

「Recently many deep models have been proposed for multivariate time series (MTS) forecasting. In particular, Transformer-based models have shown great potential because they can capture long-term dependency. However, existing Transformer-based models mainly focus on modeling the temporal dependency (cross-time dependency) yet often omit the dependency among different variables (cross-dimension dependency), which is critical for MTS forecasting. To fill the gap, we propose Crossformer, a Transformer-based model utilizing cross-dimension dependency for MTS forecasting. In Crossformer, the input MTS is embedded into a 2D vector array through the Dimension-Segment-Wise (DSW) embedding to preserve time and dimension information. Then the Two-Stage Attention (TSA) layer is proposed to efficiently capture the cross-time and cross-dimension dependency. Utilizing DSW embedding and TSA layer, Crossformer establishes a Hierarchical Encoder-Decoder (HED) to use the information at different scales for the final forecasting. Extensive experimental results on six real-world datasets show the effectiveness of Crossformer against previous state-of-the-arts.」

引言逐字：「for a specific dimension, information from associated series in other dimensions may improve prediction. However, recent Transformer-based models only implicitly utilize this dependency by embedding.」

## 二、DSW（Dimension-Segment-Wise）嵌入

腾讯云逐字：图 1(a) 显示原始 Transformer 注意力分数「注意力值有一种分段的趋势，即相邻的数据点具有相似的注意力权重」。因此作者认为嵌入向量应表示单个维度的一系列 segment（图 1c），而非单个时间步所有维度的值（图 1b）。

DSW 做法：每个维度中的点被分成长度为 L_seg 的段，每段嵌入成特征向量；输出是 2D 向量数组，两轴分别对应时间与维度。是一种类似 patch 的分段策略，增强局部性并降低计算复杂度。为 patch 提供了依据。

判据：变量间相关性显式建模，而非靠 embedding 隐式带出。

## 三、TSA 两阶段注意力（核心）

**跨时间阶段（Cross-Time Stage）**：对每个维度应用多头自注意力（MSA），所有维度共用同一 MSA 层；`Z_i,:` 表时间步 i 所有维度向量、`Z_:,d` 表维度 d 所有时间步向量；经过 MSA + 两层 MLP 得 `Z^time`。复杂度 O(DL²)。捕捉同一维度内时间段之间的依赖。

**跨维度阶段（Cross-dimension Stage）**：不直接对 D 个维度做 MSA（那会 O(D²)，D 大时开销过大），而是路由器机制——腾讯云逐字「作者为每个时间步长 i，设置了一个固定的（远小于 D）的可学习向量作为路由器 R」。两步：
1. 路由 R 作 Q，所有维度向量作 K/V，注意力从所有维度收集信息；
2. 维度向量作 Q、聚合信息作 K/V 分发，构建 D 个维度间的全面连接关系。

判据：router 是把 O(D²) 降下来的核心，不是普通 attention；报 Crossformer 必须说清两阶段顺序（先跨时间后跨维度）与 router 降复杂度。

## 四、HED（Hierarchical Encoder-Decoder）

腾讯云逐字：带 3 层编码器的层次编解码器；编码器用 TSA 层 + 部分合并捕捉不同尺度依赖，上层向量涵盖更长范围、形成更粗尺度；解码器在每个尺度上做预测并相加得最终预测。即尺度间求和融合，用不同尺度信息。

## 五、实证与边界

原论文：六真实数据集 58 案例中 36 个第一、51 个第二（腾讯云逐字引用原论文口径）。ICLR2023 Oral，开源 github.com/Thinklab-SJTU/Crossformer。

判据：尺度是分层融合不是单一尺度。与 §r1242C TimeMixer（分解后季节 bottom-up/趋势 top-down 双向混）、§r1277C Autoformer（自相关序列分解）、§r1219L iTransformer（变量成 token）、§r904C PatchTST（通道独立）分工——那些或走分解、或换 token 轴、或彻底通道独立，Crossformer 走 DSW 分块 + 跨维度 router + HED 分层。

## 六、判非

全库 SKILL.md / module-memory 对 `Crossformer`/`跨维度依赖`/`DSW`/`Two-Stage Attention` 落地前 0 专节（Crossformer 仅在 TimesNet r1221C/PatchTST r904C/多尺度综述中作对比词面提及，无机制专节）。豆包自留地 WB 0 落地。按 rules/07「增＝加厚现有」0 新建。

## 附：SKILL 正文下沉要点（r1351C 腾位，零丢失）
- **★根因=既有 Transformer 只看跨时间、漏掉跨维度依赖**：原论文摘要逐字「existing Transformer-based models mainly focus on modeling the temporal dependency (cross-time dependency) yet often omit the dependency among different variables (cross-dimension dependency), which is critical for MTS forecasting」。做法=DSW（Dimension-Segment-Wise）把每个维度的邻近点切成 segment 嵌入成 2D 向量数组（两轴分别是时间与维度），而非把同一时间步所有维度点嵌成一个向量。→ 判据：**变量间相关性是显式建模而非靠 embedding 隐式带出**；与 §r1219L iTransformer（变量成 token）/§r904C PatchTST（通道独立）分工=那些或换 token 轴或彻底通道独立，Crossformer 明确利用跨维度交互。
- **★TSA 两阶段+router 是关键**：跨时间阶段对所有维度共用 MSA，复杂度 O(DL²)；跨维度阶段不直接对 D 个维度做 MSA（那是 O(D²)，D 大时爆炸），而是**为每个时间步设一个固定且远小于 D 的可学习 router 向量作 Q** 从所有维度（作 K/V）收集信息，再以维度向量作 Q、聚合信息作 K/V 分发，构建 D 维全连接。→ 判据：**router 是把 O(D²) 降下来的核心**，不是普通 attention；报 Crossformer 必须说清两阶段顺序（先跨时间后跨维度）与 router 降复杂度。
- **★HED 分层+实证边界**：分层编码器解码器（3 层 encoder，上层向量覆盖更长时-range 形成更粗尺度），decoder 在每个尺度各出一预测再相加做最终预测（尺度间求和融合）；六真实数据集 58 案例中 36 个第一、51 个第二（原论文口径）。→ 判据：**尺度是分层融合不是单一尺度**；与 §r1242C TimeMixer（分解后季节 bottom-up/趋势 top-down 双向混）/§r1277C Autoformer（自相关序列分解）分工=那些走分解，Crossformer 走 DSW 分块+跨维度 router+HED 分层。PDF 直链本地回退禁用如实登记（用 WebSearch 返回 OpenReview PDF 正文逐字）。
- **提升层**：工作流（多变量预测是否需显式跨维度依赖）/ 可复用 Skill（MTS 模型选型：通道独立 vs 跨维度交互判据）。触发词：Crossformer、DSW、Dimension-Segment-Wise、TSA、Two-Stage Attention、router、HED、跨维度依赖、ICLR2023。来源=OpenReview 官方 PDF+腾讯云开发者 DSW/TSA/HED 全文+贵州大学学术报告+GitCode，4 独立域均 2026-12-14。
