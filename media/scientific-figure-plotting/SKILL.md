---
name: scientific-figure-plotting
display_name: 科研绘图与专题地图（Python / matplotlib 单路线）
display_name_en: Scientific Figure Plotting (Python / matplotlib only)
description: 仅用本机 Python（matplotlib+numpy+Pillow+标准库）绘制期刊科研图与分级设色专题地图（choropleth），含环境校验、色盲安全配色与反读验收。适用：论文配图、误差棒/箱线/热图/光谱、GeoJSON/SHP 专题图。不适用：流程/架构图（转 visio-image-rebuilder 或 image-to-editable-pptx）。
version: 1.2.1
agent_created: true
module: PI
modules: PI,KI
---

# 论文科研绘图（Python / matplotlib 单路线）

> **v1.2.0 增补（2026-12-23，r1555A）**：新增纯 Python 分级设色专题地图能力（§r1555A，`scripts/choropleth_map.py`），承接抖音「豆包接入 ArcGIS 自动绘图」教程核验——本机无 ArcGIS Pro/ArcPy 且有 PolyForm 非商业许可约束，不装原仓，只按纯 Python 路线内化制图机制骨架。旧版说明：**v1.1.0 重定版（2026-12-20）**：用户决定「只根据已有的 Python 方案做」——Origin/EditaPlot 路线下线，只在 `references/knowledge-base.md` §2–§3 留档，不再执行、不再要求装 Origin。本机实测可用栈：豆包沙箱 Python 3.13.16（64 位）+ numpy 2.5.5 + matplotlib 3.11.2 + Pillow 13.0.0 + cycler 0.12.1；**没有 pandas / scipy / seaborn / openpyxl / statsmodels**。`scripts/check-env.ps1` 实测输出 `ROUTE_PYTHON = READY`；`scripts/selftest.py` 实测 `SELFTEST OK`（PDF/PNG/SVG 三件套反读 0 警告 0 失败）。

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
| `choropleth_map.py` | 纯 Python 专题地图（分级设色+同色排行条）：读 GeoJSON / SHP / CSV，自带写后色面片审计与 CLI | `python scripts/choropleth_map.py --help`；函数见 §r1555A |
| `selftest_map.py` | 专题地图端到端自测（Jenks 对拍/像素挖洞/SHP中文与删除槽位/0匹配拒画/反读） | `python scripts/selftest_map.py <输出目录>`，末行 `SELFTEST_MAP OK` |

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
| 行政区划/边界（shp/geojson）+ 指标表 → 专题地图 / 多专题批量图 | **本技能**（§r1555A `choropleth_map.py`） |
| 参考图 / 已有 .vsdx → 可编辑 Visio 图 | `media/visio-image-rebuilder` |
| 自然语言 → Visio .vsdx | `media/visio-image-rebuilder` |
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
- 专题地图 CLI 或函数脚本必须先切 `Agg` 后端：本机沙箱默认 TkAgg 会因缺 `init.tcl` 崩溃（r1555A 实测复现并修复）。
- 逐仓事实、Origin 旧路线存档、检索式见 `references/knowledge-base.md`。

## r1555A 专题地图（分级设色）纯 Python 路线

来源核验：抖音「豆包接入 ArcGIS 实现自动绘图」教程（视频 `7721710995731592410`）指向 `Jasper0122/CLI-Anything-Arcgis-Pro`（75★，PolyForm Noncommercial-1.0.0）。原仓必须有**已授权 ArcGIS Pro 3.4+（自带 ArcPy）**，实时控制还要 .NET 8 插件 + MCP；本机实测**无 ArcGIS Pro、无 arcpy、无 QGIS**，普通 Python 只有 numpy/matplotlib/PIL，且原仓代码非商业许可、不能照抄。故只学机制骨架，用 `scripts/choropleth_map.py` 纯 Python 落地（ArcPy 原仓原理与同类 MCP 仓见 `references/knowledge-base.md` §r1555A）。

### r1555A-1 连接覆盖率审计 + 写后色面片反读（防「SimpleRenderer 式静默降级」）

- **机制来源**：源仓 `cmd_map.py` 里 ArcPy `updateRenderer` 遇到坏数据源不报错、静默退回 `SimpleRenderer`；作者的对策是永不缓存 `sym.renderer`、改完再读 `lyr.symbology.renderer.type` 验证，且图层名精确匹配优先于通配。
- **纯 Python 等价铁律**：
  1. 画前查属性表与边界 `key` 的集合差：报 `n_matched_valid`、`n_null_values_in_table`、`n_unmatched_in_geom`（未匹配几何键）、`n_unused_table_keys`（表里有但图里没有）。**0 匹配直接 `ValueError: JOIN REFUSED` 拒画**，绝不把未匹配地区默认填 0 画成最低色阶。
  2. **缺测独立成类**：NaN / 空字符串 / 未匹配区县画成独立斜线灰块并单列「缺失/未匹配 (n)」图例，不混入数值分级。
  3. **写后反读渲染对象**：收集地图上全部多边形面片的实际 RGBA 集合（剔除缺测灰），断言「实际非灰色种数 == 实际用到的类数」。若用户请求的类全部塌成单色，直接 `MAP RENDER AUDIT FAILED` 抛错，不靠 exit code 0 交差。
- **图层/键匹配经验**：同名候选优先精确相等（`exact = [x for x in matches if x == target]`），通配兜底必须记录实际选中了谁。

### r1555A-2 多边形洞与岛屿绕向：matplotlib 没有 `fillrule`，靠「嵌套深度奇偶」挖洞

- **源码/文档实据**：pyshp 规范要求 shapefile **外环顺时针（shoelace signed area 为负）、内环逆时针**，读端靠绕向区分轮廓与洞；但 GeoJSON 数据常见外环 CCW 或绕向不规范，不能盲信文件原方向。
- **matplotlib 3.11 实测坑**：`PathPatch` **不接受 `fillrule` 参数**（传了报 `AttributeError`），内部固定非零环绕规则。实测：外环与内环异向时洞中心像素 alpha=0；把两环统一成同向后洞中心变成不透明实心色 `[255,0,0,255]`——**所有环一刀切归一化为同向绕向，会把湖心/内飞地填死**。
- **正确算法（`orient_rings_by_depth`）**：对单个要素的所有环算「包含它的其它更大环个数」即嵌套深度 `d`；`d` 偶数（外轮廓、湖心岛）统一为正面积 CCW，`d` 奇数（湖洞）统一为负面积 CW，再拼成一个复合 `Path` 交给非零环绕规则。优点：① 不怕 shapefile `parts` 里洞排在外环前面；② 不怕湖里套岛（深度 2 自动重新填色）；③ 不需要 shapely。
- **零依赖读 SHP 三坑**：只支持面类型 `5/15/25`（15/25 的 Z/M 坐标在点表之后，前 44 字节布局与 5 相同）；DBF 跳过 `*` 删除行时**必须先保留槽位再配对**（第 i 个几何槽对第 i 个 DBF 槽，先删行再配对会把后面的属性串给前面的区）；中文属性编码优先级 `显式参数 > .cpg 侧车 > DBF 头第 29 字节 LDID > utf-8→gb18030 探测回退`，并在返回 meta 里写明实际用的编码；字段名受 dBase ≤10 字符限制（`population_child` 常被截成 10 字节），`key` 不存在时报出全部可用字段名。

### r1555A-3 分级断点：加权 Fisher–Jenks 精确 DP + 重复值有效级数 + GVF 诚实上报

- **实现骨架**（不装需 C 编译的 `jenkspy`）：先对非 NaN 值做 `np.unique(return_counts=True)` 得「唯一值 + 权重」，用前缀和 `cs1=sum(wx)`、`cs2=sum(wx²)`、`cw=sum(w)` 把任意区间 SSE 降到 O(1)，再用 numpy 向量化内循环跑 `K_eff=min(k, 唯一值个数)` 段最优划分 DP。
- **断点语义**：`inner_breaks` 取「每一低类的最大值」（相邻唯一值严格递增，绝不撞车），归类用 `np.searchsorted(inner_breaks, v, side='left')`（即 `v <= inner_break` 归低类），避免边界值两边都能进或两头不靠；越界/极端值自然落首末类。
- **三条诚实规则**：① 请求 `k` 级但实际不同值不足（如 `[0,10,20]` 要 5 级）时，必须报 `requested_classes` 与 `effective_classes` 两个数；② 分位数法遇大量并列值导致断点重合时去重并同样报有效级数；③ 每次分级计算并写出 `GVF = 1 - SSE_total / SSM_total`（1 表示组内极紧凑；并列多类时低 GVF 如实展示），图例区间标签用**该类真实观测到的 min–max**（单值直接写单值），不写容易看着重叠的共享边界标签。支持 `NaturalBreaks` / `EqualInterval` / `Quantile`。

### r1555A-4 图面信息架构：地图与同色排行条、未投影经纬度不画假比例尺、中国地图合规

- **复刻视频展示效果**：左专题图 + 右 Top-N 水平排序条形图（`bar_topn=0` 可关）。排行条的 `bar` 颜色直接取该区县在地图上的**同一个类色 RGBA**，不另起色板；排序用原始数值、标签用 `label_field`（如区县名 `name`），连接键（如 12 位区划码 `adcode`）只做 join 不当人读标签。图例放地图正下方避免压住指北针；左右面板 `set_anchor('N')` 对齐顶部标题。
- **沙箱 Agg 铁律（Windows 本机实测坑）**：豆包 Windows 沙箱 Python 缺可用 Tcl（`init.tcl` 缺失），matplotlib 默认后端若为 TkAgg，直接 `import matplotlib.pyplot` 后 `plt.figure` 会抛 `_tkinter.TclError`。`choropleth_map.py` 在模块顶层（任何 pyplot 导入前）强制 `matplotlib.use('Agg')`；外部脚本若已提前导入 pyplot，也需先切 Agg。
- **投影诚实**：坐标范围落在经纬度域（`|lon|≤180`、`|lat|≤90`，**不设跨度上限**：中国全图经度跨度约 62°，仍是未投影经纬度）时，纵横比用 `ax.set_aspect(1/cos(mean_lat))` 校正东西向压缩，并**不画公里比例尺**（度不是米，未投影直接画 km 比例尺必错），脚注注明「经纬度未投影，未画公里比例尺」。有已投影米制坐标（不满足上式）才设 `aspect=1`，要精确比例尺需另按投影带宽计算。
- **中国地图合规红线**：涉及国界、省界等公开展示地图时，底图须来自官方标准地图或合规审图来源并标注审图号，不得拉伸/裁切/篡改国界与藏南/台湾/南海诸岛等法定边界表达；本技能只做数据可视化渲染，不自带也不伪造边界数据与审图号。
- **调用入口（CLI）**：`python scripts/choropleth_map.py --boundaries <a.shp或a.geojson> --csv <表.csv> --key adcode --label-field name --value child_pct --unit "%" --title "少儿人口占比" --method NaturalBreaks --classes 5 --cmap YlOrBr --bar-topn 10 --out out/map1`。多专题切换就换 `--value`、`--cmap`（如 Blues 老年、Greens 密度、Purples 收入）和 `--title` 批量跑，配色建议沿用单色系顺序色带（正向指标避免用发散色带）。验收跑 `python scripts/verify_figure.py <outbase> --json` 并看 PNG 实物图。

### r1555A-5 经纬度判定只看坐标域、不得设跨度上限（2027-01-01 回归）

- **根因**：`choropleth_map.py` 原判定为 `... and (xmax - xmin) < 60.0`，把经度跨度大于 60° 的真经纬度图（中国全图约 73–135°E，跨度约 62°）误判为已投影米制坐标，导致 `is_lonlat=False`、`aspect=1.0`、坐标轴标成 X/Y 且脚注写成「平面投影坐标」。
- **硬规则**：`_is_lonlat_bbox(xmin, ymin, xmax, ymax)` 只校验坐标范围同时落在 `-180≤xmin≤xmax≤180` 且 `-90≤ymin≤ymax≤90`（地图库亦以经纬度域判定），**不设跨度上限**；已投影米制坐标远超该域仍判 `False`。经纬度图继续用 `aspect=1/cos(mean_lat)` 并按 r1555A-4 标注未投影脚注。
- **回归命令**：

```bash
python3 media/scientific-figure-plotting/scripts/test_choropleth_lonlat.py
```
