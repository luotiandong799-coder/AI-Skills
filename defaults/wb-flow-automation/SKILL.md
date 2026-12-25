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
## r1354B-1 · Langflow 新项目默认自动进 MCP：生成的客户端配置里内嵌着 owner 的 API key
- **★默认动作是"自动暴露"，不是"手动开通"**：新建项目时 Langflow 自动把项目写进 MCP server 配置、把项目里的 flow 当工具发出去（`Langflow automatically adds the project to your MCP server's configuration and makes the project's flows available as MCP tools`）。
- **★鉴权默认开，且配置里带 owner 的 key**：新项目默认用 API key 鉴权，**即使开了 `LANGFLOW_AUTO_LOGIN=true` 也一样**；**生成的客户端配置包含属于项目 owner 的 API key**（`including when LANGFLOW_AUTO_LOGIN=true` / `Generated client configurations include an API key belonging to the project owner`）。→ 判据：**这段 JSON 一旦贴进对话、写进笔记或提交进仓库，等于把 owner 权限交出去**；对外交付只给 endpoint + 一把单独新建的受限 key。
- **★三个开关各自管一件事**：`LANGFLOW_ADD_PROJECTS_TO_MCP_SERVERS=false` 关掉自动注册；`LANGFLOW_MCP_SSE_ENABLED=false` 关掉老 SSE 传输；`LANGFLOW_MCP_SERVERS_LOCKED=true` 让普通用户只能用已配好的 server、不能改配置（`non-superusers can use existing MCP servers that are already configured, but they cannot configure MCP server connections`）。→ 判据：**"谁能改 MCP 配置"和"哪些 flow 被暴露"是两个独立权限面**，只关自动注册不等于收回了已暴露的流。
- **提升层**：工具（MCP 暴露面与凭据边界）／可复用 Skill（配置交付纪律）。触发词：Langflow MCP、API key、AUTO_LOGIN、LANGFLOW_ADD_PROJECTS_TO_MCP_SERVERS、MCP 配置锁定。
## r1354B-2 · flow 变 MCP 工具有两道闸：必须有 Chat Output，工具名与描述就是模型的路由面
- **★Chat Output 是硬前提**：项目里至少要有一条带 Chat Output 组件的 flow，**没有 Chat Output 的流不能当 MCP 工具用**（`A Langflow project with at least one flow that has a Chat Output component` / `The Chat Output component is required to use a flow as an MCP tool`）。→ 判据：**"我建了流但工具列表里没有"**先查这条，不要去查 MCP 客户端。
- **★逐流勾选才是真暴露面**：MCP Server 页（或编辑流时 Share → MCP Server）的 Flows/Tools 列出当前被服务的流，`Edit Tools` 里**取消第一个列的勾选即停止服务**（`To prevent a flow from being used as a tool, clear the checkbox in the first column`）。→ 判据：**调试用流、含写操作（发消息/写表）的流默认不该暴露**。
- **★工具名与描述决定模型何时调用**：官方明说名字和描述帮助 MCP 客户端判断"这些 flow 提供什么动作、什么时候该用"（`Tool names and descriptions help MCP clients determine which actions your flows provide and when to use those actions`）。→ 判据：**描述写"做什么 + 何时用 + 输入什么 + 返回什么"**，不写内部节点与实现细节；名字用动词短语，别用 `flow_1`。
- **提升层**：工作流（暴露面筛选）／可复用 Skill（工具描述模板）。触发词：Chat Output、MCP tool、Edit Tools、tool description。
## r1354B-3 · 传输默认 `/streamable`，老 SSE 可以整体 404 掉
- **★默认只该有一种传输**：项目级 MCP server 默认用 **streamable HTTP，路径 `/streamable`**；SSE 只是兼容回退（`The default project MCP server configuration uses streamable HTTP transport at the URL path /streamable`）。
- **★关掉 legacy 是"返回 404"，不影响 streamable**：`LANGFLOW_MCP_SSE_ENABLED=false` 后**老 SSE 传输及其 message 端点直接 404**，streamable 不受影响（`to return 404 from the legacy SSE transport and its message endpoint. Streamable HTTP is unaffected`）。→ 判据：**自己用就关掉 SSE**，少一个长期暴露的兼容端点；给别人的客户端配置只写 `/streamable`。
- **★公网暴露=多一层入口**：要把本地 Langflow 给远程客户端用，官方路径是 ngrok + authtoken（`ngrok installed and an ngrok authtoken if you want to deploy a public Langflow server`）。→ 判据：**隧道地址等于公网入口**，用完即关；别把带 key 的配置和隧道地址一起发出去。
- **提升层**：工具（网络/协议暴露面收缩）。触发词：streamable HTTP、/streamable、legacy SSE、ngrok、MCP 公网暴露。
## r1354B-4 · Activepieces 草稿/发布是双轨：published 锁死不可编辑，改一行就自动派生草稿
- **★published 版本是冻结的**：草稿模式随便改，**一旦发布，该版本被锁定、不可编辑**（`The published version will be locked and uneditable`）；再去编辑已发布流程，系统**新建一个草稿并把已发布版本拷进去**（`will create a new draft if there is none and copy the published version to the new version`）。→ 判据：**"我改了但线上没变"不是 bug**，线上一直跑 published 版本，草稿不发布就不生效。
- **★回滚是"覆盖草稿"，且不可撤销**：Versions 里选旧版 → `Use as Draft` → `Overwrite`，**旧版替换当前草稿且不可撤销**，线上仍跑原 published，直到你重新发布（`This cannot be undone` / `The live flow keeps running its published version`）。→ 判据：**回滚前先把当前草稿另存/导出**，Overwrite 没有后悔药。
- **★版本状态看颜色不看名字**：版本列表里**黄点=草稿、绿点=已发布**（`the yellow dot marks the draft and the green dot marks the published version`）。→ 判据：**接手别人的流程先看绿点在哪一版**，再决定改哪一版。
- **提升层**：工作流（变更与回滚纪律）／可复用 Skill（发布前检查项）。触发词：Activepieces、Version History、Use as Draft、publish、rollback。
## r1354B-5 · 队列优先级与"假延迟"：测试运行插队且不占额度，轮询触发本身就慢 5 分钟
- **★排队只有两种原因**：项目已达并发上限（新运行等前面跑完），或 worker 全忙（多为自建部署，worker 数由运维定）（`This number is the project's concurrency limit` / `All the workers are busy`）。→ 判据：**先分清是"并发上限"还是"worker 不够"**，两者的解法完全不同。
- **★优先级是平台内置的三档**：**测试运行 High 且不计入并发额度**（让你构建时不排队）、**必须立刻应答的 webhook High**（另一端在等响应）、**其余（含流程调用流程）Normal**（`Test runs ... High, and they don't count toward your limit`）。→ 判据：**用测试运行验证时不会把生产额度占满**，但也别把"测试很顺"当成"生产也顺"。
- **★能取消的只有两种状态**：`Queued` 与 `Paused` 可取消，`Running` 不行（`Only queued and paused runs can be cancelled`）。→ 判据：**卡住的任务先降级为可取消状态**，别指望直接掐掉正在跑的。
- **★轮询触发不是实时的**：按定时器查新数据的触发器（新表格行、新邮件）**默认 5 分钟一次**，事件发生后最长 5 分钟才启动（`By default they check every 5 minutes`）。→ 判据：**"延迟几分钟才触发"先怪轮询间隔，不要怪队列**；要秒级就用 webhook 触发。
- **提升层**：工作流（触发方式与容量判断）。触发词：Activepieces、Queued、concurrency limit、worker、polling trigger、webhook priority。
## 使用顺序
1. 先定**幂等键**与**并发度**（写同一目标的流程并发=1）。
2. 再定**错误工作流/通知**，并按"触发期失败 / 执行期失败 / 重试"三型检查证据字段。
3. 拆子流程时先写**输入契约**（字段型优先），子流程单独跑通后再挂父流程。
4. 上线后做一次**受控失败**，验证告警真能到达；再确认平台退出路径（导出 + 凭据重建）。
5. 要把流程暴露成 MCP 工具时，先查**Chat Output 前提**、逐流勾选暴露面、给对外配置换受限 key；平台改动用**草稿→发布**双轨，别在草稿里当已上线。
## r1358A · Pipedream 限流的三个真语义：固定窗口不是等间隔、limit=0 是暂停、队列满了直接丢（来源：pipedream.com/docs/workflows/concurrency-and-throttling，2026-12-15 r1358A 实拉；逐串命中 `fixed window throttling` / `This doesn't mean that executions will occur 5 seconds apart` / `set the limit to 0` / `Up to 100 events will be queued per workflow` / `events will be lost` / `Event Queue Full` / `Users on paid tiers can increase their queue size up to 10,000` / `limit concurrency to 1 worker`）
- **★固定窗口只保证"窗口内不超过 N 次"，不保证间隔均匀**：设 1 次/5 秒，含义是任意固定 5 秒盒子内最多执行 1 次；两次执行可能分别贴着前窗末尾与后窗开头，看起来像"连发两次"。→ 判据：要均匀节拍得自己在流程里加等待/退避，别把平台限流当节拍器。
- **★limit=0 是"停队开关"**：打开限流并把上限设为 0，队列就不再触发工作流，等于软暂停，可逆；比禁用触发器再改回来更安全。
- **★队列满不是排队，是丢事件**：免费层每工作流 100 条、付费可调至 10,000；超出即丢并报 `Event Queue Full` + 错误邮件。串行（concurrency=1）时来 200 条只留前 100。→ 判据：**调低并发 = 把并发压力转成队列溢出压力**，两者必须一起评估。
- **提升层**：工作流（限流/队列容量判断）。触发词：fixed window throttling、limit 0、Event Queue Full、queue size 100、10,000、concurrency 1。
## r1358B · Activepieces 把 agent 当步骤用：网络判定四条（来源：activepieces.com/docs/agents/in-flows，2026-12-15 r1358B 实拉；逐串命中 `If you can write the rule in one sentence without saying "depends", it's a condition, not an agent` / `Not published yet` / `flows keep running the version that was live` / `While a published flow runs the agent, it can't be deleted or moved to another project` / `Ask for structured output` / `Ask for the fewest fields the next step needs` / `leave AI Model empty`）
- **★一句话能写清规则就不是 agent**：不含"取决于/depends"的单句规则 → 用条件分支；剩下真正要判断的部分才交给 agent。→ 判据：把确定性步骤留给流程，agent 只吃"每次要看情况"的那一段。
- **★agent 有"未发布/已发布"两态，流程只跑已发布版**：未发布 agent 仍是可选列表项但流程跑不了；改完 agent 要从 Configure 面板发布，流程才换新版本，否则继续跑旧版。→ 判据：改完 agent 不生效先查"有没有发布"，不要查流程缓存。
- **★被流程引用的已发布 agent 不能被删/移项目**：对话框会列出引用它的流程（无权读流程的成员只看到计数）；必须先逐流程移除并重新发布流程。→ 判据：删除/迁移被拒是引用保护，不是权限 bug。
- **★要结构化结果，且字段越少越好**：自然语言结果难分支（措辞每跑一次都漂），改要 `category/urgency/needs_human` 这类字段；不下发 `AI Model`（指令、工具、模型都来自 agent）。判据：下游要靠哪个字段路由，就只要那几个字段，多一个字段多一处出错面。
- **提升层**：工作流（流程/agent 分工与版本态）。触发词：agent as step、Not published yet、published flow blocks delete、structured output、AI Model empty。
## r1358B · Make 场景设置四个会"静默改变行为"的开关（来源：help.make.com/scenario-settings，2026-12-15 r1358B 实拉；逐串命中 `If there's an incomplete execution, no new runs are processed until all incomplete executions are resolved` / `Make processes webhooks in parallel` by default / `Your logs will still show that a run happened, but without the actual payload` / `If your incomplete executions folder is full when an error occurs, Make discards the failed data` / `If a scenario starts with an instant trigger, the setting is ignored and the scenario is deactivated immediately` / `By default, Make commits data only when the entire scenario finishes successfully`）
- **★"按顺序处理"会被未完成执行回堵**：开启后每次跑完才起下一次，且只要还有未解决 incomplete execution，新运行一律不处理；webhook 默认是并行的，开了这个开关才排队。
- **★数据保密开关会砍掉排错能力**：开启后执行日志只留"跑过"这件事、不留载荷；官方明说排错选项会非常有限。→ 判据：处理敏感数据才开，开了就别指望从日志复现输入。
- **★incomplete execution 满盘=直接丢失败数据**：该文件夹占套餐存储配额，满了就丢弃且不可恢复。→ 判据：要么扩存储，要么调低错误前停用阈值，别等真丢。
- **★instant trigger 会绕过"错误多少次才停用"**：以即时触发器（webhook）开头的场景，第一条错误就直接停用，该阈值被忽略；且默认是"整场跑完才提交"，中途失败不留部分提交（要部分提交得开 commit after each module）。
- **提升层**：工作流（失败后状态与数据保留）。触发词：process data in order、incomplete executions、keep data confidential、discard data if storage is full、errors before deactivation、commit after each module。
## r1358C · 子流程是"不烧配额"的复用单元，但要能双向追踪（来源：docs.n8n.io/flow-logic/subworkflows，2026-12-15 r1358C 实拉；逐串命中 `Sub-workflow executions do not count towards your plan's monthly executions or active workflow limit` / `When executed by another node` / `passes data back to the Execute Sub-workflow node` / `View sub-execution`）
- **★拆子流程不烧配额**：子流程执行不计入套餐的月度执行额度与活跃工作流上限——把重复段抽成子流程是纯收益，不是成本。
- **★进出各有一个固定接口**：父→子走 `Execute Sub-workflow Trigger`（画布显示 "When executed by another node"），子→父由子流程最后一个节点回传给父流程的 `Execute Sub-workflow` 节点；接口固定，中途节点不参与传值。
- **★要能从两头点进去看**：父子执行可双向跳转 `View sub-execution`；排障必须能拿着一次失败直接下钻，而不是靠日志拼。
- **判据**：同一段逻辑出现第三遍就抽子流程；子流程失败时先查"最后一节点有没有回传"，再查上游参数。
- **提升层**：工作流（结构复用 + 可观测）。触发词：sub-workflow、Execute Sub-workflow Trigger、view sub-execution、不计入执行额度。
## r1359A-1 · 画布是"持续校验态"：保存不等于发布，缺项就是 Publish 的硬闸门（来源：activepieces.com/docs/flows/building-flows，2026-12-15 r1359A 实拉；要点：每次改动自动保存 / 必填字段留空即标记 Incomplete / Publish 保持禁用直到补齐 / 顶部 Complete N steps 一键跳到第一个未完成步骤 / Copy→目标流程右键 Paste After 保留设置且名字自动加 Copy / 步骤可拖进 loop、router 分支内的 +）
- **★每改一步就自动保存，所以"没保存"这个借口不存在**：画布不留未保存草稿，改动立即落库；问题只会在"改了但没发布"。
- **★必填项留空 = 该步标 `Incomplete`，Publish 一直禁用**：发布按钮不是"点一下试试"的入口，而是完整性闸门；顶部 `Complete N steps` 直接跳到第一个未完成步骤。→ 判据：**发布不可点时不要去猜权限或连接器，先看步骤徽标和那条 Complete N steps 计数**。
- **★跨流程复用靠 Copy / Paste After，不是重新搭**：在源流程复制步骤，到目标流程里右键某步选 `Paste After`，设置一并带过来，但步骤名会自动加 `Copy` 后缀。→ 判据：粘贴后先改名，否则日志里两个同名步骤无法区分。
- **★步骤能拖进 loop/router 的分支内**：分支里那个 `+` 是可放置点，把已有步骤拖进去就改变归属，不必删除重建。
- **提升层**：工作流（发布门与画布状态机）。触发词：Incomplete、Publish disabled、Complete N steps、Paste After、auto-save、branch drag。
## r1359A-2 · Dify 插件六类按"代码被谁调用"选型，不按"功能像什么"（来源：docs.dify.ai Choose a Plugin Type 决策表，2026-12-15 r1359A 实拉；要点：出站调用=Tool / 入站被调=Extension(Endpoint) / 替换推理循环=Agent Strategy / 进知识库=Datasource / 上游事件驱动=Trigger / 占模型槽位=Model）
- **★先答一句"这段代码被谁调用"**，类型就定了：**你的代码主动去调外部 → Tool；外部来调你 → Extension(Endpoint)；你要换掉 agent 怎么想 → Agent Strategy；数据被索引进知识库 → Datasource；外部事件推着你跑 → Trigger；占用模型槽位提供推理 → Model**。→ 判据：按"功能属于哪类"选型必错，按调用方向选型一次就对。
- **★工具只是被调用的能力，不是 agent 本身**：除非要改"agent 如何思考/如何循环"，否则一律建 Tool；把编排逻辑塞进 Tool 只会得到一个自己转不动的黑盒。
- **★Distinguishing 的常见混淆**：Datasource 与 Trigger 可以指向同一个外部系统，差别在**消费模式**——Datasource 是"被索引/被检索"，Trigger 是"事件到了就启动"。
- **提升层**：工具（插件选型口径）/ 工作流（编排边界）。触发词：plugin type、Tool、Extension Endpoint、Agent Strategy、Datasource、Trigger、Model provider。
## r1359A-3 · 捆绑规则不对称：Model 插件严格不能带货，Tool 插件可以兼做入口（来源：docs.dify.ai Choose a Plugin Type「Common Questions」，2026-12-15 r1359A 实拉；要点：Model 插件不得捆绑 Tool/Endpoint / Tool 插件可同时暴露 Endpoint，如 Discord 机器人既发消息又收回调）
- **★Model 插件是"只提供推理"的窄口径**：不得同时捆绑 Tool 或 Endpoint；想既供模型又供工具，拆成两个插件。
- **★Tool 插件允许"一进一出"**：同一个插件可以既暴露 Tool（被 LLM 调用，主动发消息）又暴露 Endpoint（接收外部回调），典型是聊天机器人——发消息与收回调本就是一对。→ 判据：**双向能力的服务优先按 Tool+Endpoint 建一个插件**，而不是硬拆成两个再互相找。
- **★权限面随捆绑扩大**：每多暴露一种类型就多一组凭据与入口，拆包的理由是"最小权限"，不是"看起来整齐"。
- **提升层**：工具（插件权限面设计）。触发词：Model plugin bundle、Tool plus Endpoint、Discord bot、least privilege plugin。
## r1359B-1 · 事件源是独立的生产者：一份采集喂多个流程，且能被平台外消费（来源：pipedream.com/docs/sources.md，2026-12-15 r1359B 实拉；逐串命中 `Event sources run as separate resources from your workflow` / `trigger multiple workflows using the same source` / `separate the data produced by a service (the event source) from the logic to process those events` / `access events emitted by sources using … SSE and REST APIs` / `you can add any number of triggers to a workflow`）
- **★事件源不是流程的一部分，是独立资源**：它自己跑采集、自己发事件，一个 source 可以触发任意多个流程。→ 判据：**同一份数据要给三个用途，建一个 source 挂三个流程，而不是建三个流程各轮询一遍**（省配额、省 API 额度、避免三份游标漂移）。
- **★这套模型的价值是把"生产"与"处理"解耦**：采集逻辑改动不影响下游，下游改逻辑不重连账号；职责边界清楚后，排障只需判断"事件有没有进来"。
- **★事件可以被平台外消费**：source 发出的事件能通过 SSE 与 REST API 取走，自有服务不必依赖流程。→ 判据：**要喂自建系统时优先订 source**，别让流程当消息总线。
- **★一个流程可以挂多个触发器**：右上菜单 `Add trigger` 继续加；但事件对象形状随 source 变（RSS 有 `url/title`，日历有标题与起止），下游字段引用要按具体 source 写。
- **提升层**：工作流（采集与处理分层）。触发词：event source、shared source、multiple triggers、SSE、steps.trigger.event。
## r1359B-2 · 长等待不是"挂着等"：暂停时把执行数据落库，恢复时重载续跑（来源：docs.n8n.io Wait 节点，2026-12-15 r1359B 实拉；逐串命中 `When the workflow pauses it offloads the execution data to the database` / `the workflow reloads the data and the execution continues`）
- **★Wait 的本质是"挂起+卸载"**：执行到 Wait 即把执行数据写进数据库、让出进程；条件满足再读回来从中断点继续，数据与上下文一致。
- **★所以长等待不占着 worker，也不怕重启**：跨天审批、隔夜回调这类场景应该用 Wait，而不是循环 sleep 或轮询——后者既烧执行额度又会在重启时丢状态。
- **★恢复条件有四种，选错就是白等**：固定时长、指定时刻、收到 HTTP 调用、收到表单提交；"等外部系统回调"必须选 Webhook 或表单，别用固定时长猜。
- **提升层**：工作流（持久化等待）。触发词：Wait node、offload to database、resumeUrl、pause execution、form submitted。
## r1359B-3 · 恢复 URL 是"逐次执行唯一"的：写死会串号，部分执行会改地址（来源：同上 Wait 节点 On Webhook Call 段，2026-12-15 r1359B 实拉；逐串命中 `generated at runtime` / `unique to each execution` / `you must manually append it to the webhook URL before exposing it` / `Partial executions of your workflow changes the $resumeWebhookUrl` / `runs in the same execution as the Wait node`）
- **★`$execution.resumeUrl` 每次执行现生成且唯一**：同一流程两次执行的地址不一样，不能当固定回调地址下发；一个流程里有多个 Wait，调用地址会按顺序逐个恢复。
- **★多个 Wait 要靠 `Webhook Suffix` 区分，且 Suffix 不会自动进 `$resumeWebhookUrl`**：得手工把后缀拼到 URL 上再对外暴露，否则你不知道回调该唤醒哪一个。
- **★"部分执行"会改变 `$resumeWebhookUrl`**：所以下发 URL 的节点必须和 Wait 在同一次执行里，别把地址当常量存配置。
- **★入口要自己上锁**：认证四选（Basic / Header / JWT / None）、IP 白名单（越界 403）、`Ignore Bots`（挡预览爬虫）、`Limit Wait Time`（超时自动续跑，否则永久挂着）。→ 判据：**恢复 URL 就是一个公开入口**，默认不鉴权等于给流程开了后门。
- **提升层**：工作流（回调入口治理）。触发词：resumeUrl、Webhook Suffix、partial execution、IP whitelist、Ignore Bots、Limit Wait Time。
## r1359C-1 · 执行数据的"留什么/留多久"是可调的预算：默认只留失败也要主动设（来源：docs.n8n.io/hosting/scaling/execution-data，2026-12-15 r1359C 实拉；逐串命中 `EXECUTIONS_DATA_SAVE_ON_ERROR=all` / `EXECUTIONS_DATA_SAVE_ON_SUCCESS=none` / `EXECUTIONS_DATA_SAVE_ON_PROGRESS=false` / `EXECUTIONS_DATA_SAVE_MANUAL_EXECUTIONS=false` / `EXECUTIONS_DATA_MAX_AGE` 336 hours / `EXECUTIONS_DATA_PRUNE_MAX_COUNT` 10,000 / `new`, `running`, or `waiting` status aren't eligible for pruning / Annotated executions ... are never pruned / `EXECUTIONS_DATA_HARD_DELETE_BUFFER` 1h）
- **★"成功也全存"是默认成本，不是能力**：保留面可按四轴切开——失败执行（`ON_ERROR=all`）、成功执行（`ON_SUCCESS=none`）、节点级进度（`ON_PROGRESS=false`）、手动运行（`MANUAL=false`）。→ 判据：**排障靠失败样本，成功样本只用于统计**；量大时把成功执行关掉，需要再按需手动补。
- **★剪枝是两个条件的"或"，不是"与"**：超过 `MAX_AGE`（默认 336h≈14 天）**或**总数超过 `PRUNE_MAX_COUNT`（默认 10,000）就触发，超量时**从最旧删起**。
- **★三类执行免疫**：`new` / `running` / `waiting` 状态不参与剪枝；**带标注（标签、评分）的执行永不删**——这等于给你一支"永久留证的标记"。
- **★删除是两段式且有 1 小时缓冲**：先标记待删、后永久移除，缓冲期内还能取回；不要在缓冲期里误判"数据丢了"。
- **提升层**：工具（存储成本）/ 工作流（可观测取舍）。触发词：EXECUTIONS_DATA_*、pruning、MAX_AGE、PRUNE_MAX_COUNT、annotated executions、hard delete buffer。
## r1359C-2 · 人工审批的三个设计位：粒度、通道、拒绝的回传（来源：docs.n8n.io/advanced-ai/human-in-the-loop-tools，2026-12-15 r1359C 实拉；逐串命中 `require human approval before an AI Agent executes a specific tool` / `Approve` executes with the input specified by the AI / `Deny` … the action is canceled / the AI is informed of the rejection / apply to all tools connected to an AI Agent node, or just selected individual tools / route approval requests to a specific person in Slack / start with human review enabled, then reduce oversight as confidence grows）
- **★粒度：可全量、也可只挂高风险工具**——发消息、改记录、删数据这类不可逆动作单独开审，比给整个 agent 设一道输出闸更精准。
- **★通道可与交互通道分离**：用户在主界面聊天，审批请求可以发到另一个通道里的**具体责任人**；审批人是"能负责的人"，不是"正在用的人"。
- **★拒绝必须回传给模型**：批准时工具按 **AI 自己给的参数**执行（人不改写参数）；拒绝时动作取消，且 AI 要收到"被拒"，否则它会当作成功继续往下走。
- **★信任是逐步收窄的**：官方建议先全开审、随信心提升再放开低风险工具。→ 判据：**上线的默认档应是"审"，不是"放开后出事再补审"**。
- **提升层**：工作流（审批设计）/ 工具（风险分级）。触发词：human-in-the-loop、Approve/Deny、selected tools、approval channel、reduce oversight。
## r1359C-3 · 表单是"不接第三方"的人工输入通道：字段即契约，回显即确认（来源：同上 Wait 节点 On Form Submitted 段，2026-12-15 r1359C 实拉；逐串命中 `On Form Submitted` / `Field Type` Date, Dropdown List, Number, Password, Text, Textarea / `Required Field` / `Respond When` Form Is Submitted, Workflow Finishes / `Form Submitted Text` / `Redirect URL`）
- **★等人工填一个值，不必接 Slack/邮件**：Wait 自带表单模式，字段类型六选（日期/下拉含多选/数字/密码/文本/长文本），`Required Field` 控制能否空着提交。
- **★字段就是输入契约**：表单填什么，下游就拿到什么；要少出错就少设字段、必填项只留真正阻塞的。
- **★响应时机三选**：提交即回（`Form Is Submitted`）、整条流程跑完再回（`Workflow Finishes`）、或用 `Respond to Webhook` 节点自定义；回显方式二选（提示语 `Form Submitted Text` / 跳转 `Redirect URL`）。
- **★表单同样受 Webhook Suffix 规则约束**：多个人工节点要各自加后缀并手工拼接，否则回调唤醒不到正确节点。
- **提升层**：工作流（人工输入节点）。触发词：On Form Submitted、Field Type、Required Field、Respond When、Redirect URL。
## r1383A-1 · Make 五种错误处理器是五种"事务立场"，不是重试开关（来源：help.make.com/error-handlers + skip/retry/resume/commit/rollback-error-handler 五页，2026-12-16 r1383A 实拉；3,239 B / 4,244 B / 5,980 B / 5,242 B / 7,134 B / 8,928 B；逐串命中 `skip the error or the failed bundle` / `substitute output that you define` / `pause a failed bundle, store the error message, mappings and the remaining scenario flow` / `Everything you did right before this error was intentional` / `reverts any changes made by modules that support transactions`）
- **★五个处理器对应五个不同问题**：`Skip` 丢掉出错的那条 bundle、**其余 bundle 继续跑**（`The scenario run continues with the next bundle`）；`Resume` 用你定义的替代值换掉失败 bundle、后面照常；`Retry` 把失败 bundle 抽出暂停、**把错误消息/映射/剩余流程一并存下**，按设置自动或手动重试；`Commit` 停止并提交事务型模块已做的变更（失败 bundle 与其后 bundle 都不再跑）；`Rollback` 停止并回滚事务型模块的变更。
- **★选型先问两句**：这条错数据**要不要留**（留→Commit/Rollback；不留→Skip）、**要不要继续**（继续→Skip/Resume；不继续→Commit/Rollback/Retry）。→ 判据：**"加个重试"只是五分之一**；把"丢一条不影响"的流程挂 Retry，会让队列里堆积无效重试。
- **★Resume 兼作标记位**：官方示例就是把缺失邮箱替换成占位值（`unknown@company.com`）继续跑，靠占位值让下游能识别"这条是补的"。→ 判据：**替代值要可辨认**（前缀/特殊域/独立字段），否则事后分不清真值与补值。
- **提升层**：工作流（错误策略选型）／工具（Make 五处理器语义）。触发词：Skip、Resume、Retry、Commit、Rollback、error handler 选型、占位值。
## r1383A-2 · Rollback 有硬边界：只回滚 ACID 模块，非事务动作撤不回，且定时场景里回滚不计连续错误（来源：help.make.com/rollback-error-handler，8,928 B；逐串命中 `Modules that support transactions are labeled with the "ACID" label` / `Make cannot undo actions made by modules that don't support transactions, like Gmail > Send an email or Dropbox` / `a rollback doesn't count toward the consecutive errors limit and resets the counter` / `the scenario itself will not be disabled`）
- **★"回滚"只覆盖带 ACID 标签的模块**：MySQL、Data Store 这类能撤；**Gmail 发信、Dropbox 上传这类外部副作用撤不回**（`Make cannot undo actions made by modules that don't support transactions`）。
- **★所以回滚不是"撤销键"，是"事务边界"**：把不可撤销的写操作放在回滚段之前 = 一旦回滚，外部系统已经收到副作用而本地数据回退了。→ 判据：**要"要么全成要么全不成"，只能把外部副作用挪到事务成功之后**；否则改用 Commit（确认已做的）或 Retry（原地等重试）。
- **★定时场景里 Rollback 反而不触发熔断**：它不计入"连续错误"上限并**重置计数器**（`doesn't count toward the consecutive errors limit and resets the counter`），场景不会被停用、只在历史里记为错误。→ 判据：**别拿"场景没被停用"当"没出错"**；回滚型错误要么靠错误历史统计，要么自己加告警，否则会一直"安静地失败"。
- **提升层**：工作流（事务边界与告警口径）／工具（ACID 标签）。触发词：Rollback、ACID、不可撤销副作用、consecutive errors、回滚不熔断。
## r1383A-3 · 操作按 bundle 计：一封邮件一次、一次轮询检查也算一次（与 n8n 空轮询不计相反）（来源：help.make.com/operations，5,853 B；逐串命中 `An operation is a single module run to process data or check for new data` / `A module's number of operations depends on the number of bundles it processes` / `5 emails = 5 operations` / `3 files = 3 operations` / `= 1 operation (one per check)`）
- **★"一次操作"= 一个模块处理/检查一次数据**：模块的操作数=它处理的 bundle 数（5 封邮件=5 次、3 个文件=3 次）。
- **★轮询检查本身就算数**：`Watch New Rows` 每次检查=1 次操作，**与是否发现新数据无关**。→ 与 n8n 口径正好相反（n8n 空轮询不计，见 `meta/knowledge-governance` 执行计数条）。→ 判据：**跨平台估预算必须逐平台按自己的计数定义算**，别把"A 平台不计的"当成"B 平台也不计"；高频轮询在该平台就是纯消耗。
- **★iterator 是操作放大器**：数组拆成 N 个 bundle 后，下游每个模块各跑 N 次 → 操作数按项线性放大。→ 判据：**批量处理前先算 项数 × 下游模块数**；能在聚合态里一次算完的，不要拆开逐个跑。
- **提升层**：工具（平台计费口径）／工作流（批量与轮询的成本设计）。触发词：operation、bundle、per check、Watch New Rows、iterator 放大。
## r1383B-1 · 500 步是"整次运行"的节点执行预算，被 Tool 调用的子流程一起扣（来源：docs.dify.ai/en/self-host/deploy/configuration/environments.md，209,427 B，2026-12-16 r1383B 实拉；逐串命中 `WORKFLOW_MAX_EXECUTION_STEPS` `500` / `including nodes inside workflow tools that the run's Tool nodes call` / `Exceeding this terminates the workflow`）
- **★计数单位是"节点执行次数"，不是"流程长度"**：`Maximum number of node executions per workflow run`——循环节点每转一圈、下游每个节点各自计一次，所以 500 步在带迭代的流程里消耗得极快。
- **★子流程不独立预算**：主流程的 Tool 节点调起的 workflow-tool，其内部节点**同样计入同一次运行的 500**（`including nodes inside workflow tools that the run's Tool nodes call`）。→ 判据：**"主流程才 30 个节点"不等于安全**，要把被调子流程的节点数×调用次数一起算；超限结果是整条 workflow 被终止（`terminates the workflow`），不是跳过某步。
- **★调参前先分清是"设计太长"还是"上限太低"**：默认 500 对个人场景够用；真正跑长链应拆成多次调用/子流程串接，而不是把上限调大——上限调大只是把失控成本推后。→ 与发布期树深上限（`MAX_TREE_DEPTH=50`，见 wb-release-maintain KB）是两个不同的门：**一个是运行期预算、一个是发布期结构**。
- **提升层**：工作流（长链预算与子流程拆分）／工具（Dify 运行上限口径）。触发词：WORKFLOW_MAX_EXECUTION_STEPS、node executions、workflow tool、超步数、500 步。
## r1383B-2 · Code/Template 节点 401 不是权限问题，是两个沙箱密钥不一致（来源：同上 environments.md 第 37 行与第 1394–1402 行；逐串命中 `set both to the same value; if they differ, Code and Template nodes fail with HTTP 401` / `CODE_EXECUTION_ENDPOINT` `http://sandbox:8194` / `CODE_EXECUTION_READ_TIMEOUT` `60`）
- **★两把钥匙必须同值**：`SANDBOX_API_KEY`（沙箱侧认的）与 `CODE_EXECUTION_API_KEY`（Dify 侧出示的）设成同一个值；不同则 **Code 与 Template 节点直接 HTTP 401**。→ 判据：**改过其中一个、或只在一处 .env 改了，就会全平台 Code 节点 401**——先比对两值，别去查账号权限。
- **★改端口要两头改**：沙箱端口默认 8194（`SANDBOX_PORT`），要动就得同步改 `CODE_EXECUTION_ENDPOINT`；只改一边 = 连不上。
- **★超时三个各自独立**：连接 10s、读 60s、写 10s；**读 60s 是"沙箱里代码跑多久"的实际天花板**，长计算要在 60s 内完成或改走异步。连接池 100 并发、20 保活、5s 空闲回收——并发打满时表现为排队而非报错。
- **提升层**：工具（沙箱排障判据）／工作流（Code 步骤时长设计）。触发词：CODE_EXECUTION_API_KEY、SANDBOX_API_KEY、401、sandbox 8194、read timeout 60。
## r1383B-3 · 多模态传图默认内嵌 base64，切 url 的前提是"模型能访问你自己的 FILES_URL"（来源：同上 environments.md 第 1219 行；逐串命中 `MULTIMODAL_SEND_FORMAT` `base64` / `url sends a signed URL for the model to fetch` / `the model must be able to reach FILES_URL`）
- **★两种传法是一组取舍**：`base64` 把文件数据塞进请求——兼容性最好、离线可用、**载荷大**；`url` 发签名链接让模型自己去取——请求小、更快，但**模型必须连得上 `FILES_URL`**。
- **★所以 url 模式在内网/自托管最容易"半通"**：Dify 能发出链接，但外部模型服务根本访问不到你的域名 → 表现为"图看不到/回复胡编"，而不是报错。→ 判据：**换 url 前先确认 FILES_URL 对外可达**（尤其自托管）；否则保持默认 base64。
- **★大图配 base64 会把 token 与请求体一起顶爆**：先压缩/裁尺寸再传，比切换格式更有效。
- **提升层**：模型（多模态传参形态对成本与可达性的影响）／工作流（自托管网络前提）。触发词：MULTIMODAL_SEND_FORMAT、base64、signed URL、FILES_URL、多模态传图。
## r1383C-1 · 上传是"多道闸取交集"：32 MiB 一值三用，抬上限要连 Nginx 与内存一起抬（来源：docs.dify.ai 同上 environments.md 第 604 行，2026-12-16 r1383C 重拉 209,427 B；逐串命中 `Largest file, in bytes, that one transfer can hold (32 MiB by default), and the largest unpacked size of a folder` / `It also caps the total size of the transfers one request uses` / `A file gets through only if it fits both this limit and the limit of the operation that uses it` / `413` `upload_too_large` / `NGINX_CLIENT_MAX_BODY_SIZE` / `FILE_TRANSFER_MAX_ACTIVE` × 3 × this value）
- **★一个值管三件事**：`FILE_TRANSFER_MAX_BYTES=33554432`（32 MiB）同时是**单文件上限、文件夹解包后的总量上限、单请求传输总量上限**——文件夹塞满小文件也会被"总量"卡住，不是只有单文件大小要紧。
- **★通过条件是"交集"不是"其一"**：`A file gets through only if it fits both this limit and the limit of the operation that uses it`——既要过 32 MiB，又要过该操作自己的类型限额（见 C-2）；超了直接 `413 upload_too_large`。
- **★抬上限是两个系统的联动**：想超过约 100 MiB，必须同时抬 `NGINX_CLIENT_MAX_BODY_SIZE`（默认 `100M`），**否则 Nginx 先用自己的 413 拒掉，Dify 根本看不到请求**。→ 判据：只改 Dify 变量后"还是 413"，八成卡在 Nginx。
- **★还有内存税**：每个 API 进程最多占用 `FILE_TRANSFER_MAX_ACTIVE × 3 × 该值` 内存（默认 32 MiB 时约 192 MiB）——把上限从 32 MiB 抬到 100 MiB，等于把每进程预留抬到约 600 MiB 级。
- **提升层**：工具（上传链路排障）／工作流（大文件/文件夹导入设计）。触发词：FILE_TRANSFER_MAX_BYTES、413、upload_too_large、NGINX_CLIENT_MAX_BODY_SIZE、文件夹解包。
## r1383C-2 · 限额按"入口+文件类型"分账，不按总大小：15 MB 只管文档，图/音/视频各有限额（来源：同上 environments.md 第 604 行尾段与第 1168–1170 行；逐串命中 `Does not apply to images, videos, or audio—they have separate limits below` / `UPLOAD_FILE_BATCH_LIMIT` `5` / `Maximum number of files the frontend allows per upload batch` / `apply the upload limit for the file's type`）
- **★`UPLOAD_FILE_SIZE_LIMIT=15`（MB）只约束文档**（PDF、Word 等），**明确不适用于图片/视频/音频**——后者各有限额。→ 判据：**"14 MB 的 PDF 过了、8 MB 的图反而失败"不是矛盾**，是两套不同限额。
- **★一次批量最多 5 个**：`UPLOAD_FILE_BATCH_LIMIT=5`，前端的每批上传数上限；批量导入要自己分批。
- **★同一份文件在不同入口走不同限额**：runs、node 测试、文件上传、人工输入表单提交都"按文件类型套对应限额"（`apply the upload limit for the file's type`）。→ 判据：**A 入口能过、B 入口失败，先比对两处限额，别当 bug 查。**
- **提升层**：工具（限额分账与批限）／工作流（多入口输入校验）。触发词：UPLOAD_FILE_SIZE_LIMIT、UPLOAD_FILE_BATCH_LIMIT、按类型限额、file too large。
## r1383C-3 · 三种"看着失败其实不是失败"：硬拒绝、静默降级、前端停摆要分开判（来源：同上 environments.md 第 1687、1920–1921、1525 行；逐串命中 `the agent receives a Tool media unavailable note instead` / `rejected with too_many_files` / `rejected with file_too_large` / `If a stream stalls for longer than this, the UI pauses rendering`）
- **★硬拒绝有明确 code**：`413 upload_too_large`（超传输上限）、`file_too_large`（文档超限）、`too_many_files`（外部 Agent 单任务文件超 5，且再被 `UPLOAD_FILE_BATCH_LIMIT` 收紧）——看到 code 就直接查对应限额。
- **★静默降级没有 code**：沙箱 agent 回传/插件工具返回的文件超过 `DIFY_AGENT_STUB_UPLOAD_FILE_SIZE_LIMIT=50`（MiB）时，**不报错，而是把文件换成一句 `Tool media unavailable` 注释**塞给模型。→ 判据：**模型说"看不到附件"但链路没报错，先怀疑 50 MiB 降级**，别去查模型能力。
- **★前端停摆也不是失败**：`TEXT_GENERATION_TIMEOUT_MS=60000` 只是**流式渲染 UI 的暂停阈值**——流停滞超过 60s，界面停止刷新渲染，**任务本身可能还在跑**。→ 判据：**先看执行日志/后端流，再判断是不是真死**；把它当成模型超时去调参是白费。
- **提升层**：工作流（失败判据分级）／工具（Dify 限额与降级阈值）。触发词：upload_too_large、file_too_large、too_many_files、Tool media unavailable、TEXT_GENERATION_TIMEOUT_MS。
## r1391C-1 · 迭代是默认行为，不是要"加循环"：节点逐 item 跑，显式循环只补两类缺口
- **来源**：n8n《Loop》（docs.n8n.io/build/flow-logic/loop.md，6,893 B，2026-12-17 r1391C 实拉；逐串命中 `Nodes usually run once for each item` / `This is how you can process multiple items without having to explicitly connect nodes in a loop` / `toggling the Execute Once parameter … you want to only process the first one` / `n8n typically handles the iteration for all incoming items` / `Loop Over Items node stops executing after all the incoming items get divided into batches … so it's not necessary to add an IF node to stop the loop` / `HTTP Request … you must handle pagination yourself` / `Code node in Run Once for All Items mode` / `Redis: Info operation executes only once`）。
- **★默认逐条**：每个节点对每个 item 各执行一次，多条目天然被遍历，无需连线回环。
- **★只有两类缺口要显式循环**：① 需要"循环到条件满足"（回连到前节点 + IF 判停）；② 遇到"单次语义"节点——Code 的 Run Once for All Items、Execute Workflow 的 Run Once、HTTP Request 的分页（旧版本须自建循环；新版有内建 Pagination 选项，见 r1393B-1）、数据库 insert/update/delete 一次、Redis Info 一次、RSS 按 URL 一次。
- **判据**：出现"只处理了第一条/后面几条没动"，先查两处——该节点是否开了 `Execute Once`（只处理首条），以及它是否属于单次语义节点（其余条目根本没进）。
- **提升层**：工具（节点语义）+ 工作流（批处理设计）。
## r1391C-2 · 批处理三件套：Batch Size=1 逐条、分完批次自带终止、批量夹 Wait 降速；"循环到条件满足"才要 IF 判停
- **来源**：同上（逐串命中 `set Batch Size to 1` / `You can batch the data in groups and process these batches` / `useful for avoiding API rate limits` / `Combine batching with a Wait node between batches to slow down processing further` / `stops executing after all the incoming items get divided into batches … not necessary to add an IF node`）。
- **★三要素**：① 要逐条处理就把 Batch Size 设 1；② 要分组处理就设 N，用于避开下游限流或分批返回；③ 批量之间夹 `Wait` 进一步降速。
- **★终止语义**：Loop Over Items 在把所有条目切成批次并送出后自行结束，**不需要额外 IF 判停**；只有"循环到条件满足"这种才需回连 + IF。
- **判据**：批处理里加 IF 判停却仍正常结束时，多了一个永不触发的节点——它掩盖了"其实靠自带终止"的事实，日后改动 Batch Size 会误判。
- **提升层**：工作流（批处理与限速）。
## r1391C-3 · （全文已下沉 references/knowledge-base.md 同名小节）
## r1392A-1 · Code 节点不跑表达式引擎：`Custom n8n functionality` 标记的方法在代码里会静默给错值
- **来源**：n8n《Use built-in shortcuts》（build/code-in-n8n/use-built-in-shortcuts.md，3,734 B，2026-12-17 r1392A 实拉；逐串命中 `The Code node runs plain JavaScript against native Luxon, not n8n's expression engine` / `any entry marked Source: Custom n8n functionality … may not exist, or may behave differently` / `use toFormat() instead of the n8n-only DateTime.format()` / `n8n's expression version accepts (amount, unit), while native Luxon's version only accepts a single Duration-like object` / `Using the expression-style signature in the Code node won't error, but won't produce the expected result either` / `All data transformation functions … are only available in the expressions editor, not the Code node`）。
- **★两套环境**：表达式编辑器跑 n8n 自己的引擎；Code 节点跑原生 JS + 原生 Luxon，**同一方法名两边不等价**。
- **★三类落差**：① 标记 `Custom n8n functionality` 的方法在 Code 里可能不存在（`DateTime.format()` → 换 `toFormat()`）；② 同名不同签名（`DateTime.plus()/minus()` 表达式收 `(amount, unit)`，Luxon 只收 `{days:7}` 这类 Duration 对象）；③ 顶层转换 helper（`$if()`、`$jmespath()` 等）只在表达式编辑器可用。
- **判据**：Code 里报 `... is not a function` 或**不报错但结果不对**，先查该方法是否被标 Custom；后者更危险——签名不合不抛错，只算错。
- **提升层**：工具（节点 API）+ 工作流（表达式/代码分界）。
## r1392A-2 · Code 节点能力边界：默认整批跑一次、碰不到文件与网络、Cloud 只给 crypto/moment · （全文已下沉 references/knowledge-base.md 同名小节，r1505B-2 正文预算下沉）
## r1392A-3 · 数据单元只有 `json` 与 `binary` 两个口袋；`$input` 取值要带分支号与运行序号
- **来源**：n8n《Understand n8n's data structure》（build/work-with-data/understand-n8ns-data-structure.md，4,792 B）+《Nodeinputdata》（…/expression-reference/nodeinputdata.md，2,636 B），同轮实拉；逐串命中 `Wrap each item in another object, with the key 'json'` / `Base64 encoded binary data (required)` / `n8n automatically adds the json key if it's missing … only … Function or Code nodes` / `When building your own nodes, you must still make sure the node returns data with the json key` / `$input.all(branchIndex?, runIndex?)` / `The output branch index … Defaults to the first branch` / `Returns the input item currently being processed`。
- **★两口袋**：每个 item 只装 `json` 与 `binary`（binary 内含 `data`(base64 必填)、`mimeType`、`fileExtension`、`fileName`）；二进制不进 json，表达式里摸不到。
- **★自动补键只限 Code/Function**：0.166.0 起这两个节点会自动补 `json` 键并把结果裹成数组；**自建节点不会**，必须自己补——否则下游整个 item 读空。
- **★取值要带双索引**：`$input.all/first/last(branchIndex?, runIndex?)` 默认都取 0 号分支、0 次运行；多分支输出或节点跑过多次时，不给索引就拿错那一份。`$input.item` 只在"逐条处理"语境下有意义。
- **提升层**：工具（数据契约）+ 工作流（跨节点传值）。
## r1393A-1 · 扇出批的批大小有四个天花板，"切小点更快"并不成立
- **来源**：Activepieces《Process in Batches》（www.activepieces.com/docs/flows/process-in-batches.md，10,853 B，2026-12-17 r1393A 实拉；逐串命中 `A list of 1,000 items at a batch size of 10 becomes 100 batches` / `Batches run as separate runs, in parallel` / `batch size ≈ list length ÷ how many runs your project can run at once` / `Below it, wall clock is flat — halving the batch size doubles the number of batches but they queue behind the same capacity` / `a single step may not dispatch more than 10 000 batches` / `Activepieces raises the batch size so the count fits and reports the size it actually used` / `It never silently drops items`）+ Langflow《Batch Run》（docs.langflow.org/batch-run，38,926 B，同轮实拉；逐串命中 `retries the affected rows with a smaller batch` / `using a numeric Retry-After value when available (capped at 300 seconds)` / `HTTP-date Retry-After values are not currently supported`）。
- **★膝盖点公式**：实际并发 = `min(批数, 项目可同时跑的运行数)`；批大小 ≈ 列表长度 ÷ 可并发数。低于膝盖**墙钟平**（批多但排队，开销反涨），高于膝盖闲置容量。
- **★四个天花板按顺序撞**：① 下游限流（宽扇出第一发就被限，加大批反而减压，因为批内逐条）；② 并发膝盖；③ 单批必须在 flow timeout 内跑完（跑不进就永远完不成）；④ 失败重跑半径随批变大。
- **★硬顶 10000 批**：一把步最多扇 10 000 批，超了平台**自动抬批大小**并在汇总里报实际 `batchSize`，绝不丢 item——所以"我设了 5 条一批"不等于实际生效。
- **★限流退避只认数字 `Retry-After`**（且 ≤300 s），HTTP-date 格式不支持、只能走指数退避：对接方回的是日期格式时，别指望它按约定等。
- **提升层**：工作流（扇出调参）+ 工具（限流退避）。
- 判重：r1391C-2 讲的是 n8n 循环内分批（同一 run 内串行切片），本条是独立 run 并行扇出，轴不同。
## r1393A-2 · 扇出批的重跑与取消是"整批/整表"粒度：幂等要按条目做，不能按批做
- **来源**：同上 Activepieces 页（逐串命中 `A failed batch re-runs all of its items` / `Retrying the run from the failed step re-runs the whole list, every batch, including the ones that already succeeded` / `99 batches of external side effects happen a second time` / `Cancelling the parent stops batches that are still queued or paused` / `A batch already running cannot be stopped` / `an approval nested inside one cannot be cancelled at all: it expires with the paused-run timeout` / `A batch cannot be retried or cancelled on its own from the batch list`）。
- **★三级粒度**：单个批失败→只重跑该批的全部条目；"从失败步重试"→**整表重跑**（含已成功批，外部副作用再来一遍）；批自身不可单独重试或取消。
- **★取消只及未开始**：取消父运行只停"还没创建/仍在排队或暂停"的批；**正在跑的批停不下来**（跑到完成或撞 flow timeout），批内嵌的审批**根本无法取消**，只能等到暂停运行超时（默认 30 天）。
- **判据**：写外部系统的步骤必须按**条目级幂等键**去重（不能用"这批做过了"当护身符），因为重试以整表为单位；否则一次全量重试就是 N 倍重复写。
- **提升层**：工作流（重试语义）+ 可复用 Skill（幂等设计）。
## r1393A-3 · 扇出后的汇总形状决定能不能拿它做判定：成功批也在 signals 里，超时批没有 id · （全文已下沉 references/knowledge-base.md 同名小节，r1505B-2 正文预算下沉）
## r1393B-1 · （全文已下沉 references/knowledge-base.md 同名小节）
## r1393B-2 · HTTP Request 自带分页三模式，`$pageCount` 是零基，从 1 计页的 API 必须 `+1`
- **来源**：n8n《Pagination》（build/code-in-n8n/cookbook/http-request-node/pagination.md，4,502 B，同轮实拉；逐串命中 `Add Option > Pagination` / `Response Contains Next URL` / `Update a Parameter in Each Request` / `$pageCount is the number of pages the HTTP Request node has fetched. It starts at zero` / `Most API pagination counts from one (the first page is page one)` / `If the API allows you to paginate through the body parameters` / `Enter limit to set page size`）。
- **★三模式**：响应里给下一页 URL → `Response Contains Next URL` + 表达式取 `$response.body["next-page"]`；按页码翻 → `Update a Parameter in Each Request`（Query 或 Body，POST 也能翻）；页大小用主参数里的 query（如 `limit`）。
- **★`$pageCount` 从 0 起**：多数 API 第一页是 1，所以值要写 `{{ $pageCount + 1 }}`；照文档抄成 `$pageCount` 会从第 0 页开始取、少一页或直接 400。
- **★口径修正**：r1391C-1 把"HTTP Request 的分页"归入"必须自建循环"的单次语义节点——那是没有内建 Pagination 的旧版本口径；当前版本节点内有 Pagination 选项，能自己翻完（是否启用取决于版本，用前先看节点选项里有没有）。
- **提升层**：工具（节点选项）+ 工作流（取数循环该不该自建）。
## r1393B-3 · 幂等键是"给你留的窗口"，不是"永久去重"：12 小时、同请求字节级一致、失败不保存
- **来源**：n8n《Idempotency》（connect/n8n-api/idempotency.md，4,784 B，同轮实拉；逐串命中 `n8n keeps the first successful response for 12 hours from when you send the key` / `After 12 hours, the same key runs the POST again and can create a duplicate` / `including the order of the JSON fields and any spaces` / `This Idempotency-Key was already used with a different request`（422）/ `A request with this Idempotency-Key is already in progress`（409）/ `If the POST fails, n8n doesn't keep that response` / `Keys belong to the user, not to one API key` / `A POST that returns a file isn't covered` / `applies only to public API endpoints at /api/v1` / `available from n8n 2.45.0`）。
- **★三条硬边界**：① 只保首个**成功**响应 **12 小时**，过窗同键会再跑出重复；② 重试必须与首请求**字节级同**（路径、query、body 含 JSON 字段顺序与空格），不同即 `422` 且不执行；③ 首请求还在跑时同键回 `409`（不会双建），等它完再发。
- **★失败不留档**：失败响应不存，同键重试是真重跑；`400` 是 body 不合法，改完 body 仍用同键重发即可。
- **★作用域**：键属于**用户**（同一用户的两个 API key 共享存档）；返回文件的 POST 不覆盖；只在 `/api/v1` 生效（2.45.0 起，免费试用不含）。
- **判据**：幂等键要**按业务意图生成并持久化**（如 v4 UUID 存在自己的表里），别拿"body 哈希"代替——body 里空格/字段序变一下，服务端就当新请求或回 422；也别指望它当"永久防重"，超 12 小时要另设业务侧去重。
- **提升层**：工作流（重试设计）+ 工具（API 契约）。
- 判重：`automation-delivery-contract` r1392B-1 讲"自己算幂等键用哪个字段"（trace_id），本条讲"服务端幂等键的窗口与匹配规则"，是键的下游语义，不重叠。
## r1394A-1 · 多分支"谁先跑"由画布位置决定，不是连线顺序（n8n v1）
- **来源**：docs.n8n.io/build/manage-workflows/configure-workflow-settings.md（6,762 B，2026-12-17 r1394A 实拉；逐串命中 `v1 (recommended) executes each branch in turn, completing one branch before starting another` / `n8n orders the branches based on their position on the canvas, from topmost to bottommost. If two branches are at the same height, the leftmost branch executes first` / `v0 (legacy) executes the first node of each branch, then the second node of each branch`）。
- **★v1 是"整条分支跑完再下一条"，次序=画布纵坐标**：自上而下，同高取最左；**与连线先后、节点创建先后都无关**。把一条分支往画布上边拖一格，副作用顺序就变了。
- **★v0 是逐节点轮转**：所有分支的第 1 个节点依次跑完，再跑各自第 2 个节点——两个分支的写操作会交错。
- **判据**：两条分支都要写同一个地方（同一表格行、同一文件、同一 API 资源）时，先确认执行序是 v1 还是 v0，再看画布上下位置；v0 下的"交错"是竞态来源，不是偶发。
- **提升层**：工作流（分支副作用次序）。
- 判重：`wb-flow-automation` r1359A-1 讲 Activepieces 画布"自动保存+Publish 门"，本条讲画布**纵坐标决定执行序**，是布局的第二重语义。
## r1394A-2 · 能不能事后复盘，取决于四个存档开关而不是"有没有报错"
- **来源**：同上（逐串命中 `Save failed production executions` / `Save successful production executions` / `Save manual executions` / `If set to Save, the workflow resumes from where it stopped in case of an error. This may increase latency` / `Redact production execution data` / `If your instance admin enforces data redaction instance-wide, n8n locks the settings covered by the enforced scope to Redact. You can't turn them off here`）。
- **★三档分开存**：失败的生产执行、成功的生产执行、手动执行各一个开关；关掉"成功的生产执行"后，跑通了也没有档可查。
- **★`Save execution progress` 是"断点续跑"而不是"多存日志"**：开启后出错可从停下的节点继续，代价是延迟上升；关着则出错只能整条重跑。
- **★脱敏两级且不归你管**：生产/手动各一个 Redact 开关；实例管理员做了全局强制时，这些开关被**锁死为 Redact**，本地改不动。
- **判据**：说"这条流程上周明明跑过、结果找不到"——先看三个存档开关与 Redact，而不是怀疑平台丢数据。
- **提升层**：工作流（可复盘性）+ 工具（开关语义）。
## r1394A-3 · 小样本回归：数据集回填法比"逐个手点"快，且不需要先建指标
- **来源**：docs.n8n.io/build/integrate-ai/test-and-improve-ai-workflows/run-quick-evaluations.md（7,803 B，同轮实拉；逐串命中 `run the examples in a test dataset through your workflow one-by-one, writing the outputs back to your dataset` / `Your dataset should contain columns for: The workflow input / (Optional) The expected or correct workflow output / The actual output` / `Leave the actual output column or columns blank` / `Clicking the 'Evaluate all' button ... will run your workflow multiple times in sequence, once for each row` / `Setting the trigger's 'Max rows to process' to 1` / `Clicking on the 'Execute node' button on the trigger (rather than the 'Evaluate all' button)` / `Once your dataset grows past a handful of examples, consider metric-based evaluation`）。
- **★做法四步**：建数据集（输入列 + 可选期望输出列 + **留空的**实际输出列）→ 接评估触发器（一次吐一行）→ 在产出点接 `Set outputs` 回写实际输出列 → 跑；随后**并排看**输出与期望。
- **★"跑一行"和"跑全部"是两个按钮**：触发器的 `Execute node` 只跑当前一行（也可用 `Max rows to process=1` 限行），`Evaluate all` 才按行逐条串行重跑整条流程。
- **★升级时机写在文档里**：样本"超过一小把"才值得上指标化评估；先回填对照，别一上来搭评分体系。
- **判据**：改提示词/换模型后要验证"有没有变差"，用 5–10 行数据集回填跑一遍，比每次手工造输入可靠。
- **提升层**：工作流（输出校验），可迁移到任何"跑一次写一列再对照"的场景。
## r1394B-1 · 平台限额是一道"先撞墙再想办法"的线：512KB 是默认，绕过口是两个固定标记
- **来源**：pipedream.com/docs/workflows/limits.md（9,028 B，2026-12-17 r1394B 独立重拉；逐串命中 `the body of HTTP requests sent to a source or workflow is limited to 512KB` / `Your endpoint will issue a 413 Payload Too Large` / `passing the pipedream_upload_body=1 query string or an x-pd-upload-body: 1 HTTP header` / `Both of these interfaces support uploading data up to 5TB` / `You can send an average of 10 requests per second to your HTTP trigger` / `We'll also accept short bursts of traffic, as long as you remain close to an average of 10 QPS` / `workflows run with 256MB of memory ... up to 10GB` / `Increasing your workflow's memory gives you a proportional increase in CPU` / `Free plan are limited to 750 of test runtime per day`）。
- **★大包不是"传不动"，是 `413` + 换个标记**：默认 body 上限 **512KB**，超了回 `413 Payload Too Large`；要传大包加 query `pipedream_upload_body=1` 或 header `x-pd-upload-body: 1`，两种口都支持到 **5TB**（但仍受平台其它限额）。判据：webhook 收图片/PDF 报 413，先加标记，不是改压缩。
- **★QPS 是"平均值"不是硬闸**：平均 10 请求/秒，允许短突发（如每 30 秒 50 个）；超阈回 `429`，发送方应指数退避。付费可申请提额。
- **★加内存等于按比例加 CPU**：默认 256MB，最高 10GB；文档明确"内存涨，CPU 同比例涨"，所以内存受限与算力受限是同一根杠杆，调它比拆步骤更快。
- **★免费层测试另有一本账**：测试运行不吃 credits，但免费工作区每天限 **750 分钟**测试时长，超了报 `Runtime Quota Exceeded`——"调不完"可能不是流程慢，是配额到顶。
- **提升层**：工具（平台限额与参数）+ 工作流（大包/限流的处理位置）。
## r1394B-2 · 运行数据留存期就是"能复盘、能重跑"的窗口，过期后连输入输出都没有
- **来源**：activepieces.com/docs/flows/debugging-runs.md（3,338 B，同轮实拉；逐串命中 `Run data, files included, is kept for the execution data retention of your project. After that, the run shows no input or output` / `A run older than the execution data retention of the project cannot be retried` / `A retry needs permission to edit runs. A viewer cannot retry` / `The steps before it keep their output and do not run again. It runs on the flow version that the run started on, so a change to the flow does not apply` / `A new run starts on the latest published version of the flow, with the same trigger data. Every step runs again` / `An output too large to show in the panel shows Download output`）。
- **★两种重跑语义相反，选错就白修**：`From failed step`——从失败步续跑，**前序步骤保留输出且不再执行**，并且**锁在该次运行启动时的流程版本**（之后改流程不生效）；`On latest version`——用同一份触发数据在**最新已发布版本**上从头全跑。→ 判据：原因在流程外（凭据过期、服务挂了、数据已修）用前者；原因在流程里（改了节点/提示词）先发布，再用后者。
- **★留存期是硬边界**：超过项目的 execution data retention，该次运行**不再显示任何输入/输出**，也**不能重跑**——不是权限问题，是数据没了。
- **★重跑要 edit 权限**：只读(viewer)看不到重跑入口；可多选批量重跑。
- **★大输出不显示但要能取**：面板放不下的输出给 `Download output`，文件类输出给 `Download File`——排查时先下载原文，别凭截断的预览判断。
- **提升层**：工作流（重跑策略与留存窗口）+ 工具（排障取数位置）。
- 判重：`wb-flow-automation` r1393A-2 讲 n8n 扇出批的"重跑半径"（批级 vs 整表级）；本条讲**重跑锁版本**与**留存期决定能不能重跑**，轴在"版本冻结与数据寿命"，不重叠。
## r1394B-3 · 流式"跑完了吗"要看 `end` 事件，不是最后一个 token 或连接断开
- **来源**：docs.langflow.org/api-flows-run（205,689 B，同轮实拉；逐串命中 `With /v1/run/$FLOW_ID, the flow is executed as a batch with optional LLM token response streaming` / `append the ?stream=true query parameter` / `LLM chat responses are streamed back as token events, culminating in a final end event that closes the connection` / 事件序列 `{"event": "add_message" ... "sender": "User"}` → `{"event": "add_message" ... "sender": "Machine" ... "text": ""}` → 多个 `{"event": "token", "data": {"chunk": ...}}`）。
- **★默认是"整批跑完再回"**：不带 `?stream=true` 就是批执行（一次拿全量结果）；要逐字出才加参数。
- **★完成标志是 `end`**：流里先有两类 `add_message`（用户消息回显、然后是 `sender=Machine` 且 `text` 为空的占位），再是逐 `token` 的 `chunk`，**最后由 `end` 事件关闭连接**。→ 判据：把"最后一个 token 到了"或"连接断了"当成功，会在中途断流时误判成完整答案；正确收尾条件是收到 `end`。
- **★占位的空 `Machine` 消息不是空结果**：它先占位再被 token 填满，收到它不代表模型返回了空串。
- **提升层**：工作流（流式完成判定）+ 可复用 Skill（对接任意 SSE/流式接口时的收尾判据）。
## r1395A-1 · 运行失败有三种"账"：内存、日志、超时各自一本，别用一个阈值去调 · （全文已下沉 references/knowledge-base.md 同名小节，r1504B-3 正文预算下沉）
## r1395A-2 · 超时只算"流内干活的时间"，排队与等审批不算
- **来源**：同上 managing-memory（同轮实拉；逐串命中 `Only the time the flow spends working counts` / `Time in the queue, time waiting for an approval, and time in a Delay step don't count` / `a Delay For of 10 seconds or less, or a Delay Until a minute or less away, runs inside the flow, so that time counts` / `If the main flow waits for a response, the waiting doesn't count toward its limit`）
- **★队列、等审批、长 Delay 都不计时**：流程"跑了三天"不等于超时，超时只量真正在执行的秒数。
- **★短等待是例外，它内联在流程里**：`Delay For ≤ 10 秒` 或 `Delay Until ≤ 1 分钟`会计时——**短等待内联、长等待才挂起**，这是唯一的边界。
- **★子流程各得一份预算**：循环里每项跑在独立子流程里，各自有 10 分钟；主流程等子流程响应的时间不计入主流程。
- **判据**：撞 Timeout 先看运行历史里**每步耗时**（慢步多是外部应用慢或取数过量），别先怀疑总时长；要跨天长等就改成真 Delay／Wait，而不是循环轮询（轮询既计时又烧额度）。
- **提升层**：工作流（超时预算与拆批）。
- 判重：`wb-flow-automation` r1393A-3 讲扇出批"等待超时=假成功"；本条讲「哪些时间被计入 10 分钟配额」的计时口径，不重叠。
## r1395A-3 · n8n 脏节点：绿色勾是"上次跑过"，不是"这次的数据"
- **来源**：docs.n8n.io/build/understand-workflows/understand-executions/understand-dirty-nodes.md（5,675 B，同轮实拉；逐串命中 `A dirty node is a node that executed successfully in the past, but whose output n8n now considers stale or unreliable` / `Inserting or deleting a node: labels the first node that follows the inserted node dirty` / `Modifying node parameters: labels the modified node dirty` / `Adding a connector: labels the destination node of the new connector dirty` / `Deactivating a node: labels the first node that follows the deactivated node dirty` / `when any node within the loop is dirty, the initial node of the loop is also considered dirty`）
- **★脏标记按"影响下游"传播，但落点各不相同**：改参数→只标自己；插/删节点、停用节点→标**它后面的第一个**；加连线→标**连线目的地**；取消 pin→标被取消的节点，改 pin 数据→标 pin 之后的节点。
- **★循环与子节点是"整段上抬"**：循环内任一节点变脏→**循环首节点也变脏**；子节点被编辑/增删/停用/启用→**所有执行过的父节点一路上到根**全部变脏。
- **★重跑才清脏**：整流程触发，或对脏节点及其后续节点 `Execute step` 做局部执行；脏节点也是"局部执行从哪起跑"的建议起点。
- **判据**：画布上绿勾旁边出现黄三角=**这份输出可能已过期**；拿它当"已验证"会把旧数据当证据；做局部执行前先确认起点是否脏，别把旧输出喂给新逻辑。
- **提升层**：工作流（数据新鲜度判定）＋可复用 Skill（调试期"这份输出还可信吗"的检查动作）。
- 判重：`wb-flow-automation` r1394A-1 讲分支执行顺序、r1394A-3 讲小样本回填比对；本条讲「节点输出是否过期」的可视化标记与传播规则，轴在数据新鲜度。
## r1395B-1 · n8n 流式响应是"两端契约"：触发器设 Streaming，还得有节点真在流
- **来源**：docs.n8n.io/build/understand-workflows/understand-executions/stream-real-time-responses.md（3,201 B，2026-12-17 r1395B 实拉；逐串命中 `set the node's Response Mode to Streaming` / `you need to add nodes to the workflow that support streaming output` / `Not all nodes support this feature` / `You can disable streaming in the options of these nodes` / `Even with streaming enabled on the trigger, you need at least one node configured to stream data. Otherwise, your workflow will send no data`）
- **★只设触发器不够**：`Chat Trigger` 或 `Webhook` 的 **Response Mode 改成 Streaming** 只是放行；链路里还必须**至少有一个支持流式的节点**（如 AI agent、Respond to Webhook），否则"什么都不发"——不是发空串，是没有任何数据。
- **★节点默认随触发器流式，但可以单独关**：流式是节点选项，不是全局开关；关掉后整条链路按 Response Mode 的普通设置走。
- **★不是所有节点都能流**：结构性节点、普通动作节点不具备流式输出能力，把它们排在流式节点之后就断了流。
- **判据**：搭"逐字回复"的 chatbot 时按两端检查单——① 触发器 Response Mode=Streaming？② 链路上有 ≥1 个流式节点且未被关闭？③ 流式节点后面没接不支持的节点？三项缺一项的表现都是"静默无数据"，不是报错。
- **提升层**：工作流（流式响应装配）＋可复用 Skill（流式链路检查单）。
- 判重：`wb-flow-automation` r1394B-3 讲 Langflow 流式的「完成判据是 `end` 事件」；`automation-delivery-contract` r1390B 系列讲投递状态；本条讲「流式要两端都配、缺一即零数据」的装配契约，轴在装配面不重叠。
## r1395B-2 · 数据操作函数的分隔符是分号，空槽必须显式引号才不算"缺值"
- **来源**：activepieces.com/docs/flows/using-formulas（7,819 B，同轮实拉；逐串命中 `Arguments are separated by semicolons (;) , not commas` / `Empty or whitespace-only values are the one case where quotes are required` / `the editor treats an empty or blank slot as a missing value` / `combine() is missing value 3 — fill in all values` / `Unquoted text keeps any spaces you type around it` / `If the function has a type problem ... the panel shows the error`）
- **★分隔符是分号不是逗号**：`combine(John;Smith;-)`；文本参数可加可不加引号，但**不加引号时你打的空格会原样进结果**——`;` 后别顺手打空格。
- **★空值必须用引号显式表达，这是唯一强制加引号的情形**：空串写 `""`（`coalesce("";John)` → `John`），空格分隔符写 `" "`；**裸空槽会被判"缺值"并报 `missing value 3`**，而不是当成空串。
- **★编辑期就有校验**：输入框下方预览面板实时算结果，类型不符（该给数字给了文本）当场报错，不必等运行。
- **判据**：凡"要么是空、要么是缺"的语义要写清楚——**用 `""` 表达"我有值但为空"，别留空槽**；一个输入里混排纯文本、上一步引用与函数时，先看预览面板再保存。
- **提升层**：工具（平台函数语法）＋工作流（输入拼装的可预测性）。
- 判重：`meta/agent-evolution` r940B-4 讲数据语义层「空与缺要分开」；本条讲**表单/函数语法层怎么把"空"写出来、裸空槽为何报错**，是同一原则在工具语法上的落点，轴不同。
## r1395C-2 · 发布是状态迁移：默认顺手开启，发布失败连旧版一起停
- **来源**：activepieces.com/docs/flows/publishing-flows（2,608 B，同轮实拉；逐串命中 `By default, publishing also turns the flow on` / `the new version replaces the old one on the same trigger, so a webhook flow keeps its URL` / `AP_ENABLE_FLOW_ON_PUBLISH` / `publishing turns the flow off instead` / `A flow that is off ignores its trigger: a call to its webhook answers 404 and starts no run` / `A flow that was never published has no version to run, so its switch stays disabled until you publish it` / `the builder shows Publish failed with the reason the app reported. The flow stays off until a publish succeeds, also when an older version was live before`）
- **★发布默认同时开启**：点 Publish 不是"存草稿"，是"上线并启用"；自建实例把 `AP_ENABLE_FLOW_ON_PUBLISH` 设成 `false` 后，**发布反而会把流程关掉**，要再手动开。
- **★上线版本原地替换**：已有流程在线时，新版本**替换同一触发器上的旧版**，webhook 流程**URL 不变**——所以对外暴露的地址不必重发。
- **★关掉就是"没有这个流程"**：`off` 的流程忽略触发器，打到 webhook **返回 404 且不启动任何运行**；从未发布过的流程没有版本可跑，开关一直是禁用的。
- **★发布失败会把旧版一起打掉**：触发器拒绝自己的设置（例如非法 cron）时显示 `Publish failed` 并给出原因，**流程保持关闭——即使之前有旧版在跑**。→ 判据：**改触发器配置要先在草稿里验证 cron/参数，再发布**；把"发布"当安全动作，会在一次失败发布里把线上服务下线。
- **提升层**：工作流（发布/启停状态机与对外地址稳定性）。
- 判重：`wb-flow-automation` r1359A-1 讲画布的「自动保存 + 必填项使 Publish 禁用」；本条讲发布**之后**的状态迁移（默认开启、原地替换、失败回落到关闭、off=404），轴在发布后果而非发布门槛。
## r1396A-2 · 调试期改中间值只作用于下游重跑，不改该节点的 Last run 记录
- **来源**：docs.dify.ai `use-dify/debug/variable-inspect`（2,643 B，2026-12-17 r1396A 实拉；逐串命中 `When you run downstream nodes, they'll use your edited values instead of the original ones` / `Editing variables here doesn't change the "Last run" record for the node that originally created them` / `Click the revert icon next to any variable to restore its original value, or click "Reset all"`）
- **★可改、可重置、但不改历史**：Variable Inspector 允许直接改每个节点的输出变量再只重跑下游（省掉整条重跑）；改动**不写回**原节点的 `Last run` 记录，单项 revert 与 `Reset all` 只是清缓存。
- **★判据：调试缓存与运行记录是两本账**——事后读 `Last run` 看到的是原始值，不是你手改的值；所以"我改过参数验证通过了"不能当作该次运行的证据，要落证据必须重跑整条链。
- **★另一面：只重跑下游＝用假输入验真逻辑**，改的值一旦忘了 revert，后续调试会拿脏缓存继续跑，出错时先怀疑 Inspector 里残留的编辑值。
- **提升层**：工作流（调试态与审计态分离）／工具（变量检查器的缓存语义）。
- 判重：`wb-flow-automation` 既有条目管运行记录留存、重跑半径、脏节点传播；本条管**调试注入值的有效期与不落账**，是"假输入真跑"的边界，与 r1395A-3 脏标记条目互补（那条讲什么时候结果会过期，本条讲手改的值只活在缓存里）。
## r1396B-3 · 跨项目发布把连接降成占位：发布成功 ≠ 可用（来源：activepieces.com《Project Releases》`https://www.activepieces.com/docs/admin-guide/guides/project-releases.md`，9,589 字节，2026-12-17 r1396B 实拉；逐串命中 `New connections created during a release are placeholders and need to be reconnected with valid credentials after the release is applied` / `You can only push published flows to git` / `Pull changes from a connected Git repository` / `enable Environments`）
- **★发布=把 flows+connections+tables 三样一起搬，但新连接只是占位**：`placeholders and need to be reconnected with valid credentials`。→ 判据：**发布完必须逐条重连再跑一次探活**，"迁移完成"的验收点是能真连上，不是看到成功横幅。
- **★三种发布来源**：Git（从仓库拉）、Project（从另一个环境项目拷）、Rollback（回到某个历史发布）；Git 方式要求先开 Environments 功能。
- **★只能把已发布的 flow 推到 Git**：`You can only push published flows to git`，草稿不随同步走；可整库 Push Everything，也可单条 flow/table 推。
- **判重**：`wb-flow-automation` r1359A-1（画布自动保存 + Publish 门）、r1395C-2（发布状态迁移）管的是**同一环境内的发布态**；本条管**环境间提升与凭据失活**，重叠约 35%，独有增量 >60%。→ **提升层**：工作流（环境迁移检查单）／工具（Activepieces Releases）。触发词：Project Releases、Environment、placeholder connection、push to git、rollback release。
## §r1397C · 平台执行面三节（静态数据的提交时机与作用域 / 执行配额的计数与后果 / 数据表字段语义）——全文见 `references/r1397C_执行状态与配额.md`（本行仅留路由）
## §r1398C · 运行内存预算与表达式空值三态
- 五样东西同时占内存（步骤输出跑完才释放、循环每轮都留）、三种失败要分清（内存/日志体积/超时）、修法有优先级（先限取数再分批后拆流）；表达式里空串必须写 `""`，`if_empty` 与 `if_null` 是两种回退。全文见 `references/r1398C_内存预算与表达式三态.md`。
## r1407A-1 · 外部调度器包裹：CLI 自己会收信号，仍要包一层硬杀升级（全文见 `references/r1407A-1_外部调度包裹.md`，本行仅留路由）
## r1503B-2 · 无人值守任务要先把"输出契约"写死：最终回复即交付物、静默用精确 NO_REPLY、只错一个工具仍算失败（来源：OpenClaw《Cron payloads》`https://docs.openclaw.ai/automation/cron-jobs/payloads`（24,925 字符）与《Silent housekeeping》`https://docs.openclaw.ai/reference/session-management-compaction/housekeeping`（5,665 字符），2026-12-21 r1503-B 实拉；逐串命中 `Isolated automation and hook turns are unattended: the final reply must be the deliverable, not a plan or a question` / `An intentionally quiet check returns` / `The assistant returns an entire final that trims to uppercase` / `Lowercase, punctuation, quotes, JSON, and trailing tokens remain visible` / `removes only that control line and preserves the remainder as visible text` / `Use this for intentional silence, not missing output` / `A run that only failed a tool call and then ended silently is still a failure` / `Use a condition trigger only when a separate read-only check can skip the run` / `max 16 KB, saved only after a successful run with confirmed required delivery`；全库 `NO_REPLY` 0）
- **★先选 payload 形态再写提示**：模型回合（贵、能判断）/ 命令（不起模型，只跑 shell）/ headless 脚本（用属主 agent 的工具、不走对话）。→ 判据：**能用命令解决的定时任务不要用模型回合**，模型回合只在"要看情况判断"时才值。
- **★无人值守回合的最终回复就是交付物**：不能是计划、不能是反问、不能"我准备去查"。→ 判据：任何需要人回一句才继续的自动化，本质上是坏掉的自动化。
- **★静默必须显式且精确**：整条回复 trim 后正好是大写 `NO_REPLY` 才算静默；小写、带标点、带引号、JSON、后面多一个词都会照常发出；以单独一行 `NO_REPLY` 开头只剥掉这一行、余下正文照发。→ 判据：**想静默就只输出这四个大写字母**，别写"本次无需汇报"。
- **★控制行在生产端缓冲**：判断在产出侧做一次，投递与客户端读结果而不是再解析文本，否则控制行会漏进草稿与流式打字。→ 判据：静默是协议字段，不是字符串匹配游戏。
- **★静默不等于没输出**：静默用于"有意不打扰"，不能掩盖失败；"只失败了一个工具然后静默结束"仍记失败。条件触发器只在**另有一个只读检查能判定要不要跑**时才用，别拿它替代失败处理。
- **★状态与工具面都要收窄**：任务状态上限 16 KB、只在"成功且必需投递已确认"后保存；`--tools ""` 会连条件检查用的工具一起禁掉；只读属主会话创建的任务永远只读。**提升层**：工具（payload 选择与静默协议）/ 工作流（无人值守验收清单）。触发词：NO_REPLY、静默成功、无人值守、payload 形态、condition trigger、16KB state。

## 正文下沉 r1504B-3（见 `references/knowledge-base.md` §r1504B-3，零丢失）
## 正文下沉 r1505B-2（见 `references/knowledge-base.md` §r1505B-2，零丢失）
## 正文下沉 r1510C-1（见 `references/knowledge-base.md` §r1510C-1，零丢失）
## 正文下沉 r1511B-3（见 `references/knowledge-base.md` §r1511B-3，零丢失）

## r1572A · Kafka 消费者组：分区是并行与顺序的单位，组内一个分区只交给一个消费者，offset 由组自行提交（OI · 2026-12-23 实拉，3 独立域一手；全文 `references/r1572A_Kafka.md`）
- 独点1：每个 topic 分区是有序不可变追加日志、记录有唯一 offset；消费者组订阅全部分区，组内分区独占保证分区内顺序，组间互不干扰实现广播
- 独点2：rebalance 在成员增减或分区数变化时重分配 ownership，期间消费暂停；提交 offset 决定恢复点，先提交后处理会丢消息，先处理后提交会重复
- 独点3：增加消费者不能超过分区数，否则空转；分区键决定同键有序，键倾斜会造成热点分区，扩容需改分区数并注意键重映射
- 来源标注（2026-12-23）：https://kafka.apache.org/0100/documentation.html；https://kafka.apache.org/documentation/；https://docs.confluent.io/kafka/design/consumer-design.html?ref=200lab.io ｜ 判重五重锁 0 专节、四态=增（加厚现有）、GH 自用仓 0 命中、豆包自留地 0 落地。

## r1585B · EDF 最早截止期优先：单处理器抢占式调度的最优准则：每刻运行绝对截止期最早的任务（OI · 2026-12-23 实拉，3 独立域一手；全文 `references/r1585B_EDF.md`）
- 独点1：Liu & Layland 经典结果：n 个周期任务、执行时间 C_i、周期 T_i，EDF 可调度充要条件是总利用率 Σ C_i/T_i ≤ 1（对比固定优先级 RM 的 n(2^{1/n}−1) 上界）
- 独点2：EDF 是抢占式动态优先级，任务切换时按绝对截止期重排；优先级反转与过载行为是主要风险——超负载时可能造成多个任务连锁错过截止期（Domino effect）
- 独点3：落地：软实时与利用率接近 1 的场景用 EDF；硬实时高可靠常配准入控制与过载切除，避免把「理论上可调度」当成「任何故障下都按时」
- 来源标注（2026-12-23）：https://www.ieee.org；https://www.bohrium.com/sciencepedia/feynman/introduction_to_operating_systems_undergraduate-earliest-deadline-first_scheduling；https://www.bohrium.com/sciencepedia/feynman/digital_twins_and_cyber-physical_systems_graduate-uniprocessor_scheduling_algorithms ｜ 判重五重锁 0 专节、四态=增（加厚现有）、GH 自用仓 0 命中、豆包自留地 0 落地。

## r1598C · 事件时间与水位线 Watermark：水位线 W(t) 是对「t 之前事件已基本到齐」的断言，窗口据此触发而迟到数据另走侧输出（OI · 2026-12-23 实拉，4 独立域一手；全文 `references/r1598C_事件时间与水位线.md`）
- 独点1：三种时间语义：event time（事件发生）、ingestion time（进入系统）、processing time（算子处理）；可复现分析必须用 event time，否则结果随处理时刻漂移
- 独点2：Watermark(t) 表示不再期望时间戳 ≤t 的事件；算子取所有输入水印最小值推进，窗口在水印越界时触发；bounded-out-of-orderness 是有界乱序常用策略，水印越激进延迟越低但结果越不完整
- 独点3：迟到数据默认丢弃，可用 allowed lateness＋侧输出兜底并重发更新；与 CUSUM/PELT 等离线变化点不同，水位线是流式完整性契约，需在延迟、完整性与状态保留间权衡
- 来源标注（2026-12-23）：https://cwiki.apache.org/confluence/pages/viewpage.action?pageId=59689584；https://nightlies.apache.org/flink/flink-docs-release-1.11/zh/learn-flink/streaming_analytics.html；https://nightlies.apache.org/flink/flink-docs-release-2.0-preview1/zh/docs/libs/cep；http://milvus.org.cn/ai-quick-reference/how-do-streaming-systems-handle-outoforder-data ｜ 判重五重锁 0 专节、四态=增（加厚现有）、GH 自用仓 0 命中、豆包自留地 0 落地。
## §r1576B-2 · 周期任务跑满五轮才复查，改动须人确认且明说成本（全文见 `references/knowledge-base.md` §r1576B-2，本行仅留路由）
- 要点（来源：docs.openclaw.ai `releases/2026.12.18`，46,134 词，2026-12-24 r1576B 一手实拉；逐串命中 `Reviews can start after five runs and may cost money` / `When it finds an improvement, it shows you a suggestion` / `Nothing changes unless you agree`）：定时/周期任务的自我优化有**启动门槛（≥5 次运行）**、**有成本**（复查本身要花钱，须提前说明）、**产出是建议不是新配置**（用户比对后选择"用新指令 / 暂不"）。判据：没有跑够样本的优化都是猜；自动改自己的指令必须先过人的确认。**提升层：工作流（周期任务治理）／可复用 Skill（自我优化门槛）**。
## r1578C-3 · 遍历遇到空项就中止会把剩下的全丢掉：跳过、记下、稍后回访（全文见 `references/knowledge-base.md` §r1578C-3，本行仅留路由）
## r1579B-1 · 草稿/笔记的“保存”是整篇替换，不是追加：读一半再整篇写＝丢数据（全文见 `references/knowledge-base.md` §r1579B-1，本行仅留路由）
- 要点（来源：docs.openclaw.ai `releases/2026.12.15`，38,706 词，2026-12-24 r1579B 一手实拉；逐串命中 `Saving scratch notes replaces all their text, so include any existing notes you want to keep` / `the agent now gets instructions to read them in full with` `scratch_get` `before replacing them`）：定时任务的临时笔记（scratch notes）是**整篇覆盖**语义。判据——**① 写之前先确认语义**：覆盖还是追加，差一个词的代价是整篇丢失；**② 部分读不能配整篇写**：只读了一段就把那段写回去，等于把没读的部分删掉——超长时系统要求先完整读取再替换，这条同样适用于人和 agent；**③ 要把“要保留的原文”包含进新内容里**，而不是指望旧内容会留下；**④ 迁移/改版时正文要带上已有笔记**，否则一次保存把所有历史清空。反例：只看到提示里截断的前 500 字就重写整篇。**提升层：工具（写入语义）／工作流（读全再写全）**。触发词：整篇替换、scratch notes、部分读、覆盖丢失、先读全再写。
## r1581C-4 · 一条坏消息不得拖住所有人：逐条隔离，阻塞只回落到它的发送方（来源：同上 `releases/2026.12.16`，逐串命中 `Reef no longer holds up everyone’s messages when one message is malformed, expired or fails verification` / `Senders may still see a delivery delay for an undeliverable message` / `When the session database is busy, new messages can now save ahead of queued archiving work that hasn’t started yet`）
- **★毒丸消息要单独搁置**：一条畸形、过期或验证失败的消息，如果不被隔离，整批消息都卡在它后面——**一个坏输入拖住所有人**。正确做法：逐条判定、坏的那条单独失败（可告警可重试），其余照常推进。
- **★失败的代价要落回它的来源**：投不出去的消息只让**它的发送方**看到延迟/失败，不要让全体承担。
- **★优先级反转要用“未开始”作为让位条件**：会话库忙时，新消息可以越过**尚未开始**的归档任务先保存；已经开始的任务不被抢占（否则又是一次半成品）。
- 判据：批处理里出现“一条卡住全体”，先问**这条是不是被当成了批次的前置条件**；把它降级为独立条目即可。
- **提升层：工作流（批处理隔离与优先级）／工具（逐条状态机）**。触发词：毒丸、批处理阻塞、逐条失败、优先级反转、未开始才可让位。
## r1584B-2 · 停止是终态：已停止的子代理不得因它在等的后台服务退出而“复活”再答一轮（来源：docs.openclaw.ai/releases/2026.12.13（Other Bug Fixes 段，停止的子代理被后台服务退出唤醒条）；逐串命中 `stopped subagent`／`starting another reply`／`independent background service it was waiting for exits`；全文见 references/knowledge-base.md §r1584B-2，本行仅留路由）
## r1585C-4 · 级联只作用自身：归档父项不得连坐子项，“全部”才是显式级联（来源：docs.openclaw.ai/releases/2026.12.19.md（130,102 B / 12,087 词，2026-12-24 r1585C 实拉），Web UI 段；逐串命中 `Keeps visible child chats active when you archive only their parent` / `Nested chats move to the top level` / `Archive all can still include nested chats`；全文见 references/knowledge-base.md §r1585C-4，本行仅留路由）
- **r1586B-1** 手动“立即执行”是旁路：不推进排期锚点，也不消耗活跃窗口（来源：openclaw releases 2026.12.14 §Automations and Scheduling（PR #223996）；逐串命中 `Fixes recurring watchers drifting off schedule after you select Run now` / `even when the manual check falls outside active hours`）→ 全文见 references/knowledge-base.md §r1586B-1；本行仅留路由。
- **r1587C-1** 旧一次 run 的重试等待不得挡住新排期：recurring 自动化到点照跑（来源：openclaw releases 2026.12.19 §Automations and Scheduling；逐串命中 `Fixes recurring automations skipping their newly scheduled time because OpenClaw was still waiting to retry a failed run on the old schedule` / `The failure stays in the history. New failures still follow the usual retry delays`）→ 全文见 references/knowledge-base.md §r1587C-1；本行仅留路由。
- **r1587C-4** 工具中途重载：已创建过哪些自动化要记账，同一计划不建两份（来源：openclaw releases 2026.12.19 §Automations and Scheduling；逐串命中 `Keeps track of which automations an agent has already created so it can finish the same plan if its tools reload mid-task`）→ 全文见 references/knowledge-base.md §r1587C-4；本行仅留路由。
- **r1590C-1** 静默自动化别把子代理的原始答复当本轮结果发出去或记成 run summary（来源：openclaw releases 2026.12.8 §Automations and Scheduling；逐串命中 `Fixes silent scheduled automations that collect a child result through Code Mode `agents.run()` and finish with `NO_REPLY` still posting the child's raw answer and saving it as the run summary.`）→ 全文见 `references/knowledge-base.md` §r1590C-1；本行仅留路由。
- **r1591C-4** 排队的 follow-up 必须钉住原会话：插件投递按「排队时的聊天」定向，不然会发到错的会话里（来源：openclaw releases 2026.12.20 §Plugins and Integrations；逐串命中 `Keeps the original chat attached to queued follow-ups so plugins can deliver them to the right conversation, including on Telegram and Feishu.`）→ 全文见 `references/knowledge-base.md` §r1591C-4；本行仅留路由。
- **r1593C-1** 运行中只改名称/超时/模型/cron 表达式，一次性 watcher 成功后仍停；改任务/权限/时区会排替代 run（来源：openclaw releases 2026.12.15 §Automations and Scheduling（PR #219506 / #223876）；逐串命中 `A run-once watcher can now stop after success even if you changed just its cron expression, name, timeout or model during the run / Changing only the delivery destination can also preserve completion after successful delivery if the source and permissions remain equivalent / Changing the task, permissions, time zone or stagger, or changing both timing and delivery requirements, can leave a replacement scheduled`）→ 全文见 `references/knowledge-base.md` §r1593C-1；本行仅留路由。
- **r1598B-6** 自动化配置不合法（空模型名/工具清单畸形/触发器或 run-once 参数错）整单拒绝，不得静默保留旧值、只存半截或变成重复跑（来源：openclaw releases 2026.12.17 §Automations and Scheduling（PR #227061 / #227127）；逐串命中 `Reports invalid cron settings such as a blank model name or a malformed tool list / Rejects malformed triggers and invalid run-once settings before the Gateway saves a cron job`）→ 全文见 `references/knowledge-base.md` §r1598B-6；本行仅留路由。
- **r1599B-3** 翻页遇空页或整页重复就停：游标失效时别死循环（来源：openclaw releases 2026.12.12 §Native Apps（PR #219209）；逐串命中 `Fixes scrolling through older messages on iOS getting stuck when the Gateway returns an empty page or repeats a message already on screen.`）→ 全文见 `references/knowledge-base.md` §r1599B-3；本行仅留路由。
- **r1600C-2** 保存外援配置即作用于已在飞的工作流；进行中的会话续聊但外援先前保留的状态被清掉（来源：Dify docs 2026-12-25 r1600-C 实拉 https://docs.dify.ai/en/cloud/use-dify/build/new-agent/external-agents.md；逐串命中 `once the change is saved, new calls to the agent use it, including calls from workflow runs already in progress` / `Chatflow conversations already under way carry on, but the agent can no longer use what it kept from their earlier turns`）→ 全文见 `references/knowledge-base.md` §r1600C-2；本行仅留路由。
- **r1601A-1** 回答流式按变量占位顺序放行，不按上游执行顺序（来源：Dify docs 2026-12-25 r1601-A 实拉 https://docs.dify.ai/en/cloud/use-dify/nodes/answer.md；逐串命中 `outputs all content up to the first unresolved variable, then waits for that variable to resolve before continuing` / `The sequence of variables in your Answer node determines streaming behavior, not the execution order of upstream nodes`）→ 全文见 `references/knowledge-base.md` §r1601A-1；本行仅留路由。
- **r1601A-6** 触发器执行占独立配额：Sandbox 每流最多 2 个且总量一次性不重置（来源：Dify docs 2026-12-25 r1601-A 实拉 https://docs.dify.ai/en/cloud/use-dify/nodes/trigger/overview.md；逐串命中 `Sandbox accounts are limited to 2 triggers per workflow` / `Trigger events (workflow executions initiated by triggers) count against a quota that varies by plan. On Sandbox, it's a one-time total that never resets`）→ 全文见 `references/knowledge-base.md` §r1601A-6；本行仅留路由。
- **r1601B-3** Batch CSV 硬契约：必须 Unicode UTF-8 否则导入失败；失败行标错仍占 run（来源：Dify docs 2026-12-25 r1601-B 实拉 https://docs.dify.ai/en/cloud/use-dify/publish/webapp/workflow-webapp.md；逐串命中 `Each row becomes one workflow execution` / `CSV files must use Unicode encoding to prevent import failures` / `Failed items are clearly marked with error details`）→ 全文见 `references/knowledge-base.md` §r1601B-3；本行仅留路由。
- **r1602A-5** Web App 嵌入 inputs：embed.js 先把每个值 GZIP+base64 再拼 URL query；text-input/paragraph 超长静默截断、number 用 `Number()` 转、options 必须命中预置项；嵌入对象是已发布 Web App（来源：Dify docs 2026-12-25 r1602-A 实拉 `https://docs.dify.ai/en/cloud/use-dify/publish/webapp/embedding-in-websites.md`；逐串命中 `compressed using GZIP and encoded in base64 before being appended to the URL` / `truncated if its length exceeds the maximum allowed length`）→ 全文见 `references/knowledge-base.md` §r1602A-5；本行仅留路由。
- **r1602B-4** Dify 接外部 A2A Agent 的准入：对端必须公网 HTTPS:443 + 公共 CA + 无重定向，Card 在 `/.well-known/agent-card.json` 且严格匹配 A2A 1.0（未定义字段/类型错/除 Traceability 外 required extension 都拒）；`extendedAgentCard=true` 时须在 interface URL 下同 token 可取合法卡否则 `Could not verify the Agent Card.`；任务不得反问用户（INPUT_REQUIRED/AUTH_REQUIRED 会挂到 wait limit）（来源：Dify docs 2026-12-25 r1602-B 实拉 `https://docs.dify.ai/en/cloud/use-dify/build/new-agent/prepare-external-agents.md`；逐串命中 `HTTPS on port 443, with a certificate from a public certificate authority, reachable from the public internet without redirects` / `matches the A2A 1.0 schema exactly` / `any extension marked as required, other than Traceability` / `Could not verify the Agent Card.` / `Dify can't answer either request`）→ 全文见 `references/knowledge-base.md` §r1602B-4；本行仅留路由。
- **r1602B-5** Dify 发给外部 A2A Agent 的请求契约：文本 part 永远第一且 `mediaType: text/plain`（空也发）、文件以 base64 `raw` 逐个 part（最多 5 个，文档 15MB/图 10MB/总 30MB），只发 Card `defaultInputModes` 列出的 5 类；`contextId` 仅已发布 Chatflow 且 agent 曾返回时从第二回合带（Iteration/Loop 内、换 agent 重发布、改 connection/Card 后不带），Dify 不发历史；`messageId` 每次新且不自动重发（仅 Cancel and retry 确认停止后重发）；`acceptedOutputModes` 恒空（来源：同上 `prepare-external-agents.md`；逐串命中 `always comes first, even when empty` / `A task carries up to 5 files: 15 MB per document, 10 MB per image, and 30 MB in total` / `Dify sends no history, so store the conversation's history on your side, keyed by contextId` / `Dify never resends a call` / `acceptedOutputModes is always empty`）→ 全文见 `references/knowledge-base.md` §r1602B-5；本行仅留路由。
- **r1602B-6** Dify 收外部 A2A Agent 结果的验收与轮询：30 秒内可回 `{"message"}` 否则 `{"task"}`；只从 completed Task 的 artifacts 或 Message 的 parts 读结果（`status.message`/history 不算），默认必填输出 `text`，缺则 `Required output text was not provided.`；JSON 对象 key 匹配输出；文件仅 PDF/TXT/MD/PNG/JPEG 且 HTTPS URL 须无 token 无重定向；`GET tasks/{id}` 约 5 秒一次、返回裸 Task 同 id；取消要确认已停且 30 秒内报 CANCELED，不能停回 501（来源：同上 + `a2a-endpoint-example.md`；逐串命中 `Reply with a Message when the answer is ready within 30 seconds, or with a Task when it takes longer` / `Dify reads the result from the artifacts of a completed Task, or from the parts of a Message` / `Required output text was not provided.` / `Checks come about every 5 seconds` / `without the "task" wrapper, and with the same "id"` / `Answer 501 if you can't stop the work`）→ 全文见 `references/knowledge-base.md` §r1602B-6；本行仅留路由。
- **r1602B-7** Iteration 并行模式写同一 conversation variable 会互相覆盖，连 Append 都可能丢 items；要么关闭 Parallel Mode，要么把赋值移到 Iteration 节点之后、用其输出一次性赋值（来源：Dify docs 2026-12-25 r1602-B 实拉 `https://docs.dify.ai/en/cloud/use-dify/nodes/iteration.md`；逐串命中 `Iterations running at the same time overwrite each other's changes, so an Append can lose items` / `assign the variable once after the Iteration node instead, from its output`）→ 全文见 `references/knowledge-base.md` §r1602B-7；本行仅留路由。
- **r1602B-8** User Input 的 Hidden & Pre-Filled 不是秘密：值走 URL query，会出现在地址栏/浏览历史/网络流量，凭证应放 Environment Variables；与 Required 互斥、Single File/File List 不支持、可设默认回退值、Preview 仍显示以便测试（来源：Dify docs 2026-12-25 r1602-B 实拉 `https://docs.dify.ai/en/cloud/use-dify/nodes/user-input.md`；逐串命中 `Hidden fields are not secret` / `visible in the browser address bar, browser history, and network traffic` / `These two options are mutually exclusive` / `Single File and File List fields do not support this feature` / `default value as a fallback`）→ 全文见 `references/knowledge-base.md` §r1602B-8；本行仅留路由。
- **r1602C-4** Knowledge Pipeline 用户输入分「每入口私有」与「全局」两层：私有挂在数据源右侧 + 仅该源及下游可引用、选该源才填；全局所有节点可引用、无论选哪个源都要填；7 种字段（Text≤256/Paragraph/Select 固定/Boolean/Number/Single/File List）；Test Run 每次只能传 1 个文件；发布后可选择 Publish as a Knowledge Pipeline 存为模板（仅 Pro/Team）（来源：Dify docs 2026-12-25 r1602-C 实拉 https://docs.dify.ai/en/cloud/use-dify/knowledge/knowledge-pipeline/knowledge-pipeline-orchestration.md 与 publish-knowledge-pipeline.md；逐串命中 `Unique Inputs for Each Entrance` / `Global Inputs for All Entrances` / `only one file upload is allowed per test run` / `Publish as a Knowledge Pipeline`）→ 全文见 `references/knowledge-base.md` §r1602C-4；本行仅留路由。
- **r1602C-6** Dify 2026-12 套餐额度表：Sandbox 500 次/月、Pro/Team 不限；每分钟请求 Sandbox 50、Professional 300、Team 600；2026-12-17 前创建的 Sandbox 月度限额自 2027-01-01 才生效；余额看 Settings > Billing 的 App Runs（来源：Dify docs 2026-12-25 r1602-C 实拉 https://docs.dify.ai/en/cloud/use-dify/workspace/app-run-limits.md；逐串命中 `| App runs per month | 500 | Unlimited | Unlimited |` / `50 | 300 | 600` / `created before December 17, 2026 get the monthly limit starting January 1, 2027`）→ 全文见 `references/knowledge-base.md` §r1602C-6；本行仅留路由。
- **r1603A-1** Agent 节点三形态：邀请已发布 Agent（中心更新自动传导、Make a copy 脱离）、本节点一次性 Agent（可 Save to Agents）、外部 Agent；两节点邀同一 Agent 也各自独立沙箱、不共享文件/工具安装；导入工作流会把受邀 Agent 变成一次性副本（来源：Dify docs 2026-12-25 r1603-A 实拉 `https://docs.dify.ai/en/cloud/use-dify/nodes/agent.md` 22,035B `8d7d98ed3558`；逐串命中 `when a published agent already does the job` / `built on this node for a job only this step needs` / `Two nodes that invite the same agent` / `each invited agent in it becomes a one-time copy`）→ 全文见 `references/knowledge-base.md` §r1603A-1；本行仅留路由。
- **r1603A-2** 新 Agent 节点任务变量硬上限：text 变量超 4,000 字符、number/object/array 超 2,000 即截断；system/environment/conversation 变量不能直接传，先用 Template 节点输出再引用；长文传文件而非变量；识图须视觉模型（来源：同上 `nodes/agent.md`；逐串命中 `Text variables you pull in are truncated at 4,000 characters` / `numbers, objects, and arrays at 2,000` / `The task can't pass system, environment, or conversation variables` / `use a vision-capable model`）→ 全文见 `references/knowledge-base.md` §r1603A-2；本行仅留路由。
- **r1603A-7** Chatflow 里 Agent 会话默认跨轮续接（历史+文件），同 Chatflow 两个 Agent 节点各自独立；改 Agent 后要重发 Chatflow 才生效且发布清空旧历史/文件；Preview 不随发布刷新、需 Restart 才看新变化（来源：同上 `nodes/agent.md`；逐串命中 `Two Agent nodes in the same Chatflow keep separate sessions` / `Publishing also clears the agent` / `click Restart to start a new conversation`）→ 全文见 `references/knowledge-base.md` §r1603A-7；本行仅留路由。

- **r1603B-2** Dify 自定义端点只有 moderation / external_data_tool 两类：POST JSON + `Authorization: Bearer {api_key}`；保存配置时发 `point=ping` 必须回 `{"result":"pong"}`；Dify 访问不到内网要先公网隧道（来源：Dify docs 2026-12-25 r1603-B 实拉 https://docs.dify.ai/en/cloud/use-dify/workspace/api-extension/api-extension.md 8,866B `182e882c9269`；逐串命中 `moderation` / `external_data_tool` / `"point": "ping"` / `"result": "pong"`）→ 全文见 `references/knowledge-base.md` §r1603B-2；本行仅留路由。
- **r1603B-3** 外部数据工具 `app.external_data_tool.query`：`tool_variable` 指明调用来源，`inputs` 为用户变量，`query` 非会话应用为 null；响应必须 `{"result": "<字符串>"}`（来源：Dify docs 2026-12-25 r1603-B 实拉 https://docs.dify.ai/en/cloud/use-dify/workspace/api-extension/external-data-tool-api-extension.md 2,575B `8a2be2859ada`；逐串命中 `tool_variable` / `"result": string` / `string | null`）→ 全文见 `references/knowledge-base.md` §r1603B-3；本行仅留路由。
- **r1603B-4** Cloudflare Workers 部署 Dify 自定义端点：`TOKEN` 走环境变量且 `wrangler.toml` 不入库、Dify 填 endpoint 不能漏路径、BearerAuth + zod 校验 `point` 白名单；`npm run dev` 本地调、`wrangler tail` 看线上日志（来源：Dify docs 2026-12-25 r1603-B 实拉 https://docs.dify.ai/en/cloud/use-dify/workspace/api-extension/cloudflare-worker.md 5,470B `13ebca5cc019`；逐串命中 `do not commit wrangler.toml` / `not to omit the` / `wrangler tail`）→ 全文见 `references/knowledge-base.md` §r1603B-4；本行仅留路由。
- **r1603C-1** Agent Knowledge Retrieval 命中的知识库图片只以文本到达下游（caption/alt text/OCR 文本），原图文件不传递；需要原图要另配文件输入/图片节点（来源：Dify docs 2026-12-25 r1603-C 实拉 https://docs.dify.ai/en/cloud/use-dify/nodes/knowledge-retrieval-v2.md 6,193B `25e83929ced6`；逐串命中 `reach later nodes only as text` / `The image files themselves aren't passed on`）→ 全文见 `references/knowledge-base.md` §r1603C-1；本行仅留路由。
- **r1603C-2** Agent Knowledge Retrieval 无命中仍成功、返回空 `result`；禁止无依据作答时必须在 LLM 前加 IF/ELSE 判 `result` 为空并分流（节点自身不报错）（来源：同上 `nodes/knowledge-retrieval-v2.md` 6,193B `25e83929ced6`；逐串命中 `The node still succeeds when no content matches` / `returning an empty` / `add an IF/ELSE node` / `check whether`）→ 全文见 `references/knowledge-base.md` §r1603C-2；本行仅留路由。
- **r1604A-1** Answer 节点按模板变量出现顺序流式截断：先输出到第一个未解析变量前，不等上游执行顺序；Loop/非并行 Iteration 每轮都流式输出（来源：Dify docs 2026-12-25 r1604-A 实拉 https://docs.dify.ai/en/cloud/use-dify/nodes/answer.md 4,502B `b8968b5a8a3a`；逐串命中 `outputs all content up to the first unresolved variable` / `Variable Order Matters` / `Inside a Loop, or an Iteration with Parallel Mode off, an Answer node streams in every round`）→ 全文见 `references/knowledge-base.md` §r1604A-1；本行仅留路由。
- **r1605B-2** Dify 挂件 `difyChatbotConfig` 非 inputs 字段：`containerProps` 支持对象/字符串 style 与 className，`draggable` + `dragAxis` x/y/both，`systemVariables`（user_id/conversation_id）与 `userVariables`（avatar_url/name），`isDev`/`baseUrl`；config 必须在 embed script 前加载、应用须已发布、改后 republish；与 r1602A-5 仅 inputs 的边界不重叠（来源：Dify docs 2026-12-25 r1605-B 实拉 https://docs.dify.ai/en/cloud/use-dify/publish/webapp/embedding-in-websites.md 9,321B `3f644e274393`；逐串命中 `dragAxis` / `containerProps` / `systemVariables` / `userVariables` / `avatar_url` / `isDev`）→ 全文见 `references/knowledge-base.md` §r1605B-2；本行仅留路由。
- **r1605C-2** Dify Knowledge Pipeline 可从页面左下 `Import from a DSL File` 导入；knowledge pipeline DSL 与 workflow DSL 同为 YAML 标准，含 Data Sources（本地文件/网站/在线文档/在线云盘/爬虫）、Data Processing、Knowledge Configuration、Node Orchestration、User Input Form 五块；Customized 模板是用户创建并发布的 pipeline，可选作起点/导出 DSL/看详情/删除（来源：Dify docs 2026-12-25 r1605-C 实拉 https://docs.dify.ai/en/cloud/use-dify/knowledge/knowledge-pipeline/create-knowledge-pipeline.md 5,998B `80777c478517`；逐串命中 `Import from a DSL File` / `knowledge pipeline uses the same YAML format standard` / `Local files, websites, online documents, online drive, web crawler` / `Customized templates are user-created and published knowledge pipeline` / `export the DSL`）→ 全文见 `references/knowledge-base.md` §r1605C-2；本行仅留路由。
- **r1605C-3** Dify 聊天挂件 CSS 定制：`#dify-chatbot-bubble-button` 上覆盖 `--dify-chatbot-bubble-button-bottom/right/left/top`（1rem/1rem/unset/unset）、`bg-color`（#155EEF）、`width/height`（50px）、`border-radius`（25px）、`box-shadow`、`hover-transform`（scale(1.1)）；`containerProps` 内联 style 与 className（`dify-chatbot-bubble-button-custom`）按 CSS specificity 覆盖；iframe 响应式用 `padding-bottom:75%` 包裹；排障查 token、config 先于 embed script、CSP/HTTPS、已发布且改后 republish（来源：Dify docs 2026-12-25 r1605-C 实拉 https://docs.dify.ai/en/cloud/use-dify/publish/webapp/embedding-in-websites.md 9,321B `3f644e274393`；逐串命中 `--dify-chatbot-bubble-button-bg-color` / `--dify-chatbot-bubble-button-width` / `--dify-chatbot-bubble-button-border-radius` / `dify-chatbot-bubble-button-custom` / `Apply these methods based on CSS specificity` / `padding-bottom: 75%` / `Check that configuration loads before the embed script`）→ 全文见 `references/knowledge-base.md` §r1605C-3；本行仅留路由。
- **r1606B-1** 多 LLM 节点共用同一模型时建 LLM 类型 Environment Variable：变量承载 provider/model/参数，各 LLM 节点把 Model 切到 variable mode 绑定，改变量同步更新所有绑定节点；prompt 等仍留各节点（来源：Dify docs 2026-12-25 r1606-B 实拉 https://docs.dify.ai/en/cloud/use-dify/nodes/llm.md 8,739B `f4b6bb3c760e`；逐串命中 `choose a model with its parameters.` / `to variable mode` / `updates every node bound to it.` / `The variable carries the provider, model, and model parameters`）→ 全文见 `references/knowledge-base.md` §r1606B-1；本行仅留路由。
- **r1606B-2** Dify 画布快捷入口：`⌘/Ctrl+K` 全局搜索，光标在文本框内不响应；`@app`/`@knowledge`·`@kb`/`@plugin`/`@agents`/`@node`（仅当前画布）；`/create` 描述建应用、`/refine` 改当前 Workflow/Chatflow（仅打开时）；画布 `V/H/C` 指针/手型/评论、`Shift` 高亮选中节点变量连线、`Ctrl/Cmd+O` 整理节点、`Ctrl/Cmd+1` 适应画布、`Shift+1` 100%、`Shift+5` 50%、`Alt/Option+R` 测试运行、`Ctrl/Cmd+D` 复制（来源：Dify docs 2026-12-25 r1606-B 实拉 https://docs.dify.ai/en/cloud/use-dify/build/goto-anything.md + shortcut-key.md；逐串命中 `Click outside the field first.` / `search nodes on the open canvas` / `only when one is open` / `Highlight the selected node's variable connections` / `Organize nodes` / `Zoom to fit` / `Test run`）→ 全文见 `references/knowledge-base.md` §r1606B-2；本行仅留路由。
- **r1606B-3** 外部 Agent 节点输入边界：Agent task 文本+变量 ≤200 KB，超长节点失败且不到达 Agent；Chatflow 每轮只发 task，要传用户消息须用 `/` 插 `query`（User Input）与 `files`；仅发 PDF/TXT/MD/PNG/JPEG 且须被 Agent overview 的 Default input formats 按名或 `image/*` 覆盖，否则节点失败；User Input 文件字段 Support File Types 要对齐（来源：Dify docs 2026-12-25 r1606-B 实拉 https://docs.dify.ai/en/cloud/use-dify/nodes/agent.md；逐串命中 `can be up to 200 KB. Longer text fails the node without reaching the agent.` / `what reaches the agent each turn is the task.` / `Dify sends the agent only PDF, TXT, MD, PNG, and JPEG files.` / `by name or by a wildcard such as` / `Any other file makes the node fail.`）→ 全文见 `references/knowledge-base.md` §r1606B-3；本行仅留路由。
- **r1607A-2** Dify Text Generator 是单轮无历史应用：prompt 是唯一上下文，新建自动插入 paragraph 型 `query` 变量，可选 API-based Variable 运行时拉外部值，每次 Generate 存版本，可 4 模型并排对比（来源：Dify docs 2026-12-25 r1607-A 实拉 https://docs.dify.ai/en/cloud/use-dify/build/text-generator.md 10,437B `81b74ab3e1b3`；逐串命中 `Text Generators are simple single-turn apps` / `Since a Text Generator runs in a single turn with no conversation history, the prompt is the model's only source of context` / `a paragraph-type` + `query` + `automatically inserted` / `API-based Variable` / `Each generation is saved as a version` / `run up to 4 models simultaneously`）→ 全文见 `references/knowledge-base.md` §r1607A-2；本行仅留路由。
- **r1607A-3** Dify Document Extractor 格式/输出契约：支持 EML/MSG、EPUB/VTT、Excel/CSV 转 Markdown 表；VTT 同说话人连续语句合并；单文件输出 string、多文件 array[string]，变量名 `text`（来源：Dify docs 2026-12-25 r1607-A 实拉 https://docs.dify.ai/en/cloud/use-dify/nodes/doc-extractor.md 4,720B `4a317f4eaa88`；逐串命中 `EML and MSG files for email content extraction` / `VTT subtitle files merge consecutive utterances by the same speaker` / `Single file input produces a` / `Multiple file input produces an` / `The output variable is named`）→ 全文见 `references/knowledge-base.md` §r1607A-3；本行仅留路由。
- **r1607B-2** Dify for Education：在校师生用学校邮箱验证可免费用 Yearly Professional（每年重验）；200 一次性 AI credits 不按月续，个人/校友邮箱不合格，一验证仅限一个 workspace、不能套在已有付费计划上，到期不自动续费回 Sandbox，改账号邮箱可能被撤销（来源：Dify docs 2026-12-25 r1607-B 实拉 https://docs.dify.ai/en/cloud/use-dify/workspace/subscription-management.md 6,648B `27ff950b0612`；逐串命中 `Yearly Professional plan for free` / `Re-verification is required annually` / `200 one-time credits` / `school-issued email address` / `Personal and alumni-only email addresses aren` + `eligible` / `one workspace per verification` / `cannot be applied to an existing paid plan` / `doesn` + `renew automatically`）→ 全文见 `references/knowledge-base.md` §r1607B-2；本行仅留路由。
- **r1608A-1** Dify Schedule Trigger 配置契约：每 workflow 最多 1 个、无输出变量但刷新 `sys.timestamp`、预览未来 5 次；DOM/DOW 同时指定按 OR 触发（`1 2 3 4 4`=4月3日+4月每个周四），`L`/`5L` 语义（来源：Dify docs 2026-12-25 r1608-A 实拉 https://docs.dify.ai/en/cloud/use-dify/nodes/trigger/schedule-trigger.md 4,978B `896b086c2914`；逐串命中 `Each workflow can have at most one schedule trigger` / `you can see the next 5 scheduled execution times` / `sys.timestamp` / `1 2 3 4 4` / `5L`）→ 全文见 `references/knowledge-base.md` §r1608A-1；本行仅留路由。
- **r1608A-2** Dify Integration/Webhook 触发器排查：未试跑不进监听态、只认已发布且 Access Point 开；每 integration 每 workspace 最多 10 订阅、宽订阅可复用；Webhook method/content-type 须匹配、抽参变量名=请求 key 名（来源：Dify docs 2026-12-25 r1608-A 实拉 https://docs.dify.ai/en/cloud/use-dify/nodes/trigger/plugin-trigger.md 6,432B `ccc70c3a1e45` + webhook-trigger.md 9,061B `95d647eac47b` + overview.md 4,292B `861d4e28511f`；逐串命中 `puts the trigger into a listening state` / `up to 10 subscriptions per workspace` / `Subscribe to all available events` / `must match the key name`）→ 全文见 `references/knowledge-base.md` §r1608A-2；本行仅留路由。

- **r1608C-2** Workflow Web App 是离散任务 UI 非对话：按 Start 变量生成表单，单次结果有 Copy/Save/Feedback/More like this；Saved 项含原始 inputs+full outputs 且跨会话保留；More like this 开启后以 slight variations 重跑整条 workflow；Run Batch 每行一次执行、并行、失败标 error details（来源：Dify docs 2026-12-25 r1608-C 实拉 `publish/webapp/workflow-webapp.md` 6,450B `704b415cfe01`；逐串命中 `Each saved result includes the original inputs and full outputs` / `Saved results persist across user sessions` / `When you enable **More like this** in your workflow settings` / `The workflow runs again with slight variations`）→ 全文见 `references/knowledge-base.md` §r1608C-2；本行仅留路由。
- **r1608C-3** App Features 前置与硬上限：TTS/STT 仅在工作区配默认语音模型后才出现在 Features 面板；Follow-up 自定义 prompt≤1,000 字符可调数量/措辞/长度；上传单文件 Images 10MB / Documents 15MB / Audio 50MB / Video 100MB；Citations 仅知识库引用时显示；OpenAI Moderation 用 AI credits 免费、用自己的 OpenAI Key 未配置则每条消息报错，Keywords 命中任一即回预设回复（来源：Dify docs 2026-12-25 r1608-C 实拉 `build/additional-features.md` 7,885B `52c5bdda1c3c`；逐串命中 `only appears in the **Features** panel when a default TTS model is configured` / `custom prompt (up to 1,000 characters)` / `Images: 10 MB` / `Video: 100 MB` / `Without it, each message fails with an error instead of a reply`）→ 全文见 `references/knowledge-base.md` §r1608C-3；本行仅留路由。
- **r1609C-2~3** Horizon 信息简报分档：每条只路由一个 Profile（四文件定义 match/analysis/enrichment/输出块），threshold 0–10、topic_dedup 档内、全局配额在过滤去重后；块级 tools 必须显式声明、引用须来自真实工具返回；history_search 本地 BM25 按简报日期窗口、每项一次跨语言共享、最多3候选×500字符、候选非关系证明（来源：Thysrael/Horizon `docs/profiles.md` 3,836B，2026-12-25 r1609-C 实拉；逐串命中 `each item is routed to one profile` / `Unknown tools are rejected` / `local BM25 ranking` / `Results are candidates, not proof of a relationship`）→ 全文见 `references/knowledge-base.md` §r1609C-2~3；本行仅留路由。
- **r1611A-3** 看板驱动 agent 任务状态机：四列 todo/doing/review/done 由服务端流转；进 doing 且无活会话→按卡片 workspace 开新聊天，失败退回 todo+error；首条任务带 `[Board context]` 标记（卡片/看板/列/其他未结卡片/可用的 `alma board` 命令），聊天停 4 秒→review+lastReply，blocked 留 doing 且 needsYou，done/todo 只由人或主 agent 设；auto-run 按 parallel 槽位补 todo，新板默认 5、0 手动；附件先上传暂存再随卡片 attach 认领（坏 id 整单 400 不变），保证自动开工前文件已到；gather 先由宿主按 pane 确定性建卡再由 agent 改写标题正文（来源：alma docs/board.md，25,133 B，r1611-A 经 GitHub MCP 实拉；逐串命中 `Upload first, then claim` / `held 4 s` / `only ever set by a person` / `BOARD_CONTEXT_MARKER` / `gatherPrompt`）→ 全文见 `references/knowledge-base.md` §r1611A-3；本行仅留路由。
- **r1611C-3** 配额/权限/账号资格失败是终态：停整段 AI stage，不逐条重试也不自动切到 API 计费，取消在途批次；已收请求仍可能计费，流已开始也可能才报错；临时故障才有限重试；validate_config 只证明本地连接/权限，账号可用性要用 models 返回的精确 model slug 跑 check（来源：Thysrael/Horizon docs/chatgpt.md 6,927 B，2026-12-25 r1611-C 经 GitHub MCP 实拉；逐串命中 `switching that request to API billing` / `does not prove account eligibility` / `identity sign-in alone does not grant inference access`）→ 全文见 references/knowledge-base.md §r1611C-3；本行仅留路由。

## r1614C-3 · GET 交接链接可触发写操作：写链接必须分离并明示“打开即执行”；tracking 参数一律忽略，写幂等靠 nonce 回执而非响应缓存（全文见 `references/knowledge-base.md` §r1614C-3；提升层：工具／工作流）
- 要点：Operator 视图把可复制的 `…/g/{token}/{base64url(path)}` 收进 HANDOVER 块，附固定警告“Opening a WRITE handover URL executes the operation.”，且不内联进 NEXT 行（否则挤爆首屏预算）；Reader 视图零绝对 URL、只有不透明 `op=<base64url>` 并标明 READ/WRITE。所有能力链接必须**忽略 query string**（平台注入 `?source=chatgpt`/`?utm_*` 曾打坏真实写入），query 不得影响路由/nonce/执行；`/g/` 只 302、drop query，坏目标一律 404。nonce 不随时间过期，绑定程序：重放同程序 `ALREADY_APPLIED`、同 nonce 换程序 `409 NONCE_REUSE`。只有只读/dry-run 进 30 秒响应缓存（workspace 版本/授权/STAGED ticket 变即失效），**已提交写永不缓存，走回执重放**。
