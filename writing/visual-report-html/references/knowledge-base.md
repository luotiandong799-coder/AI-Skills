
## r1256B-3 · 需求评审别写 PRD，画成“能按角色走一遍”的单页 VRD（来源：GitHub `getdiby/agent-skills`·`README.md`（SHA `bc8558038c76a8e2004edb498f1d3df906f4f042`，2026-12-12 r1256B 经 GitHub MCP 实拉）；逐串命中 `Don't write a PRD. Draw a VRD` / `Play the flow as each person` / `a "journey done" card offers the next person` / `Real screen mockups for every platform, in story order` / `Overlaps with what you have` / `one file, no build step` / `new` / `sync` / `check`）

- **★评审对象从段落改成可走的一页**：一功能一 HTML；顶部 TL;DR 四行（why / what / in scope / not now），要求“任何人 3 分钟能懂”。→ 判据：**PRD 的问题是没人读**；把“要评审什么”压成四行，剩下的用画面承担。
- **★按角色“像玩家一样”播放流程**：选一个人（host / guest / restaurant），逐屏走完他跨的每个应用，顶部进度条显示走到第几屏，结束给“journey done”卡并给下一个角色入口。→ 判据：**读文档看不出断点，走一遍才看得出**；“换个人再走”能暴露跨角色交接处的空洞。
- **★故事板按平台分 tab、按角色过滤，每屏只标“这屏改什么”**：不重画整个产品，只在今天的真实布局上标改动点；已与本次冲突的现存功能单列“重叠”，每条给计划或未决问题。→ 判据：**改动脱离现状就会做成空中楼阁**；重叠清单是把“会不会撞车”提前到评审桌上。
- **★改动不铺正文，收进一个弹层**：全部改动按平台分列，正文保持短；评审同意后再让 agent 拆成工单。→ 判据：**正文越长越没人看完**；把明细放在按需打开的地方，主页面只留判断所需。
- **★设计系统一次性抄成 `theme.js`，模板只留两个可变块**：页面不跑真组件（无构建），只复制颜色/字体/圆角/间距与按钮卡片形状；`new` / `sync` / `check` 保证所有 VRD 同模板，`check` 在 Node 里跑通所有 mock，没有浏览器也能发现坏页与模板漂移。→ 判据：**“看起来像我们的产品”是评审可信度的一部分**；模板漂移和坏 mock 必须机器查。
- 与既有“报告结构 / Mermaid 坑”条分工：既有条管图与排版怎么不坏，本条管**评审形态（文档→可走页面）与模板机检**；重叠约 35%，独有增量 >60%。
- 提升层：工作流（需求评审形态）/ 工具（`new/sync/check` 与 theme 快照）/ 可复用 Skill（VRD 三段模板）。触发词：VRD、按角色播放、journey done、故事板分 tab、重叠清单、theme.js、模板漂移检查。

## r1294B-2 · 先写"设计哲学"再画布：命名一个流派、90% 视觉 10% 文字、隐线不点破、终稿只精修不加料（来源：GitHub `anthropics/skills`·`skills/canvas-design/SKILL.md`（SHA 9f63fee8），2026-12-13 r1294B 经 GitHub contents API 实拉；逐串命中 `DESIGN PHILOSOPHY CREATION` / `Name the movement` / `90% visual design, 10% essential text` / `DEDUCING THE SUBTLE REFERENCE` / `the quiet conceptual DNA woven invisibly into form, color, and composition` / `avoid adding more graphics; instead refine what has been created` / `nothing falls off the page and nothing overlaps`；全库 `design philosophy` 0 / `90% visual design` 0 / `refine what has been created` 0）

- **★两段式：先产出一份"视觉哲学"，再把它画出来**。哲学不是版式模板，而是**一个被命名的美学运动**（1–2 个词，如 "Brutalist Joy" / "Chromatic Silence"），用 4–6 段把**空间与形体、色彩与材质、尺度与节奏、构图与平衡、视觉层级**各说一遍，**每项只说一次**（重复即注水）。→ 判据：**没有哲学的海报，做出来就是"带装饰的文档"**；有哲学才有取舍依据。
- **★比例硬指标：90% 视觉、10% 必要文字**。信息活在**设计**里，不活在段落里：大字只作视觉重音，小字只作标签。→ 判据：**一旦开始写解释性段落，就已经不是在design，而是在排版文章**。
- **★隐线：主题要成为"藏在线索里的暗引用"**，懂的人一眼会心，不懂的人只看到一件好作品——像爵士乐手引用另一首歌，**不点破**。→ 判据：**点破主题＝把艺术品降级成插图**。
- **★边界与呼吸是硬约束**：任何元素都不许出血、不许重叠，四周留边，文字与图形之间留清晰间隔；这条**不可协商**。字体要"成为艺术的一部分"（抽象作品可把字直接画进画面，而不是规整排版）。
- **★终稿只精修，不加料**：第二遍不要加图形/滤镜/新元素，改问"**怎么让已经存在的这块更像一件作品**"——统一构图、收紧间距、校准配色。→ 判据：**想加东西的冲动，通常是在掩盖构图不成立**。
- **★工艺感要写进哲学并反复强调**（"精心打磨""数小时劳作""顶级手艺"），因为最终判断是"像不像人花了很多小时做出来的"；同时哲学要**留出解释空间**给下一手去发挥，别把每一步都写死。
- **提升层**：模型（视觉设计方法论）／工作流（哲学→画布→精修三段）／可复用 Skill（设计哲学模板：命名 + 五个维度各一段 + 隐线说明）。

## r1294C-2 · 去"生成感"靠一份默认清单：五类 AI 味配方、结构编码信息而非装饰、文案即设计、以及"改到不像默认"的两遍法（来源：GitHub `anthropics/skills`·`skills/frontend-design/SKILL.md`（SHA a5333457），2026-12-13 r1294C 经 GitHub contents API 实拉；逐串命中 `AI-generated design right now clusters around some traits` / `a warm cream background (near #F4F1EA)` / `near #D97757` / `the SaaS-card kit` / `template chrome` / `only appropriate if the content actually is a sequence` / `Before adding numbered markers, check the content really is a sequence` / `the type treatment itself as an active part of the design` / `line lengths of less than 80 characters` / `the button that says "Publish" produces a toast that says "Published"` / `Errors don't apologize` / `remove one accessory`；全库 `broadsheet-style` 0 / `SaaS-card kit` 0 / `read as AI-generated` 0 / `Errors don't apologize` 0）

- **★先把"AI 味配方"列成清单，再逐条对照躲开**：①奶油底 `#F4F1EA` + 高对比衬线 + 陶土橙（`#D97757` 本身就是 Claude 的强调色，用客户稿上等于自曝）；②近黑底 + 单一荧光绿/朱红；③报纸版式（细线、零圆角、密栏）；④SaaS 卡片套件（所有内容切成同款圆角卡、同一个阴影 `rgba(0,0,0,.1)`、渐变当装饰）；⑤模板外壳（每个标题上方全大写小标签、`A · B · C` 中点串、`词 — 半句` 的空格破折号、`#0B0B0B` 假黑、小号等宽标签、按钮文案后挂 `→`）。→ 判据：**这些"在某些稿子里合法"，但它们是默认而非选择**；客户稿的明确方向永远优先。
- **★结构件要编码信息，不要当装饰**：编号 `01/02/03` 只在内容**真的是序列**（流程、时间线）时才用；先问"这是不是顺序"，再决定加不加。→ 判据：**装饰性编号是把版式当内容**。
- **★字体本身就是设计的一部分**：一到两种字族（两种就要明显不同），按《The Elements of Typographic Style》建字号阶梯并给足字重/字宽/字距；行宽默认 <80 字符，衬线正文行高略高。**避开三种默认体**：只把标题里一个词变斜/加粗/换色、全大写当标签、内容上方加没必要的排版小标。→ 判据：**"强调一个词"是最常见的生成页破绽**。
- **★两遍法：先出 token 方案，再拿"同类提示词"反测，最后才写代码**。方案包含：4–6 个命名的十六进制基色、字体与角色、一句白话版式概念 + ASCII 线框（含对齐方式）、独特性原则。然后**把这套方案对着 brief 复核**：用相似提示再想一遍，若结论撞上默认，就改并说明改了什么、为什么，确认"相对独特"后再写。→ 判据：**没做这一步，产出的是"任何相似需求都会得到的那版"**。
- **★把胆子用在一处**：只让一个元素成为记忆点，其余压安静，砍掉不服务 brief 的装饰（Chanel：出门前照镜子，摘掉一件配饰）。质量地板不宣而战：响应式到手机、键盘焦点可见、`prefers-reduced-motion` 尊重、配色可访问。写完自己截图审（"a picture is worth 1000 tokens"），并把试过的方案记成笔记供下次。→ 判据：**处处用力＝没有重点**。
- **★文案是设计内容，不是装饰**：按用户视角命名（"管理通知"而不是"webhook 配置"）；默认主动语态，CTA 写清发生什么（"保存修改"不是"提交"）；**同一动作全程同名**（按钮写 Publish，提示就写 Published）；错误**不道歉、不含糊**，说清发生了什么和怎么修；空状态是行动邀请；每个文字件只干一件事。→ 判据：**文案一软，版式再好也像模板**。
- **★CSS 特异性会互相抵消**：像 `.section`（类）与 `.cta`（元素/标签选择器）这类混用，最容易在段间距/外边距上互相覆盖；写的时候就按单一层级约定排。→ 判据：**调不动的间距，多半是特异性打架而不是值不对**。
- **与既有条分工**：`r1294B-2` 管"先产视觉哲学/90% 视觉"；本条管**生成感识别清单、两遍法与文案层**，重叠约 35%，独有增量 >60%。
- **提升层**：模型（审美判据）／工作流（方案→反测→写码→截图自审）／可复用 Skill（AI 味五类清单 + brief 复核问句）。
- **触发词**：AI 味配方、#F4F1EA、#D97757 是自曝、SaaS 卡片套件、编号只在真序列、单字强调是破绽、Publish→Published、错误不道歉、摘掉一件配饰、特异性互相抵消。

## r1295A-2 · 复杂交互件打包成"单文件内联"再交付：脚手架预装组件、bundle 后才是一份文件、别为省事提前测（来源：GitHub `anthropics/skills`·`skills/web-artifacts-builder/SKILL.md`（SHA 8b39b19f259b4216ecb07574741dd8eaa9863a07），2026-12-13 r1295A 经 GitHub contents API 实拉；逐串命中 `Bundle all code into a single HTML file` / `html-inline` / `parcel-resolver-tspaths` / `Path aliases (`@/`) configured` / `40+ shadcn/ui components pre-installed` / `This file can be directly shared` / `avoid testing the artifact upfront as it adds latency` / `avoid using excessive centered layouts, purple gradients, uniform rounded corners, and Inter font`；全库 `html-inline` 0 / `parcel-resolver` 0 / `40+ shadcn` 0 / `purple gradients` 0）

- **★超过一页静态 HTML 的交互件，走"生成工程 → 改代码 → 打包成单文件"三段**：脚手架给 React+TS+Vite+Tailwind、`@/` 路径别名、40+ 组件预装、Radix 依赖齐全；最后用 Parcel 构建 + `html-inline` 把 JS/CSS/依赖全部内联进一个 `bundle.html`。→ 判据：**交付物必须是一个能双击打开的文件**；要用户装 node 才能看的东西，不算交付。
- **★打包脚本要自带两件易漏配置**：`.parcelrc` 里加 `parcel-resolver-tspaths`（否则 `@/` 别名在 bundle 阶段解析失败）、构建关掉 source map（内联后 source map 会撑大文件且无意义）。→ 判据：**本地 dev 能跑、bundle 就崩，九成是别名解析器没配**。
- **★入口硬要求：根目录必须有 `index.html`**，脚本以它为入口；换框架前先确认这一条。→ 判据：**打包失败先查入口，不要先怀疑代码**。
- **★不要在交付前跑一遍完整测试**：原文明确把可视化/测试列为可选，理由是"会在请求与看到成品之间加延迟"。→ 判据：**先把东西给用户看，出问题再测**；把自动测试塞进必经路径，是用用户的等待时间买自己的安心。
- **★"AI 味"有四个可点名的具体信号，补进既有禁令**：过度居中版式、紫色渐变、所有圆角一样大、默认 Inter 字体。→ 判据：**"不好看"没法执行，"居中+紫渐变+统一圆角+Inter"能直接删**。

## r1295B-2 · 自包含交互件要"固定骨架 + 可变区"：种子可复现、参数来自系统性质、单文件即开（来源：GitHub `anthropics/skills`·`skills/algorithmic-art/SKILL.md`（SHA 634f6fa42e4e697fa6afd293acd7fb8246574876），2026-12-13 r1295B 经 GitHub contents API 实拉；逐串命中 `Read` `templates/viewer.html` / `LITERAL STARTING POINT` / `Keep all FIXED sections exactly as shown` / `Replace only the VARIABLE sections` / `randomSeed(seed)` / `noiseSeed(seed)` / `Same seed ALWAYS produces identical output` / `Seed Navigation` / `Generate 100 variations when requested (seeds 1-100)` / `What qualities of this system can be adjusted?` / `avoid thinking "which pattern should I use?"`；全库 `seed navigation` 0 / `generator_template` 0 / `480x480` 0）

- **★先读模板再动手，且"模板是起点不是灵感"**：固定区（布局、品牌色字、种子控件、动作按钮）原样保留，只换可变区（算法、参数、参数控件）。→ 判据：**从零写 HTML 的结果是每次一个风格**；固定区保证同一套交互 UX，可变区才承载创意。
- **★种子必须同时喂给随机与噪声**（`randomSeed(seed)` + `noiseSeed(seed)`），并承诺"同种子必得同一结果"。→ 判据：**只固定 `Math.random` 不固定噪声，作品永远不可复现**；可复现是这类交互件能被讨论、被选版的前提。
- **★参数从"这个系统哪些性质可调"倒推，不从"图案菜单"里挑**：数量、尺度/速度、概率、比例、角度、阈值——六类。→ 判据：**按图案名选实现，产出的是模板拼贴**；按性质选参数，才是在调一个活的系统。
- **★种子导航是标配**：显示当前种子、上一/下一、随机、跳到指定种子，并支持"一次出 100 个变体"当画廊。→ 判据：**只给一张成图，用户无法比较取舍**；变体浏览把"选哪个"变成用户自己的动作。
- **★单文件自包含**（除 CDN 一个脚本外全部内联），打开即用、可直接发人。→ 判据：**要装环境才能看的交互件，等于没交付**。
- 与既有条分工：`r1295A-2` 管复杂工程打包成单文件；本条管**模板固定/可变分区、种子可复现、参数设计口径**，重叠约 35%，独有增量 >60%。
- **提升层**：工具（p5/CSS 单文件产物）/ 工作流（固定区-可变区装配）/ 可复用 Skill（参数六类清单 + 种子导航规格）。触发词：viewer template、fixed vs variable、randomSeed/noiseSeed、same seed same output、seed navigation、100 variations、参数六类。

## r1307C-1 · 交付物要分"规范导出"与"阅读变体"：运行时状态不进导出，画面上每个计数都要有作者证据（来源：GitHub `tt-a1i/archify`·`DESIGN.md`，SHA `eaf1c8bc3dc1deaa529e83a0f627f27192a0674a`，2026-12-14 r1307C 经 GitHub MCP 实拉；逐串命中 `Viewer state stays outside canonical exports; proof remains portable and deterministic` / `keep runtime exploration outside canonical SVG, raster, Share Card, and WebM backgrounds` / `Viewer glow, overlays, focus, and temporary marks are removed from visual exports unless the export explicitly owns that narrative` / `derive every focus, reachability query, route, story, source link, receipt, and count from authored or locally verified evidence` / `it never says blast radius or breakage`；全库 `canonical export` 0 / `规范导出` 0）

- **★两类产物必须分开命名**：**规范导出**（SVG/PNG/WebM/分享卡）只含作者声明的内容；**阅读变体**（带焦点光晕、搜索高亮、临时标记、证据胶囊的运行时视图）永远不冒充导出。→ 判据：**导出必须"可移植且确定"**——同一份作者内容重开一次应得到同一张图；带运行时状态的截图不算交付件。
- **★导出前有一张剥除清单**：焦点/选中光晕、临时面板、遮罩、搜索高亮、viewer-only 的证据胶囊、动画帧。→ 判据：**凡"只有看着的时候才存在"的东西，一律在导出前删掉**；确需保留的阅读变体（如带方向与计数头的分享卡）必须在其标题与回执里**自称变体**。
- **★画面上每个数字都要有出处**：节点数、连线数、最大跳数、来源链接、回执里的计数——全部由"作者声明的"或"本地核验过的"证据生成。→ 判据：**估算出来的计数就是伪造证据**，宁可留空也不填一个看着合理的数。
- **★回执用词按证据强度封顶**：图的上下游可达只能报"节点数/连线数/最大跳数"，不许升级成"爆炸半径/影响面/破坏"（那需要独立的代码分析证据；`wb-code-review` 已有"列调用者不是爆炸半径"，本条管的是**图上措辞的封顶规则**）。
- **落地**：交付 HTML/图之前跑一遍导出三问——①这张图里有没有运行时状态？②有的话删了还讲得清吗？③图上每个数字我能不能指到出处。
- **提升层**：工作流（导出/阅读变体分离）／可复用 Skill（导出剥除清单 + 计数出处三问）。触发词：canonical export、viewer state、portable and deterministic、strip focus glow、 authored evidence、maximum hops、blast radius wording cap。

## r1313A-3 · 介质规则三问（KB 镜像）（来源：GitHub `heygen-com/hyperframes`·`skills/hyperframes/references/spec.md` §A look built from a medium，SHA `ac756a0fab94c2d02acfba9b2bbff55ac058868c`，2026-12-14 r1313A 实拉）

- ★look 成立的判据：它是一套介质的规则，不是一套配色；说出构成部分与每部分的承载权限。
- ★Riso 五部分实例：平色纸+纤维噪（无渐变）/ ink A 必读文字与结构线 / ink B 唯一荧光强调、每帧一处焦点 / 叠印出第三色且 B 版错位 3px / 渐变全是网点。
- ★运动来自介质本身（逐版印刷 vs 整体淡入；纸裁抬、墨印、玻璃折射、粘土压）；换介质仍成立＝贴皮。
- ★三问：哪几部分 / 每部分只许承载什么 / 介质自己怎么动。
- 提升层：模型（风格判据）/ 可复用 Skill（介质三问）。

## r1541C-2 · 内联 HTML/SVG 产物的硬约束：体积三档、能力要声明、默认永不同源（来源：docs.openclaw.ai `tools/show-widget`，24,972 B，2026-12-23 r1541C 实拉；逐串命中 `Up to 10 MiB of UTF-8 data, including OpenClaw's wrapper` / `Discord accepts HTML up to 48 KiB` / `at most 8KB of UTF-8 JSON` / `Requires pin: true` / `netOrigins` / `tools (prompt, an allowlisted read binding, or cron.trigger:<jobId>)` / `queries (up to eight named GitHub Actions queries)` / `capabilityState: none, pending, rejected, or granted` / `Widgets run in an opaque origin with a restrictive Content Security Policy` / `The iframe never gets allow-same-origin` / `Inline widgets cannot make API connections` / `A pinned widget can fetch only the HTTPS origins that were declared and granted` / `at most 32 widgets per session` / `the error also goes to the agent so it can send corrected code` / `requires operator.write`）

- **★体积分三档，按渠道算不是按内容算**：通用 `widget_code` **≤10 MiB**（含包装）；Discord **HTML ≤48 KiB**、标题 ≤80 字符；结构化 `report` 的 JSON **≤8KB** 且**必须 `pin: true`**。判据：给 Discord 做长 HTML 一定会被截，先按最严渠道设计。
- **★"能显示"和"能联网"是两件事**：内联件跑在 **opaque origin + 严格 CSP**，**永不给 `allow-same-origin`**，**不能发 API 请求**；只有 `pin` 到仪表盘的副本能按声明的 `netOrigins`（精确 HTTPS 源）、`tools`（白名单只读绑定或 `cron.trigger:<jobId>`）、`queries`（最多 8 条命名查询）申请权限。
- **★能力要审，状态要读**：`capabilityState` 为 `pending` 等操作者审仪表盘权限卡、`rejected` 要回头看申请范围与会话策略；**不要把 rejected 当成"再点一次"**。
- **★定时轮的限制更死**：只能在持久会话里用，且必须 `pin: true`、**不能设 `presentation.target`**。
- **★配额是覆盖制**：每会话（无会话时每 agent）最多 **32 个**，新增会**挤掉最旧的**。判据：靠 widget 当"留言板"会静默丢历史。
- **★报错会写回给生成方**：脚本语法错误直接报行列；最近一个 widget 的运行错误会**回给 agent 要求改正**（需 `operator.write`）。判据：交付前先自检 HTML/SVG 语法，别让用户先看到报错。
- **提升层**：工具（产物契约与权限申请）／可复用 Skill（交付形态选择：内联 vs 仪表盘）。触发词：10 MiB / 48 KiB / 8KB report、pin、netOrigins、capabilityState、opaque origin、32 个上限。

## r1610A-1 · 通用网页视觉方向与版式纪律：先按页面职责决定要不要 Hero，正文只留 3 个字号，禁装饰性标签/按钮墙（来源：`google-gemini/demolab` `skills/gemini-frontend-design/SKILL.md` 3,718 字符，2026-12-25 r1610-A 经 GitHub 实拉 https://raw.githubusercontent.com/google-gemini/demolab/main/skills/gemini-frontend-design/SKILL.md；逐串命中 `Skip a hero banner when immediacy is the point` / `at most 3 font sizes across the body` / `never placing tiny \`< 13px\`` / `zero eyebrow kickers` / `No button walls or nested card cages` / `never \`ease-in\` or \`transition: all\``）

- **事实：视觉方向从主题材料与环境推导，不靠类别反射**——用户给了明确风格就全力执行；未指定时从主题的真实材料、环境、受众取色与节奏。不要默认暖米色+锈橙/陶土（只在 prompt 提到 artisanal/craft/food/warm 时也会自动落进去）或深石板+霓虹紫；可走大胆色块、深烘/森林/墨/海洋暗色、冷建筑石/银、阳光粉彩、画廊白。导航桌面保持单行，品牌字标明显比菜单链接更重；Hero 页让图像/渐变从 `y=0` 顶到边缘、导航无边框叠在上面，滚动固定后要有干净表面分隔。
- **开屏按页面职责选，Hero 不是默认**——新闻首页、博客、dashboard、分析台、文档、搜索/目录索引、工具、极简简历**直接开进活内容/工作台/文档页**，绝不把正文压在 `100vh` 营销横幅下面；只有品牌、产品、店面、活动、作品集、长故事配 Hero。Hero 禁止 `50/50` 左右分栏（左 H1+段落+按钮，右媒体框），让标题与主视觉占满整宽/居中/纵深；H1 配 **≤1–2 行短文案（≤25 词）** + 1 个主 CTA，**不要**在 Hero 底部追加 3–4 列 KPI/规格条或分隔线。Hero 下屏必须延续同一色彩与材质野心，不能落到通用三等分卡片。
- **正文排版硬预算**——全站 **≤2 个字体家族**（一个多字重无衬线，或一对分工明确的字体）；不要为价格/计时/数字加第 3 个等宽字体（代码/文档/终端除外），用正文体的 `font-variant-numeric: tabular-nums`。正文区域**最多 3 个字号**（`heading`/`body`/`sm` 三档）；子标题、按钮、标签用字重/字体/颜色区分，不要再造 20–24px 中间档；只有用户明确要密集 dashboard/多列表时才允许第 4 档。Hero 的 H1 与导航品牌字标不计入 3 档。**首屏不得出现 `<13px`（0.8125rem）文字**；所有正文段落与列表同一 body 字号（不要首段放大、列表缩成说明小字）；标签/表头用 sentence case 不用拉开字距的全大写；正文 ≤65ch；大标题 tracking 收紧 `-0.02em~-0.05em`。
- **禁装饰与交互纪律**——章节直接从 H1/H2 开始，禁止 eyebrow/kicker；禁止非交互的装饰性 chip/badge/pill/方框分类标签；禁止无真实顺序的 `01`/`02` 编号和假 `LIVE`/`SCROLL` 提示；每个内容区最多 1 个主 CTA，模式/筛选/尺寸选择用分段控件/tabs/radio/switch/`select`/画布交互，不要按钮墙；卡片不嵌套（用留白、1px 分割线或浅表面色分组）；标题直接说用户收益，不写裸规格；生成文案禁 em dash 与带空格的 en dash；动效只动 `transform`/`opacity`/`clip-path`，**过渡 140–240ms + ease-out（如 `cubic-bezier(0.22,1,0.36,1)`），禁 `ease-in` 与 `transition: all`**；尊重 `prefers-reduced-motion`。
- **★交付前双检**——① 代码/文案按清单过：开屏形态匹配、≤2 字体、≤3 正文档、零 eyebrow/chip、最多 1 CTA、无嵌套卡片、无 em dash；② 启本地服务实拍：桌面开屏 + 桌面折叠下方整屏 + `390x844` 手机，检查导航单行、滚动后 header 分隔、文字/图像不碰撞、横向不溢出、标题不截断，一次修完。判据：只截首屏不拍折叠下方=没验收。
- **★反面**：新闻站/工具站套 100vh Hero；Hero 用 50/50 分栏 + 底部 KPI 三列；正文出现 4–5 个中间字号；每个卡片塞 eyebrow + 胶囊标签 + 双按钮；用 `transition: all` 和 `ease-in`。
- **判重**：`Skip a hero banner when immediacy is the point`、`at most 3 font sizes across the body`、`zero eyebrow kickers` 全库 0；与既有 `r1294B-2`（设计哲学/90% 视觉）和 `wb-visual-gen` 反 AI 味基线互补——本条是**通用网页的版式预算与开屏职责判据**，可机检可验收。**提升层**：工作流（网页视觉方向与验收顺序）/ 可复用 Skill（版式预算检查清单）。触发词：format-fit opening、hero spec strip、3 font sizes、eyebrow kickers、button walls、140–240ms ease-out、390x844。

## r1610A-2 · 4K 多平面滚动视差站：三层真景深 + 固定 16:9 舞台 + 逐帧对比度像素验收（来源：同上仓库 `skills/nano-banana-parallax/SKILL.md` 6,310 字符，2026-12-25 r1610-A 经 GitHub 实拉 https://raw.githubusercontent.com/google-gemini/demolab/main/skills/nano-banana-parallax/SKILL.md；逐串命中 `4K` / `z-scene` / `z-mid` / `z-near` / `clean-rgba` / `last-line vertical clearance` / `check-contrast` / `cover-allow-busy-bg`）

- **事实：先写 Shot/Sightline/Continuity 计划再生成**——默认 5–6 个场景：全幅封面 + ≥3 个中段故事场景 + 收尾终章；每章按同一 `16:9` 画幅设计，封面与多数章节做 **3 个真图像平面**（`z-scene` 背景焦点、`z-mid` 中景落地主体、`z-near` 近镜头边框/孔洞），仅紧凑特写允许 2 层。封面标题放在共享 `16:9` 叠层里、Z 序夹在 `z-scene` 与 `z-mid/z-near` 之间，让前景剪影局部压住大字边缘但保持可读。三个景深机制：窗/孔分景（前景室内框带透明开口 + 4K 远景）、近镜头边框（0.5–2m 贴边，视差速为背景 2–3x）、中景主体分离（底部出血、放在开放配重区）。相邻场景只做连续单向转场（推进穿窗/横向追随遮挡/上提檐帘/对开门闭合换景/纯摇镜），禁止同边来回“溜溜球” wipe；遮挡换景时用 `clip-path` 把新景裁在遮挡物不透明脊背内，避免双曝光重影。
- **生成与清理**——`z-scene` 先生成不透明底，**先目检再生成前景**：确认焦点视线开阔、计划给 `z-mid`/`z-near` 的区域没被主地标占住，并检查 `1366x768` 短屏上最低一行正文/CTA 的垂直净空（通常在视口 56–62% 以下），若地平线/树线/台沿落在该带内，当场重生成或改构图。前景 `z-mid`/`z-near` 都带 `--background transparent --ref <scene>` 生成原生 4 通道 RGBA PNG；`clean-rgba` 做边缘扩边（bleed）并 `inspect-alpha` 检查；对称门扇用 `--split-left/--split-right` 导出两半；方向光明显单侧时重生成而不是硬镜像。只允许自家生成的 4K 图或用户资产做 `--ref`，moodboard 只提炼「Style Anchor」一句文本，不复刻受版权保护样式。`GEMINI_API_KEY` 只在环境变量/本地 `.env` 用 `node --env-file` 注入，不进源码、CLI 参数、仓库或 `dist/`；生成并发 ≤2，遇限流退回串行。
- **舞台工程**——用 `position: fixed; inset: 0` 全视口舞台 + 滚动高度 spacer，避免 Chromium HiDPI 下 `position: sticky` 长滚轨裁剪；所有层放进同一 `16:9` 容器并预留约 6–10% overscan，视差时不漏边。字号与纵向偏移同时绑宽高（如 `clamp(..., min(3.2vw,5.2dvh), ...)`）；边缘锚定的 RGBA 前景只限制向内行程，向外可多收 10–30%+，配合场景 `scale(1.12–1.22)` 平移留净空。4K `<img>` 不加 `decoding="async"`，启动后异步 `img.decode()` 预热；新景严格在 wipe/门缝关闭时激活（无提前激活 padding），仅当 100% 被遮或出视口后才 `visibility:hidden`、清 `will-change`、`filter:none`；任意滚动位置同时活跃 4K 纹理 ≤6。首屏启动等待用 `img.complete && naturalWidth > 0` + load/error/timeout，不用 `Promise.all(img.decode())`；`?screenshot=1` 直接隐藏 loader 防截到淡出残影。
- **验收**——暴露确定性 QA 钩子 `?p=<0..1>`、`?screenshot=1`、`?reducedMotion=1`，并在 `screenshot-ready` 时导出可见文字框 `{label,color,fontSize,fontWeight,x0,y0,x1,y1}`。Playwright 一次拍 `1440x900`、`1366x768`、`390x844`、`reducedMotion` 与转场边界帧 `start-0.001/start/25%/50%/95%`；`check-contrast` 用像素底图算 WCAG 中位数（正文/小字 ≥4.5:1，大字 ≥3.0:1）、最差 15% 像素、3×2 子格最小对比、底部 30% 末行对比与背景亮度方差 `bg_std`（标记地平线/杂物穿越），任一失败非零退出；仅封面标题压前景时加 `--cover-allow-busy-bg`，正文/章节标题/按钮/导航必须严格过。另把每章原始 4K 底板与实时截图并排看：是否像同一台相机拍的照片、地标有没有被前景遮住、最末行文字在两种桌面比例都不压地平线/树线、转场无闪白/无中途 cull 弹跳。交付前删 `work/` 与临时 QA 截图，留静态目录 `index.html/styles.css/app.js/assets/` 并用本地服务复验。
- **★反面**：把平面背景 + 一个前景剪影假装 3D；同一边丢道具再原路缩回；`text-shadow` 糊在大面积杂景上硬凑对比；没等 `z-scene` 目检就批量生成前景导致透视/比例错；用 `Promise.all(decode)` 卡死首屏；首帧导航没隐藏或隐藏了仍能 Tab 聚焦（用 `inert` 或 `visibility:hidden`）。
- **判重**：`z-scene`、`z-near`、`clean-rgba`、`last-line vertical clearance`、`cover-allow-busy-bg` 全库 0；与 `r1610A-1` 静态网页版式、`r1609C-4` 研究配图、`wb-ui-visual-qa` 常规截图 QA 分工，本条专管**多平面 4K 滚动视差站**的资产-舞台-QA 全链。**提升层**：工作流（2.5D 视差制作）/ 工具（clean-rgba、check-contrast 验收口径）。触发词：parallax、z-scene/z-mid/z-near、16:9 overscan、clean-rgba、check-contrast、bg_std、1366x768、cover-allow-busy-bg。

## r1313A-3 · 一个 look 是一套介质规则而不是一套配色：五部分 + 介质自己怎么动（来源：GitHub `heygen-com/hyperframes`·`skills/hyperframes/references/spec.md` §A look built from a medium，SHA `ac756a0fab94c2d02acfba9b2bbff55ac058868c`，2026-12-14 r1313A 经 GitHub MCP 实拉；逐串命中 `A look holds together when it is the rules of one medium, not a palette` / `paper: one flat colour with a fibre noise, no gradients` / `ink A: every word that must be read and every structural line` / `ink B: one fluorescent accent, one focus per frame` / `where the inks overlap a third colour appears, and the B plate sits 3 px off register` / `halftone: every gradient is dots` / `the frame is printed, plate by plate, not faded in` / `paper is cut and lifted, ink is printed, glass refracts, clay is pressed`；全库 `介质规则` 0 / `错位 3px` 0 / `一版一版印` 0）
- **★风格立得住的条件是「一套介质的规则」，不是一套配色**：换成同色系另配一套照样散；判定办法是能否说出它由哪几部分构成、每部分只许承载什么。
- **★五部分实例（Riso，只作参照不照搬）**：纸＝一张平色 + 纤维噪、不许渐变；ink A＝所有必读文字与结构线；ink B＝一个荧光强调色、每帧只一处焦点（数字、条、盖章）；叠印＝两色交叠处出现第三色、B 版错位 3px；网点＝所有渐变都是网点。
- **★运动必须来自同一介质**：帧是一版一版印上去的，不是整体淡入；纸是被裁与抬起的、墨是被印上的、玻璃是折射的、粘土是被压的。→ 判据：**把动作换到另一个介质上仍然成立，说明 look 只是贴皮**。
- **★写任何 look 都按三问**：它由哪几部分构成／每部分只许承载什么／这种介质自己怎么动。换介质就重答这三问，不搬上一套答案。
- **与 `r1294B-2`／`r1295A-2` 分工**：那两条管视觉哲学与单文件打包；本条管「配色 ≠ 风格，须给介质规则与介质运动」，重叠 <25%。
- **落地**：出图/出页前先写一句「这套 look 是 X 介质」，写不出介质名就回到配色阶段重做。
- **提升层**：模型（风格判据）／可复用 Skill（介质三问）。触发词：look from a medium、介质规则、risograph 五部分、叠印错位 3px、halftone 网点、medium motion、配色不是风格。

## r1541C-2 · 内联 HTML/SVG 产物的硬约束：体积三档、能力要声明、默认永不同源（来源：docs.openclaw.ai `tools/show-widget`，24,972 B，2026-12-23 r1541C 实拉；逐串命中 `Up to 10 MiB of UTF-8 data, including OpenClaw's wrapper` / `Discord accepts HTML up to 48 KiB` / `at most 8KB of UTF-8 JSON` / `Requires pin: true` / `netOrigins` / `tools (prompt, an allowlisted read binding, or cron.trigger:<jobId>)` / `queries (up to eight named GitHub Actions queries)` / `capabilityState: none, pending, rejected, or granted` / `Widgets run in an opaque origin with a restrictive Content Security Policy` / `The iframe never gets allow-same-origin` / `Inline widgets cannot make API connections` / `A pinned widget can fetch only the HTTPS origins that were declared and granted` / `at most 32 widgets per session` / `the error also goes to the agent so it can send corrected code` / `requires operator.write`）
- **★体积分三档，按渠道算不是按内容算**：通用 `widget_code` **≤10 MiB**（含包装）；Discord **HTML ≤48 KiB**、标题 ≤80 字符；结构化 `report` 的 JSON **≤8KB** 且**必须 `pin: true`**。判据：给 Discord 做长 HTML 一定会被截，先按最严渠道设计。
- **★"能显示"和"能联网"是两件事**：内联件跑在 **opaque origin + 严格 CSP**，**永不给 `allow-same-origin`**，**不能发 API 请求**；只有 `pin` 到仪表盘的副本能按声明的 `netOrigins`（精确 HTTPS 源）、`tools`（白名单只读绑定或 `cron.trigger:<jobId>`）、`queries`（最多 8 条命名查询）申请权限。
- **★能力要审，状态要读**：`capabilityState` 为 `pending` 等操作者审仪表盘权限卡、`rejected` 要回头看申请范围与会话策略；**不要把 rejected 当成"再点一次"**。
- **★定时轮的限制更死**：只能在持久会话里用，且必须 `pin: true`、**不能设 `presentation.target`**。
- **★配额是覆盖制**：每会话（无会话时每 agent）最多 **32 个**，新增会**挤掉最旧的**。判据：靠 widget 当"留言板"会静默丢历史。
- **★报错会写回给生成方**：脚本语法错误直接报行列；最近一个 widget 的运行错误会**回给 agent 要求改正**（需 `operator.write`）。判据：交付前先自检 HTML/SVG 语法，别让用户先看到报错。
- **提升层**：工具（产物契约与权限申请）／可复用 Skill（交付形态选择：内联 vs 仪表盘）。触发词：10 MiB / 48 KiB / 8KB report、pin、netOrigins、capabilityState、opaque origin、32 个上限。
- **r1610A-1** 通用网页视觉方向与版式纪律：按页面职责决定是否 Hero，正文 ≤3 字号、首屏禁 <13px、≤2 字体家族，禁 eyebrow/装饰 chip/按钮墙/嵌套卡片，过渡 140–240ms 且禁 transition:all（来源：google-gemini/demolab gemini-frontend-design/SKILL.md 3,718 字符，2026-12-25 r1610-A 实拉；逐串命中 `Skip a hero banner when immediacy is the point` / `at most 3 font sizes across the body` / `zero eyebrow kickers`）→ 全文见 `references/knowledge-base.md` §r1610A-1；本行仅留路由。
- **r1610A-2** 4K 多平面滚动视差站：5–6 场景、z-scene/z-mid/z-near 三层真景深、固定 16:9 舞台+6–10% overscan、RGBA 抠图 clean-rgba、Playwright 四视口+转场边界帧、check-contrast 像素对比度验收（来源：demolab nano-banana-parallax/SKILL.md 6,310 字符，2026-12-25 r1610-A 实拉；逐串命中 `z-scene` / `clean-rgba` / `check-contrast` / `last-line vertical clearance`）→ 全文见 `references/knowledge-base.md` §r1610A-2；本行仅留路由。
