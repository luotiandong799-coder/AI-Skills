# 知识库（学习轮沉淀）


## r1208C · 网页抓到的 PDF/Office 必须先过提取器，拿不到可读文本就明说缺 provider，绝不把原始二进制塞进上下文（来源：OpenClaw 发布说明 `https://docs.openclaw.ai/releases/2026.12.6`，2026-12-10 r1208C 逐字复拉；逐串命中 `Web fetches of PDF and Office documents now go to your configured fetch provider for readable text` / `or explain that one is needed` / `instead of returning raw binary`）

- **★抓取链路要按内容类型分流，PDF/Office 走配置好的提取 provider 取可读文本**：网页抓取拿到二进制文档时，不能直接当正文返回；先交给文档提取器（PDF/Office 各自的解析路径），拿到文本再进分析。→ 判据：**“抓到了字节”不等于“读到了内容”**——二进制进上下文既不可读也浪费预算，必须换成文本。
- **★没有可用提取器时要显式说明“需要一个 provider”，不得退回原始二进制**：缺能力时给出可执行的下一步（配置哪个提取器/换哪条路径），而不是把乱码丢给模型去猜。→ 判据：**能力缺失要报“缺什么”，不要用原始字节冒充结果**；静默降级会让后续摘要基于垃圾输入。
- **与 PDF 逐页回退分工**：既有 r1186C 管“PDF 每页少于 200 字符才渲图、4M 像素按剩余页分”；本条管**网页抓取入口的类型分流与缺 provider 的显式失败**。→ **提升层**：工具（类型路由）/ 工作流（抓取→提取→分析）/ 可复用 Skill（文档抓取验收单）。

## r1230C-2 · XLSX 的语义有一部分在图里：抽取要连内嵌图片一起拿，并锚定 sheet + 单元格（来源：Dify《Dify's Official CLI: difyctl Ships》2026-07-09 / 09-08 更新，`https://dify.ai/blog/dify-s-official-cli-difyctl-ships` 1,694 词，2026-12-11 r1230C 实拉；逐串命中 `Excel imports into the knowledge base now pull embedded images too` / `including charts, screenshots, and diagrams` / `not just what's in the cells`）

- **★只抽单元格文本会系统性丢语义**：同一份表的图（图表、截图、示意图）常常承载结论本身；原文明确“不只是单元格里的东西”。判据：**表格类文件的抽取清单里必须有“内嵌媒体”一项**，否则同一文件两次抽取结论不一致。
- **★图要带锚点才算可用**：抽出的图必须记 `来自哪个 sheet / 哪个单元格或区域 / 与哪一行数据对应`；只有图片没有位置，后续无法核对、也无法与原表对齐。
- **★抽完要做覆盖核对**：用“媒体数量 × 单元格数量 × 图表引用”三方对账，确认没有静默漏项（图被跳过时通常不报错）。
- **与既有条分工**：既有 r1186C 管 PDF 逐页渲图阈值；本条管**表格文件的内嵌媒体抽取与锚点**，重叠约 20%，独有增量 >70%。
- **提升层**：工具（xlsx 媒体导出）/ 工作流（抽取→锚点→对账）/ 可复用 Skill（表格抽取验收单）。触发词：embedded images、charts screenshots diagrams、not just cells、sheet anchor、cell anchor、media coverage check。

## r1378A-1 · `w:noWrap` 不是“一律不换行”：只在 `tblLayout=auto` 下生效，含义随 `tcW@type` 分岔（来源：Microsoft Learn《Don't Wrap Cell Content》`wordprocessing.nowrap` 200 / 134,534 B，2026-12-16 r1378A 实拉；逐串命中 `noWrap (Don't Wrap Cell Content)` / `This setting only affects the behavior of the cell when the tblLayout for this row` / `is set to use the auto algorithm` / `shall never be smaller than that fixed value when other cells on the line are not at their absolute minimum width` / `shall be treated as though they have no breaking characters` / `a single contiguous non-breaking string` / `cell content shall be allowed to wrap` / `the cell can be shrunk as needed if it is a fixed preferred width value` / `Parent Elements tcPr`；全库 `noWrap` 0）

- **★生效前提是自动排布**：原文 `This setting only affects the behavior of the cell when the tblLayout for this row … is set to use the auto algorithm` → 固定布局表里这个开关空转，调它不改渲染；排查“设了 noWrap 还是换行”先看 `tblLayout/@type`（对照 r1376B-1）。
- **★两条分支语义不同**：`tcW@type=fixed` 时是**尺寸保底**——`shall never be smaller than that fixed value when other cells on the line are not at their absolute minimum width`；`pct` 或 `auto` 时是**断行删除**——`the contents … shall be treated as though they have no breaking characters (the contents should be treated as a single contiguous non-breaking string)`。同一元素两种含义，判据是 `tcW` 的类型而不是元素本身。
- **★省略即允许换行且可被压缩**：`If this element is omitted, then cell content shall be allowed to wrap (the cell can be shrunk as needed if it is a fixed preferred width value …)` → 解析器在“某格被压窄”的归因里必须先判 noWrap 是否存在，否则会把正常压缩误判成渲染差异。
- **提升层**：工具（docx 表格几何解析）/ 可复用 Skill（“这列为什么不换行/宽度不动”归因单）。触发词：noWrap、Don't Wrap Cell Content、tblLayout auto、non-breaking string、cell shrink。
## r1378A-2 · `w:tcW` 是“期望宽”不是绝对宽：参与排布算法、`pct` 相对整表、省略即 `auto`（来源：Microsoft Learn《Preferred Table Cell Width》`wordprocessing.tablecellwidth` 200 / 135,978 B，2026-12-16 r1378A 实拉；逐串命中 `tcW (Preferred Table Cell Width)` / `this preferred width is used as part of the table layout algorithm specified by the tblLayout element` / `All widths in a table are considered preferred because` / `The table shall satisfy the shared columns as specified by the tblGrid element` / `Two or more widths can have conflicting values for the width of the same grid column` / `shall be calculated relative to the overall width of the table` / `If this element is omitted, then the cell width shall be of type auto` / `w:tcW w:type="pct" w:w="33.3%"` / `caused the table to reach the text margins on the page, and therefore to override the preferred widths on the empty cells`；全库 `tcW` 0）

- **★“preferred”是三条理由的共同结论**：须满足 `tblGrid` 的共享列、多值可对同一 grid 列冲突、算法可要求覆盖 → 抽取时把 `tcW` 当**约束**而非**结果**；拿 `tcW` 直接当渲染宽度会系统性算错。
- **★`pct` 的分母是整表宽，字面带百分号**：`Any width value of type pct … shall be calculated relative to the overall width of the table`，示例 `<w:tcW w:type="pct" w:w="33.3%"/>` 三列各 1/3 → 百分比不能按 `dxa/20` 折算，须单独解析字符串（`dxa` 才是 twip）。
- **★省略＝auto，且会被内容反向撑破**：`If this element is omitted, then the cell width shall be of type auto`；示例里长串让表 `reach the text margins on the page, and therefore to override the preferred widths on the empty cells` → “表格超出页宽”归因优先查最长不可断字符串，不是查 `tcW`。
- **提升层**：工具（表格宽解析）/ 工作流（抽取→复算列宽→对账）/ 可复用 Skill（宽窄异常归因）。触发词：tcW、Preferred Table Cell Width、pct 33.3%、tblGrid、auto。
## r1378A-3 · `w:tcMar` 是四槽的单元格级覆盖，属 Exception 语义；文档示例还在用旧名 `left`（来源：Microsoft Learn《Single Table Cell Margins》`wordprocessing.tablecellmargin` 200 / 143,055 B，2026-12-16 r1378A 实拉；逐串命中 `tcMar (Single Table Cell Margins)` / `bottom (Table Cell Bottom Margin Exception)` / `end (Table Cell Trailing Margin Exception)` / `start (Table Cell Leading Margin Exception)` / `top (Table Cell Top Margin Exception)` / `720 twentieths of a point` / `as specified in the tcMar element, which overwrites the table level setting of 0 left table cell margin` / `Parent Elements tcPr` / `CT_TcMar`；全库 `tcMar` 0，`tblCellMar` 3 均为 `tblPr` 子元素顺序语境）

- **★四槽只有上下＋前后缘**：子元素表列 `bottom / end / start / top`，`start`=`Table Cell Leading Margin Exception`、`end`=`Table Cell Trailing Margin Exception` → 没有独立 left/right 位；横排中文文档里“左内边距”落在 `start`。
- **★Exception 是覆盖关系而非并列**：示例表级 `tblCellMar/left w:w="0"`、单元格 `tcMar/left w:w="720"`（`720 twentieths of a point` ＝ 半英寸）`overwrites the table level setting of 0 left table cell margin` → 单元格内边距优先表级，缺项才回落 `tblCellMar`。
- **★文档自相矛盾时按“两套命名都接受”处理**：子元素表只给 `start/end`，示例仍写 `<w:left>`；解析器必须同时认 `left/right` 与 `start/end`（同 r1364A-1 对 `hMerge`/`gridSpan` 的处理），只认一套会漏读一半文档。
- **与既有条分工**：既有 r1369A 只把 `tblCellMar` 作为 `tblPr` 有序序列中的一环（顺序错了报“内容有问题”）；本条管**单元格级覆盖语义与四槽寻址**，重叠 <20%。
- **提升层**：工具（内边距解析）/ 可复用 Skill（“单元格文字贴边/留白不一致”归因）。触发词：tcMar、tblCellMar、start/end margin、twentieths of a point、左内边距。
