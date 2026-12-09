---
name: wb-skill-authoring
description: >-
  Skill 的写法与体检：触发词设计、description 质量、文件拆分、跨工具迁移、安装前安全审查、安装后接线、触发评测、盲测、诱饵用例、no-skill 对照、效果归因、技能无增益、技能抢触发、
  误触发、负向边界、不适用于、审计技能、技能过期、拼写错误、乱码、失效工具名、重复触发、技能快速路径表、双路由、meta-router、description 上限、name 规范、快照基线、触发率、
  近失、指令改写、改了指令还是不行、改了两遍还是这样、调指令算修了吗、别再加一句必须、拆技能、技能合并、技能去重、查重、技能素材来源、gotchas、控制度校准、给默认不给菜单。、规则该写多少、
  AGENTS.md 变长、allowed-tools 是限制吗、禁用工具、权限叠加、停用还是删除、参数分发、万能技能、专用子代理、防递归、显式契约、靠推断、角色重叠、示例与考题要不相交、自动放行的兜底层、
  硬禁清单、技能选择准确性评测、不需要却加载、选错 skill、评委团、集成必须留子分、ensemble、多评委同签名、judge_scores、可溯源、provenance、CI 出证、无旁路、
  禁读环境变量与文件系统、输入走显式参数、审计面等于参数表、一个包一个服务、代理层不受理、可重跑产物、脚本沉淀、不许硬编码结果、连跑两次存证、产物自带说明、版本号不塞 description、双榜分离、
  社区热度榜、官方自研榜、创建者域名标注、匿名统一标签、纯 UI 信源不学、审计盲区、只记写不记读、传参值不入库、失败也留痕、跨面不同步、surface 能力面、按面降级、导航四信号、签名强度、
  显式调用跳过路由、@标识调用、语义检索、诚实无匹配、skillContentHash、baseSkillHash、保存缺基准 400、基准过期 409、publish pins refs、delete
  refused names agents、scope inheritance、flag off 全路由 404、reviewability debt、accountable contribution、
  预烘技能包、baked bundle、manifest hash 不命中、分发面与可见面、load_skill 不服务、全量触发词与适用场景见正文末节「触发词与适用场景（全量）」
version: 1.466.0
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
| 改造 / 体检**已有**技能（触发不准、描述过宽、去重合并、安装后接线、触发评测、安全审查） | **本技能** |
| 长内容（书 / 长视频 / 播客 / 课程）蒸馏成技能 | `cangjie-skill`（本技能只管蒸馏产物落地后的写法与验收） |
> 本节（设计原则）已整段下沉至 `references/knowledge-base.md`，需要时按标题检索。
> 本节（写"什么时候不该跑"：STOP / WAIT / PROCEED 快速路径表）已整段下沉至 `references/knowledge-base.md`，需要时按标题检索。
> 本节原文已零删减下沉 `references/knowledge-base.md §r442B 下沉：技能是"指令 + 所需工具"的打包，不是一段文字（全文见 references/knowledge-base.md §下沉·wb-skill-authoring·技能是指令所需工具的打包不是一段文字）`（正文预算 ≤500 行）
## 学习轮沉淀区（本段）（全文见 references/knowledge-base.md §下沉·学习轮沉淀区本段）
## 撤销与审核分层：吊销只阻断后续发布、不推翻既有审核结论；恢复走 successor 重跑检查并保留失败尝试为审计史…（原文已下沉 references/knowledge-base.md §L495）
## 技能正文的「呈现格式」本身是自变量：「完整指南」与「最小提示」两种交付格式对成功率与成本均有影响（全文见 references/knowledge-base.md §下沉·呈现格式自变量；触发词：SkillAlign、完整指南 vs 最小提示、呈现格式自变量）
## 技能库成本要分两笔账：常驻目录占比（线性可算）与「引用文件全载」的最坏溢出（全文见 references/knowledge-base.md §下沉·技能库成本两笔账；触发词：7.1% of a 200,000-token reference window、112.7%、29 of the 46、一层深引用）
## r1199A-3 · 能力包有两种执行形态：bundled skills 是 prompt-based（给指令由模型编排），多数 built-in commands 跑 fixed logic；可用性还有 feature gate 与三级关闭开关（来源：Anthropic 官方 `docs.claude.com/en/docs/claude-code/skills` 768,171B，2026-12-09 r1199A 本轮实拉；逐串命中 `prompt-based` / `give Claude detailed instructions and let it orchestrate work using its tools` / `most built-in commands execute fixed logic directly` / `most bundled skills are available every session` / `only when dynamic workflows are enabled` / `disableBundledSkills` / `DISABLE_DOCTOR_COMMAND` / `skillOverrides` `"doctor": "off"`）

- **★同一入口可能是两种执行体，排查前先分清**：bundled skill 是“详细指令 + 模型用工具编排”，built-in command 多数是“直接执行固定逻辑”。判据：**提示型失败在指令与工具选择，代码型失败在实现与输入契约**；把代码型当提示型去改描述，永远修不好。
- **★“没触发”先查 feature gate，再查触发词**：多数 bundled skills 每会话可用，少数依赖功能开关（如 `/workflow-authoring` 仅在 dynamic workflows 开启时）。判据：**功能没开时改 description 是白改**；排查顺序固定为 功能开关 → 是否被 disable → 描述/触发词。
- **★关闭是三级，不是一刀切**：`disableBundledSkills` 关整包；但 `/doctor` 这类仍可输入，要 `DISABLE_DOCTOR_COMMAND` 或 `skillOverrides: {"doctor":"off"}` 才真正隐藏。判据：**验收要按入口逐个试**——总开关、单技能 override、环境变量各管一层，配置里关了不等于用户敲不出来。
- **提升层**：可复用 Skill（能力包形态与可用性分层）/ 工作流（触发排查顺序）。

## r1201B-3 · 清理内置技能的安全删除边界：只删“字节一致且未改动”，改过/装的/自写的一律留（来源：Hermes Agent 官方 Skills 文档 691,367B，2026-12-09 r1201B 实拉；逐串命中 `deletes bundled skills only when they are unmodified (byte-identical to the version Hermes installed)` / `Skills you have edited, skills installed from the hub, and skills you wrote yourself are always kept` / `only stops future seeding — it never deletes anything already on disk`）

- **删除判据不是“它在内置目录里”，而是“它与安装版本字节完全一致且从未改动”**：`--remove` 只删 byte-identical 的内置件；改过一个字的、从 hub 装的、自己写的，永远保留。
- **停播种 ≠ 删盘**：`opt-out` 只阻止以后再把内置技能铺进来，不动磁盘上已有文件；要清才显式加 `--remove`，且先确认。
- → 判据：**清理技能库前先做“来源+改动”双判**——来源是 bundled、且哈希等于安装基线，才可删；其余按用户产物处理。用“目录归属”当删除依据，早晚误删用户改过的技能。
- **提升层**：工具（技能库清理）/ 可复用 Skill（删除前双判检查单）。

## r1201C-1 · 技能库自动清理分两档：先标 stale 再归档，零使用先给完整宽限期（来源：Hermes Agent 官方 Curator 文档 376,328B，2026-12-09 r1201C 实拉；逐串命中 `stale_after_days` 14 / `archive_after_days` 30 / `Zero uses is absence of evidence, not proof the skill is disposable` / `skills referenced by any cron job` / `never auto-deletes`）

- **两档节奏**：闲置 14 天只标 `stale`，30 天才移入 `.archive/`；首次安装先空跑一个完整周期（首个 tick 只记 `last_run_at`，不立刻动库），留出复核窗口；可 `--dry-run` 先看报告。
- **零使用 ≠ 可弃**：`use_count == 0` 的技能有宽限地板——至少存在满 `stale_after_days` 才可能归档，因为“没用过”是证据缺失，不是“没用”。
- **pin 与 cron 引用一律跳过**：被任何定时任务引用的技能（含暂停/禁用的任务）视同 pin，自动清理不动它；合并时还要改写 cron 里的技能引用。
- **永不自动删**：最坏只是归档，可恢复；hub 安装的技能永远不归 curator 管。
- → 判据：**清理动作要可逆、要有观察期、要把“被依赖”当 pin**；拿“零使用”直接删，是最容易删掉刚需技能的做法。
- **提升层**：工具（技能库生命周期）/ 可复用 Skill（清理分级单）。

## r1204A-3 · “零遥测/零外发”要由源码级哨兵测试守住，不能只写在 README（来源：GitHub `mksglu/context-mode`·`README.md` SHA `eba4e62f1c1240156790558ffa814233b3066307`，2026-12-10 r1204A 实拉；逐串命中 `The guard test D-PRIVACY-NET-1 ... scans the source for HTTP clients, sockets, DNS lookups, git network calls and gh or npm spawns` / `It flags each new call site, so this table stays true` / `Doctor and the debug report remove secrets by their structure before they print`）

- 声明“零遥测/本地运行”很容易，**难的是让这句话可被证伪**。该项目的做法是加一条静态哨兵测试：扫描源码里的 HTTP 客户端、socket、DNS 查询、git 网络调用、`gh`/`npm` 子进程，**每出现一个新调用点就标红**，直到维护者把它登记进“何时、传什么、失败怎么办”的外发表。
- 外发表不是装饰：每一行要有**触发条件 + 发往哪里 + 发什么字段 + 失败姿势**；新增网络点未经登记就过不了测试。这样“网络调用只有四条”从口号变成可执行断言。
- 打印诊断/调试报告前按**结构**剥离密钥（不是按关键词碰运气）；测试要能抓到“新加的客户端库”，不能只 grep `http://`。
- → 判据：技能或工具一旦写“不联网/零外发/数据不出本机”，就必须同时给出**哨兵测试 + 外发白名单 + 新增即失败**；三者缺一，按“未核实声明”处理，不得写进宣传语。
- **提升层**：可复用 Skill（声明可证伪化）/ 工具（源码哨兵）。

## 触发词与适用场景（全量）

Skill 的写法与体检：触发词设计、description 质量、文件拆分、跨工具迁移、安装前安全审查、安装后接线、触发评测、盲测、诱饵用例、no-skill 对照、效果归因、技能无增益、技能抢触发、误触发、负向边界、不适用于、审计技能、技能过期、拼写错误、乱码、失效工具名、重复触发、技能快速路径表、双路由、meta-router、description 上限、name 规范、快照基线、触发率、近失、指令改写、改了指令还是不行、改了两遍还是这样、调指令算修了吗、别再加一句必须、拆技能、技能合并、技能去重、查重、技能素材来源、gotchas、控制度校准、给默认不给菜单。、规则该写多少、AGENTS.md 变长、allowed-tools 是限制吗、禁用工具、权限叠加、停用还是删除、参数分发、万能技能、专用子代理、防递归、显式契约、靠推断、角色重叠、示例与考题要不相交、自动放行的兜底层、硬禁清单、技能选择准确性评测、不需要却加载、选错 skill、评委团、集成必须留子分、ensemble、多评委同签名、judge_scores、可溯源、provenance、CI 出证、无旁路、禁读环境变量与文件系统、输入走显式参数、审计面等于参数表、一个包一个服务、代理层不受理、可重跑产物、脚本沉淀、不许硬编码结果、连跑两次存证、产物自带说明、版本号不塞 description、双榜分离、社区热度榜、官方自研榜、创建者域名标注、匿名统一标签、纯 UI 信源不学、审计盲区、只记写不记读、传参值不入库、失败也留痕、跨面不同步、surface 能力面、按面降级、导航四信号、签名强度、显式调用跳过路由、@标识调用、语义检索、诚实无匹配、skillContentHash、baseSkillHash、保存缺基准 400、基准过期 409、publish pins refs、delete refused names agents、scope inheritance、flag off 全路由 404、reviewability debt、accountable contribution、预烘技能包、baked bundle、manifest hash 不命中、分发面与可见面、load_skill 不服务、能力判定单一真身、默认模块不设也开、hook 入口顺序、pass/fail/blocked、blocked 不是 fail、证据车道、proof lane、route help 不等于已实现、planned 与 available、denylist 不覆盖内容扫描、quiescence 非快照、plan 不等于执行、collection.json、集合分发、发布方不写消费者锁、manifestHash、清单 diff、只删自己装的、暂存白名单、凭据扫描必须阻断、前缀即包、单归属分区、team-stance、阻断钩子关闸、钩子 50ms 预算、插件清单位置、受跟踪文件只写现状、合规表演、技能不授权、无地图无维护债、可选视图取舍、受管标记块、块外逐字节、只删可证自有、Preview 无 apply、撤销先 dry run、删掉输的、cut list、淘汰留替代、--stubs、占位符清单、strict 检查、一条命令复核。

> 学习轮/来源条目共 413 节，原文已整段下沉 `references/knowledge-base.md`（按 `rXXXX` 或关键词检索）；正文只保留常驻操作手册。
