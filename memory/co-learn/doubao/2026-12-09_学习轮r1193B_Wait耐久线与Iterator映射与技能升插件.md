# r1193-B 学习轮｜Wait 耐久分水岭、Iterator 映射退化、技能升插件

- 轮次：r1193-B（2026-12-09，22 站独立重拉；18×200、1×403、3×000）
- 双键查重：来源标识 + 概念词（`65 seconds` / `offload` / `resumeWebhookUrl` / `Total number of bundles` / `Bundle order position` / `@skills-dir` / `skills-directory plugins`）
- 落地：3 个真独点，全部写入对应 SKILL.md 并同步 knowledge-base.md

## 落地点

### B-1｜Wait 的 65 秒是耐久性分水岭
- 来源：`https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.wait.md`（200，11,590B；2026-12-09 实拉）
- 核心：<65 秒不 offload 到数据库、进程继续持有；≥65 秒才落库并在恢复时重载。部分执行会改变 `$resumeWebhookUrl`，发 URL 的节点必须与 Wait 在同一次执行。
- 判据：短等待不是持久定时器，进程重启会丢；跨重启暂停用 ≥65 秒或外部调度器。调试时先固定整条执行链再重试，否则第三方拿到旧 URL。
- 边界：r1131B 已覆盖服务器时间、顺序恢复、suffix；本条只补 65 秒与部分执行换 URL（重叠约 35%，独有增量 >60%）。
- 提升层：工作流 / 工具 / 可复用 Skill
- 落点：`engineering/wb-execute-discipline/SKILL.md` 1.476.0 → 1.477.0

### B-2｜Iterator 映射面板只剩两个字段，是上游没交 schema
- 来源：`https://help.make.com/iterator.md`（200，5,770B；2026-12-09 实拉）
- 核心：Iterator 不知道数组元素形状时，下游映射面板只显示 `Total number of bundles` 与 `Bundle order position`；根因是上游模块（JSON Parse、缺 data structure 的 Custom Webhook）未声明输出 item；手动跑场景或 `Run this module only` 让模块学到结构后即解锁真实字段。
- 判据：两字段症状先查上游 schema，不重搭 Iterator；schema 缺失会沿链路向下传染；这是“先跑一次再配”的合法场景。
- 边界：已有 Iterator 基数、空聚合、批处理；新增映射症状、schema 传染、Run this module only（重叠约 30%，独有增量 >65%）。
- 提升层：工具 / 工作流 / 可复用 Skill
- 落点：`engineering/wb-debug-loop/SKILL.md` 1.424.0 → 1.425.0

### B-3｜需要 hooks/MCP/子代理时，把技能目录升成 plugin
- 来源：`https://docs.claude.com/en/docs/claude-code/skills`（200，768,171B；2026-12-09 实拉）
- 核心：个人/项目技能目录加 `.claude-plugin/plugin.json`，宿主按 `<name>@skills-dir` 插件加载，可自带 agents、hooks、MCP servers；项目目录有 workspace trust dialog，全域受管理员封禁策略约束。
- 判据：需要 hook 担保/MCP/独立子代理时升插件，不再往 frontmatter 堆字段；能加载 ≠ 已授权；升级后调用名带 `@skills-dir`，文档与团队约定同步改。
- 边界：已有零安装通道与 plugin.json 版本源；新增升级判据、能力包、双门、命名空间（重叠约 30%，独有增量 >65%）。
- 提升层：可复用 Skill / 工具 / 工作流
- 落点：`engineering/wb-skill-authoring/SKILL.md` 1.459.0 → 1.460.0

## 信源实拉状态（B 轮）
- 200：01 Dify、02 n8n、03 LangFlow、04 Activepieces、05 Make、06 Pipedream、07 Anthropic Skills、08 skills.sh、11 腾讯 SkillHub、13 智谱 AgentMore、14 deeplearning.ai、15 GitHub Trending、16 GitHub AI topics、17 docs.openclaw.ai、19 WaytoAGI、20 deepseek-plugin.org、21 Hugging Face、22 ModelScope
- 403：09 SkillsMP（未绕过）
- 000：10 Full Stack Skills、12 阿里虾小宝、18 agentskills.io
- 深挖：n8n Wait 节点/flow logic/llms、Make Iterator/Iterator.md/Aggregator.md/Data Structures、Activepieces memory/AI router/project variables、Claude Code Skills
