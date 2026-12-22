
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
