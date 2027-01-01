---
name: official-docs-retrieval
version: 1.0.0
module: KI
modules: KI,VI
description: "检索官方与开源库实时权威文档（Google Developer Knowledge + Context7 双通道）：优先 MCP 查版本化 API/CLI/配置并带 REST 兜底，严禁凭旧记忆编造签名。适用：查 Google Cloud/Gemini/Android/Chrome/Firebase 或 React/Next.js/Prisma/Python 等最新 API 与示例。不适用：学术论文检索（转 cnki-researcher）或普通网页抓正文（转 web-scrape）。"
---

# 官方与开源库实时权威文档检索（official-docs-retrieval）

通过 Google Developer Knowledge（Google 全系开发者平台官方文档）与 Context7（开源框架与第三方库版本化文档）双通道获取实时权威 API、CLI 参数与配置示例，杜绝凭旧训练记忆猜接口签名与标志位（合并自反重力插件 `retrieving-developer-knowledge` v1.0.3 与 `context7-mcp` v1.0.1）。

## 一、相邻分工与通道选择

| 查询对象 | 首选通道 | 降级兜底 | 转交边界 |
| --- | --- | --- | --- |
| Google Cloud / Gemini / Antigravity / ADK / Android / Chrome / Web / Flutter / Firebase / Go 官方规范与 `gcloud` 语法 | **通道 A：Google Developer Knowledge MCP**（`search_documents` / `get_documents` / `answer_query`） | `developerknowledge.googleapis.com/v1` REST API（`gcloud` 令牌或 `DEVELOPERKNOWLEDGE_API_KEY`） | 本机规则先核对 `AGENTS.md` 与 `capability_probe.py` |
| React / Vue / Next.js / Prisma / Supabase / FastAPI 等第三方开源库与 SDK | **通道 B：Context7 MCP**（`resolve-library-id` → `query-docs`） | `context7.com/api/v2` REST API 或 `ctx7` CLI | 搜 GitHub 真实仓库源码实现转 `system/github` |
| 学术期刊论文检索 / 单篇精读 | 不走本技能 | — | 转 `research/cnki-researcher` 或 `research/paper-close-reading` |
| 任意已知公开网页 URL 抓正文 | 不走本技能 | — | 转 `research/web-scrape` |

## 二、通道 A：Google Developer Knowledge（Google 官方技术栈）

1. **当前会话直查（不委派子代理）**：
   - 精确 CLI 标志、API 字段名、Schema、配额上限、IAM 权限（`service.resource.verb`）：调 `search_documents(query="2到5个聚焦关键词")`，再用 `get_documents(names=["documents/..."])` 取全文（资源名不带 `https://` 前缀）。
   - 概念对比、产品选型或架构总览：调 `answer_query(query="...")`。
2. **错误与限流硬判据（响应到达不等于查询成功）**：
   - 返回 `PERMISSION_DENIED`、`UNAUTHENTICATED`、HTTP 401/403 或空结果集均判查询失败，**严禁将记忆中的印象伪装成实时检索结果**。
   - 遇 **HTTP 429（`RESOURCE_EXHAUSTED`）**：`answer_query` 生成式问答配额小，立即降级改调 `search_documents`（REST 对应 `documents:searchDocumentChunks`），不视为不可恢复错误。
3. **REST API 兜底（MCP 未挂载或握手失败时）**：
   - 优先复用本机 `gcloud auth print-access-token`（若报 401/403 立即换 `gcloud auth application-default print-access-token`）加 `X-Goog-User-Project` 头请求 `https://developerknowledge.googleapis.com/v1/documents:searchDocumentChunks?query=关键词`。
   - 无 `gcloud` 时读取环境变量 `DEVELOPERKNOWLEDGE_API_KEY` 作为 `?key=` 参数；批量取文档用 `GET /v1/documents:batchGet`（单次至多 20 个 `names` 参数）。
   - 两个通道均不可达时向用户如实声明「未能连上 Developer Knowledge，以下基于已有知识作答」。详细规范见 `references/gdk-mcp-usage.md`、`references/gdk-api-fallback.md`、`references/gdk-supported-domains.md` 与 `references/gdk-attribution.md`。

## 三、通道 B：Context7（开源库与框架版本化文档）

1. **两步标准检索**：
   - **第 1 步解析库 ID**：调用 `resolve-library-id(libraryName="库名", query="查询意图")`，从候选列表中优先选**官方主包**（非社区 fork）且基准质量分高者（格式如 `/vercel/next.js`）。
   - **第 2 步单概念拉取文档**：调用 `query-docs(libraryId="/org/repo", query="单一概念查询词", version="版本号")`。
2. **三条防退化纪律**：
   - **显式传 `version` 参数**：用户或项目 `package.json`/`pyproject.toml` 锁了版本（如 `15.4.3`、`^15.4.3`、`19`）时，通过 `version` 字段传入，不手工篡改 `libraryId` 字符串。
   - **一问一概念**：问题跨多个独立概念（如同时问路由、鉴权与缓存）时，复用同一个 `libraryId` 拆成多次 `query-docs` 调用；合并塞进同一条 query 会稀释排序、只返回浅层片段。
   - **REST v2 兜底（无 MCP 时）**：
     - 查库 ID：`GET https://context7.com/api/v2/libs/search?libraryName=nextjs&query=middleware`（带 `Authorization: Bearer $CONTEXT7_API_KEY`）。
     - 取上下文：`GET https://context7.com/api/v2/context?libraryId=/vercel/next.js&query=middleware&type=txt`。

## 四、输出交付准则

- 所有命令标志、复合参数与配置片段直接对齐检索到的权威文档，注明权威 `documents/...` 资源名、库版本号或官方 URI。
- 在最终回复中直接给出自包含、可执行的完整命令或代码片段（使用清晰占位符如 `PROJECT_ID`、`REGION`），不留残缺半截示例。
