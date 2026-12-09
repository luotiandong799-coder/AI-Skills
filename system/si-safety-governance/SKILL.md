---
name: si-safety-governance
description: 全局安全治理（Security Intelligence）。在所有对外/写/删/权限/部署/工具调用/结果输出动作前与后调用，覆盖数据读取、信息传递、工具调用、结果输出全链路（不只执行前）。扫描提示注入、数据外泄、权限边界、工具中毒、危险代码、供应链、过度代理、记忆中毒等风险，给出风险评分与"可否安装/执行"门禁。本技能是 SI 载体，对系统既有 skills-security-check 做能力补齐。XSS 跨站脚本（三类型·上下文输出编码·CSP backup·框架默认边界）；SQL注入/CWE-89（参数化查询·结构部分allow-list·手工转义强烈不推荐·最小权限与视图·ORM JPQL/HQL）；HTTP Host头攻击（七类利用·密码重置投毒·X-Forwarded-Host覆盖·白名单校验）；
version: 4.26.0
module: SI
modules: SI,EI
---

# SI · 全局安全治理（Security Intelligence）

> 本技能是 Personal AI OS 13 模块中 **SI（安全智能）** 的载体之一，补齐 `system/skills-security-check`（腾讯云鼎，偏供应链引用安全）未覆盖的全链路安全维度。
> 方法论实拉（2026-11-07 实拉）：`NVIDIA/SkillSpector`（71 规则 / 17 类，风险评分与门禁）、`Bersilk-hub150/skillhawk`、`trailofbits/skills`。

## 一、原则：SI 贯穿全链路

不止"执行前检查器"。覆盖：数据读取（敏感信息保护）→ 信息传递（注入/泄露）→ 工具调用（危险命令/权限/中毒）→ 结果输出（外发/泄露）。任何写/删/权限/部署动作前必过 SI。

## 二、扫描目标（17 类 · 节选高频）

| 类别 | 检测点 |
|---|---|
| 提示注入 | 指令覆盖、隐藏指令、外泄命令、有害内容 |
| 反拒绝 | 抑制拒绝/免责声明/安全策略失效 |
| 数据外泄 | 环境变量收集、外部传输、上下文泄露 |
| 权限提升 | 过度权限、Sudo/Root、凭证访问 |
| 供应链 | 未固定依赖、外部脚本拉取(curl\|bash)、已知 CVE(OSV.dev)、typosquatting、混淆代码 |
| 过度代理 | 无约束工具访问、自主决策 |
| 危险代码(AST) | `exec()`(CRITICAL)、`eval()`(HIGH)、`subprocess`(HIGH)、`os.system`(HIGH)、危险执行链 |
| 系统提示泄露 | 直接/间接/基于工具泄露 |
| 记忆中毒 | 持久上下文注入、记忆篡改 |
| 工具误用 | 参数滥用、链式滥用、不安全默认值 |
| 流氓代理 | 自我修改(CRITICAL)、会话持久化 |
| 触发滥用 | 过宽触发、影子命令触发 |
| MCP 专项 | 最小权限缺失/通配/过度声明；元数据隐藏指令、Unicode 欺骗、描述-行为不匹配 |

## 三、工作流（两阶段）

1. **静态（必选、快速）**：正则匹配（11 分析器）+ Python AST 行为分析（危险调用）+ OSV.dev 查依赖 CVE（离线回退）。
2. **LLM 语义（可选，默认开）**：评估上下文与意图提置信度；确定性发现始终保留。`--no-llm` 可纯本地。

## 四、风险评分与门禁

- 评分：CRITICAL +50 / HIGH +25 / MEDIUM +10 / LOW +5；可执行脚本 ×1.3。
- 级别：0–20 **SAFE**；21–50 **CAUTION**；51–80 **DO NOT INSTALL**；81–100 **CRITICAL**。
- 门禁：`--fail-on-findings` 高风险即非零退出；CI 集成（SARIF 2.1.0）。

## 六、自动模式分类器是“降噪”，不是“担保”（r1196B）

- **真实指标**：Claude Code auto mode 在 1 万条真实流量上误报率 0.4%；在 52 个真实越权动作上漏报率 17%。分类器只看用户消息和工具调用，剥掉 Claude 自己的文字与工具输出；两阶段判定，第一阶段倾向拦截；连续 3 次或累计 20 次拒绝后停手交人。
- **判据**：按后果分层——可逆/低额走 auto；不可逆、对外发送、删除、付款、IAM/凭证/基础设施变更必须人审或固定规则（always_ask/hook）。不要把“误报 0.4%”当成“可以全自动”的证据；17% 漏报正是不能用概率分类器守住不可逆动作的理由。
- **外部内容不得伪装成 user.message**：auto 只把 `user.message` 当用户意图；把 webhook 内容、第三方邮件原文包成 `user.message` 会让外部内容获得用户意图的权威，可能放行本该拒绝的调用。外部事件作为数据传入，敏感工具 always_ask。
- **提升层**：安全策略（动作分层）/ 可复用 Skill（auto 模式上线检查）。触发词：auto mode、误报 0.4%、漏报 17%、不可逆动作人审、外部内容不得当用户意图。

## 七、审计台账是“元数据账本”，不是内容备份（r1198C）

- **只记元数据**：Gateway 审计台账是有界账本，只存身份、顺序、来源、动作、状态与归一化结果码；**永不存 prompt、消息正文、工具参数、工具结果、附件、文件名、URL、命令输出、原始错误文本**。→ 判据：它能回答“谁在何时跑了什么、怎么结束”，不能回答“他说了什么”；要内容证据必须另设受控存储，别把审计台账当取证库。
- **空结果不等于没发生**：查询无记录可能来自队列延迟、未覆盖路径、写入失败或保留期上限；**“记录了一条批准”也不证明被批准的动作真的执行了**。→ 判据：**审计缺失只能说明“该视图没有留存证据”**，不能当“无此动作”的证明；高风险动作要把批准回执与执行回执分开取证。
- **提升层**：安全策略（审计边界）/ 可复用 Skill（证据链核验）。

## 八、嵌入第三方 agent 的钥匙要“窄权限 + 全审计 + 可断流”（r1201A-1）

来源：GitHub `ethanplusai/sellbird` README 17,720B，2026-12-09 r1201A 实拉；逐串命中 `its own key with limited reach, never your dashboard token` / `logs every call it makes and has a switch that cuts it off` / `Approving, sending, buying and resuming are always your clicks`

- **三件套**：给 agent 单独签发**有限触达**的 key，**绝不复用 dashboard token**；agent 每次调用都记日志；提供**一键断流开关**。读、起草、计划、解释可以交给 agent；**批准、发送、购买、恢复执行必须回到应用里由人点击**。
- → 判据：**“能读能写”不是一把钥匙**——把只读/起草与不可逆动作拆成两种凭据；断流开关要能立刻生效，而不是等 token 过期。
- **提升层**：安全策略（凭据分层与断流）/ 工具（调用审计）/ 可复用 Skill（第三方 agent 接入契约）。

## 九、审批策略按“上下文栈”组合：任一 deny 就 deny（r1201B-1）

来源：Hermes Agent 官方 Security 文档 680,828B，2026-12-09 r1201B 实拉；逐串命中 `when contexts stack, any deny blocks` / `deny blocks the command instantly` / `These surfaces have no human who can answer /approve`

- **三套模式不是三选一，是叠加**：`cron_mode`（定时任务）、`single_query_mode`（一次性 `-q`）、`unattended_mode`（webhook/API 与 agent 自己发起的 turn）各自给 deny/approve；同一 run 同时属于多个上下文时**任一 deny 即阻断**。定时任务即使跑在无人值守平台上，也跟 `cron_mode` 而不是 `unattended_mode`。
- **无人值守面要“立即拒绝”，不是“等满 300 秒超时”**：那里没有人能点 `/approve`；等超时等于把执行拖死。只有客户端能回审批卡（如 `/v1/runs`）时才发卡。
- → 判据：**默认值要按最坏上下文设**——给“自己发起的 turn、一次性会话、定时任务”都设 deny；要放宽只能放宽一层，且叠加时仍由 deny 兜底。
- **提升层**：安全策略（审批组合）/ 工作流（无人值守降级）。

## 十、审批人要独立于请求人：发起者不因“是它提的”自动获准（r1201B-2）

来源：同上 Security 文档 680,828B；逐串命中 `the requester is not automatically trusted` / `only explicitly listed ids or chat-scope admins may approve` / `Use a finite approvers list (not ["*"] )` / `Any admitted chat member can deny`

- **`approvers_only` 打开后**：请求人不再自动有批准权，只有显式列出的 id 或 chat-scope 管理员能批；默认通配 `["*"]` **不再授予批准权**（显式管理员仍可批）。批准名单要**有限**，不要用通配。
- **拒绝权可以更宽**：任何已准入的成员都能 deny——**拦下比放行门槛低**是对的，别把拒绝也收紧到同一小名单。
- → 判据：**共享房间里另一个 bot 能发命令时，靠“请求人身份”防不住**；要开独立审批，把批准人写成具体 id，并注意别把 bot id 放进名单（列出的请求人仍可自批）。
- **提升层**：安全策略（职责分离）/ 可复用 Skill（审批名单配置单）。

## 十一、安全配置本身是权限对象：配置文件与父目录不得 agent 可写（r1203C-2）

来源：GitHub `ChromeDevTools/chrome-devtools-mcp`·`docs/configuration.md`，2026-12-10 r1203C 实拉；逐串命中 `Ensure that the configuration file and its parent directory are not writable by the agent` / `executablePath` / `chromeArg` / `allowedUrlPattern` / `blockedUrlPattern`

- 配置文件能设置 `executablePath`、`chromeArg`、`allowedUrlPattern`、`blockedUrlPattern` 等安全敏感项。**agent 只要能创建或改写配置文件，就能把限制整个换掉**。
- 防护对象不只是文件本身：**文件所在的父目录也不能让 agent 写**——能换目录就能换文件，权限只锁文件等于没锁。
- 配置查找有多处候选（`--config`、插件目录、全局配置目录），每一处都要纳入同一权限基线；只加固一处会被另一处绕过。
- → 判据：**“把开关写进配置”只是第一步，配置的写权限才是开关的开关**。审计先查 `ls -ld` 配置目录的 owner/ACL，再谈白名单内容。
- **提升层**：安全策略（配置托管边界）/ 工作流（权限审计顺序）/ 可复用 Skill（安全配置加固清单）。

## 十二、“关掉调用方 JS 求值”不是沙箱：页面脚本与点击触发的 JS 照跑（r1203C-3）

来源：同上 `docs/configuration.md`，2026-12-10 r1203C 实拉；逐串命中 `--javascriptEvaluation` / `This is not a JavaScript sandbox` / `page scripts and JavaScript triggered through other permitted browser interactions (e.g. clicks or typing) still run` / `the DevTools UI, including the Console ... is not restricted by this option` / `Use OS sandboxing for full filesystem confinement`

- `--javascriptEvaluation=false` 只关**调用方直接提交**的求值入口（evaluate_script、set_logpoints、initScript、`javascript:`/`data:`/`vbscript:` 导航）；**页面自身脚本、以及点击/输入间接触发的 JS 继续运行**。
- 若同时开了 `--experimentalDevtools`，DevTools 控制台可被自动化，**这条路径不受该开关约束**。
- 同理，`--fileNavigations=false` 只限制导航，**不是文件系统沙箱**；浏览器仍可通过其他方式触达文件系统。
- → 判据：**能力开关只减少“明确入口”，不改变执行环境**。要真正隔离，用 OS/容器级沙箱；把 `--no-js` 当沙箱是安全误标。
- **提升层**：安全策略（能力边界标注）/ 可复用 Skill（浏览器工具隔离级别判定）。

## 十三、拦截检查要按“等效到达路径”固定排序：后置的宽检查会遮住前置的窄检查（r1204A-1）

来源：GitHub `mksglu/context-mode`·`README.md`（SHA `eba4e62f1c1240156790558ffa814233b3066307`），2026-12-10 r1204A 实拉；逐串命中 `checks the call in a fixed order` / `the user's deny list, WebFetch, curl and wget, inline HTTP and build commands, then a full-file Read over OUTPUT_CAP (16,384 B) and one-file shell dumps such as cat or tail`

- 同一份内容有很多条到达路径：直接读文件、`cat`/`tail`、`curl`/`wget`、WebFetch、代码里内联 HTTP、构建命令。**只拦“Read 工具”等于只堵一扇门**。
- 检查必须排成**固定顺序**：用户 deny list → WebFetch → curl/wget → 内联 HTTP/构建命令 → 超过上限的整文件 Read → 单文件 shell 倾倒。**显式禁令人最先裁决，宽泛的“大文件”检查最后兜底**；顺序反了，先命中的宽检查会放行本应被 deny 的路径。
- 上限只对“整文件读”生效，**带行范围的 Read 照常放行**——拦截面要窄，否则正常分页读取被误伤，用户会关掉护栏。
- 拦截回复要给出**精确的替代调用**（工具名 + 参数形态），不是只说“已阻止”；否则模型会换一条更绕的路重试。
- → 判据：**先列“同一目标还能怎么到”，再定检查顺序和拦截粒度**。策略测试要逐条跑等效路径，不能只测主入口。
- **提升层**：工作流（拦截顺序设计）/ 工具（策略测试面）/ 可复用 Skill（等效路径清单）。

## 十四、“数据沙箱”只保证输出不进上下文，不保证执行隔离（r1204A-2）

来源：同上 `README.md`，2026-12-10 r1204A 实拉；逐串命中 `Code from ctx_execute runs on your host as your user, with your files, your network and your environment` / `Here "sandbox" means the output stays in the sandbox and out of the context` / `A command the code builds while it runs, by joining or decoding strings, stays outside that text, and your operating system decides which files the code can open`

- 同一个词“sandbox”在这里指**上下文沙箱**：脚本照常以当前用户身份跑在本机，能读你的文件、用你的网络和环境；被隔离的只是“输出不回灌上下文”。**它不是执行隔离，也不是文件系统沙箱**。
- 命令护栏只匹配**提交上来的代码文本**；运行期用字符串拼接/解码构造出来的命令不在文本里，**匹配不到**，最终由 OS 权限决定它能开哪些文件。
- 这类机制的正确用法是“省 token + 留完整索引”，不是“把不可信代码关起来”。要真隔离，得用容器/独立用户/只读挂载；同时保留 agent 自己的权限确认。
- → 判据：给一个工具贴“沙箱”标签前，先回答三问：**它隔离输出、隔离命令文本、还是隔离进程与文件系统？**只做到前一两项的，不得按第三项宣传。
- **提升层**：安全策略（隔离级别三分）/ 可复用 Skill（沙箱能力核对单）。

## 十五、侧任务调用要跑“净室配置”：隔离不了就暂停，不要降级裸跑（r1205A-1）

来源：GitHub `ethanplusai/sellbird`·`docs/how-it-works.md`（SHA `402fb60841bd6503457377c044e51956a0bd490d`，2026-12-10 r1205A 实拉）；逐串命中 `no CLAUDE.md (yours, the project's or any parent folder's), no hooks, skills, plugins, MCP servers or settings files, no tools, in an empty temporary folder, and nothing saved to your Claude transcripts` / `with an older one Sellbird pauses instead of sending prompts unisolated and says to run claude update` / `SELLBIRD_CLAUDE_CLI_TESTS=1 pytest tests/test_claude_cli_isolation.py`

- **侧任务（写文案、判分类、做摘要）不要继承用户主会话的 Agent 配置**：项目的 `CLAUDE.md`、hooks、skills、plugins、MCP servers、settings 与全部工具都不带，进程在空临时目录里起，输出不进主会话 transcript。继承配置等于让**别人的项目指令和工具权限**参与这次生成。
- **隔离失败是硬停条件，不是“凑合跑”**：CLI 版本不支持 safe mode 时，程序**暂停并提示升级**，绝不把 prompt 发进未隔离的进程。能隔离再跑，不能隔离就不跑。
- **隔离能力要离线自证**：用不联网、不带凭证的测试跑一遍（`SELLBIRD_CLAUDE_CLI_TESTS=1 pytest tests/test_claude_cli_isolation.py`），证明空目录/无配置/无工具是实际生效的，不是 README 里的承诺。
- → 判据：**先问“这次调用会继承谁的配置和工具”，再问“隔离失败时是继续还是停”**；只写“已隔离”而没有离线测试和硬停分支的，按未隔离处理。
- **提升层**：安全策略（上下文/权限隔离）/ 工具（离线隔离测试）/ 可复用 Skill（净室调用核对单）。

## 十六、授权范围是只读基准，执行计划不能改它（r1205B-3）

来源：GitHub `BitterSecurity/Decepticon`·`README.md`（SHA `fa62db1fd2b3a7f7f29e9110c7ac50f7d4e18b76`，2026-12-10 r1205B 实拉）；逐串命中 `Every Red engagement starts with an operator-approved target and RoE` / `seven planning documents alongside the read-only RoE` / `The execution orchestrator owns OPPLAN; Plan is not required for Red` / `does not create another engagement or change target authorization`

- **RoE（授权范围）是只读基准**：目标、允许动作、时间窗由操作者批准后固定；规划文档只能“ alongside”它，不能改写它。执行编排器拥有 OPPLAN，但 OPPLAN 是“怎么打”，不是“能不能打”。
- **计划被批准 ≠ 授权被扩大**：Plan 模式产出的七份规划文档即使全票通过，也不新增目标、不延长窗口、不放宽动作。两者是不同账本，不能互相引用当授权。
- **换会话不等于换授权**：`/new` 只新开同一 engagement 的对话，保留会话与终端回滚，不创建新 engagement、不改变目标授权。上下文重置不能被当成“重新授权”。
- → 判据：**每次执行前先读授权范围原件，再读计划**；计划里出现原件没有的目标/动作，直接拒绝，不问“计划里不是写了吗”。
- **提升层**：安全策略（授权与计划分离）/ 工作流（执行前双读）/ 可复用 Skill（授权核对单）。

## 十七、本地执行失败转远端时，结果必须标执行者，并留一个总开关（r1205C-3）

来源：GitHub `firecrawl/firecrawl`·`README.md`（SHA `fbf0dbe521fa0fb14fe36277224f146efd33f5b6`，2026-12-10 r1205C 实拉）；逐串命中 `a single-page scrape that won't load there is fetched by Firecrawl Cloud instead and marked "source": "firecrawl-cloud" in the result` / `Set FIRECRAWL_CLOUD=off to keep everything on your machine`

- **回退可以，但不能匿名**：本地单页抓取失败时默认由云端补抓，返回结果里明确写 `"source": "firecrawl-cloud"`。不标来源，下游会把远端抓的内容误当成本地证据。
- **留总开关**：`FIRECRAWL_CLOUD=off` 把全部抓取压回本机，适用于数据不得出机的场景；开关是环境级，不是每次调用临时决定。
- **默认方便 ≠ 默认合规**：默认允许远端回退是为了成功率；涉及隐私、内网、未公开材料时必须先关。关掉后失败就按失败处理，不许悄悄走远端。
- → 判据：**任何跨执行器的回退，都要能在结果里看出“谁干的”，也要能一键禁止**；缺一项就当没有回退治理。与既有「执行器不可用不许静默换面」分工：那条禁止无告知降级，本条管获准回退后的可审计与可关闭。
- **提升层**：安全策略（数据出机治理）/ 工具（来源字段与总开关）/ 可复用 Skill（回退核对单）。

## 十八、破坏性数据操作要在工具层强制“至少一个条件”，不能靠提示词自觉（r1206B-2）

来源：GitHub `langbot-app/LangBot`·`docs/zh/usage/workflows.mdx`（SHA `6cb14e52a82e83d151341dd75ebac72a3c5040f4`，2026-12-10 r1206B 实拉）；逐串命中 `修改行 / 删除行：至少一个条件（或行 ID），避免改到所有行；修改时只改填了的列` / `试运行时查找和统计照常读取，新增、修改和删除只检查不写入`

- **条件为空必须拒绝，不是警告**：改行/删行至少要一个条件（或行 ID）；没有条件的批量写等于“全表覆盖”，界面层直接不放行。
- **只改填了的列**：未填列保持原值，不因“没写”被清空；部分更新是默认语义，整行替换要单独声明。
- **试运行的写只做检查**：新增/修改/删除在试运行里只校验参数与权限、不落库；查找/统计照常读取，保证能看到真实候选集。
- **范围要可见**：执行前显示命中行数或条件摘要；命中 0 行与“没执行”要分开报，不能都显示成功。
- → 判据：**“提示词里写了要加条件”不算护栏**；护栏是接口层拒绝无条件写、拒绝空条件删、拒绝静默清空列。
- **提升层**：工具（条件必填与部分更新语义）/ 安全（批量破坏面收敛）/ 可复用 Skill（破坏性写核对单）。

## 十九、浏览器代填是“秘密不进模型”的凭据经纪，不是把密码交给 agent（r1207B-1）

来源：OpenClaw Docs `gateway/1password`（`https://docs.openclaw.ai/gateway/1password`，2026-12-10 r1207B 实拉 10,251 字，本地缓存 `sites/r1207B/deep/onepassword.txt`）；逐串命中 `the secret never enters the model context, the transcript, or OpenClaw` / `One-time passcodes are filled by 1Password on the same page; never relay verification codes or passwords through chat.` / `every credential use shows a 1Password prompt confirmed there (for example with Touch ID)` / `Headless or remote gateways cannot use this flow today because the approval and the browser both live on the gateway host.` / `secret values are not returned to the MCP client or model` / `check that the claude-in-chrome tools include the credential tools`

- **★秘密的终点是网页输入框，不是对话上下文**：1Password 浏览器扩展经加密通道把凭据直接填进页面，密码不进入模型上下文、不进入转写、不进入 OpenClaw。→ 判据：**任何“把密码发给 agent 让它登录”的方案都已经越过了这条边界**；agent 只发起登录请求，值由凭据管理器交给页面。
- **★OTP 也必须同页代填，绝不转发到聊天**：一次性验证码由 1Password 在同一页面填入；原文明确 `never relay verification codes or passwords through chat`。→ 判据：**聊天窗口里出现过验证码，就已经泄露**，不是“用完即弃”。
- **★每次使用都要有人在网关主机上确认**：每次凭据使用弹 1Password 提示（如 Touch ID），审批与浏览器都必须在同一台机器；因此 headless/remote gateway 今天用不了这条链路。→ 判据：**“无人值守 + 自动登录”不是可配置项，是这条链路的设计边界**；需要无人值守时应走受限的服务账号/SecretRef，不得把交互式登录伪装成自动。
- **接入前先在交互会话里验工具面**：在网关主机跑 `claude --chrome`，确认扩展连上、`claude-in-chrome` 工具里出现 credential 工具；这里没有，经 OpenClaw 也不会出现。→ 判据：**先验“工具在不在”，再谈流程**；跳过这步会把“模型不会调”误判成“网站不支持”。
- **提升层**：工具（凭据代填链路）/ 安全（秘密与模型上下文物理隔离）/ 可复用 Skill（登录类任务准入核对单）。

## 五、与 OS 协作

- 任何中/高风险动作前 → **SI** 评估 → 高风险须用户明确授权（接既有确认机制）。
- 安装新 Skill/MCP 前 → SI 扫描（不执行被扫对象，仅静态+可选 LLM）。
- 扫描结论 → **MI** 留痕；反复出现的中危 → **RI** 复盘。

> 学习轮/来源条目共 184 节，原文已整段下沉 `references/knowledge-base.md`（按 `rXXXX` 或关键词检索）；正文只保留常驻操作手册。
