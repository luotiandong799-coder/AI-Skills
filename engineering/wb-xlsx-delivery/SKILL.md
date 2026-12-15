---
name: wb-xlsx-delivery
description: >-
  Excel 交付硬门（本地 .xlsx/.xlsm/.csv 的生成、改写与验收）。当用户要求"做张表/改这个 Excel/加公式/做财务模型/把 CSV 转 xlsx/核对表里的数"时使用。
  覆盖：公式必须真算（openpyxl 写出的是无缓存值的字符串）、recalc 退出码 0 不等于没问题、函数兼容白名单与 `_xlfn.` 前缀、禁用 XLOOKUP/SORT/FILTER 类溢出函数、外部链接会被抹掉、data_only 两遍读、合并单元格只写左上锚点、.xlsm 保留 VBA、财务模型四色与百分比存分数、假设单格引用不硬编码。引擎语义：跨特性改动要命令式撤销、局部改不整块覆盖、等引擎 Steady 再读写、模板复用复制原文件而非重建空白（快照≠XLSX 交换格式）。
  不适用：飞书在线表格（走 sheet）；纯数据分析不出表格文件（走 `engineering/data-insight-analysis`）。
version: 1.3.0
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

## r1073B · 表格引擎三条硬语义：命令式撤销 / 就绪门 / 快照≠交换格式（来源：github `dream-num/univer` README 51,661B / `4a67febdfdcd`，2026-12-04 r1073B 实拉；逐串命中 `Inserting a row inside a filter range changes both the base content and the filter range; undo needs to restore both` / `Each feature supplies its own changes and undo data, and the command composes their execution and history` / `Wait for formula controllers before editing a newly created workbook` / `getCurrentLifecycleStage()` / `LifecycleStages.Steady` / `workbook.save()` returns a JSON snapshot containing the workbook and its registered plugin data / `restore the snapshot instead of creating a blank workbook` / `Snapshot persistence is separate from XLSX import and export`）

- **★一次编辑改了"内容 + 某特性的元数据"时，两份状态必须同改同撤销；所以局部改动不能用整块覆盖代替**：在筛选区内插入一行，**基础内容和筛选范围同时变**，撤销必须把两者都还原——**每个特性各自提供自己的变更与撤销数据，由命令统一合成执行与历史**。→ 判据：**"值对了"不等于"表对了"**——`ws['A1:D10'] = values` 这类整块重写会绕过条件格式、合并锚点、筛选范围、数据校验各自持有的元数据，表面数字对、结构已被清；**改哪格写哪格，批量也按单元格落**，需要跨特性改动时先列出"哪些特性会被牵连"，再决定是否可逆。**提升层**：工作流（最小改动面）/ 可复用 Skill（改写的原子性判据）。

- **★"实例创建成功"不是就绪：等引擎自报进入 Steady 阶段再读写，否则公式控制器还没注册**：官方示例在编辑新建工作簿前**显式等待 `getCurrentLifecycleStage() >= LifecycleStages.Steady`**，否则监听 `LifeCycleChanged` 直到该阶段；就绪后公式改动才会自动重算。→ 判据：**就绪信号要来自引擎的阶段/事件，不是"对象拿到了""进程起来了"**——过早写入会把公式当字符串存下，或算出空值；无头链路同理：**转换/recalc 的完成判据是"产物可读且重算结果已应用"，不是进程退出码**（与 §一 的"退出码 0 不等于干净"配对：那条查错误，本条查时序）。**提升层**：工具（就绪判据）。

- **★持久化存引擎快照（含各插件注册的数据），恢复时原样加载；快照格式与交换格式（XLSX 导入导出）是两条链**：`workbook.save()` 返回的是**包含工作簿与已注册插件数据的 JSON 快照**；下次加载应**用该快照恢复，而不是新建空白再回填**；官方明确**快照持久化与 XLSX 导入导出相互独立**。→ 判据：**模板复用=复制原文件/原快照再改，不是"新建空白 + 逐格回填"**——图表、条件格式、透视、宏、外部链接缓存这些非单元格资产没有"格子"可回填，只能在原载体里活着；**工作态与交付态分开存**：工作态保留全量，导出只保证交换语义，交付前必须打开导出件核对这些资产是否还在（配合 §三 的 `.xlsm` 保宏、外部链接先抄值）。**提升层**：工作流（模板复用与持久化分层）/ 工具（导出验收项）。

## r1127C · 表格里三个「存进去就不是那个数」的层：日期系统 / 双精度 / 容器上限（来源：Microsoft Learn 浮点与规格页、MS-XLSB 产品行为、Document Foundation OOXML 迁移文档、openpyxl/n8n 官方页，2026-12-06 r1127C 实拉逐字）

> 与 §一「公式必须真算」分工：那条管**算没算**，本条管**存进去的还是不是你写的那个值**；与 §三「读写陷阱」分工：那条管 openpyxl 的缓存与合并格，本条管文件格式与数值表示本身的边界。

- **★1900 日期系统里有一个不存在的 2 月 29 日，且日期基准是 1899-12-30 不是 1900-01-01**。Microsoft Learn 归档逐字：「Excel uses January 1, 1900 as the base date, meaning January 1, 1900 is stored as '1'. The problem is that **1900 was not a leap year** ... Unfortunately this bug occurs because, **February 29, 1900 is actually treated as a date** when the indexes are calculated. This means that **every date after February 29, 1900 is off by one**」；Document Foundation 的 OOXML 迁移文档逐字：「The base date for this system is 00:00:00 on **December 30th, 1899**, which has a serial date-time of 0 ... to preserve compatibility with Lotus 1-2-3 ... the serial date arithmetic must include a **phantom February 29, 1900**」；Microsoft `[MS-XLSB]` 产品行为条也记「treat this value as the **non-existent date February 29, 1900**」。→ 判据：① 自己按「1900-01-01 = 1」做序列号↔日期换算，会在 1900-03-01 之后整体差一天；② 还有 **1904 日期系统**（Mac  legacy），同一串数字在两套系统下差 **4 年零 1 天**，读文件必须先读工作簿的 `date1904` 标志再换算；③ 只做 2000 年以后的业务表通常不受影响，但**一碰"工龄/账龄/合同起始日"的历史数据或跨系统导出就会静默错位**。**提升层**：工具（日期换算）/ 工作流（读文件先读日期系统）。
- **★Excel 只有 15 位有效数字，超出部分在写入时就没了，不是显示问题**。Microsoft 官方逐字：「although Excel can store numbers from 1.79769313486232E308 to 2.2250738585072E-308, it can only do so **within 15 digits of precision**」；示例 A1=1.2E+200、B1=1E+100、C1=A1+B1 的结果仍等于 A1，`IF(A1=C1)` 返回 TRUE；另一例 `0.000123456789012345 + 1` 得 `1.00012345678901`。→ 判据：① 18 位订单号/身份证/银行卡号写进数值格，**后 3 位在文件里已经不存在**，任何"读出来再格式化"都救不回；② 大整数超过 2^53 后相邻整数不可区分，做计数/对账会莫名差 1；③ 金额做等值比较必须先 `ROUND(x,2)`，不能直接 `==`。**提升层**：工具（数值落盘类型选择）。
- **★0.1 在二进制里是无限循环小数，浮点误差会以"差一点点"的形式出现在汇总行**。官方逐字：「the fraction 1/10 ... in binary format becomes ... 0001100110011100110011 (and so on) ... rounded down by approximately **-2.8E-17**」；`=(43.1-43.2)+1` 按 15 位小数显示为 `0.899999999999999`。同页给出两种补救：`ROUND` 与「**Set precision as displayed**」，后者「forces the value of each number in the worksheet to be the **displayed value**」。→ 判据：**`Precision as displayed` 是破坏性开关**——打开后所有数被永久截成显示精度，模型里再改格式也回不来；交付模型绝不建议用户开。汇总差异优先用 `ROUND` 在**比较处**收敛，不要全局改精度。**提升层**：工作流（误差收敛位置）。
- **★CSV/文本导入默认会把长数字"猜"成数值，`Read As String` 是保真的唯一开关**。n8n Spreadsheet File 官方逐字：`Read As String`「This toggle enables you to **parse all input data as strings**」，`RAW Data`「skip the parsing of data」。→ 判据：含编号/邮编/带前导零的编码，**读入即按字符串**，否则 `00123` 变 `123`、`1E+17` 变科学计数；写出后**回读一次断言类型仍是 str 且逐字相等**（不是看单元格长得像）。**提升层**：工具（导入类型）/ 工作流（回读断言）。
- **★容器上限要在生成前校验，超限不是报错而是静默截断或另存失败**。Microsoft 官方规格逐字：工作表「**1,048,576 rows by 16,384 columns**」；单元格「**32,767 characters**」；文件名长度「**218 characters** - This includes the file path」；计算规格里「Earliest date allowed for calculation: **January 1, 1900** (January 1, 1904, if 1904 date system is used)」。→ 判据：① 行数接近上限时先分表，别等写到最后一行才发现丢数据；② 单格超 32,767 字符（长文本/JSON 塞一格）会被截；③ 工作表名 31 字符上限与禁用字符 `: \ / ? * [ ]` 要在命名时校验，否则库会抛错或自动改名导致下游引用断。**提升层**：工具（预检）/ 可复用 Skill（交付前校验清单）。
- **★"时间"是"天"的小数，秒不是整数单位**。由官方浮点机制直接推出：一天 = 1.0，1 秒 = 1/86400（二进制不可精确表示），故把 `00:00:01` 累加 86400 次不等于 1.0。→ 判据：**时长汇总先统一到整数秒/毫秒再换算**，不要用 `SUM` 直接累加时间格式单元格后判等；跨天工时（24:00 以上）还要确认格式是 `[h]:mm` 而不是 `hh:mm`，否则显示回绕成 0。**提升层**：工作流（时间口径）。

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