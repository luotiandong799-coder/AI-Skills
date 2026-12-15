# wb-xlsx-delivery 知识库

## r1295C-3 · 公式"算过"之后还有三件事：not_computed 的连带语义、非单元格资产会掉、图表的默认坏相（来源：GitHub `anthropics/skills`·`skills/xlsx/SKILL.md`（SHA 419ecd344b776826107eef93a9727af3772cb755），2026-12-13 r1295C 经 GitHub contents API 实拉；逐串命中 `not_computed` `lists formulas LibreOffice cannot evaluate, even on` `success` / `_xlfn.XLOOKUP` / `A sound formula depending on a listed one ... reports` `#NAME?` `too` / `delete each changed formula's` `<v>` `a mistake that keeps its value is listed, not reported` / `Saving an upload drops its text boxes, shapes and slicers` / `xl/drawings/` `<xdr:sp ` / `xl/slicers/` / `Every new formula needs its own` `number_format` / `chart.roundedCorners = False` / `.overlay = False` / `chart.x_axis.delete = False` / `chart.y_axis.crossAx = 500` / `rich_text=True`；全库 `roundedcorners` 1 / `recalc.py` 1）

- **★`success` 里也可能有"根本没算"的公式**：`not_computed` 列出 LibreOffice 算不了的——它缺的函数（`_xlfn.XLOOKUP`、`_xlfn.LET`）与外链工作簿引用；这些格**保留原值**，经 openpyxl 保存后变成"什么都没有直到 Excel 打开"。更关键：**依赖它们的公式会连带报 `#NAME?`**，别把这笔账算在自己身上，也别默默交付。→ 判据：**看到 `#NAME?` 先查上游是不是 `not_computed`**；是就保留公式、在交付说明里点明"需在 Excel 中打开才算"。
- **★改过 sheet XML 的公式必须删掉它的 `<v>` 缓存值**：留着旧值会**表现为"正确"而不被报告**（只列在清单里）。→ 判据：**"改了公式但数字没变"，先看缓存值**。
- **★保存上传来的工作簿会丢非单元格资产**：文本框、形状、切片器都在保存时掉——动手前先查 `xl/drawings/` 里有没有 `<xdr:sp `、有没有 `xl/slicers/` 部件；有就先跟用户说明，或改用直接改 sheet XML 的路线。→ 判据：**"我只改了数字，图怎么没了"是可预见的，不是意外**。
- **★每个新公式都要单独给 `number_format`**：库不会推断，日期显示成 `45337`、30% 显示成 `0.3`。→ 判据：**"格式没跟过来"要逐个补，不能指望区域格式**。
- **★Excel 图表的默认相是坏的，四项必须显式设**：`chart.roundedCorners = False`、图例与各级标题 `overlay = False`、有坐标轴的图（非饼/环）`x_axis.delete = False` 与 `y_axis.delete = False`，否则标题/图例压在图上、边框变圆角、甚至不画坐标轴；用 `DateAxis` 时还要 `y_axis.crossAx = 500`，否则 Excel 提示修复。→ 判据：**图"看着怪"多半是默认设置没关**。
- **★两类静默损坏**：数字格式里引号没闭合（`'0.00 "USD'`）、定义名以 `=` 开头、表头重复或为空——库照写不误，Excel 才报修复；**部分加粗/斜体的单元格文本**不传 `rich_text=True` 会被拍平成纯文本。→ 判据：**"保存成功"与"Excel 能开"是两件事**。
- 与技能既有条分工：§一/§二 管"算没算、能不能算"；本条管**算过之后的缓存值、非单元格资产、格式与图表默认相**，重叠约 45%，独有增量 >50%。
- **提升层**：工具（openpyxl 图表与格式的正确写法）/ 工作流（交付前四查）/ 可复用 Skill（not_computed 处置话术）。触发词：not_computed、连带 #NAME?、删 <v>、xdr:sp 探针、slicers、number_format 逐个补、roundedCorners/overlay/delete=False、crossAx=500、rich_text。

## r1361B-1 · 共享字符串是一张“工作室级索引表”：`v` 是下标不是文本，删条目要整体重排（来源：Microsoft Learn《Working with the shared string table》2,617B、《How to: Insert text into a cell in a spreadsheet document》6,803B（均引 ISO/IEC 29500），2026-12-15 r1361B 实拉；逐串命中 `A package shall contain exactly one Shared String Table part` / `contains one occurrence of each unique string that occurs on all worksheets in a workbook` / `the cell then reference the string by index` / `count="6" uniqueCount="5"` / `cell.CellValue = new CellValue(index.ToString())` / `cell.DataType = ... CellValues.SharedString` / `using the shared string table is not required to create a valid SpreadsheetML file` / `space` `attribute of the` `text` `element is set equal to` `preserve`；全库 `sharedStrings` 0 / `uniqueCount` 0）

- **★`t="s"` 的格子存的是下标**：值为 `<v>2</v>` 且 `t="s"` 时，显示的是 `sharedStrings.xml` 第 3 个 `<si>`；把文本直接写进 `<v>` 而不加 `t="s"`，Excel 会当数字解析——通常显示 0 或空白。→ 判据：**“写进去的字变成数字/空”，先查 `t` 与 `v` 是不是配错了**。
- **★加一条字符串必须同时加 `<si>` 与改 `count`**：`count` 是“被引用总次数”，`uniqueCount` 是“唯一条目数”，两者不等是正常的（同一字符串被多格引用）；只写新下标不加 `<si>`，该格指向不存在的条目；删/插 `<si>` 而不重排后面所有下标，**语义会整体错位**（不是报错，是每格显示别人的字）。→ 判据：**交付前写一个“遍历所有 t=s 格子、回读 `<si>` 文本、与源数据逐字比对”的自检**。
- **★逐字符格式藏在 `<si>` 里**：同一字符串里部分加粗/变色，用 `<r><rPr>` 分段，空白段要 `xml:space="preserve"` 否则被吞；inlineStr 合法但同一句重复 N 次会把文件撑大，生成端优先走共享表。→ 判据：**“部分加粗丢了”，查 `<si>` 里的 `<r>` 是否被拍平**。
- **提升层**：工具（sst 结构）/ 工作流（生成 → 回读自检）/ 可复用 Skill（下标与条目一致性判据）。触发词：sharedStrings、t="s"、uniqueCount、si 索引错位、inlineStr。

## r1361B-2 · 公式格里的 `<v>` 是“上次算过的缓存”，不是你要写的结果（来源：Microsoft Learn《Working with formulas》1,952B（引 ISO/IEC 29500），2026-12-15 r1361B 实拉；逐串命中 `The CellValue (`<v/>`) element, stores the cached formula value based on the last time the formula was calculated` / `This allows the user to postpone calculation` / `You do not have to specify the value` / `it is the responsibility of the Open XML reader to compute the value`；全库既有 r1295C-3 已管“改公式要删缓存 `<v>`”，本条只补“生成端该不该写 `<v>`”）

- **★生成新公式时，宁可不写 `<v>`**：留空由读取端按公式算；写了旧值就是“缓存撒谎”——Excel 直到重算前都显示那个假数。→ 判据：**写公式后不要顺手复制一个估算值进 `<v>`**。
- **★求值责任在读取端**：省略 `<v>` 不等于“公式坏了”，也不等于“文件不合法”；但某些纯解析库不重算，会读到空——交付时要在说明里点明“需在 Excel 中打开重算”。→ 判据：**下游说“读到空值”，先分清是没算，还是没写缓存**。
- **提升层**：工具（f/v 语义）/ 工作流（生成不填缓存 → 交付说明 → 打开重算验收）。触发词：`<v>` 缓存、假数、打开才算、f 元素。

## r1361B-3 · 工作表有两个身份键：`sheetId` 管包内唯一，`r:id` 管指向；标签顺序只看 `<sheets>` 排列（来源：Microsoft Learn《Structure of a SpreadsheetML document》2,765B（引 ECMA-376），2026-12-15 r1361B 实拉；逐串命中 `the sheetID is the ID used within the package to identify a sheet and must be unique within the workbook` / `The id is the relationship ID that identifies the sheet part definition associated with a sheet` / `A single sheet` `A sheet ID` `A relationship Id that points to the location of the sheet definition` / `<x:sheet name="mySheet" sheetId="1" r:id="Rddc7711f116045e5"`；全库 `sheetId` 1 / `relationship Id` 0）

- **★`sheetId` 不是索引**：它是包内唯一编号，与标签前后位置无关；删掉中间工作表后**不要回收她的 `sheetId`**，新建一律取当前最大值 +1。→ 判据：**按 `sheetId` 排序取“第几张表”会错，顺序只由 `<sheets>` 子元素顺序决定**。
- **★重命名/移动只改 `name` 与排列**：`r:id` 指向的 sheet part 不变；直接改 part 文件名而不改关系，文件打不开。→ 判据：**“移动工作表后公式引用错乱”，查引用是名字型还是关系型**。
- **提升层**：工具（workbook 双键）/ 工作流（增删表后的编号规则）。触发词：sheetId、r:id、sheetId 复用、标签顺序、关系 ID。
## r1362B-1 · 条件格式是“工作表级规则 + 样式表里的 dxf”，不是给单元格刷色（来源：Microsoft Learn《Working with conditional formatting》9,946B（引 ISO/IEC 29500）与《cfRule 元素》7,465B，2026-12-16 r1362B 实拉；逐串命中 `All conditional formatting settings are stored at the worksheet level` / `The collection of cells on which the format is applied is defined using the sqref attribute` / `The @dxfId references the formatting (defined in the styles part)` / `the priority is global for all the conditional formats defined for that worksheet` / `Only rules with a type attribute value of expression support formula syntax` / `A data bar requires three settings` / `one for the start of the scale, one for the middle ... and one for the end` / `stopIfTrue`；全库 `cfRule` 0 / `dxfId` 0 / `conditionalFormatting` 0）

- **★规则住在 worksheet，格式住在 styles**：`<conditionalFormatting sqref="C3:C8">` 只声明作用区域，真正的外观由 `cfRule/@dxfId` 指向 styles part 里的 `<dxf>`；改颜色要去改 dxf，不是改单元格样式。→ 判据：**“条件格式不显示颜色但单元格样式是对的”= dxf 没建或 dxfId 指错**。
- **★`priority` 是全表共用的，不是本区域内的顺序**：多个 `<conditionalFormatting>` 区域可重叠，谁的 priority 小谁先判；配合 `stopIfTrue` 可让命中即停。→ 判据：**两条规则互相盖住，先查全表 priority，不要只看本区域的元素先后**。
- **★只有 `type="expression"` 支持公式语法**：`cellIs`/`top10` 的 `<formula>` 是静态值或比较操作数（如 `>0.5`），想写 `AND(...)` 这类表达式必须换 `expression` 类型。→ 判据：**复杂条件写成 cellIs 不生效，是类型选错**。
- **★三类内置可视化各有必需件**：dataBar 需两个 `cfvo`（最小/最大，可用 min/max）加一个 `color`；colorScale 是起点/中点/终点三点、中点可选；iconSet 用百分位 `cfvo` 阈值决定第几个图标。→ 判据：**数据条长度全一样，查 cfvo 是不是写成了固定值**。
- **提升层**：工具（条件格式四件套结构）/ 工作流（交付前核对 dxf 与 priority）/ 可复用 Skill（规则不显色判据）。触发词：conditionalFormatting、cfRule、dxfId、priority、stopIfTrue、dataBar、colorScale、iconSet。

## r1362B-2 · 数据验证的合法组合是硬约束；公式里不许用表结构化引用（来源：Microsoft Learn [MS-XLSX]《CT_DataValidation》5,731B 与《Validation.Add 方法》4,268B，2026-12-16 r1362B 实拉；逐串命中 `formula2 ... MUST exist` / `this formula MUST NOT exist` / `If type is "custom", "list", or "none", the value of the operator attribute is undefined and MUST be ignored` / `allowBlank ... treats empty or blank entries as valid` / `Formula1 and Formula2 can't contain a structured reference to a table` / `Passing a structured table reference causes runtime error 1004` / `refer to the column through a defined name` / `INDIRECT is also a volatile function`；全库 `dataValidation` 0 / `formula2` 0 / `1004` 0）

- **★type 决定哪些属性“合法”**：`between/notBetween` 且非 custom/list/none 时 `formula2` 必须存在；其余情况 `formula2` 必须不存在；custom/list/none 下 `operator` 的值未定义、必须忽略。→ 判据：**“验证规则保存后行为变怪”，先按 type 对表查必填/禁填，不要照着别的 type 抄**。
- **★`allowBlank` 是语义开关不是界面开关**：true 时空/白算合法；false 时空值也判非法。→ 判据：**必填列被“跳过”，多半是 allowBlank 留了 true**。
- **★公式里不能放表结构化引用**：`=Table1[Category]`、`=COUNTIF(Table1[...],A2)>0`、`=MAX(Table1[Amount])` 在验证规则里直接报 1004；正确做法是定义名称（指向 `=Table1[Category]`）再传 `=CategoryList`，随表改名/加行自动跟随；用 `INDIRECT("Table1[Category]")` 能跑，但表一改名就全废且是易失函数。→ 判据：**下拉列表“引用了表却报错”，改成定义名称，不要改公式写法**。
- **★验证只管“输入”，不管“粘贴”与“已存在值”**：区域是写死的 sqref，事后追加的行不在保护内。→ 判据：**交付带验证的表，要在说明里写“粘贴绕过验证 + 新行需扩区域”**。
- **提升层**：工具（type/属性合法组合与引用限制）/ 工作流（列表源走定义名称 → 区域随行数扩）/ 可复用 Skill（1004 与绕过判据）。触发词：dataValidation、formula2、allowBlank、1004、Table1[Category]、定义名称、粘贴绕过。

## r1362B-3 · 图表是独立部件：数据以“字面缓存”存进 chart part，源表只是可选的 externalData（来源：Microsoft Learn《How to: Insert a chart into a spreadsheet document》37,324B、《ChartSpace 类》26,961B 与 [MS-ODRAWXML]《CT_ChartData》1,556B，2026-12-16 r1362B 实拉；逐串命中 `adds a new DrawingsPart object ... appends it to the worksheet` / `adds a new ChartPart object, appends a new ChartSpace object` / `appends a NumberLiteral object to the Values collection` / `externalData: ... the data can be linked, pointing to a spreadsheet in another file` / `the data can be embedded, contained in a separate part within the same XML package` / `This element is not used by a spreadsheet application`；全库 `ChartPart` 0 / `NumberLiteral` 0 / `externalData` 0）

- **★图表不在 sheet 里，是 worksheet → DrawingsPart → ChartPart → ChartSpace 四级**：少建 DrawingsPart，`<drawing r:id>` 就指不到东西，Excel 打开是“空白图区”。→ 判据：**“插了图但页面什么都没有”，先查 drawing 关系不是查系列数据**。
- **★系列数据是字面量缓存，不是对单元格的活引用**：`NumberLiteral`/`StringLiteral` 把值抄进 chart part；所以图能脱离源表显示，但**源表改了图不会自己变**，要重写缓存或让 Excel 重算。→ 判据：**“改了数图表不动”不是图坏了，是缓存在旧值**。
- **★externalData 有两种形态**：linked（指向外部工作簿）或 embedded（包内单独一个 Spreadsheet 部件）；且电子表格应用不读这个元素、自己维护对 sheet 的公式引用。→ 判据：**跨工具搬 xlsx 后图丢数，先看 externalData 是链外还是内嵌**。
- **提升层**：工具（chart part 四级装配与缓存语义）/ 工作流（生成图后同步缓存或说明需重算）/ 可复用 Skill（图不刷新判据）。触发词：ChartPart、ChartSpace、NumberLiteral、externalData、图表不更新、空白图区。
## r1363B-1 · 透视表是「工作簿拥有缓存、工作表拥有视图」的四件套，缓存可被多张表共用（来源：Microsoft Learn《Working with PivotTables》（SpreadsheetML 章节，引 ISO/IEC 29500-1 §18.10）、《PivotTableDefinition 类》（`cacheId` 属性）、《PivotCacheRecords 类》，与 [MS-XLSB] 2.2.5.3.1 Relationship to PivotCache（OLAP 缓存限制），2026-12-16 r1363B 实拉；逐串命中 `The workbook points to (and owns the longevity of) the pivotCacheDefinition part, which in turn points to and owns the pivotCacheRecords part` / `the pivotTable part does not own the longevity of the pivotCacheDefinition` / `Since multiple PivotTables can use the same cache` / `An OLAP PivotCache MUST NOT be associated with more than one PivotTable view`；全库 `pivotCache` 0 / `pivotTable` 0 / `cacheId` 0）

- **★所有权与引用是分开的**：`workbook` 拥有 `pivotCacheDefinition`，后者拥有 `pivotCacheRecords`；`worksheet` 拥有 `pivotTable`（一张表可以有多个），`pivotTable` 只是**指向**缓存。→ 判据：**删掉最后一张透视表后缓存记录还在，是所有权在 workbook 而不是视图**。
- **★多张透视表共用一份缓存**：`pivotTable@cacheId` 是绑定键，两张表填同一个 cacheId 就共享同一份数据与字段定义；改缓存字段会同时影响所有引用它的表。→ 判据：**“改了一张表另一张也变了”，查 cacheId 是否相同，别当 bug**。
- **★OLAP 缓存不能多视图**：规范明写 OLAP 的 PivotCache 只能挂一个 PivotTable 视图，普通缓存才可以多挂；想复制 OLAP 透视表必须新建缓存。→ 判据：**复制 OLAP 透视表后刷新报错，查是不是共用缓存**。
- **★四件套装配顺序**：cacheDefinition（源 + 字段）→ records（数据）→ pivotTable（行/列/值/筛布局）→ 工作表单元格标记；少建 records 时表能开但刷新即空。→ 判据：**打开有表、刷新变空，先查 records 部件在不在**。
- **★OLAP 源不写 records**：`cacheSource` 的 `type`/`connectionId` 指向连接，ISO 原文明确 OLAP 记录不存进 pivotCacheRecords（非 OLAP 才全部落盘）；所以“OLAP 表打开没数据”不是缺部件，而是必须靠连接刷新。→ 判据：**OLAP 透视表离线打不开，属预期，不要去找 records**。
- **提升层**：工具（四件套与 cacheId 绑定）/ 工作流（多表共用缓存的维护）/ 可复用 Skill（空表刷新排查）。触发词：pivotCacheDefinition、pivotCacheRecords、pivotTable、cacheId、共享缓存、刷新变空。

## r1363B-2 · 缓存字段的值池：重复值走索引引用，唯一值才内联；记录值数必须等于字段数（来源：Microsoft Learn《CacheField 类》与《PivotCacheRecords 类》（引 ISO/IEC 29500-1 §18.10.1.12 / §18.10.1.77），2026-12-16 r1363B 实拉；逐串命中 `The sharedItems element stores additional information about the data in this field` / `If there are no shared items, then values are stored directly in the pivotCacheRecords part` / `When a recurring string is used as a value, the cache record uses a reference into the cacheField collection of shared items` / `Each record has the same number of values defined as there are fields in the cache definition` / `<x v="0"/>` / `<s v="Pacific"/>`；全库 `sharedItems` 0 / `pivotCacheRecords` 0）

- **★`sharedItems` 是字段的值池**：`cacheField` 里列一遍去重值（示例 Pacific / North America / Europe），记录里重复项只写 `<x v="i"/>` 指向池中第 i 个，唯一值才用 `<s v="…"/>`/`<n v="…"/>` 内联。→ 判据：**“值对但顺序全错”，是索引没跟着池改**。
- **★改一个字段的池会移位所有引用**：往 sharedItems 中间插值、删值，后面所有 `<x v="i"/>` 的指向整体平移；正确做法是追加到末尾或重建记录。→ 判据：**改池后大面积串值，先想索引移位而不是数据错**。
- **★每条记录的值数 = 字段数**：`<r>` 内值项顺序对应 cacheFields 顺序，漏一个/多一个会让后续字段整体错位到别的列。→ 判据：**“某列数据跑到另一列”，数字段数比数记录项**。
- **★字段定义在缓存不在视图**：缓存定义“所有可用字段”，pivotTable 只声明“用了哪些”；要加字段必须改 cacheDefinition 的 cacheFields，只改视图无效。→ 判据：**“字段列表里没有新列”，去缓存加字段**。
- **提升层**：工具（sharedItems 池 + 记录 N 值对齐）/ 工作流（改源数据后的缓存重建）/ 可复用 Skill（串列/错位排查）。触发词：sharedItems、cacheField、pivotCacheRecords、值池、索引错位、字段列表不更新。

## r1363B-3 · 透视表单元格只是显示缓存，能否离线刷新看 `saveData`/`refreshOnLoad`（来源：Microsoft Learn《Working with PivotTables》与《PivotCacheDefinition 类》（`refreshOnLoad`/`saveData` 属性原文）、Excel VBA《PivotCache 对象》（RefreshOnFileOpen），2026-12-16 r1363B 实拉；逐串命中 `The table cells in the worksheet also store a cached version of the data, but that is only for display purposes` / `You cannot rely on the cells of the PivotTable to store the data because the data in these cells is transient` / `A value of 1 or true indicates that application will refresh the cache when the workbook is loaded` / `A value of 0 or false indicates are not saved in the cache`；全库 `refreshOnLoad` 0 / `saveData` 0）

- **★别把透视表区域当数据读**：单元格里是显示用的快照，转置/改布局就变；真正可取的是 `pivotCacheRecords`。→ 判据：**脚本读透视表结果不稳定，改读缓存记录或原始源表**。
- **★`saveData=0` 省体积但断网不可用**：不保存记录时文件小，打开后必须有源连接才能刷新；发给别人离线看就是空表。→ 判据：**“发出去对方打开是空表”，查 saveData 与源路径**。
- **★`refreshOnLoad=1` 让打开即刷新**：适合源数据随文件走的场景；源是外部连接时打开会弹刷新提示或失败，不能当默认解法。→ 判据：**“文件一打开就卡/报连接失败”，先关 refreshOnLoad 再查源**。
- **★三条交付自检**：cacheId 是否指向存在的缓存、records 条数与 `count` 是否一致、字段数与记录值数是否一致。→ 判据：**交付前跑这三项，能拦掉大多数“打开损坏/刷新空表”**。
- **提升层**：工具（saveData/refreshOnLoad 语义）/ 工作流（交付前透视表自检）/ 可复用 Skill（空表与卡顿归因）。触发词：saveData、refreshOnLoad、透视表空表、刷新卡顿、pivotCacheRecords、透视表读取。