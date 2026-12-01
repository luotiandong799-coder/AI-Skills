import io,re
p='engineering/wb-execute-discipline/SKILL.md'
s=io.open(p,encoding='utf-8').read()
assert s.count('version: 3.989.0')==1
s=s.replace('version: 3.989.0','version: 3.990.0')
sec='''
## r1026A · 数据表读写的四个沉默面：Return All 活锁 / 存在判断透传 / 预演与批量 / 容量与项目边界 / Agent 工具参数取反名（来源：docs.n8n.io `build/work-with-data/data-tables.md` 6,654B / `bf1906dcfb18`、`core-nodes/n8n-nodes-base.datatable/rows.md` 13,256B / `c8f67e4f0e4f`、docs.dify.ai `nodes/agent.md` 13,453B / `5bdcb070601c`，2026-12-02 r1026A 轮实拉；逐串命中 `Return All may never finish` / `outputs nothing` / `including their state before and after` / `up to 5x` / `200 MiB` / `rejects a table from another project` / `auto: false` / `3-5 iterations` / `10-15`；全库 `Return All` `Dry Run` `Optimize Bulk` `N8N_DATA_TABLES_MAX_SIZE_BYTES` 均 0 命中）

- **★"读全表再判"在分页读下是活锁，不是慢**：数据表读行是分批取页，取页期间有人增删改，结果就会缺记录、重复记录、且不同页反映不同时刻；而 `Return All` 遇到持续新增的匹配行**永远取不完**，取消也只是在当前批结束后生效。→ 判据：**去重、对账、回填这类"先读全量再判"的流程，不要用 Return All**——改成稳定上界（时间窗、自增 ID 上界、快照表）分页推进；"结果偶尔多几条少几条"要按最终一致性设计幂等，而不是按"读一次就准"。
- **★存在判断是"透传或消失"，不是布尔**：`If Row Exists` 命中时**原样输出收到的输入项**，不命中时**什么都不输出**（item 消失，不是 false）；`If Row Does Not Exist` 反之。→ 判据：**下游按 item 数量分支的流程会被静默改数**——"没命中就什么都不发"看起来像失败，实际是正常空集；要布尔语义就自己接一个恒真分支或显式补空项，别把"item 消失"当报错重试。
- **★写操作先预演、批量关回传：Dry Run 与 Optimize Bulk 是两个免费的保险**：delete / update / upsert 的 `Dry Run` **返回将被影响行的前后状态**（可做影响面审计与试跑，尤其 upsert 的"新建 vs 更新"判定）；insert 开 `Optimize Bulk`（不回传插入数据）批量性能**最多快 5 倍**；`Map Automatically` 要求输入字段名与列名**完全一致且全字段映射**，字段改名就整批错位——改名场景走 `Map Each Column Manually`。→ 判据：**破坏性写先 Dry Run 看影响面，再关回传换吞吐；列名对齐是硬约束不是模糊匹配**。
- **★容量与作用域是硬边：200 MiB 全实例共享、表不能单独共享、跨项目直接拒**：所有数据表合计默认 **200 MiB**（`N8N_DATA_TABLES_MAX_SIZE_BYTES` 可改），**到 80% 警告**，**超限后手动加行被禁用、insert/update 直接执行报错**；每张表只属一个项目，**不能像 workflow/credential 那样单独共享**，节点**拒绝另一个项目的表——即使你有那个项目的访问权**。→ 判据：**"我有权限为什么读不到"先查项目归属**；把数据表当"轻量库"用要预留容量余量，别让它变成工作流的单点故障；需要跨项目共享就用 API/子流程，不要指望表级共享。
- **★Agent 工具参数里 `auto: false` 是"自动填充"，名字是反的**：Dify Agent 节点把工具参数分 `auto-generated` 与 `manual input`，而自动生成的标记值是 **`auto: false`**（agent 运行时自动填），手动参数才需要写死值并**成为工具永久配置的一部分**。同页另两个默认值：`Max Iterations` 简单任务 **3-5**、复杂研究 **10-15**；`Memory` 是 `TokenBufferMemory` 的**消息条数**窗口，不是 token 预算。→ 判据：**看到 `auto: false` 不要按"关闭自动"理解**——它表示"这个参数由模型填"；要固定参数就设成 manual，否则每次调用都会被模型改写；迭代上限按任务复杂度分档，不要一个 5 跑所有任务。
- **提升层**：工具（数据表读写语义、Dry Run/批量、Agent 工具参数标记）/ 工作流（分页上界、幂等设计、项目归属与容量预留）。触发词：Return All 取不完、分页缺重、快照上界、If Row Exists 透传、item 消失、Dry Run 前后状态、Optimize Bulk 5 倍、Map Automatically 列名一致、200 MiB、80% 警告、超限 insert 报错、表不能单独共享、跨项目拒绝、auto false 自动填充、Max Iterations 3 到 5、10 到 15、TokenBufferMemory 消息条数、manual input 永久配置。
'''
s=s.rstrip()+'\n'+sec
io.open(p,'w',encoding='utf-8').write(s)
print('ok')
