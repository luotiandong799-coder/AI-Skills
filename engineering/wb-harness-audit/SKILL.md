---
name: wb-harness-audit
description: 对 Agent harness、技能库与工具面做可版本化体检：五维 readiness 评分、审计指纹、漂移检测与相似度匹配（harness 与技能库整体五维 readiness/漂移检测归本技能）。适用：升级前后对比、决定 CLI 还是 MCP 或季度体检。不适用：单次任务报错排障（转 wb-debug-loop）或单个 SKILL.md 的写/体检/重构/评测（转 wb-skill-authoring）。
version: 1.28.3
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
- 体检子位二选一界限：单个 SKILL.md 的写/体检/重构/评测转 `wb-skill-authoring`；harness 与技能库整体五维 readiness/漂移检测归本技能。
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

## r1272A-1 · 审计先行：审计行写不成，动作就不许发生（全文见 references/knowledge-base.md）
## r1272C-1 · 隔离默认安全：共享要显式承认、独立粒度到 Bot、网络面只回环加令牌（全文见 references/knowledge-base.md）
## r1274A-1 · 基线复用：旧缺陷不进新门禁、增量只重审变更单元（来源：GitHub `cloudflare/security-audit-skill`·`README.md`，SHA `fb9ea87ae968976196ec24a0a4ac06a9f2eb2c2d`，2026-12-12 r1274A 经 GitHub contents API 实拉；逐串命中 `it does not report again a defect that the audit already listed in the files of the change, and it never blocks a merge on one` / `the unit review with --baseline and --stale-only` / `about 13% of the units and 16-20% of the tokens of a full audit` / `Start with a full audit: it writes the baseline` / `A finding that is still present keeps its id` / `--scope is not an incremental audit`；全库 `不再报告` 0、`基线复用` 1、`增量审计` 6） · （全文已下沉 references/knowledge-base.md 同名小节，r1448C 正文预算下沉）

## r1274C-2 · 承接上一轮审计结论的四条判定：旧 ref 不算证据、变了必须重验（全文见 references/knowledge-base.md）
## r1285A-2 · harness 选择是策略不是名字：auto 只在路由匹配时选中插件壳（全文见 references/knowledge-base.md）
## r1286B-3 · （全文已下沉 references/knowledge-base.md 同名小节，r1533A 正文预算下沉）

## r1287B-2 · （全文已下沉 references/knowledge-base.md 同名小节，r1452 正文预算下沉）
## r1289C-2 · 首启即配置：env 是唯一真源，字段在 UI 里锁死且每次重启重放（全文见 references/knowledge-base.md）
## r1291B-1 · 修复器的边界纪律：只做声明过的有界动作，扫描不全标"不完整"而非失败（全文见 references/knowledge-base.md）
## r1293A-1 · 只读诊断的三条契约：退出码别帮人下结论、快照复用别动现场（全文见 references/knowledge-base.md）
## r1294B-3 · 安全护栏要按"能不能真拦住"审计：危险命令清单、作用域选择、合并而非覆盖（全文见 references/knowledge-base.md）
## r1302B-1 · 主检验失败要写在“最优数字”同一段：替代方案“换了也不省钱”必须点名（全文见 references/knowledge-base.md）
## r1302B-2 · 守卫类能力按“召回 + 误扰 + 分布 + 降级”四栏报，不报单一拦截率（全文见 references/knowledge-base.md）
## r1302B-3 · 产出指标要拆“件数”与“体量”：3 倍 PR 数不等于 3 倍代码（全文见 references/knowledge-base.md）
## r1322C-3 · 发现面只读父目录、分支级失败隔离：看不见的会话不算“不存在”（全文见 references/knowledge-base.md）
## r1334C-1 · 扩展面先分"加性"还是"覆盖"：五类基数、两条正交轴，single（全文见 references/knowledge-base.md）
## r1334C-2 · 声明即授权：注册到未声明槽在激活期就失败，贡献随 owner（全文见 references/knowledge-base.md）
## r1334C-3 · 故障归属按"层"与"供应方"两轴：崩掉的层只在本次挂载降级（全文见 references/knowledge-base.md）
## r1335A-1 · 扩展三层身份：插件稳定名、包不可变版、运行精确号；停运行保版本（全文见 references/knowledge-base.md）
## r1335A-2 · 授权按插件粒度、一次可覆盖后续版本；模型请求带号、用户手势不带号（全文见 references/knowledge-base.md）
## r1335A-3 · 跨端查询先 fail-fast、只留首个失败诊断；应答不等于唤醒（全文见 references/knowledge-base.md）
## r1336A-1 · 会话标题 latest-wins 且可溯源；用户改名即“钉住”（全文见 references/knowledge-base.md）
## r1336A-2 · 标题 provider 是单槽：替换可在旧处置中途注册，旧（全文见 references/knowledge-base.md）
## r1336A-3 · 辅助模型调用先记账后调用：请求在 dispatch 前落盘（全文见 references/knowledge-base.md）
## r1336A-4 · 模型只提案、服务做验收：排序校验、归一化、字节上限、来源追加全归服务（全文见 references/knowledge-base.md）
## r1336B-1 · 能力面用封闭语义枚举，不向模型开协议逃生口；换 provider 不改问法（全文见 references/knowledge-base.md）
## r1336B-2 · 注册原子预留 id 与全部扩展，选择按次且顺序无关；语言号只同步不参与选择（全文见 references/knowledge-base.md）
## r1337A-2 · 沙箱结论拆成三个独立事实：模式／是否观测到拒绝／强制完整度——"跑通了"不（全文见 references/knowledge-base.md）
## r1337A-3 · 一个返回值两副面孔：机器数据无损直传，人读文本只在"值未被改动"时生效（全文见 references/knowledge-base.md）
## r1337A-4 · 有状态执行按"对象身份"管生命周期：省略 owner 即一次性（全文见 references/knowledge-base.md）
## r1337B-2 · 先落"闸门"再叫停：准入按能力 seam 询问在跑什么，拒则一字不写（全文见 references/knowledge-base.md）
## r1337C-5 · 热更新只对"能比对"的模块成立：比不了就降级为"必须重启"并写明原因（全文见 references/knowledge-base.md）
## r1337C-6 · 多步写按"先建后删、先撤权再删行"排序，任何一步被拒就整单不落（全文见 references/knowledge-base.md）
## r1338A-1 · 外发结果不是一个布尔值：confirmed／failed／partial／（全文见 references/knowledge-base.md）
## r1338A-2 · 接收与发送用两套方向不同的媒体策略：入站按"不可信写者"在 I/O（全文见 references/knowledge-base.md）
## r1338A-3 · 投递先查日志再标记：去重键是"派生的落地 id"，reset 走持久回执（全文见 references/knowledge-base.md）
## r1338B-1 · 授权决议要前移到"参数校验后、lookup 解析前（全文见 references/knowledge-base.md）
## r1338B-2 · 声明先于实现：provider 卸载后保留 wire 声明（全文见 references/knowledge-base.md）
## r1338B-3 · 流句柄代表"一代"：四条终止路径各有语义，不迭代也不 dispose（全文见 references/knowledge-base.md）
## r1338B-4 · 上行背压按"编码后字节"算，不是一个条数；上行通道是单消费者（全文见 references/knowledge-base.md）
## r1338C-3 · 围栏装不上就不驱动：一个限制失败要升级成"这条路径整体不许跑（全文见 references/knowledge-base.md）
## r1338C-4 · （全文已下沉 references/knowledge-base.md 同名小节，r1447B 正文预算下沉）

## r1346A-4 · 旁路调用要独立记账：observer-only 事件 +（全文见 references/knowledge-base.md）
## r1347A-3 · 配置写入单一通道：拒绝"省略即删除"，删除只能走显式全量替换（全文见 references/knowledge-base.md）
## r1350C-5 · 缓存淘汰的两个旋钮对"暖 transcript 占内存"是盲的：要按（全文见 references/knowledge-base.md）
## r1358A-2 · 元数据审计账本的六条边界：默认开、不回补、不覆盖插件直发（全文见 references/knowledge-base.md）
## r1447B-3 · 排名能迁移、预算不能：方法排序可跨案例用，"这点样本够不够"必须逐案例量（全文见 references/knowledge-base.md）
## r1448C-1 · （全文已下沉 references/knowledge-base.md 同名小节，r1452 正文预算下沉）
## r1449B-1 · 交接点才是静默错误源：跑记录带哈希、标签修订可重放（全文见 references/knowledge-base.md）
## r1452B-2 · harness 把多少分析"替模型做完"是设计变量（全文见 references/knowledge-base.md）
## r1453C-1 · 批组成会改答案：评测前先验"批不变性"，否则同题不同分（全文见 references/knowledge-base.md）
## r1468C-1 · 自动加固会造出幽灵护栏：空对照 15/60 次凭空造故障（全文见 references/knowledge-base.md）
## r1496C-3 · 技能库要有"死链门"：引用路径必须写显式前缀才可校验，裸路径会静默逃检（全文见 references/knowledge-base.md）
## r1501B-1 · 「harness」拆成八个可编辑组件做改造清单，并用双层递归自我改进（全文见 references/knowledge-base.md）
## r1505C-3 · 评估分四族（结果/轨迹/策略/运行），单一总分掩盖"该修哪里（全文见 references/knowledge-base.md）
## r1533A-2 · 改 harness 的补丁门：无效提议重试一次后继承当前版（全文见 references/knowledge-base.md）
## r1542C-3 · 审批模式与沙箱是"一组三字段"，单改一个等于自欺；沙箱一开，原生工具面就收窄（全文见 `references/knowledge-base.md` §r1542C-3，本行仅留路由）
## r1583C-5 · 自检与自动修复的三条边界：环境可能不同、--fix 会按当前配置收窄（全文见 references/knowledge-base.md）
## r1617B-2 · 停止条件是六层系统不是几个常数：看“推进”不看时钟，防看门狗误杀（全文见 references/knowledge-base.md）
