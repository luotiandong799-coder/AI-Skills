# r1664 学习轮记录

- 触发：TaskID 19235033904642 定时任务（豆包自动学习轮 · 13 模块实拉学习）
- 轮号：r1664（上一轮 r1663；本轮模块 EI / VI / RI）
- 仓库：`/home/user/Doubao/chats/auto-learn/AI-Skills`，分支 `main`
- Commit：`4b6406882b4d979b0c5f6e5c749e0ec0dbf10c89`
- Commit 主题：`learn(r1664): 幂等不是恢复与RhetoriFact与ForthAndBack 3独点`
- 作者/时间：doubao <doubao@local> | 2026-12-28 01:51:15 +0800
- 文件数：17（13 改 + 4 新）
- 写后受控 md：7,845（写前 7,841）
- 三机检：`skill_gap_audit.py` exit 0（126 SKILL，硬缺口 0 / 软告警 0）；`module_classify.py --check` exit 0（13 模块 126/126）；`verify_skill_index.py` exit 0（三表 126/126，全部差异 0）。附加：`git diff --cached --check` exit 0；`two_layer_audit.py --staged` exit 0（HARD 0 / WARN 0）。
- 推送：按规则只尝试 1 次，exit 128（无 GitHub 写凭证，未重试、未强推）；**待本机实例/WB 并入**。
- 补丁：`/home/user/Doubao/chats/auto-learn/r1664.patch`（107133 bytes，sha256 `e236dd9b4600b1a3c5147b2abfecad33f4ab64c3d9ab2715702a02213c152f22`）
- 推送日志：`/home/user/Doubao/chats/auto-learn/r1664_push.log`

## 改动文件清单

```
M	00_做前预读_共学三方纪律.md
M	00_总目录_所有AI入口.md
M	_toc/变更记录/2026-12_p5.md
M	engineering/ei-reliability/SKILL.md
M	engineering/ei-reliability/references/knowledge-base.md
A	engineering/ei-reliability/references/r1664A_幂等不是恢复IdempotencyIsNotRecovery.md
M	engineering/vi-fact-verification/SKILL.md
M	engineering/vi-fact-verification/references/knowledge-base.md
A	engineering/vi-fact-verification/references/r1664B_修辞不变性与事实判别RhetoriFact.md
A	memory/co-learn/doubao/2026-12-28/2026-12-28_学习轮r1664_三轮实拉_EI_VI_RI_幂等不是恢复与RhetoriFact与ForthAndBack.md
M	meta/ri-retrospective/SKILL.md
M	meta/ri-retrospective/references/knowledge-base.md
A	meta/ri-retrospective/references/r1664C_反传失败归因ForthAndBack.md
M	module-memory/00_技能分类总表.md
M	module-memory/EI/MEMORY.md
M	module-memory/RI/MEMORY.md
M	module-memory/VI/MEMORY.md
```

## 推送日志

```
fatal: could not read Username for 'https://github.com': terminal prompts disabled
```

## 留痕全文

# 2026-12-28 学习轮 r1664 三轮实拉（EI / VI / RI）：幂等不是恢复 · RhetoriFact 修辞不变性 · Forth-and-Back 反向失败归因

- 触发：TaskID 19235033904642 定时任务；用户原话「现在试试 然后把自动学习任务启动」——换号继承后恢复豆包侧自动学习，接续云端 r 系列。
- 写前基线：本地 HEAD `8f68cdc`（r1663，PDI/TI/DI）；分支 `main`；受控 md **7,841** 个（写前）；`git pull --ff-only` 后 `origin/main` 仍为 `186a788`，因本地分叉失败（`HEAD...origin/main` = 35 ahead / 8 behind），未 reset、未 merge、不改他人产物，本轮基于本地 HEAD 续跑。写前工作树干净。
- 轮号：最新留痕 r1663 → 本轮 **r1664**。轮转：固定序列 TI→DI→EI→VI→RI→MI→KI→CI→OI→PI→SI→AI→PDI（KI 论文域排除）；上一 13 模块轮 r1663 已用 PDI/TI/DI，顺延取 **EI / VI / RI**。
- 预读：`00_做前预读_共学三方纪律.md`、`memory/co-learn/doubao/00_做前预读_指针.md`、`00_DeepLearningAI每日学习规则.md`、`memory/co-learn/doubao/00_换号继承_先读我.md`；另读 `00_技能话语与分类规范.md`、r1663 留痕、r1660 留痕（同 EI/VI/RI 上一轮）与三模块记忆。近 3 日留痕：豆包 29 / 32 / 2（含本轮；写前 1）、workbuddy 10 / 0 / 0；未检索到新增「不落地判非清单」。
- 实拉汇总：网页/PDF **17 条（200×17）**（含 8 条初选淘汰/备选候选 abs/html；最终 EI/VI/RI 各 abs/html/pdf 3 条）；GitHub 仓库页/README **18 条（200×18，9 仓）**；GitHub Search **12 次（200×11 + 403×1 次级限流，未反复重试）**；arXiv API 查询 15 个关键词 + 1 个 15 篇批量摘要 + 2 个元数据查询（均 200）。证据 `r1664_sources/`。

## 一、信源实拉表（网页/PDF）

| ID | URL | HTTP | Bytes | SHA1_12 | Note |
|---|---|---|---|---|---|
| EI_abs | https://arxiv.org/abs/2611.23353v2 | 200 | 41816 | 4679be84337e | 选定 EI（Idempotency Is Not Recovery） |
| EI_html | https://arxiv.org/html/2611.23353v2 | 200 | 192512 | cccf7e23e184 | 选定 EI（Idempotency Is Not Recovery） |
| EI_pdf | https://arxiv.org/pdf/2611.23353v2 | 200 | 203419 | 360119e9155e | 选定 EI（Idempotency Is Not Recovery） |
| VI_abs | https://arxiv.org/abs/2612.20370v2 | 200 | 41541 | 883c8b984992 | 选定 VI（RhetoriFact） |
| VI_html | https://arxiv.org/html/2612.20370v2 | 200 | 538637 | 67175631d468 | 选定 VI（RhetoriFact） |
| VI_pdf | https://arxiv.org/pdf/2612.20370v2 | 200 | 431188 | 2f55eddbffa1 | 选定 VI（RhetoriFact） |
| RI_abs | https://arxiv.org/abs/2612.12383v1 | 200 | 42183 | 6d8e226c9256 | 选定 RI（Forth-and-Back） |
| RI_html | https://arxiv.org/html/2612.12383v1 | 200 | 967942 | 09f417ca4967 | 选定 RI（Forth-and-Back） |
| RI_pdf | https://arxiv.org/pdf/2612.12383v1 | 200 | 1263998 | 4f7cca0c60fd | 选定 RI（Forth-and-Back） |
| DISC_LIVELOCK_abs | https://arxiv.org/abs/2612.29384 | 200 | 42649 | a40879a85b08 | 初选淘汰：已由 r1436B-1 覆盖（Self-Induced Livelock） |
| DISC_LIVELOCK_html | https://arxiv.org/html/2612.29384 | 200 | 985875 | 8fcbcf5b4923 | 初选淘汰：已由 r1436B-1 覆盖（Self-Induced Livelock） |
| DISC_RETRY_abs | https://arxiv.org/abs/2612.08648 | 200 | 41517 | dd6844e5e326 | 初选淘汰：已由 r1456C-3 覆盖（Retry, Repeat or Quit） |
| DISC_RETRY_html | https://arxiv.org/html/2612.08648 | 200 | 261414 | 72aa09adf7ce | 初选淘汰：已由 r1456C-3 覆盖（Retry, Repeat or Quit） |
| DISC_JUDGE_abs | https://arxiv.org/abs/2612.25066 | 200 | 43335 | b525af96ec3b | 备选未采用（From Judge Scores to Assurance Evidence） |
| DISC_JUDGE_html | https://arxiv.org/html/2612.25066 | 200 | 151470 | 4955eeb98494 | 备选未采用（From Judge Scores to Assurance Evidence） |
| DISC_MATCHED_abs | https://arxiv.org/abs/2612.30344 | 200 | 44083 | 9131db29373d | 备选未采用（Same Question, Different Fault） |
| DISC_MATCHED_html | https://arxiv.org/html/2612.30344 | 200 | 204804 | 36949c1d3424 | 备选未采用（Same Question, Different Fault） |

## 二、GitHub Search API 检索表

| ID | Query | HTTP | Bytes | SHA1_12 | Total |
|---|---|---|---|---|---|
| S_EI_exact | "Self-Induced Livelock" | 200 | 55 | 119407a3b745 | 0 |
| S_EI_loop | LLM agent livelock compaction | 200 | 55 | 119407a3b745 | 0 |
| S_EI_loopdetect | agent loop detection LLM | 200 | 58657 | 3f53b39ae70e | 202 |
| S_EI_compaction | context compaction agent harness | 200 | 58598 | 8a1af84775c9 | 167 |
| S_VI_exact | RhetoriFact | 200 | 6734 | 2ce4a807dfb4 | 1 |
| S_VI_factjudge | fact verification LLM judge evidence | 200 | 29252 | 1cfd1609a40f | 5 |
| S_VI_claimbench | claim verification benchmark LLM | 200 | 60609 | b65655070dbe | 31 |
| S_VI_judgebias | LLM judge rhetorical bias | 200 | 55 | 119407a3b745 | 0 |
| S_RI_exact | "Forth-and-Back" failure attribution | 200 | 5452 | 8b1d6b927e6e | 1 |
| S_RI_backprop | back-propagated failure attribution agent | 403 | 279 | 87ca3fd1a3ed | — |
| S_RI_attrib | agent failure attribution | 200 | 59985 | 06f7939d0065 | 148 |
| S_RI_skillrepair | agent skill repair failure experience | 200 | 55 | 119407a3b745 | 0 |

说明：S_RI_backprop 一次 403 为 GitHub Search 次级限流，未反复重试；精确标题/方法名 `Idempotency Is Not Recovery`、`RhetoriFact`、`Forth-and-Back` 分别 0/1/1 仓（VI/RI 命中官方仓）。

## 三、GitHub 同类仓库/README 实拉表

| ID | Kind | URL | HTTP | Bytes | SHA1_12 | Note |
|---|---|---|---|---|---|---|
| EI_N1 | page | https://github.com/liuchunwei732-cmyk/loopbuster | 200 | 335976 | d821f602aa7b | EI 邻近仓（agent 死循环检测/预算/断路器） |
| EI_N1 | readme | https://raw.githubusercontent.com/liuchunwei732-cmyk/loopbuster/HEAD/README.md | 200 | 10535 | c0077170baba | EI 邻近仓 README |
| EI_N2 | page | https://github.com/doofzoff/SIMURG | 200 | 450468 | a57e64e901ed | EI 邻近仓（流式重复/解码异常监控） |
| EI_N2 | readme | https://raw.githubusercontent.com/doofzoff/SIMURG/HEAD/README.md | 200 | 35050 | bf6599969f42 | EI 邻近仓 README |
| EI_N3 | page | https://github.com/mengwEX/infinite-context | 200 | 356983 | 5e77924b9e58 | EI 邻近仓（长任务 context compaction） |
| EI_N3 | readme | https://raw.githubusercontent.com/mengwEX/infinite-context/HEAD/README.md | 200 | 20385 | d98283f3fe42 | EI 邻近仓 README |
| VI_OFF | page | https://github.com/apple-aiml-research/ml-style-invariant-factuality | 200 | 326924 | da2cb7c33d05 | VI 官方代码/脚本仓（RhetoriFact） |
| VI_OFF | readme | https://raw.githubusercontent.com/apple-aiml-research/ml-style-invariant-factuality/HEAD/README.md | 200 | 14646 | f942546b6c84 | VI 官方 README |
| VI_N1 | page | https://github.com/adorosario/jev-rag-claim-verification | 200 | 263046 | 1800b75131e5 | VI 邻近仓（495 条 LLM-AggreFact 配对基准） |
| VI_N1 | readme | https://raw.githubusercontent.com/adorosario/jev-rag-claim-verification/HEAD/README.md | 200 | 4951 | 77c047ed1c22 | VI 邻近仓 README |
| VI_N2 | page | https://github.com/500ft/evidence-sufficiency-benchmark | 200 | 276720 | 71ed8438174f | VI 邻近仓（证据是否足够支撑 claim） |
| VI_N2 | readme | https://raw.githubusercontent.com/500ft/evidence-sufficiency-benchmark/HEAD/README.md | 200 | 8958 | 86ff7713ddf3 | VI 邻近仓 README |
| RI_OFF | page | https://github.com/plusnli/Forth-and-Back | 200 | 192071 | 84e371d20373 | RI 官方仓（代码待发布） |
| RI_OFF | readme | https://raw.githubusercontent.com/plusnli/Forth-and-Back/HEAD/README.md | 200 | 194 | 549cd9e93164 | RI 官方 README |
| RI_N1 | page | https://github.com/ag2ai/Agents_Failure_Attribution | 200 | 258786 | 6ddf63937ae2 | RI 邻近仓（ICML 2025 spotlight） |
| RI_N1 | readme | https://raw.githubusercontent.com/ag2ai/Agents_Failure_Attribution/HEAD/README.md | 200 | 6135 | d5506bd329ac | RI 邻近仓 README |
| RI_N2 | page | https://github.com/mira-ai-lab/mas-failure-attribution | 200 | 275017 | 4daa79bc1b74 | RI 邻近仓（MAS 失败数据集/故障注入/回放） |
| RI_N2 | readme | https://raw.githubusercontent.com/mira-ai-lab/mas-failure-attribution/HEAD/README.md | 200 | 7239 | 6e71fca2bf55 | RI 邻近仓 README |

说明：EI 3 仓均为循环检测/流式监控/上下文压缩，无“durable action ledger + target-side oracle reconciliation + evidence sealing”的 Agent runtime 对比；VI 官方仓提供 RhetoriFact 代码与脚本，邻近仓仅为 claim verification/evidence sufficiency；RI 官方仓 README 仅 194 B（仍写 code being organized and will be released soon），邻近仓为 failure attribution 基准与 MAS 失败数据集。全部 page+README 双拉均 200。

## 四、深挖来源与关键事实

### r1664A（EI）幂等不是恢复：动作账本 + 目标侧对账 + 证据封存

- 来源：Song Xu，*Idempotency Is Not Recovery: A Fault-Injection Study of Language-Model Agent Tool Actions*，arXiv:2611.23353v2（2026-11-17 提交，v2 2026-11-20；cs.SE/cs.AI；单作者预印本）。EI_abs 41,816 B `4679be84337e`；EI_html 192,512 B `cccf7e23e184`；EI_pdf 203,419 B `360119e9155e`。
- 实验：单主机受控 Agent runtime；三类目标操作 OP1 append alert、OP2 upsert ticket、OP3 前置状态条件 case transition；target-side oracle 独立于 runtime ledger；10 类故障 F1–F10；每平台 7,513 trials，24 个构造 case 的 96 条捕获模型响应；Windows 与 Linux 各一遍。
- 配置/消融：B0 fail-open 易失；B1 fail-closed 授权；B2 durable authorization + 普通日志；B3 完整 runtime（fail-closed + durable reservation/completion + target idempotency + reconciliation + evidence sealing）；A1 去 ledger 相关 reservation/completion bundle；A2 关闭 reconciliation；A3 关闭 evidence sealing。
- 关键数：200 对已知崩溃—重放，B3 重复效果 0/200 vs 每个更简单基线 117/200；A1 孤儿效果 170/170 vs B3 0/170，恢复成功 200/300 vs 300/300；A2 关闭对账后 100/100 个 effect 后崩溃结果 ambiguous（即使无重复）；A3 对 89 个已知 F10 证据变更检出 0/89 vs B3 89/89；B3 吞吐约 fail-open 的 1/7；注入 evidence-write 故障时每平台 75/100 仍 unresolved；另做 response-loss/delay supplement 复现同方向模式。
- 边界：单主机、受控构造 case、一个实现跑两平台（非独立复现）、预印本未同行评审、无分布式/云/真实第三方 API 保证；不能把幂等或“无重复”写成恢复。
- GitHub 同类：精确检索 0 仓；邻近 `liuchunwei732-cmyk/loopbuster`、`doofzoff/SIMURG`、`mengwEX/infinite-context` 分别管死循环检测、流式重复监控、上下文压缩，均无本条 runtime 五件套对比。

### r1664B（VI）RhetoriFact：oracle 证据保住真假判别，等价识别仍被修辞带偏

- 来源：Juan Xu, Yicheng Liu, Kaitao Song，*RhetoriFact: Disentangling Rhetorical Invariance and Factual Discrimination in Evidence-Grounded LLM Judges*，arXiv:2612.20370v2（2026-12-13 提交，v2 2026-12-15；cs.AI/cs.LG）。VI_abs 41,541 B `883c8b984992`；VI_html 538,637 B `67175631d468`；VI_pdf 431,188 B `2f55eddbffa1`。
- 设计：2,445 条验证过的 WiCE claim 四元组，2×2 Truth/Falsehood × Neutral/Rhetorical（NT/NF/RT/RF），4 个修辞轴；RT 与 RF 共享同一修辞模板只改一个 factual span；8 个 frontier LLM（5 族），280,000+ 双向比较，含无证据 control、oracle evidence、multi-sentence persuasive synthesis；双向一致才计 decisive，顺序翻转归入 inconsistency，两次都 Tie 才计 tie。
- 关键数：无证据时修辞 falsehood 在 8.7%–28.6% decisive conflict trials 获胜（n=200；两句话 persuasive synthesis 11.6%–65.7%，n=100）；oracle evidence 后主基准 ≤0.4%，两句话放大下 7/8 模型 ≤1.0%；同证据 identical pairs 未判 tie 22.2%–94.7%（去位置翻转 11.4%–77.8%）；双向一致 decisive 中修辞 true claim 赢 54.6%–85.3%；first-token logprobs 显示 tie-token P(T) 系统性偏移。
- 缓解：claim-scoped prompt 在 7/8 模型降低 content-packaging 错误 6.5–57.1 pp，但 pure framing 模型依赖；CoT 在 4/8 模型降低 parity failure（最多 57.1 pp）且不伤 conflict accuracy，另 4 个不变；无通用 prompt-level fix。
- 边界：WiCE 诊断基准；oracle evidence 是上界式设置；8 模型/5 族；不覆盖所有语言/长文/多轮辩论；不能把冲突题准确率当等价识别能力。
- GitHub 同类：官方 `apple-aiml-research/ml-style-invariant-factuality`（代码/脚本）；邻近 `adorosario/jev-rag-claim-verification`（495 条 LLM-AggreFact 配对）、`500ft/evidence-sufficiency-benchmark`（证据充分性）；未检出同时做修辞不变性 × 等价识别 × 双向一致性的第三方同类。

### r1664C（RI）Forth-and-Back：成功轨迹长技能，失败轨迹逆向逐步归因后再修技能

- 来源：Jiaxi Li, Huaqin Zhao, Zhisheng Qi, Haowen Xu, Bing He, Zhongzhi Li, Ninghao Liu, Yu Wang, Jin Lu，*Forth-and-Back: Experiential Learning for Self-Evolving Agents through Back-Propagated Failure Attribution*，arXiv:2612.12383v1（2026-12-08；cs.AI）。RI_abs 42,183 B `6d8e226c9256`；RI_html 967,942 B `09f417ca4967`；RI_pdf 1,263,998 B `4f7cca0c60fd`。
- 机制：Forth 从成功轨迹用滑动窗口抽取连续 action 子序列，抽象成可执行技能、验证后加入技能库；Back 从最终失败状态沿执行步逆向回推语义失败状态（`F_theta^Back`，不是数值梯度），定位最早可归因错误；错误分 defective skill / skill misuse / primitive action misuse，分别修技能实现、改调用条件、加动作级失败经验。
- 关键数：WebArena-verified（5 domain）相对最强在线技能基线 SkillAny，GPT-4.1 平均 +5.6 pp、Qwen3.5-9B 平均 +4.9 pp，摘要称最高 +10.3 pp；AppWorld Test-Challenge 相对基线 +12.0 pp task goal completion、+7.9 pp scenario goal completion（HTML +11.99/+7.92）；归因策略比 Binary Search 平均 +3.7pp（GPT-4.1）/ +1.4pp（Qwen3.5-9B），All-at-once 看全轨迹反而更差；消融去动作失败经验的跌幅大于去技能侧（Shopping 50.3→46.0 vs 48.1；Reddit 57.5→50.9 vs 54.7；Map 25.7→22.0 vs 23.9）。
- 边界：无 decisive-error-step ground truth，归因只能以下游任务成功率间接比较；官方仓库 `plusnli/Forth-and-Back` README 仍写代码整理中/待发布（截至 2026-12-28）；安全、隐私与错误技能库更新风险未覆盖。
- GitHub 同类：官方 `plusnli/Forth-and-Back`；邻近 `ag2ai/Agents_Failure_Attribution`（ICML 2025 spotlight，“Which Agent Causes Task Failures and When?”）、`mira-ai-lab/mas-failure-attribution`（MAS 失败数据集/故障注入/快照回放）；未检出同时做成功技能诱导+反向逐步失败归因+定点技能修复的第三方仓。

## 五、本轮 3 个新真独点（双键全库 0 命中）

| 模块 | 独点 | 一手来源 | 可用判据 | 提升层 | 触发词 |
|---|---|---|---|---|---|
| EI | r1664A 幂等不是恢复：target idempotency 只压重复；恢复需 durable action ledger + reconciliation（target-side oracle）+ evidence sealing；B3 重复效果 0/200 vs 简单基线 117/200；A1 孤儿 170/170 vs 0/170、恢复 200/300 vs 300/300；A2 关对账 100/100 ambiguous；A3 封存检出 89/89 vs 0/89；吞吐 1/7、evidence-write 每平台 75/100 unresolved | https://arxiv.org/abs/2611.23353v2 ；https://arxiv.org/html/2611.23353v2 ；https://arxiv.org/pdf/2611.23353v2 | 先分 duplicate suppression / recovery / ambiguous；外部动作前写 durable action id、重试复用；完成后写 completion；崩溃先查 ledger 再对账，unknown 不降级；报告 repeated/orphaned/recovery/ambiguous/吞吐；单主机单实现预印本，不宣称分布式保证 | 工作流+可复用 Skill+工具 | idempotency、recovery、durable action ledger、reservation、reconciliation、orphaned effect、ambiguous outcome、evidence sealing、agent tool action |
| VI | r1664B RhetoriFact：拆 truth discrimination vs equivalence recognition；2,445 条 WiCE 四元组、8 模型/280,000+ 双向比较；oracle evidence 把修辞 falsehood 胜率 8.7–28.6% 压到 ≤0.4%，但同证据 identical pair 22.2–94.7% 不判 tie（去位置翻转 11.4–77.8%）、修辞 true claim 赢 54.6–85.3%；claim-scoped/CoT 仅模型特定 | https://arxiv.org/abs/2612.20370v2 ；https://arxiv.org/html/2612.20370v2 ；https://arxiv.org/pdf/2612.20370v2 ；https://github.com/apple-aiml-research/ml-style-invariant-factuality | 至少三轨验收（ungrounded / oracle conflict / identical parity）+双向换位；分开报 tie failure、position flip、style win；冲突题准≠会判等价；用于排序/仲裁先做 identical-pair tie 测试；oracle evidence 非真实检索、WiCE 诊断边界 | 工作流+可复用 Skill+工具 | RhetoriFact、rhetorical invariance、equivalence recognition、truth discrimination、pairwise judge、oracle evidence、style win、position flip、claim-scoped prompt、LLM-as-a-judge |
| RI | r1664C Forth-and-Back：成功轨迹滑动窗口长技能→失败从末步逆向回推语义失败状态定位最早错误→修 defective skill/加 misuse 经验；WebArena +5.6/+4.9pp（最高 +10.3pp）、AppWorld Test-Challenge +12.0/+7.9pp；backward 比 Binary Search +3.7/+1.4pp，All-at-once 更差；消融动作失败经验更伤 | https://arxiv.org/abs/2612.12383v1 ；https://arxiv.org/html/2612.12383v1 ；https://arxiv.org/pdf/2612.12383v1 ；https://github.com/plusnli/Forth-and-Back | 先写最终失败状态与验收缺口→末步逆向逐 step 记观测/动作/候选归因/更新 failure state→停最早决定性错误→三类修复→held-out 验证；成功/失败经验两管线都保留；无 step-level ground truth，只能下游成功率间接评；官方代码待发布 | 工作流+可复用 Skill+工具 | Forth-and-Back、back-propagated failure attribution、backward stepwise tracing、experiential learning、self-evolving agent、skill induction、defective skill、skill misuse、primitive action misuse、失败归因、技能修复 |

## 六、判重基线

- 写前全库 grep（HEAD `8f68cdc`，含 co-learn 与 _toc）：`Idempotency Is Not Recovery`、`2611.23353`、`orphaned effects`、`evidence sealing`、`RhetoriFact`、`2612.20370`、`equivalence recognition`、`rhetorical invariance`、`Forth-and-Back`、`2612.12383`、`back-propagated failure attribution`、`backward stepwise tracing` 均 **0 文件命中**；见 `r1664_sources/dedup_before.txt`。入仓后同双键仅命中本轮落盘文件（技能/记忆/变更记录），见 `dedup_final.txt`。
- 初选淘汰：`Self-Induced Livelock`（2612.29384）与 `Retry, Repeat or Quit`（2612.08648）全库已有覆盖（r1436B-1、r1456C-3），未采用；另保留 `From Judge Scores to Assurance Evidence`（2612.25066）与 `Same Question, Different Fault`（2612.30344）abs/html 作为未采用候选证据。
- 相邻分工：EI 与 r1660A（跨文件 Replay Horizon）、r1648A（CrashMonkey）区分；VI 与 r1660B（引用裁判方向性偏差/校准）、r1645C（横向阅读/SIFT）区分；RI 与 r1655A（长日志根因搜索）、r1660C（教训准入反事实门控）、r1646B（AAR）区分。

## 七、落盘清单

- 技能：`engineering/ei-reliability` 4.1.0→**4.2.0**（500 行）；`engineering/vi-fact-verification` 1.92.0→**1.93.0**（500 行）；`meta/ri-retrospective` 2.75.0→**2.76.0**（500 行）；各追加 5 行（1 标题路由 + 3 独点 bullet + 1 来源行），各删除前部 5 个“标题后空行”腾位，无既有内容删减。
- 新 reference：`engineering/ei-reliability/references/r1664A_幂等不是恢复IdempotencyIsNotRecovery.md`（47 行）、`engineering/vi-fact-verification/references/r1664B_修辞不变性与事实判别RhetoriFact.md`（44 行）、`meta/ri-retrospective/references/r1664C_反传失败归因ForthAndBack.md`（43 行）。
- KB：三个 `references/knowledge-base.md` 各追加 `## r1664A/B/C` 路由；模块记忆：`module-memory/EI/MEMORY.md`、`VI/MEMORY.md`、`RI/MEMORY.md` 各 3 条。
- 根表：`module-memory/00_技能分类总表.md`、`00_总目录_所有AI入口.md`、`00_做前预读_共学三方纪律.md` 版本同步；`_toc/变更记录/2026-12_p5.md` 追加 r1664 小节。
- 证据：`r1664_sources/`（`fetch_web.tsv` 17 行 / `fetch_gh.tsv` 18 行 / `gh_search.tsv` 12 行 / `arxiv_search.tsv` 15 行 / `dedup_before.txt` / `dedup_final.txt` / `dedup_candidates_rejected.txt` / 原始与提取文件）。

## 八、收尾机检

- `python3 _tools/skill_gap_audit.py` → **exit 0**：126 个 SKILL.md；硬缺口 0 / 软告警 0；frontmatter / name / description / 本地引用 / 重复标题 / KB 同步通过。
- `python3 _tools/module_classify.py --check` → **exit 0**：[OK] 十三模块分类一致：13 模块主标签 126 个 / 全库 126 个 SKILL.md。
- `python3 _tools/verify_skill_index.py` → **exit 0**：磁盘 126 技能；§3 分类表 / §4 技能清单 / 附录C 版本表各解析 126 条；missing=0 / phantom=0 / 版本不符=0；三表互账差异=0；8 类游离=0；description 非空缺失=0；旧路径违规=0。
- 行数：三目标 SKILL.md 500 / 500 / 500 行；三新 reference 47 / 44 / 43 行（均 ≤200）；写后受控 md **7,845** 个（写前 7,841 + 3 新 reference + 1 留痕）。
- `git diff --cached --check` → **exit 0**（无空白错误）。
- `python3 _tools/two_layer_audit.py --staged` → **exit 0**：两层索引机检：增量 · 扫描 7205 个 md · 已拆自洽 3 个 · HARD 0 · WARN 0。
- 暂存范围：精确 `git add --` 本轮 17 个文件（13 改 + 4 新），无 `git add -A`；`git status --porcelain` 无未暂存残留。
