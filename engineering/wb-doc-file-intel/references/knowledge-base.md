# 知识库（学习轮沉淀）


## r1208C · 网页抓到的 PDF/Office 必须先过提取器，拿不到可读文本就明说缺 provider，绝不把原始二进制塞进上下文（来源：OpenClaw 发布说明 `https://docs.openclaw.ai/releases/2026.12.6`，2026-12-10 r1208C 逐字复拉；逐串命中 `Web fetches of PDF and Office documents now go to your configured fetch provider for readable text` / `or explain that one is needed` / `instead of returning raw binary`）

- **★抓取链路要按内容类型分流，PDF/Office 走配置好的提取 provider 取可读文本**：网页抓取拿到二进制文档时，不能直接当正文返回；先交给文档提取器（PDF/Office 各自的解析路径），拿到文本再进分析。→ 判据：**“抓到了字节”不等于“读到了内容”**——二进制进上下文既不可读也浪费预算，必须换成文本。
- **★没有可用提取器时要显式说明“需要一个 provider”，不得退回原始二进制**：缺能力时给出可执行的下一步（配置哪个提取器/换哪条路径），而不是把乱码丢给模型去猜。→ 判据：**能力缺失要报“缺什么”，不要用原始字节冒充结果**；静默降级会让后续摘要基于垃圾输入。
- **与 PDF 逐页回退分工**：既有 r1186C 管“PDF 每页少于 200 字符才渲图、4M 像素按剩余页分”；本条管**网页抓取入口的类型分流与缺 provider 的显式失败**。→ **提升层**：工具（类型路由）/ 工作流（抓取→提取→分析）/ 可复用 Skill（文档抓取验收单）。

## r1230C-2 · XLSX 的语义有一部分在图里：抽取要连内嵌图片一起拿，并锚定 sheet + 单元格（来源：Dify《Dify's Official CLI: difyctl Ships》2026-07-09 / 09-08 更新，`https://dify.ai/blog/dify-s-official-cli-difyctl-ships` 1,694 词，2026-12-11 r1230C 实拉；逐串命中 `Excel imports into the knowledge base now pull embedded images too` / `including charts, screenshots, and diagrams` / `not just what's in the cells`）

- **★只抽单元格文本会系统性丢语义**：同一份表的图（图表、截图、示意图）常常承载结论本身；原文明确“不只是单元格里的东西”。判据：**表格类文件的抽取清单里必须有“内嵌媒体”一项**，否则同一文件两次抽取结论不一致。
- **★图要带锚点才算可用**：抽出的图必须记 `来自哪个 sheet / 哪个单元格或区域 / 与哪一行数据对应`；只有图片没有位置，后续无法核对、也无法与原表对齐。
- **★抽完要做覆盖核对**：用“媒体数量 × 单元格数量 × 图表引用”三方对账，确认没有静默漏项（图被跳过时通常不报错）。
- **与既有条分工**：既有 r1186C 管 PDF 逐页渲图阈值；本条管**表格文件的内嵌媒体抽取与锚点**，重叠约 20%，独有增量 >70%。
- **提升层**：工具（xlsx 媒体导出）/ 工作流（抽取→锚点→对账）/ 可复用 Skill（表格抽取验收单）。触发词：embedded images、charts screenshots diagrams、not just cells、sheet anchor、cell anchor、media coverage check。

## r1378A-1 · `w:noWrap` 不是“一律不换行”：只在 `tblLayout=auto` 下生效，含义随 `tcW@type` 分岔（来源：Microsoft Learn《Don't Wrap Cell Content》`wordprocessing.nowrap` 200 / 134,534 B，2026-12-16 r1378A 实拉；逐串命中 `noWrap (Don't Wrap Cell Content)` / `This setting only affects the behavior of the cell when the tblLayout for this row` / `is set to use the auto algorithm` / `shall never be smaller than that fixed value when other cells on the line are not at their absolute minimum width` / `shall be treated as though they have no breaking characters` / `a single contiguous non-breaking string` / `cell content shall be allowed to wrap` / `the cell can be shrunk as needed if it is a fixed preferred width value` / `Parent Elements tcPr`；全库 `noWrap` 0）

- **★生效前提是自动排布**：原文 `This setting only affects the behavior of the cell when the tblLayout for this row … is set to use the auto algorithm` → 固定布局表里这个开关空转，调它不改渲染；排查“设了 noWrap 还是换行”先看 `tblLayout/@type`（对照 r1376B-1）。
- **★两条分支语义不同**：`tcW@type=fixed` 时是**尺寸保底**——`shall never be smaller than that fixed value when other cells on the line are not at their absolute minimum width`；`pct` 或 `auto` 时是**断行删除**——`the contents … shall be treated as though they have no breaking characters (the contents should be treated as a single contiguous non-breaking string)`。同一元素两种含义，判据是 `tcW` 的类型而不是元素本身。
- **★省略即允许换行且可被压缩**：`If this element is omitted, then cell content shall be allowed to wrap (the cell can be shrunk as needed if it is a fixed preferred width value …)` → 解析器在“某格被压窄”的归因里必须先判 noWrap 是否存在，否则会把正常压缩误判成渲染差异。
- **提升层**：工具（docx 表格几何解析）/ 可复用 Skill（“这列为什么不换行/宽度不动”归因单）。触发词：noWrap、Don't Wrap Cell Content、tblLayout auto、non-breaking string、cell shrink。
## r1378A-2 · `w:tcW` 是“期望宽”不是绝对宽：参与排布算法、`pct` 相对整表、省略即 `auto`（来源：Microsoft Learn《Preferred Table Cell Width》`wordprocessing.tablecellwidth` 200 / 135,978 B，2026-12-16 r1378A 实拉；逐串命中 `tcW (Preferred Table Cell Width)` / `this preferred width is used as part of the table layout algorithm specified by the tblLayout element` / `All widths in a table are considered preferred because` / `The table shall satisfy the shared columns as specified by the tblGrid element` / `Two or more widths can have conflicting values for the width of the same grid column` / `shall be calculated relative to the overall width of the table` / `If this element is omitted, then the cell width shall be of type auto` / `w:tcW w:type="pct" w:w="33.3%"` / `caused the table to reach the text margins on the page, and therefore to override the preferred widths on the empty cells`；全库 `tcW` 0）

- **★“preferred”是三条理由的共同结论**：须满足 `tblGrid` 的共享列、多值可对同一 grid 列冲突、算法可要求覆盖 → 抽取时把 `tcW` 当**约束**而非**结果**；拿 `tcW` 直接当渲染宽度会系统性算错。
- **★`pct` 的分母是整表宽，字面带百分号**：`Any width value of type pct … shall be calculated relative to the overall width of the table`，示例 `<w:tcW w:type="pct" w:w="33.3%"/>` 三列各 1/3 → 百分比不能按 `dxa/20` 折算，须单独解析字符串（`dxa` 才是 twip）。
- **★省略＝auto，且会被内容反向撑破**：`If this element is omitted, then the cell width shall be of type auto`；示例里长串让表 `reach the text margins on the page, and therefore to override the preferred widths on the empty cells` → “表格超出页宽”归因优先查最长不可断字符串，不是查 `tcW`。
- **提升层**：工具（表格宽解析）/ 工作流（抽取→复算列宽→对账）/ 可复用 Skill（宽窄异常归因）。触发词：tcW、Preferred Table Cell Width、pct 33.3%、tblGrid、auto。
## r1378A-3 · `w:tcMar` 是四槽的单元格级覆盖，属 Exception 语义；文档示例还在用旧名 `left`（来源：Microsoft Learn《Single Table Cell Margins》`wordprocessing.tablecellmargin` 200 / 143,055 B，2026-12-16 r1378A 实拉；逐串命中 `tcMar (Single Table Cell Margins)` / `bottom (Table Cell Bottom Margin Exception)` / `end (Table Cell Trailing Margin Exception)` / `start (Table Cell Leading Margin Exception)` / `top (Table Cell Top Margin Exception)` / `720 twentieths of a point` / `as specified in the tcMar element, which overwrites the table level setting of 0 left table cell margin` / `Parent Elements tcPr` / `CT_TcMar`；全库 `tcMar` 0，`tblCellMar` 3 均为 `tblPr` 子元素顺序语境）

- **★四槽只有上下＋前后缘**：子元素表列 `bottom / end / start / top`，`start`=`Table Cell Leading Margin Exception`、`end`=`Table Cell Trailing Margin Exception` → 没有独立 left/right 位；横排中文文档里“左内边距”落在 `start`。
- **★Exception 是覆盖关系而非并列**：示例表级 `tblCellMar/left w:w="0"`、单元格 `tcMar/left w:w="720"`（`720 twentieths of a point` ＝ 半英寸）`overwrites the table level setting of 0 left table cell margin` → 单元格内边距优先表级，缺项才回落 `tblCellMar`。
- **★文档自相矛盾时按“两套命名都接受”处理**：子元素表只给 `start/end`，示例仍写 `<w:left>`；解析器必须同时认 `left/right` 与 `start/end`（同 r1364A-1 对 `hMerge`/`gridSpan` 的处理），只认一套会漏读一半文档。
- **与既有条分工**：既有 r1369A 只把 `tblCellMar` 作为 `tblPr` 有序序列中的一环（顺序错了报“内容有问题”）；本条管**单元格级覆盖语义与四槽寻址**，重叠 <20%。
- **提升层**：工具（内边距解析）/ 可复用 Skill（“单元格文字贴边/留白不一致”归因）。触发词：tcMar、tblCellMar、start/end margin、twentieths of a point、左内边距。

## r1378B-1 · 浮动表的位置有两套语义：绝对定位按左上角算、相对定位按整个框算，但**阅读顺序仍按文件里的逻辑位置**（来源：Microsoft Learn《Floating Table Positioning》`wordprocessing.tablepositionproperties` 200 / 138,239 B，2026-12-16 r1378B 实拉；逐串命中 `tblpPr (Floating Table Positioning)` / `tables … are instead absolutely positioned with a specific size and position relative to non-frame content` / `This information is specified simply by the presence of the tblpPr element` / `If the tblpPr element is omitted, the table shall not floating in the document` / `relative to its top-left corner position` / `For relative positioning (e.g. center), the positioning of the table is relative to its entire frame` / `the table still has a logical position in the file (its location within the block-level elements in the document)` / `using the next regular (non-table, non-frame) paragraph in the document` / `w:leftFromText="144" … w:tblpX="4320" w:tblpY="4320"`；全库 `tblpPr` 2 均为 `tblPr` 子元素顺序语境）

- **★“是不是浮动表”只看元素在不在**：原文 `This information is specified simply by the presence of the tblpPr element`，省略即 `the table shall not floating in the document` → 抽取器判浮动不要找开关属性（没有 `val="1"` 之类），查 `tblPr/tblpPr` 是否存在。
- **★两套坐标系不能混算**：绝对定位 `relative to its top-left corner position`；相对定位（如居中）`relative to its entire frame` → 拿 `tblpX/tblpY` 直接当页面坐标只在绝对定位下成立，`tblpXSpec/tblpYSpec` 一出现就是另一套基准。
- **★阅读顺序不按坐标，按逻辑位置**：`the table still has a logical position in the file (its location within the block-level elements in the document)`，并 `using the next regular (non-table, non-frame) paragraph` 换算成段落位置 → **抽取文档正文必须按 XML 顺序取块，不能按 y 坐标排序**；坐标只用来还原版面，不用来定顺序。
- **提升层**：工具（docx 版面还原）/ 可复用 Skill（“这篇的表格跑到了页边/正文里看不到表”归因单）。触发词：tblpPr、floating table、tblpX、tblpY、horzAnchor、vertAnchor、logical position。
## r1378B-2 · `w:tblOverlap` 默认是“允许重叠”，且只在浮动表上有效；关掉它会让 Word 自行改动浮动属性（坐标不可信）（来源：Microsoft Learn《Floating Table Allows Other Tables to Overlap》`wordprocessing.tableoverlap` 200 / 133,673 B，2026-12-16 r1378B 实拉；逐串命中 `tblOverlap (Floating Table Allows Other Tables to Overlap)` / `no adjustment shall be made to prevent tables whose properties would normally cause them to overlap from overlapping when displayed` / `the tables shall be adjusted as needed to prevent them from overlapping when displayed by adjusting the floating table properties as needed` / `If this element is omitted on a given table, then this table shall allow other tables to overlap when displayed` / `If the parent table is not floating via the tblpPr element` / `then this element shall be ignored` / `CT_TblOverlap`；全库 `tblOverlap` 2 均为顺序清单语境）

- **★默认值是“允许”，不是“禁止”**：`If this element is omitted on a given table, then this table shall allow other tables to overlap when displayed` → 解析时“没写＝会叠”，不能当“不会叠”；两张表压在一起是合法输出。
- **★它是三态里的一态，且被浮动性门控**：`If the parent table is not floating via the tblpPr element … then this element shall be ignored` → 非浮动表上写这个值等于没写（可与 r1378B-1 的“存在即浮动”串起来判）。
- **★关掉重叠会让坐标漂移**：`the tables shall be adjusted as needed to prevent them from overlapping … by adjusting the floating table properties as needed` → Word 会**改浮动属性**避免叠压，所以文档里存的 `tblpX/tblpY` 是“结果”不是“作者意图”；拿坐标做版式对比必须先确认 `tblOverlap` 状态。
- **提升层**：工具（版式比对）/ 可复用 Skill（“同一份文档两次导出坐标不一致”归因）。触发词：tblOverlap、overlap、floating table properties、no adjustment。
## r1378B-3 · `w:tblInd` 只认 `dxa`、只在 `jc=left` 时生效，省略则继承表样式、样式也没有才为 0（来源：Microsoft Learn《Table Indent from Leading Margin》`wordprocessing.tableindentation` 200 / 136,344 B，2026-12-16 r1378B 实拉；逐串命中 `tblInd (Table Indent from Leading Margin)` / `added before the leading edge of the current table in the document (the left edge in a left-to-right table, and the right edge in a right-to-left table)` / `Any width value of type pct or auto for this element shall be ignored` / `the table shall inherit the table indentation from the associated table style` / `If table indentation is never specified in the style hierarchy, no indentation shall be added` / `If the resulting justification on any table row is not left after applying the value of the jc element from the three levels of this property` / `then this property shall be ignored` / `common table measurement definition in §17.4.88`；全库 `tblInd` 2 均为顺序清单语境）

- **★缩进贴的是“前缘”，不是“左边”**：`the left edge in a left-to-right table, and the right edge in a right-to-left table` → 从 RTL 文档抽 `tblInd` 当左缩进会整体错位；判 `bidiVisual`/`rtl` 再定方向。
- **★`pct` 与 `auto` 被直接丢弃**：`Any width value of type pct or auto for this element shall be ignored` → 只有 `dxa`（twip）算数；解析到百分比就当 0 处理，别去折算。
- **★生效有前置条件且缺省要沿样式链找**：`If the resulting justification on any table row is not left … then this property shall be ignored`（表被居中/右对齐时缩进无效）；省略时先查表样式，样式链里也没有才 `no indentation shall be added` → “缩进不生效”的排查顺序是 jc → 样式 → 值本身。
- **提升层**：工具（缩进还原）/ 可复用 Skill（“表格明明设了缩进却没动”归因）。触发词：tblInd、leading edge、pct ignored、jc left、style hierarchy。

## r1378C-1 · `w:tblCellSpacing` 是**行级**单元格间距：算上边框宽、加在文字边距之内、不撑宽整表（来源：Microsoft Learn《Table Row Cell Spacing》`wordprocessing.tablecellspacing` 200 / 140,363 B，2026-12-16 r1378C 实拉；逐串命中 `tblCellSpacing (Table Row Cell Spacing)` / `the spacing between adjacent cells and the edges of the table` / `for all cells in the parent row` / `the minimum amount of space which shall be left between all cells in the table including the width of the table borders in the calculation` / `row-level cell spacing shall be added inside of the text margins` / `Row-level cell spacing shall not increase the width of the overall table` / `Any width value of type pct or auto for this element shall be ignored` / `shall inherit the cell spacing from the associated table level prope` / `Parent Elements trPr`；全库 `tblCellSpacing` 3 均为 `tblPr` 子元素顺序语境）

- **★挂点是行不是表**：`Parent Elements trPr`，作用域写死 `for all cells in the parent row` → 同一个 `tbl` 里各行可以有不同间距；按表级解析会丢掉“这张表逐行变宽”的现象。
- **★间距把边框宽度吃进去，且不撑表宽**：`including the width of the table borders in the calculation`、`added inside of the text margins`、`shall not increase the width of the overall table` → 加间距后表总宽不变，单元格内容区变窄；还原列宽时必须先扣间距再分列。
- **★`pct`/`auto` 同样被丢弃、缺省沿表级继承**：`Any width value of type pct or auto for this element shall be ignored`，省略则 `inherit the cell spacing from the associated table level` → 只有 `dxa` 算数（同 r1378B-3 的度量口径）。
- **提升层**：工具（列宽还原）/ 可复用 Skill（“表格总宽对不上/单元格内容被挤窄”归因）。触发词：tblCellSpacing、row-level、inside text margins、not increase table width。
## r1378C-2 · `w:tblLook` 是**表样式条件格式的开关组**：默认开行/列带状、关闭首末行与首末列，且只挂在 `tblPrEx` 上（来源：Microsoft Learn《Table Style Conditional Formatting Settings Exception》`wordprocessing.tablelook` 200 / 141,012 B，2026-12-16 r1378C 实拉；逐串命中 `tblLook (Table Style Conditional Formatting Settings Exception)` / `the components of the conditional formatting of the referenced table style` / `A table style can specify up to six different optional conditional formats` / `The default setting is to apply the row and column banding formatting, but not the first row, last row, first column, or last column formatting` / `firstColumn (First Column)` / `firstRow (First Row)` / `lastColumn` / `lastRow` / `ST_OnOff` / `Parent Elements tblPrEx`；全库 `tblLook` 0）

- **★默认值是“开带状、关首末”**：`The default setting is to apply the row and column banding formatting, but not the first row, last row, first column, or last column formatting` → 一份“首行该加粗却没加粗”的文档，很可能只是 `tblLook@firstRow` 未开，不是样式缺失。
- **★六个条件格式是“可开可关”的位，不是六个样式**：`up to six different optional conditional formats`，属性全为 `ST_OnOff`（`firstRow`/`lastRow`/`firstColumn`/`lastColumn`/`noHBand`/`noVBand`）→ 解析表观样式要“样式定义 × 这六个开关”双读。
- **★它不在 `tblPr` 里**：`Parent Elements tblPrEx` → 只能出现在“表格级属性例外”上（配合 r1378C-3）；在 `tblPr` 下找不到它是正常的，不是文档坏了。
- **提升层**：工具（表样式还原）/ 可复用 Skill（“表头没加粗/隔行底色丢了”归因）。触发词：tblLook、conditional formatting、banding、firstRow、ST_OnOff、tblPrEx。
## r1378C-3 · `w:tblPrEx` 是**行级的整表属性替换**：合并两张表后，第二张表的外观靠它保住；`tblPr` 里找不到的属性要来这里找（来源：Microsoft Learn《Table-Level Property Exceptions》`wordprocessing.tablepropertyexceptions` 200 / 149,916 B，2026-12-16 r1378C 实拉；逐串命中 `tblPrEx (Table-Level Property Exceptions)` / `shall be applied to the contents of this row in place of the table properties specified in the tblPr element` / `typically used in cases involving legacy documents, as well as cases where two existing independent tables are merged (in order to prevent the look of the second table from being superseded by the first table)` / `Parent Elements tr` / `jc (Table Alignment Exception)` / `shd (Table Shading Exception)` / `tblBorders (Table Borders Exceptions)` / `tblCellMar (Table Cell Margin Exceptions)`；全库 `tblPrEx` 3 均为顺序/名称提及，无替换语义）

- **★语义是“替换”不是“叠加”**：`in place of the table properties specified in the tblPr element` → 该行用例外里的属性取代表级属性；解析时“行属性未生效”要先判是否被 `tblEx` 覆盖。
- **★它是“两张表被合并”的痕迹**：`two existing independent tables are merged (in order to prevent the look of the second table from being superseded by the first table)` → 一份文档里出现 `tblPrEx`，通常意味着**视觉上两张表、结构上一张表**；抽取要按 `tblPrEx` 分段，否则会把两张表当成一张表输出。
- **★可替换的子元素是有名单的**：`jc / shd / tblBorders / tblCellMar / …`（含 `tblLook`，见 r1378C-2）→ 只在这个名单内的属性支持行级例外；名单外的属性仍归 `tblPr`。
- **提升层**：工具（多表分段抽取）/ 工作流（合并表还原为两张）/ 可复用 Skill（“文档里两张表被合并成一张”归因）。触发词：tblPrEx、property exceptions、in place of、merged tables、tblBorders exception。
## r1379A-1 · `w:gridBefore` 是“本行起点不贴第一列”：行可以少几格，但列总数不变（来源：Microsoft Learn《Grid Columns Before First Cell》`wordprocessing.gridbefore` 200 / 133,778 B，2026-12-16 r1379A 实拉；逐串命中 `gridBefore (Grid Columns Before First Cell)` / `the number of grid columns in the parent table's table grid` / `which must be skipped before the contents of this table row (its table cells) are added to the parent table` / `tables whose leading edge (left for left-to-right tables, right for right-to-left tables) does not start at the first grid column` / `If this element is omitted, then its value shall be assumed to be zero grid units` / `If this element's value is larger than the size of the table grid, then the value shall be ignored and the first cell in the row can span the full table grid` / `Parent Elements trPr`；全库 `gridBefore` 0）

- **★行首留白由行声明，不由空格子表达**：`must be skipped before the contents of this table row` → 某行左侧空出一块，是 `trPr` 里的计数，`tc` 根本没写。按“tc 数推列号”的解析器会把该行所有内容整体左移 N 列。
- **★它是 `trPr`（行级）不是 `tcPr`（格级）**：`Parent Elements trPr` → 想给“这一行少几格”做修正，写进 `trPr`；写进 `tcPr` Word 会忽略。
- **★越界值不是报错而是整条忽略**：`larger than the size of the table grid … shall be ignored and the first cell in the row can span the full table grid` → 见到超界 `gridBefore`，正确推断是该行首格吃掉整个网格宽，而不是“表坏了”。
- **★左右方向相反**：`left for left-to-right tables, right for right-to-left tables` → RTL 文档里这块留白在右侧，按左对齐硬读会把行内容错位到另一边。
- **提升层**：工具（行列号还原）/ 可复用 Skill（“表格某行内容左移一列”归因）。触发词：gridBefore、trPr、行首跳过、RTL 表、列号错位。

## r1379A-2 · `w:gridAfter` 是行尾退出网格：与行内剩余空间冲突就整条忽略（来源：Microsoft Learn《Grid Columns After Last Cell》`wordprocessing.gridafter` 200 / 133,484 B，2026-12-16 r1379A 实拉；逐串命中 `gridAfter (Grid Columns After Last Cell)` / `which shall be left after the last cell in the table row` / `If this element conflicts with the remaining size of the document grid after all table cells in this row have been added to the grid, then it shall be ignored` / `If this element is not specified, then its value shall be assumed to be zero grid units` / `Parent Elements trPr`；全库 `gridAfter` 0）

- **★`gridBefore` + `gridAfter` + `gridSpan` 三者相加必须回到 `gridCol` 数**：`shall be left after the last cell` → 一行的占用 = 前跳 + Σ(各 tc 的 span) + 后留。哪一项缺记，整行就少算列。
- **★冲突时“晚到者”被丢**：`conflicts with the remaining size of the document grid after all table cells in this row have been added to the grid, then it shall be ignored` → 先算格子、再放 `gridAfter`；所以“行尾空格宽度对不上”优先怀疑 `gridAfter` 被忽略，而不是列宽算错。
- **★它不撑表：只是让该行提前收尾**：与 r1378C-1（`tblCellSpacing` 不撑宽整表）同一类“行级声明只影响本行”，别把 `gridAfter` 当“加宽最后一格”。
- **提升层**：工具（行占用校验）/ 工作流（表格结构一致性检查：每行前跳+span+后留 == 列数）。触发词：gridAfter、行尾空列、gridCol 对不上、结构校验。

## r1379A-3 · 带状底色是“每 N 行”不是“隔行”：`w:tblStyleRowBandSize` 定义带宽，且它属于表样式、不在表里（来源：Microsoft Learn《Number of Rows in Row Band》`wordprocessing.tablestylerowbandsize` 200 / 134,400 B，2026-12-16 r1379A 实拉；逐串命中 `tblStyleRowBandSize (Number of Rows in Row Band)` / `specifies the number of rows which shall comprise each a table style row band for this table style` / `allowing row band formatting to be applied to groups of rows (rather than just single alternating rows)` / `If this element is omitted, then the default number of rows in a single row band shall be assumed to be 1` / `band1Horiz row banding conditional formatting must be applied to row 1 through 3, 7 through 9` / `w:tblStyleRowBandSize w:val="3"` / `Parent Elements tblPr`；全库 `RowBandSize` / `band1Horiz` 均 0）

- **★“隔行变色”只是 N=1 的默认情形**：`applied to groups of rows (rather than just single alternating rows)` → 看到 3 行同色再 3 行另一色，不是手工涂色，是 `w:val="3"` 的带状色。
- **★它在表样式的 `w:tblPr` 里，不在文档表格的 `w:tblPr` 里**：示例外壳是 `<w:style w:type="table" …>` → 想改带宽要改样式定义（或该表的 `tblPrEx`），直接给表格加这个元素不生效。
- **★省略即 1，不需要显式写**：`default … shall be assumed to be 1` → 解析器读不到该元素时按 1 处理，别把“缺失”当“无带状”。
- **★该页 ISO 正文有一处行/列串台**：示例句写 `the width of each row band must be 3 columns`（应为 rows）→ 引用这条时以属性名与后半句 `row 1 through 3, 7 through 9` 为准，别照抄“columns”。
- **★与 `tblLook` 配对读**：`tblLook`（r1378C-2）管“带状开不开”，`RowBandSize` 管“带多宽”，两者都缺一就读不出表观底色。
- **提升层**：工具（表观样式还原）/ 可复用 Skill（“隔行底色错位/丢失”归因）。触发词：tblStyleRowBandSize、row band、band1Horiz、隔行变色、带状宽度。
## r1379B-1 · 单元格边框冲突是“三步裁决”而不是“谁后写谁赢”：空格距才裁决、`nil/none` 让位、格边框压表边框（来源：Microsoft Learn《Table Cell Borders》`wordprocessing.tablecellborders` 200 / 152,189 B，2026-12-16 r1379B 实拉；逐串命中 `tcBorders (Table Cell Borders)` / `using the eight border types defined by its child elements` / `If the cell spacing for any row is non-zero` / `then there is never a border conflict` / `all table, table-level exception, and table cell borders shall be displayed` / `If the cell spacing is zero, then there can be a conflict between two adjacent cell borders` / `If either conflicting table cell border is nil or none (no border), then the opposing border shall be displayed` / `If a cell border conflicts with a table border, the cell border always wins`；全库 `border conflict` / `nil or none` / `cell border always wins` 均 0）

- **★第一步就分流：有间距＝没有冲突**：`If the cell spacing for any row is non-zero … then there is never a border conflict` → 表上只要 `tblCellSpacing` 非零（r1378C-1），两条边框并存显示，所有“哪条边框盖住哪条”的推理都不适用。→ 判据：**调边框合并前先看有没有 `tblCellSpacing`**，有就先关掉它再谈冲突。
- **★无边框是“让位”不是“胜出”**：`If either conflicting table cell border is nil or none (no border), then the opposing border shall be displayed` → `nil`/`none` 在裁决里等于零票，另一条直接显示；把 `none` 当“把边框擦掉”是反的。
- **★层级胜负是固定的：格压表**：`If a cell border conflicts with a table border, the cell border always wins` → 单元格级永远大于表级（也大于 `tblPrEx` 级），不存在“后写覆盖”。想改一条边，改在真正生效的那一层才有效。
- **提升层**：工具（边框渲染还原）/ 可复用 Skill（“某条边框不显示/多出一条”归因）。触发词：tcBorders、border conflict、nil、none、tblCellSpacing、格边框压表边框。

## r1379B-2 · 同层边框按“线型编号”比大小、同权重再按固定优先级、还平才比亮度（来源：Microsoft Learn《Table Cell Borders》`wordprocessing.tablecellborders` 同一 ISO 段，2026-12-16 r1379B 实拉；逐串命中 `Each border shall then be assigned a weight using the following formula` / `The border number shall be determined by this list` / `If the borders have an equal weight, than the higher of the two on this precedence list shall win` / `If the borders have an identical brightness value above, then they are functionally identical` / `the first border in reading order should be displayed`；全库 0）

- **★线型有内置权重序，不是视觉粗细**：ISO 给了一张 `single … inset` 的编号表（1→25 递增；`single=1`、`thick=2`、`double=3`、`dotted=4`、`dashed=5` … `inset=25`），**编号大的胜**。→ 判据：`dashed` 打不过 `dotted`，尽管看上去虚线更明显；别按“看起来更粗”猜。（清单只作实例，不要背表：记住“编号越大越优先 + 同号再走优先级表”这两条规则即可。）
- **★同权重走第二张表（与编号表顺序不同）**：`the higher of the two on this precedence list shall win` → 第二层是独立的有序列表，顺序与权重编号表并不一一对应，两张表不能互相代入。
- **★还平就比亮度，全程相同则按阅读顺序取先出现的**：`The color with the smaller brightness value shall win` → 最后兜底是 `the first border in reading order should be displayed`，即结果依赖“谁在前”，属于**顺序敏感的渲染结果**——抽取时不能假定“同一份表格边框必一致”。
- **★所以“同一张表边框不一致”是合法输出**：三层裁决（权重→优先级→亮度/顺序）会挑出一条，另一条被丢弃；看到半条粗线半条细线，先按这三级解释，别急着判文档损坏。
- **提升层**：工具（边框样式还原）/ 可复用 Skill（“边框粗细不一致”归因）。触发词：border weight、precedence list、brightness、reading order、边框不一致。

## r1379B-3 · 修订态下的纵向合并另有独立元素 `w:cellMerge`：它是“改过”的记录，不是当前状态（来源：Microsoft Learn《Vertically Merged/Split Table Cells》`wordprocessing.cellmerge` 200 / 135,015 B，2026-12-16 r1379B 实拉；逐串命中 `cellMerge (Vertically Merged/Split Table Cells)` / `the vertical merge state of the parent table cell has been modified while revisions were being tracked for the document` / `The vmerge and vmergeOrig attributes on this element specify the original and revised vertical merge states` / `w:cellMerge w:id="0" w:vMerge="cont"` / `CT_CellMergeTrackChange` / `Parent Elements tcPr`；全库 `cellMerge` 0）

- **★两套元素，两种语义**：静态合并是 `tcPr/w:vMerge`（r1364A-1 语境），修订记录是 `tcPr/w:cellMerge`（带 `w:id`）。→ 判据：**同一格里两个都出现＝“正在被改”，只按 `vMerge` 读会拿到旧状态**。
- **★`vMerge` 与 `vMergeOrig` 分别是“改后/改前”**：`specify the original and revised vertical merge states` → 读修订文档要三态（原文 / 修订 / 接受后），`vMergeOrig` 是回滚依据，不是当前值。
- **★它说明“这一格被合进来了”，不是“这一格是合并体”**：示例里被合并的下格写 `w:vMerge="cont"`、内容仍在 → 抽取时空格不等于空数据，内容藏在被并的下格里。
- **提升层**：工具（修订态表格抽取）/ 工作流（接受/拒绝修订的差异比对）。触发词：cellMerge、vMergeOrig、tracked changes、修订、纵向合并。
## r1379C-1 · 段落制表位是“逐层累加”而不是“上层覆盖下层”，悬挂缩进还会自动生成一个（来源：Microsoft Learn《Set of Custom Tab Stops》`wordprocessing.tabs` 200 / 136,880 B，2026-12-16 r1379C 实拉；逐串命中 `tabs (Set of Custom Tab Stops)` / `If this element is omitted on a given paragraph, its value is determined by the setting previously set at any level of the style hierarchy` / `this property is additive` / `tab stops at each level in the style hierarchy are added to each other to determine the full set of tab stops for the paragraph` / `A hanging indent specified via the hanging attribute on the ind element` / `shall also always implicitly create a custom tab stop at its location` / `w:tab w:val="left" w:pos="2160"`；全库 `tabStops` 0、`w:tabs` 0）

- **★制表位是最反直觉的一类属性**：多数段落属性是“就近优先、后写覆盖”，`tabs` 原文写的是 `additive` + `added to each other` → **样式链上每一层的制表位叠加成全集**，不是下层替换上层。→ 判据：**某段列布局里多出几个对齐点，先查它吃了样式层的制表位**，别怪段落自己写了什么。
- **★悬挂缩进会“凭空”加一个制表位**：`A hanging indent … shall also always implicitly create a custom tab stop at its location` → 段落没显式写 `tabs` 也可能有制表位；抽取段落版式时要先把 `ind@hanging` 折算进去。
- **★没写不是“无制表位”而是“沿用链上已有”**：`that previous setting remains unchanged` → 只在该层压根没声明时才是空集，读成“缺省即无”会漏掉整条链的制表位。
- **提升层**：工具（段落版式还原）/ 可复用 Skill（“制表位数量对不上”归因）。触发词：tabs、tab stop、additive、hanging indent、制表位。

## r1379C-2 · `w:spacing` 是“同名两义”：`rPr` 里那份是**字距**、按 1/20 点计价、可为负（来源：Microsoft Learn《Character Spacing Adjustment》`wordprocessing.spacing` 200 / 134,004 B，2026-12-16 r1379C 实拉；逐串命中 `spacing (Character Spacing Adjustment)` / `the amount of character pitch which shall be added or removed after each character in this run` / `has an effect equivalent to the additional character pitched added by a document grid applied to the contents of a run` / `w:spacing w:val="200"` / `the contents of this run appear as if they have 10 additional points of spacing added between them` / `Specifies a positive or negative measurement in twentieths of a point (equivalent to 1/1440th of an inch)` / `ST_SignedTwipsMeasure` / `Parent Elements rPr`；全库 `w:spacing` 2 处均为段落行距语境）

- **★同名不同义，先看父元素**：`Parent Elements rPr` → 这份 `spacing` 是**字距**（字符间加/减的空隙）；`pPr` 里那份才是行距（已见 r1128B 的 `line="276" lineRule="auto"` 1.15 倍）。→ 判据：**看到 `spacing` 先定位它在 `rPr` 还是 `pPr`**，判错就会把“字变稀”读成“行变高”。
- **★换算记一个数：200 拆 20 得 10**：`val="200"` → `10 additional points`（twinps 除以 20 是点）。示例 200→10pt，可反推公式，不用另找表。
- **★它允许负值，且是 SignedTwips**：`positive or negative measurement` / `ST_SignedTwipsMeasure` → 字距可以收紧（负值），不是只能加宽；按无符号解析会把负值当成巨大正数。
- **★它和文档网格是“等效替代”关系**：`equivalent to the additional character pitched added by a document grid` → 网格给的额外字距与 `rPr/spacing` 效果同类，两者同时存在时不要重复相加（衔接 r1370A-4 的 `snapToGrid`）。
- **提升层**：工具（字距/行距判读）/ 可复用 Skill（“字间距变稀/变紧”归因）。触发词：spacing、character pitch、SignedTwips、字距、rPr。

## r1379C-3 · 表格的题注与说明是“表级可访问性文本”：正文里看不见，抽取要专门收（来源：Microsoft Learn《Table Caption》《Table Description》`wordprocessing.tablecaption` 200 / 133,020 B 与 `wordprocessing.tabledescription` 200 / 133,240 B，2026-12-16 r1379C 实拉；逐串命中 `tblCaption (Table Caption)` / `This element specifies the caption for the table` / `w:tblCaption w:val="Here is the caption of the table"` / `tblDescription (Table Description)` / `This element specifies the description for the table` / `w:tblDescription w:val="Here is the description of the table"`；全库 `tblCaption` 0、`tblDescription` 0）

- **★它们是 `tblPr` 的成员，不在正文流里**：示例外壳是 `<w:tbl><w:tblPr>…` → 按“遍历 `w:p` 取文字”的抽取器永远拿不到它们；表格语义（这张表在说什么）会整块丢失。
- **★两个字段分工不同**：`caption` 是“标题”（人读的短名），`description` 是“说明”（长一点的解释）→ 做文档摘要时把 `caption` 当表名、`description` 当补充，别合并成一个字段覆盖。
- **★它们排在 `tblPr` 序列的尾部（2010+）**：与既有 `tblPr` 子元素顺序清单一致（`tblLook` 之后才是 2010 的 caption/description/prChange）→ 手写或重排 `tblPr` 时这两项必须放在末尾，否则 Word 报“内容有问题”。
- **★可访问性检查的抓手**：缺失即“表没有替代文本”，属可批量统计的合规缺口；给文档做无障碍体检时按“每张 `w:tbl` 是否有 `tblCaption`/`tblDescription`”计数。
- **提升层**：工具（表格语义抽取与无障碍体检）/ 工作流（文档交付前检查）。触发词：tblCaption、tblDescription、表题注、替代文本、可访问性。

## r1380A-1 · `w:kern` 不是开关而是“最小字号阈值”：小于阈值就不做字距调整（来源：Microsoft Learn《Font Kerning》`wordprocessing.kern` 200 / 133,400 B，2026-12-16 r1380A 实拉；逐串命中 `kern (Font Kerning)` / `The val attribute specifies the smallest font size which shall have its kerning automatically adjusted` / `If the font size in the sz element` / `then no font kerning shall be performed`；全库 `w:kern` 0、`字距调整` 0）

- **★val 是阈值，不是 true/false**：val＝“会被自动做字偶调整的最小字号”，单位半磅；`sz` 比它小就整段不 kern。官方示例：`kern val="28"`（14pt）配 `sz val="22"`（11pt）→ **不** kern，因为该设置只作用于 14pt 及以上；改成 `kern val="22"` 配 `sz val="22"` 就 kern（**小于等于**才算命中）。
- **★三态而非两态**：省略＝沿用样式链上一层的设置；链上从未出现＝不做字距调整。所以“文档里搜不到 `w:kern`”既不能判为关闭、也不能判为开启。
- **★与相邻两项互不替代**：`kern`＝字形对的自动收放（本项）、`rPr/w:spacing`＝人工字距（r1379C-2）、`rPr/w:w`＝字宽缩放（r1380A-3）。三者都能让一段字“变紧/变松”，混为一谈会把排版差异归错因。
- **★改字号会让生效性翻转**：批量把 11pt 提到 14pt，本来被阈值挡住的字距会突然生效 → 交付前改字号要连带复核 kern。
- **提升层**：工具（docx 字符级排版审计）/ 可复用 Skill（“改字号必查 kern”）。触发词：kern、字距、字偶、kerning、字号阈值。

## r1380A-2 · 上下标有两条路：`vertAlign`（枚举，渲染器缩小字号）与 `position`（显式半磅偏移，字号不变）——只扫一条必漏（来源：Microsoft Learn《Subscript/Superscript Text》`wordprocessing.verticaltextalignment` 200 / 133,813 B 与《Vertically Raised or Lowered Text》`wordprocessing.position` 200 / 133,510 B，2026-12-16 r1380A 实拉；`vertAlign (Subscript/Superscript Text)` / `position (Vertically Raised or Lowered Text)` / `without altering the font size of the contents` / `rendered in a smaller size above the default baseline`；全库 `w:position` 0、`提升与下降` 0）

- **★两条机制并列存在**：`vertAlign` 取枚举 `baseline|superscript|subscript`；`position` 取带符号半磅值，**正数抬高、负数降低**，`val="24"`＝抬高 12pt。同一份文档里两者可同时出现。
- **★官方对 vertAlign 的表述自带张力**：一边说“不改变字号”，一边说“以更小的字号渲染在上方” → 实际实现是**缩小＋上移**；而 `position` 只移动基线、字形尺寸原样。判“这是上标还是只是抬高”要靠元素名，不能靠视觉。
- **★抽取必扫两处**：脚注标记、单位（m²、cm³）、化学式常被 `position` 表示；只按 `vertAlign` 检索会整类漏掉。检测脚本同时读 `rPr/vertAlign/@val` 与 `rPr/position/@val`。
- **★转成纯文本时差别会丢**：两种写法落地成一行字符后无法还原 → 需要保留上下标语义时，转换前先打标记（如上标用 `^` 包一层）。
- **提升层**：工具（脚注/单位/化学式识别）/ 工作流（文档还原校验）。触发词：vertAlign、position、上标、下标、基线偏移。

## r1380A-3 · `w:w`（字符缩放）改的是“字宽”，`spacing` 改的是“字距”；且文档页按类名建页，按元素名搜不到（来源：Microsoft Learn《Expanded/Compressed Text》`wordprocessing.characterscale` 200 / 133,504 B，2026-12-16 r1380A 实拉；`w (Expanded/Compressed Text)` / `as opposed to the spacing element` / `adding additional character pitch but not changing the width of the actual characters` / `100% of its normal width`；全库 `characterscale` 0、`字符缩放` 0）

- **★官方把两者写在同一句里做对照**：`w` 是“拉伸或压缩每个字符本身”，`spacing` 是“靠增加字符间距来扩缩、但**不改变字符在行上的实际宽度**”。视觉上都像“变宽”，一个是字形被横向拉伸，一个只是多留白。
- **★取值与缺省**：val 是百分比整数（`<w:w w:val="200"/>`＝200%），省略且链上从未设置＝100% 正常宽度。
- **★页面检索的坑：按类名建页，不按元素名**。`w:w` 的文档页在 `documentformat.openxml.wordprocessing.characterscale`（类名 `CharacterScale`）；拿元素名 `w` 去拼 URL 一定 404。本轮实测同样 404 的还有 `sectprchange` / `symbolem` / `proofingerror` —— 404 大概率是“页面名不对”，不要据此判“没有这个能力”。
- **★比对两份稿的“字变宽”**：先判是字形缩放（`w`）还是间距（`spacing`）还是字距（`kern`，r1380A-1），三者结论完全不同（前者影响行内字宽、后两者影响占位）。
- **提升层**：工具（字符级排版差异比对）/ 可复用 Skill（判“变宽”先分字形与间距）。触发词：w:w、字符缩放、膨胀字、CharacterScale、字宽。

## r1380B-1 · 文本框不是“一段一个框”：相邻段属性全同才同框，锚定基准是其后第一个普通段（来源：Microsoft Learn《Text Frame Properties》`wordprocessing.frameproperties` 200 / 140,553 B，2026-12-16 r1380B 实拉；逐串命中 `framePr (Text Frame Properties)` / `specified simply by the presence of the framePr element` / `If the set of attribute values specified on two adjacent paragraphs is identical` / `are different text frames because of the differing h value` / `relative to the next paragraphs in the document which is itself not part of a text frame`；全库 `framePr` 0）

- **★在场即入框**：段落 `pPr` 里出现 `framePr` ＝ 该段属于某个文本框；元素缺席＝不属于任何文本框。没有“框容器元素”可找，别去搜一个不存在的 `w:textbox`。
- **★成框判据是“属性值集合完全相同”，不是相邻**：相邻两段属性全同＝同一个框；只要有一个属性不同就**拆成两个框**——官方示例两段只差 `w:h` 的 811 与 810，就被判为两个不同文本框。还原“一个框里的多段文字”要按属性指纹聚类，不能按“挨着就算一个”。
- **★锚定基准是“其后第一个非框段落”**：框的位置相对该普通段落计算 → 那个普通段被删或挪走，整个框会跳位。改稿时先确认框后面有没有“锚段”。
- **★抽取顺序陷阱**：`framePr` 段落仍在正文流里，但视觉上被搬到独立区域 → 按 XML 顺序读会插在错误的上下文中间；要还原版面就按 `w:x`/`w:hAnchor`/`w:vAnchor` 重算，别按阅读顺序当正文。
- **★首字下沉共用同一个元素**：`CT_FramePr` 还带 `w:dropCap`（下沉/悬挂首字）→ 首字下沉不是“正文首字”，抽取时会被当成正常字符拼进正文。
- **提升层**：工具（版面还原与正文净出）/ 工作流（改稿前查锚段）。触发词：framePr、文本框、首字下沉、版面还原。

## r1380B-2 · `textDirection` 同名两宿主（段落 `pPr` / 单元格 `tcPr`），竖排文字的字符流方向要按流向重排（来源：Microsoft Learn《Paragraph Text Flow Direction》《Table Cell Text Flow Direction》同页 `wordprocessing.textdirection` 200 / 135,672 B，2026-12-16 r1380B 实拉；`textDirection (Paragraph Text Flow Direction)` / `textDirection (Table Cell Text Flow Direction)` / `inherit the text flow settings from the parent section` / `btLr`；全库 `textFlow` 0、`btLr` 0）

- **★一个页面装了两个同名元素**：挂 `pPr` 的管段落文字流向，挂 `tcPr` 的管单元格文字流向；取值如 `btLr`（从下到上、从左到右）。此前按 `tablecelltextdirection` 取页 404，但该页两义俱全 → **404 只说明页面名不对，不说明元素不存在**（与 r1380A-3 同一现象）。
- **★省略是三级回退**：先看样式链上有没有、没有则段落**继承父节（section）**的流向设置。所以“段落没写 `textDirection`”也未必是横排。
- **★中文报表的竖排表头**：单元格竖排后字符流是自下而上；直接按 XML 文本转横排会得到“字都对、顺序倒”的结果 → 转置前先读流向，按流向重排字符。
- **★判据是“宿主”不是“元素名”**：和 r1379C-2 的 `spacing` 一样，同名元素要凭父元素分辨语义；见到 `textDirection` 先确认它挂在 `pPr` 还是 `tcPr`。
- **提升层**：工具（竖排表头/竖排标题还原）/ 工作流（中文版式文档抽取）。触发词：textDirection、textFlow、btLr、竖排、文字流向。

## r1380B-3 · custom XML 的空元素会“显示”占位文字：抽到的是提示语不是数据（来源：Microsoft Learn《Custom XML Element Placeholder Text》`wordprocessing.customxmlplaceholder` 200 / 134,649 B，2026-12-16 r1380B 实拉；逐串命中 `placeholder (Custom XML Element Placeholder Text)` / `when the contents of this custom XML markup are empty` / `If this custom XML element does contain run content, then this text shall not be displayed` / `[Fill in your name]`；全库 `customXmlPr` 0）

- **★触发条件是“没有 run”**：`customXmlPr/w:placeholder/@val` 只有在被包裹的 custom XML 元素里**一个 run 都没有**时才显示；有 run 内容就不显示。
- **★抽取要先判空再看文字**：读到 customXml 里的字符串时，先检查其下有没有 `w:r`；没有就往“这是占位提示”处理，否则会把 `[Fill in your name]` 这类模板提示当真实值入库。
- **★和内容控件的占位是两套机制**：`sdt` 用 `sdtPr` 里的 `showingPlcHdr` 标志位；custom XML 用独立的 `placeholder` 元素。两条都要排除，只堵一条仍会漏。
- **★反向用法（交付前自查）**：给别人填的模板，占位语应放在这两处；如果占位语写成普通正文字符串，就既查不到也删不净 → 模板体检时统计“占位文字是否走了正规通道”。
- **提升层**：工具（抽取防伪数据）/ 可复用 Skill（空值判定先看有无 run）。触发词：customXml、placeholder、占位文字、showingPlcHdr、模板空值。

## r1380C-1 · 中文强调有三条视觉路线：着重号（`w:em`）不是下划线、不是高亮——只认粗斜体就会漏掉整类强调（来源：Microsoft Learn《Emphasis Mark》`wordprocessing.emphasis` 200 / 133,026 B，2026-12-16 r1380C 实拉；逐串命中 `em (Emphasis Mark)` / `an additional character that is rendered above or below the main character glyph` / `displayed for each non-space character in this run` / `w:em w:val="dot"`；全库 `w:em` 0、`着重号` 0、`emphasis mark` 0）

- **★它是“额外字符”不是线条**：着重号在**每个非空格字符**上方或下方叠印一个附加字符（`val="dot"` 即每字下方一点），空格不加。所以它既不是 `w:u` 的下划线，也不是 `w:highlight` 的底色。
- **★中文文档的强调路线共三条**：加粗/斜体（字形）、下划线（线条）、着重号（附加字）＋高亮（底色，r1380C-2）→ 抽取“哪句话被强调过”时只扫 `b`/`i` 会漏掉中文稿里最常见的着重号。
- **★它是字符级属性，必须挂在 `rPr` 上**：示例外壳 `<w:r><w:rPr><w:em w:val="dot"/>`；想标“整段强调”要逐 run 标，段落级没有对应开关。
- **★页面名仍按类名**：`w:em` 的页在 `wordprocessing.emphasis`（类 `Emphasis`），按元素名 `em` 搜不到（第三次命中“类名建页”规律，见 r1380A-3 / r1380B-2）。
- **提升层**：工具（强调语义抽取与改稿比对）/ 可复用 Skill（“找强调”三条路线一起扫）。触发词：w:em、着重号、强调标记、emphasis、dot。

## r1380C-2 · `w:highlight` 会**压过** `w:shd` 底纹：屏幕上看到的颜色未必是底纹设的，改色要两处一起清（来源：Microsoft Learn《Text Highlighting》`wordprocessing.highlight` 200 / 133,340 B，2026-12-16 r1380C 实拉；逐串命中 `highlight (Text Highlighting)` / `the background shading shall be superseded by the highlighting color` / `w:highlight w:val="yellow"` / `w:shd w:themeFill="accent2"` / `the highlighting supersedes the shading`；全库 `w:highlight` 0）

- **★优先级写死在规范里**：同一 run 同时有 `shd`（底纹）与 `highlight`（高亮）时，**显示的是高亮色，底纹被取代**。官方示例：`highlight val="yellow"` ＋ `shd themeFill="accent2"` → 屏幕上是黄底。
- **★所以“读颜色”只读 `shd` 会读错**：抽取或比对批注底色时先看有无 `highlight`，有就以它为准；`shd` 只在对没有高亮的 run 生效。
- **★两者的取值空间不同**：`highlight` 是**固定命名色枚举**（yellow/green/cyan…，不能自定义 RGB、不能主题色）；`shd` 才吃 `color`/`themeFill`/`pattern`。想要“品牌色高亮”只能用底纹，用了高亮就只能从 16 个名字里挑。
- **★改版实操**：要把黄底改成品牌底色，必须**删 `highlight` 再设 `shd`**；只加 `shd` 不改观感（被压住），只删 `shd` 会让底色失踪（高亮还在）。
- **提升层**：工具（底色归属判定）/ 工作流（改配色两步走）。触发词：highlight、高亮、底纹、shd、supersede。

## r1380C-3 · `w:noProof` 是“别报错”不是“没错”：错字检查会在这里整段假阴性（来源：Microsoft Learn《Do Not Check Spelling or Grammar》`wordprocessing.noproof` 200 / 133,507 B，2026-12-16 r1380C 实拉；逐串命中 `noProof (Do Not Check Spelling or Grammar)` / `shall not report any errors when the document is scanned for spelling and grammar` / `suppressing the results` / `w:noProof w:val="true"`；全库 `w:noProof` 0）

- **★语义是“不报错”，实现自由**：规范明确写“抽查还是仅压制结果”由实现自定 → 你在文档里看不到红线，可能只是**结果被压制**，字仍然是错的。
- **★三级状态同前**：省略＝沿样式链；链上从未出现＝正常检查。所以“某段从没红过”要查它或它所在样式有没有 `noProof`。
- **★对校对流程的直接影响**：拿“Word 有没有报红”当错字验收指标，会被 `noProof` 段落整段骗过去（代码片段、术语表、外语引文常被这样设）。自建检查要么忽略 `noProof` 直接跑文本校验，要么在报告里标注“此段不参与”。
- **★反向红线（合规）**：交付前用 `noProof` 把红线藏起来是掩盖不是修正 → 只允许用在代码/公式/专名段，且要在交付说明里写明哪些段未参与拼写校验。
- **提升层**：工具（校对假阴性排查）/ 可复用 Skill（“没报错≠没错”）。触发词：noProof、拼写检查、语法检查、假阴性、压制结果。

## r1381A-1 · 书签是“id 配对的区间”，不是名字标签：按 name 去认位置必然错（来源：Microsoft Learn《Bookmark Start》`wordprocessing.bookmarkstart` 200 / 136,391 B 与《Bookmark End》`wordprocessing.bookmarkend` 200 / 135,749 B，2026-12-16 r1381A 实拉；逐串命中 `matched with the appropriately paired end marker by matching the value of the id attribute` / `If no bookmarkEnd element exists subsequent to this element in document order with a matching id attribute value, then the document is non-conformant` / `w:bookmarkStart w:id="0" w:name="testing123"` / `w:bookmarkEnd w:id="0"`；全库 `bookmarkStart` 1 / `w:colFirst` 0）

- **★配对键是 `w:id`，`w:name` 只是显示名**：起点与终点各自带 id，靠 id 相等配对；`name` 不参与配对，重名与否不影响区间判定。
- **★区间是 DOM 序的，可跨段落**：官方例子起于第一段中部、止于第二段中部 → 抽取“这段属于哪个书签”必须按 XML 顺序扫开闭标记，按段落或单元格边界归并都会截断。
- **★孤立标记＝不合规文档**：只有 start 而没有其后同 id 的 end（或只有 end 而没有其前同 id 的 start）时文档不合规 → 遇到这种文件先报“书签结构损坏”，不要静默把区间当成整段。
- **★对抽取的实际影响**：`w:bookmarkStart`/`End` 是零宽标记，不产出任何文字；把它们当 run 处理会在正文里插入空字符或把标记本身输出。
- **提升层**：工具（书签区间解析）/ 可复用 Skill（DOM 序配对判据）。触发词：bookmarkStart、bookmarkEnd、书签、id 配对、交叉引用锚点。

## r1381A-2 · 表内书签能“只覆盖一列”：区间不是矩形，`colFirst`/`colLast` 才是裁剪依据（来源：Microsoft Learn《Bookmark Start》`wordprocessing.bookmarkstart` 200 / 136,391 B，2026-12-16 r1381A 实拉；逐串命中 `If a bookmark begins and ends within a single table, it is possible for that bookmark to cover discontiguous parts of that table which are logically related` / `a single column in a table` / `colFirst and colLast attributes on this element` / `Represents the following attribute in the schema: w:colFirst`；全库 `w:colFirst` 0）

- **★一个书签可以覆盖表中“不连续的若干段”**：官方明确把“单独一列”列为合法用法 → 只按起止位置取连续区间会多拿相邻列的字。
- **★裁剪依据是 `w:colFirst`/`w:colLast`**：这两个属性限定该标记涉及的列范围，是表格内书签的正确边界。
- **★判据**：从表格里抽“书签覆盖的数据”时，先看 start/end 是否落在 `tc` 内，再看 colFirst/colLast；缺一就退化为“按 DOM 连续区间”，须在交付说明里点明可能多含列。
- **提升层**：工具（表格内区间裁剪）/ 工作流（表格抽取边界核验）。触发词：colFirst、colLast、表内书签、不连续区域。

## r1381A-3 · 超链接有两个目标字段：`r:id` 指外部、`w:anchor` 指本文书签，只读一个必漏（来源：Microsoft Learn《Hyperlink》`wordprocessing.hyperlink` 200 / 181,473 B，2026-12-16 r1381A 实拉；逐串命中 `whose target is specified by the relationship with an Id attribute value of rId10` / `Anchor` · `Hyperlink Anchor` · `Represents the following attribute in the schema: w:anchor`；全库 `w:anchor` 1 / `r:id` 22）

- **★两个目标通道**：`r:id` 指向包内关系（rels）里的外部 URL/文件；`w:anchor` 指向本文档里的书签名（内部跳转）。同一元素可能只用其中一个。
- **★抽取超链接必须先解 rels**：只读 `w:hyperlink` 会得到“Click here”这种人话，拿不到 URL；只读 `r:id` 而文档里没有对应 rels 条目时，该 id 悬空。
- **★显示文本在子 run 里，可能被拆成多段**：子 run 拼起来才是完整显示文本；书签标记可能夹在中间（见 r1381A-1）。
- **★判据**：做“链接清单”时输出三元组（显示文本 / r:id 解出的目标 / anchor 指向的书签名），外部与内部分开；只给 URL 会把内部跳转全标成空。
- **提升层**：工具（超链接双通道解析）/ 可复用 Skill（链接清单三元组）。触发词：hyperlink、r:id、w:anchor、内部跳转、链接清单。

## r1381B-1 · `w:noBreakHyphen` 是真连字符：抽取丢掉它会把复合词拼成一个错词（来源：Microsoft Learn《Non Breaking Hyphen Character》`wordprocessing.nobreakhyphen` 200 / 133,583 B，2026-12-16 r1381B 实拉；逐串命中 `shall be placed at the current location in the run content` / `the equivalent of Unicode character 002D (the hyphen-minus)` / `it shall not be used as a line breaking character` / `display using the same glyph as the hyphen-minus character`；全库 `noBreakHyphen` 0）

- **★它是“字形等于连字符、但不许断行”的字符**：规范明写等价于 U+002D、同字形，唯一差别是不作换行点 → **文本层面它是真字符，必须保留为 `-`**。
- **★丢了它会改词**：`s-entence` 这种被强制保留的连字符一旦被抽取器跳过，读出就是 `sentence`——复合词、型号（`AB-12`）、负号表达全变样。
- **★与 `w:tab`/`w:br` 不同类**：那两个是排版分隔符，这个产出可读字符；把它们一并“清洗成空格”会把连字符变成词间隔。
- **★计数口径**：它占一个字位（显示即一个 `-`），统计字数时计入；交付“字数核对”前先确认抽取器没有静默吞掉它。
- **提升层**：工具（字符映射表）/ 可复用 Skill（不可见符分类纪律）。触发词：noBreakHyphen、不间断连字符、U+002D、复合词被吞。

## r1381B-2 · `w:softHyphen` 是零宽可选连字符：抽取必须丢弃，且不得计字数（来源：Microsoft Learn《Optional Hyphen Character》`wordprocessing.softhyphen` 200 / 133,595 B，2026-12-16 r1381B 实拉；逐串命中 `An optional hyphen is a character which can be used as a line breaking character` / `it shall have zero width` / `it shall display using the hyphen-minus character` / `mark locations where a word can optionally be hyphenated`；全库 `softHyphen` 0）

- **★平时是零宽、只在断行处显形**：规范两种态——未用于断行时 zero width，用于断行时才显示成 `-` → 屏幕上看到的连字符可能根本不在数据里。
- **★抽取正确处理是“直接删”**：保留它在文本里会得到 `hyph-` 形式的伪连字符；转成空格则把词拆开。**唯一正确动作是丢弃且不产生任何替代字符**。
- **★反面用法（生成端）**：要给长词做“可选断词”才写它；写了但没断行，外观与原文完全一致，肉眼查不出。
- **★判据**：抽取后做“ASCII 抽查”——若文本里出现不该有的 `-`（尤其词中、词尾），先怀疑 `softHyphen` 没被清；反向核对时把两者分别计数（noBreakHyphen 计入、softHyphen 不计）。
- **提升层**：工具（字符清洗）/ 工作流（抽取后 ASCII 抽查）。触发词：softHyphen、可选连字符、零宽、断词。

## r1381B-3 · `w:lastRenderedPageBreak` 是“上次保存时的分页位置”，不是真分页：拿它切页会错（来源：Microsoft Learn《Position of Last Calculated Page Break》`wordprocessing.lastrenderedpagebreak` 200 / 133,149 B，2026-12-16 r1381B 实拉；逐串命中 `delimited the end of a page when this document was last saved by an application which paginates its content` / `allow other applications (e.g. assistive software) to utilize this information` / `w:lastRenderedPageBreak` / `occurred between the word end and the word of`；全库 `lastRenderedPageBreak` 2）

- **★它是渲染快照，不是文档结构**：只在“上次保存它的应用做过排版”时存在，且只代表那次的版面。
- **★换字体/纸张/版本就失效**：正文字体、页边距、默认样式任一变化，真实分页就会移动，而标记不会跟着变 → 据此切页会把段落切到错的页。
- **★能干什么**：做“粗略页数估计”“定位大致页码”，或给辅助软件一个起点；不能当“这一页有哪些内容”的权威边界。
- **★与真分页的区别**：真分页靠 `w:br w:type="page"`、`pageBreakBefore`、节属性（`sectPr`）里的分页开关；这些是意图，`lastRenderedPageBreak` 是结果残留。
- **提升层**：工具（分页信号分级）/ 可复用 Skill（快照≠结构）。触发词：lastRenderedPageBreak、分页标记、页码估算、版面漂移。

## r1381C-1 · `w:vanish` 隐藏的是“显示”，不是数据：抽取要不要包含它是口径问题（来源：Microsoft Learn《Hidden Text》`wordprocessing.vanish` 200 / 133,367 B，2026-12-16 r1381C 实拉；逐串命中 `whether the contents of this run shall be hidden from display at display time` / `an application can have settings to force hidden text to be displayed` / `This formatting property is a toggle property` / `leave the formatting applied at previous level in the style hierarchy`；全库 `w:vanish` 0）

- **★文字仍在 XML 里，只是不显示**：`vanish` 是显示开关，被隐藏的 run 照样带 `w:t` → 任何“只取 `w:t`”的抽取都会把隐藏文字当正文抓进来。
- **★它还能被应用强制显示**：规范留了“强制显示隐藏文字”的应用设置 → 同一份文档在别人机器上可能是可见的；判断“这段到底该不该算正文”没有唯一答案。
- **★三级状态同前**：省略＝沿样式链；链上从未出现＝不隐藏。所以“某段被隐藏”可能来自它套用的字符样式而不是它自己。
- **★判据（口径先行）**：交付正文默认**排除** `vanish` 段并在说明写“已排除隐藏文字 N 段”；做比对/审计时反而要**包含**并标注来源，否则两版差异会被隐藏文字抹平。
- **提升层**：工具（可见性过滤）/ 可复用 Skill（隐藏≠不存在）。触发词：vanish、隐藏文字、显示开关、正文口径。

## r1381C-2 · `w:webHidden` 只影响网页视图：同一文档“网页版”和“打印版”正文可以不一样（来源：Microsoft Learn《Web Hidden Text》`wordprocessing.webhidden` 200 / 133,652 B，2026-12-16 r1381C 实拉；逐串命中 `when the document is being displayed in a web page view` / `this setting should not affect a normal paginated view of the document` / `w:webHidden`；全库 `webHidden` 0）

- **★作用域被规范写死**：只在 web page view 隐藏，**明确要求不影响分页视图** → 打印/PDF 导出时它照常出现。
- **★与 `vanish` 是两把钥匙**：`vanish` 管所有视图，`webHidden` 只管网页视图；同一段可能只带后者，于是“网页看不见、PDF 里却有”。
- **★抽取判据**：做网页渲染/HTML 转换时排除 `webHidden`；做 PDF/打印抽取时**不能排除**，否则两路结果不自洽。
- **★排查话术**：客户说“网页版没问题，导出的 PDF 多了一段”——先查 `webHidden`，不是模板错。
- **提升层**：工具（视图相关过滤）/ 工作流（多路导出一致性核对）。触发词：webHidden、网页视图、打印视图、导出不一致。

## r1381C-3 · `w:specVanish` 只对段落标记生效：拿它判“空段落”会判错（来源：Microsoft Learn《Paragraph Mark Is Always Hidden》`wordprocessing.specvanish` 200 / 134,147 B，2026-12-16 r1381C 实拉；逐串命中 `shall always behave as if it is hidden, even when hidden text is being displayed` / `This property shall only be used to specify that a paragraph mark shall never be used to break the end of a paragraph` / `If this element is applied to any other run, it can be ignored`；全库 `specVanish` 0）

- **★合法用途只有一个**：让**段落标记**永远不显示，用途是让段落样式能作用在“段中的一部分”而不出现多余空段（老式目录排版手法）。
- **★用在别的 run 上直接被忽略**：规范写明可忽略 → 在正文 run 上看到它不是“这段被隐藏”的信号，别据此过滤。
- **★对结构判定的影响**：段落标记被隐藏后段落依然存在、依然是独立段 → 用“可见段落标记”数段会少算；判空段要看段内有无 `w:t`/`w:drawing` 等内容，而不是看标记是否可见。
- **★与 `vanish` 的组合**：`specVanish` 是“永远隐藏”，`vanish` 是“按开关隐藏”；两者同时出现时前者压过后者。
- **提升层**：工具（段落结构判定）/ 可复用 Skill（标记可见性≠结构存在）。触发词：specVanish、段落标记、空段落判定、目录排版。

## r1467C-3 · 文档解析先修版面与表格联合重建，再谈 OCR 模型大小（来源：arXiv 2611.38018《OCRia-nano-1》，2026-12-20 实拉 abs 摘要）
- **★文档解析选型先看"联合版面+表格重建"这一层，而不是 OCR 模型大小**：OCRia-nano-1 只有 **8.1M** 参数、跑 CPU：原生 PDF 抽文字与几何，缺文本处才调 OCR，把空间特征喂给 LayoutNet 做**表格与版面联合重建**；在 ParseBench-2 得 **59.2**，对比 Indra **55.1**、Marker **52.5**（五个基准里赢四个），16 vCPU 上 **27.8 页/秒**，约为 LiteParse 默认 Tesseract 配置的 **2 倍**。
- **★消融结论直接决定花钱方向**：精度增益主要来自**版面与表格联合重建**，把 OCR 模型换更大只带来**有限**提升。→ 判据：解析质量差时先修版面/表格结构，再考虑换更大的识别模型。
- **边界**：这是 CPU 场景的对比（可比吞吐下），GPU 大模型路线不在此结论内；解析前仍要按文档类型跑真实样例，不能只看榜单分数。
- **提升层**：工具（解析器选型）/ 工作流（先结构后识别）。触发词：版面重建、表格重建、CPU 解析、ParseBench、页/秒、先结构后识别。

## r1475C-1 · 见 SKILL.md 同名节（正文未下沉，归档指针）

- 正文保留在 `SKILL.md` 同名小节；此处登记节号保持归档索引完整，腾行时整段下沉至此。

## r1481B-3 · 见 SKILL.md 同名节（正文未下沉，归档指针）

- 正文保留在 `SKILL.md` 同名小节；此处登记节号保持归档索引完整，腾行时整段下沉至此。

## r1482B-3 · 见 SKILL.md 同名节（正文未下沉，归档指针）

- 正文保留在 `SKILL.md` 同名小节；此处登记节号保持归档索引完整，腾行时整段下沉至此。

## r1483C-1 · 见 SKILL.md 同名节（正文未下沉，归档指针）

- 正文保留在 `SKILL.md` 同名小节；此处登记节号保持归档索引完整，腾行时整段下沉至此。

## r1484A-3 · 见 SKILL.md 同名节（正文未下沉，归档指针）

- 正文保留在 `SKILL.md` 同名小节；此处登记节号保持归档索引完整，腾行时整段下沉至此。

## r1541B-3 · 文档抽取要带"分页事实"：处理了几页、共几页、是不是被截断，说不清就别编；省略 metadata 是合法做法（来源：docs.openclaw.ai `plugins/manifest/capabilities`「Document extractors」，26,914 B，2026-12-23 r1541B 实拉；逐串命中 `Extractors may return optional metadata with their text and images` / `pages.processed (1-based pages processed)` / `pages.total` / `pages.selection (automatic limits or explicit request)` / `pages.truncated` / `textTruncated` / `imagesTruncated` / `maxPages caps the count` / `pageNumbers restricts an explicit selection` / `Omit metadata when you cannot establish these facts`）

- **★抽取结果要自带五个事实字段**：`pages.processed`（从 1 计）、`pages.total`、`pages.selection`（自动限额还是显式请求）、`pages.truncated`、`textTruncated`、`imagesTruncated`。判据：**"读了整份文档"这句话必须由 `pages.truncated=false` 支撑**，没有这组字段就只能说"读了前若干页"。
- **★两条边界参数含义不同**：`maxPages` 是**上限**，`pageNumbers` 是**显式选集**——前者截断、后者挑选。判据：要某几页就传选集，别用 `maxPages` 假装"只看这三页"。
- **★说不清就省略，不要填假**：无法确定这些事实时**不返回 `metadata`**；编一个 `pages.total` 会让下游的截断判断永久失真。
- **★提升层**：工具（抽取器返回契约）／可复用 Skill（文档处理的"覆盖度声明"）。触发词：pages.processed、pages.total、selection、truncated、maxPages vs pageNumbers、omit metadata。

## r1573B-1 · 编码不合规的源文件一律拒收，不许"写个替换字符凑过去"（来源：docs.openclaw.ai `releases/2026.11.5`（217,949 词）与 `releases/2026.10.6`（6,581 词），2026-12-24 r1573B 一手实拉；逐串命中 `Hermes migration previews now stop and report filesystem errors when reading source directories or skills fails instead of silently omitting files` / `refusing the file with a UTF-8 error instead` / `Fixes Hermes migration silently importing replacement characters from malformed UTF-8 configuration, dotenv, or credential files instead of reporting the encoding error` / `Hermes and Claude imports no longer touch instruction files that aren't valid UTF-8. To import one, back up the original, convert a copy to UTF-8, and run the import again`）
- **★解码失败的正确行为是"拒收 + 报编码错"，不是"用 U+FFFD 顶上"**：历史缺陷正是**静默写替换字符**——文件看似导入成功，内容已悄悄损坏。拒收（`UTF-8` 错误）比"成功但变形"正确得多。
- **★四类文件同等对待**：指令文件（`CLAUDE.md` / `MEMORY.md`）、配置、`.env`、凭据文件——**任何一类非法 UTF-8 都拒收**，不许"配置类就宽容一点"。
- **★预览阶段读不到就必须停**：迁移/导入预览遇到**读目录或技能失败**时**停下并报告文件系统错误**，不许**静默省略**那些文件。判据：**预览里少了的文件必须能被解释**，否则这次预览不算数。
- **★修复姿势固定三步**：**备份原件 → 拷一份转成 UTF-8 → 用副本重跑导入**。不要就地强转（截断/替换会毁掉原件），也不要跳过备份。
- **★判据**：导入完成后抽样比对"源文件字节 → 目标文本"，出现 U+FFFD 替换符即视为失败；宁可整份不收。
- **判重**：`replacement character` 全库 1 处仅出现在 r1409B 留痕的"未采信说明"里（当时判体量不足），**从未落地**；`UTF-8 错误` 0 · `refusing the file` 0 · 本技能内 `UTF-8` 0。重叠 0%。**提升层**：工具（导入保真）／可复用 Skill（迁移三步）。
- 触发词：非法 UTF-8、替换字符、拒收不降级、预览不许静默省略、备份转码重导。

## r1576C-4 · 按条目删文本时以"段落/分隔符"为止点，先预览共享条目（来源：docs.openclaw.ai `releases/2026.12.17`，10,396 词，2026-12-24 r1576C 一手实拉；逐串命中 `Stops OpenClaw from deleting the next paragraph when you forget a session if a blank line separates it from the plain-text session entry` / `Preview the session and check for shared entries before deleting anything. Without --dry-run , deletion is immediate and there's no confirmation prompt` / `In MEMORY.md and memory/*.md , deletion also stops at Markdown separators, top-level list items and memory markers`）

- **★删除的止点由结构决定，不由"下一个换行"决定**：忘掉一条记录时，若条目与下文之间是空行，删除**到空行为止**，不许吃掉下一段；在 Markdown 记忆文件里，止点还包括**分隔符、顶层列表项、记忆标记**。判据：删条目前先问"这条的边界是什么结构"，答不出就不删。
- **★共享条目先看再删**：同一条记录可能被多处引用，删除会连带抹掉别处的入口；无 `--dry-run` 时**立即生效且没有二次确认**——所以预览是唯一的安全网。
- **★"原稿仍在"不等于"没损失"**：原始对话还在，但索引/记忆里的条目删了就没了可检索入口；判断损失要看**可检索性**，不是看文件是否存在。
- **判重**：全库 `段落边界` 9 处均指排版/分块，无"删除止点"判据；与 `wb-storage-audit` 的"删身份≠删干净"分工：那条讲**派生凭据**，本条讲**文本删除的边界与预览**，重叠 <20%。**提升层：可复用 Skill（安全删除操作）／工作流（记忆库维护）**。
- 触发词：删到空行为止、Markdown 分隔符止点、共享条目预览、无 dry-run 即生效、可检索性损失。

## r1577C-4 · 按 ID 生成文件名的导出/删除会死循环：先做字符安全化，再做动作（来源：docs.openclaw.ai `releases/2026.12.14`，313,330 B / 2,877 词，2026-12-24 r1577C 一手实拉；逐串命中 `Fixes Windows session deletion and transcript export retries failing when a session ID contains a colon or another character Windows cannot use in filenames`）

- **★"重试"修不好的失败，多半是命名非法**：会话 ID 里带冒号之类 Windows 不允许的字符，删除与导出每次都在建文件这一步失败，重试多少次都同一个错。判据：**同一动作连续失败且错误位置固定在"落盘"时，先查目标名是否合法**，别再加退避。
- **★安全化必须可反查**：把非法字符替换成 `_` 之类会撞名（`a:b` 与 `a_b` 归一后同名），正确做法是**可逆转义**（如 `%3A`）或"安全名 + 原名哈希后缀"，保证能从落盘名找回原 ID。
- **★安全化要放在"生成路径"的最外层**：所有按 ID 拼路径的入口（导出、删除、缓存、日志）共用同一个函数，避免某条路径漏了而另一条正常——这种不一致最难查。
- **判重**：全库 `非法字符`/`文件名` 命中处为选择器命名与 artifact 版本化，无"按 ID 拼路径"条目；与 §r1576C-4（删条目止点）重叠 <15%。**提升层：工具（落盘命名）／可复用 Skill（安全文件名函数）**。
- 触发词：冒号文件名、导出重试死循环、可逆转义、安全名带哈希、统一路径函数。

## r1588B-3 · 索引与元数据解析的两个静默丢数据坑：文件头 BOM 和以 `---` 开头的键；修完要重建索引（来源：openclaw releases 2026.12.20 §Memory；逐串命中 `Fixes Memory Wiki missing search results when a metadata key starts with three dashes and losing page IDs when a file starts with a byte order mark. / Run `openclaw wiki compile` to rebuild the claims index. / Keeps the first line of a code block indented when you edit metadata on a Memory Wiki page that begins with code.`）

- **坑一：文件开头的 BOM** 让 frontmatter/首个字段解析失败 → 整页的 page ID 丢失（页面像不存在）。解析文本前先剥 `\ufeff`。
- **坑二：元数据 key 以 `---` 开头** 会被误认成 frontmatter 分隔符 → 该键下的条目全部搜不到。分隔符只认行首独占的 `---`，不是「以三横线开头」。
- **修好解析还不够**：此前漏检的 claims 已经不在索引里，要**重跑一次索引重建**（`openclaw wiki compile`）才能把旧漏检补回来；元数据编辑顺手改页面时，以代码块开头的页面要保持代码块首行缩进。
- **判据**：给解析器两条用例——带 BOM 的文件、key 以 `---` 开头的元数据——必须都能取出 ID 与条目。**判重**：BOM 命中 0（现有命中均为 PowerShell 编码语义）· 三横线 0。重叠约 10%。
- **提升层**：工具（解析前归一）／工作流（修解析后补重建索引）。触发词：BOM、byte order mark、`---` key、frontmatter 边界、page ID 丢失、rebuild index。

## r1588C-5 · 结构化配置打补丁走文本级编辑：保住 YAML 注释与键值之间的注释，保住 JSONC/JSONL 的大整数精度（来源：openclaw releases 2026.12.20 §Plugins and Integrations；逐串命中 `Keeps YAML comments separate from the empty value when you clear a multiline field with the optional OC Path plugin. / Keeps comments between a Markdown metadata key and its indented value when you change that value with OC Path. / Keeps large integer IDs distinct when you look up values or filter for exact matches in JSONC and JSONL files with OC Path.`）

- **坑一：清空多行字段把注释当成了值**——YAML 里 `key: # 注释` 下一行才是值；文本级编辑要分清「空值 + 注释」与「值就是注释文本」。
- **坑二：键与缩进值之间的注释被吃掉**——改值时别整段重写，注释留在原位。
- **坑三：大整数 ID 走 `JSON.parse` 会失真**（超过 2^53 丢精度，两个不同 ID 变成同一个）——JSONC/JSONL 的查找与精确匹配要按**原文 token** 比，不要先转 number 再序列化。
- **规则**：改配置文件/带注释的 JSON 时优先**按原文区间打补丁**（或保留注释的 AST），而不是 parse→改→dump。**判重**：大整数 0 命中 · 三坑均 0 命中（上一轮 B-3 管的是**解析读**，本条管**回写**）。重叠约 15%。
- **提升层**：工具（文本级补丁）／可复用 Skill（结构化文件回写检查）。触发词：OC Path、YAML 注释保留、multiline field、large integer ID、JSONC、JSONL。

## r1590A-1 · 并发导出用各自的临时目录，离开会话要取消过期的分享面板（来源：openclaw releases 2026.12.8 §Native Apps；逐串命中 `Prepares iOS chat transcript exports off the UI thread in separate temporary folders so repeated exports do not overwrite each other and leaving the chat cancels stale share sheets.`）

- **事实**（#215927）：iOS 会话记录导出放到 UI 线程外、各自独立的临时文件夹，重复导出不会互相覆盖；离开会话会取消过期（stale）的分享面板。
- **★判据：导出产物要按「这次导出」隔离目录**，不能共用一个固定文件名/目录（并发或连点会互相覆盖）；用户离开后，旧导出的分享面板应作废，避免把过期内容发出去。
- **提升层**：工具（导出隔离）／工作流（离开即取消）。触发词：transcript export、separate temporary folders、overwrite each other、stale share sheets。

## r1590A-3 · 已声明超限的文件在读内容前就拒绝，未知大小才走流式校验（来源：openclaw releases 2026.12.8 §Native Apps；逐串命中 `Rejects Android document and audio imports that already report a size above the upload limit before opening and reading their contents, while keeping the existing limits and streaming checks for unknown sizes.`）

- **事实**（#216067）：Android 端在打开并读取文件内容之前，先拒绝已经报告超过上传上限的文档与音频导入；上限照旧，只有大小未知时才走流式检查。
- **★判据：声明大小超限 → 打开前就拒**（不为必然失败的导入读整份内容）；大小未知时才有必要边读边数。
- **提升层**：工具（上传前置校验）／工作流（省流量与内存）。触发词：already report a size above the upload limit、before opening and reading、streaming checks for unknown sizes。

## r1590B-6 · 存大附件别动名称与指令字段，也别每轮把二进制塞进上下文（来源：openclaw releases 2026.12.11 §Other Bug Fixes；逐串命中 `Keeps your agent’s name and instructions intact after you save a large avatar, without sending the image data to the model on every turn.`）

- **事实**（#173124）：保存一个大头像后，agent 的名字和指令保持完整；图片数据不再每一轮都发给模型。
- **★判据：「保存文件」只写文件引用，不重写无关的配置字段，也不把二进制内容注入每轮 prompt**——每轮重复发送既是 token 浪费也是上下文噪声。
- **提升层**：工具（附件存引用）／工作流（别每轮重发）。触发词：large avatar、name and instructions intact、image data every turn。
