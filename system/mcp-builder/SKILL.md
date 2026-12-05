---
name: mcp-builder
description: Guide for creating high-quality MCP (Model Context Protocol) servers that enable LLMs to interact with external services through well-designed tools. Use when building MCP servers to integrate external APIs or services, whether in Python (FastMCP) or Node/TypeScript (MCP SDK).、工具过载、上下文爆、按需加载、渐进式发现、search_tools、catalog/inspect/execute、阈值切换、服务器按需连、代码模式、组合调用、沙箱执行、逐次授权、跨 server 不可信、MCP 调试、Inspector、stdio 日志、协议协商、server/discover、_meta 字段、-32022、-32602、-32021、启动路径、工具契约文本表面、别名推回、did you mean、错误即纠错清单、读后写账本、头尾落盘、四模型回归
license: Complete terms in LICENSE.txt、三原语、工具资源提示、反模式、巨型服务器、批量变体、什么时候不该用、stdio、Streamable HTTP、无状态默认、会话头、OAuth 2.1、受众绑定、签发者、细粒度范围、一次性补齐、握手是契约、协议错误、工具执行错误、isError、可重试标记、建议动作
version: 1.58.0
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

## 工具过载：渐进式发现优于一次性全量注入（来源：MCP 官方 docs.modelcontextprotocol.io client-best-practices，2026-09-23 r150 续跑独立实拉首读，清单外新信源）

- **工具定义占上下文超过阈值就切换加载策略**：当已连接服务的工具定义撑满上下文窗口的 1%–5% 时，从"启动时全量注入"切到"按需发现"。判据：一个 agent 暴露几百个工具时，把所有 tool schema 一次性塞进 context 是反模式——浪费 token、拖慢、降质。
- **三层 catalog/inspect/execute**：① 只暴露一个轻量 `search_tools` 元工具，返回名称+一行描述；② 模型选定后 `get_tool_details` 才拉全量 schema；③ 拿到完整接口后再调用，中间结果不进 context。
- **发现策略按场景选**：关键词(BM25/regex) / 向量(语义) / 子代理(小模型选型) / 混合。平台自带 tool-search 时优先用平台能力，只在需要领域排序或权限过滤时才自建。
- **服务器也按需连**：维护 server 注册表，`enable_server` 才连、`disable_server` 释放上下文；通用 agent 起步只挂少量常驻 server。
- 与 §代码模式 的分工：本条管"工具定义怎么进 context"；§代码模式 管"多工具调用结果怎么不流经 context"。

## 组合式工具调用：代码模式把中间结果挡在 context 外（来源：MCP 官方 client-best-practices，2026-09-23 r150 续跑独立实拉首读，清单外新信源）

- **链式多工具调用改写成代码，在沙箱里跑，只回传最终摘要**：模型不再逐步调工具、把每个中间结果灌进 context，而是写一段脚本调 typed stub，沙箱执行、只把 `console.log` 的最终一行返回模型。示例：从日志筛错误→逐个建工单，几千条日志不进 context。
- **沙箱三件套隔离**：① 无直接网络（所有外部通信经 host broker 转发，broker 做鉴权）；② 凭证由 host 持有，生成代码只调 typed 函数；③ 设超时/内存上限防失控。
- **授权是逐次而非一次性**：批准脚本 ≠ 批准它运行时每个工具调用；broker 对每个调用仍按授权策略评估（可"本脚本内允许 X"的归类批准，但必须逐个评估）。跨 server 数据时，一 server 的结果是另一 server 的不可信输入，broker 对转发调用同样做输入审查，光截断输出拦不住外泄。
- **错误处理**：MCP 工具错误以 `isError:true` 的成功响应返回，包装层应转成异常让模型 try/catch；脚本未捕获的错作为结果返回，让模型自纠并负责已提交的副作用。
- 与 §渐进式发现 的分工：那条管"定义进不进 context"；本条管"调用结果过不过 context"。

## 接协议类工具先上 Inspector，再看握手字段（来源：MCP 官方 docs.modelcontextprotocol.io/tools/debugging，2026-09-23 r150 续跑独立实拉首读，清单外新信源）

- **调试 MCP 集成的第一站是 Inspector**：传输无关的交互式测试 UI，连 stdio 或 Streamable HTTP，调 tools/prompts/resources、看通知流。先它，再上客户端日志。
- **日志落到 stderr（stdio 传输）**：本地 server 不要往 stdout 写日志（会干扰协议）；重要事件记启动步骤/资源访问/工具执行/错误/性能指标。Streamable HTTP 下 stderr 不被客户端捕获，改用服务端聚合或 OpenTelemetry。
- **排障先看握手与协商字段**：① 协议版本不兼容 → 调 `server/discover` 看支持版本，不匹配报 `UnsupportedProtocolVersionError(-32022)`；② 每个请求必须带 `_meta` 的 `protocolVersion` 与 `clientCapabilities`（否则 `-32602` Invalid params）；③ server 要的能力客户端没声明 → `MissingRequiredClientCapabilityError(-32021)`。先核 `_meta` 与 `server/discover` 两端声明。
- **常见启动坑**：command 用绝对路径（stdio server 的工作目录可能未定义）；env 只继承受限子集，缺变量显式在配置里给；JSON 非法/缺字段/类型不符是高频原因。
- 与通用排障循环的分工：复现→最小化→假设→验证 管通用循环；本条管"接 MCP/协议类工具"这一子类特有的第一站与握手判据。

## 服务器侧三原语各管一件事，混用会同时带来上下文污染与副作用风险（来源：GingerLabs 2026-06-20 + TECHTAEK 2026-04-23，2026-09-24 豆包 r159-B 实拉取证，WB 审计属实后落地）
- **★三种原语是三种语义，不是三种写法**：工具 = 动作层（模型可以调用的可执行函数）；资源 = 可寻址的上下文（按需取用）；提示 = 用户显式选择才加载的工作流模板。判据：**把"读数据"做成工具，就把它变成了模型可能随手触发的副作用**；把"模板"塞进系统指令，用户就失去了选择权。
- **★四条反模式**：不要把一切都做成工具；不要把每份文档都塞进默认上下文（提示污染）；不要把提示模板当隐藏的系统指令；**不要做一个描述整个业务的巨型服务器**。判据：**好服务器的判据是"给 agent 刚够行动的能力、给 host 刚够取用的结构"**，覆盖面是坏指标。

## 工具描述要回答"什么时候不该用我"，输入验证不是可选项（来源：Axiom Studio 2026-04-04，2026-09-24 豆包 r159-B 实拉取证）
- **★描述里必须写清边界**：什么情况该用我、**什么情况该用别的**；每个参数写合法值与格式；把大小限制、允许取值这类约束直接写进描述。判据：**只写"能做什么"的描述会让模型在错的场景里也调用它**。
- **★成环的常见操作要提供批量变体**：模型在循环里反复调用同一个单条接口，是成本与限流的主要来源。判据：**提供一个批量入口，比在提示里劝它"一次多做几个"有效得多**。
- **★所有输入先验证再使用**：路径穿越、注入一类的校验是服务器自己的责任，不能指望调用方守规矩。判据：**信任调用方的输入校验等于没有校验**。

## 传输只有两个标准绑定，远程默认无状态（来源：MCP 官方 `modelcontextprotocol.io/specification/2026-07-28/basic/transports`（2026-09-24 WB 审计实测：标准绑定仅 stdio 与 Streamable HTTP 两项，旧版 SSE 会话形态归入向后兼容）+ DEV 2026-09-21 + MCPgee 2026-09-17 + AWS 2026-09-01 stateless 指南，2026-09-24 豆包 r159-B 实拉取证，审计属实后落地）
- **★本地与远程是两条不同的路**：stdio 是客户端把服务器当子进程、用标准流通信，零基础设施、零网络配置、隔离性最好，适合命令行/桌面/本地开发；**其余一切走 Streamable HTTP**——单个 POST 端点，每个响应可以是 JSON 对象也可以是该请求范围内的 SSE 流，**客户端必须两种都能吃**。判据：**按"是否需要跨网络/跨进程复用"选，不按个人习惯选**。
- **★旧的 HTTP+SSE 传输已废弃，要迁**：现行规范只列了两个标准绑定，旧形态只在向后兼容里保留。判据：**"还能连上"不代表还在规范内**——新实现不要照着旧示例写。
- **★无状态是默认，不是可选项**：会话状态要移出进程内存，用会话标识头管理；长耗时工具的状态落外部存储；无服务器环境下用无状态模式。判据：**把会话放在进程内存里，等于把"能不能扩容"和"会不会丢"绑在一起**。

## 授权按 OAuth 2.1 走，token 每次都要验证三件事（来源：MCP 官方 `modelcontextprotocol.io/specification/2026-07-28/basic/authorization`（2026-09-24 WB 审计实测原文：基于 OAuth 2.1 draft-ietf-oauth-v2-1-13、RFC8707 资源指示、RFC9207 签发者标识、RFC9728 受保护资源元数据）+ DeepWiki 2026-07-09 + NerdLevelTech 2026-05-14，2026-09-24 豆包 r159-B 实拉取证）
- **★HTTP 传输下受保护资源服务器就是 OAuth 2.1 资源服务器**：规范列出的依赖包括 OAuth 2.1 草案、承载令牌用法、授权服务器元数据、动态客户端注册、资源指示、受保护资源元数据、签发者标识。判据：**自建一套"看着像 OAuth"的流程，会把这些已经解决过的攻击面重新踩一遍**。
- **★每一次请求都要验三件事**：令牌是不是发给**本服务器**的（受众绑定，靠资源指示参数实现）、签发者对不对（签发者标识比对，且**不做大小写折叠、默认端口省略、尾部斜杠之类的归一化**）、权限范围够不够。判据：**只验"签名有效"会接受一张发给别的服务的令牌**。
- **★权限范围要细，不足时整体补齐而不是一次给一个**：用读写分离的细粒度范围而不是一个全通范围；服务端在 401/403 挑战里回所需范围，且要**一次性把本次操作所需的范围全给出来**，逐个挤牙膏式地挑战会逼着客户端反复走授权流程。判据：**范围切得粗，一次越权就是全部失守；挑战切得碎，用户体验被流程本身拖垮**。
- **★客户端取新范围时要做并集**：重新授权时把之前已 granted 的范围并上，否则会丢掉其它操作还需要的能力。判据：**"补权限"补成了"换权限"，是 step-up 流程最常见的自伤**。

## 握手是契约，错误要分两层，工具错误还得自带恢复信息（来源：MCP 官方 `specification/2026-07-28/server/tools`（2026-09-24 WB 审计实测原文：协议错误为 JSON-RPC error code -32602，工具执行错误为 result 内 isError:true）+ arXiv 2603.13417 + IETF draft-pelov-bounded-agent-capabilities 2026-07-03，2026-09-24 豆包 r159-B 实拉取证）
- **★初始化握手要验证协议版本，不兼容就报错，不要静默降级**。判据：**静默降级会把不兼容推迟成一次说不清的怪行为**。
- **★两类错误的处理方式相反**：协议错误（未知工具、畸形请求、服务端故障）走 JSON-RPC 错误码，模型基本修不了；**工具执行错误放在结果体里并置错误标记，里面要写清"哪里不对"，因为这一类模型能改参数重试**。判据：**把可修复的错误扔进协议错误，等于主动放弃模型的自纠正能力**。
- **★工具错误要自带可重试标记与建议动作**：现行工具错误没有错误码结构，无法声明是否可重试、是否部分成功、副作用是否已经发生；因此在文本里显式给出"能不能重试"和"下一步该干什么"。判据：**缺了可重试标记，调用方只能在"盲目重试"和"一律放弃"之间二选一**。
- **★错误消息要区分"重试安全"与"副作用已发生"**：已经落地的副作用不能靠重试来"修正"。判据：**不区分这两者，重试会把一次失败变成两次副作用**。

## 参数集合会随前值变化：先配置再重载，且重载后的新 schema 句柄必须被后续调用引用（来源：Pipedream `pipedream.com/docs/connect/components/actions.md`「Configuring dynamic props」，2026-09-27 实拉）
- **原文要点**：组件的部分参数（dynamic props，定义里标 `reloadProps: true`）其**可取集合依赖先前参数的取值**；配完一个这样的 prop 后必须再调一次 `POST /v1/connect/components/props` 重算剩余参数集合，响应返回一个代表新集合的句柄 `dynamicProps.id`（如 `dyp_6xUyVgQ`），并注明 `If this is ID is not provided, the set of props will be based on the definition of the component that was retrieved initially.`
- 判据：**工具的 schema 不是一个常量，可能是一个函数**。把"首次取到的参数定义"当成完整契约一路用下去，会在参数集合已经变化之后仍按旧集合填值——填出来的请求要么缺字段，要么带着已经不存在的字段。
- **★最危险的不是报错，是静默回落**：不引用新句柄时系统**不报错**，而是静默回落到最初那份定义。判据：**"没报错"在这里等于"用错了 schema 但没人告诉你"**；凡是"重算后返回一个代表新状态的句柄"的接口，都要把"后续调用是否携带该句柄"列为硬性检查项。
- 因此参数配置要走**两阶段**：`configure`（取当前 prop 的可选值）→ `reload`（按已配值重算剩余参数集合）→ 再 `configure`，而不是一次性假定一张固定入参表。
- 与 §工具过载：渐进式发现 分工：**那条管"工具太多时怎么分批暴露"，本条管"单个工具的字段集合本身会变"**。
- 提升层：工具。

## 给 agent 的凭证必须是短期且降域的；执行前还要过一道计划校验（来源：Activepieces `blog/agentic-ai-security-why-our-control-model-must-evolve`，2026-09-27 r198-B 实拉 17,592B）
- **★静态长期密钥给 agent 等于留一道永久后门**：会话一旦被劫持，攻击者拿到的是不过期的钥匙。凭证要**几分钟级过期**，且**按具体操作降域**（能写某个目录就不给整个存储桶）。判据：**凭证有效期越长，"检测到入侵"到"止损"之间的窗口里能造成的损害越大**。
- **★警惕混淆代理人（confused deputy）导致的静默提权**：agent 常拿到高于请求者的系统权限——低权限用户问一句"总结一下最近的薪酬讨论"，agent 却用自己的高权限服务账号去读私有频道，**请求合法、权限越界、日志无异常**。判据：**权限必须按"这次请求的实际发起者"降域，而不是按"执行者拥有的最大能力"发放**；服务账号权限不是 agent 的默认权限。
- **★工具调用之前插一道计划校验**：在推理完成、工具尚未执行之间，用一次独立的守卫审查检查计划是否符合业务规则。判据：**推理一旦进入工具执行就不可逆；事后审计只能记录损失，事前校验才能避免损失**。
- **★审计要看每一步工具调用各自的输入与输出，不能只看最终结果**：只看结果的话，一次"合法的导出 API 调用"就是一次数据外泄却毫无痕迹。**推理轨迹到工具调用的转折点是最值得留痕的位置**。
- 与 §权限范围要细（2018 年以来那条）的分工：那条管 OAuth 范围怎么切；本条管凭证时效 + 请求者降域 + 执行前拦截这三件它没覆盖的事。

## 隔离能划多细，取决于重建这个边界要多久（来源：Activepieces《AI Agent Security vs Application Security in 2026》，2026-09-27 r200-B 实拉 22,167B）

- **★★沙箱边界的粒度由启动延迟决定，不是由安全需求决定**：原文对比——VM 起一个全新 OS 要数秒；容器比 VM 快但仍有冷启动；**Wasm 模块 10ms 内启动，于是可以"每次工具调用起一个新沙箱"（micro-sandbox per action）**。判据：**先量"重建一个干净边界要多久"，再决定边界划在哪一层**——重建是秒级就只能按任务或会话隔离，重建是毫秒级才谈得上按单次调用隔离。
- **★一次性沙箱顺带解决跨任务残留**：容器在一次任务与下一次之间会留东西，**Wasm 沙箱可以每次请求丢弃重建**，从结构上消掉残留数据泄漏。判据：**"用完即弃"只有在丢弃成本足够低时才是选项**；成本高时只能靠清理逻辑兜底，而清理逻辑本身会漏。
- **★隔离越强冷启动越慢，慢到让多步推理超时就是把可用性赔进去了**：原文指出更高隔离级别会增加冷启动延迟，可能导致 agent 在多步推理中超时。判据：**隔离等级与超时预算一起定**——只盯边界强度不管启动时间，出来的沙箱会先被超时打死。
- 与 §凭证分钟级过期 + 请求者降域、§调用前计划校验 的分工：那两条管"权限给多细、执行前拦什么"；本条管"**执行环境这个壳有多厚、多久能换一个**"。
- 提升层：工具。

## 「可用工具集」与「执行授权」是两个平面：full profile ≠ Full Access（来源：docs.openclaw.ai/gateway/config-tools/tool-policy.md 2026-09-29 r319A curl 实拉 200）
- 原文：`tools.profile` sets a base allowlist before `tools.allow`/`tools.deny`；**"Full selects tools; it does not grant Full Access execution permissions. The chat Execution permissions menu controls what available tools may do in that session."**；且「A catalog entry does not mean a tool or plugin is configured, connected, or authorized in the current session」。
- 判据：① 配置工具权限时要对账**三个面**：入口面（工具在不在目录里）、调用面（profile/allow/deny 让不让调）、**执行权面**（这一 session 有没有被授权真的执行）；② profile 拉到 full 只是把**能力集**开满，**执行权**仍由另一套菜单/策略控制——把两者当一个开关，会出现"工具能调但执行被拒"或误以为"开 full 就全放行"；③ 目录里有 ≠ 已配置/已连接/已授权，验收时必须分别探活；④ 自研 MCP/工具网关：把 profile（能力集）与 execution grant（执行权）做成**两个独立字段并分开审计**，不允许一个开关同时代表两者。
- 提升层：工具。触发词：tool profile、Full Access、执行权限、能力集与授权分离、allowlist、catalog vs authorized。

## r971B2 · MCP 接入六条：服务器指引有 2,000 字符封顶 · 保存定义不等于可达 · 失败期保留旧目录但不给执行权 · 指数退避与"轮次不等重试" · OAuth 失败等凭证变更不等计时 · 工具过滤与会话级否认（来源：OpenClaw 官方《Connect MCP servers》`docs.openclaw.ai/tools/mcp` 17,047 B / `662adc188c18`，2026-11-19 实拉）

- **（r971B2-1）MCP 服务器自带的用法指引随工具下发，但嵌入提示按"每服务器前 2,000 字符"封顶并加截断标记；被 Tool Search/Code Mode 延迟的工具经 `instructionsHint` 去 `tool_describe`/`describe()` 取**：**当服务器在初始化时发布用法指引，嵌入 agent 会在可用工具旁收到它们；直接工具把它含进系统提示；被 Tool Search 或 Code Mode 延迟的工具通过发现提供它；若发现显示 `instructionsHint`，先用 `tool_describe` 或 Code Mode 句柄的 `describe()` 加载服务器指引再调工具**；**为限制嵌入提示成本，OpenClaw 每个服务器最多保留前 2,000 字符，需要时后接截断标记；系统提示、Tool Search 与 Code Mode 共享这段封顶文本；原生 Claude CLI 回环连接仍收到完整指引**。→ 判据：**第三方文档进提示要有预算与截断标记**；不封顶的服务器指引会悄悄吃掉上下文。**提升层**：工具/工作流。
- **（r971B2-2）"保存了定义"不证明任何可达性——用 `mcp doctor --probe` 实测；热重载时改动/删除的服务器立即退役，未变的保连接与缓存工具（含进行中的运行）**：**服务器保存后要验证它真能应答：`openclaw mcp doctor --probe`**；**保存定义对可达性毫无证明，检查才能证明**；**开启 Gateway 热重载后，改动或删除的服务器立即退役，下一轮的发现使用新定义；未变的服务器保留连接与缓存工具，包括已在进行的运行；请求者登录工具在运行时替换后的下一条消息刷新**。→ 判据：**配置正确 ≠ 服务可用**；只校验 schema 不探测，故障会在第一次调用时才暴露。**提升层**：工具/工作流。
- **（r971B2-3）连接断了先保住"上次成功列出的工具"，但保留的 schema 不授予执行权；成功列举才替换目录（含被服务器删掉的工具）**：**若已连接服务器退出或其连接必须替换，OpenClaw 在恢复后台运行时，把上次成功列出的工具与实用件保留在会话的模型侧目录里；连接诊断与工具调用错误仍报告不可用；保留的 schema 不授予执行权；一次成功列举会替换目录，包括服务器已删除的工具；显式配置变更、删除与插件重载立即退役改动过的运行时；未变服务器保有其目录**。→ 判据：**"还在清单里"不等于"还能调"**；保留目录是为了让模型知道能力存在，不是为了让它以为能跑。**提升层**：工具/工作流。
- **（r971B2-4）重试用指数退避 30 秒起、翻倍到 10 分钟；运行时可在其 5 秒目录节奏上再试一次（换新连接）；**轮次永不等重试**，恢复在后台，下一边界可用；失败态按"服务器配置 + 请求者"作用并跨会话清理存活**：**内置 MCP 客户端启不动服务器时，以指数退避重试：30 秒、翻倍到 10 分钟；遇到首次失败的运行时可在其常规 5 秒目录节奏上重试一次，退役失败连接后用新连接**；**某服务器配置与请求者的首次连接仍等有界初始化与目录列举；启动失败后，轮次永不等重试：恢复在后台跑，恢复的工具在下一边界可用；若该次恢复也失败，同样适用指数退避；失败态跨普通会话清理存活，并作用于服务器配置与请求者**；**有效工具清单在失败持续期间每服务器保留一条不可用通告，带该运行时的下次重试时间与一次可达性检查作为下一步；恢复会移除通告且不新增聊天或转录消息；每次失败重试只记一次日志，跳过的运行不重复告警；成功连接、配置发布或显式 MCP 重载会清空退避**。→ 判据：**重试必须与用户轮次解耦**；让轮次等重试，用户会为别人的故障付延迟。**提升层**：工具/工作流。
- **（r971B2-5）原生 OAuth 授权失败等"凭证变更"而不是计时器：跨会话记住、只记一次日志、隐藏工具但保留登录指引；换人改凭证不清除**：**原生 OAuth 授权失败会等凭证变更而不是计时器；Gateway 跨会话记住该失败、只记一次日志，并隐藏该服务器的工具，同时在目录诊断中保留登录指引；登录、更新该凭证、改服务器配置或显式重载 MCP 允许重新发现；其他人的凭证变更不会清除该失败；用 `openclaw mcp status --verbose` 或 `openclaw mcp doctor <server>` 查授权状态与登录指引**。→ 判据：**可恢复的失败要绑定"什么事件能修好它"**；拿定时重试去修授权，只会刷日志。**提升层**：工具/治理。
- **（r971B2-6）工具过滤是 include 模式 glob；会话级与全局启用都写"全局服务器定义"，会话策略是独立层；会话级的服务器/工具否认在下一轮开始前由运行时强制执行；配置校验拒绝同时带 command 与 URL**：**远程 Streamable HTTP 服务器可以只暴露部分工具：`--include 'search,read_*'`**；**从编辑器加服务器时，选 **This session** 为仅本会话启用、**Everywhere** 为全局启用；两种范围都保存一份全局服务器定义，会话策略是每会话层**；**在活跃对话里打开 **+ → Plugins → Tool access** 可查看或否认该会话的单个工具；该视图跟随会话的实际运行时所有者；会话的服务器与工具否认在下一轮开始前由任一运行时强制执行**；**一个启用的服务器需要 command（stdio）或 URL（SSE/Streamable HTTP）之一；配置校验拒绝同时包含两者的定义**。→ 判据：**"能连"与"能用哪些"要分两层配**；只按全局放开，会话级的临时收紧就没有着力点。**提升层**：治理/工具。

## r973C · 插件 hook 六条：三套 hook 系统别混用 · 只有 `api.on` 是类型化入口 · 会话访问与提示改写是两道独立许可 · `before_model_request` 默认关 · 无痕会话只留结算事实 · 注册门不是沙箱（来源：OpenClaw 官方《Plugin hooks》`docs.openclaw.ai/plugins/hooks` 20,340 B / `b70d444e4ec0`，2026-11-19 实拉）

- **（r973C-1）先分清三套 hook 系统再动手：改提示/拦工具/定制回复/接插件生命周期用类型化 plugin hooks；跑操作者安装的脚本给 `/new`、`/reset`、`/stop` 或 bootstrap 用内部 hooks（`HOOK.md` 与 `command:new` 这类冒号事件名）；外部 HTTP 触发 agent 用 webhooks（Gateway HTTP 端点）**：**plugin hooks 让原生 OpenClaw 插件观察或改变 agent 运行、工具调用、消息投递与生命周期事件；用 `api.on("hook_name", handler)` 注册类型化 handler 并返回该 hook 文档规定的结果**；**三套 hook 系统各管一段：改提示、门控工具、定制回复、接插件生命周期＝本页类型化 plugin hooks；为 `/new`、`/reset`、`/stop` 或 bootstrap 运行操作者安装脚本＝内部 hooks（`HOOK.md` 与 `command:new`、`agent:bootstrap` 这类冒号事件名）；从外部服务经 HTTP 触发 agent＝webhooks（Gateway HTTP 端点）**。→ 判据：**先选系统再写代码**；拿内部 hook 名去注册类型化 API，只会得到警告和永不执行。**提升层**：工具/工作流。
- **（r973C-2）`api.on(...)` 是唯一类型化入口：插件也可 `api.registerHook(...)` 注册内部 hook，但那不是类型化 API——在那里注册 `before_tool_call` 这类下划线名会产生警告，且类型化 runner **永不**调用该注册；hook 目录里的每个 hook 都用 `api.on`**：**插件也可用 `api.registerHook(...)` 注册内部 hook；那不是类型化 API：在那里注册 `before_tool_call` 这类下划线名会产生警告，且类型化 runner 永不调用该注册；对 hook 目录里的每个 hook 都用 `api.on(...)`**。→ 判据：**"注册成功"≠"会被调用"**；把两个注册面混用，钩子静默不生效最难查。**提升层**：工具。
- **（r973C-3）会话访问与提示改写是两道独立许可：非捆绑插件要碰 `before_model_resolve`、`before_prompt_build`、`before_agent_reply`、`llm_input`、`llm_output`、`agent_end` 等，需要 `contracts.conversationAccess:["read"]` 且获批，或显式 `plugins.entries.*.hooks.allowConversationAccess: true`（捆绑插件默认允许，除非显式 false）；`allowPromptModification: false` 会挡 `agent_turn_prepare`、`before_prompt_build`、`before_model_request` 等；前三个 hook **两个许可都要**；`session_end` 作为仅元数据生命周期 hook 不需该授权**：**非捆绑插件需要会话访问才能用 `before_model_resolve`、`agent_turn_prepare`、`before_prompt_build`、`before_model_request`、`before_agent_reply`、`llm_input`、`llm_output`、`before_agent_finalize`、`agent_end`、`before_agent_run` 与 `before_channel_ingress`：要么已安装插件声明 `contracts.conversationAccess: ["read"]` 且你批准其能力，要么设 `plugins.entries.*.hooks.allowConversationAccess: true`；捆绑插件默认允许，除非该选项显式为 `false`**；**`allowPromptModification: false` 会挡 `agent_turn_prepare`、`before_prompt_build`、`before_model_request`、`heartbeat_prompt_contribution` 与持久下一轮注入；它默认允许，但不授予会话访问；因此前三个 hook 两个许可都要**。→ 判据：**"能读会话"与"能改提示"分开授权**；合成一个开关，读权限就等于改写权限。**提升层**：治理/工具。
- **（r973C-4）`before_model_request` 对所有插件默认关（含捆绑插件），还需 `plugins.entries.*.hooks.allowModelRequest: true`；没有它注册被忽略、插件只报一条点名该 key 的警告**：**`before_model_request` 对每个插件默认关闭，捆绑插件也包括在内；它还需要 `plugins.entries.*.hooks.allowModelRequest: true`；没有它，注册被忽略，插件报告一条点名该 key 的警告**。→ 判据：**高风险 hook 的默认值必须写"关"且报出缺哪个键**；默认开，等于给每个插件一个模型请求拦截位。**提升层**：治理/工具。
- **（r973C-5）无痕会话不派发 `llm_input`/`llm_output` 观察；其 `agent_end` 仍收到运行身份、成功与时长供清理与结算，但 `messages` 为空、无 `error` 文本、无 `skillsUsed`/`modelIterations`；策略、供应商、审批与显式调用的工具 hook 仍活跃**：**无痕会话不派发 `llm_input` 或 `llm_output` 观察；其 `agent_end` hook 仍收到运行身份、成功与时长供清理与结算，但收到空 `messages`、无 `error` 文本、无 `skillsUsed` 或 `modelIterations`**；**策略、供应商、审批与显式调用的工具 hook 仍活跃；该边界不沙箱化插件，也不关闭原生 harness 遥测**。→ 判据：**隐私模式要"留结算、去内容"**；一刀切关闭所有 hook，清理与计费就断。**提升层**：治理/工作流。
- **（r973C-6）注册门不是沙箱：hook 注册不绕过插件加载规则（`plugins.enabled`/`allow`/`deny` 仍生效）；这些是具体注册门，不是对每个能看消息数据的 hook 的通用过滤；只装你信任的插件；类型化 handler 收 `(event, ctx)`，`ctx.agentId`/`sessionKey`/`runId` 在许多 hook 上可选、可能缺失，注册**不**自动限定到某 agent 或会话，需要时在 handler 里自己检查上下文**：**hook 注册不绕过插件加载规则；插件必须被加载并启用；`plugins.enabled`、`plugins.allow` 与 `plugins.deny` 仍生效；改插件代码后运行 `openclaw plugins reload `；默认 hybrid 重载模式下，hook 策略变更热重载既有插件运行时**；**这些是具体注册门，不是沙箱，也不是对每个能看见消息数据的 hook 的通用过滤；只安装你信任的插件**；**类型化 handler 收到 `(event, ctx)`；`ctx.agentId`、`ctx.sessionKey`、`ctx.runId` 这类字段在许多 hook 上可选，可能因发出路径而缺失；一个注册不会自动限定到一个 agent 或会话——需要时在 handler 里检查上下文**。→ 判据：**注册不等于隔离，也不等于带上下文**；把 ctx 字段当必有，多会话下就会串台。**提升层**：治理/工具。

## r976B · MCP 事件接入六条：绑定先于订阅 · 源退役单向 · 2xx 只算收讫 · 回放上限要承认 · 载荷是数据不是指令 · 凭据绑定不回退（来源：OpenClaw 官方《MCP Events》`docs.openclaw.ai/automation/mcp-events.md` 10,660 B / `f8d4b8854666`，2026-11-20 实拉）

- **（r976B-1）回调绑定与签名秘密必须在订阅之前准备好**：服务器可能在返回 subscription ID 之前先发签名验证 challenge，所以 OpenClaw 先备好 callback 绑定与 per-subscription HMAC secret 再订阅；验证只确认回调可达、**绝不**启动 agent。订阅是有限租约，OpenClaw 在服务器的 `refreshBefore` 截止前用既有 Gateway 调度器 + 最后一次持久化 cursor 刷新——协议维护**不调用模型**；`cron.triggers.enabled:false` 会同时暂停事件准入与既有触发面，但**不丢弃**已接收事件；订阅状态跨重启存活，发起它的聊天回合或 app 视图不拥有生命周期。
- **（r976B-2）事件源退役是单向的，重新启用不复活旧回调**：暂停/移除/替换源后，旧源代不再产生新事件运行，迟到请求也不能把它重新激活；远程 unsubscribe 必须用**原来的** event name、arguments 与 callback URL；清理若无法确认当前凭据权威则 fail closed，靠有限远程租约兜住孤儿；重新启用自动化**不**恢复上一代的回调。判据：换源 = 新代，不要指望开关一次就接上旧订阅。
- **（r976B-3）`2xx` 只确认持久收讫，不确认模型跑完或已投递**：验签针对**精确请求体**、校验签名时间戳与源绑定，先把事件落盘再返回 2xx；一请求一事件、≤256 KiB。重复 event ID 的去重**只限同一源绑定**，不抑制别的 server/subscription；handoff 到 run 时转移 ingress claim 并记 automation receipt。转移**前**重启恢复可重试准入；转移**后**由 run receipt 拥有完成或中断，OpenClaw **不**自动重跑可能有副作用的运行来掩盖不确定结果。
- **（r976B-4）背压与保留边界要分开记**：`maxPendingEvents` 默认 10,000，满时**拒新而不驱逐**已接收工作；pending 与 claimed 事件**永不**被保留策略驱逐；完成/失败的 ingress 记录走共享的 30 天 / 每账号 20,000 条保留上限，去重能力也被这段历史界定；退役的订阅秘密在远程清理后或有限租约清理窗口后被移除。
- **（r976B-5）事件载荷是数据，签名不给它授权**：事件参数必须满足服务器的 `inputSchema`，投递数据必须满足 `payloadSchema`；事件名、描述、schema 都来自服务器，**不是**可信的授权事实；签名只证明来源，**不**把载荷文本变成可信指令、也不授予额外工具。外部评论/文档优先 `sessionTarget:"isolated"` + `delivery:{mode:"none"}`（结果留在运行历史），要发再配常规投递目的地。
- **（r976B-6）凭据绑定按 owner 走，绝不回退到共享 operator**：requester-scoped 连接保留其认证 owner；不可用或被撤销的 requester 连接**不**降级用共享 operator 凭据；intake 与排队 dispatch 都经凭据 owner 复验。token 刷新保持绑定，断开/重连是**新的授权生命周期**、不复活旧回调；凭据存储临时故障返回可重试响应并保留排队工作。自定义 resolver 必须给出 live authorization observation，只给 URL+headers 不够；远端撤销只有 provider 报告或认证请求观察到被拒才可检测。

## r977A · MCP 客户端侧六条：传输二选一 · 错误内容照传但别过 outputSchema · draft-07 与 2020-12 的格式语义不同 · Allow Always 是"服务器+工具"级持久授权 · stderr 只报一次且不入日志 · OAuth 的共享令牌与独占流租约（来源：OpenClaw 官方《MCP》`docs.openclaw.ai/tools/mcp.md` 17,047 B / `662adc188c18`，2026-11-20 r977A 本轮实拉；`containing both` / `draft-2020-12 treats formats as annotations` / `per-agent grant for the exact configured server and tool` / `stderr output omitted` / `exclusive flow lease` 均 0 命中）

- **（r977A-1）启用的 server 必须是"命令 xor URL"：写配置时拒绝混合定义，存量混合只警告并按原行为跑；`enabled:false` 保留定义不连接**：**一个启用的 server 要么有 `command`（stdio），要么有 `URL`（SSE 或 Streamable HTTP）；配置校验拒绝两者都写的定义，写入也拒绝新建或编辑出的混合定义**；**存量的混合定义保留其原先运行时行为并给一条警告，以便升级能启动**；**Doctor 可以规范化别名，但不改传输选择与认证设置**——**要修 HTTP 就删 `command/arguments/environment/workingDirectory`，要修 stdio 就删 `URL` 与 HTTP 传输、headers、OAuth、TLS 选项**。**server 名 `__proto__` 是保留名，换一个**；**`enabled:false` 保留定义而不连接**；**凭据不要写进配置字面量，敏感的 header 与环境值走受支持的秘密机制**。**本地 `claude-cli` 回合通过 Gateway 的 MCP bridge 拿到配置好的 server 工具（`<server>__<tool>`），即使 `tools.exec.host` 是 `"node"`**——**连接归 Gateway 所有，所以 Claude 不会另起一份 stdio server**。→ 判据：**"transport 字段填了两个"不是宽容配置，是写入拒绝**；把连接所有权放在一个进程里，才不会出现两份 stdio 抢同一把锁。**提升层**：工具。

- **（r977A-2）工具返回 `isError:true` 时把错误内容原样交给 agent 当恢复指引；`outputSchema` 只校验成功结果，错误详情不必匹配**：**当 MCP 工具返回 `isError: true`，OpenClaw 把它的错误内容传给 agent，让 agent 按服务器给的恢复指引走**；**工具的 `outputSchema` 只校验成功的结构化结果，结构化错误详情不需要符合该 schema**。→ 判据：**错误通道不要被 schema 门堵死**——用 outputSchema 去卡错误体，等于把"服务器说怎么修"这条信息丢掉。**提升层**：工具/工作流。

- **（r977A-3）schema 方言决定"格式"是校验还是注解：默认 draft-07 会查 `email` 这类格式，draft-2020-12 把 format 当注解；schema URL 只作标识，永不联网取**：**MCP schema 除非声明 draft-2020-12，否则按 draft-07**；**draft-07 校验 `email` 这类已知格式，draft-2020-12 把格式当作注解**；**schema 的 URL 是资源标识，校验过程不从网络取它**；**本地引用与同一 MCP 客户端已注册的资源受支持**。**Node/Bun 与 JIT standalone 宿主保留编译好的校验器；AOT standalone 宿主只评估缓存的 schema、不生成 JavaScript**——**AOT 里 `__proto__`、`constructor`、`prototype` 只有在确实是输入属性时才满足要求，JavaScript 原型的继承成员不算**。→ 判据：**"格式校验没生效"先看方言**——2020-12 下 format 只是注释；**"必填字段明明有却报缺"要查原型链**——继承来的属性不算输入。**提升层**：工具。

- **（r977A-4）Allow Always 是"确切 server + 工具"的 per-agent 持久授权、与参数无关，重启后仍在下次线程配置/钩子注册时生效；只对 `auto` 或未指定模式有效，显式 `prompt` 仍会问**：**Codex MCP 工具审批跟随会话权限姿态：默认全权限姿态不弹窗；更严格的模式会检查"没有安全注解"的工具（`workspace` 可用自动审查，`guarded` 与 `read-only` 可提示操作员）**。**提供持久化时，Allow Always 会为"确切的已配置 server 与该工具"保存一条 per-agent 授权，即使参数变化也有效**；**它适用于 OpenClaw 能明确匹配到某个活跃 Gateway 拥有的工具调用的 Gateway 托管 Codex 运行；匹配缺失或有歧义时保留 Codex 原生/会话行为**；**Codex apps、原生插件 server 与 computer-use server 不在范围内**；**授权跨重启存活，并在下一次线程配置与钩子注册时生效（例如新会话或重启），当前会话用 Codex 记住的决定**。**`openclaw mcp configure <server> --approval approve|prompt|auto` 可覆盖；显式模式优先于姿态推导出的默认**；**已存授权只在 `auto` 或 server 模式未指定时生效，显式 `prompt` 继续每次询问**。→ 判据：**"允许一次"和"允许这个工具"不是一回事**——持久授权绑服务器与工具，不绑某次参数；也不能拿它去覆盖显式 prompt 的服务器。**提升层**：工具/治理。

- **（r977A-5）stdio 的 stderr 每连接只报一行、绝不把服务器输出抄进普通日志（可能含消息文本/工具内容），但关机时仍排空**：**由 OpenClaw 内置 MCP 客户端启动的 server，调试日志每次连接只报一次 stderr 活动：`bundle-mcp: <server>: stderr output omitted`**；**服务器输出不会被复制进普通日志，因为它可能含消息文本或工具内容**；**stderr 在关机时仍会被排空**；**启动与连接失败保留其正常诊断；显式 SDK stderr 收集器与其返回的失败尾部不变**。→ 判据：**"日志里看不到服务器 stderr"不是丢了，是被刻意挡在日志外**——要排障就显式开收集器，别把原始 stderr 放进可被检索的日志。**提升层**：工具/治理。

- **（r977A-6）OAuth：401 只报 `authentication refused (401)` 与 server 名、正文与头值脱敏；共享令牌可并发复用但刷新/挑战/登录/登出走独占流租约；"Authentication saved" 只证明凭据落在 Gateway 上**：**Streamable HTTP server 以 HTTP 401 拒绝初始化时，启动日志与 catalog 诊断报 `authentication refused (401)` 并带已配置的 server 名；正文与 header 值保持脱敏，诊断不暴露服务器原始错误**。**设 `auth:"oauth"` 加所需 `oauth` 元数据；管理员可在 Settings→MCP 为启用且使用共享原生 OAuth 凭据的 HTTP server 点 Sign in**。**共享同一份原生 OAuth 凭据的 agent 可以并发复用一份新鲜的已存 access token；但 token 刷新、授权挑战、登录与登出仍走该凭据的独占 flow lease——过期或被拒的 token 可能要等另一次刷新，既有租约等待上限不变**。**"Authentication saved" 只表示凭据保存在发起登录时选中的那个 Gateway 上，不证明 server 可达或工具可用**；**切换所选 Gateway/agent 会关闭对话框；Gateway 重启会结束未完成的浏览器登录，但不会移除已存凭据**。**浏览器登录要求 Settings 在 Gateway 自己的 HTTPS 地址（含 operator 管理的反向代理或 Tailscale Serve）、其本地回环地址或已发布的 Tailscale 地址上；另托管的 UI 收不到 Gateway 的回调**。**已有 auth-profile 映射或按请求者身份的 server 走该账号的登录路径，Settings 不会为它另建第二份凭据**；**卸载插件会移除其 server 的已存登录，重装即为登出态；同名同 URL 的 `mcp.servers` 条目保留凭据**。**`openclaw mcp reload` 只刷新当前 CLI 进程拥有的运行时；跑在别处的 Gateway 或 agent 要各自 reload、发布配置或重启**。→ 判据：**"登录成功"与"能用"要分开说**——一个是凭据落盘，一个是可达且工具正常；**"改了配置没生效"先问改的是哪个进程的运行时**。**提升层**：工具/治理。

## r993A · 工具结果面的自修复契约：缺凭据返回授权链接而不是报错、错误归因字段把"谁来修"结构化（来源：pipedream 官方文档 `connect/mcp/developers.md` 11,064B / ad340b3a1ef8，2026-11-20 r993A 一手实拉逐串命中 `the server will return a URL in the tool call response` / `connect.html?token=ctok_` / `no additional implementation required` / `isError: true` / `attribution field` / `in the tool's code, the upstream API, or the network layer`；与 r159-B §握手是契约分工——那条管 isError 两层错误模型，本条管结果内嵌自修复入口与归因分流的增量）

- **★缺凭据不是失败终态：工具结果里直接返回一条限时授权 URL（Connect Link），用户在浏览器完成 OAuth 后重试即可——开发者零授权流实现**：当某次工具调用所需的用户账户未连接时，服务器不抛协议错误，而是在工具调用响应里返回 `https://…/connect.html?token=ctok_…&connectLink=true&app={appSlug}` 形态的授权链接；用户点开完成连接后该工具即可用。托管授权把授权流搭建、token 存储与刷新全部从开发者侧移走。判据：**"缺凭据=报错让用户找管理员"是把可自修复态当终态**——正确形态是结果里带修复入口；**授权 URL 是短时效派生 token（ctok_）不是长期凭据**，与 r844A"配对码放派生凭证"同构。**提升层**：工具（错误结果契约）/ 可复用 Skill（"失败结果要带下一步动作"）。
- **★错误归因（attribution）字段把错误来源结构化三分：工具代码 / 上游 API / 网络层——调用方按来源选动作而不是猜**（对 r159-B"工具错误自带恢复信息"的增量合并）：isError:true 的结果里附 error 对象带 attribution 字段，分类错误发生在哪里；工具代码错→改参数或报开发者，上游 API 错→看配额/服务状态，网络错→可重试。判据：**"哪里不对"要落成机器可分流的枚举字段**——自由文本错误描述让模型每次重新推断"该重试还是该改参"；归因枚举把重试决策变成查表。**提升层**：工具（错误契约）/ 工作流（按归因分流重试）。触发词：Connect Link、ctok、缺凭据返回授权 URL、结果内嵌修复入口、零授权流实现、托管授权、attribution、错误归因三分、工具代码/上游 API/网络层、按来源选动作。

## r994A · 归因第四类与误归因边界 / 动态表单 schema 随选值重建（来源：pipedream 官方文档 `connect/components/actions.md` 20,545B / 8b6fe5adf5dc，2026-11-20 r994A 一手实拉逐串命中 `response_parsing` / `API returned success (2xx) but parsing the response failed` / `attribution is best-effort` / `telemetry or logging calls after the actual failure` / `multiple calls are made to the same host` / `reloadProps` / `the set of subsequent props must be recomputed` / `If this ID is not provided, the set of props will be based on the definition ... retrieved initially`；对 r993A §attribution 三分流的增量合并（第四类+可重试映射+误归因边界≥40% 增量）；reloadProps/configured_props 全库 0 命中）

- **★归因分流补第四类与两条边界（对 r993A 三分流的增量）**：① 完整枚举是四类不是三类：component_code（网络调用前的组件代码错，不可重试，改参数或报开发者）/ upstream_api（5xx 常瞬时可试、4xx 指向输入问题不可试）/ network_io（DNS/拒连/超时，最可能可重试）/ **response_parsing（上游返回 2xx 但解析响应失败，不可重试）**——"成功状态码+失败结果"是独立故障类，重试和改参数都救不了，要修解析层；② **归因是 best-effort 不是事实**：平台靠观察执行期 HTTP 调用并与抛错关联来分类，两类场景会误归因——上游 SDK 在真实失败之后还发遥测/日志调用（最后一次调用不是肇事调用）、对同一 host 发多次调用（无法定位哪次失败）；③ 证据字段随归因附带：network_calls_count + last_call（client/method/host/status/duration_ms），调用方复核归因用证据不用标签。判据：**"2xx=成功"在解析层失效**；**归因标签要带可复核证据，且知道它的误报场景**——把 best-effort 分类当确定性事实会在遥测噪声上做错重试决策。**提升层**：工具（错误契约四类+证据字段）/ 工作流（归因复核）。
- **★动态表单的 schema 随已选值变化：配完带 reloadProps 标记的字段后必须重新拉取字段集，并在后续调用携带新 schema id——否则后续配置按初始 schema 校验**：① 选项动态获取：remoteOptions 字段的候选值按用户已连账户实时调第三方 API 取（列频道/列仓库），configure 调用必须带 authProvisionId；② **配置是累积态**：逐字段配置，每次调用都要带上全部已配字段（configured_props 累积对象），漏带已选值则后续选项计算失去上下文；③ **schema 重建**：reloadProps=true 的字段选定后，后续字段集必须重算（reload 调用不带 prop_name），响应给新字段集+动态 schema id（dyp_），后续 configure 不带该 id 就回落初始定义——新出现的必填字段被静默漏配。判据：**表单不是静态 schema**——"选了表格才出现工作表列"类联动意味着配置会话有版本；**累积上下文+schema 版本 id 二者缺一，配置就在旧世界里校验**。**提升层**：工具（动态配置协议）/ 可复用 Skill（联动表单三步：累积→重建→带 id）。触发词：response_parsing、2xx 解析失败、归因四类、best-effort 归因、遥测调用误归因、同 host 多调用、last_call 证据、reloadProps、动态字段集重建、dyp_id、configured_props 累积、authProvisionId、remoteOptions。

## r994B · 子流程/工具契约必须声明副作用：纯逻辑名字+写操作=调用方重试陷阱（来源：github.com/n8n-io/skills `n8n-workflow-lifecycle-official/references/REVIEW_CHECKLIST.md` 39,432B / 497a98adc5a6，2026-11-20 r994B 一手 raw 实拉逐串命中 `Sub-workflow has hidden side effects` / `The name and description describe pure logic ... but the body contains write / send nodes` / `Callers reasonably assume the sub-workflow is safe to retry; doing so creates duplicate writes or sends` / `Either declare the side effect ... or move the side effect out`；副作用进契约全库 0 命中；与 mcp-builder §工具错误自带可重试标记分工——那条管失败后的重试信息，本条管成功路径的副作用声明）

- **★名字与 description 声明纯逻辑（parse/validate/format/compute）的子流程或工具，体内却含写/发送操作，是契约违约不是实现细节：调用方（人或 Agent）会合理假设它可安全重试，重试即重复写入/重复发送**：修法二选一——① 副作用进契约：改名带副作用前缀（如 Audit: / Notify:）、description 写明副作用、返回调用方可分支的结果（让调用方知道"已发生什么"再决定重试）；② 副作用移出：把写/发送节点挪出该子流程，让它真的无状态。判据：**可重试性是契约的一部分，必须可从名字+描述推断**——隐藏副作用把"幂等假设"变成事故源；工具描述是提示词的一部分（模型按描述决定重试），声明与实现不符=对模型撒谎。**提升层**：工具（契约副作用声明）/ 可复用 Skill（审计项：声明-实现副作用对照）。触发词：隐藏副作用、纯逻辑名字写操作、重试陷阱、重复写入重复发送、副作用进契约、Audit 前缀、可分支结果、副作用移出、可重试性可从描述推断。

## r994C · 存储格式≠接口格式：序列化不得泄漏过接口、两分支收敛到自然形状 / 工具通道 JSON-only，二进制走存储引用（来源：github.com/n8n-io/skills `n8n-workflow-lifecycle-official/references/REVIEW_CHECKLIST.md` 39,432B / 497a98adc5a6，2026-11-20 r994C 一手 raw 实拉逐串命中 `Storage format leaking through the interface` / `Parse before returning so callers receive arrays as arrays` / `Sub-workflow's "fresh" path stringifies to "match" the cached path. Wrong instinct` / `Strings can't be queried structurally` / `Tool output is JSON-only. Upload to storage, return key/URL in JSON` / `fromAi doesn't carry binary`；存储格式泄漏/二进制存储引用在 mcp-builder 0 命中；与 av r564C①序列化往返、r567C③信封键隔离分工——那两条管序列化正确性，本条管序列化产物的接口边界）

- **★序列化是存储层私事，不得泄漏过接口：子流程/工具返回给调用方的必须是自然形状（数组是数组、对象是对象），不是存储用的字符串化 JSON**：① 字符串化 JSON 列要有命名契约（如 _object 后缀）告诉读者"这里要 parse"，且后缀承诺与内容一致（后缀列存原生值=违约，写入不 stringify 落 [object Object]，读取不 parse 下游拿到字符串）；② **两分支收敛到自然形状而非存储形状**：缓存路径返回字符串化值时，正确修法是 parse 缓存路径，而不是把新鲜路径也 stringify 去"对齐"——向存储形状收敛是错误本能；③ 需要结构化查询/过滤的字段不能字符串化存（字符串无法按内容查），改子表或真数据库。判据：**接口形状由调用方期望定义，不由存储方便定义**；"两条路径输出一致"的一致点必须是自然形状。**提升层**：工具（输出契约）/ 可复用 Skill（审计项：接口是否泄漏存储格式）。
- **★工具输出通道是 JSON-only：二进制（文件/图片/音频）不能直接塞进工具返回值——上传存储、在 JSON 里返回 key/URL 引用**：① Agent 工具直接返回原始二进制=通道违约；② 模型参数注入通道（fromAi 类）不携带二进制——聊天上传的文件要先预置到存储，把 key 注入系统提示词供工具引用；③ JSON 变换会丢二进制流，需要时用合并原语把 JSON 结果与二进制流重新合流；④ 聊天表面发图要 URL 引用或平台原生上传，不吃裸二进制。判据：**二进制走存储引用、JSON 走工具通道**——两条通道各司其职，混用即静默丢失。**提升层**：工具（二进制引用契约）/ 工作流（预置存储+key 注入）。触发词：存储格式不等于接口格式、_object 后缀契约、parse before return、自然形状收敛、fresh 路径 stringify 错误本能、可查询列不字符串化、工具 JSON-only、二进制存储引用、key URL 返回、fromAi 不带二进制、预置存储注入 key。

## r995A · Agent 工具接入三点：类型选择阶梯与参数最小权限、工具内表达式域隔离、校验≠连通（来源：github.com/n8n-io/skills `n8n-agents-official/references/TOOLS.md` 6,120B `4a87b9f166cf`，2026-11-20 r995A 全文实读；「最轻类型阶梯」「$json 域隔离」「validate 不连接」双键 0 命中，与 ed 2365 多 Agent 三方式/ed 4274 决策最轻档/ed 6094 $fromAI 参数契约同族不同轴）

- **★工具类型选最轻够用档，五档各有边界**：Node tool=既有节点单操作；Workflow tool=多步/分支/复用（最强档）；MCP server=整个外部工具目录；Custom tool=纯逻辑（格式化/数学），沙箱只许 import 框架与 zod、**无凭据**——要调认证 API 必须放 node/workflow 工具；Channel 是"Agent 被对话的平台"**不是工具**。Workflow tool 三前提：**同项目 + 已发布 + 以 executeWorkflowTrigger（Define Below inputs）开头**，未发布会被校验列进 missing。**inputs 缺省 mode=ai**（默认把参数暴露给模型）；`fixed`/`expression` 输入**对模型隐藏**——参数最小权限=能钉死的用 fixed，能算的用 expression，只把真需要模型判断的留 ai。→ 判据：**"全给 ai 最省事"=默认全暴露**；先按类型阶梯选档，再按 mode 收窄参数面。**提升层**：工具（类型边界/inputs mode）/ 工作流（选型阶梯）。
- **★工具内表达式的可见域只有模型实参**：node tool 与 workflow tool 的 expression 输入里 **`$json` = 本次调用的模型 arguments，仅此而已**（官方 live 验证：stringify 只返回 `{"q":"walrus"}`）；**没有触发器数据、没有 `$('Node')`、没有调用方工作流数据**；静态表达式（`$now`、`$execution.mode`）可用。要把事件里的精确值送进工具，映射必须留在调用方工作流里做，不能指望工具内表达式去取。**资源定位器/下拉（channel/sheet/table）拒绝 `$fromAI`**，必须用 explore 类接口取真实值——结构选择器不是模型可填字段（与 ed 6094"$fromAI key 是提示不是引用"分工：那条管值字段契约，本条管表达式可见域与选择器禁填）。→ 判据：**工具是隔离执行域不是上游节点的延续**——跨域取值一律显式传参。**提升层**：工具（表达式域/选择器约束）/ 可复用 Skill（跨域取值审计项）。
- **★静态校验不连服务器：通过校验≠运行时可用**：`validate_agent` **从不连接 MCP server**——未验证的服务器可以**通过校验但运行时静默失败**（run 继续、缺该服务器全部工具、只留一条 warning）。保存前必须用**同字段**跑 `verify_agent_mcp_server` 真连一次，且 **toolFilter 白名单从 verify 返回的工具清单构建**，不手写臆造；registry 服务器的 metadata 从 discover 结果复制。凭据不能经 MCP 创建，没有就请用户建。→ 判据：**"校验绿了"只证形状不证连通**——能力集静默缺失（av r565A⑤ 分页族）在接入侧的形态就是"没 verify 就保存"；验收要断言运行时工具清单=预期清单。**提升层**：工具（verify 契约）/ 工作流（先验证后保存）。

## r996A · 零 fromAi 最强形态与隐藏值三分类、近同工具合并为一工具分支参数（来源：github.com/n8n-io/skills `n8n-ai-nodes-official/references/TOOLS.md` 12,260B `c2394d2ec866`，2026-11-20 r996A 全文实读；零 fromAi/按钮方向盘 0 命中；与 mcp-builder r995A"fixed/expression 对模型隐藏=参数最小权限"+ed r995B"精确值直读事件源"增量合并——那两条管隐藏机制与数据来源，本条管最强形态+必须隐藏的值分类+工具粒度）

- **★敏感工具的最强形态是零 fromAi 参数——Agent 唯一的决定是"要不要按按钮"**：workflow 填的参数对模型**完全不可见**（不在工具 schema、不在任何轮次、模型产出无法影响）；"退款"工具可以 orderId 取自触发 payload、amount 取自前节点查到的订单记录、actor 取自认证会话——模型**字面上不可能**退错单退错额，只能选择是否发起。**必须隐藏的三类值**：身份（userId/customerId/认证 actor/租户 scope）、权限上限（退款上限/层级 flag/允许区域/角色权限）、关联 ID（sessionId/幂等键/trace ID）——凡模型不需要看见就能完成工作的值都隐藏。设计口号：**给 Agent 一个按钮，不是方向盘**。配套：HTTP Request Tool 给模型自组 path/method/body 的自由=**扩大爆炸半径换灵活性**，需强模型+描述里写清端点指引，且 HTTP 节点自身默认 5 分钟超时（慢端点要调 options.timeout）而 **Agent 工具本身无超时**——Agent 会等工具多久都行。→ 判据：**参数面最小化的终点是零参数**——先问"这个值模型真的需要决定吗"，三类值一律 workflow 填。**提升层**：工具（参数可见性契约）/ 工作流（敏感工具设计范式）。
- **★内部逻辑 ~80% 相同的两个工具合并为一个工具+分支参数**：模型在近同工具间选择会混乱（Generate Image vs Edit Image 共享大部分逻辑→合并为一个，imageName 空=生成、有值=编辑）；只有用例真正不同**且描述能清晰区分**时才保留两个（Send DM vs Send Channel Message）。工具名动词开头+具体对象（"Search customer database"不是"query"）；描述三段式：做什么一句话+何时用/边界一两句+参数格式注记；fromAi description 按 JSDoc 写（格式/范围/示例/“用系统提示词里给出的确切 key，不要自己重构”）。工具子工作流挂 `onError: continueErrorOutput` 让 Agent 收到错误字符串而非中断——可重试/换工具/报告用户；每次工具调用至少一次额外模型往返，高频工具的返回要精简。→ 判据：**工具粒度按"模型能否从描述区分"定**，不是按内部实现分；与 av r565A③"同类工具同名"分工：那条管名字唯一性，本条管语义可区分性。**提升层**：工具（粒度决策）/ 可复用 Skill（命名与描述三段式）。触发词：零 fromAi、按钮不是方向盘、workflow 填值不可见、身份权限关联 ID 三分类、退错单不可能、HTTP 工具爆炸半径、5 分钟默认超时、Agent 工具无超时、80% 相同合并、分支参数、imageName 空生成分支、动词开头工具名、描述三段式、JSDoc 式参数描述、continueErrorOutput 错误字符串、工具返回精简。

## r996B · 子工作流工具契约四件与两例外、预期失败 ok:false vs 真错误 Stop and Error 两通道（来源：github.com/n8n-io/skills `n8n-ai-nodes-official/references/SUBWORKFLOW_AS_TOOL.md` 12,331B `5f8dd006e871`，2026-11-20 r996B 全文实读；passthrough 两例外/返回形状跨模式/ok false 通道 0 命中；与 mcp r159-B"isError 两层"/r993A"归因三分"增量合并——那两条管 MCP 协议层错误模型，本条管工作流工具返回契约层；与 r995A"Define Below 三前提"增量——本条补两例外与契约文档化）

- **★子工作流工具的输入契约四件：Define Below 必须+两例外、返回形状跨模式稳定、契约写进 description、pin data 独立测试**：①Execute Workflow Trigger 必须 **Define Below 模式**（类型化字段）——passthrough 无 schema，fromAi 无从填起；**两例外**：子工作流要收 binary→不能直接接为 Agent 工具，预存存储传 string key；零输入工具→passthrough 是唯一选项（Define Below 至少一字段），此时工具唯一决定是是否调用（接 r996A 零 fromAi）。类型强制在 Agent 侧 $fromAI 的 type 参数不在 trigger——两边类型要一致，错型即调用失败。②**返回形状是契约，跨模式跨版本稳定**——不要有时 {url,key} 有时 {result:{url,key}}；Agent 把它当提示词读、确定性调用方按路径接线，漂移静默断两边。③**输入契约按 API 文档写进子工作流 description**（Inputs: 名/类型/必填/语义 + Returns: 形状）——子工作流自身可理解，不依赖调用方上下文。④**独立测试三步**：prepare_workflow_pin_data 在 trigger 造代表输入→test_workflow 跑→断言输出形状=Agent 将收到的形状；工具子工作流打 tool 标签供 search_workflows 发现（create_workflow_from_code 不能设标签，建后 update_workflow addTags）。封装收益：Agent 只见 Tool Workflow 节点的名字与描述，子工作流内部可大改不动契约。→ 判据：**工具=API，契约四件缺一不可**。**提升层**：工具（契约结构）/ 可复用 Skill（独立测试三步）。
- **★预期失败返回 ok:false 信封，真错误用 Stop and Error 抛——两通道按"调用方该评估还是该捕获"分**：搜索无结果这类**预期内的空态**返回 `{ok:false, error:"no_results", message:...}`——Agent 与确定性调用方都能按 ok 分支，无需逐工具错误接线；鉴权失败/上游宕机/无法恢复的坏输入这类**真错误**用 Stop and Error 节点带详细消息抛出——Agent 看到 tool error 可重试/换工具/报告，确定性调用方用 Execute Workflow 的 continueErrorOutput 捕获。选择标准：**结果是调用方应评估的正常分支→信封；是真错误→抛**。子工作流内部易败节点（HTTP/S3/DB）挂 continueErrorOutput 路由到干净错误响应，不让子流静默 halt。不用子工作流工具的三例外：单节点包装（HTTP Request Tool 更短）、本 Agent 专属一次性几行代码（Code-node tool，可复用业务逻辑才进子工作流）、原生工具节点已存在（别把 slackTool 包进子工作流）。→ 判据：**错误语义分两层设计**——与 r159-B 协议层 isError 两层同构，这条落在工作流返回契约层；空态信封与 r994C"空态三静默"衔接：那条管平台静默，这条管显式空态契约。**提升层**：工具（两通道契约）/ 工作流（错误分流）。触发词：Define Below 必须、passthrough 无 schema、binary 预存 key、零输入 passthrough、类型两边一致、返回形状跨模式、漂移静默断、契约进 description、Inputs Returns 段、pin data 三步、tool 标签、addTags 建后补、ok false 信封、no_results 正常分支、Stop and Error 抛、评估还是捕获、continueErrorOutput 内部路由、三例外不包子工作流。

## r996C · binary 不跨 Agent 工具边界：双向 staging 配方与四件必配、同子工作流两前门变体与表面接缝（来源：github.com/n8n-io/skills `n8n-binary-and-data-official/references/AGENT_TOOL_BINARY.md` 17,703B `a2b8e9e06797`，2026-11-20 r996C 全文实读；passthroughBinaryImages/同步屏障/哈希策略/两前门 0 命中；与 r996A"80% 近同合并"增量——本条补合并规则的例外变体；与 r996B"binary 预存传 key 例外"增量——那条管触发器接线例外，本条管完整双向配方）

- **★binary 双向都不跨 Agent 工具边界——staging+key 是唯一通道，四件必配缺一即静默坏**：Agent 与工具只通 JSON；入站用户文件模型能"看见"（vision）但工具调不带文件，出站工具产物二进制回不来（base64 进 JSON 会撑爆每次调用与上下文）。配方：入站=触发器 files[]→Split Out→哈希命名→上传私有存储→**Merge 回主路→Agent**；出站=工具内生成→上传→返回 {ok,key,url,mime_type,size_bytes,expires_at}。**四件必配**：①**Merge 是同步屏障不是装饰**——不合并回主路，Agent 在上传仍在途时就启动，系统提示词里的 key 模板对着部分状态渲染，模型拿到存储里还不存在的 key，工具调用 404；②**Agent 节点 executeOnce:true**——文件 Split Out 再 Merge 后 item 数=文件数，不设则 N 文件=N 次 Agent 运行=N 条回复=N 倍成本（用户消息是一个逻辑事件）；③**系统提示词注入双名+“use EXACTLY”**——原名给模型人类上下文（photo.png 说明文件类型）、哈希名是工具实际要的；不写 EXACTLY 模型会转述（"photo.png"/"用户的图片"）工具找不到文件；④**provider 二进制节点显式 options.binaryPropertyOutput:'data'**（Gemini 图像/视频、OpenAI 图像、ElevenLabs）——不设产物不落下一节点找的位置，上传步骤无东西可传。**passthroughBinaryImages:true 只管图像 vision**——PDF/音频/视频不透过它获得视觉，模型只见提示词里的元数据，内容要靠 OCR/解析工具。**哈希策略两端不同**：入站用内容稳定/会话确定性键（同会话重传同文件落同键，引用不断）；出站用随机哈希永不复用（同 prompt 并发生成不互相覆盖）——工作流里两个 Crypto 节点不是复制粘贴错误。→ 判据：**JSON 边界两侧各自取货**——key 是契约，屏障/一次性/精确名/落位四件保证 key 指向真实存在的字节。**提升层**：工具（边界契约）/ 工作流（双向 staging 配方）。
- **★同一子工作流可挂两个工具前门——合并规则的例外变体；生产表面接缝必须查平台文档不猜 canvas 形状**：①r996A"近同工具合并为一"的**可行例外**：两个 toolWorkflow 节点指向**同一个子工作流**、不同参数接线——Generate Image 硬编码 imageName:""、Edit Image 让模型 fromAi 填 imageName，描述各自清晰（"从零生成"vs"编辑已有"）；**当模型在统一工具的判别参数上反复误触发时用这个变体**，否则统一工具更简单。一个子工作流两个前门，逻辑不复制。②**表面接缝**：canvas Chat Trigger 的 files[] 路径与 ![]() markdown 渲染**不是普适形状**——生产表面（Slack/Discord/Teams/Telegram/WhatsApp）各有入站文件事件形状（字段名/payload 位置/URL 是否要 bearer token 才能下载）与出站渲染机制（Block Kit image block/adaptive card/embed/原生文件上传 API）；接线前查平台官方 API 文档+节点文档两件事：文件元数据在触发 payload 的确切路径与下载鉴权、回复里图像/文件的确切形状；跳过=工作流看起来对、真实消息上静默坏。**视频用纯链接 [title](url) 不用 ![]() 嵌入**——多数表面视频嵌入渲染成坏缩略图；显示协议按表面写进系统提示词。不需要 staging 的两场景：同工作流内节点直传 binary（无 Agent 边界）、Respond to Webhook 直接返回 binary body（API 返文件）。→ 判据：**示例形状是平台特定的**——跨表面移植先核接缝再谈模式复用。**提升层**：工具（两前门变体）/ 工作流（接缝核对清单）。触发词：binary 不跨边界、staging key、Merge 同步屏障、key 不存在 404、executeOnce N 文件 N 运行、双名注入、use EXACTLY、模型转述文件名、binaryPropertyOutput data、passthroughBinaryImages 仅图像、PDF 靠 OCR、入站稳定哈希、出站随机哈希、两个 Crypto 不是错、两前门变体、判别参数误触发、表面接缝、payload 路径下载鉴权、Block Kit 渲染、视频纯链接、坏缩略图、webhook 直返 binary。

## r997A · Execute Workflow Trigger 输入契约三档：schema-defined 默认（来源：github.com/n8n-io/skills `n8n-node-configuration-official/references/TRIGGER_NODES.md` 1,793B `0118bcb7d047`，2026-11-20 r997A 全文实读；inputSource 全库 0 命中；与 r996B 工具侧 Define Below 互补——那条管调用方参数定义，本条管被调方触发器输入契约）

- **★子工作流触发器的 inputSource 判别器选三种输入契约之一，schema-defined 是默认**：①**Schema-defined**（逐输入列 name+type）=最强契约、自文档化，除非输入真自由形态或需 binary passthrough 否则一律选它 ②**JSON example**（贴示例对象、n8n 推断 schema）=次选 ③**Passthrough**（全盘接受父工作流数据）=最弱契约，仅自由形态/binary 场景。**schema 就是 API**：输入输出同时写进工作流 description（与 r996B"契约进 description Inputs/Returns 段"两侧呼应）。判据：**passthrough 把契约验证推迟到运行时深处**——上游改一个字段名，下游在第三个节点才炸；schema-defined 在边界就拒。**提升层**：工具（inputSource 三档）/ 可复用 Skill（子工作流边界契约）。触发词：inputSource、schema-defined 默认、JSON example 推断、passthrough 仅自由形态、schema 即 API、边界拒绝。

## r997B · N+1 子工作流按输入契约拆分 · ={{}} 类型包装是类型契约的执行件（来源：github.com/n8n-io/skills `n8n-subworkflows-official/references/SUBWORKFLOW_PATTERNS.md` 6,032B `cf01a0b10fe2` + `n8n-expressions-official/SKILL.md` 21,281B `62659f76ca5a`，2026-11-20 r997B 全文实读；N+1 拆分/互斥 forcing function 0 命中，与 r996C"两前门变体"增量——那条是同一子工作流两个工具前门（参数接线不同），本条是不同输入契约拆成 N 个外层子工作流+共享核心；={} 类型包装 0 命中）

- **★输入契约真正不同的多路径→N+1 子工作流拆分：N 个外层各管一种契约，1 个共享下游核心管公共工作**：forcing function=**passthrough 与 Define Below 在一个触发器上互斥**（passthrough 是 binary 必需、也是零输入子工作流必需——Define Below 至少要一个字段；Define Below 是 typed 输入必需）。典型三案：binary vs 非 binary 输入（正典）/同步 vs 异步不同返回契约/每路径不同认证方案。**body 里出现"按到达的输入形状分支"的顶层 IF/Switch=两个子工作流想分家的接缝**。反射性错误（passthrough 最宽容+内部 flag 分支+忍受 typed 输入丢失）的三重代价：无法暴露为干净 agent 工具（passthrough 没有 fromAi schema）、body 形状分支累积（"A 案这字段有值 B 案为空"）、第三种输入形状到来时只能加更多分支。**正确形态**：每个外层做输入专属预处理（校验/拉取/归一化/哈希/提取），以归一化形状调共享核心；**核心单一 typed 输入契约、不知道哪个外层调了它**。例：Process Paper from External ID（Define Below arxivId）与 from Uploaded PDF（Passthrough，binary 哈希成合成 ID）都调 Summarize and Store Paper（Define Below 归一化字段）。泛化：**任何能力同时有 pull 路径（按 ID 查）与 push 路径（数据已在手含 binary）就适用**。判据：**契约分叉在边界拆分，不在 body 里分支**——与 r996C 两前门互补：那条是同一契约的参数变体（逻辑不复制），本条是契约本身不同（外壳分家核心共享）。**提升层**：可复用 Skill（N+1 模式）/ 工作流（接缝识别）。
- **★={ ... } 包装是类型契约的执行件：没有 = 前缀，接收方拿到的是字符串字面量**：`foo: '={{ 100 }}'`→number、`'={{ true }}'`→boolean、`'={{ {"valid":true} }}'`→object、`'={{ ["a","b"] }}'`→array、`'={{ $("Source").item.json.payload }}'`→保持源值类型。**类型要紧的位置**：Set/Edit Fields 的 Object/Array 类型列、HTTP Request JSON body 参数、子工作流 typed workflowInputs.values[type]、agent 工具参数——任何接收方校验类型的地方；缺包装=传字符串，接收方要么强转要么报错。判据：**"schema 说是 object"与"线上真是 object"之间隔着 = 前缀**——typed 契约（r996B Define Below/r997A inputSource schema-defined）的最后一公里是表达式模式标记；验收要断言接收方实际类型不是配置意图。**提升层**：工具（类型包装契约）/ 工作流（类型断言）。触发词：N+1 拆分、passthrough Define Below 互斥、body IF 是接缝、反射性 passthrough 三重代价、共享核心不知道调用方、pull push 双路径、外层预处理归一化、= 前缀表达式模式、字符串字面量陷阱、typed workflowInputs、agent 工具参数类型、接收方实际类型断言。

## r997C · MCP 不逐个注册工具工作流：发现-调用两步与上下文文件登记 · 包装器构建协议（来源：github.com/n8n-io/skills `n8n-extending-mcp-official/SKILL.md` 8,719B `592090c7718c`，2026-11-20 r997C 全文实读，该技能首次实拉；availableInMCP/execute_workflow 两步发现 0 命中；与 r996B 子工作流工具契约互补——那条管契约内容，本条管发现与调用机制）

- **★MCP 不把每个 tool-flagged 工作流注册为独立命名的 MCP 工具——发现与调用是两步**：①Discover：`search_workflows({query:'<keyword>'})`，开 MCP access 的返回 `availableInMCP:true`，按它过滤 ②Invoke：`execute_workflow({workflowId, inputs})`，**先 get_workflow_details 读输入 schema**（Execute Workflow Trigger 定义 typed 字段），输出=工作流最后一个节点的返回。**默认值分叉**：agent 创建（create_workflow_from_code）默认 availableInMCP:true 无需切换；UI 创建可能默认 off。**未来会话不会自动枚举工具工作流**——所以**agent 上下文文件（CLAUDE.md/AGENTS.md/GEMINI.md）登记工具名是发现机制的本体**：snippet 告诉未来会话"这个工具按名字存在"，让它去 search 而不是重新推导实现。**agent 应主动提出自己编辑上下文文件**（有 Edit/Write 工具，没理由让用户手动粘贴 snippet）——先问（是用户的配置文件）再直接改。判据：**"建好了工具"不等于"未来能用上"**——没有上下文文件登记，每个新会话都从零重新发明；与用户偏好"执行前主动注入上下文而非被动检索"同构。**提升层**：工具（两步发现协议）/ 工作流（上下文文件登记）。
- **★包装器构建协议：先问再建、先查再建、case-1 无副作用、case-2 副作用进描述**：①**建前问用户**——这会在其实例上创建带凭据的工作流，须显式 OK ②**先查现有包装器**：`search_workflows({tags:['tool']})`+能力关键词搜索，匹配就用不重复建（与用户偏好"工作任务先查现成可改"同构）③case-1（包 MCP 未暴露的 n8n API 能力：folder 删除/project 创建改名/tag 改名删除/实例元数据/凭据创建）建成**无状态可查询 utility**——取输入、调 API、返结果、无副作用；case-2（通用 agent 工具）可有正当副作用（发送/写入）但**必须在工具名与描述里显式命名**（如 Tool: send Slack message）④走完整 lifecycle：validate+test+publish，跳过=工具本身坏、表现为困惑的 tool-not-found 或空响应。不建的场景：一次性问题直接问用户、MCP 已原生暴露的能力。判据：**包装器是长期资产不是临时脚本**——查重、授权、副作用声明、 lifecycle 四件缺一即债。**提升层**：工作流（构建协议）/ 可复用 Skill（case-1/case-2 分型）。触发词：不逐个注册、search_workflows 发现、availableInMCP 过滤、execute_workflow 调用、先读 input schema、agent 创建默认 on、UI 创建默认 off、上下文文件登记、主动编辑 CLAUDE.md、先问再建、tags tool 查重、case-1 无状态、case-2 副作用进描述、validate test publish。

## r998B · Folder 管理能力边界与协议（注册态/无删除/项目只读/批量部分成功） · Pipedream 每 app 专属 MCP server 分区与凭据隔离三保证（来源：github.com/n8n-io/skills `n8n-workflow-lifecycle-official/references/FOLDER_LIMITATIONS.md` 1,716B `dc3dd131f75b` + pipedream.com/docs/connect/mcp.md 4,400B `bbb592a9b1cf`，2026-11-20 r998B 一手实拉全文实读；与 r997C case-1 能力缺口清单增量合并——那条列缺口名，本条管 folder 工具协议/注册态/部分成功/批量上限；per-app server 分区全库 0 命中）

- **★Folder 管理：注册实例才有工具、无删除 folder、项目只读、move ≤20 同项目可部分成功、按名确认非 ID**：**注册态决定能力**——registered 实例 MCP 可创建/改名/移动 folder 及移工作流；**unregistered 实例 folder 工具不存在且 n8n UI 也禁 folder→修法是注册不是手建**。**工具表**：search_folders（名→ID）/create_folder（需 projectId，可嵌套）/update_folder（项目内改名或移动）/move_workflows_to_folder（≤20 ID、同项目、folderId:"0"=根）/create_workflow_from_code folderId（需 projectId）。**无工具删除 folder；项目只读（仅 search_projects，无创建/改名项目）**。**协议**：①search_folders 查项目→多名匹配问哪个②存在→放工作流（create 时 folderId 或 move 已有）③不存在→create_folder 再放（不必交回用户）④folder 工具缺席=实例未注册→请用户注册（免费 Community 版注册在 Settings），注册前 UI 也不可用。**按 folder 名确认目的地非 ID**；move_workflows_to_folder **可部分成功→报告 failed 里的任何项**。批量：一次 ≤20 ID 且须同项目，先建 folder 一次再批量 move。判据：**"folder 工具不存在"不是 bug 是注册态**——先查注册再查权限；无删除/项目只读是能力边界不是遗漏；部分成功须显式报告 failed 不能当全成功；与 r997C case-1 缺口清单衔接：那条管"哪些能力 MCP 未暴露可包 REST"，本条管 folder 工具的具体协议与边界。**提升层**：工具（folder 能力边界）/ 工作流（注册态诊断与部分成功报告）。触发词：registered 才有 folder 工具、unregistered UI 也禁、修法是注册非手建、无删除 folder、项目只读 search_projects、move ≤20 同项目、folderId 0 根、部分成功报告 failed、按名确认非 ID、search→ask→create→place 协议。
- **★Pipedream MCP 按 app 分区：每 app 专属 server 承载 10000+ 工具，凭据隔离三保证（永不暴露模型/客户端、按用户隔离、可撤销）**：Pipedream 为 3000+ 集成 app 提供 MCP server，**每个 app 有自己的专属 MCP server**（mcp.pipedream.com/app/slack、/app/github、/app/google-sheets），工具特定于该 API——不是单一 mega-server 装全部工具。规模：3000+ app、10000+ pre-built tools、完全托管 OAuth+安全凭据存储。**凭据隔离三保证**：①**每用户凭据安全存储且与其他用户隔离**②**凭据永不暴露给 AI 模型或客户端代码**（所有请求经 Pipedream 服务器，不直连）③**可撤销访问**（用户随时撤销已连接账号）。两种使用模式：developer（把 MCP 加进你的 app/agent 代用户调工具）vs end user（在 mcp.pipedream.com 连接自己账号）。判据：**MCP 工具面按 app 分区是可扩展架构**——每 app 专属 server 让工具发现/权限/凭据按 app 边界隔离，优于 monolithic mega-server 的工具爆炸；凭据隔离三保证是托管 MCP 的安全基线（不暴露模型+按用户隔离+可撤销），与 cc 3887 Pipedream encrypted at rest scoped per project 衔接：那条管存储面，本条管 server 分区架构与运行时三保证。**提升层**：可复用 Skill（MCP 分区架构模式）/ 工具（托管 MCP 安全基线）。触发词：每 app 专属 MCP server、mcp.pipedream.com/app、10000+ 工具 3000+ app、非 mega-server 分区、凭据永不暴露模型客户端、按用户隔离、可撤销访问、developer vs end user 两模式、托管 OAuth。

## r998C · OpenAI 原生 MCP 集成契约：responses.create tools type:mcp / remote.mcp.pipedream.net/v3 / require_approval 与 header 范围（来源：pipedream.com/docs/connect/mcp/ai-frameworks/openai.md 6,239B `b199b12d4afb`，2026-11-20 r998C 一手 .md alternate 实拉全文实读；与 cc 3010/3040/3906 x-pd headers/per-user auth/v2 URL 增量合并——那条管 header 范围与身份透传，本条管 OpenAI SDK 具体集成形状/v3 端点/require_approval 设置；responses.create type:mcp 全库 0 命中）

- **★OpenAI 原生 MCP 工具调用形状：responses.create tools[{type:'mcp',server_label,server_url,headers,require_approval}]，v3 端点，header 四维范围，require_approval:'never'=自动批准须审慎**：OpenAI 提供 native MCP support；集成形状——`openaiClient.responses.create({model,tools:[{type:'mcp',server_label:appSlug,server_url:'https://remote.mcp.pipedream.net/v3',headers:{Authorization:'Bearer '+accessToken,'x-pd-project-id':...,'x-pd-environment':...,'x-pd-external-user-id':...,'x-pd-app-slug':appSlug},require_approval:'never'}],input:...})`。**工序**：pd.apps.list({q}) 找 app→取 name_slug 作 server_label→pd.rawAccessToken 取 token→externalUserId 标识用户→header 四维范围（project/environment/external-user/app-slug）限定请求。**v3 端点**（remote.mcp.pipedream.net/v3）区别于 cc 3040 记录的 v2（mcp.pipedream.net/v2）——版本演进须核对当前端点。**require_approval:'never'**=工具调用自动批准无人工门；示例用 never 但生产须按副作用风险设审批（与 si 工具审批/human-in-the-loop 衔接：never 等于放弃工具级审批门）。playground 测试流：Tools→Create→Pipedream→临时 access token→选 app→Connect。判据：**远程 MCP 集成是 header 范围+端点版本+审批策略三件契约**——不只传 token；v3≠v2 须核对；require_approval:'never' 是便利不是安全默认，副作用工具须审批门。与 cc 3906 header 范围衔接：那条管四维 header 理念，本条管 OpenAI SDK 具体形状与审批设置。**提升层**：工具（远程 MCP 客户端契约）/ 工作流（集成工序与审批策略）。触发词：OpenAI native MCP、responses.create type:mcp、server_label appSlug、remote.mcp.pipedream.net/v3、v3 区别 v2、x-pd 四维 header、require_approval never 自动批准、副作用须审批门、pd.apps.list name_slug、rawAccessToken、playground 测试流。

## r999A · Anthropic Claude MCP connector 集成契约：beta.messages.create mcp_servers type:url + authorization_token + betas 旗标 + v3 query-string 鉴权（来源：pipedream.com/docs/connect/mcp/ai-frameworks/anthropic.md 3,899B `1bd5b1f21ecf`，2026-11-20 r999A 一手 .md alternate 实拉全文实读；与 mcp r998C OpenAI responses.create 形状对照——那条管 OpenAI headers+require_approval，本条管 Anthropic beta Messages API 的不同集成形状；anthropic/beta.messages/mcp_servers/authorization_token 全库 0 命中）

- **★Anthropic Claude 经 Messages API beta 直连远程 MCP：mcp_servers[{type:'url',url,name,authorization_token}] + betas:['mcp-client-2025-04-04']，鉴权走 URL query-string 区别 OpenAI 的 headers**：Claude MCP connector 经 Messages API 直连 Pipedream remote MCP server。集成形状——`anthropic.beta.messages.create({model:'claude-sonnet-4-20250514',max_tokens,messages:[{role:'user',content}],mcp_servers:[{type:'url',url:serverUrl,name:'pipedream',authorization_token:accessToken}],betas:['mcp-client-2025-04-04']})`（Python `client.beta.messages.create(...)` 同形）。**serverUrl 用 query-string 携带四维范围**：`https://remote.mcp.pipedream.net/v3?projectId=${PIPEDREAM_PROJECT_ID}&environment=${PIPEDREAM_ENVIRONMENT}&externalUserId=${externalUserId}&app=${appSlug}`——**与 OpenAI r998C 把四维放 headers（x-pd-project-id/environment/external-user-id/app-slug）+ Authorization Bearer 不同**：Anthropic 把范围放 URL query、token 放 mcp_servers.authorization_token 字段。**betas 旗标必需**（'mcp-client-2025-04-04'）启用 MCP client 能力，走 beta 命名空间（anthropic.beta.messages 非 anthropic.messages）。**工序同 OpenAI**：PipedreamClient(projectEnvironment/clientId/clientSecret/projectId)→pd.rawAccessToken（Python pd.raw_access_token）→externalUserId 标识用户→appSlug 选 app→拼 serverUrl。判据：**同一 remote MCP server 不同宿主集成形状不同**——OpenAI=responses.create tools type:mcp+headers+require_approval；Anthropic=beta.messages.create mcp_servers type:url+authorization_token+betas 旗标+query-string 范围；照搬另一家形状会接不上；beta 旗标与命名空间是 Anthropic 特有前置。与 r998C 衔接：那条管 OpenAI 形状与审批策略，本条管 Anthropic 形状与 beta 前置，两者共用 v3 端点与 pd 取 token 工序。**提升层**：工具（Anthropic MCP 客户端契约）/ 工作流（跨宿主集成形状辨别）。触发词：Anthropic Claude MCP connector、beta.messages.create、mcp_servers type:url、authorization_token、betas mcp-client-2025-04-04、v3 query-string projectId environment externalUserId app、区别 OpenAI headers、anthropic.beta 命名空间、pd.rawAccessToken raw_access_token。

## r999B · Gemini MCP 集成是手动转换循环（无原生 MCP 支持）：MCP SDK Client+StreamableHTTP→listTools→function_declarations→callTool→functionResponse，区别 OpenAI/Anthropic 原生自动（来源：pipedream.com/docs/connect/mcp/ai-frameworks/gemini.md 8,174B `fd83275667cd`，2026-11-20 r999B 一手 .md alternate 实拉全文实读；与 mcp r998C OpenAI responses.create/r999A Anthropic beta.messages 对照——那两条管原生自动集成，本条管 Gemini 无原生支持须手动建 MCP 客户端+转换工具格式+手动调用循环；function_declarations/listTools/StreamableHTTP/callTool 循环全库 0 命中，mcp 内 gemini 字样仅指 binary 节点/GEMINI.md 上下文文件非集成形状）

- **★Gemini 无原生 MCP 支持，须手动三步：建标准 MCP 客户端→listTools 转 Gemini function_declarations→手动 callTool 循环回喂 functionResponse（区别 OpenAI/Anthropic 原生自动工具调用）**：①**建 MCP 客户端**——用标准 `@modelcontextprotocol/sdk` 的 `Client`+`StreamableHTTPClientTransport(new URL('https://remote.mcp.pipedream.net/v3'),{requestInit:{headers:{Authorization:'Bearer '+accessToken,'x-pd-project-id':...,'x-pd-environment':...,'x-pd-external-user-id':...,'x-pd-app-slug':appSlug}}})`→`mcpClient.connect(transport)`（header 四维同 OpenAI，但经 MCP transport 而非原生 tools 字段）。②**工具格式转换**——`mcpClient.listTools()` 取 tools→map 成 Gemini function calling 格式 `function_declarations:[{name:tool.name,description:tool.description,parameters:tool.inputSchema}]`→`genAI.getGenerativeModel({model:'gemini-pro',tools:geminiTools,systemInstruction})`（systemInstruction 注入当前日期/时区）。③**手动调用循环**——`chat.sendMessage(userMessage)`→`response.functionCalls`→逐个 `mcpClient.callTool({name:functionCall.name,arguments:functionCall.args})`→收集 functionResults（错误也包 {error:String(error)}）→`chat.sendMessage([{functionResponse:{name,response}}])` 回喂→finally `mcpClient.close()`。**Python 路径不同**：`fastmcp.Client({mcpServers:{pipedream:{transport:'http',url:v3,headers:{...}}}})`，`async with mcp_client`→`genai.types.GenerateContentConfig(temperature=0,tools=[mcp_client.session],system_instruction)`→`client.aio.chats.create(model,config)`→`chat.send_message` **自动工具调用**（fastmcp session 直接作 tools，无需手动循环）。**appSlug 可逗号分隔多 app**（'gmail,google_calendar'）。判据：**同一 remote MCP server 三家集成形状三档**——OpenAI=responses.create tools type:mcp 原生自动；Anthropic=beta.messages.create mcp_servers 原生自动+betas 旗标；Gemini=无原生→JS 手动 MCP SDK+listTools 转换+callTool 循环（Python fastmcp tools=[session] 才自动）；照搬原生形状到 Gemini 接不上，JS 须自建循环。与 r998C/r999A 衔接：那两条管 OpenAI/Anthropic 原生形状，本条管 Gemini 手动转换循环，三者共用 v3 端点+pd 取 token+四维范围。**提升层**：工具（Gemini MCP 客户端契约）/ 工作流（手动工具调用循环）。触发词：Gemini 无原生 MCP、StreamableHTTPClientTransport requestInit headers、mcpClient.listTools、function_declarations name description parameters inputSchema、getGenerativeModel tools、response.functionCalls、callTool name arguments args、functionResponse 回喂、mcpClient.close、Python fastmcp tools=[session] 自动、appSlug 逗号多 app、gemini-pro/gemini-2.0-flash-exp、区别 OpenAI Anthropic 原生。

## r999C · Connect Link 操作增量：4 小时过期 / connect_link_url 从 token 响应提取 / success·error_redirect_uri / 适用无 JS·iFrame 或 email·SMS（来源：pipedream.com/docs/connect/managed-auth/connect-link.md 2,032B `7d12a61311fd`，2026-11-20 r999C 一手 .md alternate 实拉全文实读；与 mcp368 缺凭据返回 Connect Link 授权 URL 增量合并——那条管"失败结果带修复入口"理念与 URL 形态，本条管 Connect Link 生成工序/时效/重定向/适用场景具体操作；4 小时过期/connect_link_url 提取/success_redirect_uri/error_redirect_uri/无 JS iFrame 全库 0 命中）

- **★Connect Link 生成与时效契约：Pipedream 托管页无需前端实现，URL scoped 端用户 4 小时过期；token 响应提取 connect_link_url 再追加 app 参数；success/error_redirect_uri 控制完成后跳转**：①**适用场景**——前端**不能执行 JavaScript 或开 iFrame**，或想**经 email/SMS 发 URL** 让用户连账户时用 Connect Link（区别 token 自管连接流在 app UI 内）；URL 打开 Pipedream 托管页引导用户走完账户连接流。②**时效与范围**——URL **scoped 到特定端用户、4 小时过期**（与 Connect token 4h 单次一致，衔接 ed r999B）。③**生成工序**——先为用户 generate token→**从 token 响应提取 `connect_link_url`**→**返回用户前在 query string 末尾追加 `app` 参数**：`https://pipedream.com/_static/connect.html?token={token}&connectLink=true&app={appSlug}`→redirect 用户或经 email/SMS 发送。④**成功/错误重定向**——token 创建时定义 `success_redirect_uri` 与 `error_redirect_uri`，用户完成连接流（或出错）后自动跳转；**缺省时 Pipedream 跳转到其托管的 success/error 页**。判据：**Connect Link 不是"随便给个 URL"**——须从 token 响应提取 connect_link_url（不是自己拼）、追加 app 参数指定连哪个 app、4h 内有效过期须重生成；无前端能力（JS/iFrame）或异步渠道（email/SMS）才选 Link 而非 token 自管流；redirect_uri 不设则落 PD 托管页（用户体验不可控）。与 mcp368 分工：那条管"缺凭据时工具结果带 Connect Link 修复入口"的理念与 ctok_ URL 形态，本条管"Link 生成工序/4h 时效/redirect 控制/适用场景"操作细节。**提升层**：工具（Connect Link 契约）/ 工作流（无前端账户连接流程）。触发词：Connect Link 托管页无前端、不能 JS iFrame、email SMS 发 URL、scoped 端用户 4 小时过期、connect_link_url 从 token 响应提取、追加 app 参数 appSlug、connect.html token connectLink=true app、success_redirect_uri error_redirect_uri、缺省 PD 托管 success error 页、区别 token 自管 app UI 流。

## r1000A · Connect OAuth Clients 能力矩阵与自定义 client 契约：官方 client 两禁区（取凭据/调 workflow）、oauthAppId 注入两入口、secret write-only、scopes 三字段（来源：pipedream 官方文档 `connect/managed-auth/oauth-clients.md` 7,016B `049a2eec0394`，2026-11-21 r1000A 一手实拉逐串命中 `Retrieve user credentials ❌ Pipedream ✅ Custom` / `Invoke workflows ❌ ✅` / `oauthAppId` / `The client secret is write-only` / `additional_scopes`；oauthAppId/oauth_apps/oa_/write-only 全库 0 命中——ed5845/6639 client secret 命中均指 Teams 联邦认证无关；environments.md `a56578b3b849` 与 r993B 同哈希纯重复不落）

- **★官方 OAuth client 不是全功能替身：能力矩阵四操作两禁区——取回用户凭据与触发 workflow 必须自定义 client；预建工具与 API Proxy 两者皆可**：Pipedream 两类 app——key-based（静态凭据，PD 安全存储经 API 暴露）与 OAuth（PD 托管授权流保证 access token 常新）。默认用 PD 官方 OAuth client 快速起步，但**四操作矩阵**：①Retrieve user credentials（从 PD API 取端用户凭据到自己 app 用）——PD 官方 ❌ / 自定义 ✅；②Invoke workflows（触发 PD workflow 用端用户已连账户）——❌ / ✅；③Embed prebuilt tools（agent 直跑 action/部署 trigger）——✅ / ✅；④Proxy API requests（免管 auth 代调任意集成 API）——✅ / ✅。**任何支持的 OAuth app 永远可用自己的 client**；能否用 PD client 上生产取决于用例（矩阵即判据）。判据：**"用官方 client 就行"要先对照要做的操作**——想拿凭据到自己代码里用、或想触发 workflow，官方 client 直接不支持，架构选型时就得建自定义 client，不是上线后才发现。**提升层**：工具（OAuth client 能力矩阵）/ 工作流（集成架构选型）。
- **★自定义 client 三件契约：oauthAppId 两入口注入、API 创建返回 oa_ ID+专属 redirect_uri 须注册回第三方、client secret write-only 更新留空即保留**：①**注入**——前端 SDK `pd.connectAccount()` 带 `oauthAppId`；Connect Link 则把 `oauthAppId` 拼进 URL（两入口都别漏，漏了走官方 client）。②**API 管理**——`client.oauthApps.create({app:'servicenow',name,clientId,clientSecret})`（POST /v1/connect/{project_id}/oauth_apps）→返回 `oa_` ID + **该 client 专属 redirect_uri，须注册到第三方 app** 才能跳回 PD；app 须启用 custom OAuth clients。**两组凭据别混**：create 传的 clientId/clientSecret 是**第三方 app 发给你的**；SDK 构造器传的是**你的 Pipedream OAuth 凭据**。**归属与可见性**：client 归 workspace 或 project 所有，列 project 的 clients 会返回 project 自有+父 workspace 的。③**secret write-only**——PD 永不在响应里回传 client secret；**更新时传空值=保留现有 secret**（不是清空）。④**scopes 三字段**——List/Retrieve apps 返回 `scopes`（无 oauth_scope_profile 时请求的）、`additional_scopes`（伴随请求但用户可不授予，无则 null）、`scope_labels`（两列表显示名，缺省 Scopes/Additional scopes）。判据：**redirect_uri 是 per-client 的不是全局的**——建了自定义 client 不去第三方注册它的 redirect_uri，授权回跳直接断；secret write-only 意味着创建时没存就再也拿不到（同 si r999C signing key 一次性纪律）；更新传空≠删除。与 mcp r999C Connect Link 分工：那条管链接生成工序与时效，本条管 oauthAppId 注入与 client 生命周期。**提升层**：工具（自定义 OAuth client 契约）/ 工作流（凭据一次性保存纪律）。触发词：官方 client 能力矩阵、Retrieve credentials 须 custom、Invoke workflows 须 custom、prebuilt tools proxy 皆可、key-based vs OAuth、oauthAppId connectAccount、Connect Link URL oauthAppId、oauthApps.create oa_、redirect_uri 注册第三方、两组凭据第三方 vs PD、workspace project 归属父级可见、secret write-only 更新留空保留、scopes additional_scopes scope_labels、oauth_scope_profile。

## r1000B · App Overrides 管理员预配 custom fields：cfmap 一次定义端用户免填、不需要 OAuth client、o_/proj_ 归属与父 workspace 可见（来源：pipedream 官方文档 `connect/managed-auth/app-overrides.md` 9,244B `864240893530`，2026-11-21 r1000B 一手实拉逐串命中 `cfmap` / `An override doesn't need an OAuth client` / `o_ Workspace / proj_ Project` / `project's own overrides and those of its parent workspace`；cfmap/app override 全库 0 命中——ed6674 toolOverrides 指 OpenClaw 无关；files.md `08566c8db794` 与 r998C 同哈希纯重复不落）

- **★App Overrides 把"端用户不知道/不该填"的 app 配置上收给管理员：cfmap 预定义 custom fields，连接时只问剩余字段**：①**解决的问题**——ServiceNow 连接要 instance name（https://dev123.service-now.com 的 dev123），端用户常因权限/技术背景没有该信息、易填错（typo/错 host）、管理员无法保证全员同配置；override 让 admin 定义一次，端用户连接时 PD 读预定义值、**只问剩余字段**再走连接流。②**四字段契约**——`app`（必填，如 servicenow）、`name`（必填，**per owner 唯一**）、`cfmap`（必填，custom fields 键值映射）、`oauth_app_id`（可选，挂自定义 OAuth client；**省略则用 app 默认认证**——PD 官方 client 或 API key 字段）。③**不需要 OAuth client**——override 对 key-based 与 OAuth app 都可用；挂 client 是可选增强不是前置（app 须启用 custom OAuth clients 才能挂）。④**归属与可见性**——owner_id 前缀 `o_`=workspace、`proj_`=project；**列 project 的 overrides 返回 project 自有+父 workspace 的**（同 r1000A OAuth clients 归属规则）；override 名 per owner 唯一。判据：**"连接表单字段太多用户填不对"不是 UX 问题而是配置归属问题**——组织级已知值（instance/域名/租户）该上收 admin 一次定义，别指望每个端用户填对；cfmap 与 oauth_app_id 解耦——预配字段不必先建 OAuth client；父 workspace override 自动对 project 可见，别在 project 重复建同名配置。与 r1000A OAuth clients 分工：那条管授权 client 生命周期，本条管 custom fields 预配与连接表单裁剪；与 ed r1000A custom_fields_json 衔接：那条管字段定义与 proxy 模板渲染，本条管字段值的管理员预配。**提升层**：工具（App Overrides 契约）/ 工作流（组织级配置上收模式）。触发词：app override cfmap、ServiceNow instance name 端用户不知道、admin 定义一次只问剩余字段、name per owner 唯一、oauth_app_id 可选省略用默认认证、不需要 OAuth client key-based 也可、o_ workspace proj_ project、父 workspace overrides 可见、custom fields 预配。

## r1001A · OAuth client 第二认证形态 private_key_jwt：私钥不出域、aud 必须是 issuer 不是 token URL、jti 一次性重试必须重签、双公钥零停机轮换（来源：pipedream 官方文档 `connect/api-reference/authentication.md` 22,393B `c5516d39d715` Private key JWT/Rotate keys/Errors 节，2026-11-21 r1001A 一手实拉逐串命中 `The token endpoint URL is not accepted` / `Each assertion can be used only once` / `Sign a new assertion for every token request, including retries` / `up to two public keys`；private_key_jwt/client assertion/jti 全库 0 命中——skills-security-check480 是 Windmill HSM 签名面无关；与 mcp r1000A OAuth client 能力矩阵分工：那条管 client 能做什么，本条管 client 怎么向 PD 证明自己）

- **★client 认证二选一：client secret（共享密钥）或 public key（私钥 JWT）——私钥永不出你的基础设施，不存在共享 secret**：创建 client 时在 UI 选定形态；**一个 client 只能用一种凭据，secret 与私钥同传直接报错**。public key 形态下服务器用私钥签短时 JWT（client assertion）换 access token：**alg 由密钥类型定**（EC→ES256、RSA→RS256，须与注册公钥匹配）；SDK 传 private.pem 内容或 JWK 即可（Java 须未加密 PKCS#8 PEM；Python 装 `private-key` extra；环境变量 `PIPEDREAM_PRIVATE_KEY`）；`kid` 可选（不传则 PD 逐把试该 client 的公钥），轮换期建议显式传。判据：**"没有共享 secret"是结构性安全增益**——泄露面从"两端都存同一份 secret"缩为"只有你持有私钥"；与 skills-security-check HSM 签名实证同一判据（能用≠能读），本条是托管 API 侧的现成实现。**提升层**：工具（private_key_jwt 认证契约）。
- **★自签 assertion 五处硬校验：aud=issuer 字符串、jti 一次性、exp≤1h、不带 secret/Authorization 头、重试必须重签**：①**aud 必须是 `https://api.pipedream.com`（issuer 标识），token endpoint URL 不被接受**——很多 OAuth 库默认把 aud 设成 token URL（Authlib 须 `PrivateKeyJWT("https://api.pipedream.com")` 而 fetch_token 仍指 /v1/oauth/token；Spring 用 jwtClientAssertionCustomizer），这是 private_key_jwt 对接最高频翻车点。②**iss 与 sub 都是你的 client ID**；exp 最长 1h、建议 60s；iat/nbf 不得在未来；时钟容差 30s。③**jti 每次唯一（如 UUID），每份 assertion 只能用一次——包括重试在内每次 token 请求都要新签**；503 temporarily_unavailable 按 Retry-After 等待后**用新签的 assertion** 重试，复用旧 assertion 必被拒。④请求带 `client_assertion_type=urn:ietf:params:oauth:client-assertion-type:jwt-bearer`，**不得同时带 client_secret 或 Authorization 头**（带了=400 invalid_request）。⑤错误三分：400 invalid_request=请求构造错（类型错/参数重复/凭据进 query string/混带 secret）；401 invalid_client=assertion 被拒（查 alg/kid/iss/sub/aud/exp/jti 重用，public-key client 发 secret 也是这个码）；503=PD 侧暂时无法校验可重试。判据：**"重试"在一次性凭据体系里=重新生成凭据再试**——把 jti 一次性 assertion 当可重放 token 缓存重发，是 401 的隐蔽来源；aud 校验先于一切业务逻辑，库默认值不可信。**提升层**：工具（assertion 构造校验清单）/ 工作流（重试即重签纪律）。
- **★双公钥零停机轮换四步：加新钥→带 kid 部署→看 Last used 停更→删旧钥；Last used 更新粒度≤10 分钟**：一个 client 最多同时挂两把公钥、至少保留一把。工序：生成新钥对→Manage keys 粘贴新公钥 Add key→部署新私钥并在 assertion 头显式设新钥的 kid→**等旧钥 Last used 不再更新**再删旧钥。注意 **Last used 至多每 10 分钟更新一次**——刚切完立刻看 Last used 判断"旧钥没流量"会误判，至少观察一个更新周期以上。判据：**轮换的安全窗口由观测粒度决定**——"Last used 停了"要等粒度周期过去才算证据；kid 在轮换期从可选变必选（不传则服务端逐把试，掩盖哪把在服务的事实）。**提升层**：工作流（零停机密钥轮换工序）。触发词：private_key_jwt、client assertion、aud issuer 不是 token URL、Authlib PrivateKeyJWT、Spring jwtClientAssertionCustomizer、jti 一次性重试重签、ES256 RS256 密钥类型、kid 可选逐把试、exp 60s 时钟容差 30s、secret 私钥互斥、400 invalid_request 401 invalid_client 503 新 assertion、双公钥轮换、Last used 10 分钟粒度、PIPEDREAM_PRIVATE_KEY、private-key extra、PKCS#8。

## r1002A · Connect token 级 app 钉扎：CreateTokenOpts.app_id/oauth_app_id 是第三注入入口——服务端发 token 时即解析官方 client 并把链接钉到该 client 的 OAuth 流页面 host（来源：pipedream 官方文档 `connect/api-reference/create-connect-token.md` 9,816B `fc1bc1ef01dc`，2026-11-21 r1002A 一手实拉逐串命中 `app_id ... resolves the app's official OAuth client for your workspace (when it has one) and pins the link to the host serving that client's OAuth flow pages` / `oauth_app_id ... overrides app_id's resolution`；与 mcp r1000A oauthAppId 两入口增量合并——那条管前端 connectAccount/Link URL 两入口，本条补服务端 token 创建第三入口+host 钉扎语义+优先级，增量>40%）

- **★app 钉扎三入口齐了：前端 connectAccount(oauthAppId) / Link URL 拼参 / 服务端 CreateTokenOpts.app_id·oauth_app_id——第三入口在发 token 时就定死用哪个 client、哪个 host**：`app_id`（app ID 或 name slug）→解析该 workspace 的官方 OAuth client（若有）并**把 Connect Link 钉到承载该 client OAuth 流页面的 host**；`oauth_app_id` 直接指定具体 client，**覆盖 app_id 的解析结果**。判据：**钉扎不只是"选 client"还是"选 host"**——授权页由哪个 host 承载在 token 创建时已定，前端再拼 app 参数改不了已钉扎的 token；三入口优先级：oauth_app_id > app_id 解析 > 默认官方 client；**服务端入口适合"后端知道该用哪个 client"的场景**（如按租户选 BYOA client），不必把选择权暴露给前端；与 r1000A 分工：那条管 client 生命周期与前端注入，本条管 token 级钉扎与 host 语义。**提升层**：工具（token 创建契约）/ 工作流（多 client 路由）。触发词：CreateTokenOpts app_id、oauth_app_id 覆盖解析、第三注入入口、服务端钉扎、pins the link to host、OAuth 流页面 host、name slug 解析官方 client、token 级选 client、前端拼参改不了已钉扎。

## r1002C · remote options 检索契约增量：query 搜索过滤+page/prev_context 游标分页+blocking/202 异步双模（来源：pipedream 官方文档 `connect/api-reference/configure-action-prop.md` 13,863B `6e8f0fb5146a` ConfigurePropOpts schema，2026-11-21 r1002C 一手实拉逐串命中 `query: Search query for filtering options` / `page: Page number for paginated results` / `prev_context: Previous context for pagination` / `blocking: Whether this operation should block until completion` / `202 Async operation started`；与 mcp374 r994A 增量合并——那条管 configure 累积态/reloadProps/dyp_ 重建，本条补 remote options 的检索/分页/异步面，增量>40%）

- **★remote options 不是"一次全量返回"：query 搜索过滤+page/prev_context 分页+blocking/202 异步——大选项集要当检索接口用**：ConfigurePropOpts 除 id/external_user_id/prop_name/configured_props/dynamic_props_id 外，带 **query**（搜索词过滤候选）、**page**（页码）、**prev_context**（上页上下文游标）、**blocking**（布尔：true 阻塞到完成返回 200，false/缺省可返回 202 异步启动）。判据：**"列频道/列仓库"类 remoteOptions 可能成千上万**——不传 query 全量拉既慢又超上下文，按用户输入传 query 过滤；分页用 prev_context 续拉不是 offset 思维；**202≠失败**——异步启动要轮询/等待完成再取选项，把 202 当错误重试会重复触发配置；blocking=true 适合选项少要同步拿，false 适合大集合异步；与 mcp374 分工：那条管"配置会话累积态与 schema 重建"，本条管"单次 options 检索的过滤/分页/异步契约"。**提升层**：工具（动态选项检索契约）/ 工作流（大选项集按需过滤）。触发词：query 搜索过滤、page prev_context 分页、blocking 布尔、202 异步启动非失败、remoteOptions 大集合、轮询取选项、ConfigurePropOpts、options 当检索接口。

## r1002C · app 元数据契约：auth_type 三分（keys/oauth/none）、id 仅 OAuth app 有、oauth_app_id 是官方 client 发现桥、scope_profiles 固定三档 enum、null≠absent（嵌入资源省略字段）（来源：pipedream 官方文档 `connect/api-reference/retrieve-app.md` 9,804B `8817b01c62ed` App schema，2026-11-21 r1002C 一手实拉逐串命中 `auth_type enum keys/oauth/none` / `id: Only applies for OAuth apps` / `oauth_app_id: ID of the app's Pipedream official OAuth client ... Useful for retrieving the OAuth client's client_id and redirect URI` / `scope_profiles name enum read_only/read_write/admin` / `null when the app doesn't use OAuth ... Absent when the app is embedded in another resource, such as an account`；auth_type/app.id OAuth-only/null vs absent 全库 0 命中——ed r568C 管 scope_profiles 概念分档、mcp r1000A 管 scopes 三字段定义与 oauthAppId 注入，本条补 app 元数据的类型判别/标识不对称/发现桥/固定 enum/缺省语义，增量>40%）

- **★auth_type 三分决定连接流形态：keys（自定义字段/API key）/oauth（OAuth 流）/none（无认证）——先读 auth_type 再选连接工序**：App.auth_type（nullable enum）。判据：**"连个 app"不是一种流程**——keys 类走 custom_fields 填值（衔接 ed r1000A custom_fields_json 模板），oauth 类走授权流（Connect Link/token），none 类跳过账户连接（同 native trigger 无 auth）；拿到 app 元数据先看 auth_type 决定前端展示哪种连接 UI，别给 keys 类 app 弹 OAuth 窗。
- **★标识不对称：app.id 仅 OAuth app 有（nullable），keys/none 类只有 name_slug——引用 app 一律用 name_slug 别依赖 id**：id 字段描述明示 "Only applies for OAuth apps"。判据：**name_slug 是通用稳定标识，id 是 OAuth 子集才有**——用 id 做 key 会在非 OAuth app 上拿到 null；与 r1002C 组件 key 迁移同构：人类可读 slug 比实例 ID 可靠。
- **★oauth_app_id 是 app→官方 OAuth client 的发现桥：从 app 元数据拿 oauth_app_id，再调 Retrieve OAuth client 取 client_id/redirect_uri**：app.oauth_app_id（nullable）=该 app 的 PD 官方 client ID（无 OAuth 或无官方 client 则 null）。判据：**要自定义授权页/注册 redirect_uri 时不必盲搜 client**——app 元数据直接给 oauth_app_id 桥接过去；与 mcp r1000A oauthAppId 注入分工：那条管"往连接流里注入哪个 client"，本条管"从 app 发现官方 client ID"；null 意味着该 app 无官方 client（须自建 BYOA client 或走 keys）。
- **★scope_profiles 是平台固定三档 enum（read_only/read_write/admin）+每档带实际 upstream scopes 数组；连接时把档名传回 oauth_scope_profile 参数**：app.scope_profiles（required 数组，未定义则空）每项 {name: enum, scopes: string[]}；name 是固定三值不是自定义字符串。判据：**"按用途分档"落到平台是固定三档**（ed r568C 概念→本条具体 enum）；选档后把 name 作为 oauth_scope_profile 传回 OAuth 流启动，平台按该档的 scopes 数组请求授权；空数组=该 app 不支持分档只能全量 scopes；与 si r1002A 渐进授权衔接：profile 是请求侧分档，allow_progressive_scopes 是授予侧可少授，两者正交。
- **★null≠absent：scopes/additional_scopes/scope_labels 为 null=app 不用 OAuth 或无官方 client；字段整个缺席=app 被嵌入另一资源（如 account）——读元数据先分清"没有"与"没给"**：官方描述区分 null（语义性无）与 absent（上下文性省略）。判据：**"字段没返回"不一定是"app 无 OAuth"**——嵌入在 account 里的 app 对象省略这些字段，要取全量元数据须单独 retrieve-app；把 absent 当 null 会误判 app 认证类型；与 si r1001C 用量 null≠0 同构：**缺省语义要按字段逐个核，不能统一当"无"**。**提升层**：工具（app 元数据 schema）/ 工作流（连接流选型+client 发现+缺省语义判读）。触发词：auth_type keys oauth none、id 仅 OAuth、name_slug 通用标识、oauth_app_id 发现桥、Retrieve OAuth client、scope_profiles read_only read_write admin 固定 enum、oauth_scope_profile 传回、空数组不支持分档、null vs absent、嵌入 account 省略字段、retrieve-app 取全量。

## MCP 服务器双 URL 作用域隔离：platform URL 跨项目+ap_set_project_context 选项目 vs project URL 单项目钉死，MCP Tool 触发器只在 project URL 暴露（r1003C，来源：Activepieces 官方《MCP Server》mcp/overview.md 5130B a9c4cfe4bc56 2026-11-21 实拉，全库 0 命中——ed639 管凭据永不返回/ap_setup_guide，本条管"连接 URL 的作用域隔离与工具暴露面"；与 §Connect token 作用域 r1002A 分工——那条管 token 级 app 钉扎，本条管 MCP 服务器 URL 级项目钉扎）
- **两种 URL 两种作用域**：①`https://instance/mcp/platform`——**到达你能打开的每个项目**，客户端用 `ap_set_project_context` 选当前项目（一次连接可切换多项目）；②`https://instance/mcp`——**只连一个项目**，sign-in 页问连哪个项目（连接即钉死单项目）。**判据：MCP 连接的作用域由 URL 路径决定不是由 token 决定**——platform URL=多项目会话（需显式 set context 切换），project URL=单项目隔离（登录时选定）；给 AI 客户端配 MCP 时，要单项目隔离用 /mcp，要跨项目操作用 /mcp/platform 并理解 ap_set_project_context 是切换闸。
- **MCP Tool 触发器的 flow 只在 project URL 暴露为工具**：原文"Flows that start with the MCP Tool trigger show up as tools only on this project URL"。**判据：自定义工具暴露面绑定单项目 URL**——把 flow 变成 MCP 工具（MCP Tool 触发器）后，它只在 /mcp（project URL）可见，不在 /mcp/platform 跨项目面；要让 AI 客户端调到自定义 flow 工具，必须连 project URL 而非 platform URL。这是工具发现面的作用域约束，配错 URL 会"工具不存在"。
- **每次调用跑在一个项目里带你的角色**：原文"each call runs in one project with your role there: the project chosen at sign-in for /mcp, or the one selected with ap_set_project_context for /mcp/platform"。**判据：MCP 调用不是全局权限是项目级角色**——platform URL 下 ap_set_project_context 选的项目决定该次调用的角色权限；切项目=切权限上下文，别以为 platform 连接是超级权限。
- **提升层**：工具 / 工作流（MCP 连接作用域治理）。触发词：mcp/platform 跨项目、mcp 单项目、ap_set_project_context 选项目、sign-in 问连哪个项目、MCP Tool 触发器只在 project URL 暴露、自定义 flow 工具发现面、URL 路径决定作用域、每次调用项目级角色、切项目切权限、配错 URL 工具不存在。

## r1004A · 读改分离契约：概览工具截断是设计不是缺陷，改前必须走全量读工具（来源：activepieces 官方文档 `mcp/tools.md` 30,562B `66ddbeea0faa`，2026-11-21 r1004A 一手实拉逐串命中 `ap_flow_structure which truncates code to 300 characters` / `Returns untruncated content` / `always call ap_read_step_code before modifying a code step` / `ap_flow_structure truncates piece input`；全库"300 字符/untruncated/读改分离"0 命中）
- **★概览与全量是两套工具，拿概览产物去改配置=按截断世界编辑**：`ap_flow_structure` 给步骤树/配置状态/路由分支/合法插入点，但 **CODE 步骤源码截断到 300 字符、piece input 也截断**——它是"看结构"的工具不是"读配置"的工具。改 CODE 步骤前必须 `ap_read_step_code`（全量源码+package.json+input mappings），改任何步骤（含 trigger）前必须 `ap_read_step_settings`（全量 piece input/loop items/router branches/error handling）。判据：**"我看过 structure 了"不等于"我读过要改的那段"**——截断概览用于定位，全量读用于编辑，两步不可互替；通用化：任何"列表/概览接口带截断"的平台，编辑路径都要先问"这个接口给的是全量吗"。**提升层**：工具（读改分离契约）/ 工作流（定位→全量读→改）。触发词：ap_flow_structure 截断 300 字符、ap_read_step_code 全量源码、ap_read_step_settings 全量配置、改前必读全量、概览不等于配置、untruncated、读改分离。

## r1004A · 校验两面：单步字段级 dry-run 与 folderName 跨流方案校验（来源：activepieces 官方文档 `mcp/tools.md` `66ddbeea0faa`，2026-11-21 r1004A 一手实拉逐串命中 `Validate a step configuration before applying it. Returns field-level errors without modifying any flow` / `Pass folderName instead to validate every flow in a folder and the links between them: Call Flow targets and inputs, and the tables and fields` / `Pass exactly one of flowId or folderName`；全库"folderName/跨流校验/validate_step_config"0 命中）
- **★校验有不改动的 dry-run 形态，且校验单元可以升到"方案"级**：①`ap_validate_step_config` 在应用前校验单步配置（PIECE_ACTION/PIECE_TRIGGER/CODE/LOOP_ON_ITEMS/PROCESS_IN_BATCHES/ROUTER），返回**字段级错误且不修改任何 flow**——把"配错→发布→运行失败"的反馈环前移到配置期。②`ap_validate_flow` 传 `flowId` 验单流结构（步骤合法性/模板引用/空分支）；传 `folderName` 则验**整个文件夹的方案**：所有流+**流间链接**（Call Flow 的目标与输入、Tables 步骤与表触发器引用的表和字段是否存在）——单流各自合法≠方案合法，跨流引用断裂只有方案级校验能抓。③两参数互斥（exactly one）。判据：**多流方案的验收单元是文件夹不是单流**——改了一个被 Call Flow 引用的流/删了一个表字段，要跑方案级校验而不是只验改动的那条；与 ed 发布契约分工：那条管发布状态机，本条管发布前的结构校验面。**提升层**：工具（dry-run 校验契约）/ 工作流（方案级验收）。触发词：ap_validate_step_config 字段级不改 flow、ap_validate_flow folderName、跨流链接校验、Call Flow 目标输入、Tables 字段引用、单流合法不等于方案合法、flowId folderName 互斥。

## r1004A · 动态选项两契约：级联链一次解析+label≠value；发现参数按模式静默失效（来源：activepieces 官方文档 `mcp/tools.md` `66ddbeea0faa`，2026-11-21 r1004A 一手实拉逐串命中 `ap_resolve_property_chain ... resolves each property sequentially, feeding each selected value into the next` / `stops and returns options when it hits a property without a selectedValue` / `max 10` / `Always pass the value when configuring a step — never use the label` / `only applies to searchQuery mode` / `only applies to pieceNames mode`；与 mcp374/r1002C 分工——那两条管 pd configure 累积态与 remote options 检索分页，本条管 ap 链式解析工具与模式限定参数，增量>40%）
- **★级联下拉用链式工具一次解析，且配置恒传 value 不传 label**：①`ap_resolve_property_chain` 把 Spreadsheet→Sheet→Columns 类级联字段按序解析，前一级的 selectedValue 喂给下一级；**遇到没有 selectedValue 的属性就停下返回该级选项**（max 10 级）——已知值传 selectedValue、未知值留空让工具停在那里，比多次单字段往返省调用且不会漏依赖。②每个选项是 `{label: 人读名, value: 内部 ID}`，**配置步骤时永远传 value**（如 channel 传 "C1234567890" 不传 "general"）——label 是显示层，value 才是契约层；与 ed9386 n8n"操作显示名≠内部值"同族不同面：那条管操作名，本条管下拉选项值。③`ap_research_pieces` 的参数**按模式静默限定**：includeActions/includeTriggers/categories/suggestionType/locale 只在 searchQuery 模糊模式生效；forIntent（返回 AI 排序的 recommendedActions）只在 pieceNames 精确模式生效——**在错误模式里传这些参数不报错、直接被忽略**。判据：**"参数传了没效果"先查它属于哪个模式**——模式限定参数是静默失效不是显式拒绝，调用前按模式核对参数面；级联字段别逐级手工往返，链式工具把"已知值喂入+未知值停下"做成一次调用。**提升层**：工具（链式解析与选项值契约）/ 工作流（模式限定参数核对）。触发词：ap_resolve_property_chain、selectedValue 喂入、遇缺停下、max 10、label value 恒传 value、C1234567890 非 general、ap_research_pieces、searchQuery pieceNames 双模式、forIntent recommendedActions、参数模式限定静默忽略。

## r1005A · 输出展示契约：展示标签与引用路径分离，UUID 键稳定不随改名断链（来源：activepieces 官方文档 `build-pieces/piece-reference/output-schema.md` 4,639B `56054c19e995`，2026-11-21 r1005A 一手实拉逐串命中 `The expression path is never affected` / `labelKey` / `dynamicKey` / `itemLabel` / `the key stays stable even if the name changes in the external system, so existing automations never break`；对 r1004A label≠value 的输出侧延展——那条管输入选项恒传 value，本条管输出展示层机制，0 命中新增量）
- **展示层纯增量、引用层零影响**：outputSchema 同时驱动 Smart Output Viewer（测试步/运行详情）与 Data Selector（变量选择器）两个展示面，但**从不改变自动化里的表达式路径**。字段支持 key/label/value 路径覆写/format 枚举（email、url、date、datetime、number、boolean、image、html、currency、filesize、duration）/children/listItems 嵌套。
- **labelKey 只改看不改引**：对 UUID/slug 键对象（`dynamicKey:true`）或记录数组（listItems），用 `labelKey` 指向**每个条目内部**的属性做展示名（支持嵌套路径如 `profile.fullName`）；插入的表达式仍引用不透明键 `step_1['boards']['3f2504e0-...']`——**外部系统改名，既有自动化永不因此断链**。判据：**引用用稳定不透明键、展示用人类标签，两层永不互相替代**（与 r1004A 输入侧"恒传 value 不传 label"同构，本条是输出侧）。
- **顶层数组与回退**：action 返回顶层数组时 fields 描述**单个 item** 并应用于每个元素；`itemLabel` 模板（如 `'{key}: {fields.summary}'`）按 item 解析 `{dotPath}` 占位符；label 解析为空回退 `Item N`；插入表达式仍是索引 `step_1[0]`。labelKey 只作用于展开字段列表视图，表格视图表头取自属性键。
- **提升层**：工具 / 可复用 Skill。触发词：outputSchema 展示契约、展示与引用分离、expression path never affected、labelKey 条目内属性、dynamicKey UUID 展示名、改名不断链、稳定不透明键、itemLabel 模板 dotPath、顶层数组 fields 描述单 item、空标签回退 Item N、format 枚举、value 路径覆写、表格视图表头取键。

## r1005B · embeddable MCP 双轨授权与三级票据寿命：quick token vs OAuth refresh、authRequestId 10 分钟、redirect 手动读（来源：activepieces 官方文档 `embedding/embeddable-mcp.md` 7,672B `b3b4022be169`，2026-11-21 r1005B 一手实拉逐串命中 `generateMcpToken` / `works for 15 minutes` / `authRequestId only lasts 10 minutes` / `redirect: 'manual'` / `The access_token works for 15 minutes; the refresh_token gets you new ones and can be turned off anytime` / `Use the same redirect_uri everywhere`；与 av r542A 分工——那条管"15 分钟票被 2 小时回合复用"寿命匹配事故，本条管嵌入场景双轨选型与完整授权工序；与 cc1640 OWASP PKCE 理念分工——那条管理念清单，本条管具体 API 形状，增量>60%）
- **双轨选型判据**：你的 app 自己持 MCP 客户端且用户已经 SDK 登录→`generateMcpToken()` 前端直取（复用 embed session，无 app 注册/无 PKCE/无弹窗），token 按 embed JWT 的 externalProjectId 限定到该用户项目、15 分钟寿命、到期再调一次；独立第三方 app 要长期可撤销访问→走 OAuth 全流程（返回 refresh_token）。判据：**"谁持客户端、要不要可撤销"决定走哪轨**——给已登录嵌入用户上完整 OAuth 是多余摩擦，给第三方发 quick token 则丢了撤销能力。
- **三级票据寿命阶梯**：authRequestId **10 分钟**（弹窗展示前才生成）→ access_token **15 分钟** → refresh_token 长期但**可随时 revoke 关停**。每级寿命匹配其消费场景：请求 id 只活到弹窗点击、访问票只活一轮工具调用窗口、刷新票才是长期授权载体。
- **/authorize 是重定向不是数据接口**：`fetch(..., {redirect:'manual'})` 读 Location 头里的 authRequestId，**不要跟随重定向**；PKCE S256（45 随机字节 base64url verifier→sha256 challenge）；register/authorize/token 三处 **redirect_uri 必须完全一致**否则拒绝；client_name 是弹窗里用户看到的身份（省略显示"Unknown app"）——**授权弹窗的应用名是信任面不是装饰**。
- **撤销与自管**：`/revoke` 传 token 即断开该 AI 访问；`activepieces.mcpSettings()` 让用户在你的 app 内自看连接、自开关工具。Cursor/Claude Desktop 是用户自装自连的工具，不走此弹窗——embeddable MCP 只服务"你的 app 替用户跑的 AI"。
- **提升层**：工具 / 工作流。触发词：embeddable MCP 双轨、generateMcpToken 15 分钟、externalProjectId 限定、quick token vs OAuth refresh、authRequestId 10 分钟、redirect manual 读 Location、PKCE S256 45 字节、redirect_uri 三处一致、client_name 弹窗身份、revoke 断开、mcpSettings 用户自管、嵌入用户不上完整 OAuth。

## r1005B · piece 运行时校验层与版本地板门：validateZod 在 run 内、minimumSupportedRelease 不够则校验静默不生效（来源：activepieces 官方文档 `build-pieces/piece-reference/properties-validation.md` 2,817B `2dd9a124db53`，2026-11-21 r1005B 一手实拉逐串命中 `propsValidation.validateZod` / `minimumSupportedRelease is set to at least 0.36.1 for the validation to work`；全库 validateZod/minimumSupportedRelease/propsValidation 0 命中；与 mcp r1004A validate_step_config 分工——那条管平台侧配置 dry-run，本条管 piece 内部运行时校验层）
- **两层校验各管一段**：平台侧 validate_step_config 在配置期做字段级 dry-run（不改 flow）；piece 侧 `propsValidation.validateZod(propsValue, {…zod schema…})` 在 **run() 内部执行期**再验一次，可带自定义错误消息（如 z.number().min(0).max(10, 'Sweetness level must be between 0 and 10.')）。判据：**配置期校验通过≠执行期输入合法**——动态输入/上游步骤产出的值绕过配置期检查，执行期校验是最后一道。
- **版本地板门**：Zod 校验要求 piece 的 `minimumSupportedRelease ≥ 0.36.1`，低于此版本**校验静默不工作**（不报错、不提示）。判据：**能力有版本地板时，"写了校验代码"不等于"校验在跑"**——验收要在目标最低版本上实测非法输入被拒，而不是只看代码里有没有 schema；与 ei r1004A"平台会自动处理要问发生在哪一步"同族：声明的能力要核对生效前提。
- **提升层**：工具 / 可复用 Skill。触发词：validateZod 运行时校验、propsValidation、run 内再验、配置期 vs 执行期两层、minimumSupportedRelease 版本地板、0.36.1、校验静默不生效、自定义错误消息、最低版本实测非法输入。

## r1006A · embedded SDK connect 契约：connectionName=externalId 的 upsert 语义 · undefined=用户取消 · 双版本地板与 0.45.0 breaking 线（来源：activepieces 官方文档 `embedding/embed-connections.md` 3,214B `121feb0bd4e3`，2026-11-21 r1006A 一手实拉逐串命中 `"connectionName" is the externalId of the connection` / `We kept the same parameter name for backward compatibility` / `you must upgrade your instance to >= 0.45.0` / `connection is undefined if the user closes the dialog` / `name is the externalId`；与 r1005B embeddable MCP 双轨分工——那条管 MCP token 授权，本条管连接创建对话框契约，同 embed 族不同面）
- **★connectionName 不是显示名而是 externalId，传了就是 upsert**：connect({pieceName, connectionName?}) 里 connectionName 即连接的 externalId（连接表悬停可取）；提供时创建/更新都用它作 externalId 兼显示名——**同名再 connect 是更新不是新建**。参数名保留 connectionName 纯为向后兼容（<0.35.1 升级不受影响），语义已变名未变。→ 判据：**"名字像显示字段的参数先查是不是稳定键"**——把 connectionName 当人类标签随手传，会静默覆盖既有连接；与 mcp r1005A labelKey/dynamicKey（标识与展示分离）互为镜像：那条是展示键不干扰引用，本条是展示形参数实为引用键。
- **★返回契约三态要分开处理**：promise resolve `{connection?:{id,name}}`——成功时 name 是 externalId 不是内部 id（内部 id 另在 id 字段）；**用户关掉对话框没创建 → connection 为 undefined**，这是取消不是失败，不该走错误分支也不该重试弹窗。→ 判据：**嵌入式对话框的验收用例必须含"用户中途关闭"**；把 undefined 当异常处理会给取消的用户弹错误提示。
- **★版本地板双线 + 一条 breaking 线**：功能需 instance ≥0.34.5 且 SDK ≥0.3.2；**instance <0.45.0 时"创建后返回 externalId"与"按 externalId 重连指定连接"两个能力不可用**，要用必须升 instance ≥0.45.0。→ 判据：**embed 能力的版本地板要按"能力×版本"列矩阵**不是单一最低版本——同一 connect 方法在 0.34.5 能弹窗、在 0.45.0 才回 externalId；验收在声明的最低版本实测每个声明能力（与 mcp r1005B validateZod 0.36.1 版本地板同族）。另 newWindow:{width,height,top,left} 可选把对话框从整页 iframe 换成新窗口——弹出形态是参数不是部署选择。
- **提升层**：工具（embed SDK 连接契约）/ 工作流（三态验收+版本能力矩阵）。触发词：connectionName=externalId、upsert 同名覆盖、参数名向后兼容语义已变、connection undefined=取消非失败、name 是 externalId 非内部 id、0.34.5/0.3.2 双地板、0.45.0 breaking 线、externalId 返回与重连、newWindow vs iframe、能力×版本矩阵验收。

## r1006B · MCP 工具面错误与缺授权自愈契约：isError+attribution 三源 · 响应内嵌 Connect URL · 可选三参数（来源：pipedream 官方文档 `connect/mcp/developers.md` 11,064B `ad340b3a1ef8`，2026-11-21 r1006B 一手实拉逐串命中 `isError: true` / `attribution field` / `the server will return a URL in the tool call response` / `x-pd-account-id` / `x-pd-oauth-app-id` / `x-pd-registry` / `public | private | all`；与 mcp427 四维必填 header 分工——那条管必填四维，本条补错误通道+自愈+可选三维，0 命中增量）
- **★工具执行错误走结果通道不走协议通道，且带来源归因**：tool call 失败返回 `isError:true` 的结果（按 MCP spec），让 LLM 看见错误自行决定如何回应，而不是抛协议级错误中断会话；error 对象带 **attribution 字段**分类错误起源——工具代码/上游 API/网络层。→ 判据：**MCP server 的错误设计两问：LLM 能不能看见（结果通道 vs 协议通道）、能不能归因（attribution 三源）**——无归因的错误让模型把上游限流当成自己参数错，重试方向全错；与 mcp r977A-2（outputSchema 只校验成功、错误通道不堵）衔接：错误通道不仅要通，还要带结构化归因。
- **★缺授权在工具响应内自愈，零实现**：用户没有该 tool call 所需的已连接账户时，server 直接在 tool call 响应里返回 Connect URL（`https://pipedream.com/_static/connect.html?token=ctok_...&connectLink=true&app={appSlug}`）——授权流程由 MCP server 自动处理，集成方无需实现任何授权分支。→ 判据：**"缺凭据"可以设计成工具的可恢复输出而非前置失败**——把授权链接作为结果的一部分交给 LLM/用户，比在调用前检查授权清单的实现成本低一个量级；自建 MCP server 可借鉴此形状（错误结果内嵌恢复动作入口）。
- **★可选三参数收窄工具面与身份**：必填四维之外——`x-pd-account-id`（钉定具体已连账户 apn_，多账户同 app 时消歧）、`x-pd-oauth-app-id`（钉定具体 OAuth app oa_，自带客户端时用）、`x-pd-registry`（public/private/all，控制暴露公共注册表还是工作区自定义工具）。全部参数 **header 或 query param 双通道等价**（MCP inspector 调试走 query：`?externalUserId=...&app=...`）。传输层 SSE 与 streamable HTTP **动态双支持无需配置**。→ 判据：**多账户/多 OAuth app/自定义工具三个消歧维度都是可选参数**——不传时平台默认选择，行为不确定时先查这三个维度有没有钉定；调试工具连不上先试 query 通道排除 header 转发问题。
- **提升层**：工具（MCP 错误与授权契约）/ 可复用 Skill（错误结果内嵌恢复入口模式）。触发词：isError true 结果通道、attribution 三源归因、工具代码/上游 API/网络层、缺授权响应内嵌 Connect URL、ctok connectLink、零实现授权自愈、x-pd-account-id 钉账户、x-pd-oauth-app-id 钉 OAuth app、x-pd-registry public private all、header query 双通道、inspector query 调试、SSE streamable HTTP 动态双支持。

## r1006C · 动态表单 props 契约：refreshers 依赖声明 · 约定映射静默回退 · 布局开关的隐藏副作用（来源：activepieces 官方文档 `build-pieces/piece-reference/properties.md` 21,636B `2b9ecfb28c6e`，2026-11-21 r1006C 一手实拉逐串命中 `refreshers: ['auth']` / `use exactly auth as it is hardcoded` / `searchValue only works when refreshOnSearch is true` / `Anything else falls back to plain` / `a mandatory field hidden there only surfaces as a validation error` / `builder or footer group also switches off the Advanced section for the whole step` / `dateRangeUtils.resolve` / `mounted twice`；refreshers/formatProperty/reveals/propertyGroups 全库 0 命中）
- **★动态选项的依赖要显式声明，缺依赖给 disabled 态不给错误**：Dropdown/MultiSelectDropdown 用 `refreshers:['auth']` 声明"哪些字段变了才重新拉选项"；**piece auth 的键名硬编码为 `auth`**（其他属性用各自名字）；options 回调里 `if(!auth) return {disabled:true}`——未连接时选项面优雅禁用而非抛错。`searchValue` **只在 refreshOnSearch:true 时才有值**（默认 false，开了才按搜索词重拉）。→ 判据：**联动表单的"何时刷新"是声明式契约**——漏写 refreshers 的字段永远不会触发重拉（静默陈旧选项）；验收要覆盖"依赖未就绪→disabled""依赖变更→重拉""搜索词→仅在开关打开时生效"三态。
- **★约定映射有静默回退档**：RichText 的 `formatProperty` 指向兄弟 dropdown，其值按约定映射编辑模式——plain_text/plain/text→纯文本、html→富文本、markdown/md→markdown，**其他任何值静默回退 plain**。→ 判据：**"按约定映射"的字段必须问"约定外的值去哪"**——静默回退档意味着拼错值不报错只降级（与 si r1005C pieceSet 静默回退同族）；验收断言"非法格式值→实际渲染模式"，不是只测合法值。
- **★布局开关有跨字段副作用，必填字段别进折叠区**：`advanced:true` 把字段收进默认折叠的 Advanced 区——**必填字段放进去只会以校验错误形式暴露**（用户看不到要填什么）；`propertyGroups` 的 display 四形态各有副作用：**builder/footer 组会关掉整个步骤的 Advanced 区**（所有字段进 builder）；section 组保留区外字段的 Advanced；checkbox `reveals` 的目标字段强制内联渲染在开关下（覆盖 advanced）。→ 判据：**布局属性不是纯样式**——它改变字段的可见性与必填校验的暴露方式；"表单提交报必填错误但找不到字段"先查 advanced/分组副作用，不是查校验逻辑。
- **★相对时间 preset 在 run() 里才解析，周期流自动滚窗**：DateRange 值是 `{preset, after?, before?}`，用 `dateRangeUtils.resolve` 在 run() 内解析成 ISO 边界；**相对 preset（last 24h/7d 等）对着"现在"解析——周期运行的 flow 窗口自动前滚**。→ 判据：**"时间窗口"配置要分清存的是 preset 还是解析后的绝对日期**——存 preset=每次运行滚窗（周期任务要的），存绝对日期=钉死历史窗口（回填要的）；把 preset 在配置期就解析成绝对值会让周期流永远查同一段历史。
- **★Custom Property 的三条硬约束**：注入前端 JS/DOM 的自定义属性（BETA，可能 breaking）——code 函数**必须纯**（禁外部包 import 与函数作用域外变量）；onChange 只在事件处理器内调；**必须返回 cleanup 函数**移除监听器与插入的 DOM（开发模式组件 mount 两次，不清理就重复挂载）；引入后 **minimumSupportedRelease 必须 ≥0.58.0**。与宿主 SaaS 通信用 window.postMessage。→ 判据：**可注入 UI 的扩展点三件套：纯函数+清理函数+版本地板**——缺 cleanup 在双挂载下泄漏监听器，缺地板在旧引擎上静默不渲染（与 r1005B validateZod 地板同族）。
- **提升层**：工具（表单 props 契约）/ 可复用 Skill（声明式联动+约定回退+布局副作用验收）。触发词：refreshers 依赖声明、auth 硬编码键、disabled 态非错误、refreshOnSearch 才有 searchValue、formatProperty 约定映射、非法值静默回退 plain、advanced 必填陷阱、builder/footer 关 Advanced、reveals 强制内联、DateRange preset run 期解析、周期流滚窗、Custom Property 纯函数、cleanup 双挂载、0.58.0 地板、postMessage 宿主通信。

## r1006C · MCP 自托管反代转发契约：OAuth 端点族必须无重定向转发 · http→https 也算跨源（来源：activepieces 官方文档 `mcp/overview.md` 5,130B `a9c4cfe4bc56`，2026-11-21 r1006C 一手实拉逐串命中 `/authorize, /token, /register, /revoke, /userinfo` / `.well-known/oauth-*` / `Forward them to Activepieces without a redirect` / `a redirect from http to https counts as another origin` / `AP_MCP_URL`；与 mcp r1003C 双 URL 作用域（同源页已覆盖）分工——本条只取反代节增量；与 av320 Chaindesk 跨域重定向丢 Authorization 现象分工——那条管现象与修法，本条管 MCP OAuth 端点族的转发契约）
- **★MCP server 与 OAuth 端点族都在宿主根路径，反代必须无重定向转发**：`/mcp`、`/mcp/platform`、`/authorize`、`/token`、`/register`、`/revoke`、`/userinfo` 及 `/.well-known/oauth-*` 全部要直接转发到 Activepieces，**不能给重定向**——MCP 客户端跟随跨源重定向时会丢弃 Authorization 头，且 **http→https 的重定向也算跨源**。要从独立主机名或网关路径前缀服务 MCP，设 `AP_MCP_URL`。→ 判据：**"MCP 连上了但 OAuth 失败/401"排障第一问是反代有没有对端点族做重定向**——包括"好心"的 http 强跳 https；正确形态是反代直接终结 TLS 并无重定向转发，或显式配 AP_MCP_URL 让 server 自报正确外部地址。验收要逐端点断言"无 3xx"。
- **★计费面两条**：MCP 工具免费，**唯 `ap_run_action` 每次调用计 1 credit**；工具调用启动的 flow 按普通 flow run 计费。→ 判据：**"工具免费"有例外清单**——把 MCP 当免费通道批量跑 action 会烧 credit；成本估算要把 ap_run_action 调用数与它触发的 flow run 数分开计。
- **提升层**：工具（MCP 部署契约）/ 工作流（反代验收）。触发词：OAuth 端点族根路径、无重定向转发、http→https 算跨源、客户端丢 Authorization、AP_MCP_URL、独立主机名路径前缀、逐端点断言无 3xx、ap_run_action 1 credit、工具启动 flow 正常计费。

## r1006C · 嵌入式 iframe 路由双向同步要两个钩子：正向 handler→pushState · 反向 popstate→navigate（来源：activepieces 官方文档 `embedding/navigation.md` 2,625B `395b3ae29269`，2026-11-21 r1006C 一手实拉逐串命中 `doesn't affect the client's browser history` / `only provide a handler` / `window.history.pushState` / `popstate` / `extractActivepiecesRouteFromUrl` / `endsWith(route)`；popstate/pushState 全库 0 命中）
- **★默认嵌入路由不碰宿主浏览器历史，同步是 opt-in 且必须双向**：iframe 内导航默认不改宿主 URL/历史，SDK 只给一个 route-change handler。完整同步要两个钩子——**正向**：navigation.handler 里 `window.history.pushState` 把 iframe 路由写进宿主 URL（route 可含 search params；用 `endsWith(route)` 守卫防重复 push）；**反向**：宿主 `popstate` 监听里 `extractActivepiecesRouteFromUrl` 解析 URL 再 `activepieces.navigate({route})` 把路由送回 iframe。→ 判据：**只做正向同步会弄坏浏览器后退键**（URL 变了但 iframe 不跟）；"嵌入视图的后退键坏了"先查有没有 popstate 反向钩子，不是查 iframe 内部路由。
- **★程序化导航与初始路由**：`navigate({route})` 支持路由表 /flows、/flows/{flowId}、/runs、/runs/{runId}、/connections、/tables、/tables/{tableId}；初始路由要在 `configure().then()` 之后调（configure 是异步的，先 navigate 会落空）。→ 判据：**嵌入 SDK 的"打开到指定页"是两步异步契约**——configure 完成前 navigate 无效；深链接验收要在初始化完成后断言 iframe 实际路由。
- **提升层**：工具（embed SDK 路由契约）/ 可复用 Skill（双向同步两钩子模式）。触发词：iframe 路由不碰宿主历史、handler 正向 pushState、popstate 反向 navigate、endsWith 防重复 push、双向同步两钩子、后退键坏查反向钩子、extractActivepiecesRouteFromUrl、navigate 路由表、configure.then 后初始路由、深链接两步异步。

## r1007A · piece auth 声明契约与连接标识回调：类型推断靠 auth 参数、同类型唯一、标识 best-effort 永不抛（来源：activepieces 官方文档 `build-pieces/piece-reference/authentication.md` 7,555B `cb97634c1e05`，2026-11-21 r1007A 一手实拉逐串命中 `the type of authentication can be inferred correctly` / `you cannot have more than one auth property of the same type` / `it must never throw, and returning undefined is fine` / `derives an identifier from the token response's OIDC claims`；全库 getConnectionIdentifier/同类型唯一/auth 参数推断 0 命中；与 ed639 分工——那条管凭据永不返回，本条管 auth 声明与标识面）
- **★auth 必须声明在 createPiece/createTrigger/createAction 的 `auth` 参数上，类型推断以此为据**：放在 props 里平台无法推断 trigger/action 的认证类型；auth 可传数组（多认证方式）但**同一类型不能出现两次**（如两个 OAUTH2）——多方式是"或"关系不是叠加。`validate` 回调返回 `{valid:true}` 或 `{valid:false,error}`，在连接保存前拦截坏凭据（验收前移到创建时刻，与 av255 一次性披露密钥同族）。
- **★连接标识回调是 best-effort 装饰面，契约是"永不抛、可 undefined"**：`getConnectionIdentifier` 解析人读标签（账户 email/Slack "display-name (workspace)"）让用户分清连接归属；**必须 never throw，解析不出返回 undefined 即可**——标识失败不能影响连接本身可用。OAuth2 连接平台已自动从 token 响应的 **OIDC claims** 派生标识，**只有 provider 需要自定义处理时才加回调**（如 Slack 要 workspace+user 双查）。判据：**装饰性增强回调的失败语义必须是"没有"不是"报错"**（与 ci r948B-3 读失败静默降级同族）；先查平台默认派生再决定要不要写自定义——重复实现默认行为=白维护。**提升层**：工具（auth 声明与标识契约）/ 可复用 Skill（best-effort 回调写法）。触发词：auth 参数类型推断、同类型 auth 唯一、validate valid error、getConnectionIdentifier、never throw、undefined 合法、OIDC claims 自动派生、Slack workspace 双查、装饰面失败等于没有。

## r1007A · 语义工具检索服务契约：三段工作流+connected 标志、阈值丢弃不硬凑、mode 恒回显、pgvector 先于迁移（来源：activepieces 官方文档 `mcp/tool-search.md` 4,159B `f7b5b1e4fd1d`，2026-11-21 r1007A 一手实拉逐串命中 `matches below a relevance threshold are dropped rather than padded` / `Every response includes the active mode` / `The flag is read live` / `before the database migrations run` / `whether the project already has one for that piece`；与 cc86 RAG abstain 分工——那条管证据不足拒答，本条管工具检索服务端契约；与 ci r955A-3 分工——那条管降级显式失败，本条是降质续服+标记的另一形态；增量>40% 合并保留）
- **★发现→检查→执行三段工作流，搜索结果自带连接状态**：`ap_search_actions` 返回候选（piece 名/action 名/一句话描述/**是否需要连接+项目是否已有该 piece 连接的 connected 标志**）→`ap_get_piece_props` 取全量输入 schema→`ap_run_action` 执行或 `ap_build_flow` 固化。判据：**搜索结果带"能不能直接跑"的状态位**，省一次 list_connections 往返；发现与执行分离让 agent 先看 schema 再填参。
- **★低于相关性阈值的匹配丢弃而非凑数——空结果是真信号**：原文明确 `an empty result genuinely means nothing in the catalog fits, so the agent can say so instead of running a wrong tool`。判据：**检索工具不许为"总有结果"硬凑低分匹配**——空=目录里真没有，agent 据此明说而不是跑错工具（服务端版的 abstain，与 cc86 客户端拒答互补：一个管返回面一个管生成面）。
- **★降级续服必须恒回显 mode，与"降级显式失败"是两种合法形态**：无 embedding 模型或 embedding 调用失败→自动降 keyword 词法检索，**工具仍可用但每个响应都带 `"mode":"keyword"`**——客户端从响应即可检测降级，不用猜。对照 ci r955A-3（openclaw 执行器不可用直接失败不静默回退）：**换执行面=必须显式失败；降检索质量=可续服但必须标记**——按"降级改变的是能力面还是质量面"选形态。`AP_TOOL_SEARCH_ENABLED` **live 读取，翻转不需重启**；flag 关时两个搜索工具直接不注册（不是注册后报错）。
- **★pgvector 扩展必须先于迁移装好，否则索引静默跳过**：`CREATE EXTENSION vector` 要在**数据库迁移跑之前**执行；迁移建搜索索引时缺扩展就跳过；官方镜像启动时也会自动建扩展但**在迁移之后**——所以只靠启动自动建=索引永远缺失。缺 OpenAI key 或缺 pgvector 都降 keyword 而非失败。判据：**"启动时会自动装"不等于"迁移时已可用"**——依赖初始化顺序的组件要按最早消费时刻核对，静默跳过的迁移不会报错只会缺功能。**提升层**：工具（检索服务契约）/ 工作流（部署顺序核对）。触发词：ap_search_actions connected 标志、三段工作流 Discover Inspect Execute、阈值丢弃不硬凑、空结果真信号、mode keyword 恒回显、降级续服 vs 显式失败、AP_TOOL_SEARCH_ENABLED live、flag 关不注册、pgvector 先于迁移、启动自动建在迁移后、索引静默跳过。

## r1007A · aiMetadata/audience 创作契约增量：发现过滤≠权限、idempotent 只是声明、消歧句决定检索命中、agent 友好四原则（来源：activepieces 官方文档 `build-pieces/piece-reference/ai-metadata.md` 4,450B `985f4cb9a398`，2026-11-21 r1007A 一手实拉逐串命中 `audience is a discovery filter, not a permission` / `it does not by itself prevent or trigger retries` / `This text feeds the tool search index` / `Atomic over composite` / `triggers have no audience`；与 cc r576A 分工——那条管 changelog 版三概念（agent 向描述/幂等声明/audience 分离），本条管完整文档的安全边界与创作原则，增量>40% 合并保留）
- **★audience 是发现过滤器不是权限——不阻止执行**：`audience:'human'` 只是把 action 从 agent 目录藏起来，**不拦截调用**；原文警告 `don't rely on it to keep a dangerous action away from agents`。判据：**可见性控制≠执行控制**——危险动作的防线必须在权限/审批层（与 si r1006A"隐藏只改 picker 不停运行实例"同族：藏起来的东西照样能跑）。audience 仅 action 有（trigger 无——触发器总是启动 flow，人和 agent 都要建）；缺省 both。
- **★idempotent 是元数据声明，不控制重试行为**：声明"同输入重复调用是否安全"（读/upsert/set 值幂等；create/send/append 不幂等），**暴露给 agent 与 MCP 客户端作重试决策参考，本身不阻止也不触发重试**。判据：**声明面与执行面分离**——平台不替你重试，agent 拿到声明自己决策；写工具描述时把幂等性说清就是在给下游省一次事故。
- **★aiMetadata.description 喂检索索引，消歧句直接决定命中**：普通 description 是 builder 里的短标签；aiMetadata.description 可以是整段（做什么/关键选项约束/**与兄弟 action 的区别**——"私聊用 Send Message To A User"）。**相似 action 多的 piece，那句消歧往往就是检索返回谁的决定因素**。
- **★agent 友好 action 四原则**：①原子优于复合（一个 action 一个能力，agent 自己编排多步——Create Task 胜过 Create Task and Notify Channel）②显式输入（每个行为都可达于文档化 prop，agent 从 schema 填参不从 UI）③配输出 schema（数据选择器与 agent 都知道返回形状）④在 aiMetadata.description 里消歧。两字段皆加法可选，省略不改变存量行为。**提升层**：工具（工具创作契约）/ 可复用 Skill（agent 友好工具写法）。触发词：discovery filter not permission、audience 不拦执行、危险动作靠权限层、trigger 无 audience、idempotent 声明不控制重试、读 upsert 幂等 create send 不幂等、description 喂检索索引、消歧句决定命中、原子优于复合、显式输入、输出 schema、加法可选。

## r1007B · pd 多账户静默选择与删除级联：同 app 多账户用最新创建、删用户连带全部账户与部署资源（来源：pipedream 官方文档 `connect/managed-auth/users.md` 3,451B `62ad1a7f6274`，2026-11-21 r1007B 一手实拉逐串命中 `Pipedream will use the most recently created account` / `all of their connected accounts and deployed resources (if any) are permanently removed` / `filter by external_user_id and / or app`；全库"最近创建/多账户选择/删用户级联"0 命中；与 agent-guild Cap42 分工——那条管 n8n 执行身份绑定，本条管 pd 账户选择默认与删除面）
- **★同 app 多账户时 workflow 静默用"最新创建"的账户——选择规则不报错不提示**：用户可为同一 app 连多个账户（如多个 Slack workspace），但**代表端用户跑 workflow 时每个 app 只能用单账户，pd 自动选最近创建的那个**。判据：**"连了就行"不等于"用的是你想的那个"**——多账户场景必须显式核对 workflow 实际用的账户（list-accounts 按 external_user_id+app 过滤查创建时间）；用户新连一个账户会静默切换存量 workflow 的执行身份，这是无告警的行为变更。
- **★删除两级粒度：删账户是细粒度，删用户是永久级联**：DELETE /accounts/{account_id} 只删单个连接；DELETE /users/{external_user_id} **永久删除该用户全部连接账户+全部已部署资源（触发器等），不可撤销**。判据：**删用户前必须先盘点其部署资源**——级联面包含运行中的触发器，不只是凭据；与 agent-guild Cap42"删模板级联删连接"同族：身份实体的删除都是级联操作，验收要列全连带面。**提升层**：工具（账户选择与删除契约）/ 工作流（多账户核对、删除前盘点）。触发词：most recently created 静默选择、同 app 多账户单用、新连账户切换执行身份、list-accounts external_user_id app 过滤、删账户细粒度、删用户级联部署资源、永久不可撤销、删除前盘点。

## r1007B · embed 域名与来源白名单契约：双 ACME TXT 记录缺一不可、单记录 DNS 商须顺序加、env 白名单与 UI 合并（来源：activepieces 官方文档 `embedding/configure-embedding.md` 2,894B `a1667052b015`，2026-11-21 r1007B 一手实拉逐串命中 `two _acme-challenge TXT records ... both must be in place for SSL to issue` / `add one first — once it verifies and disappears ... add the second` / `AP_ALLOWED_EMBED_ORIGINS ... merged with the ones configured in the UI` / `All other origins are blocked by the browser`；全库 _acme-challenge/AP_ALLOWED_EMBED_ORIGINS 0 命中；与 ed r1000A 分工——那条管 pd token 级 allowedOrigins，本条管 ap iframe 来源级白名单与域名验证；与 mcp r1004C/r1006A/r1006C 同族 embedding 系列）
- **★embed 域名验证的双 ACME TXT 陷阱**：Cloud 嵌入须自选子域名（iframe 加载源，会显示在 workflow 里）→DNS 记录自动检测（路由/所有权/SSL 三类）。**若 dashboard 给出两条 `_acme-challenge` TXT 记录，两条都在位 SSL 才签发**；DNS 商支持同名多记录则一次加两条，**只支持单记录的必须顺序加：先加第一条，等它验证通过并从 dashboard 消失，再加第二条**——同时填两条会互相覆盖导致验证死循环。判据：**证书验证卡住先数 TXT 记录条数与 DNS 商同名记录能力**，不是反复点重试。
- **★来源白名单是浏览器级 iframe 闸，env 预置与 UI 配置是合并关系**：Allowed websites 列出允许加载 embed 的 origin（如 https://app.acme.com），**其余 origin 被浏览器拦截**；self-hosted 可用 `AP_ALLOWED_EMBED_ORIGINS` 预置，**与 UI 配置合并（merge）不是替换**——两处都生效，排障"为什么这个域名能嵌"要查两个来源。Cloud 四步全做（embed URL/DNS/白名单/signing key），self-hosted Enterprise 只做 3+4（域名已是自己的）。判据：**白名单类配置先问"多来源是合并还是覆盖"**——merge 语义下删 UI 条目不等于撤销 env 预置。**提升层**：工具（嵌入域名契约）/ 工作流（DNS 验证排障、白名单双源核查）。触发词：_acme-challenge 双 TXT、SSL 两条缺一不可、单记录 DNS 商顺序加、验证通过消失再加第二条、AP_ALLOWED_EMBED_ORIGINS、env 与 UI merge、浏览器拦 origin、Cloud 四步 EE 两步、embed 子域名自选。

## r1007C · pd 组件创作面契约：propDefinition 上下文映射、additionalProps 动态生成、ConfigurationError 可行动指引（来源：pipedream 官方文档 `components/contributing/api.md` 54,092B `ffa332ccfedf`，2026-11-21 r1007C 一手实拉逐串命中 `propDefinition: [trello, "board"]` / `(configuredProps) => ({ board: configuredProps.board })` / `async additionalProps()` / `throw new ConfigurationError` / `this.sheetId?.value || this.sheetId`；全库 propDefinition/additionalProps/ConfigurationError 0 命中；与 mcp374 r994A 分工——那条管消费侧 configure API 累积态与 dyp_，本条管创作侧 prop 复用与动态生成机制，增量>60%）
- **★app 级 prop 定义跨组件复用靠 propDefinition 三元组 + 显式上下文映射**：`propDefinition: [app, "propName"]` 引用 app 文件里的定义；**依赖前序 prop 时第三元素是映射函数 `(configuredProps) => ({ board: configuredProps.board })`**——把用户已配值显式喂给 options(opts)（如 lists 的 options 用 opts.board 拉取）。判据：**依赖不是自动注入的，是创作时显式声明的映射**——漏写映射函数，options 拿不到前序值，下拉为空但不报错（静默缺上下文）；这是 mcp374 消费侧"configured_props 累积传参"的创作侧源头。
- **★reloadProps:true 触发 additionalProps() 动态生成后续 prop 集**：用户选定该 prop 后平台跑组件的 `additionalProps` 方法按值计算新 props（如 hasHeaders=Yes→逐列生成字段）。**取前序值要兼容双形状 `this.sheetId?.value || this.sheetId`**（value 包装与裸值两种形态并存）。**配置期错误抛 ConfigurationError 且消息必须可行动**（"找不到表头行，请添加表头后点 Refresh fields 或调整配置"）——这是给用户看的配置错误不是 run 失败，指引要含下一步动作。判据：**动态表单的错误通道是 ConfigurationError 不是 throw Error**——前者渲染成配置提示可修复，后者是运行崩溃；错误消息写"怎么修"不写"什么错"。
- **★name/key/version 的注册语义**：name 部署时转唯一 slug，**同账户内不唯一则自动递增**（name 不是稳定标识）；key 是命名空间内唯一标识，registry 发布须全 registry 唯一且遵循 `app_slug-component-name` 模式；version 无格式约束但 **registry 发布强制 semver**（rm r1005C 作者侧 semver 的平台依据）。判据：**引用组件实例用 key/slug 不用 name**——name 会自动递增漂移。**提升层**：工具（组件创作契约）/ 可复用 Skill（动态表单与配置错误写法）。触发词：propDefinition 三元组、configuredProps 映射函数、options opts 前序值、漏映射静默空下拉、reloadProps additionalProps、双形状 value 兼容、ConfigurationError 可行动指引、配置错误非运行崩溃、name slug 自动递增、key registry 唯一、app_slug-component-name、semver 强制。

## r1007C · pd prop 硬上限与表单元素：静态值 64KB 帽、http_request 可执行 prop、alert 表单级提示（来源：pipedream 官方文档 `components/contributing/api.md` 54,092B `ffa332ccfedf` Limits on props/HTTP Request Prop/Alert Prop 段，2026-11-21 r1007C 一手实拉逐串命中 `it can hold at most 64KB data` / `The 64KB limit applies only to static values entered as raw text` / `type: "http_request"` / `this.myPropName.execute()` / `alertType ... info, neutral, warning, error`；全库 64KB prop 上限/http_request prop/alertType 0 命中——wb-doc-file-intel 64KB 是缓存分块异域；与 ed r1000A 分工——那条管嵌入形态与 actions.run，本条管 prop 类型面硬约束）
- **★prop 静态值上限 64KB，只限原始文本输入**：用户配置的 prop 值**至多 64KB**——接受大输入（如 base64 串）的字段会撞帽；**上限只适用于静态 raw text 值**（动态 options/远程解析值不受此限）。判据：**设计 prop 时先问"用户会不会贴大文本"**——base64/长 JSON 进 prop 是隐性超限面，大载荷应走文件/URL 引用（与 ed r1006B 大文件选型同向：传引用不传内容）。
- **★http_request 是"可执行 prop"：用户配请求、组件代码 execute()**：`type:"http_request"` 的 prop 让用户在表单里配 method/url/headers/body（可带 default），组件在 run/methods 里 `await this.httpRequest.execute()` 执行——**把"任意 HTTP 调用"封装成一个受表单约束的 prop**，比裸 code step 安全面小（用户配的是结构化请求不是代码）。判据：**给非开发用户的自定义请求能力，用结构化 http_request prop 不用裸代码入口**。
- **★alert prop 是表单级上下文提示，不绑定具体字段**：`type:"alert"` + `alertType`（info/neutral/warning/error 决定颜色与呈现）+ `content`（支持 markdown）——用于**与整个表单配置相关而非某个 prop 的信息**（如"注册 webhook 需要 repo 管理员权限，否则请配置下方轮询间隔"）。判据：**前置条件/权限要求/降级路径写进 alert 在配置期告知**，别等运行失败才暴露（与 mcp r1007A"缺授权响应内嵌 Connect URL"同族：把修复指引前移到用户决策时刻）。**提升层**：工具（prop 类型契约）/ 可复用 Skill（表单前置告知写法）。触发词：prop 64KB 静态值帽、base64 撞限、raw text 限定、http_request prop、execute() 结构化请求、非开发用户自定义请求、alert prop、alertType 四值、content markdown、表单级提示、权限前置告知、降级路径配置期暴露。

## r1008A · pd 组件 UX 与复用创作纪律：label 镜像 app UI 非 API 参数名 · 默认值按用例不按 app 默认 · async options 永不问 ID · common.mjs 抽象基类权衡 · 无单测框架→人工回归受影响组件（来源：pipedream.com/docs `components/contributing/guidelines.md` 43,441B / a93a66e29bc9，2026-11-21 r1008A 本轮 .md 实拉；与 mcp r1007C-1 创作面机制分工——那条管 propDefinition/additionalProps/ConfigurationError 机制，本条管 UX 规则与复用模式；与 sa r325C 版本级联互补——那条管谁的版本号必须动，本条管谁必须被人工重测）
- **★prop UX 五规则**：①**label 镜像用户在 app UI 里熟悉的名字**，不是代码变量名/API 参数名（Twitter API 参数 `q`→label「Search Term」）；②**description 用 Markdown 惯例**：示例值反引号、引用其他 prop 用粗体、描述性链接文本不裸 URL、复杂对象值必须链到 API 文档对应格式段（用户会用表达式从上一步传值，需要知道结构）；③**能 optional 就 optional**——最小必填面（连账户+一个搜索词即可启动，过滤项全可选）；④**默认值按本用例最优选，不照搬 app 默认**（Twitter 默认平衡时效与热度，事件源场景最优=纯时效 recency）；⑤**async options 永不让用户手填 ID**——label/value 下拉（显示项目名、代码拿数字 ID），长列表必须支持分页（offset 或 cursor 两种形态）。判据：**配置面的语言是用户的语言不是 API 的语言**——label/默认值/选项形态三处都在翻译 API 心智模型；"app 官方默认"不是安全默认，用例才是。
- **★interface/service prop 命名定式：`$.interface.http`→`http`、`$.interface.timer`→`timer`、`$.service.db`→`db`；db 读写走 getter/setter 封装**防 key 拼写错（对照 ed687 游标存 store：存取封装是同一纪律的 pd 形态）。
- **★复用三层与测试义务**：app 文件（`[app_slug].app.mjs`）收 API 调用+可复用 propDefinition+methods，**methods 写 JSDoc（描述+@params/@returns 含默认值 `[foo=bar]`）——会直接浮现到 marketplace 文档**，注释即对外文档；`common.mjs` 抽象基类模式=app 文件管 API 调用、common 管主流程（结构同组件但不定义 version/dedupe/key/name，靠调用子类方法取数据）、组件继承补属性+覆写方法——**权衡：增加想自定义代码的终端用户的理解成本**，propDefinition 仍留 app 文件；**平台无单测框架验证 app 文件改动的向后兼容→改了 app 文件必须人工测试所有可能受影响的组件**。判据：**共享文件的改动成本=版本级联（sa r325C）+人工回归双义务**——没有 CI 兜底时"我只改了个 method"必须展开成"哪些组件 import 了它"清单逐个验；JSDoc 不是可选注释是发布面文档。**提升层**：工具（pd 组件 UX 契约）/ 可复用 Skill（创作纪律清单）。触发词：label 镜像 app UI、q→Search Term、description 反引号粗体描述性链接、复杂对象链 API 文档段、optional 最小必填面、默认值按用例 recency、async options 不问 ID、label/value 下拉分页 offset cursor、http timer db 命名定式、db getter setter、JSDoc @params @returns 进 marketplace、common.mjs 抽象基类、终端用户自定义成本权衡、无单测人工回归受影响组件。

## r1008B · pd 组件 Run 面契约：dedupe 三策略缓存语义（unique=100 id FIFO/greatest=数值最大/last=无匹配全发）· $emit 元数据四件 · action $ 函数族 · $.context deadline/JIT/run · npm 免 install 自动 bundle latest（来源：pipedream.com/docs `components/contributing/api.md` 54,092B / ffa332ccfedf，2026-11-21 r1008B 本轮 .md 实拉剩余段；与 ed273/ed r1008A"内建 dedupe 优先"分工——那两条管优先级纪律，本条管缓存语义与 Run 面机制；env vars/secret props=cc r608B 已覆盖不重复）
- **★dedupe 三策略的缓存语义各不相同，选错=漏事件或重事件**：`unique`=平台维护 **100 个已发 id 的 FIFO 缓存**，不在缓存才发、满 100 按先进先出淘汰（适合 RSS 这类 ≤100 条的集合；**事件集 >100 且 id 会回绕时旧 id 被淘汰会重发**）；`greatest`=只缓存最大 id（**必须数值型**），只发更大的；`last`=缓存上次发出事件的 id，只发其后的事件，**找不到匹配 id 时全部发出**（上游列表截断/重置时 last 会喷全量）。**前提：用任何 dedupe 策略必须 emit id**（策略作用于提交的 id）。判据：**"开了去重"要问缓存多大、淘汰规则、失配行为**——unique 的 100 上限与 last 的失配全发都是隐性边界。
- **★$emit 元数据四件：`id`（dedupe 必需，可用第三方 ID/时间戳/数据哈希）、`name`=频道（缺省 default；监听方按频道订阅，只在该频道事件上触发）、`summary`（事件列表一眼区分）、`ts`=epoch 毫秒（提交后自动按最旧→最新排序发出；last 策略缓存的是最新 ts 对应事件）**。判据：**乱序到达的事件靠 ts 重排**——分页拉取的历史事件不排序直接 emit 会让下游按错误顺序处理；频道是事件路由面，多类型事件一个源分发靠 name 不靠下游过滤。
- **★action $ 函数族：`return`→`steps.X.$return_value`；`$.export(name,value)`→`steps.X.name` 命名导出（`$.export("$summary",...)` 即步骤成功摘要）；`$.respond({status,body})` 回 HTTP 响应；`return $.flow.exit("reason")` 终止整个 workflow 且 reason 显示在 UI；`$.send.http/email/s3/emit/sse`=异步 destination，**组件跑完后才投递**（email 发到账户绑定邮箱、emit 经 REST API 消费、sse 推订阅客户端）**。判据：**步骤内变量默认作用域仅本步**——跨步传值只有 return/$.export 两条路；$.send 是"发后不管"的异步面，投递失败不在本步报错，关键数据别只走 destination。
- **★$.context 三件：`deadline`=本次执行配置超时的 epoch 毫秒时刻（长任务可据此主动收尾）；`JIT`=true 表示用户在 builder 测试本步、false=生产运行（**测试/生产分支的官方开关**）；`run`=当前 run 号元数据，每次 $.flow.rerun 重启执行递增**。**npm 依赖免 package.json/install：直接 import，deploy 时平台下载最新版并 bundle 进部署**——大依赖/未打包二进制可能不兼容；钉特定版本目前仅 sources 支持。判据：**"import 就能用"的代价是版本浮动**——deploy 时刻的 latest 不是开发时刻的版本，行为漂移先查依赖版本（对照 debug r1007C SDK 默认变更同族）；JIT 分支让测试路径不产生生产副作用。**提升层**：工具（pd Run 面契约）/ 可复用 Skill（事件源与 action 创作清单）。触发词：unique 100 FIFO、greatest 数值最大、last 失配全发、dedupe 必须 emit id、$emit name 频道订阅、ts 毫秒自动排序、$return_value、$.export 命名导出、$summary、$.respond、$.flow.exit reason、$.send 异步 destination 跑完投递、$.context deadline JIT run、JIT 测试生产分支、npm 免 install bundle latest、钉版本仅 sources。

## r1011A · 嵌套 MCP 的凭据不会自动下传：传播是显式配置、缺头原样传字面串、组件头压服务器头（来源：docs.langflow.org/mcp-client 12,138B `c474e20d1f53`，2026-11-26 r1011A 本轮实拉逐串命中 `you can propagate the incoming request's` / `x-api-key` / `set the key and value to the same header name` / `Langflow reads the matching header from the incoming request and substitutes it before calling the nested server` / `If the incoming request does not include the configured header, the literal string is passed through unchanged` / `Headers configured in the component take precedence over the headers configured in the MCP server settings` / `ui-vx is included with ui-v`（原文 uvx/uv）/ `install Node.js inside the container image and rebuild`；与 mcp-builder r1003C"单项目/跨项目双 URL 作用域"及 agent-guild r983C"显式远程地址不继承本地凭据"分工——那条是原则，本条是两个具体机制与失败形状）
- **★跨跳传播默认关闭，要显式配且 key 与 value 必须写成同一个 header 名**：Langflow 作为 MCP server 时，flow 内 MCP Tools 调外部 server，外层客户端的 `x-api-key` / `Authorization` **不会自动转发**；要在嵌套 server 的 header 配置里"set the key and value to the same header name"（如 `x-api-key: x-api-key`），运行时"reads the matching header from the incoming request and substitutes it before calling the nested server"。→ 判据：**"网关透传"不是默认行为**——每加一跳都要问"这跳的凭据从哪来、谁授权它往下走"；配置是"值等于头名"的占位语义，不是"值等于密钥"。
- **★缺头不是拒绝也不是回退为空，而是把字面字符串原样传下去**：原文"If the incoming request does not include the configured header, the literal string is passed through unchanged"——下游收到的是字符串 `x-api-key` 本身，通常表现为 401/403，且**看起来像"密钥错了"而不是"上游没带"**。→ 判据：**传播配置必须有"缺失即失败"的显式校验**；排障时先区分"值错"与"头根本没来"，否则会在错误的方向上轮换密钥。
- **★同名头有三层来源且优先级固定**：组件里配的 header "take precedence over the headers configured in the MCP server settings"（组件 > 服务器注册设置）；header 值可用全局变量，发送前"resolves … to its actual value"；受保护 A2A 请求带 flow owner 的 `x-api-key`。→ 判据：**排查"到底发了哪个头"要按层查**——组件层覆盖服务器层，全局变量在发送瞬间才解析，日志里看不到解析后的值。
- **★容器化部署下 MCP 运行时依赖必须构建期预置**：`uvx` 随 uv 打包进 Langflow；用 `npx` 类 server 必须先装 LTS Node.js，"If you run Langflow in Docker, install Node.js inside the container image and rebuild"——否则运行时才暴露"命令不存在"。→ 判据：**MCP server 的启动命令是运行时契约，依赖必须进镜像**；在本机跑通不等于容器里能跑，Docker 场景要把 Node/uvx 写进 Dockerfile 并重建。
- **提升层**：工具（MCP 头传播与优先级）/ 可复用 Skill（多跳凭据链检查清单）。触发词：跨跳凭据不自动传播、key 与 value 同名、缺头原样传字面串、401 像密钥错、组件头优先于服务器头、全局变量发送前解析、受保护 A2A 带 owner key、uvx 随 uv、npx 需镜像内装 Node 并 rebuild。

## r1011C · MCP 接入的三步预验：加完立即枚举工具、认证四档、传输三形态（来源：activepieces 官方 `agents/tools.md` 3,857B `0d7096f11264`，2026-11-26 r1011C 本轮 .md 实拉逐串命中 `Paste the URL and pick how it authenticates` / `none, an access token, an API key, or custom headers` / `Streamable HTTP, SSE, and plain HTTP all work` / `Activepieces lists the server's tools as soon as you add it, so you know it works before an agent depends on it` / `Attach none and it can only talk`；与 mcp-builder r1011A"跨跳凭据传播/容器依赖"分工——那条管运行期凭据链，本条管接入期的可用性验证与选型面）
- **★加完 server 的第一件事是看工具列表，而不是让 agent 去用**：原文"**Activepieces lists the server's tools as soon as you add it, so you know it works before an agent depends on it**"。→ 判据：**"连上了"与"能用"是两件事**——接入时立即枚举工具，确认清单与预期一致（少一个=权限/版本问题，多一个=暴露面超预期），再让 agent 依赖它。
- **★认证四档要按"值从哪来"选，不是按习惯选**：`none` / **access token** / **API key** / **custom headers**。→ 判据：**先问"这台的凭据是长期密钥、短期令牌，还是需要多头的签名"**——静态密钥走 API key 档，OAuth 短期令牌走 access token 档，需要组合头（如 `X-Api-Key` + `X-Tenant`）走 custom headers；选错档的典型症状是"配了但不生效"。
- **★传输三形态都可，按部署拓扑选**：**Streamable HTTP / SSE / plain HTTP** 均支持。→ 判据：**传输不是能力问题而是拓扑问题**——远程多客户端优先 Streamable HTTP；只支持 SSE 的老服务保留 SSE；内网简单转发可用 plain HTTP，但要知道它没有传输层加密假设。
- **★不挂工具就只能说话**：原文"**Attach none and it can only talk**"。→ 判据：**"它能回答"≠"它能做事"**——验收 agent 时先看它挂了哪些动作；零工具的 agent 只能产出文本，任何"它应该去改系统"的期待都是配置缺失。
- **提升层**：工具（MCP 接入预验清单）/ 工作流（认证与传输选型）。触发词：加完立即列工具、依赖前先验证、认证四档 none/access token/API key/custom headers、传输三形态 Streamable HTTP/SSE/plain HTTP、不挂工具只能说话。

## r1019A · MCP server 的身份、工具面与版本三处易断点（来源：dify 官方 `workspace/tools.md` 5,296B `81025832049c`，2026-12-01 r1019A 一手实拉，逐串命中 `Apps reference a server by its identifier` / `doing so can break an app if a tool it uses is removed or changed` / `The tool keeps running the version it was saved with`）

- **★app 引用 server 用的是标识符，不是 URL：改标识符等于把所有引用它的 app 的工具全部拔掉**：原文——"Apps reference a server by its identifier. If you change it later, the server's tools stop working in apps that used the old one; re-add the tools in each affected app to restore them." 且导出 app 也按标识符引用，"to run one in another workspace, recreate the same servers there with matching identifiers"。→ 判据：**标识符是契约不是标签**——建 server 时按"它将被多少 app 引用"取名，一旦有引用就当主键冻结；跨 workspace 迁移 app 前先按清单把 server 以同名重建，再导 app。
- **★刷新工具列表是破坏性动作，不是同步动作**：原文——"You can update the tool list later to pull the server's latest tools, though doing so can break an app if a tool it uses is removed or changed."。→ 判据：**把"拉最新工具"当发布处理**——刷新前先比对旧工具名集合，消失的工具名先在 app 里解绑；不存在"只增不减"的刷新。
- **★Workflow 当工具会冻结在保存时的版本，工作流再发布不会自动传导**：原文——"The tool keeps running the version it was saved with. After you publish changes to the workflow, save the tool again."；且 **Chatflow 不能当工具**，含 Human Input 节点的 workflow 只能作独立 Tool 节点（agent 节点 / agent app / 知识管道都用不了），验收要跑整条 workflow 而不是单跑 Tool 节点。→ 判据：**"工具"是快照不是指针**——改了工作流必须同时重存工具，否则线上跑的是旧逻辑；这也是"为什么测试通过线上不对"的高频来源。
- **★"调用方缺这个头"在两个产品上行为相反：Langflow 传字面串，Dify 传空值**：Dify 的 `{{request.headers.X-Custom-Auth}}` "is replaced at call time with the X-Custom-Auth header of the HTTP request that triggered the run"；"A header the request doesn't carry resolves to an empty value; when a run has no originating HTTP request, the placeholder text is sent unchanged."。对照本文件 r1011 记的 Langflow（缺头把字面字符串原样传下去）。→ 判据：**透传类配置必须写"平台版本 + 缺头行为"两栏**，不能只写"支持透传"；同一套配置换平台即换语义。
- **提升层**：工具（MCP 身份与版本治理）/ 工作流（工具面变更的发布纪律）。触发词：reference by identifier、refresh tool list、break an app、Workflow as Tool、keeps running the version it was saved with、Chatflow 不能当工具、Human Input、`{{request.headers.`、resolves to an empty value、sent unchanged。

## r1024B · 连接账号的邮箱域白名单：精确匹配不继承子域、无邮箱默认拒、两级取交集且只能收窄（来源：Pipedream 官方《Allowed email domains》`pipedream.com/docs/connect/managed-auth/allowed-domains.md` 8,677B / `5a48e57ca321`，2026-12-02 r1024B 本轮实拉；逐串命中 `Subdomains don't inherit from their parent domain` / `Pipedream rejects the connection by default` / `The field refuses wildcards` / `must be on both lists to connect` / `A project allowlist narrows the workspace allowlist` / `skip_missing_email`；全库 allowed_email_domains / skip_missing_email 0 命中）

- **★域白名单是"精确域名集合"，不是后缀匹配：子域不继承、通配符/邮箱/URL 一律拒收**：原文 `Pipedream compares domains case-insensitively, and the domain must match an allowed domain exactly. Subdomains don't inherit from their parent domain. For example, allowing example.com doesn't allow eng.example.com.`；输入框 `refuses wildcards (*.example.com), email addresses, and URLs`。→ 判据：**"允许公司域名"在实现上等于逐个子域登记**——`example.com` 不会覆盖 `eng.example.com`、`mail.example.com`；想省事写 `*` 会被直接拒绝，这不是配置松动而是设计选择：后缀匹配等于把"任意子域被接管"变成一条入站通道。
- **★"拿不到邮箱"默认等于"拒绝"，这是显式 fail-closed，必须由人开豁免**：原文 `If the app doesn't return an email: Pipedream rejects the connection by default.`；要放行 API-key 类不返回邮箱的 app，须在 workspace 或 project 显式打开 `Allow accounts without an email`（API 对应 `skip_missing_email: true`），且**两级都开才生效**。→ 判据：**身份校验依赖第三方返回值时，"缺失"必须走拒绝而不是放行**——大多数 API-key 应用天然拿不到邮箱，这条默认会让它们全部连不上，这是刻意的代价；把"连不上"当故障去关白名单，等于用可用性换掉了整条校验。
- **★workspace 与 project 两级白名单是"交集"关系，project 只能收窄不能扩**：原文 `If both have one, the account's email domain must be on both lists to connect.`；且 workspace 有清单时，`project 的 Domains 字段只列出 workspace 的域名，无法添加清单外的域`；project 留空=沿用整个 workspace 清单。→ 判据：**分层白名单要定义成"下级⊆上级"**，否则下级会变成绕过上级的后门；排障"这个域为什么连不上"要同时查两层，只改其中一层可能完全无效。
- **提升层**：治理（连接身份的白名单层级）/ 工具（域匹配与缺失值语义）。触发词：allowed email domains、精确匹配、子域不继承、通配符被拒、无邮箱默认拒、skip_missing_email、workspace 与 project 取交集、project 只能收窄、留空沿用上级。

## r1088B · 工具契约写在文本表面：别名推回 · 错误即纠错清单 · 读后写账本 · 头尾落盘（来源：agent-sh/tools `README.md` 12,403B `f22e1e17ec9f` 的 Design principles 段与包表，2026-12-05 r1088B 本轮实拉；逐串命中 `The textual surface of a tool (its name, description, field names, error messages, output shape and pagination hints) is its real contract with a model` / `Alias pushback` / `did you mean` / `OLD_STRING_NOT_UNIQUE` / `read-before-edit ledger` / `head+tail spill-to-file` / `runs real tool-call loops for every tool on four Ollama models plus Claude Opus`；全库 alias pushback / did you mean / read-before-edit / typed union 0 命中；与 §Actionable Error Messages 分工——那条只说"错误要给下一步"，本条给四种错误形状与工具层硬门）

- **★工具的契约不是 JSON Schema，而是"文本表面"六件套**：名字、描述、字段名、错误文案、输出形状、分页提示——这六处才是模型真正读到并据以行动的东西，schema 只保证类型、不保证会用。判据：**改工具行为先改文案**——参数没变而模型老调错，病根在描述与字段名不在类型；评审工具时把六件套当接口契约逐项过，不只看参数表。
- **★别名推回：模型叫错字段名要返回定向纠错，不要甩泛化 schema 错**：传 `file_path` 而字段叫 `path` 时，正确响应是"Did you mean `path`?"（点名正确字段），不是 `invalid arguments`。判据：**已知误用要固化进错误路径**——把高频错法（同义字段名、相对路径、旧参数名）做成别名映射+推回话术，比在描述里加十行"注意字段名"更省 token 也更稳。
- **★错误码即纠错清单：错误必须带"下一次怎么改"的位置信息**：`NOT_FOUND` 列拼写最近的候选文件、`OLD_STRING_NOT_UNIQUE` **列出每一处**匹配位置、`INVALID_REGEX` 解释该转义哪个字符。判据：**错误文案的验收标准=模型只看这一条能否改对**——只写"失败/参数错误"等于让它猜；多处匹配只报第一处会诱导反复失败，必须一次给全。
- **★读后写账本：写工具要有"先读过"的前置状态，阻断盲覆盖**：维护 read ledger，未经 read 的路径直接拒 write/edit；编辑命中多处时列出全部命中而不是任选一处替换。判据：**"写成功"≠"写对了"**——盲写覆盖是静默数据损坏；"读过才可写"要落在工具层硬门，不能只写在提示词里当叮嘱。
- **★大输出有界：分页 + 上限 + 头尾落盘，截断必须保尾**：超长输出把头段与尾段放进上下文、全文落盘给路径。判据：**"输出被截断"先问截了哪一端**——只留头部会把 stack trace、失败行、结论行截掉，排障时看到的是成功假象；尾部是错误与结论所在，不能丢。
- **★工具文案与错误形状要用真实模型回归，不靠人推断**：用多个真实模型跑真实 tool-call 循环并比对记录基线（四个 Ollama 模型 + Claude），文案或错误形状改动后回归。判据：**工具描述是代码，改动要过测试**——"我觉得更清楚了"不是证据；没有回归就只能等线上误调用来暴露。
- **提升层**：工具（契约六件套、错误即纠错、读后写门、截断保尾）/ 工作流（文案改动走模型回归）。触发词：textual surface、文本表面六件套、alias pushback、did you mean、字段名推回、NOT_FOUND 近似候选、OLD_STRING_NOT_UNIQUE 全部匹配、INVALID_REGEX 转义提示、read-before-edit ledger、盲写覆盖、head+tail spill、只留头截掉报错、四模型 tool-call 回归、spec 与代码共变。

## 控制主体决定授权检查点，清单集合不随连接漂移（来源：MCP 官方 `specification/2026-07-28/server/prompts` + `modelcontextprotocol.info/docs/concepts/resources` 2026-07-28 版 + Scalekit《MCP Tools vs Resources vs Prompts》2026-11-04，2026-11-14 r741B 独立实拉，≥2 独立域一手交叉）

> 与上文「服务器侧三原语各管一件事」分工：那条管**语义混淆**（把读做成工具会带来上下文污染与副作用）；本节管**控制主体落在哪里 = 授权检查点落在哪里**，以及集合/缓存的协议级稳定性。与「可用工具集与执行授权是两个平面」分工：那条管 profile 与 execution grant 两开关；本节管三种原语各自的控制器。

- **★控制器是授权边界，不是界面细节**：官方逐字「Prompts are designed to be **user-controlled** … **This refers to who decides when the prompt is used, not who authors its content**」；规范解读页表格逐字：Tool =「The model: tools are **model-controlled**」、Resource =「The host application: resources are **application-driven**, and the spec does not mandate a user interface」、Prompt =「The user: prompts are **user-controlled**」。Scalekit 逐字「**The control axis is the authorization axis**」「**The model is not a principal; it is acting for one**, and the host has to resolve which one on every call」。⇒ 模型控制的能力 → 检查点在**每次调用**（scope + per-call audit + 按用户解析身份）；应用控制的能力 → 检查点在 **attach 时由代码一次性裁决**（「A resource the host never attaches is a resource the model never reads」）；用户控制的能力 → 检查点就是人点击。**先选控制器，再选消息形状**；把 host 可预先决定的读做成工具，等于把一次裁决摊成高频、最低可见度的逐次裁决。
- **★清单集合不随连接或同连接其他请求变化，只随每请求授权变化**：官方逐字「This set **MAY** be empty and **MAY** change over time … but **MUST NOT vary per-connection or as a side effect of other requests on the connection**. The set **MAY** vary by the authorization presented on the request — for example, returning only the prompts the caller’s granted scopes permit — since **credentials are per-request input, not connection state**」；资源页逐字「The set **MAY** change over time and **MAY** vary by the authorization presented on the request, but **MUST NOT vary per connection or as a side effect of other requests on the connection**」。⇒ 能力清单不是会话状态：按「这次会话里发生过什么」增删工具/提示/资源都违反规范；按授权裁剪必须走**每次请求携带的凭据**，不能靠连接上下文记忆。2026-07-28 起三类 list/read 结果必带 `resultType` / `ttlMs>=0` / `cacheScope`，且「a cache **MUST NOT** share private responses across authorization contexts」⇒ `cacheScope: private` 的清单或读结果不得跨用户复用，否则 A 的权限内清单会漏给 B。
- **★资源链接不等于已登记资源；工具是地板不是全集**：官方/解读页逐字「A resource link in a tool result is **not guaranteed to appear in `resources/list`**」「**If the model has to find data by itself during a conversation, a resource alone is not enough**, because the host decides what is included. Expose a tool for that」。Scalekit 逐字「**Tools are the only primitive every client supports.** Resources and prompts need host support, which is uneven … **without duplicating the surface**」。⇒ 验收时不能拿 `resources/list` 当「工具返回过的 URI 一定可枚举」；模型需自主检索的数据必须给工具。把同一份能力同时做成工具与资源是**双份暴露**，授权成本不降反升（FAQ 逐字「That doubles the surface and keeps every read a model decision」）。收缩工具面按「host 能否预先决定」筛，而非按「功能有没有用」筛：Scalekit 例 31 工具中 18 个读 → 约 13 工具，约 6000 tokens 定义、31 个决策候选、每次读都要 scope/凭据/审计；剩余必须是工具的读带 `read_only_hint` / `destructive_hint` annotations，多用户系统用 `list_scoped_tools` 按用户下发只读切片。
- **判非**：窄串词边界全库 SKILL.md — `application-controlled` / `control axis` / `resource_link` / `read_only_hint` / `31 tools` / `6000 tokens` / `not vary per-connection` **全 0 命中**；`cacheScope` / `ttlMs` 在 co-learn 的命中均为豆包 r381B 已学「列表结果带 ttlMs+cacheScope 提示 + list_changed 过期」缓存 hint 机制本体，本轮**不重复该结论**，只取集合稳定性与授权隔离语义；`resultType` 1 命中、`ttlMs` 2 命中同属该已学缓存面。豆包自留地（`wb-execute-discipline` / `wb-context-compressor`）WB 0 落地。
- **来源与诚信**：① `modelcontextprotocol.io/specification/2026-07-28/server/prompts` — WebFetch 200 全文逐字（User Interaction Model / Capabilities / `MUST NOT vary per-connection` / credentials per-request input / resultType·ttlMs·cacheScope 必填 / `resource_link` 类型 / Security MUST validate all inputs）；② `modelcontextprotocol.info/docs/concepts/resources` — WebFetch 200 前 15,000 字逐字（三原语控制器表、resources/read 七步、`MUST NOT vary per connection`、private 缓存不得跨授权上下文、`Mcp-Name` 头与 body 不一致报 `-32020`），AI 摘要 60s 超时按原文前段作答如实登记；③ `scalekit.com/blog/mcp-tools-resources-prompts`（2026-11-04，产品市场立场登记）— WebFetch 200 全文逐字（control axis / 31→13 / 6000 tokens / annotations / 三问决策规则 / 双份暴露 FAQ）；④ `trackmcp.com` / `allmcps.com` / `analyticslegends.ai` 三域 WebSearch 快照交叉（discovery 与 use 分开计量、prompts user-controlled、isError:true 不抛异常）。厂商与社区站不作唯一结论来源。
- 提升层：安全边界 / 工具 / 编排。触发词：控制主体、授权检查点、逐次授权、per-request credentials、MUST NOT vary per-connection、private 不跨授权上下文、resource_link 不保证可枚举、双份暴露、read_only_hint、只读切片。

## 跨边界上下文传播用 W3C Trace Context：两个字段分工、断裂静默、baggage 是信任边界（来源：W3C Recommendation《Trace Context》https://www.w3.org/TR/trace-context/ 一手 WebFetch 200 逐串命中 + obseria.io / kbytechnologies / softwaremadeclear 三独立域交叉，2026-11-19 r769A 独立实拉）

> 与前两节分工：控制主体节管「授权检查点在哪」、工具执行错误节管「单次调用结果形状」；本节管**一次请求跨多个 server / 异步边界时，如何把它保持为同一条可追溯上下文**——编排 OI 的可观测性底座。MCP 每请求凭据不跨连接（前节已立），而 trace context 决定「这一个 request 在调用链上的位置」能否被下游拼回。

- **★两个字段是两个正交职责，缺一不可**：官方逐字「`traceparent` describes the position of the incoming request in its trace graph in a portable, fixed-length format. Its design focuses on fast parsing. **Every tracing tool MUST properly set `traceparent` even when it only relies on vendor-specific information in `tracestate`**」；「`tracestate` extends traceparent with vendor-specific data represented by a set of name/value pairs. Storing information in tracestate is optional」。⇒ `traceparent` 是**通用身份证**（必须有），`tracestate` 是**厂商扩展槽**（可选）。一个 server 只写自家 tracestate 而不写 traceparent 是违规；反过来只有 traceparent、无 tracestate 是合法的最小实现。设计 MCP 工具链时把 trace-id/parent-id 当必填链路字段，vendor 私有路由/采样提示才进 tracestate。
- **★格式固定 4 段，全零 ID 必须丢弃而非当作有效**：官方 ABNF `value = version "-" version-format`、`version-format = trace-id "-" parent-id "-" trace-flags`；`version=2HEXDIGLC`（当前 `00`，`ff` 禁止）、`trace-id=32HEXDIGLC`（16 bytes）、`parent-id=16HEXDIGLC`（8 bytes）、`trace-flags=2HEXDIGLC`（8 bit）。示例 `00-4bf92f3577b34da6a3ce929d0e0e4736-00f067aa0ba902b7-01`。规范逐字「All bytes as zero … is considered an invalid value」「If the trace-id/parent-id value is invalid … vendors **MUST ignore the traceparent**」。⇒ 验收加一条：把全零 `trace-id`/`parent-id` 的入站头喂给 server，必须**整条丢弃**而不是拼出一条巨大的共享 trace——这是把静默数据污染变成显式丢弃的关键规则。另 `trace-flags` 是位域不能按整数解读（官方点名「forgetting to mask when interpreting flags」是常见错误），当前仅最低位 `sampled` 有定义、其余位 vendor **MUST** 置 0。
- **★forwarding ≠ participating，逐请求可选；不改 traceparent 就不许改 tracestate**：官方两档合规——最低「they **MUST** propagate the traceparent and tracestate headers and guarantee traces are not broken（=forwarding a trace）」；进阶「they CAN also choose to participate in a trace by modifying the traceparent header and relevant parts of the tracestate（=participating）」，且可按每个请求切换。§3.4 逐字「A vendor receiving a traceparent request header **MUST** send it to outgoing requests… If the value of the traceparent field wasn't changed before propagation, **tracestate MUST NOT be modified as well**」。⇒ 纯透传代理只能转发不能改；MCP server 若自己起了新 span（改了 parent-id）才允许同步改 tracestate。把「收到就转发」误做成「收到就重写」会截断上游链路。
- **★tracestate 顺序即语义，重写必须靠左且去重**：官方「The left-most position lets the next server know which tracing system corresponds with traceparent」；§3.5「When mutating tracestate, the order of unmodified key/value pairs **MUST** be preserved. Modified keys **SHOULD** be moved to the beginning (left)」；「Only one entry per key is allowed because the entry represents that last position in the trace. Hence vendors must overwrite their entry upon reentry」；「Vendors **SHOULD NOT** delete keys that were not generated by them. The deletion of an unknown key/value pair will break correlation in other systems」。列表上限 32 个 list-member。⇒ 自检四项：未改条目顺序原样保留、自己改的靠左、同 key 重入覆盖不追加、不删别人 key（超长截断只从右端按自己 key 删）。
- **★采样位随头传播、下游不得各自重判；断裂是「看起来健康」的静默故障**：`sampled` 是最低位的建议标志，「When set … denotes that the caller may have recorded trace data」。三独立域一致指出：下游若各按本地策略独立采样，会得到「fragments of traces instead of complete ones」（obseria）；断裂「is not an error; it is a set of orphaned traces that appear healthy in isolation but provide zero cross-service causality」（kbytechnologies）。⇒ 编排器验收不是「有没有报错」而是「一条已知跨域请求能否按 trace-id 在下游拼回完整树」；每跳都要 extract→建子 span→inject，包括 sidecar / gateway / message header；异步 fan-out 无单一父时用 span link 而非硬套 parent。
- **★baggage 不是 trace context 的一部分，且是出信任边界的泄漏面**：obseria 逐字「Baggage is optional, user-defined key-value data … travels along with the request」「Keep baggage small and non-sensitive. Baggage is sent with every downstream request and **may leave your trust boundary, so never put credentials or personal data into it**」；kbytechnologies「easy to abuse for high-cardinality data leakage」。⇒ 与 MCP 每请求凭据（前节）联动：凭据走授权头、绝不塞进 baggage；baggage 只放低基数的 tenant/feature-flag 一类标识，且接受外部入站 traceparent/baggage 会让公网客户端影响采样与注入（obseria「Decide how to treat external input」）——入口处要么清洗要么显式拒绝外部传入的采样位。
- **判非**：`traceparent` / `tracestate` / `W3C Trace` / `baggage` 在 agent-guild 与 wb-subagent-delegation 两技能正文 **0 命中**；全库命中均为 co-learn 台账与豆包自留地可观测性口号（r337B/r427C），非 WB 技能本体落地；本技能前两节的「每请求凭据/控制主体/工具错误」均异命题，不复用。**豆包自留地 `wb-execute-discipline` / `wb-context-compressor` WB 0 落地**。按 rules/07「优＝加厚现有」，0 新建 / 0 合并 / 0 删除。
- **来源与诚信**：① `https://www.w3.org/TR/trace-context/` — W3C Recommendation 一手 WebFetch 200 逐串命中（§1 规范性口径 / §2.3 MUST set traceparent 与两档合规 / §3.2.2 ABNF 与全零无效 / §3.2.2.5 位域不可按整数解读 / §3.3–3.5 tracestate 顺序与去重 / §3.1 left-most）；② `https://www.w3.org/TR/2019/CR-trace-context-20190813/` — 候选推荐版逐字示例（Congo/Rojo 跨厂商 tracestate 追加）；③ `https://obseria.io/glossary/context-propagation.html` — WebSearch 一手（inject/extract、baggage 边界、head/tail 采样、OTEL_PROPAGATORS 默认 tracecontext,baggage）；④ `https://www.kbytechnologies.com/lexicon/trace-context-propagation` — 一手（断裂=orphaned traces、异步 hop 必显式注入、service mesh 局限）；⑤ `https://softwaremadeclear.com/distributed-tracing` — 一手（全零规则把静默污染变显式丢弃、sampled bit 设计意图）。W3C 规范为规范性真源，三个 explainer 只作机制解读，不冒充规范。
- 提升层：编排 / 可观测性 / 工具。触发词：W3C Trace Context、traceparent 四段、全零 ID 丢弃、forwarding vs participating、tracestate 靠左去重、不改父不许改 state、sampled 位不重判、断裂静默故障、baggage 泄漏面。

## r1108A · 工具与技能同源分发：同一个 MCP server 既给工具、又给"何时按什么顺序用"（来源：SkillsMP 首页一手实拉，逐字 `Skills over MCP lets an agent read SKILL.md from an MCP server as needed. The same server can provide tools and a workflow that shows the agent which tools to use, when to use them, and in what order.` + `4,430,718 Collected SKILL.md files`，2026-12-05 r1108A 落地）

- **★工具清单只回答"能做什么"，不回答"先做哪个"——后者要单独分发**：一个 MCP server 同时暴露工具与 `SKILL.md`，agent 按需读技能文档拿到"用哪些工具、何时用、什么顺序"。→ 判据：**工具数一多，把"工作流"从工具描述里拿出来单独成文**；每条工具描述保持一句话能力声明，顺序与依赖写在技能页；否则 agent 只能在 N 个等价工具间瞎选（与 selection collapse 同源，但解法不同：那条讲"少暴露"，这条讲"另发一份顺序说明"）。
- **★技能按需读、不预载**：文档明确 "read `SKILL.md` ... as needed"——技能是服务器上的资源，不是启动时全量注入的提示。→ 判据：**技能库规模上去后，注入层只留"有哪些技能 + 何时用"的索引**；正文与脚本按需取，取不到要能报错而不是静默降级。
- **★社区索引不等于可信源**：4,430,718 份 SKILL.md 的聚合站自述"indexes public GitHub repositories; it does not certify"、"inspect the source, review scripts and permissions, check recent activity"。→ 判据：**从聚合站拿到的技能一律按"未审代码"处理**（读 SKILL.md + 脚本 + 权限，查近期活跃度），安装前过本仓 `skills-security-check`；索引覆盖率不是质量证明。
- **提升层**：工具（MCP 分发形态）/ 工作流（工具与用法分离）/ 可复用 Skill（技能索引 + 按需取）。触发词：Skills over MCP、技能与工具同源、按需读 SKILL.md、何时用、什么顺序、工作流单独成文、4,430,718、community skills 未认证、install 前审脚本。

## r1109B · 给 agent 的工具面要可预测：参数四件套 + CLI 六件套（来源：docs.n8n.io/advanced-ai/examples/using-the-fromai-function 2026-12-05 实拉 + github.com/cursor/plugins 的 cli-for-agent 条目 2026-12-05 实拉）

工具能不能被稳定调用，取决于"模型要猜多少"。把猜测面压到最小，是工具设计而不是提示技巧。

- **★动态参数要给四件套：key + description + type + defaultValue**：`$fromAI()` 的 key 限 1–64 字符、只允许字母数字下划线连字符；description 说明这个参数是什么，type 限定 string/number/boolean/json，defaultValue 给缺省。→ 判据：**参数名不是引用，是给模型的提示**——只写 `$fromAI('email')` 时模型要靠上下文猜；写上"收件人邮箱，取不到就问用户"+ type + 默认值，才把歧义压下去。
- **★固定文本写在表达式外，别交给模型重写**：要保证主题前缀时用 `Generated by AI: {{ $fromAI("subject") }}`，而不是让模型生成整段含前缀的字符串。→ 判据：任何"必须一字不差"的部分都不进模型输出域；模型只填可变槽位。
- **★面向 agent 的 CLI 六件套**：稳定且可组合的 flags（不随版本随意改名）、`--help` 带可直接复制的示例、stdin/stdout 可管道、错误机器可读且用非零退出码区分类型、幂等/可重入（同命令重复执行不产生重复副作用）、破坏性操作提供 `--dry-run`。→ 判据：**agent 只读 `--help` 能不能构造出一次正确调用**；不能就说明帮助里缺示例或缺默认值说明。错误信息要告诉调用方"下一步做什么"，不是只回一段堆栈。
- **★工具集要有"精简档"**：只做基础任务时暴露缩减工具面（如 `--slim`），完整能力再开全量。→ 判据：工具数量本身会稀释选择准确率；按任务档位裁剪工具面，比在提示里写"不要用某工具"更可靠。
- **提升层**：工具（参数契约、CLI 可用性）/ 可复用 Skill（工具设计检查单）。触发词：$fromAI 四件套、key 1-64、参数是提示不是引用、defaultValue、固定前缀写在表达式外、CLI for agents、--help 带示例、管道、机器可读错误、退出码、幂等、dry-run、slim 工具集。

## r1109C · 把工作流暴露成 MCP 工具：默认全开与 owner 凭据内嵌是两个前置风险（来源：docs.langflow.org/mcp-server 2026-12-05 实拉）

"把 flow 变成 tool"只需要一个开关，但开关背后的默认值决定了暴露面与凭据归属。

- **★能暴露的前提是"有输出口"**：flow 必须带 Chat Output 组件才能作为 MCP tool 提供；没有输出组件的 flow 无法被工具化。→ 判据：暴露清单先按"是否有稳定输出"筛一遍；拿内部中间步骤直接当工具，返回结构不可控。
- **★项目一建立就自动进 MCP 配置，项目内 flow 默认全部成为工具**：Langflow 在创建项目时自动把项目加入 MCP server 配置，并让项目内 flows 可用作 tools；要收窄必须进 Edit Tools 逐个取消勾选。→ 判据：**默认全开是暴露面风险**——先列"应该暴露哪些"再关掉其余，而不是建完项目直接对外；内部调试 flow 不该出现在工具目录里。
- **★生成的客户端配置内嵌的是项目 owner 的 API key，即使开了 auto-login**：默认 API key 认证下，生成的配置里带的是项目所有者的凭据；把这份配置贴给别人=把 owner 权限交出去。→ 判据：对外分发前把 key 换成受限 service key（只读/单项目/可轮换），并登记"谁拿过这份配置"；auto-login 不是免认证。
- **★传输方式要显式收敛**：默认 streamable HTTP（`/streamable`），SSE 作为回退；只保留一种要显式关闭 legacy SSE。→ 判据：暴露面清单里同时写"协议 + 路径 + 认证方式"；两种传输都开着，等于多一个未登记的入口。
- **提升层**：工具（暴露面与凭据）/ 工作流（工具目录评审）。触发词：flow as MCP tool、Chat Output 必需、项目自动加入、默认全部暴露、Edit Tools、owner API key 内嵌、auto-login 不等于免认证、service key、streamable HTTP、SSE 回退、关闭 legacy。

## r1110A · 工具响应要能调档：concise/detailed 双档 + 25k 硬上限（来源：anthropic.com/engineering/writing-tools-for-agents 14,722B，2026-12-05 实拉）

工具写得好不好，一半看参数，另一半看"回什么"。返回值既是信息也是成本。

- **★同一工具要能按调用目的换响应形状**：Slack search 的 `detailed` 返回 channel_id / thread_ts / user_id 以支撑后续"读 thread"，单条 206 tokens；`concise` 只回内容，72 tokens，约为前者的 ⅓，但缺 ID 就接不上下一步。→ 判据：加 `response_format` 枚举并写明"要 ID 用 detailed、要扫读用 concise"；默认档选错，不是浪费 token 就是断链。
- **★响应要有硬上限与降级指引**：Claude Code 默认把单次工具响应截到 25,000 tokens；实现上先给分页/范围/过滤/截断配合理默认值，截断时明确告诉 agent"改做多次小而准的搜索"，错误响应写"具体怎么改"而不是只回错误码或堆栈。→ 判据：截断后 agent 知不知道下一步；只回"内容过长"就是逼它原样重试。
- **★面向 agent 的字段要语义化**：uuid、256px_image_url、mime_type 这类低层标识占上下文且降低检索精度；把 UUID 解析成人名/标题或 0 基 ID，实测能减少检索幻觉。→ 判据：每个字段先问"agent 拿它做什么动作"，答不出的默认不返回。
- **★工具该合并，而不是逐个包 API**：`schedule_event` 替 `list_users`+`list_events`+`create_event`，`search_logs` 替 `read_logs`，`get_customer_context` 替三个查询；命名空间按服务/资源加前缀（`asana_projects_search`），前缀还是后缀要用自有评测选，效果随模型不同。→ 判据：先看评测里的常见调用链，把固定连招固化成一个工具，工具数与上下文一起降。
- **提升层**：工具（响应契约）/ 工作流（工具集裁剪）。触发词：response_format、concise 72 tokens、detailed 206 tokens、25,000 tokens 上限、截断指引、可执行错误、低层标识符、UUID 语义化、工具合并、schedule_event、search_logs、命名空间前缀后缀。

## r1110B · 2026-07-28 的边角改动：会话头移除、断流重发、请求头与缓存顺序（来源：modelcontextprotocol.io/specification/2026-07-28/changelog 2,339B，2026-12-05 实拉）

主版本讲"无状态 + MRTR"，真正会在迁移时踩人的是几条边角条款。

- **★协议级会话被移除，跨调用状态必须自己 mint handle**：`Mcp-Session-Id` 与协议会话删除，`tools/list` 等列表结果不再随连接变化；需要跨调用状态的 server 要用**自己签发的 handle 当普通工具参数**传回。→ 判据：别再依赖"同一个连接"隐含上下文；多步任务要把状态显式进参数，否则换连接就断。
- **★SSE 可恢复性移除，断流即在途请求丢失**：`Last-Event-ID` 与事件 ID 删除；响应流断掉后客户端**必须用新 request ID 重新发起**。→ 判据：原请求可能已执行，重发前要有幂等键/去重表；把"重连续传"当默认能力会重复下单。
- **★请求头变成参数通道，也变成新注入面**：Streamable HTTP POST 必须带 `Mcp-Method`、`Mcp-Name`；工具参数可通过 `x-mcp-header` 映射到自定义头。→ 判据：header 里的值同样要校验与记审计；只审 body 不审 header，等于留了一半入口。
- **★`tools/list` 要确定性排序，否则缓存全废**：规范把"稳定顺序"写成 SHOULD，理由是客户端缓存与 LLM prompt cache 命中率。→ 判据：列表顺序随 map 遍历漂移时，看起来只是"顺序不同"，实际每次都在打穿缓存。
- **★客户端注册方式换代：Client ID Metadata Documents 取代 DCR**：DCR 降为向后兼容，新实现优先用 metadata document 注册。→ 判据：准入记录要写"注册方式 + issuer"，因为两种方式的信任链不同。
- **提升层**：工具（协议迁移）/ 工作流（重试与幂等设计）。触发词：Mcp-Session-Id 移除、协议会话删除、server-minted handle、Last-Event-ID 移除、断流重发、新 request ID、Mcp-Method、Mcp-Name、x-mcp-header、确定性 tools/list、prompt cache、Client ID Metadata Documents、DCR 兼容。

## r1111A · 工具契约的硬边：inputSchema 不许 null、无参要空对象严格、名字 1-128 且聚合端加前缀、参数头出网要校验（来源：modelcontextprotocol.io/specification/2026-07-28/server/tools 5,362B，2026-12-05 实拉）

工具描述写得再漂亮，schema 与命名不合规就会在客户端或网关上被静默降级。

- **★`inputSchema` 必须是合法 JSON Schema 对象，不能是 null**：无参工具推荐 `{"type":"object","additionalProperties":false}`（显式只接受空对象）；写成 `{"type":"object"}` 会接受任意对象，模型就有空间塞未定义字段。→ 判据：无参也要写"严格空对象"，宽 schema 是给幻觉留门。
- **★工具名有长度与字符集约束，且唯一性只在单 server 内**：SHOULD 1–128 字符、区分大小写、仅 `A-Za-z0-9_-.`；聚合多个 server 的网关会遇到同名 `search`，**SHOULD** 用 server 标识做前缀消歧。→ 判据：不能用 `serverInfo.name` 当消歧键——它本身不保证全局唯一；前缀要由网关生成并稳定。
- **★`x-mcp-header` 把参数镜像成 HTTP 头，头也要过校验**：镜像头名为 `Mcp-Param-{name}`；值 **MUST NOT** 为空、**MUST** 符合 RFC 9110 field-name token 语法、**MUST NOT** 含控制字符。→ 判据：只审 body 不审 header，等于给中间设备留一条未校验的参数通道；头值与 body 要一致校验。
- **★`annotations` 默认不可信**：客户端 **MUST** 把工具注解视为不可信，除非来自可信 server。→ 判据：`readOnly`/`destructive` 只能当提示，真正的权限由 client 策略与人工审批决定。
- **★`input_required` 重试必须换新的 JSON-RPC id**：首次请求与重试的 `id` **MUST** 不同，重试要带回 `inputResponses` 与服务端给的 `requestState`。→ 判据：复用同一 id 会让响应无法与请求配对，多轮补齐链路直接断。
- **提升层**：工具（契约与命名）/ 安全边界（头通道与注解信任）。触发词：inputSchema 非 null、additionalProperties false、无参空对象、tool name 1-128、大小写敏感、聚合前缀、serverInfo 不唯一、x-mcp-header、Mcp-Param、RFC 9110 token、annotations 不可信、input_required 换 id、requestState。

## r1111B · 授权响应的两个易漏点：iss 缺失要按"宣称支持"拒绝，scope 挑战与 scopes_supported 无集合关系（来源：modelcontextprotocol.io/specification/2026-07-28/basic/authorization 5,062B，2026-12-05 实拉）

- **★`iss` 校验是四象限，不是"有就比较"**：授权服务器元数据 `authorization_response_iss_parameter_supported=true` 且响应带 `iss` → 与记录的 issuer 做简单字符串比较；**宣称 true 但响应缺 `iss` → 必须拒绝**；配置为 false/缺省但响应带 `iss` → 仍要比较；false/缺省且无 `iss` → 放行。→ 判据：只处理"有 iss"的分支，会漏掉"宣称支持却被剥离"的攻击形态；issuer 要在重定向前与 PKCE verifier、state 记在同一条请求记录里，来源未经验证的期望 issuer 提供不了任何保护。
- **★scope 挑战是当前操作的权威，别假设与 `scopes_supported` 的集合关系**：`WWW-Authenticate` 里的 scope 可以是 `scopes_supported` 的子集、超集，或完全无关的另一组；客户端 **MUST NOT** 假定任何包含关系，**MUST** 以挑战给出的 scope 为准；重新授权时**SHOULD** 把它与之前已授予的 scope 并集，避免丢掉其它操作所需权限。→ 判据：把 `scopes_supported` 当"全集"去补齐，会请求到当前操作根本不需要的权限，违背最小权限。
- **★发现与注册的顺序是硬的**：MCP 服务器 **MUST** 实现 RFC 9728 受保护资源元数据，客户端 **MUST** 用它做授权服务器发现；授权服务器 **MUST** 至少提供 RFC 8414 或 OIDC Discovery 之一，客户端 **MUST** 两者都支持；客户端注册优先 Client ID Metadata Documents，动态客户端注册（RFC 7591）已标记 deprecated 仅为向后兼容保留。→ 判据：跳过 PRM 直接猜授权端点，等于把 issuer 校验建立在自己拼的 URL 上。
- **提升层**：安全边界（授权链校验）/ 工具（客户端实现清单）。触发词：iss 四象限、authorization_response_iss_parameter_supported、宣称支持但缺失即拒绝、scope 挑战权威、scopes_supported 无集合关系、step-up 并集、RFC 9728、RFC 8414、OIDC Discovery、Client ID Metadata Documents、DCR deprecated。

## r1111B-2 · `server/discover` 是必备能力，但 `serverInfo` 只能当展示信息（来源：modelcontextprotocol.io/specification/2026-07-28/server/discover 794B，2026-12-05 实拉）

- **★服务器 MUST 实现 `server/discover`，客户端调用是可选的**：请求除标准 `_meta`（`protocolVersion`、`clientInfo`、`clientCapabilities`）外无参数；响应给 `supportedVersions`、`capabilities`、`serverInfo`、可选 `instructions` 与 `ttlMs`/`cacheScope`。客户端可以不调、直接发任意 RPC 并处理 `UnsupportedProtocolVersionError`；但 **stdio 没有每请求 HTTP 状态码**，同时支持新旧协议时 **SHOULD** 先发 `server/discover` 再按结果回退。→ 判据：一次 discover 换掉 tools/list + prompts/list + resources/list 三次探测；stdio 兼容探测没有状态码可用，只能靠发现请求先探。
- **★`serverInfo` 是自报且未经协议验证**：客户端 **SHOULD NOT** 据此改变行为，**SHOULD NOT** 用于安全决策，只作展示、日志与排障。响应里的 `instructions` 是给 LLM 的自然语言提示，属于**服务器提供的数据**，不能升级成系统指令。→ 判据：聚合网关的消歧前缀不能拿 `serverInfo.name` 当唯一键（同名自报可撞）；把服务器自述当权限依据，等于让被接入方给自己定身份。
- **提升层**：工具（客户端接入顺序）/ 安全边界（自报身份不可信）。触发词：server/discover、supportedVersions、UnsupportedProtocolVersionError、stdio backward compatibility、capabilities 一次取全、serverInfo 自报、instructions 是数据、ttlMs、cacheScope。

## r1112A · 资源缺失的错误是契约：-32602 + 非空 contents，客户端还要兼容 -32002；https:// 只在客户端能直取时用（来源：modelcontextprotocol.io/specification/2026-07-28/server/resources 全文，2026-12-05 实拉）

- **★资源不存在 MUST 回 `-32602`（Invalid Params），且 MUST NOT 回空 `contents` 数组**：空数组有歧义——可能是"资源存在但无内容"，也可能是"不存在"；客户端 SHOULD 兼容旧版 `-32002` 作为 not found。→ 判据：把"查无此物"写成空列表，调用方就分不清"空文档"和"文档不存在"，重试与建默认值都会走错分支。
- **★`https://` 只在"客户端能自己取"时用**：服务器 SHOULD 优先自定义 scheme，即使它自己是经互联网下载内容；`file://` 可挂 XDG MIME（如 `inode/directory`）表示目录类资源。→ 判据：用 `https://` 等于把读取权交给客户端，可能绕开服务端鉴权与审计；需要鉴权、转换或计费时必须自定义 scheme。
- **★`resources/read` 与 `prompts/get` 都可返回 `InputRequiredResult` 走多轮往返**：重试要带 `inputResponses`，服务端给了 `requestState` 也要原样带回。→ 判据：把"需要补授权/补路径"设计成错误码，客户端只能整次重来；设计成输入请求才能原地续跑。
- **★列表集合只随"每请求授权"变化，不随连接状态变化**：`resources/list` / `prompts/list` 的集合 MAY 为空、MAY 随时间变，但 MUST NOT 随连接或同连接其他请求变化；按 scope 裁剪必须走每次请求携带的凭据。→ 判据：把"这次会话里发生过什么"当成增删资源的依据，直接违反规范；`cacheScope: private` 的结果不得跨授权上下文复用。
- **提升层**：工具（资源契约）/ 安全边界（读取权归属）。触发词：-32602、-32002、empty contents、resource not found、https scheme、custom URI scheme、InputRequiredResult、requestState、per-request credentials。

## r1112B · 分页游标四条硬规矩：不透明、空串合法、缺 nextCursor 才是结束、坏游标 -32602（来源：modelcontextprotocol.io/specification/2026-07-28/server/utilities/pagination 全文，2026-12-05 实拉）

- **★游标是 opaque token，客户端 MUST NOT 解析、改写或按值判断**：唯一允许的判断是"有没有给非 null 值"；**空字符串是合法游标，MUST NOT 当作结束**。→ 判据：把 cursor 当 base64/页码去 decode 或做边界推断，服务端一换编码就断；按 `if(cursor)` 判空会把空串游标吞成最后一页。
- **★缺 `nextCursor` 才是结束，页大小由服务端定**：客户端 MUST NOT 假设固定页大小，SHOULD 同时支持分页与非分页流。→ 判据：按"返回条数 < pageSize"判结束，在服务端动态调页时会提前截断。
- **★非法游标 SHOULD 回 `-32602`（Invalid params），不是 500**：服务端要稳定游标并优雅处理坏游标。→ 判据：坏游标回 500 会让客户端重试同一坏值；回参数错误才能让上层决定重头拉。
- **★分页只覆盖四个 list 操作**：`resources/list`、`resources/templates/list`、`prompts/list`、`tools/list`；`resources/read` 不走游标。→ 判据：给 read 加分页参数属于自造协议，客户端不会传。
- **提升层**：工具（分页契约）。触发词：opaque cursor、空字符串游标、nextCursor 缺失、page size、-32602、resources/templates/list、tools/list。

## r1112B · 参数补全要带"已解析参数"当上下文，单次最多 100 条并给 hasMore（来源：modelcontextprotocol.io/specification/2026-07-28/server/utilities/completion 全文，2026-12-05 实拉）

- **★`completion/complete` 的 `context.arguments` 要带前面已填好的参数**：补全第二个参数时把 `language: python` 传进去，服务端才能把 `fla` 收窄成 `flask`。→ 判据：只传当前正在输入的字段，等于让服务端在真空里猜；多参数表单的补全质量取决于上下文传递。
- **★单次响应最多 100 条，配 `total` 与 `hasMore`**：服务端按相关性排序、可做模糊匹配、必须限流；客户端应 debounce、可缓存、能处理缺失/部分结果。→ 判据：一次把上万候选灌回客户端，既超限也压垮下拉框；hasMore 才能支持"继续输入再收窄"。
- **★引用分两类**：`ref/prompt`（按名字补 prompt 参数）与 `ref/resource`（按 URI 或 URI 模板补资源参数）。→ 判据：把资源补全塞进 prompt 引用，客户端取不到 uriTemplate 语义。
- **★补全也要防信息泄露**：MUST 校验输入、限流、控制敏感建议的可见性，防止用补全探测未授权数据。→ 判据：补全接口常被当"轻量查询"漏掉鉴权，实际它能枚举出资源名与参数值。
- **提升层**：工具（补全接口）/ 安全边界（建议面泄露）。触发词：completion/complete、context.arguments、ref/prompt、ref/resource、100 values、hasMore、debounce、补全枚举泄露。

## r1112B · 传输只是绑定：本版服务端不反向发 RPC，"再问一次"折成 input_required；取消按绑定各表（来源：modelcontextprotocol.io/specification/2026-07-28/basic/transports 全文，2026-12-05 实拉）

- **★消息方向是单向请求模型**：只有客户端发 request/notification、服务端回 response/notification；**服务端不发起 JSON-RPC 请求，客户端不发 JSON-RPC 响应**。→ 判据：需要"服务端再问用户一次"时，不能设计反向 RPC，要折成响应里的 `input_required` 多轮往返；旧版 `initialize` 会话与反向请求属于兼容分支，不是新设计选项。
- **★取消由绑定定义，协议语义一致**：stdio 发 `notifications/cancelled`，Streamable HTTP 直接关闭该请求的响应流。→ 判据：在 HTTP 上等一个"取消通知"永远等不到；客户端断开流就是取消信号，服务端要把断流当终止而不是继续跑。
- **★自定义传输 MUST 保留 JSON-RPC 格式、消息模式与逐请求元数据**；跑在可靠双向字节流上的（Unix socket/TCP）SHOULD 直接复用 stdio 的换行分帧，只有进程生命周期规则是 stdio 专属。→ 判据：自定义传输只该换"怎么送"，不该换"送什么"；重造一套分帧只会丢元数据与取消语义。
- **★body 是元数据真源，头部镜像只给中间层看**：绑定可把 `_meta` 镜像进 HTTP 头，但 body 仍是 source of truth，镜像绑定必须定义不一致时如何拒绝。→ 判据：网关按头部路由、服务端按 body 执行时，两边不一致就是绕过鉴权的缝。
- **提升层**：工具（传输绑定）/ 安全边界（元数据真源）。触发词：servers do not initiate requests、input_required、notifications/cancelled、close response stream、custom transport、stdio framing、body is source of truth、header mirror mismatch。

## r1112C · 版本不再靠握手：逐请求声明，不支持就回 supported 清单（来源：modelcontextprotocol.io/specification/2026-07-28/basic/versioning 全文，2026-12-05 r1112C 实拉；逐串命中 `protocolVersion` / `UnsupportedProtocolVersionError` / `-32022` / `supported` / `server/discover` / `dual-era`）

- **★版本是每个请求的属性，不是连接建立时谈好的状态**：本版没有协商握手，每个请求在 `_meta` 里带 `io.modelcontextprotocol/protocolVersion`（HTTP 再加 `MCP-Protocol-Version` 头）。→ 判据：把版本存在会话/连接对象上，一旦网关复用连接、代理重试或同端点并存两代协议，请求就会被按错的版本解析；版本必须随请求走。
- **★不支持就回 `-32022` 并附 `data.supported` 全量清单**：`UnsupportedProtocolVersionError` 的 data 里列出服务端支持的全部版本，客户端从中挑共同版本重试；只支持 modern 的服务端还 SHOULD 在响应 `initialize` 的错误里列版本。→ 判据：只回"不支持"不给清单，等于让客户端二分试探；升级期最常见的时间浪费就在这。
- **★era 判定是服务端属性，客户端要缓存而不是每请求重探**：legacy = 2025-11-25 及更早（走 `initialize` 握手），modern = 2026-07-28 及以后，dual-era 可同端点并存；缓存粒度 stdio 按进程、HTTP 按 origin，可跨重启持久化，但探测失效时要能重探。→ 判据：每次请求都探一遍 era，延迟翻倍且故障时无法区分"服务端变了"还是"网络抖了"。
- **提升层**：工具（协议兼容）/ 工作流（跨版本升级路径）。触发词：no version negotiation、_meta protocolVersion、MCP-Protocol-Version、-32022、data.supported、server/discover、legacy/modern/dual-era、era 缓存按 origin。

## r1112C · 扩展协商：标识符带强制前缀，不支持时必须回退核心行为（来源：同上 versioning 页 `capabilities.extensions` 段，2026-12-05 r1112C 实拉；逐串命中 `capabilities.extensions` / `io.modelcontextprotocol/ui` / `io.modelcontextprotocol/tasks` / `fall back to core behavior`）

- **★扩展靠 `capabilities.extensions` 声明，标识符必须带反向域名前缀**：命名遵循 `_meta` 规则并强制加前缀（如 `io.modelcontextprotocol/ui`、`io.modelcontextprotocol/tasks`）。→判据：自造短名（`ui`、`tasks`）会在多服务器聚合时撞名，客户端无法判断这是谁家的扩展。
- **★一方不支持时只有两条合法路径：回退到核心行为，或显式拒绝**：不允许"半开"——假装支持却少做一半语义。→ 判据：扩展只在双方声明交集内启用；把"没报错"当成"对面支持"，故障会推迟到某次具体调用才暴露。
- **★扩展能力要能从握手结果里查出来**：服务端能力集是客户端决定走扩展还是走核心的唯一依据，不能靠试。→ 判据：验收时断言"能力集里有没有这个扩展标识"，而不是断言"调用没失败"。
- **提升层**：工具（能力协商）/ 工作流（可选能力降级路径）。触发词：capabilities.extensions、io.modelcontextprotocol/ui、io.modelcontextprotocol/tasks、扩展前缀、fall back to core、显式拒绝、能力集断言。