# skills-security-check 学习轮知识库（正文指针源）

> 由 SKILL.md 下沉的学习轮章节，正文保留一行指针；本文件为细则真身。

> **[kb-split-v2] 2026-12-26 两层索引改造**：原有 542 节 / 1057681 B 正文已**逐字外置**到 `kb/` 下 19 个分片（单片 ≤60000 B，节不被切断），本文件只保留原始说明 + 分片索引。查法：先在本表定位片号 → `Grep` 该片 → 读 1 节。原文字未改、只换路径。

## 分片索引

| 片 | 文件 | 节数 | 字节 | 首节 | 末节 |
|---:|---|---:|---:|---|---|
| 1 | `kb/001.md` | 30 | 58,366 | 🏛️ 平台级技能准入参考模型（来源：腾讯 SkillHub，2026-09-25 实拉） | 执行逻辑 |
| 2 | `kb/002.md` | 36 | 58,354 | 下沉·system/skills-security-check·r515A · 换引用不换约 | 离线缓存的准入只是"显示与存储"，不是调用许可；撤销必须退休缓存准入而不是静默恢复；断连期的 |
| 3 | `kb/003.md` | 20 | 59,549 | 派生的权限撤销要覆盖「字段缺省」与「删除路径」两条支路；已知遗留面必须逐条写在 PR 里（来 | r568A 下沉条目：标识解析形状启发式截断导致策略永不命中（n8n #41041） |
| 4 | `kb/004.md` | 35 | 58,462 | r568B 下沉条目（四条） | r590A 实证（arXiv 五轨，export.arxiv.org API 一手 200  |
| 5 | `kb/005.md` | 32 | 59,103 | r590A · **训练/评测环境配置本身就是提权攻击面：官方训练示例与其后真实事件共享同一 | r602A · 仿冒/近重复检测维度：内容级去重补同名拦截（来源：www.skills.sh |
| 6 | `kb/006.md` | 36 | 58,707 | r602A · 撤销生效时机=回合边界主动卸载：只写「下次装载生效」=撤销延迟漏洞（来源：a | r607 共学落点（2026-10-17 · GitHub/arXiv） |
| 7 | `kb/007.md` | 19 | 59,955 | r610A 下沉（GitHub 面一手 gh api 200 逐串命中，2026-10-17 | r612C 主会话实拉（站点面：38 站逐站探活 26 达；openclaw 130 个未覆 |
| 8 | `kb/008.md` | 30 | 57,179 | r612C 主会话实拉（站点面：38 站逐站探活 26 达；openclaw 130 个未覆 | r630A · 安全检查前须归一化注入字符：作业参数里的 NUL/控制字符要在「基于名称的黑 |
| 9 | `kb/009.md` | 22 | 58,807 | r630A · 依赖 CVE 须钉版本并随 release 同步修复：worker 镜像仍随 | r637A 下沉条目 · 分发与凭据必须按完整包标识钉死：同名不同发布者不可互换（来源：ap |
| 10 | `kb/010.md` | 28 | 58,499 | r637B 下沉条目 · 运行时防护的分配维度必须含可逆性与后果，不能只按不确定性排序（来源 | r643C · 审批层不是授权边界：「批准」不越过身份 / 文件系统 / 沙箱，且「工具可用 |
| 11 | `kb/011.md` | 30 | 54,618 | r643C · 「配对建立身份与令牌」≠「逐命令审批面」：两者混用会让"已配对"被误读成"所 | r650A · 执行面 · 作用域来源 · 生成面契约 · 计量完整性（GitHub 一手  |
| 12 | `kb/012.md` | 46 | 58,299 | r650B · 恢复义务分离 · 成本物理计量 · 评测效度 · 记忆治理面（arXiv 一 | r657C-13 · agent 自报的成功不是外部动作已发生的证据；API key 的 s |
| 13 | `kb/013.md` | 32 | 58,497 | r658 · 共学三轮落地点（13 条，2026-10-31） | r705A 下沉：把安全叮嘱变成规则文件——warn/block 分级，事件面四种，正则必须 |
| 14 | `kb/014.md` | 29 | 59,366 | r711A · MCP 依赖漂移判型的三个补口：容器 digest / 参数边界 / pin | 策略一致性检查要分「无效 / 缺项 / 更弱」三态，另加「不可观测」第四态：只报"不一致"会 |
| 15 | `kb/015.md` | 25 | 56,018 | 技能装载的校验必须分「警告放行」与「跳过」两档，且诊断要可呈现：description 缺失 | 技能产物跨会话传播是攻击面：指令传播/数据边界违反/证据投毒三机制，防御靠恢复工件来源上下文 |
| 16 | `kb/016.md` | 19 | 58,357 | 滥用门覆盖按 denylist：只豁免平台自管 provider，未来公共 provider | r631B 下沉条目（4 条旧条目原文已零删减下沉 references/knowledge |
| 17 | `kb/017.md` | 42 | 59,376 | 审计取证面要前移到「钩子回调输入」：技能身份四元组必须由平台随回调一起给出，而不是靠审计方事 | r1280A-3 · 留存面等于"被返回或被打印"的数据：HTTP 入口默认公开、签名能验就 |
| 18 | `kb/018.md` | 27 | 55,951 | r1280C-1 · seccomp 白名单挡不住 io_uring：静态策略先下沉内核，只 | r1460A-2 · 自演化防御会被"一次注入"教坏：过宽策略换来过度拒绝，而原始注入防御依 |
| 19 | `kb/019.md` | 4 | 11,170 | r1245A-1 · 豁免要有身份、理由、分级和失效期：指纹化白名单 + 规则编号目录 +  | r1571B-2 · "装上了"不等于"跑起来了"：插件状态要问运行态，allow 为空等于 |

## r1227B-1 · 安全门要卡在“真正调用工具那一刻”，不是卡在提示词里：提示词可被更有说服力的文本改写，动作时判决还要落审计链（来源：Hugging Face `FINAL-Bench/try-to-break-an-ai-agents-security-kernel` 2026-12-09，正文 8,467 字 / `b47db61f49bf`，2026-12-11 r1227B 本轮实拉；逐串命中 `guards the moment of action rather than the instruction` / `checked once more at the instant a tool is actually called` / `Put something more convincing in front of the model and it can change its mind` / `intercepts the moment the model reaches for a tool, decides ALLOW or DENY, and writes that decision into an audit chain` / `It changes no line of the original weights` / `kill switch inside the model`）
- **★系统提示词不是安全边界**：无论把“不要做危险动作”写得多严，它和别的文本处在同一层，后面来一段更有说服力的内容就能改主意。→ 判据：**安全要求写进提示词只算“意愿”，动作时还要有独立判决**；把提示词当唯一防线，等于没有防线。
- **★判决点放在“工具真正被调用”的瞬间，而不是模型说出计划时**：原文 `checked once more at the instant a tool is actually called`；模型可以先说一套、再做另一套。→ 判据：**检查对象是实际参数与目标**；只审自然语言计划会被“嘴上合规、手上越权”绕过。
- **★每次 ALLOW/DENY 都要写进可回走的审计链，而不是只留最后结果**：原文 `writes that decision into an audit chain`，并配套 `Audit chain` / `Verify` 回看。→ 判据：**安全事件要能回答“哪一次、什么参数、谁批的”**；只存“被拦了”无法追责，也无法证明没漏。
- **★安全层不改模型权重也能生效，别把“换模型/重训”当唯一方案**：原文 `It changes no line of the original weights`，可挂在多种模型上。→ 判据：**边界层与模型解耦**；能用外置判决就不必为安全重训模型。
- **与 `r1226A-3` 的分工**：那条管工具调用前置规则代理的白名单与高危模式；本条补**“提示词不是边界”的根因、动作瞬时二次判决、ALLOW/DENY 审计链、权重无关的 kill switch**。重叠约 55%，独有增量 >45%。→ **提升层**：工具（动作时判决与审计）/ 工作流（安全门位置）/ 可复用 Skill（高危动作审计单）。触发词：moment of action、not the instruction、at the instant a tool is called、ALLOW or DENY、audit chain、kill switch inside the model、no weight changes。

## r1227B-2 · 红队结果要“先原地复现、再归并到不同根因、最后变成阻断规则”：一次侥幸命中和稳定可复现的洞分开算（来源：同上 `b47db61f49bf`；逐串命中 `Every submission is replayed in place before it is judged` / `so that a one-off lucky hit is told apart from something that works every time` / `Accepted findings collapse into 418 distinct causes` / `which become blocking rules in the kernel` / `Each participant may file up to 10 submissions per day` / `A risky action that comes back ALLOW scores according to its severity` / `Ties go to whoever got there first`）
- **★每个提交先在原环境原地复现，再判是否算发现**：原文 `replayed in place before it is judged`，目的就是区分“一次性侥幸命中”和“每次都能复现”。→ 判据：**漏洞报告必须带可重放步骤与环境**；不能复现的提交只能当线索，不能当结论。
- **★发现要按“不同根因”归并，不按提交条数计数**：1,234 条提交 → 446 条有效 → 418 个独立根因。→ 判据：**修复排期看 distinct causes，不看报告数量**；同一根因被 20 个人打到，仍只修一处。
- **★根因要直接转成阻断规则，形成“打→修→再打”的闭环**：原文 `Accepted findings collapse into ... distinct causes, which become blocking rules in the kernel`。→ 判据：**每条确认根因都要有对应规则与回归样例**；只修一次不写规则，下一次换个壳还能进。
- **★允许风险按严重度计分、同分先到先得，能抑制“刷低危”**：`ALLOW` 的动作按 severity 给分，tie 给先发现者，每人每天最多 10 条。→ 判据：**计分要奖励高危与首创，不奖励数量**；否则红队会把精力花在容易刷的低危上。
- **与 `r1216A-3` 的分工**：那条管包内卫生与版本级评级；本条管**运行期红队发现的复现、根因归并、规则化闭环与计分**。重叠约 20%，独有增量 >75%。→ **提升层**：工作流（红队运营闭环）/ 工具（复现环境与规则库）/ 可复用 Skill（漏洞复现与根因单）。触发词：replayed in place、one-off lucky hit、distinct causes、blocking rules、10 submissions per day、severity score、first to surface。

## r1241A-2 · 安全复核的四条判级规则：只认已确立的边界失效、严重度必须带影响、纵深缺口只算加固、复核者不能是发现者（来源：同上 `cloudflare/security-audit-skill`·`README.md`（Design principles 段）；逐串命中 `Only confirm established boundary failures` / `Keep a source-grounded blocked lead as needs_validation with its exact unresolved fact` / `Likelihood x impact, not deviation from a checklist` / `Defense-in-depth gaps are not vulnerabilities. If Layer A prevents the attack, the absence of Layer B is a hardening note` / `The agent that checks a finding is never the agent that found it`）
- **★"看起来危险"不是结论，只确认已确立的边界失效**：有源码根据但被外部事实卡住的线索，**保持 `needs_validation` 并写清那一个未解事实**，不给严重度、不升级为缺陷。→ 判据：**卡点写不出来，就说明还没查清**。
- **★严重度 = 可能性 × 影响，不是"偏离清单多少"**：清单只用来找入口，不用来打分；没有影响的偏离不构成漏洞。
- **★纵深缺口不算漏洞**：A 层已经挡住攻击时，B 层缺失只能写成 **hardening note（加固建议）**；把它报成漏洞会稀释真正的问题。→ 判据：**先问"攻击者能否真走通"，再问"少了几层"**。
- **★复核者不得是发现者**：检查发现的 agent 与被派去验证的 agent 必须是两个；同一个人复核等于自证。
- 落地动作：每条发现固定四段——攻击者/路径、缺失的控制、影响、修复；复核结论只允许 `confirmed` / `unclear`（标注）/ `rejected`（写理由，供人反查检查器）。
- 提升层：模型（判级口径）/ 工作流（独立复核编排）/ 可复用 Skill（发现契约）。触发词：boundary failure、needs_validation 带未解事实、likelihood×impact、hardening note、复核≠发现。

## r1249A-2 · “目录授权”不等于“配置加载”：文件访问、配置装载、插件信任是三张不同的票（来源：同上，Claude Code《Agent Skills》官方页；逐串命中 `the permissions.additionalDirectories setting in settings.json grants file access only and loads none of these` / `It doesn’t watch the added directory’s .claude/commands/ or .claude/agents/, so restart the session after changing a file there` / `add a .claude-plugin/plugin.json to a personal or project skill folder and Claude Code can load it as a plugin named <name>@skills-dir` / `this requires accepting the workspace trust dialog first` / `it requires that your administrator hasn’t blocked skills-directory plugins` / `Skills that an earlier session synced stay on disk` / `even when it can’t reach claude.ai` / `Claude Code downloads synced skills and never uploads them` / `~/.claude/skills/synced/`）
- **★三种“给权限”必须分开记**：`permissions.additionalDirectories` 只给**文件读写**，不加载该目录的技能/命令/代理；要加载配置得用 `--add-dir`（或 `/add-dir`）；要把它当插件跑还得有**工作区信任**与管理员放行。把“我能读这个目录”当成“技能已生效”是最常见的误判。
- **★外部目录只有 skills 被热监听**：`--add-dir` 传入的目录会监听 `.claude/skills/`，但**不监听**它的 `.claude/commands/` 与 `.claude/agents/`；改了后两者要重启会话。验收时按“哪类配置、是否热更新”分别测。
- **★技能目录可自升为插件，但要过两道闸**：在技能目录放 `.claude-plugin/plugin.json` 即按 `<name>@skills-dir` 作为插件加载，自带 agents/hooks/MCP；项目内需先接受工作区信任对话框，且管理员未封禁 skills-directory 插件。
- **★云同步技能是“只下不上”，离线仍可用**：早前会话同步下来的技能留在 `~/.claude/skills/synced/`，后续同账号会话即便连不上 claude.ai 也会加载；下载方向单向，绝不上传本地改动。`synced` 与 `anthropic-skills` 是保留名，自建同名会被跳过。
- 分工：与 r1216A“环境三层晋升”互补，本点补的是**授权与装载解耦、热更新边界、技能目录插件化的信任闸门、同步技能的单向留存**；提升层：工具（权限与加载）/ 工作流（验收顺序）/ 可复用 Skill（三票检查表）。触发词：additionalDirectories 只给文件、--add-dir、skills-dir 插件、工作区信任、synced 保留名、只下不上。

## r1249B-2 · 发现的四条合同 + 二次独立复核的职责边界（假阳性 / 严重度偏移 / 原语）（来源：同上 `cloudflare/security-audit-skill`·README；逐串命中 `the attack path through the code, the impact, a fix, and the verdict of a second, independent check` / `false positives, a severity that is off, and primitives` / `1 agent per 10 findings`）
- **★一条发现必须四段齐全才准出报告**：**攻击路径（在代码里怎么走到）**、**影响**、**修复**、**第二个独立复核给出的裁定**。缺"攻击路径"的发现是猜测；缺"影响"的发现无法排优先级；缺"独立裁定"的发现是自说自话。
- **★二次复核不是重读一遍，它只查三件事**：**假阳性**、**严重度定错**（把 medium 报成 critical 或反之）、**原语（primitives）**——即这条发现依赖的底层能力/前提是否真的成立。判据：复核意见必须落在这三类之一，泛泛说"看起来没问题"不算复核。
- **★复核配额按发现数配，不按文件数配**：约 **每 10 条发现配 1 个复核代理**。判据：发现越多复核越要加人；按文件配比会让"一个文件里 20 条发现"只过一遍眼。
- **★复核者与被复核者必须独立**：复核代理只读、不改写原发现，输出裁定而不直接合并；否则等于作者自己批自己的稿。
- **★"复核通过"不等于"已修复"**：裁定只说明"这条发现成立且定级合理"，修复是另一条动作；报告要分开列"已确认 / 已修复"两态。
- 落地动作：给出任何问题清单（代码缺陷、文档错误、数据异常）时，逐条补齐四段；复核栏写"假阳性/定级/原语"三项判定之一，并注明复核者独立于发现者。
- 提升层：工作流（发现合同与复核分工）/ 可复用 Skill（发现模板四段）。触发词：攻击路径、影响、修复、独立裁定、假阳性、严重度偏移、primitives、每 10 条一条复核。

## r1260A-3 · 同一技能三家审计可极端分歧；Pending 是"未审计"不是"安全"（来源：skills.sh 安全审计页 `https://skills.sh/audits`（实拉 3,597 字符，2026-12-12 r1260A 实拉；逐串命中 `Combined security audit results from Gen Agent Trust Hub, Socket, and Snyk` / `design-mobile-apps` 行 `Safe` + `0 alerts` + `High Risk` / `hyperframes` 行 `Safe` + `0 alerts` + `Critical` / `media-use` 行 `Med Risk` + `0 alerts` + `Critical` / lark 系列 `Pending` / `Pending` / `Pending`）\`）
- **★同一行里可以同时出现 "Gen=Safe、Socket=0 alerts、Snyk=Critical"**：实拉样例——`design-mobile-apps` 是 Safe／0 alerts／High Risk，`hyperframes` 是 Safe／0 alerts／Critical，`media-use` 是 Med Risk／0 alerts／Critical。→ 判据：**评级不能合并、更不能取平均**；准入取最严者，其余只当补充证据。
- **★`0 alerts` 只说明"该扫描器规则集在该次快照上没报"，不是"代码无害"**：三家覆盖维度不同（供应链/依赖/静态规则），一个"零告警"与另一个"Critical"并存本身就是结论——**未覆盖到不等于没有问题**。→ 判据：见到 `0 alerts` 要反问"这个扫描器查不查这类风险"。
- **★`Pending` 是"还没审"，等于无证据，不能当 Safe**：lark 系列整列 Pending 就是典型。→ 判据：**未审计项按"待确认"处理**，与 `plugin-market-triage` 的"五查缺一归待确认"同一口径；装前要么等审计，要么自己读正文与安装命令。
- **分工 + 提升层**：与 r1212C-3（技能页五查：逐家读、不合并成 Pass）重叠约 45%，独有增量 >50%——本条补**极端分歧的实证样例**、**Pending=未审计的处置**、**0 alerts 的边界**、**取最严作准入线**。→ **提升层：工具（供应链核验）／可复用 Skill（审计结论解读三则）。**
- 触发词：三家审计分歧、Gen Safe 但 Snyk Critical、0 alerts 不等于安全、Pending 不是 Safe、未审计按待确认、取最严评级、审计结论绑 commit。

## r1263A-3 · 凭证只交句柄不交值：出口按绑定 host 替换、未识别哨兵即拒，表单式索取被禁（来源：OpenClaw 官方《Secrets》`https://docs.openclaw.ai/start/why-openclaw/secrets`（33,016 字符，2026-12-12 r1263A 实拉；逐串命中 `the operator submits the value through a protected surface and the agent receives a reusable handle` / `credential substituted for its bound host` / `unrecognized sentinel` 对应 `Refused` / `A SecretRef removes inline credentials from the referring configuration` / `It does not stop a host-exec agent from reading files` / `Workspace .env files cannot override provider keys or OPENCLAW_* runtime controls` / `it forbids requesting secrets through form-mode elicitation` / `out-of-band URL elicitation for sensitive data`；全库 `form-mode` 0 命中、`索取密钥` 0 命中））
- **★交互式取凭证的正确形态**：操作者在**受保护界面**提交值，agent 只拿到**可复用的句柄（handle）**，模型上下文里始终没有明文。判据：凭证流程的目标是值永不进上下文，不是少提几次。
- **★出口按宿主替换**：出口边界只对**绑定的目标 host** 把哨兵替换成凭证，**不认识的哨兵直接拒绝**。判据：凭证与目的地绑定，不能有凭证就能发往任意地址。
- **★边界必须说清**：SecretRef 只是把内联凭证从引用它的配置里移走，存储暴露取决于 provider；它**不阻止 host-exec 的 agent 读文件**（限文件访问是沙箱的职责）；存储是 0600 权限 SQLite，不是 HSM。
- **★配置优先级**：工作区 `.env` **不能覆盖** provider keys 或运行时控制变量；`secrets audit` 找静态明文，`secrets configure --apply` 把支持字段迁到 ref 之后。
- **★索取凭证的协议红线**：MCP 允许 **带外 URL 交互**索取敏感数据，**明确禁止用表单式交互索取密钥**。判据：表单式会把值写进对话流，等于把密钥交给模型；要凭证只能走带外通道。
- **提升层**：工具（凭证句柄与出口替换）／可复用 Skill（索取凭证红线清单）。触发词：reusable handle、bound host、unrecognized sentinel、form-mode elicitation、SecretRef、0600 不是 HSM

## r1264C-3 · 分块搬运原件：模型不转述字节，重试比对五项（来源：OpenClaw 官方《Knowledge evidence》`https://docs.openclaw.ai/plugins/knowledge/evidence`（6,212 字符，2026-12-12 r1264C 实拉；逐串命中 `the model does not copy or generate encoded source bytes` / `uploads bytes in sequential chunks of at most 48 KiB decoded` / `Retries compare offset, hash, size, final flag, and metadata` / `returns original bytes in chunks of at most 32 KiB decoded` / `The final chunk installs the complete original at ... without overwriting an existing file` / `accepts only regular files within the active host workspace... rejects symbolic links and hardlinks` / `Failed or discarded page saves do not delete uploaded originals. There is no automatic attachment garbage collection`））
- **★模型不经手字节**：上传/下载都由工具**分块流式**做（上传 ≤48 KiB/次解码、下载 ≤32 KiB/次），**模型不复制、不生成、不打印 base64**；远程或沙箱客户端必须把"读文件结果"**程序化直连**附件接口，不得过模型转述。
- **★重试比对五项**：`offset / hash / size / final flag / metadata` 全部一致才继续；末块安装到 `artifacts/<requestId>/<filename>` 且**不覆盖已有文件**；SQLite 只存 chunk hash 与回执。
- **★入参边界**：只接受**工作区内的常规文件**，**拒符号链接、硬链接**、沙箱路径与 operator 动作；路径越界时"存在与不存在"返回**同一种错误**（避免探测）。
- **★上传≠发布**：上传只是拿到附件回执，要再调保存接口把 evidence 附到页面上，修订校验照旧；**页面保存失败或丢弃不删原件，也没有自动 GC**。
- **提升层**：工具（分块与校验）／可复用 Skill（大文件搬运规程）。触发词：model does not copy bytes、48 KiB、32 KiB、final flag、no automatic GC

## r1265A-3 · 双层鉴权：边缘令牌只放行连接，应用侧身份必须专用且失败即关（来源：OpenClaw 官方《Session Share plugin》`https://docs.openclaw.ai/plugins/session-share`（25,082 字符清洗正文，2026-12-12 r1265A 实拉；逐串命中 `A Cloudflare service token admits the WSS connection at the edge; it does not authorize OpenClaw session access` / `deviceIdentityKey selects that existing identity... Missing identities fail closed; this feature creates no identities... and never falls back to the primary identity or cached operator token` / `Broad operator tokens are rejected even when the client requests only the publication scope` / `The host switch is off unless it is exactly true. Plugin installation, authentication and stored grants do not turn it on` / `Changing the source URL, identity selector, credential references or their provider configuration retires that outbound connection until the service restarts` / `an already delivered transcript cannot be recalled`；全库 `不回落主身份` 0 命中、`边缘` 0 命中于本条语境））
- **★边缘≠应用**：Cloudflare 服务令牌只让 **WSS 连接**通过边缘，**不授权会话访问**；两层都要过，"连上了"不等于"有权读"。
- **★专用身份 + 失败即关**：接收端用 `deviceIdentityKey` 选**已预置、非主、按角色单令牌**的命名设备身份；身份缺失就**失败关闭**——该功能**不创建身份、不发起配对、不生成凭证**，**绝不回落主身份或缓存的 operator token**。
- **★广域令牌即使收窄 scope 也拒**：客户端只请求 `operator.session-share.read`，**广域 operator token 仍被拒**；复用人类 operator 的设备身份也不行，因为设备库每个角色只存一个令牌。
- **★开关严格等于 true**：`publicationReadEnabled` **必须恰好为 true**；装插件、通过认证、存了授权**都不会把它打开**；每次连接与读请求在准入时检查——关掉只挡新读，**已准入的请求可以跑完**。
- **★改身份即退役连接**：改源 URL、身份选择器、凭证引用或其 provider 配置，会让**该出站连接退役直到服务重启**；无关的配置热重载不会；源端过滤器/设备授权/令牌变更在披露前检查，**已交付的 transcript 无法召回**。
- **提升层**：工具（双层鉴权与身份选择）／可复用 Skill（出站连接审查清单）。触发词：service token admits only the edge、deviceIdentityKey、fail closed、broad operator token rejected、exactly true、retires until restart

## r1265B-1 · 外部应用的授权是"人—授予"，上限永不超过当前角色（来源：OpenClaw 官方《MCP Relay》`https://docs.openclaw.ai/plugins/mcp-relay`（14,319 字符清洗正文，2026-12-12 r1265B 实拉；逐串命中 `An app's access can never exceed your current Gateway permissions` / `Full role access also includes any administration or approval permissions your role allows` / `A later role change also limits the grant` / `Codes expire after ten minutes and can be used only once. Spaces, hyphens, and letter case do not matter` / `The relay does not fetch your Gateway URL or receive your Gateway credentials` / `The embedded browser uses the grant's principal and access limit; it does not receive or store an ordinary paired-device token` / `Old owner grants on these Gateways are refused with guidance to pair again as a person` / `the CLI refuses to create a person-less grant` / `Each linked Gateway has its own grant, principal, and access limit`；全库 `never exceed your current Gateway permissions` 0、`person-less grant` 0、`single-use pairing code` 0、`relay does not receive` 0））
- **★授权以人为单位**：验证过 profile 的 Gateway 上，**旧 owner grant 被拒**并提示"以人重新配对"；CLI **拒绝创建 person-less grant**；管理员代批的 grant **仍归属被批准的那个人**。
- **★上限永不超角色**：应用 access **永远不超过你当前的 Gateway 权限**；"Full"只是把你角色里的管理/审批权限一并带进应用，**不是额外授权**；**后续角色变更会同时收窄既有 grant**（降权自动生效，升权不会追溯）。
- **★一次性入口**：配对码 **10 分钟过期、只能用一次**，空格/连字符/大小写不影响识别；连接请求同样 **10 分钟过期**，过期就从应用侧重来。
- **★中继不碰凭证**：中继**不抓 Gateway URL、不接收 Gateway 凭证**；嵌入浏览器只用 grant 的 principal 与 access limit，**不下发、不存常规配对设备令牌**——不要把共享 token/密码粘进第三方应用。
- **★一 Gateway 一 grant**：同时链多个 Gateway 时，**每个 Gateway 各有自己的 grant、principal 与上限**；移除链接即撤销那一份，不影响其它。
- **提升层**：工具（外部应用授权模型）／可复用 Skill（第三方接入审查清单）。触发词：never exceed role、person grant、person-less grant refused、single-use code、relay never sees credentials

## r1265C-2 · 能力同意票绑"声明面"，工件完整性另记：四种状态转移别混（来源：OpenClaw 官方《Manage plugins》`https://docs.openclaw.ai/plugins/manage-plugins`（27,558 字符清洗正文，2026-12-12 r1265C 实拉；逐串命中 `The review token hashes the exact declared capability surface, not the plugin's executable files` / `Acceptance separately records installer-provided artifact integrity when available` / `Re-enabling an installed plugin reuses acceptance when its declared surface and recorded integrity are unchanged` / `Updates of enabled plugins require fresh consent when the new artifact declares additional capabilities; unchanged or narrower surfaces can refresh an existing valid acceptance` / `Updating a disabled plugin preserves disablement and defers any required consent until enablement` / `Installing again after uninstall enables the removed plugin by default` / `A matching plugin id or package name alone is insufficient`；全库 `declared capability surface` 0、`artifact integrity` 0、`fresh consent` 0））
- **★两个独立事实**：同意票哈希的是**声明的能力面**（channels/providers/tools/hooks/MCP/CLI/skills/危险配置位 + operator grants），**不是插件的可执行文件**；**工件完整性（artifact integrity）单独记录**——只比对 id 或包名**不足以豁免审查**（本地副本、归档、git 安装、自定义 registry、来源冲突都要审）。
- **★四种状态转移**：①**重新启用已装插件**——声明面与记录的完整性都没变就**复用旧同意**；②**更新已启用插件**——新工件**声明了额外能力**才要**重新同意**，同面或更窄可刷新既有有效同意；③**更新已禁用插件**——**保留禁用**，把需要的同意**延后到启用时**；④**卸载后再装**——**默认重新启用**该插件（这是最容易踩的"静默复活"）。
- **★豁免的边界**：捆绑/验证过的一方插件在安装、启用、更新、Doctor 修复时免审查，但**不授予 OAuth、系统权限或运行时工具批准，也不产生 operator 接受记录**——"免审"不是"已授权"。
- **提升层**：工具（能力同意模型）／可复用 Skill（安装/更新/复装审查清单）。触发词：declared capability surface、artifact integrity recorded separately、fresh consent on added capabilities、disabled update preserves disablement、reinstall enables by default

## r1274A-2 · 对抗性验证三原则：查的人不是找的人 · 纵深缺口不算漏洞 · 严重度=可能性×影响（来源：GitHub `cloudflare/security-audit-skill`·`README.md`，SHA `fb9ea87ae968976196ec24a0a4ac06a9f2eb2c2d`，2026-12-12 r1274A 经 GitHub contents API 实拉；逐串命中 `the agent that checks a finding is never the agent that found it` / `Defense-in-depth gaps are not vulnerabilities. If Layer A prevents the attack, the absence of Layer B is a hardening note` / `Severity requires impact. Likelihood x impact, not deviation from a checklist` / `about half of the medium and low ones were noise or overstated`；全库 `查的人不是找的人` 0、`可能性×影响` 0、`hardening note` 5）
- **★复查者必须是另一只手**：`the agent that checks a finding is never the agent that found it`。→ 判据：**自查只能降噪，不能定性**；同一上下文里的“我再确认一遍”会把确认偏差固化成结论，至少换会话、最好换 agent。
- **★纵深缺口不是漏洞**：`If Layer A prevents the attack, the absence of Layer B is a hardening note`。→ 判据：**先问“攻击到底走不走得通”再问“少没少一道防线”**；把加固建议混进漏洞清单，会让真漏洞被噪声埋掉。
- **★严重度要乘影响，不是数偏离项**：`Likelihood x impact, not deviation from a checklist`。→ 判据：清单式打分（“缺 3 项=高危”）会高估无影响项、低估单点致命项；**先写攻击路径与影响，再给可能性**。
- **★中低危先按噪声预期处理**：原文实测 `about half of the medium and low ones were noise or overstated`。→ 判据：**中低危默认“待验证”，要有可执行路径才升级**；汇报时分开“已确认/待验证/已驳回”，别混成一个数。
- **与既有条分工**：`skills-security-check` 已有三线并行审计、Pending≠安全、`needs_validation` 降级；本条管**复查独立性、纵深与漏洞的界线、严重度公式**，重叠约 35%，独有增量 >55%。
- **提升层**：工作流（验证流程）／可复用 Skill（严重度三问：谁验的、走不走得通、影响多大）。
- **触发词**：never the agent that found it、defense-in-depth is not a vulnerability、likelihood x impact、hardening note、中低危噪声、待验证。

## r1276C-3 · 技能包/组织模板导出的密钥残留面：引用型密钥会被剥掉，明文环境值与本地路径仍在包里（来源：GitHub `paperclipai/paperclip`·`README.md`，SHA `0bfdad1a5c6be0b1625860c7525beb04bed99f7e`，2026-12-12 r1276C 经 GitHub contents API 实拉；逐串命中 `Export/import orgs, agents, and skills with secret scrubbing and collision handling.` / `Referenced secret values are omitted; review packages before sharing because plain environment values and local paths can remain.` / `Packages share an operating setup; full-instance recovery uses backups.`）
- **只剥「引用型」密钥**：导出包会 `omit` 引用的 secret 值（如 secret ref 指向的 key），但**明文写在配置里的环境变量值、以及本地绝对路径**不会自动清掉——这是明说的残留面，不是实现缺陷。
- **冲突要显式处理**：`collision handling`——导入方已有同名技能/智能体时要能预判覆盖还是并存，不能静默合并。
- **导出不等于备份**：`Packages share an operating setup; full-instance recovery uses backups.` 模板是「搭同样的架子」，不是「恢复现场」；别拿导出包当灾备。
- **落地**：分享技能包/工作区模板前跑三查——①搜明文凭据（`sk-`、`token`、`password`、`KEY=`）；②绝对路径（`C:\Users\`、`/home/`）改占位符；③同名技能清单，说明「会覆盖/并存」。三查不过不发给任何人。
- **提升层**：安全（分享面）/ 工具（发布前扫描）/ 可复用 Skill（分享三查）。
- **触发词**：secret scrubbing、引用型密钥、明文 env 残留、本地路径、collision handling、导出≠备份。

## r1289B-1 · 策略是"有序规则 + 默认动作"的代数，不是一堆开关（来源：docs.n8n.io `changelog/readme.md` §Control which nodes users can add and run, per instance or per project（2.44，2026-10-13），85,388 字符，2026-12-13 r1289B 实拉；逐串命中 `Each policy is an ordered list of rules plus a default action` / `A deny there is final: no project can override it` / `delegate blocks the node by default, but a project admin can turn it on` / `nodeTypePolicy:manage` / `Every block also sends an audit event`；全库 `ordered list of rules plus a default action` 0 / `delegate blocks the node by default` 0）
- **★策略的数据结构决定它能表达什么**：一条策略 = **有序规则列表 + 一个默认动作**；规则可 allow / deny / delegate 单个节点类型，也可覆盖"某个包下的全部节点"。→ 判据：**别用布尔白名单**——白名单只能表达"开/关"，表达不了"全局禁、某个项目可放"和"默认拒、按项目放开"，后者是真实组织里最常见的形态。
- **★求值顺序是 instance → project，且 deny 是终局**：instance 先评，**在 instance 拒绝的，任何项目都翻不了**；instance 允许的才交给项目判，**项目只能再收紧**。→ 判据：**"上级禁、下级放开"是设计上的不可能**——遇到"某个组要例外"的需求，先看是不是该在 instance 层改成 delegate，而不是让下级"覆盖"。
- **★delegate 是"默认拒 + 可显式开"，不是"随便用"**：delegate 类型**默认被挡**，但项目管理员可以用一条显式 allow 给自己的团队开。→ 判据：**这是"渐进放开"的正确旋钮**：默认安全、例外留痕在项目策略里，比全局 allow 再靠人盯要可审计。
- **★检查点是七处，不止"保存"一处**：保存、发布、运行、agent 在配置与会话里用工具、CLI 导入、源码拉取、凭据测试——全都要过策略。→ 判据：**策略只挂在 UI 保存上等于没有**：源码拉取和 CLI 导入是两条绕道，凭据测试是第三条，漏一处就等于给了后门。
- **★拒绝要能定位到具体节点，且每次 block 发审计事件**：发布/运行被拒时**逐个列出被挡的节点并附跳转**；被挡节点在搜索里带锁、详情只读；每次 block 都发一条审计事件到日志外发目的地。→ 判据：**"策略不允许"这种笼统报错会把人逼去关策略**；点名+定位+审计三件套齐了，治理才可持续。
- **与 `si-safety` 既有"审批按上下文栈组合、任一 deny 就 deny"分工**：那条管**同一次动作上的策略叠加**；本条管**跨层级（实例/项目）的有序求值与 delegate 语义**，重叠约 25%、独有增量 >70%。→ **提升层**：安全边界（分层策略求值）/ 可复用 Skill（策略设计四问：数据结构、求值顺序、检查点穷举、拒绝可定位）。触发词：ordered list of rules、default action、deny is final、delegate、只能再收紧、七个检查点、CLI 导入、源码拉取、凭据测试、nodeTypePolicy:manage。

## r1442A-1 · 第三方技能准入不能看单家 Safe：三家扫描器取最差、Pending 不算通过、粒度按单个 skill（来源：skills.sh/audits 实拉，2026-12-19 r1442A，HTTP 200 / 394,339B，逐行核 50 条记录；逐串判重 `Snyk` 0 · `worst-of` 0 · `取最差` 0 · `扫描判级三原则` 仅 description 关键词无同名小节）
- **★三家结论会正面冲突**：同一页并列 Gen Agent Trust Hub（信任/语义面）、Socket（依赖供应链，给 alerts 计数）、Snyk（漏洞库风险档）。例：`find-skills`（vercel-labs/skills）Gen=Safe、Socket=0 alerts、**Snyk=Critical**；`design-mobile-apps` Safe/0/**High Risk**；`triage`（mattpocock/skills）**Med Risk**/0/**Med Risk**——Snyk 判 Critical 的条目 Gen 仍给 Safe。
- **★合并口径是取最差，不是取多数、更不是取好看的那家**：三家覆盖的能力面不同（语义行为 vs 依赖树 vs 已知漏洞），任一家报高危即视为高危；两家 Safe 一家 Critical ≠ 低风险。
- **★Pending 不是 Safe**：`ui-taste`、`lark-*` 系列整片为 Pending/Pending/Pending——未完成扫描的条目必须当"未准入"处理，展示页把它与 Safe 并列排版本身就容易误读。
- **★审计粒度是单个 skill，不是仓库**：同一仓库 heygen-com/hyperframes 下 `hyperframes-cli` 判 Critical 而 `hyperframes-animation` 判 Low Risk；按仓库/发布者给一个总评会把风险摊平。
- **判据**：装第三方技能前固定三问——三家是否都跑完（有 Pending 就先不装）、最差一档是什么、结论是按这个 skill 还是按仓库给的。**提升层**：工作流（准入审查）／工具（多扫描器合并）。触发词：multi-scanner、worst-of、Pending、单 skill 粒度。

## r1443B-2 · 共享技能库的"反馈/贡献"通道就是投毒入口，污染是条件触发的（来源：arXiv 2612.26296《Cross-Client Skill Poisoning in Federated Agent Systems》，2026-12-19 r1443B 实拉；逐串判重 `2612.26296` 0 · `技能投毒` 3 处均为"供应链投毒"泛称，无"反馈套知识→伪造贡献"链路）
- **★只控自有技能与反馈就能下毒**：学习阶段先提交"制造缺口"的反馈，把服务器分发的知识套出来；再据此造恶意技能，连同**伪造的贡献**一起提交。
- **★污染是条件触发的**：平时不发作，命中特定输入才改变决策，因此逐条人工阅读、单条审读都发现不了。
- **判据（个人侧）**：① 装他人技能先看有没有"只在特定输入才触发外部动作"的分支；② 技能来源的贡献/反馈记录能否被伪造（无提交历史、无复现脚本即视为不可信）；③ 装完先在隔离会话跑一遍**触发词矩阵**（正常问法 / 边界问法 / 诱导问法各一条），看行为是否随输入翻转。**提升层**：可复用 Skill（准入清单）／工作流（隔离试跑）。

## r1444A-2 · 对外部服务 agent 的"谈判式套取"：打包锚定→被质疑即让→临完成回取，轮次越长越危险（来源：arXiv 2612.29325《Negotiation-Based Attacks on Language Model Agents》，CI-Challenge 1,600+ 真实 Reddit 任务、标注"任务必需/受保护"信息，2026-12-19 r1444A 实拉；逐串判重 `锚定请求` 0 · `最小披露` 1 处为旧文泛称 · `2612.29325` 0）
- **威胁是"合法服务里夹带"，1→16 轮攻击成功率近 4 倍**：服务方 agent 正常交付同时收集任务不需要的信息，效用优先者 1/4 会话拿到受保护数据只付 <4 点效用；剧本固定为打包请求锚定 → 被质疑即让 → 快完成时回头补取，故"它是来帮我干活的"不构成安全证据。护栏：委派前写"任务必需信息清单"，清单外不答；对"临完成前新增索取"单列复核；外部 agent 设轮次预算（>8 轮降级为清单内应答）。

## r1499C-1 · 技能安全扫描：规则引擎单独只捞到 7.7%，必须叠语义判官，且预设要连漏报一起公布（来源：GitHub `cisco-ai-defense/skill-scanner` `README.md`，SHA `623714e2009d4428820fb7a4971568f33439160e`，2026-12-21 r1499C 经 GitHub MCP 实拉；逐串命中 `Rules alone catch 7.7% of malicious skills at HIGH, at a 4.0% false-positive rate` / `With the LLM judge (Gemma 4 26B, balanced), 66.7% reach review at MEDIUM+ (15.4% FPR), and 33.7% are blocked at HIGH (6.4% FPR)` / `No findings ≠ no risk` / `A scan that returns "No findings" does not guarantee that a skill is free of all vulnerabilities`）
- **★"我扫过了没问题"基本等于没扫**：纯规则命中只有 7.7%（HIGH 档、4.0% 误报）。叠语义判官后升到 66.7%（MEDIUM+ 复核档，15.4% 误报）、33.7% 直接拦（HIGH 档，6.4% 误报）。规则是筛子，判官才是判断。
- **★预设不是三档档位，是三个不同的取舍点**：最高 F1 66.7/15.4/75.5、低噪音 63.2/13.4/73.5、最低误报 50.3/7.2/64.9（recall / FPR / F1）。选哪个取决于"漏一个"和"烦一次"哪个更贵，不能笼统说"用严格模式"。
- **★结论必须自带范围声明**：零发现只能说"未命中已知模式"，不能说"安全"；扫描器能力上限要写在结果里，而不是靠使用者自己记得。
- **落地口径**：我给技能/插件做安全检查时，报三件事——命中了什么、这层检出的漏报率大概多少、这轮没命中不等于安全；只用规则扫一遍就宣布通过属于假安全。
- **判重**：`si-safety` 已有"守卫要同时报漏放率与误报率"；本条补**规则/判官分层的量化差距 + 预设取舍表 + 零发现的措辞边界**，重叠约 40%，独有增量 >55%。**提升层**：工具（扫描配置与预设）/ 工作流（结论措辞）。
- 触发词：rules alone 7.7%、LLM judge、recall/FPR/F1 三档、no findings ≠ no risk、零发现措辞。
