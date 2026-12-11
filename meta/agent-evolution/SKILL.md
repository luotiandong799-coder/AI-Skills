---
name: agent-evolution
version: 2.17.0
description: 智能体持续进化引擎：将每次高价值任务自动沉淀为可复用 Skill、经验与规则，并统一调度已有 Skill 体系完成智能调用、持续优化、工作流记忆、安全检查与生命周期治理，杜绝重复造轮子。触发：完成复杂任务后需总结方法、发现可复用流程想生成 Skill、任务收尾想自动复盘、希望 Agent 少问多想自主进化时调用。IRL 逆强化学习（从演示反推奖励·奖励歧义消歧·MaxEnt/GAIL/CIRL·奖励可迁移边界）；DDPG（连续动作确定性策略梯度·DQN trick+DPG·replay+target软更新tau·探索噪声·SB3视作TD3特例）；MAP-Elites质量多样性（网格存档·行为描述符·QD-score·CMA-ME/ME-MAP-Elites·PBT-MAP-ELITES）；内在动机与好奇心探索（稀疏奖励蒙特祖玛ε-greedy撞首奖励10^-18·ICM前向预测误差作内在奖励+逆向模型滤不可控噪声·RND 固定随机目标vs可训练预测 r_int=||z_pred−z_target||²·不需动作/逆向模型解noisy-TV·知识型vs能力型·NGU/Agent57 长短探索57 Atari超人类；Diffusion Policy 扩散策略（条件去噪·动作序列score梯度·receding horizon·多模态锁定·time-series diffusion transformer））；NoisyNet参数空间噪声探索（权重μ+σ⊙ε·尺度随梯度自调·因式分解f(x)=sgn(x)√|x|·替ε-greedy/熵奖励·跨步一致状态相关）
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

## 十六、自适应的探索-利用门：别把「在线自适应」和「确认谁更好」混成一种实验（2026-11-08 r717A 实拉）

> 与 §十五 分工：§15.1 ADWIN 管「何时判定策略失效」，§15.3 管「改完与同时部署的等价基线比」；本节管**改之前那笔探索预算怎么花**，以及**哪种实验目标该用哪种分配**。两节合起来覆盖「触发→探索→验收」全链。

### 16.1 ★目标函数分裂：regret 最小化 ≠ 估计方差最小化
- dswok 逐字："Bandits minimize cumulative regret during learning: the loss from not picking the best arm on each round. A/B tests minimize estimation variance on a specific contrast: the uncertainty about which arm is best after a fixed sample."；"Use A/B when a clean ship/kill decision matters more than regret during the decision period."
- 同一页收口："Bandits are not a substitute for a well-designed A/B test when the goal is a confirmed causal effect estimate for a specific contrast."
- ⇒ **策略改版验收（§15.3 要干净的 ship/kill 判定）与在线流量自适应是两种不同实验，禁止混用**：要「确认的因果效应估计」必须固定分配；拿自适应分配的数据去签「新版更好」的验收证书，会被流量分配本身污染。DataExpertise 逐字："Standard A/B testing is epsilon-greedy with ε = 0.5 ... which is optimal for hypothesis testing but suboptimal for regret minimisation because it never increases allocation to the better-performing variant during the test." ⇒ 反过来也成立：为省 regret 而动态调流量，就放弃了假设检验的最优性。先声明目标，再选分配。

### 16.2 ★探索预算按不确定性分配，恒定随机试＝永不学习
- DataExpertise 逐字：ε-greedy "explores uniformly — it is equally likely to explore the arm that has been pulled 5 times and the arm that has been pulled 500 times — wasting exploration budget on well-characterised arms"；UCB1 用 `argmax_k [x̄_k + sqrt(2 log t / n_k)]` 让少拉的臂自动拿到探索奖励，Thompson 用后验采样；两者 `O(K log T)`，ε-greedy 固定速率是线性 regret。
- Vitor Sousa 逐字："Linear regret R(T) = Θ(T) would mean we're making a constant mistake forever—we never learn."；判定标准是**次线性** "R(T)=o(T)"，即平均每轮 regret 趋 0。其 10,000 轮数值：linear ~10,000 / ε-greedy ~464 / UCB ~130 / Thompson ~100；LinUCB `O(d√(T log T))` 为维度付 √d 代价。
- ⇒ 自改进不能「每次固定拿 10% 任务随机试新写法」——那是恒定 ε、线性 regret。探索额度应随候选已被验证的次数衰减（UCB 的 n_k 项 / Thompson 后验收窄），并把「候选池的累积遗憾是否次线性」当作进化引擎是否真在学习的体检指标。Lai & Robbins 下界 `Ω(log T)` 提醒：**不确定性下的学习有不可消除的成本**，不存在零代价探索。

### 16.3 三个让朴素自适应失效的现实条件（归因窗口 / 漂移 / 相关候选）
- dswok "Common pitfalls" 逐字：① "Delayed rewards break naive bandit algorithms. Attribution windows must be modeled explicitly, or credit lands on the wrong arm."；② "Non-stationary reward distributions invalidate the regret bounds. Sliding-window or discounted-reward variants handle drift."；③ "Correlated arms (shared features, similar content) mean independent bandits waste data. Contextual bandits share statistical strength across arms with similar context."
- Vitor Sousa 的**部分反馈**："We only observe rewards for actions we take ... we never know what would have happened if we'd chosen differently (the counterfactual outcome)." ⇒ 只跑一个候选就永远没有反事实对照，这与 §15.3「同时部署等价基线」是同源要求。
- ⇒ 落到 Agent 自改进：任务结果常**延迟**（收尾才有 0/1 成败），必须先显式定「哪一段反馈归属于哪一版策略」的归因窗口，否则把上一版的成果记到新版头上；环境非平稳时（接 §15.2 真实漂移）regret 界失效，改用滑窗/折扣计数而非继续按原界验收；同源候选（同一提示词的多个改写）应按 context 共享统计强度，别为每份变体从零攒样本。
- 判非：§15.1 漂移门、§15.3 基线对照与双阈值、§十三 GEPA「同样本重跑更好才接受」均不重复落地；本轮只补「探索侧」与「实验目标分叉」。

### 16.4 来源（2026-11-08 r717A 实拉，逐字核验，三独立域交叉）

- dswok.com/General-ML/Multi-armed-bandits（2026-07-31；"Regret vs estimation" 两目标分叉、"Common pitfalls" 延迟奖励/非平稳/相关臂、bandit 非 A/B 替代、ε-greedy 线性 regret；WebFetch 全文逐字）
- www.dataexpertise.in/multi-armed-bandits-online-learning-thompson-sampling-explore-exploit/（2026-10 前后；ε-greedy 均匀探索浪费、UCB1 公式 `sqrt(2 log t / n_k)`、`O(K log T)`、A/B=ε=0.5 固定分配、FTRL/Vowpal Wabbit 在线学习；WebFetch 全文逐字）
- www.vitorsousa.com/blog/contextual-bandits-math（2025-11-15；regret 界表 ε O(T^2/3) / UCB O(√(T log T)) / TS O(√T) / LinUCB O(d√(T log T))、10,000 轮 10000/464/130/100、partial feedback 反事实不可观测、`R(T)=o(T)` 次线性、Lai-Robbins Ω(log T) 下界、LinUCB α=0.1–2.0；WebFetch 全文逐字）
- 判非：`UCB` / `LinUCB` / `epsilon-greedy` / `部分反馈` / `延迟奖励` 全库词边界 0 命中；`bandit` 命中均在豆包自留地 `defaults/wb-context-compressor/references/knowledge-base.md`（测试时算力缩放 / shadow-first bandit），与 regret 理论、探索预算分配无关，不重复；`Thompson` 命中仅为同 KB 的路由实验，不同维度。豆包自留地 WB 0 落地。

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

## r951A · 并行编排五条：程序即编排 · 三种预算互不替代 · collector 是另一种契约 · 观测不等于验证 · 取消要查残留（来源：OpenClaw 官方《Swarm》`docs.openclaw.ai/tools/swarm.md` 29,652 B / `fd87e094973f`，2026-11-19 实拉）

- **（r951A-1）编排就是程序，失败语义要自己设计**：Swarm 从 Code Mode 脚本 fan-out 子代理，用 `Promise.all` / `while` / `if` 做控制流，**无图 DSL、无独立 workflow 格式**。并行取结果用 `Promise.allSettled`：**保留已完成的部分结果**、把失败车道留在结果里一起交给合成步骤，合成自己也失败时仍返回已收结果；`Promise.all` 则是**首败即拒、其余结果拿不回来**。子代理失败/被杀/超时/schema 不合法 → 抛出 `name:"SwarmAgentError"` 的错误（`runId`/`status`/`message` 指认是哪条车道），**没有全局构造器，只能读被捕获错误的字段**。→ 判据：**"失败要保留已完成的"是编排设计的一部分**；顺手 `Promise.all` 或"整批重跑"都会把已完成的工作再花一遍钱。**提升层**：工作流/模型。
- **（r951A-2）并发 / 存活 / 总量是三种预算，调一个不涨另两个**：`maxConcurrent`（默认 32）只限**同时运行**的 collector，超出的按提交顺序 FIFO 排队；`maxChildrenPerGroup`（50）限组内**存活**子代理；`maxTotalPerGroup`（200）是**失控 spawn 的后备闸**（组生命周期内总数）。原文明确：**调高 `maxConcurrent` 只增模型与 Gateway 资源占用，不会提高另外两个上限**；每个运行中的子代理要预算**一条模型流 + 一个 Code Mode worker isolate**。collector **不占父会话的子代理预算**（`maxChildrenPerAgent` 默认 5、`maxConcurrent` 默认 8），走自己的组通道。→ 判据：**排并行前先问"我卡的是同时在跑、还是在跑过的总数"**；把三者合成一个"并发数"会在长任务上要么浪费要么失控。**提升层**：工作流。
- **（r951A-3）collector 与普通子代理是两种契约，别按同一种等**：`collect:true` 的 collector **不发完成通知、不能被 steer**，结果**必须显式 drain**（Code Mode 里 `agents.run` 内部等，低层工具流要 `sessions_spawn` + `agents_wait` 都被允许）；`agents_wait` 单次接 **1–1000 个 runId**，`awaitResults:true` 与 `timeoutSeconds` **互斥**，且让**运行时**等注册完成事件而不是模型反复轮询；普通调用仍是"首完成 + 超时"语义。collector 在会话转录里可见但**没有 sidebar 行**，其活动与未读失败仍计入父会话的注意力提示。→ 判据：**"谁在等结果"要写清**——运行时等就别让模型轮询，模型轮询就别再挂运行时等待。**提升层**：工具/工作流。
- **（r951A-4）观测面板不等于完成证据**：Swarm 进度卡片显示排队/运行/完成/**失败或停止**计数，但**汇总不把失败、超时、取消分开报**；**子代理有结果不代表父轮次已产出综合**（卡片是子结果，不是父的综合确认）；计数来自保留的 collector 记录，**重载页面或清理子会话不会让数字变小**，但会随 collector 保留策略过期——**不是永久执行档案**。原生客户端把 killed 与 timed-out 都呈现为 failed。→ 判据：**结果交付要回到 run 级凭据（runId/status/最终文本）**，不要拿 UI 绿灯当验收。**提升层**：模型/工作流。
- **（r951A-5）取消是级联的，且会残留**：Stop 父 run 会**级联取消**其 collector 子代理及嵌套后代；能阻止选定排队子代理在兄弟停止时启动，**不取消无关父轮次的工作**；**Stop 超时或报告后代取消失败时，要用 `subagents action:"list"` 查剩余并重试**——**"父已停"不证明每个子代理都停了**；父**正常完成 / yield / 超时**时，已接受的子代理保持独立，要直接取消子任务。嵌套 collector **不建议**（组上限、预算、可观测性都假设扁平组），需要强制扁平时设 `agents.defaults.subagents.maxSpawnDepth: 1`。→ 判据：**取消要报"已确认停哪些、还剩哪些"**，别用父状态推断子树状态。**提升层**：工作流（任务治理）。

## r958C · 会话目标六条：一个会话只有一个持久目标 · 模型只能标完成/阻塞，停清换归操作员 · 续跑在每个 settle 点重新验证 · "停"要产出可恢复状态 · 预算从新鲜快照起算且超了不删目标 · 非活跃目标停止注入（来源：OpenClaw 官方《Goal》`docs.openclaw.ai/tools/goal.md` 26,463 B / `00163e8a537f`、《Context》`/concepts/context.md` 17,772 B / `24bcff9583fa`，2026-11-19 实拉）

- **（r958C-1）一个会话只能有一个持久目标，而且它既不是提醒也不是排期**：goal 是**附加在当前 session 上的单个持久目标**，给 agent 与操作员一个共享靶子；它**是会话状态——随 session key 移动、跨进程重启存活**，并同时出现在 `/goal`、面向模型的 goal 工具与 TUI 页脚。原文明确划界：**goal 不是提醒、不是 cron、不是 standing order**——要"脱离当前会话跑、按计划重复、扇出成子任务、或持久成政策"，分别用 subagents / cron jobs / standing orders。同一会话**同时只能有一个 goal**；完成后起新 goal 会**换成全新 identity 与全新 token 记账**（对话历史不动）。→ 判据：**"长期目标"与"长期排期"是两种东西**，混用会让"目标"退化成待办清单。**提升层**：工作流。
- **（r958C-2）模型只能"标完成/标阻塞"，暂停/恢复/清空/替换未完成目标归操作员**：模型可见三个工具——`get_goal`（读状态/目标/用量/预算）、`create_goal`（**只在明确请求时建**，可替换已完成目标，**有未完成目标则失败**）、`update_goal`（只能标 `complete` 或 `blocked`）；**模型不能 pause/resume/clear，也不能替换未完成目标**——原文理由是"so the agent cannot quietly move an unfinished target"。两条状态判定写得很死：**只有对照完整目标逐项验证、无剩余必需工作时才可标 complete**；**blocked 必须同一阻塞条件连续 ≥3 个 goal turn 重复出现**（普通难度、还差打磨都不算，**恢复后重新计数**）；**预算快耗尽不是把未完成工作标完成的理由**。且 **`update_goal` 不发聊天回复**——仍须给用户要的最终答复。→ 判据：**把"能改状态"拆成"能宣告结果"与"能停能清"两套权限**；给模型越多控制权，它越会替你把没干完的活标成完成。**提升层**：工具/可复用 Skill。
- **（r958C-3）自动续跑是"每个 settle 点重新验证"的队列，不是固定次数的重试**：内置 chat 或自动回复回合正常结束后，若**同一 goal 仍 active**，OpenClaw 会入队一条**隐藏的内部 nudge**（"Advance the active goal; keep it active until fully achieved"）；**每个成功 settle 的续跑都重做同一次检查**——原文强调**不是一次性重试、也不是固定额外轮数**。这些轮次**归正常 follow-up 队列所有**：等上一轮执行与投递 settle、用正常会话准入与权限、**不出现在人类消息里**；**排队的用户输入与已有 child/tool 续跑优先**，nudge 不与它们并行；**准入时再查 goal 与 session**，所以**陈旧 nudge 不会去追已 clear/replace/complete/block/pause/limited 的目标**。→ 判据：**自主续跑的安全性来自"每步重新校验"，不是来自入队时的一次判断**。**提升层**：工作流。
- **（r958C-4）"停"必须产出可恢复状态：暂停并写说明，绝不标完成**：**Stop** 取消当前工作与待办 follow-up，并把 active 未完成 goal **暂停、附一条说明为何停**——**不标 complete**；等工作完全 settle 后 **Resume 可在不清历史的前提下继续同一目标**。**终止性错误与超时同样自动 pause**，并把错误记成状态 note；**普通消息不会自动恢复 goal**；**能靠重试自愈的错误不暂停**。`/new` 与 `/reset` 会**清空当前会话 goal**（它们本来就是开新上下文）。→ 判据：**中止的正确落点是"暂停+原因"，不是"完成"也不是"消失"**；三种收尾（完成/暂停/清空）要能互相区分。**提升层**：工作流/工具。
- **（r958C-5）预算从"新鲜 token 快照"起算，超了不删目标——它是护栏不是账单**：只有模型侧 `create_goal` 能设 `token_budget`（`/goal start` 不接受预算参数；不需要预算时应省略该参数，强制全参的传输可传 `null`）。预算**从 goal 创建时刻的 fresh token 计数起算**；若创建时只有 **stale 或 unknown 快照，就等下一个 fresh 快照**作为基线——**所以 goal 之前花掉的 token 不记在它头上**。到顶转 `budget_limited`：**不删目标、不清 objective**，只是告诉双方"不再主动追，直到 resume 或 clear"；resume **以当前 fresh 计数开一个新预算窗口**。原文还明确：**这是会话目标的护栏，不是计费上限**——provider 配额、成本报告、上下文窗口行为仍走正常用量与模型控制。→ 判据：**配额类机制必须回答三问：从哪点起算、快照过期怎么办、超了之后目标还在不在**。**提升层**：工具/工作流。
- **（r958C-6）非活跃目标一律停止注入——"停止"是靠不再喂上下文实现的，不靠模型记得**：**每个 user/chat 回合只要 goal 是 active，就注入一行 user-role 目标上下文**（长 objective 会被截断以保持紧凑）；而 **paused / blocked / budget_limited / usage_limited / complete 全部不注入**，所以**操作员的一次 stop 会一直有效，直到目标被 resume**。另有一条与权限有关的澄清：**非活跃状态只是停止自动追逐，不是对新的用户请求的权限闸**——用户新要求的工作仍可在其真实工具权限内执行，但**不改变也不恢复 goal**；也**不许 agent 反过来开一个"要不要 resume"的阻塞提问**，因为原生会话控制可能要求当前 run 先结束。→ 判据：**状态机要接到"注入开关"上**；只改状态却不改注入，模型下一轮又会自己接着干。**提升层**：可复用 Skill/工具。

## r964C · 常设授权六条：程序四要素 · 只放自动注入文件 · 引用不复述 · 执行-验证-报告 · 三次上限后上报 · 无触发器只是建议（来源：OpenClaw 官方《Standing orders》`docs.openclaw.ai/automation/standing-orders` 9,997 B / `ce5abb5e7f4c`，2026-11-19 实拉）

- **（r964C-1）常设授权不是"更大的提示词"，是四要素齐全的程序**：每条程序必须写清 **① Scope（被授权做什么）② Triggers（何时执行：计划、事件或条件）③ Approval gates（哪些动作需要人签核）④ Escalation rules（何时停下求援）**；agent 每会话经工作区引导文件加载这些指令，并配合 automations 做时间强制。→ 判据：**缺任一个要素，它就不是授权而是愿望**；没有 triggers 的程序不会被触发，没有 escalation 的程序在异常时会硬撑。**提升层**：工作流/可复用 Skill。
- **（r964C-2）只放在"会被自动注入"的文件里，子目录里的文件不会被读**：**推荐直接写进 `AGENTS.md`（每会话自动注入）**；更大的配置可放专门文件如 `standing-orders.md` 并从 `AGENTS.md` 引用；**工作区引导自动注入的是 `AGENTS.md`、`SOUL.md`、`IDENTITY.md`、`USER.md`、`BOOTSTRAP.md`、`MEMORY.md`——不包含子目录里的任意文件**。边界：**`openclaw agent exec` 这类临时 CI/脚本入口会跳过创建工作区引导文件，但默认仍会注入既有 `AGENTS.md`（含其中的常设授权）**；要完全不注入需设 `agents.defaults.contextInjection: "never"`（可按 agent 覆盖）。→ 判据：**"我写进文件了"不等于"agent 每次都能看到"**；放进不被注入的路径，等于没写。**提升层**：工具/工作流。
- **（r964C-3）自动化任务应"引用"常设授权，不要复述一遍**：分工是**常设授权定义"被授权做什么"，automations 定义"何时发生"**；**自动化作业的提示应当引用常设授权，而不是把它复制一份**——示例里作业 message 只写 "Execute daily inbox triage per standing orders. … Escalate unknowns."。→ 判据：**授权正文只有一份**；复述会产生两个版本，改一处漏一处，权限边界就漂了。**提升层**：工作流/可复用 Skill。
- **（r964C-4）执行-验证-报告是硬循环，"我会去做"不算执行**：每个任务都走 **① Execute 真做（不是只确认指令）② Verify 确认结果正确（文件存在、消息已投递、数据已解析）③ Report 告诉 owner 做了什么、验证了什么**；原文的硬规则：**"我会去做"不是执行——先做再报；没有验证的"完成了"不可接受——要证明**；**失败先调整方法重试一次**；**仍失败就带诊断报失败，绝不静默失败**。→ 判据：**"完成"必须有可观察证据**；把确认当交付，是最常见的 agent 失效模式。**提升层**：工作流/模型。
- **（r964C-5）重试有硬上限：三次即上报，绝不无限重试**：**永不无限重试——最多 3 次尝试，然后升级上报**；配合上面的"失败先调整后重试一次"，形成"调整→再试→到顶就报"的收敛路径。→ 判据：**重试次数是策略参数，不是意志力**；没有上限的重试会把一次故障放大成持续故障。**提升层**：工作流/可复用 Skill。
- **（r964C-6）权限从窄起步，"不该做什么"与"能做什么"同等重要；无触发器只是建议**：Do：**从窄权限起步、随信任建立再扩**；**为高风险动作定义显式审批门**；**写 "What NOT to do" 段——边界与权限同等重要**；**每周看 agent 日志核对常设授权是否被遵守**；**把常设授权当活文档随需更新**。Avoid：**第一天就给大权（"你觉得怎么好就怎么做"）**；**跳过 escalation——每条程序都要有"何时停下问"**；**假设 agent 会记住口头指令——一切都写进文件**；**把不同关注点混进一条程序——不同域分开**；**忘记用 automations 强制执行——没有触发器的常设授权只是建议**。多程序时每条保持**自己的触发节奏、自己的审批门、清晰边界**，并单列"跨程序通用升级规则"。→ 判据：**否定清单是权限的一部分**。**提升层**：工作流/模型。

## r967C2 · 人格文件六条：SOUL.md 是高优先级指令层不是散文 · 只放"改变对话感受"的东西 · 坏规则产出糊状 · 声音与操作规则分家 · 语气要适配场合 · 用固定改写清单重写人格（来源：OpenClaw 官方《SOUL.md personality guide》`docs.openclaw.ai/concepts/soul` 3,841 B / `c53531d687ba`，2026-11-19 实拉）

- **（r967C-1）`SOUL.md` 被注入普通会话，所以它是"高优先级指令层"，不是随手写的备注**：**`SOUL.md` 是 agent 的声音所在，OpenClaw 把它注入普通会话，因此它带真实权重——如果你的 agent 听起来平淡、含糊、像企业腔，通常就是要改这个文件**；原文把它对齐到 OpenAI 的提示指引：**高层行为、语气、目标与示例属于高优先级指令层，不该埋在 user turn 里**；**提示应当被迭代、固定并评估，而不是写一次就忘**——**对 OpenClaw 而言 `SOUL.md` 就是那一层：更硬的指令带来更好的人格，保持简洁与版本化带来稳定的人格**。→ 判据：**放错层的指令不会执行，只会被忽略**；人格写成 user 消息等于每轮都要重新求它。**提升层**：模型/工作流。
- **（r967C-2）只放"改变对话感受"的内容：语气、观点、简洁度、幽默、边界、默认直率程度**：原文明确该写**语气、观点、简洁度、幽默、边界、默认直率程度**；**不要把 `SOUL.md` 变成人生故事、变更日志、安全策略倾倒，或一堆没有行为效果的氛围词**——**短胜过长，锐胜于含糊**。→ 判据：**每加一行都要能回答"它改变了哪句输出"**；答不出的行删掉。**提升层**：模型。
- **（r967C-3）"专业""全面""正向体验"这类规则不会让人格变好，只会产出糊状**：原文列出的**好规则**：**有观点、跳过填充话、合适时幽默、早指出坏主意、除非确需深度否则保持简洁**；**坏规则**：**"始终保持专业""提供全面周到的帮助""确保正向支持体验"——原文直说这是"得到糊状"的方式**。→ 判据：**无行为约束的形容词不是规则**；它们只会让模型往平均语气收敛。**提升层**：模型/工作流。
- **（r967C-4）声音与操作规则分家：`AGENTS.md` 管怎么做，`SOUL.md` 管怎么说、站什么立场**：**人格不是放任马虎的理由：把操作规则留在 `AGENTS.md`，把声音、立场与风格留在 `SOUL.md`**。→ 判据：**两个文件混写，会让"必须这样做"和"听起来像这样"互相稀释**。**提升层**：工作流/模型。
- **（r967C-5）语气要适配房间：共享频道、公开回复、客户界面里，锐利可以、惹人烦不行**：**若 agent 工作在共享频道、公开回复或客户界面，要确保语气仍适配该场合**；原文：**Sharp is good. Annoying is not.**。→ 判据：**同一个人格在不同受众面前要有不同的收敛点**；把私下互怼的语气搬到客户面前，是人格配置越界，不是"有个性"。**提升层**：模型/工作流。
- **（r967C-6）用一份固定的七条改写清单重写人格，而不是凭感觉调参**：原文给的可复用 prompt 骨架：**① 现在你有观点，而且是强观点，别用"这要看情况"给一切打太极；② 删掉每条听起来像企业手册的规则，能出现在员工手册里的就不属于这里；③ 加一条"永远不要以 Great question、I'd be happy to help 或 Absolutely 开头，直接回答"；④ 简洁是强制项：一句话能答完就给一句话；⑤ 幽默允许但不强求，来自真正聪明的自然机智；⑥ 可以当面指出问题——我要做蠢事就说，魅力优先于刻薄但不涂糖；⑦ 脏话在该出现时允许，不硬塞不滥用**，并在文末逐字加一句 **"Be the assistant you'd actually want to talk to at 2am. Not a corporate drone. Not a sycophant. Just... good."**。→ 判据：**人格调优要可复算**；把这七条当基线，每次改动都能对照"哪条被削弱了"。**提升层**：模型/工作流。

## r969C2 · 技能创作与发布六条：名字定身份 · 目录可分组 · 改完要新会话 · 个人技能走库服务 · 学习型技能可回滚 · 发布按 owner 角色（来源：OpenClaw 官方《Creating skills》`docs.openclaw.ai/tools/creating-skills` 9,810 B / `207f884ccb4f`，2026-11-19 实拉）

- **（r969C2-1）技能身份由 frontmatter `name` 决定，不由目录路径决定；目录可分组，调用仍按名字**：**技能是含 `SKILL.md`（YAML frontmatter + Markdown 指令）的目录；`name` 用 lowercase 字母、数字与连字符；目录名与 frontmatter `name` 对齐，但允许放子目录做归类——技能仍以 `SKILL.md` 的 frontmatter 命名，而非文件夹路径**（如 `skills/personal/hello-world` 仍叫 `hello-world`，以 `/skill hello-world` 或 `/hello-world` 调用）。→ 判据：**"挪了目录"不该改变触发名**；靠路径推导技能的加载器，会在归类时静默改名。**提升层**：可复用 Skill/工具。
- **（r969C2-2）技能改了要新会话才生效：watcher 默认监控，禁用或续用旧会话时 `/new` 或重启 gateway**：**OpenClaw 默认监控技能根下的 `SKILL.md`；若 watcher 被禁用或你是在续用既有会话，要开新会话（聊天里 `/new` 或 `openclaw gateway restart`），agent 才会收到刷新后的技能清单**；改完可用 `openclaw skills list` 核对，或用 `openclaw agent --message "…"` 起一轮验证；显式调用用 `/skill <name>`。→ 判据：**"我改了文件但它还是旧行为"先查会话世代**；watcher 只管文件，不管已加载的快照。**提升层**：工具/工作流。
- **（r969C2-3）共享 Gateway 上的个人技能走"插件 → 技能 → 我的技能"，保存的是 revision 与激活结果，不写宿主 shell**：**要让技能跟随你的登录画像、而不是归属某个 agent 工作区时，用 Plugins → Skills → My skills 创建或导入 `SKILL.md` 包，然后审阅保存的 revision 与激活结果；不需要宿主 shell 访问，也不需要改共享 Gateway 设置的权限**；**也可以让 agent 代建/改进个人技能：它的 `skill_library` 工具使用 Gateway 授权的库服务，不直接写受管 revision 目录；结果会给出已发布的 revision，并说明会话何时能用它——要显式要求"在当前会话使用新 revision"或"与团队共享"**；**单管理员默认仍是上面的工作区流程；同一操作者的额外频道身份不会把个人安装变成团队安装**。→ 判据：**个人技能是"跟着人"，工作区技能是"跟着 agent"**；把两者混用会导致换设备就丢技能。**提升层**：工作流/可复用 Skill。
- **（r969C2-4）学习型技能立即生效但保留旧版本，因此任何改动都可撤销；治理命令是 list/changes/show/archive/restore**：**agent 通过 Skill Workshop 写自己的技能；这些学到的技能立即生效并保留此前版本，所以任何改动都能被撤销**；治理面：`openclaw skills workshop list`、`changes --limit N`、`show <name>`、`archive <name> --reason "…"`、`restore <name>`。→ 判据：**"可回滚"必须与"立即生效"同时成立**；只留版本不提供 restore 路径，等于没有回滚。**提升层**：可复用 Skill/工作流。
- **（r969C2-5）发布归属按 owner 角色判：个人 owner 或你有 publisher 权限的组织；owner/admin/publisher 三种角色都能发布**：**owner 是 ClawHub 发布者 handle（如 `@alice` 或 `@your-org`）；账号有个人 owner；组织 owner 可含 `owner`、`admin`、`publisher` 三种角色的成员，三种角色都能发布；要选个人 owner 或你有 publisher 访问权的组织**；**发布前核对 `name`、`description` 与 `metadata.openclaw` 门控字段**。→ 判据：**"我是组织成员"不等于"我能发布"**；发布权限是角色，不是成员身份。**提升层**：工作流/治理。
- **（r969C2-6）目录即所有权：Workshop 所有的技能严格等于"位于该 agent 目录内的技能"；bundled / ClawHub 安装 / 插件提供的技能不归 Workshop 管**：**技能的归属按目录判定：一个技能当且仅当位于该 agent 的目录内时才由 Workshop 拥有；bundled、ClawHub 安装与插件提供的技能属于其他所有者**；**因此改动它们应走各自来源（重装、插件更新、发布新版本），而不是在工作区里就地改副本**。→ 判据：**先问"这个技能归谁所有"，再决定改哪一层**：自有→工作区就地改并开新会话；bundled/安装/插件→改来源或提 issue，本地副本改动只作临时试验、必须在报告里标注"将在来源更新时被覆盖"。**提升层**：可复用 Skill/治理。

## r970C · 自学技能六条：学什么归技能/记忆/仓库 · 四个学习触发点 · 撤销的版本语义 · 草稿模式 · 技能瘦身 · 30 天归档（来源：OpenClaw 官方《Skill Workshop》`docs.openclaw.ai/tools/skill-workshop` 26,162 B / `30ea3212a467`，2026-11-19 实拉）

- **（r970C-1）三分法：反复出现的"做法"才进自学技能；关于用户或世界的事实进记忆；某个代码库的约定进仓库文档/`AGENTS.md`**：**Skill Workshop 保存 agent 为自己写的技能（learned skills）；agent 在艰难的多步工作后保存一套流程，并在某个自学技能误导它时修补它；30 天没人用的技能被归档；每次变更立即生效、先保存上一版本、可撤销**；**自学技能是流程不是记忆：用户重复的任务该怎么做，免得每次重推；关于用户或世界的事实属于记忆；关于某个代码库的知识（约定、构建命令、架构）属于该仓库的文档或 `AGENTS.md`，在那里每个在该仓库工作的 agent 都能读到，因此 agent 不会把它保存成自学技能**；**自学技能属于一个 agent 且始终对它可见：它们绕过 `agents.defaults.skills` 与 `agents.entries.*.skills` 白名单；要隐藏只能归档**。→ 判据：**"下次还这么做"进技能，"下次要记得"进记忆，"这个项目这样"进仓库**；三者混写会让技能库变成杂物间。**提升层**：工作流/可复用 Skill。
- **（r970C-2）四个学习触发点：轮内修补 · 难任务后保存 · 累计 10 次模型迭代后后台复审 · `/learn` 显式请求；`propose` 模式只存草稿**：**轮内：当 agent 用过的某个自学技能被证明有错或不完整，它会查看该技能并修补误导的那一步；在可能重复的艰难多步工作后，保存可用流程——修补覆盖该类任务的技能，没有则新建**；**后台复审：一次对话累计 10 次模型迭代后，后台跑一次复审并保存值得留下的内容；在 `propose` 模式它保存草稿供你审阅**；**`/learn [request]`：要求 agent 立即学习，来源可以是当前对话或你指定的材料；流程变技能，事实与偏好进记忆（当记忆插件支持时）**；**从历史学习：Control UI 按钮开一个普通聊天，agent 复审更早的对话并保存发现**。→ 判据：**学习要有节流与触发条件**；每轮都写技能会抖动，从不复审则经验不留。**提升层**：工作流/可复用 Skill。
- **（r970C-3）撤销的版本语义：每次变更先存旧版；一次复审的撤销回到"该复审首次改动前"的版本并归档它新建的技能；恢复本身也可被撤销**：**当后台运行改动了技能，Control UI 聊天出现一条紧凑的 **Learned** 行；每个技能名可打开该技能**；**在对话里说"undo"，agent 用 `skill_workshop` 恢复上一版本，无论频道通知是否开启；复审没改动则什么都不出现**；**要撤销一次复审的全部改动而不问 agent：点通知上的 **Undo**、点 Control UI 的 **Learned** 行 **Undo**，或发 `/learn undo <id>`（id 是频道通知命令里的复审 id）；每种方式都恢复到该复审首次改动该技能之前保存的版本，并归档该复审新建的技能；再按一次会报告"已撤销"**；**聊天命令需要 owner 加 Gateway 客户端的 `operator.admin`**；**也可从 Control UI（技能最新变更或 History 页的 **Undo**）或 CLI `openclaw skills workshop restore deploy-staging [--version]` 撤销单个技能；恢复会先保存当前副本再替换，所以撤销本身也能被撤销；刚新建的技能没有更早版本，应改为归档**。→ 判据：**"可撤销"必须能回答"撤到哪个版本"**；没有"变更前快照 + 复审批次边界"，撤销就会撤错范围。**提升层**：工具/工作流。
- **（r970C-4）`propose` 草稿：后台复审不直接改技能，草稿含完整拟议 `SKILL.md` 与理由、不加载；`/learn drafts` 把全部草稿与在用技能放在一起判**：**把 `plugins.entries.skill-workshop.config.autonomous.mode` 设为 `"propose"` 可在应用前审阅后台学习；此时后台复审不改任何技能；发现教训的复审保存一份草稿：它将要创建或替换的技能之完整拟议 `SKILL.md`，外加理由；草稿不通知、永不作为技能加载**；**Control UI 的 **Plugins → Skill workshop → Drafts** 列出每份草稿与理由；针对在用技能的草稿以 diff 打开，新技能以指令打开；**Apply** 走正常版本化写入（保留上一版本、**Undo** 可用），**Discard** 删除草稿且不改技能**；**聊天里 `/learn drafts` 让 agent 读所有等待中的草稿与它们会改动的在用技能，一起判断，提出保留哪些改动、合并相关草稿，保存前询问；只保存你同意的、丢弃你同意或拒绝的、其余留待以后；`/learn drafts <skill>` 只审该技能的草稿；命令后的文字是关注点**。→ 判据：**自动学习要么可审、要么可撤；两者都没有就是不可控写入**。**提升层**：工作流/治理。
- **（r970C-5）技能瘦身（skill diet）：每天一次，挑一个过大的自学技能做"不改规则"的压缩**：**每天一次，一个过大的自学技能会被缩小，而不改变其规则**。→ 判据：**瘦身只动表达与冗余，不动规则**；把规则一起删掉是能力退化，不是优化。**提升层**：可复用 Skill。
- **（r970C-6）30 天未用即归档；变更只对新会话生效，运行中会话保持启动时的技能快照**：**没人使用 30 天的自学技能被归档**；**改动后的技能在新会话加载；运行中的会话保持它启动时的技能快照**。→ 判据：**技能库要有"停用"而不只是"删除"**；归档保住可恢复性，快照隔离避免运行中行为漂移。**提升层**：工具/工作流。

## r987B · 并行前先量化五类瓶颈：车道只在减少真实竞争时提升吞吐（来源：docs.openclaw.ai `concepts/parallel-specialist-lanes` 251,433B / `40462c22fb03`，2026-11-20 r987B 本轮实拉；r951A 已覆盖 Swarm 的三类预算数字，本节点只收“瓶颈清单”增量；逐串命中 `Treat parallelism as a scarce-resource design problem` / `only improves throughput when it reduces contention for the real bottlenecks` / `Ownership ambiguity`）

- **★并行是稀缺资源设计问题，不是“多上几个 agent”**：原文 **`Treat parallelism as a scarce-resource design problem, not just "more agents"`**；**一条专家车道只有在减少真实瓶颈竞争时才提升吞吐**（`only improves throughput when it reduces contention for the real bottlenecks`）。→ 判据：**加车道前先问“它削掉了哪一项竞争”**——答不出就是把并发变成排队加开销。
- **★五类瓶颈要逐项体检，别只盯模型并发数**：①**会话锁**——同一会话同时只应有一个 run 在改；②**全局模型容量**——所有可见聊天 run 共享 provider 限额；③**工具容量**——shell/浏览器/网络/仓库操作可能比模型轮更慢；④**上下文预算**——长转录让之后每一轮都更慢更散；⑤**归属歧义**——重复 agent 做同一件事纯浪费容量。OpenClaw 本身已按会话串行、并用命令队列封顶全局并发，车道只是在此之上加“谁拥有哪类工作”的策略。→ 判据：**并发瓶颈不在模型侧时，调 `maxConcurrent` 只会更堵**；先量工具耗时与上下文长度，再决定要不要拆车道。
- **提升层**：工作流（瓶颈体检顺序）/ 模型（并发与上下文成本的取舍）/ 可复用 Skill（多 agent 拆分前的五项检查）。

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

## r9023 下沉条目（原文已下沉 references/knowledge-base.md §r9023）

## 二十六、异质性处理效应与因果森林（r772A 独立实拉 2026-11-19，≥2 独立域一手交叉，3 独点；正文下沉 `references/r772A_异质性处理效应与因果森林.md`）：§19 CUPED 估准整体 ATE、§21 SUTVA 管随机化独立，均只给平均效应；本章管「同一处理对不同人效果可能相反、ATE 把异质性平均掉」——ULE+unconfoundedness 下用因果森林估 CATE τ(x)。**独点1** honest splitting（构树/估计集分离）+ 分裂准则最大化处理效应异质性（非最小化 MSE），Wager&Athey JASA2018 证 pointwise consistent + 渐近正态 + 可构造置信区间，无关协变量多时强于最近邻匹配。**独点2** 变体分工：Causal Forest（直接平均诚实树 CATE）/ GRF（梯度分裂+importance weights 进局部矩条件，推广出 unconfoundedness）/ DML（DR efficient score 回归低维 CATE）/ DR-learner（高维 CATE 带 oracle 误差上界）/ mcf（多处理、CATE 的 MSE 找分裂），选型先对「统计推断/内部一致/新数据仅凭协变量预测」三性质表。**独点3** τ(x) 是条件平均非 ITE、依赖 unconfoundedness、pointwise 尾部方差大；输出 CATE+置信区间作差异化决策输入层，接 §十五 VOI 判「该 subgroup 再收集信息值不值」、§二十深不确定准则处理区间跨 0。判重：causal forest/因果森林/CATE/DML/GRF 全库本体 0；与 §19/§21/§25 分工不并存，豆包自留地 WB 0 落地。**三独立域逐字来源 + 判非全段见下沉文件。**

## 二十七、Hyperband：固定预算下的多保真资源分配（r776A 独立实拉 2026-11-19，≥2 独立域一手交叉，3 独点；正文下沉 `references/r776A_Hyperband多保真资源分配.md`）：§16 bandit 管「在线自适应怎么分试验预算以最小 regret」，本章管「一次性超参搜索怎么把有限训练预算在候选间重分配」，同用 bandit 语言但目标与部署形态不同。**独点1** 把 HPO 写成 pure-exploration non-stochastic infinite-armed bandit，预算（迭代/样本/特征）分配给随机采样配置，靠 adaptive resource allocation + early-stopping 加速随机搜索（JMLR 2018 报 order-of-magnitude speedup）。**独点2** Successive Halving 的两难是候选数 K 与单候选预算 B/n 不能同时最大：K 大 budget 小会早停误杀慢热候选、K 小会把资源浪费在差配置；envelope 宽度与终损间距决定何时可区分，故首轮预算不是越小越好。**独点3** Hyperband 用 bracket 网格枚举多组 (K,b) 把两难交给预算自动扫（s_max=⌊log_η R⌋, B=(s_max+1)R, K=⌈Bη^s/(R(s+1))⌉, b=Rη^{-s}；s=s_max 最激进、s=0 即随机搜索），用户只给最短检查时间与最长 deadline；但 bracket 相互独立、下个 bracket 仍随机采样浪费前序信息，BOHB 用 TPE 补。判重：Hyperband/successive halving 本体 0（§19 判非句自我登记除外）；豆包自留地 WB 0 落地。**三独立域逐字来源 + 判非全段见下沉文件。**

## 二十八、贝叶斯优化：评估很贵时，用代理模型决定「下一个试哪个配置」（r780A 独立实拉 2026-11-20，≥3 独立域一手交叉，3 独点；正文下沉 `references/r780A_贝叶斯优化与采集函数.md`）：§27 Hyperband 管「固定预算怎么在随机候选间重分配训练资源」，本章管「每次评估都很贵、无法求导时，用历史观测建概率代理并主动选下一个评估点」——一个改资源分配、一个改选点方式，可叠加不合并。**独点1** BO=概率代理+采集函数两段式，适用「黑盒/昂贵/有噪/无梯度」；GP 后验给 μ（均值）与 σ（不确定性），采集函数把两者合成选点准则，目的是「不陷进第一个局部最优」；GP 精确推断 O(n³) 且观测数通常只在数十到数百，n 上千即失去便宜前提。**独点2** EI/PI/UCB 三种采集函数是同一权衡的不同旋钮：EI 无额外参数、PI 由 ξ 从利用推向探索、UCB 由 κ 增大探索；三者流行的真原因是可微、易算、能用 L-BFGS-B 直接最大化；LCB 是把「纯探索的 σ」repurpose 成 μ−κσ。报告「用了 BO」须写代理/采集函数/旋钮值/当前最优定义四件。**独点3** 解析采集函数只对顺序单点有效，并行批/异步下 intractable，须换 Monte Carlo 采集（reparameterization + Cholesky 下三角 L + 随机优化器 Adam），异步把 pending points 当 fixed 处理；三类扩展 multi-fidelity（便宜近似加速）/batch（并行机会）/高维（降维或结构核）各有存在理由。判重：BO 本体全库 0 专节（豆包自留地 DSPy MIPROv2 一句 WB 0 落地；§16 bandit 最小 regret 异命题）⇒「优＝加厚现有」。**三独立域逐字来源 + 判非全段见下沉文件。**

## 二十九、元学习 / MAML：学的是「几步就能适配新任务」的初始化，不是单任务最优权重（r784A 独立实拉 2026-11-20，≥2 独立域一手交叉，3 独点；正文下沉 `references/r784A_元学习MAML.md`）：§24 持续学习管「别忘旧任务」、§27/§28 管「搜索怎么分配/选点」，本章管「跨任务学一个对梯度敏感、少量样本即可适配的初始化」。**独点1** 双层优化=内循环 `θ'=θ−α∇L_T(D_tr)` 支持集适配 + 外循环 `min_θ ΣL_T(θ',D_te)` 穿过内循环反传，目标是把 θ 放在梯度下降特别有效的区域；须声明任务分布/内外学习率/内步数三件。**独点2** 二阶导是代价核心；FOMAML 丢二阶近乎不掉性能、Reptile 不穿优化只把初始化朝适配后参数推、Meta-SGD 连逐参学习率一起学——同一目标的不同「过不过二阶/学不学逐参」旋钮。**独点3** 与迁移学习（为单一源任务优化）不同、需任务共享结构前提；任务太杂/分布太窄 meta-overfit，简单微调基线可追平 ⇒ 启用前先验任务共享性。判重：MAML/元学习/learn-to-learn 本体全库 0（artifact-verification 命中 RATED 在线 bandit 重排，异命题）。**两独立域逐字来源 + 判非全段见下沉文件**（WebFetch 200 全文：aiwiki + wikiprompt；arxiv 1707.02937 ID 抓错弃用如实登记）。

## 三十、基于势函数的奖励塑形：加中间奖励而不改变最优策略（r788A 独立实拉 2026-11-22，≥2 独立域一手交叉，3 独点；正文下沉 `references/r788A_基于势函数的奖励塑形.md`）：§23 安全探索管「学的过程受约束」、§28/§29 管「评估很贵/跨任务怎么学」，本章管「稀疏奖励下加中间奖励，怎样保证不改原本最优策略」。**独点1** Ng/Harada/Russell 1999 定理：势函数 Φ 有界但任意，塑形项 F(s,s′)=γΦ(s′)−Φ(s) 使 V~*=V*−Φ、Q~*=Q*−Φ 故最优策略不变；沿轨迹折扣求和望远镜抵消只剩 −Φ(s0)+γTΦ(sT)、终态势能为 0 时退化成只与起点有关的常数，策略序不变；非此形式的附加项会改最优策略（抓取奖励被反复抓取—松开刷分、悬停不拉抽屉）。**独点2** 定理不给「首选 Φ」：取 Φ=V* 时贪心即时塑形奖励即最优但 V* 未知；距离势 Φ=−d(s,goal)、γ=1 ⇒ F=d(s)−d(s′)；Wiewiora 2003 证 PBRS 等价于 Q 值初始化（Q-learning/Sarsa），Dynamic PBRS（Devlin & Kudenko 2012）势函数随 MDP 时间步变仍收敛，BSRS 是 MDP 步固定但训练步变——两个「动态」含义不同须分清。**独点3** PBRS 只保策略不变不保学得更快更稳，写不出势函数（「这段对话进展如何」）时不适用；线性变换 r′=pr+q(p>0) 也保策略不变但 indefinite horizon 下 q 大正/负诱发放弃或循环；与 §16 bandit 目标函数分裂、§23 安全规格独立分工，判重全库本体 0，豆包自留地 WB 0 落地。**两独立域逐字来源 + 判非全段见下沉文件**（WebFetch 200 全文：arXiv2501.00989 + Walking Labs 中文教程；growbotics/AAAI/ICAPS 交叉快照）。

## 三十一、课程学习：同一批数据按什么顺序喂，也是自适应旋钮（r792B 独立实拉 2026-11-22，≥2 独立域一手交叉，3 独点；正文下沉 `references/r792B_课程学习.md`）：§27/§28/§29/§30 管预算/选点/跨任务初始化/奖励塑形，本章管「单任务内数据顺序」。**独点1** 一门课程 = scoring function（人工先验/教师置信度/自身 loss 三路定难度）+ pacing function（难样本进池速度）；自步学习用当前 loss 自构课程免教师，但阈值升太慢会锁死难样本成反馈环（JMLR 逐字过拟合/不稳定 + TheoremPath 反馈环）。**独点2** 全局难度（最优假设处的 loss）vs 局部难度（当前假设处的 loss）解开「课程 vs 难例挖掘」矛盾：课程按外在全局难度排、同时不在对当前假设太易的样本上浪费时间；收敛率随全局难度单调降、随固定全局下的局部难度单调升；hard mining/boosting 降梯度方差、课程找好 basin，解不同问题非互斥。**独点3** 收益比直觉少（Wu/Dyer/Neyshabur 数千次训练：标准图像基准上随机增长池追平易到难，只在预算受限/标签有噪时明显获益）；窄课程烤进 shortcut；RL 晋升规则须多迭代平均+换关后等待+低失败率与长 episode 双条件，单迭代规则被噪声带跑。与 continual/active/transfer learning 分工：那些改任务或标签，课程只重排单一固定任务数据。判重：课程学习/self-paced/scoring/pacing 全库本体 0，豆包自留地 WB 0 落地。**三独立域逐字来源 + 判非全段见下沉文件。**

## r9022 下沉条目（原文已下沉 references/knowledge-base.md §r9022）

## r9021 下沉条目（原文已下沉 references/knowledge-base.md §r9021）

## r9020 下沉条目（原文已下沉 references/knowledge-base.md §r9020）

## r9019 下沉条目（原文已下沉 references/knowledge-base.md §r9019）

## r9018 下沉条目（原文已下沉 references/knowledge-base.md §r9018）

## r9017 下沉条目（原文已下沉 references/knowledge-base.md §r9017）

## r9016 下沉条目（原文已下沉 references/knowledge-base.md §r9016）

## r9015 下沉条目（原文已下沉 references/knowledge-base.md §r9015）

## r9014 下沉条目（原文已下沉 references/knowledge-base.md §r9014）

## r9013 下沉条目（原文已下沉 references/knowledge-base.md §r9013）

## r9012 下沉条目（原文已下沉 references/knowledge-base.md §r9012）

## r9011 下沉条目（原文已下沉 references/knowledge-base.md §r9011）

## r9010 下沉条目（原文已下沉 references/knowledge-base.md §r9010）

## r9009 下沉条目（原文已下沉 references/knowledge-base.md §r9009）

## r9008 下沉条目（原文已下沉 references/knowledge-base.md §r9008）

## r9007 下沉条目（原文已下沉 references/knowledge-base.md §r9007）

## r9001–r9006 历史下沉条目（原文已下沉 references/knowledge-base.md 对应 §）：
r9006 · r9005 · r9004 · r9003 · r9002 · r9001 六条按 § 逐条可查。

## r1117C · 多 agent 进化：档案库 + 双模型分工 + 可验证适应度 + 变异多样性（AI · 2026-12-06 实拉）

> 定位：本节管「一组 agent 怎么越用越强，而不是越用越像」。与 `meta/pdi-forecasting` r1117B 分工：那条管一次预测的合成；本条管**跨轮次的策略进化**。

**C1 · 进化的是"种群 + 档案库"，不是单个最优个体**
DGM（arXiv:2505.22954）逐字：「the DGM maintains an **archive of generated coding agents**. It grows the archive by **sampling an agent from it** and using a foundation model to create a new, interesting, version of the sampled agent. This open-ended exploration forms **a growing tree of diverse, high-quality agents** and allows the **parallel exploration of many different paths** through the search space」。EvoPrompt（ICLR 2024）同样「**starts from a population of prompts** and iteratively generates new prompts」。
- 判据：技能/agent 迭代要留**多版本档案**（含失败版本），新版本从档案中采样祖先再改，而不是把当前版本改到面目全非、丢掉可回退的支线。
- 判据：并行探索多条路线（不同提示风格、不同工具组合）并存，比单线反复微调更容易跳出局部最优。
- **提升层**：工作流（版本谱系）/ 可复用 Skill（档案目录规范）。

**C2 · 适应度必须可自动验证，否则进化就是自嗨**
DGM 明确其方法与 Gödel machine 的分野：后者要求「repeatedly modifies itself in a **provably beneficial** manner」，但「proving that most changes are net beneficial is **impossible in practice**」；DGM 改为「**empirically validates each change using coding benchmarks**」，并报告 SWE-bench 20.0%→50.0%、Polyglot 14.2%→30.7%。AlphaEvolve 同理：「verifies, runs and scores the proposed programs using **automated evaluation metrics**… an **objective, quantifiable** assessment」。
- 判据：给 agent 或技能做"自我改进"前，先有**可执行的评分器**（跑测试、跑基准、跑校验脚本）；没有评分器的改进只能叫改写，不能叫进化。
- 判据：每次改动的收益要在**同一套基准**上对比，且保留改动前的分数；只报"感觉更好了"不算验证。
- 反例：让 agent 反复"优化"自己的提示词，却没有任何可运行的评价集 → 大概率越改越啰嗦。

**C3 · 快慢分工：广度靠快模型，深度靠强模型**
AlphaEvolve 的架构逐字：用 ensemble，「our **fastest and most efficient model** (Gemini Flash) **maximizes the breadth of ideas explored**, while our **most powerful model** (Gemini Pro) provides **critical depth** with insightful suggestions」。EvoPrompt 则把 LLM 当作**进化算子**（变异/交叉），在离散的自然语言空间里生成新个体。
- 判据：探索阶段要**多、杂、便宜**（高温度、多采样、短输出）；收敛阶段要**少、准、贵**（低温度、强约束、长推理）。两阶段用同一套参数=要么探索不足，要么精修不够。
- 判据：在只有单一模型的现实条件下（如本机只跑豆包），用**参数分层**近似双模型：高温多采样产生候选，低温逐条精修与打分。
- 反例：全程用最强模型跑二十个候选 → 成本爆炸且多样性反而下降。

**C4 · 变异来源要多样，否则会收敛到同一种风格**
DGM 的多样性来自"从档案中采样**不同的祖先**"；EvoPrompt 的多样性来自进化算子（遗传算法/差分进化）对种群的重组；两者都不是"在同一条思路上继续加细节"。
- 判据：每轮新个体至少要有一个**结构差异**（换角色设定、换工具、换输出格式、换检索源），只在措辞上改的同族个体不计入多样性。
- 判据：监控"个体间相似度"——当所有 agent 的产出趋于同一种结构与口吻时，说明变异源枯竭，应引入外部样本或换祖先。
- 反例：五个 agent 都由同一份提示改几个形容词而来 → 投票时高度相关（与 PDI r1117B 的 α、DI r1117A 的独立性同一机制）。

**C5 · 自我改进必须有边界：沙箱 + 人工监督 + 可回滚**
DGM 明确：「All experiments were done with **safety precautions** (e.g., **sandboxing, human oversight**)」。AlphaEvolve 也把 evaluator 与生成器分离，由外部评估码判定，而非让生成器自评。
- 判据：自动改写技能文件/配置时，必须满足三条——改动有 diff、可一键回滚、关键改动有人抽检；生成者不得同时充当唯一的验收者。
- 判据：限制可改范围（只改提示与流程，不改权限与网络出口），越界即拒。
- 反例：让 agent 自动 push 未经评估的技能改动 → 一次坏变异污染整个库，且难以定位来源。
- **提升层**：安全（治理边界）/ 工作流（评审与回滚）。

来源：Zhang et al.《Darwin Gödel Machine: Open-Ended Evolution of Self-Improving Agents》(arXiv:2505.22954)（档案库、采样祖先、开放树、benchmark 实证验证、SWE-bench/Polyglot 数字、sandboxing 与 human oversight）；Guo et al.《EvoPrompt》(arXiv:2309.08532, ICLR 2024)（prompt 种群、LLM 作进化算子、BBH 最高 +25%）；Google DeepMind《AlphaEvolve》（快模型拓广度/强模型给深度、automated evaluators、program database 与分布式控制循环）。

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
- **★表示换了：从「输出一个动作」到「条件去噪扩散过程」**：原论文逐字「representing a robot's visuomotor policy as a conditional denoising diffusion process」「learns the gradient of the action-distribution score function and iteratively optimizes ... via a series of stochastic Langevin dynamics steps」。三分=显式（直接出动作）／隐式（学能量函数取最小）／扩散（推 action-score 梯度、K 次去噪迭代）。→ 判据：这是**策略表示族**（模仿学习），不是从奖励在线优化，与 §r797C PPO/§r801C SAC/§r812B GRPO 正交。
- **★三个技术贡献 + 多模态锁定**：摘要逐字「receding horizon control, visual conditioning, and the time-series diffusion transformer」；推理从噪声出发去噪出**一段动作序列**、执行一段后按新观测重规划（MPC 式闭环）。官方项目页逐字「learns multi-modal behavior and commits to only one mode within each rollout」——LSTM-GMM/IBC 偏向单模态、BET 无法锁定，扩散既表达多峰又每次 rollout 锁定一个模式。→ 判据：多模态价值在「多可行解里稳定选一个并坚持」。
- **★实证口径与边界**：12 任务/4 基准平均成功率提升 46.9%（论文设定口径，不普适化）；真实 Push-T 抗遮挡扰动、Mug Flipping 近运动学极限平滑 6-DoF、Sauce 周期动作。边界=推理要跑 K 步去噪（实时性权衡）、每任务约 100–200 条演示（中文二手口径如实登记）、欠驱动可能出不可行轨迹、3D-DP 用 3D 表示改善泛化。→ 报四件：action representation（单步 vs 序列+horizon）、CNN vs time-series transformer、视觉条件注入方式、去噪步数 K 与 receding 执行切分；与 §r820B Decision Transformer（自回归+RTG conditioning）分工。
- 来源：arXiv:2303.04137 原论文摘要 WebFetch200 逐字（RSS2023/IJRR2024）+ 官方项目页 diffusion-policy.cs.columbia.edu WebFetch200（Highlights/4 基准/真实任务逐字）+ 百度百科/网易/腾讯新闻/澎湃多域交叉。均 2026-12-10。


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

## r1244C-3 跨宿主技能分发：按"适配后字节"判漂移，写前全目标预检（2026-12-11 实拉）

来源：`https://github.com/Crynge/skillferry`（README，2026-12-11 抓取，MIT，Python 3.11+，仅标准库）。落地层：**工具**。

### 三个非显然设计

1. **按适配后的字节算哈希**。每个宿主有自己认的 frontmatter 字段（如 Claude Code 的 `model`、`allowed-tools`，Codex/Cursor 不认），安装时会被剥离。如果拿"源文件哈希"和"目标文件"比，剥离是正确的、却会永远报漂移。skillferry 的做法是：先算出该宿主的**适配字节**，再拿它和副本比——正确的适配不再被误报，真正的改动才会红。
2. **适配只动 frontmatter，且剥离必须报告**。公共字段 + 宿主自有字段保留，其余字段剥离后逐条打印"stripped fields this host does not use: …"，绝不静默丢弃、也不凭空发明。正文一个字节都不改。
3. **写前先检查全部目标，覆盖前先备份**。多宿主安装时先验证所有目标可写，避免"三个装了两个、留一个半成品"；`install --force`、`sync --apply` 乃至 `rollback` 自身都会先存时间戳备份到 `<host skills dir>/.skillferry-backups/<skill>/<timestamp>/`，所以回滚也可逆，删配置也不会丢备份。

### 可直接用的外围约定

- `sync` 以退出码 1 结束，CI 里"仓库中的技能与已安装副本不一致"就能当失败处理。
- `list/sync/doctor/hosts/validate/describe` 全部支持 `--json`，便于被 agent 驱动。
- 核心不联网、不执行技能内容；只在用户自带 key 时才启用可选模型环节。

### 落地做法

多端维护同一份技能时，把「适配规则（每个宿主保留/剥离哪些字段）→ 适配字节哈希 → 预检 → 备份 → 同步 → 退出码进 CI」作为固定链路；任何一次性手改副本都必须在下一次 sync 前合并回源目录，否则按漂移处理。

### 判据

同一技能在两端"内容相同但字段不同"时不得报漂移｜剥离字段有清单可查｜任一次覆盖都能找到对应备份目录并回滚｜`sync` 在 CI 中能真实失败。
