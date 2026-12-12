# execution-intelligence 知识库（原文逐串存档）

## r1149C（Claude Code《Workflows · Resume after a pause》`https://code.claude.com/docs/en/workflows`，2026-12-07 实拉，Markdown 45,578 字符）

- `Resume a paused run from /workflows by selecting it and pressing p.`
- `If agents from the stopped run haven't exited yet, Claude Code refuses the relaunch until they have, so a second copy of those agents can't run alongside them.`
- `Claude Code replays the run in the order agents start, and each agent either returns its saved result or runs again:`
- `Completed: returns its saved result. The first agent whose prompt differs from the previous run, because you edited the script or an earlier agent returned something different, runs again, and so does every agent after it, even ones that completed.`
- `Still running when you stopped: starts over. Stopping the whole run doesn't count any agent as failed.`
- `Failed: runs again, and so does every agent the script starts after it, even ones that completed. Stopping one agent alone, by selecting it in /workflows and pressing x, counts as failing.`
- `If a script starts A, B, C, and D in that order and B is Failed, relaunching returns A from cache and runs B, C, and D again.`
- `If you edit a script that started A, B, C, and D so that it starts A, C, B, and D, the second agent to start is now C ... Relaunching returns A from cache and runs C, B, and D again.`
- `If you background your session or exit Claude Code while a workflow run is in progress, the run doesn't continue on its own.`

## r1276A-3 · 双层预算闸 + 收尾保留区：任务级与单次运行级各自封顶，剩不够就不启动，进入保留区只许写回（来源：GitHub `BaaRai/ARTEX`·`README.md`，SHA `24d499c575526e23939e5c47afabca907a2bebb1`，2026-12-12 r1276A 经 GitHub contents API 实拉）
- **两级封顶**：任务级（planner + 全部 worker）与单次运行级（一个 worker run）各有 token/turn 上限；不是「一个总预算管到底」。
- **启动闸用「剩余 ≥ 估算」**：`a worker is not started when the remaining budget cannot cover it`；估算取已完工 worker 的均值，没有历史时回落默认 `50,000 tokens and 10 turns`。
- **预留收尾区**：reserve = `the larger of 5% and 20,000 tokens, and 2 turns`；进入后 planner 只写总结与终判，`workers may only write back`——保住「有结论」而不是「跑到断气」。
- **超预算直接定终态**：`past the task budget plus the reserve the final goal judgment is skipped`，任务以 timeout 收，不再花一次终判的钱；被恢复的任务若已在 reserve 内 `does not get another worker`。

## r1276C-2 · 唤醒队列合并 + 预算按「已记录消费」结算：硬停会迟到，警告阈值要提前（来源：GitHub `paperclipai/paperclip`·`README.md`，SHA `0bfdad1a5c6be0b1625860c7525beb04bed99f7e`，2026-12-12 r1276C 经 GitHub contents API 实拉）
- **唤醒要合并不是排队**：`wakeup queue with coalescing`——同一目标的多次唤醒压成一次执行，避免「改了 5 个文件触发 5 次跑」。
- **两档预算：警告 + 硬停**：`warning thresholds and hard stops`；硬停才是终态，其他都只是提醒。
- **硬停会迟到**：`Enforcement uses recorded spend; usage reporting and in-flight work can delay a stop`——计费靠已上报的消费，上报有延迟、在途任务还在烧，所以「到线即停」是幻象；把警告阈值设在离硬停还有一次完整运行的距离。
- **落地**：唤醒层加去重键（目标 id + 变更集哈希），同键未消费的唤醒直接合并；预算层设 80% 警告 / 100% 硬停，并在 80% 时就停止开新步骤，因为最后一步的钱已经花出去了。
