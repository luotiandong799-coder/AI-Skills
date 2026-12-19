---
name: ai-input-enhancement
description: >-
  WB 统一 AI 信息入口的总架构原则与输入路由：外部信息如何归一进 AI、如何判断价值、如何路由到正确 Skill、隐私与记忆边界。当用户要梳理「统一输入/信息入口/输入增强/WeChatBridge/输入路由/价值判断/聊天增强/任务提取」或 WB 输入层架构，或要新增输入类能力时应用。本技能是编排/元层原则，不替代各引用 Skill 的执行细节，重叠>60% 一律引用不重复建。触发词：统一输入、信息入口、输入增强、WeChatBridge、输入路由、价值判断、聊天增强、任务提取、记忆管理、开源学习、Fast/Deep 执行。
version: 1.6.0
compatibility: WorkBuddy；引用 media/ engineering/ defaults/ agent/ system/ rules/ 下现有 skill（不重复建）
module: TI
modules: TI,CI
---

# AI 输入入口增强系统（WeChatBridge 融合终版）

> 本技能为**编排/元层原则**，非执行手册，能力由引用 Skill 提供。总入口见 `00_总目录_所有AI入口.md`。

## 边界（先读）
本技能定义「入口如何归一、何时路由」，**能力由引用 Skill 提供**，不是执行手册。它不是 `wb-context-compressor` 的副本，也不是 `wb-spec-driven` 的路由表——价值判断细节看 context-compressor，流程/路由细节看 spec-driven，验证看 artifact-verification。

## STOP / WAIT / PROCEED
| 状态 | 动作 |
|---|---|
| 已有 Skill 覆盖该能力 | **STOP**——直接引用，不重复写 |
| 要落地新输入能力 | **WAIT**——先查现有 skill 重叠；>60% 则引用不建 |
| 确属独特点 | **PROCEED**——落到对应 skill 或本技能独点段 |

## 目标
将 WB 打造成统一 AI 信息入口：
```
信息获取 → 内容理解 → 价值判断 → 任务提取 → 调用 Skill/Agent → 执行验证 → 经验沉淀
```
少重复操作，提 AI 使用效率。

---

# 一、总原则

## 1. 不新增重复 Skill
新输入能力先查已有：消息处理 / Windows 操控 / 文件处理 / 浏览器 / 记忆管理 / 自动化 / 执行验证 类 skill。
- 已有能完成 → 直接复用
- 已有不足 → 合并增强
- **禁止**：为单一功能建重复 skill、为数量增无价值 skill

# 二、统一 AI 输入层（AI Input Layer）
所有外部信息先经统一输入层，归一为 `{ type, source, raw, meta }`。

## 文本输入
来源：微信复制文本 / QQ 消息 / 浏览器文本 / 网页内容 / 剪贴板 / 文档文字。直入处理流。

## 图片输入
来源：微信聊天截图 / 图片资料 / 页面截图 / 图片文件。
```
图片识别 → 文字提取 → 语义理解 → 任务分析
```
实现见 `media/image-processor`、`media/wb-media-forensics`。

## 文件输入
支持 PDF / Word / Excel / 图片 / 压缩文件。
```
读取 → 分析 → 总结 → 提取行动项
```
实现见 `engineering/wb-doc-file-intel`、腾讯文档系（`tencent-docs` / `tencent-docx`）；浏览器来源见 `system/browser-automation`。

# 三、统一信息处理流程
```
输入信息 → 识别来源 → 识别类型 → 提取核心内容 → 补充上下文
→ 判断用户目标 → 选择对应 Skill/Agent → 执行 → 验证结果 → 记录有效经验
```
流程骨架 `engineering/wb-spec-driven`；执行纪律 `engineering/wb-execute-discipline`（点名目标须真实执行）；验证 `engineering/wb-artifact-verification`。

# 四、信息价值判断
收到信息先判价值，筛选机制见 `defaults/wb-context-compressor`。

## 高价值（进任务管理或记忆）
工作任务 / 重要沟通 / 长期偏好 / 决策依据 / 可复用经验 / 已验证方案。

## 中价值（当前任务用，不长期存）
临时资料 / 一次性分析 / 普通咨询。

## 低价值（不保存，避免污染记忆）
普通闲聊 / 重复信息 / 无后续价值通知。

# 五、聊天信息增强能力
针对微信、QQ 等。

## 1. 自动理解上下文
分析：沟通对象 / 当前主题 / 前后关系 / 用户目的 / 历史相关信息 → 输出当前情况、核心问题、建议方案。
通道：`system/wechat-desktop-claw-automatic-control`（只发不读）、`system/workbuddy-claw-wechat-send`；对外发消息见 `rules/04_wecom企业微信`（默认先确认，企微直发原样透传）。

## 2. 回复辅助
生成时考虑：联系人关系 / 历史交流方式 / 当前语境 / 用户表达习惯。
```
普通消息：分析 → 生成建议
重要消息：生成 → 检查 → 用户确认 → 发送
```
**禁止**：未经确认自动发高风险消息。

# 六、自动任务提取
聊天/文件/网页分析后自动提取：
```
任务：
负责人：
时间：
优先级：
下一步行动：
```
例：原消息「月底前提交方案」→ 任务：提交方案 / 时间：月底前 / 下一步：整理资料并生成初稿。
结构化落地见 `engineering/to-tickets`。

# 七、AI 输入路由系统
```
所有输入 → AI Input Router → 判断需求 → 调用对应能力
```
调用顺序：① 专用 Skill ② 已有 Workflow ③ 通用能力 ④ 新建能力。
**禁止**：多 Skill 同时抢占任务。未匹配走 `wb-spec-driven` 的显式默认路由（不静默丢弃）；跨 agent 交接见 `agent/agent-guild`。

# 八、隐私安全规则
默认：不读微信数据库 / 不扫无关聊天 / 不取未授权信息 / 只处理用户主动提供内容。
高风险操作（自动发消息 / 删文件 / 改重要数据 / 外部账号操作 / 权限变化）**必须**：执行前确认 → 执行中检查 → 执行后验证。
细则：敏感输入走 `wb-artifact-verification` 护栏四模式（block/redact/retry/require-approval）+ secret/PII 检测器；密钥/token 不提交（`rules/06`）；用户真实文件优先回收站。

# 九、记忆管理规则
只存长期有价值信息：用户长期偏好 / 常用工作方式 / 有效方案 / 已验证流程 / 重要经验。
不存：临时聊天 / 一次性信息 / 无价值内容。目标：提未来效率，避免垃圾记忆。
规范见 `rules/07_记忆管理规则`；共学双写 `memory/co-learn/<工具名>/YYYY-MM-DD/`，命名 `YYYY-MM-DD_主题.md`。

# 十、开源项目学习机制
学：微信 AI 工具 / Agent / Skill / MCP 项目。流程：
```
发现 → 分析核心能力 → 查已有体系重复 → 删无用部分 → 改造成 WB 能力 → 合并进现有系统
```
**禁止**：直接复制项目 / 引复杂无用功能 / 增重复 skill。调度见自动化 `070cce0c`；信源含腾讯 SkillHub `skillhub.cn/skills?sortBy=score` 分数面。

# 十一、执行标准
**思考策略三档（2026-10-13 AI-1 由用户「元认知」提案落地）**：先判档位再动手；档位由「目标清楚度 × 风险 × 不确定性 × 步骤数」定，不由习惯定。

| 档 | 进入条件（满足即进入） | 必做 | 禁止 |
|---|---|---|---|
| T1 直接答 | 目标清楚 + 对象明确 + 风险低 + 步骤少 + 结果易判（对齐可靠性核心 §一 快速通道） | 识别目标→执行→看结果→交付；先报步数 | 复杂状态管理 / 假设账本 / 预演 / 完整 Self-Audit |
| T2 拆解验证 | 多步 / 跨会话 / 不确定 / 失败≥2 次 / 需自主跑到交付 | `wb-spec-driven` 立规约→计划-实现-检查→独立验证；失败≥2 次必根因 | 边跑边改目标 / 把失败当空结果 |
| T3 多视角复核 | 高风险 / 高价值 / 不可逆 / L2 权限级 / 结果无法自验 | T2 全套 + 引入他者（第二模型 / 子 agent / 用户抽查）+ 外部信号验证 | 用自反思代替外部验证；为形式完整启动大流程 |

**走偏换法触发器**（出现即回 T1 重判档位或换方法）：连续同类失败 / 当前动作不再服务 Goal / 证据与假设冲突 / 预算耗尽仍未降低关键不确定性。换路阶梯见 `wb-execute-discipline` §二。
**档位是动态的**：升级清单复用 `00_WBAgent可靠性核心.md` §一（目标变化 / 状态异常 / 结果不确定 / 失败 / 影响扩大 / 批量 / 不可逆 / 复杂决策 / 无法可靠验证），不另造框架。
执行要求：判断需求 → 制定方案 → 调用能力 → 执行 → 验证 → 总结。
默认三件套常开：`wb-ponytail` / `wb-max-token-saver` / `wb-context-compressor`。

# 十二、最终目标
让 WB 从「回答问题的 AI」升级为「理解信息、整理任务、辅助决策、推动执行的个人 AI 系统」。
核心：少而精 · 优先复用 · 快速执行 · 结果可验证 · 持续优化。

# 十三、输入对齐按关系结构，不按表面特征（2026-11-14 r741A 实拉）

> 落在 §三「统一信息处理流程」与 §七「AI 输入路由系统」之间：本节的判据决定「提取核心内容」之后按什么把输入对齐到已有能力。与 `engineering/wb-instruction-prior`（输入本身缺不缺、矛盾不矛盾）、`meta/ti-critical-reasoning`（论证有效性/健全性）分工，不重做那两层的检查。

### 13.1 路由匹配的单位是关系骨架，不是词面与来源
- **原文**（Gentner 1983 结构映射理论，经 Cognition 2018 原文转述）：「analogical comparison is geared towards finding **a structurally consistent set of one-to-one correspondences that maximizes the common relational structure**」；「people implicitly prefer structurally consistent alignments in which lower-order matches are connected by higher-order relational matches (**the systematicity principle**)」。表面属性不进入对齐：军队的规模、堡垒的石墙在肿瘤问题里没有对应物，也不要求有。
- **判据**：`{ type, source, raw, meta }` 归一后，路由应比对「目标—约束—动作—依赖」的关系骨架。两条输入词面相近、来源相同但关系骨架不同 → 分开路由；表面完全不同但骨架相同 → 共用一条处理链。判定表写「哪些关系必须一一对应」，不写「看起来像哪类历史任务」。
- **反例自查**：拿一条「同名但换了因果结构」的输入去撞现有路由，若被送进同一 Skill，说明路由实际是按表面特征走的。

### 13.2 单一范例不产生迁移，比较才产出可迁移结构
- **原文**（Gick & Holyoak 1980/1983 辐射问题）：冷解约 **10%**；先读堡垒故事约 **30%**；给「用得上那个故事」的提示约 **75%**。两个案例并排比较后自发迁移 **45%**，只读一个案例 **21%**，两案例加图示达 **92%**；「This is why a single worked example transfers poorly while two contrasting examples transfer well: **the comparison is what strips away surface detail and leaves the portable structure**」。
- **判据**：技能/路由表里的示例至少成对给出——表面相异、骨架相同，并显式写出共同关系（schema induction）。只放一个 worked example 的路由规则，遇到长相不同的新输入就会失效；「用户看过一次示例」不等于「已具备该类输入的处理能力」。
- **输入增强的落点**：本节定义的增强不是润色措辞，而是把输入重述成带关系骨架的结构化问题，使它能对齐到已有能力；措辞改写不产生这项能力。

### 13.3 检索门槛与映射门槛要分开记账
- **原文**：「**Spontaneous transfer depends on surface similarity to notice the relevant source, but a correct solution depends on structural similarity to map it.** A hint supplies the noticing step」；Holyoak & Koh 独立操纵表面/结构相似度后，表面相似只影响「想不想得到」，结构相似决定「用不用得上」。结构对齐同时只凸显「在两个系统里扮演对应角色的差异」（**alignable differences**），其余差异是噪声。
- **判据**：① 输入层补一个显式 hint 字段（指出骨架相似的历史案例/技能），不能指望模型自发跨领域召回；② 「没检索到相似先例」不等于「没有适用先例」，检索失败与映射失败分两栏记，不合并成「未匹配」；③ 经验沉淀只写可对齐差异，表面差异不入库（接 §四价值判断、§九记忆管理）。
- **与 §七 分工**：§七 管调用顺序（专用 Skill → Workflow → 通用 → 新建），本节管「凭什么判定某条输入属于某个专用 Skill」；`STOP / WAIT / PROCEED` 里的「已有 Skill 覆盖该能力」判定改用 13.1 的关系骨架口径。

### 13.4 来源（2026-11-14 r741A 逐字核验）
- `sciencedirect.com/science/article/pii/S0010027718303275`（Edwards / Williams / Gentner / Lombrozo，《Explanation recruits comparison in a category-learning task》，*Cognition* 2018）— WebFetch 200 全文逐字：one-to-one correspondences / systematicity principle / abstract relational schema / alignable differences / far transfer。**一手学术期刊**。
- `cognitivepsychology.com/Transfer_of_Learning` — WebFetch 200 全文逐字：Gick & Holyoak 1980/1983、schema induction、surface vs structural similarity、low-road / high-road transfer、10/30/75 数据。**第二独立域**。
- `cognitivepsychology.com/Analogical_Reasoning`、`becisions.com/dictionary/terms/analogical-reasoning` — WebSearch 快照逐串核验：45% / 21% / 92%、Holyoak & Koh 表面与结构相似度分离、alignable differences 定义、属性不进入映射。
- `uknowledge.uky.edu/cgi/viewcontent.cgi?article=1066&context=math_etds`（肯塔基大学学位论文）— 请求返回 Cloudflare「Just a moment...」验证页，**正文 0 命中，如实登记为搜索快照逐串核验，未冒充一手全文**；其 systematicity / working memory 检索瓶颈表述仅作交叉印证。
- **判非**：窄串词边界全库 SKILL.md — `structure-mapping` / `one-to-one correspondence` / `alignable differences` / `schema induction` / `analogical` / `inert knowledge` / `systematicity` **全 0 命中**；`Gick` 1 命中在搜索结果引用链（非技能正文）。全库 co-learn 台账 `analogy` 0 / `structure-mapping` 0 / `schema induction` 0。社区词典与教材站不作唯一结论来源。

**提升层**：TI 输入对齐 / KI 经验沉淀 / OI 路由。触发词：关系骨架、结构映射、表面相似、可对齐差异、schema induction、单范例不迁移、检索门槛、路由判据。

## r1112A · 槽位收集用"一次结构化表单回填"，不要用多轮追问（来源：docs.dify.ai/en/guides/workflow/node/template 与 /node/answer 全文，2026-12-05 实拉）

- **★对话流里可渲染 HTML 表单并把结果按 JSON 回传**：`<form data-format="json">`，input 覆盖 text / password / date / time / datetime / select（`data-options='["hello","world"]'`）/ checkbox（`data-tip`），button 带 `data-size` 与 `data-variant`。→ 判据：需要 3 个以上参数时，一次表单比 3 轮追问少 2 次往返，且类型与可选项在提交前就被约束，模型不用再从自由文本里猜。
- **★Answer 节点在 Chatflow 里是非终态，可插在任意位置多次输出**：模板节点用 Jinja2 把多源变量拼成结构化文本（`{{ loop.index }}`、`default('N/A')`、`replace('\n','\n\n')` 等过滤器）。→ 判据：需要中途回显/确认时，别把流程拆成两个应用；在流程中段插 Answer 输出，后续节点继续跑。
- **★表单只收"结构化且可校验"的槽位，敏感项不进表单**：password 类型只适合一次性口令，不该承载长期凭据；需要登录态时应走既有会话而不是让用户把密钥贴进对话。→ 判据：表单降低了收集成本，也放大了"用户被诱导输入密钥"的面；凭据类槽位一律走带外授权。
- **提升层**：工作流（人机信息交换）/ 工具（结构化输入）。触发词：data-format=json、HTML 表单回填、select data-options、Answer 非终态、Jinja2 模板节点、槽位收集、多轮追问。

## §r1378A · 自洽性多数投票 Self-Consistency（TI · 2026-12-16 实拉，≥2 独立域一手，3 独点；全文见 `references/r1378A_自洽性多数投票.md`）

- **独点1 · ** ★同一问题在 T>0 采样多条推理路径取多数答案，而非贪心解码单条：原论文 Wang et al. ICLR 2023（arXiv 2203.11171）GSM8K 56.5%→74.4%（40 路径）、SVAMP 79.0→86.6、AQuA 35.8→48.3；temperature 必须>0（T≈0 输出雷同失去意义），论文取 T=0.5–0.7。
- **独点2 · ** 机理=对潜在推理路径做边缘化：正确路径多样却答案趋同、错误路径分散，故多数投票比单条更可信；按长度归一化 logprob 加权反而更差（模型在正确/错误解上校准差），unweighted majority vote 已足够甚至更好。
- **独点3 · ** 成本与边界：5–10 路径即饱和，代价 5–20× token；仅用于数学/逻辑/多步且单次不稳定的任务，单次已>90% 准确则不必；★单模型自集成只抓采样不稳定，多模型共识才抓模型特有偏差，二者互补。

> 来源：arXiv:2203.11171（Wang et al. ICLR 2023，2026-12-16 检索） · promptquorum.com/prompt-engineering/self-consistency-prompting（2026-12-16） · huggingface.co/datasets/rl-llm-wiki sources/arxiv-2203.11171.md（2026-12-16）。判重：标题/定位/refs/module-memory/co-learn 五重锁真空，四态=增（加厚现有）。

## §r1381A · 认知失调 Cognitive Dissonance（TI · 2026-12-16 实拉，≥2 独立域一手，3 独点；全文见 `references/r1381A_认知失调.md`）

- **独点1 · ** ★失调量 = 重要性 × 冲突强度 × 无法合理化度；当行为与自我形象冲突时最强（Festinger 1957）。三减失调路径：改变行为 / 改变冲突认知 / 增加新认知。已完成且不可逆的行为 → 逼迫改信念而非改行为。
- **独点2 · ** 四类失调：决策后（二选一后）/ 强制服从（外力致反信念行为）/ 接触新信息 / 社会支持体系；失调耐受性有个体差异（外倾者写反态度报告后态度改变更少）。
- **独点3 · ** ★对 agent 的判据：行为与自陈规则冲突时别默认「加解释」消解，要显式标注冲突；经典实验 Festinger-Carlsmith 1美元说谎比20美元更改变态度（外部理由充足反而无需改认知）；与自洽性采样（§r1378A）分工——那条管推理路径稳定性，本条管信念-行为冲突的动机性歪曲。

> 来源：changingminds.org/explanations/theories/cognitive_dissonance（Festinger 1957/1959 一手综述） · baike.baidu.com 认知失调理论（科普中国审核） · kepuchina.cn 态度的转变/认知失调理论。判重：全库 0 命中，四态=增（加厚现有）。

## r1439B-3 · 执行中改需求，"听懂了"和"照做了"是两个数：中间平均只落地 18–34%（来源：arXiv 2612.26760《DuplexGUI: Benchmarking Full-Duplex Interaction for GUI Agents》(2,831 个固定交互实例，web/移动/桌面)，2026-12-17 提交，2026-12-19 r1439B 实拉；逐串判重 `理解≠执行` 0 · `missed intervention` 0 · `冗余提问` 0）
- **★落差在落地，不在理解**：协作式前端"正确理解"的用户更新里，只有 **18.18%–34.48%** 真的被执行；把"我明白了"当"已改"是系统性高估。
- **★两类错要分开量**：① 该干预没干预（用户已说清却没改动作）② 多余提问（用户已给够信息还在问）。只看任务成败会把两种错混成一个数，改成配对上下文（同一情境给了/没给反馈）才分得开。
- **判据**：收到执行中变更，回执必须写成"已把哪一步改成什么"，而不是"收到/明白"；变更后要检查三件事——需求是否仍被守住、进度是否续上、被切走的旧任务有没有留下半成品。
- **提升层**：工作流（执行中变更的落地核验）/ 可复用 Skill（配对判据）。触发词：理解≠执行、该干预未干预、冗余提问、执行中改需求、回执写到步骤。

## r1441C-2 · "会问"是可以教出来的，而且会问的人自主干活也更强（来源：arXiv 2612.26814《Ask2Solve: Teaching Coding Agents to Ask in Multi-Turn Conversations》，2026-12-17 提交，9,006 条验证过的多轮对话、92B MoE，2026-12-19 r1441C 实拉；逐串判重 `Ask2Solve` 0 · `何时提问` 0）
- **★训练数据可以零成本造**：把既有任务的**需求描述搬到"模拟用户"手里**，原任务的验证测试保持不变 → 单轮任务变成"必须问才做得对"的多轮对话；三个 SWE 数据集造出 9,006 条已验证对话。
- **★会问带来双向收益**：与人协作时更常澄清、更守"计划先批准"，SWE-Interact 解决率 **20.0%→26.7%**、SWE-Together **12.5%→14.4%**；**无交互任务也涨**（SWE-Bench Pro **42.8%→51.6%**、DeepSWE 必过测试 **43.2%→60.5%**），且更常在收尾前自验改动。
- **★为什么自主任务也涨**：学会"信息不足先确认"等于学会"先查证再动手"，减少在错误前提上写代码。
- **判据**：给 agent 的指令里显式写"信息不足时先问哪三类问题（接口/边界/验收）"；自评时把"是否在正确时机提问"单列一栏，别只算最终通过率。**提升层**：工作流（澄清时机）／可复用 Skill（提问清单）。

## r1447A-3 · 让模型给"分布"而不是"一个典型回答"：省掉概率直接给单点，参数恢复与选题都会系统性走偏（来源：arXiv 2612.29211《Distribution-Based Synthetic Responses Support Psychometric Item Pretesting》，2026-12-17 提交，Study1 多提示条件对比 + Study2 跨 6 个量表复现，2026-12-19 r1447A 实拉；逐串判重 `2612.29211` 0 · `合成应答` 0 · `模拟受访` 0；库内 `IRT` 见 vi-fact-verification §r1271A，本条只取提示写法与验收口径）
- **★提示写成"给各选项的概率分布，再从分布抽样"**，比"给一个典型回答"稳定得多；省略概率、只给单点的条件在参数恢复与选题上表现最差。
- **★模拟数据的验收看下游决策，不看拟合度**：与真人校准更接近，并不保证选出的题目更好——本方法反而排除了干扰项、少选了偏弱题，短量表效度与真人校准相当甚至更好。
- **★适用范围不限于量表**：任何"用合成对象替真人预演"的场景（问卷、访谈脚本、评审打分、A/B 预期），先要分布再抽样，样本量按分布方差给，不按人头给。
- **判据**：提示里必须出现"每档概率"与"抽样人数"；汇报写"分布来自哪几档、抽样 N、下游选出了什么"，不写"模型认为平均 3.8 分"。
- **提升层**：工具（提示写法）/ 工作流（合成数据验收）。触发词：响应分布、概率抽样、量表预测试、合成受访者、参数恢复。

## r1448C-3 · 专名别指望模型"知道"：先用音近检索给 3 个候选再让它选，新名增益集中在发布窗口（来源：arXiv 2612.29323《How Often Should ASR Systems Refresh Their Vocabulary? Evidence from Emerging Names and Repeated Rare Words》，2026-12-17 提交，8 个冻结 ASR 模型 × 5 架构 × 4 代（2023–2026），2026-12-19 r1448C 实拉；逐串判重 `2612.29323` 0 · `音近` 0 · `专名候选` 0）
- **★冻结模型对新专名的天花板很低**：无辅助时自回归模型召回只有 **45–51%**；把系列号、缩写、同音词、成熟品牌剥掉后掉到 **9.7–37.8%**，文本规范化一点也补不上。
- **★外部候选比"更强的模型"有效得多**：拼音-Metaphone Top-3 检索把族内召回从 **45.9% 提到 85.9%**（+45.3pp，0/28 误报），1 万干扰项下仍有 **71.6%**；生造词集到 **91.7%**（+53.8pp，0/20 误报）。
- **★候选表要按日/按批更新**：三个无标题提示槽 + 每日目录刷新，30 天周期内召回从 **79.2% 提到 90.0%**，增益**集中在发布窗口**——新名刚出现那几天最需要外部表。
- **迁移**：人名、机构名、型号、新品名写进提示或生成前，先做音近/拼音检索给 3 个候选，让模型在候选里选；跨语种人名按音节对应而不是字面。
- **判据**：涉及专名的输入或输出，必须留"候选三选一"记录；没有候选表就在结论上标"专名未校验"。
- **提升层**：工具（候选检索）/ 工作流（专名先检索后生成）。触发词：专名、新词、音近检索、Top-3 候选、发布窗口、词汇刷新。
