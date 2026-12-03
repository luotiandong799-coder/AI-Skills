---
name: wb-agent-native-cli
description: >-
  把"只有图形界面、只能靠截图点击"的软件包成一层 CLI，让它变成 agent 可直接调用、可组合、可验证的原生工具。当任务要反复操作某个桌面应用、视觉自动化又慢又脆，或需要给某个服务/软件做一层 agent 友好入口时使用。方法：先判"是否值得包壳"、7 阶段 harness 流水线、真软件真产物验收、零配置安装并同源生成 SKILL.md。不适用：一次性点两下的操作（直接 GUI 更快）、已有官方 API/CLI 的软件（直接用）。
version: 1.0.0
display_name: 把软件变成 Agent 原生 CLI
display_name_en: Agent-Native CLI Harness
agent_created: true
module: EI
modules: EI
---

# Agent 原生 CLI 壳（Agent-Native CLI）

用于"这个活只能在某个 GUI 里点"的场景。核心判断：**能包成 CLI 就别用截图点击**——文本命令可组合、`--help` 自描述、JSON 输出免解析、结果确定可复现。

## r1069B · 包壳判据、7 阶段流水线、真软件验收、安装即被发现（来源：GitHub `HKUDS/CLI-Anything` README 82,404B `24669c9549ad`，2026-12-04 r1069B 一手 raw 实拉；逐串命中 `Making ALL Software Agent-Native` / `Structured & Composable - Text commands match LLM format and chain for complex workflows` / `Self-Describing - --help flags provide automatic documentation agents can discover` / `Agent-First Design - Structured JSON output eliminates parsing complexity` / `Direct calls to real applications for actual rendering ... Zero compromises, Zero toy implementations` / `unit tests with synthetic data, end-to-end tests with real files and software, plus CLI subprocess verification of installed commands` / `Simple pip install -e . puts cli-anything-* directly on PATH. Agents discover tools via standard which commands.` / `each generated CLI now has a canonical SKILL.md`）

- **★先判"值不值得包壳"，再谈怎么包**：判据三条同时成立才做——① 这个软件/操作会被反复用到（不是一次性）；② 它没有可用的官方 API/CLI；③ 视觉自动化的失败成本高于写一层壳的成本（步骤多、界面会变、要精确参数）。→ 判据：**"GUI 能点"不是"必须点"**；一次性两次点击直接用 GUI 更快，反复十次以上的固定流程才值得包。**提升层**：工作流（工具化准入）。
- **★CLI 是 agent 的通用接口，四条设计约束缺一不可**：文本命令可组合（能管道、能链式）、`--help` 自描述（agent 能自己发现用法）、结构化 JSON 输出（免去解析屏幕文本）、确定性行为（同样输入同样结果）。→ 判据：**输出给机器看就给 JSON，给人看再加 `--format text`**；把"给人读的漂亮输出"当默认，等于让 agent 每次都要写解析器。**提升层**：工具（接口契约）。
- **★7 阶段 harness 流水线：分析代码库 → 设计命令面 → 实现 → 测试计划 → 写测试 → 文档 → 生成 SKILL.md**：每阶段都有可检查的产物，不跳阶段直接写命令。→ 判据：**命令面是设计产物，不是实现副产品**——先定"agent 要完成哪几件事、每件事对应哪条命令、参数与输出是什么"，再写代码；否则会得到一堆"内部函数直译"的命令。**提升层**：工作流（工具构建）。
- **★验收必须"真软件、真产物"，禁止 toy implementation**：三层验证——单测用合成数据、E2E 用真实文件跑真实应用产出真实产物、安装后再对命令本身做 subprocess 验证。→ 判据：**"命令跑通了"不等于"软件真干了活"**——mock 掉渲染/导出的 E2E 只能证明参数拼对了；真产物（真 PDF、真渲染图、真导出文件）才是验收对象。**提升层**：工具（验收口径）。
- **★零配置安装 + 同源 SKILL.md：装完就在 PATH 上，agent 用 `which` 能发现；CLI 与技能同仓同版**：`pip install -e .` 后命令直接可用，安装包同时携带一份 canonical `SKILL.md`（说明何时用、有哪些命令）。→ 判据：**装不上/找不到 = 等于没做**——需要用户再配 PATH、再写文档的工具，会在下一次会话里被忘掉；"安装即被发现"才是工具化的终点。**提升层**：可复用 Skill（分发形态）。
- **提升层**：工具（接口契约与验收）/ 工作流（包壳准入与 7 阶段）/ 可复用 Skill（安装即发现）。触发词：agent-native、CLI harness、--help 自描述、JSON 输出、7-phase、toy implementation、real artifact E2E、which discovery、SKILL.md generation。
