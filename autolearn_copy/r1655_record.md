# r1655 自动学习轮交接记录

- 轮号：r1655
- 主题：Continual Search 长程根因归因 / LatentRemedy 冲突任务非前缀 KV 缓存复用 / POrchestra 主动式编排（RI / CI / OI）
- commit：`c35c7affbd52b73775c112f4cbd48332fa379424`（parent `8559b14` r1654）
- 分支：`main`（本地领先 `origin/main` 27 个提交）
- 推送：`GIT_TERMINAL_PROMPT=0 timeout 120 git push origin main` 只试 1 次，exit 128（无 GitHub 写凭证，terminal prompts disabled）；未重试、未强推。**待本机实例/WB 并入**。
- patch：`/home/user/Doubao/chats/auto-learn/r1655.patch`（108100 B，`git format-patch -1 --stdout c35c7affbd52b73775c112f4cbd48332fa379424`）
- 证据目录：`/home/user/Doubao/chats/auto-learn/r1655_sources/`（fetch_web.tsv / fetch_gh.tsv / gh_search.tsv / dedup_before.txt / 原始 .bin/.txt/JSON）

## 一、改动文件清单（17 个：13 改 + 4 新）

- `"00_\345\201\232\345\211\215\351\242\204\350\257\273_\345\205\261\345\255\246\344\270\211\346\226\271\347\272\252\345\276\213.md"`
- `"00_\346\200\273\347\233\256\345\275\225_\346\211\200\346\234\211AI\345\205\245\345\217\243.md"`
- `"_toc/\345\217\230\346\233\264\350\256\260\345\275\225/2026-12_p5.md"`
- `defaults/ci-context/SKILL.md`
- `defaults/ci-context/references/knowledge-base.md`
- `"defaults/ci-context/references/r1655B_LatentRemedy\345\206\262\347\252\201KV\347\274\223\345\255\230\345\244\215\347\224\250.md"`
- `engineering/agent-capability-assembly/SKILL.md`
- `engineering/agent-capability-assembly/references/knowledge-base.md`
- `"engineering/agent-capability-assembly/references/r1655C_POrchestra\344\270\273\345\212\250\347\274\226\346\216\222.md"`
- `"memory/co-learn/doubao/2026-12-27/2026-12-27_\345\255\246\344\271\240\350\275\256r1655_\344\270\211\350\275\256\345\256\236\346\213\211_RI_CI_OI_ContinualSearch\344\270\216LatentRemedy\344\270\216POrchestra.md"`
- `meta/ri-retrospective/SKILL.md`
- `meta/ri-retrospective/references/knowledge-base.md`
- `"meta/ri-retrospective/references/r1655A_ContinualSearch\351\225\277\347\250\213\346\240\271\345\233\240\345\275\222\345\233\240.md"`
- `"module-memory/00_\346\212\200\350\203\275\345\210\206\347\261\273\346\200\273\350\241\250.md"`
- `module-memory/CI/MEMORY.md`
- `module-memory/OI/MEMORY.md`
- `module-memory/RI/MEMORY.md`

## 二、机检结果

| 检查 | 命令 | 退出码 | 结果 |
|---|---|---:|---|
| 技能缺口审计 | `python3 _tools/skill_gap_audit.py` | 0 | 126 SKILL.md；硬缺口 0 / 软告警 0 |
| 十三模块分类 | `python3 _tools/module_classify.py --check` | 0 | 主标签 126/126 |
| 技能索引 | `python3 _tools/verify_skill_index.py` | 0 | 126 技能；三表 missing=0 phantom=0 版本不符=0 |
| 两层索引（staged） | `python3 _tools/two_layer_audit.py --staged` | 0 | 扫描 7175 md；HARD 0 / WARN 0 |
| 空白检查 | `git diff --cached --check` | 0 | 通过 |

## 三、留痕全文

# 2026-12-27 学习轮 r1655 三轮实拉（RI / CI / OI）：Continual Search 长程根因归因 · LatentRemedy 冲突 KV 复用 · POrchestra 主动编排

- 触发：TaskID 19235033904642 定时任务；用户原话「现在试试 然后把自动学习任务启动」——换号继承后恢复豆包侧自动学习，接续云端 r 系列。
- 写前基线：HEAD `8559b14`（r1654，VI/MI/KI 特殊 GitHub 轮已提交）；仓库 `/home/user/Doubao/chats/auto-learn/AI-Skills`，分支 `main`；受控 md 7,811 个。
- 轮号：r1654 之后最大轮号 r1654 → 本轮 **r1655**。轮转：固定序列 TI→DI→EI→VI→RI→MI→KI→CI→OI→PI→SI→AI→PDI（KI 排除），r1654 已用 VI/MI/KI，从 r1653 之后顺延并跳过已用，取 **RI / CI / OI**。
- 预读：`00_做前预读_共学三方纪律.md`、`memory/co-learn/doubao/00_做前预读_指针.md`、`00_DeepLearningAI每日学习规则.md`、`memory/co-learn/doubao/00_换号继承_先读我.md`；近三日留痕豆包 73/29/22 份、workbuddy 0/10/0 份（沿用基线并核对 r1654 留痕）。
- 实拉汇总：网页/PDF/API **23 次**（200×21、429×1、503×1）；GitHub 仓库页/README **20 条**（200×20）；GitHub Search API **10 查询**（200×9、403×1，total_count 读自 JSON）；证据目录 `r1655_sources/`（`fetch_web.tsv` / `fetch_gh.tsv` / `gh_search.tsv` / `dedup_before.txt` / 原始 .bin 与提取 .txt）。

## 一、信源实拉表（网页/PDF/API）

| ID | URL | HTTP | Bytes | SHA1_12 |
|---|---|---:|---:|---|
| R1 | https://arxiv.org/abs/2609.13463v2 | 200 | 44315 | fe08bb218f39 |
| R2 | https://arxiv.org/html/2609.13463v2 | 200 | 637828 | 9c6f360c5679 |
| R3 | https://arxiv.org/pdf/2609.13463v2 | 200 | 624917 | b7722cda0b67 |
| R4 | http://export.arxiv.org/api/query?id_list=2609.13463 | 429 | 14 | 39ce487272af |
| R5 | https://api.openalex.org/works/https://doi.org/10.48550/arXiv.2609.13463 | 200 | 17776 | 60476f090965 |
| R6 | https://arxiv.org/html/2610.21281 | 200 | 309593 | 196fb6af4d39 |
| C1 | https://arxiv.org/abs/2610.18014 | 200 | 42026 | 7b37b5b61842 |
| C2 | https://arxiv.org/html/2610.18014 | 200 | 268914 | 62586599ea2c |
| C3 | https://arxiv.org/pdf/2610.18014 | 200 | 1143370 | 69379625a692 |
| C4 | http://export.arxiv.org/api/query?id_list=2610.18014 | 200 | 3150 | 53e0fdf35f0a |
| C5 | https://github.com/chenzhwsysu57/kvreuse | 200 | 295798 | caafbf61281c |
| C6 | https://raw.githubusercontent.com/chenzhwsysu57/kvreuse/main/README.md | 200 | 9541 | 05c00f80e5cd |
| C7 | https://arxiv.org/html/2612.37607v1 | 200 | 436461 | 9cdc43433ad2 |
| C8 | https://arxiv.org/html/2610.05833 | 503 | 91 | 24b9a495b95c |
| O1 | https://arxiv.org/abs/2610.13485 | 200 | 42493 | 876f3d3ac513 |
| O2 | https://arxiv.org/html/2610.13485 | 200 | 766424 | fb6fbd1a924c |
| O3 | https://arxiv.org/pdf/2610.13485 | 200 | 1115584 | 3228d3efb560 |
| O4 | http://export.arxiv.org/api/query?id_list=2610.13485 | 200 | 3483 | 8cc0f7f77873 |
| O5 | https://github.com/XueyangFeng/POrchestra | 200 | 299390 | 6ac1e29b3583 |
| O6 | https://raw.githubusercontent.com/XueyangFeng/POrchestra/main/README.md | 200 | 8193 | ab0284c3cb6d |
| O7 | https://arxiv.org/abs/2612.03504v1 | 200 | 41765 | 43fb8f38885d |
| O8 | https://arxiv.org/html/2612.03504v1 | 200 | 986571 | 5884c4d862f6 |
| O9 | https://arxiv.org/html/2608.01652 | 200 | 394121 | d8d25db6d4c6 |

## 二、GitHub Search API 检索表

| ID | Query | HTTP | Bytes | SHA1_12 | Total |
|---|---|---|---:|---|---:|
| S1_RI | root cause analysis LLM agent | 200 | 42859 | 85f786645781 | 238 |
| S2_RI | agent failure attribution | 200 | 47324 | ad95030615e3 | 148 |
| S3_RI | MegaRCA | 200 | 55 | 119407a3b745 | 0 |
| S4_CI | non-prefix KV cache | 200 | 33288 | 52e9ccf95b1c | 6 |
| S5_CI | KV cache reuse multi agent | 200 | 44637 | 4370135628b1 | 9 |
| S6_CI | LatentRemedy | 200 | 5449 | 4a5a7bc150ab | 1 |
| S7_OI | proactive agentic orchestration | 403 | 280 | 76042c1809b0 | - |
| S8_OI | POrchestra | 200 | 35180 | fc58ae911bfc | 6 |
| S9_OI | multi-agent orchestration LLM | 200 | 45655 | 4fcbc6ca6f45 | 4307 |
| S10_OI | code as orchestration agent | 200 | 46775 | cc6ce97a5a8d | 654 |

## 三、GitHub 同类仓库/README 实拉表

| ID | URL | HTTP | Bytes | SHA1_12 |
|---|---|---:|---:|---|
| GHR1_page | https://github.com/ag2ai/Agents_Failure_Attribution | 200 | 258796 | f14faf30118b |
| GHR1_readme | https://raw.githubusercontent.com/ag2ai/Agents_Failure_Attribution/main/README.md | 200 | 6135 | d5506bd329ac |
| GHR2_page | https://github.com/TraceElephant/TraceElephant | 200 | 249298 | 6ae44c85db2f |
| GHR2_readme | https://raw.githubusercontent.com/TraceElephant/TraceElephant/main/README.md | 200 | 6275 | 492bd4c31f38 |
| GHR3_page | https://github.com/IcyFeather233/Awesome-LLM-Agent-Trajectory-Analysis | 200 | 418718 | c80b7358845c |
| GHR3_readme | https://raw.githubusercontent.com/IcyFeather233/Awesome-LLM-Agent-Trajectory-Analysis/main/README.md | 200 | 34097 | 8ff607c2f7d0 |
| GHR4_page | https://github.com/evalvitals/evalrx | 200 | 287311 | ddd399101d5e |
| GHR4_readme | https://raw.githubusercontent.com/evalvitals/evalrx/main/README.md | 200 | 5381 | 0d92366e6520 |
| GHC1_page | https://github.com/XingjianZhang-dev/safe-kv | 200 | 378878 | ccfa786990ac |
| GHC1_readme | https://raw.githubusercontent.com/XingjianZhang-dev/safe-kv/main/README.md | 200 | 25405 | f248bb14ad02 |
| GHC2_page | https://github.com/dbsxfz/kv_reuse_fails | 200 | 243447 | e947ae067c3a |
| GHC2_readme | https://raw.githubusercontent.com/dbsxfz/kv_reuse_fails/main/README.md | 200 | 5692 | 438fcd37e74a |
| GHC3_page | https://github.com/Guts1005/AgentKV | 200 | 279495 | b74c5331da5f |
| GHC3_readme | https://raw.githubusercontent.com/Guts1005/AgentKV/main/README.md | 200 | 7960 | 86af6ba166c4 |
| GHC4_page | https://github.com/harshitha-8/kv-agent-memory | 200 | 231401 | 6d6a517660a0 |
| GHC4_readme | https://raw.githubusercontent.com/harshitha-8/kv-agent-memory/main/README.md | 200 | 2351 | 507524df2d31 |
| GHO1_page | https://github.com/FoundationAgents/AOrchestra | 200 | 273653 | 74ed3232ea6c |
| GHO1_readme | https://raw.githubusercontent.com/FoundationAgents/AOrchestra/main/README.md | 200 | 5774 | a5839eeb47a2 |
| GHO2_page | https://github.com/cft0808/edict | 200 | 547836 | 41158ee09ee45 |
| GHO2_readme | https://raw.githubusercontent.com/cft0808/edict/main/README.md | 200 | 33135 | d94d0115b620 |

## 四、深挖来源与关键事实

### r1655A（RI）Continual Search：长程 Agent 根因归因是搜索问题

- 一手：Harsh Raj et al. (Scale AI), arXiv:2609.13463v2，2026-09-11 投 / 2026-09-28 修订；R1/R2/R3/R5 均 200；R4 arXiv API 429 不重试。R2 全文 HTML 637,828B `9c6f360c5679`。
- 评测规模：新提 **MegaRCA-Mix** 50 条人工标注失败 trial（Harbor Index 29 基准/7 域），中位 **286K token / 1.05 MiB**；TRAIL 148 条 100K/430KiB；TELBench 33 条 39K/144KiB；AgentRx 29 条 7.2K/23.9KiB；Who&When 算法生成 126 条 2.4K/8.9KiB。
- 方法：第 1 轮原生 rubric 单轮；第 2–4 轮分叉，**唯一差异**是 Continual Search 要求挑战现有结论+查未解决/未看证据，Passive Continuation 只复核不扩搜。通用提示决策树拼五部分（opening/trust/search/change/answer），仅按「证据是否分文件」「答案单项/列表」选句；翻案规则=只能移到**更早且逐字引文支持**的原因；单项型补扫候选并保留最早从未修复者。
- 结果：MegaRCA-Mix F1 Opus 0.471→0.608（Passive 0.479）、GPT 0.356→0.569（Passive 0.569）；TRAIL W-F1 Opus 0.482→0.543、GPT 0.429→0.494（Passive 0.488/0.459）；TELBench GPT 0.182→0.242、Opus 0.091→0.152。短轨迹反降：AgentRx GPT 0.310→0.241、Who&When GPT 0.516→0.437；Opus AgentRx 0.414→0.379、Who&When 0.373→0.349。
- 预算/证据：TRAIL 上 self-consistency 4 样本 Opus 0.430、成本 $6.52，vs 单轮 0.482/$1.59、CS 0.543/$3.43；Opus 去重 13-gram observation token 20K→24K（CS）/21K（Passive）；推理 effort low→max 无一致收益；长度最高三分位 CS 不再超 Passive（MegaRCA-Mix/TELBench 持平）；短日志无新证据可读。
- 审计：基准缺陷分类器单轮 F1 0.10→CS 0.67（precision 1.00、recall 0.05→0.50），需打开非轨迹工件（系统日志/配置/原始会话）；§7 限制=专有模型 thinking token 不可见、只做可观测记录归因、taxonomy 重叠/标注噪声。
- GitHub 同类：`ag2ai/Agents_Failure_Attribution`（ICML 2025 Who&When，184 条失败，README 6,135B `d5506bd329ac`）、`TraceElephant/TraceElephant`（ACL 2026 全可观测执行轨迹失败归因，README 6,275B `492bd4c31f38`）、`IcyFeather233/Awesome-LLM-Agent-Trajectory-Analysis`（综述清单，README 34,097B `8ff607c2f7d0`）、`evalvitals/evalrx`（失败诊断→验证修复，README 5,381B `0d92366e6520`）；GitHub Search S3 `MegaRCA` total 0。

### r1655B（CI）LatentRemedy：冲突任务下非前缀 KV 缓存复用

- 一手：Zhiwei Chen et al., arXiv:2610.18014v1，2026-10-13；C1/C2/C3/C4 均 200；C2 全文 268,914B `62586599ea2c`；GitHub 官方 `chenzhwsysu57/kvreuse`（C5 295,798B `caafbf61281c`、C6 README 9,541B `05c00f80e5cd`），含训练/评测脚本与 ConflictInstruct 说明。
- 问题：Agent 输入=`task-specific prefix; shared context block; output-requirement suffix`；用 Agent A full prefill 的共享块 KV 直接给 B 用。无推理 ArgKP Full 85.91%→Reuse 2.27%（CacheBlend/EPIC 6.82%）；Deal Full 20.00%、Reuse 3.18%、Repeat 9.09%；Job Full 69.09%、Reuse 7.27%、Repeat 11.36%；现有 repair 最多恢复损失性能 13.50%。有推理：Deal 79.09 vs 100；ArgKP Full 90.00、Relay/CacheBlend/EPIC ~70、KVCOMM 28.64；Repeat 目标指令有推理 Deal 79.09→99.09、ArgKP 70.91→74.09、Job 86.82→92.27，Restate 不稳定（Deal 57.73）。
- 机制：轻量 MLP 把目标前缀最后隐藏状态映射成 n 个 latent tokens，加在复用 KV 块之后（因果注意力同时读目标前缀与共享块），不改 KV/不重算；训练用 full-prefill 输出 `q_full` 对 remedy 的 KL 蒸馏，教师最多续写 64 token；主设置 n=16、30 epochs、batch 8、AdamW、lr 1e-3。ConflictInstruct 由 Evol-Instruct 构建最多 240 个冲突场景（75:25 划分）。
- 数字：ConflictInstruct 上 Qwen3-1.7B/4B/8B 相对最强复用 +6.00/+20.83/+21.14pp；Job 最高 +53.64pp；Qwen3-8B 推理 66.58 vs Full 65.93、无推理 44.47 vs 43.78。TTFT（RTX 5090/Qwen3-4B，共享 4,096）：LatentRemedy 55.24ms、直接复用 52.50ms、Full 227.24ms（-75.7%）；方法自身约 0.2ms，EPIC 18–20ms。消融：1 latent token 已超直接复用（40.56 vs 16.00%），Latent-8 43.61、Latent-16 41.64，Latent-64 推理反而 58.89（Latent-16 62.42）；训练 1/3/5/15 pair 无推理 34.83/42.36/41.64/46.08%。
- 限制：只测 Qwen3-1.7B/4B/8B、单 RTX 5090、≤4,096 token 共享块；其他模型族/大 corpus/多 Agent 并发未知；非零训练 adapter。
- 相邻/GitHub：C7 AttuneKV（arXiv:2612.37607v1）为多 Agent KV handoff 接收端重算/保留排序（436,461B `9cdc43433ad2`）；C8 Request Order Matters HTML 503（91B）弃用不重试；同类 `XingjianZhang-dev/safe-kv`（RAG 非前缀 KV 因果闭包重编码，README 25,405B `f248bb14ad02`）、`dbsxfz/kv_reuse_fails`（多 Agent judge KV 复用失效，README 5,692B `438fcd37e74a`）、`Guts1005/AgentKV`（Delta-RoPE 任意位置复用，README 7,960B `86af6ba166c4`）、`harshitha-8/kv-agent-memory`（KV 记忆，README 2,351B `507524df2d31`）；Search S6 `LatentRemedy` total 1（官方仓）。

### r1655C（OI）POrchestra：主动式编排与 OPOD

- 一手：Xueyang Feng et al., arXiv:2610.13485v1，2026-10-09；O1/O2/O3/O4 均 200；O2 全文 766,424B `fb6fbd1a924c`；GitHub 官方 `XueyangFeng/POrchestra`（O5 299,390B `6ac1e29b3583`、O6 README 8,193B `ab0284c3cb6d`，README 说明单 active subagent、λ=1、OPOD 训练代码/checkpoint 后续发布）。
- 形式化：harness Φ_t=(g_t,C_t,Ω_t,B_t) 子目标/上下文/工具/预算；协调者动作 Delegate/Revise/Stop/Finish；一次只跑一个 active subagent。子 Agent 可主动暂停发三信号 Status（进度/不确定/阻塞）+Request（目标+操作）+Evidence（工具输出），三动作 submit/revise/stop；Revise 改 Task Scope 或 Resource，修订记录追加到本地历史后继续不丢状态。命题 1：只允许结束后重编排时，恢复窗口内可干预概率 ≤min{1,δ/H_min}。
- OPOD：同 backbone 冻结教师 `π_θ+` 读原上下文+H（harness mismatch 与改进建议的自然语言梯度），student `π_θ` 做全词表 reverse KL，仅 `FLAG_t=true`（能归因到此前编排决策，用户中途改需求等排除）；总损失 `L_OPOD=ℓ_RWR+λℓ_OPD`，λ=1；先 SFT 再 on-policy rollouts；命题 2：归因噪声有界时 λ>0 使误差低于仅 RWR。
- 数字：总览平均 task success +9.1% 相对最强基线，OPOD 后小 orchestrator 相对已有训练基线平均 +10.0%（摘要）。表1：GAIA2 DeepSeek-V4-Flash 55.5 vs ReAct 44.5（+24.6% 相对），Gemini-3-Flash 53.9 vs 46.9；Table2 Qwen3.5-9B 零样本 67.5/29.7、SFT 72.4/43.8、OPOD 77.9/49.2（GAIA/GAIA2，比 SFT +5.5/+5.4pp）；去 OPD 的 Adaptability/Time 降 7.8/7.9pp；去 RWR 平均降 2.1/3.1pp。成本 GAIA2 DeepSeek-V4-Flash 比 ReAct 高 11.0pp 且每任务 API 成本低 36%；比 Orchestra-o1 高 11.7pp 且成本低 31%。
- 主动 vs 轮询/触发（图3d）：随机撤工具干预下 Proactive 恢复率 92%/均延迟 1.67 步/成本 0.09 CA，Polling(5) 86.0%/2.11/0.23，Polling(10) 70.0%/5.81/0.11，Polling(20) 28.0%/12.86/0.03；端到端 GAIA2 Proactive 55.5 vs Polling(5) 45.3 / Polling(10) 43.8 / Polling(20) 46.9 / Trigger(end) 42.6 / Trigger(error) 43.0。
- 限制：只优化 orchestrator、子 Agent 固定；单 active 并发反馈全局一致性未测；可请求改目标/工具/上下文/预算，部署需权限边界与人工监督；强模型更能识别何时请求调整。
- 相邻/GitHub：O8 Code as Orchestration（arXiv:2612.03504v1，986,571B `5884c4d862f6`）与 O9 SyncPlan（arXiv:2608.01652，394,121B `d8d25db6d4c6`）；同类 `FoundationAgents/AOrchestra`（子 Agent 四元组 I/C/T/M，README 5,774B `a5839eeb47a2`）、`cft0808/edict`（三省六部多 Agent 制度化审核，README 33,135B `d94d0115b620`）；Search S8 `POrchestra` total 6、S7 403 不重试。

## 五、本轮 3 个新真独点（双键全库 0 命中）

1. **r1655A · RI · Continual Search 长程根因归因**：长程 Agent 失败归因是搜索问题，不是一次判定；第 2–4 轮只改继续指令（CS 挑战结论+搜未读证据 vs Passive 只复核），通用决策树拼提示，翻案须「更早根因+逐字引文」。一手 https://arxiv.org/html/2609.13463v2 ；判据：日志有未读独立文件/工件才做多轮、短轨迹不硬套、按长度三分位/成本同报、13-gram 去重新增证据；提升层：工作流+可复用 Skill；触发词：Continual Search、MegaRCA-Mix、root-cause attribution、根因归因、Passive Continuation、Harbor Index、TRAIL、TELBench、AgentRx、Who&When。
2. **r1655B · CI · LatentRemedy 冲突任务非前缀 KV 复用**：不同目标 Agent 共享 context block 直接复用 KV 会任务身份混淆（无推理可掉 >90%，现有 repair 最多恢复 13.50%）；目标前缀→n 个 task-conditioned latent tokens 接在复用块后+full-prefill KL 蒸馏（n=16，3–5 对样本，+6.00/+20.83/+21.14pp，TTFT 55.24 vs 227.24ms）。一手 https://arxiv.org/html/2610.18014 ；判据：先判目标冲突、先试 Repeat、分无/有推理报 ArgKP/Deal/Job+TTFT、latent 1–16 试起、限定已教模型族/≤4k；提升层：工作流+可复用 Skill+工具；触发词：LatentRemedy、non-prefix KV cache reuse、冲突任务、ConflictInstruct、task-conditioned latent tokens、full-prefill distillation、CacheBlend、KVCOMM、RelayCaching、EPIC。
3. **r1655C · OI · POrchestra 主动式编排与 OPOD**：子 Agent 执行中随时发 Status+Request+Evidence 三信号，用 submit/revise/stop 请求改 harness 四元组；协调者就地 Revise 并把修订写回本地历史保连续；OPOD 用 FLAG 归因+同 backbone 自教师 reverse KL+RWR 做过程监督（Qwen3.5-9B 77.9/49.2；GAIA2 55.5 vs ReAct 44.5、成本 -36%；主动恢复 92%/1.67 步）。一手 https://arxiv.org/html/2610.13485 ；判据：只在易发 harness mismatch 启用、先归因再修订、不高频轮询、评总成功率/延迟/成本、设权限边界与人工监督；提升层：工作流+可复用 Skill+工具；触发词：POrchestra、proactive agentic orchestration、OPOD、On-Policy Orchestration Distillation、harness mismatch、Revise、Delegate、GAIA2、AOrchestra、MAS²。

## 六、判重基线

- 写前判重（2026-12-27T19:11:44+08:00，HEAD `8559b14`）：`Continual Search` 0、`MegaRCA-Mix` 0、`Root-Cause Attribution Is a Search Problem` 0、`2609.13463` 0；`LatentRemedy` 0、`2610.18014` 0、`ConflictInstruct` 0、`task-conditioned latent tokens` 0、`cross-agent KV-cache reuse` 0；`POrchestra` 0、`On-Policy Orchestration Distillation` 0、`OPOD` 0、`2610.13485` 0、`proactive agentic orchestration` 0、`harness mismatch` 0。
- 近邻分工：`root-cause attribution` 0、`failure attribution` 1（Who&When 对照名）；`KV cache reuse` 1（通用提及）；`proactive` 64（通用词）；`postmortem quality` 0；`orchestration policy` 0。均无本机制专节，不混算。
- 证据：完整输出见 `r1655_sources/dedup_before.txt`（tracked_md=7811）。

## 七、落盘清单

- 技能本体：`meta/ri-retrospective` 2.73.0→**2.74.0**（500 行）；`defaults/ci-context` 2.32.0→**2.33.0**（500 行）；`engineering/agent-capability-assembly` 1.48.26→**1.48.27**（500 行；OI 主标签，保留 OI,KI）。
- 新增 reference（均 ≤200 行）：`meta/ri-retrospective/references/r1655A_ContinualSearch长程根因归因.md`（63 行）、`defaults/ci-context/references/r1655B_LatentRemedy冲突KV缓存复用.md`（55 行）、`engineering/agent-capability-assembly/references/r1655C_POrchestra主动编排.md`（62 行）；三技能 `references/knowledge-base.md` 各加路由（后两者为两层索引，仅加直接参考节不动分片字节计数）。
- 模块记忆：`module-memory/RI/MEMORY.md`、`CI/MEMORY.md`、`OI/MEMORY.md` 各追加 3 条 `- ｜2026-12-27｜...（r1655X）` 经验。
- 根表与变更记录：`module-memory/00_技能分类总表.md`、`00_总目录_所有AI入口.md`、`00_做前预读_共学三方纪律.md` 同步三技能版本；`_toc/变更记录/2026-12_p5.md` 追加 r1655 小节。
- 证据目录 `r1655_sources/`（未入仓，含原始 .bin/.txt/TSV/JSON/脚本）；本轮无 GitHub 写凭证，push 只试 1 次，失败即停并生成 `r1655.patch` 与交接记录，注明待本机实例/WB 并入。

## 八、收尾机检

- `python3 _tools/skill_gap_audit.py` → exit 0：126 个 SKILL.md，硬缺口 0 · 软告警 0（frontmatter/name/description/本地引用/重复标题/KB 同步全通过）。
- `python3 _tools/module_classify.py --check` → exit 0：13 模块主标签 126/126，全库 126 个 SKILL.md 一致。
- `python3 _tools/verify_skill_index.py` → exit 0：126 技能；§3/§4/附录C missing=0 phantom=0 版本不符=0；§3 vs §4 差异=0；§4 vs 附录C 差异=0；8 类归档平铺=0；description 缺=0；旧路径违规=0。
- 提交：`git add` 本轮 17 个文件（13 改 + 4 新）→ `git diff --cached --check` exit 0；`two_layer_audit.py --staged` exit 0（扫描全库 md；HARD 0/WARN 0）；`git -c user.name=doubao -c user.email=doubao@local commit -m "learn(r1655): ContinualSearch与LatentRemedy与POrchestra 3独点"`。
- 推送：`GIT_TERMINAL_PROMPT=0 timeout 120 git push origin main` 只试 1 次，exit 128（无 GitHub 写凭证，terminal prompts disabled）；不重试、不强推；生成 `~/Doubao/chats/auto-learn/r1655.patch` 与 `r1655_record.md`，注明**待本机实例/WB 并入**。
