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
