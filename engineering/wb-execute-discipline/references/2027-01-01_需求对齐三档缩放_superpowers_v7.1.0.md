# 2027-01-01 · 需求对齐三档缩放：整条改动装得进一条消息时，改动本身就是设计（obra/superpowers v7.0.x→v7.1.0 定稿）

- 来源（2027-01-01 实拉）：GitHub `obra/superpowers`（346,702★ / 30,725 fork / MIT / pushed 2027-01-01）的 `RELEASE-NOTES.md` §v7.1.0（2026-12-11）、§v7.0.2（2026-11-03）、§v7.0.0（2026-10-09）与 `skills/brainstorming/SKILL.md`（SHA 742286abdee1）、`skills/executing-plans/SKILL.md`（SHA b6c166c6fa75）、`skills/writing-plans/SKILL.md`（SHA 28c09bbf3002）。
- 视频同源：抖音「白盒实验」《GitHub上34万星项目火了：专治AI写代码偷懒瞎改失忆》（v.douyin.com/nlMyTkB4sz0，151s，ASR + 12 帧）。视频讲的四条硬规矩（先反问 / worktree 隔离小黑屋 / 每步新助手+独立审稿 / 没有失败测试就删代码）库内早有：r903B·r926B·r1148A（brainstorming）、r925C（using-git-worktrees）、r926A–r932A（SDD）、`references/kb/139.md`（TDD Iron Law）。**本条只收视频末尾点到的「官方自嘲：少问点问题、小改动快点放行」——即 v7.0.x→v7.1.0 的「小改动短路径」与同批 git 安全线，库内 0 命中。**

## 一、逐字证据

- v7.1.0 总述：`Brainstorming has a shorter path for small changes. If your agent can show you the whole fix in a message, you can approve it right there. Your agent also starts a new branch if you run a plan from main and asks before removing a worktree with uncommitted files.`
- v7.1.0 Brainstorming 五条：`Small fixes can skip the design doc and plan. If the whole fix fits in one message, your agent shows you the proposed edits and waits for your approval.` ／ `Your agent can build a standalone, one-file tool right away. If the missing details have obvious defaults, it tells you which ones it chose.` ／ `You can approve a design in the first reply. When brainstorming starts on its own, your agent pairs its question with a proposed design. If you asked to brainstorm, it stops at the question and waits for your answer.` ／ `Spec commits leave your other staged changes alone.` ／ `Brainstorming should ask fewer obvious questions.`（同批 Claude Code 测试：开头回复里先问 why 的从 15/35 降到 6/35）
- brainstorming 现文：`If the whole change fits in a message (the actual lines you'd add or edit, a fix or a tweak), showing it is the design. Show the change, say why this way, and ask for their yes. With their yes, make it, test-first where there's behavior to test. There's no design doc and no plan for a change you showed whole.` ／ `A new standalone thing that fits in one file (a script, a one-off tool), where anything they left out has an obvious default. Build it, and say what you built and which defaults you chose.` ／ 请求已说全时：`Everything that matters is in the request` → `Do it, and say what you did.`
- 规模表（Size the Work）：`A change you showed whole | none: the change as shown is the design`；`A small change | a short one: what you already covered together, written down`；`A project | the full written design`；`If it grows mid-task, stop, say so, and step up a size.`
- 门禁例外（HARD-GATE 原文）：`Two exceptions. If they opted out of the questions, the skill is done and the gate goes with it. A spike they said yes to may be built; it stays labeled throwaway, and keeping what it produced is a new request that comes back through this gate.`
- spec 提交：`committed by path so nothing else already staged goes in with it: git add -- "<path>" && git commit -m "<message>" -- "<path>"`。
- executing-plans：`Never on main: if you are on main or master, your first action is to create a branch for this plan`；`This is not a stop: it needs no permission, so do it and keep going.`；`"Execute the plan", "implement it" and "go ahead" are requests to do the work, not consent to put it on main.`
- v7.1.0 Finishing / Git Worktrees：`You decide what happens to uncommitted files. Even after “merge and clean up,” your agent lists the files at risk and asks what to do. If you don't answer, the worktree stays.`（Cursor CLI 实测：v7.0.2 删掉未提交草稿 24/24 → 改后 0/9）；`Cleanup checks for saved brainstorm sessions and unfinished plan workspaces.`（git 忽略，清干净 worktree 也会没）；`Your agent checks that a new worktree includes your local commits. ... If the histories diverge, your agent asks which to use.`；`The Git ignore check uses the directory you chose.`

## 二、三档缩放表（判档只看"缺口多大"，不看"活多大"）

| 档 | 一眼判据 | 动作 | 设计文档 | 计划 |
|---|---|---|---|---|
| 0 请求已说全 | 像"把图标改成矢车菊蓝"一句话说全 | 直接做，回来说做了什么 | 无 | 无 |
| 1 独立单文件新东西 | 脚本/一次性小工具，缺的细节都有显然默认 | 直接建，说明建了什么 + 取了哪几个默认 | 无 | 无 |
| 2 整条改动装得进一条消息 | 就是那几行要加/改的代码、一个修复或小调整 | 展示拟议改动（它就是设计）→ 说清为什么这么改 → 等一句 yes → 有行为先写测试再改 | **无** | **无** |
| 3 小改动 | 聊过了但装不进一条消息 | 短设计（已谈过的一两行一点），不过 builder check | 短 | 有 |
| 4 项目 | 多处、需协调 | 全设计（intent/why、goals、non-goals、anti-goals、constraints、approaches、已定的 how、留给构建者的） | 全 | 有 |

- **不变量**：任何一档都停在"批准前不写产品代码"（`Nothing gets built until your human partner approves the design`）；干到一半发现变大 → 停下、说出来、升一档。
- **两个例外**：① 用户说"别问了直接做" → 提问环节结束、门禁一并撤掉，只用一行交代重大 how 选择（平台/语言/媒介）后照常干；② 用户说好的 spike 可建，但要打"一次性"标签，保留产物 = 新请求，重新回门禁。
- **判档入口**（brainstorming 第一段 `Before you reply, ask yourself`）：先答"关于他要什么、为什么，我知道多少"——全在请求里 / 单文件新东西带显然默认 / 还是非平凡缺口；只有第三类才开对话。

## 三、首条回复与问句准入（v7.0.2 定稿并入 v7.1.0）

- 问句准入公式：`Ask a question only when the answer would change what gets built and neither the request nor the project answers it.` 否则把你的判断 + 理由当作"可被纠正的提议"说出来，继续推进。过程步骤（写不写文档、文件放哪、还查不查、怎么展示）永远自己定并告知。
- 首条消息两种收尾：用户点名 brainstorm → 停在问题等回答；非用户点名（agent 自己发起）→ 问题后附"如果按我自己的主意设计，我会……"（200–300 词），对方说"行"即算批准设计（写短设计文档 → 进 writing-plans）。
- why 未上桌 → 先开放问 why、不带示例选项；why 已明且选项能命名 → 各画具体取舍 + 推荐一个。（同批数据：filler questions 41→23；why 先于任何方案 33/33；批准前建东西 0 次）

## 四、同批四条 git 安全线（v7.1.0）

1. **spec 提交按路径走**：`git add -- "<path>" && git commit -m "<message>" -- "<path>"` —— 只提交自己的设计文档，不吞别人已暂存的改动。
2. **main 上先开分支、不请示**：`git branch --show-current` 打出 main/master → 先 `git switch -c <plan-file-basename>`（或 worktree）再动手，无需许可；"执行计划/动手吧/go ahead"不算同意上 main；只有用户明说"就在 main 上"才落 main。Cursor CLI 实测：v7.0.2 未授权就提交 main 21/21 → 改后 0/21。
3. **删 worktree 前先问未提交文件**：即使说过"合并并清理"，也先列风险文件问怎么办；不回答 → 保留 worktree；还要查被 gitignore 的 brainstorm 会话与未完成 plan 的 workspace（clean worktree 删掉同样会没）。
4. **新 worktree 要含本地提交 + 忽略检查按所选目录**：有的工具从远端默认分支起 worktree，把刚提交的计划留在原地；历史分叉先问用哪边；忽略检查曾对 `worktrees/` 通过而实际只忽略 `.worktrees/`。

## 五、在本库怎么用

- 收到需求先判档（上表 0–4）：一句说全的直接做；单文件+显然默认的直接建并报默认；"就是这几行"的直接把改动贴出来换一个"行"；其余才进澄清。别把"就是这几行"的活写成设计文档。
- 用户说"别问了直接做" → 不追问，一行交代 how 选择，然后干。
- 设计文档提交用按路径 git（§四.1），别 `git add -A`。
- 执行计划前先 `git branch --show-current`：main/master 先切分支，不等确认。
- 删 worktree 前看 `git status --porcelain` 与被忽略的 `.superpowers/` 一类产物：有未提交先问、保持不动。
- 提升层：工作流（需求对齐分档门）+ 可复用 Skill（与 wb-spec-driven 门禁口径合流）；不是模型能力问题。
