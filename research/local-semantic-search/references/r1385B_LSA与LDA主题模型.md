# r1385B · LSA 与 LDA 主题模型（全文）

> 学习轮 r1385B · 2026-12-16 · KI 知识模块 · ≥2 独立域一手来源交叉

## 一、LSA 潜在语义分析（Deerwester et al. 1990）
- 文献：Deerwester, Dumais, Furnas, Landauer, Harshman, "Indexing by Latent Semantic Analysis", JASIS 41(6):391-407, 1990。全文 http://lsa.colorado.edu/papers/JASIS.lsi.90.pdf
- 方法：对 term×document 矩阵做 SVD，分解成约 100 个正交因子，用线性组合近似原矩阵；文档表示为约 100 维因子权重向量，查询表示为词加权组合的伪文档向量，按余弦超过阈值返回文档。
- ★"semantic structure" 原文限定：仅指词在文档中出现方式的相关结构（correlation structure），非真正语义本体。
- ★LSA ≠ SVD：SVD 只是 LSA 求潜在空间的计算手段；LSA 还含 tf-idf 加权、伪文档检索、维度约 100 的选择整套流程。
- 局限：SVD 隐含高斯误差假设，与词频非负计数不匹配；因子可正可负、无概率解释；一词多义处理不了（一个词在空间只有一个点）；K 难选、新文档要 folding-in。

## 二、LDA 潜在狄利克雷分配（Blei, Ng, Jordan 2003, JMLR 3:993-1022）
- 原文 https://jmlr.org/papers/volume3/blei03a/blei03a.pdf
- ★三层层次贝叶斯生成模型：α、β 是语料层参数，θ_d 是文档层变量（每篇一个），z_dn、w_dn 是词层变量（每词一个）。
- 生成过程：N~Poisson(ξ)；θ~Dir(α)；每个词 w_n：先取主题 z_n~Multinomial(θ)，再 p(w_n|z_n,β) 取词。
- ★vs 两层聚类模型：一篇文档只能属一个主题 → LDA 在文档内重复抽样主题，文档可关联多主题。
- 词袋假设 = 词序可忽略 = 文档内词可交换性（exchangeability）+ 文档间可交换；de Finetti 表示定理承载"可交换→混合模型"；可交换 ≠ iid（是潜在参数条件下 iid）。
- 推断：原文用变分方法 + EM 做近似推断与经验贝叶斯估计。
- ★前身 pLSI（Hofmann 1999）两问题：参数量随语料线性增长致过拟合；无法给训练集外文档分配概率。LDA 加 θ~Dir(α) 解决。
- ★Gibbs 采样不是 Blei 2003 原文方法，是 Griffiths & Steyvers 2004 PNAS《Finding scientific topics》的 MCMC 替代路线（α=50/T、β=0.1 经典设置，调和均值估计主题数）。

## 三、LSA vs LDA 对照（KI 可直接落地）
| 维度 | LSA(1990) | LDA(2003) |
|---|---|---|
| 数学对象 | term-doc 矩阵 SVD 降维(~100正交因子) | 三层贝叶斯生成模型 文档→主题→词 |
| 潜在维度性质 | 实值正交向量，可正可负，无概率含义 | 主题=词表概率分布φ_k≥0，文档=主题混合θ_d≥0和为1 |
| 优化目标 | L2/Frobenius 重建误差(隐含高斯假设) | 似然/后验贝叶斯推断，Dirichlet 先验 |
| 泛化 | 无先验，新文档 folding-in | 共轭先验，可对新文档推断主题 |
| 推断 | 一次 SVD，K 手设 | 变分EM(原文)/Gibbs采样(GS2004) |
| 一词多义 | 处理不了(一个词一个点) | 天然支持(词可分配到多主题) |
| 可解释性 | 因子方向无数值解释 | 每主题出 top 词表可标注，但 K 仍需预设 |

## 四、与关键词抽取的关系（KI 落地核心）
- LSA 非原生关键词抽取：产出词在 k 维空间坐标用于语义相似度/检索排序；因子有正负，分数不可解释为概率，做关键词权重意义有限。
- LDA 三种关键词算法：①P(w|主题) 排序取每主题 top-N；②P(主题|文档) 加权取占优主题代表词；③主题相似度排序（显著性=θ_d权重×φ_k权重两层乘积）。
- ★局限（选型必写）：主题模型关键词偏宽泛、话题化，不精确反映单篇文档；LDA 时间复杂度高需足量语料；短文本数据稀疏需先聚合。
- ★选型：主题模型负责文档聚类/主题标签/相似检索；关键词抽取用 LDA 主题词 + 统计抽取(TF-IDF/TextRank)混合，不单用 LDA。Dredze et al. IUI'08《Generating Summary Keywords for Emails Using Topics》对照 LSA/LDA：LSA 概念是实值向量、LDA 是词上分布，LDA 在多任务优于 LSA。
- 落库：文档存 θ_d 稀疏主题分布 + 主题 top 词；KI 索引存 θ 向量做主题级召回，词级召回留 BM25/嵌入兜底；★不要把 LSA 因子向量当主题比例（负值实数≠概率）。

## 五、来源（均 2026-12-16 检索）
- Blei/Ng/Jordan 2003 JMLR 原文 PDF jmlr.org/papers/volume3/blei03a/blei03a.pdf
- Deerwester et al. 1990 JASIS 全文 CORE core.ac.uk/display/24299255 + gabormelli GM-RKB 摘要逐字
- Blei & Lafferty 2009《Topic Models》综述 cs.columbia.edu/~blei/papers/BleiLafferty2009.pdf（LSI→pLSI→LDA 谱系）
- Griffiths & Steyvers 2004 PNAS pnas.org/doi/10.1073/pnas.0307752101（Gibbs/MCMC 出处纠正）
- Dredze et al. IUI'08 cs.jhu.edu/~mdredze/publications/dredze_summarization_iui08.pdf
- 腾讯云《LDA关键词提取》qcloud.com/developer/article/1007478 + cloud.tencent.com.cn/article/1080846
- 郭震AI《LSA在NLP话题模型中的应用》zglg.work/nlp-topic-modeling/6（LSA/NMF/pLSA/LDA 四法对照）
