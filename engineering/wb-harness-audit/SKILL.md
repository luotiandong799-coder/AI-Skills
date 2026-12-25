---
name: wb-harness-audit
description: 对 Agent harness、技能库与工具面做可版本化体检：五维 readiness 评分、审计指纹、漂移检测与相似度匹配。适用：升级前后对比、决定 CLI 还是 MCP 或季度体检。不适用：单次任务报错排障（转 wb-debug-loop）或单技能写法评审（转 wb-skill-authoring）。
version: 1.28.2
agent_created: true
module: VI
modules: VI,KI
---

# wb-harness-audit（Agent 配置体检与漂移）

**核心判断：Agent 的能力不是“模型多强”，而是模型外面那层 harness 是否配齐、是否安全、是否在升级后悄悄变了。体检要产出可比较的数字与可追的指纹，不能只写一段“感觉还行”。**

来源：GitHub `ruvnet/ruflo`·`docs/metaharness-user-guide.md`（19,607B，2026-12-09 r1189A 本轮经 GitHub 连接器实拉；逐串命中 `5-dim readiness scorecard` / `harnessFit` / `compileConfidence` / `taskCoverage` / `toolSafety` / `memoryUsefulness` / `estCostPerRunUsd` / `recommendedMode` / `denormalized fingerprint: {score, genome}` / `structural distance` / `introduced, cleared` / `cosine over 9 numerics` / `categorical over 4 enums` / `jaccard over agent_topology`）。

## 一、五维 readiness：把“能不能用”拆成五个可打分维度
**做法**：每次体检给五项各打 0–100，再给出一个综合分；不要用一个总分掩盖短板。

- **harnessFit（综合就绪度）**：五项加权后的总判断，只作索引，不替代分项。
- **compileConfidence（可构建/可验证信号）**：这套配置能不能稳定跑起来、有没有测试或样例证明它跑通过。
- **taskCoverage（任务覆盖面）**：声明的角色/技能是否覆盖你真实会派给它的任务，而不是“装了很多但用不上”。
- **toolSafety（工具面安全姿态）**：工具权限是否最小、危险操作是否有审批、外部输入是否被隔离。
- **memoryUsefulness（记忆有用性）**：该记的是否记得住、该召回的是否召得回，而不是“有个向量库就算有记忆”。

同时记录两个决策字段：**estCostPerRunUsd**（跑一次的估算成本）与 **recommendedMode**（纯 CLI 够用，还是必须 CLI+MCP）。判据：**综合分高但 toolSafety 低，不能判“可上线”**；五项里任何一项低于自己的红线，先修该项再谈总分。提升层：工具（体检表）/ 工作流（升级前基线、升级后对照）。

## 二、审计记录要带指纹：没有指纹的“体检报告”无法比较
**做法**：把一次体检固化成一条记录，至少包含 `timestamp`、五项分数、`genome`（配置类型/拓扑/风险等级等分类字段）、以及一个由 `score + genome` 组成的 **fingerprint**。下一次体检用同一口径再生成一条。

比较两次记录时输出四件事：**worst 变化**（最严重项是否变差）、**per-component 状态**（每项升/降/持平）、**introduced**（新出现的问题）、**cleared**（已消失的问题），再加一个 **structural distance**（结构距离，0–1，越小越像）。

判据：**“这次感觉比上次好”不算回归结论**；没有指纹与结构距离，两次报告只是两段互不相干的文字。结构距离突然变小但 worst 变差，说明配置在向旧模板回退而不是改进。提升层：工作流（版本化体检）/ 工具（指纹与差异报告）。

## 三、相似度不是玄学：数值余弦 + 分类匹配 + 角色集合 Jaccard
**做法**：要判断两套 harness/技能库像不像，分三层算，再加权成 0–1 的总相似度：

- **cosine**：对 9 个数值维度（五项分数、风险分、成本等）做余弦，衡量“强弱形状”是否接近。
- **categorical**：对 4 个枚举字段（repo_type、recommendedMode、archetype、template）做逐项匹配，衡量“类型”是否同族。
- **jaccard**：对 `agent_topology` 里的角色集合做交集/并集，衡量“班底”是否重叠。

判据：**只看总分不看分项，会把“数值接近但角色完全不同”误判为同模板**；先看 jaccard，若角色集合几乎不重叠，总相似度高也不能直接套用对方模板。用途：新任务先找最接近的现有模板，低于阈值就自己起草，不要硬套。提升层：工具（相似度计算）/ 可复用 Skill（模板匹配与复用边界）。

## r1189C-1 · 全文已下沉至 references/knowledge-base.md
## r1189C-2 · 全文已下沉至 references/knowledge-base.md
## 与现有技能的分工
- `wb-agent-evaluation` 管“一次执行好不好”（trace、过程/结果评估、judge）；本条管“整套配置配得齐不齐、升级后有没有漂移”。
- `wb-skill-authoring` 管“单个技能写得对不对、触发准不准”；本条把技能库当作一个 harness 面来打分。
- `harness-decision-reuse` 管“同一决策复用与缓存正确性”；本条管“配置基线与变更检测”，两者可组合：体检指纹可作为决策复用的版本键。
- `system/skills-security-check` 管供应链与技能内容安全；本条的 toolSafety 只做配置面姿态分，不替代安全审查。

## r1190C-3 · 漂移检测按取证速度分三档：现查 ~26s、给 key ~1.8s、给基线文件 ~1.4s；相似度阈值与新严重度是两道正交闸（来源：`ruvnet/ruflo` `docs/metaharness-user-guide.md` 19,607B，2026-12-09 r1190C 独立实拉全文；逐串命中 `Slow | (none) | ~26 s | Interactive — let it discover the baseline` / `Fast | --baseline-key | ~1.8 s | When you already know the key` / `Fastest | --baseline-file | ~1.4 s | CI artifact pipelines` / `skips memory entirely` / `--alert-on-new-severity is orthogonal to --threshold` / `a CRITICAL finding triggers even if structural similarity stays above the threshold` / `Accepts memory keys OR direct file paths`）

- **★基线来源决定取证速度，三档不要混用**：不给参数时靠 `audit-list` 现场找最近记录，约 26 秒（交互式、不知道基线在哪时用）；已知 key 用 `--baseline-key`，约 1.8 秒；CI 直接给 `--baseline-file` 约 1.4 秒，且 `skips memory entirely`。判据：**“总是现查”会把 CI 拖慢一个数量级**——基线位置一旦确定，就应把它固化成 key 或文件。
- **★CI 要把基线当构建产物传，不要依赖记忆库**：原文将 `--baseline-file` 定位给 `CI artifact pipelines`——本次输出重定向到文件并上传（示例保留 90 天），下次下载上一轮产物后直接 diff；`audit-trend` 也 `Accepts memory keys OR direct file paths`。判据：**记忆库是交互便利，构建产物才是可复现证据**；用文件路径能让“这次 vs 上次”在干净 runner 上重现。
- **★相似度阈值与新严重度是两道正交闸，任一触发都要告警**：原文 `--alert-on-new-severity is orthogonal to --threshold`；`a CRITICAL finding triggers even if structural similarity stays above the threshold`。整体逻辑是“结构相似度跌破阈值 **OR** 新引入的发现达到严重度”。判据：**缓慢漂移和突然出现的致命项是两类回归**：只看相似度会放过一个分数没怎么变但新增 CRITICAL 的配置；只看严重度会放过整体结构悄悄退化。
- **★CI 里先 `--dry-run` 拿纯 JSON，再做文件对比**：`oia-audit` 并行跑五项子审计并默认持久化到 `metaharness-audit` 命名空间；`--dry-run` 跳过记忆往返，适合把 stdout 直接重定向成 JSON 产物。判据：**先把报告变成文件，再谈对比**；就地读写记忆库会让 CI 结果依赖 runner 的历史状态。
- **提升层**：工作流（三档取证与 CI 产物对比）/ 工具（基线 key/file 双入口、双闸告警）。

## r1199A-1 · 体检要分三个漂移面：指令过期（prompt-audit）、安装健康（doctor）、harness 代码按旧模型写死（harness-audit）；第三面输出的是 diff 不是自动改（来源：Anthropic 官方 `docs.claude.com/en/docs/claude-code/skills` 768,171B，2026-12-09 r1199A 本轮实拉；逐串命中 `Flag agent harness code written for older models` / `such as loop limits, subagents, or context management` / `and propose fixes as a diff` / `v2.1.335 or later` / `prompt-audit` `outdated or conflicting instructions` / `v2.1.283 or later`）

- **★三类漂移必须分开检，混在一起会漏掉最贵的一类**：`prompt-audit` 查的是 CLAUDE.md、技能与其他配置里“过期或互相冲突的指令”；`/doctor` 查安装与运行健康；`harness-audit` 查的是 **harness 代码本身按旧模型能力写死**——循环上限、子代理、上下文管理这些“当年为了补模型短板加的脚手架”，模型变强后反而成为约束。判据：**指令层、安装层、代码层各自会漂，体检清单必须三项齐全**；只跑前两项，升级后最常见的“旧脚手架拖慢新模型”永远发现不了。
- **★harness 漂移的修法是“给 diff”，不是“替你改”**：官方定义就是 flag + propose fixes as a diff。判据：**脚手架改动影响面大且需要人判断“这条限制还要不要”**，所以体检只出证据与补丁草案，应用与否由人决定；这与 `--json` 不得与 `--fix` 同用的原则一致——取证面与写面分离。
- **★版本门槛要写进体检前置**：`harness-audit` 需 v2.1.335+、`prompt-audit` 需 v2.1.283+；低于门槛不是“没发现问题”，而是“这项没跑”。判据：**体检报告必须区分 pass / fail / not-run**，不能把命令不存在当成通过。
- **提升层**：工作流（三面体检清单与升级前后对照）/ 可复用 Skill（新增体检项与版本前置）。

## r1199A-2 · 成本/延迟优化按“证据窗口 + 一次一变量”做：usage 看最近 7 天，cost-optimize 一次只改一个变量，能自己改的改、改不了的只给建议（来源：同上 Anthropic 官方页同轮实拉；逐串命中 `measured over the last 7 days` / `propose savings from options such as prompt caching, trimming unneeded input and output tokens, batch processing, effort, and model choice` / `one change at a time` / `Find where the time goes in existing Claude API code and propose changes` / `Claude proposes changes it can make itself and reports the rest as advice` / `requires v2.1.305 or later`）

- **★优化前先钉证据窗口：usage 只看最近 7 天**：`/doctor` 的 usage 检查以最近 7 天为口径，列出 `/usage` 建议的降耗项，并区分“Claude 自己能改的”和“只能给建议的”。判据：**没有时间窗的成本结论不可复现**——7 天滚动窗口既避开单日尖峰，也能在改完后用同一口径复测；报告要写明窗口，否则“省了 30%”无法验证。
- **★一次只改一个变量，否则省了多少归因不了**：`cost-optimize` 的候选面包括 prompt caching、裁掉多余输入/输出 token、batch processing、effort、model choice；官方要求 **one change at a time**。判据：**成本优化是多变量同时可动的场景，最容易被“全都调一遍”毁掉归因**；每轮只动一个，记录改动前后同一窗口的花费与质量，再决定下一个。
- **★先定位“时间去哪”，再谈延迟优化**：`latency-optimize` 的职责是 find where the time goes in existing API code，然后 propose changes；不是直接换更快的模型。判据：**延迟问题要先分排队、首 token、生成、网络四段**，否则会把“等待在队列”误判成“模型慢”，换模型也无效。
- **★建议与执行分两栏**：能自己改的直接改并留记录，不能改的只输出 advice。判据：**报告里每条优化项都要带“谁执行、执行了没有”**，否则建议栏会被当成已完成。
- **提升层**：工作流（7 天窗口基线 → 单变量改动 → 同窗口复测）/ 工具（cost/latency/usage 三命令分工）。

## r1251A-3 · （全文已下沉 references/knowledge-base.md 同名小节）
## r1251C-3 · 大任务启动前先出"预算书"与三道外部数据闸；没有沙箱就降级为待验证 · （全文已下沉 references/knowledge-base.md 同名小节，r1505C-3 正文预算下沉）

## r1272A-1 · 审计先行：审计行写不成，动作就不许发生（来源：GitHub `CopilotKit/OpenBot`·`README.md`，SHA `74f08c649b4b2023f010d906c2b8d910c7310316`，2026-12-12 r1272A 经 GitHub contents API 实拉；逐串命中 `The gateway is the only way in` / `writes the audit row, and only then calls the computer` / `There is no path that acts without the record existing first` / `every refusal carries the rule that caused it` / `resolves the target from a server-held snapshot`；全库 `审计先行` 0、`先落审计` 0、`audit row` 仅 3 处且均为“审批决策要留一行”用法）

- **★顺序不变量：解析目标 → 评估策略 → 写审计行 → 才执行**，原文一句写死「writes the audit row, and only then calls the computer. There is no path that acts without the record existing first」。→ 判据：**审计不是事后日志，是动作的前置条件**；落库失败或写不进去时动作必须不发生（否则“出事了但查不到”）。验收方式：把审计存储断开一次，动作应当被拦住而不是照跑并补日志。
- **★拒绝也必须留一行，且带“是哪条规则”**：原文「every refusal carries the rule that caused it」。→ 判据：只记“被拒绝”不记 rule id，事后无法区分“策略配错”和“真的拦住了攻击”；拒绝原因要机器可读（rule_id + 命中的字段值），不能只写一句人话。
- **★目标由服务端解析快照给出，不接受调用方直接给的目标串**：原文「resolves the target from a server-held snapshot」——检查用的与执行用的是**同一份解析结果**，避免“查的是 A、执行的是 B”。→ 判据：凡是“先校验 URL/路径/主机、再交给执行器”的链路，都要问一句**中间隔了几次重新解析**；隔一次就是一个 TOCTOU 窗口。
- **与既有条分工**：`HITL 审批门五要素` 里的 Audit row 管“人做了决定要留一行”；本条管**审计行是副作用的前置条件 + 拒绝带规则名 + 目标绑定服务端解析**，重叠约 40%，独有增量 >60%。
- **提升层**：工作流（执行顺序不变量）／工具（单入口网关）／可复用 Skill（拒绝记录字段 rule_id、检查与执行共用解析结果）。
- **触发词**：audit before act、no path acts without the record、refusal carries the rule、server-held snapshot、先记账后动手、单入口网关、审计写失败即不动作。

## r1272C-1 · 隔离默认安全：共享要显式承认、独立粒度到 Bot、网络面只回环加令牌（来源：GitHub `CopilotKit/OpenBot`·`README.md`，SHA `74f08c649b4b2023f010d906c2b8d910c7310316`，2026-12-12 r1272C 经 GitHub contents API 实拉；逐串命中 `sharedModeAcknowledged=true says you know it` / `a command one Bot runs can read another person's files` / `which gives each person a computer of their own and is more secure` / `Tick Isolated on a Bot to give it a container of its own` / `computers bind to 127.0.0.1 and require a per-container token`；全库 `sharedMode` 0、`独立容器` 1）

- **★共享模式不是“省事选项”，是要签字的风险**：原文先说清后果——`every Bot runs on one computer, and a command one Bot runs can read another person's files`，再要求 `openbot.computers.sharedModeAcknowledged=true says you know it` 才能开。→ 判据：**默认必须是独立容器（`each person a computer of their own`），共享要一个显式承认位**；没有承认位的“共享开关”等于把 PoC 配置带进生产。
- **★隔离粒度不止“用户”，还能细到“一个 Bot”**：`Tick Isolated on a Bot to give it a container of its own`。→ 判据：多 Bot 共用一个容器时，一个 Bot 写的文件另一个能读；**要隔离就在 Bot 级隔离**，别只按人分。
- **★更强的边界是换运行时，不是改配置**：`COMPUTER_RUNTIME=runsc` 在宿主支持时用 gVisor 跑容器。→ 判据：隔离强度分三层——宿主/容器/运行时；前两层靠编排，第三层才防内核面逃逸。
- **★网络面只回环 + 每容器令牌**：`computers bind to 127.0.0.1 and require a per-container token`。→ 判据：**“知道端口”不等于“能连上”**；给 AI 工作台做安全审时先问四件事：默认共享还是默认独立、共享有无显式承认、独立粒度到人还是到 Bot、服务面是否只绑回环并逐容器发令牌。
- **与既有条分工**：`wb-harness-audit` 已有 harness readiness 五维与“解析基准≠隔离边界”；本条管**隔离的默认值与承认位、隔离粒度、运行时强化、网络面**，重叠约 35%，独有增量 >55%。
- **提升层**：安全边界（隔离默认）／工具（运行时与令牌）／可复用 Skill（四问审清单）。
- **触发词**：sharedModeAcknowledged、每 Bot 独立容器、runsc、gVisor、127.0.0.1 + per-container token、共享模式、隔离四问。

## r1274A-1 · 基线复用：旧缺陷不进新门禁、增量只重审变更单元（来源：GitHub `cloudflare/security-audit-skill`·`README.md`，SHA `fb9ea87ae968976196ec24a0a4ac06a9f2eb2c2d`，2026-12-12 r1274A 经 GitHub contents API 实拉；逐串命中 `it does not report again a defect that the audit already listed in the files of the change, and it never blocks a merge on one` / `the unit review with --baseline and --stale-only` / `about 13% of the units and 16-20% of the tokens of a full audit` / `Start with a full audit: it writes the baseline` / `A finding that is still present keeps its id` / `--scope is not an incremental audit`；全库 `不再报告` 0、`基线复用` 1、`增量审计` 6） · （全文已下沉 references/knowledge-base.md 同名小节，r1448C 正文预算下沉）

## r1274C-2 · 承接上一轮审计结论的四条判定：旧 ref 不算证据、变了必须重验、rejected 不抑制覆盖、窄范围不得外推（来源：GitHub `cloudflare/security-audit-skill`·`skills/security-audit/SKILL.md`，SHA `89cb93dab31ea15a87e178056bfc1885b59272b6`，2026-12-12 r1274C 经 GitHub contents API 实拉；逐串命中 `A prior source ref alone is not evidence that a path is unchanged` / `only when its relevant source and conditions are unchanged and its evidence still meets the current contract` / `Do not put that record on the hunter exclusion list` / `A prior rejected record suppresses only the unchanged failed claim, not coverage of its unit` / `never an implied 'rest is fine'`；全库 `prior source ref` 0、`rest is fine` 0）

- **★“上次审过这个 commit”不等于“这段没变”**：`A prior source ref alone is not evidence that a path is unchanged`。→ 判据：**比当前源码，不比 ref 号**；同一 commit 下工作树改动、生成物、子模块都可能不同。
- **★承接要同时满足三条**：源码未变 + 条件未变（部署/依赖/配置）+ 证据仍过当前契约。→ 判据：**只满足两条就当“已验证”是最常见的假阴性来源**；证据契约升级过（比如新增了复现要求）就要重跑。
- **★变了的必须建“重验单元”，且不许进排除清单**：`Do not put that record on the hunter exclusion list`。→ 判据：**排除清单是省成本的工具，不是免死金牌**；把变了的旧结论挂上去，等于用旧结论挡住新缺陷。
- **★`rejected` 只压同一条失败声明，不压整个单元**：`suppresses only the unchanged failed claim, not coverage of its unit`。→ 判据：**“上次说不是漏洞”只对上次那份证据成立**；换了证据就要重新覆盖。
- **★快审/窄范围的结论不得外推**：`never an implied 'rest is fine'`。→ 判据：**报告必须写明“本次只看 X”**；把 quick 结果当全量结论，比不做还危险。
- **与既有条分工**：`wb-harness-audit` 的 r1274A-1 管**同仓库内的基线去重与增量范围**；本条管**跨轮承接的证据条件与抑制边界**，重叠约 40%，独有增量 >55%。
- **提升层**：工作流（跨轮审计）／可复用 Skill（承接四问：源码变没变、条件变没变、证据还过契约吗、范围外算不算没问题）。
- **触发词**：prior source ref、revalidation unit、hunter exclusion list、rejected 只压同一声明、rest is fine、窄范围外推。
## r1285A-2 · harness 选择是策略不是名字：auto 只在路由匹配时选中插件壳，前缀本身绝不选壳，明文 HTTP 一律拒（来源：OpenClaw `agent-runtime-architecture` 正文 40,283 字符，2026-12-13 r1285A 实拉；逐串命中 `A provider or model prefix alone never selects a harness` / `Unset or default resolves to auto` / `Plaintext official HTTP endpoints are rejected` / `Resource types not listed in a manifest fall back to discovery` / `The legacy alias pi normalizes to openclaw`）

- **★壳的选择有三档：显式 id、`auto`、以及按 provider/model 作用域的 `agentRuntime.id`**（model 项压 provider 项）。→ 判据：**没配就是 auto**，不要以为默认等于内置壳。
- **★`auto` 的判据是「这个壳支不支持当前 provider 路由」，不是模型名像谁**：`A provider or model prefix alone never selects a harness`。→ 判据：**按前缀猜壳会静默跑错壳**；要选壳就写显式 id。
- **★隐式选中只发生在窄口子**：OpenAI 只在「官方 https Responses / ChatGPT Responses 路由且无自写请求覆盖」时才可能走 codex；补全适配器、自定义端点、带自写请求行为的路由都留在内置壳；明文官方 http 端点直接拒。→ 判据：**自建端点/代理等于锁死内置壳**，别指望隐式切换。
- **★别名只是归一化，不改能力**：`pi` 归一到 `openclaw`，`codex-app-server` 归一到 `codex`。→ 判据：**旧配置里的别名不是另一个壳**，写它只是换了个名字。
- **★资源声明 manifest 优先、目录约定兜底**：`package.json` 的 `openclaw.{extensions,skills,prompts,themes}` 认路径或 glob；未列出的类型回退到 `extensions/ skills/ prompts/ themes/` 目录发现。→ 判据：**技能没被加载先看 manifest 与目录名两处**。
- **与既有条分工**：本技能既有条目管壳的探测与差异；本条管**选择策略与资源声明解析**，重叠约 25%，独有增量 >70%。→ **提升层**：模型（壳选择）／工具（运行时配置审计）／可复用 Skill（选壳判据表）。触发词：agentRuntime.id、auto harness、prefix never selects、plaintext endpoints rejected、manifest globs、alias normalize。

## r1286B-3 · （全文已下沉 references/knowledge-base.md 同名小节，r1533A 正文预算下沉）

## r1287B-2 · （全文已下沉 references/knowledge-base.md 同名小节，r1452 正文预算下沉）
## r1289C-2 · 首启即配置：env 是唯一真源，字段在 UI 里锁死且每次重启重放（来源：docs.n8n.io `changelog/readme.md` §Instance bootstrapping（2.19，2026-04-28），85,388 字符，2026-12-13 r1289C 实拉；逐串命中 `applied on first boot, with no manual UI interaction required` / `Fields managed this way are locked in the UI and re-applied on every restart` / `before any user logs in`；全库 `re-applied on every restart` 0 / `locked in the UI` 0）

- **★能被 env 配的东西要在"第一个用户登录前"就配好**：owner 账号、SSO（OIDC/SAML）、安全策略、日志外发目的地都在首启施加，无需人工点界面。→ 判据：**部署顺序决定了安全基线**——先让人登录再补策略，中间那段就是裸奔窗口；IaC 的正确姿势是把"策略"排在"开户"之前。
- **★被 env 管住的字段在 UI 里锁死**：`Fields managed this way are locked in the UI`。→ 判据：**"界面改不动"不是 bug 而是所有权声明**；这比"界面能改但重启被覆盖"友好得多——后者会让运维产生"我改过"的错觉。
- **★每次重启重放，不是只写一次**：`re-applied on every restart`。→ 判据：**它是"声明式收敛"而不是"初始化脚本"**——运行期被手工改过的值会在下次重启被拉回，所以排障时"重启后配置变了"要往 env 找，不要怀疑持久化坏了。
- **★收益是可复现的整机交付**：单个 Helm chart / compose 就能拉起"已配好 SSO 与安全策略"的实例。→ 判据：**"能起机"和"起机即合规"是两级目标**，后者才让环境重建真正可验证；把这条写进交付定义里，别停留在"我手动配过"。
- **与 `wb-execute-discipline` 本轮 r1289B-3（配置 API 全量替换、env 托管返回 409）分工**：那条管**写接口语义**；本条管**首启施加、UI 锁定、重启重放**，重叠约 25%、独有增量 >60%。→ **提升层**：工作流（环境重建的合规顺序）/ 工具（声明式配置的所有权）。触发词：instance bootstrapping、first boot、locked in the UI、re-applied on every restart、before any user logs in、Helm/compose 起机即合规。

## r1291B-1 · 修复器的边界纪律：只做声明过的有界动作，扫描不全标"不完整"而非失败，每个修复边界重核授权（来源：OpenClaw `cli/doctor` 正文 33,773 字符，2026-12-13 r1291B 重拉；逐串命中 `Doctor does not repack or prune` / `advisory, not a repair failure` / `rechecks the original requester's current owner permissions between repair steps` / `bounded failure history keeps the latest 256 sessions`；全库 `not repack or prune` 0 / `advisory, not a repair failure` 0 / `bounded failure history` 0）

- **★修复器只做它声明的那几件事**：`Doctor does not repack or prune`——浅克隆只补历史（`--fix` 拉全历史同时保留 `blob:none`），忙的克隆跳过、失败按克隆逐条报，绝不顺手"优化"。→ 判据：**"顺手把能优化的一起做"是修复器最坏的习惯**——一个只想补数据点的动作顺手重写了库，回滚就从"重跑一次"变成灾难。
- **★扫描不全 ≠ 检查失败**：`A bounded scan can be labeled incomplete; this is advisory, not a repair failure`。→ 判据：把"我没扫全"与"它坏了"分成两个状态报；混成一个，用户会拿"工具没覆盖到"当"系统有故障"，然后照着假故障去修。
- **★失败历史有界，且只有"真成功"才清警告**：`The bounded failure history keeps the latest 256 sessions across restarts; a successful refresh clears that session's warning. -fix does not clear a warning before the session has refreshed successfully`。→ 判据：**警告的清除条件要绑在成功证据上，不能绑在"我执行过修复"上**；历史要封顶（256 条），否则账本自己变成新的故障源。
- **★多步修复每个边界都重核授权**：`Doctor rechecks the original requester's current owner permissions between repair steps. Removing or replacing that owner prevents further changes`。→ 判据：长修复不是"开始时验一次权"，**每一步落地前都要问"我还有权吗"**；中途被撤权必须停，不能把开局那次校验当永久通行证。
- **★说不清就报 unknown，不假设兼容**：`If the service package cannot be identified, Doctor reports restart readiness as unknown instead of treating the plugin set as compatible`；老网关的"当前版本"与"重启后版本"分开报。→ 判据：**"我判断不了"是合法结论**；写成"应该没问题"就是把不确定性伪装成保证。
- **与 `r986A`（重启就绪三态）分工**：那条管三态判定本身；本条管**修复器的动作边界、警告清除条件与逐步重核权**，重叠约 25%、独有增量 >65%。
- **提升层**：工作流（修复器设计纪律）／工具（incomplete 状态位、有界失败账本）／可复用 Skill（修复器检查单：只做声明动作 / 不全就标不全 / 成功才清警 / 每步重核权）。触发词：does not repack or prune、advisory not a repair failure、bounded failure history、recheck between steps、unknown 而非 compatible。

## r1293A-1 · 只读诊断的三条契约：退出码别帮人下结论、快照复用别动现场、空间不够先说要多少（来源：OpenClaw `cli/doctor/lint` 正文 15,703 字符，2026-12-13 r1293A 实拉；逐串命中 `Doctor reports older OpenClaw API use once per plugin, not once per agent` / `An older shared-state schema produces a migration pending finding with openclaw doctor --fix guidance` / `reports the required and available bytes when the cache is too small` / `Preserve existing SQLite database, WAL, and shared-memory files, including their modification times`；全库 `once per plugin, not once per agent` 0 / `migration pending finding` 0）

- **★同一个诊断有两种退出语义，别混用**：裸 `doctor --json` 是**只读非交互**，产完报告**恒退出 0**，因为"输出格式不该改变 Doctor 的咨询式成功契约"，健康与否要读 payload 的 `ok`/`findings`；显式 `--lint` 才是**部署预检姿态**，按阈值给退出码。→ 判据：**机器可读输出用 0 退出 + 读字段，管道/闸门才用阈值退出码**；把两者混成一个，要么 CI 永远绿，要么人看报告时永远红。
- **★只读报告用一份共享快照，别碰现场**：普通读都复用同一份 private shared-state snapshot 与其 reader，**保留 live 数据库、WAL 与共享内存文件（连修改时间都不变）**；每份新报告重新取快照。→ 判据：**"看过"不等于"动过"**；诊断工具自己触发 WAL checkpoint，就等于把事故现场改写了。
- **★复制前先查空间，并把"要多少/有多少"报出来**：私有检查仍需要数据库、WAL 与回滚日志的空间，缓存不够时**直接给 required 与 available 字节**；这个预留即使文件系统支持 CoW 克隆也照算。→ 判据：**失败信息里带数字，人才知道是清一清还是换盘**；只报 "cache too small" 等于让人猜。
- **★旧 schema 只报"待迁移"，不顺手升级**：遇到更老的共享状态 schema，输出 `migration pending` 发现并指向 `doctor --fix`；**检查本身不升级**。→ 判据：**只读姿态要能证明自己只读**；诊断顺手迁移，会让人分不清"是问题还是我刚被改了"。
- **★同一问题按"插件"报一次，不按"每个 agent"报**：`once per plugin, not once per agent`；且该警告只描述**已安装的插件**，不代表有新版本可用。→ 判据：**去重维度要选"问题归属对象"**；按使用者展开，会让一个插件装十个 agent 时刷出十行同样的字。
- **★清理失败不许吞结果**：退役私有 reader/writer 失败时，**保留已完成的发现与检查计数**并把错误报出来，私有快照留在原地；更新器清理临时文件失败只记 warning。→ 判据：**"收尾失败"与"结论失败"分开计**；把前者当后者，会让人白跑一遍诊断。
- **与 `r1291B-1`（修复期的有界动作）分工**：那条管**修**的边界；本条管**读**的边界（退出码/快照/空间/迁移/去重），重叠约 20%、独有增量 >70%。
- **提升层**：工具（诊断 CLI 契约）／工作流（CI 闸门与人工报告分轨）／可复用 Skill（只读诊断检查单）。触发词：doctor --lint、--json、read-only、shared-state snapshot、migration pending、required and available bytes、once per plugin。

## r1294B-3 · 安全护栏要按"能不能真拦住"审计：危险命令清单、作用域选择、合并而非覆盖、管道验真（来源：GitHub `mattpocock/skills`·`skills/misc/git-guardrails-claude-code/SKILL.md`（SHA 58bcdd87），2026-12-13 r1294B 经 GitHub contents API 实拉；逐串命中 `block dangerous git commands (push, reset --hard, clean, branch -D, etc.) before they execute` / `When blocked, Claude sees a message telling it that it does not have authority to access these commands` / `install for this project only` / `merge the hook into the existing` / `Should exit with code 2 and print a BLOCKED message to stderr`；全库 `merge the hook into the existing` 0 / `it does not have authority` 0 / `git clean -fd` 0）

- **★护栏要能被"点名核对"，不能只说"配了防护"**：最小清单是 `git push`（含 `--force` 各变体）、`git reset --hard`、`git clean -f/-fd`、`git branch -D`、`git checkout .` / `git restore .`——这五类都是**不可逆或远程可见**的。→ 判据：**审计时逐条问"这条会不会被拦"，答不出就是没有护栏**。
- **★作用域先问，再落盘**：项目级 `.claude/settings.json` vs 全局 `~/.claude/settings.json`；脚本落到对应 `hooks/` 目录并 `chmod +x`。→ 判据：**作用域选错，护栏要么形同虚设、要么把别的项目也锁死**。
- **★写配置必须"合并"不能"覆盖"**：把 hook 并进既有 `hooks.PreToolUse` 数组，**不许整体覆盖**别的设置（覆盖会静默抹掉别人配的钩子）。→ 判据：**一次覆盖式写入，能悄悄废掉一整套既有治理**。
- **★验真方式：喂一条假命令，看退出码**：`echo '{"tool_input":{"command":"git push origin main"}}' | <script>`，**应当退出码 2 且 stderr 打印 BLOCKED**。→ 判据：**没跑过这条管道的护栏，只是配置文件里的一段文字**。
- **★拦截文案要说明"越权"而不是"出错了"**：被拦时明确告诉模型它**没有这些命令的权限**，否则模型会反复重试同一动作。→ 判据：**含糊的错误会诱发重试循环**。
- **与 `wb-harness-audit` 既有只读诊断三契约分工**：那些是"诊断脚本自身的行为契约"（`--json`/`--lint` 退出码等），本条补**被守护对象（危险操作）的清单与验真管道**，重叠约 35%、独有增量 >60%。
- **提升层**：工具／工作流（护栏审计步骤）／可复用 Skill（危险命令核对表 + 管道验真命令）。

## r1302B-1 · 主检验失败要写在“最优数字”同一段：替代方案“换了也不省钱”必须点名（来源：GitHub `garrytan/gstack`·`README.md`，SHA `12bdc2bb4fc865b0ee49cb368ed095fd77578d16`，2026-12-13 r1302B 实拉；逐串命中 `neither model met the no-worse bar` / `swapping saves no money` / `home-field bias` / `zeroed 36 of 180`；全库 `crossing zero` 0、`home-field` 0）

- **★先报主检验，再报“赢的那一栏”**：预注册主检验（对照=两次普通读 + 第二模型复审）未达 no-worse 门槛，README 把它写在同一条里，而不是只留 78.9% vs 42.2% 的对比。→ 判据：**主检验失败与最优数字同段出现**，否则读者只会记住赢的那栏。
- **★“加了东西却没更便宜”要明说**：`swapping saves no money`——面板相对替代方案没有价格优势时，不能只写“效果提升 2.4 倍成本”。→ 判据：**增益必须配“相对谁、贵多少”**。
- **★样本会被取数规则吃掉，要计入并报量**：`a frozen GitHub-fetch rule zeroed 36 of 180 Sol plain-read runs`。→ 判据：**分母要写“有效样本/计划样本”**；被规则清零的样本是偏差来源，不能静默剔除。
- **★自曝主场偏差**：42 个测试 bug 里 41 个来自自家过往 review（`home-field bias`），并明说裁判是模型互检而非人工。→ 判据：**样本来源同源就要标**，同源高分只能证明“对本仓有效”。
- **与既有“论证接地/预注册”条分工**：既有条管“结论要有证据、指标要预注册”；本条管**失败披露的位置与替代方案交代**，重叠约 35%、独有增量 >60%。→ **提升层**：工作流（评测披露格式）／可复用 Skill（披露清单）。触发词：no-worse bar、swapping saves no money、zeroed runs、home-field bias。

## r1302B-2 · 守卫类能力按“召回 + 误扰 + 分布 + 降级”四栏报，不报单一拦截率（来源：同上 `README.md`·destructive guard 段；逐串命中 `930 of 948` / `981 of 253,084` / `confirmation prompts become warnings` / `98% of the destructive calls came from Terminal-Bench 2`；全库 `无头模式` 0、`false-ask` 0）

- **★两栏一起报**：召回 930/948（98.1%，95% 区间 97.0–98.8）与误扰 981/253,084（0.39%）。→ 判据：**只报拦截率等于鼓励“全拦”**；护栏的价值在“拦得住且不烦人”。
- **★报分布**：98% 的破坏性样本来自 Terminal-Bench 容器运维，属特定分布。→ 判据：**换场景前先问“样本从哪来”**；容器里的 `rm -rf` 与用户桌面上的不是一类风险。
- **★无头/非交互下要报降级语义**：`in headless runs its confirmation prompts become warnings`，只有硬阻断仍然生效。→ 判据：**“会弹确认”在无头环境等于没拦**；护栏文档必须写“哪些模式下只剩告警”。
- **★探活式复核可复现**：回放 254,322 条真实命令而不是造样本，并单独出“计数修正”页。→ 判据：**计数类结论要能被第三方按同一批数据复算**。→ **提升层**：工具（护栏评测）／工作流（发布前护栏体检）。触发词：destructive guard、false-ask、headless warnings、replay 254k。

## r1302B-3 · 产出指标要拆“件数”与“体量”：3 倍 PR 数不等于 3 倍代码（来源：同上 `README.md`·Capy crews 段；逐串命中 `3x the PRs, not 3x the code` / `median PR shrank from 1,292 changed lines to 422`；全库 `拆小 PR` 0、`3x the PRs` 0）

- **★同一窗口前后对比要同时报中位体量**：197 PR vs 65 PR（3.0x），但中位改动 1,292→422 行。→ 判据：**件数上涨可能是拆分造成的**；不报体量就把“切得更碎”记成“产能提升”。
- **★对照要写清“变了什么”**：两个窗口都有 agent 写 PR（前 57/65），所以测的是“工作流变化”而非“有无 agent”。→ 判据：**A/B 之间只能有一个变量**，否则结论要降级为“相关”。
- **★收敛指标要单独给**：52 个 issue 由 PR 关闭、中位 2.4 天。→ 判据：**产出、体量、收敛三栏分报**，任何一栏都不能代表整体。→ **提升层**：工作流（多 agent 产能评估）／可复用 Skill（三栏报表）。触发词：3x PRs、median PR size、issues fixed median days。

## r1322C-3 · 发现面只读父目录、分支级失败隔离：看不见的会话不算“不存在”，容量观测也不预留槽位（来源：同上 `docs/subsystems/subagent.md`，SHA `01c5ca4a504fadf673dd3dddf9c90330d22b5552`，2026-12-14 r1322C 经 GitHub 工具实拉全文；逐串命中 `Entries follow parent event order without reading child logs or enumerating the Session corpus` / `recursively calls the same catalog reader in stable pre-order, preserving each parent's event order` / `An unreadable child catalog produces \`corrupt\` or \`unavailable\` and stops only that branch` / `Root read failures, missing services or projections, and cancellation reject the listing` / `repeated ids and cycles are skipped` / `Sessions absent from reachable catalogs are not discovered, including ordinary Session forks and any subagents below those forks` / `Observing it reserves no slots` / `running may exceed it after the limit is lowered` / `Occupied slots, including starting, resident, and stopping children; excludes the root`；全库 `listDescendants` 0 · `subagentCatalog` 0 · `稳定前序` 0 · `观测不预留` 0）

- **★枚举只读“父拥有的目录”，不读子日志、不扫会话全集**：每个父的 `subagentCatalog` 投影自带事件序，递归按**稳定前序**拼接；不打开子会话正文。→ 判据：**列一次子代理就扫全部会话日志 = 启动/列举成本随历史总量线性涨**。
- **★失败按分支隔离，根失败才整列失败**：某个子目录读不出来只给该分支 `corrupt`/`unavailable` 并停这一支；根目录读失败、服务缺失、取消才整体 reject。→ 判据：**一支坏了就整列报错 = 一个坏会话让整棵树都“不可见”**。
- **★“列不出来”不等于“不存在”**：不在可达目录里的会话不会被发现，**包括普通 Session fork 以及这些 fork 下面的子代理**；重复 id 与环跳过。→ 判据：**把列举结果当全集 = 漏掉的恰好是手动 fork 出来的那些**；审计报告要写清“本清单只覆盖目录可达部分”。
- **★容量是观测，不是预留**：`capacityOf` 只返回已占槽位（含 starting/resident/stopping，不含根）与上限，**观测本身不占槽**；上限被调低后 `running` 可以超过 `limit`。→ 判据：**看到有空位就直接并发起 N 个 = 超限；把 running>limit 判成 bug = 误报正常状态**。
- **★活动态不是完成态**：`running/inactive` 只描述当前活动，**不描述任务是否完成、也不保证下一条消息能送达**。→ 判据：**用 inactive 判“活干完了” = 把暂停当交付**。
- **分工**：r1315B-1 管投影是唯一读路径；本条管**树形发现面的覆盖边界与容量语义**，重叠约 20%。→ **提升层**：工具（按父目录递归 + 分支级诊断）／工作流（审计结论标注覆盖范围）／可复用 Skill（四问：读了谁、坏一支怎么办、漏了谁、空位能直接占吗）。触发词：parent-owned catalog、stable pre-order、branch-scoped diagnostics、not discovered ≠ absent、capacity observes only、running may exceed limit。

## r1334C-1 · 扩展面先分"加性"还是"覆盖"：五类基数、两条正交轴，single 永远不是列表（来源：deepseek-harness docs/subsystems/slots.md，SHA 5beafe07）

- **★每条槽声明同时钉两件事：基数与作用域**。基数五种：`single`（一个格子，按优先级只有一个赢家）、`list`（必带 `id`，按 `order` 再按注册序）、`keyed`（owner 派发 `entryKey` 选中）、`chain`（每项给纯 `select(owner)`，按优先级首个非空结果胜出）、`hoc`（层嵌套包裹，最低层在最外）；作用域三种：`root`、`session-maybe`（无 Provider 也可渲染）、`session`（必须有绑定）。
- **★加性扩展必须换新 id，只有"有意替换"才复用已占用的格子**：想加一条就声明新的 list/hoc `id` 或未占用的 keyed `key`；复用已存在的 shipped cell 就是替换它的呈现。**`single` 不能当加性列表用**——想加内容就声明子槽。
- **判据**：把 `single` 当"可以再塞几个" ⇒ 后来者静默顶掉前者；用复用 id 做"新增" ⇒ 审计里看到的是"扩展"，实际是覆盖。
- **提升层**：可复用 Skill（扩展面组合规则）／工作流（插件冲突排查）。

## r1334C-2 · 声明即授权：注册到未声明槽在激活期就失败，贡献随 owner 声明生命周期递归消失（来源：同上 slots.md，SHA 5beafe07）

- **★`SlotMap` 是编译期注册表，运行时声明是 owner 组件上的 `children` 条目**：一个条目三项效力——让子 key 生效、**授权那个父条目的 `renderSlot` 调用**、记录派发规格；**一个活条目独占一条声明**。
- **★两类结构性错误在激活期即报**：注册进未声明的槽、或声明一个已被别人拥有的子槽。→ 审计"某插件为什么没出现"，先查它的 key 有没有被任何 owner 声明，而不是查它是否注册成功。
- **★跨包贡献走 `ctx.slots.inject(key, callback)`**：回调按 owner 的声明生命周期运行，owner 卸载则其贡献连同它声明的子槽**递归消失**，owner 再挂载时**重跑**。所以"遗留条目/重复条目"要按生命周期归因，别按注册表快照判断。
- **判据**：把注册表快照当"当前 UI 全貌" ⇒ 卸载后的孤儿条目被当成仍在生效；不声明就直接 `renderSlot` ⇒ 调用无授权，运行到才炸。
- **提升层**：工具（声明-授权模型）／工作流（插件生命周期排查）。

## r1334C-3 · 故障归属按"层"与"供应方"两轴：崩掉的层只在本次挂载降级，被包裹内容抛的错不归任何层（来源：同上 slots.md，SHA 5beafe07）

- **★层崩溃的降级范围是"这一次挂载的余下时间"**：报错后回退到它自己的 `children`（含 outlet），**层仍保持注册**——同 key 的其他 occurrence 与后续重挂载照常再渲染它；不要据此判"该层已损坏并被移除"。
- **★被包裹内容抛出的错穿过所有层，且不归属任何层**：若某层把自己的 `children` 套进自建 error boundary，这个错会被当成该层的 wrapper 错误——**审计错误归属要看谁报的，而不是看栈最近的一层**。
- **★归因用两个标记轴，不用 DOM 深度**：`data-slot` 标"位置"，`data-plugin` 标"供应内容的包"；未知供应方与框架错误为 `""`，**无 `data-plugin` 的共享 outlet 不改变外层作用域**——这也正是 scoped styles 的边界规则。
- **判据**：按 DOM 层级归因样式/错误 ⇒ 嵌套 outlet 的 `display: contents` 让深度不可靠；把 `data-plugin=""` 当"没有供应方" ⇒ 分不清未知供应方与框架错误。
- **提升层**：工具（故障归属与作用域）／可复用 Skill（UI 审计两轴归因）。

## r1335A-1 · 扩展三层身份：插件稳定名、包不可变版、运行精确号；停运行保版本、删插件才清版本（来源：deepseek-harness docs/subsystems/extensions.md，SHA 5d5c4ccc）

- **★三个身份各管一段，混用就出事故**：`pluginId` 是**稳定身份**（同插件可不断追加新包）、`packageId` 是**不可变版本**（只能追加、不能就地改）、`pluginRunId` 是**一次激活的精确编号**。Host 方法调用必须同时带 `pluginId + pluginRunId` 才会被执行——**陈旧运行号的调用直接被拒**，这就是"页面刷新后旧回调还能调服务端"的堵口。
- **★`stop` 与 `undefine` 是两件事**：`stop` 停掉活动运行但**保留全部不可变包版本**（可随时回切旧版）；`undefine` 才是连插件身份、活动运行与所有包版本一起删。→ 审计"功能没了"，先区分是"停了运行"还是"删了插件"。
- **★面板手势也是正式入口**：`stopFromPanel`/`undefineFromPanel` 与模型驱动的同名动作同效，且都把状态变化排队进**模型下一步的上下文**——用户在界面上点了什么，模型下一轮就知道，不用等它自己发现。
- **判据**：拿"当前活跃版本"当"唯一版本" ⇒ 回切时发现旧版已被覆盖；只按插件名判活 ⇒ 同一插件的新旧两个运行同时被当成一个。
- **提升层**：工具（身份分层与陈旧调用拒绝）／工作流（扩展回滚与状态同步）／可复用 Skill（三号分工判据）。

## r1335A-2 · 授权按插件粒度、一次可覆盖后续版本；模型请求带号、用户手势不带号，共用一个结算口（来源：同上 extensions.md，SHA 5d5c4ccc）

- **★授权单位是插件，不是单个包**：带浏览器半包且未授权的激活**先挂起等一次决策**，不直接失败；批准时可声明 `approveFutureVersions`，**此后同插件的新版本不必逐版重批**——版本迭代频繁时，逐版授权是纯摩擦。
- **★两条来源同一结算**：模型发起的激活带 `requestId`（可被一次性 `resolveRequestRun` 结算），用户在面板直接点的传 `null`；浏览器端装载成功或失败后，用 `settleUserRun` 回填真实结果。→ 审计"为什么一直转圈"，先看有没有 `requestId` 悬着没被结算。
- **★源码只在授权范围内下发**：`getClientCode` 必须带**当前活动运行号**，取的是那一次已授权运行的源码，不是"这个插件的源码"。
- **判据**：把"批准一次"理解成"批准这一个版本" ⇒ 每次小改都要用户再点一遍；把源码按插件名取 ⇒ 拿到的可能是未授权的那一版。
- **提升层**：模型（授权粒度语义）／工作流（插件迭代免二次审批）／可复用 Skill（悬起请求排查判据）。

## r1335A-3 · 跨端查询先 fail-fast、只留首个失败诊断；应答不等于唤醒 Agent（来源：同上 extensions.md，SHA 5d5c4ccc）

- **★没有在线端就是快速失败，不是等到超时**：浏览器侧查询在网关无活连接时**立即失败**，并且**只保留第一个观测到的失败诊断**供超时归因——后续重复失败一律不再覆盖，避免"最后一条噪声把真因盖掉"。
- **★结算只认"成功且只结算一次"**：`resolveClientQuery` 只在**有效成功**时回 `accepted: true` 并结掉这条查询；失败应答返回 `accepted: false` 且仍只留首个诊断。重复应答、过期应答都不改变状态。
- **★应答一个查询，不等于把 Agent 叫起来**：浏览器回来交结果时"不结算、不恢复那个 Agent"——查询是被动数据回填，Agent 该睡还睡。→ 审计"Agent 被莫名唤醒"，先查是不是把查询应答当成了任务完成通知。
- **★Host 侧维护的是浏览器端目录的完整快照**：`syncClientManifest` 用**整份替换**，不是增量合并——任一端少报一个 provider，就等于那个 provider 在 Host 眼里不存在。
- **判据**：用最后一条错误当根因 ⇒ 真因被噪声顶掉；把"结果回来了"当"任务完成了" ⇒ 长任务被提前判结束。
- **提升层**：工具（跨端查询失败语义）／工作流（长任务唤醒条件）／可复用 Skill（诊断只留首个 + 应答≠唤醒）。

## r1336A-1 · 会话标题 latest-wins 且可溯源；用户改名即“钉住”，自动生成停摆（来源：deepseek-harness docs/subsystems/session-title.md，SHA 66f5ad3c）

- **★每条标题都带来源三态**：`fallback`（内置兜底）／`provider`（注册的异步生成器，可带 provider id 与 model 身份）／`user`（显式改名）。**`user` 是“钉住”语义**：改名会 supersede 在途的自动生成，此后新的用户消息不再调度生成——只有显式 `refresh` 才是“解除钉住”的主动动作。
- **★标题必须能回到输入**：`messageSeqs` 记录生成本标题所用的**确切人类消息 seq**；用户改名时该字段为空（没有推导来源）。→ 审计“这标题哪来的”，看 `messageSeqs` 就能定位到原始那几句话。
- **★加语义不等于改存储形态**：投影保持 version-1、只存标题字符串或 `null`，持久化的旧缓存行仍可读。
- **判据**：把“自动起标题”当可随时覆盖 ⇒ 用户改过的名字被下一次生成悄悄顶掉；改名后不记 `source` ⇒ 无法区分“模型起的”和“人改的”。
- **提升层**：模型（来源语义三态）／可复用 Skill（命名来源判据）／工作流（会话索引与记忆归档）。

## r1336A-2 · 标题 provider 是单槽：替换可在旧处置中途注册，旧 provider 迟到结果永不提交（来源：同上，SHA 66f5ad3c）

- **★`register` 只接受一个可选 provider**；disposal 会中止它的 pending 与 active 调用，disposer 要等活跃调用静默后才 settle。
- **★替换者可以在旧 provider 已开始处置之后注册，但旧 provider 的迟到结果永不 commit**——“新替旧”期间不会出现两个标题都写进日志。与 r1335C-1（引擎先钉住、迟到作废）同构，本条独有增量是**单槽注册 + 处置中可注册 + disposer 静默语义**（重叠约 45%）。
- **★每次 provider 调用前，服务先把“最新已接受标题（含刚刚兜底出来的那条）”快照给它**——provider 自己决定用不用，服务不替它决策。
- **判据**：以为注册是“多 provider 并存投票” ⇒ 第二个 provider 静默失败；不等旧调用静默就接线 ⇒ 旧结果与新结果打架。
- **提升层**：工具（单槽替换生命周期）／可复用 Skill（替换期迟到结果判据）。

## r1336A-3 · 辅助模型调用先记账后调用：请求在 dispatch 前落盘，生成失败也留完整可解释记录（来源：同上，SHA 66f5ad3c）

- **★`SessionTitleLlmRequestEventData` 在真正调用模型之前就写入**：完整复刻模型可见的 `system`、`messages`、`maxTokens`、解析后的 `reasoningEffort`、路由 `route`、provider 归属与来源消息 seq——**即使这次生成后来失败，记录也已存在**。
- **★辅助任务（起标题、摘要、分类、打标）与主请求走同一套审计口径**：小任务也留请求全貌，否则事后无法解释“为什么这个词被选进来”。
- **★新增字段一律可选**：老请求可省略 `reasoningEffort`，读取端必须容忍缺字段，不用默认值补写。
- **判据**：只记录成功调用 ⇒ 失败样本全丢，回归时无从对比；把辅助请求当“不值得记” ⇒ 长会话里最贵的隐性成本不可见。
- **提升层**：工具（请求前置记账）／工作流（辅助任务审计）／可复用 Skill（小任务同口径）。

## r1336A-4 · 模型只提案、服务做验收：排序校验、归一化、字节上限、来源追加全归服务（来源：同上，SHA 66f5ad3c）

- **★provider 只返回 `title` + `messageSeqs`（+可选 `model`）**；**验收归服务**：校验 seq 必须出自本次 request 的 messages 且按序、文本归一化、强制字节上限，然后才带来源 seq 与 source kind 追加日志。
- **★“没有”要能显式表达**：`rename` 归一化后为空 → `SessionTitleInvalidError`；`refresh` 在无合格文本时返回 `undefined`，而不是编一个出来。
- **判据**：让生成端自己截断/自净 ⇒ 不同 provider 各写一套规则，日志里出现无法比较的标题；把空串当合法结果 ⇒ 用户看到空标题。
- **提升层**：模型（提案-验收职责边界）／工作流（多 provider 一致性）。

## r1336B-1 · 能力面用封闭语义枚举，不向模型开协议逃生口；换 provider 不改问法（来源：deepseek-harness docs/subsystems/lsp.md，SHA 647fd292）

- **★四个语义查询是闭合联合**（定义／引用／实现／悬停）：加一个操作是**编译强制变更**，必须同时改 seam、provider 与工具三处——能力面用封闭枚举，不用可随意追加的开放字符串。
- **★seam 不暴露协议类型、进程/文档控制、通用 JSON-RPC 透传**：交给模型的是语义动词，不是通道。换 provider 不改模型问法。与既有“机制要留窄逃生口”（execution-discipline r991C-3 / planning-with-files）**不冲突**：那条讲可用性开关，本条讲**不把底层协议原样交付给模型**。
- **★形状不同就别塞进同一操作**：符号搜索、调用层级不是这里的操作，需要另一套 schema；把“再来一个查询”硬塞进同形接口，消费端只能靠字段猜分支。
- **判据**：给模型开放 JSON-RPC 透传 ⇒ 权限与审计同时失去抓手；把不同返回形状塞进同一 schema ⇒ 消费端被迫按字段猜测。
- **提升层**：模型（工具语义面）／工具（能力面封闭性）／可复用 Skill（是否开逃生口的判断）。

## r1336B-2 · 注册原子预留 id 与全部扩展，选择按次且顺序无关；语言号只同步不参与选择（来源：同上，SHA 647fd292）

- **★注册是全有或全无**：`registerProvider` 原子预留 provider id 与它的每个扩展；任一扩展冲突或非法 ⇒ **什么都不发布**并抛 `LspError`；disposer 同步释放全部预留。→ 半发布的 provider 最坏：选择时命中、查询时失败。
- **★选择按 query 进行、与注册顺序无关**：不命中就抛 `LSP_UNAVAILABLE`，不猜、不回落。
- **★`languageId` 只用于同步临时文档，不参与选择**：选择依据是扩展映射——“用于同步”与“用于判定”是两套用途，别让辅助字段变成路由键。
- **判据**：允许多个 provider 抢同一扩展并按注册先后决胜 ⇒ 后装插件静默顶掉前者；把派生字段当选择依据 ⇒ 换 provider 后行为漂移。
- **提升层**：工具（注册原子性）／工作流（插件冲突排查）。
## r1337A-2 · 沙箱结论拆成三个独立事实：模式／是否观测到拒绝／强制完整度——"跑通了"不等于"限制生效了"（来源：同上，SHA `7c02957e`）

- **★三件事实分开报**：`mode`（本次执行采用的文件效果模式）、`denied`（**程序失败文本匹配到后端诊断**，是观测不是执行证明，也不是完整拒绝记录）、`enforcement`（所选后端自报的强制完整度，全权访问时直接缺省）。三者独立于执行成败。
- **★成功结果不能证明限制被强制**（`a successful program does not by itself prove that every requested restriction was enforced`）：无强制能力的后端上，越权写文件会"成功"，此时只有"缺 `enforcement`"这一条线索。
- **★拒绝证据要写口径**：`denied` 由失败文本匹配得出，**既非强制证明也非完整清单**，不得拿去做合规断言；`denied=false` 只意味着"没匹配到"，不意味着"没发生越权"。
- **判据**：只看退出码 0 ⇒ 越权"成功"无人知；把 `denied=false` 当"未越权" ⇒ 漏报；把模式字段当强制保证 ⇒ 把配置读成事实。
- **提升层**：工具（安全治理口径）／工作流（沙箱结论复核）／可复用 Skill（"配置/观测/证明"三分写法）。

## r1337A-3 · 一个返回值两副面孔：机器数据无损直传，人读文本只在"值未被改动"时生效（来源：同上，SHA `7c02957e`）

- **★宿主可给绑定结果挂一段"供直接查看"的文本**（`new PtcInspectableValue(value, text)`）：**数据本身原样交给程序**，不下发描述符、不额外加可见属性——展示层不污染数据面。
- **★文本只在"直接 inspect 且值与初始快照一致"时使用**：拷贝、取字段、改过的结果、嵌套值**一律走普通格式化**；空文本则什么都不输出。→ 展示优化必须能被"值变没变"这一条判据否掉。
- **★该关联属于宿主进程**：不序列化进 Session 日志、不随值复制而传播——展示捷径不得进入持久层，也不得派生到副本上。
- **判据**：先格式化再改数据 ⇒ 人看到旧值、机器拿到新值；把展示文本写进日志/缓存 ⇒ 体积与真实性双输；让文本随副本漂移 ⇒ 同一个值两处显示不一致。
- **提升层**：工具（输出契约）／模型（可读呈现与无损数据分离）／可复用 Skill（"人读文本+机读数据"双通道写法）。

## r1337A-4 · 有状态执行按"对象身份"管生命周期：省略 owner 即一次性，release 由消费方在 owner 结束时 await，保留态永不落盘（来源：同上，SHA `7c02957e`）

- **★`stateOwner` 是进程内对象身份**：不同对象彼此隔离；**省略即一次性环境**；无状态 provider 忽略该字段；**保留态永不进入持久 Session 格式**。
- **★`release(owner)` 是契约不是建议**：消费方必须在 owner 结束时 await，清理失败的 reject 就是失败信号；`ptc-runtime/state-lost` **每个环境只发一次**（此前可用 → 永久关闭），用它做"该重建了"的唯一信号。
- **★环境初始化只准一次、且必须早于首次准入**：初始化失败 ⇒ **丢弃环境、不执行用户程序、不回滚外部副作用**（不假装事务）；其 disposer 幂等，**清理失败会阻塞后续准入直到重试成功**。
- **判据**：靠 GC/进程退出回收 ⇒ 长驻进程里残留态无限增长；初始化失败还继续跑 ⇒ 半初始化环境产出"看起来正常"的错结果；把保留态写进会话 ⇒ 换进程即丢、重放即错。
- **提升层**：工作流（长驻进程资源管理）／工具（生命周期与释放契约）／可复用 Skill（owner 作用域判据）。

## r1337B-2 · 先落"闸门"再叫停：准入按能力 seam 询问在跑什么，拒则一字不写；`stopActivity` 先写归档再发停止，停止失败不撤销归档（来源：同上，SHA `57edb7cb`）

- **★准入是"可组合询问"而不是包内枚举**：`workspace/session-activity` 是 waterfall，各 provider 把自家活跃项前插到 `next()` 结果；**任何非空结果 ⇒ 抛 `WorkspaceActiveSessionError` 且不写盘**。包本身不认识 agent/job/schedule 词汇——族键由各 provider 从自己的类型模块合并，本包**一个键都不声明**，没装 provider 的组合自由归档。
- **★顺序不可换**：`stopActivity` = **跳过检查 → 先写归档（durable）→ 再 dispatch `workspace/session-stop`**。因为 provider 的 `agent/pre-step` 读的正是这份归档集，"停止引发的唤醒"在发出时已被挡住。停止 provider reject 只记日志、**归档保留**；发起停止后**不等被停工作 settle**。
- **★批量归档要么全成要么不写**：`archiveAllSessions` 一次写、逐候选问、任一活跃就整体拒（`WorkspaceActiveSessionsError` 逐条带 activity），且**从不替调用方停**；删除工作区不改归档集，那些会话继续隐藏。
- **判据**：先停再写 ⇒ 停止期间的新一步照跑（闸门还没落）；把"已发停止请求"当"已停" ⇒ 归档后仍有活任务；在核心包里硬编码活动族 ⇒ 加一类任务就得改核心。
- **提升层**：工作流（安全停止顺序）／工具（准入 seam）／可复用 Skill（"闸门先于叫停"判据）。
## r1337C-5 · 热更新只对"能比对"的模块成立：比不了就降级为"必须重启"并写明原因，别假装热更成功（来源：同上，SHA `17ee5a2f`）

- **★reconcile 产物分三类报**：`warnings`（留在未激活的条目）、`pending`（文件变了但旧代码继续跑、只在重启后加载，带 `host-module`/`unmanaged-plugin`/`module-comparison` 三因）、`restartReason`（`module-comparison`：模块缓存或文件都比对不了，哪怕不知道 URL；`package-moved`：运行时解析发不出被移动的包）。
- **★"已生效"与"要重启"并列而不是同一个成功的措辞**：`applied` / `restart-required` / `overridden` / `failed`，各自独立于"磁盘已改"（`changed` 单独报）。
- **★`requiredIds` 把"本来就未激活"也报失败**：调用方点名要的条目，历史状态不能当借口。
- **判据**：只报"配置已保存" ⇒ 用户以为新代码在跑；把 `pending` 当 `applied` ⇒ 回归/评测测的是旧代码；不报 `restartReason` ⇒ 无法区分"不用重启"与"重启了才知道"。
- **提升层**：模型（状态诚实）／工具（重载结果分类）／工作流（升级验证）。

## r1337C-6 · 多步写按"先建后删、先撤权再删行"排序，任何一步被拒就整单不落；并发用修订号，对不上即冲突（来源：同上，SHA `17ee5a2f`）

- **★保存连接器的步骤顺序固定**：写行 → 存密钥 → **删不再被用的密钥**；编辑里去掉 OAuth ⇒ **先撤授权再改行**；删除 ⇒ **先删授权 → 删行与覆盖项 → 删它独占的密钥**。顺序的意义是**引用永不悬空**：任何中间态都能被下一步解释。
- **★第一步被拒即整单不写**（`a refused write stores nothing`）：不做"部分成功"，也不做"尽力删一半"。
- **★绝不删除别的行仍在用的引用**（不论那行是开还是关）；同前缀引用被别的行占用 ⇒ 直接拒绝保存。
- **★并发靠修订号**：调用带列表 `revision`，服务端发现行已变 ⇒ `connectors/conflict`；开关没生效（行没起来／被别的 patch 决定／需重启）也整体拒绝（`connectors/refused`）。
- **判据**：先删后建 ⇒ 中途崩了引用悬空、配置指向不存在的密钥；删共享引用 ⇒ 关着的行再打开就坏；无修订号 ⇒ 两人同时编辑互相覆盖。
- **提升层**：工作流（多步写顺序）／工具（引用与并发）／可复用 Skill（"先建后删 + 整单原子"）。

## r1338A-1 · 外发结果不是一个布尔值：confirmed／failed／partial／uncertain 各有独立判据，重放按 operationId 回执、同 id 异内容即冲突（来源：deepseek-harness `docs/subsystems/im.md`，SHA `d1f4d318dd94`，2026-12-15 r1338A 经 GitHub 工具实拉；逐串命中 `A confirmed result has a durable platform receipt` / `failed means the platform rejected the request before publishing anything` / `partial means only some parts of a multi-part message were published` / `A transport error, timeout, or cancellation after dispatch, or a stored operation with no recorded outcome, returns uncertain` / `callers must inspect the chat before sending the same content again` / `Replaying an operationId returns the recorded receipt without resending, while reusing an operationId with different content throws a conflict error` / `The service never resends an uncertain operation automatically`）

- **★四态按"证据停在哪一步"分，不是按"成没成"分**：有平台持久回执=`confirmed`；平台在发布前就拒=`failed`（等于一个字节都没出去）；多段消息只发出一部分=`partial`（不能读成成功，也不能读成全失败，要按段对账）；已派发之后的传输错误／超时／取消／有记录但无结果=`uncertain`。
- **★`uncertain` 只能靠"再查一次"收敛，不能靠重发**：服务**永不自动重发** uncertain，调用方必须先看目标聊天再决定；与 ei-reliability「缺回执等于状态未知、重复扣款都出在这里」互补——那边定**性质**（别把未知当失败），本条定**处置顺序**（先查后发、查不清就不发）。
- **★重放语义钉在 `operationId` 上**：同 id 重放=取回已记回执、绝不重发；同 id 换内容=直接抛 `conflict`（不是覆盖也不是忽略）。判据：把 `operationId` 当"同一聊天的任意内容"复用，幂等就退化成静默丢消息或重复发。
- **★`partial` 要带段级账**：多段发送的结果里要有段数、已发段、失败段；只回一个 bool 的事实上把 partial 折叠成了"成功"。
- 分工：本条管**出站动作**的结果分类与幂等键；入站媒体闸门见 A-2、跨重启投递去重见 A-3。
- **提升层**：工具（外发动作的结果分类与幂等键）／工作流（失败后的处置顺序）／可复用 Skill（"未知态先核实再动手"）。

## r1338A-2 · 接收与发送用两套方向不同的媒体策略：入站按"不可信写者"在 I/O 之前筛、拒绝表达成"跳过项"；出站只按 URL 命名、不设地址策略（来源：同上，SHA `d1f4d318dd94`；逐串命中 `ImMediaStore refuses a source before any I/O unless media.source accepts it` / `A file: element, and an http(s) element whose host is or resolves to a loopback, private, link-local or multicast address, reach the model as a skipped item instead of a download` / `inline data:/base64: sources always pass` / `a satori: resource passes only under the route of the bot that received the message, because the adapter downloads it with that application's credentials` / `asks the transport for no redirect (a 3xx is skipped, not followed)` / `the whole download, body included, ends at that deadline` / 出站侧 `applies neither a scheme nor an address policy`）

- **★方向不对称是有理由的，不是双标**：入站的字节由**聊天成员**写、会话只读（写者不可信）；出站的字节是**自己的会话**主动发的。所以出站只按 URL 命名媒体（`data:`/`base64:` 内联解码、`satori:` 走核心内建处理、`file:`/`http(s)` 变成读本机或发请求）而**不加 scheme／地址策略**；入站则必须先过源白名单。
- **★拒绝的时间点在 I/O 之前**：源不被 `media.source` 接受就拒，连一次网络或磁盘动作都不发——"先判身份再碰字节"，不是先下载再判断。
- **★拒绝的表达是"跳过项"不是"失败"**：`file:` 元素、以及主机解析到 loopback／private／link-local／multicast 的 `http(s)`，以 skipped item 交给模型（模型知道有这么个东西但没有内容）；`data:`/`base64:` 总是通过；`satori:` 只在本 bot 路由下通过（适配器用的是那个应用的凭据）。
- **★取数纪律**：不跟随 3xx（3xx 即跳过，不改道）／解析不出主机就在 `media.timeoutMs` 内拒／整个下载含 body 到 deadline 为止。
- **★诚实边界**：地址规则只分类"这一次 lookup 的结果"，并不把连接钉在那个地址上；名字在解析与连接之间换答案（DNS rebinding）不在覆盖内——要覆盖必须"解析后绑定连接"（见 si-safety 的多层验证流）。
- **提升层**：模型（能力面与不可信输入的处置）／工具（媒体代理实现）／可复用 Skill（"先判身份再碰字节 + 拒绝要有表达"）。

## r1338A-3 · 投递先查日志再标记：去重键是"派生的落地 id"，reset 走持久回执 + 期望代双保险（来源：同上，SHA `d1f4d318dd94`；逐串命中 `Before marking a delivery intent admitted, the session host checks the target session's log for an existing inbox insertion with the derived message id, preventing duplicate insertions across restarts` / `ImResetOptions ... durable receipt operationId and optimistic expectedGeneration guard` / `Event deduplication records, reset receipts, and command receipts expire after their configured retentionMs` / 五个存储域 `im_messages` / `im_sessions` / `im_receipts`）

- **★去重键是"派生出的落地 id"**：host 从稳定的 delivery id 派生插入用的 message id，**标记 admitted 之前**先查目标 session 日志里有没有这条 id——重启后同一意图重放不会插第二条。判据：用内容哈希或时间戳当去重键，都会在"同文两次合法发送"或"时钟回拨"上出错。
- **★reset 两个守卫各管一段**：`operationId` 保证回执可重放（同一次重置不重复执行）；`expectedGeneration` 保证"我重置的是我看到的那一代"，代已变说明别人先重置 ⇒ 冲突，不覆盖。
- **★保留期是配置项，不是永久**：事件去重记录、reset 回执、命令回执按 `retentionMs` 过期；过期后同 id 再来会被当新事件——窗口要按"最长可能的重启／重放延迟"设，不能按"一次任务时长"设。
- **提升层**：工作流（重启后的重复投递防护）／工具（幂等键与乐观并发）／可复用 Skill（"先查再写"）。

## r1338B-1 · 授权决议要前移到"参数校验后、lookup 解析前"，且覆盖完整性由读者集合决定——读者漏掉的资源永不检查（来源：deepseek-harness `docs/subsystems/typert.md`，SHA `52910f8d5ecf`，2026-12-15 r1338B 经 GitHub 工具实拉；逐串命中 `the Gateway resolves its resources and asks ctx.remoteAccess.decide() after argument validation and before any lookup or Context resolution` / `Identities are wire values, read before any lookup resolves or validates them` / `The readers and these defaults together must name every resource the method accesses: access control never checks a resource they omit` / `A call that carries no identity touches global` / `invalidate()` 后重新推送快照）

- **★顺序即安全**：非 owner 调用的判定点钉在**参数校验之后、lookup／Context 解析之前**。先解析就等于"用未授权的请求触发副作用（读外部对象、取凭据、建连接）再决定放不放"。
- **★资源身份读的是 wire 值**：`RemoteAccessResource.id` 在 lookup 解析与校验之前就被读走——否则"校验通过的那个对象"和"被授权的那个对象"可以是两个。
- **★覆盖完整性没有兜底，只有读者清单**：某方法访问的资源若没有 reader／默认解析器命名，访问控制**永远不检查它**（不是拒绝，是静默跳过）；解析器抛错、返回数组、字段是数组 → 直接拒；不带身份 → 归内置 `global`。
- **★拒绝理由要能定位到第一个说不的条件**：`deny/no-allow` 有策略缺失、某资源上第一条拒绝条件的理由、`explain()` 三级来源；策略／条件自身抛错 → `policy-failed`，且**每策略只记一次日志直到 `invalidate()`**——否则一次配置漂移会把日志刷满。
- **提升层**：工具（访问控制点位置与覆盖判据）／工作流（拒绝理由分级）／可复用 Skill（"先判权再解析"）。

## r1338B-2 · 声明先于实现：provider 卸载后保留 wire 声明，弱解析仍按原契约拒绝而不是把 wire 值当普通对象收下（来源：同上，SHA `52910f8d5ecf`；逐串命中 `The registry retains a lookup's wire declaration after its resolver unloads` / `SRC discovery therefore continues to classify the parameter as a lookup and fails unavailable instead of accepting the wire value as an ordinary business object` / `TypertLookupDefinition` 的 `parameter` / `wire` / `hostTypeSymbol` / `wireTypeSymbol`）

- **★能力消失要表现为"不可用"，不能表现为"降级可用"**：lookup 的解析器卸载后，注册表保留它的 wire 声明；连宽松（SRC）解析路径也继续把它判成 lookup 并报 unavailable，而不是把 wire 上的 JSON 当业务对象直接接受。
- **★声明与实现分开存**：`TypertLookupDefinition` 只存 key／源参数名／wire 字段／两侧类型符号——它的用途是"让分类可继续"，不是"让行为可继续"。判据：把声明随实现一起删，卸载后同一个调用会静默换语义（最坏是安全边界被绕过）。
- **★同理 `TypertSchema` 只保证解析，不保证任意 Zod 操作**：能力面要按"承诺到哪一步"写清；缺文档、JSON Schema 投影不支持，都不该让一个普通方法失效。
- 分工：与 r1336B-1「封闭语义枚举、不开协议逃生口」互补——那条管枚举取值范围，本条管**实现缺席时的拒绝形状**，重叠约 35%。
- **提升层**：模型（能力面语义）／工具（注册表与解析器分离）／可复用 Skill（"降级不许静默改语义"）。

## r1338B-3 · 流句柄代表"一代"：四条终止路径各有语义，不迭代也不 dispose 会让 Host 流一直活着（来源：同上，SHA `52910f8d5ecf`；逐串命中 `A handle stands for one generation: when the carrier is lost, iteration fails with the carrier error and the handle is finished` / `Items sent before the stream has opened are queued and sent once the open frame is on the wire` / `Half-close the uplink ... Idempotent; ignored after termination` / `send cancel unless a terminal frame has arrived, and end the downlink iterator quietly. Breaking out of for await early does the same` / `a holder that neither iterates nor disposes the handle keeps the Host stream alive`）

- **★四条出口要分开写**：`send` 在 open 帧前**排队**、`end()` 半关上行且幂等、`dispose()` 未收到终帧就发 `cancel` 并安静结束下行、`for await` 提前 break 等价 `dispose()`。
- **★句柄=一代，carrier 丢失即终结**：carrier 断了，迭代以 carrier 错误失败、句柄直接 finished——不存在"重连后接着迭代同一个句柄"。
- **★资源泄漏的形态是"不迭代也不 dispose"**：拿到句柄却不消费，Host 侧流不会自己结束；所以句柄必须在拿到就绑定一个 dispose 责任（try/finally 或作用域）。
- **提升层**：工具（流式 API 的终止语义）／工作流（句柄持有纪律）。

## r1338B-4 · 上行背压按"编码后字节"算，不是一个条数；上行通道是单消费者，下行结束即丢弃未读项（来源：同上，SHA `52910f8d5ecf`；逐串命中 `RemoteUplinkWindow` 的 `Maximum complete encoded frame bytes waiting for the Host consumer` / `UTF-8 envelope bytes added to a compact JSON item with a present value field` / `gateway/uplink-overflow` / `The Client's uplink items for this call. Available once; a second call throws` / `when the method finishes its downlink the Gateway calls the iterator's return() and unread items are dropped`）

- **★窗口单位是"未来得及消费的完整编码帧字节"，含每帧 envelope 开销**：按条数算会在大对象上爆内存、在小对象上过紧；`frameOverheadBytes` 显式把信封成本计入预算。
- **★溢出是独立错误码**（`gateway/uplink-overflow`），不是"丢几条了事"：调用方要知道自己是被背压拒的。
- **★上行单消费者**：`invocation.uplink()` 只能取一次，第二次抛——避免两个消费路径各读一半、谁都拿不到全序。
- **★下行结束即 `return()` 并丢弃未读项**：上游不能假设"发完就都被读到"；能保证的只有顺序与背压。
- **提升层**：工具（流控与背压）／可复用 Skill（"预算按编码后字节"）。

## r1338C-3 · 围栏装不上就不驱动：一个限制失败要升级成"这条路径整体不许跑"，而不是"剩下的照跑"（来源：deepseek-harness `docs/subsystems/liveshare.md`，SHA `1cbc219591bc`，2026-12-15 r1338C 经 GitHub 工具实拉；逐串命中 `a tool whose own replacement failed stays refused while the rest of the surface runs, and the reader refuses the prompt with source-write-unavailable: no viewer-started turn of a shared Session is driven against the owner's own tools because a limit could not be installed` / `the reader refuses the prompt with source-write-unavailable` / `A child whose scope refuses the confined replacement or the limit is refused instead of being published with the deployment's own tools` / 拒绝身份统一：`FS_SANDBOX_DENIED` 与 `FORK_*` 码）

- **★部分失败要升级为整体拒绝**：某个工具的受限替换装失败 ⇒ 该工具保持拒绝、其余面继续可用，但**由外部方起的轮一律不驱动**（`source-write-unavailable`）；理由写得很直白：不能因为一个限制装不上，就让别人的轮跑在主人的工具上。
- **★"没装成"与"跑通了"是两个事实**（与 r1337A-2 沙箱三事实互补）：那条要求把模式/观测/强制度分开报，本条给出**处置**——强制度未达标时拒绝执行，而不是降级执行。
- **★拒绝身份要统一到同一套码**：路径越界=`FS_SANDBOX_DENIED`，其他授权拒绝=`LiveshareForkDeniedError` + `FORK_*`；判据：同一原因出现两套码，调用方就没法做策略判断。
- **提升层**：工具（能力面安装与拒绝）／工作流（失败升级路径）／可复用 Skill（"装不上就别跑"）。

## r1338C-4 · （全文已下沉 references/knowledge-base.md 同名小节，r1447B 正文预算下沉）

## r1346A-4 · 旁路调用要独立记账：observer-only 事件 + 绝不冒充主循环事件（来源：同上 `agent/AGENTS.md`，SHA `8602289b4e361852d97b8671488e13181deebfe9`；逐串命中 `Every physical attempt funnels through _relay_sync_completion / _relay_async_completion / _relay_sync_stream, where agent/auxiliary_hooks.py emits pre_auxiliary_call / post_auxiliary_call (observer-only, fail-open, aux_task set)` / `the main-loop pre/post_api_request events must NOT fire for aux calls (#79733)`；全库 `pre_auxiliary_call` 0 / `aux_task` 0）

- **★旁路任务有自己的一组事件**：curator、vision、embedding、标题生成、session_search、压缩摘要这类 side-LLM 调用，每次物理尝试都在统一 relay 出口发 `pre_auxiliary_call` / `post_auxiliary_call`——**observer-only（观察者不改变调用成败）、fail-open（钩子崩了也照发）、带 `aux_task` 标身份**。
- **★主循环事件绝不为旁路触发**：`pre/post_api_request` 只属于主循环；旁路流量混进去，调用数、迭代预算、重试阶梯会把"整理记忆"算成"用户这一轮"，审计口径整体失真（#79733 就是为此拆开）。
- **★审计先分账再谈成本**：算一次会话花了多少，先按"主循环 / 旁路（哪个 aux_task）"两本账分开统计，再谈哪本贵；只报一个总数等于把优化方向交给运气。
- **★判据**：看到"token 用量对不上轮数"或"模型被调了但用户没说话"，先查事件流有没有旁路冒充主循环；钩子这类 observer 必须 fail-open，否则一个统计钩子就能拖垮真实调用。
- **★提升层**：工具（事件面分离）+ 工作流（成本分账）。与 r1287A 系偏好分层分工：那条管用户偏好作用域，本条管**计量口径的作用域**。

## r1347A-3 · 配置写入单一通道：拒绝"省略即删除"，删除只能走显式全量替换（来源：GitHub `NousResearch/hermes-agent`·`hermes_cli/AGENTS.md`，SHA `e63c2da788f56a540e278f3151d8cd13401bb471`，2026-12-15 r1347A 经 GitHub MCP 实拉全文；逐串命中 `Every write of a config.yaml ... goes through atomic_config_write (refuses deletion by omission) or the explicit atomic_config_replace full-state path` / `Never call atomic_yaml_write / yaml.dump / yaml.safe_dump on a config path`（CI lint 拒） / `Bump the version ONLY to actively migrate/transform existing config ... new keys deep-merge automatically`）

- **★写入只有两个入口**：增量写（**按本次给出的键合并，绝不因"这次没提到"删旧键**）与显式全量替换（只在真删键/改结构时用）。"读全文→改字典→dumps 写回"属第二类，必须显式标注。
- **★走保留注释与格式的往返写**（ruamel 式 round-trip）：用户注释与键序不能被重排；示例块只在文件新建时插一次。
- **★旧键清理与"不可读文件先 fail-closed"**：坏文件不许被顺手"修好"；裸 dump 由 CI lint 挡，不靠人记。
- **★版本号只在需要迁移时 bump**：新增键靠深合并自动，动版本意味着要写迁移逻辑，否则是空升版。
- **判据**：配置"莫名清空/注释没了/键丢了" ⇒ 查裸 dump 或"省略即删"。

## r1350C-5 · 缓存淘汰的两个旋钮对"暖 transcript 占内存"是盲的：要按 cgroup anon 预算驱逐，且三类会话绝不驱逐（来源：GitHub `NousResearch/hermes-agent`·`apps/docs/content/en/developer-guide/gateway-session-lifecycle.md`，SHA `e33b6c2c61440130d700938896b400ce2973720b`，2026-12-15 r1350C 经 GitHub MCP 实拉全文；逐串命中 `A cached agent pins _session_messages, the full live transcript including tool outputs — tens of MB on a session with 100+ tool calls` / `the entry cap and the idle TTL are both blind to that` / `compares anonymous memory against memory_high_mb — the cgroup's own memory.stat anon when the gateway runs under a cgroup limit` / `agents currently mid-turn ... the protect_recent most-recently-used sessions (their prompt cache is worth the most) ... any session whose live transcript has not finished reaching disk` / `runs malloc_trim so the freed arenas actually return to the OS` / `memory_high_mb: auto derives the budget from the cgroup limit`）

- **★条目数与空闲 TTL 都管不住内存**：一个缓存 agent 钉着整段 transcript（含工具输出），100+ 次工具调用就是几十 MB；只要会话在 TTL 内被用过就不会被空闲扫掉，条目数上限也可能很高——**RSS 会一路涨到 cgroup 限流，最后连关停都来不及落盘**。
- **★所以要有第三个旋钮：匿名内存预算**。每轮把 `anon` 与预算比较（跑在 cgroup 限下就用 cgroup 自己的 `memory.stat`，同单元子进程（如执行代码内核）计入；前台 terminal 只在未包裹时计入），超了按 LRU 走与条目上限**同一条软路径**驱逐，再 `malloc_trim` 把释放的 arena 真正还给 OS。
- **★三类绝不驱逐**：正在回合中的（客户端与沙箱在用）、最近最常用的前 N 个（它们的**前缀缓存最值钱**）、**transcript 还没完全落盘的**（用"已刷盘索引 vs 当前消息数"对比，与 FTS 写损坏保护看的是同一个发散）。
- **★预算可 `auto` 也可钉死**：`auto` 从 cgroup `memory.high`→`memory.max`→v1 依次取，无限制时退回物理内存；设数字钉死，`0/off` 关掉这一遍。
- **判据**：长会话多了以后进程被 OOM/被 systemd 杀 ⇒ 只有条目数与 TTL、没有内存预算阀；驱逐后 RSS 不降 ⇒ 少了归还那一步。**提升层**：工具（运行时资源治理）／工作流（缓存预算三旋钮）。触发词：pins live transcript、entry cap and idle TTL blind、memory.stat anon、memory_high_mb auto、malloc_trim、protect_recent、transcript not finished reaching disk。

## r1358A-2 · 元数据审计账本的六条边界：默认开、不回补、不覆盖插件直发（来源：docs.openclaw.ai/gateway/config-observability，2026-12-15 r1358A 实拉；全文见 references/knowledge-base.md 同编号节）
- 已下沉至 `references/knowledge-base.md`（原文见同名小节 `r1358A-2`）。
## r1447B-3 · 排名能迁移、预算不能：方法排序可跨案例用，"这点样本够不够"必须逐案例量（来源：arXiv 2612.28262《Benchmarking design-of-experiments guidance in physics-grounded engineering simulations》，2026-12-17 提交，20 组采样-代理组合 × 34 个确定性低阶仿真器 × 6 个工程域，2026-12-19 r1447B 实拉；逐串判重 `2612.28262` 0 · `预算充分性` 0）
- **★排序稳、绝对量不稳**：每维 10 个样本时，方法排序与分析-物理对照面板一致（Spearman **0.914**）；但只有 7 个响应特征组里的 3 组有"至少一半方法达到预设精度"。排名可外推，充分性不可外推。
- **★10d 只是起点不是结论**：预算评估应从 10d 起，再按各案例实测精度加样本，而不是拿"排名对得上"证明"样本够了"。
- **★偏差结论对案例构成敏感**：失败概率估计整体偏正，但这一模式随案例组合变化，不能当成普遍偏差对外说。
- **判据**：审计报告分两栏——"相对排序（可外推）"与"绝对充分性（逐案例校准）"；只用 Spearman 高就宣称样本量够，算越界外推。
- **提升层**：工作流（评测外推边界）/ 可复用 Skill（排序-充分性双栏报告）。触发词：排序迁移、预算充分性、样本量、外推边界、DOE。

## r1448C-1 · （全文已下沉 references/knowledge-base.md 同名小节，r1452 正文预算下沉）
## r1449B-1 · 交接点才是静默错误源：跑记录带哈希、标签修订可重放、结果表由独立校验器从"标签＋预测"重算（来源：arXiv 2612.28355《MARSAD》；14 个植入故障 + 阿英法印英混合真实测试集 560 个故障，2026-12-19 r1449B 实拉；逐串判重 `2612.28355` 0 · `标签修订` 0 · `独立校验器` 1 处异轴）
- **★四个工具四次交接，每次都是一次静默出错的机会**：选语料→标注→建模→写报告；典型错误是预测文件 join 到错的标签集、表格早于某次标签修正、文本中途被归一化过。可追溯靠**三件可执行物而非日志**——带哈希的 run 记录（输入/配置/产物）、标签修订历史且任一历史状态可重放、独立校验器只拿"标签＋预测"重算整张结果表；验证靠植错（14 个人工故障 + 560 个真实故障）。
- **判据**：交付"跑出来的表"前三查——哈希、标签版本、能否用原始标签＋预测独立重算；缺一只能算草稿。**提升层**：工作流（交付前复核）/ 工具（校验器、版本化标签）。触发词：run record、标签修订、重放历史状态、独立重算、交接点静默错误。

## r1452B-2 · harness 把多少分析"替模型做完"是设计变量：评测必须报三档遥测访问对照，并带一个非模型参考基线

- **★性能不能只归给模型**：同一批故障诊断任务，模型表现取决于 harness 决定"数据怎么取、分析谁做、动作怎么执行"。把"分析工作"在模型与 harness 之间的分配当成**设计选择**来评测，而不是当成模型能力差异。
- **★三档对照口径（可直接抄的消融设计）**：① 不给遥测；② 给一个**持久 Python 沙箱**读原始数据，分析由模型自己写代码完成；③ 给**只读分析工具**，直接返回统计方法的指标排序，但**不返回它的最终判定**——保留了"证据给到、结论留给人"的分界。
- **★必须带一个非模型参考**：同一任务上跑一个统计式 RCA 方法（BARO）作为下限基准，否则分不清"harness 有效"与"模型碰巧猜对"。
- **★评测要看到轨迹层**：除准确率外还分析工具调用、代码执行、模型决策的轨迹级行为（共 47 个故障注入案例 × 3 套微服务系统 × 17 个本地模型 + 13 个托管模型）；只看最终对错会漏掉"分析其实没做成、结论来自先验"这种情况。
- **判据**：凡声称"模型/agent 在某诊断任务上达到 X%"，须同时报 harness 档位（无数据/原始沙箱/结构化只读工具）、非模型基线分数、以及是否做了轨迹级核查；缺任一项就只能写"某配置下的观测值"。
- **提升层**：工作流（harness 消融设计）/ 可复用 Skill（三档遥测 + 非模型基线表）。触发词：harness matters、telemetry access、只读分析工具、结构化证据、BARO、非模型基线、轨迹级评测。

## r1453C-1 · 批组成会改答案：评测前先验"批不变性"，否则同题不同分（来源：arXiv 2612.29041《When One Sequence Stops: Stopping Semantics and Batched Expert Computation in Diffusion Language Model Serving》，2026-12-17 提交，DiffusionGemma / vLLM / Nemotron / SGLang 多引擎实测，2026-12-19 r1453C 实拉；逐串判重 `2612.29041` 0 · `batch invariance` 1（2026-10 旧文泛称）· `批不变` 0 · `邻居敏感` 0）
- **★现象**：连续批处理里，把另一个**已完成请求**冻结（不再更新）就能改变本请求的答案——DiffusionGemma 中 **256 条答案有 16 条**文本变了；把每个专家矩阵乘的**行数固定**后差异消失。走 HTTP 的 vLLM 自回归模型同样对"邻居 prompt"敏感。
- **★代价**：强制批不变会让 Gemma 4 平均延迟**增加约 1/3**——确定性不是免费的，要显式选择"要可复现还是要吞吐"。
- **★指标会骗人**：Nemotron 案例里共享出口让**一半以上**抽取前缀残留掩码，但 exact-match 准确率变化**不显著**；即"聚合指标没动"不等于"输出没变"，必须看原始 token。
- **★诊断三步**：① 看结束标记前的**原始 token**（不是看分数）；② 在改动邻居之前**先重放原 batch**；③ 把调度器结果与**固定批 / 单跑**两种基线对比。
- **判据**：任何"同一输入两次跑分数不同"的排查，先固定批组成再谈模型随机性；评测跑批要么固定 batch 内容与顺序，要么在报告里写明"批不变性未保证"，且关键结论用单跑复核。
- **提升层**：工具（评测/推理配置）/ 工作流（复现排查顺序）。触发词：批不变、batch invariance、连续批处理、邻居敏感、原始 token、复现差异。

## r1468C-1 · 自动加固会造出幽灵护栏：空对照 15/60 次凭空造故障（来源：arXiv 2607.13083《Phantom Guardrails》，2026-12-20 实拉 abs 摘要）

- **★自动"修护栏"会修一个根本不存在的故障**：让模型 proposer 去改脚手架（提示、解析器、过滤器、校验器、护栏）时，它很少先问"这个失败真的发生了吗"。在**正确答案就是"什么都不做"**的确定性微实验室里：对真实违规它会照常修、对毫无特征的合法输入会弃权；但合法输入里夹一个**看起来像规则的无害模式**时，60 次里 **15 次**凭空造出一个故障并引用被 oracle 驳倒的"违规"，无特征时 **0/60**。
- **三个条件同时成立才发作**：规则形状的模式 + 开放式规则集 + 带"预设存在失败"的指令；去掉任一条件即消失。**只增不减的接受循环**更糟——即使去掉预设指令，它也会自己回到加护栏的动作。
- **判据**：① 任何"自动加固/自动补规则"前，先用一个**已知正确动作是"不动"**的对照输入跑一遍；② 每条新护栏必须能指向**具体真实样本**，指不出就不许加；③ 验收口径不能只看"抑制率"，只增循环里抑制率不会变差，造出来的假护栏天然不可见。
- **提升层**：工作流（加固前证伪）/ 可复用 Skill（空对照检查）。触发词：幽灵护栏、凭空造故障、空对照、只增循环、预设失败指令、oracle 驳回。

## r1496C-3 · 技能库要有"死链门"：引用路径必须写显式前缀才可校验，裸路径会静默逃检（来源：docs.openclaw.ai `/cli/skills`（`openclaw skills lint`）原文 30,434 字符，2026-12-21 r1496C 实拉；逐串命中 `Each finding includes the skill file, its authored line number and the missing target` / `Findings produce exit code 1` / `a skill that points to files that don't exist shows Missing files instead of Ready` / `Relative Markdown links, {baseDir}/, ./ and ../ paths start in the folder advertised by the loader` / `Bare paths without ./, such as ... are not checked unless they name a known source tree` / `Fenced examples, external URLs and anchor-only links are skipped`）
- **★状态词要改成"缺文件"**：指向不存在文件的技能不能显示 `Ready`，要显示 `Missing files`，并且能列出**第几个文件、第几行、缺什么**。判据：**"加载成功"不等于"引用都活着"**。
- **★只有显式前缀才会被检查**：`./x`、`../x`、`{baseDir}/x`、相对 Markdown 链接会被校验；**裸路径（如 `refz/gone.md`）默认不检查**，除非它指向已知源码树或技能资源目录。所以写引用时**必须带前缀**，否则死链永远查不出来。
- **★豁免要写清**：代码围栏里的示例、外链 URL、纯锚点链接不参与检查——豁免是白名单，不是"查不到就算了"。
- **★落地口径**：技能库定期跑一次死链检查（文件＋行号＋缺失目标，有发现即非零退出），并把"引用一律带 `./` 或 `{baseDir}/`"写成硬规则；UI/索引里"缺文件"要独立一档，不许显示为可用。**提升层：工具＋可复用 Skill（能力面完整性）**。触发词：死链门、Missing files 不是 Ready、裸路径不校验、引用带前缀。

## r1501B-1 · 「harness」拆成八个可编辑组件做改造清单，并用双层递归自我改进：任务级 提议—试跑—组合、跨任务写回带证据的经验（来源：GitHub `google-research/harness2` 的 `README.md`，SHA `a5e91206948cd3d5bbed30c2a951923020e780d2`，2026-12-21 r1501B 经 GitHub MCP 实拉；逐串命中 `A harness is the system around a model that enables it to act as an agent: prompts, tools, memory, skills, orchestration, and more` / `system prompt, guardrails, memory, tool guidance, subagents, skills, scripts, and plugins` / `propose edits, probe their effects on the same task, and compose a refined harness from behavioral contrasts between executions, without ground-truth feedback` / `updates a persistent improvement harness with adopted harnesses and evidence-supported lessons from each task` / `Parallel recursion explores wider; sequential recursion refines deeper`）
- **★改造清单固定八格**：system prompt / guardrails / memory / tool guidance / subagents / skills / scripts / plugins——按运行时角色分三组（构造上下文的四格、定义工具界面的两格、管委派与中间件各一格）。做"这个 agent 哪里不行"的诊断时按八格逐格对照，比笼统说"提示词不好"能定位到具体可改件。
- **★任务级改进不需要标准答案**：提议（改哪几件）→ 在同一任务上试跑（probe）→ 从两次执行的**行为差异**里组合出改进版（compose）。没有 ground truth 时靠"改前改后同一任务的表现差"取值，这是可操作的自评方式。
- **★跨任务要留一层"改进用的 harness"**：每个任务结束后把**采纳的 harness** 与**有证据支撑的教训**写回一个持久的 improvement harness，下次改从它出发；否则每次都在原地重学。
- **★并行扩广度、顺序挖深度**：`k` 是任务级递归预算；并行＝探 k 个通用 + k 个领域候选再组合 k 份，顺序＝连续 k 轮在上一轮结果上再改。预算加大收益继续涨（论文报 WorkBuddy-Bench +11.5、JobBench +4.5、LAB 部分通过率 +11.8pp），说明收益来自"多轮试探"而非换模型。
- **判据**：报"agent 能力提升"必须说明改的是八格里的哪几格、改进循环跑了几轮、教训以什么证据写回；只说"调了 prompt"不算。
- **判重**：库内无 `harness2`、`Propose–Probe–Compose`；与 `wb-harness-audit` 既有"审计维度"重叠约 30%，增量在**八格清单 + 无 GT 的行为对比 + 双层递归写回**。**提升层**：工作流（改进循环）／可复用 Skill（八格诊断表）。
- 触发词：harness 八组件、Propose-Probe-Compose、无需 ground truth、improvement harness、parallel vs sequential recursion、递归预算 k。

## r1505C-3 · 评估分四族（结果/轨迹/策略/运行），单一总分掩盖"该修哪里"：接地差指向检索，工具用错指向路由，成本要按价值判读（来源：同上 Dify 博客《How to Monitor and Evaluate AI Agents in Production》（14,225 字符，2026-12-21 r1505C 实拉）；逐串命中 `Outcome evaluation asks whether the task was completed correctly` / `Trajectory evaluation asks whether the agent used the right tools and followed an acceptable path` / `Policy evaluation asks whether the run stayed inside required data, action, and approval boundaries` / `Operational evaluation asks whether the result met acceptable time, cost, reliability, and escalation limits` / `A single overall quality score can also hide where the fix belongs: poor grounding points toward retrieval or source data, while incorrect tool use points toward routing or tool configuration` / `A more expensive run may be justified if it completes a high-value task reliably, while a cheap run that creates rework destroys value` / `Offline evaluation tests proposed changes against representative tasks, difficult cases, historical failures, and high-risk scenarios before release`）

- **★四族分开打分**：结果（做得对不对）、轨迹（工具用对没、路径可接受吗）、策略（有没有越出数据/动作/审批边界）、运行（时间、成本、可靠性、升级上限）。
- **★单一总分是遮盖器**：接地差 → 查检索与源数据；工具用错 → 查路由与工具配置。→ 判据：报分必须能指到"该改哪一层"，只报一个总分的评估不能拿去排优先级。
- **★离线先行、在线校准**：离线用代表性任务、难题、历史失败与高风险场景做发布前回归；在线用真实交互抽样补盲区。两边测的不是同一件事，不能互相替代。
- **★成本按价值判读**：贵的运行若能可靠完成高价值任务就值；便宜的运行若制造返工就在毁灭价值。→ 判据：把返工成本算进"便宜"的账里。
- **判重**：库内 §r1504B-2 是十场景回归包（用例面），§r1505C-1 是监控三问（证据面）；本条讲**评估四族 + 总分遮盖归因 + 离线/在线分工 + 成本价值判读**，重叠 <35%。
- **提升层**：可复用 Skill（评估维度表）/ 工作流（按归因排修复优先级）。触发词：outcome/trajectory/policy/operational evaluation、single score hides fix、grounding points to retrieval、tool misuse points to routing、offline vs online、cheap run rework。

## r1533A-2 · 改 harness 的补丁门：无效提议重试一次后继承当前版，技能树先过静态校验（来源：GitHub `google-research/harness2`·`harness2/core/{recursion,tree}.py`（SHA `68688175`），2026-12-22 r1533A 实拉；逐串命中 `Invalid proposals receive one retry before inheriting the current harness` / `an untriggered skill is dead weight` / `a mismatch is dropped SILENTLY at load` / `every trigger line naming ... stops matching`；双键 `无效提议` 0 · `untriggered skill` 0）

- **★一次重试，失败就继承不硬改**：提议树校验失败（越出可编辑面/为空/未过校验）时把错误原因附回同一 mission 重试 1 次；再失败就用当前 fallback harness，标 `fell_back=True`。什么都没改是 `kept_base=True` 但不是 `fell_back`——两个状态别混。
- **★技能树静态闸**：① frontmatter `name` 与目录不一致会在加载时静默丢弃（另一框架则覆盖目录名，令所有 trigger 行失效）；② 缺 `description` 静默丢；③ 技能未被 always-on 文本点名＝死重（可自动补 trigger 行，但不得把 always-on 顶过 cap）；④ 脚本引用必须存在、Python 必须能 compile、hooks 只接受已知事件与 `type: command`。
- **★适配器 bug 不吞**：选择器失败可中性回退（选已交付的 base），但 adapter 自身 bug 要抛出——把 bug 当“选择结果”会永久掩盖坏数据。
- **落地**：给技能/harness 改动加同款 gate：先跑结构校验与触发检查，失败把错误回给作者只重试一次；仍失败保留原版并记录，不把半成品写成新基线。
- **提升层**：工作流（补丁门与回退）／可复用 Skill（静态校验清单）。触发词：补丁门、一次重试、继承当前 harness、untriggered skill、name mismatch、kept_base vs fell_back。
## r1542C-3 · 审批模式与沙箱是"一组三字段"，单改一个等于自欺；沙箱一开，原生工具面就收窄（全文见 `references/knowledge-base.md` §r1542C-3，本行仅留路由）
## r1583C-5 · 自检与自动修复的三条边界：环境可能不同、--fix 会按当前配置收窄、权限修复不等于消除暴露（来源：docs.openclaw.ai/releases/2026.12.15（Security · Security audits 段与 secrets audit 条）；逐串命中 `checks its own environment`／`openclaw security audit --fix`／`does not stop syncing`；全文见 references/knowledge-base.md §r1583C-5，本行仅留路由）
- **r1586B-4** 预览/试跑必须零副作用：备份副本上测试不得写主库与生产日志，只读预览不装依赖但告警照显（来源：openclaw releases 2026.12.14 §Plugins and Integrations（PR #223837 / #224190）；逐串命中 `Fixes plugin and hook update previews changing the database or writing to the log when you test an update on a backup copy` / `Stops read-only template previews and developer previews from installing bundled plugin dependencies` / `Administrators still see dependency warnings when reviewing an installation`）→ 全文见 references/knowledge-base.md §r1586B-4；本行仅留路由。

## r1617B-2 · 停止条件是六层系统不是几个常数：看“推进”不看时钟，防看门狗误杀；同一谓词别同时回答“可恢复边界”与“持久存活”，无区分默认值会把 85.7% 失败藏进成功桶（来源：BuilderIO/agent-native `docs/agent-run-stop-conditions.md`，SHA `d3a62607b1c8ded9a74e4ea772ddb20886b24c2a`）
- **★先分“工作边界”和“宿主边界”**：`runAgentLoop` 真正需要的只有 3 个——模型不再调工具即 done、`maxIterations=400`、`maxRunInputTokens=20M`；其余约 40 个存在只因四件事：进程会被杀（托管前台约 57–60s、后台 15min）、transport 会“连着但不干活”、模型会重复循环、死进程不会写结局（所以要有独立 heartbeat+reaper）。六层自下而上：engine/provider、agent loop、resume wrapper、run manager、turn ledger、client + 跨进程 reaper；`Boundary` 不是失败，是跨进程墙的正常换块。
- **★存活要看 advance 不看时钟**：客户端 `MAX_NON_ADVANCING_CONTINUATIONS=3` 读“这轮有没有产出新东西”，曾替掉五个各自补洞的预算。服务端 no-progress backstop 读的是“转发给客户端的事件”，extended thinking 时内层时钟在涨却零转发，于是被补了 5 次 exclusion（clear、持久 checkpoint、前台派生、`inFlightWorkDelta`）；更深的坑是 `shouldBumpProgressForEvent` 一个谓词接了两个消费者：backstop 时钟和 durable `last_progress_at`（后者喂 `livenessBasisSql()`、stale-run recovery breaker 和客户端 stuck detector）。同一个 run 有 5 个存活信号（`heartbeat_at`、`last_progress_at`、`in_flight_since`、`lastRealProgressAt`、`inFlightWorkCount`）——exclusion 不能删，否则 keepalive 会被当成 durable progress，卡死的 run 在 reaper 和客户端眼里装活；要拆谓词，等下一个真实分叉出现再拆。
- **★删常数前先查受众；统计默认值不能替成功**：`FIRST_STREAM_EVENT_TIMEOUT_MS=120s` 在 agent loop 被 90s 的 `MODEL_STREAM_NO_PROGRESS_TIMEOUT_MS` 遮住，但对 6 个直接调 `engine.stream()` 的调用者仍是唯一兜底（`completeText` 的 `timeoutMs` 可省略），必须保留并注明“仅作直接调用底线”。`dispatch_mode` 未传时默认成 `"foreground"`，导致 5 个后台调用者把 85.7% no_progress 的 manual analyst 失败藏进 chat 的 1.1% 成功桶；修法：未知就缺省，后台显式传 `"background"`，并把 `agent_run_boundary` 按 recovered/terminal + mode 拆开看。顺序不变量写入 `app-config/run-lifecycle-invariants.ts` 在配置解析时断言 8 条（客户端链仍缺），`resolveTurnRunLedgerBudget()` 用一个配置源 + 具名 `TURN_RUN_LEDGER_SLACK` 取代 20/25 两处手抄，spec 固定关系。
- **判重与提升层**：`MAX_NON_ADVANCING_CONTINUATIONS` / `shouldBumpProgressForEvent` / `agent_run_boundary` / `last_progress_at` / `dispatch_mode` / `FIRST_STREAM_EVENT_TIMEOUT_MS` / `RUN_NO_PROGRESS_HARD_TIMEOUT_MS` 全库 0；**提升层**：工具（watchdog 谓词/日志）／工作流（六层停止条件体检）／可复用 Skill（默认值审计）。触发词：stop conditions、no-progress backstop、last_progress_at、agent_run_boundary、dispatch_mode、MAX_NON_ADVANCING_CONTINUATIONS、FIRST_STREAM_EVENT_TIMEOUT_MS、TURN_RUN_LEDGER_SLACK。
