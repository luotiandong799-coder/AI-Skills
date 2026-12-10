---
name: mcp-builder
description: Guide for creating high-quality MCP (Model Context Protocol) servers that enable LLMs to interact with external services through well-designed tools. Use when building MCP servers to integrate external APIs or services, whether in Python (FastMCP) or Node/TypeScript (MCP SDK).、工具过载、上下文爆、按需加载、渐进式发现、search_tools、catalog/inspect/execute、阈值切换、服务器按需连、代码模式、组合调用、沙箱执行、逐次授权、跨 server 不可信、MCP 调试、Inspector、stdio 日志、协议协商、server/discover、_meta 字段、-32022、-32602、-32021、启动路径、工具契约文本表面、别名推回、did you mean、错误即纠错清单、读后写账本、头尾落盘、四模型回归
license: Complete terms in LICENSE.txt、三原语、工具资源提示、反模式、巨型服务器、批量变体、什么时候不该用、stdio、Streamable HTTP、无状态默认、会话头、OAuth 2.1、受众绑定、签发者、细粒度范围、一次性补齐、握手是契约、协议错误、工具执行错误、isError、可重试标记、建议动作
version: 1.72.0
module: OI
modules: OI
---

# MCP Server Development Guide

## Overview

Create MCP (Model Context Protocol) servers that enable LLMs to interact with external services through well-designed tools. The quality of an MCP server is measured by how well it enables LLMs to accomplish real-world tasks.

**分工**：本技能管**建** MCP server；**调用别人托管的 MCP**（百炼 / DashScope 网关、Streamable HTTP 直连、会话头与额度排障）走 `research/bailian-mcp`——那里的裸 JSON-RPC 配方不依赖任何 MCP 客户端库。

---

# Process

## 🚀 High-Level Workflow

Creating a high-quality MCP server involves four main phases:

### Phase 1: Deep Research and Planning

#### 1.1 Understand Modern MCP Design

**API Coverage vs. Workflow Tools:**
Balance comprehensive API endpoint coverage with specialized workflow tools. Workflow tools can be more convenient for specific tasks, while comprehensive coverage gives agents flexibility to compose operations. Performance varies by client—some clients benefit from code execution that combines basic tools, while others work better with higher-level workflows. When uncertain, prioritize comprehensive API coverage.

**Tool Naming and Discoverability:**
Clear, descriptive tool names help agents find the right tools quickly. Use consistent prefixes (e.g., `github_create_issue`, `github_list_repos`) and action-oriented naming.

**Context Management:**
Agents benefit from concise tool descriptions and the ability to filter/paginate results. Design tools that return focused, relevant data. Some clients support code execution which can help agents filter and process data efficiently.

**Actionable Error Messages:**
Error messages should guide agents toward solutions with specific suggestions and next steps.

#### 工具契约是给外置 agent 的接口（r1199C-1）

来源：`help.make.com/make-ai-agent-new-best-practices`（2026-01-19，2026-12-09 r1199C 实拉）

- **名字写动作、描述写“做什么 + 何时调用 + 何时禁止”**：示例名 `Add customer email to spreadsheet`，描述 `Adds a new customer email address to the Customer Contacts spreadsheet. Do not add if email address is invalid or already exists.`。外置 agent 只靠 tool metadata 选工具，不读你的系统提示。
- **输入/输出要成契约**：字段至少声明 name / type / description / default / required / multi-line；在 instructions 里放一组 JSON 输入与输出示例，让 agent 知道该传什么、会收回什么。
- **改名要全链路同步**：工具名一改，instructions / Inputs 里所有引用同步改；只改声明不改提示，agent 会按旧名找不到工具。
- **排障就近原则**：输出不理想先改这一个工具的名字 / 描述 / schema；只有当改动对所有工具都成立时，才动全局系统提示。
- → 判据：**工具选错先查“工具契约文本”，不要先怪模型**；契约里没写“何时不该调用”，等于把拒绝条件留给模型猜。

#### 1.2 Study MCP Protocol Documentation

**Navigate the MCP specification:**

Start with the sitemap to find relevant pages: `https://modelcontextprotocol.io/sitemap.xml`

Then fetch specific pages with `.md` suffix for markdown format (e.g., `https://modelcontextprotocol.io/specification/draft.md`).

Key pages to review:
- Specification overview and architecture
- Transport mechanisms (streamable HTTP, stdio)
- Tool, resource, and prompt definitions

#### 1.3 Study Framework Documentation

**Recommended stack:**
- **Language**: TypeScript (high-quality SDK support and good compatibility in many execution environments e.g. MCPB. Plus AI models are good at generating TypeScript code, benefiting from its broad usage, static typing and good linting tools)
- **Transport**: Streamable HTTP for remote servers, using stateless JSON (simpler to scale and maintain, as opposed to stateful sessions and streaming responses). stdio for local servers.

**Load framework documentation:**

- **MCP Best Practices**: [📋 View Best Practices](./reference/mcp_best_practices.md) - Core guidelines

**For TypeScript (recommended):**
- **TypeScript SDK**: Use WebFetch to load `https://raw.githubusercontent.com/modelcontextprotocol/typescript-sdk/main/README.md`
- [⚡ TypeScript Guide](./reference/node_mcp_server.md) - TypeScript patterns and examples

**For Python:**
- **Python SDK**: Use WebFetch to load `https://raw.githubusercontent.com/modelcontextprotocol/python-sdk/main/README.md`
- [🐍 Python Guide](./reference/python_mcp_server.md) - Python patterns and examples

#### 1.4 Plan Your Implementation

**Understand the API:**
Review the service's API documentation to identify key endpoints, authentication requirements, and data models. Use web search and WebFetch as needed.

**Tool Selection:**
Prioritize comprehensive API coverage. List endpoints to implement, starting with the most common operations.

---

### Phase 2: Implementation

#### 2.1 Set Up Project Structure

See language-specific guides for project setup:
- [⚡ TypeScript Guide](./reference/node_mcp_server.md) - Project structure, package.json, tsconfig.json
- [🐍 Python Guide](./reference/python_mcp_server.md) - Module organization, dependencies

#### 2.2 Implement Core Infrastructure

Create shared utilities:
- API client with authentication
- Error handling helpers
- Response formatting (JSON/Markdown)
- Pagination support

#### 2.3 Implement Tools

For each tool:

**Input Schema:**
- Use Zod (TypeScript) or Pydantic (Python)
- Include constraints and clear descriptions
- Add examples in field descriptions

**Output Schema:**
- Define `outputSchema` where possible for structured data
- Use `structuredContent` in tool responses (TypeScript SDK feature)
- Helps clients understand and process tool outputs

**Tool Description:**
- Concise summary of functionality
- Parameter descriptions
- Return type schema

**Implementation:**
- Async/await for I/O operations
- Proper error handling with actionable messages
- Support pagination where applicable
- Return both text content and structured data when using modern SDKs

**Annotations:**
- `readOnlyHint`: true/false
- `destructiveHint`: true/false
- `idempotentHint`: true/false
- `openWorldHint`: true/false

---

### Phase 3: Review and Test

#### 3.1 Code Quality

Review for:
- No duplicated code (DRY principle)
- Consistent error handling
- Full type coverage
- Clear tool descriptions

#### 3.2 Build and Test

**TypeScript:**
- Run `npm run build` to verify compilation
- Test with MCP Inspector: `npx @modelcontextprotocol/inspector`

**Python:**
- Verify syntax: `python -m py_compile your_server.py`
- Test with MCP Inspector

See language-specific guides for detailed testing approaches and quality checklists.

---

### Phase 4: Create Evaluations

After implementing your MCP server, create comprehensive evaluations to test its effectiveness.

**Load [✅ Evaluation Guide](./reference/evaluation.md) for complete evaluation guidelines.**

#### 4.1 Understand Evaluation Purpose

Use evaluations to test whether LLMs can effectively use your MCP server to answer realistic, complex questions.

#### 4.2 Create 10 Evaluation Questions

To create effective evaluations, follow the process outlined in the evaluation guide:

1. **Tool Inspection**: List available tools and understand their capabilities
2. **Content Exploration**: Use READ-ONLY operations to explore available data
3. **Question Generation**: Create 10 complex, realistic questions
4. **Answer Verification**: Solve each question yourself to verify answers

#### 4.3 Evaluation Requirements

Ensure each question is:
- **Independent**: Not dependent on other questions
- **Read-only**: Only non-destructive operations required
- **Complex**: Requiring multiple tool calls and deep exploration
- **Realistic**: Based on real use cases humans would care about
- **Verifiable**: Single, clear answer that can be verified by string comparison
- **Stable**: Answer won't change over time

#### 4.4 Output Format

Create an XML file with this structure:

```xml
<evaluation>
  <qa_pair>
    <question>Find discussions about AI model launches with animal codenames. One model needed a specific safety designation that uses the format ASL-X. What number X was being determined for the model named after a spotted wild cat?</question>
    <answer>3</answer>
  </qa_pair>
<!-- More qa_pairs... -->
</evaluation>
```

---

# Reference Files

## 📚 Documentation Library

Load these resources as needed during development:

### Core MCP Documentation (Load First)
- **MCP Protocol**: Start with sitemap at `https://modelcontextprotocol.io/sitemap.xml`, then fetch specific pages with `.md` suffix
- [📋 MCP Best Practices](./reference/mcp_best_practices.md) - Universal MCP guidelines including:
  - Server and tool naming conventions
  - Response format guidelines (JSON vs Markdown)
  - Pagination best practices
  - Transport selection (streamable HTTP vs stdio)
  - Security and error handling standards

### SDK Documentation (Load During Phase 1/2)
- **Python SDK**: Fetch from `https://raw.githubusercontent.com/modelcontextprotocol/python-sdk/main/README.md`
- **TypeScript SDK**: Fetch from `https://raw.githubusercontent.com/modelcontextprotocol/typescript-sdk/main/README.md`

### Language-Specific Implementation Guides (Load During Phase 2)
- [🐍 Python Implementation Guide](./reference/python_mcp_server.md) - Complete Python/FastMCP guide with:
  - Server initialization patterns
  - Pydantic model examples
  - Tool registration with `@mcp.tool`
  - Complete working examples
  - Quality checklist

- [⚡ TypeScript Implementation Guide](./reference/node_mcp_server.md) - Complete TypeScript guide with:
  - Project structure
  - Zod schema patterns
  - Tool registration with `server.registerTool`
  - Complete working examples
  - Quality checklist

### Evaluation Guide (Load During Phase 4)
- [✅ Evaluation Guide](./reference/evaluation.md) - Complete evaluation creation guide with:
  - Question creation guidelines
  - Answer verification strategies
  - XML format specifications
  - Example questions and answers
  - Running an evaluation with the provided scripts

## 出网白名单要写到“端口与主机写法”这一层，且热更新不追溯已打开目标（r1203C-1）

来源：GitHub `ChromeDevTools/chrome-devtools-mcp`·`docs/configuration.md`，2026-12-10 r1203C 实拉；逐串命中 `--allowedUrlPattern` / `--blockedUrlPattern` / `an omitted port matches only the scheme's default port` / `the hostname must match exactly` / `a regexp group ... is rejected` / `targets already open ... remain attached`

- 出网限制用 **URL Pattern**，不是正则：带 regexp 分组、命名分组、部分 IPv4 通配（`127.0.0.*`）的写法会被拒绝，因为它在重定向与子资源上无法保证执行。要写就写**精确值或 `*` 通配**。
- 省略端口**只匹配该 scheme 的默认端口**：`https://internal.corp/*` 不匹配 `https://internal.corp:8443/*`；要覆盖任意端口得写 `:*`。主机名必须**完全相等**，`internal.corp.`（末尾点）是另一台主机。
- 策略热更新只约束**之后**的请求与导航；更新前已经打开的目标仍保持连接。→ 判据：**“我加了白名单”不等于“当前会话已收口”**——改完策略要关掉旧页面/旧会话，否则既有的口子还在。
- 同上，`--allowedUrlPattern` 需要 Chrome 149+。→ 判据：**安全开关有版本依赖，部署前先验目标浏览器版本**，别在低版本上以为已生效。
- **提升层**：工具（出网白名单配置）/ 安全策略（策略生效边界）/ 可复用 Skill（URL Pattern 写法清单）。

> 学习轮/来源条目共 119 节，原文已整段下沉 `references/knowledge-base.md`（按 `rXXXX` 或关键词检索）；正文只保留常驻操作手册。

## r1213C-2 · 先读 OpenAPI 再包 MCP 工具：成功 envelope / 兄弟分页 / 不透明 ID / 204 与图片字节都要按契约分支（来源：skills.sh `designed-by-ai/skills/design-mobile-apps` 77,368B / 2,145 字，2026-12-10 r1213C 本轮重拉；逐串命中 `Successful JSON wraps its payload in data` / `lists also include sibling pagination` / `Errors use top-level code, status and message` / `opaque 11-character tokens` / `no type prefix` / `track each one by the response field it arrived in` / `write the body to a file` / `Piping JSON through echo corrupts it` / `204 has no body` / `image bytes` / `OpenAPI spec`）

- **先读 spec，再生成工具**：该 API 在 `/api/v1/*`，Bearer 认证，OpenAPI 在 `/api/v1/spec.json`；**契约细节不在摘要里，必须拉 spec**。不要按“常见 REST 习惯”猜端点、字段或错误形状。
- **成功与失败是两套形状**：成功 JSON 把载荷包在 `data` 里，列表另带**同级分页**（sibling pagination）；错误是顶层 `code/status/message`，可选 `data.url`。MCP 工具的输出 schema 要保留这层结构，不要随手 flatten 成“直接返回数组”，否则调用方拿不到分页游标与错误码。
- **ID 是不透明令牌，不能从形状推断类型**：11 字符如 `V1StGXR8Z5j`，**没有类型前缀**；同一个 ID 可能是 project / screen / component / version / theme，只能按“它从哪个响应字段来”追踪。→ 判据：**变量名与参数名必须带实体语义**（`project_id` / `screen_id`），不能叫 `id` 后靠猜；也不要用正则从 ID 解析类型。
- **响应类型按状态/内容分支**：截图与分享卡返回图片字节，`204` 无 body；包装层不能无条件 `json.loads`，要先看 status 与 content-type，再决定走 JSON、二进制还是空返回。
- **解析前先落盘**：把 body 写到文件（`curl -o run.json`）再解析；用 `echo` 管道传 JSON 会被 shell 破坏——zsh 会把字符串值里的转义 `\n` 展开成真换行，JSON 直接失效。→ 判据：**工具代码里 JSON 一律走 argv/stdin 或临时文件，绝不做 shell 字符串插值**。
- **提升层**：工具（MCP 输出契约）/ 工作流（spec → 工具生成 → 契约测试）/ 可复用 Skill（API 包装检查单）。触发词：OpenAPI spec、success envelope、data wrapper、sibling pagination、top-level code/status/message、opaque 11-character token、no type prefix、track by response field、204 no body、image bytes、curl -o run.json、echo corrupts JSON。
