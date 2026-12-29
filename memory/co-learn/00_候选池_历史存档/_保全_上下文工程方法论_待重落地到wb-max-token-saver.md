version: 3.890.0

> **[kb-split-v3] 2026-12-26 两层索引改造**：原有 126 节 / 243,866 B 正文已**逐字外置**到 `_保全_上下文工程方法论_待重落地到wb-max-token-saver_parts/` 下 5 个分片（单片 ≤60,000 B，节不被切断），本文件只保留原始说明 + 分片索引。原文字未改、只换路径。

## 分片索引

| 片 | 文件 | 节数 | 字节 | 首节 | 末节 |
|---:|---|---|---:|---|---|
| 1 | `_保全_上下文工程方法论_待重落地到wb-max-token-saver_parts/001.md` | 30 | 58,000 | context=finite attention budget：硬限制+effective- | 输出 schema 契约与下游免清洗：结构化输出消除 30-60% 生产 agent bug |
| 2 | `_保全_上下文工程方法论_待重落地到wb-max-token-saver_parts/002.md` | 29 | 58,865 | agent 自我审查与代码评审基准：开 PR 前用 code review 审自己 patc | 护栏分层与证据化：Layered Defense、verity receipt、TEE at |
| 3 | `_保全_上下文工程方法论_待重落地到wb-max-token-saver_parts/003.md` | 30 | 58,288 | 结构约束的边界与陷阱：structure snowballing、provider 能力结构 | CI/CD LLM 安全集成与工具生态：shift-left 三阶段、PR 门禁、扫描工具（ |
| 4 | `_保全_上下文工程方法论_待重落地到wb-max-token-saver_parts/004.md` | 31 | 59,544 | 红队披露与合规闭环：90 天窗口、报告标准、残余风险决策（来源：2026 披露框架 + EU | 编码技能开发纪律与加载治理（来源：OpenClaw docs + BetterClaw +  |
| 5 | `_保全_上下文工程方法论_待重落地到wb-max-token-saver_parts/005.md` | 6 | 9,675 | Skill 商店生态与商业化链路（来源：36氪 + 央广网 + 腾讯云 2026 实拉，r6 | 记忆检索与溯源审计（来源：OpenClaw memory citations + nativ |
