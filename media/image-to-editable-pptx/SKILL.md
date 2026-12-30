---
name: image-to-editable-pptx
description: 将图片、截图、流程图或论文插图重建为元素级可编辑 PowerPoint（.pptx：原生文本/形状/连接线+独立素材）。适用：图片可编辑化、论文插图转 PPT 或无 Visio 时做可编辑图。不适用：批量数据汇报 PPT（转 wb-ppt-production）或真 .vsdx（转 visio-image-rebuilder）。文本适配按可用区与整数磅求号，不依赖自动缩放。
version: 1.0.2
license: MIT
module: PI
modules: PI
sources:
- GitHub `Arinin77/image2editable-ppt`（MIT，184★，commit e4165af，2026-12-19 实拉；整目录 skills/image-to-editable-pptx 装入）
---

# Image2EditablePPT（图片转元素级可编辑 PPTX）

将图片、截图、流程图或论文插图重建为含原生文本、形状、连接线与独立图片的 `.pptx` 文件（本机无 Visio 时做可编辑图的优先路线）。

Reconstruct the supplied visual as a PowerPoint that can be edited meaningfully. The final artifact is `.pptx`; rendering images are working material for verification, not additional required deliverables.

Start from the user's image, not from an assumed subject area, template, palette, or presentation style. Preserve its content, logical relationships, visual hierarchy, and aspect ratio unless the user requests changes. A request to convert an image does not by itself request rewriting, translation, redesign, or extra slides.

Use supplied style references and established preferences. When a meaningful choice remains unclear (for example, a choice between materially different icon families), ask one focused question or show a small set of representative alternatives before doing the dependent work. Continue independent work while waiting. Do not require a style questionnaire for a clear image or separate approval for every icon; carry an accepted choice through the set.

## Define what will be editable

| Source element | Preferred PowerPoint representation |
| --- | --- |
| Text, numbers, labels | Native text with editable content and formatting |
| Background regions, boxes, dividers, simple symbols | Native shapes |
| Arrows, branches, feedback loops | Native connectors or editable paths with correct endpoints |
| Icons, illustrations, logos, photographs | Independent, replaceable picture objects; native vectors when supported and appropriate |
| Charts and tables | Native charts/tables when the underlying values are available or unambiguously readable |
| Complex scientific imagery or textures | Independent image assets with editable surrounding annotations |

A picture that can be moved or replaced is not internally shape-editable. An embedded SVG is not necessarily a set of native shapes. State these distinctions accurately. Do not simulate editability by placing a full-page image behind invisible text, or by slicing an entire diagram into picture tiles containing otherwise separable text and connectors.

## Inspect and choose the reconstruction approach

View the source at adequate resolution, including transparency and fine details. Identify the actual figure boundaries; document-page margins and surrounding captions are not automatically part of a figure. Use a vector/PDF source or original asset if the user supplies one and it improves fidelity.

Extract and verify visible text, numbers, units, legends, equations, and labels. OCR is a starting point, not evidence that recognition is correct. Do not silently repair spelling, infer unreadable values, or change technical claims. Ask a focused question when uncertainty would change the meaning or required editability; continue independent work where possible.

Build a lightweight element map: semantic name, type, content, bounds, layer, and representation. For process diagrams, also record each connection's source, destination, direction, and branch label. Scale the detail to the image; simple inputs do not need elaborate planning documents.

Keep verified source text and connections as the reference for construction and review. A proposed correction must be checked against the source or the user's instruction, rather than silently rewriting that reference to match the output. For dense diagrams or scripted builds, use the compact examples in [references/reconstruction-notes.md](references/reconstruction-notes.md); otherwise a short working list is sufficient.

Default to one input visual per slide with its original proportions. For multiple inputs, follow the user's ordering and grouping. Preserve intentional overlaps, background colors, and line styles instead of enforcing a universal aesthetic. Resolve fonts from available evidence; use and disclose a close substitute when exact identification or availability is uncertain.

## Obtain suitable visual assets

Read [references/visual-assets.md](references/visual-assets.md) when selecting or replacing icons and illustrations.

Prioritize icons the user explicitly supplies or selects for use. An icon merely appearing in the input image is not an instruction to preserve it. For other conceptual or functional icons, default to searching real asset websites for semantically appropriate, stylistically coherent assets, even when the source icon is clear enough to crop. Inspect actual asset pages and downloaded files. Match the concept first, then the reference's visual language and the rest of the set; no provider, palette, or illustration style is mandatory.

Search related roles together and reuse suitable, previously verified website assets and their source records; later revisions only need searches for missing roles. Source crops of conceptual icons are a fallback when necessary, when no suitable asset can be obtained, or when the user requests preservation. State that fallback rather than silently presenting it as a website original or generating a substitute.

For brand marks, prefer official high-quality assets or originals and preserve identity. For photographs, actual UI screenshots, experimental results, and scientific or data imagery, prefer clear originals; redraw only when reliable underlying data or unambiguous source information supports faithful reconstruction. If a better source is unavailable, choose a complete crop, screenshot, or original preservation without asking about every asset, and disclose material quality limits. Preserve real content; do not replace it with a generic illustration or invent missing details. Keep surrounding editable text, arrows, and modules separate.

## Build native structure

Use the available PPTX authoring interface or library that can produce the required native objects. Discover installed runtimes and read the relevant tool documentation instead of assuming a machine-specific path, operating system, or fixed vendor. Follow the active environment's authoring requirements; this skill does not require one named library or another skill.

Reuse a working construction/export path when it satisfies this input. In an unfamiliar environment, verify only the capabilities the figure needs (such as native text, an independent image, an arrow, and export/render) before building the full figure. Do not repeatedly reload complete manuals, regenerate unchanged assets, or rebuild unrelated slides for a local repair.

Establish the canvas and major regions, then place native structures, independent assets, text, and connections. Use stable semantic object names. Group related objects when it makes subsequent editing easier, keeping the children editable. Source images remain references or isolated assets, not flattened substitutes for the structure.

Group at a useful editing unit, such as one labeled module or a small icon-and-caption set. Preserve layer order and avoid a single group that makes the whole slide hard to edit. Before repeating a grouping or attachment technique across a dense figure, try it on one representative module and check its export.

- Match alignment, spacing, typography, line weight, and hierarchy at the intended viewing size. Measure text with the actual rendering font. Avoid shrinking text merely to hide a poorly sized text box.
- Route connections according to their meaning. Attach arrow tips at the correct boundary or explicit endpoint, keep branches unambiguous, and avoid passing through unrelated labels and symbols. Preserve source line-style semantics; do not turn all arrows into one style by default.
- Build each unbranched multi-segment route as one native bent connector or continuous editable path where supported. Keep stroke width, joins, and caps consistent; avoid overlapping independent line ends at corners or drawing a shared trunk twice. Preserve branch junctions and the intended angular or rounded appearance.
- Use connectors with attachment support when available and useful. Editable freeform paths are valid alternatives, but do not claim they remain attached when modules move unless verified.
- Reconstruct charts from known data. If only an ambiguous raster chart is available, request data or clearly retain that region as a non-data-editable image. When the user explicitly requires data editability, an image fallback is a partial result, not completion of that requirement. Do not fabricate values from a visually estimated chart without explicit authorization and disclosure.
- Preserve equations and special characters. Use native equation support when reliable; disclose any equation retained as an image.

## 文本适配闸门（建前算可用区与整数磅上限）

来源（python-pptx 1.0.2 源码与文档实拉）：`text.py` 的 `_extents` 注释 `Margins are taken into account`；`layout.py` 的 `_LineSource` 用 `words = self._text.split()` 造断行候选、`best_fit_font_size` 在 `range(1, int(max_size) + 1)` 上取最大整数磅；`oxml/text.py` 的 `lIns/rIns` 默认 `91440`、`tIns/bIns` 默认 `45720` EMU，`fontScale` 默认 `100.0`。

- 机理：`TEXT_TO_FIT_SHAPE` 只写一个空的 `<a:normAutofit/>`（没有 `fontScale`，按 100% 渲染）；构建端没算，文件就是"标了自动适配、原文照样溢出"。而 `fit_text()` 的断行候选只按空白切词，中文无空格时整段算一个"词"，宽度判据永不成立。
- ★① 可用区 = 形状宽高 − 内边距（左右各 91440 EMU＝0.1in、上下各 45720 EMU＝0.05in），不得拿形状尺寸当可用宽高。
- ★② 只写 `auto_size` 不算适配：必须真算出字号。空格式拉丁文本可用 `fit_text(font_file=…)`（它会强制 `wrap=True`、把 `auto_size` 归 `NONE`）。
- ★③ 中日韩等无空格文本禁直接 `fit_text`：实测抛 `TypeError: cannot unpack non-iterable NoneType object`（整段单行放不下即返回 None）；须先按字断行自行度量。
- ★④ 求号只取整数磅（`1..max_size`），且"行数 × 单行高 ≤ 可用高、每行宽 ≤ 可用宽"同时成立才算 fit；单行高按字体 bbox 量，不拿字号顶替；写了 `normAutofit` 却没写 `fontScale`（缺省 100）一律视为未适配。
- ★⑤ 触底仍溢出（最优字号低于可读下限，如 5pt）走三选一：加大框（不越版心）、拆成两框、删改文案；不得靠渲染器自动缩放掩盖。
- 复核：`scripts/text_fit_check.py` 按上五条判 plan；无字体文件时结果标 `estimated`，不得当已验证。→ 提升层：工具／工作流。

## Render and verify

Read [references/verification.md](references/verification.md) for the concrete checks and optional package inspection helper.

Render the exported PPTX using an available presentation renderer and inspect the resulting slide, not merely the authoring canvas. Prefer the intended target application when available. Verify source content, process connections, layout, and native object structure separately; success in one category does not prove the others.

Fix observed defects, re-render affected slides, and inspect the final whole-slide export. Review may be done in the current task; an independent reviewer is optional when complexity warrants it, not mandatory for every image. When exact reproduction conflicts with readable reconstruction, make the smallest justified adjustment and explain a material deviation. If rendering or an essential source check cannot be completed, identify the unverified part instead of claiming full acceptance.

For a complex diagram, spot-check a meaningful edit in a disposable copy or without saving: change a label, move a grouped module, and move or replace an independent image. If attached arrows are claimed, verify that their endpoints follow the moved module. Record the observed result briefly; a package inventory alone cannot establish this behavior.

## Deliver

Save to the user-specified location or an authorized task directory. Keep the input intact and create a distinct output unless replacement is authorized. Keep temporary assets and previews separate from the final PPTX, using portable relative paths in reusable build materials.

Deliver the PowerPoint with a brief account of what is native, what remains as independent images, and any material uncertainty. Keep asset provenance and required credits accessible, for example in speaker notes when the license permits. Retain enough construction material to support requested refinements; do not require extra export formats, upload services, or synchronization steps.

## 本地入库注（2026-12-19）

- 上游：GitHub `Arinin77/image2editable-ppt`（MIT，184★，commit `e4165af`，2026-10-27），整目录 `skills/image-to-editable-pptx` 装入。
- 定位：图片/截图/论文插图 → 元素级可编辑 PPTX（原生文本、形状、连接线 + 独立图片），不依赖 Visio。是本机（无 Visio、有 PowerPoint 2021）做可编辑图最现实的路线。
- 同族：要真 Visio 图 → `media/visio-image-rebuilder`（已合并自然语言 spec 与参考图复刻双路线）。
- 本机依赖现状（2026-12-19）：Python 3.13.16；未装 python-pptx / Pillow，用前先 `pip install python-pptx Pillow`。

## r1482C-1 · 图转PPT的修复要"有影响证据才动"：结构靠包含层级/连线附着/图层顺序，修一处必须目标区变好且非目标区不变（来源：arXiv 2612.06764《GroundedPPT: From Slide Images to Editable PowerPoint via Relation-Aware Reconstruction and Render-Guided Local Refinement》，GroundedPPT-Bench 300 页 / 154 份演示，2026-12-20 r1482C 实拉 abs；双键判重 `2612.06764` 0 · `GroundedPPT` 0 · `影响证据` 0）
- **★问题不是"像素像不像"**：整页图最像但没有可编辑结构；把每个视觉区都拆成独立图元又会打乱原有版式与对象关系。真正要定的是**每个区域该用哪种表示**。
- **★先建关系再修**：文本 / 原生形状 / 连接线 / 必要局部图片恢复后，用**包含层级、连接线附着关系、图层顺序约束**拼出初版 PPTX——结构关系是"可编辑"的骨架，不是美化项。
- **★修复靠"影响证据"定位**：在 PowerPoint 里真渲染一次，再逐个**隐藏候选对象**看渲染差异（object-hidden rendering）——差异指向谁，才允许改谁；修复必须同时满足**目标区改善**与**非目标区保持**，不满足就回退。这条替代"整页重画"。
- **★双指标验收**：渲染保真（LPIPS **0.1452**）与**多余图片覆盖 2.59%**（用整页图冒充可编辑结构的作弊指标）必须同时看；只看相似度会奖励"贴一张大图"。
- **提升层**：工具（对象级修复与影响证据）／工作流（图转PPT验收双指标）／可复用 Skill（关系重建清单）。触发词：GroundedPPT、containment hierarchy、图层顺序、object-hidden、非目标保持、LPIPS。
