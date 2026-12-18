# r1411A · ANN 向量索引：HNSW + PQ/IVF（KI · 2026-12-18 实拉）

## 判重
- `HNSW` 唯一命中在 SKILL r1116C：Qdrant 多租户把 `m=0`/`payload_m=16` 当租户索引配置，讲的是隔离粒度，不是分层图算法本身。
- `乘积量化`/`Product Quantization`/`PQ`/`IVF`/`倒排文件`/`ADC` 在 KI SKILL 正文与 refs 0 专节；co-learn 大量 RAG 命中均为检索管线词面（"混合检索""IVF_PQ 变体"提及），非索引结构方法论。
- 结论：净新，四态=增（加厚 local-semantic-search）。豆包自留地 0 落地。

## 来源（≥2 独立域一手，2026-12-18）
1. Milvus《HNSW Explorer: 可视化的分层可导航小世界》https://milvus.io/zh/learn-milvus/hnsw — 分层图/顶层稀疏长边高速路/底层稠密短边/L0 ef 池/M 8–64/访问 O(log N)/HNSW_SQ 与 HNSW_PQ 变体。
2. apxml《分层可导航小世界 (HNSW) 内部机制》https://apxml.com/zh/courses/advanced-vector-search-llms/chapter-1-ann-algorithms/hnsw-internals — 每层最大连接 M(5–48)/efConstruction 构建候选/efSearch 查询候选堆且必须≥k/逐层贪婪细化。
3. lakehouse-wiki《HNSW》https://wangyong9999.github.io/lakehouse-wiki/retrieval/hnsw — 点以 p≈1/e 概率分层/每层点数按 e 递减/greedy_search_layer 伪码/启发式邻居选择避免同方向聚集/双向连接/不做空间切分故高维不失效/建图 O(N log N)。
4. 软件学报《向量数据库中近似最近邻搜索关键技术综述》https://jos.org.cn/html/7516.htm — HNSW 增量插点/选点策略（候选点与已选邻居距离比较）/MRNG·τ-MG·NSG 对比/LSH (r1,r2,p1,p2)-敏感与 p-stable 高斯投影/QALSH 查询锚点分桶。
5. 华为云社区《用于最近邻搜索的乘积量化——论文阅读》https://bbs.huaweicloud.com/blogs/461017 — PQ 切 m 子空间各自码本/IVFADC 残差 r(y)=y−q_c(y)/近似 ÿ=q_c(y)+q_p(r(y))/倒排列表存 id+残差码。
6. 阿里云开发者《乘积量化论文阅读》https://developer.aliyun.com/article/1681630 — PQ 的 MSE 分解（正交子空间总失真=各子量化器失真和）/ADC 误差界 |d(x,y)−d(x,q(y))|≤d(y,q(y))/残差能量小故量化残差更准。
7. 墨天轮《向量数据库中的关键技术及代表性工作简介》https://cs.enmotech.com/db/1911595382673518592 — IVFADC 三步（聚类分桶/余量 PQ/构建倒排档）/nlist≈√N/nprobe 权衡/IVF_FLAT·SQ8·PQ 变体。
8. ICCV 2015 PQTable 论文 PDF https://openaccess.thecvf.com/content_iccv_2015/papers/Matsui_PQTable_Fast_Exact_ICCV_2015_paper.pdf — PQ 三性质（极短码/ADC/结构简单）/倒排索引两阶段粗量化+短码重排/粗量化器分区数需手工调参。

## 逐字要点
- "Each layer: each node connects to its M nearest neighbors; higher layers sparser with longer edges = highway, layer 0 dense with short edges = local roads"（Milvus）。
- "点以概率 p^(L) 出现在第 L 层，其中 p≈1/e，期望每层点数按 e 倍递减；启发式选择邻居——避免近邻全挤在一个方向；双向连接保持对称"（lakehouse-wiki）。
- "efSearch 必须至少为 k；更大的 efSearch 查看图中更多路径，召回率更高但延迟更高"（apxml）。
- "PQ 把高维向量切成多段独立低维子向量，每段一个码本 256 质心，用质心 ID 表示；256 维 float32=1024B → 8 段×1B=8B"（digocal/GitHub 论文解读，同源备份）。
- "nprobe 越大召回越高，但 nprobe==nlist 时 IVF 和暴力搜索没有区别"（Milvus IVF 微信长文，经墨天轮官方页交叉）。
