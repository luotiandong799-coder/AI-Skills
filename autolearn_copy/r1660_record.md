# 豆包自动学习轮 r1660 交接记录

- **任务**：TaskID 19235033904642 定时任务「豆包自动学习轮｜13 模块实拉学习」
- **轮号**：r1660（写前最大 r1659 为抖音图文增量轮，不占 13 模块轮转位；上一 13 模块轮 r1658）
- **模块**：EI / VI / RI（13 模块固定序列 TI→DI→EI→VI→RI→MI→KI→CI→OI→PI→SI→AI→PDI；KI 论文域排除；r1658 用 PDI/TI/DI 后顺延）
- **主题**：跨文件算术 exactly-once Replay Horizon / 引用验证裁判方向性偏差校准 / DCB 教训是假设门控反事实记忆
- **提交**：`bc8642f683c33b2dcfe290602d47edefa449bc6d`（本地 main，未推送；`git push` 仅 1 次 exit 128）
- **提交时间**：2026-12-27 21:55:48 +0800
- **提交者**：doubao <doubao@local>
- **提交信息**：learn(r1660): 跨文件ReplayHorizon与引用裁判校准与DCB 3独点
- **改动规模**：17 files changed, 357 insertions(+), 29 deletions(-)
- **Patch**：`/home/user/Doubao/chats/auto-learn/r1660.patch`（113792 bytes，`git format-patch -1 --stdout bc8642f`）
- **状态**：**待本机实例/WB 并入**（云端无 GitHub 写凭证；不重试、不强推）

## 一、提交信息

```
bc8642f bc8642f683c33b2dcfe290602d47edefa449bc6d
Author: doubao <doubao@local>
Date: 2026-12-27 21:55:48 +0800
Subject: learn(r1660): 跨文件ReplayHorizon与引用裁判校准与DCB 3独点
```

最近 4 条本地提交：

```
bc8642f learn(r1660): 跨文件ReplayHorizon与引用裁判校准与DCB 3独点
6534c86 learn(r1659): 平台互斥路由·影分身十保一·430样本胜率榜 3独点
8eccb33 learn(r1658): ReliabilityHorizon与CertID与LLM决策分析边界 3独点
8b2dfca learn(r1657): 知识镜像逆过滤·prompt canary·grader 历史回放 3独点
```

## 二、改动文件清单（17 个：13 改 + 4 新）

```
M	00_做前预读_共学三方纪律.md
M	00_总目录_所有AI入口.md
M	_toc/变更记录/2026-12_p5.md
M	engineering/ei-reliability/SKILL.md
M	engineering/ei-reliability/references/knowledge-base.md
A	engineering/ei-reliability/references/r1660A_跨文件算术exactly-once违例ReplayHorizon.md
M	engineering/vi-fact-verification/SKILL.md
M	engineering/vi-fact-verification/references/knowledge-base.md
A	engineering/vi-fact-verification/references/r1660B_引用验证裁判方向性偏差与校准.md
A	memory/co-learn/doubao/2026-12-27/2026-12-27_学习轮r1660_三轮实拉_EI_VI_RI_跨文件ReplayHorizon与引用裁判校准与DCB.md
M	meta/ri-retrospective/SKILL.md
M	meta/ri-retrospective/references/knowledge-base.md
A	meta/ri-retrospective/references/r1660C_教训是假设与门控反事实记忆DCB.md
M	module-memory/00_技能分类总表.md
M	module-memory/EI/MEMORY.md
M	module-memory/RI/MEMORY.md
M	module-memory/VI/MEMORY.md
```

统计：

```
00_做前预读_共学三方纪律.md              |   6 +-
 00_总目录_所有AI入口.md                     |  10 +-
 _toc/变更记录/2026-12_p5.md                    |   8 ++
 engineering/ei-reliability/SKILL.md                |  12 +-
 .../ei-reliability/references/knowledge-base.md    |   2 +
 ...�文件算术exactly-once违例ReplayHorizon.md |  56 ++++++++
 engineering/vi-fact-verification/SKILL.md          |  12 +-
 .../references/knowledge-base.md                   |   2 +
 ...B_引用验证裁判方向性偏差与校准.md |  53 ++++++++
 ...�件ReplayHorizon与引用裁判校准与DCB.md | 143 +++++++++++++++++++++
 meta/ri-retrospective/SKILL.md                     |  12 +-
 meta/ri-retrospective/references/knowledge-base.md |   2 +
 ...C_教训是假设与门控反事实记忆DCB.md |  53 ++++++++
 module-memory/00_技能分类总表.md             |   6 +-
 module-memory/EI/MEMORY.md                         |   3 +
 module-memory/RI/MEMORY.md                         |   3 +
 module-memory/VI/MEMORY.md                         |   3 +
 17 files changed, 357 insertions(+), 29 deletions(-)
```

## 三、收尾机检结果

| 检查 | 命令 | 结果 |
|---|---|---|
| 技能缺口审计 | `python3 _tools/skill_gap_audit.py` | exit 0：126 个 SKILL.md；硬缺口 0 / 软告警 0；frontmatter/name/description/本地引用/重复标题/KB 同步通过 |
| 模块分类 | `python3 _tools/module_classify.py --check` | exit 0：[OK] 十三模块分类一致：13 模块主标签 126 个 / 全库 126 个 SKILL.md |
| 技能索引对账 | `python3 _tools/verify_skill_index.py` | exit 0：126 技能；§3/§4/附录C 各 126 条；missing=0 phantom=0 版本不符=0；三表互账差异=0；8 类归档 0 游离；description 非空 0 缺失；旧路径违规 0 |
| 暂存区空白/冲突检查 | `git diff --cached --check` | exit 0（提交前，无输出） |
| 暂存区两层索引审计 | `python3 _tools/two_layer_audit.py --staged` | exit 0：增量扫描 7,189 个 md；已拆自洽 3 个；HARD 0 / WARN 0 |

行数：`engineering/ei-reliability/SKILL.md` 500 行、`engineering/vi-fact-verification/SKILL.md` 500 行、`meta/ri-retrospective/SKILL.md` 500 行（各追加 5 行、删 5 个空行，无内容删减）；新 reference 分别 55 / 52 / 52 行；留痕 143 行。

## 四、Push 结果与分叉说明

- `GIT_TERMINAL_PROMPT=0 timeout 120 git push origin main` → **exit 128**（唯一一次尝试，日志 `/home/user/Doubao/chats/auto-learn/r1660_push.log`，83 bytes）：

```
fatal: could not read Username for 'https://github.com': terminal prompts disabled
```

- 分叉：`git rev-list --left-right --count HEAD...origin/main` = `32	3`（本地 ahead / origin ahead）。
- `origin/main` 最新：`2d0c20c feat(r1633): DI/AI/PDI 三轮实拉 — DAPP · Novelty Search · Copula 尾部相依`。
- 本地 `main` 与 `origin/main` 先前已分叉（含本会话 r1658 `8eccb33` 与并发提交 r1659 `6534c86` 等）；本轮未 reset、未 merge、未强推，未改动他人在途产物。
- 待本机实例/WB 具备 GitHub 写权限时并入：可用本记录附带的 `r1660.patch`（以及此前 r1658 patch 等）按需合并/重放；不要 force push。

## 五、本轮留痕全文

# 2026-12-27 学习轮 r1660 三轮实拉（EI / VI / RI）：跨文件 exactly-once Replay Horizon · 引用验证裁判方向性偏差校准 · DCB 教训是假设门控反事实记忆

- 触发：TaskID 19235033904642 定时任务；用户原话「现在试试 然后把自动学习任务启动」——换号继承后恢复豆包侧自动学习，接续云端 r 系列。
- 写前基线：本地 HEAD `6534c86`（r1659 抖音图文增量轮，非 13 模块轮转）；分支 `main`；受控 md **7,828** 个。`git pull --ff-only` 因本地 r 系列链与 `origin/main` 分叉失败；未 reset、未合并、不改他人产物，本轮基于本地 HEAD 续跑；工作树开工时干净。
- 轮号：开工核对最大留痕 r1659（抖音增量轮）→ 本轮 **r1660**。轮转：固定序列 TI→DI→EI→VI→RI→MI→KI→CI→OI→PI→SI→AI→PDI（KI 论文域排除）；上一 13 模块轮 r1658 已用 PDI/TI/DI，从 DI 之后顺延取 **EI / VI / RI**；r1657/r1659 均抖音增量轮，不占轮转位。
- 预读：`00_做前预读_共学三方纪律.md`、`memory/co-learn/doubao/00_做前预读_指针.md`、`00_DeepLearningAI每日学习规则.md`、`memory/co-learn/doubao/00_换号继承_先读我.md`；另读 `2026-12-26_豆包换号上下文继承包.md`、r1658 留痕、r1659 增量留痕与三目标技能 KB。近三日留痕：豆包 73/29/29 份、workbuddy 0/10/0 份。
- 实拉汇总：网页/PDF/API **14 条**（200×14；含 2 组弃选候选，最终采用 EALT1/V/R 各 3 条）；GitHub 仓库页/README **30 条**（200×30；含弃选候选邻近仓 8 条，最终 EI 邻近 3 仓、VI 4 仓、RI 4 仓）；GitHub Search API **16 成功查询**（200×16；S11 一次 403 限流不补）；证据目录 `r1660_sources/`（fetch_web.tsv / fetch_gh.tsv / gh_search.tsv / dedup_before.txt / 原始 .bin 与提取 .txt / gh JSON）。

## 一、信源实拉表（网页/PDF/API）

| ID | URL | HTTP | Bytes | SHA1_12 | Note |
|---|---|---|---|---|---|
| E1_abs | https://arxiv.org/abs/2612.37815v2 | 200 | 43202 | 1877c557bf6b | 弃选候选（prefix-cache） |
| E2_html | https://arxiv.org/html/2612.37815v2 | 200 | 302831 | 7c0b51cdd7c8 | 弃选候选（prefix-cache） |
| E3_pdf | https://arxiv.org/pdf/2612.37815v2 | 200 | 447465 | 70bbdd3660e2 | 弃选候选（prefix-cache） |
| EALT1_abs | https://arxiv.org/abs/2611.31298v1 | 200 | 43869 | 8c9c8801fcd1 | 选定 EI |
| EALT1_html | https://arxiv.org/html/2611.31298v1 | 200 | 152322 | 278a1c810c66 | 选定 EI |
| EALT1_pdf | https://arxiv.org/pdf/2611.31298v1 | 200 | 253417 | a0e72f8bab6b | 选定 EI |
| EALT2_abs | https://arxiv.org/abs/2611.28341v1 | 200 | 42646 | 92065c04077e | 弃选候选（工具失败编造） |
| EALT2_html | https://arxiv.org/html/2611.28341v1 | 200 | 169354 | 4a9f8a19864b | 弃选候选（工具失败编造） |
| V1_abs | https://arxiv.org/abs/2607.08700v1 | 200 | 42659 | b7d5470ea8ee | 选定 VI |
| V2_html | https://arxiv.org/html/2607.08700v1 | 200 | 164790 | 543cdabf833a | 选定 VI |
| V3_pdf | https://arxiv.org/pdf/2607.08700v1 | 200 | 372202 | e48ce4fc4ac4 | 选定 VI |
| R1_abs | https://arxiv.org/abs/2612.36782v1 | 200 | 41297 | 842bafa704cd | 选定 RI |
| R2_html | https://arxiv.org/html/2612.36782v1 | 200 | 193712 | 6bd2577d9cf2 | 选定 RI |
| R3_pdf | https://arxiv.org/pdf/2612.36782v1 | 200 | 1534376 | 08023c3a2bdd | 选定 RI |

## 二、GitHub Search API 检索表

| ID | Query | HTTP | Bytes | SHA1_12 | Total |
|---|---|---|---|---|---|
| S1_EI | LLM prefix cache collapse | 200 | 11957 | 29b2d2eb811e | 2 |
| S2_EI | vLLM prefix caching benchmark | 200 | 48169 | 9d301d6bedcf | 73 |
| S3_EI | agent serving KV cache | 200 | 47541 | 68ce3bf84b36 | 36 |
| S4_EI | SGLang prefix cache | 200 | 46636 | 7debbbb8313e | 57 |
| S5_VI | citation verifier LLM | 200 | 46863 | aa107718b0f4 | 949 |
| S6_VI | deep research citation evaluation | 200 | 46591 | c3579ae0e587 | 26 |
| S7_VI | source attribution benchmark | 200 | 47632 | 925a18eaacf0 | 61 |
| S8_RI | reflective memory LLM agent | 200 | 43876 | 20a076e28799 | 9 |
| S9_RI | counterfactual reflection agent | 200 | 16642 | fdaa7ce7396f | 3 |
| S10_RI | agent experience memory lessons | 200 | 45544 | 7de9cb942a1f | 13 |
| S11_EI | exactly-once violation static analysis | 403（ERR） | 0 | HTTP Error 403: Forbidden |  |
| S12_EI | Kafka exactly-once idempotency checker | 200 | 55 | 119407a3b745 | 0 |
| S13_EI | payment pipeline idempotency key TTL | 200 | 55 | 119407a3b745 | 0 |
| S14_EI | checkpoint replay idempotency | 200 | 18202 | d64b5bbed553 | 3 |
| S15_EI | exactly once stream processing checker | 200 | 55 | 119407a3b745 | 0 |
| S16_EI | idempotency key expiration | 200 | 11147 | 4e9856b7e0a6 | 2 |
| S17_EI | exactly-once semantics | 200 | 57626 | 49ac148c4ea7 | 157 |

说明：S1–S4 为 EI 初选（prefix-cache）的检索，后因与 r1462B-3 重复弃选；S12/S13/S15 total 0，S14 total 3（低星通用作业/回放练习）、S16 total 2（低星玩具仓），S17 total 157（generic exactly-once 仓，实拉 3 个邻近仓）；S11 403 限流不重试。S5/S6/S7 total 949/26/61（VI）；S8/S9/S10 total 9/3/13（RI）。

## 三、GitHub 同类仓库/README 实拉表

| ID | URL | HTTP | Bytes | SHA1_12 | Note |
|---|---|---|---|---|---|
| GHEI1_page | https://github.com/AkshatValse/surviving-llm-stampede | 200 | 340902 | 333a28bf47c1 | 弃选候选邻近仓（prefix-cache） |
| GHEI1_readme | https://raw.githubusercontent.com/AkshatValse/surviving-llm-stampede/trap/arxiv/README.md | 200 | 22846 | f7aea14ddd5c | 弃选候选邻近仓（prefix-cache） |
| GHEI2_page | https://github.com/pku-lemonade/TokenCake | 200 | 375014 | dfd5763ccade | 弃选候选邻近仓（prefix-cache） |
| GHEI2_readme | https://raw.githubusercontent.com/pku-lemonade/TokenCake/main/README.md | 200 | 10722 | 6d1ce8183839 | 弃选候选邻近仓（prefix-cache） |
| GHEI3_page | https://github.com/Naloam/agent-serving-sim | 200 | 246662 | 3c56091d4614 | 弃选候选邻近仓（prefix-cache） |
| GHEI3_readme | https://raw.githubusercontent.com/Naloam/agent-serving-sim/main/README.md | 200 | 4923 | 21ff0d991b09 | 弃选候选邻近仓（prefix-cache） |
| GHEI4_page | https://github.com/a-viscode/context-economics | 200 | 319460 | 444fe2fadb9c | 弃选候选邻近仓（prefix-cache） |
| GHEI4_readme | https://raw.githubusercontent.com/a-viscode/context-economics/V1.1.0/README.md | 200 | 18771 | 7967fca6cfb2 | 弃选候选邻近仓（prefix-cache） |
| GHVI1_page | https://github.com/serenakeyitan/citation-check-skill | 200 | 250572 | de058f877eac | VI 同类仓 |
| GHVI1_readme | https://raw.githubusercontent.com/serenakeyitan/citation-check-skill/main/README.md | 200 | 4360 | ead70cad3098 | VI 同类仓 |
| GHVI2_page | https://github.com/federicodeponte/opendraft | 200 | 315207 | ef20a9c2f663 | VI 同类仓 |
| GHVI2_readme | https://raw.githubusercontent.com/federicodeponte/opendraft/master/README.md | 200 | 5721 | 1de43218a31f | VI 同类仓 |
| GHVI3_page | https://github.com/yibol9768-alt/deep-research-arena | 200 | 332673 | 867967626208 | VI 同类仓 |
| GHVI3_readme | https://raw.githubusercontent.com/yibol9768-alt/deep-research-arena/main/README.md | 200 | 16516 | e8a7a00d9ad3 | VI 同类仓 |
| GHVI4_page | https://github.com/arrase/deepresearch | 200 | 313216 | b97becbac758 | VI 同类仓 |
| GHVI4_readme | https://raw.githubusercontent.com/arrase/deepresearch/main/README.md | 200 | 10093 | adebb221695e | VI 同类仓 |
| GHRI1_page | https://github.com/Fergana-Labs/stash | 200 | 319375 | 45452cdeb1e5 | RI 同类仓 |
| GHRI1_readme | https://raw.githubusercontent.com/Fergana-Labs/stash/main/README.md | 200 | 3617 | f8b5f11597e6 | RI 同类仓 |
| GHRI2_page | https://github.com/fabbrik/AgentExperience.NET | 200 | 445387 | eac8ce25c69c | RI 同类仓 |
| GHRI2_readme | https://raw.githubusercontent.com/fabbrik/AgentExperience.NET/main/README.md | 200 | 28761 | 8ad3787b49b1 | RI 同类仓 |
| GHRI3_page | https://github.com/samarth70/ParamMem | 200 | 254325 | 2c638281202a | RI 同类仓 |
| GHRI3_readme | https://raw.githubusercontent.com/samarth70/ParamMem/main/README.md | 200 | 2727 | 078401ddaa66 | RI 同类仓 |
| GHRI4_page | https://github.com/yuzushi-dev/Relic | 200 | 374046 | ed9fc05b1be1 | RI 同类仓 |
| GHRI4_readme | https://raw.githubusercontent.com/yuzushi-dev/Relic/master/README.md | 200 | 14464 | 219bb625e66a | RI 同类仓 |
| GHEI5_page | https://github.com/lydtechconsulting/kafka-transactions | 200 | 206865 | 3d2a8a6e4ce0 | EI 邻近仓（Kafka exactly-once/retry） |
| GHEI5_readme | https://raw.githubusercontent.com/lydtechconsulting/kafka-transactions/main/README.md | 200 | 651 | cc9dab1cf066 | EI 邻近仓（Kafka exactly-once/retry） |
| GHEI6_page | https://github.com/hailstorm-hs/hailstorm | 200 | 247709 | c1546dd534f0 | EI 邻近仓（Kafka exactly-once/retry） |
| GHEI6_readme | https://raw.githubusercontent.com/hailstorm-hs/hailstorm/master/README.md | 200 | 2990 | abf696d03813 | EI 邻近仓（Kafka exactly-once/retry） |
| GHEI7_page | https://github.com/ksingh11/Kafka-Retry-Router | 200 | 248506 | b2460a109486 | EI 邻近仓（Kafka exactly-once/retry） |
| GHEI7_readme | https://raw.githubusercontent.com/ksingh11/Kafka-Retry-Router/master/README.md | 200 | 3860 | e0e541b6e641 | EI 邻近仓（Kafka exactly-once/retry） |

## 四、深挖来源与关键事实

### r1660A（EI）跨文件算术：Exactly-Once 违例的 Replay Horizon

- 来源：Abhishek Sharma（Senior Member, IEEE），arXiv:2611.31298v1 [cs.SE] 2026-11-21，*The Defect Is in the Arithmetic Between the Files: Static Detection of Exactly-Once Violations in Payment Pipelines*（EALT1 abs/HTML/PDF 均 200：43,869 / 152,322 / 253,417 B）。
- 模型：Flink checkpoint+Kafka 事务只保证系统内 exactly-once；外部支付调用在提交协议之外，只剩支付商幂等键。`H = cp + pause + down + restart + δ(down+restart) + max_s Λ_s`（checkpoint 间隔/最小暂停/最长停机假设/重启延迟/排空系数/源声明迟到界）。示例：cp=60s、restart=30s、txn.timeout=900,000ms、down=45min、key=24h → H=1.54h 但事务需 46.5min > 15min。
- 检查：SC001–SC007 结构类 + SC100–SC106 时长类；SC100 未声明 provider key 寿命报缺证不假设；SC106 无应用层解法——`cp+down+restart ≤ transaction.max.timeout.ms`（Kafka 默认 900,000ms，接受 900,000、拒 900,001；cp60/restart10 下 down>13.8min 无解）。每条是充分条件，不是正确性证书。
- 实证：630 条生成流水线（21 mutations×3 seeds，150 negatives）630/630 正确、0 FP（60 边界 + 60 decoys 全对）；515 findings 按证据跨度 245/60/210（1/2/3 文件），305 条时长 findings 中 210 条需 3 文件、最佳单文件只看 35/305（11.5%）；335 条可生成 witness、335/335 复现预测 observable、245/335 真双扣（两条规则因反例降级 medium）；16 条真实 Kafka 3.9.0 KRaft+SIGKILL+key 过期 live witness 16/16，never-forget 对照不双扣；故障注入最长 5min 见 15%、30min 59%、4h 71%、12h/48h 100%；960 组扫描 86.7% 至少 1 finding（作者明说非 prevalence）。
- GitHub 同类：S17 实拉 GHEI5 `lydtechconsulting/kafka-transactions`（Spring Boot 事务演示）、GHEI6 `hailstorm-hs/hailstorm`（Haskell exactly-once 流处理）、GHEI7 `ksingh11/Kafka-Retry-Router`（Kafka 事务重试路由）；三者都只做机制演示/实现，**未检出跨文件 replay-horizon 静态检查器**。

### r1660B（VI）引用验证裁判校准：Directional Bias 先于 Scalar F1

- 来源：Ethan Leung, Elias Lumer, Corey Feld, Austin Huber, Vamse Kumar Subbiah, Kevin Paul，arXiv:2607.08700v1 2026-07-09，*Do You Need a Frontier Model as a Citation Verifier? Benchmarking Rubric LLMs for Deep-Research Source Attribution*（V1/V2/V3 均 200：42,659 / 164,790 / 372,202 B）。
- 基准：1 份长报告 25 主题 → 624 条 attribution-citation pair；约 60% 经 19 策略对抗编辑；8 个 LLM judge×3 模型族评 624 relevance + 624 factual = 1,248 rubric decisions，全部人工复核、378 条多裁判分歧人工裁决（263 relevance / 115 factual）；gold pass rate：链接可达 98.4%（HTTP 200，确定性）、来源相关 79.3%、事实支持 18.4%（刻意压低）。
- 结果：来源相关 F1 0.700（Sonnet 4.6）–0.908（GPT-5-mini，κ=.636，第三便宜）；事实支持 8 个 judge CI 全重叠（GPT-OSS-120B 0.649 [.56,.72] 至 Opus 4.6 0.750 [.68,.82]），统计不可区分；成本跨 49×、不预测准确率；Gemini 3.1 Flash Lite 平均 class-balanced F1 .771，可与贵至 8× 者竞争；378 难例上 GPT-5-mini .908→.832、Sonnet .700→.420，事实支持 GPT-5.4-mini .780 领先（全量 .671）。
- 方向性偏差：来源相关 8 个 judge 的预测 pass rate 42.9%–72.0% 全低于 gold 79.3%（偏严）；事实支持 FNR .183（GPT-5.4-mini）–.470（GPT-OSS-120B），对抗编辑检出约 86%–~100% → 主因是拒掉真支持而非放过编造；最不一致对 GPT-5.4-mini 49.2% vs Sonnet 4.6 28.4%（一致率 76.9%，κ=.535）；8 judge 两两一致 76.9%–93.6%。
- GitHub 同类：GHVI1 `serenakeyitan/citation-check-skill`（两遍 claim 提取+核验、精确数字、失败阻断）、GHVI2 `federicodeponte/opendraft`（≥2/3 的 Crossref/OpenAlex/Semantic Scholar 持 DOI 才留）、GHVI3 `yibol9768-alt/deep-research-arena`（judge-free 可达性+quote-match gate 分离 Elo）、GHVI4 `arrase/deepresearch`（原子 evidence+quote+auditor）；都管存在/grounding，**未做方向性偏差校准**。

### r1660C（RI）DCB：把复盘教训当假设，用反事实与无教训对照门控记忆

- 来源：Guokai Chen, Haoran Li, Annan Li, Dou Shen, Xiaomin Yuan, Jinhui Ren，arXiv:2612.36782v1 2026-12-22，*A Lesson Is a Hypothesis: Gated Counterfactual Memory for Co-Evolving LLM Game Agents*（R1/R2/R3 均 200：41,297 / 193,712 / 1,534,376 B）。
- 问题：结果分数不定位该改哪步代码；LLM 反思会 confabulate；只与父代比会混淆“代码改写本身”与教训增量。DCB=Deterministic blame（重启快照、同一批 replicate 随机数比较合法替代动作 `V(s_t,a;r)`，不用 LLM 归因）+ Candidate patches（教训必须编译成补丁，否则 unexpressible 永不入 prompt）+ Broad-spectrum injection（与同父代同提示删掉教训的 lesson-ablated rewrite 同种子对照；组内 BH、单条 Bonferroni）。
- 记忆：五态 committed / contested / neutral / rejected / unexpressible；验证负例与 contested 作为 warning 重注入；注入四类块 committed/contested/validated-negative/failure-signature profile；记忆只影响候选生成，留存仍由可执行 fitness 决定。
- 数字：528 条 Goofspiel-4 / 584 条 Liars’ Dice 教训中显著正效应 44.7% / 29.5%，显著负效应 38.3% / 29.6%；GuanDan A-high straight +46pp（p=.008,N=40）保留，对手 Pair(6) 后 pass 建议 −55pp（p=.008）拒绝；Liars’ Dice 最优程序 .6376→.6499（+0.0122，p=2.1×10⁻⁴），GuanDan .4913→.5155（+0.0242，p≤.10），Goofspiel .6381→.6354（p=.320，负向）；GuanDan 冠军击败 10 bots、综合分 .988、对 fin-njupt 71:9（.887）、Botzone 第 7。
- GitHub 同类：GHRI1 `Fergana-Labs/stash`（采集会话/人纠正→curate lessons→pack skills，README 自认需后续任务核验）；GHRI2 `fabbrik/AgentExperience.NET`（只留自有 check 验证过的经验 + 留 holdout 测是否帮助；README 承认现实任务尚无总体收益、错教训比没有更差）；GHRI3 `samarth70/ParamMem`；GHRI4 `yuzushi-dev/Relic`；**未检出逐教训 lesson-ablated 对照+BH/Bonferroni+五态门**。

## 五、本轮 3 个新真独点（双键全库 0 命中）

| 模块 | 独点 | 一手来源 | 可用判据 | 提升层 | 触发词 |
|---|---|---|---|---|---|
| EI | r1660A Exactly-Once 违例是跨文件算术：Replay Horizon `H=cp+pause+down+restart+δ(down+restart)+max_sΛ_s`，对 provider key TTL/状态 TTL/事务与投递超时/重试窗逐项核不等式；最佳单文件只见 35/305 时长 findings | https://arxiv.org/abs/2611.31298v1 ；https://arxiv.org/html/2611.31298v1 ；https://arxiv.org/pdf/2611.31298v1 | 圈出提交协议外副作用→建带来源事实清单（key TTL 必须 manifest，缺失报 SC100）→算 H 核不等式→witness 同乘压缩因子+never-forget 对照→报充分条件违反不报证明正确；SC106 看 `cp+down+restart ≤ 900,000ms` | 工具 / 工作流 / 可复用 Skill | replay horizon、exactly-once violation、idempotency key lifetime、checkpoint interval、transaction.max.timeout.ms、SC106、witness compression、double charge |
| VI | r1660B 引用验证裁判校准：逐维 F1 掩盖方向性偏差；来源相关全员过严（pred pass 42.9–72.0% vs gold 79.3%），事实支持以 FNR 为主（.183–.470），难例排序翻转 | https://arxiv.org/abs/2607.08700v1 ；https://arxiv.org/html/2607.08700v1 ；https://arxiv.org/pdf/2607.08700v1 | 拆链接可达/来源相关/事实支持三维；人工复核集逐 judge 报 F1、κ、pass-rate drift、FPR、FNR；按维选 judge，CI 重叠不排名；事实支持优先校 FNR；全量+378 难例并报 | 工作流 / 工具 / 可复用 Skill | citation verifier、source attribution、pass-rate drift、directional bias、FNR、FPR、factual support、rubric judge |
| RI | r1660C 教训是假设：DCB 反事实重仿真定位昂贵决策→教训编译成可执行补丁→lesson-ablated rewrite 对照→BH/Bonferroni→五态记忆（保留负例/争议） | https://arxiv.org/abs/2612.36782v1 ；https://arxiv.org/html/2612.36782v1 ；https://arxiv.org/pdf/2612.36782v1 | 每条复盘结论写成可证伪假设+具体决策+可执行改动；反事实或“改哪步哪个选择”定位；与去掉该教训的同流程同种子对照；同批 BH/Bonferroni；不显著 neutral/contested、反向 rejected 留警告；unexpressible 不入记忆 | 工作流 / 可复用技能 / 工具 | A Lesson Is a Hypothesis、Gated Counterfactual Memory、DCB、lesson-ablated control、counterfactual replay、validated negative、contested、unexpressible |

## 六、判重基线

- 写前全库 grep（HEAD `6534c86`）：`The Defect Is in the Arithmetic Between the Files`、`2611.31298`、`replay horizon`、`idempotency key lifetime`、`Do You Need a Frontier Model as a Citation Verifier`、`2607.08700`、`pass-rate drift`、`directional bias`、`A Lesson Is a Hypothesis`、`Gated Counterfactual Memory`、`2612.36782`、`lesson-ablated`、`Goofspiel`、`Liars' Dice` 均 **0 文件命中**。
- 近邻/异义：`staleness bound` 1 处（`research/web-scrape/SKILL.md`，无关）；`SC101` 1 处（`_toc/变更记录/2026-11_p4.md`，无关）；`Citation Verifier` 1 处（2026-10-15 r585B 旧评测条目，无裁判校准）。
- 弃选记录：EI 初选 2612.37815《Short Prompts, Still Trapped》（prefix-cache 亚稳）与 r1462B-3 已落地的 2611.08902 `prefix-cache collapse` 重叠过高，按“已落地跳过”弃选（`prefix-cache collapse` 全库 3 文件；GHEI1-4 只作弃选邻近仓）；备选 2611.28341《When Tools Fail, Agents Fabricate》经比较后未采用（与既有容错/plausible mistake 边界相近，留待后续）。`retry amplification` 已有 r811B deadline 条目，未采用 2608.25403。
- 相邻分工：r1462B-3 prefix-cache collapse、r811B deadline 传播、r1648A CrashMonkey、r1653C DST（EI 均不重叠）；r1645C 横向阅读、r1488A 证据门（VI）；r1655A Continual Search、r1646B AAR（RI）。

## 七、落盘清单

- 技能：`engineering/ei-reliability` 4.0.0→**4.1.0**（500 行）；`engineering/vi-fact-verification` 1.91.0→**1.92.0**（500 行）；`meta/ri-retrospective` 2.74.0→**2.75.0**（500 行）。各追加 5 行路由（删 5 个空行腾位，无内容删减）。
- 新 reference：`engineering/ei-reliability/references/r1660A_跨文件算术exactly-once违例ReplayHorizon.md`、`engineering/vi-fact-verification/references/r1660B_引用验证裁判方向性偏差与校准.md`、`meta/ri-retrospective/references/r1660C_教训是假设与门控反事实记忆DCB.md`。
- KB：三个 `references/knowledge-base.md`（均为两层索引）各追加 r1660A/B/C 路由（不动分片计数）。
- 模块记忆：`module-memory/EI/MEMORY.md`、`VI/MEMORY.md`、`RI/MEMORY.md` 各 3 条。
- 根表：`module-memory/00_技能分类总表.md`、`00_总目录_所有AI入口.md`、`00_做前预读_共学三方纪律.md` 版本同步；`_toc/变更记录/2026-12_p5.md` 追加 r1660 小节。
- 证据：`r1660_sources/`（fetch_web.tsv / fetch_gh.tsv / gh_search.tsv / dedup_before.txt 与原始/提取文件）。

## 八、收尾机检

- `python3 _tools/skill_gap_audit.py` → **exit 0**：126 个 SKILL.md；硬缺口 0 / 软告警 0；frontmatter / name / description / 本地引用 / 重复标题 / KB 同步通过。
- `python3 _tools/module_classify.py --check` → **exit 0**：[OK] 十三模块分类一致：13 模块主标签 126 个 / 全库 126 个 SKILL.md。
- `python3 _tools/verify_skill_index.py` → **exit 0**：磁盘 126 技能；§3/§4/附录C 各解析 126 条；missing=0 / phantom=0 / 版本不符=0；三表互账差异=0；8 类归档=0 游离；description 非空=0 缺失；旧路径违规=0。
- 行数：三目标 SKILL.md 均 500 行（追加 5 行、删 5 个空行腾位，无内容删减）；三新 reference 分别为 55 / 52 / 52 行（均 ≤200）。
- 暂存区附加：`git diff --cached --check` → **exit 0**（无空白/冲突标记问题）；`python3 _tools/two_layer_audit.py --staged` → **exit 0**：增量扫描 7,189 个 md，已拆自洽 3 个，HARD 0 / WARN 0；精确暂存 17 文件（13 改 + 4 新），无 `git add -A`。

