---
name: wb-flow-automation
description: 指导 n8n/Make/Pipedream/Activepieces/Dify 等事件驱动工作流的可靠搭建、报错排查、并发队列与迁移。适用：搭定时/webhook 自动化、配置限流与错误工作流、拆分或迁移低代码流程。不适用：本地多步代码规约（转 wb-spec-driven）或定时投递状态审计（转 automation-delivery-contract）。
version: 1.32.18
module: OI
modules: OI,EI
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
- **增量说明**：调用白名单（`This workflow can be called by`）已由 `meta/skill-hardline-and-curator` r1262C-2 覆盖；"子流执行不占套餐额度"已由 `ei-reliability` r1288A-3 覆盖。本条只补**输入契约三模式**、**有错不可调用**、**pin data 构建路径**，重叠约 40%，独有增量 >60%。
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
## r1354B-1 · Langflow 新项目默认自动进 MCP：生成的客户端配置里内嵌着 owner 的 API key
- **★默认动作是"自动暴露"，不是"手动开通"**：新建项目时 Langflow 自动把项目写进 MCP server 配置、把项目里的 flow 当工具发出去（`Langflow automatically adds the project to your MCP server's configuration and makes the project's flows available as MCP tools`）。
- **★鉴权默认开，且配置里带 owner 的 key**：新项目默认用 API key 鉴权，**即使开了 `LANGFLOW_AUTO_LOGIN=true` 也一样**；**生成的客户端配置包含属于项目 owner 的 API key**（`including when LANGFLOW_AUTO_LOGIN=true` / `Generated client configurations include an API key belonging to the project owner`）。→ 判据：**这段 JSON 一旦贴进对话、写进笔记或提交进仓库，等于把 owner 权限交出去**；对外交付只给 endpoint + 一把单独新建的受限 key。
- **★三个开关各自管一件事**：`LANGFLOW_ADD_PROJECTS_TO_MCP_SERVERS=false` 关掉自动注册；`LANGFLOW_MCP_SSE_ENABLED=false` 关掉老 SSE 传输；`LANGFLOW_MCP_SERVERS_LOCKED=true` 让普通用户只能用已配好的 server、不能改配置（`non-superusers can use existing MCP servers that are already configured, but they cannot configure MCP server connections`）。→ 判据：**"谁能改 MCP 配置"和"哪些 flow 被暴露"是两个独立权限面**，只关自动注册不等于收回了已暴露的流。
- **提升层**：工具（MCP 暴露面与凭据边界）／可复用 Skill（配置交付纪律）。触发词：Langflow MCP、API key、AUTO_LOGIN、LANGFLOW_ADD_PROJECTS_TO_MCP_SERVERS、MCP 配置锁定。
## r1354B-2 · flow 变 MCP 工具有两道闸：必须有 Chat Output（全文见 references/knowledge-base.md）
## r1354B-3 · 传输默认 `/streamable`，老 SSE 可以整体 404 掉（全文见 references/knowledge-base.md）
## r1354B-4 · Activepieces 草稿/发布是双轨：published（全文见 references/knowledge-base.md）
## r1354B-5 · 队列优先级与"假延迟"：测试运行插队且不占额度，轮询触发本身就慢 5 分钟（全文见 references/knowledge-base.md）
## 使用顺序（全文见 references/knowledge-base.md）
## r1358A · Pipedream 限流的三个真语义：固定窗口不是等间隔、limit=0（全文见 references/knowledge-base.md）
## r1358B · Activepieces 把 agent 当步骤用：网络判定四条（全文见 references/knowledge-base.md）
## r1358B · Make 场景设置四个会"静默改变行为"的开关（全文见 references/knowledge-base.md）
## r1358C · 子流程是"不烧配额"的复用单元，但要能双向追踪（全文见 references/knowledge-base.md）
## r1359A-1 · 画布是"持续校验态"：保存不等于发布，缺项就是 Publish 的硬闸门（全文见 references/knowledge-base.md）
## r1359A-2 · Dify 插件六类按"代码被谁调用"选型，不按"功能像什么（全文见 references/knowledge-base.md）
## r1359A-3 · 捆绑规则不对称：Model 插件严格不能带货，Tool 插件可以兼做入口（全文见 references/knowledge-base.md）
## r1359B-1 · 事件源是独立的生产者：一份采集喂多个流程，且能被平台外消费（全文见 references/knowledge-base.md）
## r1359B-2 · 长等待不是"挂着等"：暂停时把执行数据落库，恢复时重载续跑（全文见 references/knowledge-base.md）
## r1359B-3 · 恢复 URL 是"逐次执行唯一"的：写死会串号，部分执行会改地址（全文见 references/knowledge-base.md）
## r1359C-1 · 执行数据的"留什么/留多久"是可调的预算：默认只留失败也要主动设（全文见 references/knowledge-base.md）
## r1359C-2 · 人工审批的三个设计位：粒度、通道、拒绝的回传（全文见 references/knowledge-base.md）
## r1359C-3 · 表单是"不接第三方"的人工输入通道：字段即契约，回显即确认（全文见 references/knowledge-base.md）
## r1383A-1 · Make 五种错误处理器是五种"事务立场"，不是重试开关（全文见 references/knowledge-base.md）
## r1383A-2 · Rollback 有硬边界：只回滚 ACID 模块，非事务动作撤不回（全文见 references/knowledge-base.md）
## r1383A-3 · 操作按 bundle 计：一封邮件一次、一次轮询检查也算一次（与 n8n）（全文见 references/knowledge-base.md）
## r1383B-1 · 500 步是"整次运行"的节点执行预算，被 Tool 调用的子流程一起扣（全文见 references/knowledge-base.md）
## r1383B-2 · Code/Template 节点 401 不是权限问题（全文见 references/knowledge-base.md）
## r1383B-3 · 多模态传图默认内嵌 base64，切 url（全文见 references/knowledge-base.md）
## r1383C-1 · 上传是"多道闸取交集"：32 MiB 一值三用，抬上限要连 Nginx（全文见 references/knowledge-base.md）
## r1383C-2 · 限额按"入口+文件类型"分账，不按总大小：15 MB 只管文档（全文见 references/knowledge-base.md）
## r1383C-3 · 三种"看着失败其实不是失败"：硬拒绝、静默降级、前端停摆要分开判（全文见 references/knowledge-base.md）
## r1391C-1 · 迭代是默认行为，不是要"加循环"：节点逐 item 跑（全文见 references/knowledge-base.md）
## r1391C-2 · 批处理三件套：Batch Size=1 逐条、分完批次自带终止、批量夹（全文见 references/knowledge-base.md）
## r1391C-3 · （全文已下沉 references/knowledge-base.md 同名小节）
## r1392A-1 · Code 节点不跑表达式引擎：`Custom n8n（全文见 references/knowledge-base.md）
## r1392A-2 · Code 节点能力边界：默认整批跑一次、碰不到文件与网络、Cloud 只给 crypto/moment · （全文已下沉 references/knowledge-base.md 同名小节，r1505B-2 正文预算下沉）
## r1392A-3 · 数据单元只有 `json` 与 `binary` 两个口袋（全文见 references/knowledge-base.md）
## r1393A-1 · 扇出批的批大小有四个天花板，"切小点更快"并不成立（全文见 references/knowledge-base.md）
## r1393A-2 · 扇出批的重跑与取消是"整批/整表"粒度：幂等要按条目做，不能按批做（全文见 references/knowledge-base.md）
## r1393A-3 · 扇出后的汇总形状决定能不能拿它做判定：成功批也在 signals 里，超时批没有 id · （全文已下沉 references/knowledge-base.md 同名小节，r1505B-2 正文预算下沉）
## r1393B-1 · （全文已下沉 references/knowledge-base.md 同名小节）
## r1393B-2 · HTTP Request 自带分页三模式，`$pageCount（全文见 references/knowledge-base.md）
## r1393B-3 · 幂等键是"给你留的窗口"，不是"永久去重"：12 小时、同请求字节级一致（全文见 references/knowledge-base.md）
## r1394A-1 · 多分支"谁先跑"由画布位置决定，不是连线顺序（n8n v1）（全文见 references/knowledge-base.md）
## r1394A-2 · 能不能事后复盘，取决于四个存档开关而不是"有没有报错"（全文见 references/knowledge-base.md）
## r1394A-3 · 小样本回归：数据集回填法比"逐个手点"快，且不需要先建指标（全文见 references/knowledge-base.md）
## r1394B-1 · 平台限额是一道"先撞墙再想办法"的线：512KB 是默认（全文见 references/knowledge-base.md）
## r1394B-2 · 运行数据留存期就是"能复盘、能重跑"的窗口，过期后连输入输出都没有（全文见 references/knowledge-base.md）
## r1394B-3 · 流式"跑完了吗"要看 `end` 事件，不是最后一个 token（全文见 references/knowledge-base.md）
## r1395A-1 · 运行失败有三种"账"：内存、日志、超时各自一本，别用一个阈值去调 · （全文已下沉 references/knowledge-base.md 同名小节，r1504B-3 正文预算下沉）
## r1395A-2 · 超时只算"流内干活的时间"，排队与等审批不算（全文见 references/knowledge-base.md）
## r1395A-3 · n8n 脏节点：绿色勾是"上次跑过"，不是"这次的数据"（全文见 references/knowledge-base.md）
## r1395B-1 · n8n 流式响应是"两端契约"：触发器设 Streaming（全文见 references/knowledge-base.md）
## r1395B-2 · 数据操作函数的分隔符是分号，空槽必须显式引号才不算"缺值"（全文见 references/knowledge-base.md）
## r1395C-2 · 发布是状态迁移：默认顺手开启，发布失败连旧版一起停（全文见 references/knowledge-base.md）
## r1396A-2 · 调试期改中间值只作用于下游重跑，不改该节点的 Last run 记录（全文见 references/knowledge-base.md）
## r1396B-3 · 跨项目发布把连接降成占位：发布成功 ≠ 可用（全文见 references/knowledge-base.md）
## §r1397C · 平台执行面三节（静态数据的提交时机与作用域 / 执行配额的计数与后果 / 数据表字段语义）——全文见 `references/r1397C_执行状态与配额.md`（本行仅留路由）
## §r1398C · 运行内存预算与表达式空值三态（全文见 references/knowledge-base.md）
## r1407A-1 · 外部调度器包裹：CLI 自己会收信号，仍要包一层硬杀升级（全文见 `references/r1407A-1_外部调度包裹.md`，本行仅留路由）
## r1503B-2 · 无人值守任务要先把"输出契约"写死：最终回复即交付物、静默用精确（全文见 references/knowledge-base.md）
## 正文下沉 r1504B-3（见 `references/knowledge-base.md` §r1504B-3，零丢失）
## 正文下沉 r1505B-2（见 `references/knowledge-base.md` §r1505B-2，零丢失）
## 正文下沉 r1510C-1（见 `references/knowledge-base.md` §r1510C-1，零丢失）
## 正文下沉 r1511B-3（见 `references/knowledge-base.md` §r1511B-3，零丢失）

## r1572A · Kafka 消费者组：分区是并行与顺序的单位，组内一个分区只交给一个消费者（全文见 references/knowledge-base.md）
## r1585B · EDF 最早截止期优先：单处理器抢占式调度的最优准则（全文见 references/knowledge-base.md）
## r1598C · 事件时间与水位线 Watermark：水位线 W(t) 是对「t（全文见 references/knowledge-base.md）
## §r1576B-2 · 周期任务跑满五轮才复查，改动须人确认且明说成本（全文见 references/knowledge-base.md）
## r1578C-3 · 遍历遇到空项就中止会把剩下的全丢掉：跳过、记下、稍后回访（全文见 `references/knowledge-base.md` §r1578C-3，本行仅留路由）
## r1579B-1 · 草稿/笔记的“保存”是整篇替换，不是追加：读一半再整篇写＝丢数据（全文见 references/knowledge-base.md）
## r1581C-4 · 一条坏消息不得拖住所有人：逐条隔离，阻塞只回落到它的发送方（全文见 references/knowledge-base.md）
## r1584B-2 · 停止是终态：已停止的子代理不得因它在等的后台服务退出而“复活”再答一轮（来源：docs.openclaw.ai/releases/2026.12.13（Other Bug Fixes 段，停止的子代理被后台服务退出唤醒条）；逐串命中 `stopped subagent`／`starting another reply`／`independent background service it was waiting for exits`；全文见 references/knowledge-base.md §r1584B-2，本行仅留路由）
## r1585C-4 · 级联只作用自身：归档父项不得连坐子项，“全部”才是显式级联（全文见 references/knowledge-base.md）
## r1614C-3 · GET 交接链接可触发写操作：写链接必须分离并明示“打开即执行”（全文见 references/knowledge-base.md）
