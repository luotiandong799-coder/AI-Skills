version: 3.293.0

> **[kb-split-v3] 2026-12-26 两层索引改造**：原有 126 节 / 242,781 B 正文已**逐字外置**到 `_保全_回归与并发治理方法论_待重落地到wb-agent-evaluation_parts/` 下 5 个分片（单片 ≤60,000 B，节不被切断），本文件只保留原始说明 + 分片索引。原文字未改、只换路径。

## 分片索引

| 片 | 文件 | 节数 | 字节 | 首节 | 末节 |
|---:|---|---|---:|---|---|
| 1 | `_保全_回归与并发治理方法论_待重落地到wb-agent-evaluation_parts/001.md` | 31 | 58,493 | Token 预算分配公式：total=model_max×0.85（预留 15% 输出）·  | Spec-Driven feature loop 与验证先于自主性：Plan→Impleme |
| 2 | `_保全_回归与并发治理方法论_待重落地到wb-agent-evaluation_parts/002.md` | 30 | 58,948 | spec 是主要 artifact 与 spec 未覆盖即补 spec：diff 可再生 s | MCP 工具面工程：渐进发现三层、工具合并、薄服务器前置（来源：Model Context  |
| 3 | `_保全_回归与并发治理方法论_待重落地到wb-agent-evaluation_parts/003.md` | 29 | 59,651 | MCP 服务器工程规范：结构化日志、超时与输出限制、优雅关闭、错误分类（来源：LobeHub | 多模态对抗攻击：最窄最不设防通道、并发注入、联合优化（来源：arXiv 2609.09404 |
| 4 | `_保全_回归与并发治理方法论_待重落地到wb-agent-evaluation_parts/004.md` | 32 | 59,205 | 模型路由范式与级联：单决策 vs 顺序升级、偏好二元优化、质量估计器（来源：RouteLLM | 自然语言建 flow 与 agent 执行链（来源：Activepieces + Zapie |
| 5 | `_保全_回归与并发治理方法论_待重落地到wb-agent-evaluation_parts/005.md` | 4 | 7,024 | Agent 场景模型与技能化差异（来源：腾讯云 Agent 开源模型盘点 + Anthrop | 检索问题先查检索再怪模型（来源：Future AGI + Atlan + RAG attri |
