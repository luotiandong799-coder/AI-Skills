# r1545C · 21站重拉（16站可达）+ 深挖 10 页 → 3 独点落地

- 日期：2026-12-23（周三，UTC+8）
- 逐站实拉（独立请求）：**16 站 200 / 5 站失败**。本轮 dify 一次 `ERR`（同批前两轮均 200，判瞬时抖动，不作健康度结论）；langflow、activepieces、skillssh 均回到 200。
  - 失败：make 403、skillsmp 403、agentskills 503、fullstack 与 xiaobao `Errno -2`。
- 深挖 10 页（均首次取）：`gateway/config-channels/mention-gating-and-history`(5,320 B)、`gateway/config-channels/shared-policies`(8,711 B)、`gateway/configuration/environment-variables`(2,714 B)、`gateway/configuration/config-rpc`(6,175 B)、`gateway/protocol/handshake`(19,786 B)、`cli/mcp/control-ui`(2,042 B)、`concepts/memory-honcho`(4,483 B)、`cli/directory`(4,783 B)、`cli/dns`(2,224 B)、`gateway/config-agents/entries-and-multi-agent`(15,252 B)。

## 落地 3 点

1. **`replacePaths` 是数组防截断阀** → `defaults/ci-context` 2.31.25→**2.31.26**（426 行），节 `## r1545C-1`。
   - 改前 `config.schema.lookup` + `config.get` 拿 `hash`；patch/set/apply 三种写法分工。
   - 网关**拒绝**删数组元素，除非精确路径进 `replacePaths`；父路径与 `*` 不覆盖子数组；按 ID 合并的数组用 `[]`；删对象要列其内每个数组。
   - `baseHash` 是并发闸；`changedPaths: []` = 无变化；`billingRouteWarnings` 只提示不阻断。
   - **`UNAVAILABLE` = 可能已存未生效，禁止重发同一 patch**；按 `details.persistedConfig` 的 hash 续写，重启后比对 `appliedConfigHash` 与 `configRevisionHash`。
   - 限流 30 次/60 秒/设备+IP，重启间隔 ≥30 秒。
   - **提升层**：工具／工作流／可复用 Skill。
2. **"已登录/已配置"只是保存态** → `system/plugin-market-triage` 1.18.5→**1.18.6**（436 行），节 `## r1545C-2`。
   - `/settings/mcp` 页面不连服务器；Signed in = 登录已保存，Configured = key 已存，都不代表可用。
   - 测活要**停网关**跑 `mcp doctor --probe`。
   - 插件自带 server 默认随插件生效，覆盖写 `mcp.servers.<id>`，`enabled:false` 才关。
   - 登录失败按弹窗提示走；被问"确认网关地址"先核对归属（回调中继）。
   - **提升层**：工具／工作流／可复用 Skill。
3. **通道 ID 格式按通道分支** → `system/smart-message-autoreply` 1.10.7→**1.10.8**（499 行），节 `## r1545C-3`。
   - WhatsApp / Slack / Discord / Telegram / Matrix / Teams 六种 ID 形态逐条列出。
   - 先 `directory peers list` / `groups list` 取 ID 再发；`--channel`/`--account` 传空字符串是错误。
   - 目录只列配置内对象；活的 WhatsApp 群列表需运行中的网关或独占该账号。
   - **提升层**：工具／工作流／可复用 Skill。

## 本轮弃用（判重后不落）

- `gateway/config-channels/mention-gating-and-history`：`unmentionedInbound: "room_event"` 与 `visibleReplies: "message_tool"` 严格投递**已在 r753C「静默上下文与广播群七条」**（`wb-context-compressor` KB），重叠>60%；新增的 `queuedFinal=false, replies=0` 日志特征、重问一次后提示语、tool policy 挡 message 工具则自动发并 doctor 警告，独有增量 <40%，不落。
- `gateway/config-channels/shared-policies`：`channels.modelByChannel` 属模型路由方向（用户已剔除）；DM 四态与 pairing 码 1 小时过期、每账号 3 个挂起请求与 `agent-guild` 批准权条目重叠>60%。
- `gateway/configuration/environment-variables`：`${VAR}` 仅大写名、缺值为警告、`$${VAR}` 转义、`env.shellEnv` 只导入缺失键 — 与 `ci-context` 既有环境变量条目重叠>60%。
- `gateway/protocol/handshake`、`concepts/memory-honcho`（第三方记忆服务，需外部 SaaS）、`cli/dns`（Tailscale + CoreDNS，macOS 限定）、`gateway/config-agents/entries-and-multi-agent`（多 agent 路由，按用户口径不投入）：均为企业/基础设施侧或已剔除方向。

## 复核

- 三文件版本/行数：2.31.26/426、1.18.6/436、1.10.8/**499**（贴线，下一批若再动此文件需先下沉旧节）。
- 双键查重：`replacePaths`、`baseHash`、`persistedConfig`、`appliedConfigHash`、`mcp doctor --probe`、`Signed in` 逐串检索；`message_tool`/`room_event` 命中 r753C 故整条弃用。
- 垃圾清理：`/tmp/r1545/html/` 于批末整目录删除。
