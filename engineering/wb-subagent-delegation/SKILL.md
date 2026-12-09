---
name: wb-subagent-delegation
description: >-
  子Agent委派纪律（Subagent Delegation Workflow）。只有当任务能真正并行或明显提升效率时才调用子Agent；主Agent负责目标、任务拆分、分工、结果汇总；子Agent只处理明确范围，不重复调查他人已负责内容；子Agent返回结构化结果；主Agent统一去重、冲突检查与最终整合；简单任务禁止为"看起来高级"而调用多个Agent。触发词：子Agent、子代理、委派、并行处理、分给几个Agent、多Agent、并行跑、delegate、能不能并行、分工、派活、同时跑、并发、聚合结果、去重整合、等不等子代理、A2A、Agent2Agent、任务终态、contextId、referenceTaskIds、artifact 版本、Agent Card 签名、Agent Card 规范化、推送通知验签、handoff 授权、is_enabled、on_handoff、input_filter、remove_all_tools、nest_handoff_history、多 agent 拓扑、subagents 调用次数、handoffs 成本、AgentWorkflow、Orchestrator agent、Custom planner、五模式编排、manager_llm、ExternalTermination、CancellationToken、ParallelAgent、session.state 写冲突、HandoffMessage、parallel_tool_calls、allow_repeated_speaker、selector_func、candidate_func、Task Ledger、Progress Ledger、MAST、context rot、上下文腐化、compaction、结构化笔记、执行图、消息图、MessageFilterAgent、activation_group、agents as tools、allow_delegation。
version: 2.43.0
agent_created: true
module: OI
modules: OI
---

# 子Agent委派纪律（能一次完成就不要拆多个Agent）

## 核心判断
调用多个Agent是手段不是目的。多数任务主Agent直接做更快、更省、更少出错。**只有"真能并行"或"明显提效"才委派**——这与 `personal-ai-os` 的"最短路径"和 AGENTS §0.12 的反过度流程化一致。

## 何时委派（准入）
满足其一才派：
1. 子任务之间**无依赖**、可真并行（如同时抓 N 个独立来源、同时读 N 个独立文件、同时跑 N 个独立验证）。
2. 单个子任务**明显更重**（长上下文、独立探索），放进主上下文会挤占或串味。
3. 需要**隔离上下文**避免互相污染（如互相矛盾的假设各自验证、互不信任的来源各自取证）。

**禁止**：为"看起来高级"派多个Agent；简单任务（单文件 / 单来源 / 一步到位）派多个Agent；把本可顺序做的串行任务硬拆并行；派出去却无汇总。

## 主Agent职责（四件必须做）
1. **定目标**：一句话说清总目标 + 验收标准；说清"哪些算完成"。
2. **拆 + 分工**：拆成最小独立子任务；每个子Agent的**范围、输入、输出契约、截止产物**写死，且边界**不重叠**。
3. **派发**：用 Agent 工具；prompt **自包含**（含背景、范围、返回格式、明确"不该碰哪些已由他人负责的领域"）。
4. **汇总**：统一**去重、冲突检查、最终整合**成一份交付物，并对受影响结果重新核对。

## 子Agent职责
- 只处理分配到的明确范围，**不重复调查其他子Agent已负责的领域**（派发时显式列出"你不该碰 X/Y"）。
- 返回**结构化结果**，固定字段便于主Agent直接拼接去重：
  - `结论`：直接给答案
  - `关键事实`：事实性内容
  - `证据来源`：出处 / 文件 / 页码 / URL
  - `未覆盖`：哪些没做到
  - `不确定项`：标注假设 / 待验证 / 信息不足
- 失败或超出范围 → **显式回报**，不编造、不静默跳过、不伪装完成。

## 与现有技能分工
| 场景 | 走哪 | 本技能只补什么 |
|---|---|---|
| 领域角色路由（8 岗分派） | `personal-ai-employees` | 它管"派给哪个领域角色"；本技能管"是否 / 如何用 Agent 工具并行做" |
| 跨Agent共享记忆 / 交接 | `agent-guild` | 子Agent共享身份 / 规则 / 记忆走它；本技能管运行时委派纪律 |
| 子任务需规约驱动实现 | `wb-spec-driven` | 每个子任务落地可交给它的计划-实现-验证循环 |
| 子任务内部失败根因 | `wb-debug-loop` | 子Agent内部排障走它，本技能不管具体排障 |

## r1202B-3 · 专线合同五段式：Owns / Does not own / Chat budget / Handoff / Tool posture（来源：OpenClaw `concepts/parallel-specialist-lanes` 249,669B，2026-12-09 r1202B 实拉；逐串命中 `## Does not own` / `Chat budget` / `exact next action` / `Tool posture` / `Use the smallest tool surface that can complete the task`）

- **五段写进常驻 AGENTS.md**：① Owns（这条专线负责什么）；② Does not own（明确交给谁，避免重复调查）；③ Chat budget（快问快答留在聊天；多步/慢/重工具先简短确认，再转后台或子代理，完成回结果）；④ Handoff（目标专线、目标、相关上下文、**精确下一步动作**）；⑤ Tool posture（用能完成任务的最小工具面，不越界跑宽 shell/网络）。
- **判据**：没有 “Does not own” 的专线一定会重复干活；Handoff 缺“精确下一步”只是转发问题不是交接；Tool posture 写不出最小面就说明边界没定。
- **顺序**：先写合同再谈并发/协调器；没有合同的协调器只是把混乱集中起来。
- **提升层**：工作流（多专线分工）/ 可复用 Skill（AGENTS.md 专线模板）。

## 失败处理
- 子Agent失败 / 超时：主Agent先**重试一次并收紧范围 / 澄清输入**；仍失败则主Agent**自己补做该块**或明确标注"未覆盖 + 原因 + 可继续位置"。
- **严禁**：为"继续执行"掩盖子Agent真实失败；把未完成的块伪装成已完成；把冲突块擅自选边不报。
- 整合后必须对**冲突块与受影响结果重新核对**（尤其多个子Agent结论互相打架时）。

> 学习轮/来源条目共 160 节，原文已整段下沉 `references/knowledge-base.md`（按 `rXXXX` 或关键词检索）；正文只保留常驻操作手册。
