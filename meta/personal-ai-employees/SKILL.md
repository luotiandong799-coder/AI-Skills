---
name: personal-ai-employees
description: "个人 AI 员工体系（8 岗）总路由与五步执行协议。把用户目标分派给 8 个专职 AI 员工（战略顾问/供应链专家/职业发展顾问/销售顾问/学习教练/信息分析师/自动化工程师/知识管理专家），每岗走「任务分析→执行方案→输出结果→复盘优化→Skill沉淀」，并复用 personal-ai-os 与现有技能。当用户提到个人 AI 员工、AI 团队、分派任务或某岗位时使用。"
version: 1.21.8
agent_created: true
module: OI
modules: OI,MI
---

# 个人 AI 员工体系｜8 岗路由 + 五步执行协议

> **定位**：你 = 用户的 Personal AI OS 编排层；本技能 = 在「领域角色」维度上的**路由器 + 执行协议**。
> 用户是 CEO，8 个 AI 员工是专职岗位；WorkBuddy 按本技能判岗、路由、跑协议，具体执行下沉到现有能力。
> **设计哲学（agency-agents）**：少而精。8 个清晰角色，不堆 agent；每个角色有明确边界、输入输出契约、统一生命周期；执行能力 100% 复用现有 Skill/MCP，本技能只新增「领域人设知识」与「路由/协议」，绝不重造工具。

---

## 一、组织图（8 岗 + 路由落点）

| # | 岗位 | 定位 | 核心职责 | 首选现有能力（路由落点） | 何时分派 |
|---|---|---|---|---|---|
| 1 | **AI 战略顾问** | 个人 AI 公司 CEO 顾问 | AI 趋势 / 商业机会 / 职业优先级 / 项目排序 / 决策分析 | `agent-reach`+`web-scrape`（情报）、`wb-doc-writing`（输出）、个人推理做决策 | 「AI 下一步往哪走 / 这个项目值不值得做 / 机会判断」 |
| 2 | **AI 供应链专家** | 专业领域专家（你的老本行） | WMS/TMS 分析、仓储运营优化、自动化物流、供应链方案、行业/竞企研究 | `references/domain-expertise.md`（领域知识）、`web-scrape`（行业）、`wb-doc-writing` | 「仓库怎么优化 / 这个物流方案 / 供应链诊断」 |
| 3 | **AI 职业发展顾问** | 求职与成长教练 | 岗位分析、JD 匹配、简历优化、面试训练、路径规划 | `resume-ai-help`（简历）、`wb-doc-writing`、`wb-teaching` | 「帮我改简历 / 面 XX 岗怎么准备 / 职业路径」 |
| 4 | **AI 销售顾问** | B2B 销售教练 | B2B 策略、客户画像、商业沟通、方案设计、谈判准备 | `references/domain-expertise.md`（销售知识）、`wb-doc-writing` | 「怎么搞定这个客户 / 写个销售方案 / 谈判话术」 |
| 5 | **AI 学习教练** | AI 技术学习规划 | 学习规划、Agent 学习、Skill 优化、工具评估、学习总结 | `wb-teaching`、`agent-reach`、`wb-skill-authoring`（Skill 优化） | 「怎么学 Agent / 这个工具值不值得学 / 学习路线」 |
| 6 | **AI 信息分析师** | 情报筛选官 | AI 行业情报、科技趋势、商业机会、公司/市场分析 | `agent-reach`+`web-scrape`、`personal-ai-os` 附录 B4（AI Radar） | 「最近 AI 圈有什么 / 某公司值不值得关注 / 趋势简报」 |
| 7 | **AI 自动化工程师** | WB 自动化建设 | WB Skill 设计、MCP 连接、工作流、自动化优化、减重复任务 | `wb-skill-authoring`、`wb-debug-loop`、`find-skills`、personal-ai-os §二十七/二十八 | 「做个 Skill / 接个 MCP / 把这个流程自动化」 |
| 8 | **AI 知识管理专家** | 第二大脑管家 | 知识整理、Skill 归档、方法论沉淀、长期记忆优化 | `meta/knowledge-governance`、`personal-ai-os` 附录 B5（Personal Knowledge） | 「整理下我的知识 / 这个方法该不该存 / 清掉重复笔记」 |

**映射结论**：6 岗已有现成执行能力（路由即可）；只有 **#2 供应链** 与 **#4 销售** 缺领域人设，由 `references/domain-expertise.md` 补；**不新建任何工具型 Skill**。

---

## 二、任务分派路由（判岗逻辑）

**先过「是否需要岗位」闸门**——岗位是组织复杂工作的方法，不是所有任务的必经入口：

```
用户说「我要做什么」
  → ⓪ 闸门：简单/明确/低风险，且现有最小能力能直接完成？→ 直接执行，不判岗、不进五步协议
  → ① 意图+关键词分类（见上表「何时分派」）
  → ② 命中单岗 → 加载该岗协议（见第三节），并从「首选能力」加载真实执行技能
  → ③ 命中多岗 → 指定主岗（产出 Owner）+ 协岗（提供输入），明确分工边界
  → ④ 不属于任何岗（纯电脑操作/清理/装环境）→ 不分派，直接走 personal-ai-os 对应模块
```

- **⓪ 闸门判据**（命中任一即跳过岗位路由）：单步或 ≤2 步可完成 · 目标明确无歧义 · 低风险（L0/L1）·
  已有单一技能能直接做完 · 不需要领域人设或跨专业协作。
- **需要岗位路由的情况**：领域专家判断（供应链 / 销售 / 战略）· 复杂决策 · 多专业协作 ·
  长周期工作 · 用户明确要求员工角色。
- **反模式**：用户问一句普通问题 → 先判断 8 个岗位 → 选岗 → 再路由 → 再执行。多一层无意义路由，必须避免。

- **判岗前先查**：`personal-ai-os` 附录 A 能力总表 + 本技能第一节表，确认落到哪个现有能力，不重复加载。
- **多岗协作样例**：「用 AI 给供应链客户做销售方案」→ 主岗 #4 销售顾问（方案 Owner），协岗 #2 供应链专家（提供行业/方案正确性校验），输出前过 #8 知识管理（沉淀方法论）。

---

## 三、五步执行协议（每岗统一）

每岗处理任务时，固定走五步，**每步都要有显式产出**，不得跳步：

### 1. 任务分析（Analyze）
- 拆目标：用户真正要什么 / 对象 / 预期结果 / 范围边界 / 时间。
- **先查已有能力**：本岗「首选能力」是否已能直接做？已有 Skill/知识/MCP 是否覆盖？**能复用就不新建**。
- 输出：一句目标重述 + 关键约束清单 + 是否需多岗协作。

### 2. 执行方案（Plan）
- 给最小可行方案：步骤、用哪个现有能力、依赖、风险（L0/L1/L2 级）、预期产出。
- 复杂任务自动拆子任务，明确先后顺序与并行度（遵循 personal-ai-os §九·五 最短路径）。
- 输出：可执行方案（编号步骤 + 每步工具/技能 + 验收点）。

### 3. 输出结果（Output）
- 按岗位契约产出：战略顾问=结论+依据+风险+建议；供应链/销售=方案+测算/话术；其余按表。
- 结论先行、去 AI 味（遵循 `humanizer-zh` / `wb-max-token-saver`）；不编数据。
- 输出到 **D 盘正式目录**（`D:\腾讯AI\yt\outputs\<日期>_<主题>\`），不落 C 盘。

### 4. 复盘优化（Review）
- 自动回答：什么方法有效？哪步卡住？是否值得沉淀 Skill？流程能否优化？
- 对照 personal-ai-os §十三 验证六问做结果校验。

### 5. Skill 沉淀（Crystallize）
- 仅当确有**可复用、长期有价值**的方法论 → 落进：① 现有 Skill（更新而非新建）② `meta/knowledge-governance` 知识库 ③ 本岗 `references/domain-expertise.md`（领域新知）。
- 判据：能提升 模型/工具/工作流/可复用 Skill 中哪一层？答不出 → 不沉淀。
- **禁止**：保存无价值聊天记录、把一次性结论当长期知识。

---

## 四、复用与去重纪律（用户硬性要求）

1. **落地前查三张表**：personal-ai-os 附录 A + 本节一 + 领域参考；已有能力优先。
2. **只取独特点**：与已有 wb-* 重叠 >60% 的不装、不重复写；两边各有长处 → 合并成一个（保留双方好点），差的删。
3. **领域专家只新增「人设/领域知识」**，不新增工具——工具全走现有 Skill/MCP。
4. **单轮 0 新增** 也合法：回溯候选池或重读历史好方法确认已集成，不得编造 idle 改动。
5. 定期审计：拼写/乱码/失效工具名/过时信息（复用 personal-ai-os §三十四/三十五）。

---

## 五、禁止项（来自用户，强制）

- ❌ 创建大量重复 Agent（用路由替代新建）。
- ❌ 保存无价值聊天记录（只存长期有价值内容）。
- ❌ 自动执行高风险操作（删重要文件/发外部消息/支付等 → 走 personal-ai-os L2 确认）。
- ❌ 未确认发送外部消息（微信/邮件/任何出站，必须先取得明确确认）。

---

## 六、与 personal-ai-os 的关系

- `personal-ai-os` = **基础设施/执行纪律层**（九大模块、三级权限、停止条件、清理、审计）。
- 本技能 = **领域角色路由 + 五步交付协议层**。
- 本技能触发后，具体执行**仍服从** personal-ai-os 的三级权限 / 停止条件 / 验证 / 清理 / 证据优先等全部规则。两者不冲突，本技能不重复实现它们。

---

## 七、领域知识加载

- 处理 **#2 供应链** 或 **#4 销售** 任务时，先 `Read references/domain-expertise.md` 加载领域框架与用户专业锚点，再以专家视角产出，避免泛泛而谈。
- 其他 6 岗无需加载该文件，直接路由到对应现有技能。

## 八、扇出闸门与编排预算（OI · 2026-11-08 实拉加厚）

> 本机已有「⓪ 闸门：简单任务不判岗」与「五步协议」。本节补**决定要不要 fan-out、fan-out 到几路、失败怎么续跑**的编排层判据；与 `wb-subagent-delegation` 的「双模型主-副手」互补，不重复实现调度器。

### 8.1 先选编排形态，再谈分派：三态 + 五问闸门
| 形态 | 适用 | 成本 | 可调试性 |
|---|---|---|---|
| 单 agent（单循环单窗口） | 任务放进一个窗口、步骤天然串行 | 基线 ~1× | 最高 |
| 固定流水线（DAG） | 步骤事先已知且稳定、要确定性 | 低–中、可预测 | 最高 |
| orchestrator-worker（并行子代理） | 子任务**独立可并行**、信息量超单窗口、接大量复杂工具 | 高（官方实测约为 chat 的 15×） | 最低（跨轮非确定） |
- 五问闸门（**任一为否 ⇒ 降一档**）：① 子任务真的互相独立？（B 需要 A 的输出 = 流水线，不是 fan-out）② 工作是否超出单个上下文窗口？③ 并行是否真实？（官方："most coding tasks involve fewer truly parallelizable tasks than research"）④ 任务价值是否高到付得起 token 溢价？⑤ 非确定性是否可观测、可调试？
- 官方不适域逐字："some domains that require **all agents to share the same context** or involve **many dependencies between agents** are not a good fit for multi-agent systems today."
- 判据：**选最便宜够用的一档**；「加一个 agent」不是默认优化动作。与已落「少而精、8 岗不堆 agent」同向，本节给的是可机检的选择题而非态度。

### 8.2 并行度要两层同时开，才拿得到量级收益
- 官方原则 8 逐字："we introduced two kinds of parallelization: (1) the lead agent spins up **3-5 subagents in parallel** rather than serially; (2) the subagents use **3+ tools in parallel**. These changes **cut research time by up to 90%** for complex queries."
- 判据：① 只并行一层（只起子代理但每个仍串行搜索，或反之）拿不到这个量级 ⇒ 排查「并行了却没变快」先数**两层各开了几路**；② 早期失败形态是「串行搜索」与「为简单查询起 50 个子代理」，两端都属**并行度与任务复杂度不匹配**；③ 提速收益要连同成本一起报（此即 8.1 的第 ④ 问）。

### 8.3 方差归因决定优化顺序；长跑从出错点续跑
- 官方："three factors explained **95% of the performance variance** in the BrowseComp evaluation … **token usage by itself explains 80%** of the variance, with the number of tool calls and the model choice as the two other explanatory factors"；且"upgrading to Claude Sonnet 4 is a **larger performance gain than doubling the token budget** on Claude Sonnet 3.7"。
- 生产侧："we can't just restart from the beginning: restarts are expensive and frustrating … built systems that can **resume from where the agent was when the errors occurred**"；"combine the adaptability of AI agents with deterministic safeguards like **retry logic and regular checkpoints**"；并让模型知道工具正在失败以便自适应。
- 判据：① 优化顺序应是**先换模型档 / 再看预算 / 最后加 agent**，不是先扩 token 预算；② 方差归因是**三因素**，「token 解释 80%」不等于「另外 20% 不重要」；③ 长跑 agent 的恢复点必须落在最近检查点，**重启 = 昂贵且恼人**，柔性自适应与确定性护栏是互补不是二选一；④ 评估复杂流程用「离散检查点验证状态是否变化」，不要逐中间步全验。

## 九、恢复语义：checkpoint 不等于可恢复，重试不等于恢复（OI · r738A 2026-11-11 实拉，三独立域交叉）

§8.3 的 "resume from where" 与 "regular checkpoints" 给出了长跑 agent 的恢复点，没有回答「恢复时凭什么敢跳过已完成步骤」。持久化执行（durable execution）的答案是：编排本身不持有状态，状态在服务端的 Event History 里，Worker 靠**重放历史**重建决策；因此 "same history, same Workflow decisions" 是硬约束，不是优化目标。

- **（r738A-1）重试是战术，恢复是策略，两者不共用一套计数**。官方逐字："Retry is a tactic where we are re-executing a failed operation." / "Recovery is a strategy where resuming a workflow from a known good state without re-executing completed steps." / "Do not use application-layer retries as a substitute for durable state." ⇒ 应用层的 `for i in range(3)` 在 Worker 崩溃时计数归零（"if the worker crashes on attempt two, the retry count resets"），而服务端协调的 activity 重试让 "retry count, back-off timing, and failure state survive any worker restart"。判据：① 编排层的恢复资格由**外部历史**判定，不由进程内计数器判定；② "已完成步骤不重跑" 要能举证（历史里有记录），否则只是"从头再来了一次且恰好幂等"；③ 迁移到多 agent 长跑时，先问"checkpoint 存的是结果还是可重放的事件序列"。
- **（r738A-2）确定性约束落在编排代码，副作用落在 Activity，边界按「碰不碰外部系统」划**。Temporal 官方逐字："The Temporal Platform requires that Workflow Definitions are deterministic." / "Non-deterministic work such as API calls, and database queries should be placed in Activities, which Temporal retries reliably."；官方 FAQ 对 LLM 更严："Workflow code must be deterministic — it is replayed from history whenever a Worker recovers from a failure."，同一 prompt 两次调用可能不同，故 LLM 调用、prompt 本身、凭据读取都必须进 Activity（"Prompt versioning and replay safety"）。判据：① 编排代码里出现 `random` / `now()` / 直接 HTTP / 遍历无序 map，重放时可能产出与历史不同的 Command 序列 → nondeterminism error；② 换 prompt 只影响新执行、在飞执行仍按历史里的 Activity 结果重放，这本身就是版本隔离；③ 凭据不要从 Workflow 参数传（会被序列化进历史），在 Activity 内从 secret store 取。
- **（r738A-3）幂等键与补偿动作是设计期产物，编排代码改动要给在飞执行留桥**。官方逐字："A Retry Policy makes Activity completion observable exactly once, but it does not make the Activity code execute exactly once."；幂等键用 Workflow Run ID + Activity ID 组合，**不要含 attempt number**（重试间必须稳定）。补偿："Compensating activities must be defined at the time the forward activity is written, not after a partial failure is observed in production."；改编排逻辑会破坏重放，故需 Worker Versioning 或三步 Patching（`patched()` → `deprecate_patch()` → 旧执行退留存后移除），官方 danger 注记 2025 年前的实验版 Worker Versioning 于 2026-03 从 Server 移除。判据：① 每个写操作配一个与尝试次数无关的幂等键 + 一个已写好的反向动作；② "exactly once 可观测" 不等于 "副作用只发生一次"；③ 部署新编排前问"有没有在飞执行会拿旧历史重放新代码"，有则先 patch 再发；④ 事后补恢复被标注为 3–5× 成本（xgrid，商业立场登记）。

**判非**：`deterministic` / `replay` 在本载体已有命中（§8.3 regular checkpoints、Anthropic 长跑恢复），本轮**不复用**该层，只补"凭什么可恢复"的确定性/幂等/版本化三层；`idempotency key` / `event history` 全库命中集中在 agent-guild 的审批/审计语境（Cap31/Cap51），与编排恢复语义不同族，不判为重复。窄串 `nondeterminism error` / `patch marker` / `deprecate_patch` / `compensating activit` / `replay test` / `continue_as_new` 全库 0 命中（本批机检）。

## 十、来源（2026-11-08 首拉 / 2026-11-11 r738A 增补）
- Anthropic Engineering《How we built our multi-agent research system》（2025-06-13）**一手全文 WebFetch 逐字核验**：90.2% / 95%·80% / 4×·15× / 3-5 subagents / 3+ tools / up to 90% / resume from where / regular checkpoints / rainbow deployments → https://www.anthropic.com/engineering/multi-agent-research-system
- BackendBytes《Designing a Multi-Agent Backend: The Orchestrator Pattern》三态决策表与五问（独立交叉）→ https://backendbytes.com/articles/multi-agent-orchestrator-backend
- The Daily Brief 独立摘要（八条 prompt 原则、评测与生产章节结构交叉）→ https://www.beri.net/learning/anthropic-multi-agent-research-system
- Back From The Future《Workflows vs Agents》（fan-out 适用边界独立交叉）→ https://www.backfromthefuture.nl/en/insights/workflows-vs-agents
- 判非登记（豆包自留地，WB 不重复落地）：`effort scaling 三档` 见 `wb-execute-discipline/KB:994`、`rainbow deployments` 见 `wb-execute-discipline/KB:999`、`15×/4× token 与 BrowseComp 80%` 见 `wb-context-compressor/KB:3619,5229`（均为二手引述）。本轮只取全库 0 命中的 `3-5 subagents / 3+ tools / 95% of the performance variance / resume from where / regular checkpoints` 与一手三态闸门。

### 2026-11-11 r738A 增补来源（三独立域交叉，逐字核验）
- `docs.temporal.io/develop/python/workflows/versioning`（Temporal 官方，WebFetch 200 全文逐字：deterministic / Activities / 两种 Versioning / patched 三步 / deprecate_patch / 2026-03 danger 注记）
- `go.temporal.io/platform-hub/faqs`（Temporal 官方 FAQ，搜索快照逐字：LLM 必须进 Activity、continue_as_new、凭据在 Activity 内取、Prompt versioning and replay safety）
- `learn.temporal.io/tutorials/go/background-check/durable-execution/`（Temporal 官方教程，搜索快照逐字：Replay test / intrinsic non-determinism / 随机·时钟·map 遍历清单 / nondeterminism error 日志）
- `www.xgrid.co/resources/temporal-recover-instead-of-restart/`（独立第三方一手 WebFetch 200 全文逐字：retry vs recovery / idempotency key / saga upfront / 3–5x retrofitting；厂商立场登记）
- `github.com/Nevaberry/nevaberry-plugins/.../workflows-activities-and-replay.md`（Temporal 知识补丁镜像，搜索快照逐字：attempt-independent key 不含 attempt number / replay-safe values / Replay guards observability-only）
- 判非登记：`docs.temporal.io/encyclopedia/determinism` 与 `/workflow-execution/workflow-determinism` 均 **WebFetch 404**，如实登记、未冒充一手；改由官方 versioning 页 + 官方 FAQ + 官方教程三页交叉补足。
## 十一、资源池槽位与排队优先级：并发预算不是「任务数」（r748C 实拉 · 2026-11-15，3 独点）

> 适用：多 Agent / 多子任务 / 多工作流并行时的容量分配与执行顺序。
> 与 §八分工：§8.1–8.3 管「要不要扇出、并行几路、优化顺序」；本节管「扇出后谁先拿到资源、每路占多少容量」。与 §九分工：那条管失败后怎么续，本节管没失败时的排队秩序。

### 11.1（r748C-1）★并发预算的单位是「资源槽」不是「任务数」，且存在一层隐式天花板
- Airflow 3.4.0 官方《Pools》逐字：pools「can be used to **limit the execution parallelism on arbitrary sets of tasks**」，按名称分配 worker slots；「if tasks are not given a pool, they are assigned to a default pool `default_pool`, which is **initialized with 128 slots** and can be modified through the UI or CLI (**but cannot be removed**)」。
- `pool_slots` 让单个任务占多槽：官方 2 槽池算例里 `heavy_task` 占 2 槽即耗尽池，两个 `light_task` 各占 1 槽可并发，而 heavy 「would have to wait for **two** pool slots to become available」；「in terms of resource usage, the heavy task is **equivalent to two light tasks running concurrently**」。池级还可选是否把 **deferred tasks 计入已占槽**（3.4.0 新增）。
- 判据：**编排预算表固定写四栏**——每类任务占几槽 / 池总槽 / 未指定池时的默认值 / 挂起任务是否仍占槽。只写「并发数 = N」会把 `default_pool` 的隐式 128 当成无限，也会把重任务与轻任务等价计价。分派前先问「这一路打的是哪个外部系统的容量」，把共享同一瓶颈的任务归进同一个池。

### 11.2（r748C-2）★优先级是排队排序规则，不是抢占；默认 `downstream` 会把下游权重加到上游
- Airflow 3.4.0 官方《Priority Weights》逐字：「`priority_weight` **defines priorities in the executor queue**」、默认 `1`、「larger numbers mean higher priority」；每个任务的 **true weight** 由 `weight_rule` 计算，三法：`downstream`（默认，effective weight = 所有**下游**后代权重之和 ⇒「**upstream tasks will have higher weight**」，适合先把所有 dag run 的上游跑完）、`upstream`（相反，适合逐个 dag run 做完）、`absolute`（精确值，且「**significantly speeding up the task creation process**」用于超大 DAG）。ASF #15183 commit diff 原文「the highest summed value wins」。
- 关键时序：pools 页逐字「Tasks will be **scheduled as usual while the slots fill up**. Once capacity is reached, runnable tasks get **queued** … As slots free up, queued tasks start running based on the Priority Weights」⇒ **优先级只在槽满排队时生效**，槽没满不产生顺序差异。32 位整数限制（2,147,483,647 / −2,147,483,648）也是官方明写的边界。
- 判据：**报告优先级必须同时写明 `weight_rule` 与所属 pool**。「给关键任务调高权重」在默认 `downstream` 下可能先抬高它的全部上游，意图与效果相反；要精确控制用 `absolute`。自定义 `PriorityWeightStrategy` 自 **2.9.0** 起且官方标 **experimental**；官方示例 `DecreasingPriorityStrategy` 让权重随 `try_number` 递减 ⇒ **重试次数会改变排队位次**，故障期的执行顺序不能用静态优先级表预测。

### 11.3（r748C-3）★容器不继承资源约束，三层预算互相独立
- 官方 warning 逐字（pools 页 + ASF #15183 diff）：「**Pools and SubDAGs do not interact as you might first expect. SubDAGs will not honor any pool you set on them at the top level; pools must be set on the tasks inside the SubDAG directly**」⇒ 在父容器上设的容量约束不会下沉到子任务，分组/嵌套结构必须逐层显式声明。
- ASF #15183 官方 config diff 给出三个**独立旋钮**：`parallelism = 32`（「the maximum number of task instances that can run concurrently … **regardless of scheduler count and worker count**」）、`dag_concurrency = 16`（单 DAG 所有 run 的运行实例累加）、`max_active_runs_per_dag = 16`（活跃 run 数）。三者改一个不影响其余；`pool` 是第四层（按任务集合）。
- 判据：**编排验收分列四层**（全局实例数 / 单工作流所有批次 / 活跃批次数 / 资源池槽）并逐层核对，任一层的「已限流」不能替代其余。跨版本语义会变（1.10.2 无 `pool_slots` 且优先级为「summed with downstream、highest wins」；2.2.4 引入 `pool_slots`；3.4.0 引入 deferred 占槽开关与自定义 weight rule），引用具体数值必须**绑定版本**，不把某版本默认值写成通用工程事实。

**提升层**：可复用 Skill（容量与排队验收清单）/ 工作流（并发预算表）/ OI 编排（扇出后的资源治理）。触发词：pool_slots、default_pool 128、weight_rule downstream、absolute、priority_weight、deferred tasks、SubDAG 不继承、parallelism 与 dag_concurrency、排队优先级、资源槽、并发预算四层。

**来源（r748C 独立实拉 2026-11-15，≥2 独立域交叉）**：
- `https://airflow.apache.org/docs/apache-airflow/stable/administration-and-deployment/pools.html`（Airflow **3.4.0 官方**，WebFetch **200 全文逐字**：limit the execution parallelism on arbitrary sets of tasks、`pool_slots` heavy/light 算例、`default_pool` 128 槽不可删、deferred tasks 占槽可选）——**第一独立域（Apache 官方规范一手）**。
- `https://airflow.apache.org/docs/apache-airflow/stable/administration-and-deployment/priority-weight.html`（Airflow 3.4.0 官方，WebFetch **200 全文逐字**：三种 weight_rule 定义、默认 downstream、32 位整数上下界、自定义策略 2.9.0 起 experimental、DecreasingPriorityStrategy 示例）——**第二独立域（同官方不同规范页）**。
- `https://lists.apache.org/thread/fojrbyb76jh6jto0xwj8qk704prfxtqo`（ASF 官方邮件归档 · commit #15183 `38ecbd6`，WebFetch **200**；**AI 摘要 60s 超时 → 前 15,000/31,653 字原文逐字，如实登记**：`parallelism=32` / `dag_concurrency=16` / `max_active_runs_per_dag=16` 三层定义、priority-weight.rst 新增 61 行三法全文、「the highest summed value wins」旧文、Pools and SubDAGs warning）——**第三独立域（官方源码变更一手 diff）**。
- `https://lists.apache.org/thread/9wwzyxt75khs92jnfn53mh06xs6rtgqv`（ASF commit #20257 `pool_slots` 文档，WebSearch 快照逐字）+ `https://airflow.apache.org/docs/1.10.2/concepts.html` · `/docs/apache-airflow/2.2.5/administration-and-deployment/pools.html` · `http://airflow.org.cn/docs/apache-airflow/3.2.0/administration-and-deployment/pools.html`（三个官方/社区版本页，WebSearch 快照逐字：跨版本语义演化核对）——**第四、五独立域（多版本归档交叉）**。
- **判非**：`pool_slots` / `default_pool` / `weight_rule` / `priority_weight` / `128 slots` / `排队优先级` 全库 `SKILL.md` **0 命中**；`资源池` 2 命中经查属 `engineering/wb-release-maintain`（发布资源清单）与 `meta/personal-ai-os`（OS 资源目录），均异命题；`choreography` / `token bucket` / `backpressure` 命中属 `engineering/ei-reliability`（重试预算与编排模式表）、`engineering/wb-subagent-delegation`（编排模式表）、豆包自留地 `engineering/wb-execute-discipline`（术语表）与 `defaults/wb-context-compressor`，**均异命题、豆包自留地 WB 0 落地**。与 `engineering/wb-subagent-delegation` r745B（trigger rules / catchup）分工：那条管「哪些上游状态允许下游跑」，本节管「有多少槽、排队时谁先跑」，互补不重述。按 rules/07「优＝加厚现有」，0 新建 / 0 合并 / 0 删除。

## 十二、扇出负载超过消费能力：背压是需求信号，不是限速（r765A · OI 编排）

> 上一节（§11）管「有多少并发槽、排队谁先跑」；本节管「当入队速率持续超过出队速率、槽与队列都要满时，压力怎么传到源头」。两者同一资源治理链的不同环：§11 是静态预算，本节是动态过载。判非：`backpressure` / `demand signal` / `request(n)` / `Little's law` / `load shedding` 在本技能既有正文 0 专节（§11 判非串提及为异命题），全库命中属异命题或豆包自留地，WB 0 落地。

**独点 1 — 背压的本质是消费者声明需求，不是生产者自我限速（reactive pull）**。Reactive Streams 官方 `Subscription` 逐字：`No events will be sent by a Publisher until demand is signaled via this method`；`Whatever has been requested can be sent by the Publisher so only signal demand for what can be safely handled`；累计需求达 `Long.MAX_VALUE` 可被当作 `effectively unbounded`。判据：① 需求信号由下游向上游传（`request(n)` 授权发 n 个），发多少由消费端的处理能力决定，不是生产者按固定速率推；② 「只请求你能安全处理的量」是硬约束——把需求声明成无界等于主动放弃背压；③ 与 throttling/rate-limit 区分：后者是生产者无论消费者闲忙都自我封顶（见 `ei-reliability` 的限流），背压是消费者驱动的按需拉取。落到编排：fan-out 的子任务领取应按「空闲 worker 数」拉取（`prefetch` 上限），不是领导者一次性把全部子任务注入队列。

**独点 2 — 无界队列把速率失配变成 OOM，有界队列才把它变成信号**。多域一致：生产 10000/s、消费 8000/s， backlog 每秒 +2000、一小时 720 万；有界缓冲把「内存无限涨」变成「满了必须 block/drop/shed」。缓冲定容用 Little's law：`in-flight = 到达率 × 系统内停留时间`；若 2000 req/s 下最多容忍 500ms 排队，队列应≤约 1000 项，再大只是没人等的延迟。四策略按数据类型选：block/pull（每条都不能丢，如文件/ETL）· drop old/new（遥测/实时帧/位置，陈旧即无价值）· sample/aggregate（极端量级日志）· reject early（用户请求，边缘 429/503 + `Retry-After`，快失败优于慢超时）。事件循环内 **不能** 用阻塞 put 做背压（会死锁整个 loop），必须靠有界 channel + 显式 reject/drop 或异步拉取。

**独点 3 — 压力必须传到真正源头，且背压只管瞬时过载、不管容量不足**。逐层背压：任何一层「吸收压力却不再向上游传」就变成下一个无界缓冲；gRPC/HTTP2 用 `WINDOW_UPDATE` 接收窗口把流控跨网络传（gRPC 官方：`the gRPC framework will wait before returning from a write call`，并警告同步读写双方都大量写不读会 **deadlock**）。与熔断器分工：背压管**流速**，熔断器（见 `ei-reliability` §15）判定服务已失败后**切断全部流量**， Resilience 管线两者都要。联邦/跨组织边界（外部 webhook 进入）不是流控而是 rate-limit 合约。边界声明：持续需求高于产能是**容量规划问题**，背压/卸载只是桥接不是解药；削掉的压力若源头不配合重试退避（jitter + 重试预算）只是把踩踏搬个位置。

**落地形态**：8 岗路由 fan-out 与并发委派时，工作队列一律有界 + 空闲 worker 按 `prefetch` 拉取；满队列按「数据能否 replay/是否实时」选 drop/reject，禁止无界 `LinkedBlockingQueue` 或 `Promise.all(unbounded[])`；验收报出每段的队列上限（按 Little's law 定）、满时策略、监控项（队列深度 + 最旧项 age，不盯 CPU）、以及压力能否回传到源。

**来源（r765A 独立实拉 2026-11-19，≥2 独立域一手交叉）**：
- `https://www.reactive-streams.org/reactive-streams-1.0.4-javadoc/org/reactivestreams/Subscription.html`（Reactive Streams 1.0.4 规范官方；WebFetch 200 逐字：`No events will be sent ... until demand is signaled via this method` / `only signal demand for what can be safely handled` / `effectively unbounded`）——第一独立域·规范一手。
- `https://grpc.io/docs/guides/flow-control/`（gRPC 官方 Flow Control，last modified 2023-10-05；WebFetch 200 逐字：`wait before returning from a write call` / `the receiver has more capacity` / 同步读写双方 deadlock warning）——第二独立域·框架官方。
- 交叉快照：`stackpractices.com/patterns/back-pressure-pattern`（bounded buffer / request(n) / Kafka max.poll.records+pause / 缓冲区按 p99 定容）、`designrounds.in/learn/backpressure`（10000 vs 8000 算例 / Little's law 1000 项 / Netflix-Envoy adaptive concurrency）、`inferensys.com/.../backpressure-handling`（DROP_OLDEST vs DROP_LATEST / edge load shedding）——第三域群，快照非一手不冒充。
- **失败与降级如实登记**：官方规范页只取 demand 语义，未取完整 TCK 规则全文；背压数值算例（720 万/1000 项）来自二手教学域，只取定性量级与 Little's law 公式，不作为生产定值。
- **判非**：`backpressure` / `request(n)` / `Little's law` / `load shedding` 在本技能正文 0 专节；全库命中均属异命题或豆包自留地（`wb-execute-discipline` 术语表 / `wb-context-compressor`），**豆包自留地 WB 0 落地**。与 §11（静态并发预算）互补不重述；与 `ei-reliability` 限流（生产者侧封顶）按「谁驱动速率」分工。按 rules/07「优＝加厚现有」，0 新建 / 0 合并 / 0 删除。
- **未采纳**：Reactive Streams TCK 完整规则集、Project Reactor/Akka 具体 API 代码、Kafka `pause()/resume()` 逐行实现、Envoy adaptive concurrency 算法参数（只取可落编排纪律的判据）。

## §13 r777A · 编排即协调控制循环（reconcile loop）：level-triggered 而非 edge-triggered

> 实拉来源见本节末。适用于本体系 fan-out/多 agent 编排、GitOps 式收敛、任何「声明期望→驱动现状逼近」的自动化。

- **★编排的正确心智模型是「非终止的控制循环」，不是「执行一串动作」**：官方原文「a *control loop* is a non-terminating loop that regulates the state of a system」，controller「watch the state of your cluster, then make or request changes where needed… tries to move the current cluster state closer to the desired state」。对象用 `spec` 表期望、`status` 报现状。⇒ 编排纪律固定三动作 observe→diff→act，且没有「完成退出」——只要控制体还在运行就持续纠偏；把一次性脚本当编排会丢掉自愈。官方「your cluster never reaches a stable state… as long as the controllers are running and able to make useful changes, it doesn't matter if the overall state is stable」⇒ 验收看「是否在收敛」而非「是否静止」。
- **★level-triggered：按当前状态决策，不按触发事件决策，这是丢事件/重启不丢正确性的根因**：level 派「reacts to the current state」，丢一个事件下次 observe 会重新看到、自动补齐；edge 派「reacts to event」丢事件即永久失步、须重放事件日志。watch 事件只是「something changed, look again」的提示、不是「做什么」的指令——reconciler 不消费 event payload，先 `client.Get()` 读最新状态再从那里算。⇒ fan-out 编排禁止把「处理进度/是否已处理」存成内存 flag（内存态重启即丢、且资源被重投时对错乱），须把进度落成可观测的 status 子资源（observedGeneration/conditions/lastTransitionTime）；把 edge 逻辑塞进 level 控制器是最常见引入的错误。
- **★一次 reconcile 只处理一个 key 且必须幂等 + 可乱序/迟到/读旧缓存**：controller-runtime 的 `Request` 只带 namespace/name 键，`workqueue` 对同对象多次更新去重、worker 一次取一个 key；幂等=「create if missing / update if different / do nothing if converged」，跑两次=跑一次。返回 `Result{}` 成功忘掉 key、`Requeue:true` 立即再排（受 rate limiter）、`RequeueAfter:30s` 定时轮询外部系统（绕过 rate limiter）、`err` 指数退避重排（默认 base 5ms/翻倍/cap 1000s，全局 10/s burst 100）。⇒ 常见新手 bug 是「返回 err 当重试」而非 `RequeueAfter`；外部云 API 副作用本身也必须幂等，否则控制循环正确但副作用重复。乐观并发（resourceVersion / 409 Conflict 后 reread+retry）解决多 controller 竞争同一对象。
- **★收敛失败与「reconcile 不解决什么」要写进声明**：convergent = 反复 reconcile 最终逼近期望，与起始状态无关。不收敛三类=期望不可达（replicas:100 但 20 节点每 Pod 16 CPU）、期望自相矛盾（replicas:5 + PDB minAvailable:10）、世界非幂等（动作改变期望本身）。reconcile 不保证：stateful 一致性（只能保 5 个 Pod 在跑、不保其 DB 状态一致）、应用级不变量（web 不得先于 DB 迁移启动）、跨集群一致性（单集群是边界）、时限保证（eventually consistent，无「T+5s 必到位」）。⇒ 规格把这些交给 init container/readiness probe/admission policy/GitOps 外部系统，别指望 reconcile 兜住；排障先读 controller events 与 status.conditions（「controller has logged what it is waiting for」），不要直接改运行态对象——reconciler 会把它改回 spec（「kubectl edit 在运行对象是临时的，这是设计不是 bug」）。
- **判非/去重**：`reconcile` / `level-triggered` / `edge-triggered` / `控制循环` / `期望状态` / `observedGeneration` 在本技能与 wb-subagent-delegation 正文 0 专节；与 §12 背压（消费者驱动速率）、§11 静态并发预算、wb-subagent-delegation 的 Airflow 重试/僵尸/Asset 事件均为异命题（那些管失败恢复与调度语义，本节管「声明期望→持续纠偏」的控制模型）。与 `wb-debug-loop` 期望状态断言为互补（那条是个别动作后的 verify，本节是全局收敛模型）。按 rules/07「优＝加厚现有」，0 新建 / 0 合并 / 0 删除；**豆包自留地 `wb-execute-discipline` / `wb-context-compressor` WB 0 落地**。
- **来源与诚信**：① `https://kubernetes.io/docs/concepts/architecture/controller/` — Kubernetes 官方一手 WebFetch 200 全文逐字（control loop 定义 / spec 期望 status 现状 / Job 控制器经 API server 间接控制 / direct control / desired vs current「never reaches a stable state」/ 简单多控制器 / 多个 controller 用 label 区分对象；Last modified 2024-09-01）——**第一独立域·官方一手**；② `https://www.kbytechnologies.com/lexicon/level-triggered-reconciliation` — 一手全文逐字（level vs edge 定义 / 丢事件与重复 create 的后果 / read-your-writes 与 resourceVersion / resync 抖动 10%/thundering herd / 把 edge 逻辑塞进 level 控制器的失败模式）——**第二独立域**；③ `https://runbook.academy/courses/kubernetes/lessons/kubernetes-i-06-desired-state-and-reconciliation` + `https://devopsbeast.com/courses/k8s-architecture-chaos/architecture-mental-model/reconciliation-loops` + `https://k8s-notes.home.liskl.com/controllers` + `http://www.golinuxcloud.com/kubernetes-reconcile-loop-explained` — 四独立一手交叉（收敛失败三类 / informer+workqueue+rate limiter 管线 / RequeueAfter 四返回值与默认参数 / status 规则 observedGeneration+conditions / 409 Conflict 重读重试）。数值参数（5ms/1000s/10-per-sec/10% 抖动）挂 controller-runtime 与第三方口径，不写成普适常量；官方 controller 页未逐字给 level-triggered 术语，该术语取 kbytechnologies/devopsbeast 一手并如实登记。
- 提升层：工作流 / 编排。触发词：reconcile loop、协调控制循环、level-triggered、edge-triggered、期望状态 vs 现状、spec/status、observedGeneration、幂等收敛、RequeueAfter、丢事件自愈、informer+workqueue、read-your-writes、GitOps 收敛、编排不是执行一串动作。

## §14 r781A · 编排器多实例的主节点选举：Lease + 乐观并发，而非抢内存锁

> 实拉来源见本节末。适用于本体系 8 岗编排器被多副本部署、任何「同一时刻只允许一个 active 编排者执行写动作」的场景。与 §13 reconcile 分工：那节管「声明期望→持续纠偏」的控制模型，本节管「多个同构副本里谁有资格当那个纠偏者」。

- **★选主的真相在共享租约 + 乐观并发，不是本地布尔标志**：Kubernetes 官方 Lease 页逐字「leases ... provide a mechanism to lock shared resources and coordinate activity between members of a set」，Lease 是 `coordination.k8s.io` API 组的轻量对象，承载 `holderIdentity`（当前 leader 身份）、`acquireTime`、`renewTime`、`leaseDurationSeconds`、`leaseTransitions`（易主次数）。协调选主页逐字「When the Lease does not exist or has expired (current time > `renewTime` + `leaseDurationSeconds`), candidate instances attempt to update the Lease with their identity. Kubernetes relies on **optimistic concurrency control** via the object's `resourceVersion`: **only one update succeeds due to version mismatch on concurrent attempts**. The instance whose update is accepted becomes the *leader*」。⇒ 编排纪律：多副本部署的 leader 判定必须落在**共享、可比对版本号的租约对象**上，禁止用「进程内存里的 `is_leader=True`」或「谁先启动谁当主」——后者在并发/重启时必然双主。租约字段固定四栏=holderIdentity / renewTime / leaseDurationSeconds / transitions，再加 resourceVersion 做 CAS。
- **★续约周期与过期判定是两条独立参数，且 leader 要按半租期主动续**：官方逐字「the leader periodically renews its Lease by updating the `renewTime` field (for example, performing renewal every `leaseDurationSeconds` ÷ 2, in order to avoid conflicts when the Lease is about to expire)」；「If the current leader fails to renew the Lease within the selected timeout period, the remaining candidates compete to acquire leadership」；候选者「should wait this long plus a small grace period before attempting to acquire an expired lease」。⇒ 规格写清三个量=租约有效期 / 续约周期（约半租期）/ 过期后 grace，验收断言「leader 停更后，新主在 有效期+grace 内产生」；续约周期内不得反复抢锁（制造抖动），过期后不得无人接管（availability 空洞）。与 r757B/ei-reliability 的 fencing token 互补：租约选主解决「谁当主」，fencing 解决「旧主没意识到自己已不是主时仍写资源」——两者须叠加，选主不是互斥的完整解。
- **★版本 skew 场景要确定性选主，不能让「随便一个活着的副本」上台**：Kubernetes v1.37 `CoordinatedLeaderElection`（Beta，默认关，需 `CoordinatedLeaderElection` feature gate + `coordination.k8s.io/v1beta1`）官方逐字「allows control plane components to **deterministically select a leader** ... useful to satisfy Kubernetes version skew constraints during cluster upgrades」；唯一内置策略 `OldestEmulationVersion`「preferring the leader with the lowest emulation version, followed by binary version, followed by creation timestamp」；候选通过 `LeaseCandidate` 登记 identity / binary version / emulation version。⇒ 编排纪律：滚动升级期间若「任意存活副本都能当主」，新版本副本上台可能与旧版本状态/协议不兼容；选主规则须可声明「优先谁」，并把版本/创建时间作为 tie-break。注意该特性默认关闭且绑 v1.33+，引用须带版本号不写成普适默认。
- **★主动释放锁可缩短切换延迟，但属 alpha 且默认关；实例身份靠名称防碰撞**：Lease 页 `ControllerManagerReleaseLeaderElectionLockOnExit`（v1.36 Alpha，默认关）逐字「actively releases its leader election lock during leader transitions, rather than waiting for the lock's TTL to expire. This allows a new leader to be elected more quickly, reducing leader transition latency」。API server identity（v1.26 Beta，默认开）用 Lease 发布身份，「if you do use a Lease, it's a good practice to define a name for the Lease that is obviously linked to the product or component」；「select a name prefix and pick a mechanism (such as hash of the name of the Deployment) to avoid name collisions for the Leases」。⇒ 交接延迟分两档=等 TTL 过期（长）vs 主动释放（短，需 feature gate）；编排器上线须先规划 Lease 命名（绑产品名 + Deployment 名 hash 前缀）避免多套系统互相踩租约。API server identity 的「同名新实例接管既有 Lease 而非新建」说明身份应由稳定标识推导而非随机生成。
- **判非/去重**：`leader election` / `Lease` / `holderIdentity` / `选主` 在本技能与 wb-subagent-delegation 正文 0 专节；wb-debug-loop §r631C「选主后定时器不重挂」为 HA 切换后的**等待态 re-arm** 异命题（那条管切主之后，本条管怎么选出主），ci-context「按 workflow 类型选主指标」与 distill-cat「主要矛盾」均为子串误命中。与 §11 静态并发预算、§12 背压、§13 reconcile 正交（那些管资源/流速/纠偏，本节管副本间的 leader 资格）。**豆包自留地 `wb-execute-discipline` / `wb-context-compressor` WB 0 落地**。按 rules/07「优＝加厚现有」，0 新建 / 0 合并 / 0 删除。
- **来源与诚信**：① `https://kubernetes.io/docs/concepts/architecture/leases/` — Kubernetes 官方一手 WebFetch 200 全文逐字（Lease 定义 / holderIdentity+acquireTime+renewTime+leaseDurationSeconds+leaseTransitions / node heartbeat / leader election / lock release on exit v1.36 alpha / API server identity v1.26 beta / Lease 命名防碰撞；Last modified 2026-03-31）——**第一独立域·官方一手**；② `https://kubernetes.io/docs/concepts/cluster-administration/coordinated-leader-election/` — Kubernetes 官方一手 WebFetch 200 全文逐字（resourceVersion 乐观并发 only-one-update-succeeds / 过期判定式 / 半租期续约 / LeaseCandidate / OldestEmulationVersion 确定性选主 / feature gate 与 v1beta1 前置；Last modified 2026-08-05）——**第二独立页·官方一手**。两页同域名但主题互补（Lease 原语 vs 协调选主策略），如实登记为「同官方两页」而非两独立厂商；续约「÷2」与 grace 为官方示例口径，不写成跨系统常量。
- 提升层：编排 / 多副本一致性。触发词：leader election、主节点选举、Lease、holderIdentity、renewTime、leaseDurationSeconds、leaseTransitions、resourceVersion 乐观并发、only one update succeeds、半租期续约、过期 grace、fencing token 互补、CoordinatedLeaderElection、OldestEmulationVersion、LeaseCandidate、版本 skew 选主、主动释放锁、leader transition latency、Lease 命名防碰撞。

## 十六、Actor 模型编排：无共享状态 + 每 actor 串行信箱（r789A｜2026-11-22 实拉）

> 与 §十一静态并发预算（发多少）、§十二背压（流速）、§十三 reconcile（纠偏）、§十四选主（谁当主）、§十五删除（怎么删）正交：那些管「资源/流速/资格/删除」，本节管「并发计算单元本身怎么建模」。来源：Autonomy 官方 actors 页 + UIUC Agha 团队 Actors 综述双一手 WebFetch/WebSearch 逐字。

- **★四要素=地址+信箱+私有状态+行为；单 actor 一次只处理一条消息，故状态天然安全无需加锁**：官方逐字「Actors are lightweight, stateful objects that communicate using messages. Each actor has: A unique address ... A mailbox where incoming messages queue up and wait to be processed. Internal state that only this actor can access or modify. Behavior, logic that defines how this actor reacts to each message it receives」；「Each individual actor processes only one message at a time. Messages wait in the actor's mailbox and are handled sequentially. This means you never need to worry about two threads modifying an actor's state simultaneously; it simply can't happen」；「No shared state ... This eliminates entire classes of concurrency bugs like race conditions and deadlocks. Actors can only influence each other by sending messages」。UIUC 综述补四语义属性：state encapsulation / atomic execution of a method in response to a message / fairness in scheduling and delivery / location transparency。⇒ 编排纪律：员工/agent 建成有状态 actor，状态私有、跨员工只靠消息；并行发生在 actor 之间而非内部，与 §十一给单员工加并发预算是两层——给一个 actor 加线程反而破坏其串行安全假设。

- **★异步发送+位置透明+空闲不耗 CPU，是多常驻员工调度的关键**：官方逐字「When Actor A sends a message to Actor B, it doesn't have to wait for B to process it or respond ... A can continue with its work immediately. This non-blocking communication allows actors to work concurrently without waiting on each other」；「Sending or receiving a message from another actor looks the same whether that other actor is running on the same machine or across the network. This makes it natural to distribute work and scale horizontally」；「When an actor is idle and there are no messages in its mailbox, it consumes no CPU ... the actor runtime automatically gives the CPU core to a different actor that has a new message to process」。⇒ 落地：员工 A 委派员工 B 不等回执即可继续；本地/远程同一发送接口，横向扩容不改编排代码；LLM/工具等待期让出 CPU 给别的 actor，故可常驻数千有状态员工不空转。与 r738A「编排代码确定性可重放、副作用进 Activity」叠加：确定性约束落在行为函数，等待/调度交给 actor runtime。

- **★消息无到达顺序保证，要 FIFO 得显式建队列 actor；locality 限定只能给「已知/消息带来/自己创建」的地址发**：UIUC 综述逐字「the path a message takes, as well as network delays it may encounter, are not specified. Thus the arrival order of messages is indeterminate」；维基 Actor model 逐字「Hewitt argued against adding the requirement that messages must arrive in the order in which they are sent ... If output message ordering is desired, then it can be modeled by a queue actor」；locality「an actor can send messages only to addresses that it receives in the message, addresses that it already had before it received the message, and addresses for actors that it creates while processing the message」，resumption/continuation 地址随消息传递以构造「arbitrarily variable topological relationships」。⇒ 规格须写明：① 需要有序处理的员工链显式经队列 actor，不假设 mailbox 保序；② 回信目标作为地址随消息传（resumption 模式），不靠全局共享回调表；③ actor 名全局唯一不可猜、可经消息传递获知——capability 式寻址，别用可枚举序号当地址（与 SI 模块 BOLA「不可预测 ID」同向、异命题不混写）。

- **判非/去重**：`Actor 模型` / `mailbox` / `无共享状态` / `位置透明` / `有状态 worker` 全库 SKILL.md 正文 0 命中；`worker` 在 §五步协议为「AI 员工」业务称谓、r761A 为 Airflow map 实例，均异命题子串。与 r738A Temporal（确定性重放/幂等键）、r785A finalizer（怎么删）正交，本节取「并发单元建模」新轴。**豆包自留地 `wb-execute-discipline` / `wb-context-compressor` WB 0 落地**。按 rules/07「优＝加厚现有」，0 新建 / 0 合并 / 0 删除。

- **来源与诚信**：① `https://autonomy.computer/docs/applications/actors` — Autonomy 官方一手 WebFetch 200 全文逐字（四要素 / no shared state 消除 race&deadlock / 串行信箱 / 异步非阻塞 / location transparency / 空闲零 CPU / stateful worker 案例）——**第一独立域·官方一手**；② `https://osl.cs.illinois.edu/media/papers/karmani-2011-actors.pdf` — UIUC Open Systems Laboratory 综述 Karmani & Agha《Actors》WebSearch 全文逐字（定义 / 四语义属性 / 到达顺序不定 / locality / resumption / queue actor）——**第二独立域·学术论文一手**；③ Wikiwand/Wikipedia 演员模型条目 WebSearch 逐字交叉（1973 Hewitt 提出 / 地址即 mail address / 私有状态间接互影响避免基于锁同步）。位置透明与「零 CPU」为 Autonomy 运行时实现口径，不写成所有 actor 框架的普适保证。

## 十五、finalizer 两阶段删除编排（r785A｜2026-11-20 实拉）

> 与 §十三 reconcile（纠偏循环）、§十四 leader 选主（谁当主）正交：那两节管「怎么建/怎么纠/谁来管」，本节管「怎么删」——删除是**两阶段协议**不是一个 delete 信号。来源：Kubernetes 官方 finalizers 页 + API concepts「资源删除」页双一手 WebFetch 200 全文逐字。

- **★删除是两阶段：先打标（deletionTimestamp）再清空 finalizers，最后才真删**：官方逐字「When you tell Kubernetes to delete an object that has finalizers specified for it, the Kubernetes API marks the object for deletion by populating `.metadata.deletionTimestamp`, and returns a `202` status code (HTTP "Accepted"). The target object remains in a terminating state while the control plane, or other components, take the actions defined by the finalizers. After these actions are complete, the controller removes the relevant finalizers... When the `metadata.finalizers` field is empty, Kubernetes considers the deletion complete and deletes the object」。中文官方「当你 delete 资源时，操作将分两个阶段进行：1. 终结（finalization） 2. 移除」「当最后一个终结器也被移除时，资源才真正从 etcd 中移除」。**finalizer 只是键列表不是代码**（「Finalizers don't usually specify the code to execute. Instead, they are typically lists of keys on a specific resource similar to annotations」），控制器看到 deletionTimestamp 后执行清理、逐条满足条件就摘除该键。⇒ 编排纪律：凡编排器曾创建外部资源（云资源/租约/订阅/影子对象），删除主对象前必须先登记 finalizer 挂清理钩子，否则留下孤儿；202 Accepted 只是「受理删除请求」不是「已删完」，验收断言 finalizers 是否清空、依赖对象是否已清理，不是断言 delete 调用返回成功。与 r743B outbox「写与发封装同入口」同向：删与清理也必须同一入口登记。

- **★删除期约束不可逆，故删除入口必须幂等可重入**：官方逐字「You can remove existing finalizers (deleting an entry from the `finalizers` list) but you cannot add a new finalizer. You also cannot modify the `deletionTimestamp` for an object once it is set」「After the deletion is requested, you can not resurrect this object. The only way is to delete it and make a new similar object」；自定义 finalizer 名「must be publicly qualified finalizer names, such as `example.com/finalizer-name`. ... the API server rejects writes」⇒ 三条硬约束写进删除规格：① 删除期只能减 finalizer 不能加；② deletionTimestamp 一旦设不可改（重启/重试后从该时间戳续做清理，不是重发 delete 期待加速）；③ 对象不可复活，误删只能重建相似对象（故 finalizer 的清理动作须幂等且对同一对象可重入）。finalizer 名绑域名限定，避免自造裸名被 API 拒写。与 r738A「重试是战术恢复是策略、外部历史判资格」呼应：deletionTimestamp 就是那外部历史。

- **★finalizers 之间无强制顺序（共享字段可被任意重排），顺序化会死锁；卡住时禁止手工摘**：中文官方逐字「一旦设置了 `.metadata.deletionTimestamp`，作用于终结器的外部控制器可以在任何时间以任何顺序开始执行它们的清理工作。终结器之间**不存在**强制的执行顺序，因为这会带来卡住 `.metadata.finalizers` 的重大风险。`.metadata.finalizers` 字段是共享的：任何有权限的参与者都可以重新排序。如果终结器列表是按顺序处理的，那么这可能会导致这样一种情况：在列表中负责第一个终结器的组件正在等待列表中稍后负责终结器的组件产生的某些信号（字段值、外部系统或其他），从而导致死锁」。官方 finalizers 页警告「In cases where objects are stuck in a deleting state, avoid manually removing finalizers to allow deletion to continue. Finalizers are usually added to resources for a reason, so forcefully removing them can lead to issues in your cluster. This should only be done when the purpose of the finalizer is understood and is accomplished in another way (for example, manually cleaning up some dependent object)」。owner reference 段：删 Job 时 Kubernetes 用 owner references（不是 labels）判定哪些 Pod 需清理，且「finalizers can block the deletion of dependent objects, which can cause the targeted owner object to remain for longer than expected」⇒ 纪律：每个清理钩子写成**可乱序、幂等、无相互信号依赖**的独立动作，不按列表位置编排；卡住先查 owner 与依赖对象两侧的 finalizers 找真因，不靠强摘掩盖。强制删除（`ignoreStoreReadErrorWithClusterBreakingPotential`，Beta since v1.37 默认启用但底层需 Alpha feature gate `--feature-gates=AllowUnsafeMalformedObjectDeletion=true` + `unsafe-delete-ignore-read-errors` 权限）「会忽略终结器（Finalizer）约束，并跳过前置条件检查」，仅用于损坏对象不可读取，不当常规逃生阀——引用绑版本，不写成普适默认。

- **判非/去重**：`finalizer` / `deletionTimestamp` / `两阶段删除` / `owner reference 清理` 全库 SKILL.md 正文 0 专节；`强制删除` 在 ci-context 命中为 pod-lifecycle 优雅终止（§18 SIGTERM 排空，异命题——那条管「怎么优雅停服务」，本条管「删对象前怎么保证资源清干净」）。与 §13 reconcile「期望态收敛」互补：reconcile 的期望态通常不是「不存在」，删除是它的特殊终点态，需独立协议。**豆包自留地 `wb-execute-discipline` / `wb-context-compressor` WB 0 落地**。按 rules/07「优＝加厚现有」，0 新建 / 0 合并 / 0 删除。

- **来源与诚信**：① `https://kubernetes.io/docs/concepts/overview/working-with-objects/finalizers/` — Kubernetes 官方一手 WebFetch 200 全文逐字（两阶段删除 / 202 / deletionTimestamp / 不可加新 finalizer / 不可改 timestamp / 不可复活 / qualified name / pv-protection / owner references 判定 / 卡住禁手工摘 / 强制删除警告）——**第一独立页·官方一手**；② `https://kubernetes.io/zh-cn/docs/reference/using-api/api-concepts/` — Kubernetes 官方中文一手 WebFetch 200 全文逐字（「资源删除」两阶段 / 无强制顺序 / 共享字段可重排 / 顺序化死锁 / 最后一摘才从 etcd 删 / 强制删除 Beta v1.37 与 Alpha feature gate 与权限）——**第二独立页·官方一手**。两页同域名主题互补（对象语义 vs API 删除协议），如实登记为「同官方两页」而非两独立厂商；「÷2 半租期」类示例口径与具体 feature gate 状态绑版本，不写成跨系统常量。


## 十七、工作流确定性重放编排（r793A｜2026-11-22 实拉）

> 与 §十三 reconcile（纠偏收敛）、§十四 leader 选主（谁当主）、§十五 finalizer（怎么删）正交：那三节管「状态如何收敛/谁来管/怎么删」，本节管「多步骤员工工作流在崩溃后靠重放续跑时，代码凭什么保证每次重放走出同一序列」。来源：Temporal 官方 Workflow Definition / Python SDK sandbox / safe-deployments 多页 WebFetch 200 全文逐字。

- **★确定性 = 同一输入必须产生同一序列的 Workflow API 调用，非确定操作一律下沉到 Activity**：官方逐字「A critical aspect of developing Workflow Definitions is ensuring that they are deterministic. Generally speaking, this means you must take care to ensure that any time your Workflow code is executed it makes the same Workflow API calls in the same sequence, given the same input」；非确定来源逐字「To handle non-deterministic operations like API calls, LLM/AI invocations, database queries, and other external interactions, put them in Activities. Activities execute outside the replay path and are automatically retried so they don't cause non-determinism errors」。判据：员工工作流里凡是调 LLM、查库、发消息、取当前时间、取随机数——全部沉到 Activity（沙箱外的可重试单元），编排层只保留确定性步骤；把 LLM 调用写进编排主干 = 重放时可能产生不同 Command 序列甚至重复副作用。与 r738A Temporal「幂等键/重试是战术恢复是策略」互补：那条管失败后怎么恢复，本条管恢复重放凭什么不走样。

- **★重放是「重发 Command 比对 Event History」，不是「重跑业务逻辑」**：官方逐字「use of certain Workflow APIs in the function is what generates Commands. Commands tell the Temporal Service which Events to create and add to the Workflow Execution's Event History. When the Workflow's code replays, the Commands that are emitted are compared with the existing Event History. If a corresponding Event already exists within the Event History that matches that command, then the Execution progresses」；例子逐字「using an SDK's Execute Activity API generates the ScheduleActivityTask Command ... that Command is compared with the Event that is in the same location within the sequence」，不匹配即「non-deterministic error」。⇒ 员工工作流的正确性单位是 Command 序列与历史事件逐位对齐，不是「函数体执行一遍结果对」；验收用 replay testing——拿历史事件喂当前代码逐条比对（官方「Replay testing takes one or more existing Event Histories that ran against a previous version of Workflow code and runs them against your current Workflow code, verifying that it is compatible」），而不是只在理想样例上跑通。

- **★会产生 Command 的 API 调用不可重排/新增/删除（除非走版本化）；不产生 Command 的调用才安全**：官方列出产生 Command 的调用包括「Starting or cancelling a Timer / Scheduling or cancelling Activity Executions (including local Activities) / Starting or cancelling Child Workflow executions / Signalling or cancelling signals to external Workflow Executions / Scheduling or cancelling Nexus operations / Ending the Workflow Execution in any way / Upserting Workflow Search Attributes / Upserting Workflow Memos / Running a SideEffect or MutableSideEffect」，这些「must not be reordered, added, or removed without proper Versioning techniques」；可安全改动的是「input parameters, return values, and execution timeouts of Child Workflows and Activities（但改 types 或 IDs 不安全）」「duration of Timers（部分 SDK 改成 0 不安全）」「add/remove 不产生 Command 的 API 如 GetInfo」。判据：改员工编排步骤顺序 = 高风险必须版本化；只改 Activity 入参/超时 = 低风险可灰度；记不住这张清单就一律当高风险。

- **★沙箱只是「帮助发现」非「完全隔离」，版本演进靠 pin 或 patch 而非直接改在跑的工作流**：Python SDK 官方逐字「The Temporal Python SDK sandbox ... help prevent non-determinism errors ... is not completely isolated, and some libraries can internally mutate state, which can result in breaking determinism」；非确定的库调用被代理对象拦截，全局状态用 exec 隔离、依赖默认从沙箱外 pass through（只应 pass「已知无副作用」模块）。版本化两法逐字「Worker Versioning: keep Workers tied to specific code revisions, so that old Workers can run old code paths and new Workers can run new code paths」与「Versioning with patching: make sure your code changes are compatible across versions」；patch 三步「Use Patched to patch in new code and run it alongside the old code / Remove the old code and apply DeprecatePatch / Once all old Workflows have left retention, remove DeprecatePatch」。⇒ 长生命周期员工工作流改步骤时：① 新执行用新版本、在跑的继续旧版本（pin 或 patch），不直接覆写；② 沙箱检测到非确定即让该 Task 失败、修好代码才继续（官方「The Workflow will not progress until the code is fixed」）——把「fail closed 等修复」写进规格，不让非确定步骤静默带病重放。与 SI 模块「沙箱不是安全边界」同向、异命题（那条管安全隔离，本条管确定性）。

- **判非/去重**：`工作流确定性` / `非确定性错误` / `Event History` / `Command 比对` / `Worker Versioning` / `SideEffect` 在 OI 本体 SKILL.md 0 专节；`replay` 命中全在豆包自留地 `wb-context-compressor`（重放 payload 做 staging 验证、崩溃恢复双保证，异命题——那条测输入重放，本条是编排代码重放保证 Command 序列一致）与 `wb-max-token-saver`（O(n²) 历史重放，异命题）。与 r738A Temporal 同技术但不同轴：r738A 取幂等键/恢复策略，本条取确定性约束与版本化，互补不并存新层。豆包自留地 `wb-execute-discipline` / `wb-context-compressor` WB 0 落地。按 rules/07「优＝加厚现有」，0 新建 / 0 合并 / 0 删除。

- **来源与诚信**：① `https://docs.temporal.io/workflow-definition` — Temporal 官方一手 WebFetch 200 全文逐字（deterministic constraints / 可安全与不安全改动清单 / 产生 Command 的 API 全集 / Command 与 Event History 逐位比对 / non-deterministic error 两成因 / 内联随机分支反例 / 两版本化策略 / patch 三步 / Worker 故障不由工作流处理）——第一独立页·官方一手；② `https://docs.temporal.io/develop/python/python-sdk-sandbox` — Temporal 官方 Python SDK sandbox 页 WebFetch 200 全文逐字（沙箱两组件 global state isolation + restrictions / 非完全隔离 / passthrough 只放已知无副作用模块 / skip sandboxing 三法 / 非确定即 fail task 直到修代码）——第二独立页·官方一手（不同文档）；③ `https://docs.temporal.io/develop/safe-deployments` 与 `https://docs.temporal.io/develop/typescript/workflows/basics` WebSearch 逐字交叉（replay testing 用历史喂当前代码校验 / Date.now 与 Math.random 替换为确定性版 / WeakRef 移除因 GC 不确定）。同厂商多页，如实登记为「同官方三页主题互补」而非多厂商交叉；Timer 改 0/-1 的不安全口径绑 SDK，不写成跨系统常量。
## DAG 调度：拓扑序只定依赖方向，就绪队列才定执行顺序（r795I 独立实拉 2026-11-22，≥2 独立域一手交叉，3 独点）

§r785A 并发四层与 weight_rule 管「资源槽怎么分」，本章补**调度器内核**：入度计数、环检测、失败传播，以及「topo_order[i] 不等于第 i 个执行」这一常见误读。

**独点1** 入度/环判据：维护 `indeg[v]` 与 `S={v | indeg[v]==0}`，每消费边 `u→v` 执行 `indeg[v]--`，仅降为 0 才入队；结束断言 `len(order)<|V|` → 报环。复杂度 O(|V|+|E|)。UPenn 讲义逐字：保留「count of the arrows still pointing into it」，剩点无 0 入度则必有环。

**独点2** 顺序≠执行判据：拓扑序只保证每条边前向，同层多源可任选（讲义原文无边时 n! 个拓扑序），因此 `topo_order[i]` 不等于第 i 个被执行的任务；真实执行由就绪队列 + worker / Pool 槽位决定，入队 ≠ 立即执行。

**独点3** 失败传播判据：Airflow 默认 `all_success` 下上游 failed 或 skipped 会级联跳过下游；汇合节点须显式 `none_failed_min_one_success` 才是「任一支成功即继续」。重跑边界须限定在失败节点及其下游依赖闭包，不触碰闭包外已成功节点（此条为工程推断，官方页只直接支持 trigger rule 与 depends_on_past）。

- **判重：`拓扑排序`/依赖调度正文在本体 0 专节；`DAG`/`拓扑` 命中是 Airflow 资源配额与 actor model 语境，异命题；与 §r785A 并发四层、§r793A Temporal 确定性分工不复用。豆包自留地 WB 0 落地。**
- **来源与诚信**：https://www.engineering.upenn.edu/~cit5920/knowledge/objects/graphs-and-trees/dags-and-topological-order（UPenn CIT 5920 讲义，WebFetch 200 逐字：indegree 计数 / 环判定 / n! 个拓扑序 / O(|V|+|E|)）；https://airflow.apache.org/docs/apache-airflow/stable/concepts/dags.html（Apache Airflow 3.4.0 官方，WebFetch 200 逐字：all_success 默认 / skip 级联 / none_failed_min_one_success / depends_on_past）；https://airflow.apache.org/docs/apache-airflow/2.1.0/concepts/overview.html（Apache Airflow 官方，WebFetch 200 逐字：task queue / 发给 worker 不保证同机 / Pools 限并发）。无。 逐字全文与判非见 `references/r795I_DAG拓扑调度.md`。
## 汇合同步 barrier：Cyclic 可复用、Latch 一次性，坏一个全坏（r796I 独立实拉 2026-11-22，≥2 独立域一手交叉，3 独点）

§r795I 管 DAG 的入度计数与环检测，本章管**汇合点本身**：等到齐才放行、失败如何传播、以及和 trigger rule 的对应边界。

**独点1** 放行条件不可互换：CyclicBarrier ⇔ `getParties()` 个参与方都调 `await()` 才放行且释放后可复用（cyclic）；CountDownLatch ⇔ `getCount()==0` 放行，one-shot「count cannot be reset」，且调用 countDown 的线程不必等归零。判据——需要可复用同步点却用 Latch、或反之，判错配（Oracle Java 21 官方 API 逐字）。

**独点2** 失败传播 all-or-none：任一参与方 interrupt / timeout / barrier action 抛异常 → 其余所有等待方抛 `BrokenBarrierException`，barrier 置 broken 态；超时版额外抛 `TimeoutException`。判据——汇合点未定义 broken 态与超时出口，判「参与方不足可永久挂死」（该风险由 await 语义推出，非独立论文逐字）。

**独点3** DAG join 映射：trigger rule 决定汇合——`all_success`（默认，全上游成功）/ `all_done`（不分成败）/ `one_success`（任一成功即放行）；barrier 语义对应前两者，不对应 `one_success`（Airflow 官方逐字）。判据——把 barrier 直接等同于任意 join 判错；分布式屏障的失败传播外推须标推断（Spark barrier 章节未取到一手）。

- **判重：`屏障`/`barrier` 本体命中为 actor mailbox/其他语境，同步屏障专节 0；与 §r795I DAG 调度、§r793A Temporal 确定性分工不复用。豆包自留地 WB 0 落地。**
- **来源与诚信**：https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/concurrent/CyclicBarrier.html（Oracle Java SE 21 官方 API，WebFetch 200 逐字：全员 await 放行/可复用/BrokenBarrierException 与 broken 态）; https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/concurrent/CountDownLatch.html（Oracle Java SE 21 官方 API，WebFetch 200 逐字：one-shot count cannot be reset/await 阻塞至零/countDown 方不必等）; https://airflow.apache.org/docs/apache-airflow/stable/core-concepts/dags.html（Apache Airflow 官方，WebFetch 200 逐字：all_success 默认/all_done/one_success）。Spark Barrier Execution Mode 两页未返回正文；all-or-none 外推分布式标推断。 逐字全文与判非见 `references/r796I_汇合同步.md`。

## r800B · CQRS 读写模型分离：编排「谁写谁读」而非把读写压进一个模型（OI · 2026-11-23 实拉，≥3 独立域一手交叉，3 独点）

**这一节管什么**：前面 §11 背压、§12 reconcile、§13 Lease 选主、§16 Actor、§17 重放、DAG/barrier 都在管「多副本/多步骤怎么协调」；CQRS 补的是**数据结构层的编排分工**——写侧与读侧用不同模型，让一致性边界、扩展与安全门禁各自独立，而非一个模型兼顾两职。与 §17「确定主干/非确定下沉」同构但不同层：那条分离确定性与副作用，本条分离**更新语义与查询语义**。

### 三独点
1. **拆的是「概念模型」而非一定拆库，先判读写形状是否真的不同再决定分不分**：Fowler 逐字「At its heart is the notion that you can use a different model to update information than the model you use to read information」+「having the same conceptual model for commands and queries leads to a more complex model that does neither well」；分三层逐字「The in-memory models may share the same database, in which case the database acts as the communication between the two models. However they may also use separate databases, effectively making the query-side's database into a real-time ReportingDatabase」+「it could be that the same objects have different interfaces for their command side and their query side… But usually when I hear of CQRS, they are clearly separate models」。ThirdBrain 引 Microsoft 分两级「Separate models, one data store（最低成本，代码更清晰）」与「Separate data stores（需同步，读变最终一致）」。**判据**：先问「读写模型形状/负载/安全需求是否显著不同」，否→保持 CRUD 或仅上 ReportingDatabase；是→最低成本档起步（同库分模型），只有读负载确需独立扩展才升到分库。与 §13 选主/§11 背压分工：那些管副本与流速，本条管**读写职责边界**。
2. **命令表达业务任务、查询只回 DTO；分库后最终一致须由事件 + 幂等消费补上**：ThirdBrain 逐字「Commands change state. They should express a business task ("Book hotel room"), not a low-level data edit ("Set ReservationStatus to Reserved"). The write side carries validation, business rules and consistency. Queries never change data. They return data transfer objects (DTOs) shaped for the screen or API, with no domain logic」+「Because a database and a message broker normally cannot share one transaction, Microsoft recommends the Transactional Outbox pattern (persist the state change and the event atomically) and idempotent read-model consumers that tolerate duplicate delivery」。microservices.io 逐字「The application keeps the database up to date by subscribing to Domain events published by the service that own the data」+ 代价「Increased complexity / Potential code duplication / Replication lag/eventually consistent views」。Fowler 逐字「Having separate models raises questions about how hard to keep those models consistent, which raises the likelihood of using eventual consistency」+「If the write model generates events for all updates, you can structure read models as EventPosters」。**判据**：写侧接口须是业务任务级命令、读侧禁止域逻辑；一旦分库必须同事务落状态变更与事件（outbox）+ 读模型消费幂等，验收断言重复投递不产生重复读模型、并显式声明读侧滞后窗口的用户可见性。
3. **CQRS 只用在特定 BoundedContext，是少数场景的复杂交换，不是全局架构**：Fowler 逐字「CQRS should only be used on specific portions of a system (a BoundedContext in DDD lingo) and not the system as a whole」+「CQRS is a significant mental leap for all concerned, so shouldn't be tackled unless the benefit is worth the jump」+「so far the majority of cases I've run into have not been so good, with CQRS seen as a significant force for getting a software system into serious difficulties」+「such suitability for CQRS is very much the minority case. Usually there's enough overlap between the command and query sides that sharing a model is easier」；两个正当收益逐字「a few complex domains may be easier to tackle」与「handling high performance applications… separate the load from reads and writes allowing you to scale each independently… big disparity between reads and writes」；替代逐字「if your domain isn't suited to CQRS, but you have demanding queries… you can still use a ReportingDatabase」。ThirdBrain 同列「O/RM scaffolding cannot generate CQRS code from a schema」「users can see stale data and may act on it」「Fowler's warning: for most systems CQRS adds risky complexity」。**判据**：采用前写出「本 BoundedContext 为何不满足共享模型」的具体证据（域复杂度或读写量级差），否则拒绝；只为查询压力大则降级到 ReportingDatabase；读侧滞后可能致用户基于旧数据行动，交互层须标注新鲜度或读己之写补偿。

### 来源与诚信
- `https://martinfowler.com/bliki/CQRS.html`（Martin Fowler bliki 2011-07-14，WebFetch 200 全文逐字：定义/同库vs分库/任务式UI与事件协作/eager read derivation/eventual consistency/bounded context 限定/CRUD 多数不适用/ReportingDatabase 替代/复杂性警告）——第一独立域·概念原始权威一手。
- `https://www.thirdbrain.tech/KB-SWE/METHODOLOGY/cqrs`（ThirdBrain 知识库，WebSearch 逐字：读写分离两级/Microsoft Transactional Outbox + 幂等消费者/命令表达业务任务/收益成本清单/Fowler 警告；页末列 Microsoft Azure Architecture Center 与 Fowler 来源 2026-10-09 读）——第二独立域·架构资料汇编交叉（转述官方，立场登记）。
- `https://microservices.io/patterns/data/cqrs.html`（microservices.io 官方模式页，WebSearch 逐字：view database 订阅领域事件更新/NoSQL 优化查询/多非规范化视图/复杂度与复制滞后代价）——第三独立域·模式库一手。
- **判非**：全库 SKILL.md / module-memory 对 `CQRS`/`command query responsibility segregation`/`bounded context` 专节 0；与 §17 工作流确定性、§16 Actor、DAG 分工不复用（那些管执行协调，本条管读写模型职责）。豆包自留地 WB 0 落地。按 rules/07「优＝加厚现有」，0 新建 / 0 合并 / 0 删除。



## r804B · 一致性哈希：扩容只动 K/N 个键，虚拟节点才让它真的均匀（OI · 2026-11-25 实拉，≥3 独立域一手交叉，3 独点）

### 三独点
- **mod-N 扩容是全量洗牌，哈希环才是局部编辑**：`hash(key)%N` 在 N 变时绝大多数键改址——加一台时保住原位的概率仅 1/(N+1)、迁移 N/(N+1)（N=4 迁 80%，N=96 迁 99%）；一致性哈希把键与节点一同映射到同一环形空间 [0,2^m−1]，键顺时针遇到第一个节点即归它；加节点只接管其与前驱间的弧、删节点其弧顺延给后继，平均只迁 K/N（K 键数、N 节点数），是再平衡的理论下限，避免缓存雪崩/数据库被瞬时打穿｜Karger 等 1997 STOC《Consistent Hashing and Random Trees》原始构造（经 Vetora/Padho 两域逐字引述）+ nginx 官方 `hash key [consistent]` 指令（不加 consistent「adding or removing a server ... may result in remapping most of the keys」；加了用 ketama「only a few keys will be remapped ... higher cache hit ratio」，ketama_points=160）。
- **虚拟节点不是优化项而是必需项**：裸环少量物理节点弧长极不均（N=10 时最重/最轻可达 4–5×），节点故障整段压到单一后继；给每物理节点多个环位置（vnodes，常见 100–256）后弧长方差从 O(1/N) 降到 O(1/(V·N))、偏斜 <1.05×，故障负载散到多个后继，还能用 vnodes 数量编码异构容量（大机器多给）；Dynamo(2007) 用 128–256，Cassandra 默认曾 256（新版本降到 16 因 repair 成本），Riak 64，nginx ketama=160——数字须绑版本/实现，不可写成普适默认｜nginx 官方 upstream 模块文档 WebFetch 200 全文逐字 + Vetora/Padho/CodeCrown 三域交叉（引 Dynamo/Cassandra/Ketama 数值，立场登记为二手转述）。
- **环只决定「放哪」， membership 与复制是另外的协议**：`consistent hashing gives you placement, not membership`——谁还活着靠 gossip/健康检查；Dynamo 系沿顺时针取 N 个不同节点作副本偏好列表；变体按形状选：Jump hash（Google 2014，零状态纯算术完美均衡，但桶须编号 0..N−1、只适合末尾增删，不适配任意节点故障）、Rendezvous/HRW（每键对每节点打分取最大，无需 vnodes、小 N 优选、O(nodes) 查找）、bounded-load（Google 2017，单节点负载封顶 (1+ε)×均值、溢出顺时针顺延，治倾斜与热键）；哈希只能均衡键数、不能均衡热度，热键另需缓存/扩散策略｜Harshith《Consistent Hashing: Surviving the Resize》+ Padho 环/jump/Maglev 对比 + CodeCrown 应用清单（Akamai/DynamoDB/Cassandra/Chord/Envoy/HAProxy）三域逐字。

### 来源与诚信
- `https://nginx.org/en/docs/http/ngx_http_upstream_module.html`（nginx 官方 upstream 模块文档，WebFetch 200 全文逐字：`hash key [consistent]` 语法/1.7.2 引入/ketama 方法/删加节点 remap 范围/ketama_points=160）——第一独立域·官方实现一手。
- `https://vetoralabs.com/system-design/concepts/storage/partitioning/consistent-hashing` + `https://learn.padho.ai/wiki/consistent-hashing-ring-jump-maglev`（Vetora 系统设计概念页与 Padho 工程 wiki，WebSearch 逐字：Karger 1997 / K·N 迁移 / 100–256 vnodes / 方差 O(1/(V·N)) / mod-N 1/(N+1) 保位 / jump·HRW·bounded-load 变体——第二、三域交叉）。
- `https://harshith.in/blog/consistent-hashing` + `https://codecrown.in/distributed-systems/consistent-hashing-distributed-systems`（Harshith 工程博客与 CodeCrown 分布式专栏，WebSearch 逐字：placement≠membership / 顺时针取副本 / 热键不可被哈希修复 / Dynamo·Cassandra·Ketama·Chord 应用）——第四、五域交叉（C++ 代码段未采纳，立场登记）。
- **判非**：全库 SKILL.md / module-memory 对 `一致性哈希`/`consistent hashing` 0 专节（wb-context-compressor 仅一句「自建一致性哈希」作 session sticky，非方法论节；DLQ/扇出/背压/Lease 选主/Actor/确定性重放/CQRS 各管不同编排面）；豆包自留地 WB 0 落地。按 rules/07「优＝加厚现有」，0 新建 / 0 合并 / 0 删除。


## r807B · Process Manager 编排：显式流程状态 + 决定下一步，与 Saga 补救是正交两件事（OI · 2026-11-25 实拉，≥2 独立域一手交叉，3 独点）

**独点1** Saga 与 Process Manager 是两个不同职责、可共存，别混成一个词：Saga = 一串各服务本地事务 + 配套补偿（compensating transaction），失败时语义撤销已完成步骤，**补偿不是回滚**——原交易已提交，退款/释放库存是另一笔可见新交易（Milan 逐字「A compensation is not a rollback...the refund is a second transaction, visible on the customer's statement」）；Process Manager = 持有每个流程实例显式状态、消费事件产出命令的**有状态状态机**（「Stateful / Event-consuming and command-producing / The single place where the flow is written down」）。关键分工： coordination（谁决定下一步：集中 PM/orchestration vs 分布式 choreography）与 failure-handling（重试/补偿/人工升级）是**正交两轴**——「Coordination style does not eliminate the need to choose recovery behavior」；编排式 saga 通常用 PM 跑补偿，协同式 saga 无中心协调者仍有补偿，PM 也能驱动无补偿的审批流。判据——问「用 saga 还是 PM」是错问法，应分别问「怎么协调」+「怎么补救」。

**独点2** 状态放哪决定可运维性，选择判据是「分支/超时/人步骤/钱/运维要能查能解卡」：协同式 saga **无中心状态**——库存听 OrderPlaced、支付听 StockReserved、物流听 PaymentCaptured，订单 4712 卡在哪隐含在「哪些事件已发生」里，要回答得跨服务关联事件拼进度视图；PM 的持久化状态可直接暴露当前步骤、最后转移、deadline，定时 timeout 与校验过的恢复命令让人工干预显式（Milan 逐字「where is this order stuck?」对照两案）。选型起点：2–3 步线性低失败风险→choreography 保持简单；有分支、超时、人工步骤、钱、或运维必须能 inspect/unstick→PM，且补偿定义在它所撤销的流程旁边。Microsoft 官方补充：orchestration 集中控制器「stores and interprets the states of each task, and handles failure recovery by using compensating transactions」，优点避循环依赖/责任清晰、缺点引入单点故障；choreography 无单点但加步骤后「workflow can be confusing」「risk of cyclic dependency」「integration testing is difficult」。判据——纯二选一是错的，工业实践常混合：核心合规/权限用集中编排保确定性，跨领域通知/同步用事件协同。

**独点3** 可靠性的五条 plumbing 是两种模式都绕不开的硬约束，加 pivot 概念定「不可逆点」：① 状态+外发消息**同事务**落库（outbox），只存状态不发命令或反之都会损坏流程，内存 outbox 不持久；② 参与者幂等（重试使每条命令可能到两次，「reserving stock twice for one order must be a no-op」）；③ 协调幂等（inbox 去重消息 ID + 拒绝非法转移，inbox 记录/状态变更/外发消息一个事务）；④ 并发投递用并发令牌或每实例锁，冲突后**重新加载并重评估事件**再重试，不盲目重发旧命令；⑤ 结果不明用稳定 operation ID——支付捕获后超时不证明捕获失败，AwaitingShipment 后重复的 PaymentCaptured 不得再排一次发货，同一操作换 payment ID 是需调查的 discrepancy 而非可忽略的重复。补偿须当**一等业务操作**（部分退款/手续费/时限由领域专家定义、可被重试失败故要 visibility+recovery），因此把最难撤销的动作排最后。Microsoft 官方三分类定 pivot：compensable（可反向）/pivot（不可返回点=最后可撤或首个可重试）/retryable（跟在 pivot 后、幂等、最终一致），数据异常靠 semantic lock/commutative updates/pessimistic view/reread/version files 缓解。与 §十三 reconcile（纠偏循环）、§十四选主（谁当主）、§r738A 恢复语义（checkpoint≠可恢复）、§r800B CQRS（读写分离）分工：那些管纠偏/资格/恢复粒度/读写边界，本节管「谁决定流程下一步 + 补偿与协调为何分轴」。

**判重**：`Process Manager`/`流程管理器`/`编排式 saga`/`pivot transaction`/`协同式 saga` 在 personal-ai-employees 本体 0 命中（§r738A 只有一句 compensating activity 幂等键、§r800B 有 outbox+幂等消费，均为 CQRS 语境非机制专节）；全库 Saga 命中集中在 engineering/ei-reliability、wb-execute-discipline（豆包自留地）、ki-knowledge-graph、wb-subagent-delegation，经查均为异命题或术语提及，豆包自留地 WB 0 落地；与 r804B 一致性哈希、r781A 选主、r793A 重放等结论不复用。按 rules/07「优＝加厚现有」，0 新建 / 0 合并 / 0 删除。

**来源与诚信**（≥2 独立域一手）：https://milanjovanovic.tech/blog/process-manager-vs-saga-pattern（Milan Jovanović 2026-09-22 一手全文 WebFetch 200 逐字：saga/PM 定义与正交性 / compensation is not a rollback / 有状态消费事件产命令 / where is order 4712 stuck / 选型起点 / 五条 plumbing / 补偿一等业务操作 / 最难撤销排最后）——第一独立域·一手全文；https://learn.microsoft.com/en-us/azure/architecture/reference-architectures/saga/saga（Microsoft Azure 官方 Saga 页 WebFetch 200 全文逐字：compensable/pivot/retryable 三分类 / pivot=point of no return / choreography vs orchestration 利弊 / 单点故障与循环依赖 / 数据异常五缓解）——第二独立域·官方一手；https://ddd-fans.github.io/ddd-guideline/modeling/oo/process-manager.html + https://praveentn.live/architecture/terms/process-manager（WebSearch 逐字：长业务流程三特征多本地事务/可暂停持久化/耗时；编制集中 vs 编排分散；PM 介于两者之间订阅事件维护状态发命令；全流程用原则选 choreography 的系统往往用状态列+定时任务蹩脚重建 PM）——第三、四域交叉（立场登记）。数字/术语挂可复拉 URL。


## r811B · Deadline Propagation：截止时间沿调用链递减传播，不是每跳各自为政的本地 timeout（OI · 2026-11-26 实拉，≥3 独立域一手交叉，3 独点）

§r765A 背压管流速、§r807B Process Manager 的 timeout 是流程状态机的恢复触发——本节管**跨服务调用链上"时间预算"如何声明、传播、消费、取消**，是更早一层的横切契约。

### 三独点
- **deadline 是请求的一个事实，timeout 是本地防御性猜测**：「Every request has a deadline whether you set one or not — the caller's patience」；「a timeout is a local, defensive guess; a deadline is a fact about the request — after instant T, the answer has no value」。默认形态是每跳独立选 timeout（gateway 30s → service 用客户端默认 60 → 再调 DB 加 30），三层各重试三次就是「up to 27 attempts against the struggling dependency — retry amplification wired in at design time」。正解：在 edge 设一次 deadline，携带为 **remaining budget（duration 逐跳递减，用 monotonic clock 量，不用绝对时间戳）**，每层按传播来的 remainder 设本地 timeout——「Set the per-hop timeout from the propagated remainder — the local guess becomes the fallback, not the truth」。判据：「每层都有 timeout」只是必要条件不充分，没有共享 deadline 各层保险丝各自熔断，上游已放弃下游还在做工；「Fit retries inside the deadline, never on top of it」。
- **传播要抗时钟偏斜，取消要传到被调用方并停掉衍生工作**：gRPC 官方逐字——deadline 是时间点，但「propagating it as-is to a server can be problematic as the clocks on the two servers might not be synchronized. To address this gRPC converts the deadline to a timeout from which the already elapsed time is already deducted. This shields your system from any clock skew issues」；哪些语言默认传/需显式开有差异（C++ 需显式、Java/Go 默认）。服务端收到不切实际的短 deadline 会「automatically cancelling a call (`CANCELLED` status) once a deadline … has passed」，但**应用自己负责停掉为服务该 RPC 衍生的工作**（「the server application is responsible for stopping any activity it has spawned … periodically check if the RPC … has been cancelled and if so, stop the processing」）。zrz 补「decrement, check, propagate, cancel」四动作由 middleware/生成客户端拥有，应用代码只在能真正自适应时才读剩余预算（返回部分结果/跳过富化/选更便宜路径）；「A dead deadline should ripple down the call tree and stop work everywhere」。判据：客户端 `DEADLINE_EXCEEDED` 与服务端 `CANCELLED` 是两端各自独立判定、可能不一致（服务端成功但响应晚于 deadline，客户端仍报 DEADLINE_EXCEEDED，须在应用层管理）；`deadline_exceeded` 是「distinct, terminal, non-retryable error code」。
- **取消正确性落在幂等与 fencing 上，部分传播会静默退化**：「Cancellation correctness is real work: a mutation killed mid-flight must be safe to retry or abandon — idempotency and fencing are prerequisites, not nice-to-haves, before you cancel aggressively around writes」，「Make every state-changing endpoint idempotent (idempotency keys for create/charge/send); a non-idempotent retry double-applies」——与 §r738A 稳定 operation ID、§r785A 删除幂等同族。deadline 物理上「rides: an envelope field defined once, carried by every hop, decremented in middleware — never a body field re-invented per endpoint」。「Every hop must play, or the chain breaks silently — the proxy that drops the header, the legacy service that ignores it, the language client with no cancellation story. Partial propagation degrades soft (inner hops fall back to local timeouts), but audit where the chain actually ends」。判据：审计要画出传播链在哪一跳断（哪一跳把 header 丢了/哪种语言无取消），不能假设「配了 deadline 就全链路生效」；取消是整树广播，不是只停当前跳。

### 来源与诚信
- `https://grpc.io/docs/guides/deadlines/`（gRPC 官方 Deadlines 指南，WebFetch 200 全文逐字：deadline vs timeout 定义／client DEADLINE_EXCEEDED／server CANCELLED+应用责任／propagation 语言差异／转 timeout 扣已流逝时间抗 clock skew／语言支持表）——第一独立域·官方一手。
- `https://zrz.io/zfn/61`（Theo Zourzouvillys《Propagate the deadline》ZFN-61，WebFetch 200 逐字：deadline=请求事实 vs timeout=本地猜测／27 attempts／retry inside budget／deadline_exceeded non-retryable／envelope field 逐跳递减／decrement-check-propagate-cancel／cancellation correctness+idempotency+fencing／partial propagation degrades soft）——第二独立域·一手工程专栏。
- `https://ithelp.ithome.com.tw/articles/10414863`（iT 邦帮忙 Day11 引 Google SRE Book：deadline 是「剩余预算」非「固定时长」，1.0s→排队 0.8s→剩 0.2s→provider 取 min(0.25,0.2)=0.2s；「每一层都有 timeout 是必要条件不是充分条件」）——第三独立域·一手技术文（对 SRE Book 为二手转述，立场登记）。
- `https://grpc.io/blog/deadlines` + `https://engineering.denis-darkin.xyz/distributed-patterns/timeout-design`（WebSearch 逐字：always set a deadline／两端独立判定可能不一致／Timeout Budgets 每步消耗预算／Release It!+Google SRE canonical sources）——第四、五域交叉。
- **判非**：`deadline propagation`/`截止时间传播`/`剩余预算`/`DEADLINE_EXCEEDED` 在 personal-ai-employees 本体仅 §r807B 一句「PM 状态暴露 deadline、定时 timeout 恢复命令」提及，非跨服务传播机制专节；全库 SKILL.md 0 专节（agent-guild 有 cron/审批超时但异命题），豆包自留地 WB 0 落地。与 §r765A 背压（管流速）、§r807B PM（管流程状态与补偿）、§r748C 并发预算分工：那些管流量/状态/槽位，本节管时间预算的跨跳契约。按 rules/07「增＝加厚现有」，0 新建 / 0 合并 / 0 删除。数字/术语挂可复拉 URL；逐字全文与判非见 `references/r811B_Deadline传播.md`。


## r816B · Kubernetes 三类探针：失败动作各不同，慢启动用 startup 兜底（OI · 2026-11-27 实拉，≥2 独立域一手交叉，3 独点）

§r777A 把「readiness probe」列为 reconcile 不解决的边界、§r811B 讲时间预算跨跳传播——本节补编排里最基础也最常被混用的三类健康探针：它们的失败动作、慢启动如何兜底、配置面两张表。

### 三独点
- **三探针是三种失败动作，不是同一检查的三个档位**：startup「检查应用是否已启动……在它成功之前不执行 liveness/readiness，仅在启动时执行一次（非周期），失败即杀容器按重启策略」；liveness「决定何时重启容器，可捕获死锁（应用在运行但无法取得进展），失败次数超过容忍即重启，不等 readiness 成功」；readiness「决定容器何时准备好接受流量，失败则由 EndpointSlice 控制器把 Pod IP 从所有匹配 Service 的 EndpointSlice 移除，容器继续跑，全生命周期持续运行」。kubelet 三结果 Success/Failure/**Unknown**（Unknown 不采取任何行动继续检查）；未提供某探针恒视为 Success，但**readiness 在初始延迟前视为 Failure**。官方警告「错误实现 liveness 会导致级联故障：高负载下重启→客户端请求失败→剩余 Pod 负载增加」「错误实现 readiness 会让容器内进程数不断增长直至资源耗尽」。判据——「加了健康检查」须回答：失败是杀还是摘、启动期一次性还是全周期、四机制选哪种。
- **慢启动用 startup 而非拉长 liveness 间隔**：官方「不必设置较长 liveness 间隔，而是为启动阶段单独配置探针，允许比 liveness 更长的执行时间」；定量判据「容器通常启动超过 `initialDelaySeconds + failureThreshold × periodSeconds` 就应配 startup，对 liveness 同一端点检查，把 failureThreshold 调高以允许启动而不改 liveness 默认值」（periodSeconds 默认 10 秒）。分工：要区分「应用已失败」与「仍在处理启动数据」用 **readiness**；启动期加载大量数据/配置/迁移用 **startup**。liveness 常见模式=与 readiness 同低成本 HTTP 端点但 failureThreshold 更高，确保被强杀前有段时间被观察为未就绪；进程能自崩的容器未必需要 liveness（kubelet 按 restartPolicy 处理）。
- **四检查机制与六配置字段是两张独立表**：机制 `exec`（退出码 0；每次派生多进程，高 Pod 密度+短间隔有 CPU 开销）/`grpc`（SERVING；GA v1.27；必须配 port，可用 service 区分同类探针同端点，不能按名指定端口或自定义 host）/`httpGet`（200≤code<400）/`tcpSocket`（端口开即健康；kubelet 在节点侧建连，host 不能用服务名）。字段 initialDelaySeconds(默认0/最小0，有 startup 时 liveness/readiness 延迟在 startup 成功前不计时)／periodSeconds(默认10/最小1)／timeoutSeconds(默认1/最小1)／successThreshold(默认1，liveness+startup 必须为1)／failureThreshold(默认3/最小1，startup/liveness 连续失败触发重启、readiness 只把 Ready 置 false)／terminationGracePeriodSeconds(探针级 GA v1.28，1.25+ 可设、Pod 级与探针级同时存在取探针级、**不能给 readiness 设否则 API Server 拒绝**)。HTTP 两坑：重定向只同主机跟随（跨主机或 ≥11 次视为 Success 记 `ProbeWarning`）、响应体 >10KiB 停读只看状态码（大 body 产生 connection reset/broken pipe，用专用小响应体端点）。

### 来源与诚信
- `https://kubernetes.io/zh-cn/docs/concepts/workloads/pods/probes/`（官方中文 WebFetch 200 全文逐字：三探针类型/失败动作/何时用/四机制/三结果/六字段/10KiB/探针级宽限期；页面自标「信息可能已过时，请查看英文版」如实登记）——第一独立域·官方一手。
- `https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes`（官方英文 WebFetch 200 全文逐字：readiness 让容器自行下线/grpc SERVING/initialDelay 当前版本始终遵守/redirect same-host-only/11 redirects ProbeWarning/10KiB）——同官方英文一手（同一来源族交叉校验）。
- `https://kubernetes.ac.cn/docs/concepts/configuration/liveness-readiness-startup-probes/`（v1.36 中文镜像 WebFetch 200 全文逐字，最后修改 2026-04-06）——第二独立域·镜像交叉。
- **判非**：探针在 personal-ai-employees 本体仅 §r777A 一句「交给 init container/readiness probe/admission policy」提及，非机制专节；全库命中多在 engineering/* 与 co-learn 均为异命题，豆包自留地 WB 0 落地。与 §r777A reconcile（纠偏循环）、§r781A 选主、§r807B PM（流程状态与补偿）、§r811B deadline（跨跳时间预算）分工：那些管纠偏/资格/流程恢复/时间传播，本节管 kubelet 三探针的失败动作与配置面。按 rules/07「增＝加厚现有」，0 新建 / 0 合并 / 0 删除。特性状态绑版本（探针级宽限期 v1.28 GA、gRPC v1.27 GA、HTTP2/gRPC TLS v1.37 Alpha 默认禁用），User-Agent 版本号随 kubelet（1.37/1.36）不写成普适常量；逐字全文与判非见 `references/r816B_K8s三类探针.md`。


## r847A · 持久执行（Durable Execution）：事件历史重放把崩溃吞成一次 await

**独点1** Durable Execution=把工作流状态持久化为 Event History，崩溃后 Worker 用历史 replay 重建到崩溃前状态并从断点续跑（"像在每个 await 点原子持久化"）；Durability=无强加时限(秒到年)、Reliability=失败后完全可恢复、Scalability=Continue-As-New。Command 由 Worker 发给 Service 映射为持久 Event。
**独点2** 确定性是代价：工作流代码内禁随机数/系统时间/外部 API/LLM/文件 IO（放 Activity）、禁遍历无序 HashMap（排序或 LinkedHashMap）、禁依赖 runId；Replay test 验证当前代码与历史 Event 兼容，失败=非确定性(intrinsic 或 code change)；SDK 提供 Workflow.currentTimeMillis()/Workflow.sleep() 替代。LLM/agent 步骤本质非确定但放 Activity 后编排仍可靠。
**独点3** 语义=工作流逻辑 exactly-once、Activity at-least-once（event history 避免重复副作用）；Signal-With-Start 解决离线（信号到达时若工作流未启动则先启再投）；幂等成为工作流身份+消息契约属性（连点三次 clock-in 只产生一次）；retry 按原因分类（可重试连接错误 vs 立即 nonRetryable 的文档不存在）；saga 补偿与 happy path 同函数 try/catch。边界：不适合大规模并行 GPU 仿真（新数据便宜时 PPO 类更优）、需版本管理计划。
**来源与判非**：docs.temporal.io workflow-execution + docs.temporal.io Event History + learn.temporal.io Java durable execution guide + temporal.io/blog field operations（WebSearch 2026-12-01 全文逐字）。与 §r777A reconcile/§r785A finalizer/§r807B Process Manager 分工（那些管协调/补偿/状态机落地，本条管"崩溃后从事件历史重放回退"的执行语义）。豆包自留地 WB 0 落地。

## r860B · Saga 模式：长事务靠补偿而非回滚，隔离性是被放弃的代价

**独点1** Saga(Hector & Kenneth 1987)=长事务方案：每步提交本地事务, 任一步失败则对已成功步做反向补偿。相较 TCC：Saga 在 try 阶段直接提交、rollback 靠逆操作。优点=一阶段提交本地事务无全局锁、高并发、事件驱动异步、补偿易实现；缺点=不保证隔离性(中间态对其他进程可见)。适用：流程长且多步、参与者含他司/遗留系统(无法提供 TCC 三接口)。
**独点2** 两协调方式：choreography(事件驱动、松耦合, 服务各自订阅反应) vs orchestration(集中协调器、易理解调试, Temporal/Seata 状态机)。Seata 用状态图 JSON(每 ServiceTask 配 CompensateState)驱动, 异常时反向执行补偿节点, 支持单选/并发/子流程/参数映射/异常捕获。Temporal 建议：补偿先注册再执行(覆盖部分完成/no-op)、补偿幂等、用 idempotency key 防重试重复、补偿设 StartToCloseTimeout 但不设 ScheduleToCloseTimeout、工作流级不设超时让补偿重试到成功、payload 传 ID 引用避 2MB 限。
**独点3** 常见坑：非幂等补偿、忘记注册补偿(已成功步永久留副作用)、补偿永久失败(需 generous retry+告警)、取消时用 disconnected context 跑补偿(Go NewDisconnectedContext)。补偿失败记日志但继续跑其余、补偿后重抛原异常报真实失败原因。与 §r847A durable execution 分工：那条管「崩溃后事件历史重放」, 本条管「跨服务长事务的补偿编排」(Temporal 把 Saga 建在 durable execution 上)。
**来源与判非**：Temporal docs.temporal.io/design-patterns/saga-pattern(best practices/common pitfalls/对比表) + Apache Seata seata.apache.org/docs/user/mode/saga(1987论文/状态机/JSON示例) + Apache ServiceComb Pack README(alpha/omega/前后向恢复)（WebSearch 2026-12-01 全文逐字）。豆包自留地 WB 0 落地。

## r873C · 舱壁隔离：把共享资源切格，让一个下游拖垮不了全系统

**独点1** Bulkhead 源自船舶水密隔舱, Michael Nygard《Release It!》(2007)引入软件、Hystrix(2012)以"每依赖一个线程池"推广。问题=共享线程池/连接池/内存被一个慢下游或重租户耗尽→全体不可用(资源耗尽是共享系统最常见的级联失效模式)。做法=按失败域切分资源池(每下游一池、每租户层一池、每能力一池), 每格独立预算；格满则快速拒绝或有界排队, 一格饱和不影响他格——系统部分可用而非全挂。
**独点2** 实现层级与 sizing：进程内 Hystrix→Resilience4j(信号量+线程池, JVM)、Polly(.NET)、Go semaphore/channel；代理层 Envoy per-cluster 连接/并发限制(溢出快速失败, 跨语言)；容器层 K8s requests/limits + namespace quota(注: CPU limit 是节流非并发上限, 内存 limit 以 OOM 结束, 不等于隔离开销)；多租户按 shard/cell 配额；DB 按事务/分析分池分副本。 sizing 用 Little's law N≈ceil(λ×W×headroom)：N 个 permit 最多承受 N/W req/s, 延迟升高自动卸载(40 permit/3s≈13req/s)。每个调用三态：admitted / bounded-wait queued / rejected-fast, 且须传播 deadline 与取消。
**独点3** 边界：强隔离=好遏制但容量闲置、无隔离=最高利用率但最大爆炸半径、池太小成新瓶颈、池太大等于没保护——按实测峰值压测定, 不靠直觉。舱壁是被动的(限制爆炸半径, 不检测/恢复故障), 须配 Timeout(防线程堆积)+Circuit Breaker(停调失败服务)+retry；隔离一层≠每层都隔离(底下共享 DB/连接池/节点仍在)。它保的是"未受影响工作流的可用性", 不保被隔离者的正确性(被拒/超时仍须业务结局)。与 §r748C 资源池槽位/§r765A 背压分工：那些管并发预算与需求信号, 本条管按失败域切格。豆包自留地 WB 0 落地。
**来源与判非**：Wikiwand Bulkhead pattern(定义/船舱比喻/与 CB+retry 组合) + seeitflow.com/core-patterns/bulkhead(Little's law sizing/三态/各层实现/决策表) + IASA Metis bulkhead(Nygard 2007/Hystrix 2012/主动被动/分区粒度) + lowleveldesignmastery.com(线程池/连接池/内存隔离实例)（WebSearch 2026-12-01 全文逐字）。

## r882B · 向量时钟 / 逻辑时钟：并发事件之间到底有没有因果

**独点1** 物理钟不够用，分布式"先来后到"靠 happened-before(→)偏序：HB1 同进程内有序、HB2 发消息先于收消息、HB3 传递性，不可比记 a∥b(并发)。Lamport 逻辑钟=单调软件计数器：LC1 每事件前 L_i+=1、LC2 发消息捎带 t=L_i 收方 max(L_j,t) 后再 LC1，保证 e→e'⇒L(e)<L(e') 但反向不成立（钟小可能是别处无关旧事）。用进程 ID 打破相等补成全序（不唯一、并发次序任意选却都顺因果）做无中心互斥，代价每轮进出全网打招呼。盲区=系统外因果：电话让 B 机发请求，逻辑钟看不见，B 可能拿更小时间戳；Lamport 不等式 ξ/(1−κ)≤μ（κ 漂移率/μ 消息最短飞行/ξ 同步后钟差上限）满足才不颠倒因果，Spanner 用 GPS+原子钟把 ξ 压到几毫秒+事务在区间等待就是把不等式做成基建。
**独点2** Fidge(1988)/Mattern(1989)各自独立提出向量钟：N 进程各存长度 N 向量 VC_i，VC_i[j]=i 所知的 j 逻辑钟。四条更新：VC1 初始全 0、VC2 事件前 VC_i[i]+=1、VC3 发消息捎带整个 VC_i、VC4 收消息逐项 max 后自身+1。Fidge-Mattern 定理把单向补成充要：e→e' ⟺ V(e)<V(e')(逐分量≤且至少一项严格小)，e∥f ⟺ 两向量互不可比；单条目测试 e∈P_i 则 e→f ⟺ V(e)[i]≤V(f)[i]，双条目并发测试 e∥f ⟺ V(e)[i]>V(f)[i] 且 V(f)[j]>V(e)[j]。第 j 项计"e 因果历史里有多少进程 j 的事件"，比向量即比可知事件集合的包含。Dynamo 给每对象版本挂向量钟做版本分叉/冲突检测——不可比即并发写冲突由上层合并。
**独点3** 边界=代价随节点数 N 线性膨胀（每消息捎带 N 整数），节点频繁增减用版本向量/dotted version vector 压缩；只看得见系统内消息传播的因果，带外信息不进向量就不被判因果。与 §r811B Process Manager/Saga、§r873C 舱壁分工：那些假设消息顺序可用，本条补最底层问题（并发事件谁先谁后、有无因果），是复制/缓存/版本冲突/日志归并判定的前提。agent 落点：多源信息归并判断"这条结论是否由那条观察导致"可用因果戳而非到达顺序（到达顺序受调度影响不等于因果），但须诚实标注 agent 系统的"进程"边界是人定义的。判非：不把"Lamport 钟小"当因果证据、不把向量钟当物理/全局时钟（它是偏序刻画工具）、不把 Dynamo 冲突解决策略当向量钟本身（向量只报冲突合并是上层）。豆包自留地 WB 0 落地。
**来源与判非**：Lamport 1978 原文界限（HB 定义/LC1-2/同步不等式）+ SFU CMPT401《Logical time and logical clocks》PDF(HB1-3/VC1-4 逐条) + Fidge-Mattern 定理页 algorithm.tamnd.com(充要/单条目/双条目/consistent cut) + Yang's Blog 向量时钟算法 + UrhobA Lamport 与向量钟(Dynamo 实践/反例) + 智柴论坛(ξ/(1−κ)≤μ/Spanner)（WebSearch 2026-12-02 全文逐字，课程与定理页多源交叉一致，未声称逐字复现原始论文全文）。逐条见 references/r882B_向量时钟与因果序.md。
## r1120B · 多 agent 组织：岗位卡硬约束、层级封顶两层、预算与记忆域默认值（来源：agentskills.io《Specification》1,793B + Claude Code《Subagents》3,982B + CrewAI《Agents》7,828B /《Memory》7,420B + OpenAI《Guardrails》3,874B + MetaGPT arXiv 2308.00352，2026-12-06 r1120B 逐站实拉；逐串命中 `Must match the parent directory name` / `Max 1024 characters` / `allowed-tools` / `~100 tokens` / `subagents cannot spawn other subagents` / `If omitted, inherits all tools from the main thread` / `use PROACTIVELY` / `max_iter` / `max_retry_limit` / `respect_context_window` / `code_execution_mode` / `memory.scope` / `Input guardrails run only for the first agent in the chain` / `encodes Standardized Operating Procedures (SOPs) into prompt sequences`）

建"AI 员工团队"不是写 8 段人设就完事。岗位卡本身有格式约束，层级有硬上限，预算和记忆域有默认值——这三样不写，团队越大越失控。

1. **★岗位卡先过格式校验，再谈人设**：Agent Skills 规范给出可机检的四条——`name` ≤64 字符、只允许小写字母/数字/连字符、不得首尾连字符或连续连字符、且 `Must match the parent directory name`；`description` ≤1024 字符且必须同时写"做什么 + 何时用 + 关键词"；`allowed-tools` 是空格分隔的预授权工具串；正文预算为元数据 `~100 tokens`、指令 <5000 tokens、主文件 <500 行。→ 建岗时先把这四项写成检查项，人设（backstory）放在指令区，不要塞进 description。**提升层：可复用 Skill（岗位卡模板）**。
2. **★层级封顶两层：子 agent 不能再开子 agent**：Claude Code 明确规定 `subagents cannot spawn other subagents`，以避免无限嵌套；每个子 agent `Uses its own context window separate from the main conversation`。→ 组织设计最多"主 agent → 专家 agent"两级；需要第三层时改成"专家 agent 顺序做两件事"，而不是再开一层。**提升层：工作流**。
3. **★权限默认是继承全部，必须显式收窄**：同一文档写明 `If omitted, inherits all tools from the main thread`（含全部 MCP 工具）；CrewAI 对应的是 `allow_delegation` 默认 `False`、`code_execution_mode` 默认 `safe`（Docker）。→ 岗位卡必须显式列 `tools`，不写等于给全权；代码执行岗再单独确认 `safe` 模式。**提升层：工具/安全**。
4. **★岗位预算四件套写进卡里**：CrewAI Agent 的默认值是 `max_iter=20`、`max_retry_limit=2`、`max_rpm`（限速）、`max_execution_time`（秒），并有 `respect_context_window=True`（超窗自动压缩）。→ 每岗卡写明迭代上限、重试上限、速率、时长；高风险岗把 `max_iter` 压低，探索岗才放宽。**提升层：工作流**。
5. **★记忆要分私有域与共享域，按"关切"分层而非按类型**：CrewAI 的 `Memory` 用层级 scope，agent 可拿 `memory.scope("/agent/researcher")` 只读写自己那一支，未设置则用 crew 共享记忆；官方建议 `/{entity_type}/{identifier}`、`Scope by concern, not by data type`、深度控制在 2-3 层，任务后自动抽取事实、任务前召回注入。→ 组织里明确"谁能看谁的记忆"：个人草稿进私有 scope，跨岗共识进共享 scope，深度不超过 3 层。**提升层：上下文治理**。
6. **★验收门挂在三个不同位置，agent 级 guardrail 盖不住中间环节**：OpenAI 明确 `Input guardrails run only for the first agent in the chain`、output guardrail 只对产出最终输出的 agent 生效；manager/handoff/委派链的中间步骤要靠 tool guardrails（每次工具调用前后）；且默认 `run_in_parallel=True` 会在拦截前就烧掉 token/执行工具，要避免副作用须设 `run_in_parallel=False`。→ 组织层把门分三处：首站查输入、末站查终稿、每次工具调用查副作用；别以为给每个 agent 配了 guardrail 就全覆盖。**提升层：工具/安全**。
7. **★SOP 要编译成角色间的产物契约，而不是对话接力**：MetaGPT 把 `Standardized Operating Procedures (SOPs) into prompt sequences`，用 `assembly line paradigm` 给 agent 分角色，并要求 agent `verify intermediate results`——直接原因是"naively chaining LLMs"会产生 `cascading hallucinations`。→ 每个岗位的输出必须是下一岗可校验的结构化产物（表/字段/清单），不是一段自然语言总结；中间产物不过关就不进入下一岗。**提升层：工作流**。

## r1123B · 多员工协作的泳道契约、双层并发与上下文模式（来源：OpenClaw《Parallel specialist lanes》`docs.openclaw.ai/concepts/parallel-specialist-lanes.md` +《Sub-agent tool reference》`docs.openclaw.ai/tools/subagents/tool-reference` +《Configuration — sessions and subagents》`docs.openclaw.ai/gateway/config-tools/sessions-and-subagents.md` +《Sub-agents》`docs.openclaw.ai/tools/subagents` + WaytoAGI 首页 + 腾讯 SkillHub `skillhub.tencent.com` / `skillhub.cn` + 智谱 AgentMore 资料页 `prompt.cn/sites/10766.html` + deepseek-plugin.org + Hugging Face + ModelScope，2026-12-06 r1123B 十站逐站实拉；逐串命中 `A coordinator without lane contracts just coordinates chaos` / `maxChildrenPerAgent` / `same agent only` / `context: "isolated"` / `defaultSpawnContext` / `status: "accepted"`）

- **★先写泳道契约，再谈并发；没有契约的协调器只是"协调混乱"**：OpenClaw 的团队预设把 coordinator/researcher/writer/reviewer 四角色写进各自 `AGENTS.md`，并明确 `Do not start here. A coordinator without lane contracts just coordinates chaos`。最小契约五段：**Owns（负责什么）/ Does not own（该转给谁）/ Chat budget（快问直答，长任务先应一声转后台）/ Handoff（目标泳道+目标+上下文+下一动作）/ Tool posture（用能完成任务的最小工具面）**。→ 判据：**每个 AI 员工上岗前先交这五段，缺 Handoff 或 Non-goals 的不得接入调度**。**提升层**：工作流（组织契约）。
- **★并发是稀缺资源设计，先找五个瓶颈再调参**：OpenClaw 列出的真实瓶颈是 session locks（同一 session 只能一个 run 改）、全局模型容量、工具容量（shell/browser/network 比模型轮更慢）、上下文预算、所有权歧义（重复 agent 干同一活）。参考配置：主泳道 `maxConcurrent: 4`、子 agent `subagents.maxConcurrent: 8`、队列 `mode: "collect"`、`cap: 20`、`drop: "summarize"`。→ 判据：**加 agent 前先回答"它减少的是哪个瓶颈的争用"**；答不出就是增加上下文与调度成本。**提升层**：工具（容量）/ 工作流（优先级）。
- **★并发与子数分离成两个上限，白名单默认最窄**：`maxConcurrent` 默认 `8`（每个派生会话的普通子 agent 并发），`maxChildrenPerAgent` 默认 `5`（每会话活跃子数），官方明确 `raising maxConcurrent does not raise this limit`；`allowAgents` 默认 `same agent only`，要跨 agent 必须显式配 `["*"]` 或列出 id；`runTimeoutSeconds` 内置默认 `0`（不超时），示例里的 `900` 是常见 opt-in 而非默认。工具策略 `deny` 优先，`allow` 只能收窄、不能把 profile 已移除的工具加回来。→ 判据：**扩容只调一个旋钮是无效的；跨员工调用默认关，逐对开**。**提升层**：工具（准入）。
- **★isolated 与 fork 分用：默认干净上下文，fork 只给"依赖当前对话"的活**：非线程派生默认 `isolated`；线程绑定派生跟 `threadBindings.defaultSpawnContext`，默认 `fork`；请求 fork 但超出父上下文上限时**自动降级为 isolated 并附说明**。官方对 fork 的警告是 `Use fork sparingly. It is for context-sensitive delegation, not a replacement for writing a clear task prompt`。→ 判据：**派单先试 isolated；只有"必须看到前序工具结果/当前对话"才 fork**；fork 不是省写任务书的借口。**提升层**：工作流（上下文）。
- **★子员工只注入必要文件，派单立即回执而不是阻塞等**：子 agent 上下文只注入 `AGENTS.md` 与 `TOOLS.md`，不带 `SOUL.md`/`IDENTITY.md`/`USER.md`；`sessions_spawn` 非阻塞，立即返回 `{ status: "accepted", runId, childSessionKey }`，需要结果时用 `sessions_yield` 等 announce；子 agent 的 timeout 不会变成父的唤醒预算（父用自己的预算，默认 48 小时）。→ 判据：**回执三字段（accepted/runId/sessionKey）作为派单成功凭据**；不要把"已派出"当"已完成"。**提升层**：工具（回执）。
- **★群聊式协作要选发言模式，并留人类打断权**：AgentMore 单群最多 5 个 agent，提供两种发言模式——**头脑风暴**（自由发言，适合创意碰撞/观点辩论）与**任务分配**（按需发言，适合有序分工）；共享工作区公共与私密并存；群主可**一键打断 AI 之间的对话**。SkillHub 的"专家包"是另一种组织法：多个 Skills 连续协作，从任务输入推进到完整交付。→ 判据：**创意阶段用自由发言、执行阶段切按需发言**；没有打断权的多 agent 群聊会陷入互相附和。**提升层**：工作流（协作模式）。
- **提升层**：工具（并发/准入/回执）、工作流（契约/上下文/发言模式）。触发词：泳道契约、lane contract、maxChildrenPerAgent、allowAgents、isolated、fork、defaultSpawnContext、sessions_spawn、accepted、头脑风暴、任务分配、专家包。

## r1219H · 竞争消费者：多 worker 挂同一队列，吞吐上去了但顺序与幂等要自己兜（OI · 2026-12-10 实拉，≥2 独立域一手交叉，3 独点；全文见 `references/r1219H_竞争消费者模式.md`）
- **★模式与硬前提**：N 个独立消费者从同一队列取消息，每条只交给一个可用消费者 → 横向扩展、容错、吸收突发（ediverse 逐字「throughput ×3」）。但 jandaris 逐字「works only when messages are independent or partitioned, processing is idempotent and scaling respects the slowest downstream dependency」；严格全局顺序时「competing consumers are usually the wrong optimization」。→ 判据：上多 worker 前先证明消息可独立/可分区且 handler 幂等，否则并行只会放大重复业务结果。
- **★接收模式决定交付语义**：Microsoft Service Bus 逐字——`Receive and delete` 是 at-most-once（消费者收到后崩溃会丢消息）；`Peek lock` 是 at-least-once（锁超时/abandon 后重投给同一或另一竞争消费者，崩溃未 complete 会重启重投），重复需额外去重。→ 判据：选模式=选「允许丢」还是「允许重」；后者必须配幂等键（接 §幂等消费）。
- **★保序与扩缩**：需要顺序时用 session/message group，session id 作分区键且限制组内并行；扩缩按队列年龄与吞吐而非仅消息数，并 cap 实例数保护下游 API/库。生产检查单=jandaris 六条（handler 幂等/只在需顺序处分区/并发上限=下游容量/测队列年龄与锁丢失/故障重试重放路径/业务标识跨系统可查）。→ 报四件：消息边界与独立性、交付语义、保序粒度、并发上限依据。与 §r743B Outbox/§CQRS 分工：那些管写与发同事务、读写分离，本条管同一队列上的多消费者并行。
- 来源：Microsoft Learn《競爭消費者模式》（使用时机/不适用/Well-Architected 三支柱）；Microsoft Learn《Service Bus queues, topics, and subscriptions》英文全文（FIFO 给竞争消费者/load-leveling/pull-based/receive-delete vs peek-lock 语义）；jandaris《Competing Consumers: Scale Integration Workers Safely》（六条生产检查单/扩缩按队列年龄/cap）；ediverse《Competing Consumers》词条（EIP 著录 Hohpe & Woolf 2003/noisy ordering caveat）。均 2026-12-10 逐字。

## r1346C-2 · 身份只在入口解析一次：一个事件一个答案，接收者与投递者分开算（来源：同上 `gateway/AGENTS.md`，SHA `e131239b9e9a8f43242c2375aa095f4b4b9f37b5`；逐串命中 `One identity per inbound event, canonicalized FIRST` / `answers "which bot received it / who may admit it / where does it run" ONCE per event and pins a frozen RoutingIdentity on the source` / `Never derive a second answer next to the identity; extend the object` / `an unresolved identity ... is dropped with one WARNING ... never keyed into agent:main` / `_intake_adapter_for(source) is the bot that RECEIVED the event` / `_delivery_adapter_for(source) is the bot that ANSWERS` / `Never read self.adapters[platform] for a source; never add a third resolver`；全库 `RoutingIdentity` 0 / `_delivery_adapter_for` 0）

- **★一个入站事件、一次身份解析、一个冻结对象**：入口处一次回答三个问题——**哪个 bot 收到、谁能准入、在哪跑**——把结果钉在来源上（对下游不可见）。所有派生键（会话键、授权归属、运行档、投递档）**只准读这个对象**；需要新信息就扩展它，**绝不在旁边再算第二份答案**。
- **★解析不出来就丢弃并留一条告警**：身份未解析时**不要**"先键进默认 agent 再说"——那会把别人的会话并进你的主档；宁可丢弃一次并记 WARNING，也不要猜。
- **★"谁收到"与"谁回答"是两个适配器**：接收适配器管准入（忽略的频道、转发前置、重投仍活的事件）且**判不出来就 fail-closed 到 None**；投递适配器管回哪条通道（收到者优先，否则唯一持有该档的 bot）。**绝不按"平台"直接取全局适配器**，也绝不加第三个解析器。
- **★身份要跨进程活下来**：会话恢复/心跳恢复/插件注入/后台事件这类"从持久态复活"的路径，必须按来源记录**重新钉身份**再投递；没有可钉身份就**不投**（绝不用默认 bot 兜底）。
- **★判据**：多 bot/多档环境下"消息回错人""会话串档"，先查有没有第二次身份派生；写测试时把身份矩阵（谁收到/谁准入/谁投递）当不变量断言。**提升层**：工作流（多 bot 路由）+ 工具（身份对象）。与 r1346A-2 分工：那条管注入落点，本条管"这条消息属于谁"。

## r1539C-2 · 定时巡检从"心跳"迁到"任务"时真正会坏的四件事，以及 scratch 不是日程表（来源：docs.openclaw.ai `gateway/heartbeat.md` `.md` 端点 6,638 B，2026-12-22 r1539C 实拉；逐串命中 `Periodic check-ins are ordinary automation jobs` / `This upgrade changes the database, so an older Gateway cannot use it afterward` / `an update can be sent more than once, and a job without a delivery target still runs` / `if a heartbeat used a model outside the agent's modelPolicy.allow, Doctor removes the override and names the job` / `OpenClaw does not read this file` / `backups/heartbeat-migration/` / `Fix it and rerun Doctor. Do not delete it by hand` / `It skips a run when its notes are empty` / `The model reads it on every run` / `Add --expected-revision <n> to refuse the write if the scratch changed` / `Do not put secrets in scratch` / `Scratch does not schedule work` / `A check that returns NO_REPLY sends nothing` / `record_result`）

- **★迁移不是换配置项，是换存储形态**：旧"心跳"设置会被 Doctor 转成**普通定时任务**（可改/可停/可删）；**这是改数据库的升级，旧版网关此后读不了**。判据：**升级前留一份可验证的备份**，回滚是"把备份恢复到独立 state 目录"，不是原地降级。
- **迁移后必须核的四件事**：① **同一条更新可能被重复投递**；② **没有投递目标的任务照样会跑**（跑给你看不见）；③ **模型覆盖若不在 `modelPolicy.allow` 里会被移除并点名**；④ **旧的心跳提示文件不再被读取**，已备份到 `backups/heartbeat-migration/`。判据：**迁移完先看这四条，再谈"行为没变"**。
- **转换失败要"修好再跑"，不许手删**：Doctor 会点名那个没转成功的设置或 `tasks:` 块，`--lint` 报 `heartbeat-file-migration-blocked`；**别手工删掉障碍项**（删了等于丢任务）。
- **★scratch 是"每次运行都读的私有小抄"，不是日程表**：它不排程（要周期就单独建任务）；`--set`/`--file` 是**整段替换**；加 `--expected-revision <n>` 才能在并发下拒绝覆盖；**agent 能改自己任务的 scratch**，所以**常驻指令要写进 prompt（`--message`）而不是 scratch**，否则会被它自己覆盖；**别放密钥——模型每次都会看到**。
- **静默成功是合法结果**：巡检没事时回 `NO_REPLY` 就什么都不发；要留痕用 `record_result`（记结果不发消息）。判据：**"没消息"不等于"没跑"**，要查任务历史而不是等通知。
- **手动唤醒有前提**：无目标地请求"下一次心跳"会**加入本会话的下一个计划任务**，**会话没有任务时直接失败**。判据：**先确认会话里真有任务再唤醒**。
- **提升层**：工作流（定时巡检的迁移与静默契约）。

## r1540B-2 · Webhook 幂等只在"跑完后 5 分钟内 + 未重启"有效，唤醒动作不在保护范围（来源：docs.openclaw.ai `gateway/config-hooks.md`（23,371 B），2026-12-23 r1540B 实拉；逐串命中 `Results are remembered for 5 minutes after the run ends. A Gateway restart clears them, so a retry after that can start a second run` / `A retry returns the first result only if the token, path, message, and routing are the same` / `Keys can be up to 256 characters` / `Items after the first 200 are dropped with a log warning` / `Wake actions have no such protection and are sent again` / `Runs with the same session key happen one at a time, even in isolated mode. With a fixed defaultSessionKey, a long run can cause later requests to time out with 503` / `A run that fails after it was accepted still returns HTTP 200` / `allowUnsafeExternalContent ... sends the content without marking it as external`；全库 `5 minutes after the run ends` 0 · `wake not protected` 0）

- **★幂等有效期是"跑完后 5 分钟"，重启即清零**：同键重放需 token、路径、消息、路由全同才返回首次结果；**网关重启后同键会再跑一次**。→ 判据：外部系统"超时后重试"不能只靠入口幂等，窗口之外必须自带业务去重键。
- **★扇出有硬上限，且只护 agent 不护唤醒**：`forEach` 单次最多 **200** 条，超出直接丢弃只记警告；重放同批时"已受理的 agent 运行"不重启，但 **wake 动作会重发**。→ 判据：批量事件先拆批；用 wake 做通知时不要假设去重。
- **★同一会话键串行**：同 `sessionKey` 的运行一次只跑一个；固定 `defaultSessionKey` 时长任务会让后续请求等成 **503**。→ 判据：高频入口用隔离会话或按事件生成键，别共用一个固定键。
- **★"受理后失败"仍是 HTTP 200**：结果看 `completion.status`（`ok/error/skipped`），投递看 `delivered`/`deliverySuppressedReason`；`allowUnsafeExternalContent: true` 等于放弃"外部内容标记"，别为省事打开。
- **判重**：与 `ei-reliability` §幂等键作用域、`wb-flow-automation` §n8n Idempotency 分工：那些管键怎么生成与请求体一致性，本条管**记忆窗口、重启失效、扇出上限与唤醒不幂等**，重叠约 35%。
- **提升层**：工具（入口契约）／工作流（重放兜底设计）。触发词：5 minutes after the run ends、restart clears idempotency、forEach 200、wake not protected、same session key 503、accepted still 200。

## r1542A-3 · 什么时候值得单开一个 agent：三条门槛 + 四条装配项；装别人的模板只装"设置"不装"历史"（来源：docs.openclaw.ai `concepts/agents-and-templates`，6,246 B，2026-12-23 实拉）
- **★单开 agent 的三条门槛**（官方原文三条，缺一条就用现有 agent）：① **同一份活反复要、每次都得重新讲一遍背景**；② 它有自己的指令/工具/日程，而别的工作不需要这些；③ **希望它在这件事上学到的东西不要污染主 agent 的记忆**。→ 判据：**"一次性任务不配拥有自己的 agent"**（原文 `A one-off task does not need its own agent. Ask the agent you already have.`）；第三槛是分水岭——为了隔离记忆而分家才有长期收益，只为了"看起来专业"分家只会多一份要维护的指令文件。
- **★一份工作由四样东西定义，缺一件就不是"上岗"而是"临时客串"**：Instructions（`AGENTS.md` 说做什么、产出什么、不许碰什么、什么时候先问）／Skills（工作区 `skills/` 里只有它能看见的步骤）／Plugins 与 MCP（工具，可被 tool policy 限权）／Automations（排期）。→ 判据：开工前四格都填上；只写 Instructions 不给排期与工具面，等于每次都要人肉叫醒。
- **★模板带的是"设置"不是"历史"**：Template 可以带指令、工作区文件、技能、插件、MCP、自动化，**不带记忆、会话、凭据**；需要密钥的设置写环境变量引用。装别人的模板 = 建一个普通 agent，**不会跟随模板后续更新**，同一个模板装两次会建出两个 agent。→ 判据：装前先看它的 skills/plugins/MCP/automations 清单与 `SOUL.md`，有 flag 要显式确认；命令行先 `--dry-run --json` 预览再装；发布侧 agent 自己不能发布（`The agent cannot publish for you`），人对人负责。
- **判重**：`agents-and-templates` 路径全库 0 命中；"单开 agent 三门槛""模板不带记忆/不跟随更新"均 0 命中。与 r1219 系列（泳道契约、并发上限、allowAgents）分工：那批讲**分家之后怎么协作**，本条讲**该不该分家**。
- **提升层**：工作流（编制决策）／可复用 Skill（新员工上岗四格检查单）。

## r1550B-3 · 存储类报错后先判"是不是已经写进去了"，再决定重试：dead-letter 不重放、endpoint 被替换要重发（来源：docs.openclaw.ai `gateway/troubleshooting/agent-replies-and-control-ui`，11,603 B，2026-12-23 r1550B 一手实拉；逐串命中 `Session entry committed` / `saved a session entry, but the turn may not have finished` / `Session delivery: entry <id> was dead-lettered and moved to failed` / `will not be retried` / `Session delivery endpoint was replaced` / `The target session was reset, replaced, or archived` / `OpenClaw does not rerun the failed run for you` / `Do not run full database compaction while agents are working` / `/new` and `/compact` do not repair the history / `This message alone does not prove disk exhaustion`）
- **★三种"看起来失败"要分开处理**：`Session entry committed`＝会话记录已存但该轮可能没跑完 → **先看工具/命令结果再重试**；`dead-lettered and moved to failed`＝已落死信队列**不会再投**，重发前先确认对方是否已处理了一半；`endpoint was replaced`＝目标会话被重置/替换/归档 → **需要就重发**，不是失败。
- **★存储报错按文案分流**：`database is locked`→退避重试；`database or disk is full`→先腾空间；`readonly database`→查权限与挂载；`disk I/O error`→**单凭这句不能断定磁盘满**，先查健康度。`SQLITE_FULL` 且 `retryable=false` 时先核"是否其实已经保存"，别盲重试。
- **★两条禁令**：agents 在跑时**不做全库压缩**；历史读不出来时 `/new`、`/compact` **都修不好**，得走 `doctor --fix` 或从备份恢复。
- **提升层**：工作流（失败后重试纪律）／工具（诊断分流）。触发词：Session entry committed、dead-letter 不重放、endpoint replaced、SQLITE_FULL、别边跑边压缩。

## r1552B-3 · 员工记忆默认"只记本会话"，跨会话回忆与元数据都得显式打开（来源：docs.langflow.org `memory-base`，33,777 B HTML，2026-12-23 r1552B 一手实拉；逐串命中 `per-flow vector store that automatically ingests conversation messages after each flow run` / `Only memory bases attached to the current flow are listed` / `If empty, no results are returned` / `Default: 5` / `only chunks from the current session_id are returned` / `Disable to search across all sessions ingested into this memory base` / `each row includes a _score field`）

- **★写入是自动的、检索是受限的**：每条流程跑完**自动**把对话消息写进该流程专属的向量库（per-flow，不是全局大库）；检索时**默认只返回当前 `session_id` 的片段**——跨会话回忆要把"按会话过滤"**主动关掉**。→ 判据：抱怨"它记不住上周的事"多半不是没存，是默认挡在会话边界内；反过来，关掉过滤就等于让旧会话内容进当前上下文，隐私与串味风险自己担。
- **★元数据默认带、可关**：每行带 `session_id` / `sender` / `timestamp` 等，要判断"谁在什么时候说的"必须留着它；关掉只剩正文，事后无法归因。
- **★空查询不返回任何东西**：检索必须给查询串，别指望"给我最近的记忆"这种空参返回默认列表。
- **★库是流程私有的**：只列**挂到当前流程**的记忆库；默认 `top_k = 5`；带查询时每行附相似度 `_score`，可用于阈值裁剪。
- **提升层**：工具（记忆库参数与默认值）／工作流（写入自动、读取按会话收口）／可复用 Skill（"默认隔离、显式放开"的记忆边界）。触发词：memory base、per-flow、filter by session、session_id、top_k、_score。

## r1557A-2 · 换记忆后端是单向迁移：先过前置检查、中断要补跑、回切旧引擎不撤销已导入事实（来源：docs.openclaw.ai `releases/2026.12.18`（301,187 B HTML，2026-12-23 r1557A 一手实拉） 同页 `Memory` 段；逐串命中 `The switch stops if a restart is required or an agent with search enabled uses extra paths, exclusions, conversation search or unsupported note filenames` / `Original files stay in place` / `Restoring Memory Core does not undo imported facts` / `run Learn from Memory under Knowledge → Scribes for each unfinished agent` / `With search off, even dated notes excluded from indexing may be imported` / `Start again rechecks the source and skips memories already copied`）
- **★前置检查是硬闸不是警告**：有"待重启"未完成，或有启用搜索的 agent 用了额外路径/排除项/会话搜索/不支持的笔记文件名 → 切换**直接停住**，不进入半迁移态。
- **★原文件留原地 ≠ 可回退**：切换只换读取引擎、源文件不动，但**已导入的事实不会因切回旧引擎而撤销**（`does not undo imported facts`）。判据：换记忆后端按"数据迁移"立项，先备份状态，再谈切换。
- **★中断只补跑，不重来**：中断后若新引擎仍处于选中态，对**每个未完成的 agent** 各跑一次 Learn from Memory；重跑幂等——重查源、跳过已复制项；源记忆消失时报"有变更"，不当读错误。
- **★导入的语义边界要提前说清**：搜索关闭时，连被排除索引的带日期笔记也会被导入；相对时间（"today"）按笔记自身日期解释；日期待修正时保持 pending，且**旧导入不自动修**。
- → **提升层**：工作流（迁移前置检查／补跑／回滚边界）。触发词：Memory Core、Knowledge、Learn from Memory、restoring does not undo、pending import。

## r1557B-2 · 删除记忆要停在"结构边界"，删完还要重建索引（来源：docs.openclaw.ai `releases/2026.12.17`（68,535 B，2026-12-23 r1557B 一手实拉）；逐串命中 `deletion also stops at Markdown separators, top-level list items and memory markers` / `stop the local Gateway before previewing a deletion` / `Rebuild a memory index` / `Rebuilding restores search for text still in the file, not deleted notes, and may incur provider charges`）
- **★删除按结构边界收刀，不按字数**：忘记某段会话时，删除停在 Markdown 分隔符、顶层列表项、记忆标记处；空行分隔的下一段常被误删，所以预览前先停本地 Gateway。
- **★删完索引会残，必须重建才恢复检索**：`openclaw memory index --agent <id> --force`；重建只恢复**文件里还在**的文本，已删笔记不会回来，且可能产生 provider 费用。
- **判据**：删记忆是"改文件 + 重建索引"两件事；只删不建 → 检索静默变少，用户会当成记忆丢了。→ **提升层**：工作流（删除边界与索引一致性）。触发词：forget session、Markdown separator、memory marker、memory index --force、重建索引计费。
