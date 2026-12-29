# 知识库 · 论文科研绘图生态实拉核验（2026-12-20）

> 所有数字均来自 2026-12-20 通过 GitHub 工具实拉的仓库元数据与 README 正文；star/fork 是当日值，会随时间变化。未读到的字段一律标「未核实」。
> **v1.1.0（2026-12-20 第二轮）**：用户决定只按已有 Python 方案做——§2–§3 的 Origin / EditaPlot / Origin MCP 路线仅留档、不再执行；现行方案见 §7 与 `SKILL.md` 正文。

## 1. 触发来源（抖音截图）

- 截图文字：「教程：电脑版豆包切换到工作模式，指令：'帮我把GitHub上的hang-jin/editaplot的skil安装到技能库'然后就可以给数据和要求就好自动分析数据了 #origin #origin绘图 #自从我开始用豆包工作 #豆包工作 #自动化」，作者「生产力10倍」，104 赞。
- 核查结论：仓库真实、能力真实，但**有硬前提**——Windows 10/11 x64 实体机 + 已安装并授权的 Origin/OriginPro（2021–2026b 目标，上游实机基线 Origin 2024b）+ 64 位 Python 3.10–3.12；教程没说这些前提。

## 2. Origin 可编辑路线 · EditaPlot 系

| 仓库 | 星 / Fork | 许可 | 创建 / 最近推送 | 定位 | 事实与边界 |
|---|---|---|---|---|---|
| `hang-jin/editaplot` | 1492★ / 49 | Apache-2.0 | 2026-07-21 / 2026-12-20 | 上游；Codex Skill | 45 条绘图路线、10 组科研配色；输出 `<数据名>_EditaPlot_<时间>/`（`result.opju` + PNG/PDF/TIF + `origin_verify_report.json` 反读）；默认装 `$HOME\.codex\skills\editaplot`；不支持 Mac/Linux/WSL/虚拟机；13 个 open issues（未逐条核实）；totals 13 open issues |
| `chuspeeism/doubaoplot` | 48★ / 0 | Apache-2.0 | 2026-09-05 / 2026-10-24 | **豆包工作适配版**（基于上游 `4aa986f`） | 40 条路线、45 张示例图（比上游旧）；探测宿主目录（豆包 `%LOCALAPPDATA%\Doubao\User Data\Default\.doubao\agent_mode\workspace\.user_skills`、`~/.doubao/skills`、`~/.doubao-work/skills`、`~/.codex/skills`），可用 `EDITAPLOT_SKILL_DIR` 指定；45 图本地选择器 `http://127.0.0.1:17864/`（端口 17864/17865/17866 被占则给本地文件路径）；列出 17 类画不了的图；依赖 ~45MB、默认 PyPI 慢会切清华 TUNA/阿里云；2026-09-06 前版本有身份校验必现 bug；`豆包工作使用说明.md` 在仓库根 |
| `liushunqi8-hash/editaplot2026` | 102★ / 3 | Apache-2.0 | 2026-09-19 / 2026-12-17 | **仅 Origin 2026（10.30）** 实测的 fork | 41 条路线、48 张展示图；新增 SHAP 分栏双环 `shap_dashboard`、GSAS-II XRD Rietveld、高密度热力图、3D 双密度等；仍是 Codex Skill（`$HOME\.codex\skills`），不看豆包适配；0 open issues |
| `angelky7/editaplot-dsh` | 5★ / 0 | other（NOASSERTION） | 2026-09-02 / 2026-10-24 | DSH adapter（54KB） | 含 `editaplot_mcp_server.py`、`skills/`、`cordis.patch.yml`，依赖上游主仓；用户 DSH 插件路线为「本地化优先、能 skill 化就不装插件」，不优先 |
| `shiliu6488/agyplot` | 1★ / 0 | Apache-2.0 | 2026-12-15 / 2026-12-15 | Google Antigravity 适配版 | 45 图选择器 + 对象反读；仅 1★，未深入 |
| `neolxf/editaplot` | 0★ | Apache-2.0 | 2026-12-08（当日推 2026-12-20） | fork | 无描述，未深入 |
| `XSZ-xmy/editaplot` | 1★ | Apache-2.0 | 2026-07-22 / 2026-10-28 | 复制/fork | 未深入 |
| `hututu001/403orign-exclusive` | 0★ | Apache-2.0 | 2026-11-25 | 个人定制版 | 默认字体/坐标轴/双色渐变柱；未深入 |
| `icecrystal2/research-tools` | 0★ | Apache-2.0 | 2026-10-09 | 个人杂项（SciencePlots/Matplotlib + editaplot） | 未深入 |

上游 README 关键限制（逐条来自正文）：
- 目录：`skill/editaplot/`、`runtime/`、`tools/`、`tests/`、`docs/`、`examples/`、`assets/`、`release/`、`editaplot.cmd`；必须整仓。
- 命令：`.\editaplot.cmd setup` / `doctor` / `inspect` / `recommend` / `understand` / `palettes` / `plan` / `origin-smoke` / `render` / `verify`。
- 兼容目标 Origin 2021–2026b，实机基线 Origin 2024b 10.15.132 + Python 3.12.14 + Pillow 13.0.0。
- 数据边界：只读原始数据；不自动平滑/拟合/峰识别/显著性/物相识别/带隙/寿命/训练模型。
- 权限：普通使用不需要管理员、鼠标控制、DCOM/注册表/防火墙修改；某些宿主的隔离账户上下文会在调用 Origin 前停下，需对精确命令申请受限本地执行。

## 3. Origin 脚本 / MCP 路线（有 Origin 时可选）

| 仓库 | 星 / Fork | 许可 | 创建 / 最近推送 | 是什么 | 适配备注 |
|---|---|---|---|---|---|
| `leima-max/origin-pro-mcp-skill` | 242★ / 5 | MIT | 2026-05-15 / 2026-05-27 | MCP server（23 tools）+ publication-figure skill | 需先开 Origin Pro 2020+；依赖 `mcp`、`pywin32`、`Pillow`；只支持 Windows Python；8 个月没更新（最后 push 5 月） |
| `Ge-Shun/origin-mcp` | 189★ / 12 | MIT | 2026-05-26 / 2026-12-05 | 本地 MCP server（PyPI `origin-mcp`） | 需在 Origin 内装桥接 App 并点击 Start Bridge；目标 Origin 2026/2026b；仅监听 127.0.0.1 + 会话 token |
| `garethbeaumo/originlab-mcp` | 109★ / 6 | MIT | 2026-03-07 / 2026-11-02 | MCP server | 2 个 open issues（未核实） |
| `deliuou/originplot-skill` | 92★ / 5 | MIT | 2026-04-30 / 2026-08-02 | SKILL.md + `FigureSpec` 声明式 YAML 协议，外部 Python 用 `originpro` 包驱动 | 先出 FigureSpec → 用户确认 → 再写脚本出图；适合批量/模板化 |
| `Gerry2024-hub/...-python-origin-plotting-skill` | 81★ / 4 | MIT | 2026-04-30 | 24KB 小 skill（Python 驱动 OriginPro 绘图） | 很小，未细读 |
| `Fantasality/dsh-origin-plugin` | 59★ / 4 | MIT | 2026-08-15 / 2026-10-17 | DSH 插件，74 MCP 工具 | DSH 插件按用户治理原则不优先 |
| `Achuan-2/prism-plot` | 36★ / 3 | 未声明许可（搜索结果无 license 字段） | 2026-10-12 / 2026-12-03 | GraphPad Prism 自动化 skill（不是 Origin） | 只有装 Prism 才有用 |
| `zzc-2004/dsh-origin-handsoff` | 3★ | other | 2026-11-19 / 2026-12-19 | DSH 插件 116 MCP 工具 | 不优先 |
| `Yike-Ye/OriginLab-MCP` | 3★ | MIT | 2026-08-22 | 从 macOS/Linux 通过 SSH 驱动 Windows VM 里的 Origin | 场景是跨系统，本机不需要 |
| `jiahehu2000-lgtm/origin-scientific-plotting` | 5★ | MIT | 2026-10-08 / 2026-10-09 | Codex Skill，OPJU/PDF/EMF/可编辑 PPT | 小，未深读 |
| `LiX-Works/Origin_MCP-Skill_for_Scientific-Plots` | 2★ | MIT | 2026-10-10 | MCP + Skill | 小 |
| `wxxuan2000-gif/origin-mcp-kimi`、`somlate/originpro-mcp`、`gabzsi/originpro-mcp`、`zhiyaosu103/OriginPlotRelay`、`TheEarlyWinter/origin-mcp-transfer-kit`、`xinchun2018/dsh-origin-thesis`、`wanghui040127-ui/origin-ssh-mcp`、`XiaoLinOnly/origin-pro-mcp-setup`、`a1821216780/OriginProMCP`（0★空仓） | 0–2★ | 多为 MIT | 2026 | 各类 MCP/个人版 | 星低，仅列名 |

**已排除的疑似盗版/捆绑仓**：`labslong2003/origin-lab-originpro-2026`（189★，topics 堆砌 portable/crack 类词）、`NorthStarL0ng/origin-lab-origin-pro-2024`（184★）、`2202alejandro/OriginLab-OriginPro-workflow-templates`（61★，topics 含 trial-software）——不是 skill/自动化，且疑似盗版分发，不下载不复用。`GG-pro-viki/Origin`（147★，185MB，描述「origin相关的skill，exe，mcp等」，2026-07-13 后未更新）内容混杂未核实，不推荐。

## 4. Python/R 代码路线 · 同类科研绘图 skill

| 仓库 | 星 / Fork | 许可 | 创建 / 最近推送 | 核心 | 注意 |
|---|---|---|---|---|---|
| `Yuan1z0825/nature-skills` | 57714★ / 2947 | Apache-2.0 | 2026-04-24 / 2026-12-19 | 24 个技能的大库；其中 `nature-figure` 是 Python/R 投稿级科研图工作流（Results 级多面板证据架构、渲染时子图对齐门、最终 PDF 文字/图形碰撞审计、figures4papers 参考、AI 示意图草稿） | 安装的是整库或按 skill 选装（`npx skills add ... --skill nature-figure` + `nature-shared`）；README 带大量代充/星球等推广段，忽略即可；其它技能（润色/审稿/引用）与本技能不重叠 |
| `Dsadd4/AgentFigureGallery` | 227★ / 12 | MIT | 2026-05-01 / 2026-09-05 | 16,341 张 Nature 系参考候选（10 种图型）+ 浏览器画廊 + reference bundle | 最近推送 2026-09-05（约 3.5 个月未更新）；full-public 资产包在 HuggingFace（国内可能慢） |
| `Rimagination/easyplot` | 121★ / 5 | MIT | 2026-09-23 / 2026-12-20 | R ggplot2 默认 / Python 可选；335 核心色带 + 1202 ggsci 扩展；cvd/灰度筛查；地图（ggmapcn） | 默认问用户配色偏好；第三方色带各自许可 |
| `firefly-hefeng/scientific-figures` | 114★ / 2 | **无 license 字段（未核实有无 LICENSE 文件）** | 2026-12-13 / 2026-12-20 | 8 组 44 原色、分层 SVG/PDF/PNG、毫米级多面板拼版、`style_guard.py`/`layout_guard.py`/`batch_review.py` 验收 | 7 天 114★ 增长异常快；无许可→只准参考方法，不许整仓复制进库 |
| `yrui-cmd/Cell` | 156★ / 6 | MIT（个别成员含 Apache-2.0 衍生） | 2026-09-27 / 2026-12-18 | 1 总入口 + 17 成员；绘图相关：`cell-visualization-code`（Python/MATLAB 代码 + IEEE/Elsevier 版式）、`cell-data-figure`（先代码复现论文图再换真实数据）、`cell_su7`（图→可编辑 PPT/AI） | `cell-cns-figure`/`cell_su7`/`cell_su8` 有外部付费/额度；`cell_sci_magic` 是民俗娱乐，非科研 |
| `tysun1209/prl-style` | 22★ / 2 | 无 license 字段 | 2026-11-11 / 2026-12-12 | PRL-inspired 科学绘图 + 双语写作 skill | 未深读 |
| `YishuoHao/copyplot` | 18★ / 0 | MIT | 2026-08-15 | Codex skill：从图片复刻科研图（Python + Excel 示例数据） | 小（27KB），参考复刻思路 |
| `dazhiyang/scientific-plotting-skill` | 17★ / 2 | MIT | 2026-04-18 / 2026-04-22 | ggplot2 / plotnine，Wong+viridis，矢量 PDF | 4 月后未更新 |
| `Kkkakania/matlab-plotting-skill` | 14★ / 5 | MIT | 2026-05-30 / 2026-08-27 | MATLAB 科研图生成 + GPT 复核 + 可复现 | 需 MATLAB |
| `figurelabs-ai/figurelabs-plugins` | 12★ / 2 | MIT | 2026-09-17 / 2026-12-18 | FigureLabs 插件 + MCP + 可视化 skills | 插件形态，未深读 |
| `dazhiyang` 之外还有 `SailRain/scientific-plotting-skill`(7★, MATLAB)、`Archer-Ming/TediousPlotting-skills`(6★)、`rookieplayerjr/pygmt-plotting-skill`(6★, PyGMT 地图)、`YipanWei/Plot-skill`(5★)、`LINoone516/lino-agent-skills`(4★, 含 veusz-plot)、`Dhs2004/draw-skills-motivation_method`(8★, Excalidraw 科研图)、`ColourDyeing/nav-research-skills`(11★, 含科研绘图)、`cupcake777/viz-skills`(3★) | 3–11★ | 不一 | 2026 | 长尾 | 未深读 |
| `K-Dense-AI/scientific-agent-skills` | 61084★ / 5311 | MIT | 2025-10 / 2026-12-14 | 177 个科学 agent skills 大库（含 scientific-visualization 主题） | 是整库不是单技能；与本技能不同层（全学科） |

另：`mmaru02046/ColorManager`（56★，科研色卡管理桌面工具，不是 skill）；`tutusjtu/FigureBest`（146★，MATLAB 绘图美化软件，非 skill）。

## 5. 检索式（可复现）

用已接入 GitHub 工具 `search_repositories`（按 stars 排序），查询词：
`editaplot` · `originpro mcp` · `originlab OR originpro in:name,description,readme` · `scientific plotting skill` · `科研绘图 skill OR claude OR agent` · `matplotlib skill in:name,description,readme claude OR codex OR agent`。
结果：`editaplot` 命中 9 仓（全部为上游/适配/个人 fork）；Origin 相关命中 18+ 仓（MCP 为主）；科研绘图 skill 约 350 仓，取 star 前 20 深读。

## 6. 待核实 / 未深读

- `firefly-hefeng/scientific-figures` 是否有 LICENSE 文件——搜索结果无 license 字段，标「未核实（按无许可处理，只作方法参考）」。
- `hang-jin/editaplot` 13 个 open issues 内容、`doubaoplot` 1 个 open issue 内容——未逐条读。
- 各 MCP 仓库的实测可用性（需真机 Origin 才能验）——未验。
- 星数/推送时间为 2026-12-20 的 GitHub 返回值，后续会变。
- 本机环境实测（同一天）：`C:\Program Files\OriginLab`、`C:\Program Files (x86)\OriginLab`、注册表 `HKLM/HKCU \SOFTWARE\OriginLab`、COM `Origin.Application` / `Origin.ApplicationSI`、开始菜单快捷方式、`Origin*.exe`（C/D 浅层）——全部无；`python` 在本机是豆包 `sandbox_runtime` 别名（3.13.16 64-bit，含 matplotlib/numpy，非系统 Python）；无 `py` launcher；`ph_232hqbjnawh2\skills`、`~/.codex/skills`、豆包工作 `.user_skills` 存在；`check-env.ps1` 实测输出 `ROUTE_ORIGIN = BLOCKED`、`ROUTE_PYTHON = SANDBOX_ONLY`。
## 7. v1.1.0 Python 单路线重定版（2026-12-20 实测）

- 决策：用户「只根据已有的 py 方案做」→ 删去 Origin 前置条件，技能改为「本机已有 Python（matplotlib + numpy + Pillow）」单路线；`scripts/check-env.ps1` 重写为 Python 栈体检（不再查 Origin）。
- 本机实测栈（豆包 sandbox_runtime Python 3.13.16 64 位）：numpy 2.5.5 · matplotlib 3.11.2 · Pillow 13.0.0 · cycler 0.12.1 · PyYAML 6.0.5；**缺** pandas / scipy / seaborn / openpyxl / statsmodels / plotly。故读表用标准库 csv + zipfile/ElementTree 解析 .xlsx 第一张表，不依赖 pandas。
- 实测证据：`scripts/selftest.py` → `SELFTEST OK`（PDF/SVG 151.3×68.3 mm、PNG 1786×806 px @300 dpi、31 个 `<text>`、0 重叠候选、0 失败）；`read_table` 读通自制 .xlsx（中文表头「浓度/吸光度」，2×2 数据）；`apply_style(zh=True)` 选中 Microsoft YaHei 并成功渲染中文标题；`check-env.ps1` 输出 `ROUTE_PYTHON = READY`。
- 保留自其它 Python 方案的方法论（非复制代码，仅做法）：nature-figure 的「先确认证据架构 / 列用途再渲染 + 导出后审计」、easyplot 的「色带目录 + 色盲 / 灰度筛查」→ `palette()` 只收 Okabe–Ito / Tol / grayscale 三组公开色盲安全配色；scientific-figures 的「毫米级拼版 + style_guard / layout_guard 机检验收」（该仓无 LICENSE，仅参考方法）→ `figure_size()` 毫米定宽 + `verify_figure.py` 反读。
- 未做 / 边界：不做拟合 / 统计检验 / 平滑；不生成 `.opju`；xlsx 只读第一张表；PDF MediaBox 若被压缩则宽度回读缺失（仅警告）。

## r1555A ArcGIS Pro 自动绘图教程实拉核验与纯 Python 专题地图落地（2026-12-23）

### 8.1 触发与原始教程核查
- 抖音短链 `https://v.douyin.com/Q5i9UoQ_KLE/` 经 301 跳转解析为 `https://www.douyin.com/video/7721710995731592410`（视频 ID `7721710995731592410`，时长 14.838s，作者「蚕食清风」）。抽帧 15 张（1fps）画面：ArcGIS Pro 版式视图加载广东省边界底图，依次切换「少儿人口占比」（暖橙/红分级）「老年人口占比」（蓝色分级）等分级设色图与右侧排行榜面板，部分区县呈灰色留白（对应低值/空值浅色）与中间块状飞地/海域留白。
- 标题原文：`豆包接入ArcGIS实现自动绘图 教程：豆包电脑版切换到豆包工作模式，发送指令“帮我把github上Jasper0122/CLI-Anything-Arcgis-Pro的技能安装到技能库”然后再给他数据和要求进行绘图即可。#自从我开始用豆包工作 #豆包工作 #GIS #ArcGIS`。ASR 无额外旁白。
- 视频里的「安装到技能库」对豆包而言不会绕过商业软件依赖：装完 SKILL.md 后没有 ArcGIS Pro / ArcPy 仍跑不起来，故按用户既定「只根据已有的 py 方案做」原则只内化机制。

### 8.2 目标仓库实拉事实（全部用已接入 GitHub 工具核验）
- 仓库：`Jasper0122/CLI-Anything-Arcgis-Pro`，公开非 fork，核验时 **75 stars / 10 forks**，创建于 2026-05-30，默认分支 `main`，核验 HEAD `fb7a17f690fb2bd70a438a2c49f1d2b9e2e5044d`（最新提交 2026-06-22，PR #9「docs: add Codex setup for live bridge」，作者 Sangwxx）。
- **许可证**：`LICENSE` 为 **PolyForm Noncommercial License 1.0.0**（Source-available，非 OSI 开源），附 `LICENSE-COMMERCIAL.md` 商业授权说明。本库只借鉴未受版权保护的机制原理，`choropleth_map.py` 为按公开格式规范与标准算法独立编写，未复制源仓代码；知识库留档以便溯源。
- **依赖与模式**：`pyproject.toml` 版本 0.1.0，`dependencies = ["click>=8.0"]`，`arcpy` 故意不列为依赖（README 注释：由授权 ArcGIS Pro 安装提供，解释器路径 `...\ArcGIS\Pro\bin\Python\envs\arcgispro-py3\python.exe`），README 标明 Verified on ArcGIS Pro 3.4 / ArcPy 3.4.3 / .NET 8。
  - 模式 1 Headless CLI：`pip` 包包装 `arcpy.mp` 项目（`.aprx`）/ 地理数据库 / 布局导出（PDF/PNG/TIFF/JPEG/SVG/EPS）与 Map Series 地图册、GP 工具直通（`gp analysis.Buffer`）、`map symbology graduated`（默认 NaturalBreaks 5 类，支持 EqualInterval/Quantile/GeometricInterval/StandardDeviation）与 `unique`。
  - 模式 2 Live bridge + MCP：README 明确「ArcPy can't attach to a running ArcGIS Pro from an external process (Esri limitation)」，故用进程内 `.NET` add-in 经本地 socket 暴露 `QueuedTask`，再套 `mcp_server.py`（stdlib-only MCP server → HTTP）。暴露工具：`arcgis_ping` / `arcgis_zoom_to` / `arcgis_query` / `arcgis_run_gp` / `arcgis_export_layout`。
  - 上游 `HKUDS/CLI-Anything`（75,421★，6,811 forks，Apache-2.0，核验时）官方 registry 收录（README 标 PR #318 merged）。

### 8.3 本机环境只读实测（Windows 本地，2026-12-23）
- `C:\Program Files\ArcGIS\Pro` = False；`C:\Program Files\ArcGIS\Pro\bin\Python\envs\arcgispro-py3\python.exe` = False；注册表 `HKLM:\SOFTWARE\ESRI\ArcGISPro` 与 `HKCU:\SOFTWARE\ESRI\ArcGISPro` 均无；`C:\Program Files` 下无 `QGIS*`、`qgis` 不在 PATH。
- 豆包沙箱 `python` = `sandbox_runtime` Python **3.13.16**（64 位），包探测：`matplotlib=True, numpy=True, PIL=True`，`arcpy=False, pandas=False, shapely=False, geopandas=False, pyproj=False, fiona=False`。
- 结论：不安装原仓 pip 包、不构建 .NET 插件、不注册 MCP；ArcPy 依赖只在本节存档（若未来用户装了授权 ArcGIS Pro，可按 §8.2 原仓命令再评估）。

### 8.4 GitHub 同类项目横向检索（检索式 `ArcGIS Pro MCP`、`CLI-Anything ArcGIS`、`ArcGIS Pro skill agent arcpy`、`shapefile pure python`、`jenks natural breaks python`）
| 仓库 | 核验时星数 / 许可 | 定位与为何未在本机落地 |
|---|---|---|
| `Jasper0122/CLI-Anything-Arcgis-Pro` | 75★ / PolyForm-Noncommercial-1.0.0 | 目标源仓；ArcPy headless CLI + .NET add-in live MCP，本机无 ArcGIS Pro |
| `Sangwxx/ArcGIS-Pro-Bridge-MCP-Server` | 117★ / 14 fork（许可未核实） | ArcGIS Pro Bridge MCP Server，需本机 Pro；作者 Sangwxx 也是源仓 PR #9 贡献者 |
| `Knight60/ArcGIS-Pro-MCP` | 112★ / 12 fork，C#（许可未核实） | README 简介称 112 工具的内嵌 add-in MCP（支持任意 arcpy），需 Pro |
| `geo2004/MCP-ArcGISPro` | 61★ / 9 fork（许可未核实） | Claude Desktop 通过 MCP 控制 ArcGIS Pro，需 Pro |
| `nicogis/MCP-Server-ArcGIS-Pro-AddIn` | 60★ / 19 fork（许可未核实） | C# MCP Server + Pro Add-In，需 Pro |
| `muend/arcgis-mcp-bridge` | 30★ / 2 fork（许可未核实） | stdio JSON-RPC 暴露本地 ArcPy，需 ArcPy 引擎 |
| `HKUDS/CLI-Anything` | 75,421★ / Apache-2.0 | 上游 CLI 自动生成框架（QGIS harness 走源码生成路线）；本机 QGIS 亦未安装 |
| `GeospatialPython/pyshp` | 1,159★ / MIT，HEAD `f090bef866e7d65fa64b366bfd8dcfcc2a40aa47` | 纯 Python shapefile 读写库；README 明写外环 CW 内环 CCW、绕向决定轮廓/洞区分；`src/shapefile.py` 注释 `is_cw` 用负 signed area 判定；changelog v3.1.6（2026-07-25）新增 `.cpg` 读取；源码注释确认 `.dbf` 字段名 ≤10 characters。本技能按其公开规范自写 stdlib 最小读取器，不额外 pip 装包 |
| `mthh/jenkspy` | 242★（许可证文件未单拉） | Fisher-Jenks 最优自然断点；README 确认 `jenks_breaks` 返回 `n_classes+1` 个边界（首=min 尾=max），`inner_breaks = breaks[1:-1]`，`group/predict` 把越界值归入首/末类。原库靠 C 扩展提速，本机无 C 编译链不装，改用 numpy 前缀和加权 DP |

### 8.5 本轮 4 个真独点与实测验证记录
1. **连接覆盖审计 + 写后色面片反读（r1555A-1）**：源仓 `cmd_map.py` 的「`sym.updateRenderer` 后数据源坏了会静默保持 `SimpleRenderer` → 重读 `lyr.symbology.renderer.type` 验证」抽象为「先审连接覆盖与缺测，再反读渲染图元面片颜色集合」。`choropleth_map.py` 把未匹配与 NaN 画成带 `//` 纹理的独立缺测灰（`(0.88,0.88,0.88)`），断言非灰面片色集合等于期望类色集合；0 匹配抛 `JOIN REFUSED`。
2. **深度奇偶绕向挖洞与湖心岛回填 + SHP 槽位配对（r1555A-2）**：实测 matplotlib 3.11.0 `PathPatch(..., fillrule='nonzero')` 报 `AttributeError: PathPatch.set() got an unexpected keyword argument 'fillrule'`。同方向两环像素测试：外环 CCW + 内环 CCW 时洞中心像素为 `[255,0,0,255]`（洞被填死）；外环 CCW + 内环 CW 时洞中心像素为 `[255,255,255,0]`（洞被挖穿）。据此采用「按包含深度奇偶定向」（外 0/岛 2 正面积、洞 1 负面积），自测在 parts 故意把洞放在外环前 + 湖心套岛场景下，像素实测 `wall_a=255, lake_a=0, island_a=255`。DBF `.cpg`（内容 `GBK`）优先级验证编码 `gb18030`、中文名「越秀甲区 / 荔湾乙区」无乱码；3 个几何槽中第 2 个 DBF 槽删除标记 `*` 时，断言保留配对结果为 `['甲区', '丙区']` 且 `n_deleted_slot_geoms_excluded == 1`（防删行后下标错位串行）。
3. **numpy 前缀和加权 Fisher–Jenks 精确 DP + 有效级数 + GVF（r1555A-3）**：`jenks_breaks` 把重复值先 `np.unique` 合并成加权样本，避免最优切点落在同值内部；自测 6 组随机 14 元素样本（`k=2/3/4`）DP 总 SSE 与穷举 `C(n-1, k-1)` 组合暴力最优值全部相等（误差 <1e-6）；`[0]*10+[100]*10` 两级 GVF=1.0 且 `inner_breaks=[0.0]`；6 个观测 `[1,1,1,5,5,9]` 请求 5 级如实返回 `effective_classes=3`；`n=3000, k=5` vm 实测耗时约 0.35s（GVF≈0.917）。初版标签出现 `10.2 – 10.2%` 共享边界重叠，已改为按各类真实观测 min–max 生成（单值类写单值 `10.2%`）。
4. **地图/排行同色与投影诚实（r1555A-4）**：CLI 与函数入口支持 `label_field`（人读地名）与 `key_field`（连接码）分离，右侧 Top-N 排行条颜色直接复用地图类色 RGBA；经纬度数据 `aspect = 1/cos(mean_lat)` 且不画假 km 比例尺。图例移到地图下方后消除与指北针重叠；`ax.set_anchor('N')` 对齐左右标题。
- **补充合规**：加入中国地图边界与审图号合规红线（不伪造审图号、不篡改法定边界）。
- **验证证据**：
  - vm Python（matplotlib 3.11.0）：`python3 scripts/selftest_map.py /tmp/selftest_map_vm2` → `SELFTEST_MAP OK`；`theme1_audit.pass=true`，11 个要素中 10 个有效匹配、1 个表内空值、1 个表内多余键（`449999`）如实上报，`distinct_map_facecolors_excl_missing = 5`；`verify_figure.py` rc=0；0 匹配负例 `refused_zero_join=True`。CLI 实跑 `Greens` 人口密度专题图亦 `pass=true`；原技能 `scripts/selftest.py` 复跑 `SELFTEST OK`（3 files 0 warning 0 failure）。
  - Windows 本地豆包沙箱 Python 3.13.16 实测复跑（2026-12-23）：`selftest_map.py` 末行 `SELFTEST_MAP OK`，CLI 实跑首版报 `_tkinter.TclError: Can't find a usable init.tcl`（沙箱默认后端为 TkAgg，而沙箱 Tcl 不完整；selftest 脚本因自己先 `use('Agg')` 未暴露）。随即修复为 `choropleth_map.py` 模块顶层在任何 pyplot 导入前强制 `matplotlib.use('Agg')`，复测：先 `import matplotlib.pyplot` 再导 `choropleth_map` 后端显示 `Agg`，直接裸跑 CLI `exit=0`，产出 `win_cli_density.pdf`（51,673 B）/`.png`（178,189 B）/`.audit.json`（1,262 B），`selftest_map.py` 在 Windows 亦 `SELFTEST_MAP OK`。该坑已同步写入 SKILL.md §r1555A-4 与 §八 避坑。
### 8.6 未核实 / 留后续项
- 同类 6 个 ArcGIS MCP 仓（除目标仓外）的 LICENSE 文件未逐一下载核读，表中已标「许可未核实」，不引用其代码。
- 真实省市 SHP 数据的投影文件 `.prj` 解析未纳入最小读取器（坐标系统一前置条件交给用户确认：若 SHP 投影为 CGCS2000 地理坐标或投影平面坐标，用坐标范围判 `is_lonlat` 并在交付时向用户说明；跨数据源 `.prj` 不一致时本技能不做坐标重投影，须提醒先统一）。
- `.shp` 文件头 bbox 校验、Point/Polyline 类型读取不在本技能范围（仅 Polygon 5/15/25）。
