# r1385A · BigBird 与 Longformer 稀疏注意力模式（全文）

> 学习轮 r1385A · 2026-12-16 · CI 上下文模块 · ≥2 独立域一手来源交叉

## 一、问题：全注意力的二次依赖
BERT 类全自注意力对序列长度呈 O(n²) 依赖，512 token 翻倍到 1024 计算量×4、内存撑爆；长文档（整篇论文/书）无法处理。稀疏注意力把每 token 的注意力连接压成子集，将 O(n²) 降到线性或近线性。

## 二、Longformer（Beltagy et al., arXiv:2004.05150, 2020）
- 注意力模式 = 滑动窗口(sliding window) + 膨胀滑窗(dilated) + 任务特定全局(global)。
- 滑动窗口：每 token 只关注左右各 w/2 邻居，带状，复杂度 O(n·w)，w 固定时对 n 线性。实现窗口 w=512（与 BERT input 同量级，不是更轻量）。
- 膨胀滑窗：借鉴空洞卷积，相邻被 attend token 间留 d 间隙，层数 l 时视场指数增长，不增加计算负荷拓宽感受野。
- 全局注意力：分类任务在 [CLS] 加 global（看全部/被全部看），QA 任务的 question token 全加 global。远距传递有"枢纽"。
- 三种模式可逐层配置不同窗口大小。

## 三、BigBird（Zaheer et al., arXiv:2007.14062, 2020）
- 注意力 = 滑动窗口(w) + 全局 token(g) + 随机注意力(r) 三者融合。
- 随机连接：每 token 随机关注若干远距位置，使信息传递图更"连通"，理论更快扩散到全序列。
- 复杂度 O(n)（有全局 token 使长程从 O(N√N) 降到 O(N)）；序列可比 BERT 长 8×（512→4096）。
- ★理论保证：稀疏模式保持标准注意力的通用近似能力与图灵完备性——理论上标准注意力能算的 BigBird 都能算。
- ITC（internal transformer construction）：全局内存扩展为序列内 token，非简单参数化内存。
- 实验：Global+R+W 融合在 MLM 超 BERT-base，SQuAD/MNLI 接近；QA（HotpotQA/NaturalQA/TriviaQA/WikiHop）超 RoBERTa 与 Longformer；长文档摘要（Arxiv/PubMed/BigPatent）提升。
- 局限：与 ETC 一样不能用于自回归解码（因果掩码受限）。

## 四、分工与判据
- 与 FlashAttention（CI 已学）分工：FlashAttention 是 IO-aware 精确注意力的分块实现（省显存/省 IO 不掉点）；稀疏注意力是选择性减少连接数量。一个改计算实现方式，一个改连接结构。
- 与 NSA（r1382A，CI 已学）分工：NSA 是原生可训练的分层稀疏（压缩+选择+滑窗三分支门控，动态学习稀疏模式）；BigBird/Longformer 是固定/规则稀疏模式（结构预设，不随数据学）。静态 vs 动态两条路线。
- 与 Ring Attention（r1381G）分工：Ring Attention 沿设备维拆序列做跨设备并行扩上下文（不近似注意力）；本条是序列内连接稀疏化。正交维度。
- 判据：报"支持长上下文"须带①稀疏模式（滑窗/随机/全局怎么配）②复杂度降到多少③是否保理论表达力④是否可自回归解码。四者缺一不可比。

## 五、来源（均 2026-12-16 检索，逐字命中）
- 澎湃新闻《最新Transformer模型大盘点》m.thepaper.cn/baijiahao_9274305（Longformer/BigBird/ETC/Routing 模式盘点）
- 腾讯新闻《谷歌新模型"大鸟"突破BERT限制》news.qq.com/rain/a/20200809A09W3T00（图a随机r=2/图b局部w=3/图c全局g=2/图d融合；O(N√N)→O(N)；8×长）
- 网易《BigBird会是NLP另一个重要里程碑吗》163.com/dy/article/FNPTUFN70511D3QS.html（图灵完备；4096→16K+；O(n²)→O(n)）
- 网易《Longformer:超越RoBERTa》163.com/dy/article/FIE8NL5E0511DPVD.html（三种attention pattern/窗口512/膨胀视场/CLS全局）
- 百度百科《稀疏注意力机制》baike.baidu.com/item/稀疏注意力机制/67675306（发展历程/固定vs动态/DSA）
- ima.qq.com 两份学习资料（滑动窗口+全局+膨胀；随机注意力理论意义）
