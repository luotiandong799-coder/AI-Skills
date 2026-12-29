---
name: ci-context
description: 管理长上下文工程、token 预算、有效长度衰减、提示缓存命中与确定性 hook 约束。适用：长上下文方案设计、窗口退化诊断、缓存优化或评估顺序误判（本技能给长上下文工程的预算/衰减/缓存理论，执行侧一律转 wb-context-compressor 管输入 / wb-max-token-saver 管输出 / session-context-audit 管会话体检）。不适用：单次输出压废话（转 wb-max-token-saver）或 DSH 会话日志成本体检（转 session-context-audit）。
version: 2.32.1
module: CI
modules: CI
---
# CI · 上下文工程与预算（Context Intelligence）

> 本技能是 13 模块中 **CI（上下文智能）** 的载体。完整经验日志在 D 盘：`ph_c22j2a1xx8uz\ph_t40cpsp6sm7a\module-memory\CI\MEMORY.md`。关联子技能（长期默认运行）：`defaults/wb-context-compressor`、`defaults/wb-max-token-saver`、`defaults/wb-ponytail`。
## 一、核心认知
- 有效上下文窗口是任务复杂度的函数，非标称容量：检索类可扛几千 token，排序 / 摘要类 400–1200 即崩；退化静默无报错（实测 ~40% fill 开始跳过旧规则）⇒ 预算须显式告警、按最重操作测窗口。
- 规则上限按条数不按行数：~200 条 ceiling（system prompt 已占 ~50），超出后遵守率约 70% 且与文件长度无关；**必须每次成立的约束放确定性 hook 而非 advisory context file**；规则增退役成对。

## 二、触发与协作
- 何时加载：长上下文任务开工前估预算；调 prompt caching 命中率异常时；要不要把某规则改成 hook 时；多 agent 并发设计缓存策略时。
- 与 EI（执行）：预算约束影响计划拆解粒度；与 OI（编排）：缓存税是 agent 调度成本项。

## r1219G · 上下文蒸馏：把长上下文压进参数，但要管住「压进去以后怎么选、怎么停」（CI · 2026-12-10 实拉，≥2 独立域一手交叉，3 独点；全文见 `references/r1219G_上下文蒸馏.md`）
- **★目标函数与谱系**：arXiv:2605.28889 逐字，context distillation 最小化 `D_KL(π_θ(·|q,c) ‖ π_{θ+Δθ}(·|q))`，把上下文内化进参数；Snell 2022 首提，后续 prompt baking、Charakorn 超网络、OPCD/OPSDL on-policy 蒸馏。→ 判据：蒸馏是「把 c 的效果搬进权重」，与上下文分页（MemGPT）、draft 投机解码、KV 淘汰是不同位——别混称。
- **★累积蒸馏的遗忘与误激活坑**：逐字「newly distilled contexts can overwrite earlier ones ... leading to severe forgetting」「lacks an explicit mechanism to select among memories or to deactivate them when a query does not require contextual knowledge」。改进=每段上下文蒸成独立 LoRA adapter 组成 memory bank + 两阶段检索 + Self-Gating 决定是否激活 + cache-sharing 摊薄编码。→ 判据：多段知识入参不能只往一个状态里叠；要有「取哪段/是否取」的显式门，否则无关查询也会被旧上下文带偏。
- **★KV 压缩是另一路 + OPSDL 自教师**：KV-cache 压缩（Cartridges/C3/Latent Context Compilation）走 15–30× 压成短 latent token；OPSDL 反过来——用同一模型读「证据摘要短上下文」当教师，point-wise reverse KL 在 token 级监督读长上下文的学生，128K 处较基座 +48.70/+34.25/+30.29（7B/14B/32B），不需外部标注，但实验只在单一 Qwen2.5 家族。→ 报四件：目标是压进参数还是压 KV、单段还是多段、有无选择/停用门、教师信号来自短上下文还是外部标注。
- 来源：arXiv:2605.28889《Context Distillation as Latent Memory Management》PDF 全文（公式1-3/累积遗忘/LoRA bank/Self-Gating/cache-sharing）；arXiv:2604.17535《OPSDL》PDF 全文（RULER/LongBench V2 128K 提升/Qwen2.5 7-32B）；GitHub llm-self-improvement-papers 镜像 OPSDL 方法段（reverse KL/短_context 教师）；memorypapers.org《KV-Distill》（25% KV retention 86.6%/混合 KL）。PDF 直链本地回退禁用如实登记。均 2026-12-10。

> 学习轮/来源条目共 47 节，原文已整段下沉 `references/knowledge-base.md`（按 `rXXXX` 或关键词检索）；正文只保留常驻操作手册。

## r1348B-1 · 提示分三个分区的唯一理由是"最长前缀复用"：与目录绑定的块必须压到分区末尾（来源：GitHub `NousResearch/hermes-agent`·`apps/docs/content/en/developer-guide/prompt-assembly.md`，SHA `f51608d4bbb2a8a1c4693788bc52cc84df879c76`，2026-12-15 r1348B 经 GitHub MCP 实拉全文；逐串命中 `The cached system prompt is assembled as three ordered tiers` / `stable` / `context` / `volatile` / `Inside the context tier the shared project files come before anything naming the current worktree` / `Sessions of one project running in different git worktrees then share a prompt prefix covering the whole context block, instead of stopping at the first cwd-dependent line` / `the runtime environment block always ends the volatile tier`；全库 `volatile` 10 处均为日志/状态形容词，`worktree 相关` 0）
- **★三层有明确职责**：stable（身份、工具/模型指导、编码作业简令）→ context（调用方 system message、项目指令文件、git 工作副本快照、操作者指令与平台提示）→ volatile（技能索引、记忆快照、用户档案快照、外部记忆块、时间/会话/模型行、运行环境）。
- **★共享块必须排在"指名当前目录"的行之前**：否则同一项目的两个工作副本从第一行路径起就分叉，缓存只能复用那一小截；**工作副本快照是全篇唯一真与目录绑定的块**，压到最后。
- **★两个收尾规则**：无工作副本快照时会话把尾部指导留在 stable；运行环境块**永远收尾** volatile。
- **★改排序=破坏缓存**：只要有一行提前暴露路径/主机，缓存就停在那一行——排序不是审美问题。
- **判据**：多副本/多分支并行的场景下"缓存命中率莫名低" ⇒ 先看提示里第一处随目录变化的行在第几段。**提升层**：工具（缓存前缀）/工作流（提示分区排序）。触发词：three ordered tiers、stable/context/volatile、worktree-dependent line、shared prefix、runtime block ends volatile。

## r1349A-5 · 逐轮增量压缩用「频率旋钮」付缓存账：默认关、按轮计费、按前缀折扣自己量（来源：同上 `micro-compaction.md` 实拉；逐串命中 `off by default` / `compression.micro_compact: true` / `rewrites already-sent history, which breaks the provider prompt-cache prefix every turn` / `micro_compact_every_n_turns` / `Values below 1 are clamped to 1 rather than silently disabling the feature` / `The counter advances per turn, not per committed pass` / `one big episodic break instead of a tiny break every tool iteration` / `there is no equivalent reclaim-size gate` / `that cost is real, it is not universally worth paying`）
- **★每趟改写已发送历史 = 从改写点起前缀缓存作废**：开启后是**每轮破一次缓存**，而批量压缩是**每次压缩才破一次**。这与"每 5–10 轮批量更新一次摘要"的老经验正好相反，两者不是替代关系而是**账单分布不同**。
- **★它没有"回收量门槛"，只有"频率旋钮"**：`micro_compact_every_n_turns`（1=每轮；5=五轮一破、回收率也降到五分之一），语义上等价于把破缓存变稀；**n<1 夹到 1**，不许用 0 静默关闭。
- **★计数器按"轮"推进，不按"成功趟"推进**：没有可吸收内容的空轮也推进 cadence，所以节奏不会被卡死。
- **★默认 opt-in（`micro_compact: false`）**：因为缓存账是真实成本且并非人人划算——前缀大、供应商缓存折扣深时，每轮失效可能比它消除的停顿更贵。判据是**自己量会话**（占用率 + 批量触发次数 + 单趟耗时），不是照抄别人的开关。
- **判据**：想开逐轮压缩前先算三件事：前缀多大、缓存折扣多深、会话多长；算不出就别开。**提升层**：工作流（成本分布）／可复用 Skill（压缩开关决策）。触发词：micro_compact_every_n_turns、每轮破缓存、频率旋钮、opt-in、回收量门槛不存在。

## §r1378G · 上下文投毒 Context Poisoning（CI · 2026-12-16 实拉，≥2 独立域一手，3 独点；全文见 `references/r1378G_上下文投毒.md`）
- **独点1 · ** 上下文投毒=窗口里的一个幻觉变成后续每一轮的 ground truth：模型自己生成就信任它，错误静默复合，直到输出自信地错在某个从未真实的事上。与 Context Rot（随长度退化）、Lost-in-the-Middle（首尾过注意）不同——投毒是内容错误被自我确证，长度不长也会发生。
- **独点2 · ** ★防御靠 grounding 与可执行真值：检索内容要显式锚定指令（无锚定模型常忽略检索退回训练知识）；Executable Ground Truth——正确性依赖精确逻辑时把真值放可执行代码而非散文或手写期望值，模型可绕脚本但脚本拥有答案。
- **独点3 · ** 写入侧隔离：sub-agent 各持聚焦上下文只回摘要，一个被污染的窗口不带偏全局（代价是 token 更多）；工具描述即上下文——说清何时用/何时不用而非只说做什么；否定约束『别做 X』比看起来弱（激活对禁用物的注意且不给前路），只留作硬停止。

> 来源：contextpatterns.com/patterns（Context Poisoning / Grounding / Executable Ground Truth / Negative Constraints，2026-12-16） · AWS Builder Center《What Is Context Engineering for AI Agents?》（2026-12-16） · TRM《Context Engineering for Agents: Write, Select, Compress, Isolate》（2026-12-16）。判重：标题/定位/refs/module-memory/co-learn 五重锁真空，四态=增（加厚现有）。

## §r1381G · Ring Attention 环形注意力（CI · 2026-12-16 实拉，≥2 独立域一手，3 独点；全文见 `references/r1381G_RingAttention.md`）
- **独点1 · ** ★块计算不变性 → 把长序列沿设备维拆分：每设备持一块 query，块间成环传递 KV 块，KV 通信与块注意力计算完全重叠；上下文长度随设备数线性扩展，无需近似注意力亦无额外通信/计算开销（Liu/Zaharia/Abbeel arXiv 2310.01889）。
- **独点2 · ** 实证：TPUv4-512 上 512× 于基线、可达 >1 亿 token；LLaMA-13B 微调到 512K 在 line retrieval 长上下文仍高准确率，优于 GPT3.5-turbo-16K/Claude-2-100K 于扩展长度。
- **独点3 · ** ★与已有上下文技术分工：PagedAttention(r796H) 管显存分页、MQA/GQA(r802C) 管 KV 头共享、前缀缓存(r846A) 管复用；Ring Attention 管跨设备序列并行扩上下文，是正交维度。局限：需底层优化（Triton/Pallas）才能最优性能；块计算比块传输慢才无重叠开销。

> 来源：arXiv:2310.01889 Ring Attention with Blockwise Transformers（v1/v3/v4 abs+HTML 一手） · arxiv.org/abs/2310.1889 交叉引用。判重：全库 0 命中，四态=增。

## §r1382A · NSA 原生稀疏注意力（CI · 2026-12-16 实拉，≥2 独立域一手，3 独点；全文见 `references/r1382A_NSA原生稀疏注意力.md`）
- **独点1 · ** ★三分支门控混合 = 压缩(cmp)抓全局 + 选择(slc)保细粒度 + 滑动窗口(win)管近端，o*_t=Σ_c g_c^t·Attn(q_t,K̃_c^t,Ṽ_c^t)，门控由 MLP+sigmoid 出，靠 N_t≪t 保稀疏；最小样本式块化选择复用压缩分支中间分数避免额外开销。
- **独点2 · ** 硬件对齐是分水岭：Triton kernel + Group-Centric Data Loading 把同 GQA 组所有 query head 载入 SRAM，消除 H2O(只解码稀疏)/MInference(只预填充)/Quest(GQA 访存仍高) 的理论-实测落差；端到端可训练使推理期稀疏不掉点。
- **独点3 · ** 实证须带阶段与分母：64k 上解码 11.6×/训练前向 9.0×/反向 6.0×，非任意长度普适倍率；与 H2O/KIVI/前缀缓存正交，管的是原生可训练分层稀疏结构；MoBA 是同日另一路线不可混报。

> 来源：arXiv:2502.11089（一手） · 腾讯云开发者逐字公式 · 百度百科 NSA · 腾讯网 2025-02-18。判重：全库 0 命中，四态=增。

## §r1385A · BigBird / Longformer 固定稀疏注意力模式（CI · 2026-12-16 实拉；全文 `references/r1385A_BigBird与Longformer.md`）
- **独点1 · 三种固定稀疏模式**：Longformer=滑动窗口(每 token 看左右 w/2，带状 O(n·w))+膨胀滑窗(空洞卷积思想，层数 l 视场指数增长)+任务全局([CLS] 或 question token 看全部/被全部看)；BigBird=滑窗+全局 token+随机注意力(每 token 随机关注若干远距位置，使信息传递图连通)，三者融合才接近/超 BERT-base。
- **独点2 · 复杂度与理论保证**：Longformer 把 O(n²)→O(n·w)；BigBird 全局 token 使长程 O(N√N)→O(N)、序列长 8×(512→4096)，且★证明保持标准注意力通用近似能力与图灵完备性——标准注意力能算的它都能算。
- **独点3 · 与已有节分工**：vs FlashAttention=IO-aware 精确注意力分块实现(改计算方式/不掉点)，本条改连接结构；vs NSA(r1382A)=原生可训练动态分层稀疏(压缩+选择+滑窗三分支)，本条是固定/规则稀疏静态路线；vs Ring Attention(r1381G)=跨设备序列并行扩上下文，本条是序列内连接稀疏化。报"支持长上下文"须带稀疏模式/复杂度/是否保表达力/能否自回归解码四项。
- 来源：arXiv:2004.05150(Longformer)+arXiv:2007.14062(BigBird)一手；腾讯新闻/网易/澎湃/百度百科逐字。判重：SKILL/MM/CO 全库 0 命中，四态=增。

## r1399C-3 · 成本测量三档：本地估算 → 观测回灌校准 → 真测，且三者并列不互相替代（全文见 references/knowledge-base.md）
## §r1403B-1 · 修剪后的"投影视图"要可重放，不是重算（全文见 references/knowledge-base.md）
## §r1403C-3 · 空块清理要分"保前缀"与"保形状"两条路（全文见 references/knowledge-base.md）
## §r1408A · YOCO 跨层 KV 共享：只缓存一次是架构替换不是压缩每份（全文见 references/knowledge-base.md）
## §r1411B · ALiBi 线性偏置：不写位置向量，直接给注意力分数加距离惩罚（全文见 references/knowledge-base.md）
## §r1414A · RetNet 保留网络：指数衰减替代 softmax，一机制三范式（全文见 references/knowledge-base.md）
## r1446A-1 · 长文档重排分两层：文档内先"列表式"选证据块，文档间再拿证据互比（全文见 references/knowledge-base.md）
## §r1454A · 信息瓶颈 Information Bottleneck（全文见 references/knowledge-base.md）
## §r1461B · MInference：预填充阶段的三种动态稀疏注意力与内核感知搜索（全文见 references/knowledge-base.md）
## §r1485B · 上下文腐烂 Context rot：窗口大小 ≠ 有效召回（全文见 references/knowledge-base.md）
## §r1489H · FlashAttention：IO 感知精确注意力，不掉点的提速（全文见 references/knowledge-base.md）
## r1510A-4 · 用量有四个互不通兑的口径：会话快照、每消息页脚、跨会话面板、供应商配额窗口（全文见 references/knowledge-base.md）
## r1512B-1 · 上下文窗口的第一杀手是"工具描述"，所以先限工具数量再谈压缩（全文见 references/knowledge-base.md）
## r1513A-1 · 换会话要在「任务完成边界」而不是 token 水位：切前须落盘五件（全文见 references/knowledge-base.md）
## r1513A-2 · 上下文预算要按「先剪什么」的顺序做，压缩优于删除，任务关键内容放最后（全文见 references/knowledge-base.md）
## r1515B-2 · 审批/审阅请求要"只带待审对象"：不掺聊天历史与旧工具结果（全文见 references/knowledge-base.md）
## r1515C-1 · 压缩保留项要由系统强制注入"硬事实"：读过/改过的文件路径不靠模型自觉写进（全文见 references/knowledge-base.md）
## r1516C-1 · 溢出判定用"实测复用"而不是每轮重估：模型路由与固定前缀不变才可复用（全文见 references/knowledge-base.md）
## r1516C-2 · 压缩的不可压集合与顺序：待处理输入不许丢、固定提示不许压（全文见 references/knowledge-base.md）
## r1519A-3 · harness 横向比要双轴：分数与输入 token 一起报，省（全文见 references/knowledge-base.md）
## r1520C-1 · 成本按"每成功任务"记，不按 token 账单：分子含全部失败与返工（全文见 references/knowledge-base.md）
## r1522C-3 · 定时任务的固定开销与"run 间隔"绑死：两次 run 间隔超过缓存（全文见 references/knowledge-base.md）
## r1523A-3 · 工具结果清理的四条硬约束：不能直接删节点、关键工具要白名单（全文见 references/knowledge-base.md）
## r1523C-4 · 换执行体（换 harness/换模型）要按"原生会话 ID +（全文见 references/knowledge-base.md）
## r1524A-3 · 压缩之前先把进度写成"结构化笔记"：跨窗口的连贯性靠 NOTES（全文见 references/knowledge-base.md）
## r1526B-2 · 用量事件是"单次请求快照"不是增量：覆盖不求和、缺失≠0、未定价≠0（全文见 references/knowledge-base.md）
## r1527A-2 · 用量报表的会计口径：provider 端点直读不估算、超时即（全文见 references/knowledge-base.md）
## r1527B-2 · 上下文上限是"压缩预算"不是发送上限：有效值取 min(模型窗)（全文见 references/knowledge-base.md）
## r1528A-1 · 裁剪投影的持久化与边界（在 §r1083B 双门控之上只补增量）（全文见 references/knowledge-base.md）
## r1528A-2 · 压缩的三处止损与告警（在 §r1503B-1 十段检查点之上只补增量）（全文见 references/knowledge-base.md）
## r1529A-1 · 工具结果折叠的三条铁律：只改 content、折一次就冻住字节（全文见 references/knowledge-base.md）
## r1530A-1 · 回到某条消息要把"三元组"给全：锚点读不传偏移、找不到就给空不给最新尾部（全文见 references/knowledge-base.md）
## r1536A-2 · 停止、重置、删除、压缩是四件不同的事：按"活动轮 / 等待队列 /（全文见 references/knowledge-base.md）
## r1537A-1 · 发给模型的"历史"是每个 provider 前现场改写出的一份副本（全文见 references/knowledge-base.md）
## r1537C-2 · 工具结果是"窗口的 30% 或一张绝对字符表，取更小者"；长窗不是免费的（全文见 references/knowledge-base.md）
## r1539A-1 · 压缩失败要分"没压成"与"压坏了"：前者历史原样且仍计费（全文见 references/knowledge-base.md）
## r1540C-2 · 分叉会话只分叉"对话"，不分叉工作区、也不回滚文件：分叉点与重试判据（全文见 references/knowledge-base.md）
## r1543C-1 · 云环境定义是"在机器上直接跑命令"，setup secret（全文见 references/knowledge-base.md）
## r1544C-3 · 非交互改配置有四类必须先停网关，改完结果不明要回读而不是重试（全文见 references/knowledge-base.md）
## r1545C-1 · 程序化改配置：`replacePaths` 是防截断阀（全文见 references/knowledge-base.md）
## r1546C-1 · 更新验收的结局分类：三种意图对应三种断言，容器要自验自己的进程（全文见 references/knowledge-base.md）
## r1547C-1 · 重试的边界：只在"确定没发生"时重发，完成过的步骤不再跑（全文见 references/knowledge-base.md）
## r1548B-2 · 重启的三个退出码：`2` 是"起来了但没就绪"，`--safe` 的（全文见 references/knowledge-base.md）
## r1548B-3 · 诊断包交给本地 agent 修：脱敏在前、权限不设限在后（全文见 references/knowledge-base.md）
## 正文下沉 r1548C-2（见 `references/knowledge-base.md` §r1548C-2，零丢失）
## 正文下沉 r1548C-3（见 `references/knowledge-base.md` §r1548C-3，零丢失）
## r1549A-2 · 会话历史按"首次运行账号"归属重放：换号即断供，`/new` 才重开（全文见 references/knowledge-base.md）
## r1571A · BPE 字节对编码：从字符表出发反复合并最高频相邻对，把罕见词拆成可复用子词（全文见 references/knowledge-base.md）
## r1584B · 分块预填充 Chunked prefill：给每轮迭代设 token 预算（全文见 references/knowledge-base.md）
## r1597C · 推测解码 Speculative decoding：小模型先草拟 k 个（全文见 references/knowledge-base.md）
## r1562A-2 · 压缩的失败语义要写明白：报错不换摘要器、超时要断连、丢历史必须显式告警（全文见 references/knowledge-base.md）
## §r1576B-1 · 旁路提问：可读上下文、但答问不进主历史（全文见 references/knowledge-base.md）
## §r1576C-1 · 旁路副本的截断点=最后一条完成的回复；"界面隐藏"不等于"模型没看见（全文见 references/knowledge-base.md）
## r1579C-2 · 压缩不能递归删证据：未引用的用户原话、引文空白、进行中的工具进度都要留（全文见 references/knowledge-base.md）
## r1580C-4 短词会被长词挤掉：混合查询的召回与回退排序（全文见 references/knowledge-base.md）
