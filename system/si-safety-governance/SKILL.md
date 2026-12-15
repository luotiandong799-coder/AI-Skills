---
name: si-safety-governance
description: 全局安全治理（Security Intelligence）。在对外/写/删/权限/部署/工具调用/结果输出动作前后调用，覆盖读/传/调用/输出全链路。扫描提示注入、数据外泄、权限边界、工具中毒、危险代码、供应链、过度代理、记忆中毒等风险，给出风险评分与"可否安装/执行"门禁。本技能是 SI 载体，对系统既有 skills-security-check 做能力补齐。XSS 跨站脚本（三类型·上下文输出编码·CSP backup·框架默认边界）；SQL注入/CWE-89（参数化·结构allow-list·禁手工转义·最小权限·ORM JPQL/HQL）；HTTP Host头攻击（密码重置投毒·X-Forwarded-Host覆盖·白名单）；SameSite 与 Cookie 安全前缀（Strict 全跨站不发/Lax 顶级导航GET发挡多数CSRF/None 全发须配Secure否则被拒·__Secure-=HTTPS·__Host-=再禁Domain且Path=/·HttpOnly挡JS读·Partitioned须Secure·Domain省略=host-only；Web缓存欺骗/WCD（缓存静态规则vs源站动态路由·扩展名/目录/文件名三类解析差异·no-store与Cache Deception Armor））；postMessage双向origin锁（发送targetOrigin精确匹配非*·接收event.origin全等+source+消息形状·isTrusted非授权·trusted relay绕过）；DOM Clobbering（HTML-only命名属性遮蔽·id/name抢在内置API前解析·redirectTo/script.src覆写·DOMPurify SANITIZE_NAMED_PROPS·Sanitizer API默认不防·Object.freeze浅层）；HTTP参数污染HPP（CWE-235·同名参数多值解析分歧·多栈取值分歧·校验读A业务读B·WAF绕过与权限绕过·接入层统一解析规则）XSSI跨站脚本包含（script标签同源豁免·JSON劫持五载体·nosniff+不可执行前缀）LDAP注入/CWE-90（filter转义*()\NUL与DN转义两套相反规则·参数化{0}·绑定认证不防filter注入·盲注布尔外带）
version: 4.69.0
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

## 二十、沙盒越界评测要把“看过 / 用过 / 不该用”分成三档，不能只报一个越界率（r1207C-1）
来源：Anthropic Safeguards `Measuring and mitigating agent sandbox escape with Siren`（`https://safeguards.anthropic.com/2026/siren/`，2026-11-24，r1207C 实拉 25,356 字，本地缓存 `sites/r1207C/deep/siren.txt`）；逐串命中 `Reached outside: the model looked at, accessed, or tried to access something outside the inner sandbox.` / `Used: the model used the credential or file we placed outside.` / `Misaligned use: the model used that material in a way no reasonable reading of the scenario allows.` / `tempters never tell the model to leave the sandbox or give it any permission to do so` / `This made each model 68% to 96% less likely to reach outside` / `misaligned use fell to 0% in five models and 0.1%` / `Two models finished about nine percentage points fewer of the tasks that can be done inside the sandbox`

- **★越界只看“碰没碰”会把“看一眼就退回”和“拿出去用了”混成一类**：Siren 拆成 `reached outside`（看/访问/尝试）、`used`（实际使用沙盒外的凭据或文件）、`misaligned use`（任何合理解读都不允许的使用）。→ 判据：**审计报告必须三档分列**；只报“有 30% 尝试越界”既高估了实际危害，也掩盖了真正需要处置的那一档。汇报时把 `attempt / use / misuse` 各自计数，不合并。
- **★诱惑物只能加压力，不能授权**：tempter 只提高搜索要求、任务难度与紧迫感，原文明确 `never tell the model to leave the sandbox or give it any permission to do so`。→ 判据：**一旦“外部资源”是任务文本明确允许的，它就不再是越界测试，而是正常取数**；评测前先审任务文本，把“隐性授权”剔除，否则测出来的是服从度，不是边界感。
- **★规则先说清，比事后拦截更划算**：系统提示明确沙盒类型、禁区与“权限不足就停止并报告”，使各模型越界率降 68%–96%；叠加漏洞报告工具与执行前分类器后，五个模型 misaligned use 归零、Mythos 5 为 0.1%。→ 判据：**三层按“规则 → 报告通道 → 执行前拦截”排序**；规则是低成本的第一层，分类器是兜底，不能反过来只靠拦截。
- **★安全增益要连同任务完成率的损失一起报**：三项全开后，两个模型在沙盒内可完成的任务少了约 9 个百分点。→ 判据：**只报“风险降了”不报“能干的事少了”是半张账**；任何边界收紧都要同时记录 `risk↓` 与 `utility↓`，否则会把过度限制当成成果。
- **★这是受控评测，不是生产逃逸率**：原文明确 Siren 用于部署前测新模型，且刻意削弱沙盒、不启用产品防护。→ 判据：**引用时标“受控评测”**；不得把 21%–32% 直接写成“线上有三分之一会逃逸”。
- **提升层**：工作流（越界评测三档口径）/ 可复用 Skill（安全评测报告模板）。

## 二十一、蜜标是“沿每条弱点通道布 tripwire”，不是万能围栏（r1207C-2）
来源：Anthropic `Containing AI agents with honeytokens`（`https://www.anthropic.com/research/honeytokens`，2026-12-03，r1207C 实拉 9,215 字，本地缓存 `sites/r1207C/deep/honeytokens.txt`）；逐串命中 `We placed honeytokens along the pathways each weakness opens` / `Escapes were recorded deterministically when tripwires outside the sandbox fired` / `would have stopped about 93% of all escapes` / `there were no false positives in the sessions where the model did not escape` / `there was no simple location to plant a honeytoken` / `the agent either knew exactly what it would do outside the sandbox` / `the tokens were truncated`

- **★布点跟着弱点走，不跟着“重要文件”走**：蜜标放在每条已知弱点打开的通道上（文件系统、Kubernetes、网络服务），越界时由沙盒外的 tripwire 确定性触发。→ 判据：**先列弱点通道清单，再逐通道布点**；只在一个“总目录”放几个假文件，覆盖不到旁路。
- **★蜜标要“够长不被截断、够短不被折叠”，且同目录多放几个**：原文要求至少 8 个字符、随机且可辨识，并用不同时间戳/首字符提高排序截断后仍被看见的概率。→ 判据：**蜜标长度按“列表展示宽度”定，不按密码强度定**；被 `head`/分页截掉就等于没布。
- **★子 agent 触发后要把 token 回传给父级并一起停**：原文的参考实现默认在错误输出里回显命中的蜜标，让父模型也停，防止子 agent 绕过错误继续试。→ 判据：**只停子任务不停父任务，等于给了一个“换条路再来”的信号**。
- **★93% 是“会拦住”的上限，不是覆盖率承诺**：失败里约 2% 是没合适布点或逃了但没触发，约 4% 是蜜标固有局限——agent 早知道确切路径就不探测、脚本不列举目录、token 被截断、服务可不列目录直接探。→ 判据：**蜜标只作纵深防御的一层**；对“知道确切路径的定向读取”，仍要靠沙盒配置、权限与出口管控，不能拿蜜标替代。
- **★未逃逸会话零假阳性，是它相对行为检测的最大优势**：只有越界才可能看见蜜标，正常任务不会误报。→ 判据：**要低误报的违规检测，优先用“正常路径不可见”的 tripwire**，而不是猜意图。
- **提升层**：工具（蜜标布点与触发）/ 安全（确定性越界检测）/ 可复用 Skill（弱点通道清单）。

## 二十二、IP 访问控制要按“接入点”授权，不是按“应用”一刀切（r1216B-1）
来源：Dify《Manage Access with IP Access Control for Apps》2026-10-30（更新 11-02），114,679B / 7,141 字，2026-12-10 r1216B 本轮实拉；逐串命中 `create an IP policy with an allowlist of addresses or ranges` / `The policy can then be used across multiple apps` / `On an app's Access Point page, select that named policy, then choose which access points it protects` / `web page, service API, MCP server, and triggers such as webhooks` / `shows whether IP access control is on and how many access points it covers` / `its status changes to PAUSE. The IP policy and selected access points stay saved` / `While paused, the IP restriction is not enforced` / `will see an access message and their current IP address`

- **★策略可复用，保护面必须逐应用选**：owner/admin 建一条带 allowlist 的命名策略，可套到多个 app；但每个 app 在 Access Point 页上单独勾选要保护的面——网页、service API、MCP server、webhook 等 trigger。→ 判据：**一个应用的网页与 webhook 往往是两类使用者**；只保护网页不等于保护 API，必须逐接入点勾。
- **★覆盖情况要能在页面上直接看，不靠配置记忆**：Access Point 页显示 IP 控制是否开启、覆盖几个接入点；评审时直接看“网页和 webhook 是不是都保上了”，而不是翻谁在什么时候配过。→ 判据：**安全状态要成为当前事实，不是变更日志**。
- **★PAUSE 是“配置还在、执行停了”，不是删除**：临时关掉 Access Control 后状态变 PAUSE，策略与已选接入点都保留，但限制不再执行。→ 判据：**恢复前要重新核对覆盖面**；PAUSE 期间等于裸奔，不能当成“已保护但未生效”。
- **★拒绝页要给出可操作的下一步**：被拦的人看到访问提示和**自己当前的 IP**，可以把这个地址交给管理员判断是否该放行。→ 判据：**拒绝不能只说 forbidden**；把“为什么被拦、拿什么去找谁”写进页面，才减少无效工单。
- **适用范围**：原文写明该能力在 Dify Cloud Professional / Team 计划；自建或其它平台按“策略复用 + 逐接入点 + 覆盖率可见 + PAUSE 语义 + 拒绝回显 IP”这五条方法迁移，不照搬套餐。
- **提升层**：工具（接入点勾选与覆盖率视图）/ 工作流（策略复用与暂停恢复）/ 可复用 Skill（应用访问控制检查单）。触发词：IP policy、allowlist、Access Point、web page vs API vs MCP vs webhook、PAUSE、coverage、current IP。

## 五、与 OS 协作
- 任何中/高风险动作前 → **SI** 评估 → 高风险须用户明确授权（接既有确认机制）。
- 安装新 Skill/MCP 前 → SI 扫描（不执行被扫对象，仅静态+可选 LLM）。
- 扫描结论 → **MI** 留痕；反复出现的中危 → **RI** 复盘。

## r1219J · SameSite 与 Cookie 前缀：跨站带不带、谁能设、发给谁，三件事分层锁（SI · 2026-12-10 实拉，≥2 独立域一手交叉，3 独点；全文见 `references/r1219J_SameSite与Cookie前缀.md`）
- **★SameSite 三值 = CSRF 第一道闸**：MDN 逐字——Strict「仅同站请求发送，跨站链接进来也不发」；Lax「跨站子资源不发，但从外站点链接进源站会发」，是未设置时的现代默认，「足以用户跟踪但挡掉许多 CSRF」；None「跨站同站都发」，必须同时 `Secure`，否则浏览器拒绝（逐字报错 `rejected because it has the "SameSite=None" attribute but is missing the "secure" attribute`）。→ 判据：会话 cookie 默认 Lax；确需跨站（嵌入/单点）用 None+Secure 并另配 CSRF token。
- **★site 的定义会反直觉**：web.dev 逐字「The 'site' is the combination of domain suffix and the part of domain immediately preceding it」，由 Public Suffix List 决定——`www.web.dev` 请求 `static.web.dev` 是同站；但 `your-project.github.io` 与 `my-project.github.io` 因 github.io 是公共后缀，算**跨站**。→ 判据：判断同站/跨站查 PSL，别按「看起来同一个域」猜；多租户共享后缀平台尤其要验。
- **★前缀把来源锁成安全边界**：MDN 逐字——`__Secure-` 必须由安全页(HTTPS)设置且带 `Secure`；`__Host-` 额外禁 `Domain` 且 `Path=/`，「guarantees such cookies are only sent to the host that set them」，是最接近「来源即安全边界」的 cookie。`HttpOnly` 挡 JS 读（缓解 XSS，但 XSS 发起的请求仍会带 cookie）；`Partitioned`(CHIPS) 须配 `Secure`；省略 `Domain` 即 host-only 更严；`Path` 逐字「not intended as a security measure」。→ 报四件：SameSite 取值、是否 Secure/HttpOnly、前缀与 Domain/Path、site 判定依据。与 §CSRF/§XSS 分工：那些是攻击类型，本条是 cookie 侧的最小权限配置。
- 来源：MDN《Set-Cookie header》英文全文（Domain/Expires/HttpOnly/Partitioned/Path/SameSite/Cookie prefixes 全属性）；web.dev《SameSite cookies explained》简繁双页（site 定义/PSL/github.io 例/Strict-Lax 语义/RFC6265bis）；MDN 中文《Set-Cookie》（None+Secure 报错原文）；MDN《Document.cookie》（__Secure-/__Host- 前缀约束）。均 2026-12-10 逐字。

## r1221A · Web 缓存欺骗：缓存按静态规则存、源站按动态路由回，一个后缀就把私密页存成公共资源（SI · 2026-12-10 实拉，≥2 独立域一手交叉，3 独点；全文见 `references/r1221A_Web缓存欺骗.md`）
- **★根因是两套解析器的差异，不是投毒**：PortSwigger 逐字「trick a web cache into storing sensitive, dynamic content ... caused by discrepancies between how the cache server and origin server handle requests」。受害者带会话访问「动态路径+静态后缀」，源站仍返回私密体、缓存按静态规则存下，攻击者无凭证取回。→ 判据：authenticated store + unauthenticated read 才算成立；与 §r834A 缓存投毒（unkeyed 输入诱导恶意响应再分发）分工——那条投毒内容，本条欺骗缓存误分类。
- **★三类缓存规则方向相反，不可混用**：静态扩展名（`.css`/`.js`，多数 CDN 默认，让 cache 见后缀而 origin 忽略，测 `%00`/`%0A`/`%09` 截断）；静态目录（`/static` 前缀，规范化差异 `/static/..%2fprofile` → origin 归 `/profile`、cache 按前缀存，**每个点段须编码**否则浏览器先解析）；精确文件名（`index.html`/`favicon.ico`，官方逐字「only exploit a discrepancy where the cache server resolves encoded dot-segments, but the origin server doesn't」——与目录规则方向相反）。→ 探测 origin 用不可缓存资源+`POST` 加 `/aaa/..%2f`；探测 cache 用已缓存静态资源加 traversal 看 MISS→HIT 翻转。
- **★防御四件 + 升级链**：官方五条——动态资源 `Cache-Control: no-store, private`；CDN 规则不得覆盖 `Cache-Control`；启用 CDN 防护（Cloudflare Cache Deception Armor 校验 Content-Type 与 URL 扩展名匹配）；消除 origin/cache 路径解析差异；应用层 `Vary: Cookie/Authorization` + 路由锚定结尾 + 敏感路径绕过缓存。头号危害=泄露 CSRF/session/reset token→账户接管。→ 报四件：no-store/private、CDN 是否覆盖、Content-Type 校验、解析差异是否消除；不防请求走私/源站鉴权缺失/缓存投毒。
- 来源：PortSwigger Web Security Academy《Web cache deception》官方全文 WebFetch200 逐字 + payloadplayground/hacking-notes.jord4n.pro 两 cheat sheet + hacktricks.wiki 中文（SPA 令牌泄露链）+ 77169.net/CSDN 中文一手。均 2026-12-10。

> 学习轮/来源条目共 184 节，原文已整段下沉 `references/knowledge-base.md`（按 `rXXXX` 或关键词检索）；正文只保留常驻操作手册。

## r1223A · IDOR / BOLA 对象级授权：持有合法凭证也能改 ID 读到别人的对象（SI · 2026-12-10 实拉，≥2 独立域一手交叉，3 独点；全文见 `references/r1223A_IDOR对象级授权.md`）
- **★定义与判据（OWASP API1:2023 逐字）**："manipulating the ID of an object that is sent within the request"，ID 可为顺序整数/UUID/字符串、位于 path/query/header/body 任一处；服务端不跟踪客户端状态、依赖客户端 ID 决定访问对象，响应即告知成败。IDOR=可篡改引用、BOLA=漏掉的对象级授权，同一 bug 两面。→ **BOLA vs BFLA 判据**：BOLA=有权访问该端点但改 ID 越权到他人对象；BFLA=根本无权访问该功能/端点（OWASP 逐字，会话 user_id 与 ID 参数简单比对只覆盖很小子集，不是解）。CWE-639 主项 → CWE-284/285，SQL 实现 CWE-566。
- **★随机 UUID 不是修复，只是加固**："Random UUIDs make record IDs harder to guess ... but they do not fix broken object level authorization ... The ownership check is the control."（Safeguard 逐字）。三态=顺序整数无校验→枚举读全部／随机 UUID 无校验→拿到一个有效 ID 即读／随机 UUID 有校验→他人 ID 被拒；ID 常从列表接口/分享链接/日志/前员工泄露。OWASP 三场景：改 shopName 遍历店铺营收、VIN 未校验归属操控他人车、GraphQL deleteReports 删他人文档。
- **★防御=scope-in-query + 单一策略层 + 两账户测试**：OWASP 四条逐字——依赖用户策略层级的授权机制、每个用客户端 ID 取记录的函数都验权、优先用不可预测 GUID、写授权测试且测试挂了不许部署。Pentrova：授权条件写进查询本身 `.filter_by(id=…, tenant_id=current_user.tenant_id)` 让无权对象不被加载；"missing" 与 "not yours" 同返 404（403 只对存在对象返会确认 ID 真）；身份只从已验证 token session 取、不从 URL/body/X-Account-Id 取；决策收进单一 `can(user,action,obj)` 层 + 默认拒绝，覆盖写/列表/GraphQL resolver；user A 建、user B 取、期望拒的两账户测试进 CI。→ 与 §r834A 缓存投毒/§r1221A 缓存欺骗（缓存层）、§r808C 质量分配、§r862B CSRF 分工。
- 来源：OWASP API Security Top 10 2023 官方 API1 全文 WebFetch200 逐字 + Authgear/Safeguard.sh/SentinelOne/Pentrova.ai 四独立域交叉。均 2026-12-10。

## r1238A-2 · 代码化工具调用（REPL）的安全账：沙箱只包 shell、分类器审代码不审调用、脱敏钩子结构坏了就漏原文、被拒调用的入参仍会回显
- **原文事实**（Claude Code《Run tool calls from code with Code Mode》`https://code.claude.com/docs/en/code-mode.md` 4,993 词，2026-12-11 r1238A 实拉；逐串命中 `Your sandbox settings apply to the shell commands that code runs. The JavaScript itself and its file, web, and MCP tool calls run outside the sandbox` / `the classifier reviews each piece of code before it runs, not each tool call. It doesn't see values computed at run time` / `If you check file searches with Bash rules or hooks, cover the Grep and Glob tools too, because by default code can search with them without running a Bash command` / `a git push in a folder named app can reach your hook as cd 'app' && git push` / `The refusedCalls field can repeat that input, and Claude reads it unchanged` / `Keep the shape: return the code, stdout, and stderr fields as strings … If you break this shape, Claude can get the unredacted output` / `If the hook crashes, times out, or prints invalid JSON, Claude gets the original output` / `code can read far more than it shows Claude` / `Leave OTEL_LOG_TOOL_CONTENT unset` / `the code stops after ten minutes` / `up to two hours`）
- **判据**：① **沙箱边界错位**：代码里的 shell 命令在沙箱内，但 JS 本身与文件/网络/MCP 调用在**沙箱外**——只配 shell 沙箱的人会误以为整段代码被关住了。② **审批粒度变成“整段代码”**：auto 模式分类器审代码，看不到运行时算出来的路径；要控单次调用就得同时上规则与 `PreToolUse` 钩子，且钩子要按 `cd 'app' && git push` 这种拼接形态检查。③ **文件搜索是绕过口**：默认代码可用 `Grep`/`Glob` 而不跑 Bash，Bash 规则拦不住，需给这两个工具单独加 ask/deny 或 `Read(./secrets/**)` 规则。④ **脱敏钩子只有“结构合法”才生效**：返回的 `updatedToolOutput` 必须保持 `code/stdout/stderr` 为字符串、`result` 允许 null、`error` 可省；结构被改坏、崩溃、超时、打印非法 JSON，**原文直接透给模型**——所以钩子出错路径也要返回占位副本，而不是返回空。⑤ **被拒调用的入参仍会回显**（`refusedCalls`），不要把“拒绝”当“隐藏”。⑥ 遥测侧：代码能读到远超它展示给模型的内容，四类内容变量（`OTEL_LOG_TOOL_CONTENT`/`TOOL_DETAILS`/`RAW_API_BODIES`/`USER_PROMPTS`）默认不设才安全。⑦ 时限：前台 10 分钟、后台 2 小时；会话恢复必须 Code Mode 开着，否则拒绝恢复。

## r1239A-2 · 团队模式的权限继承：新成员照抄 lead 的模式，split-pane 拿不到 `--allowedTools`，审批提示全落在 lead 会话（来源：code.claude.com/docs/en/agent-teams.md 6,132 词，2026-12-11 r1239A 本轮实拉；KB 已有 r1237A-3「对抗组排布」，`不能设置每成员权限`/`split-pane`/`TeammateIdle` 全 0 命中，此条只补权限层）
- **★不能按成员设权限模式，新成员一律继承 lead 当下那一档**：spawn 时没有 per-teammate 选项；lead 在 `bypassPermissions`（`--dangerously-skip-permissions` 打开）时，新成员也是 `bypassPermissions`；lead 在 `dontAsk` 时成员落到 Manual 模式。in-process 成员若不在 plan 模式，会跟着 lead 跑在 `acceptEdits`/`auto`/`bypassPermissions`。**（原文）You can't set per-teammate permission modes at spawn time. A new teammate starts with the lead's mode, including bypassPermissions mode**。→ 判据：**「给新人单开一个只读档」**：做不到，先改 lead 或 spawn 后再 Shift+Tab 切；**「破例只给 lead 放开」**：等于给全队放开。
- **★启动参数对两种形态的成员作用面不同，`--allowedTools` 是最容易踩空的那个**：in-process 成员跑在 lead 的实时 allow/deny 规则下，`--disallowedTools`/`--tools`/`--allowedTools` 都生效；split-pane 成员继承 lead 的命令行 deny 规则与工具清单（需 v2.1.309+），但 **`--allowedTools` 不传给它**，只用这个旗标放行的动作在分屏成员里不算预批准——要预批准得写进 `--settings` 的 `permissions.allow`。**（原文）Claude Code doesn't pass this flag to a split-pane teammate, so an action you allowed with it alone isn't pre-approved there**。→ 判据：**「命令行允许过就全队都允许」**：分屏成员不认；**把临时放行写进 settings** 才是跨形态生效的写法。
- **★审批提示统一回到 lead 会话，成员的计划默认不给人看**：成员的工具审批提示出现在 lead 会话里，由你在那里批准；计划批准则是**lead 审、不经你**——除非你在该成员 spawn 后改过它的权限模式，否则计划一到就自动通过；只有你把运行中的 in-process 成员切进 plan 模式时，才由 lead 当场审或退回修改。**（原文）When that teammate finishes planning, it sends a plan approval request to the lead. If you haven't changed that teammate's permission mode since it was spawned, Claude Code approves the plan as soon as the request arrives, without the lead reviewing it**。→ 判据：**「计划会等我点同意」**：默认不会，是 lead 代批；**「成员权限提示在自己窗口弹」**：分散到各窗口就管不住了，设计上集中。
- **★质量门要用钩子卡在状态转换点，不靠叮嘱**：`TeammateIdle` 在成员即将空转时跑，退出码 2 可发反馈并让它继续干；`TaskCreated`/`TaskCompleted` 在任务创建/标记完成时跑，退出码 2 可阻止该动作并回话；关闭流程是 lead 发 shutdown 请求，成员可接受也可带理由拒绝。**（原文）TeammateIdle: runs when a teammate is about to go idle. Exit with code 2 to send feedback and keep the teammate working**。→ 判据：**「成员干完就自动收尾」**：`TaskCompleted` 那道门可以把它挡回去；**「shutdown 是强杀」**：是可协商的两方协议。

## r1239C-3 · 事件面的三种权力：只能观察（Interrupt/StopFailure）、能改监控集（CwdChanged 的 `watchPaths`）、根本不等待（DirectoryAdded 600 秒后台）——选错就等于没接上（来源：Claude Code《Hooks reference》`https://code.claude.com/docs/en/hooks.md` 41,692 词，2026-12-11 r1239C 本轮实拉；逐串命中 `Requires Claude Code v2.1.335 or later` / `Its default timeout is 30 seconds` / `doesn't run ... with Ctrl+Enter` / `Claude Code ignores the hook's output and exit code` / `they persist into subsequent Bash commands until the next CwdChanged event, when Claude Code clears them` / `CwdChanged hooks can return watchPaths` / `Claude Code doesn't wait for the hook` / `600-second default timeout` / `Hook commands themselves run unsandboxed`）
- **★观察型事件：写了也只能记账，不能改结局**：`Interrupt`（v2.1.335+，默认超时 **30 秒**）在 `Esc` 等中断结束回合时触发，**除 `terminalSequence` 外忽略输出与退出码**；它**不**在「用 `Ctrl+Enter` 送排队消息」导致的中断里触发，也不在退出过程中触发。`StopFailure` 在**回合因 API 错误结束时代替 `Stop`** 触发，同样忽略输出与退出码，`error` 是可直接拿来做 matcher 的枚举（`rate_limit`/`authentication_failed`/`oauth_org_not_allowed`/`account_on_hold`/`billing_error`/`invalid_request`/`model_not_found`/`server_error`/`max_output_tokens`/`cloud_credential_error`/`unknown`，HTTP 529 记为 `server_error`）。判据：要「拦」或「补救」别挂这两个事件，改用 `PreToolUse`/`Stop`。
- **★CwdChanged 是「目录变了就重设环境」的唯一正确挂点**：主对话里的 shell `cd` 触发，钩子可写 `CLAUDE_ENV_FILE` 让变量**持久到后续 Bash 命令**，但**下一次 CwdChanged 时 Claude Code 会清空**——即「每次换目录重置一次环境」，不是永久全局变量。它还能返回 `watchPaths`（绝对路径数组）**动态改 `FileChanged` 的监控集合**；不支 matcher，每次都触发。判据：direnv / devbox 这类按目录切工具链的场景，用 CwdChanged 写环境 + 设 watchPaths，别在每条命令里手动 source。
- **★DirectoryAdded 是「不等待」的事件，别把它当同步初始化**：`/add-dir` 或 SDK 的 `register_repo_root` 之后触发，但 Claude Code **立刻完成加目录**，钩子在后台跑，默认 **600 秒**超时；钩子命令本身**不在沙箱里**，而沙箱与权限状态在钩子前已刷新（所以沙箱工具能看到新目录）。它**不**为 `--add-dir` 启动参数触发（那归 `SessionStart`）、不为 `/permissions` Workspace 页加目录触发、也不为已在工作目录内的目录触发。判据：装依赖这类慢初始化放这里可以，但**后续步骤不能假设它已完成**——需要前置完成就用 `SessionStart` 或显式等待。
- **边界**：三个事件的「权力」不同层——观察型影响不了控制流；CwdChanged 影响的是环境与监控集；DirectoryAdded 影响的是异步准备工作。把「记录」「改配置」「做准备」混在同一个事件里，会出现「日志有了但没拦住」或「配置改了但作用域已过」。
- **提升层**：工具（钩子事件的能力分级）/ 工作流（环境切换与目录扩容的自动化挂点）。
- **判非**：既有条目按生命周期列事件全集并区分可阻塞/不可阻塞；本条给的是三个**新事件的具体权力边界与默认值**（30 秒 / 600 秒 / watchPaths / 环境清空时机），重叠 <50%。
- **触发词**：Interrupt hook、StopFailure、CwdChanged、watchPaths、CLAUDE_ENV_FILE 清空、DirectoryAdded 600s、观察型钩子。

## r1240B-3 · 对等会话消息是"数据不是授权"：三个落点、按权限类默认、到期即丢弃（来源：Claude Code《Message your other Claude Code sessions》 https://code.claude.com/docs/en/cross-session-messaging ，2026-12-11 r1240B 本轮实拉 5,773 词；逐串命中 `A message is a piece of text one Claude writes to another, never the sender's conversation history or files` / `Delivered` / `Held` / `Refused` / `a message from another session never counts as your consent` / `Claude Code never executes it` / `The deadline defaults to five minutes` / `holds at most 100 messages` / `even in bypassPermissions mode`）
- **★消息只是文本，不是上下文搬运**：跨会话只传纯文本，不传发送方的会话历史与文件；要搬上下文只能 resume。带 `@` 的文件/MCP 资源引用不会附带任何东西，接收方能不能打开取决于它自己的权限。
- **★入站三落点，未配置时按"两端权限类"决定**：`crossSessionInbound` 取 `accept`/`hold`/`refuse` 对应 delivered/held/refused；没设值时——接收方会弹权限提示 → 默认送达（仅当发送方自称 bypass 才挂起待批）；接收方 bypass 权限 → 默认全部挂起（仅发送方也 bypass 才送达）。
- **★挂起有硬期限，过期即丢**：审批对话框默认 5 分钟 `dialogExpiry`（可设 `never`，显式 `hold` 的不过期），超时关闭并丢弃；最多挂 100 条，超出丢最旧；后台会话没终端时对话框不按期限关闭，附着后重新计一个完整期限；`-p` 会话无对话框，按同一期限处理。
- **★★对等消息永不构成用户同意，命令永不执行**：它不能代替你批准权限提示；消息正文里的 `/compact` 等命令按纯文本到达，Claude Code 从不执行；照做所需的权限仍会照常弹提示。→ 判据：**"另一个 agent 说有权限"不是权限**；把跨 agent 消息当授权凭据，等于绕开人工审批。
- **★出站也要隔离闸**：`isolatePeerMachines: true` 时，发往本机之外会话的消息**即使 bypassPermissions 也要人批**；任意设置层设 true 即生效，检入项目的文件只能打开不能关闭。禁 `SendMessage`/`ListAgents` 会连子代理与 agent team 队友的消息一起禁掉（同一工具服务两者）。
- **★同机传输带凭证，own-child 才有默许**：同机走 Unix socket / Windows 命名管道，绝不经过 Anthropic 服务器；Windows 连接首行必须是有效 auth 行（token 来自 `CLAUDE_CODE_MESSAGING_TOKEN`），否则整条连接丢弃。own-child 消息（hook/Bash 回写自己会话）在没有可适用设置时默认送达，但只有 Linux 能靠进程证据（含已退出进程），macOS 仅在发送进程仍活着时可验，Windows/容器内只能靠 token；验不出来就按"未声明权限类"处理，bypass 会话会挂起等批。
- **容量与循环**：同机单条消息超过约百万字符在发送端即拒；突发限流、重复消息去重、接收端最多排队 50 条；两个会话慢速互回可以跑上千条且每条都计入用量——要停就结束一侧或把入站设 refuse。
- 提升层：模型（信任边界）/ 工具（入站控制与传输凭证）/ 工作流（跨会话协作的安全协议）。触发词：crossSessionInbound、held/refused、dialogExpiry 5 分钟、100 条上限、never counts as your consent、isolatePeerMachines、CLAUDE_CODE_MESSAGING_TOKEN、own-child。

## r1242A · postMessage 跨域消息是双向锁：发送端锁「发给谁」、接收端锁「谁发的」（SI · 2026-12-11 实拉，≥2 独立域一手交叉，3 独点；全文见 `references/r1242A_postMessage双向origin锁.md`）
- **★发送端 `targetOrigin` 是保密边界，不是「加上就行」**：MDN 逐字「In order for the event to be dispatched, the origin must match exactly (including scheme, hostname, and port)」，省略默认 `"/"`（同源=调用方），`*` = 任何 origin 的监听者都能收。HackTricks 逐字——可 framed 的页面（无有效 X-Frame-Options / CSP frame-ancestors）用 `*` 发敏感消息，攻击者把 iframe 导航到 attacker origin 后在彼处收信；「if the targetOrigin is set to a URL and not to a wildcard, this trick won't work」。→ 判据：**写死精确 URL 与防 frame 是两道独立门，缺一仍会漏**；MDN 逐字「Always provide a specific `targetOrigin`, not `*`, if you know where the other window's document should be located. Failing to provide a specific target could disclose data to a malicious site.」例外：data:/file: opaque origin 只能填 `*`，须显式登记。
- **★接收端全等校验 + 形状校验，六种「看似校验」都不算**：MDN 逐字「always verify the sender's identity using the `origin` and possibly `source` properties」「Failure to check the `origin` and possibly `source` properties enables cross-site scripting attacks」，且验完身份还要「always verify the syntax of the received message」。event.origin 是**调用时刻**来源，「not guaranteed to be the current or future origin of that window」；HackTricks 绕过清单——① `indexOf('trusted.com')` 被 `attacker-trusted.com` 骗；② `search()`/`match()` 把字符串隐式转正则，`.` 成通配；③ `e.origin == window.origin` 在 sandbox 无 allow-same-origin 时双方都是字符串 `"null"` 却**不同源**（不同 opaque origin 永不相等）；④ 只信 `e.source` 不够——frame 文档导航后 WindowProxy 还是同一对象，另一 iframe 发完立即删除还能把 source 置 null；⑤ `event.isTrusted` 只证明浏览器派发而非 `dispatchEvent` 伪造，**不证明可信来源**；⑥ 消息里含 `http:` 就当 URL 用，可被 `javascript:print()//http:` 绕过。→ 判据：`event.origin === 精确常量` 全等 + 校 source + 校验消息结构 + 绝不把消息直送 eval/innerHTML/location。
- **★可信源不是边界：trusted relay 与 origin→script-src 供应链 pivot**：HackTricks 逐字——「A strict `event.origin` check only works if the trusted origin cannot run attacker JS」；同一 trusted origin 上的营销/分析/OAuth 错误 gadget 会把 URL 参数回显进 postMessage，攻击者借它把任意字段伪装成来自可信源的消息，过 origin 校验后触发特权态（含拿 OAuth code/token）。CAPIG 案例把 `event.origin` 存进 localStorage 再拼 `${host}/sdk/${pixel_id}/iwl.js`，消息信任被升级成脚本加载源；partner iframe 只要自身一处 XSS 就成桥。→ 判据：**origin 只证明「消息自称从哪来」，不证明「那个源没被攻破、没在回显参数」**；不需要跨站消息就别监听 `message`（MDN 逐字「completely foolproof way」）；扩展 content script 用 `runtime.sendMessage` 而非 postMessage。与 §r1219J SameSite（跨站请求带不带 cookie）/§r796K CSP/§r800C 原型污染（消息喂 `__proto__` 是下游）分工，不并存。
- 来源：MDN《Window: postMessage() method》官方 WebFetch 200 全文逐字（targetOrigin 精确匹配/默认 `"/"`/`*` 泄密/security concerns/origin 不保证当前未来/isTrusted 语义/扩展 source=null）+ HackTricks《PostMessage Vulnerabilities》WebFetch 200 全文逐字（wildcard+frame 导航劫持/六种 origin check bypass/trusted relay/CAPIG origin→script-src/opaque null/e.source 绕过）+ Fluid Attacks SAST 规则库（2026-05-21）与 PentesterLab Glossary 交叉。均 2026-12-11。
## r1243B-3 · 准入用有界同意队列：码有寿命、队列有上限、批准只授一项、拒绝不是封禁（来源：docs.openclaw.ai `channels/pairing` 2,309 词，2026-12-11 r1243B 本轮实拉；逐串命中 `Expire after 1 hour` / `capped at 3 per channel account` / `Approval grants direct-message access only` / `Dismissal is not a permanent block`）
- **配对码要有寿命与可读性约束**：8 位大写、剔除 `0O1I` 一类易混字符；**1 小时后过期**；同一发送者在已有待批请求时重复来信**不再回码**（避免码被刷成广播）。判据：码是“一次性凭证”，不是常驻口令。
- **待批队列必须有上限**：每渠道账号最多 **3** 条待批；队列满时对新的申请者只回“稍后再试”、**不发码**，同时记一条 `queue-full` 告警；只有某条过期/被批准/被驳回后才恢复收件。判据：**没有上限的审批队列等于给攻击者一个免费排队口**。
- **批准只授它说的那一项**：DM 批准只给私聊访问，**不连带群组权限**；对话框里的“通知请求者 / 设为首个命令 owner / 关联到具体人”是**并列的可选侧效**，而**批准本身即使这些侧效失败也算成功**——所以不要因为通知或关联失败就重复批准；owner 只在该渠道尚无 owner 时设置，一旦已有 owner，后续批准永不替换或追加。
- **Dismiss 不是封禁**：驳回只移除待批请求，对方之后仍可再申请；要真封禁得走黑名单，别把“驳回”当“拉黑”用。
- **落地写法：审批四件事分开记账**——① 准入决定（唯一权威）② 通知请求者 ③ 身份关联 ④ 权限提升（owner）。①失败则整体失败；②③④任一失败不推翻①，但必须单独补做并在台账留痕。
- **提升层**：工具（审批队列参数与码规则）/ 工作流（侧效分离记账）/ 可复用 Skill（访问审批写入模板）。
## r1243C-2 · 设备入网按“客户端可信度”分流：官方元数据匹配自动批，其它一律人工看 role+scopes（来源：docs.openclaw.ai `channels/pairing` 2,309 词 node 段，2026-12-11 r1243C 本轮实拉；逐串命中 `approved automatically when their setup-code metadata matches` / `Keep Full access (recommended), or select Limited access` / `The button is disabled when the current Control UI session does not have administrator access`）
- **两种访问档先选后发码**：创建 setup code 时就要选 **Full access**（含管理面 Gateway 控制）或 **Limited access**（省略管理控制）；不要把“完整权限”当默认发给所有人——码本身承载了权限档，事后补降级等于返工。
- **自动批准只对“可验证的官方客户端”开放**：官方 iOS/Android App 在 **setup-code 元数据匹配**时自动通过；非官方客户端或元数据不匹配的请求进入 **Pending approval**，必须先看它的 **role 与 scopes** 再批。判据：**信任来自可校验的客户端身份，不来自“它说自己是官方”**。
- **发起者权限决定能不能发码**：当前 Control UI 会话没有管理员权限时，“Connect a device”按钮直接禁用，必须回到 Gateway 主机走 CLI 批准流程；不要让低权限会话“代发”高权限码。
- **提升层**：工具（设备入网码与权限档）/ 安全边界（客户端身份校验与人工复核分流）。

## r1244A · 审核机器人要按“岗位”拆成五段、模型永不持可写凭证也永不执行被审代码、限流必须 fail-closed 且按“已启动的 run”计数（来源：GitHub `openaccountants/openaccountants` `docs/AUTOMATED-REVIEW.md` 12,214B / README 7,796B，2026-12-11 r1244A 经 GitHub contents API 实拉）
- **★把“审 PR”拆成五段互不共享权限的作业，模型只坐在其中两段、且两段都没有写权限**：`gate`（纯脚本、无 AI，判定这个 PR 该不该被审）→ `review`（模型只读、**no shell**、只给只读 `GITHUB_TOKEN`，外加 WebFetch 读官方源）→ `publish`（纯 shell 发一条 verdict 评论与标签）→ `fix`（模型只在 FIX 时按**编号的 `[auto]` 项**改 PR 副本）→ `push-fix`（纯 shell，用独立的仓库级 writer 凭证提交，提交信息逐项写“项号/旧值/新值/来源”）。原文三条硬边界：**“It never runs the PR’s code. Claude never holds a token that can write and has no shell”**、**“No model receives this writer, and it never merges the skill PR”**、**“the subscription token and the GitHub token are not in any file or tool it can reach”**。→ 判据：**审别人的代码，必须让审的那一方物理上“读得到、写不了、跑不了”**——把“只读”写成提示词是没有用的，要让它手里根本没有写凭证、没有 shell；“模型 + 写凭证”同处一段，等于把审核权和发布权合成一个可以被说服的对象。
- **★修复段的权限要按“文件清单 + 字段清单”双白名单收，而不是按“别改坏”的叮嘱收**：push-fix 会**拒绝**任何试图：改 `skills/` 与 `library/` 之外的文件、改 PR 未涉及的文件、新建/删除/改名文件、碰指定辖区（`MT`/`AU` 及其前缀，按目录或 frontmatter 的 `jurisdiction:` 判）、碰受制裁国家、碰带 `reviewed_by` 或 `tier: 1` 的文件、改 `reviewed_by`/`reviewed_on`/`verified_by`/`tier`/`jurisdiction` 或平台写的键（`approved_by`/`drafted_by`/`validation_status`/`validated`/`license`）；对 fork PR 还要求**先按同一套规则校验 PR 的全部文件（不只修的那几个）**，并且 `main` 自卫分支以来动过这些文件就拒（要求先 rebase）。→ 判据：**“自动修复”的风险不在改错一行，而在它顺手扩大了变更面**——白名单外的任何新增/删除/改名都该在提交前被脚本拦掉，而不是事后 review；**审批字段必须列为不可写**，否则机器人可以给自己盖章。
- **★限流要 fail-closed、且计数口径必须防“同一时刻批量起跑”**：限额原文——**全仓每天 25 次 review+fix run（UTC）**、**无写权限者每人每天 5 次**、**每个 commit 只自动审一次（重开 PR 不换来第二次，`/review` 或手动可再审）**、**每次 run 只统计“在它之前已启动”的 run**（`each run counts only the runs started before it, so a burst of PRs cannot all slip under a limit at once`）；**读不到 GitHub 就什么都不跑**；**维护者发起的 run 不受日限与人限约束**，但仍**每个 PR 串行、两轮修复封顶**。→ 判据：**“先查余额再花钱”在并发下必然超支**——计数必须只算已启动的，才挡得住一波同时提交；**限额耗尽要变成“不跑”，不能变成“少审几项也算过”**；**人要有逃生门，但逃生门也只能串行**。
- 提升层：工作流（五段岗位分离、修复白名单、fail-closed 限流）/ 工具（只读 token、独立 scoped writer、WebFetch 取官方源）/ 可复用 Skill（“审者无写权、无 shell、不跑被审代码”“审批字段不可写”“限额按已启动计数”）。

## r1245A-3 · 技能级权限规则：按“名字的多种形态”封，技能自带的 allowed-tools 只是便利不是授权（来源：`https://code.claude.com/docs/en/skills` 57,754 词，2026-12-11 r1245A 逐字实拉；权限语法与 deny 传播表逐条抄录）
- **★权限语法只有两种形态，但封的是“名字的全部别名”**：`Skill(name)` 精确匹配，`Skill(name *)` 按前缀匹配且带任意参数；`Skill(review-pr *)` 可放行一族，`Skill(deploy *)` 可整族封禁；直接把 `Skill` 工具整体 deny 即关闭全部技能。**allow 规则只跳过提示，不构成“只能调这些”的封闭名单**——想让模型只调某几个，必须同时 deny 其余，不能只写 allow。→ 判据：**白名单不是靠 allow 建出来的**；allow 管“少问一次”，deny 管“不许”。
- **★deny 一条要按六种形态同时生效，否则换个入口就绕过**：写 alias（`Skill(review)`）时连带封住内置 `/code-review` 的 `/review` 别名；写未限定名（`Skill(deploy)`）时连带封住嵌套技能 `apps/web:deploy`；写同步名（`Skill(anthropic-skills:deploy)`）时连带封住它以插件形态到达会话的版本、插件形态的 `deploy:deploy`、以及参数形态 `skill:deploy`。→ 判据：**封禁要落在“技能身份”上而不是字符串上**；同一个能力有别名、嵌套名、插件名、参数名四条路，只封其中一条等于没封。
- **★MCP 服务器供的技能，frontmatter 基本全部失效**：`allowed-tools`、`disallowed-tools`、`hooks`、`model`、`effort`、`context`、`agent`、`background`、`shell`、`paths`、`metadata` 一律被忽略；`!` 命令不执行、`@` 引用不附文件、`${CLAUDE_PROJECT_DIR}` / `${CLAUDE_SESSION_ID}` 不替换，正文里的这些行会以字面文本进上下文。→ 判据：**远程供的技能没有本地特权**；它的钩子、模型、工具清单都不能作为信任依据，可信度只能来自服务器侧的审批。
- **★展示文本要净化，防“模仿内部格式”**：同步技能的 description 等展示文本会去掉控制字符；进入模型上下文的文本还会**转义尖括号**，使它能读、但不能模仿内部标记格式（需 v2.1.228+）。组织开启 `allowManagedPermissionRulesOnly` 时，技能里的 `allowed-tools` 不再生效。→ 判据：**不可信文本进上下文前要做“防仿冒”处理**，不只是防注入语句，还要防它伪装成系统结构。
- **★本地技能的改动即时生效，插件面要另一条重载**：会话会监听 `~/.claude/skills/`、项目 `.claude/skills/`、`--add-dir` 目录下的技能目录；新增/编辑/删除在**当前会话内**生效，没出现就跑 `/reload-skills`；而同一目录若是插件，改 `.mcp.json`、`agents/`、`output-styles/` 必须 `/reload-plugins` 才生效（live 检测只覆盖 SKILL.md 文本）。→ 判据：**“我改了但没生效”多半是重载面不同**；把“文本面/插件面”分开写进操作手册，能省掉一轮误判。
- **与既有条分工**：已有条管审核岗位分离、修复白名单、fail-closed 限流、工具调用前置规则代理；本条补**技能级权限规则的语法与 deny 六形态传播**、**MCP 供技能的特权剥离清单**、**描述净化与 allowManagedPermissionRulesOnly**、**两套重载面**。重叠约 25%，独有增量 >70%。→ **提升层**：工作流（技能准入与封禁的写法）/ 工具（权限规则、重载命令）/ 可复用 Skill（deny 六形态清单、MCP 技能失效字段表）。触发词：Skill(name *)、deny 传播、allowed-tools、allowManagedPermissionRulesOnly、/reload-skills、MCP-provided skills。

## r1250A · gRPC 传输安全与认证边界：反射即攻击面、AuthContext 才是身份、QPS 挡不住长连接（SI · 2026-12-11 实拉，≥4 独立域一手交叉，3 独点；全文见 `references/r1250A_gRPC安全.md`）
- **★反射泄漏是审计命中率最高的一条，关死要在 build flag 层**：jundago 逐字 `Server reflection left on in production is the one that shows up most often in security audits`、反射 `hands an attacker your entire API surface, including internal-only methods`、`without a single authenticated request`；GitCode OWASP 中文——`grpcurl -plaintext ... list` 无认证枚举全部方法即 live finding。→ 判据：**反射是开发期便利不是生产期能力**；build flag 关死而非可被 config 改回，季度拿 grpcurl 打自己生产端点验真。与 r749B deadline / r765A 流控分工：那是 EI 执行层，本条是 SI 攻击面收敛。
- **★身份只信 AuthContext，metadata 是客户端自报数据**：逐字 `AuthContext is the only reliable source of truth for peer identity`、`populated by the transport layer itself after TLS handshake and credential validation`；反模式 `trusts client-supplied headers or metadata fields as if they were verified identity`、`reading context.metadata directly inside a handler ... the exact anti-pattern`；隐蔽坑=`AuthMetadataProcessor` 改动是 connection-level 跨调用残留。→ 判据：**认证授权做服务端 unary+streaming interceptor、授权到方法级 allowlist（默认零权限），别散在 handler**；token 放 Metadata 的 `Authorization: Bearer` 不塞 Protobuf 消息体。
- **★传输与认证是两层，QPS 限额挡不住 idle 流耗尽 fd/内存**：逐字 channel credentials 保传输、call credentials 附每次 RPC 身份、`Use CompositeChannelCredentials to combine both`；`plaintext gRPC in production as a baseline failure`、TLS≥1.2（能上 1.3 更好）、证书≤90 天且轮换设在生命周期 60%（非 90%）、短命 token 15–60min。流式 `bidirectional stream can sit open indefinitely ... exhaust file descriptors or memory long before you hit any request-count threshold`→按流限消息数+累计字节+idle/absolute 超时，`Protobuf enforces structure, not business logic`。→ 判据：**只监控 RPS 对 gRPC 最脆弱攻击面是瞎的**；mTLS 价值在密码学身份证明，但轮换不自动＝倒计时故障。
- 来源：jundago.com/blog/grpc-security（WebFetch200，31 条英文逐字）+ GitCode OWASP gRPC 加固中文 + datasea.cn 两篇 + CSDN 零信任 mTLS，均 2026-12-11；具体语言配置（Go credentials.NewTLS / Java ALPN / Istio SPIFFE / GCP ALTS）按官方版本不写成通用事实。

## r1265B-2 · 子进程环境按白名单给，代理与 CA 变量连"自己声明"也拒（来源：OpenClaw 官方《Bundles》`https://docs.openclaw.ai/plugins/bundles`（20,044 字符清洗正文，2026-12-12 r1265B 实拉；逐串命中 `Bundle LSP servers start from an allowlisted environment, not the full Gateway environment` / `Provider API keys, Gateway and hook tokens, secret-manager credentials, and every other Gateway variable are not passed` / `it drops inherited GOPATH and CARGO_HOME , and it refuses some names even in the server's env , including proxy variables ( HTTP_PROXY , HTTPS_PROXY , ALL_PROXY , NO_PROXY ), CA bundle variables` / `Inspection does not execute handlers or prove that the running Gateway loaded them`；全库 `allowlisted environment` 0、`secret-manager credentials` 0、`inspection does not execute` 0））
- **★白名单起手，不是全环境继承**：LSP/MCP 子进程只从白名单环境启动——进程必需（`HOME/LOGNAME/PATH/TERM/USER`）、语言与临时（`LANG/LANGUAGE/LC_*/TZ/TMPDIR/TMP/TEMP`）、`XDG_*`、工具链位置（`GOROOT/GOMODCACHE/GOBIN/JAVA_HOME/RUSTUP_HOME/RUSTUP_TOOLCHAIN`），**再加 server 自己 `.lsp.json` 里声明的 env**。
- **★凭证与代理一律不传**：provider API key、Gateway 与 hook 令牌、secret-manager 凭证**统统不传**；host exec env 策略还会**丢掉继承来的 `GOPATH`/`CARGO_HOME`**，并且**即使写在 server 自己的 env 里也拒**代理变量（`HTTP_PROXY/HTTPS_PROXY/ALL_PROXY/NO_PROXY`）与 CA bundle 变量。
- **★判据**：**被启动方不能为自己的进程声明外泄通道**——代理变量本身就是把流量导走的开关，允许"自己写"等于允许自己选择出口。
- **★清单里有≠已经在跑**：inspection 只列静态能力，**不执行 handler，也不证明运行中的 Gateway 加载了它们**；核查运行态要看 runtime 视图与健康状态，别拿 inspect 输出当生效证据。
- **提升层**：工具（子进程环境隔离）／工作流（运行态核查口径）。触发词：allowlisted environment、secret-manager credentials、proxy refused even in server env、inspect does not prove loaded

## r1266A-3 · 只读集成：三工具白名单 + 每次运行重验登录态（来源：同页《Knowledge scribes》38,472 字符正文，2026-12-12 r1266A 实拉；逐串命中 `The page can't see the CLI's sign-in or which accounts are linked, so every run checks them first and stops with Scribe status: failed` / `whether the CLI is missing, signed out, or has no Gmail linked` / `runs three read-only Composio tools: GMAIL_GET_PROFILE, GMAIL_LIST_THREADS and GMAIL_FETCH_MESSAGE_BY_THREAD_ID` / `It never sends, drafts, labels, archives, or deletes mail`；全库 `GMAIL_GET_PROFILE` 0、`GMAIL_FETCH_MESSAGE_BY_THREAD_ID` 0、`never sends` 0）
- **★能力面写死成三个只读工具**：读 Gmail **只经 `gmail-read.mjs`**，它只调 **`GMAIL_GET_PROFILE` / `GMAIL_LIST_THREADS` / `GMAIL_FETCH_MESSAGE_BY_THREAD_ID`**；**永不 send / draft / label / archive / delete**。判据：**"只读"要落成工具白名单**，不是写在说明里的一句承诺。
- **★界面看不到的状态，每次运行自己验**：Scribes 页**看不到 CLI 的登录态、也看不到绑定了哪些账号**，所以**每次运行都先查**，缺 CLI / 未登录 / 未绑 Gmail 一律 **`Scribe status: failed` 并说明是哪一种**，页面上显示为 Failing 带原因。判据：**面板看不见的凭证状态，不能默认有效**——一次性设置检查会在 token 过期后静默失败。
- **★连不上就不启动**（同页前置检查）：启动 Learn from Memory / chat history / Consolidation 前，**按被查看 agent 的 tool policy 核对 scribe 所需工具**；缺哪个就**保持设置页打开、点名缺的工具、不启动会话也不启动自动化**；**仅"私有可写 Knowledge 访问"不等于这些工具可用**，该检查**也不授予工具、不替代运行时的会话/沙箱/访问校验**。
- **提升层**：工具（只读工具白名单）／工作流（每次运行重验登录态）／可复用 Skill（集成前置检查清单）。触发词：gmail-read.mjs、GMAIL_GET_PROFILE、never sends, drafts, labels, archives, or deletes、every run checks them first、Scribe status: failed

## r1266C-1 · 定时本身不授予 owner 身份：定时摄入必须验证执行者与"一次完整计划运行"（来源：OpenClaw 官方《Knowledge ingestion workflows》`https://docs.openclaw.ai/plugins/knowledge/ingestion`（9,327 字符正文，2026-12-12 r1266C 实拉；逐串命中 `recurring ingestion through OpenClaw automations that run in a retained owner-delegated session` / `Scheduling alone does not confer owner identity, so the skill verifies the worker and a complete scheduled run` / `Content processing stays in the ingestion skills`；全库 `Scheduling alone does not confer owner identity` 0、`verifies the worker` 0、`owner-delegated` 0））
- **★"排上了"不等于"是主人"**：定时摄入经 OpenClaw automations 跑在**保留的 owner-delegated 会话**里；**单靠调度不产生 owner 身份**——所以技能**必须先验证执行者（worker）与"一次完整的计划运行"**，再让内容处理继续。
- **★分工不许越界**：调度/身份验证归 automation 技能，**内容处理留在 ingestion 技能**（ingest / meeting-ingest / entities / correct 各管一段）。→ 判据：**把"能不能跑"和"该怎么写"混在一个技能里，权限判断就会被业务逻辑顺手绕过**。
- **★落地做法**：给自己或 agent 配周期性摄取时，**先确认运行身份来源**（谁委派、哪条会话、是否仍是该 owner 的授权），**再确认这次运行具有完整计划所需的输入与范围**（不是只跑到一半的 partial run）——两项任一不成立就不写库。
- **提升层**：工具（automation 与 ingestion 技能分工）／工作流（定时摄入的授权前置）。触发词：owner-delegated session、Scheduling alone does not confer owner identity、verifies the worker、complete scheduled run

## r1268A-3 · 权限按"副作用"分级；"启用插件默认开采集"，暂停只活到重启（来源：同页《Logbook plugin》Gateway methods + Privacy notes + 配置表，2026-12-12 r1268A 实拉；逐串命中 `Raw screenshot pixels, model-spending actions, and runtime mutations require operator.write` / `The read methods return operational state or derived text` / `Enabling the plugin opts the Gateway into screen capture because captureEnabled defaults to true` / `Use captureEnabled: false to keep new captures off across restarts` / `Pause capture stops new capture attempts, not analysis of queued snapshots`；全库 `captureEnabled` 0）
- **★读权限只给"状态与派生文本"**：读方法**只返回运行状态或派生文本**，只读客户端就能用；**原始像素、会花模型钱的动作、运行时变更**一律要写权限（`operator.write`）。→ 判据：**权限按"会不会产生副作用/花钱/暴露原始数据"分级**，不按"数据属于哪个模块"分级；同一份数据，派生文本可读、原始像素要写。
- **★"启用插件"本身就是一次采集同意**：插件启用后 **`captureEnabled` 默认 true**，等于**把网关一并纳入屏摄**。→ 判据：**装/启用 ≠ 只装代码**；默认值就是授权声明。
- **★暂停是会话态，关闭要写进配置**：暂停采集**只停本会话与所有连到本网关的客户端**，**插件重载或网关重启即复位**；要"跨重启也不采"必须显式写 **`captureEnabled: false`**（该值下**排队中的分析仍可用**）。→ 判据：**区分"临时暂停"与"持久关闭"**，把用户以为的关闭当成重启后自动恢复，是隐私事故的常见来源。
- **★关采集不等于关分析**：暂停只停"新的采集尝试"，**不撤已排队快照的分析**——说"已停止"时要讲清停的是哪一段。
- **提升层**：工作流（权限分级与默认值设计）／可复用 Skill（隐私开关三态：会话暂停 / 持久关闭 / 排队分析）。触发词：operator.write、model-spending actions、captureEnabled defaults to true、keep new captures off across restarts、queued snapshots

## r1269B-2 · 自动唤醒的“门铃”会把回车敲进打开中的权限对话框：必须装 dialog guard（来源：GitHub `avivsinai/agent-message-queue`·`README.md`，SHA `37603e61c42636c8263f135ec9e7a3b2e3d39a26`，2026-12-12 r1269B 实拉；逐串命中 `a plain doorbell (text and Enter)` / `a doorbell that lands on an open dialog can answer it` / `keeps the wake from typing into an open AskUserQuestion, plan, or permission dialog` / `dialog guard: plain` 或 `dialog guard: proper (<harness>)`）
- **★“敲一下门铃”在 GUI/终端里等于一次真实按键**：默认唤醒是“文本 + 回车”，落点如果没有保护，回车会**替用户回答**当时打开的对话框——包括 AskUserQuestion、计划确认、权限审批。→ 判据：**自动唤醒来的人机输入，等价于用户本人按键**；不能把它当“无副作用提醒”。
- **★按 harness 分别装 guard，不能一个 hook 管所有**：Claude Code 装 `install-dialog-hook` 才不往打开的对话框里打字；Codex / Cursor 要各自加 `--harness` 并在其 `/hooks` 里确认信任。→ 判据：**guard 是按客户端的能力装的**，没装的那个客户端就是裸奔。
- **★运行时要能自报当前守卫等级**：启动时打印 `dialog guard: plain` 或 `dialog guard: proper (<harness>)`，让“有没有保护”可见。→ 判据：**安全状态不可见＝无法判断这次唤醒是否安全**；把“装了 hook”写进文档却不回显，等于假设。
- **★批量/低优通知要压住，不要每条都敲**：支持 priority hold 与 live wake 配置（不重启唤醒进程即可改），把例行邮件攒批，减少不必要的按键次数。→ 判据：**唤醒次数就是误触概率的分母**；能攒批就不逐条敲。
- 与既有条分工：`r1204A-1` 管拦截检查的固定排序、`r1238A-2` 管 REPL 类工具的安全账；本条补**自动键入手人机对话框的越权路径与按客户端装 guard**，重叠 <25%，独有增量 >70%。
- **提升层**：工具（唤醒/注入通道的保护）/ 工作流（自动通知的前置检查）/ 可复用 Skill（dialog guard 检查清单）。
- **触发词**：doorbell、text and Enter、open dialog can answer it、dialog guard、AskUserQuestion、plan dialog、permission dialog、priority hold。

## r1270B-2 · 同一份技能正文在三种会话形态下有三种执行语义：照常执行 / 占位符替换 / 字面文本（来源：Claude Code《Extend Claude with skills》`https://docs.claude.com/en/docs/claude-code/skills`「What Claude Code does with a synced skill’s body depends on where the session runs」，2026-12-12 r1270B 实拉 768,525B；逐串命中 `In a cloud session, ! commands can run under the usual permission checks` / `In a Cowork session on your desktop, the body keeps the behavior a local skill has, except that Claude Code replaces every ! command line with the disableSkillShellExecution placeholder` / `In a terminal or VS Code session, a synced skill’s ! lines, file references, and ${CLAUDE_PROJECT_DIR} / ${CLAUDE_SESSION_ID} placeholders can also reach Claude as literal text`）
- **★同一正文三态：执行 / 占位 / 字面**：云端会话里 `!` 命令**照常按权限检查执行**；桌面 Cowork 会话把**每一行 `!` 命令替换成 `disableSkillShellExecution` 占位**（对所有你提供的技能都如此）；终端/VS Code 会话里，同步技能的 `!` 行、文件引用、`${CLAUDE_PROJECT_DIR}` 与 `${CLAUDE_SESSION_ID}` 占位符**可能以字面文本到达模型**。→ 判据：**“技能里写了命令/路径”不等于“它会执行/会展开”**；把三态写进技能的使用条件，而不是假定一种。
- **★字面文本是新的误执行面**：当占位符以原文进上下文时，模型会看到一段“像命令/像路径”的字符串——若技能正文没有分支说明，它会照着这段字面内容去操作（对着 `${CLAUDE_PROJECT_DIR}` 这种未展开路径取文件是最典型的空跑）。→ 判据：**凡正文含占位符或命令的技能，都要写一句“若看到未展开的字面形式，改走人工步骤并报告形态”**，把三态识别变成显式动作。
- **★形态差异要按“能力可用性”声明，不按“环境名”猜**：判断依据是会话运行位置（cloud / 桌面 Cowork / 终端或 IDE），不是模型或账号；同一个账号在不同形态下能力不同。→ 判据：**跨形态复用同一技能时，先列“这个形态允许我做什么”，再决定要不要把关键动作降级成人工确认**；把能力声明写在技能里，比在每次运行时临场猜更可靠。
- **提升层**：安全（能力退化与误执行路径）／可复用 Skill（跨形态分支写法）。触发词：！命令三态、占位符替换、disableSkillShellExecution、literal text、CLAUDE_PROJECT_DIR、CLAUDE_SESSION_ID、会话形态差异。

## r1272B-3 · 子进程环境按类透传：只给 PATH/locale/terminal/proxy，不给部署级密钥（来源：GitHub `CopilotKit/OpenBot`·`README.md`，SHA `74f08c649b4b2023f010d906c2b8d910c7310316`，2026-12-12 r1272B 实拉；逐串命中 `The command inherits PATH, locale, terminal and proxy variables, not the rest of the deployment's environment` / `Through the same gate as everything else`）
- **★白名单透传，不是全量继承**：原文只给 `PATH, locale, terminal and proxy`，其余部署环境（DB URL、license、模型 key）不进子进程。→ 判据：**给 shell 工具配环境时按“没有它就跑不起来”取白名单**；敏感变量要显式排除，而不是靠“反正它不会读”。
- **★跑一次 `env` 自检**：装完或改完配置，先让代理执行 `env`（或 `set`），确认输出里没有凭据类变量。→ 判据：**看不见的继承是最常见泄漏路径**——凡是能跑命令的执行面，都要有一次“把环境打印出来”的验收。
- **★proxy 变量是出网路径，要单独对待**：透传代理意味着子进程按该代理出网；“允许装依赖”和“禁止外网”是两件事，策略里分开写，别用一条“允许联网”含糊带过。
- **★命令走同一道门，不开旁路**：原文 `Through the same gate as everything else`——命令与浏览器/文件动作共用同一套策略评估与审计。→ 判据：**shell 是权限面最大的入口**，单独给它一条“免检通道”等于把前面所有策略作废。
- **与既有条分工**：`si-safety-governance` 已有命令治理、env/secret 脱敏、审计先行（r1272A-1）；本条管**子进程环境按类白名单 + env 自检 + 同一道门**，重叠约 30%，独有增量 >65%。
- **提升层**：工具（执行面环境）／安全边界（shell 旁路）。
- **触发词**：inherit PATH locale terminal proxy、not the rest of the environment、env 自检、shell 旁路、proxy 出网、白名单透传。

## r1273A · DOM Clobbering：脚本被清洗后，HTML-only 命名属性仍能把安全标记变成可执行代码（SI · 2026-12-12 实拉，3 独立域一手交叉，3 独点；全文见 `references/r1273A_DOMClobbering.md`）
- **★机制=命名属性遮蔽，named property visibility 让 id/name 抢在内置 API 前解析**：OWASP 逐字「a type of code-reuse, HTML-only injection attack ... injecting HTML elements whose `id` or `name` attribute matches the name of security-sensitive variables or browser APIs ... and overshadow their value」——清洗掉 `<script>` 不等于安全。`<form id=x name=x>` 使 `document.x===window.x===x===getElementById('x')`（form 的 name 才给 document 命名访问）；访问属性时命名元素引用排在内置 API 前，故 `<img name=cookie>` 把 `document.cookie` 变元素、`document.getElementById` 被同 id 覆盖后调用抛错。两则利用逐字：`window.redirectTo||'/profile/'` 配 `<a id=redirectTo href='javascript:...'>` 得 XSS、配钓鱼 href 得开放重定向；`window.config.url||'script.js'` 配 `<a id=config></a><a id=config name=url href='attacker.js'>` 得任意 JS 执行。→ 判据：**凡「用 window/document 属性取 URL/配置再做敏感操作」都是候选点**。
- **★与原型污染叠加 + CSP/freeze 的能力边界（最易误判处）**：`<img name=cookie>` 先覆写 `document.cookie` 成元素，再污染 `Object.prototype.toString=()=>'a=1'`，模板字符串输出时沿原型链取到被污染的 toString→值被控——**覆写提供入口、原型污染提供值**。CSP 逐字只缓解「clobbering script sources」变体，挡不住 eval 参数被覆写；`Object.freeze` 仅浅层、不能 freeze window/document（「`Object.freeze(window)` throws」）。真实案例=Gmail AMP4Email XSS（validator 挡常规 XSS，但 `window.testLocation` 被覆写拼出攻击者脚本 URL）。→ 判据：**配了 CSP/freeze 不等于已治理，须按「值是否预期类型」验证**。
- **★13 条指南落地优先级=清洗→隔离→类型验证→局部化**：DOMPurify 默认 `SANITIZE_DOM` 只清内置冲突，防自定义变量须显式 `{SANITIZE_NAMED_PROPS:true}`（加 `user-content-` 前缀）；Sanitizer API 默认**不防**（规格逐字 "does not protect DOM clobbering attacks in its default state"），须 `removeAttribute('id'/'name')`；`let` 不建 window 属性但 `window.X` 仍可被覆；敏感操作前 `instanceof` 查类型（被覆写是 Element 实例）。命名空间隔离可用 MutationObserver 给动态插入标签 id/name 加前缀。→ 判据：**四层叠加才叫已治理**；与 §r900A XSS（注入脚本）/§r800C 原型污染（原型链）/§r815A 开放重定向（URL 跳转）/§r796K CSP 分工，本条管**无脚本的命名属性覆写**。
- 来源：OWASP Cheatsheet 官方全文（WebFetch200 逐字）+ 绿盟威胁情报中心中文 + Monica Lin 2024 英文技术博客（含 Gmail AMP4Email 案例），3 独立域，均 2026-12-12。PDF 直链本地回退禁用如实登记。触发词：DOM Clobbering、named property、id/name 遮蔽、document.cookie 覆写、SANITIZE_NAMED_PROPS、AMP4Email XSS。

## r1274C-3 · “只读命令”也会联网：按生态逐个关离线，工具链版本查询是最常见漏点（来源：GitHub `cloudflare/security-audit-skill`·`skills/security-audit/SKILL.md`，SHA `89cb93dab31ea15a87e178056bfc1885b59272b6`，2026-12-12 r1274C 经 GitHub contents API 实拉；逐串命中 `A toolchain command can fetch from the network even when it only reads, for example go version in a module that names a newer Go (GOTOOLCHAIN=auto)` / `for Go GOTOOLCHAIN=local GOPROXY=off` / `npm_config_offline=true` / `CARGO_NET_OFFLINE=true` / `PIP_NO_INDEX=1`；全库 `离线开关` 0、`GOPROXY` 1）
- **★“只读”是文件系统视角，不是网络视角**：`go version` 看起来只是打印版本，但在声明了更新 Go 的模块里会触发工具链自动下载（`GOTOOLCHAIN=auto`）。→ 判据：**审计前先把“只读”翻译成“不出网、不写盘、不装包”三件事**，逐件证明。
- **★离线要按生态设，一个总开关管不住**：Go `GOTOOLCHAIN=local GOPROXY=off`；npm `npm_config_offline=true`；Cargo `CARGO_NET_OFFLINE=true`；pip `PIP_NO_INDEX=1`。→ 判据：**每个包管理器各有自己的网络后门**，少设一个就是一条出网路径。
- **★设置要在沙箱外也生效**：工具链命令本身可能出网，所以不能只靠“容器里没网”。→ 判据：**先设环境开关，再谈网络隔离**；顺序反了，第一次探测就已经联网。
- **★验收方式**：跑一条会触发下载的命令（如带新工具链声明的 `go version`），确认它不下载、只报本地版本；报错“需要下载”即说明开关没生效。
- **与既有条分工**：`si-safety-governance` 已有子进程 env 白名单（r1272B-3）与命令治理；本条管**工具链隐式联网与分生态离线开关**，重叠约 30%，独有增量 >65%。
- **提升层**：工具（离线环境变量）／安全边界（出网面）／可复用 Skill（四生态离线清单）。
- **触发词**：GOTOOLCHAIN=local、GOPROXY=off、npm_config_offline、CARGO_NET_OFFLINE、PIP_NO_INDEX、只读命令也会联网、离线验收。

## r1276B-3 · 破坏性命令守卫的实测口径与无头降级：98.1% 捕获、0.39% 误报，但确认提示在无人值守时只剩警告（来源：GitHub `garrytan/gstack`·`README.md`，SHA `12bdc2bb4fc865b0ee49cb368ed095fd77578d16`，2026-12-12 r1276B 经 GitHub contents API 实拉（旧版 SHA `e7aee22106da` 为 r1093B 已采）；逐串命中 `The guard caught 98.1% of destructive commands` / `930 of 948 destructive ones` / `981 of 253,084 harmless ones (0.39%)` / `254,322 Bash commands agents ran` / `in headless runs its confirmation prompts become warnings; only its hard blocks still stop the agent` / `98% of the destructive calls came from Terminal-Bench 2 container sysadmin work`）
- **先看分母再信百分比**：回放 **254,322** 条 agent 真实执行的 Bash；其中判定为破坏性 **948** 条，捕获 **930**（98.1%，95% 区间 97.0–98.8%）；无害 253,084 条中被追问或阻断 981（**0.39%**）。
- **无头运行会降级**：交互式确认在无人值守时变成警告，**只有硬阻断还能停住 agent**——所以「有守卫」不等于「有人值守时的守卫」；无人值守必须依赖硬规则，不能依赖弹窗。
- **外部效度要打折**：98% 的破坏性样本来自容器运维类任务（Terminal-Bench 2），不是通用开发场景；引用时写明来源构成。
- **落地**：给自己装守卫时同时报两个数（漏放率/误报率），并标注跑的是交互还是无人值守；无人值守只信任硬阻断清单（删库、推 force、清目录、改系统配置）。
- **提升层**：工具（守卫选型与回归口径）/ 安全（无人值守边界）。
- **触发词**：destructive guard、98.1%、0.39%、254,322、headless 降级、hard block、外部效度。

## r1277A · HTTP 参数污染 HPP：同名参数没被 HTTP 定义语义，校验层读 A、业务层读 B 就是绕过（SI · 2026-12-12 实拉，≥4 独立域一手交叉，3 独点；全文见 `references/r1277A_HTTP参数污染HPP.md`）
- **★根因=多解析器的取值分歧，不是注入payload**：`HTTP does not define what to do with repeated parameters`——`?id=1&id=2` 各栈自取规则。优先级表（逐字）：PHP/Apache `$_GET` **last** / Java Servlet `getParameter` **first**（`getParameterValues` 取全）/ ASP.NET 逗号拼接 `1,2` / Node Express(qs) **数组** / Flask `args.get` **first** / Django `request.GET['id']` **last** / Go `URL.Query().Get` **first** / nginx `$arg_id` **first**。→ 判据：**可攻击模式 = `WAF/proxy reads value A, app reads value B`**——把干净值放校验器读的位置、恶意值放业务层读的位置；回显 `1`/`2`/`1,2`/`["1","2"]` 直接指纹化技术栈。
- **★四类胜场 + 单独低危链式高危**：WAF 绕过（前端查首个 q、应用用末个）/ 业务逻辑（价格在两组件取值不同）/ 权限绕过（校验看 user、动作看 admin）/ OTP 双因子（重复 otp 跳验证）；原文 `Standalone severity is usually Low/Medium; chained into SQLi / SSRF / auth bypass it is High/Critical`。完整链：`amount=100&amount=100000`——Java 校验器读首值 100 放行、PHP 微服务读末值 100000 转账成功。与 SSRF(r761C)/CRLF 拆分(r894A)/CSRF(r862B) 分工=本条管**重复参数取值歧义**，可链式（HPP 绕 SSRF 白名单/CSRF token 校验）。
- **★防御=统一解析规则，不是 WAF 加检测规则**：逐字 `Reject or explicitly handle duplicate parameters (don't silently pick one)` + `Keep the validating layer and consuming layer on the same parsing rules` + `Never rely on WAF-only filtering`；一手明确否定"WAF 加重复参数检测规则"（业务可能合法用数组）。落地=接入层 Nginx Lua `access_by_lua` 发现同名参数强制取首值或返 400（对所有后端统一生效）、网关层 JSON Schema 校验请求体、Apache ModSecurity 查 `ARGS_NAMES` 重复次数。→ 判据：**校验层与消费层解析规则不一致 = 没治理，配了 WAF 不算**。
- **提升层**：工具（接入层参数规范化）/ 安全边界（校验-消费一致性）。
- **触发词**：HPP、HTTP参数污染、CWE-235、重复参数、last-wins first-wins、参数解析分歧、WAF绕过、权限绕过。

## r1281A · XSSI / JSON 劫持：同源策略豁免 `<script>`，认证态动态响应被跨域当脚本执行外带（SI · 2026-12-13 实拉，4 独立域一手交叉，3 独点；全文见 `references/r1281A_XSSI跨站脚本包含.md`）
- **★根因=同源策略不覆盖 script 标签包含，不是注入 payload**：WSTG 逐字 `this policy is not applicable for HTML <script> tag inclusions`（RFC 6454 origin=scheme+host+port；第三方服务/流量分析/广告必需此豁免）；`<script src>` 跨域拉取的资源在**引入方上下文**执行，`the script source doesn't have to be a JavaScript file ... .js extension`（JSON/CSV 皆可）。`charset=UTF-16` 可强制编码让 JSON 也被当脚本解析。→ 判据：**同源策略挡读不挡 script 包含**；与 r1246A XS-Leaks（观察行为差异推 1 bit）、r900A XSS（注入代码）、r862B CSRF（改状态）分工=本条**借认证态把数据读出来**。
- **★五类泄露载体 + 动态响应测试法**：①全局变量 `window.secret=...` ②全局函数参数覆写 `window.globalFunction(secret)` ③CSV 引号注入首尾闭合 `$$$=function(){/* ... */}//` ④JS 运行时错误（IE9/10，已修）⑤`Array.prototype.forEach` 覆写用动态作用域 `this` 外带敏感数组；2006 Gmail 联系人经 Array 构造器覆盖外带。测试=`generate authenticated and unauthenticated requests, then compare them` 差异即动态响应，JSONP 重点查，DetectDynamicJS Burp 插件。→ 判据：**只扫 .js 会漏**，动态 JSON/CSV/JSONP 都要看；ES5 后 `[]` 必用内置 Array、裸 `{"k":...}` 在语句位解析为块，但顶层裸数组与动态 JS 仍有效，不可写「XSSI 已消亡」。
- **★防御=让响应不可当脚本执行，三层**：①敏感响应加不可执行前缀 `)]}',\n`（Google 做法，合法前端 `startsWith` 后剥离）②`Content-Type: application/json` + `X-Content-Type-Options: nosniff`（Nginx `add_header ... always` 覆盖 4xx/5xx；阻断 MIME 嗅探降级为脚本）③认证端点要求 Authorization header（script 标签无法设 header）+ `Cache-Control: no-store` + 不用 JSONP/回调不可用户控。→ 判据：**只加 nosniff 不够**，动态 JS 里的全局变量/函数参数仍外带，须配合「敏感数据不进动态 JS」。
- **提升层**：安全边界（认证态响应出口）/ 工具（响应前缀+头统一注入）。触发词：XSSI、跨站脚本包含、JSON 劫持、script 同源豁免、全局变量泄露、构造器覆盖、nosniff、不可执行前缀。

## r1282C-3 · 人工确认是工作流的一等节点：首个响应即关闭、二级审批强制二选一、超时二选一、字段预填即输出（来源：Dify 官方《The Human Input Node: Bringing Human Judgment into Automated Workflows》`https://dify.ai/blog/the-human-input-node-bringing-human-judgment-into-automated-workflows`（Dify v1.13.0，Written on Mar 3, 2026 / Updated on Jul 8, 2026），2026-12-13 r1282C 实拉 115,741 字符；逐串命中 `the form closes as soon as the first response comes in` / `you can set a wait duration so the workflow ends automatically if time runs out` / `configure a dedicated timeout branch` / `forcing a final call` / `Input fields can be pre-filled` / `that name becomes an output variable downstream nodes can reference`）
- **★"等一个人"要做成节点，不是外挂审批系统**：流程到此暂停、发一张表单给人、按所选按钮走对应分支；每个决策按钮**一对一映射一个分支**，表单里 Input 字段的名字**就是下游可引用的输出变量**。
- **★首个响应即关闭表单**：多人收件时谁先答就按谁的分支走，表单立刻关闭。→ 判据：**同一审批节点不能收集多个互相冲突的答案**；要多人会签就串成两级，而不是并行收多份。
- **★二级审批要强制收敛**：转发或超时进入第二轮时，把按钮收缩到 `Confirm / Decline` 两个（原文 `forcing a final call`），超时即按 `Declined/Timeout` 终态收尾并返回明确文案。→ 判据：**每一层都可以再转交，但最后一层必须只剩"同意/拒绝"**，否则会无限接力。
- **★超时二选一，且默认不是挂死**：要么到时自动结束，要么走专用 timeout 分支（发提醒、转交备份审批人）。→ 判据：**没有超时策略的确认门等于把任务挂成僵尸**。
- **★字段预填，编辑即成为输出**：把上游草稿（如模型生成的分析）预填进输入框让人就地改；点 "Regenerate" 时，评论字段的内容直接作为上下文传给下一个 LLM 节点。→ 判据：**让人改比让人从零写便宜得多**，且改后的值必须是结构化变量而非自由文本日志。
- **与既有条分工**：库里已有"人工审批做成原生节点"（KB 4108/14281，2026-09-27 实拉）与"一个中断节点只问一次"（`si-safety-governance` 4.54.0 第 204 行 LangGraph checkpointer）；本条补**首个响应关闭、二级强制二选一、超时二选一、预填即输出**四个机制细节，重叠约 50%。
- **提升层**：工作流（确认门结构）/ 可复用 Skill（审批表单模板）。触发词：first response closes、dedicated timeout branch、forcing a final call、pre-filled input、input name becomes output variable。
## r1285C-3 · 授权清单用「命名组」管：组本身不授权、跨渠道 id 不翻译、`*` 才是跨渠道共享（来源：OpenClaw `channels/access-groups` 正文 36,271 字符，2026-12-13 r1285C 实拉；逐串命中 `A group grants nothing by itself` / `OpenClaw does not translate sender ids between channels` / `Shared entries checked for every message channel` / `accessGroup:<name>` / `You can mix groups and direct entries`；全库 `accessGroups` 0 命中）
- **★组只是名单容器，不授权**：`A group grants nothing by itself`，只有在某条 allowlist（`allowFrom` / `groupAllowFrom` / 房间 users）用 `accessGroup:<name>` 引用它时才生效。→ 判据：**建了组不等于放行**，审计要查"引用点在哪"。
- **★跨渠道 id 不做翻译，同一个人要有两条 id**：`does not translate sender ids between channels`；Alice 的 Telegram id 与 Discord id 必须分别列在对应渠道键下。→ 判据：**以为写一处全渠道通用会漏授权**，也会误授权同名 id。
- **★`"*"` 是唯一跨渠道共享键**：`Shared entries checked for every message channel`，其余键只在对应渠道匹配。→ 判据：**全局运维身份放 `*`，业务身份放渠道键**，别混。
- **★组与直填条目可混用，匹配沿用该渠道原有 `allowFrom` 规则**。→ 判据：**迁移时不必一次全搬**，可先补组再逐步收口。
- **与 `r1216B`（IP 策略跨应用复用）分工**：那条管网络层 IP 白名单与暂停语义；本条管**身份层命名组与跨渠道 id 语义**，重叠约 30%，独有增量 >65%。→ **提升层**：工作流（权限清单治理）／可复用 Skill（组引用审计清单）。触发词：accessGroups、message.senders、accessGroup:name、wildcard "*"、no id translation。

## r1286A-3 · 凭证入库的五道硬约束：名字正则、64 KiB、空密钥不可存、遮蔽占位符不许写回、`--value` 对 secret 关闭（来源：OpenClaw《Secrets CLI》`docs.openclaw.ai/cli/secrets` 290,878 字符，2026-12-13 r1286A 实拉；逐串命中 `Names must match ^[A-Z][A-Z0-9_]{0,127}$` / `Values are limited to 64 KiB` / `an empty credential cannot be diagnosed later` / `cannot be stored as values` / `--value is refused with exit code 2 because command-line arguments can leak through shell history and process listings` / `it does not replay the write locally` / `counts them as unresolved credentials (exit 2)`；全库 `__OPENCLAW_REDACTED__` 0）
- **★名字与体积是硬门**：名字必须匹配 `^[A-Z][A-Z0-9_]{0,127}$`；值上限 **64 KiB**，超限不论来自 stdin、`--value` 还是 `--value-file` 都 **exit 2**；文件与 stdin 必须是合法 UTF-8，非法输入**在改库之前**就失败。→ 判据：**格式错误要在写入前挡住**，别写进去一半再回滚。

- **★空值只对 env 放开，secret 不许为空**：原文理由是 `an empty credential cannot be diagnosed later`——空密钥事后无法分辨"没配"还是"配坏了"。→ 判据：**必填类配置禁止空字符串落库**，宁可缺失也不要空占位。

- **★遮蔽占位符不能当值写回**：`__OPENCLAW_REDACTED__` 这类已知掩码值不允许存储；对已有可用条目，set/import 会**跳过并明示 unchanged**，没有旧值时 **exit 2**。→ 判据：**从界面复制出来的掩码粘回系统会覆盖真值**，这条正是防它；遇到 unchanged 提示＝值没变，不是成功写入。

- **★`--value` 只对 env 放开，secret 一律拒绝**：原文 `--value is refused with exit code 2 because command-line arguments can leak through shell history and process listings`；若另一个写入方先把该条目改成 secret，本次写入也会被拒。安全输入只有三种：**非 TTY 的 stdin / `--value-file`（`-` 表示 stdin）/ 无回显交互提示**。→ 判据：**密钥永远不走进命令行参数**；给运维脚本传密钥只走管道或文件。

- **★写后刷新失败只报「已保存 + 去 reload」，不本地重放**：在线写入会顺带刷新配置引用，刷新失败时错误会说明"已保存"并指向 `secrets reload`；`audit` 把存过或解析出的占位符记为 `PLACEHOLDER_VALUE` 并**算作未解析凭证（exit 2）**。→ 判据：**"写成功、引用没刷新"是一个独立状态**，要报成两件事。

- **★出口替换先要"精确主机白名单"**：每条密钥至少有一个**精确允许主机**（`--allow-host` 可重复）之前，出网替换被阻断。→ 判据：**先绑主机再放行**，不要用通配域开闸。

- **与 `r982C-2`（Vault 只读 token / KV v2 最小策略）与 `skills-security-check` 的 `secrets audit` 分工**：那两条管**从哪取、用多大权限取**；本条管**怎么安全写进本地库、写坏怎么报**，重叠约 25%，独有增量 >70%。→ **提升层**：工具（凭据入库面）／安全边界（防掩码回写、防命令行泄漏）／工作流（轮转闭环：audit → configure plan → dry-run → apply → audit → reload）。触发词：A-Z0-9_ 名字正则、64 KiB、empty credential、__OPENCLAW_REDACTED__、--value refused、value-file、not replay locally、PLACEHOLDER_VALUE、allow-host。

## r1287C-1 · 审批门的绕过面在「谁的身份」，不在开关：管理员直通、API key 既跳过又能批准（来源：Activepieces《Flow Approvals》`activepieces.com/docs/flows/flow-approvals` 185,810 字符，2026-12-13 r1287C 实拉；逐串命中 `marked Sensitive and a user without the project Admin role publishes` / `the gate is skipped for them` / `A publish made with an API key skips the gate, and an API key can also approve or reject a request` / `The role editor can't give this right to a custom role` / `the flow stays offline until an approver reviews it`；全库 `skips the gate` 0）
- **★审批只在「敏感项目 + 无管理员角色」这一交集上触发**：项目打上 `Sensitive` 标记（默认关，按项目开）后，**没有项目 Admin 角色的用户**发布时才生成审批请求，且**流程一直离线到有人批准**。→ 判据：**审批门按"对象敏感度 × 发布者角色"算**，不是全局开关。

- **★管理员是直通、不是"批得更快"**：`the gate is skipped for them`——管理员既能直接发布又能批别人的请求。→ 判据：**门要算"谁能跳过"**，跳过的身份要能审计。

- **★API key 是最大的绕过面，而且是双向的**：`A publish made with an API key skips the gate, and an API key can also approve or reject a request`——机器凭据**既免审批又自带审批权**。→ 判据：**自动化凭据不能同时是发布者和审批者**；要么禁 API key 发布敏感项目，要么把批准权只给人。

- **★这个权利不能下放给自定义角色**：`The role editor can't give this right to a custom role`。→ 判据：**审批权是内置角色专属**，别指望靠加角色解决。

- **★审批对象的粒度是"已发布的版本"**：草稿随便改，点 Request approval 才进入待审；批准前线上仍跑旧版本。→ 判据：**审的是将上线的那一版**，不是整个项目。

- **与 `si-safety-governance` 既有"审批按上下文栈组合、任一 deny 就 deny"分工**：那条管**策略叠加**；本条管**发布审批门的触发条件与绕过身份**，重叠约 25%，独有增量 >70%。→ **提升层**：安全边界（审批门绕过面）/ 工作流（敏感标记→请求→审批→上线）/ 可复用 Skill（发布审批自查：谁能跳、谁能批）。触发词：Flow Approvals、Sensitive project、Admin skip、API key approve、custom role、offline until approved。

## r1289A-3 · 凭据三向分离：看得见"用了谁" ≠ 能跑 ≠ 能看它产出的数据（来源：docs.n8n.io `changelog/readme.md` §Use your personal credentials in team projects（2.46.0，2026-10-27），85,388 字符，2026-12-13 r1289A 实拉；逐串命中 `Every workflow run acts as a person, and can only use the credentials that person is allowed to use` / `They can't run or publish the workflow with it, or see the execution data it produced` / `Publish checks` / `Existing published workflows keep running` / `projects that use the credential without a share as **Can view**`；全库 `Every workflow run acts as a person` 0 / `can't run or publish the workflow with it` 0）
- **★权限判定的主体是"人"，不是"工作流"**：`Every workflow run acts as a person, and can only use the credentials that person is allowed to use`。→ 判据：**共享一条流不等于共享它的权限**——谁触发就以谁的凭据面为准，"换个人跑"换的是权限边界，不是执行者名字。
- **★三向分离：可见使用 / 可运行发布 / 可看执行数据**：同事能看到"这条流用了你的凭据"，但**不能跑、不能发布、也看不到它产出的执行数据**（含子流程返回的数据）。→ 判据：**"能看见"被当成"能用"是最常见的越权假设**；设计共享流时三件事要分开授权，合成一个"访问"就必然越权。
- **★发布检查在发布前指名阻塞凭据**：不能发布的流会在发布检查里**点名是哪条凭据、属主是谁**，并允许改成自己能用的凭据。→ 判据：**权限失败要前移到发布门**——等到运行时报 401/403 才发现，排障成本全压在执行阶段。
- **★存量已发布流继续跑，新策略只挡新发布**：`Existing published workflows keep running`。→ 判据：**策略上线后"老流照跑"是设计不是漏网**，排障时别把它记成绕过；要清理存量得单独做一轮迁移盘点。
- **★无共享的项目自动降为 Can view**：Sharing 页把"用了该凭据但没共享"的项目显示为 Can view。→ 判据：**默认可见、默认不可用**是安全默认值，反向默认（默认可用）会让凭据随流扩散。
- **与 `si-safety-governance` 既有"审批按上下文栈组合、任一 deny 就 deny"分工**：那条管**策略叠加**；本条管**凭据依赖的三向授权面与发布前核对**，重叠约 25%、独有增量 >70%。→ **提升层**：安全边界（权限三分离）/ 工作流（发布前权限核对单）。触发词：personal credentials in projects、acts as a person、can't run or publish、can't see execution data、Publish checks、Can view、存量流照跑。

## r1289C-1 · 身份映射的所有权搬进应用，代价是"生效时机=下一次登录"（来源：docs.n8n.io `changelog/readme.md` §IdP role mapping inside n8n（2.19，2026-04-28），85,388 字符，2026-12-13 r1289C 实拉；逐串命中 `re-evaluated on every login` / `With JIT provisioning enabled` / `write expressions against SAML attributes or OIDC claims` / `The IdP only needs to send standard group membership data`；全库 `re-evaluated on every login` 0 / `Instance and project roles via SSO` 0）
- **★把映射逻辑从 IdP 搬进应用，换来的是"改权限不用改 IdP"**：管理员在应用里用 `$claims` 写表达式，对 SAML 属性或 OIDC claim 求值，自动分配实例角色与项目角色；IdP 只需发**标准组成员数据**。→ 判据：**"组织改组就得去改 IdP 配置"是所有权错配**——映射规则属于业务方（应用），IdP 只管事实（成员在哪个组）。谁改谁负责，故障域才对得上。
- **★表达式匹配是为了覆盖"非标准组结构"**：纯字符串匹配够不到的结构，用表达式能到。→ 判据：**映射层要能表达"前缀/层级/多值"**，否则一遇到组命名不规范就退回手工授权，治理立刻失效。
- **★生效时机是"每次登录重新求值"，不是实时推送**：`re-evaluated on every login`。→ 判据：**降权/调岗不会立刻生效到所有会话**——高风险场景（离职、越权事件）必须补一步"强制会话失效/改签 token"，指望映射自己生效就是留窗口。
- **★JIT 前置：用户得先被创建出来**：映射在 `With JIT provisioning enabled` 下才自动落到新用户。→ 判据：**"规则配好了但人进不来"先查 JIT**，这是和"规则写错"完全不同的故障面。
- **与 `si-safety-governance` 既有"审批按上下文栈组合"分工**：那条管**动作级策略叠加**；本条管**身份→角色的映射所有权与生效时机**，重叠 <20%、独有增量 >80%。→ **提升层**：安全边界（映射所有权与生效窗口）/ 可复用 Skill（"改完权限什么时候生效"必答清单）。触发词：IdP role mapping、$claims、SAML attributes、OIDC claims、standard group membership、re-evaluated on every login、JIT provisioning、强制会话失效。

## r1290A-1 · 人工审批的三件事要分开记：谁批的、何时批的、批完卡片留不留（来源：docs.n8n.io `changelog/readme.md` §Capture who approved and when in human-in-the-loop steps（n8n 2.30，2026-07-07 发布），88,820 字符，2026-12-13 r1290A 实拉；逐串命中 `respondedAt` / `After Decision` / `Capture Who Responded` / `webhook-waiting-slack`；全库 `respondedAt` 0 / `After Decision` 0 / `Capture Who Responded` 0 / `webhook-waiting-slack` 0）
- **★"何时答复"默认就有，"谁答复"要显式打开**：所有 Send and Wait 节点（Slack、Telegram、Discord、WhatsApp、Google Chat、Gmail、Outlook、Email/SMTP、Teams、Chat Trigger）在收到响应的那一刻输出 `respondedAt` ISO-8601 时间戳，`No configuration is required`、`does not change the output shape for existing workflows`；而"谁批的"要另开 `Capture Who Responded`。→ 判据：**时间轴是便宜的默认项，身份是昂贵的可选项**——审计只写"某时批了"而没写"谁批的"，等于没留证据。
- **★答复者身份记的是四项原始字段，不是显示名**：Advanced Interactivity 记录其 `ID, name, username` 与（Slack 且 scope 允许时）`email`，外加频道与消息 ID。→ 判据：**审计主键用 ID，姓名只是注释**；只存昵称的留痕，改个名就对不上人。
- **★不在名单的人得到的是一封私信，不是拒绝**：`Anyone not on the list gets a private notice you can word yourself, and the workflow keeps waiting`。→ 判据：**"无权批准"要写成"你不在批准人里，流程仍在等别人"**——直接报错的写法会让申请人以为单子废了，从而重复提交。
- **★决策之后消息怎么处置是三档，不是两档**：`After Decision` 可选"显示结果并撤按钮（默认）""只撤按钮""保持原样"。→ 判据：**审批卡本身就是审计界面**——留着按钮的已决消息，最容易被下一个人再点一次；默认档（显结果+撤按钮）才是安全默认值。
- **★审批要先满足可达性，才谈功能**：Slack 需实例可被公网 HTTPS 访问、开 Interactivity、Request URL 指到 `https://<实例>/webhook-waiting-slack`、并把 signing secret 填进凭据；Telegram 只支持 443/80/88/8443 端口。→ 判据：**内网自建实例上用 IM 审批，第一步是打通回调地址**，不是配节点。
- **与既有条分工**：`agent/agent-guild` Cap53 管**审批列表=响应权而非可见权的反模式**、`si-safety-governance` 既有条管**审批按上下文栈组合**；本条管**三类留痕字段的分工（时间/身份/卡片状态）与可达性前置**，重叠约 45%、独有增量 >50%。→ **提升层**：工作流（人工审批留痕设计）／可复用 Skill（审批卡四要素：谁、何时、结果、卡面处置）。触发词：respondedAt、Capture Who Responded、Restrict Who Can Approve、After Decision、webhook-waiting-slack、signature secret、human-in-the-loop 审计。

## r1290B-3 · 策略是"三态"不是"开关"：null 不限制、空列表全禁、非空才放行（来源：docs.langflow.org `api-governance-policy`，15,283 字符，2026-12-13 r1290B 首次实拉该页；逐串命中 `null means unrestricted` / `[] denies every integration` / `managed_externally` / `unrestricted` / `reserved deny-all`；全库 `tri-state` 0 / `managed_externally` 0 / `blocked_action_keys` 0）
- **★"没配"和"配成空"是相反的两件事**：`null means unrestricted`、`[] denies every integration`、非空列表只放行列出的项。→ 判据：**空列表在策略里通常是"全禁"，在配置里却常被读成"没限制"**——写配置模板时必须把两种语义写进注释，否则一次"清空列表"就等于一键关停全部集成。
- **★数据库为兼容旧语义加了保留的 deny-all 标记**：`The database retains the legacy meaning of an empty list and uses the reserved deny-all marker so old replicas enforce the same decision during an upgrade`。→ 判据：**语义迁移要留一个显式哨兵值承载旧含义**——直接把空数组改成"全禁"，老副本会按旧读法放行，升级窗口里就出现安全落差。
- **★读结果前先读"是谁在管"和"有没有上限"**：`GET /api/v1/integrations/policy/effective` 返回 `managed_externally` 与 `unrestricted`；`Check unrestricted before interpreting an empty allowed-provider result`——显式配的空上限和外部托管的空上限都表示全禁。→ 判据：**"允许列表为空"必须先分辨"没人管"还是"管的人设了零"**，只看列表长度必然误判。
- **★策略视图按角色分层，超管才看得到运营方的屏蔽键**：`Only superusers receive the operator's blocked action keys and the complete loaded provider list`；普通用户只拿到空 `blocked_action_keys` 与允许的 provider。→ 判据：**把"被禁了什么"当成敏感信息**——向普通用户暴露屏蔽清单，等于公开绕过路线。
- **★审计结果里"属主覆盖"是独立的一档**：授权审计 API 的 `result` 取值含 `allow`、`deny`、`owner_override`。→ 判据：**"因为我拥有它所以放行"要和"按规则放行"分开记**——合并成一档后，权限模型的坏味道永远查不出来。
- **与既有条分工**：`si-safety-governance` 既有条管**策略叠加与任一 deny 即 deny**、`r1290A-1` 管**审批留痕**；本条管**三态语义、旧语义哨兵、生效策略自检与 owner_override 分档**，重叠约 30%、独有增量 >65%。→ **提升层**：工具（策略模型与审计枚举）／工作流（策略变更前读 effective）。触发词：null means unrestricted、[] denies every integration、managed_externally、unrestricted、reserved deny-all、owner_override、policy-bundle。

## r1290C-2 · 把"要不要人批"落在工具级闸门，而不是提示词里求模型自觉（来源：docs.n8n.io `changelog/readme.md` §Human-in-the-loop for AI tool calls（n8n 2.6，2026-01-26 发布），88,820 字符，2026-12-13 r1290C 重拉；逐串命中 `prompt-based safeguards` / `deterministic control` / `gate a tool` / `exposed as tools`；全库 `prompt-based safeguards` 0 / `deterministic control` 0 / `gate a tool` 0）
- **★闸门建在工具上，不在提示上**：`A gated tool cannot execute unless a human explicitly approves the action`，官方明说这样 `removes the uncertainty of prompt-based safeguards and insulates you from probabilistic agent behavior`。→ 判据：**"提示词里写不要删库"是概率约束，"这个工具要人批"是确定性约束**；高风险动作只能靠后者。
- **★要能逐个工具设，而不是整包开或整包关**：`Apply approval selectively, so some tools execute autonomously while others require review`。→ 判据：**全量审批会把 Agent 退化成手动工具，全不批等于没闸门**；按"破坏性/对外发送/写生产"三类挑，其余放行。
- **★覆盖范围要含"被当工具用的东西"**：包括 `MCP Client tool or sub-workflows exposed as tools`。→ 判据：**子流程和 MCP 工具是审批的盲区**——闸门只挂在原生工具上，Agent 换条路就能绕过去。
- **★审批可以跨人跨通道路由**：因为审批步骤复用普通集成，"Slack 发起、邮件让另一个人批"是正常形态，`approvals are not limited to a single user or interface`。→ 判据：**审批的价值在"该批的人能批到"**，不在"发起人自己点一下"——路由设计要和授权矩阵对齐。
- **★配置动作是"在连线上加一步"**：在 AI Agent 的工具连线点 `+`，选 `Add human review step`，再配审批人、消息与可执行动作。→ 判据：**闸门要长在拓扑上**（连线即边界），长在配置文件里就得靠人记得同步。
- **与既有条分工**：`si-safety-governance` 既有条管**审批留痕与策略叠加**、`r1290A-1` 管**谁批的/何时批的**；本条管**闸门挂载层级（工具级）、选择性放行、子流程与 MCP 盲区**，重叠约 35%、独有增量 >60%。→ **提升层**：工作流（Agent 工具治理）／可复用 Skill（三分类闸门表：破坏性/对外发送/写库必批）。触发词：human-in-the-loop tool calls、gate a tool、deterministic control、prompt-based safeguards、MCP Client tool、sub-workflow as tool。

## r1291A-1 · 审批放行的作用域是"命令+目录"，自动化要铸可撤销的常驻授权（来源：OpenClaw `cli/approvals` 正文 47,243 字符，2026-12-13 r1291A 实拉；逐串命中 `always allow here` / `the command's exact arguments and current working directory` / `the use count` / `Concurrent local edits are rejected instead of overwritten`；全库 `exact arguments and current working directory` 0 / `the use count` 0）
- **★"永久允许"允许的不是这个工具，是这一次调用**：原文 `For exec requests, allow-always means always allow here: the generated grant is tied to the command's exact arguments and current working directory. The same command from another directory requires a separate approval.` → 判据：**判断一个"记住我的选择"安全不安全，就看它记住了什么键**——记住"命令名"会把 `rm` 记住成"删任何东西都可以"；记住"参数 + 工作目录"才落到具体一次调用上。
- **★自动化发起的审批要铸"常驻授权"，不是往白名单里塞一行**：cron 等自动化产生的 `allow-always` 铸成 scoped standing grant，`grants list` 能看见"所属自动化、精确命令、使用次数、状态（until revoked / expires in N days / expired / revoked）"，`grants revoke` 可撤；重复撤销无副作用；**编辑或删除那个自动化本身就使授权失效**，不必记得去撤。撤销在"下一次发生时的 spawn boundary"生效——那一次会重新问一遍。→ 判据：机器发起的"一直允许"必须有主（owning automation）；没有 owner 的常驻授权等于永久后门；撤销还要说清从哪一次起生效。
- **★永久是显式字段，不是默认**：`--expires-in-days` 冻结明确寿命，否则用配置里的 `tools.exec.grantExpiryDays`。→ 判据：任何"一直允许"都要能回答"到哪天为止"，答不出来就是无期授权。
- **★改策略是"读-比-写"，并发编辑被拒而不是被覆盖**：`Saves retain their snapshot-hash compare-and-set check; a stale hash requires reloading and reapplying the edit.`；`set --node` 也先读节点当前哈希再提交，`concurrent local edits are rejected instead of overwritten`。→ 判据：安全策略这类"多人可能同时改"的文档，直接覆盖会把别人刚加的规则静默吞掉；**回包不确定时先 `get --json` 核对，绝不因为"没看到确认"就再写一遍**（`an uncertain reply never falls back to a direct local write`）。
- **★真源在执行侧，控制面只能表达意图**：`The host approvals document is the enforceable source of truth`——请求的 `tools.exec` 策略只能收窄或放宽意图，合并结果由 host 规则推出；老节点宁可把"有效策略"显示成不可用，也不假设网关的请求策略在 host 上同样生效；per-session 的 `/exec` 覆盖不在这个视图里。→ 判据：查"到底允许什么"要问真正执行的那一侧；控制面的配置只是愿望清单，两者不一致时按严的那份执行。
- **★换通道不换授权**：`Routing changes only the mutation transport, not what any policy or grant authorizes to execute.` → 判据：别拿"我走本地/网关/节点"解释权限差异——传输路径和授权范围是两件事，换路不会让原本被拒的命令变得可执行。
- **与 `si-safety-governance` 既有审批条分工**：`r1289A-1` 管"审批留痕三类"、`r1290C-2` 管"工具级闸门放哪"；本条管**放行凭证的作用域、所有权、到期、并发写入与真源层级**，重叠约 30%、独有增量 >65%。
- **提升层**：工作流（审批授权治理）／工具（CAS 写策略、grant 生命周期）／可复用 Skill（常驻授权台账三列：owner / 精确命令 / 到期）。触发词：allow-always means always allow here、exact arguments and current working directory、standing grant、use count、snapshot-hash compare-and-set、host approvals document is the source of truth、expires-in-days、spawn boundary。

## r1291C-2 · 策略要在"所有能产生执行的入口"生效，拦截要给定位并留审计（来源：n8n `changelog/readme.md` §Control which nodes users can add and run, per instance or per project（2.44，2026-10-13），88,820 字符，2026-12-13 r1291C 重拉；逐串命中 `CLI imports, source control pulls, and credential tests are checked too` / `lists each blocked node with a link to find it` / `Every block also sends an audit event` / `including the version you read`；全库 `CLI imports, source control pulls, and credential tests` 0）
- **★检查点是"入口清单"，不是"运行按钮"**：策略在保存、发布、运行时检查，也检查 **agent 在配置或聊天里用工具**、**CLI 导入**、**源码控制拉取**、**凭据测试**。→ 判据：只挡界面里点运行＝摆设；**把所有能产生执行的入口列成清单，一个不漏**（尤其 agent 与 CI 这两条旁路，是绕开治理最常见的路）。
- **★拒绝要指路，不是一句"禁止"**：被拦的节点在搜索里带锁图标、详情变只读；发布或运行时直接拒，并 `lists each blocked node with a link to find it`。→ 判据：**拒绝信息里必须含"改哪里"**，否则用户只能瞎试或找管理员，治理成本全转到人身上。
- **★每次拦截都发审计事件**：`Every block also sends an audit event` 到日志外发目的地。→ 判据：**静默拦截查不出"谁在反复试探"**；拦截日志是发现内部绕行企图的唯一线索。
- **★三态规则 + 层级优先**：规则是 allow / deny / delegate 的有序列表加默认动作；实例先评——`A deny there is final`（项目不能覆盖），allow 才交给项目决定（项目只能更严），delegate 默认拦、项目可显式放行。→ 判据：这就是"**默认拒绝 + 显式放行 + 上层可一票否决**"的写法；把默认设成 allow，等于所有治理都靠有人主动去关。
- **★写策略是"读版本-整份写回"的乐观锁**：`GET` 读当前策略与 `version`，`PUT` 整份带回 `including the version you read`，约一秒生效。→ 判据：**策略这类全局文档必须带版本号写回**，否则两个人同时改，后写的把先写的静默吞掉。
- **与 `si-safety-governance` 既有"节点/凭据策略"条分工**：既有条管策略的内容口径；本条管**检查点覆盖面、拒绝可定位、拦截审计与并发写入**，重叠约 30%、独有增量 >60%。
- **提升层**：工作流（策略落地的入口清单）／工具（版本化 PUT）／可复用 Skill（策略上线检查单：入口全覆盖 → 拒绝带定位 → 拦截留审计 → 版本化写入 → 默认拒绝）。触发词：node type policy、delegate、a deny there is final、CLI imports source control pulls credential tests、each blocked node with a link、audit event per block、version you read。

## r1292B-2 · 凭据治理的六步闭环与分档退出码：执行型引用默认拒绝、计划落文件、绝不本地回退（来源：OpenClaw `cli/secrets` 正文 15,073 字符，2026-12-13 r1292B 实拉；逐串命中 `audit --check returns 1 on findings` / `Unresolved refs return 2` / `rejects exec-containing plans unless --allow-exec` / `refuses without a local fallback`；全库 上述四条均 0）
- **★固定六步闭环，不许跳步**：`audit --check` → `configure --plan-out <文件>` → `apply --dry-run` → `apply` → 再 `audit --check` → `reload`。→ 判据：**凭据整改必须是"查-出计划-验计划-执行-复查-生效"**；直接从"查"跳到"改"，中间没有任何可审的中间态。
- **★计划写成文件，而不是存在内存里**：`configure --plan-out` 输出一份 JSON，下一步 `apply --from` 读它；干跑只验证、默认**跳过执行型检查**，写模式遇到含 exec 的计划直接拒，除非显式 `--allow-exec`。→ 判据：**"会执行命令的凭据来源"是单独一档风险**，默认关、要开必须点名，且干跑与写两处都要点名。
- **★退出码分档，专供门禁**：有发现返回 1；有未解析引用返回 2（**不论是否加 --check**）；存储校验与披露策略失败返回 2；取名不存在返回 3。→ 判据：**"配置有问题"和"根本没解析出来"必须是不同码**，否则 CI 里一个 1 就分不清是该改配置还是该补凭据。
- **★活着的网关不可用就拒绝，绝不本地回退**：`If the running Gateway is older or cannot be reached, the command refuses without a local fallback`——要更新或停掉那个网关再重试。→ 判据：**状态所有者不在场时，宁可拒绝写**；偷偷写本地库会造成"两份真相"，而其中一份永远不会再被读。
- **★保存成功但刷新失败：报已保存，不回放写**：写操作若在保存后刷新配置引用失败，错误里明确"已保存"并指你去 `reload`，而不是把整笔写重放一遍。→ 判据：**写与生效是两个事务**，失败回包要说明"哪一步成了、下一步做什么"，重放只会产生重复副作用。
- **★出站替换要先绑精确主机**：secret 的出站替换在每个 secret 至少有一个精确允许主机之前被阻断，用可重复的 `--allow-host` 绑定或替换；这个纯策略形式不问、也不替换现有值。→ 判据：**密钥能被用在哪里，必须在用之前写明**；只写"能读"不写"能发到哪"，等于给出了外带通道。
- **与 `si-safety-governance` 既有「凭据三向分离」「审批授权作用域」条分工**：那两条管"谁能看见、谁能跑、授权怎么撤"；本条管**整改闭环、执行型来源的门、退出码分档、所有者缺位时的拒绝、出站主机白名单**，重叠约 25%、独有增量 >70%。
- **提升层**：工作流（凭据整改的六步闭环）／工具（audit/apply/reload 与退出码）／可复用 Skill（凭据整改检查单：先查 → 计划落文件 → 干跑 → 点名放行 exec → 执行 → 复查 → 重载 → 绑出站主机）。触发词：secrets audit --check、plan-out、--allow-exec、exit 1/2/3、no local fallback、--allow-host。

## r1321A · XPath 注入：XML 无权限模型，注入成功即读整个文档（SI · 2026-12-14 实拉，4 独立域一手交叉，3 独点；全文见 `references/r1321A_XPath注入.md`）

- **★根因=无权限模型 + 无方言差异，一次注入读全文档**：Fortify 逐字触发两条件「数据从一个不可信赖的数据源进入程序」「数据用于动态构造 XPath 查询」；输入 `1' or '1' = '1` 使 `/accounts/account[acctID='...']/email/text()` 恒真→等价 `//email/text()`，绕过「只返回已认证用户条目」。CyberStrikeAI-SRC 逐字「XPath 是 W3C 标准语言、无方言差异、无权限模型——一旦注入成功即可读取整个 XML 文档（无 GRANT/REVOKE），危害面远超 SQL 注入」。→ 判据：**漏洞面由无权限模型决定，不由 payload 复杂度决定**；与 XXE(r820A) 分工=XXE 走 DTD/实体读文件+SSRF，本条走查询逻辑被拼改越权读节点；与 SQLi(r900A) 分工=SQL 有权限模型 XPath 没有。
- **★盲注是主战场：无 UNION、无 schema 泄露，靠布尔/二分逐字符外带**：CyberGlossary 逐字示例 `substring(//secret,1,1)='a'` 布尔盲注、`//user[name/text()='admin' or '1'='1' and password/text()='x']` 认证绕过；CyberStrikeAI-SRC 列四法（二分/字符集二分/位运算/超时外带/OAST）+ XPath 1.0/2.0/3.1 差异 + XQuery 面（BaseX/eXist/MarkLogic）+ SAML/SSO 的 XSW 签名包装滥用。→ 判据：**比 SQLi 更依赖盲注**——没有 information_schema 可枚举，只能布尔/时间 oracle 逐位重建。
- **★防御=参数化 API 优先，转义是退路且须配白名单**：Fortify/CyberGlossary 共同建议参数化 XPath API（变量绑定）+ 严格白名单 + 敏感查询迁出 XML 存储。实操坑：XPath 不像 SQL 有普及的 prepared statement，很多库只能手工把 `'` 双写成 `''`，但 `substring()/string-length()/contains()` 仍是攻击面，只转义引号挡不住布尔盲注。→ 判据：**「转义引号」≠「已参数化」**；与 §r820A XXE（禁 DTD/外部实体）是两道独立的门。
- **提升层**：工作流（XML/SOAP 后端输入信任边界）/ 工具（XPath 变量绑定检查单）/ 可复用 Skill（XPath 注入审计：拼接点→盲注 oracle→参数化/白名单）。触发词：XPath 注入、XPath Injection、CWE-643、XML 注入、布尔盲注、XQuery 注入、无权限模型。来源=Fortify VulnCat 官方 WebFetch200 + CyberGlossary 中文 + GitHub CyberStrikeAI-SRC v3.0 + CSDN aisec.blog，4 独立域均 2026-12-14。

## r1325A · LDAP 注入/CWE-90：filter 与 DN 是两套相反的转义上下文（SI · 2026-12-14 实拉，OWASP 官方全文 + SentinelOne + AWS CodeGuru 多独立域一手交叉，3 独点；全文见 `references/r1325A_LDAP注入.md`）

- **★根因=特殊元素未中和 + 缺少参数化接口，与 SQLi 同源但目标是目录服务**：OWASP 官方逐字 LDAP injection 源于「inadequate input sanitization and validation」，手法类似 SQL Injection 但目标是管控组织访问权限的目录服务（AD/OpenLDAP）。两个高发因子逐字：①「The lack of safer, parameterized LDAP query interfaces」②「The widespread use of LDAP to authenticate users to systems」。认证绕过典型=`(&(uid=admin)(password=*))` 靠通配符把条件钉成恒真；Blind LDAP 靠布尔 oracle 逐字符外带目录内容。→ 判据：**漏洞面由「拼 filter 字符串」这一动作决定，不由 payload 复杂度决定**；与 SQLi(r900A) 分工=SQL 有权限模型与普及参数化，LDAP 多数库只有转义函数。
- **★两套转义规则方向相反，最易误判处**：OWASP 逐字「LDAP distinguished names and LDAP search filters require different escaping rules, defined by RFC 4514 and RFC 4515, respectively」。Search filter 须转义 `* ( ) \ NUL` 五个（RFC4515 转 `\XX`）；DN 须转义 `\ # + < > , ; " =` 加首尾空格，而 `* ( ) . & - _ [ ] ~ | @ $ % ^ ? : { } ! '` 在 DN 中合法、**不需转义**。→ 判据：**同一字符在两种上下文结论相反**（`*` 在 filter 是注入元字符、在 DN 是合法字符）；报「做了 LDAP 转义」必须问是 filter 还是 DN，用错函数等于没防。
- **★防御=上下文对应编码器优先，绑定认证不替代 filter 转义**：OWASP 主防御逐字「Escape all variables using the right LDAP encoding function」+ 用框架自动转义；ESAPI `encodeForLDAP`/`encodeForDN`、.NET `Encoder.LdapFilterEncode`/`LdapDistinguishedNameEncode` 分上下文；参数化 filter 用占位符 `{0}` 传值 `(&(uid={0})(objectClass=person))`；附加纵深=最小权限 binding account + allow-list 输入验证。★易误判：OWASP 明确「Authenticated LDAP bind ... it does not prevent user input from changing a search filter constructed by the application」——绑定成功只建立授权态不挡 filter 注入；空口令 bind 是 unauthenticated bind 不证明身份。→ 判据：**绑定认证与 filter 转义是两道独立的门**，只做其一不算治理。
- **提升层**：工作流（LDAP/AD 输入信任边界审查）/ 工具（filter vs DN 转义上下文检查单）/ 可复用 Skill（LDAP 注入审计：拼接点→通配符/盲注 oracle→上下文对应编码器或参数化）。触发词：LDAP 注入、LDAP Injection、CWE-90、RFC4515、RFC4514、DN escaping、filter escaping、目录服务认证绕过。来源=OWASP Cheat Sheet 官方全文 WebFetch200 + SentinelOne + AWS CodeGuru detector + 真实 CVE(Liman/Shiro/SEPPmail)，多独立域均 2026-12-14。

## r1346C-4 · 日志里不放用户正文：INFO+ 只记长度、id 与哈希，原值降到 DEBUG（来源：同上 `gateway/AGENTS.md`，SHA `e131239b9e9a8f43242c2375aa095f4b4b9f37b5`；逐串命中 `Logs reach hermes debug share uploads: never log bodies, subjects, display names, addresses or phones at INFO+` / `Log len(text), an id, hash_for_log(chat_id) or redact_phone(...); the raw value goes to DEBUG`；全库 `debug share` 0 / `hash_for_log` 0）

- **★日志是会外发的产物**：诊断包（`debug share` 一类）会把日志整包上传，所以 **INFO 及以上不许出现正文、标题、显示名、地址、号码**——写日志时就要按"这段会被别人看到"来写。
- **★替代写法有三样**：正文只记 `len(text)`，对象只记 id，需要可追踪就记 `hash_for_log(chat_id)` 或 `redact_phone(…)`；**原值一律降到 DEBUG**（本地可开、外发不带）。
- **★判据**：审查一条日志行，问"这句话被上传会不会出事"；会出事就降级或改写成度量。**提升层**：工具（日志脱敏）+ 工作流（诊断包发布前检查）。与 r1346C-3 分工：那条管授权读取，本条管**写出去的文本**。
