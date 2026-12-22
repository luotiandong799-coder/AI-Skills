# r1540-B 学习留痕（2026-12-23）

## 一、信源实拉（22 站逐个重拉，非探活、不复用 A 轮结论）

| 站点 | 状态 | 字节 |
|---|---|---|
| docs.dify.ai | 200 | 178,804 |
| docs.n8n.io | 200 | 521,659 |
| docs.langflow.org | 200 | 45,779 |
| activepieces.com/docs | 200 | 237,393 |
| make.com/en/help | 403 | - |
| pipedream.com/docs | 200 | 183,600 |
| docs.claude.com claude-code/skills | 200 | 821,329 |
| skills.sh | 200 | 913,158 |
| skillsmp.com | 403 | - |
| fullstackskills.dev | 域名不解析 | - |
| skillhub.tencent.com | 200 | 338,752 |
| xiaobao.alibaba.com | 域名不解析 | - |
| agentmore.zhipuai.cn | ERR RemoteDisconnected | - |
| charonhub.deeplearning.ai | 200 | 39,453 |
| github.com/trending | 200 | 657,445 |
| docs.openclaw.ai | 200 | 290,769 |
| agentskills.io | 503 | - |
| waytoagi.com | 200 | 379,298 |
| deepseek-plugin.org | 200 | 118,081 |
| huggingface.co/blog | 200 | 312,495 |
| modelscope.cn | 200 | 142,338 |
| huggingface.co/models | 200 | 399,440 |

可达 16/22。B 轮深挖 openclaw 10 页（config-hooks 23,371 / health 14,988 / doctor 10,972 / mcp 8,896 / typebox 10,083 / acp-agents 7,414 / code-execution 5,294 / audit 18,174 / user-model 29,555 / exec 28,157）。

## 二、采用 3 点

1. **画像文件写法与容量**（`concepts/user-model.md` 29,555 B）→ `meta/mi-memory` 1.6.0→**1.6.1**，节 `## r1540B-1`。核心：一条一个祈使指令（Always/Never/Prefer）；不给人物档案、不存密钥；偏好变更原地替换、不留矛盾；`USER.md` 固定 4,000 字符且超预算**从中部截断**（在用的指令可能被剪掉，个人文件整份不加载）；五类信息分层归属；`MEMORY.md` 只在合格私有会话加载。**提升层**：模型/工具/工作流。
2. **Webhook 幂等窗口与扇出**（`gateway/config-hooks.md` 23,371 B）→ `meta/personal-ai-employees` 1.21.2→**1.21.3**，节 `## r1540B-2`。核心：幂等记忆只保留"跑完后 5 分钟"，网关重启清零；同键需 token/路径/消息/路由全同；`forEach` 单次 200 条上限、超出丢弃；重放保护 agent 运行但 **wake 会重发**；同 sessionKey 串行、固定键长任务导致 503；受理后失败仍 200，看 `completion.status`。**提升层**：工具/工作流。
3. **健康三端点语义与入站/出站不对称**（`gateway/health.md` 14,988 B）→ `system/gateway-hardening` 1.18.16→**1.18.17**，节 `## r1540B-3`。核心：`/healthz` 只证活着、`/startupz` 只证启动完成、只有 `/readyz` 证能接活；一次连接被拒不等于卡死；"能发不能收"（`durable ingress queue is unavailable`）是独立故障，安静不等于不健康；`degraded` 两分钟宽限、`failing` 才不就绪；禁用/未配置账号不计入。**提升层**：工具/工作流。

## 三、弃用与判重

- `gateway/audit.md`：`absence of a row` 已由 `system/session-context-audit` 覆盖（含"没有记录不证明没发生"），隐私模型/保留上限与该技能重叠 >60% → 弃。
- `gateway/doctor.md`、`tools/mcp.md`、`tools/acp-agents.md`、`tools/code-execution.md`、`concepts/typebox.md`、`tools/exec.md`：与既有 `wb-harness-audit`/`wb-tool-governance`/`session-context-audit` 重叠高，或属 RPC schema 开发面（非个人使用），弃。
- K8s 三类探针（startup/liveness/readiness 阈值）已由 `ei-reliability` §r883C 覆盖，B-3 只取"这三个端点各证什么 + 入站不对称"，重叠约 30%。
- 幂等键生成/请求体一致性已由 `ei-reliability` §幂等键作用域与 `wb-flow-automation` §n8n Idempotency 覆盖，B-2 只取记忆窗口、重启失效、扇出上限与唤醒不幂等。

## 四、结论

B 轮落地 3 点 / 3 文件，逐串命中留证。站点状态：`agentmore` 本轮 RemoteDisconnected（连续 8 次不可用）、`agentskills` 连续 2 次 503、`make` 连续 7 轮 403，均未达 10 次阈值，继续观察，暂不删。
