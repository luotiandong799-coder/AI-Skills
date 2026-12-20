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
- 本机环境实测（同一天）：`C:\Program Files\OriginLab`、`C:\Program Files (x86)\OriginLab`、注册表 `HKLM/HKCU \SOFTWARE\OriginLab`、COM `Origin.Application` / `Origin.ApplicationSI`、开始菜单快捷方式、`Origin*.exe`（C/D 浅层）——全部无；`python` 在本机是豆包 `sandbox_runtime` 别名（3.13.16 64-bit，含 matplotlib/numpy，非系统 Python）；无 `py` launcher；`D:\腾讯AI\skills`、`~/.codex/skills`、豆包工作 `.user_skills` 存在；`check-env.ps1` 实测输出 `ROUTE_ORIGIN = BLOCKED`、`ROUTE_PYTHON = SANDBOX_ONLY`。
## 7. v1.1.0 Python 单路线重定版（2026-12-20 实测）

- 决策：用户「只根据已有的 py 方案做」→ 删去 Origin 前置条件，技能改为「本机已有 Python（matplotlib + numpy + Pillow）」单路线；`scripts/check-env.ps1` 重写为 Python 栈体检（不再查 Origin）。
- 本机实测栈（豆包 sandbox_runtime Python 3.13.16 64 位）：numpy 2.5.5 · matplotlib 3.11.2 · Pillow 13.0.0 · cycler 0.12.1 · PyYAML 6.0.5；**缺** pandas / scipy / seaborn / openpyxl / statsmodels / plotly。故读表用标准库 csv + zipfile/ElementTree 解析 .xlsx 第一张表，不依赖 pandas。
- 实测证据：`scripts/selftest.py` → `SELFTEST OK`（PDF/SVG 151.3×68.3 mm、PNG 1786×806 px @300 dpi、31 个 `<text>`、0 重叠候选、0 失败）；`read_table` 读通自制 .xlsx（中文表头「浓度/吸光度」，2×2 数据）；`apply_style(zh=True)` 选中 Microsoft YaHei 并成功渲染中文标题；`check-env.ps1` 输出 `ROUTE_PYTHON = READY`。
- 保留自其它 Python 方案的方法论（非复制代码，仅做法）：nature-figure 的「先确认证据架构 / 列用途再渲染 + 导出后审计」、easyplot 的「色带目录 + 色盲 / 灰度筛查」→ `palette()` 只收 Okabe–Ito / Tol / grayscale 三组公开色盲安全配色；scientific-figures 的「毫米级拼版 + style_guard / layout_guard 机检验收」（该仓无 LICENSE，仅参考方法）→ `figure_size()` 毫米定宽 + `verify_figure.py` 反读。
- 未做 / 边界：不做拟合 / 统计检验 / 平滑；不生成 `.opju`；xlsx 只读第一张表；PDF MediaBox 若被压缩则宽度回读缺失（仅警告）。