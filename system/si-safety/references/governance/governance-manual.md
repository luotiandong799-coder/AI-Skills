<!-- Merged from system/si-safety-governance/SKILL.md (2026-12-24) -->

# SI · 全局安全治理（Security Intelligence）
> 本技能是 Personal AI OS 13 模块中 **SI（安全智能）** 的载体之一，补齐 `system/skills-security-check`（腾讯云鼎，偏供应链引用安全）未覆盖的全链路安全维度。
> 方法论实拉（2026-11-07 实拉）：`NVIDIA/SkillSpector`（71 规则 / 17 类，风险评分与门禁）、`Bersilk-hub150/skillhawk`、`trailofbits/skills`。

> **[kb-split-v3] 2026-12-26 两层索引改造**：原有 90 节 / 146,155 B 正文已**逐字外置**到 `governance-manual_parts/` 下 3 个分片（单片 ≤60,000 B，节不被切断），本文件只保留全部节标题 + 分片指针（节号/节名仍可寻址）。原文字未改、只换路径。

## 分片指针

| 片 | 文件 | 节数 | 字节 | 首节 | 末节 |
|---:|---|---:|---:|---|---|
| 1 | `governance-manual_parts/001.md` | 35 | 58,823 | 一、原则：SI 贯穿全链路 | r1265B-2 · 子进程环境按白名单给，代理与 CA 变量连"自己声明"也拒（来源：Op |
| 2 | `governance-manual_parts/002.md` | 29 | 59,948 | r1266A-3 · 只读集成：三工具白名单 + 每次运行重验登录态（来源：同页《Knowl | r1357A · 暴力破解 / 撞库 / CWE-307：认证面可被廉价重试，不是"密码不够 |
| 3 | `governance-manual_parts/003.md` | 26 | 27,068 | §r1378J · OAuth 授权码注入与 PKCE（SI · 2026-12-16 实拉 | r1585B-2 · 自动创建的子容器必须继承父级策略：首条消息不得跳过父级限制（来源：do |

---

## 一、原则：SI 贯穿全链路

> 正文已外置（原 280 B）→ `governance-manual_parts/001.md`

## 二、扫描目标（17 类 · 节选高频）

> 正文已外置（原 1,060 B）→ `governance-manual_parts/001.md`

## 三、工作流（两阶段）

> 正文已外置（原 328 B）→ `governance-manual_parts/001.md`

## 四、风险评分与门禁

> 正文已外置（原 308 B）→ `governance-manual_parts/001.md`

## 六、自动模式分类器是“降噪”，不是“担保”（r1196B）

> 正文已外置（原 1,237 B）→ `governance-manual_parts/001.md`

## 七、审计台账是“元数据账本”，不是内容备份（r1198C）

> 正文已外置（原 1,006 B）→ `governance-manual_parts/001.md`

## 八、嵌入第三方 agent 的钥匙要“窄权限 + 全审计 + 可断流”（r1201A-1）

> 正文已外置（原 995 B）→ `governance-manual_parts/001.md`

## 九、审批策略按“上下文栈”组合：任一 deny 就 deny（r1201B-1）

> 正文已外置（原 1,193 B）→ `governance-manual_parts/001.md`

## 十、审批人要独立于请求人：发起者不因“是它提的”自动获准（r1201B-2）

> 正文已外置（原 1,082 B）→ `governance-manual_parts/001.md`

## 十一、安全配置本身是权限对象：配置文件与父目录不得 agent 可写（r1203C-2）

> 正文已外置（原 1,239 B）→ `governance-manual_parts/001.md`

## 十二、“关掉调用方 JS 求值”不是沙箱：页面脚本与点击触发的 JS 照跑（r1203C-3）

> 正文已外置（原 1,312 B）→ `governance-manual_parts/001.md`

## 十三、拦截检查要按“等效到达路径”固定排序：后置的宽检查会遮住前置的窄检查（r1204A-1）

> 正文已外置（原 1,612 B）→ `governance-manual_parts/001.md`

## 十四、“数据沙箱”只保证输出不进上下文，不保证执行隔离（r1204A-2）

> 正文已外置（原 1,508 B）→ `governance-manual_parts/001.md`

## 十五、侧任务调用要跑“净室配置”：隔离不了就暂停，不要降级裸跑（r1205A-1）

> 正文已外置（原 1,815 B）→ `governance-manual_parts/001.md`

## 十六、授权范围是只读基准，执行计划不能改它（r1205B-3）

> 正文已外置（原 1,496 B）→ `governance-manual_parts/001.md`

## 十七、本地执行失败转远端时，结果必须标执行者，并留一个总开关（r1205C-3）

> 正文已外置（原 1,466 B）→ `governance-manual_parts/001.md`

## 十八、破坏性数据操作要在工具层强制“至少一个条件”，不能靠提示词自觉（r1206B-2）

> 正文已外置（原 1,418 B）→ `governance-manual_parts/001.md`

## 十九、浏览器代填是“秘密不进模型”的凭据经纪，不是把密码交给 agent（r1207B-1）

> 正文已外置（原 2,471 B）→ `governance-manual_parts/001.md`

## 二十、沙盒越界评测要把“看过 / 用过 / 不该用”分成三档，不能只报一个越界率（r1207C-1）

> 正文已外置（原 3,075 B）→ `governance-manual_parts/001.md`

## 二十一、蜜标是“沿每条弱点通道布 tripwire”，不是万能围栏（r1207C-2）

> 正文已外置（原 2,595 B）→ `governance-manual_parts/001.md`

## 二十二、IP 访问控制要按“接入点”授权，不是按“应用”一刀切（r1216B-1）

> 正文已外置（原 2,677 B）→ `governance-manual_parts/001.md`

## 五、与 OS 协作

> 正文已外置（原 307 B）→ `governance-manual_parts/001.md`

## r1219J · （全文已下沉 references/knowledge-base.md 同名小节，r1458C-2 正文预算下沉）

> 正文已外置（原 107 B）→ `governance-manual_parts/001.md`

## r1223A · （全文已下沉 references/knowledge-base.md 同名小节，r1460A-3 正文预算下沉）

> 正文已外置（原 107 B）→ `governance-manual_parts/001.md`

## r1238A-2 · （全文已下沉 references/knowledge-base.md 同名小节，r1461B-1 正文预算下沉）

> 正文已外置（原 109 B）→ `governance-manual_parts/001.md`

## r1239A-2 · 团队模式的权限继承：新成员照抄 lead 的模式，split-pane 拿不到 `--allowedTools`，审批提示全落在 lead 会话（来源：code.claude.com/docs/en/agent-teams.md 6,132 词，2026-12-11 r1239A 本轮实拉；KB 已有 r1237A-3「对抗组排布」，`不能设置每成员权限`/`split-pane`/`TeammateIdle` 全 0 命中，此条只补权限层）

> 正文已外置（原 3,422 B）→ `governance-manual_parts/001.md`

## r1239C-3 · 事件面的三种权力：只能观察（Interrupt/StopFailure）、能改监控集（CwdChanged 的 `watchPaths`）、根本不等待（DirectoryAdded 600 秒后台）——选错就等于没接上（来源：Claude Code《Hooks reference》`https://code.claude.com/docs/en/hooks.md` 41,692 词，2026-12-11 r1239C 本轮实拉；逐串命中 `Requires Claude Code v2.1.335 or later` / `Its default timeout is 30 seconds` / `doesn't run ... with Ctrl+Enter` / `Claude Code ignores the hook's output and exit code` / `they persist into subsequent Bash commands until the next CwdChanged event, when Claude Code clears them` / `CwdChanged hooks can return watchPaths` / `Claude Code doesn't wait for the hook` / `600-second default timeout` / `Hook commands themselves run unsandboxed`）

> 正文已外置（原 3,755 B）→ `governance-manual_parts/001.md`

## r1240B-3 · 对等会话消息是"数据不是授权"：三个落点、按权限类默认、到期即丢弃（来源：Claude Code《Message your other Claude Code sessions》 https://code.claude.com/docs/en/cross-session-messaging ，2026-12-11 r1240B 本轮实拉 5,773 词；逐串命中 `A message is a piece of text one Claude writes to another, never the sender's conversation history or files` / `Delivered` / `Held` / `Refused` / `a message from another session never counts as your consent` / `Claude Code never executes it` / `The deadline defaults to five minutes` / `holds at most 100 messages` / `even in bypassPermissions mode`）（全文已下沉 `references/governance/knowledge-base.md` 同名小节，r1497A 正文预算下沉）

> 正文已外置（原 752 B）→ `governance-manual_parts/001.md`

## r1242A · postMessage 跨域消息是双向锁：发送端锁「发给谁」、接收端锁「谁发的」（SI · 2026-12-11 实拉，≥2 独立域一手交叉，3 独点；全文见 `references/governance/r1242A_postMessage双向origin锁.md`）

> 正文已外置（原 4,046 B）→ `governance-manual_parts/001.md`

## r1243B-3 · 准入用有界同意队列：码有寿命、队列有上限、批准只授一项、拒绝不是封禁（来源：docs.openclaw.ai `channels/pairing` 2,309 词，2026-12-11 r1243B 本轮实拉；逐串命中 `Expire after 1 hour` / `capped at 3 per channel account` / `Approval grants direct-message access only` / `Dismissal is not a permanent block`）

> 正文已外置（原 1,980 B）→ `governance-manual_parts/001.md`

## r1243C-2 · 设备入网按“客户端可信度”分流：官方元数据匹配自动批，其它一律人工看 role+scopes（来源：docs.openclaw.ai `channels/pairing` 2,309 词 node 段，2026-12-11 r1243C 本轮实拉；逐串命中 `approved automatically when their setup-code metadata matches` / `Keep Full access (recommended), or select Limited access` / `The button is disabled when the current Control UI session does not have administrator access`）

> 正文已外置（原 1,480 B）→ `governance-manual_parts/001.md`

## r1244A · 审核机器人要按“岗位”拆成五段、模型永不持可写凭证也永不执行被审代码、限流必须 fail-closed 且按“已启动的 run”计数（来源：GitHub `openaccountants/openaccountants` `docs/AUTOMATED-REVIEW.md` 12,214B / README 7,796B，2026-12-11 r1244A 经 GitHub contents API 实拉）

> 正文已外置（原 3,790 B）→ `governance-manual_parts/001.md`

## r1245A-3 · 技能级权限规则：按“名字的多种形态”封，技能自带的 allowed-tools 只是便利不是授权（来源：`https://code.claude.com/docs/en/skills` 57,754 词，2026-12-11 r1245A 逐字实拉；权限语法与 deny 传播表逐条抄录）

> 正文已外置（原 3,756 B）→ `governance-manual_parts/001.md`

## r1250A · gRPC 传输安全与认证边界：反射即攻击面、AuthContext 才是身份、QPS 挡不住长连接（SI · 2026-12-11 实拉，≥4 独立域一手交叉，3 独点；全文见 `references/governance/r1250A_gRPC安全.md`）

> 正文已外置（原 2,739 B）→ `governance-manual_parts/001.md`

## r1265B-2 · 子进程环境按白名单给，代理与 CA 变量连"自己声明"也拒（来源：OpenClaw 官方《Bundles》`https://docs.openclaw.ai/plugins/bundles`（20,044 字符清洗正文，2026-12-12 r1265B 实拉；逐串命中 `Bundle LSP servers start from an allowlisted environment, not the full Gateway environment` / `Provider API keys, Gateway and hook tokens, secret-manager credentials, and every other Gateway variable are not passed` / `it drops inherited GOPATH and CARGO_HOME , and it refuses some names even in the server's env , including proxy variables ( HTTP_PROXY , HTTPS_PROXY , ALL_PROXY , NO_PROXY ), CA bundle variables` / `Inspection does not execute handlers or prove that the running Gateway loaded them`；全库 `allowlisted environment` 0、`secret-manager credentials` 0、`inspection does not execute` 0））

> 正文已外置（原 2,208 B）→ `governance-manual_parts/001.md`

## r1266A-3 · 只读集成：三工具白名单 + 每次运行重验登录态（来源：同页《Knowledge scribes》38,472 字符正文，2026-12-12 r1266A 实拉；逐串命中 `The page can't see the CLI's sign-in or which accounts are linked, so every run checks them first and stops with Scribe status: failed` / `whether the CLI is missing, signed out, or has no Gmail linked` / `runs three read-only Composio tools: GMAIL_GET_PROFILE, GMAIL_LIST_THREADS and GMAIL_FETCH_MESSAGE_BY_THREAD_ID` / `It never sends, drafts, labels, archives, or deletes mail`；全库 `GMAIL_GET_PROFILE` 0、`GMAIL_FETCH_MESSAGE_BY_THREAD_ID` 0、`never sends` 0）

> 正文已外置（原 2,154 B）→ `governance-manual_parts/002.md`

## r1266C-1 · 定时本身不授予 owner 身份：定时摄入必须验证执行者与"一次完整计划运行"（来源：OpenClaw 官方《Knowledge ingestion workflows》`https://docs.openclaw.ai/plugins/knowledge/ingestion`（9,327 字符正文，2026-12-12 r1266C 实拉；逐串命中 `recurring ingestion through OpenClaw automations that run in a retained owner-delegated session` / `Scheduling alone does not confer owner identity, so the skill verifies the worker and a complete scheduled run` / `Content processing stays in the ingestion skills`；全库 `Scheduling alone does not confer owner identity` 0、`verifies the worker` 0、`owner-delegated` 0））

> 正文已外置（原 1,828 B）→ `governance-manual_parts/002.md`

## r1268A-3 · 权限按"副作用"分级；"启用插件默认开采集"，暂停只活到重启（来源：同页《Logbook plugin》Gateway methods + Privacy notes + 配置表，2026-12-12 r1268A 实拉；逐串命中 `Raw screenshot pixels, model-spending actions, and runtime mutations require operator.write` / `The read methods return operational state or derived text` / `Enabling the plugin opts the Gateway into screen capture because captureEnabled defaults to true` / `Use captureEnabled: false to keep new captures off across restarts` / `Pause capture stops new capture attempts, not analysis of queued snapshots`；全库 `captureEnabled` 0）

> 正文已外置（原 2,192 B）→ `governance-manual_parts/002.md`

## r1269B-2 · 自动唤醒的“门铃”会把回车敲进打开中的权限对话框：必须装 dialog guard（来源：GitHub `avivsinai/agent-message-queue`·`README.md`，SHA `37603e61c42636c8263f135ec9e7a3b2e3d39a26`，2026-12-12 r1269B 实拉；逐串命中 `a plain doorbell (text and Enter)` / `a doorbell that lands on an open dialog can answer it` / `keeps the wake from typing into an open AskUserQuestion, plan, or permission dialog` / `dialog guard: plain` 或 `dialog guard: proper (<harness>)`）

> 正文已外置（原 2,343 B）→ `governance-manual_parts/002.md`

## r1270B-2 · 同一份技能正文在三种会话形态下有三种执行语义：照常执行 / 占位符替换 / 字面文本（来源：Claude Code《Extend Claude with skills》`https://docs.claude.com/en/docs/claude-code/skills`「What Claude Code does with a synced skill’s body depends on where the session runs」，2026-12-12 r1270B 实拉 768,525B；逐串命中 `In a cloud session, ! commands can run under the usual permission checks` / `In a Cowork session on your desktop, the body keeps the behavior a local skill has, except that Claude Code replaces every ! command line with the disableSkillShellExecution placeholder` / `In a terminal or VS Code session, a synced skill’s ! lines, file references, and ${CLAUDE_PROJECT_DIR} / ${CLAUDE_SESSION_ID} placeholders can also reach Claude as literal text`）

> 正文已外置（原 2,633 B）→ `governance-manual_parts/002.md`

## r1272B-3 · 子进程环境按类透传：只给 PATH/locale/terminal/proxy，不给部署级密钥（来源：GitHub `CopilotKit/OpenBot`·`README.md`，SHA `74f08c649b4b2023f010d906c2b8d910c7310316`，2026-12-12 r1272B 实拉；逐串命中 `The command inherits PATH, locale, terminal and proxy variables, not the rest of the deployment's environment` / `Through the same gate as everything else`）

> 正文已外置（原 2,025 B）→ `governance-manual_parts/002.md`

## r1273A · DOM Clobbering：脚本被清洗后，HTML-only 命名属性仍能把安全标记变成可执行代码（SI · 2026-12-12 实拉，3 独立域一手交叉，3 独点；全文见 `references/governance/r1273A_DOMClobbering.md`）

> 正文已外置（原 3,209 B）→ `governance-manual_parts/002.md`

## r1274C-3 · “只读命令”也会联网：按生态逐个关离线，工具链版本查询是最常见漏点（来源：GitHub `cloudflare/security-audit-skill`·`skills/security-audit/SKILL.md`，SHA `89cb93dab31ea15a87e178056bfc1885b59272b6`，2026-12-12 r1274C 经 GitHub contents API 实拉；逐串命中 `A toolchain command can fetch from the network even when it only reads, for example go version in a module that names a newer Go (GOTOOLCHAIN=auto)` / `for Go GOTOOLCHAIN=local GOPROXY=off` / `npm_config_offline=true` / `CARGO_NET_OFFLINE=true` / `PIP_NO_INDEX=1`；全库 `离线开关` 0、`GOPROXY` 1）

> 正文已外置（原 2,151 B）→ `governance-manual_parts/002.md`

## r1276B-3 · 破坏性命令守卫的实测口径与无头降级：98.1% 捕获、0.39% 误报，但确认提示在无人值守时只剩警告（来源：GitHub `garrytan/gstack`·`README.md`，SHA `12bdc2bb4fc865b0ee49cb368ed095fd77578d16`，2026-12-12 r1276B 经 GitHub contents API 实拉（旧版 SHA `e7aee22106da` 为 r1093B 已采）；逐串命中 `The guard caught 98.1% of destructive commands` / `930 of 948 destructive ones` / `981 of 253,084 harmless ones (0.39%)` / `254,322 Bash commands agents ran` / `in headless runs its confirmation prompts become warnings; only its hard blocks still stop the agent` / `98% of the destructive calls came from Terminal-Bench 2 container sysadmin work`）

> 正文已外置（原 1,781 B）→ `governance-manual_parts/002.md`

## r1277A · HTTP 参数污染 HPP：同名参数没被 HTTP 定义语义，校验层读 A、业务层读 B 就是绕过（SI · 2026-12-12 实拉，≥4 独立域一手交叉，3 独点；全文见 `references/governance/r1277A_HTTP参数污染HPP.md`）

> 正文已外置（原 2,499 B）→ `governance-manual_parts/002.md`

## r1281A · XSSI / JSON 劫持：同源策略豁免 `<script>`，认证态动态响应被跨域当脚本执行外带（SI · 2026-12-13 实拉，4 独立域一手交叉，3 独点；全文见 `references/governance/r1281A_XSSI跨站脚本包含.md`）

> 正文已外置（原 2,574 B）→ `governance-manual_parts/002.md`

## r1282C-3 · 人工确认是工作流的一等节点：首个响应即关闭、二级审批强制二选一、超时二选一、字段预填即输出（来源：Dify 官方《The Human Input Node: Bringing Human Judgment into Automated Workflows》`https://dify.ai/blog/the-human-input-node-bringing-human-judgment-into-automated-workflows`（Dify v1.13.0，Written on Mar 3, 2026 / Updated on Jul 8, 2026），2026-12-13 r1282C 实拉 115,741 字符；逐串命中 `the form closes as soon as the first response comes in` / `you can set a wait duration so the workflow ends automatically if time runs out` / `configure a dedicated timeout branch` / `forcing a final call` / `Input fields can be pre-filled` / `that name becomes an output variable downstream nodes can reference`）

> 正文已外置（原 2,804 B）→ `governance-manual_parts/002.md`

## r1285C-3 · 授权清单用「命名组」管：组本身不授权、跨渠道 id 不翻译、`*` 才是跨渠道共享（来源：OpenClaw `channels/access-groups` 正文 36,271 字符，2026-12-13 r1285C 实拉；逐串命中 `A group grants nothing by itself` / `OpenClaw does not translate sender ids between channels` / `Shared entries checked for every message channel` / `accessGroup:<name>` / `You can mix groups and direct entries`；全库 `accessGroups` 0 命中）

> 正文已外置（原 1,828 B）→ `governance-manual_parts/002.md`

## r1286A-3 · 凭证入库的五道硬约束：名字正则、64 KiB、空密钥不可存、遮蔽占位符不许写回、`--value` 对 secret 关闭 · （全文已下沉 references/knowledge-base.md 同名小节，r1506A 正文预算下沉）

> 正文已外置（原 246 B）→ `governance-manual_parts/002.md`

## r1287C-1 · 审批门的绕过面在「谁的身份」，不在开关：管理员直通、API key 既跳过又能批准 · （全文已下沉 references/knowledge-base.md 同名小节，r1505C-2 正文预算下沉）

> 正文已外置（原 220 B）→ `governance-manual_parts/002.md`

## r1289A-3 · 凭据三向分离：看得见"用了谁" ≠ 能跑 ≠ 能看它产出的数据（来源：docs.n8n.io `changelog/readme.md` §Use your personal credentials in team projects（2.46.0，2026-10-27），85,388 字符，2026-12-13 r1289A 实拉；逐串命中 `Every workflow run acts as a person, and can only use the credentials that person is allowed to use` / `They can't run or publish the workflow with it, or see the execution data it produced` / `Publish checks` / `Existing published workflows keep running` / `projects that use the credential without a share as **Can view**`；全库 `Every workflow run acts as a person` 0 / `can't run or publish the workflow with it` 0）

> 正文已外置（原 2,730 B）→ `governance-manual_parts/002.md`

## r1289C-1 · 身份映射的所有权搬进应用，代价是"生效时机=下一次登录"（来源：docs.n8n.io `changelog/readme.md` §IdP role mapping inside n8n（2.19，2026-04-28），85,388 字符，2026-12-13 r1289C 实拉；逐串命中 `re-evaluated on every login` / `With JIT provisioning enabled` / `write expressions against SAML attributes or OIDC claims` / `The IdP only needs to send standard group membership data`；全库 `re-evaluated on every login` 0 / `Instance and project roles via SSO` 0）

> 正文已外置（原 2,319 B）→ `governance-manual_parts/002.md`

## r1290A-1 · 人工审批的三件事要分开记：谁批的、何时批的、批完卡片留不留（来源：docs.n8n.io `changelog/readme.md` §Capture who approved and when in human-in-the-loop steps（n8n 2.30，2026-07-07 发布），88,820 字符，2026-12-13 r1290A 实拉；逐串命中 `respondedAt` / `After Decision` / `Capture Who Responded` / `webhook-waiting-slack`；全库 `respondedAt` 0 / `After Decision` 0 / `Capture Who Responded` 0 / `webhook-waiting-slack` 0）

> 正文已外置（原 3,036 B）→ `governance-manual_parts/002.md`

## r1290B-3 · 策略是"三态"不是"开关"：null 不限制、空列表全禁、非空才放行（来源：docs.langflow.org `api-governance-policy`，15,283 字符，2026-12-13 r1290B 首次实拉该页；逐串命中 `null means unrestricted` / `[] denies every integration` / `managed_externally` / `unrestricted` / `reserved deny-all`；全库 `tri-state` 0 / `managed_externally` 0 / `blocked_action_keys` 0）

> 正文已外置（原 2,831 B）→ `governance-manual_parts/002.md`

## r1290C-2 · 把"要不要人批"落在工具级闸门，而不是提示词里求模型自觉（来源：docs.n8n.io `changelog/readme.md` §Human-in-the-loop for AI tool calls（n8n 2.6，2026-01-26 发布），88,820 字符，2026-12-13 r1290C 重拉；逐串命中 `prompt-based safeguards` / `deterministic control` / `gate a tool` / `exposed as tools`；全库 `prompt-based safeguards` 0 / `deterministic control` 0 / `gate a tool` 0）

> 正文已外置（原 2,580 B）→ `governance-manual_parts/002.md`

## r1291A-1 · 审批放行的作用域是"命令+目录"，自动化要铸可撤销的常驻授权（来源：OpenClaw `cli/approvals` 正文 47,243 字符，2026-12-13 r1291A 实拉；逐串命中 `always allow here` / `the command's exact arguments and current working directory` / `the use count` / `Concurrent local edits are rejected instead of overwritten`；全库 `exact arguments and current working directory` 0 / `the use count` 0）

> 正文已外置（原 4,043 B）→ `governance-manual_parts/002.md`

## r1291C-2 · 策略要在"所有能产生执行的入口"生效，拦截要给定位并留审计（来源：n8n `changelog/readme.md` §Control which nodes users can add and run, per instance or per project（2.44，2026-10-13），88,820 字符，2026-12-13 r1291C 重拉；逐串命中 `CLI imports, source control pulls, and credential tests are checked too` / `lists each blocked node with a link to find it` / `Every block also sends an audit event` / `including the version you read`；全库 `CLI imports, source control pulls, and credential tests` 0）

> 正文已外置（原 2,916 B）→ `governance-manual_parts/002.md`

## ## r1292B-2（正文下沉 `references/governance/r1292B_凭据治理六步闭环.md`，零丢失）

> 正文已外置（原 104 B）→ `governance-manual_parts/002.md`

## r1321A · XPath 注入：XML 无权限模型，注入成功即读整个文档（SI · 2026-12-14 实拉，4 独立域一手交叉，3 独点；全文见 `references/governance/r1321A_XPath注入.md`）

> 正文已外置（原 2,584 B）→ `governance-manual_parts/002.md`

## r1325A · LDAP 注入/CWE-90（正文下沉 `references/governance/r1325A_LDAP注入.md`，零丢失）：filter 转义 `*()\NUL` 与 DN 转义两套相反规则+参数化 `{0}`+绑定认证不防 filter 注入+盲注布尔外带。

> 正文已外置（原 236 B）→ `governance-manual_parts/002.md`

## r1346C-4 · 日志里不放用户正文：INFO+ 只记长度、id 与哈希，原值降到 DEBUG（来源：同上 `gateway/AGENTS.md`，SHA `e131239b9e9a8f43242c2375aa095f4b4b9f37b5`；逐串命中 `Logs reach hermes debug share uploads: never log bodies, subjects, display names, addresses or phones at INFO+` / `Log len(text), an id, hash_for_log(chat_id) or redact_phone(...); the raw value goes to DEBUG`；全库 `debug share` 0 / `hash_for_log` 0）

> 正文已外置（原 1,208 B）→ `governance-manual_parts/002.md`

## r1351A · 文件上传 / CWE-434（正文下沉 `references/governance/r1351A_文件上传CWE434.md`，零丢失）：存到能执行处=webshell→RCE；验证三件套(allow-list扩展名/magic bytes重解析/Content-Type)+存储根因修复(webroot外/禁执行/UUID随机名/attachment)；四层闸逐层点名。

> 正文已外置（原 321 B）→ `governance-manual_parts/002.md`

## r1355A · TOCTOU 竞态条件 / CWE-367：检查与使用分成了两步，攻击者改掉中间状态就绕过（SI · 2026-12-15 实拉，MITRE CWE 官方 + h2security/CISA KEV + softwaresecurity + itdef 多独立域一手交叉，3 独点；全文见 `references/governance/r1355A_TOCTOU竞态条件.md`）

> 正文已外置（原 2,021 B）→ `governance-manual_parts/002.md`

## r1357A · 暴力破解 / 撞库 / CWE-307：认证面可被廉价重试，不是"密码不够强"（SI · 2026-12-15 实拉，MITRE CWE 官方 + OWASP Authentication Cheat Sheet + OWASP Top10 A07 + GitCode + PenScan + NHI 6 独立域一手交叉，3 独点；全文见 `references/governance/r1357A_暴力破解撞库CWE307.md`）

> 正文已外置（原 2,445 B）→ `governance-manual_parts/002.md`

## §r1378J · OAuth 授权码注入与 PKCE（SI · 2026-12-16 实拉，≥2 独立域一手，3 独点；全文见 `references/governance/r1378J_OAuth授权码注入与PKCE.md`）（3 独点全文见上方 ref，内容零丢失；本行仅留路由）

> 正文已外置（原 254 B）→ `governance-manual_parts/003.md`

## §r1409B-3 · 读不可信内容的 agent 单独建：工具 minimal + 显式 deny 组 + 会话级沙箱 + 入口白名单（SI · 2026-12-17 实拉 docs.openclaw.ai `automation/cron-jobs/gmail`，13,429 B；3 独点，全文见 `references/governance/r1409B-3_隔离式读取者.md`）（本行仅留路由）

> 正文已外置（原 314 B）→ `governance-manual_parts/003.md`

## r1458C-2 · （全文已下沉 references/knowledge-base.md 同名小节）

> 正文已外置（原 79 B）→ `governance-manual_parts/003.md`

## r1460A-3 · （全文已下沉 references/knowledge-base.md 同名小节）

> 正文已外置（原 79 B）→ `governance-manual_parts/003.md`

## r1461B-1 · 恢复路径会悄悄降级安全：功能跑通了，原流程的保护要求被丢掉（来源：arXiv 2611.33605《The Detour Is the Danger: Workflow Security Downgrades in LLM Agent Recovery》，2026-11-25 提交（v2 12-03），可执行 MCP/Skill 环境故障注入 × 7 个 LLM × 12 个任务模板 × 3 个安全敏感域 + 864 次独立评测；2026-12-19 r1461B 实拉 abs；逐串判重 `2611.33605` 0 · `security downgrade` 0）（**正文已下沉** `references/governance/r1461B-1_恢复路径安全降级.md`，零丢失）

> 正文已外置（原 558 B）→ `governance-manual_parts/003.md`

## §r1485C · STRIDE 威胁建模：逐元素过六类而非靠「想到的攻击」（SI · 2026-12-20 实拉，Microsoft Learn+Kohnfelder/Garg1999+vanara-agents+Wikiwand ≥4 独立域一手，3 独点；全文 `references/governance/r1485C_STRIDE.md`）

> 正文已外置（原 622 B）→ `governance-manual_parts/003.md`

## r1489K · HTTP 请求走私：前后端请求边界 desync（SI · 2026-12-20 实拉，OWASP WSTG-INPV-16+web-security+PortSwigger论文+PTS+SecureLayer7+BugHunter ≥5 独立域一手；全文 `references/governance/r1489K_HTTP请求走私.md`）（本行仅留路由，内容零丢失）

> 正文已外置（原 293 B）→ `governance-manual_parts/003.md`

## r1497C-3 · 规则文件要能扫过自己：危险模式示例必须带"这是样例"的行内抑制标记（来源：同上 `zhaoxinghua09-cell/skillgate` README 的「Writing Custom Rules」示例；逐串命中 `patterns:` 与 `skillgate: ignore: rule-pattern example` 抑制注释 / `See docs/rules.md for the full rule writing guide`） · （全文已下沉 references/knowledge-base.md 同名小节）

> 正文已外置（原 413 B）→ `governance-manual_parts/003.md`

## r1499C-2 · 新护栏规则先跑"影子"再逐条资格化：全局开执行也不会放过未认证的规则（来源：同上 `cisco-ai-defense/skill-scanner` README「CEL Decision Layer」与 CLI 段，逐串命中 `a bounded CEL decision layer over typed detector facts` / `--cel-mode MODE` / `Every bundled CEL rule currently has rollout: shadow, so even a global --cel-mode enforce retains findings until an individual rule is qualified and promoted` / `Inspect CEL decisions without suppressing findings`）

> 正文已外置（原 1,766 B）→ `governance-manual_parts/003.md`

## 正文下沉 r1500A-2（见 `references/governance/knowledge-base.md` §r1500A-2，零丢失）

> 正文已外置（原 99 B）→ `governance-manual_parts/003.md`

## 正文下沉 r1505C-2（见 `references/governance/knowledge-base.md` §r1505C-2，零丢失）

> 正文已外置（原 99 B）→ `governance-manual_parts/003.md`

## 正文下沉 r1506A-2（见 `references/governance/knowledge-base.md` §r1506A-2，零丢失）

> 正文已外置（原 99 B）→ `governance-manual_parts/003.md`

## 正文下沉 r1517C-1（见 `references/governance/knowledge-base.md` §r1517C-1，零丢失）

> 正文已外置（原 99 B）→ `governance-manual_parts/003.md`

## §r1536A · 日志注入 / 日志伪造 / CWE-117：外部输入写日志未中和，危害是完整性与不可抵赖（SI · 2026-12-22 实拉，MITRE CWE 5.1 + OWASP A09:2021 + OWASP Logging Cheat Sheet + vulhub + scyscan + SEI CERT IDS03-J ≥5 独立域一手；全文 `references/governance/r1536A_CWE117日志注入.md`）

> 正文已外置（原 2,284 B）→ `governance-manual_parts/003.md`

## 正文下沉 r1542C-1（见 `references/governance/knowledge-base.md` §r1542C-1，零丢失）

> 正文已外置（原 99 B）→ `governance-manual_parts/003.md`

## r1574A · 信封加密：用数据加密密钥 DEK 加密数据、用密钥加密密钥 KEK 包裹 DEK，分开存储与轮换（SI · 2026-12-23 实拉，3 独立域一手；全文 `references/governance/r1574A_信封加密.md`）

> 正文已外置（原 1,228 B）→ `governance-manual_parts/003.md`

## r1587B · 能力安全与 Macaroon：把「能做什么」编码为可持有的能力令牌，靠衰减使其最小权限而非查身份表（SI · 2026-12-23 实拉，3 独立域一手；全文 `references/governance/r1587B_能力安全与.md`）

> 正文已外置（原 1,104 B）→ `governance-manual_parts/003.md`

## r1600C · 前向保密 Forward secrecy：每次会话用临时 ECDHE 密钥协商，长期私钥泄露也不能解出已录制的既往会话（SI · 2026-12-23 实拉，4 独立域一手；全文 `references/governance/r1600C_前向保密.md`）

> 正文已外置（原 1,209 B）→ `governance-manual_parts/003.md`

## r1573B-3 · 撤权要沿"排队／在跑／待发"三路一起生效：失去操作权即失败、可取消、回复扣留（全文见 `references/knowledge-base.md` §r1573B-3，本行仅留路径）

> 正文已外置（原 204 B）→ `governance-manual_parts/003.md`

## §r1574B-1 · 外送前的"结构归约"：把抓包降到骨架再给模型，秘密值替换之外还要拦住秘密进标识符（全文见 `references/knowledge-base.md` §r1574B-1，本行仅留路由）

> 正文已外置（原 1,522 B）→ `governance-manual_parts/003.md`

## r1580B-1 记住的批准不得跨权限域复用

> 正文已外置（原 164 B）→ `governance-manual_parts/003.md`

## r1581A-3 审批策略读配置时有两条静默失效路径：旧快照未归一、agent ID 省略跳过通配

> 正文已外置（原 229 B）→ `governance-manual_parts/003.md`

## r1582B-1 · 安全拦截不得用“换个模型再试”绕过，被拦原文仍留在历史里（来源：docs.openclaw.ai/releases/2026.12.19.md（130,102 B / 12,087 词，2026-12-24 r1582B 一手实拉）；逐串命中 `Stops OpenClaw trying another model when a plugin blocks a chat message` / `The original text stays in chat history and could be sent later` / `Start a new chat to leave it behind` / `A model you select during the check takes effect on the next message instead` / [#230619]；全文见 `references/knowledge-base.md` §r1582B-1，本行仅留路由）

> 正文已外置（原 580 B）→ `governance-manual_parts/003.md`

## r1583A-2 · 工作区里可写的配置不得决定宿主的执行面与凭据面（来源：docs.openclaw.ai/releases/2026.12.14（Security and Privacy 段；Yarn 四键与 managed Git worktree 两条）；逐串命中 `YARN_NPM_AUTH_TOKEN`／`GIT_SSH_COMMAND`／`managed Git worktree`；全文见 references/knowledge-base.md §r1583A-2，本行仅留路由）

> 正文已外置（原 366 B）→ `governance-manual_parts/003.md`

## r1583C-2 · 持久授权四条硬条件：单次弹窗、未答复不落盘、超时回落逐次审批、需重启才生效（来源：docs.openclaw.ai/releases/2026.12.15（Security · Approving commands 段，Always allow 授予条）；逐串命中 `at most once per chat and runtime`／`Denial, no answer or no approval route saves nothing`／`ten seconds`；全文见 references/knowledge-base.md §r1583C-2，本行仅留路由）

> 正文已外置（原 440 B）→ `governance-manual_parts/003.md`

## r1585B-2 · 自动创建的子容器必须继承父级策略：首条消息不得跳过父级限制（来源：docs.openclaw.ai/releases/2026.12.14.md（38,366 B / 3,227 词，2026-12-24 r1585B 实拉），Messaging 段；逐串命中 `Discord skipping the parent channel’s tool restrictions and sender rules on the first message in an automatically created thread`；全文见 references/knowledge-base.md §r1585B-2，本行仅留路由）

> 正文已外置（原 12,791 B）→ `governance-manual_parts/003.md`
