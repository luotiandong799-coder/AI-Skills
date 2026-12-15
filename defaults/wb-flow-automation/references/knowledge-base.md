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
