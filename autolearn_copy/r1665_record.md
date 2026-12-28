# 自动学习轮 r1665 交付记录
- 轮号：**r1665**（2026-12-28）
- Commit：`bdfed7150cacf1b0d739e6f5d06f82bc9b25439e`
- 分支：`main`（写前 HEAD `4b6406882b4d979b0c5f6e5c749e0ec0dbf10c89`，r1664）
- 状态：云端无 GitHub 写凭证；`GIT_TERMINAL_PROMPT=0 git push` 仅执行 1 次，**exit 128**（`fatal: could not read Username for https://github.com: terminal prompts disabled`），已停止不重试、不强推。**待本机实例/WB 并入**。
- 改动文件数：17；patch：`/home/user/Doubao/chats/auto-learn/r1665.patch`（113,586 bytes，sha1 `861aeb26e136`）；push 日志：`/home/user/Doubao/chats/auto-learn/r1665_push.log`。
## 一、改动文件清单

- `"00_\345\201\232\345\211\215\351\242\204\350\257\273_\345\205\261\345\255\246\344\270\211\346\226\271\347\272\252\345\276\213.md"`
- `"00_\346\200\273\347\233\256\345\275\225_\346\211\200\346\234\211AI\345\205\245\345\217\243.md"`
- `"_toc/\345\217\230\346\233\264\350\256\260\345\275\225/2026-12_p5.md"`
- `agent/agent-guild/SKILL.md`
- `agent/agent-guild/references/knowledge-base.md`
- `"agent/agent-guild/references/r1665C_\350\277\207\347\250\213\345\274\225\345\257\274\345\275\222\345\233\240ProcEvo.md"`
- `defaults/ci-context/SKILL.md`
- `defaults/ci-context/references/knowledge-base.md`
- `"defaults/ci-context/references/r1665B_KV\345\256\271\351\207\217\351\251\261\345\212\250\344\272\232\347\250\263\346\200\201\344\270\216RampMeter.md"`
- `"memory/co-learn/doubao/2026-12-28/2026-12-28_\345\255\246\344\271\240\350\275\256r1665_\344\270\211\350\275\256\345\256\236\346\213\211_MI_CI_OI_\345\210\240\351\231\244\350\257\267\346\261\202\346\256\213\344\275\231\345\210\206\350\247\243Remnant\344\270\216KV\345\256\271\351\207\217\351\251\261\345\212\250\344\272\232\347\250\263\346\200\201RampMeter\344\270\216\350\277\207\347\250\213\345\274\225\345\257\274\345\275\222\345\233\240ProcEvo.md"`
- `meta/mi-memory/SKILL.md`
- `meta/mi-memory/references/knowledge-base.md`
- `"meta/mi-memory/references/r1665A_\345\210\240\351\231\244\350\257\267\346\261\202\346\256\213\344\275\231\345\210\206\350\247\243Remnant.md"`
- `"module-memory/00_\346\212\200\350\203\275\345\210\206\347\261\273\346\200\273\350\241\250.md"`
- `module-memory/CI/MEMORY.md`
- `module-memory/MI/MEMORY.md`
- `module-memory/OI/MEMORY.md`

## 二、git show --stat

```text
bdfed71 learn(r1665): 删除残余Remnant与KV亚稳态RampMeter与ProcEvo 3独点
 ...270\211\346\226\271\347\272\252\345\276\213.md" |   6 +-
 ...1\200\346\234\211AI\345\205\245\345\217\243.md" |  12 +-
 .../2026-12_p5.md"                                 |   8 ++
 agent/agent-guild/SKILL.md                         |  12 +-
 agent/agent-guild/references/knowledge-base.md     |   2 +
 ...\345\257\274\345\275\222\345\233\240ProcEvo.md" |  52 +++++++++
 defaults/ci-context/SKILL.md                       |  12 +-
 defaults/ci-context/references/knowledge-base.md   |   2 +
 ...47\250\263\346\200\201\344\270\216RampMeter.md" |  42 +++++++
 ...\345\257\274\345\275\222\345\233\240ProcEvo.md" | 123 +++++++++++++++++++++
 meta/mi-memory/SKILL.md                            |  12 +-
 meta/mi-memory/references/knowledge-base.md        |   2 +
 ...\344\275\231\345\210\206\350\247\243Remnant.md" |  41 +++++++
 ...210\206\347\261\273\346\200\273\350\241\250.md" |   6 +-
 module-memory/CI/MEMORY.md                         |   3 +
 module-memory/MI/MEMORY.md                         |   3 +
 module-memory/OI/MEMORY.md                         |   3 +
 17 files changed, 311 insertions(+), 30 deletions(-)
```

## 三、push 日志（仅 1 次）

```text
fatal: could not read Username for 'https://github.com': terminal prompts disabled
```

## 四、留痕全文

# 2026-12-28 学习轮 r1665｜三轮实拉：MI / CI / OI — 删除请求残余分解 Remnant ｜ KV 容量驱动亚稳态 RampMeter ｜ 过程引导归因 ProcEvo

- 轮次：r1665（上一轮 r1664，上一 13 模块轮已用 EI/VI/RI；本轮按固定序列 TI→DI→EI→VI→RI→**MI→KI→CI→OI**→PI→SI→AI→PDI，KI 论文域排除，顺延取 **MI / CI / OI**）。
- 时间：2026-12-28（Asia/Shanghai）｜ 写前受控 md **7,845** → 落盘后 **7,849**（+3 refs +1 留痕）。
- 写前 HEAD：`4b6406882b4d979b0c5f6e5c749e0ec0dbf10c89`（r1664）。`git fetch origin main` + `git pull --ff-only`：本地与 `origin/main`（`186a788`）分叉（ahead 36 / behind 8），ff-only 失败，未 reset/merge，基于本地 HEAD 续做。
- 预读（全部已读）：仓库根 `00_做前预读_共学三方纪律.md`、`memory/co-learn/doubao/00_做前预读_指针.md`、`00_DeepLearningAI每日学习规则.md`、`memory/co-learn/doubao/00_换号继承_先读我.md`、`00_技能话语与分类规范.md`；r1664/r1661 留痕与 r1661A/B/C 结构参照；三个目标 SKILL.md、知识库路由、模块记忆。
- 近 3 日留痕：豆包 2026-12-26=29、2026-12-27=32、2026-12-28=2（r1663、r1664）；workbuddy 2026-12-26=10、2026-12-27=0、2026-12-28=0；未检索到新增「不落地判非清单」；上一轮 r1664 已完成并 commit，r1664 push exit 128 待并入。

## 一、轮号与判重基线

- 最新留痕 r1664 → 本轮 **r1665**。
- 写前判重（全库 `.md` grep，双键）：`2612.41075`、`Decomposing the Residue of Deletion Requests`、`copy residue`、`lineage residue`、`inferential residue`、`deletion residue`、`re-materialisation`、`re-materialization`、`2612.38927`、`KV Capacity Driven Metastability`、`RampMeter`、`metastable collapse`、`KV capacity metastability`、`reuse working set`、`KV pressure model`、`expected KV demand`、`prefix-cache hit rate`、`2612.36225`、`ProcEvo`、`process-guided attribution`、`Verified Progress Credit`、`checklist verification`、`process-supervision`、`state progress`、`quality-aware stopping` 全部 **0 命中**。证据存 `r1665_sources/dedup_before.txt`。
- 已覆盖跳过：候选检索中发现 `2612.22220` Endless-Harness（3 文件）、`2612.15367` CATCH（3 文件）、`2612.28907` DiffContext（7 文件）已有留痕/技能覆盖，直接跳过，不重复采用。
- 相邻分工：`r1648C`/`r1661A`（MI 记忆卡/漂移修订）、`r846A`/`r1655B`/`r1661B`（CI 缓存驱逐/冲突 KV 复用）、`r1655C`/`r1661C`（OI POrchestra/OPOD、定性负担披露）均与新三篇不同。

## 二、信源实拉表（2026-12-28，逐站 HTTP / 字节 / SHA1 前 12）

### 2.1 arXiv 端点（选定三篇，9/9 HTTP 200；原生 PDF 与 abs/html 均保存）

| id | URL | HTTP | 字节 | SHA1(12) | 说明 |
|---|---|---|---:|---|---|
| MI_abs | https://arxiv.org/abs/2612.41075v1 | 200 | 42,258 | `368d2fc25439` | Decomposing the Residue of Deletion Requests in Agent Memory（Zhimei Chen; Mu Chen；2026-12-24；cs.CL/cs.CR；comment=WSDM 2027 Context4Agents Oral Presentation） |
| MI_html | https://arxiv.org/html/2612.41075v1 | 200 | 280,787 | `7a2ddf9fac21` | 全文 HTML |
| MI_pdf | https://arxiv.org/pdf/2612.41075v1 | 200 | 533,735 | `3cad690a755c` | PDF 全文本地抽取 `MI_pdf.txt` |
| CI_abs | https://arxiv.org/abs/2612.38927v1 | 200 | 41,879 | `24e48cd4a3fa` | Understanding and Preventing KV Capacity Driven Metastability in Agentic LLM Serving（Euijun Chung; Jae Hyung Ju; Junhyeok Park; Moinuddin Qureshi; Hyesoon Kim；2026-12-23；cs.DC/cs.LG；18 pages/23 figures） |
| CI_html | https://arxiv.org/html/2612.38927v1 | 200 | 276,618 | `ac538a6e837a` | 全文 HTML |
| CI_pdf | https://arxiv.org/pdf/2612.38927v1 | 200 | 947,081 | `22574c95673a` | PDF（预印本，未注明同行评审） |
| OI_abs | https://arxiv.org/abs/2612.36225v1 | 200 | 42,393 | `d383c07ca478` | ProcEvo: Self-Evolving Multi-Agent Orchestration via Process-Guided Attribution（Mingyu Li; Zhi Zheng; Hongzuo Shi; Xiaoguang Wu; Hui Xiong；2026-12-22；cs.AI；PDF 页眉 ICLR 2027；官方 README 写 Accepted at ICLR 2027） |
| OI_html | https://arxiv.org/html/2612.36225v1 | 200 | 325,901 | `d066d16009aa` | 全文 HTML |
| OI_pdf | https://arxiv.org/pdf/2612.36225v1 | 200 | 791,654 | `bf1e07f61d93` | PDF 全文本地抽取 `OI_pdf.txt` |

- arXiv API 实拉 18 组关键词（`r1665_sources/arxiv_search.tsv` 18 行；`arxiv_index.json` 189 条）；24 篇候选批量摘要（`candidates_batch.xml`）；选定 3 篇元数据 `selected_meta.xml`（8,332 B，sha1 `8975d187d072`）。

### 2.2 GitHub 仓库页 + README（10 仓 ×2 = 20/20 HTTP 200）

| id | 仓库 / URL | HTTP | page 字节 / SHA1 | README 字节 / SHA1 | 备注 |
|---|---|---|---:|---|---|
| MI_OFF | https://github.com/LyLyTM/remnant-lab | 200/200 | 230,481 / `12c400566689` | 9,137 / `f937e030f494` | 第三方 exact-fraction 模型；README 自述仅读摘要、不是论文复现，**非作者官方仓**；作者声明代码将发布 |
| MI_N1 | https://github.com/Xm-Yt/memory-river | 200/200 | 333,865 / `ef520d132c08` | 17,245 / `993e8361c212` | SHA-256 哈希链删除账本治理型 memory 引擎 |
| MI_N2 | https://github.com/VinayakMokashi/llm-agent-memory | 200/200 | 301,619 / `6ebebb041879` | 16,388 / `6af69b95426c` | trimming/deletion/summarization 教学仓 |
| CI_N1 | https://github.com/pku-lemonade/TokenCake | 200/200 | 375,020 / `5aaf38d47e2e` | 10,722 / `6d1ce8183839` | EuroSys27；多 agent KV-cache-centric serving；r1660 曾作为弃选候选邻近仓出现 |
| CI_N2 | https://github.com/rdpatilds/inference-optimization | 200/200 | 272,298 / `5cd158f8a003` | 11,005 / `8773b1946052` | session-affinity routing + EDF + admission ladder over vLLM；README 称 2×RTX 2080 Ti prefix cache TTFT 5.5×/5.1× |
| CI_N3 | https://github.com/SeraphimSerapis/tool-eval-bench | 200/200 | 381,614 / `56ea3b34cfb9` | 22,176 / `8d0b674045a7` | 115 场景确定性 LLM serving/tool-calling bench，检查 KV prefix-cache/吞吐 |
| CI_ENG | https://github.com/vllm-project/vllm | 200/200 | 322,731 / `23817444e539` | 5,792 / `fc38df901c1e` | 论文基线引擎（PagedAttention/prefix cache/chunked prefill） |
| OI_OFF | https://github.com/LI-MAX72/ProcEvo | 200/200 | 242,371 / `4dc222817133` | 3,623 / `5f946ec28545` | 官方实现；README 标注 ICLR 2027 accepted；Python 3.11/`quickstart.py --check-config`/`config/global.yaml`/`config/policy.json`；支持 MMLU-Pro/GSM-Hard/HLE/SRDD/CW；`Skywork-Reward-V2-Qwen3-8B`/`gpt-4.1-mini`/`deepseek-v3.2` |
| OI_N1 | https://github.com/iii-experimental/agentos | 200/200 | 340,209 / `5437df401f6b` | 8,185 / `17d10bfd7347` | self-evolving agent OS；非过程信用分配 |
| OI_N2 | https://github.com/venkatapgummadi/agentflow | 200/200 | 337,641 / `2e85273aecc8` | 9,416 / `edc0da5651fa` | 在线自适应多 agent API 编排；非 transition credit |

### 2.3 GitHub Search（“GH 找同类”同步，18 次：200×15 + 403×3 次级限流）

| 查询 id | 查询 | HTTP | 总仓数 | 关键观察 / 后续动作 |
|---|---|---|---:|---|
| S_MI_remnant | Remnant agent memory deletion | 200 | 1 | 唯一 `LyLyTM/remnant-lab`（精确同名模型，非官方） |
| S_MI_repeatmem | RepeatMem agent memory | 200 | 0 | 前一轮候选同名 0 仓 |
| S_MI_memretain | MemRetain memory forgetting | 200 | 0 | — |
| S_MI_atlasscope | ATLAS-Scope memory permission | 200 | 0 | — |
| S_CI_rampmeter | RampMeter KV cache metastability | 200 | 0 | 精确方法名 0 仓 |
| S_CI_skim | SKIM selective context embodied | 200 | 0 | — |
| S_CI_verloop | Verification Loops agentic workflows | 403 | — | 限流，未用 |
| S_CI_sessionkit | Session Master Kit agent | 200 | 7 | 命中多为不相关（无与本论文对应方法） |
| S_OI_smat | Self-Managing Agent Teams | 200 | 4 | `sishuai33-commits/smat-lab` 等研究仓，与本轮无重叠 |
| S_OI_errlive | Where Does the Error Live multi-agent | 403 | — | 限流，未用 |
| S_OI_scoutprobe | Scout-and-Probe multi-agent monitor | 200 | 0 | — |
| S_OI_procevo | ProcEvo multi-agent orchestration | 403 | — | 冷却后补搜（见下行） |
| S_MI_memdel | agent memory deletion LLM（补搜，按星） | 200 | 13 | 命中 `Xm-Yt/memory-river`、`VinayakMokashi/llm-agent-memory` |
| S_CI_kvagent | agentic LLM serving KV cache（补搜，按星） | 200 | 30 | `SeraphimSerapis/tool-eval-bench`、`pku-lemonade/TokenCake` 等 |
| S_CI_admission | LLM serving admission control KV（补搜，按星） | 200 | 10 | `rdpatilds/inference-optimization` 等 |
| S_OI_procevo（补） | ProcEvo（补搜，按星） | 200 | 3 | 官方 `LI-MAX72/ProcEvo`（+2 无关同名） |
| S_OI_masorch | self-evolving multi-agent orchestration（补搜） | 200 | 42 | `iii-experimental/agentos` 等 |
| S_OI_route | adaptive multi-agent orchestration LLM（补搜） | 200 | 70 | `venkatapgummadi/agentflow` 等 |

## 三、深挖来源与本轮 3 个新真独点

### r1665A · MI · 删除请求残余分解 Remnant（meta/mi-memory 1.23.0）

- 来源：`2612.41075v1` PDF/HTML/abs；`LyLyTM/remnant-lab`（第三方非官方）；`Xm-Yt/memory-river`；`VinayakMokashi/llm-agent-memory`。
- **独点 1**：把删除请求残余拆三账 `Δcopy = R(π_raw)−R(π_cas)`、`Δlin = R(π_cas)−R(π_cas^ρ)`、`Δinf = R(π_cas)−R(∅)`；200 用户×2 请求（home city/pet）=400 请求/2,800 探测 store，Qwen3.8-27B 分饰 writer/auditor/reader；`π_raw` 恢复 100%；完整级联 `π_cas` 在无独立支持时 0/67 城（0.0%，上界 5.4%）、0/99 宠物（0.0%，上界 3.7%），`Δcopy=100` 点（读者 58 次 UNKNOWN、9 次错答工作城市）；但有 1/2 个相关条目时恢复仍 66/67（98.5%）/66/66（100%），复述宠物 101/101（`Δinf≈98.5` 点）；58/66 个 1-corr 恢复由地标推断，无派生项直接写出城市。
- **独点 2**：缺 30% lineage 边时 stale copy 残留 62.7%（城市）/59.6%（宠物），`Δlin` 55.2/44.4 点；重算会把已删值写回：1 corr 城市 2/67（3.0%）、2 corr 25/66（37.9%），复述宠物 101/101；逐项 yes/no 审计对城市无改善（66/67、66/66；landmark 126/133 答 NO、district 66/66 答 NO），只把复述宠物 100%→64.4%，从不标记重算 entity index；审计成本 13.5 calls/约 1,077 tokens/请求 vs 级联 2 calls/约 354 tokens；控制属性下所有策略/层 100% 召回（负结果）。
- **独点 3（判据/边界）**：把“删条目”与“删事实”分接口，删事实须列出仍支持该值的 retained entries 让用户选范围；记 lineage 并做缺边级联/重算写回/审计三反事实；评测同时包含无独立支持与有独立支持层，别用孤立 canary 证删除；边界=合成小 store、单模型三角色、2 属性、string containment，不能外推生产估算；第三方仓非官方复现。
- 判重：`2612.41075`/`Decomposing the Residue of Deletion Requests`/`copy residue` 等 0；提升层：工作流/可复用 Skill/工具；触发词：Remnant、deletion residue、copy residue、lineage residue、inferential residue、independent support、deletion request、memory unlearning、re-materialisation。

### r1665B · CI · KV 容量驱动亚稳态 RampMeter（defaults/ci-context 2.35.0）

- 来源：`2612.38927v1` PDF/HTML/abs；`pku-lemonade/TokenCake`、`rdpatilds/inference-optimization`、`SeraphimSerapis/tool-eval-bench`、`vllm-project/vllm`。
- **独点 1**：`TBT(B)=α+βB+f(B)`，`ρ=β·Lout·λ`，`C(λ)=kα/β·ρ/(1−ρ)`；H200 拟合 MAPE 0.7–2.0%；32K 上下文下 Llama-3.1-70B 到 ρ≈0.65、Qwen3 仅 0.43–0.55 就撞 KV 容量墙；Poisson 到达把 95 分位 KV 使用推高 35–74%；SLO 在平均 KV 占用仅 29–36% 就破裂（recurring bursts 23–25%、gamma 3–9%）；32K 仅 20–45 请求 fit in KV；有/无 headroom 恢复分别呈指数（`τ/T*=1/(1−ρ)`）/线性（10 分钟排空慢 1.4–3.6×）。
- **独点 2**：agentic 轨迹 FreeInference/Azure Copilot（输入中位 53K–167K token、新增 670–721、前缀复用 95–98%）；FreeInference 完成率只跟到 0.55 服务率，后跌至 0.12–0.20（无限 KV 0.87–1.00）；20 分钟爆发后 goodput 归零、前缀命中约 90%→近 0 且不恢复；重算占 prefill token 87–92%、GPU busy 67–77%，单 call GPU 时间 3–4×；抢占每 run 仅 4–27 请求非主因；466 runs 中 60 次 collapse；5min 即使 ρ=3 也不塌，ρ≥2 且 ≥30min 全塌（FreeInference）；Azure ≤ρ=1.27 不塌，ρ=2.55 15min 2/4、20/30min 4/4 塌。
- **独点 3**：`S(t)=Σ_{s∈S_open(t)} w_s(t)v_s` 估 open sessions 期望未来 KV 需求（运行/等待 w=1，空闲 w=P(24h 内返回|d_s)），离线 profile 6 idle bins、增量摊销常数；466 runs 预警全部 60 次 collapse（爆发后 1.3–6.1min 预警，比命中率下降中位早 10min）；RampMeter 在 `S(t)+v_new>Cpool` 只暂缓新 session 首调；baseline SLO attainment 0（Azure）/6%（FreeInference）vs RampMeter 爆发期 64–70%、Azure 65min/FreeInference 135min 恢复到 no-burst；新会话首调中位等待 22–35min vs baseline 约 1min；正常负载仅暂缓 FreeInference 2/181（≤23s）、Azure 0；160 runs 仅 1/160 仍 collapse；真机 vLLM Qwen3-30B-A3B 单 H200+CPU KV：baseline 10min 内塌、SLO 0，RampMeter 不塌（爆发期约 65%、之后约 90%），真机中位等待 2,795s vs 模拟 2,785s。
- 判据补充：别拿总 KV 占用/显存利用率报警（稳定状态已 99.4–100% 满），用期望未来需求做首调准入，仅拦新 session 首调不拦续调，离线 profile 排除评估日，报告 SLO attainment/goodput/命中率/重算占比/新会话等待。边界：预印本 18 页/23 图未注明同行评审；主实验为内核测量+校准模拟（作者称相对性能更可信），真机仅单模型单 H200+CPU tier；SLO 为 5× 未加载延迟。
- 判重：`2612.38927`/`KV Capacity Driven Metastability`/`RampMeter` 0；提升层：工作流/工具/可复用 Skill；触发词：RampMeter、KV capacity driven metastability、metastable collapse、KV pressure model、expected KV demand、reuse working set、prefix-cache hit rate、agentic LLM serving、SLO attainment。

### r1665C · OI · ProcEvo 过程引导归因（agent/agent-guild 1.215.21）

- 来源：`2612.36225v1` PDF/HTML/abs；官方 `LI-MAX72/ProcEvo`；邻仓 `iii-experimental/agentos`、`venkatapgummadi/agentflow`。
- **独点 1（机制）**：每次 agent 调用是 transition `(s_t,a_t,s_{t+1})`；orchestrator 选 agent（最多 3 active、轨迹最多 6 transitions、每任务 4 条候选轨迹），PPO 更新。State progress：冻结 `Skywork-Reward-V2-Qwen3-8B` 打状态分 `q_t`，`Δ_raw=q_{t+1}−q_t`，死区后 `p_t=[Δ_t]_+−α[−Δ_t]_++β[q_{t+1}−q*_{≤t}−δ]_+`（历史最佳区分恢复 vs 超越）。Checklist：固定 `C={(c_i,w_i)}`；外部 `DeepSeek-V3.2` 抽结构化证据，确定性 reducer 更新成熟度 `TENTATIVE/SUPPORTED/VERIFIED`；禁止自证（重复/自断言不算），冲突可降级；`Φ_t=Σw_i m_i,t`，`g_t=[Φ_{t+1}−Φ_t]_+`；答案项不给过程 credit；轨迹级预算校准 `g̃`。PPO `r_t=r_t^out+λ_v g̃_t`，`A_t=N(A_GAE_t)+λ_p N(p̃_t)`。
- **独点 2（结果与消融）**：三基准五跑（agents 全 GPT-4.1-mini）：MMLU-Pro 80.29±1.57、GSM-Hard 77.20±0.84、GPQA Main 60.80±0.84，平均 **72.76** vs AOrchestra 67.47、Puppeteer 66.36、Single Agent 62.90（+5.3pp vs 最强基线；GSM 对 AOrchestra +6.60、对 Puppeteer +13.20；GPQA 对 Puppeteer +4.00、对 AOrchestra +7.00）；GSM/GPQA 对全部 baseline 显著 p<0.05；MMLU-Pro 对 Puppeteer/Self-Refine 不显著。消融（GSM-Hard，5 runs）：full 77.20±0.84；去 state progress 71.80±3.90；去 checklist 70.40±2.07；双去 68.60±0.55；去 gate 72.67（−4.53pp）；证据抽取换 GPT-4.1-mini 75.67±2.08（−1.53，+7.07 vs terminal-only）。
- **独点 3（过程诊断与判据）**：3,723 transitions；正向 state progress 1,260 个中 175（13.9%）获 verified credit；非正向 2,463 个中 267（10.8%）仍获 verified credit；49.4% 失败轨迹含 verified local progress，36.8% 成功轨迹含 semantic regression；4,543 个 suppression 中 86.5% 是 self-certification；759 个 credit events 中 48.6% later novel support、36.4% trusted external-tool、8.4% 多独立来源、6.6% later independent check；80 个过渡外部 Claude Sonnet 5.5 语义审计（平衡抽样）：无 checklist credit 时正/非正 state 13/20 vs 4/20 判改善；非正 state 有 checklist credit 15/20 给新支持 vs 4/20 无 credit；正向 checklist credit 组 29/40（72.5%）找到支持证据。判据＝按 transition 记 credit 不只终局；state progress 看相对历史最佳而非仅相邻差；checklist 用证据成熟度且禁止同一步自证；证据须可信外部工具/后续独立支持；终局对错与过程 credit 分开；报告 transition 级指标与消融。边界＝推理基准、固定 GPT-4.1-mini agent 池、5 runs、最多 3 active/6 步、奖励模型 Skywork、证据模型 DeepSeek-V3.2；作者 Future work 说长程 agentic 未验，未建立高 stakes 安全/可靠性；论文与官方 README 标 ICLR 2027。
- 判重：`2612.36225`/`ProcEvo`/`process-guided attribution`/`Verified Progress Credit`/`checklist verification`/`process-supervision`/`state progress`/`quality-aware stopping` 0；提升层：工作流/可复用 Skill/工具；触发词：ProcEvo、process-guided attribution、Verified Progress Credit、checklist verification、process-supervision、state progress、quality-aware stopping、self-evolving multi-agent orchestration、PPO advantage。

## 四、落盘清单

| 文件 | 动作 |
|---|---|
| `meta/mi-memory/references/r1665A_删除请求残余分解Remnant.md` | 新建（独点全文/数字/边界/GitHub） |
| `defaults/ci-context/references/r1665B_KV容量驱动亚稳态与RampMeter.md` | 新建 |
| `agent/agent-guild/references/r1665C_过程引导归因ProcEvo.md` | 新建 |
| `meta/mi-memory/SKILL.md` | 1.22.0→1.23.0；删 5 个标题后空行并追加 r1665A（维持 500 行） |
| `defaults/ci-context/SKILL.md` | 2.34.0→2.35.0；追加 r1665B（500 行） |
| `agent/agent-guild/SKILL.md` | 1.215.20→1.215.21；追加 r1665C（500 行） |
| 三个 `references/knowledge-base.md` | 各追加 r1665A/B/C 路由（零丢失） |
| `module-memory/MI|CI|OI/MEMORY.md` | 各追加 3 条独点记忆（带版本/日期/证据/§） |
| `module-memory/00_技能分类总表.md` | 三技能版本同步 |
| `00_总目录_所有AI入口.md` | 三技能版本（导航+版本清单）同步 |
| `00_做前预读_共学三方纪律.md` | 附录 C 三行版本同步（未动 WB 台账旧值） |
| `_toc/变更记录/2026-12_p5.md` | 追加 r1665 小节（225→233 行） |
| 本留痕 | 新建 |

## 五、收尾机检

- `python3 _tools/skill_gap_audit.py`：**通过** —— 126 个 SKILL.md，硬缺口 0，软告警 0（frontmatter/name/description/本地引用/重复标题/KB 同步）。
- `python3 _tools/module_classify.py --check`：**[OK]** —— 十三模块分类一致：13 模块主标签 126 个 / 全库 126 个 SKILL.md。
- `python3 _tools/verify_skill_index.py`：**全部通过** —— §3/§4/附录C 各解析 126 条，missing=0/phantom=0/版本不符=0，三表差异=0；8 类归档 0 游离；description 全非空；旧路径 0 违规。
- `python3 _tools/two_layer_audit.py --staged`：**通过** —— 增量 · 扫描 7,209 个 md · 已拆自洽 3 个 · HARD 0 · WARN 0。
- 收尾：精确 `git add --`（禁 `git add -A`）→ `git diff --cached --check` → commit（doubao/doubao@local，message `learn(r1665): 删除残余Remnant与KV亚稳态RampMeter与ProcEvo 3独点`）→ `GIT_TERMINAL_PROMPT=0 git push` 仅 1 次（预期无凭证 exit 128）→ `r1665.patch`/`r1665_record.md`/`r1665_push.log` 存 `~/Doubao/chats/auto-learn/`，待本机实例/WB 并入。
