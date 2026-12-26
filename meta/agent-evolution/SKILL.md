---
name: agent-evolution
version: 2.45.0
description: 把高价值任务沉淀为 Skill、经验与规则并调度持续进化循环（含任务向量/TIES/DARE/Model Soup 模型合并、CEM 交叉熵优化）。适用：复杂任务收尾总结、可复用流程转 Skill 或设计自治进化机制。不适用：单次故障根因复盘（转 ri-retrospective）或记忆压缩（转 mi-memory）。
license: MIT
metadata:
  layer: meta
  role: 协调器/路由器（不重实现，全部委派给已有技能）
  reuse:
  - meta/personal-ai-os
  - engineering/distill-cat
  - engineering/wb-skill-authoring
  - skills/knowledge-governance
  - engineering/wb-spec-driven
  - engineering/wb-execute-discipline
  - engineering/wb-debug-loop
  - system/skills-security-check
  - agent/agent-guild
module: AI
modules: AI
---

# 智能体能力进化引擎（agent-evolution）

本 Skill 是 **Hermes Agent 式长期进化的常驻协调层**。它不重实现任何能力，而是定义一条「任务后自动进化循环」，并把八大能力逐一路由到已有 Skill。目标：让 WorkBuddy 每完成一次高价值任务，就自动变强一点，同时**保持 Skill 库精简**。

> 最高约束（来自用户原则，优先生效）：**少而精、禁止重复、优先复用、持续进化、结果导向**。本 Skill 自身不存放方法论正文，只做编排与触发。

## 一、八大能力 → 已有技能路由表（优先复用，禁止重造）

| # | 能力 | 实际执行者（已有 Skill） | 本层只做 |
|---|---|---|---|
| 1 | Skill 自动沉淀 | `engineering/distill-cat`（蒸馏成技能包）+ `engineering/wb-skill-authoring`（写法/审计/接线） | 触发判定 + 传料 |
| 2 | Skill 智能调用 | `meta/personal-ai-os` 路由 + 各 Skill 触发词；多 Skill 组合走 `engineering/wb-spec-driven` 编排 | 路由决策 |
| 3 | Skill 持续优化 | `engineering/wb-skill-authoring`（体检/盲测）+ `skills/knowledge-governance`（巡检）+ `engineering/wb-debug-loop` | 排程复盘 |
| 4 | 工作流记忆 | `skills/knowledge-governance`（记忆分层）+ `agent/agent-guild`（跨 agent 共享）+ 工作记忆文件 | 写入规范 |
| 5 | Agent 执行规划 | `engineering/wb-spec-driven`（规约驱动）+ `engineering/wb-execute-discipline`（零省略） | 生命周期串接 |
| 6 | 自动安全检查 | `system/skills-security-check` + `meta/personal-ai-os` §4–§8（三级权限/停止条件） | 前置+后置清单 |
| 7 | Skill 生命周期 | `engineering/wb-skill-authoring`（合并去重/双路由防呆）+ `skills/knowledge-governance`（合并/压缩/归档） | 触发治理 |
| 8 | 多入口适配 | `meta/personal-ai-os` Computer Agent + `system/browser-automation`/`bsk-*` + `system/computer-use-windows` + 各连接器 | 统一收口进本循环 |

## 二、持续进化主循环（统一生命周期）

每次任务严格走：

```
需求分析 → 任务规划 → 调用 Skill → 执行工具 → 结果检查 → 沉淀总结 → 优化迭代
```

- **需求分析**：先判断任务指向，再定入口层（见 `meta/personal-ai-os` 信息获取梯度）。
- **任务规划**：≥3 步的实现任务先立规约（`wb-spec-driven`）。
- **调用 Skill**：命中即加载，不凭记忆复述冒充加载；多步组合用编排。
- **执行工具**：Agent 模式全程自主，仅安全/不可逆/系统强制手势才请用户介入。
- **结果检查**：独立验证（`wb-artifact-verification` 思路）+ 清理垃圾文件（见下「后置安全检查」）。
- **沉淀总结**：跑 §三 复盘清单，决定是否沉淀（§四）。
- **优化迭代**：更新相关 Skill 或记忆，触发 §七 生命周期治理。

## 三、任务后自动复盘清单（每次高价值任务必跑）

逐项回答，结论写进工作记忆，不达标则进入优化：

1. **是否完成目标** —— 是/否；未达成原因与证据。
2. **哪一步效率低** —— 标出耗时/调用最多的环节，给具体优化动作。
3. **是否产生错误** —— 报错/失败/返工；根因与修复（走 `wb-debug-loop`）。
4. **是否需更新 Skill** —— 若某步骤方法可复用且现有 Skill 未覆盖或已过时 → §四 判定。
5. **是否产生新用户习惯/决策规则** —— 是则写入 `skills/knowledge-governance` 记忆层，避免下次再问。

## 四、自动沉淀判定（何时生成/更新 Skill）

**价值门（先过门，再谈 §四 条件）**——以下**一律不沉淀**，直接跳过：
一次性操作 · 临时路径 · 当前机器专属细节 · 偶然命令 · 一次失败的临时 workaround ·
纯环境差异 · 无法复用的聊天上下文 · 普通成功任务。

过门条件（**同时满足**「可复用」与「有增益」两条才继续）：
- **可复用**：跨任务 / 跨场景能用，不是本次独有。
- **有增益**：明显提升效率、明显提升正确率、修复普遍性 bug、用户明确要求长期保留、原 Skill 已明显过时。

过门后再看 §四 的触发条件（≥2 次同类任务 / ≥8 步可迁移 / 普适性坑 / 用户明说 / 已有 Skill 过时）：

- 同一类任务 **≥2 次**出现，或单次任务步骤 **≥8 步**且方法可迁移。
- 踩过坑且根因具有 **普适性**（不止本次有效）。
- 用户明确说「以后这类都按这个来」。
- 现有 Skill **已过时/描述失准** → **更新而非新建**。

**目标：经验越来越精，不是越来越多。** 沉淀后必须能回答「下次哪个任务会因此少一步」，答不出 = 不该沉淀。

沉淀方式：调用 `engineering/distill-cat` 产出技能包草稿 → `engineering/wb-skill-authoring` 审计（PyYAML 全解析、description≤1024、触发词只加末尾、首句<30字、无标点开头）→ 接线（写入相邻技能分工表/触发词）→ 同步仓库+live+push。

**禁止重复硬规则**：新建前必须先 `grep`/全局技能清单确认无同类；存在同类则合并或扩展，绝不平行新建。

## 五、工作流记忆写入规范（避免重复询问）

| 内容 | 落点 | 说明 |
|---|---|---|
| 用户习惯 / 常用操作 / 决策规则 | `~/.workbuddy/MEMORY.md`（跨项目）或项目 `MEMORY.md` | 长期偏好，显式写入 |
| 每日工作留痕 | `项目/.workbuddy/memory/YYYY-MM-DD.md` | 追加式，不覆盖 |
| 工作模板 / 可复用流程 | 独立 Skill（见 §四）或 `memory/` 参考文件 | 不塞进对话 |
| 跨 agent 共享身份/规则/交接 | `agent/agent-guild` | 纯本地 Markdown/JSON |

## 六、前置安全检查（执行前）

逐项过 `meta/personal-ai-os` §4–§8：

- 权限是否足够（L0 自动 / L1 提示 / L2 必须确认）。
- 是否涉及敏感操作（删文件、改注册表、发消息、付费、push）。
- 是否需要用户确认（不可逆/合规/安全风险 → 停手请示）。
- 是否可能造成错误（影响面、回滚点：`personal-ai-os` §5 先建状态与回滚点）。

安装/更新外部 Skill 前必跑 `system/skills-security-check`（纯静态审计，绝不执行被审脚本）。

## 七、后置安全检查（执行后）

- 文件是否正确生成/修改（独立读取核对）。
- 数据是否完整（无截断、无丢失、无部分写入）。
- 是否留下垃圾文件/缓存（`personal-ai-os` §17–§19：临时目录、缓存、垃圾清理规则）。
- 个人目录（Desktop/Downloads/Documents）**绝不**递归删/清空；只生成只读报告。

## 八、Skill 生命周期治理（保持精简）

定期（或每 N 次任务后）触发，复用既有技能：

- **创建**：仅 §四 判定通过，且全局无同类。
- **更新**：方法演进/触发词失效 → `wb-skill-authoring` 改 description/正文。
- **合并**：功能位重叠 → `wb-skill-authoring` 合并判据（同一功能位+触发词互覆盖才合并；市场/第三方只划边界不文件级合并）。
- **删除**：低价值/长期不用/被更好替代 → 经 `meta/knowledge-governance` 归档评估后删除；删除前先确认无依赖引用。
- **核心纪律**：数量随功能位伸缩，不为「变强」无脑堆量（见 `personal-ai-os` §36）。

## 九、多入口适配（统一收口）

所有入口都归一进 §二 主循环，不在入口侧各自实现逻辑：

- 微信/企业聊天消息 → 解析意图 → 进主循环。
- Windows 操作 / 文件处理 / 浏览器任务 / 自动化流程 → 路由到 `personal-ai-os` Computer Agent 与对应执行 Skill。
- 连接器（邮件/会议/网盘等）→ 取数据后归一为任务输入。

## 十、执行原则（常驻，不可被覆盖）

1. **少而精**：宁缺毋滥，一个功能位一个 Skill。
2. **优先复用**：能用现有 Skill 解决的，绝不新建。
3. **持续进化**：每次高价值任务必须考虑沉淀，但只沉淀真有价值的。
4. **结果导向**：Skill 必须提升实际效率，不产出「看起来很强」的无用资产。

## 十一、Hooks 五类型 + 自改进技能循环：必然行为进确定性触发，反思进 learnings（来源：Anthropic Claude Code hooks 文档，2026-09-27 r232 并发线手交 / WorkBuddy 实拉核验）

- **★"每次 X 自动做 Y"的必然行为必须进确定性触发（command / HTTP / mcp_tool），不能靠提示词叮嘱**：hooks 五类型里 command/HTTP/mcp_tool 是确定性触发（发生 X 就跑，不经过模型判断）；prompt / agent 才用模型判断。判据：**凡是你希望"百分百发生"的动作，写进 hook 而不是写进 system prompt**——提示词会被忽略、会被长上下文稀释，hook 不会。
- **★PreToolUse 退出码 2 = 阻断工具执行、0 = 放行**：用退出码表达"这个工具调用该不该发生"，比事后纠错便宜得多；Git 安全网（block force push / hard reset）是单条最值得装的 hook（对应本仓库 §Git 红线：禁强推）。
- **★自改进技能循环 = reflection hook（技能调用后评估有没有帮上忙，没帮上就建议编辑 SKILL.md）+ reflections 存 learnings 文件下次加载读**：不靠人手动复盘，技能自己记录"这次用得好不好"并建议改进。判据：**技能进化不该等人来推，调用后的反思要自动沉淀成下次加载能读的东西**。
- 与 §十 执行原则（少而精/优先复用/持续进化）的分工：那条管"要不要沉淀"的价值观；本条管"**怎么让沉淀自动发生、且必然行为不靠叮嘱**"。
- 提升层：可复用 Skill / 工作流。

## 十一、策展与执行器是一对耦合件：换执行器即退化，须在线行为画像 + 时间归因（来源：arXiv 2609.36746《EASE: Behavior-Adaptive Skill Curation》，2026-10-02 r350A 实拉 42,298B）

- **★技能策展（curation）是执行器依赖的**：用不同执行器训练出来的策展器，各自只在自己那个训练执行器上最好——换执行器就系统性退化。判据：**"沉淀什么技能"的决策质量不能脱离"谁来用这些技能"评估**；策展器与执行器要成对看，不能只优化策展侧。
- **★对策 = 单策展器 + 在线行为画像**：维护近期执行模式的在线行为画像，把策展条件化在「画像 + 当前轨迹 + 检索到的技能」三者上，再决定 add / modify / remove。判据：**策展输入必须含执行器行为画像，只有轨迹和技能库不够**。
- **★优化信号用检索感知 + 行为感知的时间归因**：只对"能被下游观测到影响"的策展动作分配优化权重，其余不归因。判据：**技能库改动要有可归因的下游影响，否则 RL/反馈信号是噪声**。
- **★"少而精"是可测指标不是口号**（EASE 跨 ALFWorld/ScienceWorld/WebShop、执行器 Qwen3-8B/32B、GPT-OSS-120B 到未见 Kimi K2.6 / DeepSeek V4 Flash / Gemini 3.5 Flash）：技能数 **−34.5–41.0%**、技能检索 **+36.3–38.7%**、编辑效用 **+51.8–60.0%**、部署期推理 token **−9.1–14.5%**。判据：**技能库变小 + 检索变准 + 效用变高应该同时发生**；只涨数量不涨检索命中 = 堆量不是进化。
- 与 §十 执行原则的分工：那条给价值观（少而精/优先复用），本条给度量口径与耦合约束。
- 提升层：可复用 Skill / 工作流。

## 十二、反思式自我改进：Reflexion / Self-Refine（不改权重，靠"说"变强）

> 来源 2026-11-07 实拉：morphllm.com/self-improving-ai（Reflexion/SEAL/边界）、zooz.com（自改进五步环）。

- **Reflexion（Princeton）**：任务失败后，agent 用自然语言写一段**自我批判**存进情节缓冲；下次同类任务先读这条反思再决策。**不改模型参数**，靠"言语反思"提升（HumanEval 通过率显著提升）。判据：失败 → 必须先产出"为什么错 + 下次怎么改"的可用反思，不是重试。
- **Self-Refine**：同一轮内 self-critique → revise 迭代，直到自评达标或触上限。
- **纯提示优化 vs 权重自改进的边界（重要）**：Reflexion / Self-Refine / GEPA / DSPy 只改**提示与系统组织**，不改权重——快、可逆、安全；SEAL / Self-Rewarding LM 改权重——能力更深但慢、贵、难回滚。**"什么真正有效"= 有界优化环**（把提示改好），不是递归自我进化（真正"改自己改进能力"的系统尚未落地）。
- **安全护栏（实拉）**：对高影响自改进加分层审批 + 置信度触发更新 + 失败回退到安全基线 + 结构化 self-critique 管线；反思必须回写长期文件（learnings/skill/memory），留在会话里 = 下轮必犯。

## 十三、提示进化优化：GEPA / DSPy（把"改提示"变成可优化问题）

> 来源 2026-11-07 实拉：morphllm.com（GEPA ICLR 2026 Oral, arXiv 2507.19457；超 GRPO ~10%/最多 20%、用 ≤35× 更少 rollout、超 MIPROv2 10%+）、cioage.com（六步算法/反馈函数）、zooz.com（概念框架）。

- **GEPA 核心 = 反思式提示进化（Genetic-Pareto）**：采样执行轨迹 → 用**自然语言诊断失败**（不是只看标量分）→ 沿 Pareto 前沿交叉/变异生成新提示 → 在同样本上重跑，更好才接受。
- **六步循环**：① 从候选提示种群选父代 → ② 选要变异的模块（模块间轮转）→ ③ 抽少量样本（如 3 个）→ ④ rollout 收集完整轨迹 + 反馈函数输出 → ⑤ 反思 LLM 读轨迹+反馈生成新提示 → ⑥ 同样本重跑，更好接受否则拒绝；循环到预算耗尽取最优。
- **反馈函数 = 分数 + 自然语言说明**（关键）：越具体越有用（多跳问答点出缺哪个 gold doc、代码返回编译/测试错、改写点出质量问题+PII）；只给"错了"就退化成标量优化。
- **DSPy**：把提示当可编程模块，用优化器（MIPROv2 等）按指标自动调。
- **能力天花板（必须诚实）**：GEPA **不能让模型获得它本不会的新能力**——只能把已有能力"问出来 / 组织好"；基础模型根本不会的，仍需微调。
- **判据**：技能/流程改完后，用"丢样本 + 自然语言诊断 + 重测接受/拒绝"闭环，而不是凭感觉改 description；改动要有可归因的下游效果（接 §十一 EASE 时间归因）。

## 十四、分层自改进与成熟度阶梯（来源：pzsr.cn / safeguard.sh / exzilcalanza.info / CSDN，2026-11-07 实拉）

**四层自改进机制（由轻到重）**：
1. **反思报告层**：任务后评估器（同/更强/更便宜模型均可）输出结构化反思（目标/结果/好点固化/失败原因/下次怎么做）→ 写入知识库 → 下次检索注入。改动最小，已能规避大量重复错误。
2. **经验记忆与技能库层**：成功流程固化为可复用、可组合、可检索的能力单元（触发条件/输入输出/步骤/错误处理）；**新技能入库前必须验证**，防把错误流程固化（Voyager 模式）。
3. **元级策略调整层**：调整"系统本身的工作方式"（默认启用某模式/自动换备用工具/改拆解粒度/调检索参数）。**安全落法：元层只生成"策略修改建议"，人确认后才生效**，积累足够样本再逐步放开自动化。
4. **自编辑层**（最高风险）：改自身脚手架/代码，必须 benchmark 验证 + 治理门，只适合离线研究或严控流水线。

**记忆成熟度五级阶梯**：Stateless（每次都是陌生聪明人）→ Session（会话内）→ Persistent（事实存取，手动调优）→ **Experiential（蒸馏经验+技能，带评审闭环）** → Self-editing（治理+可审计的自改）。目标级 = Experiential；往上必须带治理。

**Voyager 消融教训（量化）**：去掉自验证 → 发现项 **-73%**（最重要反馈信号）；自动课程换随机 → **-93%**；无技能库 → 后期停滞。**技能=未评审代码**，自验证会误判成功、课程会提议不存在的东西——入库走 §13 六步+人工门。

**Generative Agents 记忆流三因子（打分取用）**：Recency（指数衰减 0.995）+ Importance（1-10 创建时打分）+ Relevance（嵌入余弦）；近期重要性累计过阈值（150）触发反思——回答"最近经验说明什么高层问题"，产出带指针的抽象结论，可再反思形成信念树。

**治理铁律**：没有仪表化的自改进 = 无监督漂移（unsupervised drift）。谁能写记忆/冲突谁赢/如何审计，三问不答就不许升 Self-editing；kill switch / 审计链 / 第二意见不是摩擦，是系统能被允许自主的前提。

## 十五、自适应的「何时改」与「改完怎么算好」：漂移门 + 对照验收（r706A · 全文下沉 `references/r706A_漂移门与对照验收.md`）

## 十六、探索-利用门（r717A · 正文下沉 `references/knowledge-base.md` §r717A，全文 `references/r717A_探索利用门.md`，零丢失）：regret 最小化 ≠ 估计方差最小化，探索预算须随不确定性衰减；延迟奖励/非平稳/相关臂三条件破朴素 bandit。

## 十七、自适应任务执行体的四条边界：收窄继承 · `*` 是跟随不是快照 · 按"要不要判断"选执行体 · 空≠缺（来源：OpenClaw 官方《Automation payloads》`docs.openclaw.ai/automation/cron-jobs/payloads`，2026-11-18 实拉，347,720 B / hash `b10be7fc87bf`）

- **（r940B-1）agent 自己创建的任务，能力清单只能"收窄继承"，不能扩宽**：请求有限工具集时，**上限被截到"创建它的那一轮"可用的工具**；更要紧的是落地方式——**若请求的名字/组/模式匹配不到任何已捕获工具，任务创建直接失败并回显该条目，而不是保存一份残缺列表**（部分可用也不存）。→ 判据：**自我扩张必须以"创建时能力"为天花板**；一份"看起来像策略"的残缺清单，比没有清单更危险，因为它会被后续运行当成完整授权。**提升层**：可复用 Skill（能力边界）。
- **（r940B-2）`*` 的语义是"每轮跟随所属会话的当前策略"，不是"创建时快照"**：不显式给工具清单时存 `*`，每次运行使用 owner session **当下**的策略（含 group / agent / sandbox / runtime 限制）；显式清单则不随会话演化。→ 判据：**继承有两种形态——快照与动态跟随——必须在存的时候就想清楚**；默认跟随意味着**会话后来放宽权限，历史任务会连带被放宽**；对定时/后台任务，快照通常更安全，跟随即时生效更容易被滥用。**提升层**：工具（权限模型）。
- **（r940B-3）执行体分四类，按"这一步要不要模型判断"选，而不是一律走 agent**：`system event` 是主会话里的普通轮次、`agent message` 是模型驱动的 agent turn、`command` 是在宿主上跑 shell/进程**不发生模型调用**、`script` 是无头 code-mode 脚本、用所属 agent 的工具但只经它声明的 MCP server 触达。→ 判据：**能用确定性执行体就不用模型**——模型只留给"需要判断"的步骤，省的是成本，更是不确定性（同一输入两次跑出不同结果）。**提升层**：工作流。
- **（r940B-4）"空"与"缺"必须分开：显式为空才跳过，缺失仍然运行**：`--skip-if-scratch-empty` 的判据原文写得很细——**scratch 显式为空时跳过该轮，scratch 缺失时仍然运行**（另有 `--no-skip-if-scratch-empty` 关闭）。→ 判据：**空值 ≠ 无值**；把"没初始化"当成"空"会静默跳过本该执行的任务，而且跳过是**无声的**——不报错、不留记录，只在很久以后发现某段该有的产出不存在。**提升层**：工具（判空语义）。

## r945B · 进化五条：三阶段只有深睡写持久层 · 晋升三道闸 · 改写留前置像且失败降级 · 断开自反馈环 · 来源链三档与精确遗忘（来源：OpenClaw 官方《Dreaming》`docs.openclaw.ai/concepts/dreaming.md` 23,653 B / `830fd952205d` +《Memory provenance and deletion》`docs.openclaw.ai/concepts/memory-provenance.md` 16,979 B / `bab6718944d7`，2026-11-18 实拉）

- **（r945B-1）进化分三段跑，写长久层只留一个出口**：dreaming 每轮按 **light → REM → deep** 顺序协作执行——**light** 排序并暂存近期短期材料，只写 `## Light Sleep` 块，**从不写 `MEMORY.md`**；**REM** 从短期痕迹里提炼主题与反复出现的想法，只写 `## REM Sleep` 块，**也从不写 `MEMORY.md`**；**deep** 打分、过阈值、晋升，**是唯一写 `MEMORY.md` 的环节**。→ 判据：**"想到什么就存什么"必然把长期记忆写成聊天记录**；三段职责分离 + 单一写出口，才能让"反思"和"定稿"分开。**提升层**：工作流。
- **（r945B-2）晋升要过三道闸，且引用前必须重新取证**：deep 用加权评分 + 阈值门——`minScore`、`minRecallCount`、`minUniqueQueries` **必须全部通过**；写入前**从活的 daily 文件重新 rehydrate 片段**，过期或已删除的片段直接跳过。→ 判据：**"这件事很重要"要同时满足强度、出现次数、独立提问数**；单次触发不算证据。**引用前重取**是同一条纪律：别拿记忆里的旧副本当现存事实。**提升层**：工作流（阈值设计）。
- **（r945B-3）改写前留前置像，改写失败要能降级而不是空转**：接受一次 `MEMORY.md` 改写前，把 **rewrite preimages 存进 SQLite 插件状态**；模型不可用或改写**校验失败**时，**回退到旧的 append-only 晋升路径**；deep 报告只给"为什么没晋升"的**分类计数**，"without copying rejected snippets or source identifiers"——拒绝原因可统计、不搬原文。→ 判据：**任何持久层的自我改写都要能回滚**；失败路径必须指向"还能用旧办法"，不是"这轮白跑"。**提升层**：工作流。
- **（r945B-4）学习前要先断开自反馈环，且只从"交互会话"里学**：转录摄入**只接受交互式会话**，cron、heartbeat、subagent 与 unknown 会话一律不进持久候选；并且 **runtime 标记的 recalled context 会被移除**——"so recalled snippets cannot be learned again as new memory"。→ 判据：**把回忆出来的旧结论当新证据再学一遍，会让记忆自我确认、越学越偏**；学习入口要有"这些内容是不是我自己刚说过的"过滤。**提升层**：模型（学习边界）。
- **（r945B-5）来源链分三档记录，"遗忘"按精确 ID 定位**：三种记录各管一段——**chunk provenance**（索引块级，分类码在索引时写，用于信任门控与回忆框架）/ **entry origins**（被跟踪条目级，由 session ingestion、backfill、consolidation 写，用来找"哪些条目来自这个会话"）/ **curated-write records**（记忆文件级，用于清除时定位文件）；session ID **精确且区分大小写，缩写不会匹配更长的 ID**；`--dry-run` 的预览**按当前状态实时计算、不保存成删除计划**；删除失败可能留部分清理，**语料与来源证据要保留到依赖工件清完，不许手工删证据来消错**。→ 判据：**"删得准"是记忆系统的硬指标**——没有来源链就只能整库清；预览不落盘所以每次都要重算，拿旧计划当许可是错的。**提升层**：工具（可追溯与删除）。

> 历史条目（r951A 并行编排 / r958C 会话目标 / r964C 常设授权 / r967C2 人格文件 / r969C2 技能创作发布 / r970C 自学技能 / r987B 并行瓶颈体检）已下沉 `references/knowledge-base.md` 对应节，零丢失。

## 十五、自适应的「何时改」与「改完怎么算好」：漂移门 + 对照验收（2026-11-08 r706A 实拉 · 全文下沉 `references/r706A_漂移门与对照验收.md`）

§十一 EASE/§十三 GEPA 管「拿什么决定改/改完要不要接受」，本章管**触发时机**（虚拟漂移只改描述不动策略、真实漂移才改写）与**验收对照**（与同时部署的等价基线同批跑，critical 指标一票否决，marginal 75/pass 95 双阈值，样本≥50，缺数据单记，Mann-Whitney U+效应量）。摘要不替代全文，落地四步与 River ADWIN / Spinnaker canary 逐字来源见下沉文件。

## 十六、探索-利用门：regret 与估计方差是两种目标（r717A · 全文下沉）

> 目标分叉（A/B 固定分配求干净 ship/kill vs bandit 最小 regret）、探索预算按不确定性衰减（UCB/Thompson 次线性 vs ε-greedy 线性 regret）、三个失效条件（延迟奖励/非平稳/部分反馈）三独点，全文见 `references/r717A_探索利用门.md`。本节仅留路由，以该 references 为准。

## 十七、序贯检验与随时有效推断（2026-11-11 r737B 实拉，≥2 独立域一手交叉）

### r737B-1 ★固定视界检验只允许「读一次」，边跑边看边改=假阳性膨胀

t/z 检验的 α 只在预设样本量那一次成立（Statsig 逐字「you read the metrics once, after you reach that target sample size」）；连续监控每次提前决策都是一次额外的拒绝机会，指标与 p 值随噪声进出显著区，「early decisions can only increase the false positive rate, even when you intend to make a less biased decision」。⇒ 自适应策略「看到提升就改版」若没有 anytime-valid 推断，等于把噪声峰固化成策略改进；验收协议必须先写明「读数时刻是预设一次，还是允许的监控节奏」。

### r737B-2 ★随时有效是可报价的交易，不是免费的停止权

mSPRT 以 Λ_t>1/α 保证「probability of ever falsely rejecting ≤α, regardless of how many times you inspect」；置信序列要求 P(∀t: θ∈C_t)≥1−α 同时覆盖所有时刻，代价是区间更宽（Adobe 逐字「更保守」「界限通常比信賴區間計算更寬」；MetricGate 典型比 1.1–1.5、小样本实例 5.065）且小效应需多 20–40% 观测才达同等 power。⇒ 「能随时停」必须用更宽区间 + 更多样本换；τ 必须**实验前**固定（事后按数据调 τ 抬 I 类错误）；结论报最终置信序列而非二元拒绝，「Do not lower alpha post hoc」。与 §16.2 分工：那条管探索预算怎么分配，本条管停止时刻的统计有效性。

### r737B-3 ★随时有效只管停止时刻，不管设计缺陷、多指标与效应量精度

mSPRT 不控制跨指标 family-wise error（Adobe 对两个以上处理用 Bonferroni 补）；早停显著「doesn't guarantee enough power to detect regressions in other metrics」；早停给的是欠功效的 lift 估计，要准确效应量必须等满预设 power；anytime-valid 修不了非随机分配、错误分母、曝光错配、SRM、指标切换、结果成熟度不足（ABLabz 逐字），更不能用 1 日转化的序列宣称 30 日留存。⇒ 越过停止边界前先过数据质量门（SRM / 曝光日志 / 身份变更 / 事件完整性），快速安全监控与长期有效性指标拆成两套具名程序；与 §17 分工：那条管离线过滤→灰度→全量的部署链，本条管读数链的停止规则。
**提升层**：PI 输入保真 / AI 验收协议 / PDI 结算台账（按轮）。触发词：peeking、fixed horizon、always-valid、confidence sequence、mSPRT、1/α、τ 事先固定、family-wise error、早停效应量。

### r737B 来源与判非（逐字核验）

- `docs.statsig.com/experiments/advanced-setup/sequential-testing`（Statsig 官方，WebFetch 200 全文逐字）：「Traditional A/B tests (t-tests and z-tests) are fixed-horizon tests. When you design the experiment, you set the number of units to observe, and you read the metrics once, after you reach that target sample size.」；「Continuous monitoring of an experiment, or peeking, inflates the false positive rate above the significance level you chose.」；「In frequentist procedures, early decisions can only increase the false positive rate, even when you intend to make a less biased decision.」；「an early significant result on some metrics doesn't guarantee enough power to detect regressions in other metrics」；「Early decisions often produce underpowered lift estimates with high uncertainty … If you need an accurate measurement of the effect size, wait for the full power」；mSPRT 用 Zhao et al. arXiv 1905.10493，逐字展开 Z*_{α/2}、τ、σ 与 p-value* 公式。**一手官方全文逐字**
- `experienceleague.adobe.com/zh-hant/docs/journey-optimizer/.../experiment-calculations`（Adobe 官方，最后更新 2026-10-08，WebFetch 200 全文逐字）：「信賴序列是信賴區間的循序類比」「每個實驗只能計算一次95%信賴區間，以提供相同的95%覆蓋率保證；而不是針對每個新使用者」「信賴序列可讓您持續監視實驗，而不會增加『誤判為真』的錯誤率」；「有了信賴序列，您可以隨時檢視和解讀實驗中的資料，並安全地停止或繼續實驗」；「信賴序列會比固定水平線方法更保守。信賴序列的界限通常比信賴區間計算更寬」；两个以上处理「Bonferroni 更正…控制以系列為基礎的錯誤率」；「統計顯著性…不是成功的可能性」。**一手官方中文全文逐字（第二独立域）**
- `metricgate.com/docs/sequential-testing-always-valid/`（WebFetch 200 全文逐字）：「A confidence sequence is a sequence of intervals such that with probability at least 1 − alpha, every interval simultaneously covers the true parameter.」；mSPRT「Reject when Λ_t > 1/α. This threshold guarantees that the probability of ever falsely rejecting is at most alpha, regardless of how many times you inspect the data.」；「The ratio of confidence sequence width to fixed-horizon interval width typically falls between 1.1 and 1.5 at the planned sample size」（mtcars 实例 5.065）；Limitations 逐字「require 20 to 40 percent more observations」「Tau must be chosen before the experiment; tuning it to observed data inflates type I error」「The mSPRT does not control family-wise error across multiple metrics」；「Do not lower alpha post hoc」「Report the final confidence sequence as the summary of evidence rather than a binary decision」。**工具文档一手逐字（第三独立域）**
- `ab-labz.com/glossary/experiment-design/always-valid-inference`（WebSearch 快照逐字）：「P_H0(there exists t such that p_t ≤ α) ≤ α」「It is stronger than saying P(p_T ≤ α) ≤ α for one fixed, preselected T」；「'Always valid' does not mean always useful, always precise, or immune to bad experimentation」；「It does not fix nonrandom assignment, an incorrect denominator, users exposed to the wrong experience, interference, metric switching」；「Inspect sample ratio mismatch, exposure logging, identity changes, and event completeness before acting on a boundary」「Continuous monitoring can quickly detect harm, but it can also quickly act on a tracking outage」；「A confidence sequence for one-day conversion cannot justify a claim about 30-day retention」。**独立术语站交叉（含实验设计前置清单）**
- **判非**：窄串词边界全库 SKILL.md：`peeking` / `always-valid` / `confidence sequence` / `mSPRT` / `family-wise` **全 0 命中**；`Bonferroni` 唯一命中在 `research/wb-experiment-design`（一般多重比较校正，无 anytime-valid 机制）；`bootstrap` 10 命中均为重采样取区间，无停止规则语义。与既有三节正交：§15 管「何时改（漂移门）」、§16 管「流量怎么分配（bandit vs A/B）」、r733C §十七 管「不部署怎么评估（OPE）」；本轮管「何时可以停」。豆包自留地 WB 0 落地。
- **换道/未采纳**：换道：Statsig 的 Z*_{α/2} / τ / σ 闭式解、MetricGate 的 mtcars 具体数值属厂商实现细节，只取可迁移判据不作公式搬运；Adobe 的「宣告实验为有结论」产品行为不搬；r735A 的 SRM 已由 VI 模块落地，本轮仅把它列为数据质量门的一项，不重复立论。A/C 两轮结论一律不复用。

## 二十三、安全探索：策略优化时「学的过程」本身要被约束，不只最终策略（r760A 独立实拉 2026-11-17，≥3 独立域一手交叉，3 独点；正文下沉 `references/down_AI_r760A_安全探索.md`，零丢失）


## 二十六、异质性处理效应与因果森林（r772A 独立实拉 2026-11-19，≥2 独立域一手交叉，3 独点；正文下沉 `references/r772A_异质性处理效应与因果森林.md`）：§19 CUPED 估准整体 ATE、§21 SUTVA 管随机化独立，均只给平均效应；本章管「同一处理对不同人效果可能相反、ATE 把异质性平均掉」——ULE+unconfoundedness 下用因果森林估 CATE τ(x)。**独点1** honest splitting（构树/估计集分离）+ 分裂准则最大化处理效应异质性（非最小化 MSE），Wager&Athey JASA2018 证 pointwise consistent + 渐近正态 + 可构造置信区间，无关协变量多时强于最近邻匹配。**独点2** 变体分工：Causal Forest（直接平均诚实树 CATE）/ GRF（梯度分裂+importance weights 进局部矩条件，推广出 unconfoundedness）/ DML（DR efficient score 回归低维 CATE）/ DR-learner（高维 CATE 带 oracle 误差上界）/ mcf（多处理、CATE 的 MSE 找分裂），选型先对「统计推断/内部一致/新数据仅凭协变量预测」三性质表。**独点3** τ(x) 是条件平均非 ITE、依赖 unconfoundedness、pointwise 尾部方差大；输出 CATE+置信区间作差异化决策输入层，接 §十五 VOI 判「该 subgroup 再收集信息值不值」、§二十深不确定准则处理区间跨 0。判重：causal forest/因果森林/CATE/DML/GRF 全库本体 0；与 §19/§21/§25 分工不并存，豆包自留地 WB 0 落地。**三独立域逐字来源 + 判非全段见下沉文件。**

## 二十七、Hyperband：固定预算下的多保真资源分配（r776A 独立实拉 2026-11-19，≥2 独立域一手交叉，3 独点；正文下沉 `references/r776A_Hyperband多保真资源分配.md`）：§16 bandit 管「在线自适应怎么分试验预算以最小 regret」，本章管「一次性超参搜索怎么把有限训练预算在候选间重分配」，同用 bandit 语言但目标与部署形态不同。**独点1** 把 HPO 写成 pure-exploration non-stochastic infinite-armed bandit，预算（迭代/样本/特征）分配给随机采样配置，靠 adaptive resource allocation + early-stopping 加速随机搜索（JMLR 2018 报 order-of-magnitude speedup）。**独点2** Successive Halving 的两难是候选数 K 与单候选预算 B/n 不能同时最大：K 大 budget 小会早停误杀慢热候选、K 小会把资源浪费在差配置；envelope 宽度与终损间距决定何时可区分，故首轮预算不是越小越好。**独点3** Hyperband 用 bracket 网格枚举多组 (K,b) 把两难交给预算自动扫（s_max=⌊log_η R⌋, B=(s_max+1)R, K=⌈Bη^s/(R(s+1))⌉, b=Rη^{-s}；s=s_max 最激进、s=0 即随机搜索），用户只给最短检查时间与最长 deadline；但 bracket 相互独立、下个 bracket 仍随机采样浪费前序信息，BOHB 用 TPE 补。判重：Hyperband/successive halving 本体 0（§19 判非句自我登记除外）；豆包自留地 WB 0 落地。**三独立域逐字来源 + 判非全段见下沉文件。**

## 二十八、贝叶斯优化：评估很贵时，用代理模型决定「下一个试哪个配置」（r780A 独立实拉 2026-11-20，≥3 独立域一手交叉，3 独点；正文下沉 `references/r780A_贝叶斯优化与采集函数.md`）：§27 Hyperband 管「固定预算怎么在随机候选间重分配训练资源」，本章管「每次评估都很贵、无法求导时，用历史观测建概率代理并主动选下一个评估点」——一个改资源分配、一个改选点方式，可叠加不合并。**独点1** BO=概率代理+采集函数两段式，适用「黑盒/昂贵/有噪/无梯度」；GP 后验给 μ（均值）与 σ（不确定性），采集函数把两者合成选点准则，目的是「不陷进第一个局部最优」；GP 精确推断 O(n³) 且观测数通常只在数十到数百，n 上千即失去便宜前提。**独点2** EI/PI/UCB 三种采集函数是同一权衡的不同旋钮：EI 无额外参数、PI 由 ξ 从利用推向探索、UCB 由 κ 增大探索；三者流行的真原因是可微、易算、能用 L-BFGS-B 直接最大化；LCB 是把「纯探索的 σ」repurpose 成 μ−κσ。报告「用了 BO」须写代理/采集函数/旋钮值/当前最优定义四件。**独点3** 解析采集函数只对顺序单点有效，并行批/异步下 intractable，须换 Monte Carlo 采集（reparameterization + Cholesky 下三角 L + 随机优化器 Adam），异步把 pending points 当 fixed 处理；三类扩展 multi-fidelity（便宜近似加速）/batch（并行机会）/高维（降维或结构核）各有存在理由。判重：BO 本体全库 0 专节（豆包自留地 DSPy MIPROv2 一句 WB 0 落地；§16 bandit 最小 regret 异命题）⇒「优＝加厚现有」。**三独立域逐字来源 + 判非全段见下沉文件。**

## 二十九、元学习 / MAML：学的是「几步就能适配新任务」的初始化，不是单任务最优权重（r784A 独立实拉 2026-11-20，≥2 独立域一手交叉，3 独点；正文下沉 `references/r784A_元学习MAML.md`）：§24 持续学习管「别忘旧任务」、§27/§28 管「搜索怎么分配/选点」，本章管「跨任务学一个对梯度敏感、少量样本即可适配的初始化」。**独点1** 双层优化=内循环 `θ'=θ−α∇L_T(D_tr)` 支持集适配 + 外循环 `min_θ ΣL_T(θ',D_te)` 穿过内循环反传，目标是把 θ 放在梯度下降特别有效的区域；须声明任务分布/内外学习率/内步数三件。**独点2** 二阶导是代价核心；FOMAML 丢二阶近乎不掉性能、Reptile 不穿优化只把初始化朝适配后参数推、Meta-SGD 连逐参学习率一起学——同一目标的不同「过不过二阶/学不学逐参」旋钮。**独点3** 与迁移学习（为单一源任务优化）不同、需任务共享结构前提；任务太杂/分布太窄 meta-overfit，简单微调基线可追平 ⇒ 启用前先验任务共享性。判重：MAML/元学习/learn-to-learn 本体全库 0（artifact-verification 命中 RATED 在线 bandit 重排，异命题）。**两独立域逐字来源 + 判非全段见下沉文件**（WebFetch 200 全文：aiwiki + wikiprompt；arxiv 1707.02937 ID 抓错弃用如实登记）。

## 三十、基于势函数的奖励塑形：加中间奖励而不改变最优策略（r788A 独立实拉 2026-11-22，≥2 独立域一手交叉，3 独点；正文下沉 `references/r788A_基于势函数的奖励塑形.md`）：§23 安全探索管「学的过程受约束」、§28/§29 管「评估很贵/跨任务怎么学」，本章管「稀疏奖励下加中间奖励，怎样保证不改原本最优策略」。**独点1** Ng/Harada/Russell 1999 定理：势函数 Φ 有界但任意，塑形项 F(s,s′)=γΦ(s′)−Φ(s) 使 V~*=V*−Φ、Q~*=Q*−Φ 故最优策略不变；沿轨迹折扣求和望远镜抵消只剩 −Φ(s0)+γTΦ(sT)、终态势能为 0 时退化成只与起点有关的常数，策略序不变；非此形式的附加项会改最优策略（抓取奖励被反复抓取—松开刷分、悬停不拉抽屉）。**独点2** 定理不给「首选 Φ」：取 Φ=V* 时贪心即时塑形奖励即最优但 V* 未知；距离势 Φ=−d(s,goal)、γ=1 ⇒ F=d(s)−d(s′)；Wiewiora 2003 证 PBRS 等价于 Q 值初始化（Q-learning/Sarsa），Dynamic PBRS（Devlin & Kudenko 2012）势函数随 MDP 时间步变仍收敛，BSRS 是 MDP 步固定但训练步变——两个「动态」含义不同须分清。**独点3** PBRS 只保策略不变不保学得更快更稳，写不出势函数（「这段对话进展如何」）时不适用；线性变换 r′=pr+q(p>0) 也保策略不变但 indefinite horizon 下 q 大正/负诱发放弃或循环；与 §16 bandit 目标函数分裂、§23 安全规格独立分工，判重全库本体 0，豆包自留地 WB 0 落地。**两独立域逐字来源 + 判非全段见下沉文件**（WebFetch 200 全文：arXiv2501.00989 + Walking Labs 中文教程；growbotics/AAAI/ICAPS 交叉快照）。

## 三十一、课程学习：同一批数据按什么顺序喂，也是自适应旋钮（r792B 独立实拉 2026-11-22，≥2 独立域一手交叉，3 独点；正文下沉 `references/r792B_课程学习.md`）：§27/§28/§29/§30 管预算/选点/跨任务初始化/奖励塑形，本章管「单任务内数据顺序」。**独点1** 一门课程 = scoring function（人工先验/教师置信度/自身 loss 三路定难度）+ pacing function（难样本进池速度）；自步学习用当前 loss 自构课程免教师，但阈值升太慢会锁死难样本成反馈环（JMLR 逐字过拟合/不稳定 + TheoremPath 反馈环）。**独点2** 全局难度（最优假设处的 loss）vs 局部难度（当前假设处的 loss）解开「课程 vs 难例挖掘」矛盾：课程按外在全局难度排、同时不在对当前假设太易的样本上浪费时间；收敛率随全局难度单调降、随固定全局下的局部难度单调升；hard mining/boosting 降梯度方差、课程找好 basin，解不同问题非互斥。**独点3** 收益比直觉少（Wu/Dyer/Neyshabur 数千次训练：标准图像基准上随机增长池追平易到难，只在预算受限/标签有噪时明显获益）；窄课程烤进 shortcut；RL 晋升规则须多迭代平均+换关后等待+低失败率与长 episode 双条件，单迭代规则被噪声带跑。与 continual/active/transfer learning 分工：那些改任务或标签，课程只重排单一固定任务数据。判重：课程学习/self-paced/scoring/pacing 全库本体 0，豆包自留地 WB 0 落地。**三独立域逐字来源 + 判非全段见下沉文件。**

















## 下沉批次 r9007–r9023（共 17 条：r9023、r9022、r9021、r9020、r9019、r9018、r9017、r9016、r9015、r9014、r9013、r9012、r9011、r9010、r9009、r9008、r9007，原文已下沉 references/knowledge-base.md 同名节，零丢失）
## 下沉批次（r9001，共 1 节，KB-only）（全文见 references/knowledge-base.md）
## r1117C · 多 agent 进化：档案库 + 双模型分工 + 可验证适应度 + 变异多样性（全文下沉 `references/r1117C_多agent进化全文.md`，零丢失）
## r1150C · 意图分三档：时钟/事件/愿望，别把三者混成一个"提醒"（来源：OpenClaw《Standing intents》`docs.openclaw.ai/concepts/standing-intents` 249,271B / 35,506 字符，2026-12-07 r1150C 一手实拉；逐串命中 `A standing intent is an event-conditioned instruction such as "when the release candidate is mentioned, remind me to verify rollback ownership."` / `Standing intents are prospective memory. They remember what to do when a trigger appears; they do not schedule work for a clock time.` / `Put aspirations in MEMORY.md, a project note, or another maintained Markdown file with an explicit review date.`）

- **三档分工**：时间型="周五 9 点提醒我"→定时任务；**事件型**="当有人提到上线清单，提醒我确认回滚负责人"→常驻意图（standing intent）；**愿望型**="这季度改进发布清单"→写进 MEMORY.md/项目笔记并**带复核日期**。三者混用，会让"目标"退化成待办清单、"提醒"退化成许愿。
- **事件型意图是前瞻记忆，不是排期**：它只在"触发器出现"时被检查，不占时钟；存于该 agent 的 SQLite（`agents/<agentId>/agent/openclaw-agent.sqlite`），不新增配置键、不建 sidecar。
- **生命周期六态**：`pending`（已存未武装）→`armed`（可匹配）→`fired`（命中、等冷却）→ 冷却后回 `armed`；`done`=触发预算耗尽；`expired`=过期；`cancelled`=显式取消后不可再触发。匹配一次 `fire_count++`、记 `last_fired_at`。
- **取消永远是显式状态，不从对话推断**：把库里那一行移到 `cancelled` 才算取消；ProEvent（arXiv:2607.17701）发现主动式系统普遍**过度触发且不会取消**，所以取消是持久状态而不是模型判断。
- **结构匹配 + 触发预算**让召回不随上下文增长而漂移：TriggerBench（arXiv:2606.23459）显示前瞻召回随上下文变长而衰减，最终退化成"总是提醒"的启发式；因此必须给触发词/作用域（频道、发送者）/过期时间/**触发次数上限**/冷却。
- 判据：建事件提醒必须写全"触发词 + 作用域 + 过期 + 次数上限 + 冷却"；**没写预算的提醒迟早变噪音**；用户说"别提醒了"要落状态（cancelled），不许靠"我记住了"。
- **提升层**：工作流（提醒分档与状态机）/ 可复用 Skill（意图生命周期模板）。触发词：standing intent、事件型提醒、前瞻记忆、fire budget、触发预算、cooldown、fire_count、last_fired_at、armed、cancelled、显式取消、always-remind 漂移、TriggerBench。

## r898B · HER 事后经验回放：把失败轨迹重标注成"已达目标"的成功经验（AI · 2026-12-07 实拉，2 独立域一手交叉，3 独点；全文见 `references/r898B_HER事后经验回放.md`）
- **★稀疏二元奖励下 HER 改数据标签不改奖励函数**：把一条未达原目标的轨迹，按其中实际达成的状态改写 desired_goal 并重算奖励，存成一条成功转移；"改变目标改变奖励与策略输入，却不改变环境动力学"——这是它必须配离策略算法（DQN/DDPG/SAC/TD3）的原因；被作者称为隐式课程（解释非单独验证机制）。与 UVFA 分工：UVFA 给状态+目标条件价值函数，HER 的独特贡献是回放策略。
- **★采样策略 future/episode/random 与 k 定成败**：future=同回合后续状态的 k 个目标、episode=回合任意位置、random=训练历史；除 random 外都几乎解决推与拾取放置，滑动任务只有 future 且 k=4 或 8 近完美；k>8 因普通回放占比过小反而降性能。成功判据推/放置<7cm、滑<20cm。
- **★实证与边界**：5 种子下无 HER 的 DDPG 三任务均失败，加计数探索仅滑动有进展，DDPG+HER 近完美解决三项（Edgepedia 交叉成功率推 98.5%/滑 62.3%/放置 64.8%）；简单塑形奖励 DDPG 与 DDPG+HER 都未解决任何任务；仿真策略迁移实体 Fetch 初 2/5，加 σ=1cm 观测噪声重训后 5/5（试验少只证明可迁移）。要求环境报 desired_goal/achieved_goal 且奖励可重算；SB3 v1.1.0 起 HER 以 HerReplayBuffer 类接入。报四件=目标条件且稀疏/是否离策略/采样策略与 k/是否有 achieved_goal 可重算。
- 来源：Andrychowicz et al.《Hindsight Experience Replay》NeurIPS 2017 / arXiv:1707.01495——alphaXiv 中文全文逐字（WebFetch 200）+ Edgepedia/具身名词表/GitCode SB3 指南三域交叉，2026-12-07；ar5iv HTML 返图片壳如实登记。

## r900B · IRL 逆强化学习：从演示反推奖励，奖励不唯一是本质困难（正文下沉 `references/r900B_IRL逆强化学习.md`，零丢失）
## r902B · DDPG 确定性策略梯度：把 DQN 的经验回放搬到连续动作域（AI · 2026-12-07 实拉，2 独立域一手交叉，3 独点；全文见 `references/r902B_DDPG确定性策略梯度.md`）
- **★定位=连续动作域的 actor-critic / model-free / 离策略**：arXiv:1509.02971 Lillicrap et al. 摘要逐字「We adapt the ideas underlying the success of Deep Q-Learning to the continuous action domain. We present an actor-critic, model-free algorithm based on the deterministic policy gradient that can operate over continuous action spaces.」；「robustly solves more than 20 simulated physics tasks, including classic problems such as cartpole swing-up, dexterous manipulation, legged locomotion and car driving」且「competitive with those found by a planning algorithm with full access to the dynamics of its derivatives」、可从 raw pixel 端到端学。SB3 官方逐字「combines the trick for DQN with the deterministic policy gradient, to obtain an algorithm for continuous actions」；动作空间表只有 Box ✅、Discrete/MultiDiscrete/MultiBinary/Dict ❌——与 §r863B DQN（离散价值）正交。DPG 定理出处 Silver et al. PMLR v32（2014）。
- **★四件套与其默认参数**：①经验回放「Collect experiences and store them into a ReplayBuffer」（off-policy 才能复用）；②target 双网络 Polyak 软更新——SB3 逐字 tau 是「the soft update coefficient ("Polyak update", between 0 and 1)」默认 0.005；③探索噪声必须与确定性策略配对「action_noise ... Required for deterministic policy (e.g., TD3). This can help for hard exploration problem.」，SB3 提供 NormalActionNoise 与 OrnsteinUhlenbeckActionNoise；④actor 输出确定性动作（非随机策略采样）。SB3 构造函数默认：learning_rate=0.001 / buffer_size=1e6 / learning_starts=100 / batch_size=256 / tau=0.005 / gamma=0.99 / train_freq=1 / gradient_steps=1 / n_steps=1 / action_noise=None / policy_kwargs→TD3Policy（net_arch、activation_fn=ReLU、n_critics=2）。SB3 明确「we treat DDPG as a special case of its successor TD3」「they share the same policies and same implementation」——实现层同一不等于机制等价。
- **★边界=它正是 TD3 三件套要修的对象**：§r825B TD3 逐字「TD3 is a direct successor of DDPG and improves it using three major tricks: clipped double Q-Learning, delayed policy update and target policy smoothing」——DDPG 的函数逼近误差 + Q 高估 + 自举误差累积是TD3 的动机，报「用了 DDPG」若不交代是否已上这三件套等于漏报风险。与 §r801C SAC（最大熵+squashed Gaussian+twin Q）、§r797C PPO（on-policy+clip）、§r817B MBPO（模型短分支）、§r898B HER（必须配离策略 DQN/DDPG/SAC/TD3）分工——那些改目标/采样/数据标签，DDPG 是连续确定性基线本身。报四件=连续动作/replay+target tau/探索噪声类型/是否已叠加 TD3 修正。
- 判非：DDPG 在库内此前仅作 TD3/SAC/HER/DoubleQ 的配套词出现（§r825B/§r801C/§r898B/§r863B），无机制专节；本条补底座，与那些不并存。豆包自留地 WB 0 落地。
- 来源：Stable-Baselines3 官方 DDPG 文档 WebFetch 200 全文逐字（构造签名/全部参数默认/动作空间表/action_noise/TD3Policy/net_arch/replay/target 更新）+ arXiv:1509.02971《Continuous control with deep reinforcement learning》(Lillicrap et al., 2015/2019 v6) 摘要 WebFetch 200 逐字，2026-12-07；OpenAI Spinning Up DDPG 页 WebFetch 本地回退禁用如实登记（其 DPG 引文经 SB3 官方 References 转录）。


## r904B · MAP-Elites 质量多样性：照亮的搜索空间，不是找单一最优（AI · 2026-12-08 实拉，3 独立域一手交叉，3 独点；全文见 `references/r904B_MAP-Elites质量多样性.md`）
- **★定位=照亮搜索空间产出多样高质解集**：Edgepedia 逐字"maintains a grid archive of the best solution found in each cell of a user-defined feature space, so that it returns a large set of high-performing but qualitatively different solutions rather than a single optimum"；Mouret & Clune 2015 arXiv:1504.04909，与 NSLC 并列 QD 两大奠基算法。三好处=揭示性能与关注维度关系/产出多样强解/更广覆盖通常达更优整体结果。
- **★机制=评价返回两样东西 + 网格存档**：逐字"a fitness value measuring quality, and an n-dimensional behavioral descriptor describing how the problem is solved"；行为空间切 niches 成 map/archive，每格只留该 descriptor 下最优 elite；迭代=均匀随机选格→变异/交叉→"a candidate is stored if its cell is empty or if it outperforms the current occupant"；初始固定分布采样、每轮固定方差各向同性高斯扰动。因选择均匀，"diversity is acquired passively ... once filled, they are not forgotten"。指标 QD-score（Pugh et al. 2015）。
- **★变体谱系 + 报四件**：CMA-ME（存档+CMA-ES 全秩高斯、发现新格者排在只改善旧格者之上、标准 QD 指标翻倍）、MENOV（选择正比 novelty 修"original does not preferentially explore under-represented behaviors"）、MEPGD（每 bin 存俩抗停滞）、CVT MAP-Elites（Voronoi 质心划 niche）、ME-MAP-Elites（异质 emitter + bandit 动态选）、Differentiable QD；pyribs / pymap_elites 实现。与 NSLC 分工=NSLC 非结构化容器+距离阈值、MAP-Elites 显式结构化网格。PBT-MAP-ELITES（arXiv:2303.12803）把 PBT 与之结合，各 agent 独立 buffer 避 off-policy，"pursuit of diversity makes it possible to find high-fitness solutions that standard PBT misses"（陷阱/欺骗性奖励环境）。报四件=行为描述符是什么几维/存档粒度与更新规则/哪个 emitter 变体/指标报 QD-score 而非单最优 fitness。与 §r894B PBT（单一最优 schedule）、§r823B RND/§r792B 课程（改奖励或数据）、§r776A HB/§r780A BO/§r784A MAML（找单配置）分工；全库 0 专节、豆包自留地 WB 0 落地。
- 来源：Edgepedia 中英双词条《MAP-Elites》全文 WebFetch 200 逐字（11 条原始文献著录）+ arXiv:1504.04909 + alphaXiv arXiv:2303.12803 交叉 + pyribs/pymap_elites 实现，2026-12-08。


## r906B · 进化策略 ES：零阶黑盒优化，用共享随机种子只传标量回报扩到千核（AI · 2026-12-08 实拉，≥2 独立域一手交叉，3 独点；全文见 `references/r906B_进化策略ES.md`）
- **★定位与更新式（arXiv:1703.03864 摘要逐字）**："We explore the use of Evolution Strategies (ES), a class of black box optimization algorithms, as an alternative to popular MDP-based RL techniques such as Q-learning and Policy Gradients." 零阶无梯度——在参数空间采样高斯扰动 ε_i，按目标值反推近似梯度 `θ_{t+1}=θ_t+α/(nσ)ΣF(θ_t+σ ε_i)ε_i`，即"目标函数关于高斯分布均值的梯度的蒙特卡洛估计"；不做 GA 的选择/交叉/变异，维护连续分布均值与方差。Salimans/Ho/Chen/Sidor/Sutskever 2017。
- **★三优势 + 并行机制（摘要逐字）**："By using a novel communication strategy based on common random numbers, our ES implementation only needs to communicate scalars, making it possible to scale to over a thousand parallel workers."——所有 worker 共享随机种子序列、ε_i 可被彼此复现，只广播标量回报 F_i 而非整个梯度向量。"This allows us to solve 3D humanoid walking in 10 minutes and obtain competitive results on most Atari games after one hour of training."（80 机 1440 CPU，MuJoCo 10 分钟 vs A3C 32 核 10 小时；数据效率约为 TRPO 的 1/10 但墙钟大幅领先）。黑盒鲁棒="invariant to action frequency and delayed rewards, tolerant of extremely long horizons, and does not need temporal discounting or value function approximation"。
- **★三 trick + 局限 + 报四件**：镜像采样（成对 ε 与 −ε，方差降约一半）+ fitness shaping（秩变换 `[1000,20,18,15,10]→[5,4,3,2,1]`，消离群点主导）+ 权重衰减（防参数幅值过大失扰动比例）。局限=加噪声须改变行为（虚拟批归一化缓解）、稀疏奖励无效（Montezuma 找钥匙）、监督学习比反向传播慢达 1000 倍、维度越高采样越多。判据=先看三条件（目标不可微/可海量并行/长视界延迟奖励）再决定用 ES；报四件=采样分布与 σ/是否镜像+塑形/通信粒度（标量 vs 梯度）/数据效率与墙钟取舍。与 §r894B PBT（超参 schedule）、§r904B MAP-Elites（质量多样性存档）、§r780A BO（代理选点）、§r797C PPO/§r880B TRPO（一阶策略梯度）分工不并存；全库 ES 本体 0 专节、豆包自留地 WB 0 落地。
- 来源：arXiv:1703.03864 摘要与 PDF 原文 WebFetch 200 逐字 + CSDN《OpenAI 2017 Evolution Strategies》+ AgentLensHQ 中英双词条 + alphaXiv AlphaZeroES（2406.08687）交叉，2026-12-08。

## r908B · MCTS / UCT：把多臂老虎机的 UCB1 搬进树节点，用模拟替代启发式评估（AI · 2026-12-08 实拉，≥2 独立域一手交叉，3 独点；全文见 `references/r908B_MCTS与UCT.md`）
- **★定位与四阶段（Kocsis & Szepesvári ECML 2006 全文逐字）**：「For large state-space Markovian Decision Problems Monte-Carlo planning is one of the few viable approaches to find near-optimal solutions. In this paper we introduce a new algorithm, UCT, that applies bandit ideas to guide Monte-Carlo planning.」（LNAI 4212 pp282-293，DOI 10.1007/11871842_29，被引 5000+）。四阶段=选择（根到叶，用 UCT 选子）→扩展（未完全展开节点加子）→仿真（随机策略 rollout 到终局）→反向传播（结果沿路径更新访问数与价值）；节点存 N（访问次数）与 Q（累计价值）。「in finite-horizon or discounted MDPs the algorithm is shown to be consistent and finite sample bounds are derived on the estimation error due to sampling」。
- **★UCT 公式与探索项**：`UCT(v_i)=w_i/n_i + C·sqrt(ln n_p / n_i)`（w_i/n_i 是利用项即平均收益，第二项是探索项，C≈√2 通常经验取，n_p 父访问数、n_i 自身访问数；源自 Auer/Cesa-Bianchi/Fischer 的 UCB1，n_i=0 视为无穷大确保每个动作至少被尝试一次）。即"在高平均胜率的利用与对少数模拟动作的探索间保持平衡"，这是 MCTS 的精要所在。AlphaZero 以学习而来的价值-策略网络替换随机 rollout，提供先验与叶节点评估。
- **★anytime + 收敛前提 + 偏置随深度衰减**：MCTS 是 anytime 基于模型的规划器——思考越久答案越好，但**依赖模拟器或已知动态**（无模型无法展开节点）；一致性/有限样本界只在有限视界或折扣 MDP 成立，收敛到最优需无限时间与内存且要建完整搜索树并充分走遍每条路径（此时广度优先可能更优）。P-game 树实验：UCT 收敛到正确走法约需 `O(B^(D/2))` 叶节点、与 alpha-beta 同阶，允许小失败率时更快，纯 MC/均匀采样明显更差；偏置序列随深度衰减 `c_{t,s}=(ln t/s)^((D+d)/(2D+d))`（D=估计游戏长度、d=节点深度，因确定性问题的价值收敛更快）。⇒ 报四件=是否有模拟器/已知动态、C 取值与是否随深度衰减、rollout 是随机还是学习网络先验、预算（迭代数/时间）与是否需 anytime 近似。与 §r717A 多臂老虎机（平铺臂、regret 最小化 vs 估计方差分叉）、r880B TRPO/r797C PPO（一阶策略梯度）、r906B ES（零阶黑盒）、r894B PBT/r904B MAP-Elites（超参与质量多样性）分工——MCTS 是在线树搜索规划、不是学参数；全库 MCTS 无专节，豆包自留地 WB 0 落地。
- 来源：Kocsis & Szepesvári《Bandit based Monte-Carlo Planning》ECML 2006(LNAI 4212) Springer PDF 摘要/正文逐字检索片段（WebFetch PDF 直链本地回退禁用如实登记，经 WebSearch 命中摘要与正文）；Wikiwand 中文《蒙特卡洛树搜索》四阶段 + UCT 提出者 + UCB1 承继全文；聚合数据/AI 智能范式网 MCTS 四阶段与 UCT 公式逐字交叉。均 2026-12-08。

## r1219K · 内在动机：外部奖励还没来，先用「新奇/预测误差」给自己发工资（AI · 2026-12-10 实拉，≥2 独立域一手交叉，3 独点；全文见 `references/r1219K_内在动机与RND.md`）
- **★稀疏奖励为什么要内在奖励**：Walking Labs 逐字——蒙特祖玛的复仇里 `ε-greedy` 撞到第一个奖励的概率只有 `10⁻¹⁸`；内在奖励在外部奖励出现前就提供学习信号。Oudeyer/NIPS 2006 定义：内在动机是「为行为本身而做」，发展出可复用技能层级而非针对单一任务。→ 判据：UCB 在无状态老虎机有效，但高维视觉长时程任务需要独立的探索机制，不能靠调 ε。
- **★ICM 与 RND 的机制差别**：ICM（Pathak 2017）以「学习特征空间里前向模型预测不准」作内在奖励，另用逆向模型学出忽略不可控噪声的特征；RND（Burda 2018）更简单——一个随机初始化后冻结的 target 网络 + 一个被训练的 predictor，`r_int(s)=‖z_pred(s)−z_target(s)‖²`，少见状态预测误差大→奖励高，学过→降低，常配 β 缩放到总奖励 `r_ext + β·r_int`。→ 判据：RND 不需要动作信息也不需要逆向模型，实现更轻；ICM 需前向+逆向双模型。
- **★noisy-TV 是试金石 + 长短探索**：Edgepedia 逐字「基于预测误差的智能体会被不可预测的噪声吸引，即『白噪声/噪声电视』问题」；jovana 逐字「任何奖励『原始不可预测性』的好奇心，都会盯住无法化约的随机性」。特征空间法（ICM 逆向模型）与固定随机目标法（RND）正是为抵抗它。方法分知识型（新颖性/预测）与能力型（奖励学习进展）；NGU/Agent57 同时管短期(单回合内)+长期(跨回合)探索，Agent57 是首个在 57 款 Atari 全部超人类的算法。→ 报四件：奖励类型（外/内/混合+β）、「新奇」口径（预测误差/伪计数/学习进展）、抗 noisy-TV 机制、探索时间尺度。与 §UCB-Thompson 分工：那些是臂级不确定性，本条是状态级内在奖励。
- 来源：Walking Labs《12.1 内在动机与探索》全文（10⁻¹⁸/ICM/RND/NGU/Agent57）；Edgepedia《内在动机与好奇心驱动的探索》中英要点表（分类/标志算法/noisy-TV/Agent57）；Washington University 学位论文《Comparative Analysis of Intrinsic Reward-Based RL Algorithms》PDF（RND 两网络/MSE 内在奖励/PPO 集成伪代码）；NeurIPS 2006《Intrinsically Motivated Reinforcement Learning》(Oudeyer) 摘要与正文。均 2026-12-10 逐字。

## r1221B · Diffusion Policy：策略不输出动作，而是学动作分布的 score 梯度、迭代去噪出一段动作序列（AI · 2026-12-10 实拉，≥2 独立域一手交叉，3 独点；全文见 `references/r1221B_DiffusionPolicy扩散策略.md`）
- 策略表示族三分（显式/隐式/扩散·action-score 梯度 K 步去噪，模仿学习非在线奖励优化）+ 三贡献（receding horizon/visual conditioning/time-series transformer）+ 多模态锁定（每次 rollout 锁一个模式）+ 实证 12任务/4基准 +46.9%/边界（K 步去噪/演示 100–200/欠驱动），与 §r797C PPO/§r820B Decision Transformer 分工。**全文与逐字来源已下沉**至 `references/r1221B_DiffusionPolicy扩散策略.md`（零丢失）。


## r1223B · AWAC：离线预训练→在线微调，靠指数优势权重隐式贴近数据分布（AI · 2026-12-10 实拉，≥2 独立域一手交叉，3 独点；全文见 `references/r1223B_AWAC优势加权ActorCritic.md`）
- **★目标=最大化优势 + KL 贴近行为策略 π_β（公式 8/9 逐字）**：`π_{k+1}=argmax_π E_{a~π}[A^{π_k}(s,a)]` s.t. `D_KL(π‖π_β)≤ε`，`A^{π_k}=Q^{π_k}−V^{π_k}`。critic 走标准离线 TD `L_Q=E[(Q_φ−(r+γ max Q_{φ′}))²]`、回放池同存离线+在线数据。→ 约束对象是**数据分布 π_β**（抑制 OOD 动作），不是在线 PPO 的更新步幅；本条是「离线到在线过渡」算法，与 §r797C PPO/§r801C SAC（纯在线）正交。
- **★隐式约束=KKT 闭式解 + 监督加权回归（最易被误判处）**：不显式学 π_β——KKT 拉格朗日 `L(π,λ)=E[A]+λ(ε−D_KL)`，闭式解逐字 `π*(a|s) ∝ π_β(a|s)·exp((1/λ)A^{π_k}(s,a))`；投影到参数策略化为 `J(φ)=E_{(s,a)~D}[log π_φ(a|s)·exp((1/λ)A^π(s,a))]`（d3rlpy 逐字 `A=Q(s,a)−Q(s,a′)`）。d3rlpy 点明与 AWR 差别=AWAC 用 TD 训练的 Q（样本效率更高）而非 MC 回报。→ 判据：说"离线 RL 就得显式建行为模型"时，AWAC 证明可省；λ→∞ 退化为行为克隆，exp 权重需 clamp（实现 max_weight=20）。
- **★分工与边界**：vs §r815B CQL（改 Q 目标加保守下界，α 太大退化 BC）AWAC 改 actor 目标；vs §r832B IQL（expectile 上分位映射）二者皆隐式但机制正交；vs §r900B GAIL（对抗判别模仿、需同分布状态访问）AWAC 用 Q 优势加权、不需偏好标签（与 §r808B DPO 分工）。实证=三域高维稀疏奖励，Shadow Hand 笔旋转约 12 万步（~20 分钟真实交互）学会、竞争方法开门/重定位全败。边界=离线数据须覆盖目标状态动作（没有的动作权重 0）、λ 需调、数据差时优势估计噪声大；不替在线探索/保守离线。报四件=critic TD vs MC、约束对象、是否显式行为模型、λ/权重 clamp。论文真号 arXiv:2006.09359（初拉误记 2006.04779 已更正）。
- 来源：arXiv:2006.09359 官方 PDF 全文逐字（摘要+§IV 公式 8/9/10+闭式解）+ alphaXiv 中英全文 + d3rlpy 官方实现文档。均 2026-12-10。


## r1242B · NoisyNet 参数空间噪声：扰动权重而非每步抖动作，一次采样管一整段策略（AI · 2026-12-11 实拉，≥2 独立域一手交叉，3 独点；全文见 `references/r1242B_NoisyNet参数空间噪声.md`）

- **★探索对象从动作层搬到权重层，得到「跨步一致、状态相关」的探索**：原论文逐字「We introduce NoisyNet, a deep reinforcement learning agent with parametric noise added to its weights, and show that the induced stochasticity of the agent's policy can be used to aid efficient exploration」；噪声线性层 `y=(μw+σw⊙εw)x + μb+σb⊙εb`（μ/σ 可学习、ε 零均值固定统计）。关键洞察逐字「a single change to the weight vector can induce a consistent, and potentially very complex, state-dependent change in policy over multiple time steps」——对比 dithering 方法每步注入去相关、且 ε-greedy 是 state-independent 噪声。→ 判据：**一次采样=一个策略，在多步内一致且随状态分化**；"权重不确定性更大→策略决定变化更多"是探索来源。与 §r801C SAC（熵目标）/§r1219K RND（新奇奖励）分工：那些改目标/奖励，本条改权重分布本身。
- **★噪声尺度由 RL 损失自己学，不需手调退火表**：逐字「The variance of the perturbation is a parameter that can be considered as the energy of the injected noise. These variance parameters are learned using gradients from the reinforcement learning loss function, along side the other parameters of the agent.」梯度 `∇L̄(ζ)=∇E[L(θ)]=E[∇_(μ,Σ) L(μ+Σ⊙ε)]≈∇_(μ,Σ) L(μ+Σ⊙ξ)`（单样本 Monte Carlo）。结论逐字「the amount of noise injected in the network is tuned automatically by the RL algorithm. This alleviates the need for any hyper parameter tuning (required with standard entropy bonus and ε-greedy types of exploration)」。初始化逐字：非因式 σ 全设 0.017；因式 μ~U[−1/√p,+1/√p]、σ=σ₀/√p、σ₀=0.5。⚠️**纠偏**：`σ=softplus(μ_σ)` 出自同期 Plappert et al.2017《Parameter Space Noise for Exploration》，**不在本文**——NoisyNet 的 σ 直接是可学习参数、噪声分布限高斯；原文逐字区分「Our method thus differs by the ability of the network to adapt the noise injection with time and it is not restricted to Gaussian noise distributions」。
- **★因式分解省随机数 + 替换启发式的实证边界**：独立高斯每权重一噪声（pq+q 个随机变量）；因式分解逐字 `εw_(i,j)=f(ε_i)f(ε_j)`、`εb_j=f(ε_j)`、`f(x)=sgn(x)√|x|`（p+q 个），理由逐字「reduce the compute time of random number generation ... especially prohibitive in the case of single-thread agents such as DQN and Duelling」→ DQN/Dueling 用因式、分布式 A3C 用独立。替换=DQN/Dueling 去 ε-greedy 改对随机化 Q 贪心、每 replay 步重采样；A3C 去熵奖励、策略网络全连接层换噪声层、用 n-step return 且「noise ... consistent for the whole roll-out」即 `∀i, ε_i=ε` 才无偏。57 款 Atari 中位 human-normalized DQN 83→123(+48%)/Dueling 132→172(+30%)/A3C 80→94(+18%)；边界=参数随机化**不保证深度探索、不估贝叶斯后验**，论文未做固定噪声对照故不能把增益全归给探索，Dueling 均值反降（中位升）。与 §r825B TD3（目标策略平滑）/§r906B ES（零阶只传标量）分工。
- 来源：arXiv:1706.10295《Noisy Networks for Exploration》官方摘要页 + arXiv HTML v3 全文 WebFetch200 逐字（摘要/式9–13/初始化/替换细节/表1）+ Gatsby UCL 作者 PDF 全文（A3C rollout ε 一致/57 游戏 human-normalized 口径）+ alphaXiv 中英全文 + AI-Practices 开源实现 noisy.py 交叉。均 2026-12-11。

## r1244C-3 · 跨宿主技能分发：按"适配后字节"判漂移，写前全目标预检（2026-12-11 实拉；全文见 `references/r1244C3_跨宿主技能分发.md`，零丢失）


## r1244B+1 · PER 优先经验回放：均匀采样按「经历频率」复盘，PER 按「TD 误差/惊讶度」挑着复盘，再用 IS 权重把分布偏移付账（AI · 2026-12-11 实拉，≥2 独立域一手交叉，3 独点；全文见 `references/r1244B1_PER优先经验回放.md`）

> 轮号注：本条属 r1246B 批次，节号沿用 agent-evolution 正文已有的 `r1244B` 之后顺序（r1244B+1）以免与已占节号冲突；检索触发词以 `PER` / `Prioritized Experience Replay` 为准。

- **原论文主张与实证口径**（arXiv:1511.05952 Schaul/Quan/Antonoglou/Silver, ICLR2016，摘要 WebFetch 逐字）：`Experience transitions were uniformly sampled ... regardless of their significance`；`replay important transitions more frequently, and therefore learn more efficiently`；`DQN with prioritized experience replay achieves a new state-of-the-art, outperforming DQN with uniform replay on 41 out of 49 games`。→ 判据：**41/49 是论文设定下的对比数，不普适成「PER 总赢」**；价值命题是「高 TD 误差=当前价值估计最不准、最有学习潜力」，不是「最近的经验更重要」。
- **三公式两种优先级变体**（PyTorch RL 官方 PrioritizedSampler 文档 + alphaXiv 原论文中文全文逐字交叉）：优先级 `p_i=|δ_i|+ε`（ε 防零优先级永不采样）；采样概率 `P(i)=p_i^α / Σ_j p_j^α`（α=0 退化为均匀、α=1 全按 TD 误差、常用 0.4–0.7）；IS 权重 `w_i=(N·P(i))^{-β}`（β=0 偏向高优先级不纠偏、β=1 完全纠偏但可能不稳，训练中 0.4–0.6 退火到 1.0）。**比例式**（proportional）用 sum tree 叶子存优先级、内部节点存和，采样/更新 O(log N)；**排序式**（rank-based）`p_i=1/rank(i)` 配二叉堆 + 分层采样，对离群点更鲁棒。→ 判据：**ε 与 β 退火缺一都会出隐性故障**：ε 太小数值不稳、太大优先级失效；β 不退火则分布偏移带来的偏差不纠正。
- **与既有 AI 条目的分工及边界**：§r902B DDPG / §r822A 类 replay 用**均匀**回放只搬「经验复用」机制，本条改的是**从 replay 里按什么概率取**这一层，可叠加在任何 replay 型算法上（原论文就套在 Double DQN 上）；§r1219K RND / §r1242B NoisyNet 改的是**奖励或权重分布**以驱动探索，本条不改目标函数、改样本选择分布。边界=TD 误差作优先级会让**噪声大/随机环境**的高误差经验被过度采、排序式对离群更稳但丢了误差幅度信息；sum tree 需每步更新优先级故有额外内存与 O(log N) 开销，缓冲区 ~10⁶ 量级才显价值。
- **提升层**：AI（策略优化中的样本选择层）/ 可复用 Skill（replay 采样器审计单：α/β/ε 三旋钮 + 变体选择 + 偏差纠正）。触发词：Prioritized Experience Replay、PER、TD-error priority、sum tree、rank-based、importance sampling weight、alpha beta epsilon、stochastic prioritization。

## r1250B · Dyna-Q / Dyna 架构：一次真实转移用三次，用计算换样本（AI · 2026-12-11 实拉，≥4 独立域一手交叉，3 独点；全文见 `references/r1250B_Dyna-Q架构.md`）

- **★Dyna=直接学习+模型学习+规划，一次真实转移用三次**：chenk.top 逐字「每次真实的状态转移会被使用三次」——① 真实 `(s,a,r,s')` 更新 Q；② 存表格模型 `M(s,a)→(r,s')`；③ 从访问过的 `(s,a)` 采样 n 次查模型生成虚拟转移再更新 Q。ben-air 三组件 `Environment/Model M/Q-Learning`、规划伪代码 `for _ in range(n_plan): s_p,a_p=random.choice(visited_sa); r_p,sp_p=Model[(s_p,a_p)]; Q+=α(r_p+γ·maxQ[sp_p]−Q)`。→ 判据：**Dyna 是「学模型+用模型数据训 Q」的最简原型**；n=0 退化为普通 Q-learning，四组件（模型/搜索控制/学习规则/反应策略）可独立替换，Dyna-Q=Q-learning+值迭代、Dyna-AHC=AHC+近似策略迭代。
- **★杠杆是计算换样本，不是规划越多越好**：逐字「规划步数 n 从 0 增至 50，收敛 episode 骤降一个数量级，因为每次真实交互触发 51 次 Bellman 而非 1 次」；datascience 图解「17 步解决网格」「远离目标的状态也得到更新，Q-learning 价值从目标缓慢传播映射不完整」；代价逐字「规划在计算成本和现实世界探索之间引入权衡」。→ 判据：**价值在「一次真实样本撬动多次虚拟更新」**，但计算/探索权衡不可忽略。
- **★Dyna-Q+ 用 κ√τ 对抗模型过期，τ 是距今时间不是累计次数**：datascience 逐字「τ 时间步未尝试的转换，规划时当作奖励 `r+κ√τ`（κ 实验中 0.001）」；CSDN 地瓜更新式 `Q(s,a)←Q+α[r+κ√τ(s,a)+γ·maxQ(s′,a′)−Q]`、「τ=自上次真实执行 (s,a) 以来经过的时间步数，不是累计次数」；为让 bonus 经规划传播，原论文以非空初始模型启动、允许规划访问未试动作（假设 reward=0/状态不变）。→ 判据：**bonus 是对抗非平稳/模型失真的探索，不是通用探索奖励**；基础 Dyna-Q 只对真实试过的 (s,a) 建模，100 步后出现的传送门只有 Dyna-Q+ 能找到。错误模型风险逐字「表格确定性环境几乎不可见，神经网络+长时程 rollout 误差指数累积」——这是 Dreamer/MBPO 的核心问题。与 PER（样本选择分布）/RND（奖励分布）/NoisyNet（权重噪声）分工：Dyna 改**数据来源层**。
- 来源：chenk.top Model-Based 世界模型 + ben-air RL-03 Dyna-Q + datascience.org.cn TD 图解 + CSDN 地瓜 Dyna 家族 + 魔乐社区 Q-planning，均 2026-12-11；17 步/n=50/κ=0.001/第 100 回合传送门为教程设定例证，绑原设定不写成通用事实；Sutton 1990/1991 年份分歧如实登记。

## r1268C-1 两级递归自改进：任务内「提改–试跑–合成」，跨任务沉淀有证据的教训（GitHub google-research/harness2 README · 2026-12-12 实拉 · SHA a5e9120 · 2 独点）

- **★无标准答案也能改**：Task-level recursion 走对比式 Propose–Probe–Compose——「propose edits, probe their effects on the same task, and compose a refined harness from behavioral contrasts between executions, **without ground-truth feedback**」。改进信号取自**同一任务上两次执行的差异**（哪里走了弯路、哪里多绕一步），不是分数或评测集；因此手上没有 rubric 也能迭代。
- **★教训要「有证据支撑」才进常驻层**：Harnessing-level recursion「updates a persistent *improvement harness* with **adopted harnesses and evidence-supported lessons** from each task to guide future refinement」。结论与「哪次执行、差在哪」绑定存放；无证据的猜测留在任务日志里，不进改进层。
- **提升层：工作流 / 可复用 Skill**。判据：每条教训都能指回一次具体执行对比｜改进层与任务日志分离存放｜下一任务开工前先读改进层。

## r1273B · Ape-X 分布式优先经验回放：行动与学习解耦，百级 actor + 集中式优先 replay + 单 learner（AI · 2026-12-12 实拉，4 独立域一手交叉，3 独点；全文见 `references/r1273B_ApeX分布式优先经验回放.md`）

- **★三组件解耦，规模化的是「数据生成」而非算法本体**：摘要逐字「decouples acting from learning: the actors interact with their own instances of the environment ... accumulate the resulting experience in a shared experience replay memory; the learner replays samples ... and updates the neural network」——hundreds actor 跑 CPU、集中式优先 replay 居中、单 learner 跑 GPU。与 Gorila 差异逐字「uses a shared, centralized replay memory, and instead of sampling uniformly, it prioritizes」+ 批量通信换吞吐容延迟；360 actor≈50K FPS/12.5K transitions、learner≈9.7K transitions/s、每 400 帧（~2.8s）同步参数、replay 软上限 2M。→ 判据：**加 actor 只加快数据生成，学习更新数不随 actor 变**（论文逐字 the number of learning updates does not depend on the number of actors）。
- **★优先级两阶段 + 多样性 ε（最易误判处）**：Prioritized DQN 给新数据 max priority 在大规模下造成「myopic focus on the most recent data」，故 actor 用本地 Q 值**在线**算初始 `p_t=|δ_t|`（n-step TD error），learner 采样后用新 TD error 覆写（`SetPriority`）；`P(i)=p_i^α/Σp_j^α`，α=0.6/β=0.4。不同 actor 不同探索 `ε_i=ε^{1+i/(N−1)·α}`（ε=0.4/α=7）——低 ε 探深、高 ε 防过专。两变体：**Ape-X DQN**=double Q + n-step(n=3) + dueling；**Ape-X DPG**=DDPG 式确定性策略梯度。→ 判据：**单机 PER（§r796L/§r1244B1）只改「从 replay 按什么概率取」，Ape-X 还改「谁产生数据、初始优先级从哪来」**。
- **★实证口径与收益归因（别把墙钟快读成样本效率高）**：57 Atari median 人类归一化分——Ape-X DQN 5 天/22800M 帧/376CPU+1GPU/no-op 434%/human 358%，vs Rainbow 10 天/200M/223%/153%；约 114 倍数据换一半墙钟时间+近 2 倍分，**是墙钟快不是省样本**。256 actor 时 prioritized 在 9 局中 7 局≥uniform；32 actor 每条重复 8 次模拟「新鲜度」无法复现→收益来自**数据多样性+更多经验**非 recency。扩展 8→256 actor 性能持续升、数据生成线性。连续控制 64 actor 4 任务胜训练 10 倍时长 DDPG。边界=依赖大量 CPU、只适用 off-policy、单 learner 是吞吐上限。→ 与 §r830B 分布式价值分布/§r892B Dreamer 分工=本条改**数据生成架构+优先级生产时机**。
- 来源：arXiv:1803.00933 摘要+HTML v1 全文逐字（ICLR2018）+ alphaXiv 中文 + 微信深度解读 + arXiv:2110.13506 架构图/伪代码，4 独立域均 2026-12-12。Decision Diffuser 因 arXiv 号三次误判本轮弃用（如实登记）。触发词：Ape-X、Distributed Prioritized Experience Replay、actor learner 解耦、集中式 replay、多样性 ε、wall-clock。

## r1277B · R2D2 循环回放分布式 DQN：在 Ape-X 上加装 LSTM，用存储态+burn-in 治回放的循环状态陈旧（AI · 2026-12-12 实拉，4 独立域一手交叉，3 独点；全文见 `references/r1277B_R2D2循环回放分布式DQN.md`）

- **★回放让 RNN 产生表示漂移 + 循环状态陈旧，分布式更甚**：ICLR2019 原文逐字三贡献之首「experience replay on parameter lag, leading to representational drift and recurrent state staleness ... exacerbated in the distributed training setting」。继承 Ape-X(r1273B) 的优先分布式回放 + n-step double Q(n=5) + 256 actor + 单 GPU learner（~5 更新/s、mini-batch=64 条 length-80 序列），**新增卷积栈后一层 LSTM**。序列 m=80、相邻重叠 40 步、不跨 episode 边界，优先级用 max/mean |n-step TD| 混合。→ 判据：**Ape-X 改「谁产数据/初优先级哪来」，R2D2 改「回放中循环隐状态怎么初始化才不陈旧」**，异命题。
- **★两策略：存储态 vs burn-in，组合最优**：零初态造成 `initial recurrent state mismatch`、整段回放方差高；`Stored state`=把隐状态存进 replay 用于训练初始化，但旧网络状态受表示漂移变陈旧；`Burn-in`=序列前 l=40/20 步只展开不更新（`only for unrolling ... update only on the remaining part`），机理是防零初态不准输出导致的 `destructive updates`（非展开长度本身；对照实验无 burn-in 的 l+m 更差）。原文组合 `consistently yields the smallest discrepancy ... most robust performance gains`。→ 判据：**有 RNN+回放就先问隐状态怎么初始化，组合存储态+burn-in 优于任一单用**。
- **★RNN 训练不只给记忆，也给表征；别限读成部分可观测专用**：原文逐字「also serves a role not previously studied in RL, potentially by enabling better representation learning, and thereby improves performance even on domains that are fully observable」（BREAKOUT 前馈消融）。单架构单超参跨 Atari-57+DMLab-30，禁用 life-loss 当 episode 结束、不做 reward clipping 仍 SOTA。边界=离散动作+off-policy+价值型 DQN、256 actor 依赖大规模并行、高样本复杂度。来源=OpenReview r1lyTjAqYX PDF 全文+腾讯云逐字+Di-engine aidoczh+古月居+CreateAMind，4 独立域均 2026-12-12；Full PDF 直链禁本地回退如实登记。触发词：R2D2、recurrent replay、burn-in、representational drift、recurrent state staleness、stored state、LSTM+DQN。

## r1281B · SIL 自我模仿学习：只模仿「回报超出价值估计」的过去成功，靠利用驱动探索（AI · 2026-12-13 实拉，4 独立域一手交叉，3 独点；全文见 `references/r1281B_SIL自我模仿学习.md`）

- **★只从「好于预期」的经验学，存整段回报不存单步**：ICML2018 原文 `stores experiences in a replay buffer, learns to imitate state-action pairs ... only when the return in the past episode is greater than the agent's value estimate`；缓冲区 `D={(s,a,R)}`、`R=Σγ^{k−t}r_k` 是**折扣回报和**（与标准 replay 的单步转移异）。目标 `L=-log πθ(a|s)·(R−Vθ(s))_+ + β·½‖(R−Vθ(s))_+‖²`，`(_)+=max(·,0)`：R>V 才增该动作概率、R≤V 不更新；采样优先级亦 ∝ `(R−Vθ(s))_+`。→ 判据：**先问「什么叫好经验」**——SIL 的答案是「实际回报超过当前价值估计」，不是「拿到任何奖励」。
- **★下界软 Q 理论=免重要性采样，这是它稳的关键**：目标 `derived from the lower bound of the optimal Q-function`，对应把软 Q 更新到最优软 Q 的下界，因此**不需要** ACER/Reactor Retrace 那套离策略重要性采样校正（原文 `Due to importance sampling, this approach may not benefit much from the past experience if the policy in the past is very different from the current policy`）；DQfD/Q-filter 用专家示范，SIL `treat the agent's own experiences as demonstrations`。Montezuma 钥匙-门：基线会捡钥匙却「fails to exploit these experiences often enough」，SIL 一经历就稳定复现→接着探索开门。→ 判据：**SIL 改「从自己的哪段历史学」，不改奖励、不改谁产数据**；与 r1219K RND（造内在奖励）/r1273B Ape-X（产数据架构）/r1246B PER（按 TD 误差挑）/r898B HER（重标注失败轨迹）分工。
- **★实证与边界**：49 Atari 人类标准化中位数 A2C 96.1%→A2C+SIL 138.7%、与 count-based Reactor-PixelCNN 有竞争力；MuJoCo 延迟奖励（每 20 步/回合末才给）增益特别大；A2C+SIL+EXP 最快=与显式探索**互补**。硬边界=极稀疏环境（Venture）随机探索从无正奖励则无东西可模仿、早期利用过激会过早收敛次优、近端干扰奖励反复剥削够不到远端高奖。→ 判据：**SIL 至少需要一次成功才启动**；作为 auxiliary loss 可叠加任意 actor-critic（A2C/PPO）。
- **提升层**：工作流（复盘只挑超预期的成功）/ 可复用 Skill（自我模仿回放）。触发词：SIL、self-imitation、自我模仿、(R−V)+、下界软Q、利用驱动探索、Montezuma。

## r1321B · EfficientZero（正文下沉 `references/r1321B_EfficientZero样本高效模型规划.md`，零丢失）：MuZero 之上三点(自监督时序一致 SimSiam/端到端 value prefix/模型修正 off-policy 价值)把视觉 RL 样本效率压到 1/500；100k/400k 与 200M 帧口径不可横比。

## r1325B · Rainbow DQN：消融回答「哪些能叠加」，不是六个技巧堆料（AI · 2026-12-14 实拉，arXiv 原论文 + DeepMind 编译 + ICML2021 Revisiting 多独立域一手交叉，3 独点；全文见 `references/r1325B_RainbowDQN.md`）

- **★六改进逐字，各管不同失效点**：原论文摘要逐字「it is unclear which of these extensions are complementary and can be fruitfully combined. This paper examines six extensions to the DQN algorithm and empirically studies their combination」；DeepMind 官方编译六件=Double DQN（解耦选择与评估治 Q 高估）、Prioritized Experience Replay（高频复盘重要转移提数据效率）、Dueling 网络（分离 state value 与 action advantage 泛化动作）、Multi-step 多步回报、Noisy Networks（网络层随机化探索）、Distributional RL/C51（预测价值分布而非期望）。→ 判据：**每件治不同失效点才谈得上互补**；与 §r801C SAC（最大熵目标+off-policy 连续控制）分工=Rainbow 是离散 Atari 的价值型集成，SAC 改目标函数与采样形态，二者不并存。
- **★消融才是核心贡献，别只读成「集成 SOTA」**：原论文摘要「We also provide results from a detailed ablation study that shows the contribution of each component to overall performance」——价值在实验回答哪些扩展可叠加、各贡献多少。ICML2021《Revisiting Rainbow》在有限预算小规模环境逐组件增删，结论「每一个算法组件的添加都确实改进了基础 DQN 的学习效果」，但组件交互受超参与计算预算影响；原论文混合优势约 7 百万帧后显现、4400 万帧后大幅领先随后趋平。→ 判据：**「集成最优」是特定评测设定下的结论**，不同预算/超参下增益会变；引用必须带消融口径，禁把「组合有效」读成「每件在任何设定都同等重要」。
- **★实证边界与后续**：摘要逐字组合在 Atari 2600「state-of-the-art performance ... both in terms of data efficiency and final performance」；后续 van Hasselt et al.2019 给数据高效版 Rainbow（针对 100K 交互步优化超参），CURL 用 Efficient Rainbow 作 Atari 100k backbone（在 Atari100k 上 CURL 比 Efficient Rainbow 高 2.5 倍口径）。→ 判据：**Rainbow 是「DQN 之上六改进的集成本」而非新算法族**；帧数/步数基准不同不可直接横比。与 §r1273B Ape-X/§r1277B R2D2（分布式+回放架构）分工=那些改数据生产与隐状态，Rainbow 集成价值函数层改进。
- **提升层**：工作流（DQN baseline 该叠哪些改进的取舍）/ 可复用 Skill（Rainbow 六组件消融口径核对）。触发词：Rainbow DQN、Hessel 2017、六改进集成、Double/PER/Dueling/Noisy/C51、multi-step、Revisiting Rainbow、数据高效版。来源=arXiv:1710.02298 原论文摘要+凤凰科技 DeepMind 官方编译全文+澎湃 ICML2021 Revisiting+CURL 引用交叉，≥4 独立域均 2026-12-14。

## r1347C-2 · （全文已下沉 references/knowledge-base.md 同名小节，r1455 正文预算下沉）
## r1351B · MADDPG（正文下沉 `references/r1351B_MADDPG多智能体确定性策略梯度.md`，零丢失）：CTDE 训练看全局 critic、执行只看本地 actor，非平稳性动机 + 联合动作 critic 只对自身 a_i 求梯度。

## r1355B · ORPO 比值比偏好优化（全文见 `references/r1355B_ORPO比值比偏好优化.md`；正文 r1455 下沉，KB 同名小节保留全文）
## r1357B · SimPO 无参考偏好优化（全文见 `references/r1357B_SimPO无参考偏好优化.md`；正文 r1455 下沉，KB 同名小节保留全文）
## §r1378K · OPRO 大语言模型作为优化器（AI · 2026-12-16 实拉，≥2 独立域一手，3 独点；全文见 `references/r1378K_OPRO大语言模型优化器.md`）（3 独点全文见上方 ref，内容零丢失；本行仅留路由）
## §r1412B · MAE 掩码自编码器：高掩码率+非对称编解码+只算被遮像素（AI · 2026-12-18 实拉，arXiv:2111.06377 + HF ViTMAE 官方文档 + DOCSAID/Mentra + CVPR2022 ≥4 独立域逐字，3 独点；全文见 `references/r1412B_MAE掩码自编码.md`）（3 独点全文见上方 ref，内容零丢失；本行仅留路由）

## r1455B · KTO 前景理论对齐（正文下沉 `references/r1455B_KTO前景理论对齐.md`，r1491 正文预算下沉，零丢失；摘要：HALO 家族无普适最优损失、KTO 用单条二元好坏信号+损失厌恶最大化生成效用、成对标注成本 5–10 倍、KL 项仍在、低噪声偏好 DPO 更优）


## r1455A · 自进化技能要过七道硬门：尺寸/增幅/内容保留/结构/测试/显著留出增益/人审（AI · 2026-12-19 GitHub 实拉 `NousResearch/hermes-agent-self-evolution` 6,012★；全文见 `references/r1455A_自进化技能护栏与显著门.md`）
- **★DSPy+GEPA 改 SKILL.md，不是改完就收**：读当前 skill → 建 train/val/holdout（synthetic/sessiondb/golden）→ GEPA 或 MIPROv2 优化 → 7 道约束门 → 最佳变体进 PR；无 GPU、~$2–10/次。门：Skills ≤15KB（工具描述 ≤500 字符）／增幅 ≤+20%／内容保留 ≥80% 原 commands/flags/paths/代码片段／YAML frontmatter+非空正文／全套测试（嵌套 skill 标题、删正文过半、改 Warning/Important/Caution/Incident/Never 行也 fail）／显著 holdout 增益／人工复核。
- **★“提升”必须显著**：paired permutation test p<0.05 才算 improved；至少 2 train + 1 holdout 才跑（否则 exit 4）；5 例 holdout 须全胜；分组数据每组一票；重复任务拒绝；**每个独立主张用新鲜 holdout——拿 holdout 选参会让显著性失效**；不完整 holdout 不给判决；heuristic 不能 `--apply`；关键词代理增益记 `proxy_gain` 并 exit 3（加 “decimal sum” 能涨重叠却破坏 numeric-only 契约）。
- **★两反证：judge 不是 ground truth、字符串比较奖励序列化**：Qwen 2.5 3B judge 对正确与差一答案 16/16 全打满分；4 个示例没提升文件参数准确率（两模型都 11→11），而“紧凑排序字符串比较”把 Opus 0→3、Astra 3→3；要重放真工具行为。exact/json 契约：`--eval-source golden --metric exact`，每 split 的 expected_behavior 只能 `exact:<answer>`/`json:<object>`，JSON 比键与类型不比格式/键序、数组保序、拒重复键与非整数，不执行工具（只测显式参数契约，不等价于工具默认运行语义）。
- **判据**：任何“自动改了技能/提示词”的流水线先问七道门、新鲜 holdout 的显著性、judge 校准过没有。**提升层**：工作流（自进化验收门）／可复用 Skill（七问清单）。触发词：hermes-agent-self-evolution、holdout significance、paired permutation test、p<0.05、proxy_gain、content retention、growth limit、judge calibration、exact contract。

- **★五步循环 + system-aware merge**：从 Pareto 前沿选候选（不同任务子集上各自更强）→ minibatch 执行抓完整轨迹（报错/profiling/推理日志）→ 反思 → 结合全部祖先教训变异 → 更好才入池更新前沿；两个 Pareto 候选各有所长时合并优点。
- **★ASI = 文本优化版梯度**：evaluator 返回的诊断文字（`oa.log(Output/Error)`）进反思，返回值只给 score——“分数说挂了，日志说为什么挂”；`optimize_anything` 可优化 code/agent 架构/配置/SVG 等任意文本产物。
- **★ConfidenceAdapter 惩罚瞎蒙答对**：从 enum 约束的 JSON 输出抽 token 级 logprob，把 logprob/probability/top alternatives 喂反思。预算实证（README 自述）：100–500 evaluations vs GRPO 5,000–25,000+（自称 35× faster）、Databricks 90× cheaper、3 例可用；AIME 2025 GPT-4.1 Mini 46.6→56.6（+10pp，150 metric calls + gpt-5 反思）；DSPy Full Program MATH 67→93。
- **判据**：evaluator 要能回文字诊断不只标量分；多子任务用 Pareto 保前沿再 merge；分类有多类时用置信度压蒙对。**提升层**：工具（评估器 ASI/置信度接口）／工作流（Pareto 多前沿）／可复用 Skill。触发词：Actionable Side Information、ASI、Pareto frontier、system-aware merge、ConfidenceAdapter、lucky guess、optimize_anything。

## r1455C · PDO 对决 bandit 提示优化：无标签时靠两两对决 + Thompson 采样 + Copeland 排名（AI · 2026-12-19 GitHub 实拉 `meta-llama/prompt-ops` 981★；全文见 `references/r1455C_PDO对决bandit提示优化.md`）
- **★没有标签也能选提示**：PDO（Prompt Duel Optimizer）= 维护提示池 → 两两“对决”比表现 → Thompson 采样选下一场打谁 → 从 top 表现者生成新变体进化池 → Copeland 排名定最优；论文 arXiv:2510.13907，README 自称在 BIG-bench Hard / MS MARCO SOTA（自述，未复跑）。
- **★真实配置**：`use_labels: false`、30 轮、每轮 50 场对决、每场 1 例、初始池 20、`thompson_alpha: 1.2`、`ranking_method: copeland`、top3 合并变异 / 新生成 10 / 剪 10；Web of Lies 1000 题，Llama 3.3 70B 兼任 task 与 proposer。
- **★prompt-ops 本体**：一条 `prompt-ops migrate` 把“别家 LLM 上好用的 prompt”改成 Llama 优化版；只要 50 条 query-response 例子 + YAML 配置，约 5 分钟出结果（底层 DSPy）。
- **判据**：没标注/只有“哪个更好”的偏好时别硬造 metric，走 duel+Thompson+Copeland；有标注再走 GEPA/MIPROv2。**提升层**：工具（无标签优化器选型）／工作流（对决→排名→进化池）。触发词：PDO、Prompt Duel Optimizer、dueling bandit、Thompson sampling、Copeland、label-free、prompt-ops。


## §r1485C · CMA-ES：按排名自适应的连续黑盒优化（AI · 2026-12-20 实拉，Hansen2016tutorial+INRIA PPSN2024+Omnipedia+HumpDay ≥4 独立域一手，3 独点；全文 `references/r1485C_CMA-ES.md`）（本行仅留路由，内容零丢失）

## §r1488B · 神经架构搜索 DARTS：离散架构松弛成可微双层优化（AI · 2026-12-20 实拉，GitHub 论文笔记+aiknowledge+PMC10073187+PMC10948806+CSDN DevPress+PMC11202081 ≥5 独立域一手；全文 `references/r1488B_神经架构搜索DARTS.md`）

- **★独点1 · 三支柱**：连续松弛（softmax 把架构参数 α 变各操作概率加权和）+ 超网络 supernet（所有候选架构共享权重、一次训练评估所有子网）+ 双层优化（固定 α 训 w 最小化训练损失、固定 w 优化 α 最小化验证损失）。报 DARTS 必写清 α/w 双层、softmax 松弛、cell 的 DAG 三件。
- **★独点2 · 一阶近似+离散化**：架构梯度用当前 w 代最优 w*，链式项用有限差分近似把 O(|α||w|) 降到线性；离散化每节点保留 top-k 最强操作后从头重训。GPU-days 是论文口径（单卡几天 vs NASNet 数百 GPU 天），引用带基准名。
- **★独点3 · 两毛病+改进谱系**：退化（边收敛到只靠 Identity/池化）+ 性能 gap（连续搜索与离散重训对不上）；SNAS 用 Gumbel-Softmax 随机松弛、ENAS 权重共享降成本 1000×、ProxylessNAS 路径二值化、P-DARTS 补 depth gap、PC-DARTS 通道采样。与 MAML(r784A)/OPRO(r1378K)/CMA-ES(r1485C)/Hyperband(r776A) 分工——本条搜网络结构本身。
- 来源：GitHub NLGithubWP/tech-notebook + aiknowledge.cn + PMC10073187 + PMC10948806 + CSDN DevPress + PMC11202081，均 2026-12-20。判重五重锁 AI refs 68 篇无 NAS/DARTS 同名，四态=增，豆包自留地 0 落地。触发词：NAS、DARTS、连续松弛、supernet、双层优化、架构参数、ENAS、SNAS、操作坍缩、depth gap。

## §r1489L · LoRA：冻结主干、只训低秩旁路（AI · 2026-12-20 实拉，Hu2021/Papers+DecodeAI+TheoremPath+EngineersOfAI+PraveenTN ≥5 独立域一手；全文 `references/r1489L_LoRA低秩适应.md`）（本行仅留路由，内容零丢失）

## §r1490B · Hedge / 加权多数 MWU：在线专家建议的次线性遗憾（AI · 2026-12-20 实拉，USC CSCI699 Lecture2+Columbia IEOR6614+algorithm.tamnd+Microsoft Research 2002.08837 ≥4 独立域一手；全文 `references/r1490B_Hedge与MWU在线专家建议.md`）
- **★独点1·softmax 替 max**：FTL 把全权重压当前最优专家在对抗设定失败；Hedge 用 p_t(i)∝exp(−ηL_{t−1}(i))，R_T≤lnN/η+ηT 取 η=√(lnN/T) 得 O(√(T lnN))，势函数 Φ_t 给中间界。与 §r717A bandit（部分反馈）/§r780A BO（昂贵选点）/§r776A Hyperband（预算分配）分工：本条管 full-information 专家损失可见。
- **★独点2·MWU 两族**：randomized weighted majority 犯错权重×(1−ε)、E[M]≤(1+ε)m_i+O(log₂N)/ε；Hedge 权重 w←w·exp(−ηℓ)、ΣL≤Σℓ_i+εT+lnN/ε；Microsoft 区分 Hedge(exp) vs MWU(1−ηℓ) 都达 O(√(TlnK))，exp-concave 损失 Hedge 可 O(lnK)，partial info 换 EXP3 得 O(√(TKlnK))。
- **★独点3·FTL 谱系与几何**：halving(≤⌊log₂n⌋错)/weighted majority(≤2.41(m*+log₂n))/Hedge(√(Tlnn/2))/FTL(最坏线性)/FTPL(O(√(nT)))/simplex 在线梯度下降(O(√T) 因子√n)；即 OCO 在 simplex 上线性损失特例，未知 horizon 用 doubling trick。报四件=η/·full-partial·基线·regret 界。判重五重锁 AI refs 70 篇无独立节；四态=增，豆包自留地 0 落地。触发词：Hedge、MWU、加权多数、expert problem、regret、online learning、multiplicative weights。

## §r1491B · 投机解码 Speculative Decoding：草稿-验证-拒绝采样，访存墙下无损加速（AI · 2026-12-21 实拉，≥6 独立域一手；全文 `references/r1491B_投机解码.md`）（本行仅留路由，内容零丢失）

## §r1491A · 机器生成的语义包出厂默认 `review-required`：没经人审不得当"已验证语义"（来源：HiveForensics-AI/knolo-core README（SHA 8e9bdff1，2026-12-21 r1491A 经 GitHub MCP 实拉）；逐串命中 `review-required` / `Human review is still required before those proposals are treated as validated semantics`）

- **★提议权与生效权分开**：Domain Pack 只能"提议" CEG Source，maturity 恒为 `review-required`；人审之前，这些提议**不算已验证语义**。
- **★只评"已提交"的那份**：KAR 评的是 already committed graph，不评提议——**提议 → 生效之间必须有一次显式提交动作**，跳过它等于把草稿当结论。
- **判据**：自动生成的知识／规则／标签，元数据里必须有成熟度字段（proposed → review-required → validated），下游只认 validated；没字段就按 proposed 处理。
- **提升层**：工作流（生成物成熟度闸）／可复用 Skill（元数据必填项）。触发词：review-required、提议 vs 已提交、maturity。

## r1492C-3 · 经验库按"域"分区且只读更早条目（来源：`harness2/docs/EXPERIMENTS.md` SHA `bd52e150`，2026-12-21 r1492C 实拉；全文 `references/r1492C-3_经验库分域与只读更早.md`）（本行仅留路由，内容零丢失）

## §r1534B · 测试时训练 TTT：把测试样本/上下文变成一次自监督更新（AI · 2026-12-22 实拉，ICML 2020/2025/2026 + arXiv:1909.13231 + PMLR v267 + 网易/硅星人 ≥5 独立域一手；全文 `references/r1534B_测试时训练TTT.md` 与 `references/knowledge-base.md` 同名小节，r1536 正文预算下沉，零丢失）
## §r1536B · 稀疏自编码器 SAE：用字典学习把叠加的多义激活拆成单义特征（AI · 2026-12-22 实拉，Anthropic Scaling Monosemanticity + arXiv:2605.29358 + EMNLP 2025 Findings SAE Survey + MLQ + Vivarium + GitHub 汇编 ≥5 独立域一手；全文 `references/r1536B_稀疏自编码器SAE.md` 与 `references/knowledge-base.md` 同名小节，r1537 正文预算下沉，零丢失）
## §r1537B · 模型合并 Model Merging：零训练成本的同源能力组合（AI · 2026-12-22 实拉，≥8 独立域一手；全文 `references/r1537B_模型合并ModelMerging.md` 与 `references/knowledge-base.md` 同名小节，r1554 正文预算下沉，零丢失）

## §r1554B · 知识蒸馏 Knowledge Distillation：把教师的暗知识压进可部署学生（AI · 2026-12-23 实拉，arXiv:1503.02531 + Gou 综述 arXiv:2006.05525v3 + AIWiki + CRAD 综述 + ATD Neurocomputing2025 + papernotes ≥6 独立域一手；全文 `references/r1554B_知识蒸馏.md`）
- **★独点1·暗知识与温度 softmax**：Hinton/Vinyals/Dean (2015) 教师冻结、学生在迁移集（可无标签）上拟合软目标+硬标签；`q_i=exp(z_i/T)/Σ_j exp(z_j/T)`，`T=1` 近 one-hot 使错误类概率低至 `10⁻⁶–10⁻⁹`，升温把「2 更像 3 而非 7」的类别相似度尾部拉开即暗知识；高温 + logit 零均值极限下软目标交叉熵梯度 `≈(z_si−z_ti)/(N T²)`，退化为平方匹配 logit，与 Ba&Caruana (2014) 统一。
- **★独点2·`T²` 补偿与容量依赖**：`L=(1−α)CE(y,p_s(1))+αT²D_KL(p_t(T)‖p_s(T))`，软梯度约随 `1/T²` 缩小故乘 `T²` 保持软硬权重稳定；MNIST 2×800 学生硬标签 146 错→`T=20` 蒸馏 74 错（教师 67），10 模型语音 ensemble 61.1% 蒸进单模型 60.8% / WER 10.7%。温度非越高越好（30 单元/层时 T=2.5–4 最优），ATD 用教师熵判样本难度做逐样本动态温度；知识载体含响应型/特征型（FitNets 提示+适配器）/关系型，训练含离线/在线/自蒸馏。
- **★独点3·边界与四件判据**：教师错误关联会被一并继承，师生输出空间不兼容需变换，能力差距过大需助理模型。与 §r1491B 投机解码（推理期无损加速）、§r1537B 模型合并（零训练权重算术）、§r1489L LoRA（低秩旁路）、§r1534B TTT（测试时改参数）正交。报蒸馏写四件（教师构成与迁移集、T 与 `T²` 及 α、知识载体层级、仅硬标签同架构学生与教师双基线）。判重五重锁「知识蒸馏」0 专节，四态=增，豆包自留地 0 落地。触发词：knowledge distillation、dark knowledge、soft targets、temperature softmax、T²、logit matching、FitNets、ATD、DistilBERT、teacher-student。

## §r1561B · 机器遗忘 Machine Unlearning：从已训练模型中可验证地移除数据影响（AI · 2026-12-23 实拉，arXiv:2611.06519 IDSISA + Inferensys SISA + IJERT/IOSR 综述 + 中文词条 ≥5 独立域一手；全文 `references/r1561B_机器遗忘.md`）
- **★独点1·精确/近似/认证三档与 SISA 四步**：精确要求 `P(U(A(D),D_f,D_r)) ≡ P(A(D_r))`；★物理删磁盘记录 ≠ 机器遗忘（θ* 未变）。SISA = Sharded(不相交分片 4–16 且边界不可变)+Isolated(无跨片梯度/参数同步=影响爆炸半径边界)+Sliced(片内时间切片+每片边界 checkpoint)+Aggregated(投票/平均)；删除只重训目标片受影响 slice 起，成本 O(1/k)，代价是推理延迟 ∝k 与 `O(shards×slices)` 存储。
- **★独点2·近似路线与认证边界**：NegGrad/梯度反转、影响函数（非凸深网二次近似不可靠）、蒸馏(SCRUB)、参数剪枝、DP 噪声（须训练时预装）；★弱成员推断攻击高估隐私保护，改用逐样本强攻击后多方法暴露更高泄漏。IDSISA 用影响分数把易删样本集中至少数片（2–4/10 vs 8–9）并以未受影响片蒸馏补效用；**删除保证只来自重训、蒸馏是另行量化近似**（期望 ε_cert≤0.015），跨片蒸馏引入依赖，连续删除须依赖闭包级联重训。
- **★独点3·分工与四件判据**：与 §r764A EWC（顺序学习防旧任务遗忘=保留）方向相反，与 §r1537B 模型合并正交；报「做了遗忘」写四件（exact/approximate/certified 档位与保证口径、分片/影响/蒸馏机制、强逐样本成员推断与从零重训金标准对照、连续删除闭包与延迟/存储代价）。判重五重锁「机器遗忘/Machine Unlearning」0 专节，四态=增，豆包自留地 0 落地。触发词：machine unlearning、SISA、certified deletion、影响函数、NegGrad、SCRUB、成员推断攻击、IDSISA、GDPR Art.17。

## r1563B · 镜像下降与在线凸优化：让约束几何决定自适应步子（AI · 2026-12-23 实拉，MIT 6.6720 L18 + Wisconsin CS726 L25 + JMLR 2022 Fang et al. + MetricGate + codeboy.site ≥5 独立域一手；全文 `references/r1563B_镜像下降与在线凸优化.md`）
- **★独点1·势函数决定几何，不是欧氏投影**：OCO 每轮先选 `x_t∈K` 再见凸损失 `f_t`，与事后最好固定点比次线性遗憾 `R_T=Σf_t(x_t)−min_xΣf_t(x)`。取对范数 `‖·‖` 1-强凸的距离生成函数 ψ，Bregman 散度 `D_ψ(x,y)=ψ(x)−ψ(y)−⟨∇ψ(y),x−y⟩`（不对称、参数顺序不可换），OMD 更新 `x_{t+1}=argmin_{x∈K}{η⟨g_t,x⟩+D_ψ(x,x_t)}`（等价镜像空间 `∇ψ(x̃_{t+1})=∇ψ(x_t)−ηg_t` 后 Bregman 投影）。ψ=½‖x‖²₂ 恢复投影在线梯度下降；单纯形负熵 `ψ(x)=Σx_j log x_j` → KL → 乘法/指数梯度 `x_{t+1,j}∝x_{t,j}exp(−ηg_{t,j})`，配 ℓ∞ 梯度得 `O(G√(T log d))` 遗憾，维数依赖由直径降为 `log d`。势函数须与域匹配（负熵零坐标梯度发散，从相对内部初始化）；强凸范数与梯度对偶范数须配套（ℓ1 强凸配 ℓ∞ 梯度），不能无依据换更小上界。
- **★独点2·三点恒等式给遗憾界，求解成本另计**：最优性条件配 Bregman 三点恒等式得 `η⟨g_t,x_t−u⟩ ≤ D_ψ(u,x_t)−D_ψ(u,x_{t+1})+η⟨g_t,x_t−x_{t+1}⟩−D_ψ(x_{t+1},x_t)`；强凸 `D_ψ(x_{t+1},x_t)≥(α/2)‖x_{t+1}−x_t‖²` 与 Hölder/配方控制尾项，求和望远镜消去得 `R_T(u) ≤ D_ψ(u,x_1)/η + (η/(2α))Σ‖g_t‖²_*`，`D_ψ≤B, ‖g_t‖_*≤G` 时取 `η=√(2αB/(G²T))` 得 `G√(2BT/α)`；平均迭代 `x̄_T` 常比末迭代更稳。显式 d 维只需 O(d) 状态与基本运算，但 `∇ψ(x_t)` 求值与 Bregman 子问题求解**无统一常数次保证**，近似解误差须进遗憾分析。
- **★独点3·动态学习率下 OMD 可线性遗憾，与 DA/FTRL 分界**：JMLR 2022（Fang, Harvey, Portella, Friedlander）证明固定学习率下 OMD 与对偶平均 DA 保证相近，但**动态学习率 `η_t∝1/√t` + 无界 Bregman 散度（单纯形上 KL 无界）时 OMD 可遭线性遗憾**（专家建议问题反例）；经典 `O(√T)` 界依赖「已知时域」或「全域 Bregman 散度有界」，而 `sup_z D_ψ(z,x_1)` 有界并不够；修法是 **stabilization（稳定化 OMD）**，之后与 DA 得同一抽象遗憾界。OMD 与 FTRL/DA 常导出相似更新，但 OMD 绕当前点做 Bregman 近端步、FTRL 重解累计线性化+正则目标，公式相近≠同一定义。与 §r717A 探索-利用门（bandit/UCB/Thompson 的目标分叉）、§r1490B Hedge/MWU（专家加权多数）、§r1485C CMA-ES（无梯度黑盒）分工——本条管**带约束几何的在线一阶自适应更新及其失效条件**。报 OMD 写四件（势函数与域/强凸范数配对、步长与时域是否已知、Bregman 散度有界性或是否稳定化、平均迭代与子问题求解成本）。判重五重锁「镜像下降/Mirror Descent/Bregman 投影/在线凸优化」全库 0 专节（FTRL 仅 r717A 参考链接顺带提及），四态＝增，豆包自留地 0 落地。触发词：mirror descent、OMD、Bregman divergence、distance-generating function、three-point identity、exponentiated gradient、negative entropy、multiplicative weights、regret bound、dual averaging、stabilization、FTRL、online convex optimization。

## r1575A · 模拟退火：以 Metropolis 概率接受劣解跳出局部极值，用温度调度把探索逐步收敛为贪婪（AI · 2026-12-23 实拉，3 独立域一手；全文 `references/r1575A_模拟退火.md`）
- 独点1：Kirkpatrick 等把固体退火映射到组合优化：目标差 ΔE≤0 必接受，ΔE>0 以 exp(−ΔE/T) 概率接受，温度高时近似随机游走、趋零时退化为局部搜索
- 独点2：温度调度决定成败：指数/几何降温 T_{k+1}=αT_k（0<α<1）常用，降太快冻结在劣局部、降太慢浪费预算；同温下需足够 Markov 链长度
- 独点3：与贪心/局部搜索的分工：只在目标函数有局部极值且评估廉价时值得；接受劣解意味着必须保存「迄今最优」而非「当前状态」作为输出
- 来源标注（2026-12-23）：https://www.kepuchina.cn/article/articleinfo?business_type=100&classify=0&ar_id=364301；https://www.wikiwand.com/zh-hant/articles/%E6%A8%A1%E6%8B%9F%E9%80%80%E7%81%AB%E7%AE%97%E6%B3%95；https://baike.baidu.com/view/476038.html ｜ 判重五重锁 0 专节、四态=增（加厚现有）、GH 自用仓 0 命中、豆包自留地 0 落地。

## r1588B · 正文已下沉（全文见 `references/r1588B_领域适应.md` 与 `references/knowledge-base.md` §r1588B；零丢失，保留路由不掉链）

## r1601C · 正文已下沉（全文见 `references/kb/004.md` 与 `references/knowledge-base.md` §r1601C；零丢失，保留路由不掉链）
## r1621B-1 · 正文已下沉（全文见 `references/kb/004.md` 与 `references/knowledge-base.md` §r1621B-1；零丢失，保留路由不掉链）
## r1623B-1 · 蚁群优化 ACO 与蚁群系统 ACS：信息素双反馈做离散构造优化，ACS 靠伪随机比例规则与局部更新破早熟（AI · 2026-12-26 实拉，4 独立域一手；全文 `references/r1623B_蚁群系统与ACS.md`）
- 独点1：Maniezzo/Gambardella/de Luigi 章节＋UT Knoxville 讲义：蚂蚁在部分解图上按 `p_ij^k=[τ_ij]^α[η_ij]^β/Σ[τ_il]^α[η_il]^β` 逐步构造解；正反馈＝信息素累积强化好解，负反馈＝蒸发 `τ(t+1)=(1−ρ)τ(t)+Δτ(t)` 防停滞，daemon actions 承担局部搜索等集中动作；蚂蚁数经验 `m=n`（过多强化次优、过少形不成协作）。
- 独点2：Dorigo & Gambardella ACS（IEEE TEVC 1997, 1(1):53–66）三改造：① 伪随机比例转移 `q≤q₀`（常 0.9）直接取 argmax 利用、否则按 AS 概率探索；② 全局更新只作用于迄今全局最优蚂蚁，拉大最优/最差梯度；③ 构造期局部更新 `τ_ij=ρτ_ij+(1−ρ)τ₀`（`ρ≈0.9`）使已用边吸引力下降并保下界 `τ₀`；MMAS 显式设 `[τ_min,τ_max]`，candidate list 控大规模 TSP 转移开销。
- 独点3：Auckland 讲义把变体统一为 `S_upd` 选择（AS=本轮全部、IB=迭代最优、ACS/MMAS=迄今全局最优），`F` 须满足 `f(s)<f(s′)⇒F(s)≥F(s′)`。落地报四件=解构造图与 η、`S_upd` 与 `α/β/ρ/q₀`、蒸发/下界与 daemon、与 NEAT(r1615B)/CMA-ES/MAP-Elites(r904B)/自博弈(r1601C) 分工（ACO 专治离散组合构造且靠 stigmergy 间接通信）；前提=基本单元数量足够大、不保证最优。
- 来源标注（2026-12-26）：https://www.cs.unibo.it/bison/publications/ACO.pdf ；https://web.eecs.utk.edu/~bmaclenn/Classes/420-594-F04/handouts/Lecture-13.pdf ；https://www.cs.auckland.ac.nz/courses/compsci760s2c/lectures/Pat.d/2017.d/760-ant.pdf ；https://baike.baidu.com/item/蚁群系统/20868488 ｜ 判重五重锁 0 专节、四态=增（加厚现有）、GH 自用仓 0 命中、豆包自留地 0 落地。

## r1625B-1 · 交叉熵方法 CEM：KL 最小化 + 精英样本重拟合，无导数优化的通用两阶段循环（AI · 2026-12-26 实拉，4 独立域一手；全文 `references/r1625B_交叉熵方法CEM.md`）
- 独点1：Rubinstein 1997 为稀有事件重要采样提出，用 KL/交叉熵度量采样分布与“集中在稀有事件上的分布”的距离；1999/2001 把优化翻成稀有事件估计。主循环两阶段＝按当前分布抽 N 个样本打分 → 取 (1−ρ) 分位阈值 `γ̂_t=S_(⌈(1−ρ)N⌉)` 以上的精英样本做 KL 最小化重拟合（指数族闭式＝精英 MLE）；迭代收敛到退化 Dirac 分布，统一组合/连续/带噪优化。
- 独点2：工程参数＝平滑 `v̂_t=α·ŵ_t+(1−α)·v̂_{t−1}`（0.4≤α≤0.9，防离散概率 0/1 锁死）；`N=c·k`（节点型 cn、c=5–10；边型 cn²）、ρ≈0.01（n≥100）或 ln(n)/n（n<100）；连续 d=5 轮 γ 不变即停。伯努利族用于组合（max-cut/TSP 例 ρ=0.01、α=0.7、N=10n²），高斯族用于连续；RL 策略搜索＝动作概率作伯努利，迷宫例 N=1000、ρ=0.03、α=0.7，5–10 轮到达目标，不需 Q 值反向传播。
- 独点3：在模型基 RL 中只当动作序列规划器（PETS/PlaNet；N 500–1000、精英约 10%、迭代 5–10、视界 5–30），MPC 只执行首动并以平移均值暖启动；与 MPPI 分界＝CEM 硬截断等权精英、MPPI 以 `exp(−cost/λ)` 软加权全体；三边界＝样本随视界×维度涨、方差早坍缩（设下界如 `sigma≥1e-3`）、优化器钻学习模型误差（远数据动作加惩罚）；CEM 是通用无导数优化器、非 RL 算法，与 CMA-ES/ACO/SA/BO/MAP-Elites 分工。落地报四件＝分布族、ρ/N、α/停 d、方差下界与对照组。
- 来源标注（2026-12-26）：https://web.mit.edu/6.454/www/www_fall_2003/gew/CEtutorial.pdf ；https://www.sciencedirect.com/science/chapter/handbook/pii/B9780444538598000035 ；https://robotics.growbotics.ai/zh-Hant/glossary/terms/cross-entropy-method ；https://walkinglabs.github.io/hands-on-world-models/chapters/03-data-and-first-model/04-mpc-and-cem.html ｜ 判重五重锁 0 专节、四态=增（加厚现有）、GH 自用仓 0 命中、豆包自留地 0 落地。
