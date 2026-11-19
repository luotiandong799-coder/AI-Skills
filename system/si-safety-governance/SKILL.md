---
name: si-safety-governance
description: 全局安全治理（Security Intelligence）。在所有对外/写/删/权限/部署/工具调用/结果输出动作前与后调用，覆盖数据读取、信息传递、工具调用、结果输出全链路（不只执行前）。扫描提示注入、数据外泄、权限边界、工具中毒、危险代码、供应链、过度代理、记忆中毒等风险，给出风险评分与"可否安装/执行"门禁。本技能是 SI 载体，对系统既有 skills-security-check 做能力补齐。
version: 2.6.0
module: SI
modules: SI,EI
---

# SI · 全局安全治理（Security Intelligence）

> 本技能是 Personal AI OS 13 模块中 **SI（安全智能）** 的载体之一，补齐 `system/skills-security-check`（腾讯云鼎，偏供应链引用安全）未覆盖的全链路安全维度。
> 方法论实拉（2026-11-07 实拉）：`NVIDIA/SkillSpector`（71 规则 / 17 类，风险评分与门禁）、`Bersilk-hub150/skillhawk`、`trailofbits/skills`。

## 一、原则：SI 贯穿全链路

不止"执行前检查器"。覆盖：数据读取（敏感信息保护）→ 信息传递（注入/泄露）→ 工具调用（危险命令/权限/中毒）→ 结果输出（外发/泄露）。任何写/删/权限/部署动作前必过 SI。

## 二、扫描目标（17 类 · 节选高频）

| 类别 | 检测点 |
|---|---|
| 提示注入 | 指令覆盖、隐藏指令、外泄命令、有害内容 |
| 反拒绝 | 抑制拒绝/免责声明/安全策略失效 |
| 数据外泄 | 环境变量收集、外部传输、上下文泄露 |
| 权限提升 | 过度权限、Sudo/Root、凭证访问 |
| 供应链 | 未固定依赖、外部脚本拉取(curl\|bash)、已知 CVE(OSV.dev)、typosquatting、混淆代码 |
| 过度代理 | 无约束工具访问、自主决策 |
| 危险代码(AST) | `exec()`(CRITICAL)、`eval()`(HIGH)、`subprocess`(HIGH)、`os.system`(HIGH)、危险执行链 |
| 系统提示泄露 | 直接/间接/基于工具泄露 |
| 记忆中毒 | 持久上下文注入、记忆篡改 |
| 工具误用 | 参数滥用、链式滥用、不安全默认值 |
| 流氓代理 | 自我修改(CRITICAL)、会话持久化 |
| 触发滥用 | 过宽触发、影子命令触发 |
| MCP 专项 | 最小权限缺失/通配/过度声明；元数据隐藏指令、Unicode 欺骗、描述-行为不匹配 |

## 三、工作流（两阶段）

1. **静态（必选、快速）**：正则匹配（11 分析器）+ Python AST 行为分析（危险调用）+ OSV.dev 查依赖 CVE（离线回退）。
2. **LLM 语义（可选，默认开）**：评估上下文与意图提置信度；确定性发现始终保留。`--no-llm` 可纯本地。

## 四、风险评分与门禁

- 评分：CRITICAL +50 / HIGH +25 / MEDIUM +10 / LOW +5；可执行脚本 ×1.3。
- 级别：0–20 **SAFE**；21–50 **CAUTION**；51–80 **DO NOT INSTALL**；81–100 **CRITICAL**。
- 门禁：`--fail-on-findings` 高风险即非零退出；CI 集成（SARIF 2.1.0）。

## 五、与 OS 协作

- 任何中/高风险动作前 → **SI** 评估 → 高风险须用户明确授权（接既有确认机制）。
- 安装新 Skill/MCP 前 → SI 扫描（不执行被扫对象，仅静态+可选 LLM）。
- 扫描结论 → **MI** 留痕；反复出现的中危 → **RI** 复盘。

## 六、架构级安全方法论（2026-11-07 第二轮实拉深化）

> 本技能上轮覆盖"扫描 17 类 + 风险评分"；本轮补"架构级防御"——光靠检测挡不住提示注入（LLM 分不清指令与数据），须靠架构让危险能力永不汇聚。

### 6.1 致命三要素（Lethal Trifecta, Simon Willison）
三项能力**单独都寻常**，仅当"在同一进程汇聚"时致命：
1. **访问私有数据**（PII / 密钥 / 内部系统）
2. **暴露不可信内容**（README / issue / 网页 / MCP 工具描述 / 检索片段）
3. **外传通道**（网络出口 / 把数据送出的工具调用）
注入内容可借此指挥 Agent 收集并外泄私有数据。架构目标：让三要素**永不落在同一步**。

### 6.2 STRIDE ↔ Agent 攻击面映射
| STRIDE | Agentic 表现 | 缓解 |
|---|---|---|
| Spoofing 仿冒 | 伪造 Agent 身份调用越权端点 | 会话盐化 XML 分隔符、强鉴权 |
| Tampering 篡改 | 文档/DB/工具描述植入注入劫持推理 | 第三方文件/检索/DB 输入全部清洗 |
| Repudiation 抵赖 | 缺动作日志无法溯源 | 独立不可变日志（查询/上下文/推理/工具调用） |
| Info Disclosure 泄露 | 注入诱导抽取系统设置/密钥 | 输出净化、限 API、限制工具输出大小 |
| DoS 拒绝服务 | 无限推理循环/超额 token | token 上限、递归深度上限、限流 |
| EoP 提权 | 越权链式调用达成高危结果 | 最小权限 IAM + 破坏性动作 HITL |

### 6.3 双 LLM 隔离（Dual-LLM / Split-Context）
- **隔离 Worker（LLM1）**：沙箱、零工具、零网络，只把不可信内容转成**结构化校验数据**，不执行其中指令。
- **受信 Controller（LLM2）**：只接收 Worker 的校验后 JSON，持工具与私有数据。
- 注入载荷永远到不了"能行动"的上下文，三要素不汇聚。
- 代价：多一次 LLM 推理（约 +80ms / 双倍 token 处理量），但中和约 99% 间接注入。

### 6.4 沙箱 / Egress / RBAC / HITL
- **Egress**：默认拒绝网络出口，按任务白名单放行。
- **隔离运行时**：微 VM / gVisor / Firecracker / WASM，禁用网络、硬资源上限、短超时、只读根。
- **RBAC**：工具权限按当前任务最小集，不用便利的全局服务账号。
- **HITL**：转账/删数据/发布等不可逆动作需人类确认；闸门须"稀有、具体、展示将要发生什么"，否则一周内被橡皮图章化（频繁/模糊的批准对话会被点过）。

### 6.5 DREAD 评分（补充 §四 的风险分级）
对每项威胁：Damage / Reproducibility / Exploitability / Affected users / Discoverability 各 1–10，加权和定位 CRITICAL/HIGH。与 §四 的静态扫描评分互补：扫描给"代码风险"，DREAD 给"威胁业务影响"。

## 七、来源（2026-11-07 实拉，含本轮深化）

- NVIDIA/SkillSpector（71 规则 / 17 类 / 风险评分 / SARIF / MCP 工具）：github.com/NVIDIA/SkillSpector
- skillhawk（Skill/MCP 安全扫描器，提示注入/危险命令/权限边界）：github.com/Bersilk-hub150/skillhawk
- trailofbits/skills（安全研究审计技能）：github.com/trailofbits/skills
- 互补：本仓 `system/skills-security-check`（供应链引用审计）

### 本轮深化来源（2026-11-07 实拉，架构级安全）
- stride.build/blog/architectural-trust-boundaries-prompt-injection（架构信任边界 / 双 LLM / 致命三要素 / STRIDE 映射）
- codesecai.com/defending-against-indirect-prompt-injection-in-rag-the-2026-enterprise-security-playbook/（RAG 间接注入 STRIDE 映射 + 沙箱）
- ai-roadmap-365.github.io/day-344-threat-modeling-ai-systems（双 LLM 隔离架构 + DREAD 评分）
- fourfoldai.com/post/the-new-enterprise-stack-ai-apis-agents-and-automation-layers（多智能体 STRIDE / 临时沙箱 / RBAC / HITL）

## 八、AI-native 威胁建模三层法与加载期供应链（2026-11-08 r710C 实拉，3 独点）

> 来源（≥2 独立域、一手 WebFetch 全文逐串）：`safeguard.sh/resources/blog/threat-modeling-for-ai-native-applications`（2026-07-09，2026-11-08 WebFetch 全文：STRIDE 1999 六类、ATLAS 16 tactics/84 techniques、picklescan 四 bypass、untrusted-input boundary、worksheet 三行）；`shivam2003.com/posts/ai-threat-modelling`（三层方法论 + 双向映射 + 推理端点 7/10 + 向量库 3/10 + 5 文档 90%）；`icoa2026.au/assets/downloads/icoa-training-material.pdf`（inference flow 第四维、LLM01–LLM10 v2.0 清单、STRIDE-AI 简化分类）；`eliteai.tools/agent-skills/threat-model-1`（STRIDE 六问表、severity/likelihood/residual risk、Bannerman 三要素、OWASP v2025.1 交叉）；`github.com/aiocean/claude-plugins/.../01-owasp-llm-top10.md`（v1.0→v2.0 演变与 ATLAS/NIST 关系，交叉）。
> 判非：§6.2 STRIDE 映射表、§6.1 致命三要素、§6.5 DREAD 评分、`MITRE ATLAS` / `47 adversarial scenarios` / `基准覆盖度 25%` 已在 `system/skills-security-check/KB:824/1034/1888`；`bidirectional` 裸词在别处 4 处为通用词，非风险映射语义 ⇒ 词边界核验净新（窄串 `inference flow` / `Bannerman` / `picklescan` / `90% attack` / `component to risk` / `data flow diagram` 技能正文与 co-learn 台账 0 命中）。

### 8.1（r710C-1）STRIDE / ATLAS / OWASP 是同一评估的三个缩放层级，按序跑；双向映射按组件频次定加固优先级
- **原文**（shivam2003）：「**STRIDE, ATLAS, and OWASP aren't competing frameworks. They're layers of the same assessment, operating at different zoom levels.**」；「STRIDE-AI provides the **wide-angle view** ... MITRE ATLAS provides the **technical zoom**: for each identified threat, look up the corresponding technique ... an actionable defensive playbook. OWASP LLM Top 10 provides the **component map**: where does each risk actually live in your architecture. **Run them in sequence. STRIDE first, ATLAS enrichment second, OWASP component mapping third.**」；「**bidirectional risk mapping: Risk → Component** ("Where does prompt injection live?") **Component → Risk** ("We're deploying a vector database — what risks does it inherit?")」；「**LLM Inference Endpoint appears in seven of the ten entries** (LLM01, LLM02, LLM05, LLM06, LLM07, LLM09, LLM10). This is the component requiring the most comprehensive hardening ... **Vector Database / RAG Pipeline appears in three entries**」；「treating the **retrieval layer as a trust boundary — not a trusted internal component**」。
- **判据**：① 三框架**不是三选一**：STRIDE 给系统级威胁类型、ATLAS 给 technique ID + 案例 + 防御手册、OWASP 给「风险住在哪个组件」，顺序固定 ⇒ 拿一个框架跑完就宣称「做了威胁建模」是覆盖度缺口；本技能 §6.2 已有 STRIDE 表，本条补的是**它下游的缩放层级与运行顺序**。② **映射必须双向**：risk→component 圈定范围，component→risk 回答「新增向量库/新工具会继承哪些风险」；只做前者时每引入一个新组件就漏一次。③ **加固预算跟着共现频次走，不平均分配**：推理端点 7/10 最该全面硬化（输入校验/输出净化/限流/工具权限收窄/系统提示保护），向量库 3/10 按信任边界处理（库访问控制、被索引内容校验、源文档新鲜度）。④ 二手数字须回原文核：同源另给「poisoning just five documents in a corpus of millions achieves 90% attack success」，标注为该文引用、未取到研究原文 ⇒ 登记为候选，不作本轮硬结论（诚信铁律）。
- **提升层**：安全边界 / 治理。触发词：三层缩放不是竞品、STRIDE→ATLAS→OWASP 按序、bidirectional risk mapping、component→risk、推理端点 7/10、向量库 3/10、检索层是信任边界。

### 8.2（r710C-2）AI-native 威胁模型要加「推理流」第四维 + 三行专属 worksheet；授权面与检测面分开记
- **原文**（ICOA training book）：「**Classical threat models (STRIDE, PASTA, Trike) describe systems in terms of data flow. AI systems need a fourth dimension: inference flow, because the model itself makes decisions at runtime that classical models assume a developer made at design time.**」；safeguard.sh：「An AI-native worksheet needs explicit rows for **model provenance, context-window trust boundaries, and tool-call authorization** — three things a standard application data-flow diagram doesn't represent at all.」；「Threat-modeling this requires **tracing every source an agent reads from — not just the chat input — as an untrusted-input boundary** ... extended to include **retrieved documents, tool outputs, and memory stores** as attacker-reachable surfaces」；「treating "**unexpected but technically permitted**" tool calls as a **detection signal**, not just an authorization pass/fail」；「**logging every invocation with the prompt that triggered it**」；eliteai.tools 交叉：「Oversight gap: Is human-in-the-loop oversight meaningful? (Test **Authority/Time/Understanding** per **Bannerman's triad**)」。
- **判据**：① **维度缺口**：经典模型假设「决策在设计期由开发者做」，AI 在运行时由模型做 ⇒ 只画 data flow 会漏掉模型自主决策那一步，须补 **inference flow**；这与 §6.1 致命三要素互补（那条讲三要素不能汇聚，本条讲边界清单怎么列全）。② worksheet 三行专属（模型出处/签名/微调血缘、上下文窗口信任边界、工具调用授权）是标准 DFD 完全没有的对象；上下文窗口边界要**枚举所有填充源**（用户输入、检索文档、先前工具输出、长期记忆）并逐一标注「攻击者能否影响」。③ **授权面与检测面分开记**：「技术上被允许但出乎意料」的调用要当检测信号，不是授权通过即完事；每次调用连同**触发它的 prompt** 一起留日志，否则事后无法归因。④ **HITL 有效性按 Bannerman 三要素验**（Authority 有权否 / Time 来得及看 / Understanding 看得懂将要发生什么）⇒ 「加了人工确认」不等于「确认有效」，与 §6.4「闸门须稀有、具体、展示将要发生什么」互为可判定化。
- **提升层**：安全边界 / 治理。触发词：inference flow 第四维、worksheet 三行、model provenance、context-window trust boundary、tool-call authorization、untrusted-input boundary 枚举、unexpected but permitted 作检测信号、Bannerman Authority/Time/Understanding。

### 8.3（r710C-3）模型权重当不可信供应链工件：加载期即执行，「扫描通过」不等于安全
- **原文**（safeguard.sh）：「**Model weights should be threat-modeled as untrusted supply-chain artifacts, not as opaque configuration** — the same category discipline applied to a `package-lock.json` or a container base image.」；「**PyTorch's default serialization format is Python's `pickle`, which executes arbitrary code when a file is deserialized**; a malicious model uploaded to a public hub can carry a **backdoor triggered on load, before a single inference request runs**.」；「**Sonatype researchers found four separate bypasses in Hugging Face's own `picklescan` safety tool**」；「**a scan passing is not proof a weights file is safe**」；「A threat model needs a line item for "**what happens when this model is loaded**" the same way it needs one for "what happens when this dependency's postinstall script runs."」；「**Load-time policy enforcement** can block any model whose **weight hash doesn't match its attested signature** or whose **publisher isn't on an allow-list**」。
- **判据**：① **触发点在 load 而非 inference**（反序列化即执行）⇒ 「等第一次请求再验」已经晚了；威胁模型必须有独立一行「加载这个模型会发生什么」，与依赖 postinstall 脚本同级。② **扫描器自身可被绕过**（picklescan 四 bypass）⇒ 「扫描通过 ≠ 安全」，须补 **load-time policy**（hash 匹配签名 + 发布者白名单）作第二道；把单点扫描结果当安全证明，与 §三「静态必选 + LLM 语义可选」的分层思想一致但对象不同。③ 权重文件要像 `package-lock.json` / 容器 base image 一样管 **provenance**（出处、签名状态、微调血缘）⇒ 别把模型当「不透明配置」排除在供应链清单外。④ 与 §二 供应链类别（OSV.dev / CVE / typosquatting）分工：那条管**依赖包 CVE**，本条管**模型工件本身在加载期可执行**；与 §6.4「隔离运行时」衔接：加载期防护失效时的爆炸半径由沙箱兜。
- **提升层**：安全边界 / 供应链。触发词：weights as untrusted supply-chain artifacts、pickle 反序列化执行、load-time backdoor、picklescan 四 bypass、扫描通过不等于安全、weight hash 匹配签名、发布者白名单、what happens when this model is loaded。

### 本轮来源（2026-11-08 r710C 实拉）
- safeguard.sh/resources/blog/threat-modeling-for-ai-native-applications（2026-07-09；STRIDE 1999 / ATLAS 16 tactics 84 techniques / picklescan / worksheet 三行，一手全文）
- shivam2003.com/posts/ai-threat-modelling（三层方法论 / 双向映射 / 推理端点 7 条 / 向量库 3 条）
- icoa2026.au/assets/downloads/icoa-training-material.pdf（inference flow 第四维 / LLM01–LLM10 v2.0 / STRIDE-AI）
- eliteai.tools/agent-skills/threat-model-1（STRIDE 六问 / severity-likelihood-residual / Bannerman 三要素 / OWASP v2025.1）
- github.com/aiocean/claude-plugins（OWASP LLM Top10 v1.0→v2.0 演变 + ATLAS/NIST 关系，交叉）

## 十二、管控三分层与"只读"的真实边界（来源：OpenClaw 官方《Sandbox vs tool policy vs elevated》`docs.openclaw.ai/gateway/sandbox-vs-tool-policy-vs-elevated.md`，2026-11-18 实拉，9,792 B / hash `c1869071ba2d`）

- **（r942A-1）"跑在哪"、"能用什么"、"要不要提权"是三件不同的事，拒绝要先定位到层**：原文把控制分成 **Sandbox**（`agents.*.sandbox.*`，决定工具**在哪执行**：沙箱后端还是宿主机）、**Tool policy**（`tools.*`，决定**哪些工具可被调用**）、**Elevated**（`tools.elevated.*`，只是 **exec 的逃生门**）。判断顺序写得很清楚：`deny` 永远优先；`allow` 非空时其余一律视为封禁；**tool policy 是硬停，`/exec` 不能覆盖被 deny 的 `exec`**；**elevated 不授予新工具、不能覆盖 tool allow/deny**，也**绕不过 role 要求的强制沙箱**。→ 判据：遇到"工具被拦"先跑 `sandbox explain` 看**生效的 mode / 生效策略 / 门禁**再改配置——**调错层是最常见的白改**（改沙箱不解决 deny，改 allow 不解决 role-required）。**提升层**：工具（权限配置）。
- **（r942A-2）白名单语义：`allow` 一旦非空＝默认全拒；黑名单只挡名字不挡后果**：原文明确"If `allow` is non-empty, everything else is treated as blocked"，且"**Tool policy filters tool availability by name; it does not inspect side effects inside `exec`**"。→ 判据：**允许 `exec` 却 deny `write`/`edit`/`apply_patch`，不会让 shell 变只读**——要做只读 agent，必须同时 deny `group:runtime`（`exec`/`process`/`code_execution`）**并**用沙箱文件策略或独立 host 边界兜底。**只读是边界属性，不是工具清单属性**。**提升层**：模型（权限推理）。
- **（r942A-3）挂载即授权：bind 会穿透沙箱文件系统，默认还是读写**：原文"`docker.binds` _pierces_ the sandbox filesystem…**Default is read-write if you omit the mode**; prefer `:ro` for source/secrets"；`scope: "shared"` 会**忽略按 agent 的 binds**；绑定 `/var/run/docker.sock` "**effectively hands host control to the sandbox**"。→ 判据：**每加一个 bind 就当发一次权限**——能 `:ro` 就 `:ro`，能不加就不加；共享 scope 下别指望 per-agent 挂载生效。旁证一条实现细节：源路径会**先在规范化路径校验、再按最深已存在祖先解析后二次校验**，所以符号链接父目录逃逸不能绕过 allowed-root —— 这也是"路径校验要做两次"的通用做法。**提升层**：工具（沙箱配置）。
- **（r942A-4）沙箱模式要与会话拓扑对齐，否则会"以为在主会话其实在牢里"**：`sandbox.mode` 有三值——`off`（除 role 要求外跑宿主机）、`non-main`（**只有非主会话**进沙箱，群/频道键都不算 main，原文称这是"common surprise"）、`all`（全进）。→ 判据：**上线前先问"这个入口的会话键算不算 main"**；把群/频道当主会话配权限，会得到"配置看着对、实际全被拦"的结果。**提升层**：工作流（部署校验）。

## r950A · 安全自检五条：审计模式要写明 · 默认单操作者信任模型 · 入口令牌与主密钥分离 · 限制可能被上层覆盖 · 网络/发现面与扫描边界（来源：OpenClaw 官方《Security CLI》`docs.openclaw.ai/cli/security.md` 10,569 B / `4501a69f1e81`，2026-11-19 实拉）

- **（r950A-1）"审计通过"必须写清用哪种模式**：plain `security audit` 只走**冷配置/文件系统/只读路径**，**不发现、不加载插件运行时安全收集器**（所以例行审计不会拉起每个已装插件的 runtime）；`--deep` 才加最佳努力的 live Gateway 检查与**插件自带审计收集器**（显式内部调用方在已有合适 runtime scope 时也可选用）。另有 `runtime.node_security_patch` 只报告**跑审计的那个 Node** 低于建议补丁级（24.22.1/26.12.1），**不阻断运行/更新**、不适用 Bun；若 Gateway 跑在别的可执行文件下，那条本地发现**不是远端 Gateway 的运行时清单**。→ 判据：**"过了审计"要带模式与范围**；冷路径过关不等于插件运行时安全。**提升层**：工具/工作流。
- **（r950A-2）默认信任模型是"个人助理·单操作者"，不是敌对多租户隔离**：多人共享主会话会告警，建议 `session.dmScope="per-channel-peer"`（多账号渠道用 `per-account-channel-peer`）；`session.groupScope="main"`（或绑定覆盖）会把群/频道房间**并进主会话**，房内每个成员共享同一上下文，**只该给可信房间**；`multi_user_heuristic` 在开放 DM/群策略、配置了群目标、通配发送者规则等"疑似共享入口"时触发。真要共享用户：**全会话沙箱 + 文件系统限定工作区 + 个人身份/凭据不放在该运行时**。跨 agent 会话可达且 `agentToAgent.allow` 为空时也告警，某 agent 被沙箱/有工具限制/有共享入口信号时严重度从 info 升 **warn**。→ 判据：**"共享"是显式降权动作**；默认假设只有一个人，多人接入就得自己补隔离。**提升层**：模型/工作流（信任边界）。
- **（r950A-3）入口令牌必须与主密钥分离**：启动日志会非致命告警、审计会标记 `hooks.token` **复用了 Gateway 共享密钥**（`gateway.auth.token` / `OPENCLAW_GATEWAY_TOKEN`、`gateway.auth.password` / `OPENCLAW_GATEWAY_PASSWORD`）；此外还会告警 token 过短、`hooks.path="/"`、`defaultSessionKey` 未设、`allowedAgentIds` 不受限、允许请求覆盖 `sessionKey`、覆盖开了却没设 `allowedSessionKeyPrefixes`。修法：`doctor --fix` 轮换已持久化的复用 token，再更新外部发送方。→ 判据：**复用主密钥 = 把外部入口升格成主凭据**；入口 token 要能单独吊销。**提升层**：工具。
- **（r950A-4）"我设了限制"要验证是否被上层覆盖，deny 写错形式等于没写**：沙箱 Docker 配了但 **sandbox mode 关**；`gateway.nodes.commands.deny` 用模式串/未知条目**无效**——匹配是**精确 node 命令名**，不做 shell 文本过滤；allow 显式开启危险 node 命令；全局 `tools.profile="minimal"` 被 **agent 级 profile 覆盖**；写/编辑工具关了但 `exec` 仍可用且**没有约束性沙箱文件系统边界**；开放 DM/群暴露运行时/文件系统工具而无沙箱/工作区守卫；已装插件工具在宽松策略下可达（含用 `tools.alsoAllow: ["group:plugins"]` **拓宽**限制性 profile）。→ 判据：**限制要看"生效后的有效策略"而不是"配置文件里写过"**。**提升层**：工作流（配置核查）。
- **（r950A-5）网络/发现面三项与扫描边界**：`gateway.allowRealIpFallback=true` 在代理配置错误时构成 **header 伪造风险**；`discovery.mdns.mode="full"` 会经 **mDNS TXT 记录泄露元数据**；`gateway.auth.mode="none"` 会让 Gateway HTTP API（`/tools/invoke` 及启用的 `/v1/*`）**无共享密钥即可达**。插件/渠道侧：npm 安装记录**未 pin、缺 integrity、与已装版本漂移**会告警；渠道白名单依赖**可变名称/邮箱/tag** 而非稳定 ID 会告警。扫描边界：**超单文件字节上限的文件被跳过**（含读取时正在增长的文件），读取期间文件变化则报 **scan failure**，须在编辑结束后重跑；`dangerous`/`dangerously` 前缀是显式 **break-glass 覆盖**，启用本身**不构成漏洞报告**，单独归到 `config.insecure_or_dangerous_flags`。→ 判据：**"没报问题"也可能是"没扫到"**；报告要带上被跳过的范围。**提升层**：工具。

## r954B · 权限边界五条：模式=边界+评审人 · 评审拒绝意味着改方案 · 边界按解析 root 不按别名 · 提权只对后续生效 · 授权不可自批且"yes"不算（来源：OpenClaw 官方《Session permission modes》`docs.openclaw.ai/gateway/permission-modes.md` 14,485 B / `b4b594bd39cf`、《Sandboxing》10,900 B / `79c51ddce6ba`，2026-11-19 实拉）

- **（r954B-1）"能不能写"和"出界时问谁"是同一个决定的两半**：权限模式四档各自绑定**文件系统边界 + exec 升级评审人**——`read-only`（`sessionRoot` 下只读、**受管变更工具直接被省略**、exec 被拒、无评审人）/ `guarded`（root 下读写，**人工**审批，在 allowlist 快路径之后）/ `workspace`（root 下读写，**LLM 评审**给 allow / deny / ask a human）/ `full`（文件系统无限制、无评审人）。`full` 要 `operator.admin`，其余要 `operator.write`。另外两条基线：**沙箱默认是关的**，且 **Gateway 进程始终留在宿主，只有工具执行会进沙箱**。→ 判据：**只选"读写权限"而不选评审人，等于只做了半条策略**；报"已限制权限"时要能说出越界时由谁裁决。**提升层**：工作流。
- **（r954B-2）评审拒绝的正确反应是"换个更安全的做法"，不是换个说法重试**：`workspace` 模式下 reviewer 的拒绝会**把理由返回给 agent，且不生成人工审批卡**；agent 必须选择**实质上更安全**的替代方案，或直接问用户，**不得绕过该拒绝**；只有 reviewer 给 `ask` 或**评审本身失败**才转人工；**连续三次网关评审拒绝也会升级人工**；既有命令绑定检查与显式人工审批要求仍然生效。→ 判据：**一次 deny 就是一次方案否决**；把同一动作改参数再递，是在赌评审看不见。**提升层**：模型/工作流。
- **（r954B-3）边界是解析后的 `sessionRoot`，别名不扩边界**：有记录 root 就以它为准，显式工作目录与受管 worktree 各自钉住自己的 root；worktree 会话以 **checkout 为 root**、嵌套工作目录仍只是运行时 `cwd`（相对路径从那起，但容器覆盖整个 checkout）。文件工具**认受信 root 与工作目录的别名（含用别名的绝对路径），但不扩张边界**——向内指的外部符号链接、越界的符号链接与 `symlink/..` 穿越**仍被拒**；`read-only` 下受管变更工具保持不给。排障时还须分清 `sandbox explain` 的 **`workspaceRoot`（配置的沙箱根）与 `effectiveHostWorkspaceRoot`（活动工作区实际所在）**。→ 判据：**"路径看起来在项目里"不等于"在边界里"**；判边界只认解析结果与实际生效根。**提升层**：工具/工作流。
- **（r954B-4）改权限只对"从现在起"生效，不追溯也不回滚**：切换模式会**取消旧权限下的待审批**（是取消，不是补批），**不会撤销已完成的写入与其他副作用**，**已启动的命令与后台进程不回滚**；Codex 会打断当前 native 轮并停掉其后端终端、在**同一对话**里继续（**不重置对话、不重放原请求**），OpenClaw native 只刷新工具策略不重启会话；**active CLI-backed 运行与整轮跑在 worker 上的 `worker-turn` 不支持在线改权限**——框架会在保存前拒绝，所以要**停下、改、再继续**。→ 判据：**提权是"从现在起授权"，不是"给之前做过的事补个章"**。**提升层**：工具/工作流。
- **（r954B-5）授权是对"确切提案"的一次性决定：模型不能自批，自由文本"yes"不算**：委派持久变更时，**推断的 Full Access 与显式 Full Access 同默认**——允许的变更自动生效；但"推断"要求网关宿主上**确实存在不受限的执行路径且没有未计入的限制策略**（工具被禁、远端 node、导出 catalog、请求 native bypass 都不构成该授权，执行钩子仍可限制）。受限或未知 Default 需人工批准，除非有独立授权。`autoApproveChanges: true` 授予委派管理权，但也**能放开配服务、装插件这类宿主代码执行变更**——要留人审就设 `false`。硬约束：**模型不得自动批准自己的权限提升**；委派与子运行**保留其受限继承上限**；消息渠道用 `/approve allow-once|deny`，**"yes" 这类自由文本永远不构成授权**；`allow-once` 只授权那一个提案、**不隐含保存模式或常设授权**；停掉运行会取消待批，**事后批准不能复活该运行**；宿主在**每次持久效果前重新校验**委派权限，撤销即停。另注意 UI 标签不是权限证据：'Default (Full Access)' 还需**有效策略与边界下确实存在不受限宿主执行**，**在被 deny 的工具上设 `mode: "full"` 不产生任何权限**，而且**标签只是展示元数据，执行时查的是当前轮次权限**。→ 判据：**授权要落到"哪个提案、谁批的、批到什么时候"**；气氛、语气、一句 yes 都不算。**提升层**：模型/工作流。

## r956A · 安全五条：凭据只能"要"不能"写/看/记" · 请求权限绑发起 run 且超时要明确失败 · 返回的是当前策略不是审批回执 · 每个自助例外要写清换不到什么 · 角色上限写在身份上不能被设备审批绕过（来源：OpenClaw 官方《Secrets》`docs.openclaw.ai/tools/secrets.md` 11,225 B / `1d64004966e3`、《Operator scopes》`/gateway/operator-scopes.md` 67,549 B / `411e9dff2392`，2026-11-19 实拉）

- **（r956A-1）凭据请求的正解是"人→store→引用"：agent 只能要，不能写、不能看、不能进上下文**：`request` **只受理 protected secret**（`env` 值可通过 `list` 读出，所以**拒绝对 env 发请求**）；人工在**受信掩码提示**里输入，Gateway **直写共享 store**，值**不进聊天、不进会话转录、不进工具结果、不进模型上下文**，agent 只拿到**条目元数据 + SecretRef**；工具**故意没有"agent 提交值"的写动作**——要进 store 只能走**人工提示、`/settings/secrets` 页面或 `secrets store` CLI**；`delete` 是**软删**，30 天后清除。→ 判据：**任何"把密钥交给模型再让它填"的方案都是错解**，正确路径是模型只拿到引用。**提升层**：工具/工作流。
- **（r956A-2）请求权限绑在发起它的那次 run 上，超时要给明确的"没拿到"信号**：创建请求需要 **`operator.admin` + agent 当前可信的实时运行权限**——**光有 run ID 或一个管理员连接都不够**；请求**绑定发起 agent run**，那条权限在你回答前关闭，**挂起提示被取消、写入被拒**；等待上限默认 **15 分钟**，`timeoutSeconds` 夹在 **30–3600**，且**不会延长显式 run 预算**；**跳过或超时统一回 `no_answer`**，agent 应说明阻塞或按最佳判断继续，**绝不能让用户把凭据贴进聊天**；聊天渠道（Telegram/Discord 等）**只投递 Control UI 链接**，**明文回复不会被当作答案**（无可用链接时报可见阻塞并取消请求）。→ 判据：**"谁在要、还能不能要"必须与那次运行同生命周期**；否则凭据请求可被重放给已结束的会话。**提升层**：工具/安全。
- **（r956A-3）返回的 `currentPolicy` 是"当前 host 快照"，不是审批回执**：成功回 `status: "stored"` + SecretRef + **`currentPolicy`**（该条目**当前**允许 host 列表，**可能已被别的写入改过**）；`missing` / `kind_changed` / `unavailable` 分别表示**条目消失 / 变成 env / 无完整校验过的 host 策略**，**都不撤销已保存结果、也不邀请重提**；序列化超 512 字符时只给 `allowedHostCount`，此情形的硬规则是 **agent 必须报"当前 host 不可得"，不得断言自己提案的 host**；**列表与提案不同不解释是谁改的、也不构成去改 Gateway 配置的理由**；**运行时刷新失败不回滚已提交的写入**——修好 provider 错误后跑 `secrets reload`，不是重提。另外：**host 列表只管 Gateway egress 替换，不管 config SecretRef 解析**；清空列表=禁用出网替换但仍可被配置字段引用；**没开代理时绝不用明文放命令行/URL/日志绕过**。→ 判据：**"存成功"与"策略已生效"是两件事**；回执要写成快照语义。**提升层**：工具/工作流。
- **（r956A-4）每个"自助例外"都要逐条列名，并写清它换不到什么**：`operator.read`/`sessions.read` 下允许**改自己的显示名/头像/额度偏好**，但**改别人 profile、分配角色、绑定身份别名、合并 profile 仍需 `operator.admin`**，且这些自助编辑**不授予一般写权限**；个人 GitHub 连接管理需 `operator.read` + **精确的已验证持久 profile**，**只碰自己的账号、不暴露团队密钥、不改共享配置**（系统级/按 agent 的 GitHub 变更仍要 admin）；**session-only 读者不能看别人的 Activity 时间线**（返回 `FORBIDDEN`，UI 还要**移除已加载的活动数据**），**归档不等于可删除**，**他人可见会话在这些授权下仍是只读**。→ 判据：**"可见"永远不等于"可写/可删"**；每个例外都要附一句"它不带来什么"。**提升层**：可复用 Skill。
- **（r956A-5）角色上限写在身份上，设备审批绕不过去**：`gateway.roles.default` 把**持久 profile 绑到命名角色**（他人会话权限 `none/invited/view/suggest/write`、可建会话的 agents、**scope 上限**、是否强制 sandbox、可选 `accessPolicyPlugin`）；角色**不允许 admin 时，设备审批不能给 admin**，Control UI **也不提供"申请 admin"**——只能请管理员改角色后重连；`hello-ok.auth.roleAllowsAdmin` **只用于展示、不授予权限**；**角色变更立即失效并关闭该 profile 的活动连接**，且**提交成功但返回结果失败也要收回旧权限**；分配优先级 = 显式 `users.setRole` > `byGithubLogin` 映射 > default，`role: null` 清显式分配后回落映射/默认；**未认识的未来 `operator.*` scope 要求精确匹配（admin 除外）**；`operator.cron` 只让自己会话建/管自动化，**不等于 Gateway owner**，跨会话管理仍要 admin。→ 判据：**权限上限必须绑在"人"上，不能绑在"这次连接/这台设备"上**。**提升层**：可复用 Skill/工作流。

## r961C2 · 托管身份凭据五条：App 身份只给前台会话读 · 签名密钥不进 agent 执行 · 60 秒缓存与失效边界 · 设备流凭据不外泄 · "缺失"才算缺失（来源：OpenClaw 官方《GitHub identity for agent tools》`docs.openclaw.ai/gateway/config-tools/github-identity` 56,968 B / `c7298ebb226e`，2026-11-19 实拉）

- **（r961C2-1）App 安装型身份只授"显式准入的前台会话读"，且准入按单仓收窄**：配置了 `kind: "app-installation"` 的 `tools.github` 时，它**只用于显式准入的会话读取**；`app` 对象要指定 `appId`、`installationId`、`accountId`、**精确的 `repositories`（`id` 与 `fullName`）**、`permissions`、`privateKey`（SecretRef 或已解析签名密钥）与 `keyVersion`。取 token 前要**校验配置的 issuer、App、installation、权限、bot 与精确仓库集合**；**请求自己负责撤销，并且必须在返回私有内容前完成清理**；**既有的发布、后台与 shell 执行路径不会拿到 App token**——**App 选择只支持前台会话读**。另有一条收窄规则：**单仓读取可按 full name 选配置中的一个仓，准入与安装 token 只覆盖那一个仓，即使 App 配置列了多个**；但**配置整体的 App 选择变更仍会作废待处理的读**。→ 判据：**凭据的爆炸半径要按"路径 × 仓库"两次收窄**；"给了 App 就全仓可用"是最常见的过度授权。**提升层**：工具/可复用 Skill。
- **（r961C2-2）签名密钥的 SecretRef 一律排除在 agent 执行之外，即使它选的是别的身份**：**系统与每个 agent 的 App 签名密钥 SecretRef 都被排除在 agent 执行之外**，**包括执行中的 agent 改选 OAuth 或原生凭据的情形**。→ 判据：**密钥的可见性按"进程边界"管，不按"这次用什么身份"管**；按当前选择动态放行，等于给了一条切换身份就能读到密钥的路径。**提升层**：工具/系统。
- **（r961C2-3）缓存 60 秒、失效要主动清、失败与"匿名缺失"不缓存**：Gateway 的 GitHub 读与 Publish PR 会**复用成功的 `gh auth token --hostname github.com` 结果最多 60 秒**（与凭据校验缓存一致），所以**宿主上的 `gh auth login`/`logout`/`switch` 最多要 60 秒才在这些读面生效**；**并发读共享同一次原生查询**；**OAuth 关闭、profile 替换或轮换、断开连接会清掉原生 token 缓存**。同时保留实时校验：**环境 token、托管 profile 凭据、调用者权限与会话访问仍然实时检查，发布另取自己的实时原生凭据**；**失败的 token 读与"匿名访问缺失"的证明都不缓存**。→ 判据：**缓存要写清三件事：多久、什么会主动清、什么绝不缓存**；把失败也缓存，会把一次抖动变成一分钟的假故障。**提升层**：工具/工作流。
- **（r961C2-4）设备流里凭据只归 Gateway：不返回浏览器、不进配置/日志/参数/转录/模型环境**：一次性 user code 由页面显示并可整段复制，用户打开固定的 `github.com/login/device` 粘贴并批准 `repo`、`workflow`、`read:org`、`gist`（**后两项是 GitHub CLI 最小 classic token 契约的一部分**）。**Gateway 拥有 device code、token exchange、账号校验、私有托管的 `gh` profile 与轮换 refresh token**；**安装与刷新都不把凭据放进浏览器响应，也不写进配置、日志、命令行参数、转录或模型运行时环境**。→ 判据：**OAuth 类流程的"持有者"必须是服务端**；把 token 回给前端或塞进模型环境，等于把长期凭据暴露给最不该拿到它的两处。**提升层**：工具/系统。
- **（r961C2-5）只有"权威的缺失"才能收窄能力声明；未知与"配置了但不健康"都保留声明**：Gateway 在 GitHub 生命周期里**只采样不含秘密的原生配置事实**，**不做 GitHub API 校验、也不做逐轮凭据发现**（正常每 60 秒采一次）。**只有权威的"缺失"才把内置的 `github_publish` 列表收窄到"无凭据就绪态 + 原始请求 receipt 观察"**；`github_identity_status` 与公开读取仍可用。**未知的发现结果、以及"配置了但不健康"的身份，仍保留它们的已认证动作声明**；**另一个 agent 可能存在的委派发布者，也让声明保持 unknown，而不是宣称所有发布路径都不存在**；**执行时仍然检查当前凭据与权限**。这套采样**不缓存凭据读的缺失，也不丢弃已接受的发布工作**。另有一处工具清单时序：**已有会话在后台发现与内部唤醒之间保持它第一次的工具清单**；**新会话、工具配置变更或显式刷新才用最新选择**。→ 判据：**"没发现"不等于"不存在"**；把未知当缺失，会让功能在配置正确但探测失败时凭空消失。**提升层**：工具/工作流。

## r963A · 拦截层六条：三套钩子不可混 · 权限是分层闸门 · 隐身模式只收窄观测面 · cleanedBody 不是原文 · 入口变换 fail-closed · 信任边界不认 worker 自报（来源：OpenClaw 官方《Plugin hooks》`docs.openclaw.ai/plugins/hooks` 20,340 B / `b70d444e4ec0`，2026-11-19 实拉）

- **（r963A-1）三套钩子各管一段，名字风格决定由哪个 runner 接管**：**改提示、门禁工具、接管回复、接插件生命周期 → typed plugin hooks（`api.on("before_tool_call", …)`）**；**操作者装的脚本响应 `/new`、`/reset`、`/stop` 或 bootstrap 事件 → internal hooks（`HOOK.md` + `command:new` 这类冒号事件名）**；**外部服务经 HTTP 触发 agent → webhooks**。关键陷阱：**`api.registerHook(...)` 注册 `before_tool_call` 这种下划线名字只会产生一条警告，typed runner 永远不会调用那次注册**。→ 判据：**"注册成功"不等于"会被执行"**——先确认名字属于哪套系统，再谈逻辑。**提升层**：工具/可复用 Skill。
- **（r963A-2）权限是分层闸门，不是沙箱；`before_model_request` 对所有插件默认关闭**：非 bundled 插件要碰会话类钩子（`before_model_resolve`、`agent_turn_prepare`、`before_prompt_build`、`before_model_request`、`before_agent_reply`、`llm_input`、`llm_output`、`before_agent_finalize`、`agent_end`、`before_agent_run`、`before_channel_ingress`）需要**装好的插件声明 `contracts.conversationAccess: ["read"]` 并被批准，或设 `plugins.entries.*.hooks.allowConversationAccess: true`**；**bundled 插件默认允许，除非该选项被显式设为 `false`**。分工：**`session_end` 是不需要该授权也能用的 metadata-only 生命周期钩子**；**`allowPromptModification: false` 会挡掉 `agent_turn_prepare`、`before_prompt_build`、`before_model_request`、`heartbeat_prompt_contribution` 与 durable next-turn injections，但它本身不授予会话访问权**——**前三个钩子需要两项权限同时具备**；**`before_model_request` 对每个插件（含 bundled）默认关闭，还需 `allowModelRequest: true`，否则注册被忽略并报出指名该键的警告**；这些是**具体的注册闸门，不是沙箱、也不是所有能看到消息数据的钩子的统一过滤器**。→ 判据：**权限清单要按钩子逐条列，不能写成"插件有会话权"一句**。**提升层**：工具/模型。
- **（r963A-3）隐身会话不是"关掉所有钩子"，而是把可观测面收窄到结算所需**：**incognito 会话不派发 `llm_input` 与 `llm_output` 观测**；**`agent_end` 仍收到 run 身份、成功与耗时用于清理与结算，但 `messages` 为空、没有 `error` 文本、没有 `skillsUsed` 或 `modelIterations`**；**策略、provider、审批与显式调用的工具钩子保持生效**；**这个边界不沙箱化插件，也不关闭原生 harness 遥测**。→ 判据：**隐私模式是"减字段"不是"关钩子"**；一刀切关掉会让结算与清理失去依据。**提升层**：模型/工具。
- **（r963A-4）`cleanedBody` 是"准备好的运行提示"，不是发送者原文**：示例里匹配的是**一个独有标记**，而不是假设该字段只含用户原文——**`cleanedBody` 可能包含频道上下文**；typed handler 收到 `(event, ctx)`，**`ctx.agentId`、`ctx.sessionKey`、`ctx.runId` 在许多钩子上是可选的、可能缺失**；**注册不会自动限定到某个 agent 或会话，需要时在 handler 里自己检查上下文**；插件配置要从注册闭包里的 `api.pluginConfig` 读，**typed hooks 没有统一的 `event.context.pluginConfig`**（那是 internal `api.registerHook` 的事件契约）。→ 判据：**"清洗后的正文"仍可能夹带系统拼装的内容**，用它做判定要匹配独有特征。**提升层**：模型/工具。
- **（r963A-5）入口变换必须 fail-closed，且必须早于持久化**：注册 `before_channel_ingress` 前先检查 **`api.runtime.capabilities?.includes("channel-ingress-transform-v1")`**——**需要"入库前隐私处理"的插件必须在宿主不支持时拒绝工作，并确认 handler 真的注册上了**，因为**handler 缺失或被权限挡掉并不会保护入口**。执行语义：**event 是 provider 的原始传输值，不是归一化的聊天消息**，要在策略插件里校验形状、通过 `api.runtime.config.current()` 读当前设置，返回 `{ event: replacement }`（**返回 `void` 或省略 `event` 就保留前值**）；**更高优先级的 handler 先跑，每个 handler 拿到"最新替换值的隔离副本"，返回后不得再改保留值**；**错误、超时（默认 15 秒）、取消、插件授权失效都会拒绝入库，绝不回落到保存原始事件**；**错误诊断省略策略异常内容，因为它可能含私密负载**；`signal` 要传进策略 I/O 并给自己的活设界；**这个钩子不改写已有队列行，也不在已清洗行被认领时重跑**，且**它跑在 `inbound_claim`、`message_received` 与 transcript 钩子之前——后者保护不了原始持久负载**。→ 判据：**隐私清洗只有"入库前 + 失败即拒收"才是真保护**。**提升层**：工具/工作流。
- **（r963A-6）两个信任边界：worker 自报的 systemPrompt 不可信；异步 handler 的结果会被丢弃**：**Gateway 无法验证宿主本地系统提示的字节，一个有 bug 或被攻破的 worker 可以谎报 `systemPrompt`**——**插件不得把该字段当信任边界或用它证明 worker 行为**；**要求最终系统上下文的策略必须拒绝缺失 `systemPrompt` 的旧 worker，或改用更新过的 worker/受支持的本地 runner**；**`before_agent_run` 也不能当 Codex 或 Copilot 的输入门**（原生工具、转录与压缩边界各不相同）。另一条执行边界：**持久化改写必须同步返回 `{ message }`，`async` handler 的结果会被忽略**；**超时只结束宿主的 await，不结束插件工作**——要传 abort signal 并自己限界；合并规则也分两种：**`message_sending` 用最后返回的内容，`reply_payload_sending` 把每次更新后的负载继续往后传**。→ 判据：**"它自己说的"不算证据，"我等到它返回"也不算它停了**。**提升层**：模型/工具。

## r963B · 工具策略钩子六条：block 是终局 · params 各看原始副本 · 审批冻结参数快照 · 设备身份会被移除 · trigger 只是元数据 · 缺字段按未证明处理（来源：OpenClaw 官方《Tool call policy hooks》`docs.openclaw.ai/plugins/hooks/tool-policy` 17,236 B / `b1c8e903083c`，2026-11-19 实拉）

- **（r963B-1）`block: true` 是终局并跳过更低优先级；`block: false` 等于没有决定**：typed 生命周期 gate 的裁决语义：**`block: true` 终止流程并跳过更低优先级的 handler**；**`block: false` 被当作"没有决定"而不是"放行"**。→ 判据：**"显式放行"和"没表态"必须同义化**；把 `false` 当批准用，会让低优先级策略失去发言权。**提升层**：工具/可复用 Skill。
- **（r963B-2）参数改写是"各看原始副本、最后返回者胜"，不是流水线叠加**：返回 `params` 改写宿主拥有的工具参数；**每个 handler 看到的是原始事件的隔离副本，而不是前一个 handler 改写后的结果**；**在被请求审批之前，最后返回的 `params` 生效**。→ 判据：**多钩子改同一参数是"覆盖"不是"合并"**；想让两个策略叠加，必须显式合并后返回。**提升层**：工具。
- **（r963B-3）第一个 `requireApproval` 胜出并冻结参数快照：后到的只能 block，不能改被批准的参数**：**第一个 `requireApproval` 生效，其 plugin id 由宿主盖章**；它**冻结所选参数快照**——**后续 handler 可以 block，但不能改已批准的参数**；**更低优先级的 `block: true` 仍可在高优先级已请求审批之后阻断**；`requireApproval` 会**暂停 agent run 并通过插件审批询问用户**，`/approve` 同时能批 exec 与插件审批；`onResolution` 收到 `allow-once`/`allow-always`/`deny`/`timeout`/`cancelled`。→ 判据：**审批的对象必须是"那一刻的具体参数"**；批准后再让人改参数，等于批了一份没看过的命令。**提升层**：工具/模型。
- **（r963B-4）`derivedPaths` 是尽力而为的提示，可能不全也可能多算**：`event.derivedPaths` 对 `apply_patch` 这类知名工具信封给出**宿主推导的目标路径提示**，但**这些路径可能不完整，也可能超出工具实际会碰的范围（例如输入畸形或不完整时）**。→ 判据：**路径策略不能只靠推导值做唯一判据**；把它当权威清单，会在畸形输入下漏拦或多拦。**提升层**：工具。
- **（r963B-5）设备身份是"证明过才算"，一旦被别的设备转向就丢弃**：`ctx.requester` 是宿主推导的发起者，可含 `channel`、`accountId`、`senderId`、`senderIsOwner`、provider 原生 `roleIds`，以及 `deviceId`——**后者是 Gateway 校验签名之后、发送该轮的配对设备，绝不是请求参数或客户端名字**；**一旦另一台设备或无设备来源把输入 steer 进这个 run，`deviceId` 就被丢弃**；**`ctx.trigger`（`user`/`cron`/`memory`）只是元数据，永不授予 owner 身份、也不覆盖 requester 校验**，producer 没提供时该字段缺失；**其它工具钩子不会自动获得这个字段**。→ 判据：**缺字段要按"未证明"处理**；设备白名单的默认分支必须是拒绝，而不是"没有 deviceId 就放过"。**提升层**：模型/工具。
- **（r963B-6）授权判断要求字段时必须拒绝，而不是用缺失字段当默认放行**：原文两处明说：**缺失字段是"未证明"，不是"错误保证"——策略需要这些字段时就拒绝该动作**；设备策略示例也把注释写成"**Absent means unproven：无设备客户端、系统 run、或被别的设备 steer 过的 run**"，并落到 `block: true`。另一半边界：**原生工具中继的契约更窄**——**Codex 原生工具只对 shell 或 `apply_patch` 的 `command` 以及 MCP 参数（在大小、深度、数字精度限制内）应用改写，其它改写一律 block**；**`before_tool_call` 不需要会话访问 opt-in**。→ 判据：**"拿不到证据"与"证据说明没问题"必须走相反分支**。**提升层**：模型/工具。

## r964A · 定时作业的授权沿革六条：工具上限是"快照不是许可" · 空允许列表禁全部 · 自作用域管理工具 · 每次发生重新验权 · 可执行编辑清源 · 排队工作启动时查权（来源：OpenClaw 官方《Automation payloads》`docs.openclaw.ai/automation/cron-jobs/payloads` 51,539 B / `37e90a93fee7`，2026-11-19 实拉）

- **（r964A-1）四种 payload 是四种执行体，工具上限只对其中三类有意义**：每个作业**只带一种 payload**：**System event** 在拥有者主会话跑一个普通轮次；**Agent message** 跑一次模型支撑的 agent 轮；**Command** 在 Gateway 主机跑 shell/进程、**不调模型**；**Script** 用拥有者 agent 的工具跑无头 code-mode 脚本。Doctor **只对 agent 轮、script payload 与带条件脚本的作业**检查定时工具授权；**不带条件脚本的 command payload 不需要 agent 工具来源**。→ 判据：**先分清"要不要工具"再谈工具策略**；给不调模型的作业套工具白名单，是在管一件不存在的事。**提升层**：工具/工作流。
- **（r964A-2）`--tools` 省略或 `*` 存的是"跟随拥有者当前策略"，不是"全部权限"**：**新作业只要能跑工具就总是存一份显式工具策略**；**创建时不给 `--tools`（或给 `*`）会存 `*`：每次运行都用拥有者会话当时的工具策略，含其 group、agent、sandbox 与 runtime 限制**；**agent 请求有限列表时会被上限定在创建轮可用的工具内、不能放宽已存列表**；**请求的名字/组/模式匹配不到任何已捕获工具时，agent 创建的作业与工具上限编辑会带那条错误失败，而不是存一份残缺列表**（含创建者 runtime 带不过去的 Codex app 工具）；**`--tools ""` 是空允许列表，禁用全部 agent 工具，连条件触发器用的工具也禁**；`automations edit --clear-tools` 恢复成 `*`。→ 判据：**"没写"必须解释成"继承当时的策略"，不能解释成"不限"**。**提升层**：工具/模型。
- **（r964A-3）agent 创建的作业有双重天花板：创建轮的能力 + 存储的上限**：**agent 创建的 script payload、条件触发器、以及创建者捕获了 Codex app 权限的作业，存的是创建轮的工具集**——**脚本只能通过其列表点名的 MCP server 触达 MCP，app 权限绑在那份列表上**；**早期版本曾把创建轮工具列表拷一份存在 agent 创建的 agent 轮上，那份拷贝可能漏掉创建者本来有的工具（例如原生 shell），这类作业现在改为按拥有者会话的工具跑（等同 `*` 作业），旧拷贝原样保留**。→ 判据：**"创建时能用"不等于"以后还能用"**；权限要么跟随拥有者现策略，要么明确钉在创建轮，不能靠拷贝假装两者兼得。**提升层**：工具/模型。
- **（r964A-4）定时作业只能管自己：自作用域 `automations` 工具不给管理员权**：**计划中的 agent 轮可以检查自己这个作业、并在完成后删掉它，即使没有交互式发送者**；**这个自作用域的 `automations` 工具不授予管理员访问、也不能控制别的作业**，**显式的工具策略拒绝仍然生效**。另一半：**手动运行与定时触发在通过准入后使用同一套计划执行上下文**——**结束发起它的聊天轮或工具调用不会让作业的工具访问过期**，作业仍用自己存的授权与当前工具限制，**手动启动不会把调用者的额外权限授予作业**。→ 判据：**"我能运行它"和"我能改它/管别的"是三件事**。**提升层**：工具/模型。
- **（r964A-5）延续型作业按"每次发生"重新验权，撤销后拒绝并自禁用**：操作者轮可以把 `agentTurn` 排回它那个确切会话（`sessionTarget: "session:<id>"`）——**新作业私下保留原始认证来源**，每次发生**按当前策略重新校验原始操作者 scopes、role、device、access grant 与模型限制**；**该会话按 key 关联，所以编辑消息、切分支或重置会话都保持这条延续**；**后续撤销或策略变化作用于下一次发生，被拒时会提示你从认证轮重建自动机，随后作业被禁用**；**已开始的那次发生保留它捕获的限制直到结束**；**被移除或归档的会话会暂停作业**。→ 判据：**授权要按"每次触发"重算**；把首次批准当长期通行证，撤销就永远不生效。**提升层**：模型/工作流。
- **（r964A-6）修改分"显示性"与"可执行"：后者清源，前者保源；排队工作启动时查权**：**描述、显示标签与完全无操作的编辑保留已记录来源**；**改面向模型的名字、提示、工具、计划或其它可执行行为需要新的来源授权，拿不到就清掉旧来源**；**仅远程管理不能提供本地来源授权**；**没有可证明来源的旧作业在重新授权或用新授权源重建之前保持阻断**——`automations status` 报 `reauthorizationRequired` 计数，作业详情与列表项也带该标记；**重新保存工具上限（从创建者认证轮）会记录新来源并解除阻断而不改其账号级权限**；**加入队列或重放的工作在启动时检查当前权限**；**被拒来源记为终态失败，不反复重试同一个授权错误**；**禁用或移除作业仍会取消其正在发生的执行，重新启用不会复活那次被取消的发生**；**已经用 `sessions_send` 在别的会话里开跑的轮属于那个会话，作业结束或被删后它继续跑**。→ 判据：**"改文案"与"改行为"必须走不同的授权路径**；用一次无害编辑顺手换掉执行权，是最容易被忽略的提权面。**提升层**：模型/工作流。

## r965B · 访问组六条：别名不是角色 · 组不自带权限 · 不跨频道翻译 ID · 缺组授权零人 · 动态受众在授权时解析 · open 仍要 `*`（来源：OpenClaw 官方《Access groups》`docs.openclaw.ai/channels/access-groups` 7,337 B / `9a3118ae86c4`，2026-11-19 实拉）

- **（r965B-1）访问组只是"命名发送者清单"，它本身不授予任何东西**：在 `accessGroups` 定义一次，用 `accessGroup:<name>` 从各频道的 allowlist 引用；**一个组本身不授予任何权限——只有在某个 allowlist 字段引用它时才起作用**；安全注释原文：**访问组是 allowlist 别名，不是角色——它们不创建 owner、不批准配对请求、也不自带工具权限**。→ 判据：**把"名单复用"与"授权升级"分开**；组名一旦被当成角色，就会有人以为进了组就有了权。**提升层**：模型/工具。
- **（r965B-2）成员表按频道键存，`"*"` 是跨频道共享项，匹配走该频道的原生规则**：静态组 `type: "message.senders"`；**`members` 以消息频道 id 为键，另有 `"*"` 供每个引用该组的频道共享检查**；**条目用目标频道的常规 `allowFrom` 规则匹配**；**OpenClaw 不跨频道翻译发送者 ID**——同一个人有 Telegram id 和 Discord id，就必须在两个频道键下分别列出。→ 判据：**身份不自动跨界**；跨频道"同一个人"是业务判断，不是框架能推断的。**提升层**：工具/模型。
- **（r965B-3）组可出现在四类路径：DM 白名单 / 群白名单 / 房间级白名单 / 复用同一匹配规则的命令授权**：支持的路径为 **`channels.<…>.allowFrom`（DM）、`channels.<…>.groupAllowFrom`（群）、**使用同一发送者匹配规则的频道专属房间级名单**（如 Google Chat `groups.<…>.users`）、以及**复用消息频道白名单的命令授权路径**；**静态 `message.senders` 组与频道无关**，新频道只要走共享插件 SDK ingress helper 就自带支持，不需要自定义展开。→ 判据：**"能在 DM 用"不代表"能在群用"**；先确认这条授权路径接的是共享 helper。**提升层**：工具/工作流。
- **（r965B-4）引用了不存在的组等于没人被授权；`dmPolicy:"open"` 也不等于公开**：**缺失的组名不授予任何访问**——`allowFrom` 里有 `accessGroup:operators` 而 `accessGroups.operators` 不存在时，**该条目授权零人**；**`dmPolicy: "open"` 仍然要求有效 DM 白名单里有 `"*"`**——**引用一个访问组不等于公开访问**。→ 判据：**"配置看起来有" ≠ "授权真的在"**；空组是静默拒绝，不会报错。**提升层**：模型/工具。
- **（r965B-5）动态受众（`discord.channelAudience`）在授权时解析，解析失败即零授权**：`type: "discord.channelAudience"` 表示**"允许当前能看到该 guild 频道的 Discord DM 发送者"**——**OpenClaw 在授权时通过 Discord 解析发送者，并应用 Discord 的 `ViewChannel` 权限规则**；`membership` 可选、默认 `canViewChannel`。**失败行为**：**Discord 返回 `Missing Access`、发送者无法解析为 guild 成员、或频道属于另一个 guild 时，该访问组不授予任何访问**；运行前提是 **bot 能访问该 guild 与频道，且已开启 Server Members Intent**。→ 判据：**动态名单的默认失败方向必须是"拒绝"**；解析失败给通过，等于把外部权限系统变成后门。**提升层**：工具/模型。
- **（r965B-6）排障五问按"引用→类型→键→语法→外部权限"顺序，改完配置跑 doctor**：发送者本该匹配却被拦时：**① 确认 allowlist 字段里有精确的 `accessGroup:<name>` 引用 ② 确认 `accessGroups.<name>.type` 正确 ③ 确认发送者 id 列在匹配的频道键下、或在 `"*"` 下 ④ 确认条目用的是该频道的常规白名单语法 ⑤ 动态受众再确认 bot 能看到频道且开了 Server Members Intent**；**编辑访问控制配置后跑 `openclaw doctor`**——它会在运行时之前抓住多数非法白名单与策略组合。诊断接口：**`resolveAccessGroupAllowFromState` 报告 referenced / matched / missing / unsupported / failed 五类组状态**，只在兼容路径才用 `expandAllowFromWithAccessGroups` 展平成数组。→ 判据：**逐层收敛，而不是一把改配置**。**提升层**：工作流/工具。

## r967A · 沙箱治理六条：创建者角色要求不可绕过 · 按聊天豁免要 CAS · 换模式前先停运行 · 豁免随聊天持久但不继承分叉 · 按 profile 划隔离边界 · 目录发现分页且不回落宿主机（来源：OpenClaw 官方《Modes, scope, and backend》`docs.openclaw.ai/gateway/sandboxing/modes-scope-and-backend` 10,189 B / `256d466d1c93` +《What gets sandboxed》1,573 B / `705fa754c118`，2026-11-19 实拉）

- **（r967A-1）把某个命名角色的 `sandbox` 策略设为 `"required"`，该角色新建的会话无论 agent 模式如何都必须进沙箱，且这条要求对会话不可变**：原文：**给命名 operator 角色的 `sandbox` 策略设 `"required"`，该角色新建的会话就进沙箱，不管 agent mode 是什么**；**创建者要求对会话不可变**；**后端不可用时执行被阻断，提权执行或 Gateway/node 宿主覆盖都不能绕开它**；默认 `"inherit"` 保留原有 agent 模式行为。对照：**`mode: off` 只是关掉 agent 级沙箱，创建者角色要求沙箱的会话仍会跑在沙箱里**。→ 判据：**"全局关掉了"不等于"这个会话不设防"**；判断某会话是否隔离要看创建者角色，而不是只看全局 mode。**提升层**：模型/工作流。
- **（r967A-2）管理员可按单个聊天豁免沙箱，但必须带期望值做 CAS，且创建者要求永远优先**：**管理员可通过 `sessions.patch` 传 `sandboxMode: "off"` 让一个空闲聊天退出已配置的沙箱，不动 agent 或全局配置**；`sandboxMode: null` 清除该选择并恢复配置策略；**两种变更都要求 `operator.admin` 与对目标会话的既有访问权**；**创建者角色要求（`sandbox: "required"`）不可变且总是优先——即使管理员也不能把该会话豁免出去**；**竞态安全的更新要带 `expectedSessionId`、`expectedLifecycleRevision`、`expectedSandboxMode`（`null` 表示无覆盖）**，**期望值过期则拒绝变更，而不是改到已被替换的聊天或覆盖别人的选择**。→ 判据：**"能改"和"能安全地改"是两件事**；没有期望值的豁免是一个能把别人的会话改坏的写。**提升层**：工具/模型。
- **（r967A-3）改沙箱模式前必须先停掉活跃运行，Gateway 提交前会再查一次，绝不在运行中的 turn 底下换隔离层**：原文：**改沙箱模式前要停掉任何活跃运行；Gateway 在提交前再次检查，且绝不在运行中的 turn 之下改动containment**；**该选择随聊天跨重启与 reset 保留**；**新分叉的聊天不继承豁免**；**在同一聊天恢复检查点则保留它**；**清除覆盖不会删除沙箱容器、也不影响其他聊天**；**不支持该偏好的旧版本按已配置的沙箱策略执行**。→ 判据：**隔离层级是运行期不变量**；运行中改它等于让同一 turn 的前后步骤跑在两个不同世界。**提升层**：工作流/工具。
- **（r967A-4）`session` 作用域下 `/new` 与 `/reset` 只重置会话上下文，不销毁容器；要换容器得显式 `sandbox recreate`**：**普通 `session` 作用域里，`/new` 与 `/reset` 在同一 session key 下重置对话上下文——它们不移除已有容器或它的沙箱工作区**，**下一轮可以继续复用两者**；**要替换容器就用 `openclaw sandbox recreate --session "<key>"`（key 取自 `openclaw sandbox list`），宿主侧工作区文件保留**；**受管项目会话则在 reset 时退役其运行时**。→ 判据：**"重置对话"与"重置环境"是两个开关**；以为 reset 会清干净，就会把上一轮的残留带进新任务。**提升层**：工具/工作流。
- **（r967A-5）`required` 沙箱按 Gateway profile 划隔离边界：同一 profile 复用环境，不同访客各自独立**：**有可信 Gateway-profile 创建者的 required 沙箱，用该 profile 作为隔离边界**；**同一 agent 上不同 guest 得到各自独立的环境与工作区，不论配置的 scope 是什么**；**同一 profile 创建的会话复用其既有环境与工作区，即使 scope 配成 `session`，这种复用也不会重键那些路径**；**频道、未知及其他非 profile 创建者则按解析后的会话各自获得独立 required 沙箱**；**匹配的裸 ID 不能复用某 profile 的资源**；**required 沙箱与只读工作区上限始终生效，后端失败绝不回落到宿主执行**。→ 判据：**隔离单元的键是"身份"，不是"会话"**；拿会话 ID 当身份键，会让人与人之间串环境。**提升层**：模型/工具。
- **（r967A-6）目录发现不是"读文件系统"：`ls` 只返回整名并带游标分页，自定义后端没有该能力时直接隐藏 `ls`、不回落宿主**：**目录发现用 `ls` 且不授予 shell 执行**；**它返回完整的、JSON 引号包裹的文件名，并在还有下一页时给一个文件名游标**；**用同一目录与返回的 `after` 值续页**；**每页适配所选模型的工具结果预算，且不返回被截断的半截文件名**；**自定义后端可提供 `SandboxFsBridge.readDirectory({ filePath, cwd, signal })`，从它被允许的文件系统根返回 `{ name, isDirectory }` 条目**；**该方法对旧插件是可选的：缺失时 `ls` 被隐藏，OpenClaw 不会回落到读取宿主文件系统**。→ 判据：**"能列目录"必须由沙箱能力证明**；用宿主读来兜底，等于沙箱开了个后门。**提升层**：工具/模型。

## r967C · 配对准入六条：未知发送者先不给处理权 · 码有格式与时效且有排队上限 · 批准只给 DM 不给群 · CLI 与 UI 的 owner 引导不对称 · open 只能被显式 `*` 打开且配对不拓宽 · 状态落 SQLite 且旧文件要 doctor 导入（来源：OpenClaw 官方《Pairing》`docs.openclaw.ai/channels/pairing` 14,510 B / `446807508c7a`，2026-11-19 实拉）

- **（r967C-1）`dmPolicy: "pairing"` 下，未知发送者只拿到短码、消息在批准前根本不处理**：**配对是 OpenClaw 的显式访问批准步骤，用在两处：DM 配对（谁可以跟 bot 说话）与节点配对（哪些设备/节点可以加入 gateway 网络）**；**对实现了配对 API 的频道，DM 策略为 `pairing` 时，未知发送者拿到一个短码，且**在批准前其消息不被处理**。→ 判据：**"先不处理"是安全语义，不是延迟**；把未批准消息先读进上下文，等于提前把攻击面接了进来。**提升层**：模型/工具。
- **（r967C-2）配对码 8 位大写、排除 `0O1I`，1 小时过期；同一发送者约每小时才收一条；每账号最多 3 条待处理**：**配对码 8 个字符、全大写、不含歧义字符（`0O1I`）**；**1 小时后过期**；**bot 只在新请求被创建时发配对消息（对同一发送者大约每小时一次）**；**待处理的 DM 配对请求每个频道账号上限 3 条，多出来的被忽略，直到某条过期或被批准**。→ 判据：**防滥用要靠"发送侧节流 + 队列上限"两个数**；只限码的有效期，挡不住刷请求。**提升层**：工具/模型。
- **（r967C-3）批准只授予 DM 访问，不授予群访问；批准后的"通知失败/owner 设置失败"不改变已批准事实**：**批准只授予私信访问，不授予群访问**；审批对话框在支持时还提供**批准后通知请求者**、**同时把该发送者设为第一个命令 owner**（仅当尚无命令 owner 且你有管理员权限时显示）；**批准后 `DM access approved` 即确认访问已授予，即使通知请求者或设置命令 owner 失败**——**不要重复批准该请求**；**若命令 owner 未能设置，请管理员补设**；**选 Dismiss 只移除待处理请求而非永久拉黑，发送者之后还能再申请**。→ 判据：**"批准"的授权范围要写死**；把 DM 批准当成"这人可以进所有地方"是最常见的越权。**提升层**：模型/工作流。
- **（r967C-4）CLI 批准会自动引导首个命令 owner，Control UI 是显式勾选；手工加白名单不等于命令 owner**：**CLI 侧 `openclaw pairing approve <channel>`（可加 `--notify` 在同频道通知）**；**与 Control UI 的显式勾选框不同，CLI 在没有命令 owner 时会自动把 `commands.ownerAllowFrom` 引导出一个条目**（如 `telegram:123456789`），**给首次安装一个显式 owner 用于特权命令与 exec 审批**；**已有 owner 后，后续配对批准只授予 DM 访问、不再增加 owner**；**手工加进白名单的发送者不会自动成为命令 owner——若其无 owner 权限，owner-only 命令会回复确切的 `openclaw config set commands.ownerAllowFrom` 命令让人执行**；**也可以不走 DM 配对直接建 owner**：`openclaw channels add` 在无 owner 时单独提供 "Set up my operator account"，可对 DM 关闭的 Discord 等群频道生效；**owner 可用 `/update`、重启 Gateway、改配置、审批命令，但所有权不授予聊天访问，向导也从不自动提升聊天白名单或替换已有 owner**。→ 判据：**"能聊天"与"能管理"是两条独立授权**；CLI 的隐式引导与 UI 的显式勾选是两套默认值，评审时要看是哪条路径。**提升层**：工具/模型。
- **（r967C-5）`dmPolicy: "open"` 只有在生效白名单含 `*` 时才是真的公开；既有 `open` 配具体名单时，配对批准也不会拓宽它**：**`dmPolicy: "open"` 只有在生效 DM 白名单包含 `"*"` 时才是公开**；**公开开放的配置在设置与校验时都要求这个通配符**；**若既有状态是 `open` 配具体 `allowFrom` 条目，运行期仍只接纳那些发送者，且配对库里的批准不会拓宽 `open` 访问**。→ 判据：**"公开"是一个显式声明，不是策略名的默认解读**；名字叫 open 但名单具体，实际仍是白名单。**提升层**：模型/工具。
- **（r967C-6）配对状态是共享 SQLite 里的两张表、按频道+账号分键；旧 JSON 文件只在 `doctor --fix` 时导入并删除**：**对使用配对 API 的频道，状态存在共享 SQLite `~/.openclaw/state/openclaw.sqlite`：待处理请求在 `channel_pairing_requests`、已批准发送者在 `channel_pairing_allow_entries`**；**每条请求与已批准发送者都按频道与账号分键**；**使用配对 API 的频道只读当前 SQLite 行，不合并遗留文件**；**旧 gateway 曾把 `*-pairing.json` 与 `*-allowFrom.json` 写在 `~/.openclaw/credentials/` 下**；**`openclaw doctor --fix` 会把这些文件导入 SQLite 并在成功导入后删除源文件；正常 Gateway 启动则原样保留这些遗留文件**；**要把该 SQLite 库当作敏感数据，因为这些行决定谁能访问你的助手**。→ 判据：**"迁移"必须有单一写者**；新旧两套同时读，会出现批准了却被旧文件拒绝的鬼故事。**提升层**：工具/工作流。

## r969A2 · 信任边界六条：一 Gateway 一边界 · 会话工具默认全 Gateway 可达 · send-only 只是"请求权" · 群准入按成员而非频道类型 · 矩阵里的六种误读 · 能改 `~/.openclaw` 即信任操作者（来源：OpenClaw 官方《Security》`gateway/security` 14,456 B / `996758a2b5c8` +《Trust model》10,479 B / `7db123be60dc` +《Access control》7,419 B / `5d1ef84b85fe`，2026-11-19 实拉）

- **（r969A2-1）一个 Gateway 只支持一个信任边界：能给它发消息的人共享该 agent 的委托工具权限**：**支持：一个 gateway 一个信任边界——单一操作者，或互相信任的团队（最好每个边界一个 OS 用户/主机/VPS）**；**不支持：一个共享 gateway/agent 供互不信任或敌对用户使用；敌对用户隔离需要独立 gateway，理想情况是独立 OS 用户/主机**；**所有能给"启用工具的 agent"发消息的人共享该 agent 的委托工具权限**——对已互信的同事没问题，这正是敌对用户不能共用一个 agent 的原因；**能修改 gateway 主机状态/配置（`~/.openclaw`，含 `openclaw.json`）的人，按信任操作者对待**；**在一个 Gateway 内，已认证的操作者访问是受信控制面角色，不是按用户的租户角色；具名操作者角色约束每个同事连接能做什么，是协作护栏，不是租户隔离**。→ 判据：**"多租户"不是配置项，是部署拓扑**；在同一进程里靠角色名分隔敌对用户，等于没有分隔。**提升层**：安全边界/治理。
- **（r969A2-2）会话工具的默认射程是整个 Gateway：`tools.sessions.visibility=all` 且 `agentToAgent` 默认开启，非沙箱 agent 可读所有 agent 的转写**：**`tools.sessions.visibility` 默认 `all`，`tools.agentToAgent.enabled` 默认 `true`**——**任何启用工具且未沙箱化的 agent 可以列出、读取、搜索并给每个 agent 的会话发消息，包括其他用户的转写**；**沙箱会话默认被夹在自己的 spawn 树内，这限制了它作为调用者的射程，但不会让它的转写对未沙箱 agent 隐藏**；同一 Gateway 内要分信任层时：**把 `tools.sessions.visibility` 设为 `agent` 或 `self`（`tree` 仍允许请求者拥有的原生与 ACP 子代理跨 agent）**、**用 `tools.agentToAgent.allow` 限制配对**、或**设 `tools.agentToAgent.enabled: false`**。→ 判据：**"沙箱里跑"只约束它往外伸手，不约束别人往里看**；把这两件事当成一件，会造成"隔离了但转写泄漏"。**提升层**：安全边界/工具。
- **（r969A2-3）send-only 委托只授予"发消息+该轮回复"，不含历史/搜索/列表/状态/会话控制，也不保证对方不外泄**：**面向"只发不读"的委托，把窄可见性与 `agents.entries.<id>.tools.agentToAgent.send` 配对（目标 ID 或 `*` 模式）**；**该规则放行 `sessions_send` 与获授权那一轮的回复，不含历史、搜索、列表、状态、会话控制或其他隐藏状态监视**；**全局 agent 间限制与沙箱 spawn 会话夹持仍然生效**；**这是"允许请求一个高权限 agent 行动"，不是"保证它拒绝披露数据或执行不可信请求"**。→ 判据：**send-only 是请求权的收窄，不是数据流的收窄**；把"不能读"当成"不会说"，会在对方 agent 上留后门。**提升层**：安全边界/治理。
- **（r969A2-4）群准入按"成员是否可信"判，不按频道类型判；检查顺序是先群策略再点名，回复 bot 消息也不越过 `groupAllowFrom`**：**群组按成员判，不按频道类型判：成员可信的私密房间（团队/家人/朋友）用 `groupPolicy: "open"` 是正常部署；陌生人可加入或发言的房间要保留发送者白名单或点名门**；**`dmPolicy="open"` 按需要显式 opt-in 对待**；**检查顺序：先 `groupPolicy`/群白名单，再点名/回复激活**；**回复一条 bot 消息（隐式提及）不会绕过 `groupAllowFrom`**；**`channels.whatsapp.groups`/`telegram.groups`/`imessage.groups` 设了每群默认（如 `requireMention`）时，同时充当群白名单，要保留全允许得含 `"*"`**；**点名触发可用 `agents.entries.*.groupChat.mentionPatterns` 定制为自己 bot 的名字**。→ 判据：**"这是个群所以更危险"是错的判据**；危险的是"谁都能进"，与频道形态无关。**提升层**：安全边界/工作流。
- **（r969A2-5）信任边界矩阵的六种常见误读：认证不是逐帧签名 · sessionKey 不是权限令牌 · 注入不等于认证绕过 · 浏览器求值/TUI `!`/节点配对都是操作者能力**：**`gateway.auth`（token/password/trusted-proxy/device auth）认证的是 gateway API 的调用者，不需要每帧签名才算安全**；**`sessionKey` 是上下文/会话选择的路由键，不是用户认证边界**；**提示/内容护栏降低模型滥用风险，"单靠提示注入不能证明认证绕过"**；**浏览器 evaluate 是启用后的有意操作者能力，不是"任何 JS 求值原语都是漏洞"**；**本地 TUI 的 `!` shell 是操作者显式触发的本地执行，不是"远程注入"**；**节点配对与节点命令是配对设备上的操作者级远程执行**；**`gateway.nodes.pairing.autoApproveCidrs` 是需要显式开启的可信网络注册策略，`sshVerify` 是经操作者 SSH 的密钥校验注册——默认关闭的允许列表不是"自动配对漏洞"**；**`tools.sessions.visibility`/`tools.agentToAgent` 的默认全 Gateway 可达属于该信任模型，不是租户隔离缺陷**。→ 判据：**报漏洞前先问"这在单边界信任模型里是不是设计意图"**；把设计能力当漏洞，会淹没真正的越界。**提升层**：安全边界/治理。
- **（r969A2-6）默认面是收紧的：回环绑定、未知 DM 先给配对码、群默认白名单+点名门；例外只有容器镜像与少数工作区频道**：**常规主机安装下 Gateway 绑定回环；多数聊天频道对未知 DM 发送者回一个配对码而不处理消息；群访问默认在白名单后，通常还有点名门**；**例外是刻意且有文档的：容器镜像默认暴露绑定（须配认证，见 exposure runbook），ClickClack 这类工作区频道默认信任工作区成员**——每个频道页写明其确切默认；**一条命令即可知道是否漂移：`openclaw security audit`**；**改动远程访问、DM 策略、反向代理或公网暴露前，先走 exposure runbook 作为预检/回滚清单**。→ 判据：**"默认安全"要靠一条可执行的漂移检测来维持**，不是靠记忆默认值。**提升层**：工作流/工具。

## r970B · 技能加载与安装策略六条：加载优先级 · 符号链接收窄 · watcher 与 30 分钟兜底 · 密钥只进宿主轮 · 安装策略执行契约 · 发现条目有界归一（来源：OpenClaw 官方《Skills config》`docs.openclaw.ai/tools/skills-config` 19,699 B / `7a0a5e10ffc4`，2026-11-19 实拉）

- **（r970B-1）技能源有优先级：额外目录最低（低于 bundled 与插件技能），且可见性按 agent 白名单分两层**：**多数技能配置在 `~/.openclaw/openclaw.json` 的 `skills` 下；agent 专属可见性在 `agents.defaults.skills` 与 `agents.entries.*.skills`**；**`skills.load.extraDirs` 是额外扫描目录，优先级最低（低于 bundled 与插件技能），路径支持 `~` 展开**；**内置图像生成应走 `agents.defaults.mediaModels.image` 与核心 `image_generate` 工具，不要用 `skills.entries`——后者只给自定义或第三方技能工作流**。→ 判据：**同名技能冲突时按来源层级裁决，不按发现顺序**；把自定义目录当"覆盖层"会得到与预期相反的结果。**提升层**：工具/工作流。
- **（r970B-2）符号链接只放行到显式受信目标目录，清单必须窄：不能指 `~` 或整个项目目录**：**`skills.load.allowSymlinkTargets` 列出符号链接技能文件夹可以解析进的受信真实目标目录，即使符号链接本身位于配置根之外；用于有意为之的兄弟仓库布局（如 `…/skills/manager -> ~/path/to/skills`）；这个清单要保持窄——不要指向 `~` 或整个 projects 目录**。→ 判据：**允许链接的目标清单就是新增的读取边界**；写宽了等于把整个主目录纳入技能扫描面。**提升层**：安全治理/工具。
- **（r970B-3）watcher 默认开：文件系统事件触发发现 + 每 30 分钟安全重扫兜底；关掉后显式变更、配置变更与 Gateway 启动仍会立即重扫，已存在会话在下一轮用新快照**：**`skills.load.watch` 启用基于文件系统事件的自动发现，含分组根下的嵌套文件；每 30 分钟一次安全重扫以捕获漏掉的事件；设为 `false` 关闭自动观察；显式的 OpenClaw 技能变更、相关配置变更与 Gateway 启动仍会请求立即重扫；已有会话在下一轮 agent 轮次使用变更后的快照**。→ 判据：**事件驱动要有周期兜底**；只靠 inotify，网络盘/容器挂载下漏事件是常态。**提升层**：工具。
- **（r970B-4）技能密钥按条目注入，只在该 agent 轮的宿主进程内可见，不进沙箱**：**`skills.entries.<name>.apiKey` 用 `{ source: "env", provider: "default", id: "GEMINI_API_KEY" }` 绑定；密钥只在该 agent 轮注入宿主进程，不进入沙箱**；条目也可用 `env` 传字面量环境变量；`skills.entries.<name>.enabled` 控制启停。→ 判据：**"给技能配密钥"与"给沙箱配密钥"是两件事**；把密钥写进沙箱环境等于让被执行的脚本随手可读。**提升层**：安全治理/工具。
- **（r970B-5）安装策略是"落地后、安装前"的 operator 钩子：无 shell 执行、路径受信、stdin/stdout JSON 协议，任何畸形/超时/非零/缺 reason 都阻断**：**`security.installPolicy` 在 OpenClaw 已暂存来源材料之后、安装或更新继续之前运行；覆盖 ClawHub 技能、上传技能、Git/本地技能、技能依赖安装器与插件安装/更新来源**；**exec 契约：绝对路径的受信可执行文件、不经 shell 运行、路径先校验；有超时、无输出超时、输出字节上限、`passEnv` 命名变量白名单、`trustedDirs` 受信目录；命令与解释器脚本参数必须是直接普通文件、所有权受信、权限受限、父目录可验证；拒绝符号链接与不安全路径**；**策略从 stdin 收一个 JSON（`protocolVersion: 1`、`openclawVersion`、`targetType`、`targetName`、`sourcePath`、`sourcePathKind`、可选 `source`/`origin`/`request`），在 stdout 写一个 JSON 决定 `allow`/`warn`/`block`；`warn` 与 `block` 必须有非空 `reason`**；**`block`、非零退出、超时、无效 JSON、非对象响应、协议版本缺失或非法、决定缺失、`warn`/`block` 原因为空，一律阻断安装；策略启用但 `exec` 无效时安装被阻断；正常 Gateway 启动不执行安装策略；`--force` 不批准策略警告；批量更新按目标逐个应用，单个被阻断不影响其余目标**。→ 判据：**安装闸门的默认值是"阻断"不是"放行"**；把失败当可通过，等于给所有来源开后门。**提升层**：安全治理/工作流。
- **（r970B-6）发现条目的归一化有界：字段非空校验、100 条展示上限、100 条以上 warn 直接阻断、4,000 字符聚合通知超限也阻断**：**每条 finding 要求非空字符串 `ruleId` 与 `message`，`severity` 为 `info`/`warn`/`critical`；可选 `file` 与 `evidence` 必须非空字符串；有限的数字 `line` 向下取整并夹到 1 到 `Number.MAX_SAFE_INTEGER`；畸形 finding 被忽略、非法可选字段被省略、非数组 `findings` 视为缺失**；**面向 operator 的 reason 与 finding 文本各限 1,000 字符；OpenClaw 最多保留 100 条归一化 finding 用于展示；只有 `warn` 响应含超过 100 条有效 finding 时阻断安装且不可确认；`allow` 与 `block` 保留前 100 条；警告在提交前停止安装；一条 `warn` 审阅若其完整渲染通知（标题、目标、净化后的 reason 与 findings、恢复指引）超过 4,000 字符聚合展示上限，则阻断安装且不展示部分审阅；超预算的 `block` 仍以有界拒绝保持终止；`allow` 上的超预算 findings 以有界诊断输出汇总**。→ 判据：**安全输出必须有界，且"截断"不能变成"降级放行"**；展示不下就阻断，比只给半页审阅安全。**提升层**：安全治理/工具。

## r971C2 · 代码执行面治理六条：模型生成代码视为敌意 · 模块加载与递归 shell 拒绝 · 双别名必须一致 · 单元标题禁泄密与禁宣称成功 · 重启不重放未完成单元 · 受限后台运行仍按次授权（来源：OpenClaw 官方《Code Mode tool surface》`docs.openclaw.ai/tools/code-mode/tool-surface` 16,852 B / `64193fa507b3`，2026-11-19 实拉）

- **（r971C2-1）模型生成的输入代码必须当敌意代码对待——这是执行面的信任前提，不是可选谨慎**：**`exec` 的输入代码是模型生成的，必须被当作敌意代码对待**；**预期来宾 API 不暴露 Node 的文件系统、网络、进程、环境或模块加载 API；模块守卫与少量全局有助让单元聚焦工具编排，但它们不能让 `node:vm` 对敌意 JavaScript 变安全**。→ 判据：**"自己写的代码"也要按不可信输入处理**；信任模型输出＝把注入面直接接到宿主。**提升层**：治理/工具。
- **（r971C2-2）`exec` 明确拒绝模块加载与递归 shell：`import`/`require`/动态导入/模块加载模式一律拒；永不把常规 shell `exec` 实现递归暴露；TypeScript 注解与已退役字段也拒**：**`exec` 拒绝 `import`、`require`、动态导入与模块加载模式；`exec` 从不递归暴露常规 shell 的 `exec` 实现；写纯 JavaScript——TypeScript 注解、接口与其他 TS 专属语法不被接受；退役的 `language` 与 `typecheck` 字段以 `invalid_input` 拒绝**。→ 判据：**执行面要列"禁止项"而不是只列"允许项"**；只写能力边界，模型会自己找缺口。**提升层**：治理/工具。
- **（r971C2-3）`code` 与 `command` 是同一字段的两个别名：两者都非空时必须相同；空别名视为缺席；钩子或受信策略使其中一个失效（空或非字符串）时两个一起失效并阻断执行**：**`command` 被接受为 `exec` 的兼容别名，供钩子策略与受信重写使用；空白调用别名视为缺席；钩子或受信策略使某个已填别名失效（空白或非字符串）时会同时使两者失效，因此执行被阻断；两个别名都非空时其值必须一致**。→ 判据：**同一语义有两条入口就要有"一致性与联动失效"规则**；否则校验一条、执行另一条，就是绕过口。**提升层**：治理。
- **（r971C2-4）单元 `title` 的约束：可选、非空、≤120 字符、写目的（3–7 词）、不得宣称成功、不得含密钥；UI 在执行行展示**：**`title` 可选；提供时必须非空且最多 120 字符；用简短目的，通常 3–7 个词，如 "Inspect the dependency graph"；描述意图工作，不宣称成功，也不包含密钥；Control UI 在执行行显示该标题，省略时显示 "run JavaScript"；嵌套工具保留自己的摘要；`wait` 不需要标题，并以原单元的标题继续活动**。→ 判据：**给人看的标签也是泄露面**；标题里写"已成功"或贴 token，会同时误导审计与泄密。**提升层**：治理/工作流。
- **（r971C2-5）Gateway 重启会终结进程内的 Code Mode 续跑；恢复后的根会话先看转录与当前状态再起新单元，**不重建也不重放**未完成单元**：**Gateway 重启会结束进程内的 Code Mode 续跑；恢复后的根会话在运行新单元前检查转录与当前状态；它不重建或重放一个未完成的单元**；**`wait` 只在外面 Code Mode 结果为 `status: "waiting"` 时用其顶层 `runId` 调用；已完成单元可在 `value` 里返回带自己 `sessionId` 的后台 shell 操作，那个 `sessionId` 不是 Code Mode 运行 ID**。→ 判据：**崩溃恢复的默认是"重新判断"，不是"悄悄重跑"**；重放未完成代码会把副作用做两遍。**提升层**：工作流/治理。
- **（r971C2-6）受限的后台运行保留"已准入的目录描述"供提示复用，但执行权限仍逐次生效；受限的 Swarm 全局不会装进来宾**：**执行受限的后台运行保留已准入的目录描述供提示复用；它们的执行权限仍适用于每次调用；受限的 Swarm 全局不会安装到来宾里**。→ 判据：**"能看见描述"与"能调用"要分层**；把描述缓存当权限缓存，受限运行就绕过了限制。**提升层**：治理/工具。

## r972A2 · 会话身份与授权六条：`user` 只选已验证请求者 · 四个授权事实相互独立 · 来宾续跑不继承所有者 · `sessions_create` 绝不比创建轮更宽松 · 审计事实不冒充 `enforced` · 无链路发送者不借用他人权限（来源：OpenClaw 官方《Session tools》`docs.openclaw.ai/concepts/session-tool` 64,445 B / `78ce24c3e872`，2026-11-19 实拉）

- **（r972A2-1）八个会话工具接受可选 `user`＝"已准入参与者的已验证 `requester_profile.id`"；省略则用该执行最初的请求者（即使其后另一个人 steer 了本轮）；显式选择使用该参与者的权限，未知或已撤销者被拒**：**`sessions_list`、`sessions_history`、`sessions_search`、`session_status`、`sessions_send`、`sessions`、`sessions_create`、`sessions_spawn` 接受可选 `user`（已准入参与者的已验证 `requester_profile.id`）；省略则使用活跃执行最初的请求者，即使另一个人 steer 了本轮之后；显式选择使用该参与者的权限；未知或已撤销的参与者被拒绝**。→ 判据：**"谁在说话"与"用谁的权限"要分开选**；把 steer 者当成权限来源，是最常见的越权路径。**提升层**：治理/工具。
- **（r972A2-2）选择某人只表示"以他的权限执行"，不表示"他请求或批准过"：消息作者、执行权限、发起 agent、真实审批响应是四个独立事实**：**选择 Bob 并不确立 Bob 请求过或批准过该动作；消息作者、执行权限、发起 agent 与实际审批响应仍是相互独立的事实**；**子代理不继承父的参与者名册，原生委派保留最初请求者**。→ 判据：**审计里"谁批准"必须来自审批响应本身**；用"当前选中的用户"代替审批，等于伪造授权链。**提升层**：治理。
- **（r972A2-3）续跑保留"发起调用者"的权限：系统续跑（exec 完成、子代理交接、Goal 轮）沿用caller当前权限与策略；来宾续跑仍是来宾、绝不继承会话所有者特权；无归属宿主事件（重启恢复）用会话主体的当前权限**：**系统续跑，包括 exec 完成、子代理交接与 Goal 轮，保留发起调用者的当前权限与策略；来宾的续跑仍是那个来宾，绝不继承会话所有者的特权；无归属的宿主事件，包括重启恢复，使用会话主体的当前权限**。→ 判据：**续跑不是"重新以最高权限开始"**；把后台事件当新请求，权限会静默放大。**提升层**：治理/工作流。
- **（r972A2-4）效果前会再次校验访问；无人有权时必须由人恢复工作后再选用户；`sessions_create` 权限等同 `visible:true` 的 spawn，并继承该轮的沙箱要求、工具策略与权限模式——绝不比创建它的轮次更宽松**：**访问在产生效果前会再检查一次；当没有人有权限时，必须由人恢复该工作后才能选择用户；cron 保留其自身的权限规则**；**`sessions_create` 的权限与 `sessions_spawn` 加 `visible: true` 相同；任何能起可见 spawn 的轮次都能创建会话；新会话记录请求会话为其父；它继承该轮的沙箱要求、工具策略与权限模式，因此绝不比创建它的轮次更宽松；agent 目标、spawn 深度与子数上限遵循同一 `subagents` 准入规则**。→ 判据：**派生对象的默认是"继承且不放大"**；继承只写"策略"不写"沙箱"，就会造出更松的子会话。**提升层**：治理。
- **（r972A2-5）`sessions_create` 不是受监督运行：它不登记为受监督 run、不向调用者发完成事件，因此不要 yield 等它；创建成功但首轮启动失败时用 `runError` 报告且会话仍可用，重试创建前先检查该会话**：**与可见 spawn 不同，该会话不被登记为受监督运行**；**结果是新的 `sessionKey` 与 `sessionId`；`runStarted` 报告首轮是否启动；`runId` 可用时给出；若创建成功但启动失败，`runError` 报告失败且会话仍可用——重试创建前先检查该会话**。→ 判据：**"创建成功"与"开始工作"是两个状态**；把 runError 当创建失败去重试，会造出重复会话。**提升层**：工作流。
- **（r972A2-6）审计呈现的分寸：拒绝由与执行边界同一类型化可见性决策渲染；私有排队事实保留策略输入与"安装本地不透明目标引用"而非原始会话键；公开检查只显示通用的未验证 `decision.record`，不宣称可信理由或目标；成功的会话操作不因机制成功就标 `enforced`**：**会话访问拒绝由与执行边界相同的类型化可见性决策渲染；当某已准入运行开启执行审计收集时，一条私有排队事实保留已评估的策略输入与一个安装本地的不透明目标引用，而不是原始目标会话键；公开检查把该通用事实呈现为未验证的 `decision.record`，不宣称可信理由或目标显示**；**成功的会话操作不会仅因机制成功就被标为 `enforced`**。→ 判据：**审计要区分"发生了什么"与"被判定为合规"**；把成功当合规，等于自证清白。**提升层**：治理。
