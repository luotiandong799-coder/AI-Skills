---
name: ci-context
description: "上下文工程与预算（Context Intelligence）。当任务涉及长上下文压缩、token 预算与窗口退化、提示缓存命中率、把约束放进确定性 hook 而非 advisory context、区分标称窗口与有效长度、或评估顺序误判时使用。"
version: 2.31.41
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

## r1399C-3 · 成本测量三档：本地估算 → 观测回灌校准 → 真测，且三者并列不互相替代（来源：同上 `technical-design.md`，SHA `73495568`，2026-12-17 r1399C 实拉；逐串命中 `estimated-static` / `estimated-static-policy-aware` / `users can pass one or more --observed-usage files ... the result stores an observedUsage summary with averages, min/max values, cached tokens, and estimate drift` / `benchmark <path> --dry-run previews the exact Requests API payload shape before any network call` / `records measured results beside static estimates instead of replacing them` / `measured mode: explicit opt-in, requires API credentials and a harness config`）

- **★三档按"证据强度"排，不是按版本排**：① `estimated-static`（本地按文件内容算，确定性、零网络）；② `observed-usage`（把真实会话/接口的 usage 文件喂回分析，产出均值/极值/缓存命中/**估算漂移**）；③ `measured`（显式 opt-in、要凭据与配置的真跑）。→ 判据：先估算→再拿真实数据校准→最后才真测；跳档＝先花钱后算账。
- **★真测前必须 `--dry-run` 打出完整请求体**：把"将要发什么"先看一眼，再决定发不发。→ 判据：任何要花钱/花额度的调用都先 dry-run；看不到请求体就不许发。
- **★真测结果与估算并列，不覆盖**：`budgets.method` 标 `estimated-static` 或 `measured`，原始 usage 落 `artifacts[]`，两边**并排展示**。→ 判据：覆盖估算就再也看不出"估算偏了多少"，校准能力随之消失。
- **★真测产出的 usage 日志要能直接回灌分析**：`benchmark` 写本地 JSONL → `analyze --observed-usage` 读回，形成闭环。→ 判据：测量工具不产出可复用数据＝每次都要重测。
- **判重**：`observed-usage` / `estimated-static` / `estimate drift` 全库 0 命中；本技能既有节讲长上下文稀疏注意力（结构面），本条讲**成本测量的证据分档与闭环**，重叠 <20%。
- **提升层**：工作流（测量证据分档）／工具（dry-run 与 usage 回灌）。

## §r1403B-1 · 修剪后的"投影视图"要可重放，不是重算（来源：https://docs.openclaw.ai/concepts/session-pruning.md，11,278B，2026-12-17 r1403B 实拉；逐串命中 `openclaw.cache-ttl` / `31 deltas` / `64 KiB` / `hard-clear` / `nothing before the session's first user message is ever pruned`）

- **★投影=稳定视图＋隐藏标记，原始条目不动**：客户端修剪把"投影后的字节"记进隐藏标记（`openclaw.cache-ttl`），**原始工具结果条目不被重写**，全量历史仍在 transcript；重启或空闲会话卸载后从 active transcript 恢复**同一投影字节**，工具循环续跑与后续回合复用同批字节。
- **★TTL 只闸"新一轮修剪"，不闸旧投影重放**：TTL 未到期只是不产生新修剪，**已有投影照旧重放**；把 `mode` 设成 `"off"` 只停新修剪，旧投影**继续重放到压缩移除其结果或会话重置为止**。判据：以为"关掉修剪就回到原始上下文"是错的，缓存与成本仍按投影走。
- **★双门控才动刀**：TTL 到期后先估上下文占窗比，**低于约 30% 直接跳过且 TTL 时钟继续跑**；soft-trim 只处理 >4,000 字符的结果（保留首尾各 1,500 加省略号）；**仍 ≥ 约 50% 且可修剪工具内容 ≥50,000 字符**才 hard-clear 成占位符（默认 `[Old tool result content cleared]`，可配 `hardClear.placeholder` / `enabled:false`）。阈值与窗口是内建行为，可配面只有 `mode/ttl/tools/hardClear`。
- **★变更只记增量，但有落盘节奏**：只记增/改/删，**最多 31 个 delta 或累计 64 KiB 前落一次全量 checkpoint**；未变化不追加新标记；重启恢复"最新 checkpoint＋后续 delta"，**遇 reset 停**。反向兼容是单向的：**旧运行时装不了最后全量 checkpoint 之后的变更，跨此格式回滚前必须留备份**。
- **★两条无条件安全规则（与阈值无关）**：最近 **3 个 assistant 回合**永不修剪；**会话首条 user 消息之前的任何内容**永不修剪（保护 `SOUL.md`/`USER.md` 这类 bootstrap 读取）。只有 `toolResult` 可修；普通对话文本不动；**图片块与附件引用不因年龄清理**（替换已发图片会改前缀、直接丢缓存），老图由压缩与显式 history-window 负责。
- 判重：`projection marker` 全库 0；`hardClear` 27/10、`clear_at_least` 93/38、`clear_tool_inputs` 47/14 已被 r755B 与服务端 context editing 吃掉，故只落"**投影可重放＋增量 checkpoint＋两条安全规则**"这一独有增量。提升层：**工作流**（修剪的可重放性与回滚边界）＋**可复用 Skill**（ci-context 的上下文账本）。触发词：投影重放、cache-ttl 标记、增量 checkpoint、31 delta、64 KiB、hard-clear 占位、首条 user 之前不修剪。

## §r1403C-3 · 空块清理要分"保前缀"与"保形状"两条路（来源：https://docs.openclaw.ai/reference/transcript-hygiene.md，25,430B，2026-12-17 r1403C 实拉；逐串命中 `opaque provider replay state` / `omitted-content placeholder` / `openclawDelivery.tts.text`）

- **★带签名的空文本逐字节保留，不带签名的才删**：**无签名**的空 user/assistant 文本块在重放时删除；**带提供方重放签名的空 assistant 文本要原样逐字节保留（含纯空白）**——它的作用是让后续推理仍落在原请求前缀与 item 顺序上，删了就掉缓存、错位。
- **★变空的回合分角色处理**：变空的 assistant 回合**直接丢弃，除非它持有不透明的提供方重放状态**；变空的 user 回合**补一条非空的 omitted-content 占位**保住形状；**工具结果文本（包括空块）一律保留**，交给各提供方传输层统一编码。
- **★只有推理的回合要剔，但先判成因**：只含 thinking/redacted-thinking 的回合，在「输出上限把回合截断」或「静默清理删掉了唯一的 NO_REPLY 文本」之后，才从内存重放副本里省略——目的是**防止隐藏推理并入后续 assistant 工具回合**；有可见文本、工具调用或未知内容块的回合不动，存储 transcript 不改。
- **★无可见输出的语音回合按语音文本重放**：一个既无可见文本也无工具调用、但记录了语音（`openclawDelivery.tts.text`）的 assistant 回合，把这段语音当作它的文本重放，后续回合才看得到答案。
- 判据：清理空块时必须先问"这条空块有没有签名/有没有不透明重放状态/是不是语音回合"，三个问题决定删、留、还是替换成占位。提升层：**模型**（前缀稳定性与推理边界）＋**工作流**（重放清理的判定顺序）。触发词：空块清理、byte-for-byte、opaque replay state、omitted-content 占位、NO_REPLY 静默清理、tts.text 语音回合。

## §r1408A · YOCO 跨层 KV 共享：只缓存一次是架构替换不是压缩每份（来源：arXiv:2405.05254 官方 abs+HTML v1+PDF 全文 + Microsoft Research 官方中文解读 + 领研网，2026-12-17 r1408A 实拉；全文 `references/r1408A_YOCO跨层KV共享.md`）

- **独点1 · 架构层共享 vs 压缩层改每份**：YOCO(decoder-decoder)前 L/2 层自解码器用高效自注意力(滑窗/gated retention)编码出**一份全局 KV K̂,V̂**，后 L/2 层交叉解码器用**全局交叉注意力复用这份共享 KV**；两部分皆因果掩码，对外表现如 decoder-only。自解码器缓存因高效注意力被界为常量可忽略。判据：YOCO 动的是"KV 在层间怎么共享"，与 KIVI 位宽/H2O-SnapKV token 去留/MQA-GQA 头数/MLA 低秩 latent/vLLM 前缀跨请求复用/投机解码每步出几 token **正交可叠加**，归入任何一条都是 category error。
- **独点2 · prefill 可早退且保全局注意力**：计算流允许 prefill 在进入自解码器前 early exit 而不改最终输出（交叉解码器只消费全局 KV，prompt 这份 KV 生成后无需重跑完整 prefill）。逐字数字必带分母：65B KV cache 约降 **80×**（基线 GQA+8bit KV）、3B 在 32K 总推理内存降 2×/1M 降 9×、prefill 1M **71.8×** / 32K 2.87×（512K 从 180s→<6s）、1M near-perfect needle。报倍率挂模型规模+上下文长度+基线配置三项，与 r742B 标称窗口非能力证据同族。
- **独点3 · gated retention 是需从头训练的架构位**：自解码器用 gated retention(retention+数据控制门控)，含 pre-RMSNorm/SwiGLU/GQA；160M–13B scaling 曲线与 3B 万亿 token 训至与 StableLM 相当 ⇒ **架构替换需按 YOCO 从头训练，非现成 decoder-only 的免训练推理技巧**，与 prompt 缓存/量化/驱逐分属不同位。判重：YOCO/跨层 KV 共享全库 0 命中，四态=增。

## §r1411B · ALiBi 线性偏置：不写位置向量，直接给注意力分数加距离惩罚（CI · 2026-12-18 实拉；全文 `references/r1411B_ALiBi线性偏置.md`）

- **独点1 · 位置信息加在"分数"上而非"词向量"上，且偏置不参与训练**：ALiBi（Press/Smith/Lewis《Train Short, Test Long》ICLR 2022, arXiv:2108.12409）完全不加位置嵌入，只在 softmax 前的 q·k 分数上减一个与距离成正比的固定惩罚 `score(q_m,k_n)=q_m^T k_n/√d_h − r·(m−n)`（因果，n≤m）；★偏置**不乘 1/√d_h**、是一组预设斜率不学习。判据：与 RoPE（r859B，把位置写进每层 q/k 的旋转矩阵）是两条路——ALiBi 在注意力消耗位置的地方直接注入，RoPE 改的是向量本身；双向任务偏置改为 −r·|i−j|。
- **独点2 · 斜率按几何级数分档 = 每头一个指数衰减软窗，窗宽与序列长度无关**：头数 h 为 2 的幂时斜率 `r=2^(−8i/h)`（i=1..h），8 头为 1/2,1/4,…,1/256；把线性惩罚换成 softmax 乘子 `e^(−r·(m−n))`，取乘子降到 1% 为有效窗，窗宽≈ln100/r，8 头依次 9/18/37/74/147/295/589/1179 token，相邻头差一倍。★正因为窗宽与序列长度无关、距离从未见过的长度上惩罚仍良定义，困惑度才不随长度崩溃——这是"训练短、测试长"外推的机制；1.3B 模型在 1024 训练可外推到 2048、与 2048 训练的 sinusoidal 同困惑度，且训练快 11%/省内存 11%（BLOOM/MPT/Replit Code 采用）。判据：外推性来自"只依赖相对距离 + 无学习参数"，不是靠扩展位置表或插值。
- **独点3 · 外推是"困惑度不崩"不是"真能用满长上下文"，且远距检索是它的死穴**：论文自己的反例——滑窗式评测下长度变长 ppl 并不显著提升，一旦推理超过训练长度，实际仍只能用约训练长度的背景（Early Token Curse 只被缓解不被消除）；★线性惩罚是对近处的强归纳偏置，远处 key 被压到万分之一以下，长程检索（从开头取一个 key）反而更难，主流最终停在 RoPE+缩放（YaRN r859B）。与 T5 bias（对数分桶可学习标量、慢）、NoPE（因果掩码自带位置）、分层混合（局部层带位置/全局层少带）分工。判据：报"ALiBi 支持长上下文"须区分"ppl 不外爆"与"真的能检索远距"，二者不等价。

- 来源：Press/Smith/Lewis《Train Short, Test Long》arXiv:2108.12409 摘要与被引页（Google Scholar，1.3B/1024→2048/11% 快与省/ICLR 2022）· yeasy/llm_internals《4.4 ALiBi 与其他相对位置方案》（公式/2^(−8i/h)/8 头窗宽 9–1179/T5-NoPE-分层混合对照）· algorithm.tamnd.com《Attention with linear biases》（偏置不乘 1/√d_k/伪码/几何级数斜率）· marovi.ai《ALiBi Positional Bias》（双向对称偏置/BLOOM/MPT/Replit 采用/长程检索被抑制）· AI Understanding《ALiBi 位置偏差》（MPT-7B-StoryWriter 84k token/远距压制）· 大数据文摘中文解读（WikiText-103 曲线/Early Token Curse/滑窗反例）。均 2026-12-18 检索。
- 判重：`ALiBi` 在 CI 正文 0（`knowledge-base.md` 命中是 attention sink 节的 "ALiBi contiguous bias" 词面、非独立方法论）；`线性偏置`/`Train Short Test Long` 全库 0 专节；与 §r859B YaRN（RoPE 插值路线）、§r872C LostInTheMiddle（位置偏差现象）分工不复用 ⇒ 净新，四态=增。豆包自留地 0 落地。

## §r1414A · RetNet 保留网络：指数衰减替代 softmax，一机制三范式（CI · 2026-12-18 实拉；全文 `references/r1414A_RetNet保留网络.md`）

- **独点1 · 三范式同源等价，按场景切而非三个模块**：RetNet（arXiv:2307.08621，微软亚研院+清华）用多尺度保留（retention）替代自注意力——把 softmax 换成距离指数衰减 `D_nm=γ^(n−m)·1[m≥n]`，位置进复数空间（xPos）。并行式 `Retention(X)=(QKᵀ⊙D)V` 吃满 GPU 训练；循环式 `S_n=γS_{n−1}+K_nᵀV_n`、`Retention(X_n)=Q_nS_n` 每步更新固定状态、**O(1) 推理且无 KV cache**；分块循环式块内并行、块间传状态、长序列 O(N)。三者数学等价、性能一致，只是算法形态。判据：7B/8k 解码 8.4×、内存省 70% 必须挂"模型规模+序列长度+基线配置"三栏，把 retention 说成 attention 小技巧是 category error。
- **独点2 · 多尺度 γ + 逐头 GroupNorm 是工程可用关键**：h=d_model/d 个头各配固定 γ（γ=1−2^(−5−arange(0,h))），不同 γ = 不同记忆时间窗；加 swish 门补非线性（retention 本体线性）；★每头单独 GroupNorm（SubLN）因多尺度致方差不同，统一归一化破坏精度，借其尺度不变性抬数值精度。判据：只说"衰减替 softmax"不提多尺度与逐头归一化 = 数值不稳残缺方案。
- **独点3 · 架构位而非免训练技巧，与 KV 优化族正交**：须从头按该架构训练（160M–13B scaling、3B 万亿 token 训至 StableLM 相当），非现成 decoder-only 的推理插拔；与 prompt 缓存/KIVI 量化/H2O-SnapKV 驱逐/MQA-GQA/MLA/投机解码/PD 分离正交（后者都作用在 softmax attention+KV cache 链路上，RetNet 取消该链路）。与 YOCO 的 gated retention 同名同族但位不同（YOCO 仍 decoder-decoder 复用 KV，RetNet 全替换、推理无 KV cache），不可混一条。判重：RetNet/retention/多尺度保留全库 0 专节，四态=增。
- 来源：arXiv:2307.08621 原论文 PDF（三范式公式/γ/分块 ζ·ξ/8.4×/70%）· 微软研究院官方 microsoft.com/en-us/research/articles/retnet（不可能三角/多尺度/GroupNorm）· 澎湃新闻+领研网+网易+CSDN 论文精读（循环 Sn=γS_{n−1}+Kn†Vn/并行 (QK⊤⊙D)V/块内块间）。均 2026-12-18 检索。

## r1446A-1 · 长文档重排分两层：文档内先"列表式"选证据块，文档间再拿证据互比；请求数降 97.4%（来源：arXiv 2612.29110《J2List: Two-Level Listwise Scoring with JEV for Long-Document Reranking》，2026-12-17 提交，TREC DL19/DL23，2026-12-19 r1446A 实拉；逐串判重 `listwise` 8 处均旧文泛称、`document reranking` 0 · `2612.29110` 0）
- **★别逐块独立打分**：内层把同一文档的块**联合**列表式打分，按期望相关（ER）挑出原始证据块；外层仍用同一决策模型比较文档，但**比较依据是各自选出的证据，内层分数不外传**——块级噪声不会污染文档级判断。
- **数**：DL19/DL23 nDCG@10 = 0.759 / 0.481；相比逐块独立打分，请求数 **−97.4%**、输入 token **−57.3%**，效果不降反升。消融显示**外层列表式比较**贡献大于内层选择；证据选择用期望相关（ER）优于"取最可能档位（MLG）"。
- **判据**：现有 RAG 若"每个块打一个分再加总"，改成"文档内联合选证据 → 文档间比证据"；只有单文档、块数很少时才保留逐块打分。
- **提升层**：工具（重排器结构）/ 工作流（RAG 检索链）。触发词：two-level rerank、listwise、evidence selection、ER、MLG。

## §r1454A · 信息瓶颈 Information Bottleneck：压缩输入与保留目标信息的理论标尺（CI · 2026-12-19 实拉，≥4 独立域一手，3 独点；全文 `references/r1454A_信息瓶颈.md`）
- **★IB 是「好表示」的定义，不是某个压缩算法**：对 `(X,Y)` 求 `P(T|X)` 使 Markov 链 `Y↔X↔T`，最小化 `L_β=I(X;T)−β·I(T;Y)`；β→0 偏压缩、β→∞ 保预测。它是最小充分统计量（MSS）的信息论松弛——允许随机化映射 + α-近似充分；可视为率失真推广（失真由 X,Y 联合统计决定而非手工设定）。判据：问「压缩有没有丢该留的」= 问「T 对下游任务 Y 是否仍充分」，不是「字面是否更短」。
- **★最优信号的三条自洽方程 + 信息曲线**：`p(t|x)∝p(t)·exp(−β·D_KL[p(y|x)‖p(y|t)])` 等三式由 Blahut-Arimoto 迭代收敛求解；信息平面 `(I(X;T),I(T;Y))` 上严格凹的信息曲线分隔可达/不可达区，每点斜率 β⁻¹。高斯 IB 有解析解：T 是到 CCA 基的噪声线性投影，β 决定投影秩且维数**不连续跳变**。
- **★「压缩驱动泛化」是未证断言，别当因果用**：原主张（Shwartz-Ziv&Tishby 2017）信息平面两条阶段（拟合→压缩）；Goldfeld&Polyanskiy 综述三层反驳——① 确定性网络 MI 空洞（双 Lipschitz 激活下 `I(X;T_ℓ)=∞`，离散时是与参数无关的常数）；② 分箱代理 `H(Q_m[T_ℓ])` 强依赖任意分辨率 m；③ Saxe 反例（ReLU 无压缩相、泛化好却无压缩、过拟合却压缩）。噪声网络下「压缩」被还原为**潜表示聚类**。判据：报「压缩提升泛化」必须附同预算对照 + 可测 MI 估计法，否则是立场非证据。
- **与既有 CI 条目分工**：LLMLingua(§r763B) 是提示侧硬删、KIVI/H2O-SnapKV 是 KV 侧量化剪枝、gisting(§r779B) 是软 token 学习表征——IB 是统一理论目标，前几者是实现手段；PagedAttention/FlashAttention 管 KV 存储计算不管留哪些信息。触发词：information bottleneck、IB 曲线、信息平面、VIB、concavity、DPI、Blahut-Arimoto、高斯 IB、压缩泛化之争。
- 来源：Tishby/Pereira/Bialek 1999 原论文（physics/0004057）· Goldfeld&Polyanskiy 2020 tutorial（arXiv:2004.14941）· Alemi Deep VIB（vib.pdf）· Shwartz-Ziv&Tishby 2017（1703.00810）· 科普中国/百度百科/Edgepedia/Wikipedia。均 2026-12-19。判重五重锁全库 0 专节，四态=增，豆包自留地 0 落地。

## §r1461B · MInference：预填充阶段的三种动态稀疏注意力与内核感知搜索（CI · 2026-12-19 实拉；全文 `references/r1461B_MInference动态稀疏预填充.md`）

- **独点1 · 瓶颈定位在预填充而非解码**：注意力二次复杂度使单 A100 上 LLaMA-3-8B 处理 1M token 提示要 30 分钟才出首 token，自注意力占预填充延迟 90% 以上。固定稀疏（Longformer/BigBird）因注意力分布随输入变化而失效或需昂贵训练。判据：长上下文慢先分清是预填充（TTFT 高）还是解码（每步慢），再选工具——MInference 族管预填充、KIVI/H2O/SnapKV 族管解码、前缀缓存族管跨请求复用，不可混口径。
- **独点2 · 三种模式 + 两阶段逼近 + 专用内核**：识别三种普适空间模式 A-shape（首 token+对角线）、Vertical-Slash（竖线+斜线）、Block-Sparse（块聚类）；① 内核感知搜索离线为每个头选模式（以内核执行效率为准，不只稀疏率）；② 推理时低成本在线逼近索引——Vertical-Slash 用最后 last_q 个 query 与全部 key 估竖/斜线重要索引，Block-Sparse 对 q/k 按 64 块 mean pooling 利用其与 MatMul 可交换算块级权重；③ 三个专用 GPU 内核基于 PIT/Triton/FlashAttention 执行。减 95% 注意力 FLOPs、A100 上 1M 上下文 30→3 分钟（最高 10×）、免训练可直接用于现有 LLM。
- **★边界与报数**：只加速预填充不加速解码（与 H2O/SnapKV 互补）；与 NSA（原生可训练、预填充+解码分层稀疏）路线不同。报倍率带模型/上下文长/硬件/基线/阶段五件。判重：CI 正文 0、refs 仅"MInference 只预填充"词面提及，净新四态=增。
- 来源：arXiv:2407.02490 原论文 HTML/PDF（微软+萨里大学）+ 网易 + 腾讯云开发者 + 大数跨境 + HuggingFace iofu728，均 2026-12-19。触发词：MInference、动态稀疏、A-shape、Vertical-Slash、Block-Sparse、kernel-aware、prefill 加速、TTFT。

## §r1485B · 上下文腐烂 Context rot：窗口大小 ≠ 有效召回（CI · 2026-12-20 实拉，Chroma2025+Anthropic2025-09-29+百度百科+Ultralytics ≥4 独立域一手，3 独点；全文 `references/r1485B_上下文腐烂.md`）

**★独点1 · 全模型退化**：Chroma 2025 报告测 18 个模型(GPT-4.1/Claude Opus 4/Gemini 2.5 Pro/Qwen3)，随输入变长准确率全下降，连「重复词里找一个不同词」这种人不会错的任务也退化(约 500-750 词开始生成输入中没有的词)。NoLiMa(降低问答字面重合) 32K 下 13 模型中 11 个跌破短上下文一半，GPT-4o 99.3%→69.7%。判据：标称窗口不是等质量注意力。
**★独点2 · 干扰项与结构**：一个「像答案但不对」的段落就降准确率，四个更低；★连贯文本比打乱句子更伤(自然结构把注意力从关键句拉走)；LongMemEval 上所有模型用聚焦 ~300 token 远胜含同答案的全量 ~113K 历史。失败方式不同：Claude 倾向弃答、GPT 倾向自信地用干扰项答。判据：清理陈旧工具输出、去干扰比加窗口有效。
**★独点3 · 四种混淆 + 修法是减法**：overflow(超窗报错，可见)/lost-in-the-middle(位置 U 形，答案在中段最差)/context rot(长度本身渐变，不报错)/context poisoning(错误事实进上下文被反复用)。★修法=retrieve wide send narrow + rerank + 清陈旧输出 + 关键约束放提示两端；Anthropic 测上下文编辑在 100 轮评测降 84% token。与 §r1461B MInference 分工——那条加速预填充，本条管**送什么进窗口**。
- 来源：Chroma 2025-07《Context Rot: How Increasing Input Tokens Impacts LLM Performance》(18 模型) · Anthropic Applied AI 2025-09-29 工程指南(注意力预算/有限资源/84% token) · 百度百科「上下文腐烂」 · Ultralytics  Glossary(NoLiMa/RULER/LongMemEval)。均 2026-12-20。
- 判重五重锁：全库 `context rot` 54(泛)、`上下文腐化` 2，ci-context 正文无此节(已有 r1461B MInference 异命题)；module-memory CI/co-learn 0 专节。四态=增，豆包自留地 0 落地。触发词：上下文腐烂、context rot、lost in the middle、注意力预算、NoLiMa、干扰项、retrieve wide send narrow。

## §r1489H · FlashAttention：IO 感知精确注意力，不掉点的提速（CI · 2026-12-20 实拉，arXiv2205.14135+alphaXiv+GitHub 论文笔记+llm_wiki+cuflash+AI-fundamentals ≥5 独立域一手；全文 `references/r1489H_FlashAttention.md`）
- **★独点1·问题即 IO 瓶颈**：标准 attention 把 S/P 两个 O(N²) 矩阵写回 HBM（N=4096/FP32 各64MB合计128MB），GPU 反复往返 HBM 是 memory-bound；FA 主张按内存流量设计，保持精确、非低秩近似、仍 O(N²d) FLOPs。
- **★独点2·四支柱**：Tiling（Q/K/V 切块进 SRAM，S/P 从不回 HBM）+Online Softmax（维护 m/l/O，correction=exp(m−m_new) 重新缩放旧输出再合并新 tile）+重计算（反向不存 P 从 Q/K/V/O/L 重算，+33% FLOPs 换 IO）+Kernel Fusion（单 kernel）。
- **★独点3·收益边界**：BERT-large +15% wall-clock、GPT-2 3×、LRA 2.4×；N=4096 显存 130MB→1MB（−95%）；<256 token 收益极小、2K–16K 显著、16K+ 必需。FA1/2/3 谱系（并行/异步FP8）；与 RingAttention 同源于 online softmax。
- 判重五重锁全库0专节；四态=增。触发词：FlashAttention、IO-aware、tiling、online softmax、HBM、SRAM、kernel fusion、logsumexp。

## r1510A-4 · 用量有四个互不通兑的口径：会话快照、每消息页脚、跨会话面板、供应商配额窗口（来源：docs.openclaw.ai `reference/api-usage-costs`，11,789 字符，2026-12-21 r1510A 实拉；逐串命中 `These totals describe the available local session history, not a provider invoice or lifetime billing ledger` / `If the live session snapshot is sparse, `/status` recovers token/cache counters and the active model label from the latest transcript usage entry. Existing nonzero live values win over transcript data` / `Subscription-style OAuth/token and CLI runtimes show tokens only unless they supply compatible usage metadata plus an explicit local price` / `Missing dates count as zero-usage calendar days; they are not skipped to create a denser window` / `A `√` badge means square-root compression is keeping low-usage days visible` / `MiniMax's raw `usage_percent` / `usagePercent` fields report remaining quota, so OpenClaw inverts them; count-based fields win when present`）

- **★四个口径别混账**：`/status`＝当前会话快照＋最后一条回复的**估算成本**；`/usage full|tokens|cost|off`＝每消息页脚；Control UI Usage＝跨会话按 provider/model/agent/channel/token 类型拆分；`status --usage`/`channels list`＝**供应商配额窗口**（`X% left`）。面板自己写明：这些是**本地会话历史，不是供应商发票或终身账单**。
- **★快照稀疏时要"补"但别覆盖**：`/status` 在实时快照稀疏时从 transcript 最近一条 usage 记录补 token/缓存计数与模型名，**已有的非零实时值优先**；只有当存储总量缺失或更小时，prompt 级的 transcript 总量才可能胜出。
- **★订阅制/CLI 只能给 token**：OAuth 订阅与 CLI 运行时**默认只显示 token**，除非既提供兼容的 usage 元数据又显式配了本地价格；Claude CLI 无逐消息美元估算，`/usage full` 也显示不出成本。判据：报价前先问"这口径给的是 token 还是钱"。
- **★图表与缺口规则**：短窗口对比时**缺失日期按零使用日计入**，不许跳过缺失日期把曲线"拉密"；日轴用 `√` 压缩是为了让小用量日仍可见；同一 session ID 挂在**不同 agent** 下是两条独立记录，会话 reset 后分组历史仍可见；**缺价格的条目要显式告警**，不许静默当 0。
- **提升层**：工具（token/成本核算）／工作流（选口径再报数）。触发词：/status、/usage、usage footer、成本估算、配额窗口、token 统计、供应商账单、sqrt 压缩。
## r1512B-1 · 上下文窗口的第一杀手是"工具描述"，所以先限工具数量再谈压缩（来源：raw.githubusercontent.com/affaan-m/ECC/README.md，120,620 字符，2026-12-21 r1512B 实拉；逐串命中 `potentially reducing it to ~70k` / `Keep under 10 MCPs enabled` / `Keep under 80 tools active` / `does not disable context exhaustion`）
- **★量化现场：全开 MCP 会把 200k 窗口压到 ~70k**——被吃掉的是**每个工具的描述**，不是你的对话；所以"窗口不够"在长任务里常常不是对话太长，是工具装太多。
- **★两条硬上限当预算线**：每个项目 **MCP <10 个**、**活跃工具 <80 个**。超了就按"这个任务真的会用到的"关掉，别指望压缩器把工具描述省回来（工具描述是每轮都要付的固定成本）。
- **★过滤开关只作用于"自己生成的配置"**：`ECC_DISABLED_MCPS` 之类只过滤安装/同步流程产出的 MCP 配置，运行期真正关掉要落到客户端的 enable/disable 上，两者别混。
- **★成本告警与上下文告警要分开取舍**：订阅用户可以把"按 API 价折算的费用告警"关掉（对他没意义），但**上下文耗尽、范围蔓延、死循环三类告警必须留**——省的是噪音，不是护栏。
- **★并行即多窗口**：多 agent/多队友各自吃一份独立上下文，只在真正可并行（多模块、并行评审）时开；顺序任务用单个子代理更省。
- **提升层**：工具（MCP/工具数量预算）／工作流（先减工具再压缩）。触发词：窗口变小、70k、MCP 太多、工具数量、上下文预算、成本告警。

## r1513A-1 · 换会话要在「任务完成边界」而不是 token 水位：切前须落盘五件，新会话先读再动，且不得从旧对话推断批准（来源：GitHub `addyosmani/agent-skills` `skills/context-engineering/SKILL.md`，SHA `7c8084e595107679326e5beed531f2cd3a1a8b84`，2026-12-21 r1513-A 经 GitHub MCP 实拉）
- **★边界判据**：逐字「A fresh session is safe at a completed task boundary, not at an arbitrary token count.」→ 判据：按"上一个任务是否已收口"换会话，不按"窗口快满了"换；任务做到一半换会话，等于把"做到哪了"丢给下一个自己猜。
- **★切前五件必须落盘**：①已接受的**范围与决定**（写进 spec/plan，不留在对话里）；②当前**任务状态与下一个待办**；③**改过哪些文件 + 工作树状态**；④**验证命令与结果**；⑤**未决问题、风险、待批事项**。→ 判据：这五项里任何一项只在聊天记录里，换会话就丢。
- **★提交权限不随会话继承**：逐字「Do not infer approval from a previous conversation unless the durable artifact records it.」→ 上一个会话说过"可以提交"不算数，除非落成文件里的批准记录；否则保持工作树原样并注明"未提交"。
- **★新会话开工顺序**：先读规则→spec→plan→任务状态→再跑一次 `git status` 看真实工作树，**不要**凭上一段对话的叙述动手；记录里的验证基线缺失、代码已移动、或下一任务依赖该基线时，必须重跑验证。
- **★"外部编排器"不等于自治**：即使有 harness 自动退出/重启会话，也必须以产物与仓库状态为唯一事实源、保留人工审批门、区分"任务完成"与"进程崩溃"——进程活着不代表任务没丢。
- **判重**：库内 `重启边界` 6 处、`不推断批准` 0 处；本节增量为**五件落盘清单 + 批准不继承 + 新会话读序**。**提升层**：工作流（长任务交接）／可复用 Skill（可重启边界检查表）。触发词：restartable session boundary、五件落盘、不推断批准、git status 先读、进程崩溃≠任务完成。

## r1513A-2 · 上下文预算要按「先剪什么」的顺序做，压缩优于删除，任务关键内容放最后（来源：GitHub `addyosmani/agent-skills` `skills/context-engineering/SKILL.md`，SHA `7c8084e595107679326e5beed531f2cd3a1a8b84`，2026-12-21 r1513-A 经 GitHub MCP 实拉）
- **★剪枝优先级（先剪到后剪）**：①**过去失败的尝试与其错误输出**——只留结论；②**冗长的工具输出**（长 find、整页文件清单）——取完所需即剪；③**已达成的来回讨论**——决定一落地就剪；④**被替换掉的旧草稿**——一替换就剪，当前文件才是记录。逐字「keep the conclusion, not the journey」。
- **★到死都要保护的**：原始任务定义与关键约束、正在调试的那条错误/失败测试输出、正在编辑文件的当前版本、被要求强制执行的硬约束（鉴权、命名规范）。
- **★压缩而非删除**：逐字「Compress before dropping.」→ 删一段探索前先用一句话写结论（例：把 8 条调试消息压成"导入问题定位到 `src/lib/db.ts` 循环依赖，已把共享类型移到 `src/types/index.ts`"）；细节没了、决定还在，需要时这句话是回捞线索。
- **★顺序也有讲究**：逐字「Put the most task-critical content **last** in context.」→ 稳定规则/规格放最前，**当前任务材料放最后**（贴近生成点）；中间位置最容易被忽略（lost-in-the-middle，Liu et al., 2023）。
- **★量化红线**：非任务相关的上下文超 **~5,000 行**会明显失焦；单个任务的聚焦上下文目标 **<2,000 行**。→ 判据：不是"能塞多少"，而是"这段和当前任务有没有关系"。
- **判重**：`剪枝顺序` 0 处；库内已有 lost-in-the-middle（30 处）与折叠压缩概念，本节增量为**四级剪枝顺序表 + 保护清单 + 压缩模板 + 5k/2k 量化线**。**提升层**：工作流（每轮收尾剪枝）／可复用 Skill（剪枝顺序检查表）。触发词：剪枝顺序、keep the conclusion、压缩而非删除、关键内容放最后、5k 失焦、2k 聚焦。

## r1515B-2 · 审批/审阅请求要"只带待审对象"：不掺聊天历史与旧工具结果，重复拒绝也不升级为弹窗（来源：docs.openclaw.ai `releases/2026.12.13`，2026-12-22 r1515B 实拉，逐串命中 `Keeps chat history and earlier tool results out of automatic command reviews and stops repeated denials alone from triggering approval prompts`）

- **★审阅请求的上下文是攻击面**：把整段聊天历史和之前的工具结果塞进"命令自动审阅"的输入，等于让被审对象自己讲情——历史里的一句"请允许"就能把判定推向放行。规则：**审阅输入只包含待审命令本身（+必要的策略条款）**，历史与旧工具结果不进。
- **★"被拒多次"不是升级理由**：连续被拒只说明这个动作不合适，不能因为次数多就弹出人工审批（弹窗疲劳会把人训练成点"同意"）。规则：**升级条件只能是"风险性质变化"，不是"重试次数"**。
- **★两条要同时写**：输入最小化（少给说服材料）+ 拒绝不升级（不给压力通道），否则单做一条都会被另一条绕过。
- **提升层**：工作流（审批请求构造与升级判据）／可复用 Skill（审阅输入白名单）。触发词：自动命令审阅、审阅输入、带历史去审、重复拒绝弹窗、approval fatigue、denial escalation。

## r1515C-1 · 压缩保留项要由系统强制注入"硬事实"：读过/改过的文件路径不靠模型自觉写进摘要（来源：docs.openclaw.ai `releases/2026.12.11`，2026-12-22 r1515C 逐站重拉后深挖子页，逐串命中 `Keeps paths to files your agent read or changed in the chat summary across repeated compactions, even when the model leaves them out` / `Long file lists can still be omitted when space is limited`）

- **★模型摘要会漏掉最不能漏的东西**：多轮压缩后，"改过哪些文件"这类**硬事实**最容易被写成"修改了相关配置"。规则：把"本会话读过/写过的路径集合"作为**系统侧保留字段**直接注入摘要，不由模型决定要不要写。
- **★为什么必须是系统注入**：路径是**可执行事实**（下一步要改哪个文件、回滚要动哪几个），一句模糊描述就让人重新翻日志；而模型的摘要目标是"讲清楚"，不是"留住坐标"。
- **★要有溢出策略，不是无限长**：清单过长时按"最近改动 > 只读 > 早期"截断，并明确写出"已省略 N 条"——**省略要可见**，否则读者以为这就是全部。
- **★同一条纪律可推广**：凡是"后续动作要精确依赖"的字段（路径、ID、URL、命令、阈值）都属于强制保留项；"理解、意图、结论"才交给模型自由压缩。
- **提升层**：工作流（压缩保留字段清单）／可复用 Skill（硬事实 vs 叙述的分层）。触发词：文件路径清单、压缩后遗忘、模型漏写、强制保留字段、省略要可见、hard facts in summary。

## r1516C-1 · 溢出判定用"实测复用"而不是每轮重估：模型路由与固定前缀不变才可复用，变一个字就重测（来源：docs.openclaw.ai `releases/2026.12.2`（35,302 字符），2026-12-22 r1516C 实拉；逐串命中 `Prevents false context-overflow errors and unnecessary compaction at the start of a turn by reusing the last measured request size when the session keeps the same model route and pinned prompt prefix`）

- **★每轮重新估"这个请求有多大"会误判**：估算一偏，就出现**假溢出**（明明放得下却去压缩）和**无谓压缩**（把可用历史压掉、丢事实、还可能引来重试）。官方做法是：同一会话里**复用上一次的实测请求大小**作为本回合判定基准。
- **★复用只有两个前提，缺一即重测（硬条件，不是建议）**：① **模型路由不变**（同一模型、同一端点）；② **固定前缀不变**（system prompt / 工具定义 / pinned prefix 一字不改）。改配置、换模型、动一个空格 → 前缀哈希变化 → 立刻失效重测。
- **★用哈希判"前缀有没有变"，不要用"我觉得没改"**：把固定部分的规范化文本取哈希存进会话状态，每回合比对；哈希一致才允许复用测量值。
- **★代价不对称，所以宁多重测**：误判溢出 → 无谓压缩（丢事实 + 可能重跑）；漏判溢出 → 请求失败后补救。省一次测量的收益远小于误判损失 → **条件不满足就老老实实测一次**。
- **提升层**：工作流（判定基准的复用条件）／工具（前缀哈希 + 测量值缓存）。触发词：假溢出、无谓压缩、复用实测、请求大小、pinned prompt、前缀哈希、测量失效。

## r1516C-2 · 压缩的不可压集合与顺序：待处理输入不许丢、固定提示不许压，压完仍超要显式失败（来源：docs.openclaw.ai `releases/2026.12.2`，2026-12-22 r1516C 实拉；逐串命中 `Lets long chats resume on models with small context windows when conversation history pushes the request over the limit by summarizing more of the older conversation without dropping the pending message` / `Recovery can still fail if the fixed prompt or pending input leaves too little room`）

- **★先划"不可压集合"，再谈压多少**：① **本次待处理的那条输入**（用户刚提交的消息/待执行指令）——压掉它等于换了任务；② **固定提示词与工具定义**——压了就是改契约。可压的只有"更早的对话历史"。
- **★顺序写死成一条链**：压最老的历史 → 仍超 → 继续多压历史（可多轮）→ 仍超 → **显式失败**。不许为了"让请求发出去"而截断 pending 输入或掐掉工具定义。
- **★失败必须报"是谁占满了"**：区分"固定开销本身已超限"（换模型/缩工具）与"待处理输入本身太大"（拆分输入），否则用户只会无脑重试同一句。
- **★判据**：压缩前后各记一份账 `{fixed_tokens, pending_tokens, history_tokens, budget}`；只要 `fixed+pending > budget`，压缩就是白做，应当直接报错而不是压缩历史浪费一轮。
- **提升层**：工作流（压缩顺序与失败分支）／可复用 Skill（上下文预算四分量账本）。触发词：不可压集合、pending 不许丢、固定提示超限、压完仍超、预算四分量、显式失败。

## r1519A-3 · harness 横向比要双轴：分数与输入 token 一起报，省 token 不等于更强（来源：同上 `a-better-harness-can-unlock-smaller-models`，2026-12-22 r1519A 实拉；逐串命中 `within 0.79 percentage points of Prime Agent, while using 54% fewer input tokens (8.06 million versus 17.48 million)` / `OpenCode used fewer tokens at 6.38 million, but scored 75.40%` / `Token volume alone did not explain performance` / `Harness design changed how productively each model used its context`）

- **★单看 token 会把"省"当成"好"**：同模型下 8.06M 输入 token 拿 84.13%、17.48M 拿 84.92%（差 0.79pp）；但 6.38M 的 OpenCode 只有 75.40%——最省的那个最差。
- **判据**：比两版 harness／两版提示，至少并排报"分数 + 输入 token"两列（更好：每百万输入 token 的通过率）；只报一列等于没比。
- **解释**：差别不在用量而在**上下文的生产率**——同样一段历史，有的 harness 把它变成可执行状态，有的只是堆着占位。
- **提升层**：工作流（对比实验的报告口径）／工具（token 计量与分数同表）。

## r1520C-1 · 成本按"每成功任务"记，不按 token 账单：分子含全部失败与返工，分母只算达标产物

- **来源**：Dify《Beyond the Token Bill: Tracking Real AI Agent Costs and Value》`https://dify.ai/blog/beyond-the-token-bill-tracking-real-ai-agent-costs-and-value`（121,398 B，2026-12-22 r1520C 实拉；逐串命中 `Cost per successful task = Total cost of all attempts ÷ Number of successful tasks` / `the numerator includes the cost of every attempt within a defined task cohort, including failed runs, retries, and required human review` / `the denominator counts only the tasks that meet an agreed business standard` / `a workflow can be marked as successful while still producing an inaccurate or unusable answer` / `Switching to a lower-priced model ... if that cheaper model triggers repeated retries ... your total cost per completed task actually goes up` / `label it estimated model cost per successful task`）
- **★口径公式**：`每成功任务成本 = 该任务群全部尝试的总成本 ÷ 达标任务数`。分子含失败运行、重试、必要的人工复核；分母只数符合事先约定标准的任务（如"审批通过的记账条目""已解决的工单"）。
- **★"运行成功"不等于"结果可用"**：工作流可以状态成功、却给出不可用的答案；按 run 计成本会把这类"成功但白干"算成高效。
- **★换便宜模型可能更贵**：单价降了，但重试变多、参数传错、人工重写增加，**每成功任务成本反而上升**。→ 判据：比较模型/方案只能用每成功任务成本，不能用单价或 token 单价。
- **★口径必须标注范围**：只算模型估算成本 ⇒ 写 `estimated model cost per successful task`；把基建与人力也算进去 ⇒ 另标一档。混着比，等于把成本从 token 转移到人身上还说降本。
- **★同群同时段同范围才可比**：任务群、时间窗、成本范围三者任一不同，比较无效。
- **判据**：报"降本"时必须同时给分子分母（尝试总成本、达标任务数）；只给总 token 或月账单的降本结论不成立。
- **提升层**：工作流（成本核算口径）／可复用 Skill（降本验收模板）。触发词：每成功任务成本、cost per successful task、失败重试成本、人工复核成本。

## r1522C-3 · 定时任务的固定开销与"run 间隔"绑死：两次 run 间隔超过缓存 TTL，每轮都要重写一遍前缀缓存（来源：同上 WaytoAGI 常驻 Agent 架构分析 1.2 关键数字表（747,605 B，2026-12-22 r1522C 实拉；逐串命中 `5 分钟 / 1 小时 prompt cache 的两档 TTL` / `两次 run 间隔超过 TTL 时，固定开销要重新写缓存` / `memory store 单条上限 100 KB、每个 store 1 万条、每个 session 最多挂 8 个` / `scheduled deployment 实际触发时间抖动 15%（5 秒–9 分钟）`）；与 §r1522B-2（节点级最小重跑）非同轴）

- **★排期节奏要和缓存 TTL 对齐**：前缀缓存有 5 分钟与 1 小时两档；**间隔一旦超过 TTL，下一轮就得把整段固定前缀重新写一次**。→ 判据：每小时一次的任务，配 5 分钟 TTL 等于每轮全额付费；要么把间隔压进 TTL，要么选 1 小时档，要么把固定前缀缩到最小。
- **★"固定开销"要单独记账**：长系统提示、工具清单、知识库前缀这类每轮都发的内容，是缓存的成本项而非内容项。→ 判据：优化 token 时先看"每轮不变的那部分"占多少；它越大，缓存失效一次的代价越高。
- **★排期抖动是常态，别把精确时刻写进逻辑**：定时触发的实际时间存在约 15% 的抖动（实测区间 5 秒–9 分钟）。→ 判据：任务里写"必须 09:00:00 整点取数"必然偶发失败；改成"取最近一个已完成的时间窗"。
- **★记忆仓也有硬上限，超了要分段**：单条 100 KB、每仓 1 万条、每会话最多挂 8 个仓。→ 判据：把长文整段塞进一条记忆会直接撞上限；按主题分仓、单条写要点，才是可持续的用法。
- **提升层**：工具（缓存档位与间隔设计）／工作流（排期与抖动容忍）／可复用 Skill（定时任务成本自查三问：间隔 vs TTL、固定前缀多大、时间窗是否依赖精确时刻）。触发词：prompt cache TTL、5 分钟、1 小时、固定开销重写、排期抖动、15%、记忆仓上限 100 KB。

## r1523A-3 · 工具结果清理的四条硬约束：不能直接删节点、关键工具要白名单、保护窗要盖住并行返回、已清 ID 必须持久化（来源：WaytoAGI 知识库《Agent 上下文工程指南》`https://www.waytoagi.com/kb/ai-agents/agent-context-engineering-guide`（431,916 B 原始页，2026-12-22 r1523A 实拉；逐串命中 `主流模型接口严格要求每一条 tool_use 后面必须紧跟对应的 tool_result，删掉节点会当场触发协议配对报错` / `只在每次发送推理请求前动态投影出一份瘦身视图，把过期 tool_result 的正文原位替换成 [cleared] 占位符，同时保留原本的 tool_use 调用参数留痕` / `负责加载项目背景的 memory 工具一旦被当作普通旧输出替换成 [cleared]，Agent 刚读进窗口的关键上下文就会瞬间消失，必须加入白名单永久豁免` / `超过了 keep = 3 的保护窗，引擎也必须强制护住最后一条消息里刚刚返回的全部 tool_result` / `把已清理过的工具 ID 持久记下来` / `一轮清、一轮复生` 的缓存抖动 / `clear_thinking → clear_tool_uses → compact` 从轻到重 / `compaction 锚点只活在当前会话的内存里` / `把触发水位抬高到显著大于单批最大工作集`）；全库 `[cleared]` 0 · `clear_threshold` 0 · `keep = 3` 0）

- **★不能删节点，只能"投影"**：tool_use 与 tool_result 必须成对出现，直接删历史元素会触发协议配对报错。正确做法是**本地保留完整对话，发请求前投影一份瘦身视图**，把过期 tool_result 正文原位替换成占位符（如 `[cleared]`），但**保留 tool_use 的调用参数留痕**——让模型记得"这份文件已经读过"，避免重复调用。
- **★白名单豁免**：加载项目背景/记忆的工具输出不能被清，否则刚进窗口的关键上下文瞬间消失。→ 判据：清理规则必须按"工具语义"分类，而不是按"新旧"一刀切。
- **★保护窗要覆盖"最后一条消息里的全部并行返回"**：并行调 4 个工具、keep 只有 3 时，仍要强制护住最新那条消息里所有 tool_result，保证模型至少完整看过一次。
- **★清理状态必须持久化，否则"一轮清、一轮复生"**：第 7 轮清理后窗口回落，第 8 轮若只看水位不清理、又从本地存档发原文，旧的大段工具结果会"复活"，把刚写热的缓存再打碎。→ 判据：记住已清过的工具 ID，此后按 ID 跳过，而不是每次重新判断。
- **★双闸门：水位只是进入评估区，收益阈值才决定动手**：`trigger`（触发水位）+ `clear_threshold`（最小清理收益）；只按水位清会在每一两轮掀翻前缀缓存，重算成本远高于省下的输入费。
- **★清理顺序从轻到重**：先清旧思考块（`clear_thinking`）→ 再清旧工具正文（`clear_tool_uses`）→ 最后才做全局语义压缩（`compact`）。能靠零模型调用、无信息损耗的清理压回安全区，就不要触发昂贵且有损的压缩。
- **提升层**：工具（投影视图与清理状态）／工作流（双闸门与清理顺序）／可复用 Skill（清理规则四查）。触发词：tool_result 配对、[cleared]、投影视图、白名单豁免、keep 保护窗、并行返回、clear_threshold、clear_thinking、一轮清一轮复生。

## r1523C-4 · 换执行体（换 harness/换模型）要按"原生会话 ID + 进度游标"增量续接，别开会话重放历史（来源：同上《如何从零构建多智能体编排器》`https://www.waytoagi.com/kb/ai-agents/build-multi-agent-orchestrator`，2026-12-22 r1523C 实拉；逐串命中 `第 6 轮最朴素的做法是打开一个新的 Codex 会话，从头重放第 1–5 轮` / `Codex 在第 1–3 轮建立的提示词缓存被完全失效，于是你要再次支付完整的 token 成本` / `更糟的是，Codex 在第 1–3 轮通过工具调用查看过的所有文件内容都没了。它必须把整个代码库重新读一遍` / `记录每个底层 harness 的原生会话 ID（Codex、Claude Code 等），并配有一个游标，标记已同步到该会话的最后一轮` / `发现 Codex 的原生会话已经同步到第 3 轮，于是意识到只缺第 4、5 轮。因此它复用原本的 Codex 原生会话，把缺失的两轮作为增量追加进去` / `要留意提示词缓存的 TTL（通常为几分钟到一小时，取决于服务商）`）

- **★同一个任务里交替用不同执行体时，天真的做法是"新会话重放历史"**，代价两笔：前缀缓存全部作废（整段历史按新输入重算），以及此前工具读过的文件内容全部消失（要重读整个仓库）。
- **★正确做法：记 (harness, 原生会话 ID, 已同步到第 N 轮的游标)**。切回某个 harness 时查表 → 它同步到第 3 轮 → 只把第 4–5 轮作为增量追加进原会话，复用其缓存与工具记忆。
- **★必须看缓存 TTL**：通常几分钟到一小时，超时后续接等于重新冷启动，此时"续接"与"重放"成本接近，应直接开新会话并只带上必要落盘产物。
- **★判据（要不要续接）**：距上次该 harness 活跃 ≤ TTL 且有落盘进度 → 增量续接；否则 → 新会话 + 读进度文件，不重放对话。
- **★提升层**：工作流（跨执行体交接）／可复用 Skill（会话-游标登记表）。触发词：原生会话 ID、进度游标、增量续接、缓存 TTL、重放历史、重读仓库。

## r1524A-3 · 压缩之前先把进度写成"结构化笔记"：跨窗口的连贯性靠 NOTES 而不是靠摘要（来源：WaytoAGI 转载 Anthropic《Effective context engineering for AI agents》`https://www.waytoagi.com/kb/ai-agents/effective-context-engineering-ai-agents`（2026-12-22 r1524A 实拉；逐串命中 `结构化笔记，或称智能体记忆，是一种让智能体定期将笔记持久化到上下文窗口之外的内存中的技术。这些笔记会在之后的某个时间点被重新拉回上下文窗口` / `就像 Claude Code 创建待办清单，或者你的自定义智能体维护一个 NOTES.md 文件` / `跟踪诸如"在过去 1,234 步中我一直在 1 号道路训练我的 Pokémon，皮卡丘已升了 8 级，目标是 10 级"这样的目标` / `在没有任何关于记忆结构的提示下，它会绘制已探索区域的地图，记住自己解锁了哪些关键成就，并维护战斗策略的战略笔记` / `在上下文重置后，智能体会读取自己的笔记，继续长达数小时训练序列或地牢探索` / `先从最大化召回率入手……再通过消除多余内容来迭代提升精确率`）；全库 `结构化笔记` 0 · `NOTES.md` 仅 2 处泛提，与 §r1523A-3（工具结果清理）分工：那条管"删什么"，本条管"删之前先把什么落盘"）

- **★笔记的内容形态**：不是"总结一下进度"，而是**可续跑的计数与目标**（"过去 1,234 步在 1 号路训练、皮卡丘 8 级、目标 10 级"）、**已探索边界**（地图）、**已解锁成就**、**策略结论**（哪种打法对哪类对手有效）。→ 判据：笔记读回来能直接决定"下一步做什么"，才算合格；"已做很多工作"这种概括等于没写。
- **★写笔记的时机**：定期写、且在**压缩/重置之前**写。→ 判据：等压缩触发才想起来记，关键细节已经进摘要器了。
- **★压缩提示词的调优顺序**：**先最大化召回**（能抓到的相关信息尽量都抓到），**再迭代精确率**（删冗余）。→ 先压精确会把"当时看不出重要、后面才关键"的细节永久丢掉，且无从发现。
- **★最安全、最轻的压缩是先清工具结果**，而不是先动决策与结论——工具原文在历史深处重复出现的价值最低。
- **提升层**：工作流（长任务连贯性）／可复用 Skill（NOTES 模板：计数/目标/边界/成就/策略）。触发词：结构化笔记、NOTES.md、跨上下文重置、续跑计数、先召回后精确、定期落盘。

## r1526B-2 · 用量事件是"单次请求快照"不是增量：覆盖不求和、缺失≠0、未定价≠0、partial 不可计价（来源：GitHub `1jehuang/jcode`·`docs/HARNESS.md`「Reading bridge usage events」，SHA `2933e0a5e464319b7811ec21697e33378cb80dcf`，2026-12-22 r1526B 经 GitHub MCP 重新实拉；逐串命中 `token_usage is a snapshot of the latest provider request, not a delta or a running turn total` / `Replace live counters rather than summing events: providers may revise their counts while streaming` / `Cache counters are provider-specific. OpenAI includes cache reads in input, while Anthropic reports reads and writes separately` / `Do not add those counts to the write total` / `Missing counters are unknown, not zero` / `An absent price is not zero` / `{"status":"partial"} means the snapshot is incomplete or ambiguous` / `Do not price them` / `prompt_tokens is the full prompt for this request, including reads and writes exactly once` / `Each requires complete, non-overflowing coverage of its metric across all recorded assistant rounds`）

- **★快照用"覆盖"不用"累加"**：一个回合里多次请求各发一条 `token_usage`，UI 必须**覆盖**当前显示值；把事件当增量相加，价格与 token 会按请求数翻倍。原文点名"provider 在流式过程中会修正计数"，所以旧值本来就会被改写。
- **★缓存口径按 provider 分叉，不能合并计算**：OpenAI 把 cache read 算进 `input`，Anthropic 单列 reads/writes；`cache_write_ttls` 把写入拆成 5 分钟/1 小时两档，且**不能把这些再计入写入总量**。判据：跨 provider 汇总前先问"这一项是否已被包含在上一层"。
- **★三种"没有值"要分开**：缺字段＝未知（不是 0）；`unpriced`＝provider 没给可用价（不是 0）；`partial`＝快照不完整（含零占位，**禁止定价**）。把"未知"当 0，会把成本报表做平。
- **★总量要求"完整覆盖"才成立**：历史里的 turn 总计要求该指标在所有助手回合上完整且不溢出；远程 agent 只报最后一轮，所以那一轮可以计价但**整回合总量缺失**。判据：总额缺失时输出"未覆盖"而不是把已覆盖部分当总额。
- **★优先用 `prompt_tokens` 而不是从模型名反推计费路径**：它是本次请求的完整提示（读+写各算一次）；靠模型名猜"是否走缓存"是最常见的错账来源。
- **判重**：与 `ci-context` 既有条（压缩/预算/缓存命中率）不同轴——那条管"怎么省"，本条管**计量事件的读法**；全库 `token_usage` 0、`unpriced` 0、`cache_write_ttls` 0。
- **提升层**：工具（用量面板/成本核算口径）／工作流（跨 provider 汇总纪律）。触发词：token_usage snapshot、replace not sum、unknown≠zero、unpriced、partial、cache_read in input、prompt_tokens。

## r1527A-2 · 用量报表的会计口径：provider 端点直读不估算、超时即 partial、fork 只计自身

- **账单只认 provider 端点，绝不本地推算**：`It never estimates provider billing. Session token counts and estimated costs are separate and come from your local session logs`；provider 用量缓存 60 秒，可调。
- **报表有硬超时**：最多等 10 秒，超时后标 partial ——`Partial totals are not complete billing totals`；正确做法是缩小日期范围或只选单个会话重跑，而不是拿 partial 当账单。
- **归属按会话创建者**：`groups usage by session creator, not by turn participant or provider account`；没记录创建者的会话单列为一行，别硬塞给某个账号。
- **哪些回合不算**：中止/回退/放弃的回合在移出 transcript 后不计；fork 会话**只计自身回合**（`On SQLite, a forked session counts only its own turns`，旧版本会把复制过来的历史重算一遍，升级后首次全量刷新修一次）；删除与冷存会话保留已计总数。
- **三种"零"要分开**：`unpriced` 是没有已知价格（记录到的 0 成本仍显示 0）、`no summary yet` 是还没有汇总、`unavailable` 是等不到汇总；把三者混成一个 0 就是算错账。
- **降级不重算**：`If you downgrade and an older version counts copied history again, upgrading again does not repeat the repair`。

来源：docs.openclaw.ai《Usage tracking》`https://docs.openclaw.ai/concepts/usage-tracking`（306,646 B，2026-12-22 r1527A 实拉）。

## r1527B-2 · 上下文上限是"压缩预算"不是发送上限：有效值取 min(模型窗, 会话上限)

- **有效预算 = min(模型上下文窗, 会话上限)**：没有会话上限时用全局 `max_context_tokens` 顶上；全局 `0` 表示按模型窗不设限；会话覆盖可升可降但**永不超过模型窗**；传 `0`/`null` 清回全局默认。
- **上限是压缩预算，不是出站 token 硬限**（`The ceiling is a compaction budget, not an exact outbound token limit`）；要真的压一次得显式调 `compact`。
- **降上限不打断在跑的回合**：`Lowering the ceiling does not interrupt the active request or immediately rewrite the transcript`，新阈值对后续请求生效；运行中改上限会等会话锁但不阻塞连接的读请求。
- **覆盖随会话持久化**：存进会话、重启恢复；老会话没这个字段就继承全局；换模型只重算预算、不丢覆盖。fork/transfer 子会话拿独立副本。
- **渲染上下文表要用 `effective_budget`**：live `token_usage` 事件带这个字段，`allowing clients to render a context meter without treating the model's full window as the active compaction budget` —— 把满窗当预算会误报"还剩很多"。

来源：GitHub `1jehuang/jcode`·`docs/HARNESS.md`（SHA `2933e0a5e464319b7811ec21697e33378cb80dcf`，2026-12-22 r1527B 经 GitHub MCP 实拉）。

## r1528A-1 · 裁剪投影的持久化与边界（在 §r1083B 双门控之上只补增量）

前置：门控水位、`clear_at_least`、保住最近 3 个工具调用、先清后压、deny 名单已在 §r1083B 写清，不重复。本条只补它没写的三件"边界事"：

- **★超长结果不是删、是掐两头留中间窗口**：`results over 4,000 characters keep their first and last 1,500 characters`。→ 判据：几千字符的结果整条清掉，省下的 token 抵不上一次缓存重写；留首尾才能保住结论与报错行。
- **★投影要能跨重启回放，且增量有封顶**：改动按增量记录，`a full checkpoint after at most 31 deltas or before accumulated delta payload reaches 64 KiB` 就压成一次全量检查点；重启/换运行时回放到最近的检查点。跨这种格式变更回滚时要先备份（`preserve a backup when rolling back across this format change`），老运行时读不了"最后一个全量检查点之后的增量"。→ 判据：只写"投影存在内存里"的方案，重启后要么重建要么失效。
- **★图片块不参与裁剪，别用标记替换已发出的图**：`Replacing an already-sent image with a cleanup marker changes the prompt prefix and discards the provider's cached context`；旧图由压缩/历史窗口负责。另两条硬线：最近 3 个 **assistant 回合**整段不剪、会话首条用户消息之前不剪（保 bootstrap 上下文）。→ 判据：图与"开场读进来的背景"是裁剪的两块禁区，动了就丢缓存或丢前提。

来源：docs.openclaw.ai `concepts/session-pruning`（252,985 B，2026-12-22 r1528A 重拉，以上英文串逐字命中）。

## r1528A-2 · 压缩的三处止损与告警（在 §r1503B-1 十段检查点之上只补增量）

前置：十段结构、`(none)`、6,000 预算、1.5 倍重写、消息编号引用、20k 原样尾段已在 §r1503B-1，不重复。本条只补"什么时候压、压不动怎么办、压残了怎么告警"：

- **★触发线是两条取小**：`min(窗口 85%, 窗口 − 输出预留)`；历史侧还有一道 `80% of its 16 MiB or 10,000-entry load limit` 的装载上限，用**存下来的会话**算而不是只看给模型看的那份。指令与工具本身占满时，缩短对话救不了——别把"压不动"误判成"压得不够"。
- **★超限只压一次、只重试一次**：provider 报 too large 时压一次重发一次，第二次还失败就报错，不做第三轮。失败要么报 provider 错误、要么报 context limit；**重开会话修不了 provider 侧错误**（如余额不足），别用"新建会话"当万能解。
- **★压残必须显式告警，三种都算降级**：缺标题/引用不存在的消息/为塞进预算丢过老消息 → 一定发警告，老历史缺失时明确说"保存的历史没被删，请重发关键细节"。判据：静默产出一份看着完整的摘要，比报错更危险。
- **★原请求本身太大时的降级顺序是固定的**：图片换占位 → 压最老的工具结果 → 大参数换占位 → 才考虑丢更老消息；**存下来的会话保留完整参数**。摘要请求也各只给一次重写机会，且每次都要记用量回执（只进账本，不进模型上下文）。
- **★冷回来的两条路**：末次请求 ≥150,000 token 且缓存还热 → 空闲期预写检查点；缓存已冷且没有就绪检查点 → 用"有界回看"（只在能砍掉 ≥15% 历史时才用），不压也不重放全量。

来源：docs.openclaw.ai `concepts/compaction`（267,901 B，2026-12-22 r1528A 重拉，以上英文串逐字命中）。

## r1529A-1 · 工具结果折叠的三条铁律：只改 content、折一次就冻住字节、别把预算数字写进消息（承接 §r1488A-2 四钩契约，只补工具循环这一段）

- **允许折叠的范围窄到只有"当前轮工具结果的 content"**：引擎开 `info.activeTurnProjection: "tool-results"` 后，`assemble()` 收到"历史 + 当前轮"，预算覆盖整个返回视图；返回时当前轮必须**放在最后且顺序不变**，且**只能替换它工具结果的 `content`**——任何其他改动都会被拒，该请求改为"未装配发送 + 一条警告"（`Any other change is refused, and that request is sent unassembled with a warning`）。→ 判据：想顺手改一条 assistant 消息或调顺序，等于让这一轮白折叠。
- **每条结果只折一次，之后必须返回同样的字节**：`Fold each result once and return the same bytes afterward. Changing output that an earlier request carried rewrites the cached prompt prefix.` → 判据：同一份工具输出在两轮里折出不同摘要 = 缓存前缀被重写，省钱变费钱；要改就新起会话，别在旧前缀上动刀。
- **预算/计数类数字不许进消息正文**：`Do not put budget numbers into the messages, or each request breaks the provider prompt cache.`（`tokenBudget` 一次轮内每次请求都可能变）。→ 判据：把"已用 3,120 / 8,000 token"写进可见文本，就等于每轮主动作废缓存。
- **`ownsCompaction: false` 不等于回落到内置压缩**：此时 `/compact` 与溢出恢复仍会调你的 `compact()`，写个空实现会把这两条通道废掉（官方原话 `A no-op compact() is unsafe for a non-owning engine`）。要么自己实现并置 `ownsCompaction: true`，要么在 `compact()` 里 `delegateCompactionToRuntime(...)`。
- **压不动要认账**：`budget.compactionDeclined` 表示本轮早先请求的压缩什么也没压掉，此后本轮忽略 `requestCompaction`；未执行的请求要在每次 assembly 继续带 flag 直到 `compact()` 真跑（pre-turn assembly 不看该 flag）。
- 与 §r1528A-2 分工：那条管"什么时候压、压不动怎么告警"，本条管"工具结果这一层怎么折才不毁缓存"。

## r1530A-1 · 回到某条消息要把"三元组"给全：锚点读不传偏移、找不到就给空不给最新尾部、会话身份对不上直接拒 · 来源：concepts/session-search，r1530 实拉

- **★检索结果不是"能打开"，是"能原样回到那一段"**：一次检索命中要同时拿到 `sessionKey` + `messageId` + `sessionId` 三样，缺一不可地一起交给历史读取接口；只拿 key 打开的是"该会话最新尾部"，不是命中的那一句。判据：**搜索结果里必须带定位三元组**，只返回文本摘录的检索等于让模型凭记忆复述。
- **★锚点读与分页读是两种调用，不许混参数**：用锚点定位时不传 `offset`；锚点读用 `limit` 控制前后各取多少条。判据：**"锚点 + 偏移"意味着两个坐标系叠加**，实现里必然出现"从锚点往前数 N 条遇到文件头"这类错位。
- **★找不到就给空，不许回落成最新尾部**：消息不存在、或不在当前会话路径上，返回空历史；`sessionId` 不属于该 `sessionKey` 直接拒绝。判据：**"找不到就拿最新的顶上"是静默错位**——模型会拿另一段对话当证据往下推，而且完全看不出来。
- **★方向游标要能跨过大消息，且不许谎报到底**：相邻消息很长时，游标继续推进而不是跳过它、也不提前报"没有更多历史"；反过来，为了守住源字节上限可以少返回几条。判据：**"少了"和"到底了"是两件事**，前者要能被继续翻页纠正，后者一错就是永久截断。
- **提升层**：工具（检索结果的定位契约）/ 工作流（检索→回填上下文）。触发词：sessionKey messageId sessionId、omit offset with an anchor、empty history not newest tail、sessionId not belong、false end of history、byte limit fewer messages。

## r1536A-2 · 停止、重置、删除、压缩是四件不同的事：按"活动轮 / 等待队列 / 子代理"三列分别生效，且都要等 15 秒写完（来源：docs.openclaw.ai `concepts/session-controller.md`，5,703 B，2026-12-22 r1536A 实拉；逐串命中 `A session runs one turn at a time` / `chat.abort without a run ID` / `sessions.abort with only a session key` / `Kept, unless you pass clearQueued: true` / `Abort with one run ID` / `Only that message is canceled, if it is queued` / `These actions wait up to 15 seconds for the active turn to finish its writes` / `did not settle before <action> preemption timed out` / `Waiting for capacity, an approval, an answer from you, or a tool with its own deadline does not count as being stuck` / `the session reports that it is blocked and accepts no new turn` / `A stopped reply keeps the text it had already streamed` / `A run that is already finishing can no longer be canceled`）

- **★同一个"停"在三种粒度上不是一回事**：渠道内 `/stop` = 停活动轮 + **取消全部等待消息** + 停子代理；`chat.abort` 不带 run ID = 同上；`sessions.abort` 只给会话 key = 停活动轮、**保留队列**（除非显式 `clearQueued: true`）、停全部子代理；带单个 run ID = 只停那一轮、只取消那**一条**排队消息。
- **★"压缩"不是"重置"**：`/compact` 只停活动轮（能停才停），**队列与子代理都保留**；`/reset`（`/new`、自动重置）连队列一起取消；`sessions.delete` 先停活动轮、再在活动轮之后停子代理。
- **★写不干净就别抢**：重置/删除/压缩都会**最多等 15 秒**让活动轮把写落完，超时报 `Session <key> did not settle before <action> preemption timed out`——先查会话状态再重试，别连点。
- **★"卡住"有定义**：等容量、等审批、等你回答、等一个自带超时的工具，都**不算**卡住；真无进展被停后若清理没做完，会话进入 blocked，**不再接受新轮**，只能另开会话或重启网关。
- **★停下来的回复保留已流出文本**，但网关若在停止后约 2 秒内被杀，这段可能丢；已在收尾的轮**无法**再取消，但会话级 stop 仍清队列、停子代理。
- **★子代理只停后台那批**：你单独开成一条聊天的子会话，要单独去停。失去 operator 权限时，只取消**该操作者**的等待消息，队列其余与子代理保留。
- **判据**：要"停当前这轮但留着后面排队的活"用 run ID 级 abort；要"连排队一起丢"才用会话级 stop 或 reset。别把 `/compact` 当重置用。
- **提升层**：工具（停止/重置的粒度选择）／工作流（15 秒 settle 与 blocked 的处置顺序）／可复用 Skill（三列语义对照表）。

## r1537A-1 · 发给模型的"历史"是每个 provider 前现场改写出的一份副本，不是存档本身：合成出来的工具结果只能当"结果未知"处理（来源：docs.openclaw.ai `reference/transcript-hygiene.md`（8,131 B，2026-12-22 r1537A 实拉）；逐串命中 `OpenClaw adjusts a copy of the history to meet those rules. The saved transcript does not change` / `Secrets are not masked in model context or saved transcripts` / `Tool arguments, tool results, and conversation text keep their content, including the text of .env files the agent reads` / `A result that was added this way means the outcome is unknown. The tool may have run. Check the current state before you repeat an action with side effects` / `Arguments over 1,048,576 characters are replaced with [Saved tool arguments omitted ...]` / `Past calls to a tool that is now disabled or removed stay in history. They do not make the tool available again` / `A turn with only reasoning is dropped when the output limit cut it off` / `A corrupt image is replaced with an omitted image payload note`；全库 `转录卫生` 0 · `1,048,576` 0 · `合成工具结果` 0）

- **改写发生在发送前、只改副本**：归档里的历史不动，模型看到的是按各 provider 规则重排过的视图。因此"模型看到的"和"存档里有的"必须分开判断，对不上不是 bug。
- **合成结果＝结果未知，不是结果失败**：配对修复时补出来的工具结果（缺结果、放错位置的结果都会触发）明确表示"这条调用可能真的跑过"。凡有副作用（写文件、发消息、调外部写接口）的动作，遇到合成结果必须先查现状，禁止直接重放——这一条与"断链重放"同源，只是触发点换成了协议配对。
- **脱敏只发生在日志与诊断导出**：模型上下文与归档里，工具参数、工具结果、读进来的 `.env` 原文都不打码。别把"脱敏"当成既定事实来做安全假设，敏感读取要靠"别读""别进上下文"，不靠"会被遮住"。
- **超限的参数被替换而不是被截断**：单条工具参数超过 1,048,576 字符，消息里换成 `[Saved tool arguments omitted ...]`，原参数仍在归档——模型侧看到的是"有此调用但参数不可见"，别据此推断参数为空。
- **工具下线不追溯**：历史里对已移除工具的调用保留原样，但它们不会让工具重新可用；只描述历史，不授予能力。
- **推理-only 轮与坏图都有固定处置**：被输出上限截断的纯推理轮直接丢弃；图片超尺寸按 `imageMaxDimensionPx`（默认 1200）缩放，损坏图替换为 `omitted image payload` 提示而保留同条消息其余文本。

## r1537C-2 · 工具结果是"窗口的 30% 或一张绝对字符表，取更小者"；长窗不是免费的，超过某个档位整单按高价计（来源：docs.openclaw.ai `reference/token-use.md`（9,718 B，2026-12-22 r1537C 实拉）；逐串命中 `A single tool result is limited to 30% of the context window` / `Below 100K tokens | 16000` / `100K tokens or more | 32000` / `200K tokens or more | 64000` / `memoryGetMaxChars` (default `12000`) / `skills.limits.maxSkillsPromptChars` | `18000` / `bootstrapMaxChars` | `20000` / `bootstrapTotalMaxChars` | `60000` / `a 1050000 token window, but OpenClaw uses 272000 by default` / `You can opt in to 922000 input tokens` / `OpenAI then charges a higher price for the whole request once input exceeds 272000 tokens` / `Context usage is the size of the latest request, not the total for the run` / `If a response is interrupted before the provider reports usage, its tokens and cost are unknown`；全库 `32000` 0 · `1,050,000` 0 · `272000` 0（`bootstrapMaxChars` 已有条，本条只补封顶与长窗计费））

- **单条工具结果双上限**：既是窗口的 **30%**，又受绝对表约束——窗口 <100K → 16,000 字符；≥100K → 32,000；≥200K → 64,000。取更小者。→ 判据：把窗口调大并不能让一次 `cat` 全量读进来，**读大文件要自己分段**，否则被静默截断还以为读全了。
- **另外两个隐藏闸门**：`memory_get` 默认 12,000 字符（按 agent 覆盖）；技能清单 `maxSkillsPromptChars` 默认 18,000——**技能写得越多，清单越先挤掉别人的描述**。系统提示词三档：单文件 20,000 / 全部工作区文件 60,000 / 技能清单 18,000，超了不报错只是被裁。
- **长窗是计费陷阱**：某些模型标称 1,050,000 窗口，默认只用 272,000；要开到 922,000 需显式 opt-in，而**一旦输入超过 272,000，provider 对整单按更高价计**，不是只对超出部分加价。→ 判据：想"开大窗省压缩"前先算整单价。
- **"上下文用量"是最近一次请求的体量，不是整轮累计**：一轮里几百次工具调用可以远超窗口大小。用累计口径读这个数会得出"窗口没满所以没花钱"的错误结论。
- **中断的请求成本是"未知"不是"零"**：provider 还没报用量就断了，`/status` 会清掉旧数字、成本汇总标为不完整——别把缺数当零填进预算表。

## r1539A-1 · 压缩失败要分"没压成"与"压坏了"：前者历史原样且仍计费，后者要一直挂着降级标记（来源：docs.openclaw.ai `concepts/compaction.md`（12,170 B，2026-12-22 r1539A 实拉）；逐串命中 `If that fails, **no checkpoint is written** and the history stays as it was. The turn continues if it still fits in the context window` / `A failed summary request still counts toward session usage and cost` / `Resetting the session does not fix a provider error` / `The Gateway log gets a \`Compaction checkpoint degraded\` warning with the session ID and the reason` / `\`/status\` shows \`🧹 Compactions: <count> · degraded history (details may be lost)\` until you start a new session` / `This applies when the last request had at least 150,000 tokens and the model supports keep-warm. Local models do not. It can add model charges even if you never return` / `When the history gets very large. The built-in runtime compacts at about 12.8 MiB or 8,000 entries` / `OpenClaw compacts and retries once. If that also fails, you get an error` / `If instructions and tools alone nearly fill the window, compaction cannot help` / `The whole compaction stops after ten times this` / `**Saved?** Yes (in session transcript)` / `No (in-memory only, per request)`）

- **★"压缩失败"有两种，处置完全不同**：请求失败 → **不写检查点、历史原样不动**，只要还装得下就继续跑；检查点写成了但内容降级（丢旧细节/丢标识符/丢待办）→ 历史已被替换，只能靠标记提醒你细节可能没了。→ 判据：报错文案要能区分这两类，否则用户会以为是同一种"压缩出错"。
- **★降级标记是"粘性"的，且只在三处露出**：网关日志一行 `Compaction checkpoint degraded`（带 session ID 与原因）、`/compact` 与 CLI 的回复里一条警告、`/status` 一直显示 `degraded history (details may be lost)` **直到开新会话**。→ 判据：降级不是一次性提示；判断"这次会话的上下文还能不能信"只看 `/status` 那一行，不看当时有没有弹过提示。
- **★失败也计费，而"重置会话"治不了 provider 故障**：摘要请求失败照样计入会话用量与成本；余额不足这类 provider 错误，重置会话后重试仍然失败——正确动作是修配额再在原会话重试，不是开新会话。
- **★压缩管"看得见的历史"，pruning 管"发出去的体积"，两者的持久性不同**：压缩**落盘进会话记录**（Canonical 历史保留、只改模型看到的部分），pruning 只裁旧工具结果、**仅在单次请求的内存里**、不写回。→ 判据：想"以后还能查回来"只能靠压缩+历史搜索；指望 pruning 保住证据是错的。
- **★三条触发线要分别记，混着记会误判"压得太频繁"**：① 请求前将满窗口（85%，或窗口减回复预留，取小）；② 历史过大（约 12.8 MiB 或 8,000 条）；③ 服务端直接以"太大"拒绝 → **压缩后重试一次**，再失败才报错。频繁触发通常说明窗口小或工具输出过大，解法是减工具/换窗口，不是调压缩阈值。
- **★空闲预压是"替可能不回来的人先花钱"**：只有上次请求 ≥150,000 token 且模型支持 keep-warm 才会预生成摘要，**本地模型不支持**；用户可能再也不回来，费用照样产生。→ 判据：本地/离线模型不用指望这条，长会话要主动 `/compact`。
- **★工具与指令本身吃满窗口时，压缩无解**：这时任何摘要都腾不出空间，唯一出路是减少工具面或换更大窗口——把它当成"压缩失败"会白折腾。
- **判重**：`defaults/wb-context-compressor` §r1503B-1 管**检查点内容规格**（十段、6k 预算、Done 先删、keepRecentTokens），本条管**失败与降级的判定、标记与计费**，重叠约 30%；全库 `degraded` 0 命中、`降级检查点` 0 命中。
- **提升层**：工作流（压缩事故处置顺序）/ 可复用 Skill（上下文健康判据）。触发词：no checkpoint is written、degraded history、Compaction checkpoint degraded、failed summary still billed、12.8 MiB、retries once、idle summary 150k、keep-warm。

## r1540C-2 · 分叉会话只分叉"对话"，不分叉工作区、也不回滚文件：分叉点与重试判据（来源：docs.openclaw.ai `tools/slash-commands`，28,524 B，2026-12-23 r1540C 实拉；逐串命中 `copies the current conversation into a new session` / `Fork from here on a message copies only the conversation before that message` / `A fork does not copy the workspace or undo changes to files` / `If a run is active, the fork ends at the last completed turn` / `check the thread list before you retry, because the new topic may exist` / `Thread bindings must be enabled and the bot needs Manage Topics`）

- **★分叉只复制"对话记录"，不复制工作区、也不撤销已发生的文件改动**：两个分支共享同一个磁盘状态。判据：**想"回到干净起点"必须自己处理文件**（另开工作副本/`git stash`/临时提交），指望分叉把文件回滚会把两条实验线搅在同一份工作区里。
- **★分叉点可以精确到某条消息**：`/fork [title]` 复制整段会话，单条消息上的 **Fork from here** 只复制该消息**之前**的对话。用法：沿着一条走错的思路，从**错误发生前最后一条消息**分叉，而不是从末尾分叉再手动删上下文。
- **★有运行中的 run 时分叉截止在"最后一个已完成回合"**：不会把半途的工具调用带过去。判据：**先看这段 run 到没到一个完整回合**，否则分叉出来的上下文缺后半段动作，接着干会重复执行。
- **★"分叉失败"不等于没建**：群组场景下 `/fork` 会在同一超级群新建 topic（需开 thread bindings 且机器人有 **Manage Topics**；私聊、频道直连 topic、无 topic 的群不支持），报错时**先查 topic 列表再重试**，否则会造出重复话题。
- **提升层**：工作流（实验分叉的落点与回滚边界）／可复用 Skill（分叉前检查清单）。触发词：/fork、Fork from here、不复制工作区、不回滚文件、最后一个已完成回合、先查 topic 列表。

## r1543C-1 · 云环境定义是"在机器上直接跑命令"，setup secret 只以占位符进命令、真值仅运行期对批准主机注入（来源：docs.openclaw.ai `gateway/cloud-workers/environment-file`，5,117 B，2026-12-23 实拉）
- **★不启容器，直接跑**：提交 `​.devcontainer/devcontainer.json` 后，Cloud 会话**在目标机器的工作区里以 worker 用户直接执行命令**，不创建容器；`image`/`build`/`dockerComposeFile`/`mounts`/`features`/`customizations` 等属性被忽略并给出提示。
- **★优先级四档，且"空文件也胜出、坏文件是错误"**：`.devcontainer/devcontainer.json` → 仓库根 `.devcontainer.json` → 可执行的 `.openclaw/worktree-setup.sh` → 内置 lockfile 探测；**devcontainer 文件即使没有命令也优先**；**无效文件直接报错，不回退**；**未提交的 recipe 不进共享快照**，且仓库 setup 需要管理员授权。
- **★四类命令各自决定"进不进快照"**：`onCreateCommand` 与 `updateContentCommand` 的结果**进快照**；`postCreateCommand` 与 `postStartCommand` **不进**（`postStartCommand` 才是起常驻服务的地方，快照只存文件不存进程）；同 commit 命中快照时前两条跳过，新 commit 只重跑 `updateContentCommand`；**会话被挂起后换新机器，后两条会重跑**；每条命令**必须可重复执行**；`remoteEnv` 覆盖 `containerEnv`、`null` 删除变量、**不支持变量替换**。
- **★setup secret 是三段式，仓库无权选密钥**：仓库只能在 `secrets` 里按名申请（≤16 个），**必须由 operator 先在 profile 的 `settings.setupSecrets` 映射同名，未映射就在命令运行前失败**；**命令里看到的是占位符**，真值只在**对已批准主机的 HTTPS 请求**期间注入，**常驻服务拿不到**；该能力还需 coordinator 侧租约、machine class 与 egress helper，缺一项 setup 失败。
- **★失败分类不同**：内置 lockfile 探测的安装失败 → 会话**照常启动但没有快照**；**自己声明的命令或 setup 脚本失败 → 直接停止派发**。
- **判重**：`setupSecrets`、占位符注入、四类命令与快照关系、空文件胜出/坏文件报错全库 0 命中；与既有"容器化搭建"条目分工：那条讲镜像，本条讲**无容器直跑时的秘密边界**。**提升层**：工具（环境定义与密钥注入）／工作流（幂等命令顺序）／可复用 Skill（凭据不进命令的最小暴露写法）。

## r1544C-3 · 非交互改配置有四类必须先停网关，改完结果不明要回读而不是重试（来源：docs.openclaw.ai `cli/config`，13,762 B，2026-12-23 实拉）
- **★写入路径取决于网关是否在跑**：`config set`／`patch`／`unset` 在本地网关运行时**把改动发给网关**，否则直接写文件；**期间配置被别处改动则拒绝写入**，要重跑；**结果不明就先 `config get` 回读再决定重试**（重试可能覆盖别人的改动）。
- **★四类改动必须先停网关**：`database.*`；需要留在文件里的 `null` 值；把转义的 `$${VAR}` 变成 `${VAR}` 引用；`agents.defaults.authInheritance` 或 `agents.defaults.sessionStore.agentId` **与 agent 或 `session.store` 改动同一条命令**做（也可拆成单独命令避免冲突）。
- **★部署系统托管配置就设只读**：在网关服务（或容器）与**每一个 CLI 进程**的环境里都设 `OPENCLAW_CONFIG_READONLY=1`，让所有入口都只读，避免某次 CLI 写入把编排系统的意图冲掉。
- **★写入前先空跑**：`--dry-run` 预演；结构化值用 `--strict-json`（拒绝非 JSON）与 `--merge`（合并而非整体替换）；密钥不写明文用 `--ref-provider/--ref-source/--ref-id` 写引用（配 `--dry-run` 先看落点）。
- **★`--section` 可重复**：`workspace`/`model`/`memory`/`web`/`gateway`/`daemon`/`channels`/`plugins`/`skills`/`health` 逐段引导，等价于只改这一段的交互式配置。
- **判重**：`OPENCLAW_CONFIG_READONLY`、`--strict-json`、`$${VAR}` 转义、四类须停网关改动全库 0 命中；与 r1541B-2（配置迁移四入口）分工：那条讲**谁有权迁移**，本条讲**非交互写入的冲突与只读护栏**。**提升层**：工具（config 子命令）／工作流（并发写入顺序）／可复用 Skill（"改配置的四步：空跑-写入-回读-必要时停服"）。

## r1545C-1 · 程序化改配置：`replacePaths` 是防截断阀，`UNAVAILABLE` 不许重发

来源：docs.openclaw.ai `gateway/configuration/config-rpc.md`（6,175 B，2026-12-23 r1545C 实拉）。

- **先查再改**：改字段前调 `config.schema.lookup` 拿该路径的文档与约束；`config.get` 读回被脱敏的配置与 `hash`。
- **四个写法的分工**：`config.patch` 是 JSON merge patch（对象合并、`null` 删除、数组替换）；`config.set` 只收 `raw` 与 `baseHash` 整体替换；`config.apply` 整体替换带完整选项；`update.run`/`update.status` 管升级（后者要 admin，可能带命令输出）。
- **数组收缩必须点名 `replacePaths`**：网关**拒绝**任何删除数组元素的 patch，除非该数组的精确路径出现在 `replacePaths` 里。这是防止"截断过的 `config.get` 结果"把 allowlist 或路由表整片抹掉。
  - 只认精确键（如 `agents.entries.main.skills`），**父路径与 `*` 不覆盖其下数组**；按 ID 合并的条目内数组用 `[]`（如 `models.providers.custom.models[].input`）。
  - 删对象要把其中**每个数组**都列上（空数组也算）；删数组只列它自己；删 agent 用 `agents.entries.<id>: null` 并同样列出其内数组。
- **`baseHash` 是并发闸**：配置文件已存在时必填，取自 `config.get` 的 `hash`；期间被别人改过就拒写。
- **读响应**：`changedPaths` 只给路径不给值，`[]` 表示什么都没变；`billingRouteWarnings` 在模型换了计费路由（如订阅转按量）时出现，**只提示不阻断**。
- **`UNAVAILABLE` 的真实含义是"可能已保存但未应用"**：**不要重发同一个 patch**（可能变成空操作且不会应用已保存配置）。正确顺序是 ① 看 `details.persistedConfig`，有就用其中的 `config` 与 `hash` 作为下一次写入基准；② 按错误里的恢复步骤走 `config.apply` 或重启网关；③ 重启后 `config.get` 比对 `appliedConfigHash` 与 `configRevisionHash` 是否一致。
- **限流与延迟**：`config.apply`/`config.patch`/`update.run` 每设备每 IP 60 秒 30 次；重启间隔至少 30 秒；`gateway.reload.mode: "off"` 时 CLI 改动会打印 `Restart the gateway to apply.`，也可能返回 `restartPending: true`。
- **判据**：程序化改配置写成"读 hash → 只发增量 patch → 声明 replacePaths → 按 `changedPaths` 与 hash 复验"，遇 `UNAVAILABLE` 只做恢复不重发。
- **提升层**：工具（RPC 契约与限流）/ 工作流（失败恢复顺序）/ 可复用 Skill（"改配置五步"模板）。

## r1546C-1 · 更新验收的结局分类：三种意图对应三种断言，容器要自验自己的进程（来源：docs.openclaw.ai `concepts/qa-e2e-automation/extending-the-stack`，5,944 字符，2026-12-23 r1546C 实拉；逐串命中 `QA Lab checks that the new build is really running. An accepted update.run is not enough` / `activation` / `preparation` / `rollback` / `Docker scenarios with an installed package must check their own running process` / `The live report fails when a session loses its whole prompt cache without a compaction, or when evidence is missing`。增量说明：`accepted update.run` 不等于生效已在 `wb-release-maintain` §r1511C-3 落地，本节只补结局分类、容器自验与失败判据）

- **★更新类任务先声明"这次要的是哪种结局"，否则断言写错方向**：`activation`＝必须落在新构建上；`preparation`＝只暂存、**旧版必须继续跑**；`rollback`＝新版被拒、**旧版必须继续跑**。默认全按 activation 断言，就会把正确的回滚判成失败、把"卡在旧版"判成通过。
- **★"装了包"的容器场景要自验自己进程里的版本**：宿主上 `package.json`/构建号不算证据，验的是容器内正在跑的进程。
- **★两类"缺证据"直接判失败**：整段提示缓存丢失却**没有发生压缩**；或任何一项证据缺失/非法。这种情况不许给"通过（未验证）"。
- **★门禁写法**：把"结局类型"作为显式字段写进验收清单（`expectedOutcome: activation|preparation|rollback`），没写就按 activation 处理并提示补写。
- **提升层**：工作流（结局分类）／可复用 Skill（"回执≠生效"的延伸：按意图验结局）。

## r1547C-1 · 重试的边界：只在"确定没发生"时重发，完成过的步骤不再跑（来源：docs.openclaw.ai `concepts/retry`，8,541 字符，2026-12-23 r1547C 实拉；逐串命中 `It avoids retries that could send a message twice or repeat a completed action` / `Each request ... is retried on its own. Completed steps of a longer flow are not repeated` / `New messages retry only on flood control (429), or when the request provably never started` / `After a reset, timeout, or lost response, OpenClaw does not resend, because that could post a duplicate` / `HTML or Markdown parse errors are not retried; the message is sent as plain text` / `Up to 15 retries` / `Up to 8 retries within 90 seconds` / `Billing, authentication, or refusal` `No retry` / `HTTP 400 or 422 with an empty body` `Not retried` / `retries stop once half of the run timeout is used` / `The agent is told to check any action whose outcome is unknown before it repeats it`）

- **★重试的第一原则是"不重复副作用"，不是"多试几次"**：每个请求各自重试，长流程里**已完成的步骤不重跑**；新消息只在**限流 429** 或**可证明请求从未开始**时重发；超时、重置、回包丢失**一律不重发**（会重复发帖）。编辑/删除这类可重复操作才允许对网络错误与 5xx 重试。
- **★重试次数按故障类型分档**（模型请求）：临时限流最多 15 次；组织级 TPM 限流 15 秒内 2 次后切换；其他临时故障 90 秒内最多 8 次（含请求耗时）；连接被拒/主机不存在最多 2 次后切备用；模型卡住 1 次后切备用；**账单、鉴权、拒答不重试**；**400/422 且空响应体不重试**。限流重试等待 1 秒起、上限 60 秒；其他故障上限 30 秒。
- **★给备用留时间**：有备用模型时，主模型的重试在**用掉一半运行超时**就停，把剩下的时间让给备用。
- **★可重试≠可安全重放**：重试从保存的 transcript 继续，**已完成的工具调用不再执行、未完成的工具调用绝不执行**，并明确要求代理**先核对"结果未知"的动作**再决定是否重做——这条比次数更重要。
- **★渠道侧：解析失败降级而不是重试**：HTML/Markdown 解析失败不重试，改发纯文本；重启后未确认的最终回复最多补发一次（渠道能判断送达就只补没到的），**可能重复也接受，但不重发媒体/按钮/工具发的消息**。
- **★常量不可配**：渠道发送 3 次尝试、抖动 10%、最小延迟 400/500ms、上限 30s（REST 5 分钟）是内置值，配置文件改不了；服务端给了更长的等待且超过上限就停止重试并报错。
- **提升层**：工具（重试分档参数）／工作流（幂等优先）／可复用 Skill（"不确定就不重发"检查表）。

## r1548B-2 · 重启的三个退出码：`2` 是"起来了但没就绪"，`--safe` 的 `0` 只代表"已请求"（来源：docs.openclaw.ai `cli/gateway/restart-and-supervision`，11,387 B，2026-12-23 r1548B 实拉；逐串命中 `0` / `still-starting` / `The new Gateway runs but is not ready yet` / `With --safe, exit code 0 means only that the restart was requested` / `It does not keep active replies running; use --safe` / `A --safe restart can also keep the old environment variables of the process` / `After 5 minutes it restarts anyway` / `On Windows it allows up to 90 minutes for large databases on slow disks` / `Cannot be combined with --safe or an external supervisor` / `A plain restart interrupts replies in progress`）

- **★三个退出码三件事**：`0`=新网关已就绪；`1`=重启失败或新网关停/健康检查不过；`2`=`still-starting`——**进程在跑但还没就绪**，要 `gateway status --deep` 再看。→ 判据：把 2 当失败去"再重启一次"，往往把正在启动的实例打断。
- **★`--safe` 的成功是"已受理"不是"已切换"**：`--safe` 让运行中的网关在活动工作结束后自重启，**最多等 5 分钟就强制重启**，命令在"请求已发出"时就返回，退出码 `0` 只代表请求成功；结果要用 `gateway status` 复核。
- **★两个容易踩的副作用**：`--wait` **不保活**正在进行的回复（要保活只能用 `--safe`），且与 `--safe`/`--force` 互斥；`--safe` 重启**会沿用进程的旧环境变量**——改了环境变量必须用普通重启。
- **★组合约束与平台差异**：`--force` 不能与 `--safe`/`--wait` 同用；`--preserve-definition`（不更新服务文件）不能与 `--safe` 或外部监督者同用；普通重启会中断进行中的回复（会话随后会恢复），命令最多等 5 分钟启动，**Windows 大库慢盘放宽到 90 分钟**。
- **判重**：`still-starting`、`keep the old environment variables`、`--preserve-definition` 全库 0 命中；与 r1547C-1 重试边界分工：那条讲**要不要重发**，本条讲**重启完成的判据与副作用**，重叠约 15%。
- **提升层**：工具（退出码与互斥参数）／工作流（改环境变量→普通重启；要保活→safe+status 复核）。

## r1548B-3 · 诊断包交给本地 agent 修：脱敏在前、权限不设限在后，非交互模式只给包不给手（来源：docs.openclaw.ai `cli/triage`，8,544 B，2026-12-23 r1548B 实拉；逐串命中 `Collect sanitized diagnostics and open a coding agent on this machine` / `triage starts the first coding agent it finds, without asking` / `The agent runs with your own account and its own permission settings, and it is asked to repair the installation without further prompts. Triage does not limit what it can do` / `it only saves the diagnostics and prints the commands to start an agent yourself` / `Starts in safe mode when supported: no custom hooks, plugins, skills, MCP servers, or project instructions` / `--no-export` / `With --run: 0 resolved, 2 out of time, 1 anything else` / `With an external agent, triage returns the agent's exit code`）

- **★"脱敏"只覆盖诊断包，不覆盖执行它的 agent**：包是 sanitized 的，但被拉起来的 coding agent **用你自己的账号、自己的权限设置**跑，且被要求**不再追问就修**——**triage 不限制它能做什么**。→ 判据：把这一步当"授权一次无监督修复"，不是在读一份报告。
- **★交互与非交互是两种模式，别在脚本里用错**：终端里会**自动启动它找到的第一个 agent 且不询问**；带 `--json`/`--non-interactive` 或没有终端时，**只存包并打印启动命令**，由人决定。
- **★agent 选择与安全档**：可 `--agent` 指定 agy/claude/codex/cursor/grok/kimi/muse/opencode/pi/qwen；**Claude Code 会以 safe mode 启动**——不加载自定义 hooks、插件、skills、MCP 服务与项目指令，避免"修机器时先执行了项目里的野指令"。
- **★退出码要分清谁在报**：用外部 agent 时返回**该 agent 自己的退出码**；`--run`（用自家模型跑一回合，不能与 `--json`/`--non-interactive`/`--agent` 同用）是 `0`=解决、`2`=超时、`1`=其他；agent 起不来或诊断包存不下也返回非零。
- **判重**：`sanitized diagnostics`、`safe mode`、`--no-export` 全库 0 命中；与 `wb-debug-loop` 的排障循环分工：那条讲**怎么定位**，本条讲**怎么把现场交出去**，重叠约 20%。
- **提升层**：工具（模式与退出码）／工作流（现场交接协议）／可复用 Skill（"交接三问"：包脱敏了吗、接手的有多大权限、失败由谁报码）。

## r1548C-2 · 重启后"续跑"是一次盲续：只发一条"查现状再继续"的消息，不重放步骤，已完成的动作可能被再做一次（来源：docs.openclaw.ai `gateway/restart-recovery`，15,572 B，2026-12-23 r1548C 实拉；逐串命中 `The agent does not replay its earlier steps, but it can repeat an action that had already finished` / `Check important external actions after a restart` / `Resumed work runs as the person who started it, with their current access` / `Three unclean starts within five minutes trip the crash-loop protection` / `Look for restart-resume in the logs` / `"Resumed" means the agent was asked to continue, not that it finished` / `resume deferred: agent database unavailable` / `OPENCLAW_GATEWAY_RESTART_RESUME_SCOPE` / `Pending approvals and browser connections are not restored` / `Background commands end` / `Results older than seven days are dropped without a notice` / `If the Gateway makes no progress for five minutes, it kills itself`）

- **★续跑 = 盲续，不是回放**：每条被打断的会话只收到**一条**"查当前状态再继续"的消息，**不重放步骤**，但**可能重复一个已经完成的动作**——所以重启后第一件事是核对**外部副作用**（发过的消息、提交、下单），不是让 agent 接着往下写。
- **★哪些活会没**：后台命令**直接结束**（会话收到通知）；待审批与浏览器连接**不恢复**；归档/删除的会话、请求者已失去权限的、未被接受的活都不续；子 agent 结果超过 **7 天**静默丢弃。
- **★崩溃与正常重启是两套语义**：崩溃/`SIGKILL` 后会**继续已接受但未完成的活**（先查文件和外部系统再动手）；**5 分钟内三次非正常启动**触发 crash-loop 保护，此时只发通知不续跑；正常 stop 的活仍会续。
- **★排障三件套**：日志找 `restart-resume`（resumed / skipped+原因 / parked），**"Resumed"只代表被要求继续、不代表跑完**；`resume deferred: agent database unavailable` 只影响那一个 agent；主线程 **5 分钟无进展会自杀**让服务管理器重启（调试器附加时不生效）。
- **★跨部署别串味**：每个部署给不同的 `OPENCLAW_GATEWAY_RESTART_RESUME_SCOPE` 令牌，网关只续**同令牌**下开始的活，其余结束并记日志——发布新版本时这是"别让上一版半成品接着跑"的开关。
- **判重**：`restart-resume`、`RESTART_RESUME_SCOPE`、`resume deferred` 全库 0；与 r1548B-2（重启退出码）分工：那条讲**命令怎么判断成功**，本条讲**重启后谁接着跑、跑成什么样**，重叠约 20%。
- **提升层**：工作流（重启前后的核对顺序）／可复用 Skill（"重启三查"：外部动作、后台命令、待审批）。

## r1548C-3 · doctor 是"会改东西"的自检：先只读 lint，再谈修复；它的迁移会动你的指令文件与插件配置（来源：docs.openclaw.ai `gateway/doctor/checks`，5,406 B，2026-12-23 r1548C 实拉；逐串命中 `To see findings without changing anything, use read-only lint mode` / `Moves a workspace TOOLS.md into the ## Tools section of AGENTS.md and archives the original` / `If the move would let more users read your notes, it keeps both files and warns` / `When plugins.enabled is false, it leaves plugin entries alone` / `Warns when plugins.allow blocks plugins that your tool policy needs` / `Warns when a SQLite database is on NFS, SMB, or SSHFS` / `May leave a temporary SQLite snapshot directory behind on NFS` / `Skips MCP connections during an update` / `openclaw doctor --lint --only core/doctor/runtime-tool-schemas` / `Reports model logins that expired, will end within 24 hours, or are in cooldown` / `It does not change your model choices` / `stop that process before you rerun Doctor`）
- **★默认会写盘，检查前先只读**：`doctor` 会先提议更新、重建 Control UI、要求重启网关、改配置键、迁移状态文件——要只看结论就用**只读 lint 模式**（`--lint`，可按 `--only <check-id>` 收窄）。
- **★它会动你的指令文件**：把工作区 `TOOLS.md` 合并进 `AGENTS.md` 的 `## Tools` 段并**归档原件**；如果合并会让更多人读到你的笔记，就**两份都留并告警**。→ 判据：跑完先看 `AGENTS.md` 有没有被改写。
- **★两条"它故意不动"的边界**：`plugins.enabled: false` 时**不动**任何插件条目；只列出你正在用的**废弃模型**并提示替代，**不替你换模型**（换不换是你的事）。
- **★两种"看起来坏了其实是设计"**：更新期间**跳过所有 MCP 连接**——更新完跑 `openclaw doctor --lint --only core/doctor/runtime-tool-schemas` 补验 MCP 工具 schema；确认不了某个 MCP 进程是否停掉时，**先手动停掉那个进程再重跑**，别连着重跑。
- **★存储与凭据的高危提示**：SQLite 放在 **NFS/SMB/SSHFS** 上会告警（并非所有网络挂载都能识别），且**可能在 NFS 上留下临时快照目录**，要等 OpenClaw 退出、无进程占用后再删；登录态快到期（24 小时内）或处于冷却期会单独报。
- **判重**：`read-only lint mode`、`runtime-tool-schemas`、`TOOLS.md` 合并条 0 命中；与 `wb-storage-audit`（空间归还）分工：那条管**磁盘怎么腾**，本条管**自检工具会改什么、哪些它故意不改**，重叠约 15%。
- **提升层**：工具（lint/only 用法与副作用清单）／工作流（更新后补验 MCP）／可复用 Skill（"自检前先只读"）。

## r1549A-2 · 会话历史按"首次运行账号"归属重放：换号即断供，`/new` 才重开（来源：docs.openclaw.ai `gateway/cli-backends` §Sessions，25,751 B，2026-12-23 r1549A 一手实拉；逐串命中 `Saved history is replayed only to the account that first ran the session` / `No saved history for that turn or any later CLI turn in the session, even after switching back` / `A native login is unidentified unless you set` … `attestNativeLogin: true` / `A fresh CLI session receives at most 12,288 characters of history by default` / `but not token rotation` / `Changed MCP tool names also do` / `reason=transcript-missing`）
- **★历史有"账号归属"，不是"会话归属"**：保存的历史只回放给**第一次跑这个会话的账号**。账号可以是静态凭证（API key / subscription token）、具名 OAuth 账号、或经认证的原生登录；**原生登录默认"未识别"**，要显式开 `attestNativeLogin` 才算。→ 判据：多账号轮换时先确认"这次跑的账号是不是当初那个"，否则历史静默消失。
- **★断供是单向的，切回去也不恢复**：一旦记录过账号，换成别的账号或"认不出"的账号，该回合**及此后该会话所有 CLI 回合**都不再给历史——**切回原账号也不恢复**。transcript 本体没删，仍可用 `sessions_history` 读。→ 判据："切回来接着聊"是幻觉，唯一重置口是 `/new`（fork 继承父状态、compact 不清它）。
- **★重置触发清单要背下来**：`/reset`、每日/闲置 reset 策略、auth profile id 变、静态 API key 变、静态 token 变、OAuth 身份变都会开新 CLI 会话，但**token 轮换不算**；**MCP 工具名变化**也算，日志 `reason=prompt-tools`。→ 判据：改了 MCP 工具集却纳闷"上下文怎么没了"，看这条日志就对上号。
- **★新会话的历史播种有上限**：默认最多 **12,288 字符**，CLI 后端按模型上下文窗口放大。→ 判据：把"全量历史"当前提来设计续跑，实际只播种了一个摘要量级的片段。
- **★重启续跑的三种落地**：transcript 在就续、缺了就全新开（`reason=transcript-missing`）；续上的会话会**补收错过的近期消息**（如 cron 结果）。→ 判据：重启后先看是"续上"还是"新开"，两者的上下文完整度差一个量级。
- **判重**：全库 `12,288` 在 SKILL.md 0 命中（仅历史留痕里有别义数字），`historyRecovery` / `attestNativeLogin` / `transcript-missing` 0 命中；与 r1548B-1（记忆召回降级）分工：那条讲**长期记忆检索**，本条讲**会话历史能否重放**，重叠 <20%。
- **提升层**：工作流（多账号续跑的正确预期）／工具（重置触发与日志码）／可复用 Skill（"续跑前两查"：账号是否同一、是不是新开会话）。触发词：history account boundary、`attestNativeLogin`、reseed cap、`prompt-tools`、`transcript-missing`。

## r1562A-2 · 压缩的失败语义要写明白：报错不换摘要器、超时要断连、丢历史必须显式告警（来源：docs.openclaw.ai `plugins/codex-harness/compaction`（正文 28,065 字符，2026-12-23 r1562A 一手实拉）；逐串命中 `stops with an error when the thread is missing or stale; it never uses another summarizer` / `It also isn't available with the separate Sign in with ChatGPT (SIWC) login` / `waits for Codex to finish, up to agents.defaults.compaction.timeoutSeconds` / `On timeout or cancel, OpenClaw interrupts Codex` / `OpenClaw closes that connection; other turns on it fail and can be retried` / `compacts at 260,000 total context tokens` / `Incognito threads can't change their limit` / `Images can hit the request size limit before token use triggers compaction` / `writes an Older history omitted warning to the Gateway log and shows a notice` / `Your saved transcript is never shortened` / `Codex doesn't report which entries a compaction kept` / `Tool results are not secret-masked`）
- **★手动压缩失败是"报错停"，不是"换个摘要器接着干"**：线程缺失或过期时直接报错（`it never uses another summarizer`）；也就是说压缩结果的可信度绑在**执行压缩的那个 harness** 上，换实现等于换口径。→ 判据：压缩失败先修线程，别找替代摘要器，否则新摘要是"另一种摘要"，不能与旧摘要拼接使用。
- **★有些登录形态下手动压缩根本不可用，自动压缩仍工作**：SIWC 登录下手动 `/compact` 不提供，要新会话才有干净上下文。→ 判据：把"手动压一次"当兜底手段的方案，要按登录形态分档验证。
- **★压缩是带超时的同步动作，超时会打断连接**：等待上限由 `compaction.timeoutSeconds` 给，超时或取消即中断 harness；若它不确认，宿主会关掉该连接，**该连接上的其它轮失败但可重试**。→ 判据：压缩不是后台无感操作，长历史压缩要单独留时间窗，别与关键轮共用一条连接。
- **★阈值不是单一数字**：不同速度档位用不同上限（如 260,000 总 token，或更低的 `model_auto_compact_token_limit`）；**隐身会话不能改限额**；**图片可能先撞请求体积上限**，在 token 阈值之前就失败。→ 判据：压缩没触发不等于没超载，先看是不是被图片体积卡住。
- **★装不下的历史宁可丢，也要留痕**：优先压缩放不下的部分；仍放不下或压缩被关，就**丢掉更老的历史**，并在网关日志写 `Older history omitted`、界面上给提示。→ 判据：读日志/看提示确认"是丢弃还是压缩"，别把它当无损。
- **★transcript 永不被缩短，但镜像是不完整的**：保存副本含提示词、终答、harness 报告的推理、每次压缩的起止，**但不含"压缩保留了哪些条目"**；且拿历史给上下文引擎时，**工具结果不做密钥遮蔽**。→ 判据：把 transcript 当审计底稿可以，当"压缩无损证明"不行；敏感工具结果会随历史外流。
- **判重**：`Older history omitted` 0 · `never uses another summarizer` 0 · `SIWC` 0；与 §r1494A-2（上限是压缩预算不是发送上限）、§r1488A-2（四钩契约）同族但讲**失败路径与留痕**，重叠约 30%。**提升层**：工作流（压缩失败处置顺序）／工具（超时与日志码）／可复用 Skill（压缩前自检）。触发词：compaction timeout、never uses another summarizer、Older history omitted、260,000、SIWC、transcript 镜像不全。

## §r1576B-1 · 旁路提问：可读上下文、但答问不进主历史（全文见 `references/knowledge-base.md` §r1576B-1，本行仅留路由）
- 要点（来源：docs.openclaw.ai `releases/2026.12.18`，46,134 词，2026-12-24 r1576B 一手实拉；逐串命中 `We’ve rebuilt /btw and /side so OpenClaw can use your saved conversation, read files and look things up when permitted, all while it keeps working on your original task. The question and answer stay out of the main conversation’s history` / `The one-off reply stays visible in messaging apps but isn’t added to OpenClaw’s chat history`）：主任务跑到一半的旁支问题（"那份酒店确认单里含不含早餐"）应当**能读主上下文**，但**问答都不写回主历史**——回复对用户可见即完成使命。判据：旁路的判据是"是否污染后续推理"，不是"是否回答"；边界是**只读许可**（能读文件/能查资料由授权决定，而非默认全开）。**提升层：工作流（旁路问答隔离）／模型（避免一次性提问长期占上下文）。** 

## §r1576C-1 · 旁路副本的截断点=最后一条完成的回复；"界面隐藏"不等于"模型没看见"（全文见 `references/knowledge-base.md` §r1576C-1，本行仅留路由）
- 要点（来源：docs.openclaw.ai `releases/2026.12.17`，10,396 词，2026-12-24 r1576C 一手实拉；逐串命中 `If your agent is busy, the copy ends at the last completed reply` / `Show context reveals earlier messages the agent can see even when hidden` / `Neither your question nor the answer goes back to the original chat automatically`）：旁路（side）对话拷贝主线上下文时，**边界取"最后一条已完成的回复"**——正在进行中的半成品不得被拷进去，否则旁路会基于未定稿状态作答；同时要区分**用户可见的历史**与**模型可见的上下文**，界面折叠/隐藏的消息仍可能进了模型视野，审查时须能"显示实际入模的那一份"。**提升层：工作流（上下文快照边界）／工具（可见性双视图）**。

## r1579C-2 · 压缩不能递归删证据：未引用的用户原话、引文空白、进行中的工具进度都要留（全文见 `references/knowledge-base.md` §r1579C-2，本行仅留路由）
- 要点（来源：docs.openclaw.ai `releases/2026.12.9`，12,255 词，2026-12-24 r1579C 一手实拉；逐串命中 `dropping earlier uncited user quotes or stripping significant whitespace from quoted text` / `preserves tool progress across mid-turn compaction`）：压缩会反复发生，第二次压缩会把第一次留下的细节再筛一遍——**递归删证据**。判据——**① 用户原话即使当前没被引用也是证据**，压缩后要留（或留可回溯指针），“没引用”不等于“不重要”；**② 引文里的空白/缩进是语义**（代码、表格、层级），去空白等于改内容；**③ 压缩发生在回合中途时，必须保留工具进度**（哪些已跑完、哪些待续），否则恢复后重跑或漏跑；**④ 压缩后自检三问**：原话还在吗？缩进还在吗？刚才那步算完成了吗？反例：为了压到预算，把用户三小时前那句约束删了。**提升层：模型（多轮压缩的证据守恒）／输出校验（压缩后自检清单）**。触发词：二次压缩、未引用原话、空白语义、工具进度、递归删证据。

## r1580C-4 短词会被长词挤掉：混合查询的召回与回退排序

- 见 references/knowledge-base.md §r1580C-4（短词独立召回；无整句匹配时多短词命中可高于单稀有词）。
- **r1594B-3** 嵌套 AGENTS.md 字符数单列；/context 标出确认的 override、未证实与 overridden（来源：openclaw releases 2026.12.15 §Models and Providers（PR #222417 / #219476）；逐串命中 `nested `AGENTS.md` files supplied by bootstrap hooks / list their character counts separately from the root file / leaves uncertain character counts unverified / marks the skipped file as `overridden``）→ 全文见 `references/knowledge-base.md` §r1594B-3；本行仅留路由。
