# r1549B · 16站重拉 + 3 独点落地（检索与取页）

- 日期：2026-12-23（周三，UTC+8）
- 第二轮逐站实拉：**15 站 200 / 1 站 503**（`skills.sh` 503；modelscope 4,672B 空壳，记"可取回为空"）。逐站重新取，未复用 A 轮快照。
- 深挖：`tools/parallel-search`(6,318)、`tools/searxng-search`(3,356)、pipedream `/docs` 首页 `<head>`(183,600B)、dify 首页(165,597B)、`gateway/config-browser-ui-desktop`(15,196)、`tools/music-generation`(9,766)。

## 落地 3 点

1. **文档站自曝的 agent 检索端点** → `research/web-scrape` 1.1.6→**1.1.7**（417 行），节 `## r1549B-1`。
   - `<head>` 三件套：`agent:instructions`（怎么用）、`agent:method`（本例 `GET`）、`agent:endpoint`（`/docs/.well-known/search?q={query}`，原文 `Results are returned in Markdown`）；`agentPointerHref` 与 `llms.txt` 只给目录。
   - 省在导航噪音：同一首页 183,600 B 正文不足 5,000 B，其余是 docsConfig/feature flags/navigation JSON。
   - 与 §261-263 的 `.md`/`llms.txt`（目录与单页层）区分：本条是**检索层**，增量约 50%。
   - **提升层**：工具／工作流。
2. **检索拆"自包含目标 + 2–3 条短关键词"，`session_id` 续查** → `research/web-scrape` 1.1.7→**1.1.8**（426 行），节 `## r1549B-2`。
   - `objective` 自包含 ≤5,000 字符；`search_queries` 每条 3–6 词、1–5 条、推荐 2–3 条不同角度、每条 ≤200 字符。
   - 同任务带 `sessionId` 续查（付费 1,000 字符上限、免费 100）；`client_model` 传真实 slug 会调排序；`count` 1–40、默认取 `maxResults` 或 5。
   - **提升层**：工作流／工具／可复用 Skill。
3. **不钉检索后端，核查用的是模型自带搜索** → `engineering/vi-fact-verification` 1.76.0→**1.76.1**（495 行），节 `## r1549B-3`。
   - 官方 OpenAI Responses 模型未选 provider 时用自家 web search；核查类任务必须先钉 provider 并记录 provider id/count/是否续查，否则出处不可复现。
   - 免费档（`parallel-free`，sessionId ≤100）与付费档（`parallel`，需 key、限额更高、支持目标调优）不是同一档能力，结论要标档位。
   - **提升层**：工作流／工具。

## 本轮弃用（判重后不落）

- `tools/searxng-search`(3,356)：`http://` 仅限私网/回环、类别为空时回退 `general` 一次、引擎被封时报错点名——三条都成立但属单后端实现细节，且自建 SearXNG 需长期运维，判数量堆积。
- `gateway/config-browser-ui-desktop`(15,196)、`tools/music-generation`(9,766)：前者为 Control UI 桌面壳配置，后者参数与 `seed-music-doubao` 已覆盖字段高度重合（>70%），均不落。
- `plugins/codex-supervision`(21,482)：仍待宿主腾位（`wb-subagent-delegation` 498、`agent-capability-assembly` 500），本批未落。
