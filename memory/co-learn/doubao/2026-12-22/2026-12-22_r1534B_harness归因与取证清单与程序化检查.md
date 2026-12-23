# r1534B · harness 归因 / 端到端取证清单 / 程序化检查与局部修复

时间：2026-12-22（UTC+8）· 轮次：r1534-B · 信源：22 站全量重拉（本轮逐站重新实拉，未复用 A 轮结论）

## 一、22 站逐站实拉（r1534B）

| 站 | 状态/字节 | 备注 |
|---|---|---|
| Dify | 200 / 178,804 | docs.dify.ai/en/home |
| n8n | 200 / 521,659 | docs.n8n.io |
| LangFlow | 200 / 45,779 | docs.langflow.org |
| Activepieces | 200 / 237,032 | /docs/getting-started/introduction |
| Make（退役）| 403 / 5,230 | 复检仍不可用 |
| Pipedream | 200 / 183,600 | 可用（本轮取 /docs/llms.txt 索引，未见新操作级内容）|
| Anthropic | 200 / 322,243 | 区域页，无正文 |
| skills.sh | 503 / 91 | 本轮 503（A 轮为读超时）|
| SkillsMP（退役）| 403 / 5,211 | 复检仍不可用 |
| Full Stack（退役）| 503 / 91 | 复检仍不可用 |
| 腾讯 SkillHub | 200 / 338,767 | 跳 skillhub.cn |
| 阿里虾小宝（退役）| ERR / ConnectionError | 复检仍不可用 |
| 智谱 AgentMore（退役）| ERR / ConnectionError | 复检仍不可用 |
| The Batch | 200 / 146,945 | 周报，无操作级方法 |
| GitHub Trending | 200 / 657,434 | 榜单与 A 轮一致（NOCA 3,282 等）|
| docs.openclaw.ai | 200 / 294,415 | 本轮深挖主线 |
| agentskills.io | 503 / 91 | 同 A 轮 |
| WaytoAGI | 200 / 92,664 | 飞书登录页，无正文 |
| deepseek-plugin.org | 200 / 117,714 | DeepSeek Pulse 新闻/定价页，无操作级方法 |
| Hugging Face Blog | 200 / 312,196 | 本轮主战场 |
| ModelScope | 200 / 142,338 | SPA 壳 |
| charonhub/learn | 200 / 39,092 | 可用 |

可用 13/22。

## 二、深挖页

| 页 | 字节 | 用途 |
|---|---|---|
| HF `adaptionlabs/a-better-harness-can-unlock-smaller-models` | 134,878 | 落地 1 |
| openclaw `concepts/mantis`（evidence manifest / run outcomes / GitHub automation）| 31,888 | 落地 2 |
| HF `ibm-research/programmatic-inference` | 237,767 | 落地 3 |
| openclaw `concepts/context-engine` | 23,632 | 弃：四钩契约已在 r1488A、ci-context |
| openclaw `concepts/mantis-slack-desktop-runbook` | — | 未取：与 landing 2 同轴，增量不足 |
| Pipedream `/docs/llms.txt` 索引 | — | 弃：并发/限额属平台配置，无个人可复用增量 |

## 三、落地三点

| 点 | 文件 | 版本 | 提升层 | 独有增量 |
|---|---|---|---|---|
| 分数归因先分"执行/交付损耗 vs 能力缺口"，harness 四刀 | system/harness-decision-reuse | 1.7.3→1.7.4 | 模型 / 工作流 / 可复用 Skill | `criterion pass rate`、`67.10%`、`bounded file reads` 全库 0 命中 |
| 端到端自动化的取证清单：per-lane expectationMet + 三态结局 | system/browser-automation | 2.9.2→2.9.3 | 工作流 / 可复用 Skill | `expectationMet`、`evidence manifest`、`inconclusive` 作独立结局均 0 命中 |
| 要求编译成 check、失败只重试该调用、检查与修复成对 | engineering/wb-tdd | 1.6.6→1.6.7 | 工作流 / 可复用 Skill | `Mellea`、`自检轨迹`、`程序化推理` 0 命中 |

## 四、弃用

- context-engine：commitTurn 幂等、activeTurnProjection、ownsCompaction、failure isolation 已在 r1488A「上下文引擎四钩契约」与 ci-context 既有节，重叠 >60% 且无 ≥40% 增量。
- progress-drafts / compaction / session-pruning / user-model / parallel-specialist-lanes / retry / memory-provenance：均已有旧节覆盖（详见 r1534A 记录）。
- deepseek-plugin.org：DeepSeek Pulse 为发布与定价播报，操作级方法为零。
- Trending 中 NOCA/GNM/garak/3FS/OpenHack/Vibe-Trading：模型评测、攻击、存储、量化交易，用户不投入。

## 五、功能套件检查

- wb-ponytail 489 / wb-max-token-saver 495 / wb-context-compressor 498：覆盖完整；本轮三点分别落在 harness 归因、端到端取证、运行期检查，与三者无重叠，不增删。
