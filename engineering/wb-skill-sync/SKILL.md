---
name: wb-skill-sync
display_name: 技能同步运营
version: 1.1.1
agent_created: true
module: EN
description: >-
  技能库从外部源（GitHub 仓库/文件夹/单个技能）同步进运行时的运营纪律：接受更新才升版、已发布使用方钉旧版、
  审阅期间源又变则一次都不应用、连接冲突按作用域判、同步态只读且解绑不可逆、自动发现与限额口径、同步失败时
  按"最后接受版本"降级。当任务涉及把仓库里的技能批量导入、审阅上游更新、迁移技能作用域、或出现"上游改了但
  线上还是旧版""同步断了能力是否下线"这类问题时使用。
  触发词：Skill Sync、同步技能、待审更新、Passed/Warning/Blocked、已连接仓库、Stop syncing、技能作用域迁移、技能限额。
---

# 技能同步运营

**一句话结论：同步是"拉候选、审一遍、接受即升版"的供应链，不是实时挂载——线上永远只跑"最后被接受的版本"，阻断态与未审完的变更都不许进。**

## r1389A-1 · 接受更新才升版、已发布使用方钉旧版；审阅期间源又变 ⇒ 一次都不应用

- **来源**：n8n《Skills》（docs.n8n.io/build/agentic-context-management/skills，1,072,841 B 原始页，2026-12-17 r1389A 实拉；命中 `Each accepted update creates a new version of the skill` / `Published agents keep their version until you publish them again` / `If the repository changes while you review, n8n applies none of the updates and asks you to review the latest changes`）。
- **★更新的原子单位是"一次接受"**：源里改了不等于技能变；改动先存为待审更新，接受那一刻才生成新版本。
- **★版本对使用方是钉住的**：已发布的 agent 继续用旧版，直到重新发布——所以"改了源"和"线上生效"之间隔两道门（接受 + 重发）。
- **★审阅期间源又动 ⇒ 全部作废重审**：不是"应用一部分"，而是提示按最新变更重来；否则你验的和你装的是两份内容。
- **判据**：上游 commit 已合但线上行为没变 ⇒ 先查待审更新与重发这两个闸。**提升层**：工作流（技能供应链的接受与发布闸门）。

## r1389A-2 · 连接冲突按作用域判：全局已连直接拒、同域拒并指路、他域可见告警、不可见静默

- **来源**：同上（命中 `n8n compares the repository, not the branch or the folder in the link` / `Global … n8n blocks the import` / `A project that you can't see … n8n shows no message`）。
- **★比较的是"仓库"不是分支或子目录**：同一仓库换分支/换子目录都算同一个源。
- **★四种冲突处理**：已在 **Global** 连过 ⇒ 直接拒（人人已可用，不必再导）；在**你选的同一作用域**连过 ⇒ 拒并给出"查看已有源/继续导入其余技能"的路；在**你能看见的别的项目**连过 ⇒ 提示但允许继续（各作用域独立持有副本与审阅）；在**你看不见的项目**连过 ⇒ 什么都不说（不泄露他人结构）。
- **★一源一凭据、凭据随作用域**：团队项目的源只能用该项目自有/共享给它的/全局凭据；个人项目用自己或他人共享的；Global 源落成实例管理员的个人项目凭据。
- **判据**：导入被莫名拒绝 ⇒ 先查仓库是否已在别的（尤其全局）作用域连过。**提升层**：工作流／工具（多作用域下的源去重与凭据归属）。

## r1389A-3 · 同步态只读、只能随源迁移；解绑不可逆且保留全部版本

- **来源**：同上（命中 `You can't edit its content in n8n or move it on its own` / `select Stop syncing … You can't undo this` / `delete the source … choose whether its skills stay`）。
- **★同步来的技能：能挂、能看版本、能下载、能删，不能就地改、不能单独搬**——要改回源仓库改，再回来接受更新。
- **★解绑是单向门**：Stop syncing 后技能留在原作用域、版本全保留、可编辑可搬，但**再也不会收到上游更新且不可逆**。
- **★删源要选两义之一**：`Delete skills`（连技能一起删，不可逆）或 `Stop syncing`（只断链、技能留下继续被用）；**有 agent 正在用时，不许删技能**，须先逐个摘除。
- **判据**：想"临时本地改一下再继续同步" ⇒ 做不到，只能解绑或改源。**提升层**：可复用 Skill（同步态边界与解绑决策表）。

## r1389A-4 · 自动发现与限额是可预期口径：只认 SKILL.md、8 层、200 个、超限按目录优先级保

- **来源**：同上（命中 `up to 8 folders below the link` / `It lists at most 200 skills` / `skips the node_modules, .git, vendor, and third_party folders` / `A skill folder inside another skill folder belongs to the outer skill` / `name … 128 characters` / `description … 1,024 characters` / `65,536 characters`）。
- **★发现规则**：只收含 `SKILL.md` 的文件夹、最多下探 8 层、单链接最多 200 个（更多就改链到子文件夹）；跳过 `node_modules`/`.git`/`vendor`/`third_party`；**技能套技能时内层归外层**（内层不会被单独导入）。
- **★超限时按目录优先级保**：先 `references/`，再 `scripts/`+`assets/`，再其他，依赖目录最后；审阅页会列出被舍弃的文件，并对脚本与二进制打标。
- **★字段限额**：name 128 字符且同作用域内唯一、description 1,024、指令正文 65,536；文件数 500、每文本 1,048,576 字符、总计 2,097,152 字符（二进制按 Base64 长度算）。
- **★脚本永不执行**：同步只搬内容，运行时不会跑技能里的脚本——"带脚本的技能"等于带文档，不是带执行能力。
- **判据**：仓库明明有技能却没导进来 ⇒ 查深度/200 上限/被跳过的目录/内层归外层。**提升层**：工具（导入器口径）／可复用 Skill（仓库整理规范）。

## r1389A-5 · 同步失败按"最后接受版本"降级，不等于能力下线

- **来源**：同上（命中 `Credential issue` / `Source unavailable` / `Checking delayed` / `With any status, your skills keep their last accepted version`）。
- **★三种故障态各有指向**：`Credential issue`＝凭据不可用（换凭据）；`Source unavailable`＝读不到源（仓库/分支没了、无权限、上游宕）；`Checking delayed`＝被上游限流（稍后再查，源操作里"立即检查"每源最多一分钟一次）。
- **★故障时行为固定**：技能保持最后接受版本、代理继续可用——同步是增强，不是运行前置依赖。
- **★无状态的源＝健康**：正常源不显示状态文字，悬停才看上次检查时间；"没报错"不等于"刚检查过"。
- **判据**：同步挂了但线上照跑 ⇒ 正常；此时不要"为了修复"去删源或重装技能。**提升层**：工作流（降级路径）／工具（状态语义）。

## r1396A-3 · 技能包的依赖声明是契约：可选变量不许写进必填、声明与实现不一致会被判 mismatch

- **来源**：docs.openclaw.ai `clawhub/skill-format`（8,160 B 正文，2026-12-17 r1396A 实拉；逐串命中 `Use requires.env for environment variables that must be present before the skill can run` / `Do not add optional entries to requires.env, because requires.env means the skill cannot run without them` / `If your code references TODOIST_API_KEY but your frontmatter doesn't declare it ... the analysis will flag a metadata mismatch` / `It only discovers SKILL.md or legacy skills.md files in public, non-fork repositories owned by the signed-in GitHub account` / `Total bundle size: 50MB` / `Embedding text includes SKILL.md + up to ~40 bounded UTF-8 files` / `name should match the parent directory and use 1–64 lowercase letters, numbers, or hyphens` / `All skills published on ClawHub are licensed under MIT-0`）
- **★必填与可选分两个字段**：`requires.env` = 缺了就跑不起来的硬门槛；可选变量只能进 `envVars` 并标 `required: false`——**把可选项写进 requires.env 等于把它变成装不上的前置条件**。
- **★声明要跟代码对得上**：安全分析拿"frontmatter 声明"逐项比对"代码实际引用的变量"，漏声明即 `metadata mismatch`。→ 判据：**加一个 env 就同时改声明**，两处不同步等于给自己埋一个过审失败。
- **★三个上传口的规则不一致**：网页端 GitHub 导入只收"登录账号自己名下、public、非 fork、非归档"仓库里的 `SKILL.md`；本地发布宽松得多。跨账号/第三方仓库走导入必失败，只能本地发。
- **★"文件多"不等于"能被搜到"**：单包上限 50 MB，但用于检索的 embedding 文本只含 `SKILL.md` + **最多约 40 个 UTF-8 文件**——其余文件能下载、不进检索面。判据：要被人搜到的方法，必须落在 SKILL.md 或它明确指向的工作文件里。
- **★命名与授权是平台定死的**：`name` 与父目录同名、1–64 位小写字母/数字/连字符；全站 MIT-0，**不能在 SKILL.md 里加冲突条款，也不支持付费技能**（接第三方付费服务只能在正文写清外部成本）。
- **提升层**：工具（发布前声明自检）／可复用 Skill（技能包目录与声明规范）。
- 判重：`wb-skill-sync` r1389A-1~5 管 n8n 侧的"接受即升版/作用域冲突/限额 8 层 200 个/失败降级"；本条管 **ClawHub 侧的声明契约与上传口差异**，轴在"包内元数据与代码一致性"，不重叠。

## r1518B-1 · 外部技能源只做"审阅式更新"：不自动跟随上游 · 来源：n8n《Skills》`https://docs.n8n.io/build/agentic-context-management/skills.md`（41,598 B，2026-12-22 r1518B 实拉）

- **★接仓库≠跟随仓库**：导入后 `n8n checks the repository for changes, and you decide which updates your skills get`。上游一改就自动生效的技能库，等于把别人的 main 分支变成自己的生产配置。→ 规矩：**外部源默认手动接受更新，每次接受先看 diff**；只有自己写的技能才允许自动同步。
- **源是一等对象，不是一次性导入**：一个 source 可以改 scope、改凭据、整源删除；且关掉同步后 `The sources and the synced skills stay, and agents keep using the skills`——"停止跟随"与"立即失效"是两件事。→ 判据：**先停跟随、再评估、最后才删**，别把停同步当撤回。
- **接受范围三级可选**：整仓 / 某个文件夹 / 单个 `SKILL.md`（repo / folder / one skill）。→ 大户仓库只挑目录接，别整仓拉进来再删。
- **导入前跑安全检查，作用域移动按删除处理**：导入时 `checks each one for security issues`；改作用域时 `You need permission to delete the skill in its current scope, because a move removes it from there`，且**使用者够不到新作用域时直接拒绝移动**。→ 跨域搬迁前先确认下游 agent 能看见新域，否则搬完等于下线。
