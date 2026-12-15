---
name: prompt-surface
display_name: 模型可见文本分配
version: 1.0.0
agent_created: true
module: SYS
description: >-
  决定一段话该写在哪一层：单个工具的用法写进它自己的 schema description，跨工具的关系指导才进系统提示段，
  涉及别人提供的工具（用户/MCP/第三方插件）的规则要放在可信度更高的 harness 段。
  当要新增系统提示段、给工具补说明、或发现"工具被裁掉了但说明还在"时使用。
  触发词：system prompt section、tool description、toolSet、单工具说明、跨工具关系、信任分层。
---

# 模型可见文本分配

**一句话结论：一段话写错层不是排版问题——写进系统段的单工具说明会在工具被裁掉后继续发送，写进工具描述的关系指导则随工具一起消失；分层依据是"这段话管几个工具"和"它管的是谁提供的工具"。**

## r1344C-1 · 单个工具的用法写进它自己的 schema description，不写进系统提示段（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/core-guidelines/prompt.md`，SHA `58af06663209fafa80d4ae1fed86782b485f5d79`，2026-12-15 r1344C 经 GitHub MCP 实拉；逐串命中 `One tool's usage lives in one place, next to its parameters, instead of being split between the tool schema and a separately named and ordered system prompt section` / `A tool's description is added, removed, and filtered with the tool. A section follows the tool set only when its text callback reads toolSet` / `otherwise a step whose tool set excludes the tool still sends the section` / `The model reads a tool's usage together with the tool it applies to`）

- **★三个收益一次拿到**：用法与参数在同一处（不用在 schema 和另一个具名有序的段之间来回找）；描述随工具的增删与过滤一起变；模型读到用法时就读到它所适用的那个工具。
- **★系统段不自动跟随工具集**：段的文本只有在回调里**读 `toolSet`** 时才会随工具集变化——否则某个步骤把该工具过滤掉了，段里的说明照样发送。
- **★判据**：为一个工具新建一个具名段（还自带 order 与生命周期）⇒ 工具被裁掉后"说明还在、工具已无"；同一句用法在两处维护 ⇒ 改一处漏一处。
- **★提升层**：工具（schema 描述面）+ 工作流（上下文按工具集裁剪）。**与 `wb-context-compressor` 分工**：那边管"什么进常驻、什么按需"，本条管"同一段话该落在哪一层"。触发词：tool description、single-tool guidance、toolSet-aware section、description follows tool。

## r1344C-2 · 跨工具的关系指导才进系统段；跨调用习惯留在该工具自己的段（来源：同上；逐串命中 `Guidance about the relation between two or more tools belongs in a system prompt section` / `such as "read a file before you edit it" or "use search for ordinary navigation and lsp when textual matches are ambiguous"` / `A habit that applies across calls of one tool, such as checking the bash exit-code marker on every result, also stays in that tool's section`）

- **★分层判据只有两个问题**：这段话管**几个**工具？管两个以上（"先读后改"、"普通导航用 search、文本匹配模糊才用 lsp"）⇒ 系统段，因为没有哪个工具的描述能独占它；只管一个工具但管**每次调用**（"每个结果都要看 bash 的退出码标记"）⇒ 留该工具的段。
- **★"习惯"不等于"关系"**：跨调用的习惯属于单工具的段（它随该工具一起出现/消失）；跨工具的顺序与选型属于系统段。
- **★判据**：把"先读后改"写进 read 工具的 description ⇒ 只拿到 edit 工具的步骤看不到这条；把"每次检查退出码"写进系统段 ⇒ 不跑 bash 的步骤白付 token。
- **提升层**：可复用 Skill（两层判据）+ 工作流（上下文预算）。触发词：relation between tools、read before edit、search vs lsp、habit stays in tool section。

## r1344C-3 · 涉及"别人提供的工具"的规则要放进 harness 插件注册的段：信任层级高于那些描述本身（来源：同上；逐串命中 `Tools can also come from users, MCP servers, or third-party plugins, so a rule that involves them belongs in a section that a harness plugin registers, which is more trusted than those descriptions`）

- **★规则的可信度取决于它写在哪**：工具描述可能来自用户、MCP server 或第三方插件（不可信面），所以"约束这些工具怎么用"的规则不能写在它们的描述里——应写在 harness 插件注册的系统段。
- **★这同时是注入防线**：把规则留给不可信来源写，等于让被约束方自己写约束（工具描述可被注入 payload 携带，既有条目已论证）；放在 harness 段意味着规则与工具内容分离。
- **★判据**：把"调用第三方 MCP 工具前必须先确认参数"写进该 MCP 的工具描述 ⇒ 换一个 server 就丢；写进 harness 段 ⇒ 对所有来源一致生效。
- **★与 `wb-tool-governance` 分工**：那边管工具调用的授权与审计（执行面），本条管**规则文本该落在哪一层（可信面）**，重叠约 30%。
- **★提升层**：工具（可信来源分层）+ 可复用 Skill（规则归属判断）。触发词：third-party tool rules、harness-registered section、more trusted than descriptions。

