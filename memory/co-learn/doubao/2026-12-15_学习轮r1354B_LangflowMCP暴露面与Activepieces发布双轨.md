# 2026-12-15 学习轮 r1354B · 低代码平台把流程当成 MCP 工具时的暴露面，以及发布/队列语义

## 本轮动作

- 第 2 轮全量逐站重拉（不复用 A 轮结论）：20 个目标、17 站取到真实内容（合计 4,959,854 字节）：dify 162,975 / n8n 512,231 / langflow 45,779 / activepieces 237,086 / make 861,594 / pipedream 209,380 / anthropic-skills README 5,547 / skills.sh 909,673 / fullstack-skills 537,821 / skillhub 349,101 / 阿里文档 17,174 / deeplearning 146,523 / waytoagi 92,655 / openclaw 304,467 / deepseek-plugin 117,714 / huggingface blog 308,320 / modelscope 141,814。失败 3：skillsmp 403、agentskills 502、agentmore 502（各累计 2 次，未达 10 次，未删源）。
- 深挖 4 篇一手文档（另计）：Langflow `mcp-server` 86,740 字节；Activepieces `flows/versioning` 183,724（正文 1,486 字符）；Activepieces `flows/managing-queues` 213,498；Make `error_handling` 390,995（页面只有目录壳，实式子页 `error-handlers`/`exponential-backoff`/`throw` 全 404，弃用）。
- 落地方式：扩写 `defaults/wb-flow-automation`（1.0.0 → 1.1.0），5 个独点全部落到该技能并同步 KB 镜像；A 轮已建该技能骨架，本轮只做增量章节。

## 双键判重（来源标识 + 概念词）

| 点 | 概念词命中 | 判定 |
|---|---|---|
| r1354B-1 | `LANGFLOW_ADD_PROJECTS_TO_MCP_SERVERS` 0、`MCP 配置锁定` 0；`Langflow` 12 处均 values/batch-run 语境 | 新增 |
| r1354B-2 | `Chat Output` 1（wb-agent-evaluation 评测硬前提，语境不同）、`Edit Tools` 0 | 新增 |
| r1354B-3 | `legacy SSE` 0；`streamable` 4 处（bailian-mcp 端点表、ei-reliability 协议面、mcp-builder、personal-ai-os）均无"默认路径 + 可关"口径 | 增量（重叠<40%） |
| r1354B-4 | `Use as Draft` 0、`Version History` 5 处非发布双轨语义 | 新增 |
| r1354B-5 | `worker`/`排队` 多处为 Pipedream 队列口径，无"测试运行不计额度 + 轮询默认 5 分钟" | 增量（重叠≈30%） |

**判重放弃（不落地）**：
- skills.sh 安全审计三列表（Gen / Socket / Snyk 打架、Pending≠通过、`ui-taste` 与全部 `lark-*` 为 Pending）→ 已被 `system/skills-security-check` r1230B-1「多源安全审计要按维度合读」完整覆盖，纯重复。
- deeplearning.ai The Batch issue-383 WikiTrace 记忆研究（决策摘要 + ≤3 条 insight、复用前三问、回落读摘要与轨迹、gain 65% vs 58%）→ 已被 `meta/mi-memory` r1287A-3 覆盖。
- skills.sh Packs「把公私技能打成一条安装命令」→ 仅概念无机制细节，属数量堆积，淘汰。
- Make Exponential backoff → 与 `ei-reliability` r1282C-2 重试退避同义，纯重复。

## 提升层

- 模型层：0（本轮无模型侧结论）
- 工具层：r1354B-1（MCP 暴露面 + owner key 边界）、r1354B-3（协议暴露面收缩）
- 工作流层：r1354B-2（暴露面筛选 + 工具描述即路由面）、r1354B-4（草稿/发布双轨与不可逆回滚）、r1354B-5（排队原因判定与"假延迟"）
- 可复用 Skill 层：`wb-flow-automation` 新增"要把流程当 MCP 工具卖出去"的检查段，形成"Chat Output 前提 → 逐流勾选 → 换受限 key → 关 legacy SSE → 草稿/发布"的固定顺序

## 功能套件复核

- wb-ponytail / wb-max-token-saver / wb-context-compressor 均不涉及 MCP 工具暴露面或发布双轨，本轮不改。
- `wb-flow-automation` 1.1.0 与 `research/bailian-mcp`（托管 MCP 端点与鉴权）职责切分：后者管"调别人的 MCP"，前者管"把自己的流程暴露成 MCP"。
