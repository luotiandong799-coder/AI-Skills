# wb-instruction-prior · 知识库

## r1150C · 确定性/非确定性指令二分原文段

来源：`https://code.claude.com/docs/en/best-practices.md`，2026-12-07 r1150C 一手 curl 实拉（52,474B，正文 52,095 字符）。

- `Every instruction you give Claude Code is one of these:`
- `Non-deterministic: you write the instruction, and Claude (the model) reads it.`
- `Deterministic: you configure the instruction, and Claude Code (the harness) has to execute this.`
- 五轴对照：`What it does`（`Prompt` / `CLAUDE.md` / `a skill Claude picks up` ↔ `hooks` / `a skill only the user can start`）；`What it can touch`（`The auto-mode classifier` ↔ `Deny rules` / strict sandbox / `managed settings`）；`When it's done`（ask for evidence / `/goal` / `/code-review` ↔ tests / type-check / Stop hook / CI）；`How much it spends`（effort / self-paced ↔ `--max-turns` / `--max-budget-usd`）；`Who has the last word`（Claude's summary ↔ branch protection / human review）
- `If you keep adding emphasis to a CLAUDE.md line and Claude still misses it, that's a sign the line belongs in a hook. The reverse holds too: if you have hooks for things that are only preferences, delete them and let Claude decide.`
- `"All tests pass" on its own tells you very little`
- `pnpm tsc --noEmit 1>&2 || exit 2`
- `If the hook blocks eight stops in a row with no tool call between them, Claude Code overrides the next block and ends the turn.`（与 hooks-guide 的 8 次上限互补：条件是"连续且中间无工具调用"）
- `Only write down what Claude can't find by reading the repo` / `Could it find this by reading the code?` / `Would it actually go and look?`
- `Skills are also lighter on context than CLAUDE.md for this kind of thing.`

## r1209C · 子目录指令要“走到才加载、每目录只查一次、父目录逐级回溯”；git 外只查当前目录，防止 /tmp 或 $HOME 的指令泄漏进来（来源：Hermes Agent 官方 Context Files 文档 `https://hermes-agent.nousresearch.com/docs/user-guide/features/context-files`，2026-12-10 r1209C 实拉 239,397B；逐串命中 `Prompt cache preservation` / `Each subdirectory is checked at most once per session` / `walks up parent directories` / `Each file gets its own provenance header` / `identical copies along the chain are deduplicated` / `Outside a git repository, only the working directory itself is checked` / `parents are never consulted` / `can't leak into unrelated sessions` / `same security scan as startup context files`）

- **★启动只装当前目录的指令，子目录的等“真读到那里”再装**：这样 `No system prompt bloat`，且 `Prompt cache preservation`——系统提示跨轮保持稳定。→ 判据：**别在启动时把整棵树扫进来**；按需注入既省 token，又不破坏前缀缓存。
- **★每个子目录一个会话只查一次，但要向父目录逐级回溯**：`Each subdirectory is checked at most once per session`；读 `backend/src/main.py` 时，即便 `backend/src/` 自己没有指令文件，`walks up parent directories` 也会找到 `backend/AGENTS.md`。→ 判据：**“只查一次”防重复，“向上回溯”防漏层**——两者一起，才既不会反复注入，也不会因为中间目录缺文件就断链。
- **★加载顺序按“越深越后”，每份带来源头，相同副本去重**：Deeper files appear later，更具体的指导优先；`Each file gets its own provenance header`（如 `## ../../AGENTS.md`），`identical copies along the chain are deduplicated`。→ 判据：**冲突时先看来源路径再判优先级**；没有出处头的“更具体”，很容易变成“不知道哪份在说话”。
- **★git 仓库外只查当前目录，父目录一律不看**：`Outside a git repository, only the working directory itself is checked`，`parents are never consulted`，所以 `/tmp` 或 `$HOME` 里放的 `AGENTS.md` `can't leak into unrelated sessions`。→ 判据：**没有仓库边界就没有可信的父链**；把家目录当父目录，会把无关项目的规则带进当前会话。
- **★子目录指令与启动指令过同一道安全扫描**：`same security scan as startup context files`，恶意文件直接拦。→ 判据：**按需加载不是免检通道**；晚进来的文件同样能注入，扫描不能只在启动时做一次。
- **与 §r1134A 分工**：§r1134A 讲“子目录指令不在启动时加载、首次读写该目录文件才加载”；本条补**每目录只查一次、父目录回溯、来源头与去重、git 外父链禁用、同扫描**五个边界。→ **提升层**：工作流（按需发现与优先级）/ 工具（来源头与去重）/ 可复用 Skill（上下文文件加载检查单）。
