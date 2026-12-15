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