# r872C CI · LostInTheMiddle位置偏差

> 学习轮 r872C（遍3）· 2026-12-01 · 一手实拉存档

## r872C · Lost in the Middle：窗口够长≠用得好，关键信息放两端、别埋中间

**独点1** Liu et al.《Lost in the Middle: How Language Models Use Long Contexts》(TACL 2024, arXiv:2307.03172)：控制实验(多文档 QA + key-value 检索), 只移动相关文档在上下文中的位置、其余不变, 准确率呈 U 形——开头与结尾最高、中间显著下降。GPT-3.5-Turbo 约 4K: 位置1=75.8%、位置10(中间)=53.8%、位置20=63.2%, 中间甚至低于不给文档的 closedbook 56.1%(被自己读到的干扰项带偏)。30 文档 16K 同形(73.4/50.5/63.7)。原因=primacy + recency bias, 两端 token 获得不成比例注意力。

**独点2** 与模型/长度关系：MPT-30B-Instruct、LongChat-13B-16K、GPT-3.5-Turbo、Claude 1.3 都出现；相关文档在中间时 GPT-3.5 多文档 QA 低于 closedbook；上下文越长性能越稳降, 即使"显式长上下文模型"也未必更会用上下文。U 形来自位置利用(between/within 注意力分配), 不是语料主题问题(两种任务同形)。与人类 serial position effect(首因/近因, MI §r787A)同构。

**独点3** 对策：把最重要指令与数据放 prompt 顶部或底部、删中间无关内容而非指望模型忽略、用排序去重后的分层检索而非整文件拼接(brute concatenation)、context engineering 胜过单纯扩窗。边界与时效性：原论文测的是 2023 代模型(GPT-3.5-0613/Claude1.3), 2026 预印本在部分条件下中段落差从 88 个百分点缩到 32, 也有数据集未复现——不可直接外推到当代模型；缓解分三层(chunk 处理/注意力修改/位置编码), 含 Attention Sorting、LongLLMLingua、CALIOPE 等。与 §r742B(按基准族测有效长度)、§r859B(YaRN 扩窗)分工：那两条管"窗口有多长/怎么扩", 本条管"窗口内位置怎么被利用"。豆包自留地 WB 0 落地。

**来源与判非**：arXiv:2307.03172 原论文 PDF(U 形/4K 与 16K 数字/closedbook) + ACL 2026 Findings 位置编码校准论文(LiM 定义/三层缓解/时效性) + albertml.com 文献卡 + bartlomiejkrupa.dev 笔记 + 昱拓科技中文(数字复述与 2026 反例)（WebSearch 2026-12-01 全文逐字）。
