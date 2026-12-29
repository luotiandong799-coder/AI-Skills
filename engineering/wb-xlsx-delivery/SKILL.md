---
name: wb-xlsx-delivery
description: 生成、改写与验收本地 .xlsx/.xlsm/.csv：强制公式重算验值、兼容白名单禁用溢出函数、保护 VBA 与合并锚点。适用：做表、改 Excel、加公式、财务模型或 CSV 转 xlsx。不适用：在线表格或纯数据分析不出表格文件（转 data-insight-analysis）。
version: 1.23.4
module: EI
modules: EI,VI
agent_created: true
sources:
- anthropics/skills·skills/xlsx/SKILL.md（8,584B，2026-11-08 r715B 实拉逐字读）
---

# wb-xlsx-delivery（Excel 交付硬门）

**一句话**：交出去的表必须"打开就能重算、算出来的数是对的、别人改输入还能跟着变"。以下每条都是这条的失败模式。

## 一、公式必须真算（硬门）

- openpyxl 写公式只写**字符串**，**没有缓存值** ⇒ 任何读缓存值的下游（pandas、`data_only=True`、大多数预览器）看到的都是 `None`。**写完必须重算一次**（LibreOffice 无头重算 / 脚本 `recalc.py`）。
- **`errors_found` 的退出码是 0**：**干净退出不等于干净工作簿**，必须读返回的 JSON `status` 与 `total_errors`。JSON 里出现 `error` 键（而不是 `status`）才表示"根本没算"。
- **绿色 recalc 只证明公式"能算"，不证明"算对"**：off-by-one 区间、引用错行都会安静地产出错误数字。**先写 2–3 条公式核对取值，再铺满整张表**。

## 二、函数兼容白名单

| 类别 | 规则 |
|---|---|
| 优先 | Excel 2007 及更早：`SUMIFS` / `INDEX` / `MATCH` / `IFERROR` / `SUMPRODUCT`，无需前缀 |
| 需前缀 | `_xlfn.TEXTJOIN` / `_xlfn.CONCAT` / `_xlfn.IFS` / `_xlfn.SWITCH` / `_xlfn.MAXIFS` / `_xlfn.MINIFS`——裸写一律 `#NAME?` |
| **禁用** | `XLOOKUP` / `XMATCH` / `SORT` / `FILTER` / `UNIQUE` / `SEQUENCE`：运行时算不了；且溢出数组无 spill 元数据，只有左上角有值，**recalc 仍报 0 错误** ⇒ 用 `INDEX/MATCH` 查，排序/筛选/去重在 Python 里做完再写单元格 |
| 识别 | 算不了的公式被写回时**会变小写**，是 `#NAME?` 旁边的快速指纹 |

## 三、读写陷阱

- **读模型要两遍**：`data_only=True` 给缓存值但公式没了；默认给公式但没值。一遍拿不到两样。
- **`data_only=True` 后再 save 是破坏性的**——公式被永久替换成字面值。
- **刚写过的文件用 `data_only=True` 读全是 `None`**：先 recalc；公式结果为空串 `""` 也读成 `None`。
- **合并单元格只写左上锚点**，其余是只读 `MergedCell`。
- **`.xlsm` 不带 `keep_vba=True` 会丢宏**。
- **带空格的工作表名在跨表引用里必须加引号**：`='Assumptions Inputs'!$B$5`，否则 `#VALUE!`。
- **外部链接会被抹掉**：`='[1]Returns Analysis'!$B$2` 的 `[1]` 指向另一个文件；openpyxl 保存剥掉缓存值，重算时解析失败写 `#NAME?` 并删链接 ⇒ **保存前先把这些单元格的值抄出来**。

## 四、财务模型约定（用户未另行指定时）

- **四色**：蓝 `0,0,255`＝硬编码输入/情景杠杆；黑＝公式；绿 `0,128,0`＝跨表链接；红 `255,0,0`＝跨文件链接；黄底 `255,255,0`＝关键假设/待填格。
- **数字**：货币 `$#,##0` 且单位写进表头（`Revenue ($mm)`）；零显示 `-`；负数括号；百分比 `0.0%` 且**存分数**（存 15 会显示 1500.0%）；倍数 `0.0x`；年份存文本。
- **结构**：每个假设单独一格并被公式引用（`=B5*(1+$B$6)`，**不要** `=B5*1.05`）；**每个预测期公式保持一致**（中途中改一格是最常见的静默错误）；分母加零保护。
- **假设与硬编码数要写在读者看得见的地方**（单元格批注或表尾相邻格），有来源就写来源（文件/页码/链接），来自用户就直说。

## 五、交付前检查

1. recalc 过、`status=success`、`total_errors=0`（不是只看退出码）？
2. 抽样 2–3 条公式手工核对过取值？
3. 有没有用到禁用函数或被写回的 `#NAME?`/小写公式？
4. 公式都是公式、没有 Python 算好后写死的数值？
5. 表名/列名/公式与用户原话逐字一致（"按你的设计算别的"也算失败）？
6. 合并单元格、`.xlsm` 宏、跨表引用加引号都处理了？
7. 表头单位、百分比存分数、零与负数格式对？

## 六、反模式

- 只在 Python 里算好再写数值 ⇒ 输入一变全表错。
- 看到 recalc 退出码 0 就交付。
- 用 `XLOOKUP`/`FILTER` 图省事 ⇒ 交付即坏且报 0 错误。
- 直接 `data_only=True` 打开再保存 ⇒ 公式全丢。

## r1073B · （全文已下沉至 references/knowledge-base.md 同名小节，r1472 预算下沉）

## r1127C · （全文已下沉至 references/knowledge-base.md 同名小节，r1475A）

## r1295C-3 · 公式"算过"之后还有三件事：not_computed 的连带语义（全文见 references/knowledge-base.md）
## r1361B-1 · 共享字符串是一张“工作室级索引表”：`v` 是下标不是文本，删条目要整体重排（正文见 `references/knowledge-base.md` §r1361B-1；来源：Microsoft Learn《Working with the shared string table》2,617B、《How to: Insert text into a cell in a spreadsheet document》6,803B（均引 ISO/IEC 29500），2026-12-15 r1361B 实拉；逐串命中 `A package shall contain exactly one Shared String Table part` / `contains one occurrence of each unique string that occurs on all worksheets in a workbook` / `the cell then reference the string by index` / `count="6" uniqueCount="5"` / `cell.CellValue = new CellValue(index.ToString())` / `cell.DataType = ... CellValues.SharedString` / `using the shared string table is not required to create a valid SpreadsheetML file` / `space` `attribute of the` `text` `element is set equal to` `preserve`；全库 `sharedStrings` 0 / `uniqueCount` 0）

## r1361B-2 · 公式格里的 `<v>` 是“上次算过的缓存”，不是你要写的结果（正文见 `references/knowledge-base.md` §r1361B-2；来源：Microsoft Learn《Working with formulas》1,952B（引 ISO/IEC 29500），2026-12-15 r1361B 实拉；逐串命中 `The CellValue (`<v/>`) element, stores the cached formula value based on the last time the formula was calculated` / `This allows the user to postpone calculation` / `You do not have to specify the value` / `it is the responsibility of the Open XML reader to compute the value`；全库既有 r1295C-3 已管“改公式要删缓存 `<v>`”，本条只补“生成端该不该写 `<v>`”）

## r1361B-3 · 工作表有两个身份键：`sheetId` 管包内唯一，`r:id` 管指向（全文见 references/knowledge-base.md）
## r1362B-1 · 条件格式是“工作表级规则 + 样式表里的 dxf”，不是给单元格刷色（全文见 references/knowledge-base.md）
## r1362B-2 · 数据验证的合法组合是硬约束；公式里不许用表结构化引用（全文见 references/knowledge-base.md）
## r1362B-3 · 图表是独立部件：数据以“字面缓存”存进 chart part，源表只是可选的 externalData（正文见 `references/knowledge-base.md` §r1362B-3；来源：Microsoft Learn《How to: Insert a chart into a spreadsheet document》37,324B、《ChartSpace 类》26,961B 与 [MS-ODRAWXML]《CT_ChartData》1,556B，2026-12-16 r1362B 实拉；逐串命中 `adds a new DrawingsPart object ... appends it to the worksheet` / `adds a new ChartPart object, appends a new ChartSpace object` / `appends a NumberLiteral object to the Values collection` / `externalData: ... the data can be linked, pointing to a spreadsheet in another file` / `the data can be embedded, contained in a separate part within the same XML package` / `This element is not used by a spreadsheet application`；全库 `ChartPart` 0 / `NumberLiteral` 0 / `externalData` 0）

## r1363B-1 · 透视表是「工作簿拥有缓存、工作表拥有视图」的四件套，缓存可被多张表共用（全文见 references/knowledge-base.md）
## r1363B-2 · 缓存字段的值池：重复值走索引引用，唯一值才内联；记录值数必须等于字段数（全文见 references/knowledge-base.md）
## r1363B-3 · 透视表单元格只是显示缓存，能否离线刷新看 `saveData`/`refr（全文见 references/knowledge-base.md）
## r1364B-1 · 表是独立部件：`displayName` 与 `definedName（全文见 references/knowledge-base.md）
## r1364B-2 · 结构化引用：三类说明符都要成对括号，列头当纯文本，特殊字符要双括号（全文见 references/knowledge-base.md）
## r1364B-3 · 定义名称的合法边界：像单元格地址的名字直接算错误（全文见 references/knowledge-base.md）
## r1365B-1 · 冻结与拆分共用 `xSplit`/`ySplit`，同一属性两套单位（全文见 references/knowledge-base.md）
## r1365B-2 · 列宽是“字符数×数字宽+5 像素”换算出来的，不是像素也不是英寸（全文见 references/knowledge-base.md）
## r1365B-3 · 单元格格式是“两层索引 + 每组一个 apply 开关”（全文见 references/knowledge-base.md）
## r1366B-1 · 数据验证的“提示框位置”是表级、不是格级；一条规则可挂多区域（全文见 references/knowledge-base.md）
## r1366B-2 · `imeMode` 只在中文/日文/韩文环境生效，其余环境回落到（全文见 references/knowledge-base.md）
## r1366B-3 · 排序记录里的 `ref` 是“整个数据区”，不是“排序列”（全文见 references/knowledge-base.md）
## r1367B-1 · 单元格“锁定/隐藏”是单元格级属性，不保护工作表就一律不生效（全文见 references/knowledge-base.md）
## r1367B-2 · 打印网格线要“两个开关同时为真”，默认不打印（全文见 references/knowledge-base.md）
## r1367B-3 · 手工分页符的 `brk/@id` 是“断在它下面那一行之前”，行号从 0（全文见 references/knowledge-base.md）
## r1368B-1 · 行高住在 `sheetFormatPr` 且单位是磅（全文见 references/knowledge-base.md）
## r1368B-2 · 批注是“每张表一个独立部件 + 自带作者表”，作者按 0 起索引引用（与）（全文见 references/knowledge-base.md）
## r1368B-3 · 超链接三个入口分工：外部目标走 `r:id` 关系、表内跳转走（全文见 references/knowledge-base.md）
## r1369B-1 · 一条 `col` 管一段列：`min`/`max` 是区间端点（全文见 references/knowledge-base.md）
## r1369B-2 · `pageSetup` 里三组“谁压谁”：`fitTo*` 压（全文见 references/knowledge-base.md）
## r1369B-3 · 表头页脚的四个开关里，两个是“布尔假就丢弃整个子元素”，不是“不显示”（全文见 references/knowledge-base.md）
## r1369B-4 · 打印网格线要两个开关同时为真；打印选项与打印机设置是两个部件（全文见 references/knowledge-base.md）
## r1370B-1 · Excel 页边距的单位是“英寸的小数”，不是 Word 的 twips（全文见 references/knowledge-base.md）
## r1370B-2 · 分级显示的汇总行/列方向：`summaryBelow` /（全文见 references/knowledge-base.md）
## r1370B-3 · 分级符号显不显示，以视图为准：`sheetView/@showOutlin（全文见 references/knowledge-base.md）
## r1370B-4 · 列宽与分级的两条“只记汇总值”规则，加 `zeroHeight（全文见 references/knowledge-base.md）
## r1371B-1 · 一个工作簿能存多份 `sheetView`，但打开时只加载最后一份（全文见 references/knowledge-base.md）
## r1371B-2 · 缩放两档语义不同：`zoomScale` 管当前视图（全文见 references/knowledge-base.md）
## r1371B-3 · 四个容易反着写的显示开关：`showZeros（全文见 references/knowledge-base.md）
## r1371B-4 · `workbookView` 的窗口尺寸全用 twips（全文见 references/knowledge-base.md）
## r1372B-1 · 工作簿级的图片自动压缩默认是开：`autoCompressPictures（全文见 references/knowledge-base.md）
## r1372B-2 · 自定义视图 `customSheetView` 是一整套"预设状态包（全文见 references/knowledge-base.md）
## r1372B-3 · 批注框跟不跟单元格走，由 `commentPr/anchor（全文见 references/knowledge-base.md）
## r1373C-1 · “缩放到一页”是两层开关：`sheetPr/pageSetUpPr/@fi（全文见 references/knowledge-base.md）
## r1373C-2 · `sheetPr/@enableFormatConditionsCalcu（全文见 references/knowledge-base.md）
## r1373C-3 · 打印设置分两半：`pageSetup` 上的分辨率/份数只是“本次打印参数（全文见 references/knowledge-base.md）
## r1374C-1 · 外部引用的三个入口在同一个部件里：`externalBook`（外部工作）（全文见 references/knowledge-base.md）
## r1374C-2 · `externalBook` 把“表名 / 命名链接 /（全文见 references/knowledge-base.md）
## r1374C-3 · `externalBook/@id` 是关系 ID，真实路径写在（全文见 references/knowledge-base.md）
## r1375C-1 · `sst` 的两个计数必须成对出现，且 `uniqueCount（全文见 references/knowledge-base.md）
## r1375C-2 · 注音提示 `rPh` 有三个父元素（`si`／`is`／`text`）（全文见 references/knowledge-base.md）
## r1375C-3 · 已下沉（全文见 references/knowledge-base.md）
## r1376C-1 · `definedNames` 是工作簿级名称集合：名字可跨表、可代表常量与公式，且不能与单元格地址撞名（正文见 `references/knowledge-base.md` §r1376C-1；来源：Microsoft Learn《DefinedNames 类》《DefinedName 类》spreadsheet.definednames 200/12,064 字＋spreadsheet.definedname 200/14,087 字，2026-12-16 r1376C 实拉；逐串命中 `This element defines the collection of defined names for this workbook` / `Names are available to any sheet` / `A compliant producer or consumer considers a defined name in the range A1-XFD1048576 to be an error` / `LOG10 is always a cell reference, LOG10() is always formula` / `localSheetId="2"`；全库 `definedNames` 2（均为附录/留痕，技能正文 0）、`localSheetId` 2）

## r1376C-2 · `mergeCells` 里格式与内容一律存在左上格，合并只是区域声明（正文见 `references/knowledge-base.md` §r1376C-2；来源：Microsoft Learn《MergeCells 类（mergeCells）》spreadsheet.mergecells 200/12,023 字，2026-12-16 r1376C 实拉；逐串命中 `This collection expresses all the merged cells in the sheet` / `The formatting and content for the merged range is always stored in the top left cell` / `<mergeCell ref="C2:F2"/>` / `Parent Elements worksheet (§18.3.1.99)` / `CT_MergeCells`；全库 `mergeCell` 0）

## r1376C-3 · `sheetFormatPr` 的默认列宽是算出来的，默认行高带 `customHeight` 开关（正文见 `references/knowledge-base.md` §r1376C-3；来源：Microsoft Learn《SheetFormatProperties 类（sheetFormatPr）》spreadsheet.sheetformatproperties 200/15,603 字，2026-12-16 r1376C 实拉；逐串命中 `defaultColWidth = baseColumnWidth + {margin padding (2 pixels on each side, totalling 4 pixels)} + {gridline (1pixel)}` / `Default row height measured in point size` / `Optimization so we don't have to write the height on all rows` / `True if defaultRowHeight value has been manually set`；全库 `sheetFormatPr` 2（附录/留痕）、`baseColWidth` 2、`defaultRowHeight` 2）

## r1377C-1 · `autoFilter/@ref` 是整个数据区的引用，筛选按列挂在 `filterColumn` 下，且它有四个父位（正文见 `references/knowledge-base.md` §r1377C-1；来源：Microsoft Learn《AutoFilter 类》spreadsheet.autoFilter 138,841B（引 ISO/IEC 29500），2026-12-16 r1377C 实拉复核；逐串命中 `AutoFilter temporarily hides rows based on a filter criteria` / `Reference to the cell range to which the AutoFilter is applied` / `<autoFilter ref="B3:E8">` / `Parent Elements customSheetView ... filter ... table ... worksheet` / `CT_AutoFilter`；全库 `autoFilter` 仅 r1373C-2 的 filterMode 语境、`CT_AutoFilter` 0）

## r1377C-2 · `filterColumn/@colId` 是“筛选区内零基列号”，没条件的列干脆不写 `filterColumn`（正文见 `references/knowledge-base.md` §r1377C-2；来源：Microsoft Learn《FilterColumn 类》spreadsheet.filterColumn 148,471B（引 ISO/IEC 29500），2026-12-16 r1377C 实拉复核；逐串命中 `identifies a particular column in the AutoFilter range` / `no corresponding filterColumn collection expressed for that column` / `Zero-based index indicating the AutoFilter column` / `whether the AutoFilter button for this column is hidden` / `merged with another cell, the filter button can be hidden`；全库 `colId` 0 / `filterColumn` 0 / `hiddenButton` 0）

## r1377C-3 · `border` 是“一组八方位边框 + 两个对角线旗标 + `outline` 只管区域外框”，父位含差分格式（正文见 `references/knowledge-base.md` §r1377C-3；来源：Microsoft Learn《Border 类》spreadsheet.border 147,051B（引 ISO/IEC 29500-1 §18.8.6–18.8.44），2026-12-16 r1377C 实拉复核；逐串命中 `Expresses a single set of cell border formats (left, right, top, bottom, diagonal)` / `When missing, 'automatic' is implied` / `Parent Elements borders (§18.8.5); dxf (§18.8.14); ndxf (§18.11.1.4); odxf (§18.11.1.6)` / `start (Leading Edge Border)` / `end (Trailing Edge Border)` / `horizontal (Horizontal Inner Borders)` / `diagonalDown` / `starting at the top left corner of the cell and moving down to the bottom right corner` / `diagonalUp` / `applied only to outside borders of a cell range` / `CT_Border`；全库 `border` 0 / `borders` 0 / `diagonal` 0）

## r1466A-3 · 大表先给公式感知的区域骨架，细节按需展开（全文见 references/knowledge-base.md）
## r1467B-2 · 结构化分析的可信度看证据路径：路径缺失就拒答，换表形态要复算（全文见 references/knowledge-base.md）
## r1469C-1 · 表图抽数：先结构与角色，算术交给执行器（全文见 references/knowledge-base.md）
## r1472A-2 · 模板填充靠三段修复：定位到区域→回滚脏模板→重新接地可写槽（全文见 references/knowledge-base.md）
## r1475C-2 · （全文已下沉至 references/knowledge-base.md 同名小节，r1476A）

## r1476A-1 · 复杂工作簿先做"数据探查"再答题：把物理 sheet 背后的逻辑表（全文见 references/knowledge-base.md）
## r1477B-1 · 造表按「状态转移／跨组件一致／带预算的修复」三轴自检，判最终工件不判中间步骤（全文见 `references/r1477B-1_表格构建三轴自检与预算式修复.md`，零丢失）；★修复要设预算：固定轮数「执行→读错→只改被报错点」，耗尽即如实报未修好，不许无限重试或静默交付。来源 arXiv 2611.40353；判重 `SheetCraft`/`budgeted repair` 全库 0；提升层 工作流／工具。

## r1483C-2 · 大表先给"紧凑公式感知抽象"再给细节：同质区用位置+类型+R1C1（全文见 references/knowledge-base.md）
