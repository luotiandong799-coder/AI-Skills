# r1408B · word2vec 词嵌入（Skip-gram / CBOW / 负采样 / GloVe 对照）

> KI 模块 · 2026-12-17 实拉 · 全文参考 · 主技能 `research/local-semantic-search` SKILL.md §r1408B

## 独点1 · Skip-gram 与 CBOW 是方向相反的两个目标，不是同一模型档位

Mikolov et al. 2013《Efficient Estimation of Word Representations in Vector Space》提出 word2vec 两种浅层结构（无隐藏层激活，输入层/映射层/输出层三层）：

- **CBOW**：上下文词向量求和/平均 → 预测中心词；训练快，syntactic/semantic 都好。
- **Skip-gram**：中心词 → 预测窗口内各上下文词；慢于 CBOW，但**稀有词/语义类比更强**（"Skip-gram 在 semantic 上优于 CBOW"）。

两者都把词映射为 R^d（d≪|V|）稠密向量，语义/语法相近的词在空间内接近，是自监督（标签来自天然上下文窗口）。对比 one-hot：one-hot 维度=V 且任意两词点积为 0，无法刻画相似度。

**判据**：说"word2vec 就是 CBOW"或把 Skip-gram/CBOW 当超参档位都错——方向相反、适用面不同。

## 独点2 · 负采样 / 层次 softmax 是把 |V| 分类降成常数或对数的两个不同近似

原始 softmax 要在全词表求和归一化，代价随 |V| 线性增长。两条独立加速路径：

- **负采样（Negative Sampling）**：按一定概率采样 K 个负词，把 |V| 分类变 K 分类（K=5–20 在精度/效率间平衡），二元交叉熵。
- **层次 softmax（Hierarchical Softmax）**：按词频建 Huffman 树，高频词在浅层、低频在深层，路径概率相乘。

复杂度对比（论文 O=E·T·Q，关键在 Q）：Q_NNLM=ND+ND·H+H·V；Q_CBOW=ND+D·log₂V；Q_Skipgram=C(D+D·log₂V)。设计哲学=**用数据规模补模型容量**——2013 硬件/语料下，更便宜的目标+更多 token+更大词表胜过训练数周的漂亮 NNLM。

**判据**：报 word2vec"快"须挂加速路径（NEG/HS）与目标函数口径，不把负采样与层次 softmax 混为一次选择；"负采样"在库内另有 6 处命中均为分词器/其他语境，非词嵌入负采样，不构成占用。

## 独点3 · GloVe 用全局共现补 word2vec 局部窗口，二者都是静态向量

GloVe(Pennington 2014)针对 word2vec 交叉熵两病（全词表 softmax 贵、稀有共现被过度加权）做三项修改：①直接对共现计数 x_ij 取对数避免显式 softmax；②加中心词偏置 b_i 与上下文偏置 c_j；③权重函数 h(x_ij) 抑制稀有共现——加权平方损失 J=Σ f(x_ij)(w_iᵀw̃_j+b_i+b̃_j−log x_ij)²，可只在非零 x_ij 上采样。距离权重 1/d：远距共现计数权重更小。词类比测试较 word2vec 提升约 12%。

**与 LSA/LDA 分工**（本库 r1385B 已学）：LSA 是 count-based SVD 分解且对所有词统计权重一致、SVD 计算贵；word2vec 是 predict-based 局部窗口；GloVe 取二者之长（全局统计共现矩阵 + 局部窗口思想）。FastText(2016)再把词拆字符 n-gram，解决 OOV/拼写错误，词向量=子词向量求和。

**边界**：三者皆为**静态词向量，一词多义无解**（一词一向量），无法按上下文动态调整语义——这是 BERT/ELMo 等上下文嵌入的切入点。中文场景还需先分词（分错词共现边失真，同 KI TextRank r1383 边界）。

判重：word2vec / Skip-gram / GloVe / negative sampling 在 SKILL 正文、module-memory、co-learn **全库 0 命中**（"负采样"6 命中为分词器语境）；四态 = 增（加厚 local-semantic-search，不新建）。KI 模块真空。

## 来源（≥4 独立域，2026-12-17 检索）

1. OpenDeepWiki/D2L《词嵌入：word2vec 与 GloVe》—— Skip-gram/CBOW 定义、GloVe 三修改、统一视图（每词两组向量 v_i/u_i）。https://opendeep.wiki/d2l-ai/d2l-en/14-nlp/word-embedding
2. 百度智能云《自然语言理解中词向量技术的演进与突破》—— CBOW/Skip-gram 架构、负采样/层次 softmax、参数调优（维度 100–300/窗口/负样本 5–20）、GloVe 公式。https://cloud.baidu.com/article/6239478
3. 广东工业大学《第21讲 NLP 预训练2》对照表 —— Word2Vec/GloVe/FastText 年份/自监督任务/损失函数/优缺点。https://courses.gdut.edu.cn/course/section.php?id=28113
4. 腾讯云开发者《Word2Vec 作者 Tomas Mikolov 三篇代表作解析》—— CBOW/Skip-gram 三层结构、hierarchical softmax Huffman 树、与 LSI/LDA 对比。https://cloud.tencent.com.cn/developer/article/1436241
5. awesome.papernotes.org —— Q_NNLM/Q_CBOW/Q_SG 复杂度公式与"用数据规模补模型容量"设计动机。https://awesome.papernotes.org/era2_deep_renaissance/2013_word2vec
6. X-MOL《从 Word2Vec 到 BERT》—— 层次 softmax/负采样目标函数、LSA 对比、GloVe 距离权重 1/d。https://m.x-mol.com/news/119075
