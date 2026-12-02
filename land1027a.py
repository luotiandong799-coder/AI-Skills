import io
def bump(p, old, new, sec):
    s=io.open(p,encoding='utf-8').read()
    assert s.count('version: %s'%old)==1, p
    s=s.replace('version: %s'%old,'version: %s'%new).rstrip()+'\n'+sec
    io.open(p,'w',encoding='utf-8').write(s)

ed='''
## r1027A · Code 节点丢 `pairedItem` 就断链：多 item 场景下 `$("节点").item` 才需要手工接（来源：docs.n8n.io `reference-data/link-data-items/preserving-linking-in-the-code-node.md` 3,794B / `426a3aa21594`，2026-12-02 r1027A 轮实拉；逐串命中 `the new items aren't linked to any input` / `All these scenarios only apply if you have more than one incoming item` / `set pairedItem when returning data`；全库 `pairedItem` 此前 0 命中）

- **★item linking 是"输出项 → 输入项"的链，Code 节点自己造对象就断了**：多数节点自动把每个输出项链到输入项，`$("Node").item` 靠这条链回溯；但 Code 节点在**新增 items、返回全新 items、想手工控制**这三种情况下不会自动接，必须给每个输出项加 `"pairedItem": i`（i = 生成它的输入项下标）。→ 判据：**只有"多于一个输入 item"时才需要手工接**（单个 item n8n 自动处理）；症状是下游引用上一节点时报 "no paired item"——不是数据没过去，是链断了。循环里 `newItems.push({json:{...}})` 必须同时 push `pairedItem: i`。
- **提升层**：工具（Code 节点输出契约）/ 工作流（多 item 变换后的可回溯性）。触发词：pairedItem、item linking、no paired item、Code 节点返回新数组、`$("Node").item` 报错、多 item 断链、手工链接。

'''
ei='''
## r1027A · 并发控制只管生产执行 · 二进制存储换模式会留孤儿（来源：docs.n8n.io `scaling/control-concurrency.md` 4,431B / `687041fafc8e`、`.../binary-data.md` 4,371B / `be480ff69d3e`，2026-12-02 r1027A 轮实拉；逐串命中 `doesn't apply to any other kinds, such as manual executions, sub-workflow executions, error executions, or started from CLI` / `You can't retry queued executions` / `only prunes binary data in the filesystem`）

- **★`N8N_CONCURRENCY_PRODUCTION_LIMIT` 的"生产"是字面意义，作用域外一律不限**：只约束 **webhook / trigger 启动的生产执行**；手动执行、子工作流执行、错误工作流执行、CLI 启动都不受它管（r355A 讲的是 regular/queue 两种模式的语义漂移，本条补的是**执行来源维度**）。超限的执行进 FIFO 队列，容量释放后按序处理；**排队中的执行不能 retry**，取消或删除即出队；实例重启时按上限恢复排队、其余重新入队；默认关闭。→ 判据：压测"并发已经限住了"要确认流量确实走 trigger——手动批量跑不受限，会把"限流生效"测成假象。
- **★二进制数据的"模式"决定字节落在哪，换模式不会搬旧数据、也不会清旧数据**：默认 `filesystem`（queue mode 默认 `database`），可选 `filesystem` / `s3` / `azure` / `database`，`N8N_AVAILABLE_BINARY_DATA_MODES` 限定可选集；DB 模式**单文件上限 512 MiB**（列上限 1024，超了写入直接失败）；关键一句——**pruning 只作用于"当前激活模式"**：原来存 S3、后来切回 filesystem，n8n 只清 filesystem 里的二进制，S3 上的旧数据不会被清。→ 判据：切换存储模式前先算旧模式存量，否则磁盘/桶悄悄涨；"清理任务跑了"不等于旧模式的数据被清。
- **提升层**：工具（并发作用域、存储模式与配额）/ 工作流（限流验证口径、存储迁移与清理边界）。触发词：N8N_CONCURRENCY_PRODUCTION_LIMIT、只限生产执行、手动执行不限、排队不能重试、重启重新入队、binary data mode、N8N_DEFAULT_BINARY_DATA_MODE、512 MiB、pruning 只清当前模式、S3 旧数据。

'''
bump('engineering/wb-execute-discipline/SKILL.md','3.992.0','3.993.0',ed)
bump('engineering/ei-reliability/SKILL.md','2.74.0','2.75.0',ei)
print('ok')
