---
name: cnki-researcher
display_name: 中国知网 CNKI 全流程文献研究
version: 2.0.1
module: KI
modules: KI,OI
description: 执行中国知网（CNKI）检索、筛选、精读、下载、证据表、BibTeX 导出与断点续传全流程（已合并原 11 个 cnki-* 子技能）。适用：查知网/CNKI、高级检索、期刊浏览、翻页解析、PDF 下载、筛选与引用导出。不适用：单篇深度批判精读（转 paper-close-reading）或引用真伪核验（转 citation-fabrication-guard）。
---

# 中国知网 CNKI 全流程文献研究（cnki-researcher）

通过一套统一的浏览器交互流程完成 CNKI 学术期刊检索、去重冻结、筛选、全文/摘要读取、PDF 下载、引用导出与可断点续传的实证对比表（合并自原 12 个 `cnki-*` 技能，共享同一浏览器接入与证据规则，零信息丢失）。

## 一、相邻分工

| 场景 | 路由 |
|---|---|
| CNKI 检索、筛选、下载、导出、实证对比表、续传 | **本技能**（按下方阶段路由读取 `references/stages/*.md`） |
| 单篇论文深度批判性精读（D/C/A 卡） | `research/paper-close-reading` |
| AI 给出文献/DOI 真实性核验 | `research/citation-fabrication-guard` |
| 通用网页抓取 / 全网调研 | `research/web-scrape` / `research/agent-reach` |

## 二、阶段路由表（按需读 `references/stages/`，勿一次性全载）

| 阶段 | 参考文件 | 脚本/数据契约 | 原技能名（触发别名） |
|---|---|---|---|
| 1. 关键词基础检索 | [cnki-search.md](./references/stages/cnki-search.md) | — | `cnki-search` |
| 2. 多条件高级检索 | [cnki-advanced-search.md](./references/stages/cnki-advanced-search.md) | — | `cnki-advanced-search` |
| 3. 期刊与卷期浏览 | [cnki-journal-browse.md](./references/stages/cnki-journal-browse.md) | — | `cnki-journal-browse` |
| 4. 翻页/排序/每页条数 | [cnki-navigate-pages.md](./references/stages/cnki-navigate-pages.md) | — | `cnki-navigate-pages` |
| 5. 提取并去重结果页 | [cnki-parse-results.md](./references/stages/cnki-parse-results.md) | — | `cnki-parse-results` |
| 6. 详情/摘要/全文读取 | [cnki-paper-detail.md](./references/stages/cnki-paper-detail.md) | — | `cnki-paper-detail` |
| 7. 下载 PDF（默认不代下 CAJ） | [cnki-download.md](./references/stages/cnki-download.md) | — | `cnki-download` |
| 8. 导出引用 / 转 UTF-8 BibTeX | [cnki-export.md](./references/stages/cnki-export.md) | `scripts/convert.py` + `references/formats.md` | `cnki-export` |
| 9. 按纳入/排除标准筛选出表 | [cnki-screening.md](./references/stages/cnki-screening.md) | — | `cnki-screening` |
| 10. 实证论文证据对比 Excel | [cnki-evidence-table.md](./references/stages/cnki-evidence-table.md) | — | `cnki-evidence-table` |
| 11. 事务台账与断点续传 | [cnki-resume.md](./references/stages/cnki-resume.md) | `scripts/workflow.py` + `references/schema.md` | `cnki-resume` |

## 三、端到端执行顺序

1. 明确数据库、检索词/字段、时间范围、排序、目标条数与引用范围；默认「学术期刊」，"2023 年以来"取 `2023-01-01` 至今。
2. 按阶段 1/2/4/5 执行检索并冻结唯一、带源链接的结果清单（保留站点排名）。
3. 仅基于标题/摘要与研究问题筛选子集，说明入选理由并保留原编号；不得擅自替换列表外文献。
4. 按阶段 6 读取详情：只有拿到可读全文才标「全文分析」，否则显式标「摘要/预览分析」；需下载时走阶段 7，默认 PDF，建 `Downloads/CNKI/YYYY-MM-DD` 目录后保存验证，无 PDF 时不静默改下 CAJ。
5. 需筛选表/证据表/续传时，从任务起点启用阶段 11 台账（`scripts/workflow.py`）并配合阶段 9/10，续作前先读现有队列复用已完成记录。
6. 按阶段 8 导出引用（未指定范围时分别导出全列表与入选子集）。
7. 交付前核对标题/标识符、去重、导出条数与文件路径；输出检索清单、结果列表、阅读分析、`.bib` 与局限说明。**受阻阶段绝不宣称已完成**。

## Browser and access

Optional paid screening: use cnki-jev only when installed and explicitly enabled
for this task with an authorized title/abstract upload scope and budget. Read its
SKILL.md before use. Otherwise keep the baseline workflow. Jev proposals do not
replace frozen criteria, source evidence, or the existing screening ledger.

Use the user's available browser connector. Claude Code: Chrome DevTools MCP
(list pages → select page → take snapshot → interact). Codex: use its available
browser skill/tool and documented API. WorkBuddy: the `browser-skill` CLI (`bsk`)
— `bsk session start` → `bsk navigate <url> --session <id>` → `bsk snapshot` →
interact → `bsk session stop <id>` (mandatory, even on error paths). Read that
tool's instructions first; do not assume Chrome DevTools names exist in the other
runtimes. If no connector is available, report the missing dependency, without
installing it implicitly.

Start at an already-open CNKI official/authorized institutional entry. Otherwise
**default to the domestic CNKI site**, in this order:
1. https://kns.cnki.net/kns8s/defaultresult/index — domestic 检索 entry (verified
   working: renders 主题 + 学术期刊 controls and the result table, and honours an
   institutional login).
2. https://www.cnki.net/ — domestic homepage, only if the entry above is unreachable.

Never start at an overseas mirror (oversea.cnki.net, global.cnki.net,
data.oversea.cnki.net, scholar.cnki.net, ar.oversea.cnki.net or similar).
Detection: if the page title is "CNKI Overseas" or the host contains `oversea`,
you are on the international platform — www.cnki.net may silently redirect there
depending on the network exit point. Navigate straight to the kns.cnki.net entry
above instead of staying on the mirror.
Preserve the current institution route and observed links; do not reconstruct
proxy URLs or trust a hostname solely because it contains "cnki".
Inspect current visible controls before acting; refresh observations after navigation.
Do not invent selectors, search API payloads, article URLs, download hashes or session tokens.
Use read-only DOM extraction only if supported and grounded in observed markup.
If an operation fails twice without progress, preserve completed records and report
the blocker. Login and CAPTCHA require user intervention under the runtime policy;
do not evade detection or bypass access controls. Do not export cookies or credentials.
Close owned temporary tabs when finished, retaining only a page needed for user handoff.

### Overseas fallback (last resort only)
Fall back to an overseas mirror only when the domestic site is genuinely
unreachable or blocked for the user — for example kns.cnki.net times out, returns
a network/ISP block page, or shows an access blocker with no institutional route
available. When that happens:
1. Tell the user explicitly that the domestic site failed, state the observed
   reason (timeout, block page, missing institution entitlement), and say you are
   switching to the international platform.
2. Record which platform produced every result: the overseas edition indexes a
   different corpus, so counts, full text and export formats are not comparable
   with domestic CNKI results.
3. Re-check whether an authorized domestic route exists before continuing; if the
   user has one, ask before settling for the overseas edition.
Do not treat a plain redirect to oversea.cnki.net as "the domestic site is down"
by itself — navigate to the kns.cnki.net entry first.

## Evidence
This release is a UI-guided workflow, not a tested site scraper. In development,
www.cnki.net redirected to oversea.cnki.net; Chinese language selection reached
/chn/, exposing 主题, 搜索, 高级检索 and 出版物检索. Clicking 高级检索 on the
overseas platform triggered a puzzle CAPTCHA before query submission.
A later run opened https://kns.cnki.net/kns8s/defaultresult/index directly: the
domestic 检索 page rendered 主题/学术期刊 controls and a result table, an
institutional login was recognised, and a 主题 keyword search returned 总库 /
学术期刊 / 学位论文 counts without a CAPTCHA. The domestic entry is therefore the
verified default; the overseas platform is fallback only (see above).
Domestic full-text download and export controls remain unverified. Treat domestic
and international platforms separately. Never report an attempted click as a
successful search/export/download. Keep publication date, online-first date and
indexing date distinct. Missing fields stay missing.

## 2027-01-02 回归 · BibTeX 导出：url/doi 是 verbatim 字段，不得套正文 LaTeX 转义（convert.py）

- **规则**：title、author、journal 等文本字段继续走 escape()；url 与 doi 属于 BibLaTeX §2.2.1 的 verbatim／URI 字段，必须原样写出，只在 normalize() 前置校验（拒绝花括号、反斜杠与空白）。否则 URL 里的下划线、查询串 &、百分号编码 %20、锚点 # 与波浪号 ~ 会被写成 \_、\&、\%20、\#、\textasciitilde{}，导致链接与 DOI 解析失败。
- **验证**：在仓库根目录运行：

```bash
python3 research/cnki-researcher/scripts/test_convert_bibtex.py
```

- **来源**：GitHub papis/papis 的 papis/bibtex.py（commit 1b3bfa739b8b0b01ec150fb702448377c5ad56b1，blob 147f46c7881d5e7772b7716e45f80f5d14c57bc5）定义 bibtex_verbatim_fields = {"doi", "eprint", "file", "pdf", "url", "urlraw"}，注释写明 Verbatim fields and URI fields in Section 2.2.1；其 CHANGELOG 记有 Do not escape verbatim BibTeX fields like url (#739)。GitHub krmdel/organon 的 bibtex-format.md（commit 3e14a3d7644950ee4be69576968ebd984c46951b）也要求只对标题、作者等实际文本内容做 LaTeX 转义。
