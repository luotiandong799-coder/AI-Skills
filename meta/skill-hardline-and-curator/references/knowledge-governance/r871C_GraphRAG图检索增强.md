# r871C KI · GraphRAG图检索增强

> 学习轮 r871C（遍3）· 2026-12-01 · 一手实拉存档

## r871C · GraphRAG：向量 RAG 答不了的"全局意义"，靠实体图+社区摘要 map-reduce

**独点1** 问题：向量 RAG 只返回与 query 语义相近的若干块, 无法对"整个语料讲了什么主题"这类 global sensemaking 提问。GraphRAG(Microsoft Research, arXiv:2404.16130, 2024)先用 LLM 从文本抽实体与关系建知识图谱, 再用 Leiden/Louvain 层次社区检测分组, 每个社区由 LLM 自下而上生成摘要(高层递归纳入低层), 最后对社区摘要 map-reduce 答全局问题——map 步各摘要独立并行出部分答案, reduce 步合成最终答案。

**独点2** 图式要素(Document/Chunk/Entity/Community 节点 + PART_OF/HAS_ENTITY/RELATES_TO/IN_COMMUNITY/PARENT_COMMUNITY 边)。两种检索：Global Community Summary Retriever 默认不做向量检索、直接取某层全部社区摘要分批喂 LLM(适合"总结整个数据集")；Local Retriever 先对实体 embedding 向量搜、再沿图遍历到相关实体/块/社区。DRIFT=社区搜索→生成后续局部问题→重排合并。用 GPT-4 评测时 GraphRAG 在全局 sensemaking 上显著强于 vector RAG(自建 LLM-as-judge 无 ground truth)。

**独点3** 代价与边界：预处理链条长(实体关系抽取→社区检测→社区摘要), LLM 摘要成本须权衡哪些步骤交给 LLM；固定版本知识库才划算, 高频变动语料的图重建昂贵。与 §r845A RRF(两路检索融合)、§r858B cross-encoder(合流后精排)分工：那两条优化"找得准", GraphRAG 解决"跨全库综合"这一向量 RAG 做不到的问题。与混合检索正交, 可叠加。豆包自留地 WB 0 落地。

**来源与判非**：arXiv:2404.16130 GraphRAG 原论文 PDF(From Local to Global/社区摘要/map-reduce/LLM-as-judge) + graphrag.com Global Community Summary Retriever(默认全取摘要/Leiden/DRIFT) + graphrag.com lexical graph(节点边类型) + graphrag.homes(五阶段流水线) + ima.qq.com GraphRAG 生态中文（WebSearch 2026-12-01 全文逐字）。
