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

## r1364B-1 · 表是独立部件：`displayName` 与 `definedName` 共用命名空间，`ref` 必须含标题行与汇总行（来源：Microsoft Learn《Table 类》《Tables 类》《TableColumn 类》（引 ISO/IEC 29500-1 §18.5.1.2 / §18.5.1.1），2026-12-16 r1364B 实拉；逐串命中 `This element is the root element for a table that is not a single cell XML table` / `it shall be unique amongst all other displayNames and definedNames in the workbook` / `This name shall not have any spaces in it` / `A non zero integer representing the unique identifier for this table` / `The reference shall include the totals row if it is shown` / `0 means that the header row is not shown` / `whether the totals row has ever been shown in the past` / `The spreadsheet should fail to load if this index is out of bounds`；全库 `tableColumns` 0 / `totalsRow` 0 / `displayName` 0）

- **★表不在 sheet 里**：每个表是独立的 Table Definition part 的根元素，worksheet 只用 `tableParts` 指过去；改表结构要改那个部件，改 sheet 单元格不会自动同步表定义。
- **★`displayName` 要和“定义名称”抢同一个命名空间**：它同时用于公式引用和 UI 显示，不得含空格，且必须在全工作簿的 `displayName` 与 `definedName` 中唯一。→ 判据：**建表报“名称已被占用”，去 `definedNames` 里找同名**。
- **★两套 id 别混**：表的 `id` 非零且全工作簿唯一；列的 `id` 只要求“表内唯一”。→ 判据：**跨表拿去重列 id 会撞，跨表定位只能用 displayName 或表 id**。
- **★`ref` 要覆盖标题行与汇总行**：原文明确“汇总行显示时必须包含在 ref 里”；漏掉时表格区域被截断，汇总公式与筛选范围都错。→ 判据：**汇总行不出现在表内/筛选不到最后一行，先核对 `ref` 末行**。
- **★三个“有没有行”的开关语义不同**：`headerRowCount=0` 是不显示标题行（首行当数据）；`totalsRowCount=0` 是不显示汇总行；`totalsRowShown` 只是“历史上显示过”的黏性标记，**不能拿来判断当前有没有汇总行**。→ 判据：**“汇总行明明关了还占一行”，查 count 而不是 shown**。
- **★列汇总靠列属性**：`totalsRowFunction` 决定聚合函数，`totalsRowLabel` 只在 `totalsRowFunction="none"` 时才显示；两者冲突时标签被忽略。→ 判据：**汇总格写不进自定义文字，先把 function 设成 none**。
- **提升层**：工具（表部件归属 + displayName 命名 + ref 覆盖）/ 工作流（建表与汇总行交付）/ 可复用 Skill（命名冲突、筛选漏行的排查）。触发词：table、tableParts、displayName、table id、ref 含汇总行、totalsRowCount、totalsRowShown。

## r1364B-2 · 结构化引用：三类说明符都要成对括号，列头当纯文本，特殊字符要双括号（来源：Microsoft Support《Using structured references with Excel tables》（2026-12-16 实拉 111KB）与 Learn《TableColumn 类》§18.5.1.1；逐串命中 `All table, column, and special item specifiers need to be enclosed in matching brackets` / `=DeptSales[[#Totals],[Sales Amount]],DeptSales[[#Data],[Commission Amount]]` / `[@[Sales Amount]]` / `All column headers are text strings` / `won't work`（针对 `[[2014]:[2012]]`）/ `If there are special characters, the entire column header needs to be enclosed in brackets` / `A string representing the unique caption of the table column` / `This name shall be unique per table`；全库 `结构化引用` 概念 0）

- **★骨架是“表名 + 外层方括号包内层”**：`表名[[特殊项],[列名]]`，特殊项 `[#Headers]`/`[#Data]`/`[#Totals]`/`[@]`（本行，等价 `[#This Row]`）；一个内层说明符必须有外层括号兜住。
- **★列头一律当文本**：不加引号，数字与日期（2014、1/1/2014）也当文本；**不能写表达式**，`[[2014]:[2012]]` 不成立。→ 判据：**想按“年份区间”动态取列，结构化引用做不到，得用 INDEX/OFFSET**。
- **★含特殊字符要双括号**：列头里出现 `, : . [ ] # ' " $ ^ & * + = - > < / @ \ ! ( ) % ? 反引号 ;`、Tab、换行时，写成 `[[列头全文]]`（例 `[[Total $ Amount]]`）。→ 判据：**公式报 #NAME? 或列名被截断，先数列头里的特殊字符**。
- **★自动跟随有边界**：加列删列后公式仍对，是因为引用的是列名不是地址；一旦把公式复制到表外，就退化成普通相对地址，不再跟随。→ 判据：**“复制出去就不跟着变了”属预期，模板公式要留在表内**。
- **提升层**：工具（结构化引用语法与特殊字符规则）/ 工作流（模板公式建法）/ 可复用 Skill（#NAME? 归因顺序）。触发词：结构化引用、[#Totals]、[@]、双括号、#NAME?、列名特殊字符。

## r1364B-3 · 定义名称的合法边界：像单元格地址的名字直接算错误；作用域分工作簿级与工作表级（来源：Microsoft Learn《DefinedName 类》《DefinedNames 类》（引 ISO/IEC 29500-1 §18.2.5 / §18.2.6），2026-12-16 r1364B 实拉；逐串命中 `Defined names are descriptive text that is used to represents a cell, range of cells, formula, or constant value` / `Names are available to any sheet` / `A compliant producer or consumer considers a defined name in the range A1-XFD1048576 to be an error` / `LOG10 is always a cell reference, LOG10() is always formula, LOGO1000 can be defined name that overrides a cell reference` / `=SUM(Sales.xls!ProjectedSales)`；旁证 Apache POI `Workbook` 文档 `Excel defined names are case-insensitive` 与 `name + sheet index is unique`；全库 `definedNames` 0 / `localSheetId` 0）

- **★名字的正文就是引用/公式/常量**：`<definedName name="SalesTax">0.062</definedName>` 与指向区域、写公式都是同一元素，靠文本内容区分。
- **★“像单元格地址”是硬错误**：落在 A1:XFD1048576 范围内的名字，合规的生产者/消费者一律当错误处理。→ 判据：**建名 `Q1`/`A100`/`R1C1` 静默失败或直接报错，不是软件脾气**。
- **★歧义有三条判定例**：`LOG10` 永远是单元格引用、`LOG10()` 才是公式、`LOGO1000` 可作定义名称并覆盖单元格引用。→ 判据：**名字被当引用读，加括号或改个不成列名的写法**。
- **★默认工作簿级，跨 sheet 通用**：原文“Names are available to any sheet”，某表定义的 `ProjectedSales` 在别的工作表里直接可用；要限定到某张表就用 `localSheetId`（旁证：POI 指出“name + sheet index 才唯一”、名字大小写不敏感）。→ 判据：**两张表要各自的 “Rate”，必须走表级作用域，否则后建的覆盖前一个**。
- **★可跨工作簿引用**：`=SUM(Sales.xls!ProjectedSales)` 合法，但源簿改名/移动即断链。→ 判据：**跨簿名字断链，先查源文件路径而不是公式语法**。
- **提升层**：工具（definedName 合法边界 + 两级作用域）/ 工作流（模板命名规范）/ 可复用 Skill（命名失败与串名排查）。触发词：definedNames、definedName、定义名称、localSheetId、名字大小写、跨簿引用。

## r1365B-1 · 冻结与拆分共用 `xSplit`/`ySplit`，同一属性两套单位；多个 `sheetView` 只保留最后一个（来源：Microsoft Learn《Pane 类》《SheetView 类》（引 ISO/IEC 29500-1 §18.3.1.66 / §18.3.1.87 / §18.18.52 / §18.18.53），2026-12-16 r1365B 实拉；逐串命中 `Horizontal position of the split, in 1/20th of a point; 0 (zero) if none.  If the pane is frozen, this value indicates the number of columns visible in the top pane` / `Indicates whether the pane has horizontal / vertical splits, and whether those splits are frozen` / `Location of the top left visible cell in the bottom right pane` / `the last sheetView definition is loaded, and the others are discarded`；全库 `xSplit` 0 / `ySplit` 0 / `ST_PaneState` 0）

- **★`xSplit`/`ySplit` 是双语义属性**：`state` 为拆分时是**位置坐标（1/20 点）**，`state` 为冻结时是**可见列数/行数计数**。原文两句写在同一属性下：“in 1/20th of a point; 0 if none”与“If the pane is frozen, this value indicates the number of columns visible”。
- **★冻结按“列数”写、不按宽度写**：冻结前 2 列就是 `xSplit="2"`，写成按点算的 2 会得到一条“半列宽”的缝。→ 判据：**冻结线卡在半列中间**，是把冻结当拆分填了坐标。
- **★`topLeftCell` 指右下窗格**：原文明确它是“bottom right pane 的左上可见单元格”（LTR 下），不是整个视图的左上角；`activePane` 决定光标落在哪个窗格。
- **★多个 `sheetView` 只有一个活下来**：原文“打开工作簿时每个 sheetView 对应一个窗口……**最后一个 sheetView 被加载，其余被丢弃**”。→ 判据：**用脚本追加视图后用户原来的冻结/缩放没了**，是追加的第 N 个视图顶掉了旧的，要么改写已存在的那一个，要么别动。
- **提升层**：工具（pane 双语义 + sheetView 覆盖规则）/ 工作流（批量处理时保用户视图）/ 可复用 Skill（冻结失效排查）。触发词：xSplit、ySplit、pane、frozen、冻结窗格、拆分窗格、sheetView。

## r1365B-2 · 列宽是“字符数×数字宽+5 像素”换算出来的，不是像素也不是英寸（来源：Microsoft Learn《Column 类》（引 ISO/IEC 29500-1 §18.3.1.17 与 §A.2 内容模型），2026-12-16 r1365B 实拉；逐串命中 `Column width measured as the number of characters of the maximum digit width of the numbers 0, 1, 2, …, 9` / `width = Truncate([{Number of Characters} * {Maximum Digit Width} + {5 pixel padding}]/{Maximum Digit Width}*256)/256` / `the maximum digit width of 11 point font size is 7 pixels (at 96 dpi)` / `In best fit cases, column width must not be made smaller, only larger`；全库 `customWidth` 0 / `bestFit` 0 / 公式串 0）

- **★`width` 的单位是“字符数”**：按**默认字体下 0–9 的最大数字宽**折算，另加 4 像素左右边距 + 1 像素网格线。原文公式：`width = Truncate([{Number of Characters}*{Maximum Digit Width} + {5 pixel padding}]/{Maximum Digit Width}*256)/256`。
- **★原文给了可复算的样例**：Calibri 11pt、数字宽 7px、8 字符 → `Truncate([8*7+5]/7*256)/256 = 8.7109375`；反向换像素 `Truncate(((256*8.7109375+Truncate(128/7))/256)*7) = 61 px`；再换回字符 `Truncate((61-5)/7*100+0.5)/100 = 8`。
- **★宽度随默认字体变**：公式的除数是最数字宽，同一 `width` 值换字体后实际像素宽度就变。→ 判据：**列宽在别人机器上略宽/略窄**，多是默认字体不同，不是文件坏了；照抄别家的 `width` 数值不可靠。
- **★`customWidth` 是“被手动设过”的标记，`bestFit` 只增不减**：原文 note 明确“In best fit cases, column width must not be made smaller, only larger”。→ 判据：**设了 bestFit 后想收窄列宽没有反应**，是这条约束；要收窄就显式改 `width` 并落 `customWidth`（只改 width 不写 customWidth 时是否被消费方重置，实拉页未给规则，**待真机验证**）。
- **提升层**：工具（width 换算三式）/ 工作流（模板列宽可复现）/ 可复用 Skill（列宽漂移归因）。触发词：col width、customWidth、bestFit、Maximum Digit Width、列宽 8.43、列宽换算。

## r1365B-3 · 单元格格式是“两层索引 + 每组一个 apply 开关”，写了字体/填充不等于生效（来源：Microsoft Learn《CellFormat 类》《CellStyles 类》（引 ISO/IEC 29500-1 §18.8.39 与 §18.18.10），2026-12-16 r1365B 实拉；逐串命中 `For xf records contained in cellXfs this is the zero-based index of an xf record contained in cellStyleXfs corresponding to the cell style applied to the cell` / `Not present for xf records contained in cellStyleXfs` / `A boolean value indicating whether the number formatting specified for this xf should be applied` / `Id of the number format (numFmt) record used by this cell format`；全库 `cellStyleXfs` 0 / `applyFont` 0 / `applyFill` 0）

- **★两层索引**：`cellXfs` 的每个 `xf` 用 `xfId` 指向 `cellStyleXfs` 里的**零基索引**（这一段就是“单元格样式”）；`cellStyleXfs` 里的 `xf` 反过来**不带 `xfId`**（原文“Not present”）。→ 判据：**单元格继承自哪个命名的“常规/标题”样式**，查它的 `xfId`，不是查 `s` 的数值。
- **★每组属性各有一个 apply 开关**：`applyNumberFormat`/`applyFont`/`applyFill`/`applyBorder`/`applyAlignment`/`applyProtection`，原文统一句式“whether the … specified for this xf **should be applied**”。→ 判据：**写进 xf 的字体/底色不显示**，先看对应的 `applyFont`/`applyFill` 是否为真；格式“写了没反应”多属这一类，不是渲染 bug。
- **★`numFmtId` 只是编号**：自定义格式要另有对应的 `numFmt` 记录，内建格式用保留编号；编号悬空时单元格显示的是常规格式。→ 判据：**数字格式变成 0.00 或整数**，先查 `numFmtId` 有没有落地的 `numFmt` 定义。
- **★`s` 索引指向 `cellXfs`，不是样式名的索引**：一格一 `s`，样式名只是 `cellStyles` 里带 `xfId` 的标签；改样式名不影响已设 `s` 的格子。→ 判据：**改“样式名”后部分格子没跟着变**，是它们只记了 `s` 序号。
- **提升层**：工具（xf 两层 + apply 开关 + numFmtId）/ 工作流（模板样式可复现）/ 可复用 Skill（“格式不生效”三步排查：apply → numFmt → s 悬空）。触发词：cellXfs、cellStyleXfs、xfId、applyFont、applyFill、numFmtId、格式不生效。

## r1366B-1 · 数据验证的“提示框位置”是表级、不是格级；一条规则可挂多区域（来源：Microsoft Learn《dataValidations 元素》140,635B 与《dataValidation 元素》147,009B，2026-12-16 r1366B 实拉；逐串命中 `The x-coordinate (relative to window) of top-left corner of the data validation input prompt (textbox). This is per sheet, not per cell. Units in pixels` / `A boolean value indicating whether all input prompts for the worksheet are disabled` / `The expected number of data validation items for this worksheet` / `Range over which data validation is applied` / `ST_Sqref`；全库 `xWindow` 0 / `disablePrompts` 0 / `sqref` 命中 3 处均为 r1362B 条件格式语境）

- **★提示框坐标住在集合元素上，一个表只有一套**：`xWindow`/`yWindow` 是 `dataValidations` 的属性，原文注明 “per sheet, not per cell”、单位像素。→ 判据：**想给每条规则单独摆提示框位置做不到**，改了就会改到全表。
- **★`disablePrompts` 是总闸**：一句为真就把整张表的输入提示全关，不用逐条改 `showInputMessage`。
- **★一条规则可覆盖不连续多区域**：`@sqref` 类型是 `ST_Sqref`（引用序列），`C3:C8 E3:E8` 一条就能挂两段，不必复制规则；`count` 只是集合里的期望条数。
- **提升层**：工具（集合级 vs 条目级属性的分工）/ 工作流（一份模板多处取值约束）/ 可复用 Skill（“提示框跑位、提示不弹”归因）。触发词：dataValidations、xWindow、disablePrompts、sqref、输入提示不显示。

## r1366B-2 · `imeMode` 只在中文/日文/韩文环境生效，其余环境回落到 `noControl`（来源：同页 147,009B，2026-12-16 r1366B 实拉；逐串命中 `Only applies for these languages` / `Chinese Simplified` / `Japanese` / `Korean` / `When imeMode is set but the application's language is not one of the languages listed above, then the default value is noControl` / `'1' means empty entries are OK and do not violate the validation constraints`）

- **★`imeMode` 不是“字符集限制器”**：它约束的是输入法的输入模式，而且**只在简中/繁中/日/韩四种界面语言下生效**；换到别的语言环境，原文直接写明默认值变 `noControl`，等于没设。→ 判据：**要“这列只能输数字/日期”，用 `type`+`operator`+`formula1`，不要押在 `imeMode`**。
- **★`allowBlank='1'` 表示空值不违规**：原文 “empty entries are OK and do not violate the validation constraints”。→ 判据：**写了必填却允许留空**，就是漏了 `allowBlank="0"`（省略时按不允空处理）；做“必填清单”时，空行判定要单独算。
- **提升层**：工具（imeMode 的生效边界 + allowBlank 语义）/ 可复用 Skill（“验证没起作用”的两条首查项）。触发词：imeMode、allowBlank、必填、只能输数字。

## r1366B-3 · 排序记录里的 `ref` 是“整个数据区”，不是“排序列”（来源：Microsoft Learn《sortState 元素》140,019B，2026-12-16 r1366B 实拉；逐串命中 `The whole range of data to sort (not just the sort-by column)` / `Flag indicating whether or not to sort by columns. Only applies to ranges that don’t have AutoFilter applied` / `Strokes or PinYin sort method. Applies only to these application UI languages` / `Flag indicating whether or not the sort is case-sensitive`；全库 `sortState` 0 / `columnSort` 0）

- **★`ref` 写小了的后果是“只挪一列、整行错位”**：原文明确 “The whole range of data to sort (not just the sort-by column)”。排序列由 `sortCondition/@ref` 指，`ref` 必须是**含表头的整块数据区**。
- **★`columnSort` 只在没有 AutoFilter 的区域可用**：原文限定 “Only applies to ranges that don’t have AutoFilter applied”；两者叠在同一区域时按 AutoFilter 走。
- **`sortMethod` 是给中日文用的**：笔画/拼音排序只在这三种界面语言下可选；`caseSensitive` 才管大小写。
- **提升层**：工具（`ref` 与 `sortCondition` 分工）/ 工作流（脚本排序前先算整块区域）/ 可复用 Skill（“排序后列错位”归因）。触发词：sortState、sortCondition、ref、columnSort、排序错列。

## r1367B-1 · 单元格“锁定/隐藏”是单元格级属性，不保护工作表就一律不生效；`hidden` 只藏公式栏不藏值（来源：Microsoft Learn《Protection 元素》，2026-12-16 r1367B 实拉；逐串命中 `The cell protection properties do not take effect unless the sheet has been protected` / `the cell value is displayed in the cell grid location, but the contents of the cell will not be displayed in the formula bar` / `the cell should display the calculated result, but will not display the formula used to calculate the result` / `When cells are marked as "locked" and the sheet is protected, then the options specified in the Sheet Part's sheetProtection element are prohibited for these cells`；全库 `sheetProtection` 0）

- **★锁了还能改＝根本没开工作表保护**：原文第一句就把因果说死——单元格的 `locked`/`hidden` 只是“意图”，必须工作表被保护（`sheetProtection`）才生效。→ 判据：`<protection locked="1"/>` 写了无效，缺的是 `<sheetProtection .../>`，不是权限。
- **★`locked` 锁的不是“这一格”，是“对 Sheet Part 允许的操作”**：原文说受保护后“the options specified in the Sheet Part's sheetProtection element are prohibited for these cells”，即能不能选中/编辑/格式化由表级开关决定，单元格只提供 locked 标记。
- **★`hidden` 不是隐藏单元格**：值照常显示在格子里，只是公式栏不显示内容；公式被隐藏时仍显示计算结果（示例 `=SUM(A1:A3)` 隐藏后只看到 `6`）。
- **★要“部分可编辑”的正确写法**：全表默认 `locked`（省略即 true），只把允许填写的区域显式标 `locked="0"`，再开表保护 —— 否则整表可改或整表锁死，两头都不对。
- **提升层**：工具（单元格 protection 与表级 sheetProtection 的关系）/ 工作流（模板“填表区可编辑”设计）/ 可复用 Skill（“锁了还能改 / 想锁的锁不住”归因）。触发词：cellProtection、locked、hidden 公式栏、sheetProtection、模板只让填几格。

## r1367B-2 · 打印网格线要“两个开关同时为真”，默认不打印（来源：Microsoft Learn《printOptions 元素》，2026-12-16 r1367B 实拉；逐串命中 `Used in conjunction with gridLinesSet. If both gridLines and gridlinesSet are true, then grid lines shall print. Otherwise, they shall not (i.e., one or both have false values)` / `Print options for the sheet. Printer-specific settings are stored separately in the Printer Settings part`；全库 `printOptions` 0）

- **★`gridLines` 与 `gridLinesSet` 是 AND 门**：原文两句都写 “If both ... are true ... Otherwise, they shall not”，写一个 true 另一个缺省＝不打印。→ 判据：**勾了“打印网格线”仍没有格线**，就是 `gridLinesSet` 没写。
- **★表级设置 vs 打印机设置分家**：`printOptions` 只管表级（网格线/标题行列/居中），纸张与打印机参数在独立的 Printer Settings part；把“打印不出网格线”当打印机问题查是查错方向。
- **★同类开关还有 `headings`（打印行列标题）与 `horizontalCentered`/`verticalCentered`（居中）**：三项都在这一处，不需要动页面设置。
- **提升层**：工具（printOptions 双开关语义）/ 工作流（报表打印交付前的检查单）/ 可复用 Skill（“打印没格线/没标题”归因）。触发词：printOptions、gridLines、gridLinesSet、打印网格线、打印行列标题。

## r1367B-3 · 手工分页符的 `brk/@id` 是“断在它下面那一行之前”，行号从 0 起（来源：Microsoft Learn《rowBreaks 元素》，2026-12-16 r1367B 实拉；逐串命中 `rowBreaks (Horizontal Page Breaks (Row))` / `This example shows a break inserted at cell B25` / `<rowBreaks count="1" manualBreakCount="1"> <brk id="24" max="16383" man="1"/>`；全库 `rowBreaks` 0）

- **★`id="24"` 对应“在第 25 行上方断”**：原文示例明说 break inserted at cell B25，而 `id` 写 24 —— `id` 是 0 起的行索引，断点落在该行**上方**。→ 判据：**分页符整体偏移一行**，就是按 1 起算写了。
- **★`count` 与 `manualBreakCount` 是两个计数**：前者是该集合条目总数，后者是其中手工插入的条数；只写一个会导致“分页符数对不上”。
- **★`man="1"` 才是手工断**：省略/0 表示自动分页计算产生的断点，二者混在一处集合里。
- **★`max="16383"` 是横向范围（列上限）**：表示该横断覆盖整行宽度，不是行号。
- **提升层**：工具（rowBreaks/brk 语义）/ 工作流（长表格按模块手工分页）/ 可复用 Skill（“分页符错一行/打印多出一页”归因）。触发词：rowBreaks、brk id、manualBreakCount、手工分页符。

## r1368B-1 · 行高住在 `sheetFormatPr` 且单位是磅；整表同高只在那一处写一次，`customHeight` 才是“优化开关”（来源：Microsoft Learn《sheetFormatPr 元素》，2026-12-16 r1368B 实拉；逐串命中 `Default row height measured in point size` / `When the row height of all rows in a sheet is the default value, then that value is written here, and customHeight is not set` / `if most or all of the rows in the sheet have the same height, but that height isn't the default height, then that height value should be written here (as an optimization), and the customHeight flag should also be set` / `all rows having this height do not need to express the height, only rows whose height differs from this value need to be explicitly expressed`；全库 `行高` 0、`defaultRowHeight` 0、`sheetFormatPr` 0）

- **★行高单位是“磅”，列宽单位是“字符数”**：两套量纲同住一张表，别把 `8.43` 这类列宽值当行高用；原文只说 `measured in point size`，不涉及 twips 或像素。
- **★整表都是默认行高 → 只写 `defaultRowHeight`，且不设 `customHeight`**：原文 “that value is written here, and customHeight is not set”。
- **★整表同高但“不是默认值”：`defaultRowHeight` 写该值并且 `customHeight="1"`**，这样各 `row` 都不用再写高度，只有**高度不同于该值**的行才显式写。
- **★`row/@ht` 满天飞＝没走优化**：判据是“几乎所有行都带高度”就说明该用 `sheetFormatPr` 的那一档没用上；行高在别人机上变了，先查默认字体与这条是否被覆盖。
- **提升层**：工具（行高位置与单位）/ 工作流（大表行高的最省写法，避免逐行写 `ht`）/ 可复用 Skill（“行高改不动/文件虚胖”归因）。触发词：defaultRowHeight、customHeight、sheetFormatPr、行高。

## r1368B-2 · 批注是“每张表一个独立部件 + 自带作者表”，作者按 0 起索引引用（与 PPT 的文档级作者表正好相反）（来源：Microsoft Learn《comments 元素》《authors 元素》，2026-12-16 r1368B 实拉；逐串命中 `Each set of comments for a sheet is stored in a separate xml part` / `The relationship part for a sheet defines a link to the correct comment part for that sheet` / `There can be many comment authors per sheet, but each author name shall be unique per sheet` / `comments refer to the author by zero based index` / `there can be multiple lists of authors per workbook since each sheet contains its own comments part`；全库 `comment` 0、`批注` 1 处与本点无关）

- **★批注不在 `sheet.xml` 里**：每张表的批注各存一个独立 comments 部件，由**该表的 rels** 指向 → 复制/搬动工作表后批注消失，先查 rels 与部件是否一起搬；用 openpyxl 之类写批注必须自己建部件 + 关系，不建就只有空壳。
- **★作者表是每表一份，不是工作簿一份**：原文 “there can be multiple lists of authors per workbook since each sheet contains its own comments part” —— 同一个人的 `authorId` 在不同表里可能是不同数字，**跨表复用 id 必错**。
- **★同一个表内作者名唯一，批注按 0 起索引引用作者**：加作者＝追加到 `authors` 末尾并用新索引写 `comment/@authorId`；**改名只能改 `authors` 里的名字**，改批注上的东西无效。
- **判据**：批注作者显示成“Author”或张冠李戴 → `authorId` 越界或指到了别的表；批注在别人机上不见 → 部件或 rels 缺。
- **提升层**：工具（批注部件结构 + 索引引用）/ 工作流（模板带批注的搬运与生成）/ 可复用 Skill（“批注丢失/作者错位”归因）。触发词：comments part、authorId、authors、批注作者、commentList。

## r1368B-3 · 超链接三个入口分工：外部目标走 `r:id` 关系、表内跳转走 `location`、显示文字与单元格文字是两套（来源：Microsoft Learn《hyperlinks 元素》《hyperlink 元素》，2026-12-16 r1368B 实拉；逐串命中 `Relationship Id in this sheet's relationships part, expressing the target location of the resource` / `Location within target. If target is a workbook (or this workbook) this shall refer to a sheet and cell or a defined name` / `Can also be an HTML anchor if target is HTML file` / `Display string, if different from string in string table` / `This is a property on the hyperlink object, but does not need to appear in the spreadsheet application UI` / `hyperlink ref="A11" r:id="rId1" tooltip="Search Page"`；全库 `hyperlink` 0、`超链接` 0）

- **★外部 URL 必须走关系**：`r:id` 指向该表 rels 里的关系，不写 id 只写 URL 无效；**表内/工作簿内跳转不用关系，写 `location`**（`Sheet1!A1` 或定义名，HTML 目标还能带锚点）。
- **★`display` 是超链接对象自己的显示串，不是单元格文本**：原文明确它是超链接属性且“不必出现在界面”的字符串与共享字符串是两套 → 改了单元格文字而链接显示仍旧，就是 `display` 没同步。
- **★`tooltip` 独立于 `display`**：示例 `tooltip="Search Page"`，悬停提示要单独设，不会自动继承显示文字。
- **判据**：内链点了提示“无法打开引用” → `location` 少了表名或误用了 `r:id`；导出后文字对、链接错（或反之） → `display` 与共享字符串不同步。
- **提升层**：工具（超链接三属性分工）/ 工作流（目录式内链、外链批量挂接）/ 可复用 Skill（“链接点了没反应/显示文字旧了”归因）。触发词：hyperlink、r:id、location、display、tooltip、超链接。

## r1369B-1 · 一条 `col` 管一段列：`min`/`max` 是区间端点，`@style` 只对“还没被分配的单元格”生效（来源：Microsoft Learn《col 元素》《cols 元素》，2026-12-16 r1369B 实拉；逐串命中 `First column affected by this 'column info' record` / `Last column affected by this 'column info' record` / `Defines column width and column formatting for one or more columns of the worksheet` / `Default style for the affected column(s). Affects cells not yet allocated in the column(s). In other words, this style applies to new columns` / `column 5 (E) has width and style information applied` / `column 4 (D) has 'best fit' applied to it, which is also a custom width`；全库 `min-max` 13 处均非 col 语境、`col/@style` 0）

- **★`min`/`max` 是闭区间端点、且列号从 1 起**：原文 `First/Last column affected by this 'column info' record`，示例 `col min="5" max="5"` 对应“column 5 (E)”（A=1），所以 1–16384 与 A–XFD 的换算直接可用。
- **★区间批量是省体积的唯一正解**：要给 B:F 同宽同格式，写一条 `min="2" max="6"` 就够；逐列写 5 条等价但把 `cols` 撑大，且后续改一处容易漏列。
- **★`@style` 不是“整列都套这个样式”**：原文 `Affects cells not yet allocated in the column(s). In other words, this style applies to new columns` —— 已写入的单元格保持自己的 `s` 索引；所以“列样式设了、老数据没变”是规范行为，不是渲染 bug。
- **★`style` 是索引值**：原文只标 `unsignedInt`、描述为列默认样式；指向哪张表页内未写，**不据常识断定为 `cellXfs` 下标**（与 r1365B-3 的两层索引分开记）。
- **★宽度换算不重复**：`width`/`customWidth`/`bestFit` 的字符数公式见 r1365B-2；本节只补区间与列级样式两件事。
- **提升层**：工具（区间端点 + 列级样式的作用域）/ 工作流（模板批量列格式）/ 可复用 Skill（“列样式不生效”归因）。触发词：col min、col max、列区间、col style、列级样式。

## r1369B-2 · `pageSetup` 里三组“谁压谁”：`fitTo*` 压 `scale`、`paperHeight/Width` 压 `paperSize`（来源：Microsoft Learn《pageSetup 元素》，2026-12-16 r1369B 实拉；逐串命中 `Print scaling. This attribute is restricted to values ranging from 10 to 400` / `This setting is overridden when fitToWidth and/or fitToHeight are in use` / `When paperHeight and paperWidth are specified, paperSize shall be ignored` / `When paperHeight, paperWidth, and paperUnits are specified, paperSize should be ignored` / `9 = A4 paper (210 mm by 297 mm)` / `Page number for first printed page. If no value is specified, then 'automatic' is assumed`；全库 `pageSetup` 0、`fitToHeight` 0、`fitToWidth` 1（仅留痕实拉表））

- **★`scale` 与 `fitTo*` 互斥，`fitTo` 赢**：原文 `This setting is overridden when fitToWidth and/or fitToHeight are in use` —— “设了 80% 缩放还是被压成一页宽”＝开了 `fitToWidth`，要按比例就必须把两个 `fitTo` 都撤掉。
- **★`scale` 只能 10–400**：原文限定取值区间，写 5 或 500 属越界，别当成任意百分比。
- **★自定义纸张优先**：`paperHeight`+`paperWidth` 出现时 `paperSize` 被忽略；再加 `paperUnits`（如 `mm`/`in`）时同样以自定义尺寸为准 —— 两处都写了就只认自定义那对。
- **★`paperSize` 是枚举号，A4=9、A3=8、A5=11、B4=12、B5=13**（原文逐条列出，取常用五个即可，不必背全 60 多个）。
- **★首页页码两件套**：`firstPageNumber` 省略即 `automatic`；要真按它起算必须同时 `useFirstPageNumber`（原文 `Use firstPageNumber value for first page number, and do not auto number the pages`）。
- **提升层**：工具（三组覆盖关系 + 纸张枚举）/ 工作流（打印到 A4 一页宽的稳定配置）/ 可复用 Skill（“缩放设了没生效”归因）。触发词：pageSetup、fitToWidth、fitToHeight、scale、paperSize、A4=9。

## r1369B-3 · 表头页脚的四个开关里，两个是“布尔假就丢弃整个子元素”，不是“不显示”（来源：Microsoft Learn《headerFooter 元素》，2026-12-16 r1369B 实拉；逐串命中 `When true then firstHeader and firstFooter specify first page header and footer values. If false and firstHeader / firstFooter are present, they are ignored` / `When true then oddHeader / oddFooter and evenHeader / evenFooter specify page header and footer values for odd and even pages. If false then oddHeader / oddFooter is used, even when evenHeader / evenFooter are present` / `When true , as left/right margins grow and shrink, the header and footer edges stay aligned with the margins. When false , headers and footers are aligned on the paper edges, regardless of margins` / `Scale header and footer with document scaling`；全库 `headerFooter` 0、`alignWithMargins` 0、`scaleWithDoc` 0）

- **★`differentFirst=false` 时 `firstHeader`/`firstFooter` 内容直接作废**：原文 `they are ignored` —— 写了首页页眉但不显示，先查这个开关而不是查文本。
- **★`differentOddEven=false` 时 `evenHeader`/`evenFooter` 被忽略、一律用 odd**：原文 `If false then oddHeader / oddFooter is used, even when evenHeader / evenFooter are present` —— 与 Word 那边“缺 even 就继承上一节”是两套机制，别混。
- **★`alignWithMargins` 决定页眉页脚贴哪条线**：真→随左右页边距走；假→贴纸张边缘、与边距无关 —— “页眉比正文宽出一截”就是它是假值。
- **★`scaleWithDoc` 是“跟着文档缩放缩放”**：与 r1369B-2 的 `scale`/`fitTo*` 联动，页眉字号在缩放下是否等比由它决定。
- **★页眉页脚文本用 `&` 代码串**：原文示例 `&CHeader`/`&CFooter`（`&C`＝居中），且明确“令牌可本地化、不支持的地区仍加载文本只丢格式” —— 生成端不要自带排版假设。
- **提升层**：工具（四开关与 `&` 代码）/ 工作流（对开页报表页眉）/ 可复用 Skill（“首页页眉不显示”“页眉超宽”归因）。触发词：headerFooter、differentFirst、differentOddEven、alignWithMargins、oddHeader。

## r1369B-4 · 打印网格线要两个开关同时为真；打印选项与打印机设置是两个部件（来源：Microsoft Learn《printOptions 元素》，2026-12-16 r1369B 实拉；逐串命中 `Used in conjunction with gridLinesSet. If both gridLines and gridlinesSet are true , then grid lines shall print. Otherwise, they shall not (i.e., one or both have false values)` / `Printer-specific settings are stored separately in the Printer Settings part as defined in §15.2.15` / `Print row and column headings` / `Center on page horizontally when printing`；全库 `printOptions` 0、`gridLinesSet` 0）

- **★网格线是“与”关系**：`gridLines` 与 `gridLinesSet` 都必须为真才打印，任一为假都不打 —— 只勾了一个等于没勾，这是“明明设了却不打网格线”的唯一原因。
- **★打印选项与打印机设置分家**：`printOptions` 只管页面呈现（网格线/行列表头/居中），纸张与 DPI 类在 Printer Settings 部件（`pageSetup/@id` 指向）—— 换机器打印版式变，多半是后者被换掉了。
- **★`headings` 打的是行号列标（A/B/C、1/2/3）**，不是表格标题行；要对表头行做重复打印，走 `rowBreaks` + 冻结/重复标题行的表格能力，不是这个开关。
- **★居中两个方向独立**：`horizontalCentered` / `verticalCentered` 各管一轴，报表要“水平居中、垂直靠上”就只开前者。
- **提升层**：工具（双开关与“与”语义、部件分工）/ 工作流（可打印报表定版）/ 可复用 Skill（“网格线不打”“换机版式变”归因）。触发词：printOptions、gridLines、gridLinesSet、headings、horizontalCentered。

## r1370B-1 · Excel 页边距的单位是“英寸的小数”，不是 Word 的 twips —— 同一概念差 1440 倍（来源：Microsoft Learn《PageMargins 类（pageMargins）》，2026-12-16 r1370B 实拉；逐串命中 `Page margins for a sheet or a custom sheet view` / `<pageMargins left="0.7" right="0.7" top="0.75" bottom="0.75" header="0.3" footer="0.3"/>` / `Bottom Page Margin in inches. The possible values for this attribute are defined by the W3C XML Schema double datatype` / `Header Page Margin in inches` / `Parent Elements chartsheet …; customSheetView …; dialogsheet …; worksheet`；全库 `pageMargins` 1（仅 r1369B 留痕写“单位属常识不落”，技能正文 0））

- **★纠上一轮的误判**：r1369B 探读时把 `pageMargins` 判为“四边单位属常识、与既有纸张节重叠”而撤下 —— 实拉原文是 `in inches ... double datatype`，即**小数英寸**（`left="0.7"`＝0.7 英寸），而 Word `pgMar` 是 **twips**（1 英寸＝1440）。两者是同一业务概念的两套量纲，写错一位就是 1440 倍偏差（0.7 被当 twips 读成 0.0005 英寸）。
- **★六个值、两种身份**：`left`/`right`/`top`/`bottom` 是四边距，`header`/`footer` 是页眉页脚边距（原文逐条 `... in inches`）；示例给出 0.7/0.7/0.75/0.75 + 0.3/0.3，可作为“像样的默认值”起点，但不要当规范默认。
- **★每个自定义视图可存一套**：父元素含 `customSheetView` —— 同一个工作表能保存多套打印版式（不同页边距/缩放），这与 Word 的“逐节不同”是两条路：Excel 走“同表多视图”，Word 走“分段”。
- **★跨格式迁移的检查口径**：docx→xlsx 搬页边距时先按英寸换算（twips ÷ 1440），再写成小数；反向则 × 1440 取整。写成同数字就是最典型的“表格打印边距离谱”成因。
- **提升层**：工具（单位量纲与 double 类型）/ 工作流（跨 Word/Excel 打印版式迁移）/ 可复用 Skill（“Excel 打印边距异常”归因）。触发词：pageMargins、页边距、英寸、twips、打印边距、customSheetView。

## r1370B-2 · 分级显示的汇总行/列方向：`summaryBelow` / `summaryRight` 为真才是“明细在下/在右”（来源：Microsoft Learn《OutlineProperties 类（outlinePr）》，2026-12-16 r1370B 实拉；逐串命中 `Outline properties of the worksheet` / `When true a summary row is inserted below the detailed data being summarized and a new outline level is established on that row` / `When false a summary row is inserted above the detailed data being summarized` / `toggling this flag on existing outlines requires an update to cell table, specifically, putting the summary functions in the proper rows, and flagging these rows as new outline levels, and possibly resetting their collapsed state` / `Flag indicating whether to apply styles in an outline`；全库 `outlinePr` 1（仅 r1367B 留痕提“spreadsheet.outline 是字符描边”的名字陷阱，语义未占）、`summaryBelow` 0、`summaryRight` 0）

- **★真值方向**：`summaryBelow=true` → 汇总行在明细**下方**并给该行建立新分级；`false` → 汇总行在明细**上方**。列同理 `summaryRight`：真＝汇总列在明细**右侧**。默认“汇总在下/在右”不是元素缺省，而是使用者惯例，开关本身必须显式给。
- **★翻这个开关不是改一个布尔**：原文 `toggling this flag on existing outlines requires an update to cell table, specifically, putting the summary functions in the proper rows, and flagging these rows as new outline levels, and possibly resetting their collapsed state` —— 已有分级的表翻方向，要同时搬汇总公式、重标分级、**并可能丢失折叠状态**。所以“只想换个方向”在成品表上是破坏性操作，宁可在建模阶段定死。
- **★`applyStyles` 管的是“分级要不要套样式”**：原文 `whether to apply styles in an outline, when outline is applied`，样式定义在 Styles（§18.8）；示例 `<outlinePr applyStyles="1"/>`。分级后行/列外观没变，先看这条，不是没生成分级。
- **提升层**：工具（两个方向布尔与翻转副作用）/ 工作流（分类汇总表建模阶段定方向）/ 可复用 Skill（“分级方向反了/折叠全丢了”归因）。触发词：outlinePr、summaryBelow、summaryRight、分级显示、分类汇总、折叠。

## r1370B-3 · 分级符号显不显示，以视图为准：`sheetView/@showOutlineSymbols` 恒覆盖 `outlinePr` 同名项（来源：Microsoft Learn《SheetView 类（sheetView）》《OutlineProperties 类（outlinePr）》，2026-12-16 r1370B 实拉；逐串命中 `This flag shall always override SheetPr element's outlinePr child element whose attribute is named showOutlineSymbols when there is a conflict` / `This flag shall always be overridden by the showOutlineSymbols attribute on sheetView when there is a conflict`；全库 `showOutlineSymbols` 0）

- **★两页互相点名，优先级没有歧义**：表级（`sheetPr/outlinePr/@showOutlineSymbols`）写“shall always be overridden by ... sheetView”，视图级写“shall always override ... outlinePr”。同一件事两处都能写，**视图级永远赢**。
- **★判据用法**：分级明明生成了、`+/-` 按钮却不显示 → 查 `sheetView` 那条，不是查 `outlinePr`；反过来想让所有视图都不显示符号，也改 `sheetView` 才生效。
- **★这是可推广的优先级范式**：Excel 里“表级属性 vs 视图级属性”冲突时，**呈现类以视图为准、数据类以表为准**（本库 r1368C 的 PPT 隐藏页 `@show` 也属呈现层）。遇到“设置了没反应”，先问这条属性归哪一层。
- **提升层**：工具（跨部件优先级）/ 工作流（分级报表显示排障）/ 可复用 Skill（“设置了没生效”先分层）。触发词：showOutlineSymbols、分级符号、sheetView、优先级、覆盖。

## r1370B-4 · 列宽与分级的两条“只记汇总值”规则，加 `zeroHeight` 的隐藏默认（来源：Microsoft Learn《SheetFormatProperties 类（sheetFormatPr）》，2026-12-16 r1370B 实拉；逐串命中 `defaultColWidth = baseColumnWidth + {margin padding (2 pixels on each side, totalling 4 pixels)} + {gridline (1pixel)}` / `Specifies the number of characters of the maximum digit width of the normal style's font. This value does not include margin padding or extra padding for gridlines` / `Highest number of outline levels for columns in this sheet. These values shall be in synch with the actual sheet outline levels` / `'True' if rows are hidden by default ... instead of writing out every row and specifying hidden`；全库 `baseColWidth` 0、`defaultColWidth` 0、`outlineLevelRow` 0、`zeroHeight` 0，`sheetFormatPr`/`defaultRowHeight`/`customHeight` 3 处为 r1368B-1 行高档位语境、不重叠）

- **★列宽换算有官方公式**：`defaultColWidth = baseColWidth + 4px(左右各 2px 内边距) + 1px(网格线)`。`baseColWidth` 的定义是“常规样式字体**最大数字宽度**的字符数，不含内边距与网格线”。所以“按 <w:col width> 换算成像素”必须先把这 5px 加回去，否则整表宽度系统性偏窄 —— 这是 r1365B-2 字符数换算的上游常量。
- **★`outlineLevelRow` / `outlineLevelCol` 只记“最高层级数”，不是层级清单**：原文 `Highest number of outline levels ... These values shall be in synch with the actual sheet outline levels` —— 它们是汇总字段，改分级未同步 → 分级按钮层级显示错（比如只能展开 2 层，实际有 3 层）。
- **★`zeroHeight` 是“默认隐藏”的省体积写法**：多数行被隐藏时，写 `zeroHeight="1"` 后只列**不隐藏**的行，而不必逐行 `hidden="1"`。判据：`hidden="1"` 铺满整表＝没用这条优化。
- **★行高的三档与列宽同属一处**：`defaultRowHeight` 单位是**磅**（r1368B-1 已落），列宽是**字符数**，同一元素里两个量纲并存；写混就会得到“列宽 15 磅、行高 15 字符”的荒谬结果。
- **提升层**：工具（列宽公式常量与汇总字段语义）/ 工作流（大表体积优化、分级同步检查）/ 可复用 Skill（“列宽换算偏窄”“分级层数不对”归因）。触发词：baseColWidth、defaultColWidth、outlineLevelRow、zeroHeight、列宽公式。

## r1371B-1 · 一个工作簿能存多份 `sheetView`，但打开时只加载最后一份，其余丢弃（来源：Microsoft Learn《WorksheetView 类（sheetView）》，2026-12-16 r1371B 实拉；逐串命中 `each sheet view corresponds to a separate window within the spreadsheet application` / `the last sheetView definition is loaded, and the others are discarded` / `When multiple windows are viewing the same sheet, multiple sheetView elements (with corresponding workbookView entries) are saved` / `In case of a conflict, the Start Part setting wins and sets the active sheet tab` / `Multiple sheets can be selected, but only one sheet shall be active at one time`；全库 `sheetView` 多节为冻结/视图覆盖语境，`tabSelected` 0、`workbookViewId` 0）

- **★“多窗口布局存不住”有原文依据**：同一 sheet 的多个 `sheetView` 各带 `workbookViewId` 对应一个窗口；原文 `the last sheetView definition is loaded, and the others are discarded` —— 想靠多存几份 sheetView 保留多窗口视图做不到，打开只认最后一份。
- **★选中态有两个来源，冲突时 Start Part 赢**：`tabSelected`（这页被选中）与 `workbookView/@activeTab`（哪个是活动表）冲突时，原文 `the Start Part setting wins and sets the active sheet tab`；可多页选中，但 `only one sheet shall be active at one time`。
- **提升层**：工具（sheetView 多份语义与两处选中态）/ 工作流（打开即落到目标表页的交付配置）/ 可复用 Skill（“打开跳到别的表”“视图布局丢了”归因）。触发词：sheetView、tabSelected、activeTab、workbookViewId、多窗口。

## r1371B-2 · 缩放两档语义不同：`zoomScale` 管当前视图，`zoomScaleNormal` 的 0 是“自动”（来源：同页；逐串命中 `Window zoom magnification for current view representing percent values` / `restricted to values ranging from 10 to 400` / `Horizontal & Vertical scale together` / `Current view can be Normal, Page Layout, or Page Break Preview` / `Applies for worksheets only; zero implies the automatic setting`；全库 `zoomScale` 0、`zoomScaleNormal` 0）

- **★两档各管一类视图**：`zoomScale` 是“当前视图”的比例（视图可为 Normal / Page Layout / Page Break Preview 三态），`zoomScaleNormal` 只在 normal 视图生效且注明 `Applies for worksheets only` —— “改了比例只在某种视图有效”是设计如此，不是没写进去。
- **★0 不是 0%**：`zoomScaleNormal` 的 `zero implies the automatic setting`，写 0 等于交给应用自适应；两档合法区间都是 10–400，横竖同比缩放（`Horizontal & Vertical scale together`）。
- **提升层**：工具（两档缩放语义与 0 特例）/ 工作流（成品表打开即合适比例）/ 可复用 Skill（“缩放写 0 无效”“换视图缩放变回去”归因）。触发词：zoomScale、zoomScaleNormal、缩放比例、10–400、自动缩放。

## r1371B-3 · 四个容易反着写的显示开关：`showZeros`、`showWhiteSpace`、`defaultGridColor` 压 `colorId`、`rightToLeft` 反转列序（来源：同页；逐串命中 `cells with zero value appear blank instead of showing the number zero` / `False means do not display left, right, top (header), and bottom (footer) margins (even when there is data in the header or footer)` / `Overrides any color specified in colorId` / `Column A is on the far right, Column B ;is one column left of Column A, and so on`；全库 `showZeros` 0、`rightToLeft` 0、`defaultGridColor` 0）

- **★`showZeros=false` 是“0 显示成空白”**，不是删掉零值单元格：数字还在，只是不画，公式照常取 0 —— “报表里 0 那格是空的但合计对得上”就是它。
- **★`showWhiteSpace` 管的是页面布局视图下的页边距显示**：false 时连“页眉页脚有内容”也不显示左右/上(页眉)/下(页脚)边距；只影响编辑视图留白，不影响打印。
- **★网格线颜色两处并存时 `defaultGridColor` 赢**（`Overrides any color specified in colorId`）；`colorId` 是索引色 ICV、不是 RGB，写十六进制进去无效。
- **★`rightToLeft` 是真反转列序**：A 列跑到最右、B 在其左；与 r1365B 的 `topLeftCell` 同属“坐标系级”开关，成品表别为排版随手打开。
- **提升层**：工具（四个开关的极性与作用域）/ 工作流（报表显示规整）/ 可复用 Skill（“0 显示空白”“网格线颜色改了没变”“列左右颠倒”归因）。触发词：showZeros、showWhiteSpace、defaultGridColor、colorId、rightToLeft。

## r1371B-4 · `workbookView` 的窗口尺寸全用 twips，并自带“像素→twips”公式；打开态也由它决定（来源：Microsoft Learn《WorkbookView 类（workbookView）》，2026-12-16 r1371B 实拉；逐串命中 `Units for window widths and other dimensions are expressed in twips` / `The formula is (screen pixels) * (20 * 72) / (logical device dpi)` / `The default value for this attribute is 600` / `The default value for this attribute is "visible."` / `index to the active sheet in this book view. The default value for this attribute is 0`；全库 `windowWidth` 0、`tabRatio` 0，`xWindow` 在 Excel 技能仅 r1366B 的 dataValidations 提示框语境）

- **★窗口几何四项 `xWindow`/`yWindow`/`windowWidth`/`windowHeight` 都是 twips**（x/y 是 int 可为负，宽高 unsigned）；给像素必须换算：twips = px × 1440 ÷ 逻辑 DPI（原文 `(screen pixels) * (20 * 72) / (logical device dpi)`），96 DPI 即 ×15。
- **★打开即落到第 N 个表由 `activeTab`/`firstSheet` 定**（缺省 0）；`tabRatio` 缺省 600 是“标签栏 : 水平滚动条”比例；`visibility` 缺省 `visible`、`minimized` 缺省 false —— “打开就是最小化/隐藏窗口”写在这里，不在 sheetView。
- **★父元素是 `bookViews`，本元素只描述一个视图**：窗口=bookView、窗口内看哪张表=sheetView，与 B-1 的多份 sheetView 配对理解。
- **提升层**：工具（twips 换算与打开态属性）/ 工作流（交付模板的初始窗口定位）/ 可复用 Skill（“窗口位置每次偏”“打开是隐藏窗口”归因）。触发词：workbookView、xWindow、windowWidth、tabRatio、activeTab、twips。
## r1372B-1 · 工作簿级的图片自动压缩默认是开：`autoCompressPictures` 会把图压到 96dpi（打印 200dpi）并丢掉裁切掉的像素（来源：Microsoft Learn《WorkbookProperties 类（workbookPr）》spreadsheet.workbookproperties 150,991B，2026-12-16 r1372B 实拉；逐串命中 `Reduces resolution (to 96 dots per inch (dpi) for Web and 200 dpi for print)` / `Discards extra information` / `When a picture has been cropped or resized, the "hidden" parts of the picture are stored in the file` / `The default value for this attribute is true`；全库 `autoCompressPictures` 0）

- **★缺省是压缩**：原文 `default value for this attribute is true` —— 不写这个属性就等于允许压缩；"贴进去的高清图导出后糊了"先查这里，不是导出设置。
- **★压到什么程度写死了**：Web 96dpi、打印 200dpi，并且 `Discards extra information`；裁切/缩放后原图"看不见的部分"也在被丢的那一类 → 裁切后想恢复原图，存盘前就已经没料了。
- **★要留原图必须显式关**：写 `<workbookPr autoCompressPictures="0"/>`，或走"另存为时保留原始分辨率"的界面开关；父元素 `workbook`，工作簿级一次生效。
- **★同族还有两个默认值容易踩**：`allowRefreshQuery` 缺省 false（打开不自动刷新查询表）、`backupFile` 缺省 false（保存不建备份）——"数据没更新/没找到 .bak"都不是软件坏了，是缺省如此。
- **提升层**：工具（一个属性决定全簿图片质量）/ 工作流（素材交付前的画质与裁切可逆性检查）/ 可复用 Skill（"图片糊/裁切不可恢复"归因）。触发词：autoCompressPictures、图片压缩、96dpi、200dpi、裁切丢像素、workbookPr。

## r1372B-2 · 自定义视图 `customSheetView` 是一整套"预设状态包"，与当前视图 `sheetView` 分工不同（来源：Microsoft Learn《CustomSheetView 类》spreadsheet.customsheetview 160,247B，2026-12-16 r1372B 实拉；逐串命中 `A custom view is a collection of settings defining a particular view of the sheet` / `<customSheetView guid="{F3A061A9-D5FD-4F9C-A7CD-483AD476BA25}"  sizeWithWindow="0">` / `<pane xSplit="5" ySplit="6" topLeftCell="F7"/>` / `Page margin, print options, page setup, and header / footer information is also stored with this view`；全库 `customSheetView` 3 仅为 r1370B 的 pageMargins 旁证）

- **★它存的不只是"看哪儿"，还有打印参数**：示例里同时带 `pane`（横竖分割与右下窗格左上角 `F7`）、`selection`、`pageMargins`、`printOptions`、`pageSetup`、`headerFooter` → 一个自定义视图＝冻结窗格位置＋选中区＋打印版式＋页眉页脚，切视图等于切整套。
- **★与 `sheetView` 的分工**：`sheetView` 记"当前这次打开时是什么状态"（r1371B-1 已述其多份只认最后一份）；`customSheetView` 记"用户存下来的预设"，靠 `guid` 标识、可多份并存 → "保存的视图丢了"查 `customSheetViews` 集合，别去改 `sheetView`。
- **★`sizeWithWindow` 是窗口自适应开关**：示例给 `sizeWithWindow="0"`，与 `sheetView` 的窗口几何（r1371B-4）是两套；视图里存了绝对窗格尺寸又开自适应，会出现"切视图后列宽跳动"。
- **提升层**：工具（视图包内容清单与标识）/ 工作流（报表模板做多套打印版式）/ 可复用 Skill（"切视图版式变了"归因）。触发词：customSheetView、自定义视图、guid、sizeWithWindow、pane、预设视图。

## r1372B-3 · 批注框跟不跟单元格走，由 `commentPr/anchor` 的两个布尔决定，不在单元格上（来源：Microsoft Learn《CommentProperties 类（commentPr）》spreadsheet.commentproperties 142,064B，2026-12-16 r1372B 实拉；逐串命中 `specifies the visual and positional properties of a comment` / `<commentPr autoFill="false">` / `<anchor moveWithCells="true" sizeWithCells="true">` / `Parent Elements comment`；全库 `commentPr` 0、`moveWithCells` 0、`sizeWithCells` 0）

- **★两个布尔管两件事**：`moveWithCells`＝插删行列时批注框跟着挪，`sizeWithCells`＝列宽行高变化时框跟着变；两个都是 `anchor` 上的属性，写在 `commentPr` 里，不写在单元格上。
- **★默认不跟最省事也最容易出事**：示例显式给了 `true`；不给时框固定在原坐标 → "插了一行，批注框跑到别处/压住数据"改这两个，不要去挪框。
- **★`autoFill` 是外观开关**：示例 `<commentPr autoFill="false">`；其语义本页只给属性名未展开（未核实），不要凭名字推断"自动填充背景色"的作用范围。
- **★父元素只有 `comment`**：`commentPr` 挂在单条批注下，与 r1364B 的"作者表按表分、批注按 0 基索引取作者"是两条独立轴线——一个是身份，一个是外观。
- **提升层**：工具（两个布尔的归属与作用）/ 工作流（模板批注的排布稳定性）/ 可复用 Skill（"批注框错位"归因）。触发词：commentPr、anchor、moveWithCells、sizeWithCells、autoFill、批注框位置。

## r1373C-1 · “缩放到一页”是两层开关：`sheetPr/pageSetUpPr/@fitToPage` 是总闸，`pageSetup/fitToWidth|fitToHeight` 只是页数（来源：Microsoft Learn《PageSetupProperties 类（pageSetUpPr）》《PageSetup 类（pageSetup）》spreadsheet.pagesetupproperties 132,569B、spreadsheet.pagesetup 146,237B，2026-12-16 r1373C 实拉；逐串命中 `Flag indicating whether the Fit to Page print option is enabled` / `Number of horizontal pages to fit on` / `Number of vertical pages to fit on` / `Parent Elements sheetPr`；全库 `fitToPage` 0、`pageSetUpPr` 0，`fitToWidth` 5 均为 r1369B-2 的“fitTo 压 scale”语境）

- **★两处在两个部件里**：总闸 `sheetPr/pageSetUpPr/@fitToPage` 在 `sheetPr`（工作簿工作表级），页数 `fitToWidth`/`fitToHeight` 在 `worksheet/pageSetup`；只改 `pageSetup` 写 `fitToWidth="1"` 而 `fitToPage` 没开 = 不缩放、按 `scale` 打。
- **★先开总闸再给页数**：`fitToPage="1"` 与 `fitToWidth="1" fitToHeight="0"` 组合才是“宽压成一页、纵向不限”（0 在页数位表示不约束该方向，本页只给“unsignedInt 页数”，未给 0 的特殊语义 → 该细节标未核实）。
- **★`fitToWidth` 数值不是比例**：它是“横向最多几页”，与 `scale`（百分比）互斥；既想 90% 又想“一页宽”时实际以 fitTo 为准（r1369B-2 已证）。
- **★`firstPageNumber` 省略即自动**：原文 `If no value is specified, then 'automatic' is assumed` → 想让续编从 1 起要显式写值，省略拿到的是它自己推断的页码。
- **提升层**：工具（总闸与页数分居两处）/ 工作流（打印模板“一页宽”可复现）/ 可复用 Skill（“设了一页宽还分页”归因）。触发词：fitToPage、pageSetUpPr、fitToWidth、fitToHeight、缩放到一页、firstPageNumber。

## r1373C-2 · `sheetPr/@enableFormatConditionsCalculation=false` 会让色阶/数据条/Top N 的阈值“算不出来”；同层还有 `codeName` 与 `filterMode`（来源：Microsoft Learn《SheetProperties 类（sheetPr）》spreadsheet.sheetproperties 145,922B，2026-12-16 r1373C 实拉；逐串命中 `If set to false, then the min/max values of color scales or databars or threshold values in Top N rules shall not be updated` / `the conditional formatting "calc" is off` / `stable name of the sheet, which should not change over time` / `whether the worksheet has one or more autofilters or advanced filters on`；全库 `enableFormatConditionsCalculation` 0、`codeName` 0、`filterMode` 0）

- **★关掉它条件格式就“不重算”而不是“不显示”**：格式化仍套用，但色阶的 min/max、数据条的端点、Top N 的阈值停留在写入时的旧值 → 批量生成报表后出现“色阶不对齐”多半是这项被置了 false。
- **★它的正规用法是“批量写入期暂关”**：原文说明设 false 适合程序化连续设置条件格式、写完后统一重算；手工改表时不要动它。
- **★`codeName` 是给代码用的稳定名**：不随用户改工作表标签变化（`name` 在 `workbook/sheets` 里），脚本按 `codeName` 找表比按中文标签找表稳。
- **★`filterMode` 只是状态标记**：表示“本表有自动筛选/高级筛选在开”，不是开关；筛选状态本身在 `autoFilter` 上，清筛选后这位置零。
- **提升层**：工具（三个属性各管什么）/ 工作流（脚本批量上条件格式的正确收尾）/ 可复用 Skill（“色阶不同步/找不到表”归因）。触发词：sheetPr、enableFormatConditionsCalculation、codeName、filterMode、条件格式不重算。

## r1373C-3 · 打印设置分两半：`pageSetup` 上的分辨率/份数只是“本次打印参数”，设备专属设置另存 devMode 部件并由 `@id` 关系指向（来源：Microsoft Learn《PageSetup 类》spreadsheet.pagesetup 146,237B 与《PrintOptions 类》spreadsheet.printoptions 135,372B，2026-12-16 r1373C 实拉；逐串命中 `Relationship Id of the devMode printer settings part` / `Horizontal print resolution of the device` / `Printer-specific settings are stored separately in the Printer Settings part as defined in §15.2.15`；全库 `devMode` 0）

- **★`pageSetup/@id` 不是普通编号，是关系 ID**：它指向包内 devMode（打印机设置）部件，形如 `rId1`；手改时缺关系会让打印参数整段失效。
- **★两处的分工**：`horizontalDpi`/`verticalDpi`/`copies` 这类写在 `pageSetup` 上；纸张来源、双面、装订等设备级项在 devMode 部件里——所以“同一文件在别的打印机上版式变了”不是表格的问题，是 devMode 随机器变了。
- **★跨机器交付时的处置**：要保证版式可复现，只依赖 `pageSetup`+`printOptions` 的显式值，别指望 devMode；把文件发给别人前最好清掉/重设打印区域。
- **提升层**：工具（关系 ID 与分离存储）/ 工作流（打印模板跨机复现）/ 可复用 Skill（“换打印机版式漂移”归因）。触发词：pageSetup id、devMode、Printer Settings part、horizontalDpi、换打印机版式变了。

## r1374C-1 · 外部引用的三个入口在同一个部件里：`externalBook`（外部工作簿）/ `ddeLink`（DDE 连接）/ `oleLink`（对象链接）（来源：Microsoft Learn《ExternalLink 类（externalLink）》spreadsheet.externallink 143,387B，2026-12-16 r1374C 实拉；逐串命中 `This element is a container for specific types of external links` / `externalBook (External Workbook)` / `ddeLink (DDE Connection)` / `oleLink (Generic Object Link Connection)` / `Root element of SpreadsheetML External Workbook References part`；全库 `externalLink` 0、`ddeLink` 0、`oleLink` 0）

- **★三种“外链”不是三种文件机制**：工作簿引外部表、DDE 拉别的程序实时数据、OLE 链对象，全都落在同一个外部引用部件里，用一个 `externalLink` 容器分别装 `externalBook` / `ddeLink` / `oleLink` → 排查“为什么打开就弹更新链接”先看这个部件有几种入口。
- **★每个入口对应一个部件文件**：外部引用部件是独立于 sheet/workbook 的 XML，容器元素是其根 → 删公式不等于删部件，链接提示还在。
- **提升层**：工具（外部引用部件结构）/ 工作流（清链接/断外链）/ 可复用 Skill（“打开就提示更新链接”归因）。触发词：externalLink、externalBook、ddeLink、oleLink、更新链接。

## r1374C-2 · `externalBook` 把“表名 / 命名链接 / 缓存数据”拆成三个子元素，缓存链是 `sheetDataSet → sheetData → row → cell`（来源：Microsoft Learn《ExternalBook 类（externalBook）》spreadsheet.externalbook 140,457B、《SheetDataSet 类》spreadsheet.sheetdataset 136,152B、《External Sheet Data Set》spreadsheet.externalsheetdata 137,875B，2026-12-16 r1374C 实拉；逐串命中 `represents an external workbook which is supplying data to the current workbook` / `sheetNames (Supporting Workbook Sheet Names)` / `definedNames (Named Links)` / `sheetDataSet (Cached Worksheet Data)` / `This element contains the cached worksheet data associated with a supporting workbook` / `Parent Elements sheetDataSet`；全库 `sheetDataSet` 1 为无关语境、`externalBook` 0）

- **★缓存是文件里真实存着的一份数据**：`sheetData` 原文写明是“与支撑工作簿关联的缓存工作表数据”，逐行逐格存 → 源文件没改、缓存是旧的，打开看到的就是旧值；这也是“不打开源文件也能算公式”的原因。
- **★三子元素各管一件事**：`sheetNames` 存支撑表的表名清单（供界面显示/索引）、`definedNames` 存指向外部名称的链接、`sheetDataSet` 存缓存值 → “表名对不上”查 sheetNames，“值旧了”查 sheetDataSet。
- **★外部行必须有行号**：`sheetData/row/@r` 在外部结构里是 **required**（原文 `This attribute is required`），不是可选优化项。
- **提升层**：工具（外链缓存结构）/ 工作流（判断“值旧了要不要刷新”）/ 可复用 Skill（“外部数据不更新”归因）。触发词：sheetDataSet、externalBook 缓存、sheetNames、definedNames。

## r1374C-3 · `externalBook/@id` 是关系 ID，真实路径写在 rels 的 Target 里，不是 XML 里的路径字符串（来源：Microsoft Learn《ExternalBook 类（externalBook）》spreadsheet.externalbook 140,457B，2026-12-16 r1374C 实拉；逐串命中 `id (Relationship to supporting book file path)` / `Relationship ID that references a link in the relationships collection` / `The target attribute in the associated relationship will specify the worksheet XML file` / `ST_RelationshipId`；全库 `externalBook` 0）

- **★换路径要改的是 rels**：`@id` 只是 `rIdN` 形式的引用，真正的外部文件地址由关系集合里的 `Target` 给出 → 改 XML 里的 `@id` 字符串不会换源文件，必须动 rels。
- **★这也是“换电脑后外链断”的结构原因**：关系里的 Target 可以是相对/绝对路径，文件搬走后关系解析不到 → 外链失效表现为“值还在但刷新失败”，因为缓存仍在。
- **★定位顺序**：先看 `externalLink` 里哪种入口 → 再看 `externalBook/@id` → 顺着 rels 找 Target → 最后看 `sheetDataSet` 缓存，四步定位外链问题。
- **提升层**：工具（关系 ID 与 Target 的分工）/ 工作流（搬家后修外链）/ 可复用 Skill（“外链断了但值还在”归因）。触发词：externalBook@id、rels Target、外链路径、关系 ID。

## r1375C-1 · `sst` 的两个计数必须成对出现，且 `uniqueCount` 的去重口径是“字符级格式”：整串加格式不算新条目（来源：Microsoft Learn《Shared String Table（sst）》spreadsheet.sharedstringtable 154,390B／14,200 字，2026-12-16 r1375C 实拉；逐串命中 `This element is the root of the Shared String Table` / `This count does not include any numbers, it counts only the total of text strings in the workbook` / `This attribute is optional unless uniqueCount is used, in which case it is required` / `A string is unique even if it is a copy of another string, but has different formatting applied at the character level` / `The count would be 3, and the uniqueCount would be 2` / `Parent Elements Root element of SpreadsheetML Shared String Table part`；全库 `sharedStrings` 3 均为 r1361B-1 的“索引表/下标”语境，本节只落计数与去重口径（增量））

- **★`count` 只数文本、不数数字**：原文限定 `does not include any numbers` → 一张全是数值的表，`count` 可以是 0 而文件里 `si` 一条没有；拿“行数×列数”当 `count` 是错的。

- **★两个计数是同生同死的**：`count` 与 `uniqueCount` 互为“optional unless … is used” → 只写一个即违反内容模型；重写 `sst` 时两个都写或都不写，别只补一个。

- **★去重看“字符级格式”，不看整串格式**：规范示例 `World`／`World`（整串加粗）／`W|orld`（中间某字单独加格式），三个单元格 → `count=3`、`uniqueCount=2`：**整串套格式仍是同一条目，只有部分字符单独设格式才新增条目**。

- **★由此推两条反常**：① 表格整列加粗/变红，`sst` 条目数不变（格式在单元格层）；② 同一句话“其中两个字变红”会额外多一条 `si` → “条目数对不上单元格数”是正常现象，不是损坏。

- **提升层**：工具（`sst` 两计数与去重口径）／工作流（生成/校验共享串表：count 与引用总数对账）／可复用 Skill（“sst 条目数异常”归因）。触发词：sst、count、uniqueCount、共享字符串、字符级格式。

## r1375C-2 · 注音提示 `rPh` 有三个父元素（`si`／`is`／`text`），用零基 `sb`/`eb` 指定基础文本的作用区间，且般要求连续 run 不重叠（来源：Microsoft Learn《Phonetic Run（rPh）》spreadsheet.phoneticrun 137,931B／13,406 字，2026-12-16 r1375C 实拉；逐串命中 `displays a phonetic hint for this String Item` / `Phonetic hints are used to give information about the pronunciation of an East Asian language` / `The hints are displayed as text within the spreadsheet cells across the top portion of the cell` / `Parent Elements is (§18.3.1.53); si (§18.4.8); text (§18.7.7)` / `zero-based index representing the starting offset into the base text` / `The following condition shall be true: sb < eb` / `sb1 < eb1 <= sb2 < eb2 to avoid overlapping phonetic runs`；全库 `rPh` 作为注音元素 0（6 条命中均为 `showMasterPhAnim` 子串））

- **★注音挂在三个地方**：`si`（共享串条目）、`is`（内联字符串）、`text`（§18.7.7 的文本容器）→ 同一段注音，取决于文本存在哪条链上；单元格里“假名/拼音提示”显示在**格子顶部**，不是行内插入。

- **★区间是零基字符偏移**：`sb` 是起点、`eb` 是终点，取值限定在 0 到基础文本总长之间，硬约束 `sb < eb` → 越界或反向的 run 直接非法；一个 `rPh` 只带一个 `t`，想给多个片段注音就写多个 `rPh`。

- **★连续 run 要“首尾相接不重叠”**：规范建议满足 `sb1 < eb1 <= sb2 < eb2`（前一段的终点不得大于后一段的起点）→ 序号错位会造成注音盖字或空白。

- **★注音不是文本内容**：`rPh` 只是提示，删掉不改变单元格显示的主文本 → “复制粘贴后注音丢了”先查 `si` 里还有没有 `rPh`；`phoneticPr`（文档级注音属性）元素页 404、属性未核证，不作依据。

- **提升层**：工具（`rPh` 三父＋`sb`/`eb` 约束）／工作流（中日文表格注音导出/清洗）／可复用 Skill（“注音错位/丢失”归因）。触发词：rPh、phoneticRun、sb、eb、注音、假名提示。

## r1375C-3 · 外链缓存里的单元格 `externalCell` 只存值：不存公式、不许 `inlineStr`、不支持富文本、唯一子元素是 `v`（来源：Microsoft Learn《External Cell Data（cell）》spreadsheet.externalcell 136,793B／12,185 字，2026-12-16 r1375C 实拉；逐串命中 `This element is used to store cached values from external sources such as other workbooks` / `Formulas from external cells are not stored in the consuming workbook` / `the attribute t cannot have a value of inlineStr` / `Rich text is not supported in this context either` / `Child Elements v (Cell Value) §18.3.1.96` / `Parent Elements row (§18.14.12)`；全库 `externalCell` 0）

- **★缓存里只有值，没有公式**：原文写死 `Formulas from external cells are not stored` → 外链文件被删/改名后，公式重算不了但旧值还在，正是这份缓存；“打开提示更新链接但数字没变”就是这个机制。

- **★缓存单元格的类型受限制**：`t` 不能是 `inlineStr`，也不支持富文本 → 外部参照过来的一律是纯值（数字/布尔/错误/普通文本）；想把外链内容当富文本用，只能先落成本表真实单元格（见 r1374C-2 的 `sheetDataSet` 链）。

- **★结构极简**：父元素只有 `row`（§18.14.12），子元素只有 `v`，另有 `@r` 引用 → 排查外链只需四步：`externalLink` 部件 → `sheetDataSet→sheetData→row→cell` → 看 `v` 在不在 → 再看 rels 的 `Target`（r1374C-1/2/3 已立）。

- **★与本节前两条的分工**：`sst` 管“本表文本串”，`externalCell` 管“外部缓存值”，两者不共用表 → 外链值不会进 `sharedStrings`，改 `count` 也救不回外部数据。

- **提升层**：工具（`externalCell` 的取值限制）／工作流（外链断裂时的数据抢救路线）／可复用 Skill（“外链公式不重算/值还在”归因）。触发词：externalCell、externalRow、inlineStr、外链缓存、更新链接。

## r1376C-1 · `definedNames` 是工作簿级名称集合：名字可跨表、可代表常量与公式，且不能与单元格地址撞名（来源：Microsoft Learn《DefinedNames 类》《DefinedName 类》spreadsheet.definednames 200/12,064 字＋spreadsheet.definedname 200/14,087 字，2026-12-16 r1376C 实拉；逐串命中 `This element defines the collection of defined names for this workbook` / `Names are available to any sheet` / `A compliant producer or consumer considers a defined name in the range A1-XFD1048576 to be an error` / `LOG10 is always a cell reference, LOG10() is always formula` / `localSheetId="2"`；全库 `definedNames` 2（均为附录/留痕，技能正文 0）、`localSheetId` 2）

- **★作用域是整本工作簿**：原文 `This element defines the collection of defined names for this workbook`，且 `Names are available to any sheet`（示例 `ProjectedSales` 在第一张表定义、其它表可直接引用）→ 名称写在 `workbook.xml`，不在表里。

- **★名字可代表三类东西**：单元格/区域、公式、常量（示例 `SalesTax` 代表 6.2%）；还能跨簿引用（`=SUM(Sales.xls!ProjectedSales)`）→ 做“参数集中管理”就用名称代替散落常量。

- **★不能拿单元格地址当名**：`A compliant producer or consumer considers a defined name in the range A1-XFD1048576 to be an error`；区域外的名字合法且可覆盖单元格引用（`LOG10` 恒为单元格引用，`LOG10()` 恒为公式，`LOGO1000` 可作名字）→ 起名别用 `A1`/`B2` 这种形态。

- **★示例里的两个属性**：`localSheetId="2"` 把名字限定在某张表（0 基索引），`hidden="1"` 表示在名称框里隐藏；`comment` 可存说明 → “名字看不见/只在某表可用”先查这两个属性。

- **提升层**：工具（definedNames 的三类载荷与命名禁忌）/ 工作流（把参数抽成工作簿级名称）/ 可复用 Skill（“名称冲突/名字只在某表生效”归因）。触发词：definedNames、definedName、localSheetId、命名区域、defined name。
## r1376C-2 · `mergeCells` 里格式与内容一律存在左上格，合并只是区域声明（来源：Microsoft Learn《MergeCells 类（mergeCells）》spreadsheet.mergecells 200/12,023 字，2026-12-16 r1376C 实拉；逐串命中 `This collection expresses all the merged cells in the sheet` / `The formatting and content for the merged range is always stored in the top left cell` / `<mergeCell ref="C2:F2"/>` / `Parent Elements worksheet (§18.3.1.99)` / `CT_MergeCells`；全库 `mergeCell` 0）

- **★原文写死落点**：`The formatting and content for the merged range is always stored in the top left cell` → 想改合并区外观，改左上格；改中/右格看起来“没反应”是正常的。

- **★集合结构**：父元素 `worksheet`（§18.3.1.99），子元素只有 `mergeCell`（§18.3.1.54），`count` 是合并区个数（unsignedInt）→ 一个 `<mergeCell ref="C2:F2"/>` 就是一个矩形区，不能跨区写一条。

- **★合并区可重叠检测从 ref 读**：`ref` 是 A1 记法的矩形；示例同一表里同时有 `C2:F2`、`B19:C20`、`E19:G19` 三块 → 排版错位先核对 `ref`，不是核对单元格里的值。

- **提升层**：工具（mergeCells 的落点与结构）/ 工作流（合并表头只改左上格）/ 可复用 Skill（“合并后改字没用”“合并区显示不全”归因）。触发词：mergeCells、mergeCell、ref、合并单元格、左上格。
## r1376C-3 · `sheetFormatPr` 的默认列宽是算出来的，默认行高带 `customHeight` 开关（来源：Microsoft Learn《SheetFormatProperties 类（sheetFormatPr）》spreadsheet.sheetformatproperties 200/15,603 字，2026-12-16 r1376C 实拉；逐串命中 `defaultColWidth = baseColumnWidth + {margin padding (2 pixels on each side, totalling 4 pixels)} + {gridline (1pixel)}` / `Default row height measured in point size` / `Optimization so we don't have to write the height on all rows` / `True if defaultRowHeight value has been manually set`；全库 `sheetFormatPr` 2（附录/留痕）、`baseColWidth` 2、`defaultRowHeight` 2）

- **★默认列宽有公式**：`defaultColWidth = baseColumnWidth + {margin padding (2 pixels on each side, totalling 4 pixels)} + {gridline (1pixel)}`，且 `baseColWidth` 不含内边距与网格线；用户手工设过就没有这条计算 → “算出来的列宽和显示差 5 像素”就是这 4+1。

- **★默认行高按磅存、是省写法**：`Default row height measured in point size. Optimization so we do not have to write the height on all rows` → 全表同高只写这一处，个别行用 `row/@ht` 覆盖。

- **★`customHeight` 是“默认行高被改过”的旗标**：原文 `True if defaultRowHeight value has been manually set, or is different from the default value`；规则是“多数行同高但非默认高 → 写进 `defaultRowHeight` 并置 `customHeight`，只有不同的行才逐行写 `ht`” → 设了 `defaultRowHeight` 忘带 `customHeight`，Excel 会按默认值重算。

- **提升层**：工具（sheetFormatPr 的两套默认值与旗标）/ 工作流（整表定高再逐行微调）/ 可复用 Skill（“行高设了没用”“列宽差几像素”归因）。触发词：sheetFormatPr、defaultRowHeight、defaultColWidth、baseColWidth、customHeight。

## r1377C-1 · `autoFilter` 用 `ref` 框住整个数据区，条件下挂在 `filterColumn`，父位四处（来源：Microsoft Learn《AutoFilter 类》spreadsheet.autoFilter 138,841B，2026-12-16 r1377C 实拉复核；逐串命中 `AutoFilter temporarily hides rows based on a filter criteria, which is applied column by column to a table of data in the worksheet` / `This collection expresses AutoFilter settings` / `ref (Cell or Range Reference)` / `Reference to the cell range to which the AutoFilter is applied` / `Parent Elements customSheetView (18.3.1.25); filter (18.10.1.33); table (18.5.1.2); worksheet (18.3.1.99)` / `CT_AutoFilter`）
- **★`ref` 框的是“整个数据集”不是“某一列”**：示例 `ref="B3:E8"` 把表头与数据一起圈住；筛选条件不写在 `ref` 上，而是按列进子元素 `filterColumn`。
- **★四个父位＝四种作用域**：`worksheet`（整表筛选）、`table`（表对象自带筛选）、`filter`（定义名称的高级筛选）、`customSheetView`（自定义视图里存的一份筛选）。同一套条件换个挂点就换作用范围。
- **★`filterMode` 不是开关**（r1373C-2）：它只是“本表有筛选在开”的状态；要开筛选必须写 `autoFilter` 本体，清完筛选 `filterMode` 归零。
- **子元素三件**：`filterColumn`（逐列条件）、`sortState`（筛选后排序）、`extLst`。
- **提升层**：工具（ref／父位）／工作流（模板预置筛选、表对象筛选）／可复用 Skill（“筛选没生成”归因：只写了 filterMode）。触发词：autoFilter、ref、筛选、filterMode。

## r1377C-2 · `filterColumn` 的 `colId` 是筛选区内零基列号；无条件列不写该元素；按钮可见性两旗标（来源：Microsoft Learn《FilterColumn 类》spreadsheet.filterColumn 148,471B，2026-12-16 r1377C 实拉复核；逐串命中 `The filterColumn collection identifies a particular column in the AutoFilter range` / `If a column in the AutoFilter range has no criteria specified, then there is no corresponding filterColumn collection expressed for that column` / `colId (Filter Column Data)` / `Zero-based index indicating the AutoFilter column to which this filter information applies` / `hiddenButton (Hidden AutoFilter Button)` / `showButton (Show Filter Button)` / `merged with another cell, the filter button can be hidden`）
- **★`colId` 从 `autoFilter/@ref` 左边界起算**：`ref="B3:E8"` 时 `colId="1"` 指第二列（D 列），既不是工作表列号也不是绝对列号；照绝对列号写会筛错列。
- **★“某列没有 `filterColumn`”≠“整表没筛选”**：原文“该列没条件就不为该列写条目”。所以缺席只说明该列未设条件，判有无筛选要看 `autoFilter` 是否存在。
- **★按钮两旗标别同时写**：`hiddenButton`＝隐藏该列筛选按钮；`showButton`＝按钮是否可见，原文举例“按钮所在格与别的格合并时可隐藏、不绘制”。按意图选一个。
- **★条件族五选一**：`colorFilter`／`customFilters`／`dynamicFilter`／`filters`／`iconFilter`／`top10`，同一列不要叠两种条件类型。
- **提升层**：工具（colId 基准与缺席语义）／工作流（按列筛选模板一次写对）／可复用 Skill（“筛选筛错列”归因）。触发词：filterColumn、colId、hiddenButton、showButton。

## r1377C-3 · `border` 的八方位子元素、两个对角线旗标与 `outline` 的区域外框语义（来源：Microsoft Learn《Border 类》spreadsheet.border 147,051B，引 ISO/IEC 29500-1 §18.8.6–18.8.44，2026-12-16 r1377C 实拉复核；逐串命中 `Expresses a single set of cell border formats (left, right, top, bottom, diagonal)` / `Color is optional. When missing, 'automatic' is implied` / `Parent Elements borders (§18.8.5); dxf (§18.8.14); ndxf (§18.11.1.4); odxf (§18.11.1.6)` / `bottom (Bottom Border) §18.8.6` / `end (Trailing Edge Border) §18.8.16` / `horizontal (Horizontal Inner Borders) §18.8.25` / `start (Leading Edge Border) §18.8.37` / `vertical (Vertical Inner Border) §18.8.44` / `diagonalDown` / `starting at the top left corner of the cell and moving down to the bottom right corner` / `diagonalUp` / `starting at the bottom left corner of the cell and moving up to the top right corner` / `applied only to outside borders of a cell range` / `CT_Border`）
- **★与绘图侧的六线段不同**（对照 r1374A-1 的 `a:lnL/lnR/lnT/lnB/lnTlToBr/lnBlToTr`）：这里不是“每条边一个线对象”，而是一个 `CT_Border` 同时描述八个方位，多加的两个是区域内框 `horizontal`/`vertical` 与方向敏感的前后缘 `start`/`end`。
- **★子元素是八个方位不是四个**：`left`/`right`/`top`/`bottom` 之外还有 `start`（前缘）/`end`（后缘）、`horizontal`（区域内横线）/`vertical`（区域内竖线）；只写四边框会漏掉区域内框，合并出来的表格看着“缺线”。
- **★`start`/`end` 与 `left`/`right` 的区别是书写方向**：`start`＝Leading Edge、`end`＝Trailing Edge，随从左到右/从右到左翻转；需要“永远在物理左边”就用 `left`。
- **★对角线是两个独立布尔**：`diagonalDown`＝左上→右下，`diagonalUp`＝左下→右上，两个都 true 就是交叉 X；它们依赖 `diagonal` 子元素给出线型，只写旗标不写 `diagonal` 不会画线。
- **★`outline=true` 把四边框只应用到区域外框**：原文 `applied only to outside borders of a cell range`；想让一整块区域只有外圈有线，靠它，而不是逐格判断边缘。
- **★颜色缺省＝automatic**：原文 `Color is optional. When missing, 'automatic' is implied`，别按“没颜色就是无色”理解。
- **★父位含差分格式**：`borders`（样式表边框集合）、`dxf`／`ndxf`／`odxf`（条件格式与表样式的差分格式），同一段 XML 语义在三处复用。
- **提升层**：工具（八方位/两旗标/outline）／工作流（区域外框、交叉删除线式表头）／可复用 Skill（“表格缺竖线”“外框加不上”归因）。触发词：border、diagonalUp、diagonalDown、outline、start、end、单元格边框。

## r1466A-3 · 大表先给公式感知的区域骨架，细节按需展开（来源：arXiv 2611.03705《Compact Formula-Aware Spreadsheet Abstraction》，2026-10-30 提交，2026-12-20 r1466A 实拉；双键判重 `2611.03705` 0 · `R1C1` 仅命名约束命中 · `同构区域` 0）

- **★表格喂给模型前先做"公式感知的紧凑抽象"**：把大片同构区域压成 **位置 + 类型 + R1C1 公式模式 + 少量边界值**，而不是逐格文本。同构区域先由算法检测出来（连续同型行列块），再序列化。
- **★顺序很关键**：**抽象先行**（先给区域骨架），需要细节时才提交具体单元格内容——很多查询只靠抽象就能答，答不了时再取细节，token 自然省下来。
- **★收益口径**：50 个表格查询用例上，抽象层单独即可回答部分查询；需要细节时也显著降低提交量，同时提高处理可靠性与准确率（论文口径为"减少 token 消耗 + 提升可靠性"，未给统一百分比）。
- **★判据**：读大表先问"这张表有几种同构区"——按区域建骨架（范围地址、列类型、公式模式、首尾样本值），把"逐格罗列"降级为按需展开；给模型看 R1C1 相对公式（`=RC[-1]*1.13`）比看绝对地址更能表达"整列同规则"。
- **判重**：仓库内 R1C1 仅出现在"像单元格地址的名称是硬错误"这一命名约束里，与"读表抽象"不同轴；与"表格分块"类条目重叠约 35%，增量 ≥40% 故保留。**提升层**：工作流（读表顺序）／可复用 Skill（区域骨架描述格式）。**触发词**：R1C1 模式、同构区域、边界值、抽象先行、按需展开、省 token 读表。

## r1467B-2 · 结构化分析的可信度看证据路径：路径缺失就拒答，换表形态要复算（来源：arXiv 2608.24145《TrustDABench》，2026-12-20 实拉 abs 摘要）
- **★可信的结构化分析 = "问题→证据"路径成立，而不是答案长得对**：TrustDABench 把可信度拆成两个可诊断问题——①**路径不存在时会不会拒答或要求澄清**；②**同一证据换成另一种表格形态后结论是否保持**。→ 判据：动手算之前先写出证据路径（问题 → 哪张表/哪列/哪些行 → 聚合口径），写不出就拒答或问一句，不许"先跑个数再解释"。
- **数字（防自欺）**：19 个扰动算子生成 **2,340** 条人工核验实例、评测 8 个模型；最佳可靠性平均 **MRS 仅 24.21%**（GPT-5.5），最佳鲁棒性仍有 **9.10%** 平均 ASR（Claude-Sonnet-5）。→ 结论：结构化数据分析远未到"能直接信"的水平，别把一次跑通当能力。
- **★三类系统性失败要主动查**：①**很少发现互相冲突的证据**（同一指标两个来源打架时不报警）；②**沿"可执行但无支撑"的路径继续算**（公式能跑、口径没依据）；③**对改变观测边界/跨表关系的扰动敏感**（筛选范围、连接键、汇总粒度一变就翻）。
- **可执行的三条自检**：同一问题至少在**两种表形态**下复算（透视↔明细、宽表↔长表）；关键指标给出**口径句**（范围、时间窗、去重规则）；发现冲突先停并列出冲突项，不选一个继续算。
- **提升层**：工作流（证据路径先行）/ 可复用 Skill（三失败自查清单）。触发词：证据路径、可执行但无支撑、观测边界、跨表关系、表形态复算、口径句。

## r1469C-1 · 表图抽数：先结构与角色，算术交给执行器

- **★表格提取不是"识别文字"，是"恢复结构 + 认出角色"**：DenTab 的口径是必须同时恢复 rows / columns / **merged cells** / headers，并解释 line items、**subtotals**、totals 这些角色——而且是带拍摄伪影的真实单据（2,000 张裁剪表图、2,208 问、11 类：检索 / 聚合 / 逻辑一致性；16 个系统 = 14 VLM + 2 OCR 基线）。→ 判据：从表图抽数，先输出"结构清单（合并区、表头层级）+ 角色标注（明细/小计/合计）"，再谈取数；跳过角色标注就会把小计当明细加总。
- **★结构识别得再准，也算不对数——给金标表也一样**：论文的结论是 `strong structure recovery does not consistently translate into reliable performance on multi-step arithmetic and consistency questions`，而且**这些算术失败在喂入金标 HTML 表后依然存在**。→ 判据：模型读完表后**不要让它心算**；把算术拆出来交给确定性执行（Python/公式），模型只负责"选哪几列、按什么口径"。
- **★Table Router Pipeline（可照抄的形态）**：VLM 产出三样东西——基准答案、结构化表表示、受约束的 table program；再由规则执行器在解析后的表上做精确计算。**无需训练**，只靠"让模型出程序、让执行器算数"。→ 判据：任何"多步算术"的表格问答，答案必须由一个可复算的程序产生，模型的原生数字只能当交叉校验。
- **判重**：`2604.16099` 0 · `DenTab` 0；与 `wb-xlsx-delivery` r1466A-3（读表先出区域骨架）不同轴（那条讲"怎么把表压给模型"，本条讲"抽出来的表怎么保证算对"），与 r1467B-2（证据路径）重叠约 35%。**提升层**：工作流（下标→角色→程序→执行）／工具（table program + 执行器）。**触发词**：合并单元格、小计合计角色、算术路由、table program、金标表也会算错。

## r1073B · 表格引擎三条硬语义：命令式撤销 / 就绪门 / 快照≠交换格式（来源：github `dream-num/univer` README 51,661B / `4a67febdfdcd`，2026-12-04 r1073B 实拉；逐串命中 `Inserting a row inside a filter range changes both the base content and the filter range; undo needs to restore both` / `Each feature supplies its own changes and undo data, and the command composes their execution and history` / `Wait for formula controllers before editing a newly created workbook` / `getCurrentLifecycleStage()` / `LifecycleStages.Steady` / `workbook.save()` returns a JSON snapshot containing the workbook and its registered plugin data / `restore the snapshot instead of creating a blank workbook` / `Snapshot persistence is separate from XLSX import and export`）

- **★一次编辑改了"内容 + 某特性的元数据"时，两份状态必须同改同撤销；所以局部改动不能用整块覆盖代替**：在筛选区内插入一行，**基础内容和筛选范围同时变**，撤销必须把两者都还原——**每个特性各自提供自己的变更与撤销数据，由命令统一合成执行与历史**。→ 判据：**"值对了"不等于"表对了"**——`ws['A1:D10'] = values` 这类整块重写会绕过条件格式、合并锚点、筛选范围、数据校验各自持有的元数据，表面数字对、结构已被清；**改哪格写哪格，批量也按单元格落**，需要跨特性改动时先列出"哪些特性会被牵连"，再决定是否可逆。**提升层**：工作流（最小改动面）/ 可复用 Skill（改写的原子性判据）。

- **★"实例创建成功"不是就绪：等引擎自报进入 Steady 阶段再读写，否则公式控制器还没注册**：官方示例在编辑新建工作簿前**显式等待 `getCurrentLifecycleStage() >= LifecycleStages.Steady`**，否则监听 `LifeCycleChanged` 直到该阶段；就绪后公式改动才会自动重算。→ 判据：**就绪信号要来自引擎的阶段/事件，不是"对象拿到了""进程起来了"**——过早写入会把公式当字符串存下，或算出空值；无头链路同理：**转换/recalc 的完成判据是"产物可读且重算结果已应用"，不是进程退出码**（与 §一 的"退出码 0 不等于干净"配对：那条查错误，本条查时序）。**提升层**：工具（就绪判据）。

- **★持久化存引擎快照（含各插件注册的数据），恢复时原样加载；快照格式与交换格式（XLSX 导入导出）是两条链**：`workbook.save()` 返回的是**包含工作簿与已注册插件数据的 JSON 快照**；下次加载应**用该快照恢复，而不是新建空白再回填**；官方明确**快照持久化与 XLSX 导入导出相互独立**。→ 判据：**模板复用=复制原文件/原快照再改，不是"新建空白 + 逐格回填"**——图表、条件格式、透视、宏、外部链接缓存这些非单元格资产没有"格子"可回填，只能在原载体里活着；**工作态与交付态分开存**：工作态保留全量，导出只保证交换语义，交付前必须打开导出件核对这些资产是否还在（配合 §三 的 `.xlsm` 保宏、外部链接先抄值）。**提升层**：工作流（模板复用与持久化分层）/ 工具（导出验收项）。

## r1472A-2 · 模板填充靠三段修复：定位到区域→回滚脏模板→重新接地可写槽（来源：arXiv 2610.04437 CRAFT/FormFillBench）

- **来源**：arXiv 2610.04437《CRAFT: An Agentic Spreadsheet Form Filling System with Template Awareness》（abs 200 实拉，2026-12-20 r1472A；逐串判重 `FormFillBench` 0 · `2610.04437` 0 · `可写槽` 0）
- **★模板填充的失效不是"填错值"，是"早期编辑把模板改脏"**：covering labels or misaligning fields in early edits 会让后续每一步判断都建立在错位的表上。原文明说这是 template structure preservation 问题，不是抽取准确率问题。
- **★三段修复链（可照搬）**：检测到错误 → **把错误定位到具体区域** → **必要时回滚被破坏的模板状态** → **重新接地可写槽位**，然后才继续后续编辑。四件事的顺序不能换：不先回滚就在脏状态上叠加修复，只会越修越乱。
- **★"可写槽位"要显式建模**：Rectangle-Aware Slot Grounder 提议哪些单元格可写，配上 label–slot hints 与 **protected regions** 约束后续编辑。→ 填表前先声明三张集合：**可写槽 / 标签与表头保护区 / 完全不动区**；没有这三张集合，"别改坏模板"只能靠模型自觉。
- **数字**：FormFillBench 327 个表单、两轨（Instruction-Only / Multi-File），pair accuracy 相对最强基线 **+8.51pp / +23.38pp**；去掉结构裁决或槽位重接地各自掉分。
- **判据**：① 修表用**区域级**（指定单元格矩形）修，禁止"整表重生成"——重生成是唯一能保证改坏模板的动作；② 一旦发现表头/标签被改，先回滚到模板基线再继续，不许在脏表上做二次修复；③ 交付前把三张集合与实际改动逐一对照，落在保护区里的任何改动都算失败。
- **提升层**：工作流（填表状态机：定位→回滚→重接地→继续）／工具（区域级修复原语）。触发词：CRAFT、FormFillBench、protected regions、slot re-grounding、模板污染。

## r1127C · 表格里三个「存进去就不是那个数」的层：日期系统 / 双精度 / 容器上限（来源：Microsoft Learn 浮点与规格页、MS-XLSB 产品行为、Document Foundation OOXML 迁移文档、openpyxl/n8n 官方页，2026-12-06 r1127C 实拉逐字）

> 与 §一「公式必须真算」分工：那条管**算没算**，本条管**存进去的还是不是你写的那个值**；与 §三「读写陷阱」分工：那条管 openpyxl 的缓存与合并格，本条管文件格式与数值表示本身的边界。

- **★1900 日期系统里有一个不存在的 2 月 29 日，且日期基准是 1899-12-30 不是 1900-01-01**。Microsoft Learn 归档逐字：「Excel uses January 1, 1900 as the base date, meaning January 1, 1900 is stored as '1'. The problem is that **1900 was not a leap year** ... Unfortunately this bug occurs because, **February 29, 1900 is actually treated as a date** when the indexes are calculated. This means that **every date after February 29, 1900 is off by one**」；Document Foundation 的 OOXML 迁移文档逐字：「The base date for this system is 00:00:00 on **December 30th, 1899**, which has a serial date-time of 0 ... to preserve compatibility with Lotus 1-2-3 ... the serial date arithmetic must include a **phantom February 29, 1900**」；Microsoft `[MS-XLSB]` 产品行为条也记「treat this value as the **non-existent date February 29, 1900**」。→ 判据：① 自己按「1900-01-01 = 1」做序列号↔日期换算，会在 1900-03-01 之后整体差一天；② 还有 **1904 日期系统**（Mac  legacy），同一串数字在两套系统下差 **4 年零 1 天**，读文件必须先读工作簿的 `date1904` 标志再换算；③ 只做 2000 年以后的业务表通常不受影响，但**一碰"工龄/账龄/合同起始日"的历史数据或跨系统导出就会静默错位**。**提升层**：工具（日期换算）/ 工作流（读文件先读日期系统）。
- **★Excel 只有 15 位有效数字，超出部分在写入时就没了，不是显示问题**。Microsoft 官方逐字：「although Excel can store numbers from 1.79769313486232E308 to 2.2250738585072E-308, it can only do so **within 15 digits of precision**」；示例 A1=1.2E+200、B1=1E+100、C1=A1+B1 的结果仍等于 A1，`IF(A1=C1)` 返回 TRUE；另一例 `0.000123456789012345 + 1` 得 `1.00012345678901`。→ 判据：① 18 位订单号/身份证/银行卡号写进数值格，**后 3 位在文件里已经不存在**，任何"读出来再格式化"都救不回；② 大整数超过 2^53 后相邻整数不可区分，做计数/对账会莫名差 1；③ 金额做等值比较必须先 `ROUND(x,2)`，不能直接 `==`。**提升层**：工具（数值落盘类型选择）。
- **★0.1 在二进制里是无限循环小数，浮点误差会以"差一点点"的形式出现在汇总行**。官方逐字：「the fraction 1/10 ... in binary format becomes ... 0001100110011100110011 (and so on) ... rounded down by approximately **-2.8E-17**」；`=(43.1-43.2)+1` 按 15 位小数显示为 `0.899999999999999`。同页给出两种补救：`ROUND` 与「**Set precision as displayed**」，后者「forces the value of each number in the worksheet to be the **displayed value**」。→ 判据：**`Precision as displayed` 是破坏性开关**——打开后所有数被永久截成显示精度，模型里再改格式也回不来；交付模型绝不建议用户开。汇总差异优先用 `ROUND` 在**比较处**收敛，不要全局改精度。**提升层**：工作流（误差收敛位置）。
- **★CSV/文本导入默认会把长数字"猜"成数值，`Read As String` 是保真的唯一开关**。n8n Spreadsheet File 官方逐字：`Read As String`「This toggle enables you to **parse all input data as strings**」，`RAW Data`「skip the parsing of data」。→ 判据：含编号/邮编/带前导零的编码，**读入即按字符串**，否则 `00123` 变 `123`、`1E+17` 变科学计数；写出后**回读一次断言类型仍是 str 且逐字相等**（不是看单元格长得像）。**提升层**：工具（导入类型）/ 工作流（回读断言）。
- **★容器上限要在生成前校验，超限不是报错而是静默截断或另存失败**。Microsoft 官方规格逐字：工作表「**1,048,576 rows by 16,384 columns**」；单元格「**32,767 characters**」；文件名长度「**218 characters** - This includes the file path」；计算规格里「Earliest date allowed for calculation: **January 1, 1900** (January 1, 1904, if 1904 date system is used)」。→ 判据：① 行数接近上限时先分表，别等写到最后一行才发现丢数据；② 单格超 32,767 字符（长文本/JSON 塞一格）会被截；③ 工作表名 31 字符上限与禁用字符 `: \ / ? * [ ]` 要在命名时校验，否则库会抛错或自动改名导致下游引用断。**提升层**：工具（预检）/ 可复用 Skill（交付前校验清单）。
- **★"时间"是"天"的小数，秒不是整数单位**。由官方浮点机制直接推出：一天 = 1.0，1 秒 = 1/86400（二进制不可精确表示），故把 `00:00:01` 累加 86400 次不等于 1.0。→ 判据：**时长汇总先统一到整数秒/毫秒再换算**，不要用 `SUM` 直接累加时间格式单元格后判等；跨天工时（24:00 以上）还要确认格式是 `[h]:mm` 而不是 `hh:mm`，否则显示回绕成 0。**提升层**：工作流（时间口径）。


## r1475C-2 · 表格任务拆成"在哪改 / 改什么 / 怎么改"三段，先看工作簿与可用接口再写代码；只加"接地接口"不训练也能把 4B 模型从 13.5% 提到 29.2%（来源：arXiv 2611.26069《SheetAlign: Grounded Interaction and Stage-Isolated Learning for Spreadsheet Agents》，2026-11 提交；2026-12-20 r1475C 实拉摘要；逐串判重 `2611.26069` 0 · `SheetAlign` 0 · `stage-isolated` 0）

- **原文拆法**：把表格操作按**三个阶段**隔离——**在哪操作（where）/ 改什么（what）/ 怎么实现（how）**；配套两个接地手段：**任务引导的检查（inspect workbook）** 与 **API grounding**（把可用操作接口摆给模型），让生成代码锚在"真实工作簿观察 + 真实可用接口"上，而不是凭想象写 pandas 片段。
- **可迁移的硬数字**：**只加"接地的任务接口"、不做任何训练**，Qwen3-4B 在 SpreadsheetBench 上平均准确率 **13.5% → 29.2%**；再加阶段隔离学习与"**执行一致性**"选程序（多个候选程序跑出的工作簿状态一致才采用），到 **32.8%**（SpreadsheetBench）与 **30.1%**（Domain-Spreadsheet）。
- **判据（让模型改表/写表）**：① 先把工作簿**读成结构化摘要**（sheet 名、表头、数据区范围、公式区、合并单元格），再让模型决定改哪里；② 把**允许调用的接口清单**（openpyxl / pandas 的具体函数与限制）写进任务书，禁止自由发挥；③ 三问分开问，不要一句"帮我处理这个表"——在哪（sheet/区域）、改什么（列/公式/格式）、怎么改（接口与顺序）；④ 生成多个候选程序时，用**执行后的工作簿状态是否一致**做选择器：一致=可信，不一致=回到"改什么"重问；⑤ 交付前比对关键单元格的值与格式（不是只比文件能打开）。
- **边界**：数字是 SpreadsheetBench / Domain-Spreadsheet 上的平均准确率，任务类型偏"按指令改表"，不含开放式建模；32.8% 仍是低绝对值，说明表格自动化远未到可放任的程度。
- **提升层**：工作流（三段式任务书 + 执行一致性选择器）／工具（工作簿结构化摘要与接口白名单）。


## r1476A-1 · 见 SKILL.md 同名节（正文未下沉，归档指针）

- 正文保留在 `SKILL.md` 同名小节；此处登记节号保持归档索引完整，腾行时整段下沉至此。

## r1477B-1 · 见 SKILL.md 同名节（正文未下沉，归档指针）

- 正文保留在 `SKILL.md` 同名小节；此处登记节号保持归档索引完整，腾行时整段下沉至此。

## r1483C-2 · 见 SKILL.md 同名节（正文未下沉，归档指针）

- 正文保留在 `SKILL.md` 同名小节；此处登记节号保持归档索引完整，腾行时整段下沉至此。
