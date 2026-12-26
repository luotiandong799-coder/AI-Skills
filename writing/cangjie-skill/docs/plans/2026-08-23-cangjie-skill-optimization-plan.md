# 仓颉 Skill 优化详细方案

> 版本：Draft v1.3
> 日期：2026-08-24
> 范围：仓颉 Skill 核心蒸馏流水线、单 Skill / Skill Pack 双输出模式、增量迭代、定向修复、数据预处理、视频多模态与 Token 成本
> 本文性质：实施前设计方案，不代表相关功能已经开发完成
>
> **v1.3.1 修订（2026-08-25）**：统一阈值预注册口径（§0/§10.5/§16.14 与 §5.3 对齐）；§0.11 改为按 §10.6 分级处置；Phase 1 补“改写阶段 2—5 产出 Capability Bundle”交付物；新增生成文件本地手改检测；Phase 0 增加宿主锁定与 compact pack 原型产出方式说明；修正 `routing_trace` 示例归属；重要度需附依据；`host_fingerprint` 格式标 TBD。
>
> **v1.3 主要修订**：明确 compact pack 为“1 个来源路由入口 + 少量晋级 Skill”，保证所有未晋级能力仍可运行时访问；修正路线 C 下的缓存与可观测指标；把 `SourceDocument` / `Chunk` 契约留在核心、仅把预处理适配器移出；补齐 Registry v1/v2 兼容策略、Capability 生命周期、Phase 0 交叉试用协议、Phase 2A/2B 排期、干净 worktree 基线冻结、并发与崩溃恢复要求，并加入 4 份 ADR。

> **[kb-split-v3] 2026-12-26 两层索引改造**：原有 22 节 / 133,175 B 正文已**逐字外置**到 `2026-08-23-cangjie-skill-optimization-plan_parts/` 下 3 个分片（单片 ≤60,000 B，节不被切断），本文件只保留全部节标题 + 分片指针（节号/节名仍可寻址）。原文字未改、只换路径。

## 分片指针

| 片 | 文件 | 节数 | 字节 | 首节 | 末节 |
|---:|---|---:|---:|---|---|
| 1 | `2026-08-23-cangjie-skill-optimization-plan_parts/001.md` | 5 | 54,293 | 0. 一页结论 | 4. 目标架构：RIA-TV++ Incremental |
| 2 | `2026-08-23-cangjie-skill-optimization-plan_parts/002.md` | 12 | 59,486 | 5. 详细方案一：P1-工程 Token 优化 | 14. 版本路线建议 |
| 3 | `2026-08-23-cangjie-skill-optimization-plan_parts/003.md` | 5 | 18,408 | 15. 风险与应对 | 19. 参考资料 |

---

## 0. 一页结论

> 正文已外置（原 8,638 B）→ `2026-08-23-cangjie-skill-optimization-plan_parts/001.md`

## 1. 已确认的任务清单

> 正文已外置（原 4,021 B）→ `2026-08-23-cangjie-skill-optimization-plan_parts/001.md`

## 2. 当前仓库基线与关键缺口

> 正文已外置（原 9,505 B）→ `2026-08-23-cangjie-skill-optimization-plan_parts/001.md`

## 3. 在线调研结论与技术选型

> 正文已外置（原 11,250 B）→ `2026-08-23-cangjie-skill-optimization-plan_parts/001.md`

## 4. 目标架构：RIA-TV++ Incremental

> 正文已外置（原 20,789 B）→ `2026-08-23-cangjie-skill-optimization-plan_parts/001.md`

## 5. 详细方案一：P1-工程 Token 优化

> 正文已外置（原 8,431 B）→ `2026-08-23-cangjie-skill-optimization-plan_parts/002.md`

## 6. 详细方案二：蒸馏后增量补充资料

> 正文已外置（原 3,258 B）→ `2026-08-23-cangjie-skill-optimization-plan_parts/002.md`

## 7. 详细方案三：既有 Skill 定向优化

> 正文已外置（原 2,953 B）→ `2026-08-23-cangjie-skill-optimization-plan_parts/002.md`

## 8. 详细方案四：通用数据预处理 Skill（移出主线）

> 正文已外置（原 3,617 B）→ `2026-08-23-cangjie-skill-optimization-plan_parts/002.md`

## 9. 详细方案五：视频蒸馏与视觉理解（移出主线）

> 正文已外置（原 3,655 B）→ `2026-08-23-cangjie-skill-optimization-plan_parts/002.md`

## 10. 新评测体系

> 正文已外置（原 10,114 B）→ `2026-08-23-cangjie-skill-optimization-plan_parts/002.md`

## 11. Agent Skills 规范兼容改造

> 正文已外置（原 2,339 B）→ `2026-08-23-cangjie-skill-optimization-plan_parts/002.md`

## Capability Router

> 正文已外置（原 4,631 B）→ `2026-08-23-cangjie-skill-optimization-plan_parts/002.md`

## 12. 脚本与 Schema 建设清单

> 正文已外置（原 4,440 B）→ `2026-08-23-cangjie-skill-optimization-plan_parts/002.md`

## 13. 实施阶段与交付物

> 正文已外置（原 8,913 B）→ `2026-08-23-cangjie-skill-optimization-plan_parts/002.md`

## 13A. 架构决策记录（ADR）与非功能要求

> 正文已外置（原 5,036 B）→ `2026-08-23-cangjie-skill-optimization-plan_parts/002.md`

## 14. 版本路线建议

> 正文已外置（原 2,002 B）→ `2026-08-23-cangjie-skill-optimization-plan_parts/002.md`

## 15. 风险与应对

> 正文已外置（原 5,460 B）→ `2026-08-23-cangjie-skill-optimization-plan_parts/003.md`

## 16. 明确不建议的方案

> 正文已外置（原 3,012 B）→ `2026-08-23-cangjie-skill-optimization-plan_parts/003.md`

## 17. 第一批开发任务拆解

> 正文已外置（原 4,317 B）→ `2026-08-23-cangjie-skill-optimization-plan_parts/003.md`

## 18. 推荐的第一步

> 正文已外置（原 3,032 B）→ `2026-08-23-cangjie-skill-optimization-plan_parts/003.md`

## 19. 参考资料

> 正文已外置（原 2,497 B）→ `2026-08-23-cangjie-skill-optimization-plan_parts/003.md`
