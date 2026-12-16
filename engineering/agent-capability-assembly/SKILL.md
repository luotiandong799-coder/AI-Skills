---
name: agent-capability-assembly
display_name: Agent 能力装配
version: 1.0.0
agent_created: true
module: EN
description: >-
  给 agent 装配"知识 + 工具"的口径：指令管怎么做与何时查、知识管什么是真的，常量文档进文件、常变数据进活表，
  检索触发句必须写进指令；工具挂单个动作而不是整个应用，每个入参三态（agent 决定/钉死/留空），必须每次一样的
  步骤做成 flow 当工具；审计只记写不记读，未标记读写的工具天然是盲区，要留痕的步骤必须走可审计原语。
  当要配置个人 agent 的知识库与工具、决定某段内容放指令还是放知识、或排查"配了工具却没留痕/知识从不被查"时使用。
  触发词：知识库与指令分层、what's true vs how to behave、活表 vs 文件、检索触发句、工具粒度、入参三态、flow as tool、审计盲区。
---

# Agent 能力装配

**一句话结论：能力面 = 指令（怎么做/何时查）+ 知识（什么是真的，按需检索）+ 工具（单个动作、参数三态、关键步骤做成可审计的 flow）；四样混在一起就是既贵又查不到、也留不下痕。**

## r1390A-1 · 指令管行为、知识管事实：知识按需检索，常变数据进活表，检索触发句必须写进指令

- **来源**：Activepieces《Agent Knowledge》（www.activepieces.com/docs/agents/knowledge.md，3,298 B，2026-12-17 r1390A 实拉；命中 `Everything in an agent's instructions has to fit the model's context window, and all of it is read on every single run` / `A file is split into chunks and indexed, and the agent searches it only when it needs something` / `Instructions are for how to behave. Knowledge is for what's true` / `If a flow already writes the data, use a table`）。
- **★指令是"每一轮都读一遍"的固定成本**：贴在指令里的内容占满上下文、拖慢并加价每一次运行，与本次是否相关无关；知识是分块索引、只在被问到才召回，"三百页手册在没被触及时不花钱"。
- **★选文件还是活表，看数据由谁改**：文档/政策/指南这类很少变 → 上传文件；由流程持续写入的数据 → 指向表，agent 读到的就是当前真相，不需要反复重传。贴进指令的清单一旦变了，就出现"两份真相、其中一份是错的"。
- **★知识只告诉 agent"能查什么"，不会告诉它"何时该查"**：触发条件必须写进指令，例如"回答价格问题前先查价格表，凡不在表里的数字一律不报"——不写这句，知识区形同摆设。
- **★硬前置不满足就整块不出现**：需要向量扩展与 embedding 能力（本平台是 Postgres `pgvector` + AI Center 配 embeddings）——缺了就整块知识区隐藏，不是降级成关键词搜索。
- **判据**：同一条内容纠结放哪 ⇒ 问"它每轮都要读吗、它会变吗"：两者皆否进指令，否则进知识；进知识就必须补一句检索时机。**提升层**：工作流（个人知识库的装配与检索触发）。

## r1390A-2 · 工具挂单个动作不挂整个应用；入参三态钉住必须精确的；必须每次一样的步骤做成 flow 当工具

- **来源**：Activepieces《Agent Tools》（…/agents/tools.md，4,242 B，2026-12-17 r1390A 实拉；命中 `You attach individual actions, not whole apps. An agent given Send message can post to Slack and nothing else` / `Let agent decide … Set value myself … Leave empty` / `When part of a job has to happen the same way every time, build that part as a flow and hand it over` / `The agent chooses the moment. The flow guarantees the steps`）。
- **★授权单位是动作不是应用**：挂"发消息"就只获得发消息的能力，拿不到整个 Slack 的其他动作——这比事后靠提示词约束更硬。
- **★每个入参三态**：agent 自己写 / 我钉死 / 留空。示例用法是"频道钉死、正文交给 agent"——把不可协商的部分（目标频道、账号、路径）钉在配置里，别指望模型每次记得。
- **★flow as tool 是最被低估的一档**：一段每次都必须一模一样执行的步骤（校验、归档、发版检查）做成 flow 交给 agent；agent 只决定"什么时候做"，步骤由 flow 保证。模型自由度与确定性在同一次调用里分工。
- **★外接 MCP 先验后挂**：加服务器时平台会立刻列出它的工具，先确认能列出来再接给 agent 依赖——把"接上才发现不通"提前到装配阶段。
- **判据**：出现"同一个动作每次做法都不一样"⇒ 抽成 flow；出现"某参数总被写错"⇒ 改成钉死；出现"给了太多权限"⇒ 拆成单个动作。**提升层**：工具（能力面与参数面）/ 工作流（确定性步骤下沉）。

## r1390A-3 · 审计按"写动作"记账、不记读与入参值；未标记读写的工具是天然盲区

- **来源**：同上（命中 `Actions leave a record … Reads are left out, so the log stays about what changed rather than what was looked at, and the values the agent passed to the action are never stored` / `MCP server tools carry no read-or-write marking … If you need a trail for a step, use a piece action or a flow`）。
- **★审计口径是"变了什么"不是"看了什么"**：每条记录含 agent、应用、动作、所用账号、以及来源（聊天/agent 页/流程步骤）；读操作整体不入账，入参值一律不落库——避免日志变成敏感数据的第二份副本。
- **★失败的尝试也留痕**：成功与失败都有一行，报错的尝试不会从记录里消失（"没记"和"没做"必须分得开）。
- **★盲区由工具类型决定**：单动作（非读）与 flow 有记录；MCP 工具、agent 自写自跑的代码、agent 发出的邮件都没有——因为 MCP 工具不带读写标记，全记会把日志淹在查询里。
- **判据**：需要事后解释"这步谁做的"⇒ 把该步放进单动作或 flow，别放在 MCP/自写代码里；审计缺失先查工具类型，而不是怀疑日志坏了。**提升层**：工具（可审计原语的选择）/ 工作流（留痕点的设计）。
