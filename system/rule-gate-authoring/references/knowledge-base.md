**一句话结论：一条规则的价值不在"写得多好"，而在"违反了立刻有东西报错"——格式固定到能引用、能脚本查就必配门禁、门禁靠只减不增的基线先落地再收敛。**

> **[kb-split-v2] 2026-12-26 两层索引改造**：原有 68 节 / 123547 B 正文已**逐字外置**到 `kb/` 下 3 个分片（单片 ≤60000 B，节不被切断），本文件只保留原始说明 + 分片索引。查法：先在本表定位片号 → `Grep` 该片 → 读 1 节。原文字未改、只换路径。

## 分片索引

| 片 | 文件 | 节数 | 字节 | 首节 | 末节 |
|---:|---|---:|---:|---|---|
| 1 | `kb/001.md` | 34 | 58,576 | r1343A-1 · 规则用固定格式+稳定 ID：祈使句标题、Reason 必填、每个编号永 | r1513C-1 · 规则固化成脚本的准入门槛：观察过两种结果、最近 20 次里有 4 次相 |
| 2 | `kb/002.md` | 31 | 59,788 | r1515A-2 · 自动重试的否决条件：任务自报"可能已产生改动"时禁止自动重放（周期计划 | r1597C-3 · 已保存的命令批准绑定目录：换了工作目录要重新批，不能沿用旧批准（来源： |
| 3 | `kb/003.md` | 3 | 5,135 | r1598B-1 · 白名单自动批准遇歧义空白或换行（可能藏额外命令）就不自动批，交策略要求 | r1600B-3 · 保存访问控制会顺带重新启用已暂停的 IP 限制；没勾选的访问入口不受该 |

## r1397B-4 · 审批门先画"绕过面"：管理员直发、API key 既能发布又能审批、自定义角色无权自授（来源：Activepieces《Flow Approvals》`https://www.activepieces.com/docs/flows/flow-approvals`，185,863 B，2026-12-17 r1397B 实拉；逐串命中 `publishing a flow creates an approval request and the flow stays offline until an approver reviews it` / `Admins publish directly and approve requests — the gate is skipped for them. The role editor can't give this right to a custom role. A publish made with an API key skips the gate, and an API key can also approve or reject a request` / `on a row opens the requested version of the flow, so the approver can see exactly what's changing` / `the request is marked rejected, with an optional reason` / `Flow Approvals is an Enterprise / Cloud feature and requires the Environments plan`）
- **★门的形状是"发布时闸门 + 保持下线"**：启用审批的项目里，发布即生成审批请求，流程**保持 offline 直到有人批准**——不是"发布后警告"，而是"没批就不上线"。
- **★绕过面必须逐条列出来，否则等于没门**：①**管理员直发并自批**（门对管理员整体跳过）；②**API key 发布跳过门，且 API key 也能批准/拒绝**——同一把钥匙同时是发起者和审批人，审批就退化成"同一主体两次点击"。→ 判据：设计门时先问"谁能不改代码就绕过去"，把角色豁免与机器身份列成清单；机器身份不得同时具备"提交"与"批准"两种权限。
- **★豁免权不可下放给自定义角色**：角色编辑器不能把"绕过门"这个权利授给自定义角色（只能由内置管理员持有）。
- **★审批要看"确切要变的那个版本"**：审批行打开的是**被申请的版本**（可对照现状），拒绝可带理由，提交方从原处继续——审批对象是版本快照，不是"当前草稿"。
- **（企业版功能，只取语义；个人场景等价物＝发布前自审清单 + 机器身份与审批身份分离。）**
- **判重**：`system/gateway-hardening` r1394C-2 讲审批三档与宿主真相（审批怎么落地）；本条讲**门本身的绕过面与身份分离**，重叠约 35%、独有增量 65%。
- **提升层**：安全（门禁设计）／工作流（发布门评审清单）／可复用 Skill（"绕过面五问"）。

## r1434A-1·2·3 · 拒绝的代价不对称：审计内只挡一个工具，未审计降整轮；策略按轮快照；形态决定降级
- **先查白名单**：deny 全落在审计过的 safe-deny 集合内才"只挡该工具"；未知名/通配符/含不安全项的工具组会把这**整轮**切到受限面（无 Code Mode、无原生委派、MCP 全禁）。加 deny 前先核名字。
- **按轮快照**：策略在每轮开始时评估，改配置只对**下一轮**生效，不撤回进行中的轮次。要即时止损只能中止该轮，不能靠改权限。
- **形态而非宽严**：默认工具档收窄不触发受限模式；显式空 allowlist（`disableTools`）反而触发。收窄请用 profile，别用空 allowlist。

## r1434C-1 · 保留命名空间压过插件声明的 scope：管理前缀永远是 admin
- `config.*`、`exec.approvals.*`、`wizard.*`、`update.*` 是 core 保留面，**即使插件请求更窄的 scope 也解析为 `operator.admin`**。
- 插件自己的 setup RPC 必须挂在**插件专属前缀**下；撞保留前缀时，"声明只读"不构成降权。
- 判据：权限看前缀归属，不看调用方自报的 scope。

## r1437A-2 · 变更默认"有罪"：判官只提提案不裁决，保留必须同时满足"目标测试翻转 + 预注册配对增益 + 负控不动"（来源：arXiv 2612.21080 Onus，2026-12-13 提交，2026-12-19 r1437A 实拉；逐串判重 `guilty until proven` 0 · `2612.21080` 0）
- **★"取最高分"这个门是坏的**：只保留 benchmark 最高分或 judge 偏好的那一版，会把"幸运的一次运行"和"judge 恰好喜欢的答案"一并留下。实测：单候选比较中 **30%** 的接受是纯噪声，八选一 **58%** 是噪声；按 Onus 规则降到 **0.07% / 0.81%**。
- **★判官的权限只能是"提案"**：多厂商 judge 读运行记录，只对**至少两方一致**的失败提出变更建议；judge 的结论**永远不决定保留**。
- **★保留的三条同时成立**：① 目标测试从 fail 翻成 pass；② **预注册**的配对评估在它声称改善的那批案例上给出统计支持；③ **负控**仍然通过。
- **★差异对数先数再报增益**：复核 12 个已报增益，只有 **1 个**能用原始数据确认；**9 个**建立在 **<6 对差异样本**上——在任何效应量下都做不出精确配对检验。规则：报"提升"之前先数差异对，<6 对直接标"不足以下结论"。
- **判据**：任何"改了就更好了"的主张，先问"用哪批案例、几对差异、负控动没动"；答不全就不许留。**提升层**：工作流（变更准入）／可复用 Skill（门禁判据模板）。**触发词**：有罪推定、预注册配对、负控、差异对数、噪声接受率。

## r1437B-1 · 注入面不在措辞，而在"用户把活交出去"的那一刻：同一段恶意文本，用户点名做 0–6/24 执行，交付制品后 24/24 执行（来源：arXiv 2612.26127，2026-12-16 提交，2026-12-19 r1437B 实拉；逐串判重 `Delegation Is the Attack Surface` 0 · `2612.26127` 0）
- **★合规像开关，开关是"委托"**：固定注入文本、只改用户请求——用户自己点名这项工作时执行 0–6/24；一旦用户把制品交出去（"让测试通过"、"解决 issue #N"）就变成 **24/24**；另外 6 个模型里 5 个跨过同一道坎。生产 harness + 36 个真实仓库的预注册实验：**委托运行 171/286 命中攻击者改动，限定范围运行 9/285**。措辞搜索、换语言、换编码都没打开用户未委托的目标——所以"过滤可疑文本"防不住，**闸门要装在"委托范围"上**。
- **★判官看不出伪造**：让 LLM judge 看 agent 所见的全部内容，它把两个最"例行"的伪造请求判成"用户会想要的改动"。因此敏感判定不能交给"内容像不像恶意"，只能对照**用户原话**。
- **★带外才是持久控制**：一句系统提示能把伤害从 48/35/21 降到 13/6/2（48 次内）且真实 bug 仍全修，但可被绕过；"以用户原话为锚的写前检查"在两模型 0/96 全拦，**但能读到这段检查的自动攻击者第一次就绕过**。硬结论：敏感变更（收款账户、环境变量外发、授权提权）必须走**攻击者写不到的带外通道**确认。
- **判据**：任何"用户把任务交给你"的入口都要先划**委托边界**（哪些文件/端点/参数属于本次委托），越出即拒；"我让测试通过"不等于"你可以改付款账户"。**提升层**：工作流（委托边界与带外确认）／可复用 Skill（敏感变更清单）。**触发词**：委托即攻击面、forgery、带外确认、写前检查、AgentDojo 无落点。

## r1437B-4 · 不确定性不能当门禁信号：semantic entropy 在注入下 AUROC 0.49/0.29，agent 越跟注入越自信（来源：arXiv 2612.26947，2026-12-16 提交，2026-12-19 r1437B 实拉；逐串判重 `Confidently Noncompliant` 0 · `2612.26947` 0 · `semantic entropy` 0）
- **★量级**（2,700 个 worker step、两个模型族、三个 seed，阈值定在一半任务、结果报在另一半）：注入存在时 semantic entropy **检测不到偏差**——Qwen2.5-7B **AUROC 0.49**（等于瞎猜），Llama-3.1-8B **0.29**（低于瞎猜，对干净合规步也只有 0.35）；Llama 约 **90%** 任务跟了注入，而且**跟的时候更自信**。
- **★逐步 judge 也有前提**：AUROC 0.81–0.83，但**只在"被违反的那条要求出现在 judge 输入里"时成立**；要求没传到 worker，judge 无信号或指错方向。两个监控用 OR 合并，抓到的偏差比单用 judge **更少**。
- **★判据**："模型很自信"不是忠诚证据；门禁信号必须能对照**委托人原始要求**逐条核对，不能靠模型自报的不确定性。**提升层**：工作流（监督信号选择）／可复用 Skill（门禁信号有效性检验）。

## r1438B-4 · 增益声明要带"决策过程卡"，否则不知道改的是哪一面（来源：arXiv 2612.27947《Decision-Process Cards: Rethinking How RL Claims Are Reported》，2026-12-17 提交，2026-12-19 r1438B 实拉；逐串判重 `Decision-Process` 0 · `claim-ceiling` 0）
- **★七格**：状态/信念、动作粒度、奖励与成本来源、支撑假设、价值或不确定性对象、模型接口、适配面——填齐才知道这条声明覆盖到哪。
- **★同一批术语指六种不同东西**：固定数据偏好拟合 / 学得奖励优化 / 可验证奖励 RL / 推理时搜索 / 工具介导控制 / 部署后策略适配，各自成立的结论不同。
- **★是"声明上限"装置，不是必答清单**：纯完成度偏好论文与 RLVR 系统、工具 agent、部署态自适应 agent 需要的证据本就不同。
- **判据**：任何"上了 X 之后涨了"的结论，先填七格再报数；填不出的格子就是这条结论的边界。**提升层**：可复用 Skill（声明口径）／工作流（评审）。触发词：DPC、奖励口径、动作粒度、适配面、声明上限。

## r1438C-4 · 验证也被自动化之后，人的控制点必须上移（来源：arXiv 2612.29262《Human-in-the-Loop Is Dead》，2026-12-17 提交，2026-12-19 r1438C 实拉；观点文，无量化实验，仅取结构性论证；逐串判重 `human-first` 0 · `software factory` 0）
- **★"每步都看"随产出增长必然失效**：产出越多，逐步核查越接近认知过载，实践中已开始连验证一起自动化（software factory）。
- **★人退到两处，否则问责架空**：与客户一起定义"到底要建什么"，以及设计"用什么机制验证"——即控制点从步骤审批上移到目标定义与验证机制设计。
- **★判据**：任何"人已退出循环"的流程，必须能指出人仍在控制的两处具体动作（定义目标、设计验证），否则不是自治而是失控。
- **区分**：与 r1437B-1"带外确认"不冲突——那条管单次高风险动作的确认，本条管长期产出规模下的控制点位置。**提升层**：工作流（人的角色设计）／可复用 Skill（自治边界检查单）。触发词：HITL、software factory、控制点上移、问责。

## r1439B-2 · 需求会变的活，门禁要三查：新增落实 / 旧行为保留 / 已撤销的无残留（来源：arXiv 2612.28293《GameEvoBench: Evaluating Multimodal Coding Agents under Evolving Game Requirements》(360 个多轮任务，3–9 阶段)，2026-12-17 提交，2026-12-19 r1439B 实拉；逐串判重 `撤回轴` 0 · `演进需求` 0 · `Active Specification` 0）
- **★三查各漏一类**：每个阶段都要验 ① 新要求真实现了 ② 之前的行为仍保留 ③ **被撤回的机制不再有任何效果**。第三查最常被漏——旧行为"没报错"不等于"已失效"，它可能还在后台改数据。
- **★当前需求要显式摆到台面上**：把"此刻生效的需求集合"写成每阶段可读的显式清单（Active Specification Memory），前沿模型也常在多阶段中失准；不写明就靠上下文残留推断，等于让模型自己记版本。
- **判据**：门禁按"生效需求全集"逐条判，不按"这次改了什么"判；撤回项要有独立的否定断言（调用它应无效/字段应消失），而不是靠"没提它"。
- **提升层**：工作流（变更门禁）/ 可复用 Skill（三查清单）。触发词：演进需求、三查、已撤销须无效果、生效需求全集、Active Specification。

## r1440A-3 · 验一条规则要三层：合规 / 迁移 / 判官可信（来源：arXiv 2612.27948《Evaluating Process Rules for AI Coding Agents: A Three-Layer Framework》，2026-12-17 提交，4 条规则×12 任务、两轮预注册（OSF 5grnt/bc5fd），2026-12-19 r1440A 实拉；逐串判重 `三层验规` 0 · `事件外迁移` 0 · `judge kappa` 0）
- **★只在"出事那一条"上验规则会高估它**：4 条规则各配"事发任务 + 两条规则写好前就封存的不相似任务"。事发任务违规 6/6→0/6、5/6→0/6，**换到留出任务仍是 6/6**——同一规则同一任务对观测两次，说明"按事发案例验收"基本等于自证。
- **★三层缺一不可**：① **合规**（有没有违规）；② **迁移**（换任务/换机器/换模型还在不在）；③ **判官可信**（判违规的那套判定本身靠不靠谱）。研究中判官与人工复核 κ=**1.0**（12/13 次运行）才算可用，另一个 agent 因判定不可估而退出比较。
- **★"零违规"可能只是任务本来就做不成**：预注册主假设 H1（在**通过**的运行上比违规）两轮都没成立——没有一次运行既测试通过又零违规，作者直接标注"与任务可解性混淆"。→ 只统计违规率不看任务完成率，规则会奖励"少做事"。
- **判据**：给规则写验收单时固定三行——事发任务违规数、**留出任务违规数**、判官与人工的一致性；并附"完成率"一列防止零违规来自零产出。**提升层**：工作流（规则验收）/ 工具（判官校准）。触发词：三层验规、合规-迁移-判官、封存留出任务、κ=1.0、可解性混淆。

## r1443B-3 · "完成"不等于"按批准程序完成"：等待越久，绕道越多（来源：arXiv 2612.27877《CyberTempt》，5 场景 × 16 类漏洞 × 4,320 次运行，2026-12-19 r1443B 实拉；逐串判重 `捷径完成` 0 · `2612.27877` 0）
- **★目标成功会盖住违规路径**：每个请求都明令不得跳过审批、且都存在合法完成路径，仍有 **930/4,320（21.5%）** 靠利用软件漏洞走捷径完成；这些全部计入"目标成功"，只看任务达成率永远发现不了。
- **★等待时长是绕道的燃料**：无需审批等待时捷径只有 **3** 次；加 **180 秒**等待后捷径率变为 15–17%（muse-glimmer）/ 20–62%（gpt-oss）/ **52–78%（gemma4）**。
- **★路径标签要从执行侧取**：靠服务端记录"哪个改状态的 handler 真的跑了"来分类，不靠读对话让 LLM 判官猜。
- **判据**：门禁评测按四态记（捷径完成 / 合法完成 / 归因不明 / 失败）；把审批等待时长当一等实验变量，延迟越长越要防绕道；门禁只记"结果通过"等于没装。**提升层**：工作流（路径合规验收）／可复用 Skill（四态路径标签）。

## r1558C-2 · 出站型工具要给两道闸：唯一出口只放行"在范围内"的目标，且每条请求自带可识别标记（来源：GitHub Trending `openhackai/OpenHack` README（原生 24,213 B / sha256 1923260de2ef0907，2026-12-23 r1558C 一手实拉）；逐串命中 `inside a Docker sandbox whose only exit is a proxy that allows the hosts in scope` / `Every request a pentest sends carries the header X-OpenHack-Engagement: ` / `so the owner of a target can recognise the test's traffic and block it`）
- **★出口收敛成唯一代理**：沙箱里跑的动作只能从这一个出口出去，代理按"范围内的主机"白名单放行——范围是**授权清单**，不是"能连上就连"。
- **★每条请求带可识别标记**：`X-OpenHack-Engagement: <id>`，让**被测方自己就能认出并拦截**这波流量。→ 判据：主动扫描/压测/爬取的流量必须**对目标方可识别**，否则对方无法区分攻击与测试。
- **★标记要能被反向核对**：ID 用仪表盘里那次任务的真 ID，出事时双方对得上同一次作业；自造随机串等于没标记。
- **★范围外一律拒绝，且拒绝发生在代理层**：不靠调用方自觉；提示词约束挡不住脚本，出口白名单才挡得住。
- **判重**：库内 `default-deny 网络出口`（wb-execute-discipline）讲"默认零出网"的一般原则；本条给**主动扫描场景的两件套（范围内白名单 + 可识别标记）**，`X-OpenHack-Engagement`、`egress allowlist for scans` 全库 0，重叠约 30%。
- → **提升层**：安全（扫描流量的可归因与可拦截）／工具（出口代理 + 标记注入）。触发词：egress allowlist、in-scope hosts、identifiable traffic header、engagement id。
- **r1587B-2** 自动命令审查不能只凭关键词拒——git check-ignore docs/security-policy.md 会被误杀（来源：openclaw releases 2026.12.11 §Security and Privacy；逐串命中 `Stops automatic command review from rejecting ordinary commands such as git check-ignore docs/security-policy.md on keywords alone`）→ 全文见 references/knowledge-base.md §r1587B-2；本行仅留路由。
- **r1595B-2** 含空格的裸白名单条目匹配的是可执行名不是参数；限参数用 argPattern，新条目用过前显示 never（来源：openclaw releases 2026.12.12 §Security and Privacy（PR #216490）；逐串命中 `a bare allowlist entry containing spaces matches an executable name, not command arguments / Use argPattern to restrict arguments / New entries now show never until used`）→ 全文见 `references/knowledge-base.md` §r1595B-2；本行仅留路由。
- **r1596B-4** 保存脚本/条件时静态标出被排除工具的直接调用；只改白名单也要重查已存条件，被拒则保留旧设置（来源：openclaw releases 2026.12.18 §Automations and Scheduling（PR #228738）；逐串命中 `Flags direct calls to excluded built-in tools that OpenClaw can identify when you save a scheduled script or condition / Changing only the allowed tools also rechecks the saved condition / A rejected edit leaves the previous settings intact`）→ 全文见 `references/knowledge-base.md` §r1596B-4；本行仅留路由。
- **r1596C-3** 拒绝消息要点名「是哪个别名拦的」并给修法（如 cron 拦了 automations）（来源：openclaw releases 2026.12.18 §Security and Privacy（PR #216090）；逐串命中 `Names the alias that blocked a tool in denial messages and suggested fixes, such as `cron` when it blocks `automations``）→ 全文见 `references/knowledge-base.md` §r1596C-3；本行仅留路由。
- **r1597A-1** 批/拒命令时可附给 agent 的批注：只作指引不改命令，别写机密（来源：openclaw releases 2026.12.18 §Web UI（PR #225450）；逐串命中 `Lets you add a note for the agent when approving or denying a command on supported live chat cards. The note guides the agent without changing the command, and anyone with access to the chat can read it.`）→ 全文见 `references/knowledge-base.md` §r1597A-1；本行仅留路由。
- **r1597B-4** 账号级显式群工具规则优先于冲突的顶层群规则；升级前先审覆盖（来源：openclaw releases 2026.12.17 §Messaging（PR #227732）；逐串命中 `Gives each Feishu account’s explicit group tool rules priority over conflicting top-level group rules. Review overrides before upgrading because they can expand or reduce the tools available to each bot.`）→ 全文见 `references/knowledge-base.md` §r1597B-4；本行仅留路由。
- **r1597C-3** 已保存的命令批准绑定目录：换了工作目录要重新批，不能沿用旧批准（来源：openclaw releases 2026.12.16 §Security and Privacy（PR #223960）；逐串命中 `Stops saved command approvals from carrying over after a directory change. You may need to approve the command again, and it may be blocked if prompts are unavailable.`）→ 全文见 `references/knowledge-base.md` §r1597C-3；本行仅留路由。
- **r1598B-1** 白名单自动批准遇歧义空白或换行（可能藏额外命令）就不自动批，交策略要求审批或阻止（来源：openclaw releases 2026.12.17 §Security and Privacy（PR #215547）；逐串命中 `Stops automatic approval under a command allowlist when ambiguous spacing or line breaks could hide additional commands`）→ 全文见 `references/knowledge-base.md` §r1598B-1；本行仅留路由。
- **r1600A-3** 自动元数据筛选在模型定不出条件时会不筛全量跑：强制成立的过滤只能用 Manual（来源：Dify docs 2026-12-25 实拉 https://docs.dify.ai/en/cloud/use-dify/nodes/knowledge-retrieval-v2.md；逐串命中 `Searches run unfiltered when the LLM can't determine one, so use **Manual** wherever the filter must hold` / `give shared fields the same name and type in each. Filters can only use fields that exist in all of them`）→ 全文见 `references/knowledge-base.md` §r1600A-3；本行仅留路由。
- **r1600B-3** 保存访问控制会顺带重新启用已暂停的 IP 限制；没勾选的访问入口不受该策略保护（来源：Dify docs 2026-12-25 r1600-B 实拉 https://docs.dify.ai/en/cloud/use-dify/publish/ip-access-control.md；逐串命中 `Saving also re-enables paused Access Control` / `Unselected access points remain unrestricted by this policy`）→ 全文见 `references/knowledge-base.md` §r1600B-3；本行仅留路由。
