---
name: wb-agent-native-cli
description: 把需反复点击的纯 GUI 软件封装为 agent 友好 CLI（7 阶段流水线、真软件验收、同源生成 SKILL.md）。适用：桌面软件高频操作且视觉自动化慢脆、需命令行入口。不适用：一次性点两下的操作（直接 GUI）或已有官方 API/CLI 的软件。
version: 1.17.18
display_name: 把软件变成 Agent 原生 CLI
display_name_en: Agent-Native CLI Harness
agent_created: true
module: EI
modules: EI
---

# Agent 原生 CLI 壳（Agent-Native CLI）

用于"这个活只能在某个 GUI 里点"的场景。核心判断：**能包成 CLI 就别用截图点击**——文本命令可组合、`--help` 自描述、JSON 输出免解析、结果确定可复现。

## r1069B · 包壳判据、7 阶段流水线、真软件验收、安装即被发现（来源：GitHub `HKUDS/CLI-Anything` README 82,404B `24669c9549ad`，2026-12-04 r1069B 一手 raw 实拉；逐串命中 `Making ALL Software Agent-Native` / `Structured & Composable - Text commands match LLM format and chain for complex workflows` / `Self-Describing - --help flags provide automatic documentation agents can discover` / `Agent-First Design - Structured JSON output eliminates parsing complexity` / `Direct calls to real applications for actual rendering ... Zero compromises, Zero toy implementations` / `unit tests with synthetic data, end-to-end tests with real files and software, plus CLI subprocess verification of installed commands` / `Simple pip install -e . puts cli-anything-* directly on PATH. Agents discover tools via standard which commands.` / `each generated CLI now has a canonical SKILL.md`）

- **★先判"值不值得包壳"，再谈怎么包**：判据三条同时成立才做——① 这个软件/操作会被反复用到（不是一次性）；② 它没有可用的官方 API/CLI；③ 视觉自动化的失败成本高于写一层壳的成本（步骤多、界面会变、要精确参数）。→ 判据：**"GUI 能点"不是"必须点"**；一次性两次点击直接用 GUI 更快，反复十次以上的固定流程才值得包。**提升层**：工作流（工具化准入）。
- **★CLI 是 agent 的通用接口，四条设计约束缺一不可**：文本命令可组合（能管道、能链式）、`--help` 自描述（agent 能自己发现用法）、结构化 JSON 输出（免去解析屏幕文本）、确定性行为（同样输入同样结果）。→ 判据：**输出给机器看就给 JSON，给人看再加 `--format text`**；把"给人读的漂亮输出"当默认，等于让 agent 每次都要写解析器。**提升层**：工具（接口契约）。
- **★7 阶段 harness 流水线：分析代码库 → 设计命令面 → 实现 → 测试计划 → 写测试 → 文档 → 生成 SKILL.md**：每阶段都有可检查的产物，不跳阶段直接写命令。→ 判据：**命令面是设计产物，不是实现副产品**——先定"agent 要完成哪几件事、每件事对应哪条命令、参数与输出是什么"，再写代码；否则会得到一堆"内部函数直译"的命令。**提升层**：工作流（工具构建）。
- **★验收必须"真软件、真产物"，禁止 toy implementation**：三层验证——单测用合成数据、E2E 用真实文件跑真实应用产出真实产物、安装后再对命令本身做 subprocess 验证。→ 判据：**"命令跑通了"不等于"软件真干了活"**——mock 掉渲染/导出的 E2E 只能证明参数拼对了；真产物（真 PDF、真渲染图、真导出文件）才是验收对象。**提升层**：工具（验收口径）。
- **★零配置安装 + 同源 SKILL.md：装完就在 PATH 上，agent 用 `which` 能发现；CLI 与技能同仓同版**：`pip install -e .` 后命令直接可用，安装包同时携带一份 canonical `SKILL.md`（说明何时用、有哪些命令）。→ 判据：**装不上/找不到 = 等于没做**——需要用户再配 PATH、再写文档的工具，会在下一次会话里被忘掉；"安装即被发现"才是工具化的终点。**提升层**：可复用 Skill（分发形态）。
- **提升层**：工具（接口契约与验收）/ 工作流（包壳准入与 7 阶段）/ 可复用 Skill（安装即发现）。触发词：agent-native、CLI harness、--help 自描述、JSON 输出、7-phase、toy implementation、real artifact E2E、which discovery、SKILL.md generation。

## r1072B · 渲染缺口：改工程文件不等于改了画面；预览要分"可变头/不可变快照/追加轨迹"（来源：GitHub `HKUDS/CLI-Anything`·`cli-anything-plugin/HARNESS.md` 36,540B / `498f728a90ac`（经 README 82,404B `24669c9549ad` 定位真路径），2026-12-04 r1072B 实拉；逐串命中 `The Rendering Gap` / `if you use a simple tool ... it reads raw media files and ignores all project-level effects` / `The output looks identical to the input` / `Priority order for rendering: native engine → translated filtergraph → script` / `Every filter/effect in the registry MUST have a corresponding render mapping or be explicitly documented as "project-only (not rendered)"` / `session.json as the mutable current head` / `immutable bundle directories for each capture` / `trajectory.json as the append-only command-to-preview history` / `Do not treat _bundle_dir as the permanent build identity` / `compact trajectory_summary in preview live status --json`）

- **★改了工程文件，不等于画面改了——必须验证"效果真的进了渲染"**：直接改工程格式（时间线 XML、ODF、SVG）再交给简易渲染器时，渲染器只读原始素材、忽略工程级效果，**输出和输入看起来一模一样却全程无报错**。渲染路径按优先级四级：**应用原生引擎 → 把工程效果翻译成渲染器的原生语法 → 生成可手工执行的渲染脚本 → 明确标注该效果 project-only（不参与渲染）**；效果清单里每一条都必须有渲染映射或显式标注，不能默默存在。→ 判据：**"跑通"与"生效"是两件事**——最隐蔽的失败不是报错，而是输入输出一致；验收要抽首帧/中帧/末帧或统计量与源对比，跨分辨率比对时剔除黑边（竖屏进横画幅约 40% 黑像素会污染均值）。**提升层**：工具（渲染映射表）/ 工作流（效果→渲染覆盖率验收）。
- **★预览状态要拆成三件：可变头 + 不可变快照 + 追加轨迹**：`session.json` 是当前可变头（最新状态），每次 capture 落一个**不可变 bundle 目录**，`trajectory.json` 追加记录"命令→产物"的完整历史；**bundle 目录只是某次快照的路径，不是构建的稳定身份**，重放要锚定 `session 目录 + trajectory`。`status --json` 要带一份精简的 `trajectory_summary`，让 agent 不必读全量轨迹就能知道最新一次命令对应哪个产物。→ 判据：**"可回放"要求历史不可变、指针可变**——把可变头当历史，或把某次快照路径当身份，都会在第二次生成后失配。**提升层**：工作流（生成-预览-迭代的状态设计）/ 工具（预览协议与精简状态）。
- **提升层**：工具（渲染映射、预览协议）/ 工作流（效果覆盖率、可回放状态）。触发词：rendering gap、project-level effects ignored、output identical to input、native engine priority、project-only effect、session.json head、immutable bundles、trajectory.json、bundle_dir not identity、trajectory_summary。

## r1074A · agent 友好 CLI 的四条硬约束：非交互优先 · 分层 help · 失败即给正确调用 · 重试安全（来源：GitHub `cursor/plugins`·`cli-for-agent/skills/cli-for-agents/SKILL.md` 3,314B / `1cddd028d24e`，2026-12-04 r1074A 一手 raw 实拉；逐串命中 `Do not require arrow keys, menus, or timed prompts` / `fall back to interactive mode—not the other way around` / `Do not print the entire manual on every run` / `Every --help includes Examples with real invocations` / `exit immediately with a clear message and a correct example invocation, not a hang` / `Agents retry often` / `Add --dry-run (or equivalent)` / `return machine-useful data`）

- **★非交互优先，交互只能做兜底**：每个输入都必须能表达成 flag；缺 flag 才回退到交互，不能反过来（反例：`mycli deploy` 直接弹「Which environment? (use arrow keys)」）。同时接受 stdin/管道（`cat config.json | mycli config import --stdin`）并可链式（`--tag $(mycli build --output tag-only)`）。→ 判据：**"人不方便"优先于"机器不能跑"**——任何必须靠方向键/菜单/限时提示才能完成的步骤，都等于该 CLI 对 agent 不可用。**提升层**：工具（接口契约）。
- **★help 分层，例子胜过散文**：agent 是增量发现的——先 `mycli`，再 `mycli deploy --help`；不要把整本手册在每次调用时打印。每个子命令自带 `--help`，且必须含 **Examples** 真实调用（参数、默认值、可枚举值都写出来）。→ 判据：**文档的默认读者是"只看当前子命令"的 agent**；把全部命令塞进顶层输出，等于每次调用都付一遍上下文税。**提升层**：工具（自描述）/ 上下文（按需披露）。
- **★失败要快，且错误本身要能自纠**：缺必填参数立即退出，给出明确消息 + **一条正确调用示例** + 可用值来源（`Available tags: mycli build list --output tags`），不能挂起等输入。→ 判据：**报错里没有下一步调用 = agent 只能猜**；"hang 住"比"报错"更糟，因为重试也救不回来。**提升层**：工具（错误契约）。
- **★重试安全：幂等 + dry-run + 机器可读成功输出**：同一成功命令跑两次不得产生重复副作用（no-op 或显式 already done）；破坏性动作提供 `--dry-run` 预览与 `--yes/--force` 跳过确认（人类默认仍安全）；成功时输出 ID/URL/耗时等机器可用字段，别只给装饰性文本。→ 判据：**agent 的工作模式是"失败就重试"**——非幂等命令在重试下会放大破坏；把 `--force` 设成默认，等于取消人类的最后一道闸。**提升层**：工具（副作用与重试语义）。
- **提升层**：工具（接口/错误/输出契约）/ 上下文（分层 help）。触发词：non-interactive first、flag 优先、layered help、--help Examples、actionable error、幂等重试、dry-run、force、machine-readable output、resource+verb。

## r1087B · CLI 给 agent 用的四个默认值：隐式守护、双层超时、人类可读输出、危险默认要显式关（来源：GitHub `ChromeDevTools/chrome-devtools-mcp`·`skills/chrome-devtools-cli/SKILL.md` 2,930B / `91d048273d9a`，2026-12-05 r1087B 实拉；逐串命中 `the daemon starts implicitly (skip start/status/stop unless changing startup flags)` / `Tool calls time out after 180 seconds; pass --rpc-timeout=5m ... A tool's --timeout does not change this limit` / `Output defaults to Markdown; pass --output-format=json for JSON` / `Full filesystem access is on by default; pass --allowUnrestrictedPaths=false on start`）
- **★守护进程隐式启动，生命周期命令只留给"改启动参数"**：常规调用直接跑，模型不必先 `start`、不必查 `status`；`start/status/stop` 只在换 headless、换路径策略、指定 session 时出现。→ 判据：**每个任务前先起服务、后关服务，是两次纯开销调用**，还会让 agent 在"服务没起来"上反复试错。
- **★超时有两层，改一层治不了另一层**：工具自身的 `--timeout` 只管那一次操作，而 **RPC 上限 180s** 由 `--rpc-timeout=5m` 控制；长任务报超时要先判断卡在哪一层。→ 判据：**以为调大工具超时就够，结果仍在 180s 被切断**——把两层写进文档，排障才有落点。
- **★默认输出面向人读，机器格式要显式选**：默认 Markdown，`--output-format=json` 才给结构化。→ 判据：**默认值决定 agent 的第一眼体验**；默认 JSON 会把可读性成本转给每次调用，默认 Markdown 只在需要解析时付一次转换费。
- **★危险默认必须显式收紧，并在帮助里说清楚**：该 CLI 默认给**完整文件系统访问**，要限制到临时目录得 `--allowUnrestrictedPaths=false`。→ 判据：**"默认全开"型工具在 agent 手里等于把爆炸半径设为整台机器**；接进自动化前先显式传收紧参数，而不是等出事再补。
- **提升层**：工具（CLI 契约设计）/ 工作流（调用顺序与排障路径）。触发词：daemon starts implicitly、start status stop、rpc-timeout、tool timeout vs rpc timeout、output-format json、allowUnrestrictedPaths。

## r1192B-2 · 临时资源清场要独立动作 + 对端确认：清理失败与业务动作分开报（全文见 references/knowledge-base.md）
## r1222C-3 · 网站对 agent 的可达性要打分，不是靠“应该能用”（全文见 references/knowledge-base.md）
## r1239C-2 · `-p` 跑完不等于收工：退出前要等后台工作（默认 10 分钟封顶）（全文见 references/knowledge-base.md）
## r1253A-3 · 只人类能做的步骤，交给一个"向导脚本"并逐步确认；agent（全文见 references/knowledge-base.md）
## r1282C-1 · 给 agent 用的脚本要写"接口契约"：闭集参数、失败分型退出码（全文见 references/knowledge-base.md）
## r1283B-3 · 装给 agent 的是「能力简报」而非命令手册：具体应用 + 自然触发句（全文见 references/knowledge-base.md）
## r1284C-2 · 能力结论必须带壳名：同一模型换 harness 就是另一组数字（全文见 references/knowledge-base.md）
## r1285C-2 · 定时任务先定「载荷种类」再谈参数：四种载荷各走不同执行路径（全文见 references/knowledge-base.md）
## r1286A-1 · 会话选择器是「精确优先、歧义即失败」：不猜最像的那个，也不替你起服务（全文见 references/knowledge-base.md）
## r1317A-3 · 壳层承担例行工作：不要把编排缺口变成用户清单（全文见 references/knowledge-base.md）
## r1406A-3 批量生命周期命令的统一契约（去重/转义/确认/退出码/半完成）（全文见 references/knowledge-base.md）
## r1418A-4 · 手动触发有两种语义：强制跑绕过条件门，"到期跑"尊重条件门；入队不等于执行（全文见 references/knowledge-base.md）
## r1418C-1 · 执行窗口的四个边界：起点含、终点不含、`24:00` 合法（全文见 references/knowledge-base.md）
## r1419C-1 · CLI 的三条硬语义：非交互≠只读、只读有专属姿态（全文见 references/knowledge-base.md）
## r1439C-2 · 工具输出要带"可直接使用的句柄"：给符号名，别只给文本片段（全文见 references/knowledge-base.md）
## r1523C-1 · CLI + Skill 与 MCP 是两套不同的能力注入通道，按四件事选（全文见 references/knowledge-base.md）
## r1529B-1 · 把"结论达标"编成第三个退出码：0/1/2/130 四态 + 报告走（全文见 references/knowledge-base.md）
## r1531A-2 · 稀疏分页扫描要交出"停因＋续取凭据"，而不是让调用方靠空页猜到底（全文见 references/knowledge-base.md）
## r1536C-3 · 给 agent 的 CLI 有一组"不可检查就不执行"的硬边界（全文见 references/knowledge-base.md）
## r1537B-1 · 超时不是一层而是五层，且"等人/等容量"不算卡住：等待超时只停等待（全文见 references/knowledge-base.md）
## r1538C-2 · "在线"只证明连接还在，不证明人在；判断在场要区分三件事：连接、最近活动（全文见 references/knowledge-base.md）
## r1539A-3 · 会话审计要先分清"这只是最后一次运行的状态"与"它现在正在干活（全文见 references/knowledge-base.md）
## r1540A-2 · 人工步骤不是"点一下就好"：三个出口里只有"已复核"算完成（全文见 references/knowledge-base.md）
## r1540C-3 · 命令面分三类、作用域各不同：指令可链但要分清"改下一条"还是"改整个会话（全文见 references/knowledge-base.md）
## r1546B-3 · 程序化工具面的契约：cell 之间不传变量、过期 runId 不等于没执行（全文见 references/knowledge-base.md）
## r1548A-1 · 旁问通道 `/btw`：不进历史、只读工具、看不到未保存步骤（全文见 references/knowledge-base.md）
## r1549A-1 · 托管别人的 CLI：原生工具只留三个名额，且"免审批"不等于"免策略（全文见 references/knowledge-base.md）
## r1549A-3 · 失败转移要带"前传"，但动过工具的回合禁止转移（全文见 references/knowledge-base.md）
## r1549C-1 · 接管别人的会话：复制的是"可见历史"，工具上下文一律不带（全文见 references/knowledge-base.md）
## r1553C-1 · 让 agent 写"可执行配置"的正确顺序：先读参考再写码，校验分两级（全文见 references/knowledge-base.md）
## r1556C-2 · 后台化的三种"静默降级"：谁能活过重启由平台定，不是由（全文见 references/knowledge-base.md）
## r1557B-3 · 中断（Stop）的三条状态不变量：草稿不丢、未发审批留在输入框（全文见 references/knowledge-base.md）
## r1558B-1 · 运行中纠偏的三道边界：能力开关在两侧、已做的改不回来、不支持就降级成排队（全文见 references/knowledge-base.md）
## r1566B-1 · 子进程隔离"只隔离它点名的目录"：CODEX_HOME 独立而 HOME（全文见 references/knowledge-base.md）
## r1566B-2 · 运行时准入是"探针"，不是版本号：受支持版本也可能被拒，安全补丁要单独看（全文见 references/knowledge-base.md）
## r1567A-1 · 同轮重试：带"原请求 + 已完成尝试"，不重跑工具、不新增用户回合；只有（全文见 references/knowledge-base.md）
## r1567B-1 · 多段发送"成功才记账"：失败保留已成功部分（部分成功是合法终态）（全文见 references/knowledge-base.md）
## r1567C-3 · 节点/沙箱生命周期：`worker run` 退出会停掉整个沙箱，一个（全文见 references/knowledge-base.md）
## r1568B-3 · "我发出去了"分三级证据：到达本机虚拟麦克风 ≠ 对方听见 ≠ 是这一句（全文见 references/knowledge-base.md）
## r1569A-2 · 只读查询三律：不建库、归属≠披露、重置后的历史窗口要显式标注（全文见 references/knowledge-base.md）
## r1569C-1 · 多模态能力不声明就等于"只支持文本"：检索侧会直接拒绝未声明的模态（全文见 references/knowledge-base.md）
## r1569C-2 · 401 刷新后只重试一次，前提是请求体可重放：流式/一次性 body（全文见 references/knowledge-base.md）
## r1569C-3 · 批量上限只在端点文档写明时才设；本地"按到达顺序应答"的服务把索引并发降到（全文见 references/knowledge-base.md）
## r1569C-4 · 用量回调的计量口径：每次成功上游请求回调一次、在 resolve 之前（全文见 references/knowledge-base.md）
## r1570A-1 · 对外委托先立"授权信封"：分区字段＋每区硬上限，对方说什么都不扩张授权（全文见 references/knowledge-base.md）
## r1570C-4 · 插件注册按运行模式分档：能力注册必须惰性、发现路径必须零副作用（全文见 references/knowledge-base.md）
## r1571B-4 · 一个会话键一个主人：共享会话会把"取消"打到别人身上（全文见 references/knowledge-base.md）
## r1571C-3 · 唤醒只说"有消息"，回复必须由 agent 自己发出去：通知与投递是两件事（全文见 references/knowledge-base.md）
## r1572B-1 · 能力下线要"发车前拒"，不要"上路后再废（全文见 references/knowledge-base.md）
## r1616C-1 · Agent 不点 UI：能力只定义一次，UI 与 agent 共用一个（全文见 references/knowledge-base.md）
