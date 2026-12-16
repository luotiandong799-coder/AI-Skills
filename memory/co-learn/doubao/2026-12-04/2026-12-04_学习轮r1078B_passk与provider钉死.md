# 2026-12-04 学习轮 r1078B · pass@k 与 pass^k、provider 钉死、聚类标准误

- 轮次：r1078-B
- 落地：`engineering/wb-agent-evaluation` 1.165.0 → **1.166.0**（3 点）、`engineering/wb-artifact-verification` 2.495.0 → **2.496.0**（1 点，增量并入 r511C 参考解条目）
- commit：`c83f9ed`

## 一、十站逐站第二次重新实拉

| # | 站点 | 结果 | 字节 | hash |
|---|------|------|------|------|
| 1 | SkillsMP | OK | 342,102 | `ed35b2ab1fa3` |
| 2 | deeplearning.ai / The Batch | OK | 146,856 | `b8edd7c864b1`（未变） |
| 3 | Hugging Face Blog | OK | 298,268 | `dcd0553dcb1a` |
| 4 | n8n docs | OK | 496,261 | `38093263c6e1`（未变） |
| 5 | Activepieces docs | OK | 235,239 | `96db44ca4b96` |
| 6 | docs.openclaw.ai | OK | 306,817 | `64f61c8b328c`（未变） |
| 7 | anthropics/skills README | OK | 5,547 | `1fca448ca17c`（未变） |
| 8 | skills.sh | OK | 917,009 | `d0dcbdd80c30`（未变） |
| 9 | WaytoAGI | OK | 369,892 | `2bdc6586c83f`（未变） |
| 10 | Dify docs（顶替已移除的 Make） | OK | 233,885 | `fbf3f1a8b7a4`（未变） |

## 二、深挖

| 源 | 字节/hash | 判定 |
|---|---|---|
| HF《How to build and maintain an agentic evaluation》(2026-11-23) | 403,697 / `af613a0bf96e` | **采纳 4 点** |
| GitHub Trending | 599,251 / `100d7d520275` | 无方法增量 |

## 三、判重双键

| 概念词 | 既有 | 判定 |
|---|---|---|
| pass^k | `wb-execute-discipline` §3698 "非确定性系统用 pass^k" | 重叠约 50%，本条补 pass@k/pass^k 双报差异与选用规则（>40% 增量） |
| 参考解验真 | `wb-artifact-verification` §r511C 已有参考解验评分器 | 本条补第三个反例"捷径"（答案对过程假），增量落地 |
| provider | 全库 826 处，均为模型路由/渠道语境 | 语境不同（评测对照变量），**新落地** |
| 标准误 / 聚类 | 标准误 0 命中；聚类 18 处均非统计口径 | **新落地** |

## 四、落地点与提升层

1. **pass@k 与 pass^k 双报，按"有人复核/无人值守"选主指标**（7/8 vs 1/8）→ 工作流 / 可复用 Skill
2. **模型对比一模型钉一 provider**（11/24 vs 13/24）→ 工作流
3. **标准误按任务聚类**（0.46 ± 0.11；24 次 rollout 不是 24 个独立样本）→ 模型 / 工作流
4. **评分器自检加"捷径"反例**（只查比值会被骗，补每峰拟合参数）→ 工具 / 工作流

## 五、信源健康度

- Make 已按 10/10 规则移出，本轮起以 Dify docs 顶替。
- agentskills.io 仍 502，继续以 anthropics/skills README 顶替。

## 六、清理

本轮抓页 `b1078_*` 共 12 个，批末统一删除。
