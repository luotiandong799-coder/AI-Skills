---
name: mcp-builder
description: 用 Python（FastMCP）或 Node/TS（MCP SDK）设计与构建高质量 MCP Server，含工具粒度、错误处理与渐进发现。适用：新建、重构、测试自建 MCP 服务。不适用：仅直连现成百炼托管 MCP（转 bailian-mcp）或本地工具管线治理（转 wb-tool-governance）。
license: Complete terms in LICENSE.txt、三原语、工具资源提示、反模式、巨型服务器、批量变体、什么时候不该用、stdio、Streamable HTTP、无状态默认、会话头、OAuth 2.1、受众绑定、签发者、细粒度范围、一次性补齐、握手是契约、协议错误、工具执行错误、isError、可重试标记、建议动作
version: 1.92.4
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

## r1232A-1 · 身份类 MCP 的工具面要按“能力组”拆读写账：33 端点 12 读 21 写、九组各配一条最小 scope、日志组只读（来源：Activepieces《Okta MCP Server: Setup Guide for Group Management》2026-12-10，`https://www.activepieces.com/blog/okta-mcp-server-setup-guide-for-group-management` 2,896 词，2026-12-11 r1232A 本轮实拉；逐串命中 `33 distinct functional endpoints` / `okta.users.manage` / `okta.groups.manage` / `okta.apps.manage` / `okta.factors.manage` / `okta.logs.read` / `okta.policies.manage` / `okta.roles.manage` / `okta.schemas.read` / `okta.trustedOrigins.manage` / `OAuth 2.0 scopes dictate exactly what the MCP server c`）

- **★工具目录要先拆“读账/写账”再谈最小权限**：官方服务 33 个端点里 12 个只读、21 个写（用户管理 8 端点=3 读 5 写，组成员 6=2 读 4 写，应用访问 5=2 读 3 写，因子登记 4=1 读 3 写，系统日志 3=3 读 0 写，策略评估 2=1 读 1 写，角色指派 2=0 读 2 写，关联对象 2=1 读 1 写，受信来源 1=0 读 1 写）。判据：**给 agent 开目录时按组报“几读几写”，只读组单独暴露**（日志/审计类天然只读），别把一个 server 的整体授权当最小权限。
- **★凭据由服务端代持，模型端不拿 raw API key**：原文“allows large language models to interact with identity resources without requiring the model to manage raw API keys”。判据：**身份/权限系统的访问一律走服务端 OAuth 代持**，模型侧只见工具与结果，不见密钥；这是比“把 key 存进环境变量再给工具”更硬的边界。
- **★scope 按能力组逐条映射，不按 server 级一把梭**：九组各对应 `okta.*.manage`/`*.read`，授权粒度与能力组同名。判据：**授权清单要能反向查到“这个组为什么需要这条 scope”**，拼不回去就是授权过宽。
- **★与 r1231A-3 的分工**：那条按“对象归属”收窄写权限（只能改自己创建的）、按体积上限改走链接；本条补**按能力组拆读写账、组级 scope 映射、身份系统凭据代持**，重叠约 45%，独有增量 >50%，两条合用才覆盖“谁能写、写什么、以什么身份写”。
- **提升层**：工具（MCP 工具目录与授权模型）/ 可复用 Skill（身份类连接器的读写分账表）。触发词：33 endpoints、12 read 21 write、okta.*.manage、raw API key 代持、capability group scope、read-only logs group。

## r1232B-3 · 凭据托管的三种形态与“不许换凭据兜底”：出站哨兵替换、未知哨兵拒发、可隔离 owner 降级启动（来源：docs.openclaw.ai《Secrets》`https://docs.openclaw.ai/start/why-openclaw/secrets.md` 650 词，2026-12-11 r1232B 本轮实拉；逐串命中 `SecretRef` / `env`, `file`, `exec` / `Retryable resolution failures for mapped, isolatable owners let the Gateway start degraded` / `nothing falls back to a different credential` / `the real value is substituted at the egress boundary` / `an unrecognized sentinel-shaped value is refused rather than forwarded` / `Protected values are omitted from agent-facing reads` / `The store itself is `0600`-permission SQLite, not an HSM` / `Workspace `.env` files cannot override provider keys`）

- **★凭据引用先分四源，别把密钥写进配置**：`env` / `file` / `exec`（1Password、Vault、Bitwarden、sops 都走这条）/ 共享 store；引用只把内联值从配置里移走，泄露面取决于所选 provider。判据：**“用了 SecretRef”不等于“密钥安全了”**——存储形态与读取权限要单独评估。
- **★解析失败只降级该 owner，绝不换另一份凭据兜底**：可重试失败时仅被映射的可隔离 owner 标不可用、请求返回结构化错误，`doctor`/`status` 点名每个降级 owner 并给脱敏原因；入口鉴权失败、归属不明、配置非法仍然阻止启动。判据：**“换 key 重试”会把一次权限事故翻译成一次越权成功**。
- **★出站边界替换真实值，未知哨兵形状一律拒发**：模型侧只见哨兵，真实值在出站代理处按绑定目标主机替换；形状像哨兵但无法识别的一律拒绝转发。判据：**替换点必须在出口，且按目标主机绑定**——在入口替换等于把真实值放回模型可读区。
- **★受保护值对 agent 只给 handle，不给明文**：操作员在控制台提交，agent 拿到可复用 handle；`.env` 不能覆盖 provider key 与运行时控制变量。判据：**“agent 能拿到凭据”应当是“agent 能拿到凭据的把手”**，明文只存在于受保护存储与出站进程。
- **★别把托管当隔离**：store 是 0600 的 SQLite，不是 HSM；它挡不住有文件权限的 host-exec agent，进程与网络隔离仍由沙箱负责。判据：**凭据托管的边界写到“谁能读文件/谁能出网”为止**，越过这条就要靠隔离，不靠存储。
- **提升层**：工具（凭据托管与出站替换）/ 可复用 Skill（四源选择与降级检查单）。触发词：SecretRef、env/file/exec、degraded owner、no credential fallback、sentinel substitution、unrecognized sentinel refused、protected handle、0600 not HSM。

## r1239B-1 · MCP 的两个名字是两套配置面：可调用名 `mcp__plugin_*` 与服务器 scoped 名 `plugin:*`；删服务器不清上游授权（来源：Claude Code《Connect Claude Code to tools via MCP》`https://code.claude.com/docs/en/mcp` 26,485 词，2026-12-11 r1239B 本轮实拉；逐串命中 `mcp__plugin_<plugin-name>_<server-name>__<tool-name>` / `registers under the scoped name` / `doesn't revoke the tokens at the authorization server` / `claude mcp logout <name>` / `unexpected issuer` / `Only to a token endpoint served over HTTPS` / `Same name in more than one scope` / `Pending approval` / `Reserved names`）

- **★工具名与服务器名不是同一个名字，写错层规则就静默不匹配**：插件捆绑的 MCP 服务器，工具的可调用名是 `mcp__plugin_<plugin-name>_<server-name>__<tool-name>`，其中 `A-Z/a-z/0-9/_/-` 之外的字符一律替换为 `_`（例：`mcp__plugin_my-plugin_database-tools__query`）；而服务器自身注册为 **scoped name** `plugin:<plugin-name>:<server-name>`（例：`plugin:my-plugin:database-tools`）。**权限规则、技能 `allowed-tools`、子代理 `tools` 用可调用名；`mcp_tool` 钩子的 `server` 字段等「要服务器名」的配置面用 scoped 名。** 判据：规则不生效先核对它要的是哪一层名字，而不是先怀疑权限模式。
- **★删除服务器 ≠ 吊销授权**：删除远程 server 时 Claude Code 会删掉自己存的 **OAuth token 与 client registration**，但**不在签发方吊销**；官方给的顺序是先在 shell 跑 `claude mcp logout <name>`，再 `claude mcp remove <name>`。判据：卸载/交接/凭证轮换把「本地清除」与「上游吊销」当两件事，只删本地配置等于把仍有效的令牌留在授权服务器上。
- **★OAuth 有两道接收方硬校验**：授权响应里的 issuer 与预期不符 → 登录**直接失败**；凭证只发往 **HTTPS** 或 `localhost`/`127.0.0.1`/`::1` 的 token endpoint，内网明文 `http://` 设备一律拒绝发送。判据：自建/内网 MCP 服务器不能只图方便用 http，登录失败要先查 token endpoint 的协议与主机，而不是反复重登。
- **★同名跨 scope 是「警告 + 各自登录」**：同一 server 名在多个 scope 定义成不同 endpoint 时，`claude mcp list` 与 `/mcp` 会报冲突警告；OAuth 登录**按 endpoint 存**，在 A 项目登录过，换到定义不同的 B 项目仍要重登。项目级 `.mcp.json` 未批准时显示 `⏸ Pending approval (run `claude` to approve)`，且**克隆下来的仓库不能自己批准自己**（要交互式 `claude` 接受工作区信任）；内置保留名（`workspace`、`claude-in-chrome`、`computer-use`、`Claude Preview`、`Claude Browser`）在加载时被跳过并提示改名。判据：排障顺序是「名字层 → 批准状态 → endpoint 是否同名不同源 → 保留名」。
- **边界**：以上是 Claude Code 作为 MCP 客户端的行为；换宿主（Codex、其他 IDE）时可调用名与 scoped 名规则会变，配置迁移要重写名字层，不能直接复制权限规则。
- **提升层**：工具（MCP 命名层与授权生命周期）/ 工作流（卸载与凭证轮换顺序）。
- **判非**：r1232B-3 讲凭据托管三形态与禁止换凭据兜底（OpenClaw Gateway 侧）；本条讲 Claude Code 客户端的双名制、OAuth 校验与删除不吊销，重叠 <40%。
- **触发词**：mcp__plugin_、scoped name、plugin:<name>:<server>、claude mcp logout、OAuth 不吊销、token endpoint、Pending approval、保留名。

## r1264B-2 · 词表组合：overrides 整体替换、别名只是查询图、一个父清单（来源：OpenClaw 官方《Knowledge records and ontology》`https://docs.openclaw.ai/plugins/knowledge/records-and-ontology`（11,522 字符，2026-12-12 r1264B 实拉；逐串命中 `One parent per manifest. Precedence is child, then borrowed, then nearest parent, then earlier ancestors` / `An override replaces the whole definition. Fields, aliases, prefixes, endpoint constraints, and flags are not deep-merged` / `aliases form a symmetric, transitive query graph. They do not rename records, activate types, widen endpoint constraints` / `Page and relationship names share one namespace. Changing an inherited name's kind is rejected` / `directory is the primary filing location. Filing elsewhere is a diagnostic, not a move or an invalid record` / `chains longer than eight manifests prevent activation... no last-known-good fallback`；全库 `borrow_from` 0 命中））
- **★继承优先级固定**：一个清单只能有一个父；解析顺序 **child → borrowed → 最近父 → 更早祖先**；`borrow_from` 只读捐赠方自身声明，请求不存在的定义直接拒。
- **★overrides 是整体替换**：字段、别名、路径前缀、端点约束、标志位**都不深合并**；改一个字段就等于重写整条定义——想"加一个字段"要复制全部原字段再改。
- **★别名的边界**：别名构成**对称、传递的查询图**，它不重命名记录、不激活类型、不放宽端点约束、也不表示"子类型"；page 与 relationship 名字**共用一个命名空间**，把继承来的名字改 kind 会被拒。
- **★目录只是归档位置**：定义里的 `directory` 是首选归档处，**放到别处只是诊断**，不是移动也不是无效记录。
- **★激活失败不回退**：畸形清单、缺依赖、重名、环、**超过 8 层链**都会**阻止激活**，且**没有网络导入、没有 last-known-good 回退**——上线前先在本地验证整条链。
- **提升层**：工具（schema/词表组合规则）／工作流（改定义前的兼容检查）。触发词：one parent per manifest、override replaces whole definition、aliases are a query graph、eight manifests、no last-known-good

## r1265A-2 · 工具上下文里"事实≠授权"：守卫放在效果前最后一个同步写口（来源：OpenClaw 官方《Tool plugins》`https://docs.openclaw.ai/plugins/tool-plugins`（31,915 字符清洗正文，2026-12-12 r1265A 实拉；逐串命中 `It is a capability fact, not authority` / `Plugins must consume this prepared value and must not infer memory authority from senderIsOwner, session-key patterns, or session lookups` / `Tools that retain or use memoryAudience across awaited work must call both currency guards immediately before releasing data or performing an effect` / `requesterProfile?.id ... is attribution, not permission` / `Origin does not grant owner permissions, and a missing origin does not prove human input` / `a wake is never an owner turn`；全库 `assertInvocationCurrent` 0 命中、`capability fact` 0 命中、`attribution, not permission` 0 命中））
- **★能力事实不是授权**：`browser.allowLocalLoopback` 只记录"宿主为本轮准备了无限制执行"，是**能力事实**；还要叠加 `assertInvocationCurrent`、operator 策略与本地 Chrome 的实时归属才算可执行——**不能从模型参数推导，也不能套用到远端浏览器传输**。
- **★记忆受众只能消费不能推断**：`memoryAudience` 由宿主解析（`{kind:"owner-private",agentId}` 或 `{kind:"conversation",agentId,sessionKey,sessionId}`）；插件**必须原样消费**，**不得**从 `senderIsOwner`、session-key 形态或会话查询反推记忆权限；宿主证明不了受众时该字段缺席，就按无权处理。
- **★守卫时机在效果前**：跨 await 持有或使用受众的工具，必须在**释放数据或产生效果之前的最后一个同步写口**调用 `assertInvocationCurrent()` 与 `assertMemoryAudienceCurrent?.()`——不是开工前调一次，也不是返回后补调：会话换代或生命周期变更之后，早先那次检查仍然会放行。
- **★归属不是权限**：`requesterProfile.id` 是"谁发起了这一轮"，**不是权限**，也不是后来操纵该轮的人的身份；`inputProvenance` 是宿主盖的输入来源，**不授予 owner 权限**，字段缺失也**不能证明是人输入的**；后台 exec 完成唤醒 `{kind:"internal_system"}` **永远不是 owner turn**（`senderIsOwner` 不为 true）。
- **提升层**：工具（工具上下文与守卫契约）／可复用 Skill（守卫调用点清单）。触发词：capability fact not authority、memoryAudience、assertInvocationCurrent、attribution not permission、wake is never an owner turn

## r1266B-1 · 检索工具的三模式契约：默认 all→any 重试，显式模式永不重试，被取代命中会掐掉重试（来源：OpenClaw 官方《Knowledge retrieval and dates》`https://docs.openclaw.ai/plugins/knowledge/retrieval`（11,946 字符正文，2026-12-12 r1266B 实拉；逐串命中 `Knowledge has no embeddings, remote search services, query expansion, answer synthesis, or regex search` / `mode: "all" Every word token must match; never falls back` / `Explicit modes never retry` / `A match through superseded wording prevents the retry` / `Queries accept 1–64 word tokens within 500 characters` / `Punctuation separates tokens; OR, NOT, column syntax, and quotes are not executed as FTS syntax` / `Exact lookup accepts up to 200 characters` / `names and aliases are normalized (NFKC, lowercase, trimmed, whitespace collapsed) but never fuzzy-matched` / `Ambiguity is computed across all matches, not from one returned hit`；全库 `phrase mode` 0、`never retries` 0））
- **★三模式与默认重试**：`knowledge_grep` 走 FTS5/BM25（标题/别名/正文）；**`all`=每个词都要命中，且从不回退**；**`any`=任一词可命中**；**`phrase`=词按顺序且在同一字段内相邻**。**不带 mode 时**：先按 all，**失配后改用 any（且只保留非停用词）重试**；`where/is/the` 这类常见英文词单查**默认零结果**。**显式给了模式就永不重试**；**若命中来自被取代记录的旧措辞，也不重试**（避免把"旧话"当弱匹配再放宽）；重试会在 `queryMode: "any"` 回报，共享 Gateway API `memory.search` 没有 mode 入参，改在 `warning` 里报。
- **★查询面是"词袋"，不是 SQL**：**1–64 个词 token、总长 ≤500 字符**；**标点只作分隔**，`OR` / `NOT` / 列语法 / 引号**不按 FTS 语法执行**；大小写不敏感。→ 判据：**别把检索框当正则或布尔查询用**，写复杂语法不会报错，只会静默变成词袋。
- **★精确查与模糊查是两个工具**：`knowledge_lookup` 只认 **精确 ID、完整标题或别名**，返回 found / ambiguous / missing；**上限 200 字符**；**ID 区分大小写**，**名称与别名归一（NFKC、小写、去首尾空白、压空白）但永不模糊匹配**；**歧义按"全部命中"算，不是按返回的第一条算**。列表另有限制：`limit 1–50`、`offset 0–500`，续页要**带着不变过滤条件**跟 `nextOffset`。
- **提升层**：工具（检索接口契约）／模型（查询构造与结果解读）。触发词：knowledge_grep、mode all/any/phrase、Explicit modes never retry、1–64 word tokens、never fuzzy-matched

## r1267B-1 · 工具入参 schema 的 128 层红线：超深子 schema 降级成宽松 {} 保可调用，截断后校验不可用（来源：OpenClaw 官方《Tool plugins》`https://docs.openclaw.ai/plugins/tool-plugins`（31,734 字符 main 正文，2026-12-12 r1267B 实拉；逐串命中 `OpenClaw bounds tool input schemas to 128 nested schema levels` / `Deeper subschemas become permissive {} schemas so the tool remains callable` / `A one-time warning names the affected tool` / `validation beyond the cutoff is unavailable` / `Keep schemas shallow enough to describe useful arguments to the model` / `This applies to MCP tools too`；全库 `128 nested` 0、`permissive` 仅 16 且非本义））
- **★超深即降级，不是拒绝**：入参 schema 最多 **128 层嵌套**（**含展开后的本地引用**）；**更深的子 schema 一律变成宽松的 `{}`**，让工具**仍可被调用**，同时发**一次性警告点名受影响的工具**。→ 判据：**注册期宁可"放宽"也不要"报错下线"**——把工具弄坏比少校验一段更糟。
- **★降级是有代价的，所以 schema 必须故意做浅**：**越过红线之后的校验不可用**（宽松 `{}` 什么都收）；因此**schema 深度要浅到还能把"有用的参数"讲给模型听**；**这条对 MCP 工具同样适用**。
- **提升层**：工具（schema 深度与降级策略）／工作流（工具定义评审项）。触发词：128 nested schema levels、permissive {}、one-time warning、validation beyond the cutoff、applies to MCP tools

## r1267B-2 · 跨 provider 的 schema 规整：显式声明开放字典，应用级约束只在 prepareArguments 里校验（来源：同页 Provider-portable dictionaries 小节，2026-12-12 r1267B 实拉；逐串命中 `compatibility normalization turns a nested { type: "object" } or Type.Object({}) without additionalProperties or non-empty patternProperties into a closed empty object` / `rejecting every key` / `Plain Type.Record(Type.String(), valueSchema) retains keys` / `Other pattern maps admit only matching keys after normalization` / `listing up to 12 nested schema paths` / `Gemini cleanup removes additionalProperties and flattens mixed unions` / `does not promise strict-mode support on every provider` / `Validate application-specific constraints in the concrete tool's prepareArguments(args)` / `Only this typed error thrown by prepareArguments(args) is classified as errorKind: "argument-validation"`；全库 `prepareArguments` 0、`Gemini cleanup` 0）
- **★"空对象"会被不同 provider 规整成不同东西**：在原生 OpenAI Responses 路由上，**没有 `additionalProperties` 也没有非空 `patternProperties` 的嵌套 `{type:"object"}` / `Type.Object({})` 会被兼容性归一成"封闭空对象"——拒绝任何 key**；`Type.Record(Type.String(), valueSchema)` 才能保住被 patternProperties 匹配的 key；**其他 pattern map 归一后只放行匹配的 key**。**Gemini 侧会删掉 `additionalProperties`、拍平混合 union**。→ 判据：**要开放字典就显式写**（`additionalProperties: true` 或 SDK 的 `openRecord()`），别指望默认值在每个 provider 上都一样。
- **★跨 provider 没有"严格模式"的统一承诺**：显式开放字典在 OpenAI 兼容归一后能保住 key，**但不保证每个 provider 都支持 strict-mode**；所以**应用层约束必须放到具体工具的 `prepareArguments(args)` 里、在执行之前校验**，不要全押在 JSON Schema 上。
- **★只有那一种错误算"参数校验失败"**：**只有 `prepareArguments` 抛出的 `ToolArgumentValidationError`** 才被归为 `errorKind: "argument-validation"`（参与参数准入与工具循环记账，模型无回复时提示语是 "failed: invalid arguments" 而不是 "blocked"）；**通用准备失败与 `execute` 抛的错误保持原分类**。→ 判据：**错误类型是分诊契约**——乱抛异常会把"参数错"误报成"被拦截"。
- **★警告只覆盖经 `registerTool` 的工具**：注册时每个受影响工具发一条警告、**最多列 12 条嵌套 schema 路径**及剩余条数；静态工具警告进 `plugins inspect --runtime` 与 doctor，**工厂 schema 只在工厂真产出工具时才检查**；**归一化后的原生 OpenAI 运行时检查不发 open-object 警告**；警告**不拒绝注册、不改归一化**。
- **提升层**：工具（schema 可移植写法与错误分诊）／模型（"默认值不可跨 provider 假设"的判断）。触发词：additionalProperties、openRecord、Gemini cleanup、prepareArguments、ToolArgumentValidationError、argument-validation

## r1268B-3 · 后端选择的三种状态：有偏好顺序、未钉住可轮转、钉住即锁定（来源：同页《Logbook plugin》节点选择与排障段，2026-12-12 r1268B 实拉；逐串命中 `prefers a connected app node exposing screen.snapshot, then falls back to a headless node exposing logbook.snapshot` / `In an unpinned setup, a failed node rotates behind other eligible nodes` / `If nodeId is configured, confirm it matches the node id or display name`；全库 `rotates behind` 0、`prefers a connected` 0）
- **★能力优先的偏好顺序**：不指定后端时，**先选"暴露首选能力"的已连节点（app node 的 `screen.snapshot`），再退到"暴露兜底能力"的节点（headless 的 `logbook.snapshot`）**。→ 判据：**偏好按"能力形态"排，不按"谁先连上"排**；兜底能力要单独声明，不能假装等价。
- **★未钉住 = 失败可轮转**：没有 `nodeId` 时，**某节点失败会自动轮到其它合格节点**；**一旦钉住，失败就停在原地等修**（排障要确认 id 与名称匹配）。
- **★把选择策略写进契约**：工具/插件文档要明确三态——**偏好序 / 可轮转 / 锁定**；否则用户以为"钉住"是优化，实际是在故障时放弃自愈。
- **提升层**：工具（后端选择契约）／工作流（故障自愈 vs 可复现的取舍）／可复用 Skill。触发词：prefers a connected app node、unpinned setup、rotates behind、nodeId configured

## r1270B-1 · MCP 服务器供给的技能是“正文-only”：七个 frontmatter 字段被忽略、references 不附加、占位符不替换（来源：Claude Code《Extend Claude with skills》`https://docs.claude.com/en/docs/claude-code/skills`，2026-12-12 r1270B 二手重拉 768,525B / 正文 80,835 字符；逐串命中 `MCP servers can provide skills` / `Using them requires Claude Code v2.1.331 or later` / `Claude reads a skill’s supporting files from the server as MCP resources` / `you can’t use these features of local skills in an MCP skill` / `Frontmatter fields: Claude Code ignores disallowed-tools / model / effort / context / agent / background / shell / metadata` / `references: the files aren’t attached` / `they aren’t substituted`）

- **★第三条技能来源：MCP 服务器也能供技能**：除本地目录/插件外，MCP server 可把技能正文推给客户端（v2.1.331+），其附属文件按 **MCP resources** 读取而不是当本地附件塞进上下文，权限走单独的「Approvals for MCP skills」。→ 判据：**“技能来自哪个通道”决定它能用哪些字段和文件**，排障时先问来源再问写法。
- **★MCP 通道是能力裁剪版，不是等价镜像**：八个 frontmatter 字段（`disallowed-tools` / `model` / `effort` / `context` / `agent` / `background` / `shell` / `metadata`）在 MCP 技能里被**直接忽略**；`references` 文件**不会被附加**；正文里的占位符**不会被替换**。→ 判据：**这些失效都是静默的**——不报错、不降级提示，只是不生效；把“本地能跑的稿”原样搬到 MCP 通道，等于关掉了工具白名单、模型/effort 覆盖、fork 上下文和元数据。
- **★双通道复用要写成“正文自足”**：一份技能若既要能本地跑又要能经 MCP 供，必须把约束压进正文（正文写清禁止动作、写清所需上下文、写清路径约定），不能靠字段声明；需要附属资料的，正文给出“按 MCP resource 读取”的显式动作，而不是假设文件已在上下文。
- **提升层**：工具（MCP 技能供给契约）／可复用 Skill（跨通道写法与裁判断据）。触发词：MCP servers can provide skills、v2.1.331、MCP resources、frontmatter ignored、references aren’t attached、placeholders aren’t substituted、Approvals for MCP skills。

## r1270C-3 · 控制面收敛成一个 Service API，CLI 与 MCP 只是两个前端；检索与操作分开授权（来源：同上 `langbot-app/LangBot`·`README.md` 同轮实拉；逐串命中 `Exposes an /mcp endpoint authenticated with an API key` / `operate a running instance from the terminal through the Service API` / `authenticated with a Personal Access Token` / `search and inspect plugins, MCP servers and Skills`；全库 `lbctl` 0、`Personal Access Token` 3）

- **★控制面收敛成一个 Service API，CLI 与 MCP 只是两个前端**：内置 MCP server 暴露 `/mcp` 端点、**用 API key 鉴权**（在 "API & MCP" 面板配置），可管理 bots / processors / plugins / models；CLI 则**通过同一个 Service API 从终端操作运行中的实例**（`lets agents operate a running instance from the terminal through the Service API`）。→ 判据：**给 agent 多个入口时，后端只允许一套状态与一套权限模型**；两个前端各自实现权限，必然出现"CLI 能做、MCP 不能"的不一致。
- **★检索面与操作面分开授权**：市场另设一个 MCP server，**用 Personal Access Token 鉴权**，只允许 **search & inspect**（plugins / MCP servers / Skills）。→ 判据：**只读检索不要用能改实例的凭据**；操作面用绑实例的 API key，检索面用只读 PAT，权限从"一个大 key"降为"两个窄 key"。
- **★凭据分级写进文档**：一个实例上的凭据至少分三层（本地 CLI 会话 / 实例 API key / 只读目录 PAT），每层写清范围与失效方式；否则 agent 一旦拿到最宽的那个就会到处用。
- 与 §r1270B-1 重叠约 20%（B-1 讲"MCP 供给技能的能力裁剪"，本条讲"实例控制面的接口与凭据分层"）；独有增量是**单一 Service API + 双前端、检索/操作分离授权**，>70%。
- **提升层**：工具（控制面接口设计）/ 可复用 Skill（凭据分级清单）。触发词：`/mcp` endpoint、API & MCP、lbctl、Service API、Personal Access Token、search and inspect。

## r1272B-1 · 发现层公开、调用层鉴权：MCP 工具面的“两档门”（来源：GitHub `koala73/worldmonitor`·`README.md`，SHA `31f6b899f0e05caaeea2d0d59db8290291a64b51`，2026-12-12 r1272B 经 GitHub contents API 实拉；逐串命中 `Public tools/list` / `tools/call authenticates with a X-WorldMonitor-Key header or OAuth` / `no API key needed`（终端看板））

- **★把“能看见”和“能调用”分成两档**：原文 `Public tools/list; tools/call authenticates with a X-WorldMonitor-Key header or OAuth`。→ 判据：① 列表公开，接入方能先判断“有没有我要的工具”，不必先拿凭证；② 公开列表本身就是泄漏面——tool 名、描述、参数里不要塞内部地址、示例密钥、未上线能力；③ 调用鉴权要写清“游客 / 持钥 / OAuth”三档谁能做什么。
- **★免费入口与收费入口必须在同一处标明**：终端看板写着 `No API key needed`，而 API 调用要 key。→ 判据：**同一产品里“哪些面免费、哪些面要凭证”不写清，用户会以为全免费或全收费**；文档里把这两类入口放在相邻段落，别分到两页。
- **与既有条分工**：`mcp-builder` 已有 `tools/list` 确定性排序、协议会话移除、handle 自持状态；本条管**访问分级（公开发现 / 鉴权调用）与免费面标注**，重叠约 25%，独有增量 >70%。
- **提升层**：工具（MCP 暴露面设计）／可复用 Skill（两档门清单：list 公开面、call 鉴权面、免费面）。
- **触发词**：public tools/list、tools/call 鉴权、X-...-Key、OAuth、no API key needed、发现层与调用层、免费入口标注。

## r1340B-1 · 产物 rev 只由 mtime/ctime/size 派生、不哈希字节：“有没有变”与“读不读字节”分开（来源：deepseek-harness `docs/subsystems/client-modules.md`，SHA `494f84b881320e1a079a45b9b79e16d41a12f8b8`，2026-12-15 r1340B 经 GitHub 工具实拉全文；逐串命中 `derives each row's rev from the entry's mtime, ctime, and size, without hashing executable bytes` / `The same artifacts retain their revisions across Host restarts` / `A fiber restart from the same source that finds the same declaration and bundle metadata keeps its row and rev and reads no bundle bytes`）

- **★`rev` 由 mtime、ctime、size 三者派生，不哈希可执行字节**：同一份产物跨宿主重启保持同一个 rev ⇒ 客户端 URL 不变、可长期 immutable 缓存；内容改了而 mtime 未变仍能捕捉，靠的是 ctime（原文显式写“包括保留 mtime 的写入”）。
- **★“有没有变”与“读不读字节”是两件事**：重启时同源、声明与 bundle 元数据都没变 ⇒ 复用原行与原 rev、**一个字节都不读**；只有 rev 变化的那次重建才读新字节、重构图、发通知。
- **★资产基线要早于读取**：`artifactBaseline(id)` 在“当前快照被读之前”捕获 path/mtime/ctime/size，供装 watch 时比对——否则“启动后、装 watch 前”的那次写会消失进 watcher 的初始快照。
- **判据**：拿内容哈希当 rev ⇒ 每次启动全量读盘、缓存全失效；只看 mtime ⇒ `cp -p` 类保留 mtime 的写入被漏掉；装 watch 才取 stat ⇒ 中间那次写永远不触发。
- **提升层**：工具（变更检测面）／工作流（重建与缓存发布）。

## r1340B-2 · 启动严、运行宽：激活期聚合成一次响亮失败，稳态单点只 warn；枚举失败要“消费该批、状态不动、等下次通知”（来源：同上，SHA `494f84b8`；命中 `aggregate into a composition error` / `In steady state, package failures log warnings without preventing other names from being reconciled` / `consumes the failed batch` / `leaves package state and the published graph unchanged` / `waits for another notification before retrying`）

- **★错误等级按阶段定**：激活期把畸形声明、缺 bundle、flush 枚举失败**聚合成一个明显失败**（fiber 失败 + boot 上报）；稳态里单个包坏只 warn，其他名字照常重建。
- **★枚举失败的重试纪律**：消费掉这批、只打一条警告、包状态与已发布图**都不动**，受影响的名字等下一次通知再试——不原地循环、不带着半成品继续。
- **★重建时不改 Loader 条目**：reconcile 期间禁止同步增删 Loader 条目；激活时先播种全部名字再同步 flush，之后的变更排到微任务批。
- **判据**：稳态也整批中止 ⇒ 一个坏插件拖死整张表；枚举失败原地重试 ⇒ 死循环刷日志；失败时已发布图被改 ⇒ 线上跑一半新一半旧。
- **提升层**：工作流（分阶段错误策略）／可复用 Skill（“启动严、运行宽”判据）。
- **与既有条分工**：`wb-tool-governance` 的 `composition error` 指配置作用域叠加成环，本条指插件表组成失败；同词异义，重叠约 20%。

## r1340B-3 · 未知或过期资源一律 404，绝不让回退页把 HTML 当 JS 交出去；脚本与 map 分离读取（来源：同上，SHA `494f84b8`；命中 `answer 404 rather than serving different bytes or letting the SPA fallback return HTML as JavaScript` / `other methods are 405` / `HEAD returns the same immutable headers without materializing a body` / `ends with a sourceMappingURL that carries the combo query alone`）

- **★同一路由的四种应答**：命中给 immutable 长缓存；**未知/被改的资源列表、缺 rev、过期 rev → 404**（不能“给点别的字节”，更不能让 SPA 回退把 HTML 当 JS 返回，那等于给浏览器一个 200 的假脚本）；非允许方法 405；`HEAD` 给同样的头但不产 body。
- **★脚本与 map 分离读取**：脚本首次 `GET` 才拼接，`sourceMappingURL` 只带同一个组合查询、**相对于脚本自身目录解析**（相对文档就会挂到页面路由上全失效）；启动、索引渲染、脚本 `GET`/`HEAD` 都不读 map，首个 map `GET` 才读、校验、合成一份 v3 并缓存；没有自有 map 的组件补一个 identity 段（`sourcesContent` 就是捕获的 bundle）。
- **★asset 与 bundle 的回收语义不同**：bundle/map/chunk 的 body 就是持有的缓冲本身（调用方不得改字节），package asset 每次请求重读、`If-None-Match` 命中给 304、body 保持文件句柄直到被消费或取消。
- **判据**：404 写成 200 空脚本 ⇒ 排错看到 “unexpected token '<'”；map 相对文档解析 ⇒ source map 全 404；启动就读 map ⇒ 冷启动多一倍 IO。
- **提升层**：工具（路由应答语义）／可复用 Skill（“假 200”禁令）。

## r1340B-4 · 启动请求按 3 KiB（UTF-8 字节、按较长形态量）贪心切批；bootstrap 全在主入口之前、同一批共享一次传输（来源：同上，SHA `494f84b8`；命中 `at most 3 KiB measured as UTF-8 bytes` / `partitioning uses the longer map form` / `greedily splitting before the map-form URL exceeds 3 KiB` / `rows within one combo share its script transport` / `all bootstrap URLs execute before the graph global and Vite entry` / `immediately` marks the stage-one registration barrier）

- **★预算按“较长的那一形态”量、按 UTF-8 字节算**：URL 里带 map 的查询更长，切批按它判；中文包名一超就是整页白屏，按字符数算等于没算。
- **★切批只切、不拼**：按行序贪心，超预算前切开，不把多个脚本拼成一份、也不读 map 来决定；每批的 rev 由“有序行 rev”派生，阶段名不进路由。
- **★两阶段 + 两传输**：`bootstrap` 全部先于图全局与主入口执行（解析阻塞），`application` 全部 preload；同一批的行**共享一次脚本传输**（factory 按执行序注册），不同批各自加载。`immediately` 只是第一阶段的注册屏障标记，不是“提前实例化”。
- **判据**：按字符数算 ⇒ 非 ASCII 包名超限；bootstrap 与 application 混一批 ⇒ 主入口抢跑读到未注册 factory；把 `immediately` 当预初始化 ⇒ 启动即实例化全部插件，冷启更慢。
- **提升层**：工具（打包预算）／工作流（加载时序）。

## r1340B-5 · 同一张图按主体投影：宿主拿配置值、其他主体只拿 schema 默认，秘密先剔出再下发（来源：同上 cordis 面，SHA `494f84b8`；命中 `graphFor(principal)` / `every other Peer receives each row's schema defaults in their place` / `secrets removed` / `Each activation receives a new object`）

- **★`graph()` 是 owner 视图，`graphFor(principal)` 是按主体投影**：owner（或进程内调用）拿到配置的同步值，其他主体每行只拿 schema 默认值——同一张图，配置不出宿主。
- **★图进浏览器前先剔 secrets**：`config` 只带顶层易变字段的同步值，秘密字段不下发；“下发什么”与“存了什么”从一开始就分家。
- **★`resolveConfigByPackage` 只读别的包**已生效的同步配置，且**每次激活都是新对象**——插件被替换就该拿到新值，缓存旧对象等于读到已退场配置。
- **判据**：图只有一个版本 ⇒ 远程主体拿到宿主凭据；把 config 当不可变 ⇒ 热替换后仍用旧值；把默认值与真实值混在一处 ⇒ 分不清“没配”与“配成了默认”。
- **提升层**：工具（按主体投影）／模型（秘密不下发）／可复用 Skill（“同图多面”判据）。

## r1341B-1 · 匹配序三段 + 准入三态：deny 静默 403，无决定时 anonymous 放行、required 503（来源：deepseek-harness docs/subsystems/web-server.md，SHA 7f4382fff51e）

- **★匹配序固定**：exact → 最长 prefix → 唯一 fallback；upgrade 只按 exact 匹配。注册顺序不影响请求，因为命名路由的 `(kind,path)` 必须互异。
- **★匹配后才有准入三态**：`auth` 直接给或经同步 request selector 解析成 `anonymous`/`required`（默认）/`deny`。`deny` 直接 403 且**不发授权事件**；其他策略发同步 bail 事件、第一个决定生效；一个决定都没有时 `anonymous` 放行、`required` 返回 503。
- **★匿名不等于免源策略**：匿名路由免的是凭据校验（ConnectionAuthentication），Connection 的 source policy 对匿名与认证路由都照查；认证路由必须有活 Peer，匿名路由允许无 Peer。
- **判据**：把“没配 auth”当成“不用管访问” ⇒ 凭据绕过了、源策略也一起绕过去；把 403 也交给授权监听器 ⇒ 拒绝变成可被覆盖的可配置项。
- **分工**：`mcp-builder` r1340B-3 管单个资源路由的四种应答（命中/未知/过期/方法），本条管“先匹配后准入”的整体顺序与 503 缺省，重叠约 35%。
- **提升层**：工具（路由与准入顺序）／可复用 Skill（“拒绝不发事件、未决有缺省”）。

## r1341B-2 · 注册器用“碰撞即抛”表达组合契约：命名路由、upgrade、fallback 座位都只有一个主人（来源：同上，SHA 7f4382fff51e）

- **★三类注册的排他性写进代码**：重复 `(kind,path)` 命名路由抛（模式是组合层契约，碰撞即配置错误）；重复 upgrade path 抛（一个 socket 只能有一个协议主人）；fallback 座位只能有一个主人，第二次注册抛（两个 fallback 无法组合）。
- **★fallback 未认领时不匹配的路径一律 404**，而不是等某个插件“大概会答”。
- **★注册返回 disposer，卸载即撤路由**：路由生命周期跟插件作用域，而不是跟进程。
- **判据**：允许后注册静默覆盖 ⇒ 谁生效取决于加载顺序、故障无法归因；用“排他性写文档”替代运行时检查 ⇒ 冲突上线才炸。
- **提升层**：工具（注册器排他语义）／可复用 Skill（把组合契约下沉到注册 API）。

## r1341B-3 · 进程内读是“同一 URL 的无交换应答”，语义差必须逐项写进契约（来源：同上，SHA 7f4382fff51e）

- **★`readResource(request, peer)` 按 HTTP 匹配序选应答者，但只有 resource 能答**：命中 handler 路由、或落到未认领/持有 handler 的 fallback ⇒ 404。
- **★它不查 cookie、Host、Origin**：调用方负责先把读者准入；但已解析的 `deny` 即使对显式准入的 Peer 也返回 403。
- **★方法与错误语义不同**：非 GET/HEAD 一律 405 + `Allow: GET, HEAD`，且**在匹配前先查方法**（走 HTTP 时这类方法由 handler 或未匹配路径自己答）；resource 抛错在进程内是 reject，走 HTTP 则是 400。
- **判据**：把 `readResource` 当“内部预览所以可以松一点” ⇒ 绕过源策略与 deny；两边语义不写明 ⇒ 同一资源两个入口给出不同状态码。
- **提升层**：工具（进程内读契约）／工作流（预览/导出复用同一资源）。

## r1341B-4 · handler 拥有响应生命周期，resource 只交 Response；压缩只包“socket 支撑且够长”的响应（来源：同上，SHA 7f4382fff51e）

- **★两种应答形态分工**：handler 拿到 `ServerResponse` 的完整生命周期（可长期挂住，如 SSE）；resource 只返回一个 `Response` 由服务写出。二选一，不许一个入口两种写法。
- **★gzip 包在服务内部**：只压 socket 支撑的响应，按已知长度阈值（默认 1024 字节，未知长度流可选），默认 `none`/level 1；handler 仍直接拥有 `ServerResponse`。
- **★identity 白名单**：已有 content-encoding、`Cache-Control: no-transform`、range、SSE、ZIP、预打包 `.gz` 一律原样直传，不进压缩器。
- **★准入拒绝统一带 `Cache-Control: no-store`**，避免拒绝结果被中间层缓存。
- **判据**：为了统一而让 handler 也返回 `Response` ⇒ 失去 SSE 与流式控制权；对 range/SSE 也压 ⇒ 断点续传与事件流坏掉。
- **提升层**：工具（应答形态与压缩资格）／工作流（SSE/大文件/图片交付）。

## r1341B-5 · 启动期一律硬失败，运行期只降级到 400；关闭要 close + closeAllConnections 配对（来源：同上，SHA 7f4382fff51e）

- **★三类启动错误拒绝初始化而不是回退**：listen 失败（`EADDRINUSE`）、TLS 材料读不出/为空/与证书不匹配（材料在 bind 前只读一次，之后换证书只能重启）、绑定地址是 unspecified any（IPv4 any / IPv6 any / 其映射形式，加载期直接拒，否则一次把端口暴露在所有接口）。
- **★默认绑环回**：非环回绑定 + 明文 HTTP 在启动时告警；`--public-url` 只改对外宣称的 URL，不改绑定。
- **★运行期错误不许退进程**：畸形 %-escape 撞 `decodeURIComponent`、客户端中途断连 ⇒ 记一条 warning 并回 400；头已发出则销毁 socket。
- **★关闭必须 `close()` 与 `closeAllConnections()` 配对**：handler 可能长期挂住响应（SSE），这类连接永不自结，不强制关闭则 teardown 挂死；TLS 连接只在握手后才计入，故需同时跟踪裸 TLS socket 与 upgraded socket 并在处置时销毁。
- **判据**：监听失败就走“先用 HTTP 起” ⇒ 静默降级成明文；只调 `close()` ⇒ 关闭卡在少数长连接上；把客户端断连当致命错 ⇒ 一个坏请求带走整个服务。
- **提升层**：工具（启动硬失败面与关闭配对）／安全（默认环回、拒绝通配绑定、TLS 不降级）／可复用 Skill。

## r1346B-1 · 工具暴露的三道门：会话才是"表面"判据、schema 不点别家工具、三处接线才可见（来源：GitHub `NousResearch/hermes-agent`·`tools/AGENTS.md`，SHA `8b346a3a85d9e043f64bc8a0a91d6c16f3673421`，2026-12-15 r1346B 经 GitHub MCP 实拉全文；逐串命中 `Surface capability is a property of the SESSION, never of the process env` / `The toolset is the surface gate` / `check_fn answers reachability or opt-in, never surface` / `Schema descriptions must not name tools from other toolsets` / `registry.py: add "tools.your_tool" to _TOOL_MODULES` / `a tool is only exposed if a toolset names it` / `assert contracts ... rather than tool counts`；全库 `_DYNAMIC_SCHEMA_REWRITERS` 1（零散））

- **★能力属于会话，不属于进程环境**：只有当"对面是谁"才对的能力（桌面面板、内嵌浏览器、消息表情、项目面）必须从**会话自身的来源**判；读后端环境变量在"客户端与后端分离"的拓扑上（SSH / URL+Token / 云）是**静默 no-op**——工具被摘掉、提示却还告诉模型"你在桌面应用里"。
- **★toolset 做表面门、`check_fn` 只判可达**：这类工具不放核心包而放具名 toolset，由网关按会话 platform 折入；`check_fn` 只回答"桥接好了吗 / 用户开没开"，绝不回答"我是不是某个 GUI 起的"。判据：**答案随"对面是谁"变 ⇒ 归会话；只随"装没装、授权没"变 ⇒ 归进程**。
- **★schema 描述不许点别家工具**：浏览器工具里写"优先用 web_search"很危险——那工具可能没 key、没开集，模型照样调然后幻觉；交叉引用要**动态注入**，不写死在描述里。测试断言契约（每个注册工具都属某个 toolset、没有描述点别家工具），**不断言工具数量**。
- **★注册 ≠ 暴露，三处接线缺一不可**：① 模块里 `registry.register()`；② 登记进 discovery 的模块清单（漏了有 `just check` 挡）；③ 进某个 toolset 名单（**漏了 schema 有、模型永远看不到**）。"我加的工具没出现"先查第③处。
- **★提升层**：工具（工具面暴露）+ 工作流（新增工具接线单）+ 可复用 Skill（三道门检查）。与 r1345B-2 分工：那条讲"该放哪一级能力"，本条讲"放好之后怎么才可见"。

## r1347B-4 · 覆盖策略按类型声明：同类发现里的"谁盖谁"不能只有一种，默认值变更要给老配置留旧行为（来源：GitHub `NousResearch/hermes-agent`·`plugins/AGENTS.md`，SHA `fa49dc66c24056d94ee9512f16b5ca0870b6b86e`，2026-12-15 r1347B 经 GitHub MCP 实拉全文；逐串命中 `Bundled → $HERMES_HOME/plugins/ → ./.hermes/plugins/ → entry points; **bundled-first**` / `Activated by name via memory.provider, so a dropped-in dir must not shadow a shipped one (reverse of general later-wins)` / `**last-writer-wins** so a user plugin overrides a bundled profile` / `add a migration guard keyed on an "existing config" signal (_explicitly_configured) so existing users keep the old default`）

- **★同一套发现机制里，覆盖顺序要按类型写清而不是全局一条**：通用扩展常是"后装者胜"（用户覆盖内置），但**按名字激活的提供者必须"内置优先"**（否则随手丢一个目录就把随包提供的顶掉）；另一类又是"后写者胜"（用户配置覆盖内置配置）。判据：出现"为什么我的没生效/为什么内置的被顶了"，先看该类型的覆盖声明。
- **★"按名字启用"的一类要先枚举、后导入**：列表阶段不导入可避免副作用与崩溃；只有被真正启用的那一个才导入并接线（帮助信息也不会被一堆未用项污染）。
- **★改默认值必须带迁移护栏**：用"用户是否曾显式配置过"的信号判断，老用户保留旧默认、新用户拿新默认；否则一次升级静默改掉所有人的行为。
- **判据**：升级后行为变了 ⇒ 查有没有默认值迁移护栏；两个同类扩展互相顶 ⇒ 查覆盖策略是否按类型声明。

## r1350A-1 · 工具描述只有一个权威源：schema 里的那条模型才看得到，注册表的 `description=` 不进 schema（来源：GitHub `NousResearch/hermes-agent`·`apps/docs/content/en/developer-guide/tools-runtime.md`，SHA `a0972d30064ecd98f1ed6cafe1e3f452ff56a57c`，2026-12-15 r1350A 经 GitHub MCP 实拉全文；逐串命中 `schema["description"]` is the authoritative model-facing description` / `the separate description= argument populates ToolEntry.description` / `get_definitions() builds the OpenAI function definition from entry.schema and does not copy entry.description into a schema that lacks description` / `description= alone does not describe the tool to the model` / `when both values differ the model sees the schema value`；全库 `entry.description`/`描述两处` 0）

- **★一个工具的描述只写一处，写进 schema**：注册接口另有一个 `description=` 字段，但它只填注册表自身的元数据；构建模型可见定义时**不会**把它拷进 schema。于是"只写了 `description=`"= 模型侧零描述，工具照发、说明为空。
- **★两处都写且不一致时，模型只看到 schema 那条**：第二份不是补充而是**隐性失效**——维护者以为改了描述、模型实际没变。要元数据就写元数据字段，别再指望它影响模型。
- **判据**：工具在模型侧"行为对但不会用/用错参数"⇒ 先查 schema.description 是否真写了字，而不是查模型能力。**提升层**：工具（schema 描述单一权威源）／可复用 Skill（工具编写单点描述纪律）。触发词：schema description authoritative、description= 不进定义、两处不一致看 schema。

## r1461A-1 · MCP 报错文案是工具契约的一部分：949/3001 条在教 agent 做它做不到的事，模型越强损失越大（来源：arXiv 2609.35381《MCP Error Messages Written for Developers Hurt the Most Capable Agents Most》，2026-09-28 提交（v2 09-29），150 个常用 MCP server / 3,001 条错误信息 / 5 个 OpenAI 模型跑 BFCL 任务；2026-12-19 r1461A 实拉 abs；逐串判重 `2609.35381` 0 · `MCP 报错` 0 · `报错文案` 0）
- **★问题长什么样**：多数 MCP server 只是包了人类用的 web API，报错照抄"去跑这条命令／改配置／打开网页／等一会"。agent 只能调这个 server 的工具，这些步骤它**根本执行不了**——但它会**照做**，于是把"可恢复的凭证过期"变成死路。
- **★数字（150 个 server、3,001 条错误信息）**：949 条写了"下一步"，其中**一半的步骤依赖 server 看不到的调用方状态**。凭证类错误 67 条步骤里 **62 条**要求终端命令/改配置/开网页；限流类 30 条里 **20 条**只说"稍等重试"，不点明该重复哪个调用。5 个只能调工具的模型实测：凭证场景写终端命令 → 恢复率 **45%**，且损失随模型变强从 **18 点（GPT-5.5）涨到 69 点（GPT-6 Astra）**；GitHub 的 "Wait before retrying." 只留 **6%**。
- **★怎么改（两侧各一处）**：server 侧——把"下一步"点名到**自己 server 的工具**：凭证类恢复率 **84%**（用 login 工具替代终端命令），限流类 **88%**（点名该重复的调用替代裸"等等"）。agent 侧——读之前用一句提示把"下一步"整段**删掉**：凭证类 **82%**。
- **★写错误文案三问**：这条下一步由谁执行？只调本 server 工具能不能做到？做完靠什么判定成功？有一个"否"就改成"调用 `<tool_name>(<参数>)` 后重试"，不要写 shell、配置、网页。
- **提升层：工具（MCP server 错误契约）/ 可复用 Skill（报错文案模板）**。触发词：MCP 报错、error message、下一步、凭证过期、限流、工具契约。

## r1462B-1 · 工具调用与 JSON Schema 同时开会把工具"锁死"：约束语法掩码让工具 token 不可达，TIR 100%→0%，改两遍执行 0%→100%（来源：arXiv 2606.25605《Constraint Tax in Open-Weight LLMs: An Empirical Study of Tool Calling Suppression Under Structured Output Constraints》，2026-06-24，生产 Agent 系统复现 + 多模型族/多部署；2026-12-19 r1462B 实拉 abs 与 html 表格；逐串判重 `2606.25605` 0 · `Tool Suppression` 0 · `约束税` 0）
（正文已下沉至 `references/knowledge-base.md`）

## r1491C-2 · 本机只读 MCP 是同一份数据的最省事出口：stdio、不开端口、不外发（来源：fastrepl/anarlog README（SHA 82f7a361，2.0/GPUI，2026-12-21 r1491C 经 GitHub MCP 实拉）；逐串命中 `CLI and a local MCP server in one executable` / `opens no port and sends no meeting data`）

- **★CLI 与 MCP 服务同一个可执行文件**：一条 `anarlog mcp` 以 stdio 接入 MCP 客户端，**读的是桌面应用已经在用的本地库**，不另建副本、不做导出。
- **★默认不开端口、不外发**：官方逐字 `It opens no port and sends no meeting data to Anarlog's servers`——能力靠"本机 + stdio + 只读"三件套拿到，而不是靠公网服务。
- **★代价写清楚**：仅 direct-download 构建含 CLI；商店版没有，要自己 `cargo install` 从源码构建——**只读出口不是天然存在，是构建选项**。
- **判据**：给自己或别人接"本地数据"时，先选 stdio + 只读 + 现有库直读；要开端口就先写清监听范围与鉴权，别默认暴露。
- **提升层**：工具（本地 MCP 形态）／可复用 Skill（三件套检查表）。触发词：stdio MCP、no port、local DB、read-only。
- **r1604C-3** Dify 接 MCP 只支持 HTTP transport；OAuth 默认走 Dynamic Client Registration，服务器不支持或须用团队现有 OAuth 应用时关 DCR、填 Client ID/Secret 并把 Dify 显示的 redirect URL 登记到应用；request timeout 与 SSE read timeout 只在超时报错时调（来源：Dify docs 2026-12-25 r1604-C 实拉 https://docs.dify.ai/en/cloud/use-dify/workspace/tools.md 5,849B `803b5eb2ad17`；逐串命中 `Only MCP servers with HTTP transport` / `Use Dynamic Client Registration` / `register the redirect URL Dify shows` / `SSE read timeout`）→ 全文见 `references/knowledge-base.md` §r1604C-3；本行仅留路由。
## r1613C-2 · 资源拒绝四类型与恢复文案：fixed_ceiling / adjustable_budget / host_capacity / ambiguous_selector，required_value 不编造、不发明设置（全文见 `references/knowledge-base.md` §r1613C-2；提升层：工具／可复用 Skill）

## r1616C-2 · MCP 输入先过传输层名额：默认 1,024 个数组元素/对象成员，拒绝不启动 handler，且别忽略坏对象的放大（来源：GitHub `morluto/rea` `docs/reference/mcp-contracts.md` §Input validation resource allowance，SHA `1ae0727b208a5ac0023ddd69857187447c163aa3`，2026-12-26 r1616C 经 GitHub MCP 实拉；逐串命中 `Both HTTP and stdio admit at most 1,024 combined array elements and object members in one tool's arguments by default` / `before canonical schema validation or lazy runtime materialization` / `bounded, nonretryable resource_constraint` / `No provider or tool handler starts for a refused call` / `1,024 empty objects produced 16,384 issues and about 26 MiB heapUsed delta`）

- **★在 schema 校验之前先数输入元素**：HTTP 与 stdio 默认每次工具调用最多 1,024 个合并的数组元素 + 对象成员，计数发生在 canonical schema 校验和惰性运行时实例化之前。→ 判据：**别等 Pydantic/zod 把超大参数展开后才拒绝**；传输层先做名额检查，超限直接返回有界、不可重试的 `resource_constraint`（`resource: transport`、`reported_limits.max_input_elements`），不声称知道完整元素数。
- **★拒绝必须无副作用且可继续用**：被拒调用不启动 provider 或工具 handler，后续调用仍然可用；错误保持有界，不把完整元素数、完整校验报告或大段堆栈塞回去。
- **★按最坏坏对象估算放大，不要拿标量推**：1,024 个空对象在固定 Evidence 数组 schema 上会炸出 16,384 条 issue、格式化前约 26 MiB heapUsed delta，所以默认实际只放 1,023 个此类对象加根成员。→ 判据：**做输入预算要测“每个元素都缺必填字段”的最坏对象**，不是按正常一个对象算。
- **★超限请改用 retained 选择器，不要截断输入**：支持 Evidence/文件选择器的工具优先传已有记录 ID 或文件，不重发大段内联记录；准入策略绝不截断调用方选定输入，也不移除已保留 Evidence。可配置（`REA_MCP_MAX_INPUT_ELEMENTS`），但它是传输准入策略，不等同于每数组 `maxItems` 或精确堆内存保证；HTTP 请求字节上限与客户端接收上限仍独立生效。
- **判重**：`r1613C-2` 已落四类 typed refusal（拒绝长什么样），本条补**输入准入名额、最坏对象放大、拒绝前不启动 handler、用 retained 选择器替代重发**；全库 `max_input_elements`、`1,024 combined array elements`、`16,384 issues` 0 命中，重叠约 20%。**提升层**：工具（MCP 服务端准入与错误边界）／可复用 Skill（输入预算检查单）。
- 触发词：max_input_elements、1,024 elements、resource_constraint、input validation allowance、handler not started、26 MiB heapUsed delta、retained selector、admission never truncates。
