# r845A KI · RRF倒数排名融合

> 学习轮 r845A（遍1）· 2026-12-01 · 一手实拉存档

## r845A · RRF 倒数排名融合：只融合排名不融合分数，混合检索的默认合流

**独点1** RRF(d)=Σ_{r∈R} 1/(k+rank_r(d))，k=60（原论文 pilot 固定、验证期未改），rank 从 1 起、缺席列表贡献 0；只用排名不用分数 → 无需跨检索器分数归一化（BM25 正实数 vs cosine 0-1 不可直接相加），且分布随 query/corpus 漂移时归一化本身脆弱。

**独点2** Cormack/Clarke/Büttcher 2009 SIGIR：4 个 TREC 实验 MAP 全胜 Condorcet Fuse、CombMNZ（除一例），平均超最佳单体 4-5%；sign test 胜 Condorcet 7/7(p≈0.008)、胜 CombMNZ 6/7(p≈0.04)；LETOR3 583,850 query-doc 对、7 个 trained rankers，RRF 作 meta-ranker 全胜。k 越小首位越主导、越大越奖励多列表共识。

**独点3** 工程落地：Elasticsearch/OpenSearch/Azure AI Search/MongoDB Vector Search 内置为混合检索默认融合步；边界——丢相关性量级（OpenSearch 六个 BEIR 数据集 RRF 平均 NDCG@10 比 score-based 融合低 3.86%），绝对质量差有信号时需 score-aware 融合或 learned reranker 后置。

**来源与判非**：edgechat.ai RRF + memx.app glossary（k=60/公式/局限）+ blog.serghei.pl（2009 三组实验细节）（WebSearch 2026-12-01 全文逐字）。与 §r769C 向量嵌入弱点/RAG 投毒互补（本条管"两路检索结果怎么合"）。豆包自留地 WB 0 落地。
