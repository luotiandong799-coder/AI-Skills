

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
