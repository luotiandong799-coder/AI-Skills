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

## r1192B-2 · 临时资源清场要独立动作 + 对端确认：清理失败与业务动作分开报，已完成写入绝不重放（来源：raw.githubusercontent.com/jackwener/OpenCLI/main/README.md 24,207B，2026-12-09 r1192B 一手 raw 实拉；逐串命中 `Cleanup uses a dedicated action, so older extensions reject it without releasing the lease, and requires an extension acknowledgement` / `If cleanup fails or the extension is too old, a warning reports it separately from the site action` / `Retry explicit browser cleanup, or close a remaining one-shot adapter tab manually; do not repeat a completed site write` / `This opts into closing only the current lease's owned tab ... existing user pages and other sessions are preserved`）
- **★清场不是业务命令的收尾副作用，而是一条独立动作**：临时标签页/租约的关闭要走 `close` 这类专用动作，并等对端确认；老版本对端没有这个动作时会**拒绝请求且不释放租约**，不能假装清理成功。→ 判据：**"业务返回成功"不等于"临时资源已收干净"**——把清理做成隐藏收尾，失败时无人知道租约还挂着。
- **★业务结果与清理结果分开报，清理失败不回滚已完成业务**：站点动作已成功、清理失败或对端太旧时，另发一条警告；重试只重试显式清理，或让用户手动关掉残留的一次性标签页，**绝不用重跑业务动作来"顺便"清理**。→ 判据：**用重放已完成写入来修清理问题 = 把一次成功变成两次副作用**。
- **★只关本次租约拥有的临时页，用户页面与其它会话保持原样**：清场范围按 lease/owned tab 划，不能按"浏览器里所有页"划；这样清理才是可选的收尾，而不是破坏用户现场。→ 判据：**清场权限必须与创建权限同界**——谁开的临时资源谁关，未拥有的页面一律不碰。
- **与既有条目的边界**：仓库已有 r1069B 的"CLI 四约束（可组合/自描述/JSON/确定性）"、r1087B 的"隐式守护/双层超时/默认人读/危险默认显式关"与 r1070C 的"非交互优先/幂等重试/dry-run"；本条新增的是**清场独立动作、对端 ack、业务与清理分报、只重试清理不重放业务、owned-tab 边界**，重叠约 40%，独有增量 >60%。
- **提升层**：工具（清场动作与 ack 契约）/ 工作流（成功与清理分账）/ 可复用 Skill（租约边界）。

## r1222C-3 · 网站对 agent 的可达性要打分，不是靠“应该能用”（来源：DeepLearning.AI《Adapting Web Applications for AI Agents》`https://www.deeplearning.ai/courses/adapting-web-applications-for-ai-agents/`，Updated 2026-12-09，2026-12-10 r1222C 实拉；逐串命中 `score a website's agent readiness` / `identify where agents get stuck` / `measure how each change affects the score` / `WebMCP exposes website actions directly as tools` / `MCP Apps bring an interactive interface`）

- **★先给网站打 agent-readiness 分，再改**：课程方法是让 agent 在为人设计的网站上跑一个任务，看它卡在哪；给站点打 readiness 分，定位问题，改一处，再跑同一评估看分数变化。→ 判据：**“人能用”不是“agent 能用”**；没有基线分与同一任务重测，改版只是猜。
- **★发现层与操作层分开补**：AI catalogs 帮 agent 发现应用提供什么、是否该选它；agent skills 指导具体任务怎么做；WebMCP 把网站动作直接暴露为工具，让 agent 不必全靠点击和表单。→ 判据：**agent 卡住先分“不知道有这个功能”还是“知道但点不到”**；两层对应不同修法，混改会反复。
- **★授权与支付要显式，关键选择要把人拉回环**：课程覆盖 agent 代表用户行事的授权确认、支付的新做法，以及 MCP Apps 在需要用户选择或批准时把交互界面带进 agent 工作流。→ 判据：**能让 agent 操作 ≠ 能让 agent 替用户签字**；授权、支付、不可逆动作必须有独立确认面。
- **★改完要证明原任务能过**：用 coding agent 改网站，评估改动，再让最初卡住的 agent 跑原任务；能完成才算修好。→ 判据：**回归任务必须是当初失败的那一条**，换简单任务通过不算修复。
- **与既有 CLI/浏览器条目的分工**：`wb-agent-native-cli` 管“把 GUI 软件包成 CLI”；本条补**网站侧 agent-readiness 评分、WebMCP 动作即工具、MCP Apps 人在环**，是 HTTP/网页入口的另一半，重叠约 30%，独有增量 >70%。→ **提升层**：工具（WebMCP/动作暴露）/ 工作流（评分-修改-重测）/ 可复用 Skill（agent 可达性检查单）。触发词：agent readiness score、where agents get stuck、AI catalogs、agent skills、WebMCP actions as tools、agent authorization、payments、MCP Apps human in the loop、rerun the original task。

## r1239C-2 · `-p` 跑完不等于收工：退出前要等后台工作（默认 10 分钟封顶），SIGTERM 给 143 且不记录该回合，SIGINT 才是「结束回合」（来源：Claude Code《Run Claude Code programmatically》`https://code.claude.com/docs/en/headless.md` 5,346 词，2026-12-11 r1239C 本轮实拉；逐串命中 `After Claude finishes its turn and stdin has closed` / `10 minutes of continuous idle waiting` / `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_M` / `Nothing reads the output any more` / `Claude Code exits with code 143` / `To end the turn instead, send SIGINT` / `can exit with code 0 before the command finishes` / `BASH_DEFAULT_TIMEOUT_MS`）

- **★回合结束后进程可能仍开着：等的是后台工作**：标准输入关闭、回合结束后，`claude -p` 会继续等它启动的后台命令、后台子代理与工作流、Monitor watch、待唤醒的 `/loop`；**默认连续空等 10 分钟**就停掉剩余工作并**丢弃部分结果**，用 `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS` 改上限。判据：脚本里判断「跑完」要以**进程退出**为准，别把最后一条 stdout 当完成信号。
- **★三种「结果丢了」的坑各有一个开关**：① 用 `--input-format stream-json` 且 **stdin 与 stdout 都关**，后台命令与 Monitor watch 会停，stderr 出现 `Nothing reads the output any more`——要等就持续读 stdout 到退出；② 设了 `--max-budget-usd` 且触顶，剩余后台工作**直接停**而不是等；③ 子代理的长命令在超时时转入后台，`claude -p` 可能**先以 0 退出**，命令其实没跑完——调高 `BASH_DEFAULT_TIMEOUT_MS`（超过 10 分钟的还要相应调高上限）。
- **★MCP 的后台工作不在这套等待里**：远程 MCP 任务在服务端继续跑，要接着看只能**恢复该会话**，不能当一次性 `-p` 再跑；被「自动转后台」的长 MCP 调用，其结果在运行结束时**丢失**。判据：把长 MCP 调用当异步任务处理时要显式恢复会话，别指望 `-p` 替你收尾。
- **★SIGTERM 与 SIGINT 语义不同**：SIGTERM（`kill`/进程管理器）→ 退出码 **143**，当前回合**不完成、不记录结果**，并终止仍在跑的 Bash 进程树、跑 `SessionEnd` 钩子后退出；要「结束这个回合并留下结果」应发 **SIGINT**，或用 Agent SDK 的对应调用。判据：CI 取消任务用 SIGINT；强杀用 SIGTERM 就得接受「这回合没有结果」。
- **边界**：以上是 `claude -p` / CLI 形态；Python/TypeScript SDK 的收尾语义以 Agent SDK 文档为准，不能直接套用退出码。
- **提升层**：工具（CLI 生命周期与退出码）/ 工作流（脚本化调用的收尾契约）。
- **判非**：既有 `--bare` 条目讲的是「跳过什么、信任边界」；本条讲退出阶段的等待、丢失与信号语义，重叠 <30%。
- **触发词**：claude -p 退出、10 分钟空等、PRINT_BG_WAIT、exit 143、SIGINT、Nothing reads the output、MCP 任务恢复。

## r1253A-3 · 只人类能做的步骤，交给一个"向导脚本"并逐步确认；agent 不许自己端到端跑（来源：GitHub `mattpocock/skills`·`skills/engineering/wizard/SKILL.md`（SHA `c4294ad8`，2026-12-12 r1253A 经 GitHub MCP 实拉；逐串命中 `walks a human, step by step, through a manual procedure` / `opens each URL, says exactly what to click and copy, captures the values, writes them where they belong` / `shows how many stages are left` / `Don't run it end-to-end yourself: it opens browsers and blocks on human input. Trace it statically instead` / `ask_secret for anything secret` / `set_secret only the values CI actually needs` / `confirm before any irreversible action` / `A wizard is ephemeral by default`））

- **★把"只有人能做"的步骤固化成向导脚本，而不是每次口头重讲**：开哪个 URL、点哪几个菜单、复制哪个值、写进 `.env` 还是 CI secret——全部写成 `stage`，一屏一步、显示还剩几阶段。→ 判据：**同一个开通流程被讲第二遍就是浪费**；脚本化后，下一次是"跑脚本"而不是"再问一遍 AI"。
- **★先读仓库再定阶段，不许冷启动开问**：扫 `.env*`、README、`docker-compose*`、框架配置、`.github/workflows/*` 里的每个 `secrets.*` / `vars.*` 引用——**每一个被引用的 secret 都是向导必须产出的值**。→ 判据：**"CI 里少一个 secret"这类故障，在写阶段时就该被穷举掉**。
- **★每个值要能回答三件事才算定清楚**：人在哪里拿到它、它写到哪里（`.env` / GitHub secret / 两者 / 纯动作不产出值）、它是秘密还是公开（秘密必须走隐藏输入 `ask_secret`）。→ 判据：**说不清落点的值，最后一定落在聊天记录里**——那是最差的存放位置。
- **★库代码整块复用，只写阶段**：模板里 `STAGES` 标记以上的部分每个向导都相同（进度、确认门、跨平台开 URL、隐藏输入、幂等 `.env` upsert、`gh secret` 写入、收尾摘要），**永不手改**；agent 只负责替换阶段。→ 判据：**手改库代码会让每个向导各长一套 bug**；一致性本身就是可用性。
- **★agent 不许端到端自跑，改静态追踪验收**：向导会开浏览器并阻塞等人输入；正确做法是 `bash -n` + shellcheck + **逐条核对"阶段一列出的每个值都被捕获且落到声明的位置"、"每个 `set_secret` 名字与 CI 里的 `secrets.*` 完全一致"**。→ 判据：**"我跑过了"在需要人操作的脚本上是假证据**；静态追踪才是这里的一等验收。
- **★默认一次性，只有"要长期复用的开通路径"才入库**：一次性迁移/开通跑完即删；确需重复的，提交并 README 链接，让下一个人跑脚本而不是再问 AI。→ 判据：**把一次性脚本当资产囤积，等于给仓库加垃圾**。
- 与既有"把软件包成 agent CLI"的分工：那条是**给 agent 用的 CLI**；本条是**给人用的向导 CLI**，方向相反但同一套脚本化纪律，重叠约 20%，独有增量 >75%。
- 提升层：工具（wizard 模板与 helpers）/ 工作流（人工步骤脚本化） / 可复用 Skill（向导阶段设计法）。触发词：wizard、向导脚本、ask_secret、set_secret、幂等 upsert、静态追踪、一次性脚本。

## r1282C-1 · 给 agent 用的脚本要写"接口契约"：闭集参数、失败分型退出码、输出体积可预期（来源：agentskills.io《Using scripts in skills》`https://agentskills.io/skill-creation/using-scripts`，2026-12-13 r1282C 实拉（C 轮首次打通该站，145,474 字符总页）；逐串命中 `Use enums and closed sets where possible` / `For destructive or stateful operations, a --dry-run flag lets the agent preview what will happen` / `Use distinct exit codes for different failure types (not found, invalid arguments, auth failure) and document them in your --help output` / `destructive operations should require explicit confirmation flags ( --confirm , --force )` / `Many agent harnesses automatically truncate tool output beyond a threshold (e.g., 10-30K characters)` / `support flags like --offset so the agent can request more information when needed` / `require agents to pass an --output flag that specifies either an output file or -`）

- **★参数用闭集，别让 agent 猜**：能枚举就枚举（enum），非法值直接报错而不是"就近纠正"——agent 看不懂模糊参数时会自己编一个值出来。
- **★退出码是分型契约，不是一个布尔**：`not found` / `invalid arguments` / `auth failure` 各给不同码，并在 `--help` 里写明每个码的含义。→ 判据：agent 只能从退出码判断"该改参数、该换路径、还是该去授权"；全用 1 等于把三种修法压成一种。
- **★破坏性/有状态操作要有 `--dry-run` 与显式确认旗标**（`--confirm` / `--force`）：预览做什么、以及"必须明确说要"才真做。
- **★输出体积必须可预期**：很多 harness 超过 10–30K 字符就截断，关键信息会在结尾被剪掉。→ 判据：脚本默认给摘要或限额，提供 `--offset` 续读；输出大且不可分页时，要求显式 `--output <file|->` 由调用方选择落盘或 stdout。
- **与既有条分工**：库里"退出码"提法 543 处（含 r440B 的 0/1/2 三码稳定契约）、`--dry-run` 143 处；本条只补三条独有增量：**失败类型分码 + `--help` 声明**、**输出截断阈值下的分页/落盘契约**、**闭集参数**，重叠约 40%。
- **提升层**：工具（脚本接口设计）/ 可复用 Skill（脚本模板带 `--dry-run/--offset/--output`）。触发词：closed set、exit code 分型、`--help` 写码表、`--dry-run`、10-30K 截断、`--offset`、`--output -`。

## r1283B-3 · 装给 agent 的是「能力简报」而非命令手册：具体应用 + 自然触发句 + 暂停是合法中间态（来源：Dify Blog《How to let your agent call Dify workflows（difyctl + agent skill）》`https://dify.ai/blog/how-to-let-your-agent-call-dify-workflows-directly`，2026-12-13 r1283B 实拉（正文 9,293 字符，存档 `/tmp/r1283/B/pages/dify_call_workflows.txt`）；逐串命中 `That file isn't a command reference. It's a lightweight brief written for the agent` / `based on your current login session, to understand your app entries, recognize input fields, call workflows, and handle the pause and resume cycle` / `An agent doesn't call an abstract capability, it calls a real, existing Dify app` / `Once the workflow is built, remember its name` / `Please trigger the Daily Work Summary Review workflow for me` / `the agent queries the available apps through difyctl and locates the right Dify app instance` / `status": "paused` / `approval_channels` / `handing the final decision back to you without cutting any corners`；全库 `能力简报`/`abstract capability` 0）

- **★SKILL.md 的定位是 brief，不是命令参考**：安装命令写进技能目录的那份文件「isn't a command reference. It's a lightweight brief written for the agent」，教 agent **读本机实际能用什么**、按**当前登录会话**理解应用入口、认输入字段、调工作流、处理暂停-恢复循环。→ 判据：给 agent 的技能包正文写「场景 + 判断条件 + 该去哪里发现能力」，把参数表交给 `--help`/`schema` 在运行时发现；手册式长文会挤掉判断力，环境一变就过期。
- **★agent 只调用「真实且在位的对象」，不调用抽象能力**：原文「An agent doesn't call an abstract capability, it calls a real, existing Dify app」——工作流得先建好，且要「remember its name」，然后用一句自然话触发：「Please trigger the Daily Work Summary Review workflow for me.」，agent 再「queries the available apps through difyctl and locates the right Dify app instance」。→ 判据：接线前先确认被调对象存在并可用；调用时**给名字不给 ID**，让 agent 运行时枚举定位（ID 会随环境重建而失效）；名字要写进技能文件当稳定契约。
- **★要教的是「何时调 + 传什么」，不是「有哪些参数」**：示例里明确告诉 agent 先自己起草素材（本周进展/卡点/后续），再调工作流并「passes the drafted content into」；技能正文承载触发条件与输入内容规格，参数细节交给工具自查。→ 判据：技能里每条能力都补一句「什么情形下用」+「必须先准备好什么输入」，缺这两句的条目等于没写。
- **★暂停是合法中间态，不是失败**：跑到人工节点时返回 `{"status": "paused", "workflow_run_id": "xxxx", "approval_channels": ["console", "email"]}`，同时发通知把人拉回决策，改完意见再批准，「handing the final decision back to you without cutting any corners」。→ 判据：状态机把 `paused` 当成功态处理——记录 run id、提示去哪批、然后**等待**；不要重试、不要当成超时报错，也不要自己代签。
- **与既有条分工**：`r1074A` 管 CLI 的交互性/help/重试安全、`r1282C-1` 管脚本接口契约（闭集参数、退出码分型、输出体积）、`r1069B` 管 agent-native 与安装即被发现；本条补的是**技能包正文写什么**（简报体、命名契约、触发句、暂停态）这一层，重叠约 30%。
- **提升层**：工具（CLI 技能包的接线方式）／可复用 Skill（技能正文四件：场景触发句、对象名、输入准备、暂停态处理）。触发词：lightweight brief、not a command reference、real existing app、remember its name、trigger phrase、status paused、approval_channels、pause and resume cycle。
## r1284C-2 · 能力结论必须带壳名：同一模型换 harness 就是另一组数字，适配器只是贴壳的小补丁（来源：Hugging Face `harness-adapters-for-all` 2026-12-07，正文 44,435 字符，2026-12-13 r1284C 本轮实拉；逐串命中 `It's common to try the same model in Pi and Codex CLI and get different results` / `solved 70.8% of the 89 tasks in at least one of three attempts, compared with 56.2%` / `add harness-adapter tag in the model card`；全库 `harness-adapter` 0 命中）

- **★换壳就是换能力，比较必须锁壳**：`Each harness gives the model different prompts, tools, and ways to work through the task`，所以同一模型在 Pi 与 Codex CLI 结果不同。→ 判据：**任何"某模型能做 X%"都要写清 harness 名**；跨壳比较等于换了题目。
- **★成功口径写成"k 次中至少 1 次"**：Pi 适配器在 Terminal-Bench 2.1 的 `70.8% of the 89 tasks in at least one of three attempts`，基座 56.2%，两边都是 high effort、每次 1 小时上限。→ 判据：**报分必须同时写尝试次数、推理档与时限**，只写百分比无法复现。
- **★适配器=贴壳的小权重，不是重训**：保持 harness loop 不动，只训 LoRA，代理记录 token、verifier 判结果，推理时可单挂也可合并。→ 判据：**先试小补丁对齐壳的工具用法**，再考虑改壳或换模型；补丁成本远低于重训。
- **★产物要打可检索标签**：发布时在 model card 加 `harness-adapter` 标签，社区 ~200 个 run 靠它被找到。→ 判据：**自己产出的适配/技能也要有统一标签**，否则复用只能靠记忆。
- **与既有条分工**：本技能 `r1069B/r1072B/r1074A/r1087B` 管工具命名、能力简报与运行时枚举、`r1282C-1` 管文档站契约；本条补**壳间不可比、成功口径三要素、适配器分层与标签**，重叠约 25%，独有增量 >70%。→ **提升层**：工作流（跨壳评测口径）／可复用 Skill（能力声明模板：壳 + 尝试数 + 档位 + 时限）。触发词：same model different harness、70.8% vs 56.2%、at least one of three attempts、harness-adapter tag、LoRA adapter。
## r1285C-2 · 定时任务先定「载荷种类」再谈参数：四种载荷各走不同执行路径，轻上下文与空草稿跳过各有明确语义（来源：OpenClaw `automation/cron-jobs/payloads` 正文 83,100 字符，2026-12-13 r1285C 实拉；逐串命中 `Every job carries exactly one payload kind` / `Skip workspace bootstrap file injection` / `Skip an agent turn when its stored scratch is explicitly empty` / `Missing scratch still runs` / `Cannot combine with`；全库 `--light-context` 0 命中）

- **★一个任务恰好一种载荷，四种执行路径差别在"要不要模型"**：`--system-event`＝主会话里的普通回合；`--message`＝带模型的 agent 回合；`--command`（或 `--command-argv`）＝宿主上的 shell/进程，不过模型；`--script`＝用该 agent 工具跑的无头 code-mode 脚本。→ 判据：**先选载荷再谈参数**，用 agent 回合跑纯 shell 是烧 token。
- **★`--light-context` 关掉工作区 bootstrap 注入**：省上下文，但也意味着 AGENTS.md/记忆不再自动进上下文。→ 判据：**轻上下文只给"自包含"的定时任务**，依赖常驻规则的任务必须开。
- **★`--skip-if-scratch-empty` 只跳过"明确为空"的草稿，草稿缺失仍会跑**：`Missing scratch still runs`，可用 `--no-skip-if-scratch-empty` 关掉。→ 判据：**别把"没有草稿"当"草稿为空"**，语义反了会漏跑或白跑。
- **★覆盖项与清除项互斥，且成对存在**：`--model`/`--fallbacks`/`--thinking` 分别配 `--clear-model`/`--clear-fallbacks`/`--clear-thinking`，`Cannot combine with` 同时给值；清除后回落到上层优先级（存储的会话覆盖 → agent/default）。→ 判据：**改配置先想"回到默认"怎么走**，只加不清会越叠越死。
- **★模型覆盖必须能解析到允许的模型，否则任务以校验错误失败**：`--fallbacks ""` 表示严格单模型运行。→ 判据：**定时任务上线前先验证模型名**，别等夜里跑失败才发现。
- **与 `wb-agent-native-cli` r1285A-2、`wb-context-compressor` r1284B-2 分工**：A-2 管壳选择、B-2 管技能常驻；本条管**定时任务载荷与上下文开关语义**，重叠约 25%，独有增量 >70%。→ **提升层**：工具（cron 载荷契约）／工作流（定时任务上线检查）。触发词：payload kind、system-event vs message、light-context、skip-if-scratch-empty、clear-model。

## r1286A-1 · 会话选择器是「精确优先、歧义即失败」：不猜最像的那个，也不替你起服务（来源：OpenClaw《Resume》`docs.openclaw.ai/cli/resume` 244,753 字符，2026-12-13 r1286A 实拉；逐串命中 `an exact session key wins` / `requires a unique substring or fuzzy match across session keys, display names, and labels` / `The picker omits bare global rows because they do not identify an owning agent` / `If a query is ambiguous, OpenClaw prints the matching candidates and exits with status 1` / `resume never starts a Gateway automatically` / `--handoff cannot be combined with a positional query or --url` / `resume resolves configured Gateway auth SecretRefs`；全库 `global row` 0、`唯一子串` 0）

- **★精确键优先，其余只认「唯一匹配」**：给了 query 时，**完全一致的 session key 直接胜出**；否则要在 **session key / 显示名 / label** 三处合起来找到**唯一子串或模糊匹配**。→ 判据：**选择器可以有模糊，但结果必须唯一**，模糊只是放宽写法，不是降低标准。

- **★歧义是失败，不是「选最像的」**：命中多个时打印候选清单并 **exit 1**；一个都没命中时提示去看 picker 与 `sessions`，同样 **exit 1**。→ 判据：**失败要带下一步动作**（给候选或给替代命令），空结果最没用。

- **★裸 global 行不进选择器**：picker 会略过 `global` 这类不标明归属 agent 的条目，要接它必须写全限定键 `agent:main:global`。→ 判据：**"能列出来"不等于"能选中"**，列表与选择器是两套口径。

- **★`--handoff` 是独占目标，不与其它目标参数共存**：它自带 session key + Gateway URL，因此**不能和位置参数 query 或 `--url` 同时用**；但可以和 `--token` / `--password` / `--tls-fingerprint` 叠，且这些显式认证值仍保持最高优先级。→ 判据：**一个参数如果"权威地提供两样东西"，就把它设成互斥**，避免出现半套覆盖。

- **★目标 URL 有固定优先级链**：`--handoff` > 显式 `--url` > 环境变量 `OPENCLAW_GATEWAY_URL` > 配置 `gateway.remote.url`（仅 `gateway.mode=remote`）> 本地回环。→ 判据：**写运维脚本时按这条链排**，别在脚本里自己拼回退顺序。

- **★它从不自动起网关**：配置的网关不可用时直接报错，由人先起/修再重跑；token/password 可以是 SecretRef，命令会按 env/file/exec/store provider 解析。→ 判据：**「连接失败」与「服务没起」要分开报**，工具不替用户改系统状态。

- **与既有条分工**：`r1074A` 管 CLI 交互性/help/重试安全、`r1282C-1` 管脚本接口契约（闭集参数、退出码分型）、`r1285C-2` 管定时载荷；本条补**标识符解析契约**（精确优先、歧义即错、权威参数互斥、不隐式起服务），重叠约 25%，独有增量 >70%。→ **提升层**：工具（会话接续的选择器语义）／工作流（运维脚本的失败即指引）／可复用 Skill（选择器检查单：精确→唯一→候选→exit 1）。触发词：exact session key wins、unique substring、ambiguous exit 1、bare global row、handoff 互斥、never starts a Gateway、URL 优先级链。

## r1317A-3 · 壳层承担例行工作：不要把编排缺口变成用户清单（来源：GitHub `paperclipai/paperclip`·`rules/product-harness-responsibility.mdc`，SHA `429718158310ecfb624d860ce45f0e7563d9aa5c`，2026-12-14 r1317A 经 GitHub 工具实拉全文；逐串命中 `If the system knows the next step and can safely perform it under existing authority, the harness owns it` / `Implement routine retries, reconnection, lease maintenance and finalization in the owning service` / `Do not turn orchestration gaps into user checklists` / `Each control and detail must enable a real decision, resolve uncertainty or help use a result` / `Keep normal operation quiet` / `Never hide blockers or imply progress that has not occurred` / `Do not ask task users to certify infrastructure facts`；全库 `例行重试` 0 · `编排缺口` 0 · `用户清单` 0 · `基础设施事实` 0 · `certify` 9 处均为 EI 证书 CLI 语境）

- **★能做且有权做，就该壳层做**：重试、重连、租约续期、收尾落定属于**拥有该能力的服务**，不是用户的待办；系统知道下一步且能在既有权限内安全执行时，别把它变成"请用户确认""请用户手动重试"。→ 判据：**用户清单里出现"再点一次""确认网络"= 把内部缺口外包给了人**。
- **★每个控件都要换来一个真实决策**：一个按钮、一行详情必须让人**做出选择、消除不确定、或帮助使用结果**；内部瞬时状态与内部标识符不进默认视图。→ 判据：**只为"显得透明"而摆出来的信息 = 噪声，会稀释真正的阻塞信号**。
- **★常态要安静，阻塞不许藏**：正常运行时只给简短、有服务端观测依据的状态；**不许隐藏阻塞，也不许暗示尚未发生的进度**——假进度比没有进度更坏。
- **★不让用户为基础设施事实背书**：网络、租约、存储这些事实由系统自己取证并呈现，**不要求任务使用者去"确认"或"证明"**。→ 判据：**让用户确认基础设施 = 把系统责任转嫁给最没有证据的人**。
- **★改动范围只限被改的流程**：按本条只审"改过的流程"，**不要求顺带重设计无关部分**。→ 判据：**拿新规则去翻旧账 = 范围失控**。
- **分工**：r1286A-1 管会话选择器的精确优先与歧义即失败；本条管**壳层职责边界与默认视图纪律**，重叠约 20%。→ **提升层**：工作流（壳层职责清单）／工具（默认视图过滤与状态来源）／可复用 Skill（三问：这步系统能不能自己做、这个控件换来什么决策、用户在被要求为什么背书）。触发词：harness owns it、routine retries in owning service、orchestration gap to checklist、control enables a decision、quiet operation、no implied progress、certify infrastructure。

## r1406A-3 批量生命周期命令的统一契约（去重/转义/确认/退出码/半完成）

来源：docs.openclaw.ai 的 `cli/sessions.md` 归档与删除段，可迁移到任何批量破坏性 CLI。

**去重按首次出现顺序**：重复 key 先去掉首尾空白、再去重，**按第一次出现的顺序各处理一次**，并逐 key 回一条有序结果。

**两种输出两种转义口径**：人类可读报表要**转义 session key、路径与诊断里的终端控制字符**（防 ANSI 注入伪造输出）；JSON 输出**保留原始值**不做转义。

**确认门槛按交互性分**：交互终端只问一次；非交互与 `--json` 必须显式带确认开关，否则不动。批量脚本前先跑预检。

**失败不静默、也不全盘放弃**：任何 key 未知或操作失败都**非零退出，但仍处理其余有效 key**。

**预检不等于全量校验**：预检会逐个核对 key 并用 Gateway 事实判定（例如受保护的主会话报失败，哪怕本地配置不同），但**不跑全部生命周期检查**——某些预览结论可能与实际准入不一致，别把预检当保证。

**半完成态要能单独补**：删除已提交但 transcript 归档导出失败时，重跑同一命令**只补该 key 的待导出归档**，报 `archive_recovered` 而不是二次删除；它**不能删掉查找之后新建的会话**，且需要 Gateway 支持缺失会话守卫，老版本会直接拒绝且不删任何东西。

## r1418A-4 · 手动触发有两种语义：强制跑绕过条件门，"到期跑"尊重条件门；入队不等于执行

- **★默认的 `run` 是强制跑**：`openclaw automations run <job-id>` 会**跳过作业的 `trigger.script` 条件门**，直接执行载荷——`agentTurn` 载荷即使门会返回 `fire: false` 也会把模型叫起来。工具侧等价写法是 `action: "run", runMode: "force"`，而默认 `runMode` 是 `"due"`。
- **★要验条件门就改用 `--due`**：它尊重 `trigger.script`，也**不会让任务提前到期**；`--due --wait` 没入队就按普通"未运行"返回，被门跳过则以非零退出。
- **★`run` 成功只代表入队**：响应是 `{ ok: true, enqueued: true, runId }`——网关只是持久化预留、接进执行通道，作业可能还在等槽位；网关在派发前退出时，启动只记一条 interrupted receipt（该请求的中断收据），**不进已执行历史**。
- **★判据**：要拿 `automations runs <job-id> --run-id <id>` 看到结果才算"跑过"；"命令返回成功"≠"作业执行了"。
- **提升层**：工具（触发语义）／工作流（手动重跑与门禁验证的正确用法）。
- 触发词：force 还是 due、跳过条件门、enqueued、interrupted receipt、runId 查结果。

## r1418C-1 · 执行窗口的四个边界：起点含、终点不含、`24:00` 合法、两端相等＝空窗口

- **★半开区间**：`--active-hours-start <HH:MM>` **含**，`--active-hours-end <HH:MM>` **不含**，且 end 接受 `24:00`。跨夜窗口成立（如 22:00–06:00）。
- **★等端点＝永不运行，不是全天**：两端相同定义的是**空窗口**——想全天就别设窗口，而不是写 09:00–09:00。
- **★窗口时区与排程时区是两件事**：`--active-hours-timezone` 取 IANA 时区、`user`（默认，按配置的用户时区）或 `local`（网关主机），**独立于排程的 `--tz`**；跨时区排程时这两处会各算各的。
- **★改窗口可以只改一端，新建必须两端齐**：新建要求两个端点；编辑可只更新其中一端；清窗口用 `--clear-active-hours`，且**清与设不能同时给**。
- **判据**：报"任务没跑"前先算窗口——落在半开区间的右端点、写成了等端点的空窗口、或窗口时区被当成排程时区，是三种最常见的"静默不跑"。
- **提升层**：工具（窗口参数语义）／工作流（跨时区排班核对）。
- 触发词：执行窗口、半开区间、24:00、空窗口、窗口时区、active-hours。

## r1419C-1 · CLI 的三条硬语义：非交互≠只读、只读有专属姿态、退出码编码"有没有动过状态"（来源：docs.openclaw.ai `cli/doctor/running` 38,078 B，2026-12-18 r1419C 实拉；逐串命中 `suppresses prompts, not writes` / `For read-only diagnosis, use` / `and names the blocker; no state migrations ran` / `left deferred at final validation exit` / `pending work can still exit` / `Scripted callers must still check the process exit status`）

- **★给 CLI 封壳时必须把"交互性"与"写权限"拆成两个正交维度**：`--non-interactive` 只压提示（prompts），**不阻止写**；真正的只读要走专属姿态（`--lint` / `--json` 之类），且官方明说"普通的非交互运行也可能复制旧配置、迁移状态"。→ 判据：**把 --non-interactive 当只读用，是整个封壳里最容易踩的坑**；agent 侧要默认走只读姿态，写必须是显式请求。
- **★退出码要编码"有没有动过状态"，不是只编码"成不成功"**：`2` = 无法解析配置/定位数据库目标，**一次迁移都没跑**，并点名阻塞项；`1` = 配置非法或有必需的迁移被延后到最终校验；`0` = 跑完且没有待办。→ 判据：**同一个 `1` 里混着"检查没通过"与"该做的没做"**，封壳层要按码分流：`2` 直接停手不再重试，`1` 读完报告错再决定。
- **★"打印完成"不等于成功**：进程退出状态必须单独查，因为检查完成后仍可能崩在收尾阶段。→ 判据：**日志里的完成行与退出码是两份证据**，只读日志抓不到尾部崩溃。
- **判重**：`非交互不等于只读`、`句柄泄漏` 全库 0 命中；与既有"超时≠同意"同向，本条补 CLI 姿态维度与退出码语义。
- **提升层**：工具（CLI 封壳契约）/ 可复用Skill。触发词：非交互≠只读、只读姿态、退出码 0/1/2、阻塞项点名、完成行不等于成功。

## r1439C-2 · 工具输出要带"可直接使用的句柄"：给符号名，别只给文本片段（来源：arXiv 2612.29124《SWELSP: Symbol-Indexed Navigation for Efficient Coding Agents》，2026-12-17 提交，2026-12-19 r1439C 实拉；逐串判重 `SWELSP` 0 · `symbol ident` 0）
- **★在既有输出上加标识，不改工作流**：把 LSP 的符号标识直接注入 bash 输出，agent 拿到 `符号名` 就能取定义/引用，不必再发一轮搜索、也不必读整段窗口。作者明确指出：**只提供导航工具不等于会用**，接进原有工作流才生效。
- **★省的是"中间搜索与窗口读"**：SWE-bench Multilingual API 成本 **−10.1%~21.3%**、SWE-QA **−19.8%~29.6%**，任务性能不掉；在 openhands 里每解决任务成本低于 Serena / AiderMap。
- **判据**：设计 CLI/工具输出时问"这条结果里有没有一个能直接拿去下一步的标识"（符号、ID、行锚、URL）；只给一段文本，等于让模型再花一次钱把它变成标识。
- **提升层**：工具（输出契约）/ 工作流（探索顺序）。触发词：符号标识、句柄、LSP 注入、中间搜索、窗口读。

## r1523C-1 · CLI + Skill 与 MCP 是两套不同的能力注入通道，按四件事选，而不是按"哪个新"选（来源：WaytoAGI 转载《如何从零构建多智能体编排器》`https://www.waytoagi.com/kb/ai-agents/build-multi-agent-orchestrator`（264,780 B 页，2026-12-22 r1523C 实拉；逐串命中 `等操作注册为标准工具，并将其 JSON schema 直接注入模型 API 的原生 tools 参数` / `参数类型和必填字段依托模型的原生工具调用协议，并由约束解码提供保障。错误很少。使用 CLI 时，模型手工拼装 shell 字符串。记错标志位、引号错误，以及跳过 Skill 手册凭记忆猜命令的情况都会发生` / `在一次 Bash 调用中，模型可以把编排命令直接串进 Unix 管道……一次性扇出三个子任务。MCP 做不到这一点。每次工具调用都是独立的往返` / `只要一个智能体能运行终端……它就能立即加入编排器` / `MCP 会预先将所有已注册工具的完整 JSON schema 加载到上下文中，即使在没有发生编排的轮次也要支付 token 税。CLI + Skill 按需加载`）；全库 `Unix 管道` 0，与 §r1344C-1（工具描述归属层）非同轴）

- **★四个判别维度**：① **参数合规**——MCP 走原生 tools 参数 + 约束解码，几乎不会拼错；CLI 靠模型手拼 shell 字符串，错标志位、引号错、跳读手册凭记忆猜命令都会发生。② **管道能力**——一次 Bash 调用里能把编排命令串进 Unix 管道（`git diff | jq | for` 一次扇出三个子任务）；MCP 每次调用都是独立往返，做不到。③ **接入门槛**——只要能开终端就能接入；某些 agent 接 MCP 还需插件或手动接线。④ **常驻代价**——MCP 把所有已注册工具的完整 schema 预载进上下文，没发生编排的轮次也照付 token；CLI + Skill 按需加载。
- **★默认组合**：需要严格工具合规 → MCP；需要流水线灵活性与低上下文占用 → CLI + Skill。→ 判据：把"高频、参数复杂、需审计"的能力放 MCP；把"组合多步、天然有 CLI"的能力放 Skill 手册。
- **★CLI 路线必须有手册**：没有 Skill 手册时模型会凭记忆猜命令，这才是 CLI 方案失败的真实原因，不是 CLI 本身。→ 判据：走 CLI 却省掉手册 = 主动选择"猜命令行"。
- **提升层**：工具（能力注入通道选型）／可复用 Skill（四维选型表）。触发词：CLI+Skill vs MCP、约束解码、Unix 管道扇出、token 税、schema 预载、手册必读。

## r1529B-1 · 把"结论达标"编成第三个退出码：0/1/2/130 四态 + 报告走 stdout、进度走 stderr + 双上限取先到（来源：GitHub `openhackai/OpenHack`·`README.md`（SHA `f28a45807bf8508aabd9eca37a87c2c4ef5243e6`），2026-12-22 r1529B 经 GitHub MCP 实拉；逐串命中 `Scan exit codes are 0 for complete, 1 for failed/partial or invalid input, 2 when an open validated finding meets --fail-on, and 130 for cancellation` / `Progress goes to stderr; --json writes the final report to stdout` / `Use openhack scan . --json --fail-on high` / `Each engagement sets a time limit and a spend limit; a run stops at whichever comes first` / `The spend limit needs the model's price` / `it shows as unknown for subscriptions and for models with no published price`；全库 `--fail-on` 仅 6 处、均属"构建/评测闸门"泛称，退出码 2 = 业务结论达标这一语义 0 命中）

- **★退出码要编码"业务结论"，不只是"程序有没有崩"**：0=完整跑完、1=失败或部分完成或输入非法、**2=存在达到 `--fail-on` 阈值的有效发现**、130=被取消。判据：**CI/自动化最常问的不是"跑挂了没"，而是"该不该拦下这次合并/发布"**——把这条判断塞进文本让调用方自己 grep，等于让每个下游重写一遍解析器；给它一个专用退出码，闸门就变成一行 `if code==2: block`。与 r1419C-1（退出码编码"有没有动过状态"）、r1406A-3（批量里非零退出但继续处理其余项）分工：那两条管**副作用有没有落地**，本条管**结论够不够格拦人**。
- **★报告与进度分通道：结构化结果只走 stdout，过程日志一律 stderr**：`--json` 时最终报告写 stdout，进度写 stderr。判据：**混在一个流里 = JSON 永远解析不了**；只要有一条"正在扫描第 3/10 个文件"混进 stdout，下游 `json.loads` 就整段失败。给机器用的输出必须独占一个通道，人可以另开 `--format text`。
- **★成本与时间双上限，按"先到先停"执行，且价格未知时明说未知**：每次运行同时设时间上限与花费上限，谁先触发就停；花费上限依赖模型单价，订阅制或无公开单价的模型**花费显示为 unknown，只保留时间上限**。判据：**估不出钱就别说"有预算保护"**——写 unknown 比填一个猜的数字安全，因为猜的数字会让用户以为有闸门。
- **提升层**：工具（退出码与通道契约）/ 工作流（CI 闸门、预算闸门）。触发词：exit code 2、fail-on threshold、open validated finding、progress to stderr、json to stdout、spend limit、time limit whichever comes first、price unknown。

## r1531A-2 · 稀疏分页扫描要交出"停因＋续取凭据"，而不是让调用方靠空页猜到底 · 来源：concepts/session-tool，r1531 实拉

- **★`limit` 与 `matchLimit` 数的是两种东西**：`limit` 数源消息，`matchLimit`（1..256）数"匹配到的行"——后者会一直往前翻页直到凑够匹配数。最后一页整页保留，所以**结果可以超过目标数**；此模式下 `limit` 默认 32、单次上限 64。判据：**"我要 5 条"和"我要扫到 5 条为止"是两个预算**，API 必须能分别表达。
- **★扫描有硬预算，且预算耗尽是一个合法终点**：每次调用最多 8 次内部读、最多请求 256 条源消息、响应不超过 80 KiB，三条中任一先到就停。判据：**没有预算的分页等于一次调用把整个历史拉进上下文**。
- **★`stopReason` 是五态闭集，且只有它能回答"到底了没有"**：`target`（够了，用 `olderCursor` 继续）、`end`（确实没有更早的可见历史）、`budget`（读/消息/字节预算截断，有游标就续）、`noCursor`（没有可用游标，**即便 `hasMore` 为真也必须停**）、`reset`（历史窗口变了，结果作废并置 `windowReset`，必须回尾部重扫）。判据：**空页不等于到底**——空页仍可能有更早历史，判断"到底"只认 `stopReason === end`，不认"这次没返回东西"。
- **★游标只有一种合法用法，混用要显式禁掉**：可以从尾部开始，或把 `olderCursor` 当 `cursor` 传入；此模式不得使用 offset、更新方向的游标、`messageId`、`sessionId`、`pendingBefore`。判据：**双向游标加匹配预算会互相打架**，产品必须写明"这些参数不许同时出现"，不能靠调用方自觉。
- **★失败结果落在窗口外时，用"源消息 ID"重读，而不是"工具调用 ID"**：`scan.resultAnchors` 存的是源消息 ID；重读时用它 + 更大的 `limit` + 不带 `matchLimit`。拿 `toolCallId` 去读只会读不到。判据：**锚点必须指向"消息在历史里的位置"，而不是"这一次调用的记录"**。
- **判重**：`defaults/ci-context` §r1530A-1 管"单条锚点回读"（三元组、不传偏移、找不到返回空）；本条管**多页扫描的预算与停因语义**，重叠约 25%。全库 `matchLimit` 0 命中；`stopReason` 有 3 处，但无一条讲"五态闭集＋空页不等于到底"。
- **提升层**：工具（分页扫描 API 契约）／工作流（长历史里找活动）／可复用 Skill（分页接口验收清单）。触发词：matchLimit、limit counts source messages、last page kept whole、stopReason target/end/budget/noCursor/reset、empty page still has history、resultAnchors、windowReset。

## r1536C-3 · 给 agent 的 CLI 有一组"不可检查就不执行"的硬边界：命令形状先过关，才轮到能力设计（来源：docs.openclaw.ai `tools/exec.md`，28,157 B，2026-12-22 r1536C 实拉；逐串命中 `In every mode, including full, exec rejects commands that it cannot check` / `Control characters: carriage returns, vertical tabs, or form feeds outside quotes` / `more than 131,072 characters, or more than two shell wrappers such as bash -c inside each other. Use a script file` / `All commands, if the command parser cannot load` / `env.PATH and loader variables (LD_*, DYLD_*) are rejected on hosts` / `exec denied: executable could not be resolved` / `If the node or Gateway is not available, host=node fails. It never runs the command locally instead` / `The end of the agent's turn does not` / `limited to 64 MiB and are deleted with the conversation` / `Full output: <path>`）

- **★三类命令在"所有模式"下都被拒，包括全开**：① **引号外的控制字符**（回车、垂直制表、换页）——CRLF 要先转 LF，需要真回车就用 `printf '\r'`，Windows 接受 CRLF；② **超过 131,072 字符**，或**嵌套超过两层 shell 包装**（如 `bash -c` 套 `bash -c` 再套一层）——**改写进脚本文件**；③ **命令解析器加载不了时，全部命令被拒**。→ 判据：**包装 CLI 的第一步是保证它能被解析**，长命令一律落到脚本文件，别拼一行巨串。
- **★宿主上 `env.PATH` 与 loader 变量被直接拒**：`LD_*`、`DYLD_*` 不允许通过 `env` 注入。→ 判据：**"我自己带 PATH 进去"这条路在宿主上不存在**——要换可执行位置就写绝对路径，或改配置。
- **★`exec denied: executable could not be resolved` 是"找不到程序"，不是权限问题**：要么名字拼错，要么网关的 `PATH` 里没有——用绝对路径。→ 判据：看到这条别再调审批配置，先去验可执行文件存不存在。
- **★`host=node` 永不回落本地**：节点不可用或网关不可用，命令就失败，**不会退化成"在当前机器上跑"**。沙箱开启时 `auto` 会把命令留在沙箱里，并**按次拒绝** `host=node`/`host=gateway`（要换就改 `tools.exec.host` 或 `/exec host=...`）。→ 判据：**"执行面"要么显式指定、要么留在沙箱**，任何"就地跑一下"的降级都不存在。
- **★长任务的三个硬参数**：`yieldMs`（默认 10,000，最大 120,000）到点返回并让命令继续；**`/stop` 与 Stop 按钮会取消它，但"agent 回合结束"不会**；`awaitResults`（等结果而不是轮询，优先于 `yieldMs`，**不能与 `background: true` 并用**）；节点上的命令**永远前台**。→ 判据：**回合结束不是进程边界**，别把"下一回合"当成"命令已结束"。
- **★输出与结果的口径是写死的**：后台命令结束时 agent 会拿到新的一轮（退出码、耗时、**最后 2,000 字符**），超出部分给 `Full output: <path>`；网关宿主上的输出文件**上限 64 MiB 且随会话删除**；沙箱与节点**不产生输出文件**；不想被这些回合打断就 `tools.exec.notifyOnExit=false`，改为 `process poll` 取。→ 判据：**验收只看尾部 2,000 字符是不够的**——要判完整结果就得读那个 path。
- **提升层**：工具（拒绝清单、`yieldMs`/`awaitResults`、输出上限）／工作流（把长命令写进脚本文件、验收先读全量输出文件）／可复用 Skill（"包壳前先过形状检查"：控制字符、长度、包装层数、可解析、PATH/loader 不可注入、可执行文件可解析）。触发词：exec rejects、131,072、两层 shell 包装、CRLF、env.PATH、LD_*/DYLD_*、executable could not be resolved、host=node 不回落、yieldMs 120000、Full output path、64 MiB。

## r1537B-1 · 超时不是一层而是五层，且"等人/等容量"不算卡住：等待超时只停等待，运行超时按每次尝试重算（来源：docs.openclaw.ai `concepts/agent-loop.md`（16,192 B，2026-12-22 r1537B 实拉）；逐串命中 `agent.wait` / `Stops only the wait. The timeoutMs param overrides it` / `172800s (48h)` / `Limit for each model attempt. Each fallback gets a new limit, so the whole run can take longer` / `Model idle timeout | Cloud 120s; self-hosted 300s` / `A stream that sends data but makes no real progress stops after twice the idle time` / `cloud models stop after at most 60s of silence` / `Cron runs on loopback or private addresses have no default idle limit` / `Waiting for an approval does not count toward the agent runtime timeout. Waiting for an ask_user answer does` / `timeoutPhase: "tool_execution" means that the tool may or may not have finished` / `Waiting for a person, capacity, a tool, or a retry does not count as a stall`；全库 `timeoutPhase` 0 · `172800` 0 · `session.stalled` 0）

- **五层各管一段，改错层等于没改**：① `agent.wait` 默认 30s，**只停"等"不停"跑"**，超时后仍可拿同一 `runId` 继续等，返回只有 `runId + status:"timeout"`；② agent 运行时 `timeoutSeconds` 默认 172800s（48h），**限的是每次模型尝试**，每次 fallback 重新计时，所以整轮可能远超该值；③ 模型空闲超时：云 120s / 自托管 300s，管"多久没数据"；④ provider HTTP `timeoutSeconds` 覆盖整请求与流空闲；⑤ cron 隔离轮另有一套。
- **"还在发数据但没进展"另算一条**：流有数据却无真实推进时，按空闲时长的 **2 倍** 切断（Responses 为 15 分钟或更长）；带显式 cron 超时的云模型最多允许 60s 静默，把时间留给 fallback；**loopback/内网地址的 cron 轮没有默认空闲上限**。
- **取消与等待的边界**：取消一次运行会连它的 fallbacks 一起停；**等审批不计入运行超时，等 `ask_user` 回答计**——这一条决定了"人在环"会不会误杀长任务。
- **超时后的状态是"未知"不是"失败"**：`timeoutPhase: "tool_execution"` 表示工具可能已跑完也可能没跑，重放前必须查现状；已完成的工具结果在超时后仍留在 transcript 里。
- **卡住分三档、两分钟起报**：`session.long_running`（确实还在跑/还在等模型或工具）、`session.stalled`（有工作在跑但近期无进展）、`session.stuck`（标着忙但什么都没跑，可自动恢复）。**等人、等容量、等工具、等重试都不算 stall**；stalled 即便关掉诊断，也会在 ≥5 分钟且 3 倍告警阈值后被停。
- **无回答不等于空手而归**：模型没给答案时先**再问一次**（不许重跑工具），仍失败才判失败；纯 `NO_REPLY` 的回复不发送但同轮已发文本保留；改过文件却没跑检查时，会给一次"要么重跑检查、要么声明未测"的提醒。

## r1538C-2 · "在线"只证明连接还在，不证明人在；判断在场要区分三件事：连接、最近活动、身份归属（来源：docs.openclaw.ai `concepts/presence.md`（8,867 B，2026-12-22 r1538C 实拉）；逐串命中 `Online means connected, even with an idle tab` / `Missing activity is null, which does not mean the person is inactive` / `Devices that are not linked to a person are listed separately. Matching names or IP addresses do not link them` / `Presence is live only. It cannot tell you about devices that have disconnected` / `A VPN can make it wrong. Presence never uses GPS` / `Truncated results are identified` / `Callers need operator.read ... Scheduled runs need an owner with that access`）

- **在线 ≠ 在场**：挂着标签页也算在线；活动时间为 `null` 表示"没采到"，**不等于"人不活跃"**。→ 判据：要判断"人现在能不能回"，只能看最近活动时间本身，不能拿 online 当证据。
- **设备归属不能靠名字或 IP 猜**：未绑定到人的设备单独列出，同名同 IP 也不会自动归人；要按设备 ID 查。
- **只反映"现在连着的"**：断开的设备查不到，不能用来做"某人今天来过没有"的历史结论。
- **位置是粗粒度且有假阳性**：网络位置可能因 VPN 失真，且从不用 GPS——不要据此推断真实所在地。
- **读权限与截断要交代清楚**：查询需读权限（定时任务需属主身份），列表默认上限 50 条且截断会被标注——报"某人不在线"前先确认没被截断。

## r1539A-3 · 会话审计要先分清"这只是最后一次运行的状态"与"它现在正在干活"，再谈证据等级（来源：docs.openclaw.ai `concepts/session-tool.md`（32,055 B，2026-12-22 r1539A 实拉）；逐串命中 `\`done\`, \`failed\`, \`timeout\`, and \`killed\` describe only the last run` / `A child with \`subagentRunState: "paused"\` still has unfinished work` / `Missing fields do not prove that a session is idle` / `Filters never grant access` / `\`failuresOnly\` selects \`failed\` and \`blocked\` rows. A missing \`status\` does not mean success` / `Only \`changed\` proves a change; \`attempted\` and \`returned\` do not. File changes made by shell commands are not listed` / `Text is returned as it was saved, including tool results and any credentials in them` / `Rows can move between pages, so remove duplicates and start again at offset zero when you need a full list` / `Before you archive sessions in bulk, confirm in the history that each one is finished, and refresh the list right before you act` / `Messages that have not run yet are in \`pendingInputs\`, not \`messages\`` / `An interrupted message runs only if the user asks to continue it` / `[sessions_history omitted: message too large]`）

- **★`done`/`failed`/`timeout`/`killed` 只描述"上一次运行"**：会话列表里的终态不等于"这个会话现在没事干"；只有 `queued`/`running` 才代表当前有活在跑。→ 判据：想接手/覆盖一个会话前，先看 `queued|running`，再看 `subagentRunState: paused`（仍是未完成）；**字段缺失不等于空闲**。
- **★"在等什么"是单独一组字段**：`backgroundProcessCount`、`waitingForBackgroundProcess`、`yieldWaitReasons` 才回答"它是卡住还是在等后台"。→ 判据：把"慢"归因为模型慢之前，先读这三个；否则会把正常等待当成卡死重发任务，造成重复执行。
- **★文件操作要按证据等级读，别把"尝试过"当"改成了"**：`view: "files"` 里只有 `status === "changed"` 证明改动发生，`attempted`、`returned` 都不算；重命名看 `movePath`；**shell 命令造成的文件变更根本不在这个视图里**。→ 判据：验收"agent 改了哪些文件"必须"files 视图 + 仓库 diff"两路取并集，单看一路必漏。
- **★命令审计视图只列命令、不带输出，且"没有状态"不等于成功**：`view: "exec"` + `failuresOnly` 只筛 `failed`/`blocked`；行里 `status` 缺失不是成功标记。→ 判据：定位"哪一步失败"用它比翻全文快，但"为什么失败"还得回读该条的输出（`includeTools` 每命令最多 4,000 字符）。
- **★导出的正文是原样保存，包括工具结果里的凭据**：`sessions_history` 明确"文本按保存时的样子返回，含工具结果与其间的凭据"。→ 判据：把会话记录贴给别人/上传前必须过一遍脱敏；这也解释了为什么"只导出对话"仍可能泄露 key。
- **★待跑消息不在 messages 里，中断的消息不会自己续跑**：未执行的在 `pendingInputs`（`queued`/`cancelled`/`interrupted`），`interrupted` 只有用户明确说"继续"才跑。→ 判据：核查"我明明发了它却没做"时先查 `pendingInputs`，不是查 `messages`。
- **★要全量清单就从头重扫，并在动手前刷新**：行会在页间移动，做全量必须去重并从 offset 0 开始；批量归档前先确认每条历史确实结束、动作前再刷一次列表。→ 判据：拿一页翻到底的结果直接批量归档，会归档掉刚被重新激活的会话。
- **判重**：`engineering/wb-agent-native-cli` §r1531A-2 管**分页预算与停因**（limit/matchLimit/stopReason/resultAnchors），本条管**状态语义与证据等级**，重叠约 30%；`filter` 类"筛选不授予权限"与 r1538A-3 的"选中不等于授权"分属不同层（本处是查询接口层）。全库 `pendingInputs` 0 命中、`attempted` 0 命中。
- **提升层**：工具（会话查询接口语义）/ 工作流（交接与归档前的核查顺序）/ 可复用 Skill（会话审计清单）。触发词：last run only、subagentRunState paused、yieldWaitReasons、view exec files、changed vs attempted、pendingInputs、rows move between pages。

## r1540A-2 · 人工步骤不是"点一下就好"：三个出口里只有"已复核"算完成（来源：docs.openclaw.ai `tools/ask-user.md`（8,338 B），2026-12-23 r1540A 实拉；逐串命中 `Ready to recheck` / `The agent checks that the step worked, then continues` / `Work that needs the step stays blocked. The agent can do other work` / `Stop this task` / `Opening the link or desktop does not complete the step. A new message replaces the request without completing it. If the Gateway restarts, the step stays unfinished` / `The default timeout is 900 seconds` / `the agent gets status: "no_answer" and continues with its best judgment` / `An answer never gives the agent more permissions` / `header ... truncated to 12 characters`；全库 `Ready to recheck` 0 · `no_answer` 0）

- **★人工步骤只给三个出口**：`已就绪请复核`（agent 自己校验通过才继续）/`跳过`（依赖该步的工作保持阻塞，其他工作照做）/`结束此任务`。**打开链接或桌面本身不算完成**，用户新发一条消息也不会完成该步，网关重启后该步仍未完成。
- **★"没回答"是合法结局**：默认 **900 秒**超时或运行结束即到期，普通问题过期返回 `status: "no_answer"`，agent 按最佳判断继续——所以关键判断不能只靠一次提问兜底，必须写明拿不到答案时的默认路径。
- **★提问元数据有硬约束**：一轮 1–3 问，`id` 用 snake_case、`header` 截到 **12 字符**；不得自加"其他"选项；回答**不授予任何额外权限**，跳过是整体拒绝。
- **判重**：与 `agent-capability-assembly` §r1400B-2（可得面/降级/不加 Other/不给凭据）分工：那条管**谁能问、问不到怎么退回文本**，本条管**人工步骤的完成判据与无回答的默认路径**，重叠约 30%。
- **提升层**：工作流（人在环的三出口设计）/ 可复用 Skill（提问契约字段）。触发词：Ready to recheck、Skip keeps work blocked、Stop this task、opening link is not completion、900s、no_answer、header 12 chars。

## r1540C-3 · 命令面分三类、作用域各不同：指令可链但要分清"改下一条"还是"改整个会话"，未授权者的指令只是纯文本（来源：docs.openclaw.ai `tools/slash-commands`，28,524 B，2026-12-23 r1540C 实拉；逐串命中 `Messages with only a command` / `Send one alone to change the session, or put it before a task to change only that message` / `You can chain directives before a task` / `/exec security=... ask=... always applies only to its own message` / `/model and /<alias> change the session even when they come before a task` / `Directives from unauthorized senders are treated as plain text` / `A mistyped mode such as /queue backlog returns an error` / `Command replies stay in the session history` / `sensitive /config set and /debug set values are redacted` / `/btw and /side are not recorded` / `Overrides ... do not write to disk`）

- **★命令面三分：`Commands`（整条只有命令，网关直接处理）／`Directives`（可单独用=改会话，放在任务前=只改这一条）／`Inline shortcuts`（立即执行，模型只看见剩下的文本，且只认已授权发送者）**。判据：**同一个词放的位置决定作用域**——把 directive 塞进任务里以为改了整个会话，是这类系统最常见的手滑。
- **★两条例外必须记住**：`/exec security=… ask=…` **永远只作用于它自己那条消息**（要整会话改，走会话权限模式；单独发 `host=`/`node=` 才会持久），而 `/model` 与 `/<alias>` **即使写在任务前也改整个会话**。判据：**"能链式前置"不代表"作用域一致"**，一次链多个 directive 前先确认每个的生效期。
- **★未授权发送者的 directive 一律当普通文本处理**，拼错的模式（如 `/queue backlog`）直接报错而不是静默降级——判据：**在群里看到"命令没生效"，先查发送者授权，再查拼写**，不要当成模型没听懂。
- **★回执的留存与脱敏是分开的两条规则**：命令回执**留在会话历史里、模型大多能看见**；登录码、配对码与 `/config set`、`/debug set` 的敏感值会被**脱敏**；`/btw`、`/side` **完全不记录**。判据：**要模型后续能引用就用普通命令，要"说完不留痕"才用 `/btw`**。
- **★`/config set` 写盘前先校验、非法直接拒；`/debug set` 只在内存里改运行时读取，不落盘**（重启即失）。两者默认关闭、仅 owner 可开。判据：**临时试探用 `/debug`、要长期生效才 `/config`**，反过来会把试验值留在磁盘上。
- **提升层**：工具（命令面语义与作用域）／工作流（用 `/debug` 试、`/config` 定的两段式改配置）。触发词：three command types、directive 前置只改本条、/exec 只本消息、/model 改会话、unauthorized 当纯文本、回执留史、/btw 不记录、/debug 不落盘。

## r1546B-3 · 程序化工具面的契约：cell 之间不传变量、过期 runId 不等于没执行（来源：docs.openclaw.ai `tools/code-mode/tool-surface`，6,439 字符，2026-12-23 r1546B 实拉；逐串命中 `Variables do not carry over between cells` / `status: "waiting"` / `reason: "pending_tools" | "yield"` / `the program called yield_control(...), or a tool did not finish in time. Continue with wait and the runId` / `failed | The model sees exec failed ( , phase, no tools ran|tools may have run)` / `An expired runId does not mean that nothing happened. Check earlier results before you continue, and do not repeat the operation` / `A shell sessionId is not a runId` / `At most 64 cells can be suspended at once` / `Source code, tool arguments, and returned text are stored in session history without masking secrets` / `logging.redactPatterns applies only to logs` / `Tools never replace the built-in names catalog, MCP, API, nodes, skills, namespaces, results, store, load`）

- **★一次调用一个 cell，状态不跨 cell**：变量不会带到下一次调用，小值要放进 session store 传下去——**别假设"上一段代码里的变量还在"**，那是典型的静默错值来源。
- **★三态结果带相位，重试前先读相位**：`completed` / `waiting`（`reason` 为 `pending_tools`、`yield` 或人插话时的 `steering`）/ `failed`。失败信息里明写 **`no tools ran` 还是 `tools may have run`**——**看到"可能已执行"就不许直接重跑**，先查早前结果。
- **★runId 过期 ≠ 什么都没发生**：cell 超过 `snapshotTtlSeconds` 没有 `wait` 会过期，`wait` 返回失败；**先核对此前的结果再决定**，重复执行会产生副作用。同时最多 64 个挂起的 cell，**shell 的 `sessionId` 不是 `runId`**（前者用 `process` 工具的 `poll` 去轮询）。
- **★"必须拿到结果"要显式声明**：`awaitResults: true` 让调用挂到工具结束，省掉模型的 `wait` 轮次；**等待工具不吃时间预算，计算吃**。调 `ask_user`、请求密钥、或带 `awaitResults` 的 shell/`agents_wait` 会自动变成必需结果，**避免回合结束时把提问取消掉**。
- **★超时后返回的是进程句柄，不是失败**：cell 里的 shell 命令吃剩余预算（默认 10 秒）后转后台并返回 handle，**两分钟后还在跑的命令同样返回 handle——不要再起一遍**。
- **★工具目录与命名**：`catalog.search()` 搜全部（含 MCP），`catalog.all()` 不含 MCP（走 `MCP` 命名空间）；名字冲突按非 Code Mode 同一套规则裁决；非法字符变 `_`、非法首字符加 `tool_` 前缀；`catalog`/`MCP`/`API`/`nodes`/`skills`/`namespaces`/`results`/`store`/`load` 等保留名不被工具覆盖；程序里的 `exec()` 是 shell 工具。
- **★会话历史不掩码**：源码、工具参数、返回文本原样进会话历史，**`logging.redactPatterns` 只管日志**——所以密钥不许写进 cell 代码或参数。
- **提升层**：工具（三态与 runId 语义）／工作流（重试前的相位核对）／可复用 Skill（"副作用动作先查再跑"清单）。

## r1548A-1 · 旁问通道 `/btw`：不进历史、只读工具、看不到未保存步骤（来源：docs.openclaw.ai `tools/btw`，3,956 B，2026-12-23 r1548A 实拉；逐串命中 `The question and answer do not enter the conversation history, and a running task continues undisturbed` / `It can use read-only tools` / `Tools that change files or state are refused` / `it cannot see the task's unsaved steps` / `Usage is reported to diagnostics, not to /usage cost` / `the side question runs in a temporary Codex thread with the main thread's tools, sandbox, and approval policy` / `If the chat is too long for the model, /btw shows an error. Run /compact, then ask again` / `each question can build on your earlier side questions` / `it is cleared by Clear side chat, a session reset, a Gateway restart, or when it is idle for too long`）

- **★定位：要不要留痕是选通道的第一问**：`/btw`（别名 `/side`）只问**当前会话**的侧问，**问答都不进会话历史**，正在跑的任务不受打扰；要让答案进会话，就正常问。→ 判据：怕污染主线的"顺手一问"走侧问，需要后续引用的走普通消息。
- **★侧问是只读的**：能看到当前聊天，工具策略允许时可用**只读工具**（读文件、列目录、读网页），**改文件或改状态的工具直接被拒**；消息里的图片会带上。→ 判据：侧问里"帮我改一下"必然失败，不是权限 bug。
- **★运行中能问，但看不到未保存步骤**：任务跑到一半时侧问可用，**它看不见这一步还没落盘的中间结果**。→ 判据：别用侧问核对"刚改完但还没写盘/没提交"的东西，会得到过期答案。
- **★两处例外会推翻默认**：Codex 会话里侧问跑在**临时 Codex 线程**，带主线程的工具/沙箱/审批策略——**可写工具反而可用**，且必须先有 Codex 线程；部分 CLI 后端不支持，会报错点名后端，那就回聊天里问。会话太长时侧问报错，先 `/compact` 再问。
- **★成本账里没有它**：侧问用量进 **diagnostics**，**不进 `/usage cost`**；报账/限额推算时别把侧问当 0 成本。Control UI 的 Side chat 是**可连续追问的线程**，对本人私密、重载存活，但 Clear side chat / 会话重置 / 网关重启 / 长时间闲置都会清掉，失败的问题可 Retry。
- **判重**：`side_result`、`Side chat`、`unsaved steps` 全库 0 命中；与 r1540C-3（`/btw` 不记录、命令回执留史）分工：那条讲**回执留存**，本条讲**通道能力边界（只读/看不到未落盘/不计成本/线程生命周期）**，重叠约 30%。
- **提升层**：工具（只读工具面与例外）／工作流（侧问 vs 正问的选择纪律）／可复用 Skill（"旁问四问"：要不要留痕、要不要改东西、看不看得到未落盘、算不算成本）。触发词：`/btw`、side question、read-only tools、unsaved steps、usage cost、side_result。

## r1549A-1 · 托管别人的 CLI：原生工具只留三个名额，且"免审批"不等于"免策略"（来源：docs.openclaw.ai `gateway/cli-backends`，25,751 B，2026-12-23 r1549A 一手实拉；逐串命中 `Only these tools are accepted` / `A list replaces the default, so include WebSearch to keep it` / `WebFetch` is not offered because it would bypass `web_fetch`'s network guards` / `WebSearch` is kept only while tool policy allows `web_search` / `a permitted call runs without an approval prompt` / `Agent` offers only built-in subagent types, not custom ones in `~/.claude/agents/` or `.claude/agents/` / `sessions_yield` does not wait for descendants / `Descendants still running when the turn ends are stopped`）

- **★托管回合的工具面 = 策略过滤后的 MCP 工具 + 最多三个原生工具**：默认只保留 `WebSearch`；配 `managedNativeTools.default` / `agents.<id>` 是**整体替换**默认值——想同时留 `WebSearch` 必须显式写进数组，否则等于关掉它。只接受 `Agent` / `Workflow` / `WebSearch` 三个名字，写别的没用。→ 判据：接管别人 CLI 时先问"它支不支持精确保留/剔除工具"；`tools.fs.workspaceOnly: true` 下若后端不支持 bundled MCP 与精确工具选择，**直接拒绝启动回合**，工作区隔离根本无从谈起。
- **★WebSearch 的保留是条件式，不是配置开关**：只有工具策略允许 `web_search`、`tools.web.search` 开着、且没有钉死 provider 时才保留；一旦保留就**顶掉**托管的 `web_search`。`WebFetch` 压根不给，理由是"会绕过 `web_fetch` 的网络护栏"。→ 判据：要可审计的出网，就别把搜索外包给原生工具；护栏在托管的 `web_fetch` 上，不在对方的 fetch 上。
- **★"编排外包"有三条暗边界**：`Agent`/`Workflow` 的后代仍走 OpenClaw 的工具（不是对方那套），但 `Agent` 只认**内置**子代理类型，`~/.claude/agents/`、`.claude/agents/` 里的自定义代理不生效；`sessions_yield` **不等**后代；回合结束时仍在跑的后代**被停掉**，且它们的调用不发 `after_tool_call`。→ 判据：想靠对方的多代理跑长活，结果会是"回合结束即腰斩"。
- **★免审批 ≠ 免策略（最容易误判的一条）**：原生调用会过 `before_tool_call`（`WebSearch` 在那里显示为 `web_search`），但 exec policy 与审批**不适用**，所以**被允许的调用不会弹审批**。→ 判据：把安全网押在"弹窗会拦我"上的方案，在托管原生工具上会**静默穿透**；要拦只能写 `before_tool_call` 钩子。
- **★它的"平时能力"在托管回合里大面积失效**：Claude 自己的 settings、指令文件、auto-memory、hooks、插件、slash 命令、Chrome、Claude 专属 MCP 全部不加载；定时唤醒、建 cron、后台 shell、monitor 被禁；请求 worktree 时只建**source-only** 托管 worktree，不跑仓库 hooks 与 setup 脚本。→ 判据：别拿"它在我机器上能做"推"托管时也能做"。
- **判重**：全库 `managedNativeTools` / `historyRecovery` / `attestNativeLogin` / `notLoaded` 均 0 命中，`claude-cli` 在 SKILL.md 0 命中；与 `agent-capability-assembly` 的工具目录裁剪讲的是"我方工具暴露"，本条讲"**别人 CLI 的**原生工具在托管回合如何被削"，重叠 <20%。
- **提升层**：工具（原生工具白名单与护栏落点）／工作流（托管回合的能力预期管理）／可复用 Skill（"接管前四问"：留哪几个原生工具、WebSearch 归谁记账、worktree 会不会跑我的 hooks、审批还灵不灵）。触发词：`managedNativeTools`、`toolSearch`、`WebFetch` 不给、免审批穿透、后代不回传。
## r1549A-3 · 失败转移要带"前传"，但动过工具的回合禁止转移（来源：同上 `gateway/cli-backends`，2026-12-23 r1549A 实拉；逐串命中 `the next model receives the latest compaction summary` / `does not fall back, because another model would repeat the completed calls` / `The default is 48 hours` / `The CLI no-output watchdog stops a silent subprocess` / `Background work started inside a CLI stops with its subprocess` / `which has no run timeout by default`）

- **★转移不等于"接着聊"**：`claude-cli` 失败切到非 CLI 模型时，接手方拿到的是**最新压缩摘要 + Claude 本地 transcript 里最近几轮**，不是原始对话。→ 判据：换模型后别问"你还记得刚才吗"，它继承的是摘要与尾段，中间细节已经丢了；重要约束要在新回合里重述。
- **★动过工具的回合不许转移**：该回合调过工具、又撞上流输出上限（`CLI JSONL output exceeded`）时**不 fallback**，理由写得很直白——"另一个模型会把已完成的调用重做一遍"。→ 判据：转移前先问"这回合动过东西吗"；动过就停在原地报错给人看，**自动换模型重跑等于重复副作用**。
- **★"不限时"不等于"不会被杀"**：`agents.defaults.timeoutSeconds` 默认 48 小时、设 `0` 取消上限，但 CLI 的 **no-output watchdog 仍会杀掉静默子进程**——两个计时器各管一段，取消一个不等于取消另一个。
- **★长活要搬出回合**：CLI 里起的后台活随子进程一起死；要跑长任务就交 **detached sub-agent**（默认无运行超时）或 ACP agent。→ 判据：把 `nohup` 式期待带进托管回合，是这类任务最常见的"以为在跑其实已死"。
- **判重**：全库 `CLI JSONL output exceeded`、`no-output watchdog`、`compaction summary` + transcript 组合 0 命中；与 r1548C-2（重启盲续）分工：那条讲**重启后续跑**，本条讲**换模型时转移什么、什么不许转移**，重叠 <25%。
- **提升层**：工作流（失败转移的准入判据）／工具（watchdog 与回合超时的双层计时）／可复用 Skill（"转移三问"：动过工具吗、要不要重述约束、这活该不该搬出回合）。触发词：fallback prelude、compaction summary、CLI JSONL output exceeded、no-output watchdog、detached sub-agent。

## r1549C-1 · 接管别人的会话：复制的是"可见历史"，工具上下文一律不带（来源：docs.openclaw.ai `plugins/codex-supervision`，21,482 B，2026-12-23 r1549C 一手实拉；逐串命中 `Creates a model-locked branch from recent visible history` / `The copy keeps at most 200 user or assistant messages, 512 KiB in total, and 64 KiB per message` / `Images become [Image attachment]. Reasoning, tool calls, and tool results are not copied.` / `Codex selects the model and provider from its current native configuration, which can differ from the source's last turn.` / `notLoaded` shows as `Stored / activity unknown`, because another Codex process may be using the thread / `Offline` or `Unavailable` describes a host, not a thread / `OpenClaw cannot see other Codex processes, and a turn can still start between the check and the archive`）

- **★"续聊"是开分支，不是接上原线程**：从**最近可见历史**建一个 **model-locked** 分支，源会话既不被打断也不被归档；同一个源再续一次只会打开已有那个 Chat。→ 判据：以为"接管=继承全部状态"会踩空——它继承的是**文本**，不是进程。
- **★复制有硬顶且不求全**：最多 **200 条**消息、总量 **512 KiB**、单条 **64 KiB**（超出按标记截断）；图片降级为 `[Image attachment]`；**推理、工具调用、工具结果一概不复制**。→ 判据：接管后第一件事是**自查环境**（文件是否已改、命令是否已跑、副作用在不在），别问"你刚才做了什么"——那段没被复制过来。
- **★模型按"当场原生配置"重选**：新分支用 Codex 当前配置里的模型与 provider，**可能与源会话最后一轮不同**，且后续回合沿用该选择。→ 判据：接管前后输出风格/能力突变不是"它退化了"，是换了模型。
- **★状态词各有指向，别互相代用**：`notLoaded` 显示为 *Stored / activity unknown*（线程存在但可能被别的 Codex 进程占着）；`Offline` / `Unavailable` 描述的是**主机**、不是线程；一个主机失败不会隐藏其它主机的结果。
- **★归档是带竞态的操作**：会话处于活跃/错误态、被别的会话绑定、或无法核验其全部后代时**直接拒绝**；而且"它看不见别的 Codex 进程，检查与归档之间仍可能开新回合"。→ 判据：归档前人工确认没有别的客户端在跑，别把"检查通过"当成"没人用"。
- **★安全前提**：这类能力只该跑在**自己控制的 Gateway** 上——会话标题、工作目录、Git 分支都会泄漏项目信息。
- **判重**：全库 `model-locked` / `notLoaded` / `Stored / activity unknown` 0 命中；与 r1548A-1（旁问借用临时线程）分工：那条讲**同会话内提问**，本条讲**跨会话接管与归档**，重叠 <25%。
- **提升层**：工作流（接管前后的自查清单）／工具（状态词与上限）／可复用 Skill（"接管三查"：改了没、跑了没、模型换了没）。触发词：model-locked branch、512 KiB、`[Image attachment]`、notLoaded、archive race。

## r1553C-1 · 让 agent 写"可执行配置"的正确顺序：先读参考再写码，校验分两级，创建后必须回读执行（来源：docs.n8n.io `connect/workflow-sdk/build-with-ai.md`，7,471 B / 880 词 + `connect/connect-to-n8n-mcp-server/mcp-server-tools-reference.md` 340,509 B / 30,028 词，2026-12-23 r1553C 一手实拉；逐串命中 `Agents that skip the reference guess the syntax and loop on validation errors` / `Call it first` / `Declare the nodes first, compose the workflow last, one export default` / `Checks one node configuration against its schema` / `Checks a whole file` / `If the response has warnings or skippedGroups, repair them with update_workflow` / `Run the workflow once and read the execution with get_workflow_execution before reporting success` / `create_workflow_from_code saves the workflow but doesn't publish it`；全库 `get_workflow_sdk_reference` 0 · `skippedGroups` 0）
- **★顺序不是建议，是省回合的机制**：`get_workflow_sdk_reference`（先读一次、不带 section）→ `get_workflow_best_practices`（按技法，`list` 查有哪些）→ `search_nodes` 拿 id → `get_node_types` 拿类型与参数名 → 写文件（**先声明节点，最后组装流程，一个 `export default`**）。跳过参考的 agent 会**猜语法、在校验错误里打转**——这是原文写明的失败模式。
- **★校验分两级，别一步跳整体**：`validate_node_config` 查**单个节点**是否符合 schema；`validate_workflow` 查**整个文件**并给 `hint`。节点级先过，整体级错误才是有意义的。
- **★`warnings` / `skippedGroups` 不是成功**：创建返回里带这两项必须用 `update_workflow` 修掉；"保存成功"与"结构正确"是两件事。
- **★改已有流程用"有序部分更新"，不重写文件**：`update_workflow` 接 `operations` 数组（`addNode` / `updateNodeParameters` / `addConnection` 等），不接新文件——**改一处不该产生整份重写的 diff**。
- **★收尾动作写死为"跑一次 + 读执行"**：`create_workflow_from_code` **只保存不发布**；报成功之前必须 `get_workflow_execution` 看真实执行结果。
- **判重**：与 §r1549A-1（托管 CLI 工具名额）、§r1546B-3（cell 契约）分工——那两条管工具准入与单元状态，本条管**"用 MCP 工具写配置"的调用顺序与两级校验**，重叠 <20%。→ **提升层**：工作流（agent 写配置的标准序）／工具（两级校验与增量更新）／可复用 Skill（"先参考后写码"检查单）。触发词：get_workflow_sdk_reference、search_nodes、validate_node_config、skippedGroups、update_workflow operations、create 不发布。

## r1556C-2 · 后台化的三种"静默降级"：谁能活过重启由平台定，不是由 `background` 定（来源：docs.openclaw.ai `gateway/background-process`，288,286 B 页 / 2,005 词，2026-12-23 r1556C 实拉；逐串命中 `Ordinary commands end when the Gateway stops` / `Services started with background: true on a Linux or macOS Gateway can survive a restart` / `Commands sent to a remote node (host=node) run to completion and never create a background session` / `With host=node, background and yieldMs are ignored with a warning` / `If tool policy blocks process, exec ignores yieldMs and background and runs to completion` / `Moving to the background does not stop the timer` / `A smaller timeoutSeconds only returns the session ID earlier. It kills the command instead when awaitResults is set, on a node host, or without the ...` / `Commands receive OPENCLAW_SHELL=exec`）
- **★`background: true` 不是"永久服务"，平台才是**：普通命令**Gateway 一停就结束**；只有**在 Linux/macOS 网关上**用 `background: true` 起的服务**能活过重启**。→ 判据：**"我设了 background"不等于"它会在重启后还在"**；要常驻就直接装系统服务（launchd/systemd/计划任务），别指望 exec 会话。
- **★三处静默降级，全是"不报错、只变行为"**：① `host=node` 时 `background` 与 `yieldMs` **被忽略并只给一条警告**（节点命令跑到底、永不产生后台会话）；② 工具策略**禁了 `process`** 时，`exec` **直接忽略** `yieldMs`/`background` 跑到底——因为你没法再 poll；③ 移到后台**不会停表**，`timeoutSeconds` 照样到点杀。→ 判据：**"返回了 sessionId"与"命令不会被杀"是两件事**；先确认 `process` 可用，再谈后台。
- **★调小 `timeoutSeconds` 的语义随环境变**：默认只是**更早返回 sessionId**；但在 `awaitResults`、节点执行、或无 `process` 工具时，**它会直接杀掉命令**。→ 判据：**同一个参数在两种上下文里一个"提前返回"一个"提前杀"**，跨环境复用参数必须重判。
- **★`OPENCLAW_SHELL=exec` 是给 shell profile 的探针**：exec 起的命令带这个变量，profile 可据此**跳过交互式初始化**（如 `[[ -n $OPENCLAW_SHELL ]] && return`）。→ 判据：**别让交互式 profile 污染非交互执行**——那会让"本机能跑、agent 跑就挂"。
- **提升层**：工具（`background`/`yieldMs`/`timeoutSeconds` 的真实语义）／工作流（常驻交给系统服务、后台前先确认 `process`）／可复用 Skill（"三种降级 + 探针变量"清单）。
- **判重**：与 §r?「长任务的三个硬参数」重叠约 45%（那条讲 `yieldMs` 上限、`awaitResults` 优先、节点永远前台）；本条补的是**存活性归平台、三种静默降级、timeoutSeconds 双语义、`OPENCLAW_SHELL` 探针**，增量 ≥ 55%；全库 `survive a restart` 0。

## r1557B-3 · 中断（Stop）的三条状态不变量：草稿不丢、未发审批留在输入框、排队修正不被清（来源：docs.openclaw.ai `releases/2026.12.17`（68,535 B，2026-12-23 r1557B 一手实拉）；逐串命中 `The unsent approval stays in the composer for you to review or retry` / `restores Send without losing your draft if no new run is active` / `Queued corrections stay in place unless you cancel them` / `losing earlier context on your next message when OpenClaw saves a partial reply after you press Stop`）
- **★按 Stop 先查"还有没有在跑"，再决定收尾**：以最新历史判断——没有新运行才把按钮恢复成 Send，且**不丢草稿**；有运行则保持停止态。
- **★还没发出去的审批不进历史，留在输入框**：模型切换尚在保存时按 Stop，未发出的审批回到 composer 供复查/重试，不当作已提交。
- **★部分回复落盘不能吃掉早期上下文**：保存半截回复后，用户下一条消息仍要能看到之前的上下文；**排队中的修正**在用户主动取消前一律保留。
- **判据**：中断是"暂停"，不是"清空"——草稿、待发审批、排队修正、既有上下文四样都不许因 Stop 消失。
- → **提升层**：工作流（中断语义）/ 可复用 Skill（Stop 三不变量检查项）。触发词：Stop、restores Send、unsent approval、queued corrections、partial reply。

## r1558B-1 · 运行中纠偏的三道边界：能力开关在两侧、已做的改不回来、不支持就降级成排队（来源：docs.openclaw.ai `releases/2026.12.15`（正文 229,604 B / sha256 dac1c2eb2266dcf0，2026-12-23 r1558B 一手实拉）；逐串命中 `With a coding agent that supports live corrections, you can tell it to stick to the button while it's still working` / `If your browser queues follow-ups, choose Steer this reply` / `Images and messages to agents that don't support live corrections wait for a follow-up` / `Steering won't undo edits already made` / `The app uses its own model account, so normal usage charges can apply`）
- **★纠偏是"在跑中发一条消息"，不是停掉重开**：支持 live corrections 的 agent 才接得住；浏览器侧默认把追问排进队列，必须在 Follow-ups 里显式选 `Steer this reply`——**能力开关分两处：agent 支持 + 客户端放行**，缺一处就只是排队。
- **★纠偏只管"还没做的"，不管"已经做的"**：`Steering won't undo edits already made`。→ 判据：发纠正前先看它已经改了哪些文件，改多了就得回滚而不是纠偏。
- **★不能纠偏就老实承认是排队**：图片、以及不支持 live corrections 的 agent，一律降级成 follow-up；"我发了它就改了"是最常见的误判。
- **★工具权限与计费各自独立**：编码 agent 调你的工具走同一套权限与审批；它用自己的模型账号，费用与限流各算各的。
- **判重**：§r1258x 只把 `steering` 当作 `waiting` 的一个原因；本条讲**运行中纠偏的三道边界（能力开关 / 已做不可撤销 / 降级为排队）**，重叠约 25%。
- → **提升层**：工作流（跑中纠偏与回滚判据）／工具（客户端开关与权限面）。触发词：live corrections、steer this reply、steering won't undo、follow-up queue。

## r1566B-1 · 子进程隔离"只隔离它点名的目录"：CODEX_HOME 独立而 HOME 共享，凭证失败必须是硬失败（来源：docs.openclaw.ai `plugins/codex-harness/auth` 246,109 B HTML / 6,762 字正文，2026-12-23 r1566B 一手实拉；逐串命中 `OpenClaw sets CODEX_HOME to a directory for each agent, so config, accounts, plugins, and threads stay separate from your ~/.codex` / `The app-server otherwise inherits the Gateway's environment` / `HOME is not isolated. Commands that Codex runs, such as gh, git, and cloud CLIs, can read your user config and tokens` / `Codex can also find $HOME/.agents/skills and $HOME/.agents/plugins/marketplace.json` / `CODEX_HOME and HOME can't be removed` / `If a token refresh fails, the turn fails rather than using another credential` / `When a subscription profile reaches its Codex limit, OpenClaw records the reset time and tries the next profile in the order for the same run` / `The model and runtime don't change` / `WebSocket app-servers don't receive Gateway environment keys`）

- **★"每 agent 独立 CODEX_HOME"只是半个隔离：HOME 是共享的。**配置、账号、插件、线程按 agent 分开，但**app-server 其余环境继承网关**，而 `HOME` 不被隔离——于是 Codex 跑的命令（`gh`、`git`、云 CLI）**能读到你的用户级配置与 token**，还能发现 `$HOME/.agents/skills` 与 `$HOME/.agents/plugins/marketplace.json`。task 级隔离被"HOME 共享"打穿。→ 判据：**别把"每 agent 独立 home"当安全边界**；要收紧就显式列 `clearEnv`（例如清掉 `CODEX_API_KEY`/`OPENAI_API_KEY`），但要记住 **`CODEX_HOME` 与 `HOME` 不能从清空列表里移除**——它们不是可选项，是运行时必需品。
- **★凭证失败是硬失败，不做"换一张卡再试"：**token 刷新失败**该轮直接失败，不静默改用别的凭据**；只有"订阅额度用尽"这类**可判定**的情况才换下一个 profile，且**同一轮内模型与运行时都不变**（只换账号，不换路径）。→ 判据：**"能跑通就行"的自动降级在凭证面是危险的**——用户以为走的是 A 账号，实际花了 B 的钱；额度轮转与凭证失效必须分成两条路。
- **★轮子换了要显式迁移，隔离的 agent 看不见你的个人 Codex 家目录：**孤立 agent 不会自动用你 `~/.codex` 里的 skills/plugins，要 `migrate --dry-run` → `apply`；**凭据必须走 `--include-secrets` 且指定归属 agent**。想在同一线程上继续，先 fork（独立进程不协调对同一线程的写）。→ 判据：**"我这有现成配置"对隔离实例不成立**，迁移是显式动作、有 dry-run、有归属人。
- **提升层**：工具（clearEnv 的边界与不可移除项）／工作流（凭证失败 vs 额度轮转两条路；迁移 dry-run）／可复用 Skill（"隔离=它点名的目录，其余继承"）。
- **判重**：全库 `HOME is not isolated` 0 · `token refresh fails` 0 · `clearEnv` 0；与 §r1543B（远端节点一次性 HOME/CODEX_HOME）分工：那条讲**远端节点整机零凭据**，本条讲**同机子进程的半个隔离**，重叠约 30%。

## r1566B-2 · 运行时准入是"探针"，不是版本号：受支持版本也可能被拒，安全补丁要单独看（来源：docs.openclaw.ai `install/node-compatibility` 234,543 B HTML / 4,623 字正文，2026-12-23 r1566B 一手实拉；逐串命中 `OpenClaw checks the version and then tests SQLite in that Node executable` / `A supported version is still refused if its SQLite library is unsafe or truncates text` / `node:sqlite in Node 22.23.x, 24.15.0, 25.9.0, and 26.0.0 silently cuts text at an embedded NUL character` / `Text truncation` / `SQLite before 3.51.3, 3.50.7 (3.50.x), or 3.44.6 (3.44.x) can corrupt a database when it resets the write-ahead log` / `Installers and updates also check the engines.node range of the release being installed` / `Prerelease builds of Node 24 and 26 are rejected` / `openclaw security audit reports runtime.node_security_patch for the Node that runs the audit, which can differ from the Gateway's`）

- **★版本进了白名单也要跑一次能力测试：**准入是两步——先看版本区间（`>=24.16.0 <25 || >=26.1.0`），**再在那个可执行文件里实测 SQLite**；**受支持版本仍可能因 SQLite 不安全或截断文本被拒**（链接系统 SQLite 时尤其）。预发布版 24/26 被拒，27 的开发构建反而接受。→ 判据：**"版本对"≠"能用"**；给任何"运行时依赖"设门，都要有一句**实测探针**（写一个含 NUL 的字符串读回来比对），而不是只比对版本号。
- **★"坏"是具体到补丁号的功能缺陷，不是笼统的旧：**Node 22.23.x / 24.15.0 / 25.9.0 / 26.0.0 的 `node:sqlite` 会在**内嵌 NUL 处静默截断**文本；SQLite 低于 3.51.3 / 3.50.7 / 3.44.6 在**重置 WAL 时可能损坏库**。修复点是 24.16.0 与 26.1.0。→ 判据：排障时**按"哪一版修了什么"定位**，别用"升到最新"糊过去——升级也可能越过 `engines` 区间。
- **★安全审计报的是"跑审计的那个运行时"，不是服务的那个：**`runtime.node_security_patch` 由**执行审计的 Node** 决定，**可能与网关实际使用的 Node 不同**。→ 判据：**审计结论要绑定"被测对象"**；跨进程/跨容器审计时，先确认审计器和被审对象是不是同一个运行时。
- **提升层**：工具（探针式准入与坏版本清单）／工作流（升级前查 engines 区间、审计结果对号）／可复用 Skill（"版本门 + 能力探针"双条件）。
- **判重**：全库 `truncates text` 与 `write-ahead log` 组合 0 · `node_security_patch` 0；与既有"升级/回滚"条款（§r1505A-2 状态库升级四不）分工：那条管**数据 schema**，本条管**运行时二进制**，重叠约 15%。

## r1567A-1 · 同轮重试：带"原请求 + 已完成尝试"，不重跑工具、不新增用户回合；只有 settled 才算送达（来源：docs.openclaw.ai `plugins/sdk-agent-harness/sessions-and-results`，1,720 词，2026-12-23 r1567A 实拉；逐串命中 `params.continuation carries recovery context` / `Do not run those tools again, and do not save the continuation as another user turn` / `Only settled delivery counts as sent` / `queued, suppressed, and unknown do not, even with a message ID`）
- **★重试上下文 = 最初请求 + 已完成尝试（含工具调用与结果）**；忽略它就只能从转录里自己拼，正确性靠转录完整性。
- **★两条禁令**：已完成工具**不再执行**（副作用翻倍）；continuation **不落成新用户回合**（同一请求出现两遍会被当成强调）。
- **★投递四态**：`sent` 才算送达；`queued`/`suppressed`/`unknown` 有 message ID 也不算；dry run 与被抑制的发送**不得压制后续回复**，报错时保留部分投递证据。
- **提升层**：工具（continuation 与投递事实）／工作流（重试规程）。触发词：continuation、不重跑工具、another user turn、settled delivery、suppressed。

## r1567B-1 · 多段发送"成功才记账"：失败保留已成功部分（部分成功是合法终态）；skipQueue＝重启后不重试；交接断言抛错即停剩余发送（来源：docs.openclaw.ai `plugins/sdk-channel-plugins/message-adapter` + `status-and-media`，2026-12-23 r1567B 实拉；逐串命中 `only after a send succeeds` / `throw partialError(error) to keep the sends that worked` / `skipQueue: true means the send is not retried after a restart` / `If it throws, stop every remaining send`）
- **★记账在成功之后**：每次确认发出才 `add(source, acceptedText)`，末尾 `result()`；失败抛 `partialError` 保留已发成功的部分（用户已看到，不能回滚也不能算全成功）。
- **★任一条可见发送成功即 `visibleReplySent: true`**，不因后续失败翻回 false。
- **★`skipQueue: true`＝宁可漏也不重复**；默认不要假定"失败会自动重发"。
- **★`assertDirectAdapterHandoff` 紧贴平台请求，抛错就停止剩余发送**（发送权已被接管，继续发＝重复）。
- **提升层**：工具／工作流／可复用 Skill。触发词：partialError、visibleReplySent、skipQueue、handoff 断言。

## r1567C-3 · 节点/沙箱生命周期：`worker run` 退出会停掉整个沙箱，一个 stateDir 只跑一个节点；回收会话≠删沙箱，删 profile 不搬文件（来源：docs.openclaw.ai `gateway/openshell-workers`，1,454 词，2026-12-23 r1567C 实拉；逐串命中 `worker run stops the entire sandbox when it exits or is cancelled` / `Run only one node per state directory` / `The node may still be running` / `There is no fallback to local files` / `Reclaiming a session does not delete the sandbox or the pairing`）
- **★退出即停机**：`worker run` 退出/取消会停掉**整个沙箱**，用专用沙箱；重连不必换 join target。
- **★一目录一节点**；**cleanup 报失败先查进程再重试**（节点可能还在跑）。
- **★节点文件不同步、无本地回退、并发写不合并**：改前先读，别当云盘。
- **★退役顺序**：停写手→拷出并校验→移除 file-transfer 绑定与 `agentWorkspace`→移除配对→删沙箱与 provider；只删 profile 不搬文件。
- **提升层**：工作流／工具／可复用 Skill。触发词：worker run 退沙箱、stateDir 唯一、cleanup 失败、无本地回退、退役顺序。
## r1568B-3 · "我发出去了"分三级证据：到达本机虚拟麦克风 ≠ 对方听见 ≠ 是这一句（来源：docs.openclaw.ai `plugins/google-meet/tool-and-modes`，1,068 词，2026-12-24 r1568B 一手实拉；逐串命中 `speechOutputVerified: true means the speech reached the local virtual microphone. Ask a second participant to confirm that they can hear it` / `outputGeneration / verifiedOutputGeneration: Equal values mean the current speech, not an older one, was confirmed` / `lastOutputLoopbackCorrelation: How closely the captured audio matches the assistant speech` / `speechReady: false means OpenClaw did not send the intro/test phrase` / `the default browser capture reports Isolated browser playback` / `leave closes tabs that OpenClaw opened. It leaves your own tabs open`）
- **★三级证据别混用**：① `speechReady`（有没有真发出去）② `speechOutputVerified`（**到达本机虚拟麦克风**，仅此而已）③ 对方是否听见（**只能问第二个人**）。把 ② 当 ③ 汇报＝谎报成功。
- **★"确认过"要对得上代次**：`outputGeneration` 与 `verifiedOutputGeneration` **相等**才说明确认的是**当前这句**；不等就是在确认一句旧话（典型失败：上一句的回路信号被当成本句的）。
- **★默认浏览器采集会报 `Isolated browser playback`**——音频根本没进对方通道，此时任何"已验证"都不成立。
- **★清理只关自己开的东西**：`leave` 只关它自己开的标签页，用户自己的标签一律留着。
- **提升层**：工具（三字段判读）／可复用 Skill（回声≠送达；代次要对齐）。触发词：speechOutputVerified、outputGeneration 对齐、Isolated browser playback、只关自己开的标签。

## r1569A-2 · 只读查询三律：不建库、归属≠披露、重置后的历史窗口要显式标注（来源：docs.openclaw.ai `plugins/sdk-migration/async-transcript-and-tts`，479 词，2026-12-24 r1569A 一手实拉；逐串命中 `An absent database or unknown identity returns undefined without creating a database` / `The helper resolves ownership only. Enforce your own authorization before you disclose transcript contents` / `Includes retained historical transcript windows after the session reset to a new identity` / `getSessionEntryByIdAsync reads only current entries and is not a substitute`）
- **★查询不许建库**：库不存在或身份未知时返回 `undefined` 且**不得顺手创建**数据库——只读接口一旦带写副作用，"查一下"就把环境改坏了（也把"空"变成了"存在"）。
- **★归属 ≠ 披露权**：辅助函数只解析"这条属于谁"，**能不能把内容给对方**要自己判；把 ownership 当 authorization 是最常见的越权口子。
- **★会话重置后历史窗口仍在**：按 id 查可能带出**重置前保留的历史窗口**；只查当前条目的接口不能替代它——输出时要显式标注"含重置前历史"，别让用户以为全是新身份下的内容。
- **提升层**：工具（只读契约）／可复用 Skill（三类查询边界）。触发词：without creating a database、ownership≠authorization、retained historical windows、不是替代品。

## r1569C-1 · 多模态能力不声明就等于"只支持文本"：检索侧会直接拒绝未声明的模态（来源：docs.openclaw.ai `plugins/sdk-provider-plugins/media-and-search`，2,129 词，2026-12-24 r1569C 一手实拉；逐串命中 `mediaModalities({ model })` / `Omitting media capability means text only` / `Memory rejects unsupported configured modalities unless the user sets memory.search.multimodal.allowPartial` / `The supportsMultimodalEmbeddings({ model }) boolean is deprecated; true counts as image and audio`）
- **★能力是声明出来的，不是推出来的**：一个 embedding 模型能不能吃图片/音频，取决于它是否从 `mediaModalities` 里报出 `["image","audio"]`；**不报就是纯文本**，运行时会按纯文本处理——"模型其实支持"没有意义。
- **★声明缺失的后果是"被拒"而不是"降级"**：检索侧遇到未声明的模态会**拒绝**该配置，除非用户显式打开 `allowPartial`；所以升级模型后第一件事是补声明，否则查什么都是空。
- **★旧布尔字段已被折叠**：`supportsMultimodalEmbeddings` 返回 `true` 现在等价于"image + audio 全开"——容易把只支持图片的模型误报成也支持音频，新代码只用 `mediaModalities`。
- **落地用法**：写任何"多模态检索/索引"接入时，先读能力声明再决定送不送该模态的数据；声明里没有的类型，本地先转文本或直接跳过并记录原因，不要"试一下说不定能收"。
- **判重**：`mediaModalities` 0 命中 · `allowPartial` 0 命中 · `多模态嵌入` 7 处均为概念介绍，无"未声明即拒绝"的契约条款；重叠约 20%。**提升层**：工具（能力声明读取）／可复用 Skill（声明先于调用）。
- 触发词：mediaModalities、omitting means text only、allowPartial、deprecated boolean 等价 image+audio。

## r1569C-2 · 401 刷新后只重试一次，前提是请求体可重放：流式/一次性 body 重试等于发空包（来源：同上页，2026-12-24 r1569C 一手实拉；逐串命中 `If your handler throws a provider HTTP error for 401 token_expired, the helper refreshes the headers and retries that request once` / `Use a replayable upload body, such as the batch helper's FormData` / `Clients from resolveRemoteEmbeddingClient resolve OAuth authorization before each request. API keys and explicit authorization headers stay static` / `Pass the client's optional resolveRequestHeaders callback through batch helpers too`）
- **★重试次数写死为 1**：401/`token_expired` 触发刷新后**只重试一次**，再 401 就是真失效（凭据/权限问题），继续重试只会把限流打满。
- **★能重试的前提是 body 可重放**：上传用 `FormData` 这类可重放体；流式/一次性读取的 body 重试时已经消费完，会静默发出**空请求**——表面上"重试成功拿到了 200"，实际什么都没传。
- **★两种凭据的刷新语义不同**：OAuth 在**每次请求前**解析（可自动刷新）；API key 与显式 Authorization 头是**静态**的——别给静态 key 也套一层"刷新"逻辑，那只会重复读同一个错值。
- **★自定义头解析要一起传下去**：批处理 helper 也要拿到同一个 `resolveRequestHeaders`，否则批量通道用的是旧头。
- **判重**：`token_expired` 0 命中 · `刷新后重试` 1（无关语境）；`只重试一次` 25 处均为一般重试上限，无"刷新后仅一次 + 可重放体前提"组合。重叠约 30%。**提升层**：工具（HTTP 客户端契约）／工作流（失败分级）。
- 触发词：401 token_expired、retry once、replayable FormData、OAuth per-request vs static key。

## r1569C-3 · 批量上限只在端点文档写明时才设；本地"按到达顺序应答"的服务把索引并发降到 1（来源：同上页，2026-12-24 r1569C 一手实拉；逐串命中 `Set it only when the endpoint documents a limit for that model, such as 2048 for OpenAI or 64 for Zhipu embedding-3` / `Caps how many files memory indexes at once. Default: 4` / `Use 1 for local servers that answer in arrival order, so searches do not queue behind indexing` / `Both take a positive safe integer; invalid values are ignored` / `Neither affects provider batch jobs`）
- **★`maxInputsPerRequest` 不是"调优参数"，是"照抄文档"**：只有端点文档给出上限（OpenAI 2048、智谱 embedding-3 64）时才设；自己拍一个数要么被服务端截断，要么白降吞吐。
- **★并发默认 4 会饿死前台**：本地/单线程服务按**到达顺序**应答，索引任务排进去后，搜索请求只能排在它后面——把 `inlineIndexConcurrency` 设 **1**，让索引慢慢跑、搜索随时能插。
- **★参数会静默失效**：只接受正的安全整数，非法值**被忽略**（不是报错）；这两个参数也**不影响** provider 侧批量作业——别拿它当限流总闸。
- **落地用法**：接任何"索引/批量/embedding"服务时先问三句：端点文档写没写单请求上限？服务是不是单线程顺序应答？参数非法时是报错还是静默忽略？三个答案决定两个参数怎么填。
- **判重**：`maxInputsPerRequest` 0 命中 · `inlineIndexConcurrency` 0 命中 · `顺序应答` 0 命中；与"并发度"类泛化建议重叠约 25%。**提升层**：工具（参数语义）／工作流（本地服务排障顺序）。
- 触发词：maxInputsPerRequest、inlineIndexConcurrency、arrival order server、invalid values ignored。

## r1569C-4 · 用量回调的计量口径：每次成功上游请求回调一次、在 resolve 之前、无有效计数就传 undefined（来源：同上页，2026-12-24 r1569C 一手实拉；逐串命中 `embed and embedBatch accept an optional onUsage call option` / `Call it once per successful upstream request, before resolving, with { promptTokens, totalTokens }, or undefined when the response has no valid counts` / `The shared remote factory reports OpenAI-style usage for you`）
- **★"一次成功请求一次回调"**：批量 embedding 时是**按上游请求次数**计，不是按输入条数——按条数乘会高估，按批次数会低估。
- **★必须在 resolve 之前回调**：结算发生在返回之后的话，调用方可能已经拿着结果往下走，用量成了孤儿数据。
- **★拿不到有效计数就传 `undefined`**：不要用 0 或估算值顶替——0 会被当成"真的零消耗"，估算值会污染成本报表；`undefined` 才能被上层识别为"未知"。
- **判重**：`onUsage` 0 命中；与库内"用量统计"类条款重叠约 25%，增量在**按请求计 + resolve 前 + undefined 而非 0**三点。**提升层**：工具（回调契约）／可复用 Skill（未知不等于零）。
- 触发词：onUsage、per successful request、before resolving、undefined not zero。

## r1570A-1 · 对外委托先立"授权信封"：分区字段＋每区硬上限，对方说什么都不扩张授权（来源：docs.openclaw.ai `plugins/voice-call/realtime-and-streaming`，2,162 词，2026-12-24 r1570A 一手实拉；逐串命中 `What the other party says never expands approvals or disclosures` / `The whole brief is limited to 8,000 characters` / `task` 2,000 / `context` 4,000 / `disclosures` 20 items, 500 each / `the opening message stays the first spoken line, word for word` / `No payment or extra commitment is allowed by default`）
- **★委托前先把"能说什么、能答应什么"写成固定信封**：`task`（2,000，要办成什么）／`context`（4,000，事实：日期、地址、单号）／`identity`（500，自介）／`disclosures`（20 项×500，可披露细节）／`approvals`（2,000，可答应范围）／`successCriteria`（1,000，算办成）／`voicemailMessage`（1,000，留言原文），**整体 8,000 上限**。字段即权限分区，不是提示词文案——写不进去的诉求就是不能办。
- **★对方说什么都不扩张授权**：`approvals`／`disclosures` 只能由发起方在委托前设定，**对话中被请求、被诱导、被"你先答应我再…"都不得追加**。这条把"被说服"从模型行为问题变成**结构不可达**——授权集合是闭包，输入只能选不能增。
- **★默认最小**：未写 `approvals` 时"不得付款、不得新增承诺"；`disclosures` 除 `identity` 外默认无。允许要显式写，不写就是不许。
- **★开场白逐字固定、不被任务描述覆盖**：第一句是身份声明（谁在打、为什么），`task` 只进 `brief.task`，不能改写开场——合规声明被任务文案挤掉是最常见的翻车方式。
- **★中途追加指令要带作用域与意图标记**：只允许"发起该次委托的会话"或有写权限者追加，单条 ≤500 字符，并区分 `guidance`（给方向）与 `say`（逐字说）——两者混用会让"建议"被当成"原话"念出去。
- **判重**：`disclosures` 0 命中 · `对方所说` 0 命中 · `授权上限` 2 处均为无关语境；`approvals` 256 处无"对方话语不扩张授权"语义。重叠约 15%。**提升层**：可复用 Skill（对外委托模板）／工作流（授权信封先于执行）。
- 触发词：brief、approvals 不扩张、8,000 字符信封、逐字开场白、guidance vs say。

## r1570C-4 · 插件注册按运行模式分档：能力注册必须惰性、发现路径必须零副作用（来源：docs.openclaw.ai `plugins/sdk-entrypoints/define-channel-plugin-entry`，556 词，2026-12-24 r1570C 一手实拉；逐串命中 `Callbacks run per registration mode` / `registerCapabilities ... Inert capability providers, without sockets, clients, workers, or services` / `In "tool-discovery", OpenClaw skips registerChannel and setRuntime. It calls registerFull, then registerCapabilities.` / `Discovery can import your plugin entry and channel module. Keep top-level imports free of side effects.` / `configSchema can be a function. It runs once, on first access.` / `setRuntime ... Every mode except "cli-metadata" and "tool-discovery"`）
- **★注册分四种模式（`cli-metadata` / `discovery` / `full` / `tool-discovery`），每个回调只在该跑的模式里跑**：拿帮助只要 CLI 描述符，不该拉起 runtime；工具发现只要工具与能力清单，不该建连接。把注册当成"总是全量初始化"，等于让 `--help` 付一遍启动成本。
- **★能力注册必须惰性**：`registerCapabilities` 里只许登记**惰性能力提供者**，不得建 socket、client、worker、service——它会在最轻的 `tool-discovery` 路径上被执行，一次建连就把"发现"变成"启动"。
- **★发现会 import 你的入口模块**：**顶层 import 必须零副作用**——不在模块顶层连库、读文件、起定时器；这些动作一律挪进回调。
- **★`configSchema` 可以是函数，只求值一次、在首次访问时**：把校验成本推迟到真有人读配置，而不是加载即校验。
- **★`setRuntime` 在除 `cli-metadata` 与 `tool-discovery` 外的模式跑**；`tool-discovery` 下 `registerChannel` 与 `setRuntime` 都被跳过——所以不能把"注册通道"当兜底路径来放初始化逻辑。
- **判重**：`registerCapabilities` 0 · `registerFull` 0 · `注册模式` 2 处讲路由秩的可替换实现 · r859B 已覆盖 CLI 描述符/`machineOutput`/manifest 完整性但不含模式分档。**提升层**：工具（插件入口契约）／工作流（发现路径零副作用）。
- 触发词：registration mode、registerCapabilities inert、top-level imports no side effects、configSchema lazy once。
## r1571B-4 · 一个会话键一个主人：共享会话会把"取消"打到别人身上（来源：docs.openclaw.ai `cli/acp`，1,461 词，2026-12-24 r1571B 一手实拉；逐串命中 `If several clients share one session key, events and cancellation can reach the wrong client` / `A new bridge session runs in the absolute cwd the client sends ... A session selected by key or label keeps its existing directory` / `--url does not reuse saved or environment credentials` / `Tool calls and interruption notices are not replayed` / `--token and --password can be visible in local process listings` / `A SecretRef that cannot be resolved stops authentication`）
- **★取消必须有唯一属主**：多个客户端共用一个会话键时，**事件与取消会投到错的客户端**。默认给每个客户端一条隔离会话（`acp-bridge:<uuid>`，可回收），比事后加锁便宜。
- **★目录随会话身份走，不随客户端走**：新建桥会话跑在客户端发来的**绝对 cwd**（在网关主机上，受该主机 workspace 与 `operator.admin` 策略约束）；按 key/label 选中的会话**保留它原有目录**。换客户端不能换目录——这是防"借连接改工作区"的硬边界。
- **★显式地址切断隐式凭据**：传 `--url` 时不复用已保存或环境凭据，必须同时给 token/password（`logs` 页同款语义）。这条挡住了"指向自己的服务器却带着生产令牌"。
- **★凭据优先走文件**：`--token` / `--password` 会出现在本机进程列表里；优先 `--token-file`/`--password-file` 或环境变量。`SecretRef` 解析失败**直接中止认证**，不降级为匿名。
- **★重放是部分还原，不能当事实源**：`resume` 不重放历史；`loadSession` 只重放用户文本、助手文本与思考，**工具调用与中断通知不重放**。拿重放结果判断"当时做了什么工具调用"必然错。
- **★要"必须已存在"就给显式开关**：`--require-existing` 在 key/label 不存在时直接失败，避免客户端以为接上了旧会话、实际起了一条新会话。
- **判重**：`取消` 同族 6 处均为"取消要可中断、要能收敛"，未涉及"取消投错客户端" · `session key` 3 处为键格式说明 · `--url` 0 命中 · `resume 不重放` 0 命中。重叠约 15%。**提升层**：工作流（多客户端接入）／可复用 Skill（会话属主与目录归属）。
- 触发词：session key 属主、cancellation 串台、cwd 随会话、--url 不复用凭据、resume 不重放工具调用、--require-existing。
## r1571C-3 · 唤醒只说"有消息"，回复必须由 agent 自己发出去：通知与投递是两件事（来源：docs.openclaw.ai `channels/raft`，542 词，2026-12-24 r1571C 一手实拉；逐串命中 `The agent is told that messages are waiting, not what they say, so it reads and answers them with the CLI` / `OpenClaw does not send the agent's final text to Raft. The agent must use the Raft CLI to reply` / `The plugin does not store Raft credentials; the Raft CLI keeps that authentication in its own profile` / `Each wake starts one agent turn` / `A wake arrives but no Raft response is sent ... The agent did not use the Raft CLI`）
- **★唤醒只带"有待处理"，不带正文**：通知里只说"有消息在等"，正文由 agent 用 CLI 现拉。好处是注入面小（通知不是内容）、也避免"通知里的摘要被当事实"；代价是**多一次调用**，必须写进流程。
- **★"生成了回复"≠"送达"**：平台**不会**把 agent 的最终文本转发回去，agent 必须自己调 `message send`。这条不写清，后果是"模型答了、用户没收到"，而且日志里看不出错——排查会往模型侧走。
- **★失败现象要能反推原因**："有 wake 但没有回复"的唯一正解是"agent 没用 CLI"——先查工具策略里有没有放行该 CLI，而不是查网络。
- **★凭据外置在 CLI profile 里**：插件不存凭据，认证归 CLI 自己的 profile（需已登录且绑定到该 External Agent，且在服务 PATH 上）。一个网关连多个 External Agent 就用命名账号各配 profile。
- **★一次 wake = 一个 turn**：不做批量合并，也不能靠一次唤醒处理积压——积压要靠 `message check` 自己扫。
- **判重**：`wake` 0 命中 · `必须自己发` 0 命中 · `profile` 3 处均为浏览器 profile，非 CLI 凭据档 · `生成了回复` 0 命中。与 r1570C-2（发布默认丢弃）同族但反向：那条管"别乱发"，本条管"别忘了发"。重叠约 15%。**提升层**：工作流（唤醒—拉取—发送闭环）／可复用 Skill（通知与投递分离）。
- 触发词：wake 只说有消息、agent 自己 send、无回复=没用 CLI、凭据留在 CLI profile、一 wake 一 turn。
## r1572B-1 · 能力下线要"发车前拒"，不要"上路后再废"（来源：docs.openclaw.ai `gateway/cloud-workers/native-inference`，448 词，2026-12-24 r1572B 一手实拉；逐串命中 `A device profile with settings.inference: "worker" is refused: dispatch and moves stop before a device is allocated` / `a session already placed that way fails its next turn before any tool runs` / `Other runtimes that use remote execution, such as Codex, ignore the setting` / `Wait for a reclaimed or local placement` / `Workspace files, history, and attachments carry over` / `uses worker-local inference, which OpenClaw sessions no longer support`）
- **★拒绝点要放在"分配资源之前"**：`settings.inference: "worker"` 的配置在**派发与迁移阶段就被拒**，设备根本不会被占用；已是该姿态的会话则在**下一个 turn 的第一次工具调用之前**失败。两个点位都早于任何副作用——这才是"能力下线"的正确落点。
- **★"改配置"只是一半，会话要显式回收再重派**：正确顺序是 先把 profile 的 `inference` 改回 `gateway`（或删掉该字段）→ **停掉/`sessions.reclaim` 让 placement 变成 `reclaimed` 或 `local`** → 再向同一 profile 重新派发。就地改配置不会把已经在别处跑的会话搬回来。
- **★迁移不丢东西是有前提的**：工作区文件、历史、附件"随会话带走"，但要求你**重派到同一个 profile**；换 profile 就等于换了一个上下文包。
- **★下发新策略时要顺手回收旧凭据**：节点侧不再需要模型端点与 API key 就要删掉——能力已经不在那里跑了，密钥留着只是敞口。
- **★同一条约束要覆盖"必需 profile"这条支路**：`cloudWorkers.requiredProfile` 指向的 profile 也必须满足同样的推理姿态，否则主路堵住了旁路还开着。
- **★不是所有运行时都吃这条设置**：走远程执行的其他运行时（如 Codex）**忽略**该字段。写规则时必须限定作用域，别把"某运行时支持"当成"平台保证"。
- **判重**：`worker-local` 1 处（wb-execute-discipline KB 讲 exec 执行形态四选一）· `require-rpc` 1 处 · `reclaim` 0 命中。与本技能 r1571B-4（会话属主）互补：那条讲"谁能碰这个会话"，本条讲"会话跑在哪、怎么搬"。重叠约 20%。**提升层**：工作流（能力下线的迁移顺序）／可复用 Skill（拒绝点早于副作用）。
- 触发词：worker-local 被拒、dispatch 前拒绝、reclaim 后再派、requiredProfile 同规则、Codex 忽略该字段。

## r1616C-1 · Agent 不点 UI：能力只定义一次，UI 与 agent 共用一个 action 层（来源：GitHub `BuilderIO/agent-native` `FRAMEWORK.md`，SHA `320ebf3b8970edbf7c0a850f42d9840a6a53480b`，2026-12-26 r1616C 经 GitHub MCP 实拉；逐串命中 `The agent calls each capability as a tool, and the UI calls it from code. Both paths use the same validation, permissions, and implementation` / `The agent does not click through the UI. It works through the same action layer as the UI` / `One action powers every app surface: UI, agent, HTTP, MCP, A2A, and CLI` / `The agent receives relevant UI state, such as the current page, selected record, or active view`）

- **★一个 action 同时是 agent 工具和 UI 函数**：能力定义一次，agent 以 tool 调用、UI 从代码调用，两条路径共用同一份 validation、permissions、implementation。→ 判据：**agent 自动化不应模拟点 UI**；如果只能通过点击走流程，说明缺少共享 action 层，先补 action 再谈自动化。
- **★一个 action 默认多入口**：同一 action 可同时暴露为 UI、agent、HTTP、MCP、A2A、CLI；不必为每个入口重写一套参数校验和权限判断。→ 判据：**入口是壳，action 是唯一实现**；多入口出现行为不一致时先查是不是复制了实现。
- **★数据与 UI 状态要双向共享**：agent 做的工作要在 UI 可见，UI 做的工作要能被 agent 读到；agent 还应收到当前页、选中记录、活动视图这类相关 UI 状态。→ 判据：**没有共享状态，agent 就会把用户刚选中的对象当成未知上下文**；给上下文时传“当前选中什么”，不要只传一句自然语言描述。
- **判重**：B 轮同文件已落隐私持久化（`persistInChatHistory:false`），本条为同文件未覆盖的 shared actions / shared data / shared application state 架构；全库 `One action powers every app surface`、`same action layer`、`shared application state` 0 命中。重叠约 10%。**提升层**：工具（统一 action 接口）／工作流（同层调用）／可复用 Skill（agent-native 应用检查单）。
- 触发词：shared actions、same action layer、agent does not click UI、UI calls action from code、HTTP MCP A2A CLI、shared application state、selected record。
