# 2026-12-13 学习轮 r1303C · Run/Task/Dispatch 三层与失败语义与收摊三档与审批人机边界

> 轮次：r1303-C（本批第 3 轮，共 3 轮）｜16 站再次独立重拉（未复用 A/B 轮结论）｜落地 4 点｜提升层：工作流 / 工具 / 可复用 Skill / 模型

## 一、16 站实拉记录（2026-12-13，第三轮独立重拉）

| 站点 | 字节 | 状态 |
|---|---|---|
| docs.dify.ai/en/introduction | 176,234 | OK |
| docs.n8n.io/llms.txt | 81,472 | OK |
| docs.langflow.org | 45,779 | OK |
| activepieces.com/docs/llms.txt | 44,641 | OK |
| pipedream.com/docs | 209,380 | OK |
| code.claude.com/docs/en/skills.md | 111,634 | OK |
| skills.sh | 922,667 | OK |
| skillsmp.com | 396,902 | OK |
| skillhub.tencent.com | 351,214 | OK（较 B 轮 +14B，确认是本轮新抓） |
| charonhub.deeplearning.ai | 39,527 | OK |
| docs.openclaw.ai | 304,364 | OK |
| waytoagi.com | 361,014 | OK（本轮直连成功，未再走 web_fetch） |
| deepseek-plugin.org | 117,714 | OK |
| modelscope.cn | 141,793 | OK |
| uizze.sh | 192,046 | OK（首拉 SSL 握手超时，单站重拉成功） |
| GitHub topic:ai-agents 搜索 | 134,558 | OK |

## 二、深挖与判重

深挖 `stablyai/orca`（179,016★）：`README.md`（SHA `b2d12e793d8c4290e825f8c380f32c6e84d3fdc5`）＋官方文档两页：《Worktrees》`https://orca.dev/docs/model/worktrees`（4,900 字符）、《Orchestration》`https://orca.dev/docs/cli/orchestration`（4,454 字符），均 `web_fetch` 实拉。

判重结论：
- Worktrees 页（worktree 隔离、共享目录、`.worktreeinclude` 复制）与库内 r819B「工作区准入与引用授权」重叠 >60%，**否决整条**。
- Orchestration 页的「通知/取件/完成三态」「被停不自报」「事件驱动唤醒」已被 r1269B-1 / r1243B-2 / r1276A-2 覆盖，只取未覆盖的机制增量。
- 双键检索：`worker_done` 0、`dispatchId` 0（SKILL 层）、`failed only means` 0、`release_pending` 0、`retry-of` 0、`Nested worker depth` 0。

## 三、落地 4 点（全部写入 `engineering/wb-subagent-delegation`）

| # | 独有点 | 提升层 |
|---|---|---|
| C-1 | Run 只做命名空间+收件箱、从不调度；Task 六态 pending/ready/dispatched/completed/failed/blocked；Dispatch 是 `worker_done` 的生命周期权威；回报必须带 taskId+dispatchId；台账链接解析到「当前 dispatch」；完成信号不许发组地址 | 工作流 / 可复用 Skill |
| C-2 | `failed` 只表示「没干完」（无权限/无环境）；干完但结果差记 `succeeded`，问题在 body 列全 | 工作流（回报语义） |
| C-3 | 收摊三档 release / keep-open / close：release 归档可查输出后只关协调者自己的终端；`release_pending`/`release_unknown` 不许用宽口径 `terminal close` 兜底；`--retry-of` 默认复用失败工作区；嵌套层数默认 4，停 worker 连带停 helper | 工具 / 工作流 |
| C-4 | 权限提示只有人能批，`deny` 必须写明替代做法；只有「报告/提问/停止」才唤醒父，常规进度用 `note`（≤500 字符）不唤醒 | 工作流（人机边界）/ 模型（不轮询省上下文） |

行数：`wb-subagent-delegation` 330 → 352（version 2.69.0 → 2.69.1），距 500 硬线仍有余量。

## 四、功能套件复核

`wb-ponytail` 462 / 1.115.0、`wb-max-token-saver` 451 / 1.219.2、`wb-context-compressor` 494 / 4.77.0 —— 覆盖无缺口，本轮不动。

## 五、清理

C 轮原文落 `%TEMP%\r1303\C_sites`（16 个 txt），连同 A/B 目录与三个脚本在批末一并删除。
