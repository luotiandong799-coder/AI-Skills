# r1593C · 2026-12-25（14 站全量重拉 + openclaw 12.15 §Automations and Scheduling 首挖）

## 一、14 站实拉台账（14/14 首跑 200）

| 站点 | 字节 | sha12 | 词数 | 备注 |
|---|---|---|---|---|
| dify | 180378 | 86836e8972d0 | 10932 | 同（本轮首跑即 200） |
| n8n | 521571 | 7eba22361a38 | 54500 | 同 |
| langflow | 45779 | 2bba65999a96 | 1026 | 同 |
| activepieces | 237393 | dbfe3017f678 | 15893 | 哈希变 |
| pipedream | 178008 | 5542a515e5d7 | 7214 | 同 |
| anthropic-skills | 238239 | 2fe20a52580f | 7219 | 哈希变 |
| skills-sh | 943937 | 212419b33741 | 19564 | 哈希变（与 A/B 的 1763b8f54172 不同，本轮实拉为新内容） |
| skillhub | 339729 | 6a949347dba8 | 21470 | 哈希变 |
| deeplearning | 163940 | e160d8aae2fd | 11224 | 哈希变 |
| trending | 626114 | dddd029b7831 | 2774 | 哈希变 |
| topics-ai | 544950 | 5049ca255392 | 1942 | 哈希变 |
| openclaw | 291054 | bb62e8240469 | 6722 | 同 |
| waytoagi | 380705 | 6f14c5eb11a5 | 27121 | 同 |
| deepseek-plugin | 118093 | dea4f41900b9 | 10329 | 同 |

GitHub Trending（18 仓）：与 A/B 轮同一套（头仍 `nextlevelbuilder/ui-ux-pro-max-skill`；`google/skills`、`anthropics/skills`、`anthropics/sandbox-runtime`、`pydantic/monty`、`alibaba/open-code-review`、`NVIDIA/NOCA`、`earendil-works/pi`、`stablyai/orca`、`kalil0321/reverse-api-engineer`、`google-gemini/demolab`、`pingdotgg/t3code`、`Thysrael/Horizon`、`f/prompts.chat`、`hacksider/Deep-Live-Cam`、`BerriAI/litellm`、`fastrepl/anarlog`、`x119/OpenIHU`）。

## 二、openclaw 版本差集

- `2026.12.21`–`12.25` 仍 404（复测）。
- `releases/2026.12.15.md`（426,400 B / 10,190 行）：本轮挖 §Automations and Scheduling 7490–7976（约 486 行，7 个 Accordion：Goals and follow-ups in chat / Creating automations and choosing a schedule / Account access and tool permissions / Watched commands and interrupted runs / Webhook notices and email triggers / Scheduled reports and alerts / Run history and troubleshooting）。
- 下载在 `/tmp/r1593/2026.12.15.md`（批末删）。

## 三、落地 6 点（双键查重通过）

1. **r1593C-1** `defaults/wb-flow-automation` **1.31.12→1.31.13**（#219506 / #223876）：运行中只改 cron 表达式/名称/超时/模型（或仅改投递目标且源与权限等价），run-once watcher 成功后仍停；改任务、权限、时区、stagger 或同时改时间+投递，则可能留一个替代 run。
2. **r1593C-2** `system/automation-delivery-contract` **1.40.24→1.40.25**（#217118）：反复重启对每个「投递前中断的合格计划 agent run」最多补一次；替代 run 不能撤销已做动作；替代又被中断：一次性结束、重复等下一正常槽。
3. **r1593C-3** `system/automation-delivery-contract`（同宿主第二点，同轮只 +1）（#218615 / #222280）：CLI 启动失败或收到任何输入前就拒绝输入 → 未读 webhook 通知留给下一次合格 run；可能已被插件或其他收件人看到的通知跳过。
4. **r1593C-4** `engineering/ei-reliability` **3.91.19→3.91.20**（#223830）：IMAP watcher 对报告超 1 MiB 的邮件告警并跳过（原件留邮箱、不自动重试），让后续邮件先进来。
5. **r1593C-5** `meta/mi-memory` **1.7.5→1.7.6**（#206848 / #219257）：scratch notes 保存=全文替换；太长放不进 prompt 时先用 `scratch_get` 读全再替换，想保留的旧文本要一并写回。
6. **r1593C-6** `engineering/wb-debug-loop` **1.471.18→1.471.19**（#220840）：受管 worktree 缺失在模型运行前拦截时，run history 报 missing/retired/mismatched 而非文件路径错误；先恢复 workspace 再重试，暂停过的要另行重新启用。

## 四、弃落（本轮 12.15 §Automations 未落的高潜条）

- #222009（watcher 完成与手动 Run Now 撞车时后继等手动 run）、#222120（重启后手动 cron run 可与超期命令/脚本并行起）：调度并发细节，留给后续。
- #222285（webhook 通知保序直到一次性条件触发；Run Now 可恢复已知未读；显式禁用/移除即丢弃排队通知）、#218332（deferred webhook 找不到 active hours 内时段就拒收而非留队）、#219244（手动成功缩短失败延迟后让排队 webhook 赶上下一提醒）：投递队列语义，高潜未落。
- #211616（公告/失败告警首条以 job 名或 ID 开头）、#222771（自动化成功但结果投递失败要明说）、#211401（attention 告警只留给 Gateway 运维问题，别因报表请收件人跟进就告警）、#223335（静默修复失败不发 context compaction 警告，但仍可求助）：告警卫生，高潜未落。
- #214944（Control UI 标出需创建者批准的已保存自动化+恢复路径）、#212438（Doctor 分启用/禁用作业、预览前 5 个 job ID；禁用作业暂不用管，复用前再授权）、#222313（需沙箱角色：启用命令自动化保存前拒并建议沙箱化 agent turn，禁用草稿仍许）、#217888（权限被拒或无人回答且 agent 不回则本轮失败）、#222751（同账号同权限重登不再停自动化）：权限治理细节。
- #217956（区分缺错误消息与缺诊断）、#217945（cron 启动超时标明阶段、建议先查 run history）、#218265（派发阻塞回执说明 busy 还是 aborted）、#222404（嵌套 subagent 清理可能漏带多余空格旧 ID）、#218708（内存）、#219277（PR Auto-fix 交会话 agent 决定；可能漏旧线程评论）：诊断/性能细节，不投入。

## 五、功能套件

wb-ponytail 498 行 / wb-max-token-saver 499 行 / wb-context-compressor 499 行（4.111.17，本轮无改动）——覆盖完整，无增删。

## 六、门禁

四件 rc=0（142 个 SKILL.md，硬缺口 0，软告警 15）。
