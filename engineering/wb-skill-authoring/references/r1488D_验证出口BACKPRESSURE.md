# r1488D-1 · 验证出口：把"我怎么知道错了"拆成独立合同文件（BACKPRESSURE）

- **来源**：GitHub `muratcankoylan/BACKPRESSURE`，commit `eb84a13cf563deab29d057649e968bedb07c0504`（2026-12-23 经 GitHub MCP `get_file_contents` 实拉三份文件：`README.md` 9,246 B、`SKILL.md` 4,187 B、`BACKPRESSURE.md` 2,111 B）。
- **逐串命中**（原文可回查）：`BACKPRESSURE.md tells agents how to know they are wrong` / `Mixing verification checks into agent instructions buries them` / `Deterministic over probabilistic` / `If the check has opinions, it is not a check` / `Blocking checks block` / `Soft enforcement is not enforcement` / `Start with what you have` / `Add checks when things break` / `No LLM-as-judge checks. No human-in-the-loop checks. Deterministic only.` / `Max 15-20 checks total` / `learning tests`。
- **判重**：全库 `BACKPRESSURE` 0（`backpressure` 命中的 7 处全是消息中间件/负载卸载语义）；`验证出口` 1 处（无关）；`什么算做完` 4 处只谈规格与目录契约（`wb-spec-driven` 的 AC-n、`wb-workspace-architecture` 的 CONTEXT.md check 列），无"技能自带确定性自检文件"这条。四态=**增**。

## 一、问题定义

Agent 带着假设工作（来自文档、权重、提示词），假设一旦错，会从调研一路漏到实现，等到几千行之后才发现根本性错误。作者给的判断是：**解决办法不是"再多做计划"，而是让 agent 有不问人就能检查自己产出的办法**——编译器、类型检查、测试套件、linter、评测台。这些东西是**确定性**的：只有 pass/fail，没有观点。

## 二、三类关注点必须分开

| 文件 | 管什么 |
|---|---|
| `AGENTS.md` / `CLAUDE.md` | agent 在这个仓里**该怎么干** |
| `SKILL.md` | agent 学**某个能力怎么用** |
| 验证文件（`BACKPRESSURE.md`） | agent 怎么知道自己**是对的** |

逐字理由：`Mixing verification checks into agent instructions buries them`——检查项混进指令里会被埋掉；单独成文件才把契约写显式："我们会用哪些方式知道代码是对的，集中列在一处。"

## 三、格式（可直接搬）

```markdown
# BACKPRESSURE.md
> Deterministic verification checks for [project-name].
> Agents: run these checks after every code change. Do not proceed if blocking checks fail.

## Build
- `npm run build` — must exit 0, zero errors
  - severity: blocking
  - when: after-every-change
  - notes: 为什么要这条（不加会怎样）

## Types
- `npx tsc --noEmit` — zero type errors

## Tests
- `npm test` — all pass, no regressions

## Lint
- `npm run lint` — zero errors（warning 可接受）
```

五字段：`command`（必填，shell 命令）、`expected result`（必填，"什么算通过"用平白话写）、`severity`（默认 `blocking`，可选 `warning`）、`when`（默认 `after-every-change`，可选 `before-commit` / `on-demand`）、`notes`（为什么存在、不加会坏什么）。

- **节序**：Build（编译最快）→ Types（结构错）→ Tests（行为错）→ Lint → Architecture（依赖边界/导入规则/模块隔离）→ Contracts（learning tests：对你读不到源码的外部 API/SDK/CLI 写断言，升级依赖时重跑）→ Performance（延迟/内存/包体预算）→ Custom（评测集准确率、迁移完整性、schema 校验）。用不上的节直接跳过。
- **注意原文两处节序不一致**：`README.md` 的完整格式示例与本表是 Build→Types→**Tests**→Lint，`SKILL.md` 的校验清单写成 `Build > Types > Lint > Tests`。以 README 表格为准；照抄时别把顺序当硬约束（硬约束只有"快检查在前"）。
- **单文件上限 15–20 条**：超了就不是检查表，是又一个没人读的文档。

## 四、三条铁律 + 一条维护法

1. **确定性优先于概率性**：同一输入必须同一结果。`No LLM-as-judge checks. No human-in-the-loop checks. Deterministic only.`——"检查要有观点，它就不是检查"。
2. **blocking 必须真拦**：标 blocking 就不许往下走，先修再继续。`Soft enforcement is not enforcement`。
3. **起步用现成的**：已有测试套件是一条检查、已有 linter 是一条检查、已有类型检查是一条检查。不要求新建基建，只要求把它们**列到 agent 能找到的一处**。
4. **按事故长大**（维护法）：每当 agent 产出错误而现有检查没抓住，就补一条能抓住它的检查。文件靠生产事故生长，不靠事前设计。原仓自己的 `BACKPRESSURE.md` 就是范例——它给"生成器仓库"列的检查是：Markdown 全量 lint、外链可解析、`examples/` 每篇必须按 README 的节序、每个示例至少 3 节有真能跑的命令、格式在 `README.md`/`AGENTS.md`/`SKILL.md` 与示例间不得漂移。

## 五、工作流与人机分工

1. 实施前先写检查（人写，或用附带的 `SKILL.md`/`AGENTS.md` 从 PRD + 代码库生成）。
2. 实施中 agent 把它当验证合同：改完 → 跑 `after-every-change` → blocking 失败就修 → 再跑 → 通过才继续。
3. 人**审设计，不审正确性**：功能正确性已由确定性检查背书，人的时间花在只有人能判断的地方（意图、架构、取舍）。
4. 文件演进：出事故就加检查，长期成为"什么叫对"的显式合同。

## 六、接到现有 agent 配置里（三种写法原文）

- `CLAUDE.md`：`Read BACKPRESSURE.md before starting implementation. After every code change: 1. Run all after-every-change checks 2. If any blocking check fails, fix the issue before proceeding 3. Before committing, run all before-commit checks 4. Log which checks passed/failed in your task summary`
- `.cursorrules`：`When implementing features: 1. Read BACKPRESSURE.md for verification checks 2. Run blocking checks after every code change 3. Do not proceed past a failing blocking check 4. Before marking a task complete, run all checks`
- `AGENTS.md`：`This project uses BACKPRESSURE.md for deterministic self-verification. Run all blocking checks after code changes. Do not proceed on failure.`

生成器自身的校验清单（搬来自检）：每条命令真实存在不虚构、每条能从项目根跑、至少 3 节有真检查、没有需要 LLM 判断的检查、没有需要人介入的检查、总数 ≤ 15–20。

## 七、对我们的用法（为什么落在这）

- **技能 = 可复用资产，就要配"资产级验证出口"**：本库的大量技能是"流程 + 判据"型，缺的是"跑完怎么知道成没成"。做法：技能若产出可机械判定物（文件、脚本、表格、索引、审计报告），就在正文加一节 `## 验证出口`，列 3–6 条：`<命令/检查> — <什么算通过> — severity — when`。命令必须是本仓真能跑的（如 `python3 _tools/audit_skill_budget.py`、`python3 _tools/skill_gap_audit.py --full`），不许写"确认无误"这类无法执行的话。
- **与反合理化表成对使用**：反合理化表（r698A）管"别找借口"，验证出口管"做完的证据是什么"。只有前者 → 纪律写成口号；只有后者 → 绕过路径没人挡。两者同节出现才算闭环。
- **与 r1488C-3 Gotchas 的分工**：Gotchas 记"这环境反常识的事实"，验证出口记"怎么自动确认这些事实没被违反"。Gotchas 是知识，验证出口是闸门。
