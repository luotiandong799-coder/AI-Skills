# r1548C · 16站重拉 + 3 独点落地

- 日期：2026-12-23（周三，UTC+8）
- 第三轮独立逐站实拉：**15/16 返回 200**；`activepieces` 本轮 `_ssl.c:993 handshake timed out`（A/B 轮均 200，记单次握手失败，不进健康度扣分）；modelscope 仍 21B 空壳（记"可取回为空"）。
- 深挖新页：`concepts/queue-steering`(11,143)、`concepts/queue`(14,030)、`gateway/restart-recovery`(15,572)、`gateway/doctor/checks`(5,406)、`concepts/session-pruning`(5,993)、`concepts/streaming`(15,734)、`concepts/usage-tracking`(25,914)、`tools/thinking`(28,092)、`tools/tool-search`(13,906)、`concepts/typebox`(10,083)、`tools/browser/existing-session`(8,585)、`tools/exec`(28,157)、`channels/discord`(14,202)。

## 落地 3 点

1. **steer 的运行时边界与权限继承** → `engineering/wb-instruction-prior` 1.15.7→**1.15.8**（351 行），节 `## r1548C-1`。
   - 在"步与步之间"生效：回复跑完、在跑的工具跑完、未开始的调用可跳（**首调用必跑**、并行已启动的不跳），再让模型把结果与新消息一起看。
   - 被跳过显示 `Skipped to process an incoming message.`，子 agent 汇报等内部更新也会触发。
   - 替别人 steer 按**原请求者权限**执行；Discord 服务器频道/线程永远独立回合；同主题系统不判，不相干必须 `/followup`。
   - `chat.abort({sessionKey,runId})` 撤排队中的 steer，投递开始后可能来不及，旧 ID 不可重用；steer 不改权限/工具/模型/审批落点，不能代答待答问题；口头"停"不算停。
   - **提升层**：工作流／可复用 Skill。
2. **重启后的续跑是"盲续"** → `defaults/ci-context` 2.31.30→**2.31.31**（471 行），节 `## r1548C-2`。
   - 只发一条"查现状再继续"的消息，不重放步骤，可能重复已完成动作 → 先核对**外部副作用**。
   - 不恢复：待审批、浏览器连接、后台命令（直接结束）、未接受的活、失去权限者、7 天前的子 agent 结果。
   - 崩溃/`SIGKILL` 会续未完成的活；**5 分钟三次非正常启动**触发 crash-loop 保护只通知不续跑；正常 stop 仍续。
   - 日志 `restart-resume` 三态，`Resumed` ≠ 跑完；主线程 5 分钟无进展自杀。
   - 跨部署用不同 `OPENCLAW_GATEWAY_RESTART_RESUME_SCOPE` 令牌隔离。
   - **提升层**：工作流／可复用 Skill。
3. **doctor 会改东西：先只读 lint 再谈修复** → `defaults/ci-context` 2.31.31→**2.31.32**（481 行），节 `## r1548C-3`。
   - 默认会更新/重建 UI/重启网关/迁移配置；只看结论用 `--lint`（可 `--only <check-id>`）。
   - 会把 `TOOLS.md` 合并进 `AGENTS.md` 的 `## Tools` 并归档原件；合并会扩大可见范围时两份都留并告警。
   - 故意不动：`plugins.enabled: false` 时不动插件条目；只列废弃模型不替你换。
   - 更新期间跳过 MCP，更新后跑 `doctor --lint --only core/doctor/runtime-tool-schemas` 补验；确认不了 MCP 进程是否停掉，先手动停再重跑。
   - SQLite 在 NFS/SMB/SSHFS 告警，并可能在 NFS 留临时快照目录（退出且无占用后再删）。
   - **提升层**：工具／工作流／可复用 Skill。

## 本轮弃用（判重后不落）

- `concepts/session-pruning`(5,993)：与 `ci-context` §r1403B-1（投影可重放）+ r755B（服务端 context editing）重叠 >60%。
- `concepts/usage-tracking`(25,914)：`—`/`Unpriced`/未定价三态、UTC 默认与时区优先、`usage.cost` 口径已在 `data-insight-analysis` §226-232 整段落过。
- `tools/tool-search`(13,906)：`dispatch_action`/`tool_describe`/18,000 字符目录/`Full output:` 尾注已在 `agent-capability-assembly` 落过。
- `tools/browser/existing-session`(8,585)：三种浏览器身份与 attach 风险已由 r1546B-1 落；余下版本 144/`cdpUrl` 映射/限制表属参数增量。
- `concepts/queue`(14,030)：`cap`/`drop: summarize|old|new` 已在 `smart-message-autoreply` §442，`/steer` 与协作 fallback 已在 r1400C-2。
- `concepts/streaming`(15,734)、`tools/thinking`(28,092)、`channels/discord`(14,202)：属渠道展示参数与配置细节，四象限判为数量堆积。
- `concepts/typebox`(10,083)、`tools/exec`(28,157)：协议实现细节/工具参数，非个人使用层。
