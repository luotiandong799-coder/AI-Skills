---
name: wb-ppt-production
description: 通过 Windows + WPS/Office COM 按模板与 JSON 批量生成数据驱动型 PPTX/PDF（母版/图表/构建三分离）；构建前先过 spec 量纲/安全区/占位符闸门（附校验脚本）。适用：9-15 页汇报、答辩、院校/机构介绍等固定版式批量出稿。不适用：单张图片转可编辑 PPT（转 image-to-editable-pptx）或纯 HTML 报告（转 visual-report-html）。
version: 1.22.3
agent_created: true
sources:
- GitHub `yb2460/harness-anything` · `WPS/README.md`（PPT 自动化架构、布局规范、图表规范）
- GitHub `yb2460/harness-anything` · `WPS/PPT制作/WPS-PPT自动化制作-完整工作流.md`（三文件分离、坐标表、元素规范、报错表）
- GitHub `yb2460/harness-anything` · `WPS/ppt-engine/README.md`（引擎化封装、七个 WPS 兼容坑）
- 抖音图文「河林说营销 · AI做PPT的6步流程」（v.douyin.com/U3PabkiV5LY，2026-12-08 实拉；仅作假设，逐条核验后修正为七步，见 §零、§九）
- GitHub `icip-cas/PPTAgent`（EMNLP 2025，5.3k★，2026-12-08 实拉；两阶段：参考稿分析→大纲→逐页编辑动作 + 视觉审查）
- GitHub `crazyykhllc-bit/CyberPPT`（2.0k★，2026-12-08 实拉；三阶段强制流程、逐页还原、多层门禁）
module: PI
modules: PI
---

# wb-ppt-production（数据驱动 PPT 生产）

适用：**版式固定、内容变化**的 9–15 页演示（院校/机构介绍、数据汇报、答辩）。先定版式与坐标，再灌数据；不做"一页一页手工调"。

## 零、内容前置：出稿七步（原六步的修正版）

> 底稿是抖音图文《AI 做 PPT 的 6 步流程》。骨架成立（内容先于生成、把修改点前移），但改了 3 处：删掉"先写全长逐字稿"、把"每个风格各做 1–3 页样片"改成"同一页对比"、补"逐页视觉审查"。

1. **任务单**（不做这步别开工）：讲给谁 / 总时长或页数 / 听完要带走什么 / 场合（投屏讲还是发出去自己看）/ 禁忌（不能出现的数字、说法、竞品名）。
2. **喂料出大纲**：先让它回报"读了哪些文件、引用了哪几段"，再出大纲，防只读开头就往下编。每页标题写**结论句**，不写名词——"华东复购 41%，是全国 1.8 倍"优于"市场现状分析"。判据：标题连起来读像摘要 → 过；像目录 → 重写。
3. **页面 brief，不写逐字稿**：每页"一句话结论 + ≤3 条支撑 + 需要的图表/图"。逐字稿只在确需口播时写，且必须排在 brief 之后；先写逐字稿会把页面做成讲稿截图，每页必然冲破 80 字上限。
4. **逐页生成，禁止一次出全套**：一次一页；发现它在"一次性还原全片"立刻叫停，否则只给骨架页。判据：上一页过眼，才开下一页。
5. **同页样片对比**：挑最难的一页（通常图表页），让 1–2 个候选风格做**同一页**；更省的做法是先出固定风格样张选定，再锁色板/网格/字号阶梯（§四）。
6. **逐页视觉审查**：每页渲染成图，逐页查标题压内容、元素越界、表格换行、数字压标签、图表盖母版，当页改完再往下走。
7. **收尾**：AI 到 90%，剩 10%（换行、字号、小图标、曲线）自己收；"首版到预期 80%"是经验值，不是验收标准。

判据总纲：**修改点越靠前越便宜**——任务单 > 大纲 > 页面 brief > 单页 > 全片。

## 一、三文件分离（先立骨架）

```
work/
├── template_bg.png   # 母版底图：从用户 PPTX 的 media 里取一张 16:9 图
├── gen_charts.py     # 所有图表，输出到 images/，透明底
├── build_ppt.py      # 只做两件事：读 slides 数据 → 按 type 路由画元素
├── images/           # chart_*.png
└── out/              # output.pptx / output.pdf
```

判据：**改内容只动 slides 数据，改品牌只动顶部 3 个颜色常量，改图表只重跑 gen_charts.py**。三者互相不 import，任何一处改动不需要读另外两个文件。

## 二、五步工序

本节从"页面清单"开始；清单怎么来，先按 §零 的 1–3 步走完（任务单 → 结论式大纲 → 页面 brief）。

1. **提母版**：解压 PPTX，取 `ppt/media/*.png` 中最大的一张另存 `template_bg.png`；确认 16:9。没有模板就让用户给一版，不凭空设计母版。
2. **定品牌与事实**：查品牌色 HEX、排名/规模/年份等数据，逐条留来源；查不到就标待核实，不编数。
3. **出图表**：matplotlib，`transparent=True`、`dpi≥250`、文字 `#333333`、品牌色只用于柱/块填充；每张图单独存 PNG。
4. **装页面**：先写页面清单（页标题 + 每页 elements），再按坐标表填；每页 ≤80 中文字、≥2 种视觉元素（图/表/卡/编号圆）。
5. **构建与目视**：先 `taskkill` 掉 wps/wpp 释放锁，再跑构建；WPS 可见模式逐页看一眼，导出 PDF 核对页数与溢出。

## 二·A · 量纲闸门：spec 只收整数 pt，字号只收两位小数（构建前一次校验）

§三 坐标表的单位是 **pt**；进引擎按 `Pt(x)` 落地为 `int(x*12700)` EMU。四条判据，全部在 spec 层判、不进构建：

1. **画布必须整数 pt**：`960×540 pt` → `12,192,000×6,858,000 EMU`，正好 16:9。若有人按英寸小数写 `13.333″`，`int(13.333*914400)=12,191,695`，短 305 EMU，`cx*9==cy*16` 当场不成立 → 几何值带小数即判 `UNIT_SUSPECT`，先换算回整数 pt 再继续。
2. **字号只许两位小数**：`a:rPr/@sz` 是"百分之一 pt 的整数"（`ST_TextFontSize`），`19.5` 合法（→1950），`19.555` 会被截成 1955/1956 且写回后读不回原值 → 超过两位小数判 `FONT_SUBPOINT`。
3. **安全区在 JSON 层判死**：`x≥0`、`y≥90`、`x+w≤960`、`y+h≤518`，越界报 `OUT_OF_SAFE_AREA` 并带页号＋元素下标；不要等导出 PDF 再目视补漏。
4. **占位符清零才许构建**：`{{kpi_east}}` 一类变量必须被 data.json 全部解析，残留即 `UNRESOLVED_PLACEHOLDER` 阻断，防模板词上屏。

复核：`scripts/deck_spec_check.py`（spec.json 与 data.json；退出码 0/1）。来源：python-pptx `pptx/util.py` 的 `_EMUS_PER_PT=12700`／`_EMUS_PER_INCH=914400`（2026-12-29 实拉）＋ `ST_TextFontSize` 百分之一 pt 口径。

## 三、坐标网格（960×540 pt）

| 元素 | x | y | w | h | 规格 |
|---|---|---|---|---|---|
| 顶部品牌条 | 0 | 0 | 960 | 4–6 | 品牌色 |
| 页面标题 | 60 | 14 | 840 | 38–44 | SimHei 40–48，品牌色，居中，无装饰线，≤4 字 |
| 内容起始 | — | **≥90** | — | — | 标题下至少留 24pt；宁多勿少 |
| 左图 | 30–50 | 90–100 | 440–520 | 210–260 | 等比，不压标题 |
| 右文每行 | 545–580 | 92 起 | 350–420 | 22–26 | 行距 34–36，一行一个文本框 |
| 底部总结条 | 30 | 498 | 900 | 28 | 品牌色底 + 白字 14pt |
| 安全下边界 | — | ≤518 | — | — | 任何元素不得越界 |
| 2×3 卡片 | 22/332/642 | 80/225 | 295 | ≈145 | 仅顶部 4–5pt 彩线，无灰底 |

## 四、字号阶梯

H1 40–48（SimHei，品牌色）/ H2 24–26 / H3 20–22 / 正文 18–20（#333）/ 卡片说明 16–17 / 注释 14–15（#666）/ 表格 13–15 / 大数字 28–36（Arial）/ 数字标签 13（#666）/ 底条 14（白）。

## 五、元素路由（type → 一个绘制函数）

`text`（x/y/w/h/text/fs/color/bold/align/font/line_spacing）、`image`、`shape`（rect/circle/line）、`table`（rows/cols/data/header_color）、`card_list_wide`（目录：编号圆+标题+副标题）、`num_big`（数字 40% + 间隙 10% + 标签 50%，防重叠）、`tagline_bar`（固定 y=498）。

判据：**新增版式=新增一个 type 和一个函数**，不改主循环；主循环只有"遍历 slides → 遍历 elements → `ROUTERS[type]`"。

## 六、设计铁律（全文见 references/knowledge-base.md）
## 七、WPS COM 七个坑（引擎层已内置规避）（全文见 references/knowledge-base.md）
## 八、交付前验收（全文见 references/knowledge-base.md）
## 九、版本记录（全文见 references/knowledge-base.md）
## r1295C-2 · pptxgenjs 的脚枪清单：画布早已定死、颜色写错就坏包（全文见 references/knowledge-base.md）
## r1301B-1 · 图示选型：先选语义模式，再选图形类型（全文见 references/knowledge-base.md）
## r1301B-2 · 复杂度预算：9 节点、12 箭头、2 焦点、2 注释，超了拆图（全文见 references/knowledge-base.md）
## r1301B-3 · 连接线六条硬规则与反模式清单（全文见 references/knowledge-base.md）
## r1313A-2 · 版面的构图数字：主角 ≥40%、每页一个主运动、信息 2.5s 内上屏（全文见 references/knowledge-base.md）
## r1314B-3 · 风格是"系列语法"不是素材：每次先拉取校验、禁凭记忆重建（全文见 references/knowledge-base.md）
## r1361C-1 · 版式默认是“用完即删”的：`preserve` 不写就等于 false（全文见 references/knowledge-base.md）
## r1361C-2 · 母版元素上不上页，由 `showMasterSp` /（全文见 references/knowledge-base.md）
## r1361C-3 · 一张幻灯片必须同时挂到版式与母版两个必需部件，最小页也带占位符形状（全文见 references/knowledge-base.md）
## r1362C-1 · 主题色由「12 个色槽 + 一层 clrMap 映射」两段构成（全文见 references/knowledge-base.md）
## r1362C-2 · 字体方案分 major/minor 两套，每套三路字体；中文跟（全文见 references/knowledge-base.md）
## r1362C-3 · 备注页是一条独立部件链：备注页 + 备注母版 + 备注母版的主题（全文见 references/knowledge-base.md）
## r1363C-1 · 切换是每页一个 `p:transition`，自动前进由两个属性决定（全文见 references/knowledge-base.md）
## r1363C-2 · 动画时间线有一副固定骨架：tnLst → par →（全文见 references/knowledge-base.md）
## r1363C-3 · 动画与“构建表”是两套声明：bldLst 说怎么分步，行为节点说怎么动（全文见 references/knowledge-base.md）
## r1364C-1 · 图片是“两套坐标”：`spPr` 定外框、`srcRect（全文见 references/knowledge-base.md）
## r1364C-2 · 图片字节在 media 部件里，XML 只存关系 id（全文见 references/knowledge-base.md）
## r1364C-3 · 图片的“身份证”在 `cNvPr`：id 唯一、name 不唯一（全文见 references/knowledge-base.md）
## r1365C-1 · `avLst` 是形状的“参数表”，不是计算结果（全文见 references/knowledge-base.md）
## r1365C-2 · 三种自动缩放是三条不同策略，省略即“不自动”（全文见 references/knowledge-base.md）
## r1365C-3 · 位置尺寸与翻转都在 `xfrm`，且形状/图表/表格的框架共用同一个元素（全文见 references/knowledge-base.md）
## r1366C-1 · 页面尺寸只是“背景画布”，对象可以落在它外面（全文见 references/knowledge-base.md）
## r1366C-2 · `useBgFill` 不是“透明”，而是把正后方的背景“切一块”填进形状（全文见 references/knowledge-base.md）
## r1366C-3 · 组合形状靠“一个变换”管多个子形状，坐标分外层与子层两套（全文见 references/knowledge-base.md）
## r1367C-1 · 嵌入字体只存“生成端挑的那部分字符”，四个字重各一条关系（全文见 references/knowledge-base.md）
## r1367C-2 · 批注作者是“一条作者记录 + 一个 lastIdx 游标”（全文见 references/knowledge-base.md）
## r1367C-3 · 从别处复制来的幻灯片带“同步数据”，会按原稿时间被判定要不要覆盖（全文见 references/knowledge-base.md）
## r1368C-1 · 隐藏幻灯片是页级 `@show="0"`（省略即显示），母版形状可用本页（全文见 references/knowledge-base.md）
## r1368C-2 · 放映行为住在 `presentationPr/showPr（全文见 references/knowledge-base.md）
## r1368C-3 · 背景是 `p:bg`：`bgPr` 直接给填充、`bgRef` 按（全文见 references/knowledge-base.md）
## r1369C-1 · 一套幻灯片可以有多种播法：`custShow` 是独立的“放映顺序表”（全文见 references/knowledge-base.md）
## r1369C-2 · 两个尺寸各管各的：`sldSz` 是放映画布，`notesSz（全文见 references/knowledge-base.md）
## r1369C-3 · `presentation` 的子元素是**有序**序列，四张（全文见 references/knowledge-base.md）
## r1370C-1 · 幻灯片文字的默认格式在母版的 `txStyles` 里，三段各管一类（全文见 references/knowledge-base.md）
## r1370C-2 · 纠正：`sldLayoutIdLst` 不在（全文见 references/knowledge-base.md）
## r1370C-3 · `presentationPr` 是放映之外的“属性中枢”（全文见 references/knowledge-base.md）
## r1370C-4 · 还有第二个属性中枢 `viewPr`：七个视图偏好 + 网格间距 +（全文见 references/knowledge-base.md）
## r1371C-1 · 页码/页脚/日期/页眉的开关在母版与版式上，页上留下的是占位符（全文见 references/knowledge-base.md）
## r1371C-2 · 表格/图表/OLE 在幻灯片上是同一个壳：`p:graphicFrame（全文见 references/knowledge-base.md）
## r1372C-1 · 表格外观 = `tableStyleId` 定样式 + `tblPr（全文见 references/knowledge-base.md）
## r1372C-2 · 表格文字贴边不是文本框内边距：`tcPr` 四个 `mar*（全文见 references/knowledge-base.md）
## r1372C-3 · 表格几何是“列宽逐列 + 行高逐行”：`gridCol/@w` 与（全文见 references/knowledge-base.md）
## r1373A-1 · 表格样式的“十四条 + 基准”：`wholeTbl` 是全关态，开关打开＝套用同名元素的格式，元素为空则开关白开（正文见 `references/knowledge-base.md` §r1373A-1；来源：Microsoft Learn《TableStyle 类（a:tblStyle）》drawing.tablestyle 155,202B，2026-12-16 r1373A 实拉；逐串命中 `Fourteen elements make up the styling information` / `The formatting associated with the wholeTbl element defines the table formatting when all options are off` / `do not define any formatting and therefore have no effect to the table when toggled` / `styleName="No Style, Table Grid"` / `Parent Elements tblPr`；全库 `wholeTbl` 0、`band1H` 0）

## r1373A-2 · 四个角单元格是“开关的交叉产物”：`nwCell`/`neCell`/`swCell`/`seCell` 只在首尾行列开关同时打开时才生效（正文见 `references/knowledge-base.md` §r1373A-2；来源：Microsoft Learn《TableStyle 类》drawing.tablestyle 155,202B，2026-12-16 r1373A 实拉；逐串命中 `The four cell specific formatting options are enabled when overlapping options are toggled on` / `when the first row, and first column formatting options are enabled, any formatting within the northwest cell is also be applied` / `neCell, nwCell, seCell, swCell`；全库 `neCell` 0）

## r1373A-3 · 备注页文字样式只在 `notesMaster/notesStyle`，改幻灯片母版不影响备注；且规范页把 notesMaster 自述成“handout master”属笔误（正文见 `references/knowledge-base.md` §r1373A-3；来源：Microsoft Learn《NotesMaster 类（p:notesMaster）》presentation.notesmaster 146,602B，2026-12-16 r1373A 实拉；逐串命中 `This element specifies an instance of a handout master slide` / `notesStyle (Notes Text Style)` / `CT_NotesMaster` / `Parent Elements Root element of PresentationML Notes Master part`；全库 `notesStyle` 0，`notesMaster` 8 均为 r1362C-3 部件链语境）

## r1374A-1 · 单元格边框是六条独立线段（四边＋两条对角线），只设一边也是合法边框（正文见 `references/knowledge-base.md` §r1374A-1；来源：Microsoft Learn《TableCellProperties 类（a:tcPr）》drawing.tablecellproperties 152,126B，2026-12-16 r1374A 实拉；逐串命中 `lnB (Bottom Border Line Properties)` / `lnBlToTr (Bottom-Left to Top-Right Border Line Properties)` / `lnTlToBr (Top-Left to Bottom-Right Border Line Properties)` / `lnL (Left Border Line Properties)` / `lnR (Right Border Line Properties)` / `lnT (Top Border Line Properties)` / `we have a solid line defined as the left border of the cell`；全库 `lnBlToTr` 0、`lnTlToBr` 0，r1372C-2 同页仅讲 `mar*` 边距未及边框线）

## r1374A-2 · 单元格填充与形状填充是两套：`blipFill/@dpi` 缺省或 0 时用图片自带 DPI，`@rotWithShape` 决定填充是否跟着转（正文见 `references/knowledge-base.md` §r1374A-2；来源：Microsoft Learn《BlipFill 类（a:blipFill）》drawing.blipfill 141,688B，2026-12-16 r1374A 实拉；逐串命中 `it is possible to have two fills specified for a picture object` / `dpi (DPI Setting)` / `If not present or zero, the DPI in the blip is used` / `the fill is transformed with the same rotation` / 子元素 `blip` / `srcRect` / `stretch` / `tile`；全库 `rotWithShape` 0）

## r1374A-3 · `cell3D` 有两个父元素：逐格 `tcPr` 与样式 `tcStyle`，3D 效果按单元格生效（正文见 `references/knowledge-base.md` §r1374A-3；来源：Microsoft Learn《Cell3DProperties 类（a:cell3D）》drawing.cell3dproperties 138,674B，2026-12-16 r1374A 实拉）

## r1375A-1 · `effectLst` 是六类位置共用的效果容器：八个效果子元素固定，渲染顺序由引擎决定（正文见 `references/knowledge-base.md` §r1375A-1；来源：Microsoft Learn《EffectList 类（a:effectLst）》drawing.effectlist 13,280 字，2026-12-16 r1375A 实拉；全库 `effectLst` 0、`effectDag` 0）

## r1375A-2 · `outerShdw` 的属性有作用次序：`algn` 先执行并设定缩放／斜切／偏移的原点（正文见 `references/knowledge-base.md` §r1375A-2；来源：Microsoft Learn《OuterShadow 类（a:outerShdw）》drawing.outerShadow 14,640 字，2026-12-16 r1375A 实拉；全库 `outerShadow` 0）

## r1375A-3 · `prstShdw` 只有 `prst`／`dir`／`dist`／颜色可调且 `rotateWithShape` 恒 false；`softEdge` 只羽化边缘不动填充（正文见 `references/knowledge-base.md` §r1375A-3；来源：Microsoft Learn《PresetShadow 类（a:prstShdw / a:softEdge）》drawing.presetShadow 13,226 字＋drawing.softedge 10,938 字，2026-12-16 r1375A 实拉；全库 `prstShdw` 0、`presetShadow` 0、`softEdge` 0）

## r1376A-1 · `a:reflection` 是一条由四个百分比定型的 alpha 斜坡，`dir` 与 `fadeDir` 是两个互不替代的方向（正文见 `references/knowledge-base.md` §r1376A-1；来源：Microsoft Learn《ReflectionEffect 类（a:reflection）》drawing.reflection 200/14,674 字，2026-12-16 r1376A 实拉；逐串命中 `Specifies the direction of the alpha gradient ramp relative to the shape itself` / `Specifies the direction to offset the reflection` / `starting reflection opacity` / `ending reflection opacity` / `Parent Elements cont (§20.1.8.20); effectDag (§20.1.8.25); effectLst (§20.1.8.26)` / `CT_ReflectionEffect`；全库 `a:reflection` 0、`fadeDir` 0、`CT_ReflectionEffect` 0）

## r1376A-2 · `p:defaultTextStyle` 是没有母版时的文字兜底层，只装在 `presentation` 里，按九级列表给样式（正文见 `references/knowledge-base.md` §r1376A-2；来源：Microsoft Learn《DefaultTextStyle 类（p:defaultTextStyle）》presentation.defaulttextstyle 200/13,956 字，2026-12-16 r1376A 实拉；逐串命中 `The text style defined here can be referenced when inserting a new slide if that slide is not associated with a master slide` / `defPPr (Default Paragraph Style)` / `lvl9pPr (List Level 9 Text Style)` / `Parent Elements presentation (§19.2.1.26)` / `CT_TextListStyle`；全库 `defaultTextStyle` 3（均为 r1369C-3 的子元素次序语境）、`defPPr` 0、`lvl1pPr` 0）

## r1376A-3 · `a:gradFill` 用 `gsLst` 定色带、用 `lin` 或 `path` 定渐变样式，`tileRect` 可把色带缩成小片再铺满（正文见 `references/knowledge-base.md` §r1376A-3；来源：Microsoft Learn《GradientFill 类（a:gradFill）》drawing.gradientfill 200/14,192 字 ＋《GradientStop 类（a:gs）》drawing.gradientstop 200/12,874 字，2026-12-16 r1376A 实拉；逐串命中 `The desired transition colors and locations are defined in the gradient stop list (gsLst) child element` / `there are two styles-- a linear shade style as well as a path shade style` / `it is possible to define a "tile" rectangle which is smaller than the bounding box` / `the tile rectangle is tiled across the bounding box` / `This position is specified in the range [0%, 100%]`；全库 `gradFill` 2（仅作填充类型名出现）、`a:gsLst` 0、`tileRect` 0、`ST_TileFlipMode` 0）
## r1377A-1 · `a:innerShdw` 只有三个旋钮，没有对齐也没有缩放——内阴影永远长在边缘之内（正文见 `references/knowledge-base.md` §r1377A-1；来源：Microsoft Learn《InnerShadow 类（a:innerShdw）》drawing.innerShadow 200/21,275 字，2026-12-16 r1377A 实拉；逐串命中 `A shadow is applied within the edges of the object according to the parameters given by the attributes` / `blurRad` `ST_PositiveCoordinate` / `dir` `ST_PositiveFixedAngle` / `dist` / `CT_InnerShadowEffect`；全库 `innerShdw` 仅作 r1375A-1 子元素名出现、`CT_InnerShadowEffect` 0）

## r1377A-2 · `a:blur` 连 alpha 一起糊、`grow` 决定能否溢出边界，还能挂在 `blip` 上做图片级虚化（正文见 `references/knowledge-base.md` §r1377A-2；来源：Microsoft Learn《Blur 类（a:blur）》drawing.blur 200/16,002 字，2026-12-16 r1377A 实拉；逐串命中 `applied to the entire shape, including its fill` / `All color channels, including alpha, are affected` / `Specifies whether the bounds of the object should be grown as a result of the blurring` / `the blur effect does not extend beyond the original bounds of the object` / `Parent Elements blip` / `CT_BlurEffect`；全库 `CT_BlurEffect` 0、`grow (Grow Bounds)` 0）

## r1377A-3 · `a:fillOverlay` 是“第二层填充＋混合模式”，一个形状可以叠两套填充（正文见 `references/knowledge-base.md` §r1377A-3；来源：Microsoft Learn《FillOverlay 类（a:fillOverlay）》drawing.fillOverlay 200/20,457 字，2026-12-16 r1377A 实拉；逐串命中 `specify an additional fill for an object and blend the two fills together` / `blend (Blend)` `ST_BlendMode` / 子元素 `blipFill` / `gradFill` / `grpFill` / `noFill` / `pattFill` / `solidFill` / `CT_FillOverlayEffect`；全库 `fillOverlay` 仅作 r1375A-1/r1376A-3 的子元素或挂点名出现、`CT_FillOverlayEffect` 0）

## r1471C-1 · 一次编辑一次观测：步级渲染反馈把版面错误钉到那一步（全文见 references/knowledge-base.md）
## r1472A-1 · 推理预算只抬硬门槛、复看才抬细节：36 配置最好 77.34 而中位 24.38（来源：arXiv 2609.29718 PPTBench） · （全文已下沉 references/knowledge-base.md 同名小节）
## r1473A-3 · 先按槽位容量约束写作、再渲染；通过率分母是全部请求（全文已下沉至）（全文见 references/knowledge-base.md）
## r1500B-1 · 四种能力必须分开声明：能保留、能渲染 ≠ 能编辑；静态预览不证明播放（全文见 references/knowledge-base.md）
