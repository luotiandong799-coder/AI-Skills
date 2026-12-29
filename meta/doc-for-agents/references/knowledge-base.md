## r1388A-1 · 分块键是 `##`/`###`，页面要"一次取完不截断"且不能过度拆分：太小的页会被并给无关邻居，切太碎会显著降低回答质量 · 来源：n8n 官方《Agent-friendly docs》`https://docs.n8n.io/contribute/contribution-guide-for-n8n-docs/agent-friendly-docs.md`（8,052 B，2026-12-17 r1388A 实拉；逐串命中 `Search and the docs assistant chunk content on ##/### headings, retrieving one section at a time` / `A page or section that's too small gets merged with unrelated neighbours instead` / `Over-splitting a topic across small pages measurably lowers answer quality` / `short enough for an agent to retrieve without truncation`；全库 `over-splitting` 0、`过度拆分` 1（为无关条目））

- **★分块由标题层级决定，不由字数决定**：检索器按 `##`/`###` 切片、一次只取一节。所以"一节讲完一件事"是硬约束，不是文风偏好。
- **★两端都有惩罚**：页面太长 → 截断，后半段拿不到；**页或节太小 → 被并到无关邻居里**，答案被串味；**同一主题拆成很多小页 → 回答质量可测量地下降**。判据：拆页的理由必须是"它是另一件事"，不是"页面太长"。
- **★自包含替代"如上所述"**：每节必须自带前提，因为调用方可能**只拿到一节、甚至只拿到一个标题**。判据：把本节单独贴出去，读者还能不能照做。
- **★分工+提升层**：与 `meta/knowledge-governance` 的分块条目同域但不同面——那条管知识库摄取，本条管**产出侧的切分与自包含**。**提升层：可复用 Skill（切分判据）／工作流（写文档即校验）**。触发词：chunk on ## headings、one section at a time、too small gets merged。

## r1388A-2 · 版本/套餐这类"适用范围事实"必须放在它真正作用的那一层：整页提示、行内一句、或表格单元格——只看片段的读者才不会拿到错上下文 · 同页；逐串命中 `A fact that depends on an n8n version or plan is placed at the scope it applies to: a hint for a whole page or section, an inline mention in passing, or a table cell for a table row` / `an agent that retrieves only a fragment of a page still sees the correct context`；全库 `feature availability` 0、`适用范围层级` 0

- **★范围事实有三层落点**：整页/整节适用 → 节级提示块；顺带一句适用 → 行内括注；只对某一行适用 → 该行的单元格。**绝不统一堆在页首**。
- **★判据是"取片段测试"**：假设读者只拿到这一节或这一行，他看到的范围声明必须仍然正确——这是把"免责声明"变成"结构属性"的唯一办法。
- **★提升层：可复用 Skill（范围声明的落点选择表）／工作流（改文档时按范围逐条归位）**。触发词：feature availability、scope it applies to、only a fragment。

## r1388A-3 · H1 后第一句就要给一句人话答案：引用面常常只取这一句；互链成主题簇比孤页更容易被引用 · 同页；逐串命中 `Each page opens with a one-sentence plain-language answer directly after the H1` / `AI assistants and search surfaces often show just this line as the citation` / `a concrete opening increases both citation rate and answer accuracy` / `Interlinked pages also form a topic cluster that AI search reads as a signal of depth and cites far more than standalone pages`；全库 `答案先行` 0、`topic cluster` 0

- **★第一句是"可被单独引用"的完整答案**：不铺垫背景、不写"本文介绍…"。判据：这句话被剪下来贴到别处，仍然是正确的结论。
- **★链接不是礼貌，是检索信号**：显式链到前置条件、下一步、相关主题，让 agent 顺着路径走而不是猜 URL；互链的页集被当作**主题深度信号**，引用率显著高于孤页。
- **★提升层：模型（可被引用的首句写法）／可复用 Skill（文档骨架）**。触发词：one-sentence answer after H1、as the citation、guess a URL、topic cluster。

## r1388A-4 · 图不能独立表意、示例必须含"会坏的 case"、tab 要少而短：agent 拿到的是 alt 与路径、会照抄示例、会读全部 tab · 同页；逐串命中 `Agents and screen readers receive only an image's alt text and file path, not the picture itself` / `Screenshots can only confirm what the reader already knows from the words on the page. They never carry meaning alone` / `agents copy examples directly and can't infer what isn't shown` / `Cover the common case and cases that break` / `a person sees one tab but an agent reads every one`；全库 `answered by image` 0

- **★操作步骤必须落在文字里**：截图只做"印证"，不能承担唯一含义；alt 与路径是 agent 能看到的全部。
- **★示例要覆盖常规与"会坏"的两类**：agent 直接照抄示例、**不会推断你没展示的情形**——只给 happy path，等于把边界留成坑。
- **★tab 的预算按"全部被读"算**：人只点一个 tab，agent 把每个 tab 都读进来，所以 tab 内的内容要短、要少。
- **★提升层：可复用 Skill（示例与图示的交付判据）／工作流（写步骤时先问"看不到图能照做吗"）**。触发词：alt text and file path、cases that break、reads every tab。

## r1477C-1 · 见 SKILL.md 同名节（正文未下沉，归档指针）

- 正文保留在 `SKILL.md` 同名小节；此处登记节号保持归档索引完整，腾行时整段下沉至此。

## r1478C-1 · 见 SKILL.md 同名节（正文未下沉，归档指针）

- 正文保留在 `SKILL.md` 同名小节；此处登记节号保持归档索引完整，腾行时整段下沉至此。
## 文档站四层取用：llms.txt 目录 → 页面加 `.md` 取正文 → 找不到页就 `?ask=&goal=` 定向问 → `sitemap.md` / `llms-full.txt` 兜底（来源：docs.n8n.io `build/integrate-ai/mcp-servers/index.md` 的取用指引 + 本轮实际取页验证，2,226 字符，2026-12-21 r1511B 实拉；逐串命中 `Perform an HTTP GET request on the following URL with the ask and goal query parameters` / `ask is the immediate question: it should be specific, self-contained` / `goal is what the user is ultimately trying to achieve` / `a goal like automate deployments from your CI pipeline lets GitBook tailor the answer` / `Full index: https://docs.n8n.io/sitemap.md` / `Full export: https://docs.n8n.io/llms-full.txt` / `Markdown versions of documentation pages are available by appending .md to page URLs`）
- **★第 0 步永远是 `llms.txt`**：GitBook/Mintlify 一类文档站根目录的 `llms.txt` 给的是"全站页面清单＋路径"，先拿清单再决定抓哪页，比盲搜省一整轮。
- **★第 1 步：URL 末尾加 `.md` 拿干净 Markdown**：`docs.x.io/build/foo` → `docs.x.io/build/foo.md`，直接去掉导航/广告噪音；本轮 n8n 四页均用此法取到正文。
- **★第 2 步（关键增量）：路径猜错时用 `?ask=&goal=` 定向问答**：`GET <page>.md?ask=<具体问题>&goal=<最终目的>` 返回"直接答案＋相关摘录＋来源"。`ask` 要**自包含、具体**（不要写成"这个怎么用"）；`goal` 写**想达成的结果**而不是复述问题（例：`ask=how do I create an API token` + `goal=automate deployments from our CI pipeline`），站点会按目的裁剪答案。
- **★第 3 步：`sitemap.md` 找有效路径、`llms-full.txt` 拿全量**：路径失效时先看 `sitemap.md` 的真实路径表，再决定是否拉 `llms-full.txt`（整站导出，体积大，只在需要跨页检索时用）。
- **★判定**：抓文档先问"这站有没有 `llms.txt`"→ 有就走清单；单页拿不到正文先试 `.md`；`.md` 也没有就在 URL 后加 `?ask=&goal=`，别急着上无头浏览器。
- **提升层**：工具（文档抓取路径选择）／工作流（文档站取数顺序）。触发词：llms.txt、llms-full.txt、sitemap.md、`.md` 后缀、ask&goal、GitBook、文档站抓取、正文取不到。

## r1538B-2 · 偏好文件只写"祈使句指令"，一条一个动作、原处替换不并存矛盾；硬上限按字符算且超了从中段截断（来源：docs.openclaw.ai `concepts/user-model.md`（29,555 B，2026-12-22 r1538B 实拉）；逐串命中 `Write one current imperative directive per entry` / `Begin with an imperative such as Always, Never, or Prefer` / `Keep one behavioral instruction per directive` / `Do not turn the file into a dossier, and do not store secrets` / `When a preference changes, replace the old directive in its existing section. Do not keep contradictory directives` / `USER.md has a fixed 4,000-character cap ... can only lower it` / `Everything in the file counts, including HTML comments and superseded entries` / `Over-budget shared files are truncated from the middle, so an active directive can be lost. Personal files are omitted entirely` / `MEMORY.md is loaded only in eligible private sessions; subagent, cron, group, and channel sessions omit it`）

- **写法**：一条一个行为、以 `Always`/`Never`/`Prefer` 开头、只写"能改善协助"的内容，不做人物档案、不放密钥。
- **改而不叠加**：偏好变了就在原位置换掉，**不留互相矛盾的指令**；历史意义写进当日笔记，不留在偏好文件里。
- **去向表（五类信息分流）**：稳定偏好/沟通风格 → 偏好文件；关系与在办项目事实 → 偏好文件；长期事实/决策/教训 → 记忆文件；细节与过程 → 当日笔记；**事件触发的未来动作 → 事件型意图；固定时刻/周期动作 → 定时任务**。→ 判据：把"下次提到 X 就提醒"写进偏好文件是错档，它永远等不到触发。
- **硬上限按字符算（默认 4,000），且只能调低**：注释与被替换掉的旧条目都算字数；超预算的共享文件**从中间截断**——最活跃的指令正好最容易丢；个人文件超限则整份不加载。
- **记忆文件的加载范围要记住**：只在合格的一对一私聊会话加载，子代理 / 定时任务 / 群聊 / 渠道会话**不加载**——所以"写在记忆里让子代理遵守"不成立，必须写进会被加载的指令文件或直接放进任务提示。
- **第三方技能包带启动钩子是真实风险**：知名技能包的一次修复就是在堵"仓库往会话启动里塞脚本"（来源：aiagents.org.uk《Best Agent Skills》2026-12-08，`Windows hook fixes include one that stopped a repo planting a script that ran at session start`）。→ 装外部技能包前先看有没有 hooks/启动脚本，别只看 SKILL.md。

## r1538C-1 · 事件型提醒是"第四条通道"：纯关键词整词匹配、有冷却与次数预算、到期自动失效，且对话里说不取消就不取消（来源：docs.openclaw.ai `concepts/standing-intents.md`（4,164 B，2026-12-22 r1538C 实拉）；逐串命中 `It does not schedule work for a clock time` / `Aspiration ... Markdown with a review date` / `An intent fires when every word of at least one entry appears in the message as a whole word` / `Chinese, Japanese, and Korean text matches anywhere in the message` / `Matching uses keywords only, not a model` / `cooldownSeconds 24 hours` / `maxFires 3` / `expiresAt 90 days` / `For a clock time, the agent should use the existing scheduled-task path instead of creating a standing intent` / `OpenClaw never cancels one because of something you said in conversation` / `armed ... fired ... done ... expired` / `does not use up any fires`）

- **四种意图分成四档，各有归处**：整点/周期 → 定时任务；**"当 X 被提到时提醒" → 事件型意图**；"这一季度想改进 X" → 带复核日期的 Markdown 便签；稳定偏好 → 偏好文件。→ 判据：把事件型要求写进定时任务只会变成"每天问一遍"，写进偏好文件则永远不触发。
- **匹配是关键词整词、不用模型**：一个条目里每个词都要以整词出现才命中；中/日/韩文按"出现即匹配"，没有分词边界。→ 判据：触发词要挑不会被日常闲聊随便命中的词，否则冷却期一过就反复误触发。
- **三个护栏参数是默认值也是上限思路**：冷却 24 小时、最多触发 3 次、90 天过期——到期自动退役，不需要人记着关。
- **状态机六态**：待装/已武装/已触发（等冷却）/已耗尽/已取消/已过期；**"对话里说不要了"不会取消它**，必须显式取消。
- **能力不支持时不算次数**：运行时若报"prompt hook 不支持、匹配跳过"，意图不会消耗触发预算——排障时先看这行日志，而不是以为它已经用过。

## r1539A-2 · 指令文件的注入面比写的内容更容易出错：子代理只拿 AGENTS.md，其他文件按"谁的工作区"取（来源：docs.claude.com 与 docs.openclaw.ai `concepts/system-prompt.md`（9,748 B，2026-12-22 r1539A 实拉）；逐串命中 `Subagents get only \`AGENTS.md\`` / `When a session works in another folder, such as a project worktree, that folder adds only its own \`AGENTS.md\`. The other files still come from the agent's workspace` / `If the folder is a checkout of the agent workspace's own Git repository, the files come from that checkout` / `Links that point outside the workspace are treated as missing files` / `A file over the limit is shortened in the prompt, and the agent is told to read the file itself. The file on disk does not change` / `Daily notes in \`memory/*.md\` are not added` / `\`MEMORY.md\`, when it exists` / `The prompt guides the agent. It is not a security boundary`）

- **★子代理只有 AGENTS.md，别的注入文件一概没有**：`SOUL.md`/`IDENTITY.md`/`USER.md`/`MEMORY.md` 全部不注入子代理。→ 判据：**派活时凡"子代理必须知道"的约束（输出格式、禁改范围、验收线）只能写在 AGENTS.md 或任务串里**；写进 USER.md 偏好或记忆里，子代理就是看不到——这是"子代理不听话"最常见的技术原因，不是态度问题。
- **★换文件夹执行时，多的只是那个文件夹的 AGENTS.md，其余仍取自主工作区**：在别的项目里跑会话，只有该项目自己的 `AGENTS.md` 追加，`SOUL/USER/MEMORY` 还是主工作区的；除非那个文件夹正是主工作区的 git checkout，这时才整套按 checkout 的文件算。→ 判据：跨项目干活先确认"项目级规则是否已落成该目录的 AGENTS.md"，靠主工作区规则"自动继承"是幻觉。
- **★工作区外的链接等于文件不存在**：指向工作区之外的软链/路径一律按缺失处理。→ 判据：把规则文件放共享盘再链进来，不会生效；要共享就复制或改工作区根。
- **★超限是"提示词里截短"，不是"文件被改"**：单文件 20,000 字符、合计 60,000 字符，超了就在注入时截断并告诉模型"自己去读文件"；磁盘文件不动，`/context`、`/status` 与 doctor 能看到哪些被截。→ 判据：指令"看起来写了但没生效"先查这条；`MEMORY.md` 经常被截就把细节挪进 `memory/*.md`。
- **★日记不进提示词，只进检索**：`memory/*.md` 不注入，靠记忆工具按需读；只有 `/new`、`/reset` 后的第一轮才可能带上最近的日记。→ 判据：把"必须每次都知道"的东西写进日记，等于没有写。
- **★提示词不是安全边界**：工具策略、执行审批、沙箱、渠道白名单才决定"实际能跑什么"。→ 判据：`AGENTS.md` 里写"禁止删库"只是劝告，真正的闸门在工具/审批层；凡是要"绝对不许"的，必须落到机制上。
- **判重**：`defaults/ci-context` §r1537C-2 只记了 `bootstrapMaxChars 20000`/`bootstrapTotalMaxChars 60000` 两个数字，本条讲**注入面归属（子代理/跨目录/链接越界）与截断语义**，重叠约 25%；全库 `Subagents get only` 0 命中、`注入面` 0 命中。
- **提升层**：工作流（指令分层：谁能看见哪份文件）/ 可复用 Skill（指令文件放置检查单）。触发词：subagents get only AGENTS.md、bootstrap injection、outside workspace treated as missing、20k/60k、shortened in the prompt、daily notes not injected、prompt is not a security boundary。

## r1553C-3 · 文档要给 agent 三条不同用途的入口：实例工具、文档检索、社区问答，再加一条不依赖 MCP 的直读通道（来源：docs.n8n.io `connect/workflow-sdk/build-with-ai.md`，7,471 B / 880 词，2026-12-23 r1553C 一手实拉；逐串命中 `n8n MCP server` / `GitBook docs MCP server` / `Kapa.ai docs MCP server` / `Questions the docs alone don't answer: forum threads and blog posts` / `Docs as Markdown` / `Append .md to any docs URL` / `n8n CLI skill` / `n8n-cli skill install --global` / `Managing workflows from the terminal with JSON, without an MCP server` / `The SDK itself ships inside n8n as the @n8n/workflow-sdk package` / `Your agent doesn't install it`）
- **★三条 MCP 各管一段，别用一个顶三个**：**实例 MCP**＝对这台机器做事（建/改/发布工作流、跑执行、管凭据）；**文档 MCP（GitBook）**＝查与读文档；**社区 MCP（Kapa）**＝文档答不了的问题（论坛帖、博客）。→ 判据：**"文档里没有"不是"没人做过"**，该转社区通道而不是让模型编。
- **★第四条是不装 MCP 的直读通道**：任意文档 URL **加 `.md`** 即得纯文本，`llms.txt` 当索引；另有 CLI skill（`n8n-cli skill install --global`）用 JSON 管工作流，**完全不需要 MCP**。→ 给"只能跑命令、接不了 MCP"的环境留后门，是文档站设计的一部分，不是临时技巧。
- **★别让 agent 装 SDK**：`@n8n/workflow-sdk` **随实例一起发货**，agent 不需要安装——文档明确写出这一点，避免 agent 自行 `npm install` 引入版本漂移。
- **★这一页本身就是"给 agent 的说明书"**：它把"接什么、按什么顺序用、起始 prompt 模板"写成一张表并让用户**直接粘进 agent 指令**——可复用形态：**文档站为 agent 单独出一页 `for-ai` 清单**，而不是指望 agent 自己从人读文档里拼出调用顺序。
- **判重**：与 §r1511B（文档站四层取用：llms.txt / `.md` / `?ask=&goal=` / sitemap）部分重叠（`.md` 与 llms.txt 已落），本条增量是**三通道分工 + CLI 兜底 + SDK 不装 + for-ai 页形态**，独有增量 >50%。→ **提升层**：工具（MCP 三通道与 CLI 兜底）／工作流（文档取用路由）／可复用 Skill（"给 agent 的接入页"模板）。触发词：GitBook docs MCP、Kapa、forum threads、n8n-cli skill install、SDK 随实例发货、for-ai 页。

## r1614A-3 · 一份合同只有一个主人 + walkthrough 复验绑定 + 活文档不写工具总数（来源：GitHub `morluto/rea` `docs/development/documentation.md`，SHA `bc47ab772d72c58ccaddf300bbaa643da53fe9e7`，2026-12-25 r1614-A 经 GitHub MCP 实拉）

- **★一个合同（或工作流）只保留一个 canonical owner**：先查已有材料，别再加一份指南；其他文档只**链接到 owner 的那一节**，不复制其 claims。合同变了要在 owning page 跟实现一起改，并回头核对相关指南里的示例与恢复步骤是否仍匹配 CLI/MCP 入口。
- **★录制式 walkthrough 是“可复验实验记录”，不是演示文案**：每个 walkthrough 只问**一个**问题 + 给出**能独立核对的答案**（如“函数在哪定义”就去源码对文件与行号）。记录：REA 版本或 commit、宿主 OS 与架构、provider 版本、夹具来源与 digest、跑过的公开命令/MCP 调用，并链接期望答案、观测结果与限制、实测耗时与资源、清理结果。回答同一问题的变体合并进已有 scenario，不另起一份。
- **★复验触发条件写死**：命令、工具契约或输出字段改变 → 重跑受影响步骤并再对答案；夹具 digest 变 → 先对新夹具重核期望答案；构建、provider 或宿主变 → 在新组合上重跑 walkthrough 与清理后才可在该组合标 verified。旧录制保留时明确标注它只对应当时测过的版本，直到替换记录证明新流程。
- **★活文档不写会腐烂的字面计数**：不要在 living prose 写“×个工具”（检查器扫描 10 个以上工具的计数，扫 `README.md`、`CONTRIBUTING.md`、`AGENTS.md` 以及 `docs/`、`.agents/skills/`、`website/public/` 下的 `.md`/`.html`，跳过 `docs/releases/`、`docs/verification/` 与渲染产物；代码块里的计数也会触发）。改为链接生成的 catalog。
- **★验证记录的保存期由引用决定**：只有被文档、测试或脚本引用时才保留验证记录，否则把测量写进 PR/issue；测试读的数据属于 `tests/fixtures/`，不要放 `docs/verification/`。移动文件时同时搜 basename 与旧全路径，更新 README 翻译、技能、验证说明、消费者与发布配置；**历史发布记录与绑定旧 commit/tag 的引用保持原样**。
- **判重**：`recorded walkthrough` / `fixture digest` / `documentation ownership` 全库 0；`canonical owner` 5 处均属其他语义（稳定/易变分家、profile 身份、插件归属），非本条文档合同主人；与既有“文档站给 agent 入口”条重叠 <25%。**提升层**：可复用 Skill（文档 owner 与复验记录模板）／工作流（文档+契约同步改）。触发词：single canonical owner、recorded walkthrough、fixture digest、tested versions、tool count check、verification record cited、docs/verification。

## r1614C-2 · 共享链接是编译时快照，不是实时查询：旧链接重开不纳入新增数据，改数据必须重编译（来源：GitHub `thom-heinrich/piratecontextprotocol` `docs/field-studies/mcp-backlog-2026-12-22.md`，SHA `2f71928585282712394d9183d5c987e2c238f4ad`，2026-12-25 r1614-C 经 GitHub MCP 实拉）

- **★事实（可复现）**：Backlog MCP 映射编译出的能力链接是**编译时快照**。测试板 4 条高优票据，`list_issues` 选 `status: todo + review`、`type: task`，列只选 `issues[*].key` 与 `issues[*].title`；第一次链接返回 `BL-1 Alpha`、`BL-2 Beta` 两行。随后新增匹配的 `BL-5 Epsilon`，重连后选同工具确认保存的过滤与列已恢复，再批一次新读、建第二个应用、编译第二条链接：新链接返回 `BL-5, BL-1, BL-2`，**而把第一条链接重开，仍然只返回原来的两行**。→ 结论：旧链接不会因为源数据变化自动纳入新行；链接不是每次打开都去查 MCP。
- **★投影也固化在链接里**：响应只带选中的列（`issues_key` / `issues_title` 两个数组）；被排除的票据、票据描述、priority、MCP endpoint 与 token 均不出现在响应中。→ 好处是分享时天然做了列级最小暴露；代价是**接口/过滤/列任何一项改了都必须重新编译链接**。
- **★怎么用与边界**：给 agent 或同事发数据链接时把它当“带范围与投影的静态快照”交付，标明来源、过滤条件、列与生成时间；源变了就重编译新链接，不把旧链接当实时看板或刷新入口。测试只覆盖 owner 批准的读与快照分享，**未覆盖** agent 实时调用、远程写与生产负载；要复现可用仓库 Library 示例：第一条 limit 设 2 保存并编译，再以 limit 3 + 新应用 ID 编译第二条，对比两链接。
- **判重**：`compile-time snapshot` / `Backlog MCP` / `capability link` / `selected columns` / `still returned the original two` 全库 0（`still returned` 唯一命中在 `wb-artifact-verification` 且语义无关）；与既有“文档是给人看的交付物”“链接防腐”条重叠 <20%，独有增量是**快照链接的静态语义、旧链接不更新、投影固化与最小暴露**。**提升层**：工作流（分享数据链接的时效标注）／工具（能力链接编译器）。触发词：compile-time snapshot、capability link、reopen old link、selected columns、Backlog MCP、static projection、recompile link。

## r1614A-3 · 一份合同只有一个主人 + walkthrough 复验绑定 + 活文档不写工具总数（全文见 `references/knowledge-base.md` §r1614A-3；提升层：可复用 Skill／工作流）
- 要点：每个合同/工作流保留唯一 canonical owner，别处只链接不复述；合同变更与实现同改，并核对相关指南示例与恢复步骤。录制式 walkthrough 记版本/commit、OS/架构、provider 版本、夹具来源+digest、公开命令或 MCP 调用、期望答案、观测结果/限制、耗时资源与清理结果；命令/契约/夹具/构建/provider/宿主一变换就重跑。活文档不写“10 个以上工具”的字面总数，链生成目录；验证记录只在被引用时保留。

## r1614C-2 · 共享链接是编译时快照，不是实时查询：旧链接重开不纳入新增数据，改数据必须重编译（全文见 `references/knowledge-base.md` §r1614C-2；提升层：工作流／工具）
- 要点：MCP 工具映射选好过滤条件与列后 “Compile link” 得到的能力链接是**编译时快照**；源里后来新增匹配记录，重开旧链接仍返回原来的行，新链接才含新行。链接同时固化了投影：只给选中的列，被排除的票据、描述、优先级、MCP endpoint 与 token 都不出现在响应里。→ 给 agent/人发数据链接时标注快照范围与时间；源数据变了要重编译，别把旧链接当实时看板。
