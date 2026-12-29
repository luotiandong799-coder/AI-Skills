---
name: prompt-surface
display_name: 模型可见文本分配
version: 1.5.48
modules: CI,OI,SI
agent_created: true
module: CI
description: 决定提示词各段归属层：单工具用法进 schema description、跨工具关系进系统段、第三方工具规则进高可信 harness 段。适用：新增系统段、补工具说明、排查「工具裁掉但说明还在」、注入图层治理（三层开关、白名单默认关闭、送达验证 selfcheck/diagnose/probe/reanchor）。不适用：编写用户文档或 README（转 doc-for-agents）。
---
# 模型可见文本分配
**一句话结论：一段话写错层不是排版问题——写进系统段的单工具说明会在工具被裁掉后继续发送，写进工具描述的关系指导则随工具一起消失；分层依据是"这段话管几个工具"和"它管的是谁提供的工具"。**
## 注入图层治理（合并自 dsh-purge-community 1.8.23：README.zh-CN.md L82-107/L196-265、docs/granular-injection.md L24-67、docs/compaction-guard.md L23-27；本机桥互指 dsh_sync.py）

1. **三层开关**：`layers.main / boost / protocol` 各自独立；总开关 `enabled: false` 压过一切；**不写的层保持开启**（只关你关心的那层，其余不变）。`excludeSessions` 按会话 id 精确排除（区分大小写、不做子串匹配），命中=该会话三层全不注入；会话 id 拿不到（如 context 缺失）不触发排除、避免误伤；子 Agent 用自己的会话 id 判定。
2. **预设白名单默认关闭**：白名单按精确预设 ID 记住选择；空名单不启用任何会话；未选 / 新建 / 无法识别的预设默认不启用；身份不明不注入；切换范围不打开已关闭的注入总开关。
3. **送达验证四命令**：selfcheck（逐层状态与证据，不适用项单独标注）→ diagnose（锚点漂移诊断，给出文件、行号与候选落点）→ probe（生成运行时探针，验证注入确实送达模型）→ reanchor（把确认过的新锚点钉成本地覆盖，可撤销）。**本机桥**：`~/.dsh/prompt-inject.md` 的 md5 锚点由 `python _tools/dsh_sync.py` 的 check_inject 校验（8 锚点 + md5）；改过 AGENTS 而注入内联段未重生成时直接报 DRIFT（真身：AGENTS §0.14/§0.17）。
4. **备份回滚证据纪律**：应用 / 安装 / 回滚前自动快照（保留原文件与校验清单）；命令退出码非零即失败；dry-run 成功、备份存在或市场卡片出现都**不是**安装成功证据；回滚优先用安装前备份。
5. **压缩失败记录纪律**：只记明确的摘要拒绝（CONTENT_REFUSED 与供应商 content_filter）；超时 / 限流 / 普通网络故障不计；最多 64 条、不含正文与原始错误；后续压缩成功即清除该会话记录；关闭功能不删已有文件。

全文证据见 references/knowledge-base.md §dsh-purge-community-注入治理。

## r1344C-1 · 单个工具的用法写进它自己的 schema description，不写进系统提示段（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/core-guidelines/prompt.md`，SHA `58af06663209fafa80d4ae1fed86782b485f5d79`，2026-12-15 r1344C 经 GitHub MCP 实拉；逐串命中 `One tool's usage lives in one place, next to its parameters, instead of being split between the tool schema and a separately named and ordered system prompt section` / `A tool's description is added, removed, and filtered with the tool. A section follows the tool set only when its text callback reads toolSet` / `otherwise a step whose tool set excludes the tool still sends the section` / `The model reads a tool's usage together with the tool it applies to`）
- **★三个收益一次拿到**：用法与参数在同一处（不用在 schema 和另一个具名有序的段之间来回找）；描述随工具的增删与过滤一起变；模型读到用法时就读到它所适用的那个工具。
- **★系统段不自动跟随工具集**：段的文本只有在回调里**读 `toolSet`** 时才会随工具集变化——否则某个步骤把该工具过滤掉了，段里的说明照样发送。
- **★判据**：为一个工具新建一个具名段（还自带 order 与生命周期）⇒ 工具被裁掉后"说明还在、工具已无"；同一句用法在两处维护 ⇒ 改一处漏一处。
- **★提升层**：工具（schema 描述面）+ 工作流（上下文按工具集裁剪）。**与 `wb-context-compressor` 分工**：那边管"什么进常驻、什么按需"，本条管"同一段话该落在哪一层"。触发词：tool description、single-tool guidance、toolSet-aware section、description follows tool。
## r1344C-2 · 跨工具的关系指导才进系统段；跨调用习惯留在该工具自己的段（来源：同上；逐串命中 `Guidance about the relation between two or more tools belongs in a system prompt section` / `such as "read a file before you edit it" or "use search for ordinary navigation and lsp when textual matches are ambiguous"` / `A habit that applies across calls of one tool, such as checking the bash exit-code marker on every result, also stays in that tool's section`）
- **★分层判据只有两个问题**：这段话管**几个**工具？管两个以上（"先读后改"、"普通导航用 search、文本匹配模糊才用 lsp"）⇒ 系统段，因为没有哪个工具的描述能独占它；只管一个工具但管**每次调用**（"每个结果都要看 bash 的退出码标记"）⇒ 留该工具的段。
- **★"习惯"不等于"关系"**：跨调用的习惯属于单工具的段（它随该工具一起出现/消失）；跨工具的顺序与选型属于系统段。
- **★判据**：把"先读后改"写进 read 工具的 description ⇒ 只拿到 edit 工具的步骤看不到这条；把"每次检查退出码"写进系统段 ⇒ 不跑 bash 的步骤白付 token。
- **提升层**：可复用 Skill（两层判据）+ 工作流（上下文预算）。触发词：relation between tools、read before edit、search vs lsp、habit stays in tool section。
## r1344C-3 · 涉及"别人提供的工具"的规则要放进 harness 插件注册的段：信任层级高于那些描述本身（来源：同上；逐串命中 `Tools can also come from users, MCP servers, or third-party plugins, so a rule that involves them belongs in a section that a harness plugin registers, which is more trusted than those descriptions`）
- **★规则的可信度取决于它写在哪**：工具描述可能来自用户、MCP server 或第三方插件（不可信面），所以"约束这些工具怎么用"的规则不能写在它们的描述里——应写在 harness 插件注册的系统段。
- **★这同时是注入防线**：把规则留给不可信来源写，等于让被约束方自己写约束（工具描述可被注入 payload 携带，既有条目已论证）；放在 harness 段意味着规则与工具内容分离。
- **★判据**：把"调用第三方 MCP 工具前必须先确认参数"写进该 MCP 的工具描述 ⇒ 换一个 server 就丢；写进 harness 段 ⇒ 对所有来源一致生效。
- **★与 `wb-tool-governance` 分工**：那边管工具调用的授权与审计（执行面），本条管**规则文本该落在哪一层（可信面）**，重叠约 30%。
- **★提升层**：工具（可信来源分层）+ 可复用 Skill（规则归属判断）。触发词：third-party tool rules、harness-registered section、more trusted than descriptions。
## r1348B-2 · 可变面（平台/界面）不进身份字段：切界面不改存储字节，指导以一次性注记走当轮用户消息（来源：GitHub `NousResearch/hermes-agent`·`apps/docs/content/en/developer-guide/prompt-assembly.md`，SHA `f51608d4bbb2a8a1c4693788bc52cc84df879c76`，2026-12-15 r1348B 经 GitHub MCP 实拉全文；逐串命中 `Platform: is deliberately not an identity field` / `a surface switch (desktop ↔ TUI) keeps the stored bytes and delivers the current surface's guidance as a one-shot note on the per-turn user-message channel` / `so the cached prefix survives` / `the runtime boundary follows all project, operator, memory and plugin text, so examples in those blocks do not masquerade as the runtime cwd`；全库 `表面切换` 0）
- **★平台/界面不是身份**：桌面↔终端切换时**存储的提示字节不变**，当前界面的指导作为**一次性注记**追加到当轮用户消息——缓存前缀因此存活。
- **★"存储提示是否仍匹配运行时"要用显式边界解析**：读运行时边界后的第一段当主机信息，尾部用闭合标记区分新布局与旧散文布局；模型/提供商在读边界**之前**取，并排除嵌入器描述——**不要靠散文匹配**（示例块里出现同一标题就会被误判）。
- **★运行时边界必须排在项目/操作者/记忆/插件文本之后**：否则那些块里的示例路径会被当成真实工作目录。
- **判据**：提示里出现"当前目录/当前平台"这类每会话必变的字段 ⇒ 它属于 volatile 尾端，且**不参与身份判定**。**提升层**：工具（提示装配）/工作流（界面切换不打断上下文）。触发词：Platform not identity、surface switch、one-shot note、stored_prompt_matches_runtime、runtime boundary marker、闭合标记。
## r1350A-2 · 同名工具跨 toolset 默认不许顶，插件覆盖内置另要操作者显式开关（来源：GitHub `NousResearch/hermes-agent`·`apps/docs/content/en/developer-guide/tools-runtime.md`，SHA `a0972d30064ecd98f1ed6cafe1e3f452ff56a57c`，2026-12-15 r1350A 经 GitHub MCP 实拉全文；逐串命中 `A registration that would shadow an existing tool from a different toolset is rejected (with an error log) unless the caller passes override=True` / `plugin overrides of built-in tools additionally require the operator opt-in plugins.entries.<plugin_id>.allow_tool_override: true`；全库 `allow_tool_override` 0 / `override=True` 0）
- **★"谁盖谁"要显式声明，不能由导入顺序决定**：跨 toolset 重名注册默认被拒并记一条错误日志，只有调用方显式 `override=True` 才允许——同名不报错地互相顶掉，等于工具行为随安装顺序漂移。
- **★越过"内置工具"这一层要加第二道人类开关**：插件覆盖内置工具，除了 `override=True` 还要在配置里为**该插件**单独打开 `allow_tool_override`——权限粒度落在插件条目上，不是一个全局布尔。
- **判据**：工具"昨天好的今天变行为"⇒ 先查有没有静默重名；插件更新后内置能力被改写 ⇒ 查覆盖开关是不是被批量打开了。**提升层**：工具（注册表覆盖治理）／工作流（升级回归的首查项）。触发词：shadow different toolset、override=True、allow_tool_override、静默顶掉。
## r1350A-3 · 派发型工具的引用清单必须按"本次真通过过滤"的工具回填，否则模型幻想不可用工具（来源：GitHub `NousResearch/hermes-agent`·`apps/docs/content/en/developer-guide/tools-runtime.md`，SHA `a0972d30064ecd98f1ed6cafe1e3f452ff56a57c`，2026-12-15 r1350A 经 GitHub MCP 实拉全文；逐串命中 `Dynamic schema patching` / `schemas such as execute_code, browser_cdp and delegate_task are dynamically adjusted to only reference tools that actually passed filtering` / `prevents model hallucination of unavailable tools` / `Check results are cached per-call` / `Exceptions in check_fn() are treated as "unavailable" (fail-safe)`）
- **★会"代调别的工具"的工具（执行代码、浏览器、派发子任务）其 schema 里列出的可调用清单要动态回填**：过滤完可用集之后，把它们描述里提到的工具名裁到**这次真的通过过滤的那些**，否则模型照描述去调一个本轮没暴露的工具，必然失败。
- **★可用性探测语义两条：同一次构建里同一 `check_fn` 只跑一次（结果按次缓存）；探测抛异常一律判"不可用"**——失败朝安全侧倒，不能因为探测代码崩了就把工具放出去。
- **判据**：出现"模型调用的工具压根不在本轮工具面里"⇒ 查派发型工具的描述有没有跟着可用集收缩；出现"没配的 key 也让工具露出来"⇒ 查 `check_fn` 异常分支是不是被判成可用。**提升层**：工具（工具面一致性）／可复用 Skill（派发型工具描述生成规则）。触发词：dynamic schema patching、passed filtering、hallucination of unavailable tools、check_fn 缓存、异常即不可用。
## r1387A-3 · AI 可写的常驻规则要"三问齐全"：写入带复核表单、来源标到人、撤销权按写入者划分 · 来源：n8n《Preferences》`https://docs.n8n.io/build/agentic-context-management/preferences.md`（18,044 B，2026-12-17 r1387A 实拉；逐串命中 `If your MCP client supports MCP elicitation, n8n shows you a review form after save_user_preference saves a preference` / `Change the scope to Everyone on this n8n instance` / `Decline the form to remove the preference` / `Closing the form without answering keeps the preference as saved` / `followed by its origin in parentheses when an AI tool saved it, for example "Jane Doe (MCP)"` / `undo_user_preference can't remove a preference you wrote in settings` / `set Save preferences from chat to Allow or Block` / `Length of one preference 2,000 characters` / `Preferences in one scope 50` / `n8n refuses a preference whose text matches one already saved in the same scope`；全库 `save_user_preference` 0、`来源标注 (MCP)` 0）
- **★常驻层是可写状态，不是只读配置**：会话里说一句"以后都这样"，工具就能把它写成偏好，作用域默认"只你·所有项目"——**一次会话能改以后每个任务的默认**。
- **★三问齐全才算治理住**：**谁能写**（实例管理员可把"从聊天保存"设 Block，但已存的偏好照旧生效）／**写了算谁的**（`Created by` 带来源后缀 `(MCP)`、`(n8n assistant)`，人工建的无后缀）／**谁能撤**（AI 只能撤自己写的 `undo_user_preference`；人工在设置里建的在设置界面删，AI 撤不掉）。
- **★写入必经复核表单，且"不说话≠撤销"**：支持 MCP elicitation 的客户端在保存后弹表单——可改文本、可提作用域（仅实例管理员能提到全员）、可拒绝（拒绝即删除）；**关掉表单不给答案＝按已保存保留**。
- **★限额挡规则膨胀**：单条 2,000 字符／单作用域 50 条／同作用域重复文本拒收；满额先删再加。→ 判据：**常驻层不是记事本**，超限就是把本该进技能的东西堆成了偏好。
- **★分工+提升层**：与 r1260C-3（`wb-max-token-saver` 偏好/技能/提示词三层）分工——那条管"什么该进常驻层"，本条管"常驻层可写时怎么不失控"，重叠约 35%。**提升层：工具（持久规则写入面）／工作流（写入→复核→来源登记）／可复用 Skill（常驻层三问检查表）**。触发词：preference elicitation、来源标注 (MCP)、undo 权限按写入者、Save preferences from chat Block、单作用域 50 条。
## r1414A-1 · 指令文件装入口径是"白名单 + 工作区内 + 三档体积上限 + 子代理最小集"（来源：https://docs.openclaw.ai/automation/hooks/bundled-hooks.md，9,033B，2026-12-18 r1414A 实拉；逐串命中 `Only these basenames load` / `Paths resolve relative to the event's workspace and must remain inside it, including after symlink resolution` / `Injection defaults to 20,000 characters per file and 60,000 total` / `USER.md` has a separate 4,000-character cap / `Subagents retain only AGENTS.md` / `` `paths` is preferred. If it is empty, the handler tries `patterns`, then `files` ``；全库 `basename` 白名单式表述 0）
- **★只认白名单文件名**：`AGENTS.md / SOUL.md / IDENTITY.md / USER.md / BOOTSTRAP.md / MEMORY.md`，其余名字（如 `TOOLS.md`）**不是运行期入口**，会被静默跳过（每个进程只告警一次），需要时合并进 `AGENTS.md`。
- **★路径必须落在工作区内（含符号链接解析后）**：越界即跳过，避免"用软链把外部文件塞进提示"。
- **★三档预算**：单文件读取 ≤2 MiB、单文件注入 ≤20,000 字符、总量 ≤60,000 字符；`USER.md` 另有 4,000 字符独立上限。重复路径先去重。
- **★按角色收缩可见面**：子代理**只保留 `AGENTS.md`**；定时任务与非私密会话再叠隐私/上下文过滤。
- **★三种配置键互斥且有优先级**：`paths` 优先，为空才看 `patterns`，再退到 `files`——**不合并**；两者都没配等于该钩子不做任何事。
- **判据**：往提示里塞文件前先答四问——名字在不在白名单、路径是不是真在工作区、撞哪个上限、这个角色该不该看见。
- **提升层**：工具（提示装配面）／可复用 Skill（指令文件装载检查表）。
- 触发词：指令文件、AGENTS.md、bootstrap 文件、注入上限、子代理最小集、软链越界。
## r1434A-4 · 修复环境的轮次必须隔离环境里的指令：零项目文档预算 + 抑制 AGENTS.md 载体 + 单工具白名单
- **自举修复的入口条件**：宿主激活系统代理权限、只给一个工具（`["openclaw"]`）、工具面走受限版、指令由宿主自撰。
- **三层隔离**：项目文档预算归零、`AGENTS.md` 开发者指令载体被抑制、环境里的工作区指令一律不进这一轮——坏环境不能把坏指令带进修复。
- **判据**：看到"先修配置再继续"的流程，先问它的指令来源是不是宿主自撰；靠读取项目文件来修项目，等于让故障内容参与决策。
## r1521B-3 · 工具参数当模型界面设计：标签用用户语言、能给默认值就别让人填、要 ID（全文见 references/knowledge-base.md）
## r1522A-1 · 事件源的三个契约字段：id（去重键）、summary（下游唯一可读的一行）（全文见 references/knowledge-base.md）
## r1526A-1 · 常设指令写成"程序"而非叮嘱：触发器、升级条款、输出位置（全文见 references/knowledge-base.md）
## r1528C-1 · 让"第二个和第一个人一样"：一致性靠喂料阶梯，不靠种子；基线全枚举 +（全文见 references/knowledge-base.md）
## r1529A-2 · 记忆召回的可见面要按"追问依赖度"分级：三档查询模式 × 六档提示风格（全文见 references/knowledge-base.md）
## r1530B-1 · 用户偏好文件的三条写作纪律与"从中间截断"的真实后果（全文见 references/knowledge-base.md）
## r1532B-3 · 时间不要写进系统提示词：日期与时区走"当轮运行时上下文"，实时钟留给工具（全文见 references/knowledge-base.md）
## r1532C-3 · 工具面要有"使用频次排序 + 每轮按需裁剪"，但裁剪只能减可选、不能加权限（全文见 references/knowledge-base.md）
## r1536A-1 · 缓存不是一个开关而是有寿命的资源：保活、空闲摘要、剪枝（全文见 references/knowledge-base.md）
## r1557B-1 · 侧问看到的是"最后一个已完成回复"的快照，不是活上下文（全文见 references/knowledge-base.md）
## r1557C-3 · 提示里被省略的技能不等于不可用：计划/钩子触发的运行要能自己检索回读（全文见 references/knowledge-base.md）
## r1558A-2 · 检索命中的是"索引摘要"不是"指令正文"：先打开命中文件读全文再动手（全文见 references/knowledge-base.md）
## r1559A-3 · 让摘要型工具"抽字段"而不是"逐字转录"：要求原样返回，等于要它复述全文（全文见 references/knowledge-base.md）
## r1560B-2 · 分层规格用"全局真相 + 局部只写偏差"，禁改主文件的开关要显式授权（全文见 references/knowledge-base.md）
## r1562A-1 · 指令面不是一条通道：人设/技能/记忆/用户档案各走各的注入路径（全文见 references/knowledge-base.md）
## r1562B-2 · 运行中插入的消息是"并进当前轮"，不是"下一轮的第一句"：静默窗合并（全文见 references/knowledge-base.md）
## r1566A-3 · 频道历史是"每轮现取 + 三过滤"，拿到的条数天然少于上限；读失败不进阻断（全文见 references/knowledge-base.md）
## r1567B-2 · 安静模式三必留：审批、自写进度、计划行；中间失败藏、最终错误照常投递（全文见 references/knowledge-base.md）
## r1568B-2 · 引用的"出处"是有寿命的：来源标识两分钟过期、被编辑即作废（全文见 references/knowledge-base.md）
## r1572C-1 · 凭据有两种交付姿态，只有一种真的不进模型可见文本（全文见 references/knowledge-base.md）
## r1573C-1 · 拦截点要卡在"进模型之前"与"动作之间"：附加内容（图片）先过策略（全文见 references/knowledge-base.md）
## r1574A-1 · 能力与提示必须同源：给"对象参数形状"而不是工具名，只读态不写保存指引（全文见 references/knowledge-base.md）
## r1575A-1 · 一次性上下文的作用域是"下一条消息"，且随草稿与重试存活、但不重复注入（全文见 references/knowledge-base.md）
## r1576A-3 · 多 agent 并行时草稿按 agent 隔离：切走不丢、也不串（全文见 references/knowledge-base.md）
## r1576B-3 · 历史召回与未发草稿必须分仓：召回不许顶掉草稿，取数期间不许发出陈旧文本（全文见 references/knowledge-base.md）
## r1576C-3 · 中断三律：停前先查最新历史、部分保存不吃历史、未发的动作留在输入框（全文见 references/knowledge-base.md）
## r1577A-1 · 排队中的消息只在内存里时，"刷新一下看看"就是最坏动作（全文见 references/knowledge-base.md）
## r1577B-2 · 边跑边纠偏只作用于"还没做的部分"：已落盘的改动不会被纠回来（全文见 references/knowledge-base.md）
## r1578B-4 · 进度与状态只报有回执的事实：不宣称"已保存/已清除"，无计划不报步数（全文见 references/knowledge-base.md）
## r1579A-4 · 分享预览的美化只改外观，不得改变谁能看；图片来源只收内联编码（全文见 references/knowledge-base.md）
## r1581B-1 · 通知发出前必须重查状态：已应答、已取消、已被替换、已过期的审批一律不发（全文见 references/knowledge-base.md）
## r1581C-5 · 长回复自动分片的三条形态约束：同线程、交互件只在首片、每片自洽（全文见 references/knowledge-base.md）
## r1582B-2 · 脱敏要按路由逐条枚举：failover 会绕开屏蔽，“已屏蔽”不等于全链路（全文见 references/knowledge-base.md）
## r1582C-5 · 界面里的“内联提示”是内容不是命令：控件不得上升为 operator 命令通道（来源：docs.openclaw.ai/releases/2026.12.9.md（251,756 B / 12,255 词，2026-12-24 r1582C 一手实拉）；逐串命中 `inline widget prompts cannot execute operator commands` / [#210082] / [#210098] / [#210111]；全文见 `references/knowledge-base.md` §r1582C-5，本行仅留路由）
## r1583B-3 · 策略检查放在处理链最前端：音频规则先于“语音里是否提到我”，转录一发生就要守会话规则（来源：docs.openclaw.ai/releases/2026.12.11（Messaging 段，WhatsApp/Discord 音频规则与早期转录条）；逐串命中 `Applies your audio rules before checking voice notes`／`during early transcription`；全文见 references/knowledge-base.md §r1583B-3，本行仅留路由）
## r1585A-1 · 保留命令与普通消息同形时只能走一条通道，且必须可观测（全文见 references/knowledge-base.md）
## r1585B-3 · 命令嗅探要前缀短路：长消息不做全量解析，别把别的会话拖慢（全文见 references/knowledge-base.md）
