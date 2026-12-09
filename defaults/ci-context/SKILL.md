---
name: ci-context
description: 上下文工程与预算（Context Intelligence）。当任务涉及长上下文压缩、token预算与窗口退化、提示缓存命中率、把约束放进确定性hook而非advisory context、标称窗口与有效长度区分、评估顺序误判时使用。13模块CI载体。前缀缓存块级链式哈希/三级驱逐/隔离维度。context editing(removal≠summarization·applied_edits回执+count_tokens破缓存)。注意力汇聚与流式无限上下文(softmax残余压首token·驱逐sink困惑度悬崖·4 sink+滚动窗·sink量化脆弱性)。注意力两时间窗(H2O累积淘汰+近端双保·SnapKV预填充前投票·静态剪枝随指令错位)。RoPE外推(PI线性插值/NTK改base/YaRN按波长混合加温度·保真注意力模式与entropy才是成败真因)。KV低比特量化(KIVI非对称2bit·key逐通道outlier·value逐token)。软token压缩·KV分层·FlashAttention(tiling增量softmax·重计算换HBM)·MemGPT虚拟上下文(RAM↔外存分页·70%水位·递归摘要失真)。Mamba(S6·扫描·有损压缩·SSD对偶)。长上下文退化根因(n²注意力·位置偏倚U型·有效长度<标称)·MQA/GQA共享KV头(KV∝头数·带宽瓶颈)·投机解码(draft提k候选·接受率min(1,p/q)+残差保分布·拒绝丢后缀·每目标趟承诺token才是速度量·Medusa/EAGLE去独立drafter)。PD分离prefill/decode(Prefill-Decode Disaggregation·prefill吃算力decode吃带宽·DistServe goodput·chunked prefill的O(N²) KV重载·KV按chunk流水只露最后一块·异构TP descriptors暴涨staging压回·D侧准入512预留队头阻塞·P:D配比·early vs prefill_complete·KVPoll取MIN·MLA须DP attention)。LostInTheMiddle(U形)。多agent结果合并(两两排序·GenFuser·自一致性·G-Eval·RRF·refine/compact/tree_summarize/map-reduce)。
version: 2.19.2
module: CI
modules: CI
---

# CI · 上下文工程与预算（Context Intelligence）

> 本技能是 13 模块中 **CI（上下文智能）** 的载体。完整经验日志在 D 盘：`D:\腾讯AI\WorkBuddy数据\module-memory\CI\MEMORY.md`。关联子技能（长期默认运行）：`defaults/wb-context-compressor`、`defaults/wb-max-token-saver`、`defaults/wb-ponytail`。

## 一、核心认知

- 有效上下文窗口是任务复杂度的函数，非标称容量：检索类可扛几千 token，排序 / 摘要类 400–1200 即崩；退化静默无报错（实测 ~40% fill 开始跳过旧规则）⇒ 预算须显式告警、按最重操作测窗口。
- 规则上限按条数不按行数：~200 条 ceiling（system prompt 已占 ~50），超出后遵守率约 70% 且与文件长度无关；**必须每次成立的约束放确定性 hook 而非 advisory context file**；规则增退役成对。

## 二、触发与协作

- 何时加载：长上下文任务开工前估预算；调 prompt caching 命中率异常时；要不要把某规则改成 hook 时；多 agent 并发设计缓存策略时。
- 与 EI（执行）：预算约束影响计划拆解粒度；与 OI（编排）：缓存税是 agent 调度成本项。

> 学习轮/来源条目共 47 节，原文已整段下沉 `references/knowledge-base.md`（按 `rXXXX` 或关键词检索）；正文只保留常驻操作手册。
