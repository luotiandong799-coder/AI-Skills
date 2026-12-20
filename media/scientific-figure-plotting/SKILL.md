---
name: scientific-figure-plotting
display_name: 论文科研绘图（Origin 可编辑 + Python/R）
display_name_en: Scientific Figure Plotting (Origin Editable + Python/R)
description: >-
  把实验数据做成论文/期刊级科研图的选型与工作流技能：先查本机有没有 Origin/OriginPro，再分两条路线——有 Origin 走 EditaPlot 系（hang-jin/editaplot 上游、chuspeeism/doubaoplot 豆包工作适配、liushunqi8-hash/editaplot2026）产出可继续编辑的 .opju + PNG/PDF/TIF 并回读验收；没有 Origin 走 Python/R 代码绘图（Yuan1z0825/nature-skills 的 nature-figure、Dsadd4/AgentFigureGallery、Rimagination/easyplot、firefly-hefeng/scientific-figures、yrui-cmd/Cell 的 cell-visualization-code）。内含 GitHub 同类实拉核验清单（star/许可/更新日期/适用边界）、图型选型（XPS/XRD/光谱/DSC/NMR/ROC/PR/SHAP/箱线/小提琴/热图/桑基等）、期刊配色、参考图复刻边界、拼版与导出验收、只读环境闸 check-env.ps1。触发词：科研绘图、论文配图、Origin、OriginPro、EditaPlot、DoubaPlot、.opju、可编辑科研图、XPS 图、XRD 图、Nature 风格图、matplotlib 论文图、ggplot2 论文图、期刊配色、组图拼版、科研绘图 skill。
version: 1.0.0
agent_created: true
module: PI
modules: PI,KI
---

# 论文科研绘图（Origin 可编辑 + Python/R）

> **本地入库注（2026-12-20 实拉核查）**：本技能来自「豆包接入 Origin 全自动绘图」教程（抖音截图）的核查与 GitHub 同类横向检索。上游 `hang-jin/editaplot` 等仓库均已逐仓实拉 README（事实与日期见 `references/knowledge-base.md`）。**本机实测：未安装 Origin/OriginPro（Program Files、注册表 COM、开始菜单均无）；系统没有可用的 64 位 Python 3.10–3.12（`python` 只是豆包 agent 沙箱自带的 3.13.16，含 matplotlib/numpy，不算系统 Python）**——所以 Origin 路线被卡住，只能先走 Python/R 路线或先装 Origin；不要假装已经用 Origin 出图。先跑 `scripts/check-env.ps1` 拿环境结论。

## 一、先判路线（三道闸，顺序不能反）

1. **有没有 Origin/OriginPro（Windows 10/11 x64 实体机）**：Mac / Linux / WSL / 虚拟机跑不了整条 Origin 链路。跑 `powershell -ExecutionPolicy Bypass -File scripts/check-env.ps1` 只读体检。
2. **有 Origin**：看有没有 64 位 Python 3.10–3.12；有 → EditaPlot 系可编辑路线；没有 → 先按它的 `setup` 流程征得用户同意再装 Python，或退回 Python/R 路线。
3. **只要图（不要求 .opju）**：直接走 Python/R 代码路线，最快、零授权成本。

| 你的条件 | 路线 | 首选仓库（2026-12-20 实拉星数，会变） |
|---|---|---|
| 有 Origin + Py3.10–3.12，要可编辑 .opju，**豆包工作里用** | Origin 可编辑路线 | `chuspeeism/doubaoplot` 48★（豆包适配） |
| 同上，但追新/Codex 宿主 | Origin 可编辑路线 | `hang-jin/editaplot` 1492★（上游，45 路线） |
| Origin 2026（10.30）专属 | Origin 可编辑路线 | `liushunqi8-hash/editaplot2026` 102★（41 路线，仅支持 2026） |
| 有 Origin，要自己写 Python/批量/接 MCP | Origin 脚本 / MCP 路线 | `deliuou/originplot-skill` 92★ · `Ge-Shun/origin-mcp` 189★ · `leima-max/origin-pro-mcp-skill` 242★ · `garethbeaumo/originlab-mcp` 109★ |
| **没 Origin（本机现状）**，要投稿级图 | Python/R 代码路线 | `Yuan1z0825/nature-skills`（nature-figure，57.7k★）· `Dsadd4/AgentFigureGallery` 227★ · `Rimagination/easyplot` 121★ · `firefly-hefeng/scientific-figures` 114★ · `yrui-cmd/Cell` 156★ |
| 只有 GraphPad Prism | Prism 自动化 | `Achuan-2/prism-plot` 36★ |

## 二、Origin 可编辑路线（EditaPlot 系）怎么用

- **它是什么**：不是独立软件，是「SKILL.md + runtime 绘图引擎」的技能包，靠本机 Origin 的 COM 自动化出图。**必须下载完整仓库**（含 `runtime/`），跑 `editaplot.cmd setup` + `doctor`；**不能只复制 `skill/` 子目录**（会缺引擎，首次画图才报 `engine_not_found`）。
- **装到哪里**：上游写死 `$HOME\.codex\skills\editaplot`，豆包工作读不到 → 豆包用 `doubaoplot`（自动探测豆包宿主目录并打印实际路径），或用环境变量 `EDITAPLOT_SKILL_DIR` 指定目录后再 `setup`。
- **标准流程**：给数据（CSV/TXT/XLS/XLSX）→ 逐列说明用途（主要证据 / 可见辅助 / 仅计算或验证 / 保留不画 / 待确认）→ 推荐 1–3 种图与配色 → 用户确认科学目的和图形元素 → `origin-smoke` → `render` → `verify` 反读 → 交付 `<数据名>_EditaPlot_<时间>/`：`result.opju` + `result.png/pdf/tif` + `origin_verify_report.json`。
- **豆包工作安装一句话**：`帮我安装 GitHub 上 chuspeeism 的 doubaoplot Skill`（装完重开新任务；它会先报要做的四件事，缺 Python 会先问）。也可手动 `git clone` 后 `.\editaplot.cmd setup`。
- **版本取舍**：`doubaoplot` 基于上游 `4aa986f` 二次创作，40 路线、最后推送 2026-10-24（上游已 45 路线、2026-12-20 仍活跃）→ 豆包选它，追新选上游；`editaplot2026` 只实测 Origin 2026；`angelky7/editaplot-dsh`（5★）是 DSH adapter，按 DSH「本地化优先不装插件」原则不优先。
- **权限最小集**：不需要管理员权限、不需要改 DCOM/注册表/防火墙；数据只读不改原文件；依赖约 45MB，国内慢会切清华 TUNA / 阿里云镜像（装的仍是锁文件里钉死的版本）。
- **同机并发**：同一 Windows 登录会话一次只跑一个 Origin 绘图任务（队列事件 `origin_job_queue`，看到排队别重复发起）。
- **它不做的**：不替你平滑/删离群/拟合/峰识别/算误差/显著性/识别物相/算带隙寿命/训练模型；17 类没路线的图（面积、ECDF、Q-Q、三元相图、KM 生存曲线、断轴、极坐标/玫瑰图、成对关系、平行坐标、矩阵散点、3D 系列等）直接说没有，不硬试。
- **参考图**：只作视觉简报（版式/配色/图形语法），不复制参考图里的数据、文字、拟合结果、物相、Logo、水印，不把参考图嵌进成图。

## 三、Python/R 代码路线（没有 Origin 时的主力）

| 仓库 | 语言/许可 | 强在哪 | 什么时候选 |
|---|---|---|---|
| `Yuan1z0825/nature-skills` · `nature-figure` | Python/R · Apache-2.0 | 投稿级多面板证据架构、渲染时子图对齐门、最终 PDF 文字/图形碰撞审计、figures4papers 参考、AI 示意图草稿 | 要「Nature 风格」完整工作流（24 个技能的大库，只取 nature-figure 即可） |
| `Dsadd4/AgentFigureGallery` | Python · MIT | 16,341 张 Nature/CNS 参考候选、本地浏览器画廊点选 → reference bundle 给 agent 写代码 | 不知道要什么风格、想看着选参考图 |
| `Rimagination/easyplot` | R ggplot2 默认 / Python · MIT | 335 个离线色带目录（ggsci / ColorBrewer / viridis / CET / Okabe–Ito / 中国色），色盲/灰度筛查，图幅与导出检查 | 要 ggplot2、要挑期刊配色 |
| `firefly-hefeng/scientific-figures` | Python · **仓库无 LICENSE 字段（复用谨慎，仅参考方法）** | 8 组 44 原色、分层 SVG/PDF、毫米级多面板拼版、`style_guard.py` / `layout_guard.py` 验收脚本 | 要毫米拼版与机检验收脚本（先确认许可） |
| `yrui-cmd/Cell` · `cell-visualization-code` / `cell-data-figure` | Python/MATLAB · MIT | 按 IEEE/Elsevier 版式重构绘图代码、先复现参考论文图再换真实数据 | 已有 MATLAB/Matplotlib 脚本要规范化（`cell-cns-figure`/`su7`/`su8` 是付费或外部额度，非必要不用） |

通用流程：数据→列含义与实验单位→图型→先确认再画→导出**可编辑优先**（PDF/SVG）→ 按实际插入尺寸复查字体/字号/裁切/图例→ 留脚本可复现。

## 四、两条路线通用的硬边界

1. **不造假**：不补列、不编观测；不自动平滑、删离群值、补峰、算误差、拟合、做显著性检验、换算带隙/寿命、训练模型——这些结果要么用户提供，要么先列出公式并确认。
2. **先确认再画**：先列「你识别到的列 + 推荐图型 + 逐列用途 + 不会自动做的计算」，用户确认后再渲染；源文件/列映射变了要重新确认。
3. **参考图只影响图形语法与安全样式**：不新增证据，不隐藏必需元素；用户明确的颜色/线宽/字号/画幅优先。
4. **交付必须可验证**：导出后要反读（Origin 对象回读，或 PDF/SVG 文本、尺寸、字符数检查）并看实际渲染图；不能只看「代码跑完了」。
5. **科学含义不为了好看让路**：XPS 结合能轴方向、峰组分身份、热力图色标、正负值配色等按学科规则来。
6. **合规**：用正版 Origin；GitHub 搜到的 `OriginPro 2026/2024 全版本/portable` 类同名仓是疑似盗版/破解，已排除，不下载。

## 五、与本库既有技能的分工（别重复造轮子）

| 需求 | 走谁 |
|---|---|
| 实验数据 → 期刊科研图（Origin .opju / matplotlib / ggplot2） | **本技能** |
| 参考图 / 已有 .vsdx → 可编辑 Visio 图 | `media/visio-image-rebuilder` |
| 自然语言 → Visio .vsdx | `media/auto-visio-helper` |
| 图片 → 元素级可编辑 PPTX | `media/image-to-editable-pptx` |
| AI 生图 / 海报 / 插画 | `media/wb-visual-gen` |
| 汇报 PPT | `media/wb-ppt-production` |
| 业务数据分析报告里的图表三通道（表格/Mermaid/XlsxWriter） | `engineering/data-insight-analysis` |
| HTML 可视化报告 | `writing/visual-report-html` |
| 论文写作 / 润色 / 逻辑 | `writing/thesis-logic` · `writing/academic-deai-polish` 等 |

## 六、本次实拉补的坑（查缺补漏）

- **装技能 ≠ 能用**：本机无 Origin；也没有系统 Python 3.10–3.12（只有豆包沙箱的 3.13.16，带 matplotlib/numpy）；先跑 `scripts/check-env.ps1`，缺什么写清楚再动手。
- **沙箱 Python 不是系统 Python**：`Get-Command python` 在本机会命中豆包 `sandbox_runtime` 别名，`check-env.ps1` 已把它单独标出，不能拿它当 EditaPlot 的启动器。
- **`doubaoplot` 装前先 `git pull`**：2026-09-06 前版本有必现 bug（身份校验只认 `editaplot`，报「写不进去」或 `skill_destination_not_editaplot`），不是权限问题，别用管理员重跑。
- **别手工复制子目录**：`skill/` 直接拷进 skills 目录 = 缺 runtime 引擎 + 缺项目隔离 Python 环境。
- **fork 会过期**：`doubaoplot` 40 路线 vs 上游 45 路线；选 fork 前比对最后推送日期与上游路线数。
- **宿主目录不对会「表面装成功」**：上游装进 `~/.codex/skills`，豆包工作读 `%LOCALAPPDATA%\Doubao\User Data\Default\.doubao\agent_mode\workspace\.user_skills`；用 `EDITAPLOT_SKILL_DIR` 或 doubaoplot 并核对 `setup` 打印的路径。
- **星数不是质量**：`firefly-hefeng/scientific-figures` 7 天 114★ 但无 LICENSE；`GG-pro-viki/Origin` 147★ 仓库 185MB（skill/exe/mcp 混杂）；一律看许可、看 README、看实机验证说明。
- 逐仓事实、检索式、未核实项见 `references/knowledge-base.md`。