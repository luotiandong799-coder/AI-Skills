---
name: research-literature-analyzer
display_name: 科研文献精读剖析助手
display_name_en: Research Literature Deep Analysis Assistant
description: 把一篇 PDF 论文精读成可直接汇报的结构化大纲（11 板块），并自动归档进本地文献库分类；逐图解析、抓原文数据缺陷与前后矛盾、给可复刻性评分与引用风险提示。触发词：精读文献、文献分析、论文精读、PPT大纲、文献汇报、精读并归档。
description_zh: 把 PDF 论文精读成 11 板块结构化大纲，逐图解析、抓原文数据缺陷与前后矛盾、给可复刻性评分与引用风险提示，并可归档进本地文献库。触发词：精读文献、论文精读、PPT大纲、文献汇报。
description_en: Turn a PDF paper into an 11-section structured reading outline with figure-by-figure analysis, detection of data inconsistencies, reproducibility scoring and citation-risk notes; optionally archive it into a local library.
category: writing
version: 1.0.0
author: 琅嬛
---

# 科研文献精读剖析助手

> **[kb-split-v4] 2026-12-26 两层索引改造**：原有 22 节 / 94,100 B 正文已**逐字外置**到 `litlib-guide_parts/` 下 3 个分片（单片 ≤60,000 B，节不被切断），本文件只保留原始说明 + 分片索引。原文字未改、只换路径。

## 分片索引

| 片 | 文件 | 节数 | 字节 | 首节 | 末节 |
|---:|---|---:|---:|---|---|
| 1 | `litlib-guide_parts/001.md` | 6 | 23,132 | 这个技能做什么 | Phase 2：十一板块撰写规格 |
| 2 | `litlib-guide_parts/002.md` | 6 | 59,623 | Phase 3：审计与红线 | 命令速查（分类导航库） |
| 3 | `litlib-guide_parts/003.md` | 10 | 10,434 | 定位 | 注意事项 |
