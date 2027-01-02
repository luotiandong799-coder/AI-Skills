---
name: visio-image-rebuilder
description: 规划、生成与复刻可编辑图表：Visio（.vsdx）流程图/架构图复刻与样式迁移、JSON spec、多格式导出，加 draw.io MCP 交互作图（增量编辑、截图自查、版本回退）。适用：画架构图、流程图、时序图、技术路线图；截图复刻 .vsdx；draw.io 画图。不适用：本机无 Visio 直接出可编辑图（转 image-to-editable-pptx）；期刊科研图与专题地图（转 scientific-figure-plotting）。
version: 1.3.1
license: MIT
module: PI
modules: PI
sources:
- GitHub `pengjunchi0/codex-visio-paper-figure-skill`（MIT，1403★，commit bd6e7d2，2026-12-19 实拉；用户原写 pengjunchiO，实际是数字 0；SKILL.md/LICENSE/agents/references/scripts 原样装入，仅补 frontmatter 与本注）
- 2026-12-29 合并 `media/dsh-drawio-diagrams`（DSH 插件 @next-ai-drawio/dsh@0.1.2 本地化：draw.io MCP 画布、工具表与 XML 模板，独占条目零丢失）
---

# Visio 科研流程图与架构图（visio-image-rebuilder）

统一提供 Visio（`.vsdx`）参考图复刻与自然语言 JSON spec 生成两条可编辑路线（本机无 Visio，仅支持 `--dry-run` 与包校验；无 Visio 出图转 `image-to-editable-pptx`）。

## 相邻路由

| 场景 | 转哪里 |
| --- | --- |
| 期刊科研图与专题地图 | `media/scientific-figure-plotting` |
| 位图修整与批量处理 | `media/image-processor` |
| 本机无 Visio 又要直接出可编辑图 | `media/image-to-editable-pptx` |


## 三条工作路线（2026-12-24 合并 `auto-visio-helper`；2026-12-29 合并 `dsh-drawio-diagrams`）

| 路线 | 入口与脚本 | 适用 |
|---|---|---|
| A. 参考图 / 已有 `.vsdx` 复刻与样式迁移 | 本文件下方流程 + `scripts/visio_rebuild_scaffold.ps1` / `scripts/visio_page_tools.ps1` | 已有 PNG/JPG/截图或旧 `.vsdx` 需重建或改色排版 |
| B. 自然语言 → JSON drawing spec → `.vsdx` | [spec-to-visio-workflow.md](./references/spec-to-visio-workflow.md) + `scripts/render_visio.py`（支持 `--dry-run` 离线校验，模板 `references/绘图模版.vsdx`） | 本科论文工作流程图、技术路线图、架构草图 |
| C. 自然语言 → draw.io 可编辑画布（本机 MCP） | 下方「路线 C」节 + `references/drawio-mcp-path.md` | 架构图、流程图、时序图；浏览器预览链接、可手改、版本回退 |

> **本机状态**：当前 Windows 未安装 Microsoft Visio，真 COM 渲染不可执行；仅支持 `--dry-run` 与 `.vsdx` 包结构检查。无 Visio 时做可编辑图请直接转 `media/image-to-editable-pptx`。
> **许可说明**：`auto-visio-helper` 上游（`0Antique/Auto-Visio-Helper`）无独立 LICENSE 文件（README 徽章自称 MIT），引用时留意边界。
> draw.io 路线 C 在本机可用：MCP 服务已配好（见「路线 C」节，配置以 `~/.dsh/profiles/desktop/cordis.patch.yml` 的 mcp-drawio 条目为准）。

## 路线 C · draw.io MCP 画布（合并自 dsh-drawio-diagrams；原插件 @next-ai-drawio/dsh@0.1.2）

- 连接：见本机 cordis.patch.yml 的 mcp-drawio 条目；env DRAWIO_ALLOW_EMBED=true、BROWSER=none，工具超时 120000ms、启动超时 60000ms。
- 工具 mcp__drawio__*：start_session / create_new_diagram / edit_diagram / get_diagram / screenshot_diagram / export_diagram / restore_version；全表见 references/mcp-server-readme.md。
- 工作流四步：先读材料再下笔（实体与连线都来自材料）；create_new_diagram 开新图、edit_diagram 迭代改；每次改动 screenshot_diagram 自查（预览已打开才有效；模型看不了图时改走兜底）；交付预览链接，MCP 重启后旧链接可能失效，用 get_diagram 恢复会话画布并给新链接。
- 兜底：MCP 不可用或模型看不了图时，按 templates/diagram-min.xml 手写压缩 .drawio XML（mxfile/mxGraphModel/mxCell）写入 .drawio，用户用 draw.io 桌面版或网页版继续编辑。详细流程见 references/drawio-mcp-path.md。
- 导出与版本：export_diagram 出 PNG/SVG/PDF；restore_version 回退到任一历史版本（每次 AI 改动自动存版本）。
- 质量自检（每次交付前）：节点齐全、连线方向正确、无错别字、图例与单位同材料一致、截图确认无重叠渲染异常。

## Core Rule

Recreate the reference as editable Visio content. Do not satisfy a rebuild request by inserting the whole reference image into the page. Embedding the reference image is only allowed as a temporary locked tracing layer if it is removed or hidden before delivery and the final `.vsdx` remains native shapes, text, connectors, and groups.

Treat `.vsdx` as the source of truth. Export PNG, SVG, PDF, or PPTX only after the Visio page has been rebuilt or restyled and checked for native editability.

## Workflow

1. Inspect inputs.
   - Confirm paths for the target `.vsdx`, reference image, requested output formats, and output directory.
   - Export the current Visio page to PNG before editing when a target file already exists.
   - Inspect the `.vsdx` package for pages, media entries, and shape counts.
   - Back up the target file before any write.
   - If Visio is already open, close only the target document or ask before terminating a stuck process.

2. Decode the reference image.
   - Identify page orientation, panel boundaries, module colors, captions, text hierarchy, arrows, dashed lines, and repeated motifs.
   - Build an object inventory: containers, titles, process boxes, icons, charts, graphs, equations, connectors, captions.
   - Calibrate the canvas first, then calibrate each major panel or subpanel with explicit top-left bounds or four corner points.
   - Draw panel internals in panel-local normalized coordinates whenever the figure has dense multi-panel content.
   - Decide whether the task is a full rebuild, color/style transfer, local edit, or export-only job.
   - For dense scientific figures, first create a coarse panel map, then draw panel internals. Do not start with small decorative details.

3. Prefer Visio automation for native edits.
   - Use COM automation on Windows when Visio is installed.
   - Use `DrawRectangle`, `DrawOval`, `DrawLine`, `Page.Import` only for small source assets, and shape cells such as `FillForegnd`, `LineColor`, `LineWeight`, `Char.Size`, `Char.Color`, `Rounding`.
   - Use explicit coordinates and IDs for fragile edits.
   - Keep grouped structure meaningful: major panels, submodules, repeated blocks, legends.
   - For nested modules, use helpers such as `RectRel`, `TextRel`, `LineRel`, and `OvalRel` so child shapes are constrained by their calibrated parent panel.

4. Use package XML edits only for narrow, deterministic changes.
   - XML patching is appropriate for recoloring existing shapes, replacing font tables, or changing known cell values.
   - Preserve Visio XML ordering: shape-level `Cell` nodes should be before `Section`, `Text`, or child `Shapes`.
   - Avoid rebuilding complex geometry by raw XML unless COM automation is unavailable.

5. Export requested formats from the verified Visio source.
   - Use `scripts/visio_page_tools.ps1` for export-only jobs.
   - Use `scripts/visio_rebuild_scaffold.ps1` with `-ExportFormats` for rebuilds that should immediately create deliverables.
   - Prefer SVG for vector web/manuscript handoff, PDF for review/print, and PPTX for presentation decks.
   - For PPTX, use PowerPoint COM when available; the generated slide contains the Visio page render, usually inserted from SVG.

6. Verify without overtrusting a single signal.
   - Export at least one preview after editing when possible.
   - Inspect the `.vsdx` package to confirm that no full-size reference PNG/JPG was left in `visio/media`.
   - Check shape count and representative text labels.
   - Check that major panels do not overlap and that child shapes stay within their intended panel bounds.
   - Check every requested output file exists and is non-empty.
   - If Visio automation hangs, stop safely, close the document if possible, and report whether the file was actually modified.

## Implementation Pattern

For full rebuilds, generate a script that:

- Opens the target `.vsdx` with Visio COM.
- Saves a timestamped or descriptive backup.
- Clears or duplicates the page depending on user preference.
- Sets page size to match the reference aspect ratio.
- Draws native shapes in top-left reference coordinates converted to Visio coordinates.
- Defines calibrated panel bounds for complex regions and uses panel-local coordinates for their internals.
- Adds reusable helpers for rectangles, text boxes, ovals, lines, arrows, mini charts, graph nodes, and image-like stacks.
- Saves the document and exports requested formats.

Start from `scripts/visio_rebuild_scaffold.ps1` when building a full reconstruction script. Copy it into the workspace and customize the `Draw-ReferenceFigure` function rather than editing the skill copy.

For style transfer, generate a script that:

- Reads existing shape IDs, text, approximate geometry, fill, and line colors.
- Maps known modules to target palettes by text and group context.
- Applies fills, borders, text colors, line patterns, and font changes to existing shapes.
- Avoids repositioning unless the user asks for layout changes.
- Exports only after the `.vsdx` has been saved and inspected.

For export-only requests, run:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\visio_page_tools.ps1 `
  -VsdxPath "C:\path\figure.vsdx" `
  -ExportFormats svg,pdf,pptx `
  -OutputDir "C:\path\exports" `
  -InspectPackage
```

For rebuild plus multi-format export, run:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\visio_rebuild_scaffold.ps1 `
  -VsdxPath "C:\path\figure.vsdx" `
  -PageW 16 `
  -PageH 9 `
  -RefW 1600 `
  -RefH 900 `
  -PreviewPath "C:\path\exports\figure.png" `
  -ExportFormats svg,pdf,pptx `
  -OutputDir "C:\path\exports"
```

## Safety Checklist

- Back up before writing outside the workspace.
- Close any open Visio document that locks the target file before direct package edits.
- Never delete or revert unrelated user files.
- If a previous attempt embedded the reference image, restore from backup or remove the image shape before continuing.
- Tell the user clearly whether the final file is native editable shapes or a flat embedded image.
- Tell the user when PPTX export is a rendered slide rather than native PowerPoint shapes.

## Acceptance Criteria

A Visio rebuild is acceptable only when:

- Main panel positions, flow direction, captions, and module hierarchy match the reference at first glance.
- Major panels are aligned to calibrated bounds, with no obvious submodule drift, collision, or cross-panel overlap.
- Text remains editable and uses a consistent academic font, usually Times New Roman.
- Repeated motifs are represented with reusable native shapes rather than pasted raster crops.
- The final `.vsdx` package has no full-page raster reference image in `visio/media`.
- Requested PNG/SVG/PDF/PPTX deliverables were exported from the saved `.vsdx` and are non-empty.
- A preview export or package inspection was performed, or the final response explicitly states why verification was skipped.

## Useful Resource

Use `scripts/visio_page_tools.ps1` for common inspection, backup, preview export, multi-format export, and package checks. Use `scripts/visio_export_formats.ps1` when a custom task script needs reusable export helpers. Use `scripts/visio_rebuild_scaffold.ps1` as the starting point for native-shape drawing scripts; it includes both global top-left helpers and panel-local calibrated helpers. Read `references/rebuild-guidelines.md` when a task requires a full figure reconstruction or careful one-to-one scientific diagram matching.

## 本地入库注（2026-12-19）

- 上游：GitHub `pengjunchi0/codex-visio-paper-figure-skill`（注意是数字 0，不是字母 O），README 标 v1.1.1，MIT，commit `bd6e7d2`。
- 定位：**从参考图 / 已有 .vsdx 复刻**，或对现有 Visio 图做样式迁移，再导出 .vsdx/PNG/SVG/PDF/PPTX（以 .vsdx 为母版，禁止整图嵌入冒充）。不是「自然语言→图」。
- 同族分工：自然语言→流程图已并入本技能路线 B（`references/spec-to-visio-workflow.md`）；没有 Visio 时图片/截图→可编辑 PPTX 用 `media/image-to-editable-pptx`。
- 2026-12-29 合并 `dsh-drawio-diagrams`（DSH 插件 @next-ai-drawio/dsh@0.1.2 本地化）：draw.io MCP 画布并入「路线 C」，工具表与 XML 模板原样搬入；触发词合并（画架构图/流程图/时序图/draw.io）。
- 本机实测（2026-12-19）：这台 Windows 没装 Microsoft Visio（无 Visio.Application COM），COM 脚本不能真渲染；只能做 `.vsdx` 包结构检查或 dry-run 级校验。

## r1482C-2 · 一张流程图要在五种画布上都能用：Parse/Style/Layout 三段各配"确定性检查 + 视觉反馈"双批评者，输出可编辑 mxGraph（来源：arXiv 2610.06852《One Figure, Every Canvas: Editable Flowchart Relayout via Agentic Pipeline》，100 张流程图 × 5 种比例基准，2026-12-20 r1482C 实拉 abs；双键判重 `2610.06852` 0 · `mxGraph` 0 · `flowchart relayout` 0）
- **★换比例是独立任务，不是缩放**：同一张方法流程图要放进论文单栏、16:9 幻灯片、竖版海报、1:1 社交图、9:16 手机预览；**任何一条连线被静默改断，就等于把方法讲错了**。
- **★三类现成做法各有固定败法**：图生图会拉伸方块且拒绝极端比例；文生图的 agent 会**凭空编内容**；先解析再渲染的系统会**接错边**。所以不能只靠一种模型"看着改"。
- **★三段流水 + 双批评者**：Parse（结构）→ Style（样式）→ Layout（布局），每段由主 agent 产方案，**critic 同时做确定性约束检查与 VLM 视觉反馈**，连通性被显式校验、不允许"看起来对"；产物是**可编辑的 mxGraph XML**（draw.io 能打开），不是一张新图。
- **★成绩与判据**：内容保真 **68.6%**，对照方法 **11.2–41.4%**。判据：① 改比例后逐条核对连接关系，不只看整体像不像；② 交付可编辑源文件而不是重绘位图；③ 极端比例要单独测，正常比例通过不代表 9:16 能用。
- **提升层**：工作流（跨画布复用）／工具（mxGraph 产出与连通性校验）。触发词：flowchart relayout、画布比例、连接关系、mxGraph、draw.io、critic。

## 2027-01-02 回归 · --dry-run 是唯一能在无 Visio 机器上跑的闸门，必须校验渲染器真正读取的样式与几何字段（render_visio.py）

- **硬规则**：`--dry-run` 通过 ≠ spec 可渲染。`validate_spec` 必须与 `render_visio` 实际读取的分支对齐：`fill`/`line`/`text_color` 只收 `#RRGGBB` 六位十六进制；`page`、节点、注释的 `width_mm`/`height_mm` 必须大于 0；`line_width_pt`/`font_size_pt` 必须大于 0；`corner_radius_mm` 不得为负；`arrow` 只收 `none`/`end`/`both`；数值拒绝 bool/NaN/Infinity；`style` 出现时必须是对象。
- **根因**：旧版只查字段类型（`isinstance(value, (int, float))` 连 bool 也放过），不查颜色格式与正数约束；渲染器却在 `int(fill[1:3], 16)` 处切片解析颜色，`"red"`/`"#FFF"` 会抛未捕获的 `ValueError` 中断出图，零/负尺寸会静默生成退化几何，`arrow` 拼错（如 `"strt"`）会被当成无箭头静默通过。
- **回归**：

```bash
python3 media/visio-image-rebuilder/scripts/test_render_visio.py
```
