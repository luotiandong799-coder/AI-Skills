# r1267-B · 22 站逐站重拉 + 深挖 tool-plugins / building-plugins：schema 128 红线 / 跨 provider 规整 / 引文回查

- 批次：r1267（本批第 2 轮，标注 r1267-B）
- 时间：2026-12-12
- 前置：A 轮已 commit `c8854fcc`；本轮全部站点重新实拉、重新判独占性、重新落地，不复用 A 轮结论

## 一、22 站逐站重拉结果

| 站点 | 结果 | 页面字符 | 与 A 轮差异 |
|---|---|---|---|
| Dify | OK | 423,498 | A 轮为超时重试后成功，本轮首拉即成功 |
| n8n | OK（重试后） | 512,094 | 本轮首拉超时，40s 重试成功 |
| LangFlow | OK | 45,757 | — |
| Activepieces | OK | 146,684 | — |
| Make | FAIL | 0 | 403（持续） |
| Pipedream | OK | 209,368 | — |
| Anthropic Skills（claudeskills） | OK | 766,986 | — |
| skills.sh | OK | 920,718 | — |
| SkillsMP | OK | 396,963 | — |
| Full Stack Skills | FAIL | 0 | 404（持续） |
| 腾讯 SkillHub | OK | 260,070 | 比 A 轮少 1 字符 |
| 阿里虾小宝 | FAIL | 0 | DNS 11001（持续） |
| 智谱 AgentMore | OK | 5,636 | 仍为壳页 |
| deeplearning（charonhub） | FAIL | 0 | 404（持续） |
| GitHub Trending | 受阻 → 搜索替代 | — | 本轮两次连接重置；按规则改用 general_search 取 2026-12-12 榜单（obra/superpowers 336,447、hermes-agent 270,705、ponytail 209,390、anthropics/skills 207,107、stablyai/orca 175,784、security-audit-skill、context-mode、hindsight、khazix-skills、sf-skills），本轮不取点 |
| GitHub topics/ai | FAIL | 0 | 本轮为 10054 连接重置（A 轮为 TLS 握手超时） |
| docs.openclaw.ai | OK | 304,028 | 深挖 tool-plugins / building-plugins |
| agentskills.io | FAIL | 0 | 10060（持续） |
| WaytoAGI | OK | 333,630 | — |
| deepseek-plugin.org | OK | 117,832 | — |
| Hugging Face | FAIL | 0 | 10060（持续） |
| ModelScope | OK（单独重试后） | 139,657 | 本轮一度 DNS 11001，单独重试成功 |

成功 14 / 失败 8。

## 二、深挖（openclaw）

| 子页 | 正文 | 取点 |
|---|---|---|
| `plugins/tool-plugins` | 31,734 | B-1、B-2 |
| `plugins/building-plugins` | 19,139 | B-3 |

## 三、判重（双键，全库 1,212 文件）

否决：

- **inputProvenance / memoryAudience / senderIsOwner / capability fact**：全库 `inputProvenance` 4、`memoryAudience` 10、`senderIsOwner` 12，`system/mcp-builder` r1265A-2 已逐句落地（"事实≠授权"、守卫时机、不得从 senderIsOwner 反推）→ 纯重复。
- **npm-pack 安装形态 / raw archive 不作证明**：全库 `npm-pack` 11，`engineering/wb-execute-discipline` 已落"`npm-pack:` 证明托管安装形态本身不构成发布物证明、raw archive 只适合本地调试" → 纯重复。
- **optional tools = 发现期门（opt-in 前对模型不可见）**：wb-execute-discipline 已有四门分层条目 → 纯重复。
- **manifest contracts 声明与运行期注册对齐**（`trustedToolPolicies` 6、`agentToolResultMiddleware` 6）→ wb-skill-authoring / wb-execute-discipline 已覆盖。

通过（零命中）：`128 nested` 0、`prepareArguments` 0、`Gemini cleanup` 0、`openRecord` 0、`resolveUserMessageExcerpt` 0、`install shape` 0（概念上已被 npm-pack 覆盖故仍否）。

## 四、本轮落地点

### r1267B-1 → `system/mcp-builder` 1.81.0 → 1.82.0

入参 schema 最多 128 层嵌套（含展开后的本地引用）；更深子 schema 降级为宽松 `{}` 保可调用，并发一次性警告点名受影响工具；**越过红线后校验不可用**，因此 schema 必须浅到能讲清参数；**同样适用于 MCP 工具**。
**提升层**：工具（schema 深度与降级策略）/ 工作流（工具定义评审项）。

### r1267B-2 → `system/mcp-builder`（同版）

跨 provider 规整：无 `additionalProperties` 的嵌套 object 在 OpenAI 兼容归一回成"封闭空对象"拒绝所有 key；`Type.Record` 保留 pattern 匹配 key；Gemini 删 `additionalProperties` 并拍平混合 union；开放字典要显式 `additionalProperties: true` / `openRecord()`；跨 provider 不保证 strict-mode，**应用级约束放 `prepareArguments(args)` 且只认 `ToolArgumentValidationError` 为 `argument-validation`**（通用准备失败与 execute 抛错保持原分类）；警告最多列 12 条 schema 路径、不拒绝注册不改归一化。
**提升层**：工具（可移植写法与错误分诊）/ 模型（默认值不可跨 provider 假设）。

### r1267B-3 → `meta/mi-memory` 2.68.0 → 2.69.0

引用回原句：`resolveUserMessageExcerpt(excerpt)` 从本步作者输入（含已消费 steering）取回原始措辞；标点与空白可差；**匹配不上返回 `undefined`**；memory flush 用已准备对话的用户消息。凡"用户原话"进 claim/页面/报告先回查，取不到降级为转述并标注。
**提升层**：模型（引文与复述的界线）/ 工具（宿主回查接口）/ 工作流（写记忆前的校验点）。

## 五、功能套件复核

三件套覆盖不变；本轮新增均在"工具契约"层（mcp-builder）与"记忆写入"层（mi-memory），不涉及 ponytail / context-compressor 的职责边界，无增删。

## 六、清理

删除 `D:\tmp\r1267\b` 运行期抓取与脚本。保留产物与三份留痕。
