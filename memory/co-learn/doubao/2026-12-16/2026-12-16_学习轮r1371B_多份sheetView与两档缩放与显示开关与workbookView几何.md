# 学习轮 r1371B · Excel 视图/窗口层：多份 sheetView、两档缩放、显示开关、workbookView 几何

- 时间：2026-12-16（第 r1371 批 B 轮）
- 环境：云主机 vm；落地 `engineering/wb-xlsx-delivery` 1.12.0 → 1.13.0，4 个新真独点

## 一、信源逐站实拉（20 站，本轮各自重拉一次）

| # | 站点 | HTTP | 字节 | 结论 |
|---|---|---|---|---|
| 1 | docs.dify.ai | 200 | 176,377 | 无新 |
| 2 | docs.n8n.io | 200 | 517,561 | 无新 |
| 3 | docs.langflow.org | 200 | 45,779 | 无新 |
| 4 | activepieces.com/docs | 200 | 237,086 | 无新 |
| 5 | make.com/en/help | 403 | 4,971 | 被挡，未绕过 |
| 6 | pipedream.com/docs | 200 | 209,523 | 无新 |
| 7 | docs.claude.com · agent-skills | 200 | 319,957 | 地区不可用页，记无收获 |
| 8 | skills.sh | 000 | 0 | 本轮仍不通 |
| 9 | skillsmp.com | 403 | 5,213 | 被挡 |
| 10 | fullstackskills.dev | 000 | 0 | 不通（长期） |
| 11 | skillhub.tencent.com | 200 | 344,117 | 无新 |
| 12 | agentmore.cn（智谱） | 000 | 0 | 不通 |
| 13 | deeplearning.ai | 200 | 165,113 | 无新 |
| 14 | docs.openclaw.ai | 200 | 304,523 | 无新 |
| 15 | agentskills.io | 000 | 0 | 不通 |
| 16 | waytoagi.com | 200 | 376,415 | 无新 |
| 17 | deepseek-plugin.org | 200 | 117,714 | 无新 |
| 18 | huggingface.co | 200 | 191,993 | 无新 |
| 19 | modelscope.cn | 200 | 140,633 | 无新 |
| 20 | anthropic.com/news/skills | 200 | 558,544 | 无新 |

未拉声明：Flowise 已删不拉；GitHub Trending `/trending` 本轮未抓（robots 拦，不绕过、不拿搜索摘要凑数）；阿里虾小宝清单内本轮 000，未再试。

## 二、微软元素规范页实拉（6 页 + 1 个 404）

| 页 | HTTP | 字节 | 用途 |
|---|---|---|---|
| spreadsheet.pageSetup | 200 | 146,237 | 全文重读：scale/fitTo/paperSize/useFirstPageNumber 均已在 r1369B-2 落地 → 不重落 |
| spreadsheet.rowBreaks | 200 | 136,999 | 已在 r1367B-3（brk id 语义）→ 不重落 |
| spreadsheet.workbookview | 200 | 146,200 | 新，落 r1371B-4 |
| spreadsheet.sheetview | 200 | 153,513 | 新，落 r1371B-1/2/3 |
| spreadsheet.pagemargins | 200 | — | 已在 r1370B-1 |
| spreadsheet.brk | 404 | — | 加入 404 清单，不再重试 |

## 三、四个独点与提升层

| 点 | 事实（带原文串） | 提升层 |
|---|---|---|
| r1371B-1 | 多份 sheetView 各带 workbookViewId 对应一窗口；`the last sheetView definition is loaded, and the others are discarded`；tabSelected 与 activeTab 冲突时 `the Start Part setting wins` | 工具/工作流/可复用 Skill |
| r1371B-2 | zoomScale 管当前视图（Normal/PageLayout/PageBreakPreview）、zoomScaleNormal 仅 normal 且 `zero implies the automatic setting`；两档 10–400 | 工具/工作流/可复用 Skill |
| r1371B-3 | showZeros=false → 0 显示空白；showWhiteSpace=false → 页面布局不显示页边距；defaultGridColor 压 colorId；rightToLeft 列序反转 | 工具/工作流/可复用 Skill |
| r1371B-4 | 窗口几何全 twips，公式 `(screen pixels) * (20 * 72) / (logical device dpi)`；activeTab/firstSheet 缺省 0、tabRatio 缺省 600、visibility 缺省 visible | 工具/工作流/可复用 Skill |

## 四、判重（双键：来源标识 + 概念词）

- 未占用（全落）：`zoomScale` 0、`zoomScaleNormal` 0、`showZeros` 0、`showWhiteSpace` 0、`defaultGridColor` 0、`rightToLeft` 0、`tabSelected` 0、`windowWidth` 0、`tabRatio` 0。
- 已占用不重落：`scale`/`fitToWidth`/`paperSize`/`useFirstPageNumber`（r1369B-2）、`rowBreaks`/`brk id`（r1367B-3）、`topLeftCell`（r1365B 冻结窗格）、`showOutlineSymbols`（r1370B-3）、`pane`（r1365B）。
- 未落（页内无原文）：`zoomToFit`（本页 0 命中，不写）、`view` 的 ST_SheetViewType 取值表、`visibility` 的 ST_Visibility 取值表。

## 五、落地与复核

- SKILL.md 内联 4 节（r1371B-1…4），KB 同步追加同一段：342 → **369 行**（≤500）。
- 复核：`version: 1.13.0` 唯一替换（旧值断言 1）；UTF-8 无 BOM；`audit_skill_budget.py` 五轴 0 违规、标题完整性 0 缺陷。
- 功能套件复核：wb-ponytail / wb-max-token-saver / wb-context-compressor 在位、覆盖无缺口，不增删。
