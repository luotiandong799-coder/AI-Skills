---
name: mcp-builder
description: 用 Python（FastMCP）或 Node/TS（MCP SDK）设计与构建高质量 MCP Server，含工具粒度、错误处理与渐进发现。适用：新建、重构、测试自建 MCP 服务。不适用：仅直连现成百炼托管 MCP（转 bailian-mcp）或本地工具管线治理（转 wb-tool-governance）。
license: Complete terms in LICENSE.txt、三原语、工具资源提示、反模式、巨型服务器、批量变体、什么时候不该用、stdio、Streamable HTTP、无状态默认、会话头、OAuth 2.1、受众绑定、签发者、细粒度范围、一次性补齐、握手是契约、协议错误、工具执行错误、isError、可重试标记、建议动作
version: 1.93.0
module: OI
modules: OI
---

# MCP Server Development Guide（MCP 服务端开发指南）

用 Python（FastMCP）或 Node/TS（MCP SDK）设计与实现工具清晰、错误处理完备且支持渐进发现的高质量 MCP 服务。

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

## r1213C-2 · （全文已下沉 references/knowledge-base.md 同名小节，r1461A-1 正文预算下沉）
## r1230B-3 · （全文已下沉 references/knowledge-base.md 同名小节，r1462B-1 正文预算下沉）
## r1231A-3 · 连接器授权的三道边界：单开关跨域是反例、写权限按创建者收窄、体积上限决定走链接（来源：Activepieces《How to Use Claude Connectors: A 2026 Guide》2026-12-11，`https://www.activepieces.com/blog/how-to-use-claude-connectors-a-2026-guide`，2026-12-11 r1231A 本轮实拉；逐串命中 `can't change files it didn't create` / `require your approval by default` / `12MB`）

- **★单开关跨域授权就是最小权限缺口**：Drive 与 Gmail 由同一个 Enable 按钮一次授权，等于“同意读文件”同时“同意读邮件”。判据：自己配连接器按数据域拆授，别用一个开关换省事。
- **★写权限按对象归属收窄，不按“能否写”一刀切**：允许创建新文件、经批准发送或修改**自己创建的**文件，但不能改不是它创建的文件——把“写权限”变成“对自己产物的权限”，爆炸半径天然受限。
- **默认逐次批准 + 组织级可禁用**：连接器动作默认要人工确认；管理端能按组织禁用某个连接器，并审计“谁把账号连了上来”。
- **体积上限决定路径而不是报错**：Gmail 附件 12MB 上限，超限时正文可读、附件解析失败——先给“改用云链接”的替代路径，别让失败暴露成“AI 读不懂”。
- **提升层**：工具（连接器授权拆分）/ 可复用 Skill（权限三分法：数据域 / 对象归属 / 体积上限）。触发词：single toggle cross-domain、files it didn't create、approval by default、12MB attachment cap。

## r1231B-3 · 工具契约里的隐藏默认：三可原则与内容分隔符
- **★内容以连字符开头会被当成参数解析**：prompt 以 "- " 开头时命令行 harness 视作未知 flag，1 秒内崩掉，该类任务 100% 失败；调用方必须在内容前加 `--`，工具方要在文档里写明这条分隔约定。
- **★隐藏的 per-call 上限比没有上限更危险**：目录外的模型继承了未声明的 16,384 token/次上限，89 次 rollout 中 17 次在推理中途被截断，且 17 次全失败；直到把 maxTokens 显式写进 models.json 才消失。→ 判据：**任何默认值都要满足"三可"——可发现（文档/配置能查到）、可覆盖（显式写入即生效）、可回读（运行后能确认实际生效值）**。
- **★默认值必须跟规模联动，不能硬编码**：同一个默认在 1M 窗口成立、在 131k 窗口把压缩阈值压到 32k（见 r1231B-2）；跨规模复用同一绝对默认值，等于给不同规模埋同一颗雷。
- **★与既有 MCP 类型化接口条目的分工**：已有条目管"参数 schema 校验 + 最小权限"；本条补**隐藏默认值的暴露义务、内容/参数分隔、默认随规模联动**，重叠约 35%，独有增量 >60%。
- **★落地动作**：接任何新 CLI/工具先做"最小契约探针"——用一段以 `-` 开头的内容跑一次看是否被当 flag；再用一段超长输入跑一次看默认上限是否静默截断。
- **★与 r1213A-1 分工**：那条管工具输出入口的字节闸（拒整文件、截断替换）；本条管工具输入侧的默认值与分隔符，一出一入不重复，独有增量 >80%，可照单逐项检查。
- **提升层**：工具（工具契约设计）/ 可复用 Skill（默认值三可检查单 + CLI 内容分隔约定）。触发词：hidden default、maxTokens、unknown CLI flag、`--` separator、discoverable/overridable/readback。

## r1232A-1 · 身份类 MCP 的工具面要按“能力组”拆读写账：33 端点 12 读（全文见 references/knowledge-base.md）
## r1232B-3 · 凭据托管的三种形态与“不许换凭据兜底”：出站哨兵替换、未知哨兵拒发（全文见 references/knowledge-base.md）
## r1239B-1 · MCP 的两个名字是两套配置面：可调用名 `mcp__plugin_*（全文见 references/knowledge-base.md）
## r1264B-2 · 词表组合：overrides 整体替换、别名只是查询图、一个父清单（全文见 references/knowledge-base.md）
## r1265A-2 · 工具上下文里"事实≠授权"：守卫放在效果前最后一个同步写口（全文见 references/knowledge-base.md）
## r1266B-1 · 检索工具的三模式契约：默认 all→any 重试，显式模式永不重试（全文见 references/knowledge-base.md）
## r1267B-1 · 工具入参 schema 的 128 层红线：超深子 schema（全文见 references/knowledge-base.md）
## r1267B-2 · 跨 provider 的 schema 规整：显式声明开放字典（全文见 references/knowledge-base.md）
## r1268B-3 · 后端选择的三种状态：有偏好顺序、未钉住可轮转、钉住即锁定（全文见 references/knowledge-base.md）
## r1270B-1 · MCP 服务器供给的技能是“正文-only”：七个（全文见 references/knowledge-base.md）
## r1270C-3 · 控制面收敛成一个 Service API，CLI 与 MCP（全文见 references/knowledge-base.md）
## r1272B-1 · 发现层公开、调用层鉴权：MCP 工具面的“两档门”（全文见 references/knowledge-base.md）
## r1340B-1 · 产物 rev 只由 mtime/ctime/size 派生、不哈希字节（全文见 references/knowledge-base.md）
## r1340B-2 · 启动严、运行宽：激活期聚合成一次响亮失败，稳态单点只 warn（全文见 references/knowledge-base.md）
## r1340B-3 · 未知或过期资源一律 404，绝不让回退页把 HTML 当 JS 交出去（全文见 references/knowledge-base.md）
## r1340B-4 · 启动请求按 3 KiB（UTF-8 字节、按较长形态量）贪心切批（全文见 references/knowledge-base.md）
## r1340B-5 · 同一张图按主体投影：宿主拿配置值、其他主体只拿 schema 默认（全文见 references/knowledge-base.md）
## r1341B-1 · 匹配序三段 + 准入三态：deny 静默 403，无决定时（全文见 references/knowledge-base.md）
## r1341B-2 · 注册器用“碰撞即抛”表达组合契约：命名路由、upgrade（全文见 references/knowledge-base.md）
## r1341B-3 · 进程内读是“同一 URL 的无交换应答”，语义差必须逐项写进契约（全文见 references/knowledge-base.md）
## r1341B-4 · handler 拥有响应生命周期，resource 只交（全文见 references/knowledge-base.md）
## r1341B-5 · 启动期一律硬失败，运行期只降级到 400；关闭要 close +（全文见 references/knowledge-base.md）
## r1346B-1 · 工具暴露的三道门：会话才是"表面"判据、schema 不点别家工具（全文见 references/knowledge-base.md）
## r1347B-4 · 覆盖策略按类型声明：同类发现里的"谁盖谁"不能只有一种（全文见 references/knowledge-base.md）
## r1350A-1 · 工具描述只有一个权威源：schema 里的那条模型才看得到，注册表的（全文见 references/knowledge-base.md）
## r1461A-1 · MCP 报错文案是工具契约的一部分：949/3001 条在教 agent 做它做不到的事，模型越强损失越大（来源：arXiv 2609.35381《MCP Error Messages Written for Developers Hurt the Most Capable Agents Most》，2026-09-28 提交（v2 09-29），150 个常用 MCP server / 3,001 条错误信息 / 5 个 OpenAI 模型跑 BFCL 任务；2026-12-19 r1461A 实拉 abs；逐串判重 `2609.35381` 0 · `MCP 报错` 0 · `报错文案` 0）（全文见 references/knowledge-base.md §r1461A-1，本行仅留路由）

## r1462B-1 · 工具调用与 JSON Schema 同时开会把工具"锁死"：约束语法掩码让工具 token 不可达，TIR 100%→0%，改两遍执行 0%→100%（来源：arXiv 2606.25605《Constraint Tax in Open-Weight LLMs: An Empirical Study of Tool Calling Suppression Under Structured Output Constraints》，2026-06-24，生产 Agent 系统复现 + 多模型族/多部署；2026-12-19 r1462B 实拉 abs 与 html 表格；逐串判重 `2606.25605` 0 · `Tool Suppression` 0 · `约束税` 0）（全文见 references/knowledge-base.md §r1462B-1，本行仅留路由）

## r1491C-2 · 本机只读 MCP 是同一份数据的最省事出口：stdio、不开端口、不外发（全文见 references/knowledge-base.md）
## r1613C-2 · 资源拒绝四类型与恢复文案：fixed_ceiling / adjustable_budget / host_capacity / ambiguous_selector，required_value 不编造、不发明设置（全文见 `references/knowledge-base.md` §r1613C-2；提升层：工具／可复用 Skill）

## r1616C-2 · MCP 输入先过传输层名额：默认 1,024 个数组元素/对象成员（全文见 references/knowledge-base.md）
## r1618B-2 · managed-mcp.json 锁死工具面时：清单外服务器全忽略（全文见 references/knowledge-base.md）

## 2026-12-30 · 本机 MCP 中枢（云端 AI 接本机手眼）：权限只能逐级收紧、改码验证失败即回滚、反向派单走文件回执（来源：npm `gemini-local-master-hub@2.11.8` 实拉解包核对源码，维护者 cxbxujia，AGPL-3.0-only，无 provenance attestation；GitHub `441777523/gemini-local-master-hub` 当日 API 404、搜索作者 0 结果，故以 npm 包为唯一实证；README 声称的 114/114 测试与 Antigravity 三插件本体未核实）

- **★多来源权限合并只能取交或取低档，不能相加放宽**：`security-core.mjs` 定义 `PROFILE_RANK = { readonly: 0, standard: 1, power: 2 }`，`mergeSecurityProfile` 对各方档位取较低者；`server.mjs` 的 `policyOverrides.enabledToolGroups` 只与全局 `enabledToolGroups` 取交集。判据：哪一端"给权即放行"就是越权口子。
- **★缺省全开的前提是"显式写错就关死"**：空或未配置的 profile 回落最宽的 `power`，拼成未知字符串则回落最窄的 `readonly`；`normalizeToolGroups` 把空数组当 `null`（全开），非空但无一个有效组名则成空数组（全禁，fail-closed）。判据：默认值要在文档里写明实际档位，别让使用者以为没写等于只读。
- **★批量改本机文件要有气囊三件套**：`batch_edit` 提供 `expectedSha256`（改前哈希不符即中止）、`dryRun`（只验匹配数与字节差）、`rollbackOnFail`（verify 命令非零时从改前备份还原全部被改文件），`verify.command` 超时 5–55 秒、默认 30 秒；`lib/storage-memory.mjs` 另有 checkpoint（`maxCheckpoints = 50`）与恢复接口兜底。判据：并发冲突检测、预演、失败回滚缺一项都不算可放手。
- **★反向派单用"落盘回执 + 续等"收口**：`ask-gemini-mcp.mjs` 默认超时 150 秒（可调 15–600），宿主总上限 `MCP_HOST_MAX_TOTAL_SEC = 170`，超时后以 `waitSec` 异步续等；`newChat` 显式开新会话防占线；回执保留默认 7 天（1–90 天），内容限 ≤300 字加文件清单；桌面调 Gemini.exe 走 UIA/MSAA 层，可用 `ASK_GEMINI_USE_MSAA`。判据：长任务别塞进一次同步调用，拆成"回执落盘、轮询续等、过期清理"三段。
- **暴露面与 Windows 坑（README 记录、源码未逐条复现）**：9 组 53 工具（core 14／git 3／exec 6／agents 7／memory 3／desktop 15／browser 3／cocos 1／mcp_hub 1），`--stdio` 默认不开端口；远程接入按 SecretPath 或 OAuth2.1+PIN，隧道可选 Tailscale Funnel、Cloudflare Named Tunnel、ngrok。Chrome `form-action` 策略会拦 Google OAuth 回调，需同源 HTML 中转；`--disable-features=CalculateNativeWinOcclusion` 仅在 README 出现；Node 24.x 遇循环 junction 调 `fs.cpSync` 崩 `0xC0000409`（改用 Node 22.24+）；PS 5.1 `-EncodedCommand` 走 UTF-16LE、脚本超 28KB 应落 UTF-8 BOM 的 `.ps1`；8.3 短路径、`\\?\` 前缀、`::$DATA` 流名可绕过朴素路径检查。
- **与既有条分工**：`r1272B-1` 管发现层与调用层两档门，`gateway-hardening` 管网关暴露，`si-safety` 管注入防护；本条补多来源授权合并、改码回滚、反向派单回执三件本机控制面机制，重叠约 20%。
- **提升层**：工具（本机 MCP 中枢的权限合并／回滚／回执参数）／工作流（先交约束再交执行）／可复用 Skill。触发词：gemini-local-master-hub、本机 MCP 中枢、mergeSecurityProfile、rollbackOnFail、expectedSha256、ask-gemini 回执、waitSec。
- 全文见 `references/knowledge-base.md` §2026-12-30-glmh。
