# r1598C · 2026-12-25（14 站全量重拉 + openclaw 12.16 §Installation/§Updates/§Messaging/§Models/§Automations/§Plugins/§Other Bug Fixes 余段）

## 一、14 站实拉台账（14/14 成功，首跑全 200）

- dify 180378 9a7310c1511d / n8n 521571 b64103455385 / langflow 45779 2bba65999a96 / activepieces 237032 2ebe47fbd941 / pipedream 178008 3790384cb441 / anthropic-skills 237893 0371f47a2829 / skills-sh 943937 405e2150b717 / skillhub 339729 b9f490141df0 / deeplearning 163579 dd1487e71b0a / trending 625549 202adf35fbb8 / topics-ai 544944 c7460511aa4b / openclaw 291054 bb62e8240469 / waytoagi 380705 6f14c5eb11a5 / deepseek-plugin 117726 b1597591ba68。

## 二、openclaw 版本差集

- 12.16 页（105,278 B / 2,234 行 Markdown 源），上批已取 §Web UI/§Memory/§Skills/§Native Apps/§Browser/§Security/§Other QOL，本轮取 §Installation 16–99 / §Updates 173–507 / §Messaging 507–675 / §Models 800–1504 / §Automations 1504–1602 / §Plugins 1630–1734 / §Other Bug Fixes 1977–2234。

## 三、落地 6 点（双键查重通过，PR 号全仓 0 命中；#226429 被 r1515A-2 覆盖、#226716 被取消更新条覆盖、#225536 被 r1581C-3 覆盖、#226322 与 r1598A-6 重复公告重叠、安装器目录重叠已被 r1557C-1 覆盖，均弃落）

1. **r1598C-1** `defaults/wb-context-compressor` **4.111.22→4.111.23**（#226603）：本地会话摘要不得采用被拒绝的请求、更早的轮次或另一条对话分支里的指令；摘要输入只按当前时点有效的指令过滤。提升层：工作流/可复用 Skill。
2. **r1598C-2** `system/wb-tool-governance` **1.23.39→1.23.40**（#226141）：受限于自己工作区的 agent 可读自己长命令与网页请求的完整结果，不必在预览被截断时重跑；结果文件只读且其他会话不可访问。提升层：工具/工作流。
3. **r1598C-3** `system/si-safety-governance` **1.3.27→1.3.28**（#226209）：Chat Completions 与 Responses 用所选 agent 自己的对话与工作区而非默认 agent；跑模型前拒绝属于另一个 agent 的会话，别名解析到别人的会话返回 403，Responses 续接保留原对话并拒绝冲突 session key。提升层：安全边界/工具。
4. **r1598C-4** `defaults/wb-storage-audit` **1.17.42→1.17.43**（#225540）：迁移之后目标库又被替换过时，数据库清理预览要标出应保留的原库供人工核验，而不是当作可清理旧副本。提升层：工作流/工具。
5. **r1598C-5** `system/automation-delivery-contract` **1.40.31→1.40.32**（#226602）：会话通知的替换版本超目标队列上限时保留原通知；wake events 与 passive notices 各限 20 条；腾出空间后可重试替换。提升层：工具/工作流。
6. **r1598C-6** `system/browser-automation` **2.9.15→2.9.16**（#223459）：页面导航或替换后，新页面不得复用旧 MCP App 连接、不得接收其待定回复；重试去 Control UI 或重启独立应用。提升层：安全边界/工具。

## 四、弃落主因

- #226429（失败或中断的计划任务自报可能已做改动则停止自动重试）已被 `system/rule-gate-authoring` r1515A-2 覆盖；#226716（准备期取消的本地更新不得在下次启动生效）已被 `engineering/agent-event-wiring`「取消=状态回滚+产物清理」条覆盖；#225536（已交付的最终回复重启后不得再生成）已被同文件 r1581C-3 覆盖；#226322（重叠投递去重与重启识别已存结果）与 r1598A-6 重复公告条重叠；安装器源与目标目录重叠停手已被 `engineering/wb-skill-sync` r1557C-1 覆盖。
- #226450 忙聊摘要带偏自动化与会话方向、#226137 摘要排除未用 deferred tools / 无 token 数时少带历史重试、#226265 合并通知排除已停后台命令结果、#226177/#226336 停止取消 Lobster 与 1Password、#219365 后台 fork 用捕获的历史快照、#225526 每次请求给满空闲窗口，留待后续批次或作平台细节不投入；模型厂商条目与管理员向条目不投入。

## 五、门禁

- 四件门禁全 rc=0：142 个 SKILL.md，硬缺口 0，软告警 15；三份自动镜像总表随 commit 并入。