# 学习轮 r1269A：hook 确定性采样 / 置信度晋级 / Windows 后台进程存活

> 2026-12-12 r1269A。批前基准：本地 HEAD `20117a0d`（r1268 批末之后另有 `f6ec3b26` 采购 skill、`20117a0d` CrossDesk），工作区干净；`.workbuddy/memory` 最新仍为 `2026-12-08.md`（12-09 之后无新增）→ 判重基线 = 全库 806 个 .md/.py/.json/.yaml/.txt 文件（含 A/B/C 全部历史）。

## 一、22 站逐站实拉（A 轮首拉 + 定点重试）

| # | 信源 | 结果 | 体量/字符 | 备注 |
|---|---|---|---|---|
| 1 | Dify blog | OK（重试第 1 次） | 423,498 | 首拉 ReadTimeout |
| 2 | n8n docs | OK | 512,094 | |
| 3 | LangFlow docs | OK（重试） | 45,757 | 首拉超时 |
| 4 | Activepieces blog | OK | 146,684 | |
| 5 | Make blog | FAIL | 36 | 403，连续多批 |
| 6 | Pipedream docs | OK | 209,368 | |
| 7 | Anthropic/Claude Code Skills | OK（重试） | 766,986 | 首拉 11.3s 空 |
| 8 | skills.sh | OK（重试） | 920,675 | 首拉 44.2s 超时 |
| 9 | SkillsMP | OK | 396,963 | |
| 10 | Full Stack Skills（Gitee） | FAIL | 36 | 404，地址失效 |
| 11 | 腾讯 SkillHub | OK | 260,069 | |
| 12 | 阿里虾小宝 | FAIL | 58 | DNS 11001 |
| 13 | 智谱 AgentMore | OK | 5,636 | |
| 14 | deeplearning charonhub | FAIL | 36 | 404 |
| 15 | GitHub Trending | FAIL | 72 | 10060 两次；按规则改走 `general_search`，不绕过 |
| 16 | GitHub topics/ai | OK（重试） | 544,423 | 首拉 10060 |
| 17 | docs.openclaw.ai | OK | 304,028 | main 正文提取 |
| 18 | agentskills.io | FAIL | 78 | 10060 两次 |
| 19 | WaytoAGI | OK（第 2 次重试） | 334,944 | 首拉 ConnectionReset |
| 20 | deepseek-plugin.org | OK | 117,832 | |
| 21 | Hugging Face blog | FAIL | 78 | 10060 两次 |
| 22 | ModelScope | OK | 139,641 | |

**合计 15 OK / 7 FAIL**；Flowise 已删不拉。

**Trending 替代取数（6 份当日榜）**：open-repo.com（今日 15 仓库/8.9K 新增）、discoverhub.cn/trend/github/rank（12-12 00:00）、dailytrendsignal.com（Dec 12 简报）、rabbitai.vip/zh（12:36）、datahive.pro（12-12 01:31）、shturl.cc（LangBot 1,555★/24h）。可见新仓库：`affaan-m/ECC`（321.2k，agent harness performance optimization）、`deepseek-ai/deepseek-harness`（293.5k，"Everything is a Plugin"）、`NousResearch/hermes-agent`（270.6k）、`stablyai/orca`（+3,144）、`tiann/iDroid`、`ccch1mneyyy/dsh-Go`、`thesysdev/openui`、`andrewyng/openworker`、`google-labs-code/stitch-skills`、`mvanhorn/last30days-skill`。

## 二、深挖与取点

深挖对象：`affaan-m/ECC`。取 `README.md`（118,539B，SHA `062240ed20d8ebcabec42967c98bc734b79740b8`）与 `skills/continuous-learning-v2/SKILL.md`（SHA `e9968d2f9f748b8b15d1908a4017851cb17f1214`，v2.1.0）。README 中 Hooks/Rules/Skills/Instincts 五类载体分工、SessionStart 注入闸（≤6 条/≥0.7/8K 字符/30 天保留）在 r697C 已落（`wb-context-compressor` KB:5975），本轮不重复；只取"采样机制""晋级门槛""Windows 后台存活"三处增量。

## 三、双键查重（来源标识 + 概念词）

| 词 | 全库命中 | 判定 |
|---|---|---|
| `instinct` | 18（8 文件，主命中 `wb-execute-discipline` KB:2970） | 已覆盖"观察→置信度→原子 instinct→升 skill→项目级防污染"的**骨架**；本轮取置信度四档语义、自动应用阈值 0.7、晋升双条件 2 项目/0.8、项目 ID 哈希来源等**可执行参数**（增量 ≥40%） |
| `confidence scoring` | 3 | 同上，仅作骨架提及 |
| `average confidence` | 0 | 新增 |
| `auto-promotion` | 0 | 新增 |
| `observer-start` | 0 | 新增 |
| `50-80` | 7（全为 RAG 时延/压缩率/命中率） | 非"技能触发概率"角度 → 新增 |
| `Job Object` | 6（`skills-security-check` 杀进程树场景） | 非"父进程退出带走子进程" → 换道 |
| `min_observations` / `duplicate hook` | 0 | 新增（未取点，留候选池） |

## 四、落地三点

| 点 | 内容 | 提升层 | 落点 | 版本 |
|---|---|---|---|---|
| r1269A-1 | 学习采样必须挂必然执行层：技能触发只有 ~50-80% 覆盖，钩子 100% 确定性；覆盖率是机制属性不是模型自觉 | 工作流 / 工具 / 可复用 Skill | `meta/mi-memory` | 2.69.0 → **2.70.0** |
| r1269A-2 | 原子条目 + 置信度四档（0.3/0.5/0.7 自动应用/0.9）+ 升降证据规则 + 项目→全局双条件（≥2 项目且平均 ≥0.8）+ 项目 ID 由 git remote 哈希 + 只导模式不导原文 | 可复用 Skill / 工作流 / 模型 | `meta/mi-memory` | 同上 |
| r1269A-3 | Windows 后台子进程随父 Job Object 关闭被杀：success≠存活，配置回显≠产出；连续 3 次未存活写警告日志；detached 在 Windows 无等价语义 | 工具 / 工作流 / 可复用 Skill | `engineering/ei-reliability` | 3.68.0 → **3.69.0** |

**未采纳**：`duplicate hooks`（插件清单重复声明导致 hook 双跑）——与 r697C 五类载体"单一来源"口径重叠，且属产品注册细节；`min_observations: 20 / run_interval: 5m` 观察者批处理阈值——与 wb-max-token-saver 的"批处理/去零信息样本"同族，无独有增量，留候选池。

## 五、功能套件复核（本轮）

- `wb-ponytail`（454 行）：覆盖"少写代码/先查现成"，无需改。
- `wb-max-token-saver`（359 行，1.210.0）：输出与成本侧完整；本轮 A-2 的"低置信先暂存"属记忆治理侧，不并入门禁，避免职责重叠。
- `wb-context-compressor`（499 行贴红线）：不动。
- 结论：套件无需增删，维持 3 个核心。

## 六、来源

- GitHub `affaan-m/ECC`（321.2k★）：`README.md`（SHA `062240ed20d8ebcabec42967c98bc734b79740b8`）、`skills/continuous-learning-v2/SKILL.md`（SHA `e9968d2f9f748b8b15d1908a4017851cb17f1214`），2026-12-12 经 GitHub 官方工具实拉。
- 当日榜：open-repo.com / discoverhub.cn / dailytrendsignal.com / rabbitai.vip / datahive.pro / shturl.cc（均 2026-12-12 快照）。
- 22 站原始抓取落 `D:\tmp\r1269\a\`（轮末清理）。
