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
