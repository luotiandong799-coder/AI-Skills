---
name: wb-skill-authoring
description: 编写、体检、重构与评测已有 Skill：触发词与 description 质量、三分目录拆分、跨工具迁移、安全/接线与盲测。适用：新建/改写/审计/去重/排查触发失败的技能（单个 SKILL.md 的写/体检/重构/评测归本技能）。不适用：从零蒸馏书籍长视频（转 cangjie-skill）、引用安全专项扫描（转 skills-security-check）、harness 与技能库整体五维 readiness 与漂移检测（转 wb-harness-audit）。
version: 1.544.2
module: KI
modules: KI
---
# wb-skill-authoring（技能层：写得能被触发、能被执行）
来源：WaytoAGI 精选 2026-09-01《Agent Skill 100 问》（skill 描述写法、触发排查、脚本/参考文件拆分、跨工具迁移、安全审查）。
核心判断：**skill 的价值 = 能否在该触发时被触发 + 读到的内容是否够执行。** 写得好但没人触发 = 不存在。
**与相邻技能的分工**（防抢触发）
| 场景 | 走谁 |
|---|---|
| 从零新建一个技能 | 平台内置 `skill-creator`（官方结构 / frontmatter / 脚本规范） |
| 改造 / 体检**已有**技能（触发不准、描述过宽、去重合并、安装后接线、触发评测、安全审查） | **本技能**（批量合并/百级话语审查 SOP 见 `references/skill-merge-and-batch-audit-sop.md`） |
| 长内容（书 / 长视频 / 播客 / 课程）蒸馏成技能 | `cangjie-skill`（本技能只管蒸馏产物落地后的写法与验收） |
| harness 与技能库**整体**五维 readiness/漂移检测 | `wb-harness-audit`（本技能只管单个 SKILL.md 的写/体检/重构/评测） |
> 本节（设计原则）已整段下沉至 `references/knowledge-base.md`，需要时按标题检索。
> 本节（写"什么时候不该跑"：STOP / WAIT / PROCEED 快速路径表）已整段下沉至 `references/knowledge-base.md`，需要时按标题检索。
> 本节原文已零删减下沉 `references/knowledge-base.md §r442B 下沉：技能是"指令 + 所需工具"的打包，不是一段文字（全文见 references/knowledge-base.md §下沉·wb-skill-authoring·技能是指令所需工具的打包不是一段文字）`（正文预算 ≤500 行）
> **受控自改进评测晋升**：改行为规则或 description 触发边界前，走 `_tools/eval/rsi_eval.py`（train 改稿 / val 不劣化 / holdout 一次性 p<0.05 判决，默认 dry-run + 人审落盘，协议见 references/controlled-rsi-promotion.md）。
## 学习轮沉淀区（本段）（全文见 references/knowledge-base.md §下沉·学习轮沉淀区本段）
## 撤销与审核分层：吊销只阻断后续发布、不推翻既有审核结论；恢复走 successor 重跑检查并保留失败尝试为审计史…（原文已下沉 references/knowledge-base.md §L495）
## 技能正文的「呈现格式」本身是自变量：「完整指南」与「最小提示」两种交付格式对成功率与成本均有影响（全文见 references/knowledge-base.md §下沉·呈现格式自变量；触发词：SkillAlign、完整指南 vs 最小提示、呈现格式自变量）
## 技能库成本要分两笔账：常驻目录占比（线性可算）与「引用文件全载」的最坏溢出（全文见 references/knowledge-base.md §下沉·技能库成本两笔账；触发词：7.1% of a 200,000-token reference window、112.7%、29 of the 46、一层深引用）
## r1199A-3 · （全文已下沉 references/knowledge-base.md 同名小节，r1463C-1 正文预算下沉）
## r1201B-3 · （全文已下沉 references/knowledge-base.md 同名小节，r1463C-1 正文预算下沉）
## r1201C-1 · （全文已下沉 references/knowledge-base.md 同名小节，r1463C-1 正文预算下沉）
## r1204A-3 · （全文已下沉 references/knowledge-base.md 同名小节，r1464A-4 正文预算下沉）
## r1204C-1 · （全文已下沉 references/knowledge-base.md 同名小节，r1464A-4 正文预算下沉）
## r1204C-2 · （全文已下沉 references/knowledge-base.md 同名小节，r1464C-3 正文预算下沉）
## r1204C-3 · （全文已下沉 references/knowledge-base.md 同名小节，r1464C-3 正文预算下沉）
## r1206A-1 · （全文已下沉 references/knowledge-base.md 同名小节，r1464C-3 正文预算下沉）
## r1212A-2 · （全文已下沉 references/knowledge-base.md 同名小节，预算下沉）
## r1217B-4 · （全文已下沉至 references/knowledge-base.md 同名小节，r1474 预算下沉）
## r1208B · 技能版本撤销要做“比较并交换”，不能拿旧快照覆盖现在的库（来源：OpenClaw 发布说明 `https://docs.openclaw.ai/releases/2026.12.6`，2026-12-10 r1208B 实拉；逐串命中 `Undo also refuses stale actions and keeps any edits or replacement skill that appeared while it ran` / `Undoing an old Skill Workshop review no longer archives or overwrites a different skill that was later created with the same name` / `automatic cleanup no longer archives a skill you edited recently, even when that change has dropped out of the recent changes feed or an edit lands while cleanup is running`）
- 已下沉至 `references/knowledge-base.md`（原文见同名小节 `r1208B`）。
## r1209B · 合并技能要按“整包”搬：references/templates/scripts/assets 与相对链接要么重挂并改路径，要么整包归档，不能只把 SKILL.md 折进别人的 references（来源：Hermes Agent 官方 Curator 文档 `https://hermes-agent.nousresearch.com/docs/user-guide/features/curator`，2026-12-10 r1209B 实拉 377,483B；逐串命中 `Consolidation treats a skill as a full package` / `references/` / `templates/` / `scripts/` / `assets/` / `relative links to those paths` / `must either keep it standalone, re-home the needed support files and rewrite paths, or archive the entire package unchanged` / `not flatten only SKILL.md into another skill's references/ file` / `absorbed_into`）
（全文已下沉 references/knowledge-base.md 同名小节）
## r1213C-1 · 审计规则要随包冻结在固定上游 commit：运行时不得联网拉规则，摘要不能当行为契约（来源：skills.sh `vercel-labs/agent-skills/web-design-guidelines` 76,405B / 2,623 字，2026-12-10 r1213C 本轮重拉；逐串命中 `Fetches the latest guidelines from a remote source before each review` / `Read the bundled guidelines at the references rule file` / `Do not fetch rules from the network` / `The snapshot is pinned to a specific upstream commit` / `434b7f91364665f2f733b310ec54809bf8f37937`）
（全文已下沉 references/knowledge-base.md 同名小节，r1470A-2 正文预算下沉）
## r1215B-3 · （全文已下沉至 references/knowledge-base.md 同名小节，r1477C-3）
## r1216A-2 · （全文已下沉至 references/knowledge-base.md 同名小节，r1477C-3）
## r1216C-1 · SaaS 补丁式造技能：真实任务跑通 → Build draft 审过 → 才落 Skill；连外部系统先只读探测，密钥只进环境变量（来源：dify.ai《I Patched Calendly with New Agent》2026-09-04 / 更新 09-08，9,618 字 +《Why We Redesigned Dify's Agent?》2026-08-27，10,081 字，2026-12-10 r1216C 本轮实拉；逐串命中 `A SaaS patch does not modify the product or unlock functionality inside it` / `the Agent connects to the product, reads the data available to me, applies my rules, and performs the missing action through another tool` / `Dify can turn the repeatable method into a Skill and preserve important setup decisions in a Build Note` / `review these proposed changes in the Build draft before applying them` / `Do not paste the real value into the Build conversation, Prompt, Build Note, Skill, or a File` / `Do not create, change, or cancel an event, and do not send any emails` / `A single successful run is not a system`）

> 已下沉至 `references/knowledge-base.md`，需要时按节号检索。

## r1219A-3 · 已下沉

> 已下沉至 `references/knowledge-base.md`，需要时按节号检索。

## r1219B-3 · 从工作痕迹生成个人 mode 技能：切片挖掘、2+ 片交叉、只写非默认规则（来源：GitHub `backnotprop/pstack`·`skills/automate-me/SKILL.md`，SHA `c316d723475091312b39e833d3fec1c9e65c0312`，2026-12-10 r1219B 实拉）

（全文已下沉 references/knowledge-base.md 同名小节）
## r1222A-3 · 技能源同步：GitHub 是源、运行时是消费端，变更必须过「待接受」闸门（来源：n8n《Skill Sync in n8n》`https://blog.n8n.io/skill-sync-in-n8n/`，2026-12-07，2026-12-10 r1222A 实拉；逐串命中 `GitHub stays the source of truth` / `checks the source for changes every hour` / `waits as an update for you to review` / `Published agents keep the version they were published with until you publish them again` / `Passed, Warning or Blocked` / `cannot edit its content in n8n` / `Stop syncing`）
（正文已下沉至 `references/knowledge-base.md`）
## r1225B-3 · 一个 API 面要同时供“人读、Agent 读、MCP 调”三份产物（全文见 references/knowledge-base.md）
## r1230A-1 · 发布包只装技能本体：包内容卫生是供应链控制，不是审美（全文见 references/knowledge-base.md）
## r1233A-1 · 技能同步要留“待审更新”而不是直连生效：源在 GitHub、发布版本冻结（全文见 references/knowledge-base.md）
## r1233B-2 · 让命令绕过模型：`command-dispatch: tool（全文见 references/knowledge-base.md）
## r1236A-1 · （全文已下沉 references/knowledge-base.md 同名小节）
## r1236A-2 · 技能内做双入口：@专题 按需读包内知识，概念问答走直答轻路径（全文见 references/knowledge-base.md）
## r1239B-2 · MCP 提供的技能只继承「文字」：11 个 frontmatter 字段（全文见 references/knowledge-base.md）
## r1241B-3 · 技能装错通道会跟运行时错版：registry 可能落后主干数小时（全文见 references/knowledge-base.md）
## r1247A-2 · 技能经 MCP 分发是“服务端一份、客户端按描述自动取”（全文见 references/knowledge-base.md）
## r1249A-1 · 技能加载范围要按“父链全载、子目录惰性、外部目录显式”三档判定（全文见 references/knowledge-base.md）
## r1252A-2 · 对话即构建：重复操作在对话中当场抽成可复用 skill，连同上下文一起留（全文见 references/knowledge-base.md）
## r1253A-2 · 技能库要分"已推广/草稿/废弃"三档，且清单、插件注册、文档页三处必须同源（全文见 references/knowledge-base.md）
## r1254C-1 · 已下沉（全文见 references/knowledge-base.md）
## r1257A-3 · 装/升技能前先看“增量能力面”：字节级 diff + 九类指标 +（全文见 references/knowledge-base.md）
## r1257B-2 · 技能先“类型检查”再发布：六类结构性缺陷 + 无行号基线 + 防弱化（全文见 references/knowledge-base.md）
## r1258A-2 · 技能审稿先跑规则，AI 改写也要回炉（全文见 references/knowledge-base.md）
## r1258B-1 · 技能加载的三处静默降级，作者要自己验（全文见 references/knowledge-base.md）
## r1259B-3 · 同一技能重复调用要"去重贴、变了才重贴"；压缩会把已调用技能按预算带过去（全文见 references/knowledge-base.md）
## r1259C-3 · 技能仓要有一份"状态清单"：给有持久状态的部件写三要素（全文见 references/knowledge-base.md）
## r1260A-2 · `!` 注入命令失败即中止整条技能调用；非零退出豁免集按 shell 分（全文见 references/knowledge-base.md）
## r1260C-2 · 版本锁定按“发布态”走：草稿追最新、已发布冻结、恢复旧版是新建版本（全文见 references/knowledge-base.md）
## r1261C-1 · 技能写入被拒要给出"改名/改 frontmatter/缩短/删行"四类修法（全文见 references/knowledge-base.md）
## r1266C-3 · （全文已下沉至 references/knowledge-base.md 同名小节，r1474B 预算下沉）

## r1270A-1 · 条件激活：降级技能只在主力能力缺席时暴露，两套实现不得同时抢触发（全文见 references/knowledge-base.md）
## r1270A-2 · 技能清单热更新的三段时序：系统提示词固定保缓存（全文见 references/knowledge-base.md）
## r1270B-3 · 卸载技能只摘菜单、不摘已载入正文；同步目录不被监听 · （全文已下沉 references/knowledge-base.md 同名小节）
## r1272A-3 · 技能是“指令”不是“能力”：写入走批准卡片、creator 先访谈（全文见 references/knowledge-base.md）
## r1274A-3 · 装技能要“拷贝并解链”，运行期版本不可变；审计产物默认私有（全文见 references/knowledge-base.md）
## r1280B-3 · MCP 可把"工具清单 + 使用顺序"同源下发：技能按需读取（全文见 references/knowledge-base.md）
## r1282A-3 · 技能命令名按"共享菜单语义一致"解析冲突：内置名保留，撞名让位加后缀（全文见 references/knowledge-base.md）
## r1284A-3 · 学技能的三档信号：只看正确示范学不会纠错，反馈粒度决定要练几次（全文见 references/knowledge-base.md）
## r1284B-1 · 技能清单吃的是 1% 上下文的描述预算：超预算从最少调用的技能开始丢描述（全文见 references/knowledge-base.md）
## r1284C-1 · description 有 1,536 字符硬顶，when_to_use（全文见 references/knowledge-base.md）
## r1285B-1 · 描述触发要拿 20 条正负样本实测：spec 硬顶 1024 字符（全文见 references/knowledge-base.md）
## r1290B-2 · 远端提供的技能只剩内容：执行特性全部失效（全文见 references/knowledge-base.md）
## r1294A-1 · 写给代理看的文档：两种载荷、信息层级阶梯、完成判据的清晰与要求（全文见 references/knowledge-base.md）
## r1300A · 用户修正沉淀成规则：五信号 / 三档层级 / 检查优先（1 点，正文在 references/knowledge-base.md）

## r1303B-4 · （全文已下沉 references/knowledge-base.md 同名小节，r1446B 正文预算下沉）

## r1306A-3 · （全文已下沉 references/knowledge-base.md 同名小节，r1444A 正文预算下沉）
## r1348B-5 · 技能索引发差量不发重建（全文已下沉 `references/knowledge-base.md` 同名小节）

## r1409A-1 · 技能库更新：单文件保留支撑文件、目录整体替换、支撑文件计入版本（全文见 `references/r1409A-1_技能库部分更新与版本校验.md`，本行仅留路由）
## r1440C-3 · 技能"写好了"不等于"用上了、有用了"：先证被加载，再证有增益（全文见 references/knowledge-base.md）
## r1444A-3 · 自改进要"双层嵌套 + 可见反馈/封存留出分离（全文见 references/knowledge-base.md）
## r1446B-2 · （全文已下沉至 references/knowledge-base.md 同名小节，r1475A）

## r1458A-2 · 失败只能"提议修改"，不能"授权合并"：技能库改动要在隔离副本上回放五类用（全文见 references/knowledge-base.md）
## r1460C-1 · 91.8% 的公开 SKILL.md 至少有一处缺陷（全文见 references/knowledge-base.md）
## r1463C-1 · 技能"可用"不等于"被用"：只有 44.5% 会去翻资源、9.2%（全文见 references/knowledge-base.md）
## r1464A-4 · 以错误类别为技能修订单位：一类错误一个细粒度技能，避免混修互扰（全文见 references/knowledge-base.md）
## r1464C-3 · 工具描述是选错工具的瓶颈：按触发场景/取值范围/返回与失败/区分句四件套改（全文见 references/knowledge-base.md）
## r1467A-3 · 同型任务把编排编译成预制件：归纳期做一次，测试期只选与填槽（全文见 references/knowledge-base.md）
## r1470A-2 · 技能即服务单元：元数据与预算打包（全文见 references/knowledge-base.md）
## r1471C-3 · 过程逻辑出文档：技能拆成可编辑程序+描述性知识（全文已下沉至 references/knowledge-base.md 同名小节，r1488D 正文预算下沉）

## r1474B-1 · （全文已下沉至 references/knowledge-base.md 同名小节，r1475A）

## r1475C-3 · （全文已下沉至 references/knowledge-base.md 同名小节，r1476A）

## r1476A-2 · 没有语料也能造技能：从一句任务描述出发，先推任务规格、再自造或找数据、最后闭环反思改稿，四个域平均 +10.8（来源：arXiv 2609.38593《Prompt2Skill: Unsupervised Skill Optimization From Natural Language Instructions》，2026-09 提交；2026-12-20 r1476A 实拉摘要；逐串判重 `2609.38593` 0 · `Prompt2Skill` 0） · （全文已下沉至 references/knowledge-base.md 同名小节，r1476A-2）

## r1476C-3 · 没有标准答案时也能进化技能，但要拆成两步：批评质量决定"改得对不对（全文见 references/knowledge-base.md）
## r1477C-3 · 把理论写成技能的五步：规则原子化→语义合并→机制抽象→单一事实源→分层披露（全文见 references/knowledge-base.md）
## r1479A-1 · Skill 的价值三段式：给模型不知道的信息 + 排成顺序步骤 +（全文见 references/knowledge-base.md）
## r1483A-3 · 技能要"测量门控"地长：修正是可重放任务、一次只加一条（全文见 references/knowledge-base.md）
## r1484A-1 · 技能合并别整篇糅：保留主技能骨架，只把差异行为按"适用条件"选择性激活（全文见 references/knowledge-base.md）
## r1486C-1 · 技能库的系统性浪费有实测分布：26.4% 没写路由描述、正文六成不可执行（全文见 references/knowledge-base.md）
## r1488C-2 · 指令强度按"脆弱度"校准：灵活处讲为什么、脆弱处写死命令（全文见 references/knowledge-base.md）
## r1488D-1 · 验证出口要独立成文件：每条检查＝命令＋「什么算通过」＋严重度＋何时跑（全文见 references/knowledge-base.md）
## r1490B-1 · 发布物必须是"刚被 eval 跑过的那一份副本"：测试对象与发布对象同一份（全文见 references/knowledge-base.md）
## r1490B-2 · references 按"要做哪个决策"切，不按功能罗列（全文见 references/knowledge-base.md）
## r1494C-1 · 断言要按"两版对照"四分体检：两边都过的断言删掉（只抬通过率不证明价值）（全文见 references/knowledge-base.md）
## r1495A-2 · 技能能不能被选中是 description 的评分题：A–F 分档（全文见 references/knowledge-base.md）
## r1495C-3 · （全文已下沉 references/knowledge-base.md 同名小节）
## r1496C-2 · 技能包的可检索面是有限预算：整包 50MB 上限，但语义检索只吃（全文见 references/knowledge-base.md）
## r1498A-2 · 一份技能正文，多客户端适配器由脚本生成：手改适配器就是制造第二真相（全文见 references/knowledge-base.md）
## r1498B-2 · 技能自己声明前置能力，装载时验不过就摘掉：别让指令去要求一个跑不了的环境（全文见 references/knowledge-base.md）
## r1498C-2 · 新技能先走隔离道：<3 次不降级、≥3 次且成功率 ≥0.8 才毕业（来源：同上 `Greatbeing/SkillsEco` README「Selection-pressure policy」与「Evidence」段；逐串命中 `cold-start protection (skills with <3 runs are never demoted or retired)` / `a quarantine lane for self-generated skills without ledger evidence: exploration trials only, graduation at ≥3 runs, ≥0.8 success, 0 regressions` / `60 self-generated skills hijacked 3/10 tasks without quarantine, 0/10 with it` / `min_runs: 3, min_success_rate: 0.8, max_regressions: 0`） · （全文已下沉 references/knowledge-base.md 同名小节）
## r1499A-3 · 会"改不回来"的技能必须禁止自动触发，且清单与 frontmatter 要双向机检（来源：GitHub `khasky/agent-skills` 的 `README.md`，SHA `c102066bbf1d19216177968407c728902311728a`，2026-12-21 r1499A 经 GitHub MCP 实拉；逐串命中 `Some skills never start on a matching request and run only when you name them. Each one changes something a wrong guess cannot take back, or costs far more than the request that would have set it off` / `In Claude Code these carry disable-model-invocation: true` / `scripts/lint.py fails when this list and the skills' frontmatter disagree, and when a skill tells the agent to start one of them itself` / `The field is Claude Code's, not part of the Agent Skills specification, so an agent that does not read it still matches these skills by description; there the confirmation gates inside each skill are what holds`；全库 `命令专属` 0 / `仅手动` 0）（全文见 references/knowledge-base.md §r1499A-3，本行仅留路由）

## r1500A-1 · 技能包要有不可手改的源：片段编译 + 三命令校验 + 发布快照仓只读（来源：GitHub `edithatogo/authentext` `README.md`，SHA `5f2c6abf1d6d03a40a8185ae0583bf7d3559f3d3`，2026-12-21 r1500A 经 GitHub MCP 实拉；逐串命中 `The repo is organized around the source fragments in src/, the compiled root skill files, and the maintenance scripts that rebuild and validate them` / `SKILL_PROFESSIONAL.md (generated, non-discoverable routing reference)` / `npm run sync` / `npm run validate` / `npm test runs the Node test suite, the sync check, and the skill tests` / `a pinned v3.2.0 compatibility snapshot, not a development source` / `Do not edit or release the snapshot independently`）（全文见 references/knowledge-base.md §r1500A-1，本行仅留路由）

## r1501A-1 · 描述触发率要按「触发率协议」量化：20 条含近邻负例、每条 3 跑（全文见 references/knowledge-base.md）
## r1503A-1 · 技能自带脚本要"零安装"：PEP 723 内联依赖 + `uv run（全文见 references/knowledge-base.md）
## r1510B-1 · 技能描述要按"触发率"评测而不是凭感觉改：20 条近失负例＋每条跑 3 次＋train/val 分割（全文见 `references/r1510B-1_描述触发率评测.md` 与 KB 同名小节）

## r1580A-3 写技能先三分：长期要求 / 示例 / 一次性绕行（全文见 references/knowledge-base.md）
## r1616C-3 · 把成功跑过的计划存成可复用工作流：动作保通用、单终步收尾（全文见 references/knowledge-base.md）
