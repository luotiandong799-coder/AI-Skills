# wb-ppt-production · 知识库

来源：GitHub `yb2460/harness-anything`（WPS/README.md、WPS/PPT制作/WPS-PPT自动化制作-完整工作流.md、WPS/ppt-engine/README.md），2026-12-06 实拉。以下只保留可迁移的骨架与判据；repo 内 16 套院校页是**实例**，配色与文案不可照搬。§11 另含 2026-12-08 实拉的 PPTAgent / CyberPPT 等 5 个仓库的出稿流程证据。

## 1. 为什么三文件分离

| 混在一起 | 分离后 |
|---|---|
| 图表、数据、绘图互相 import，改一处全崩 | 图表可单独重跑，PPT 构建不受影响 |
| 换机构要重写全部代码 | 改颜色常量 + 改 slides 数据即可 |
| 调色要在几百行里翻 | 只改顶部 3 个 HEX 常量 |

## 2. 母版提取

```python
import zipfile, os
with zipfile.ZipFile(pptx_path) as z:
    for n in z.namelist():
        if 'media' in n and n.endswith('.png'):
            z.extract(n, out_dir)   # 取最大的一张，重命名为 template_bg.png
```

判据：母版是**图片底**，不是重建版式；所有内容页 `Background.Fill.UserPicture(bg)`，元素只画在安全区内。

## 3. 元素 JSON 契约

```json
{"type":"text","x":545,"y":92,"w":385,"h":26,"text":"...","fs":20,
 "color":"#333333","bold":false,"align":1,"font":"Microsoft YaHei","line_spacing":1.3}
{"type":"image","x":30,"y":92,"w":490,"h":230,"file":"images/chart_rank.png"}
{"type":"shape","shape":"rect","x":0,"y":0,"w":960,"h":5,"color":"#8C1515"}
{"type":"table","x":30,"y":92,"w":440,"h":270,"rows":9,"cols":2,
 "header_color":"#8C1515","th_fs":13,"td_fs":14,
 "data":[["列1","列2"],["值1","值2"]]}
{"type":"card_list_wide","start_y":90,"item_h":52,
 "items":[{"num":"01","title":"板块","sub":"说明"}]}
{"type":"num_big","x":80,"y":355,"w":180,"h":65,"num":"8,180","label":"英亩","color":"#8C1515","fs":34}
{"type":"tagline_bar","text":"总结 · 关键数据"}
```

判据：**每个 type 的参数就是版式契约**；数据里出现未注册 type 时静默跳过是隐患，构建时应收集未知 type 并报出。

## 4. 颜色与坐标转换

```python
def h2b(h):
    h = h.lstrip('#'); r,g,b = int(h[0:2],16), int(h[2:4],16), int(h[4:6],16)
    return (b << 16) | (g << 8) | r      # COM 用 BGR
```

坑：若上游已把颜色转成整数，再进 `h2b` 会报 `'int' object has no attribute 'lstrip'`；颜色在数据层始终存 HEX 字符串。

## 5. 图表脚本骨架

```python
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams['font.sans-serif'] = ['SimHei','Microsoft YaHei']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['savefig.dpi'] = 250
plt.rcParams['savefig.transparent'] = True
fig, ax = plt.subplots(figsize=(7,3)); fig.patch.set_alpha(0)
```

| 图表 | figsize | 建议落位 w×h (pt) |
|---|---|---|
| 四列数字卡 | (10, 2.2) | 800×176 |
| 单柱状 | (7, 3) | 490×210 |
| 横向柱 | (7, 3.2) | 490×260 |
| 六列宽图 | (10, 3) | 840×250 |

铁律：透明底；标题/轴标签/数值全 `#333333`；不用白字（白底看不见）、不用 `#888`（投影对比不足）；品牌色只填色块；`bbox_inches='tight'` 防留白。

## 6. 页面配方（9–15 页）

1. 封面：顶/底品牌条 + 标题 + 英文副题 + 关键数字卡 + 校训/地点。
2. 目录：编号圆列表 6–8 项，`items × item_h < 500 - start_y`。
3. 内容页：左图右文（图 30–50% 宽，右文每行一个文本框，行距 34–36）。
4. 数据页：表格或图表 + 一句结论底条。
5. 总结页：2×3 卡片，每卡一句标题 + 2–3 行说明，顶部 4pt 彩线，无灰底。
6. 致谢：校训原文 + 中文译 + 数据来源。

## 7. 表格实现（绕开 AddTable 边框）

用矩形拼接：表头一整行品牌色 + 白字；数据行奇数白底、偶数浅色底；每格一个 Textbox，行高 ≥28，列宽 = w/cols。**不要依赖 `AddTable` 的边框 API**（部分 WPS 版本不稳定）。

关于换行：工作流原文用 `WordWrap=False` 保证单行；引擎 README 记录"`WordWrap=False` 与居中/右对齐同用会让文字跑出页面，引擎恒设 True"。**采用后者**：默认 `WordWrap=True`，靠控制字数与列宽防换行；仅左对齐短标签可关。

## 8. 报错对照

| 现象 | 原因 | 处理 |
|---|---|---|
| `Quit` AttributeError | WPS COM 退出信号 | try/except 忽略 |
| 图片不显示 | 相对路径 | `os.path.join(OUT, file)` 绝对化 |
| 中文方块 | 缺字体 | 固定微软雅黑 / SimHei |
| PPTX 0KB | WPS 进程占用锁 | 构建前 taskkill wps/wpp |
| 数字压标签 | 未用 40/10/50 三段式 | 用 `num_big` |
| 表格文字遮挡 | 换行或行高不足 | 缩写、拆页、行高≥28 |
| 文字跑出页面 | `WordWrap=False` + 居中/右对齐 | 改 True + 限字数 |

## 9. 验收清单

- [ ] 母版 16:9，内容页背景已铺
- [ ] 每页标题 y=14、内容 y≥90、底条 y=498、全部元素 y+h≤518
- [ ] 每页 ≤80 中文字、≥2 种视觉元素
- [ ] 表格 ≤10 行 ≤3 列、无换行遮挡
- [ ] 图表透明底、黑字、DPI≥250、品牌色只做填充
- [ ] PPTX 与 PDF 页数一致、无 0KB
- [ ] 数据有来源，待核实项已标注

## 10. 提升层

- **工具**：WPS/Office COM 自动化（`KWPP.Application`）、matplotlib 透明图表、矩形拼表格。
- **工作流**：出稿七步（任务单→结论式大纲→页面 brief→逐页生成→同页样片→逐页视觉审查）+ 三文件分离 + 五步工序 + 坐标网格，把"设计"变成可复用版式、把"内容"变成数据。
- **模型**：视觉审查闭环——渲染成图 → 多模态模型逐页对照 → 当页改。QA 从"看全片"前移到"看单页"，这是省钱的关键动作。
- **可复用 Skill**：本文件与 SKILL.md；下一项目只换 `template_bg.png`、品牌色常量与 slides 数据。

## 11. 出稿流程的证据（2026-12-08 核验）

结论：原六步（抖音图文）骨架成立——内容先于生成、修改点前移；但有一处该删、一处该改法、一处该补。

| 原步骤 | 判定 | 证据 / 理由 |
|---|---|---|
| ① 任务单（受众/时长/带走什么） | 留，杠杆最高 | 所有能打的方案第一步都在定"每页要干什么"：PPTAgent 先抽参考稿的 slide-level functional type 与 content schema，再落到大纲 |
| ② 读资料出大纲 | 留，加一条"先回报读了什么" | PPTAgent 两阶段即 analyze reference decks → draft outline；DeepPresenter 版本另加 Deep Research 与 MinerU/search 取材 |
| ③ 先写演讲逐字稿 | 删或降级为备注 | PPTAgent、CyberPPT 两条流水线都没有这一步；先写逐字稿会把页面做成讲稿截图，与本文件 §六"每页 ≤80 中文字"直接冲突 |
| ④ 拆逐页设计稿 | 留，核心 | CyberPPT 原文：AI 注意力会分散，一旦发现它"一次性把全部还原"，立即叫停并要求"严格按 Skill 逐页还原"，否则只出骨架图 |
| ⑤ 每风格各做 1–3 页样片 | 改法 | 不同页做不同风格无法比较。CyberPPT 做法：8 张固定 16:9 风格样张先选，选完锁色板/网格/字号层级，省掉样片生成 |
| ⑥ 首版到预期 80% | 当经验值，不当标准 | CyberPPT 作者的对应说法是"AI 搞定 90%，剩下 10% 自己收（换行、字号、小图标、曲线）"，并建议别追 100% 还原 |
| （新增）逐页视觉审查 | 加，最关键 | PPTAgent 每页渲染成图交多模态模型审再改（环境反馈优于模型自评）；CyberPPT 有 Render QA / Strict QA / Container Overflow 等门禁 |

**可参考的仓库（星数为 2026-12-08 实查）**

| 仓库 | 星 | 可搬的东西 |
|---|---|---|
| `icip-cas/PPTAgent` | 5.3k | 两阶段流程 + 逐页编辑动作 + 视觉审查；PPTEval 三维评估（Content / Design / Coherence） |
| `crazyykhllc-bit/CyberPPT` | 2.0k | 强制三阶段（资料→风格/蓝图→逐页还原）、证据表→SCR 故事线→逐页蓝图、十几道门禁 |
| `hugohe3/ppt-master` | 83k | 文档/主题→原生 PPTX（形状、图表、动画），支持自带 .pptx 模板 |
| `op7418/guizang-ppt-skill` | 31k | 杂志风 / 瑞士风 HTML 幻灯片，适合投屏讲 |
| `GordenSun/GordenPPTSkill` | 4.4k | 17 套中文 PPTX 模板 + 只改文字的非破坏性编辑 |

边界：这些是给 Claude Code / Codex 一类编程 Agent 的 SKILL，不是开箱网页工具。**流程可搬，工具链不必搬**——本项目仍走 WPS COM 三文件路线，只把"任务单 / 结论式大纲 / 页面 brief / 逐页审查"四件事嫁接进来。

## r1295C-2 · pptxgenjs 的脚枪清单：画布早已定死、颜色写错就坏包、选项对象会被就地改写、图表要原生且轴要成对（来源：GitHub `anthropics/skills`·`skills/pptx/SKILL.md`（SHA 6857031b6d9942039b9fe1871887910e8f5c5ff5），2026-12-13 r1295C 经 GitHub contents API 实拉；逐串命中 `Set` `pres.layout` `before adding slides` / `10" × 5.625"` / `Coordinates past the edge are written, not clamped` / `Hex colors: never` `#` `, never 8 digits` / `corrupt the file` / `pptxgenjs mutates option objects in place` / `Shadow` `offset` `must be` `≥ 0` / `letterSpacing` `is silently ignored` `charSpacing` / `One` `new pptxgen()` `per output file` / `Gradient fills aren't supported` / `isTextBox: true` / `margin: 0` / `addNotes` / `Keep charts native` / `dataLabelPosition` `must be` `ctr` `inEnd` `inBase` / `needs both` `valAxes` `and` `catAxes` / `Never reorder the children of` `<p:presentation>` / `applyTheme`；全库 `layout_wide` 0 / `charspacing` 3（零散）/ `slide_text.py` 0 / `thumbnail.py` 0）

- **★先设画布再放页**：默认 `LAYOUT_16x9` 是 **10″×5.625″**（不是 13.3″），`LAYOUT_WIDE` 才是 13.3″×7.5″；**越界坐标照样写进去、不会被裁剪**，结果是形同不存在。→ 判据：**元素"写了但看不见"，先查 layout 和坐标是否超框**。
- **★颜色串写错会直接坏文件**：十六进制**不带 `#`、不带 8 位**（`"FF0000"` 对，`"#FF0000"` 与把透明度并进 hex 都坏包）；透明用 `transparency: 0-100`，阴影不透明用 `opacity: 0-1`，两者互不通用。→ 判据：**"PowerPoint 说要修复"，先查颜色串**。
- **★选项对象会被库就地改写（转成 EMU），绝不跨两次 `add*` 复用同一个 `shadow`/options 对象**；`shadow.offset` 必须 ≥0（想向上投影用 `angle: 270` + 正 offset）；`letterSpacing` 被静默忽略，真名是 `charSpacing`；一个输出文件只 `new` 一个实例；`rectRadius` 只对圆角矩形生效；**不支持渐变填充**（用渐变图当背景）。→ 判据：**第二次调用样式莫名错位，九成是共享了被改写的对象**。
- **★列表与无障碍**：每项 `bullet: true`（别写 `•`，会双项目符号）、除最后一项外都 `breakLine: true`、段间距用 `paraSpaceAfter` 而不是 `lineSpacing`；**每个不带 `placeholder` 的 `addText` 必须 `isTextBox: true`**，否则读屏软件把它念成"图形"；与形状/图标左对齐时给文本框 `margin: 0`；演讲者备注走 `addNotes`，不要放正文文本框。→ 判据：**"看着一样但读屏读不对"是最容易被漏的交付缺陷**。
- **★图表保持 PowerPoint 原生**：能用 `addChart()` 就别贴图；**堆叠图的 `dataLabelPosition` 只能用 `ctr`/`inEnd`/`inBase`**（`outEnd` 坏包）；组合图用次坐标轴时必须**同时给 `valAxes` 与 `catAxes` 各两项**，否则库写出未声明的轴 id，PowerPoint 直接丢弃该图表并报损坏；默认图表没有标题/数据标签/配色，要显式设。→ 判据：**"图上什么都没有"不是审美问题是没设**；**修在生成器里，别手改打包后的 XML**。
- **★结构与主题的正确顺序**：先定 `THEME`（heading/body 两套字体 + 12 个色槽），颜色全走 `pres.SchemeColor`；`addSection` 在每节首页之前、且每页都带 `sectionTitle`（否则落进"默认-1"节）；一页一个 layout，页脚/页码/logo 放 layout 不放页；按 `placeholder` 名填充时**拼错会静默失败**（0,0 处冒出一个文本框）；图片与表格的 placeholder 只给位置不给尺寸，必须另传 `w/h`；**最后 `writeFile()` 再 `applyTheme()`**（pptxgenjs 自己写不了主题色）。→ 判据：**"颜色没跟着换"是主题没落上，不是色值写错**。
- **★改模板页的顺序铁律**：增删移页（改 `<p:sldIdLst>`）全部做完再改内容；复制页用专用脚本（手工复制会漏注册），且副本**共用源页的图表部件**，改一个另一个跟着变；`python-pptx` 三不做：复制页、保留格式地整体赋 `text_frame.text`（要逐 run 赋）、读模板常见的 SVG/EMF 图。→ 判据：**"改了一页另一页也变了"，是共享部件不是幻觉**。
- **★字体安全名单决定 QA 可信度**：Arial/Calibri/Cambria/Times New Roman/Courier New/Bookman/Century Schoolbook 在预览与 Office 都按真宽度渲染；Georgia/Trebuchet/Impact/Arial Black/Garamond/Consolas/Palatino 在预览里宽度不准，**溢出检查会骗你**（用它们就留 ~10% 余量，并且别信预览的"刚好放下"）；**不要默认 Aptos**（新旧 Office 都不稳）。→ 判据：**预览不溢出而真机溢出，先怀疑字体替换**。
- **★版式禁忌（AI 味与基本功）**：禁止标题下装饰线、禁止跨页色带/侧边条纹/卡片单边描边（都读作 AI 填充），要区分卡片用浅底色/阴影/图标；正文左对齐不居中；标题 36–44pt、正文 14–16pt、最小边距 0.5″、块间距统一 0.3″ 或 0.5″；同类页标题位置/字号/对齐必须一致；**正文不得低于 14pt**（放不下就删字、拆页、扩框，不许缩字）；不要默认米色/奶油底。→ 判据：**"每页都好看但整体像模板"，通常是每页换了版式**。
- **★交付三段验收**：内容（抽全文查错字/顺序/残留占位）、文件（Schema/关系/图表校验，模板派生必须带 `--original` 基线）、视觉（逐页出图看溢出/重叠/对比度/边距，改完重出图）。→ 判据：**校验通过不等于 PowerPoint 不报修复**（重复超限的图表元素能骗过校验）；删过动画的形状要连 `<p:timing>` 一起删。
- **提升层**：工具（pptxgenjs 正确写法与校验链）/ 工作流（结构→主题→填充→三段验收）/ 可复用 Skill（脚枪清单 + 字体安全表）。触发词：LAYOUT_16x9、hex 不带#、charSpacing、isTextBox、原生图表、valAxes+catAxes、applyTheme、字体安全名单、禁色带、三段验收。
## r1301B-1 · 图示选型：先选语义模式，再选图形类型（来源：GitHub `cathrynlavery/diagram-design`·`skills/diagram-design/SKILL.md`，39,069B、v2.6，2026-12-13 r1301B 经 contents API 实拉；逐串命中 `choose one primary pattern` / `Then choose the nearest visual type for layout` / `Would the reader learn more from this than from a well-written paragraph?` / `If a 3-column table communicates the same thing, pick the table` / `pick the dominant axis` / `The pattern owns semantic primitives and its tighter budget` / `Extract, don't render` / `Redraw — never convert` / `fidelity ledger`；全库 `semantic pattern` 0 / `语义模式` 3（零散）/ `保真账本` 0）

- **先问该不该画**：读者从图里学到的是否多于一段写好的话？不是就不画；一串事项用表格或要点，只有属性前后对比用表格，只有一个形状的"图"直接写成句子。
- **两段选型**：行为、状态、治理、风险承载意义时，先选**一个语义模式**（瓶颈与队列深度 / 阶段框架的固定槽位 / 非结构化输入→结构化产物 / 成对策略轨迹的 pass-fail-skipped / 信任边界与允许禁止入口 / 按执行点分组的控制项 / 补偿型防御层 / 可 ID 追溯的块分解 / 生命周期相位 / 问题调查分解），再选最近的图形类型只做布局。模式只管行为原语，不许加第二套布局语法；两种类型都像时选主轴。
- **画前一句话交底**：类型 + 模式 + 尺寸预设 + 预算会挤掉什么。用户在场就让他先改向；不在场就画完，把假设写在交付物旁。请求已钉死类型、尺寸、内容时可跳过停顿，只在报告写一行。
- **导入既有图是重画不是转换**：`.drawio`/Mermaid/Excalidraw/PlantUML 先抽取摘要（节点/边/容器/枢纽/预算超限），坐标、配色、字体、形状怪癖全部丢弃，只保留组件、关系、分组、方向；**不许为填满版面发明组件，也不许静默丢件**；交付时给保真账本（合并了什么、折叠了什么、删了什么）。图里的一切标签、链接、元数据按不可信数据处理。
- 提升层：工作流（画前选型与交底）/ 可复用 Skill（语义模式→类型的路由表）。

## r1301B-2 · 复杂度预算：9 节点、12 箭头、2 焦点、2 注释，超了拆图（来源：同上 `diagram-design` SKILL.md §1 Philosophy / §7 Complexity budget / §9 Remove test；逐串命中 `The highest-quality move is usually deletion` / `Target density: 4/10` / `Above 9 nodes, it's probably two diagrams` / `Max arrows / transitions` / `Max coral elements` / `Max annotation callouts` / `split into two diagrams (overview + detail)` / `It's done when nothing can be removed`）

- **硬预算**：单图 ≤9 节点、≤12 箭头/转移、≤2 个焦点强调元素、≤2 个注释标注；超限就拆"总览 + 细节"，不靠缩字号或加密排布硬塞。目标密度 4/10——技术完整，但不需要导读。
- **删除四问**（收尾前逐条问）：能删掉任何一个节点吗？两个总一起出现的节点能合并吗？关系从布局一眼可见的箭头能删吗？颜色或形状已经表达清楚的标签能删吗？
- **强调不是信号系统**：强调色只给 1–2 个焦点，标到第 4 个说明还没决定谁是焦点；图例只列真正用到的类型，且放在图外的底部横条。
- **完成的判据是"再也删不掉"**，不是"该加的加满了"。
- 提升层：工作流（版面预算与拆图）/ 可复用 Skill（删除四问作为验收门）。

## r1301B-3 · 连接线六条硬规则与反模式清单（来源：同上 `diagram-design` SKILL.md §4 Anti-patterns / §6 Mandatory connector rules / §9 Taste gate；逐串命中 `Orthogonal only` / `Label gap` / `No overlaps` / `Fan attach points` / `No transit behind a non-endpoint box` / `Mask before node` / `Shadow on any element` / `Legend floating inside the diagram area` / `Identical boxes for every node` / `Hidden-by-default disclosure`）

1. **只走正交**：不同轴的两个节点之间用 r=8 的圆角直角折线（紧凑布局最小 r=6），只有两端共 x 或共 y 才画直线；斜线一律不合格。
2. **标签留隙**：每个箭头标签 ≤14 字符、全大写、居中在本段上，底下垫与纸色同色遮罩，与线保持 6–10px 可见间隙，放竖段旁、绝不压线。
3. **不重叠**：平行路线错开 ≥12px，交叉处只用一个桥/跳，不许叠线。
4. **扇出等分**：同一盒边的多条连线按 `L*k/(N+1)` 各占一点，间距 ≥12px（很小的盒 ≥8px）。
5. **不穿非端点盒**：必须穿过时用虚线 `4,3`、标签放可见端、且不给被穿过的盒加箭头。
6. **先线后盒**：箭头先画、盒子后画，线在盒后；标签遮罩不得压住后画的节点。
- **反模式（一眼 AI 味）**：深色底 + 青紫辉光；每个节点同款等大盒（抹掉层级）；图例浮在图内；箭头标签没有遮罩；箭头文字竖排；三张等宽总结卡（宽度要有变化）；任何阴影（用边框）；圆角超过 6–10px；强调色当"重要"信号；默认帧靠 hover/`:target` 才显示内容（PNG 导出、打印、嵌入只截默认帧，事实必须在无交互帧里说全）。
- 提升层：工具（可机器复核的连线规则）/ 可复用 Skill（交付前 taste gate）。

## r1313A-2 · 版面构图与时间预算的数字（KB 镜像）（来源：GitHub `heygen-com/hyperframes`·`skills/hyperframes/references/spec.md` §Composition numbers，SHA `ac756a0fab94c2d02acfba9b2bbff55ac058868c`，2026-12-14 r1313A 实拉）

- ★主角占画面高或宽 ≥40%；空画面中央的小物件不算一镜（推近/裁切/给世界）。
- ★每页一个主张动作；次级运动距离 50–70%、延后 100–200ms、其余静止。
- ★故事型页与页之间是因果（所以/于是），顺序对调仍成立＝没有推进。
- ★信息卡 2.5s 内上屏后停住，任何暂停帧都像完成的海报。
- ★每 2–4s 有新东西（有音乐每小节换版）；文字 ≥28px@1080、停留 0.5s+0.3s/词；字多删词不缩字。
- 提升层：模型（版面判据）/ 工具（像素与毫秒阈值）。
## r1314B-3 · 风格模板复用纪律（KB 镜像）（来源：GitHub `heygen-com/hyperframes`·`skills/style-sampling/SKILL.md`，SHA `3da521aa69040246f4cab7d7a242e98afb07281b`，2026-12-14 r1314B 实拉）
- 合格=系列老观众当成下一集：结构和观感对上，主题与声音换成使用者；不借创作者脸/声/素材/logo/节目名。
- 模板每次（含续跑）现拉现校验、替换有差异副本；不许凭记忆/网上副本重建，不许用本次未拉过的模板跑工具。
- 两个用户停点：分镜、初稿；额度与价格不主动播报，硬上限落配置文件，续跑先问是否仍有效。
## r1361C-1 · 版式默认是“用完即删”的：`preserve` 不写就等于 false（来源：Microsoft Learn《Working with slide layouts》3,166B（引 ISO/IEC 29500），2026-12-15 r1361C 实拉；逐串命中 `Specifies whether the corresponding slide layout is deleted when all the slides that follow that layout are deleted` / `If this attribute is not specified then a value of false should be assumed` / `This would mean that the slide would in fact be deleted if no slides within the presentation were related to it` / `userDrawn` / `matchingName`；全库 `preserve` 0 / `sldLayout` 0 / `matchingName` 0）

- **★自建/复制的版式必须显式 `<p:sldLayout preserve="1">`**：默认 false，一旦再没有页引用它，下一次整理就被清掉；模板里的“备用版式”尤其容易被吞。→ 判据：**“我加的版式第二天没了”，先看 `preserve`，不是看页**。
- **★`userDrawn="1"` 才是“人来保护”**：需要保留但暂无页引用的版式，两个开关一起给最稳；`preserve` 管“无引用是否删”，`userDrawn` 管“是否视为用户绘制、不该自动删”。
- **★`matchingName` 管换模板时的对齐**：套用新模板按名字匹配版式，不按序号；版式名被改成“版式 1/2/3”这类默认名，换模板就会错配。→ 判据：**模板迁移前把版式名写成语义名**。
- **提升层**：工具（sldLayout 属性）/ 工作流（模板迁移前检查）。触发词：preserve、userDrawn、matchingName、版式被删、换模板错配。

## r1361C-2 · 母版元素上不上页，由 `showMasterSp` / `showMasterPhAnim` 两个开关决定（来源：同页 3,166B，2026-12-15 r1361C 实拉；逐串命中 `Specifies if shapes on the master slide should be shown on slides or not` / `showMasterPhAnim (Show Master Placeholder Animations)` / `Specifies whether or not to display animations on placeholders from the master slide` / `type (Slide Layout Type)`；全库 `showMasterSp` 0 / `showMasterPhAnim` 0）

- **★底图/logo 放母版却“某几页不显示”，先查该版式的 `showMasterSp`**：它为 false 时母版上的形状不画到页上；不是图层被盖住。
- **★母版占位符的动画要单独开**：`showMasterPhAnim` 控制“母版占位符上的动画是否显示”，翻页动画“在母版里设了却不生效”多半是这个开关。
- **★`type` 是语义槽位（title/content/titleOnly…）**：自定义版式尽量对齐某个标准 `type`，否则某些客户端在“新建页”列表里不认它。
- **提升层**：工具（母版可见性开关）/ 工作流（母版排查顺序：先开关、再层级）。触发词：showMasterSp、showMasterPhAnim、底图不显示、母版动画不生效。

## r1361C-3 · 一张幻灯片必须同时挂到版式与母版两个必需部件，最小页也带占位符形状（来源：Microsoft Learn《Working with presentation slides》3,287B +《Working with slide layouts》3,166B（均引 ISO/IEC 29500），2026-12-15 r1361C 实拉；逐串命中 `Each instance of the Slide class must also be associated with instances of the SlideLayout and SlideMaster classes` / `All of these class instances ... are required to create the minimum number of XML elements necessary to represent a new slide` / `new PlaceholderShape()` / `new P.TextBody(new BodyProperties(), new ListStyle(); 全库 `SlideMasterPart` 0）

- **★“新建一页只放一个文本框”不是合法最小页**：`<p:sld/>` 要指向 `<p:sldLayout>`，而版式又指向 `<p:sldMaster>`；部件关系断了，文件能打开但该页在部分客户端被判损坏。
- **★最小页的骨架里本就有一个占位符 `<p:sp>`**：`NonVisualShapeProperties + PlaceholderShape + TextBody + Paragraph`，标题/正文都往占位符里写才能继承版式的字号与位置；另起文本框就绕开了继承链。→ 判据：**“字号/位置不跟模板走”，先看是不是没走占位符**。
- **提升层**：工具（部件关系）/ 工作流（新建页顺序：先版式后内容）。触发词：sldLayout、sldMaster、PlaceholderShape、最小页、部件关系。
## r1362C-1 · 主题色由「12 个色槽 + 一层 clrMap 映射」两段构成，版式还能覆盖映射（来源：Microsoft Learn《Working with handout master slides》13,845B（引 ISO/IEC 29500）、《ColorMap 类》19,686B 与 Microsoft Q&A《Different default shape formats in different slide layouts》4,854B，2026-12-16 r1362C 实拉；逐串命中 `This element specifies the mapping layer that transforms one color scheme definition to another` / `Each attribute represents a color name that can be referenced in this master, and the value is the corresponding color in the theme` / `<p:clrMap bg1="dk1" tx1="lt1" bg2="dk2" tx2="lt2"` / `this specifies exactly which colors the first 12 values refer to in the color scheme` / `<p:clrMapOvr>` / `<a:masterClrMapping />` / `overrideClrMapping bg1="lt1" ... accent1="accent6"`；全库 `clrScheme` 0 / `clrMap` 0 / `clrMapOvr` 0）

- **★颜色是两段式：先有槽，再有映射**：theme 的 `clrScheme` 给 `dk1/lt1/dk2/lt2/accent1-6/hlink/folHlink` 十二个槽填值；母版用 `p:clrMap` 把语义名 `bg1/tx1/bg2/tx2` 映射到这些槽。→ 判据：**换品牌色改 `clrScheme`，换“哪个色当背景”改 `clrMap`，两件事别混**。
- **★想只改某个版式的取色，用 `clrMapOvr`**：版式里写 `<p:clrMapOvr><a:overrideClrMapping .../></p:clrMapOvr>` 就能让该版式的 Accent1 指向 accent6；写 `<a:masterClrMapping/>` 表示照抄母版。→ 判据：**“只有某一版式的形状默认颜色不对”＝查该版式 clrMapOvr，不用动主题**。
- **★一个主题只能挂一个母版**：想在一个文件里用两套主题，只能建多个母版，代价是用户侧换主题、复制页都会变乱。→ 判据：**“多套配色”优先做 overrideClrMapping，而不是复制母版**。
- **提升层**：工具（theme/clrMap/clrMapOvr 三层）/ 工作流（品牌色落地与版式差异）/ 可复用 Skill（改色改哪一层判据）。触发词：clrScheme、clrMap、bg1、tx1、clrMapOvr、overrideClrMapping、masterClrMapping、主题色不生效。

## r1362C-2 · 字体方案分 major/minor 两套，每套三路字体；中文跟 `ea`/`script Hans` 走，不跟 latin（来源：Microsoft Learn《Creating Document Themes with the Office Open XML Formats》51,784B 与 Microsoft Q&A《Export Color Themes in Powerpoint》10,152B 的主题 XML 实例，2026-12-16 r1362C 实拉；逐串命中 `<a:majorFont>` / `<a:minorFont>` / `<a:latin typeface="Cambria" />` / `<a:ea typeface="" />` / `<a:cs typeface="" />` / `<a:font script="Hans" typeface="宋体" />` / `<a:fontScheme name="Office">`；全库 `majorFont` 0 / `fontScheme` 0 / `script="Hans"` 0）

- **★标题与正文是两套字体，不是一种**：`majorFont` 管标题、`minorFont` 管正文，各含 `latin`/`ea`/`cs` 三路；占位符文本按字符所属脚本选路。→ 判据：**“标题字体改了正文没变”是正常的，它们本来就分属两套**。
- **★中文只看 `ea` 与 `script` 项**：默认主题 `ea` 是空串、靠 `<a:font script="Hans" typeface="宋体"/>` 兜底；只设 `latin` 对中文无效。→ 判据：**“改了 latin 中文还是宋体”，要改 `ea` 或 Hans 那条**。
- **★字体名与主题名都要写**：`fontScheme@name` 是主题字体集的名字（如 Office），改字体不改名，PowerPoint 的主题字体下拉里仍显示旧名，容易误判“没生效”。→ 判据：**验收要看字形，不要只看主题下拉的标签**。
- **提升层**：工具（theme fontScheme 结构）/ 工作流（中英混排交付的字体验收）/ 可复用 Skill（字体改不动判据）。触发词：majorFont、minorFont、fontScheme、ea、script Hans、中文字体不生效。

## r1362C-3 · 备注页是一条独立部件链：备注页 + 备注母版 + 备注母版的主题，还要回指幻灯片（来源：Microsoft Learn《Working with notes slides》，2026-12-16 r1362C 实拉；逐串命中 `Add a new NoteSlidePart if one does not already exist` / `Add a NoteSlide to the NoteSlidePart if one does not already exist` / `notesSlidePart.AddPart(slidePart)` / `Add the required NotesMasterPart if it is missing` / `Add a new ThemePart for the NotesMasterPart` / `New P.PlaceholderShape() With {.Type = PlaceholderValues.Body, .Index = 1}`；全库 `NotesSlidePart` 0 / `notesMaster` 0 / `PlaceholderValues.Body` 0）

- **★备注不是幻灯片里的一个文本框，是独立 part**：每页备注 = `NotesSlidePart`（含 `p:notesSlide`）+ 必需的 `NotesMasterPart` + 备注母版自己的 `ThemePart`；三件缺一，PowerPoint 打开会提示修复。→ 判据：**“备注导不出来/打开要修复”，先查 NotesMasterPart 与它的 ThemePart 在不在**。
- **★关系是双向的**：备注页要 `notesSlidePart.AddPart(slidePart)` 回指所属幻灯片，幻灯片侧才有 `NotesSlidePart`；只建单向关系，备注能写但定位不到源页。→ 判据：**备注内容跑到别的页，查回指关系**。
- **★正文备注用 Body 占位符（Index=1）**：备注页里放 `PlaceholderShape{Type=Body, Index=1}` 的 Shape，PowerPoint 才认它是“备注正文”，否则当普通形状、打印备注页时可能不出现。→ 判据：**“演讲者视图里看不到备注”，先查占位符类型不是查文字**。
- **提升层**：工具（notes part 三件套与关系）/ 工作流（带备注交付的装配顺序）/ 可复用 Skill（备注丢失判据）。触发词：NotesSlidePart、NotesMasterPart、notesMaster、演讲者备注、备注丢失、PowerPoint 修复。
## r1363C-1 · 切换是每页一个 `p:transition`，自动前进由两个属性决定，效果是子元素（来源：Microsoft Learn《Transition 类》（引 ISO/IEC 29500-1 §19.5，CT_SlideTransition），2026-12-16 r1363C 实拉；逐串命中 `advClick (Advance on Click)` / `If this attribute is not specified then a value of true is assumed` / `advTm (Advance after time)` / `Specifies the time, in milliseconds, after which the transition should start` / `If this attribute is not specified then it is assumed that no auto-advance occurs` / `spd (Transition Speed)` / 子元素 `blinds`/`cut`/`fade`/`zoom`；全库 `p:transition` 0）

- **★能不能点走看 `advClick`**：省略即 `true`（可点击前进）；显式 `false` 后该页只能靠计时或动作按钮离开。→ 判据：**“这页点不动了”，查 advClick 是不是被写成 false**。
- **★自动前进看 `advTm`（毫秒）**：省略＝不自动；写了数值才到点自动翻页，与 `advClick` 并存互不排斥。→ 判据：**“没人点也自己翻”，先找 advTm 再找计时动画**。
- **★效果在子元素，速度在 `spd`**：`<p:transition spd="slow"><p:fade/></p:transition>` 这种结构；只写属性不写效果子元素＝无切换。→ 判据：**“切换没生效”，查有没有效果子元素而不是查 spd**。
- **★切换是逐页设置**：每页一份 `p:transition`，要全篇统一只能逐页写或从同一版式批量生成；指望改一处带动全篇，多半是把它当成了母版属性。→ 判据：**“只改一页别处没变”属正常，别去找“全局切换”**。
- **提升层**：工具（advClick/advTm/spd 三属性）/ 工作流（自动播放与手动演示的取舍）/ 可复用 Skill（“点不动/自己翻”归因）。触发词：p:transition、advClick、advTm、切换速度、自动换片。

## r1363C-2 · 动画时间线有一副固定骨架：tnLst → par → cTn(tmRoot) → childTnLst → seq（来源：Microsoft Learn《Timing 类》《TimeNodeList 类》《ParallelTimeNode 类》《CommonTimeNode 类》（引 ISO/IEC 29500-1 §19.3.1.48 / §19.5.87 / §19.5.53 / §19.5.33）与 [MS-OE376] 4.6.87 tnLst 偏离说明，2026-12-16 r1363C 实拉；逐串命中 `<p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot">` / `<p:seq concurrent="1" nextAc="seek">` / `PowerPoint does not support more than one child element in the tnLst` / `PowerPoint does not allow these elements to be children of the tnLst` / `Parent Elements sld (§19.3.1.38); sldLayout (§19.3.1.39); sldMaster (§19.3.1.42)`；全库 `p:timing` 仅 2 处无关命中）

- **★`p:timing` 可挂三处**：幻灯片、版式、母版都能带时间线；版式/母版的动画会作为新建页的默认，逐页可覆盖。→ 判据：**“新加的页自动带上一堆动画”，去版式/母版找 timing**。
- **★根节点是固定写法**：`tnLst` 下只放一个 `p:par`，其中 `p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"`，再在 `childTnLst` 里放 `p:seq concurrent="1" nextAc="seek"`；动画效果节点都在这棵树下，不能平铺在 tnLst。→ 判据：**手写动画后 PowerPoint 报修复，先核对这段骨架**。
- **★PowerPoint 比 Schema 更严**：标准说 tnLst 子节点不限，PowerPoint 只支持一个；标准允许 anim/animClr/animEffect 等直接作 tnLst 子元素，PowerPoint 不允许（[MS-OE376] 明载偏离）。→ 判据：**“Schema 校验过了但 PowerPoint 打不开”，按 PowerPoint 的实现约束收窄**。
- **★行为节点必须带目标**：`p:animEffect` 等要嵌 `p:cBhvr` → `p:cTn`（id/dur）+ `p:tgtEl` → `p:spTgt spid="N"`；缺 tgtEl 的行为节点在深度 5 上不合规（[MS-OE376] 要求深度 5 的节点至少含一个带 tgtEl 的行为节点）。→ 判据：**“动画不作用于任何形状”，先查 spid 指对了没**。
- **提升层**：工具（timing 骨架与 tnLst 约束）/ 工作流（手写动画的合规路径）/ 可复用 Skill（打开即修复的判据）。触发词：p:timing、tnLst、cTn、tmRoot、seq、animEffect、tgtEl、spTgt。

## r1363C-3 · 动画与“构建表”是两套声明：bldLst 说怎么分步，行为节点说怎么动，靠 spid/grpId 关联（来源：Microsoft Learn《BuildList 类》《BuildParagraph 类》（引 ISO/IEC 29500-1 §19.5.14 / §19.5.16）与《Condition 类》（trigger delay/event），2026-12-16 r1363C 实拉；逐串命中 `<p:bldLst>` / `<p:bldP spid="3" grpId="0" build="p"/>` / `GroupIDs are unique for a given shape. They are not guaranteed to be unique IDs across all shapes on a slide` / `bldLvl ... only supported in paragraph type builds i.e the build attribute shall also be set to "byParagraph"` / `bldDgm`/`bldGraphic`/`bldOleChart`/`bldP` / `delay (Trigger Delay)` / `evt (Trigger Event)`；全库 `bldLst` 0 / `bldP` 0 / `grpId` 0）

- **★`p:bldLst` 只管“分几步”**：子元素 `bldP`（文本按段落）/`bldDgm`（SmartArt）/`bldGraphic`（图形组）/`bldOleChart`（嵌入图表）；对象能不能分步先看有没有对应 bld 条目。→ 判据：**“图表不能按类别逐个出现”，查 bldLst 里有没有 bldGraphic/bldOleChart**。
- **★`bldP` 的几个开关有前置条件**：`bldLvl`（按几级段落分步）只在 `build="byParagraph"` 下有效；`rev` 反向构建（最后一段先动，默认 false）；`advAuto` 到点自动推进。→ 判据：**“设了层级没反应”，先看 build 是不是 byParagraph**。
- **★`grpId` 只保证形状内唯一**：它把持久化的动画与构建信息绑在一起，但不同形状可以重号，所以不能拿 grpId 当全页唯一键；跨形状定位只能靠 spid。→ 判据：**“动画挂错形状”，查 spid 而不是 grpId**。
- **★时序靠 `p:cond` 的 delay/evt**：`stCondLst`/`endCondLst`/`nextCondLst`/`prevCondLst` 里放 `p:cond`，`delay` 是触发后的延迟，`evt` 是触发事件（点击/上一动画等）。→ 判据：**“点了才动 vs 自动动”，看 cond 落在哪个条件列表、evt 是什么**。
- **提升层**：工具（bldLst/bldP 与 cond）/ 工作流（分步动画的装配）/ 可复用 Skill（不生效的排查顺序：bld 条目 → build 类型 → spid/grpId → cond）。触发词：bldLst、bldP、bldGraphic、grpId、bldLvl、分步动画、cond delay。

## r1364C-1 · 图片是“两套坐标”：`spPr` 定外框、`srcRect` 定取原图哪一块，填充只能 stretch 或 tile 二选一（来源：Microsoft Learn《Picture 类》《BlipFill 类》《SourceRectangle 类》《Stretch 类》《Tile 类》（引 ISO/IEC 29500-1 §20.1.8.14 blipFill / §20.1.8.30 stretch / §20.1.10.40 ST_Percentage；srcRect 与 tile 类页未印独立小节号，按父元素与属性类型取证），2026-12-16 r1364C 实拉；逐串命中 `This picture can have non-visual properties, a picture fill as well as shape properties attached to it` / `This element specifies the portion of the blip used for the fill` / `A positive percentage specifies an inset, while a negative percentage specifies an outset` / `This element specifies that a BLIP should be stretched to fill the target rectangle. The other option is a tile` / `Parent Elements blipFill` / `flip (Tile Flipping)` / `sx (Horizontal Ratio)`；全库 `srcRect` 0 / `blipFill` 0 / `a:stretch` 0 / `a:tile` 0）

- **★`p:pic` 只有三段**：`p:nvPicPr`（身份）+ `p:blipFill`（取哪块图、怎么填）+ `p:spPr`（位置尺寸与边框）；改位置改尺寸动 `spPr`，改可见区域动 `blipFill`。
- **★裁剪就是 `a:srcRect` 的四个百分比**：`l`/`t`/`r`/`b` 按 `ST_Percentage` 相对包围盒各边算，**正值内缩、负值外扩**；父元素只有 `blipFill`。→ 判据：**图“边框没变但内容被切”，查 srcRect 而不是 spPr**。
- **★填充方式二选一**：`a:stretch`（内含 `a:fillRect`）把图拉伸填满目标矩形；`a:tile` 把图按瓦片矩形平铺，另带 `flip`/`sx`/`sy`/`tx`/`ty`/`algn`；两者同时写等于语义冲突。→ 判据：**“一张图重复铺满”是 tile 不是 bug**。
- **★变形不是裁剪问题**：图被拉扁/拉长，是“目标框比例”与“srcRect 裁后比例”不一致；先算裁后比例再定框，别靠反复拖。→ 判据：**改尺寸后又变形、改裁剪后比例才对，说明两套坐标要一起算**。
- **提升层**：工具（srcRect/stretch/tile 语义）/ 工作流（先裁后定框的装配顺序）/ 可复用 Skill（变形与切片归因）。触发词：blipFill、srcRect、裁剪、stretch、tile、图片变形。

## r1364C-2 · 图片字节在 media 部件里，XML 只存关系 id：换图/复用都改关系不改字节（来源：Microsoft Learn《Blip 类》（引 ISO/IEC 29500-1 §20.1.8.13）与 [MS-ODRAWXML] 2.3.2 useLocalDpi，2026-12-16 r1364C 实拉；逐串命中 `This element specifies the existence of an image (binary large image or picture) and contains a reference to the image data` / `embed (Embedded Picture Reference)` / `Specifies the identification information for an embedded picture. This attribute is used to specify an image that resides locally within the file` / `link (Linked Picture Reference)` / `cstate (Compression State)` / `a flag indicating that the local BLIP compression setting overrides the document default compression setting` / `{28A0092B-C50C-407e-A947-70E740481C1C}`；全库 `r:embed` 概念 0）

- **★`a:blip` 只是指针**：`r:embed` 指向文件内部的图片（`ST_RelationshipId`），`r:link` 指向文件外部的链接图；图片本体存放在 media 部件，XML 里没有像素。
- **★同 id 即同图（推论，需实机确认）**：多个 `p:pic` 引用同一 `r:embed` 就共用同一图片部件；只想换其中一处必须新建关系/新部件，直接替换部件会让引用它的所有页一起变。→ 判据：**改一张图后别的幻灯片也变了，查是不是共用 rId**。
- **★`cstate` 是压缩状态不是质量**：它只声明“按什么档压过”（`ST_BlipCompression`），改了它不会重压图片；真正决定清晰度的是 media 部件里的字节。
- **★2010 起有 `useLocalDpi` 覆盖**：它是 `blip` 的扩展子元素（URI `{28A0092B-C50C-407e-A947-70E740481C1C}`），表示“本地 BLIP 的压缩设置覆盖文档默认压缩设置”；同一份 PPT 里不同图可以有不同压缩口径。
- **提升层**：工具（r:embed/r:link/cstate/useLocalDpi）/ 工作流（批量换图的安全路径）/ 可复用 Skill（“换一处全变”排查）。触发词：r:embed、r:link、media 部件、cstate、useLocalDpi、换图牵连。

## r1364C-3 · 图片的“身份证”在 `cNvPr`：id 唯一、name 不唯一，超链接也挂在这里（来源：Microsoft Learn《NonVisualDrawingProperties 类》（引 ISO/IEC 29500-1 §20.1.2.2.28）与《Picture 类》示例，2026-12-16 r1364C 实拉；逐串命中 `non-visual canvas properties` / `additional information that does not affect the appearance of the picture` / `Application defined unique identifier` / `Name compatible with Object Model (non-unique)` / `hlinkClick (Click Hyperlink)` / `hlinkHover (Hyperlink for Hover)` / `<p:cNvPr id="4" name="lake.JPG" descr="Picture of a Lake" />` / `nvPicPr (§20.1.2.2.28)`；全库 `cNvPr` 仅泛称 0 命中）

- **★`cNvPr` 放“不改变外观”的信息**：`id` 是应用定义的唯一标识（同页形状靠它定位），`name` 只要求“对象模型兼容”、**明确非唯一**，`descr` 是替代文字。
- **★图片超链接不在 `spPr`**：`hlinkClick`（点击）与 `hlinkHover`（悬停）是 `cNvPr` 的子元素。→ 判据：**“图上的链接删不掉”，去 nvPicPr 里找，别在形状属性里翻**。
- **★它是五类非视觉属性的公共入口**：`nvPicPr`（图）/`nvSpPr`（形状）/`nvGrpSpPr`（组）/`nvGraphicFramePr`（图表表格）/`nvCxnSpPr`（连接符）都挂同一个 `cNvPr` 结构，所以“改名字/加链接/写替代文字”是同一套动作。
- **★可访问性有硬缺口**：`descr` 为空就是读屏无描述；示例里 `name="lake.JPG"` 只是文件名，不能替代 `descr`。→ 判据：**交付前扫一遍 `cNvPr` 缺 `descr` 的图片**。
- **提升层**：工具（cNvPr 三属性 + 超链接位置）/ 工作流（可访问性交付自检）/ 可复用 Skill（链接与命名排查）。触发词：cNvPr、nvPicPr、descr、替代文字、hlinkClick、图片超链接。

## r1365C-1 · `avLst` 是形状的“参数表”，不是计算结果；同一张表同时服务预设几何、自绘几何与文字变形（来源：Microsoft Learn《PresetGeometry 类》《AdjustValueList 类》（引 ISO/IEC 29500-1 §20.1.9.18 / §20.1.9.11 / §20.1.9.8 / §20.1.9.19 / §20.1.2.2.35），2026-12-16 r1365C 实拉；逐串命中 `no calculation takes place for an adjust value guide. Instead, this guide specifies a parameter value that is used for calculations within the shape guides` / `custGeom (§20.1.9.8); prstGeom (§20.1.9.18); prstTxWarp (§20.1.9.19)` / `The generating application should be able to render all preset geometries enumerated in the ST_ShapeType list` / `&lt;a:gd name="myGuide" fmla="val 2"/&gt;`；全库 `prstGeom` 0 / `avLst` 0）

- **★调整值是“喂进去的参数”，不参与解算**：原文写明 adjust value guide **不发生计算**，它只提供一个参数值，供形状内部 guides 的计算使用。→ 判据：**改了圆角/箭头比例没反应**，是形状公式没引用这个名字，不是数值被取整。
- **★`gd` 必须被名字引用才生效**：示例里 `a:gd name="myGuide" fmla="val 2"` 与路径中 `a:pt y="myGuide"` 配对，名字对不上就是死参数。
- **★同一张 `avLst` 有三个父元素**：`prstGeom`（预设）、`custGeom`（自绘）、`prstTxWarp`（文字沿路径变形）。→ 判据：**文字变形与圆角调整是同一套写法**，不用去另找“文字变形参数”；反之只改 `avLst` 而不改 `prst`/路径，形状不会换。
- **★预设与自绘是并列的两个槽位**：`spPr` 的子元素清单里 `prstGeom`（§20.1.9.18）与 `custGeom`（§20.1.9.8）并列，一个形状只该有一个几何来源；`prstGeom` 只声明“用哪个预设”，顶点由应用程序按 `ST_ShapeType` 渲染。
- **提升层**：工具（avLst/gd 语义与三类父元素）/ 工作流（改形状比例的正确改法）/ 可复用 Skill（“调整值无效”排查）。触发词：prstGeom、avLst、gd、fmla、prstTxWarp、形状比例。

## r1365C-2 · 三种自动缩放是三条不同策略，省略即“不自动”（来源：Microsoft Learn《BodyProperties 类》《NormalAutoFit 类》《ShapeAutoFit 类》《NoAutoFit 类》（引 ISO/IEC 29500-1 §21.1.2.1.1 / §21.1.2.1.2 / §21.1.2.1.3 / §21.1.2.1.4），2026-12-16 r1365C 实拉；逐串命中 `Auto-fitting is when text within a text box is scaled in order to remain inside the text box. If this element is omitted, then noAutofit or auto-fit off is implied` / `&lt;a:normAutofit fontScale="92.000%" lnSpcReduction="20.000%"/&gt;` / `a shape should be auto-fit to fully contain the text described within it` / `&lt;a:noAutofit/&gt;`；全库 `fontScale` 0 / `lnSpcReduction` 0 / `spAutoFit` 0 / `noAutofit` 0）

- **★三个子元素、三种策略，都挂在 `bodyPr` 下**：`normAutofit`＝**缩字 + 压行距，框不动**；`spAutoFit`＝**框随文字长大**；`noAutofit`＝**都不动，文字可溢出**。
- **★缩字幅度由两个属性给**：`fontScale`（示例 92.000%）与 `lnSpcReduction`（示例 20.000%），是“缩到多少”的落库值，不是让软件自己算的结果。
- **★三者省略等于关闭**：三页都写“若省略则 noAutofit 或 auto-fit off 隐含”，所以“什么都没写”的效果是**溢出**，不是“自动适配”。→ 判据：**文字越写越小**＝`normAutofit`；**框自己变大把版面挤乱**＝`spAutoFit`；**文字跑出框**＝`noAutofit` 或根本没写。
- **★固定版式模板应显式写 `noAutofit`**：靠“不写”得到的是不确定的默认，交付模板要写死。
- **提升层**：工具（三态语义与两个缩放属性）/ 工作流（模板固定版式）/ 可复用 Skill（“文字溢出/变小/框变”三向归因）。触发词：bodyPr、normAutofit、spAutoFit、noAutofit、fontScale、lnSpcReduction、文字溢出。

## r1365C-3 · 位置尺寸与翻转都在 `xfrm`，且形状/图表/表格的框架共用同一个元素（来源：Microsoft Learn《Transform2D 类》《ShapeProperties 类》《Shape 类》《TextBody 类》（引 ISO/IEC 29500-1 §20.1.7.6 / §20.1.7.3 / §20.1.7.4 / §20.1.2.2.18 / §20.1.2.2.35 / §20.1.2.2.33 / §19.3.1.51），2026-12-16 r1365C 实拉；逐串命中 `graphicFrame (§20.1.2.2.18); spPr (§21.2.2.197); spPr (§20.1.2.2.35)`（原文父元素清单） / `defines that the shape is flipped horizontally about the center of its bounding box` / `Shapes are the preferred mechanism for specifying text on a slide`；全库 `flipH` 0 / `graphicFrame` 0）

- **★`xfrm` 是“位置+尺寸+翻转”的唯一条目**：子元素 `off`（§20.1.7.4）与 `ext`（§20.1.7.3）定位定尺，属性 `flipH`/`flipV` 定翻转；三者同挂一处，改尺寸就是改 `ext`，不用碰填充与线。
- **★翻转绕包围盒中心**：原文明确“about the center of its bounding box”，所以翻转后位置不变、内容镜像；这与“绕左上角翻”是两种结果，判据：**翻转后形状整体跳位**＝按绕角理解了。
- **★图表/表格与普通形状共用 `xfrm`**：父元素清单里同时有 `graphicFrame`（§20.1.2.2.18）与 `spPr`（§20.1.2.2.35）。→ 判据：**图片/表格/形状一起跑偏**，查是不是改了同一层 `xfrm` 或父容器尺寸。
- **★`spPr` 只装视觉属性**：填充（`noFill`/`solidFill`/`gradFill`/`blipFill`/`pattFill`/`grpFill`）、`ln`、几何、效果与 `xfrm` 都在这里；文字在 `txBody`（`bodyPr`/`lstStyle`/`p`），原文注明“形状是幻灯片上放文字的首选机制”。→ 判据：**“改颜色把位置带歪了”**，多半是把 `xfrm` 与填充写进了不同容器或复制了整段 `spPr`。
- **提升层**：工具（xfrm 三件套 + 翻转中心）/ 工作流（图文同框交付）/ 可复用 Skill（位置漂移归因）。触发词：xfrm、off、ext、flipH、flipV、graphicFrame、spPr、形状位移。

## r1366C-1 · 页面尺寸只是“背景画布”，对象可以落在它外面（来源：Microsoft Learn《sldSz 元素》133,224B，2026-12-16 r1366C 实拉；逐串命中 `This element specifies the size of the presentation slide surface` / `Objects within a presentation slide can be specified outside these extents, but this is the size of background surface that is shown when the slide is presented or printed` / `cx="9144000" cy="6858000" type="screen4x3"`；全库 `sldSz` 0 / `9144000` 0）

- **★`sldSz` 定义的是“上台/打印时露出的那块背景”，不是内容的边界**：原文明确允许对象被指定在尺寸之外。→ 判据：**改页面尺寸（4:3↔16:9）不会把越界形状拉回来，也不会自动重排**，要动就得自己按新旧 `cx`/`cy` 比例缩放；改完只查“放映时是否被裁”是不够的。
- **尺寸以 `cx`/`cy` 为准**：示例 `9144000 × 6858000`（EMU，即 10 × 7.5 英寸）配 `type="screen4x3"`；`type` 是预设名，页面未说明它与 `cx`/`cy` 冲突时谁优先，**不据此推断**，写文件时以 `cx`/`cy` 对齐 `type` 即可。
- **提升层**：工具（画布 vs 对象边界）/ 工作流（尺寸迁移脚本先算比例再搬坐标）/ 可复用 Skill（“改版式后元素跑出画面”归因）。触发词：sldSz、cx、cy、screen4x3、宽屏、元素出界。

## r1366C-2 · `useBgFill` 不是“透明”，而是把正后方的背景“切一块”填进形状（来源：Microsoft Learn《sp 元素》141,982B，2026-12-16 r1366C 实拉；逐串命中 `useBgFill (Use Background Fill)` / `This attribute does not set the fill of the shape to be transparent but instead sets it to be filled with the portion of the slide background that is directly behind it` / `Shapes are the preferred mechanism for specifying text on a slide`；全库 `useBgFill` 0）

- **★它是“挖窗”效果，不是 `fill` 设透明**：形状填充取**该形状正后方那一片背景**。→ 判据：**想要“文字浮在背景上、不带色块”，别指望 `useBgFill` 变透明**（它会把背景纹理/渐变一起搬进来，形状挪位时内容跟着变）；要真透明就用 `noFill`。
- **判据**：同一形状在母版上做“镂空标题条”，`useBgFill` 合适；做“半透明蒙版”，必须用 `fill` 的透明度，不是这个属性。
- **提升层**：工具（`useBgFill` 的真实语义）/ 工作流（母版装饰条做法）/ 可复用 Skill（“设了背景填充还是不透”归因）。触发词：useBgFill、背景填充、镂空、形状透明。

## r1366C-3 · 组合形状靠“一个变换”管多个子形状，坐标分外层与子层两套（来源：Microsoft Learn《grpSp 元素》138,283B，2026-12-16 r1366C 实拉；逐串命中 `a single transform can apply to many shapes at the same time` / `should apply the transformation after the bounding box for the group shape has been calculated` / `a:off x="838200" y="990600"` / `a:chOff x="838200" y="990600"` / `a:chExt cx="2426208" cy="978408"`；全库 `grpSp` 0 / `chOff` 0 / `chExt` 0）

- **★组合的 `xfrm` 里有四个值**：`off`/`ext`（组合在页面上的位置与大小）与 `chOff`/`chExt`（子形状坐标系的起点与范围）。页面示例四者取同值，等于“子层坐标 = 页面坐标”。
- **★要整体缩放，改组合的 `ext`，子形状的 `off`/`ext` 不用逐个动**：原文写明单个变换作用多个形状，且“在算出组合包围盒之后再施加变换”。→ 判据：**逐个改子形状 = 白干且易错位**；改 `chExt` 会改子层坐标系，缩放效果与只改 `ext` 不同，慎用。
- **提升层**：工具（组合双坐标）/ 工作流（批量缩放/移动一组元素）/ 可复用 Skill（“组合内元素对不齐、缩放后错位”归因）。触发词：grpSp、chOff、chExt、组合缩放、组合对齐。

## r1367C-1 · 嵌入字体只存“生成端挑的那部分字符”，四个字重各一条关系（来源：Microsoft Learn《embeddedFont 元素》，2026-12-16 r1367C 实拉；逐串命中 `Within a font specification there can be regular, bold, italic and boldItalic versions of the font specified` / `The actual font data for each of these is referenced using a relationships file that contains links to all available fonts` / `Not all characters for a typeface must be stored. It is up to the generating application to determine which characters are to be stored in the corresponding font data files` / `p:font typeface="MyFont" pitchFamily="34" charset="0"`；全库 `embeddedFont` 0）

- **★四个字重槽，缺哪条就没有哪条**：`regular`/`bold`/`italic`/`boldItalic` 各自一条关系指向字体数据；只嵌 regular 时，加粗文字换机器仍会回落到替代字体。
- **★嵌入的是“子集”，不等于全字符集**：原文 “Not all characters for a typeface must be stored”，存哪些字符由生成端决定 → 换机后**恰好缺的字变方块**，不是字体没嵌，而是那些字形没被收进子集。
- **★字体名在 `p:font/@typeface` 上，且要与正文用的字体名一致**：示例里 typeface=`MyFont` 才让这份嵌入数据对应到该字体；只挂关系不写对 typeface，字体仍不生效。
- **提升层**：工具（embeddedFontLst 结构与子集语义）/ 工作流（跨机放映/交付前的字体携带检查）/ 可复用 Skill（“换机字体变了/个别字变方块”归因）。触发词：embeddedFont、嵌入字体、字体子集、typeface、换机字体丢失。

## r1367C-2 · 批注作者是“一条作者记录 + 一个 lastIdx 游标”，删批注不回收序号（来源：Microsoft Learn《cmAuthor 元素》，2026-12-16 r1367C 实拉；逐串命中 `It contains a unique author ID, the author's name and initials, the index of the author's last comment, and the index of a color associated with the author` / `zero-based identifier that refers to a single comment author` / `need not be sequential, provided each id is unique` / `New comments by this author are counted starting with the value one greater than this index` / `The index of a deleted comment is not reused; therefore, this value is not an accurate count of the total number of comments by the author` / `If more authors exist than there are entries in the color table, the color index wraps around to the beginning of the table`；全库 `cmAuthor` 0 / `lastIdx` 0 / `clrIdx` 0）

- **★`lastIdx` 是“最后一条批注的序号”，不是“批注条数”**：新批注从它 +1 起编号；删掉的序号**不回收**，所以它永远大于等于该作者实际剩余批注数 → 用它统计条数必错。
- **★`id` 0 起且只要求文档内唯一，不要求连续**：删作者后留下的空号是合法的，生成端不必重排。
- **★批注颜色不是作者自己设的，是 `clrIdx` 在应用颜色表里的下标**：作者数超过颜色表长度就**从头回绕**，于是两个作者撞色 —— 撞色不是数据坏了。
- **★`name` 与 `initials` 都不保证唯一**：同名的两个“张三”靠 `id` 区分，不能用姓名当主键。
- **提升层**：工具（cmAuthor 五属性语义）/ 工作流（批注统计、多人协作批注归并）/ 可复用 Skill（“批注条数统计不对 / 两人颜色一样”归因）。触发词：cmAuthor、lastIdx、clrIdx、批注作者、批注撞色。

## r1367C-3 · 从别处复制来的幻灯片带“同步数据”，会按原稿时间被判定要不要覆盖（来源：Microsoft Learn《sldSyncPr 元素》，2026-12-16 r1367C 实拉；逐串命中 `This element specifies the information needed to associate the original slide with all copied instances of it` / `A string that, when paired with the target of the Slide Synchronization Data part's external relationship, uniquely identifies the original slide` / `The date and time that the original slide was last modified in its location as defined by the target of the ... external relationship` / `This value can be used to inform the user of when the last synchronization was, as well as to determine when to next check for an updated version`；全库 `sldSyncPr` 0）

- **★复制来的幻灯片不是“一张干净页”**：它带 `sldSyncPr`（在独立的 Slide Synchronization Data part），把副本和**原稿**（外部关系指向的位置）绑在一起；`serverSldId` + 外部关系目标两者合起来才唯一确定原稿。
- **★两个时间是两个坐标**：`clientInsertedTime` 是原稿在本演示文稿里**上次更新**的时间，`serverSldModifiedTime` 是原稿在**源位置**上次修改的时间；应用据这两个值判断“要不要再拉一次新版”。
- **★判据**：复用别人的幻灯片后，**某天打开发现内容自己变了/被提示更新**，就是这套同步元数据在起作用；要彻底断开，应清掉同步数据部件与相应关系，而不是只改版式。
- **提升层**：工具（sldSyncPr 三属性与外部关系配对）/ 工作流（跨文档复用页面的“断链”流程）/ 可复用 Skill（“页面内容自己变/被提示同步”归因）。触发词：sldSyncPr、幻灯片同步、serverSldId、复用页面被覆盖。

## r1368C-1 · 隐藏幻灯片是页级 `@show="0"`（省略即显示），母版形状可用本页 `@showMasterSp` 单独掐掉（来源：Microsoft Learn《sld 元素》，2026-12-16 r1368C 实拉；逐串命中 `Specifies that the current slide should be shown in slide show` / `If this attribute is omitted then a value of true is assumed` / `Specifies if shapes on the master slide should be shown on slides or not`；全库 `slideLayout` 0，`showMasterSp` 本批首用，`showMasterPhAnim` 已被 r1366C 占用且分工不同）

- **★“隐藏页”不是删页**：`p:sld/@show="0"` 只让放映跳过，幻灯片仍在 `sldIdLst` 与 rels 里 —— 页码顺序、超链接目标、母版继承全不变；备份页/内部附录页用它，别真删。
- **★省略＝显示**：原文 “If this attribute is omitted then a value of true is assumed”，所以“看不见”只能是显式写了 `0`，不会是缺省。
- **★母版形状可按页掐掉**：`@showMasterSp` 原文 “Specifies if shapes on the master slide should be shown on slides or not” —— 某页不想出现母版 logo/装饰条，就在这一页写 `0`，改母版会连带全篇，改单页才对。
- **与 r1366C 分工**：那节的 `showMasterPhAnim` 管**母版占位符动画**是否播放，本节 `showMasterSp` 管**母版形状**是否显示，两个开关别混。
- **不推断**：导出 PDF/打印是否包含隐藏页，MS 页未写，按“以导出工具实测为准”，不当结论用。
- **提升层**：工具（页级显示开关而非删页）/ 工作流（附录、备份、内部页的处理方式）/ 可复用 Skill（“某页放映时消失/母版图标去不掉”归因）。触发词：sld show、隐藏幻灯片、showMasterSp、hide slide。

## r1368C-2 · 放映行为住在 `presentationPr/showPr`：四个开关（循环/动画/旁白/计时）＋ 放映模式与范围各选其一（来源：Microsoft Learn《showPr 元素》，2026-12-16 r1368C 实拉；逐串命中 `Specifies whether the slide show should be set to loop at the end` / `Specifies whether slide show animation should be shown when presenting` / `Specifies whether slide show narration should be played when presenting` / `Specifies whether slide transition timings should be used to advance slides when presenting` / 子元素 `browse` / `kiosk` / `present` / `sldAll` / `sldRg` / `custShow`；全库 `showPr` 0）

- **★四个开关一句话定位**：`loop`（放映末尾循环）、`showAnimation`（放映时是否播动画）、`showNarration`（是否放旁白）、`useTimings`（是否按切换计时自动翻页）。**“设了计时但不自动走”＝`useTimings` 没开**，不是计时写错。
- **★放映模式三选一**：`browse`（浏览/窗口式）/ `kiosk`（展台，无观众操作）/ `present`（演讲者）—— 都是 `showPr` 的子元素。
- **★放映范围三选一**：`sldAll`（全部）/ `sldRg`（区间）/ `custShow`（自定义放映，引用 `custShowLst` 里的条目）。
- **★“展台自动循环播放”的组合**：`kiosk` + `loop="1"` + `useTimings="1"`，三样缺一就变成手动翻页或只放一遍；旁白要不要放由 `showNarration` 定。
- **留证不推断**：MS 页只给各属性的单句定义与子元素名，**未写“多个模式/范围同时出现时的优先级”**，故不写“后者覆盖前者”这类结论。
- **提升层**：工具（放映属性的四个布尔 + 两组单选）/ 工作流（展厅/汇报两种放映配置一次写对）/ 可复用 Skill（“动画没了/旁白不响/不自动翻页”归因）。触发词：showPr、useTimings、kiosk、loop、custShow、放映设置。

## r1368C-3 · 背景是 `p:bg`：`bgPr` 直接给填充、`bgRef` 按 `@idx` 三分区引用主题填充样式（来源：Microsoft Learn《bg 元素》《bgRef 元素》，2026-12-16 r1368C 实拉；逐串命中 `The slide background covers the entire slide and is visible where no objects exist and as the background for transparent objects` / `This element specifies the slide background is to use a fill style defined in the style matrix` / `A value of 0 or 1000 indicates no background, values 1-999 refer to the index of a fill style within the fillStyleLst element, and values 1001 and above refer to the index of a background fill style within the bgFillStyleLst element` / `The value 1001 corresponds to the first background fill style, 1002 to the second` / `p:bgRef idx="2"` / `p:bgRef idx="1001"`；全库 `bgRef` 0、`bgPr` 0）

- **★`bgRef/@idx` 三段区间，各有含义**：`0` 或 `1000`＝无背景；`1–999`＝`fillStyleLst` 里的第几号填充；`1001` 起＝`bgFillStyleLst` 里的背景填充，**1001 就是第一个**。
- **★两种给法分工**：`bgPr` 是把填充直接写死（色/渐变/图），`bgRef` 是引用主题样式矩阵 + 一个 `schemeClr`（示例 `idx="2"` + `val="bg2"`）。→ 想换主题还跟着变就用 `bgRef`，想锁死就写 `bgPr`。
- **★背景只在“没有对象的地方”和“透明对象身后”看得到**：原文 “visible where no objects exist and as the background for transparent objects” —— 满版白底图挡住背景、或“背景被盖住”，先看是不是铺了不透明大色块。
- **★`bwMode` 是黑白渲染档**：原文说明只用纯黑纯白、**不许用灰**，做黑白打印版时可显式指定。
- **留证不推断**：`bg` 下 `bgPr` 与 `bgRef` 并列，但 MS 页**未写同时出现时的优先级**，故不写“后者覆盖前者”。
- **提升层**：工具（bgRef idx 三区间的取值表）/ 工作流（主题联动背景 vs 固定背景的选法）/ 可复用 Skill（“背景改了看不到/换主题背景跑了”归因）。触发词：bg、bgRef、bgPr、idx 1001、bwMode、幻灯片背景。

## r1369C-1 · 一套幻灯片可以有多种播法：`custShow` 是独立的“放映顺序表”，不动 `sldIdLst`（来源：Microsoft Learn《custShow 元素》，2026-12-16 r1369C 实拉；逐串命中 `This element specifies a custom show that defines a specific slide sequence that the slides are displayed in` / `This allows for many variants of the same set of slides to be presented` / `This should be unique among all the custom shows within the corresponding presentation` / `slide 5 is shown first, then slide 2 and finally slide 4` / `Parent Elements custShowLst (§19.2.1.7)`；全库 `custShow` 3 处均为 r1368C-2 的 `showPr` 范围三选一，无结构级描述）

- **★顺序就是 `sldLst` 里 `r:id` 的排列**：原文示例 `rId5 → rId2 → rId4` 即“第 5 页先放、再第 2 页、最后第 4 页”；顺序由这张表决定，不由幻灯片本身的先后决定。
- **★它是一条“旁路”，不动原顺序**：条目挂在 `presentation/custShowLst` 下，各自带 `id`+`name`+`sldLst`；原 `sldIdLst`（本批 r1368C-1 用来数页码的那份）完全不变 —— 所以“同一份 deck 出 10 分钟版 / 3 分钟版”不必复制文件。
- **★`id` 只需在自定义放映之间唯一**：原文 `should be unique among all the custom shows within the corresponding presentation`，与 `sldId` 的 256 起编号是两套独立编号。
- **★放映时怎么用**：`showPr` 里把范围选成 `custShow` 指向它（见 r1368C-2），否则写了也没人用。
- **提升层**：工具（自定义放映三段结构）/ 工作流（一份稿多时长版本）/ 可复用 Skill（“多版本 deck 靠复制”改为靠 custShow）。触发词：custShow、custShowLst、自定义放映、放映顺序。

## r1369C-2 · 两个尺寸各管各的：`sldSz` 是放映画布，`notesSz` 是备注页，方向默认相反（来源：Microsoft Learn《sldSz 元素》《presentation 元素》，2026-12-16 r1369C 实拉；逐串命中 `This element specifies the size of the presentation slide surface` / `Objects within a presentation slide can be specified outside these extents, but this is the size of background surface that is shown when the slide is presented or printed` / `p:sldSz cx="9144000" cy="6858000" type="screen4x3"` / `p:notesSz cx="6858000" cy="9144000"`；全库 `sldSz` 3 处仅留痕、`notesSz` 0、`slideSize` 0）

- **★`sldSz` 是“背景画布”不是“内容边界”**：原文明确对象可以落在 `cx`/`cy` 之外，只是放映/打印只显示这块底色 —— 元素溢出画布不是文件坏，是版式没归位。
- **★单位是 EMU，示例给了可复算值**：`9144000 × 6858000` 即 10″ × 7.5″（4:3，914400 EMU/英寸）；16:9 的具体数值这份规范页**没给**，不据常识补。
- **★`notesSz` 与 `sldSz` 是并列两套**：示例里备注页是 `6858000 × 9144000`（纵向，正好与 4:3 幻灯片的横纵对调），改幻灯片尺寸不会自动改备注页尺寸。
- **★`type` 是枚举提示**：示例 `type="screen4x3"`；改了 `cx`/`cy` 却留旧 `type` 会自相矛盾，两处要一起改。
- **提升层**：工具（两尺寸 + EMU 换算）/ 工作流（16:9 与 4:3 模板互转）/ 可复用 Skill（“元素跑到页面外”“备注页比例怪”归因）。触发词：sldSz、notesSz、slideSize、EMU、9144000、6858000。

## r1369C-3 · `presentation` 的子元素是**有序**序列，四张 IdLst 各指一种母版部件；讲义长什么样在 handoutMaster 里（来源：Microsoft Learn《presentation 元素》《handoutMaster 元素》，2026-12-16 r1369C 实拉；逐串命中 `This element specifies within it fundamental presentation-wide properties` / `sldMasterIdLst`…`sldIdLst`…`sldSz`…`notesSz`…`defaultTextStyle`（示例中的实际出现次序）/ `Within a handout master slide are contained all elements that describe the objects and their corresponding formatting for within a handout slide` / `hf (Header/Footer information for a slide master)`；全库 `sldMasterIdLst` 0、`handoutMasterIdLst` 0、`notesMasterIdLst` 0、`handoutMaster` 1）

- **★`presentation.xml` 的子元素按 schema 顺序排**：示例依次是 `sldMasterIdLst` → `sldIdLst` → `sldSz` → `notesSz` → `defaultTextStyle`；新插元素插到末尾（如 `custShowLst`）会破坏顺序，PowerPoint 可能直接报“需要修复”。
- **★四张 IdLst 各自指向一种母版部件**：`sldMasterIdLst`（幻灯片母版）、`sldIdLst`（幻灯片）、`notesMasterIdLst`（备注母版）、`handoutMasterIdLst`（讲义母版）—— 四者是并列关系，不是从属关系；“改母版没生效”先确认改的是哪一张。
- **★讲义母版只有三块**：`cSld`（形状与文本框）、`clrMap`（配色映射）、`hf`（页眉页脚信息），没有逐页排布；“讲义每页放几张幻灯片”不在这份部件里。
- **★`clrMap` 的映射语义不重复**：颜色映射规则见 r1361C 的母版节，本节只记“讲义母版也带一份自己的 `clrMap`”。
- **提升层**：工具（有序子元素 + 四 IdLst 并列）/ 工作流（生成 presentation.xml 的插入位置）/ 可复用 Skill（“打开要修复”“改母版没生效”归因）。触发词：sldMasterIdLst、sldIdLst、notesMasterIdLst、handoutMasterIdLst、handoutMaster、presentation.xml 顺序。

## r1370C-1 · 幻灯片文字的默认格式在母版的 `txStyles` 里，三段各管一类（来源：Microsoft Learn《TextStyles 类（txStyles）》，2026-12-16 r1370C 实拉；逐串命中 `This element specifies the text styles within a slide master` / `Within this element is the styling information for title text, the body text and other slide text as well` / `This element is only for use within the Slide Master and thus sets the text styles for the corresponding presentation slides` / `<a:latin typeface="+mj-lt"/>` / `Parent Elements sldMaster (§19.3.1.42)`；全库 `txStyles` 0、`titleStyle` 0、`bodyStyle` 0、`otherStyle` 0）

- **★三段分工**：`titleStyle`（标题）、`bodyStyle`（正文/内容占位符）、`otherStyle`（其余文本），三块都在 `txStyles` 下，父元素是 `sldMaster`。改“演示文稿默认字号/字体”改这里，不是逐页改。
- **★只属于母版**：原文 `only for use within the Slide Master` —— 版式和幻灯片都不该带 `txStyles`；写在别处不生效，也不该指望它“全局生效”。
- **★默认格式会被逐页显式格式盖掉**：`txStyles` 给的是继承起点（示例里是 `defRPr` 级别的默认），幻灯片占位符自己带了 `sz`/`b` 就赢。判据：**“母版字号改了，某几页没变”＝那几页占位符有显式字号**，去页面清，不是母版没保存。
- **★字体走主题引用而不是写死字体名**：示例用 `typeface="+mj-lt"`（主题主字体·拉丁）/`+mj-ea`（东亚）/`+mj-cs`（复杂文种）三路。中文标题要跟主题走就写 `+mj-ea`，写死“微软雅黑”就与主题切换脱钩。
- **提升层**：工具（母版文本样式位置与三段分工）/ 工作流（统一改字号/字体的正确入口）/ 可复用 Skill（“母版改了页面没变”归因）。触发词：txStyles、titleStyle、bodyStyle、otherStyle、母版字号、+mj-ea。

## r1370C-2 · 纠正：`sldLayoutIdLst` 不在 `presentation` 里，而在 `sldMaster` 里 —— IdLst 是两层结构不是并列四张（来源：Microsoft Learn《SlideLayoutIdList 类（sldLayoutIdLst）》《SlideMasterIdList 类（sldMasterIdLst）》《NotesMasterIdList 类（notesMasterIdLst）》，2026-12-16 r1370C 实拉；逐串命中 `This list is contained within the slide master and is used to determine which layouts are being used within the slide master file` / `Each layout within the list of slide layouts has its own identification number and relationship identifier` / `Parent Elements sldMaster (§19.3.1.42)` / `Parent Elements presentation (§19.2.1.26)`（后两条分属 sldMasterIdLst 与 notesMasterIdLst）；全库 `sldLayoutIdLst` 0，r1369C-3 的“四张 IdLst 并列”表述为并列表，本轮据原文改正）

- **★层级是三层，不是并列**：`presentation` 直接带 `sldMasterIdLst`（母版清单）/`notesMasterIdLst`（备注母版清单）/`handoutMasterIdLst`（讲义母版清单）/`sldIdLst`（幻灯片清单）；而 **`sldLayoutIdLst` 的父元素是 `sldMaster`** —— 版式清单挂在母版部件内部，一个母版一套版式。
- **★这解释了“一个 pptx 为什么能有多套版式体系”**：多个母版各带自己的 `sldLayoutIdLst`，版式 id 只在“该母版内 + 整份文档内”唯一（原文 `uniquely identifies it within both the presentation document and the particular master slide within which it is used`），所以新增母版时不能沿用别的母版的版式 id。
- **★改母版结构时要动两处**：加一个版式 → 版式部件自身 + 所属 `sldMaster/sldLayoutIdLst` 加一条（含 `r:id`）；只在母版里加而关系没建，PowerPoint 会报“需要修复”。
- **★`notesMasterIdLst` 与 `sldMasterIdLst` 才是真并列**：两者都是 `presentation` 的直接子元素、各指一种母版部件；讲义母版清单同理。并列表述只对这四张成立，`sldLayoutIdLst` 不在其中。
- **提升层**：工具（三层 IdLst 归属与 id 唯一域）/ 工作流（多母版模板的结构编辑）/ 可复用 Skill（“加了版式打不开/修复”归因）。触发词：sldLayoutIdLst、sldMasterIdLst、notesMasterIdLst、版式清单、母版。

## r1370C-3 · `presentationPr` 是放映之外的“属性中枢”：`showPr`、`prnPr`、`clrMru` 三个同级子在同一个独立部件里（来源：Microsoft Learn《PresentationProperties 类（presentationPr）》，2026-12-16 r1370C 实拉；逐串命中 `This element functions as a parent element within which additional presentation-wide document properties are contained` / `Root element of PresentationML Presentation Properties part` / 子元素 `clrMru (Color MRU)` / `prnPr (Printing Properties)` / `showPr (Presentation-wide Show Properties)`；全库 `presentationPr` 3（r1368C-2 只讲 showPr 的四个开关与模式，未讲部件位置与同级子元素）、`clrMru` 1、`prnPr` 1）

- **★增量：`showPr` 不是 `presentation.xml` 的子元素**，它和 `prnPr`（打印属性）、`clrMru`（最近使用颜色）、`extLst` 一起住在**独立部件**（Presentation Properties part）里。想改放映设置却去编辑 `ppt/presentation.xml`，改不到就是这个原因。
- **★打印设置和放映设置同部件但互不影响**：`prnPr` 管打印（与 r1369B 的 `printOptions` 是两个 Excel/PPT 体系，别混），`showPr` 管放映；删 `showPr` 不丢打印配置。
- **★`clrMru` 是“最近用过的颜色”**：改完主题后某些形状仍保留旧色，除了硬编码，还有这条 MRU 会把最近用色调回面板；交付前清色板要连它一起清。
- **提升层**：工具（属性中枢部件的位置与四个同级子元素）/ 工作流（放映/打印/配色分部件改）/ 可复用 Skill（“改放映设置没生效”先找部件）。触发词：presentationPr、showPr、prnPr、clrMru、Presentation Properties part。

## r1370C-4 · 还有第二个属性中枢 `viewPr`：七个视图偏好 + 网格间距 + “上次用哪个视图开”（来源：Microsoft Learn《ViewProperties 类（viewPr）》《GridSpacing 类（gridSpacing）》，2026-12-16 r1370C 实拉；逐串命中 `This element functions as a parent element within which all presentation-wide view properties are contained` / `Root element of PresentationML View Properties part` / 子元素 `gridSpacing (Grid Spacing)`/`normalViewPr`/`notesTextViewPr`/`notesViewPr`/`outlineViewPr`/`slideViewPr`/`sorterViewPr` / `This element specifies the grid spacing that should be used for the grid underlying the presentation document` / `The grid can be used to align objects on the slide and to display visual positioning cues`；全库 `viewPr` 命中均为无关英文词、`gridSpacing` 0）

- **★第二个独立部件**：`viewPr` 是 **View Properties part 的根元素**，与 `presentationPr` 并列 —— 一份 pptx 的属性被拆进两个部件：一个管“放映/打印/用色”，一个管“编辑界面怎么显示”。
- **★七个视图各有一份子元素**：`normalViewPr`（普通视图）/`slideViewPr`/`outlineViewPr`/`notesViewPr`/`notesTextViewPr`/`sorterViewPr` + `gridSpacing`；另有 `lastView` 属性记“上次用哪个视图打开”。所以“别人打开我这份 ppt 停在不同视图”是这份部件里的记录，不是文件损坏。
- **★`gridSpacing` 是画布网格的间距（cx/cy 两个 EMU 长度）**，原文用途是 `align objects on the slide and to display visual positioning cues` —— 只影响编辑期对齐辅助，不进入放映与打印输出；排版“对齐全靠网格”的稿子，把网格关掉不会改变成品外观。
- **★删除安全性判据**：`viewPr` 整块只承载编辑器偏好，删掉不丢内容（PowerPoint 会重建默认）；反过来，想清掉“别人的奇怪视图设置”，删这个部件比逐项改更干净。`presentationPr` 里则含放映与打印的实质配置，不能整体删。
- **提升层**：工具（两个属性中枢部件的分工）/ 工作流（交付前清理“别人的编辑痕迹”）/ 可复用 Skill（“打开就是大纲视图/网格错位”归因）。触发词：viewPr、gridSpacing、lastView、视图属性、对齐网格。
## r1371C-1 · 页码/页脚/日期/页眉的开关在母版与版式上，页上留下的是占位符（来源：Microsoft Learn《HeaderFooter 类（p:hf）》presentation.headerfooter 139,869B，2026-12-16 r1371C 实拉；逐串命中 `dt (Date and Time)` / `ftr (Footer)` / `hdr (Header)` / `sldNum (Slide Number)` / `If this attribute is not specified, a value of true should be assumed by the generating application` / `Parent Elements handoutMaster; notesMaster; sldLayout; sldMaster`；全库 `p:hf` 0、`sldNum` 0）

- **★`p:hf` 不在 `p:slide` 上**：父元素只有 handoutMaster / notesMaster / sldLayout / sldMaster 四个；所以“这一页不要页码”没有页级开关，只能改该页所用**版式**的 hf，或删掉版式里的页码占位符。
- **★四个布尔省略即 true**：`dt`（日期时间）/`ftr`（页脚）/`hdr`（页眉）/`sldNum`（页码）各自“未写时由生成应用按 true 假定” → 不写＝开；要关必须显式给假值，“没写这个属性所以没显示”是误判。
- **★它管占位符，不管排版**：原文把这类内容定义为跨所有幻灯片与版式一致的文本占位符（日期时间、页码、自定义页眉页脚）；真正落点由版式里对应类型占位符的框决定 → “页码跑到标题旁/挤角落”调版式占位符位置，不调页。
- **★hf 与 showPr 分两层**：编辑视图与打印看 hf，放映时的页眉页脚看 `p:showPr`（见 r1368C-2）；“放映有页码、打印没有”是调错了层。
- **提升层**：工具（hf 四布尔与缺省极性）/ 工作流（模板页码体系：母版定开关、版式定位置）/ 可复用 Skill（“页码不显示/某页多出页码”归因）。触发词：p:hf、sldNum、页码、页脚、日期时间、页眉。

## r1371C-2 · 表格/图表/OLE 在幻灯片上是同一个壳：`p:graphicFrame` + `a:graphicData/@uri` 分派（来源：Microsoft Learn《GraphicFrame 类》drawing.graphicframe 139,792B 与《GraphicData 类》drawing.graphicdata 350,120B，2026-12-16 r1371C 实拉；逐串命中 `a graphic that was generated by an external source and needs a container in which to be displayed on the slide surface` / `uri (Uniform Resource Identifier)` / `Any element in any namespace` / `not every generating application that supports the OOXML framework has the ability to render the graphical object`；全库 `graphicData` 0、`oleObj` 0，`graphicFrame` 3 均为 r1365C 的 `xfrm` 语境）

- **★对象容器只有三种**：`p:sp`（形状/文本框）、`p:pic`（图片）、`p:graphicFrame`（外部来源生成的图形，需要一个容器才能显示在幻灯片上）；graphicFrame 子元素固定四件 `nvGraphicFramePr`/`xfrm`/`graphic`/`extLst`，父元素只有 `grpSp` 与 `lockedCanvas`。
- **★类型判定只看 uri**：`a:graphic` 下唯一子元素是 `a:graphicData`，其 `@uri` 是“哪一方能处理这段数据”的标识，子元素允许任意命名空间的任意元素 → “这个框是表格还是图表”拆 xml 看 uri，不看外观。
- **★渲染器不支持就不画，是规范允许的**：原文注“不是每个支持 OOXML 的应用都能渲染该图形对象” → 图表/OLE 换到别的软件（WPS/Keynote/网页预览）变空白不是文件坏了；对外交付把关键图表再存一份图片兜底。
- **提升层**：工具（容器三层辨识）/ 工作流（跨软件交付兜底）/ 可复用 Skill（“图表变空白框”“这个框不能编辑”归因）。触发词：graphicFrame、graphicData、uri、图表空白、OLE。

## r1372C-1 · 表格外观 = `tableStyleId` 定样式 + `tblPr` 上的布尔开关决定哪些格式生效（来源：Microsoft Learn《TableProperties 类（a:tblPr）》drawing.tableproperties 144,935B，2026-12-16 r1372C 实拉；逐串命中 `<a:tblPr firstRow="1" bandRow="1">` / `<a:tableStyleId>{5940675A-B579-460E-94D1-54222C63F5DA}</a:tableStyleId>` / `the first column formatting and banded row formatting has been enabled` / `The table style defines the formatting applied with the two formatting options enabled`；全库 `tableStyleId` 0、`bandRow` 0、`firstRow` 3 均 Word/Excel 语境）

- **★两者是“定义”与“启用”的关系**：`tableStyleId`（GUID 形如 `{5940675A-…}`）指向样式定义，`firstRow`/`bandRow` 等布尔只是“把样式里的哪些条件格式打开” → 只换 id 不改开关，斑马纹不会出现；只改开关不换 id，斑马纹用的是默认样式配色。
- **★规范页自己写错一处**：示例代码是 `firstRow="1"`，紧接的说明却写成 `the first column formatting`（首列 ≠ 首行）；照说明去做会把“表头行加粗”写成“首列加粗”。以属性名与实际渲染为准，页面叙述不可照抄。
- **★表格外观只分两层**：单元格级（`tcPr` 的填充/边框，见 §r1372C-2）与表级开关；没有“行级样式”这层 → “只让第二行变色”要直接改该行单元格的填充，不是加开关。
- **提升层**：工具（id 与开关的配对关系）/ 工作流（模板表格换肤：换 id 保留开关）/ 可复用 Skill（“斑马纹没出来”归因）。触发词：tblPr、tableStyleId、firstRow、bandRow、斑马纹、表头行。

## r1372C-2 · 表格文字贴边不是文本框内边距：`tcPr` 四个 `mar*` 是单元格自己的 EMU 边距（来源：Microsoft Learn《TableCellProperties 类（a:tcPr）》drawing.tablecellproperties 152,126B，2026-12-16 r1372C 实拉；逐串命中 `<a:tcPr marL="45720" marR="45720">` / `left and right margin adjustments being made from the default margins` / `the formatting options which are available to be adjusted range from the line types used for the borders to the cell fill to the margins associated with the layout of the text in the cell` / `Parent Elements tc`；全库 `marL` 0、`tcPr` 2 仅 r1365C 的 xfrm 语境）

- **★量纲是 EMU**：示例 `45720` ＝ 0.05″（45720/914400）；`marL`/`marR`/`marT`/`marB` 四个方向各自独立，改哪边写哪边，不写就走默认边距。
- **★`tcPr` 只管这一格**：父元素只有 `tc`（单格），与 `tblPr`（整表开关）不同层；"只有某几格文字挤"改这几格的 `tcPr`，全表统一才考虑重设列宽。
- **★调错层最常见的两个替身**：`bodyPr` 的 `lIns/tIns/rIns/bIns` 是**文本框**内边距（`txBody` 那层），`tcPr` 的 `mar*` 是**表格单元格**边距；表格里改 `bodyPr` 不生效或只影响个别形状。
- **★`anchor` 也在 `tcPr` 上**：单元格垂直对齐由 `tcPr/@anchor` 承载；取值表本页未给（未核实），不要凭名字断言 `ctr`/`b` 的具体拼法。
- **提升层**：工具（边距归属与量纲）/ 工作流（表格密度版式统一/逐格微调）/ 可复用 Skill（“表格文字贴边”归因）。触发词：tcPr、marL、marR、单元格边距、bodyPr、lIns、anchor。

## r1372C-3 · 表格几何是“列宽逐列 + 行高逐行”：`gridCol/@w` 与 `tr/@h` 都按 EMU 记，每行格数必须等于列数（来源：Microsoft Learn《GridColumn 类》《TableRow 类（a:tr）》drawing.gridcolumn 137,159B 与 drawing.tablerow 137,596B，2026-12-16 r1372C 实拉；逐串命中 `there is an associated table grid column defining the width of the column` / `<a:gridCol w="1117600"/>` / `<a:tr h="774700">` / `there is a table cell defined in this row for each grid column`；全库 `gridCol` 2 仅为 Word `w:tblGrid` 语境）

- **★列宽逐列声明，没有“百分比列”**：`a:tblGrid` 下每个 `a:gridCol` 一个 `@w`（EMU，示例 1117600≈1.22″）；表格总宽＝各 `gridCol` 之和，缩放整表要按比例改每列，不能只改外层框。
- **★行高逐行声明**：`a:tr @h`（示例 774700≈0.85″），行高写死后内容超长会溢出/撑破版式；要让内容决定高度就得逐行估算字数再给 h。
- **★每行格数必须等于列数**：原文 `there is a table cell defined in this row for each grid column` —— 少写一格会让后续单元格左移，错位不是渲染 bug。
- **★与位置尺寸分层**：`gridCol`/`tr@h` 定“表内部几何”，表格在页面上的位置与整体缩放仍在外层 `graphicFrame` 的 `xfrm`（见 r1365C-3）→ "整表跑位"查 xfrm，"列宽不对"查 gridCol。
- **提升层**：工具（结构三件与量纲）/ 工作流（按字数生成行高的表格排版）/ 可复用 Skill（“表格错位/列宽改不动”归因）。触发词：tblGrid、gridCol、tr h、列宽、行高、错位。

## r1373A-1 · 表格样式的“十四条 + 基准”：`wholeTbl` 是全关态，开关打开＝套用同名元素的格式，元素为空则开关白开（来源：Microsoft Learn《TableStyle 类（a:tblStyle）》drawing.tablestyle 155,202B，2026-12-16 r1373A 实拉；逐串命中 `Fourteen elements make up the styling information` / `The formatting associated with the wholeTbl element defines the table formatting when all options are off` / `do not define any formatting and therefore have no effect to the table when toggled` / `styleName="No Style, Table Grid"` / `Parent Elements tblPr`；全库 `wholeTbl` 0、`band1H` 0）

- **★结构是“基准＋13 个开关位”**：`wholeTbl` 定义“所有开关都关”时的样子，`firstRow`/`lastRow`/`firstCol`/`lastCol`/`band1H`/`band2H`/`band1V`/`band2V`/`neCell`/`nwCell`/`seCell`/`swCell` 各自只在被打开时叠加。
- **★开关不是“再加一层样式”，是“取同名元素里的格式”**：样式里 `band1H` 只写空壳 `<a:tcBdr/>` 时，`tblPr bandRow="1"` 打开后**看不出任何变化**——原文直说“没有定义格式的开关元素对表格无效果”。排查“开关开了没反应”先看样式文件里该元素是否为空。
- **★`styleId` 与 `styleName` 同写**：示例 `styleId="{5940675A-…}"  styleName="No Style, Table Grid"`；`styleName` 是人类可读名（可含逗号），程序判等只认 `styleId`。
- **★样式挂载点在 `tblPr`**：`a:tblStyle` 的父元素是 `tblPr`，即“样式定义随表走”（写在 `tableStyles` 部件里，再被 `tblPr/tableStyleId` 引用），与 Word 的 `w:style` 挂 `styles.xml` 不同层。
- **提升层**：工具（十四元素与基准关系）/ 工作流（自建表格样式：先写 wholeTbl 再填需要的开关位）/ 可复用 Skill（“开关无效果”归因）。触发词：tblStyle、wholeTbl、band1H、band2H、styleName、开关无效果。

## r1373A-2 · 四个角单元格是“开关的交叉产物”：`nwCell`/`neCell`/`swCell`/`seCell` 只在首尾行列开关同时打开时才生效（来源：Microsoft Learn《TableStyle 类》drawing.tablestyle 155,202B，2026-12-16 r1373A 实拉；逐串命中 `The four cell specific formatting options are enabled when overlapping options are toggled on` / `when the first row, and first column formatting options are enabled, any formatting within the northwest cell is also be applied` / `neCell, nwCell, seCell, swCell`；全库 `neCell` 0）

- **★角格式没有独立开关**：`nwCell` 不对应任何 `tblPr` 布尔，它是“`firstRow` 与 `firstCol` 同时为真”的产物；只开 `firstRow` 时左上角吃的是 `firstRow` 的格式。
- **★叠加顺序由具体到具体**：首行×首列的交叉格同时满足两套条件，规范要求把 `nwCell` 的格式也应用上去 → 想“表头第一格做特殊底色”，正解是写 `nwCell`，不是在该格里手动画填充。
- **★角名与方位绑死**：`nw`=左上、`ne`=右上、`sw`=左下、`se`=右下（north/south 对应上下、west/east 对应左右），写错角等于永久不生效。
- **★RTL 表格要重算方位**：表格阅读方向翻转后“首列”在右侧，`nwCell` 视觉上跑到右上 → 角格式要按逻辑方位而非视觉方位判。
- **提升层**：工具（角元素与开关的依赖）/ 工作流（表头首格高亮）/ 可复用 Skill（“角格式不生效”归因）。触发词：nwCell、neCell、seCell、swCell、交叉格、表头首格。

## r1373A-3 · 备注页文字样式只在 `notesMaster/notesStyle`，改幻灯片母版不影响备注；且规范页把 notesMaster 自述成“handout master”属笔误（来源：Microsoft Learn《NotesMaster 类（p:notesMaster）》presentation.notesmaster 146,602B，2026-12-16 r1373A 实拉；逐串命中 `This element specifies an instance of a handout master slide` / `notesStyle (Notes Text Style)` / `CT_NotesMaster` / `Parent Elements Root element of PresentationML Notes Master part`；全库 `notesStyle` 0，`notesMaster` 8 均为 r1362C-3 部件链语境）

- **★两套母版各自管自己的文字**：放映页字体走 `sldMaster/txStyles`，**备注页**字体与段落走 `notesMaster/notesStyle` → “备注页字体跟幻灯片不一样”不是 bug，是没改 notesMaster。
- **★备注母版只有五个子元素**：`clrMap`（配色映射）、`cSld`（形状与文本框）、`extLst`、`hf`（页眉页脚）、`notesStyle`（备注文字样式）；改备注版式就在这五个里找，没有第三个地方。
- **★规范文本自身写错对象**：notesMaster 页开头写的是“an instance of a handout master slide”，而 `p:handoutMaster` 是另一个独立部件 → 以元素名 `notesMaster` 与部件 `notesMaster part` 为准，**别照这句话去改讲义母版**。
- **★备注内容不在母版里**：母版只定样式，每页备注正文在 `notesSlide` 部件（见 r1362C-3 部件链）→ “备注文字丢了”查 notesSlide 有无生成，“备注字体不对”查 notesMaster。
- **提升层**：工具（两个母版的职责边界）/ 工作流（备注页统一字号/导出讲义前调版）/ 可复用 Skill（“备注字体不对”归因）。触发词：notesMaster、notesStyle、备注页字体、handoutMaster、备注母版。

## r1374A-1 · 单元格边框是六条独立线段（四边＋两条对角线），只设一边也是合法边框（来源：Microsoft Learn《TableCellProperties 类（a:tcPr）》drawing.tablecellproperties 152,126B，2026-12-16 r1374A 实拉；逐串命中 `lnB (Bottom Border Line Properties)` / `lnBlToTr (Bottom-Left to Top-Right Border Line Properties)` / `lnTlToBr (Top-Left to Bottom-Right Border Line Properties)` / `lnL (Left Border Line Properties)` / `lnR (Right Border Line Properties)` / `lnT (Top Border Line Properties)` / `we have a solid line defined as the left border of the cell`；全库 `lnBlToTr` 0、`lnTlToBr` 0，r1372C-2 同页仅讲 `mar*` 边距未及边框线）

- **★单元格边框不是“一个框”而是六条线**：`tcPr` 下 `lnL`/`lnR`/`lnT`/`lnB` 各管一边，另有 `lnTlToBr`（左上→右下）、`lnBlToTr`（左下→右上）两条对角线 → 只有对角线能画在单元格上，表格级没有这层。
- **★每条线是完整线对象**：示例里 `lnL` 自带 `w`（线宽 EMU）、`cmpd`（复合线型）、`cap`、`algn`、`solidFill`、`prstDash`、`round`（连接型）、`headEnd`/`tailEnd` → 想改“边框粗细/虚实/颜色”改的是这条线的子元素，不是单元格属性。
- **★示例只设左边即单边边框**：规范给出的样例 `tcPr` 只有 `lnL`，其余三边不写 → 不补齐四条不会“自动成框”，缺哪条就少哪条；`round` 是线接头样式，不是圆角矩形。
- **提升层**：工具（tcPr 六条边框线的结构与每条线的子元素）/ 工作流（单元格描边、对角线斜线表头）/ 可复用 Skill（“只加了一条边却要有框”归因）。触发词：lnL、lnB、lnTlToBr、对角线边框、单元格描边。

## r1374A-2 · 单元格填充与形状填充是两套：`blipFill/@dpi` 缺省或 0 时用图片自带 DPI，`@rotWithShape` 决定填充是否跟着转（来源：Microsoft Learn《BlipFill 类（a:blipFill）》drawing.blipfill 141,688B，2026-12-16 r1374A 实拉；逐串命中 `it is possible to have two fills specified for a picture object` / `dpi (DPI Setting)` / `If not present or zero, the DPI in the blip is used` / `the fill is transformed with the same rotation` / 子元素 `blip` / `srcRect` / `stretch` / `tile`；全库 `rotWithShape` 0）

- **★`tcPr` 的填充自成一套**：`blipFill`/`gradFill`/`pattFill`/`solidFill`/`noFill`/`grpFill` 六个填充位在 `tcPr` 里，与形状的 `spPr` 填充相互独立 → 给某一格铺图/铺渐变，写在 `tcPr`，不动整张表。
- **★图片填充会记录 DPI**：`blipFill/@dpi` 是“算 blip 尺寸用的 DPI”，**省略或 0 就用图片自身 DPI** → 换了像素密度不同的图，格子里的图会变大变小，补 `dpi` 才能锁视觉尺寸。
- **★`@rotWithShape` 决定旋转时图跟不跟**：真=填充随形状一起转（默认行为），假=形状转、图不转 → 斜放格子里的底纹要“不跟转”就置 `0`。
- **★铺法只能二选一**：子元素是 `stretch`（拉伸铺满，`fillRect` 定裁切）或 `tile`（平铺），加上 `srcRect`（从原图取哪块）→ 三件套组合决定“裁切/平铺/缩放”。
- **提升层**：工具（单元格填充六位与 blipFill 三属性）/ 工作流（表格单元格铺图、底纹）/ 可复用 Skill（“格子里的图大小不对/跟着转”归因）。触发词：tcPr 填充、blipFill、dpi、rotWithShape、tile、srcRect。

## r1374A-3 · `cell3D` 有两个父元素：逐格 `tcPr` 与样式 `tcStyle`，3D 效果按单元格生效（来源：Microsoft Learn《Cell3DProperties 类（a:cell3D）》drawing.cell3dproperties 138,674B，2026-12-16 r1374A 实拉；逐串命中 `This element specifies a set of properties which dictate the 3-D appearance of a given cell in a table` / `The application of these properties occurs on a per-cell basis in the table` / `Parent Elements tcPr (§21.1.3.17); tcStyle (§20.1.4.2.29)` / 子元素 `bevel` / `lightRig` / `prstMaterial (Preset Material)`；全库 `cell3D` 0、`tcStyle` 0、`prstMaterial` 0）

- **★3D 有两个落点**：既能写进 `tcPr`（只对这一格生效），也能写进 `tcStyle`（表格样式定义里，被开关打开时才套用）→ “样式里定义了 3D 但没出现”先查样式开关，不是重画。
- **★三件套定外观**：`prstMaterial`（材质）+ `bevel`（棱台）+ `lightRig`（光照）→ 缺 `lightRig` 就只有几何没有明暗，看起来像纸片。
- **★3D 是逐格的**：规范明写 per-cell，不给整表统一加 → 要整表立体得逐格或走 `tcStyle` 样式层。
- **提升层**：工具（cell3D 双父与三件套）/ 工作流（表头单元格做立体按钮感）/ 可复用 Skill（“样式里的 3D 不生效”归因）。触发词：cell3D、tcStyle、prstMaterial、lightRig、单元格立体。

## r1375A-1 · `effectLst` 是六类位置共用的效果容器：八个效果子元素固定，渲染顺序由引擎决定，不随 XML 书写顺序变（来源：Microsoft Learn《EffectList 类（a:effectLst）》drawing.effectlist 13,280 字，2026-12-16 r1375A 实拉；逐串命中 `This element specifies a list of effects` / `Effects in an effectLst are applied in the default order by the rendering engine` / `The output of many effects does not include the input shape` / `The result of blur contains the original shape, while the result of glow contains only the added glow` / `a container that groups the blur result with the glow result is used as the input to Outer Shadow` / 子元素 `blur` / `fillOverlay` / `glow` / `innerShdw` / `outerShdw` / `prstShdw` / `reflection` / `softEdge` / 父元素 `spPr` / `grpSpPr` / `rPr` / `defRPr` / `tblPr` / `bgPr` / `effectStyle`；全库 `effectLst` 0、`effectDag` 0）

- **★效果只有八种**：`effectLst` 的合法子元素就是 `blur`§20.1.8.15、`fillOverlay`§20.1.8.29、`glow`§20.1.8.32、`innerShdw`§20.1.8.40、`outerShdw`§20.1.8.45、`prstShdw`§20.1.8.49、`reflection`§20.1.8.50、`softEdge`§20.1.8.53 这八个 → PPT 里“阴影／发光／柔化边缘／倒影／填充覆盖／模糊”全部在这张清单里，没有第九种写法。

- **★同一个容器挂六类位置**：`spPr`（形状）、`grpSpPr`（组合形状，Drawing/Presentation/Chart/Word 四个库各一份）、`bgPr`／`bg`（背景）、`rPr`／`defRPr`／`endParaRPr`（文字 run 与段落级默认）、`tblPr`（表格）、`effectStyle`（主题效果样式）→ **文字阴影与文字发光写在 `rPr` 里，不是给文本框套形状效果**；整表阴影写在 `tblPr`，逐格效果才在 `tcPr`。

- **★顺序不是自己排的**：原文写死 “applied in the default order by the rendering engine” → 在 `effectLst` 里调整子元素先后**不改变**渲染顺序；要改“先发光再投影”这类叠加关系，只能换成带显式输入的容器（`cont` 是 `outerShdw` 的合法父元素，§20.1.8.20）。

- **★“阴影盖不住发光”的成因**：多数效果的输出**不含输入形状**——`blur` 的结果含原形状，`glow` 的结果只有新增那圈光 → 要让阴影同时作用于“形状＋发光”，必须用容器把两者结果打包再送进 `outerShdw`；把 `glow` 与 `outerShdw` 平铺在同一个 `effectLst` 里，阴影只压形状本身。

- **提升层**：工具（`effectLst` 的八子元素与六挂点）／工作流（文字发光走 `rPr`、整表阴影走 `tblPr`）／可复用 Skill（“阴影盖不住发光”“效果顺序调不动”归因）。触发词：effectLst、glow、blur、fillOverlay、文字发光、效果顺序。

## r1375A-2 · `outerShdw` 的属性是有作用次序的：`algn` 先执行并设定缩放／斜切／偏移的原点，`dist` 与 `dir` 各自取值域不许为负（来源：Microsoft Learn《OuterShadow 类（a:outerShdw）》drawing.outerShadow 14,640 字，2026-12-16 r1375A 实拉；逐串命中 `Specifies shadow alignment; alignment happens first, effectively setting the origin for scale, skew, and offset` / `negative scaling causes a flip` / `ST_RectAlignment` / `ST_PositiveFixedAngle` / `ST_PositiveCoordinate` / `Specifies whether the shadow rotates with the shape if the shape is rotated`；全库 `outerShadow` 0、`rotWithShape` 已见 r1374A-2 语境）

- **★属性链按顺序算**：`algn`（对齐，先执行并**设定 sx/sy、kx/ky、dist+dir 的原点**）→ `sx`／`sy`（缩放，**负值即翻转**）→ `kx`／`ky`（水平／垂直斜切角）→ `dist`＋`dir`（偏移距离与方向）→ `blurRad`（模糊半径）；`rotWithShape` 决定形状旋转时阴影跟不跟。

- **★`algn` 不是“摆一下位置”**：它是缩放、斜切、偏移三项的基准 → 只改 `algn` 会让阴影整体歪掉，这是“换了对齐阴影就对不上”的机制根因。

- **★两个量纲锁死方向**：`dir` 用 `ST_PositiveFixedAngle`（固定角度，正值，60000＝1°），`dist` 用 `ST_PositiveCoordinate`（EMU 且非负）→ **想往上／往左投影只能靠 `dir` 的角度值，写负的 `dist` 不合法**。

- **★颜色只能走六种颜色模型**：子元素仅 `hslClr`／`prstClr`／`schemeClr`／`scrgbClr`／`srgbClr`／`sysClr`，**没有 `solidFill`** → 阴影色要从主题色（`schemeClr`）或直接色写，套用形状填充的写法会失效。

- **提升层**：工具（九个属性与四条作用次序）／工作流（统一版式的阴影参数：先定 `algn` 再调 `dist`/`dir`）／可复用 Skill（“阴影方向不对／改对齐就歪”归因）。触发词：outerShdw、algn、dist、dir、sx、sy、kx、ky、blurRad、阴影方向。

## r1375A-3 · `prstShdw` 是“参数锁死在预置里”的阴影：只有 `prst`／`dir`／`dist`／颜色四项可调，`rotateWithShape` 恒为 false；同族的 `softEdge` 只模糊边缘不动填充（来源：Microsoft Learn《PresetShadow 类（a:prstShdw）》drawing.presetShadow 13,226 字＋《SoftEdge 类（a:softEdge）》drawing.softedge 10,938 字，2026-12-16 r1375A 实拉；逐串命中 `Each preset shadow is equivalent to a specific outer shadow effect` / `the rotateWithShape attribute of corresponding outer shadow is always false` / `Other non-default parameters of the outer shadow are dependent on the prst attribute` / `ST_PresetShadowVal` / `The edges of the shape are blurred, while the fill is not affected` / `rad (Radius)`；全库 `prstShdw` 0、`presetShadow` 0、`softEdge` 0）

- **★预置＝某个 `outerShdw` 的别名**：颜色、`dir`、`dist` 三项与对应 `outerShdw` 同义，其余参数（模糊半径、缩放、斜切、对齐）**全由 `prst` 决定** → “用预置阴影调不了模糊/大小”是规范约束，要细调必须换 `outerShdw` 重写。

- **★预置阴影永不随形状旋转**：原文写死 “the rotateWithShape attribute of corresponding outer shadow is always false” → 斜放／旋转过的卡片用预置阴影，会出现“光从奇怪方向来”，正解是换 `outerShdw` 并置 `rotWithShape=1`。

- **★两族分工**：要“一键样式感”（PPT 里 24 种预设阴影）用 `prstShdw`；要同一套版式里按位置给不同偏移，用 `outerShdw`。两者同属 `effectLst` 子元素，可共存但会叠加渲染。

- **★`softEdge` 与 `blur` 不同层**：`softEdge` 只有一个 `rad`，作用是“边缘羽化，**填充不受影响**”；`blur` 模糊的是整体（或容器结果）→ 想“边虚但图案不变”用 `softEdge`，想“整块糊掉”用 `blur`。

- **提升层**：工具（`prstShdw` 的四项可调面与 `softEdge` 单属性）／工作流（旋转元素的阴影改用 `outerShdw`）／可复用 Skill（“预置阴影方向不对”“羽化把图糊了”归因）。触发词：prstShdw、prst、ST_PresetShadowVal、softEdge、rad、羽化、预置阴影。

## r1376A-1 · `a:reflection` 是一条由四个百分比定型的 alpha 斜坡，`dir` 与 `fadeDir` 是两个互不替代的方向（来源：Microsoft Learn《ReflectionEffect 类（a:reflection）》drawing.reflection 200/14,674 字，2026-12-16 r1376A 实拉；逐串命中 `Specifies the direction of the alpha gradient ramp relative to the shape itself` / `Specifies the direction to offset the reflection` / `starting reflection opacity` / `ending reflection opacity` / `Parent Elements cont (§20.1.8.20); effectDag (§20.1.8.25); effectLst (§20.1.8.26)` / `CT_ReflectionEffect`；全库 `a:reflection` 0、`fadeDir` 0、`CT_ReflectionEffect` 0）

- **★四个百分比定斜坡**：`stA` 起点不透明度、`endA` 终点不透明度、`stPos` 起点位置、`endPos` 终点位置，四者都为 `ST_PositiveFixedPercentage`（§20.1.10.45，0–100%）→ 要“上实下透明”的倒影，落差靠 `stA`/`endA` 定，不是靠 `blurRad` 糊出来。

- **★两个方向各管一件事**：`dir` 原文是 `the direction of the alpha gradient ramp relative to the shape itself`（斜坡相对形状自身的方向）；`fadeDir` 是 `the direction to offset the reflection`（反射整体偏移方向）→ 倒影位置偏了调 `fadeDir`，淡化朝向不对调 `dir`。

- **★几何三组类型别混用**：`sx`/`sy` 是 `ST_Percentage`（§20.1.10.40，可负，负值=翻面），`kx`/`ky` 是 `ST_FixedAngle`（§20.1.10.23，斜切），`algn` 是 `ST_RectAlignment`（§20.1.10.53，贴哪一侧），`dist`/`blurRad` 是 `ST_PositiveCoordinate`（非负 EMU）→ 负数只对缩放合法，拿去填 `dist` 会被判非法。

- **★三个父位决定能不能改叠加序**：`cont`（§20.1.8.20）、`effectDag`（§20.1.8.25）、`effectLst`（§20.1.8.26）→ 要和阴影/发光调先后，只能挪进带显式输入的 `cont`，在 `effectLst` 里子元素次序不生效。

- **提升层**：工具（reflection 十五个属性的类型与分工）/ 工作流（做倒影卡片先定 `stA`/`endA` 再调 `fadeDir`）/ 可复用 Skill（“倒影淡得太快”“倒影位置偏了”归因）。触发词：reflection、倒影、stA、endA、stPos、endPos、fadeDir、rotWithShape。
## r1376A-2 · `p:defaultTextStyle` 是没有母版时的文字兜底层，只装在 `presentation` 里，按九级列表给样式（来源：Microsoft Learn《DefaultTextStyle 类（p:defaultTextStyle）》presentation.defaulttextstyle 200/13,956 字，2026-12-16 r1376A 实拉；逐串命中 `The text style defined here can be referenced when inserting a new slide if that slide is not associated with a master slide` / `defPPr (Default Paragraph Style)` / `lvl9pPr (List Level 9 Text Style)` / `Parent Elements presentation (§19.2.1.26)` / `CT_TextListStyle`；全库 `defaultTextStyle` 3（均为 r1369C-3 的子元素次序语境）、`defPPr` 0、`lvl1pPr` 0）

- **★触发条件写在原文里**：`can be referenced when inserting a new slide if that slide is not associated with a master slide or if no styling information has been otherwise specified for the text within the presentation slide` → 新建页文字突然变样、又没有母版，先查 `presentation.xml` 的 `defaultTextStyle`。

- **★结构是 `CT_TextListStyle`**：`defPPr`（默认段落样式 §21.1.2.2.2）＋ `lvl1pPr`…`lvl9pPr`（九级文字样式 §21.1.2.4.13–21）＋ `extLst`（§20.1.2.2.15）→ 只有九级，没有第十级；分级字号/缩进链在这一处定完。

- **★父元素只有 `presentation`（§19.2.1.26）**：作用域是整个演示文稿，不能按单页覆盖 → 想只改某一页，只能改该页的版式或文本框，不在这层。

- **★与 r1369C-3 的差别**：那节只讲 `presentation` 子元素的有序序列（`defaultTextStyle` 作为次序示例出现），本节讲它自己的结构与生效条件。

- **提升层**：工具（兜底层的挂点与九级结构）/ 工作流（统一“无母版页”的字号）/ 可复用 Skill（“新插页字体不对”归因）。触发词：defaultTextStyle、defPPr、lvl1pPr、CT_TextListStyle、新页字体。
## r1376A-3 · `a:gradFill` 用 `gsLst` 定色带、用 `lin` 或 `path` 定渐变样式，`tileRect` 可把色带缩成小片再铺满（来源：Microsoft Learn《GradientFill 类（a:gradFill）》drawing.gradientfill 200/14,192 字 ＋《GradientStop 类（a:gs）》drawing.gradientstop 200/12,874 字，2026-12-16 r1376A 实拉；逐串命中 `The desired transition colors and locations are defined in the gradient stop list (gsLst) child element` / `there are two styles-- a linear shade style as well as a path shade style` / `it is possible to define a "tile" rectangle which is smaller than the bounding box` / `the tile rectangle is tiled across the bounding box` / `This position is specified in the range [0%, 100%]`；全库 `gradFill` 2（仅作填充类型名出现）、`a:gsLst` 0、`tileRect` 0、`ST_TileFlipMode` 0）

- **★两个子元素分工**：原文 `The desired transition colors and locations are defined in the gradient stop list (gsLst) child element`，剩下的子元素定渐变属性且“两种样式”——`lin`（线性 §20.1.8.41）与 `path`（路径 §20.1.8.46），另可加 `tileRect`（§20.1.8.59）→ 只有 `gsLst` 没有 `lin`/`path`，渐变方向无从谈起。

- **★`gs` 的口径**：`pos` 取 `[0%, 100%]`，分别对应色带起点与终点；子元素只允许六种颜色模型（`hslClr`/`prstClr`/`schemeClr`/`scrgbClr`/`srgbClr`/`sysClr`），**没有 `solidFill`** → 写 `<a:gs><a:solidFill>` 是无效结构。

- **★`tileRect` 是“小片铺贴”**：原文 `with the tileRect element, it is possible to define a "tile" rectangle which is smaller than the bounding box ... the tile rectangle is tiled across the bounding box to fill the entire area`；配 `flip`（`ST_TileFlipMode` §20.1.10.86）做镜像，`rotWithShape` 决定是否随形状旋转。

- **★挂点三十处**：父元素含 `rPr`/`defRPr`/`endParaRPr`（文字渐变）、`tcPr`（单元格）、`ln`/`lnL`/`lnR`/`lnT`/`lnB`（边框）、`tblPr`、`bgPr`/`bg`、`fillOverlay` → 同一套 `gradFill` 能给字、线、格、底上渐变；效果不生效先查容器与颜色模型，不是重画。

- **提升层**：工具（gradFill 的三子元素与三十个挂点）/ 工作流（文字与边框渐变一次套用）/ 可复用 Skill（“渐变写进去没效果”归因：容器或颜色模型错）。触发词：gradFill、gsLst、gs、tileRect、lin、path、渐变填充。

## r1377A-1 · `a:innerShdw` 只有三个旋钮（blurRad／dir／dist），没有对齐也没有缩放，阴影只画在边缘之内（来源：Microsoft Learn《InnerShadow 类（a:innerShdw）》drawing.innerShadow 200/21,275 字，2026-12-16 r1377A 实拉；逐串命中 `This element specifies an inner shadow effect` / `A shadow is applied within the edges of the object according to the parameters given by the attributes` / `blurRad (Blur Radius)` / `dir (Direction)` / `dist (Distance)` / `Parent Elements cont (§20.1.8.20); effectDag (§20.1.8.25); effectLst (§20.1.8.26)` / `CT_InnerShadowEffect`；全库 `innerShdw` 仅作 r1375A-1 子元素名出现、`CT_InnerShadowEffect` 0）
- **★方向相反**：原文 `A shadow is applied within the edges of the object` → 内阴影是往形状内部画，不往外扩；要“影子飘在形状外”只能换 `outerShdw`，调 `dist` 调不出来。
- **★只有三件套**：`blurRad`（`ST_PositiveCoordinate` §20.1.10.42）、`dir`（`ST_PositiveFixedAngle` §20.1.10.44）、`dist`（同 §20.1.10.42）。**没有 `algn`、没有 `sx`／`sy`、没有 `rotWithShape`** —— 对照 r1375A-2 的 `outerShdw`（`algn` 先定缩放/斜切/偏移原点、`sx`/`sy` 可负翻转），内阴影不能对齐、不能缩放斜切，只有“模糊＋角度＋距离”。照着 outerShdw 的属性表写 innerShdw 会写出无效属性。
- **★颜色只认六种模型**：子元素 `hslClr`／`prstClr`／`schemeClr`／`scrgbClr`／`srgbClr`／`sysClr`，与 `gs` 同一套限制，不能套 `solidFill`。
- **★父位三选一**：`cont`／`effectDag`／`effectLst`；`CT_InnerShadowEffect`。走 `effectLst` 时八种效果按引擎默认序渲染（r1375A-1），内阴影与发光叠加不靠书写顺序。
- **用法**：按钮“压印”、文字凹陷用 `innerShdw`；做不出立体感先查是不是该用 `outerShdw`。
- **提升层**：工具（innerShdw 三属性边界与六色模型）／工作流（凹陷质感一次写对）／可复用 Skill（“内阴影跑到外面去了”归因：元素选错）。触发词：innerShdw、内阴影、凹陷、压印。

## r1377A-2 · `a:blur` 连 alpha 一起糊，`grow` 决定模糊结果能不能超出原边界，`blip` 是第四个挂点（来源：Microsoft Learn《Blur 类（a:blur）》drawing.blur 200/16,002 字，2026-12-16 r1377A 实拉；逐串命中 `applied to the entire shape, including its fill` / `All color channels, including alpha, are affected` / `grow (Grow Bounds)` / `True indicates the bounds are grown while false indicates that they are not` / `With grow set to false, the blur effect does not extend beyond the original bounds of the object` / `With grow set to true, the blur effect can extend beyond the original bounds` / `rad (Radius)` / `Parent Elements blip (§20.1.8.13); cont (§20.1.8.20); effectDag (§20.1.8.25); effectLst (§20.1.8.26)` / `CT_BlurEffect`；全库 `CT_BlurEffect` 0、`grow (Grow Bounds)` 0）
- **★糊的是整个形状含填充**：原文 `applied to the entire shape, including its fill` ＋ `All color channels, including alpha, are affected` → 不是只糊边缘；半透明形状模糊后，alpha 也被平均，边缘会自然羽化。想要“边缘虚、里面清”得用 `softEdge`（r1375A-3 只说它不动填充，二者的差别正在这里）。
- **★`grow` 是溢出开关**：true＝允许模糊结果超出原边界，false＝严格裁在原边界内（原文两句示例）。默认值文档未给 → **写时显式给值**，不靠默认。
- **★`rad` 只收正值**：`ST_PositiveCoordinate` §20.1.10.42，负值无效。
- **★第四个挂点是 `blip`**：除 `cont`／`effectDag`／`effectLst` 外，还可在 `a:blip` 上挂（图片自己的效果），即背景图虚化直接写在图片节点，不必另做一张模糊图再贴。
- **增量**：r1375A-1 只落了“blur 的输出包含原形状”；本节补 alpha 语义、`grow` 边界规则与 `blip` 挂点。
- **提升层**：工具（blur 两属性＋`blip` 挂点）／工作流（背景虚化零素材加工）／可复用 Skill（“虚化后边缘被切平”归因：`grow=false`）。触发词：blur、grow、虚化、背景模糊。

## r1377A-3 · `a:fillOverlay` 是“第二层填充＋混合模式”，同一形状可叠两套填充并按 `blend` 合成（来源：Microsoft Learn《FillOverlay 类（a:fillOverlay）》drawing.fillOverlay 200/20,457 字，2026-12-16 r1377A 实拉；逐串命中 `This element specifies a fill overlay effect` / `A fill overlay can be used to specify an additional fill for an object and blend the two fills together` / `blend (Blend)` / `ST_BlendMode simple type (§20.1.10.11)` / 子元素 `blipFill` / `gradFill` / `grpFill` / `noFill` / `pattFill` / `solidFill` / `CT_FillOverlayEffect`；全库 `fillOverlay` 仅作子元素/挂点名出现、`CT_FillOverlayEffect` 0）
- **★一层不够就叠第二层**：`fillOverlay` 不是填充类型，而是“在已有填充上再叠一层”，由 `blend` 决定两层怎么合。改 `spPr` 里的 `solidFill` 是替换，叠 `fillOverlay` 才是覆盖。
- **★`blend` 是唯一属性**：类型 `ST_BlendMode` §20.1.10.11（枚举值本页未列全 → 只按类型名落地，具体值以 schema 为准，未核实的不写）。
- **★子元素是完整填充族**：`blipFill`／`gradFill`／`grpFill`／`noFill`／`pattFill`／`solidFill` → 图片叠色、渐变叠图都成立；`noFill` 合法，语义等于“这一层不上色”。
- **★父位四处**：`blip` §20.1.8.13、`cont`、`effectDag`、`effectLst`；挂 `blip` 时是对图片本身做覆盖。
- **用法**：照片压品牌色、整图压暗不用做两张图——`fillOverlay`＋`solidFill`（半透明）＋`blend`；要“提亮”就换混合模式，不动底图。
- **提升层**：工具（fillOverlay 的 `blend` 与六种子填充）／工作流（色罩/压暗一次成型）／可复用 Skill（“色罩做不出来”归因：缺 `fillOverlay` 而非缺图层）。触发词：fillOverlay、色罩、压暗、混合模式。

## r1471C-1 · 一次编辑一次观测：步级渲染反馈把版面错误钉到那一步

- **★幻灯片返工的病根是"反馈太晚、粒度太粗"**：主流做法是**整版重写 → 事后渲染 → 轮末才评**，于是**溢出（overflow）/ 重叠（overlap）/ 裁切（clipping）/ 出画布（off-canvas）** 这类局部错误**无法归因到具体那一步**，只能整页重来。
- **★改法：把改版拆成原子编辑动作，每步之后立刻返回渲染器观测——"一次编辑，一次观测"**。空间错误由**步级渲染反馈**兜住，语义与设计交给**轮级自适应 critic**，**提交级只做硬布局校验**（越界即驳）。→ 判据：一次只动一个元素，动完就渲染取几何读数，别攒到最后一起猜。
- **★评测要三分解耦**：DeckQuiz 把**内容保真 / 空间正确 / 设计质量**拆成三项分别评，不再用一个总分吞掉全部信息。→ 判据：交付验收单上写三行（内容对不对、有没有压字出框、像不像样），混成一个"整体不错"等于没评。
- **★结论强度**：在 **GPT-5.4 / Claude-4.6 / Gemini-3.1** 三套前沿模型上一致优于既有 slide agent；消融显示**反馈的时机与粒度**是可靠改版的关键变量（不是模型更强）。来源：arXiv 2609.00194《ReDeck》，2026-09-05 v2，2026-12-20 r1471C 实拉。
- **判重**：`ReDeck` 0 · `2609.00194` 0。与既有"版式约束/母版规范"不同轴——那条管**长什么样**，本条管**改的节奏与观测点**。**提升层**：工作流（原子编辑 + 步级渲染读数）／可复用 Skill（三分解耦验收单）。

## r1472A-1 · 推理预算只抬硬门槛、复看才抬细节：36 配置最好 77.34 而中位 24.38（来源：arXiv 2609.29718 PPTBench）

- **来源**：arXiv 2609.29718《PPTBench: Can Coding Agents Reconstruct the Visual World through Structured, Editable Slides》（abs 200 实拉，2026-12-20 r1472A；逐串判重 `PPTBench` 0 · `2609.29718` 0）
- **★能生成合法 pptx ≠ 还原了结构**：500 个"从真实论文取的科研流程图"重建任务、10 个演示领域，四阶段 agentic judge 分四关——**产物有效性 / 流程与连接线保真 / 渲染质量 / 视觉保真**。10 个模型 × 36 个 model–harness–effort 配置：最高 **77.34**，配置**中位数 24.38**。原文结论：agent "generally produce valid slide files" 但在还原语义与视觉结构上明显不行。
- **★推理预算抬的是"硬门槛通过率"，不是细节质量**：increase reasoning effort "primarily improves hard-gate passage rather than mean detail quality on each configuration's passing tasks"。→ 加预算能让"文件不坏、能打开"更容易过，但过线之后每页的细节并没有更好。
- **★抬细节质量的是"看样张"，不是"想更久"**：configurations with more **inspection** tend to achieve higher overall scores。→ 想提升还原度，正确动作是把渲染出的页面**回看一遍再改**，而不是把 effort 再调高。
- **判据**：① 校验必须分两层报——"文件合法性（能打开/无损坏/元素未爆版）"与"结构保真（形状层级、连接线语义、文字归属）"是两件事，不能因为能打开就判成功；② 调参顺序固定为**先过硬门槛，再靠 inspection 提细节**，两者不是同一个旋钮；③ 重绘流程图时把"连接线语义"单列一项自检：箭头方向、端点是否贴到形状边界、是否存在只有矩形没有连线的"假流程"。
- **与既有条分工**：r1471C-1 管"原子编辑 + 步级渲染观测"（反馈时机与粒度），本条管**"提升路径选错"**——预算 vs 复看的产出差异（重叠约 25%，独有增量 >70%）。
- **提升层**：工作流（校验分层 + 调参顺序）／可复用 Skill（PPT 重建自检三项）。触发词：PPTBench、visual coding、hard-gate passage、inspection、连接线保真。

## r1473A-3 · 先按槽位容量约束写作、再渲染；通过率的分母是全部请求（来源：PosterMELD）

- **来源**：arXiv 2608.02218《PosterMELD: Multi-Agent Paper-to-Poster Generation for Controllable Design Diversity with Editable Print-Ready Outputs》（abs 200 实拉 5,125 字符，2026-08-03 提交，2026-12-20 r1473A；逐串判重 `PosterMELD` 0 · `2608.02218` 0 · `capacity-aware` 0）
- **★写作前先算容量，而不是写完再截断/缩放**：原文 `capacity-aware slots guide writing before rendering`——每个版面槽位先给出**容量约束**，多智能体按容量写、写满了再交给渲染。→ 判据：溢出是**上游字数问题**，不是排版问题；改版时先改"这块能放多少字"，再谈字号与间距，否则就是在下游反复缩字。
- **★四类确定性闸门先过，审美分只算在合格品上**：闸门是 **geometric / readability / asset-integrity / obvious-factual-error** 四类；只有通过者才由**冻结的 VLM** 打工艺分（Craftsmanship-Harmony-Expressiveness，且是 **conditional** 分）。→ 判据：把"能不能用"和"好不好看"拆成两道关，审美均分只在合格集上算；混在一起算会让一批不该交付的东西拉高"平均观感"。
- **★通过率的分母必须是全部请求，不能只对已完成输出打分**：论文点名既有系统 `hide request-level failures by scoring only completed outputs`；它自己用 621 篇论文作分母，**Print-Ready Rate = 81.3%**，是 P2P 的 3.4 倍、PosterGen 的 5.2 倍。→ 判据：报通过率一定写清分母（全部请求 / 已产出 / 已交付）；只统计成功件就是选择性偏差。
- **★可编辑性单独报**：`native editability reported separately`——产出是原生可编辑 PPTX + PNG，编辑性不与观感合并成一项。→ 判据：交付 PPT 类产物，"能不能改"和"好不好看"两栏分开验收。
- **★成本口径**：平均 **USD 0.38/请求**，是 Codex+Skill 方案的 **3.5%**。→ 判据：同类交付要按"单份成品成本"报，不要只说总花费。
- **判据（落到本技能）**：① 生成前先列"版面容量表"（每块可用字数/行数/图形尺寸），写作按容量裁剪；② 交付前跑四道硬闸门，任一不过不进审美评审；③ 验收单三行：全请求通过率（写分母）、可编辑性、单份成本；④ 报"平均分"前先问"分母是谁"。
- **与既有条分工**：r1471C-1 管**改的节奏**（原子编辑+步级渲染观测）、r1472A-1 管**提升路径**（预算 vs 复看），本条管**写作前的容量约束与验收分母**（重叠约 20%，独有增量 >75%）。
- **提升层**：工作流（容量先行 + 四闸门）／可复用 Skill（版式交付验收表）。触发词：PosterMELD、capacity-aware slots、PRR、print-ready、分母偏差、单份成本。

## r1472A-1 · 推理预算只抬硬门槛、复看才抬细节：36 配置最好 77.34 而中位 24.38（来源：arXiv 2609.29718 PPTBench）

- **来源**：arXiv 2609.29718《PPTBench: Can Coding Agents Reconstruct the Visual World through Structured, Editable Slides》（abs 200 实拉，2026-12-20 r1472A；逐串判重 `PPTBench` 0 · `2609.29718` 0）
- **★能生成合法 pptx ≠ 还原了结构**：500 个"从真实论文取的科研流程图"重建任务、10 个演示领域，四阶段 agentic judge 分四关——**产物有效性 / 流程与连接线保真 / 渲染质量 / 视觉保真**。10 个模型 × 36 个 model–harness–effort 配置：最高 **77.34**，配置**中位数 24.38**。原文结论：agent "generally produce valid slide files" 但在还原语义与视觉结构上明显不行。
- **★推理预算抬的是"硬门槛通过率"，不是细节质量**：increase reasoning effort "primarily improves hard-gate passage rather than mean detail quality on each configuration's passing tasks"。→ 加预算能让"文件不坏、能打开"更容易过，但过线之后每页的细节并没有更好。
- **★抬细节质量的是"看样张"，不是"想更久"**：configurations with more **inspection** tend to achieve higher overall scores。→ 想提升还原度，正确动作是把渲染出的页面**回看一遍再改**，而不是把 effort 再调高。
- **判据**：① 校验必须分两层报——"文件合法性（能打开/无损坏/元素未爆版）"与"结构保真（形状层级、连接线语义、文字归属）"是两件事，不能因为能打开就判成功；② 调参顺序固定为**先过硬门槛，再靠 inspection 提细节**，两者不是同一个旋钮；③ 重绘流程图时把"连接线语义"单列一项自检：箭头方向、端点是否贴到形状边界、是否存在只有矩形没有连线的"假流程"。
- **与既有条分工**：r1471C-1 管"原子编辑 + 步级渲染观测"（反馈时机与粒度），本条管**"提升路径选错"**——预算 vs 复看的产出差异（重叠约 25%，独有增量 >70%）。
- **提升层**：工作流（校验分层 + 调参顺序）／可复用 Skill（PPT 重建自检三项）。触发词：PPTBench、visual coding、hard-gate passage、inspection、连接线保真。

## r1500B-1 · 四种能力必须分开声明：能保留、能渲染 ≠ 能编辑；静态预览不证明播放（来源：GitHub `hustcer/pptx-nova` `README.md`，SHA `a0e9a7d7908679cffca6ee73696d218343aa8844`，2026-12-21 r1500B 经 GitHub MCP 实拉；逐串命中 `Creating, editing, preserving, rendering, and verifying an object are separate capabilities: a feature that can be preserved or rendered is not necessarily editable` / `pptx-nova discovers capabilities from the installed xdoc runtime for each run` / `PNG and PDF previews show static slides; they do not prove that animations or transitions play correctly in PowerPoint`）
- **★一个对象有四种独立能力**：创建、编辑、保留、渲染/校验互不蕴含；"这个文件能打开、能导出 PDF" 完全不等于"这个元素能改"。把渲染能力当成编辑能力，是 PPT/文档类交付最常见的假承诺。
- **★能力每轮从运行时发现，不写死**：每次开工先问运行时「这个对象支持哪种操作」，支持矩阵随版本变；技能文档里写死的能力清单，迟早与运行时脱节。
- **★静态预览不是播放证据**：PNG/PDF 只证明某一帧长什么样，不证明动画、切换、字体替换在目标环境里能放；播放类验收必须在目标播放器里跑一遍，跑不了就写进遗留风险，不许用截图冒充。
- **判据**：交付前对每个被改对象问一句「我是改了它，还是只导出了它」；答不出就是没改。
- **判重**：库内已有「验证通道禁止副作用」「生成物独立验证」，本条补**能力四态分离 + 逐轮发现 + 预览不证播放**，重叠约 30%，独有增量 >60%。**提升层**：工具 / 工作流。
- 触发词：preserve≠editable、渲染非编辑、能力按运行时发现、静态预览不证播放、四态声明。
