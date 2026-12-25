# wb-flow-automation · 知识库镜像

## r1354A-1 · 错误工作流的告警证据链是残缺的：触发节点出错时没有 execution.id/url，只有 retryOf 才带重试标记

来源：n8n 官方文档《Handle errors gracefully》`https://docs.n8n.io/flow-logic/error-handling/`（2026-12-15 r1354A 实拉，519,347 字节，页面正文 4,446 字符）；逐串命中 `The error workflow must start with the Error Trigger` / `You can use the same error workflow for multiple workflows` / `requires the execution to be saved in the database` / `only present when the execution is a retry of a failed execution` / `There's less information in execution{} and more in trigger{}` / `force executions to fail under your chosen circumstances`。全库 `Error Trigger` 0、`retryOf` 仅 1 处（wb-execute-discipline 的重试语义，非载荷字段）。

## r1354A-2 · 子工作流的输入契约三选一：字段定义 / JSON 示例 / 全收；有错就调不动，构建期靠 pin data

来源：n8n 官方文档《Break workflows into smaller parts》`https://docs.n8n.io/flow-logic/subworkflows/`（2026-12-15 r1354A 实拉，548,265 字节）；逐串命中 `Define using fields below` / `Define using JSON example` / `Accept all data` / `Sub-workflow mustn't contain errors ... the parent workflow can't trigger it` / `pin example data in the trigger node` / `Save successful production executions`。调用白名单已由 knowledge-governance r1262C-2 覆盖、子流不占额度已由 ei-reliability r1288A-3 覆盖，本条为输入契约与构建路径增量（重叠约 40%）。

## r1354A-3 · 错误通知按"错误 × 流程 × 24 小时"去重，且测试态一律不通知

来源：Pipedream 文档《Handling Errors》`https://pipedream.com/docs/workflows/building-workflows/errors.md`（2026-12-15 r1354A 实拉，9,850 字节 markdown）；逐串命中 `Two types of errors are raised` / `at most one email, per error, per workflow, per 24 hour period` / `If a different workflow throws a TypeError, you will receive an email` / `will not raise errors as emails, nor are they forwarded to error listeners` / `Fetch errors asynchronously using the REST API`。全库 `duplicate errors` 0。

## r1354A-4 · 默认并发是无序并行：竞态覆盖不报错，队列溢出直接丢事件，限流是固定窗口

来源：Pipedream 文档《Concurrency and Throttling》`https://pipedream.com/docs/workflows/building-workflows/settings/concurrency-and-throttling.md`（2026-12-15 r1354A 实拉，8,821 字节）；逐串命中 `no guarantee that they will execute in the order in which they were received` / `one event can overwrite data from another event` / `and no error will be thrown` / `limiting workflow concurrency to a single worker` / `fixed window throttling` / `doesn't mean that executions will occur 5 seconds apart` / `Up to 100 events will be queued` / `events will be lost` / `Event queues are not currently supported for native workflow triggers`。全库 `fixed window` 0、`events will be lost` 0；`竞态` 多处但均无"队列只服务事件源触发"与"溢出即丢"口径。

## r1354A-5 · 平台会关停：先看生命周期条款，导出的是结构不是凭据

来源：Pipedream 文档《Workflows and String Are Shutting Down on March 31, 2027》`https://pipedream.com/docs/workflows.md`（2026-12-15 r1354A 实拉，193,947 字节页面）；逐串命中 `will shut down on March 31, 2027` / `permanently deleted by April 30, 2027, including the credentials and OAuth tokens` / `download the structure of your workflows as JSON, one project at a time` / `issue a prorated refund` / `no longer accepting signups`。全库 `2027` 0、`platform shutdown` 0。

## r1354B-1 · Langflow 新项目默认自动进 MCP：生成的客户端配置里内嵌着 owner 的 API key

来源：Langflow 官方文档《Use Langflow as an MCP server》`https://docs.langflow.org/mcp-server`（2026-12-15 r1354B 实拉，86,740 字节）；逐串命中 `Langflow automatically adds the project to your MCP server's configuration and makes the project's flows available as MCP tools` / `including when LANGFLOW_AUTO_LOGIN=true` / `Generated client configurations include an API key belonging to the project owner` / `LANGFLOW_ADD_PROJECTS_TO_MCP_SERVERS` / `non-superusers can use existing MCP servers that are already configured, but they cannot configure MCP server connections`。全库 `LANGFLOW_ADD_PROJECTS_TO_MCP_SERVERS` 0、`MCP 配置锁定` 0。

## r1354B-2 · flow 变 MCP 工具有两道闸：必须有 Chat Output，工具名与描述就是模型的路由面

来源：同上页（`https://docs.langflow.org/mcp-server`，2026-12-15 r1354B 实拉）；逐串命中 `The Chat Output component is required to use a flow as an MCP tool` / `To prevent a flow from being used as a tool, clear the checkbox in the first column` / `Tool names and descriptions help MCP clients determine which actions your flows provide and when to use those actions`。全库 `Chat Output` 1 处（wb-agent-evaluation 评测硬前提，语境不同）；`Edit Tools` 0。

## r1354B-3 · 传输默认 `/streamable`，老 SSE 可以整体 404 掉

来源：同上页（`https://docs.langflow.org/mcp-server`，2026-12-15 r1354B 实拉）；逐串命中 `The default project MCP server configuration uses streamable HTTP transport at the URL path /streamable` / `to return 404 from the legacy SSE transport and its message endpoint. Streamable HTTP is unaffected` / `LANGFLOW_MCP_SSE_ENABLED=false` / `ngrok installed and an ngrok authtoken`。全库 `legacy SSE` 0；`streamable` 4 处均为百炼端点/协议面语境，无"默认路径 + legacy 可关"口径。

## r1354B-4 · Activepieces 草稿/发布是双轨：published 锁死不可编辑，改一行就自动派生草稿

来源：Activepieces 官方文档《Version History》`https://www.activepieces.com/docs/flows/versioning`（2026-12-15 r1354B 实拉，183,724 字节；正文 1,486 字符）；逐串命中 `The published version will be locked and uneditable` / `will create a new draft if there is none and copy the published version to the new version` / `Use as Draft` / `This cannot be undone` / `The live flow keeps running its published version` / `the yellow dot marks the draft and the green dot marks the published version`。全库 `Version History` 5 处均非发布双轨语义，`Use as Draft` 0。

## r1354B-5 · 队列优先级与"假延迟"：测试运行插队且不占额度，轮询触发本身就慢 5 分钟

来源：Activepieces 官方文档《Managing Queues》`https://www.activepieces.com/docs/flows/managing-queues`（2026-12-15 r1354B 实拉，213,498 字节）；逐串命中 `This number is the project's concurrency limit` / `All the workers are busy` / `Test runs ... High, and they don't count toward your limit` / `Only queued and paused runs can be cancelled` / `By default they check every 5 minutes`。全库 `worker` 与 `排队` 语境多为 Pipedream 队列，无"测试运行不计额度 + 轮询默认 5 分钟"口径。

## r1358A-1 · Pipedream 执行控制三件套的真语义（来源：https://pipedream.com/docs/workflows/concurrency-and-throttling，2026-12-15 r1358A 实拉原文）
逐串命中：`execution controls` / `fixed window throttling` / `This doesn't mean that executions will occur 5 seconds apart` / `The limit defines how many events (from 0-10000) to process in a given time period` / `The interval ... ranging from 1-10000` / `set the limit to 0` / `Up to 100 events will be queued per workflow` / `Users on paid tiers can increase their queue size up to 10,000` / `If the number of events emitted to a workflow exceeds the queue size, events will be lost` / `Event Queue Full` / `limit concurrency to 1 worker`

- **固定窗口（fixed window）≠ 均匀间隔**：1 次/5 秒表示任意固定 5 秒时间盒内最多 1 次；相邻两次可贴着盒子边界出现，观感像"连发"。判据：要求节拍均匀必须自加等待/退避。
- **limit=0 是软暂停**：限流开启且上限设 0 ⇒ 队列不再触发工作流；比重启/禁用触发器更可逆。
- **队列满即丢事件**：免费层 100 条/工作流（付费可扩至 10,000），溢出报 `Event Queue Full` 并发错误邮件；串行（concurrency=1）时 200 条只保留前 100。
- **并发与队列是同一个预算的两端**：调低 workers 会把并发压力转成排队/溢出压力，必须同时评估 queue size。
- 判重说明：`wb-flow-automation` 旧节已覆盖 Activepieces 的排队/并发上限与轮询 5 分钟；本条只保留 Pipedream 的固定窗口语义、limit=0 与 100/10,000 队列容量增量（重叠 <60%，属增量落地）。
## r1358B-1 · Activepieces：agent 作为流程步骤的四条网络判定（来源：https://www.activepieces.com/docs/agents/in-flows，2026-12-15 r1358B 实拉原文）
逐串命中：`If you can write the rule in one sentence without saying "depends", it's a condition, not an agent` / `leave AI Model empty` / `An agent marked Not published yet is listed too, but a flow can only run it once it's published` / `Edits you make to the agent reach your flows once you publish them ... Until then, flows keep running the version that was live` / `While a published flow runs the agent, it can't be deleted or moved to another project` / `Ask for structured output` / `Prose is hard to branch on, because the phrasing drifts every run` / `Ask for the fewest fields the next step needs`

- **规则 vs agent 的判据**：能用一句不含"depends"的话写清的，是条件；只有"每次要看情况"的部分才交给 agent。
- **两态发布**：流程只跑"已发布"版本；未发布 agent 出现在选择列表但运行不了；改 agent 必须发布才进流程。
- **引用保护**：已发布流程正在使用某 agent 时，该 agent 不可删除/移项目，需逐流程移除并重新发布。
- **要结构化输出**：散文结果每次措辞都漂，分支不稳；字段按"下游要路由的那几个"给，多给一个就多一处出错面；`AI Model` 留空由 agent 自带。
- 判重说明：`wb-flow-automation` 旧节覆盖 Activepieces 的排队/发布双轨；本节的"规则 vs agent 判据""未发布不可跑""引用阻止迁移""最小字段集"四处为增量（重叠 <60%）。
## r1358B-2 · Make 场景设置的四个静默行为开关（来源：https://help.make.com/scenario-settings，2026-12-15 r1358B 实拉原文）
逐串命中：`If there's an incomplete execution, no new runs are processed until all incomplete executions are resolved` / `By default, Make processes webhooks in parallel` / `Your logs will still show that a run happened, but without the actual payload` / `there are very limited options to solve errors` / `If your incomplete executions folder is full when an error occurs, Make discards the failed data` / `The data in this folder counts towards the storage limits` / `If a scenario starts with an instant trigger, the setting is ignored and the scenario is deactivated immediately` / `By default, Make commits data only when the entire scenario finishes successfully`

- **顺序处理 = 可能回堵**：开启后逐次串行，且任一未解决 incomplete execution 都会挡住后续所有新运行；webhook 默认并行，只有开了该开关才排队。
- **数据保密 = 放弃排错**：执行日志保留"跑过"但不留载荷，官方注明出错可用的手段非常有限。
- **满盘即弃**：incomplete executions 目录占套餐存储；满了就丢失败数据，不可恢复。
- **即时触发器绕过停用阈值**：webhook 类场景第一条错误即停用，"错误前停用"阈值被忽略；默认整场成功才提交，要部分提交需开 commit after each module。
- 判重说明：库内已有 Make 空聚合与指数退避；本节的顺序处理回堵、保密开关代价、满盘丢弃、instant trigger 绕过阈值四处为零命中增量。
## r1358C-3 · n8n 子流程：不烧配额的复用单元与双向追踪（来源：https://docs.n8n.io/flow-logic/subworkflows，2026-12-15 实拉原文）
逐串命中：`Sub-workflow executions do not count towards your plan's monthly executions or active workflow limit` / `When executed by another node` / `passes data back to the Execute Sub-workflow node` / `View sub-execution` / `Execute Sub-workflow Trigger`

- 子流程执行不计入月度执行额度与活跃工作流上限 ⇒ 抽子流程是纯收益。
- 接口固定：父→子 `Execute Sub-workflow Trigger`；子→父由最后一节点回传给 `Execute Sub-workflow`。
- 双向 `View sub-execution` 下钻，排障不必靠日志拼。
- 判重说明：库内 n8n 条目覆盖队列模式与错误处理；"子流程不烧配额"与"双向下钻"为零命中增量。
## r1359A-1 · Activepieces 画布的完整性门（building-flows，2026-12-15 r1359A 实拉）

逐串命中：`Incomplete` / `Publish` 保持禁用直到补齐 / `Complete` 步数提示 / Copy 后 `Paste After` / 名字自动加 `Copy`

- 每步改动即时保存；必填留空即该步 `Incomplete`，Publish 一直禁用；顶部提示一键跳到第一个未完成步骤。
- 跨流程复用＝复制步骤 + 目标流程右键 Paste After，设置随行、名字加 Copy 后缀，粘贴后应改名。
- 步骤可拖入 loop/router 分支的 `+` 位置改变归属。

## r1359A-2 · Dify 插件类型按调用方向选（Choose a Plugin Type，2026-12-15 r1359A 实拉）

- 出站调用=Tool；入站被调=Extension(Endpoint)；替换推理循环=Agent Strategy；被索引=Datasource；事件驱动=Trigger；模型槽位=Model。
- 工具是"被调用的能力"；不换推理方式就建 Tool，编排逻辑不进 Tool。
- Datasource 与 Trigger 可指向同一系统，差别是索引消费 vs 事件消费。

## r1359A-3 · 捆绑规则不对称（同上「Common Questions」，2026-12-15 r1359A 实拉）

- Model 插件不得捆绑 Tool/Endpoint；Tool 插件可同时暴露 Endpoint（如聊天机器人发消息+收回调）。
- 多暴露一类即多一组凭据与入口；拆包依据是最小权限而非整齐。
- 判重说明：`Incomplete`/`必填` 在本 KB 与 SKILL 零命中；`agent strategy` 概念词全库仅泛化命中，无同义专节。
## r1359B-1 · Pipedream 事件源是独立生产者（sources.md，2026-12-15 r1359B 实拉）

- 事件源独立于流程运行，一个 source 可触发多个流程；模型价值=生产与处理解耦。
- 事件可经 SSE / REST API 被平台外消费；一个流程可挂多个触发器，事件形状随 source 变。

## r1359B-2 · n8n Wait 是"挂起+卸载"（Wait 节点文档，2026-12-15 r1359B 实拉）

- 暂停时执行数据落库、让出进程；恢复条件满足后重载并从断点续跑。
- 四种恢复：固定时长 / 指定时刻 / HTTP 调用 / 表单提交；长等待不该用 sleep 或轮询。

## r1359B-3 · 恢复 URL 逐次执行唯一（同上 On Webhook Call，2026-12-15 r1359B 实拉）

- `$execution.resumeUrl` 运行时生成、每次唯一；多 Wait 靠 Webhook Suffix 区分，Suffix 需手工拼接。
- 部分执行会改变 resumeWebhookUrl，下发 URL 的节点须与 Wait 同一次执行。
- 入口需认证（Basic/Header/JWT/None）+ IP 白名单 + Ignore Bots + Limit Wait Time。
- 判重说明：本 SKILL 与 KB 内 `Wait node`/`resumeUrl`/`Webhook Suffix` 均零命中；`事件源` 仅 r1354A 提"队列只服务事件源触发"，不涉共享生产者模型。
## r1359C-1 · n8n 执行数据保留与剪枝（execution-data，2026-12-15 r1359C 实拉）

- 四轴可切：ON_ERROR=all / ON_SUCCESS=none / ON_PROGRESS=false / MANUAL=false；默认全存是成本。
- 剪枝=age（336h）或 count（10,000）任一触发，超量从最旧删；new/running/waiting 不剪，带标注永不剪。
- 两段式删除 + 1h 硬删缓冲，缓冲期内可取回。

## r1359C-2 · HITL 审批三设计位（human-in-the-loop-tools，2026-12-15 r1359C 实拉）

- 粒度：全部工具或仅高风险单工具；通道可与交互通道分离，路由到具体责任人。
- 批准按 AI 给的参数执行、人不改写；拒绝要回传模型，否则它当成功继续。
- 默认档应为"审"，随信心提升逐步收窄（官方明确建议）。

## r1359C-3 · Wait 表单模式（Wait 节点 On Form Submitted，2026-12-15 r1359C 实拉）

- 字段类型六选 + Required Field；Respond When 三选；回显可提示语或跳转 URL。
- 表单节点同样受 Webhook Suffix 规则约束（需手拼）。
- 判重说明：本 SKILL 内 `form submitted` 仅 B-2 一句"恢复条件四种"列举，无字段/必填/响应时机细节；`EXECUTIONS_DATA` 全库零命中；审批粒度与通道分离在 wb-tool-governance 无同义节（该处管拒绝单调与 allowed-once）。

## r1383A-1 Make 错误处理器五种事务立场（error-handlers 五页，2026-12-16 r1383A）
- Skip=丢该 bundle 后续继续；Resume=替代值替换后继续；Retry=抽走失败 bundle 并存错误/映射/剩余流程；Commit=停止并提交；Rollback=停止并回滚。
- 选型两问：错数据要不要留、要不要继续。Resume 的替代值要可辨认（官方示例 unknown@company.com）。
- 判重说明：`Skip error`/`Resume error` 全库零命中；与 wb-execute-discipline 的 Make bundle 模型（r1193 段）无重叠。

## r1383A-2 Rollback 的硬边界（rollback-error-handler，8,928 B）
- 只回滚带 ACID 标签模块；Gmail/Dropbox 等外部副作用不可撤 → 外部写必须放在事务成功之后。
- 定时场景中 rollback 不计连续错误上限并重置计数，场景不停用 → "没停用"≠"没出错"，要另设告警。

## r1383A-3 操作按 bundle 计（operations，5,853 B）
- 一次操作=一个模块处理/检查一次数据；5 邮件=5 次、3 文件=3 次、轮询一次检查=1 次（空轮询也算，与 n8n 相反）。
- iterator 会把操作数按数组项放大：先算 项数×下游模块数。

## r1383B-1 Dify 500 步是整次运行的节点执行预算（environments.md，209,427 B，2026-12-16 r1383B）
- 计数单位=节点执行次数（循环每圈、下游每节点各计一次）；Tool 节点调起的 workflow-tool 内部节点同计入同一次 500。
- 超限整条 workflow 被终止；与发布期树深 MAX_TREE_DEPTH=50（已在 wb-release-maintain KB）是两道不同的门。判重说明：`MAX_EXECUTION_STEPS` 零命中。

## r1383B-2 Code/Template 401 = 两把沙箱密钥不同值
- SANDBOX_API_KEY 与 CODE_EXECUTION_API_KEY 必须同值，否则 Code/Template 节点 HTTP 401；改端口须同步 CODE_EXECUTION_ENDPOINT（默认 8194）。
- 超时三独立：connect 10s / read 60s / write 10s，读 60s 即代码实际时长天花板；连接池 100/20/5s。
- 判重说明：SANDBOX_API_KEY 既有两处只在安全视角（默认凭据/端口暴露，skills-security-check KB），无"双 key 必须同值"的排障判据。

## r1383B-3 多模态传参 base64 vs url
- base64：兼容、离线、载荷大；url：签名链接更小更快，但模型须能访问 FILES_URL。
- 自托管切 url 最易"半通"（能发链接、模型取不到）→ 表现为看不到图而非报错。判重说明：MULTIMODAL_SEND_FORMAT / FILES_URL 零命中。

## r1383C-1 上传多闸取交集（environments.md 第 604 行，2026-12-16 r1383C 重拉）
- FILE_TRANSFER_MAX_BYTES=32MiB 一值三用：单文件 / 文件夹解包总量 / 单请求总量；通过条件为"与该操作自身限额同时满足"，超限 413 upload_too_large。
- 抬到 ~100MiB 以上须同时抬 NGINX_CLIENT_MAX_BODY_SIZE（默认 100M），否则 Nginx 先 413；每 API 进程内存 ≈ FILE_TRANSFER_MAX_ACTIVE×3×该值（默认约 192MiB）。判重说明：FILE_TRANSFER_MAX_BYTES 零命中。

## r1383C-2 限额按入口+类型分账
- UPLOAD_FILE_SIZE_LIMIT=15MB 只管文档，图/视频/音频各有限额；UPLOAD_FILE_BATCH_LIMIT=5；runs/node 测试/上传/人工表单均按文件类型套限额。判重说明：UPLOAD_FILE_BATCH_LIMIT 零命中。

## r1383C-3 三种"看着失败"信号
- 硬拒绝：413 upload_too_large / file_too_large / too_many_files（外部 Agent 5 个且再被批限收紧）。
- 静默降级：回传文件 >50MiB（DIFY_AGENT_STUB_UPLOAD_FILE_SIZE_LIMIT）→ 换成 `Tool media unavailable` 注释，不报错。
- 前端停摆：TEXT_GENERATION_TIMEOUT_MS=60000 仅暂停 UI 渲染，任务可能仍在跑。

## r1391C-1 · 迭代是默认行为，不是要"加循环"：节点逐 item 跑，显式循环只补两类缺口

- **来源**：n8n《Loop》（docs.n8n.io/build/flow-logic/loop.md，6,893 B，2026-12-17 r1391C 实拉；逐串命中 `Nodes usually run once for each item` / `This is how you can process multiple items without having to explicitly connect nodes in a loop` / `toggling the Execute Once parameter … you want to only process the first one` / `n8n typically handles the iteration for all incoming items` / `Loop Over Items node stops executing after all the incoming items get divided into batches … so it's not necessary to add an IF node to stop the loop` / `HTTP Request … you must handle pagination yourself` / `Code node in Run Once for All Items mode` / `Redis: Info operation executes only once`）。
- **★默认逐条**：每个节点对每个 item 各执行一次，多条目天然被遍历，无需连线回环。
- **★只有两类缺口要显式循环**：① 需要"循环到条件满足"（回连到前节点 + IF 判停）；② 遇到"单次语义"节点——Code 的 Run Once for All Items、Execute Workflow 的 Run Once、HTTP Request 的分页（须自建循环逐页取）、数据库 insert/update/delete 一次、Redis Info 一次、RSS 按 URL 一次。
- **判据**：出现"只处理了第一条/后面几条没动"，先查两处——该节点是否开了 `Execute Once`（只处理首条），以及它是否属于单次语义节点（其余条目根本没进）。
- **提升层**：工具（节点语义）+ 工作流（批处理设计）。

## r1391C-2 · 批处理三件套：Batch Size=1 逐条、分完批次自带终止、批量夹 Wait 降速；"循环到条件满足"才要 IF 判停

- **来源**：同上（逐串命中 `set Batch Size to 1` / `You can batch the data in groups and process these batches` / `useful for avoiding API rate limits` / `Combine batching with a Wait node between batches to slow down processing further` / `stops executing after all the incoming items get divided into batches … not necessary to add an IF node`）。
- **★三要素**：① 要逐条处理就把 Batch Size 设 1；② 要分组处理就设 N，用于避开下游限流或分批返回；③ 批量之间夹 `Wait` 进一步降速。
- **★终止语义**：Loop Over Items 在把所有条目切成批次并送出后自行结束，**不需要额外 IF 判停**；只有"循环到条件满足"这种才需回连 + IF。
- **判据**：批处理里加 IF 判停却仍正常结束时，多了一个永不触发的节点——它掩盖了"其实靠自带终止"的事实，日后改动 Batch Size 会误判。
- **提升层**：工作流（批处理与限速）。

## r1391C-3 · pin 住数据是开发期手段：生产不生效、只支持单主输出节点、含二进制不能 pin

- **来源**：n8n《Pin and mock data》（build/work-with-data/pin-and-mock-data.md，9,779 B，同轮实拉；逐串命中 `Data pinning isn't available for production workflow executions` / `You can only pin data for nodes that have a single main output ("error" outputs don't count for this purpose)` / `You can't pin data if the output data includes binary data` / `you can edit pinned data` / `Data editing isn't available for production workflow executions`）。
- **★三条硬限制**：生产执行里 pin 不生效（别把"我本地跑通了"当成生产行为）；只能给"单一主输出"的节点 pin（error 输出不算主输出）；输出含二进制不能 pin。
- **★编辑 pin 数据可直接造边界 case**，也可把历史执行里取到的 JSON 复制进来当样本——测试数据与真实数据同形但可控。
- **判据**：pinned 样本让每次测试的输入完全一致，但**也意味着测不到上游真实波动**；上线前必须 unpin 跑一遍真实数据。
- **提升层**：工作流（可复现测试）+ 工具（构建期取样）。

## r1392A-1 · Code 节点不跑表达式引擎：`Custom n8n functionality` 标记的方法在代码里会静默给错值

- **来源**：n8n《Use built-in shortcuts》（build/code-in-n8n/use-built-in-shortcuts.md，3,734 B，2026-12-17 r1392A 实拉；逐串命中 `The Code node runs plain JavaScript against native Luxon, not n8n's expression engine` / `any entry marked Source: Custom n8n functionality … may not exist, or may behave differently` / `use toFormat() instead of the n8n-only DateTime.format()` / `n8n's expression version accepts (amount, unit), while native Luxon's version only accepts a single Duration-like object` / `Using the expression-style signature in the Code node won't error, but won't produce the expected result either` / `All data transformation functions … are only available in the expressions editor, not the Code node`）。
- **★两套环境**：表达式编辑器跑 n8n 自己的引擎；Code 节点跑原生 JS + 原生 Luxon，**同一方法名两边不等价**。
- **★三类落差**：① 标记 `Custom n8n functionality` 的方法在 Code 里可能不存在（`DateTime.format()` → 换 `toFormat()`）；② 同名不同签名（`DateTime.plus()/minus()` 表达式收 `(amount, unit)`，Luxon 只收 `{days:7}` 这类 Duration 对象）；③ 顶层转换 helper（`$if()`、`$jmespath()` 等）只在表达式编辑器可用。
- **判据**：Code 里报 `... is not a function` 或**不报错但结果不对**，先查该方法是否被标 Custom；后者更危险——签名不合不抛错，只算错。
- **提升层**：工具（节点 API）+ 工作流（表达式/代码分界）。

## r1392A-2 · Code 节点能力边界：默认整批跑一次、碰不到文件与网络、Cloud 只给 crypto/moment

- **来源**：n8n《Using the Code node》（build/code-in-n8n/using-the-code-node.md，10,524 B，同轮实拉；逐串命中 `Run Once for All Items: this is the default` / `You can't access the file system or make HTTP requests` / `n8n Cloud, you can't import external npm modules … crypto … moment` / `Pyodide is removed from n8n 2.0` / `It doesn't include a Python executable` / `The Code node takes longer to process Python than JavaScript` / `Supports … Promises`）。
- **★模式默认是"整批一次"**：`Run Once for All Items` 为默认，要逐条才算 `Run Once for Each Item`——与"节点逐 item 迭代"是两件事，别混。
- **★能力三缺**：不能读文件系统、不能发 HTTP（改用 Read/Write File 与 HTTP Request 节点）；Cloud 版只能 import `crypto` 与 `moment`，引外部 npm 只有自托管可配。
- **★Python 不可依赖**：Pyodide（WebAssembly 版，非真 Python 解释器，包仅限 Pyodide 自带）已在 2.0 移除；即便可用也比 JS 慢（多一层编译）。判据：脚本里 `require('axios')`、`import requests`、`fs.readFile` 一律不可能通。
- **提升层**：工具（节点约束）+ 工作流（该用节点还是该写代码）。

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

## r1393A-3 · 扇出后的汇总形状决定能不能拿它做判定：成功批也在 signals 里，超时批没有 id

- **来源**：同上 Activepieces 页（逐串命中 `"signals" | one entry per batch, in order` / `Unlike the old exceptions list, signals covers every batch, not only the ones that failed` / `present and true instead of signals when the step waited on more than 100 batches` / `The only trace is timedOut: true and a stillRunning count — the summary carries no ids for those batches` / `quote it when asking an administrator to look a run up`（`barrierId`）/ `A batch's logs can expire before its parent's` / `a batch's run is not listed anywhere on its own` / `Failure emails are deduplicated per flow version for a day` / `whichever fails first claims the alert and the other is silent for 24 hours` / `The parent's step count under-reports` / `A batch body cannot hold another Process in Batches, but it can call a flow that does`）。
- **★signals 全覆盖但会饱和**：每批一条（`SUCCEEDED/FAILED/CANCELED/NOT_DISPATCHED/PENDING` + `runId` + `result`），**>100 批只剩 `signalsTruncated: true`**——拿它做"全成功了吗"的判定在宽扇出上直接失效，得改用 `succeeded/failed/total` 计数。
- **★超时是"假成功"**：`Continue on Failure` + 等待超时 → 运行标成功、但仍有批在写；唯一痕迹是 `timedOut: true` + `stillRunning` 计数，**没有批 id**，只能凭 `barrierId` 让管理员查。
- **★可见性三缺口**：批不出现在主运行列表（只能从父进）；批日志按各自"最后写入"计时，快照上批可能先过期（审批挂起时差到几天）；失败告警按 flow 版本**按天去重**，批与父共用版本 → 24 小时内只响第一条，还可能点名的是某个批而不是父。
- **★嵌套只挡一步、挡不住深度**：批体里不能再放 Process in Batches，但可以调用一个内部含该步的 flow，深度无上限、10000 硬顶只按单步算 → 重试外层会把重跑量按深度×宽度放大。
- **提升层**：工作流（扇出可观测性）+ 工具（运行查询路径）。

## r1393B-1 · `.item` 三种失败形态：断链、一对多、跨分支；第三种只给 null 不报错

- **来源**：n8n《Item linking errors》（build/work-with-data/reference-data/link-data-items/item-linking-errors.md，6,416 B，2026-12-17 r1393B 实拉；逐串命中 `The thread is broken` / `The thread points to more than one item in the previous node` / `The node you reference is on a different branch from the current item` / `Info for expression missing from previous node` / `Code nodes: make sure you return which input items the node used to produce each output item` / `Sometimes n8n uses multiple items to create a single item … Summarize, Aggregate, and Merge` / `The expression resolves to null and the node still succeeds, so the execution doesn't stop`）。
- **★配对线程**：`.item` 靠一条"这个条目由上游哪几个条目生成"的线回溯；线断、线指向多条、或引用的节点不在当前条目的分支上，都会失败。
- **★三形态**：① `Info for expression missing from previous node`——前节点没返回配对信息（Code 节点要自己返回用了哪些输入项，社区节点得作者改）；② `Multiple matching items`——Summarize/Aggregate/Merge 把多条输入合成一条，`.item` 分不清用哪条；③ `is on another branch`——Merge Append 里来自 Input1 的条目去引用 Input2 的节点，**解析成 `null`、节点照样成功、整条执行不停**。
- **判据**：第三种最阴——表达式预览能看到错、运行却不报错；批量写外部系统时它就是"某些行字段空着"。绕法是改用 `.first()/.last()/.all()[index]`（按位置取，不需配对），或引用一个只有一条匹配的节点。
- **提升层**：工具（表达式取值语义）+ 工作流（跨节点传值的静默缺口）。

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

## r1395A-1 · 运行失败有三种"账"：内存、日志、超时各自一本，别用一个阈值去调

- **来源**：activepieces.com/docs/flows/managing-memory（16,654 B，2026-12-17 r1395A 实拉；逐串命中 `Memory Limit Exceeded` / `Log Size Exceeded` / `Run failed due to exceeding the memory limit of 1024 MB` / `Run history size | 25 MB` / `File size per step | 10 MB` / `Run time | 10 minutes` / `Webhook size | 5 MB` / `Storage value | 512 KB` / `about 128 MB` / `AP_MAX_FLOW_RUN_LOG_SIZE_MB`）
- **★内存装的是"全程还在用的一切"**：触发数据、**每一步的输出（一直留到流程结束）**、**循环每一轮的结果（不只最后一轮）**、下载或生成的文件、Code 步的数据。→ 循环 100 轮就是 100 份输出同时在内存里，轮数是内存的乘数。
- **★三种失败对应三个阈值、三种修法**：`Memory Limit Exceeded`（工作空间不够）、`Log Size Exceeded`（产出多于运行历史能存，Cloud 25 MB／自建默认 50 MB）、`Timeout`（Cloud 10 分钟）。日志超限与内存超限诱因高度重合，但一个是"存不下"、一个是"跑不下"，改法也不同。
- **★Cloud 限值表（不可改）**：内存 1 GB/次、单步文件 10 MB、运行历史 25 MB、运行 10 分钟、webhook 5 MB、Storage 单值 512 KB；**Code 步另有约 128 MB 的独立上限**，会先于主流程崩。
- **★大列表不进 Storage，进 Tables**：Storage 只放跨运行的小值（游标、计数器、上次处理到的 id）。
- **判据**：先在运行历史读**状态名**定位是哪本账，再按账调法（限流取数／分页／拆子流程／传文件不传内容／精简 Code 返回），不要一律"加内存"。
- **提升层**：工具（平台失败面分类与定位）＋工作流（拆分与分页设计）。
- 判重：`wb-flow-automation` r1394B-1 是 Pipedream 的 body/QPS/内存档位价目；本条是 Activepieces「三种失败状态各一本账 + 日志随循环轮数线性增长」的分类与定位法，轴在失败归因，不重叠。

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

## r1398A-2 · Code 节点 Python：native 解释器只剩两个内置、能否 import 看镜像

- **来源**：n8n《Using the Code node》（615,394 B 页面，2026-12-17 r1398A 实拉）。逐串：`Native Python support using task runners is available from n8n 1.111.0` / `stable as of n8n 2` / `Native Python supports only _items in all-items mode and _item in per-item mode. It doesn't support other n8n built-in methods and variables` / `native Python only accepts bracket access notation ... item["json"]["my_new_field"]` / `if the n8nio/runners image includes them and explicitly allowlists them` / `Native Python denies insecure built-ins by default` / `On n8n cloud, the Python option ... doesn't allow users to import any Python libraries`。
- **★语义被砍**：只有 `_items`/`_item`，其余内置方法/变量没有；点号取值会挂。→ Pyodide 脚本不能直搬。
- **★import 面由镜像与 allowlist 决定**，不是代码里写不写；报 ModuleNotFound 要改 runner 镜像。
- **分工**：与 r1392A-2（模式默认整批、无文件/HTTP、Cloud 只给 crypto/moment）同一节点、不同实现层，重叠约 40%，增量在"native Python 的能力面与依赖治理"。
- **提升层**：工具（节点约束）／工作流（该用节点还是写代码）。

## r1398C-1 / r1398C-3 · 内存预算与表达式空值三态（Activepieces）

- 内存里同时压五样：触发数据、每步输出（跑完才释放）、循环每轮输出、文件、Code 数据。
- 三种状态要分清：Memory Limit Exceeded（1 GB）／Log Size Exceeded（云 25 MB、自托管默认 50 MB）／Timeout（10 分钟）；Code 步骤另有 ~128 MB。
- Cloud 硬限：单步文件 10 MB、webhook 5 MB、Storage 单值 512 KB。
- 修法顺序：先限取数（后面选字段无效）→ 分批（Group Size 记位点）→ 重循环拆子流（Callable Flow 需已发布且开启，子流计入项目并发）→ CSV 流式（Rows per batch 默认 100）→ 传文件不转文本 → 大结构进 Tables → 整段拆流。
- 表达式：参数用分号分隔；空串必须写 `""`（否则报 missing value，回退走不到）；单个空格写 `" "`；`if_empty` 对空串、`if_null` 对 null。

## r1407A-1 · 外部调度器包裹：CLI 自己会收信号，仍要包一层硬杀升级

- 全文：`references/r1407A-1_外部调度包裹.md`（2026-12-17 r1407A 实拉，来源 docs.openclaw.ai 自动化文档）。
- **包裹层必须有第二段终止**：`timeout -k 60 600`（`-k` 是排水兜底）、systemd `TimeoutStopSec`；复用 `--run-id` 在原运行活跃时返回 in-flight 而不启动第二个运行；调度层 deadline（60 分钟看门狗 / command 10 分钟 / script 5 分钟）与模型层 `timeoutSeconds`（48 小时）是两层，切 fallback 不重置前者。

## r1412C-3 · 挂起、恢复与重跑的四条纪律：审批与撤销两把钥匙、挂起点在步骤末尾、超时即终态、跨次状态只走 context（来源：Pipedream《Pause, Resume, and Rerun a Workflow》`pipedream.com/docs/workflows/building-workflows/code/nodejs/rerun.md` 9,906B，2026-12-18 r1412C 本轮 `.md` 实拉）
- **原文逐串**：`calling $.flow.suspend returns a cancel_url and resume_url that lets you cancel or resume paused executions` / `Since Pipedream pauses your workflow at the end of the step, you can pass these URLs to any external service before the workflow pauses` / `By default, $.flow.suspend will automatically cancel the workflow after 24 hours` / `$.flow.rerun(delay, context, maxRetries)`，`maxRetries` 默认 10 且 `When you exceed maxRetries, the workflow proceeds to the next step` / `$.context.run.runs starts at 1 and increments when the step is rerun`。
- **① 审批与撤销是两把钥匙**：`resume_url` 继续、`cancel_url` 取消，两个独立链接。→ 判据：**一个链接不能既表示"同意"又表示"取消"**；批复入口做成一键，就没有真正的否决。
- **② 挂起点在步骤末尾，凭据必须先发出去**：暂停发生在当前步骤结束时，所以两个链接要在挂起**之前**交给外部服务（邮件/回调）。→ 判据：**先发钥匙再锁门**，顺序反了就是永久挂起。
- **③ 没等到人就到点作废**：`suspend` 默认 24 小时自动取消，超时是**终态**而不是继续等。→ 判据：任何"等人批"的环节都要写死超时后的去向（作废/升级/转人工），不能靠"他会来"。
- **④ 重跑有上限，到上限默认继续往下走**：`maxRetries` 默认 10，超过后**不是失败而是进入下一步**；要当失败处理必须自己 `throw`。跨次传递的数据只能放 `context`（`$.context.run.context`），进程内变量不带过；`$.context.run.runs` 从 1 起递增，可用来判断第几次。
- **与既有条目的边界**：仓库已有"上限到达不是成功"的判据（`wb-execute-discipline`）；本条补的是**平台默认行为的机制**（到上限即继续、计数从 1 起、跨次状态只走 context）与**审批双链接**，重叠约 35%，独有增量 >60%。
- **提升层**：工作流（人审挂起与重试跃迁）/ 工具（suspend/rerun 参数语义）。触发词：resume_url、cancel_url、步骤末尾挂起、24 小时自动取消、maxRetries 到达即继续、context 跨次传递、runs 计数。

## r1413B-2 · 路由未命中时"宁可不派发"，死信=尝试次数 AND 最小存活期双阈值（来源：https://docs.openclaw.ai/concepts/multi-agent.md，33,638B，2026-12-18 r1413B 实拉；逐串命中 `a message that matches no binding is not given to an arbitrary first-listed agent` / `is left undispatched` / `dead-lettered once it reaches both the attempt limit and the minimum age (24 hours by default)`；全库 `最小年龄` 0 / `无主消息` 2 但无此双阈值）
- **★无主消息不猜**：多 agent 环境下，匹配不到任何绑定的消息**不能丢给"列表第一个"**；只有在配置了 systemAgent / 保留 owner / 调用方指定 owner 时才有人接，否则消息**保持未派发**（可重试通道先排队，等绑定补上 owner 再投）。
- **★死信是"双阈值"不是"次数到了就扔"**：必须**同时**达到尝试上限与最小存活期（默认 24h）才进死信——只满足其一会继续排队，避免"5 分钟重试 3 次就判死"把可恢复消息误杀。
- **★启动期也是判定点**：无法解析 owner 的账户可能在启动时直接被拒，因此"补绑定"只能救还在队列里且账户仍在运行的消息——修配置要趁早。
- **判据**：设计任何"兜底接收者"前先问——这个兜底会不会把本该人工/后续处理的消息吞掉；设计死信前先问——只看次数会不会把慢但可恢复的消息判死。
- **提升层**：工作流（消息分发与失败处置的默认安全姿态：宁可挂起，不可错投）。
## r1414C-1 · 群聊上下文只注入"未触发运行的 pending 消息"，并用两块标签分开"闲聊背景"与"当前要回的那句"（来源：https://docs.openclaw.ai/channels/group-messages.md，7,925B，2026-12-18 r1414C 实拉；逐串命中 `pending-only group messages (default 50) that did not trigger a run are prefixed under [Chat messages since your last reply - for context], with the triggering line under [Current message - respond to this]` / `After an agent run, the messages it received are not included again` / `A built-in reply such as /help, or a mention rejected because the queue is full, leaves those messages for the next admitted mention`；全库 `自上次回复` 0）
- **★两条注入规则**：① 只注入**没有触发过运行**的 pending 消息（默认窗口 50 条）；② 用它作背景时归到"自上次回复以来的消息（仅作上下文）"块，把真正触发本次运行的那句单独放"当前消息（回这条）"块。
- **★消费语义**：一次运行读过的消息**不再重复注入**；但"没真跑起来"的触发（内置命令如 /help、因队列满被拒的提及）**不消费**，留到下一次被唤醒。
- **★判据**：群聊里答错人，多半是这两块混在一起；上下文预算被闲聊吃光，多半是把已消费消息又塞了一遍。
- **提升层**：工作流（群聊上下文装配）／工具（pending 窗口与标签化）。

## r1423B-3 · 对话型 Agent 的共享要按"能不能看配置"分档，别套用工作流的三档共享（来源：docs.n8n.io `build/build-and-manage-agents`，24,418 B，2026-12-18 r1423B 实拉全文；逐串命中 `Give someone the Chat user role for run-only access` / `Export and import carry the agent` / `Schedules run only against the published version`）
- **★三档权限来自项目角色，不来自工作流共享**：**Viewer＝能看、能对话、不能改**；**Chat user＝只能对话，看不到配置（run-only）**；**Editor＝可改**。判据：**"给人用"和"给人改"是两个权限**——把 agent 当 workflow 那样共享，会顺带把配置和指令交出去。
- **★agent 不能单独做只读/仅运行共享，也没有对外 chat URL**：Hosted Chat URL 属于 **workflow 的 Chat Trigger**，不属于独立 agent；要对外就只能走渠道或项目内访问。
- **★导出/导入带配置不带凭据**：迁移 agent 时**凭证秘密不跟着走**，落地侧必须重新配；把"导入成功"当"能跑"会在第一次调工具时炸。
- **★计量口径是"一轮＝一次执行"**：一个 turn（发一条、回一条）算一次执行，**与 workflow 共享同一配额**；**schedule 只跑已发布版本**（草稿不会自己上线）；Queue 模式下 agent 尚不支持，渠道连接可能失败——排产前先确认运行模式。
- **判重**：`Chat user` / `chat with it but can` 全库 **0 命中**；与既有"published 冻结、草稿不发布不生效"部分重叠，增量在于**权限分档与对外暴露面**。**提升层**：工具（角色三档与计量）/ 工作流（发布与排产前提）/ 可复用 Skill（"分享对话权 ≠ 分享配置权"）。触发词：Viewer / Chat user / run-only、project role、Hosted Chat URL 属于 Chat Trigger、export not credentials、one turn one execution、schedules published only、queue mode unsupported。
## r1425A-2 · job scratch 是私有上下文不是备忘录：整体替换会吃掉手写清单，私有存储也不等于不进提示词

- **★scratch 会被塞进该 job 的有界运行上下文**：它是挂在 automation job 上的私有上下文，存在共享状态库里。"私有"保护的是**别的 job 看不到**，不是你写进去的东西不进模型提示词。→ **禁止在 scratch 放密钥**。
- **★`scratch_set` 是整体替换，会一次性冲掉你手写的检查清单**：**常驻指令必须写进 job 的 prompt（`--message`）**，scratch 只放"上次跑完的临时状态"。→ 判据：会被反复覆写的位置只放易失状态；不许被覆写的内容放 prompt。
- **★写入有修订保护**：可带 `--expected-revision <n>` 钉住已知修订，避免并发覆盖；运行中的 agent 只能读写**自己 job** 的 scratch，拿不到别的 job。**scratch 不是调度器**——周期工作要另建 job，写进 tasks 块的计划运行时不会被解析成调度。
- **静默契约**：无可见更新返 `NO_REPLY`；用自作用域的 `record_result` 记结果而不发消息；`no_change` 抑制自动投递，但**执行错误仍算失败**，不能借静默掩盖。
- **判重**：`scratch_set` 全库 0 命中；"整表替换"已有条目分别针对待办状态卡与 wiki metadata，本条是 job scratch 的"私有≠不进提示词 + 常驻指令外置"。**提升层**：工作流（定时任务模板）/ 可复用 Skill（scratch 使用规约）。
- 触发词：scratch 放密钥、scratch_set 整体替换、常驻指令放 --message、expected-revision、scratch 不是调度器、NO_REPLY、record_result。


## r1429C-1 · 审批门要写"三个闸口"：谁被挡 / 谁绕过 / 谁能批——绕过者若也能批，门等于不存在（来源：`activepieces.com/docs/flows/flow-approvals`，2026-12-18 本轮实拉剥标签 52,791B；逐串命中 `Approval is required only when the project is marked Sensitive and a user without the project Admin role publishes`、`Admins publish directly and approve requests — the gate is skipped for them`、`A publish made with an API key skips the gate, and an API key can also approve or reject a request`、`The role editor can't give this right to a custom role`）

- **★任何审批门都必须在文档里同时声明三件事**：① **谁被挡**（此处：敏感项目里没有 Admin 角色的发布者）；② **谁绕过**（项目 Admin 直接发布、API key 发布）；③ **谁能批**（Admin、**以及 API key 也能批准/驳回**）。三者缺一项，读者就会把门当成"全覆盖"，而它其实是"部分覆盖"。
- **★最狠的一条：API key 既能跳过审批发布，又能审批别人的请求** → **机器凭据可以自审自批，门对自动化等于不存在**。判据：**同一个凭据不能既在"被审"通道上又握有"审批"权**；设计门的时候把凭据按"发布方/审批方"二选一，别默认它两头都行。
- **★角色编辑器改不了的才是硬门**：文档明说"自定义角色无法被授予这条权限"——**真正的治理边界在角色系统的上限里，不在勾选框里**；做权限设计时要先问"这个边界是不是可被自定义角色扩写"。
- **★开关的作用域决定门的价值**：敏感模式是**逐项目**开关、默认关；门只对被打上标记的项目生效 ⇒ 门的效果取决于"谁有权打这个标记"（此处是 Write Project 权限，默认 Admin）。
- **判据（可复用）**：写任何审批/发布门，先画三条线（挡/绕/批），再检查三线是否有交集；有交集就写明"这是已知缺口"，不要假装没有。
- **判重**：`自审自批` 全库 0 命中；`API key` 285 命中但均非"同一凭据既绕过又审批"语义；本技能既有条目只讲 Version History 的"回滚覆盖草稿"，未涉审批门闸口。重叠约 20%。
- **提升层**：工作流（发布治理）/ 可复用 Skill（审批门写法）。触发词：审批门、敏感项目、绕过审批、API key 自批、角色上限、逐项目开关。

## r1429C-2 · 待审期的四个交互要素：线上不冻结 / 新请求替换旧请求 / 双向撤回 / 驳回转草稿（来源：同上页；逐串命中 `The previously published version keeps running while the request is being reviewed`、`A new request for the same flow replaces the pending one`、`Editors can click Withdraw request`、`Use as Draft on the rejected version`、`badge showing the count (capped at "10+")`）

- **★待审不等于停跑**：提交审批后**线上仍跑上一次已发布的版本**——审批阻塞的是"变更上线"，不是"服务可用"。判据：任何"发布前审批"设计都要明确"审批期间旧版是否继续服务"，默认应是继续。
- **★新请求替换旧请求，不排队**：同一对象重复提交只保留最新一条待审请求。判据：**审批队列按对象去重**；允许堆积会让审批人面对同一对象的 N 个版本，只能瞎选。
- **★双向撤回**：提交者本人和其他编辑者都能撤回；撤回后改动回到草稿可继续编辑。判据：审批链要允许"发起方反悔"，否则一次误提交就只能等驳回。
- **★驳回不能毁掉工作**：驳回时带可选理由，且**被驳回的版本能一键转回草稿继续改**（`Use as Draft`），不逼人从零重做。判据：驳回动作的产物必须是"可继续的草稿 + 一句理由"，不是"作废"。
- **★待办计数要封顶显示**：徽章最多显示 `10+`——**精确数字在超过阈值后没有决策价值，反而拖慢界面**。
- **判重**：`待审` 70 命中、`撤回` 183 命中、`驳回` 39 命中，但均为零散语义（多在他域），"四要素成套 + 线上不冻结 + 按对象去重"组合 0 命中；与本技能既有"回滚覆盖草稿"条互补（那条讲已发布版本的替换，本条讲未发布变更的审批期行为）。重叠约 25%。
- **提升层**：工作流（审批交互设计）/ 可复用 Skill。触发词：Flow Approvals、待审期、旧版继续跑、替换待审请求、Withdraw、驳回转草稿、10+ 徽章。

## r1503B-2 · 无人值守任务要先把"输出契约"写死：最终回复即交付物、静默用精确 NO_REPLY、只错一个工具仍算失败（来源：OpenClaw《Cron payloads》`https://docs.openclaw.ai/automation/cron-jobs/payloads`（24,925 字符）与《Silent housekeeping》`https://docs.openclaw.ai/reference/session-management-compaction/housekeeping`（5,665 字符），2026-12-21 r1503-B 实拉；逐串命中 `Isolated automation and hook turns are unattended: the final reply must be the deliverable, not a plan or a question` / `An intentionally quiet check returns` / `The assistant returns an entire final that trims to uppercase` / `Lowercase, punctuation, quotes, JSON, and trailing tokens remain visible` / `removes only that control line and preserves the remainder as visible text` / `Use this for intentional silence, not missing output` / `A run that only failed a tool call and then ended silently is still a failure` / `Use a condition trigger only when a separate read-only check can skip the run` / `max 16 KB, saved only after a successful run with confirmed required delivery`；全库 `NO_REPLY` 0）

- **★先选 payload 形态再写提示**：模型回合（贵、能判断）/ 命令（不起模型，只跑 shell）/ headless 脚本（用属主 agent 的工具、不走对话）。→ 判据：**能用命令解决的定时任务不要用模型回合**，模型回合只在"要看情况判断"时才值。
- **★无人值守回合的最终回复就是交付物**：不能是计划、不能是反问、不能"我准备去查"。→ 判据：任何需要人回一句才继续的自动化，本质上是坏掉的自动化。
- **★静默必须显式且精确**：整条回复 trim 后正好是大写 `NO_REPLY` 才算静默；小写、带标点、带引号、JSON、后面多一个词都会照常发出；以单独一行 `NO_REPLY` 开头只剥掉这一行、余下正文照发。→ 判据：**想静默就只输出这四个大写字母**，别写"本次无需汇报"。
- **★控制行在生产端缓冲**：判断在产出侧做一次，投递与客户端读结果而不是再解析文本，否则控制行会漏进草稿与流式打字。→ 判据：静默是协议字段，不是字符串匹配游戏。
- **★静默不等于没输出**：静默用于"有意不打扰"，不能掩盖失败；"只失败了一个工具然后静默结束"仍记失败。条件触发器只在**另有一个只读检查能判定要不要跑**时才用，别拿它替代失败处理。
- **★状态与工具面都要收窄**：任务状态上限 16 KB、只在"成功且必需投递已确认"后保存；`--tools ""` 会连条件检查用的工具一起禁掉；只读属主会话创建的任务永远只读。**提升层**：工具（payload 选择与静默协议）/ 工作流（无人值守验收清单）。触发词：NO_REPLY、静默成功、无人值守、payload 形态、condition trigger、16KB state。

## r1504B-3 · 进度只发一条原地更新的状态行：延迟起步、中间失败不入稿、工具日志要显式开（来源：docs.openclaw.ai `/concepts/progress-drafts`（20,244 字符，2026-12-21 r1504B 实拉）；逐串命中 `turn one channel message into a live status line while an agent works, instead of a stack of temporary "still working" replies` / `Intermediate tool failures and nonzero command exits stay out of the draft` / `a start delay of 1.5 seconds` / `A straightforward text reply can finish without a progress draft` / `Either finalizes the draft or sends a separate answer and cleans up or stops updating the draft`）

- **★形态先定**：一条状态行随工作推进被原地改写（读文件→跑测试→等批准），最后用终稿替换；不是每步发一条"还在处理"，把对话刷成状态堆。
- **★延迟起步**：默认 1.5 秒后才建草稿；短任务在延迟内结束就**根本不产生草稿**——没有草稿也是正确结果。
- **★中间失败默认不入稿**：工具报错与非零退出不进默认草稿（原文 `stay out of the draft`）；要看就显式打开工具行日志，此时失败行才出现，并逐工具一行。
- **★标题与标签二选一**：已有状态标题时隐式标签不再显示，避免"Working + 正在做 X"两行同义互相挤位。
- **★收尾只有两种合法形态**：把草稿定稿，或另发最终答案并停止更新草稿。**草稿停在半句，是最坏的一种"完成"**。
- **判据**：长任务里用户看到的进度行数量应恒定（1 条在变），而不是随步数线性增长。
- **判重**：库内 `假进度` 讲"不许暗示尚未发生的进度"（原则层），静默协议讲 NO_REPLY（是否发言）；本条讲**呈现形态**（单条原地更新、延迟起步、失败不入稿、收尾两态），重叠 <30%。
- **提升层**：工作流（进度呈现纪律）/ 工具（草稿合成与延迟参数）。触发词：progress draft、live status line、start delay、toolProgress、finalize or replace、still working stack。

## r1505B-2 · 通知投递四态：Delivered 只证"送达确认"、Not delivered 可能是主动静默、Unknown 先看目的地再决定重跑（来源：docs.openclaw.ai `/automation/cron-jobs/delivery`（30,020 字符，2026-12-21 r1505B 实拉）；逐串命中 `Delivered means OpenClaw received confirmation, not that you read the message` / `Not delivered can mean the automation intentionally stayed silent or the send failed` / `Unknown means OpenClaw can't tell whether the message arrived. Look in the destination first. Running the job again can repeat the work or send a second report` / `No delivery requested means the run has no recorded delivery request` / `A successful run with no nonblank summary skips the POST and records deliverySuppressionReason: "empty"` / `An HTTP 2xx records Delivered. An HTTP rejection records Not delivered. A lost or timed-out response records Unknown and is not retried` / `If a Gateway restart interrupts a running script before webhook delivery, OpenClaw sends the usual finished/error POST with an error saying the Gateway restarted and the script was not rerun. The run stays failed` / `OpenClaw writes the content actually sent as one assistant message in that chat's transcript, so the next reply can use it as context. Retries do not duplicate it`）

- **★四态各有含义，不能互相代用**：`Delivered`＝收到对端确认（不等于人读了）；`Not delivered`＝可能是有意静默，也可能是发送失败；`Unknown`＝无法判断是否到达；`No delivery requested`＝这次运行压根没记投递请求（不是失败）。
- **★Unknown 的处理顺序是"先看目的地，再决定是否重跑"**：重跑会重复劳动或再发一份报告；超时/响应丢失按 Unknown 记且**不重试**。
- **★静默要有原因码**：成功但无正文内容时跳过发送并记 `deliverySuppressionReason: "empty"`；执行出错仍要发错误事件——静默与失败必须是两种可区分状态。
- **★中断要自己说清楚**：投递前进程重启打断脚本时，照样发一条"已重启、脚本未重跑、运行仍判失败"的说明，而不是留个悬念；这类通知有短预算、不重试。
- **★投递落地要写"实际发出的内容"**：投递成功后把真正发出去的文本作为该会话的一条消息写入记录，下轮可直接当上下文；**重试不重复写**。→ 判据：记录写实际送达版，不写草稿版。
- **判重**：库内 §r1504B-3 讲进度消息的原地更新与收尾两态，`投递状态` 仅 2 处工具用法；本条讲**投递结果四态语义 + 静默原因码 + 中断说明 + 实际内容入记录**，重叠 <35%。
- **提升层**：工作流（通知排障顺序）/ 可复用 Skill（投递结论模板）。触发词：Delivered vs read、Not delivered silent、Unknown look first、no delivery requested、suppression reason empty、2xx/no retry on timeout、restart notice、actual content written。

## r1510C-1 · 给 AI 工作流加评测时，评测分支必须"最后跑"且不抢聊天输出；工具是否被调用要看中间步骤而不是流程外表（来源：docs.n8n.io `build/integrate-ai/test-and-improve-ai-workflows/*`，6,453+6,170 字符，2026-12-21 r1510C 实拉；逐串命中 `n8n's internal chat reads the output data of the last executed node in the workflow` / `Lower branches execute later` / `You can't reference these nodes directly with expressions` / `enable the Return intermediate steps option in the agent` / `intermediateSteps` / `You can only have one evaluation set up per workflow` / `duplicating the rows of your dataset`）
- **★评测会打断聊天，因为聊天读"最后执行节点"的输出**：加了 set-outputs 评测节点后，聊天拿到的可能不是回复。修法是从 agent 再拉一条**支路**接 No-op，靠"下面的分支后执行"让它最后跑，把 agent 输出原样透传。
- **★要断言"工具被调用过"只能看 `intermediateSteps`**：子节点无法用表达式直接引用；必须在 agent 上打开 **Return intermediate steps**，拿额外字段 `intermediateSteps` 再做指标。
- **★一个工作流只能有一套评测**：要分块测就把块拆成 sub-workflow 分别评测；触发器和评测触发器并存时，两条入口的分支要**先统一成同一数据形状**（Set 节点重排 + No-op 汇合）再往下走，否则下游引用会漂。
- **★指标有噪声就复制数据行**：同一 workflow 多次评测指标会抖（工作流本身或 LLM 型指标都有方差），把数据集每行**重复出现**等价于同一输入跑多次，用来平滑波动——不是改阈值掩盖抖动。
- **提升层**：工作流（自动化评测接线）／可复用 Skill（评测接线检查单）。触发词：evaluation、评测节点、intermediateSteps、chat 输出被抢、sub-workflow 评测、数据行复制、指标噪声。
## r1511B-3 · 合并数据先判"合的是哪种东西"：三条流 / 同一节点多次执行 / 需要先比对（来源：docs.n8n.io `build/flow-logic/merge-data`，4,801 字符，2026-12-21 r1511B 实拉；逐串命中 `Merge data from different data streams` / `Merge data from multiple node executions` / `Compare and merge data` / `Use the Code node for complex scenarios where you need to merge data from multiple executions of a node or multiple nodes` / `This section describes merging data from multiple node executions`）
- **★合并不是一种操作，先分类再选工具**：①不同数据流/不同节点→Merge 节点（append / 只留新项 / 只留既有项）；②**同一节点在一次工作流里执行多次**→Code 节点聚合，Merge 节点管不了这层；③要先比对再合并→Compare Datasets 节点。选错不会报错，只会静默丢行。
- **★"节点执行"与"工作流执行"是两个层级**：循环里同一节点跑 N 次，得到的是 N 次执行产物，必须显式聚合成一个数据集再往下走，否则下游只拿到最后一次。
- **★合并结果的形状要当场验**：合并后先看条数与来源标记（哪些来自 A、哪些来自 B），再谈内容对不对——条数对不上通常是键没对齐而不是节点选错。
- **提升层**：工作流（分支汇合判定）／可复用 Skill（合并三问）。触发词：merge、合并数据流、多次执行聚合、Compare Datasets、静默丢行、循环聚合。

## r1511B-3 · 合并数据先判"合的是哪种东西"：三条流 / 同一节点多次执行 / 需要先比对（全文见 `references/r1511B-3_合并三路.md` 与 KB 同名小节）

## r1510C-1 · 给 AI 工作流加评测时，评测分支必须"最后跑"且不抢聊天输出；工具是否被调用要看中间步骤而不是流程外表（来源：docs.n8n.io `build/integrate-ai/test-and-improve-ai-workflows/*`，6,453+6,170 字符，2026-12-21 r1510C 实拉；逐串命中 `n8n's internal chat reads the output data of the last executed node in the workflow` / `Lower branches execute later` / `You can't reference these nodes directly with expressions` / `enable the Return intermediate steps option in the agent` / `intermediateSteps` / `You can only have one evaluation set up per workflow` / `duplicating the rows of your dataset`）
- **★评测会打断聊天，因为聊天读"最后执行节点"的输出**：加了 set-outputs 评测节点后，聊天拿到的可能不是回复。修法是从 agent 再拉一条**支路**接 No-op，靠"下面的分支后执行"让它最后跑，把 agent 输出原样透传。
- **★要断言"工具被调用过"只能看 `intermediateSteps`**：子节点无法用表达式直接引用；必须在 agent 上打开 **Return intermediate steps**，拿额外字段 `intermediateSteps` 再做指标。
- **★一个工作流只能有一套评测**：要分块测就把块拆成 sub-workflow 分别评测；触发器和评测触发器并存时，两条入口的分支要**先统一成同一数据形状**（Set 节点重排 + No-op 汇合）再往下走，否则下游引用会漂。
- **★指标有噪声就复制数据行**：同一 workflow 多次评测指标会抖（工作流本身或 LLM 型指标都有方差），把数据集每行**重复出现**等价于同一输入跑多次，用来平滑波动——不是改阈值掩盖抖动。
- **提升层**：工作流（自动化评测接线）／可复用 Skill（评测接线检查单）。触发词：evaluation、评测节点、intermediateSteps、chat 输出被抢、sub-workflow 评测、数据行复制、指标噪声。

## r1505B-2 · 通知投递四态：Delivered 只证"送达确认"、Not delivered 可能是主动静默、Unknown 先看目的地再决定重跑（来源：docs.openclaw.ai `/automation/cron-jobs/delivery`（30,020 字符，2026-12-21 r1505B 实拉）；逐串命中 `Delivered means OpenClaw received confirmation, not that you read the message` / `Not delivered can mean the automation intentionally stayed silent or the send failed` / `Unknown means OpenClaw can't tell whether the message arrived. Look in the destination first. Running the job again can repeat the work or send a second report` / `No delivery requested means the run has no recorded delivery request` / `A successful run with no nonblank summary skips the POST and records deliverySuppressionReason: "empty"` / `An HTTP 2xx records Delivered. An HTTP rejection records Not delivered. A lost or timed-out response records Unknown and is not retried` / `If a Gateway restart interrupts a running script before webhook delivery, OpenClaw sends the usual finished/error POST with an error saying the Gateway restarted and the script was not rerun. The run stays failed` / `OpenClaw writes the content actually sent as one assistant message in that chat's transcript, so the next reply can use it as context. Retries do not duplicate it`）

- **★四态各有含义，不能互相代用**：`Delivered`＝收到对端确认（不等于人读了）；`Not delivered`＝可能是有意静默，也可能是发送失败；`Unknown`＝无法判断是否到达；`No delivery requested`＝这次运行压根没记投递请求（不是失败）。
- **★Unknown 的处理顺序是"先看目的地，再决定是否重跑"**：重跑会重复劳动或再发一份报告；超时/响应丢失按 Unknown 记且**不重试**。
- **★静默要有原因码**：成功但无正文内容时跳过发送并记 `deliverySuppressionReason: "empty"`；执行出错仍要发错误事件——静默与失败必须是两种可区分状态。
- **★中断要自己说清楚**：投递前进程重启打断脚本时，照样发一条"已重启、脚本未重跑、运行仍判失败"的说明，而不是留个悬念；这类通知有短预算、不重试。
- **★投递落地要写"实际发出的内容"**：投递成功后把真正发出去的文本作为该会话的一条消息写入记录，下轮可直接当上下文；**重试不重复写**。→ 判据：记录写实际送达版，不写草稿版。
- **判重**：库内 §r1504B-3 讲进度消息的原地更新与收尾两态，`投递状态` 仅 2 处工具用法；本条讲**投递结果四态语义 + 静默原因码 + 中断说明 + 实际内容入记录**，重叠 <35%。
- **提升层**：工作流（通知排障顺序）/ 可复用 Skill（投递结论模板）。触发词：Delivered vs read、Not delivered silent、Unknown look first、no delivery requested、suppression reason empty、2xx/no retry on timeout、restart notice、actual content written。

## r1504B-3 · 进度只发一条原地更新的状态行：延迟起步、中间失败不入稿、工具日志要显式开（来源：docs.openclaw.ai `/concepts/progress-drafts`（20,244 字符，2026-12-21 r1504B 实拉）；逐串命中 `turn one channel message into a live status line while an agent works, instead of a stack of temporary "still working" replies` / `Intermediate tool failures and nonzero command exits stay out of the draft` / `a start delay of 1.5 seconds` / `A straightforward text reply can finish without a progress draft` / `Either finalizes the draft or sends a separate answer and cleans up or stops updating the draft`）

- **★形态先定**：一条状态行随工作推进被原地改写（读文件→跑测试→等批准），最后用终稿替换；不是每步发一条"还在处理"，把对话刷成状态堆。
- **★延迟起步**：默认 1.5 秒后才建草稿；短任务在延迟内结束就**根本不产生草稿**——没有草稿也是正确结果。
- **★中间失败默认不入稿**：工具报错与非零退出不进默认草稿（原文 `stay out of the draft`）；要看就显式打开工具行日志，此时失败行才出现，并逐工具一行。
- **★标题与标签二选一**：已有状态标题时隐式标签不再显示，避免"Working + 正在做 X"两行同义互相挤位。
- **★收尾只有两种合法形态**：把草稿定稿，或另发最终答案并停止更新草稿。**草稿停在半句，是最坏的一种"完成"**。
- **判据**：长任务里用户看到的进度行数量应恒定（1 条在变），而不是随步数线性增长。
- **判重**：库内 `假进度` 讲"不许暗示尚未发生的进度"（原则层），静默协议讲 NO_REPLY（是否发言）；本条讲**呈现形态**（单条原地更新、延迟起步、失败不入稿、收尾两态），重叠 <30%。
- **提升层**：工作流（进度呈现纪律）/ 工具（草稿合成与延迟参数）。触发词：progress draft、live status line、start delay、toolProgress、finalize or replace、still working stack。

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

## r1578C-3 · 遍历遇到空项就中止会把剩下的全丢掉：跳过、记下、稍后回访

- 要点（来源：同上；逐串命中 `Fixes Learn from chat history stopping at an empty conversation` / `OpenClaw continues learning from the other chats and can revisit the empty one once it has messages`）：批处理里"当前这一项没有内容"是最常见的伪失败——它不是错误，只是这一项现在没料。判据——**① 空项跳过继续**，绝不 return/break，否则后面所有项都被跳过而报告只说"处理失败"；**② 把空项登记成待回访**，等它具备内容时再处理（可幂等重入）；**③ 区分"空"与"读失败"**：前者跳过并记录，后者计入失败计数并触发告警，否则真正的故障被当成空项静默吞掉；**④ 报告要分三栏**：已处理 / 跳过（空）/ 失败。反例：第一条会话为空就结束整个学习过程。**提升层：工作流（批处理控制流）／可复用 Skill（批量任务三栏报告模板）**。触发词：空项中止、遍历提前退出、跳过继续、待回访、空与读失败不分。

## r1579B-1 · “保存”多为整篇替换：读一半再写＝丢数据（docs.openclaw.ai `releases/2026.12.15`，38,706 词，2026-12-24 r1579B 一手实拉）

- 要点（来源：docs.openclaw.ai `releases/2026.12.15`，38,706 词，2026-12-24 r1579B 一手实拉；逐串命中 `Saving scratch notes replaces all their text, so include any existing notes you want to keep` / `the agent now gets instructions to read them in full with` `scratch_get` `before replacing them`）：定时任务的临时笔记（scratch notes）是**整篇覆盖**语义。判据——**① 写之前先确认语义**：覆盖还是追加，差一个词的代价是整篇丢失；**② 部分读不能配整篇写**：只读了一段就把那段写回去，等于把没读的部分删掉——超长时系统要求先完整读取再替换，这条同样适用于人和 agent；**③ 要把“要保留的原文”包含进新内容里**，而不是指望旧内容会留下；**④ 迁移/改版时正文要带上已有笔记**，否则一次保存把所有历史清空。反例：只看到提示里截断的前 500 字就重写整篇。**提升层：工具（写入语义）／工作流（读全再写全）**。触发词：整篇替换、scratch notes、部分读、覆盖丢失、先读全再写。

## r1581C-4 · 一条坏消息不得拖住所有人：逐条隔离，阻塞只回落到它的发送方（来源：同上 `releases/2026.12.16`，逐串命中 `Reef no longer holds up everyone’s messages when one message is malformed, expired or fails verification` / `Senders may still see a delivery delay for an undeliverable message` / `When the session database is busy, new messages can now save ahead of queued archiving work that hasn’t started yet`）

- **★毒丸消息要单独搁置**：一条畸形、过期或验证失败的消息，如果不被隔离，整批消息都卡在它后面——**一个坏输入拖住所有人**。正确做法：逐条判定、坏的那条单独失败（可告警可重试），其余照常推进。
- **★失败的代价要落回它的来源**：投不出去的消息只让**它的发送方**看到延迟/失败，不要让全体承担。
- **★优先级反转要用“未开始”作为让位条件**：会话库忙时，新消息可以越过**尚未开始**的归档任务先保存；已经开始的任务不被抢占（否则又是一次半成品）。
- 判据：批处理里出现“一条卡住全体”，先问**这条是不是被当成了批次的前置条件**；把它降级为独立条目即可。
- **提升层：工作流（批处理隔离与优先级）／工具（逐条状态机）**。触发词：毒丸、批处理阻塞、逐条失败、优先级反转、未开始才可让位。

## r1584B-2 · 停止是终态：已停止的子代理不得因它在等的后台服务退出而“复活”再答一轮

（来源：docs.openclaw.ai/releases/2026.12.13（Other Bug Fixes 段，停止的子代理被后台服务退出唤醒条）；逐串命中 `stopped subagent`／`starting another reply`／`independent background service it was waiting for exits`）

- **实证**：一个已被停止的子代理，在它正在等待的独立后台服务退出时，会**再起一轮回复**；修法是停止态之下不再受理该唤醒。
- **★判据**：**“停止”是终态，不是“暂停”**。外部事件（依赖退出、定时到了、队列来了消息）只能唤醒**运行态或等待态**的对象，不能唤醒已终止的对象。否则用户点了停止，系统还在替他“继续工作”。
- **★机理**：这类复活通常来自“等待者与唤醒源解耦”——子代理注册了对某服务的回调，停止时只清了主循环，没注销回调。
- **★落地**：①停止动作要**注销该对象的所有外部唤醒源**（不只是停主循环）；②唤醒入口统一做**状态闸门**（只允许 running/waiting 通过）；③补一条终态断言——停止后任何回调进来都记“已终止，忽略”而不是静默丢弃。
- **★与 A-5 分工**：A-5（gateway-hardening）剪的是**自己的下一次排程**；本条管的是**别人来叫醒我**。前者管“我不再排”，后者管“你不许叫我”。
- **提升层**：工具（唤醒闸门）／工作流（停止=注销+闸门）／可复用 Skill（终态不可唤醒）。触发词：stop、subagent、callback、唤醒、复活。
## r1585C-4 · 级联只作用自身：归档父项不得连坐子项，“全部”才是显式级联

（来源：docs.openclaw.ai/releases/2026.12.19.md（130,102 B / 12,087 词，2026-12-24 r1585C 实拉），Web UI 段；逐串命中 `Keeps visible child chats active when you archive only their parent` / `Nested chats move to the top level` / `Archive all can still include nested chats`）

- **实证**：归档父会话把仍在用的子会话一起带走；修法是子项提升为顶级、继续存活，只有显式“全部归档”才级联。
- **★判据：默认动作只作用于“你选中的那个对象”**，级联必须是另一个显式动作（全归档/含子树），并在界面上说清楚范围。
- **★删除与归档方向相反**：归档要“子项浮上来保住”，删除要“先删叶子再删父”（否则父没了子成孤儿）；两者不能用同一套递归。
- **★判据问法**：这个操作会不会让用户“没选的东西消失”？会，就得单独给入口。
- **★验收**：归档父项后子项仍可打开且出现在顶级；执行“全部归档”后子项才随之归档；已有归档状态不被再次操作改写。
- **提升层**：工作流（级联作用域）／工具（归档与删除的相反方向）。触发词：级联、归档父项、子项提升、全归档、孤儿、作用域显式。


## r1586B-1 · 手动“立即执行”是旁路：不推进排期锚点，也不消耗活跃窗口（来源：openclaw releases 2026.12.14 §Automations and Scheduling（PR #223996）；逐串命中 `Fixes recurring watchers drifting off schedule after you select Run now` / `even when the manual check falls outside active hours`）

- Run now 的语义是"额外跑一次"，不是"提前把下一次跑掉"。若把它算进排期，周期任务就从手动时刻重新计时 → **越点越漂**，最终脱离原时间网格。
- 正确实现是两个量：`anchor`（下一次应触发的绝对时刻，按网格推进）与 `manual_run`（一次性旁路）。手动执行只记账，**不改 anchor**。
- 活跃窗口（active hours）判断挂在 anchor 上，不挂在"最近一次执行"上；在窗口外手动跑一次，不影响窗口内下一次的判定。
- 判据：连点 3 次 Run now，`next_run` 必须不变；点完后到 anchor 时刻仍要照常触发。
- **提升层**：工作流（调度语义）／工具（cron 实现）。触发词：Run now、anchor、drift、active hours、旁路。

## r1587C-1 · 旧一次 run 的重试等待不得挡住新排期：recurring 自动化到点照跑（来源：openclaw releases 2026.12.19 §Automations and Scheduling；逐串命中 `Fixes recurring automations skipping their newly scheduled time because OpenClaw was still waiting to retry a failed run on the old schedule` / `The failure stays in the history. New failures still follow the usual retry delays`）

- **现象**：上一轮失败的 run 还在等重试，新的排期时刻又到了 → 新一次被跳过，recurring 任务看起来“时灵时不灵”。
- **规则**：重试预算挂在**那一次 run** 上，不挂在 job 上。新排期到点照常触发；旧的失败记录留在历史里，新一次若失败各自按常规重试延迟走。
- **判据**：造一个失败后处于重试等待中的 recurring job，等到下一个排期点，断言新 run 照常起，且旧失败未被抹掉。
- **提升层**：工作流（排期与重试解耦）／可复用 Skill（排期检查）。触发词：recurring、skipping newly scheduled time、retry old schedule、重试等待、到点照跑。

## r1587C-4 · 工具中途重载：已创建过哪些自动化要记账，同一计划不建两份（来源：openclaw releases 2026.12.19 §Automations and Scheduling；逐串命中 `Keeps track of which automations an agent has already created so it can finish the same plan if its tools reload mid-task`）

- **agent 做“建 3 个自动化”的计划，工具列表中途 reload 后丢了账本 → 已建好的又建一遍**。修复：跟踪本任务已创建哪些 automation，重载后接着完成同一计划。
- **规则**：创建类动作带幂等键（计划 ID + 步骤号），或先查后建；重载续跑时先读回已完成的步骤再决定做什么。
- **判据**：建到一半触发 tool reload，续跑后总数仍是 3 而不是 4–6。
- **提升层**：工作流（幂等/续跑）／可复用 Skill（重载续跑检查）。触发词：tools reload mid-task、keeps track、already created、重复创建。

## r1590C-1 · 静默自动化别把子代理的原始答复当本轮结果发出去或记成 run summary（来源：openclaw releases 2026.12.8 §Automations and Scheduling；逐串命中 `Fixes silent scheduled automations that collect a child result through Code Mode `agents.run()` and finish with `NO_REPLY` still posting the child's raw answer and saving it as the run summary.`）

- **事实**（#215776）：静默（silent）定时自动化通过 Code Mode `agents.run()` 收集子结果、最后以 `NO_REPLY` 结束时，过去仍会把**子代理的原始答复**发到聊天并保存为本次 run 的 summary。
- **★判据：「静默」判定要落在本轮最终输出上，子结果默认只作内部材料**：父级说 NO_REPLY 就什么都不发（也不拿子原文当摘要存）；要对外发子结果必须由父级显式转述。
- **与 automations 交付契约的 NO_REPLY 条分工**：那条管「什么算不可投递」，本条管「静默时子结果的归属」。触发词：silent scheduled automations、agents.run()、NO_REPLY、child's raw answer、run summary。
- **提升层**：工作流（静默与子结果归属）／工具（run summary 来源）。

## r1591C-4 · 排队的 follow-up 必须钉住原会话：插件投递按「排队时的聊天」定向，不然会发到错的会话里（来源：openclaw releases 2026.12.20 §Plugins and Integrations；逐串命中 `Keeps the original chat attached to queued follow-ups so plugins can deliver them to the right conversation, including on Telegram and Feishu.`）

- **事实**（#219229）：排进队列的 follow-up 原本会丢掉自己属于哪个聊天，插件无法把它们投回正确的会话（Telegram、飞书都中招）；修后队列条目自带原会话。
- **★判据：排队时就要把「投递目标」写进条目**——只要经过队列或异步投递，发送方/会话 ID 就是消息的一部分，不能等到发送时再「猜当前会话」（那时用户可能已经切走）。
- **提升层**：工作流（队列路由）／工具（消息定向）。触发词：queued follow-ups、original chat attached、deliver to the right conversation、Telegram/Feishu。

## r1593C-1 · 运行中只改名称/超时/模型/cron 表达式，一次性 watcher 成功后仍停；改任务/权限/时区会排替代 run（来源：openclaw releases 2026.12.15 §Automations and Scheduling（PR #219506 / #223876）；逐串命中 `A run-once watcher can now stop after success even if you changed just its cron expression, name, timeout or model during the run / Changing only the delivery destination can also preserve completion after successful delivery if the source and permissions remain equivalent / Changing the task, permissions, time zone or stagger, or changing both timing and delivery requirements, can leave a replacement scheduled`）

- **事实**：run-once watcher 成功后**仍能停**，即使运行期间只改了它的 cron 表达式、名称、超时或模型；**只改投递目标**且来源与权限保持等价时，成功投递后也能保住完成态；改**任务、权限、时区或 stagger**，或**同时改时间与投递要求**，则可能留下一个**替代 run（replacement）**。
- **★判据：判断「运行中编辑」会不会复活任务，看改的是身份/约束还是外观**——① 改名、超时、模型、cron 写法属外观/参数，不撤销「已完成」；② 任务内容、权限、时区、stagger 是实质约束，改了就要按新约束重排；③ 同改时间+投递两项也视为重排。
- **提升层**：工作流（在飞编辑语义）。触发词：run-once watcher、changed just its cron expression、replacement scheduled、delivery destination、stagger。

## r1598B-6 · 自动化配置不合法（空模型名/工具清单畸形/触发器或 run-once 参数错）整单拒绝，不得静默保留旧值、只存半截或变成重复跑（来源：openclaw releases 2026.12.17 §Automations and Scheduling（PR #227061 / #227127）；逐串命中 `Reports invalid cron settings such as a blank model name or a malformed tool list / Rejects malformed triggers and invalid run-once settings before the Gateway saves a cron job`）

- **事实**（#227061 / #227127）：新建或编辑定时任务时，**空模型名、格式错误的工具清单**这类非法设置要**报错**，不再**静默保留旧值**或**只保存清单的一半**（Gateway API、agent cron 工具、插件服务三处都校验新任务与编辑；既有任务仍可加载；CLI 空编辑标志仍可能在进校验前被丢弃）。**畸形触发器与非法 run-once 设置**会在保存**之前整单拒绝**，以免任务**悄悄丢掉触发条件**或**从此变成重复运行**；拒绝覆盖同一请求里的其它编辑；更新时仍可用 `null` 清空触发器。
- **★判据：配置校验失败要整单拒，不能「部分生效」**——① 只存半截清单或保留旧值 = 用户以为改了，实际跑的是另一套；② 触发条件解析失败还照样保存 = 任务要么永不触发，要么退化成重复跑——**宁可保存失败**；③ 拒绝要**原子**：连同请求里的其它字段一起不落盘（除用 `null` 显式清空这种合法操作）。
- **★自查**：所有写配置的入口（API/工具/插件）共用同一个「先校验、后落盘」函数；禁止 `try: parse except: pass` 式静默降级。
- **提升层**：工具（配置校验与原子拒绝）/ 工作流（保存前校验）。触发词：invalid cron settings、blank model name、malformed tool list、malformed triggers、run-once、silently lose its condition。

## r1599B-3 · 翻页遇空页或整页重复就停：游标失效时别死循环（来源：openclaw releases 2026.12.12 §Native Apps（PR #219209）；逐串命中 `Fixes scrolling through older messages on iOS getting stuck when the Gateway returns an empty page or repeats a message already on screen.`）

- **事实**（#219209）：iOS 向上翻旧消息时，若 Gateway 返回**空页**，或返回的消息**整页都已在屏幕上**（重复页），滚动会卡死；修复后据此终止。
- **★判据：分页循环要有三种终止信号**——① 空页；② 本页所有条目 ID 都已在已收集中（整页重复）；③ 游标未前进或与上一页相同。命中任一就标「到头/数据异常」并停，不要拿同一游标继续请求。
- **★反面**：只以「本页条数 < page_size」为唯一结束条件，遇到空页、重复页或游标不变时无限拉取。
- **提升层**：工具（分页终止）/ 工作流（拉取循环防护）。触发词：empty page、repeats a message already on screen、cursor no progress。

## r1600C-2 · 保存外援配置即作用于已在飞的工作流；进行中的会话续聊但外援先前保留的状态被清掉（来源：Dify docs 2026-12-25 r1600-C 实拉 https://docs.dify.ai/en/cloud/use-dify/build/new-agent/external-agents.md；逐串命中 `once the change is saved, new calls to the agent use it, including calls from workflow runs already in progress` / `Chatflow conversations already under way carry on, but the agent can no longer use what it kept from their earlier turns`）

- **事实**（Dify external-agents 文档 §Edit connection / Agent Card，r1600-C 实拉）：改连接或检查卡片更新后，**一旦保存，对 agent 的新调用立即使用新配置——包括已经在进行中的工作流运行**。**已进行中的 Chatflow 会话继续，但 agent 不能再使用它此前从这些对话轮次里保留的状态。**
- **★判据：外部配置不是按运行冻结的版本——改一次会切进在飞的运行**——① 运行到一半的工作流，其后续节点可能走新连接/新角色描述，同一次运行前后行为不一致，故改配置要挑安全边界并接受在飞任务被影响；② 多轮会话是「记录保留、外援侧状态清空」：用户看得到前文，agent 却失去此前积累的记忆，需要预期连续性下降或重新交代上下文；③ 排查异常答案先问「运行期间是否保存过连接/卡片改动」；④ 别把它当新版本只作用于新会话。
- **★反面**：以为保存只影响之后的新运行 → 正在跑的长流程中途切了新端点/新描述，前后输出风格或权限不一致；上线换配置后老会话突然「失忆」。
- **提升层**：工作流（热更新作用域与在飞任务）／工具（外部 agent 状态生命周期）。触发词：once the change is saved、workflow runs already in progress、Chatflow conversations、kept from earlier turns。

## r1601A-1 · 回答流式按变量占位顺序放行，不按上游执行顺序（来源：Dify docs 2026-12-25 r1601-A 实拉 https://docs.dify.ai/en/cloud/use-dify/nodes/answer.md；逐串命中 `outputs all content up to the first unresolved variable, then waits for that variable to resolve before continuing` / `The sequence of variables in your Answer node determines streaming behavior, not the execution order of upstream nodes`）

- **事实**（Dify Answer 节点 .md 原文）：Answer 节点按**变量可用性**渐进流式输出——先输出到**第一个尚未解析的变量**为止，等它解析后继续。决定流式行为的是 Answer 节点里变量占位符的**排列顺序**，不是上游节点执行顺序：上游 `A -> B -> Answer`，模板写 `{{A}}` 再 `{{B}}` 时 A 就绪立刻流出；写成 `{{B}}` 再 `{{A}}` 时，必须先等 B 完成，A 前面也流不出。Loop 或非并行 Iteration 中每轮也会流式输出。
- **★判据：长答案模板按「变量最早可用」排序，而不是按业务叙述顺序**——① 慢变量放最后，快变量放前，避免一个慢占位符把后面已就绪内容全堵住；② 并行分支汇总到同一回答时，把最先返回的变量放前，否则整个回答串行等最慢分支；③ 用户抱怨“内容明明好了却卡住不显示”时先查 Answer 模板占位符顺序，不查上游节点。
- **★反面**：先放慢速知识库/工具变量、后放即时用户变量 → 即时内容被堵在后面，流式体验退化成等全部完成。
- **提升层**：工作流（流式输出编排）／提示工程（回答模板占位顺序）。触发词：Answer 流式、first unresolved variable、variable order、流式占位符顺序、流式先等哪个变量。

## r1601A-6 · 触发器执行占独立配额：Sandbox 每流最多 2 个且总量一次性不重置（来源：Dify docs 2026-12-25 r1601-A 实拉 https://docs.dify.ai/en/cloud/use-dify/nodes/trigger/overview.md；逐串命中 `Sandbox accounts are limited to 2 triggers per workflow` / `Trigger events (workflow executions initiated by triggers) count against a quota that varies by plan. On Sandbox, it's a one-time total that never resets`）

- **事实**（Dify Trigger 总览 .md 原文）：触发器仅 Workflow 应用可用；**Sandbox 每个工作流最多 2 个触发器**；触发器启动的执行**计入单独的触发器配额**（按套餐不同），**Sandbox 的该配额是一次性总量、永不清零**；用量在 Settings > Billing 查看。
- **★判据：沙箱上的定时/事件流要按“一次性燃料”设计**——① 别在 Sandbox 做分钟级高频轮询，触发次数烧完不会每月恢复；② 触发器配额与普通 app runs 配额分开记账，月额度重置不代表触发器额度重置；③ 需要稳定周期任务时先确认套餐与 Billing 剩余量，再决定是否迁移。
- **★反面**：拿 Sandbox 当免费常驻 cron，跑一阵后触发器静默不再执行，还以为外部事件没来。
- **提升层**：工作流（触发式自动化预算）／工具（配额口径）。触发词：Sandbox 2 triggers per workflow、one-time total that never resets、trigger quota、触发器配额。

## r1601B-3 · Batch CSV 硬契约：必须 Unicode UTF-8 否则导入失败；失败行标错仍占 run（来源：Dify docs 2026-12-25 r1601-B 实拉 https://docs.dify.ai/en/cloud/use-dify/publish/webapp/workflow-webapp.md；逐串命中 `Each row becomes one workflow execution` / `CSV files must use Unicode encoding to prevent import failures` / `Failed items are clearly marked with error details`）

- **事实**（Dify Workflow Web App .md 原文）：`Run Batch` 的 CSV **必须用 Unicode 编码（UTF-8）**，Excel 另存时未选会导入失败；**每行是一次工作流执行**，失败项会标出错误详情，完成后可整批导出 CSV。基础批量流程（模板→每行一次→并行进度）见 wb-execute-discipline 旧条；本条只记硬契约与成本后果。
- **★判据：批量 CSV 是接口契约，先过编码再谈内容**——① Excel 另存必须显式选 `Unicode (UTF-8)`，否则整批导入失败；② 一行一跑 ⇒ N 行 N 次 run，按 r1551B-2“请求到达即计”估算分钟/月配额，失败行也已开跑会占额度（以 Billing 为准）；③ 导出结果按错误列分拣重跑，别整批重来。
- **★反面**：拿默认 GBK/ANSI CSV 上传整批失败；或把 500 行批次当一次运行，触发分钟限流。
- **提升层**：工作流（批量输入契约）／工具（CSV 编码与配额估算）。触发词：Run Batch、Unicode UTF-8、CSV 导入失败、失败项 error details、一行一跑计配额。

## r1602A-5 · Web App 嵌入的 inputs 不是原样塞进 URL：embed.js 先 GZIP 再 base64；文本超长静默截断、number 用 `Number()` 转、options 必须命中预置项（来源：Dify docs 2026-12-25 r1602-A 实拉 `https://docs.dify.ai/en/cloud/use-dify/publish/webapp/embedding-in-websites.md` 9,321B `3f644e274393`；逐串命中 `The input string will be truncated if its length exceeds the maximum allowed length` / `number: Accepts a number or a numerical string. If a string is provided, it will be converted to a number using the Number function` / `options: Accepts any value, provided it matches one of the pre-configured options` / `compressed using GZIP and encoded in base64 before being appended to the URL`；双键来源+Dify embed inputs GZIP 0）
- **★通过 embed.js 注入 iframe 时，每个 input 值先 GZIP 压缩再 base64 编码后拼到 URL query**：浏览器地址栏看到的 `?name=H4sI…` 不是明文，排障别拿原值直接搜 URL；要验证就解 base64+GZIP。这也意味着同一个值换一个嵌入方式（直接 iframe URL vs embed.js）编码形态不同。
- **★四类 input 的发送前规则**：`text-input`/`paragraph` 接受任意值但**超过最大长度直接截断、不报错**；`number` 接受数字或数字字符串，字符串按 JS `Number()` 转换（非数字会变 NaN，发送前应自己校验）；`options` 必须匹配预配置选项之一。
- **★嵌入对象是已发布 Web App**：先发布再嵌入；更新配置后为确保嵌入版本同步应重新发布（文档同时称已发布配置改动自动生效，排障时以重新发布后的行为为准，避免把缓存/草稿差异误判为代码 bug）。
- **判重**：既有条目只记过 `window.difyChatbotConfig.inputs` 可按访客动态注入，未记 GZIP+base64 传输形态、截断与类型语义；重叠约 20%。**提升层**：工具（嵌入协议）／工作流（预填与浏览器排障）。触发词：difyChatbotConfig.inputs、GZIP base64 query、text-input truncated、Number() numerical string、options pre-configured、republish embed。

## r1602B-4 · Dify 接外部 A2A Agent 的准入：公网 HTTPS:443 无重定向、Card 严格 A2A 1.0、required extension 只认 Traceability、任务不得反问（来源：Dify docs 2026-12-25 r1602-B 实拉 `https://docs.dify.ai/en/cloud/use-dify/build/new-agent/prepare-external-agents.md` 19,420B `8c414890b04d`；逐串命中 `HTTPS on port 443, with a certificate from a public certificate authority, reachable from the public internet without redirects` / `at /.well-known/agent-card.json` / `matches the A2A 1.0 schema exactly` / `Fields the schema doesn't define and values of the wrong type are rejected` / `any extension marked as required, other than Traceability` / `Dify uses none of its content, so leave the flag unset unless other clients need an extended Card` / `Could not verify the Agent Card.` / `Dify can't answer either request` / `holds the node until its wait limit runs out`；旧 A2A 通用协议条 r384A/r1113A/r1122A 不记 Dify 适配器准入，重叠约 20%，增量是 Dify External Agent 的连接验收硬条件与失败文案）

- **★网络与 Card 位置**：对端必须 **HTTPS 用 443 端口、证书由公共 CA 签发、公网可达且不允许重定向**；Agent Card 必须在 `/.well-known/agent-card.json`，可在域名根或自身子路径下，如 `https://agents.example.com/research/.well-known/agent-card.json`。若 agent 需要 Bearer token，**Dify 取 Card 时也会带**，所以 Card 可公开，也可放在同一 token 后面。
- **★Card 严格校验四项**：① 必须**精确匹配 A2A 1.0 schema**——schema 未定义的字段、类型不正确的值都被拒；② **任何标为 required 的 extension 除 Traceability 外一律被拒**；③ 若 `capabilities.extendedAgentCard=true`，Dify **完全不使用其内容**，其他客户端不需要就别设；设了就必须在 interface URL 下的 `extendedAgentCard` 处（如 `https://agents.example.com/a2a/extendedAgentCard`）用同一 token 提供合法 A2A 1.0 卡，缺失或非法则验证失败：**`Could not verify the Agent Card.`**。
- **★任务必须自给自足**：外部任务必须**不问用户追加输入或授权也能完成**——Dify 不能回答 `INPUT_REQUIRED` / `AUTH_REQUIRED`，遇到这类请求只会把节点挂到 **wait limit** 耗尽；服务端应直接让任务失败，而不是停下来等输入。
- **判据**：接外部 Agent 前用公网视角（不是本机 curl）验证 443 证书与无重定向、`/.well-known/agent-card.json`、A2A 1.0 字段与 extension；只把 Traceability 设为 optional；需要扩展卡就测 `extendedAgentCard` URL；任务设计避免任何需人工确认/登录的分支，否则测试看似在跑实际卡在等待。
- **判重**：`Could not verify the Agent Card.` / `extendedAgentCard` / `any extension marked as required, other than Traceability` / `holds the node until its wait limit` 等 Dify 专属串在正式库 0；与旧通用 A2A 协议条重叠约 20%，增量是 Dify 适配器的准入、校验和失败行为。**提升层**：工作流（外部 Agent 接入验收）／工具（Agent Card 与 A2A 服务端配置）。触发词：Dify external agent、HTTPS 443 public CA no redirects、well-known agent-card.json、A2A 1.0 exact schema、Traceability only required extension、extendedAgentCard、INPUT_REQUIRED wait limit。

## r1602B-5 · Dify 发给外部 A2A Agent 的请求契约：文本 part 永远第一、文件 base64 `raw` 限 5 个、`contextId` 只在已发布 Chatflow 第二回合起、Dify 不发历史也不自动重发（来源：同上 `prepare-external-agents.md` 19,420B `8c414890b04d`；逐串命中 `The task text, with its variables filled in, as a text part with mediaType set to text/plain. It always comes first, even when empty.` / `A task carries up to 5 files: 15 MB per document, 10 MB per image, and 30 MB in total.` / `comes only in a published Chatflow conversation, and only if your agent returned one earlier` / `Dify sends no history, so store the conversation's history on your side, keyed by contextId` / `Treat any task without it as a new session, even partway through a conversation` / `Dify never resends a call` / `acceptedOutputModes is always empty`；与旧 A2A 通用 contextId 语义重叠约 20%，增量是 Dify 请求载荷、省略规则与文件限额）

- **★调用与 parts 顺序**：每次是 `POST` 到 Card `supportedInterfaces` 中 interface 的 `url` 下 `message:send`（Card 声明 streaming 时可能走 `message:stream`）。携带一个 Message：**任务文本（变量已填）固定第一个 part，`mediaType: text/plain`，即使为空也先有它**；每个文件一个 part，内容 **base64 在 `raw`**，带 `filename` 与 `mediaType`。一次任务最多 **5 个文件：单文档 15MB、单图 10MB、总计 30MB**。
- **★可接收文件类型由 Card 的 `defaultInputModes` 决定**：只有写在那里的类型才发，**单个 skill 上列的类型被忽略**；Dify 只能发 **PDF / TXT / Markdown / PNG / JPEG** 五类。可写通配符 `image/*` 覆盖 PNG/JPEG、`*/*` 覆盖全部五类；**接受 `text/plain` 的 Card 也要准备收 TXT 文件**（不只是文本）。
- **★`contextId` 只在狭窄条件下出现**：仅当该 Agent 节点位于**已发布的 Chatflow 会话**中、且你的 agent 之前返回过 `contextId` 时，从**同一 Agent 节点的第二回合**开始发送；**Cancel and retry 重发同一任务时也带**。**Dify 不发送历史**——服务端必须按 `contextId` 自存会话历史；**任何不带 `contextId` 的任务都按新会话处理**，哪怕发生在对话中途。除首回合外，这些情况也不带：① 节点在 **Iteration 或 Loop** 内（除 Cancel and retry 重发）；② builder 把节点切到另一个 agent 并重新发布；③ Owner/Admin 保存了改过的 connection 或 Agent Card；Preview/debug 每回合重新开始，要测 Chatflow 多轮必须先发布。
- **★`messageId` 与 `configuration`**：`messageId` **每次调用都是新的**，Dify 绝不自动重发；唯一重复来自 Agent 节点设为 **Cancel and retry**：等 agent 确认已停止后，以新调用重发同一任务一次。`configuration` 为 `returnImmediately: true`、`historyLength: 0`，**`acceptedOutputModes` 永远是空数组**（返回 Card 声明的即可）。**Dify 不挑 skill**，agent 自己从任务文本决定怎么做。
- **判据**：服务端解析时不要假设第一個 part 一定是文件，也不要用任务文本为空判断无任务；接收文件先核对 `defaultInputModes` 是否写全并处理 TXT；多轮历史必须自己有状态存储，不能依赖 Dify 回放；Iteration/Loop 内要求多轮记忆会失效；有副作用的操作按“可能被 Cancel and retry 新 messageId 重发”做幂等/去重。
- **判重**：`always comes first, even when empty` / `defaultInputModes` 忽略 skill 级 / `Dify sends no history` / `Dify never resends a call` / `acceptedOutputModes is always empty` 正式库 0；与旧 A2A 通用 contextId 语义重叠约 20%。**提升层**：工作流（多轮上下文与重试语义）／工具（文件上传接收）／可复用 Skill（外部 A2A 服务端入参检查表）。触发词：A2A message:send parts、text/plain first even empty、base64 raw 5 files、defaultInputModes、contextId Chatflow second turn、Dify sends no history、messageId new every call、Cancel and retry、acceptedOutputModes empty。

## r1602B-6 · Dify 收外部 A2A Agent 结果的验收与轮询：只认 completed Task artifacts 或 Message parts、默认必填 `text`、`GET tasks/{id}` 约 5 秒一次且返回裸 Task；取消确认 30 秒、不能停回 501（来源：Dify docs 2026-12-25 r1602-B 实拉 `https://docs.dify.ai/en/cloud/use-dify/build/new-agent/prepare-external-agents.md` 19,420B `8c414890b04d` + `https://docs.dify.ai/en/cloud/use-dify/build/new-agent/a2a-endpoint-example.md` 25,488B `943673d1cf37`；逐串命中 `Reply with a Message when the answer is ready within 30 seconds, or with a Task when it takes longer` / `An HTTP 2xx response with a JSON body (application/a2a+json or application/json), within 30 seconds` / `Dify reads the result from the artifacts of a completed Task, or from the parts of a Message` / `Every Agent node that uses your agent starts with one required output, text` / `When the result holds a JSON object, its text parts are ignored` / `Required output text was not provided.` / `Checks come about every 5 seconds` / `without the "task" wrapper, and with the same id` / `Dify keeps checking for up to 30 seconds` / `Answer 501 if you can't stop the work` / `Dify reads a stream only when you close it or after 30 seconds`；与通用 A2A 协议条重叠约 20%，增量是 Dify 侧输出填充规则、错误面与轮询/取消时序）

- **★响应时限与外层包装**：答案 30 秒内就绪回 **`{"message": {…}}`**，更久回 **`{"task": {…}}`**；首次响应必须 **30 秒内 HTTP 2xx + JSON body**（`application/a2a+json` 或 `application/json`）。**结果只从 completed Task 的 artifacts 或 Message 的 parts 读取**；只写在 `status.message` 或 history 的答案不算——报 **`Required output text was not provided.`**。Message 必须 `role: ROLE_AGENT` 且带 `contextId`（用 Dify 传来的，或 Dify 没传时新建；与 Dify 传的不同则调用失败）。严格 A2A 1.0：schema 未定义字段（含 A2A 0.3 的 `kind`）被拒，没有 `messageId` 的 status message 也被拒。返回 `contextId` 才能让 Chatflow 会话继续。
- **★输出填充规则**：每个使用该 agent 的 Agent 节点默认有一个**必填输出 `text`**；不填它节点就失败，除非 builder 删除 `text`、关掉 Required 或设默认值。文本放 Text parts（多个 part 会拼接）；若结果是 JSON 对象，**它的 text parts 会被忽略，文字要放在 JSON 的 `text` 键下**。独立输出用 JSON 对象（`data` part，或 `mediaType: application/json` 的 text part），key 与声明输出同名，多余 key 丢弃，类型不符节点失败（设了默认值除外）；顶层数组或单值会使节点失败。声明输出时任务文本形如 `vendor_name (string)`，返回 `{"text": "...", "vendor_name": "Acme"}`。
- **★文件输出**：File parts，内容在 `raw` 或**可直接下载的 HTTPS URL（无 token、无重定向）**，带 `filename` 与 `mediaType`；只允许 PDF/TXT/Markdown/PNG/JPEG，最多 5 文件、文档 15MB/图 10MB/总计 30MB，其他类型或超限节点失败；节点没有 file output 也失败。返回多种文件时给每个 artifact 一个 `name`，文件会进入同名 file output；不命名则所有文件挤到节点唯一 file output，有多个 file output 的节点会失败。
- **★轮询与终态**：未完成任务用 **`GET tasks/{id}`** 查，约每 **5 秒**一次，直到终态或 wait limit / run time budget 耗尽；每次响应必须是**不带 `"task"` 外层包装的 Task 本体**且 `id` 相同。`SUBMITTED`/`WORKING` 继续查；`INPUT_REQUIRED`/`AUTH_REQUIRED` **继续查但不回答请求**；`COMPLETED` 读结果；`FAILED` → 节点失败 `The external task failed.`；`REJECTED` → `The external task rejected.`；`CANCELED` 节点失败（除非是 Cancel and retry 请求且有剩余重试）。Builder 只看得到 Dify 的消息、**看不到你的 status message**——失败原因要落日志或走 Traceability 上报。
- **★取消契约**：Dify 发 `POST tasks/{id}:cancel` body `{}`（触发于 wait limit 下 Request cancellation/Cancel and retry、有人停止 run 或停止测试）。**只有底层工作真的停了才确认**：在该次响应或后续轮询里返回 `TASK_STATE_CANCELED`；Dify 最多继续查 **30 秒**，等不到确认节点失败，Cancel and retry 也不再重发。停不了就回 **`501`**，Dify 立即结束等待且不重试。另外，**Dify 只在流关闭后或 30 秒后才读取 stream**，所以对 Dify 开流式没有收益；仅其他客户端需要时再开 `message:stream`。
- **判据**：服务端返回前用“completed Task artifacts 或 Message parts + 必填 text + JSON 对象规则 + contextId/ROLE_AGENT”逐项自检；异步任务把轮询接口做成裸 Task 同 id；取消别提前报 CANCELED、不能停就 501；测试超过 10 分钟改用 workflow 的 External time limits（Dify 测试最长等 10 分钟，且 Stop test 不会自动停止服务端正在跑的 Python 函数，见示例页）。
- **判重**：`Required output text was not provided.` / `without the "task" wrapper` / `Checks come about every 5 seconds` / `Answer 501 if you can't stop the work` / `Dify reads a stream only when you close it or after 30 seconds` 正式库 0；与旧通用 A2A 协议条重叠约 20%。**提升层**：工作流（异步结果验收与取消契约）／工具（外部 Agent 服务端实现）／可复用 Skill（A2A 输出验收清单）。触发词：completed Task artifacts、Message parts、required output text、JSON text key ignored text parts、artifact name file outputs、GET tasks id bare Task、TASK_STATE_REJECTED、cancel 30 seconds、501 cancellation、stream 30 seconds。

## r1602B-7 · Iteration 并行模式写同一 conversation variable 会互相覆盖，连 Append 也可能丢 items；要并行就改为 Iteration 之后用输出一次赋值（来源：Dify docs 2026-12-25 r1602-B 实拉 `https://docs.dify.ai/en/cloud/use-dify/nodes/iteration.md` 6,710B `ad286a5c0de8`；逐串命中 `When iterations write the same conversation variable, turn off Parallel Mode` / `Iterations running at the same time overwrite each other's changes, so an Append can lose items` / `To keep Parallel Mode, assign the variable once after the Iteration node instead, from its output`；与 r1130A 变量分层/跨迭代会话变量、r1032A Iteration 并行上限 10 重叠合计约 25%，增量是并发写同一会话变量的丢更新与改法）

- **★并行写同一 conversation variable = 丢更新**：同时运行的 iteration 会**互相覆盖对方的修改**，因此即使是 **Append（追加）也可能丢 items**。不是“加锁”能解决的应用层配置，官方给的处置是：**关闭 Parallel Mode**，或保留并行但**不要在每个 iteration 内赋值，改为在 Iteration 节点之后用它的输出一次性赋值**。
- **判据**：画布里 Iteration 开了 Parallel Mode，里面任何 Variable Assigner 指向 conversation variable 都要审计；把累计写操作（尤其 Append）上移到循环后聚合一次。此前 r1130A 的“跨迭代引用可以把变量赋给 conversation variable 再全局引用”只适用于顺序迭代，**与并行模式冲突**，不能照搬。
- **判重**：`conversation variable` 旧条 4 处（r1130A 变量分层/跨轮持久、记忆模式）均未提并行覆盖；`Append can lose items` 0；重叠约 25%。**提升层**：工作流（并行聚合写回模式）／可复用 Skill（并发丢更新检查）。触发词：Iteration Parallel Mode、conversation variable overwrite、Append lose items、assign once after Iteration node、并发丢更新。

## r1602B-8 · User Input 的 Hidden & Pre-Filled 不是秘密：值走 URL query 可见于地址栏/浏览历史/网络流量；与 Required 互斥、文件字段不支持、可设默认回退值、Preview 仍显示（来源：Dify docs 2026-12-25 r1602-B 实拉 `https://docs.dify.ai/en/cloud/use-dify/nodes/user-input.md` 9,034B `98f45a6c6e79`；逐串命中 `Hidden fields are not secret` / `Values travel in the URL query string and are visible in the browser address bar, browser history, and network traffic` / `For credentials and API keys, use Environment Variables instead` / `Single File and File List fields do not support this feature` / `uncheck Required if it's checked. These two options are mutually exclusive` / `set a default value as a fallback when no value is pre-filled at runtime` / `Hidden fields still appear in the Preview panel so you can test the flow without publishing`；与 r1030B 的 Hidden & Pre-Filled 基本用法、r1602A-5 的嵌入 inputs GZIP/发布后嵌入重叠合计约 30%，增量在 not secret 泄露面、Required 互斥、文件类型限制、默认回退与 Preview 可见）

- **★隐藏 ≠ 保密**：Hidden fields **are not secret**。值通过 **URL query string** 传递，会出现在**浏览器地址栏、浏览历史与网络流量**中；**凭证/API Key 不要放隐藏字段，改放 Environment Variables**。隐藏字段适合的是产品 ID、租户 ID 等“已知但不敏感”的上下文。
- **★启用前置与能力边界**：开启 Hidden & Pre-Filled 前必须先取消 **Required**（两者互斥）；可同时设一个 **default value**，在运行时没有预填时兜底；**Single File / File List 字段不支持**该功能。隐藏字段在 **Preview 面板仍会显示**，所以不发布也能先测试流程；正式预填前需先 **Publish your app**，再通过分享链接 / Access Point / 嵌入 snippet 预填（访客动态值仍走 `window.difyChatbotConfig.inputs`，传输编码见 r1602A-5）。
- **判据**：给隐藏字段做安全分级——任何一旦泄露会造成越权/计费的 token 一律移出；需要“用户必须填”的字段不能隐藏，想隐藏就得接受可缺省并配默认值；文件类输入无法隐藏预填，改为让用户在文件字段上传或从上游传入；测试时在 Preview 能看到该字段不代表线上访客能看到。
- **判重**：`Hidden fields are not secret` / `browser address bar, browser history, and network traffic` / `These two options are mutually exclusive` / `Single File and File List fields do not support` 正式库 0；与 r1030B（隐藏预填可用）、r1602A-5（embed inputs GZIP/URL query）重叠约 30%，增量是安全边界与类型/默认值/Preview 约束。**提升层**：安全边界（输入面泄露）／工具（Dify User Input 配置）／工作流（预填降级路径）。触发词：Hidden & Pre-Filled not secret、URL query string、browser history、Environment Variables、Required mutually exclusive、Single File File List unsupported、default fallback、Preview panel。

## r1602C-4 · Knowledge Pipeline 用户输入表单：入口私有 vs 全局两层、7 种字段、Test Run 单文件、发布后可存可复用模板（来源：Dify docs 2026-12-25 r1602-C 实拉 https://docs.dify.ai/en/cloud/use-dify/knowledge/knowledge-pipeline/knowledge-pipeline-orchestration.md 30,291B / a74b21b96995 + https://docs.dify.ai/en/cloud/use-dify/knowledge/knowledge-pipeline/publish-knowledge-pipeline.md 2,228B / 2cc3acffe1bc；逐串命中 `Unique Inputs for Each Entrance` / `Global Inputs for All Entrances` / `maximum length 256 characters` / `Fixed options preset by the orchestrator` / `only one file upload is allowed per test run` / `Publish as a Knowledge Pipeline` / `available on Professional and Team`）

- **两种创建入口**：Pipeline Orchestration Interface 的 Input field，或选节点后在右侧 Node Parameter Panel 点 `+ Create user input`；节点里新建的字段也会收集进 Input Field。
- **★作用域两层**：
  - **Unique Inputs for Each Entrance**：挂在某个数据源右侧 `+`；只能被该数据源及其下游节点引用；**用户只有选了这个数据源才需要填**（例：不同数据源各自的 URL）。
  - **Global Inputs for All Entrances**：所有节点都能引用；**无论用户选哪个数据源都要填**（适合通用处理参数：分隔符、最大分块长度、文档处理配置等）。

  → 判据：**按"换数据源要不要改"分**——每个源不同的 URL/凭证/路径放 Unique，跨源通用的清洗/分块参数放 Global；放反的结果是切到 Notion 还被迫填文件上传参数，或某个源拿不到自己的 URL。
- **7 种字段与硬限制**：Text（短文本，**最大 256 字符**）、Paragraph（长文本）、Select（编排者预置固定选项，**用户不能自定义**）、Boolean（仅 true/false）、Number（只收数字）、Single（单文件，支持文档/图片/音频等）、File List（批量多文件，支持文档/图片/音频等）。字段配置：Variable Name（内部标识，常用英文下划线如 `user_email`）、Display Name、类型特有设置（如文本最大长度）、Default Value、Placeholder、Tooltip、可选校验（如邮箱格式）。→ 判据：>256 字符的说明/规则必须用 Paragraph；要求用户按固定枚举选就用 Select（不能当自由输入）；多文件用 File List，不要让用户在一个 Single 里塞多个。
- **表单预览可拖拽分组；出现感叹号 = 移动后引用失效**。→ 判据：看到感叹号先修引用再发布，不要当作装饰。
- **命名与默认值**：新建知识库默认名 `Untitled + number`、权限 `Only me`、图标橙色书本；从 DSL 导入沿用保存的图标；Description 留空 Dify 用默认检索策略。
- **测试与发布门**：Test Run 前可点右上 checklist 查缺失配置；**每次测试运行只允许上传 1 个文件**（`only one file upload is allowed per test run`）；测试中可看 History Logs 与 Variable Inspector 逐节点核对输入输出。发布后能选 Add Documents、Access API，以及可选的 **Publish as a Knowledge Pipeline**：存为可复用模板并出现在 Customized 区，**仅 Professional 与 Team**。发布后 chunk structure 不可改（旧 r543B 已覆盖）。

  → 判据：**测试样本只能单文件，意味着多文件/批次路径在发布前无法全真跑**——用 1 个最有代表性的文件验证解析、分块与参数，发布后先用少量文档试跑再放量；发布前把 chunk structure 定死。想复用同一套流水线给别的知识库，需要 Pro/Team 的 `Publish as a Knowledge Pipeline` 模板；Sandbox 无此功能（文档标注仅 Professional/Team）。
- **提升层**：工作流（表单作用域、测试-发布顺序）／可复用 Skill（知识流水线模板复用）。
- 触发词：Unique Inputs for Each Entrance、Global Inputs for All Entrances、7 种输入字段、Text 256 字符、Select fixed options、File List、感叹号引用失效、only one file upload per test run、Publish as a Knowledge Pipeline、Customized、Professional Team。

## r1602C-6 · Dify 2026-12 套餐额度表：Sandbox 500 次/月 + 50 次/分、Professional 300 次/分、Team 600 次/分；12-17 前建的 Sandbox 2027-01-01 才受限（来源：Dify docs 2026-12-25 r1602-C 实拉 https://docs.dify.ai/en/cloud/use-dify/workspace/app-run-limits.md，3,137B / 1efa4f2929fa；逐串命中 `| App runs per month | 500 | Unlimited | Unlimited |` / `50 | 300 | 600` / `created before December 17, 2026 get the monthly limit starting January 1, 2027` / `Settings > Billing`）

- **额度矩阵**：App runs per month——Sandbox **500**，Professional **Unlimited**，Team **Unlimited**；App requests per minute——Sandbox **50**，Professional **300**，Team **600**。每个 app 启动一次运行同时计入这两条，且整个工作区所有 app 共享。剩余月度次数看 `Settings > Billing` 的 App Runs。（计量口径/免计入口/429 两因见 r1551B-2，不重复。）
- **宽限日期**：**2026-12-17 之前创建的 Sandbox 工作区，月度限额自 2027-01-01 起生效**（不是立刻）。→ 判据：按文档宽限表述，老 Sandbox 在 2027-01-01 前不受该月度限额，但要提前按 2027 起每月 500 次规划；新 Sandbox 已直接 500/月。
- **选型账**：Sandbox 500 次/月 ≈ 16 次/天，调试尽量走不计数的单节点测试与未发布草稿 CLI；分钟闸 50 → Pro 300（6 倍）→ Team 600（12 倍），并发稍高就撞 50/分，先错峰再升级。
- **提升层**：工具（套餐额度与账单页）／工作流（预算与错峰）。
- 触发词：App runs per month 500、Unlimited、requests per minute 50 300 600、Sandbox 500/月、2026-12-17 前创建、2027-01-01、Settings Billing App Runs。

## r1603A-1 · 新 Agent 节点三形态与副本边界：中心 Agent 更新自动传导、Make a copy/导入会脱离成一次性副本、同 Agent 两节点各自独立沙箱（来源：Dify docs 2026-12-25 r1603-A 实拉 `https://docs.dify.ai/en/cloud/use-dify/nodes/agent.md` 22,035B `8d7d98ed3558`；逐串命中 `when a published agent already does the job` / `built on this node for a job only this step needs` / `Two nodes that invite the same agent` / `each invited agent in it becomes a one-time copy`）
- **★新 Agent 节点有三种来源，不是同一种对象**：① 邀请已发布的 **Agent from Agents**（保存的能力随中心走，节点只填 task；中心发布更新后所有引用工作流都拿到新能力）；② 在本节点从零建的 **one-time agent**（可 Save to Agents 提升为可复用）；③ 已连接的 **external agent**（在 Agent 运行，Dify 只发 task/收结果）。
- **★复制/迁移会改变对象身份**：在节点点 **Make a copy** 后从受邀 Agent 变成一次性副本，不再跟原 Agent 更新；**导入工作流时其中的 invited agent 一律变成 one-time copy**。判据：需要团队统一升级的共享 Agent 要重新从 Agents 邀请，别把副本当同步渠道。
- **★同 Agent 不等于共享工作区**：两个节点邀请同一个 Agent 也各自在独立 sandbox 里启动，A 写的文件/装的工具不会带给 B；要跨节点传结果必须声明 outputs 再由下游引用。
- **判重**：旧库 `invited agent` / `one-time agent` / `Make a copy`（Dify 语义）/ `each invited agent in it becomes a one-time copy` 均 0；与既有 Agent 基础概念（工作流里跑 Agent）重叠约 25%，增量是来源形态、复制/导入身份变化与沙箱隔离。**提升层**：工作流（Agent 复用与迁移）／工具（Dify Agent 节点）。触发词：Invite an Agent、one-time agent、Make a copy、Save to Agents、import workflow turns invited agent into one-time copy、independent sandbox。

## r1603A-2 · 新 Agent 节点任务变量的三个硬边界：text 4,000 字符、number/object/array 2,000、系统/环境/会话变量不能直接传（来源：同上 `nodes/agent.md` 22,035B `8d7d98ed3558`；逐串命中 `Text variables you pull in are truncated at 4,000 characters` / `numbers, objects, and arrays at 2,000` / `The task can't pass system, environment, or conversation variables` / `use a vision-capable model`）
- **★截断按类型分档**：任务里用 `/` 引用的 text 变量超过 **4,000 字符**截断，number/object/array 超过 **2,000** 截断。长文不要硬塞变量，**改为传文件**——agent 会在 sandbox 里读整份文件；要识图则必须选视觉模型。
- **★系统/环境/会话变量不能直接进 task**：`sys.user_id`、env、conversation variable 等不是 task 的可用变量；先在前面加 **Template 节点**把它们输出成普通变量，再在 Agent task 里引用。Chatflow 每个用户消息与附件本来就会送达 agent，不必再手写变量。
- **判据**：Agent 输出一长就丢结尾，先查是不是 4,000/2,000 截断；需要传整份文档就走文件通道；需要 user_id 之类就用 Template 中转。
- **判重**：全库 `truncated at 4,000 characters` / `numbers, objects, and arrays at 2,000` / `system, environment, or conversation variables` 均 0；与旧 Agent 节点一般参数条重叠约 15%，增量是新 Agent task 的类型分档截断与 Template 中转。**提升层**：工作流（任务入参契约）／工具（文件通道与视觉模型）。触发词：Agent task 4,000 characters、2,000 object array、Template node first、pass as a file、vision-capable model。

## r1603A-7 · Chatflow 里 Agent 会话默认续接、两个节点各存各的；改 Agent 要重发 Chatflow 且会清空旧历史/文件，Preview 要 Restart（来源：同上 `nodes/agent.md` 22,035B `8d7d98ed3558`；逐串命中 `Two Agent nodes in the same Chatflow keep separate sessions` / `Publishing also clears the agent` / `click Restart to start a new conversation`）
- **★同一 Agent 节点默认续接会话**：跨轮保留历史与它处理过的文件，适合多轮追问；**同一 Chatflow 里两个 Agent 节点仍各是独立 session**。若每条用户消息应独立处理，关掉 **Continue agent session**，agent 每轮从零开始、不带上轮历史/文件。
- **★改 Agent 的生效与清历史绑定在一次发布上**：在 Agents 或节点上更新 Agent 后，进行中的对话要**等 Chatflow 重新发布**才采用新版本；而**发布同时会清掉这些会话里 Agent 的旧历史与文件**。Preview 不随发布更新其会话 setup，想验证改动必须点 **Restart** 开新会话。
- **判据**：调完 Agent 在 Preview 没变化先 Restart；把「发布后会丢会话文件」当作回归风险；同一 Chatflow 不要把两个 Agent 节点当共享记忆。
- **判重**：全库 `Two Agent nodes in the same Chatflow keep separate sessions` / `Publishing also clears the agent` / `Continue agent session` 均 0；与普通聊天会话记忆条重叠约 20%，增量是发布清历史/文件、Preview 不刷新和双节点隔离。**提升层**：工作流（会话生命周期）／工具（发布与 Preview 行为）。触发词：Continue agent session、two Agent nodes separate sessions、publish clears history and files、Preview Restart。


## r1603B-2 · Dify 自定义端点只有两种扩展、POST JSON 带 Bearer、保存时 `ping`→`pong` 才通过；本地服务需公网入口（来源：Dify docs 2026-12-25 r1603-B 实拉 `https://docs.dify.ai/en/cloud/use-dify/workspace/api-extension/api-extension.md` 8,866B `182e882c9269`；逐串命中 `moderation` / `external_data_tool` / `"Authorization"` / `Bearer` / `"point": "ping"` / `"result": "pong"`）
- **★可扩展的只有两类**：`moderation`（敏感内容审核）与 `external_data_tool`（外部数据工具），没有通用任意 API 字段。对接前先选类型，不要自定义 `point`。
- **★协议固定为 `POST {endpoint}` JSON**：header `Content-Type: application/json`、`Authorization: Bearer {api_key}`；body `{"point": "<扩展点>", "params": {...}}`；服务端必须校验 api_key。返回体按模块扩展点各自约定。
- **★配置时自带连通性握手**：Dify 添加自定义端点时会发 `{"point":"ping"}`（同样带 Bearer），端点必须回 `{"result":"pong"}` 才算保存成功；Ping 不通先查鉴权、路径和网络，而不是业务逻辑。Dify 云端访问不到内网服务，本地调试要先经公网隧道（文档给 ngrok 示例）。
- **判重**：全库 `point=ping` / `result=pong` 0 命中，`app.external_data_tool.query` 仅 r271A 一句概述；与旧条重叠约 20%，增量是唯一两类扩展、Bing/Bearer 握手契约与内网隧道约束。
- **提升层**：工具（Dify 自定义端点协议）／工作流（外部扩展接入手顺）。触发词：Dify custom endpoint、moderation only、external_data_tool、Authorization Bearer、point ping result pong、ngrok localhost。

## r1603B-3 · 外部数据工具查询契约：`tool_variable` 标识调用来源、`query` 非会话为 null、`result` 必须是字符串（来源：Dify docs 2026-12-25 r1603-B 实拉 `https://docs.dify.ai/en/cloud/use-dify/workspace/api-extension/external-data-tool-api-extension.md` 2,575B `8a2be2859ada`；逐串命中 `tool_variable` / `indicates the source` / `string | null` / `"result": string`）
- **★请求字段有明确分工**：`point` 固定 `app.external_data_tool.query`；`params.app_id` 是应用 ID；`params.tool_variable` 是**外部数据工具变量名**（表示本次调用来自哪个工具变量，多数据源时据此路由）；`inputs` 是终端用户变量键值；`query` 是会话应用的当前用户输入，非会话应用为 `null`。
- **★响应只认字符串 result**：返回 `{"result": string}`，把取到的外部内容拼成字符串，后续由 Dify 拼进 prompt；不要返回对象/数组冒充 `result`，也不要用其他 key 名。
- **判据**：一个端点接多个数据源时按 `tool_variable` 分派；非会话应用不要假设 `query` 有值；需要结构化结果时先在服务端序列化进字符串并在 prompt 里约定格式。
- **判重**：`tool_variable` / `"result": string` / `string | null` 在 `wb-execute-discipline` 旧条 0 命中（仅 r271A 提到点了一句外部工具）；与 B2 协议重叠约 35%（B2 管接入握手、本条管查询载荷），增量是工具变量路由与 result 字符串契约。
- **提升层**：工具（外部数据工具契约）／可复用 Skill（扩展服务端校验）。触发词：app.external_data_tool.query、tool_variable、query null non-chat、result string。

## r1603B-4 · Cloudflare Workers 部署自定义端点：TOKEN 用环境变量且 wrangler.toml 不入库、endpoint 别漏路径、BearerAuth+zod 白名单、dev/tail 排障（来源：Dify docs 2026-12-25 r1603-B 实拉 `https://docs.dify.ai/en/cloud/use-dify/workspace/api-extension/cloudflare-worker.md` 5,470B `13ebca5cc019`；逐串命中 `do not commit wrangler.toml` / `not to omit the` / `c.env.TOKEN` / `z.union` / `npm run dev` / `wrangler tail`）
- **★密钥管理**：示例仓 `crazywoola/dify-extension-workers`；`TOKEN` 写在 `wrangler.toml` 的 `[vars]` 后由 `c.env.TOKEN` 读取，**不要把 `wrangler.toml` 提交到仓库**（放 `.gitignore`/用 Workers secret）；Dify 端点里填的 token 要和它一致。
- **★填地址不能漏路径**：部署后得到的是公网 base URL，但 Dify 的 API Endpoint 必须包含 `src/index.ts` 中定义的具体路径（如 `/`），漏路径握手不会通。本地验证用 `npm install && npm run dev`（wrangler 起 localhost），线上日志用 `wrangler tail`。
- **★入口做两道校验**：`hono/bearer-auth` 用 `c.env.TOKEN` 验 Bearer；`zod` + `@hono/zod-validator` 用 `z.union` 把 `point` 限定为合法扩展点（ping/app.external_data_tool.query 等）再 `c.req.valid("json")` 取参数，防止未定义 point 落入任意分支；示例还给出 `GET /` 暴露 OpenAPI schema 的做法。
- **判据**：部署前查三件事——secret 没入库、endpoint 带路径、point 是白名单枚举；线上排障先 `wrangler tail`，别靠猜测。
- **判重**：`wrangler tail`、`do not commit wrangler.toml`、`c.env.TOKEN` 全库 0；与前两条（协议/工具载荷）重叠约 25%，本条为部署安全与排障层。
- **提升层**：工具（Serverless 扩展部署）／可复用 Skill（公网 webhook 安全清单）。触发词：dify-extension-workers、wrangler.toml not commit、c.env.TOKEN、not omit endpoint path、wrangler tail。


## r1603C-1 · Agent Knowledge Retrieval 命中的知识库图片到下游只剩文本：caption / alt text / OCR 文本，原图文件不传递（来源：Dify docs 2026-12-25 r1603-C 实拉 `https://docs.dify.ai/en/cloud/use-dify/nodes/knowledge-retrieval-v2.md` 6,193B `25e83929ced6`；逐串命中 `Images found in the knowledge base reach later nodes only as text` / `their caption, alt text, or the text read from them` / `The image files themselves aren't passed on`）
- **★检索返回值是“文本化结果”，不是原图**：从知识库图片命中的内容给后续 LLM 节点的只有 caption、alt text 或从中读出的文字（OCR），**图片文件本身不往下传**。因此“图里写了什么”下游还能答，“把这张图发到群里/再喂给视觉模型细看”做不到。
- **判据**：需要真正图片文件的下游（发图/视觉复核/归档）必须另走用户上传变量或文件/图片节点，不能把 Knowledge Retrieval 的 `result` 当图片引用；下游也没有图片附件可拿。
- **判重**：旧 r1173C 已落查询文本 16,000 字符、最多 4 图/10MB/32MB、10 库、任一库失败即停、合并 rerank、纯图不 rerank；本条仅补“返回内容降级为文本、原图不传递”，`caption, alt text` / `image files themselves` 全库 0，重叠 <20%。
- **提升层**：工具（节点输出契约）／工作流（图文链路设计）。触发词：Knowledge Retrieval images only text、caption alt text、image files not passed on、原图不传递。

## r1604A-1 · Answer 节点流式按模板变量出现顺序截断：先停在第一个未解析变量，Loop/非并行 Iteration 每轮都流（来源：Dify docs 2026-12-25 r1604-A 实拉 `https://docs.dify.ai/en/cloud/use-dify/nodes/answer.md` 4,502B `b8968b5a8a3a`；逐串命中 `outputs all content up to the first unresolved variable` / `Variable Order Matters` / `The sequence of variables in your Answer node determines streaming behavior, not the execution order of upstream nodes` / `Inside a Loop, or an Iteration with Parallel Mode off, an Answer node streams in every round`）
- **★流式先吐到哪里由模板里的变量顺序决定**：Answer 会先输出到**第一个未解析变量**之前的所有内容，然后停等该变量解析。上游即使按 `Node A -> Node B` 执行，模板写成 `{{A}}` 再 `{{B}}`，A 一就绪就先流；写成 `{{B}}` 再 `{{A}}`，就要等 B 完成才吐出第一个字。
- **★循环里也会每轮流**：Answer 位于 Loop 或关闭 Parallel Mode 的 Iteration 中时，每一轮都按普通位置一样流式输出，不是攒到循环结束一次性给。多 Answer 节点可在流程不同阶段分别投递内容。
- **判据**：想降低首字等待，把先就绪的轻量变量排前面、慢节点/重节点排后面，别按上游自然执行顺序随手写模板；运行时若要整段等齐再输出，就把所有变量放在最先需要等待的那个之后或接受延迟。Answer 只用于 Chatflow，Workflow 用 End。
- **判重**：全库 `first unresolved variable` / `Variable Order Matters` / `streams content progressively` 0 命中；既有 r1112A 只记 Answer 做槽位回填，本条补流式规则与循环输出，重叠 <20%。
- **提升层**：工作流（流式输出编排）／工具（Answer 节点契约）。触发词：Answer node streaming、first unresolved variable、Variable Order Matters、Loop iteration streams every round。

## r1605B-2 · Dify 聊天挂件 `difyChatbotConfig` 的非 inputs 字段：containerProps / 拖拽 / systemVariables / userVariables / 环境开关（来源：Dify docs 2026-12-25 r1605-B 实拉 `https://docs.dify.ai/en/cloud/use-dify/publish/webapp/embedding-in-websites.md` 9,321B `3f644e274393`；逐串命中 `dragAxis` / `containerProps` / `systemVariables` / `userVariables` / `avatar_url` / `isDev`）
- **★与 r1602A-5 的边界**：r1602A-5 只讲 `inputs` 的 GZIP+base64 编码与 text-input/paragraph/number/options 四类语义；本条不重复 inputs，只补同对象的其他字段。
- **★必填与运行环境**：`token` 必填（Dify 应用 Access Point → Web App 卡片 → Embed Into Site 取）；`isDev` 控制开发/生产，`baseUrl` 随 isDev 自动设置（示例 `https://udify.app`）。
- **★视觉容器**：`containerProps` 支持对象形式 `style`（如 right/bottom、backgroundColor、width/height、borderRadius），也接受字符串形式 `style: 'background-color: #ABCDEF; width: 60px;'`；`className` 挂自定义类。
- **★交互与变量**：`draggable` 布尔开关按钮可拖动，`dragAxis` 取 `x` / `y` / `both`；`systemVariables.user_id` / `conversation_id` 用于跟踪，`userVariables.avatar_url` / `name` 传用户画像。
- **★加载与生效前提**：config 必须在 embed script 之前加载；应用必须已发布；改配置后要 republish 才会在内嵌版本生效（所有嵌入方式共享同一份已发布配置）。
- **判据**：要让挂件可拖或改位置先配 `draggable` + `dragAxis`（只用 CSS 变量改 right/bottom 也可）；传用户身份时 `user_id` 与 `avatar_url` 放对字段，别混进 inputs。
- **判重**：`dragAxis` / `containerProps` / `systemVariables` / `userVariables` / `avatar_url` / `isDev` 全库 0；`difyChatbotConfig` 旧 2 处均只覆盖 `inputs`，本条重叠 <20%。
- **提升层**：工具（Dify 挂件配置契约）／工作流（嵌入联调）。触发词：difyChatbotConfig、containerProps style string、dragAxis both、systemVariables user_id、userVariables avatar_url、embed token。

## r1605C-2 · Dify Knowledge Pipeline DSL 导入导出与 Customized 模板：与 workflow DSL 同 YAML 标准，五块内容（来源：Dify docs 2026-12-25 r1605-C 实拉 `https://docs.dify.ai/en/cloud/use-dify/knowledge/knowledge-pipeline/create-knowledge-pipeline.md` 5,998B `80777c478517`；逐串命中 `Import from a DSL File` / `knowledge pipeline uses the same YAML format standard` / `Local files, websites, online documents, online drive, web crawler` / `Customized templates are user-created and published knowledge pipeline` / `export the DSL`）
- **★导入入口在页面左下角**：`Import from a DSL File`，用之前导出的 knowledge pipeline 快速复用配置，再按新场景改。
- **★DSL 五块内容**：Data Sources（Local files / websites / online documents / online drive / web crawler）、Data Processing（document extraction、content chunking、cleaning strategies）、Knowledge Configuration（indexing methods、retrieval settings、storage parameters）、Node Orchestration（节点编排与顺序）、User Input Form（自定义参数字段，若配置了）。knowledge pipeline 与 workflow 共用同一套 YAML DSL 标准。
- **★两类模板与 Customized**：Built-in Pipeline 是官方预配置模板；Customized 是**用户创建并发布**的 knowledge pipeline，可选用作起点、导出 DSL、查看详细信息；模板卡 `More` 可编辑 pipeline 信息、导出 pipeline 或删除模板。两种模板卡都显示知识库名称、描述、标签（含 chunk structure），`Details` 弹窗预览编排结构、pipeline 描述、chunk structure。
- **判据**：要把一条调好的建库流程复用到另一工作区/给别人，直接导出 DSL（或先发布为 Customized 模板）再 `Import from a DSL File`；改模板不影响已落库数据，先确认再删。
- **判重**：全库 `Import from a DSL File` / `Customized templates are user-created and published knowledge pipeline` / `knowledge pipeline uses the same YAML format standard` / `export the DSL` 0 命中；与 r1605A-2 只讲五个内置模板的预设组合不重叠；r1602C-4 的 Publish as Knowledge Pipeline 是发布知识点，本条是 DSL 导入导出与模板管理。重叠 <15%。
- **提升层**：工具（Knowledge Pipeline DSL 契约）／工作流（跨环境迁移与模板复用）。触发词：Import from a DSL File、knowledge pipeline DSL YAML、Data Sources online drive web crawler、Customized template export DSL、template More delete。

## r1605C-3 · Dify 聊天挂件样式定制与 iframe 响应式：CSS 变量默认值、特指度覆盖、padding-bottom:75% 容器与排障清单（来源：Dify docs 2026-12-25 r1605-C 实拉 `https://docs.dify.ai/en/cloud/use-dify/publish/webapp/embedding-in-websites.md` 9,321B `3f644e274393`；逐串命中 `--dify-chatbot-bubble-button-bg-color` / `--dify-chatbot-bubble-button-width` / `--dify-chatbot-bubble-button-border-radius` / `dify-chatbot-bubble-button-custom` / `Apply these methods based on CSS specificity` / `padding-bottom: 75%` / `Check that configuration loads before the embed script`）
- **★CSS 变量在 `#dify-chatbot-bubble-button` 上覆盖**：`--dify-chatbot-bubble-button-bottom`（默认 `1rem`）、`right`（`1rem`）、`left`（`unset`）、`top`（`unset`）、`bg-color`（`#155EEF`）、`width`/`height`（`50px`）、`border-radius`（`25px`）、`box-shadow`（`rgba(0, 0, 0, 0.2) 0px 4px 8px 0px`）、`hover-transform`（`scale(1.1)`）。例：`#dify-chatbot-bubble-button { --dify-chatbot-bubble-button-bg-color: #ABCDEF; }`。
- **★两条覆盖路径按 CSS specificity 择优**：CSS 变量，或 `containerProps`（对象/字符串 style、`className` 可加 `dify-chatbot-bubble-button-custom my-custom-class`）；两者冲突时按特指度决定，样式不生效先查哪条优先级更高。
- **★iframe 响应式**：外层 `div` 用 `position: relative; width: 100%; height: 0; padding-bottom: 75%`（4:3 占位），内部 iframe `position:absolute; top:0; left:0; width:100%; height:100%`；普通嵌入直接设 width/height 与 border/border-radius。
- **★排障四项**：链件不出现→核对 token 与 Embed Into Site 一致、**config 先于 embed script 加载**、看浏览器 console；iframe 不加载→核对 URL token、CSP 允许 iframe、站点与 Dify 都用 HTTPS；任何嵌入前应用必须已发布，改配置后要 republish。
- **判重**：上述 CSS 变量名、`dify-chatbot-bubble-button-custom`、`padding-bottom: 75%`、`Apply these methods based on CSS specificity` 全库 0；与 r1605B-2 重叠在 `containerProps` 与加载/发布前提（B2 讲对象字段，本条讲样式定制与 iframe 响应式及排障），重叠约 30%，保留增量。
- **提升层**：工具（Dify 挂件 CSS 契约）／工作流（嵌入样式与 iframe 排障）。触发词：--dify-chatbot-bubble-button-bg-color、dify-chatbot-bubble-button-custom、CSS specificity、iframe padding-bottom 75%、CSP iframe、republish。

## r1606B-1 · 多个 LLM 节点共用同一模型：在 Environment Variables 建 LLM 类型变量，节点 Model 切 variable mode 绑定（来源：Dify docs 2026-12-25 r1606-B 实拉 `https://docs.dify.ai/en/cloud/use-dify/nodes/llm.md` 8,739B `f4b6bb3c760e`；逐串命中 `When several LLM nodes should run on the same model, store the model selection in an environment variable instead of configuring each node separately.` / `Editing the variable, such as pointing it at a different model, updates every node bound to it.` / `choose a model with its parameters.` / `to variable mode` / `The variable carries the provider, model, and model parameters; prompts and other settings stay with each node.`）
- **★做法**：打开 **Environment Variables** 面板 → 新增一个 **LLM 类型**变量 → 在变量里选好模型及其参数（provider/model/参数打包进变量）。
- **★绑定**：每个要共用该模型的 LLM 节点，把 **Model** 字段切到 **variable mode**，选中刚才的变量。节点只保留 prompt 与其他设置，不再各自配模型。
- **★改一处全生效**：编辑该变量（例如换成另一个模型）会同步更新所有绑定它的节点；模型名、provider、模型参数跟随变量走，prompt 不会跟着变。
- **判据**：多个节点要一起换模型/统一参数时用共享 LLM 变量，避免逐节点改漏；只影响模型选择，不要把 prompt 或节点级参数塞进变量期待同步。
- **判重**：`LLM` 类型变量 + `variable mode` 绑定串全库 0；与 r1602B-8（Hidden 非机密、凭证放 Environment Variables）只共用环境变量入口、语义不同，重叠 <15%。**提升层**：工具（Dify LLM 配置复用）／工作流（多节点统一换模型）。触发词：Share a Model Configuration、LLM type environment variable、Model variable mode、provider model parameters、updates every node bound。

## r1606B-2 · Dify Go to Anything 与画布快捷键：⌘/Ctrl+K 在文本框内不响应，@ 搜实体 / 命令，V/H/C 等画布操作（来源：Dify docs 2026-12-25 r1606-B 实拉 `https://docs.dify.ai/en/cloud/use-dify/build/goto-anything.md` 2,558B `69a17a107486` + `shortcut-key.md` 2,322B `8cb9590e18ec`；逐串命中 `or click the search button at the top of the sidebar.` / `The shortcut doesn't respond while your cursor is in a text field, such as a prompt box or a code editor.` / `Click outside the field first.` / `search nodes on the open canvas` / `describe an app and Dify builds it as a Workflow or Chatflow` / `to let the AI decide` / `only when one is open` / `Pointer mode (select)` / `Hand mode (pan)` / `Comment mode` / `Highlight the selected node's variable connections` / `Organize nodes` / `Zoom to fit` / `Test run`）
- **★打开方式与失效场景**：macOS `⌘+K`、Windows/Linux `Ctrl+K`，或点侧栏顶部的搜索按钮；**光标在 prompt box / code editor 等文本框内时快捷键不响应**，先点文本框外再按。
- **★`@` 搜实体**：`@app` 搜应用；`@knowledge` / `@kb` 搜知识库；`@plugin` 搜 Marketplace 集成；`@agents` 搜 Agent；`@node` 只搜**当前打开画布**的节点（Workflow 与 Knowledge Pipeline 均可用）。方向键选、Enter 打开。
- **★`/` 跑命令**：`/create` / `/new` 描述应用由 Dify 生成 Workflow 或 Chatflow（自己选类型或 Auto 让 AI 决定）；`/refine` / `/improve` 对**当前打开的** Workflow/Chatflow 应用修改；`/go` 跳主栏目；`/docs`、`/discord`、`/models`、`/account`、`/theme`、`/language` / `/lang`。
- **★画布键**：`V` 指针（选择）、`H` 手型（平移）、`C` 评论；按住 `Shift` 高亮选中节点的变量连线；`Ctrl/Cmd+O` 整理节点（Organize nodes）；`Ctrl/Cmd+1` 适应画布、`Shift+1` 100%、`Shift+5` 50%、`Ctrl/Cmd+=` / `Ctrl/Cmd+-` 放大缩小；`Alt/Option+R` Test run；`Ctrl/Cmd+D` Duplicate；`Ctrl/Cmd+Z` 撤销、`Ctrl/Cmd+Y` 或 `Ctrl/Cmd+Shift+Z` 重做。
- **判据**：快捷键无反应先看焦点是否在输入框；长画布用 `@node` 跳节点；`/refine` 只有画布已打开时才可用；常用 `Shift` 查变量连线、`Ctrl/Cmd+O` 整理布局。
- **判重**：`Go to Anything` / `Ctrl + K` / `@knowledge` / `Comment mode` / `Organize nodes` / `Zoom to fit` 旧正文 0；与 Dify 其它界面说明无重叠（<15%）。**提升层**：工具（Dify 控制台快捷操作）／工作流（复杂画布编辑效率）。触发词：Go to Anything、Ctrl K、@node open canvas、/create Auto、/refine only when open、V H C mode、Shift variable connections、Ctrl O organize、Shift 1/5 zoom、Alt R test run。

## r1606B-3 · 外部 Agent 节点输入边界：task 文本 ≤200 KB、仅 5 类文件且须被 Default input formats 覆盖、Chatflow 要显式插 query/files（来源：Dify docs 2026-12-25 r1606-B 实拉 `https://docs.dify.ai/en/cloud/use-dify/nodes/agent.md`；逐串命中 `can be up to 200 KB. Longer text fails the node without reaching the agent.` / `If the agent stops partway through to ask for more input or for authorization, Dify can't answer` / `In a Chatflow, what reaches the agent each turn is the task.` / `from **User Input**, and \`files\` for any files the user attaches.` / `Dify sends the agent only PDF, TXT, MD, PNG, and JPEG files.` / `by name or by a wildcard such as \`image/*\`.` / `Any other file makes the node fail.` / `to the types the agent accepts.`）
- **★任务文本硬上限 200 KB**：**Agent task 文本 + 已填入的每个文本变量**合计最多 200 KB；超长时节点直接失败，请求**不会到达 Agent**（不是截断）。长内容改走文件，或先精简/摘要。
- **★任务要自带全部上下文**：把 Agent 需要知道的一切写进 task；若 Agent 中途停下来索要更多输入或授权，**Dify 无法回答**，节点只能干等到 wait limit（wait limit 机制见 r1603A-5）。
- **★Chatflow 不会自动传用户消息**：每轮到达 external agent 的只是 **task**；要传用户消息须在 Agent task 里用 `/` 插入来自 **User Input** 的 `query`，用户附件同理插入 `files`。不插就不发。
- **★文件类型两道门**：Dify 只发 **PDF、TXT、MD、PNG、JPEG** 五类；其中还只发 Agent overview 页 **Default input formats** 覆盖的类型（按名称或 `image/*` 通配），**其他任何文件都会让节点失败**。从 User Input 文件字段来的文件，要把该字段的 **Support File Types** 限制为 Agent 接受类型。
- **判据**：接入外部 Agent 前先对其 overview 的 Default input formats 对齐输入控件；Chatflow 记得显式插 `query`/`files`；接近 200 KB 先拆文件或压缩文本，别等节点失败。5 文件/单文档 15 MB/单图 10 MB/总计 30 MB 的传输上限见 r1602B-5，不重复。
- **判重**：`Default input formats` / `PDF, TXT, MD, PNG, and JPEG` / `200 KB`（外部 Agent 语境）/ `what reaches the agent each turn is the task` / `insert query` 均 0；与 r1602B-5 的 A2A 请求契约（parts 顺序、contextId、5 文件限额）重叠约 25% 且限额不重述，与 r1603A-5/6 只共享 wait limit/预算边界。**提升层**：工作流（外部 Agent 节点接入）／工具（输入类型对齐与校验）。触发词：external Agent task 200 KB、200 KB variables、Dify can't answer agent、Chatflow insert query User Input、insert files、PDF TXT MD PNG JPEG、Default input formats wildcard image/*、Support File Types align、Any other file node fail。
## r1607A-2 · Dify Text Generator 是单轮无历史应用：prompt 是唯一上下文，新建自动插入 paragraph 型 query 变量，API-based Variable 拉外部动态值，生成可存版本（来源：Dify docs 2026-12-25 r1607-A 实拉 `https://docs.dify.ai/en/cloud/use-dify/build/text-generator.md` 10,437B `81b74ab3e1b3`；逐串命中 `Text Generators are simple single-turn apps` / `Since a Text Generator runs in a single turn with no conversation history, the prompt is the model's only source of context` / `a paragraph-type query variable is automatically inserted into the prompt when you create a new app` / `API-based Variable` / `Each generation is saved as a version` / `run up to 4 models simultaneously`）

- **★Text Generator 不是 Chatbot**：单轮、无对话历史、无工具调用、无多步 workflow；prompt 是模型唯一的上下文来源，必须一次把背景、约束和输出格式写全，别指望“下一轮再补”。
- **★新建就有 query 变量**：创建新应用时自动在 prompt 中插入 paragraph 型 `query` 变量，可改名或改类型；用户每次运行前填写，运行时替换 prompt 占位符。可用 **API-based Variable** 在运行时从外部 API 拉值（如实时天气、数据库记录）而不是让用户手填。
- **★AI 改 prompt 是版本化试错**：Generate 可引用 `current_prompt` 并按 Ideal Output 示例改写，每次生成都保存为一个版本，可回滚；调试时 **Debug as Multiple Models** 最多同时跑 4 个模型对比。
- **判重**：全库 `single-turn apps` / `no conversation history` / `API-based Variable` / `Debug as Multiple Models` / `Each generation is saved as a version` 均 0；与 A-1 的 Chatbot 历史上限互补（一个无历史单轮，一个有 500 条/2,000 tokens 窗口），重叠 <20%。**提升层**：工具（Dify 应用类型选择）／工作流（单轮 prompt 完整性检查）。
- 触发词：Dify Text Generator、single-turn、无历史、query 自动插入、API-based Variable、Debug as Multiple Models、prompt 版本回滚。

## r1607A-3 · Dify Document Extractor 格式与输出契约：EML/MSG、EPUB/VTT 可解析，VTT 同说话人合并，单文件 string / 多文件 array[string]（来源：Dify docs 2026-12-25 r1607-A 实拉 `https://docs.dify.ai/en/cloud/use-dify/nodes/doc-extractor.md` 4,720B `4a317f4eaa88`；逐串命中 `EML and MSG files for email content extraction` / `EPUB books, VTT subtitles, JSON/YAML data, and Properties files` / `VTT subtitle files merge consecutive utterances by the same speaker` / `Single file input produces a` / `Multiple file input produces an` / `The output variable is named`）

- **★输入类型决定输出类型**：Single File 输入 → `string`；Multiple Files（数组）输入 → `array[string]`，每个元素是一份文件的正文；输出变量名固定为 `text`。→ 判据：下游 LLM/Template 引用前先确认是单文件还是多文件，否则把 array 当 string 用。
- **★常见办公/字幕格式已经内建**：TXT/Markdown/HTML、DOCX/DOC/ODT、文本型 PDF、Excel/CSV（转成 Markdown 表格）、PPT/PPTX、EML/MSG、EPUB、VTT、JSON/YAML、Properties；图片/音频/视频这类二进制内容不走此节点，需专用处理工具。
- **★VTT 字幕会按说话人合并连续的同一说话人语句**：多行字幕进来不一定逐行对应多个 chunk；做逐句分析前要按合并后的文本重新切分。
- **判重**：全库 `Document Extractor` 旧条未见这些格式与返回类型细节（`VTT subtitle files merge consecutive utterances` / `array[string]` / `EML and MSG files` 均 0）；与既有文件解析/知识库上传条重叠约 25%，增量在**节点级返回类型与字幕/邮件格式契约**。**提升层**：工具（Dify 文件预处理节点）／工作流（文件输入下游类型校验）。
- 触发词：Document Extractor、EML/MSG、EPUB/VTT、VTT 说话人合并、array[string]、text 输出变量、Excel 转 Markdown。
## r1607B-2 · Dify for Education 资格与额度：学校邮箱免费用 Yearly Professional（年重验），200 一次性 AI credits 不按月续，一个验证只绑一个 workspace（来源：Dify docs 2026-12-25 r1607-B 实拉 `https://docs.dify.ai/en/cloud/use-dify/workspace/subscription-management.md` 6,648B `27ff950b0612`；逐串命中 `Yearly Professional plan for free` / `Re-verification is required annually` / `the workspace receives 200 one-time credits for built-in model usage, with no monthly refill` / `A Dify account registered with a school-issued email address for current students or staff` / `Personal and alumni-only email addresses aren't eligible` / `The education discount only applies to the Yearly Professional plan and can be used for one workspace per verification.` / `The education discount cannot be applied to an existing paid plan.` / `The education subscription doesn't renew automatically` / `changing your account email may lead Dify to revoke it`）

- **★资格与计划**：在校学生、教师和教育职工用**学校签发邮箱**验证，可免费获得 **Yearly Professional plan**；**每年需重新验证**。个人邮箱与仅校友邮箱不合格。福利不能套在已有付费订阅上，必须先取消现有订阅等计费周期结束再订。
- **★额度不是 Professional 同款**：教育 workspace 含 Professional 功能与资源配额，但 **AI credits 只有 200 一次性额度**（内置模型使用），**不按月补充**；用完需换成自己的 model provider API key。支持仅文档+社区，不含工单与优先邮件。
- **★绑定边界**：教育折扣只适用于 Yearly Professional，**每次验证只能用于一个 workspace**；到期**不会自动续费**，workspace 回到免费 Sandbox；要续折扣需在提示时重验。认证状态绑定人和验证邮箱，**换账号邮箱可能被撤销**，不能转让。
- **判重**：全库 `Dify for Education` / `Yearly Professional` / `200 one-time credits` / `school-issued email` / `one workspace per verification` 均 0；与 r1602C-6 套餐额度表互补（那条是通用套餐额度，本条是教育资格与 credits 例外），重叠约 15%。**提升层**：工具（Dify 账号成本优化）／可复用 Skill（学生身份申请核对清单）。
- 触发词：Dify for Education、Yearly Professional 免费、学校邮箱、200 one-time credits、不按月补、一个 workspace、不能套已有付费计划、不自动续费。

## r1608A-1 · Dify Schedule Trigger 配置契约：每工作流最多 1 个、无输出变量但刷新 sys.timestamp、预览未来 5 次、DOM/DOW 同时指定按 OR 触发（来源：Dify docs 2026-12-25 r1608-A 实拉 `https://docs.dify.ai/en/cloud/use-dify/nodes/trigger/schedule-trigger.md` 4,978B `896b086c2914`；逐串命中 `Each workflow can have at most one schedule trigger` / `you can see the next 5 scheduled execution times` / `Schedule triggers do not produce output variables, but they update the system variable` / `sys.timestamp` / `the trigger activates on dates that match` / `1 2 3 4 4` / `5L`）

- **★每工作流最多一个排期触发器**：Schedule Trigger 只在 Workflow 应用可用；一个 workflow 最多挂 1 个 schedule trigger（仍可有多个 integration/webhook trigger）。→ 判据：多个固定时点/周期不要硬塞进同一 cron 逗号表达式，拆成独立 workflow 或让单条 cron 覆盖。
- **★无输出变量，只刷新 sys.timestamp**：Schedule Trigger 不产生输出变量，只在每次触发时把系统变量 `sys.timestamp` 更新为本次 workflow 执行开始时间；下游需要当前时间直接引用 `sys.timestamp`，不要找触发器输出端口。
- **★配置后先看未来 5 次排期**：界面显示 next 5 scheduled execution times；cron 为 5 字段（分/时/日/月/周）；day-of-month 与 day-of-week 同时指定时按 OR 触发：`1 2 3 4 4` 会在 4 月 3 日以及 4 月每个周四都触发，不是只在周四恰逢 3 日时触发；`L` 在日字段=当月最后一天、`5L` 在周字段=当月最后一个周五；`?` 表示忽略该字段。
- **判重**：全库 `at most one schedule trigger` / `sys.timestamp` / `next 5 scheduled execution times` / `1 2 3 4 4` / `5L` 均 0；与 r1601A-3 只共享测试两义（Run this step vs Test Run，不重述），与 r1601A-6 触发配额条边界互补，重叠 <20%。**提升层**：工具（Dify 排期触发器配置）／工作流（cron 语义与时间变量取用）。触发词：Dify Schedule Trigger、最多一个排期触发器、sys.timestamp、next 5 scheduled execution times、DOM/DOW OR、5L、L cron。

## r1608A-2 · Dify Integration/Webhook 触发器排查顺序：未试跑不进监听态、只认已发布、订阅范围/参数名不匹配都收不到（来源：Dify docs 2026-12-25 r1608-A 实拉 `https://docs.dify.ai/en/cloud/use-dify/nodes/trigger/plugin-trigger.md` 6,432B `ccc70c3a1e45` + `webhook-trigger.md` 9,061B `95d647eac47b` + `overview.md` 4,292B `861d4e28511f`；逐串命中 `puts the trigger into a listening state` / `otherwise events are ignored` / `Only published triggers appear` / `While a trigger is off, its events are ignored` / `up to 10 subscriptions per workspace` / `Subscribe to all available events` / `a broad subscription can be reused by any trigger you add later` / `Each extracted parameter becomes an output variable` / `must match the key name`）

- **★未发布触发器要先进入监听态才收事件**：测试未发布的 Integration Trigger 或 Webhook Trigger，必须先点 **Run this step** 或试跑整个 workflow，把触发器置于 listening state；否则外部事件发生也会被忽略。已发布触发器若在 **Access Point → Trigger** 卡片关闭，期间事件同样被忽略；只有已发布触发器才出现在该卡片。
- **★Integration Trigger 订阅是复用单元**：每个 integration 每 workspace 最多 10 个 subscription；触发器只为订阅覆盖的事件触发，建议订阅「所有可用事件」形成宽订阅，后续新加触发器可直接复用同一 subscription，避免为每个 trigger 重建；Manual 方式可在 Manual Setup 页底部 Request Logs 看收到请求与 Dify 响应；integration trigger 的输出变量由集成定义，不能改。
- **★Webhook 参数映射按精确键名**：HTTP method 与 content-type 必须与外部发送方一致，否则请求被拒；从 query/header/body 抽出的每个参数都会成为输出变量，触发器中定义的变量名必须与请求参数 key 名一致；先按 `Run this step` 收一条真实请求，到 Last Run → Input 看字段名再配置。多个 webhook/integration trigger 分支共用下游时，用 Variable Aggregator 汇聚。
- **判重**：全库 `listening state` / `10 subscriptions per workspace` / `Subscribe to all available events` / `must match the key name` / `Each extracted parameter becomes an output variable` 均 0；与 r1601A-4 独立 test webhook URL 条不重述，与 r1601A-2 Run all triggers 只验证先激活条互补，重叠 <25%。**提升层**：工具（触发器监听/订阅/参数映射）／工作流（事件未触发排查清单）。触发词：Dify trigger not firing、Run this step listening、Access Point Trigger 卡片、10 subscriptions、Subscribe to all available events、webhook method/content-type、variable name match key、Variable Aggregator。


## r1608C-2 · Workflow Web App 是离散任务 UI 不是对话：Saved 固化"原输入+全输出"且跨会话保留，More like this 以小幅变侧重跑（来源：Dify docs 2026-12-25 r1608-C 实拉 `https://docs.dify.ai/en/cloud/use-dify/publish/webapp/workflow-webapp.md` 6,450B `704b415cfe01`；逐串命中 `Unlike chat apps that maintain conversation context, Workflow apps are designed for discrete tasks that produce specific outputs` / `Each saved result includes the original inputs and full outputs` / `Saved results persist across user sessions` / `Users can organize saved results and access them anytime` / `Each row becomes one workflow execution` / `Parallel execution` / `Failed items are clearly marked with error details` / `When you enable **More like this** in your workflow settings` / `The workflow runs again with slight variations to produce different but related results`）

- **★先分清发布形态**：Workflow Web App 面向**一次性/离散任务产出明确结果**，不像聊天应用维护对话上下文；它按 Start 变量生成输入表单，单次运行结果提供 **Copy / Save / Feedback / More like this**（后者需在 workflow settings 开启）。
- **★Saved 是个人结果库，保存的是完整输入+完整输出**：点 **Save** 的结果进 **Saved** 标签，每条保存项含**原始 inputs 与 full outputs**，且**跨用户会话持久保留**，可整理、随时取用。→ 判据：需要复用历史运行参数/结果时用 Saved 当参数与产出档案，不要把关键结果只留在一次性结果页。
- **★More like this 是带微小变侧重跑整条 workflow**：开启后对满意结果点 **More like this**，**重新运行 workflow 并注入 slight variations** 得到不同但相关的结果，适合内容生成类迭代；它不是在原结果上局部改写，会再消耗一次完整运行。
- **★Batch 是逐行执行且失败可定位**：**Run Batch** 下载 CSV 模板，**每行=一次 workflow 执行**，可并行、实时看进度、完成后批量导出 CSV，失败项明确标出 error details；CSV 必须 UTF-8 另见 r1601B-3，不重述。
- **判重**：`More like this` / `Saved results persist across user sessions` / `Each saved result includes the original inputs and full outputs` / `discrete tasks that produce specific outputs` 全库 0；仅 CSV UTF-8 与 r1601B-3 共享边界（<10%），本条增量是发布形态/结果持久化/变侧重跑。**提升层**：工作流（Workflow 发布与结果管理）／工具（Saved、More like this、Run Batch）。触发词：Workflow Web App、Saved tab、original inputs full outputs、persist across sessions、More like this、slight variations、Run Batch one row one execution、failed items marked。


## r1608C-3 · App Features 的前置与硬上限：TTS/STT 先配默认模型才出现、Follow-up 自定义提示 1000 字符、上传按类型分限额、OpenAI Moderation 自带 Key 缺失则每条消息失败（来源：Dify docs 2026-12-25 r1608-C 实拉 `https://docs.dify.ai/en/cloud/use-dify/build/additional-features.md` 7,885B `52c5bdda1c3c`；逐串命中 `The feature only appears in the **Features** panel when a default TTS model is configured` / `when a default STT model is configured` / `stream audio automatically as the AI responds` / `custom prompt (up to 1,000 characters) to adjust the number, wording, or length` / `Images: 10 MB` / `Documents: 15 MB` / `Audio: 50 MB` / `Video: 100 MB` / `when the model` / `Uses AI credits` / `Dify runs the check at no cost to your credits` / `Uses your own API key` / `Without it, each message fails with an error instead of a reply` / `Any match triggers the preset response`）

- **★TTS/STT 开关是"模型配好才出现"**：Text to Speech 用工作区 **Default Models** 里的默认 TTS 模型，**只有配置了默认 TTS 模型，Features 面板才显示该开关**；可配语言与音色，开 **Auto Play** 时音频随 AI 回复自动流式播放。Speech to Text 同理：**配了默认 STT 模型才显示**，启用后聊天界面才有麦克风。→ 判据：找不到语音开关先查 Model Provider → Default Models，而不是找 App 设置。
- **★Follow-up 数量/措辞/长度都可调，但自定义 prompt 上限 1,000 字符**：启用后每条回复后生成追问；在 Settings 选生成模型，或用自定义 prompt（**≤1,000 字符**）调整问题**数量、措辞或长度**。
- **★File Upload 按类型分文件大小上限**：允许用户在对话任意时刻发文件，可配接受类型、上传方式、每条消息最大文件数；单文件上限 **Images 10 MB / Documents 15 MB / Audio 50 MB / Video 100 MB**（与知识库上传限额是两套，别混用）。
- **★Citations 只对知识库引用生效**：启用后，**回答引用了已连接知识库**时显示 numbered citations 链接到原文档与 chunk；普通模型知识回答不显示来源。
- **★OpenAI Moderation 两种计费路径与致命前置**：用 **AI credits** 时 Dify 跑检查**不扣你的 credits**；用**自己的 OpenAI API Key** 时检查走你的 OpenAI Key——**必须先到 Model Provider 配好 Key，否则每条消息直接报错而不是回复**。Keywords 是阻断词命中任一即触发预设回复；Custom Endpoint 走自有过滤逻辑；被标记内容统一替换为自定义 preset response。Chatflow 里 OpenAI Moderation 不检查部分模型，这类模型改用 Keywords 或 Custom Endpoint（以当期文档为准）。
- **判重**：`The feature only appears in the **Features** panel` / `default TTS model` / `default STT model` / `up to 1,000 characters` / `Images: 10 MB` / `Documents: 15 MB` / `Audio: 50 MB` / `Video: 100 MB` / `Without it, each message fails with an error instead of a reply` 全库 0；与 r1608B-2 同页但只取 Show Thinking 之外的 Features 段，重叠 0；与 r1383C-2 上传批次限额主题不同（那里是 `UPLOAD_FILE_BATCH_LIMIT` 与总限额口径），重叠 <15%。**提升层**：工具（App Features 配置前置与限额）／工作流（内容审核选型与故障排查）。触发词：Features panel missing TTS、default speech model、Follow-up custom prompt 1000 characters、Images 10MB Documents 15MB Audio 50MB Video 100MB、OpenAI Moderation API key missing every message fails、AI credits moderation free、Keywords preset response。

## r1609C-2 · 信息简报按“内容处理档（Profile）”路由：每档四份文件定义匹配/评分/产出，先档内去重再全局配额，块级工具白名单默认空（来源：Thysrael/Horizon `docs/profiles.md` 3,836B，2026-12-25 r1609-C 实拉 https://raw.githubusercontent.com/Thysrael/Horizon/main/docs/profiles.md；逐串命中 `Each item is routed to one profile` / `a candidate list lets AI choose among several, rather than process the item with all of them` / `profiles/<id>/` / `match.md` / `analysis.md` / `enrichment.md` / `Unknown, duplicate, blank, or \`"auto"\` entries in a candidate array are errors` / `Horizon rejects references that were not returned by a tool call` / `Unknown tools are rejected`）

- **事实**：Horizon 把“看什么、怎么评分、写什么”做成可复用的 Profile 目录 `profiles/<id>/`，固定四文件：`profile.json`（契约与输出 block）、`match.md`（什么算这个域，含 in/out 边界）、`analysis.md`（0–10 评分 rubric）、`enrichment.md`（各输出块的写法）；信源、模型、阈值、简报限额、语言、投递渠道留在运行配置，不写进 Profile。每条内容**只路由到一个 Profile**，不会拿所有档各跑一遍：显式 `profile` 直通并跳过 AI 匹配；缺省或 `"auto"` 在全部已加载 Profile 中匹配；非空数组只在候选子集里匹配。候选数组含未知/重复/空白/`"auto"` 即报错；匹配失败时若 `default_profile` 在候选里回落它，否则回落第一候选；无限制匹配回落 `default_profile`；未找到任何 Profile 或默认 Profile 不存在则启动失败。
- **过滤与顺序**：`profile_settings.<id>.threshold` 0–10，保留评分 **≥ threshold** 的条目，设 `null` 或省略即跳过分数过滤；单次 MCP 调用传入的 threshold 优先。`topic_dedup` 默认 `true`，只在已解析的同一 Profile 内跑；关掉它不会关掉更早的 URL 归一化去重（同一归一化 URL + 同请求路由/候选仍会在分析前合并，不同路由不合并）。均衡简报限额 `category_groups`/`max_items` 在 **Profile 过滤与主题去重之后** 才跑；Markdown 最终由代码渲染，按 Profile 分组（H1 总标题、H2 Profile、H3 条目标题），`digest.profile_order` 控 H2 顺序，非空时未列出的 Profile 按发现顺序追加、未知或重复 ID 报错，渲染不再调 AI。
- **块级契约与工具**：`enrichment.blocks` 里每块 `type` 只能是 `"section"`；`tools` 必须在每块显式声明，不需要就写 `[]`；只有块声明了 `web_search`（外部搜索）或 `history_search`（历史简报）才可用，未知工具在 enricher 初始化时拒绝。`primary` 最多一块，直接渲染在标题下不带块标题；required 块必须出现，`optional: true` 才可省；生成结果出现未知/重复块即拒绝；搜索支撑的陈述必须引用工具返回的来源，Horizon 拒绝任何不是某次工具调用实际返回的引用；工具失败不能让 required 块变 optional。长文输入预算 `analysis_max_chars`/`enrichment_max_chars` 500–100000，`sampling` 仅 `prefix` 或 `head-middle-tail`（保开头/中段/结尾）。
- **★判据：信息流先分档再谈配额**——① 一套内容域一个 Profile，match 写清“不收什么”；② 来源默认单档，需要多视角才给候选数组让 AI 选，不要用“全部档都跑”制造重复；③ 阈值和去重放档级配置，总量/分类配额放全局且必须排在过滤之后，否则配额被噪声占满；④ 每个输出块声明允许工具，默认 `[]`；引用必须可回溯到本次工具结果，不能只“提示词说请引用”。
- **★反面**：所有内容用同一个摘要模板；主题去重开着却把“同一新闻的科技版与财经版”互相吞掉（应分档并给 tech-blog `topic_dedup:false`）；一个块没声明工具却夹带“参考网络资料”；引用列表里混入模型自己编的 URL。
- **判重**：`each item is routed to one profile`、`Unknown tools are rejected`、`head-middle-tail`、`AI topic deduplication runs within each resolved profile` 全库 0；与 `defaults/wb-flow-automation` 既有触发器/工作流条目不同面，补的是“多档内容简报流水线”的配置与不变量。**提升层**：工作流（信息简报分档路由）/ 可复用 Skill（Profile 四文件模板）。触发词：Processing Profiles、match.md、analysis.md、enrichment.md、threshold ≥、topic_dedup per profile、profile_order、block tools allowlist、tool-returned references。

## r1609C-3 · 历史上下文检索用本地 BM25 而非向量：按“简报日期”而非事件日期限定窗口，每项只查一次且跨语言共享，返回候选不是关系证明（来源：同上 `docs/profiles.md` 的 Historical news search 段；逐串命中 `local BM25 ranking over individual news titles, main summaries, and tags, with extra weight for titles` / `loaded lazily once per enrichment batch` / `Only digests before the current item's UTC publication date (and before today) are eligible` / `Dates come from filenames and identify the **digest**, not necessarily the original event date` / `Each item gets at most one history search, shared across output languages` / `It returns at most three candidates` / `up to 500 characters` / `Results exclude the current URL and collapse repeated links` / `does not infer synonyms or cross-language equivalence` / `Results are candidates, not proof of a relationship`）

- **事实**：`history_search` 读数据目录 `summaries/` 下已有 `horizon-YYYY-MM-DD*.md`，对每条新闻的标题、主摘要、标签做本地 BM25 排序（标题加权），每个 enrichment 批次懒加载一次索引，不依赖向量库、embedding 或额外 AI 相关性打分；没有匹配词就返回空。`days` 默认 90、范围 1–365，只允许**当前条目 UTC 发布日之前（且早于今天）**的简报；日期取自文件名，标识的是“简报日期”而不是原始事件日期。每个条目最多一次 `history_search`，跨输出语言共享；最多返回 3 个候选，每个给带日期的标题、原始 URL、归档文件名和不超 500 字符的主摘要。结果排除当前 URL，并折叠重复链接（含翻译版本、fragment/尾斜杠变体）；早先的背景段、历史回调、评论、参考列表不进索引。分词用拉丁词 + 重叠双字中文 token，能匹配中文短语但**不推断同义词或跨语言等价**。`tech-news` 的 `background` 块要求必须有直接前驱/续报/具体变化，历史引用最多 2 条，仅相关宽泛主题或公司名的候选要丢掉；这些只是候选，不是关系证明，由正常块生成决定用不用，所以不另设 AI 筛选阶段。
- **★判据：让“历史上下文”便宜、可解释、不过度承诺**——① 个人本地语料先上 BM25 就够：按标题加权、零额外依赖、延迟加载，别为几十篇简报上向量库；② 时间 eligibility 用“条目发布日 vs 简报日期”并写清文件名语义，别把简报日当事件发生日；③ 每个条目一次查询跨语言共享、限 3 候选 ×500 字符，把上下文预算钉死；④ 检索结果只当候选，必须由下游生成按“直接前驱/续报/具体变化”判一次，相关宽泛的丢掉；⑤ 明确同义词/跨语言不自动等价，需要跨语言召回时靠查询里列别名而不是假装 BM25 懂。
- **★反面**：拿“同公司/同话题”的旧简报硬说成“前情”；把摘要归档当知识库全量 embedding；每输出一种语言就重查一次同一历史；搜索返回的旧摘要未经筛选直接贴进正文。
- **判重**：`history_search`、`local BM25 ranking`、`Each item gets at most one history search`、`Results are candidates, not proof of a relationship` 全库 0；与 r1609C-2 的 Profile 路由/配额分工，本条只管历史检索的工具契约。**提升层**：工具（本地历史检索）/ 工作流（前后文关联与引用限额）。触发词：history_search、BM25、summaries/、days 1-365、digest date、three candidates、500 characters、collapse repeated links、candidates not proof。

## r1611A-3 · 看板驱动的 agent 任务状态机：服务端定四列流转、并行槽位自动开工、附件先上传后认领（来源：Alma `docs/board.md`，25,133 B，2026-12-25 r1611-A 经 GitHub MCP 实拉；逐串命中 `Upload first, then claim` / `held 4 s` / `only ever set by a person` / `BOARD_CONTEXT_MARKER` / `gatherPrompt` 全库 0）

- **四列与“聊天就是执行器”**：看板固定 `todo / doing / review / done`，流转规则**由服务端执行，客户端不自己判**。卡片移入 `doing` 且没有活着的聊天时，按卡片（否则看板）的 workspace/folder 开一个 herdr 聊天，任务文本用卡片标题+正文；启动失败卡片退回 `todo` 并写 `error`。聊天开始工作→卡片进 `doing`（从 review 回来也一样）；聊天停止（一轮结束**保持 4 秒**）→卡片进 `review`，附 `lastReply`（最终回复裁剪）；聊天在等用户输入（`blocked`）→留 `doing` 且 `needsYou: true`；聊天窗被关闭（`chat.status` = `gone`）→卡片留在原地。**`done` 与 `todo` 只能由人或个人 agent 设置**，自动流程不能替人验收。→ 判据：自动任务板把“运行中/待你验收/完成”做成互斥状态，停止不等于完成，等人输入单独标 `needsYou`。
- **★聊天知道自己在哪张卡上**：任务文本末尾（`\n\n---\n[Board context]`，`BOARD_CONTEXT_MARKER`）注入：卡片与看板 id/名称、当前列、看板所有未结卡片（todo/doing/review 的 id+标题）、运行位置、可用的 `alma board` 命令（`card`、`show`、`move <card> review`、`add` 子任务）；后续 `send` 也在同一 marker 下补一行上下文。客户端只展示 marker 前文本、折叠上下文。→ 判据：给执行 agent 的提示里附“同板其他未结任务”防重复开工，并限制它只能 move 到 review，不能自己标 done。
- **★auto-run 是容量槽位**：看板 `parallel > 0` 时始终维持这么多张卡在 `doing`；只要少于槽位数，就按顺序启动最上面的 `todo`。新看板 `parallel` 默认 5（即 auto-run 开）；`0` 表示只能手动移入或 `run`。客户端滑杆 1–20；关发送 0，开恢复之前非零值否则 5。**自动运行字段只存在本机的 Alma 文件，不进项目共享文件**（pull 不会在别人机器上自动开工聊天）。
- **★附件先上传、再认领（`Upload first, then claim`）**：客户端先 `POST /api/boards/attachments?name=…` 传原始字节（≤50 MB×30 个），得到附件 id 暂存在 `<userData>/boards/.staging/`（一天未认领丢弃）；卡片 POST/PATCH 用 `attach:[id]` 把文件移进卡片目录。**坏 id 或已被认领的 id 让整个请求 400 且什么都不改**，因此 auto-run 绝不会在文件到齐前启动卡片。聊天拿的是**卡片文件的绝对路径**（`Attached files (N) … open each by its absolute path`），文件以字节上传（跨机隧道同路），不发送客户端本机路径；聊天启动后新加文件不会自动补发，必须 `alma board send` 或重新 start。
- **★gather 两段式**：第一阶段是**宿主确定性**的：每个未被任何卡片持有的 agent 聊天窗按 pane-id 排序建卡（working/blocked→`doing`，否则 `review`；标题取 pane 当前 turn title，否则 terminal title，否则 `<agent> in <workspace>`；设 `chat` 与 `tracked:true`），已有卡片的聊天永不重复加。第二阶段才**由 agent 措辞**：给一个聊天 `gatherPrompt`，让它读每个被跟踪卡片并 `alma board edit` 标题/正文；`tracked:true` 的卡永不被 `archiveDone` 归档。→ 判据：批量纳管已有任务先由宿主枚举保证不漏不重，再让模型只改写文案，不让模型决定“有哪些任务”。
- **其他边界**：卡片 history 最多 40 条（created/moved/started/sent/attached/detached/error）；软删/关闭聊天不等于删卡；看板在项目里还可用 `.alma/boards.json` 共享（共享字段与仅本机字段分开，见 `docs/board.md` “Boards in a project”）。
- **★反面**：客户端各自改列状态导致双写者打架；聊天一断就把卡判完成；自动并行无上限把机器跑满；让聊天自己把卡移到 done；把附件路径直接传给另一台机器；先启动再上传文件。**判重**：`needsYou`、`BOARD_CONTEXT_MARKER`、`gatherPrompt`、`Upload first, then claim`、`held 4 s`、`only ever set by a person`、`tracked: true` 全库 0；与既有“停止是终态”（r1584B-2）和 `wb-flow-automation` 的 Dify 工作流条目分工，本条补**看板任务状态机与附件暂存认领协议**。**提升层**：工作流（多卡片自动调度）/ 工具（附件暂存与 board context）/ 可复用 Skill（看板状态机）。触发词：Board、todo/doing/review/done、auto-run、parallel、needsYou、Board context、BOARD_CONTEXT_MARKER、Upload first, then claim、staging、attach、gather、tracked。

## r1611C-3 · 配额/权限/账号资格失败是终态：停整段、取消在途、不切 API 计费；validate 只证明本地状态，check 才做真实最小请求
- **来源**：Thysrael/Horizon `docs/chatgpt.md`，6,927 B，SHA `e62fb7e2776064487ba4c7e2c0ae309cd14331ae`，2026-12-25 r1611-C 经 GitHub MCP `get_file_contents` 实拉；逐串命中 `switching that request to API billing` / `does not prove account eligibility` / `identity sign-in alone does not grant inference access` 全库 0。
- **★先分清“本地配置状态”与“账号可调用”**：`validate_config` 在 `ai.auth` 里只报告本地连接与权限状态，**不证明**账号资格（account eligibility）、当前额度（current allowance）或能成功推理；`identity sign-in alone does not grant inference access`（身份登录不等于拿到推理权限）。验证要用 `horizon-chatgpt models` 返回的**精确 model slug**（不能用其他配置里的 API 模型名），再跑 `horizon-chatgpt check --model MODEL_SLUG`——它发一个真实的小 JSON 请求并确认响应成功完成。若 plan usage 未授予，用 `login --enable-plan` 显式请求。
- **★配额/权限/资格错误是终态**：遇到 usage-limit、permission 或 account-eligibility 失败，**停掉整个 AI stage**，不逐条重试每一项，也**不把该请求自动切到 API 计费**；已启动的批任务取消，但服务端已接受的请求仍可能消耗额度；这些失败条件可能在 **streaming 已经开始后**才到达。只有临时服务故障才保留有界 stage 重试。用 `provider_chain` 时，plan/认证终态错误停止整条链；普通瞬时故障才按显式配置的 fallback 走。
- **流式完成判据**：`POST /v1/responses`、`store: false`、`stream: true`；system prompt 映射到 `instructions`，等 `response.completed` 才把文本交给原有分类/评分/富化/JSON 校验；partial、failed、incomplete 一律不当作完成结果。当前预览不接受 `temperature`/`max_output_tokens`（含逐调用覆盖），也拒绝自定义 API endpoint 与 `extra_body`。
- **判据 / 反面**：命中额度错误仍逐项重试造成请求风暴；悄悄 fallback 到按量付费 API 烧钱；流已返回但未 completed 就当成功；`validate_config` 通过就宣称账号可用；用非目录模型名去 check。**判重**：上述三串全库 0；与 `ei-reliability` 的有界重试/死信分工，本条补 **计费与账号资格的终态错误边界及双层验证**。**提升层**：工作流（失败分级 + 计费护栏）/ 工具（真实 check）。触发词：AI stage、usage limit、permission、account eligibility、stop not retry、no API billing switch、cancel in-flight、response.completed、validate_config vs check。

## r1614C-3 · GET 交接链接可触发写操作：写链接必须分离并明示“打开即执行”；tracking 参数一律忽略，写幂等靠 nonce 回执而非响应缓存（来源：GitHub `thom-heinrich/piratecontextprotocol` `docs/specification/spec-amendments-2026-12-20.md` Rev.3，SHA `49123d91413871528722eb79364508c247a48262`，2026-12-25 r1614-C 经 GitHub MCP 实拉）

- **★链接即动作：读/写链接必须分视图、写链接必须警告**：Operator 视图在 NEXT 节下单独放 `HANDOVER` 块，按动作标签收集可复制的交接地址 `…/g/{token}/{base64url(path)}`，并附固定警告 **`Opening a WRITE handover URL executes the operation.`**；交接地址**不得内联进 NEXT 动作行**——ChatGPT 实测内联会把 3 个 NEXT 动作挤到首屏 1,000 字符里只剩 1 个。token 每次渲染新造、永不复用，且 token 本身不授权，真正授权的是目标 URL 自己的 capability。Reader 视图（非交互抓取器）生成导航里**零绝对 URL 子串**，READ 控件渲染 `LABEL · op=<base64url(path)>`、WRITE 标出角色，并附固定句“Action URLs are handed over by the operator on request.”；用户数据里的 URL 原样透传，零 URL 不变量只管协议生成的导航。→ Claude 看到 `REVOKE` 是 WRITE 控件后没有擅自打开。
- **★交接端点与查询串契约**：`GET /g/{token}/{base64url-path}` 只答 **302**（永不 301），`Location` 指向 `/pcp/…`；HEAD 同样 302 + Location 无 body；query 参数直接丢弃、绝不转发。token 1–32 字符 `[A-Za-z0-9_-]`；payload 为可容忍无填充的 base64url、解码后是配置前缀下的单条路径；含 `?`/`#`、空段/`.`/`..`、协议相对形式或越出前缀的目标一律通用 404。**所有能力链接必须忽略 query string**：它不得影响路由匹配、nonce 校验或执行语义——平台自动注入的 `?source=chatgpt`、`?utm_*` 曾破坏真实写入；请求体仍拒绝；capability dispatch 自身不重定向，只有交接端点是 302。
- **★nonce 不随时间过期，绑定“程序”**：已提交写入把 nonce 绑到一条精确程序上：重放同一程序返回 `ALREADY_APPLIED`；同一 nonce 绑到不同程序返回 `409 NONCE_REUSE`；`confirm_ttl` 只管 ticket confirm/cancel 两个动作。实测 15 分钟前的 nonce 仍成功执行（Grok 曾误以为 60 秒 TTL）。→ 判据：别把 ticket 的 TTL 当成写入 nonce 的有效期。
- **★响应缓存与回执重放是两套机制**：响应缓存只是每进程 30 秒的 best-effort，键为 (reader UA 类, 协商的 media, 原始 path)，**只用于只读与 dry-run**；命中还必须满足 workspace version 未变、grant 仍有效、没有 live 的 STAGED ticket；命中不得覆盖授权、ticket 状态或新鲜度；STAGED ticket 存活期间整页不缓存。**已提交写响应永不进响应缓存**：重复的 batch 抓取走 receipt replay——返回 `ALREADY_APPLIED` 并保留原始 `ORIGINAL_CODE`，或 `409 NONCE_REUSE`。缓存丢了无害，回执才是权威。访问日志只记 route shape，capability secret、seed、batch nonce、对象 id、回执 nonce、程序文本和交接 payload 全部脱敏。
- **判重**：`Opening a WRITE handover URL` / `WRITE handover` / `NONCE_REUSE` / `ALREADY_APPLIED` / `response cache` / `receipt replay` / `STAGED ticket` / `tracking params` 全库 0；`query strings` 2 处仅泛提（SQL 注入/调试文档），不含“忽略 tracking 参数保写入”语义。与常规“幂等键+并发度”条重叠约 30%，独有增量是**交接链接立即执行的安全呈现、query 丢弃与跟踪参数容忍、nonce 绑定程序的无时间限语义、缓存与回执重放的职责切分**。**提升层**：工具（可写链接/回执端点实现）／工作流（把链接发给 agent 前的安全检查）。触发词：WRITE handover、opening a WRITE handover URL executes、302 handover、query string ignored、utm_* broke writes、ALREADY_APPLIED、409 NONCE_REUSE、confirm_ttl、response cache vs receipt replay、STAGED ticket。
