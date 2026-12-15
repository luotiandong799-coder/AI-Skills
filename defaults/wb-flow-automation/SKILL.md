---
name: wb-flow-automation
description: >-
  低代码/事件驱动工作流平台的可靠用法（n8n / Make / Pipedream / Activepieces / Dify）。当任务涉及搭自动化、定时抓取、
  webhook 触发、跨应用串联、工作流报错排查、队列与并发/限流配置、子流程拆分、平台迁移或平台关停时使用。覆盖错误工作流与
  告警证据链、错误通知去重、并发与队列语义、子工作流输入契约、平台生命周期与数据导出。触发词：n8n、Pipedream、Make、
  Activepieces、Dify、自动化流程、workflow、webhook、子工作流、并发上限、队列溢出、限流、错误工作流、平台关停。
version: 1.0.0
module: AUTO
modules: AUTO
---

# wb-flow-automation（事件驱动工作流的可靠用法）

## 适用边界

- **适用**：用 n8n / Make / Pipedream / Activepieces / Dify 搭个人自动化（定时抓取、表单/webhook 触发、跨应用写入、通知推送），以及这些流程的报错排查、并发与队列调参、子流程拆分、平台迁移。
- **不适用**：长事务的 Saga 补偿、断点续跑、死信队列设计 → 走 `ei-reliability`；子 agent 委派与回执 → 走 `wb-subagent-delegation`；平台选择只涉及"装什么工具"的治理 → 走 `wb-tool-governance`。
- **硬规则**：任何"自动写外部系统"的流程，先定**幂等键 + 并发度**，再谈重试；平台默认值几乎都不是"有序执行"。

## r1354A-1 · 错误工作流的告警证据链是残缺的：触发节点出错时没有 execution.id/url，只有 retryOf 才带重试标记

- **★错误处理是一个独立工作流，不是主流程里的一个分支**：n8n 在工作流设置里指定 Error Workflow，它必须以 `Error Trigger` 开头，可被多个工作流复用（`The error workflow must start with the Error Trigger` / `You can use the same error workflow for multiple workflows`）。→ 判据：**告警逻辑集中一份，别在每个流程里各写一遍通知节点**。
- **★三类字段不是"总是有"**：`execution.id` 与 `execution.url` 都依赖"执行已落库"，而**主流程的触发节点自身失败时工作流根本没执行**，这两个字段直接缺失；`execution.retryOf` 只在"这次是失败执行的重试"时出现（`requires the execution to be saved in the database` / `only present when the execution is a retry of a failed execution`）。
- **★触发节点失败的载荷形状不同**：错误发生在触发节点而非后续阶段时，`execution{}` 信息更少、`trigger{}` 信息更多（`There's less information in execution{} and more in trigger{}`）。→ 判据：**告警模板不能假定 execution.id 一定存在**，要按"触发期失败 / 执行期失败 / 重试"三型分别取证据；否则告警发出去了却点不进现场。
- **★要"故意失败"用 Stop and Error 节点**：让流程在自定条件下失败并触发错误工作流（`force executions to fail under your chosen circumstances`）。→ 判据：**用显式失败节点做告警链路自测**，比等真实故障更可控。
- **提升层**：工作流（告警证据链）／工具（n8n Error Trigger 字段语义）。触发词：Error Trigger、error workflow、execution.retryOf、trigger 节点失败、Stop and Error。

## r1354A-2 · 子工作流的输入契约三选一：字段定义 / JSON 示例 / 全收；有错就调不动，构建期靠 pin data

- **★输入模式是三个真实选项**（`Define using fields below` / `Define using JSON example` / `Accept all data`）：字段型把"调用方必须提供什么"写成可校验的输入项；JSON 示例用样例对象声明类型；全收型不声明任何必填项，**子流程必须自己处理缺失与不一致**。→ 判据：**被多个父流程调用的子流程用字段型；一次性复用用 JSON 示例；全收型只给"数据形状确实不定"的场景，并显式写缺失处理**。
- **★子工作流自身有错，父流程调不动**（`Sub-workflow mustn't contain errors ... the parent workflow can't trigger it`）。→ 判据：**先让子流程单独跑通再挂父流程**，否则父流程的失败会指向错误的位置。
- **★构建期用真实数据靠 pin**：把父流程设为 `Save successful production executions = Save`，跑一次父流程，再从历史执行加载数据、钉在子流程触发节点上（`pin example data in the trigger node`）。→ 判据：**没有真实输入就不要在子流程里"猜字段"**；先取一次真数据再调结构。
- **增量说明**：调用白名单（`This workflow can be called by`）已由 `meta/knowledge-governance` r1262C-2 覆盖；"子流执行不占套餐额度"已由 `ei-reliability` r1288A-3 覆盖。本条只补**输入契约三模式**、**有错不可调用**、**pin data 构建路径**，重叠约 40%，独有增量 >60%。
- **提升层**：工作流（子流程拆分）／可复用 Skill（契约模板）。触发词：Execute Sub-workflow、Input data mode、Accept all data、pin data。

## r1354A-3 · 错误通知按"错误 × 流程 × 24 小时"去重，且测试态一律不通知

- **★两类错误都要进同一套通知**：Pipedream 把错误分成**工作流错误**（超时、内存溢出）与**步骤错误**（代码/动作抛错、输入数据错误），两者都触发通知、都能被自定义处理器接住、都能从 REST API 取（`Two types of errors are raised`）。
- **★去重粒度是三元组**：同类错误在**同一流程**内 24 小时最多一封邮件，换一个流程仍会再发（`at most one email, per error, per workflow, per 24 hour period` / `If a different workflow throws a TypeError, you will receive an email`）。→ 判据：**别把"没收到第二封"当成"只错过一次"**；高频错误要自己聚合计数，不能靠邮件条数估故障量。
- **★测试/编辑态不产生任何通知**：未部署流程里的未处理错误既不发电邮，也不投给错误监听器；只有**已部署流程在真实事件上失败**才通知（`will not raise errors as emails, nor are they forwarded to error listeners`）。→ 判据：**"我本地测了没问题"证明不了线上告警通**；上线后必须用一次受控失败验证通知链路。
- **★要异步审计就轮询 REST API**：把错误当数据拉走，而不是靠人读邮件（`Fetch errors asynchronously using the REST API`）。
- **提升层**：工作流（告警去重与上线验收）／工具（Pipedream 错误面）。触发词：error notifications、duplicate errors、test mode、REST API errors。

## r1354A-4 · 默认并发是无序并行：竞态覆盖不报错，队列溢出直接丢事件，限流是固定窗口

- **★默认没有顺序保证**：事件并行处理，收到的顺序不等于执行顺序，**两个事件同时写同一行会互相覆盖且不抛错**（`no guarantee that they will execute in the order in which they were received` / `one event can overwrite data from another event (and no error will be thrown)`）。→ 判据：**凡"读-改-写同一目标"的自动化，必须把并发降到 1**（单 worker，未处理事件排队按序跑），否则丢数据是静默的。
- **★限流是固定窗口，不是间隔**：设定"每 5 秒最多 1 次"只保证**任意固定 5 秒窗口内不超过 1 次**，不保证两次执行相隔 5 秒（`fixed window throttling ... doesn't mean that executions will occur 5 seconds apart`）。→ 判据：**要"均匀间隔"得自己在流程里加延迟**，别把限流当节拍器。
- **★队列有上限，溢出是丢事件不是积压**：免费档每流程最多排队 100 个事件；超出后**事件丢失并报错、发错误邮件**（`Up to 100 events will be queued` / `events will be lost`）。→ 判据：**给入口加"积压计数"监控**，队列满前的告警比错误邮件更早。
- **★队列只服务事件源触发**：原生 HTTP / cron / SDK / email 触发**不走事件队列**（`Event queues are not currently supported for native workflow triggers`）。→ 判据：**别以为给 HTTP 入口设了并发限制就等于有了排队缓冲**；高频 webhook 要在入口侧自己做去重与限流。
- **提升层**：工作流（并发/队列设计）／工具（Pipedream Execution Controls）。触发词：concurrency、race condition、throttling、fixed window、queue size、events will be lost。

## r1354A-5 · 平台会关停：先看生命周期条款，导出的是结构不是凭据

- **★事实**：Pipedream 公告 **Workflows 与 String 于 2027-03-31 关停**，进入维护模式（不再接受新注册/订阅、不再发新功能）；**全部 Workflows 数据（含连接账号的凭据与 OAuth token）于 2027-04-30 永久删除**；订阅在关停日自动取消并按比例退款（`will shut down on March 31, 2027` / `permanently deleted by April 30, 2027, including the credentials and OAuth tokens` / `issue a prorated refund`）。
- **★导出只给结构**：官方导出工具按项目下载**工作流结构 JSON**（`download the structure of your workflows as JSON, one project at a time`）。→ 判据：**迁移清单 = 结构 JSON + 凭据重建清单 + 触发方式清单**；凭据不在导出里，必须在删除日前重建到新平台。
- **★选型时把"退出成本"写进决策**：无导出、无停机窗口、数据删除条款模糊的平台，只适合可丢弃的流程。→ 判据：**个人自动化也按"能否在一周内迁走"评估**，别把长期数据（表单、历史执行）只留在单一 SaaS。
- **提升层**：工具选择（平台生命周期）／工作流（迁移演练）。触发词：平台关停、shutdown、export workflows、data deletion、迁移。

## 使用顺序

1. 先定**幂等键**与**并发度**（写同一目标的流程并发=1）。
2. 再定**错误工作流/通知**，并按"触发期失败 / 执行期失败 / 重试"三型检查证据字段。
3. 拆子流程时先写**输入契约**（字段型优先），子流程单独跑通后再挂父流程。
4. 上线后做一次**受控失败**，验证告警真能到达；再确认平台退出路径（导出 + 凭据重建）。
