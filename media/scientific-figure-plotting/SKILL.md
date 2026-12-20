---
name: scientific-figure-plotting
display_name: 论文科研绘图（Python / matplotlib 单路线）
display_name_en: Scientific Figure Plotting (Python / matplotlib only)
description: >-
  只用本机已有 Python（matplotlib + numpy + Pillow，不装 Origin 也不装第三方包）把实验数据做成论文/期刊级科研图的单路线技能：先跑 scripts/check-env.ps1 确认绘图栈（READY/PARTIAL/BLOCKED）→ scripts/figstyle.py 读 CSV/TSV/TXT/XLSX（标准库 csv+zipfile，无需 pandas/openpyxl）→ 报列含义与单位、推荐图型并等确认 → apply_style 套期刊样式（Arial / Microsoft YaHei、8–9 pt、PDF 嵌 TrueType 文字可编辑）→ figure_size 按期刊栏宽（89/183 mm）排版、label_panels 加 A/B/C 标号、palette 给 Okabe–Ito / Tol 色盲安全配色 → save_figure 导出 PDF/SVG/PNG/TIF → verify_figure.py 反读验收（毫米尺寸、DPI、字体对象、SVG 文字数与重叠候选）。含图型选型表（折线/误差棒/柱/箱线/小提琴/直方图/ECDF/散点/热图/多面板）、硬边界（不造假、不自动拟合/平滑/显著性）、与 visio/PPT/数据报告等技能分工。触发词：科研绘图、论文配图、matplotlib 论文图、期刊配色、组图拼版、多面板、误差棒图、箱线图、小提琴图、热图、XPS 图、XRD 图、光谱图、DSC、NMR、ROC、PR 曲线、SHAP、桑基图、Python 绘图。
version: 1.1.0
agent_created: true
module: PI
modules: PI,KI
---

# 论文科研绘图（Python / matplotlib 单路线）

> **v1.1.0 重定版（2026-12-20）**：用户决定「只根据已有的 Python 方案做」——Origin/EditaPlot 路线下线，只在 `references/knowledge-base.md` §2–§3 留档，不再执行、不再要求装 Origin。本机实测可用栈：豆包沙箱 Python 3.13.16（64 位）+ numpy 2.5.5 + matplotlib 3.11.2 + Pillow 13.0.0 + cycler 0.12.1；**没有 pandas / scipy / seaborn / openpyxl / statsmodels**。`scripts/check-env.ps1` 实测输出 `ROUTE_PYTHON = READY`；`scripts/selftest.py` 实测 `SELFTEST OK`（PDF/PNG/SVG 三件套反读 0 警告 0 失败）。

## 一、开工：先过环境闸（只读）

- 命令：`powershell -ExecutionPolicy Bypass -File scripts/check-env.ps1`（对每个解释器调用 `scripts/check_env.py` 取版本与包清单，不装任何东西）。
- 判读：`ROUTE_PYTHON = READY` 才能承诺出图；`PARTIAL`（缺 numpy/matplotlib/PIL 之一）先说明缺什么，不许假装能画；`BLOCKED` 直接说本机没有 Python。
- 只用 `numpy + matplotlib + Pillow + 标准库`；不要 `import pandas / scipy / seaborn / openpyxl`（本机缺失会直接 ImportError）。

## 二、工具箱（`scripts/`，全部离线可跑）

| 文件 | 干什么 | 用法 |
|---|---|---|
| `figstyle.py` | 期刊样式 / 配色 / 读表 / 导出 | `from figstyle import apply_style, palette, read_table, figure_size, label_panels, save_figure` |
| `verify_figure.py` | 导出文件反读验收 | `python verify_figure.py out/fig1 --min-text 6`（可给 base 名或具体文件；`--json` 出机器可读） |
| `selftest.py` | 端到端冒烟：合成数据 2 面板图 → PDF/PNG/SVG → 反读 | `python selftest.py`，末行 `SELFTEST OK` 即环境可用 |
| `check-env.ps1` + `check_env.py` | 只读环境闸 / 解释器与包版本 | 见 §一；`scripts/check_env.py` 也可用 `python` 单跑 |

`figstyle.py` 关键函数：

- `apply_style(base=9, zh=False, font=None)`：返回实际选中字体；`zh=True` 优先 Microsoft YaHei / SimHei，英文默认 Arial（从已装字体里挑第一个可用的）。设置 `pdf.fonttype=42`、`svg.fonttype='none'`——PDF 嵌 TrueType、SVG 保留 `<text>`，两边都还能改字。
- `palette("okabe-ito", n)`：Okabe–Ito 8 色（色盲安全）；另有 `tol-bright` 7 色、`tol-muted` 10 色、`grayscale`。连续色标用 matplotlib 自带 `viridis / cividis / Blues / RdBu_r / coolwarm`（见 `RECOMMENDED_CMAPS`）。n 超过色数直接报错，不静默循环。
- `read_table(path)`：`.csv/.tsv/.txt`（自动嗅探分隔符、跳过 `#` 注释）与 `.xlsx` 第一张表（zipfile + ElementTree 读 sharedStrings，只读）；返回 `(headers, float ndarray，空/NA 记 NaN)`。
- `figure_size(width_mm=89, height_mm=None, ratio=0.75)`：按毫米给 figsize；单栏 85–90 mm、1.5 栏 ~120 mm、双栏 180–190 mm。
- `label_panels(fig, axes, labels=None)`：左上角 A/B/C 粗体标号（axes-fraction 坐标，不裁切）。
- `save_figure(fig, outbase, formats=("pdf","png"), dpi=300)`：自动建目录；TIFF 用 LZW 压缩；默认 `bbox_inches="tight"` 裁白边（实测宽度会小于 figsize），需严格等于栏宽时传 `bbox_inches=None` 并配合 `fig.subplots_adjust(...)`。
- `clean_axes(ax)`：可选去上/右框、无框图例、浅灰网格。

## 三、标准工作流（顺序不能反）

1. 跑 `check-env.ps1` → 拿 `ROUTE_PYTHON` 结论。
2. `read_table` 读入 → 报「表头 / 行数 / 缺失值 / 每列单位」；列含义不清先问，不猜。
3. 提 1–3 种图型 + 配色 + **逐列用途**（主要证据 / 辅助 / 仅计算 / 不画），并声明不会自动做的计算（平滑 / 拟合 / 显著性 / 误差从哪来）。
4. 用户确认后才写脚本渲染；脚本存到输出目录，可复现。
5. `save_figure(..., formats=("pdf","png","svg"))` → `verify_figure.py <base> --min-text N` → 看实际渲染图（PNG）。
6. 交付：脚本 + PDF/SVG/PNG（+TIF）+ 验收输出；任一 FAIL 不交付。

## 四、图型选型表

| 数据/目的 | 首选 | 备注 |
|---|---|---|
| 连续 x → y，趋势 | 折线 / 误差带（`fill_between`） | 误差带注明是 SD / SEM / CI；不擅自平滑 |
| 分组均值 ± 误差 | 柱 + `errorbar` / 点图 | 柱状图不截断 y 轴；写明 n 与误差类型 |
| 组间分布比较 | 箱线 / 小提琴 / 抖动散点 | 展示个体点就叠加 jitter |
| 单变量分布 | 直方图 / 密度 / ECDF | ECDF 不用分箱，样本少优先 |
| 两变量关系 | 散点 + 趋势线 | 趋势线若为拟合，先说明模型与是否带 CI |
| 相关矩阵 | 热图 `imshow` + colorbar | 色标范围固定、标出数值 |
| 多组 × 多条件 | 分组柱 / 热图 / 小多面板 | 面板间共享 y 轴时说明 |
| 组成 | 堆叠柱 / 面积 | 类别 ≤5 再用饼/环 |
| 多面板论文组图 | `plt.subplots` + `label_panels` | 按 §五 栏宽拼版，图间留白统一 |

学科约定（不为好看让路）：XPS 结合能轴高→低反向、强度 a.u.；XRD 强度 a.u.、2θ 单位 °；热图必须带 colorbar 与量纲；正负值用发散色标（`RdBu_r` / `coolwarm`）且 0 对齐。

## 五、期刊版式默认值（脚本里可改）

- 图宽：单栏 85–90 mm，1.5 栏 ~120 mm，双栏 180–190 mm（先 `figure_size()` 定尺寸再画）。
- 字号：正文标签 8–9 pt，刻度 7–8 pt，面板标号 10 pt 粗体；全文同角色同字号。
- 线：轴框 0.8 pt，数据线 1.2–1.5 pt，刻度朝内、上下左右都有刻度（`tick_in=True`）。
- 字体：英文 Arial（本机实测可用）；中文 `apply_style(zh=True)` 选中 Microsoft YaHei（实测可渲染无豆腐块）。一份稿子只用一种字体族。
- 导出：PDF/SVG 矢量 + PNG 300 dpi（≥300；线图可 600）；TIFF 用 LZW；PDF 文字可选中。
- 图例：无框；误差棒写清类型与 n；显著性不手标星号，需统计检验先向用户确认。

## 六、硬边界

1. **不造假**：不补列、不编观测、不编重复点；不自动平滑、删离群、补峰、算误差、拟合、做显著性检验、换算带隙/寿命——结果要么用户提供，要么先列出公式并确认。
2. **先确认再画**：列名 / 单位 / 列用途 / 图型 / 不会做的计算，用户确认后渲染；数据换了重新确认。
3. **参考图只影响图形语法与安全样式**：不复制参考图里的数据、文字、Logo、水印，不把参考图嵌进成图。
4. **交付必须反读**：`verify_figure.py` 0 FAIL + 实际看图；不能只看「代码跑完了」。
5. **合规**：只用本机已有 Python 与 matplotlib；不下载来源不明的「破解/便携版」软件仓。
6. **缺包就换写法**：没有 pandas → `csv` / `read_table`；没有 scipy → 不写依赖 scipy 的统计/拟合，改 numpy 或先问用户；没有 seaborn → matplotlib 直接画。
7. **不假装调用 Origin**：本技能不产出 `.opju`，用户要 Origin 可编辑工程文件时如实说明不在本技能范围。

## 七、与本库既有技能的分工

| 需求 | 走谁 |
|---|---|
| 实验数据 → 期刊科研图（Python / matplotlib） | **本技能** |
| 参考图 / 已有 .vsdx → 可编辑 Visio 图 | `media/visio-image-rebuilder` |
| 自然语言 → Visio .vsdx | `media/auto-visio-helper` |
| 图片 → 元素级可编辑 PPTX | `media/image-to-editable-pptx` |
| AI 生图 / 海报 / 插画 | `media/wb-visual-gen` |
| 汇报 PPT | `media/wb-ppt-production` |
| 业务数据分析报告里的图表三通道（表格/Mermaid/XlsxWriter） | `engineering/data-insight-analysis` |
| HTML 可视化报告 | `writing/visual-report-html` |
| 论文写作 / 润色 / 逻辑 | `writing/thesis-logic` · `writing/academic-deai-polish` 等 |

## 八、避坑（v1.1.0 实测）

- 本机 `python` 是豆包 `sandbox_runtime` 别名（3.13.16，64 位），不是系统 Python；本技能按「已有 Python」直接用它，但交付里要如实写明是沙箱 Python 出图。
- `check-env.ps1` 用 `where.exe python` 兜底发现解释器（Windows PowerShell 5.1 的 `Get-Command` 会漏掉 PATH 里的项）。
- matplotlib 3.11 + `svg.fonttype='none'` 实测 SVG 里是 31 个 `<text>`（可继续编辑）；`pdf.fonttype=42` 实测 PDF 4 个 font 对象、文字可选。
- `selftest.py` 实测：`figure_size(183,70)` 经 tight bbox 导出为 PDF/SVG 151.3×68.3 mm、PNG 1786×806 px @300 dpi，反读 3 文件 0 警告 0 失败；`read_table` 实测读通 `.csv` 与自制 `.xlsx`（中文表头「浓度/吸光度」）；`apply_style(zh=True)` 实测选中 Microsoft YaHei 并成功渲染中文标题。
- 若报字体警告，多为字体名不存在——`apply_style()` 已从已装字体里挑第一个可用项。
- 逐仓事实、Origin 旧路线存档、检索式见 `references/knowledge-base.md`。