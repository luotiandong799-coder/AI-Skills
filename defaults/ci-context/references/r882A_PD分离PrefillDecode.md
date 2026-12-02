# r882A · Prefill-Decode 分离（PD Disaggregation）· CI · 2026-12-02

## 一手来源

- DistServe, Zhong Y et al., OSDI 2024, arXiv:2401.09670 — USENIX 官方 PDF `https://www.usenix.org/system/files/osdi24-zhong-yinmin.pdf`（§2 干扰分析/§3 Tradeoff 全文逐字）。
- Splitwise, Patel P et al., ISCA 2024, arXiv:2311.18677 — 阶段拆分硬件论证（算力和带宽需求差够远可用不同型号卡）。
- SGLang 官方文档 PD Disaggregation `https://docs.sglang.io/docs/advanced_features/pd_disaggregation` + server_arguments + production_metrics。
- zero-to-sglang《SGL-15 原理 PD 分离》源码走读 `https://github.com/zyaochen/zero-to-sglang/raw/refs/heads/main/book/15-pd-disagg.md`（主干 8fabf5e/v0.5.22，逐行行号+pd_sim.py 算例）。
- 中华电信研究院《模型推論現況與發展趨勢》`https://www.chttl.com.tw/_news/n_tech42.html`（PD 分离架构图/NIXL/RDMA）。
- Mooncake FAST 2025 arXiv:2407.00079；DeepSeek-V3/R1 Inference System Overview（open-infra-index）；LMSYS 96×H100 DeepSeek-V3 PD 部署（2025-05-05）。

## 独点 1 · 为什么要拆：两种负载争一张卡

- prefill 一次送几千上万 token，矩阵乘 M 维大、吃满算力（compute-bound）；decode 每步每请求只出一个 token、要把全部权重与这批 KV 读一遍，瓶颈在显存带宽（memory-bandwidth-bound）。同卡同调度器就得轮流用。
- SGLang 默认事件循环 prefill 优先：一条 32K prompt 切成若干 chunk 连续跑，这段时间 running batch 一条 token 都出不来——同卡请求一步被拉到 1629.5 ms，ITL p99 36.2 ms。
- chunked prefill + mixed chunk 是同卡解法（切小、拼进同一步给每步时长上限），代价 chunk 越小长 prompt TTFT 越长、每步 decode 被普遍拖慢（尖峰变普遍抬高）；且 prefill 分 N 块要反复从 HBM 载前序块 KV，总载入 O(N²) vs 不分块 O(N)，上下文越长开销越大（DistServe §2）。
- PD 分离：prefill/decode 各占一组卡，decode 卡上只有 decode，ITL 只取决于 decode batch 大小。DistServe 把它量化为 goodput=满足 TTFT 与 TPOT 两个 SLO 的请求率，指出两侧可各选各的并行方式；Splitwise 用异构卡跑不同阶段。
- 大 MoE 额外理由：合并部署时一个 DP rank 在做 prefill、其他在 decode，整组仍要一起跑 MoE all-to-all，快的等慢的；DeepEP normal 模式适合 prefill 大批量、low-latency 适合 decode 小批量且能进 CUDA Graph，同一引擎不能同时用。

## 独点 2 · KV 怎么搬：按 chunk 流水，露在 TTFT 上的只有最后一块

- 每 token 每 rank 的 KV 字节 = 层数 × 本 rank KV 头数 × head_dim × 2(K+V) × 元素字节。Llama-3.1-70B TP4 BF16 = 80×2×128×2×2 = 81,920 B/token，一条 32K 请求每 rank 搬 2.7 GB。
- 400G RDMA 整段 67 ms 看似不小，但 P 按 chunk 算一块发一块、搬运与下一块计算重叠，真正露在 TTFT 上的只有最后一块：2K 请求 4.2 ms，8K/32K/128K 都是 16.8 ms——算力与网卡带宽比不变，这条尾巴不随 prompt 长度涨。
- 链路慢到跟不上计算时块在网卡排队：每卡只分 12.5 Gb/s 的 TCP（100GbE 8 卡分），70B 一块 KV 559 ms 比算一块还慢，32K 尾巴 559 ms，短请求 TTFT p50 从 33 ms 变 8 秒。判据：比"每块搬运时间"与"每块计算时间"，前者小于后者尾巴就固定在一次搬运上。
- 字节之外还要数描述符：同 TP 时 P、D 页下标同时连续才合成一段、每段每层 K/V 各一描述符；need_sort 让跑一阵后段数从 71 降到 18（描述符 4544→1152）。非 MLA 异构 TP 走 slice 每 token 槽每层一描述符，8B 4096 token 达 262,144 个（每个仅 1024 B），0.2 µs/个固定开销就是 52 ms（字节本身仅 6.7 ms）；开 staging 先拼大块再发，快 2–5 倍。
- MLA 例外：DeepSeek-V3 每 token 每层存一个 576 维 latent、61 层 BF16 = 70,272 B，比 70B GQA 还小，但 attention TP8 时每 rank 存整份 latent、同一份 KV 在 8 张网卡各发一遍；改 DP attention 后总流量降到八分之一。

## 独点 3 · D 侧准入是一本预算账，P:D 配比决定拆了赚不赚

- D 的 KV 池还要让请求一直往里长，retract 代价高（KV 从 P 搬来，要么备份到主机内存要么重走 prefill）。每条新请求按 `输入 + max(min(max_new_tokens, CLIP=4096), 512)` 扣预算，512 = num-reserved-decode-tokens 默认；waiting 与 transfer 队列里的请求也算活跃预留，retracted_queue 先扣。
- 队列 FIFO 一条条试、队头放不下就停（队头阻塞）：预算 90,000 token，队头 100,000 要 100,512 放不下，后面 10 条 2,000 token 本可全进也一条进不来；换顺序就全进。⇒ D 显存用了不到一半也可能一条不收，看 `#prealloc-req` 与 `pending_prealloc_token_usage`，不看显存占用。
- 配比算法：分别算 P、D 各在 SLO 下能接的最大请求率，D 的 ÷ P 的 = 每个 D 配几个 P。Llama-3.1-70B TP4/400G RDMA：聊天(1024/256, 1s/50ms) 2.54P/D、每卡 goodput 1.19×；RAG 摘要(8192/256) 4.27、1.11×；代码补全(512/1024, 0.5s/30ms) 0.30（3D 配 1P）、0.98× 拆了不赚；长上下文 agent(32K/512) 4.67、0.84×（D 的 KV 池只装得下 12 条，按平均 goodput 不赚、按 P99 尾延迟只能拆）。配比还要随负载漂移调，静态 P:D 总有一侧闲。
- early vs prefill_complete：默认 early 在 P 积压 10 秒时一条 20K token 请求在 D 白占 231k token·秒；prefill_complete 让 P 算完 D 才分槽位，占槽缩到 0.04 秒，代价 TTFT 多约 34 ms、P 侧显存压力变大、一长串特性不支持（只 Mooncake、attention TP 必须 1、不支持 PP/CP/radix/HiCache/staging 等）。
- 状态靠轮询：KVPoll 五态 Failed/Bootstrapping/WaitingForInput/Transferring/Success，每 rank 自己 poll 再在 TP 组取 MIN——一个 rank 没收完整组都等、一个失败整组失败。bootstrap 与 waiting 各 300 秒超时，超时返回 500 报错而非变慢（调到 600 只是多等五分钟看同一个错误）。

## 判非与边界

- 拆不拆看尾延迟：长 prompt 与普通对话混、TPOT 按 P99 定、或大 MoE 要用不同 EP 模式就拆；输入短 prefill 干扰小则用 chunked prefill + mixed chunk，省掉两套实例/两套监控/router 高可用/版本两侧同升/配比盯守的运维成本。中小规模服务这些成本常比 goodput 十几个百分点更贵。
- 与 §r872C Lost in the Middle（窗口内位置利用）/§r811A 投机解码（单实例内多 token 一步验证）/§r846A 提示缓存（跨请求前缀复用）分工：那些管单实例内的上下文利用，本条管把 prefill 与 decode 拆到两组资源后的 KV 搬运与准入。
- 数字口径：以上 ms/倍率均为特定模型（70B/8B/DeepSeek）、特定硬件（H100/RDMA 400G）、特定 SLO 下的算例，不可当普适倍率；上线须用 `kv_transfer_speed_gb_s` 实测回填、按自己输入输出分布重算 P:D。
- PPD（arXiv:2603.13358v1，多轮 append-prefill 本地路由）为 2026 预印本、二手 alphaXiv 解读，仅登记不采信其 68% TTFT 数字为定论。
