# 学习轮 r1295-C · 改 docx 的 XML 语义、pptxgenjs 脚枪与 xlsx 算后三件事

- 批次：r1295（每时3轮×10次）· 第3轮 C（本地 Windows 执行）
- 时间：2026-12-13（UTC+8）
- 判重基准：`ph_1uagbih7lztx\skills` 全库语料（5,767 个 md / 33,954,875 字符，去空白小写）逐候选串 `count()`；双键＝来源标识（仓库/路径/SHA）+ 概念词
- 工具链：`%TEMP%\r1295\fetch.py`（本轮第三次全量实拉）、`apply_C.py`；原文 `%TEMP%\r1295\C\*.txt`

## 一、22 站逐站实拉（本轮重新全量实拉，非复用前两轮）

| 站点 | 状态 | 字符 |
|---|---|---|
| dify | 200 | 51,595 |
| n8n | 200 | 81,472 |
| langflow | 200 | 4,376 |
| activepieces | 200 | 44,523 |
| make | ERR:HTTP Error 403: Forbidden | 0 |
| pipedream | 200 | 48,960 |
| Anthropic Skills 文档（code.claude.com） | 200 | 111,582 |
| skills.sh | 200 | 10,932 |
| SkillsMP | 200 | 11,323 |
| Full Stack Skills | ERR:<urlopen error [Errno 11001] getaddrinfo failed> | 0 |
| 腾讯 SkillHub | 200 | 2,874 |
| 阿里虾小宝 | ERR:<urlopen error [Errno 11001] getaddrinfo failed> | 0 |
| 智谱 AgentMore | ERR:<urlopen error [WinError 10060] 由于连接方在一段时间后没有正确答复或连接的主机没有反应，连接尝试失败。> | 0 |
| deeplearning.ai（charonhub） | 200 | 4,468 |
| GitHub Trending | ERR:<urlopen error [WinError 10060] 由于连接方在一段时间后没有正确答复或连接的主机没有反应，连接尝试失败。> | 0 |
| GitHub topics/ai | ERR:<urlopen error [WinError 10060] 由于连接方在一段时间后没有正确答复或连接的主机没有反应，连接尝试失败。> | 0 |
| docs.openclaw.ai | 200 | 38,121 |
| agentskills.io | ERR:<urlopen error [WinError 10060] 由于连接方在一段时间后没有正确答复或连接的主机没有反应，连接尝试失败。> | 0 |
| WaytoAGI | 200 | 6,811 |
| deepseek-plugin.org | 200 | 8,368 |
| Hugging Face | ERR:<urlopen error [WinError 10060] 由于连接方在一段时间后没有正确答复或连接的主机没有反应，连接尝试失败。> | 0 |
| ModelScope | 200 | 2,270 |

合计 **14 OK / 8 FAIL**（make 403；fullstack / 虾小宝 DNS；AgentMore / Trending / topics/ai / agentskills / Hugging Face 超时）。GitHub 网页端三站本轮仍超时，故 GitHub 取材走 contents API（未绕过站点限制、未启 VPN）。

## 二、取材与深挖

- GitHub 侧实拉 3 份原文：`anthropics/skills` 的 `skills/docx/SKILL.md`（a95379e1）、`skills/pptx/SKILL.md`（6857031b）、`skills/xlsx/SKILL.md`（419ecd34）。
- 站内深挖：从本轮抓取的 22 份正文里按关键词扫描（durable 4 / concurrency 7 / idempot 1 / rate limit 5 / rerank 1 / checkpoint 2），命中的段落与既有编排/检索条目重叠 >60%，不落；claudeskills 与 n8n 的通用段同理。

## 三、判重与否决表（逐串命中计数）

| 候选点 | 双键结果 | 判定 |
|---|---|---|
| docx：run 合并、extractall 防符号链接、delText/`<w:del/>` 顺序、删段落标记=并入下段、PositionalTab 点线 | wb-doc-writing 内 `ShadingType/columnWidths/merge_runs/delText/PositionalTab` **全部 0 命中**；全库 `positionaltab` 0 / `accept_changes` 0 | **采纳**（新主题，增量 >80%） |
| pptx：layout 死值、hex 坏包、options 就地改写、原生图表轴成对、三段验收 | wb-ppt-production 内 `pptxgenjs/16x9/charSpacing/placeholder` **0 命中**；全库 `layout_wide` 0 / `thumbnail.py` 0 | **采纳**（新主题，增量 >85%） |
| xlsx：not_computed 连带、删 `<v>`、非单元格资产探针、图表默认坏相 | 既有 §一/§二/§三 已覆盖"算没算/能不能算/读写陷阱"，但 `not_computed`、`xdr:sp` 探针、`roundedCorners/overlay/delete/crossAx`、`rich_text` 均无 | **采纳**（增量 >50%，保留独有部分） |
| 站内 22 份正文的并流/重试/限流通用段 | 与既有编排、检索、重试条重叠 >60% | **否决** |

## 四、本轮落地（3 点）

| 轮 | 文件 | 独有点 |
|---|---|---|
| r1295C-1 | `writing/wb-doc-writing` 1.41.0→**1.42.0**（260→270 行） | **改前先合并相邻同样式 run**（看得见的句子在 XML 里常不连续）；**解包用 `zipfile.extractall` 不用 `unzip`**（防符号链接，外来 docx 不可信）、回包在解包目录内且**先删旧包**、不重排 XML；**修订语义**（删除文本是 `<w:delText>`、`<w:del/>` 必须排在 rPr 其他子元素前、删段落标记=并入下一段）、验收加 `--author` 查漏包；**"接受修订后空 bullet"是视图伪影**（pandoc 从不合并、LibreOffice 除"后接空段"外能合并），去 XML 查；**点线/右对齐用 PositionalTab**；**交付前必须转图逐页看**，并删 ZIP 目录条目防云协作拒开 |
| r1295C-2 | `media/wb-ppt-production` 1.1.0→**1.2.0**（112→126 行） | **画布死值**（默认 10″×5.625″，越界坐标写入但不裁剪）；**颜色串规则**（不带 `#`、不带 8 位，否则坏包；`transparency` 与 `opacity` 互不通用）；**选项对象就地改写不可复用**、`shadow.offset≥0`（向上用 `angle:270`）、`letterSpacing` 真名 `charSpacing`、一文件一实例、`rectRadius` 仅圆角矩形、无渐变；**列表与无障碍**（`bullet:true`+`breakLine`+`paraSpaceAfter`、无 placeholder 必须 `isTextBox`、`margin:0`、备注走 `addNotes`）；**原生图表**（堆叠图 `dataLabelPosition` 禁 `outEnd`、组合图 `valAxes`+`catAxes` 成对、默认无标题无标签）；**结构顺序**（THEME→SchemeColor→sections→layouts→按名填充→`writeFile` 后 `applyTheme`）；**改模板铁律**（先结构后内容、复制页共用图表部件、python-pptx 三不做）；**字体安全名单决定 QA 可信度**（Georgia/Trebuchet 等预览宽度不准，Aptos 不用）；**版式禁忌**（禁标题下划线/色带/单边描边、正文 14pt 底线、同类页标题同位置）；**三段验收**（内容/文件/视觉，模板派生必带 `--original`） |
| r1295C-3 | `engineering/wb-xlsx-delivery` 1.1.1→**1.2.0**（83→94 行） | **`not_computed` 与连带 `#NAME?`**（LibreOffice 缺的函数与外链；保留公式并在交付说明点明"需 Excel 打开才算"）；**改过 XML 的公式必须删 `<v>`**（留旧值会"看起来对"）；**上传件保存会丢文本框/形状/切片器**（先探 `xl/drawings/` 的 `<xdr:sp ` 与 `xl/slicers/`）；**每个新公式单独给 `number_format`**；**图表默认坏相四项**（`roundedCorners=False`、`overlay=False`、轴 `delete=False`、`DateAxis` 要 `crossAx=500`）；**两类静默损坏**（数字格式引号未闭合、定义名以 `=` 开头）与 `rich_text=True` 保部分加粗 |

## 五、功能套件复核（本轮）

- 三点全部落在**文档/演示/表格交付的工具层与工作流层**，正是 `wb-ponytail`（少做无效功）、`wb-max-token-saver`（一次做对省返工）、`wb-context-compressor`（交付件自带验收判据）所服务的方向，未与之交叉。
- 结论：**增删 0，保持三件套**。

## 六、信源健康度

- make（403）、fullstack / 虾小宝（DNS）、AgentMore / Hugging Face（超时）持续不可达；GitHub 网页三站本轮超时（网络抖动，用 API 替代）。
- 本轮**未删源、未加源**。

## 七、清理

- 删：0（无 `__pycache__`、无运行日志）。
- 保留：`%TEMP%\r1295\C\*.txt`、`res_C.json`、脚本（供复核，不入 git）。
- 结论：**删了 0 个运行垃圾；保留了抓取原文与脚本**。
