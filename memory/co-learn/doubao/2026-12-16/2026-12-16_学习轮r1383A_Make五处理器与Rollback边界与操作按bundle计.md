# r1383A · Make 错误处理器五种事务立场 / Rollback 硬边界 / 操作按 bundle 计

- 时间：2026-12-16（UTC+8 夜间批）
- 信源实拉：23 站全量逐站（18 站成功，合计 10,797,445 B；失败 5 站：skillsmp 403 / fullstack 超时 / xiaobao 502 / agentmore 超时 / agentskills 超时；anthropic 返回区域拦截页 319,957 B 不计内容）
- 深挖：help.make.com `.md` 版 7 页（error-handlers 3,239 B、skip 4,244 B、retry 5,980 B、resume 5,242 B、commit 7,134 B、rollback 8,928 B、operations 5,853 B；aggregator/iterator 另拉 5,021 B / 5,837 B）
- 落地：`defaults/wb-flow-automation` 1.6.0 → **1.7.0**，SKILL 195 → 217 行，KB 124 → 138 行

## 三点（双键查重后）

1. **r1383A-1 五种错误处理器=五种事务立场**（Skip/Resume/Retry/Commit/Rollback；选型两问：错数据要不要留、要不要继续；Resume 替代值要可辨认）。提升层：工作流／工具。
2. **r1383A-2 Rollback 硬边界**（只回滚 ACID 模块；Gmail/Dropbox 外部副作用不可撤 → 外部写排在事务成功之后；定时场景回滚不计连续错误并重置计数，场景不停用）。提升层：工作流／工具。
3. **r1383A-3 操作按 bundle 计**（一封邮件=1 次、一次轮询检查=1 次、与 n8n 空轮询不计相反；iterator 让操作数按项放大）。提升层：工具／工作流。

## 判重淘汰（本轮跳过，供后续批次直接略过）

- n8n 执行配额按触发类型计数（Schedule 每次点火都算 / Polling 发现新数据才算 / Webhook 空 body 也计）→ `meta/knowledge-governance` 已有 r1xxx 条目，纯重复。
- n8n 凭据决定执行数据可见性（无权凭据隐藏数据、子流程传染、API/MCP 同规则）→ `system/si-safety` 已有，纯重复。
- n8n dirty node 传播规则 → `defaults/wb-context-compressor` KB 已有（改参数标自身、增删节点标后继、循环内标循环首节点）。
- Make 聚合器"空聚合也算成功"→ `engineering/wb-execute-discipline` KB r1193A-1 已有。
- Make scenario settings 四开关 → 本技能 r1358B-2 已有。
