---
name: wb-doc-file-intel
description: 识别 PDF/DOCX/XLSX/PPTX/CSV/TXT/JSON/网页等文件类型并路由至对应解析、转换、整理或生成技能。适用：接收混合文件、批量解析提取或不确定用哪个文件工具。不适用：直接重做已有专用工具覆盖的单格式任务（直接走对应技能）。
version: 1.25.0
agent_created: true
module: KI
modules: KI
---

# 文档/文件智能路由（认类型 → 选处理器 → 提取/分析/转换）

## 核心判断
来了一个文件 / 一批文件，先**认类型**再决定怎么处理；本技能只做**路由与编排**，各类型的真本事下沉到已有技能，不重造——契合 AGENTS §0.7「功能相近合并、不重复创建」与 `personal-ai-employees` 的"只取独特点"。

## 类型识别（扩展名 + 内容嗅探双保险）
扩展名不可信（可能错标 / 无扩展名）时，用 magic bytes / 前几行内容嗅探兜底。

| 类型 | 路由落点（现有技能 / MCP） |
|---|---|
| PDF | `pdf` / `pdfkit-py`（读、抽取、转） |
| DOCX / WPS文字 | `tencent-docx`（生成/美化）、`tencent-local-office-edit`（就地编辑） |
| XLSX / XLS / CSV / TSV | `tencent-docs-sheetagent`（编辑分析）、`tencent-docs-sheet-generation`（从零生成）；要数据画像/指标/异常检测/洞察报告 → `engineering/data-insight-analysis` |
| PPTX | `tencent-pptx` |
| TXT / JSON / 代码 | Read 直接读；JSON 用结构化解析，不靠肉眼 |
| 合同文本 / 谈判立场台账 | `writing/contract-clause-review`（条款树+12键playbook / CS七规则台账核对；Word/PDF 原件先转纯文本） |
| 网页 URL | `web-scrape`（干净抽取）；需登录 / 反爬 → `browser-automation` |
| 云文档（docs.qq.com 等） | `library` / `tencent-docs` / `tencent-saas-docs` |
| 图片 / 音视频里的信息 | `wb-media-forensics`（取证抽帧读图） |

## 处理决策（先问要什么，再选动作）
1. **提取**（只要内容）→ 优先结构化抽取：表格 / 字段 / 段落 / 元数据，保留来源与页码 / 行列定位。
2. **分析**（内容 + 结论）→ 抽取后做分析，区分事实 / 假设 / 不确定（见 AGENTS §6 三层标注）。
3. **转换**（A 格式 → B）→ 路由到对应生成技能，不手写转换器。
4. **整理 / 生成**（多源 → 新产物）→ 先抽取各源结构化信息，再去重 / 合并，最后生成。

## 多文件规则
- **去重**：同源多版本只留最新 / 最全；按内容哈希或关键字段判重，不盲目全并。
- **合并**：建立文件间对应关系（如"同一主题的 v1/v2"），合并时标注来源。
- **不丢上下文**：保留每个字段出自哪个文件、哪页 / 哪行，便于回查。

## 与现有技能分工
- 本技能**不实现**任何抽取 / 转换，只认类型 + 派活 + 编排多文件 + 完整性兜底。
- 具体能力 100% 复用上表落点；无对应落点才考虑新增（并先走 `wb-skill-authoring` 评估，确认非重复再建）。
- 与 `library`（云文档路由）分工：本技能管**本地 / 任意来源文件**的类型识别与编排；`library` 管云端资料库的存取与协作。

## 输出前检查（完整性）
- 文件能打开、结构完整、关键内容无缺失、格式可用（表格可编辑 / 文档可打开）。
- 抽取结果核对：关键字段 / 表格是否齐全，不把"读到了一部分"当"读全了"。

## 失败处理
- 文件损坏 / 不可读 → 明确报告"哪份、为什么"，**不猜测内容、不编造数据**。
- 类型识别失败 → 先内容嗅探，仍不行就问用户或报"不确定"，不硬套处理器。
- 多文件冲突 → 在交付物里并列呈现差异，不擅自选边；标注"以 X 为准"须说明理由。

## 识别顺序第三层：结构化声明 > 内容嗅探 > 名称启发式（来源：Pipedream `docs/connect/components/files.md` 的 `format: "file-ref"` 与 `stash: required|optional`，2026-09-27 r198-A 实拉）
- **★类型 / 能力的判断优先级固定为三层**：①结构化声明字段（元数据里明确写出的 type / format / 能力标记）②内容嗅探（magic bytes、前几行）③名称启发式（文件名、字段名里出现的关键字）。**只有前一层拿不到才下降到下一层**。
- **★名称启发式是末位手段且必须显式标注为"猜测"**：它命中率低且会双向漏（该命中没命中 = 漏处理；不该命中命中了 = 误处理）。判据：**靠名字认类型，等于把识别正确性押在对方命名习惯上**。
- **★声明缺失不等于能力缺失**：元数据字段可能没写全，此时走下一层，不要把"没声明"当成"没有该能力"直接跳过。判据：**漏声明和真的不支持是两回事，混为一谈会静默丢掉可用能力**。
- 与 §类型识别（扩展名 + 内容嗅探双保险）的分工：那条管"文件本体是什么"；本条管"某个字段 / 能力承担什么角色"，并把三层的先后顺序钉死。
## r702C 下沉：结构化文本先正则、只对低置信项上 LLM（来源：GitHub `affaan-m/ECC`·`skills/regex-vs-llm-structured-text/SKILL.md` 6,749B，2026-11-08 实拉）

- **先判格式是否稳定重复**：>90% 的段落遵循同一模式（题目、表单、发票、表格）→ 先写正则；正则覆盖 ≥95% 就**到此为止，不上 LLM**；只有 <95% 时才引入 LLM，且**只校验低置信项**，不复跑全量。
- **四段管线**：正则解析（抽结构）→ 清洗（去页码/标记/artifact 噪声）→ 置信分（字段级打分，≥0.95 直出，<0.95 才送校验）→ LLM 校验只修边角。
- **必用 LLM 的场景要在判据里写清**：自由格式、版式高度可变、字段语义需要推理——不是"看着复杂就上 LLM"。
- 判据：对结构化文本全量调 LLM＝用 20 倍成本换 1–2 个点准确率，**而且不可复现**（同一输入两次结果不同）；正则的确定性本身就是可用性。

## r705B 下沉：文件处理按内容哈希缓存——路径无关、内容变更自动失效（来源：GitHub `affaan-m/ECC`·`skills/content-hash-cache-pattern/SKILL.md` 5,732B，2026-11-08 实拉）

- **缓存键用内容，不用路径**：`SHA-256(文件内容)` 做 key（大文件按 64KB 分块流式算）。**文件改名/移动后仍命中**；内容一变 key 就变，**自动失效**，不需要手工清理。
- **路径键的三个通病**：改名即失效、同内容不同路径重复算、内容变了却因 mtime 精度/复制保留时间而误命中。判据：**缓存要跟"内容"绑定，才配得上"结果只依赖内容"的纯函数**。
- **服务层分离**：`process(path) -> result` 保持纯函数；缓存读写放在外层 wrapper（查 key → 命中直接返回 → 未命中计算后写入）。**不要把缓存逻辑塞进业务函数**，否则以后想关缓存就得改业务代码。
- **必须能关**：提供 `--cache / --no-cache` 开关；调试与首次验证走 no-cache，确认结果正确后再开。
- **写入要原子**：先写临时文件再 `os.replace` 落位，避免半截缓存被下次当成有效结果读走；缓存目录按 key 前缀分桶，避免单目录几万文件。
- 判据：**缓存的价值 = 省下的重复计算 − 失效错误带来的返工**；无法保证"内容变了必失效"的缓存，是负资产。
## r715C-3 · 转 PDF 的字形门：特殊字符先查字体覆盖（来源：`anthropics/skills`·`skills/pdf/SKILL.md` 8,058B，2026-11-08 实拉）

- **ReportLab 内置字体不含 Unicode 上下标字形**（`₀₁₂₃₄` / `⁰¹²³⁴`）⇒ 直接写这些字符会渲染成**实心黑方块**。改用标记：`H<sub>2</sub>O`、`x<super>2</super>`；**canvas 直接绘制的文字没有标记可套**，要手动调字号与基线位置。
- 判据：**非 ASCII 特殊字符先确认字体覆盖，能不用字符就不用字符**；预览里出现黑方块/豆腐块 = **字形缺失**，不是编码错误——按编码去修只会绕远。
- 与 §视觉提取的置信度标注 分工：那条管"从图里读数"，本条管"往文件里写字符"。
- **提升层**：工具（PDF 生成）。
- 触发词：ReportLab、黑方块、豆腐块、上下标、sub/super、字形缺失

## r1126A · 抽取管道的静默失真：成功返回 ≠ 抽到了东西（来源：LangFlow《Data》`docs.langflow.org/components-data` 与 n8n《Extract From File》《Convert to File》，2026-12-06 r1126A 实拉；逐串命中 `processes the first file only, ignoring any additional files` / `this can produce inconsistent or broken results for some documents` / `may produce inconsistent results` / `{"row":{"0":"apple"` / `turn on the **Header Row** option`）

1. **★批量解析只吃第一个文件，其余静默丢弃**：LangFlow File 组件开"高级解析"后**只处理单个文件**，多选时只解析第一个、忽略其余，**不报错**。判据：**批量入库必须核对"输入文件数 = 输出文档数"**，并为每条产物保留来源文件名；靠"任务成功"验收，会以 90% 的完整度交付 10% 的内容。
2. **★OCR 默认关闭，扫描件会"抽出空文本但成功"**：`ocr_engine` 默认 `None`，官方明说"对部分文档会产生不一致或破损的结果"。判据：**抽取后先量每页字符数**（如 <50 字符/页即判可疑），再决定是否补 OCR；把"零字符页"当空白页是最常见的假阴性。
3. **★VLM 解析管线官方标注"可能不一致"，默认应走 standard**：标准管线确定性更好；`vlm` 只在图表/复杂版式确有需要时开，且必须抽样复核。判据：**同一个文件跑两遍结果不同的管线，不能用于批量生产**。
4. **★结构化文件不走文档解析器**：`.csv/.xlsx/.parquet` 明确被高级解析排除，必须走表格/结构化解路径。判据：**用文档解析器吃表格，不报错、只是把表拍平成文本**——版式还在，行列关系已经没了。
5. **★CSV 抽取出来的是位置键，不是列名**：n8n Extract From File 把 CSV 行输出成 `{"row":{"0":"apple","1":"1",...}}`——表头不会自动变成字段名。判据：**抽取后第一件事是显式映射列名并跳过表头行**，否则下游 `row["金额"]` 全空。
6. **★反向也一样：导出时表头是"数据"除非你打开开关**：Convert to File 的 CSV/XLSX 都要手动开 `Header Row`，否则第一行被当普通数据写。判据：**导出后回读首行**确认是列名而不是记录值——导入导出是同一枚开关的两面。
7. **★临时目录不是存储**：Pipedream `/tmp` 2GB、执行环境约 10 分钟无事件即销毁、文件"可能残留也可能不在"。判据：**跨步骤传文件要落对象存储或 File Store**，把 `/tmp` 当工作区会在高峰期随机读不到文件。
- **提升层**：工具（解析器选型与开关）/ 工作流（抽取前后两道数量与质量门）。
- 与 §输出前检查 分工：那条讲"交付前看完整性"，本条讲**管道内哪一步会静默丢内容**，以及可机检的计数器。

## r1186C-1 · PDF 抽取回退按“页”配图：<200 字符的页才渲染，4,000,000 像素总预算按剩余页比例分，原生模式不支持 pages/password（来源：OpenClaw 官方《PDF tool》`docs.openclaw.ai/tools/pdf` 265,928 B / `432638e5065832`，2026-12-09 r1186C 本轮实拉；逐串命中 `fewer than 200 characters of extracted text` / `4,000,000 pixels total` / `allocated proportionally per remaining page, not per page` / `A text-rich page does not suppress image fallback for other selected pages` / `pages is not supported with native PDF providers` / `password is not supported with native PDF providers`）

- **★配图按页判定，不是按整份判定**：抽取回退模式下，**每个选中页单独看抽出的字符数，少于 200 字符才把该页渲染成 PNG**；**某页文字够多，不会阻止其他页继续走图像回退**。→ 判据：**用整份平均字符数决定“要不要 OCR”会漏掉夹在中间的扫描页**；正确粒度是逐页计数。
- **★4,000,000 像素是全局共享预算，按“剩余待渲染页”比例分，不是每页 4M**：渲染预算**在所有需要图像的页之间共享**，**按剩余页比例分配**（不是每页各给一份）；已经文字充足的页**直接跳过渲染**。→ 判据：**页数越多，单页分到的像素越少**；先算剩余页再定清晰度，别假设每页都能拿满预算。
- **★原生模式与回退模式的参数支持不同：Anthropic/Google 原生 PDF 直接吃字节，不支持 `pages` 与 `password`，传了直接抛错**：原生模式把原始 PDF 字节作为 document/inline-PDF 发给 provider；**`pages` 会抛 `pages is not supported with native PDF providers`**，**`password` 会抛 `password is not supported with native PDF providers`**；**加密 PDF 必须显式选非原生模型**。回退模式用 `clawpdf`（PDFium WebAssembly）抽取，**默认最多 20 页**；`pdfMaxPages` **限制的是选中页数而不是页号范围**，超限时**PDF 模型与调用模型都会收到 partial-document 通知**。→ 判据：**“按页筛选/解密码”要先确认走的是回退模型**；同一套参数不是所有 provider 都认。
- **★同一份分析同时写 `content[0].text` 与 `details.text`**：工具**把分析文本同时放在两处**，**Code Mode 与 Tool Search 才读得到同一结果**。→ 判据：**包装层只读一个字段就会把结果读丢**；跨编排面交付要按这两个入口验收。
- **提升层**：工具（逐页字符阈值与渲染预算）/ 工作流（原生与回退模式的参数分流）/ 可复用 Skill（PDF 读取验收清单）。触发词：200 characters per page、4,000,000 pixels、proportional per remaining page、text-rich page、native PDF providers、pages not supported、password not supported、clawpdf、pdfMaxPages、partial-document notice、details.text。

## r1208C · 网页抓到的 PDF/Office 必须先过提取器，拿不到可读文本就明说缺（全文见 references/knowledge-base.md）
## r1230C-2 · XLSX 的语义有一部分在图里：抽取要连内嵌图片一起拿，并锚定（全文见 references/knowledge-base.md）
## r1378A-1 · `w:noWrap` 不是“一律不换行”：只在（全文见 references/knowledge-base.md）
## r1378A-2 · `w:tcW` 是“期望宽”不是绝对宽：参与排布算法、`pct（全文见 references/knowledge-base.md）
## r1378A-3 · `w:tcMar` 是四槽的单元格级覆盖，属 Exception 语义（全文见 references/knowledge-base.md）
## r1378B-1 · 浮动表的位置有两套语义：绝对定位按左上角算、相对定位按整个框算（全文见 references/knowledge-base.md）
## r1378B-2 · `w:tblOverlap` 默认是“允许重叠”，且只在浮动表上有效（全文见 references/knowledge-base.md）
## r1378B-3 · `w:tblInd` 只认 `dxa`、只在 `jc=left` 时生效（全文见 references/knowledge-base.md）
## r1378C-1 · `w:tblCellSpacing` 是**行级**单元格间距（全文见 references/knowledge-base.md）
## r1378C-2 · `w:tblLook` 是**表样式条件格式的开关组**（全文见 references/knowledge-base.md）
## r1378C-3 · `w:tblPrEx` 是**行级的整表属性替换**：合并两张表后（全文见 references/knowledge-base.md）
## r1379A-1 · `w:gridBefore` 是“本行起点不贴第一列”：行可以少几格（全文见 references/knowledge-base.md）
## r1379A-2 · `w:gridAfter` 是行尾退出网格：与行内剩余空间冲突就整条忽略（全文见 references/knowledge-base.md）
## r1379A-3 · 带状底色是“每 N 行”不是“隔行”：`w:tblStyleRowBand（全文见 references/knowledge-base.md）
## r1379B-1 · 单元格边框冲突是“三步裁决”而不是“谁后写谁赢”：空格距才裁决（全文见 references/knowledge-base.md）
## r1379B-2 · 同层边框按“线型编号”比大小、同权重再按固定优先级、还平才比亮度（全文见 references/knowledge-base.md）
## r1379B-3 · 修订态下的纵向合并另有独立元素 `w:cellMerge（全文见 references/knowledge-base.md）
## r1379C-1 · 段落制表位是“逐层累加”而不是“上层覆盖下层”，悬挂缩进还会自动生成一个（全文见 references/knowledge-base.md）
## r1379C-2 · `w:spacing` 是“同名两义”：`rPr` 里那份是**字距**（全文见 references/knowledge-base.md）
## r1379C-3 · 表格的题注与说明是“表级可访问性文本”：正文里看不见，抽取要专门收（全文见 references/knowledge-base.md）
## r1380A-1 · `w:kern` 不是开关而是“最小字号阈值”：小于阈值就不做字距调整（全文见 references/knowledge-base.md）
## r1380A-2 · 上下标有两条路：`vertAlign`（枚举，渲染器缩小字号）与（全文见 references/knowledge-base.md）
## r1380A-3 · `w:w`（字符缩放）改的是“字宽”，`spacing` 改的是“字距”（全文见 references/knowledge-base.md）
## r1380B-1 · 文本框不是“一段一个框”：相邻段属性全同才同框，锚定基准是其后第一个普通段（全文见 references/knowledge-base.md）
## r1380B-2 · `textDirection` 同名两宿主（段落 `pPr` / 单元格）（全文见 references/knowledge-base.md）
## r1380B-3 · custom XML 的空元素会“显示”占位文字：抽到的是提示语不是数据（全文见 references/knowledge-base.md）
## r1380C-1 · 中文强调有三条视觉路线：着重号（`w:em`）不是下划线（全文见 references/knowledge-base.md）
## r1380C-2 · `w:highlight` 会**压过** `w:shd` 底纹（全文见 references/knowledge-base.md）
## r1380C-3 · `w:noProof` 是“别报错”不是“没错”（全文见 references/knowledge-base.md）
## r1381A-1 · 书签是“id 配对的区间”，不是名字标签：按 name 去认位置必然错（全文见 references/knowledge-base.md）
## r1381A-2 · 表内书签能“只覆盖一列”：区间不是矩形，`colFirst`/`colLa（全文见 references/knowledge-base.md）
## r1381A-3 · 超链接有两个目标字段：`r:id` 指外部、`w:anchor（全文见 references/knowledge-base.md）
## r1381B-1 · `w:noBreakHyphen` 是真连字符（全文见 references/knowledge-base.md）
## r1381B-2 · `w:softHyphen` 是零宽可选连字符：抽取必须丢弃，且不得计字数（全文见 references/knowledge-base.md）
## r1381B-3 · `w:lastRenderedPageBreak（全文见 references/knowledge-base.md）
## r1381C-1 · `w:vanish` 隐藏的是“显示”，不是数据（全文见 references/knowledge-base.md）
## r1381C-2 · `w:webHidden` 只影响网页视图（全文见 references/knowledge-base.md）
## r1381C-3 · `w:specVanish` 只对段落标记生效：拿它判“空段落”会判错（全文见 references/knowledge-base.md）
## r1447A-2 · 证据集是"三目标最小集"而非"最有说服力的那一条（全文见 references/knowledge-base.md）
## r1448A-3 · 多源数字合并前先过"可行性 + 同侪偏离 + 联合一致"三关（全文见 references/knowledge-base.md）
## r1449A-3 · 结构化证据转成文本后要测"同构不变"：准确率高不等于保真（全文见 references/knowledge-base.md）
## r1467C-3 · 文档解析先修版面与表格联合重建，再谈 OCR 模型大小（全文见 references/knowledge-base.md）
## r1475C-1 · 表格给模型读，别指望"给每个单元格打角色标签"——角色是无穷集（全文见 references/knowledge-base.md）
## r1481B-3 · 抽数字时"旁边有算式"会把读数带偏：同一像素，周围金额一改（全文见 references/knowledge-base.md）
## r1482B-3 · 编辑类任务要"版本绑定的编辑契约 + 只提交预览过的那一版（全文见 references/knowledge-base.md）
## r1483C-1 · Office 交付"文件能打开"不等于过契约：510 份产出里打包合规（全文见 references/knowledge-base.md）
## r1484A-3 · "解析成功"不等于"内容取到"：验收检查要打在正文页，不是打在整份文件上（全文见 references/knowledge-base.md）
## r1541B-3 · 文档抽取要带"分页事实"：处理了几页、共几页、是不是被截断，说不清就别编（全文见 references/knowledge-base.md）
## r1573B-1 · 编码不合规的源文件一律拒收，不许"写个替换字符凑过去（全文见 references/knowledge-base.md）
## r1576C-4 · 按条目删文本时以"段落/分隔符"为止点，先预览共享条目（全文见 references/knowledge-base.md）
## r1577C-4 · 按 ID 生成文件名的导出/删除会死循环：先做字符安全化，再做动作（全文见 references/knowledge-base.md）

## PDF 专项处理与表单填充细则（合并自 document-skills 插件）

- **基础页级操作（`pypdf`）**：合并、按页/区间拆分、页面旋转（`page.rotate(90)`）、元数据读取与加解密优先用纯标准 Python `pypdf`（`PdfReader` / `PdfWriter`），详见 `references/pdf-reference.md`。
- **版面文本与表格提取（`pdfplumber`）**：带坐标文本与结构化表格抽取优先走 `pdfplumber`；扫描件无文本层时转 `engineering/multimodal-intelligence` 走离线 RapidOCR。
- **可填写 PDF 表单（AcroForm）**：填写前先枚举字段域与类型，严格按 `references/pdf-forms.md` 校验字段名与渲染扁平化结果；Windows PowerShell 调用带引号的虚拟环境 Python 路径时必须在行首加 `&` 调用运算符，复杂 JSON 配置写文件后经参数传入。
