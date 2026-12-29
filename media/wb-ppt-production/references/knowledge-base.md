# wb-ppt-production · 知识库

来源：GitHub `yb2460/harness-anything`（WPS/README.md、WPS/PPT制作/WPS-PPT自动化制作-完整工作流.md、WPS/ppt-engine/README.md），2026-12-06 实拉。以下只保留可迁移的骨架与判据；repo 内 16 套院校页是**实例**，配色与文案不可照搬。§11 另含 2026-12-08 实拉的 PPTAgent / CyberPPT 等 5 个仓库的出稿流程证据。

> **[kb-split-v2] 2026-12-26 两层索引改造**：原有 73 节 / 128679 B 正文已**逐字外置**到 `kb/` 下 3 个分片（单片 ≤60000 B，节不被切断），本文件只保留原始说明 + 分片索引。查法：先在本表定位片号 → `Grep` 该片 → 读 1 节。原文字未改、只换路径。

## 分片索引

| 片 | 文件 | 节数 | 字节 | 首节 | 末节 |
|---:|---|---:|---:|---|---|
| 1 | `kb/001.md` | 38 | 59,011 | 1. 为什么三文件分离 | r1367C-3 · 从别处复制来的幻灯片带“同步数据”，会按原稿时间被判定要不要覆盖（来源 |
| 2 | `kb/002.md` | 31 | 59,939 | r1368C-1 · 隐藏幻灯片是页级 `@show="0"`（省略即显示），母版形状可用本 | r1471C-1 · 一次编辑一次观测：步级渲染反馈把版面错误钉到那一步 |
| 3 | `kb/003.md` | 4 | 9,490 | r1472A-1 · 推理预算只抬硬门槛、复看才抬细节：36 配置最好 77.34 而中位  | r1500B-1 · 四种能力必须分开声明：能保留、能渲染 ≠ 能编辑；静态预览不证明播放（ |

## 六、设计铁律
- 标题居中、无下划线、≤4 字；标题与首个内容至少隔 24pt。
- 每页一个主张：≤80 中文字；图表/表格/卡片至少两种。
- 表格：≤10 行（含表头）、≤3 列、行高 ≥28；长文本先缩写或拆页，不靠缩字号硬塞。
- 图表：透明底、黑字、无白字/浅灰字；品牌色只做色块；同一页图表风格统一。
- 背景母版铺满，任何元素不遮挡底图关键区。

## 七、WPS COM 七个坑（引擎层已内置规避）
1. `Adjustments.Item(1)=x` 在 Python 里语法错误，写 `sp.Adjustments[1] = x`。
2. `Bold` 只在 `True` 时赋值；部分 WPS 版本赋 `False` 会抛异常。
3. `WordWrap=False` 与居中/右对齐同用会让文字跑出页面；**默认用 `True` + 控制列宽/字数**，只有左对齐短文本才考虑 `False`。
4. 多行 + 垂直居中在 WPS 会算错；改顶对齐 + 手动下移。
5. `AddTable` 的单元格边框 API 不稳定；表格用矩形拼接（表头色块 + 交替底色 + 文本框）。
6. 生成前必须 `taskkill` 释放 WPS 锁，否则 `SaveAs` 可能静默失败、产出 0KB。
7. 中文字体固定"微软雅黑"/SimHei；系统缺字体会显示方块。

## 八、交付前验收
- PPTX 能打开、页数与清单一致、PDF 页数一致；
- 逐页看：标题未压内容、右文未越界、表格未换行遮挡、数字与标签不重叠、图表未盖住母版；
- 数据页能指回来源；待核实项有标记；
- 保留 `slides` 数据与 `template_bg.png`，便于下一版只换数据重跑。

详细坐标表、元素 JSON 结构、图表模板与报错对照见 `references/knowledge-base.md`。

## 九、版本记录
- **v1.3.0（2026-12-13，r1301B）**：新增图示三节——语义模式先行选型、复杂度预算与删除四问、连线六条硬规则与反模式清单；来源 `cathrynlavery/diagram-design` 一手 SKILL.md。
- **v1.1.0（2026-12-08）**：新增 §零 出稿七步（底稿为抖音图文，按 PPTAgent / CyberPPT 实证修正三处）；§二 前挂"内容阶段"分工；来源补 3 条；KB 增 §11 证据与仓库清单。
- v1.0.0（2026-12-06）：初始版。Harness Anything 三文件分离 + 960×540 坐标网格 + 元素路由 + 七个 WPS 坑。

## r1313A-2 · 版面的构图数字：主角 ≥40%、每页一个主运动、信息 2.5s 内上屏、字太多删词不缩字（来源：GitHub `heygen-com/hyperframes`·`skills/hyperframes/references/spec.md` §Composition numbers，SHA `ac756a0fab94c2d02acfba9b2bbff55ac058868c`，2026-12-14 r1313A 经 GitHub MCP 实拉；逐串命中 `The hero of a shot fills at least 40% of the frame's height or width` / `A small object in the middle of an empty frame is never a shot` / `One hero move per shot` / `Secondary moves travel 50-70% as far, start 100-200 ms after it` / `its information is on screen within about 2.5 s, then it holds` / `any paused frame reads as a finished poster` / `Something new every 2-4 s` / `at least 28 px at 1080` / `held 0.5 s + 0.3 s a word` / `Too many words: cut words, never shrink type`；全库 `hero 40%` 0 / `one hero move` 0 / `2.5s 信息卡` 0 / `删词不缩字` 0）
- **★主角至少占画面高或宽的 40%**：小物件悬在空画面中央不算一镜——推近、裁切，或给它一个世界。→ 判据：**缩到手机大小还能一眼认出主角，才算占了位**；一页里没有 40% 的主角，观众就没有落点。
- **★每页只有一个主张动作**：次级运动只走 50–70% 的距离、晚 100–200ms 出发，其余元素一律静止。→ 判据：**两个同等力度的动画＝观众不知道该看哪里**；想动第二个，先删掉第一个或让它降级。
- **★故事型每一页都要推进**：后一页由前一页引起，读起来是「所以／于是」的因果，不是并排口号。→ 判据：**把两页顺序对调还讲得通，说明它们没有推进关系**。
- **★信息卡走另一套节奏**：信息约 2.5s 内全部上屏，然后停住，使**任何暂停帧都像一张完成的海报**。→ 判据：要等动画播完才看得懂的信息卡不合格（导出 PNG、打印、被截图时只剩半句）。
- **★节奏与文字的下限**：每 2–4s 出现新东西（有音乐时每小节换一次版式）；可读文字 ≥28px@1080（约短边 2.6%），停留 0.5s + 每词 0.3s。→ 判据：**字太多就删词，绝不缩字号**；缩字是把成本转嫁给观众的眼睛。
- **与 `r1301B-2` 复杂度预算分工**：那条管图内元素上限（9 节点/12 箭头）；本条管**版面权重与时间预算**，重叠 <20%。
- **提升层**：模型（版面判据）／工具（可复核的像素与毫秒阈值）。触发词：hero 40%、one hero move、secondary 50-70%、2.5s card、new thing every 2-4s、28px、cut words not type。

## r1314B-3 · 风格是"系列语法"不是素材：每次先拉取校验、禁凭记忆重建，创作者的脸/声/素材/系列名一律不借（来源：GitHub `heygen-com/hyperframes`·`skills/style-sampling/SKILL.md`，SHA `3da521aa69040246f4cab7d7a242e98afb07281b`，2026-12-14 r1314B 经 GitHub 工具实拉全文；逐串命中 `A good episode is one the series' own viewers would take for the next upload` / `Never use a creator's face, voice, footage, logo or show name` / `Pull every time, resuming included` / `replaces any that differs` / `Never rebuild a template from memory, the web or a copy found elsewhere` / `Never run a kit tool from a template this session did not pull` / `Two stops belong to the person: the storyboard and the draft` / `prices, estimates, balances and credits used are not volunteered`；全库 `凭记忆重建` 0）
- **★合格标准是"系列老观众会当成下一集"**：结构、节奏、观感、图形与声音都要对上，但换成**这个人的主题与声音**（有主持人的系列换成他本人的脸）。
- **★只借语法，不借身份**：创作者的脸、声、素材、logo、节目名一律不进成品，也不进你对用户的说法。
- **★模板必须现拉现校验，禁止凭记忆重建**：每次使用（含续跑）都先拉一次，与源端已核验文件比对并替换任何有差异的副本；本次会话没拉过的模板不许拿来跑工具；也不许用网上副本或"我记得它长这样"重建。
- **★两个停点归用户**：分镜与初稿各停一次；额度/价格/余额/已用量不主动播报，硬上限写进配置文件而不是逐个调用传参，续跑时先问这条上限是否仍然有效。
- **★别被模板吞掉主题**：新主题要按系列语法重排，而不是把旧脚本换几个名词。
- **分工**：`r1313A-2` 管版面构图阈值；`r1313A-3` 管介质规则；本条管**风格模板的复用纪律与用户停点**，重叠约 25%。→ **提升层**：工作流（模板复用 → 分镜 → 初稿的停点）／可复用 Skill（借语法不借身份）。触发词：style template、pull every time、never rebuild from memory、creator identity、storyboard/draft stops、credit limit file。

## r1361C-3 · 一张幻灯片必须同时挂到版式与母版两个必需部件，最小页也带占位符形状（来源：Microsoft Learn《Working with presentation slides》3,287B +《Working with slide layouts》3,166B（均引 ISO/IEC 29500），2026-12-15 r1361C 实拉；逐串命中 `Each instance of the Slide class must also be associated with instances of the SlideLayout and SlideMaster classes` / `All of these class instances ... are required to create the minimum number of XML elements necessary to represent a new slide` / `new PlaceholderShape（）` / `new P.TextBody（…）`；全库 `SlideMasterPart` 0）
- **★“新建一页只放一个文本框”不是合法最小页**：`<p:sld/>` 要指向 `<p:sldLayout>`，而版式又指向 `<p:sldMaster>`；部件关系断了，文件能打开但该页在部分客户端被判损坏。
- **★最小页的骨架里本就有一个占位符 `<p:sp>`**：`NonVisualShapeProperties + PlaceholderShape + TextBody + Paragraph`，标题/正文都往占位符里写才能继承版式的字号与位置；另起文本框就绕开了继承链。→ 判据：**“字号/位置不跟模板走”，先看是不是没走占位符**。
- **提升层**：工具（部件关系）/ 工作流（新建页顺序：先版式后内容）。触发词：sldLayout、sldMaster、PlaceholderShape、最小页、部件关系。

## r1473A-3 · 先按槽位容量约束写作、再渲染；通过率分母是全部请求（全文已下沉至 references/knowledge-base.md 同名小节，r1473 预算下沉）
- 写作前先算每个槽位能放多少字（capacity-aware slots），溢出属上游字数问题，不是排版问题。
- 四道确定性闸门（geometric / readability / asset-integrity / obvious-factual-error）先过，审美分（conditional CHE）只算在合格品上；可编辑性单独一栏。
- 报通过率必须写分母（全请求 / 已产出 / 已交付）：论文点名既有系统只对已完成输出打分而隐藏请求级失败。PRR 81.3%（621 篇分母），单份成本 USD 0.38。来源：arXiv 2608.02218 PosterMELD，2026-12-20 r1473A 实拉；判重 `PosterMELD` 0 · `2608.02218` 0 · `capacity-aware` 0。
