---
name: google-antigravity-sdk
version: 1.0.0
module: OI
modules: OI,EI
description: "使用 Google Antigravity（AGY）Python SDK 设计、配置与调试自治 Agent 及多 Agent 系统（含云端 Gemini/Vertex、本地 LiteRT/Ollama、MCP 挂载、生命周期 Hooks、Token 预算熔断与上下文压缩）。适用：开发或编排 google-antigravity SDK 应用。不适用：反重力桌面客户端日常套餐/定制问答（转 antigravity-guide）或通用子代理运行时委派纪律（转 wb-subagent-delegation）。"
---

# Google Antigravity Python SDK 开发与编排指南（google-antigravity-sdk）

基于官方 `google-antigravity` Python SDK 构建、配置与调试单体及多层级自治 Agent 系统，覆盖认证路由、工具与 MCP 权限、生命周期钩子、主动预算上限及长会话上下文压缩（本地化自官方插件 `google-antigravity-sdk` v0.0.9，全量参考与示例完整随包保留）。

## 一、相邻分工

| 场景 | 归属技能 |
| --- | --- |
| 用 `google-antigravity` Python SDK 编写/配置/调试 Agent 代码 | **本技能** |
| 查询 Google Cloud / Gemini / Antigravity 最新线上官方文档 | `research/official-docs-retrieval` |
| 通用多 Agent 委派准入、任务书与公告板编队纪律 | `engineering/wb-subagent-delegation` |
| 给 Agent 划分「指令 + 知识 + 工具」装配边界 | `engineering/agent-capability-assembly` |

## 二、环境与认证前置检查

1. **依赖核验**：先检查目标项目 `pyproject.toml` 或 `requirements.txt` 是否已声明并安装 `google-antigravity`。
2. **三类模型与凭据配置（按部署环境选一）**：
   - **云端 Gemini（默认 `LocalAgentConfig`）**：读取环境变量 `GEMINI_API_KEY` 或 `.env`（绝不硬编码密钥入库；缺凭据时引导至 `https://aistudio.google.com/app/api-keys` 创建）。
   - **企业 Vertex AI 模式**：标准模式走 `gcloud auth application-default login` 并在 `LocalAgentConfig` 设 `vertex=True, project=..., location=...`；Express 模式设 `vertex=True, api_key=...` 无需 ADC。
   - **纯本地离线模型（零 API Key）**：端侧推理用 `LiteRTAgentConfig`（如 Gemma 4 26B），本地 OpenAI 兼容服务端（Ollama / LM Studio）用 `LocalOpenAIAgentConfig`，详见 `references/local_models.md` 与 `references/examples/local_models.md`。

## 三、核心架构与专题按需路由表

按具体开发任务只读命中的参考文件（避免一次全载撑爆上下文）：

| 主题 | 架构参考（`references/`） | 代码示例（`references/examples/`） |
| --- | --- | --- |
| 核心对象（Agent / Conversation / Connection）与流式输出 | `references/architecture.md` | `references/examples/hello_world.md` |
| 模型选择、`agent_behavior`（自治 vs 交互）与重试退避 | `references/agent_configuration.md` | `references/examples/customizing_retries.md`、`references/examples/persona_config.md` |
| 自定义 Python 函数工具、内置工具状态与 Web 检索配对 | `references/built_in_tools.md` | `references/examples/custom_tool.md`、`references/examples/web_tools.md` |
| MCP 服务端接入（Stdio / SSE）与工具权限谓词 | `references/mcp_integration.md` | `references/examples/mcp_tools.md` |
| 安全策略、执行序解析与 OS 级终端沙箱 | `references/safety_policies.md` | `references/examples/agent_skills.md` |
| 多层级子代理委派（`max_subagent_depth` / `allowed_subagents`） | `references/architecture.md` | `references/examples/subagents.md` |
| 生命周期 Hooks、错误恢复、流取消与后台定时/文件触发 | `references/error_handling.md` | `references/examples/hooks.md`、`references/examples/cancellation.md`、`references/examples/periodic_trigger.md` |
| Token/调用次数主动预算控制（`StopReason`）与会话持久化/压缩 | `references/observability.md` | `references/examples/budget_limits.md`、`references/examples/compaction.md`、`references/examples/persistence.md` |
| 结构化 Pydantic JSON 输出、多模态与数据目录覆盖 | `references/agent_configuration.md` | `references/examples/structured_output.md`、`references/examples/multimodal.md`、`references/examples/app_data_dir_override.md` |
