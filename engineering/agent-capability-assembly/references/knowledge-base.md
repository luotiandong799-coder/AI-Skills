

## r1391A-1 · 一段流程能不能抽成可复用单元：单入/单出边界 + 连续且含全部中间节点 + 无触发节点

- **来源**：n8n《Convert to sub-workflows》（docs.n8n.io/build/flow-logic/convert-to-sub-workflows.md，5,560 B，2026-12-17 r1391A 实拉；逐串命中 `The selection must be continuous and must connect to the rest of the workflow from at most one start node and one end node` / `Must not include trigger nodes` / `Only a single node in the selection can have incoming connections from nodes outside of the selection … can't be a Merge node` / `Only a single node in the selection can have outgoing connections … (it can't be an If node for example)` / `The selection must include all nodes between the input and output nodes`；功能自 1.97.0 起提供）。
- **★四条前置**：选区连续；不含触发节点；**只有 1 个节点接外部入边**（且不能是多路合并节点）；**只有 1 个节点接外部出边**（且不能是多分支节点）；输入到输出之间不得漏节点。
- **判据**：想把某段流程固化成可复用工具前先跑这四条——有两条以上外部入边（多路合并）或分叉出口（If/Switch），说明这段还在做"分发/汇聚"，此时抽出来会把路由职责藏进工具内部，调用方再也看不到分支。
- **提升层**：可复用 Skill（复用单元的可抽取性判据）+ 工作流（模块边界）。

## r1391A-2 · 抽取后三样东西会悄悄失效：类型约束默认全放开、位置引用要改固定索引、执行序回到默认

- **来源**：同上（逐串命中 `You must set type constraints for input and output manually: By default, sub-workflow input and output allow all types` / `Accessor functions like first(), last(), and all() require extra care` / `n8n adds suffixes like _firstItem, _lastItem, and _allItems` / `The itemMatching function requires a fixed index … You can't use expressions for the index value` / `Uses v1 execution ordering: New workflows use v1 execution ordering regardless of the parent workflow's settings`）。
- **★三条漂移**：① 抽取后输入/输出**默认接受任意类型**，原流程里的隐式类型约定消失，必须在新单元入口/出口手动声明；② `first()/last()/all()` 靠加 `_firstItem`/`_lastItem`/`_allItems` 后缀"保意"，不保证语义等价，需实测；③ `itemMatching` 的索引**必须是固定数字**，不能写表达式；④ 新单元执行序回到默认 v1，与父流程设置无关。
- **判据**：抽完必须做三件复核——声明输入/输出类型、逐个验位置型表达式（第几条/最后一条）在新上下文的结果、确认执行序。**"搬过去能跑"不等于"搬过去同义"**。
- **提升层**：工作流（抽取后的契约复核）+ 工具（参数类型声明）。

## r1391A-3 · 失败载荷有两种形状，且字段会按条件缺失——错误入口不能假定 execution 一定在

- **来源**：n8n《Handle errors gracefully》（docs.n8n.io/build/flow-logic/handle-errors-gracefully.md，5,551 B，同轮实拉；逐串命中 `execution.id: requires the execution to be saved in the database. Not present if the error is in the trigger node of the main workflow, as the workflow doesn't execute` / `execution.retryOf: only present when the execution is a retry of a failed execution` / `If the error is caused by the trigger node of the main workflow … the data sent to the error workflow is different. There's less information in execution{} and more in trigger{}` / `WorkflowActivationError` / `You can use the same error workflow for multiple workflows` / `Stop And Error`）。
- **★A 形（执行期失败）**：`execution{ id, url, retryOf?, error{message,stack}, lastNodeExecuted, mode }` + `workflow{id,name}`；`id`/`url` 仅当执行已落库才有，`retryOf` 仅重试时有。
- **★B 形（触发期失败）**：主流程根本没跑，`execution{}` 信息更少、`trigger{ error{ name: WorkflowActivationError, node, timestamp } }` 承担主要信息。
- **判据**：告警/自愈脚本必须先判"有没有 execution.id"再取字段，缺字段时降级用 `trigger.error.name` + `lastNodeExecuted`；按"必须有 execution ID 才算失败"写条件会漏掉整类触发期故障。一个处理器可供多条流程共用；需要演练时用 `Stop and Error` 节点主动制造失败。
- **提升层**：工具（失败信号解析）+ 工作流（告警去重与演练）。
