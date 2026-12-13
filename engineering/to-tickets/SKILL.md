---
name: to-tickets
description: 把方案、规格或当前对话拆成一组 tracer-bullet 工单，每张声明其阻塞边（blocking edges），先与用户核对粒度与依赖，再写入本地文件或展示确认。用于把一个大目标切成可独立验证的垂直切片。多 agent 并行拆票时按读/写标注、子任务边界四要素、item_id 对齐、子流程输入契约三档、交接轨迹与白名单取舍。触发词：多 agent 拆票、读写标注、子任务边界、扇出对齐、子流程输入契约。
version: 1.3.0
display_name: 拆工单
display_name_en: To Tickets
agent_created: true
module: EI
modules: EI
---

# To Tickets（拆工单）

把一个计划、规格或对话拆成一组 **tickets**：每个都是贯穿各层的「 tracer-bullet 垂直切片」，并声明**阻塞它的其他 ticket**。

## 何时用

用户已有方案/规格/大目标，想切成可逐步执行、可独立验证的小块；或用户说「帮我拆成工单 / 拆成 ticket / 把这一步拆开」。

## 流程

### 1. 收集上下文

从对话上下文直接工作。若用户给出引用（规格路径、issue 编号或 URL），先读取其完整正文与评论。

### 2. 探查代码库（可选）

若尚未理解当前代码状态，先探查，使 ticket 标题/描述使用项目领域术语、尊重相关 ADR。寻找可先做的预重构（"先让改动变容易，再做那件容易的改动"）。

### 3. 起草垂直切片

按 **tracer-bullet** 切分：

- 每个切片都窄但**完整**穿过每一层（schema / API / UI / 测试）：是垂直切片，不是某一层的水平切片
- 完成的切片自身可演示或可验证
- 每个切片大小控制在单个新上下文窗口内可完成
- 任何预重构应先做

给每个 ticket 标 **blocking edges**：必须先于它完成的其它 ticket。无阻塞者的 ticket 可立即开始。

**宽重构是垂直切片的例外**：宽重构是单一机械改动（重命名列、改共享符号类型），爆炸半径横跨整个代码库。不要硬塞进 tracer-bullet，按 **expand–contract** 排序：先 expand（新形式并联旧形式，不破坏任何东西）→ 按爆炸半径分批迁移调用点（每批一个 ticket，批间保持 CI 绿）→ 最后 contract（无调用者后删旧形式）。

### 4. 让用户过一遍

把拆分以编号列表呈现，每个 ticket 显示：

- **标题**
- **Blocked by**：依赖哪些其它 ticket（若有）
- **交付什么**：这个 ticket 让哪段端到端行为可用

问用户：粒度合适吗？阻塞边对吗（每张 ticket 只依赖真正卡住它的）？要不要合并/再拆？迭代到用户认可。

### 5. 发布工单

默认写入**本地文件**（无需外部 tracker）：在用户工作区建 `.scratch/<feature-slug>/issues/<NN>-<slug>.md`，按依赖顺序从 `01` 编号（阻塞者在前）。每文件用下方模板，一 ticket 一文件，绝不合并成单文件。

也允许仅**展示给用户确认**而不落盘（当用户要的是拆分本身而非文件）。

<local-ticket-template>

# <NN>: <Ticket 标题>

**要做啥：** 用户视角的端到端行为，不是逐层实现清单。

**Blocked by：** 阻塞它的 ticket 编号/标题，或「None（可立即开始）」。

**Status：** ready

- [ ] 验收标准 1
- [ ] 验收标准 2

</local-ticket-template>

避免写具体文件路径或代码片段（易过时）。例外：原型产出的片段比文字更精确表达某个决策（状态机、reducer、schema、类型形状）时，可内联并简短注明来自原型。

## 与现有体系衔接

- 拆分前若需求还模糊，先走 `grill-me` / `wb-spec-driven` 把方案/规格压实。
- 每个 ticket 落地可交给 `wb-spec-driven` 的计划-实现-验证循环独立推进。
- 宽重构的 expand–contract 排序思路与 `wb-execute-discipline`（失败持续攻坚）互补。

---

> 出处：改编自 [mattpocock/skills](https://github.com/mattpocock/skills)（MIT），已适配 WorkBuddy，去除 Claude 专有字段（disable-model-invocation 等）。
## r1066B · 宽重构的第四种情形：分批也绿不了时，让各批共用集成分支、由一张"整合验证"票统一承诺绿（来源：raw.githubusercontent.com/mattpocock/skills/main/skills/engineering/to-tickets/SKILL.md 5,775B `d952e2e773ac`，2026-12-04 r1066B 一手 raw 实拉；逐串命中 `When even the batches can't stay green alone, keep the sequence but let them share an integration branch that all block a final integrate-and-verify ticket; green is promised only there.`）
- **★expand–contract 的"每批保持绿"是有条件的，不是必然**：跨批存在必须同时改才能编译的耦合时，单批落地就是红的。→ 判据：**先证明"每批单独能绿"，证不出来就不要假装分批**；硬分批会把 CI 变成长期红。
- **★退路是"共享集成分支 + 末位整合验证票"，且绿的承诺只在那张票上**：各迁移批都阻塞那张整合票，各自在自己的分支上可以不绿；整合票是唯一对外承诺"全绿"的位置。→ 判据：**绿在哪一层被承诺，必须写清楚**；否则中间批的红会被当成真故障反复排。
- **★契约删除票仍要阻塞所有迁移批（含整合票）**：删除旧形式的前提是"没有任何调用者"，整合票本身就是调用者迁移完成的证据。→ 判据：**先删后迁**必炸；顺序是 expand → 各批迁移 → integrate-and-verify → contract。
- **提升层**：工作流（大范围机械改动的分批策略）。触发词：wide refactor、expand–contract、blast radius、batches can't stay green、shared integration branch、integrate-and-verify ticket、green promised only there。
## r1120A · 多 agent 拆票：先标读/写，再写范围，扇出必须带 item_id（来源：LangChain《How and when to build multi-agent systems》2,594B + Cognition《Don't Build Multi-Agents》7,797B + Dify 官方《Iteration》825B + n8n 官方《Sub-workflows》2,296B，《Tasks》10,320B，2026-12-06 r1120A 逐站实拉；逐串命中 `read actions are inherently more parallelizable than write actions` / `the actual writing—synthesizing findings into a coherent report—is deliberately handled by a single main agent in one unified call` / `one subagent explored the 2021 automotive chip crisis while 2 others duplicated work investigating current 2025 supply chains` / `Each subagent needs an objective, an output format, guidance on the tools and sources to use, and clear task boundaries` / `Actions carry implicit decisions` / `Output with Continue on Error: [result-1, null, result-3]` / `Accept all data` / `the parent workflow can't trigger it`）

拆票时最容易忽略的不是"切多细"，而是**这张票能不能并行、边界写到哪、扇出后怎么对回原位**。四条判据按顺序过。

1. **★先给每张票标 R/W，再决定是否并行**：LangChain 的判断是 `read actions are inherently more parallelizable than write actions`——读类并行只需各自拿到上下文，写类并行还要额外解决"agent 间沟通 + 输出合并"；Anthropic 的做法是把研究（读）交给多 agent，`the actual writing... is deliberately handled by a single main agent in one unified call`。→ 拆票时给每张票打 `R` 或 `W`；**W 票不进并行队列**，由单写者在汇总阶段一次成稿。**提升层：工作流**。
2. **★子任务边界四要素，缺一项就重复劳动**：Anthropic 的原始任务书只有一句 "research the semiconductor shortage"，结果 `one subagent explored the 2021 automotive chip crisis while 2 others duplicated work investigating current 2025 supply chains`。官方修法是每个子任务给足四件：`an objective, an output format, guidance on the tools and sources to use, and clear task boundaries`。→ 票面必须写：**要回答什么问题 / 交付什么格式 / 允许查哪些来源与工具 / 哪一段不归你**。只写目标不写"不归你"，重复率最高。**提升层：可复用 Skill（票模板）**。
3. **★扇出票必须带 item_id，错误策略决定能不能按位合并**：Dify Iteration 的三种错误处理对应三种输出形状——`Continue on Error` 输出 `[result-1, null, result-3]`（下标仍对齐），`Remove Failed` 只回 `[result-1, result-3]`（数组被压缩，位置全错），`Terminate` 直接中断。→ 并行拆票时**每张子票自带 item_id 写进产物**，汇总按 id 对齐而不是按数组下标；选 `Remove Failed` 就必须同时回传原下标。**提升层：工具/工作流**。
4. **★子票当子流程调时，输入契约只有三档，选"全接受"等于放弃校验**：n8n 子流程的 `Input data mode` 三选一——按字段定义 / 给 JSON 样例 / `Accept all data`（后者"子流程自己处理任何不一致与缺值"）；且 `the parent workflow can't trigger it`（子流程有错，父流程直接触发不了）。→ 票与票之间用子流程/子 agent 连接时，输入必须**强类型字段 > JSON 样例 > 全接受**，能写字段就别用样例；调用前先验证子流程可运行。**提升层：工具**。
5. **★交接粒度是条件规则，不是"越少越好"**：Cognition 的 `Actions carry implicit decisions` 指出，子 agent 只拿子任务描述会误读上游的隐含决策（Flappy Bird 被拆成"马里奥背景 + 不像鸟的鸟"）；LangChain 的折中是读类并行、写类收敛。→ 判据：**下游要继承上游决策（继续同一份代码/同一套口径）→ 传完整轨迹；下游只消费产物 → 传白名单四件套**（r1119A②）。两者不矛盾，按"是否继承决策"选。**提升层：上下文治理**。

## r1293B-1 · 工单要"一个类别 + 一个状态"恰好各一，先验真再拷问，"已实现"与"被拒"写两处（来源：GitHub `mattpocock/skills`·`skills/engineering/triage/SKILL.md`（SHA 3fd5617e），2026-12-13 r1293B 经 GitHub contents API 实拉；逐串命中 `Every triaged issue should carry exactly one category role and one state role` / `If state roles conflict, flag it and ask the maintainer before doing anything else` / `redundancy: search for an existing implementation` / `that KB is for rejected requests, not built ones`；全库 `one category role and one state role` 0 / `redundancy: search for an existing implementation` 0）

- **★两个正交维度，各恰好一个**：类别角色 `bug`/`enhancement`，状态角色 `needs-triage`/`needs-info`/`ready-for-agent`/`ready-for-human`/`wontfix`；**每条工单必须恰好各带一个**，状态角色互相冲突时**先停手、先问**再动。→ 判据：**"类型"与"进度"分两列存**；混成一串标签，冲突时谁都说不清它到底是"要修的 bug"还是"等人回话"。
- **★先验真，再拷问**：判断前先让"声明"站得住——bug 按报告人给的步骤**复现**；PR 就**检出、跑相关测试或命令**，确认 diff 真做了它宣称的事；结论只报三态：**已确认（附代码路径）/ 复现失败 / 细节不足（强 needs-info 信号）**。→ 判据：**已确认的验证让后续简报的力量完全不同**；先拷问后验真，等于让人在错误的题干上补充细节。
- **★判"重复"要按领域概念搜，不按请求措辞搜**：`search for an existing implementation of the requested behavior by domain concept (not just the request's wording)`，并**说明你搜过哪里**。→ 判据：**措辞不同、行为相同**的需求天天有；只搜原词，重复实现会被当成新需求排进队列。
- **★"已经实现"与"被拒绝"记在两处**：已实现 → 指到代码里的位置，**不要写进 `out-of-scope/`**（那是给"被拒绝"的需求用的知识库）；被拒绝的增强 → 写 `out-of-scope/` 并从评论链过去再关单。→ 判据：**两个都是 wontfix，但一个是"已有"、一个是"不做"**；混存会让未来的人以为这功能被明确否决过。
- **★`needs-info` 模板要分两栏、问题必须可执行**：`## Triage Notes` 下写"目前已确认的"（把拷问中定下的事逐条落住，避免白工）与"还需要你回答的"，且问题要**具体可执行**，不能是"请提供更多信息"。→ 判据：**"已确认"栏是防返工的锚**；没有它，回话一轮就丢一轮结论。
- **★AI 写的评论必须自带出处声明**：triage 期间发到工单上的每条评论**必须以 `> *This was generated by AI during triage.*` 开头**。→ 判据：**机器写的判断要能被认出是机器写的**；否则维护者会把 AI 的建议当成同事的承诺。
- **与 `to-tickets` 既有「工单不写具体路径」条分工**：那条管**正文写多细**；本条管**工单在状态机里怎么动、判重复怎么搜、拒绝记在哪**，重叠约 20%、独有增量 >70%。
- **提升层**：工作流（工单状态机）／可复用 Skill（triage 检查单：类别+状态各一 → 验真三态 → 按概念查重 → 拒绝分流 → needs-info 两栏）／工具（labels/tracker 映射）。触发词：needs-triage、needs-info、ready-for-agent、wontfix、out-of-scope、redundancy by domain concept、generated by AI during triage。
