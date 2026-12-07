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
