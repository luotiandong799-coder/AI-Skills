# r1196B · Webhook 上限、auto mode 实测与 memory store 边界

- 轮次：r1196-B（本批 3 轮中的第 2 轮）
- 时间：2026-12-09
- 来源主站：同 r1196A 长文，B 轮重新实拉 offset 0–8000（总 8,807B）：https://www.waytoagi.com/kb/ai-agents/przjwgk0difdijk7tcocmyvsnsg
- 落地：`engineering/wb-execute-discipline` 1.484.2→1.484.3；`meta/mi-memory` 2.45.2→2.45.3；`system/si-safety-governance` 4.15.1→4.15.2

## 一、22 站 B 轮逐站实拉账

| # | 站点 | HTTP | 字节 | 本轮处置 |
|---|---|---|---|---|
| 1 | Dify | 200 | 484,440 | 首页可达，无新可落增量 |
| 2 | n8n | 200 | 476,059 | 首页可达，无新可落增量 |
| 3 | LangFlow | 200 | 2,216,710 | 首页可达，无新可落增量 |
| 4 | Activepieces | 200 | 325,358 | 首页可达，无新可落增量 |
| 5 | Make | 403 | 4,957 | 拦截，未绕过 |
| 6 | Pipedream | 200 | 370,414 | 首页可达，无新可落增量 |
| 7 | Anthropic Skills | 200 | 768,171 | 文档可达，无新可落增量 |
| 8 | skills.sh | 200 | 926,770 | 榜单可达，无新可落增量 |
| 9 | SkillsMP | 403 | 4,946 | 拦截，未绕过 |
| 10 | Full Stack Skills | 000 | 0 | 不可达 |
| 11 | 腾讯 SkillHub | 200 | 343,863 | 首页可达，无新可落增量 |
| 12 | 阿里虾小宝 | 000 | 0 | 不可达 |
| 13 | 智谱 AgentMore | 000 | 0 | 不可达 |
| 14 | deeplearning.ai | 200 | 165,146 | 首页可达，无新可落增量 |
| 15 | GitHub Trending | 000 | 0 | 本机直连不可达，未绕过 |
| 16 | GitHub AI topic | 000 | 0 | 本机直连不可达，未绕过 |
| 17 | docs.openclaw.ai | 200 | 303,612 | 首页可达，本轮不重复落 transcript hygiene |
| 18 | agentskills.io | 200 | 143,980 | 首页可达，无新可落增量 |
| 19 | WaytoAGI | 000 | 0 | 本机直连不可达；用 web_fetch 重拉目标长文成功 200 / 8,807B |
| 20 | deepseek-plugin.org | 200 | 57,896 | 首页可达，无新可落增量 |
| 21 | HuggingFace | 000 | 0 | 本机直连不可达，未绕过 |
| 22 | ModelScope | 200 | 4,710 | 首页可达，正文短，无新可落增量 |

4 个 403/000 站点一律不绕过；WaytoAGI 目标长文由抓取工具补齐，仍算本轮重新实拉。

## 二、判重（双键：来源标识 + 概念词）

| 候选 | 查重结果 | 处置 |
|---|---|---|
| webhook 3 次/不保序/失败即丢 | `wb-execute-discipline` KB 已有“webhook 三件套/at-least-once 幂等”，但只讲重放与幂等，没有“投递上限 3 次、5–120 秒抖动、官方明说不是持久日志、SSE/列表对账”这组边界 | 保留增量落地 |
| auto mode 0.4% / 17% | `si-safety-governance` 与 `si-safety` 均无这组实测数字，也无“外部内容伪装 user.message 会获用户意图” | 落地 |
| memory store 100KB/1 万/8/不可变版本 | `mi-memory` 有容量与分页原则，但无托管 store 的具体硬边界与“只能在创建时挂载、不可变版本可恢复” | 保留增量落地 |

## 三、3 个真独点

1. **Webhook 是唤醒信号，不是持久日志**（工作流）：每事件最多投递 3 次、5–120 秒抖动退避、不保序、最后一次失败即丢且无提示；官方原话 `aren't a durable log`。事件本体先落自己的 inbox，完整状态用 SSE 或列表接口按 ID 对账。
2. **auto mode 是降噪不是担保**（安全策略）：真实流量误报 0.4%，真实越权动作漏报 17%；不可逆/对外/删除/付款/IAM 变更必须人审或固定规则；webhook、第三方邮件不能包成 `user.message`，否则外部内容会被当用户意图。
3. **memory store 硬边界与不可变版本**（工具/工作流）：单条 100 KB、每 store 1 万条、每 session 8 个 store；每次修改生成不可变版本、可审计可恢复；只能创建时挂载；不可信输入下可写 store 会被注入写毒，参考资料挂只读。

## 四、功能套件核查

- `wb-ponytail`：无新增裁剪场景，未改。
- `wb-max-token-saver`：本轮不涉及输出压缩，未改。
- `wb-context-compressor`：webhook/记忆边界不属上下文压缩，未改。

## 五、版本与提交

- `wb-execute-discipline` 1.484.2 → 1.484.3
- `mi-memory` 2.45.2 → 2.45.3
- `si-safety-governance` 4.15.1 → 4.15.2
- 三表与预读附录 C 已同步并全绿。
