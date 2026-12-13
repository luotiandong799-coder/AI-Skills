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
