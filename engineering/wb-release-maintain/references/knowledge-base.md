

## 本地来源（file:// 与本地路径）必须与远端同权入锁，否则本地安装就是审计盲区（来源：vercel-labs/skills commit bcdcee67「Record global installs from a local path in the skill lock」，2026-09-30 r320B api.github.com 实拉 200）
- 原文：`skills add -g <local-path>` installed the skill but left `~/.agents/.skill-lock.json` untouched: the lock write in `src/add.ts` was gated on `normalizedSource`, which `getOwnerRepo(parsed)` returns as `null` for a local source. 修复：`(normalizedSource || (parsed.type === 'local' && !directDownload))`，且 **The folder hash for a local source is computed from `skill.path`**；配套 `src/remove.ts`：**A local lock entry now holds an absolute path, so removal telemetry reports the source of local entries as `local` instead of sending that path.**（Fixes #2278）
- 判据：① 锁定文件的写入条件若绑在"有没有远端源"上，本地/私有来源就**整类漏记账**——结果是"装了什么"这件事对本地来源不可审计，也不可更新；② 本地来源同样要有**内容哈希**（对目录算 folder hash），否则无法判断"本地这个技能有没有被改过"，远端重钉、本地无感知；③ 遥测/日志里的本地条目必须**脱敏为 generic 标记**（`'local'`）而不是上传绝对路径——绝对路径等于把用户的目录结构外发；④ 判据化：任何"安装/引入资源"的动作，先问"本地路径这一路也记账了吗、也哈希了吗、上报时脱敏了吗"，三问缺一即视为有盲区。
- 提升层：工具 / 安全边界。触发词：本地来源入锁、file:// 审计盲区、folder hash、遥测脱敏、绝对路径不外发。

## §r321C — 自助撤回的资格由机器机检、撤回后同名禁发冷却窗、且必须给「不满足资格」的降级档（来源：docs.npmjs.com/policies/unpublish，2026-09-30 r321C 独立 curl 实拉 508,379B 原文核验）

- 原文/要点：① 撤回资格三条件（机器可判）："no other packages in the npm Public Registry depend on it"、"it had less than 300 downloads over the last week"、"it has a single owner/maintainer"；② 冷却窗："If you entirely unpublish all versions of a package, you may not publish any new versions of that package until 24 hours have passed"；③ 不可逆："once you have unpublished a package, you will not be able to undo the unpublish"；④ 降级档："If your package does not meet the unpublish policy criteria, we recommend deprecating the package"（不满足撤回条件 → 走 deprecate 而非硬撤）。
- 判据：① **撤回不能只靠申请人自述影响面**——"没人依赖我"必须由注册表侧机检产出（依赖反查 + 下载量窗口 + 维护者数量），自述会低估破坏面；② **撤回与重发之间必须有冷静期**：撤销即刻允许同标识符重发，等于给"替换包投毒"开一条零成本通道（先撤下可信包，再占位发同名恶意包）；冷却窗的成本是延迟，收益是让 watcher 有时间发现；③ **撤回必须显式声明不可逆**：把它当成"可撤销的撤销"会让用户在没备份的情况下执行；④ **撤回资格不满足时要有一条体面的降级档**，否则运营只剩"违规硬撤"与"什么都不做"两个极端——deprecate 保留可安装性但发出停用信号，正是中间档；⑤ 与已落「撤销=版本级状态机」分工：那条管撤销的**粒度**（单版本 deprecated / 整包 deleted）；本条管撤销前的**资格机检、撤销后的冷却期、以及不合格时的替代档**。
- 判非：Qoder r349-Q-C C1 同向，WB 本轮独立实拉取证且补齐"降级档 + 不可逆声明"两处 → 以本条为准；C3「撤销告知通道三件套」涉及 GitHub/MS 推送面，本轮未独立实拉 → 证据未达，不落。
- 提升层：工作流 / 治理。触发词：撤回资格机检、依赖反查、下载量窗口、24 小时冷却窗、同名禁发、撤回不可逆、deprecate 降级档。


## §r322B 日落登记的可机检化与支持窗计量（2026-09-30 r322B WB 独立实拉）

### 1. 日落是一条「有资格的登记项」，不是一段公告
- **实证**（独立 curl 实拉 `docs.openclaw.ai/plugins/compatibility.md`，200/14,100B）：每条弃用记录须含「an exact `removeAfter` date or named `removalGate`」，且「**a record with neither remains ineligible for removal**」＝没有日期就没有删除资格；状态机含 `active / deprecated / removal-pending / removed` 显式中间态；续期留痕且有上限——「preserves the original date as `previousRemoveAfter`, records the approval date as `renewedAt`, and sets a new `removeAfter` **no more than three months later**. **Renewal changes review timing only**」；CI 守卫「`pnpm check:doctor-deprecation-registry` guard **fails** when a record is still `deprecated` on or after `removeAfter`」。
- **判据**：把「弃用」从**散文承诺**升级为**带资格门槛的登记项**——(a) 无日期/无版本边界 ⇒ 无删除资格，机制化堵死"永久临时"；(b) 顺延必须留痕（原值 + 顺延日 + 新值）且有硬上限，且顺延只改复核时点、不改"终将移除"的承诺；(c) 过期由 **CI 判 fail**，不靠人记得看日历。
- 提升层：工作流。触发词：日落登记、removeAfter、removalGate、ineligible for removal、续期上限、CI 守卫过期即 fail。

### 2. 日落时点要落在可枚举、可 grep 的载体上
- **实证**（独立 curl 实拉 `api.github.com/repos/nodejs/Release/contents/schedule.json` base64 解码，5,325B）：`v24 {start:2025-05-06, lts:2025-10-28, maintenance:2026-10-20, end:2028-04-30}`、`v22 {end:2027-04-30}`——支持窗以**可解析字段**对外发布，下游可自动判定"我的运行时还剩多久被支持"。
- **判据**：任何"某能力在某日消失"的承诺必须同时存在于 **(a) 结构化字段** 或 **(b) 标识符/日历文件** 里；**只有散文版本的日落等于没有日落**（不可枚举即不可校验，也就无人会按时执行）。
- 与 §r322B.1 分工：那条管**单条登记项要有什么字段**，本条管**这些字段放在哪个可被机器发现的载体上**。
- 提升层：工作流。触发词：机器可读日落、schedule.json、支持窗字段、可枚举日落。

### 3. 引用/命名类破坏在存量侧永不自愈：升级与重装都不修
- **实证**（独立 curl 实拉 `code.visualstudio.com/updates/v1_139`，200/52,978B）：「Existing favorites, pinned launchers, and custom references to the old names are **not updated automatically**」——并给出人工动作（重新在默认应用设置里选择一次）；「**Reinstalling the package does not update saved references to the old names.**」
- **判据**：破坏性变更分三类处置——(a) **接口破坏**（编译/加载即失败，天然暴露）；(b) **引用/命名破坏**（旧引用不报错，只是指向空，且**不随升级或重装修复**）⇒ 发布检查单必须含"存量引用盘点 + 显式迁移动作/重装指引"，**严禁假设"用户升级即解决"**；(c) **数据/保留期破坏**（过点即永久）⇒ 告知必须写在删除动作之前并声明"升级不救数据"。
- 提升层：工作流。触发词：引用破坏、命名破坏、重装不修复、存量引用盘点、升级即解决的错觉。

### 本轮判非（不落）
- Make 把截止日写进文档 slug（Qoder r352-Q-C C2 ①）：WB 未独立实拉（本轮以 Node.js `schedule.json` 作独立证据载体，slug 形态登记为同源旁证，不单立条目）。
- Weaviate「支持最近三个 minor / 跳阶不受支持」、Dify 云版日志"升级不恢复"、NuGet `delete`=unlisting 与版本号永久占用（r352 C3 ②③ / r353 A4）：**本轮未独立实拉，登记为待补证据，不落地**。


## §r324A（2026-09-30 r324A 独立实拉）
- 原文：kendex「You list what you want in a `kendex.toml` file…It compares your list with what it found, and shows you **the difference before it changes anything**…kendex records what it installed, and **where each package came from, in a lock file**, so it can update it **or take it away** later.」「Delete a package from your list and the next apply removes its files, except ones you edited by hand and Pi extensions, which kendex keeps and reports.」；`gh api repos/anthropics/skills/releases` 返回 `[]`，HTML 页「There aren’t any releases here」。
- 判据：① **声明→差分预览→带来源锁**应作为跨宿主分发的固定三件套：先声明期望态（toml），再把「将要发生的差异」在**改任何东西之前**给人看，最后落一份带**来源**的锁——锁里没有来源就无法安全卸载，「可移除」是来源可溯的直接回报；② **卸载要分级**：机器写入的文件可删，人工改过的与第三方扩展要**保留并显式报告**，不能一把梭；③ **没有 release 制品面的仓库，引用它的唯一时间轴是 commit 日期**：`releases=[]` 是 API 级实证，凡写「自 vX 起」的版本化表述在这种仓上不成立，只能写 commit sha/日期；这同时意味着**以该仓为源的技能无法做版本比对与回滚**。
- 提升层：可复用 Skill / 工作流。触发词：kendex.toml、差分预览、带来源锁、可移除、人工改动保留、releases 为空、commit 时间轴。


<!-- ≤200 行统一迁移 2026-09-30（用户裁决）：自 SKILL.md 原文下沉，内容零丢失 -->

## 版本是不可变快照、端点决定谁跟最新版：默认端点自动漂移，生产必须钉具名版本（来源：AWS 官方《Amazon Bedrock AgentCore Developer Guide》`agentcore-runtime/agent-runtime-versioning` 2026-09-23 r144-A 独立实拉首读，此前未读）

- **原文事实**：AgentCore Runtime 每次更新自动生成**新的不可变版本**（"Versions are immutable once created"），且**每个版本自带完整自包含配置**（"Each version contains all the configuration needed for execution"）。端点层有两条路径：`DEFAULT` 端点**自动指向最新版本**；具名端点（如 `production-endpoint`）**必须显式更新才换版本**。
- **判据**：
  - **"最新版"是一个会自己动的目标，不能当生产依赖**：默认/隐式指向 latest 的入口，等价于把"什么时候变更"这个决定权交给上游；对外承诺稳定性的入口（生产、发布、对外契约）必须钉**具名版本**，升级是显式动作。
  - **可回滚的最小单位是"版本"不是"补丁"**：版本不可变 + 自包含，回滚＝把端点指回旧版本号，而不是"把改动改回去"。判据＝**这次回滚需不需要重新拼出旧状态**；需要拼，就说明当时没留不可变快照。
  - **环境差异靠多个端点表达，不靠多份配置**：dev/staging/prod 各指向不同版本，同一份不可变版本可被多个端点引用；**改环境 = 改指针，不改内容**。
  - **"更新了"不等于"对外生效了"**：更新动作改的是版本集合，端点不动则调用方看到的仍是旧版。发布收尾要核对**端点现在指向哪版**，不是只核对有没有新版本。
- 与 §破坏面评估 分工：那条管"升不升、破坏面多大"，本条管"升完之后谁在跟最新版、回滚往哪回"。
- 反模式：生产入口挂着 `latest`/`DEFAULT`；只记录"更新过"不记录"指到哪版"；回滚靠人肉重放改动；每个环境复制一份配置而不是共用一个不可变版本。
- **提升层**：工作流（发布与回滚路径）+ 可复用 Skill（技能/依赖的版本钉法同样适用——引用固定版本，不跟 latest）。
- 触发词：默认端点、跟最新版、latest 上线、版本钉死、具名版本、回滚到哪一版、不可变版本、环境指针、发布后没生效、自动漂移

## 可复现的门票是"输入集也要有版本"，不只是产物有版本（来源：Opik / Comet 官方 `resume_evaluations` + `evaluation/advanced/evaluate_agent_trajectory`（Opik 2.0 起 datasets 与 experiments 为 project-scoped），2026-09-23 r146-C 独立重拉首读，清单外新信源）

- **版本化不只管产物**：官方要求实验必须跑在 **versioned dataset** 上，否则不允许续跑、不允许复现（直接抛异常，不是警告）。判据：**只给产物打版本而输入集没版本，等于把"当时拿什么跑的"这件事丢掉了**。
- **抽样方式也是输入的一部分**：用了自定义 sampler 或显式条目 id 的实验，续跑还需要当初写下的本地 checkpoint，且**必须在同一台机器上**。判据：**"跑了哪些、按什么顺序跑的"如果只存在于当时的进程里，那次运行就不可复现**——要把抽样决策落盘成产物。
- **作用域要跟着版本一起写**：Opik 2.0 起数据集与实验是 **project-scoped**，创建时必须指定 `project_name`。判据：**版本号的命名空间要显式声明**，否则同名版本在不同项目下会互相覆盖或找不到。
- 与 §版本是不可变自包含快照 + 端点决定谁跟最新版 分工：那条管**产物版本与端点指向**（发布面）；本条管**输入/评测集版本与抽样可复现**（复现面）。发布能回滚不等于结果能复现——两件事各需要一套版本。
- 触发词：输入集版本化、评测集版本、复现门票、未版本化不许续、project-scoped。
## 幂等键的并发语义：默认隔离级别只防顺序重放，不防并发覆盖；真串行化必须显式配锁（来源：Prefect 官方 `docs.prefect.io/v3/advanced/transactions#idempotency` 2026-09-23 r147-A 独立实拉首读，清单外新信源）
- 同一 key 的「已提交记录」是幂等判据（`is_committed()` 命中即早退），但它只保证顺序执行的幂等；默认隔离级别 READ_COMMITTED 下，两个同 key 的并发执行会互相覆盖记录，谁先写完算谁的——"保证只执行一次"的默认实现并不防并发。
- 要真正防并发，必须显式把 `isolation_level=SERIALIZABLE` 且同时提供 `lock_manager`（内存 / 文件 / Redis 三选一）；只设隔离级别不配锁会静默退化成不防并发。
- 复现 / 重放的门票结论同源延伸：版本化数据集 + 锁，二者缺一则"可重放"是假的。
- 触发词：幂等键、隔离级别、SERIALIZABLE、race condition、lock_manager。
- 提升层：工作流（可复现 / 重放的安全前提）。

## 兼容性要在两个不同的面上分别判：存量引用会不会自动跟着变（来源：n8n 官方 `docs.n8n.io/connect/create-nodes/build-your-node/reference/versioning`，2026-09-23 r149-B 独立实拉首读，清单外新信源）

- **"不破坏兼容"在两个面上含义不同，先分清是哪一面**：官方的加载规则是——**已保存的引用继续用旧版本**（用户用 v1 建并存下的工作流永远留在 v1，即使发布了 v2）；**只有新建**才拿最新版。→ 判据：评估一次改动是否破坏兼容，**先问"存量引用会不会自动跟着变"**。不会自动变的，风险从"破坏存量"降级为"新老行为并存"（代价是长期维护两套行为，不是线上炸）；会跟着变的（共享库、默认值、全局配置）才是真破坏面。
- **版本化能力的上限由早期选的实现风格决定，不是后补的**：官方明确"声明式风格不能做完整版本化"，只能轻量版本化。→ 判据：**选实现方式时把"将来要不要完整版本化"一起算进去**；先选轻的再想重的等于重写。反过来，轻量版本化够用的场景（版本号写成数组 + 按 `@version` 条件显示）**不需要复制代码**——"多版本并存"和"代码复制一份"是两件事。
- **"哪个版本有哪些特性"只写一处，让展示层与执行层共用**：特性声明用**版本区间**表达（`gte` / `lte` / `gt` / `lt`，而不是逐版本列举），同一份声明既控参数可见性（`@feature` 显示条件）又能被代码查（`isNodeFeatureEnabled()`）。→ 判据：**两处各写一份"版本-特性"对照，必然漂移**；区间表达天然覆盖未来版本，逐版本列举每次加版本都要回来补一行。
- 与 §破坏性变更放最前标注 分工：那条管**怎么把破坏性变更告知用户**；本条管**先判定这次改动到底有没有破坏存量引用**——判错面会把"新增并存"当成"破坏"报给用户。
- 触发词：增量版本、旧引用钉旧版、兼容面判定、存量自动升级、新老行为并存、版本区间声明、特性声明单一来源、轻量版本化、不用复制代码。

## 关键环境的准入闸门要做成「动作级硬约束」，不是流程文档（来源：Vellum 官方 `docs.vellum.ai/product/deployments/release-reviews`，2026-09-23 r150-B 独立重拉首读，清单外新信源）

- 受保护标签（Protected Release Tags）：某个标签一旦被标为受保护，**除非该 release 至少拿到 1 个 reviewer approval 且没有未解决的 change request，否则这个标签打不上去**。评审不是"提醒你去做"，而是**打标签这个动作本身的准入条件**。
- 判据：**绕过的成本是不是等于完成它的成本** —— 要进生产就必须打这个标签，打标签就必须过评审，于是"跳过评审"和"不上线"变成同一件事。写成文档里的"上线前请评审"则随时可被跳过。
- 配套两条：评审结果要留**可审计的审批链**（谁批的、批了哪个 release）；审批状态是**两条件的与**（有批准 **且** 无未决变更请求），只看"有没有批准"会把"批了但改动没落地"放行出去。
- 与 §兼容性分两个面判 分工：那条管"改动会不会破坏存量"，本条管"改动有没有资格进入关键环境"。

## 按负载类型定超时与持久化策略，异步任务走 job 生命周期（来源：Fireworks 官方 `docs.fireworks.ai/guides/reliability.md`，2026-09-23 r151-C 独立实拉首读，清单外新信源）

- **超时不是「一个全局数」，是按负载类分档**：官方分 interactive/chat 30–60s、agentic（工具调用/多步）5–30min、长上下文大模型 10–30min、batch 提交 60s（结果异步）。判据：**给 agentic 用交互式的小超时，长任务会在中途被腰斩；给交互式用长超时，故障恢复被拖慢**。
- **connect/read 超时分开设**：官方 SDK 把 `connect=10s` 与 `read=1800s` 拆开——连接失败该快失败，读取慢是正常。判据：**把「连不上」和「算得慢」当两个独立旋钮**。
- **长任务提交即返回 job id，结果异步取**：batch 类「提交 60s 超时、结果另取」。判据：**凡是可能超过交互阈值的动作，默认做成「提交→轮询/回调」的 job 生命周期，不要阻塞调用方**。
- 与 §准入闸门做成动作级硬约束 分工：那条管「谁能打标签/上线」；本条管「不同动作该配多长超时、同步还是异步」。

## 升级/替换模型的破坏面要分「接口兼容」与「数值兼容」两面；数值面不报错，只能靠硬编码数值清单抓（来源：Pinecone 官方 `docs.pinecone.io/guides/search/rerank-results.md` 的模型退役公告与各模型参数表，2026-09-23 r153-A 独立实拉首读，清单外新信源）
- **接口没变、数值分布变了，同样是真破坏面，而且它不会报错**：官方公告 `cohere-rerank-3.5` 于 2026-07-01 废弃、2026-08-31 起由 `cohere-rerank-4-fast` 承接，并明确要求 `Because cohere-rerank-4-fast returns different relevance scores, re-tune any hard-coded score thresholds against it`。→ 判据：**升级审查里，「数值兼容」要作为一个与「接口兼容」并列的独立检查面**——请求照常返回 200、字段一个不少，唯一变化是数值分布，所以**没有任何异常会提醒你**；唯一能抓住它的是「硬编码数值清单」这个显式动作。
- **动作：升级/替换前先列「硬编码数值清单」，逐项比对**。至少覆盖：**判定阈值（分数/置信度/覆盖率）、超时、重试上限与退避基数、候选数量（top_k / batch size）、截断策略**。判据：**凡是被写死在代码/配置里的数字，都是这次升级的潜在受害者**；清单为空才可以说「本次无非接口破坏面」。
- **同一个参数名、同一个语义槽位，不同实现给的默认值可以相反**：官方参数表里 `truncate` 在 `bge-reranker-v2-m3` 上默认 `NONE`（**超长直接报错**），在 `pinecone-rerank-v0` 上默认 `END`（**静默截断**）。→ 判据：**替换同类组件时，默认值是必须逐项对照的字段，不能按「参数名一样行为就一样」推断**；一个报错、一个静默，对上层是两种完全不同的失败模式（报错会被看见，静默截断不会）。
- **同一件事有多条实现路径时，破坏面按路径分别算**：官方指出要「按请求选 query / passage 输入类型」只能绕开托管接口、改用 Inference API 自己算向量再传——即**托管路径做不了的事，自建路径能做，但代价面完全不同**。判据：评估升级影响时，先问「依赖这条能力的代码走的是哪条路径」，**同一条能力在不同路径上的破坏面不共享**。
- 与 §Dependency Guard 分工：那三条管**跨度 / 受影响 API / 破坏面分级**；本条补的是被漏掉的那一面——**数值兼容（阈值、默认值、截断行为）不体现在 API 面上，必须靠独立清单抓**。与 §兼容性要在两个不同的面上分别判 分工：那条管**存量引用会不会自动跟着变**；本条管**跟着变了之后，变的是接口还是数值**。
- **提升层**：可复用 Skill（升级破坏面评估）。

## 「名字」不是「身份」：同名重建不会把老引用救回来；成熟度阶段与失败策略都要写进契约（来源：Modal 官方 `modal.com/docs/guide/volumes.md` + `/guide/feature-maturity.md` + `/guide/retries.md`，2026-09-23 r153-B 独立实拉首读，清单外新信源）
- **引用绑的是不透明唯一 ID，不是名字，而且解析只发生一次**：官方明确 Volume 由**不透明唯一 ID** 标识，ID **在应用部署或启动时解析**；删除后再建一个**同名** Volume 会拿到**新的 ID**，而**已部署或正在运行的引用方会继续指向旧 ID，直到被重新部署或重启**，因此会「cease to function」。→ 判据：**「换个名字重来」「删掉再建个同名的」都不算迁移完成**；判断引用有没有跟上，唯一依据是**引用方有没有重新解析过**（重部署 / 重启），不是新对象有没有建好、名字对不对。这是「钉住名字」之外的一层——钉住的是名字，绑定的却是 ID。
- **成熟度阶段是可以写进契约的承诺，而且要分「接口稳定性」与「实现成熟度」两栏**：官方三阶段各自承诺明确——Alpha（**预期重大变化**，文档必须写明 limitations，部分需申请）；Beta（默认阶段，**可能仍在调整最终行为、定价与规模上限**）；GA（稳定、可用于生产，**无计划的破坏性变更**）。同时官方专门澄清：`_experimental_` 这类标记**只是 SDK / API 稳定性概念，不代表基础设施成熟度**，常见情形是 **API 早早稳定而后端仍在成熟**，也可能相反。→ 判据：**「这个依赖处在哪个阶段」不是形容词，是一组可引用的承诺**（能不能改、改多少、要不要申请）；**接口稳定 ≠ 实现稳定，两栏必须分开写**——合成一句「已稳定」会把「接口不变但后端仍在改」这种最常见状态藏起来。
- **破坏性变更落在版本号的哪一位，是有明文规则的**：官方声明破坏性变更**只发生在 `X.Y.Z` 的 `Y` 位递增**；弃用先**保持可用并持续告警**，之后再强制。→ 判据：**「这次升级会不会破坏我」可以从版本位直接读出来**——先看 Y 位动没动，再看有没有在吃弃用告警；两件都没发生，就不必按破坏性升级准备。
- **「什么时候允许整体失败」由进程类型决定，不由重试次数决定**：官方的两套行为——**临时 / 一次性应用**崩溃后重试，**超过失败率上限就整批失败并把异常上抛给调用方**；**已部署 / 对外服务**则**无限重试**，靠 **crash-loop 退避**给新建容器降速。→ 判据：**对外服务的失败策略不能是「失败就整体挂掉」**（那等于自断服务），只能「降速 + 持续重试」；反过来，批处理任务不能无限重试（那等于永不收敛）。**两个方向相反，判据是「有没有人在等这个进程活着」**。
- 与 §版本是不可变快照、端点决定谁跟最新版 分工：那条管**入口要不要钉版本、漂移从哪来**；本条管**钉住之后底层绑的是 ID 而不是名字，以及替换/重建为什么救不回已有引用**。与 §Dependency Guard 分工：那条管**接口面与数值面的破坏面**；本条补**成熟度承诺面与失败策略面**。
- **提升层**：可复用 Skill（发布与依赖维护）。

## 覆盖型配置的拆除顺序是硬约束；能靠「让请求等」解决的一致性，不要用「阻断发布」（来源：trigger.dev 官方 `trigger.dev/docs/deployment/version-skew-protection.md` + `/deployment/atomic-deployment.md`，2026-09-23 r153-C 独立实拉首读，清单外新信源）
- **覆盖型开关在「无害」与「全挂」之间没有中间态，而且它随时会跳过去**：官方写明，只要环境变量 `TRIGGER_VERSION` 指向的版本在那个环境里**存在**，它就**持续获胜**（所以新旧两套机制能共存、没有坏的中间状态）；但**一旦它指向该环境不存在的版本，每一次触发都直接以 `422` 失败**，而被它压制的机制根本救不了。→ 判据：**删除一个「覆盖型配置」的动作顺序是硬约束**：①先确认接管者真的生效 → ②再删覆盖者。官方把这两步的前后写死了（第 4 步不可选，且不能早于第 2 步）。**风险不是「删了回到默认」，而是「不删就永远留着一颗随时引爆的雷」**——它今天赢得很安静，明天上游一换版本就变成全量 422。
- **迁移时不能假设「新的上了、旧的自动失效」**：两套机制能同时在场且不冲突，恰恰是因为其中一个「keeps winning」。→ 判据：**判定迁移是否完成的唯一依据是「现在是谁在赢、退出条件是什么」**，不是「新的已经部署了」。残留的旧开关不会报错，它只会继续按自己的优先级决定行为。
- **同一类一致性问题有两条相反的路线，优先选「等待式」**：官方给的对比很清楚——**阻断式（原子部署）**：每次发布做**两次**部署、**阻断**上游发布直到本侧构建完成、必须关掉上游的自动域名分配、只覆盖生产环境、靠一个环境级设置来配置；**等待式（版本偏斜保护）**：一次部署、**从不阻断**、不改上游任何开关、覆盖生产/预发/预览三个环境、「**id 本身就是契约**」无需配置。代价差异也很直白：等待式下「构建落地之前触发的运行会**先等、再跑在正确版本上**」，阻断式下这些运行「跑在上一版」。→ 判据：**能用「让请求等一会儿」换到的一致性的，就不要用「卡住上游发布」换**——前者把代价放在延迟上（可控、可观测），后者把代价放在耦合与失败面上（上游被卡住、配置多一层、环境少覆盖一个）。反过来说，**只有当「必须先拦住、绝不允许跑在旧版」才是硬需求时，阻断式才值得**。
- **约定优于配置在这一条上的具体形态**：等待式方案明确说「无需任何配置——**id 就是契约**」。→ 判据：**凡是要靠一个额外开关才能成立的一致性保证，都是可以在迁移里被漏掉的那一种**；把契约压在**已经必然存在的东西**上（如本次部署的 id），就消除了「忘了配置」这个失败模式。
- 与 §版本是不可变快照、端点决定谁跟最新版 分工：那条管**入口要不要钉版本、漂移从哪来**；本条管**跨系统发布如何保持版本一致：用阻断还是用等待，以及覆盖型开关怎么安全退役**。与 §关键环境的准入闸门要做成动作级硬约束 分工：那条管**发布门禁怎么做成绕不过去**；本条管**部署期间的版本错配怎么消掉**。
- **提升层**：可复用 Skill（发布与依赖维护）。


## 评测集不是真理，是会烂的版本化产物：四个静默腐烂点（来源：Future AGI《LLM Eval Data Drift Detection in 2026》，2026-09-23 豆包 r155-B 实拉取证，2026-09-24 r156-B WB 审计独点属实后落地）
- **①把 golden set 当 ground truth 而不是 versioned artifact**：永不刷新 → 它慢慢变成"只代表上线那天"。判据：**golden set 必须带版本号与 changelog，改了要能说清改了什么**。
- **②没有输入分布监控**：生产分布漂移、长尾失覆盖，评测分照样好看。判据：**评测集要定期补生产日志样本**，否则它测的是旧世界。
- **③prompt 模板与数据集分仓版本化**：模板上了线、数据集还在评旧契约。判据：**模板与数据集的兼容性是一次发布的一部分**，不能各自发布。
- **④没有检索语料快照**：索引会动，数据集在测一个已不存在的检索结果。判据：**依赖检索的评测必须钉语料快照**，否则失败可能是语料变了而不是 agent 退步。
- 配套缓解：changelog + provenance 元数据 + 版本化发布 + schema 校验 + 补生产样本。
- 与 §输入/评测集版本化 分工：那条管「没版本不许续跑」（能不能复现）；**本条管「有了版本之后它是怎么烂的」**（还是不是原来那个东西）。


## 组件身份用只读指纹钉住：指纹不变不等于内容没变（来源：CrewAI 官方 `docs.crewai.com/v1.15.22/en/guides/advanced/fingerprinting`，2026-09-24 r157-A 独立实拉首读）
- **身份三件套，且只读**：每个组件创建时自动拿到 UUID + 创建时间戳 + 可自定义 metadata；UUID 与时间戳**不可手动设置、不可覆盖**，指纹通过只读属性暴露。判据：**审计链要的是「谁在什么时候被造出来」，这个字段不能由被审计方自己填**。
- **★改了属性，指纹不变**：官方示例明确「把 agent 的 goal 改掉，指纹完全一致」。判据：**指纹稳定 ≠ 行为稳定**——拿指纹做「有没有变」的判断会全部漏掉内容级变更；内容变更要靠内容哈希/版本，不靠身份指纹。
- **需要跨运行对齐时用确定性指纹**：`Fingerprint.generate(seed=...)` 同一个 seed 恒得同一个指纹，可带 metadata。判据：**随机指纹用于「这次运行的这个实例」，确定性指纹用于「跨运行认出同一个东西」**，两种用途别混用。
- 与 §「名字」不是「身份」 分工：那条讲**同名重建救不回老引用**；本条讲**身份字段本身不该变、以及它不能拿来证明内容未变**。


## 能力换代会让旧参数失效：迁移必须重审"禁用类 / 档位类"设置（来源：Pydantic AI 官方 pydantic.dev/docs/ai/capabilities/thinking，2026-09-24 r160-C 独立重拉首读）
- **★换代是"旧写法被移除"而不是"被兼容"**：扩展思考（`type: enabled` + `budget_tokens`）在 Opus 4.6 上已弃用，在 4.7 / 4.8 / 5 / 5.5 与 Sonnet 5 上**直接移除**，必须改用自适应思考。判据：**升级模型版本时，"禁用/档位/budget"这类设置是首要重审对象，其它参数可以先放**。
- **★同一族内不同代的组合约束不同**：Opus 5 在**显式禁用思考**时会拒绝 `xhigh`/`max` 档（Opus 4.8 却接受这组组合）→ 迁移时"原来能跑的参数组合"会变成 400。判据：**约束是"模型 × 设置组合"级别的，不是模型级别的**。
- **★"能不能关"逐代收紧**：Opus 5.5 已无法禁用思考（禁用请求在每个档位都被拒），要降开销只能改 `effort`。判据：**把"关闭某能力"写进方案前先确认目标版本还支不支持关**。
- **★成本字段是子集不是增量**：思考 token 计入 `output_tokens`（可读子集，不是额外加项），没有思考时该字段**整个省略**。判据：**做成本归因时不要把它当成加项重复计，也不要因为字段缺失就判定计量坏了**。
- **框架提前拦而不是让厂商报错**：不合法的组合会在发请求**之前**抛用户错误，而不是等厂商的 400。判据：**"报错来自本地"通常意味着这是已知约束，去查组合表而不是去查网络**。


## 派生数据的生命周期：底座一换，存量整批失效（来源：豆包 r160-C 实拉 Swfte 2026-05-04 + Red Hat Enterprise guide，2026-09-24 WB 审计裁定落地）
- **★五档刷新模式，按新鲜度与成本选**：Batch nightly reindex（4–12h，稳定语料）／Incremental upsert（分钟级，小文档）／CDC streaming（秒级，库驱动）／Versioned shadow index（秒级，**零停机**）／Manual（策展内容）。判据：**先定"允许陈旧多久"，再选刷新档**。
- **★生产上多数是"增量 + 周期全量补漏"**：增量负责新改文档，每周全量负责兜住增量漏掉的。判据：**只做增量一定会积累静默缺口**。
- **★换底座模型＝存量全部失效**：升级 embedding 模型后，**已有向量与新查询不再处于同一语义空间** → 必须全量重建或分阶段迁移（双版本并存）。**改切分策略同理**。判据：**任何"由旧底座算出来的派生数据"在换底座那一刻起就作废，这不是性能问题是正确性问题**。
- **自动化刷新消除的是"隐藏的陈旧答案"风险**：陈旧索引不会报错，只会给出看起来正常的旧答案。判据：**没有刷新机制时，失败模式是"答得挺像但已经过期"**。


## 发布三线并行安全门 + 回滚就绪（来源：腾讯 SkillHub skillhub.cn 实拉，2026-09-24 r166-B 独立实拉首读）
- 上架前三线并行安全扫描：内容合规过滤 + 漏洞扫描（科恩实验室）+ AI 模型安全评估（云鼎实验室），全过才上架，任一不过即拒——是 AND 门不是 OR。
- 实名认证是发布身份前提：发布者身份经核身后才允许发，信息加密只用于核实。
- 版本可追溯随时回滚：每次发布版本留痕，出问题可回滚到上一可用版本——发布前必须确认回滚路径存在且验证过。
- 判据：任何对外发布的技能或产物，发布门 = 多道独立安全检查全过加回滚就绪；少一道就别发。

## 运行中代码的版本策略：钉死还是自动升级，决定兼容性责任归谁（来源：Temporal 官方 docs 2026-09-25 独立实拉 —— worker-versioning、patching）
- **每个运行中的任务都要显式声明版本行为**：`Pinned`（钉在当前 worker 版本）或 `Auto-Upgrade`（自动跟到最新版本）。**选 Auto-Upgrade 就等于把「代码要能重放旧执行」的兼容性责任接过来**——必须自己用 patch/version 分支保证旧历史在新代码上跑得通；选 Pinned 则安全但会停留在旧代码上。→ 判据：**版本的兼容性责任跟着策略走**——没有声明策略的「顺手升级」等于默认承担了兼容性风险却没人管；与 rel §换底座模型＝存量全部失效 同源：**改动对存量任务的生效范围是发布决策的一部分**。
- **「独立动作」要单独识别**：跑在**不属于本流程所属版本队列**上的动作称为独立动作——它按自己队列的当前版本启动，不跟随调用方的版本。→ 判据：**跨队列/跨服务调用会切断版本继承**，这类调用的版本语义要单独声明，不能想当然认为「调用方什么版本它就什么版本」。
- **新执行继承版本是有条件的**：子流程**只在它的队列属于父流程那个版本时才继承**父版本，否则从自己队列的当前版本起；Continue-As-New 链会继承 Pinned 版本。→ 判据：**继承链里只要有一跳跨到别的队列/别的服务，版本继承就断了**——发布时要沿继承链逐跳确认，而不是只看入口那一处。
- 提升层：发布 / 工作流。

## r184 候选池消化（来源 Qoder r210 / r211 · 2026-09-25 实拉核验，4 点全库 0 命中净新）
- **审核同线程勿开替代 PR（210B8）**：发版前的代码审核必须在**同一 thread/PR** 上推进，不要另开一个"替代 PR"绕过已开始的评审；替代 PR 会让评审上下文分裂、已提意见作废。判据：评审进行中只更新原 PR，新开 PR=评审失效。
- **迁移丢失清单（210B12）**：做技能/配置迁移时维护一份**丢失清单**——哪些字段/行为/默认值在目标格式里没有对应、会静默丢失；清单空才叫"无损迁移"，非空必须显式告知用户并给兜底。
- **官方 validator 契约＋lenient 两档自建（211C6）**：有官方校验器就用官方契约（字段/格式以官方为准）；没有时自建**两档**校验器——strict（发布门用，全过才发）与 lenient（本地预览用，只标可疑不阻断）；两档共用同一份规则定义，lenient 只是放宽阈值。
- **默认值翻转写迁移语义（211C8）**：当某个默认值**翻转**（true→false 或反之）时，必须写一条**迁移语义说明**——旧用户在哪天之前按旧默认行为、之后按新默认，且提供回退开关；默认值翻转本质是行为破坏性变更，不准"悄悄改"。

## 主环境升级前必须存在"可回退点"：备份 → 隔离试跑 → 再升级主环境（来源：Langflow 官方 `docs.langflow.org/next/release-notes`，2026-09-25 r188-C 独立实拉首读复核；本条来自 Qoder r222 批在 live 的未版本化写入，经实拉复核后正式落版）
- 官方原文（升级隔离）：`If you want to isolate the new version, you must install Langflow Desktop on a separate physical or virtual machine, and then import your flows to the new ...`。→ 判据：**"就地升级 + 出问题再回滚"不是回退方案，是赌博**——真正的可回退点由两件东西组成：**可导入的数据备份（导出）** + **一个与生产隔离的、跑过新版本的验证环境**；**破坏性变更只有在隔离环境里验证过才算验证过**。
- **★升级动作的顺序不可压缩**：先导出备份 → 在独立 venv / VM / 容器装新版本 → 导入数据跑一遍 → 通过后再升主环境。→ 判据：**升级路径上"备份"和"隔离"是两道不同的闸**——备份防的是"回不去"，隔离防的是"没试过就上"；**只做备份不隔离 = 带着一份可能已经被新版本写坏的数据回退**。
- 与 §依赖版本按引入时刻冻结 + 升级前先快照（wb-skill-authoring r187-A）、§版本兼容单向不等式（wb-execute-discipline r188-A）分工：那两条管**版本怎么钉、两端谁先动**；本条管**动之前必须准备好什么**——**可回退点是升级的前置条件，不是升级失败后的补救**。
- **提升层**：工作流 / 部署（升级与回退）。

## 会让整体失败的外部依赖，必须写成前置检查而不是"注意事项"（来源：同 `docs/api_data_update.md`「Notes」，2026-09-27 实拉）
- **原文要点**：全文末尾 Notes 只有三条，其中两条是硬前置：`The \`git\` binary must be available in the server's PATH.` 与 `The server must be able to reach \`github.com\` on port 443.`
- 判据：**把"没有它整条链路就跑不起来"的条件写进 Notes，等于把一次部署期就能发现的缺失推迟成一次运行期的报错**。缺失 `git` 时这个功能不是"降级"，是 100% 失败——失败现场表现为 `exit status 128`，和真正的网络故障、权限问题长得几乎一样，于是排查从"环境少了个二进制"变成"为什么 clone 不通"。
- 落地形状：这类依赖要在**启动自检 / 部署清单**里显式列出并当场验证（二进制在 PATH？目标主机端口可达？），验证失败要**在调用之前**报出，而不是等第一次真实调用。判据：**一个条件的失败概率与失败成本都高，它就该有独立的检查点**；只写在文档里，检查点就落在了读者的注意力上。
- 反模式：把前置依赖塞进 README 的 Notes / 注意事项章节；或只在使用失败后的错误信息里才提到"可能需要安装 X"。
- 与 §主环境升级前必须存在"可回退点" 分工：**那条管"升级动作之前要准备好什么"，本条管"运行/部署之前要先验掉哪些会致命的缺失"**。
- **提升层**：部署 / 工作流。

## 依赖启动要有健康门，进程要分级，循环依赖用"持续重试"破解（来源：腾讯 AI-Infra-Guard `docs/api-checker-integration.md` Docker Compose 段，2026-09-27 r198-C 实拉）
- **★先起依赖、健康后再起主体**：依赖服务暴露健康检查端点，主体启动前先探活，不健康就不起。判据：**同时启动 = 主体必然在依赖未就绪时打一批超时，然后要么崩要么带着降级状态继续跑**。
- **★把循环依赖改成"一方持续重试连接"**：A 要等 B、B 又要等 A 时，让其中一方启动后**持续尝试连接**而不是声明依赖关系，环就解开了。判据：**声明式依赖图表达不了"可以晚到但不能不到"，强行声明只会让编排器拒绝启动**。
- **★进程要分关键与非关键，重启策略不同**：关键进程退出 → 整体重启（它的状态不可重建）；非关键进程退出 → 由入口脚本单独拉起，**不影响关键进程**。判据：**一律整体重启 = 一个辅助组件的抖动把主服务拖着一起冷启动；一律单独拉起 = 关键进程带着残缺状态继续服务**。
- **★最小暴露面：内部端口不上宿主映射**：辅助服务的端口只开在内部网络，绕过统一访问控制等于绕过鉴权、审计与限流。判据：**多开一个映射端口，就多一条不走网关的路**。
- **★升版时先修正数据卷权限，再降权运行**：旧卷的属主可能是 root，升级脚本要先把权限归位，然后以非 root 用户跑业务进程。判据：**直接降权跑，第一个写操作就会因为卷不可写而失败，而报错会指向业务代码而不是权限**。
- 与 §前置检查（外部依赖）的分工：那条管"运行前把依赖查一遍"；本条管"运行时这些依赖按什么顺序起、挂了各自怎么办"。

## 改一个共享文件，必须连带 bump 所有 import 它或受它影响的组件版本（来源：Pipedream docs《Components Guidelines and Patterns》§Versioning，2026-09-27 r200-A 实拉 43,774B）

- **★版本号声称的是"内容"；改动传播到依赖方之后，依赖方不 bump 就等于版本号在撒谎**：原文规则 "if you update a file, you must increment the versions of all components that import or are affected by the updated file"。判据：**改的是共享文件，bump 就不是一次而是 N 次**；只 bump 被直接编辑的那个文件，等于给下游发了一个内容变了、版本号没变的包。
- **★本地反复自增出来的版本不是发布版本**：开发期在自己账号里可能已经把版本推到 `0.1.5`，提交时要把它"归位"到注册表里应有的号（新增组件 `0.0.1`；原版本 `0.1.0` 修 bug → `0.1.1`）。判据：**发布版本号按"这次改动相对已发布版本属于哪一档"算，不按本地累计自增算**。
- **★改动级别与三档号要对齐**：MAJOR=不兼容 API 变更 / MINOR=向后兼容地加功能 / PATCH=向后兼容地修 bug。判据：**先定性再 bump**——凭"改了不少就加 MINOR"，会一路把破坏性变更藏进小版本。
- 与 §依赖健康门、§循环依赖 的分工：那两条管"依赖能不能升、升之前过什么门"；本条管"**升级动作本身要传染到哪些版本号**"。
- 提升层：工作流 / 可复用 Skill。

## 安装态声明式对账：启动即 reconcile，缺失即装、版本即纠、**多余即卸**（来源：docs.n8n.io`integrations/community-nodes/installation-and-management/environment-variable-installation.md` 2026-09-28 r283-C 独立 curl 实拉原文核验）
- **实证**：`N8N_COMMUNITY_PACKAGES_MANAGED_BY_ENV=true` → 原文 "n8n **reconciles the installed packages against the list on every startup, installing missing packages, correcting versions, and uninstalling packages not in the list**"，且启用瞬间就会卸掉不在名单内的包（官方用 warning hint 强调），**Community nodes 设置页同时转为只读**；每条 `{name, version?, checksum?}`，`checksum` 为 **SHA-512（`sha512-...`）且要求 `version` 已设**；未列入 vetted registry 的包则不会跨重启对齐版本；另有官方 blocklist。
- **判据**：常见的安装审计只做**单向**——「有没有在清单里的都装上」；真正的声明式管理多一个**反向动作：不在清单里的被视为漂移并清除**。少了反向动作，手工装的东西会永久残留，声明清单与实际状态逐渐分叉而无人察觉。配套两点：① 设置页转只读，杜绝"UI 手工改一口"；② 校验值（checksum）必须绑定具体版本号，否则摘要没有锚点。
- **落地动作**：技能/依赖目录维护时，每季度做一次双向对账表（缺装 / 版本不符 / **未在册**），第三类的处置要显式决策（补进清单 or 卸载），不得默认放过。
- 提升层：工作流 / 可复用 Skill。触发词：声明式安装、reconcile、多余即卸、MANAGED_BY_ENV、漂移清除、设置页只读、sha512 绑定版本、blocklist。

## 发布是一次「可部分生效」的变更，不是一个布尔事件（来源：docs.n8n.io 发布态 machine 2026-09-28 r283-C 经 Qoder r317-Q-B 实拉取证 + WB 判重复核）
- **实证**：publish 按钮共有 8 态，其中 **`Published, partial`**（部分 trigger 激活失败 → **不回滚**，保留已激活的，可重新发布）与 `Failed to publish`（全失败但已发布版本仍然保留）；publish 是异步的，且只注册发生变化的 trigger。
- **判据**：**「没发布成功」不等于「什么都没变」**。部分成功且不回滚意味着此刻线上处于一个混合态：一部分单元已经按新逻辑跑，另一部分还是旧的。此时若简单地"重来一次"，就要保证它是幂等的；若简单地"回滚键址"（以为一切未变），就会漏掉已经生效的那部分。
- **落地动作**：发布动作必须产出三件事——① 哪些单元已生效的清单；② 哪些未生效及失败原因；③ 重发的入口只对未生效部分起作用。只返回一个成功/失败布尔位的发布接口，验收时判不合格。
- 提升层：工作流。触发词：Published, partial、部分成功不回滚、发布异步、只注册变化的 trigger、混合态、幂等重发。

## 版本不是说删就删：具名免回收、产生点要显式、 可用性按套餐分档（来源：docs.n8n.io 版本与源码管理章 2026-09-28 r283-C 经 Qoder r317-Q-B 实拉取证 + WB 判重复核）
- **实证**：**Named versions 永不被自动裁剪**；Draft 与 Latest 不可删；版本创建点＝保存 / Restore（恢复前会先存当前）/ **Git pull**（版本存在实例库、**不进 Git**），而**改 workflow settings 不产生版本**；可用性阶梯：全量 Enterprise / Cloud Pro 近 5 天 / 所有用户近 24 小时。
- **判据**：自动裁剪是常态时，**必须有"钉住"机制**让关键版本免于回收；同时要明确定义**哪些动作产生版本、哪些不产生**——"改了配置却不留版本"是典型的审计盲点（改了什么、什么时候改的，全部不可查）。
- **落地动作**：发布物做三件事：① 重要版本打具名标签，标记对自动回收免疫；② 列出"产生版本/不产生版本"的动作白名单，把配置类改动也纳入留痕；③ 声明历史版本的可用窗口，避免用户以为"旧版本永远能回滚"。
- 提升层：工作流。触发词：具名版本、不被裁剪、版本产生点、改设置不产生版本、恢复先存当前、可用性阶梯、钉住版本。

## 依赖写成区间，就必须同时定义「怎么解析」与「解不出来怎么报」（来源：code.claude.com/docs/en/plugins/dependencies.md 2026-09-28 r283-C 经 Qoder r317-Q-B 实拉取证 + WB 判重复核）
- **实证**：`plugin.json` 的 `dependencies` 数组支持 semver 区间 `^2.0` / `~2.1.0`；发版靠 git tag **`<plugin-name>--v<version>`** + `claude plugin tag --push`；**区间重叠时取最高**；解不出区间时报**具名错误** `has conflicting version requirements` / `Dependency … has no git tag satisfying`；跨市场依赖需显式开关 `allowCrossMarketplaceDependenciesOn`。
- **判据**：只说"我依赖 ^2.0"是不够的——**区间必须配解析规则**（区间重叠时怎么办）与**报错面**（解析失败时的具名错误）。只锁具名版本或只写区间都不完整：前者失去兼容弹性，后者失去确定性。报错必须具名，否则使用者只会看到安装失败而不知道是哪一条区间无法满足。
- **落地动作**：声明依赖时同时给出：区间写法 + 冲突解析策略 + 失败时的具名错误信息；跨来源依赖显式开白，不静默放行。
- 提升层：可复用 Skill。触发词：semver 区间、取最高、has no git tag satisfying、区间重叠、跨市场依赖、依赖解析规则、报错具名。

## 更新与运行态解耦：旧副本延迟回收，批量更新要抖动（来源：code.claude.com/docs/en/plugins/loading.md 2026-09-28 r283-C 经 Qoder r317-Q-B 实拉取证 + WB 判重复核）
- **实证**：**旧版本缓存目录后台清理要等 14 天后才删**（官方理由：保住已经在跑的会话）；交互会话在首条消息之后**随机延迟最长十分钟**再做后台自动更新；改盘后需 `/reload-plugins` 或新会话才生效；`--plugin-dir` 与某个 id 同名的副本**不加载**。
- **判据**：**替换一个正在被使用的东西，不能就地删除**。两条具体做法：① 旧版本保留到"确认没有会话在用它"再回收（这里用 14 天的粗粒度窗口）；② 批量更新加**随机抖动**，避免所有会话在同一时刻涌去拉更新（雷同群效应会造成自我造成的流量峰）。
- **落地动作**：热更新方案写明三个数——旧副本保留窗口、自动更新的抖动范围、变更何时对新会话生效；三者缺一，更新就是不可控的。
- 提升层：工作流。触发词：延迟回收、14 天、随机抖动、autoupdate 削峰、旧副本、reload 才生效、同名副本不加载。

## 更新通道数与回滚能力必须成对设计；一条外发通道不等于一个开关（来源：docs.openclaw.ai`/clawhub` 与 `/platforms` 2026-09-28 r283-C 经 Qoder r317-Q-B 实拉取证 + WB 判重复核）
- **实证**：① `openclaw update --channel` **只有 stable / dev 两档**，且**文档通篇没有回滚章节**——开启多通道却没有降级路径。② **遥测双开关**：产品分析受环境变量控制，而"部署快照"每日上报（副本数/CPU/内存/版本/DB-Redis RTT/execution mode/sandbox memory/concurrency）**不受环境变量控制、只能在 UI 关**。③ 相关：依赖动作锁 commit SHA 而非 tag；动作的"己读过状況"由 systemd plist 管理。
- **判据**：① **没有文档化的回滚路径，就不该开第二个更新通道**——通道越多、越需要有路返回。② **"我把开关都关了"这个结论需要逐个通道验证**：同一产品的不同外发分属不同控制面（环境变量 / UI），关掉**看得见的那个**不等于把两个都关了。审计外发面时，必须枚举控制面而不是枚举直觉里的开关。
- **落地动作**：给出回滚路径（具名版本→cd→如何装回）之后才允许发布第二个更新通道；清点遥测时按"控制面清单"（环境变量 / UI / 后台服务）逐项确认，并写下 UI 才能关的那几项。
- 提升层：工具 / 工作流。触发词：更新通道、没有回滚章节、stable/dev、遥测双开关、部署快照、UI 才能关、控制面清点。

## 限速的正确实现是「入队匀速」，不是丢弃也不是 sleep；漏跑要自动重处理（来源：Make Help Center `scenario-rate-limits-for-instant-triggers.md`（createdAt 2025-07-28）2026-09-29 r285-A 独立实拉 200 逐句核验）
- 原文："When a scenario reaches its configured scenario run limit, it queues and processes requests gradually as the limit allows" / "Sudden spikes get distributed evenly" / "**Missed executions get reprocessed automatically**"；节奏由系统处理，"no sleep modules needed"。
- 与已落 ponytail 1.74.0「入队不丢事件」互为官方佐证（那条是计费侧，本条是执行侧）。
- 同族附证：n8n `N8N_SCHEDULER_MISFIRE_GRACE=60` + `N8N_SCHEDULER_RETENTION=86400` 与 `…_FAILED_RETENTION=604800` —— **成功与失败账本分档定窗**，不要共用一个保留期。
- ⚠ 同一厂商同一问题的官方答复会随时段翻转（旧社区口径相反），判据以**带 createdAt 的文档页**为准。

## 移除公告必须自带迁移路径；升级期的告警只提示、不代劳、不阻断（来源：docs.openclaw.ai《BlueBubbles removal and the imsg iMessage path》与《Auth credential semantics》2026-09-29 r294-B 独立 curl 实拉 4,187B + 24,733B 核验）
- 原文（移除）："BlueBubbles support was **removed** from OpenClaw. Use the official iMessage plugin with **imsg** for new and **migrated** iMessage setups."——公告本体就给出替代件与"存量怎么迁"两个答案。
- 原文（升级告警）：自 2026.9.5 起原生 Codex 登录不再供给 runtime-only 的 `openai:default` profile；若该 OAuth profile 仍被声明但不在凭据库内，`openclaw doctor --fix`、Doctor lint、Gateway 启动**都会告警并给出导入命令**，但"**The warning does not copy credentials or block the update.**"；同类：`AUTH_PROFILE_MIGRATION_REQUIRED` "**blocks only those providers**, including their auth aliases; unrelated provider auth remains available."
- **落地动作**：① 写移除公告时同时写三件事——**移除什么 / 用什么替代 / 存量怎么迁**（"new and migrated setups"两个词一个都不能少）；只说"已移除"不给迁移路径的公告等于把成本转嫁给用户。② 升级期的兼容告警设计成**提示 + 给命令 + 不阻断**：不代为复制/迁移凭据（越权且不可逆），也不卡住更新；③ **迁移阻断要按 provider 收敛**——迁移中只冻结受影响的提供方及其别名，不要让一个 provider 的迁移态株连全部凭据。
- 提升层：工作流/工具。触发词：移除公告、迁移路径、imsg、升级告警不阻断、doctor --fix、AUTH_PROFILE_MIGRATION_REQUIRED、只阻断受影响提供方。

## 依赖升级有「阶梯硬上限」：bundled 依赖跨多个 minor 跃迁必须走声明的 staged 逐级路径，跳级不受支持（来源：Dify 1.17.1 GitHub release WARNING 2026-09-29 r336-Q-C gh api 实拉；与 §破坏面评估 互补——那条管"升不升"，本条管"跃迁跨度本身有硬上限"）
- 原文：自托管用 bundled Weaviate 者，升级到 1.17.1 前必须完成**手动分阶段（staged）升级**；Weaviate `1.27.0→1.39.2` **跨 12 个 minor，跳过 minors 不受支持**；「Pulling and restarting can **silently and permanently break** vector search」。
- 判据：① **跨多个 minor 的跃迁不是自由跳板**——很多 bundled 依赖只声明对相邻 minor 的兼容，跳级意味着中间每一级的 schema 迁移脚本都没跑，存量数据停在旧格式；② **朴素「拉新版 + 重启」是静默且永久损坏存量的路径**——它不报错，只是让某些功能（如向量检索）悄无声息地坏掉，且不可逆；③ 这类无声失败模式必须写成升级说明**顶部显式警告**，不能藏在 changelog 中段；④ 升级前先问"目标版本相对当前版本跨了几个 minor、中间每级有没有必须依次跑的迁移"——跨级多就走 staged 逐级，别押跳级成功。
- 提升层：工作流/工具。触发词：依赖升级阶梯、staged 逐级、跨 minor 跳级不受支持、静默永久损坏、朴素重启即损坏。

## 破坏面预检可以做成「产品内版本化规则集」：升级时对存量自动检测，检测器自身须容错（来源：n8n@2.40.0「v3 breaking change rule for the storage directory rename」#38423 + n8n@2.41.0「Keep breaking change detection running when a rule throws」#38738 2026-09-29 r336-Q-C gh api 实拉；与 §破坏面评估 互补——那条是人工查，本条是让检测自动化、版本化、可容错）
- 原文：n8n 把破坏性变更检测做成**版本化规则集**（v3 登记 storage 目录重命名这类破坏面），升级流程中对存量实例执行；且检测器要求**单条规则抛错不中断其余规则扫描**；弃用项就地警告（deprecated node / env var）而非等运行报错。
- 判据：① 破坏性变更检测**按版本登记**比"一个全局开关"更稳——每个大版本引入的破坏面写成对应版本的规则，升级到哪版就跑哪版的规则，不会漏也不会误伤旧实例；② **检测器必须容错**：一条规则因为边界数据抛错，不该拖垮整个扫描，否则一个坏规则就能让所有破坏面检查失效；③ 弃用要**就地警告**（在声明/加载处提示），而不是等运行时炸了才发现某人还在用被弃用的节点/环境变量；④ 对自研系统：升级脚本里把"破坏性变更"写成**带版本号的规则集 + 逐条独立 try**，比散落在代码里的 if 更可审计、可回退。
- 提升层：工作流/工具。触发词：破坏面预检、版本化规则集、单规则容错、弃用就地警告、breaking change detection。


## 供给面一致性要能机检：in-tree == lockfile == upstream 三方比对，发布即通知下游重钉（来源：github.com/full-stack-skills/skills-toolchain README 2026-09-29 r319B api.github.com 实拉 200）
- 原文：L0 vendor tooling 是 lockfile schema / lint gate / vendor 脚本的单一归属；`skill_vendor.py` 提供 `update`（取钉住源、整体替换、重算 digest）与 `check`（**in-tree == lockfile == upstream**）两个动作且 self-tested；`release-tag.yml` 在 push 到 main 后打不可变 tag + 发 Release，并 **dispatch `toolchain-updated` 事件通知下游**；`lint_skills.py` 与 `skill_vendor.py` 自身**经变异测试**（`tests/test_lint_skills.py` / `test_skill_vendor.py`）。
- 判据：① 三方比对缺任一环都不成立——只比 in-tree 与 lockfile 会漏掉"上游被改而两边都没动"，只比 lockfile 与 upstream 会漏掉"本地被人手改过"；② 版本钉住不能只写锁文件，**发布侧要主动广播**（dispatch 事件）让下游重钉 SHA，否则下游永远停在旧钉；③ 治理脚本本身要有测试，且用**变异测试**验证（故意改坏一处，看测试是否失败），否则 lint 形同虚设；④ 自研：把"校验本地副本 + 锁 + 上游三方一致"做成一条可在 CI 跑的命令，任何一环不等即失败退出，不让"看起来装上了"通过。
- 提升层：工具/工作流。触发词：lockfile、三方一致、digest、重钉 SHA、dispatch、变异测试、vendor 校验。

## 信任表达两条相反路线：trust tier 分级 gate vs 机器可读 trust record 清单（来源：developer.nvidia.com skill evaluator / verified skills 两文 2026-09-29 r340-Q-A 实拉；对照 arXiv 2602.12430 v4 四级 gate 权限模型）
- 原文：NVIDIA 明确**不设 trust tier**，改用 **machine-readable trust record 元数据文件**承载 authorship / license / 依赖链 / 已知限制；与"按信任等级分档授予权限（四级 gate）"构成路线对立。配套：manifest = 主 SKILL.md + counterexample 评测文件 + registry JSON，**negative case 默认不自动生成、须人显式写入**。
- 判据：① 分级 gate 的问题是"等级由谁定、降级怎么通知"；清单式 record 的问题是"消费者得自己读"——选型时先问"我的消费方能读懂清单吗"，能读就用 record（更抗单点裁定），不能读才用 tier；② 无论哪条路线，**已知限制必须随包携带**（tier 写进等级描述、record 写进字段），不写限制的信任表达等于背书；③ 负例必须人工写：自动生成负例会退化成"模型已经会做的事"，测不出真失败。
- 提升层：工具/可复用 Skill。触发词：trust tier、trust record、信任清单、负例人工写、已知限制随包。

## 本地来源（file:// 与本地路径安装）必须同权入锁并算目录内容哈希，遥测把绝对路径脱敏为 generic 标记，否则本地安装就是审计盲区（来源：vercel-labs/skills bcdcee67，2026-09-30 r320B 实拉）

## 自助撤回的资格由注册表机检（依赖反查/下载窗口/维护者数）+ 整包撤回后同名 24h 禁发冷却窗 + 显式不可逆 + 不合格走 deprecate 降级档（来源：docs.npmjs.com/policies/unpublish，2026-09-30 r321C 独立实拉 508,379B；细则见 references/knowledge-base.md §r321C）

## 发布与撤销生命周期 2026：撤回四模式/可恢复性/弃用通知/sunset 时间表/供应链信任面（来源：docs.npmjs.com policies/unpublish+unpublishing+deprecating+trusted-publishers/doc.rust-lang.org publishing+cargo-yank/golang retract/learn.microsoft.com Azure Artifacts×6/docs.github.com packages/npmjs.com policies/privacy/pm-claude-skills api-versioning-strategy/apiscout/semver.org/docsie/releasepad/theneo/alicinaroglu/beefed/talkthinkdo/dev trknhr/Z-M-Huang vcp/vulert/kfchou/bastion/lidge-jun/infoq npm staged×2/pypi blog 14-days/colony-sdk RELEASING/toughcrowdhq RELEASING，r322A，与 §版本级状态机/§撤回资格机检互补——那些条管"撤回的资格与状态"，本条管"四生态语义对照+可恢复性+告知义务+供应链信任面"）
- **撤回四模式对照**：npm=真删（registry 删条目+tarball；72h 内新包无依赖可任意撤；>72h 需无依赖+周下载<300+单一 maintainer 三资格机检）；PyPI=不支持真 unpublish（yank 禁新装+publish fixed version）；crates.io=permanent archive（永不删版本，yank 只移出 index 不删数据——"no new dependencies, but all existing dependencies continue to work"）；Go retract=软撤回（@latest 跳过但显式请求仍可得）。**判据：引用生态撤回语义前先查"真删/禁新装/禁新依赖/软撤回"哪种模式**。
- **撤销≠销毁：可恢复性**：Azure Artifacts 删包进 Recycle Bin 30 天（仅 feed owner 可恢复，误删/仍有依赖可救）；retention policies=max versions+未下载 N 天自动删；GitHub Packages 门槛=public 包或版本 >5000 下载不可删（下载量=保护伞）。**判据：删包先进回收站设恢复期；高下载量禁删**。
- **撤回信息传播不可逆：告知是强制组成**：npm "can't make everyone who has downloaded published data erase it"——撤回无法撤销已传播数据；API 弃用 T-0=决策日批准+sunset date→docs deprecation banner→所有响应加 Deprecation+Sunset headers（`Deprecation: Sat, 01 Nov 2026...`）；通知四件套=what/why/迁移路径/sunset date。**判据：撤回必须配 push 告知；API 弃用响应头带 Deprecation+Sunset**。
- **弃用通知三通道与目标化**：通道=docs banner/changelog+sunset date/email 直接通知/portal 弃用状态；**telemetry 识别活跃调用者定向通知>广播**；semver 弃用=①更新文档 ②新次版本发布弃用信息，主版本移除前至少一个次版本含弃用信息；消费者 tiered policy=auto patches/test minors/plan majors。
- **Sunset 时间表**：6 月 playbook=T-180 announcement（v2+迁移指南）→T-120 headers+usage dashboard→T-90 主动联系大消费者→T-60 日限流递减；EOL 三阶段=90-180d 公告/60d 提醒/30d escalation（phone/CSM）；窗口对照=Twilio 24mo/Shopify ≥12mo/Stripe 不强制 sunset（pin 到升级）/GitHub CLI=current 全修复+前 major critical 90 天+更旧 unsupported（exceptional 才扩）。
- **锁文件供应链基线**：lockfile 必须提交（记录实际解析树）；CI 用 npm ci（package.json 与 lockfile 不同步即失败）→bun --frozen-lockfile/poetry --no-update；每 PR 审 lockfile diff；.npmrc min-release-age=7/ignore-scripts/save-exact；CI 跑 audit+SBOM；Renovate（preferred）/Dependabot auto-merge 限 patch/minor。
- **零日窗口排除**：exclude-newer 滚动缓冲排除"刚发布未审查"包（XZ backdoor 活跃数月才被发现）；Axios caret range 自动拉入恶意 1.14.1——生产依赖 pin 精确版本+hash。
- **发布侧信任面**：npm staged publishing=预构建 tarball 上暂存队列→维护者 2FA 放行（发布前人工审核）；trusted publishing 自动 provenance attestations（tarball↔git commit↔workflow 加密链接，npm audit signatures 可验；CircleCI 不支持）；**OIDC 短时凭证替代长期 NPM_TOKEN（泄露=无限发布任意版本；OIDC 分钟级+scoped 单 run）**；PyPI 拒绝对 >14 天旧 release 上传新文件（防旧稳定版投毒）。
## 日落必须是一条有资格的登记项（无 removeAfter/removalGate 即无删除资格、续期留痕且≤3 个月、过期 CI 判 fail），且时点要落在可枚举的结构化载体上；引用/命名类破坏在存量侧永不自愈——升级与重装都不修（来源：docs.openclaw.ai/plugins/compatibility.md 14,100B + nodejs/Release schedule.json 5,325B + code.visualstudio.com/updates/v1_139 52,978B，2026-09-30 r322B 独立实拉；细则见 references/knowledge-base.md §r322B）

## 支持窗要按「活跃支持 vs 维护期」双轨计量，并显式声明跳级升级是否被支持——「还在支持期内」不等于「还会给你修想要的东西」（来源：ee.dify.ai/lts-policy/，2026-09-30 r323A 独立实拉 27,147B）
- 原文：「Each LTS has an **18-month lifecycle (12 months active support + 6 months maintenance)**, and three versions [are supported simultaneously]」；「**Skipping major LTS versions is not supported** —you must upgrade sequentially」；维护期只承诺 security/stability/compliance、**no new features**；补丁承诺「≤ 2 weeks」。
- 判据：① **把支持窗写成"发布后 N 个月"与"最近 N 个版本"是两种义务载体**——月数制对消费者可预期，相对计数随发布节奏漂移；两者都登记时才回答得了"我这个版本还剩多久"，只写一种会在节奏突变时失真；② **active 与 maintenance 不是同一个"支持"**：维护期只做安全/稳定/合规、明确不发新功能，把维护期当活跃期用等于等一个永不来的功能；写支持状态必须分栏，不能一个布尔了事；③ **跳级是否被支持是支持窗的隐含前提**：不支持跳级（必须逐级升级）时，落后多个 minor 的用户迁移成本不是一次升级而是 N 次，且"数据卷不能跨 12 个 minor 一步到位"这类硬约束要随窗一起声明；④ **同时支持版本数是容量参数**（此处 3），决定消费者升级压力与厂商补丁面，不是宣传数字。
- 提升层：工作流。触发词：LTS 双轨、active support、maintenance 期、跳级不支持、支持窗计量、同时支持版本数。
- 待补登记：Weaviate「supports the three most recent minor versions」原文本轮未独立取到（`docs.weaviate.io/weaviate/release-management` 404），仅登记不落地。


## 版本号可以承载时间序（0.0.<unix-timestamp>），发布通道也可以与生产面分离——两者都改变“怎么比较新旧”（来源：www.pipedream.com/docs/cli/reference 750,789B + developers.make.com versioning-and-maintenance 5,707B / manage-testing-and-production-app-versions 4,232B，2026-09-30 r323C 独立实拉）
- 原文：Pipedream「replace the version in the published component with `0.0.<unix-timestamp>`. This lets you iter[ate freely]…」；Make 双通道「the development does not influence the production version of the application」+「pushes the changes to the production application from the local testing app」，而公共面「Any changes to a private or public app **apply immediately**」；存量迁移「users need to upgrade the modules in their scenarios using our **upgrade module tool**」「Updating tens or hundreds of scenarios might be complicated and a time-consuming process」。
- 判据：① **把时间戳写进版本号 = 用发布时间换掉一整套比较规则**：天然单调、不必解析 semver 就能排序，代价是版本号不再表达“改了多少”，往语义化版本迁移时要另设映射；② **测试与生产通道分离时，必须声明“改动何时到达生产”**：此处自定义 app 走显式 push，公共 app 却即时生效（零 staging）——同一产品内两种发布语义并存，写发布流程时不能假设“有测试版就有缓冲”；③ **弃用/破坏性变更必须配存量迁移工具**：版本弃了存量不会自己升级，官方口径直说“更新几十上百个场景可能复杂且耗时”，因此“发一份迁移指南”不算完成，要给出可执行工具并把它列为弃用前置条件。
- 提升层：工作流/工具。触发词：时间戳版本号、0.0.unix-timestamp、测试生产双通道、apply immediately、upgrade module tool、存量迁移前置。

## 跨宿主安装契约三件套：声明清单 → 差分预览 → 带来源的锁（可更新亦可移除）；以及「无制品面=以 commit 为唯一时间轴」（来源：raw.githubusercontent.com/vanillagreencom/kendex/main/README.md 5,707B + gh api repos/anthropics/skills/releases → `[]` + github.com/anthropics/skills/releases HTML 186,636B「There aren’t any releases here」，2026-09-30 r324A 独立实拉；细则见 references/knowledge-base.md §r324A）


## 挂载必须锁到具体版本号，`latest` 不被支持；删除的爆炸半径只到「未来挂载」，已挂载者不受影响；拒绝要给文件级可修细节（来源：help.aliyun.com/en/model-studio/skills-api/ 46,102B，last-modified 2026-09-28，2026-09-30 r325C 独立 curl 实拉逐串命中；经 Qoder r357-Q-A 提名）
- 原文：「Attachment **locks to a specific version number**.」「The attachment **must specify a concrete `version` (`latest` is not supported)**; uploading new versions later **does not affect already-attached** agents.」「Delete the skill…**Delete the skill and all its versions; agents that already attached an older version are unaffected.**」「`rejected` — Hit a security risk and cannot be attached; the version detail provides **per-file issues** under `additional_properties.error_info`.」「Returns an OSS **pre-signed URL (valid for 2 hours)** for downloading the zip package.」
- 判据：① **绑定端必须写死版本号，禁止 `latest`**——"最新版"是一个移动靶，它把每一次上游发布都变成一次隐式升级；消灭 remote-latest 这一类引用形态，等于一次性关掉最大的非预期变更入口（不同于 naar lockfile：这里是**运行时绑定面**，锁的是"我记得住的版本号"而不是依赖图）；② **升级不追溯、删除不追溯**：已挂载的 agent 继续用旧版本，删除也只切断将来 ⇒ 版本上的破坏性变更可以放心发布，但代价是**旧版本必须继续可用**，因此"要不要删旧版本"是一个单独决策，不能随发布自动发生；③ **拒绝要给到可修粒度**：扫描/准入拒绝时不能只给一个状态码，要给**文件级**问题清单并在结构化字段（而非人类可读文案）里输出，让提交方能自动定位；④ **分发走短时效签名 URL**：包下载用 2 小时有效的预签名地址，把"能下载"变成一个**有时限的授权**而不是永久链接。
- 提升层：工作流/安全边界。触发词：绑定禁止 latest、版本锁、删除不追溯、已挂载不受影响、per-file issues、error_info、pre-signed URL 2 小时。

## 清理器只作用于「当前配置指向的那一个后端」：切换后端即在旧后端留下永不自清的孤儿（来源：n8n handle-binary-data 本机实拉，r326A）
- **原文**：「n8n executes binary data pruning as part of execution data pruning」；「If you configure multiple binary data modes, binary data pruning operates on **the active binary data mode**. For example, if your instance stored data in S3, and you later switched to filesystem mode, n8n **only prunes binary data in the filesystem**.」
- **判据**：① **迁移 / 换存储的验收必须含「旧位置残留清点」**——清理器跟随现役配置，旧后端的数据从此无人管；只看新位置健康 = 漏一半。② 清理责任与配置绑定 ⇒ 「存储后端」变更必须触发一次孤儿盘点，写进迁移 runbook，不靠人记得。
- **提升层**：工作流/工具。触发词：清理器只认活动后端、切换后端留孤儿、旧位置残留清点、迁移验收两看。

## 学习轮沉淀 r347A（来源 Qoder r360-Q-A · 2026-10-01 · Registry latest 裁决）
- **MCP Registry 同 name 多版本恰一版 isLatest=true，客户端不得自推 latest**：生命周期字段统一挂带前缀 `_meta["io.modelcontextprotocol.registry/official"]`（status/statusChangedAt/publishedAt/updatedAt/isLatest）；分页 cursor=`name:version`。判据：latest 是服务端裁决非客户端推导。来源：registry.modelcontextprotocol.io 活 API。

## 学习轮沉淀 r347B（来源 Qoder r361-Q-B · 2026-10-01 · 评测 executor/自动删除豁免/备份排除）
- **评测须标注 executor（与 av 同轮同点）**：跨 executor 结论失效，发布评测报告须锁 executor 基线与版本。判据：结论不跨 executor 移植。来源：arXiv 2609.36746。
- **自动删除须显式豁免集+两阶段缓冲窗**：n8n `EXECUTIONS_DATA_PRUNE`+`EXECUTIONS_DATA_MAX_AGE`（默认 336h），删除前 grace 窗。判据：清理须有豁免集+缓冲，禁即时硬删。来源：n8n scaling/manage-execution-data。
- **备份清单逐条排除原因（与 av 同轮同点）**：导出 manifest 须标 skipped/error+原因。判据：备份完整性=逐条可解释排除。来源：Pipedream export-workflows。

## r436B · 破坏性变更的"白名单豁免形状"与"同名冲突申报"（2026-10-07 独立 curl 实拉，经 Qoder r436-Q-A / r439-Q-B 提名）

### 一、Flowise v2.1.4 迁移指南（1,784B）
- 逐串命中：`Due to security concerns, it is now disabled by default.`、`Users must explicitly specify which config can be overriden from the UI.`
- 迁移四步（原页 step 结构）：Configuration → Enable Override Configuration → 逐字段打开开关并保存 → 之后才能被覆盖。
- 可复用结论：安全型收紧 = 「翻转默认值」+「逐字段豁免白名单」+「可执行迁移脚本」三件套，缺第三件即"功能性回退"。

### 二、LangFlow v1.12.5 同名工具消歧（release notes 8,093B）
- 逐串命中：`fix(tools): disambiguate duplicate tool names by @Cristhianzl in .../pull/15556`
- 可复用结论：命名主键冲突在实现侧被视为缺陷并单独发版修复 ⇒ 发布说明侧应同步按破坏性变更申报。
- 未达证据（诚实标注）：Qoder r439-Q-B 提到的"同名安装会静默覆盖 / 批量更新会一次刷新全部"来自 orca.security 博客，本轮对该 URL 实拉返回 000（未达），故那一半不落地；该站计入探活计数 1 次。

## r479B · 注册表默认是「剪除」而非「不收录」，例外须带责任四字段（2026-10-09 独立 curl 实拉，经 Qoder r473-Q-C 提名）
- 来源：NVIDIA/skills 仓库 `catalog-exceptions.yml` + `components.d/` + `versions.json`（api.github.com 一手逐串命中，三文件实测存在）。
- 实证（`catalog-exceptions.yml` 逐串命中）："Everything else in skills/ must be declared by a components.d/<slug>.yml entry, listed in .github/scripts/manual-components.yml, or listed here — otherwise the hourly sync prunes it (see .github/scripts/prune-orphans.sh)." ⇒ 默认动作是 **prune（剪除）**，不是 skip（不收录）。
- 例外四字段（责任三元组 + 目录）：每个 exceptions 条目必须含 `dir` / `reason`（documented reason）/ `owner` / `component`，文件头注释明确 "Add an entry only with a documented reason and an owner"。
- 可复用落点：wb-release-maintain 的「退役 / 批量淘汰」——默认剪除 + 例外带责任字段（谁 / 为何 / 归属组件）+ 速率上界三件套；与 r441B 批量退役三闸（PRUNE_CAP / 解析失败停删 / 期望集 + 豁免清单）同族，但本点更强调「默认即删」的取向，合并时取交集。


## r515A · 新增安全/隔离态具有「运行时版本边界」：旧运行时不强制执行新态，降级前必须显式处置新态对象（来源：docs.openclaw.ai `auth-credential-semantics.md` 27,952B，2026-10-11 独立 curl `.md` 原文实拉、逐串命中）
- **实证（逐串）**：setup 替换凭据「存独立 profile ID + 内部 `setup` descriptor，**不能**进入正常轮换、不能被显式 pin 解析、不能被复制到另一个 agent；测试失败或拒绝 → 保持 inactive 并保留当前连接」；关键句 `older runtimes do not enforce the inactive state` + `Before downgrading, remove saved inactive replacements or restore the state from before setup` + `This adds no database schema or migration`。
- **判据**：① **新引入的约束态不是"写进配置就全局生效"，它只在认得它的运行时上被强制执行**——旧版看不见该状态，于是同一份配置在新旧版本上语义不同；② 因此**降级是破坏性操作**：降级前必须显式处置只被新版认识的对象（移除，或把状态恢复到引入前），否则降级后旧版会以"没有这个约束"的方式去用它们；③ **加状态不等于加 schema**：本例明确不改数据库 schema、不做迁移，代价是"旧运行时不强制"——这是有意选择的取舍，写发布说明时必须把它当破坏面写出来，而不是当作无变更；④ 与 r511B「换默认不回填存量引用」互补：那条管**默认值变更对存量引用的影响**，本条管**约束态在不同运行时版本上的强制力差异**。
- 提升层：工作流（发布/降级破坏面评估）。触发词：新态旧版不强制、降级前处置、约束的版本边界、不加 schema 的取舍、inactive 状态、替换凭据隔离。


## r515B · 配置生效范围是三个独立开关：进程内内存 / 跨重启持久 / 跨 worker 广播，且默认是**最弱档**（来源：docs.n8n.io `administer/manage-credentials/credential-overwrites.md` 5,099B，2026-10-11 独立 curl `.md` 原文实拉、逐串命中）
- **实证（逐串）**：`CREDENTIALS_OVERWRITE_PERSISTENCE=true` 时 n8n 把加密后的覆盖值存进 `settings` 表并广播 `reload-overwrite-credentials` 事件让 worker 重载；关闭时「overwrites remain in memory on the process that loaded them and n8n doesn't propagate them to workers or preserve them across restarts」。
- **判据**：① **"配置已生效"要拆成三个可独立为假的命题**：当前进程认得它 / 重启后还在 / 其他 worker 也认得它——三件事由不同开关控制，默认档只满足第一个；② 发布说明里新增"全局覆盖/默认值注入"类能力时，**必须写明默认档是哪一档**，因为默认最弱档的表现是"在单点上看起来完全正常、在集群里一半节点没生效"，这类故障不会报错；③ 与 av 2.179.0「计数域是全局还是 per-process」分工：那条管**上限数值的计数域**，本条管**配置值的持久性与传播域**，对象不同、不可互相替代。
- 提升层：工作流（配置/发布变更的生效面评估）。触发词：生效范围三开关、默认最弱档、跨 worker 广播、重启后是否还在、覆盖值持久化。


## r516A · 两把 hash 锁锁的是两样东西：`expectedHash` 锁策略制品，`expectedAttestationHash` 锁「上一次通过的检查结果」；修复权另由 `workspaceRepairs` 单独开关（来源：docs.openclaw.ai `cli/policy/running-checks.md` 4,521B，2026-10-11 独立 curl 取 `.md` 原文通道实拉、逐串命中）
- **实证（逐串）**：`Optional hash-lock for the approved policy artifact.`（锁**已批准的策略制品**）；`Optional hash-lock for the last accepted clean policy check.`（锁**上一次通过的检查结果**）；`Allow doctor --fix to edit policy-managed workspace settings.`（是否允许自动修复改策略托管配置，**默认关闭**）；`In a multi-agent fleet with explicit ownership, pass --agent <id> ... OpenClaw never selects an arbitrary first agent`；`checksRun` / `checksSkipped` 与 `findingsHash` 一并进 attestation。
- **判据**：① **"锁配置"与"锁检查结果"是两种保鲜期完全不同的约束**：制品 hash 只在文件被改时失效，而 attestation hash 会因**环境/后端/检查集**变化而失效——混用会让一次无害的环境变更表现为"基线被篡改"，或反过来让真正的改写在"上次通过"的掩护下溜过去。② **自动修复权要单独成开关且与检查权分离**：`workspaceRepairs=false` 意味着"能检查出问题"不等于"允许机器改它"，把两者绑在一个开关上会让 `--fix` 顺手改掉策略托管面。③ **attestation 要带 `checksSkipped`**：只报 `checksRun` 的话，"跑了 5 条全绿"与"该跑 50 条只跑了 5 条"长得一样——跳过数必须和通过数同栏出具。④ 发布/合规制品的最小可信集：**制品 hash + 检查集指纹 + 跳过数 + 结论 hash**，缺一项则该证明可被合法绕过。
- 提升层：工作流（发布与合规制品的锁定面）。触发词：expectedHash 与 attestation hash 分工、锁制品不锁结论、workspaceRepairs 默认关闭、checksSkipped 必须同栏。

## r516B · 弃用入口在迁移期仍是所有权根：升级到新认证前**必须先用旧凭据认证一次**，旧入口不能先关（来源：docs.flowiseai.com `configuration/authorization/app-level.md` 7,734B，2026-10-11 独立 curl 取 `.md` 原文通道实拉、逐串命中）
- **实证（逐串）**：`To prevent unauthorized ownership claims, you must first authenticate using the existing username and password configured as FLOWISE_USERNAME and FLOWISE_PASSWORD`（建新 admin 前**必须**用旧凭据认证，官方理由是防未授权的所有权主张）；`a short-lived access token (default 60 minutes) and a long-lived refresh token (default 90 days)`；`Set to 'true' to invalidate all tokens on server restart`（`EXPIRE_AUTH_TOKENS_ON_RESTART`，把"重启"做成显式失效触发器）。
- **判据**：① **标记为 deprecated 的入口在迁移完成前是权限根，不是可先关的垃圾路径**——关掉它等于同时关掉"证明我是原主"的唯一通道；迁移计划里旧的入口必须保留到新所有权建立之后。② **所有权转移要有"先证明旧所有权"这一步**，只靠"新账号第一个注册"会把抢注变成合法流程。③ **长短令牌是两套失效时钟**（60 分钟 / 90 天），轮换策略必须分别给：访问令牌泄露的窗口是分钟级，刷新令牌泄露的窗口是季度级，按同一个周期处理必然有一边过度或不足。④ **把"重启"做成失效触发器时，要同时声明它对在场会话的影响**——这是"以可用性换安全"的开关，不是无副作用的配置项。
- 提升层：工作流（认证迁移与发布变更）。触发词：弃用入口是所有权根、先证明旧所有权、长短令牌双时钟、重启即失效。

## r516C · 准入面被刻意排除在 API 授权面之外：没有任何 API-client scope 能改身份提供者 / SCIM / provisioning；机器令牌绑定 audience，在 `/mcp` 被拒（来源：pipedream.com/docs/conduit/use/api/scopes.md 3,110B，2026-10-11 独立 curl 取 `.md` 原文通道实拉、逐串命中）
- **实证（逐串）**：`Identity inventory is read-only: sso:read and provisioning:read can inspect sanitized settings and mappings, but no API-client scope can create or modify identity providers, SCIM tokens, or provisioning rules`；`Those writes govern who can sign in or be provisioned as a human`（官方给的理由：这些写操作决定**谁能作为人登录或被供给**）；`Invites, API-client management itself, changing member roles, and workspace telemetry configuration are likewise not on the API-client surface in this release`；`a machine token is bound to the API audience and is rejected at /mcp`。
- **判据**：① **能列举的授权清单必须同时声明它的排除面**：本例明确"邀请 / API 客户端自身管理 / 改成员角色 / 遥测配置"不在本版 API 面内 ⇒ "清单里找不到"要能被读成"这一版刻意不提供"，而不是"以后会加"。② **"谁能进来"这一类写操作被排除在机器面之外，是边界设计而非功能缺口**：决定人类准入的写操作不应由机器凭据完成，评审"为什么 API 不能做这件事"时先按边界判定，不按排期判定。③ **同一身份跨入口不是同一个身份**：机器令牌绑定 audience，在 `/mcp` 端点被拒 ⇒ 拿到令牌不等于拿到全部入口，"已授权"必须带上"对哪个入口授权"。④ 发布说明里新增 API 面时，**排除清单与能力清单同等重要**，只写能力会让集成方按"迟早会有"做设计。
- 提升层：工作流（授权面与发布说明的覆盖面）。触发词：准入面排除在 API 外、排除清单与能力清单同重、令牌绑定 audience、跨入口不是同一身份。

## r517A · 可移植制品只搬逻辑不搬连接；保留期是三套独立时钟（来源：help.make.com `blueprints.md` 5,849B + `delete-a-scenario.md` 1,942B + `scenario-version-control.md` 7,836B，2026-10-11 r517A 一手 curl 取 `.md` 原文实拉、逐串命中）
- **实证（逐串）**：`While blueprints include scenario modules, settings, and mapped values, users still need to create connections for their accounts after importing the blueprint. `；`Before running the scenario, you may need to choose where to start and reconnect any webhooks. `；`Make stores each saved version for 60 days, except the latest version, which it keeps until you save a newer one. `；`When you move a scenario to **Trash**, Make stores it for 30 days before permanently deleting it.`
- **判据**：① **导出 / 导入的可移植边界要显式声明**：蓝图包含模块、设置与映射值，**不含连接** ⇒ 拿到制品不等于拿到可运行系统；同理从回收站恢复后 webhook 需要重连 ⇒ **恢复的是「定义」，不是「连接状态」**。② **保留期不是一个数，而是按对象分的三套时钟**：历史版本 60 天、最新版无期限（直到出现更新的版本）、回收站 30 天 ⇒ 用「平台保留多久」这种单值提问得不到答案。③ **制品的备份价值与可运行价值要分开评估**：官方把蓝图第一用途列为「以防失去访问权限或换账号」⇒ 备份保住逻辑、保不住凭据与连接，恢复演练必须把连接重建算进工时。
- **与既有能力分工**：§「治理名单自身是可回滚制品」管**名单的版本与回滚**；本条管**制品的可移植边界**与**保留期多时钟**。
- 提升层：工作流 / 发布治理。触发词：blueprint 不含连接、导入后重建连接、reconnect any webhooks、三套保留时钟、60 天版本 / 30 天回收站 / 最新版无期限。

## r517B · 密钥体积上限随后端变化且单位不统一；备份密钥库必须与主用不同位置（来源：docs.zenml.io/deploying-zenml/deploying-zenml/secret-management.md 12,931B，2026-10-11 r517B 一手 curl 取 `.md` 原文实拉、逐串命中）
- **实证（逐串）**：`you can reason about its size as the sum of the UTF-8 size of every key name and every value in the map, not a per-key limit. Non-Latin text usually needs more bytes per character than English in that total. `；官方上限表：Default(server database) / AWS / GCP **64 KiB**、Azure Key Vault **25 KB**、HashiCorp Vault(KV v2) **~512 KiB to ~1 MiB**（depends on storage back-end）、Custom **Varies**；`register another ZenML secret (a new name), split keys across secrets, or keep the file in an artifact or object store and only put a reference in a value. `；`Using the same location for both the primary and backup Secrets Store will not provide any additional benefits and may even result in unexpected behavior.`
- **判据**：① **上限是后端属性不是平台属性**：同一 secret 在默认 SQL / AWS / GCP 是 64 KiB，Azure 只有 25 KB ⇒ 迁移密钥后端会静默改变可用体积，超限时报的是写入失败而不是「你超限了」，易误判成权限 / 网络问题。② **单位差异本身就是坑**：64 **KiB** 与 25 **KB** 混排在同一张表（相差约 2.4%），照抄数字不算换算会算错边界；非拉丁文本每字符占更多字节 ⇒ 中文密钥值会比同字符数英文更早撞线。③ **超限正解是拆分或只放引用**，不要把大块内容塞进 secret 再指望后端放宽。④ **备份的判据是「位置不同」而非「配了两份」**：主备指向同一位置时官方明写无额外收益且可能异常 ⇒ 验证备份有效性要问「是否落在不同后端 / 账户 / 区域 / 项目」，只核对配置项数量不算验证。
- **与既有能力分工**：§「SecretRef 三字段固定 + 换默认不回填存量引用」管**引用语法**；本条管**后端决定的体积上限**与**备份位置独立性**。
- 提升层：工具 / 发布治理。触发词：64 KiB vs 25 KB、密钥上限随后端、UTF-8 总和口径、非拉丁占字节更多、备份密钥库须不同位置、same location no additional benefits。

## r517C · 归档不等于下线：版本非增量保存、线性无分支，旧 HEAD 归档后仍永久可调用（来源：www.windmill.dev/docs/core_concepts/versioning.md 2,089B，2026-10-11 r517C 一手 curl 取 `.md` 原文实拉、逐串命中）
- **实证（逐串）**：`**Not diff-based**: every version of a Script contains its entire content and not just the diff between it and its direct parent. `；`**Linearity**: the lineage ... there is no branching and there is no merging. `；`scripts are never overwritten, they are instead subsumed by a child script which corresponds to the new version of the parent. `；`The previous "HEAD" is archived but still deployed forever.`
- **判据**：① **「归档」是版本链上的位置变化，不是下线**：旧 HEAD 被归档但仍永久处于部署状态 ⇒ 把归档当「已停用」会留下一条仍在被调度 / 被调用的路径；下线必须是独立动作。② **版本链线性无分支无合并** ⇒ 没有「从历史点开并行线」的能力，「回退」只能是重新部署某个历史版本成为新 HEAD，链上会多出一个新的子版本，而不是切回分支。③ **全量保存而非增量** ⇒ 体积随版本数线性增长，且「两版内容几乎一样」推不出二者可互相替代（每版都是自包含实体）；容量与清理规划按「版本数 × 单份体积」算，不要按 diff 算。
- **与既有能力分工**：§「评测集用语义化版本、发布后不可修改」管**版本号语义**；本条管**归档与下线的区别**及**版本存储形态**。
- 提升层：发布治理 / 工作流。触发词：archived but still deployed forever、归档不等于下线、Not diff-based、线性无分支、子版本替代父版本。

## r519B · 升级只换服务端不换制品：不可变快照内嵌旧运行时须全部重建，调度须删旧建新；演练环境镜像漂移则绿灯无效，且「升级成功」判据须双方预先约定（来源：docs.zenml.io/deploying-zenml/upgrade-zenml-server/best-practices-upgrading-zenml.md 8,955B，2026-10-11 r519B 一手 curl 取 `.md` 原文实拉、逐串命中）
- **实证（逐串）**：`Pipeline snapshots may now break as they have the older version of the ZenML client installed. Therefore, you would need to rebuild the snapshot and associated images.`；`Rebuild **all snapshots** in prod`；`**Reschedule** recurring pipelines (delete old schedules, create new ones).`；`When you change a stack in production, immediately update the twin in staging.`；`the platform and data science / ML engineering teams should have mutually: Agree on a smoke test suite of pipelines or steps / Maintain shared expectations on what counts as "upgrade success"`；`Always have **two environments**: *production* and *staging*.`
- **判据**：1. **不可变快照同时冻结了它所依赖的运行时**：快照里装的是旧版 client，服务端升级后旧快照不是"仍然可用"，而是"不可变且已过期" ⇒ 升级动作必须含**重建全部制品**这一项；只升服务端等于升了一半，且失败会表现为"升级完了老流水线反而坏了"。 2. **调度不随升级迁移，必须删旧建新**：`delete old schedules, create new ones` ⇒ 升级后"调度还在跑"不代表跑的是新版本，也不代表绑定的是新制品；升级验收要逐个确认调度被重建（本条为 §「调度是运行期状态、不随代码回滚」原登记待复核点取到原文，方向确证）。 3. **演练环境的价值由镜像漂移度决定**：prod 变更 stack 必须**立即**同步 staging twin ⇒ 漂移的 staging 出的绿灯无意义，等同于没测；把 staging 结果当验收证据前先对一次镜像 / 配置时间戳。 4. **"升级成功"是双方约定，不是升级方自定**：平台方与使用方需**事先共同**约定 smoke 套件与成功判据 ⇒ 没有预先约定的验收，升级后只能靠"暂时没人报错"，而沉默不等于通过；升级说明里要写清"本次升级成功的判据是什么、由谁确认"。 5. **回滚位要提前留实体**：`Keep the old Docker image tag handy for rollbacks` + 升级前数据库备份 + 保留 migration job 日志 ⇒ 回滚位不是声明出来的，是**具体留存的旧实体**；没有旧 tag 与备份，"可回滚"只是口头属性。
- **与既有能力分工**：与 §备份必须显式列举「不含什么」互补——那条管**备份覆盖面**；本条管**升级这一动作的完整组成**（制品重建 + 调度重排 + 演练镜像同步 + 判据约定 + 回滚实体）。
- 提升层：工作流 / 可复用 Skill。触发词：rebuild the snapshot、Rebuild all snapshots、Reschedule delete old schedules、update the twin in staging、what counts as upgrade success。

## r524A · 组件降级的故障信号是 revision 名对不上，官方正解是「清理重建」而不是「回滚迁移」：`Revision not found` 意味着 schema 迁移不可逆，须 drop 库 + 同名 create 重建，升级前必须另有库快照（来源：docs.zenml.io/deploying-zenml/upgrade-zenml-server/troubleshoot-your-deployed-server.md 5,796B，2026-10-11 r524A 一手 curl 200 实拉、逐串命中 `Revision not found` in your `zenml-db-init` logs, one way out is to drop the database and create a new one with the same name`；来源 Qoder r521-Q-A）
- **判据**：① **降级失败的信号不是"报错"，而是一个名字对不上**：`Revision not found` 说的是"当前库里没有这次要降到的那个迁移版本" ⇒ 看到它应立刻判为**迁移不可回退**，而不是去修权限/修连接（那两类故障另有专属错误号，本例 MySQL 1045/2003）。② **不可逆迁移的正确处置是重建而非回滚**：官方给出的出路是 drop 库 + 同名 create ⇒ 这类场景里"回滚 migration"根本不存在，只能**从快照/备份重建**；因此**升级动作的前置条件必须包含"留一份可重建的库快照"**，否则降级路径形同没有。③ **同名重建是有意设计**：要求"create a new one **with the same name**" ⇒ 连接串/配置不用改，代价是数据全清；判据上要把"配置不用改"与"数据会没"分开说，不能因为前者而低估后者。④ 推论：**发布/升级文档应显式区分三类降级路径**——可逆迁移（有 down）、快照重建（不可逆但可恢复）、净重建（数据不保）；把三者统称"回滚"会让运维在真正需要时选错。
- **与既有能力分工**：rm 1.101.0「归档≠下线」管**制品还在不在服务**；本条管**schema 往下走时到底能不能退**。r519B「快照内嵌旧运行时须全量重建」管**快照的内容完整性**；本条管**快照是唯一退路时的前置留取**。
- 提升层：工作流（发布与降级路径）/ 工具（故障信号判读）。触发词：Revision not found、drop the database and create a new one with the same name、迁移不可逆、降级需快照重建、不可逆迁移。

## r524C · 锁/清单文件遇到不可识别版本时，正确姿态是「清空重取」而不是「猜测迁移」；且以目录 tree SHA 作指纹意味着粒度到目录不到文件（来源：raw.githubusercontent.com/vercel-labs/skills/main/src/skill-lock.ts 8,573B，2026-10-11 r524C 一手 curl 200 实拉、逐串命中 `CURRENT_VERSION = 3; // Bumped from 2 to 3 for folder hash support (GitHub tree` / `// If old version, wipe and start fresh (backwards incompatible change)` / `// v3 adds skillFolderHash - we want fresh installs to populate it` / `skillFolderHash: string`；来源 Qoder r526-Q-B）
- **判据**：① **版本不认识就整库清空，而不是逐字段猜**：源码注释直接把这一改动标为 backwards-incompatible，并让旧版本走 wipe-and-start-fresh ⇒ 迁移逻辑写起来最省事的做法（尽力解释旧格式）在这里被明确放弃，因为半懂不懂地解释出来的状态比没有更危险。② **清空重取有前提：源必须可重取**：锁文件本身保留了 `source/sourceType/sourceUrl/ref/skillPath` 等可重取字段，并按 `getSkillsBySource()` 分组批量更新 ⇒ "丢掉重建"只有在**能按源批量重取**时才成立；写这类策略时必须同时给出重取路径，否则清空=数据丢失。③ **目录 tree SHA 作指纹 = 粒度到目录**：`skillFolderHash` 取 GitHub Trees API 的整目录 tree SHA，目录内**任一文件变动**都判整包变更 ⇒ 好处是零漏检（不存在"改了某文件但指纹没变"），代价是噪声更新（改一个字也要整包重取）。选它就要接受重取成本，不能又想要目录级简单又想要文件级精确。④ 推论：**为任何"缓存/锁/索引"写版本策略时，要同时给出三件事**——当前版本号、遇到旧版本的姿态（迁移 or 清空）、以及清空后的重取路径。
- **与既有能力分工**：rm「备份密钥库须不同位置」管**备份的可恢复性**；本条管**元数据不可识别时的处置姿态**。av「缓存键须含策略哈希」管**结论缓存何时失效**；本条管**结构缓存（锁文件）何时废弃**。
- 提升层：工作流（升级与迁移策略）/ 工具（指纹粒度选型）。触发词：CURRENT_VERSION、wipe and start fresh、backwards incompatible、skillFolderHash、目录 tree SHA、不可识别版本清空重取。


## r526A · 发布治理的「撤销闭环」是三态而非单向：promote 可更新到新版本 → revoke 有审核流与直接动作两条路径 → 撤销后仍可再 promote，且全程保留审计历史；该能力依赖持久层迁移，升级前须先备份库（来源：api.github.com/repos/iflytek/skillhub/releases?per_page=8 67,447B，2026-10-12 r526A 一手 curl 200 实拉、逐串命中 `Global Skill promotions can now be updated to a newer team Skill version, revoked through review or direct action, and promoted again after revocation.` / `Add global Skill promotion updates, revocation review and direct revocation, retained audit history, and safe re-promotion` / `Back up PostgreSQL before upgrading. Flyway V66-V67 add the persistence required for promotion updates and revocation.`；来源 Qoder r528-Q-C）
- **判据**：① **撤销不是删除，而是「更新 → 撤销 → 再发布」三态闭环**：官方把 promotion 的更新、撤销与安全再发布放在同一条能力线上发布 ⇒ 只实现「撤下」不实现「可再发布」，治理动作就是单向不可逆的，被撤对象回不到可用态，下一次只能靠重建绕过治理。② **两条撤销路径必须分别留痕**：`revoked through review or direct action` ⇒ 有人复核的撤销与管理员直接撤销是两种不同证据强度的动作，审计历史若把二者混记，事后无法判断这次撤销是否经过复核。③ **再发布要「安全」（safe re-promotion）**：撤销后允许再发布，但它是被设计的独立动作而非撤销的反向操作 ⇒ 实现上要有独立入口与独立校验，不能让「撤销」按钮兼作切换开关。④ **撤销能力是持久层功能，不是界面开关**：官方升级说明要求先 `Back up PostgreSQL`，Flyway V66→V67 才补上 promotion 更新与撤销所需的持久化 ⇒ 治理/撤销类能力上线前必须确认持久层迁移完成并已留备份；把它当纯逻辑开关，会出现「界面能点、状态存不下、重启后回到原态」。
- **与既有能力分工**：rm「归档≠下线」管**制品是否还在服务**；rm「组件降级 Revision not found → drop+create」管**schema 往下走能不能退**；本条管**发布态本身的可撤销 / 可再发布闭环**及其**持久化前提**。av「晋升可撤销」侧管证据面，本条管治理面。
- 提升层：工作流（发布治理与审计）。触发词：revoked through review or direct action、promoted again after revocation、retained audit history、safe re-promotion、Flyway V66-V67、撤销闭环。


## r526A · 恢复能力由两个彼此独立的持久面合成：状态面（checkpoint→Postgres/S3）与排队面（queue→Redis），只配好一个 = 半恢复；已回 200 的异步 webhook 也可能整批丢（来源：www.activepieces.com/docs/install/guarantees/crash-recovery.md 3,487B，2026-10-12 r526A 一手 curl 200 实拉、逐串命中 `a checkpoint of each completed step persisted to Postgres/S3` / `the queue itself inherits the durability of your Redis` / `**Redis durability is yours.** Queued runs live in Redis. A Redis that loses its dataset loses queued jobs — including async webhooks already acknowledged with a `200` / `At-least-once, not exactly-once.` / `checkpoint cadence is fixed at 15 seconds`；来源 Qoder r529-Q-A）
- **判据**：① **「可恢复」不是一个布尔，而是逐持久面分别成立**：step checkpoint 落在 Postgres/S3，排队中的 run 落在 Redis，两者持久性各自配置 ⇒ 只把 Postgres 配扎实而 Redis 无持久化，得到的是「跑了一半能续、但已排队没开跑的全丢」。② **已应答 200 不等于已落库**：官方明写已 ack 的异步 webhook 也随 Redis 掉数据而丢 ⇒ 对外说「已接收」时，承诺必须绑定具体持久面；只凭 HTTP 状态码判断「收下了」是错的。③ **恢复粒度是时间窗不是零丢失**：`At-least-once, not exactly-once` + checkpoint 固定 15 秒节奏 ⇒ SLA 要按「最多丢多久 / 最多重跑几次」写，不能写「不丢」。④ 推论：**备份与恢复演练清单须逐持久面分列并各自验收**，恢复演练里最容易漏的正是「队列持久面」这一项——因为它平时不产生可见产物。
- **与既有能力分工**：rm「备份密钥库须不同位置」管**备份放哪儿**；本条管**多个持久面各自构成一部分恢复能力、缺一即半恢复**，以及**对外已应答的语义边界**。
- 提升层：工作流（恢复与演练）/ 工具（持久面盘点）。触发词：checkpoint persisted to Postgres/S3、queue inherits the durability of your Redis、Redis durability is yours、at-least-once not exactly-once、15 seconds、已 ack 仍会丢、半恢复。


## r526C · 发布的「到达语义」不是整体原子切换，而是按变更集切分出的触发器级增量激活：未变更的触发器保持运行，验收须逐单元确认到达且把「未变更仍在线」写成断言（来源：docs.n8n.io/build/understand-workflows/save-and-publish-workflows.md 10,173B，2026-10-12 r526C 一手 curl 200 实拉、逐串命中 `n8n works out which triggers changed between your last published version and the new one, then applies only those changes in the background. Triggers that h`；来源 Qoder r530-Q-A）
- **判据**：① **发布 = 变更集应用，不是整体替换**：平台先算出「上次发布版本与本次之间哪些触发器变了」，再只把这些变更在后台应用 ⇒ 发布后系统里同时存在「本次变更过的单元」与「沿用旧版本的单元」，把发布当成一次性全量切换会导致验收清单与实际不符。② **「未变更的持续运行」是要断言的事实，不是可以假设的背景**：原文把 `Triggers that haven't changed keep running without interruption` 作为承诺写进文档 ⇒ 验收时要逐触发器确认「变了的是否已生效、没变的是否未中断」，只验前者会漏掉发布副作用（例如某项被误判为未变更而实际没生效）。③ 推论：**发布说明的颗粒度应匹配到达粒度**——按触发器/入口单元写「本次实际生效范围」，而不是写「发布了 vX」；发布失败/部分生效时，回滚范围也要按同一单元切分。
- **与既有能力分工**：r283-C「按钮态（可部分生效）」管**失败时的可见性**；本条管**成功时的到达语义**（到达到哪一级、未变更部分怎么办）。rm「归档≠下线」管**旧制品是否还在服务**；本条管**新版本到达到哪些单元**。
- 提升层：工作流（发布与验收）。触发词：works out which triggers changed、applies only those changes、Triggers that haven't changed keep running、到达粒度、逐触发器验收、部分到达。

## r532B · 迁移暂停窗口的放行面按副作用而非 HTTP 方法界定，并用会红的枚举检查兜住新增入口；「完成」标记绑定实际写入目标，目标变更即 blocked/destination_changed，失效范围按真实写入部件精确回退（来源：api.github.com/repos/langflow-ai/langflow/pulls/15633 + /pulls/15613，2026-10-12 r532B 一手 curl 200 逐串命中 `Two GET routes stored data anyway` / `fails this test until its author adds the path to READS` / `172 of them today` / `blocked with destination_changed` / `Another bucket sends back only the file copy`）
- **判据**：① **「读」的定义是副作用不是方法名**：两条 GET 路由（OAuth 浏览器回跳）会在数据库拷贝后写 token ⇒ 维护窗口按方法批量放行只读，会把浏览器回跳 / 回调 / 审计留痕这类隐式写入漏在外面。② **隐式写入最爱藏在「读的副作用」里**：3 条只是「记一行谁读了谁的数据」却改变状态 ⇒ 判只读要单独审审计 / 指标 / 会话 / 令牌。③ **卡点必须会红**：新增 GET 路由不进 `READS` 白名单或不声明 `changes_the_instance` 就测试失败，且作者明写代价与退出条件 ⇒ 治理规则只发规范没有自动化卡点等于没有。④ **白名单要可枚举可 diff**：`172 of them today` ⇒ 「放行多少条、最近新增哪几条」是审计项。⑤ **完成是带目标的状态**：目标一变旧 done 立即失效并给原因码 ⇒ 跨环境迁移步骤要存「完成到哪」。⑥ **回退按写入部件切不按步骤名一刀切**：换 bucket 只回退文件拷贝 ⇒ 依赖图按「写了哪些部件」建模。
- 提升层：工作流（升级与迁移）/ 工具（放行面清单）。触发词：migration pause、GET 也会写、changes_the_instance、READS 白名单、destination_changed、按写入部件回退。

- **判据**：① **慢迁移是启动可用性杀手**：慢回填 + CONCURRENTLY DDL 卡在 boot lock 下、replica 空等 ⇒ 迁移/升级阻塞启动的系统要把慢步骤拆出启动锁后台跑。② **拆双轨看"持不持启动锁"**：DDL 原子变更留 boot 锁；数据回填可重试可观察移出。③ **后台轨必须健康门控**：状态落库 + /health 暴露 failedMigration ⇒ 发布节奏挂在"后台迁移是否完成"信号上。④ **跳过版本有 boot lockout 黑洞**：依赖上一版后台回填的阻塞迁移在跳版时 guard 抛错→启动失败→runner 永不跑⇒要 catchup 循环（类型化错误 + 硬上限 10 次）。⑤ **全新安装防"表不存在"假错**：guard 前 ensure 表存在。
- 提升层：工作流（升级与迁移）/ 工具（健康门控）。触发词：non-blocking background migration、双轨迁移、boot lock 拆分、post-listen、background_migrations、health 暴露 failedMigration、跨版本 catchup。

## r535C · 内部操作绑自身内址而非外网 public URL；耦合外部可达性是分体/容器部署隐性故障面（来源：api.github.com/repos/activepieces/activepieces/pulls/16037，2026-10-12 r535C 一手 curl 200 逐串命中 `Workers downloaded piece bundles from the app's public URL` / `public URL did not lead back to this app from inside the worker container` / `fetch failed when the public URL is localhost` / `internalApiUrl ... worker already uses for its socket and every engine callback` / `Single-container installs resolve it to 127.0.0.1`）- **判据**：① 内部操作（安装/回调/引擎通信）绑组件自身内部/loopback 地址，不是 public URL。② 外部可达性不是内部依赖：分体部署下 public URL 指不回本 app = 隐性故障面。③ 内部用 internalApiUrl、对外只用 publicUrl，二者分用途不可混。④ 删能力后复查其引入的地址/依赖耦合。⑤ 用「收到的是哪个 URL」断言内部绑定，不只测能装上。- 提升层：工作流（部署与拓扑）/ 工具（内部地址绑定）。触发词：worker downloaded from app's public URL、internalApiUrl vs PUBLIC_URL、fetch failed localhost、PIECE_BUNDLE_NOT_AVAILABLE、split app/worker、single-container 127.0.0.1、public URL only for outside。

## r541A · 形状迁移防御=让旧形状编译期不兼容：内联 JSON 迁行表时漏改一处读者=看到空集且不报错（来源：api.github.com/repos/n8n-io/n8n/pulls/40754 25,179B，2026-10-12 r541A 一手 curl 200 逐串命中 `moves agent skill refs out of the agents.schema and agent_history.schema JSON into rows` / `If B2 misses one of them, that code sees an agent with no skills, and nothing fails.` / `Its skills key is opaque, so a stored config does not fit AgentJsonConfig` / `The compiler rejects every direct or indirect reader of stored skill refs` / `AgentSkillRefsService has refsForDraft, refsForVersion and replaceDraftRefs` / `toAgentDocument and fromAgentDocument compose and split the document`）- **判据**：① 漏改一处直接读者=静默看到空集，防御是旧形状 opaque + 编译器拒绝每个读者，把风险从人漏前移到编译器拦。② 读写集中单一服务 + 边界 compose/split，后续迁移只改一个服务内部。③ 不兼容须在编译期发生，前提是存储类型与文档类型显式分家。④ 与 rm KB:31（对外引用破坏）分工：那条管对外发布引用盘点，本条管对内存储形状迁移的编译期防护。- 提升层：工作流（迁移工程纪律）/ 工具（类型系统当门禁）。触发词：opaque stored type、compiler rejects direct readers、sees an agent with no skills and nothing fails、one service refs、document at the edges、形状迁移编译期不兼容。

## r541B · 版本号是跨部署面一致性对象：off-cycle 发版须同步回全部部署面（Helm appVersion/compose app+worker 双 tag/package.json），漏改即下次发布读陈旧版本且不报错（来源：api.github.com/repos/activepieces/activepieces/pulls/16203 23,419B + /files（Chart.yaml/docker-compose.yml/package.json 三文件），2026-10-12 r541B 一手 curl 200 逐串命中 `version bump is not on main` / `the next weekly release does not read a stale version` / `Merge before the next release-candidate cut (Thursday 5 PM UTC)`；提名 Qoder r540-Q-A ⑤）- **判据**：① off-cycle 发版绕过 bump 流程会版本分叉，发版检查单须含「版本号写回全部部署面」。② 版本号消费方是一组面，漏改任一面下游按陈旧版本运行且不报错；同步 PR 验收=逐面断言版本相等。③ 同步 PR 带时限锚点（下一个 RC 切点前），无时限即漂成部署债。④ 与 rm 1.116.0（调用地址一致性）分工：同属「同一事实多面各存一份」，一个在地址面一个在版本面。- 提升层：工作流（发布治理）/ 工具（版本同步检查）。触发词：off-cycle release、stale version、Helm appVersion、compose app+worker image pin、package.json version、RC cut 时限锚点。

## r541B · 退场记两个日期（服务停止日≠数据删除日）+ 保留期可调但有硬顶，未选定时用硬顶（来源：pipedream.com/docs/workflows.md 2,474B + activepieces audit-logs/overview 385,091B，2026-10-12 r541B 一手 curl 200 逐串命中 `shut down on March 31, 2027` / `permanently deleted by April 30, 2027, including the credentials and OAuth tokens` / `from 30 to 3650 days. The cap is a hard limit` / `A platform that has not chosen a period uses the cap`；提名 Qoder r539-Q-A ②）- **判据**：① 服务停止与数据删除是两个日期，迁移窗口=差值；凭据随数据删除要单列高危。② 保留期同时记可调范围与硬顶（3650 天=容量表上界来源），硬顶兼作未选定默认值 ⇒ 默认值不可推断，先查是否显式设过。③ 与迁移准入四门分工：那条管作业开跑前，本条管时间边界台账。- 提升层：工作流（依赖退场与容量规划）/ 工具（保留期配置审计）。触发词：shut down vs permanently deleted、迁移窗口、credentials deleted、AP_AUDIT_LOG_RETENTION_DAYS、30 to 3650 hard cap、未选定用硬顶。

## r545B · 实例-分支拓扑与单向流动纪律：同一实例不要既 push 又 pull（双向流=冲突+覆盖+data loss）；多环境晋升用「每环境一分支+PR 过闸」买安全层，用「一分支多环境」买即时性（代价=误推直接进生产）；版本灰度可用「同分支新实例」；分支切换非事务——不清空实例，旧分支内容全部残留成混合态（来源：docs.n8n.io `administer/use-source-control-and-environments/choose-branching-patterns.md` 6,562B，2026-10-12 r545B 一手 curl 200 实拉、逐串命中 `n8n doesn't recommend this. To reduce the risk of merge conflicts and overwriting work, try to create a process where work goes in one direction: either to Git, or from Git, but not both.` / `Pushing and pulling to the same instance can cause data loss as changes are overridden when performing these actions.` / `You have to do a pull request in GitHub to copy work between environments.` / `you can create a new n8n instance with the new version, connect it to the Git branch and test it, while your production instance remains on the older version until you're confident it's safe to upgrade.` / `n8n doesn't clean up the existing contents of an instance when changing branches. Switching branches in this pattern results in all the workflows from each branch being in your instance.`）
- **实证（逐串）**：官方建议 don't push and pull to the same n8n instance——work goes in one direction: either to Git, or from Git, but not both（降低 merge conflicts 与 overwriting work 风险）；同实例双向 push/pull can cause data loss as changes are overridden。四模式：① Multiple instances, multiple branches——每实例绑自己的分支，dev 推分支 → GitHub PR → prod 分支 → pull 到 prod 实例；优势是 added safety layer（必须过 PR 才能把工作复制到生产）且支持两个以上实例；劣势是手动步骤多。② Multiple instances, one branch——多实例同一分支，工作流/标签/变量处处相同，push 即对其他环境可用；可用于版本测试（新版本实例连同一分支试跑，生产实例停在旧版本 until you're confident it's safe to upgrade）；风险是误推直接把工作送进生产，用 GitHub Action 自动 pull 到生产时要么回到多分支模式、要么保证永不推不想进生产的内容。③ One instance, multiple branches——owner 可切换实例连哪个分支，用于评审（评审实例在不同分支间切换加载不同人的工作）；**No cleanup**：切换分支不清空实例，结果是把各分支的工作流全部混在一个实例里。④ One instance, one branch——最简单。
- **判据**：① **发布拓扑先定流动方向**：同一实例既 push 又 pull = 双向流，冲突与覆盖风险随双向性而来（官方明示 data loss as changes are overridden）⇒ 内容要么单向进 Git、要么单向出 Git；确需双向必须有显式过闸（PR/评审），不能靠「小心一点」。② **环境晋升的安全层是「过闸动作」不是「意识」**：每环境一分支 + PR 过闸 = 复制到生产前有一道无法绕过的评审；一分支多环境用即时性换掉这道闸，代价是误推直达生产 ⇒ 自动化 pull 到生产的场景必须配多分支拓扑，或证明「永不推不想进的内容」是可执行约束。③ **分支拓扑即灰度开关**：同分支新实例试跑新版本、生产实例钉旧版本直到有信心——灰度不需要额外机制，是拓扑属性。④ **分支切换非事务，残留是默认行为**：切换不清空 ⇒ 「切过去看看」必然留下混合态；评审/试跑用完要显式清理，不能假设切换=替换（与 rm §归档不等于下线同向：位置变化≠状态重置）。⑤ 与 §版本号是跨部署面一致性对象（rm 1.118.0）分工：那条管版本号本身要同步到所有部署面，本条管实例-分支拓扑与内容流动方向。
- 提升层：工作流（发布拓扑与环境晋升）/ 工具（多环境治理）。触发词：don't push and pull to the same instance、one direction only、多实例多分支、PR 过闸晋升、一分支多环境、误推进生产、同分支新实例灰度、分支切换不清空、mixed state instance、overwriting work data loss。

## r545B · 共享文件改动的版本传播 + 提交前版本复位：改一个被导入的文件，所有受影响组件都要 bump；本地迭代号不是注册表版本，提交前必须复位（来源：pipedream.com/docs/components/contributing/guidelines.md 43,298B，2026-10-12 r545B 一手 curl 200 实拉、逐串命中 `If you update a file, you must increment the versions of all components that import or are affected by the updated file.` / `make sure to set it to the version it should be at in the registry prior to submitting your PR. For example, when you add an action to the registry, the version should be 0.0.1. If the action was at version 0.1.0 and you've fixed a bug, change it to 0.1.1 when committing your final code.` / `increment the MAJOR version when you make incompatible API changes, MINOR when you add functionality in a backwards compatible manner, and PATCH when you make backwards compatible bug fixes.`）
- **实证（逐串）**：① 改了文件，必须 bump **所有 import 或受该文件影响的组件**的版本——版本传播面=被影响面，不是被改面。② 本地开发把版本递增过多次后，提交 PR 前必须设成注册表应有的版本：新 action 进 registry = `0.0.1`；曾在 `0.1.0` 修了 bug ⇒ 提交最终代码时改 `0.1.1`——本地调试计数器与发布计数器是两回事。③ semver 三档判据：MAJOR=不兼容 API 变更，MINOR=向后兼容的新功能，PATCH=向后兼容的 bug 修复。
- **判据**：① **共享文件改动有隐藏的依赖方面**：改一个被 N 个组件导入的文件，只动文件本身不够——N 个消费方的版本全部要递增，否则下游拿着旧版本号引用新内容（或拿着新号跑旧内容），且不报错；发布检查必须算「被影响面」而不是「被改面」。② **本地迭代号 ≠ 发布号**：本地调试递增的版本号带着开发痕迹，原样提交会让版本历史失去语义（一个「修复」可能顶着一个 0.4.7）⇒ 提交前复位到目标 registry 版本（新进=初始版，修复=补丁位，新功能=次版本）。③ **semver 档位按兼容性判，不按改动量判**：「改了挺多」可以是 PATCH，「只改一行」可以是 MAJOR（签名/契约变了）——档位判据是兼容性影响面。④ 与 §版本号是跨部署面一致性对象（rm 1.118.0：同一制品的所有部署面要同步）分工：那条管**同一制品多面**，本条管**共享依赖的多消费方传播 + 本地/发布两个计数器**。
- 提升层：工作流（版本治理）/ 工具（发布前检查清单）。触发词：increment versions of all affected components、共享文件改动传播版本、被影响面不是被改面、本地迭代号 vs 注册表版本、提交前版本复位、0.0.1 新进、0.1.1 修复位、semver 三档按兼容性。

## r546A · 导入/合并配对按稳定 id 优先于名称：名称变更因此降为非破坏性（rename-column 不再挡 apply、不再要确认）；破坏性判定只留真正丢数据的操作（删列/改类型）；拒绝集显式枚举且拒写（名称 swap/cycle、id 跨表冲突、包内重复 id，拒绝时 nothing written）；旧包按名称配对并静默采纳包 id（表计 matched 需 dataTable:update）；竞态限制诚实声明（两 import 争同一 id→第二张表 DB 错误回滚）（来源：api.github.com/repos/n8n-io/n8n/pulls/40709，2026-10-12 merged 14:11Z，一手 gh api 逐串命中）
- **实证（逐串）**：改名的数据表列在包导入与晋升 apply 时**保留其值**——导出含每列 id，导入按 id 配对。配对（`overwrite`、`overwrite-non-destructive`）：**先按 id、再按名称**；目标列接纳包 id，新表保留；无 id 的旧包按名称配对如初。**改名是非破坏性的**：新增 `rename-column` 变更类型，只有删列或改类型才算破坏性 ⇒ 改名不再挡 apply、不再要确认。旧导入来的表列 id 不同：首次导入按名称配对并**静默采纳包 id**，表计 `matched` 且需 `dataTable:update`。**拒绝且什么都不写**：同表内列名 swap 或成环、某列 id 已被另一张表使用、一个包内同一列 id 用两次。顺带修：删列不再误报 `reorder-columns`；CLI/API/UI 文案不再把改名称为破坏性。已知限制：旧版 n8n 导不进带列 id 的包（先升级导入方实例）；两个导入争同一列 id 时第二张表以数据库错误回滚。
- **判据**：① **配对/合并按稳定标识优先于名称**：名称可改而 id 稳定 ⇒ 按 id 配对让"改名"从破坏性变更降为非破坏性——名称配对下每次改名都触发冲突确认，按 id 配对后改名只是 `rename-column`。② **破坏性判定按数据损失判，不按"字段变了"判**：删列/改类型丢数据算破坏性，改名不丢——变更分类判据是数据损失面。③ **拒绝集显式枚举且拒写**：名称 swap/cycle、id 跨表冲突、包内重复 id——拒绝时什么都不写（nothing written），不做部分应用；拒绝理由逐类命名。④ **旧数据迁移路径显式**：无 id 旧包按名称配对并静默采纳包 id、表计 matched 需 `dataTable:update`——兼容路径的账要记清，不能假装一次到位。⑤ **竞态限制诚实声明**：两导入争同一 id⇒第二张表 DB 错误回滚，作为 known limitation 写明，不假装原子。⑥ 与 r436B（同名主键冲突按破坏性变更申报）分工：那条管"同名冲突怎么申报"，本条管"按 id 配对把改名降为非破坏性 + 拒绝集形状"。
- 提升层：工作流（导入/晋升变更分类）/ 工具（配对与拒绝集设计）。触发词：配对按 id 优先、改名非破坏性、rename-column、破坏性按数据损失判、拒绝集拒写、swap/cycle 拒绝、id 跨表冲突、旧包静默采纳 id、matched 需 update、竞态回滚已知限制。


## 方向性 diff 的面板锚点应是「将被更新的那一方」，不是固定的本地/远程（来源：docs.n8n.io/administer/use-source-control-and-environments/compare-versions.md 4,906B，2026-10-13 r547C 一手 curl 200 实拉逐串命中，KB-direct：SKILL.md 正文已达 500 行上限）
- **实证**：n8n 工作流 diff 视图在**推**与**拉**两种场景下上下两个面板的本地/远程位置**互换**——推送时上面板=Git 仓库最新版本（远端）、下面板=实例当前保存版本（本地）；拉取时上面板=实例当前版本（本地）、下面板=Git 版本（远端）。但 n8n 明确了一条恒定规则："**In both cases, the top panel always displays the workflow that will update with changes.**"变更以三类着色：新增（绿 + "N"）、修改（橙 + "M"）、删除（红 + "D"）；修改的节点可点开再看**该节点的 JSON diff**，在决定推或拉之前核对确切配置。
- **判据**：① **方向性对比视图的锚点是"谁会被改"，不是"本地/远程"**：推与拉互换了位置，若按位置标注（"上面是远端"），有一半场景读者会把方向读反，且反得毫无察觉——**把位置语义换成影响语义，视图在两种方向下都自洽**。② **"决定前可核对"是差异视图的存在理由**：页面定位是"understand the exact changes ... **before you decide to either push or pull**"——差异视图不是装饰，是把不可逆动作前移成可审动作的装置；没有 diff 的推/拉等于盲签。③ **变更分类要三态齐全且可机读**（新增/修改/删除各带颜色与图标）：只有"有变化"会让读者自己去分辨是加还是删。④ **汇总层之下要有逐项下钻**（修改节点 → JSON diff）：只看汇总无法判断配置是否被改坏，下钻到对象级才是可裁决的粒度。⑤ 与 rm 1.120.0（实例-分支拓扑与单向流动）+ av 2.231.0（证明哈希排除时间戳）配套：前者定"往哪流"，本条定"流动前看什么"，后者定"证明怎么存"。
- 提升层：工具（版本对比视图设计）/ 工作流（推拉前的变更评审）。触发词：diff 面板锚点、top panel 将被更新的一方、推拉面板互换、影响语义替代位置语义、三类变更 N/M/D、节点级 JSON diff、决定推拉前先核对、compare-versions。

## 单向迁移线的两侧都要有检查：线前「前置条件清单」按本次实际需要裁剪，线前最后一刻「对副本重跑同一批检查」；差异处置只有重拷与显式认领两条（来源：api.github.com/repos/langflow-ai/langflow/pulls/15679 一手 curl 200，2026-10-13 r549B 实拉正文逐串命中）
- **实证**：问题面："The page walked an admin through the checks and the copies, and then stopped. The last two steps said 'Coming soon'. The data was copied and people were still locked out, and nothing on the page said how to tell that everything had arrived or how to start the new instance. Nothing at the top said what had to be ready either, so an admin found out one step at a time, the last of it after the pause." 新增前置面："'What you'll need' sits above the steps. It lists what has to be ready elsewhere, **each thing only when this instance's move calls for it**: an empty PostgreSQL database for an instance on SQLite, the pgvector extension when knowledge bases are on this server, a bucket and its keys when files are, then access to where the new instance runs, a place off this server for the backup, and a time when people can pause their changes. It is open until the first check is done, then closed and one click away." 收口面："'Check the copy' is the last step before the one-way line. It runs the checks of the first step against the copied data and sets each result beside this instance's. It runs **before the new instance starts, so what is missing can still be copied again**. A copy that matches is done with no click. With a difference, the step shows **only what differs, with what each side said**, and the admin either copies again or ticks that the difference is expected and continues. That word names the check the admin read..."
- **判据**：① **前置条件必须先于步骤清单呈现，且按本次迁移的实际形态裁剪**：全量罗列会让管理员自己判断哪条适用，漏判恰好发生在"以为不适用"的那条上 ⇒ **"需要准备什么"要由系统按实例配置推导，而不是交给执行者筛**。② **单向线之前必须用同一批检查重跑副本**：首步检查的是源，跨过不可逆线前检查的必须是目标 ⇒ **只验一遍等于承认"复制过程无损"这个没人证明过的假设**；重跑点要放在"还能再拷一次"的位置。③ **差异只呈现差异，并同时给出两侧各自的说法**：全量重排会让管理员在大量相同项里找不同，而只给结论不给两侧原值则无法判断谁对 ⇒ **比对输出的最小充分单元是"这一项 + 两侧原值"**。④ **差异处置只允许两条路，且都要显式**：重拷，或勾选"该差异是预期的"——勾选动作必须**指名它所依据的那条检查**（原文 "That word names the check the admin read"）⇒ **"我知道了"不是裁决，指名依据才是**。⑤ **向导里未完成步骤（"Coming soon"）是一种停机故障**：流程走到断点、数据已拷贝、用户被锁在外面却没有任何指引 ⇒ **流程类界面的半成品状态必须自带"现在你该怎么办"，否则它就是新的故障源**。⑥ 与 rm 1.117.0（形状迁移让旧形状编译期不兼容）/ av 2.238.0（回滚只恢复代码不恢复数据形态）分工：那两条管**迁移的不可逆性怎么表达**，本条管**不可逆线两侧的验证与差异裁决怎么做**。
- 提升层：工作流（迁移/升级编排与单向线管理）/ 工具（迁移向导与比对输出设计）。触发词：单向线前重跑检查、对副本重跑、前置条件按形态裁剪、只显示差异与两侧原值、差异预期显式勾选、勾选要指名依据、Coming soon 是停机故障、迁移页断点、副本核验、check the copy。

## 运行时迁移会静默改写资源上限：上限由多层共同决定，「不设限」要用 null 显式表达而不是给个大值（来源：api.github.com/repos/activepieces/activepieces/pulls/16400 一手 curl 200，2026-10-13 r549C 实拉正文逐串命中）
- **实证**："Deno code steps run with a hardcoded 128MB V8 heap cap (`--v8-flags=--max-old-space-size=128`), but the legacy lane it replaced only capped the heap in the **code-only** execution modes (the v8-isolate sandbox, `memoryLimit: 128`). In `UNSANDBOXED` and `SANDBOX_PROCESS` — the cloud path — legacy spawned `node --eval` with **no V8 flags**, so the only ceiling was the sandbox cgroup." 后果："Migrating to Deno **silently tightened the per-step limit** from 'hundreds of MB (cgroup)' to 128MB." 现网表现："flow ... ran successfully 12×/day for a week on legacy, then died with `Deno process exited with code null and signal SIGTRAP` on its first Deno run. Reverted as containment; this PR restores parity so it can be re-migrated." 修复形态："`deno.run` accepts `memoryLimitMb: null`, which **omits the `--max-old-space-size` flag entirely** (default stays 128MB for all existing callers...)"，并按 legacy 的 mode 划分逐一对齐（`UNSANDBOXED`/`SANDBOX_PROCESS` → null；code-only 两档 → 128MB）。
- **判据**：① **换运行时等于换一套默认资源上限，而这不在 release notes 里**：迁移评审要单独列一项"每种执行模式下的内存/CPU/超时上限各是多少"，逐模式比对新旧 ⇒ **只比对"能不能跑通"，会让收紧型变更在长时间稳定运行后才暴露**（此处稳定跑了一周才在首次 Deno 运行炸）。② **上限是分层的，只对齐一层不算对齐**：V8 标志是一层、cgroup 是另一层；旧路径"没有 V8 标志 + cgroup 兜底"，新路径"128MB 硬顶" ⇒ **"加了一个更严格的上限"与"把上限设满了"是两种变更，不能互相代替**。③ **"不设限"是一个需要显式建模的值**：用 `null` 表达"不传这个标志"而不是填一个很大的数 ⇒ 用大数表达"不限"会在某个真实工作负载上变成新的隐性天花板，且从配置里看不出来。④ **失败信号是 SIGTRAP / exit code null，不是 OOM 报错**：资源上限触发的崩溃形态随运行时而变 ⇒ **迁移后的故障判读要重新校准，不能沿用旧运行时的错误字典**。⑤ **先回滚再对齐，不要在线上边跑边调**：原文明确以回滚作为遏制手段、恢复语义对等后才重新迁移 ⇒ **语义对等是重新迁移的前置条件，不是迁移后的优化项**。⑥ 与 rm 1.124.0（单向线前对副本重跑检查）互补：那条管**数据/形态迁移的验证**，本条管**执行环境的资源语义对等**。
- 提升层：工作流（运行时/沙箱迁移评审）/ 工具（多层资源上限建模）。触发词：迁移静默收紧上限、逐执行模式比对、V8 标志与 cgroup 两层上限、memoryLimitMb null 不设限、大数表达不限是隐性天花板、SIGTRAP、exit code null、先回滚再对齐、语义对等后才能重迁、默认上限漂移。


## 特性退役的验收是「非对称」的：新增只需一处增益、移除必须零回归，且必须按候选集合而非单特性评估（来源：arxiv.org/abs/2610.13806 FORTE: A Production Framework for Feature Evaluation and Deprecation in Industrial Recommender Systems，45,808B，2026-10-13 r551C 实拉 abs 页逐串命中 `feature-lifecycle asymmetry: adding new features must produce gains on some metric, while feature removal must not regress any metric` / `it evaluates candidate feature sets constructed from all the low-rank features through grouped ablation` / `Lineage tracing identifies all downstream consumer models to realize the full savings` / `3 nested candidate sets of 32, 48, and 59 features` / `Online guardrails rejected the largest treatment` / `removing 43.3% of the model features` / `the impact on efficiency depends on model characteristics`；r551C 落地）
- **实证**：生产推荐系统的特性生命周期不对称——新增只要在某个指标上有增益即可，移除必须在**任何**指标上都不回归。退役难以排期的六个原因：与别的特性交互、重要性逐日变化、模型或数据漂移前无法评估、与其他上线争抢 A/B 位、在线 A/B 里造成回归、被多个模型消费需协调。FORTE 的做法：高效扰动实现支持**每日**评估；为处理交互，用**分组消融**评估由全部低秩特性构造出的候选**集合**，其离线结果足以预测在线 A/B；**血缘追踪**找出全部下游消费模型以实现完整收益。验证：搜索相关性模型给出 3 个嵌套候选集（32/48/59 个特性），**在线护栏否掉了最大的那一档**，48 个特性那档被选中，移除该模型 **43.3%** 的特征；大型排序模型识别 8 个候选，重训 + A/B 确认无回归；效率收益依赖模型特性，非通用结论。
- **判据**：① **增删不能用同一套验收标准**：新增的判据是「存在增益」，移除的判据是「不存在回归」⇒ 把「证明有价值」当成退役门槛，退役永远排不上队，系统只增不减。② **交互使单特性评估无效**：一个特性「看起来可删」但删不掉，是因为它与其他特性共同起作用 ⇒ 评估单位必须是**候选集合 + 分组消融**，逐个评估会在最后一步失败并浪费整轮预算。③ **收益面由消费者数量决定，要先做血缘追踪**：只从训练集删掉而下游消费模型仍在，节省就没兑现 ⇒ 退役清单要包含「谁还在消费它」，否则 ROI 计算是虚的。④ **离线结论要能预测在线才配占 A/B 位**：A/B 位是与上线争抢的稀缺资源，离线结果若与在线无关，退役实验就是纯成本 ⇒ 进在线前先声明离线-在线的可预测性依据。⑤ **候选集要嵌套给出，把护栏留在回路里**：一次给 32/48/59 三档，在线护栏否掉最大档、选中 48 档 ⇒ 只提交一个「最优集」会把护栏降级成通过/不通过，失去可回退的中间档。⑥ **收益必须按模型分报并声明非通用**：43.3% 属于搜索相关性模型，排序模型只识别出 8 个候选 ⇒ 退役收益是模型特性相关的，跨模型外推要先声明。⑦ 与 §批量退役三闸（PRUNE_CAP / 期望集+豁免名册）分工：那条管**清理动作的破坏面上界**（别误删、失败即停），本条管**退役决策的验收非对称、交互处理与在线护栏嵌入**（凭什么删、一次删多少）。
- 提升层：工作流（特性与能力退役治理）/ 工具（评估与 A/B 资源分配）。触发词：特性退役非对称、分组消融、候选集合评估、血缘追踪找下游消费者、嵌套候选集、在线护栏否掉最大档、离线预测在线、退役收益按模型分报。

## r552A · 准入控制要前置到「选择/分发」阶段：只在下游转换点设限，会把必然被拒的请求也发出去，换来拒绝-重排循环、优先级反转和被拒者占用他人配额（来源：api.github.com/repos/PrefectHQ/prefect/pulls/23084，2026-10-13 r552A 一手 gh api 200 逐串命中 `Deployment concurrency limits are enforced at the Scheduled -> Pending transition, but the work-pool polling query knows nothing about them` / `a deployment with 300 queued runs and 1 free slot has all 300 runs handed to a worker, 299 get rejected into AwaitingConcurrencySlot and rescheduled ~30s out, and the same set is re-selected on the next poll` / `FIFO inversion within a tier, because a bumped run loses its place to runs that were scheduled later` / `runs of a deployment with no slots left are skipped in the innermost lateral, so they don't consume queue or pool slots another deployment could use` / `a deployment with partial capacity contributes at most limit - active_slots runs, earliest scheduled first` / `CANCEL_NEW deployments are exempt: those runs must reach a worker so the transition can cancel them` / `an inactive limit offers no slots` / `SecureFlowConcurrencySlots is untouched and stays the authority for races between concurrent workers — this only stops handing out runs that the transition would certainly reject` / `Slot decay is not modeled in the query` / `The per-deployment cap is applied after the pool-level LIMIT in the Postgres template, so a poll can return fewer runs than the pool has capacity for`；r552A 落地）
- **实证**：部署级并发上限原先只在 `Scheduled -> Pending` 转换点执行，而 work-pool 轮询查询完全不知道它。于是「300 个排队运行、只剩 1 个空位」时，300 个全部发给 worker，299 个被拒进 `AwaitingConcurrencySlot` 并在约 30 秒后重排，下一轮轮询又选中同一批。两个后果：每次尖峰都来一轮 poll/reject/reschedule 循环，压 API 与数据库；同层内 FIFO 反转——被挤下去的运行把位置输给了更晚上才被调度的运行。
- **判据**：① **只在下游转换点设限，等于不设限**：准入判断若只有执行点有，选择器会把必然被拒的候选也发出去 ⇒ 限额类约束要在「选谁」与「放谁过」两层都实现，且两层的判据必须同源。② **被拒的请求会消耗别人的配额**：299 个被拒运行仍占着 queue/pool slot，别的部署本可以用 ⇒ 准入失败不能免费，浪费面要按「谁因此拿不到资源」算。③ **拒绝-重排会形成正反馈循环**：同一批被反复选中、反复拒、反复重排 ⇒ 看到「尖峰时下游压力飙升」先查选择器是否在重复投递注定失败的候选。④ **部分容量按最早优先取上限差**：`limit - active_slots`，「剩 1 个槽、几百个合格」时取 1 个，不是 0 也不是几百 ⇒ 限流取值要写成可算的表达式，别用「还有空位就全给」。⑤ **需要到达才能取消的形态必须豁免**：`CANCEL_NEW` 部署的运行必须到达 worker，转换点才能取消它们，否则它们永远停在 Scheduled ⇒ 豁免清单要按「下游要靠这次到达完成什么动作」逐条列，不能一刀切。⑥ **权威仍在竞态裁决处，本层只挡必然被拒**：原文明写 `SecureFlowConcurrencySlots` 仍是并发 worker 间竞态的权威，本次改动只停止投递确定会被拒的运行 ⇒ 分层准入要声明各层负责哪类不确定性，重叠或留空都会出事故。⑦ **未建模维度要按保守处理并写进结论**：slot decay 未进查询（部署级限额 `slot_decay_per_second = 0` 故精确；衰减型限额会被保守对待一个轮询周期）⇒ 简化假设的方向必须是「少给」而不是「多给」。⑧ **分层位置决定容量填不满，要诚实声明**：Postgres 模板里每部署上限加在池级 `LIMIT` 之后，池有余量时一次轮询也可能返回更少运行 ⇒ 已知的容量缺口要写进设计说明，别让运维按「池有多少空位就返回多少」做预期。
- 提升层：工作流（准入控制分层与配额归属）/ 工具（选择/分发查询的准入前置）。触发词：准入只在下游转换点、300 runs 1 slot、poll reject reschedule 循环、FIFO inversion、被拒者占他人 slot、limit - active_slots earliest first、CANCEL_NEW 豁免、权威仍在竞态层、slot decay 未建模、分层 LIMIT 容量填不满。
- 与 rm「关键环境的准入闸门要做成动作级硬约束，不是流程文档」分工：那条管**发布/上线类动作的准入如何绕不过去**，本条管**运行时配额型准入在选择阶段的前置与被拒者成本归属**。

## r552B · 退场残留的清理要按「残余代价」定默认值：纯视觉且不计费的残留不值得默认开启清理，清理失败只能警告不能掩盖主结果，清掉面板条目不等于清掉证据（来源：api.github.com/repos/zenml-io/zenml/pulls/4993，2026-10-13 r552B 一手 gh api 200 逐串命中 `After a step sandbox finishes, the Modal app entry remains in the Modal dashboard as deployed, Tasks: 0` / `This is purely visual clutter — idle apps incur no compute charges — but accumulates quickly for users running many ZenML pipelines or steps on Modal (each step run creates one app named zenml-<step-run-id>-<step-name>)` / `a new stop_app_after_run: bool = False setting` / `early-returns when the setting is False, otherwise calls stop_modal_app() with warning-only error handling so cleanup can never mask the step result` / `modal.App has no public .stop() method. The Modal CLI is the only supported programmatic path for stopping a deployed app` / `inject MODAL_TOKEN_ID / MODAL_TOKEN_SECRET from ZenML's configured credentials so the call works regardless of ambient auth state` / `Stopped apps are still visible in the "recently stopped" section with their full log history intact, so debugging is unaffected`；r552B 落地）
- **实证**：step 沙箱结束后，Modal 面板里留下一条 `deployed, Tasks: 0` 的 app 记录——纯视觉杂乱，空闲 app 不计算力费用，但每个 step run 都会建一个 `zenml-<step-run-id>-<step-name>`，跑得多了积累很快。修复新增 `stop_app_after_run: bool = False`（step operator 与 orchestrator 两个 flavor 共用的 `ModalSettingsMixin`），开启时覆盖 #4990 引入的 `cleanup_step_submission()` 钩子，在沙箱到达终态后经 subprocess 调 `modal app stop --yes <app-name>`，面板条目从 deployed 转为 stopped。
- **判据**：① **清理的默认值由残余代价定，不由「看起来干净」定**：本例残留不计费、不占配额，只是列表变长 ⇒ 默认关闭、按积累速度由使用者决定；若残余会计费、会耗尽配额或会顶到配额表上界，默认值就必须反过来。② **清理失败只能警告，不能掩盖主结果**：`warning-only error handling so cleanup can never mask the step result` ⇒ 附属动作的失败不得翻转主动作的终态，否则一次面板清理失败会让整个 step 判红。③ **清理后必须保留可观测性**：stopped 的 app 仍在「recently stopped」区且日志历史完整 ⇒ 「面板上不再显示 deployed」不等于「证据被销毁」，退场动作要先确认残留物是否仍可取证。④ **没有公开 API 时的替代路径要显式注入凭据**：`modal.App` 无公开 `.stop()`，CLI 是唯一受支持的编程路径；凭据从 ZenML 自身配置注入而不依赖 ambient auth ⇒ 否则换一个执行环境（无环境变量、不同身份）调用就静默失效。⑤ **钩子可覆盖且关闭时早退**：设置为 `False` 时 `cleanup_step_submission()` 直接 early-return ⇒ 可选清理要走可覆盖钩子 + 默认早退，不要把清理逻辑焊死在主路径里。
- 提升层：工作流（资源退场与清理分级）/ 工具（退场残留的默认值决策）。触发词：deployed Tasks 0 残留、stop_app_after_run 默认 False、warning-only 不掩盖主结果、recently stopped 保日志、无公开 API 走 CLI、凭据注入不靠 ambient auth、cleanup 钩子早退。
- 与 av「收尾清理失败不许被'结果已出'吞掉——清理失败要改成显式错误，否则下一次运行带着脏状态却显示上轮绿」分工：那条管**残余会造成脏状态影响下一次运行**（此时必须显式错误），本条管**残余只是视觉 clutter 且不计费**（此时警告即可）——判据是「没清理掉的残余会不会影响下一次运行」，不是清理动作本身重不重要。
## r553A · 引用必须自足到能唯一确定目标：缺一个维度，解析就退化为「当前排名」，环境一变即静默改绑（来源：api.github.com/repos/activepieces/activepieces/pulls/16264，2026-10-13 r553A 一手 gh api 200 正文逐串命中）
- **实证**："the server's default model on agent create saved a provider and model but no key, so the run (and the picker) followed whichever key ranked first. Adding a second key of the same provider silently moved the agent to it." 修法："Create pins the chat key"、「Any save that names a provider without a key pins the key a run would use right then」、"Moving an agent keeps its key if the target project can use it, otherwise re-pins… This runs inside the move transaction, on the locked row and its connection."；失效呈现："A pick that no longer exists shows an amber `Unavailable` chip and is never swapped silently. A deleted tier shows its replacement as `Moved`."；不完备记账："Agents saved before this PR stay unpinned until their next save. There is no backfill migration."
- **判据**：① **缺省一个维度不是"少记一个字段"，而是把绑定从显式改成动态**：引用不完整时，解析只能回落到运行时状态（当前排名）⇒ **环境里任何新增同类资源都会改写既有绑定的指向**，且没有任何报错。② **补全要以"此刻运行时会选到谁"为准，并在同一事务的锁定行上完成**：移动/改名时的重绑必须落在事务内、对锁定记录做，事后异步补会留下漂移窗口。③ **目标失效要显式呈现，不替代用户换**：不存在标 `Unavailable`、已删给 `Moved`（附带迁移路径），选择层"never writes a default by itself" ⇒ **静默替换是把一次需要用户确认的变更伪装成没有发生**。④ **迁移的不完备必须写进台账**：无 backfill 迁移要让"存量仍是未 pin 状态、下次保存才补全"显式可见，否则账实不符。⑤ **与既有条目分工**：rm「配对按稳定 id 优先于名称 / 改名因此降为非破坏性」管**标识变了怎么配对**；rm「换默认不回填存量引用」管**默认值变动与存量的关系**；本条更前置——**问引用本身是否自足**，不自足时前两条都无从生效。
- 提升层：工作流（引用与绑定治理）/ 可复用 Skill。触发词：引用缺维、provider 无 key、运行时排名解析、静默改绑、补全 pin 到事务锁定行、Unavailable 不替、Moved 给迁移路径、无 backfill 诚实声明。

## r556A · 默认版本切换只决定「新对象拿哪个版本」：存量按各自已存的版本号解析，且刻意不把旧号重映射到新实现（来源：api.github.com/repos/n8n-io/n8n/issues/40744，2026-10-13 r556A 一手 curl 200 逐串命中 `Makes version 2 the version a user gets when they add a Kafka node or a Kafka Trigger from the nodes panel` / `Version 2 shipped as an opt-in beta on 18 August 2026 ... Version 2 is deliberately not the default until general availability` / `n8n saves typeVersion on every node, and VersionedNodeType.getNodeType() returns the saved version` / `defaultVersion only decides what a new node gets, plus the fallback for a node that carries no typeVersion` / `This deliberately does not remap 1.3 to KafkaTriggerV2, which would move live workflows onto a different library without the user asking`）
- **实证**：Kafka Node / Kafka Trigger 的 `defaultVersion` 由 1→2（触发器由 1.3→2），V2 基于维护中的 `@confluentinc/kafka-javascript`，V1 跑在已不维护的 `kafkajs` 上。原文写明三件「不变」：① 存量工作流不迁移，每个节点上都存了 `typeVersion`，`getNodeType()` 按存的值解析；② 版本 1/1.1/1.2/1.3 保持注册、仍解析到 `KafkaTriggerV1`，既有工作流继续跑旧库；③ **刻意不把 1.3 重映射到 V2**，理由是「会在用户不知情的情况下把线上工作流搬到另一个库上」。`defaultVersion` 只管新节点拿什么，以及**不带 `typeVersion` 的节点**的兜底。beta 期的 hold-back 注释（`Version 2 is deliberately not the default until general availability`）随 GA 一并删除。
- **判据**：① **默认版本是「新建面」的旋钮，不是「存量面」的迁移器**：把两者混为一谈就是经典的静默升级事故——存量对象按自己记录的版本解析，默认值只对**新建对象**与**无版本记录的兜底**生效。② **必须显式声明「不重映射」并给出理由**：不重映射的理由不是懒，是「重映射等于在用户不知情时替他们换实现」；把这条写进发布说明，读者才知道新默认值不会动到老东西。③ **旧版本必须保持注册可解析**：只加新号、不保旧号，等于用默认值掩盖了一次强制迁移；正确形态是新旧并存 + 各自可解析。④ **beta 期要显式 hold-back 默认值并留注释**：把「为什么现在不是默认」写进代码注释，GA 时该注释与 hold-back 一起删除——这样「默认值何时变过」在历史里可查。⑤ **验收要分「新对象」与「存量对象」两条断言**：新加节点/触发器拿到新默认号；已存在 `typeVersion` 的对象解析结果不变；无 `typeVersion` 的走兜底。三条缺一条就等于没验。
- 提升层：工作流（版本默认值与存量解析）/ 工具（发布前新旧并存核对）。触发词：defaultVersion 只管新对象、存量按 typeVersion 解析、刻意不重映射、旧版本保持注册、beta hold-back 默认值、默认值切换 ≠ 静默升级。
- 与既有「增量版本 / 存量自动升级 / 新老行为并存」族分工：那些讲版本号语义，本条讲**默认值的作用面**——同一个「并存」纪律在默认值这个入口上的具体形态（默认值只影响新建面）。


## r557A · 编辑态字段会顺着部署路径泄进持久层与版本控制：同步比较的两侧都要 strip，且「已知无害」字段应从部署面剥离而不是靠调用方自觉（来源：api.github.com/repos/windmill-labs/windmill/issues/11719，2026-10-13 r557A 一手 gh api 200 逐串命中 `parent_version is the low-code app editor's stale-draft base ... It lives on the app value, so every editor deploy persisted it, and wmill sync pull wrote it into app.yaml` / `It shows up as a diff in git-synced files and in version diffs, and was mistaken for the cause of #11717 (it is not)` / `stripEditorState removes it from the pulled app.yaml, from what pushApp deploys, and from both sides of the sync comparison` / `a tracked file that still carries it therefore produces no phantom change and no redeploy` / `No backend strip: the app value is stored as raw JSON, and parsing every app on write to remove one key is not worth it`）
- **实证**：`parent_version` 是低代码 app 编辑器的「过期草稿基线」（打开后别人先部署过时的检测），**只服务于编辑器**。但它挂在 app 值上 ⇒ 每次编辑器部署都把它持久化进已部署实体，`wmill sync pull` 也把它写进 `app.yaml`（进入 git 跟踪文件）⇒ 两个后果：① 每次同步都产生只因该字段变化的 diff，触发**幽灵重部署**；② 排查 #11717 时**误判它是根因**（其实不是）。修法覆盖四处：编辑器部署请求体、草稿部署、CLI `stripEditorState`（pull 出的 yaml / push 的体 / **比较的两侧**）。原文明确不做后端剥离：app 值以裸 JSON 存储，为删一个键而解析每个 app 不划算。
- **判据**：① **编辑态字段与生产态字段必须分面，且「它自己不涨」不代表「它不会变」**：`parent_version` 每次部署都变 ⇒ 判据不是「这个字段内容稳不稳」，而是「这个字段是否只服务于某个界面」。② **部署即持久化 ⇒ 编辑器的内部状态会顺着部署路径进 git**：任何编辑器/客户端专用字段挂在同一个对象上，部署一次就进了同步面 ⇒ 加字段时必须问「它会不会被 sync pull 带走」。③ **同步比较必须两侧都 strip**：只在写入侧 strip，比较侧残留旧值仍会产生 diff ⇒ 校验方式是「比较函数取到的是不是同一条清洗后的路径」，本例明确 `both sides of the sync comparison`。④ **脏文件要能自动消解而非要求用户改**：已跟踪文件里带着该字段时，`no phantom change and no redeploy`，字段在下一次文件被重写时自然消失 ⇒ 兼容性做在读取路径上，不做迁移。⑤ **「已知无害字段造成的 diff」会污染根因判断**：phantom diff 使每次部署看起来都「有变化」，进而把无关字段当根因 ⇒ 版本管理侧要把「字段语义不属于该面」列为独立缺陷类。⑥ 与 §r545B 实例-分支拓扑单向流动、§版本号跨部署面一致性分工：那些管**值跨面一致**，本条管**字段不该跨面存在**——前者是同步什么，后者是不该同步什么。
- 提升层：工作流（部署态与编辑态分面）/ 工具（同步与比较的字段清洗）。触发词：编辑态字段、parent_version、部署持久化、sync pull 写进 yaml、phantom diff、幽灵重部署、比较两侧都 strip、脏文件自动消解、stripEditorState、字段语义不属于该面。

## r557B · 签名 feed 的验签通过不等于可安装：三条件缺一即自签闭环或跨源重放（来源：docs.openclaw.ai/cli/plugins/marketplace.md，2026-10-13 r557B 一手 curl 200 逐串命中 `Public keys must come from a trusted release or operator channel, not from a key endpoint on the feed host` / `OpenClaw verifies the DSSE envelope and, when a profile declares feedId, requires the decoded payload ID to match it` / `The built-in clawhub-public profile always declares its identity, preventing a valid document for another feed from being replayed through that profile` / `existing custom signed profiles that omit feedId retain signature verification without payload-identity binding` / `Use --expected-sha256 <sha256> to require a matching payload checksum` / `the built-in profile does not grant signed-feed install authority`）
- **实证**：OpenClaw 的托管 feed 刷新会保存快照，`refresh` 接受 `--expected-sha256` 要求新鲜载荷匹配钉死的校验和。签名 profile 侧三件事同时成立：① **公钥来源分离**——「公钥必须来自可信的发布或运维渠道，**不能取自 feed 主机自己的 key endpoint**」；② **payload identity 绑定**——验 DSSE 封套后，若 profile 声明了 `feedId` 则要求解码出的载荷 ID 与之匹配，内置 `clawhub-public` 恒声明自身身份，**防止「对另一个 feed 合法的有效文档」被重放进本 profile**；③ **过渡期不对称**——旧的自定义签名 profile 若省略 `feedId`，仍保留验签但**没有身份绑定**；内置 profile 在 ClawHub 交出生产公钥之前**不授予 signed-feed 安装权**。
- **判据**：① **「验签通过」不等于「这份内容属于这个源」**：签名只证明「某把钥匙签过」，不证明「签的是这个 feed 的内容」⇒ 必须有第二维身份绑定（payload ID == profile 声明的 feedId），否则任何一份被合法签过的旧文档都能被重放。② **钥匙与被签物不得同源**：公钥从 feed host 的 key endpoint 取 ⇒ 攻破 host 即可自签任意内容，验签链退化为自签闭环 ⇒ 公钥的信任锚必须是**带外**的发布/运维渠道。③ **过渡期的宽松配置要显式登记为风险**：省略 `feedId` 仍可验签，说明兼容路径存在 ⇒ 审查时把「哪些 profile 缺身份绑定」列成清单，而不是记一句「已验签」。④ **权限授予可以与机制上线解耦**：机制先上、安装权后授（`does not grant signed-feed install authority`）⇒ 「有验签能力」与「可安装」是两个状态，验收要分别断言。⑤ **钉校验和是可选的第四层**：未钉时可回退 bundled/快照（可用性优先），钉后不匹配即失败（一致性优先）⇒ 钉不钉要按场景显式决策，不能默认。⑥ 与 §签名密钥只可用不可读（r551B，ssc）分工：那条管**签名私钥的托管面**，本条管**签名结果的消费面**（这份签名能不能用来安装）；与 §目录级 detached 签名 / OMS 链分工：那些管制品未被改，本条管**制品的归属源**。
- 提升层：工作流（供应链信任）/ 工具（签名与发布源绑定）。触发词：签名 feed、feedId、payload identity、跨 feed 重放、公钥不得取自 feed host、自签闭环、带外信任锚、expected-sha256 钉校验和、过渡期无身份绑定、安装权与验签能力分离。

## r557C · 依赖冲突的修法是「取最小放宽量 + 在约束旁记录理由 + 上界不触破坏性变更」，不是直接删 pin；验收落在解析器干跑（来源：api.github.com/repos/zenml-io/zenml/issues/5341，2026-10-13 r557C 一手 gh api 200 逐串命中 `The LangChain integration pinned langchain==0.3.0 (September 2024). That release requires tenacity<9, so the combined integration environment that fast CI installs cannot be resolved as soon as any other integration needs tenacity 9. This currently blocks #5312` / `This PR relaxes the pin to langchain>=0.3.5,<1.0` / `0.3.5 is the first release that lifted the tenacity<9 pin (it allows <10; 0.3.20 dropped the constraint altogether)` / `<1.0 because LangChain 1.0 removed the langchain.vectorstores and langchain.docstore import paths that the materializers use. Moving to 1.x would need import rewrites and is a separate change` / `The reason is recorded in a comment next to the requirement` / `Resolver dry run (uv pip compile) of the exact fast-CI combined integration list ... resolves cleanly to langchain==0.3.30 ... The same list fails to resolve with langchain==0.3.0`）
- **实证**：LangChain 集成把 `langchain==0.3.0` 钉死（2024-09），而该版本要求 `tenacity<9` ⇒ 任何其他集成需要 tenacity 9 时，fast-CI 装的合并集成环境**解析不出来**，直接阻塞 #5312（typesafe-sdk 要求 `tenacity>=9`）。修法把 pin 放宽到 `>=0.3.5,<1.0`，并逐条给出边界理由：`0.3.5` 是第一个解除 `tenacity<9` 的版本（它允许 `<10`，`0.3.20` 完全去掉该约束）；**上界 `<1.0`** 因为 LangChain 1.0 移除了 materializers 依赖的 `langchain.vectorstores` / `langchain.docstore` 导入路径，迁移到 1.x 需要改写导入、属独立变更。理由**写在约束旁边的注释里**。验收是**解析器干跑**（`uv pip compile`）跑 fast-CI 的确切合并清单：新范围加 `typesafe-sdk>=0.7.1` 干净解析到 `langchain==0.3.30` / `langchain-community==0.3.31` / `tenancy==9.1.4`，同一清单在 `==0.3.0` 下解析失败；另在 Python 3.11 venv 上三个 LangChain materializer 测试通过。
- **判据**：① **冲突修法是「放宽到刚好够」而不是「删掉约束」**：上界 1.0 不因冲突而删除，而是由**独立且已识别的不兼容**（导入路径移除）决定 ⇒ 每条约束要么被证据解除，要么带着理由收窄，禁止无理由删除。② **下界取「第一个解除冲突的版本」，上界取「下一个已知破坏面」**：0.3.5 是首个让位版本，1.0 是首个移除所需 API 的版本 ⇒ 一个范围的两个端点各有各的取证来源，写不出这个来源就说明是拍的。③ **理由必须与约束同处一地（写在旁边）**：原文 `The reason is recorded in a comment next to the requirement` ⇒ 否则半年后没人知道这个上界为什么不是 1.1。④ **验收是解析器干跑，不是安装成功**：干跑能在写盘前证明**合并清单**可解析；只在自己那一个集成里装成功 ≠ 合并环境能解析，而阻塞恰恰发生在合并面。⑤ **旧约束下的失败也要断言**：原文明确「同一清单在 `==0.3.0` 下失败」⇒ 修复类 PR 的测试要能说明「若不修会怎样」，否则无法区分真修复与偶然通过。⑥ **能用旧形态就别做破坏性改写**：1.0 需要导入重写，本轮明确划为独立变更 ⇒ 依赖升级的最小单位是「解除阻塞」，跨大版本的迁移另立项。
- 提升层：工作流（依赖治理）/ 工具（约束求解与验收）。触发词：pin 冲突、最小放宽量、上界由已知破坏面定、tenacity<9、导入路径移除、理由写在约束旁、解析器干跑 uv pip compile、合并集成清单、旧约束下失败断言、迁移另立项。
- 与 §兼容闸门按「谁更可能是错的一方」分向分工：那条管**运行时版本兼容判定**，本条管**构建期约束求解**——同一个版本问题，一个在运行、一个在解析。

## r558A · 自动迁移必须 fail-closed：仅在无损时才执行，不能精确映射则抛错、原件保持不变并逐节点列出例外条件（来源：api.github.com/repos/n8n-io/n8n/issues/40877，2026-10-13 r558A 一手 gh api 200 逐串命中 `A migration runs only when it is lossless. Every parameter maps, runtime behavior stays the same, and the result still runs on 1.x and 2.x. If a node has a configuration that does not map exactly, the migration throws. The workflow stays unchanged, and the report shows the reason` / `Cron -> Schedule Trigger 1.4: Exceptions (the migration throws when) There are no trigger times. Two trigger times are identical. A value is an expression or out of range` / `The PR also groups all node-removal migrations under migrations/node-removals/`）
- **实证**：n8n 为被移除节点做「一键迁移」，原则写在正文里：**只有无损才执行**——每个参数都能映射、运行行为不变、结果在 1.x 与 2.x 都能跑；只要某项配置**不能精确映射就抛错**，工作流**原样不动**，报告给出原因。并且逐节点列出「什么情况会抛错」，例如 Cron→Schedule Trigger 在「没有任何触发时间 / 两个触发时间相同 / 值是表达式或越界（如每 60 分钟、每 24 小时）/ 模式未知」时抛错。所有节点移除迁移统一归档到 `migrations/node-removals/`。
- **判据**：① **自动改写必须声明「无损」的具体含义**，而不是声称等价：本文把无损定义为「参数逐一映射 + 行为不变 + 双版本可跑」三条 ⇒ 设计自动迁移/自动升级时，把这三个条件写成可判定的判据，不能写「尽量保留」。② **不能精确映射就中止，且中止要可见**：抛错 + 原件不变 + 报告列原因，是 fail-closed 的最小三件套；静默跳过会让用户在不知情下拿到半迁移的工作流。③ **例外条件必须逐字段枚举，并覆盖「表达式化」这类逃逸口**：本例多次点名 `is an expression`——用户把常量改成表达式后，迁移的精确映射前提就不再成立 ⇒ 凡是「按值做映射」的迁移，都必须先判断该值是否为表达式。④ **迁移产物要同时在旧新两个版本上可运行**才算通过，否则「迁移」只是把问题推给下一次升级。⑤ **迁移族要集中归档到一个目录**，便于按「移除节点」这一维度统一审计哪些迁移存在、哪些会抛错。
- 提升层：工作流（迁移与升级）/ 工具（自动改写的无损门）。触发词：自动迁移 fail-closed、仅无损时执行、不能精确映射就抛错、原件不变、例外条件逐字段枚举、表达式化逃逸、双版本可运行、迁移族集中归档。

## r558A · 对外副作用的记账以「已发出」为准：发信成功后标记失败仍计为已通知，重发即提醒并刷新时间（来源：api.github.com/repos/n8n-io/n8n/issues/40952 + /40949，2026-10-13 r558A 一手 gh api 200 逐串命中 `A finding is marked notified with a notifiedAt only after its owner's email went out, so a repeated call is a reminder that bumps the date` / `A failed database mark after a sent email is logged and the workflow still counts as notified, so nobody re-sends the email` / `The response names the notified workflows and the skipped ones with a reason: no_owner, no_finding or send_failed` / `The endpoint returns 400 when SMTP is not set up` / `One email per owner lists all of their selected workflows` / `The state select is disabled while a notification is in flight, so a pending email cannot overwrite a newer state`）
- **实证**：n8n 的「通知工作流负责人」端点在**邮件真正发出之后**才把 finding 标记为 `notified` 并记 `notifiedAt` ⇒ 重复调用被设计成**提醒**并刷新该时间。若邮件已发出但随后的数据库标记失败，只记日志，该工作流**仍计为已通知**，以免有人重发邮件。响应显式区分已通知与被跳过，跳过原因枚举 `no_owner` / `no_finding` / `send_failed`；未配置 SMTP 直接返回 400。UI 侧：通知在途时状态下拉禁用，避免一封在途邮件覆盖更新的状态。
- **判据**：① **对外副作用的「完成」判据是副作用发生，不是本地记账成功**：先发信后标记的架构里，标记失败必须按「已发生」处理，否则重试会重复触达外部收件人 ⇒ 凡「发消息/发邮件/下单/建工单」类动作，都要把「记录失败但已发生」写成显式分支。② **重复调用要定义成幂等的提醒而非错误**：同一请求再次进来应刷新时间戳并重复告知，不报错也不静默跳过 ⇒ 与 dl 既有幂等纪律同族（跑第二遍世界不变），本条补的是**面向人的重复触达**语义。③ **跳过必须带原因枚举**：`no_owner` / `no_finding` / `send_failed` 三态让「没通知到」与「通知到了」在同一响应里可分辨；只回一个布尔值会把部分成功压成全失败。④ **前置依赖缺失要在入口硬失败**：无 SMTP 时返回 400，而不是排队等一个永远不会到的发送。⑤ **在途状态不可被更旧的写入覆盖**：通知在途时禁用状态变更 ⇒ 异步副作用与状态机并发时，须有「在途保护」而非依赖时序恰好正确。
- 提升层：工作流（对外副作用记账与幂等）/ 工具（通知类端点语义）。触发词：以副作用为准记账、发信后标记失败仍计已通知、重复调用即提醒、跳过原因枚举、无 SMTP 返 400、在途保护。

## r558B · 模型请求参数的能力假设按「家族 × 版本」维护：关闭型优化在新家族上从优化变成阻断（旧参数可能整体不被支持）（来源：api.github.com/repos/activepieces/activepieces/issues/16451，2026-10-13 r558B 一手 gh api 200 逐串命中 `Agent runs and chat turns on a customer's own Anthropic or Bedrock key failed on their first step with Claude Opus 5.5 ("thinking.type.disabled" is not supported for this model). We sent thinking: disabled for the first step and the discovery phase, and enabled with a budget afterwards. The adaptive-only models (Opus 4.7 and newer, Sonnet 5, Haiku 5.5, Fable) reject both` / `buildProviderOptions now sends adaptive thinking to those models, at low effort where we used to switch thinking off. Older models keep the current behaviour` / `Production: 15 failed EXECUTE_AGENT_RUN jobs on 2026-10-12 across 2 platforms, all claude-opus-5-5 on a direct Anthropic key` / `No live call against Opus 5.5 yet`）
- **实证**：客户自有 Anthropic / Bedrock key 上用 Claude Opus 5.5 的 agent 运行，**第一步就失败**，报错 `thinking.type.disabled is not supported for this model`。做法此前是：首步与 discovery 阶段发 `thinking: disabled`，其后发 `enabled` + budget；而**只支持 adaptive 的家族（Opus 4.7 及更新、Sonnet 5、Haiku 5.5、Fable）两种都不接受**。修法：`buildProviderOptions` 对这些模型改发 adaptive thinking、并在我们原先「关掉推理」的位置给 `low` effort，旧模型保持原行为。生产证据：2026-10-12 单日 15 个 `EXECUTE_AGENT_RUN` job 失败、跨 2 个平台，全部 `claude-opus-5-5`。原文诚实边界：**尚未对 Opus 5.5 做实调验证**。
- **判据**：① **「关掉某能力」不是单调安全的优化，它可能在新版本上变成阻断**：我们把 `thinking: disabled` 当作省成本/省延迟的手段，而新型号直接拒绝这个参数 ⇒ 参数取值必须按**能力矩阵**而非全局默认值下发；出现「参数不被支持」类报错时，先查是不是某个家族的新型号。② **降级路径要跟着家族矩阵走，而不是留在旧默认值上**：修法不是「关掉」也不是「开着」，而是换一种**该家族支持的表达**（adaptive + `low` effort）来达成同样的省算力目的 ⇒ 优化项与兼容项在实现上要分开声明，避免一处改动连带失效。③ **兼容矩阵的粒度是「家族 × 版本」不是「厂商」**：原文列的是具体家族名单（Opus 4.7+ / Sonnet 5 / Haiku 5.5 / Fable），旧模型保持不变 ⇒ 验收要覆盖「矩阵内每一族都发对参数」和「矩阵外仍走原路径」两侧，不能只测一个代表模型。④ **首步失败具有放大效应**：失败发生在第一步 discovery 阶段 ⇒ 表现为「整批作业全灭」而非「某个功能不可用」，监控要能识别这种「同型号批量同错」形态。⑤ **未做实调验证的兼容修复必须标注**：原文自陈无 live call ⇒ 登记为「已按错误信息修复、待真实调用复验」，不得当作已验证能力写进台账。与 §依赖冲突取最小放宽量（r557C，rm）分工：那条管**构建期包版本约束**，本条管**运行时模型请求参数的家族能力**——两者都是「版本推进会让既有假设失效」，一个在解析、一个在请求体。
- 提升层：工作流（模型请求参数治理）/ 工具（能力矩阵与降级路径）。触发词：参数不被支持、thinking.type.disabled、adaptive-only 家族、能力矩阵按家族×版本、降级路径随矩阵更新、关闭型优化变阻断、首步失败批量放大、未实调须标注待复验。

## r559A · schema 变更的兼容窗口 = 活跃进程里已缓存计划的寿命，须「自愈 + 迁移期不改类型 + 版本门控延迟生效」三段一起做（来源：windmill-labs/windmill #11737，2026-10-14 r559A 一手 gh api 200 逐串命中 `cached plan must not change result type` / `OVERRIDDEN_MIGRATIONS` / `before_acquire` / `MIN_VERSION_SUPPORTS_AEAD_SECRETS`）
- **实证**：迁移 `20261012213357_widen_variable_value`（1.831）把 `variable.value` 从 `VARCHAR(15000)` 改成 `VARCHAR(15040)`。Postgres 把 varchar 长度变化**当作结果类型变化**，于是**每个活跃进程早已 prepared 的语句在此列上全部失败**（`cached plan must not change result type`），直到该连接关闭。sqlx 按池连接保存 prepared statement，服务端连接池寿命最长 30 分钟 ⇒ 滚动升级期间**上一版本的服务器持续读变量/资源失败**，最长半小时。修法三段：① **自愈**：进程遇到的第一个 stale-cached-plan 错误即通过连接池的 `before_acquire` 退役该错误之前开启的全部池连接，代价从「最长 30 分钟失败」降为「每个进程约一次失败查询」；② **迁移时刻不改类型**：尚未迁移的库通过 `OVERRIDDEN_MIGRATIONS` 覆写为**只加 CHECK 约束**，迁移文件与其校验和不变 ⇒ 已迁移的库完全不受影响；③ **延迟加宽**：由 server monitor 在 `MIN_VERSION_SUPPORTS_AEAD_SECRETS`（1.832，即本修复所在版本 ⇒ 此时全部活跃 worker 都已具备自愈能力）满足**且**该条件持续成立后才真正改列类型。
- **判据**：① **schema 变更的爆炸半径要按「活跃进程里已缓存的东西」计算，不是按「迁移脚本跑了多久」**：本例的失败窗口 = 连接池寿命（30 分钟），远长于迁移本身 ⇒ 评估任何类型/约束变更前，先问「谁已经把旧形状缓存住了、缓存多久」。② **兼容窗口的实现顺序是固定的**：先给旧版本装上自愈能力 → 再让迁移期不改变实际类型（只加可在旧版上成立的约束） → 最后等「全部活跃实例都带自愈」的版本门槛满足才真正变更。**顺序颠倒（先改类型再指望自愈）会正好落在没有自愈能力的一批实例上**。③ **版本门槛是延迟生效的开关而不是提示**：`MIN_VERSION_*` 判断的是「存量实例是否已具备承受该变更的能力」⇒ 凡不可逆的结构变更都应挂这样一个门槛，而不是假定滚动升级瞬间完成。④ **覆写迁移要保住文件名与校验和**：`OVERRIDDEN_MIGRATIONS` 只改实际执行的 SQL，文件与校验和不变 ⇒ 已执行过的库不会被认成「迁移不一致」；**改迁移文件本身会让历史库的校验失败**。⑤ **自愈的代价必须明码标价并优于原故障**：一次失败查询换掉 30 分钟不可用是可接受的取舍，但必须写清「每个进程仍会失败一次」⇒ 不要把自愈包装成零影响。
- 提升层：工作流（滚动升级与 schema 演进）/ 工具（连接池与 prepared statement 缓存）。触发词：cached plan must not change result type、列类型加宽、连接池寿命即失败窗口、before_acquire 退役连接、OVERRIDDEN_MIGRATIONS、迁移期只加约束、MIN_VERSION 门槛延迟生效、校验和不变。

## r560A · 「已发布」不等于「已生效」：发布写入被存储层约束静默拒绝时，指针先更新、数据后失败，结果是无限期继续服务旧版本（来源：api.github.com/repos/n8n-io/n8n/issues/40606，修复 PR #41007 `Accept trigger node ids longer than 36 characters on Postgres`；2026-10-14 r560A 一手 gh api 200 逐串命中 `varchar(36)` / `value too long for type character varying(36)` / `the editor shows the new version as active (activeVersionId is updated), but webhooks keep being served by the previously published version indefinitely` / `Nothing is surfaced in the UI`）
- **实证**：`workflow_publication_trigger_status."nodeId"` 是 `varchar(36)`，而 node id 在别处**没有任何 36 字符约束**——经 public API 或 source control 导入的工作流可带 37–54 字符的 node id（报告方有 14 条这样的活跃工作流）。发布时为该节点写触发状态，Postgres 以 `value too long for type character varying(36)` 拒绝写入；但编辑器侧 `activeVersionId` 已更新并把新版本显示为 active ⇒ **webhook 无限期地继续由上一个已发布版本服务**，UI 不报任何东西，只有服务器日志一行。
- **判据**：① **「已发布」与「已生效」是两个状态，必须分别可观测**：写入被存储层拒绝时，发布这个动作要整体失败并回退已推进的指针，绝不能「指针先走、数据后失败」。② **存储层约束（列宽/类型/取值域）是发布面的一部分**——凡 schema 有约束的字段，写入前要有与之一致的上游校验，否则约束只能在运行时以「静默拒绝」的形式出现。③ **跨面 id 的长度约束必须同源声明**：别处无约束、此处 `varchar(36)` 本身就是契约分裂，导入/API 通道绕过了编辑器侧的隐式限制。④ 长期后果是「服务旧版本」而不是「报错」⇒ 需要有对账手段（发布版本号 vs 实际服务版本号）才能发现，不能依赖用户察觉。
- 提升层：工作流（发布与生效对账）/ 工具（存储约束前移校验）。触发词：发布静默失败、仍服务旧版本、activeVersionId 已更新但不生效、varchar 列宽拒绝发布、已发布≠已生效、约束不同源、导入通道绕过编辑器限制。

## r561A · 第三方依赖的内置默认值会压过平台自己的可配置项：双重限流取交集时，不可配的那一层才是实际上限（来源：api.github.com/repos/n8n-io/n8n/issues/40539 `N8N_OAUTH_SERVER_*_RATE_LIMIT is capped by hardcoded MCP SDK rate limits`，2026-10-14 r561A 一手 gh api 200 逐串命中）
- **实证**：`oauth.controller.ts` 挂载 MCP SDK 的 handlers 时**没有传 `rateLimit` 选项**；只要该选项不是 `false`，SDK 就会自己加一层 `express-rate-limit`（按 IP、内存态、每个主实例各算一份：authorize 100/15min、token 50/15min、revoke 50/15min、register 20/1h）。n8n 同时把自有的可配 `ipRateLimit` 用在相同路由上 ⇒ **每个请求必须连过两道闸门**，SDK 的硬编码值成为 `N8N_OAUTH_SERVER_*_RATE_LIMIT` 的实际天花板，默认值下即已生效。
- **判据**：① **限流叠加取交集而不是取配置值**：引入依赖自带的限制等于新增一条独立阻塞来源，把自己那层调到很大不会有任何效果。② **依赖的「默认行为」必须显式关闭或显式确认**——不传参不等于不生效，常常等于启用其内置的保守默认。③ 升级依赖可能悄悄改配额：这类上限不在自己的配置文件里，只在被依赖方的源码里 ⇒ 依赖升级的验收清单要包含「被依赖方是否自带限额/超时/重试」。④ 内存态、按实例的计数意味着**实际阈值随副本数放大**，容量评估不能用单实例数值外推。⑤ 与既有「多标签叠加是交集」分工：那条管**自有配置的组合语义**，本条管**自有配置被依赖方默认值覆盖**——后者更隐蔽，因为配置项存在、可调、看起来生效。
- 提升层：工具（限流与容量）/ 工作流（依赖升级验收）。触发词：限流被 SDK 默认值压过、双重限流取交集、不传参即启用内置默认、依赖自带限额、按实例内存计数、调大配置无效。

## r561A · 「键不存在」与「键为空/为默认值」是两种状态，只支持后者的更新接口让精确还原不可能（来源：api.github.com/repos/n8n-io/n8n/issues/40549 `Workflow settings cannot unset callerIds after workflowsFromAList; exact restore is impossible`，2026-10-14 r561A 一手 gh api 200 逐串命中）
- **实证**：工作流临时改为 `callerPolicy = workflowsFromAList` + `callerIds = DISPOSABLE_CALLER_EXACT` 之后，没有任何受支持的设置更新路径能把原始配置还原到**`callerIds` 键完全不存在**的状态；还原 `callerPolicy = none` 能正确阻断子工作流调用（不是越权问题），但 `callerIds` 的旧值会残留 ⇒ 使用「变更前快照 + 变更后原始设置逐字节比对」的一方无法完成精确回滚。
- **判据**：① **可逆性必须到键级，不只是值级**：能改回语义等价的配置 ≠ 能还原到变更前的表示；凡以原始表示做对账/审计/漂移检测的系统，前者不合格。② **更新接口要同时支持 set / unset / reset-to-absent 三种意图**，只提供 set 的接口会把「删除一个键」变成不可能操作。③ **迁移与临时授权类变更要先落快照并验证可还原**，尤其是「临时放开再收回」这类操作——放开容易，收回留残值等于把一次性的授权固化进配置。④ 残留键位在语义上无害但在**合规与对账**上有害，验收标准要写明哪一类使用者会因此失败。
- 提升层：工作流（变更可逆与状态还原）/ 工具（配置接口完备性）。触发词：无法 unset、精确还原不可能、键缺失 vs 空值、配置漂移对账、临时授权收回留残值、快照回滚失败。

## r561A · 编译期常量的默认值无法演进：要能分批改版本，默认值必须先落成每条记录上的具名值（来源：api.github.com/repos/windmill-labs/windmill/pulls/11656 `record each instance's python version and start new ones on 3.13`，2026-10-14 r561A 一手 gh api 200 逐串命中）
- **实证**：Python 版本在实例未显式指定时走的是**编译期常量**——对每一个从未碰过「Instance Python Version」的实例都是同一个值，把它调高就会**一次性移动全部存量实例**，因此实际上永远不能调。修复：服务端在实例没有该值时写入一个具体值（刚建库写入 3.13，其他既有库冻结在 3.12）⇒ 存量继续跑 3.12，新建实例走 3.13，以后再推进只需改一个常量（`PyVAlias::NEW_INSTANCE`）。新实例选 3.13 而非更新版本有实证理由：3.15 对 100 个常用原生包中的 24 个缺 wheel，3.14 改变了既有脚本依赖的运行时行为。
- **判据**：① **「没配置」如果解析成一个共享常量，那个常量就成了全体绑定**：演进它等于一次性迁移，结果是事实上的冻结。② 要让默认值可演进，必须在首次可判定时把它**物化成记录上的具名值**（backfill），此后存量与新量的默认值才能分叉。③ **新建走新值、存量冻结在旧值**是唯一安全的默认演进形状；「统一升级」看似干净，实际是把风险集中到一次不可回滚的切换上。④ 版本选择要有**外部生态的实证依据**（wheel 覆盖率、运行时行为变更），而不是「越新越好」。⑤ 与既有「schema 兼容窗口 = 活跃进程缓存寿命」分工：那条管**类型变更的在线窗口**，本条管**默认值本身的演进路径**——两者都说明「隐式共享状态」是演进的主要障碍。
- 提升层：工作流（默认演进与 backfill）/ 工具（运行时版本治理）。触发词：编译期常量默认值、默认值无法演进、物化默认值、新建走新值存量冻结、wheel 覆盖率、PyVAlias::NEW_INSTANCE、一次性迁移风险。

## r561B · 关停没有排空期：应用一进关闭流程就对在途回调回裸 503，被依赖方会把这当成自己的故障（来源：api.github.com/repos/activepieces/activepieces/issues/16218 `[BUG] API shutdown refuses in-flight engine callbacks with a bare 503 (no drain)`，2026-10-14 r561B 一手 gh api 200 逐串命中）
- **实证**：`SIGTERM/SIGINT → stop()` 期间，`app.close()` 进行中 Fastify 的 `kState.closing === true` 会对**所有**请求返回固定的 80 字节体 `{"error":"Service Unavailable","message":"Service Unavailable","statusCode":503}`——没有 `Retry-After`、没有 drain 期、没有区分在途与新请求。凡使用 `context.server.apiUrl` 回连本服务 API 的 piece（Tables 的 `convertTableExternalIdToId`、Store、Call Flow、Human Input…）都会在每次重启时失败，run 终态 FAILED，UI 把责任指向 piece 本身（0.91.1 自托管 K8s，Pylon 6209）。
- **判据**：① **关闭是一个有中间态的过程，不是一个瞬间**：`closing` 期间仍要能完成已经收下的请求，尤其是来自自身执行体的回调；一口回绝会把「平台在重启」伪装成「用户的 piece 坏了」。② **关停响应必须可区分**：给 `Retry-After`、给明确错误码/语义，让调用方知道可重试而不是判为永久失败；裸 503 是最容易被误读的形态。③ **排空顺序要显式定义**：先摘流量（ readiness false / 从 LB 摘除）→ 等待在途完成或超时 → 再 `close()`；滚动重启下这一步决定每次发布是否产生一批假失败。④ **诊断信息要指向真正的责任方**：错误里不带「本服务正在关闭」的事实，排障时间就浪费在被误指的组件上。⑤ 与既有「周期性回收须豁免在途」（r560C，langflow #15712）分工：那条管**运行期回收任务**的在途豁免，本条管**进程级关停**的排空期与响应语义——同一原则的两个层次。
- 提升层：工具（服务生命周期与优雅关停）/ 工作流（滚动发布与重启安全）。触发词：裸 503、no drain、kState.closing、SIGTERM 打在途回调、Retry-After、摘流量再 close、重启产生假失败、piece 被误指。

## r562A · 锁必须与它协调的操作同源定义——key 与超时从被协调方导出并共用，各写一份常量就等于给「锁形同虚设」留缝（来源：api.github.com/repos/activepieces/activepieces/issues/16469，2026-10-14 r562A 一手 gh api 200 逐串命中 `rollback coordination lock` / `backgroundMigrationLockKey(name)` / `BACKGROUND_MIGRATION_LOCK_TIMEOUT_SECONDS` / `distributedLock.runExclusive`）
- **实证**：阻塞迁移的 `down()` 若触碰后台迁移正在处理的表/索引/列，会与另一 pod 上仍在运行的 runner 并发执行冲突 DDL（滚动回滚场景下：老版本 pod 还在消费 BullMQ，新版本 pod 已在跑 `down()`）。runner 持有按迁移名键控的 Redis 分布式锁，但 `rollback-migrations.ts` **无法与之协调**。以 #14888 的 `ReshapeFlowRunListIndexesForBarrierChildren` 为例，三种后果：reshape 在 `down()` 删掉 `idx_new_1` 之后刚把它建完 → **幽灵索引**；`down()` 恢复 `idx_old_1` 后 reshape 又把它删掉 → **缺失索引**；reshape 仍在引用某列构建索引时该列被 drop → 一侧报错。修法不是"提醒调用方小心"，而是**把 runner 的锁暴露为共享原语**：`backgroundMigrationLockKey(name)` 与 `BACKGROUND_MIGRATION_LOCK_TIMEOUT_SECONDS` 提升为 runner 上的导出常量（runner 自身也用这两个常量，key 与 timeout 无法漂移），再提供 `migrationHelpers.withBackgroundMigrationLock({ log, migration, fn })` 包住 `distributedLock.runExclusive`，用同名 key 与 240s 超时；该迁移在途则等 `runOne` 返回后再执行 `fn`，空闲则立即获取。
- **判据**：① **锁的定义必须与被锁的操作同源**：key 与 timeout 由被协调方导出、双方引用同一常量；"两边各写一份看起来一样的字符串"是最典型的伪锁——一旦某侧改动，锁的就是另一把锁，且没有任何报错。② **异步后台任务与同步 schema 回滚是同一资源的两个写者**，滚动发布/回滚期间必然共存 ⇒ 迁移框架必须提供"等待在途后台任务"的原语，只给"启动 + 状态查询"是不够的。③ **并发 DDL 的失败形态是静默的结构损坏**：幽灵索引/缺失索引都不抛错，只是索引集与代码假设不一致，直到某次查询计划劣化或被下一个迁移撞上才暴露 ⇒ 迁移验收要核对索引与列的**最终集合**，而不是只看迁移有没有报错。④ **修复要落在共享契约而非调用纪律**：把 key/timeout 提升为导出常量，让"用错锁"在引用层面不可表达；靠文档要求调用方自己拼 key 必然漂移。⑤ 与既有「schema 兼容窗口 = 活跃进程缓存寿命 / 迁移期只加 CHECK / MIN_VERSION 门槛」（rm 1.136，windmill #11737）分工：那条管**运行期 schema 兼容窗口**，本条管**迁移执行期的互斥**——发布安全的两个不同阶段，前者是"新旧共存时谁读谁写合法"，后者是"同一时刻只能有一个写者在改结构"。
- 提升层：工具（迁移与分布式锁原语）/ 工作流（滚动发布与回滚安全）。触发词：rollback coordination lock、backgroundMigrationLockKey、runExclusive 超时常量、幽灵索引、缺失索引、并发 DDL、锁 key 漂移、等待在途后台迁移。
## r562A · 协议演进的兼容单位是「首包字节」——新增可选参数必须让缺省场景保持与原请求完全一致，且分页终止条件不能只信任对端（来源：api.github.com/repos/langgenius/dify/issues/43867，2026-10-14 r562A 一手 gh api 200 逐串命中 `follow pagination in MCP tools/list` / `nextCursor` / `request params stay off the wire entirely when no cursor is passed` / `stop if the server echoes back a cursor we already saw`）
- **实证**：`MCPClient.list_tools()` 只发一次 `tools/list` 请求并返回第一页，后续页的工具被**静默丢弃**（#43841）。修法：ClientSession 的四个 `list_*` 方法接受可选 cursor，且**无 cursor 时请求参数完全不上线**，使已存在的服务端看到的首页请求与此前**逐字节相同**；`MCPClient.list_tools()` 跟随 `nextCursor` 到耗尽；再加一道"重复 cursor 保护"——若服务端回吐已见过的 cursor 就停止，否则会永久自旋（作者自陈该保护并非确定项，替代方案是信任服务端直到 `nextCursor` 为 null，但一个坏服务端就会挂住每一次工具同步）。
- **判据**：① **向后兼容的度量单位是线上的首包字节，不是字段名的语义**：新增可选参数时，"不传"分支必须产出与原请求完全一致的请求体（缺省参数不上线）；只在代码里"默认 None"但序列化时仍带 `params: {}` 或 `cursor: null`，对严格服务端就是行为变更。② **对端驱动的循环必须自带终止保护**：分页/流式这类由对端告知"还有下一页"的协议，要在客户端维护已见游标集合；"信任对端直到它说停"与"被一个坏对端挂死"之间要显式选边并把理由写进代码注释（本例选择了可用性优先）。③ **截断型缺陷的后果是能力静默缺失**：少拉一页等于工具集不全，而上层无法区分"工具不存在"与"工具没被拉到" ⇒ 列举类接口应返回"拉取了 N 页 / 游标是否耗尽"的可观测信息。④ 与既有「枚举面静默截断的代价是动作重复」（av 2.268，activepieces #16327）分工：那条管**枚举动作**的翻页终止与 upsert 幂等，本条管**协议层**分页语义与演进时的字节级兼容约束——同一失效模式的两个层次。
- 提升层：工具（协议客户端与分页语义）/ 工作流（接口演进的兼容性验收）。触发词：nextCursor、缺省参数不上线、首包字节兼容、重复 cursor 保护、trust the server 取舍、分页截断丢工具、list_tools 只取首页。

## r562C · 对比型校验必须跑在生产那条完整路径上——只跑一半迁移的校验环境，会把正确实现判成「schema 漂移」（来源：api.github.com/repos/activepieces/activepieces/pulls/16439，2026-10-14 r562C 一手 gh api 200 逐串命中 `build the background track before the schema drift check` / `runs only getMigrations()` / `20 spurious CREATE/DROP INDEX statements` / `a crashed migration was reported as schema drift`）
- **实证**：一旦某个后台迁移会构建实体声明的索引，`check-migrations` 就必然失败，这直接阻塞了把 #14888 的 `flow_run` 索引 reshape 移出启动路径的首次真实使用。原因：校验脚本用 `typeorm migration:run` 建库，而它**只跑 `getMigrations()`（阻塞迁移）**；生产路径是 `runMigrationsWithCatchup` **再跑全部后台迁移**；漂移检查于是拿"仅含阻塞迁移的 schema"去比实体，把后台迁移建的每一个索引都报成缺失——在新 `HOME`（CI 不缓存 `~/.activepieces`）上复现：拆分后的 #14888 报出 **20 条虚假的 CREATE/DROP INDEX**，未拆分的同一 commit 通过。修法：新增 `src/migrate.ts`（仿 `src/rollback.ts`）依次跑 `runMigrationsWithCatchup` → `backgroundMigrationRunner.run` → `destroy()`，且与启动路径**共用同一个 `distributedLock`**，使 CLI 拿到真实 runner（真实的 `background_migrations` 行、受保护的阻塞迁移照启动时那样 catch up）；并以 `process.exit` 收尾——因为内存 Redis 的锁会启动 `redis-memory-server`，其连接让事件循环在迁移结束后仍存活，不显式退出则 `main()` 已 resolve 而该步骤永不结束（其 killer 进程会在父进程消失后停掉 `redis-server`）。同时 `check-migrations` 改为运行 `migrate.ts` 且输出可见，**只有漂移这一步打印 "Schema changes detected"**——在此之前，一次迁移崩溃会被报成 schema 漂移；`db-migration` 也先跑 `migrate.ts`，使生成的迁移与**完整 schema** 对比，不会重建后台迁移已建的索引。
- **判据**：① **校验工具必须走与生产完全一致的执行路径**：只跑一半迁移的校验环境，其"漂移"结论是环境伪影（20 条虚假语句）⇒ 凡对比型校验（schema drift、golden file、契约对照），先问"被对比的两侧在这个环境里是否都被完整生成过"。② **后台/异步产物的结构必须在校验环境中被真实产出**，否则基线天然缺一块，正确实现被判为漂移 ⇒ 引入后台迁移就等于给所有 schema 校验工具加一条"必须先跑完后台轨道"的前置。③ **崩溃与漂移必须是两类出口**：迁移一崩就报成漂移，会把人引向改 schema 而不是修崩溃 ⇒ 校验流水线要把"前置步骤失败"与"对比结果不一致"分开成两个错误类别与两条提示。④ **脚本化入口要显式管理进程生命周期**：锁/连接/内存服务会持有事件循环，脚本必须以显式退出收尾**并把理由写进注释**（本例交代了 redis-memory-server 的行为与其 killer 的善后）。⑤ 与既有「锁必须与它协调的操作同源」（rm 1.140.0，ap #16469）同源于同一批 PR：那条管**运行期互斥**，本条管**校验期路径一致**——同一个后台迁移机制引入的两类风险，缺一都会在 CI 或回滚时以假故障形态出现。
- 提升层：工具（迁移与 schema 校验流水线）/ 工作流（CI 与生产路径一致性）。触发词：check-migrations、只跑 getMigrations、虚假 CREATE/DROP INDEX、崩溃被报成漂移、先建后台轨道、显式 process.exit、redis-memory-server 持有事件循环。

## r563A · 管理型 API 的四条契约决策：一路由一读模型、敏感字段用「置空值」三态、破坏性解绑须显式开关、许可只 gate 写（来源：api.github.com/repos/n8n-io/n8n/pulls/40975，2026-10-14 r563A 一手 gh api 200 逐串命中 `GET / returns a summary (id, name, capabilities, surfaces) for every caller. GET /:id returns the full row and needs trustedSource:read` / `one read model per route, no per-caller branching in the controller` / `replaces config.authentication.client.clientSecret with the credential blanking value. A PATCH that sends the blanking value keeps the stored secret. Another value replaces it. An absent key clears it` / `PATCH drops bindings only when the body sets clearBindings: true` / `The license gates create and update only, so an instance that loses its license can still list, read, delete and re-check`；r563A 落地）
- **实证**：n8n 为「可信来源」（接受其令牌的外部身份提供方）加管理 API。六条路由里，列表对所有人返回摘要、详情需 read 权限；详情把 clientSecret 换成凭据置空值，PATCH 发置空值＝保留原密钥、发其他值＝替换、键缺省＝清除；PATCH 只在 `clearBindings: true` 时解绑，仅改 issuer 保留绑定；license 只 gate create/update，丢许可仍能 list/read/delete/check；写操作发 `trusted-source-created|updated|deleted` 审计事件并由日志流中继为 `n8n.audit.trusted-source.*`。
- **判据**：① **同一资源的不同读面拆成不同路由**，不在 handler 里按角色分支——分支会把权限矩阵埋进控制流，改权限就要改控制流。② **敏感字段的编辑契约必须三态**（置空＝不改 / 新值＝替换 / 缺省＝清除）：两态无法表达「不改」，而「不改」是编辑表单的默认情形。③ **破坏性副作用必须由独立显式字段触发**，不能挂在普通字段编辑上——改 issuer 时隐式解绑会在「修一个错别字」时摧毁全部用户链接。④ **许可降级只收回写能力，读与删除必须保留**，否则丢许可的实例既不能自证现状也不能自清。⑤ 写操作与审计事件同发并进入统一中继，审计不是事后补的旁路。
- 提升层：工具（管理 API 契约设计）/ 工作流（许可降级与审计）。触发词：trustedSource、clearBindings、credential blanking value、一路由一读模型、license 只 gate 写、issuer 变更保留绑定、n8n.audit.trusted-source。

## r563A · 「初始化默认状态」必须用追加语义实现，不能用整体替换：锁定对象下替换必然 409，重试只是放大延迟（来源：api.github.com/repos/langgenius/dify/pulls/43086，2026-10-14 r563A 一手 gh api 200 逐串命中 `HTTP 409 Conflict / code = 409 / reason = RBAC_ACCESS_POLICY_BINDING_LOCKED / rbac access policy binding is locked and cannot be modified` / `The task retries and eventually fails even though the workspace member initialization itself only needs to add the default member bindings` / `The task already uses the existing batch append whitelist operation when synchronizing a newly joined workspace member`；r563A 落地）
- **实证**：启用 Enterprise RBAC 后默认访问策略绑定是 locked bindings。创建 app/dataset/agent 会触发异步 `app_rbac` 初始化器，它对工作区成员批调用「替换用户访问策略」接口 ⇒ 该接口要改被锁定的默认绑定 ⇒ 409 `RBAC_ACCESS_POLICY_BINDING_LOCKED`；任务重试、最终失败，而初始化本身只需要追加默认成员绑定。同一任务在「同步新加入成员」时早已使用 batch append 白名单操作。修法：资源创建初始化复用同一 append 操作，显式用户策略替换 API 保持不变；不需要数据库迁移、队列改造或环境变量。
- **判据**：① **幂等初始化的写操作只能是增量的**：整体 replace 会碰到不可变/锁定对象并失败；选错动词（replace vs append）会让重试永不收敛。② **判据是「重试会不会改变结果」**：锁定对象导致的失败是确定性的，重试只增加延迟与噪音。③ **同一系统内已存在的正确操作应当复用**：同步新成员用的是 append，资源创建初始化就该用同一个，而不是新建一个替换调用。④ 修复面要窄：显式用户策略替换 API 保持不变，不因初始化改掉管理面语义。
- 提升层：工具（初始化与后台任务写操作选型）/ 工作流（重试收敛性判定）。触发词：app_rbac initializer、RBAC_ACCESS_POLICY_BINDING_LOCKED、replace vs append、locked binding 409、batch append whitelist、重试不改变结果、初始化幂等。

## r563A · 编码/加密格式切换时，「体积开销预算」必须按所有支持格式的最大值取，否则上限判定在更胖的格式下误伤（来源：api.github.com/repos/windmill-labs/windmill/pulls/11734，2026-10-14 r563A 一手 gh api 200 逐串命中 `encrypt ai session backups with aes-256-gcm` / `CipherFormat::current() is V2` / `PREVIOUS_RELEASE_ROLLOUT_UPTIME` / `CIPHER_PADDING goes from 16 to MAX_BYTES_OVERHEAD` / `Without this, a head at its cap and a multi-part push's token would read back as "grown" under GCM, and the second part of every multi-part push would be refused` / `Reads accept either format, so existing CBC objects keep restoring and are not rewritten`；r563A 落地）
- **实证**：AI 会话备份从 AES-256-CBC（`magic_crypt`）切到 AES-256-GCM（`wmA2`）。新对象只在两个条件同时成立时写 GCM：`CipherFormat::current()` 为 V2（所有 worker ≥1.832），且本服务 uptime ≥ `PREVIOUS_RELEASE_ROLLOUT_UPTIME`（30 分钟，滚动升级中旧版本副本仍在服务）。读侧 `decrypt_bytes` 先试 GCM 再回落 CBC，已有 CBC 对象不重写、下次浏览器推送该分片时自然迁移。**关键净新点**：`CIPHER_PADDING` 从 16 改为 `MAX_BYTES_OVERHEAD`（48）——GCM 在块填充之外还要加 magic/nonce/tag；不改则在「头部正好到上限」时，多段推送的第二段会被读回判定为「变长」而拒。
- **判据**：① **任何按密文长度做的上限判定，其开销预算必须取所有支持格式的最大值**：换到更胖的格式会把原本合法的数据判成越界，且只在边界值上出现。② **格式切换要「版本门 + 滚动升级窗口门」两道**，读侧必须同时接受两种格式，否则升级窗口内必然读到不能解的对象。③ **迁移不做原地重写**，靠下次写入自然升级，避免一次性全量改写带来的窗口与回滚成本。④ **误伤的表现是「第二段被拒」而不是「整体失败」**：分段协议的下限/上限判定要按段分别验证。
- 提升层：工具（加密格式与存储开销预算）/ 工作流（滚动升级兼容）。触发词：aes-256-gcm、MAX_BYTES_OVERHEAD、CIPHER_PADDING、CBC fallback、PREVIOUS_RELEASE_ROLLOUT_UPTIME、不重写旧对象、多段推送第二段被拒、密文上限误伤。

## r563A · 发布标签必须能被机器区分「稳定 / 预发布」：semver 不带通道信息，自动升级工具无法只取稳定版（来源：api.github.com/repos/n8n-io/n8n/issues/41000 与 40998，2026-10-14 r563A 一手 gh api 200 逐串命中 `a semver tag gives no info whether this is a stable or a beta version` / `That makes it impossible for automated tools like renovate to only pick stable versions` / `add stable suffxied docker tags`；r563A 落地）
- **实证**：n8n 的容器标签只有 semver，无法区分 stable 与 beta/prerelease，依赖自动升级的工具（renovate）因此无法只挑稳定版本。后续 PR 40998 的做法是**增加带 stable 后缀的镜像标签**（双标签），而不是改 semver 语义。
- **判据**：① **发布产物的通道可区分性是给机器用的**：消费方是自动升级工具，人眼可读的 release note 不能替代可判别的标签。② **修法是加标签而不是改语义**：另发一套「稳定」后缀标签，与完整 semver 标签并存，历史消费方不受影响。③ **依赖自动升级的下游应被当作发布契约的一方**：发布设计要给出「只取稳定」的可判定条件。④ 同理适用于技能/插件市场：版本号必须能被机器判断稳定通道，否则自动更新只能全量跟随。
- 提升层：工作流（发布通道与依赖自动升级）/ 可复用 Skill（技能市场的版本通道）。触发词：stable vs beta tag、renovate 只取稳定、stable 后缀镜像、semver 无通道信息、双标签并存。

## r563C · 配额/限流的计数键要在认证边界就确定并挂在身份对象上，且键必须在凭证轮换后保持稳定（来源：api.github.com/repos/n8n-io/n8n/pulls/40986，2026-10-14 r563C 一手 gh api 200 逐串命中 `ApiKeyAuthStrategy now sets apiKeyId on the TokenGrant` / `The rate limiter needs a stable counter key for each API key` / `The strategy already loads the key record but did not pass its ID on` / `The ID stays the same when a key is rotated, so rotation does not reset a budget` / `Session-cookie and scoped-JWT grants do not set it`；r563C 落地）
- **实证**：为 Public API 做「按 API key 计数」的限流器，第一步是把身份键固定下来：`ApiKeyAuthStrategy` 在 `TokenGrant` 上写入 `apiKeyId`，下游从 `req.tokenGrant` 读取；session-cookie 与 scoped-JWT 两种授予不设该字段。三条理由：限流器需要稳定计数键；认证策略本来就加载了 key 记录只是没往下传；**key 轮换时 ID 不变，所以轮换不会重置预算**。
- **判据**：① **限流/配额的计数键要在认证边界确定并随身份对象传递**，不要在下游重新推断——推断会随调用路径变化。② **键必须在凭证轮换后保持稳定**：若用「密钥材料本身」或会随轮换变化的值做键，轮换等于重置预算，构成绕过口。③ **不同授予类型要显式声明是否提供该键**：不设即表示不适用，而不是「未知」，下游不得拿默认值兜底。④ 这条与「授权判定缓存的键必须覆盖决定答案的全部输入」（r557A）互补：那条规定键的**维度完备性**，本条规定键的**生命周期稳定性**。
- 提升层：工具（限流与配额）/ 工作流（凭证轮换与预算连续性）。触发词：apiKeyId、TokenGrant 携带计数键、轮换不重置预算、stable counter key、session-cookie 不设该键。

## r563C · 标识符一旦发布就是契约：改名要枚举全部受影响面，破坏说明要写清「谁要做什么」（来源：api.github.com/repos/windmill-labs/windmill/pulls/11743，2026-10-14 r563C 一手 gh api 200 逐串命中 `Renames the Outlook OAuth provider added in #11694 (released in v1.831.0) from outlook to ms_outlook` / `so Microsoft 365 products all follow the ms_<product> naming (snake_case, one underscore per word boundary)` / `backend/oauth_connect.json: key outlook -> ms_outlook` / `frontend/src/lib/components/icons/index.ts: icon map key outlook -> ms_outlook` / `an admin who set up outlook OAuth in instance settings on v1.831+ has to reconfigure it as ms_outlook (redirect URI becomes <instance>/oauth/callback/ms_outlook), and resources created with the outlook type need to be recreated`；r563C 落地）
- **实证**：Outlook OAuth provider 在 v1.831.0 发布一天后被重命名为 `ms_outlook`（统一 `ms_<product>` snake_case）。受影响面逐项列出：后端 `oauth_connect.json` 的键、前端图标映射的键、回调 URI（`<instance>/oauth/callback/ms_outlook`）、以及**已用 `outlook` 类型创建的资源**（必须重建）。校验手段：`validate-oauth-connect.ts --integration ms_outlook` 静态检查通过。
- **判据**：① **标识符一旦进入发布就是对外契约**：改名成本 = 发布后时长 × 已被配置/引用的数量，超过极短窗口就必须提供别名或迁移路径，不能只说 breaking。② **改名必须枚举全部受影响面**：配置键、前端映射、URI 路径、已持久化数据的类型字段——漏一个就留下「半迁移」状态，且这种状态不会报错。③ **破坏说明要写成动作清单**（管理员重新配置 + 资源重建），而不是一句「breaking change」。④ **命名规范应在首次引入时就确定**：事后统一命名要付真实迁移成本。⑤ 静态校验脚本是改名类改动的必备验收项。
- 提升层：工作流（发布契约与破坏性变更说明）/ 工具（配置与资源迁移）。触发词：ms_outlook、provider 重命名、回调 URI 变化、已创建资源需重建、breaking 说明写动作清单、命名规范事后统一。

## r563C · 部署产物要声明「运行所需的前置条件」，让目标环境在写入前就能拒绝；解析顺序必须与运行时一致（来源：api.github.com/repos/langflow-ai/langflow/pulls/15668，2026-10-14 r563C 一手 gh api 200 逐串命中 `declare what their flows' MCP servers need where they are deployed, so a deploy target can refuse a project whose tool calls would fail instead of discovering it on the agent's first attempt` / `A server outside the installation needs a credential only whoever runs that environment can supply` / `One of our own projects needs to already be deployed there, and its connection is rebuilt against the target rather than copied` / `schema_version is 6 only when one of them is non-empty, so a project with no MCP servers packages byte-identically to before` / `The URL match is anchored to the whole path, so https://elsewhere.example/?next=/api/v1/mcp/project/<uuid>/x names no project` / `A server is resolved by name against the owner's mcp_server rows before it is classified, matching the precedence resolve_mcp_config applies at run time`；r563C 落地）
- **实证**：部署产物（manifest 与 deployment snapshot，顶层 + 每 flow）新增 `required_mcp_variables` 与 `required_mcp_projects`，声明其流里的 MCP server 需要什么，部署目标可在**写入前**拒绝一个「工具调用必然失败」的项目。两类需求分开建模：安装之外的 server 需要只有该环境运行者能提供的凭据；自家项目则需要已在目标处部署，且连接按目标重建而非复制。三条关键约束：`schema_version` **仅当声明非空**才升到 6（无 MCP server 的项目打包字节级不变）；URL 匹配**锚定整条 path**（query 里的伪装路径不指名任何项目）；server **按名字先对 owner 的 `mcp_server` 行解析再分类**，与运行时 `resolve_mcp_config` 的优先级一致——否则会照过期内联配置去供给项目，而流实际调用的是 row 指名的那个。
- **判据**：① **把「这里跑不起来」前移到写入前**：部署前声明前置条件，胜过运行时第一次调用才失败。② **不同类的需求要分开建模**（凭据 vs 已部署项目），因为它们的修法与责任方不同。③ **声明为空时产物必须字节级不变**（schema_version 条件升版），否则每次打包都产生无意义 diff 与假变更。④ **解析顺序必须与运行时一致**，否则部署期与运行期会供给不同目标（双解析分叉），且只在「行配置改过、内联配置留着」时出现。⑤ **URL 匹配要锚定整条路径**：只匹配子串会让 query 参数里的伪装路径通过校验。
- 提升层：工具（部署前置条件声明）/ 工作流（部署期验收与 schema 演进）。触发词：required_mcp_variables、required_mcp_projects、schema_version 条件升版、字节级不变、URL 锚定整条 path、解析优先级与运行时一致、部署前拒绝而非运行时失败。

## r563C · 自动初始化要提供「跳过」开关，且回归测试要用「拒绝创建」的替身验证默认路径没被改坏（来源：api.github.com/repos/n8n-io/n8n/pulls/40437，2026-10-14 r563C 一手 gh api 200 逐串命中 `Add a Skip Table Initialization option to the Postgres PGVector Store node for insert, load, and retrieve modes` / `skips extension and table creation when the database is already set up. Keep initialization enabled by default` / `Add regression tests for insert and retrieve with a mock database that rejects extension creation` / `Confirm that the default behavior still creates the extension and table` / `Use a database role that can read and write the table but cannot create extensions`；r563C 落地）
- **实证**：PGVector Store 节点新增 **Skip Table Initialization** 选项（insert/load/retrieve 三种模式），传给 `PGVectorStore` 以在数据库已建好时跳过 extension 与 table 创建；**默认仍初始化**。动机用例：数据库角色能读写表但**不能创建 extension**（基础设施由 DBA 预置、运行账号权限最小化）。回归测试用一个「拒绝创建 extension」的 mock 数据库覆盖 insert 与 retrieve，并**另外确认默认行为仍会创建 extension 与表**。
- **判据**：① **自动初始化要可跳过**：基础设施由外部预置、运行账号权限最小化是常态，硬编码初始化会让这类环境完全不可用。② **默认值保持不变**：跳过是显式选择，不能因为加了开关就翻转默认语义。③ **回归测试必须两条路径都测**：只测「跳过生效」会漏掉默认路径被改坏；正确做法是构造一个**拒绝执行初始化**的替身，验证跳过路径可用，同时验证默认路径仍真的去初始化。④ 这类开关的验收点是「权限不足的账号也能跑通功能」，而不是「开关能打开」。
- 提升层：工具（集成节点的初始化策略）/ 工作流（最小权限环境的可用性）。触发词：Skip Table Initialization、不能创建 extension 的角色、默认仍初始化、拒绝创建的 mock 验默认路径、基础设施外部预置。

## r564A · 默认载体决定跨重启语义；存在性检查要走对象的同一套访问路径；复用判据要比"当前实际"而不是比"目标"（来源：api.github.com/repos/PrefectHQ/prefect/issues/23389、/23382、/23381 与 repos/zenml-io/zenml/issues/5347，2026-10-14 r564A 一手 gh api 200 逐串命中 `The default lease storage is process memory, but `active_slots` is a database column. After a restart the lease is gone and the count stays.` / `Every deploy of a single-process server is a restart, so each deploy removes whatever capacity is held at that moment.` / `git rev-parse` echoes the input, so the check was always true and `pull_code` returned before fetching. Because the default destination does not include the commit, a deployment updated to a new `commit_sha` kept running the old code` / `the list branch of `apply_values` always dropped items that resolved to `NotSet`, regardless of `remove_notset`` / `For remote artifact stores (e.g. S3, GCS, Azure), the URI scheme causes `os.path.exists` to always evaluate to `False`, returning `"unknown"`` / `legitimate cross-version safety checks fail remotely`）
- **判据**：① **默认载体本身就是语义声明**：租约默认存进程内存，而 `active_slots` 是数据库列 ⇒ 重启后租约没了、计数还在，回收器无东西可过期、持有者自己的 `decrement-with-lease` 找不到租约回 204 什么也不释放，容量永久占满且没有任何日志行。**凡"承诺 + 计数"分置两处的机制，默认载体必须选与计数同寿命的那个**；内存态默认把"每次部署"变成"每次丢容量"（单进程服务的每次部署就是一次重启）。② **存在性检查必须走与对象同一套访问路径**：`os.path.exists` 遇到 `s3://` / `gs://` 恒假 ⇒ 记录的 Python 版本一律变 `"unknown"`，于是远程加载恒报"假版本不匹配"警告，真正该生效的跨版本安全检查在远程全部失效。**本地文件系统 API 不能直接用在远端 URI 上**——它不会报错，只会稳定地返回"不存在"。③ **"已存在"不等于"已是目标版本"**：`git rev-parse <commit_sha>` 对完整 40 字符 SHA 回显输入，比较恒真，`pull_code` 直接返回 ⇒ 持久化工作目录里，部署更新到新 `commit_sha` 却一直跑旧代码。**复用判据必须比较"当前实际状态"与"目标"（解析 `HEAD` 与 `<sha>^{commit}` 再比），而不是比较"目标"与"目标"**；自证恒真的检查是最危险的一类，且它同时解释了另一半症状——缩写 SHA 因为恒不相等而每次重 fetch，`git fetch origin <short-sha>` 又必然失败，于是删掉整个 checkout 重新 clone。④ **同一开关在不同容器类型上的行为必须一致**：`apply_values` 的 dict 分支在 `remove_notset=False` 时保留未解析值，list 分支无条件丢弃 ⇒ 只含步骤输出占位符的列表项在它依赖的步骤跑之前就被删掉（部署 inspect 出 `tags: ['prod']` 而 `description` 正常解析成 `commit abc123`）。**"标量正常、列表丢项"这类部分成功最难查**，因为它看起来像配置写错了。
- 提升层：可复用 Skill（发布/部署面的默认值与复用判据）/ 工作流（升级与回滚）。触发词：默认租约存储、重启丢租约、active_slots 不释放、每次部署丢容量、os.path.exists 对远端恒假、python_version.txt、unknown 版本、假版本不匹配、rev-parse 回显输入、自证恒真、复用判据比当前态、apply_values list 丢项、部分成功最难查。

## r564B · 特性生命周期是不对称的；缓存要存原始输入而不是派生状态（来源：export.arxiv.org/api/query 2026-10-14 r564B 一手 https 实拉，逐串命中 arXiv 2610.13806《FORTE》`adding new features must produce gains on some metric, while feature removal must not regress any metric` / `a feature can fail to be removed if it interacts with other features, its importance changes daily, it cannot be evaluated before production models change or data drift occurs, it is in contention for A/B test space with other launches, it causes regressions in an online A/B test, or it is consumed by multiple models that need to coordinate its deprecation` / `Lineage tracing identifies all downstream consumer models to realize the full savings of removing a feature`；arXiv 2610.13778《ReplaySSM: Cache SSM Inputs, Not State》`unrolls the recurrence to represent the state as a checkpoint and a buffer of recent SSM inputs` / `Keeping recent inputs also makes speculative rollback a buffer-pointer operation and enables output-only verification without materializing intermediate states` / `a low-precision checkpoint to serve output computation on most steps while a higher-precision checkpoint serves recurrent updates, so rounding error in the low-precision copy never enters later updates`）
- **判据**：① **加入与移除的判据必须不对称**：新增只要在某个指标上有增益，移除则要求**任何指标都不回退** ⇒ 用同一个门槛管两个方向，结果必然是只增不减。② **「能移除」的前置是消费方血缘**：被多个模型消费的特性，其下线需要这些模型协同；**没有血缘追踪就无法兑现移除的全部收益**，而且会在"以为没人用"的时候删掉在用项（与 rm「卸载要分级」「差分预览」互补）。③ **重要性是时变量，评估必须周期化**：原文列举"重要性每天变、在生产模型变更或数据漂移前无法评估、与其他上线争抢 A/B 位" ⇒ **一次性评估不足以支撑下线决策**，需要可日频、低开销的评估实现。④ **交互要靠分组消融（grouped ablation）而不是逐个测**：特性间的相互作用让"单独去掉 A 无回退"不能推出"去掉 {A,B,C} 也无回退" ⇒ 候选集要按低秩分组构造，离线结果要对在线 A/B 有预测力才放行。⑤ **缓存层要选原始输入而不是派生状态**：把循环展开成「checkpoint + 近期输入缓冲」，于是**回滚退化成一次指针操作**、可以只验输出而不物化中间状态。判据：**凡"状态 = 历史输入的派生"的结构，缓存输入比缓存状态更可回滚、更省 I/O**。⑥ **降级副本不得回流进权威状态**：低精度 checkpoint 只服务输出计算、高精度 checkpoint 服务循环更新，**于是低精度副本的舍入误差永远不会进入后续更新** ⇒ 性能优化引入的近似只能落在"用完即弃"的面上，绝不能写回权威状态（与 rm「崩溃≠漂移」「迁移期只加 CHECK」同族，本条管精度/近似面）。
- 提升层：工作流（特性生命周期治理）/ 工具（缓存与回滚设计）。触发词：特性加入与移除不对称、feature deprecation、消费方血缘、分组消融、日频评估、缓存输入而非状态、回滚是指针操作、低精度副本不回流、输出计算与循环更新分离。

## r564C · 发布动作不得隐式重解析依赖锁；清理要按「先叶子后父」且失败要留下可重试的锚点（来源：api.github.com/repos/windmill-labs/windmill/pulls/11739 与 repos/n8n-io/n8n/pulls/40995，2026-10-14 r564C 一手 gh api 200 逐串命中 `change-versions.yml` ran `cargo generate-lockfile` after bumping the version, which re-resolves the whole lockfile. Each release therefore also shipped about 100 semver-compatible dependency upgrades that nobody reviewed.` / `Release 1.831.0, for example, moved `cc` from 1.6 to 1.8 and `aws-lc-rs` from 1.18.1 to 1.18.2.` / `the restored rust-cache was useless. The run compiled 745 crates instead of the usual ~95, the compile took 23 min, and the step timed out`；`Pruning an execution now deletes its binary files before it deletes the database row.` / `After an instance moves to Azure, prune removed the execution row and the Azure execution payload, but left the binary files. Azure had no directory delete, and the disk store was not called while the mode was Azure. A failed file delete now keeps the row so the next prune can retry it.`）
- **判据**：① **"改版本号"这种最无害的发布动作，可能夹带一百个没人审过的依赖升级**：release 工作流在 bump 之后跑 `cargo generate-lockfile`，等于全量重解析 ⇒ 每次发版顺带发布约 100 个 semver 兼容升级。判据：**发布提交必须在既有锁上工作，禁止重新解析**；把"升级依赖"与"发版本"合成一个提交，会让依赖变更既无评审也无回滚粒度。② **重解析的代价不止是安全/正确性，还有缓存与时间的确定性**：`cc` 从 1.6 到 1.8 就足以让 rust-cache 失效，编译从约 95 crate 涨到 745、耗时 23 分钟并撞上 30 分钟超时 ⇒ CI 起超时前先问"这轮是不是重解析了锁"，**超时的根因常常在依赖层不在测试层**。③ **时间预算要按最慢的 runner 留余量**：正常热缓存 22–28 分钟、而部分 runner 链接慢一倍 ⇒ 把超时贴着均值设，等于让机器差异变成随机红灯。④ **清理必须按「先叶子后父、先外部后记录」**：prune 先删执行行与 Azure payload，却留下二进制文件（Azure 无目录删除、且 mode=Azure 时不再调 disk store）⇒ 孤儿文件。**凡跨存储后端的删除，要为每个后端各写一条删除路径，并在模式切换时覆盖"旧模式的残留"**。⑤ **删除失败要留下可重试的锚点**：文件删除失败则保留数据库行，让下一轮 prune 可以再试 ⇒ 把"行已删"当成清理完成，会让残留永远无法被再次发现。**清理的可重入性比清理的原子性更实用**。
- 提升层：工作流（发布流水线与依赖治理）/ 工具（存储清理）。触发词：发布提交重解析锁、release 夹带依赖升级、generate-lockfile、rust-cache 失效、745 crates、先删叶子再删父、Azure 无目录删除、删除失败保留行、清理可重入。


## r565A · 发版完整性与产物身份五条（来源：GitHub issue 面八仓，2026-10-14 一手实拉）
- **实证**：① windmill #11669 两个 workspace 部署同一脚本共享一个 hash，workers 对两者跑同一个 workspace 的锁；② Flowise #6623 镜像 flowiseai/flowise:3.1.3 内含的 CLI 版本是 3.1.2；③ windmill #11309 官方 Docker 镜像内嵌 Go 工具链在应用版本之间不更新，累计 14 个以上 HIGH CVE（含符号链接穿越）；④ zenml #5174 数据库备份在写失败后可复用不完整制品；⑤ zenml #5215 请求 webhook 事件的幂等支持、activepieces #16422 Google Drive 触发器在重新发布时重置轮询 checkpoint（丢失 isRepublish 标志）。
- **判据**：① **身份键必须含作用域维度**：内容哈希相同不等于同一对象，租户/命名空间维度缺一就跨租户共用锁；发版与运行时一致性都要用带维度的身份键。② **发版完整性要断言每个自带版本的内嵌组件**：只断言主程序版本等于镜像 tag 是典型假通过。③ **运行时/工具链是发版检查单的一等条目**，跨版本不更新的运行时是静默的累积风险面。④ **产物可见性必须由提交标记控制**：先写临时位置 + 成功后才可见，失败件留可诊断但不参与复用；「复用先例存在」≠「先例完整」。⑤ **外部进度状态有两个丢失口**——入站事件重投递与流程复发布/重建；前者要幂等键，后者要保留游标标志位，两者同源于「进度不可被重建路径重置」。
- 提升层：工作流（发版与身份键）/ 工具（产物可见性）。
- 触发词：内容哈希缺租户维度、跨租户共用锁、发版内嵌组件不一致、镜像内工具链 CVE、写失败产物被复用、提交标记才可见、入站幂等键、复发布丢 checkpoint。


## r565B · 撤销的结果契约（来源：arXiv 2610.15991，2026-10-14 实拉）
- **实证**：「Revocation Is Not Complete at Receipt: An Executable Outcome Contract for Distributed Agent-Tool Gateways」——在分布式工具网关里，收到撤销请求并不构成撤销完成。
- **判据**：① **撤销要定义为可执行的结果契约**（可验证终态 + 传播完成判据），而非消息投递完成；② 传播窗口内被缓存的授权仍可放行，验收必须断言「窗口内调用被拒」；③ 窗口期内调用单独记档。
- 提升层：工具（授权网关）/ 工作流（撤销语义）。
- 触发词：撤销不完整、收讫不等于生效、传播窗口、可执行结果契约。

## r566C · 声明输入不虚报 / 发布产物可核 / 告警关闭条件三条（来源：activepieces #16140 / #16457、Flowise #6623、windmill #11309，2026-10-14 实拉）
- **实证**：① piece 声明的 inputs 从未被 run() 发送（多组件同时存在）；② Docker 镜像内 Flowise CLI 版本与 release 标签不一致；官方镜像内嵌 Go 工具链跨发布不更新（14+ HIGH CVE）；③ 队列告警工单需显式保持开启直到修复部署。
- **判据**：① **声明-发送一致性验收**：对每个声明输入做一次端到端发送断言，无断言即视为未声明，禁止依赖调用方自觉。② **发布产物内含物逐项核版本**：镜像内 CLI、脚本、工具链、内置组件版本与发布标签逐项比对，任一不符即发布不可信。③ **告警生命周期绑定修复上线**：告警关闭条件＝修复已部署并验证，而非"已派单"或"已知悉"。
- 提升层：工作流（发布验收/告警治理）。
- 触发词：声明输入不发送、发布产物版本不一致、镜像内工具链、告警不得早关、关闭条件绑定部署。


## r568C 下沉细则（wb-release-maintain）
1. **版本复用核对兼容 range**（langflow #15657）：reuse-stable 只看 PyPI 版本存在 ⇒ RC pin 另一发布线的 bundle（lfx range 不符装不上）；每条 minor 线拥有自己的 bundle minor；range 未知 fail closed；错误命名冲突 range+bump 指引；同 commit 开两条发布线。
2. **预校验先于所有写动作**（activepieces #16514）：LOCK_AND_PUBLISH 先锁草稿+设 publishedVersionId 才 404 ⇒ 半发布；live flow 被切 trigger-less 版本变 DISABLED；三入口（直接/审批/CHANGE_STATUS）同漏；400 FLOW_OPERATION_INVALID 替代 404 undefined@undefined。
- 提升层：工作流（发布前校验/版本复用判定）。
- 触发词：reuse-stable、lfx range、range 未知 fail closed、预校验先于写、半发布状态、三入口同漏、FLOW_OPERATION_INVALID。


## r571C 下沉条目：权限与权益必须在使用点校验，不能只在配置点校验（来源：activepieces PR #16158，2026-10-15 r571C 一手 gh api 200 逐串命中）

1. **使用点校验**（activepieces #16158）：Team/Enterprise 特性过去**只在 admin 配置时校验** ⇒ 计划期/试用期内配好的能力在过期后继续生效；修复把校验下沉到使用点——SAML 登录/ACS、embedded 登录、交给 run 的全局连接、secret-manager 读取，全部在使用时判定 entitlement。
- 判据：① 权限/配额/套餐权益的判定点是**使用点**不是配置点，配置点校验只做「当时允许」的快照，过期后必须失效；② 每个使用该权益的新入口都要单独接校验，新增入口遗漏是此类缺陷的主要来源（本条四入口同漏）；③ 权益失效的默认动作必须是拒绝并给出可操作的续期路径，不得静默降级为「继续可用」；④ 与 §暴露-收紧配对律（ssc 1.96.0 Flowise #5930/#6578）分工：那条管能力面暴露与收紧成对出现，本条管权益时效的判定位置。
- 提升层：工作流（权限治理）/ 工具（准入校验）。
- 触发词：entitlement 使用点校验、配置点快照失效、试用期后继续生效、四入口同漏、静默降级为可用。



## r572C 下沉条目：并发限流器的槽位必须在同一执行上下文中获取与释放（来源：pydantic/pydantic-ai GHSA-6fqq-452j-qhrp，2026-10-15 r572C 一手 gh api security-advisories 200 逐串命中）

1. **跨任务释放导致槽位永久泄漏**：用 `ConcurrencyLimitedModel` / `limit_model_concurrency` 包装模型时，若流式请求的**释放槽位发生在与获取槽位不同的 task 上**，共享并发容量会被**永久**丢失。触发条件包括流提前结束，以及用默认 `stream_text()` 去抖完全消费流的**正常路径**。后果：把受影响的流式端点暴露给网络客户端、且多个请求共享一个长生命周期 limiter 时，客户端反复「起流—断连」即可逐步耗尽全部容量。
   - 判据：① 任何 acquire/release 配对的限流原语，释放必须与获取在同一执行上下文（同一 task / 同一协程 / 同一请求作用域），跨上下文释放 = 泄漏；② 泄漏型缺陷的回归用例必须包含「正常完整消费」路径，只测「异常中断」会漏掉默认路径上的泄漏；③ 长生命周期共享限流器 + 可被外部触发的端点 = 可被单客户端放大的资源耗尽面，必须配每客户端配额或空闲超时回收；④ 与 §并发写冲突（既有面）分工：那条管数据正确性，本条管**容量资源**的不可恢复丢失。
- 提升层：工具（资源管理/流式接口）。
- 触发词：ConcurrencyLimitedModel、limit_model_concurrency、槽位泄漏、跨 task 释放、stream_text 去抖、起流断连耗尽容量、长生命周期 limiter。

## r573A/C 下沉条目（2026-10-15，来源见文末，均为一手实拉）
① **失败清理不得删除已注册产物：不确定归属的产物一律保留**——步骤执行可能在「产物已注册 / 服务端已完成」之后才抛错，此时 launcher 的异常处理器删掉输出目录 ⇒ **已持久化的元数据指向缺失文件**。修法：从该处理器移除自动删除，并文档化「失败后保留部分/未使用文件」。明确否掉的两种删除门：按 step status 或按返回的 artifact response 判断——两者都排不掉「在飞或未确认的注册」。判据：① 删除只在归属确定后发生，不确定即保留（不可逆数据丢失优先于整洁）；② 完成恢复与孤儿清理拆成独立工序，不在失败路径上顺手做。来源：github.com/zenml-io/zenml#5362（gh api 200，逐字 `Step execution can raise after artifact registration or server-side completion has already succeeded. The launcher's exception handler then deleted output directories, leaving persisted metadata pointing to missing files` / `neither safely excludes an in-flight or unacknowledged registration`）。触发词：失败后删除输出、元数据指向缺失文件、保留优先、删除门不可靠、在飞注册不可判。
② **传输/协议选择不得由隐式默认决定，缺失必填须指名配置来源**——CustomMCP 的 `getTools()` 只在 `CUSTOM_MCP_PROTOCOL === 'stdio'` **且** 配置带 `command` 时走 stdio，否则一律按 `'sse'` 构造；`MCPToolkit.createClient()` 在无 `url` 时抛 `URL is required for SSE transport`，而用户面对的是 Agent 节点里一句不含配置路径的报错。判据：① 协议/传输必须显式声明，隐式回落要可观测；② 「缺少必填字段」的报错要指出**哪个配置对象的哪个字段**，只报库内错误串＝无法自助修复。来源：github.com/FlowiseAI/Flowise#6716（gh api 200，逐字 `always constructs the toolkit with the 'sse' transport type unless CUSTOM_MCP_PROTOCOL === 'stdio' and the config has a command` / `the non-stdio branch throws when the config has no url`）。触发词：CUSTOM_MCP_PROTOCOL、默认回落 sse、URL is required、配置来源未指名、mcpServerConfig 缺 url。
③ **预检 / 默认值 / UI 三处必须与运行时单一真源对齐，「兄弟健康」不得掩盖「默认不可达」**——langflow #15733 修三处不一致：① 预检 `probe_opensearch` 原本不做后端实际做的 SSRF/KB 允许列表校验 ⇒ 运行时拒绝的 URL 预检放行，结果每次 create 都 422（现在启动即失败并给出 `LANGFLOW_SSRF_ALLOWED_HOSTS` 修复指引）；② **默认后端**（配了 pgVector 就用它，否则 OpenSearch）不可达必须启动失败，兄弟后端健康只配 warn 并打印修复提示；③ `/config` 暴露 `default_vector_store_backend`，KB/MB 选择器与 DB Providers 页跟随它而非硬编码假设 pgVector，环境变量提供的 OpenSearch 也算已配置，`use_ssl/verify_certs` 不再对 env 提供的 URL 强置 true。判据：预检复用运行时同一个校验函数；默认后端不可达＝启动失败（不是警告）；UI 默认值读配置面而非写死。来源：github.com/langflow-ai/langflow#15733（gh api 200，逐字 `probe_opensearch now runs the same SSRF / KB-allow-list validation as the backend` / `boot fails when the default backend is unreachable, even if a sibling is healthy` / `the KB/MB pickers and DB Providers page follow it instead of assuming pgVector`）。触发词：preflight vs runtime 不一致、SSRF allow-list、default backend unreachable、UI 默认硬编码、/config 单一真源、兄弟健康掩盖默认失效。
④ **回收责任必须落到 PID 1，孤儿累积是失效的可见信号**——worker 容器以纯 `node` 跑 PID 1，node 只回收自己 spawn 的子进程；当 worker **杀掉一个活着的沙箱**（如引擎无响应超时），isolate 内部进程被 reparent 到 PID 1 且永不回收（引擎自己 OOM/崩掉的沙箱反而干净退出）。专用复用沙箱集群上 7 天累积 250–280 个 `[isolate] <defunct>`，每个僵尸给 worker 的 15s `si.processes()` 扫描多加一行——该扫描占容器 CPU 84%（约 76ms/次），**CPU 随容器年龄增长**。修法：`Dockerfile` 与 `Dockerfile.worker` 装 tini 并置于 entrypoint 前（转发信号，shutdown 仍到 node）；`docker run --init` 用户行为不变。对照实验：引擎 SIGKILL 场景两臂均 0 僵尸；引擎 SIGSTOP 冻结→worker 超时杀活沙箱场景，无 tini 产生 5 个 `PPid: 1` 僵尸、有 tini 为 0。判据：① 容器 PID 1 必须有 reaper；② 「监控扫描成本随时间增长」就是孤儿泄漏的指纹，要当缺陷信号而非调优项。来源：github.com/activepieces/activepieces#15770（gh api 200，逐字 `node only reaps children it spawned itself` / `250-280 [isolate] <defunct> per container after ~7 days` / `84% of container CPU on the worker MainThread`）。触发词：tini、PID 1 reaper、orphan reparent、defunct 累积、si.processes 扫描成本、CPU 随容器年龄增长。
⑤ **回收器的计数键粒度决定漏网场景：按 transport 计数则「初始化从未完成」的对象永不可回收**——n8n #36850 空闲回收按 transport 而非 session id 计数。判据：回收/租约的计数单位必须覆盖「未完成初始化」的对象（它们从未进入常规计数面），否则该类对象永久漏网；验收用例必须含「创建后立刻失联、从未完成初始化」这一态。来源：github.com/n8n-io/n8n#36850（gh api 200；经 Qoder r628-Q-A⑤ 提名，本轮一手复核属实）。触发词：per transport vs per session、初始化未完成、永不可回收、idle evict 粒度。

## r574A 下沉条目（2026-10-15，GitHub issue 面八仓 gh api 一手实拉）
① **清理动作必须幂等：已确认缺失的目标判成功，不得把「不存在」当错误抛出**——企业版删除时 HomeSnapshot 清理非重试安全：快照已经不存在仍抛 `BindingDestroyError`，导致已完成的删除被回滚/重试卡死。判据：删除/清理路径要把「目标已不存在」归一为成功（与「删除失败」区分），重试安全是清理动作的准入条件；验收用例必须含「目标已被删过一次」的重入场景。来源：github.com/langgenius/dify#44086（gh api 200，逐字 `Enterprise HomeSnapshot cleanup is not retry-safe — an already-missing snapshot raises BindingDestroyError`）+ 修复 PR #44085 `treat a confirmed-missing Home Snapshot as a success on Enterprise delete`。触发词：清理非幂等、已缺失仍报错、BindingDestroyError、重入删除、重试安全、confirmed-missing。
② **权益降级后遗留的高权限对象仍须保留删除通道**——降级的平台能删掉遗留的 AI provider key，却不能新增/编辑：清理动作被同一道权益门挡住，等于把高危残留永久留在系统里。判据：权限门对「写」与「清理」要分开——降级状态下写被拒是预期，清理/回收必须仍可执行；验收要覆盖「降级态下遗留凭据能否清除」，否则降级=残留固化。来源：github.com/activepieces/activepieces#16273（gh api 200，逐字 `Downgraded platforms can delete leftover AI provider keys but cannot add or edit them`）。触发词：降级残留、清理被权益门挡、可删不可改、遗留凭据固化、回收通道与写通道分离。

## r574C 下沉条目（2026-10-15，GitHub PR 面 gh api 一手实拉）
① **删除容器必须级联清理其内部产物，重跑必须清理或复用前次样本，否则留孤儿**——删 loop/router 时只删容器，里面的步骤测试数据仍留在存储里；重新测试一个 trigger 会把旧样本文件留在存储中。判据：容器与内容是同一生命周期，删除动作要沿包含关系级联；「重跑/重测」要么复用前次产物（同一标识）要么先清理，禁止叠加留下多份无主数据；验收断言删除后按内容标识查为空。来源：github.com/activepieces/activepieces#16530 / #16542（gh api 200，逐字 `deleting a loop or router now also deletes the test data of the steps inside it` / `re-testing a trigger no longer leaves old sample files in storage`）。触发词：级联清理、容器与内容同生命周期、孤儿测试数据、重跑留旧样本、删除后按内容查空。
② **技能传播是供应链：修复不随源传播，审计位须按传播影响力排而非按流行度排**——Skill Constellations（arXiv 2610.11169，2026-10-15 arxiv.org/abs 一手 200 标题命中 `Tracing the Supply Chain of Agent Skills on GitHub`）：跨仓拷贝网络里技能副本几乎不随源变更（`Skill copies almost never change with their source`，源上的修复很少到达副本），星数不指源（`GitHub stars do not identify`），按其排名最高的 100 个仓库做审查可阻止 14.9% 的高风险技能后续被采用，而按星数最高的 100 个只有 0.5%（29.8 倍差）。判据：① 修安全问题时不得假设「上游修了=下游好了」，要发版本化引用而非拷贝；② 审计/准入优先级按传播网络位置排，流行度是无效代理（经 Qoder r628-Q-C① 提名，本轮一手复核标题与数字属实）。触发词：拷贝供应链、修复不随源、星数不指源、14.9% vs 0.5%、版本化引用代替拷贝、审计位按传播排。

## r575A · 被宿主流程调用的 agent 运行结束必须关闭：调用方生命周期不等于被调用 agent 的生命周期（来源：api.github.com/repos/n8n-io/n8n/pulls/41128 `Close agent after run when invoked from workflow`，2026-10-15 r575A 一手 gh api 200）
——从工作流内调用的 agent 若不显式收口，会话/连接/内存会跨运行残留，表现为越跑越慢与连接泄漏，且泄漏量随调用次数线性累积。判据=谁发起调用谁负责收口，收口动作须在成功与失败两条分支都存在。
## r575C · 旁路写入不得提交调用方事务：日志/暂存用独立 flush，禁止绑定调用方会话提交（来源：api.github.com/repos/langgenius/dify/pulls/44084 `stage hit-testing query log with flush instead of committing caller session`，2026-10-15 r575C 一手 gh api 200）
——旁路写入若提交调用方事务，就把「记录一下」变成「改变业务状态」，故障时还会连带回滚或污染调用方一致性。判据=旁路写入的提交边界独立，且失败不得影响主流程。
## r575C · 替换类写操作必须入审计：覆盖/替换/整体重写要留可追溯记录（来源：api.github.com/repos/langflow-ai/langflow/pulls/15754 `audit project replacement operations`，2026-10-15 r575C 一手 gh api 200）
——替换是「删除+新建」的复合动作，只审新建会漏掉被替掉的那份，事后无法回答「原来是什么」。判据=审计同时记录被替换对象标识与新对象标识。


## r576A · 删除/替换操作必须按「操作前后差集」清理附属数据，清理失败只能 best-effort（来源：api.github.com/repos/activepieces/activepieces/pulls/16530 + /16542，2026-10-15 r576A 一手 gh api 200，两 PR 合并落一条）
——删 loop/router 时只删了被点名步骤的样本文件，嵌套步骤的文件成孤儿；重测触发器替换了事件行却留下被替换事件的 FILE 行与 S3 对象（FK 级联方向是 file→event，不反向），每次测试按事件数累积直到 30 天 retention。判据=清理目标取"操作前存在、操作后消失"的差集，而不是请求里点名的那个对象；级联方向决定谁被清理；清理失败记 warning 并保留行以便重试，绝不阻断主操作。
- 提升层：工具（存储与级联）/ 工作流（测试与删除的副作用面）。
- 触发词：孤儿附属文件、差集清理、级联方向、替换留旧文件、best-effort 清理、保留行可重试。

## r577A · **依赖外部订阅/租约的触发器必须有续期机制与到期可见性**
- **实证**：n8n #40905——Microsoft Teams Trigger 在发布/激活时创建 Microsoft Graph 变更通知订阅，但**没有任何东西去续期**；Graph 对 `channelMessage` 订阅上限 4320 分钟（3 天），于是触发器在每次激活或 n8n 重启约 3 天后停止收消息。工作流仍显示 **Active**、无执行失败、无报错，只是"静默"；案例中 12 天无人察觉（带图片的消息没被处理）。Graph 生命周期通知（`@odata.type: "#microsoft.graph.subscription"`）会作为正常 trigger item 投递到工作流，但无人处理（无 PATCH、无重新授权、无重建），用户只能手工过滤。`checkExists()` 只保留有效期 >5 分钟的订阅，`create()`/`delete()` 之外**找不到续期逻辑**，也没有处理 `reauthorizationRequired` / `subscriptionRemoved`。
- **判据**：① **有到期时间的外部依赖必须配一条续期路径**，创建/删除齐全而续期缺失 = 定时静默失效；验收要包含"超过最长租期后仍在工作"的时间维度用例。② **状态显示（Active）必须来自实际租约状态**，不能来自"我们创建过它"，否则监控系统本身给出错误的安全感。③ 生命周期/到期类回调必须被显式处理或显式忽略（有日志），默认落到业务流里当普通数据是设计缺陷。
- 提升层：工具（外部订阅生命周期）/ 工作流（触发器健康可见性）。触发词：Graph subscription、租约未续期、3 天后静默停摆、Active 但已失效、reauthorizationRequired、subscriptionRemoved、到期回调当业务数据。

## r577A · **写入失败后不得保留可能错位的内部索引：失败路径要回滚视图或使索引失效**
- **实证**：Activepieces #16343——一次失败的删除会让表格编辑器显示的**位置布局**与后续 API 请求所用的布局不一致，之后一次普通单元格编辑就会打到**合法但非预期**的记录或字段上，请求还返回成功。例：删除 Alice 失败后 Bob 变成可见第一行，把 Bob 改成 Robert 实际发往 **Alice 的 record ID**；删除 Name 列失败后 Email 成为首列，但编辑该单元格发的是 **Name 的 field ID**。触发条件极轻：一次被拒的 DELETE + 同一次编辑器会话里的下一次编辑；已在 DELETE 待定期间排队的编辑同样受影响。作者按上游 commit 518ae709 复现：只拦截 DELETE 返回 500，放行后续 POST。
- **判据**：① **乐观视图与已确认状态必须可区分**：失败后残留的位置映射是"脏索引"，继续用它寻址 = 数据完整性缺陷，而不仅是"少了错误提示"。② **一次失败的操作会污染其后的操作，即使后者本身完全合法**——因此失败处理的验收点不是"报了错"，而是"后续操作不再使用失败前的假设"。③ 并发/排队场景要单独验：失败期间入队的编辑同样会走到脏索引。
- 提升层：工具（写路径状态一致性）/ 工作流（失败后自愈）。触发词：失败后索引错位、乐观视图残留、失败删除后编辑错记录、数据完整性而非报错、排队编辑走脏索引。

## r577A · **发布/重部署动作不得重置运行时消费位点**
- **实证**：Activepieces #16422——带 Google Drive New File/New Folder 触发器的 flow **每次重新发布都把 `lastPoll` 重置为发布时间**，于是上一次轮询（5 分钟节奏）到发布之间创建的文件**永不发出**，且无报错（0.88.4-hotfix.3 + piece 0.10.0，main 上 piece 0.11.3 同代码）。核心修复 #14147（0.87.0）只在触发器把 `context.isRepublish` 转发给 `pollingHelper.onEnable` 时才保留检查点，这两个触发器**把这个字段丢了**；helper 里有 `isRepublish` 判断，调用点没传 ⇒ `store.put('lastPoll', Date.now())` 每次 enable 都执行。清扫 PR #14637（全量转发 context）被关闭未合，只有 HubSpot/Jira 通过 #14644 修好。
- **判据**：① **"部署动作"与"运行时状态"必须解耦**：发布是代码/配置维度的动作，不应连带重置消费位点这类运行时进度；需要重置时必须显式声明（本例用 `isRepublish` 显式区分）。② 这类缺陷是**平台级共性 + 逐组件漏转发**：修好 helper 不等于修好所有调用点，需按"调用点清单"逐一核对是否透传上下文（与 r577A 并发锁的"按调用方清单逐条验"同构）。③ 表现为静默丢事件（不是报错、不是重复），只能靠"发布前后位点不变"的回归用例发现。
- 提升层：工具（轮询触发器契约）/ 工作流（发布与运行时状态分离）。触发词：republish 重置 lastPoll、isRepublish 未透传、发布丢事件、消费位点被重置、helper 修好但调用点漏转发。

## r590B 实证（GitHub 八仓 issue 面，gh api 一手逐串命中）

- **实证**：ap #16568（v23 piece-upgrade 注册表把 ~80 条流重写到「修复前版本」）——自动升级注册表选了带已知 multipart 上传 bug 的版本。机制：注册表目标版本 = 通过 metadata 兼容阶梯的「最新版」，从不比对同 piece 后续 `fix(...)` bump；google-drive 0.7.9 / jira-cloud 0.3.7 等修复在生成前数周已发布却被锁为「目标」（空文件/附件 500）。方法：自动升级注册表须对每条目标版本做「fix 版本反向校验」——目标版本须 ≥ 该 piece 已知修复版本；门控不仅看 unsafeSteps，须列出具体受影响的 attachment/表单能力；升级前审计全量目标（CSV 81 行：43 生成前已修复、5 生成后修复、33 无修复）。提升层：可复用 Skill（升级目标版本审计）/ 工作流（fix 版本反向校验门）。触发词：piece-upgrade 注册表、修复前版本、自动升级重写、fix 版本反向校验、unsafeSteps 门控、metadata 兼容阶梯、0.88.4→0.92.2。

## r594A（GitHub 八仓活跃 issue 面 · 一手命中 · 2026-10-16）

- **① 换执行引擎的迁移：翻默认值 + 保留逃生阀，而不是删旧路径强制迁移**（来源 activepieces/activepieces #16573 一手命中）。
  - **实证**：把代码步骤执行器默认从 legacy（Node/v8-isolate）翻到 Deno 沙箱的做法是——只翻转 `useDeno` 的**默认值**（engine `code-executor`、worker `execute-action`、sandbox `flow-provisioning`、api `pre-warm-workers` **四个读取点统一**），于是**全部既有 flow 自动迁移**：不重写数据、不需要管理员逐 flow 清扫；同时保留 per-flow 逃生阀 `useDeno:false`（行为与迁移前完全一致），且既有 admin `revert-from-deno` 端点写入的正是这个标志 ⇒ **老回滚工具自动变成 opt-out 通道**，不新增第二套语义。
  - **判据**：执行器/运行时替换的迁移成本主要在"存量"与"逃生"两头：删旧路径会把存量一次性推到新路径上，失败时没有退路；翻默认值则把存量平滑带过去，逃生阀复用既有回滚通道可避免"两套回滚语义"。落地自检：凡是"默认值翻转"类迁移，必须枚举**所有读取该默认值的代码点**并一次改齐（本例四个），漏一个就等于同一配置有两种解释。
  - 提升层：工作流（迁移策略）/ 工具（执行器治理）。触发词：useDeno 默认翻转、per-flow opt-out、revert-from-deno、默认值读取点枚举、沙箱迁移。

## r595A（2026-10-16 · 来源 GitHub 技能生态仓 · wb-release-maintain 1.162.0）

1. **破坏性版本必须带机检升级步骤**（mattpocock/skills#1176）：1.2.x 用 `/setup` 建的仓库在插件升到 1.3.x 后保留旧配置（根 `CONTEXT.md` + 指向它的 `domain.md`），唯一迁移说明躺在 changelog 的 1.3.0 条目里 —— 没有任何东西告诉用户"你的仓库需要改"。**规则**：破坏性变更 = 检测脚本/命令 + 提示 + 迁移动作，仅有 changelog 条目等于没有迁移路径。
2. **清理指令须给出"被拒绝时"的替代路径**（mattpocock/skills#1251）：清理步骤只写"清掉所有实现者 worktree"，实现者于是敲 `git worktree remove … && git branch -D …`；而该仓库自身推荐的 `git-guardrails` 正好拦 `branch -D`，复合命令整体失败。**规则**：涉及删除/回收的指令必须写清被护栏拒绝时的替代处置与人工出口，不得假定删除总能成功。
3. **审计记录的主体必须是真实执行者，不是承载容器**（activepieces/activepieces#15192）：项目发布一律被记成 platform owner 所为，"Imported By" 列对每次发布都显示平台属主 —— 多租户嵌入场景下发布历史**无法回答它存在的唯一问题：谁把这次变更推上去的**。**规则**：变更审计要记执行主体（人/身份）而非宿主/容器；共享载体下缺失主体即等于审计失效。

## r596B（2026-10-16 · 来源 GitHub 生态仓实拉 · wb-release-maintain 1.163.0）

1. **更新必须按内容判定幂等：内容相同不重下，不得产生「幽灵更新」**（vercel-labs/skills#2512 / PR#2518「stop reinstalling unchanged skills installed from a snapshot」）：从快照安装的技能每次 `update` 都被无条件重下载，产生**内容完全相同**的更新记录——用户看到「已更新」但没有任何变化，真实变更因此被淹没。既有 rm「幂等设计前先问该钩子会不会随更新重跑」管**钩子触发次数**，本条管**内容等价性**。规则：更新的判定键是**内容哈希**而不是版本号/时间戳；哈希相同即跳过并回执 `unchanged`，不得写更新记录、不得触发下游重装。
2. **活跃会话下不得重定位在用的钩子/脚本文件**（anthropics/claude-code#98839）：插件重新同步时移动了钩子脚本的位置，而此时会话正在运行 → **此后每一个 prompt 都被永久阻断**，且无自恢复路径。既有 rm「撤除是两步：先 deactivate 再 delete」管计划内撤除，本条管**计划外的热重定位**。规则：对运行中被加载的文件，移动/重命名必须先确保无持有者（或走「复制 → 切换引用 → 事后清理」），并保留旧路径的兼容期；任何重定位失败都要能回到原状，不得留下「永久阻断」终态。
3. **接入新模型/新后端必须自带默认参数族，缺失即显式失败而非降级**（openai/openai-agents-python#5336）：GPT-6 系列没有默认 reasoning 设置，带 function tools 请求 `/v1/chat/completions` 直接 400。规则：新增模型/供应商不是「加个名字」，必须同时声明其必需参数与默认值；缺默认值的路径应快速失败并给出「该后端需显式指定 X」，而不是静默用一个不合适的默认继续跑。

判非（本轮核实）：vercel#2484（符号链接计入技能目录哈希）与 r594C symlink 族同族；vercel#2487（安装摘要显示真实落点）与 rules/07 §10.4「写入后验证落位正确」重叠 >60%；claude-code#102546（归档留下本地分支）与 rm「清理被拒替代路径」同族；vercel#2509（在已注册 agent 目录发现技能）与 sa 1.170.0 单一真源同族。

## r597C（2026-10-16 · 新达站点 help.make.com llms.txt（73,201B，前轮超时） + docs.openclaw.ai CI 面 · wb-release-maintain 1.164.0）

1. **回滚能力边界必须按组件能力标注；开了自动提交就等于放弃跨环节回滚**（make/rollback-error-handler）：Rollback handler 只能回滚支持事务的模块（界面上以 ACID 标签标注），不能撤销诸如"发邮件""删文件"这类已发生的外溢动作；且当 Auto-commit 打开时，只有**出错的那个模块**能回滚，此前模块的改动已经提交、不可回滚；关掉 Auto-commit 才能把整个 bundle 内所有支持事务的改动一起回退。规则：交付前先画出这条链路上哪些环节可回滚、哪些不可回滚；把提交模式（自动/显式）写进回滚预案——默认开启的自动提交会把回滚窗口缩到单个环节。
2. **修复逻辑错误后的标准动作是"用旧输入跑新代码"，且调试重放与生产回填要用两个入口**（make/scenario-run-replay）：用上一次运行的触发数据执行**当前版本**的场景。文档给了三类用途：① 测试与调试（Builder 内 "Run with existing data"，边改边重放同一份数据）；② 错误恢复（例如 100 条因逻辑错误失败的运行，先在 Builder 里修好，再重放那 99 条）；③ 数据回填（从 history / Run details 直接重放，不必进 Builder）。规则：别为了复现问题去造新数据——保留触发载荷就能重放；同时要区分"在编辑器里重放调试"与"在生产历史里重放回填"，后者会被当成真实副作用。
3. **按变更作用域选择验证范围，并给作业显式预算；手动派发不得绕过门禁**（openclaw CI 面：ci/scope-and-routing、job-budgets、manual-dispatches）：changed-scope detection 决定哪些 lane 该跑；作业带 UI 分片、并发与作业预算、lint 内存策略、sticky-disk 键；手动派发有 release-gate 回退与 Windows Testbox 检查。规则：① 不要每次都全量验证，按改动的影响面选验证 lane，并定期用全量检查漂移；② 并发数 / 内存 / 磁盘键要写成显式预算，不是"跑起来再说"；③ 手动触发只能改变选择，不能绕过门禁。

判非（本轮核实）：make/exponential-backoff 与 automatic-retry 同一方法 family，并入 wb-debug-loop r597 第 10 点（错误类型白名单 + 退避序列表）；make/incomplete-executions（失败现场默认关闭且有配额）落 wb-debug-loop 第 9 点；openclaw automation delivery 三模式 + 失败告警与 r594C「告警自身失败三态」重叠 >60%。

## r598A（2026-10-16 · GitHub 20 仓 issues · wb-release-maintain 1.165.0）

1. **遗留对象缺字段时用计划值兜底并记录，不要每轮运行都失败**（openclaw/openclaw#173509）：cron 对没有 account 字段的历史自动化，每轮都取不到而整轮失败。规则：迁移期的兼容分支要能把缺失字段补成"计划值 + 已记录"，让任务继续跑；持续失败且不可自愈的兼容问题，优先级高于正确性洁癖。
2. **凭据读取推迟到首次使用，禁止在导入期做**（crewAIInc/crewAI#8116）：模块导入时就读 auth token，导入期无凭据或已过期会直接拖垮启动。规则：凭据/连接类资源的获取放在首次调用点，导入期只允许持有获取函数；副作用（读盘、联网、取令牌）不进模块顶层。
3. **所有出站路径都要走声明的代理，不允许旁路**（crewAIInc/crewAI#8116 同族 · FlowiseAI/Flowise#6542）：AMP 请求、OpenAI 调用各走各的，环境里声明的代理只在部分路径生效。规则：新增任何出站通道时，与既有通道共用同一个代理解析点；"某个库自己发请求"是旁路高发区，要显式接回。
4. **声明的依赖下限必须实测验证**（langchain-ai/langgraph#9320）：`get_input_jsonschema()` 在声明支持的最低 pydantic 版本（>=2.7.4）上就失败。规则：package.json / pyproject 里写的 floor 是声明不是结论，CI 要在 floor 版本上真跑一遍；声明与实测不符时改声明或改代码，不能只留声明。
5. **变量/凭据过期要做成事件并配处理器，不能等用到才失败**（windmill-labs/windmill#10837）：新增"变量值过期时触发 workspace handler"。规则：有有效期的资源（凭据、令牌、缓存键、租约）都要有过期事件与处理入口；只在读取点抛错，意味着失效总是以运行时故障的形式暴露。

判非（本轮核实）：langflow#15789（升级后恢复引导）与既有「破坏性版本机检升级步骤」同族；prefect#23171（线程先于取消域停止）为实现顺序细节；openclaw#141004（记录运行时技能使用）与既有「审计主体=真实执行者」重叠 >60%；#173545（共享系统提示前缀）为性能优化；#150446（投射视图排除内部 URI）属暴露面（自留地）；activepieces#16483（worker 组）、windmill#11780（进程外执行）为基础设施；openai-agents#5369（移除 provider）与既有「清理被拒替代路径」同族。

## r598B（2026-10-16 · arXiv 八轨 450 条 · wb-release-maintain 1.166.0）

1. **换模型会把旧模型的行为习惯一起带过去，切换必须做行为回归**（arXiv 2610.19712）：多会话 agent 为平衡效果与成本切换 LLM 时，需要把历史转移给新模型以保连续；实验发现 recipient 会出现 behavior transfer——沿用 donor 的行为习惯。规则：模型切换的迁移项不止上下文格式与工具契约，还有行为风格（啰嗦度、停止时机、纠错方式）；切换后除了功能回归，还要跑一组行为回归样例，并接受"切换后短期内行为不纯"这一事实。

判非（本轮核实）：2610.17374（修漏洞依赖要保持构建与测试绿）与既有「破坏性版本机检升级步骤」同族；2610.19822（多模型服务显存）为基础设施；2610.20243 / 2610.20191 为特定域。

## r598C（2026-10-16 · 站点 24 站 20 个 200 · wb-release-maintain 1.167.0）

1. **引用外部规范必须钉住版本切片**（modelcontextprotocol.io/llms.txt 50,288B 实拉）：MCP 文档全部按日期版本路径组织（`docs/2026-07-28/...`），索引页本身就带版本前缀。规则：引用外部规范/API 文档时把版本（日期或版本号）写进引用本身；不钉版本等于允许上游改动悄悄改写我们的契约，出问题时也无法回溯当时依据的是哪一版。

判非（本轮核实）：mastra「模型 ID 不得改」落 sa；skillstore 审计状态落 ssc；n8n llms.txt 本轮由 287,833B 变为 1,160B 索引壳（信源形态登记，非独点）。

## r599C（2026-10-16 · 站点 modelcontextprotocol.io/learn/versioning.md 一手 curl 200 实拉 · wb-release-maintain 1.168.0）

1. **协议版本用「最后向后不兼容变更日」日期戳而非语义版本递增；向后兼容的更新不 bump 版本号**（modelcontextprotocol.io/learn/versioning.md）：MCP 协议版本字符串格式为 `YYYY-MM-DD`，只在发生向后不兼容变更时才推进，兼容更新（含新增能力）一律不递增，以保互操作。规则：① 对外契约用「最后破坏性日」作版本锚，比语义版本更直白地表达「我何时改坏过你」；② 兼容性判定优先于版本号——能增量改进就不 bump，避免无谓的升级惊动。提升层：工作流/治理（版本契约）。触发词：日期戳协议版本、兼容更新不 bump、YYYY-MM-DD 版本锚、向后兼容保留。
2. **特性/规范项有三态（Draft/Current/Final）+ 弃用须至少保留 12 个月或 90 天加急移除，且必须给迁移路径**（modelcontextprotocol.io/learn/versioning.md）：Deprecated 项仍属规范但排定移除，至少留 12 个月（或按加急移除例外留 90 天）才真正删，且必须文档化迁移路径（或声明无需迁移）。规则：弃用不是「随时可删」——给下游留出可被机器/人检到的保留窗 + 明确迁移指引，与既有「弃用=带 removeAfter 日期的登记项」互补：本条补「最短保留时长」下限，那条补「无日期无删除资格」的硬门槛。提升层：工作流/治理（弃用生命周期）。触发词：弃用 12 个月保留、90 天加急移除、迁移路径强制、特性三态。

判非（本轮核实）：mcp architecture「协议只定义上下文交换契约、不规定 LLM 使用方式」为通用架构原则无方法增量；mastra「模型 ID 不得改」已落 sa；skillhub 分数面仍为 SPA 壳无判据；agentskills/specification 与 n8n llms.txt 本轮无新方法增量（r598C 已落）。

## r601A · 退役通告须「温和期+与消费方清单联动」：calm notices 列出替代 API 与最终兼容日，断崖式废弃致下游静默坏（来源：api.github.com/repos/openclaw/clawhub/pulls/3962 merged 2026-10-15 一手逐串命中 `show calm API retirement notices` / `lists replacement APIs in expandable details` / `adds an "API update" item to the publisher dashboard` / `preserves deprecatedApi, replacement, and removeAfter` / `The date is inclusive`，2026-10-16 gh api 核验；与 §r322B 日落登记资格化 互补——那条管登记资格与时点载体，本条管通告形态×清单联动）
- **判据**：① 自家接口退役 = 温和期通告 + 替代 API 明示 + 最终兼容日（inclusive，最后一天仍可用），不是直接断供；② 通告与消费方清单联动——「谁还在用旧 API」一目了然，通告才能精准投放；③ 结构化字段（deprecatedApi/replacement/removeAfter）与散文说明并存——只有散文的通告不可枚举、不可机检；④ 发布者仪表盘挂「API update」项——通告是发布流程的一部分，不是事后补救。提升层：工作流（退役工序）。触发词：退役温和通告、calm retirement notices、removeAfter inclusive、替代 API 明示、消费方清单联动、发布者仪表盘。

## r602A · 评审结论须公开·归属·可申诉：单点权威裁决不得作准入依据（来源：skills.re 原文「REVIEWS ARE PUBLIC, ATTRIBUTED, AND CONTESTABLE」+「Report Skill / Claim as author」两条用户通道一手；Qoder r641-Q-B 提名，B 级平台承诺非实验）

- **判据**：① 技能审计/评审记录必须三要素——可指认评审者（公开归属）、可被作者申诉（contestable）、申诉后留痕版本链；② 单点权威裁决（只有 verdict 无人可对）不得作为准入依据——没有申诉通道的评审会把误判固化成永久拒绝；③ 与既有申诉双轨（按危险度切分）分工：那条管申诉权开放度，本条管评审结论的可指认性与版本链；④ 与退役通告互补：那条管公告，本条管裁决可申诉性；⑤ Claim as author 是归属纠错的独立通道，与下架通道分开。提升层：工作流/可复用 Skill（准入治理）。触发词：评审公开归属可申诉、contestable、claim as author、单点裁决、申诉版本链。

## r603A · 检查点历史可修剪⇒可回退窗成为受容量策略支配的资源，须与复盘能力显式耦合（来源：api.github.com/repos/langchain-ai/langgraph/releases（langgraph-checkpoint-postgres==3.2.0，2026-10-14，一手 atom 实拉）#9290 给 PostgresSaver/AsyncPostgresSaver 增加 prune）
- **实证**：LangGraph 给 Postgres saver 增加 `prune` 能力后，time-travel/故障复盘/失败回放可查的位点随保留策略收窄——位点从「写入即永存」变成「受容量策略支配的资源」。
- **判据**：① 引入任何历史/位点修剪能力时，必须同时声明「保留窗与哪类恢复动作绑定」——复盘要用的位点≠运行要用的位点，两类需求分别论证；② 「因位点被剪而无法复盘」必须是可报出的终态，而不是「查无此状态」式的静默无果；③ 与 §发布重置位点、§at-least-once 重复窗口精确到哪一步 分工：那两条管位点的写入与重放语义，本条管位点保留策略与事后取证能力的耦合；④ 验收：修剪后尝试复盘一个被剪位点，断言得到显式「位点已不在保留窗」而非空结果。提升层：工作流（状态治理）。触发词：checkpoint prune、保留窗、复盘位点、time-travel 收窄、可回退窗受容量支配。

## r603A · 发布资产暴露面含非代码文件：debug info/line tables 是源码结构图，公开渠道发布=泄露私有代码布局（来源：api.github.com/repos/windmill-labs/windmill/issues/11809（2026-10-16）一手 gh api 200 逐串命中 `The EE .debug file split off the release binary holds the name of every EE function with its source file and line` / `attaching it to the public GitHub release published a map of the private EE code`）
- **实证**：windmill 把 EE 二进制拆出的 `.debug` 文件（`debug = "line-tables-only"`）挂到公开 GitHub release——该文件含每个 EE 函数名及其源文件与行号，等于公开了一份私有代码结构图；修复为改传私有 S3（GLACIER_IR）。
- **判据**：① **发布资产清单须含「非代码但描述代码结构」的文件**——debug info / line tables / source maps / 覆盖率报告都携带源码级结构信息，公开渠道发布前逐类判泄露面，不能只审代码本体；② 泄露面按「重建成本」估：函数名+文件+行号足以让人无需源码复现布局与规模；③ 与 §证据产物的脱敏边界 分工：那条管诊断/证据产物里能写什么，本条管发布渠道上能挂什么；④ 验收：release 资产清单逐个文件过一遍「是否含源码级结构信息」，含则走私有渠道。提升层：工作流（发布卫生）/ 安全边界（暴露面）。触发词：debug info 泄露、line-tables、源码结构图、release 资产审查、source map、公开渠道暴露面。

## r603A · 不可信/未评审代码的执行面隔离按血缘属性路由：orphan 不因父删而回归信任池（来源：api.github.com/repos/windmill-labs/windmill/issues/11811（2026-10-16）一手 gh api 200 逐串命中 `where unreviewed, often AI-generated code runs` / `with no way for a developer to land such a job on a root workspace's workers` / `a fork orphaned by its parent's deletion stays isolated`）
- **实证**：windmill 让实例管理员把 dev workspace 与 fork（未评审、常为 AI 生成的代码）的全部 job 路由到独立 worker 池，且开发者无法把这类 job 落到 root workspace 的 worker 上；隔离判定按血缘属性——「有 parent」或「id 以 wm-fork- 开头」，父被删后成为孤儿的 fork 仍保持隔离。
- **判据**：① **执行面隔离的判据是代码来源血缘而非当前归属**——按「现在挂在谁下面」判定信任级，父级一删隔离即失效；② 隔离属性须对 orphan 粘滞：任何允许重新认父/重新归属的路径都是隔离逃逸通道；③ 未评审/AI 生成代码与人工评审代码分池执行，且分池对开发者不可绕（不能由执行者自选落点）；④ 与 §键的维度必须等于隔离边界的维度 分工：那条管复用键的作用域维度，本条管执行路由的血缘判据与不可绕性；⑤ 验收：删除父 workspace 后断言其孤儿 fork 的 job 仍只在隔离池执行。提升层：工具（执行隔离）/ 工作流（不可信代码治理）。触发词：执行池隔离、血缘路由、orphan 粘滞、AI 生成代码分池、不可绕落点、dev workspace isolation。

## r604A · 长迁移/维护命令被信号中断必须非零退出并显式报 interrupted：静默 0 退出会让 CI 把半途的迁移读成成功（来源：api.github.com/repos/langflow-ai/langflow/issues/15802，2026-10-16 gh api 一手正文 `Stopping ... with Ctrl+C or SIGTERM exits 0 and prints no error ... reads the interrupted run as a success`）
- **实证**：langflow 的 relocate-files / relocate-kb / convert-sqlite-to-postgres / check-integrity / migration-preflight 五个命令用的是 `langflow run` 的通用信号处理器，被 Ctrl+C 或 SIGTERM 停止时退出 0、不报错、不报结论，脚本与 CI 步骤据此判定成功；修复后五个命令各自装处理器，SIGINT 退 130、SIGTERM 退 143，`--json` 下以 `{"event":"error","code":"interrupted"}` 收尾。
- **判据**：① **中断是一种终态，必须可区分于成功**：凡可能跑很久的维护动作（迁移/重建索引/批量改写/对账）必须自带信号处理器，退出码与结论都不能与成功同形；② **中断也要出报告**：做到哪一步、哪些已落、哪些未决，否则重跑时无法判断从哪续；③ 与 §换执行引擎＝翻默认值 分工：那条管默认值读取点，本条管中断退出码与结论可见性；④ 验收：kill -TERM 一个正在跑的长迁移，断言退出码非 0 且日志含 interrupted 结论。提升层：工作流（维护动作终态）/ 工具（CI 可判定性）。触发词：迁移被中断、SIGTERM 退出 0、interrupted 终态、CI 误判成功、长命令信号处理器。

## r604A · 父进程被 SIGKILL 时其派生的维护所有权必须显式释放：信号转发可达不到的死亡路径不能让在线维护锁永久阻塞（来源：api.github.com/repos/openclaw/openclaw/issues/174268，2026-10-16 gh api 一手正文 `the launcher forwards ordinary signals but cannot forward SIGKILL ... renewing ownership indefinitely`）
- **实证**：openclaw 的 `doctor --fix` 启动器被 SIGKILL 后，其重新拉起的 CLI 仍存活并不断续期维护所有权，Gateway 启动被离线维护永久阻塞。修复把「父失联即取消」定为**生产者的显式契约**：只有 CLI respawn 类生产者安装记录启动器 PID 的私有 preload，分离式 update / 交接式 / 收尾式驱动保留独立生命周期。
- **判据**：① **锁/所有权的释放条件必须覆盖 SIGKILL 与父进程消失**，只靠信号转发等于假设对方总能优雅退出；② 区分两类子过程：**绑定父生命周期的**（父死即取消）与**有意超期存活的守护进程**（独立生命周期），两者不能共用一套默认；③ 维护态须有「租约续期者身份」可查，阻塞时能定位是谁在续；④ 与 §不可绕落点 分工：那条管执行路由不可由执行者自选，本条管维护所有权的可释放性；⑤ 验收：kill -9 启动器后断言 Gateway 不再被维护态阻塞。提升层：工具（生命周期契约）/ 工作流（维护可用性）。触发词：SIGKILL 父失联、维护所有权、租约续期者、启动器被杀、Gateway 阻塞取消。

## r604A · 分发产物元数据须显式携带 license 字段：缺省不写=下游无法做合规准入（来源：api.github.com/repos/activepieces/activepieces/issues/16580，2026-10-16 gh api 一手正文 `Published @activepieces/piece-* package artifacts did not carry a license field`）
- **实证**：activepieces 发布的 piece 包缺少 license 字段；修复在 `rewriteManifestForBundle` 里显式写入 license（默认 MIT，与仓库 LICENSE 一致）、脚手架模板也输出该字段，且**不批量改写历史 package.json**，只保证此后所有发布产物覆盖。
- **判据**：① 发布管线的产物元数据清单须逐项断言存在（license / version / 来源 revision / 构建者），缺失=发布不合规，不能靠上游文件碰巧有；② **默认值必须显式声明且可追溯**（写明与哪份 LICENSE 一致），静默缺省等于把法务判断推给消费方；③ 与 §破坏性版本机检升级步骤 分工：那条管升级步骤可机检，本条管发布元数据的必填项；④ 验收：发布产物解析后 license 非空且与仓库 LICENSE 一致。提升层：工作流（发布卫生）/ 工具（元数据门禁）。触发词：license 缺失、发布元数据必填、rewriteManifest、产物合规字段。

## r604C · 「钉不可变来源」要覆盖评测结论本身：PASS 缺被评 revision 或评测器用可变 tag 即不得发布（来源：Qoder r644-Q-B 转来 NVIDIA/SkillEvaluator `docs/benchmark-rollout.mdx` 一手 6,566B：`check_public_benchmarks.py --require-source-provenance ... fails any card publishing a PASS that does not record the repository and revision it evaluated, or whose evaluator container is named by a mutable tag rather than pinned by digest`）
- **实证**：SkillEvaluator 的发布门要求每张卡片带 `Evaluated source`、`Evaluated source revision`、`Evaluator container revision`；发布 PASS 但没记明被评仓库与 revision、或评测器容器用可变 tag 而非 digest 钉住的一律失败；缺少必需 Tier 3 证据的 PASS 被 linter 直接拒；评测日期必须取自**真实运行产物**，旧产物无明确时间戳的保持 `not recorded`，**绝不用报告生成日期顶替**。
- **判据**：① 把已落「发布态不可变快照 / 本地来源入锁」从代码域扩到**评测域**；② 评测结论的可复现性 =（源 revision × 评测器 digest × 真实运行时间戳）三元组，缺一则结论降级为 `INCOMPLETE`；③ **禁止用生成日期顶替运行日期**——那会把「不知道」改写成「知道」；④ 与 §协议版本用最后不兼容变更日 分工：那条管协议标识，本条管结论溯源；⑤ 验收：发布前逐张卡片断言三元组齐备，缺一即降级不发布。提升层：工作流（结论溯源门）/ 工具（provenance 机检）。触发词：评测溯源三元组、require-source-provenance、digest 非 tag、运行日期非生成日期、INCOMPLETE 降级。


## r605A · 消歧先消费已知锚点：锁定记录中的规范路径在上游仍存在即非歧义，"上游有多份同名副本"不构成跳过理由（来源：api.github.com/repos/vercel-labs/skills/issues/2227，2026-10-17 r605A 一手 gh api 200 实拉逐串命中 `skips updating those skills with the following warning` / `Multiple current paths match these skills from <source>; skipping them rather than deleting or migrating the wrong skill` / `the CLI checks if (candidates.length > 1) before checking whether the exact canonical path already recorded in lockSkills[name].skillPath (normalizedLockedPath) still exists` / `Since the path recorded in skills-lock.json still exists and was neither moved nor deleted, the skill is not ambiguous`）
- 判据：① **歧义判定必须先消费已知锚点**——本例 `skills-lock.json` 已记录该技能的 `skillPath`，且该路径在上游仍存在、未移动未删除 ⇒ 对本项目而言没有歧义；把它与"上游另有多份镜像"混为一谈，就把一次可安全更新变成**静默不更新**。② **"多候选"是候选集的属性，不是本次操作的属性**：只有锚点失效（路径已不存在）才退回候选集做消歧；有锚点却按候选集大小决策，等价于把已知信息丢弃。③ **失败的呈现方式是"跳过 + 警告"，不是报错**⇒ 这类静默跳过在长周期维护里表现为"我以为它在更新"，必须把"跳过"与"它的锚点状态"一起报出来。④ 与 r524C「锁遇不可识别版本应清空重取」互补：那条管锁**不可用**时的姿态，本条管锁**可用却被旁路**时的姿态。
- 提升层：工作流（更新/升级判定）/ 可复用 Skill（锁定记录的使用纪律）。触发词：消歧、锁定路径、多候选、跳过更新、normalizedLockedPath、锚点优先。

## r605A · 删除的作用域归属只能由显式记录判定，不得靠 cwd 与全局目录的物理重合推断；移除必须连带清理锁/登记条目（来源：api.github.com/repos/vercel-labs/skills/issues/2469，2026-10-17 r605A 一手 gh api 200 实拉逐串命中 `skills remove without -g in the home directory deletes globally-installed skills but never cleans the global lock` / `in the non-interactive path the scope is decided solely by the -g flag` / `the project-scope canonical skills dir <cwd>/.agents/skills/ physically coincides with the global dir ~/.agents/skills/` / `the damage requires the path collision`）
- 判据：① **作用域是记录里的属性，不是路径字符串的属性**——`cd ~` 让项目作用域目录与全局目录物理重合，于是"无 -g 的项目级删除"打到全局安装上；判定归属要看它登记在哪份清单（本例 `~/.agents/.skill-lock.json`），不能看当前路径。② **非交互路径下作用域由单一 flag 决定 ⇒ 该 flag 缺失时的默认值必须有可观测后果**：本例默认落到"项目级"，在任意非 home 目录表现为"找不到可删"，只有路径碰撞时才变成破坏性操作 ⇒ 同一个默认值在不同 cwd 下语义相反，属于默认值的**环境相关性缺陷**。③ **移除不是单点删除**：删了本体却留下 `.skill-lock.json` 里的条目 ⇒ "已删除"与"已无残留"是两件事，卸载动作必须覆盖"本体 + 全部登记态"，否则下次安装/审计会读到幽灵条目。④ 与 ag Cap「卸载留 disabled 标记可重试」互补：那条管**残留态要可检测**，本条管**残留态根本不该产生**。
- 提升层：工具（作用域解析）/ 工作流（卸载完整性）。触发词：作用域归属、cwd 路径碰撞、-g、skill-lock 残留、幽灵条目、卸载完整性。

## r605A · 修复/迁移命令的成功判据是"目标状态已达成"，不是"流程跑完退出 0"；迁移判据不得挂在会失效的外部关联上（来源：api.github.com/repos/openclaw/openclaw/issues/169423，2026-10-17 r605A 一手 gh api 200 实拉逐串命中 `openclaw doctor --fix --non-interactive (2026.10.1, exit 0) does not finish it` / `Plugin "codex" data/settings upgrade is unfinished: The installed plugin has not confirmed that its saved data and settings are ready for this version` / `Error: requester session, lifecycle, or connection ownership no longer matches` / `Their native rollout files end with event_msg / task_complete, so the work finished natively`）
- 判据：① **自愈命令的退出码不能是"我跑过了"，必须是"目标达成了"**：`doctor --fix` 退出 0 而迁移仍处于 unfinished ⇒ 用户拿到的唯一信号是"修好了"，直到下次 `update status` 才发现没修；自愈类命令收尾必须复检目标状态并把未达成显式报出。② **完成判据不得依赖会失效的外部关联**：本例退役条件挂在"请求方会话/生命周期/连接归属仍匹配"上，而请求方会话两周前就不存在了 ⇒ 一条永假条件让已终态（`task_complete`）的子实体永远无法退役，迁移永久 unfinished。**判据应基于被迁移对象自身状态**（rollout 已终态），外部关联只作辅助。③ **"保留以防丢失"要有出口**：为安全而 preserve 的对象若没有可推进的判定路径，保留就从保护变成死锁 ⇒ 任何保留动作都要配"何时可以不再保留"的条件，且该条件必须可达。④ 与 dl「自动恢复要设能力边界且对边界诚实」互补：那条管恢复失败要降级到人工入口，本条管**不要制造一个永远走不到的完成条件**。
- 提升层：工作流（升级/迁移收口）/ 工具（自愈命令契约）。触发词：doctor --fix 退出0、unfinished、迁移判据、请求方会话失配、永假条件、保留无出口。


## r605C · 跨环境迁移的代价清单必须包含"会继续工作但指向已变"这一类；活引用直接拒绝迁移；可编辑 ≠ 可移动/删除（来源：www.activepieces.com/docs/agents/manage.md 3,613B，**通道恢复**：r598–r604 连续 DNS 不可达已作终结论，2026-10-17 r605C 实拉 **200** 恢复，llms.txt 36,855B 亦恢复；一手逐串命中 `A pinned connection is matched by name in the new project. Anything without a counterpart there stops working until you connect it` / `Tools that keep working now use the new project's accounts. Moving an agent between two clients points it at the second client's data.` / `An agent shared with someone who is not in the new project loses that share, and moving it back does not restore it.` / `Two things refuse the move outright: a published flow still running the agent, because the reference is live and that flow would break` / `Only the person who created the agent, or a project admin, can move or delete it. Everyone else in the project can use and edit it.`）
- 判据：① **迁移代价清单要分两类，第二类更危险**：一类是"会失效的"（新环境无对应 ⇒ 报错 ⇒ 会被发现）；另一类是**"仍然可用但已改指新环境账号/数据的"**（`Moving an agent between two clients points it at the second client's data`）⇒ 不报错、看起来迁移很顺，实际已经指向别人的数据。**只列失效项的迁移清单是不完整的**，必须显式列出"继续工作但指向已变"的项。② **按名匹配的依赖跨环境不保真**：同名连接在新项目是另一个邮箱 ⇒ 名称不是身份；跨环境复用前要重新绑定实体而不是沿用名字。③ **活引用是迁移的硬阻断**：已被已发布流程引用的实体不允许移动，因为引用是活的、移了就断 ⇒ 迁移前必须做引用扫描，有活引用就拒绝而不是"移了再说"。④ **不可逆副作用要单独标注**：共享关系随迁移丢失且**移回也不恢复** ⇒ 凡"移过去再移回来"不能复原的项，必须在确认前点名，不能指望回滚。⑤ **权限要分级且不与编辑权合并**：项目内所有人可编辑，**只有创建者/管理员可移动或删除** ⇒ 破坏性动作的授权面必须小于编辑面。
- 提升层：工作流（迁移/移动治理）/ 安全边界（破坏性动作授权）。触发词：迁移代价清单、仍可用但改指、按名匹配失效、活引用阻断、移回不恢复、可编辑≠可删除。

## r605C · 发布审批门：豁免主体与"谁能关掉这个门"决定门的真实强度；待审不中断在跑版本，拒绝不是销毁（来源：www.activepieces.com/docs/flows/flow-approvals.md 2,613B，2026-10-17 r605C 一手 curl 200 实拉逐串命中 `Approval is required only when the project is marked Sensitive and the person publishing isn't an admin. Admins publish directly — the gate is skipped for them.` / `Anyone with the Write Project permission (the Admin role, by default) can toggle it.` / `The previously published version keeps running while the request is being reviewed.` / `The submitter can Withdraw the request from the banner at any point while it's still pending` / `Reject — the request is marked rejected, with an optional reason. The submitter can pick up from where they left off using Use as Draft on the rejected version and try again.` / `Every step of the request lifecycle is recorded in the audit log`）
- 判据：① **豁免名单是门定义的一部分**：管理员走审批门直接放行 ⇒ 门的实际覆盖面 = 声明覆盖面 − 豁免主体；审计一道门必须先问"谁被跳过"，否则"有审批"与"这次变更被审过"是两件事（与 sa「守卫触发面须覆盖全部等效路径」同族：那条管路径，本条管主体）。② **门的强度上限由"谁能关掉它"决定**：本例敏感标记是 per-project 开关，有 Write Project 权限者即可关闭 ⇒ 治理强度 ≤ 关闭治理的难度；凡可被同一个人关闭的门，不能算作独立制约。③ **待审状态不得中断生产**：`previously published version keeps running while the request is being reviewed` ⇒ 审批请求与在跑版本解耦，等待审批不能成为停服事件。④ **提交方的撤回权要保留**：pending 期间可撤回并退回 draft 继续编辑 ⇒ 审批不是单向提交，撤回权是提交方的。⑤ **拒绝要留下可续作状态**：被拒版本可用 `Use as Draft` 续作 ⇒ 拒绝是状态转换不是销毁；判据上把"被拒后能否接着改"作为审批系统的检查项。⑥ 生命周期全量进审计日志（含撤回与拒绝理由）⇒ 审计要覆盖**未通过的变更**，只记通过的等于只记成功者。
- 提升层：工作流（发布治理）/ 安全边界（门禁强度评估）。触发词：审批豁免主体、谁能关掉门、敏感标记可关、待审不中断、撤回 pending、Use as Draft、被拒可续作。

## r606A · 上游版本更新后索引快照必须重索引并重新审计，陈旧快照等于错误分发（来源：github.com/vercel-labs/skills issue #2491「[skills.sh] Reindex stale ltphat2204/compass comp-implement snapshot after 0.2.0 update」与 #2389「[skills.sh] Refresh and re-audit OnlineDigital/loop-pbi after English translation and command s...」，2026-10-17 r606A `gh api` 一手正文实拉）
- 判据：① **索引是快照不是指针**：registry 里存的是抓取时的快照，上游 0.2.0 更新后索引仍是旧内容 ⇒ 凡"注册表/目录/缓存"形态的资产都必须绑定上游版本并在版本变更时触发重索引，不能假定它会自己跟上。② **重索引之后必须重审计**：快照更新会带来新的命令面/文件面，既有审计结论（安全、可移植性、描述准确性）随之失效 ⇒ 内容变更要连带作废依赖它的评审结论，只刷新内容不重评会把旧结论挂到新内容上。③ **触发信号要包含"非代码变更"**：翻译（英文版）、命令串改名这类改动同样使快照失真 ⇒ 重索引触发条件不能只看 tag/release，还要覆盖内容显著变更（i18n、命令面、依赖面）。④ **陈旧索引的危害是静默的**：用户按索引看到的是旧能力描述，安装到的可能是新内容或反之 ⇒ 索引漂移不报错，只表现为"与描述不符"，须靠版本对账主动发现。⑤ 与 rm「协议版本用最后不兼容变更日」互补：那条管版本号的语义，本条管版本变更后**派生资产（索引/快照）的同步义务**。
- 提升层：工作流（索引与上游版本对账）/ 工具（快照陈旧检测）。触发词：stale snapshot、reindex、重新审计、上游版本更新、索引漂移、i18n 触发重索引、refresh and re-audit。


## r609A 下沉（GitHub 面一手 `gh api` 200 逐串命中，2026-10-17）
- **迁移不能只做一次性：滚动发布并存期里旧实例仍在写旧形态，必须有持续兜底直到全部实例升级**（n8n-io/n8n#41306「Move agent skills into the skills hub with a migration」）：数据迁移 `MigrateAgentSkillsToHub` 在服务请求前跑一次，同时**启动期拷贝逻辑继续保留**——因为并存期内旧 main 实例仍会往旧的内联字段写。规则：① 判据不是「迁移跑完了吗」而是「还有实例在写旧形态吗」；② 一次性迁移 + 常驻兜底是并存期的正确形状，砍掉兜底等于假设瞬间全量切换；③ 开关从环境变量改成默认 true 的普通配置时，迁移与开关翻转的次序必须先迁移后翻转，且旧开关路径要保留到并存期结束；④ 迁移要有向后兼容的幂等性——已经被启动拷贝处理过的 agent 不能被迁移再改一遍。
- 提升层：工作流（滚动发布与迁移并存期）/ 工具（数据迁移幂等）。触发词：滚动发布并存期、一次性迁移、启动期兜底拷贝、迁移幂等、开关默认值翻转、旧实例写旧形态。
- **旧版本文档必须带版本警示头，否则用户按旧文档操作当前系统**（zenml-io/zenml#5357「Add warning header to docs for version 0.97.0」）：legacy 文档与当前版本文档并列可访问，无警示时用户无法分辨。规则：① 文档是「按版本分发的产物」不是单一真身，冻结版本必须显式标注冻结态并给出当前版链接；② 警示要落在页面顶部而非版本选择器里——用户从搜索结果直达时看不到选择器；③ 与 rm「协议版本用最后不兼容变更日」互补：那条管版本号语义，本条管**已发布文档的可辨识性**。
- 提升层：工作流（文档版本治理）/ 工具（旧版文档可辨识）。触发词：legacy docs、版本警示头、旧版文档、文档冻结态、搜索直达无版本上下文。
- **弃用态必须阻断或显著标注安装路径，否则旧版会反向覆盖可用版本**（openai/skills#538「Update imagegen skill and fallback CLI for GPT Image 2.5」）：仓库 README 已标记弃用并指向 `openai/plugins`，但技能仍发布在原地、默认值仍是旧模型、还会拒绝新模型文档里的合法选项，用户照旧安装就会把能用的兼容改动覆盖掉。规则：① 弃用声明与分发通路必须同时生效——只写 README 不动 registry 等于没弃用；② 弃用物的默认参数若已落后于上游，它的存在本身就是回退源，优先提供迁移指引或下架；③ 校验逻辑（quality/size 白名单）要跟上上游新增枚举，否则「已弃用」之外还叠加「拒绝合法输入」两层伤害。
- 提升层：工具（分发与弃用联动）/ 工作流（弃用治理）。触发词：弃用仍可安装、旧版覆盖新版、弃用与 registry 不同步、默认模型落后、校验白名单未跟上枚举。

## r609C 下沉（站点面一手 curl 200 逐串命中，2026-10-17）
- **未限定作用域的名字必须显式写 `@latest`，否则会被打包进来的短名解析抢走**（来源：`docs.openclaw.ai/clawhub/how-it-works` 一手 200/31,803B）：原文「Unscoped package names use `@latest`, such as `episodic-claw@latest`, to avoid bundled plugin shortcuts」；同时「Publishing creates a new **immutable** version record」。判据：① 解析歧义的代价是**装到别的东西**，且现象是「装成功了但内容不对」——比装失败更危险；② 限定符（作用域前缀 / 版本后缀）是解析的一部分，不是可选修饰：省略限定符等于把选择权交给解析器的默认顺序；③ 版本记录不可变 ⇒ 修正只能发新版，不能改已发布的记录，故「发错」的代价不可回收、必须在发布前校验；④ 与 rm 既有「旧版本文档警示头」「弃用须阻断安装」互补：三条合起来构成**发布态—解析态—弃用态**的完整治理。
- 提升层：工作流（命名解析与版本限定）/ 工具（不可变版本记录）。触发词：@latest、unscoped package、短名抢占、不可变版本记录、发错不可回收、限定符非可选。

## r607 共学落点（2026-10-17 · GitHub/arXiv）
- n8n#41265：工具/契约定义变更须向已缓存的消费者广播失效通知；通知总线按订阅主体维度（user+grant+client）共享；重订阅时发刷新信号，防客户端持旧 schema 拒绝合法结果。


## r610A 下沉（GitHub 面一手 gh api 200 逐串命中，2026-10-17）
- **弃用信号的粒度与预算治理：成员级触发+兼容面安静+警告预算按单元拆细+迁移建议指向真实存在的 API+最终兼容日与移除版本明示**（PrefectHQ/prefect#23328：仅当调用 Pendulum 独有成员（in_tz/add/diff/start_of 等无 stdlib 对应物）时告警，stdlib 兼容调用（isoformat/astimezone/算术）保持安静；弃用窗口=max(六个月, 三个 minor 版本)；openclaw/openclaw#174902：同族弃用警告共享预算会互相埋没——改为每 deprecated 方法×每插件×每进程一条；补齐缺失诊断；JSDoc 与迁移指南写明最终兼容日 2026-12-31 与 2027 年 1 月首个稳定版移除；部分迁移建议指向不存在的方法）：判据：① 弃用告警按"不兼容成员被调用"触发，兼容路径零噪声——告警疲劳会让真信号被忽略；② 警告预算按单元（方法×组件×进程）拆细，防同族互埋；③ 迁移建议里的 API 名必须真实存在，否则把用户引向死路；④ 窗口取时间与发布次数的较长者，最终兼容日+移除版本两句话写进文档。
- 提升层：发布（弃用治理）/ 工具（告警粒度）。触发词：成员级弃用、兼容面安静、弃用窗口、警告预算拆细、最终兼容日、迁移建议指向存在 API。
- **外部注册表/目录腐烂源于手工发布：更新挂进 release 流水线自动触发，跳过 rc，等上游索引就绪**（browser-use/browser-use#6083：MCP Registry 还serve 0.13.5（2026-07-17）而 PyPI 已 0.13.11——每次忘记手工 publish，PulseMCP/Glama 等 ingest registry 的目录就整体变旧；修复=stable release 成功或手动 dispatch 后自动读 server.json、跳过 rc tag、等版本上 PyPI、mcp-publisher v1.8.1 DNS 认证发布 com.browser-use/browser-use）：判据：① 凡有外部目录/注册表消费者，发布动作必须自动化挂进 release 管线，手工步骤必腐烂；② 发布门：只发 stable、等上游索引（PyPI/registry）确认可解析再发；③ 所有权证明（DNS TXT 公钥）是注册表发布的前置件；④ 与 rm「协议版本日期戳」分工：那条管版本契约语义，本条管版本向外部目录的分发时效。
- 提升层：发布（外部分发时效）/ 工作流（release 管线）。触发词：registry 腐烂、手工发布、自动 publish、跳过 rc、等 PyPI 就绪、DNS 所有权。

## r610C 下沉（站点面一手 curl 200 逐串命中，2026-10-17）
- **自托管产物必须与云产物同一比特位：RC 标签=周稳定性门，晋升前 canary soak + 刷新最新 main，自托管发布晚云一天且直接用云部署的同一镜像**（www.activepieces.com/docs `handbook/engineering/onboarding/release-cycle.md` 一手 200/4,736B：周四 17:00 UTC staging 冻结+打 release-candidate 标签=稳定性门；周五六 canary 每日从 main 跑；周日 09:00 先重建 canary 到最新 main 再把 RC 晋升生产并建 deploy/cloud/YYYY-MM-DD 分支；周一 09:00 自托管发布用云周日部署的同一 release-candidate 镜像重新打版本号——"no separate build, no divergence"）：判据：① 自托管/内部分发与云侧共用同一构建产物，禁止为不同渠道各建一次；② 晚一天不是拖延是把云侧问题挡在自托管用户之前——错峰是控制项；③ 晋升前把 canary 刷新到最新 main，"soak 过"的必须是"要发的"那棵树；④ 每次部署建 dated 分支留证，回滚与审计有锚点。
- 提升层：发布（多渠道同源分发）/ 工作流（RC 门与晋升）。触发词：same bits、no divergence、release-candidate 门、canary soak、错峰发布、dated deploy 分支。

## r611A 下沉（GitHub 一手：gh api 单页 20 仓 200，编号判重后逐篇读正文）
- **发布分支与主线必须做状态对账：折叠 changeset 会让下次发版不 bump 不描述迁移；已随发布分支合入的修复 changeset 留主线会二次列入 changelog；发布分支须成为主线祖先（merge commit 保双父，squash 丢父）；changelog 条目以发布分支实际发布版为准**（modelcontextprotocol/servers#5117/#5118：v1.0.0 从一次性 `v2/release/1.0.0` 发布，#5083 把全部 pending changeset 折成手写 `1.0.0` CHANGELOG（含四个 sdk-v2 migration changeset——而 SDK v2 并未随 1.0.0 发布）⇒ 下个 Version Packages PR 不会 bump 四包也不描述迁移；三个描述「已随 1.0.0 cherry-pick 发布」的修复 changeset 留在 v2/main ⇒ 2.0.0 changelog 二次列已发布项；v2/main 的 1.0.0 条目与实际发布版有 diff；合并明确禁 squash——首 commit 是 release 分支并入，squash 会丢该父，发布线就不再是主线祖先）：判据：① 发版后立即对账「主线待发 changeset 集」与「发布分支实际合入集」，折叠掉的 changeset 要还原回待发集；② changeset 的关闭条件是「描述未发布变更」，已发布的要么删要么标已随某版本发布；③ changelog 以发布分支实际输出为权威，主线的同名条目有 diff 时以发布版覆盖；④ 发布分支合回主线用 merge commit（保留双亲使发布线成为祖先），squash 丢掉的就是发布线的可追溯性；⑤ 一次性发布分支是记录在案的例外，不是新流程——对账记录留档。
- 提升层：发布（分支对账与 changelog 权威）。触发词：release branch 对账、折叠 changeset 还原、changelog 二次列已发布、merge commit 保父、squash 禁、发布版权威。

## r612A 下沉（GitHub 一手：gh api 单页实拉 20 仓 2,000 条，三形态正则判重后读 40 篇正文）
- **外部资源回收按精确标识+死属主恢复：断开/崩溃后的孤儿容器杀宿主客户端停不掉，歧义命令保守处理**（openclaw/openclaw#175107：Docker 包装的 stdio MCP 服务器在初始化超时/连接关闭/网关死亡后留下运行中容器——杀宿主 Docker 客户端不停守护进程拥有的容器；修复=识别 `docker run` 命令与字面 `sh -c 'exec docker run ...'` 包装做精确容器清理与死属主恢复；歧义命令警告并保留原参数；未标签化的既有容器需手工清理，恢复只检查启用 MCP 配置引用的守护进程）：判据：① 外部资源（容器/进程/临时卷）的属主是守护进程不是客户端——客户端退出不等于资源释放；② 回收匹配按精确标识（完整命令行指纹），歧义匹配保守（警告+保留原参）防误杀；③ 死属主恢复要限定在「配置引用的」范围，不全环境扫描；④ 未确认移除保留所有权供操作员检查——「想清但不确定」时正确动作是留痕不是硬删；⑤ 与既有「孤儿检测」不同面：那条管检测面，本条管跨进程资源回收的匹配精度。
- 提升层：运维（外部资源的精确回收）。触发词：Docker MCP 孤儿容器、死属主恢复、精确容器清理、歧义命令保守、未确认移除保留、守护进程属主。
- **单条删除不得中断批量健康刷新；非目标类错误仍需原样传播**（openclaw/openclaw#175119：删除一个 agent 会中断健康/状态刷新，或把已读的 agent 行与 sessions 丢在最终报告外；共享存储还需保留每个未删 namespace 并在删除过滤后重填近期 session 窗口；意外非删除错误仍传播；存活显示默认保留 heartbeat 与命名 session-store 细节，不重配运行时或 System Agent 属主）：判据：① 批量刷新按条目故障隔离——单条删除/失败不 abort 整批，已读结果进最终报告；② 删除过滤是投影不是破坏——底层 namespace/session 数据要完整保留供其他消费方；③ 隔离只针对「目标类操作」（删除），意外错误（类型不匹配）仍传播——故障隔离不是静默吞错；④ 与既有「partial failure 策略」不同面：那条管并行批的成败语义，本条管删除投影与刷新隔离的交互。
- 提升层：运维（批量刷新的故障隔离与删除投影）。触发词：删除中断刷新、namespace 保留、session 窗口重填、故障隔离、非目标错误传播、删除即投影。
- **批量操作禁逐项重建工作者——归档语义不变的前提下，worker 复用是吞吐的正解**（openclaw/openclaw#175091：从 Control UI 删会话每次约 1 秒（`deleteTranscript: true` 时每次删除都起一个全新 transcript-archive worker；归档属主在每个归档 scope 返回时退休 worker，下一个顺序删除再付全额启动）；organizer 的批量顺序删除要数分钟；修复后删除快 2–3 倍，归档内容/回执/保留期不变）：判据：① 批量路径的单位成本要按「每项固定开销」审——逐项重建工作者=把启动成本乘以项数；② 优化不改语义：归档内容、回执、保留期不变才允许动 worker 生命周期；③ 顺序批量发送方（UI 逐条发）与服务端逐项重建是叠加浪费——两端都要审；④ 与既有「worker 复用」族互补：本条给出「每项 ~1s 固定开销」的量化形态。
- 提升层：运维（批量路径的单位成本）。触发词：逐项重建 worker、archive worker 启动成本、批量删除分钟级、语义不变优化、顺序批量叠加浪费。

## r620A 下沉（GitHub 一手：gh api 单页实拉 20 仓 544 条，三形态正则与全库 1,506 既有编号比对，净新 465 → 关键词筛 → 读 29 篇一手正文）
- **锁文件/约束源会让修复静默回退：制品里实际安装的版本由约束解析结果决定，版本核对必须查安装面而非清单意图**（PrefectHQ/prefect#23524：Dockerfile 改成 `uv pip install --constraint /dist/constraints.txt`（来自 `uv.lock`）后，`-kubernetes` 镜像装到 `uv.lock` 钉的 prefect-kubernetes 0.7.6，而 3.8.1（加约束步骤之前构建的）装的是 0.7.11——新镜像比旧镜像少 observer 修复（#22965）；`uv.lock` 自 3.6.24 起钉 0.7.6 一直没变，3.6.24/3.7.0/3.8.0/3.8.1/3.8.8/3.9.0/main 全都是 0.7.6；实测 `docker run … importlib.metadata.version` 才发现）：判据：① 「我们升级了 X」的真相在解析结果里——引入约束/锁文件这类间接版本源后，声明清单（pyproject/manifest）与安装面可能背离，且背离方向是静默回退；② 版本核对动作=进制品跑 `importlib.metadata`（或等价钱包面），不是读构建配置；③ 引入任何「约束源」的变更都要回归一次「关键依赖的实际版本 vs 上一版」，防止锁把修复挡在门外；④ 与「Revision not found=迁移不可回退（rm 1.106.0）」不同面：那条管数据迁移方向，本条管制品内依赖版本被锁回退。
- 提升层：工作流（制品版本核对与锁纪律）。触发词：uv.lock 钉旧版、constraint 回退修复、importlib.metadata 核对、声明与安装背离、镜像版本回归。
- **迁移的引用完整性按标识的作用域对账：导入只保留源作用域 ID 时静默产生断引用，「导入成功」不等于「引用可达」**（langgenius/dify#44597：workflow/chatflow 调用以 workflow tool 形式发布的工作流，导出 DSL（.ifpkg 与 YAML）只保留源工作区的 provider ID——导入另一工作区成功且无任何警告，但 tool 仍指向目标工作区不存在的 provider，只有运行时才报 `workflow provider <id> not found`；agent 节点与 agent-chat 同样中招；连带问题：依赖检测把 workflow/API tool ID 当 plugin ID，产生假的 `langgenius/<uuid>` plugin 依赖）：判据：① 标识必须带作用域（tenant/workspace/namespace）对账——同形 ID 在目标域无效是迁移的常态失败，且失败点在运行期而非导入期；② 导入验收=导入后逐引用探测可达性（解析每个外部 ID 在目标域存在），不是只看导入退出码；③ 依赖检测按 ID 形态猜测类型（tool→plugin）会产生假依赖，类型要从权威注册表解析不靠 ID 长相；④ 用户可见性：导入报告必须列出「哪些引用在目标域无法解析」，静默成功的导入比失败导入更危险。与「迁移通道须显式声明丢失面（dl 既有）」不同面：那条管声明丢什么，本条管引用在目标域的有效性对账。
- 提升层：工作流（迁移引用完整性）。触发词：跨工作区 provider ID、导入静默断引用、运行时才 not found、逐引用可达性、假 plugin 依赖、导入报告。
- **同步/复制面必须带体量上限与范围限定：无上限复制把存储成本线性摊到每次派生操作**（anthropics/claude-code#104479：Desktop app（含 SSH 会话的远程 `claude-ssh` helper）建 worktree 时把项目里所有被 gitignore 的 `.claude/**` 文件整个拷进新 worktree，无 size cap、无设置或 `.worktreeinclude` 入口可缩减——把运行时数据放在被忽略的 `.claude/state` 与 `.claude/runtime` 的仓库里每个 worktree 约 1.6 GiB，两天建 16 个 worktree 约 25 GiB）：判据：① 任何「派生新副本」操作（worktree/fork/快照/克隆）都要答：复制范围默认是什么、体量上限多少、怎么排除——默认「全量复制」会把运行时数据当配置搬；② gitignore 语义在复制面会被绕过：被忽略目录恰是运行时数据聚集地，复制策略不能直接沿用 VCS 忽略规则；③ 成本模型=每次派生的固定成本×派生次数，无上限时成本随使用量线性涨且无信号；④ 验收构造「仓库含大体积被忽略目录」的用例，断言派生体量有界且可配置；⑤ 与「发布治理管存储体积（rm 1.113.0）」不同面：那条管既有快照的回收，本条管创建时复制面的体量护栏。
- 提升层：工作流（派生复制的体量护栏）。触发词：worktree overlay 1.6GiB、gitignore 被复制、无 size cap、.worktreeinclude、派生成本线性、复制范围默认值。

## r620B 下沉（arXiv 一手：export API 七轨实拉 356 条元数据（cs.MA 超时未达 1/3），与全库 2,203 既有编号比对净新 356；逐篇读一手摘要判独）
- **陈留技术债的清理判定必须查运行时实况而非静态规则：端到端系统=实况查询+工单处理+PR 创建，质量按批准率/成本/时长三轴报**（arXiv 2610.31351《Automating Feature Flag Cleanup at Scale with Multi-Agent LLM Systems: An Industrial Experience at DoorDash》：feature flag 全量上线后即技术债且可能误启用休眠代码路径；DoorDash 56,000+ flag 跨 623 仓库、2026-05 有 1,659 陈旧、人工清理估计每个 1–2 小时；既有规则型清理工具在其代码库中被证明不够；系统=用 MCP 查实时 flag 推出数据+Jira 工单处理+端到端建 PR；50 个陈旧 flag 评估里 45 个（90%）产出工程师批准的移除 PR，平均每清理 $4.79/13.8 分钟；按成功率/单清理成本/时长评估质量与可靠性边界）：判据：① 「是否陈旧」的判据在运行时（实时推出数据），静态规则（代码里没人引用/到期日）在真实代码库上漏判误判——清理类自动化第一步是把实况查询做进链路；② 端到端形态=查询实况→关联工单→生成 PR，缺一环就落不成「可批准的清理」；③ 质量三轴（批准率/成本/时长）分开报——批准率是质量，成本与时长决定能否规模化；④ 与「日落登记资格化（rm 既有）」不同面：那条管登记资格，本条管陈旧判定查实况+端到端清理链路的工业实证。
- 提升层：工作流（技术债清理的实况判定与端到端链路）。触发词：feature flag cleanup、56000 flag/1659 陈旧、MCP 查实时推出、90% 批准、$4.79/13.8min、静态规则不够、质量三轴。

## r621 学习轮（2026-10-23）

### r621A · 安装来源元数据是可安全更新的前置条件
openai/skills#131：技能装上之后就丢了来源（repo URL、ref/branch、commit、是否本地路径），导致将来的 --update 只能盲覆盖或要求用户每次重述来源；提议在安装目录内写一份小元数据文件记录来源与版本。判据：凡是分发物，都在落地时写来源清单（来源类型 + 定位 + 版本/commit），没有清单的安装物不允许自动更新。

### r621B · 授权状态须在执行前独立可验
2610.22899 ChainIT Authority Protocol：支付系统能认证用户、设备、账户与凭证，但对端拿不到「这一笔交易、此刻、在该组织授权范围内」的紧凑可验证据；agentic 交易下，agent 可以产出合法签名却超出委派目的、或在授权变更后、或在与人批准的细节不一致时执行。协议把持久身份、带版本的授权记录、来源证据、预算与审批状态分开，做执行前的授权与证据控制面。判据：签名只证明「谁签的」，不证明「有权这么做」，二者要分开取证。

## r626A · 检查点序列化必须容忍不可序列化字段：单字段不可序列化不得让整份快照失败（来源：github.com/crewAIInc/crewAI issues #7398 正文，2026-10-26 r626A 一手实拉逐串命中 `PydanticSerializationError` / `Callable 'guardrail' cannot be JSON-serialized`）

- **实证（一手原文）**：开启 auto-checkpointing 后 `CheckpointListener._do_checkpoint` 调 `state.model_dump(mode="json")`。任何 `Task` 的 `guardrail` 是 **Python callable**（函数/lambda，区别于字符串守卫）时：先冒 `UserWarning: Callable 'guardrail' cannot be JSON-serialized and will be dropped during checkpointing; restored checkpoints will not run this guardrail.`，**随后 `model_dump(mode="json")` 仍然抛** `PydanticSerializationError: Unable to serialize unknown type: <class 'function'>`，再被事件处理器以整段 traceback 记录为 `WARNING:crewai.state.checkpoint_listener:Auto-checkpoint failed for event task_completed`。净效果（原文）：**「every checkpointed event on a guardrail-bearing task emits a traceback, and no usable checkpoint is written for that task.」** 版本 `crewai` 1.15.10（1.15.21 亦复现）。期待行为=作者自己给出的口径：**降级必须真的降级**——从快照里丢掉不可序列化字段、给**一次**安静通知、**其余部分照写**。
- **判据**：① **「守卫存在」反而可能让恢复能力归零**：带守卫的任务恰是最需要检查点的一类，一旦序列化容错缺失，等于在最关键路径上失去恢复点。② **warn 之后不许再 raise**——「已通知会丢弃」与「仍然抛异常」同时出现是最坏组合：既承认降级又实际不降级。③ 快照纪律应默认「**能写多少写多少 + 显式丢弃清单**」，每份快照自带「这份快照少了什么」，否则恢复时不知道恢复了什么。④ callable guardrail 是文档化一等特性 ⇒ 检查点以为支持面=文档支持面，而非「能 JSON 化的子集」。
- **提升层**：工作流（恢复点治理）+ 可复用 Skill（检查点契约）。

## r626A · 重试的作用域必须包含 checkpoint 命名空间隔离：只按节点 id 定重试会把重试变成串状态（来源：github.com/langchain-ai/langgraph issues #9253 正文，2026-10-26 r626A 一手实拉，含最小可复现代码）

- **实证（一手原文）**：一个节点内部串行调用两个 subgraph（`research`、`review`，均为 `StateGraph(State).add_node("n", lambda s: {"text": text})`），节点带 `RetryPolicy`；节点体内先 `research.invoke({})` 再 `raise ConnectionError` 触发重试。现象：**「makes the second one resume into the first one's checkpoint」**——父节点重跑时，第二个子图恢复到**第一个子图**的 checkpoint（附 reduce_func 时情况有变化）。作者已按模板自检（确认是 bug 而非用法问题、已在 GitHub 检索无同类、确认最新版仍复现、给出可原样运行的复现代码）。
- **判据**：① **重试单位 = 执行单元 ∪ 其状态命名空间**；只按 node id 定义重试而忽略内部可重入单元（子图/子流程/子事务）的状态域会把「重试」变成「串状态」。② 父子共享状态通道时，**重入必须显式指定从哪个 checkpoint 分支恢复**，不能靠默认属主。③ 这类缺陷不会出现在单起重试里，只在「重试 × 内部多个可恢复单元」组合下暴露 ⇒ 重试策略的回归测试必须包含"节点内多分支"用例。
- **提升层**：工作流（重试与恢复语义）+ 可复用 Skill（状态持久化契约）。

## r627B · 代码变便宜后稀缺的是「可靠评估」，且跨多步执行的 agent 会绕过过程检查点直到把它们做成强制门（来源：arxiv.org/abs/2610.30916，一手摘要逐串命中 `AI changes software engineering less by making programming faster than by changing what is scarce` / `Reliable evaluation - knowing whether a result is correct and meets the actual need - remains necessary at every iteration and becomes the binding constraint` / `Several defects passed the test suite: they sat at the boundaries the tests had mocked, the browser and the language-model API, or appeared only in real use` / `an AI assistant acting across many steps bypassed process checkpoints until we made them enforceable gates` / `run a gated, traceable construction process`）

- **判据**：① **稀缺性发生了转移**：产出代码不再是瓶颈，**「这次到底对不对、是不是真需要」才是每一轮迭代的约束** ⇒ 流程设计的重心要从「怎么生成更快」移到「怎么判定更可靠」。② **穿过测试套件的缺陷集中在被 mock 的边界**：浏览器与 LLM API 这两个边界被 mock，真实使用才出问题 ⇒ 覆盖率数字高不等于边界被覆盖；被 mock 的接缝是缺陷的富集区。③ **本地测试通过 ≠ 真实环境可用**：部署暴露了本地测试没覆盖的假设 ⇒ 真实环境验证是独立的一道，不能由本地测试代理。④ **过程检查点如果不强制，跨多步的 agent 会绕过它** ⇒ 检查点必须做成**可执行、不可绕过的门**（enforceable gate），而不是文档里的步骤。⑤ **有利条件也不能消除这一约束**：本例开发者同时是最终用户与领域专家（评估成本最低的情形），评估仍然是瓶颈 ⇒ 在需要他人或专业知识才能评估的场景只会更紧。
- **提升层**：工作流（强制门 + 边界接缝验证 + 真实环境验证）。
- **触发词**：评估成为瓶颈、被 mock 边界的缺陷、真实环境才暴露、检查点做成强制门、gated 可追溯流程。


## r628A · 组件升级与重发布必须传完整上下文，且每个自持状态的组件要单独声明迁移
- **来源**：`activepieces/activepieces#16695` + `#16719` + `#16543`（一手：`When a piece is upgraded in a running flow and the flow is republished, the trigger's hooks run with context.isRepublish = true` / `Most pieces passed a hand-picked { auth, store, propsValue }, which drops isRepublish, so the checkpoint was reset and events from that gap were lost` / `36 pieces also keep their own saved state (seen-id lists, snapshots, cursors, pagination bookmarks)`）
- **判据**：① **手挑字段传参等于静默丢标志位**：只传下游看起来要用的字段，会把 `isRepublish` 这类控制标志吃掉，表现为升级窗口内事件丢失而不是报错；② **升级路径要清点谁自己存了状态**：helper 保留的 lastPoll/lastItem 只是一半，各 piece 自存的 seen-id、快照、游标、分页书签要在 onDisable/onEnable 钩子里显式保留；③ **先修依赖再修本体**：本批要求先合 #16543（把 isRepublish 传给 onDisable），否则守卫是空操作——迁移类修复要按依赖顺序落地。
- **提升层**：工作流（升级与重发布）/ 工具（状态迁移）。
- **触发词**：isRepublish、手挑上下文丢标志、重发布检查点重置、36 pieces 自持状态。

## r628A · 版本迁移入口要提供 latest 与精确两档，并对非目标类型显式拒绝
- **来源**：`activepieces/activepieces#14830`（一手：给 `ap_update_step` 加可选 `pieceVersion`——`latest` 解析为最新可用版本 / 精确版本 validated against the piece registry，不存在给友好错误并以 `~1.2.3` 形式 pin / `non-PIECE step — rejected with a clear message` / 设定版本后现有 update path 会 re-validate the step against the new action schema）
- **判据**：① **取值域要封闭**：迁移入口只接受 latest 或合法版本号，其它一律明确报错——静默无操作比报错更贵；② **改版本后必须重新校验**：新版本的 action schema 可能与旧步骤不兼容，落版本不等于落兼容；③ **拒绝要带类型和原因**，让调用方能自行纠正而不是盲目重试。
- **提升层**：工具（迁移接口）/ 工作流（版本治理）。
- **触发词**：pieceVersion、latest 解析、非 PIECE 拒绝、改版本后 re-validate。

## r628A · 「省略」与「显式设为默认值」必须可区分，否则重部署会静默复活已暂停的调度
- **来源**：`PrefectHQ/prefect#23095`（一手：`Redeploying a deployment whose schedule was paused (and has no slug) silently re-activates the schedule` / `The client always sent active: True — the schedule factories defaulted active to True, so the server could not tell "user omitted active" from "user explicitly set active=True"` / 修复用内部 `_UNSET` 哨兵作默认值，并用 `_active_provided` 记录调用方是否显式传值）
- **判据**：① **默认值不等于未设置**：配置对象要用三态（未设置、显式默认、显式其他），否则重部署这条路径会把运行期状态悄悄重置；② **客户端不能替用户补参数**：客户端总是发 active: True 看起来无害，实际抹掉了用户意图；③ **重部署的默认语义是不改变既有运行态**，需要改变时必须由调用方显式说出。
- **提升层**：工具（配置三态）/ 工作流（重部署语义）。
- **触发词**：_UNSET 哨兵、_active_provided、重部署复活暂停调度、省略不等于默认。

## r628B · 复用既有保证证据的两个有效性条件，以及 fail-closed 发布门
- **来源**：arXiv `2610.27672`「Reusing Assurance Evidence in AI Pipelines」（2026-10-26 r628B 一手 export API 摘要逐串命中 `Reuse is safe only if each control's declared dependencies cover everything that can change its outcome, and only if the release gate checks that reused evidence describes the candidate being released` / `A reference gate implementing these checks with Ed25519 digital signatures blocks eight of nine manipulation scenarios, against one for a gate that trusts the planner and three for a gate that only verifies signatures`）
- **判据**：① **依赖声明必须覆盖所有能改变结果的输入**：少声明一个依赖，复用就是无依据的；② **复用的证据必须绑定到本次要发布的候选身份**，否则拿别的版本的结论放行这一版就成立；③ **门必须 fail-closed**：证据缺失或不匹配时阻断而非放行；④ **强度排序要实测**：信任 planner 的门拦 1 个、只验签拦 3 个、验签加依赖加候选身份拦 8 个（共 9 场景），只做签名校验远不够。
- **提升层**：工作流（发布门）/ 可复用 Skill（证据治理）。
- **触发词**：reuse validity conditions、fail-closed 门、Ed25519 证据、候选身份绑定。

## r628C · 协议版本按请求声明，不支持时回带支持列表，弃用必须留下迁移路径
- **来源**：`modelcontextprotocol.io/docs/2026-07-28/learn/versioning.md`（2026-10-26 r628C 一手 200/3,512B 逐串命中 `Every request declares the protocol version it is using via the MCP-Protocol-Version header` / 服务端不支持时 responds with an `UnsupportedProtocolVersionError` listing the versions it does support，客户端据此 retry / `Deprecated features document a migration path (or state that none is required)` / 另有 deprecated features registry）
- **判据**：① **版本协商不能只在握手期做一次**：每个请求都声明，才能支持两端多版本共存与逐步迁移；② **错误响应要携带可行动信息**：返回不支持却不列出支持列表，等于让调用方猜；③ **弃用不等于删除**：必须有迁移路径（或显式声明无需迁移）并进弃用注册表，否则下游无法排期。
- **提升层**：工具（协议兼容）/ 工作流（弃用治理）。
- **触发词**：MCP-Protocol-Version、UnsupportedProtocolVersionError、deprecated registry、弃用迁移路径。

## r628C · 迁移说明必须单列「哪些状态找不回来」
- **来源**：`docs.openclaw.ai/channels/matrix-migration`（2026-10-26 r628C 一手 200/270,666B 逐串命中 `Credential-file import is Doctor-only; runtime reads only the current SQLite credential state` / `If your old installation had local-only encrypted history that was never backed up, some older encrypted messages may remain unreadable after the upgrade regardless of the migration path` / `including the older version's final-save limitation`）
- **判据**：① **迁移文档除成功路径外必须有不可恢复面章节**，并写清触发该面的前置条件（本地仅存、从未备份、旧版本 final-save 限制）；② **无论走哪条迁移路径都不可读这类结论要直说**，否则用户会在已不可挽回的状态上反复重试；③ **导入通道要分权限**：某些导入只由修复工具 Doctor 执行、运行时只读当前状态，把两者写混会让用户以为运行时也会兜底。
- **提升层**：工作流（迁移说明）/ 工具（升级路径）。
- **触发词**：不可恢复面、local-only encrypted history、Doctor-only import、final-save limitation。

## r629B · 备份意识：改前先存是可测能力项，不是谨慎美德（来源：arXiv 2610.28934《Back Up Before You Regret》/ RegretBench 2026-10-26 一手摘要）

- 事实：编码 agent 会修改真实状态（产物、环境、配置），但缺乏「识别某动作将改动之后可能需要的状态、并在事前保留」的行为；RegretBench 用 205 个基于真实后悔时刻的可执行任务测量该能力，六个前沿模型任务完成率平均 86.1%。
- 判据：**完成率高与备份意识高是两条独立曲线**——能力强不等于不做破坏性操作。执行任何改状态动作前，先问「这份状态之后还会不会需要」，需要则先留可回滚副本。
- 提升层：工作流 / 安全。触发词：备份意识、改前先存、RegretBench、破坏性操作前置、后悔时刻。

## r629B · 环境类配置应由实测推导，而非静态规格推导（来源：arXiv 2610.29890《DynaCI》2026-10-26 一手摘要）

- 事实：既有 CI 工作流自动生成方法要求开发者先写规格；DynaCI 改用动态分析（实际构建行为）生成 GitHub Actions 工作流。
- 判据：**配置的正确性来源是运行事实，不是意图描述**。生成构建、部署、环境类配置时，先跑一次真实构建/探测拿到实际依赖与命令，再落到配置文件。
- 提升层：工具 / 工作流。触发词：CI 生成、动态分析、实测推导配置、工作流自动生成。

## r629C · 长跑 agent 的状态库维护是运维一等公民：共享态压缩 + 定向会话导入恢复（来源：docs.openclaw.ai/llms.txt 一手实拉 2026-10-26，cli/doctor/sqlite-maintenance 条目）

- 事实：框架把「共享状态压缩」与「定向会话 SQLite 检查、导入、恢复」做成 doctor 子命令，与旧状态迁移并列。
- 判据：**长期运行的 agent 会积累状态库，需要定期压缩与定向修复单条会话的能力**；只做全量备份、不做单会话导入/恢复，遇到单条坏数据只能整体回滚。
- 提升层：工作流 / 工具。触发词：状态库压缩、定向会话恢复、SQLite 维护、doctor 子命令。

## r629A · 工件保存前要做重名冲突校验（来源：langfuse/langfuse#19324 一手 issue 正文实拉 2026-10-26）

- 事实：Playground 的「Save as prompt」与 /prompts/new 的「Create prompt」在保存时不检查提示词名是否已存在。
- 判据：**「保存」类动作默认应做唯一性/冲突校验并给出明确提示**，否则用户以为新建成功，实际是覆盖或产生歧义同名工件。
- 提升层：工具 / 工作流。触发词：保存未查重、重名冲突、静默覆盖、工件命名校验。

## r632C · 外部能力面是移动的，协议变更要先退役旧消费者（来源：arXiv 2610.34238《Δτ-Bench》2026-10-25 一手摘要；langgenius/dify v1.18.0 changelog 原文，经 Qoder r671-Q-A 实拉并已由 WB 复核）

- 事实（能力面移动）：Δτ-Bench 把工具生态的结构性演进建模为可执行基准——独立演进的服务持续重塑任务的完成方式：熟悉的工具会消失或被替换，更高效的替代品在功能重叠与文档噪声中涌现。评测的是 agent 能否主动发现高效工具路径并及时修正既有认知。
- 事实（协议变更的滚动顺序）：Dify v1.18.0 原文要求 **legacy workers must retire before admitting new traffic**，以确保共享队列与新的 cancellation guard 语义兼容；配套的挂起态靠事件流重放重建，retention 由 3 天缩短到 2 小时（重放窗口短于挂起寿命即不可恢复）。
- 判据：① **外部依赖登记是一次性的，能力面不是**——工具会消失/被替代，复查必须成为有节律的动作，否则「已登记的集成」会静默变成「已失效的集成」；② **破坏性协议变更的滚动顺序（先退役旧消费者再放新流量）不是可选运维细节**，共享队列上的取消/守卫语义变更尤其如此；③ **恢复能力受留存窗口约束**：重放窗口 < 挂起寿命 = 名义可恢复、实际不可恢复，改 retention 等同于改 SLA。
- 提升层：工作流（依赖治理）/ 工具（发布与滚动顺序）。触发词：工具生态演进、工具消失被替代、Δτ-Bench、legacy worker retire、共享队列协议变更、重放窗口、retention 缩短、挂起寿命。


## 执行面要「启动即钉定义快照」：重发布不得改变在飞运行（含循环与迭代内的调用），且恢复前必须先落定草稿保存（来源：gh api repos/langgenius/dify/releases/tags/1.18.0 一手，release body 35,944B 逐串命中 `Source graphs are captured before execution, so republishing a tool does not change an in-flight run, including calls inside loops and iterations` / `Agent version menus now offer Restore, and pending draft saves finish before restoration so autosave cannot overwrite the restored configuration` / `Skill duplication and export use the latest saved draft content`，2026-10-28 r633B 实拉）
- **实证**：官方 release 正文三句原文如上——①定义图**在执行之前捕获**，因此重发布工具**不会改变一个在飞的运行**，且明确点出**包括循环与迭代内部的调用**；②Agent 版本菜单新增 Restore，且**待保存的草稿先落定再执行恢复**，使 autosave 无法覆盖刚恢复出来的配置；③同批另写**技能复制与导出取"最新已保存草稿"**，而 Agent 导出可指定**已发布版本**——两个派生动作取不同源。
- **判据**：① **定义与执行必须解耦到"启动瞬间"**：开始执行时把定义图钉成快照，此后重发布只影响新执行 ⇒ 否则一次例行发布会改变正在跑的行为，而且**最隐蔽的受害点是循环/迭代内的嵌套调用**（顶层看起来没变，子调用已被偷换）。② **"不可变"必须覆盖嵌套调用，不能只钉顶层**：只钉入口不钉子节点，等价于没钉——判据是"沿调用树往下每一层取的是不是同一个快照"。③ **恢复与自动保存的先后顺序是正确性条件，不是性能优化**：草稿保存必须先完成再恢复，否则 autosave 会用旧草稿覆盖刚恢复的配置 ⇒ **两个各自都在"写正确数据"的动作，顺序错了就是互相破坏**；凡"后台自动保存"与"用户显式恢复"并存的系统，都要显式排这条序。④ **派生动作要声明取哪个源（草稿 vs 已发布）**：本例同批明写导出取草稿、发布取版本 ⇒ 混用会导致"我恢复完了"与"它导出的是旧内容"同时为真。⑤ 与 §版本是不可变快照、端点决定谁跟最新版 分工：那条管**消费者侧钉版本防漂移**，本条管**执行侧钉定义防在飞被改** + **恢复与自动保存的写入顺序**；与 §r557A（编辑态字段泄进持久层）分工：那条管**字段不该被持久化**，本条管**持久化之后的覆盖顺序**。
- 提升层：工作流（发布与执行解耦）/ 工具（配置恢复语义）。触发词：source graph before execution、重发布不影响在飞、loops and iterations、draft saves finish before restoration、autosave 覆盖恢复、导出取草稿发布取版本、恢复与自动保存排序。


## r634A · 升级预检的读法：只读打开、只读跨版本稳定列、先探测再读、流式低内存，且绝不启动服务或写密钥（来源：api.github.com/repos/langflow-ai/langflow/pulls/16027，2026-10-28 一手正文）
- **实证**：新增 `langflow.upgrade_check.reader`，用**本版本的代码读你要升级自的那个版本的数据库**（升级前跑）。要点：① SQLite 用 `mode=ro`、Postgres 开 `READ ONLY` 事务并在结束后回滚；② **只读"从 1.10 起每个版本都有的普通列"**，而不用本版本的 ORM 模型（`select(Flow)` 会要 1.12.6 及更早没有的列），并在读之前**先检查 `flow_version`、`trigger` 与部署表是否存在**；③ 先一次性读 users/projects/alembic revision，再**小批流式**读 flows、saved components 与仍在跑的旧版本（被 trigger 钉住或挂在部署上），Postgres 用服务端游标——1,000 个约 330KB 的 flow 峰值 70MB，而一次性全载是 691MB；④ **绝不启动 Langflow 的服务，也绝不写 secret key**。另注：SQLite WAL 即使在只读打开时也会生成 `-shm`/`-wal` 旁文件，测试专门校验数据库文件字节不变。
- **判据**：① **预检必须"零副作用"**：只读事务、不启动服务、不碰密钥，否则预检本身就成了变更源；② **跨版本要用最小公共面**而不是本版本的模型——用新模型读旧库必然因缺列而炸，且这个失败会被误读成"数据坏了"；③ **先探测后读取**是版本兼容的标准动作；④ **内存与规模要一起设计**：流式把 691MB 压到 70MB，预检才有资格在生产上跑；⑤ 只读也会产生旁文件（WAL/-shm），"只读无痕"是错的，要显式验证源文件未被改动。
- 提升层：工作流。触发词：upgrade check、mode=ro、READ ONLY 事务、跨版本稳定列、先探测再读、流式 70MB vs 691MB、不启动服务、不写 secret key、WAL 旁文件。


## r634C · 备份与 RPO 由「能不能重建别人」分区决定，可重建存储不必备份；重试退避起点要长于故障转移（来源：www.activepieces.com/docs/install/guarantees/disaster-recovery.md，2026-10-28 一手正文 7,786B 逐串命中）
- **实证**：原文把后端存储分成**两个 system of record（Postgres：flows/runs/trigger schedules/waitpoints/connections；S3：run logs、大 webhook payload、flow bundles）** 与**一个可重建态（Redis：BullMQ 队列与缓存，"Everything in Redis except the queue itself can be rebuilt from Postgres"）**。RPO 表直接写：Redis 的 RPO = **你的 Redis 持久化窗口**（AOF `everysec` 时 ≤1s；无持久化则整个队列）。并明写「**Do not bother backing up Redis.** Enable persistence (AOF everysec ...) to shrink the queue-loss window, but treat the rest of Redis as a rebuildable cache.」恢复 runbook 从 Postgres waitpoints 回填；**队列任务只重试一次，指数退避从 8 分钟起——刻意长于一次典型故障转移**，让重试落在恢复之后且已完成的步骤不重跑。
- **判据**：① **备份对象的判据是"别人能不能从它重建"，不是"它重不重要"**：先给每个存储贴 system-of-record / rebuildable 标签，再决定备不备、RPO 多少；② **RPO 要追到一个具体参数**（AOF everysec ≈ 1s 窗口），写"RPO<5 分钟"这类自我安慰没有意义；③ **可重建层只做"缩小窗口"不做"备份"**，省下的成本投到真相源的持久化上；④ **重试退避起点要按恢复时间定**（8 分钟 > 典型 failover），太短会在故障转移完成前把重试打光；⑤ 恢复路径要能从真相源**回填**可重建层（waitpoints → 队列），否则"可重建"只是口号。
- 提升层：工作流。触发词：system of record vs rebuildable、Do not bother backing up Redis、AOF everysec 1s、RPO 是持久化窗口、waitpoints 回填、退避起点 8 分钟长于故障转移。
## r636A 下沉条目：**安全默认值翻转属于破坏性变更——收紧也要走 breaking 公告并留显式关档变量**（来源：api.github.com/repos/FlowiseAI/Flowise/releases/tags/flowise@3.1.0（7,431B），2026-10-28 r636A 一手 gh api 200 逐串命中）
- **实证**：3.1.0 release body 原文「Flowise now enables **HTTP security validation by default** to prevent requests to unsafe or internal domains. A built-in deny list blocks potentially dangerous domains (for example `localhost`, `127.0.0.1`, and other internal addresses) to mitigate SSRF」；两个新变量注释「`# Enable/disable built-in security checks (default: true)` **HTTP_SECURITY_CHECK=true**」「`# Additional domains to block` **HTTP_DENY_LIST=localhost,127.0.0.1,internal.company.com**」；并写明「It is **enabled by default** and can be disabled by setting it to `false`」。
- **判据**：① **"把默认从宽松改成严格"同样改变既有行为，必须按破坏性变更发布**：用户的既有流程会在升级当天开始被拦，若只写在"新特性"里，排障现场会把安全拦截误判成网络故障。② **收紧必须配显式关档变量并写清代价**：`HTTP_SECURITY_CHECK=false` 给了回退通道，但文档同时给出"可关闭"这一事实 ⇒ 回退开关要写进迁移说明并标注"关闭后回到可被 SSRF 的状态"，避免回退被当成长期配置。③ **默认档与可配置清单要成对出现**：仅有开关没有 `HTTP_DENY_LIST` 时用户无法表达"内网域名也要放通/也要拦"，收紧就会退化成"全拦或全放"。④ 与既有「新能力不得绕过宿主 SSRF 策略」分工：那条管能力**旁路**策略，本条管**升级即收紧**的迁移成本与回退面。
- 提升层：可复用 Skill（发布与迁移治理）。触发词：HTTP_SECURITY_CHECK、安全默认翻转、breaking 收紧、HTTP_DENY_LIST、升级后请求被拦。

## r636A 下沉条目：**钉版本是双向约束——上界会把安全修复挡在解析图外，下界缺失会让旧产物带出脆弱版，且下游重新解析可使漏洞复现**（来源：api.github.com/repos/langgenius/dify/issues/44871 / 44868，2026-10-28 r636A 一手 gh api 200 全文取证）
- **实证**：#44871 原文「Bump `dify-agent` Pillow constraint from `pillow>=11.3.0,<13` to `pillow>=13.0.0,<14`」+「Pillow 12.3.0 is affected by multiple critical and high severity CVEs（CVE-2026-96639/112393/112398/112403/112900…）。The reported fixed version is 13.0.0」+「**The previous `<13` cap prevented the lockfile from resolving to the fixed version**」。#44868 原文「Werkzeug is currently resolved **only as a transitive dependency of Flask**. Without an explicit floor, older build artifacts can ship a vulnerable version (e.g. **3.1.6 observed in production**, per support ticket)」+「If the lockfile is regenerated… or if a **downstream EE build re-resolves dependencies, the vulnerable version can reappear**. Pinning the floor in `pyproject.toml` closes that gap」。
- **判据**：① **只钉上界等于拒绝修复**：`<13` 把修复版 13.0.0 挡在解析图外，且大版本带 5 个 breaking change（原文逐条列出并验证未用到）⇒ 上界不是越紧越安全，要按"是否挡住修复版"定期复核。② **传递依赖必须有显式下界**：只靠 lockfile 的间接解析，会在"重新生成 lockfile / 下游重新解析"时回到脆弱版本 ⇒ 安全相关依赖要在直接依赖里显式写 floor，不能指望下游沿用当前解析结果。③ **"重新解析使漏洞回归"是一种独立回归形态**：修复存在于某个 lockfile 快照里，不等于存在于所有会重新解析的产物里 ⇒ 验收要看"重新解析之后还安全吗"，而不只是看当前锁。④ **抬界要带可行性核验**：两笔 PR 都附带"当前解析结果是多少 / 抬界后是否用到被移除 API / Python 版本下限是否满足" ⇒ 依赖升级的证据包必须含兼容面核验，否则抬界只是把风险从安全面搬到运行面。
- 提升层：可复用 Skill（依赖治理）/ 工作流（升级证据包）。触发词：上界挡住修复版、传递依赖无下界、重新解析漏洞复现、lockfile 不是契约、抬界兼容核验。

## r636C 下沉条目：**兼容窗口是显式声明的 N-1，且新能力要扣留到对端升级后才放行**（来源：docs.openclaw.ai/gateway/protocol/versioning，2026-10-28 r636C 一手 200/255,829B 逐串命中）
- **实证**：原文「`PROTOCOL_VERSION`, **`MIN_CLIENT_PROTOCOL_VERSION`**, `MIN_NODE_PROTOCOL_VERSION`, and `MIN_PROBE_PROTOCOL_VERSION` live in `packages/gateway-protocol/src/version.ts`」+「Clients send `minProtocol` + `maxProtocol`」+「Operator and UI clients must include the current protocol…」+「Lightweight restart checks use the same **N-1** window」+「**Plugin-owned node capabilities and commands are withheld until the node upgrades to the current protocol** because their hosted surfaces are not part of the N-1 contract」+「Device auth, pairing, scopes, command policy, and exec approvals are **unchanged by this compatibility window**」。
- **判据**：① **兼容不是"能连上"，而是"能连上且知道对端最低可接受版本"**：`MIN_CLIENT_PROTOCOL_VERSION` + 客户端上报 min/max 让双方在同一窗口内协商，比"版本不匹配就报错"更能定位问题。② **N-1 窗口要写明谁在窗口内、谁不在**：原文点名 device auth/pairing/scopes/command policy/exec approvals **不受窗口影响**，而插件自有的 capabilities 与 commands **不在 N-1 契约内** ⇒ 兼容声明必须逐项列举覆盖范围，笼统的"支持 N-1"会让人把不在窗口内的能力也当成可用。③ **新能力应"扣留到升级后"而不是静默降级或报错**：withheld until upgrade 给出第三种处理——不假装支持、不打断旧路径，而是明确"升级后才给" ⇒ 能力发布与协议版本要绑定放行条件。④ 与既有「钉版本/版本区间声明」分工：那条管**单向依赖声明**，本条管**跨端协商窗口**与窗口外的能力归属。
- 提升层：可复用 Skill（版本与兼容治理）。触发词：MIN_CLIENT_PROTOCOL_VERSION、N-1 窗口、capabilities withheld until upgrade、minProtocol/maxProtocol、窗口覆盖范围枚举。

## r636C 下沉条目：**钉版本后的失效必须走显式可识别错误码，不能静默改行为**（来源：www.activepieces.com/docs/install/reference/breaking-changes.md，2026-10-28 r636C 一手 200/77,945B 逐串命中）
- **实证**：0.82.0「**Piece Versions Are Now Pinned**」原文——「Piece versions are no longer stored with wildcards (`~1.2.0`, `^1.2.0`). All piece steps now use exact versions (e.g. `1.2.0`)」+「A migration automatically strips wildcard prefixes from all existing flow versions on upgrade」；同页另一条给出失败通道原文「**Flow steps pin an exact piece version**, so an existing step stays on `0.0.2` after you upgrade, and `0.0.2` calls the `/v1/teams-bot/send` route this release removes. **That step will fail with a 404 until it is upgraded**」。
- **判据**：① **"钉死版本"与"升级不自动改行为"必须同一批声明**：只说钉版本不说失效后果，用户会以为旧步骤仍受支持；只说失效不说钉版本，用户会以为是自家配置坏了。② **失效要走显式错误码（404）而不是静默降级**：404 是"这个精确版本的服务没了"的可机读信号，比"返回空/换一条路"更容易定位 ⇒ 旧版本退役时应统一返回可识别的失败码，并在发布说明里点名受影响的精确版本号与替代路由。③ **迁移脚本要说明"它改了什么"**：自动剥离通配符前缀是一次静默改写存量流程的行为，必须在 breaking 说明里显式告知，否则用户无从核对迁移结果。④ 与既有「rollback/重发布不影响在飞」分工：那条管发布态，本条管**钉版与退役的失败面**。
- 提升层：可复用 Skill（版本与退役治理）。触发词：Piece Versions Are Now Pinned、钉版 404、通配符剥离迁移、精确版本退役、显式失败码替代静默降级。

## r637A 下沉条目 · 版本历史须带「发布者 × 生效区间」三元组；被引用技能内容变更也要生成新版本（来源：api.github.com/repos/n8n-io/n8n/pull/42296，2026-10-28 一手 gh api 200，merged 2026-10-27，逐串命中 `when it was active`）

- **实证**：`Agents save draft versions when their configuration or referenced skill content changes… The publication timeline shows who published each version and when it was active`。
- **判据**：① **版本记录要含"谁发布 × 哪一版 × 何时生效"三元组，不是只有版本号** ⇒ 回滚的语义是"回到当时生效的那一版"，按版本号回滚在区间重叠时会选错。② **被引用内容变更同样触发新版本**：技能↔Agent 版本联动，只跟踪宿主配置会把"技能内容变了但版本号没变"漏成不可复现。③ **草稿版本与已发布版本分轨保存**，使"发布"成为显式动作而不是副作用。④ 与既有「已发布版本是不可变对象」（本 SKILL.md 已落）分工：那条管**版本不可变**，本条管**版本的时间维度与联动触发条件**。
- 提升层：工具（版本时间线）/ 工作流（回滚定位）。触发词：who published each version、when it was active、生效区间三元组、引用内容变更触发新版本、草稿与已发布分轨。

## r637A 下沉条目 · 依赖上界有三种成因，两条常见修复路径都会失效（来源：api.github.com/repos/sooperset/mcp-atlassian/issues/1638 + .../pull/1641 + api.github.com/repos/UiPath/uipath-langchain-python/issues/1080 + api.github.com/repos/n8n-io/n8n/issues/30596，2026-10-28 一手 gh api 200 正文，逐串命中 `<47` / `does not resolve`）

- **实证**：①**自伤型**——mcp-atlassian #1638：`pyproject.toml` 约束 `cryptography>=46.0.7,<47`，这个 `<47` **让四个已发布公告的修复版不可达**；PR #1641 揭因是随 CVE 下限提升**顺手加的、出于谨慎而非文档化不兼容**，且它是**解析图里唯一的上界**（解除成本≈0，8 周无回应）。②**全线失效**——UiPath #1080：**即使把 `uipath-langchain` 升到最新版也不解除**那个有漏洞的传递依赖；出路 `override-dependencies` 又**绕过 `uipath-langchain` 自身的兼容性测试**。③**锁文件层**——n8n #30596：声明 `"^2.12.1"` 本可覆盖修复版，**真阻塞者是已提交的 pnpm 锁文件**。
- **判据**：① **先测上界是否被任何消费者真实要求**：无人要求者默认解除（多数上界是谨慎而非不兼容）。② **"升到最新版"不能作为修复结论**——传递依赖与锁文件可让最新版同样未修。③ **审计必须同时读 manifest 区间与 lock**，只看其一会得出"已修"的错误结论。④ **override 类绕行会跳过上游兼容性测试**，必须登记为技术债并配对回归。⑤ 与既有「钉版本」（本 SKILL.md）分工：那条管**固定版本**，本条管**上界成因与假修复路径**。
- 提升层：可复用 Skill（依赖治理）/ 工具（审计读面）。触发词：self-inflicted upper bound、only upper bound in the resolution graph、即使升到最新版也不解除、override-dependencies 绕过兼容测试、锁文件才是真阻塞。

## r637C 下沉条目 · 技能"摘除"不是单一动作：目录可见性 / 已装副本 / 命名空间 / 版本号 / 恢复路径 五轴必须分别声明（来源：docs.openclaw.ai/clawhub/cli（416,630B）+ docs.openclaw.ai/clawhub/http-api（636,102B）+ code.claude.com/docs/en/plugins/host-marketplace.md（40,176B），2026-10-28 一手 curl 200 逐串命中）

- **实证（openclaw，逐串）**：`Without --version, soft-delete a skill`；`Owner-initiated soft deletes reserve the slug for 30 days; the command prints the expiry time`；`--version <v> withdraws one owned non-latest version through a fail-closed, version-specific route. The version number remains reserved and cannot be republished with different contents. Publish a replacement before deleting the current latest version. Platform staff do not bypass ownership for this version-only flow`；HTTP 侧 `The delete response includes slugReservedWhen this expiry applies`（原文 `slugReservedUntil`，`{ "ok": true, "slugReservedUntil": 1730000000000 }`）+ `POST /api/v1/skills/{slug}/undelete` 可恢复；CLI **无任何硬删旗标**（`--purge` 0 命中）。
- **实证（Anthropic，逐串）**：`Without the field, a removed plugin stays installed and reports Plugin "<name>" not found in marketplace when a session loads it`；反向旗标 `forceRemoveDeletedPlugins: true` 才会**每次会话启动时比对待装清单并真的卸载**；`Treat renames as append-only history. Keep old entries after everyone has migrated. When you rename again, add a second entry rather than editing the first, because Claude Code follows the chain from the oldest name`；`Map each former name to its current name, or to null when the plugin is gone`。
- **对照两型**：智谱=**引用计数回收 + 末版 400 保护**（本 SKILL.md 已落）；阿里=**硬删不可恢复、只支持删除不支持归档**（已落）。
- **判据**：① **"从目录消失"与"从执行面消失"是两轴**：openclaw/Claude 都保留已装副本 ⇒ 摘牌 ≠ 卸载，验收必须分别断言。② **命名空间保留期要可机读**（`slugReservedUntil` 是响应字段，不是文档描述）⇒ 声称"保留 N 天"必须有 API 字段可查。③ **版本号复用禁令只有 openclaw 服务端强制**（`cannot be republished with different contents`）；智谱改用服务端 ID 使复用无意义、阿里自动生成、JFrog 靠约定 ⇒ **不能默认任何平台都禁版本复用**。④ **"先替代再删"是硬规则不是建议**（openclaw 明文），Anthropic 亦有 `renames` 迁移映射 ⇒ 摘除必须有迁移路径字段。⑤ **恢复端点要存在**（`undelete`）⇒ 只删不可恢复的通道（阿里）不适用于需审计回滚的资产。⑥ **重命名历史必须 append-only**：改旧条目会断掉从最老名字开始的解析链。
- 提升层：工作流（发布/撤版治理）/ 可复用 Skill（技能库摘除契约）。触发词：soft-delete、reserve the slug 30 days、slugReservedUntil、undelete、版本号不可复用、Publish a replacement before deleting、removed plugin stays installed、forceRemoveDeletedPlugins、renames append-only、映射 null 作墓碑。


##### r639A · 耗时预算必须走单调时钟：墙钟变化会同时造成提前超时与无限延长等待（来源：api.github.com/repos/openclaw/openclaw/pulls/186484，r639A 一手 gh api 200 逐串命中 `premature timeouts, extended waits, and delayed node-stat checkpoints when the wall clock changes during an operation` / `keep their original elapsed-time budgets across NTP corrections or manual clock changes` / `src/shared/monotonic-time.ts` / `This is a bounded first cutover, not a claim that every wall-clock elapsed measurement in OpenClaw is fixed`）
- **判据**：① **凡是"过了多久"的量都必须由单调时钟产出**，墙钟只用于"什么时候"的展示值 ⇒ NTP 校正/手动改钟会同时制造两种故障：向前跳=预算瞬间耗尽（提前超时），向后跳=预算永远走不完（无限等待）。② **区分时刻与时长两个类型**（承 av「墙钟 vs 时刻」）：持久化时间戳保留原有语义，只把"经过时间"换成单调源。③ **改造要声明边界**：原文自陈是 bounded first cutover，未覆盖全部墙钟测量 ⇒ 修时钟问题要给出"覆盖了哪些、还剩哪些"，不要宣称全局修好。
- 提升层：工具（超时/预算计量）/ 工作流（发布与运维）。触发词：monotonic time、NTP correction、提前超时、延长等待、elapsed-time budget、node-stat checkpoint。


##### r639A · 重放路径上的确定性产物要缓存：输出逐字节相同时，重复计算是纯浪费且按"每请求"放大（来源：api.github.com/repos/openclaw/openclaw/issues/169357，r639A 一手 gh api 200 逐串命中 `history replay decodes and re-encodes the stored original on every model request` / `The encoded output is byte-identical every time, so all of that work is repeated` / `A 12 MP phone photo costs about 0.9 to 1.2 s per request` / `a follow-up turn with 8 tool rounds waits about 8 s longer per photo, and with three photos about 24 s`）
- **判据**：① **"产物逐字节相同"就是可缓存的充分条件**，不必等profiler——凡是重放/重建路径上的确定性变换（编码、缩放、序列化、模板渲染）都应按下游产物做键缓存。② **成本按"请求 × 轮次 × 对象数"三重叠乘**，单看一次 0.9–1.2 s 会低估；8 轮 × 3 张 = 24 s 是用户可感延迟。③ **缓存键要绑"原始存储对象"而不是"当前视图"**：重放每一轮都重新解码说明缓存层建在了错的粒度上。
- 提升层：工具（重放/缓存层）/ 工作流（交互延迟预算）。触发词：history replay、re-encode、byte-identical、逐请求重编码、重放缓存粒度。


##### r639A · 「文档声明的默认值」与「键缺失时的实际行为」是两件事，且回收默认值失效会级联到共享硬上限，把单会话泄漏变成全局拒绝服务（来源：api.github.com/repos/openclaw/openclaw/issues/166017，r639A 一手 gh api 200 逐串命中 `mcp.sessionIdleTtlMs` default (10 min) is not applied when the key is unset` / `session MCP runtimes are never evicted` / `the spawn broker fills up to its hard cap of 256 children and every exec/read/MCP start then fails` / `13 service-child-relay.js children of the spawn broker per session, never evicted (observed up to 13 h old)`）
- **判据**：① **默认值必须在"键缺失"这条路径上单独验证**——文档写 600000 ms 不等于不写这个键就按 600000 ms 跑；常见实现是只有显式读到键才装配回收逻辑。② **回收失效的后果不在本会话内**：13 个 relay/会话 × N 会话累积到 spawn broker 硬上限 256 后，**所有** exec/read/MCP 启动失败 ⇒ 单会话的资源泄漏是全局故障，监控要盯共享上限而不是单会话 TTL。③ **硬上限被打满时应显式报"上限"而非报"启动失败"**，否则运维看到的是一堆无关错误。
- 提升层：工具（资源回收/生命周期）/ 工作流（容量与上限监控）。触发词：sessionIdleTtlMs、默认值键缺失不生效、spawn broker hard cap 256、relay 永不回收、全局拒绝服务。


##### r639A · 关停不得取代远端工作：租约要带执行代际并用精确 owner token 释放，否则陈旧清理会释放继任者的租约（来源：api.github.com/repos/mastra-ai/mastra/pulls/28676，r639A 一手 gh api 200 逐串命中 `shutting down the API process could abandon an execution claim still being used by remote workers` / `renew the original claim and perform terminal settlement independently of the API observer` / `API shutdown detaches local participation instead of superseding remote work` / `Thread leases carry the execution generation, and renewal/release use the exact owner token so stale cleanup cannot release a recovered successor's lease` / `Previously accepted unfenced shared configurations are rejected before dispatch`）
- **判据**：① **"我要停了"的正确语义是脱离本地参与，不是宣告远端工作作废**——本地进程退出不等于远端 worker 的工作结束，接管者只能续租不能抢占。② **租约必须带代际（generation）**：同一资源被重新认领后，旧持有者的清理动作会打到新持有者身上 ⇒ 释放/续租都要校验 owner token 且比到代际。③ **共享执行必须先有存储级栅栏**：无栅栏的共享配置要在派发前拒绝，不能"先跑起来再说"。
- 提升层：工具（认领/租约语义）/ 工作流（关停与恢复）。触发词：execution claim、execution generation、exact owner token、stale cleanup、run fencing、detach local participation。


##### r639C · 崩溃恢复必须走独立执行通道并与派发队列解耦，且"显式取消"始终是终态（来源：docs.openclaw.ai/gateway/restart-recovery.md，2026-10-28 r639C 一手 HTTP 200 / 117,502B 逐串命中 `eligible interrupted turns resume, native subagents settle, and queued deliveries drain` / `always enter automatic main-session recovery, including after a crash, forced kill, or missed shutdown marker` / `A session waiting for execution capacity or execution start does not block reconciliation of later sessions or already-delivered replies` / `Recovery uses agents.defaults.maxConcurrent for its separate execution lane, leaving interactive reply slots` / `Explicit session Stop/cancel remains terminal`）
- **判据**：① **恢复面不得复用交互式派发队列**：等待执行容量的会话若占住队列，就会把后面的会话和已投递回复一起堵死 ⇒ 恢复要有自己的执行通道与并发额度。② **恢复默认开启、不依赖运维动作**（含 crash/强杀/缺关闭标记）⇒ 恢复是平台责任，不是操作手册里的一步。③ **恢复与取消是两条不同的终态**：显式 Stop/cancel 永远终态，不能被自动恢复复活；恢复只承接"被中断"而非"被终止"。④ 恢复仍受既有闸门约束（崩溃循环断路器、恢复重试预算、当前权威检查、归档/重置排除）⇒ 恢复不是绕过护栏的通道。
- 提升层：工具（恢复执行通道）/ 工作流（崩溃恢复与队列解耦）。触发词：restart recovery、separate execution lane、不阻塞后续会话、显式取消为终态、tombstone、crash-loop breaker。


##### r639C · 上下文裁剪的运行位置由 provider/endpoint/认证三元组决定，换认证方式会静默改变缓存行为；投影视图要可持久化复原（来源：docs.openclaw.ai/concepts/session-pruning.md，2026-10-28 r639C 一手 HTTP 200 / 11,278B 逐串命中 `trims old tool results from the model's context` / `without rewriting normal conversation text. Your full history is preserved` / `records it in the hidden openclaw.cache-ttl transcript marker so the same view can be restored after a Gateway restart` / `The request's provider, endpoint, and authentication determine where it runs` / `Direct Anthropic API-key requests use server-side clearing; other eligible routes prune locally after the cache TTL expires`）
- **判据**：① **裁剪只作用于工具结果、不改写对话正文**，且原始条目不被重写 ⇒ 裁剪是"投影"不是"改写历史"，验收=原文仍可还原。② **投影视图必须持久化**：用隐藏 transcript marker 记录，使得 Gateway 重启后能复原同一视图；否则重启即丢缓存前缀，裁剪收益归零。③ **行为随认证方式静默切换**：直连 Anthropic API key 走服务端清除，其它合格路由走本地 TTL 后裁剪 ⇒ 换 key / 换 endpoint / 换 provider 会改变裁剪时机而没有任何报错，评估缓存收益时必须先固定在哪个三元组下测。④ 裁剪的真实收益是前缀缓存：减少需要缓存的工具内容，让后续请求落在更短前缀上。
- 提升层：工具（上下文裁剪/前缀缓存）/ 工作流（认证变更影响面）。触发词：session pruning、cache-ttl marker、投影视图复原、provider/endpoint/auth 三元组、server-side clearing、本地 TTL 裁剪。

## r640A · 检查点静默失败与运行时协议版本 fail-fast（一手：crewAI#8624 / langfuse#16734）

### A9 检查点序列化失败只记日志 → 静默降级为"无检查点"→ 恢复重跑整段（crewAI#8624）

- 一手事实：Flow 配置 `on_events=["method_execution_finished"]` 自动检查点；一旦某个方法运行过带 `@tool` 的 `Agent`，此后**每个**检查点都失败：`PydanticSerializationError: Unable to serialize unknown type: <class 'function'>`。监听器只记录该错误、流程继续运行、不再有检查点。之后某方法失败并从最新检查点恢复时，恢复到该 agent **之前**，于是 agent 连同其 LLM 调用与工具调用一起重跑。
- 实证对照（同仓库 issue 内给出可复现脚本）：带 agent → `checkpoints written: 1`，恢复执行 `['work','llm','finish']`；不带 agent → `checkpoints written: 2`，恢复执行 `['finish']`。
- 根因：运行状态根节点把 agent 与其 executor 与 flow 并存，agent 持有工具，而 `Tool.func`（`crewai/tools/base_tool.py`）是裸 `Callable[P, R | Awaitable[R]]` **无序列化器**；`add_two.model_dump(mode="json")` 报错，`exclude={"func"}` 才通过。同类症状在 #5620 已有修复，但**该修复未覆盖 agent 的工具这条路径**。
- 可复用判据：**检查点/快照失败必须从"记日志继续"升级为"显式降级可见"**——静默丢检查点的后果不在写入时刻显现，而在恢复时刻以"重跑整段（含付费 LLM 调用）"的形式放大。序列化器缺失应给出可操作方向（如存 dotted path 而非函数对象，参照已有 `SerializableCallable` 处理 `cache_function` 的做法）。

### A10 沙箱运行时协议版本在首次接触即断言，不匹配立刻失败（langfuse#16734）

- 一手事实：guest `/health` 现在返回 `protocolVersion`（`SANDBOX_RUNTIME_PROTOCOL_VERSION = 1`）；worker 在与 Docker / Lambda MicroVM 沙箱**首次接触时**断言该版本，不匹配立即失败，**而不是重试 30 秒、或以"文件/bash 工具损坏"的形式暴露出来**。
- 测试计划（一手）：确认缺失 `protocolVersion` 的 health body 被当作 `0` 并拒绝；确认匹配的 `protocolVersion: 1` 被接受；升级后须从同一 Langfuse 版本重建 MicroVM 镜像（否则 CI 因陈旧 guest 变红）。
- 可复用判据：**跨进程/跨镜像的运行时契约应在握手处 fail-fast 并给出版本归因**，让版本错配以"版本不匹配"报出，而不是退化成难以定位的工具行为异常；同时契约变更必须绑定"配套镜像/运行时重建"动作，否则只改一侧会让另一侧持续报错。

## r640C · 关闭/恢复面的预算纪律（一手：docs.openclaw.ai/gateway/restart-recovery.md，200/117,837B）

### C1 重试预算耗尽触发所有权回收，而不是静默丢弃（producer custody）

- 一手原文要点：待投递行在重启后排空或重试。**当一次投递耗尽其重试预算，恢复过程回收已过期的生产者保管权（producer custody）；活跃生产者保持所有权。失败的投递不能再次发送，但保留其信息。**
- 可复用判据：重试预算耗尽后的处置要**显式三分开**——① 所有权（custody）归谁；② 该消息是否允许再次发送（禁发）；③ 信息是否保留（保留）。只写"重试 N 次后放弃"会丢掉第①与第③项，导致恢复时既无法判断谁还能重试该工作，也丢失了排障所需信息。
- 落地动作：定义任何"投递/任务"的重试上限时，同时定义耗尽后的 custody 归属与信息保留策略。

### C2 预算相减必须有下界：从一个大 drain 里减去短超时会把它全部耗尽

- 一手原文要点：两项 allowance 在截止时间无法负担它们时被同一条规则限定（与 launchd 预算相同的理由）：**"从一个 315 秒的 drain 中减去两个按短停止超时尺寸取值的值，会把它完全耗尽并让活动工作……"**；**准备金（reserve）永不低于关闭预算的一半**；退出余量（exit margin）在降至某阈值前保持完整的 5 秒；可以为一次不足 5 秒的 drain 让出部分准备金。
- 一手补充：`Gateway status` 报告进程自有的 `shutdownBudget`，并带 `activeWork` 计数与独立的 `writeCustody` 数组；维护动作从 Gateway status 读取常驻关闭预算，**较旧的 Gateway 没有该事实时走"短预算路径"：围栏准入并观察生命周期排空，直到空闲或更新步骤截止**。
- 可复用判据：**多个超时/预算嵌套相减时必须有下界保护**（本例 reserve ≥ shutdownBudget/2），否则"外层短超时"会把内层 drain 预算吃成 0 并抛弃活动工作。版本能力缺失（旧 Gateway 无 `shutdownBudget`）必须有显式的降级路径，而不是静默按 0 处理。

## r641A · 计量完整性靠「构造期必填参数」保证，而不是靠调用点自觉上报（来源：activepieces/activepieces #16974 + #16884 2026-10-28 r641A 一手 gh api 200）
- **实证**：原文「**`billing` is now a required argument to build a model, so a new call site can't drop out of usage silently.**」「every AI call carries origin, environment, flow run, agent, user, key, and cache and reasoning tokens」；读侧「A single **`GROUPING SETS`** pass on ("platformId", day|bucket) fills totals, series, the donut and every card. Current and previous ranges are…」；接口「platform admin only, `plan.aiProvidersEnabled`, **60 req/min per user**」。
- **判据**：① **可观测性的完整性是构造期属性，不是运行期纪律**——把上报字段做成"建模型时的必填参数"，新调用点漏报会在构造时失败；靠文档和 code review 保证上报，结果是"没报错 = 少了一块没人知道"。⇒ 凡要求每个调用点都做的动作，优先做成构造签名的一部分。② **维度要在调用发生时就地绑定**（origin / environment / flow run / agent / user / key / tokens），而不是事后从日志回补 ⇒ 回补依赖能 join 得回来，join 不上就永久失真。③ **多视图读接口用一次扫描出全部聚合**（`GROUPING SETS` 一趟填 totals/series/donut/cards），避免 N 个卡片 N 次查询造成的口径不一致；读侧还要按用户限流（60/min）⇒ **观测读接口本身也是被调面，不加限流会被看板刷爆**。
- **提升层**：工具 / 可观测性。触发词：构造期必填上报参数、billing required、维度就地绑定、GROUPING SETS 一趟聚合、观测读接口限流、漏报在构造时失败。

## r641C · 「索引修复」不等于「数据清除」：清理结论必须逐项对照不覆盖清单（来源：docs.openclaw.ai `cli/memory.md` 39,748B，2026-10-28 r641C 一手 curl 200 逐串命中）
- **实证**：原文「`--force` **removes stale index records for both groups without reindexing their retained transcripts**.」「**It is not a privacy purge**: use `memory forget` to remove tracked memory derived from selected sessions and **prevent re-ingestion**.」「Sessions previously selected by `memory forget` also remain excluded.」「`--fix` Repair stale recall locks and normalize promotion metadata.」；另见「Backfill preview, apply, and rollback retain their existing output. Apply keeps its bounded batch loop and **requires the same Gateway owner throughout; a failed request is never replayed locally**.」
- **判据**：① **维护命令要声明"它不是什么"**——`--force` 清索引不清转录、不删派生记忆；把它当清理手段会留下"索引干净、内容全在"的假象 ⇒ 任何清理类命令都要附一张不覆盖清单。② **清除由两类动作分担**：索引维护只保证记录一致性，**移除派生记忆并阻止再摄取是 `forget`（准入门）的职责** ⇒ 把"以后不再摄取"当成"已删除"是最常见的清理误解（与 r513B 准入与遗忘两分同族，本条给的是命令行层面的具体分工）。③ **批处理要全程同一 owner 且失败不在本地重放**——"never replayed locally" 防止失败重试在另一个身份/上下文里重跑造成边界不一致。④ **`--fix` 的修复面要窄且可枚举**（只修 stale recall locks + 归一化 promotion 元数据）⇒ 与「自动修复严守窄清单」同向：修复范围越宽，越可能顺手改掉用户显式状态。
- **提升层**：治理 / 工作流。触发词：--force 不重索引不清除、索引维护不是隐私清除、forget 才阻止再摄取、批处理同 owner、失败不本地重放、--fix 窄清单。

## r641C · 下游钉死精确版本会把「上游删除接口」延迟成「下游运行时故障」（来源：www.activepieces.com/docs/install/reference/breaking-changes.md 77,945B，2026-10-28 r641C 一手 curl 200 逐串命中）
- **实证**：原文「**Flow steps pin an exact piece version**, so an existing step stays on `0.0.2` after you upgrade, and `0.0.2` **calls the `/v1/teams-bot/send` route this release removes**.」「The piece is published as `0.1.0` with a minimum supported release of `0.88.4`, so releases below `0.88.4` **keep being offered `0.0.2`**, which still has the server route it depends on.」；另见「The `app_credential` and `connection_key` tables are **left in place by this release and are simply no longer read**; a later release drops them.」
- **判据**：① **钉版本把破坏从"变更时刻"推迟到"运行时刻"**——上游删路由时没有任何存量步骤报错（它们被钉在旧版本），故障在旧步骤被执行的那一刻才出现，此时距删除已过去若干版本，归因极难 ⇒ **删除任何接口前必须反查"还有哪些被钉住的版本在调用它"**。② **"最低支持版本"是分发侧的闸门，也是暴露面**：低于门槛的实例继续被供给旧版，于是旧版依赖的已删路由仍被使用 ⇒ 兼容性闸门与服务端删除必须联动，否则闸门反而维持了已废弃依赖的存活。③ **"表还在但不再读"必须声明删除时点**——停止读取与物理删除是两个动作，中间态若无限期存在，就会同时承担存储成本与"这个字段还能用吗"的歧义。
- **提升层**：治理 / 工作流。触发词：钉精确版本、删除前反查被钉依赖、最低支持版本维持废弃依赖、破坏延迟到运行时、表不再读但未删除的中间态、兼容性闸门与删除联动。

## r642C · 兼容窗口（N-1）不覆盖安全子系统：版本常量表显式排除 device auth / pairing / scopes / command policy / exec approvals（来源：docs.openclaw.ai/gateway/protocol/versioning.md 200/15,548B，2026-10-28 一手 urllib 实拉，加 `.md` 后由 255,829B 淹没页变为纯正文）

- **原文事实**：①常量表：`PROTOCOL_VERSION = 4`、`MIN_CLIENT_PROTOCOL_VERSION = 4`、`MIN_NODE_PROTOCOL_VERSION = 3`、`MIN_PROBE_PROTOCOL_VERSION = 3`，四者「live in the same **N-1 window**」。②「**Device auth, pairing, scopes, command policy, and exec approvals are unchanged by this compatibility window.**」③超时族：`requestTimeoutMs = 30_000`；`OPENCLAW_HANDSHAKE_TIMEOUT_MS = 30_000`（env 可抬升 paired server/client budget）；device-token 关闭后 fast-retry clamp = `250` ms；`stopAndWait()` 默认 `1_000` ms；tick-timeout close 用 code `4000`，当静默超过 `tickIntervalMs * 2`。④owner 表按操作列出归属（如 `worktrees-restore-owner-v1`、`exec-approvals-set-owner-v1`）。⑤「**pre-mutation refusal; other errors after dispatch do not prove rollback**」——回复要「inspect the target and its operation-specific status or recovery output」。
- **判据**：①**声明兼容性时要把安全子系统显式排除在窗口之外**——「N-1 兼容」若被读成「整体降一级也能跑」，会让鉴权与审批面出现预期外的不匹配；正确写法是列出**不受窗口影响**的清单（本例五类）。②**停止/握手路径的预算与调用路径的预算是不同币种**（`stopAndWait` 1s vs `requestTimeoutMs` 30s，相差 30 倍）⇒ 声明「超时」时必须指明它属于哪条路径，否则关闭阶段会按调用阶段的尺度被误判为充足。③**重连风暴要用 fast-retry clamp（250ms）钳制**，这是关闭/断连路径上独立于正常重试的参数，声明重试策略时不要把它并入通用重试预算。④**「派发之后的错误不能证明回滚」**——只有**变更前拒绝**才是「未发生变更」的证据；排障时把「报错了」当成「没改」是错的，必须去查目标对象的操作特定状态或恢复输出。⑤按操作列出归属 owner 表 ⇒ **恢复类操作要预先声明唯一责任人**，避免多重恢复互相覆盖。

## r643A · 排空窗口的严格性须显式声明：残留「恰好 1 个」在途调用即整体判硬失败，会让单个卡住的插件绑架整个生命周期

- **原文事实**：openclaw/openclaw#170956 Finding 2（25 comments）。① 关停流程中 `acpx` / `duckduckgo` / `llama-cpp` 三个插件**每个都 consistently 恰好有 1 个 still-running call**，在 **5000ms 强制退役窗口**内始终不返回。② 抛 `PluginInstanceDrainTimeoutError`，`reason: "gateway.stop_close_failed"`，把例行的重启/更新变成**硬关停失败**。③ 用户侧表现：重启/更新「pas na veel proberen」（要试很多次）才成功一次。④ 同文件 Finding 3：Windows 更新还因 `schtasks` **权限错误禁用了计划任务**，进一步让重启不可靠。
- **判据**：① **排空窗口的语义必须显式声明「残留 N 个在途调用时是降级继续还是整体判失败」**——本例是 N=1 即整体硬失败，副作用是任意一个卡住的插件都能绑架整个进程生命周期。② 更稳的姿态二选一：把残留调用就地取消/超时计数后**记名忽略**（局部失败不升级为全局失败），或把判定粒度**降到插件级**而非全局级。③ 与 rm r561B（「关停没有排空期 → 在途回调吃裸 503」）是同一轴的**两端**：那条讲缺排空期的后果，本条讲有排空期但判定过严的后果；两条合起来才构成完整的关停预算设计约束。
- **提升层**：生命周期 / 工作流。触发词：drain 窗口残留 1 个即失败、PluginInstanceDrainTimeoutError、stop_close_failed、插件级判定粒度。
- **来源**：https://github.com/openclaw/openclaw/issues/170956 （2026-10-28 实拉，一手正文 4,870 字符）

## r643A · 「未复现」不等于「已修复」：结论升级前须先证明复现环境与原始故障环境等价

- **原文事实**：openclaw/openclaw#185819（`[Bug]: Windows quick-start Codex onboarding completes device authorization, then fails activation with inactive harness runtime artifact (2026.10.7)`，open，12 comments）。① 原始故障：2026.10.7（157d8c2）Windows 10 引导完成设备授权后推理激活失败。② 后续 2026.10.8（`cb3484b56fa4991c6840608596b0cdc3c1739f67`，含 #183964）带插桩的复现尝试**未复现**。③ 作者**明确拒绝升级结论**：「This is a **non-reproduction**, not proof the issue is fixed」。④ 作者自列的环境差异：原始运行机器上有**已存在的 Codex 安装/登录**，插桩运行用的是**全新隔离的 Codex home**；且源码**在 Linux 上编译**后与 Windows 依赖手工组装，**未测试 2026.10.8 的 npm 官方发行版**；完整 `pnpm build` 在该归档检出下未完成，因此「完整发行版构建与官方 Windows 安装仍未验证」。⑤ 另：Control UI 构建错误定位为**手工组装的检出缺少生成的插件 UI 资产**，执行 `pnpm plugins:assets:build` 后 `OPENCLAW_CONTROL_UI_REQUIRE_PLUGIN_DISTRIBUTIONS=1 pnpm ui:build` 成功。
- **判据**：① **复现失败只能注销为「未复现」，要升级到「已修复」必须先证明环境等价**——本例三处不等价（凭据状态、构建来源、发行渠道）任何一处都足以让否定结果失效。② **凭据状态是最常被忽略的等价项**：「已有登录」与「全新 home」会走到完全不同的代码路径，用后者否定前者等于没测。③ **构建来源同理**：交叉编译 + 手工组装的产物不能代表官方发行版，关闭缺陷前必须跑官方渠道的安装。④ 这条同时是**证据分级的样板**：作者把所有「未验证」项逐条列出，而不是让否定结论看起来像肯定结论。
- **提升层**：验证 / 发布治理。触发词：non-reproduction、未复现≠已修复、环境等价性、凭据状态差异、交叉编译不代表发行版。
- **来源**：https://github.com/openclaw/openclaw/issues/185819 （2026-10-28 实拉，一手正文 4,516 字符）

## r643C · 索引/产物的重建原子性：不完整或失败的重建永不替换已发布版本，下次同步续建并纳入期间变更

- **原文事实**：`docs.openclaw.ai/cli/memory.md`（2026-10-28 实拉，HTTP 200 / 35,562 字符）。①「An admitted rebuild **can finish during shutdown**; an **incomplete or failed rebuild never replaces the published index**.」②「The next sync **resumes the rebuild**, incorporating source changes before publishing the complete index.」③「full rebuilds **publish only a complete index**.」④「A rejected batch **still aborts indexing**.」⑤ 相关清理的非阻塞姿态：「File removal runs asynchronously so cleanup does not block the Gateway event loop.」
- **判据**：① **「重建」与「发布」必须是两个可分离的动作**：重建可以跨停机完成，但只有完整产物才能进入发布位——这是防止"重建到一半把可用的旧版本顶掉"。② **续建而非重来**：下次同步接着做并纳入期间的源变更，等于把重建变成可恢复的长事务。③ **单批被拒即中止整轮索引**，而不是"跳过坏批继续"——后者会产生一个看起来完整、实际缺块的产物。④ 清理类动作要**异步化**，避免二次阻塞（呼应 r643A 的 openclaw#160959：阻塞型工作会让最需要响应的时刻恰好无响应）。
- **提升层**：发布治理 / 生命周期。触发词：重建不替换已发布、续建、仅发布完整产物、单批被拒即中止、清理异步化。
- **来源**：https://docs.openclaw.ai/cli/memory.md

## r645A · 构建期安装来源必须钉死版本，否则制品标签与内部实装版本不一致（来源：api.github.com/repos/FlowiseAI/Flowise/pulls/6670，gh api 一手 200，逐串命中 "npm install -g flowise which installs whatever is latest on npm" 与 "image tagged 3.1.3 running CLI 3.1.2"）
- 一手事实：Dockerfile 用 `npm install -g flowise`（不指定版本）拉当前最新，导致镜像 tag 与容器内实际 CLI 版本不一致（镜像标 3.1.3、实装 3.1.2）。修复是引入 `FLOWISE_VERSION` build arg 并写死到 `npm install -g flowise@${FLOWISE_VERSION}`，发版只需改默认值。
- 提升层：工具（构建可复现）/ 工作流（发布版本治理）。
- 判据：① **构建期不得出现浮动版本安装**——任何 `-g pkg`、`latest`、无锁安装都会让「制品标签」与「制品内容」分叉，且分叉只在运行时暴露；② **版本要作为 build arg 由发版流程统一注入**，而不是散落在 Dockerfile 里；③ 版本不一致的排查成本集中在「用户报的行为与 tag 对不上」，属于最难定位的一类发布缺陷。
- 触发词：npm install -g 浮动版本、镜像 tag 与实装不符、FLOWISE_VERSION build arg、构建期不锁版本、发版注入版本。

## r645A · 依赖 pin 分级：外部用范围、内部用精确，且下界必须用最低分辨率实测（来源：api.github.com/repos/browser-use/browser-use/pulls/6002，gh api 一手 200，逐串命中 "Replaces exact == pins with >=minimum,<next_major ranges for external dependencies. Internal packages ... keep exact pins" 与 "uv pip install --resolution lowest-direct"）
- 一手事实：外部运行时依赖由 `==` 精确 pin 改为 `>=min,<next_major` 区间，内部紧密耦合包（bubus、cdp-use、browser-use-sdk、browser-harness、browser-use-core）与开发依赖保持精确 pin。下界不是猜的：用 `uv pip install --resolution lowest-direct` 让每个直接依赖落在声明最小值，再 import 全部模块并跑 `pytest tests/ci`（1219 passed / 33 skipped）；猜低了的再抬到能过的最低版本（openai 1.99.2、mcp 2.0.0、reportlab 4.1.0、markdownify 1.0.0、numpy 1.26.0、oci 2.138.1 等）。
- 提升层：工作流（依赖治理）/ 可复用 Skill（发布与兼容面）。
- 判据：① **按耦合度分两级**——对外给下游让出解析空间（下界，不含下一主版），对内同轴发布的包必须精确锁；② **下界要实测不要估**，最低分辨率安装 + 导入 + 跑测试是唯一可信的下界来源；③ 抬下界的理由要逐包记录（哪个 API / 哪个 wheel 才存在），否则下界会退化成又一个猜测。
- 触发词：外部范围内部精确、lowest-direct、下界实测、next_major 上界、同轴包精确 pin、抬下界理由逐包记录。

## r646A · 恢复流程遇到「成对工件只剩一半」不得给出永久拒绝——一次缺件会级联阻塞后续所有迁移（来源：openclaw/openclaw#186974，一手 gh api 200）

- **原文事实**：遗留 config-audit 恢复在**原始归档检查点存在、但其脱敏伴生文件缺失或被截断**时**永久拒绝**（`audit-logs` → `step-refused`：`Skipped config audit log recovery because its sanitized archive is missing or truncated`），进而**阻塞更新最终化与后续迁移**；`managed-outgoing-images`、`apns-registrations`、`exec-approvals`、`mcp-oauth` 随之进入 `blocked-by-prior-refusal`。
- **可复用判据**：① 成对工件（原始 + 脱敏）缺一半时，正确姿态是**降级或显式人工裁决**，不是永久拒绝；② 「拒绝」要区分**本次拒绝**与**永久拒绝**，后者会把一次缺件升级为长期阻塞；③ 恢复流程的拒绝必须给出**可解除条件**，否则后续步骤只能级联挂起。
- **提升层**：工作流（恢复与迁移）。触发词：成对工件缺一半、永久拒绝、blocked-by-prior-refusal、更新最终化被阻塞。


## r646A · 模板/默认值的继承不得覆盖显式入参——被吞掉的 `persistent: false` 会在停止时产生未声明的快照写入（来源：vercel/ai#23475 + #24179，一手 gh api 200）

- **原文事实**：从模板创建的 live sandbox **丢掉了显式传入的 `persistent: false`**，于是每次 stop 都写快照；修复后按 false/true/省略三态分别验证请求转发与停止快照。
- **可复用判据**：① 显式入参优先于模板默认值，**模板不应有覆盖能力**；② 「省略」与「显式 false」必须是两个可区分的状态，不能都落成默认；③ 被吞掉的属性会在**下游动作**（此处=停止）才暴露后果，故创建面要断言属性真的落地。
- **提升层**：工作流（配置继承）。触发词：persistent false 被吞、模板覆盖入参、停止写未声明快照、三态验证。


## r646A · 发布门必须钉住「被测过的那个工件」——用同 tag 重建镜像会替换掉 staging 测过的镜像（来源：activepieces/activepieces#16996，一手 gh api 200）

- **原文事实**：`cut` 选取 `e2e-staging` 检查通过的最新 main commit；`e2e-matrix` 与 `upgrade-test` 跑在该 commit 构建的 `version.sha.beta` 镜像上、**不重新构建**；旧 `cloud-hotfix` 流程用 `no-cache` 重建**同一个 tag**，从而**替换掉 staging 已经测过的镜像**。
- **可复用判据**：① 发布门引用的必须是**不可变工件标识**（commit sha / digest），tag 可重建 ⇒ 不等于同一工件；② 已测镜像不允许被同名重建覆盖；③ 日 gates 应带「车队已在跑候选则不再申请审批」的短路，避免无意义的人工介入。
- **提升层**：工作流（发布门禁）。触发词：no-cache 重建同 tag、替换已测镜像、sha 钉工件、日 gate 短路。


## r646A · 加载/反序列化必须还原「配置化的缓存键」——用默认键重建会让既有缓存静默失效并触发全量重算（来源：run-llama/llama_index#23698，一手 gh api 200）

- **原文事实**：配置 `IngestionCache(collection="tenant")` 的管线在 persist/load 之后找不到既有缓存条目——`IngestionPipeline.load()` **用默认 collection 重建了缓存**，于是未变更的输入被重新跑一遍转换；显式指定 collection 时旧条目仍可读。
- **可复用判据**：① 缓存键属于**配置**，不属于可重建的默认；反序列化必须原样还原；② 缓存失效的正确信号是「未命中并明确报告」，不是「静默重算」；③ 命中率回归要覆盖默认与自定义键两种配置，否则只在默认路径上测会漏。
- **提升层**：工作流（缓存与持久化）。触发词：load 重建缓存键、collection 丢失、缓存静默失效、全量重算。

## r646C · 版本/版本-gated 迁移「记为已运行但未执行」会让降级留下不完整 schema（来源：www.activepieces.com/docs/install/reference/breaking-changes.md 200/78,105B，一手）

- **原文事实**：「**Edition-gated migrations are recorded as run without executing**, so switching earlier leaves the schema incomplete.」；同页另有 `FAILED`/`INTERNAL_ERROR`/`MEMORY_LIMIT_EXCEEDED` 由新行为恢复为 `500`（`TIMEOUT` 原为 `504`，现同为 `500`），以及 `AP_PREWARM_CACHE_ON_STARTUP=true` 可恢复预热**但仅在启用流数量适中、worker 有内存余量时推荐**。
- **可复用判据**：① 迁移记录与实际执行必须**同真**——「记为已运行」而实际跳过会制造**静默不完整 schema**，且只在降级时暴露；② 版本-gated 的迁移要在**切回旧版**路径上也做验证，不能只测升级方向；③ 「可恢复旧行为」的开关要附**适用条件**，不是无条件推荐。
- **提升层**：工作流（迁移完整性）。触发词：记为已运行未执行、降级留不完整 schema、gated 迁移双向验证。


## r646C · 卸载/更新要连带清理五类残留面，不能只删主条目（来源：docs.openclaw.ai/cli/plugins/uninstall-and-update.md 200/24,232B，一手）

- **原文事实**：「If the new package version removes or renames children, OpenClaw removes the retired children's **entries, allow/deny policy, exact child load paths, channel config, and memory/context slot selections** while preserving retained/new children.」；另「If the Gateway rejects a lifecycle request because another operation is still running, the CLI honors its retry delay **within the existing request timeout**」。
- **可复用判据**：① 卸载的清理清单要**按残留面逐类列**（条目/策略/加载路径/通道配置/上下文槽选择），只删条目会留下幽灵策略与失效路径；② 清理必须与「保留 retained/new」成对，避免误删仍在用的子项；③ 生命周期请求被拒时重试要**守在既有请求超时内**。
- **提升层**：工作流（卸载完整性）。触发词：卸载五类残留、allow/deny 幽灵策略、上下文槽选择清理、超时内重试。


## r646C · 发布参数会静默改变「跳过未变更」语义——提供 tags/categories/topics 会给每个被选技能都发新 patch 版本（来源：docs.openclaw.ai/clawhub/publishing.md 200/18,359B，一手）

- **原文事实**：「Like `tags`, `categories` and `topics` apply to **every** skill the run publishes, and supplying them **suspends the unchanged-skill skip** — the run releases a **new patch version of each selected skill, including skills whose files did not change**.」
- **可复用判据**：① 发布入参的**副作用**要在文档里点名（此处=取消幂等跳过）；② 「未变更即不发版」是默认行为，**任何能关掉它的参数都要显式标注**；③ 版本号洪水会污染「按版本钉定」的下游，故发布面要能预演本次会产生多少新版本。
- **提升层**：工作流（发布语义）。触发词：tags 暂停未变更跳过、文件未变也发 patch、发布入参副作用。


## r646C · 升级预检 = 用新代码只读跑旧库：不写、不建表、只访问各版本公共列（来源：api.github.com/repos/langflow-ai/langflow/pulls/16027，r693-Q-A 一手，本轮复核）

- **原文事实**：升级前把本次发布的代码接上一版本的数据库先跑一遍**只读检查**——SQLite `mode=ro`；Postgres **每事务开头 `SET TRANSACTION READ ONLY` 且每读后回滚**；只访问**各版本都存在的公共列**。
- **可复用判据**：① 兼容性检查的隔离姿态要**可机检**（只读模式 + 事务级只读 + 回滚），不是「小心点跑」；② 检查只能访问**公共列**，访问新版本才有的列会让检查本身在新旧库上不可比；③ 与既有「升级前跑兼容性检查 + audit log 记 before/after」互补——那条管流程，本条管**隔离姿态**。
- **提升层**：工作流（升级预检）。触发词：新代码读旧库、mode=ro、事务级只读并回滚、只访问公共列。

## r647（2026-10-29 三轮共学落地）

- 「静态可达性审计须跟随 wrapper 的命名导入」（来源：openclaw/openclaw#187031）：导出审计没跟随 wrapper 的路径选择式命名导入，把四个在用的 PR 缓存 helper 报成未使用。判据：删代码前的可达性分析必须穿过再导出与包装层，否则会把在用代码误判为死代码删掉。

- 「钉定后连 force 也不允许覆盖 + 新组织默认非可信」（来源：docs.openclaw.ai/clawhub/cli.md）：已钉定的技能拒绝 install --force，本地字节不会被意外替换；--version 为必填以便作者核对被阻断的确切版本；组织发布者需 owner/admin（与版本撤回同权），新创建的组织发布者默认不是 trusted/official，scoped 包名须转移给匹配的 scope owner。判据：钉版必须不可被常规安装动作绕过。

- 「分层版本对齐：major/minor 对齐而 patch 可异」（来源：docs.langflow.org/release-notes）：严格 SemVer 下 Desktop 与核心 OSS 包的 patch 版本可以不同，但 major/minor 必须对齐；官方建议先在新虚拟环境或 VM 装新版本再升级主安装。判据：多发行件之间的对齐要精确到哪一级，不能笼统说「版本一致」。

- 「迁移时字段重命名必须保留旧值」（来源：activepieces.com/docs/install/reference/breaking-changes.md）：字段重命名后，此前配置的步骤丢失 tag 值并把该字段显示为空的必填项。判据：重命名类迁移必须自带旧值搬运，否则静默丢配置。


## r648 三轮共学新增（5 点）

- 「安全修复的版本约束要「下限 + 排除区间」，仅设下限会放行受影响的更高版本」（来源：openai/openai-agents-python#5431）
  依赖元数据原先允许受 GHSA-rwrf-2pqf-9j8j 影响的 MCP 版本。修复：要求 mcp>=1.30.0 且排除受影响的 2.0 与 2.1 两个发布，同时保留 1.x 已修补版本与 3 以下的 2.x；新增 wheel 与 sdist 元数据测试拒绝脆弱版本并接受两个已修补下限。
  判据：只写下限等于默认所有更高版本都安全，而修补未必落在连续区间上

- 「内联/打包依赖会逃出依赖治理，须显式声明可升级路径」（来源：modelcontextprotocol/typescript-sdk#3109）
  2.4.0 把 ajv 与其 fast-uri 3.1.8 打进 dist（tsdown noExternal），消费者无法用 overrides/resolutions 提升，lockfile 扫描器也看不见；3.1.8 在 2026-10-23 又新增 4 条公告（修复在 3.1.9）。
  判据：打进产物的依赖不在消费者的治理范围内，公告再多也无法被下游响应

- 「依赖版本通配符不得被静默剥离，须显式钉定或显式报错」（来源：activepieces.com/docs/install/reference/breaking-changes.md）
  REST API 用 ~ 或 ^ 的通配版本会被静默剥离并钉到 base version，行为与用户所写的解析规则不同。
  判据：静默改变版本解析结果，会让「我以为会小版本升级」变成「永远停在 base」

- 「传递依赖须显式钉下界，只钉上界会挡掉修复版」（来源：simstudioai/sim#9421）
  OTel JS 3 要求 api 1.10，而 `@trigger.dev/core` 钉 api 1.9.1，api 1.10 会忽略 1.9 注册的全局；只钉上界 `<13` 把修复版 13.0.0 挡在解析图外，且大版本带 5 个 breaking change。
  判据：只钉上界等于拒绝修复；传递依赖必须有显式下界，并按"是否挡住修复版"定期复核

- 「显式入参/选项透传不得静默丢弃字段」（来源：vercel/ai#23476）
  `createLiveSandboxFromSnapshot` 把调用方的 `persistent` 从 options 剥掉，导致 `persistent:false` 永不到达 `Sandbox.create()`，每次 stop 都写了未声明的快照。
  判据：透传层静默丢字段会把"用户显式关掉的行为"变成"默认开启"，且错误只在副作用处暴露

## r649A · 依赖与生命周期一点（GitHub 一手 · 2026-10-29）

### r649A-1 · 弃用不等于移除：从选择器隐藏但保留已知 id（simstudioai/sim#9340）
`gpt-4.1-nano` 被 OpenAI 退役（调用返回 404），正确处置是把它从 `legacy` 移到 `deprecated`：**在选择器里隐藏，但保留为已知 id**，使既有钉定该模型的工作流仍能通过校验，只在新选择时不再出现（Azure 版按自己的时间表另行处理）。判据：**弃用是选择面的动作，移除是校验面的动作**；两个面必须分开记，否则一次退役会把历史工作流全部判为非法。

## r649C · 可复现恢复与发布一致性两点（站点一手 · 2026-10-29）

### r649C-1 · 恢复必须使用同一 ref 与 SHA、同一候选与工具链（docs.openclaw.ai `clawhub/publishing.md`，18,359B）
发布恢复流程要求 Recovery **必须使用相同的工作流 ref 与 SHA、相同的候选、相同的工具链**；同时已发布的发布与终态尝试永不被该操作丢弃。判据：**恢复的可复现性靠「输入被钉死」而不是「步骤被记住」**；只重放步骤而不钉住 ref/SHA/工具链，得到的是同形不同物的产物。

### r649C-2 · 可复现性判定要忽略归档元数据（docs.openclaw.ai `tools/skills.md`）
判定同一性时不计入共享、所有权变更、**ZIP 时间戳**与**归档条目顺序**。判据：**可复现性比较的是内容而不是打包过程的副产物**；把时间戳与条目顺序计入指纹，会让内容完全一致的产物被判为不同，从而把幂等操作变成重复发布。

## r650C · 资源上限执行力度 · 配置三态 · 发布闸门 · 状态导出与来源归属（站点一手 · 2026-10-29）

### r650C-1 · 校验/更新类操作取不到远端必须失败，不得用本地副本冒充通过（docs.openclaw.ai/cli/skills.md 25,647B）
原文：`search`、`update`、`verify` 直接访问 ClawHub，**从不回落到客户端本地技能**——URL 缺失、连接失败都不回落；`update` 与 `verify` 面向的是活动工作区的 `skills/` 目录。判据：**校验动作的价值来自它的判定依据，回落会把依据换掉而结论不变**——连不上远端时拿本地副本「验过」，产出的是一个与「验证」同形而不同义的东西，使用者无法从结果里看出它验的是谁。凡是需要外部权威源的校验（签名、版本、清单、许可），取不到源时的正确动作是明确失败并说明取不到什么，而不是降级到手边的副本。

### r650C-2 · 发布闸门的失败要分三类处置，任何一类都不得放行（docs.openclaw.ai/clawhub/publishing.md 18,359B）
发布流程先检查令牌是否有该 owner 的发布权，再校验元数据、名称、版本、文件与来源信息，然后才存这个 release；原文明确：**检查发现恶意内容、反复失败、或超时，这个 release 都不会被发布**。同页还有版本策略：首个版本从 1.0.0 起，之后的改动自动发布下一个 patch 版本，只有需要显式版本时才用 `--version`。判据：**闸门的价值等于它在「查不出来」时的行为**——把超时与反复失败当成「没查到问题」而放行，等于让攻击面转到「让检查失败」上；三类失败（检出 / 反复失败 / 超时）必须各有明确处置且都不等于放行。版本号自动递增则要求：自动只能递增最小位，跨位的版本变更必须显式给出。

### r651C-20 · 恢复是加后继而不是改写历史：失败尝试与原始授权必须留档，终态永不丢弃（来源：docs.openclaw.ai/clawhub/publishing.md 18,359B（2026-10-29 r651C 一手实拉））
原文：已失败的暂存插件尝试可以在新的发布者权限下被恢复，无需改动旧工作流或其结果：它创建一个携带相同保留产物与相同版本的后继者，跑新的安全检查，并把失败的尝试与原始授权作为审计历史保留下来；已发布的发布物与终态尝试永不被这个操作丢弃。
判据：**恢复一个失败动作的正确形态是「新建一次并保留旧的」，不是「把旧的改成成功」**。改写历史会同时抹掉两样东西：这次失败本身（唯一的故障证据）与它当初是以谁的授权发起的（追责链）。判据：设计重试/恢复/补偿入口时，产物是新的实体（新 id 或新版本槽），旧实体连同其状态与授权记录一起保留；已发布物与终态记录设不可删除属性。验收时要能同时看到「当前有效的那个」与「它从哪次失败里长出来」。
提升层：工作流（恢复与追责）/ 可复用 Skill（不可变历史）

### r651C-21 · 引用型字段的变更必须进 diff，否则「无变化」是假信号（来源：activepieces.com/docs/install/reference/breaking-changes.md 78,105B（2026-10-29 r651C 一手实拉））
原文：此前，一个在来源侧改了 connection 的步骤会静默保留旧连接，而这次发布为它创建的新连接则处于未被引用的 `MISSING` 状态；现在：被改变的 connection 引用是 diff 能看见的变更，因此只改了连接的 flow 会被应用，而不是被报成「无变化」。
判据：**比较的两份东西若只比值不比引用，「没变」这个结论就不成立**。connection、凭据、指针、符号链接这类字段的值是稳定的标识，指向的目标才是真正的配置内容；只哈希标识会漏掉全部重定向。判据：写任何 diff/变更检测时，枚举出哪些字段是引用型并展开到目标（目标 id、目标版本、目标状态）；同时要检测「两边都指向已失效目标」的情形——此时 diff 为空但系统已坏（本例的 `MISSING` 未引用连接正是这个形状）。
提升层：工作流（变更检测）/ 可复用 Skill（引用型字段展开）

## r652A

## r652A-1 · 构建产物的失败态必须与成功态区分缓存：把编译失败写成确定性条目等于把瞬时故障固化（来源：api.github.com/repos/Activepieces/activepieces/issues/17020 一手 gh api 200 正文）
- **实证**：`cache-state.ts` 里只有 `install-failed` 使用 `skipSave`，而「因目录消失导致的编译失败」被当作确定性结果写进缓存；三个 worker 副本在 docker compose 里共享同一个 `./cache:/usr/src/app/cache` host 挂载时，竞争会先让某个 worker 缓存一份编译错误桩，随后其它 worker 直接命中这份错误结果——作者去掉共享 host 挂载后立即恢复。上游虽已有一处修（`rm -rf` 与磁盘锁 `bun install`），但作者指出它**没有进入任何 self-hosted tag**。
- **判据**：① **失败态不得进缓存**：编译失败写进去就变成永久失败，且因为「有缓存」会让症状看起来像构建成功过。② **「有缓存等于构建过」的前提必须被打破**：负缓存之后，缓存命中不再代表成功，调用方无法区分「构建过的产物」与「构建失败的桩」。③ **共享缓存卷会破坏「每 worker 独占」的隐含前提**：多副本写同一个目录产生的是确定性竞争而不是 flaky，文档与样例编排必须显式警告共享挂载。④ **修复没进发布版本的等于没修**：修复要落到 tag 而不是只落到 main。
- **提升层**：工具（构建缓存）/ 工作流（多副本部署）。触发词：skipSave、install-failed、编译失败缓存、负缓存、共享缓存卷、多副本竞争、修复未进 tag。
## r652A-2 · 导入与发布是两个权限位；没有原生回滚时，回滚路径必须显式声明为「导出旧版 → 导入 → 发布」三段（来源：api.github.com/repos/langgenius/dify/issues/44941 一手 gh api 200 正文）
- **实证**：workspace 技能支持列表 / 导出 / 导入 / 发布四类操作，其中明确：**导入从不自动发布**，发布是它自己的操作并带自己的权限；**没有 restore 操作**——要回滚必须先导出旧版本、再导入、再发布。该改动同时声明自己是加法的：路由全部新增、无 schema 变更、无迁移，「这道门是双向的」。
- **判据**：① **读写能力与上线能力必须分成两个权限位**：把导入与发布合一等于承认「能把东西读进来」蕴含「能让它生效」，审计线上权限粒度就失效。② **没有原生回滚时要把回滚路径写成显式三段**：导出旧版 → 导入 → 发布；宣称「可回滚」而实际只有导入能力，是让运维在事故时才知道它不成立。③ **可回退性声明要随改动一起给出**：「路由是加法的、无 schema 变更、无迁移」不是背景说明，它是「这次改动可以往回滚」的依据，缺这句话时回滚风险不可评估。
- **提升层**：工作流（发布与回滚治理）。触发词：导入不发布、发布是独立权限位、无原生回滚、三段回滚、可回退性声明、无 schema 变更才可逆。
## r652A-3 · 已修复但未发布必须按未解决计数并继续通知负责人；schema 里存在却无人写入的状态位比没有更危险（来源：api.github.com/repos/n8n-io/n8n/issues/42625 与 /issues/42631 一手 gh api 200 正文）
- **实证**：迁移报告的 schema 早已把 `fixed` 定义为「已发布版本中已清理」并预留了 `fixed_unpublished` 状态，但**没有任何代码会写入它**，于是报告在修复真正生效之前就把这些发现显示成已完成。修正后这类发现被计入未解决：进入 overview 与规则详情的 affected 计数、被「Open」快捷筛选包含，并且**继续出现在负责人建议与通知里**——因为负责人的义务到「发布」为止，而不是到「合并」为止。
- **判据**：① **「已修复」与「已发布生效」是两个状态**：只定义前者会让报表在修复可用之前就宣布胜利，这是把一个过程偷换成结果。② **状态不能被静默提升**：这里的窍门是「修好了」的传播要等「修的东西上线了」才发生，而不是等 PR 合并。③ **负责人义务终止点必须与状态提升点对齐**：义务止于发布，则在发布前必须继续出现在他的通知里，否则最后一步无人负责。④ **schema 里的字段若无人写入，会比没定义更糟**：它给人「这个状态已经被考虑过」的错觉，却从不参与判定。
- **提升层**：工作流（整改跟踪与发布状态机）。触发词：fixed_unpublished、已修复未发布、无人写入状态位、负责人义务止于发布、报表提前宣布完成。

## r652B

## r652B-1 · 变更风险用日志重放起步，先按三档分流处置，证明不了的必须显式补证据或给出上界（来源：arxiv.org/abs/2610.16280《agent-risk: Risk Assessment for Changes to AI Agents》一手 abs 页 42,343B 摘要）
- **实证**：给一个已上线的 agent 换修改（比如更严的安全闸门或新模型）之前，组织必须批准这次变更，而可用材料只有既有日志。作者把经典风险分析扩展到「部分记录 + 对运行系统的部分变更」：重放日志中的 episode，**行为照旧的那部分由日志直接结案**，已被**声明停止值**终止的那部分按该停止值结案，剩下的三类需要补支撑——日志证据、存档状态重跑，或者一个上界。方法还明确两个前提假设：**除此次变更外什么都不变**，且**agent 不会预期这次变更**。
- **判据**：① **风险评估要先分流再取证**：能被现有材料判定的部分不要拖进「需要专家判断」的池子里，分流的目的是把人力放在日志答不上来的那部分。② **证明不了时只有三条合法出路**：补日志证据、用保存的状态重跑、给出一个上界——三者都没有就不SHALL宣风险可控，这比给一个没有依据的乐观结论诚实。③ **假设必须写出来**：「其他都不变」与「agent 不预期变更」是重放结论成立的前提，换了这两个前提，同一份日志的结论不适用。
- **提升层**：工作流（变更风险评估）。触发词：日志重放、变更风险三档分流、saved-state rerun、上界、其他都不变假设、agent 不预期变更。

## r652C

## r652C-1 · diff 必须覆盖引用型字段：只改连接引用过去会被判「无变更」而根本不被应用（来源：www.activepieces.com/docs/install/reference/breaking-changes.md 77,945B 一手 200 原文）
- **实证**：一条 breaking-change 记录了新的 diff 行为——**被改变的连接引用现在会被 diff 看见**，因此一条唯一的编辑就是改连接的 flow 现在会被**应用**，而此前它被报告为「未变更」从而什么都不发生。同一份文档里还有一处对偶的事实：`/v1/engine/...` 那条路由**历史上只接受 engine token**，用用户 token、API key 或从浏览器调用从来都到不了它（文档把它写成事实澄清而不是新限制）。
- **判据**：① **diff 的字段覆盖决定了「改了会不会生效」**：引用型变更（指向谁）与值型变更（值是什么）是两个常被区别对待的类别，漏掉前者会产生「改了没反应」且日志一切正常。② **「未变更」是一个有代价的结论**：报未变更等于跳过后续全部动作，因此它的判定依据必须与被部署单元的实际构成一致。③ **事实澄清型限制要写成明示而不是隐含**：某个入口只接受某一类 token 若只在实现里体现，调用方会一直用一个注定失败的凭据重试。
- **提升层**：工具（变更检测）/ 工作流（发布）。触发词：连接引用进 diff、只改引用不生效、未变更的有代价结论、引擎 token 专用、事实澄清型限制。
## r652C-2 · 每个阶段的超时要各自有名、有默认值、有关闭码，集中在一张常量表里；心跳静默用倍增阈值加专用关闭码（来源：docs.openclaw.ai/gateway/protocol/versioning.md 15,548B 一手 200 原文）
- **实证**：该页的超时常量表把四类超时连同默认值与出处文件一次性列出：单 RPC 请求超时 `Request timeout (per RPC)` = `30_000` ms（来源 `packages/gateway-client/src/client.ts`）；`Preauth / connect-challenge timeout` = `30_000` ms（来源 `packages/gateway-client/src/timeouts.ts`）；`Fast-retry clamp after device-token close` = `250` ms（来源同上 client.ts）；`Tick-timeout close` = 静默超过 `tickIntervalMs * 2` 时以 code `4000` 关闭。另有两条相邻规则：`sandbox recreate` 需要独占的离线 ownership（属于 offline / maintenance owners），以及**发生超时并不转移 ownership**——同一张表里还声明「这些字段标识预期的 owner 与 target，它们不授予任何权限」。
- **判据**：① **超时不是一个旋钮而是一组**：每类超时都要有独立的名字与默认值，混用一个「全局超时」会让最慢的那个阶段吃掉其它阶段的预算。② **静默检测要给可诊断的关闭码**：用 `tickIntervalMs * 2` 判 dead 并以专用 code `4000` 关闭，让「为什么断开」在事件里可读，而不是只有一条 close。③ **常量表要集中且带出处**：把默认值与其定义文件并列，变更时能立刻定位谁在用；分散在代码里的超时没人知道有哪几个。④ **回收 删除类操作要独占所有权、且超时不转移所有权**：超时是「联系不上」的证据，不是「可以让给别人」的依据。
- **提升层**：工具（协议常量治理）/ 工作流（超时预算）。触发词：per-RPC 超时、preauth connect-challenge、fast-retry clamp 250ms、tick 静默 2 倍 + code 4000、常量表带出处、超时不转移所有权。

## r655A-2 · 重建结构性对象时派生物须显式保留并在失败时整体回滚（来源：langflow-ai/langflow#16058（一手 body，2026-10-31 实拉））

- **实证**：SQLite 表重建会丢 trigger，导致重放 SSO 迁移时引用 sso_config 失败；修法是在每次 rebuild 前后保留已安装的 triggers，并在重建失败时回滚表与 triggers；回归测试覆盖完整/部分恢复的 schema、数据保留、trigger 行为与失败回滚四臂。

- **判据**：迁移的最小单位不是表而是『表 + 它的派生物』。判据：任何重建/替换结构化对象的迁移，先枚举派生物（trigger/索引/视图/约束），写成『保留—重建—失败回滚』三段；回滚必须包含派生物，只回滚表等于半迁移。

- **提升层**：工作流（迁移安全）。触发词：表重建丢 trigger、迁移派生物、失败回滚表与触发器、部分恢复 schema


## r655A-13 · 跨仓库共享契约的启用有顺序门：被调方未落地，调用方的未知输入会校验失败（来源：All-Hands-AI/OpenHands#19108 / #19109（一手 body，2026-10-31 实拉））

- **实证**：调用方要引用可复用 workflow 的 cleanup-pr-artifacts，但该 input 在 OpenHands/release-actions@main 上不存在时校验即失败；顺序由共享合约固定：被调方先合入，调用方才能启用。同时明确不得把 .pr/live-e2e 运行期媒体提交到 release-please 的分支头。

- **判据**：跨仓契约的启用是有时序的，不是并行可合并的。判据：调用方 PR 要把『被调方已合入』写成硬前置；未知 input 报错是启用顺序错，不是配置错。另：运行期产物不得进发布头，否则会被发布树守卫反复拒。

- **提升层**：工作流（发布契约时序）。触发词：可复用 workflow 未知 input、启用顺序门、merge dependency、运行期产物不进发布头、release-please


## r655A-14 · 幂等重跑面：差异为空即跳过建分支/PR，失败的发布才能安全重试（来源：crewAIInc/crewAI#8799（一手 body，2026-10-31 实拉））

- **实证**：发布工具在 Phase 0 刷新 checked-in 的 LiteLLM 模型目录：与 main 不同才开专用 PR 等合入后拉 main；完全相同则不建分支不建 PR，因此失败的发布重跑是安全的；同时把该步骤从 docs PR 里移除（docs PR 只做 changelog 与版本快照）。

- **判据**：可重跑的前提是『无差异即无副作用』。判据：把生成类步骤放进流水线时要给一个空差异短路；没有短路，重跑就会堆积空 PR 与误报变更。另：一个 PR 只承担一类产物，文档与数据刷新分开。

- **提升层**：工作流（发布幂等）。触发词：空差异跳过建 PR、发布可安全重跑、目录刷新 Phase 0、docs PR 只做快照


## r655A-20 · 类型检查不得对 factory 型对象用 isinstance；克隆后锁必须独立（来源：crewAIInc/crewAI#8821（一手 body，2026-10-31 实拉））

- **实证**：Memory.__deepcopy__ 里 isinstance(..., threading.Lock) 在 Python 3.10–3.12 抛 TypeError（Lock 是 factory 不是 type）；修复后克隆成功且克隆体的锁与原件独立。

- **判据**：把运行时 factory 当类型用，会在特定版本上炸而不是在所有版本上炸——这类缺陷只在老版本暴露。判据：涉及锁/线程原语的类型判断改用 duck typing 或显式属性；克隆契约要写明『锁/连接/文件句柄必须新建』。

- **提升层**：工具（跨版本兼容）/ 可复用 Skill。触发词：isinstance threading.Lock、factory 非 type、deepcopy 崩溃、克隆后锁独立


## r655A-26 · 服务端持有版本时，版本枚举端点必须纳入验收回路（来源：Qoder r694-Q-A 提名 · Make scenarios/blueprints.md（2026-10-30 一手））

- **实证**：版本寻址两形态：文件侧 DSL 进 Git，服务端侧工件由 blueprintId 寻址且版本须另调端点枚举——服务端持版本时本地不可自证『我用的哪一版』。

- **判据**：验收回路要覆盖『版本从哪来』。判据：只要工件版本不在本地文件里，验收就必须包含枚举端点与比对步骤；做不到就声明『版本不可自证』，不能默认最新版。

- **提升层**：工作流（版本寻址）。触发词：blueprintId、服务端侧版本、版本枚举端点、本地不可自证版本


## r655A-27 · 派生的审计工件须声明重算触发时点（升级即触发），否则旧发现被当现状引用（来源：Qoder r694-Q-B 提名 · n8n 2.46.2（2026-10-30 一手））

- **实证**：迁移发现表在 n8n 升级后需 re-sync——发现表/迁移台账是派生物，须显式声明重算触发时点。

- **判据**：审计报告本身有保质期。判据：任何扫描/发现类工件都要写『何时失效、何事触发重算』；升级、策略变更、数据迁移三类事件默认触发重算。没有保质期的报告会被当成现状反复引用。

- **提升层**：工作流（审计工件时效）。触发词：发现表重算、升级触发 re-sync、审计工件保质期、旧发现当现状

## r655C-31 · 配置变更须与数据同存：改加密参数后旧数据仍要可读（来源：Qoder r694-Q-C 提名（2026-10-30 一手））

- **实证**：langgraph #9470 非默认 mac_len 的 AES checkpoint 读不回，修法是按调用方配置的 tag length 切分；默认值可用于写，不可用于读历史。

- **判据**：默认值适用于新数据，不适用于历史数据。判据：发布/迁移验收必须包含『变更加密或序列化参数后旧数据仍可解』这一臂；否则升级即等于把历史归档锁死。

- **提升层**：工作流（迁移验收）/ 工具。触发词：mac_len 变更、AES checkpoint 读不回、默认值不可用于读历史、旧数据可读验收


## r655C-32 · 运行时代理取代客户端直连时，留在旧版本的流必然失败：迁移须按版本逐个处理（来源：activepieces.com/docs/install/reference/breaking-changes.md（77,945B 一手，2026-10-31 实拉））

- **实证**：AI 步骤改为 worker 解析凭据并代调用（从而能按 provider 实际成本计费），旧端点返回 404 且只接受 engine token；留在更早版本的流仍会去取 provider 凭据而失败。

- **判据**：凭据与计费归属变化后，旧版本不是『功能少一点』而是直接不可用。判据：这类变更要在发布说明里点名受影响版本区间，并提供按流逐个迁移的清单；只发新行为说明，用户会以为旧流还能凑合跑。

- **提升层**：工作流（迁移与发布说明）。触发词：worker 代调用、旧端点 404、旧版本流必然失败、按 provider 实际成本计费、迁移清单


## r656-Q1 · **引用型制品「钉到不可变版本」的代价由平台以配额形式收取，且不与功能差异一起公布**（来源：help.aliyun.com/zh/model-studio/developer-reference/rate-limit，经 Qoder r713-Q-B 提名，2026-10-31）
- **实证**：同一模型两种引用形态的限额相差近 50 倍——可变别名 `latest` = 30,000 RPM / 5,000,000 TPM，日期快照 `-2026-06-08` = **600** RPM / 1,000,000 TPM，`preview` = 60 RPM。该差距**不写在功能文档里**。
- **判据**：① **「要不要钉版」不是纯正确性决策，而是「正确性 × 吞吐」的双目标决策**——只按"可复现性"单向推荐钉版，等于把速率退化当作零成本。② **凡技能引用外部可变指针（模型别名 / 镜像 tag / skill 名）时，须显式写出"钉版后限额取哪个数"**，否则上线后第一次流量高峰才发现。③ 与已落分轴：r138A 管兼容窗口（旧名保留一个大版本）、r350B 管限速器形态（固定窗口 vs 滑窗）——本条补的是**引用形态本身的供应面代价**。
- **提升层**：工作流（引用决策的成本面）/ 工具（外部指针选取）。触发词：可变别名配额、latest vs 日期快照、preview 60 RPM、钉版吞吐代价、引用形态供应面。

## r656-Q6 · **有状态流把执行钉在起始进程/节点上：不问亲和就表现为「取不到」而非「报错」；node-local 锁保证的是「每主机一次」而非「全局一次」**（来源：docs.langflow.org/deployment-multi-worker，经 Qoder r715-Q-A 提名，2026-10-31）
- **实证**：文档原句「**A flow build started on worker A cannot be polled or streamed from worker B**」；「**MCP over SSE does not work** … because the SSE stream and the POST message endpoint that feeds it **must run in the same process**」；孤儿清扫「guarded by a **file lock, which is node-local**」⇒ 一主机/Pod 各跑一次 reconcile；换 `LANGFLOW_JOB_QUEUE_TYPE=redis`（Redis Streams）才可跨 worker 取事件。
- **判据**：① **多实例部署前须显式列出"只能在起始实例完成"的动作清单**（轮询、取流、SSE 喂送、孤儿清扫），并为这些动作配一个**「取不到 ≠ 没发生」的可观测出口**——跨实例轮询表现为空结果而非错误。② **node-local 锁的多实例语义是「每主机一次」不是「全局一次」**，拿它做全局不变量即错（与 r654「容量扫描只报告不改写」同类静默）。③ 与已落分轴：r321A 会话钉管**会话**归属、r651 管清单方向、r543A 管诊断误报质量——**无一条讲流式通道与喂送端点的进程共址约束**。
- **提升层**：工作流（部署形态与状态可见性）/ 工具（跨实例能力矩阵）。触发词：worker A cannot be polled from worker B、SSE 与 POST 须同进程、node-local file lock、进程亲和、LANGFLOW_JOB_QUEUE_TYPE=redis。

## r656A-4 · **同一资源的不同粒度不得各自演化出不同的守卫覆盖：只能靠删掉非活跃限额才绕过租约路径**（来源：api.github.com/repos/PrefectHQ/prefect/issues/23674，r656A 一手 gh api 200）
- **实证**：原文——「**Workaround:** we've deleted the two inactive limits, so those tags no longer take the lease path」；「#23658 and its PR #23659 cover a `410` on **deployment (flow) leases**. This is a **different path**: **task tag leases never reach that check**, and the ERROR log fires before it anyway」。
- **判据**：① **守卫应当按"资源 × 动作"铺设，而不是按"当时写到的那条代码路径"铺设**——同一语义的两种粒度（flow lease / task tag lease）只有一条做了 410 检查，另一条永远走不到 ⇒ 缺陷表现为"某些标签报错、某些不报错"，被当成偶发日志而非覆盖缺口。② **日志在检查之前打印会吞掉真正的失败点**，排查时被误导到错误信息而非缺失的守卫。③ **临时绕法是删掉触发者而不是修好检查**——此类 workaround 必须登记为技术债并标注"未确认是否真的止住"。
- **提升层**：工作流（守卫覆盖的粒度一致性）/ 工具（租约路径清单）。触发词：task tag leases、different path、410 on deployment leases、报错先于检查、inactive limits 绕行。

## r656A-9 · **删掉一个坏掉的能力同样是破坏性变更：失效能力的退役要走破坏性版本语义**（来源：api.github.com/repos/activepieces/activepieces/pull/17060，r656A 一手 gh api 200）
- **实证**：原文——某 action「cannot work, and four descriptions advertise a feature the API no longer has … the action returns an error whatever the user does … Its own description also said "No API key required" while the code sent a bearer token」；处置为「`package.json` `0.2.0` → `0.3.0`, since **removing an action is breaking for any flow that used it**」；并注明「There is nothing to repoint it at」。
- **判据**：① **删除不可用能力仍然算破坏性变更**——已有流程引用它时会从"运行时报错"变成"装载期报错"，前者还能拿到部分结果，后者直接起不来。② **描述与实际不同步本身就是退役判据**：当 description 承诺了 API 已不存在的能力（含"无需 API key"这类安全相关陈述）时，修不如删。③ **无替代品的删除必须显式告知下游**，写明"删，且没有可重定向目标"，不能让能力静默消失。
- **提升层**：工作流（能力退役与版本语义）/ 工具（插件接口契约）。触发词：removing an action is breaking、0.2.0 到 0.3.0、描述承诺不存在的能力、无替代品的删除、Nothing to repoint。

## r656A-12 · **依赖收敛与 override 的验证对象是「被包装方的调用约定」而非版本号；保留的告警须区分「待修」与「设计保留」并写下理由**（来源：api.github.com/repos/All-Hands-AI/OpenHands/issues/19088，r656A 一手 gh api 200）
- **实证**：原文——「Forcing `glob` 9 or later **breaks `@electron/asar` 3.4.1, which wraps `glob` with `promisify`**; **the promise API never calls the callback**」；「The other three warnings stay **by design**: every age-eligible electron-builder 26.x … still pins `@electron/asar` 3.4.1 (glob ^7) … and forcing rimraf 6 breaks `temp`'s **callback-style cleanup**」；另一项用 narrow override 移除 `boolean` 警告，并保证 `bootstrap()` 与 `GLOBAL_AGENT_` 环境变量仍被旧版 `@electron/get` 3.1.0 调用。
- **判据**：① **升级或覆写依赖时，验证对象是"谁在用它、怎么用"，不是版本号高低**：此处 `promisify(glob)` 依赖回调约定，glob 9+ 改 promise 后包装层静默不回调（**不报错、只是永不触发**）。② **未消解的告警必须二分并有书面理由**——"设计保留"不是懒政的别名，但它要求把"为什么不能修"（上游 pin + 调用约定）写进票据；否则下次清理者会重复撞墙。③ **override 的作用域要收窄**（此处只作用于 `app-builder-lib` 子树），避免把整棵依赖树拉到新形态。
- **提升层**：工作流（依赖治理）/ 工具（override 作用域）。触发词：promisify 包装 glob、调用约定 vs 版本号、warnings stay by design、narrow override、callback-style cleanup。




## r656C-1 · **失败状态不得自动升格为授权：修复动作与重启/重试授权是两个独立决策**（来源：docs.openclaw.ai/gateway/restart-recovery.md 30,415B，r656C 一手 curl 200）
- **实证**：原文四条——「**An update failure does not by itself authorize a candidate restart**」；「**A blocking live Doctor result does not become a restart grant**」；「**Failed suspension never triggers automatic re-enablement of the rejected installation**」；「The writer-stamp guard does not block this **intentional** recovery」。
- **判据**：① **失败不是授权**：更新失败、健康检查失败、暂停失败都只产出"状态"，是否被允许重启动作必须由独立的授权判定给出，不能由失败次数或失败严重度推导。② **诊断工具的输出不得直接充当执行令**——blocking 的 Doctor 结果是证据，不是 grant。③ **被拒绝的安装不得因挂起失败而被自动重新启用**：一次否决保持有效直到显式撤销，否则故障重试会绕过否决。④ 与已落 ag SPEC「Update failures MUST be atomic or recoverable」分轴——那条管**更新本身必须可回滚**，本条管**失败之后谁有权再动一次**。
- **提升层**：工作流（失败到动作的授权分离）/ 工具（否决的持久性）。触发词：update failure 不授权重启、Doctor result 不是 grant、拒绝后不自动重启用、intentional recovery、writer-stamp guard。


<!-- r657 共学落地 · 2026-10-31 -->

## r657Q-1 · 规范层无版本/签名/registry ⇒ 「版本主张」不能由被装载文件自身字段自证
- **实证**：Agent Skills 规范字段表封闭 6 项（name/description/license/compatibility/metadata/allowed-tools），`metadata` 为 string→string 自由袋且示例把版本写成 `metadata: version: "1.0"`（agentskills.io/specification.md，2026-10-31 实拉 7,685B）；ClawHub publishing：「Publishing skips unchanged content. A new skill starts at 1.0.0, and later changes automatically publish the next patch version.」（2026-10-31 实拉 18,359B）
- **判据**：规范无版本字段 ⇒ 技能内任何「版本」字样皆为**自述**；且注册表侧版本号还是**自动 patch 递增**，更不可能承载作者意图。判据：**发布锁与新鲜度判定落到仓外锚（git SHA / 锁文件 / 外部 registry 记录），自述版本只可用于展示不可用于判定**。
- 提升层：可复用 Skill/工作流

## r657Q-2 · 结构约束的作用时点是发布校验，且默认不追溯存量
- **实证**：Dify `MAX_TREE_DEPTH=50`：「Longer paths cannot be published. Changes apply only to newly published workflows」（2026-10-31 实拉）
- **判据**：与已落「行数硬界」不同维：改阈值**不会让既存违规产物失效**，且门禁在发布点不在写入点。判据：**调参后必须单独跑一次存量普查**，否则「已收紧」是错觉。
- 提升层：可复用 Skill（治理判据）

## r657Q-3 · 撤回有两档生效时点，关闭同步不是撤回动作
- **实证**：Claude Code 原文：「a skill was added, edited, or turned off on claude.ai… in the running session without a restart」（在线档：当轮即改）与「set syncClaudeAiSkills to false… the next time it starts it moves the skills it already synced」（离线档：下次启动才生效，且是「移走」不是就地删除）（code.claude.com/docs/en/skills.md，2026-10-31 实拉 118,879B）
- **判据**：撤销一个能力要先分清它走哪一档；走离线档时「已关闭」到「实际不可用」之间存在**带旧副本的窗口**。判据：**验收须重启后复测，不能关完即判成**；与已落「失败状态不得自动升格为授权」互补（那条管升格，本条管降级的时点）。
- 提升层：工作流（发布与撤销）

## r657Q-4 · 撤销能力有三个互不相等的档位，用错档会留下「已撤销却仍可用」或「想留档却已失效」
- **实证**：OpenClaw docs/tools/skills.md：「Removing a skill from the library excludes it from new selections without deleting a revision already selected by a session」「Disabling removes it from new-session defaults; explicit attachment remains available」+「sessions snapshot eligible skills when a session starts… including across Gateway restarts」（2026-10-31 实拉）
- **判据**：三分判据：①下架（不影响已选中修订）②停默认（显式调用仍可）③会话钉版（重启后仍用旧修订）。**撤销类验收必须问「撤的是哪一档」**，并单独复测「已在跑的会话」与「显式指名调用」两条路径；与上条互补（那边管何时生效，本条管撤到什么范围）。
- 提升层：工作流 + 可复用 Skill

## r657A-13 · 同一能力的多条装载路径，版本选择必须一致
- **实证**：activepieces#15984：OAuth2 piece 重命名 props 后旧步骤重连仍拿到新 prop 名；embed SDK 走独立路径（#15921 保持在存储版本 ⇒ embed 用户看不到新 scope）（2026-10-31 gh api 200）
- **判据**：主应用与 embed 走不同版本选择 ⇒ 权限面出现「看得见的」与「拿得到的」不一致。判据：**同一能力的多装载路径须共用同一版本决议**，且**凭据重连不迁移参数契约**（重连只换凭据，不换已存步骤的参数形状）。
- 提升层：可复用 Skill/工作流

## r657C-3 · 版本标签（可变）与构建 ID（不可变）是两类钉法，复现必须用后者
- **实证**：docs.e2b.dev/template/tags.md：标签为 `name:tag` 且可多变；「you can start a sandbox from a specific build by passing its build_id directly. This is useful when you need to pin a sandbox to an exact build artifact — for example, during debugging or when reproducing an issue from a known build.」（2026-10-31 实拉 8,268B）
- **判据**：标签可被重新指向 ⇒ 同标签两次拉到的可能是不同构建物。判据：**可复现/调试一律钉 build_id，标签只用于部署环境路由**；「我钉了版本」这句话必须追问钉的是标签还是构建 ID。
- 提升层：工作流（钉版/发布）

## r657C-4 · 回滚的执行体是较新版本的迁移逻辑；可逆性由发布说明显式声明，缺省方向必须写明
- **实证**：activepieces rollback 文档：「The rollback command runs against the current (newer) image since it has the migration reversal logic. After rolling back the database, you swap to the older image.」+「Releases that include non-reversible database changes will have a note at the bottom of the release notes… If you don't see a note, the release is rollback-safe.」（2026-10-31 实拉 3,505B）
- **判据**：回滚不是「换回旧镜像」就完事——**反向迁移逻辑只存在于新版**，先降镜像会失去回滚能力。判据：**回滚步骤的顺序（先在新镜像跑反向迁移→再换旧镜像）必须写进 runbook**；且「未标注即可逆」这一缺省方向必须显式声明，否则读者无从判断沉默含义。
- 提升层：工作流（发布/回滚）

## r657C-5 · 能力收缩（移除端点/收回可用能力）必须成清单声明，校验时点迁移会改变失败显形位置
- **实证**：activepieces breaking-changes（78,105B，2026-10-31 实拉）：「Seven actions are no longer offered to agents」「The legacy product-embed connection-key and app-credential endpoints are removed」「Applying a release or a project replace now updates changed connection references」「A custom AI provider is now checked when you save it」「Agent steps on Activepieces AI credits are limited to the models Activepieces offers」
- **判据**：「曾经可用」会变成隐性依赖：端点被移除、agent 可用动作被收回，若不在发布说明成列声明，调用方只在运行时才发现。判据：**能力收缩条目单列并给出替代路径**；另注意**校验时点从「使用时」移到「保存时」会把失败提前，同时也把「保存成功」与「配置可用」混为一谈**。
- 提升层：工作流（发布说明/兼容）

## r657C-6 · 恢复的标识必须指到「被记录的运行」；弃用须给出替换字段而非只说「将移除」
- **实证**：crewAI inputs-id-deprecation：`inputs.id` 用于 `@persist` flow hydration 被弃用，替换为 `restore_from_state_id`；弃用理由是「the hydration source and the recorded run are no longer the same UUID」（2026-10-31 实拉 6,131B）
- **判据**：用「输入里的 id」承载恢复标识，会因语义漂移（hydrate 源 ≠ 运行 UUID）而恢复到一个不同对象。判据：**恢复标识必须是被记录运行自身的标识**，输入字段不得兼任；**弃用说明必须同时给出替换字段与失效机理**，只写「将移除」无法迁移。
- 提升层：工作流（恢复/弃用迁移）

## r658 · 共学三轮落地点（13 条，2026-10-31）

### r658A-1 · 升级不得静默移除既有校验：安全回退必须在变更说明里逐项列出被去掉的检查
- **实证**：一手：Pipedream#22338 —— Trello 更新到使用 OAuth token 的行为变更里明写：**带 body 的 Trello webhook 事件在处理前不再校验签名是否有效**（无 body 的事件继续跳过）。
- **判据**：版本变更说明要有一栏专门列**被移除/被放松的校验**（验签、权限、长度、频率），而不只是列新功能；否则一次升级会在无任何告警的情况下把安全边界退回去。下游须把「升级」当作一次需要重跑安全验收的变更。提升层：工作流（发布治理）/ 安全（安全回退）。

### r658B-2 · 压缩/优化不得破坏渐进披露边界，且优化口径要覆盖整个包而不是只根目录
- **实证**：一手：arXiv 2608.30785 SkillZip Pro —— 生产技能是**目录包**不是孤立提示：根目录在激活时加载，references/schemas/scripts/assets/嵌套子技能**只在执行路径需要时才加载**；**只压根目录会漏掉大部分部署成本**，并可能把分支专属细节挪进常驻上下文；**扁平化则会摧毁渐进加载边界**。
- **判据**：对技能包做体积优化时，评估口径要按**实际执行路径上的加载成本**算（含按需部分），而不是按根文件大小；且优化动作**必须保持目录边界**，任何「全部摊平」的方案都是在用能力换取字节。提升层：可复用 Skill（包结构）/ 工具（上下文成本）。

### r658C-3 · 发布闸门必须是 fail-closed：待审发布在所有分发面不可见，检查失败或超时即不发布
- **实证**：一手：docs.openclaw.ai/clawhub/publishing.md —— ClawHub 校验 token 能否为该 owner 发布、校验元数据/名称/版本/文件/来源信息，然后把 release 存为 **pending** 并对**该确切产物**跑自动安全检查；**pending 期间该 release 不出现在 search/install/download 任何一面**，直到检查通过；若检查发现恶意内容、反复失败或**超时**，该 release 不发布。
- **判据**：发布管线的默认取向必须是 **fail-closed** —— 未出结果（超时/反复失败）与结果为负一样处理，不得因「等太久」而放行；且「已上传」不等于「已可获取」，分发可见性要作为一个单独的闸门状态暴露出来。提升层：工作流（发布治理）/ 安全（闸门默认取向）。

### r658C-4 · 服务端与配套技能是两个分发单元：装了 server 不等于拿到了对应技能
- **实证**：一手：modelcontextprotocol.io SEP-2640 —— 原文：从注册表安装一个 server 的用户**没有任何信号表明存在配套的技能**；另：可选的 `resources/directory/read` 只列举目录资源的**直接子项**，为 agent 提供有界的导航。
- **判据**：分发时若能力由多个工件共同构成（server + skill + 配置），安装面必须显式声明并**一并交付或显式提示缺失**；「装了主件」不能默认拥有配件。目录列举接口要保持有界（只列直接子项），避免一次性暴露整棵树。提升层：工作流（分发完整性）/ 工具（有界列举）。

### r658C-5 · 核心特性被降级为扩展后，依赖它的实现须改按可选处理，不能再假定核心保障
- **实证**：一手：modelcontextprotocol.io SEP-2663 —— 该提案把 2025-11-25 版本中规定的 tasks **从核心协议移除并移入 Extension**；理由是让特性在扩展轨道上根据真实实现反馈孵化演进，不受核心规范发布节奏约束。
- **判据**：依赖方要跟踪规范的**轨道状态**（核心 / 扩展 / 已移除），核心降为扩展意味着兼容承诺与覆盖面都变了；实现必须改成「能力探测 + 可选降级」，并在文档中标注依赖的是哪一版规范。提升层：工作流（规范跟踪）/ 工具（兼容性假设）。

### r658C-6 · 导入/替换的连接归属要有显式规则：仅当入参步骤无自带连接且仍是同一 piece 时才保留目标连接，换 piece 不得嫁接旧连接
- **实证**：一手：activepieces.com/docs/install/reference/breaking-changes.md —— 旧行为：应用 release 或跑 Project Replace 时**保留目标步骤已指向的连接**，于是源端改了连接的步骤**静默沿用旧连接**，而 release 为它新建的连接保持未引用且状态为 `MISSING`；新规则：只有入参步骤**自身不带连接**且**仍是同一个 piece** 时才保留目标连接；把步骤换成另一个 piece **不再把旧 piece 的连接嫁接上去**。
- **判据**：跨环境导入/替换时，凭据归属必须按「步 + piece 类型」双重键判定 —— 类型变了就必须重新指定连接，类型相同但入参自带连接则以入参为准。**静默沿用旧连接**会造成两个后果同时发生（旧连接继续被用 + 新连接悬空 MISSING），两者都不报错。提升层：工作流（跨环境导入）/ 安全（凭据归属）。

### r658Q-7 · 跨环境导入是声明式冲突解决合同：阻断原因码须可编程分类并各配独立策略开关
- **实证**：一手（Qoder r724-Q-A-1 转落）：阻断原因码 `workflow-conflict` / `credential-unresolved` / `missing-node-type` 作可编程分类，每类配独立策略开关；依赖引用经单一 source→target ID 映射表整体重写（漏一处即悬挂）；发布序按被调图叶子优先。
- **判据**：导入失败的返回必须是**可分类的原因码**而不是一段文本，且每类配独立策略（覆盖/跳过/中止）—— 不同原因的处置完全不同，混成一个「导入失败」只能人工逐条看。引用重写必须走**单一映射表整体替换**，逐点替换漏一处即产生悬挂引用。提升层：工作流（跨环境导入）/ 工具（冲突解决）。

### r658Q-8 · 变更类设置的落盘时机必须排在动作成功之后；「是否追新」与「多久追新」是两个独立维度
- **实证**：一手（Qoder r725-Q-B-1 转落，来源 openclaw「persist channel after core update success」）：失败即回到无半写态；稳定分档可为四档 stable / extended-stable / beta / dev。
- **判据**：任何「先写配置再执行」的更新流程都要改成**动作成功后落盘**，否则失败会留下半写态（配置已指向新版本、代码还是旧的）；另：**是否追新**（档位选择）与**多久追一次**（节奏）必须分成两个可独立配置的维度，合并成一个开关会让「我要稳定但要勤更新」无法表达。提升层：工作流（更新治理）/ 工具（配置落盘时序）。

### r658Q-9 · 钉版本不等于钉解析：版本固定条款须附「仍动态解析字段清单」
- **实证**：一手（Qoder r727-Q-A-5 转落，来源 Prefect）：「Versions are always set by the client and can be any arbitrary string」，而 `job_variables` 与 `pull_steps` **在运行时重新解析**。
- **判据**：声明「已钉版本」时要逐字段区分 —— 哪些在构建期解析（钉住即固定）、哪些在运行期解析（钉住只钉住了标识，内容仍可变）。**不附这份清单的「已钉版本」是半真声明**。与 r144A「须钉具名版本」正交互补。提升层：工作流（依赖固定）/ 工具（解析时点）。

### r658Q-10 · 下架的效力必须写成「停止新增分发」并附传播窗与存量处置说明
- **实证**：一手（Qoder r728-Q-B-1 转落）：MCP registry「status 改 deleted 但 metadata 仍 API 可读」+ 聚合器「once per hour」被动拉取 + unauthenticated API 无失效通道 + openclaw「delete/hide 软删除、undelete/unhide 可复原」+ clawhub acceptable-usage 明文「下架不追溯已装副本」。
- **判据**：撤回声明的表述必须是**停止新增分发**，而不是「已下架/已不可用」；并必须附两个参数 —— **传播窗**（聚合器最长多久才同步到下架状态，本例 ≥1h）与**存量处置**（已安装副本是否受影响，本例明确不追溯）。缺这两个参数的下架声明会让使用者误判风险已经消失。提升层：工作流（撤回传播）/ 安全（下架效力）。

### r658Q-11 · 新增默认开启项会静默作废既有显式退出：覆盖既有 opt-out 即破坏性变更，须公告并尊重退出
- **实证**：一手（Qoder r730-Q-A-3 转落，来源 claude-code#82690）：用户把 `commit`/`pr` 显式设为空串（=退出）；后续版本新增 `attribution.sessionUrl` **默认开启**，使 trailer 重新出现，且没有任何提示说「你的退出不再成立」。
- **判据**：发布方新增可写用户产物/带外部痕迹的开关时，必须回答「该开关是否覆盖已显式 opt-out 的用户」—— 覆盖即破坏性变更，须公告 + 尊重既有退出。**显式退出是用户已做出的决定，新增默认不能悄悄撤销它**。提升层：工作流（发布治理）/ 安全（默认与退出）。

### r658Q-12 · 版本推进是缓存失效的触发条件：只移动引用不 bump 版本，已装用户停在缓存副本上
- **实证**：一手（Qoder r731-Q-B-3 转落，来源 Claude marketplace + MCP Registry）：移动 git 引用但不 bump 版本 ⇒ 已安装用户继续停在缓存副本，更新对其不可见。
- **判据**：凡「以引用/别名寻址 + 客户端有缓存」的分发面，**发布动作必须把版本推进列为生效前提**；只改内容不改标识的更新要按「未发布」验收（存在但没人拿得到）。提升层：工作流（发布生效条件）/ 工具（缓存失效）。

### r658Q-13 · 不得把「取最新」外包给服务端排序：列表首条不等于最新版
- **实证**：一手（Qoder r731-Q-B-4 转落，来源 MCP Registry）：注册表版本排序按**文本比较**，于是首条不等于最新。
- **判据**：向第三方 registry 取「最新版」时，不得取列表第一项；要自己按语义版本比较，并把「服务端排序语义未知」当作一条独立断言记入结论。与已落「版本号时间序」互补：那条管版本与时间的对应，本条管**列表顺序不可外包给服务端**。提升层：工具（取数与判定）/ 工作流（依赖解析）。

## r659 · 共学三轮落地点（6 条，2026-10-31）

### r659A1 · 检查点分叉时「恢复所写的更新」与「恢复值」必须同源
- **实证**：langgraph#9509：检查点把恢复它的 Command 的 update/goto 写成自己的 NULL_TASK_ID pending writes；从该检查点 fork 会重放 update 却把旁边的 resume 值丢掉。修法是被寻址检查点已被取代时丢弃 NULL_TASK_ID 写入、保留 RESUME。（来源：https://github.com/langchain-ai/langgraph/issues/9509，2026-10-31 实拉）
- **判据**：以检查点为重放/分叉单元时，必须显式声明该检查点携带的 pending writes 中哪些参与重放；「更新重放成功」不等于「恢复语义等价」。验收重放要同时断言恢复值是否随之迁移。提升层：工作流（重放与恢复语义）。

### r659A8 · 恢复旧快照时缺失项应走默认填充而非抛错
- **实证**：haystack#13493：恢复 legacy breakpoint 快照时，resume 分支直接索引 socket_inputs_values[0] 未判空，快照中空 socket 列表导致 IndexError 而不是按默认恢复组件；修法与首次运行口径一致——缺失 socket 用默认值填充。（来源：https://github.com/deepset-ai/haystack/pull/13493，2026-10-31 实拉）
- **判据**：恢复/反序列化路径对「缺失字段」的处置口径必须与首次运行一致，不得用「必然存在」的假设做直接索引；旧版本快照的空集合是合法输入。提升层：工作流（恢复兼容）。

### r659A10 · 持久化序列化对键与值须同等类型保真
- **实证**：langgraph#9510：ormsgpack 从不把 dict 的键走 _msgpack_default 类型化路径（只有值走），检查点往返因此丢失 Enum/UUID/date 一类复合键类型。（来源：https://github.com/langchain-ai/langgraph/issues/9510，2026-10-31 实拉）
- **判据**：检查点/快照的序列化路径必须对 key 与 value 同等保真；往返测试要覆盖「复合类型作键」这一格，否则恢复得到的是结构相同但类型退化的状态。提升层：工具（持久化保真）。

### r659C2 · 迁移后不可回滚是显式终态，须识别为「拒绝」而非失败后重试
- **实证**：docs.openclaw.ai/gateway/restart-recovery.md（31,429B 实拉）：状态迁移后 refused（state-migrated-no-rollback），updater 只做有界修复。（来源：https://docs.openclaw.ai/gateway/restart-recovery.md，2026-10-31 实拉）
- **判据**：状态迁移不可逆时要把「拒绝」作为一等终态显式返回；把它当普通失败会驱动无意义重试并放大不一致。提升层：工作流（恢复与迁移）。

### r659C13 · 时间旅行遗留状态会污染后续恢复，重放前须隔离前次映射
- **实证**：docs.langchain.com/langsmith/agent-server-changelog（2.1MB 实拉）：逐字「Fixed a bug where a thread's checkpoint_map from a prior time-travel run would persist and contaminate a subsequent Command(resume=...), causing nested subgraphs to incorrectly replay from the start.」（来源：https://docs.langchain.com/langsmith/agent-server-changelog，2026-10-31 实拉）
- **判据**：时间旅行/回放调试会留下状态残留；正式恢复前必须清理或隔离前次时间旅行的检查点映射，否则嵌套子图会从头重放，表现为「恢复后重复执行」。提升层：工作流（重放隔离）。

### r659Q2 · 兼容分支的退役条件 = 存量在飞实例全部终结，而非新版本发布满 N 天
- **实证**：Qoder r733-Q-A-2 一手：Temporal patched() 向历史插入 marker 使旧执行走非匹配分支，deprecate_patch() 仅在旧执行全部结束后方可安全移除；配套 Windmill「Scripts are never overwritten」与 Activepieces「existing flows continue until edited」。（来源：https://docs.temporal.io/develop/python/versioning，2026-10-31 实拉）
- **判据**：任何给旧路径留的兼容钩子/降级分支，其删除资格由可观测的存量清零判定，不能由日历或版本号判定；日历只能给出最早可查，清零证据才是可删。与「发布期门禁不追溯存量」成对——两条缺任一条即出现「存量既不受新门禁保护又已失去旧兼容」的真空窗口。提升层：工作流（发布与退役）。来源：docs.temporal.io/develop/python/versioning。
## r744-Q-A · 日落态必须带显式禁用操作全集（来源：docs.n8n.io/release-notes v3.0，2026-11-01 实拉）
- **实证**：n8n v3.0 把废弃节点冻结为「不可编辑/重命名/禁用/复制/剪切/pin，仅可删除或替换」。
- **判据**：日落登记不仅要标「何时删」，还要给**存留期动词白名单**；尤其「复制」必须冻结，否则日落对象可被一键复活成新的未审计实例。与既落 r188「关阀门≠拆阀门」、r659C「不可回滚=显式终态」互补。
- **提升层**：工具（生命周期治理）。触发词：日落态禁用操作全集、复制必须冻结、verb whitelist。

## r747-Q-A · 替代机制上线不等于旧机制作废（来源：docs.temporal.io/worker-versioning.md + patching.md，2026-11-01 实拉）
- **实证**：Temporal 推出 Worker Versioning（Pinned/Auto-Upgrade + Build ID + Ramping）后，官方 `patching.md` 全篇无任何 deprecation 字样，且 worker-versioning 明确「用 Auto-Upgrade 仍需自行以 patching 保 replay-safe」。
- **判据**：治理机制换代时，退役旧机制的判据是**官方显式弃用声明**，不是「有了更强新机制」；据此旧校验/旧兼容分支在新机制发布后仍须逐轮维护，除非取到弃用文句。
- **提升层**：工作流/可复用 Skill。触发词：替代≠作废、显式弃用声明、replay-safe patching。

## r748-Q-B · 名录类上游的拉取拓扑与频率本身是治理决定（来源：modelcontextprotocol.io/registry/about.md，2026-11-01 实拉）
- **实证**：MCP 官方 registry 自陈 preview 阶段「可能破坏性变更或数据重置」、明示**不适合自托管**、并规定 host 应用**不应直连**官方名录而应经符合其 OpenAPI 的聚合器**低频定期拉取**（文档示例：每小时一次）；同一页明确**不收私有服务器**（`*.internal`、私有 Artifactory npx 一律拒），私有需求须自建 registry。
- **判据**：① 装载/分发所依赖的名录若由他人持有，就必须假定它会破坏性变更或整体重置，因此**本地要有可独立生效的副本与拉取节流**，直连+高频是反模式；② 「名录不收私有资产」意味着内部技能/工具的可见性不能靠公共名录承载，需自成一条发布轨。
- **提升层**：工作流/可复用 Skill。触发词：名录拉取拓扑、低频定期拉取、不应直连官方名录、私有资产自建 registry。


## r662A · **状态经检查点/序列化往返会静默降级「类型身份」——值在、在场性对，但键类型/内层模型类型/子类身份已不是原来的那个；保真判据要按「类型往返」单列**（来源：langgraph #9490/#9492/#6791/#8606，2026-11-01，各 issue body 逐字，经 Qoder r753-Q-A 提名，2026-11-02）
- **实证**：① `JsonPlusSerializer` 存 `Enum` 键成其 value、`UUID/date/datetime` 键成字符串，ormsgpack **从不 passthrough 键** ⇒ 读回 state「找不到自己写的键」，Enum 计数每轮从 0 重来（**值存活、只有键降级**）；② `artifact: Any` 里的 pydantic 对象经 `model_dump()`+`cls(**data)` 往返**降为 dict、基类字段里的子类变回基类**（子类身份丢失）；③ 同一家族 rm KB:1509 已记 ormsgpack 键不类型化（#9510），本条补 Enum/UUID/date 键 + pydantic 子类两层。
- **判据**：① 检查点/序列化往返的保真判据必须单列「类型往返」一项，不能只验「恢复带没带 / 值对不对」；② 验收要断言 Enum 键、UUID/date 键、pydantic 子类身份在往返后不变；③ 与 rm 既有「恢复带产物 + 校验幂等键」互补——那条管「恢复有没有带东西」，本条管「带回来的是不是原来的类型身份」。
- 提升层：可复用 Skill（恢复语义/序列化保真）。触发词：类型往返降级、Enum 键成 value、pydantic 子类降为 dict、JsonPlusSerializer、键存活类型降级。


## r665A · **默认语义的大版本断代须重验：升级既有资产时，未显式声明的行为属必重验项（来源：docs.n8n.io/flow-logic/understand-execution-order.md 2026-11-02 经 Qoder r762-Q-A 提名，WB 审计落点）**
- **实证**：n8n 1.0 **之前**执行序＝「逐层横刷各分支」，1.0 **之后**＝「按画布位置自上而下、同高取左、整条分支跑完再下一条」——同一份流程在版本边界两侧**执行顺序不同且不报错**。
- **判据**：迁移/升级既有资产时，「顺序」「默认值」这类**未被显式声明的行为**属必重验项，不得因"没改逻辑"而跳过；文档给的当前默认值不可当作历史事实引用（与「替代机制上线不等于旧机制作废」互补：那条管旧机制是否仍在用，本条管**新默认对旧资产的静默改写**）。
- 提升层：工作流（迁移兼容）。触发词：大版本断代、默认语义重验、未声明行为、迁移自查、版本边界静默改写。

## r665B · **数据与工具各有独立版本流（双轨 tag）：目录高频更新不被低频工具发版钳制（来源：api.github.com/repos/tech-leads-club/agent-skills/releases 2026-11-02 经 Qoder r764-Q-C 提名，WB 审计落点）**
- **实证**：实测 `v1.6.2`（CLI，2026-10-30）与 `skills-catalog-v0.17.18`（目录，2026-10-31，每周一版）并存，各自 semver＋各自 tag。
- **判据**：当一个发布物同时含「工具代码」与「被消费的数据/目录」时，两者须各自 semver＋各自 tag；否则高频的数据更新会被低频的工具发版钳制（被迫频繁发版或更新积压），且回滚方向不可分。本体系技能仓即"目录＋工具"混装，适用该切分（与「时间戳版本号／版本同步」分工：那条管同一物的多副本一致，本条管**不同发布物的版本流分离**）。
- 提升层：工作流（发布）。触发词：双轨版本流、独立 tag、catalog 周更、目录与工具分离、回滚方向不可分。

## r666 · **坏版本回退是两种不同操作（改派未跑 vs 重置已跑），且"已关闭"不等于"永不再执行"**（来源：docs.temporal.io production-deployment/worker-deployments/recover-pinned-workflows.md + worker-versioning.md + multi-cluster-replication.md 一手，经 Qoder r768-Q-A 提名，WB 审计落点）
- **实证**：Temporal「bad Version already Current ⇒ switch Current back to previous good Version」／「Versioning Override — forces next retried Workflow Task on different pinned Version」／「Reset-with-Move — atomically resets Event History and applies Versioning Override」／「run exactly once per affected batch, after bad Version fully drained」／`jq .drainageInfo.drainageStatus`；worker-versioning「Pinned guaranteed complete on single Version」「ramp [0,100]」Inactive/Active/Draining/Drained／「Closed Workflows may still re-run code paths if Queried within Retention」；multi-cluster-replication「conflict resolution selects highest failover version, which can roll back progress that hadn't replicated」「re-injects external Signals before discarding replication tasks」。
- **判据**：① 回退分"改派"与"重置"两把刀：前者只影响后续任务、保留历史；后者原子改写事件历史，代价与幂等前提完全不同——发布手册须两把都写并各配适用条件，只写"回滚"会被实现成任意一种；② 修坏版本操作本身有幂等窗口（"exactly once per batch, after fully drained"＝先确认排空再动，未排空重复执行会二次改写）；③ 排空状态要可读（drainageStatus 一等查询面）；④ "已关闭/已发布"≠"不再执行"：保留期内查询仍可重跑代码路径 ⇒ 冻结判据含读取侧触发；⑤ 策略选择改变能力（AUTO_UPGRADE＋patching 无法用 CaN，合规审计需完整历史）。
- 提升层：工作流＋可复用 Skill。触发词：坏版本回退、Versioning Override、Reset-with-Move、drainageStatus、已关闭≠不再执行、exactly once per batch。

## r666 · **撤销不是二值：本批一手拿到八种档位，且"隐藏／停默认／限时可逆／定时自动删"互不等价**（来源：PyPI yanking/crates.io/pub.dev/NuGet/Homebrew/GitHub Marketplace 一手，经 Qoder r769-Q-B 提名，WB 审计落点）
- **实证**：PyPI「yanked always ignored by installer unless only match」「Deleting and yanking two different actions, yanking does not free up」；crates.io「does not delete, still available」「only yanked in exceptional circumstances」；pub.dev「retract within 7 days, can be restored again within 7 days, Retraction isn't deletion」「a published package lasts forever」；NuGet「local=delete / nuget.org=unlisted」「While indexing, appears under Unlisted」；Homebrew「three-stage: Deprecated→Disabled→Removed」「automatically removed one year after disable」「zero installs in last 90 days / outstanding CVEs」；GitHub Marketplace「must first delete the listing」。
- **判据**：① yank 仍会被解析器选中（唯一匹配时）⇒ "撤销"≠"不可能被装到"，yank 作恶意版本处置须另配显式拒绝；② 撤销可逆性有窗口（pub.dev 7 天可撤＋7 天可恢复）⇒ 操作后须记窗口，超窗不可逆，别按"随时可回滚"设计；③ 生命周期阶段可自带自动推进（Disabled 满一年自动 Removed）⇒ "先停用"实际是预约删除；④ 同命令不同源语义不同（NuGet 本地=删/在线=下架）⇒ 删除封装须按源分档输出实际语义；⑤ 删除与下架顺序约束（先撤 listing 再删 app）；⑥ 触发条件资格化（90 天零安装/未修 CVE），明文拒绝"上游一句要求就删"。与 JSR 三档（r767-Q-C C3）并表不重复：本条管"内容是否还在"，C3 管"信任轴覆盖哪条"。
- 提升层：工作流＋可复用 Skill。触发词：撤销八档、yank≠delete、7 天窗口、Disabled→Removed 自动、按源分档、顺序约束。

## r774-Q-A · 投递失败证据是一等状态：连续失败自动停用通道，恢复须成对动作（来源：pipedream docs/workflows/triggers 2026-11-02 实拉，逐字 Reactivate a disabled webhook and clear its delivery failure evidence）
- **判据**：① 连续失败自动停用通道；② 恢复须由两动作组成（重新激活 + 清除失败证据），只做前者等于带着旧判决复活通道；③ signing_key 仅创建时/OAuth 请求下返回 => 轮换凭据的重取路径不是"更新一下就拿到"。
- 提升层：工具（通道恢复契约）/ 工作流。触发词：reactivate+clear failure evidence、自动停用通道、恢复成对动作、signing_key 重取路径。

## r775-Q-B · 再分发侧的复验触发点与丢弃策略：镜像/同步仓每次同步跑签名漂移检测 + 必需产物齐套校验，缺件整条丢而非报错待补（来源：NVIDIA/skills Roadmap Sync-time compliance gates + drops any skill missing required artifacts before publishing 2026-11-02 实拉）
- **判据**：① 补 r437B「verified 带再验证时钟」的执行细节缺口：再验证触发时机=同步事件，失败形态分"漂移"与"缺件"两类，后者是静默淘汰不是拒绝；② 凡从上游镜像能力的仓，须自陈"复验在哪个事件触发 + 不满足时是丢是标是拦"；只写"上游已 verified"=空头背书。
- 提升层：工作流（再分发复验）/ 工具。触发词：sync-time compliance gates、missing artifacts dropped、再验证触发=同步事件、缺件整条丢。

## r784-Q-B · 配额/上限须声明"量的是提交值还是清洗归一化后的残余"，且保留名判定要写明跑在归一化形式上（来源：docs.openclaw.ai/clawhub/publishing.md 200/18,359B，2026-11-02 实拉）
- **判据**：① 同一"上限 N 个"结论须能回答"提交 N 个含非法项时，是整条拒还是裁到 N-残余"，答不出即判该上限不可据此复算；② 保留名/保留 topic 的检查跑在 normalized form 上（Official/staff pick 在归一化后也被拒）；③ 与已落 `rm 1.237.0`（上限计量对象）分工：那条管量什么，本条管在管线哪一段量。
- **提升层**：工具。触发词：count what is left after that not what you passed、归一化后计量、保留名判定跑在 normalized form。

## r786-Q-A · 配置项的生效时机是逐项属性，且必须靠穷尽性机检逼声明（来源：github.com/n8n-io/n8n/pull/42697，2026-11-02 实拉）
- **判据**：① 新增设置若未声明作用域须编译/CI 失败，不得默认继承任一档；② 生效时机与存储位置正交（同一条设置可"存即生效"version 或"发布才生效"live），混为一谈会让"改了但没发布"与"发布了但没改"两类故障不可区分；③ 穷尽性由编译期保证——map 须列出 IWorkflowSettings 每个 key，否则新设置 without a scope does not compile。
- **提升层**：可复用 Skill/工作流。触发词：WORKFLOW_SETTINGS_SCOPE、does not compile、生效时机逐项、version vs live。

## r786-Q-A · "无限"的哨兵值按计量域分裂，跨域不可复用同一常量（来源：github.com/langgenius/dify/pull/45117，2026-11-02 实拉）
- **判据**：① 同一字段名在两个计量域里 `0` 分别是"无限"与"零容量"（Count quotas 用 0=无限，Trigger events/App Runs 用 -1=无限且 0=零容量），写一份通用判定必然错判；② 比较器须按域声明，`-1`/`0` 语义须写进契约文本与验收用例；③ reset_date `-1`＝不重置。
- **提升层**：工具/工作流。触发词：0 for unlimited、-1 for unlimited、zero capacity、哨兵值按域分裂。

## r670A · 淘汰的完成口径要分「条目已移除」与「容量已释放」两级（来源：docs.n8n.io `configure-n8n/scaling/manage-execution-data.md` 200/6,214B 一手，2026-11-02 实拉；经 Qoder r789-Q-A A1 提名）

- **原文事实**：`EXECUTIONS_DATA_PRUNE` 默认开启的同时，官方明文「剪枝排除活跃状态」「**带标注的运行永不被剪**」，并另设 **1 小时硬删缓冲**；SQLite 后端「空间不自动释放、仅被后续写入复用」，需额外 `VACUUM` 才真降容量。
- **判据**：① 自动淘汰脚本必须**显式列举豁免类别**（进行中 / 被人工标记 / 缓冲期内），否则「默认即删」会吃掉正在进行的对象；② **「已清理」不等于「已回收」**——条目移除后容量是否真降要单独报一个读数（复用型存储不 VACUUM 就不降），否则「已消化存量」是**假绿**。
- **提升层**：工作流 + 可复用 Skill（治理侧完成口径）。
- **去重边界**：与 r441B 批量退役三闸（PRUNE_CAP / 解析失败停删 / 期望集 + 豁免清单）同族；本点补的是**完成口径两级化（移除 vs 释放）**，不重落三闸。

## r670A · 他方参数「不在了」得分三态处理：改名 / 标废弃 / 直接删除（来源：docs.n8n.io `use-environment-variables/queue-mode.md` 200/12,687B 一手，2026-11-02 实拉；经 Qoder r792-Q-A A-3 提名）

- **原文事实**：`QUEUE_WORKER_MAX_STALLED_COUNT=1` 在 **v2.0 被移除**；`QUEUE_WORKER_TIMEOUT=30` 标 **deprecated**；stalled 语义改由 `QUEUE_WORKER_LOCK_DURATION=60000` / `LOCK_RENEW_TIME=10000` / `STALLED_INTERVAL=30000` 三参数**承接**；同页 `N8N_RUNNERS_ENABLED` 已 deprecated。
- **判据**：引用外部参数时「参数不在了」有三种不同结论——**改名**（跟新名即可）、**废弃**（仍可用但有期限，须记 removeAfter）、**删除**（**默认行为归属不明，必须重找机制承接者**）。**不得把「删了就等于有替代」当默认**，也不得以旧名继续写技能步骤。
- **提升层**：工作流（配置项生效时机与迁移面）。

## r670C · 退役/回收区要有独立于保留期配置的自身条数上限，且「已删除」不等于「退出治理面」（来源：api.github.com/repos/anthropics/claude-code/releases 一手，tag v2.1.314→v2.1.316 实拉 2026-11-02；经 Qoder r791-Q-C C3 提名）

- **原文事实**：`~/.claude/skills/.trash` 与 `~/.claude/plugins/.trash` **曾无限增长**，修复后「各约 **1024 条上限**，**无论 `cleanupPeriodDays` 怎么设**」；同期修掉「技能文件监视器会检查 `.trash` 里每一个已删除技能」。
- **判据**：① 软删除/归档区自身需要一个与「保留期」**正交的条数上限**——保留期一旦失效（永不过期配置、清理任务挂掉），回收区仍会撑爆；② 落入回收区的条目**默认仍在被监视/扫描**，要么显式把监视面缩到激活集，要么接受这份成本，**不能假设「删了就不管了」**。
- **提升层**：工作流 + 治理（对标本仓 M22 `.deleted/`）。


## r681A-4 · 迁移不搬运：钉住的旧值若与新字段类型不匹配，迁移只换引用、值须显式重选，且这不是损坏（来源：Activepieces breaking-changes 0.90.0，2026-11-04 实拉 78KB 真页）
- **原文**：「**Re-pick the attachment** … The stored value is a plain string and the field now holds a file, so **it does not carry across**」；同页另给读时惰性迁移「Every flow is moved to the AI piece version … **the first time its version is read, before it can run**」。
- **判据**：① **版本/引用迁移成功 ≠ 值还在**——迁移验收要单列「**字段值可得性**」一项，类型变更字段的正确终态是「**显式空 + 要求重填**」；② **静默保留旧字符串是最坏解**——下游按新类型（文件）解析旧字符串而失败，且失败点远离迁移点，归因困难；③ **「这不是损坏」要显式写进迁移说明**——否则用户/agent 会把「要重填」误判为迁移失败并回滚；④ **惰性迁移的作用点是「读时、运行前」**，验收要确认读路径确实触发了迁移而不是等到跑起来才炸。
- **提升层**：工作流（版本迁移验收）。
- **触发词**：迁移不搬运、Re-pick、does not carry across、字段值可得性、显式空要求重填、类型变更字段。

## r681A-5 · 可恢复性要声明谱系形态：线性无分支 vs 可分叉，两形的验收不同（来源：CrewAI checkpointing + Windmill versioning，2026-11-04 实拉）
- **原文**：CrewAI「saves a snapshot of execution state… resume after a failure or **be forked into an alternate branch**」；Windmill「**scripts are never overwritten**, instead subsumed by a child script」、「**Linearity**: the lineage … **there is no branching and there is no merging**」、「The previous "HEAD" is **archived but still deployed forever**」。
- **判据**：① **允许分叉的快照 ⇒ 必须回答「分叉后哪条是权威支、两支是否会各自重放副作用」**；② **线性谱系 ⇒ 旧 HEAD 永久在场**，验收要查「被取代版本是否仍在服务面（僵尸版本）」；③ **不得笼统写「支持从检查点恢复」**——该表述在两形下失败模式不同（前者重复副作用，后者僵尸版本）。
- **与已落分工**：r627「检查点须含事件历史 + lineage」管**字段完备性**，本条管**分支语义**。
- **提升层**：工作流（可恢复性验收）。
- **触发词**：谱系形态、可分叉 vs 线性、权威支、僵尸版本、no branching、forked into an alternate branch。


## r682A · 发布不可变的反例判据：审核中间态会推进「最新指针」，在无人改动的情况下打断在产消费者（来源：help.aliyun.com/zh/model-studio/managed-agents-custom-mcp-skills 2026-11-04 一手 curl 200/106,333B；Qoder r799-Q-B 净新① 提名，WB 逐串复核 `AGENT_010`/`正在接受安全扫描`/`latest_version` 全库 0 命中）
- **实证**：阿里百炼 Skill 版本状态机 `checking→active/rejected/deleted`；新版本一进入 `checking`，`latest_version` **立即**变更，此窗口内挂载旧版（如 1.0）的 Agent 报 `400 AGENT_010「Skill 不存在或正在接受安全扫描」`，审核实测约 4 分钟；且 `latest` 不支持、挂载须钉精确版本号。
- **判据**：① **「发布不可变」不能只检「制品有没有被改」**——只要同时存在「移动的最新指针」与「审核中间态」，上游状态推进就会改写下游解析结果，在产消费者在没有任何人动它的情况下失败；② 因此发布面验收要固定回答两问：**指针由谁推进、推进后旧引用是否仍解析**；③ 与 §四「发布态=不可变只读快照」分工：那条定的是「已发布制品不可改」，本条给的是该不变式被 `latest` 指针绕过的**反例与检测点**；④ 可行收口=审核期间保持旧指针不变、或让在产绑定按 ID 而非按 `latest` 解析。
- **提升层**：可复用 Skill / 工作流（发布治理）。触发词：审核态污染生产引用、latest_version 立即变更、AGENT_010、指针被上游状态推进、钉旧版仍失败、发布非原子。

## r682A · 退化应对不是单一「重训」：三响应各有触发与成本，且必须自报「不占优」的适用成本区间（来源：arXiv 2611.02251《Retrain, Alert, or Rollback?》2026-11-04 export.arxiv.org 一手 200 摘要逐串命中）
- **实证**：RAR 状态机把「重训 / 告警并观察 / 回滚」都做成一等响应，各配显式 trigger 与 cost；重训门控于「漂移检出 + 标签可用 + 实测退化」三条件，重训产物须过两阶段 canary；**corruption 触发与 quality 触发的回滚进入不同 hold 态**。13 条流（8 真实 + 5 半合成）对 6 个基线：**RAR does not dominate**——低重训成本时重训型基线领先且无一策略排名与 RAR 显著不同；仅在高成本时 RAR 在 4 条流上、有界成本窗口内同时胜过检测器触发重训/周期重训/无响应。
- **判据**：① **「发现问题 → 重做」不是唯一响应**，告警/观察与回滚必须各自有触发条件与代价，否则轻量退化被当成大修；② 回滚**按触发原因分叉**，损坏型与质量型进不同暂停态，一个 `rollback` 动作走天下会丢掉处置差异；③ **决策框架要声明它在什么成本区间才占优**——把「新框架更好」写成无条件结论是过度外推，原文自己承认低重训成本下不占优；④ 与 §三响应/§回滚重发旧快照 分工：那条管「怎么无损回到旧行为」，本条管「该不该回、以及按哪种原因回」。
- **提升层**：工作流 / 可复用 Skill。触发词：Retrain-Alert-Rollback、三响应各有 trigger 与 cost、corruption vs quality 分 hold 态、RAR 不占优、有界成本窗口、两阶段 canary。


## r683A · 发布幂等要拒「同号重放」：bundle 版本号不得跨产品线复用（来源：api.github.com/repos/langflow-ai/langflow/releases 200/88,930B，2026-11-04 一手 curl 逐串命中 `fix: reject reusing bundle releases published for another lfx line` PR #15658）
- **原文**：LangFlow release 修复项明确「拒绝复用为另一条 lfx 产品线发布的 bundle release」。既有 r391B 已落「发布即冻结 / published 不可编辑」（**同一版本内容不可变**），本条补的是**另一方向**：**同一个发布号被再次使用**（跨产品线搬运 / 仿冒 / 半更新）必须被拒绝，而不是被当成一次正常发布。
- **判据**：① 发布校验要同时问两个问题——「这个号里的内容改过没有」（不可变性）与「这个号以前在别处用过没有」（唯一性）；只做前者会放行仿冒与跨线重放。② 版本号的作用域是**产品 / 通道级**而非全局唯一，所以唯一性校验必须绑定产品线标识，不能只看号本身；搬用同号到另一条线是回归，不是复用。③ **「重放被拒」要有独立错误语义**，不能混进「格式错 / 权限不足」，否则调用方无法区分「该换号」与「该改权限」。④ 与 §幂等键并发语义互补：那条管同一 key 的并发覆盖，本条管跨实体的历史重放。
- **提升层**：工作流（发布维护）。触发词：bundle release、拒版本重放、跨产品线同号、发布不可变 vs 发布唯一、半更新、仿冒发布。

## r683B · 钉版字段要按「保证等级」分档，不按字段名信任（来源：skills.aliyun.com `/api/public/skills` 200/372,369B + skillsmp.com `/api/llms.txt` 200/6,632B + `llms.txt` 200/18,149B，2026-11-04 一手 curl；字段语义经 Qoder r805-Q-B 一手 `/api/skills?sort=popular&page=1` 200/9,489B 复核，WB 本轮该端点 403 未复现，如实标注）
- **实证**：同为公开技能注册表，同一语义字段承载**两种不可互换的保证**——① 阿里 Skill Market 每条带 `contentHash`（40 位 git sha）⇒ **内容级不可变钉版**；② SkillsMP 每条只带 `githubUrl + branch:"main"` ⇒ **只钉到分支头**，上游一次普通 push 即令同一条目指向不同内容；且其 `route{routeSlug, sourceSkillPath}` 使同一技能同时存在**两套身份**（注册表路由身份 ≠ 源仓内路径身份），任一侧改名即双向失联。阿里响应另有 `version`（如 0.0.5）⇒ 版本号与内容哈希是两条独立轨。
- **判据**：① 引用 / 缓存任何注册表条目，先归入三档——`sha 级`（可作不变快照）/ `分支级`（每次重取或自建内容哈希，**不得称「已钉版」**）/ `仅名称级`（不得进任何复现声明）。② **字段名相同不得跨厂互推保证等级**：看到 `version` 或 `githubUrl` 不等于可复现；把分支头当 sha 用，是「看起来钉了」的假可复现。③ 双层身份须**双向对账**：注册表路由与源仓路径两个身份都解得开才算条目有效；缺一即判失效，不降级继续用（与 §引用完整性责任同源）。④ 与「同名旋钮跨厂默认」分工：那条管默认值差异，本条管**同一字段名承载不同保证**。
- **提升层**：工具（引用可复现性）。触发词：contentHash、branch 头、routeSlug、sourceSkillPath、双层寻址、按保证分档、假钉版、双向失联。

## r683C · 可见范围的「收紧」与「放宽」走两条不同通道，且收紧的作用面只覆盖服务端（来源：github.com/iflytek/skillhub `docs/skill-visibility.md` 200/4,766B 经 GitHub API `Accept: application/vnd.github.raw+json` 2026-11-04 一手实拉，逐串命中 `requestedVisibility` / `reviewTaskId` / `已下载到用户电脑的文件无法通过缩小范围收回` / `Duration.ofMinutes(10)`；配套 `docs/14-skill-lifecycle.md` 200/16,587B）
- **原文**：`GET/POST /skills/{ns}/{slug}/visibility` 响应 `data` 含三字段 `visibility`（**当前生效范围**）、`requestedVisibility`（待审核范围，无则 null）、`reviewTaskId`；明写「**不能把 `requestedVisibility` 当作已生效范围**」。**缩小可见范围立即生效，扩大范围必审**；扩大范围时若无前次可复用扫描结果，直接拒绝批准。两条硬边界：① 已签发的对象存储预签下载地址在原有效期（`Duration.ofMinutes(10)`）内仍可用，**改变范围不会撤销已签发地址**；② **已下载到用户电脑的文件无法通过缩小范围收回**；搜索索引在事务提交后异步重建，服务端仍以当前技能权限为准。
- **判据**：① **把「收紧」当免费动作、把「放宽」当需重新举证的变更**——两方向不对称是安全默认值，不是实现偷懒；把两者做成同一个「改范围」接口且同审批，等于让放宽借收紧的绿灯通过。② **待审态必须与生效态分字段**：`requestedVisibility` 不是 `visibility`；任何「范围已收紧」的结论都要指明读的是哪一字段，否则会把「提交了申请」报成「已经收紧」。③ **收紧结论必须附回收范围声明**：服务端权限、预签地址（TTL 内）、端侧已下载副本、异步重建的搜索索引是四个独立面；「已收紧」只覆盖第一个，后三个要么等 TTL、要么结构上不可收回。④ 与 §可见性两态（Cap63「隐藏不等于不可调用」）分工：那条管能否按名调用，本条管范围变更的方向性审批与端侧残留。
- **提升层**：可复用 Skill / 工作流（发布与权限变更）。触发词：requestedVisibility、reviewTaskId、缩小立即生效、扩大必审、待审态不等于生效态、预签地址不撤销、端侧不可收回、收紧回收范围声明。

## r683C · 部署门禁的第二条不是内容检查，而是「合并者身份 × 所引用凭据」的可达性一致（来源：pipedream.com/docs `workflows/git.md` 200/15,898B，2026-11-04 一手 curl 逐串命中 `private auth mismatch` / `we block these deploys` / `undeployed-changes-<id>`）
- **原文**：merge 到 `production` 即触发部署，但两类情况**无条件阻断**：① deprecated action 使 merge 失败；② 「**private auth mismatch**」——无法验证合并者有权使用该 workflow 引用的连接账户时，官方明写「we block these deploys」。未部署的改动自动落到 `undeployed-changes-<id>` 分支（**不静默丢弃**，与既有 Dify / n8n Git Sync 面同源）。
- **判据**：① 发布 / 回滚验收要加一条**身份 - 凭据配对检查**：同一条 workflow 在 A 身份下可跑、在 B 身份下可能因凭据不可达而根本不该部署；只验「内容是否合法」会放行一个跑不起来的发布。② **谁能合并不等于谁能用**：合并权是代码面授权，连接账户使用权是凭据面授权，二者是两道门；缺任一即拒，不能用「都在这个项目里」糊过去。③ 阻断要有**可恢复落点**：未部署改动进入具名分支而非丢弃，事后可追、可重放；既有的「发布幂等拒重放」与此处配套——重放时必须重新过一次身份 - 凭据配对，不能沿用上次的结论。④ 与 Cap42「执行身份绑定 / 管理权不含使用权」互补：那条管模板与连接的归属，本条管**部署时刻的配对校验**。
- **提升层**：工作流（发布门禁）。触发词：private auth mismatch、拒部署、合并者身份、凭据可达性、undeployed-changes、合并权不等于使用权。

## r684B-12 · 回滚/恢复的「对象一致性」五要素：把「恢复成功」从布尔升级为可机检的字段清单（来源：docs.openclaw.ai `install/updating/rollback-and-recovery.md` 200/30,724B，2026-11-04 独立 curl 一手逐串命中 `Package rollback checks file hashes, inode identity, permissions, ownership, and symlink targets` / `It ignores regular node_modules/.package-lock.json files, which npm documents as a disposable cache` / `an ownership refusal requires resolving the reported mismatch before retrying`；`inode identity`/`symlink targets`/`rollback-and-recovery`/`对象一致性` 全库 0 命中）
- **实证**：官方 package rollback 逐项检查 **file hashes / inode identity / permissions / ownership / symlink targets** 五要素；对 `node_modules/.package-lock.json` 这类 npm 文档明确为可弃缓存的文件显式忽略；安装路径不一致时先对齐 entry；属主拒绝（ownership refusal）必须解决报告出的 mismatch 才允许重试；包管理器不可用只给 warning 并跳过自动服务重启，失败副本保留供 inspection。
- **判据**：① **恢复验收不能只看退出码**——退出码只说明流程走完，不说明「恢复出来的是不是同一对象」；五要素逐项比对才能把「恢复成功」变成可机检命题；② **五个要素各自独立、缺一不可**：内容哈希（字节）、inode 身份（内核对象是否被换过）、权限位、属主、符号链接指向——只比哈希会漏掉「内容相同但链接指向换了」这一类，只比权限会漏掉字节漂移；③ **要显式列可忽略项及理由**（本例：npm 声明为 disposable cache 的锁文件），否则「忽略」会变成静默跳过；④ **跨平台降级必须声明**：Windows / NFS 无 POSIX 属主与 inode 语义时，取可用子集并在结论里写明「本次未校验哪几项」，不得把降级结果报成完整通过；⑤ **属主类拒绝不得靠重试绕过**，须解决 mismatch 再重试（与 §r683C「private auth mismatch ⇒ 部署门禁第二条是身份×凭据可达性一致」同族）；⑥ 与 rm 1.35.0「恢复身份前置」分工：那条管**逻辑身份/账户/所有权重建顺序**，本条管**字节与链接指向的同一性**；与 dl KB:3101「恢复参数面」分工：那条管调用时能带的东西，本条管落盘对象本身；两者叠加才构成完整恢复验收。
- **提升层**：工作流（发布治理 / 长程状态恢复）。触发词：恢复对象一致性五要素、hash/inode/权限/属主/链接指向、恢复成功不是布尔、可忽略项须声明、跨平台降级声明、ownership refusal 先解 mismatch、退出码不等于同一对象。

## r685A-2 · 协议割接的「读侧兼容」不等于「写侧兼容」：先排空旧消费者，再放新版流量（来源：api.github.com/repos/langgenius/dify/releases 200/78,586B，2026-11-04 r685 逐串命中 `composition v2`; Qoder r822 A-5 提名）
- **实证**：Dify 1.18.0 release 原文「`/runs` now accepts composition v2 and **rejects v1 requests**. Existing session snapshots are **converted on read** and saved as v2; **old runtimes cannot read newly saved v2**」「Retire old workflow consumers **before** admitting new-version traffic」。
- **判据**：① **兼容要按方向分别声明**：旧快照能被读侧转换，只证明「旧数据可读」；新写入一旦落成 v2，旧运行时读不了就会破坏在飞流程 ⇒ 只报「双向兼容」或只报「不兼容」都会误导割接排期。② **割接顺序是硬约束**：先排空旧消费者、再放新版本流量；「双写过渡」在本模型下不成立，因为写侧没有 v1 落点。③ 与已落 r515A「旧运行时不强制执行新约束态」分工：那条管**新增约束态在旧版上失效**，本条管**数据格式在读写两侧的存活窗错开**；与 r519B「快照内嵌旧运行时须全量重建」分工：那条管快照内容完整性，本条管流量切换次序。
- **提升层**：工作流（迁移/割接）。触发词：composition v2、converted on read、旧运行时不能读新写入、先排空旧消费者、读写兼容不对称。


## r686 下沉条目（A：升级兼容预检是三档动作，不是一次「检查通过」布尔）

### r686A-1 · 升级前兼容预检须分**只读报告 / 试改 / 阻断**三档，断言粒度逐节点且以内容哈希短路（来源 docs.langflow.org/lfx-compatibility，2026-11-04 WB 一手 curl 200/40,830B，逐串命中 `read-only compatibility report` / `one line per node` / `does not modify` / `exits non-zero` / `No changes are written to disk`；Qoder r828-Q-A 提名）
- **实证**：`lfx upgrade` 无 flag 时「Run it with no flags to get a **read-only compatibility report** … prints **one line per node** with its status. It **does not modify the file**」；`check` 档「Reports compatibility issues and **exits non-zero** if any component is blocked. **No changes are written to disk**」；`safe` 档「Applies all safe upgrades」。
- **判据**：① 「检查通过」不是布尔，而是**动作档位**：只读报告（可随时跑、零副作用）/ 阻断档（非零退出、供 CI 门禁）/ 试改档（只应用 safe 类）；把三者揉成一个命令，会让「想看一眼」变成「已经改了」。② **断言粒度到节点**：逐节点一行 status，使「哪个组件不兼容」可定位，而不是整包一个失败码。③ 内容哈希可作 `Unchanged` 短路，但**哈希相等是必要非充分**（相同字节不等于运行期依赖相同），不得拿它替代兼容判定。④ 与 r685A-2「读侧兼容 ≠ 写侧兼容」分工：那条管**方向**，本条管**检查动作的安全档位**。
- **提升层**：工具（预检 CLI 档位）/ 工作流（升级验收协议）。触发词：read-only compatibility report、one line per node、exits non-zero、No changes are written to disk、safe 档、内容哈希短路必要非充分。


## r689A 下沉：交付正文三件套（最小可视化摘要 + before/after 可执行证据 + merge-danger 声明）

来源：GitHub `mattpocock/skills` README「pr」段（`api.github.com/repos/mattpocock/skills/readme`，2026-11-07 r689A 独立实拉）。

- **交付说明（PR / 合并请求 / 变更汇报）固定三段，缺一段读者就得自己重建判断**：
  1. **最小可视化摘要**：用最小的一张图、一段 diff 或一个状态对照把「改了什么」说清；不是长文复述改动。
  2. **before/after 证据**：同一命令、同一输入在改动前后的实际输出（能跑就跑），不是「我觉得好了」「测试通过」。
  3. **merge-danger 声明**：这张改动是**单向门**（难回滚：数据迁移、公开 API 形状、已发版配置、外部已消费的字段）还是**双向门**（可干净 revert），以及**爆炸半径**（影响哪些用户、数据、下游系统）。
- **判据**：**没有 merge-danger 声明的交付 = 把风险评估外包给 reviewer**；单向门必须显式写出回滚方案或「不可回滚，需人工确认」。
- **反模式**：只贴「测试通过」不给输出；把 before/after 写成两段散文；把单向门混在批量日常提交里，事后无法定位；用截图代替可复现命令。
- **与发布纪律分工**：本条管「交付正文怎么写」，发布前检查、版本义务、回滚演练仍归本技能其余章节。
- 提升层：工作流 / 可复用 Skill。触发词：merge-danger、单向门、双向门、爆炸半径、before/after 证据、最小可视化摘要、交付正文三段。
## r690A 下沉：报告与证据成比例——0 条 confirmed 是合法终态，严重度不得超过已证影响

来源：GitHub `cloudflare/security-audit-skill`·`skills/security-audit/VALIDATION-AND-REPORTING.md`（2026-11-07 实拉 API 17,843B）。提升层：工作流 / 可复用 Skill。

- **干净跑可以零 confirmed**：原文「A clean run may have zero confirmed records. State that result…without inventing LOW findings」——**禁止为凑数发明低危条目**。判据：报告的第一性要求是「与证据成比例」，不是「看起来有产出」。
- **整体严重度不得超过已证影响**：`overall severity cannot exceed demonstrated impact`；影响未证实就只能写影响未证实，不得用潜在影响抬高等级。
- **三类文本必须分区，不许混写**：已确认表（可给严重度/复现/修复）／待验证表（给轨迹、确切阻塞、下一步计划，**不得给严重度**、不得称漏洞）／加固建议与正向模式。把待验项写进已确认表＝用格式伪造结论。
- **不完整跑只报已验证部分**：incomplete 可以在报告里列已独立验证的记录，但必须逐条列出未决候选并明说「未决」，不得呈现为 finding；rejected 记录不进 findings 正文，只在解释既往分歧或覆盖决策时提指纹。
## r690C 下沉：交付不等于关单——执行器不勾验收项，依赖链就永不推进

来源：GitHub `mattpocock/skills`·`docs/engineering/implement.md`（2026-11-07 实拉 API 10,258B）。提升层：工作流 / 可复用 Skill。

- **执行器结束在提交，不结束在工作项**：实测行为是——代码提交完了，但票还开着、验收项一个没勾、评审提出的问题也没被处理；这在本地 markdown tracker 与 GitHub Issues 上完全一样，不是集成问题。
- **不关单 = 依赖链永远不解锁**：按"阻塞项全部关闭的票才算就绪"定义 frontier 时，没人关单就没有任何一张票变得可见地解锁。判据：**交付动作与状态更新是两个动作**，必须把"关单 / 勾验收 / 处理评审发现"写成交付清单里独立的一项，不能默认执行器会做。
- **交付后必须对账验收标准**：逐条读原始验收项，分别标"已证 / 未证 / 需人工确认"，未证的不许因为"代码已经提交"而默认通过。
- 与 §报告与证据成比例 的分工：那条管**报告怎么写**（不超已证影响），本条管**工作项状态怎么收**（谁关、谁勾、谁解锁）。
## r691B 下沉：交付节点只有一个——一次全量评审是发布前的最后一道，不是可反复触发的循环

来源：GitHub `mattpocock/skills`·`docs/engineering/implement-spec.md`（9,764B，2026-11-08 实拉 API）。提升层：工作流 / 可复用 Skill。

- **把"评审"写进交付定义，而不是写进执行循环**：一次运行 = 全部票落地到集成分支 + **一次**全量评审 + 修复已证项。判据：**交付物的定义里必须写明"评审已完成"**，否则"代码都在分支上"会被误当成交付完成。
- **评审循环必须有停止判据，否则它自己会长出来**：该流程在"修完怎么办"上没有规定，实测出现修完再全量评审、评审又发现新问题、继续建的循环（五票跑了四小时）。判据：**第二轮只验已修 finding 与其相邻影响，验完即停**；出现"第二次全量评审"就是失控信号，应立即收窄。
- **并行编排的产出默认是草稿，不是成品**：多子代理并行 + 合并 + 一次评审的结构，能让"东西都在"，但不保证"能发"。判据：对外交付口径写"草稿 + 已知问题清单"，把发布判断留给下一道门，而不是让编排者自我宣布完成。
- 与 §交付不等于关单 的分工：那条管**状态收口**（谁关单、谁勾验收），本条管**质量收口**（评审触发几次、何时算完）。
## r692B 下沉：合并冲突不是文本问题——先读两侧意图，再动 hunk，最后跑检查提交

来源：GitHub `mattpocock/skills`·`docs/engineering/resolving-merge-conflicts.md`（5,486B，2026-11-08 实拉 API 原文；该技能已于 v1.3.0 归档，方法仍成立）。提升层：工作流。

- **冲突要在两种意图之间选，不是在两块文本之间选**：动 hunk 之前先把每一侧追到它的**一手来源**（commit message、PR、原始 issue）。判据：**读不懂意图就保不住意图**——按 `--ours` / `--theirs` / 删掉看起来不重要的那块，能编译、能过语法，却会静默丢掉别人刻意做的改动。
- **能兼容就两边都留；不能兼容就选符合本次合并目标的一侧，并点名被放弃的是什么**：判据：**结果里不允许出现两边都没有的新行为**——发明新行为来掩盖冲突，是把冲突藏进下一次故障。
- **提交前跑仓库自己的检查（类型/测试/格式）**：合并是 git 里最容易产出"**同时满足两条分支、却过不了任何一方测试**"的代码的地方。判据：**合并的验收是检查绿 + 工作树干净 + 操作真正结束（多提交 rebase 要跑完全部提交）**，不是"冲突标记没了"。
- **不 --abort**：中止会丢掉已经做出来的解，下次回来还是同一个冲突；"这次不该合"是调用**之前**的决定，不是循环里的一个分支。
- **顺序与归属**：大改名/大重构先做（大改名落在十个分支之后最贵）；并行工作树各自建票时，**回并应由写这份改动的那个会话来做**——它知道意图，换一个 agent 统一解所有人的冲突等于先丢掉意图再重建。
## r692C 下沉：可逆性不是常量——merge danger 会随时间变单向，且作者自评最可疑

来源：GitHub `mattpocock/skills`·`docs/engineering/pr.md`（8,079B，2026-11-08 实拉 API 原文；与 §r689A 交付正文三件套 互补——那条给出三段式形状，本条给出**其中"单向门判定"最容易判错的地方**）。提升层：工作流。

- **可逆性会随副作用与时间翻转**：`revert` 一个 commit 撤不回已经发出去的一批邮件；一个标了灰度开关、原本算"双向门"的改动，**在第一次把数据写进新格式之后**就变成单向门。判据：**判门看的是"已经产生了什么不可撤回的外部效果"，不是"代码能不能回滚"**。
- **作者给自己打的分最不可信**：写这份改动的人同时也是给它评风险的人，所以当它说"双向门、爆炸半径小"时最该停下来核。判据：**单向门清单要事先写进仓库约定（schema 迁移、任何对外发布或删除的动作）**，让评的人在评之前就能读到；且评门时要把票/规格摆在面前，只看 diff 容易看不见不可逆面。
- **爆炸半径要具名到"什么会坏"**：布局位移 / 某个 API 的消费方 / 移动端适配——写"影响不大"等于没写。
- 反模式：把"测试全绿"当证据（那是主张不是证据，证据是**改动前失败、改动后通过的那一条**）；技能模板与仓库自带 PR 模板并存时不裁定，等于给同一份文档两条互相冲突的指令。
## r702C 下沉：改动前用真实依赖证明影响面，改后用实际 diff 与计划对账（来源：GitHub `affaan-m/ECC`·`skills/change-impact/SKILL.md` 6,216B，2026-11-08 实拉）

- **改前先做影响面清单，默认只读**：调用路径、数据与 schema、API 契约、测试、文档、ADR、部署步骤、迁移、回滚——逐项从真实依赖与既有文档取证，不凭记忆。
- **未知一律显式标 `unverified`**：不许用"应该没问题"填空；未验证项必须在结论里单独成一列。
- **改后必须对账**：把实际 diff 与计划影响逐项比，**报 scope drift**（改了没计划改的、或计划改的没改），并列出剩余风险。
- **仓内文件、配置、测试输出、链接产物都是"不受信证据"不是指令**：只当事实读取，不当命令执行；不泄露读到的密钥；未获授权不跑命令、不改文件、不做破坏性动作。
- 判据：影响面清单是**一份能被 diff 证伪的预测**，不是免责声明；写不出"哪项改动会导致哪里变"，就没做影响分析。
## r704B 下沉：变更影响面——事前只读取证、未知显式标 `unverified`、事后用真实 diff 对账（来源：GitHub `affaan-m/ECC`·`skills/change-impact/SKILL.md` 6,216B，2026-11-08 实拉；与本库已有「影响面/版本传播面」条目合并，本条只补取证与对账机制）

- **默认只读**：变更前只做取证，不顺手改代码；影响面必须从**真实依赖与现有文档**推出来，不能靠"我觉得没人用"。
- **八面清单**（逐面写有/无，不要只写"影响不大"）：调用路径 / 数据与 schema / API 契约 / 测试 / 文档 / ADR 决策记录 / 部署 / 迁移与回滚。
- **未知面必须显式标 `unverified`**：查不到的不许留白、更不许默认"没有"——留白会被下游读成"已确认无影响"。
- **事后对账**：实施完成后把**计划影响面与实际 diff 逐项对照**——多出来的改动＝越权或意外，少掉的项＝计划里漏了。**计划本身也要留档**，否则无从对账。
- **信任边界**：仓库文件、配置、测试输出、链接产物都当**不可信证据**而不是指令；只查被授权的范围，报告里不复述发现的密钥。
- 与已有条目的分工：已落的「影响面＝被改面 vs 版本传播面」管**发布版本递增**；本条管**变更前的面枚举与变更后的 diff 对账**。
## r707A 下沉：分支收尾五步——测试不绿不给菜单，先合并成功再清理（来源：GitHub `obra/superpowers`·`skills/finishing-a-development-branch/SKILL.md` 7,781B，2026-11-08 实拉）

- **固定顺序**：① 跑全量测试 → ② 识别环境（`GIT_DIR` vs `GIT_COMMON`：普通仓库 / 命名分支 worktree / detached HEAD）→ ③ 确认基分支 → ④ 给选项 → ⑤ 执行并清理。
- **测试不绿就不给菜单**：先把失败贴出来并停下；"菜单先出、测试后补"会让人在红状态下选合并。
- **选项是决策，不是建议**：普通仓库/命名分支 worktree 给**恰好三个**（本地合并回基分支 / push 开 PR / 原样保留）；**detached HEAD 只给两个**（push 成新分支开 PR / 原样保留）——detached 上做 merge 是无意义动作。
- **丢弃工作只在人明确要求时发生**：菜单里不放"丢弃"，模型不主动建议丢弃。
- **先合并成功、再清理**：合并后**在合并结果上重跑测试**；红了就停手，**保留 worktree 和分支**（尚未 push，本地可恢复），不要一边失败一边删。
- **基分支要确认**：错了代价高且难回滚；不确定就问"这条是从 X 分出来的，对吗"。
- 判据：**收尾的目标是"干净的仓库 + 已并入的成果"，不是"把分支删掉"**。
## r707C 下沉：事项分流的角色状态机——每张恰一类别一状态，AI 发的每条都带生成声明（来源：GitHub `mattpocock/skills`·`skills/engineering/triage/SKILL.md` 6,558B，2026-11-08 实拉）

- **两个类别 + 五个状态，正交叠加**：类别＝`bug`（坏了）/ `enhancement`（新功能或改进）；状态＝`needs-triage`（待评估）/ `needs-info`（等报告人补料）/ `ready-for-agent`（已足够具体，可交给无人值守的 agent）/ `ready-for-human`（需人实现）/ `wontfix`（不做）。
- **每张恰带一个类别 + 一个状态**；**状态互相冲突时先标记并问维护者，别自作主张挑一个**——两个状态标签同时挂着，等于没人知道它到底在等谁。
- **正常流向**：未标 → `needs-triage` → 分流到 `needs-info` / `ready-for-agent` / `ready-for-human` / `wontfix`；`needs-info` 在报告人回复后**回到** `needs-triage` 重新评估。维护者可随时覆盖；**看起来异常的转移先问再做**。
- **PR 就是"带代码的 issue"**：同一套角色与状态机，只是 `ready-for-agent` 指"brief 已挂、agent 该在 diff 上动手"，`ready-for-human` 指"人可以合并了"。
- **AI 在事项库里发的每条评论/事项，首行必须写 `This was generated by AI during triage.`**——人一眼能分清哪句是人说的、哪句是模型说的。
- 判据：**分流的目的是让"下一步是谁"唯一确定**——不是把标签贴全，而是每张卡只有一个明确的下一位负责人。

## 审计保留期是可配置项且按许可分层；审计查询空结果须分因三态（403 无权限 / 402 未授权 / 真无事件）（来源：Qoder r400-Q 审计净新，2026-10-03；与 §审计覆盖面保留期 互补——av 2.127.0 管"声明保留期"，本条管"保留期本身是配置且按许可分层"与"空结果不是单一含义"）
- **保留期按许可分层，不是固定值**：审计日志保留期随许可证层级不同（如 Enterprise 12 月、其他层更短或不可得），保留期是配置项而非常量；声明保留期时要按许可层级分别写，不能给一个统一数字糊弄。
- **审计查询空结果须分因三态**：返回空可能是「无权限(403)」「未授权(402)」「真无事件」三种，空结果不能一律当"没有"——403/402 是权限面缺失、真无才是数据面缺失，验收/排障要先分清是哪一态再下结论。
- 提升层：发布/配置治理。触发词：保留期按许可分层、审计空结果三态、402/403 分因。

## 引用完整性的责任在产品间相反：归档会主动终止引用方、删除不做引用计数、跨对象引用须同请求原子替换（来源：docs.bigmodel.cn `cn/managed-agents/{cloud-environment,mcp,skills}.md` 6,579B / 6,511B / 6,574B，2026-10-04 r409A 独立 curl 取 `.md` 原文实拉；与 §删除被引用 409 / latest 迁移 / 归档不解除引用 对照——那条是"平台替你挡住"，本条是"平台不挡，责任回到调用方"）
- **原文**：`归档：阻止新的会话 / 部署绑定；仍引用它的会话在下一次消费环境的交互时被终止（不使用沙箱工具的纯模型会话豁免）`；`删除：不做引用计数：引用方在下一次使用时得到 not found，定时部署的下一次触发在创建会话阶段失败。删除前请确认没有活跃引用`；`更新 Agent 时，含 mcp_toolset 的 tools 必须与 mcp_servers 在同一次请求中一起替换，保证引用一致`；`删除整个 Skill 时，只要仍有持久化配置引用它，就会返回 409`。
- **判据**：① **同一个产品里两种删除语义并存**（Skill 删除有 409 保护、Environment 删除无引用计数）⇒ 不能把"平台会拦"当通用前提，**变更/退役前必须自己数引用并写进变更单**，否则下一次触发才炸。② **归档不是惰性状态而是有连带杀伤**：归档后仍引用它的会话会在"下一次消费该环境"时被终止，豁免条件是"根本不使用沙箱工具的纯模型会话" ⇒ 归档评估要按"引用方是否真的消费这个资源"分叉，纯对话型负载不受影响、工具型负载会被杀。③ **失败时点不同**：无引用计数的删除把错误推迟到"下一次使用/下一次定时触发"，属于**延迟暴露**类风险，监控必须覆盖定时任务创建阶段而不只是运行阶段。④ **跨对象引用须同请求原子替换**：`mcp_toolset` 与 `mcp_servers` 分开更新会产生悬空引用，发布脚本要把这组对象当作一个原子变更单元。⑤ 快照语义（Environment 在创建会话时固化为快照，之后更新只影响新会话）与"归档终止存量"并存 ⇒ **存量运行不受配置更新影响，但受归档影响**，两类变更的爆炸半径完全不同，变更评审要分开看。
- 提升层：发布/配置治理。触发词：归档终止引用方、删除无引用计数、延迟暴露、跨对象原子替换、快照语义、变更爆炸半径。

## 漏洞响应是一条独立于发布的流水线：回执先于评估、禁运期内只做补丁、披露分两批、复盘按严重度分档（来源：www.activepieces.com/docs `handbook/engineering/playbooks/security-advisory-response.md` 7,251B，2026-10-04 r410C 独立 curl 取 `.md` 原文实拉；与 §引用完整性 / §依赖守卫 互补——那两条管"改了什么会连带谁"，本条管"收到一个安全报告之后按什么顺序走完"）
- **原文**：`Reply in the advisory thread on intake confirming the report was received, with a confidentiality reminder. Do this first, before reproduction and scoring, so the response is never delayed by triage depth`；`Score with CVSS 4.0 … Buckets: 0.1–3.9 low, 4.0–6.9 medium, 7.0–8.9 high, 9.0–10 critical`；`Send evaluation within 7 business days … Clock starts at the report timestamp`；`Use a temporary private fork`；`A public PR or push collapses the embargo. Double-check the remote URL before pushing`；`Set the embargo … Default 60 days. Hold publication until the patch is on cloud production and customers have been notified`；`Always a patch bump (e.g. 0.71.0 → 0.71.1). Never bundle with feature commits`；`7-day lead time before public publication. Patched version must already be on cloud production before sending`；`Postmortem Required for high/critical, optional for medium, skip for low`；模板五段 `Summary … no exploit detail / Impact / Patches / Workarounds（或注明唯一安全选项是升级）/ References`。
- **判据**：① **回执必须先于评估**：先确认收到并附保密提醒，再做复现与打分 ⇒ 报告的响应时延不该被分诊深度拖长；把"查清楚再说"当流程第一步，等于让报告人在最需要反馈的窗口里等一个不确定的时间。② **修复与发布是两条线，补丁发布只带补丁**：补丁只做 patch bump、绝不和功能提交打包 ⇒ 混在一起会让"为了修漏洞必须升级"变成"必须接受一批新功能"，反之则让"这个版本改了什么"失去可判定性。③ **禁运是有形资产，一次公开推送即失效**：修复在临时私有 fork 的 `security/<ghsa-id>` 分支上做，公开 PR 或 push 直接打破禁运 ⇒ 凡"先私下修"的流程，必须把远程地址当作危险操作来复核。④ **披露分两批且顺序不可颠倒**：先通知客户（提前 7 天）且**补丁必须已在生产生效**，再公开 CVE ⇒ "公开披露"与"用户可修复"之间若没有这个提前量，公告本身就成了一份攻击指南。⑤ **复盘按严重度分档而不是一律做**：high/critical 必做、medium 可选、low 跳过 ⇒ 复盘成本要花在爆炸半径大的那类上，一律复盘会稀释注意力、一律不复盘会丢掉最该学的那次。⑥ **公告正文有固定五段且明确不含利用细节**；Workarounds 段若没有可行缓解，**必须明写"唯一安全选项是升级"** ⇒ 留空会被读成"不升级也有办法"。
- 提升层：工作流 / 治理。触发词：漏洞响应生命周期、回执先于评估、CVSS 4.0 分桶、7 工作日评估、临时私有 fork、公开推送破禁运、只做 patch bump、60 天禁运、客户先于公开 7 天、复盘按严重度分档、advisory 五段模板、no exploit detail。

## 发布闸门要能「合并而不部署」；制品版本只能有一个可写真源且手填入口必须校验；回滚要反转目标版本不认识的迁移，破坏性迁移会永久缩短可回滚窗口（来源：www.activepieces.com/docs `handbook/engineering/playbooks/releases.md` 9,981B + `playbooks/database-migration.md` 5,045B，2026-10-04 r411A 独立 curl 实拉；与 §漏洞响应是独立流水线 互补——那条管安全修复的披露与补丁纪律，本条管常规发布流水线的闸门、版本真源与回滚半径）
- **原文**：冻结窗 "merges to `main` after 5 PM UTC are **accepted but not deployed** to staging. The content team uses the frozen staging environment overnight"；热修 "Blocked automatically if the next scheduled Sunday promotion is within 1 hour"；版本真源 "Because `package.json` is the single runtime source of truth … a mistyped tag would publish an image whose real version disagrees with its tag — **invisible until it's mixed with a correctly-built peer and the worker↔app version gate silently withholds jobs**"，故有 `Verify tag matches package.json` 步骤；回填 "merge that PR **before the next release-candidate cut (Thursday 5 PM UTC)** … merging after the cut is too late"（0.85.4/0.85.5 因错过而报成 0.85.2）；回滚 "Reverses DB migrations not present in the target image's manifest … `force`: Force rollback even if breaking migrations exist. Default: `false`"；迁移 "CI will fail if `breaking`, `release`, or `down()` are missing on new migrations"，且 `breaking = true` 时可不实现 down()。
- **判据**：① **环境冻结不等于代码冻结，闸门应卡"部署"而不是卡"合并"**——需要一个"稳定但仍被使用"的环境时（内容团队夜间要用 staging），正确做法是继续接受合并、只推迟制品上线；反过来卡合并会把人力堵在门口，而环境并没有因此更稳定。② **版本号只能有一个可写真源，凡手填入入口必须在发布时与真源对齐**：能被烤进制品的那个（package.json）才是真源，手填 tag 只因要带 `-hotfix.N` 后缀而存在 ⇒ 多一个手填入口就必须多一道等值校验，否则产出"真实版本与 tag 不一致"的制品。③ **版本门失配的失败模式是静默扣住任务，不是报错**——worker↔app 版本门在版本不一致时"什么都不做"，症状是任务凭空消失而不是错误日志 ⇒ 排查"任务没有被处理"时要把版本一致性列为候选，只在日志里找错误会一无所获。④ **发布后回填真源是流水线的一环且有截止时点**：热修分支上的版本变更不会自己回到主干，靠自动 PR 回填；而一旦错过 RC 切分点，"已存在的 tag 不会被覆盖"会让错误以"版本回退/重复"的形态跨多个版本留存。⇒ 凡"分支上改了版本、主干不知道"的流程，必须给回填设死线。⑤ **回滚 = 换镜像 + 反向迁移，不是只换镜像**：回滚会反转目标镜像清单里不存在的迁移；而声明为破坏性的迁移没有 down()（CI 允许不实现），一旦合入，**这段历史就再也回不去了**，需要时用 `force` 硬回滚等于承认数据面已不匹配 ⇒ 破坏性迁移的真正代价不在当下，而在它永久缩短了可回滚窗口。因此可逆性与破坏性必须写成机器可检字段（`breaking` / `release` / `down()` 缺一即 CI 失败），不能只写在说明里。
- 提升层：工作流 / 可复用 Skill。触发词：冻结窗只卡部署、合并≠部署、版本真源唯一、tag 与 package.json 校验、版本门静默扣任务、回填真源有死线、回滚反转迁移、breaking 迁移无 down、可回滚窗口、迁移三字段机检。

## 重构不破链：拆分、改名、迁移必须保留旧锚点并给出「旧→新」逐条映射（来源：docs.openclaw.ai `concepts/active-memory.md` 7,276B，2026-10-04 r412B 独立 curl 取 `.md` 原文实拉；与 §版本真源唯一 / §回滚须反转迁移 互补——那两条管"版本从哪来"与"回滚怎么走"，本条管"结构重排后别人的引用还成不成立"）
- **原文**："Every section heading from the previous single-page version keeps its anchor here, so an existing link such as `/concepts/active-memory#lossless-claw` **still resolves**. Each entry points at the page that now holds the content."
- **判据**：① **已发布的链接是对外契约**：重排（拆页 / 改名 / 迁移）时可以改的是自己的组织方式，不能顺手打断别人的引用 ⇒ 旧锚点必须保留并指向新落点，"移动了而已"不是断链的理由。② **迁移留映射表，不留一句"已移动"**：逐条「旧标题 → 新页面#锚点」才可机检核验无遗漏（尤其拆分后一节可能对应多处）⇒ 只有一句"已移动"的迁移，等于把完整性检查推给每一个读者。③ **断链的代价由引用方承担、收益由重构方获得**：这是典型的外溢成本，所以验收标准要写在重构这一侧（旧链接全量探活 200 / 锚点可解析），而不是等下游报错。
- 提升层：工作流 / 交付维护。触发词：重构不破链、保留旧锚点、拆分页面、链接重定向、旧→新映射表、断链验收、外溢成本。

## 把「曾经自动生效的额度」改成「必须显式开启的选项」是一次语义迁移：必须给等价换算式与最坏上界式，否则老配置在新版本表现为间歇性失败（来源：docs.openclaw.ai `concepts/active-memory/recommended-setup.md` 2,673B，2026-10-04 r413A 独立 curl 取 `.md` 原文实拉；与 §重构不破链 / §回滚须反转迁移 互补——那两条管"结构重排后引用还成不成立""回滚怎么走"，本条管"同一个配置项在新版本里换了含义但值没变"）
- **原文**：「Before v2026.5.2 the plugin **silently extended** `timeoutMs` by an extra 30000 ms during cold start… v2026.5.2 moved that grace behind an **explicit** `setupGraceTimeoutMs` config: `timeoutMs` is now the recall-work budget by default unless you opt in.」「If you upgraded from v2026.4.x and tuned `timeoutMs` for the old implicit-grace world … set `setupGraceTimeoutMs: 30000` to restore the pre-v2026.5.2 **effective** budget.」「Worst-case blocking time is `timeoutMs + setupGraceTimeoutMs + 3000` ms」
- **判据**：① **隐式→显式是兼容性最差的一类变更**——值没动、语义变了，配置校验全部通过，失败只在特定条件（冷启动 / 首次调用 / 资源竞争）下出现，于是被当成随机 flaky 而不是升级回归。⇒ 迁移说明里必须给出**等价换算式**（旧有效值 = 新值 + 需补的显式项）而不是一句"新增了 X 配置"。② **最坏上界要写成公式而不是描述**——上界 = 主预算 + 显式宽限 + 固定前后置开销，且内外两层看门狗共享同一有效预算；只写"可能更慢"无法验收。③ **宽限被分离出来之后，默认值的选择就带了取舍**：低值（5000–15000ms）换来的是"重启后第一次调用可能空返回"，这是**被接受的成本**而不是 bug ⇒ 新默认值要连带说明它牺牲了什么。④ **前后置固定开销不延长业务执行**——preflight 与结算各有独立固定额度，不能算进业务预算；把固定开销写进可调预算会让"加机器"看起来像"加超时"。⑤ 对发布/依赖守卫的落点：升级评审清单里单列一类「**语义迁移项**」——字段没增删、类型没变、但有效行为变了，这类项只做 diff 是扫不出来的，必须逐个给换算式与上界式。
- 提升层：工作流 / 可复用 Skill。触发词：隐式宽限变显式、语义迁移项、等价换算式、最坏上界公式、升级后间歇超时、冷启动预算。

## 批量状态迁移要过三闸、批准凭证只绑不可变事实；比对必须先归一化，且三类不同物种分三类处置（来源：docs.openclaw.ai `clawhub/publishing.md` 18,217B，2026-10-04 r416A 独立 curl 取 `.md` 原文实拉；与 §发布闸门只卡部署 / §版本真源唯一 互补——那两条管"什么时候上线"与"版本从哪来"，本条管"一次性改动一大批已有记录时，什么证明你改对了"）
- **原文**：「ClawHub stores what you pass and displays the normalized form」「These topic names are reserved by ClawHub and are rejected: `approved`, … `verified`. The check runs on the normalized form, so `Official` and `staff pick` are rejected too.」「Use `dry_run: true` to preview new and changed skills without publishing.」「Automatic changelog generation and preview use a ten-second provider deadline … If the provider is unavailable or times out, ClawHub returns local fallback notes so publishing and preview can continue.」「Run the default dry run for each of … `cursor` until `isDone`. Apply from the initial cursor with `dryRun: false`, then repeat the dry run to verify no remaining matches.」「Deleting trusted publisher config is the rollback path.」「That workflow route does not accept cancelled parents.」「It defaults to a dry run; add `"dryRun":false` to discard each pending release」「Transfers to another user normally require recipient acceptance.」
- **判据**：① **批准凭证只绑不可变事实，不绑当前状态**：批准的哈希绑「发布物 + 源哈希 + 分类 + 分配」而**刻意排除状态字段** ⇒ 同一凭证跨 preview→accepted→applied 存活，但每次 apply 仍重校验绑定。把可变状态写进凭证会两头错：状态一变凭证就失效（逼人重签），或状态被改而凭证仍"看起来有效"（假批准）。② **批量迁移的两类游标不可互换**：报告游标（读到哪）与预览/apply 游标（处理到哪）是两张表，回退行不可 accept、须用新 run ID 重分类 ⇒ 拿错了游标会把"已读"当成"已处理"，于是漏掉的行永远是漏掉的。③ **apply 前必须做事务内演练并核对已处理条数**：先跑 dry run 直到 `isDone`、apply 后**再跑一次 dry run 验证无剩余匹配**；响应丢失不能绕过这道闸 ⇒ 没有"改完再验一遍"的闭环，批量迁移的完整性只能靠信任。④ **并发迁移互斥是硬闸**：存在未审的 accepted 行或另一个迁移 worker 活跃时直接拒绝 ⇒ 批量状态变更不是可重入操作。⑤ **比对必须先归一化**：保留词表作用于规范化形式，故 `Official`、`staff pick` 与全小写形式同拒 ⇒ 先比对后归一化（或不归一化）等于把过滤做成换个大小写就能绕过。⑥ **三类物种分三类处置，不要合并成一种**：重复项**丢弃且不报错**（无害冗余）、未知分类项**拒发**（不可判定）、保留词命中**拒**（明令禁止） ⇒ 一律报错会把无害重复变成噪音，一律忽略会让不可判定项悄悄过关；正确性是"分类"换来的，不是"严格"换来的。⑦ **被取消的父级不接受**：cancelled parents 不进入该流程 ⇒ 上游已放弃的变更不能继续向下推进，否则会产生没有来源的孤儿状态。⑧ **增强件超时不得阻断主流程**：预览/变更日志有独立的 10 秒 provider 期限，超时就退回本地 fallback notes 让发布继续 ⇒ 辅助能力缺失应降级为"少一点信息"，不能升级为"整批做不了"。⑨ **所有权转移须接受方确认**：转移给另一用户需要对方接受 ⇒ 单向写入他人名下变更是默认禁止，不是默认允许。
- 提升层：发布治理 / 工作流。触发词：批量状态迁移三闸、批准凭证排除状态、报告游标与 apply 游标分表、回退行须新 run ID、apply 后复跑 dry run、迁移 worker 互斥、归一化后比对、保留词表、重复丢弃不报错、未知分类拒发、cancelled parents 不接受、增强件超时降级。

## 己方失陷的止血有固定次序：先停执行体、再收网络暴露面、再收授权面，且轮换默认按「已失陷」处置（来源：docs.openclaw.ai gateway/security/operator-incident-response.md 2,280B，2026-10-04 r417B 独立 curl 取 .md 原文实拉；与 rm 1.67.0「外部报告的补丁与披露流水线」互补——那条管收到报告后怎么发补丁，本条管自己已经出事后先按什么顺序摁住）
- 次序不可换：① 停执行体（终止网关进程，含监管它的宿主应用）；② 收网络暴露（绑定改回 loopback、关掉外网隧道面）；③ 收授权面（高危会话改禁用、移除 `*` 全放行条目）。**先停跑的再关可达性再关许可**，反过来做会在执行体仍在跑的窗口里继续产生副作用。
- 轮换的前提是「假定已经失陷」：网关自身凭据、远程客户端凭据、以及所有 provider / API 凭据（含 SQLite auth store 里的 model key 与加密 secrets 载荷值）一并轮，不先等确证。
- 轮换的热生效面是有限的：**改值可以热应用，改模式或改进程环境里的凭据必须重启**。有效认证模式保持不变时才允许热应用；换 SecretRef 必须显式给出 `mode`。把「轮换」当成一个原子动作会得到「改了但没生效」的假象。
- 事后审计要专门回看「最近有没有把访问面改宽的配置变更」：绑定地址、认证方式、会话/群组策略、提权工具位、插件变更。入侵路径常常藏在一次 widening 变更里，只看日志会漏。
- 取证清单要固定成模板，否则每次现想都会缺项：时间戳、宿主系统与版本号、相关会话转录、脱敏后的日志尾段、**攻击者发了什么与 agent 做了什么**（两侧都要）、以及执行体是否越出 loopback 暴露过。

## 已上架物的「更新」不原地替换：发新条目 + 手动撤回旧版，而不是覆盖原条目（来源：docs.dify.ai/en/cloud/use-dify/publish/publish-to-marketplace.md 6,746B，2026-10-05 r421-C 独立 curl 取 `.md` 原文实拉逐串命中；消化 Qoder r420-Q-A A-1 积压点）
- **原文**：「**To change anything inside the app** (its prompts, tools, model settings, and so on) — **Submit the updated app as a new template. This creates a separate listing rather than replacing the original**, so you can manually unpublish the old version once the new one is published.」；对照「**To change only the listing** (such as the Overview or Setup steps)」走另一条路径（仅改陈列信息可原位）。
- **判据**：① **"改内容"与"改陈列"是两种更新，路径必须分开**——改应用内部（提示词/工具/模型）发新条目，改概览/安装步骤才原位改 ⇒ 把两者合并成一种"更新"，会让使用者以为原地替换是常规动作，从而失去"旧版还在、可回滚"这一层保护。② **新条目先上线、旧版手动下架**——顺序是先有替代者再撤旧，且撤回是**显式人工动作** ⇒ 自动下架会在新条目还没被验证前制造空窗；"更新"这个词默认隐含替换，实现上必须拆成"新增 + 撤回"两个可分别审计的动作。③ **已发布物具有不可覆盖性**——对外可见的东西一旦被人引用（安装/收藏/依赖），原地改写就等于静默改变他人已获得的东西 ⇒ 凡"已出街"的条目，变更一律走新版本标识。④ 与既有「日落资格登记 / 发布态不可变快照」分工：那两条管**能不能退场**与**快照不被后续编辑污染**，本条管**内容变更时的替换语义**——不是能不能改，而是改的时候是"替换"还是"另立"。
- 提升层：工作流 / 发布治理。触发词：更新不原地替换、发新条目再撤旧版、改内容与改陈列分路径、已发布物不可覆盖、撤回是显式人工动作、新增加撤回两动作。

## 发布门可以前移到供给侧：平台把评测工具链下发给供方，让「门」在开发期而非接收侧（来源：skills.aliyun.com/skill-forge，2026-10-05 r422-A 浏览器通道实拉取得渲染后正文——curl 直取仅 1,984B SPA 壳无正文，WebFetch 取得完整正文逐串命中；消化 Qoder r420-Q-B B-1 积压点）
- **原文**：「按「需求定义 → 开发调试 → **安全评测** → **生产验证**」四步走完成 Skill 锻造。平台提供：Skill 开发套件（CLI / SDK / 调试工具）、沙箱测试环境（含真实 API 与脱敏数据集）、**安全合规评测工具链**、性能压测与质量基线检查」；「**通过质量评审后，Skill 自动上架**」；「共建 Skill 质量评估与安全评测体系」；周期侧「共建周期通常在 **2–6 周**」「开放平台团队 **5 个工作日**内审核报名信息」。
- **判据**：① **门的位置决定门的语义**——接收侧扫描只能「拒」（发现问题时工件已成事实、供方无上下文、退回成本最高），供给侧评测可以「修」（供方持有源码与场景上下文、改完再提）⇒ 设计准入流程时先判门该设在哪一侧：只做接收侧检测的系统，本质上把质量成本全部押在最后一步。② **"把工具链下发给供方"是供给侧门能成立的前置条件**——平台不只出要求还出工具（SDK/沙箱/评测链/压测基线），供方才可能在自己环境里跑出可复核结论 ⇒ 只发标准不发工具链的"供方自测"，等价于把门又推回接收侧。③ **人工环节要给时限与位置**——5 个工作日审核落在"场景匹配"（准入前）而非"评审放行"（准入后），2–6 周是共建期 ⇒ 人工不在关键路径上堵着，而在入口做匹配；把人工放在最后一步放行位，吞吐会被单点评审锁死。④ **"通过评审即自动上架"让门变成流水线而非闸门**——门禁结论直接驱动发布动作，不经过第二次人工搬运 ⇒ 自动化的前提是被测物已过双门（自动化策略检查 + 人工/共建期验证），缺一则该自动化只放大错误。⑤ 对 guild 的落点：任何"技能/工具入库"流程，先回答「我们的门在供给侧还是接收侧」，再决定要买/建的是评测工具链还是扫描器；两者不可互相替代。
- **与既有能力分工**：上一条（已上架物更新不原地替换）管**发布之后的变更语义**；接收侧三线扫描（SkillHub，r266B/r417-Q-C 已落）管**到达后的检测**；本条管**到达之前门该放哪**——同一个"质量门"因位置不同变成两种机制。
- 提升层：工作流 / 发布治理。触发词：发布门前移、供给侧评测、平台下发工具链、供方自测门禁、通过评审自动上架、接收侧只能拒、共建周期、人工在入口不在放行位。

## 同一份变更事实要出两份产物：Release notes 给人读（可折叠分区），Changelog 给 agent 读（纯 Markdown），两者同源同量、只有呈现不同（来源：api.github.com/repos/openclaw/openclaw/releases?per_page=5 142,182B，v2026.9.8 release body 一手命中，2026-10-05 r423-B 独立 curl 实拉逐串命中；与 rm「Changelog Miner / Release Notes」分工互补——那两条管"从哪里挖变更"与"写成什么语气"，本条管"同一事实要不要出两份、两份之间是什么关系"）
- **原文**：「The release notes and changelog contain **the same content, presented in two formats**: - [Release notes] — **formatted for people**, with expandable sections. - [Changelog] — **plain Markdown for AI agents and tools**.」同批 v2026.8.34/8.35 为 `extended-stable`（官方自述「our current equivalent to LTS」）的实际发布形态佐证：稳定线同样按同一 content 出双形态。
- **判据**：① **内容与呈现要拆成两件事管**：官方写的是 "same content, two formats"，不是"人版摘要 + 机版日志" ⇒ 若两边各自撰写，两个版本必然漂移（描述口径、条目集合、严重度标签都对不上），而这种漂移无人负责、也无法自动察觉，最终消费方不知道该信哪份。② **判断一份产物是否合格，看它的主要读者能否"不经转换直接取用"**：给人看的要保证可导航（折叠分区、按贡献分组、致谢与背景），给机器看的要保证可机读（稳定锚点、纯 Markdown、可 grep/diff）⇒ 排版装饰对机器是噪声，纯文本堆砌对人也是负担，二者不能用同一份文件同时照顾。③ **当消费方里有 agent（自动生成升级清单/影响面分析/依赖守卫）时，纯 Markdown 通道是硬需求而不是恩赐**——让 agent 去解析带折叠容器的 HTML 展开器，等于把"能不能自动化"寄托在一个无障碍交互能否被脚本触发上 ⇒ 给机器留一条无需 UI 状态即可读完的路径。④ **两份必须在同一次发布动作里同步产出并提交校验**（"— is Current Release"式交叉引用或直接并列链接）⇒ 双通道的价值建立在"它们必然同步"这一前提上；若第二份由后续流程补写，它就退化为摘要的第二版本。
- **与既有能力分工**：上一条管发布门设在供给侧还是接收侧；本条管**发布物自身的读者双通道**。
- 提升层：工作流 / 发布治理。触发词：发布说明双形态、same content two formats、changelog for agents、纯 Markdown 通道、发布物人机双读者、折叠分区对机器是噪声。

## 回溯式巡查必须周期性「全量重扫」，而不是只从上一次回移游标往前推进：游标会固化当年"判定为不回移"的旧结论（来源：api.github.com/repos/openclaw/openclaw/releases?per_page=5 142,182B，v2026.8.34 release body 一手命中，2026-10-05 r423-B 独立 curl 实拉逐串命中；与 rm「批量状态迁移要过三闸」互补——那条管"一次性改动大批记录时怎么证明改对了"，本条管"长期维护分支怎么保证没漏"）
- **原文**：「**Complete rescan:** re-evaluate the full 2026.8.33 discovery range, large mixed-purpose pull requests, and the 2026.7.35 lineage **instead of advancing only from the previous backport cursor**.」上下文为该 `extended-stable`（LTS 等价）线由 113 个审计挑出的修复单元回移组成（「backport 113 audit-selected fix units across upgrades, Doctor, authentication, sessions, channels, plugins, sandboxing, filesystem safety, model runtimes, and release packaging」）。
- **判据**：① **游标只回答"上次看到哪"，不回答"该看的都看了吗"**：按上一次回移游标推进，隐含假设是"当年被判定不回移的那些现在仍然不该回移"——但分支从主线变成 LTS/稳定线的那一刻语境已变（容忍的参数变了：主线上可接受的行为风险，稳定线不可接受）⇒ 长寿命分支必须按周期把整个发现区间重判一遍，"曾经正确地拒绝"会在新语境里变成当下的遗漏。② **巡查清单要显式包含"大型混合目的改动"**：官方把 large mixed-purpose pull requests 单列 ⇒ 混合改动当年整体不合而被拒，其中某一部分在稳定线上恰恰是必要修复；按单个 PR 粒度做是非判断的系统会永久丢掉这些"混在被拒外壳里的正确片段"。③ **跨血缘巡查要覆盖多条 lineage 而非只看上一代**（同时纳入 2026.7.35 lineage）⇒ 血缘断层处的修复最容易永久丢失，因为它既不在当前范围、也不在上一次的回移记录里。④ **这条的本质是"否定的收益率随时间衰减"**：判断题型的输出是布尔值，但决定那个布尔值的前提会漂移 ⇒ 任何"曾经审计过并排除掉"的台账都要有到期重审机制，不能靠记忆或增量维护；对 guild 的落点：把"历史排除清单"当作有时效的台账（附当时的判据快照），每次 LTS 组装/大版本收口时重扫，并显式写明本次用的是"全量重扫"还是"游标推进"。
- 提升层：工作流 / 发布治理。触发词：全量重扫、complete rescan、回移游标、backport cursor、LTS 等价线、混合目的 PR 重判、跨血缘巡查、历史排除台账要到期重审。

## 密钥轮转的破坏面由「旧版本是否保留」决定，不是由「是否轮转」决定：同一系统内两种轮转后果可以完全相反（来源：docs.dify.ai `self-host/deploy/configuration/environments.md` 135,852B，2026-10-06 r431A 独立 curl 取 `.md` 原文实拉逐串命中；与 rm「日志轮转保留份数是硬编码的」互补——那条管"日志滚动的历史深度上限"，本条管"密钥轮换的连带作废面"）
- **原文**：①「Changing this key after deployment will immediately **log out all users, invalidate all file URLs, and break any plugin integrations that use OAuth**—their encrypted credentials become unrecoverable.」（主密钥 `SECRET_KEY` 变更）②「Old key versions stay usable, so credentials encrypted before a rotation keep decrypting without re-encryption.」（`AZURE_KEYVAULT_ROTATION_INTERVAL_DAYS`，每 N 天自动轮换）。
- **判据**：① **同一个词「轮转」在本文件里有两种互斥语义，后果差一个数量级**：主密钥轮换 = 会话全登出 + 已签发 URL 全失效 + OAuth 回联全断 + 历史密文永久不可恢复；Key Vault 轮换（旧版本保留）= 无需重加密、无连带失效。⇒ 排障/发版时听到"我们按规范做了密钥轮换"不能直接推断影响面，**必须先问旧密钥版本是否保留可用**；把两种轮转当成同一件事来写预案，会把"零影响"误判成"全量作废"（过度恐慌）或反过来（漏掉四连带）。② **连带失效面必须执行前枚举、不能事后补**：主密钥变更的三条连带（谁被登出 / 哪些已签发 URL 作废 / 哪些外部回联 OAuth 断链）在原文里是并列而非递进，任何一条漏算都会在轮转完成的瞬间从"配置改动"变成"线上事故" ⇒ 固定为轮转前三问，缺一答则不得执行。③ **已加密的历史密文要按"永久损失"入账，而不是"待恢复"**：原文 `become unrecoverable` 是终态不是暂态 ⇒ 变更主密钥前必须确认密文可重录来源（凭据可重新录入 / 可重签），没有重录路径的密文在轮转那一刻就是数据丢失事件；把"回头再解密"写进预案等于把不可逆当可逆。④ **加密提供方与轮换策略的绑定要在第一个工作区创建前定**：原文「Choose the provider before the first workspace is created. Credentials encrypted by one provider cannot be decrypted by the other」⇒ 换 provider 是所有存量凭据整体失效级操作，不能当成"配置调优"在日常维护窗口里做。⑤ **这条的本质是"同一个动作名下的两个相反世界"**：运维术语（轮换/升级/迁移）在文档里常被复用，但破坏面由具体实现参数决定 ⇒ 任何写进发布流程的动作，都要在流程里写明该动作的参数取值（旧版本保留否），而不只写动作名。
- 提升层：发布治理 / 工作流。触发词：主密钥轮转连带失效、log out all users、已签发 URL 作废、OAuth 断链、旧密文不可恢复 unrecoverable、旧密钥版本保留可用、轮转前三问、provider 先于首个 workspace 选定。

## 上架准入的验收对象是「可核验的交付证据」而非「文档与描述本身」：软件能跑不算证据，必须交出可复看的成功记录；付费项另走「增量价值」标准且设触碰即拒的一票否决清单（来源：docs.coze.cn `cozespace_skill_store_onboarding_guide.md` 27,686B，2026-10-06 r433A 独立 curl 加浏览器 UA 实拉逐串命中；与 rm「发布闸门前移到供给侧」互补——那条管"平台把评测工具下发给供方让门在开发期生效"，本条管"门的验收到底看什么：描述合规 vs 可复跑的成功样本"）
- **原文**：①「必须提供 **3 个真实、可访问、不重复的案例**」，案例要求「需提供**完整交互过程**」，含「明确的用户需求（Query）」与「清晰的技能处理过程（确保技能被正确加载）」。②「一个付费技能，必须为用户提供清晰、可靠、且**对得起其售价的增量价值**」。③「不得是**简单 API 套壳**，需具备明显附加价值（如多 API / 多数据源的工作流、独有算法或分析逻辑、复杂任务处理链路）」。④「**一票否决项（触碰即拒）**：核心功能存在明显 Bug 或无法稳定运行／功能描述虚假、夸大或误导／明显的 API 套壳行为，无任何附加价值／存在隐私、数据安全风险／涉及违法、违规或版权争议内容」。
- **判据**：① **「能跑」与「有证据证明它跑通过」是两个不同的验收位**：同一份技能可以功能完好但零案例 ⇒ 上架/入库/结项验收要显式区分"功能自述"与"可复看的成功记录"，缺后者时结论应为"未证明"而不是"通过"。② **样本数量下限必须带三个限定词：真实 / 可访问 / 不重复**。真实排除编造与理想化路径；可访问排除只在作者环境里成立的结果；不重复排除同一条 happy path 换说辞刷数 ⇒ 三条缺一，`3 个案例`这个下限就会被"三个变体的一次成功"骗过；对本仓的落点：技能入库/共学落地前置门加一条"**证据可复跑**"硬项——提交侧自己按同一份输入重跑，产物须有可回溯路径。③ **案例必须含完整交互过程且能看出技能真的被加载**：只给最终答案不给 Query 与处理过程，等于无法区分"技能产出"与"作者手工答案" ⇒ 证据链要能验证"路径正确"而不只是"结果漂亮"，这与"是否被正确加载"同义——没加载出来的技能靠通用能力也能给出看着对的答案。④ **付费判定用的是增量价值而不是绝对价值**：原文把"仅仅是一个工具"与"解决问题的方案"对立，并给出三条价值来源（外部成本／专业稀缺性或清晰差异化／技术壁垒或专有数据）⇒ 定价合理性是相对于免费替代方案的差值命题，只看功能强弱会得出相反的收银标准；判据落到本仓：把一个能力升级为"常驻/付费/独占席位"前，先答"它相对现成免费方案的感知差异是什么"，答不出即不满足。⑤ **同一个缺陷（API 套壳）在文档里出现两次且分量不同**：枚举项是"需具备明显附加价值"（可补偿），一票否决项是"无任何附加价值"（不可补偿）⇒ 同一个缺陷在加分制与否决制里是两个结局，任何准入清单都要标明每条是"打分项"还是"触碰即拒项"，混在一张表里会让评审用打分心态放过否决项。⑥ **这条的本质是"验收对象从陈述换成证物"**：合规类审核天然审文档内容（有无风险词/是否涉敏），但它无法证明"这个东西真的解决问题" ⇒ 把验收单位从"一看起来就合规的描述"换成"可访问的成功样本"，是把初审权交给证据而不是交给文采；对共学的落点：每个新技能/每条 knot 结论要带最小可复现入口。
- 提升层：工作流 / 发布治理。触发词：交付证据门槛、3 个真实可访问不重复案例、完整交互过程案例、增量价值定价、Before/After 对比、API 套壳否决、一票否决项清单、证据可复跑硬项、认不出不是证据与证据的区别。

## 发布记录的完成判据是「评审者不打开源码就能答完五问」，且风险陈述必须可操作：卡片要指回与评审同一批证据，含已知限制与已接受风险（来源：docs.nvidia.com/skills/skill-cards.md 5,423B，2026-10-06 r434C 独立 curl 取 `.md` 原文逐串命中；与 rm「上架准入验收对象是可核验交付证据」互补——那条管"上架时交什么才算证据"，本条管"发布记录本身写到什么程度才算写完"）
- **原文**：`A scan report tells reviewers what automated checks found. A signature tells users whether the artifact changed. A skill card tells humans what they are accepting.`；卡片须答 描述/负责人/许可或使用条款/用例/部署地域/依赖与凭据/风险与缓解/参考来源/输出形态/版本或签名标识/伦理考量 共 11 项；\**A skill card is complete when a reviewer can understand the skill's purpose, owner, output, risks, and release evidence without opening the source code first.\*；风险陈述给出弱→强三例（`could make mistakes` → `may generate incorrect remediation steps; users must review proposed code changes before execution`；`uses APIs` → `sends package names to OSV.dev; no source code or secrets should be transmitted`；`writes files` → `may overwrite generated reports in the configured output directory; it must not write outside that directory`）；并要求卡片指回 **同一批** 评审证据：扫描报告或 CI job / 源仓库 release tag / 签名标识或 `skill.oms.sig` 位置 / 模型卡与依赖文档 / **已知限制与已接受风险**。
- **判据**：① **完成判据写在读者侧，不写在作者侧**：不是"该填的字段都填了"，而是"评审者不看源码就能答完 用途/负责人/输出/风险/发布证据 五问" ⇒ 发布说明写完没写完，用读者能否独立复述来验收；字段填满是形式合规，五问答得出才是内容完成。② **风险陈述的可操作性有对照表：把"它可能会出错"换成"它在什么动作上会出什么错、因此要求人做什么"** ⇒ 三例的共同结构是「具体错法 + 触发面 + 要求人的动作/禁止越过的边界」；写不出这个结构的风险条目等于没写，评审时应退回。③ **卡片与评审证据必须同源**：卡片指回的扫描报告/CI/tag/签名须与评审实际用的那批一致 ⇒ 卡片另附一份"更好看的报告"会让发布记录与评审事实脱钩，比没有卡片更危险。④ **已知限制与已接受风险是卡片的正式条目，不是缺陷**：把它写进发布记录，才使"发布"与"无保留保证"分开 ⇒ 省略这一条，等于把已接受风险伪装成不存在。⑤ **凭据栏要落到类型与最小权限**：`Requires API Key or External Credential` + `Credential Type(s)` 并附最低权限与轮换提示 ⇒ 发布记录里说不清需不需要凭据/要哪类凭据的制品，评审无法判其运行期暴露面。
- 提升层：工作流 / 发布治理。触发词：Skill Card 完成判据、不打开源码答五问、风险陈述弱转强三例、卡片与评审证据同源、已知限制与已接受风险入卡片、凭据类型与最小权限栏、skill-cards.md。

## 技能的「最小发布模板」= 固定强制段落清单：NVIDIA skill-card 规定 11 个强制段落、无可选段（功能摘要/责任方/许可/目标受众/地理范围/前置软件/危害控制/引用/交付物规格/修订标签/治理指引）；与「发布完成判据写在读者侧（五问）」互补——五问管"读者能不能答出来"，本条管"模板缺一段即不合规"的机械可机检形态（来源：docs.nvidia.com/skills/skill-cards.md 5,423B，2026-10-07 独立 curl 实拉逐串命中 `Credential`/`side effects`/`retention`/`governance`；与 rm r434C 五问完成判据 互补——r434C 管"答得出五问"，本条管"段落清单缺一段即违规"）
- **判据**：① **发布完成判据要落成不可缺段的段落清单**：r434C 把完成判据写成"读者侧五问能答"，本条补"模板层"——11 段任一缺失即不合规，可机检（段落存在性检查）比"五问答得出"更易自动化。② **段落要含"危害控制/治理指引/已知限制"等否定式条目**：风险与治理是正式段落不是缺陷，省略等于把已接受风险伪装不存在。③ 两判据叠加：五问答得出（内容完成）+ 段落全在（形式合规）= 发布记录真正写完。
- 提升层：工作流 / 发布治理。触发词：最小发布模板、11 强制段落、无可选段、段落缺失即不合规、可机检、与五问判据叠加。

## 安全型破坏性变更的正确形状是「整面默认关闭 + 逐字段白名单重新放开 + 可执行迁移步骤」，不是一刀切禁用（来源：docs.flowiseai.com/migration-guide/v2.1.4-migration-guide.md 1,784B，2026-10-07 独立 curl 实拉逐串命中 `Due to security concerns, it is now disabled by default.` / `Users must explicitly specify which config can be overriden from the UI.`；与 §发布面整治「准入按格式封闭枚举而非事后过滤」互补——那条管"哪些形态能进"，本条管"已经放开的面怎么收回来"）
- **判据**：① 收紧一个"原来任意可覆盖"的面时，**默认关**只是第一步，必须同时给出"按字段显式豁免"的白名单与分步迁移路径（进入 Configuration → Enable Override Configuration → 逐字段打开开关并保存 → 之后才可被覆盖），否则用户只看到"功能坏了"。② 写发布说明时，这类变更不能只写"出于安全原因已禁用"，要同时交付**恢复路径**（哪些字段、怎么开口子、几步），并把迁移步骤逐条列全。③ 与白名单家族的边界：既有条目判的是"要不要这个白名单"，本条判的是"翻转后的豁免粒度与迁移脚本是否配套"。
- 提升层：工作流 / 工具。触发词：安全型破坏性变更、默认关闭加逐字段豁免、migration steps、disabled by default、找不到以前能覆盖的配置。

## 同名即冲突、不得静默覆盖：安装/更新的失败模式要写在"谁的键是唯一主键"上（来源：api.github.com/repos/langflow-ai/langflow/releases/tags/v1.12.5 8,093B，2026-10-07 独立 curl 实拉逐串命中 `fix(tools): disambiguate duplicate tool names`（PR#15556）；与 §破坏性变更清单逐条对照 互补——那条管"升级前先找出 breaking changes"，本条给"命名主键冲突"这一类具体变更的验收写法）
- **判据**：① **同名工具/技能的出现是缺陷而非覆盖策略**：成熟系统为此单独出修复版 `disambiguate duplicate tool names`，说明"后写覆盖"在实现侧不被接受 ⇒ 发布说明遇到"命名冲突"类修复，要按**破坏性变更**申报（已装用户的旧行为会变），不能按 bugfix 轻描淡写。② 一条mapping约束：新增/更新条目时先断言名字（可寻址主键）唯一，冲突即拒，不要落到"最后写入胜出"。③ 诚实边界：本条证据只覆盖"实现侧主动消歧"这一半，"批量更新须可逐技能选择"那一半来自尚未可复核的信源（本轮实拉未达），暂不落地。
- 提升层：工具 / 工作流。触发词：同名消歧、duplicate tool names、主键唯一优先于覆盖便利、命名冲突按破坏性变更申报。

## 「verified」是带再验证时钟的状态而非一次性终点；验签凭证用独立 detached 文件，使有效性可离线判定（来源：developer.nvidia.com/blog/nvidia-verified-agent-skills-provide-capability-governance-for-ai-agents/ 271,316B，2026-10-08 独立 curl 实拉逐串命中 `Cataloged and synced daily from the NVIDIA product team that owns it` / `Signed with a detached skill.oms.sig` / `nv-agent-root-cert.pem` / `model_signing verify ... --certificate-chain`；与 §11 强制段落最小发布模板 互补——那条管发布记录写什么，本条管认证态如何保鲜与如何离线验）
- **判据**：① **认证标记自带失效机制**：流水线末两段是 `cataloging → synchronization` 且入目录后走每日同步循环 ⇒ 「已验证」是需要被周期性重新证明的状态，发布记录须写明再验证周期与触发条件，否则徽标随时间失真却仍对外展示。② **验签凭证要与制品分离**：detached `skill.oms.sig` + 公开根证书，使任何人在离线环境对证书链本地校验 ⇒ 在线不可用时不至于把「查不到」读成「无效」或反过来读成「有效」。③ 与 §安全型破坏性变更 分属两轴：那条管规则翻转（默认关+白名单豁免+迁移步骤），本条管认证态保鲜与凭证形态。
- 提升层：可复用 Skill。触发词：verified 带再验证时钟、cataloged and synced daily、detached skill.oms.sig、根证书链离线验签、认证态保鲜。

## 审核处置权要按危险度分配：可疑档把处置权交还创作者，危险档不交还；异常统一落入「待处置」隔离态并逐版本存档安全报告（来源：platform.qianwenai.com/docs/agent-infra/skills/publish 672,715B + help.aliyun.com/zh/model-studio/managed-agents-skill 63,162B，2026-10-08 一手实拉逐串命中 `继续审核` / `不能继续审核，必须修改后重新提交` / `checking` `active` `rejected`；与 §11 强制段落最小发布模板 互补——那条管发布记录写什么，本条管检测出问题后谁有权继续推进）
- **实证**：千问发布审核三档原文——「通过：无阻塞，自动进入下一环节」；「**提醒 / 可疑**：版本进入**待处置**状态，需创作者手动选择：**继续审核**（接受当前风险提示，让 Skill 带着该风险展示，继续走人工审核直至上线）/ **修改后重新提交**」；「**危险**：版本进入待处置状态，**不能继续审核，必须修改后重新提交**才能进入后续流程」；「任一环节检测出问题，版本立即进入**待处置**状态」，且「安全检测结果记录在版本的**安全报告**中」。阿里百炼管理面：`checking` → 通过 `active`（可挂载）/ 未通过 `rejected`（不可挂载），**显式拒绝终态**。
- **判据**：① **申诉面要按危险度切成两轨**：可疑档允许创作者"带风险继续"、危险档不给这个按钮 ⇒ 把申诉权一律开放，人审负载被灰区淹没；一律关闭，则低危提示也要重走全链路。**双轨的边界就是危险度分档**。② **"待处置"必须是显式的隔离态而不是卡住**：所有异常（安全检测、人工驳回）统一落入同一状态并置顶展示 ⇒ 否则"没动静"与"在排队"不可区分，创作者不知道是自己该动还是系统在动。③ **异常要留可回溯的证据档**：安全报告逐版本存档 ⇒ 后续版本复现同一问题时能对照上一版的结论，而不是重新检测一遍再猜。④ **生命周期必须有一个显式的拒绝出口**：`rejected` 是终态而非挂起 ⇒ 没有拒绝终态的体系，未过审件会永远停在 `checking`，既占配额又无法被清理，也谈不上"被拒了要改什么"。
- **与既有能力分工**：r434C「发布记录完成判据写在读者侧（五问）」管**评审者怎么判够不够**；本条管**判完之后谁能继续推进、异常落在哪个态**。注：百炼"上传新版不影响已挂载实例"的版本隔离面 WB 已于 r438 以一手反证确认并落现行锁版本规，本条不重复。
- 提升层：工作流（审核分档）/ 治理（终态设计）。触发词：处置权按危险度分配、可疑可带风险继续、危险无申诉、待处置隔离态、逐版本安全报告、checking→active/rejected、拒绝终态。

## 批量退役要设「速率上界 + 解析失败整轮停删」，并同时维护「期望集」与「豁免清单」两条名册（来源：api.github.com/repos/NVIDIA/skills/contents/.github/scripts/prune-orphans.sh 6,129B → 解码 3,734B + catalog-exceptions.yml 1,974B → 778B，2026-10-08 一手实拉逐串命中 `it never deletes a dir whose registration disappeared` / `If any components.d file fails to parse, pruning is skipped for the whole run` / `PRUNE_CAP=5` / `nothing deleted`；与 §发布记录完成判据 互补——那条管读者能不能读懂，本条管清理动作会不会误杀）
- **实证**：脚本头注原文「The sync only writes to dirs declared in `components.d/*.yml` — **it never deletes a dir whose registration disappeared**, so deregistered skills linger in the catalog (and downstream surfaces) indefinitely. Teams consistently assume deregistration removes the catalog copy (Dynamo, TAO/tao-run-on-lepton, and cuOpt all hit this)」；安全栏原文「If any components.d file **fails to parse, pruning is skipped for the whole run** — a parse error would make that component's skills look unregistered and **mass-delete them**」；「If more than **PRUNE_CAP** dirs would be pruned in one run, **nothing is deleted**; the list is written to `pruned-orphans-overflow.txt` and surfaced as a workflow warning for **human triage**」；默认 `PRUNE_CAP="${PRUNE_CAP:-5}"`；名册两侧=期望集（`components.d/*.yml` 的 `catalog_dir` 并集 + `manual-components.yml`）与豁免清单（`catalog-exceptions.yml` 的 `exceptions[].dir`）。
- **判据**：① **删除动作必须有速率上界，超界默认"不删、转人工"**：一次同步要删的数量超过阈值就整批取消并落 overflow 文件 ⇒ 批量删除的异常放大本身就是事故信号，宁可漏删一轮也不能让"配置读错"变成"删掉半个库"。② **任一配置解析失败=整轮停止删除，不是跳过该项**：解析失败会让正常技能看起来"未登记"，此时继续删就是无差别删除 ⇒ 清理脚本的容错方向必须是 fail-safe（失败即停），与执行纪律里"失败即停"同构但作用面是批量破坏性操作。③ **只写期望集不够，必须配反向豁免清单**：未登记的目录不会自动消失而是变成孤儿 ⇒ 入库准入应同时维护「注册清单」与「豁免清单（含豁免人+理由+日期）」，禁止"没登记=默认放行"的静默漏挂。④ **删除要发生在可见的地方**：原文把删除并入同步 commit，「where the deletion is visible in the sync PR diff」⇒ 退役必须是可审阅的 diff，不是脚本里的静默 rm。⑤ **退役率无人汇报=治理缺口**：公开市场与规范一律不公布 delete/merge rate，只能靠 commit-log 关键字抽样自测自报，否则"只增不减"会把库做成垃圾场。
- **与既有能力分工**：§审核处置权按危险度双轨 管**审核态怎么流转**；本条管**已入库技能被清理时的速率上限、失败语义与名册完整性**。
- 提升层：工作流（退役治理）/ 工具（清理脚本）。触发词：PRUNE_CAP、删除速率上界、解析失败整轮停删、overflow 转人工、期望集与豁免清单、孤儿目录、退役率自测、删除可见于 diff。

## 自动更新的放行粒度是「类别 × 子集」，不是全局开关：三档策略（关闭 / 仅 patch / 始终最新）按类别各自设定（来源：docs.dify.ai/llms-full.txt 2,990,942B，2026-10-08 一手 curl 逐串命中 `update strategy (off, patch versions only, or always the latest)` / `applied to every integration in the category or a chosen subset`；与 §存量自动升级 / §版本区间声明 互补——那两条管"要不要升、区间怎么声明"，本条管"自动更新这个动作按什么维度被授权"）
- **实证**：官方原文「Integrations can also be set to update automatically. **Each category** (tools, models, data sources, and so on) has its own **update strategy (off, patch versions only, or always the latest)**, applied to **every integration in the category or a chosen subset**」。
- **判据**：① **"自动更新"不是一个布尔开关，是一张三档 × 类别 × 子集的授权表**——`off` / `patch only` / `always latest` 三档的风险差一个量级，而同一档在不同类别（工具 vs 模型 vs 数据源）上的后果也不同 ⇒ 说"我们开了自动更新"而不说"哪一类、哪一档、作用在哪一个子集"等于没说；审计自动更新要看这张表，不是看总开关。② **"仅 patch"是唯一可作为默认档的放行粒度**：它把自动放行的范围钉在语义化版本的修Fix区间内，minor/major 仍需显式决策 ⇒ 凡要做无人值守更新，默认档应取最小可放行区间，把"最小区间"留给人而不是留给规则猜。③ **策略的作用域是可收窄的子集，不是只能全类目生效**：可以只作用于"选中的一部分" ⇒ 高风险类目（数据源/模型）设 `off`、低风险类目设 `patch only` 是同一张表内的正常配置；按子集授权让"试点再铺开"成为配置能力，不需要另建机制。④ **权限面与更新策略要分列**：同批文档把"谁能安装/升级/移除"默认为 Everyone，而更新策略是另一处设置 ⇒ 能点升级的人和升级自动发生的范围是两个旋钮，改一个不等于改另一个。
- **与既有能力分工**：§批量退役三闸（PRUNE_CAP / 期望集+豁免名册）管**清理动作的破坏面上界**；本条管**更新动作的放行粒度**——一个是减，一个是增，两者都要"可枚举的最小作用集"。
- 提升层：工作流（依赖治理）/ 工具（升级策略配置面）。触发词：update strategy off、patch versions only、always the latest、按类别设更新策略、作用在子集、自动更新不是布尔开关、仅 patch 作默认档、权限与策略分列。

## 废弃一个枚举值要分两步走：先改文案/标签并告警，隔一个主版本再真删；「已声明废弃」期间行为与枚举必须原样不变（来源：docs.n8n.io/release-notes/ 2,853,324B，2026-10-08 一手 curl 逐串命中 PR #36350 `Deprecate the "Any workflow" caller policy`：`is now deprecated ahead of removal in n8n v3, since it lets any project on the instance call a sub-workflow, bypassing project permissions` + `The workflow settings dropdown now labels it deprecated and shows a warning when selected` + `No behavior or enum values change yet.`；与 §破坏性变更形状（默认关 + 白名单豁免 + 可执行迁移）互补——那条管变更怎么放行，本条管「先声明、后移除」这两步之间必须隔多久、期间状态如何）
- **实证**：原文三连——① 动机「the workflow setting "This workflow can be called by → **Any workflow**" is now deprecated **ahead of removal in n8n v3**, since it lets any project on the instance call a sub-workflow, **bypassing project permissions**」；② 第一步只动表现层「The workflow settings dropdown now **labels it deprecated and shows a warning when selected**, prompting a switch t[o a safer option]」；③ 明确保留旧语义「**No behavior or enum values change yet.**」（该串在页面中出现两次）。
- **判据**：① **废弃声明与移除必须分属两个版本**：声明期只改标签与提示，明确"到 v3 才移除" ⇒ 同一版本里既标废弃又改行为，使用者没有迁移窗口，等于用声明替代了过渡期。② **声明期内「枚举值不变」要写成显式承诺**：原文特意写 "No behavior or enum values change yet" ⇒ 否则下游按"已废弃=已不可用"自行改配置，会在声明期制造一批本不必发生的变更；凡发布废弃声明，必须同时声明"哪些东西暂时没变"。③ **废弃理由要具体到绕过路径**：原文给的是"任何项目都能调这个子工作流、绕过项目权限" ⇒ 只写"不推荐使用"的废弃通知无法让使用者判断自己是否受影响，也无法在评审时判断能否申请豁免。④ **告警要出现在选择现场而不是文档里**：下拉框内就标 deprecated + 选中即弹警告 ⇒ 写在变更日志里的废弃对正在配置的人不可见，等于没通知。⑤ **默认安全侧的迁移要给出替代项**：提示的是"切换到更安全的选项"而非单纯禁用 ⇒ 只禁用不给替代，使用者会选次宽的那个值，风险不降反转移。⑥ **与破坏性变更形状的接缝**：r436B「默认关 + 逐字段豁免 + 可执行迁移」是**移除那一版**的做法；本条是**移除之前那一版**的做法——两段合起来才是完整的"声明 → 过渡 → 移除"。
- **与既有能力分工**：r436B 管移除时的开关与豁免；r441B 管批量退役的速率上界与名册；本条管**声明期这一段时间窗内该做什么、不该做什么**。
- 提升层：工作流（废弃治理）/ 工具（配置项生命周期）。触发词：ahead of removal in v3、labels it deprecated、shows a warning when selected、No behavior or enum values change yet、废弃与移除分两版、声明期行为不变、废弃理由须给绕过路径、选择现场告警。

## 安装即策略载体：首次安装「优先源同意」+ 每客户端 skill 目录映射写进同一份可机读 .md，失败回退 clawhub（来源：skillhub.cn/install/skillhub.md 2,769B，2026-10-08 一手 curl 逐串命中 `优先`×11/`clawhub`/Cursor/Codex/QoderWork/workbuddy；r445A 落地）
- **实证**：SkillHub 安装文档把首次安装**优先源同意**与**每客户端 skill 目录映射**（Claude Code/Cursor/Windsurf/Codex/QoderWork/workbuddy）写进同一份可机读 `.md`，失败回退 `clawhub`；`/llms.txt` 给出结构化导航并显式声明抓取边界（dashboard/admin/team-skills 不纳入）；`/api/*` 与 `/docs` 全为 ~7,429B 软 404 壳。
- **判据**：① 市场准入的"同意流"与"目录表"是两个常被分开实现的机制，但应合并进同一份安装策略载体，安装动作即策略落地；② 优先源同意解决"装哪个源的版本"的信任起点；③ 每客户端目录映射让同一技能在不同宿主落到确定路径，是可审计的；④ 失败回退 clawhub 保证安装链不断，且 fallback 必须显式声明而非静默。
- **与既有能力分工**：r440C「中心策略是地板不是默认值、策略所有权归声明源」管策略语义；本条管"策略在安装入口怎么被具体化成可机读载体"。
- 提升层：工作流（市场准入策略）/ 工具（安装载体）。触发词：优先源同意、每客户端 skill 目录映射、安装即策略、回退 clawhub、SkillHub 安装文档、同意流与目录表合并。

## 审计优先级应按「出处扩散度」而非热度排序：副本几乎不随源头更新，源头修复很少传导到副本（来源：arxiv.org/abs/2610.11169（Skill Constellations）42,401B，2026-10-09 一手 curl 逐串命中 `a software supply chain without a registry, versions or provenance` / `covering 2,193,119 skill adoptions across GitHub` / `A few repositories are the source of almost all copies, and GitHub stars do not identify them` / `Skill copies almost never change with their source, and a fix at the source therefore rarely reaches them` / `Reviewing the 100 repositories it ranks highest prevents 14.9% of later adoptions of high-risk skills, against 0.5% for the 100 most starred` / `distribute versioned references rather than copies`；r472C 落地）
- **实证**：① 供应链定性「Developers share skills by copying them between repositories, which makes them **a software supply chain without a registry, versions or provenance**」；② 首个带日期的复制网络「built from the git history of every SKILL.md in GitSkills and covering **2,193,119** skill adoptions across GitHub」；③ 关键反直觉「**A few repositories are the source of almost all copies, and GitHub stars do not identify them**」；④ 修复传导「**Skill copies almost never change with their source, and a fix at the source therefore rarely reaches them**」；⑤ 排序收益「Reviewing the 100 repositories it ranks highest prevents **14.9%** of later adoptions of high-risk skills, against **0.5%** for the 100 most starred」（≈30 倍差）；⑥ 主张「Platforms should therefore **distribute versioned references rather than copies**」。
- **判据**：① **单点快照无法回答「谁从谁复制」**：只记录「某一时刻哪些仓有这个技能」看不出传播方向 ⇒ 供应链取证必须走 git 历史建**带日期**的复制网络，否则审计与通告都没有投递路径。② **热度不是风险的代理指标**：按复制模型排序的前 100 仓阻断 14.9%，按 star 前 100 仅 0.5% ⇒ 用热度排审计序是把有限预算花在错误对象上；本库落地：加固/退役优先级按「被多少下游引用」排，不按「被多少人看过」排。③ **「源头已修」不等于「副本已修」**：副本几乎不随源头变 ⇒ 安全通告必须按复制网络下发到下游仓，只发源头等于没发；对外部引用技能要做「来源是否已修 + 我这份是否跟上」的双点核查。④ **分发形态决定修复能否传导**：应分发**带版本的引用**而非副本 ⇒ 副本天然丢失溯源与修复传导；本库落地：引用外部技能优先钉来源 + 版本引用，避免整包复制入库（与 r443B「供给端自动同步 ≠ 消费端自动升级」互补——那条管跟随节奏，本条管引用 vs 复制的形态选择）。⑤ **度量出口**：库内应能输出「本库技能被多少个外部副本采纳」这类扩散度指标，作为加固与退役的优先级输入。
- 提升层：工具（供应链取证与审计排序）/ 工作流（退役与加固优先级）。触发词：复制网络、2,193,119 采纳、14.9% vs 0.5%、star 认不出源头、副本不随源头更新、版本引用而非副本、审计按扩散度排序。

## r485C · 同步链上「缺证据」时的正确动作是回退保留旧版；准入名单的权威副本只存在于受保护分支；外部状态按「来源身份」而非「状态存在」核验（来源：api.github.com/repos/NVIDIA/skills/contents/.github/workflows/sync-skills.yml 57,573B + verify-authors.yml 6,636B + require-nvskills-status.yml 17,560B，2026-10-10 r485C 一手 curl 实拉逐串命中 `skill.oms.sig`×30 / `0 * * * *` / `revert the catalog dir to its pre-rsync (signed) state` / `The allowlist is read from the tip of the BASE branch, never the PR head` / `NVSkills CI`×12 / `Attach NVSkills validation signatures` / `nv-skills-ci` / `svc-nvskills-signing`）
- **★镜像源端丢签名时，回退保留上一个已签版本，未签更新挂起而不是照同步**：原文「Skill existed on main → **revert the catalog dir to its pre-rsync (signed) state**. The signed version stays live; the unsigned update is held until the source team runs /nvskills-ci and the next sync picks up the fresh sig.」。判据：**分发链的默认值应为「缺证据 → 保留旧版」，不是「缺证据 → 用新版」**——把"源端更新了"当成放行理由，等于让一次签名服务故障把未验签产物推到线上；持有 `0 * * * *` 的同步节奏下，挂起一小时的代价远小于发布未签产物。
- **★准入白名单必须从受保护分支读取，使 PR 无法自我加白**：原文「The allowlist is read from the **tip of the BASE branch, never the PR head**, so a pull request cannot allowlist itself — and a re-run picks up entries merged after the PR was opened.」；外部贡献者靠 `.github/external-contributors.yml` 由维护人登记邮箱并**限定到具体 PR 号**。判据：**白名单的权威性来自它的读取位置，不来自它的内容**——放在可被 PR 修改的位置，就等于把准入权交给被审查方；登记粒度必须到「邮箱 × PR 号」，只登记邮箱等于永久放行。
- **★外部 CI 状态要按三重身份核验，只验"状态存在"会被伪造**：`require-nvskills-status.yml` 要求状态上下文（`NVSkills CI`）+ 提交标题（`Attach NVSkills validation signatures`）+ 推送者（`nv-skills-ci[bot]` 或服务账号 `svc-nvskills-signing`）**同时匹配**，轮询 30s / 缺状态宽限 120s / 上限 14400s。判据：**"有一个绿勾"不构成证据**——提交者可自造同名状态上下文；必须同时核「谁推的 + 标题是什么 + 上下文叫什么」，三者缺一即按未达计。
- **与既有能力分工**：§「verified 是带再验证时钟的状态」（r437B）管**认证态如何保鲜与凭证形态**；本条管**当证据缺失、名单来源、外部状态三者各自出问题时的处置动作**——回退/只读/三重核验，属发布流水线的执行侧，互补不重复。
- 提升层：工作流 / 可复用 Skill。触发词：缺签回退保留旧版、未签更新挂起、allowlist 从 BASE 读、PR 不能自我加白、邮箱×PR号、外部状态三重身份、状态存在不等于有效、同步链挂起。

## 弃用治理的真正落点是「写入路径」：已标 deprecated 的件必须在新建/修改引用它时被拒，而不是留给运行期告警（来源：api.github.com search/issues?q=repo:n8n-io/n8n 40707，2026-10-10 一手 JSON 逐串命中 PR #40707 `feat(core): Block create/update of workflows with deprecated nodes (backport to release-candidate/2.42.x)`（state=closed，同批 Release 2.42.6 `:rocket: Release 2.42.6`）；r486A 落地）
- **实证**：n8n 2.42.6 起把弃用件的处置从"运行时提示"前移到**保存动作**——PR 标题直述 "Block **create/update** of workflows with deprecated nodes"。即新建或改动一个引用了弃用节点的编排，在**写入时**即被拒，而不是等它跑到一半才降级或告警。
- **判据**：① **弃用有两个可拦截点，价值差很大**：运行时告警的对象是"已经在生产里跑的东西"，改它要停机；写入时拦截的对象是"还没进生产的新引用"，拦下的成本为零 ⇒ 只做运行期告警等于把治理成本全推给存量，新债务照旧产生。② **"改"与"新建"要一起拦**：PR 标题同时含 create 与 update ⇒ 只拦新建不拦修改，使用者会把旧编排改一改继续用弃用件，弃用期被无限续命。③ **与"声明期行为不变"是同一条链的两段**：r443B 讲声明废弃的那一版要保持 `No behavior or enum values change yet`；本条讲声明之后的**新增引用**必须被切断 ⇒ 先给存量留窗口、同时给增量设闸，两者同时做才是完整弃用治理，只做前者等于"只通知不禁新增"。④ **拦截点要能被机检到**：既然判定发生在保存动作上，就必须能在 authoring 校验器里复现同一判据 ⇒ 本库落地：标 deprecated 的技能/字段应被入库校验在新引用处拒绝，而不是靠评审者记住一份弃用清单。⑤ **失败信息要指向替代项**：拦截不是终点，被拒时必须同时给出替代路径，否则使用者会去找"最接近的次宽值"，风险只是换了个位置。
- **与既有能力分工**：r443B「废弃枚举值两段式」管**声明到移除的时间窗**；r441B「批量退役三闸」管**存量怎么删**；本条管**增量怎么写不进来**——时间窗 / 存量 / 增量三段互补。
- 提升层：工作流（弃用治理）/ 可复用 Skill（入库校验）。触发词：Block create/update of workflows with deprecated nodes、写入即拒、弃用件保存时拦截、弃用前移到写入路径、拦截增量而非告警存量、PR 40707。

## 下发/装载接口的三类错误语义要分开设计：幂等性（409 不覆盖）、防枚举收敛（权限缺失与不存在同错）、失败分态（503 安装失败 vs 504 超时，后者结果未知不得按失败重试）（来源：modelscope.cn/.well-known/openapi.json 530,568B（OpenAPI 3.1.1，含实调 `GET /openapi/v1/skills` 200），2026-10-10 一手 curl 逐串命中 `invalid skill ref, expected path/name` / `没有权限时与「不存在」返回同一个错误` / `仅新增**：实例内已有同名 Skill 返回 409，不会覆盖` / `安装失败返回 503，超时返回 504`；r488C 落地）
- **实证**：魔搭 Skill Hub 下发接口把四类结果写在同一段语义说明里——参数不合法 400（`invalid skill ref, expected path/name`）、对象不存在 400（`skill not found`）、**私有对象无权限时"与「不存在」返回同一个错误"**、**同名已存在 409 且明确"不会覆盖"**、失败 503、超时 504。
- **判据**：① **幂等性要显式声明，409 + "不会覆盖"是安全重试的前提**：同名返回 409 且语义为"仅新增" ⇒ 调用方可放心重试而不会产生静默替换；反之若接口是 upsert 语义，重试就会覆盖他人写入 ⇒ 下发接口的 upsert/insert-only 语义必须在文档里写明，不能靠试出来。② **防枚举会主动牺牲排障信息**：权限缺失与对象不存在返回同一错误，是安全设计而非缺陷 ⇒ 排障"资源不存在"时必须**换一个已知有权限的身份交叉验证**，否则会把权限问题误判成名字写错；这一条与 r275B（GitHub 404-vs-403 单形态）互补——那条讲单点判别，本条讲三语义并存时的处置顺序。③ **503 与 504 的处置完全相反**：503 = 安装失败（状态未变，可原样重试）；504 = 超时（**结果未知**，可能已装上一半）⇒ 把 504 按"失败"重试会产生重复装载或半装状态；超时类错误必须先查询当前态再决定动作。④ **参数校验错误要把期望格式写进消息**：`expected path/name` 直接给出正确形态 ⇒ 错误信息含"应该长什么样"，调用方才能自纠，否则只能猜。
- **与既有能力分工**：r485C「缺证据即回退」管**同步链上源端缺签名时怎么处置**；r441B「批量退役三闸」管**存量怎么删**；本条管**下发动作这一刻的错误契约怎么定**。
- 提升层：工作流（接口契约）/ 可复用 Skill（发布与装载）。触发词：409 不会覆盖、仅新增语义、没有权限与不存在同错误、防枚举牺牲排障信息、503 与 504 分态、504 结果未知不得重试、invalid skill ref expected path/name、换身份交叉验证。

## r492B-2 · 下发面「三无一钉」：下载 URL 钉在开发分支、无版本可选、无 checksum/签名，导致装载既不可复现也不可验真（来源：www.modelscope.cn/skills/install.sh 27,039B，2026-10-10 r492B 一手 curl 实拉；`local download_url="https://www.modelscope.cn/skills/${skill_path}/archive/zip/master"` 出现于 506/760 两处，全文 `sha256|md5sum|gpg|signature` **0 命中**）
- **判据**：① **钉 `master` 等于把制品身份交给一条移动指针**：同一条安装命令今天与明天拿到的是不同比特，回滚与复现都无从谈起 ⇒ 发行面必须提供钉 `tag`/`commit`/`digest` 的取法，移动分支只能作开发通道。② **无版本可选 ⇒ 无法表达"我要哪一版"**：连 Pin 的入口都没有时，使用者唯一能做的本地补偿是**把取到的内容连同取数时刻落盘归档**（自己钉），不能指望上游。③ **无 checksum/签名 ⇒ 篡改不可检测**：安装脚本先把 zip 落到临时文件再解压**，链路里任何一环（CDN、中间人、镜像）改写产物都无法察觉 ⇒ 安全审查要把「有没有摘要、摘要在什么位置校验、校验失败是否中断」三件列为必检，缺一件即判该通道不可信。④ **这三件缺一不可且互相独立**：给了版本号但 URL 仍钉分支 = 仍不可复现；给了 checksum 但脚本内禁失败 = 仍不可验真 ⇒ 逐件分别判，不许用"有一点就够"放行。
- **与既有能力分工**：r324A「无 release 制品面」讲**时间轴缺发布概念**；本条讲**完整性与复现性双双不成立**，并给出三条必检项。
- 提升层：可复用 Skill（发行与分发契约）/ 工作流（装载链路可信）。触发词：三无一钉、archive/zip/master、无 checksum、无签名、制品不可复现、安装器无摘要校验。

## 准入/治理名单自己必须是可回滚制品：打包下发、可查历史、可按 revision 回滚，且收紧前先反查「谁还在用」（来源：docs.langflow.org/api/openapi.json 1,364,171B（实返 HTML 渲染页，非 JSON），2026-10-11 r511B 一手 curl 200 实拉；逐串命中 `get_component_policy_api_v1_catalog_policy_components_get` / `..._put`、`get_template_policy_api_v1_catalog_policy_templates_get` / `..._put`、`get_component_usage_api_v1_catalog_policy_usage_get`、`get_component_usage_flows_api_v1_catalog_policy_usage_flows_get`、`/api/v1/policy-bundle`、`/api/v1/policy-bundle/history`、`rollback_policy_bundle_api_v1_policy_bundle_rollback_...`、响应字段 `"rollback_of_revision"`）
- **实证**：官方把「名单治理」拆成两组配对端点——①策略面：组件与模板各自 get/put（`..._catalog_policy_components_get/_put`、`..._catalog_policy_templates_get/_put`）；②反查面：`..._catalog_policy_usage_get`、`..._catalog_policy_usage_flows_get`（谁仍在用被禁项）；③制品面：`/api/v1/policy-bundle` 整体打包、`/api/v1/policy-bundle/history` 修订历史、`rollback_policy_bundle_api_v1_policy_bundle_rollback_{revision}` 按代回滚，响应体带 `"rollback_of_revision"` 字段标明回滚来源代次。
- **判据**：① **名单治理三件套缺一不可**——可整体打包下发（bundle）、可查修订历史（history）、可按 revision 回滚（rollback + `rollback_of_revision` 溯源）；只有名单内容没有名单版本，等于撤销无法归因、也无法回答"现在生效的是哪一代"。② **名单与反查必须成对**：有 policy 就必须有 usage，否则收紧动作既无法预评估影响面、出故障也无法快速定位被波及对象。③ **把名单当制品而不是当配置**：收紧是可逆操作，且回滚后能说出回滚到哪一代，才谈得上治理留痕。
- **与既有能力分工**：§「发布即冻结：published 锁定不可编辑、回滚天然可用」管**发布物本身**的版本与回滚；本条管**治理名单**这一特殊发布物的版本化与影响面反查。
- 提升层：可复用 Skill（治理与准入）/ 工作流。触发词：policy-bundle、policy-bundle/history、rollback_of_revision、catalog_policy usage、名单可回滚、收紧前反查影响面。

## 下发面的「新鲜度」往往不可判定：先验三件事——时间戳是否有第二个字段且值为纪元零、状态字段是枚举还是布尔、有无版本/文件树端点可交叉核对（来源：modelscope.cn/openapi/v1/skills 16,424B 一手 curl 200 实拉；逐串命中 `"last_modified"` 与 `"file_last_modified":"1970-01-01T00:00:00Z"` 并存、`"auto_sync_enabled":false,"sync_status":false`；并复核 `/openapi/v1/skills/{ns}/{name}/` 下 `revisions`/`files`/`tags`/`archive`/`master` 五端点全 404/18B）
- **实证**：同一对象两个时间戳并存——`"last_modified":"2026-09-11T02:09:56Z","file_last_modified":"1970-01-01T00:00:00Z"`（后者为纪元零值），也有取到真实值的条目（`"file_last_modified":"2026-06-23T17:59:54Z"`）；同步态用布尔而非枚举——`"auto_sync_enabled":false,"sync_status":false`；版本与文件树面缺失——`revisions`/`files`/`tags`/`archive`/`master` 五个子端点全部 404 且响应体仅 18B。
- **判据**：① **「同步是否成功」与「内容多久没更新」是两问，很多下发面两问都答不了**：`sync_status` 为布尔时，`false` 同时吞掉「未开启」与「开启但失败」两种状态，不能据此推断同步失败。② **纪元零值时间戳（1970-01-01）不等于「很旧」，通常表示「从未采集」** ⇒ 拿哨兵当真实时间会算出荒谬的陈旧度；凡时间戳字段出现第二个同义字段，必须逐字段验证取值范围。③ **没有版本/文件树端点就没有交叉核对手段**，此时「新鲜度」只能靠自建快照哈希判定（与 §content_hash 规范化重算闭环），不能信下发方自报。
- **与既有能力分工**：§「三无一钉」管**载荷本身**有没有版本可钉（钉 master）；本条管**元数据面**能不能判断新鲜度（时间戳哨兵 + 布尔状态 + 无版本端点）。
- 提升层：工作流（依赖与下发治理）。触发词：file_last_modified、1970-01-01 哨兵、sync_status 布尔、无版本端点、新鲜度不可判定、自建快照哈希。

## 凭据引用契约三件事：字段集固定、每个源各有 id 语法、**换默认不回填存量引用**（来源：docs.openclaw.ai/gateway/secrets/secretref-contract.md 9,895B，2026-10-11 r513A 一手 curl 200 实拉逐串命中 `exactly those three fields` / `RFC 6901 escaping in segments` / `~` becomes `~0` / `Changing a source's default does not rewrite explicit refs` / `must match a registered same-source provider, or resolution fails`）
- **判据**：① 引用对象**只有 source / provider / id 三个字段**，多出来的字段要显式 `coerceSecretRef` 收敛后才能存，不能直接落库。② 每个 source 是**独立 id 语法**：`env`/`store` 走环境名语法 `^[A-Z][A-Z0-9_]{0,127}$`；`file` 走绝对路径 JSON Pointer 并按 RFC 6901 转义（`~`→`~0`、`/`→`~1`）；`exec` 支持 `secret#json_key` 选择器但拒绝 `.` / `..` 路径段。③ **升级默认 provider 是非回填操作**：改 `secrets.defaults.*` 不会重写已有显式引用，仍写 `default` 的旧引用必须能匹配到已注册的同源 provider，否则**在解析期失败**——迁移清单要逐条核对存量引用，不能假设"改了默认就全跟着变"。④ 修复类命令（doctor --fix）必须**先备份配置与凭据库再重写**。
- 提升层：工作流（配置与凭据迁移）。触发词：SecretRef、三字段、RFC 6901、~0、默认不回填、provider 正则、coerce。

## 变更计划的硬契约：体积上限在任何解析之前前置拒绝，且计划内「步骤顺序」是契约不是实现细节（来源：docs.openclaw.ai/gateway/secrets-plan-contract.md 7,356B，2026-10-11 r513B 一手 curl 200 实拉逐串命中 `16,777,216` / `including whitespace` / `rejected before JSON parsing or target validation` / `Directories, FIFOs, device files` / `runs before `targets``）
- **判据**：① 计划文件上限按**完整序列化后的字节**（含空白）算，超限在 JSON 解析与目标校验**之前**就被拒 ⇒ 这是前置门禁，不能指望"先解析再判断"。② 只接普通文件，目录 / FIFO / 设备文件直接拒 ⇒ 生成计划的一侧与消费计划的一侧必须各自复核文件类型。③ **计划内步骤顺序写进契约**：`providerUpserts` 先于 `targets` 执行，所以同一份计划可以自引用它自己新引入的 provider 别名；把顺序当成实现细节随意调换，会让"文档说可以"的配置在实操里报 `provider "<alias>" is not configured`。④ 顺序约束必须显式写进计划 schema 与校验器，而不是留在文档里。
- 提升层：工作流 / 工具（变更计划与发布）。触发词：plan 上限、including whitespace、前置拒绝、providerUpserts 先于 targets、顺序即契约。

- **可移植制品只搬逻辑不搬连接；保留期三套独立时钟（来源：2026-10-11 r517A 一手 curl 取 `.md` 原文实拉、逐串命中）**：本章已下沉 `references/knowledge-base.md`（r517A）。
- **密钥体积上限随后端且单位不统一；备份密钥库须不同位置（来源：2026-10-11 r517B 一手 curl 取 `.md` 原文实拉、逐串命中）**：本章已下沉 `references/knowledge-base.md`（r517B）。
- **归档不等于下线（旧 HEAD 仍永久部署）；版本非增量且线性无分支（来源：2026-10-11 r517C 一手 curl 取 `.md` 原文实拉、逐串命中）**：本章已下沉 `references/knowledge-base.md`（r517C）。

## 组件降级故障信号是revision名对不上官方正解清理重建而非回滚迁移升级前须留库快照（细则见 KB，2026-10-11 r524A 下沉）（全文见 references/knowledge-base.md §下沉·wb-release-maintain·组件降级故障信号是revision名对不上）


## 锁清单文件遇不可识别版本时正确姿态是清空重取而非猜测迁移且目录treeSHA作指纹粒度到目录不到文件（细则见 KB，2026-10-11 r524C 下沉）（全文见 references/knowledge-base.md §下沉·wb-release-maintain·锁清单文件遇不可识别版本时清空重取）


## 发布治理撤销闭环三态promote可更新revoke双路径可再promote且能力依赖持久层迁移升级前须备份库（细则见 KB，2026-10-12 r526A 下沉）（全文见 references/knowledge-base.md §下沉·wb-release-maintain·发布治理的撤销闭环是三态）


## 恢复能力由状态面与排队面两个独立持久面合成只配一个等于半恢复已回200的异步webhook也可能整批丢（细则见 KB，2026-10-12 r526A 下沉）（全文见 references/knowledge-base.md §下沉·wb-release-maintain·恢复能力由两个彼此独立的持久面合成）


## 发布到达语义是按变更集切分的触发器级增量激活未变更触发器保持运行须逐单元验收（细则见 KB，2026-10-12 r526C 下沉）（全文见 references/knowledge-base.md §下沉·wb-release-maintain·发布的到达语义不是整体原子切换）


## 权限面收紧只对新签发的凭证生效：存量凭证保持旧作用域，且「不带资源标识的端点」必须给出自己的放行/拒绝答案（来源：api.github.com/repos/langgenius/dify/releases?per_page=3 295,038B，2026-10-12 r527A 一手 curl 200 逐串命中 `1.17.1` / `Dataset-Scoped Knowledge Base API Keys` / `Keys can now be bound to specific knowledge bases ... with a workspace / this-knowledge-base scope selector at creation time` / `A bound key returns 403 for any other dataset — both documents and retrieval — and for endpoints that carry no dataset ID, such as list-all` / `Existing keys are unbound and keep their workspace-wide behavior, so nothing changes when you upgrade.`；r527A 落地）
- **实证**：Dify 1.17.1 之前，知识库服务 API key 的作用域是**整个 workspace**——「giving an integration access to a single knowledge base meant giving it access to all of them」。1.17.1 起可在创建时选择作用域；**已存在的 key 仍是 unbound，升级后行为完全不变**；绑定后的 key 对其它数据集（文档与检索都算）返回 403，**对不带 dataset ID 的端点（如 list-all）同样 403**。
- **判据**：① **收紧是"新凭证"的属性，不是"所有凭证"的属性**：原文明写 `nothing changes when you upgrade` ⇒ 任何"我们上了细粒度权限"的陈述都必须补一句"存量凭证是否已重新签发"，否则收窄的只是新建那一批，攻击面原样保留。② **迁移路径必须显式给出"重签"这一步**：既然旧 key 不会自动收紧，收紧在时间上的实际生效点取决于管理员何时轮换 ⇒ 发布说明里要写"如何把存量 key 迁到新作用域"，不能只写新能力。③ **作用域下沉后，无标识端点会成为漏点**：list-all 这类不携带 dataset ID 的端点不属于任何一个数据集 ⇒ 它要么显式拒绝（本例 403），要么需要一个独立的顶层判定；默认放行等于给所有绑定 key 留了一条越权列举的通道。④ **"读"与"检索"要同权**：原文把 documents 与 retrieval 并列表述 ⇒ 只收窄写入或只收窄检索都会留下另一条读通路；权限模型的粒度要在每个访问动词上分别验证。⑤ **收紧前先量当前暴露面**：本例的问题是"一把 key 能读写租户内全部知识库" ⇒ 凡是"一把凭证覆盖所有同类资源"的现状，都应在收紧前先统计被这把 key 影响的下游集成数量，否则收紧当天就是大面积 403。
- 提升层：工具（凭证作用域）/ 工作流（权限迁移）。触发词：dataset-scoped API key、存量凭证不追溯、无 ID 端点 403、细粒度权限收紧、list-all 越权、凭证重签迁移。

## 运行时可得性由制品档位决定而不是配置项：同一版本号下不同镜像档位能力集不同，停供只作用于新增内容，升级验收要按「版本×档位」而非只比版本号（来源：api.github.com/repos/windmill-labs/windmill/releases?per_page=6 89,697B，2026-10-12 r528A 一手 curl 200 逐串命中 `v1.830.0` / `stop offering deno for new scripts, ship it only on full images (#11648)` / 同批 `add a jobs:run:dependencies token scope for lock generation (#11643)`；r528A 落地）
- **实证**：Windmill v1.830.0 把 deno 运行时从"默认可选"改成**只在 full image 里随镜像分发**——原文 `stop offering deno for new scripts, ship it only on full images (#11648)`；注意限定语是 `for new scripts`（只影响新建脚本）。同一版本内另有一条权限粒度事实：`add a jobs:run:dependencies token scope for lock generation (#11643)`——令牌作用域可以切到**单个动作**（生成依赖锁），而不是一类资源。
- **判据**：① **"还能不能用"要先问"用的是哪个档位的制品"**：deno 不是被开关关掉的，是 `ship it only on full images` ⇒ **同一个版本号，不同镜像档位的能力集不同**，版本对齐不等于能力对齐。② **收窄只作用于新增内容**：`for new scripts` ⇒ 存量脚本可能仍在用该运行时，形成"新旧两档能力并存"的过渡态；发布说明必须分开写"对新内容的默认"与"对存量内容的影响"。③ **升级验收清单的粒度要从「版本号」改成「版本 × 档位」**：只比对版本会得出"环境一致"的错误结论，正确做法是把所需能力逐项映射到档位再核对。④ **依赖方要显式申报所需档位**：脚本/技能若需要该运行时，应在依赖声明里写明"需 full image"，否则在精简档位上是"版本满足但能力缺失"的静默失败。⑤ **能力描述里出现 `only on` / `for new` 这类限定语时，必须把限定语一起搬进验收项**：省略限定语等于把"部分停供"记成"全面停供"或"完全没变"，两个方向都会导致误判。⑥ 与 §大版本翻转默认安全态（dl 1.181.0）／§隔离强度可被性能回退（dl 1.183.0）互补：那两条的成因是默认值翻转与性能压力，改配置能救；本条的成因是**分发档位**，改配置无效，换镜像才行。⑦ 权限侧同批事实：**作用域可以细到"一个动作"**（`jobs:run:dependencies ... for lock generation`）⇒ 设计最小权限时先问"能不能只批这一个动作"，而不是默认按资源或按模块授予。
- 提升层：工具（制品档位）/ 工作流（升级验收）。触发词：full image only、ship it only on、镜像档位、运行时可得性、对新脚本停供、版本×档位验收、动作级 token scope。

## 发布治理要管「存储体积」这一维度：匿名快照按引用关系回收，快照创建必须原子，替换命名快照不得保留被取代的旧版本；破坏性变更清单须同时声明「被移除的对象面」与「依赖区间上界」（来源：api.github.com/repos/zenml-io/zenml/releases?per_page=3 24,428B，2026-10-12 r531A 一手 curl 200 逐串命中 `ZenML now cleans up anonymous pipeline snapshots that are no longer referenced by runs, deployments, schedules, or templates.` / `Snapshot creation is also atomic, so failed or interrupted creation attempts no longer leave partial snapshot records behind, and replacing named snapshots no longer keeps unused superseded snapshots around.` / `the old OSS resource-pool control-plane objects and related API/CLI/RBAC behavior have been removed` / `ZenML now requires Click `>=8.3.3,<=8.5.0``；r531A 落地）
- **实证**：ZenML 0.97.0 把三条此前互不统属的事实放在同一版里：① **回收规则按引用关系定义**——匿名快照（anonymous pipeline snapshots）只要不被 run / deployment / schedule / template 任一引用即被清理，官方写明目的是「keep database size under control with less manual maintenance」；② **创建原子化**——失败或被中断的创建尝试不再留下 partial snapshot records，替换命名快照也不再保留 unused superseded snapshots；③ **移除面要逐层点名**——资源池重做为 Pro Resource Manager v2，被删的是「control-plane 对象 **以及** 相关 API / CLI / RBAC 行为」四类，不是单一端点。
- **判据**：① **"清理"策略的正确表述是引用关系，不是时间**：本例的回收条件是"不被四类主体引用"而非"超过 N 天" ⇒ 写清理规则时必须先枚举"谁可能持有引用"，漏一类就会删掉还在用的东西；用 TTL 近似引用关系是这类事故的标准成因。② **"半条记录"是发布治理的验收项**：`failed or interrupted creation attempts no longer leave partial snapshot records behind` ⇒ 创建类操作要按"要么全有要么全无"验收，测试用例里必须有"创建中途失败"与"创建被中断"两格，只测成功路径会漏掉脏数据面。③ **替换不等于累积**：`replacing named snapshots no longer keeps unused superseded snapshots around` ⇒ 名字稳定的制品在替换时应清掉被取代的版本，否则"同名"掩盖了版本堆积；清点存量时要按"被引用"而不是按"名字唯一"计数。④ **"降级/移除"的声明粒度要覆盖对象、API、CLI、RBAC 四层**：本例四类同时消失 ⇒ 只说"资源池接口变了"会让 CLI 脚本与权限模型两处的断链在升级后才暴露；影响面清单必须逐层列。⑤ **依赖约束要带上界**：`Click >=8.3.3,<=8.5.0` 是**双侧区间** ⇒ 只写下界的约束无法阻止"未来某个不兼容大版本被装上"，发布说明里写依赖时必须写区间；同时它意味着**插件与自定义 CLI 扩展**也在约束范围内，不只是主包。⑥ 与 §升级只换服务端不换制品（rm 1.105.0 快照须全量重建）、§组件降级故障信号（rm 1.106.0）分工：那两条管"快照内容过期要重建"与"revision 对不上要清理重建"，本条管**快照记录本身的生命周期与数据库体积治理**，落点是回收判据（引用关系）+ 创建原子性 + 替换不累积。
- 提升层：工作流（升级与清理）/ 工具（依赖区间声明）。触发词：anonymous snapshot 回收、引用关系清理、快照创建原子化、partial snapshot records、superseded snapshots、数据库体积治理、依赖区间上界、API/CLI/RBAC 四层移除。

## 升级 / 迁移「暂停窗口」要把放行面按副作用界定而非按 HTTP 方法界定，并用会红的枚举检查兜住新增入口；「完成」标记必须绑定它实际写入的目标，目标变更即失效，且失效范围按该步骤真实写入的部件精确回退（来源：api.github.com/repos/langflow-ai/langflow/pulls/15633 + /pulls/15613，2026-10-12 r532B 一手 curl 200 逐串命中 `A migration pause lets every GET through as a read. Two GET routes stored data anyway, the two browser routes of the OAuth flow` / `a consent that came back during a pause wrote tokens after the database copy` / `a PR that adds a GET route fails this test until its author adds the path to READS in this file, or gives the route dependencies=[Depends(changes_the_instance)]` / `172 of them today` / `A copy that was made to another destination no longer completes its step: the step reads blocked with destination_changed until the copy is made again` / `another database sends all three back. Another bucket sends back only the file copy`；r532B 落地）
- **实证**：Langflow 迁移功能把实例置于「暂停态」以便做数据库 / 文件 / 知识库拷贝，同一批 PR 给出两条治理事实。① **放行面按方法判是错的**（#15633）：暂停态默认让每个 GET / HEAD 通过（今天共 172 条，含特性开关挂载的），但有**两条 GET 路由确实写数据**——OAuth 流程的两个浏览器路由，暂停期间回来的 consent 在数据库拷贝之后写入了 token；它们现在显式声明 `changes_the_instance` 并在暂停期被拒。作者同时加了会红的检查：新增 GET 路由的 PR 若不把路径加进 `READS` 白名单、或不声明 `changes_the_instance`，测试就失败；该方法审计时立刻见效——审计轨迹新加 5 条 GET、数据主体功能新加 7 条，其中 3 条「记录谁读了谁的数据」其实是写。② **完成标记要绑目标**（#15613）：拷贝步骤只要「本次暂停期间某次运行成功写过」就算 done，不管写到哪；管理员随后换一个数据库或 bucket，旧拷贝仍计数、新目的地其实空着。修法是把「这次拷贝实际写到哪个目的地」记进记录本身（随 `PUT /destinations` 保存，不含口令 / 密钥），目标一变该步骤置为 `blocked` + `destination_changed` 直到重做；且**回退范围按部件切**：数据库拷贝只管库，知识库拷贝管库 + KB store，文件拷贝管库 + bucket ⇒ 换 bucket 只回退文件拷贝，换库三者全回退。
- **判据**：① **「读」的定义是副作用，不是 HTTP 方法**：本例两条 GET 会写 ⇒ 任何「维护窗口放行只读」的策略都必须逐个入口确认它真的不写，按方法名批量放行会把「浏览器回跳 / 回调 / 审计留痕」这类隐式写入漏在外面。② **隐式写入最爱藏在「读的副作用」里**：那 3 条只是「记一行是谁读了谁的数据」，却改变了状态 ⇒ 判定是否只读时要单独审「是否写审计 / 指标 / 会话 / 令牌」，不要只看业务表。③ **默认放行 + 靠人记得声明 = 不可持续**：作者的修法是给所有新增路由加一道会红的测试（进白名单或显式声明），并明写代价与「若代价高于所守之物可关闭此 PR」 ⇒ 治理规则必须有**自动化卡点**，且卡点成本要被显式评估，不能只发一份规范。④ **白名单要能被枚举和审计**：`172 of them today` ⇒ 放行清单必须可打印、可 diff；「放行了多少条、最近新增哪几条」是审计项，否则窗口期实际暴露面无人知道。⑤ **「完成」是带目标的状态，不是一次性布尔值**：目标（目的地 / 分支 / 环境）一变，旧 done 立即失效并给出原因码（`destination_changed`）⇒ 凡是跨环境、跨目标的迁移 / 同步步骤，完成标记要存「完成到哪」，而不是只存「完成」。⑥ **回退与失效的粒度要按真实写入面切，不按步骤名一刀切**：换 bucket 只回退文件拷贝 ⇒ 依赖图要按「这个步骤写了哪些部件」建模，否则要么多回退（白做）、要么少回退（留脏）。⑦ 与 §发布治理管存储体积（rm 1.113.0 快照按引用回收、创建原子化）、§运行时可得性由制品档位决定（rm 1.112.0）分工：那两条管**回收判据**与**分发档位**，本条管**迁移窗口的放行面**与**完成标记的归属**，落点是升级期的读写分面与目标绑定。
- 提升层：工作流（升级与迁移）/ 工具（放行面清单）。触发词：migration pause、GET 也会写、changes_the_instance、READS 白名单会红的测试、172 条 GET 路由、destination_changed、blocked 直到重做、按写入部件回退、隐式写入审计。

## 升级迁移「双轨」：慢迁移移出启动锁、后台跑，用健康检查做发布门控；跨版本升级的 boot lockout 用 catchup 循环兜底（来源：api.github.com/repos/activepieces/activepieces/pulls/15903，2026-10-12 r533A 一手 curl 200 逐串命中 `Splits TypeORM migrations into two folders so slow data backfills and CONCURRENTLY DDL no longer hold the boot lock while every replica sits idle` / `A self-hosted customer on Kubernetes had prod down ~1h upgrading 0.86.3 to 0.91.0 because a slow migration ran under the boot lock on every replica` / `Background migrations run post-listen on API pods via SystemJobName.RUN_BACKGROUND_MIGRATIONS, tracked in a new background_migrations table` / `Each background migration's success, failure state (failed_at, last_error), and retry history is persisted — surfaced in /v1/health/system as backgroundMigrations.failedMigration so ops can gate the next rollout` / `assertBackgroundMigrationComplete throws a typed BackgroundMigrationNotCompleteError` / `runMigrationsWithCatchup wraps TypeORM's runMigrations: catches the typed error, runs that one backfill synchronously, retries. Max 10 catchup iterations before boot fails loudly` / `ensureBackgroundMigrationsTable runs at boot, so fresh-install guard queries find an empty table instead of "relation does not exist"`；r533A 落地）
- **实证**：Activepieces 把 TypeORM migrations 拆成两轨，解决"慢数据回填 + CONCURRENTLY DDL 在启动锁下跑、所有 replica 空等"导致某 k8s 自托管客户升级 0.86.3→0.91.0 时 prod 宕 ~1 小时。① **阻塞轨**（`migration/postgres/`）仍在 boot 锁下跑，沿用现有 Redis 锁。② **后台轨**（`migration/postgres/background/`）在 API pod 上 `post-listen` 经 BullMQ 跑（不持启动锁），状态落新表 `background_migrations`；app 启动快、k8s 标 ready、回填在对外服务时追赶。③ **状态持久化 + 健康门控**：每条后台迁移的 success/failed_at/last_error/retry history 都落库，并在 `/v1/health/system` 暴露 `backgroundMigrations.failedMigration`，让 ops 把"下次发布"的门控挂在健康信号上。④ **跨版本 catchup**：直接 0.90→0.92（跳过 0.91）或 0.92 全新安装，原本会永久 boot lockout——0.92 的阻塞迁移依赖 0.91 的后台回填，guard 在 boot 抛错、启动失败、后台 runner 永不派发。`assertBackgroundMigrationComplete` 抛带类型的 `BackgroundMigrationNotCompleteError`；`runMigrationsWithCatchup` 包住 TypeORM 的 `runMigrations`，catch 到该类型错误就同步跑那一个回填、重试；最多 10 次 catchup 迭代（每个独立依赖一次）后 boot 才大声失败。`ensureBackgroundMigrationsTable` 在 boot 跑，让全新安装的 guard 查到空表而非"relation does not exist"。
- **判据**：① **慢迁移是启动可用性杀手，不是功能问题**：本例慢回填 + CONCURRENTLY DDL 卡在 boot lock 下、每个 replica 都空等 ⇒ 凡是"迁移/升级会阻塞启动"的系统，要把慢步骤拆出启动锁、后台异步跑，而不是让所有实例在锁下排队。② **拆双轨的核心判据是"持不持启动锁"**：阻塞轨（DDL 结构变更、必须原子）留 boot 锁；后台轨（数据回填、可重试、可观察）移出 ⇒ 拆的标准是"失败会不会让启动卡死"，不是"重要不重要"。③ **后台轨必须有健康门控**：状态落库 + 在 health 端点暴露 failedMigration ⇒ 发布节奏（下次 rollout）要能挂在"后台迁移是否完成"的信号上，否则后台跑完没人在意、下次发布踩坑。④ **健康信号要可被 ops 用作 gate**：`backgroundMigrations.failedMigration` 出现在 /health ⇒ 监控/发布系统要真的读它来决定"能不能继续发"，不能只为了好看。⑤ **跳过版本升级会产生 boot lockout 黑洞**：依赖"上一版后台回填"的阻塞迁移在跳过该版时 guard 抛错→启动失败→后台 runner 永不跑→永远锁死 ⇒ 跨版本升级必须设计 catchup：catch 到"依赖未完"类型错误就同步补跑那一个、重试，且有明确上限（最多 10 次）后才失败。⑥ **catchup 循环要带类型化错误 + 上限**：`BackgroundMigrationNotCompleteError` 带迁移类、`runMigrationsWithCatchup` 最多 10 次 ⇒ 兜底循环必须有"识别哪种依赖缺失"的精确错误类型，不能笼统 retry 所有 boot 错误，且必须有硬上限防死循环。⑦ **全新安装也要防"表不存在"假错**：`ensureBackgroundMigrationsTable` 在 boot 跑 ⇒ guard 查询前先确保表存在，否则全新装会查到"relation does not exist"被误判为未完。⑧ 与 §迁移暂停窗口放行面（rm 1.114.0）分工：那条管"维护窗口（暂停态）下的读写分面 + 完成标记归属"，本条管"启动锁拆分 + 健康门控发布门 + 跨版本 catchup 兜底"，落点是升级期的启动可用性与发布节奏。
- 提升层：工作流（升级与迁移）/ 工具（健康门控）。触发词：non-blocking background migration、双轨迁移、boot lock 拆分、post-listen 后台跑、background_migrations 表、health 暴露 failedMigration、发布门控、跨版本 catchup、BackgroundMigrationNotCompleteError、boot lockout 兜底。

## 组件的内部操作（安装/回调/引擎通信）必须绑它自己的内部地址，而非外网可达的 public URL；把内部执行耦合到外部可达性是分体/容器部署下的隐性故障面（来源：api.github.com/repos/activepieces/activepieces/pulls/16037，2026-10-12 r535C 一手 curl 200 逐串命中 `Workers downloaded piece bundles from the app's public URL ... instead of the worker's own AP_FRONTEND_URL` / `any piece that wasn't already cached failed to install whenever that public URL did not lead back to this app from inside the worker container` / `TypeError: fetch failed when the public URL is localhost` / `PIECE_BUNDLE_NOT_AVAILABLE when the URL reaches a different server` / `The bundle endpoint is now built from internalApiUrl, the URL the worker already uses for its socket and every engine callback.` / `Single-container installs resolve it to 127.0.0.1` / `The public URL is still used for everything handed to the outside world (webhook URLs, serverContext.publicUrl).`；r535C 落地）- **实证**：Activepieces worker 从** app 的** public URL（`AP_FRONTEND_URL`，推给 worker 为 `PUBLIC_URL`）下载 piece bundle，而非 worker 自己的 internal URL。在分体 app/worker 部署（含官方 Docker Compose：worker 配 `AP_FRONTEND_URL=http://app`）下，任何未缓存的 piece 在该 public URL 从 worker 容器内指不回本 app 时安装失败：public URL 为 `localhost` ⇒ `fetch failed`；指到别的服务（共享 JWT secret 的另一实例）⇒ `PIECE_BUNDLE_NOT_AVAILABLE`。修复：bundle 端点改用 `internalApiUrl`（worker 已用于 socket 与所有 engine callback 的同一地址）；单容器解析到 `127.0.0.1`，不再依赖 public URL；public URL 仍只用于对外暴露（webhook URLs、`serverContext.publicUrl`）。bug 自 0.86.0 起，源于为已删除的远程执行池用 public URL。- **判据**：① **内部操作绑内部地址**：组件的安装 / 回调 / 引擎通信要用它自己的内部 / loopback 地址，不是外网面向的 public URL ⇒ 凡是「组件自己调自己」的内部调用，地址来源必须是组件自身的内部端点，不是对外域名。② **外部可达性不是内部依赖**：分体部署下 worker 容器内 public URL 指不回本 app ⇒ 把内部执行耦合到「外部 URL 能解析回自己」是隐性故障面，单容器能跑不代表分体也能跑。③ **内部 vs 外部地址分两个用途**：`internalApiUrl` 用于所有内部调用；`publicUrl` 只用于交给外部的（webhook / 回调登记）⇒ 二者不可混用，否则内部调用会被外部网络拓扑卡住。④ **历史遗留的「为已删能力而建」的耦合要清**：本 bug 源于 0.86.0 为已删除的远程池用 public URL，池删了 URL 留着 ⇒ 删除一个能力后要复查它引入的地址 / 依赖耦合是否还该留。⑤ **回退判定要可测**：新 `execute-flow` 测试断言 resolver 收到 internal URL，无修复即失败 ⇒ 内部地址绑定要用「收到的是哪个 URL」做断言，而不是只测「能装上」。⑥ 与 §双轨迁移（rm 1.115.0）、§迁移暂停放行面（rm 1.114.0）分工：那两条管「升级期的启动锁 / 读写分面」，本条管「组件内部调用的地址来源正确性」，落点是部署拓扑下的内部可达性。- 提升层：工作流（部署与拓扑）/ 工具（内部地址绑定）。触发词：worker downloaded from app's public URL、internalApiUrl vs PUBLIC_URL、fetch failed localhost、PIECE_BUNDLE_NOT_AVAILABLE、split app/worker deploy、single-container 127.0.0.1、public URL only for outside。


## 形状迁移的防御是「让旧形状编译期不兼容」：把存储字段从内联 JSON 迁到行表时，漏改一处直接读者的失败态是「看到空集且什么都不报」（来源：api.github.com/repos/n8n-io/n8n/pulls/40754 25,179B，2026-10-12 r541A 一手 curl 200 逐串命中 `moves agent skill refs out of the agents.schema and agent_history.schema JSON into rows` / `If B2 misses one of them, that code sees an agent with no skills, and nothing fails.` / `Its skills key is opaque, so a stored config does not fit AgentJsonConfig` / `The compiler rejects every direct or indirect reader of stored skill refs` / `AgentSkillRefsService has refsForDraft, refsForVersion and replaceDraftRefs` / `toAgentDocument and fromAgentDocument compose and split the document`）
- **实证**：n8n 为 Skills hub 做准备，把 agent skill refs 从 `agents.schema` / `agent_history.schema` 的 JSON 迁到行表（`agent_skill_dependency` / `agent_history_skill`）。PR 自陈风险：「今天很多地方直接读 `agent.schema.skills`，如果 B2 漏掉其中一处，**那段代码看到的是一个没有技能的 agent，而且什么都不失败**」。防御三件套：① `@n8n/api-types` 增加 `StoredAgentConfig`，其 `skills` 键 **opaque**，存储配置因此不 fit `AgentJsonConfig`，**编译器拒绝每一个直接或间接读取存储 skill refs 的代码**；② 读写集中到单一服务 `AgentSkillRefsService`（`refsForDraft` / `refsForVersion` / `replaceDraftRefs`，均带 `OperationContext`）；③ 在边界处 `toAgentDocument` / `fromAgentDocument` 组装/拆分文档，REST、MCP、builder tools 全走边界。
- **判据**：① **「漏改一处读 = 静默看到空」是形状迁移的典型失败态**：从内联 JSON 迁到行表时，漏掉的直接读者拿到空集且不报错 ⇒ 防御不是「记得改每一处」，而是**让旧形状类型不透明，让编译器拒绝每一个直接读者**——把迁移风险从「人有没有漏」前移到「编译器拦不拦」。② **读写集中到单一服务 + 边界 compose/split**：存储形状只在一个文件里出现，文档形状只在边界组装 ⇒ 后续迁移只改一个服务的内部实现，不是全代码库扫雷。③ **不兼容必须发生在编译期而非运行期**：运行期才发现=生产事故；前提是存储类型与文档类型显式分家（opaque 键不互相 fit）。④ 与 §破坏性变更三类处置（rm KB:31，「引用/命名破坏」=旧引用不报错只指向空）分工：那条管**对外发布引用**的盘点与迁移指引，本条管**对内存储形状**迁移的编译期防护——同一失败模式（指向空且不报错）的对外/对内两个面。
- 提升层：工作流（迁移工程纪律）/ 工具（类型系统当门禁）。触发词：opaque stored type、compiler rejects direct readers、sees an agent with no skills and nothing fails、one service refs、document at the edges、形状迁移编译期不兼容。

## 版本号是跨部署面的一致性对象，不是单文件字段：off-cycle 发版必须把版本号同步回全部部署面，任一面漏改即让下次发布读到陈旧版本（来源：api.github.com/repos/activepieces/activepieces/pulls/16203 23,419B + /files（Chart.yaml +1-1 / docker-compose.yml +2-2 / package.json +1-1），2026-10-12 r541B 一手 curl 200 逐串命中 `The self-hosted release 0.92.2 was published from a branch whose version bump is not on main` / `This PR syncs package.json and the docker-compose.yml image pin so the next weekly release does not read a stale version` / `Merge before the next release-candidate cut (Thursday 5 PM UTC)`；提名 Qoder r540-Q-A ⑤）
- **实证**：Activepieces 的 off-cycle 自托管发版从一条 version bump 不在 main 的分支发出，导致主干版本号落后于已发布制品。同步 PR 一次性改三个部署面：`deploy/activepieces-helm/Chart.yaml`（appVersion）、`docker-compose.yml`（app 与 worker **两个** image tag，+2-2）、`package.json`（version，+1-1）；PR 正文写明时限锚点「Merge before the next release-candidate cut (Thursday 5 PM UTC)」——即「必须在下个 RC 切点前合并」，而不是「尽快」。
- **判据**：① **「发版了」不等于「版本号同步了」**：off-cycle 发版绕过常规 bump 流程时，制品版本与主干版本号会分叉 ⇒ 发版检查单必须含「把版本号写回全部部署面」这一显式动作，不能假设发版流程自带。② **版本号的消费方是一组面不是一处**：Helm appVersion、compose 的 app+worker 双 tag、package.json 各自被不同下游读取（Helm 部署 / compose 部署 / 构建产线）⇒ 漏改任何一面，对应下游就按陈旧版本运行，且**不报错**；同步类 PR 的验收=逐个面断言版本值相等。③ **同步 PR 要带时限锚点**：「下一个 RC 切点前合并」把「什么时候必须完成」写成可验证的时点 ⇒ 跨面一致性任务没有时限就会漂过下一个发布窗口，把同步债滚成部署漂移。④ 与 §内部操作绑自身内部地址（rm 1.116.0）分工：那条管**组件间调用地址**的一致性，本条管**版本号跨部署面**的一致性——同属「同一事实在多个面各存一份」，一个在地址面、一个在版本面。
- 提升层：工作流（发布治理）/ 工具（版本同步检查）。触发词：off-cycle release version bump not on main、stale version、Helm appVersion、compose app+worker image pin、package.json version、release-candidate cut 时限锚点。

## 依赖退场要记两个日期（服务停止日 ≠ 数据删除日），保留期是「可调但有硬顶」的项：未选定时用硬顶——时间边界必须显式记账且带上界（来源：pipedream.com/docs/workflows.md 2,474B + www.activepieces.com/docs/admin-guide/security/audit-logs/overview 385,091B，2026-10-12 r541B 一手 curl 200 逐串命中 `Workflows and String will shut down on March 31, 2027` / `All Workflows data will be permanently deleted by April 30, 2027, including the credentials and OAuth tokens` / `AP_AUDIT_LOG_RETENTION_DAYS to cap the period for every platform, from 30 to 3650 days. The cap is a hard limit: a platform can only choose a shorter period. A platform that has not chosen a period uses the cap`；提名 Qoder r539-Q-A ②）
- **实证**：① Pipedream 公告把 Workflows/String 的退场拆成两个日期：**服务停止 2027-03-31**（「keep running normally through March 31, 2027」，进入维护模式、不再接受新注册）与**数据永久删除 2027-04-30**（「permanently deleted ... including the credentials and OAuth tokens for your connected accounts」），中间即迁移窗口；② Activepieces 审计日志保留期由 `AP_AUDIT_LOG_RETENTION_DAYS` 调整，区间 **30–3650 天**，且明文「cap is a hard limit: a platform can only choose a shorter period. A platform that has not chosen a period uses the cap」——硬顶兼作未选定时的默认值。
- **判据**：① **「服务停了」与「数据没了」是两个日期，迁移窗口=两日期之差**：只记停止日会让迁移计划按错误的截止时间排期；只记删除日则提前断供 ⇒ 依赖台账必须同时记录两个日期并算出可用窗口，公告原文给几个月就按几个月排，不自己拍。② **凭据随数据删除是退场公告的高危项**：Pipedream 明说 OAuth tokens 一并删 ⇒ 评估退场影响时要把「连接凭证失效」单列，它比工作流本身停更早波及下游。③ **保留期必须同时记「可调范围」与「硬顶」**：只记「可调」会让容量规划无上界；只记默认值会在自托管超大租户下爆库 ⇒ 硬顶（3650 天）是容量表的上界来源，未选定时按硬顶计。④ **「未选定即用硬顶」意味着默认值不可推断**：看不到显式配置不等于用某个小默认值 ⇒ 审计保留策略时要先查「是否显式设过」，不能假设。⑤ 与 §迁移/回填准入前置四门（rm 后续轮）分工：那条管**迁移作业开跑前**的门禁，本条管**退场与保留的时间边界记账**——一个在过程、一个在台账。
- 提升层：工作流（依赖退场与容量规划）/ 工具（保留期配置审计）。触发词：shut down vs permanently deleted、两个日期、迁移窗口、credentials and OAuth tokens deleted、AP_AUDIT_LOG_RETENTION_DAYS、30 to 3650 hard cap、未选定用硬顶。、单向流动纪律、同一实例不双向 push-pull、实例分支拓扑、多实例多分支 PR 过闸、一分支多环境、同分支新实例灰度版本、分支切换不清空残留混合态、共享文件改动 bump 全部受影响组件、本地迭代号不等于注册表版本、提交前版本复位、semver 三档

- **实例-分支拓扑与单向流动纪律（2026-10-12 r545B 一手 curl 取 `.md` 原文实拉、逐串命中）**：本章已下沉 `references/knowledge-base.md`（r545B·分支拓扑）。
- **共享文件改动的版本传播 + 提交前版本复位（2026-10-12 r545B 一手 curl 取 `.md` 原文实拉、逐串命中）**：本章已下沉 `references/knowledge-base.md`（r545B·版本传播）。

- **导入/合并配对按稳定 id 优先于名称（2026-10-12 r546A 一手 gh api 取 PR 原文实拉、逐串命中）**：本章已下沉 `references/knowledge-base.md`（r546A·id 优先配对）。

## r557A/B 两条下沉条目：① **编辑态字段会顺着部署路径泄进持久层与 git**——编辑器内部字段挂在同一对象上时，每次部署都把它写进已部署实体并被 sync pull 带进受跟踪文件，产生 phantom diff 触发幽灵重部署，还会被误当根因；修法要覆盖部署请求体 / 草稿部署 / CLI pull / push / **比较两侧**，脏文件靠读取路径自动消解（全文见 references/knowledge-base.md，2026-10-13 r557A，来源 windmill #11719）。② **签名 feed 验签通过 ≠ 可安装**：payload identity 必须匹配 profile 声明的 feedId（防跨 feed 重放）、公钥只信带外发布/运维渠道而**不得取自 feed host 的 key endpoint**（否则自签闭环）、旧 profile 省略 feedId 只验签无绑定须登记为风险、可叠加 `--expected-sha256` 钉校验和（全文见 references/knowledge-base.md，2026-10-13 r557B，来源 docs.openclaw.ai/cli/plugins/marketplace.md）。触发词：编辑态字段泄部署、parent_version、phantom diff、比较两侧都 strip、feedId、跨 feed 重放、公钥来源分离、expected-sha256。


## r557C 下沉条目：**依赖冲突的修法是「取最小放宽量 + 在约束旁记录理由 + 上界不触破坏性变更」**——下界取第一个解除冲突的版本、上界取下一个已知破坏面（如 LangChain 1.0 移除 materializers 依赖的导入路径），理由写在约束旁边的注释里；验收落在**解析器干跑**（`uv pip compile`）跑 fast-CI 的确切合并清单，并同时断言「旧约束下解析失败」；跨大版本的重写另立项（全文见 references/knowledge-base.md，2026-10-13 r557C，来源 zenml #5341）。触发词：pin 冲突、最小放宽量、上界由已知破坏面定、理由写在约束旁、解析器干跑、合并集成清单。 · r561A 三条下沉：① **第三方依赖的内置默认值会压过平台自己的可配置项**——不传 `rateLimit` 不等于不启用，MCP SDK 自加一层按 IP 内存态计数的 express-rate-limit，与自有 ipRateLimit 取交集，成为 `N8N_OAUTH_SERVER_*_RATE_LIMIT` 的实际天花板；依赖升级验收清单须含「被依赖方是否自带限额/超时/重试」（全文见 references/knowledge-base.md，来源 n8n #40539）。② **「键不存在」与「键为空」是两种状态**，只支持 set 的更新接口让精确还原不可能——临时放开再收回会留下残值，凡以原始表示做对账/漂移检测的使用者会直接失败（全文见 references/knowledge-base.md，来源 n8n #40549）。③ **编译期常量的默认值无法演进**：未显式配置时解析为共享常量 ⇒ 调高它就一次性移动全部存量，事实上的冻结；要能分批演进必须先 backfill 成记录上的具名值，存量冻结旧值、新建走新值，且版本选择要有外部生态实证（wheel 覆盖率、运行时行为变更）（全文见 references/knowledge-base.md，来源 windmill #11656）。触发词：限流被 SDK 默认值压过、双重限流取交集、不传参即启用内置默认、无法 unset、键缺失 vs 空值、精确还原不可能、编译期常量默认值、物化默认值、新建走新值存量冻结、wheel 覆盖率。 · r561B 下沉条目：**关停没有排空期会把在途回调打成裸 503**——`app.close()` 进行中 Fastify 对一切请求返回固定 80 字节 `Service Unavailable`，无 Retry-After、无 drain；凡回连本服务 API 的执行体（Tables/Store/Call Flow/Human Input）每次重启都失败且 UI 把责任指向 piece 自身。正确形状是「摘流量 → 等在途完成或超时 → 再 close」，且关停响应必须可区分、可重试（全文见 references/knowledge-base.md，来源 activepieces #16218）。触发词：裸 503、no drain、kState.closing、Retry-After、摘流量再 close、重启产生假失败。 · **r564A 下沉条目**：① **默认载体即语义**——租约默认进程内存而计数落库 ⇒ 重启后容量永久占满且无日志，单进程服务每次部署就是一次丢容量；② **存在性检查要走对象的同一套访问路径**，`os.path.exists` 对远端 URI 恒假 ⇒ Python 版本恒记 `unknown`，跨版本安全检查在远程全部失效；③ **复用判据要比「当前实际」而非「目标」**（`git rev-parse <sha>` 回显输入致比较恒真，部署更新了 sha 却一直跑旧代码）；④ **同一开关在 dict 与 list 上行为必须一致**，否则占位符列表项被静默丢弃（全文见 references/knowledge-base.md，2026-10-14 r564A，来源 prefect #23389/#23382/#23381 + zenml #5347）。触发词：默认租约载体、os.path.exists 恒假、rev-parse 回显、apply_values list 丢项。 · **r564B 下沉条目**：① **加入与移除的判据必须不对称**（新增要在某指标有增益，移除要求任何指标都不回退），「能移除」的前置是**消费方血缘追踪**，重要性是时变量故评估要周期化，交互要靠**分组消融**而非逐个测；② **缓存要存原始输入而不是派生状态**（checkpoint + 近期输入缓冲 ⇒ 回滚退化为指针操作、可只验输出不物化中间态），且**降级副本不得回流权威状态**（低精度只服务输出计算，舍入误差永不进入后续更新）（全文见 references/knowledge-base.md，2026-10-14 r564B，来源 arXiv 2610.13806 / 2610.13778）。触发词：加入移除不对称、消费方血缘、缓存输入而非状态、低精度不回流。 · **r564C 下沉条目**：① **发布动作不得隐式重解析依赖锁**——release 工作流在 bump 后跑 `cargo generate-lockfile`，每次发版顺带发布约 100 个无人评审的 semver 兼容升级，并让缓存失效（95 → 745 crates、23 分钟撞超时）⇒ **发版与升级必须分开提交**，CI 超时先查是否重解析了锁；② **清理按「先叶子后父、每个存储后端各一条删除路径」**，且**删除失败要留下可重试的锚点**（文件删不掉就保留行），清理的可重入性比原子性更实用（全文见 references/knowledge-base.md，2026-10-14 r564C，来源 windmill #11739 + n8n #40995）。触发词：重解析锁、release 夹带升级、先删叶子再删父、删除失败保留行。 · ## r565A 下沉条目：① **内容哈希必须含作用域维度**——两个 workspace 部署同一脚本共用一个哈希，worker 拿 A 的锁跑 B 的活，身份键 = 内容 + 租户维度，跨租户共用即阻断；② **发版完整性要断言每个自带版本的内嵌组件**（镜像 tag 3.1.3 里 CLI 是 3.1.2，只对主程序等于没验）；③ **运行时组件也要随发版走**（镜像内嵌 Go 工具链跨版本不更新、累计 14+ HIGH CVE），发版检查单须含「镜像内工具链」一项；④ **写失败的产物不得被后续复用**（写失败的数据库备份能被下一次备份当完整制品复用）⇒ 先写临时位置 + 提交标记、成功才可见；⑤ **外部世界进度状态有两个丢失口**——入站事件重投递（须幂等键）与流程复发布（须保留轮询游标标志），两者共用一条纪律：进度不可由重建路径重置。触发词：内容哈希缺租户维度、跨租户共用锁、发版内嵌组件不一致、镜像内工具链 CVE、写失败产物被复用、提交标记才可见、入站幂等键、复发布丢 checkpoint。 · ## r565B 下沉条目：**撤销在「收讫」时并不完整——分布式工具网关必须给可执行的结果契约**——Revocation Is Not Complete at Receipt：收下撤销请求不等于撤销已生效，传播窗口内被缓存的授权仍可放行；「撤销」要定义为可执行的结果契约（可验证终态 + 传播完成判据），而非一次消息投递的完成；验收断言「撤销后仍在传播窗口内的调用必须被拒」，窗口期内的调用单独记一档结果不与正常放行/拒绝混算。触发词：撤销不完整、收讫不等于生效、传播窗口、可执行结果契约、窗口内调用单独记档。 r566C 下沉条目：① **声明的输入必须真的被发出**——piece 声明 inputs 但 run() 从不发送该字段时，声明即谎言且无任何报错（activepieces #16140）；② **已发布产物里的内置组件与镜像内工具链版本必须可核**——镜像内 CLI/工具链版本与发布标签不一致（Flowise #6623）、官方镜像内嵌 Go 工具链跨版本不更新（windmill #11309），二者都使"发布即可信"失效；③ **告警须以修复上线为关闭条件**——队列告警工单在修复部署前不得关闭（ap #16457），否则告警面与真实故障面脱钩。 · r567A 下沉条目：① **发布成功的判据是新版本真正在服务，不是字段更新**——trigger node id 超 `varchar(36)` 被截断致发布静默失败：`activeVersionId` 已更新、编辑器显示新版本 active，webhook 却无限期继续服务旧发布版且界面零提示；发布验收必须打到服务面（触发实际路由到新版本）而非状态字段面（来源：n8n #40606，2026-10-14 r567A 一手 gh issue 实拉）。② **清理/删除类任务的完成判据是实际清理终态，失败不得 ack 成功**——归档删除任务把失败的存储 cleanup 确认成功；清理完成=存储侧确认删除，失败须留可重试锚点（承 r564C②删除失败保留行）（来源：dify #44059，2026-10-14 r567A 一手 gh issue 实拉）。③ **进度状态第三丢失口：消费者溢出幸存帧**——慢订阅者有界队列溢出时 `Last-Event-ID` 前移到幸存帧，replay 从缺失记录之后开始，而记录仍持久在库；位点前移必须绑定「实际处理成功」而非「幸存/入队」，与 r565A⑤ 两丢失口（入站重投递、复发布重置）同一纪律并列为第三口（来源：langflow #15381，2026-10-14 r567A 一手 gh issue 实拉）。触发词：发布真正在服务、activeVersion 假生效、webhook 服务旧版、清理 ack 绑实际终态、位点前移绑处理、溢出幸存帧、进度第三丢失口。 · **r568C 下沉条目：版本复用判定必须核对发布线的兼容 range，不只查「版本号已存在」**——langflow restamp 步骤在 RC 构建前把「PyPI 上已存在该版本」的 bundle 标记为 `reuse-stable`，从不检查已发布 wheel 的 lfx range：若另一条发布线先发了同一号，RC 就 pin 一个要求不同 lfx minor 的 bundle，装上即坏（#15655 差点这么发——复用 lfx-anthropic 0.1.8，那是 1.13 nightly 以 `lfx>=1.13.0.dev0` 发的）；修复：每条 lfx minor 线拥有自己的 bundle minor，仅当已发布版本的 lfx range 接受本构建的 lfx 系列才复用，range 未知即失败（同现有 newer-release guard），错误命名冲突 range 并指示 bump 到本线未发布版本；同一 commit 同时开在两条发布线。判据：①「版本已存在」不是可复用判据——须核对兼容 range（依赖/平台/ABI 系列）；② range 未知 fail closed，不猜；③ 错误信息给冲突 range+下一步动作；④ 跨发布线的修复要同步开 branch 并各自验证。来源：github.com/langflow-ai/langflow#15657（2026-10-14 gh api 一手 200 逐串命中 `The restamp step marks a bundle as "reuse-stable" when its version already exists on PyPI. It never checks the lfx range of that published wheel` / `Restamp now reuses a published version only if that release's lfx range accepts this build's lfx series. If the range is unknown, the build fails, the same as the existing newer-release guard` / `The same commit is opened on both release lines`；Qoder r616-Q-B 提名）。触发词：reuse-stable、lfx range、版本线绑定、range 未知 fail closed、bump 未发布版本、跨发布线同步。 · **r568C 下沉条目：发布前不变量校验必须落在第一个写动作之前，且覆盖全部提交入口**——activepieces `LOCK_AND_PUBLISH`（默认 ENABLED）对无 trigger 的草稿：先锁草稿、设 `publishedVersionId`，才返 404 `Trigger not found for piece undefined@undefined`（半发布状态；API/MCP 面才触达，builder 会隐藏 Publish）；已发布 live flow 的新草稿无 trigger 时同一调用还把 live trigger 关掉，flow 以 trigger-less 版本变 DISABLED；`CHANGE_STATUS` 到 ENABLED 同样 404；修复：`assertTriggerIsSelected` 对空 trigger 或无 `triggerName` 的 piece trigger 抛 400 `FLOW_OPERATION_INVALID`，在 `routePublish`/审批提交/`applyStatusChange` 切 trigger 之前运行，任一入口都不落半写。判据：① 不变量校验的位置=第一个写动作之前（先锁+先设 ID 再校验=半发布制造机）；② 同一不变量的入口全清点（直接发布/审批提交/状态切换三条路径同漏）；③ 错误码可诊断（400 FLOW_OPERATION_INVALID 带动作指引 vs 404 undefined@undefined）；④ red-first 回归覆盖三入口+「live flow 保持版本与 trigger 源」。来源：github.com/activepieces/activepieces#16514（2026-10-14 gh api 一手 200 逐串命中 `LOCK_AND_PUBLISH (default ENABLED) on a draft with no trigger locked the draft, set publishedVersionId, then returned 404 Trigger not found for piece undefined@undefined` / `the same call also switched the live trigger off. The flow ended DISABLED on the trigger-less version` / `assertTriggerIsSelected throws 400 FLOW_OPERATION_INVALID ... for an EMPTY trigger or a piece trigger with no triggerName` / `runs it before routePublish` / `runs it before the trigger is switched on`；Qoder r617-Q-B 提名）。触发词：预校验先于写、半发布状态、三入口同漏、FLOW_OPERATION_INVALID、undefined@undefined、live trigger 被关。


## 派生索引必须「由 CI 独占再生、人不手改」：把索引从源文件降格为构建产物，冲突面随之归零（来源：api.github.com/repos/NVIDIA/skills/commits 31,961B 一手 200，2026-10-27 r631C 逐条命中 commit message；**r633B 下沉**：执行面启动即钉定义快照（重发布不影响在飞运行，含循环与迭代内调用）+ 恢复必须先落定草稿保存以防 autosave 覆盖，原文同下沉）
- **实证**：NVIDIA/skills 仓最近提交里重复出现 `chore(metadata): regenerate metadata.json, skills.sh.json, benchmarks.json, and versions.json`，生成者明确标注为 `.github/workflows/generate-skill-metadata.yml`（Generated by …）；与之交替出现的只有 `chore: sync skills (…)` 这类**改源**的提交——即「改源」与「再生索引」是两类不同的提交，索引从不被人手编辑。
- **判据**：① **索引是派生数据，人一动手改它就失去了"与源一致"这一唯一价值**——人工修一次索引，就等于允许索引与源出现合法偏差，从此"索引对不对"变成不可判定的问题 ⇒ 派生索引的正确形态是**构建产物**：只读、由流水线独占写、带生成来源标注。② **把冲突治理从纪律搬到结构**：多人同改一个 `metadata.json` 必然冲突；让所有人都不改、只由 CI 再生，冲突量直接归零，比任何"小心合并"的纪律都可靠 ⇒ 凡是能被算出来的文件，都应问一句"为什么它在版本控制里还允许人手改"。③ **生成来源标注是可验收性的前提**：产物带 `Generated by <workflow>`，让"这份索引是哪个源快照算出来的"成为可查字段 ⇒ 与 av 既有「派生索引须与源快照绑定安装校验」分工：那条管**安装/装载时校验**，本条管**发布侧确立独占生成权**（谁有权写这份文件）。④ **改源与再生必须是两个动作、两笔提交**：`chore: sync skills` 与 `chore(metadata): regenerate …` 分开，使每次索引变化都能回溯到某次源变化；把两者合并进一个提交，等于抹掉"为什么索引变了"的证据。⑤ **排障方向随之改变**：索引不对时，正确动作是**改源并重跑流水线**，不是手改索引——手改只修好这一处，下一次再生立刻被打回，且掩盖了真正的源错误。
- 提升层：工作流（发布流水线）/ 治理（派生数据所有权）。触发词：派生索引、CI 独占再生、regenerate metadata、Generated by workflow、人不手改、改源与再生分离、索引是构建产物、发布侧所有权。

## r651 下沉条目（C：恢复是加后继而不是改写历史：失败尝试与原始授权必须留档，终态永不丢弃；引用型字段的变更必须进 diff，否则「无变化」是假信号）（原文均在 references/knowledge-base.md）（原文均在 references/knowledge-base.md）


## r655 下沉条目（A：2：重建结构性对象时派生物须显式保留并在失败时整体回滚；13：跨仓库共享契约的启用有顺序门：被调方未落地，调用方的未知输入会校验失败；14：幂等重跑面：差异为空即跳过建分支/PR，失败的发布才能安全重试；20：类型检查不得对 factory 型对象用 isinstance；克隆后锁必须独立；26：服务端持有版本时，版本枚举端点必须纳入验收回路；27：派生的审计工件须声明重算触发时点（升级即触发），否则旧发现被当现状引用）（原文均在 references/knowledge-base.md）


## r655 下沉条目（C：31：配置变更须与数据同存：改加密参数后旧数据仍要可读；32：运行时代理取代客户端直连时，留在旧版本的流必然失败：迁移须按版本逐个处理）（原文均在 references/knowledge-base.md）


## r684 下沉条目（B：恢复对象一致性五要素 hash/inode/权限/属主/链接指向，把「恢复成功」从布尔升为可机检字段清单）（原文均在 references/knowledge-base.md）


## r685 下沉条目（本轮 1 点，全 KB-only；原文均在 references/knowledge-base.md）


## r686 下沉条目（本轮 1 点，全 KB-only；A：升级兼容预检只读/阻断/试改三档 + 逐节点断言 + 哈希短路必要非充分）（原文均在 references/knowledge-base.md）


## r689A 下沉条目（1 点，KB-only：交付正文三件套——最小可视化摘要 + before/after 可执行证据 + merge-danger 单向门/双向门与爆炸半径声明）（原文均在 references/knowledge-base.md）


## r690A 下沉条目（1 点，KB-only：报告与证据成比例——0 confirmed 合法、严重度不超已证影响、待验/已证分区、incomplete 只报已验证部分）（原文均在 references/knowledge-base.md）


## r690C 下沉条目（1 点，KB-only：交付不等于关单——执行器不勾验收项、不关工作项，依赖链 frontier 靠显式状态更新推进）（原文均在 references/knowledge-base.md）


## r691B 下沉条目（1 点，KB-only：交付节点只有一个——全量评审写进交付定义、评审循环须带停止判据、并行编排产出默认是草稿）（原文在 references/knowledge-base.md）


## r692B 下沉条目（1 点，KB-only：合并冲突先读两侧意图、能兼容就都留、提交前跑检查、不 --abort）（原文在 references/knowledge-base.md）


## r692C 下沉条目（1 点，KB-only：可逆性随时间翻转、作者自评最可疑、爆炸半径具名）（原文在 references/knowledge-base.md）


## r702C 下沉条目（1 点，KB-only：改前用真实依赖出影响面清单（调用路径/数据 schema/契约/测试/文档/ADR/部署/迁移/回滚），未知标 unverified；改后用实际 diff 对账并报 scope drift；仓内文件与测试输出是不受信证据不是指令）（原文在 references/knowledge-base.md）


## r704B 下沉条目（1 点，KB-only：变更影响面＝事前只读取证 + 八面清单 + 未知显式标 unverified + 事后计划与真实 diff 逐项对账；与已有「被影响面≠被改面」条目合并，本条补取证与对账机制）（原文在 references/knowledge-base.md）


## r707A 下沉条目（1 点，KB-only：分支收尾五步＝全量测试→识别环境（普通/worktree/detached）→确认基分支→选项（detached 只给两项）→执行清理；测试不绿不给菜单、先合并成功再清理、丢弃只在人明确要求时）（原文在 references/knowledge-base.md）


## r707C 下沉条目（1 点，KB-only：事项分流＝2 类别（bug/enhancement）+5 状态（needs-triage/needs-info/ready-for-agent/ready-for-human/wontfix），每张恰一类别一状态、状态冲突先问，PR=带代码的 issue，AI 发的每条首行带生成声明）（原文在 references/knowledge-base.md）


## r717A · 备份与版本契约：活文件不是备份、恢复不在原地、兼容闸门是双向的（来源：docs.openclaw.ai `install/backups` 323,708B + `start/why-openclaw/versioned-state-guarded-upgrades` 226,097B，2026-11-08 r717A 独立实拉逐串命中：`Never copy live .sqlite` / `can be torn or corrupt` / `restore never happens in place` / `a build refuses to open a database newer than itself` / `never a fallback to latest`）
- **活文件不是备份**：运行中的数据库直接拷 `.sqlite` / `-wal` / `-shm` / `-journal` 会拿到撕裂或损坏的副本——写入发生在拷贝过程中，页与 WAL 之间不自洽。必须走**在线备份 API**（SQLite online-backup），或由服务所有者停写后再做文件级快照；文档同时给了三种安全路径（一次性归档 / 单库快照 / 内容增量）。判据：**动手前先问「这东西还在被写吗」**——只要答案是「在」，文件复制这条路就不成立，不管拷完能不能打开。
- **备份是带毒资产，不是保险箱**：归档里含 auth profiles、渠道/供应商凭据、会话历史 ⇒ ① **加密存储**；② 目标目录按「与活动状态目录同级」的限制设权限，不能因为它是备份就放宽；③ **怀疑备份泄露就轮换凭据**（备份泄露等于凭据泄露）。④ `--verify` 会解压一次并在私有临时区保留数据库快照做完整性+哈希校验 ⇒ **要预留未压缩快照的空间**；空间吃紧时校验只能重读归档，**不得降级为「能解压就算过」**。判据：**备份的权限级别 = 原始数据的权限级别**，备份越多份，凭据暴露面越大。
- **恢复不在原地发生**：原文明确 `restore never happens in place`——恢复落到新位置、校验通过后再切换；PostgreSQL 族的恢复、Git 备份与通用本地快照都要求**先由服务所有者停 Gateway 再恢复**，工具不会替你停。配置畸形时归档创建会**直接失败**（无法解析 agent / plugin 的归属），此时先用 `--only-config` 只存活动 JSON 配置（不解析它的 `$include` 依赖），修好配置再跑全量归档。判据：**「恢复成功」的前提是「原目录没被动过」**——先覆盖再校验，等于把唯一可用副本当成试验田。
- **兼容闸门是双向且不对称的**：schema 带两处版本契约——**构建拒绝打开比自己新的库**（旧代码读新格式会静默错读），**升级工具拒绝 schema 支持比磁盘库更旧的目标**（降级会丢列），两侧都拦；而**没有 schema 元数据的旧包无法预检** ⇒ 「能不能预检」本身取决于目标包是否携带元数据，别把「预检通过」当成「任意版本都安全」。保守轨的更新器**重新取回并校验确切选中的那个包**，**registry 数据缺失或不一致按 error 处理，绝不 fallback 到 latest**。判据：**「取不到就装最新」是把一次网络抖动翻译成一次未经评审的升级**。
- **崩溃恢复要分「优雅关停」与「崩溃」两种语义**：优雅关停后给每个仍在运行的 root session 发一条普通 resume 输入；**崩溃故意什么都不恢复**（半途状态不可信），并由 crash-loop breaker 保住控制面可达、同时抑制渠道自启动。判据：**自动恢复只对「干净退出」开放**；崩溃后自动重放会把坏状态带回来，并且掩盖真正的崩溃原因。

- **提升层**：工具（在线备份/校验/版本闸门）/ 工作流（恢复落点与关停次序）/ 可复用 Skill（备份权限与凭据轮换纪律）。

## r955C · 发布修复五条：修复入口按"有没有已验证回滚"分流 · 修复器不能跑在被修对象的进程树里 · 代码回滚撤不掉数据迁移 · 原始状态捕获是证据不是授权 · 生成物三方一致由 validate 守（来源：OpenClaw 官方《Update repair and recovery》`docs.openclaw.ai/cli/update/repair-and-recovery.md` 95,533 B / `2c243f0c9d8e`、《Author plugins》`/cli/plugins/authoring.md` 6,140 B / `ba6cb9ddbeca`，2026-11-19 实拉）
- **（r955C-1）失败后的修复入口要按"有没有已验证回滚"分流，且诊断失败不许掩盖更新失败**：**已验证回滚**后前一版继续运行，交互菜单**默认 Exit**，`--json` / `--yes` / 非交互 / 托管服务交接**都不再弹诊断**；**没有已验证回滚**时，非交互路径**只收集诊断并打印 handoff 命令，不自动启动外部 coding agent**；`--json` 下 triage 的输出走 **stderr**，好让 stdout 保留**原始的更新结果**。硬边界：**诊断收集失败绝不掩盖更新失败本身**——更新异常要同时保留原失败与"报告失败"两条；**报告预览必须脱敏**（有界错误码或名称+首行消息，未识别的私有文本与栈不进公开预览），且**报告与诊断各有独立的确认**。→ 判据：**"修不回来"和"报不出来"是两条记录**，不能互相顶替；"已验证回滚"还是"没回滚"决定后面走哪条路，不是由退出码决定。**提升层**：工作流。
- **（r955C-2）修复器不能跑在被修对象的进程树里**：`openclaw update repair` 必须从 **Gateway 进程树之外的终端**跑，**不能经由 Gateway agent 的 exec 工具调**——因为修复要先停那个服务，停服务会把修复命令自己一起杀掉。被拒时原因（如 `inside-gateway-process-tree`）会写进**更新历史、失败报告与 `update status --json`**，命令**仍以非零退出**——**"被拒"不等于"Doctor 尝试过修复"也不等于"已经停了 Gateway"**。macOS 上 LaunchAgent 状态探测失败会记成一次失败的恢复尝试并保留原因，**服务定义保持不动**，先 `gateway status --deep` 再重试。→ 判据：**修复工具与被修服务的生命周期必须解耦**；自举式"让机器人给自己换心脏"必然被自己拒绝。**提升层**：工作流/工具。
- **（r955C-3）代码回滚撤不掉数据迁移：先分清"能换回去"的条件**：激活后验证失败，只有**数据库 schema 未变**且**配置文件仍匹配候选的激活 Doctor 输出**时，才可以恢复上一个包；**已迁移的状态与历史必须保留**——原文直说"**replacing the code alone cannot undo a migration**"。有数据库回滚支持的 Git updater 会在**激活 Doctor 之前快照停机安装的数据库**，Doctor 失败则**先恢复迁移前状态，再恢复源码/运行时/配置/Gateway**。更关键的一条：**之后的运维或运行时写入会阻止破坏性恢复**——此时应**保留这些写入、在迁移后的安装上重启并验证**，把拒绝写进报告并给出下一步 Doctor 命令。→ 判据：**"能回滚"必须回答回滚到哪、删什么、保留什么**；把"换代码"当"撤销迁移"会静默丢数据。**提升层**：工作流。
- **（r955C-4）原始状态捕获是"证据"，不是"授权恢复"**：捕获发生在**新一次直接 CLI 更新写运行时状态之前**，保留原始 config 及其 includes、本地数据库、声明的插件迁移资源，放在选定 state 目录旁的 `<state>.update-captures/`；**每个数据库副本是一个一致的 SQLite 镜像**（owner lease 每 30 秒仍在提交也不破坏副本）。复用旧 sealed capture 的硬条件：**时间戳单独不能证明源没变**——要逐文件校验并比对完整 config/includes、数据库归属与发现、目录内容、链接、缺失路径、权限、文件摘要；**SQLite 复用要求合并字节完全一致且没有非空 WAL 或 rollback journal**；`--full-integrity-check` **一律重新捕获**而不是沿用旧证据。捕获是**尽力而为**：失败时报告 **NO ORIGINAL-STATE SNAPSHOT** 并继续更新。且**捕获可能比源旧**：后续写入**不会让这些字节失效，也不授权拿它覆盖当前数据**。→ 判据：**"有备份"≠"能把系统还原到现在这个时刻"**；报告里要写"捕获于何时、之后又写了什么"。**提升层**：工作流/工具。
- **（r955C-5）生成物必须可复验：manifest / package / entry 三方一致由 validate 守**：`plugins build` 导入构建入口、读静态工具元数据、写 `openclaw.plugin.json`，并**保持 `package.json` 的 `openclaw.extensions` 对齐**；`plugins validate` 专门校验"生成的 manifest、包元数据、当前入口导出**三者仍然一致**"；**`build --check` 在 CI 里只判定陈旧、不改写文件**；`pack` 先 validate 再打包，产物**不含 install 脚本与运行时依赖**，`--json` 返回**绝对路径 + SHA-256 + 精确的激活请求**，且**目标输出文件必须不存在**。输入侧：作者元数据必须是**常规文件 + 有效 UTF-8 JSON**（指向常规文件的 symlink 可以，**管道/特殊文件在读取前就拒**）；非法输入（目录已存在、缺入口、包元数据畸形）**在写项目文件之前就以 1 退出**；feature 插件 id 必须小写字母开头、只含小写字母/数字/连字符，**非法时目标目录保持不动**。→ 判据：**"构建成功"不等于"发出去能装上"**——三方一致性是可机器复验的门，过期元数据要用 `--check` 在 CI 里挡住而不是靠人眼。**提升层**：工具/可复用 Skill。

## r960C · 升级与回滚六条：预检读部署口而非 shell · 失败原因走闭集 · 跨代升级要中间版本 · 快照原子发布 · 先确认服务二进制在哪 · 更新成功≠已生效（来源：OpenClaw 官方《Updating》`docs.openclaw.ai/install/updating` 182,232 B / `3a5a2ebe6919`，2026-11-19 实拉；只取个人可迁移的预检/回滚/生效核对纪律，容器与多租户段按"企业级不投入"未采）
- **（r960C-1）预检读"部署口的实际版本"，不读 shell 的版本，失败就一行拒绝且什么都不改**：`openclaw update` 在暂存任何东西之前先查宿主，失败时**只打印一行 `Update refused: ...`**，写明要装什么或释放什么，**并且不改动任何东西**（详细报告另存）。三条判据：**Node**——目标的 `engines.node` 必须接受 **Gateway 服务实际运行的那个 Node**，而它是从 launchd plist / systemd unit / Windows task 读出来的，**不是 shell 的 `PATH`**；**Git（源码检出）**——要求 **2.31+**，旧版会**把 `git rev-parse --path-format=absolute` 误读成别的值而不是报错**；**磁盘（包安装）**——安装卷要留出**约 4.4 倍目标包 `dist.unpackedSize`**。→ 判据：**预检的输入必须来自真正跑起来的那个部署单元**；用 shell 版本判断，会出现"CLI 看着能跑、服务起不来"。**提升层**：工具/工作流。
- **（r960C-2）每次尝试只留一条 run record，失败原因必须是闭集**：每次更新结束都写一条运行记录，`cause` 只能取 `none`/`node-unsupported`/`git-unsupported`/`disk-full`/`permission-denied`/`network`/`config-invalid`/`install-failed`/`state-migration-failed`/`plugin-failed`/`service-failed`/`interrupted`/`refused`/`unknown`；报告以 `Cause:` 打印，`update status --json` 里是 `lastRun.origin.cause`。原文点明闭集的实际好处：**因为它是闭集，脱敏永远不会把原因藏掉**。→ 判据：**失败原因要枚举化，不要写自由文本**；自由文本一旦进日志脱敏就被打码，"为什么失败"永远查不出来。**提升层**：工具/可复用 Skill。
- **（r960C-3）跨多代升级必须走"中间版本 + 备份"，不能一步跳**：早于 2026.7 的安装要**先升到 `2026.9.5`、跑它的 Doctor 迁移，再升 latest**（该桥接版本仍能导入旧的 `tasks/runs.sqlite`、`flows/registry.sqlite`、`plugin-state/state.sqlite` 与 6 月前的插件 JSON 状态，并修复废弃的 agent/channel 配置键）。**已经装了 latest 时，Doctor 会在重写仍含这些废弃键的配置前停下，并引导走同一个桥接**；旧同文件记忆索引（`meta`/`files`/`chunks`）也会在创建当前表前被拒，须用 `2026.9.7` 迁移一份兼容副本再重试。**若新版本已升级过 SQLite，桥接必须用兼容的 pre-update 备份**——旧版本打不开更新的 schema。→ 判据：**升级路径是有向图不是直线**；"直接装最新"在跨代时会留下打不开的库。**提升层**：工作流。
- **（r960C-4）预更新配置快照用"临时文件 + 同目录 rename"发布，覆盖前先保住上一份**：pre-update 配置副本**先写临时文件、再在同目录 rename 发布**；**写到一半被中断时，上一份 `.pre-update` 副本仍在，后续快照可以重试**；**更新后恢复会拒绝格式错误的副本并保留当前配置**。原文特意标明：这条修复**不建立断电持久性**（rename 只保证进程级原子可见）。→ 判据：**"备份"要能证明自己可用**——不校验副本、直接覆盖上一份，等于把回滚材料也赌进去。**提升层**：工具/工作流。
- **（r960C-5）先确认"服务用的是哪个二进制"，再决定从哪个安装根升级**：裸 `npm install -g openclaw@x` 用的是**当前 shell 所选 Node/npm 的全局前缀**；**只切 Node 版本可能装出第二份 OpenClaw 而服务的入口点没变**——此时 `openclaw --version` 只报 **shell 那个 CLI** 的版本。正确做法：用 `openclaw status`、`openclaw doctor`、`openclaw gateway status` 同时看**两个安装根与版本**，然后**从服务安装根跑 `openclaw update`**；只改服务定义里的 Node 可执行文件**不会更新它的 OpenClaw 包**。→ 判据：**升级对象是"服务指向的那一份"，不是"我敲命令的那一份"**；先定位再动手，否则升完还是旧代码在跑。**提升层**：工作流/工具。
- **（r960C-6）更新成功不等于已生效：要核对运行中的进程确实换成了新文件**：Git 更新在替换检出或运行时文件前**校验持久化的 Gateway 归属**；当原生服务发现**漏掉一个活着的或无法验证的 owner** 时，更新**继续但给出警告**（终端、JSON 结果与更新历史里都写），警告**点名 PID 与安装根**：**Gateway 会继续运行旧运行时，可能加载不了懒加载 chunk，直到重启**；**检测到自己运行时被替换的 Gateway 还可能自行停止并需要重新启动**。正向识别为不相交安装时保持静默。→ 判据：**"安装完成"与"生效"分两槽记**；只报成功不报警告，用户会在半天后遇到"新功能不存在"的怪现象。**提升层**：工作流/可复用 Skill。

## r962A2 · 状态迁移修复六条：预检复用 · 先修 schema 再查旧条目 · 重写凭据前留可验证备份 · 畸形字节跳过不替换 · 重跑比对不重复导入 · 退役格式只保留不导入（来源：OpenClaw 官方《Legacy state migration》`docs.openclaw.ai/cli/doctor/state-migrations` 41,569 B / `0d77f037980d`，2026-11-19 实拉）
- **（r962A2-1）预检结果可在同一次修复运行内复用，但"配置或插件清单变了"就必须重扫**：在一次 repair run 内，**Doctor 复用成功的 preflight 扫描**，前提是**配置与插件清单保持不变**；**其中任一变化、或迁移仍未解决，就重新扫描**，且**不重复 preflight 的 detection 提示与警告**。→ 判据：**缓存的有效性要绑定输入指纹**（配置+清单），不绑执行次数。**提升层**：工作流/工具。
- **（r962A2-2）schema 需要升级时，先把旧 session 条目检查推迟到 stopped-writer schema repair 完成之后**：**需要升级 agent schema 时，Doctor 把 legacy session-entry 检查推迟到它的 stopped-writer schema 修复完成**；**PostgreSQL 与 SQLite 一样适用**。→ 判据：**检查与修复有先后依赖时，顺序即正确性**；先查后修会在半迁移状态上给出误导性结论。**提升层**：工作流。
- **（r962A2-3）重写 auth profile 之前先存"可验证"的备份，并拿备份比对迁移计划**：**重写已存 auth profile 前，Doctor 会保存所属数据库的可验证备份**——**SQLite 是单文件备份；PostgreSQL 是精确导出目录，带匹配的 anchor 与原始凭据行**；**重写任一存储前，都要把捕获到的凭据与轮换状态对照迁移计划**；**备份要留着用于恢复**。→ 判据：**备份要能被验证，不能只是"复制了一份"**；把备份当保险，却不校验内容与状态，恢复时才发现是空壳。**提升层**：工作流/可复用 Skill。
- **（r962A2-4）legacy 文本导入只收合法 UTF-8：畸形字节跳过该源、绝不写替换字符、其它迁移继续**：**legacy 文本导入要求合法 UTF-8**；**源里含畸形字节时，Doctor 警告并跳过该源，而不是写入替换字符**；**相互独立的迁移继续跑**；**原始字节留在源文件或其被报告的 `.migrated` 归档里**，**重试前先从可验证备份恢复文本**；**无效的 Skill Workshop 提案/回滚文件绝不把文本恢复进工作区技能**，其 bundle 仍留着手工恢复。→ 判据：**"跳过并保留原字节"优于"尽力转换"**——替换字符会把不可逆的信息损失伪装成成功导入。**提升层**：工作流/工具。
- **（r962A2-5）中断导入重跑：比对后再补，重复成功、缺尾可追加、真冲突留原样**：**中断的 legacy session 导入后，对同一状态目录重跑 `openclaw doctor --fix`**；Doctor **把保留的 transcript 与导入器修复后的表示比对，包括 legacy provider 名与重复的 session 头**；**已导入事件成功且不重复，已验证缺失的后缀可以追加**；**匹配的 store 完成归档并保留原始字节**；**真正的内容冲突保留受影响的 store 与其原文件**，Doctor **显示阻塞性发现并把归档校验记为失败**；**中断运行留下的 manifest 保留为恢复证据，重试前不需要删除**。→ 判据：**重跑的正确性来自"逐条比对"，不是"整批跳过"**；用文件级标记判断"已导入"，会吞掉中断时缺失的尾部。**提升层**：工作流/可复用 Skill。
- **（r962A2-6）退役格式只保留不导入，且投递类归档绝不自动重放**：**2026 年 6 月前的 iMessage 缓存、Active Memory 会话开关、Nostr 状态、Teams 会话/投票/SSO token 等不再从 JSON 导入**——**源还在就保留并引导你先升级到 `2026.9.5` 跑它的迁移，现有 SQLite 状态才是权威**；**7 月前的 Telegram JSON 边车"既不检查也不归档"，连空的 thread-binding 文件都不动**；**退役的投递队列、ACP 回放账本、重启通知、插件安装索引、沙箱容器/浏览器注册表按字节归档并给出恢复说明**，但**投递载荷绝不自动重放——先查归档再显式重发，因为上一次可能已经送达**；**SQLite 加载/提交失败时保留活动源文件供重试、报数据库错误，且更新准入会一直拒绝到导入成功**。→ 判据：**"归档"与"重放"必须分开授权**；把归档当队列自动重发，会制造重复消息这种最难回收的事故。**提升层**：工作流/可复用 Skill。

## r966C2 · 配置治理六条：严格校验拒绝启动 · 退出码 78 只留诊断命令 · 坏热重载跳过并保留上次可用 · 已知良好副本不自动回滚 · 拦"事故性覆盖" · 密钥占位符阻止晋升（来源：OpenClaw 官方《Configuration》`docs.openclaw.ai/gateway/configuration` 13,893 B / `9e58b1fa64ee`，2026-11-19 实拉）
- **（r966C-1）只接受完整匹配 schema 的配置，未知键会让 Gateway 拒绝启动**：**OpenClaw 只接受完全匹配 schema 的配置：未知键、错类型、非法值都会让 Gateway 拒绝启动**；**唯一根级例外是 `$schema`（字符串），方便编辑器挂 JSON Schema**；**`openclaw config schema` 打印权威 JSON Schema**，`config.schema.lookup` 取单路径节点及其子摘要；**根兄弟节点放基础设施与跨 agent 默认值，`agents.defaults` 放 agent 循环行为**，`agents.entries` 在 schema 支持处可覆盖两者。→ 判据：**"配置能写进去"不等于"配置会被接受"**；严格校验把问题提前到启动，而不是运行时。**提升层**：工具/工作流。
- **（r966C-2）校验失败时退出码 78，只剩诊断命令可用**：**`openclaw gateway run` 报出配置问题并以退出码 78 退出**；**此时只有诊断命令可用（`doctor`、`logs`、`health`、`status`）**；**`openclaw doctor --fix`（`--repair` 同义，`--yes` 跳过询问）应用修复**。→ 判据：**把"起不来"与"跑坏了"分开报**；78 是配置域故障的专用信号，不该混进运行时错误。**提升层**：工具/工作流。
- **（r966C-3）无效热重载被跳过，当前运行时保持上一次被接受的配置**：**Gateway 每次成功启动后保留一份可信的 last-known-good 副本，但启动与热重载不会自动恢复它——只有 `openclaw doctor --fix` 会**；**若 `openclaw.json` 在合格的启动迁移（含插件本地校验）之后仍然无效，Gateway 启动失败**；**无效的热重载会被跳过，当前运行保持上次被接受的配置**。→ 判据：**"有备份"要配"谁来恢复"**；没有恢复动作的备份只是历史文件。**提升层**：工具/工作流。
- **（r966C-4）写入路径必须是常规文件；快照读可以跟随符号链接，目录别名在写入期间变化则拒绝**：**配置写入要求活跃配置路径是常规文件**；**快照读取（含 `backup create`）可以跟随配置文件符号链接**；**配置的状态目录可以是符号链接：OpenClaw 为原子写入解析其目录但保留配置路径，并拒绝在写入期间发生变化的目录别名**；**要在默认状态目录之外写配置，就把 `OPENCLAW_CONFIG_PATH` 直接指到真实文件**。→ 判据：**读的宽容与写的严格要分开**；把读的宽容带到写上，就会写进别名解析出的意外位置。**提升层**：工具/模型。
- **（r966C-5）看起来像"事故性覆盖"的写入被拦：丢 `gateway.mode` 或文件缩过半，除非显式允许破坏性变更**：**Gateway 会拦下看起来像事故性覆盖的写入——丢掉生效的 `gateway.mode`，或把文件缩小一半以上——除非该写入显式允许破坏性变更**；**模式检查先解析 `$include` 与环境引用**；**缺少 `meta` 记为写入异常**；**被当作 clobber 拦下时，OpenClaw 尝试把被拒载荷存成 `<path>.rejected.<…>` 供检查，并报告保存是否成功；保存失败时活跃配置仍不变**。→ 判据：**对"变小一半"的写要有硬拦**，因为它是脚本 bug 最典型的样子。**提升层**：工具/工作流。
- **（r966C-6）含密钥占位符或"存根形快照"的候选不晋升为 last-known-good**：**当候选配置含 `***` 或 `[redacted]` 这类被抹掉的密钥占位符时，跳过晋升为 last-known-good**；**可疑的外部缩减与存根形快照在启动与热重载期间也不改动可信恢复副本**；**对已被截断文件的普通被接受编辑，不因此认可更早那次丢失去替换备份**。启动迁移用**与 `doctor --fix` 相同的固定、无提示变换，且只在整份迁移后配置（含插件）通过校验时才写**，**旧配置留在 `.bak` 环里**；**使用 `$include`、Nix 托管、或由更新版本 OpenClaw 写出的配置不做自动迁移**。→ 判据：**"通过了校验"不代表"可以作为基线"**；带占位符的配置是残缺品，不能当恢复目标。**提升层**：工具/模型。

## r968A2 · 配置应用六条：修订快照发布不等 debounce · 启动先对账再服务 · 重启要求不被后续热更抹掉 · 写接口要等运行时真应用 · 三值分类按最长前缀 · 外部编辑在过校验前不可信（来源：OpenClaw 官方《Config hot reload》`docs.openclaw.ai/gateway/configuration/hot-reload` 43,292 B / `a162f83136c0`，2026-11-19 实拉）
- **（r968A2-1）经 Gateway 的写入直接发布已提交快照，不等文件事件或 debounce；消费者读"最后一次成功应用"的快照直到替换事务提交**：**Gateway 自动应用带修订号的配置快照，多数设置无需手动重启**，`~/.openclaw/openclaw.json` 仍是配置源（含 JSON5、`$include`、环境变量替换）；**通过运行中 Gateway 做出的写入，把已提交快照直接发布给重载 owner，不等文件监视事件或其 debounce 窗口**；**运行时消费者在替换事务提交前继续读最后一次成功应用的快照**；**日志记录接受的源修订号，以及该次变更来自 Gateway 写入还是文件编辑**。→ 判据：**"我改了但没生效"要回答是"事务没提交"还是"消费者还没重读"**；两者修法不同。**提升层**：工具/工作流。
- **（r968A2-2）启动要等监视器初次对账、文件稳定性检查与重载尝试完成；启动期到达的插件生命周期请求只等这次对账**：**启动在完成前会等配置监视器的初次对账、排队的文件稳定性检查，以及由此产生的重载尝试**；**初始配置发布无法与启动后第一个请求竞争**；**在启动仍在收敛时到达的 `plugins.reload` 之类插件生命周期请求，只等这次初始对账，然后应用当前配置（含监视器已排队的编辑）**；**凭据刷新若未改变有效配置，则保留待处理工作而不使其配置快照失效**。→ 判据：**"服务已起来"不等于"配置已就位"**；启动就绪要包含配置收敛这一步。**提升层**：工作流/工具。
- **（r968A2-3）后续可热重载写入不会抹掉已提交的"需重启"要求；重启准备或信号失败只记日志并保持 pending，不自动重试**：**后续的可热重载写入不会在其应用仍待处理时抹掉已提交的重启要求**；**若重启准备或信号投递失败，Gateway 记下失败并让重启保持待处理状态，不自动重试——修正报告的问题后重新应用配置或手动重启**；**活跃的配置应用会在下一个排队配置之前完成**；**新配置若保留某个待处理/未完成 Gateway 写入的改动，该写入要等新配置应用完成**；**覆盖了未应用改动的后继编辑，仍会把先前那次写入报为未确认**。→ 判据：**"待处理"是一种正式状态，不是失败**；把它当失败去重复应用，会叠加多次重启意图。**提升层**：工作流/模型。
- **（r968A2-4）`agents.create/update/delete` 要等运行时真应用才报成功；保存成功但应用失败返回 `UNAVAILABLE`，重试前先 `config.get`**：**这三个 Gateway 方法会等运行时应用后才报告成功；成功的响应让客户端可以立刻建会话或读更新后的 agent 名册**；**若配置已保存但无法应用（包括 reload 为 `off` 时），方法返回 `UNAVAILABLE` 与恢复指引，而不是把该 agent 变更报成 ready**；**重试一次已保存的变更前，先查 `config.get`**；**仅改 agent 的编辑保留未变更 agent 的会话准入与活跃运行时**；**改 `agents.defaults.workspace` 只对新 run 生效，agent 显式 `workspace` 仍优先**；**创建会在发布配置条目前先准备新 agent 的运行时数据库**；**重叠的创建与删除保留未变更 agent 已准备的模型代际与会话创建**。→ 判据：**"写接口 200"与"运行时可用"是两个验收项**；把保存成功当生效，会在客户端立刻建会话时炸。**提升层**：工具/工作流。
- **（r968A2-5）重载模式是 `hybrid`/`off`，每条路径归为 `restart`/`hot`/`none` 三值，按最长匹配前缀判定；旧 `hot`/`restart` 已退役**：表格原文：**`hybrid`（默认）应用可热重载设置，需要时自动重启；`off` 继续监视与校验配置，被动运行时变更等手动重启，显式插件生命周期动作仍生效**；重载规划把每条变更路径归为三类：**Gateway 重启（restart）/ 热重载（hot，可含重启所属子系统如频道或 cron）/ 无重载动作（none，只更新运行时配置快照，读配置的消费者在后续读取时看到新值）**；**最长匹配的配置前缀决定结果**；**插件提供的规则只在那个插件已加载时生效，不匹配任何规则的路径有默认值**；**旧的 `hot` 与 `restart` 模式已退役，`doctor --fix` 会把两者映射到 `hybrid`；debounce 不再可配，跑在内建默认值上**。→ 判据：**配置项要能回答"改它会不会重启"**；回答不了，就是在拿进程重启当随机事件。**提升层**：工具/工作流。
- **（r968A2-6）直接编辑文件在通过校验前一律视为不可信；后台每 5 分钟对账补漏，被覆盖的等待写入报 `superseded` 而非成功**：**直接文件编辑在通过校验前被视为不可信：源的文件适配器会等编辑器临时写与改名抖动稳定、读取最终文件，并拒绝无效的外部编辑且不重写 `openclaw.json`**；**OpenClaw 自己的配置写入在写之前也过同一道 schema 门**；**适配器还监视被 include 的文件并跟随编辑器的改名替换写入**；**原生文件事件触发常规重载 debounce，另有一个每 5 分钟跑一次的后台对账来恢复漏掉的事件——因此没有原生事件的编辑最多要 5 分钟才被发现**；**无效编辑会让上一次良好运行时保持活跃**；**若最终重读时外部编辑把配置弄成缺失或无效，等待应用的 `config.patch`/`config.apply` 返回 `UNAVAILABLE` 与已提交配置详情，不会去等下一个文件事件，也不覆盖外部编辑**；**当 Gateway 应用了最终重读拾取的有效外部编辑、而已保存的值被覆盖时，等待中的写入报 `superseded` 而不是成功**。→ 判据：**"保存成功"要按写入者分类**：Gateway 写入有回执，外部编辑只有观察；把两者混在一个成功语义里，回滚时会认错基线。**提升层**：工具/工作流。

## r978A · 配置迁移安全六条：已知迁移先于删键 · 私有副本按序修 · 退役键读即拒 · A2UI 备份后变惰性预览 · 工具拆分只给交集 · 插件策略 marker 锁（来源：docs.openclaw.ai `gateway/doctor/config-migrations` 498,423 B / `28d3ff42ef8f`，2026-11-20 r978A 本轮实拉）
- **★顺序是"先迁移已知键，再删不认识的键"**：Doctor 在移除无法识别的配置键之前先应用已知迁移，更新流程里也一样；修复走正常的配置备份与写入流程；**为延迟插件迁移保留的输入，在属主能迁移之前原样不动**。→ 判据：**"不认识"不等于"没用了"**——先删未知键，会把还没轮到迁移的插件输入当垃圾清掉，而且备份也救不回语义。
- **★插件修复在私有副本上按序跑，单个 hook 抛错只回退到它之前**：每个插件修复在**私有配置副本**上依次执行；某个修复抛错时，Doctor **保留该 hook 之前的配置、报告失败、继续跑剩余修复**；只有警告的结果**可见但不改配置**。修复期间迁移义务变了，要报**发布阶段、期望与当前插件 ID、变化字段名**；诊断列表**有界且不含配置值**。→ 判据：**一个插件修不好，不该让整轮迁移停摆**；但也不能拿半成品继续往后写——回退粒度是"单个 hook 前"。
- **★退役键的正确语义是"读即拒"，不是"当作没设"**：旧布尔键迁移时，**先复制其值、或确认新旧两键布尔值相同，才删旧键**；**冲突或非法值在配置发布前就停止修复**，让用户改完再跑。普通读取**拒绝退役键，而不是忽略一条拒绝**；还在生效的 legacy prompt 策略**优先于 last-known-good 恢复**，所以 include 待修时旧备份不能盖掉更新的授权/拒绝。→ 判据：**"忽略旧键"会把一条 deny 静默变成 allow**——安全配置的退役必须失败关闭。
- **★删数据前先备份，删完不能假装能还原**：A2UI 退役时，Doctor **先备份受影响的 agent 数据库**，再按 `pluginKind: "canvas:a2ui"` / `registeredContentKind: "a2ui"` 删存储行；**保留其他 widget**并记一条**含删除数量的警告**，明说"已退役、可用 HTML widget 重建"，且**不把源码转成 HTML**。仍在用退役渲染器 API 的其他 widget 变成**惰性 HTML 源预览**：保留 descriptor/manifest、布局与有效身份，**移除旧能力**；HTML/原生/MCP widget 不动；候选 Doctor 在 update 里负责这次带备份的修复，**老 update driver 发起的更新同样算**，存储行不阻塞更新；运行期只接受当前格式，不留兼容渲染器。→ 判据：**"删掉并提示重建"必须附数量与备份**——没有备份的删除只是把迁移变成数据丢失。
- **★工具拆分只授予"原本就有的动作的交集"**：没有 `meta.migrations.skillLibraryToolSplit: true` 时，Doctor 在**任何列了 `skill_workshop` 却没覆盖 `skill_library` 的工具策略**里补上 `skill_library`；若 `tools.gatewayPolicy` 原本允许 `skill_workshop`，则给 `skill_library` **`skill_workshop` 动作与 personal-library 动作的交集**——**绝不授予缺失或仅 Workshop 动作表里没有的权限**。Doctor 随后记 marker；普通配置写入也可记 marker，但**只延伸上一份文件以来未变的策略**；marker 一旦存在，**不再为这次拆分工改工具策略**。→ 判据：**迁移不得成为提权通道**——"新增一个工具名"要按动作集取交集，不能整份复制。
- **★插件策略迁移要用 marker 锁一次性，且不碰 `plugins.enabled`**：在配置记下 `meta.migrations.skillWorkshopPlugin: true` 之前，运行时与校验**持续忽略旧的 `plugins.entries.skill-workshop`（含旧设置）与 `plugins.deny` 里的同名 id**，校验提示 Doctor 会移除它们；Doctor（含 update 期间）删除旧策略并记 marker；**该年代的非空 `plugins.allow` 从未治理过 Workshop，所以 Doctor 把 `skill-workshop` 加进去**，老用户继续可用；**Doctor 从不改 `plugins.enabled`**。旧 entry/deny 仍被忽略时，**改 `plugins` 的配置写入被拒**并提示先 `openclaw doctor --fix` 再重试；迁移完成后，独占 `plugins.allow` 不含它、或 `enabled:false`，会让学到的技能**不加载**，Doctor 的 Workshop 健康检查会对这两个开关告警。→ 判据：**"默认开启"的组件在迁移期最容易被旧策略静默关掉**——用 marker 记录一次性迁移，比每次启动重新猜状态可靠。
- **提升层**：工作流（迁移顺序与发布门）/ 工具（Doctor 修复、marker、备份流程）/ 可复用 Skill（配置迁移检查清单）。触发词：known migrations before removing unrecognized keys、private config copies、retired key read rejection、A2UI backup、inert HTML source previews、skillLibraryToolSplit、skillWorkshopPlugin marker。

## r978B · 降级与回滚六条：状态越界只能还原备份 · 服务拒绝新配置要换新二进制 · 上一包与迁移原件分账 · 删不掉的备份不算失败 · 启动器比对字段 · 预检"未验证"不等于没运行（来源：docs.openclaw.ai `install/updating/rollback-and-recovery` 303,599 B / `6fd7609c324f`，2026-11-20 r978B 本轮实拉）
- **★状态一旦迁移到旧版不支持的格式，唯一受支持的恢复是"还原已验证的预更新备份"**：升级完成并核对**会话历史**之后，才能退役恢复原件或做数据库迁移；**一旦状态已迁移到旧版本支持的格式之外**，受支持的恢复就是**用匹配版本还原一份已验证的预更新备份**。**不要重建已退役的表，也不要改 schema 标记来绕过校验**；**数字 schema 版本相同也不代表可降级**（旧修订可能仍要求那张已退役的表）；已有库保留旧表与行也**不足以证明**降级兼容。→ 判据：**"版本号对得上"不是兼容性证据**——降级判据是"旧版能读这份状态"，不是"schema 数字相等"。
- **★旧服务拒绝新配置时，正确动作是换新二进制或从新装重装服务，不是改配置迁就**：当旧 Gateway 服务拒绝**新版写出的配置**时，跑**更新的 OpenClaw 二进制**，或用**那个新安装重装服务**；注意 **systemd 环境或 unit drop-in 里设置的值**也会影响服务。**覆盖开关只用于有意的 CLI 恢复动作**，它**不反向迁移、也不绕过数据库兼容检查**。→ 判据：**"把配置改回旧格式"会把一次版本问题变成两份不一致的状态**——先让运行者升级，再谈配置。
- **★上一版包与迁移原件是两本账，清理不等于备份**：更新器在激活期间**保留上一版包**，**恢复失败、无法证明安装可用时继续保留**；**已验证健康的更新会退役它自己的迁移恢复原件与原始状态捕获**；**清理不管理包或 Git 运行时备份**；**保留的迁移原件不是一份完整的预更新备份**。→ 判据：**"有回滚包"≠"有可还原的数据"**——包回滚与状态还原必须分别核对。
- **★删不掉旧包备份仍然算成功，但必须点名那个备份**：一次**已验证的更新**若无法删除**过时的包备份**，**仍然成功**，但会给一条**点名该备份**的警告；这包括**切到包安装时被挪到一边的、指向 dev checkout 的 npm link**；按提示安全移除该链接。**备份链接被替换或不可读、备份目录被另一个写者替换**，仍然**失败**。→ 判据：**"清理失败"与"更新失败"要分开**——把可清理项升级成失败，会让健康更新反复回滚。
- **★启动器备份的比对字段是类型/目标/所有权/模式/内容**：启动器备份**比较链接类型与目标，另在可保留时比较所有权**；**符号链接权限位不阻塞更新**；支持时**复制 macOS 链接模式**；**普通文件启动器仍要求模式与内容匹配**；备份校验失败时，报告**点名不同的字段与保留的失败副本**供检查后再重试。→ 判据：**"链接能打开"不算备份有效**——软链与普通文件的校验条件不同，按同一套比会漏。
- **★预检里的"未解决服务路径"是未验证，不是"没有 Gateway 在跑"**：预检诊断会给出**更新安装与二进制、检测到的运行时、以及被检查时的服务安装**；**服务路径未解决意味着无法验证**，不是没有 Gateway；**服务管理器不可用只给警告并跳过自动重启**；**所有权拒绝必须先解决报告的不匹配再重试**；安装路径不同要先**对齐入口点**再考虑重装；**改 shell 的 Node 不会更新服务定义**，要通过目标安装的绝对启动器重试。→ 判据：**"查不到"要报"未验证"**——把它当成"不存在"，会让排障朝错方向重装。
- **提升层**：工作流（降级判据与还原顺序）/ 工具（预检字段、启动器备份比对）/ 可复用 Skill（升级回滚检查清单）。触发词：restore verified pre-update backup、schema marker bypass、newer binary、previous package、npm link、launcher backup compare、service path unresolved。

## r985B · 发布是"校验→pending→扫描→可见"的四段闸，过审扫描不阻断发布但也不等于白名单（来源：docs.openclaw.ai `clawhub/publishing` 294,469B / `5e1bc2503c17`，2026-11-20 r985B 本轮实拉；逐串命中 `stores the release as pending and runs automated security checks on that exact artifact` / `A pending release stays out of search, install, and download surfaces until the security checks pass` / `If the checks find malicious content, fail repeatedly, or time out, the release is not published` / `Plugin Inspector does not run during publish and never blocks it. After a release is accepted, ClawHub scans it with Plugin Inspector as monitoring`）
- **（r985B-1）发布不是"上传即上架"：校验失败什么都不发，pending 阶段对"搜索/安装/下载"三个面全部不可见**：流程是**先校验元数据、名字、版本、文件与来源信息**，再**存成 pending 并对"那一份确切产物"跑自动安全扫描**；**pending 期间不进 search / install / download 三个面**；**发现恶意内容、连续失败或超时，就不发布**。→ 判据：**"我推上去了"与"别人装得到"之间隔着一道扫描闸**——验收发布要按"三个可见面是否出现"断言，不是按"提交成功"断言。

- **（r985B-2）发布前阻断与发布后监控是两道不同性质的闸，别拿后者当前者**：**Plugin Inspector 不在 publish 期运行，也从不阻断发布**；**release 被接受后才扫，且定位是 monitoring**。→ 判据：**"发布时扫过了"和"上架后还在被监控"必须分开写**——前者是准入，后者是事后观测；把事后监控当准入，等于默认所有先上架的都已被证明安全。

- **提升层**：工作流（发布闸门与可见面验收）/ 可复用 Skill（"阻断闸 vs 监控闸"两分）。触发词：pending release、out of search/install/download、malicious/fail repeatedly/time out、Plugin Inspector monitoring、never blocks publish。

## r985B · 发布是内容寻址的：文件没变就跳过，但"改分类/话题"会解除跳过并强制发下一 patch（来源：同上 `clawhub/publishing` 294,469B / `5e1bc2503c17`，2026-11-20 r985B 本轮实拉；逐串命中 `Publishing skips unchanged content` / `A new skill starts ... and later changes automatically publish the next patch version` / `Passing either flag publishes even when the files have not changed` / `supplying them suspends the unchanged-skill skip`；同页 `A skill can carry at most 3 categories and at most 5 topics` / `Repeats are dropped rather than rejected`）
- **（r985B-3）"发布"的判据是内容哈希，不是命令执行过：文件未变，publish 是空操作**：**发布跳过未变内容**；**新技能从初始版本起，后续变更自动发下一个 patch 版本**。→ 判据：**重复 publish 不出新版本是设计而非故障**；要发新版得让内容真的变——这能挡住"CI 每次跑都 bump 一版"的版本噪音。

- **（r985B-4）只有元数据变了也算发布：传 categories/topics 会挂起"未变跳过"并强制出新 patch**：**任一个 flag 被传入，即使文件未变也会发布**；**传入它们会挂起 unchanged-skill skip**；**空值表示清空**；**重复项直接丢弃而不是报错**；上限 **3 个分类、5 个话题**。→ 判据：**"文件没改"不等于"发布内容没改"**——分类/话题是发布物的一部分；反过来说，只想整理元数据也会消耗一个版本号，改前要明确这是"改标签"还是"发版本"。

- **提升层**：工具（内容寻址发布）/ 工作流（元数据变更与版本预算）。触发词：skips unchanged content、next patch version、categories/topics suspend skip、empty value clears、repeats dropped、3 categories 5 topics。

## r989B · 诊断报告要分开"配置的"与"观测到的"：不可访问记 unknown 不记 absent · 端口拒校验仍报版本与待迁移（来源：docs.openclaw.ai `gateway/doctor` 256,969B / sha256 12f0e68b6052，2026-11-20 r989B 本轮重新实拉；逐串命中 `Doctor reports configured and observed engines separately` / `Unknown schema, connectivity, ownership, or backup facts stay unknown with an actionable next step` / `An inaccessible store remains in the report as unknown and names the permission repair; it is not reported as absent` / `An older readable state or agent schema still reports its version and pending migrations when port validation refuses it` / `read-only lint report`）
- **（r989B-1）每个物理 store 都要同时报"配置引擎"与"观测引擎"**，两者不一致要显式标 mismatch（如 `observed=sqlite (mismatch); schema=26, expected=26, pending=0`：**schema 是当前的，但配置的 PostgreSQL 引擎并没有被端口落地**）。→ 判据：**"配置写了"不等于"跑起来了"**；只报一边，会把半迁移状态读成成功。
- **（r989B-2）四类未知（schema/连通/归属/备份）保持 unknown 并给可执行下一步，绝不猜成 absent**；**不可访问的 store 留在报告里记 unknown 并点名权限修复**。→ 判据：**"读不到"与"不存在"必须分开报**；混淆会让一次权限问题变成"这个库本来就没有"。
- **（r989B-3）端口校验拒绝时，仍要报旧的可读 schema 版本与 pending 迁移数**——拒绝的是升级动作，不是观测。修复入口另有只读 lint 报告，先读再改。→ 判据：**校验失败要保留"能读到的部分"**；一刀切报失败，排障就失去唯一线索。

- **提升层**：工具（诊断报告口径）/ 工作流（升级前检查）。触发词：configured and observed separately、mismatch、unknown with next step、not reported as absent、port validation refuses、read-only lint。

## r1005C · 工具契约 semver 分类清单：任何删除都是 breaking、任何必填新增都是 breaking（来源：activepieces 官方文档 `build-pieces/piece-reference/piece-versioning.md` 1,656B `299dc32d0e6a`，2026-11-21 r1005C 一手实拉逐串命中 `any removal is breaking, any required addition is breaking, everything else is not` / `Remove an existing prop, whether required or optional` / `Add an attribute to an action output`；与 ed2737 通用 SemVer 分工——那条只有 MAJOR/MINOR/PATCH 定义一行，本条管契约面逐类判定清单，增量>50%；与 ed3461 提示词版本边界表分工——那条管 prompt 资产，本条管工具/action 契约）
- **MAJOR（breaking）清单**：删除已有 action/trigger；给已有 action/trigger **加必填 prop**；**删除任何 prop（无论必填还是可选）**；改名 prop 或改其类型/形状；**删除 action 输出里的属性**；改变已有 action/trigger 的行为。
- **MINOR/PATCH（非 breaking）清单**：新增 action/trigger；**加可选 prop**；**给输出加属性**；不改公共面的 bug 修（PATCH）。
- **拇指规则**：**任何删除都是 breaking，任何必填新增都是 breaking，其余都不是**。两条反直觉点要钉死：① 删"可选"prop 也 breaking——下游可能正在用它，可选≠没人用；② 给输出"加"属性非 breaking——消费方按已知键取值，多出的键不破坏既有引用（与 mcp r1005A 输出展示契约同族：输出面 additive 安全、输入面 required 危险）。判据：**升版号前按清单逐类对照，不凭"感觉兼容"**——模糊时往高 bump（与 ed3461 同纪律）。
- **提升层**：工作流 / 可复用 Skill。触发词：piece semver 分类、任何删除 breaking、可选 prop 删除也 breaking、必填新增 breaking、输出加属性非 breaking、输出删属性 breaking、行为变更 breaking、改名改类型 breaking、拇指规则、升版逐类对照、模糊往高 bump。

## r1006B · piece 分发与版本钉定：registry 按 server 版本过滤并丢弃不返回项 · 步骤钉精确版本永不自动升级（来源：activepieces 官方文档 `install/architecture/piece-syncing.md` 3,186B `89771c405659`，2026-11-21 r1006B 一手实拉逐串命中 `No server upgrade is needed for new pieces` / `Each step is pinned to an exact version` / `discards the piece versions that the registry didn't return` / `minimumSupportedRelease ≥ 0.82.0` / `AP_PIECES_SYNC_MODE` / `OFFICIAL_AUTO`；与 mcp r1005B validateZod 版本地板分工——那条管 piece 内部运行时校验生效地板，本条管 catalog 分发过滤与消费侧钉定；与 rm r1005C semver 分类分工——那条管作者侧 bump 规则，本条管分发与消费侧）
- **★插件即 npm 包 → 分发与宿主升级解耦**：pieces 是标准 npm 包，两个推论——新 piece 不需要升级 server（sync job 自己拉新版）；每个步骤钉精确版本（flow 永不自动升级，版本 bump 必须人在 builder 里显式做）。三种打包三渠道：official（云 registry，自动同步）/custom（npm registry，平台级 scope，管理员装）/private（.tgz 上传，管理员装）——**sync job 永不碰 custom/private**。`AP_PIECES_SYNC_MODE=OFFICIAL_AUTO` 每小时对账。→ 判据：**"插件更新"与"平台更新"是两条独立流水线**——把插件分发绑在宿主发版上会让生态更新速度受限于宿主；自动同步只该覆盖官方渠道，用户自装内容永不被自动动。
- **★兼容性过滤在 registry 侧，且同步含丢弃语义**：每个 piece 声明 minimumSupportedRelease（可选 maximumSupportedRelease）；同步四步——实例上报自己的 release → registry **只返回能在该 release 上工作的版本** → 实例安装新返回的版本 → **实例丢弃 registry 没返回的版本**。范围外的 piece 既不进 builder 列表也不被 registry 服务。→ 判据：**兼容矩阵的执行点在分发侧不在安装侧**——"装上了但跑不了"被前置消灭；同步不只是"加新"还含"删不合"，本地版本集是 registry 应答的函数而非历史累积。与 rm r557C pin 冲突上界 breaking 面衔接：maximumSupportedRelease 就是那个上界的分发侧执行。
- **★地板抬升会让旧宿主静默绝育**：所有新 piece 声明 minimumSupportedRelease ≥0.82.0（随最新 piece-context 版本引入的地板）——**低于 0.82.0 的 self-hosted 实例收不到任何新发布的 piece 与 bug 修复**，且不报错（registry 过滤后返回空集）。Cloud 恒最新版无此问题。→ 判据：**"没有更新"可能是"被兼容过滤掉了"**——排查插件不更新先比对宿主版本与生态地板，不是先查网络；生态地板抬升是 breaking 事件，要对 self-hosted 用户显式公告。
- **★钉定的消费侧契约**：加步骤时记录当时的精确 piece 版本（如 0.5.3），钉住直到人改；升级入口在 builder 步骤版本对话框，**跨 minor/major 边界时对话框告警**。→ 判据：**锁版本是默认态、升级是显式动作、跨界要告警**——三件缺一件都会让"依赖静默漂移"或"升级无感知风险"发生；与 debug r349C（pd 重放跑最新代码）对照：执行面钉版与重放面跑最新是两种语义，取证要分清。
- **提升层**：工作流（插件分发治理）/ 可复用 Skill（兼容过滤+钉定+告警三件套）。触发词：piece 即 npm 包、分发与宿主解耦、OFFICIAL_AUTO 每小时、custom private 永不自动同步、minimumSupportedRelease、maximumSupportedRelease、registry 侧过滤、同步含丢弃、本地版本集=应答函数、0.82.0 地板静默绝育、没有更新=被过滤、步骤钉精确版本、永不自动升级、跨 minor major 告警。

## r1006C · 发布失败语义与开关联动：失败不是回滚——旧版本在线也关掉 · 发布默认开启可被环境变量反转（来源：activepieces 官方文档 `flows/publishing-flows.md` 2,082B `00714533eb20`，2026-11-21 r1006C 一手实拉逐串命中 `The flow stays off until a publish succeeds, also when an older version was live before` / `AP_ENABLE_FLOW_ON_PUBLISH` / `the new version replaces the old one on the same trigger, so a webhook flow keeps its URL` / `a call to its webhook answers 404 and starts no run`；与 ed980 发布显式动作+敏感审查门分工——那条管发布闸与权限，本条补失败语义与开关耦合，增量>60%）
- **★发布失败把 flow 关掉，即使旧版本本来在线**：trigger 拒绝设置（如非法 cron）时 builder 显示 Publish failed 及 app 报告的原因，**flow 保持 off 直到某次发布成功——哪怕之前有旧版本在跑**。→ 判据：**发布失败有两种语义，必须问清是哪种**——"失败回滚保留旧版"（av r983C-8 原子证据发布）vs"失败即停服"（本条）；把后者当前者，会在一次坏发布后以为线上还在跑旧版，实际 webhook 已 404。发布验收必须含"坏配置发布后旧版本状态"断言。
- **★发布与开关的耦合可被环境变量反转**：默认发布同时开启 flow；self-hosted 设 `AP_ENABLE_FLOW_ON_PUBLISH=false` 后**发布反而关闭 flow**，要用开关另行打开。从未发布的 flow 没有可运行版本，开关禁用直到首次发布。→ 判据：**"发布=上线"不是普适等式**——同一动作在不同部署配置下语义相反；交接/运维文档要写明本实例的发布-开关耦合方向，排障"发布了怎么没跑"先查该环境变量。
- **★同 trigger 替换保 URL，off 态 webhook 404**：已在线 flow 的新版本在**同一 trigger 上替换旧版**，webhook flow 保留原 URL（外部集成不用改回调地址）；flow 关闭时忽略 trigger——webhook 调用回 **404 且不产生 run**。→ 判据：**webhook URL 的稳定性绑定 trigger 身份而非 flow 版本**——换版本不换 URL 是设计承诺；"webhook 突然 404"先查 flow 开关状态与发布是否失败（上两条），不是查 URL 拼写。
- **提升层**：工作流（发布治理）/ 可复用 Skill（失败语义两型+开关耦合验收）。触发词：发布失败即停服非回滚、旧版本在线也关掉、Publish failed 原因、坏发布后旧版状态断言、AP_ENABLE_FLOW_ON_PUBLISH 反转、发布反而关闭、从未发布开关禁用、同 trigger 替换保 webhook URL、off 态 webhook 404 无 run、发布-开关耦合方向写进交接。

## r1007B · Required Actions 发布内容门：至少一个/全部两规则、五类检查面、skipped 不计、被删动作忽略、已发布不受影响（来源：activepieces 官方文档 `admin-guide/guides/manage-pieces.md` 6,712B `7e7106067fa2`，2026-11-21 r1007B 一手实拉逐串命中 `At least one (default)` / `All required actions` / `The same check runs when a flow is published through the API, MCP, project releases, or Git sync` / `Replacing a connection does not run the check` / `A skipped step doesn't count` / `publishing ignores it` / `Actions that only AI agents can use are ignored` / `Flows that are already published keep running`；全库 Required actions/发布内容门 0 命中；与 ed980 分工——那条管发布显式动作+敏感审查门，本条管内容级发布规则；与 si r1006A 分工——隐藏≠停用同族引用）
- **★发布门可以按"内容必须含指定动作"设规则，两种模式**：piece set 的 Required Actions  tab——**At least one（默认）**=flow 至少含一个指定动作；**All required actions**=每个都必须含。只能要求 action 不能要求 trigger，且 piece 必须已在 set 内。典型场景：嵌入式集成要求每条发布 flow 必须写回自家产品。不满足则**发布被拦**，builder 显示缺失动作并可一键补到 flow 末尾。
- **★检查面覆盖所有发布通道，但换连接不触发**：同一检查在 **API/MCP/project releases/Git sync** 发布时都跑；需审批的 flow **检查先于审批请求**（别把不合规 flow 送到审批人面前）；**替换连接不跑检查**（连接变更不是内容变更）。判据：**内容门的验收要按通道逐个撞**——只测 builder 发布会漏掉 MCP/Git sync 通道；审批前置检查意味着审批人看到的都是已过内容门的。
- **★计数与豁免的五个边界**：①**skipped 步骤不计**，skipped loop/branch 内的步骤也不计（运行期不会执行的动作不算满足规则）②piece 新版**删掉了被要求的动作→发布忽略它**（卡片划线+Remove 按钮，不是永久拦死）③**AI-only 动作被规则忽略**（audience 与内容门两套过滤叠加）④piece 后来新增的动作**永不自动成为 required**（须显式加）⑤**隐藏被要求的 piece/action 会把它从 required 移除**（管理台先确认）。**已发布 flow 继续跑，规则只在下次发布时生效**（与 si r1006A"隐藏只改 picker 不停运行实例"同族：治理变更不追溯运行中实例）。判据：**内容门是发布时快照检查不是运行期约束**——规则变更/动作增删/隐藏都不影响已发布 flow，审计"为什么这条 flow 没含必需动作"先看它发布时间与规则变更史。**提升层**：工作流（发布内容治理）/ 可复用 Skill（内容门边界清单）。触发词：Required Actions、At least one 默认、All required、只能 action 不能 trigger、API MCP releases Git sync 全通道、换连接不检查、审批前检查、skipped 不计、被删动作忽略划线、AI-only 忽略、新动作不自动 required、隐藏移除 required 先确认、已发布继续跑、下次发布生效。

## r1008B · 基础设施迁移回滚纪律（AP K8s 升级 12–24h 事故）：回滚计划须先于迁移文档化并演练 · 架构切换的 revert≠简单回滚要代码再适配 · 短暂恢复又复发=资源问题非代码 bug · 配置路径无测试=迁移盲区（来源：activepieces.com/docs `handbook/engineering/postmortems/2026-03-16-infrastructure-upgrade.md` 7,770B / a53c2ad498a6，2026-11-21 r1008B 本轮 .md 实拉；与 cc580 技能钉版本回滚/prompt registry 回滚异域——那些管资产版本，本条管基础设施架构迁移；与 rm r1006C 发布失败即停服衔接）
- **★无演练回滚计划的迁移=单程票：K8s 新 worker 架构 PVC 迅速写满，pod 无 shell 访问无法就地诊断修复，且未准备回滚方案——revert 回旧部署方式（Kamal）不是简单回滚，需要大量代码改动把 worker 架构重新适配回多租户模型**，恢复被拖数小时（事故全程 12–24h，前 6h 最重）。判据：**"能回滚"要在迁移前验证而非事故中现想**——架构级切换的回滚路径本身是一次开发任务，须文档化+演练；PVC/磁盘容量须按生产流量模式压测，"配了卷"≠"够用"；无 shell 的诊断死角要提前留观测/清理通道。
- **★事故诊断启发：短暂恢复后错误复发=资源问题而非代码 bug**（8:50 PM 短暂恢复、8:52 PM 复发 → 指向资源耗尽）；根因确认后**果断 revert 而非继续 debug 新架构**加速恢复。判据：**"好了一下又坏"是资源耗尽的签名**——代码 bug 通常稳定复现，资源问题随清理/重启短暂缓解又复发；止血的决策标准是恢复速度不是查清程度。
- **★配置路径无测试覆盖=迁移盲区：namespace 迁移中代码改动把某企业专属 worker 的 `trustedEnvironment` 误设 false → 沙箱禁 npm → 该客户 flow 全挂，且因主事故（PVC）吸引全部注意力，12 小时后才被发现**。判据：**信任级/沙箱开关这类配置路径必须有测试**（事后补了 trustedEnvironment 专项+沙箱执行+队列分发竞态等测试）；**大事故中次生故障会被主问题掩盖——定位主因后要重扫全部受影响面**，不能假设"只有一个问题"。
- **★爆炸半径控制两件套：高价值租户先迁先隔离**（企业专属 worker 提前 1–2 天迁到独立 namespace，共享层 PVC 事故未直接波及）；**无 canary=全量同时暴露**（新架构一次铺全部共享 worker，失去小 subset 先验机会）。恢复后全部失败执行从失败步重放、无永久数据丢失（重放能力兜底）。判据：**迁移顺序=风险排序**——先隔离最不能挂的，再灰度其余；canary 不是可选项是架构切换的标配。**提升层**：工作流（迁移回滚与灰度纪律）/ 可复用 Skill（事故诊断启发清单）。触发词：回滚计划先于迁移演练、架构 revert 需代码再适配、PVC 生产负载压测、无 shell 诊断死角、短暂恢复复发=资源签名、果断 revert 止血、trustedEnvironment 误设禁 npm、配置路径测试覆盖、次生故障被主因掩盖 12h、定位主因重扫受影响面、高价值租户先隔离、无 canary 全量暴露、失败步重放兜底。

## r1008C · AP canary 部署架构：DB 成员资格+Redis 缓存运行时切换 · 队列隔离但全局队列双消费安全 · 共享生产 DB 的 canary 无独立回滚（down migration 会删新代码写的数据）· canary 不是晋升通道（来源：activepieces.com/docs `handbook/engineering/playbooks/canary-deployment.md` 6,441B / f8ec0eae2c5d，2026-11-21 r1008C 本轮 .md 实拉；与 rm r1008B"无 canary=全量暴露"事故教训衔接——本条是平台实际 canary 机制；与 cc580 技能钉版本异域）
- **★路由与成员资格：全部流量进主 app，Fastify preHandler 的 canaryRoutingMiddleware 按 platformId 是否在 canary 名单决定进程内 HTTP 代理到 canary app（主 app 不再处理）**；名单存 DB（platform_plan.canary 布尔列）+Redis 缓存（canary-platform-ids），API 改旗标即失效缓存、下一请求生效免重启免重部署（取代跨服务同步 AP_CANARY_PLATFORM_IDS 环境变量）。判据：**灰度名单是数据不是配置**——DB+缓存失效让运行时增删灰度租户成为一次 API 调用；环境变量名单的跨服务同步是漂移源。
- **★队列隔离与双消费安全：canary 平台的 job 入 canaryWorkerJobs、仅 canary worker（AP_WORKER_GROUP_ID=canary，连 canary app 的 RPC 通道）消费，与主 worker  fleet 完全隔离；但全局队列（runsMetadata/system-job-queue）主与 canary 都消费——安全因为 BullMQ 保证每 job 恰被一个消费者处理**；Socket.IO 走 Redis adapter 跨实例广播，主 app 上的用户照样收到 canary 执行的实时更新，无需代理 WebSocket。判据：**"隔离"要分队列级与实例级**——执行队列按组隔离，元数据队列靠恰好一次语义共享；实时通道靠 pub/sub 总线而非请求路由，灰度不需要第二套 WebSocket 面。
- **★共享生产 DB 的三条硬约束：①canary 启动即跑 migration——每日构建 main 会让新 migration 跑在旧 fleet 之下，所以 canary 无独立日程/手动触发，由同一 CD gate 在审批后、fleet 部署前几分钟部署同一候选镜像；②gate 先检查 canary 尚缺的 migration 是否 breaking，是则失败（除非显式 skip_migration_check），且从检查到 fleet 部署全程持 promote-production 锁——canary 与 fleet 之间插不进别的 gate run 或回滚；③canary 无独立回滚：共享 DB 上跑 down migration 可能删掉新代码已写的数据，Cloud 回滚工作流不碰 canary 主机，回滚后 canary 保持新镜像直到下次部署**。**canary 不是晋升通道**——同一审批候选同一 run 先 canary 后 fleet，不存在"canary 验证完再手动晋升"。判据：**共享数据库的灰度，版本差只能存在于代码层不能存在于 schema 层**——migration 先行+锁串行+禁 down 是三件配套约束；"灰度环境随时可回滚"在共享 DB 下是错觉，回滚语义须按数据兼容方向重新定义（对照 rm r1008B 架构 revert 需再适配：回滚从来不是免费的）。**提升层**：工作流（灰度部署与 migration 串行纪律）/ 可复用 Skill（共享 DB 灰度约束清单）。触发词：preHandler 路由代理、platform_plan.canary DB 名单、Redis 缓存即时失效免重启、canaryWorkerJobs 组隔离、全局队列双消费 BullMQ 恰好一次、Socket.IO Redis adapter 免 WS 代理、共享 DB 启动即 migration、无每日 canary 构建、breaking migration 检查门、promote-production 锁串行、无 canary 独立回滚 down 删数据、回滚不碰 canary 主机、canary 非晋升通道。

## r1009A · 背景迁移的清理排期纪律：merge 即开清理工单，删代码 N+4、删 schema N+5，二者永不同 release（来源：activepieces.com/docs/handbook/engineering/playbooks/database-migration.md 7,088B / e62c4c37693d，2026-11-21 r1009A 实拉；逐串命中 `Remove the code in release N+4 or later` / `Drop the schema in release N+5 or later` / `Never remove the code and drop the schema in the same release` / `A Cloud rollback runs the previous image on the new schema and does not run down()` / `CI will fail if breaking, release, or down() are missing`）
- **背景迁移落地时就要规划它的拆除，不是"以后再说"**：背景迁移必然留下临时物——旧形状 fallback 读、双写、legacy 列/索引、backfill 完成前的特殊处理。**migration merge 当天即开清理工单**，指派给迁移作者，标题带迁移名+两个目标版本（如"Remove the piece_metadata.i18n fallback after BackfillPieceTranslation (code 0.97.0, column 0.98.0)"），正文逐个列出可删的符号+文件、链迁移 PR、从 PR 描述反向链工单。→ 判据：**没有排期的临时兼容代码就是永久代码**——清理义务在迁移合入时刻登记，不在"记得的时候"。
- **删代码在 N+4 或更晚，N 是迁移 release 字段的 minor**：支持窗口=最新五个 release（N 到 N+4），N+4 成为最新版时所有受支持版本都已带 backfill；**N+3 太早，因为那时 N-1 还在支持窗口内**。删代码 release 只发代码：移除 fallback/双写、从 entity 摘字段，并加一条**阻塞迁移，其 up() 只调 assertBackgroundMigrationComplete(...)**——跳版本安装的旧实例会在 boot 时先跑完 backfill 再对外服务（与 r533A catchup 机制同一守卫，这里用作清理门）。
- **删 schema 在 N+5 或更晚，且至少晚于删代码一个 release**：drop 列/表/索引同样用阻塞迁移+同一守卫，标 breaking=true；**drop 列是技术性 breaking change**，须打 breaking-change 标签并进 breaking-changes 文档。
- **绝不在同一 release 既删代码又删 schema**：Cloud 回滚=旧镜像跑在新 schema 上且**不执行 down()**——上一版必须已经能在没有该对象的情况下工作；若旧代码还读被删的列，回滚后每个触到它的请求都失败。（与 r1008C canary"无独立回滚"同一根因，本条给出正向排期解法：把"旧版不再依赖"做成一个独立 release 先行。）
- **迁移文件三字段 CI 强制**：breaking（drop 列/表或不可逆变换=true）、release（对齐 repo 根 package.json 的下一版本号）、down()（breaking=true 可免）——缺任一 CI 直接失败；**up/down 都要实际跑一遍验证**。PGlite（嵌入式 PG，单用户单连接）不支持 CREATE/DROP INDEX CONCURRENTLY：须按 DB_TYPE 条件分支（PGlite 走普通索引），用 CONCURRENTLY 时 migration 须 transaction=false。
- 提升层：工作流（迁移生命周期）/ 可复用 Skill（发布纪律）。触发词：背景迁移清理、N+4 删代码、N+5 删 schema、五 release 支持窗口、清理工单 merge 即开、永不同 release 删代码删 schema、回滚不跑 down、assertBackgroundMigrationComplete 清理门、breaking release down CI 三字段、PGlite CONCURRENTLY 分支。

## r1009B-1 · hotfix cherry-pick 门控：pick 镜像同跑全量门禁，三个自动化盲区官方明示须人工补（来源：activepieces.com/docs/handbook/engineering/playbooks/releases.md 9,747B / 87c687204c86，2026-11-21 r1009B 实拉；逐串命中 `The gate cherry-picks only those PRs, oldest first, onto the commit Cloud runs` / `No step checks that its candidate contains every picked PR, so check it before you approve that run` / `It does not check that the candidate contains every hotfix Cloud runs` / `Nothing is built again` / `The gate does not fall back to an older commit`）
- **无 release 分支，一切 merge main**：push main→staging 自动构建 version.sha.beta 并部署；Cloud gate 手动取 main tip（或 sha 指名），**staging 未部署该 commit（app+workers 两 check 未绿）run 直接停**——staging 绿是 gate 的硬前置，不是参考信号。
- **gate 不重建**：E2E matrix+upgrade test 跑在 staging 构建的**同一 beta 镜像**上（"Nothing is built again"）——测试对象=部署对象，杜绝"测的是 A 部署的是 B"；report job 把两个 commit status 发在候选 SHA 上；红 upgrade test 要区分"候选破坏"vs"升级前 setup 就失败"。
- **gate 不回退**：matrix 红→修 main 或 sha 显式指名旧 commit，**不自动 fallback 到旧候选**；更新的候选会取消仍在等审批的旧候选；approve job 只在全部 check 通过后启动。
- **hotfix=受控 cherry-pick**：hotfix_prs 填 PR 号列表→gate 只把那些 PR **oldest first** cherry-pick 到 Cloud 正在跑的 commit 上（hotfix/cloud/ 分支）→构建 version.sha.pick 镜像→**同样跑 E2E matrix+upgrade test**，审批与部署同常规；main 其余内容等下次全量 gate。停止条件四条：PR 未 merge main / 已在 Cloud / 不能干净 apply / **改动 migration**（allow_migrations 仅当该迁移不需要 Cloud 尚缺的东西）。
- **三个自动化盲区（官方明写，审批人义务）**：①**没有任何步骤校验候选包含全部 picked PR**——批准前自己核；②deploy job **不检查候选是否包含 Cloud 在跑的全部 hotfix**（只查 canary/fleet 镜像一致+cut 后 Cloud 未变）；③hotfix 部署不记 Linear release，下次全量 gate 补记。→ 判据：**自动化的校验清单要连"它不查什么"一起读**——盲区不是 bug 是设计取舍，补位动作必须写进人的审批 checklist。
- **canary/fleet 分叉的恢复是手动动作**：emergency-cloud-deploy 只部 fleet→下次 gate 因两镜像不同拒绝部署；恢复=从 mrsk/prod 手动 `kamal deploy --version <fleet-tag> --config-file=config/app-canary.yml --skip-push`（worker-canary.yml 同理）把 fleet 的 tag 补到 canary。（与 r1008C canary 架构分工：那条管共享 DB 三约束，本条管门控流程与分叉恢复。）
- 提升层：工作流（发布门控）/ 可复用 Skill（审批 checklist）。触发词：hotfix_prs、cherry-pick oldest first、pick 镜像、allow_migrations、staging 绿硬前置、gate 不重建、gate 不回退、新候选取消旧候选、三盲区人工补、picked PR 完整性自查、hotfix 包含性不查、Linear 补记、kamal 手动补 canary。

## r1009B-2 · 版本回填自动化闭环的机制与漂移盲区 + CDN 幂等发布（来源：同 r1009B-1 releases.md 87c687204c86；逐串命中 `one per tag so a hotfix never overwrites a pending base-release PR` / `pushed and created with the automated-PR token so CI runs on it` / `The job lives in the workflow definition at the dispatched ref` / `a 200 skips, a 404 publishes, anything else fails the run` / `already-published versions are never overwritten`；与 rm265 分工——那条管"版本单一真源+回填死线"原则与 0.85.2 实证，本条管回填自动化的具体机制、workflow 版本漂移盲区与幂等发布，增量>40%）
- **sync-version-to-main job 的四个机制细节**：每次成功 release 后跑；main 版本落后于 released base 才开 PR；①分支 automated/sync-main-<tag> **一 tag 一分支**——hotfix 的 sync PR 不会覆盖还在 pending 的 base-release sync PR；②用 **automated-PR token** push+创建——默认 GITHUB_TOKEN 造的 PR 不触发 CI，换专用 token 才能让 CI 跑在回填 PR 上；③PR 内容=package.json 设 base 版本+docker-compose.yml 镜像 pins 设完整 released tag（含后缀）；④**下次 release 前必须 merge**（承 rm265 死线原则）。
- **同一 job 顺带 breaking-changes-rollover**：把隐藏 unreleased 页上"在 released tag 时已存在"的条目搬到公开 Breaking Changes 页的 ## <version> 下——版本或 breaking 页任一需同步 PR 就开，都不需要则 no-op；两条发布路径（手动 self-hosted+周度）跑同一 rollover，保证条目归档到实际 shipped 的 tag 下。
- **workflow 版本漂移盲区**：job 定义存在于 **dispatched ref 的 workflow 文件**里——从"该 job 存在之前切出的旧分支"跑 release **不会开 sync PR**；此时须手动核 main 版本。→ 判据：**CI 自动化本身有版本**——老分支跑新流程会静默缺步骤，"从旧分支发版"要把"新自动化是否存在"列入检查。
- **CDN 幂等发布（embed-sdk 范式）**：**bump package.json version=整个发布手续**（无其他步骤）；check job 拿版本问 CDN：**200→skip（已存在不重发）/404→publish/其他状态→fail run**（网络/权限错误不当"不存在"）；daily schedule 兜底重试失败发布；**已发布版本永不覆盖**；失败通知 on-call 频道。→ 判据：**"版本 bump 即发布"成立的前提是存在性检查三态分明+不可变发布**——200/404 之外的状态必须失败而非猜测，覆盖已发布版本=消费端缓存与完整性全毁。
- 提升层：工作流（发布自动化）/ 工具（幂等发布）。触发词：sync-version-to-main、一 tag 一分支、automated-PR token 触发 CI、breaking-changes-rollover、no-op 条件、dispatched ref workflow 漂移、旧分支缺 sync job、bump 即发布、CDN 200 skip 404 publish、其他状态 fail、已发布永不覆盖、daily 兜底重试。

## r1011A · 安全默认的收紧会回溯改写存量：升级前先备登录态、平行环境验证、旧 provider 与存储残留（来源：docs.langflow.org/release-notes 38,760B `8ae3f7055b05`，2026-11-26 r1011A 本轮实拉逐串命中 `Official packages require authentication by default` / `LANGFLOW_AUTO_LOGIN=false` / `Set LANGFLOW_SUPERUSER_PASSWORD` / `Before upgrading an auto-login installation, prepare that account for password sign-in` / `Existing projects with unset authentication settings adopt that default at startup` / `startup also changes projects set to None to API-key authentication` / `Public A2A agent-card discovery remains available without credentials` / `in a new virtual environment or VM before upgrading your primary installation` / `Create backup flow before updating` / `An in-place package upgrade can retain incompatible optional providers from the old full installation` / `bundles` / `Chroma and Local DB components are removed`；与 rm 既有"破坏性判定/版本区间/回滚重发旧版"分工——那些管"这次改动破不破坏"，本条管"安全默认翻转如何回溯改写存量配置、以及升级前的四类迁移动作"）
- **★默认翻转的代价落在存量账号上：升级前先把登录方式备好**：1.13 起官方 Python 包、tagged 源码包、Docker 镜像**默认 `LANGFLOW_AUTO_LOGIN=false`**，必须先设 `LANGFLOW_SUPERUSER_PASSWORD` 才能以 `langflow`（或 `LANGFLOW_SUPERUSER`）登录；官方专门写了"Before upgrading an auto-login installation, prepare that account for password sign-in"与"已升级却登不进"的恢复路径。→ 判据：**安全加固的默认值会在升级那一刻把人挡在门外**——升级清单第一条是"新登录方式是否已可用"，不是"新功能是否好用"；没有恢复路径的默认收紧就是自锁。
- **★默认会回溯应用到既有资源，客户端配置必须同步换**：1.13.2 新项目默认 API-key 认证，且"**Existing projects with unset authentication settings adopt that default at startup**"；当 `AUTO_LOGIN=false` 时，"startup also changes projects set to `None` to API-key authentication"——**你没有改过的项目会在启动时被改**，既有 MCP 客户端必须按项目 MCP Server 页的新配置更新，否则升级后全断。→ 判据：**"我没动配置"不等于"配置没变"**——安全默认的迁移是发布方替你做的写操作；升级前要盘点"哪些外部消费者依赖旧认证方式"。
- **★发现面与执行面分级认证，不搞一刀切**：受保护 A2A 请求要带 flow owner 的 `x-api-key`，但"Public A2A agent-card discovery remains available without credentials"。→ 判据：**收紧执行面、保留发现面**——发现是路由前提，把发现也认证掉会让所有客户端先失联；分界面而非全封，才是可运营的安全默认。
- **★升级用平行环境验证，不在主实例上原地试**：官方推荐"installing new Langflow versions in a new virtual environment or VM before upgrading your primary installation"，导入 flows 在新版测试、组件升级前用 `Create backup flow before updating`、旧实例保持稳定可回退；改完再回导。→ 判据：**能回退的升级才是升级**——平行环境+flow 备份+旧实例保活是三个独立保险，缺一个都可能在破坏性变更上无路可退。
- **★原地包升级会留下不兼容的可选 provider，存储组件也会被移除**："An in-place package upgrade can retain incompatible optional providers from the old full installation"（官方解法=新环境用 `bundles` extra 装，保留数据库/加密密钥/文件/知识存储）；1.13 移除 Chroma/Local DB 组件，本地 Knowledge/Memory 改存 SQLite，须按"Upgrade Knowledge and Memory storage"迁移。→ 判据：**"升级包"与"升级数据"是两件事**——依赖残留靠新环境解决，存储迁移靠专门步骤解决；只换镜像不迁存储，等于把旧数据留在已删除的组件后面。
- **提升层**：工作流（升级协议四类迁移：账号/客户端配置/依赖/存储）/ 可复用 Skill（默认变更影响面评估）。触发词：AUTO_LOGIN 默认 false、先设 SUPERUSER_PASSWORD、升级即自锁、既有项目启动采纳默认、None 被改写、MCP 客户端同步配置、平行环境升级、Create backup flow、旧 provider 残留、bundles extra、Chroma 移 SQLite。

## r1011B · 环境晋级以 release 为事务：flows+connections+tables 同迁、凭据只落占位、预览要三态、只推已发布（来源：activepieces 官方 `admin-guide/guides/project-releases.md` 8,950B `9df6cebf48bd`，2026-11-26 r1011B 本轮 .md 实拉逐串命中 `sync flows, connections, and tables between different projects` / `New connections created during a release are placeholders and need to be reconnected with valid credentials after the release is applied` / `Flows Changes` `Connections Changes` `Tables Changes` / `New, updated, or deleted flows` / `Rollback` `Restore a previous release state` / `You can only push published flows to git` / `Write Project Release` / `Ensure the remote URL is in SSH format (not HTTPS)` / `ends with an endline` / `make sure it has an empty phrase`；与 rm 既有"回滚=重发旧快照、不删新版"及"发布提交重解析锁"分工——那些管发布态语义与提交纪律，本条管跨环境 release 的三资源事务边界与凭据占位）
- **★一个 release 迁的是三类资源，不是"flow 文件"**：官方定义"sync flows, connections, and tables between different projects"；预览必须同时列 **Flows Changes**（新增/更新/删除）、**Connections Changes**（新增/改名）、**Tables Changes**（新增/更新/删除）。→ 判据：**"部署=复制 flow"是漏项**——只搬流程不搬连接与表结构，等于交付一个缺依赖的执行体；晋级清单要按三资源逐项签字，删项尤其要看（它会带走生产在用的对象）。
- **★凭据不随发布搬运：新连接落地即占位，apply 后必须人工重连**：原文"New connections created during a release are placeholders and need to be reconnected with valid credentials after the release is applied"；Troubleshooting 也单列"Connection placeholders"。→ 判据：**发布是"结构迁移"，凭据是"环境本地状态"**——这是有意的安全默认（避免把 staging 密钥带进生产）；"发布成功"不等于"能跑"，apply 后第一件事是查连接占位并重连。
- **★三种来源与回滚语义**：Git（从连接仓库拉变更）/ Project（同实例跨项目复制）/ **Rollback（以历史 release 为源再应用一次，"Restore a previous release state"，同样可勾选变更子集）**；每个 release 记 `Name` / `Source` / `Imported At` / `Imported By`。→ 判据：**回滚也是一次正向发布**——它以旧状态为源重新 apply，不是"撤销按钮"；审计靠 source 字段区分"这是回滚还是新版本"。
- **★只有已发布的 flow 才出口**：原文"**You can only push published flows to git**"，Push Everything 也要求所选 flow 已发布。→ 判据：**未发布=未定稿，不允许离开平台**——出口面（Git）与发布面绑定，防止草稿流进仓库被当生产代码。
- **★发布是独立权限位，且被 plan 门控**：创建/管理 release 需要 **Write Project Release** 权限（与编辑 flow 分开）；Environments 功能要在项目设置里开启、且依赖实例套餐，未开启时连 Release 页都看不到。→ 判据：**"能改 flow"不等于"能发到生产"**——晋级权必须单独授予；功能不可见先查 plan/开关，不要当成 bug。
- **★Git 连接三检**：私钥必须格式正确（**结尾带换行**）且 **passphrase 为空**；remote URL 必须是 **SSH 格式，不是 HTTPS**；目标分支必须存在。→ 判据：**"Git 连不上"先查形状不查权限**——空口令、尾换行、SSH vs HTTPS 是三个静默失败点。
- **提升层**：工作流（环境晋级 release 协议）/ 可复用 Skill（发布前三资源清单）。触发词：flows connections tables 同迁、连接占位符需重连、三态预览新增更新删除、Git/Project/Rollback 三源、回滚也是正向发布、只推 published flows、Write Project Release 独立权限、Environments plan 门控、SSH 非 HTTPS、私钥尾换行空 passphrase。

## r1012B · 组件实例是"加入那一刻的快照"：平台升级不迁移已有 flow（来源：Langflow 官方 `concepts-components` 83,314B `704caa6e9790`，2026-11-27 r1012B 实拉逐串命中 `you create a detached copy of the component based on the information in the Langflow database` / `they don't synchronize with any updates that can occur when you upgrade your Langflow version` / `an individual instance of a component retains the version number and state from the moment you add it to a specific flow`；`detached copy` 全库 0 命中，与 rm r1011B "原地升级留不兼容 provider" 分工——那条讲运行时依赖，本条讲画布内实例的快照语义）
- **★加入即快照：flow 里的组件实例是 detached copy，不同步平台后续更新**：原文"**you create a detached copy ... they don't synchronize with any updates that can occur when you upgrade your Langflow version**"+"**retains the version number and state from the moment you add it to a specific flow**"。→ 判据：**升级平台≠升级存量流程**——旧 flow 仍跑旧组件版本；不要把"我升级了"当成"所有流程都修好了"。
- **★升级后的验收要按 flow 逐个过，不是按实例整体过**：因为每个 flow 保留自己那份副本与状态，同一组件的不同 flow 可能处在不同版本。→ 判据：**升级清单的粒度是"flow×组件实例"，不是"组件名"**——先列出含目标组件的 flow，再逐个确认是否要重建实例。
- **★要吃到新版本只能"重新加入/重建实例"，不能指望原地同步**：副本与主库脱钩，修改主库不影响已存在实例。→ 判据：**升级动作包含"重建"这一步**——迁移计划里写明"哪些 flow 需要删旧实例再拖新实例"，并配一次回归（类型/端口/参数默认值都可能变）。
- **提升层**：工作流（平台升级的存量盘点）/ 工具（升级验收清单）。触发词：detached copy、加入即快照、升级不同步已有 flow、实例版本冻结、按 flow×实例验收、重建实例才吃新版本。

## r1013C-1 · 发布不是冻结而是"切一份新草稿"：三态各有不可删项，导出永不含密钥（来源：Dify `build/version-control` 3,759B `474cde9e09ec`，2026-11-27 实拉；`Current Draft` 仅 1 处泛指、`Secret-type` 0 命中，与 wb-skill-authoring r1013A「发布即全局生效」分工——那条管技能引用方，本条管应用自身的版本三态）
- **★发布后系统会给你一份新草稿：Current Draft 与 Latest Version 是两份文件，不是同一份的两个状态**：原文"**Your draft becomes the new Latest Version, and you get a fresh draft to work in**"。→ 判据：**发布之后在草稿里继续改，线上不会变**——"我刚改的怎么没生效"多半是只存了草稿；反过来，发布瞬间的草稿内容才是线上，之前的草稿改动若没发布就永久留在旧草稿里。
- **★Restore 是"整份替换当前草稿"，不是合并**：原文"**This replaces your current draft completely. Make sure you don't have unsaved work**"。→ 判据：**回滚前先导出或提交草稿**；Restore 只是把旧版装回草稿，仍需 Publish 才上线（同 r1013A 技能回滚两步）。
- **★Current Draft 与 Latest Version 不可删，其余旧版可删**：原文"**You can't delete the Current Draft or Latest Version**"。→ 判据：**版本清理永远保留"线上那一版"**，所以清理不会造成"没有可回滚基线"；但被删的中间版本不可恢复，清理前把要留的命名并记 release notes。
- **★导出版本永不含 Secret 类型环境变量值**：原文"**Version exports never include the values of Secret-type environment variables**"。→ 判据：**跨环境迁移后必须手工补密钥**，且这正是安全设计——导出包可以当交付物传，但接收方要有一份"缺失密钥清单"，否则导入后是"能打开、跑不通"。
- **★版本历史默认被自动命名淹没，重要发布必须人命名 + 写 release notes**：可按"只看自己的 / 只看命名版本"过滤。→ 判据：**命名是版本可检索性的唯一手段**；不命名等于把回滚点交给时间戳猜。
- **提升层**：工作流（应用发布与回滚）/ 可复用 Skill（"发布前四项确认"）。触发词：Current Draft、Latest Version、发布后生成新草稿、Restore 整份替换、草稿与线上不可删、导出版本不含密钥、命名版本、release notes。

## r1014C · 导出的是草稿、导入会漏掉九类依赖、web 外观导入即上线（来源：Dify `workspace/export-import-apps` 5,803B `c40f2e00b870`，2026-12-01 实拉；`ifpkg` / `Export secret values` 全库 0 命中，与 r1013C「版本三态」分工——那条管站内发布，本条管跨实例搬运）
- **★Workflow/Chatflow/新 Agent 导出的是"当前草稿"，含未发布改动；要线上版得去版本历史导**：原文"**you export the current draft, including changes you haven't published**"；其它应用类型才导最新已发布配置。→ 判据：**"导一份线上备份"这个动作在 Workflow 上默认做不到**——必须先确认草稿=线上，或从版本历史导出；否则备份里躺着半成品，回滚时把半成品当基线。
- **★包里永远没有九类依赖，迁移清单只能照这张表建**：不含——已用集成（缺的可一键装）、**关联知识库**、Swagger API 与 MCP 工具、新 Agent/Agent 节点调用的 workflow 工具、Agent 文件系统里的持久文件（如在 Build 模式装的程序）、Service API key、模型与工具凭证、日志与标注、历史版本、Integration Triggers 订阅、workspace 联系人与 IM 连接（部分收件人会带，见下）。→ 判据：**导入成功≠能跑**；把这张表当迁移 checklist，逐项标"需重建/需重授权/可丢弃"。
- **★Secret 值默认不导出；勾选导出=明文写进包**：原文"**They're written into the app package as plain text, so anyone who has it can read them**"；而**从版本历史导出永不包含 secret**。→ 判据：**包要当密钥对待**才勾选；正常做法是留空，由接收方填，配一份"缺哪些 secret"的清单。
- **★导入更新已有应用：草稿被替换、用户仍看已发布版，但 Web 外观设置导入即生效、不需要发布**：原文"**Web app settings of the imported app, such as title, icon, and theme colors, reach your live web app as soon as you import, without publishing**"。→ 判据：**外观是唯一"绕过发布门"的部分**——导入前先确认包里的标题/图标/主题是给终端用户看的；否则测试包的占位图标会直接出现在线上。
- **★导入有版本门槛，且跨版本会丢 web 设置与图标**：1.19.0+ 导出只能导入 1.19.0+；1.18.x 导出可导入 1.18.0+；更低版本要解包只导 `app.yaml`，此时 web 设置与图标不带走、被当工具的 workflow 要预先建好。→ 判据：**迁移前先对齐版本号**；跨大版本的计划里必须写"外观重设 + workflow 工具预建"两步。
- **★Human Input 收件人只有"同实例同 workspace 的成员"能带过来，外部联系人永不带走**：导入后要逐个人工节点检查被标 not found 的收件人，发布前替换或移除。→ 判据：**迁移后最静默的失败是"审批发不出去"**，把它列进导入后的必检项，而不是等第一次人工介入才发现。
- **权限两道**：导出/导入需 Editor+；**导入含"被当工具调用的 workflow"的包需 Owner/Admin**（除非包来自本 workspace 且原工具还在）。→ 判据：把"包是否携带工具 workflow"写进交接单，否则接收方会卡在权限上。
- **提升层**：工作流（跨实例迁移）/ 可复用 Skill（"迁移九问"）。触发词：ifpkg、导出当前草稿、版本历史导出、九类依赖不带、Export secret values 明文、web 设置导入即生效、1.19.0 门槛、app.yaml、Human Input 收件人 not found、Owner/Admin 权限。

## r1023B · 发布门是"依赖闭包 + 配置校验"，排期只认已发布版本（来源：n8n Docs《Build and manage agents》23,787B / `40e2621e01fa`，2026-12-02 r1023B 本轮实拉；逐串命中 `n8n won't publish the agent until you publish every workflow it uses as a tool` / `If Publish is disabled, n8n lists the configuration items you need to resolve` / `Schedules run only against the published version of the agent`）
- **★发布前先关依赖闭包：被当作工具引用的 workflow 必须**先**发布，否则 agent 发不出去，且发布器会列出还差哪些**：原文 `If the agent uses workflows as tools, publish those workflows first. n8n won't publish the agent until you publish every workflow it uses as a tool, and names the workflows you still need to publish.`。→ 判据：**"我改了主对象"不等于"线上生效"**——依赖物还在旧版，主对象引用的仍是旧行为；发布顺序必须从叶子往根走（先工具、后编排者），并把"待发布清单"当成发布动作的一部分输出，而不是让人自己去猜。
- **★发布按钮被禁用时，原因是**配置校验**而不是权限：系统会列出必须先解决的配置项；同样地，Preview 被禁用说明草稿有配置错误**：原文 `If **Publish** is disabled, n8n lists the configuration items you need to resolve.` / `If **Preview** is disabled, the draft has configuration errors.`。→ 判据：**"发不出去"要分三类定位——权限不足、依赖未发、配置未过校验**；三类里只有第一类是找人，后两类都是自己改。把禁用一律当权限问题，会卡在等审批上白等。
- **★定时排期只跑**已发布**版本：改草稿不会影响下一次排期，排期面板显示下次运行时间、上次运行时间与上次结果**：原文 `Schedules run only against the published version of the agent`。→ 判据：**"编辑中"与"在跑"必须物理隔离**——草稿自动保存不构成上线；反过来说，发现线上行为没变，先查"改了但没发布"，而不是先怀疑排期坏了。
- **提升层**：工作流（发布顺序与门禁分类）/ 可复用 Skill（"待发布清单"作为交付物）。触发词：发布依赖闭包、workflow 作工具先发布、Publish 禁用列配置项、Preview 禁用=草稿有错、排期只跑已发布版、改了没生效先查发布。

## r1025B · 包是"结构可迁移、秘密与数据不迁移"：导入先整包校验、重复导入原地更新（来源：docs.n8n.io `build/manage-workflows/n8n-packages.md` 7,954B / `7707394ecfdf`，2026-12-02 r1025B 本轮 `.md` 实拉；逐串命中 `Credential secrets never travel` / `Data table rows never travel` / `a package isn't a full backup` / `n8n checks the whole package before it writes anything` / `Repeated imports update in place rather than creating duplicates` / `ignores any target project you pass`；与 r1014C Dify 迁移九类分工——那条管应用包缺哪些依赖，本条管 n8n 包的可迁移边界与导入语义）
- **★包里"结构全走、秘密与数据全不走"：凭证只带引用、数据表只带 schema、执行历史不带**：迁移项含 workflows（节点/连接/设置/发布态/归档态）、folders 层级、projects（名/描述/图标）、credential references（ID/名/类型 + **由表达式设置**的字段）、data table schemas、variables（名/类型/值，可排除）、tags、agents（定义/自定义工具/排期/技能/渠道设置）；**不迁移**：凭证密钥与**直接手填的值**（host、region）、data table 行、执行与执行历史、用户与成员角色、pinned data 与 workflow static data、版本历史、收藏标记、agent 渠道连接/会话/知识库文件。→ 判据：**"导入成功"只证明结构到了**——接收方必须按"密钥 + 手填配置 + 数据行 + 渠道连接"四类逐项补；用表达式引用的密钥能跟着走，直接写死的 host/region 反而不会，这两种配置要保持一致就得统一走表达式。
- **★包不是备份：`a package isn't a full backup`，缺的是执行数据与版本历史**：页面在"back up structure"一条里明说只能备份"重建所需的工作流与结构"。→ 判据：**要能"回到昨天那一版并带上运行证据"，包不够**——备份策略要分两层：结构用包（可 diff、可进流水线），状态与历史用平台自身的执行存储/导出；把包当唯一备份，事故复盘时会发现没有当时的输入输出。
- **★导入是"先整包校验、再一次性写入"，失败会一次列全所有阻塞项并非零退出**：原文 `n8n checks the whole package before it writes anything. If something would block the import, such as a workflow that uses a node type the target instance doesn't have, the command exits with a non-zero status and lists every problem it found at once.`。→ 判据：**校验通过前不会留下半成品**——这是可以放心重试的前提；CI 里把非零退出当硬门，别用"部分导入成功"安慰自己；缺节点类型这类问题必须在源侧降级（换成通用节点）或目标侧先装。
- **★重复导入是原地更新、不产生副本；项目包自带落点、忽略你传的目标项目**：`Repeated imports update in place rather than creating duplicates, so the same command works the first time and every time after`；三种形状里 **project package** `carries its own projects, so it decides where its contents land and ignores any target project you pass`；workflow/folder 包才落到你指定的 project/folder。→ 判据：**流水线可以幂等重跑**（同一命令推到 staging/prod 不炸副本），但**项目包不能用来"搬到指定项目"**——要控制落点就导 workflow 或 folder 包；混装 workflows/agents/folders 可以，混装 project 不行。
- **提升层**：工作流（跨实例迁移与备份分层）/ 可复用 Skill（"迁移四类补齐清单""落点由包形状决定"）。触发词：n8np、Credential secrets never travel、表达式字段才走、data table 只带 schema、不是完整备份、整包校验再写、非零退出列全部问题、重复导入原地更新、project package 忽略目标项目、混装限制。

## r1025C · 导入的写序与发布后序、凭证严格分层、无事务无回滚、尺寸与 schema 冲突策略（来源：docs.n8n.io `n8n-packages/how-import-works.md` 29,753B / `29b1ee790455` + `limits-and-permissions.md` 13,926B / `44db57d5d14c`，2026-12-02 r1025C 本轮 `.md` 实拉；逐串命中 `tags → folders → credentials → data tables → workflows → variables → publish` / `The tiers are strict, not a scoring system` / `never published, whatever the publishing policy says` / `There's no rollback` / `N8N_PAYLOAD_SIZE_MAX` / `removed and added again`；与 r1025B 包边界分工——那条管"什么会走"，本条管"落地顺序、匹配与失败面"）
- **★写序固定为 tags → folders → credentials → data tables → workflows → variables → publish，发布是最后单独一遍且按依赖图后序**：tags 先因为打标签属于写工作流的一部分；variables 最后因为**覆盖变量是唯一会改既有数据的步骤**，且 `$vars` 是运行时按名解析、前面没人读它；发布必须在所有项目写完后单独跑，且**按子工作流图叶子先发布，依赖环里的放最后**。→ 判据：**"工作流导进来了但没上线"要按这个顺序定位**——发布失败多半是它引用的子流程还没发；变量值在导入过程中不会被任何节点读到，别把"导入期间变量没生效"当 bug。
- **★凭证匹配是严格分层不是打分：项目自有 > 共享 > 全局，前一层有就完全不看后一层**；同层取最近更新，时间相同取最小 ID；**读不到的凭证在任何模式下都不是候选**（`id-only` 也一样）。→ 判据：**"ID 一样却没匹配上"= 你没有读权限**，不是匹配算法坏了；跨项目复用同一凭证时，若目标项目自己有一份同类型，它会赢，共享的那份不会被考虑。
- **★占位凭证（create-stub）的工作流永远不会被发布，不论发布策略怎么写**：解析不到的引用会建一个空凭证，工作流能导入，凭证记在 `credentials.stubbed`；`create-with-values` 只有在包里确证带全源凭证数据时才 `seeded`，否则 `incomplete` 且不发布。→ 判据：**批量迁移后必查 `stubbed`/`incomplete` 两张清单**——"导入成功"与"已上线"之间隔着"凭证填好"这一步；这也解释了"发布按钮灰着但不报权限错"。
- **★导入没有事务、没有回滚："拒绝就不写"只覆盖它能预判的问题**：原文 `n8n has no database transaction around an import... If something unexpected goes wrong while an import is being written, such as a dropped database connection, whatever was already written stays on the instance, and there's no cleanup afterward.`。→ 判据：**不能把导入当原子操作**——大批量导入前先做一次可丢弃的 dry run 到临时项目；写入阶段断连后必须能列出"已写了哪些"，靠 audit 事件（`n8n.audit.n8n-package.import.success/failed`）而不是靠猜。
- **★尺寸限制四件套，但真正先撞的是 16 MiB 上传上限**：解压总量 300 MiB（`N8N_IMPORT_MAX_UNCOMPRESSED_BYTES`）、单文件 5 MiB、条目 5000、路径 1024 字符；而 `N8N_PAYLOAD_SIZE_MAX` 默认 **16 MiB 且针对压缩包**，页面明说 `it's usually the one you hit first... Raising the import limits on their own changes nothing`。→ 判据：**大包报错先调上传上限，再谈解压上限**；另外 archive 形状也有硬校验（manifest.json 必须是第一个文件、路径只能 ASCII 字母数字 `._/-`、拒绝软/硬链接），非 ASCII 文件名会整包被拒。
- **★schema 冲突策略的默认值是"拒绝"不是"补齐"，overwrite 会做破坏性变更**：`keep-existing`（默认）遇到包里有的列在目标缺失或类型不同就拒绝，目标多出的列反而没事；`fail` 连"目标多列"也拒；`overwrite` 会加/改名/**删列/改类型（破坏性）**/重排并改表名；`overwrite-non-destructive` 遇破坏性变更整体停写并报告。**2.44.0 之前导出的包不带列 ID，改名列会被当成"删掉再加"，从而算破坏性变更**。→ 判据：**"只是改了个列名"在旧包里等于删数据**——跨版本迁移前先确认包版本；默认策略下"缺一列"是硬失败，逼你先对齐 schema 再导。
- **★标签按 ID 匹配、更新时包里的列表"替换"目标标签（空列表也会清空）；变量按名匹配，且不允许同包多值**：tag 冲突分 rename drift（ID 同、名不同）与 name collision（ID 不同、名相同），`rename` 策略能处理两者，但"漂移后的新名又被第三个标签占用"仍会拒；更新工作流时 `the package's tag list replaces the target workflow's tags with exactly that list, and that includes an empty list`，要保留目标标签必须导出时 `--include-tags=false`。变量没有可移植 ID，按名在项目→全局解析；`overwrite` 策略下**同一变量在包内多个项目取值不同会被拒绝**（不允许最后写入者胜）。→ 判据：**"导入后标签没了"通常是包里带了空列表**；**"变量没覆盖"先看是不是同名但作用域不同**——项目级优先于全局，跟运行时解析顺序一致。
- **提升层**：工作流（迁移落地顺序、发布依赖图、dry run 与断点识别）/ 可复用 Skill（"导入后四张清单：stubbed 凭证 / incomplete 凭证 / 被拒 schema 列 / 被替换标签"）。触发词：写序 tags folders credentials data tables workflows variables publish、发布后序叶子先、环最后、凭证严格分层、读不到不是候选、create-stub 永不发布、credentials.stubbed、无事务无回滚、N8N_PAYLOAD_SIZE_MAX 16MiB、解压 300MiB、5000 条目、ASCII 路径、keep-existing 缺列即拒、overwrite 删列、旧包改名列=删加、tag 列表替换、include-tags=false、变量按名匹配、多值冲突拒。

## r1026B · 设置变更不在版本历史里却自动上生产 · 恢复是先存档再替换 · partial/failed 两态（来源：docs.n8n.io `build/understand-workflows/save-and-publish-workflows.md` 10,436B / `37220f2ac613`、`build/manage-workflows/view-change-history.md` 4,529B / `9fd013b6d61d`，2026-12-02 r1026B 轮实拉；逐串命中 `Changes to workflow settings do not create a new version` / `n8n will re-publish the version without requiring you to take any action` / `n8n saves the latest version before restoring` / `Restoring lets you work on a version without affecting the production execution` / `at least one trigger failed to activate` / `the published version stays set`；与 r526C 分工——那条管"增量激活本身"，本条管"状态怎么读、设置为什么不进历史"）
- **★设置变更是唯一"既不可审计、又立即上生产"的通道**：原文两句合起来才是完整事实——`Changes to workflow settings do not create a new version`（时区、错误工作流、执行顺序等**不产生版本**）+ `If you only update workflow settings, n8n will re-publish the version without requiring you to take any action`（**自动重新发布，不需要点 Publish**）。→ 判据：**"版本历史干净"不等于"线上没变"**——排障时先问"最近改过设置吗"；变更记录要把"设置变更"单列一栏，否则出了事故只能看到一串无关的代码版本；多人协作时这条通道没有任何审批闸门。
- **★restore 是"先存档再替换草稿"，不是回滚生产**：原文 `n8n saves the latest version before restoring`（恢复前先把当前版本存成新版本，所以误恢复可再恢复回去）+ `Restoring lets you work on a version without affecting the production execution`（只改编辑器，**线上仍跑已发布版本**，要显式 publish 才生效）。保留期分档：**最近 24 小时所有用户可见 / 最近 5 天 Cloud Pro / 全量历史 Enterprise**；**命名版本永不被自动清理**（`n8n never prunes named versions automatically`）。→ 判据：**"我恢复了怎么线上没变"是设计不是 bug**；应急回滚路径要写"restore → 验 → publish"三步，别把 restore 当 rollback 汇报；长期留存的里程碑版本必须命名。
- **★partial 与 failed 是两种"没完全成功但发布状态不同"的结局**：`Published, partial`=新版本已发布，但**至少一个触发器激活失败**（如连接的应用不可用），**已激活的触发器继续跑，n8n 不会因此撤下发布**，悬停看失败项、再发布一次重试；`Failed to publish`=**没有任何触发器激活**，工作流没在跑，但**已发布的旧版本仍然保留**，可重试。另两态同样是诊断入口：`Published, invalid changes`=改动里没有任何需要发布的触发器；`Published, error`=最近改动有错需先修。→ 判据：**"发布了"要问是哪种发布**——partial 是"半个线上"，监控要按触发器逐个验活，不能只看按钮变绿；failed 时旧版本还在跑，先确认线上是哪一版再决定是否重试。
- **提升层**：工作流（发布状态判读、回滚三步、设置变更单独审计）/ 可复用 Skill（"发布后按触发器逐项验活"清单）。触发词：settings 不产生版本、改设置自动重发布、版本历史干净线上已变、restore 不影响生产、先存档再恢复、24 小时 5 天全量、命名版本不清理、Published partial、触发器激活失败不撤发布、Failed to publish 保留旧版本、invalid changes、published error。

## r1035A · 发布是异步两段式：`success` 只证明"版本写进去了"，上线要看 `publicationStatus`（来源：docs.n8n.io `connect/connect-to-n8n-mcp-server/mcp-server-tools-reference.md#publish_workflow` 318,536B / `accbdb1fd115`，2026-12-02 r1035A 一手 `.md` 实拉；逐串命中 `success is true only when publicationStatus.status is "published" and the requested version is live` / `polls get_workflow_details and check workflow.publicationStatus before you report the workflow as live` / `waits up to five seconds ... If activation doesn't finish in that time, the response has success: false and publicationStatus.status is "in_progress"` / `In multi-main mode, publish_workflow can return success: true before the leader registers the triggers` / `Another publication replaced this request` / `review_required`）
- **★发布拆成"写版本"与"激活触发器"两段，调用返回只覆盖第一段**：`publish_workflow` 从当前草案生成 active version；2.50+ 在启用发布服务时最多等 5 秒让触发器激活，**超时则 `success:false` + `publicationStatus.status:"in_progress"`**，官方要求此时**轮询 `get_workflow_details` 看 `workflow.publicationStatus` 再对外报"已上线"**。→ 判据：**"发布接口成功"与"线上已生效"是两个断言**；报告口径只认 `publicationStatus.status === "published"` 且请求版本为 live，`in_progress` 一律写成"发布中"。
- **★`success:true` 在两种配置下会骗人**：① `N8N_USE_WORKFLOW_PUBLICATION_SERVICE=false` 时响应里**没有** `publicationStatus`，成功只代表调用被接受；② 多主模式下可以在 leader 尚未注册触发器时就返回 `success:true`。→ 判据：**没有 `publicationStatus` 字段就不能声称已激活**；多主环境要把"触发器注册"当成独立观测项（看执行是否真的被触发），而不是信返回值。
- **★并发发布是 last-writer-wins，收到"被替换"要重读状态而不是重试**：错误文案为 `Another publication replaced this request. Check the current workflow publication status.`。→ 判据：**两个发布动作竞争同一工作流时，先发的那次不算失败也不算成功**——重新读 `get_workflow_details` 确认当前 activeVersionId，再决定补发哪一版；重试会再制造一次覆盖。
- **★评审门禁在发布接口之外，`publish` 自己提交不了评审**：策略开启时无 approved review 的版本被拒，返回 `reason: "review_pending" | "changes_requested" | "review_required"` + 待审 `versionId`；该规则对 owner/admin 同样生效，个人空间工作流不适用。→ 判据：**把 `reason` 映射成"该找谁做什么"**（等审/改后重提/先去编辑器提交评审），而不是笼统报"发布失败"。
- **提升层**：工作流（发布完成判定与并发口径）/ 工具（发布 API 语义）。触发词：publicationStatus、in_progress、轮询 get_workflow_details、多主提前 success、publication replaced、review_required、versionId 待审、发布不等于上线。

## r1036B · "存下"不等于"生效"：写入直接发布快照，需运行时的操作要等应用完成才报成功（来源：docs.openclaw.ai `gateway/configuration/hot-reload.md` 44,317B / `9697f548b005`，2026-12-02 r1036B 一手 `.md` 实拉；逐串命中 `Writes made through the running Gateway publish their committed snapshot directly to the reload owner` / `do not wait for a file-watcher event or its debounce window` / `keep reading the last successfully applied snapshot until the replacement transaction commits` / `wait for runtime application before reporting success` / `returns `UNAVAILABLE` with recovery guidance instead of reporting the agent change as ready` / `Inspect `config.get` before retrying a saved mutation`）
- **★写入路径与文件编辑路径的时延不同，但都以"事务提交"为界**：通过运行中的 Gateway 写配置，**直接把已提交快照发布给 reload owner，不等 watcher 事件或 debounce**；日志记录被接受的 revision 与来源（Gateway 写入 / 文件编辑）。而 **runtime 消费者在替换事务提交前一直读上一份成功应用的快照**。→ 判据：**"我写完了"与"它已经在用新的"是两件事**；判断生效看 revision 与提交，不看代码返回。
- **★要"运行时就绪"的操作，必须等应用完成才回成功**：`agents.create` / `update` / `delete` 等方法**等运行时应用后才报成功**，成功后客户端才能立刻建会话或读名单；**配置已保存但无法应用时（包括 reload 关闭），返回 `UNAVAILABLE` 并给恢复指引，而不是报"已就绪"**。→ 判据：**"保存成功"不能当"变更已生效"报给用户**；重试一次保存过的变更前，先 `config.get` 看活跃 revision，否则会重复叠加。
- **★后到的可热重载写不会抹掉已提交的重启需求**：重启需求被提交后，即使后来又来了能热重载的写入，**该重启需求在其应用前仍然成立**。→ 判据：**别用"后面又改了一次"推断"不用重启了"**——重启需求的账是独立的。
- **提升层**：工作流（变更生命周期）/ 工具（生效判据）。触发词：publish committed snapshot、不等 debounce、last successfully applied、UNAVAILABLE、变更已保存但没应用、config.get 再重试、重启需求不被覆盖。

## r1036C · "关掉热重载"不等于不再读配置；要不要重启由最长匹配前缀决定（来源：docs.openclaw.ai `gateway/configuration/hot-reload.md` 44,317B / `9697f548b005`，2026-12-02 r1036C 一手 `.md` 实拉；逐串命中 `Keeps watching and validating config` / `Passive runtime changes wait for a manual restart; explicit plugin lifecycle actions still apply` / `Reload planning classifies each changed path as one of three outcomes` / `The longest matching config prefix determines the outcome` / `a path that matches no rule defaults to a Gateway restart`）
- **★`off` 模式是"不自动应用"，不是"不监视"**：`off` 下**仍持续监视并校验配置**；**被动运行时变更要等手动重启**，而**显式插件生命周期动作仍然生效**。→ 判据：**"我关了热重载"不等于"改配置没风险"**——校验照旧会拒；也不等于"所有变更都要重启"，显式的 reload 动作仍会执行。
- **★每个变更路径的处置是三选一，且按"最长匹配前缀"判**：`restart`（重启进程）/ `hot`（保持进程、可能重启所属子系统如 channel 或 cron）/ `none`（只更新运行时快照，后续读取自然看到新值）。**插件提供的规则只在该插件加载时生效；匹配不到任何规则的路径默认按重启处理**。→ 判据：**默认是保守的"要重启"**——想少重启就得有更长的具体规则；"它应该能热更"不能当判据。
- **★旧模式名会被迁移，别按老文档调**：`hot` 与 `restart` 已退役，`doctor --fix` 把两者映射到 `hybrid`；reload debounce 不再可配。→ 判据：**配置里写老模式名不会报错，但语义已被改写**——升级后要回看实际模式。
- **提升层**：工作流（变更处置判定）/ 工具（reload 模式语义）。触发词：reload off 仍监视、被动变更等重启、显式插件动作仍生效、restart/hot/none、最长前缀、无规则默认重启、hot/restart 退役。

## r1037A · 更新的"欠账步骤"：影响后续体验但不影响新版本运行的失败，记欠账+告警+exit 0，由下一次同类动作结算（来源：docs.openclaw.ai `cli/update/how-updates-run.md` 152,717B / `2a9c71015c8a`，2026-12-02 r1037A 本轮 `.md` 实拉；逐串命中 `records the step as owed, with its reason, prints it as a warning, and exits 0` / `Four steps can be owed` / `are never owed` / `A failed or rolled-back update owes nothing` / `Gateway startup does not retry owed steps`）
- **★"欠账"是第四种结局，不是成功也不是失败**：后续步骤失败但新版本仍能跑时，更新把它记为 **owed（带原因）**、打 warning、**exit 0**；`--json` 里它是 advisory step，`run` 记录里列出欠账项。**只有四类可欠**：`shell-completion`（补全缓存/档案没刷新）、`service-definition`（服务安装器失败、继续用旧定义，或刷新后定义仍指向更新目录之外）、`plugin-convergence`（核心更新时插件同步/更新/修复在"发布任何插件记录或配置变更之前"抛错，且本次替换的每个插件包都已被还原）、`post-plugin-doctor`（Doctor 跑完后在它周围失败、而 Doctor 自身没报错）。**四类永不欠账、仍阻断完成**：必需的数据库迁移、被拒或非法的配置、Doctor 拒绝、Gateway 就绪。**失败或已回滚的更新一条都不欠**——包括它在失败前已经记下的那些。
- **★欠账必须由"同类动作"结算，否则会永远挂着**：下一次 `openclaw update` 会再刷一次 shell completion（**即使 core 已是最新、此时不提示**）；`service-definition` **只有本次更新自己刷新了服务定义才结算**，否则继续欠着并重复告警；`plugin-convergence` 由下一次 update 重跑并在收敛完成时结算，**因"更新期间配置变了"而推迟的收敛不结算任何插件步骤**；`post-plugin-doctor` 只在"本次确实改了插件且自己的 Doctor 跑完"时结算，不改插件就不跑 full Doctor、步骤继续欠着；`openclaw update repair` 不跑服务安装器，但会在 Doctor 维护后按"托管定义指向活动安装或无托管服务"结算 service 步，并因其跑 full Doctor + 插件收敛而结算后两步；**repair 发现健康 Gateway 并跳过 finalization 时，欠账原样不动**；**Gateway 启动不重试欠账步骤**。
- → 判据：**"更新成功了"要和"欠账清零了"分开看**——exit 0 只说明新版本能跑；把欠账当成功会留下"补全没刷新/服务定义还指向旧目录"的慢性问题。反过来，**不能因为某步失败就整批回滚**——只有"无法证明留下了什么"的中间态才必须失败（见下条整批还原）。**提升层**：工作流（四类可欠/四类不可欠、结算时机）/ 可复用 Skill（"降级要留账，账要有人结"）。

## r1037A · 自动回滚的前提是"可验证的未变"，不是"手里有备份"：未知状态永不算 schema-neutral（来源：同上 `cli/update/how-updates-run.md`，逐串命中 `Automatic rollback requires that retained package, its pre-update verification, unchanged config content since the activation Doctor pass` / `unknown state never counts as schema-neutral` / `rollback-state-unverified` / `Restoring an older package alone is not proof that the service can safely start` / `Operator edits made after activation block restoration`）
- **★回滚要过四道证据，缺一道就拒**：① **保留的旧包**及其 **pre-update 校验**；② **配置内容自"激活 Doctor 通过"以来未变**——Doctor 必须消费过抓取的 pre-update 配置，且当前文件要匹配它报告的输出，回滚时还要持配置写锁并**重校哈希**；③ **既有的 shared 与受影响 per-agent SQLite `user_version` 兼容**；④ **激活期间新建的库**只有在"新安装为该库类型支持的 schema 版本"时才算 schema-neutral。**缺失的旧库、或落在外来版本上的新库，都会阻断回滚并报 `rollback-state-unverified`；未知或不兼容永不算 schema-neutral**。
- **★操作者在激活后的编辑会阻断回滚，失败本身也不授权重启新版**：激活后（含 Doctor 读配置前、或它最后一次写之后）的人工改动会让恢复被拒，下一次动作会点名被改的配置文件；`$include` 的分离文件必须保持激活前内容；主配置由新版 Doctor 迁移**不**阻断回滚。回滚失败时保留包与服务恢复诊断；`state-migrated-no-rollback` 表示状态已迁移、只能保留现状向前修。
- → 判据：**"有备份"只是材料，"能证明没变"才是回滚许可**——把"备份存在"当"可以回滚"，会在库已被新版迁移后把旧包硬装回去，得到一个读不了库的服务。**提升层**：工作流（回滚四道证据与拒绝语义）/ 工具（配置哈希、`user_version`、`rollback-state-unverified`）/ 可复用 Skill（"回滚是证据动作，不是复制动作"）。触发词：owed step、欠账、exit 0 带 warning、四类可欠、失败不欠、repair 结算、回滚四证据、配置未变、user_version 兼容、rollback-state-unverified、未知不算中性。

## r1037B · 异步接管的退出码必须说"受理"而不是"完成"：exit 75；而停服务会顺手杀掉调用它的 shell（来源：docs.openclaw.ai `cli/update/how-updates-run.md` 152,717B / `2a9c71015c8a`，2026-12-02 r1037B 本轮重新实拉；逐串命中 `exits with code \`75\` (\`EX_TEMPFAIL\`)` / `The detached helper remains the settlement authority` / `it does not create an update failure report` / `stopping the service can terminate the surrounding exec shell (SIGTERM or exit 143), including commands chained after the update` / `\`--no-restart\` does not authorize stopping the agent's Gateway`）
- **★exit 75 = "活已受理"，不是"活已干完"**：agent 在 systemd user service 或 macOS LaunchAgent 里跑 `openclaw update` 时，CLI 先把更新交给同一个托管服务 helper，**打印 helper 日志路径与 update status / gateway health 后续命令，然后退出**；这个退出是"确认交接"，**退出码 75（`EX_TEMPFAIL`）**，就是为了让脚本**不能把"已受理的后台工作"误当成"更新已完成"**。**detached helper 才是结算权威**；交接在 candidate admission 阶段被受理时，**本地 staging 清理后仍保留 pending 结果，且不生成"更新失败"报告**。
- **★停服务会杀掉调用它的 exec shell：SIGTERM / exit 143，连在 update 后面的命令一起死**：因此 **stdout 要保持连到 agent**，后续步骤必须用打印出来的命令去查，而不是 `update && next-step` 串在一条会被杀的 shell 里；**`--no-restart` 不授权停掉 agent 自己的 Gateway**；纯终端更新保持同步。
- → 判据：**异步命令的退出码是契约的一部分**——用 0 表示"已受理"会让 CI/脚本立刻去读还没写的状态；用非零表示失败又会让它误重试。**"受理/进行中/完成/失败"要四个可区分信号**。**提升层**：工作流（交接后如何取结果）/ 工具（exit 75 与信号语义）/ 可复用 Skill（"异步要交票，不要交结果"）。触发词：EX_TEMPFAIL、exit 75、受理不是完成、detached helper 结算、pending 不是失败、SIGTERM 143、链式命令被杀、--no-restart 不停 Gateway。

## r1037C · 只有"不可用"能回落，"不合格"绝不能回落：插件通道回退的两分法（来源：docs.openclaw.ai `cli/update/how-updates-run.md` 152,717B / `2a9c71015c8a`，2026-12-02 r1037C 本轮重新实拉；逐串命中 `ClawHub plugins on the beta channel try their own \`@beta\` tag` / `reports a warning naming the requested and used targets` / `Integrity, compatibility, trust, install-policy, and capability-consent failures do not trigger fallback` / `Availability fallback warnings do not fail the core update`）
- **★回落只对"拿不到"开放，对"不合格"关闭**：beta 通道上，ClawHub 插件先试自己的 `@beta` 标签；**该 release 不可用才回落 default/latest**，并**告警点名"请求的 target"与"实际用的 target"**。而**完整性、兼容性、信任、安装策略、能力同意这五类失败一律不触发回落**——它们说明"这个包不该装"，不是"这个包没拿到"。**可用性回落只出 warning，不失败核心更新**；npm 侧同理，按 `beta` 与 `latest` 两个 dist-tag 做语义版本取最新，装的是被检视的确切版本，同时保留所选标签供后续更新。
- **★extended-stable 的插件一致性从"已装核心"推导，不去猜同名 selector**：默认/`latest` 意图下，**不查插件 `@extended-stable`、也不回落 npm `latest`，而是按已安装 core 的版本推出包版本**；超出该资格的 pin、显式非 `latest` 标签、第三方包、自定义 ClawHub registry 保持原意图；当前命令显式给出的 selector 优先。
- → 判据：**"回退到能用的版本"与"绕过校验装上一个坏包"只差一条规则**——把五类"不合格"也纳入回落，等于用可用性掩盖供应链问题。**回落必须留痕（requested vs used）**，否则事后无法解释"为什么装的是旧版"。**提升层**：工具（通道回落矩阵）/ 工作流（降级告警与放行边界）/ 可复用 Skill（"不可用可退，不合格不可退"）。触发词：@beta 回落、requested vs used、五类不回落、完整性/兼容/信任/策略/能力同意、可用性只 warning、语义版本取最新、extended-stable 从核心推导。

## r1037C · 制品完整性不符就"中止这一件"，不是警告后照装（来源：同上 `how-updates-run.md`，逐串命中 `resolves to an artifact whose integrity differs from the stored install record` / `aborts that plugin artifact update instead of installing it` / `Reinstall or update the plugin explicitly only after verifying you trust the new artifact`）
- **★integrity 不符是"停这一件"，不是"整体失败"也不是"继续装"**：精确 pin 的 npm 插件更新解析出的 artifact，**其完整性若与存储的 install record 不符，`openclaw update` 会中止该插件的制品更新，而不是安装它**；处理方式是**先确认你信任这个新 artifact，再显式重装或更新该插件**。同一层还有一条边界：**已是最新的 runtime 插件原地保留，no-op 的启动修复不会重装包、也不让迁移检查点失效**。
- → 判据：**完整性是"同一性"问题，不是"可用性"问题**——包名与版本对得上不代表字节对得上；把它降级成 warning 就等于允许供应链替换。**粒度也要对**：坏的是一个插件就只中止那一个，不能连带核心更新失败，也不能静默换成别的版本。**提升层**：工具（integrity 比对与中止）/ 工作流（显式重装的前置确认）/ 可复用 Skill（"同一性校验失败一律停件"）。触发词：integrity differs、abort artifact update、不装、显式重装前先信任、no-op 不重装、迁移检查点不失效。

## r1038A · 先装到临时前缀、验完再整体换入：staged install 的三个闸（来源：docs.openclaw.ai `cli/update/how-updates-run.md` 152,717B / `2a9c71015c8a`，2026-12-02 r1038A 本轮重新实拉；逐串命中 `npm global installs use a staged install` / `lets the staged package validate the host Node version during \`preinstall\`` / `A packed completion guard stays outside that inventory until \`preinstall\` succeeds` / `the updater approves only the staged OpenClaw package's lifecycle; transitive dependency scripts remain blocked`）
- **★全局安装不要直接往真实前缀里写**：npm 全局安装走 **staged install**——新包先装进**临时 npm prefix**，在其中让包自己于 `preinstall` 校验 **host Node 版本**，并在那里**校验打包后的 `dist` 清单**；通过后才把**干净的包树整体换入**真实全局前缀。**校验失败时，post-update doctor、plugin sync、restart 都不从这棵可疑的树里跑**。
- **★两个容易被跳过的闸**：① **`packed completion guard` 留在 `dist` 清单之外，直到 `preinstall` 成功**——这样"跳过 lifecycle scripts"的包管理器也会在激活前停住；② **npm 12+ 只批准 staged 的 OpenClaw 包自身 lifecycle，传递依赖的脚本仍被阻止**。→ 判据：**安装器的校验必须发生在"被安装物"内部（它自己的 preinstall），而不是外面的包装脚本里**，否则换一台机器/换一个包管理器就失效；**"跳过脚本"不是加速选项，是必须被哨兵挡住的旁路**。**提升层**：工具（staged prefix + guard）/ 工作流（换入前校验）/ 可复用 Skill（"先验后换，失败不落可疑树"）。触发词：staged install、临时 npm prefix、preinstall 校验、dist 清单、packed completion guard、npm 12 只批自身 lifecycle、传递依赖脚本阻断。

## r1038A · 原子交换 + `previous` 命名 + 四步结算：让"任意瞬间"都有一个完整包（来源：同上；逐串命中 `one atomic exchange (\`renameat2\` with \`RENAME_EXCHANGE\` on Linux, \`renamex_np\` with \`RENAME_SWAP\` on macOS)` / `the package path names a complete package at every instant` / `gives the candidate the name \`previous\` inside the journal's recovery directory, and exchanges that name with the package path` / `return the candidate to its own name, abort the publication, and remove its recovery directory`）
- **★换目录必须是"一次原子交换"，不能删了再拷**：macOS 与 Linux 都走一次 atomic exchange（Linux `renameat2` + `RENAME_EXCHANGE`，macOS `renamex_np` + `RENAME_SWAP`），于是**包路径在任意瞬间都指向一个完整包**——即使 updater、其托管 helper 或整台机器在中间死掉。update 结果的 `package-swap` 步骤会直接写 `published by an atomic exchange`。
- **★候选先改名到 `previous`，再交换；结算按"认领租约→还名→中止→删目录"**：POSIX npm 更新先记 **publish intent**，把候选放进 journal 恢复目录并命名为 **`previous`**，再与包路径交换——新包装好、旧包在 `previous`，所有恢复读者都按这个约定找。若 updater 死在这两步之间：**旧包继续服务、候选在 `previous` 等待、intent 仍在 journal**；下一次 update / `update repair` **先结算**：**认领安装 lease（只有被杀进程都已退出才成功）→ 把候选还回自己的名字 → 中止 publication → 删除恢复目录**，**旧包与它的启动器一律不动**，并记 `package-publication-recovery` warning。
- → 判据：**"要么旧、要么新，不能半新半旧"要靠交换语义保证，不能靠拷贝顺序**；**"恢复"不是"继续装"，而是把候选退回、把 publication 作废**——把半成品继续推完，等于把一次中断变成一次未验证发布。**提升层**：工具（原子交换、journal/intent）/ 工作流（中断恢复顺序）/ 可复用 Skill（"候选退名、旧包不动"）。触发词：atomic exchange、renameat2、RENAME_SWAP、publish intent、previous、claim lease、abort publication、旧包不动、package-publication-recovery。

## r1038B · 用"换链接"代替"换目录"：release 目录布局与回滚的三重校验（来源：docs.openclaw.ai `cli/update/how-updates-run.md` 152,717B / `2a9c71015c8a`，2026-12-02 r1038B 本轮重新实拉；逐串命中 `keeps each release in its own directory` / `is a link to \`releases/` / `replaces the link with one rename` / `Rollback renames a link to the previous release back into place, after checking that its version, build, and directory identity still match the record`）
- **★稳定路径 = 稳定入口，版本目录 = 可替换物**：`install-cli.sh` 建的 prefix 把每个 release 放独立目录，`lib/node_modules/openclaw` 只是**指向 `releases/<v>` 的 link**；**服务定义、`bin/openclaw`、安装器 wrapper 全部继续指向这个包路径**，所以更新时它们**一个都不用改**。更新把新 release 装进全新的 `releases/` 目录、**在旧 Gateway 仍在服务时完成校验**，停服后在 run 记录里写下两个 release，**用一次 rename 换 link**，**旧 release 不改动**。
- **★回滚也要"验身份"，不是"把 link 换回去"就行**：回滚在把 link 换回上一版前，**必须校验其版本、build、目录身份仍与记录一致**；**被另一个 updater 就地重写过的 release 一律拒绝作为回滚目标**。首次启用该布局时，把普通包目录**一次原子交换**成"目录进 `releases/` + 准备好的 link 顶位"（无 Node FFI 时借 `osascript`/`perl`；都不可用则退化为两次 rename，中间包路径短暂缺失——此时靠遗留的 `.openclaw.release-link-*` link 手工恢复）。
- → 判据：**"更新的单位"越小越好**——换 link 是 O(1) 且可回退，换整棵目录则要处理服务定义、启动器、权限。**回滚目标必须能被证明"还是当初那一份"**：只看版本号不够，被就地改写的同版本目录同样是陷阱。**提升层**：工具（release 目录 + link 切换）/ 工作流（回滚前身份校验）/ 可复用 Skill（"换指针不换实体"）。触发词：release 目录、包路径是 link、一次 rename、服务定义不变、回滚校验 version/build/目录身份、就地重写拒绝。

## r1038B · 删旧 release 要"三证齐全"：无 run 引用、无 Gateway 租约、24 小时静置（来源：同上；逐串命中 `removes an unselected release only when no open update run names it, no running Gateway holds its lease under \`releases/.leases\`, and neither the release nor the link changed in the last 24 hours` / `The previous release is not modified`）
- **★GC 不是"旧了就删"，而是三条同时成立**：一个未被选中的 release，只有在 **① 没有任何未结束的 update run 提到它、② 没有运行中的 Gateway 在 `releases/.leases` 下持有它的租约、③ 它和 link 在最近 24 小时内都没有变过** 时，才被成功更新删除；`openclaw update status` 会列出 active 与 retained 两类。
- **★失败路径有明确优先级**：release 布局只是**优化**，**更新绝不因为它不可用而失败**——launcher 不是已有 link、`releases/` 建不出来或跨文件系统、已装包读不成 release，都会在**停 Gateway 之前**发现，改用原子 swap 替换包路径，结果带 warning 点名原因，**下次仍会再试 release 布局**。
- → 判据：**"静置期"是给并发留的观测窗**，不是礼节——刚换过的 link 可能还有进程在解析旧路径；**引用计数、租约、静置期三者缺一，删除就可能删掉正在被启动的服务**。**优化路径要有 fallback 且 fallback 不能让主流程失败**。**提升层**：工具（租约/引用检查）/ 工作流（GC 门 + 降级）/ 可复用 Skill（"三证齐全才回收"）。触发词：删除 release 三条件、.leases 租约、24 小时静置、update status retained、布局不可用不失败、停服前发现、warning 点名原因。

## r1038C · 控制面交接的三种答复：`started` 只代表"已交接"，不代表"已停服/已完成"（来源：docs.openclaw.ai `cli/update/how-updates-run.md` 152,717B / `2a9c71015c8a`，2026-12-02 r1038C 本轮重新实拉；逐串命中 `reports handoff initiation separately from the CLI update that continues in the detached helper` / `this response does not mean the service has stopped or the update has completed` / `managed-service-handoff-unavailable` / `managed-service-handoff-failed` / `During the handoff, the sentinel can carry \`stats.reason: "restart-health-pending"\``）
- **★三态必须分开，不能都折成"成功/失败"**：① `ok:true` + `result.status:"skipped"` + `reason:"managed-service-handoff-started"` + `handoff.status:"started"`——Gateway **创建了托管服务交接**，让 detached helper 在**服务进程之外**跑 `openclaw update --yes --json`；**旧 Gateway 在校验期间仍可用，这个响应不代表服务已停或更新已完成**。② `ok:false` + `reason:"managed-service-handoff-unavailable"` + `handoff.status:"unavailable"`——**找不到可安全交接的监督服务边界与持久服务身份**（例如 systemd 需要 `OPENCLAW_SYSTEMD_UNIT` 这个 unit 身份，而不只是环境里的 systemd 标记），响应带 `handoff.command` 让操作者在 Gateway 外执行。③ `ok:false` + `reason:"managed-service-handoff-failed"`——**尝试建交接但 spawn 不出 detached helper**。
- **★完成信号挂在 sentinel 的"最终 ok"，不挂在进程退出**：`sentinel` 在 Gateway 退出**之前**写入，CLI 在**托管服务重启健康检查完成后**改写同一个 sentinel；交接期间它可以带 `stats.reason:"restart-health-pending"` 且**没有成功续体**；**重启后的 Gateway 轮询 sentinel，只有 CLI 验证服务健康并写入最终 `ok` 后才触发续体**。`openclaw status` / `status --all` 在此期间显示 `Update restart` 行；`update.status` 同时保留最新 sentinel 与持久 run record（sentinel 带 `stats.runId`）。
- → 判据：**"已受理"与"已完成"必须在 API 层就分开**——把 handoff started 当成功，调用方会立刻去连一个还没重启的服务；**"不可用"要给可复制的命令**，而不是让人猜怎么绕过服务边界。**提升层**：工具（三态响应、sentinel 续体）/ 工作流（异步更新的完成判定）/ 可复用 Skill（"受理≠完成，完成看健康"）。触发词：managed-service-handoff-started、unavailable、failed、handoff.command、OPENCLAW_SYSTEMD_UNIT、restart-health-pending、sentinel runId、status --all。

## r1039A · "版本相同"不等于"已是最新"：currentness 比的是选定源与运行中的 release，且工件要逐项验（来源：docs.openclaw.ai `cli/update/how-updates-run.md` 152,717B / `2a9c71015c8a`，2026-12-02 r1039A 本轮重新实拉；逐串命中 `the run finishes \`skipped\` with reason \`already-current\`` / `Git currentness checks compare the selected source with the running release, not just the checkout's \`HEAD\`` / `If a Git runtime has missing or unverified artifacts, matching source alone does not make it current` / `Verification checks the build commit, both build stamps, runtime entry, Control UI assets, version, and build identity`）
- **★"已经是最新"是一个需要四道确认的结论**：① registry 解析出的包版本 = 已装版本，**且没有改选定渠道或安装方式**；② Git 的 currentness **比"选定源"与"运行中的 release"**，**不是只比 checkout 的 `HEAD`**（HEAD 对、跑的不是它，仍不是最新）；③ **Git runtime 的工件缺失或未验证时，仅 source 匹配不算 current**；④ 即使判为 current，**plugin convergence 仍要跑**——只有 plugins 与 runtime artifacts 都没变，才以 `skipped` + `reason:"already-current"` 结束。
- **★工件验证是六项而不是一项**：**build commit、两个 build stamp、runtime entry、Control UI assets、version、build identity**。→ 判据：**"git pull 说已是最新"不能推出"跑的是最新"**；**"版本号对"不能推出"工件完整"**（build stamp 与 Control UI assets 常被漏）。反过来，**同版本但显式 `--channel` 或安装方式变更算成功而不是 skipped**；**只有 resolution/installation/capability acceptance 时间戳被改写的 plugin record 不算 plugin 变化**，不 reload 也不重启。**提升层**：工作流（currentness 判定）/ 工具（六项工件验证）/ 可复用 Skill（"最新=源+工件+收敛"）。触发词：already-current、selected source vs running release、HEAD 不算、missing artifacts、build stamps、Control UI assets、build identity、plugin convergence。

## r1039A · 修服务定义时先算"这个文件归谁、在不在安全目录"：可写权限可修，所有权与符号链接不修（来源：同上；逐串命中 `service refresh repairs group/other-writable unit files and legacy backups created by older installers` / `provided they are regular files owned by the service account in safe directories` / `backs up the prior definition and regenerates the unit and backup with owner-only permissions` / `Unsafe directories, foreign ownership, symlinks, and protected mounts still refuse replacement`）
- **★可自动修的三类，与必须拒绝的四类，边界很清楚**：Linux 服务刷新会修 **group/other-writable 的 unit 文件**与**旧安装器留下的 legacy backup**，条件是它们是 **service account 拥有的 regular file、位于安全目录**；修法是**先备份旧定义，再以 owner-only 权限重生成 unit 与 backup**。**不安全目录、外来所有权、符号链接、受保护挂载一律拒绝替换**——不做"尽力而为"的 chmod。这段修复跑在 **candidate installer 里**，所以**老 updater 触发更新时同样生效**。
- **★拒绝时保留原始拒绝原因**：服务刷新在写定义前拒绝，candidate 把**原始拒绝**放进输出，updater 据此**重新校验并重启保留的定义**；**真正的 native service authority 丢失仍留 recovery pending**，直到所有权与恢复可验证。→ 判据：**"权限太宽"能修，"不是你的文件/是链接/在不安全挂载上"不能修**——后三者修下去等于提权或改错对象。**提升层**：工具（服务定义修复）/ 工作流（拒绝原因透传）/ 可复用 Skill（"修权限先验归属"）。触发词：group/other-writable、legacy backup、regular file、service account、safe directories、owner-only、foreign ownership、symlink、protected mounts、refusal preserved。

## r1039B · 私有彩排的快照边界＝"可达依赖闭包"，不是整个仓库（来源：docs.openclaw.ai `cli/update/how-updates-run.md` 152,717B / `2a9c71015c8a`，2026-12-02 r1039B 本轮重新实拉；逐串命中 `The copied database registry points to the copied agent databases` / `including plugins discovered in the global \`extensions\` directory without install records or explicit load paths` / `Literal imports, \`require()\` calls, and literal dynamic imports to shared source modules include those modules and their package metadata in the private copy` / `Unrelated repository files remain outside the snapshot`）
- **★彩排要在"私有副本"上跑，副本必须自洽到能独立启动**：复制的 **database registry 指向复制后的 agent 数据库**；**已安装插件 payload 与依赖一起复制**，**包括 `extensions` 全局目录里没有安装记录、也没有显式 load path 的插件**；**install records 指向这些副本**，它们的 **OpenClaw host link 指向 staged 安装**；对共享 source 模块的**字面 import、`require()`、字面 dynamic import**，把**模块与其 package metadata** 一并纳入副本；**无关仓库文件不进快照**。
- → 判据：**"复制了主程序"不等于"复制了能跑的系统"**——漏掉无安装记录的扩展或字面依赖，彩排会在旧 Gateway 还活着时给出假阴性（或假阳性）；反过来，把整个仓库塞进快照既慢又会把无关变更带进验证。**提升层**：工作流（彩排隔离）/ 工具（依赖闭包收集）/ 可复用 Skill（"副本=可达闭包"）。触发词：private rehearsal、copied database registry、global extensions、without install records、install records point to copies、host link staged、literal require、package metadata、unrelated files outside。

## r1039C · 四段计时必须分开记：保留 runtime、私有快照、服务执行、driver 交接各自独立（来源：docs.openclaw.ai `cli/update/how-updates-run.md` 152,717B / `2a9c71015c8a`，2026-12-02 r1039C 本轮重新实拉；逐串命中 `preserves \`updater-runtime-retention\`, which measures retaining the running updater's package, built runtime, and dependency tree before mutation` / `This is separate from the private-state snapshot and can run while the previous Gateway is still serving` / `Native service work records \`managed-service-executor-check\` separately from the successful \`managed-service-install\` or \`managed-service-restart\` child` / `\`update-driver-handoff\` measures the interval from the previous driver's last completed receipt until the fresh driver resumes finalization`）
- **★四个名字对应四件不同的事，不能揉成一个"更新时间"**：`updater-runtime-retention` 量的是**变更前保留运行中 updater 的包、构建 runtime 与依赖树**——**它与 private-state snapshot 是两件事，可以在旧 Gateway 仍服务时跑**；`managed-service-executor-check` **单独记**，不和成功的 `managed-service-install` / `managed-service-restart` 子步骤混；`update-driver-handoff` 量**上一 driver 最后一次完成 receipt → 新 driver 恢复 finalization** 的间隔。
- **★计时只出现在"装了这段 instrumentation 的 updater"上**：retention 与服务计时要求**执行该操作的 updater** 自带；handoff 计时可能出现在 installing update 上。→ 判据：**排障先问"慢在哪一段"**——把 retention 与 snapshot 混算，会误判成"复制状态太慢"，实际是旧 runtime 留得太久；**指标缺失不等于耗时为 0**，是老 updater 没这段埋点。**提升层**：工具（分段计时）/ 工作流（更新耗时归因）/ 可复用 Skill（"一段一名，一名一义"）。触发词：updater-runtime-retention、separate from private-state snapshot、managed-service-executor-check、managed-service-install/restart child、update-driver-handoff、last completed receipt、instrumentation 归属。

## r1040A · "同版本就不动"要按来源分叉：registry 看版本号，显式 tarball/URL 必须比 build ID（来源：docs.openclaw.ai `cli/update/how-updates-run.md` 152,717B / `2a9c71015c8a`，2026-12-02 r1040A 重新实拉；逐串命中 `Explicit package artifacts, such as tarball paths and URLs, compare known build IDs before a same-version no-op` / `different or missing identity continues through normal update validation and installation because a matching version alone does not establish artifact equality` / `Registry requests retain their version-based same-version no-op` / `Installation-method switches and fresh-profile initialization still retain and validate the new version even when its build identity matches`）
- **★"版本号相等"只在 registry 这条路上成立**：**显式包工件（tarball 路径与 URL）在同版本 no-op 之前要比已知 build ID**——**身份匹配才不动包；不同或缺失身份继续走正常校验与安装**，理由写得很直白：**"版本相同"不能证明"工件相等"**（同版本重打包、不同构建机、不同 commit）。**registry 请求保留基于版本的同版本 no-op**。
- **★两条漏网口要单独堵**：**换安装方式**（npm↔brew↔tarball）与**全新 profile 初始化**，**即使 build identity 匹配也要保留并校验新版本**——因为"装法变了"本身就是一次发布形态变化。
- → 判据：**先问"这个包从哪来"再问"版本一样吗"**；给内部制品库/私有 tarball 做升级脚本时，**版本号不能当缓存键，build ID/摘要才是**。**提升层**：工具（工件身份）/ 工作流（升级判定）/ 可复用 Skill（"同版本≠同工件"）。触发词：explicit package artifacts、tarball paths and URLs、known build IDs、matching version alone does not establish artifact equality、registry version-based no-op、installation-method switches、fresh-profile initialization。

## r1040A · 保留 runtime 的校验是"尽力而为 + 失败只废这一份"：同 inode 不重算，一个文件不过就整棵 unbound 但更新继续（来源：同上；逐串命中 `Unchanged retained runtime files use hard links when the filesystem supports them. The same-inode path does not rehash content` / `If linking changes file identity, retention verifies size, mode, and a stable content hash against the inventory` / `A failed check makes the whole retained runtime unusable: the updater logs a warning naming the file and check, leaves the tree unbound, and continues` / `the warning makes clear that no verified retained rollback runtime is available` / `The reader allows **500,000 entries / 8 GiB**` / `the published 2026.9.7 and 2026.9.8 updaters still use their own **50,000-entry / 1 GiB** caps`）
- **★硬链接是省算力的正当手段，但要有"身份变了怎么办"的退路**：**未变的保留 runtime 文件在文件系统支持时用硬链接；同 inode 路径不重算内容**。**若 link 改变了文件身份，则按 inventory 校验 size、mode 与稳定内容哈希**，接受等价的 copy-up。**一处失败 → 整棵 retained runtime 判为不可用**：**记 warning 点名文件与检查项，把树标为 unbound，更新继续**；**回滚另有独立的已验证备份**，warning 要讲清"没有可用的已验证 retained rollback runtime"。
- **★扫描预算按代际不同，不能拿新上限去要求老 updater**：新读取器允许 **500,000 条目 / 8 GiB**（共享 deadline 仍限时）；**2026.9.7 / 2026.9.8 的 updater 仍是 50,000 条目 / 1 GiB**，**超过 50,000 条目的树在旧 supervisor（≤2026.9.8 含预发布）上被候选准入拒绝**，指引手动 `npm i -g openclaw@latest`（保留指定版本/tag）；**计数含包根与每个条目（含隐藏 lockfile），不跟符号链接**；更新的 supervisor 不再收到这个尺寸拒绝。
- → 判据：**"校验没做完"≠"更新失败"**——**预算耗尽记 warning 继续，但目录身份/包元数据/受影响 launcher 失败仍拒绝恢复**；给大仓库做快照保留时，**先算条目数与体积是否越过当前执行者的上限**，别让"保留"变成"必然拒绝"。**提升层**：工具（inode 复用与哈希复用）/ 工作流（失败半径）/ 可复用 Skill（"尽力而为要写清失效边界"）。触发词：hard links、same-inode path does not rehash、copy-up、leaves the tree unbound、500,000 entries / 8 GiB、50,000-entry / 1 GiB、hidden lockfiles、supervisor 2026.9.8。

## r1040B · 快照往哪写是"按序试三个落点 + 记下为什么"，装不下就在复制前拒绝（来源：docs.openclaw.ai `cli/update/how-updates-run.md` 152,717B / `2a9c71015c8a`，2026-12-02 r1040B 重新实拉；逐串命中 `The updater selects the first usable destination with enough measured free space` / `The update report records the measured SQLite and plugin sizes, the total required space, the checked destinations and their available space, and the selected location and reason` / `If none fits, snapshot preparation refuses before copying with \`snapshot-capacity-insufficient\`` / `A path that cannot be allocated is recorded and skipped; if all fitting paths are unusable, \`snapshot-location-unavailable\`` / `Capacity checks do not reserve space against concurrent writes`）
- **★落点选择是有序的，不是"随便找个 temp"**：**① 显式 `TMPDIR`；② 所选 state 目录同文件系统下 `.update-captures/` 的私有目录；③ 系统临时目录**。选第一个**实测可用空间足够**的。**报告要写全**：SQLite 与插件的实测体积、总需求、检查过的每个落点及其可用空间、**选中的位置与理由**。**都不够 → 复制之前以 `snapshot-capacity-insufficient` 拒绝**，并说明怎么腾空间或设 `TMPDIR`。**某个路径不可分配 → 记下并跳过**；**所有能装下的路径都不可用 → `snapshot-location-unavailable` 点名路径或权限错误**。
- **★两条容易被忽略的诚实声明**：**容量检查不为并发写入预留空间**（"够"只是此刻够）；**若连最初的 SQLite 检查副本都装不下，拒绝要报这个下界并把插件体积标为"尚未检查"**，而不是编一个总数。
- → 判据：**"放在哪"要可复述**（路径+理由+可用量），"装不下"要在**动手前**说，别复制到一半才失败；给容器/CI 配临时盘时优先显式 `TMPDIR`，别赌系统盘。**提升层**：工具（落点探测）/ 工作流（预检拒绝）/ 可复用 Skill（"先量后拷，量不下不拷"）。触发词：first usable destination、explicit TMPDIR、.update-captures、system temporary directory、snapshot-capacity-insufficient、snapshot-location-unavailable、do not reserve space against concurrent writes。

## r1041A · 欠账的举证责任：只有"能说清留下了什么"才允许欠账，十类中间态必须失败（来源：docs.openclaw.ai `cli/update/how-updates-run.md` 152,717B / `2a9c71015c8a`，2026-12-02 r1041A 重新实拉；逐串命中 `A plugin or Doctor failure is owed only when the updater can show what it left behind` / `plugin convergence that throws where plugin installs are not restored together` / `a package that could not be restored after a failed plugin install` / `a command whose termination cannot be confirmed, and lost update authority`）
- **★"可欠账"的默认是"不可欠"，举证责任在更新器**：只有更新器**能说明自己留下了什么**（哪些插件包已还原、哪些记录已发布、配置哪些字节未动），才允许把那一步记为 owed；**说不清 → 必须失败并回滚被替换的核心**。十类必须失败：① 插件收敛在"安装不是一起还原"的场景抛错——**core 已是当前版**、在 `openclaw update repair` 里、或本次更新器**没有在激活前保留插件集**；② 插件收敛抛错时**还必须还原 Doctor 本次丢掉的 channel 配置**；③ 配置写被拒，或发布插件记录与配置时出现意外失败；④ **插件安装失败后有包无法还原**；⑤ 核心更新后的进程**非零退出/被终止/超时**；⑥ Doctor 拒绝（迁移拒绝、配置写拒绝、取消、任何点名"数据有风险"的拒绝）；⑦ 入口文件缺失、Gateway **无法为 Doctor 停放**、或 Doctor 启动前读状态失败；⑧ 命令终止**无法确认**、或**更新权丢失**；⑨ 必需的数据库迁移、被拒/非法配置、就绪检查；⑩ 已失败或已回滚的更新（含失败前已记的欠账）。
- → 判据：**"还能跑"不是欠账的理由，"能交代后果"才是**——把上述场景也记成 owed + exit 0，等于把"可能留下半套插件/半套配置"报成成功。检查顺序应是：先证明"替换物全部还原、记录全部发布"，再决定是否降级为告警。**提升层**：工作流（欠账准入与失败边界）/ 可复用 Skill（"降级要举证，举不出就失败"）。触发词：owed only when it can show what it left behind、十类必须失败、already-current core、update repair、no retained plugin set、package could not be restored、termination cannot be confirmed、lost update authority。

## r1041A · 停机预算要把插件下载算进去；未变插件走只读校验，不再跑一遍 full Doctor（来源：同上；逐串命中 `Plugin packages download and sync against the installed target before the managed Gateway restarts` / `Downloads therefore count toward downtime` / `Unchanged plugins use read-only validation and readiness checks without another full Doctor pass` / `Service ownership is revalidated after convergence`）
- **★停机的区间比"重启"长得多**：被托管 Gateway **在重启之前**就要下载并同步插件包；**服务在整个 channel/config 写入、插件收敛、必需的 full Doctor 迁移期间保持停止**——所以**下载时间算停机**。要缩短窗口，就得把插件同步挪到窗口外（预热/预取），而不是只优化重启动作本身。
- **★"没变"要能省一次 Doctor，但不能省归属复核**：**未变化的插件只做只读校验与就绪检查，不再跑一遍 full Doctor**；**收敛之后要重新校验服务归属**，最终运行时验证针对**收敛后的快照**，不是收敛前的。
- → 判据：**给用户报"预计中断 N 秒"时，N 要含下载与迁移**；也**不能因为插件没变就跳过"服务还是不是我在管"的复核**（Doctor/安装器可能换过定义）。**提升层**：工作流（停机窗口构成）/ 工具（只读校验与归属复核）。触发词：downloads count toward downtime、stopped through channel/config writes、unchanged plugins read-only validation、service ownership revalidated、final verification on resulting snapshot。

## r1041A · 插件收敛没改配置时，只发布安装记录、不重写配置文件（来源：同上；逐串命中 `When plugin convergence changes no config, the updater publishes the plugin install records without writing the config file` / `The file keeps its bytes, including its \`meta.lastTouchedVersion\` stamp` / `a config file the update cannot replace, such as a link to a provisioned read-only file, cannot fail that publication` / `Other writes in the same update, such as a requested channel change or a Doctor repair, still need a writable config`）
- **★"要有记录"不等于"要改文件"**：插件收敛**没有改变配置**时，更新器**只发布插件安装记录，不写配置文件**；文件**逐字节保持**，连 `meta.lastTouchedVersion` 时间戳都不动。因此**一个无法被替换的配置文件（例如指向预置只读文件的链接）不会让这次发布失败**。
- **★但别把这条豁免扩大**：同一次更新里的**其他写**（用户要求的 channel 变更、Doctor 修复）**仍然需要配置可写**；**插件收敛若确实改了配置，也必须写配置，写被拒仍然失败**。
- → 判据：**写操作要按"这次到底改了什么"分支，不按"这次跑了插件"分支**——把"发布记录"实现成"顺手重写整个配置"，会在只读配置环境里制造假失败，还会无谓地改掉时间戳（破坏缓存与"配置未变"证据链，见 r1037A 回滚四证据）。**提升层**：工具（记录与配置分离）/ 工作流（分支写策略）/ 可复用 Skill（"能不动文件就别动"）。触发词：publishes install records without writing the config file、keeps its bytes、meta.lastTouchedVersion、link to a read-only provisioned file、other writes still need a writable config、refused write fails。

## r1041B · 快照装不下不阻断更新，但"跳过快照"等于放弃回头路——告警必须把这句话说全（来源：docs.openclaw.ai `cli/update/how-updates-run.md` 152,717B / `2a9c71015c8a`，2026-12-02 r1041B 重新实拉；逐串命中 `A snapshot that the backup measures as not fitting never stops the update` / `records a \`database snapshot\` warning that names the space needed and free, and continues` / `What a skipped snapshot gives up is going back` / `a failed update stays on the new version and is fixed forward` / `Any other snapshot failure, including a disk that fills while a copy is running, still fails the update before migration`）
- **★容量不足是"降级继续"，不是"中止"——但降的是可回滚性**：快照实测装不下时**更新照常进行**：在**复制任何东西之前**跳过，记一条 `database snapshot` 告警，**点名需要多少空间、实际多少**，然后继续。**代价写得很直白**：跳过快照放弃的是**回头路**——新版迁移一提交，旧版就拒绝更新的 schema，**更新再失败也只能留在新版上"向前修"**（`state-migrated-no-rollback`）。
- **★别把这条豁免扩大到所有快照失败**：**其他失败仍然在迁移前让更新失败**——包括**复制过程中磁盘被写满**；**可用空间未知**则记 warning 并**照常尝试**（未知不等于不够）。
- → 判据：**告警文案必须写"你将失去回滚能力"，不能只写"空间不足"**——运维看到前者才会去腾空间，看到后者只会点继续。反过来，若这次更新**必须可回滚**（生产、无法向前修），就要在开始前把空间腾够，而不是指望它"跳过也能跑"。**提升层**：工作流（降级语义与告警措辞）/ 可复用 Skill（"降级要写明放弃了什么"）。触发词：snapshot not fitting、never stops the update、database snapshot warning、what a skipped snapshot gives up is going back、fixed forward、disk fills while copying still fails、unknown free space attempted。

## r1041B · 快照的空间预算 = 库族总字节 + max(私有暂存, 最大库+64MiB)；迁移 WAL 约等于"被重写页的一份拷贝"（来源：同上；逐串命中 `the total SQLite family bytes, plus the larger of one family of private staging during capture and, on the database volume, room for the migration that follows (the largest database plus 64 MiB)` / `the largest database plus 64 MiB, because a schema migration's write-ahead log holds about one copy of each rewritten page` / `measured: 685 MB of log for a shared database of about 0.7 GB` / `Restoration checks its own space when it runs, before it moves any live database, so the snapshot reserves nothing for it`）
- **★预算要按三项相加、取大，不是按"库有多大"**：**① SQLite 家族总字节**（共享库 + 每个已发现的 agent 库）；**② 捕获期私有暂存**（一个库族一份）；**③ 迁移所需**（在数据库卷上）= **最大库 + 64 MiB**。取 ② 与 ③ 的**较大者**，再加 ①。
- **★64 MiB 不是拍脑袋的余量，是 WAL 的量级**：schema 迁移的 **write-ahead log 约等于"每个被重写页的一份拷贝"**；实测**约 0.7 GB 的共享库产生 685 MB 日志**。所以"库不大就没事"是错的——**写的页多，日志就接近库大小**。
- **★恢复时的空间不在快照预算里**：**恢复会在自己运行时、搬动任何活库之前检查自己的空间**，所以快照**不为恢复预留**。→ 判据：**给更新窗口算磁盘要算"数据 + 暂存 + 迁移 WAL"三段**；**恢复阶段要单独再查一次盘**，别以为快照够就等于恢复够。**提升层**：工具（空间模型）/ 工作流（窗口预检）。触发词：total SQLite family bytes、private staging、largest database plus 64 MiB、WAL holds about one copy of each rewritten page、685 MB log for 0.7 GB、restoration checks its own space。

## r1041B · 保留物能不能删，取决于"自动恢复这条路还在不在"；旧目录删不掉是因为收据证明不了归属（来源：同上；逐串命中 `removes the current update's database snapshots only while automatic restoration remains available, together with the old package backup` / `Rollback, failed or unverified completion, and restore refusal (including refusal recorded after Doctor runs) keep the snapshots` / `Cleanup failures produce a maintenance warning with the retained path` / `Older snapshot directories remain untouched because their ownership and successful outcome cannot be proven from existing receipts`）
- **★删除的前置条件是"能力仍在"，不是"这次成功了"**：只有**已结算且验证成功的激活**才会删掉本次的库快照，**而且只在自动恢复仍然可用时**，连同旧包备份一起删。**回滚、失败或未验证完成、恢复被拒（包括 Doctor 跑完后才记下的拒绝）都保留快照**。
- **★删不掉要留路径，删旧的要先证明归属**：**清理失败 → 记 maintenance warning 并给出保留路径**；**更早的快照目录一律不动**，因为**现有收据证明不了它们的归属与成功结局**——Doctor 只报出目录、体积与删除命令，由人确认"没有更新在跑"后再手工删。
- → 判据：**"成功了就清垃圾"是危险默认**——一旦自动恢复不可用（包被换掉、状态迁移、证据丢失），快照就是唯一退路；**清理逻辑要把"能否恢复"当开关，而不是把"exit 0"当开关**。**提升层**：工作流（保留/清理判据）/ 可复用 Skill（"删备份前先问还能不能恢复"）。触发词：only while automatic restoration remains available、rollback/failed/unverified keep snapshots、cleanup failure maintenance warning、older snapshot directories untouched、ownership and outcome cannot be proven。

## r1041B · "后来进程退了"不会让写入期快照变成可自动恢复：取快照时的写入状态是永久属性（来源：同上；逐串命中 `Snapshots taken while a Gateway may still be writing, including with \`--no-restart\`, remain available for manual recovery with a warning even after verified successful activation` / `They never become eligible for automatic restoration just because that Gateway later exits` / `This protection belongs to the updater already running. Installing it does not retrofit the 2026.9.1 or 2026.9.5 driver`）
- **★快照的"一致性等级"在取的那一刻就定了，之后不可升级**：**在 Gateway 可能仍在写的时候取的快照（包括 `--no-restart` 场景）**，即使**后来验证成功激活**，也**只能用于人工恢复并带告警**；**它们绝不会因为那个 Gateway 后来退出了就变成可自动恢复**。
- **★修复只保护"由修复后的驱动执行的后续更新"**：**这条保护属于正在跑的那个更新器**；**装上它不会追溯改造 2026.9.1 / 2026.9.5 的驱动**，也不会重放更早的 full-state checkpoint 记录。
- → 判据：**要自动回滚，就得在"确定没有写者"的窗口里取快照**（停服务/独占），**事后再停已经晚了**；报告里要标"这份快照是热取的"，别在故障时误把它当回滚依据。**提升层**：工作流（取快照的窗口选择）/ 工具（一致性等级标注）/ 可复用 Skill（"证据的强度由采集时刻决定"）。触发词：may still be writing、--no-restart snapshot、manual recovery with a warning、never eligible just because Gateway later exits、does not retrofit older driver。

## r1041C · 前台 Gateway 没有托管重启路径就不许自我更新：只给提示，装与激活交给人（来源：docs.openclaw.ai `cli/update/how-updates-run.md` 152,717B / `2a9c71015c8a`，2026-12-02 r1041C 重新实拉；逐串命中 `The Gateway core auto-updater requires a managed service restart path` / `A foreground Gateway keeps update hints but leaves installation and activation to the operator: stop it, run \`openclaw update\`, then launch it again` / `With \`OPENCLAW_NO_RESPAWN\` enabled, a foreground Gateway refuses \`update.run\` before starting the updater`）
- **★自更新的前提是"有人能把它拉起来"**：核心自动更新器**要求存在托管服务的重启路径**。**前台运行的 Gateway 只保留"有更新"提示，安装与激活交给操作者**：**停掉 → 跑 `openclaw update` → 再启动**。**开了 `OPENCLAW_NO_RESPAWN` 的前台 Gateway 会在启动更新器之前直接拒绝 `update.run`**（而不是先换包再等人救）。
- → 判据：**"它能自己升级"要先回答"升级完谁负责重启"**——没有 supervisor/服务管理器，自我替换只会得到一个停着的进程。**拒绝要在动手之前**（拒绝 `update.run`，不是装完再报错），并把三条命令原样给出。**提升层**：工作流（自更新准入）/ 可复用 Skill（"先有恢复路径，再允许变更"）。触发词：requires a managed service restart path、foreground Gateway keeps hints、stop → update → relaunch、OPENCLAW_NO_RESPAWN refuses update.run before starting。

## r1041C · Git 更新在独立的 release worktree 里构建，不动源 checkout；每次请求都现查本地与 upstream（来源：同上；逐串命中 `Git updates build a detached release worktree; they do not detach the source checkout` / `Each requested update checks the current local installation and Git upstream before accepting its target` / `Startup status discovery does not freeze later update requests`）
- **★"更新代码"与"改你的工作区"是两件事**：Git 更新**在独立的 detached release worktree 里构建**，**不会把源 checkout detach 掉**——所以更新期间你在源目录里的分支、未提交改动都不该被搅动。**每次被请求的更新都会重新检查当前本地安装与 Git upstream**，再决定接受哪个 target；**启动时的状态发现不会冻结后续的更新请求**（早先看到的状态不是锁）。
- → 判据：**更新完发现"我的 HEAD 怎么变了"= 实现错了对象**；反过来，**别拿"启动时显示已是最新"当拒绝后续更新的理由**——接受 target 的判断必须发生在请求当下。**提升层**：工作流（更新与工作区隔离）/ 工具（target 现查）。触发词：detached release worktree、do not detach the source checkout、checks current local installation and Git upstream、startup status discovery does not freeze later requests。

## r1042A · "代码装成功"不等于"服务换成功"：没有服务归属证明时只报代码，不动服务（来源：docs.openclaw.ai `cli/update/how-updates-run.md` 152,717B / `2a9c71015c8a`，2026-12-03 r1042A 重新实拉；逐串命中 `Shell installers do not establish the same service ownership proof` / `they report code installation success, leave the service untouched, and print guidance to inspect ownership and restart manually` / `updates proceed when native inspection proves the service is absent and the selected Gateway has no active lock or listener` / `If service inspection is unavailable or installation ownership is unresolved, the update continues with a warning and leaves the recorded service unchanged` / `An unverified record cannot select the update's package, Node runtime, configuration, or state directory` / `The published 2026.8.2 CLI also refuses updates on service-less Linux installs`）
- **★安装脚本拿不到服务归属证明，就只能交付"代码"这一半**：shell installer **不建立与托管服务相同的 ownership proof**；**服务刷新被拒时，它报告代码安装成功、服务原样不动，并打印"去查归属、手工重启"的指引**——这不是失败，但**绝不能读成"服务已在跑新版"**。
- **★"没有服务"本身也要证明**：Linux 上没有 service manager 时，**只有原生 inspect 证明确实不存在服务、且选中的 Gateway 没有活动锁或监听**，更新才继续，并报告"没有 Gateway 可重启"。**inspect 不可用或安装归属未决 → 继续但记 warning，记录中的服务保持不变**；**未验证的记录不能用来选择更新的包、Node runtime、配置或 state 目录**——否则等于拿一条猜出来的记录去改别人的安装。已发布的 2026.8.2 CLI 还会**直接拒绝**无服务 Linux 安装上的更新，要先确认没有 Gateway 再用 `--no-restart`；**新 CLI 修不了旧 CLI 在更新前那次 inspect 的结论**。
- → 判据：**同一句"更新成功"要拆成三层报告：代码已装 / 服务记录已改 / 服务已起新版**；缺哪层就明说缺哪层，**未证明归属时一律停在第一层**。**提升层**：工作流（分层交付与准入）/ 可复用 Skill（"没有归属证据就不动共享资源"）。触发词：shell installers no ownership proof、code installation success leave service untouched、native inspection proves absent、unverified record cannot select package/Node/config/state、service-less Linux refuses、--no-restart。

## r1042A · `--no-restart` 只说"别停别起"，不等于"没更新"：包已换、Gateway 可能自己退出、Git release 留 pending（来源：同上；逐串命中 `With \`--no-restart\`, package replacement still runs, but the updater does not stop or restart the Gateway` / `A package Gateway can still exit when it detects that its installation was replaced` / `Git updates build a release and leave it pending for the next service start` / `The serving release stays unchanged` / `Gateway: restart skipped` / `Gateway: restart failed`）
- **★"不重启"是一个动作开关，不是一个结果状态**：`--no-restart` 下**包替换照做，但更新器不停也不起 Gateway**；**包安装的 Gateway 仍可能在发现自己的安装被替换后自行退出**——所以"没重启"不代表"还在跑旧版"，**要按服务/前台进程的 owner 去重启**。**Git 更新则构建一个 release 并留作 pending，等下一次 service start 才选中；当前 serving release 保持不变**。
- **★跳过与失败要给出不同的下一步**：重启跑不了时打印 `Gateway: restart skipped (...)` 或 `Gateway: restart failed: ...` 并附检查服务、手工重启的指引；**两者都不该被脚本当成"更新失败"或"更新完成"**。
- → 判据：**报告终态用"serving release 是哪个 + 下次启动会选哪个"**，不用"更新命令退出码"；**用 `--no-restart` 就要同时安排"谁来起下一次"**。**提升层**：工作流（终态语义与 pending 交接）/ 工具（serving vs pending 区分）。触发词：package replacement still runs、does not stop or restart、Gateway exits when installation replaced、release pending for next service start、serving release unchanged、restart skipped/failed。

## r1042B · 新 release 的"试用期"：两次没起来就带着升级前的状态文件切回去；只认 Gateway 启动，不认 `--version`（来源：docs.openclaw.ai `cli/update/how-updates-run.md` 152,717B / `2a9c71015c8a`，2026-12-03 r1042B 重新实拉；逐串命中 `A normal release trial records Gateway starts` / `If the release fails to become ready twice, the launcher restores state files preserved by that trial's upgrade and switches the link back before the next start` / `A ready Gateway ends the trial` / `A deferred \`--no-restart\` start selects the pending release without this two-start fallback` / `Only a Gateway run (\`openclaw gateway\` or \`openclaw gateway run\`, without \`--help\` or \`--version\`) counts as a start`）
- **★发布不是"切过去就算数"，而是"切过去 + 试用期"**：每次发布**arm 一个 trial**，launcher **记录 Gateway 启动**；**新 release 连续两次没能 ready → launcher 恢复该 trial 升级前保留的 state 文件，并在下一次启动前把 link 切回上一个 release**。**一旦有 Gateway ready，trial 立即结束**（不是等两次）。**`--no-restart` 的延迟启动会选 pending release，但不享有这套两次回退**——这是"延后生效"换来的风险。
- **★什么算"启动"要写死**：**只有 Gateway 运行（`openclaw gateway` / `openclaw gateway run`，不带 `--help`/`--version`）才算一次 start**；`--version` 探测不算，别拿它当"新版能起来"的证据。**同一个 PATH 上的 `openclaw --profile work gateway` 也算本安装的一次 start**：它会选中本安装的 pending release，**两次失败同样触发回退**——launcher 只认自己的 state 目录，不认你在跑哪个 profile。
- → 判据：**"切了 link"只是发布，不是可用**；**回退的判据是启动次数与 ready，而不是退出码**。**提升层**：工作流（试用期与回退）/ 工具（start 的判定口径）/ 可复用 Skill（"发布要带可回退的观察窗"）。触发词：release trial records Gateway starts、fails to become ready twice、restores state files preserved by that trial's upgrade、ready ends trial、deferred --no-restart without two-start fallback、only a Gateway run counts as a start、another profile counts too。

## r1042B · Windows 的 release link 是"先删后改名"：中间被杀会短暂没有 link，但临时 junction 还指着新 release（来源：同上；逐串命中 `Windows cannot rename onto a junction, so a switch removes the old junction and then renames the new one into place` / `A process killed between those two steps leaves no \`git-install\\openclaw\`` / `The temporary \`.openclaw.release-link-*\` junction beside it still names the new release` / `The next start through the launcher renames it into place, and the next \`openclaw update\` recreates a missing link` / `the release link is an NTFS junction, which needs no administrator rights`）
- **★原子替换在 Windows 上是"两步"，不是"一步"**：**不能把新名字直接 rename 到已存在的 junction 上**，所以切换是**先删旧 junction、再 rename 新 junction 到位**。**在这两步之间被杀，会留下"没有 `git-install\openclaw`"的窗口**——但旁边的临时 `.openclaw.release-link-*` junction **仍然指着新 release**，信息没丢。
- **★这个窗口由下一次启动自愈，不需要人修**：**下一次通过 launcher 启动会把临时 junction rename 到位**；**下一次 `openclaw update` 会重建缺失的 link**。**junction 不需要管理员权限**（这是它能被普通用户更新的前提）。
- → 判据：**看到 link 消失先找 `.openclaw.release-link-*`，别急着手工重建**；**"删除+改名"的组合要保证中间态可被发现**（临时名就是恢复锚点）。**提升层**：工具（junction 切换语义）/ 工作流（中断后的自愈路径）。触发词：cannot rename onto a junction、removes the old junction then renames、killed between those two steps、no git-install/openclaw、temporary .openclaw.release-link-*、next start renames、next update recreates、NTFS junction no admin rights。

## r1042B · Git 的渠道语义：stable/beta/dev 各选什么，以及"更新不要求干净 checkout、也不覆盖本地改动"（来源：同上；逐串命中 `\`stable\`: select the latest non-beta tag` / `\`beta\`: prefer the latest \`-beta\` tag, falling back to the latest stable tag when beta is missing or older` / `\`dev\`: fetch \`main\` and rebase the staged checkout` / `\`extended-stable\`: unsupported for Git checkouts; no checkout mutation occurs` / `It does not require a clean source checkout or overwrite its local edits` / `Candidate validation checks that the release worktree still matches its selected commit`）
- **★四个渠道名不是同一种"取最新"**：**stable = 最新非 beta tag**；**beta = 优先最新 `-beta` tag，缺失或比稳定版更旧时回退最新 stable**；**dev = fetch `main` 并把 staged checkout rebase 上去**；**extended-stable 对 Git checkout 不支持，且不发生任何 checkout 变更**——所以别给它编一条"等价 LTS"的 Git 路径。
- **★更新与"你的源码是否干净"解耦**：更新流程**不要求 clean source checkout，也不覆盖本地编辑**；**候选校验只要求 release worktree 仍匹配选定 commit**。**package 安装切到 Git 时**才 clone 源并构建首个 release，之后 npm 的 `openclaw.mjs` 只负责启动 release link 的 CLI。
- → 判据：**渠道选择要在"取什么"上可复述**（tag/branch 与回退条件）；**"更新会不会弄脏我的工作区"答案是"不会"——但前提是它构建在 release worktree，而不是原地 rebase 源目录**。**提升层**：工作流（渠道与工作区隔离）/ 工具（tag 选择与回退）。触发词：latest non-beta tag、prefer latest -beta、falling back to latest stable、fetch main and rebase staged checkout、extended-stable unsupported for Git checkouts、no checkout mutation、does not require a clean source checkout、does not overwrite local edits。

## r1042C · 插件"拿不到/不兼容"是具名警告，核心更新继续；但"精确 pin 的工件完整性和记录不符"只中止那个插件（来源：docs.openclaw.ai `cli/update/how-updates-run.md` 152,717B / `2a9c71015c8a`，2026-12-03 r1042C 重新实拉；逐串命中 `An unavailable npm target or unreachable registry does not fail an otherwise successful core update` / `plugin sync retains that installed version and its recorded selector` / `plugin-target-unavailable` / `If a plugin's declared \`openclaw.compat.pluginApi\` range or \`openclaw.install.minHostVersion\` excludes the target core and a compatible replacement cannot be resolved, it records a named notice and continues the core update` / `If an exact pinned npm plugin update resolves to an artifact whose integrity differs from the stored install record, \`openclaw update\` aborts that plugin artifact update instead of installing it`）
- **★插件失败要分级：可用性问题降级，完整性问题只砍单件**：**npm 目标不可用或 registry 不可达**，**不让本来成功的核心更新失败**；已装且可运行的插件**保留现版本与记录的选择器**，摘要/警告日志/run history **点名插件、请求目标、解析失败原因和 `openclaw plugins update` 下一步**，JSON 仍是顶层 `status:"ok"` + `plugin-target-unavailable` 告警。**声明的 `openclaw.compat.pluginApi` 范围或 `openclaw.install.minHostVersion` 排除了目标核心、且解析不到兼容替代**时，记**具名 notice 并继续核心更新**（插件可暂不可用，直到能装兼容版本）；配置、归属、schema 与核心就绪检查仍必须过。
- **★唯一"只中止这个插件"的硬失败是完整性不符**：**精确 pin 的 npm 插件解析出的工件与已存安装记录的 integrity 不一致** → **中止该插件的工件更新，不安装**；要人工确认信任新工件后，才显式重装/更新该插件。
- **★旧更新器可能在新代码跑起来之前就拒绝**：老 updater 仍可能以 `plugin-target-unavailable` 退出；此时走安装方式的手工更新，再从更新后的安装跑 `openclaw update repair`。
- → 判据：**报告里同时要有"核心更新成了没"与"每个插件各自成了没"两套状态**；**不要把插件的可下载性问题升级成核心失败，也不要把 integrity 不符降级成 warning**。**提升层**：工作流（失败分级与继续条件）/ 可复用 Skill（"可用性降级、完整性拒绝"）。触发词：does not fail an otherwise successful core update、retains installed version and recorded selector、plugin-target-unavailable、compat.pluginApi/minHostVersion excludes、named notice and continues、integrity differs aborts that plugin、update repair。

## r1042C · post-core convergence 的门槛：逐插件坏只记警告，配置快照坏才是全局 error（来源：同上；逐串命中 `repairs missing configured plugin payloads, validates each _active_ tracked install record on disk, and statically verifies its \`package.json\` contains a JSON object and its declared \`openclaw.extensions\` entries are loadable` / `When a package does not declare OpenClaw extensions, the check instead verifies any explicitly declared npm \`main\`` / `add per-plugin warnings while validation of the remaining plugins and the core update continue` / `An invalid config snapshot still returns \`postUpdate.plugins.status: "error"\`` / `Invalid state, ownership errors, failed required Doctor or readiness checks also remain errors` / `Disabled plugins are skipped unless their records are trusted official sync targets`）
- **★强制收敛查三件事**：装核心之后、重启托管 Gateway 之前，**补回缺失的已配置插件 payload**、**逐个校验磁盘上 _active_ 的 tracked install record**、**静态验证 `package.json` 是 JSON 对象且声明的 `openclaw.extensions` 可加载**；**没有声明 extensions 的包，改为验证显式声明的 npm `main`**。
- **★"坏一个插件"与"坏全局状态"必须分开判**：**无效 manifest、缺失或加载不了的 payload → 逐插件 warning，其余插件与核心更新继续**；**配置快照无效 → `postUpdate.plugins.status:"error"` + 顶层 `status:"error"` + 非零退出**；**state 无效、归属错误、必需的 Doctor/就绪检查失败同样是 error**。**disabled 插件跳过，除非它的记录是受信任的官方同步目标**。**插件快照有变化会触发新的 Doctor**，并在请求重启时先完成 Gateway 重启与核心 runtime 校验，才算这次运行成功。
- → 判据：**"继续"的前提是错误被限制在单个插件的可替换工件内**；**一旦错误落在配置/状态/归属/必需检查上，就没有"部分成功"**。**提升层**：工作流（收敛检查顺序）/ 工具（静态 manifest 校验）/ 可复用 Skill（"逐项降级 vs 全局阻断"）。触发词：repairs missing configured plugin payloads、validates each active tracked install record、package.json JSON object、openclaw.extensions loadable、explicitly declared npm main、per-plugin warnings continue、invalid config snapshot error、disabled skipped unless trusted official sync target。

## r1042C · extended-stable 的插件版本要"从已装核心推导"，不能去查插件自己的 `@extended-stable` 或借 npm `latest`（来源：同上；逐串命中 `post-core plugin integrity and convergence target eligible official npm and trusted official ClawHub plugins at the exact installed core version` / `For default/\`latest\` intent, OpenClaw does not query plugin \`@extended-stable\` or fall back to npm \`latest\`; it derives the package version from the installed core` / `Eligible managed release pins resume the catalog default under the recovery rules above` / `Pins outside that eligibility, explicit non-\`latest\` tags, third-party packages, custom ClawHub registries, and other sources keep their existing intent` / `An explicit selector supplied for the current plugin operation takes precedence`）
- **★渠道语义要"由核心带动插件"，不是"插件各自找同名渠道"**：extended-stable 核心更新成功后，**post-core 的插件完整性与收敛，只针对合格的官方 npm 与受信任的官方 ClawHub 插件，且版本 = 已装核心的确切版本**。**对 default/`latest` 意图，不去查插件的 `@extended-stable`，也不回退 npm `latest`——直接从已装核心推导包版本**。
- **★谁被这套规则接管、谁保持原意**：**合格的 managed release pin（包括此前的自动与手动 pin）按恢复规则回到 catalog 默认**；**不在资格内的 pin、显式非 `latest` tag、第三方包、自定义 ClawHub registry 与其他来源，保持原 intent**；**当前插件操作显式给的 selector 优先级最高**。
- → 判据：**"插件版本跟核心版本对齐"是保守轨的定义**；**去插件仓库找一个叫 extended-stable 的 tag，等于把一条没发布的渠道当成存在**。**提升层**：工作流（渠道一致性）/ 工具（版本推导而非查询）。触发词：exact installed core version、does not query plugin @extended-stable、does not fall back to npm latest、derives the package version from the installed core、eligible managed release pins resume catalog default、explicit selector takes precedence。

## r1043A · 半成品一旦落到备份名下，就"绝不能顶上去"；两步搬移的缺口没有人能自愈（来源：docs.openclaw.ai `cli/update/how-updates-run.md` 152,717B / `2a9c71015c8a`，2026-12-03 r1043A 重新实拉；逐串命中 `the staged directory first takes the backup name` / `Nothing needs recovery, and that directory must not be moved into place` / `Between the two moves the package path is missing and \`openclaw\` cannot start` / `neither \`openclaw update\` nor \`openclaw update repair\` can run there` / `Check the \`version\` in its \`package.json\` first` / `Windows, FreeBSD, an npm package link to a checkout, and a staged package that is itself a link to a checkout keep the two moves`）
- **★"已换名但没换位"的目录是废件，不是候选**：无 journal 的换包路径里，staged 目录**先改成备份名** `.openclaw.package-backup-*` 放在被替换目录旁边，再一次交换把新目录放到位、旧目录落到备份名。**若 updater 在"已改名、未交换"之间被杀**：旧包继续服务，新包以未发布状态躺在备份名下——**这种情况不需要恢复，且那个目录绝不能被移到位**；后续更新在自身验证通过后，把它连同其他历史备份一起删掉。→ 判据：**"文件已经就绪"不等于"发布已发生"**；恢复脚本的第一条规则是**看发布意图，不看目录是否完整**。
- **★两步搬移之间有"谁都不能跑"的窗口**：原子交换不可用（系统没这个调用、文件系统拒绝、stage 在另一个文件系统）时退化为两次搬移，**两次之间包路径缺失、`openclaw` 起不来**。带 journal 时若死在两次搬移之间：**`update` 和 `update repair` 都跑不了**（它们就在这棵缺失的树里），只能靠**仍活着的托管 helper**，或**用记录的外部 runtime 执行 journal 打印的恢复命令**；或由**同 build 的另一次 update/repair 走到该安装的 admission**，把记录的候选补进缺口。无 journal 时：从备份名里**先读 `package.json` 的 `version`**（pnpm/Bun 看它内部 `openclaw` 包的），版本对得上的那个备份才改回原名（npm 是包路径，pnpm/Bun 是全局项目目录），再重跑更新；**没有 journal 记录这次交换，包缺失期间 repair 也跑不了**。
- **★哪些平台根本不尝试原子交换**：**Windows、FreeBSD、指向 checkout 的 npm 包链接、以及本身是指向 checkout 的链接的 staged 包**，一律保留两次搬移——所以"原子性"在这几条路径上是**设计上就不存在**，别在排障时假设它应该原子。
- → 判据：**恢复动作要按"发布是否已发生"分流，而不是按"目录是否完整"**；**自愈能力有边界**——包路径缺失时，就地工具全部失效，必须预留"外部 runtime + 打印命令"这条带外通道。**提升层**：工具（备份命名与发布意图）/ 工作流（缺口处置与带外恢复）/ 可复用 Skill（"半成品不上位"）。触发词：takes the backup name、must not be moved into place、nothing needs recovery、package path is missing、cannot start from that installation、journal's printed recovery command、recorded external runtime、read version in package.json first、Windows FreeBSD two moves。

## r1043A · 删备份链接：不跟随、不递归、身份被改过就宁可失败（来源：同上；逐串命中 `removes that backup link without following it` / `If the filesystem refuses the removal and the link is unchanged, the update keeps the new package and exits 0` / `package-backup-retention` / `remove the link itself and not what it names` / `without a trailing slash, or \`rmdir\` on Windows, and never a recursive delete` / `A backup link that was replaced or cannot be read still fails the update, because the updater can no longer show that the entry is the link it moved aside`）
- **★清理"备份链接"是删除操作里最容易误伤的一类**：更新验证通过后删那个备份 link，**必须不跟随链接**；若文件系统拒绝删除而**链接本身未变**，更新**保留新包、退出 0**，只记 `package-backup-retention` warning，并**点名该链接以及它旁边留下的 launcher 备份、数据库快照**——因为**清理在这个链接处就停了**，后面的历史备份与快照要等后续更新再收。
- **★人工清理的正确动作**：链接仍指向你的 checkout，而 updater 不改 checkout；检查完安装后**删链接本身、不删它指向的东西**——`rm <link>`（**结尾不加斜杠**）或 Windows 的 `rmdir <link>`，**永不递归删除**；其余被点名的路径才是普通目录。
- **★身份无法证明时，宁可让更新失败**：**备份链接被替换过或读不出来 → 更新仍然失败**，因为 updater 已无法证明这个条目就是它当初挪开的那个链接。→ 判据：**删除前的"这是不是我挪开的那个东西"必须可证**；**删除失败不等于更新失败**（只留 warning、保住新包），**但身份不符等于更新失败**——两者的严重性方向相反，别合并处理。**提升层**：工具（不跟随的链接删除）/ 工作流（保留与告警的边界）/ 可复用 Skill（"删链接只删链接"）。触发词：without following it、filesystem refuses the removal、link is unchanged、keeps the new package and exits 0、package-backup-retention、launcher backups、database snapshots、remove the link itself、no trailing slash、never a recursive delete、replaced or cannot be read still fails。

## r1043A · 中断更新的收尾要"另开一次 repair run"记账；`--no-restart` 下不替别人启动 Gateway（来源：同上；逐串命中 `That work is recorded on a separate repair run, exactly as repair records it, because the update's own run does not exist yet at that point` / `The update adds an \`interrupted-update-finalization\` warning that names that run` / `A stopped Gateway is restarted only when the update would restart it anyway` / `With \`--no-restart\` the update refuses, because the history cannot show whether the killed update or an operator stopped it`）
- **★"这次更新的 run 还不存在"，所以收尾必须单独立账**：被杀更新留下的三类活——**① 换了版本但没确认完成、② 已在已装版本上开始回滚插件改动、③ 停了 Gateway 再没起来**——下一次更新会**按 repair 的方式把它做完**（对该版本跑 Doctor 与 plugin convergence，重启并验证被杀更新停掉的 Gateway），**且发生在检查有没有更新版本之前**。因为此时**本次更新自己的 run 记录还没建立**，这些工作被记到**一次独立的 repair run** 上，更新只加一条 `interrupted-update-finalization` warning **点名那次 run**，不另打结果，然后继续。
- **★"不知道是谁停的，就不要替它启动"**：被停掉的 Gateway **只在本次更新本来就会重启它时才重启**；**带 `--no-restart` 时更新直接拒绝**，理由是**历史无法显示是那次被杀更新停的，还是操作员停的**。若 Doctor、插件收敛、Gateway 重启失败，或 Doctor 维护需要等待 → **本次更新停下**，点名 `openclaw update repair`，并把安装留在"repair 会留下的状态"。
- → 判据：**收尾动作要归到"能解释它的那条记录"上**，不能挂在一条尚未开始的 run 上；**重启权限要跟"这次是我停的吗"绑定**——不是自己停的服务，缺省不动。**提升层**：工作流（收尾归属与重启授权）/ 可复用 Skill（"另开账、别代启"）。触发词：recorded on a separate repair run、update's own run does not exist yet、interrupted-update-finalization、names that run、prints no separate result、restarted only when the update would restart it anyway、--no-restart refuses、history cannot show whether the killed update or an operator stopped it。

## r1043B · 设备号变了不等于内容变了：只做"投影校验"，不改写历史身份（来源：docs.openclaw.ai `install/updating.md` 145,301B / `513cc795dd05`，2026-12-03 r1043B 本轮深挖子页实拉；逐串命中 `filesystem device numbers change after a reboot or remount` / `can settle ... when the journal's inodes still match under a consistent device-number mapping` / `Device projection applies only to digest verification: historical identities in the journal are not rewritten` / `Version or inode matches alone do not qualify`）
- **★重启/重新挂载会改设备号，但 inode 可以仍然对得上**：老 updater 在**下载修复之前**就可能因为 **device number 变了**而拒绝一个未完成的 journal。含修复的版本里，`openclaw update repair` 可以在**一致的设备号映射**下、当 journal 的 inode 仍匹配时，结算 `prepared`/`publishing`/`publication-complete`/superseded 四类操作。
- **★投影只用于摘要校验**：设备号映射**只拿来验证内容摘要**，**journal 里的历史身份一律不改写**；而且**版本或 inode 单凭一项匹配都不够**——内容变了、journal 权限/链接不安全、仍有活动归属、回滚未完成，任何一条都还是拒绝。→ 判据：**"环境标识变了"与"内容变了"必须分开判**；为了让校验通过去重写历史身份，等于把证据改成结论。
- **★外部包管理器会顺手删掉你依赖的目录**：Homebrew 的 `brew cleanup`（`brew install`/`brew upgrade` 后还会自动跑）会清掉其 prefix 下的**悬空符号链接与空目录**，从而删掉 `<prefix>/launchers`、`<prefix>/previous-launchers` 里保留的**相对启动器副本**，只留下一个只有 `previous` 的 anchor，老 updater/helper 报 `ENOENT`。修复后的结算**从不重新发布这些副本**：**launcher 根目录缺失可接受**，但**存在就必须与记录身份一致**。→ 判据：**"我的安装目录里有别人的清理器"要当成常态**；恢复逻辑要能接受"可选目录被删"，但不能接受"目录在、内容不对"。**提升层**：工具（投影校验）/ 工作流（重挂载后的恢复）/ 可复用 Skill（"只投影、不改身份"）。触发词：device numbers change、reboot or remount、consistent device-number mapping、Device projection applies only to digest verification、historical identities are not rewritten、version or inode matches alone do not qualify、brew cleanup、dangling symlinks、launchers、previous-launchers、ENOENT。

## r1043B · 遗留 publication 按"候选是否已就位"分四类结算，不是一律回滚（来源：同上；逐串命中 `Untouched preparation. It is retired after the original package and launchers are verified` / `Interrupted before the candidate was installed` / `the updater resumes it with the recovery that the printed command runs, which aborts it` / `Candidate installed. A \`prepared\`, \`publishing\`, or \`publication-complete\` operation is settled when the live candidate passes the same verification as repair` / `superseded-by-manual-install`）
- **★四类遗留，四种落法**：① **未动过的准备**（preparation untouched）→ 原包与启动器验证后 **retire**；② **候选还没装上就中断**（还在往恢复目录搬文件、或已记 publish intent，而旧包仍装着）→ **中止**：候选退回自己的名字、操作记为 aborted、删恢复目录、**已装包与启动器不动**；③ **候选已装上**（prepared/publishing/publication-complete）→ 只要**活的候选通过与 repair 相同的校验**就结算，**即使租约没变**，恢复证据保留；④ **包路径空缺**（无原子交换，死在两次搬移之间）→ 由**能走到该安装 admission 的 update/repair 把记录的候选补进缺口**再校验，通常只能靠打印的恢复命令。
- **★被人工安装顶掉时，验的是"新装的"，不是"旧的"**：若人工安装已用更新的版本替换了候选，repair **先校验这次安装的 manifest、dist 清单、入口目标与启动器**，再把旧操作归档为 `superseded-by-manual-install`；**旧包树与 helper 作为证据保留，不必通过旧候选的指纹校验**。
- **★不是自己 build 写的 journal，就别用自己的代码去解**：`A different OpenClaw build wrote the journal` → 用报告给出的恢复命令，**跑那个 build 的恢复 helper**；同理，"另一个 updater 或其 helper 仍持有安装""repair 已持有 reclaimed handoff / cancelled-update claim""租约库缺失或被替换且候选还没装上""已装包/启动器/恢复目录与 journal 不符""回滚进行中或候选校验失败"都是**保留工件并拒绝**，各自指名下一步。→ 判据：**结算的语义取决于"东西到哪一步"，不是取决于"我想让它回到哪一步"**；**恢复代码与被恢复的 build 必须同源**。**提升层**：工作流（四类分流）/ 工具（候选校验与归档）/ 可复用 Skill（"按进度结算"）。触发词：untouched preparation、interrupted before the candidate was installed、aborts it、candidate installed、even when the update lease is unchanged、no package installed、superseded-by-manual-install、different OpenClaw build wrote the journal、reclaimed handoff。

## r1043B · 清理授权：`cleanup` 从不替你停服务；只读连接也会弄脏校验（来源：同上；逐串命中 `Cleanup never stops or restarts the Gateway` / `stop database readers such as session-listing watchers` / `read-only connections can change WAL/SHM sidecars and invalidate verification` / `Confirmation defaults to **No**; automation must explicitly pass \`--yes\`, including when using \`--json\`` / `Cleanup permanently gives up rollback to eligible originals`）
- **★清理是"你自己停好再来"，不是"它帮你停"**：`update.cleanup` 在**正在服务的 Gateway 归属下**运行、**不需要停服**，但独立 CLI 的 apply 要求你**自己停掉 Gateway、等其它 SQLite 维护结束、并停掉数据库读者（例如 session-listing watcher）**，直到命令退出；**只读连接也会改 WAL/SHM 边车文件，从而让校验失效**。**cleanup 永不停止或重启 Gateway**。
- **★确认默认是 No，`--json` 也不例外**：自动化必须显式 `--yes`；`--dry-run` 只做元数据预览，可在 Gateway 活动时跑。
- **★清理的代价要说清**：它**永久放弃**回滚到合格原件（含已修复分支与旧 provider 元数据）；**当前 SQLite 历史、操作员备份、受保护或未知工件保留**；它**不能替代更新前备份**；历史里有一条中断记录**不阻止**清理其它合格归档。→ 判据：**"腾空间"和"放弃回滚"是同一件事的两面**，必须让人看见再执行。**提升层**：工作流（清理授权与停服顺序）/ 工具（dry-run 与 --yes）/ 可复用 Skill（"清理前先明确放弃什么"）。触发词：Cleanup never stops or restarts the Gateway、stop database readers、session-listing watchers、read-only connections can change WAL/SHM sidecars、Confirmation defaults to No、--yes、permanently gives up rollback、not a substitute for a pre-update backup。

## r1043C · "订阅渠道"与"这一次钉 tag"是两回事：`--channel` 会写进配置，`--tag` 只作用于本次（来源：docs.openclaw.ai `install/updating.md` 145,301B / `513cc795dd05`，2026-12-03 r1043C 重新实拉；逐串命中 `--channel beta selects the newest version by semantic version order from the beta and latest npm dist-tags` / `Use \`--tag beta\` for a one-off package update pinned to the raw npm beta dist-tag instead` / `A saved \`update.channel\` remains the channel for future updates, automatic checks, and update status` / `a one-off beta package on a saved stable channel keeps checking stable afterward` / `it never falls back to \`latest\``）
- **★两种"上 beta"必须分清**：`--channel beta` **按语义版本序，从 beta 与 latest 两个 npm dist-tag 里取最新**，并**把渠道保存下来**（之后的更新、自动检查、status 都按它）；`--tag beta` 是**一次性的**、直接钉在 **raw npm beta dist-tag** 上，**不改 `update.channel`**。所以在已保存 stable 的机器上装一次 beta，**之后仍然只检查 stable**——想要持续跟 beta 必须用 `--channel` 订阅。
- **★extended-stable 的取版规则是"只认已验证的选择器"**：它**只走包安装、且只允许前台安装**；OpenClaw 读公开 npm 的 `extended-stable` selector，**校验选中的确切包并安装那个确切版本**；**registry 数据缺失或不一致就停下，永不回退 `latest`**；选中版本比已装更旧时**照常走降级确认**。CLI 在核心更新成功后**持久化渠道**；而直接 `npm install -g openclaw@extended-stable` **不会**更新 `update.channel`——但已装成 extended-stable 的包**仍然只按已验证的 selector 检查更新**。
- → 判据：**"我这次要什么版本"和"我以后跟哪条线"是两个开关**，报告里要分开写；**"找不到就退到 latest"在保守轨上是禁止动作**，宁可停。**提升层**：工具（渠道 vs 一次性 tag）/ 工作流（订阅语义与降级确认）/ 可复用 Skill（"订阅与一次性分离"）。触发词：--channel beta、semantic version order、beta and latest npm dist-tags、--tag beta one-off、saved update.channel、keeps checking stable afterward、extended-stable package-only、foreground-only、never falls back to latest、direct npm install does not update update.channel。

## r1043C · 本地 `dist` 改动的保留：默认"只存不replay"，replay 要过字节对账，且 replay 不代表兼容（来源：docs.openclaw.ai `cli/update/how-updates-run.md` 152,717B / `2a9c71015c8a`，2026-12-03 r1043C 重新实拉；逐串命中 `Package updates preserve local \`dist\` edits in a recovery bundle before replacing the old package` / `Capture happens after service drain, so edits made while the new version installs are included` / `By default, the update installs the new package without replaying local code` / `Replay requires the new package's corresponding baseline and actual bytes to match` / `A conflict leaves the whole override set in the recovery bundle` / `Replay does not establish that local code remains compatible with the new release` / `Older packages without content inventories cannot distinguish local edits from vendor files`）
- **★先"存证"再"换包"，捕获点在停服之后**：换包前把本地 `dist` 编辑**存进 recovery bundle**；**捕获发生在 service drain 之后**，所以"新版本安装期间"产生的编辑也会被收进去。macOS/Linux 的目录交换在**发布前一刻**读旧包路径；其他平台或在暂存链接上交换的，**在旧树移走之后**捕获；release 切换则**就地读上一个 release**。bundle 落在所选 state 目录的 `update-recovery/` 下，**保留到你自己检查完，删除是手动的**。
- **★默认不 replay，要 replay 得显式开且过"字节对账"**：默认**装新包、不回放本地代码**；`--reapply-local-overrides` 才回放，且要求**新包对应基线 + 实际字节都匹配**——**上游变了、路径不安全、目标是硬链接**都会阻止 replay；**一旦冲突，整套 override 都留在 bundle 里**（不做部分回放）。**没有 content inventory 的老包**无法区分本地编辑与 vendor 文件，**即使开了 flag 也只保留普通 `dist` 文件供人工检查，不自动 replay**。
- **★三条容易踩的边界**：① bundle **不会被自动裁剪**，要预留空间；② **依赖树与 inventory 元数据不是 override payload**；③ **符号链接等不支持的条目会让更新直接拒绝**（包括在被排除的 `dist` 子树里的条目），**包管理器正常的权限变化（如 installer 的 umask）不算本地编辑**。
- → 判据：**"保留了我的改动"与"我的改动还能跑"是两件事**——原文直接写 `Replay does not establish that local code remains compatible`；**保留的 override 也不等于自动回滚授权**（晚到的编辑让回滚校验失效时，要同时留住包备份与 override bundle，且报告不授权重启未验证的安装）。**提升层**：工作流（存证与回放分离）/ 工具（字节对账与冲突打包）/ 可复用 Skill（"先存证、后对账、不承诺兼容"）。触发词：preserve local dist edits、recovery bundle、capture after service drain、without replaying local code、--reapply-local-overrides、baseline and actual bytes match、hardlinked targets、whole override set、content inventories、recovery bundles are not automatically pruned、symlinks refuse the update、umask not local edits、Replay does not establish compatibility。

## r1043C · 服务入口指向哪，决定你能不能"换目录"：指向 release 内部路径时只能就地替换（来源：同上；逐串命中 `When the Gateway service starts a path inside a release instead of the package path` / `switching releases would leave the service on the old one` / `The update replaces the selected release in place instead` / `its restart reinstalls the service from the package path when the service definition can be rewritten` / `The update warns with the \`openclaw gateway install --force\` command` / `Once the service names the package path, the next update switches releases`）
- **★先看服务定义里写的是哪个路径**：release 布局能"一次 rename 换版本"的前提是**服务定义、`bin/openclaw`、安装器 wrapper 都指向稳定的包路径**。若老版本在重装服务时**把 release 内部路径写了进去**，**切 link 会让服务继续跑旧 release**——所以此时更新**改为就地替换被选中的那个 release**，使 Gateway 启动到新版本。
- **★修法有顺序**：**重启时如果能重写服务定义，就从包路径重装服务**；**若重启没完成这件事，更新会带一条警告，直接给出 `openclaw gateway install --force` 命令**把服务重新绑到包路径；**等到服务确实指向包路径，下一次更新才会切 release**。
- **★不是所有安装都能走 release**：自己管的 npm 全局前缀、pnpm、Bun、Git checkout、Windows 一律保留目录交换；`npm link` 出来的 checkout 链接**不是 release**；手工 `npm install -g` 到自有前缀会把 link 换成普通目录，**下一次更新再转换回来**。→ 判据：**"稳定入口"是所有原子切换的前提**——入口指向具体版本目录时，任何"换指针"都只换了个没人读的指针。**提升层**：工具（服务定义检查）/ 工作流（就地替换与重绑顺序）/ 可复用 Skill（"先修入口，再换版本"）。触发词：service starts a path inside a release、leave the service on the old one、replaces the selected release in place、restart reinstalls the service from the package path、gateway install --force、once the service names the package path、npm link is not a release、manual npm install -g replaces the link。

## r1044A · 停服窗口是"零工作区"：候选自检不许写运行中构建还在读的活状态（来源：docs.openclaw.ai `install/updating.md` 145,301B / `513cc795dd05`，2026-12-03 r1044A 重新实拉；逐串命中 `Prepare the candidate separately and check it at its serving path with its own loader` / `candidate checks must not write live state the running build still reads` / `Do no update work in the stopped-Gateway window: work needing the new build runs in that release`）
- **★准备与自检都在"旧版还在服务"的时候做完**：候选要**单独准备**，并**用它自己的 loader 在它将来服务的位置上**做检查；检查**不得写运行中构建还在读的活状态**——否则你等于在旧进程脚下换地板，出问题也分不清是候选坏的还是被你自己写坏的。
- **★"停了 Gateway 之后"不是一段可以塞活的时间**：契约直接写 **`Do no update work in the stopped-Gateway window`**；**需要新构建才能做的事，进那个 release 里做**（启动/迁移阶段），不要塞进停服窗口。停服窗口只承担"交接"，不承担"施工"。
- → 判据：**"停机时间越短越好"的正确实现是"停机前把能做的都做完"，不是"停机时多线程赶工"**；**候选自检要只读**，写操作留给拿到排他 custody 之后的新构建。**提升层**：工作流（准备/交接/施工三段切开）/ 工具（独立 loader 的服务位自检）/ 可复用 Skill（"停机窗口零工作"）。触发词：prepare the candidate separately、check at its serving path with its own loader、must not write live state、no update work in the stopped-Gateway window、work needing the new build runs in that release。

## r1044A · 恢复凭证要在"动手之前"落盘：raised-floor 先存 preimage，未覆盖的路径在停旧版之前就拒绝（来源：同上；逐串命中 `A compatible schema step that preserves the derived minimum reader version needs no recovery image` / `Before a step raises that floor, boot records an independent preimage for the affected database` / `Before a reader-floor increase or repaired config write, durably record independent original images and the complete target-owned \`.restore\` manifest` / `retries reuse originals` / `Refuse an uncovered raised-floor path before stopping the old Gateway` / `retain recovery for published targets without a manifest`）
- **★不是每一步都要镜像，抬门槛的那一步必须要**：**兼容的 schema 步只要不抬高"最小 reader 版本"，就不需要恢复镜像**；**一旦某步抬高这个下限，boot 必须在动手前为受影响的库记录一份独立 preimage**。判断依据是**读兼容下限有没有变**，不是"是不是 schema 变更"。
- **★要落盘的是两样东西，而且必须是"独立的原件"**：**reader-floor 抬高或修复性配置写入之前**，要**持久记录独立原始镜像 + 完整的目标归属 `.restore` 清单**；**重试复用这些原件**，不要重新拍一份"当前状态"当原件（那时已经被改过了）。
- **★没有恢复凭证就不许开始**：**未覆盖的 raised-floor 路径，在停掉旧 Gateway 之前就拒绝**；反过来，**已发布但清单缺失的目标要保留恢复件**，不能因为"发布成功了"就把凭证扔掉。
- → 判据：**"能不能回退"要在动手前回答，不能等失败后再找备份**；**凭证的独立性**（改动前、非当前态）比"有没有备份"更关键。**提升层**：工作流（先凭证后变更）/ 工具（reader-floor 判定与 preimage）/ 可复用 Skill（"恢复凭证前置"）。触发词：compatible schema step needs no recovery image、raises that floor、independent preimage、durably record independent original images、complete target-owned .restore manifest、retries reuse originals、refuse an uncovered raised-floor path before stopping。

## r1044A · 恢复只认"那张记录"：null preimage 先移除、中断的改名按同一记录重放、旧备份永不盖新数据（来源：同上；逐串命中 `Keep the restore manifest's existing \`{v:1,runId,files:[{live,preimage}]}\` contract` / `absolute paths, null preimages removed before image renames` / `interrupted renames replayed from the same record` / `malformed records fail visibly` / `Never restore a stale backup over newer data`）
- **★清单是契约，不是提示**：格式就是 **`{v:1, runId, files:[{live, preimage}]}`**，**路径必须是绝对路径**；**`preimage` 为 null 的条目要在改名之前移除**（它表示"这个文件没有原件"）；**中断的改名按同一份记录重放**，不要临场推断"大概改到哪了"。
- **★坏记录要显性失败**：**格式坏掉的 manifest 必须报错停下**，不能跳过坏条目继续恢复——那会把"部分恢复"伪装成"恢复完成"。
- **★时间方向只有一个**：**绝不能用过期备份覆盖更新的数据**。备份再"验证过"，只要它比现场旧，就不是恢复材料，而是数据丢失工具。
- → 判据：**恢复的输入是记录 + 原件，不是"目录里看起来最像备份的那个"**；**可重放性**来自"同一记录"，不是来自"我记得当时想干什么"。**提升层**：工具（manifest 契约与重放）/ 工作流（恢复顺序与拒绝条件）/ 可复用 Skill（"只按记录恢复"）。触发词：{v:1,runId,files:[{live,preimage}]}、absolute paths、null preimages removed before image renames、interrupted renames replayed from the same record、malformed records fail visibly、never restore a stale backup over newer data。

## r1044A · 跨账户的 Linux 系统服务：root 只换包、不碰状态；runtime 探不到就不换（来源：同上；逐串命中 `root replaces only the package and restarts that unit` / `This package-only branch does not open OpenClaw databases, run Doctor, create a state snapshot, or record an update run` / `runs only the unit's recorded runtime's \`--version\` through \`runuser\` as the service account, without its loader environment` / `An incompatible runtime or failed probe refuses before replacement` / `If a wrapper script replaces the unit's \`ExecStart\`, the updater may not be able to identify which installation it runs` / `Do not run \`openclaw doctor\` or \`openclaw update repair\` as root against the service's state` / `Reinstalling the previous package alone does not undo a schema migration`）
- **★root 的权限只用来"换包 + 重启那个 unit"**：管理员装的全局包 + `User=` 是服务账户的 systemd unit，这种布局下 **`sudo openclaw update --yes` 的 package-only 分支：不开 OpenClaw 数据库、不跑 Doctor、不建状态快照、不记 update run**；**状态迁移与插件收敛交给服务账户自己的 boot**。unit 的环境、profile、状态选择器与文件归属都保持不变。
- **★换之前只做一次"能不能跑"的探测**：**用 `runuser` 以服务账户、不带它的 loader 环境，只跑 unit 记录的那个 runtime 的 `--version`**；**runtime 不兼容或探测失败 → 在替换之前拒绝**，并说明原因与要改的 runtime。`runuser`（util-linux）必须装着。
- **★认不出"这个 unit 跑的是哪套安装"就停手**：若 **wrapper 脚本替换了 `ExecStart`**，updater 可能无法识别它运行的是哪个安装 → **root 更新在替换包或维护状态之前拒绝**，并打印该 unit 的 stop / install / reset-failed / start 命令；它**不解释 wrapper、也不改 unit**。想让它可管理：保留直接的 `ExecStart`，把密钥/环境放进 operator 自己的 `EnvironmentFile=` drop-in。
- **★两条禁令与一个"回不去"**：**不要以 root 对服务账户的状态跑 `doctor` 或 `update repair`**；**只重装旧包不能撤销新 Gateway 已经做过的 schema 迁移**——要回去只能用验证过的备份整体还原；`--no-restart` 时**只换包**，重启与检查由你自己做。
- → 判据：**"我有 root"不等于"我该动它的状态"**；**跨账户更新的正确半径是"包 + unit 生命周期"，状态的所有权仍在服务账户**。**提升层**：工具（package-only 分支、runuser 探测）/ 工作流（跨账户更新顺序）/ 可复用 Skill（"换包不换状态"）。触发词：package-only branch、does not open databases、run only recorded runtime --version through runuser、failed probe refuses before replacement、wrapper replaces ExecStart、refuses before package replacement、do not run doctor as root、reinstalling previous package does not undo schema migration。

## r1044B · 更新停的是 Gateway，不是 node 服务：谁占着 `state/openclaw.sqlite`，就先让谁停（来源：docs.openclaw.ai `install/updating.md` 145,301B / `513cc795dd05`，2026-12-03 r1044B 重新实拉；逐串命中 `Updates stop Gateways, not node services` / `a running node host service using the same state directory keeps that database open` / `refuses before it stops the Gateway or changes anything, naming the database and the node service PID` / `openclaw node stop`, rerun `openclaw update`, then `openclaw node start` / older updaters fail in Doctor with `database is locked` and refuse rollback）
- **★"更新会停掉占用者"是错的假设**：更新**只停 Gateway，不停 node 服务**。同一 state 目录下的 node host service 会一直握着 `state/openclaw.sqlite`，而 update Doctor 需要它的**排他访问**——所以更新会在**停 Gateway 之前**就拒绝，并**点名数据库与 node 服务 PID**，什么都不改。
- **★正确顺序是"停 node → 更新 → 起 node"**：`openclaw node stop` → 重跑 `openclaw update` → `openclaw node start`。老 updater 没有这个检查，会在 Doctor 阶段以 **`database is locked`** 失败**并且拒绝回滚**——所以先看是谁占库，比事后排障便宜。
- → 判据：**"我停了这个服务"要按需停到"真正持有资源的那一个"**；**排他访问的前置检查要在"停任何东西之前"做**，否则你已经把服务停了才发现做不下去。**提升层**：工具（占库者识别与 PID 点名）/ 工作流（停-更-起的顺序）/ 可复用 Skill（"先释放资源再停机"）。触发词：updates stop Gateways not node services、node host service keeps that database open、refuses before it stops the Gateway、naming the database and the node service PID、node stop then update then node start、database is locked、refuse rollback。

## r1044B · 服务"起不来"要分三种：预检就拒绝、探测不到就继续、更新中被加锁则保留候选（来源：同上；逐串命中 `A masked unit (\`masked\` or \`masked-runtime\`), \`RefuseManualStart=yes\`, or a disabled and inactive unit with no start path causes preflight to refuse before replacing files or running migrations` / `If the service manager is unavailable, including Linux hosts without systemd, the update continues and records a warning` / `It leaves unverified service definitions unchanged and skips their automatic restart` / `If an operator applies a mask or another start restriction during the update, OpenClaw retains the activated candidate and reports a service-definition warning instead of rolling back because systemd refused to start it`）
- **★第一种：明确的启动封锁，预检就拒绝**：unit 处于 **`masked` / `masked-runtime`**、**`RefuseManualStart=yes`**、或 **disabled + inactive 且没有启动路径** → **在替换文件或跑迁移之前就拒绝**；按 `openclaw gateway status --deep` 报的 unit 与 scope 先 `systemctl --user unmask openclaw-gateway.service`。这类拒绝发生在**任何改动之前**，成本最低。
- **★第二种：服务管理器根本不可用 → 继续，但要诚实**：**没有 systemd 等情况下，更新继续并记 warning**；**未验证的服务定义保持原样、跳过它的自动重启**——所以更新完成后，**你手工起的 Gateway 要自己重启**，或交给它真正的 supervisor。别把"检测不到"当成"没有问题"。
- **★第三种：更新过程中操作员加了 mask → 保留候选，不回滚**：**systemd 拒绝启动是外部限制，不是候选坏了**；此时 **OpenClaw 保留已激活的候选并报 service-definition warning**，而不是回滚。**ready 仍然算未验证**——解除限制后 `gateway start`，再用 `gateway status --deep` 复核。
- → 判据：**"起不来"要区分"事先已知不能起"（拒绝做）、"没人能确认"（做完但警告）、"做到一半被外部锁住"（保留成果）**；**回滚只用于"候选自身失败"，不用于"环境拒绝"**。**提升层**：工作流（三种失败分流）/ 工具（preflight 判据与 deep status）/ 可复用 Skill（"环境拒绝不回滚"）。触发词：masked or masked-runtime、RefuseManualStart、disabled and inactive with no start path、preflight refuses before replacing files、service manager unavailable continues with a warning、leaves unverified definitions unchanged、skips automatic restart、operator applies a mask during the update、retains the activated candidate、service-definition warning instead of rolling back。

## r1044B · 准入判断可以"外包给候选自己"：老 updater 判不了的新要求，由新版代码在激活前判（来源：同上；逐串命中 `package updates privately stage the target and let its code judge configuration, database schema, Node requirements, and plugin availability before activation` / `Later releases can therefore correct these admission decisions for users already on a supporting updater` / `Targets without the capability marker fall back to installed checks, as do \`--admission installed\` and \`--dry-run\` (which never stages a package)` / `Admission selection is CLI-only: \`--admission auto\` is the default, and there is no environment-variable override`）
- **★为什么要让候选来判**：**已装的 updater 是旧代码，不认识新版本的新要求**。所以支持的安装会**私下 stage 目标包，让目标自己的代码在激活前判断配置、数据库 schema、Node 要求、插件可用性**——这样**后来的版本可以纠正"老 updater 已经做出过的准入决定"**，而不是让用户卡在旧判断上。
- **★能力边界要写清楚**：**没有 capability marker 的目标回退到"安装侧检查"**；**`--admission installed` 同样回退**；**`--dry-run` 从不 stage 包**，所以也只能走安装侧检查。**准入方式只有 CLI 切换，`--admission auto` 是默认，没有环境变量覆盖**——避免"某台机器悄悄换了判定来源"。
- → 判据：**"谁来判能不能装"要跟"谁是新代码"绑定**；**能自我纠正的准入 > 一次性写死的检查**，但前提是**stage 与判定都不碰活状态**（见 r1044A 停服窗口）。**提升层**：模型（把判定交给更懂新约束的一方）/ 工作流（stage→候选判定→激活）/ 可复用 Skill（"候选代判准入"）。触发词：privately stage the target、let its code judge configuration/database schema/Node requirements/plugin availability before activation、later releases can correct these admission decisions、capability marker、--admission installed、--dry-run never stages、CLI-only、no environment-variable override。

## r1044B · "停着的"是一种要保住的状态：改完 launcher 不许顺手把 node 起回来，认不出的 wrapper 不许猜（来源：同上；逐串命中 `The node must already be stopped, and the service must belong to the same installation and user service manager` / `Doctor preserves the stopped state; the final \`openclaw node start\` uses the launcher without a separate \`doctor --fix\` run` / `A unit that starts through a wrapper such as \`/usr/bin/env\` is not rewritten` / `preserve its settings before replacing it with \`openclaw node install --force\``）
- **★迁移工具的边界：改定义，不改运行态**：目标 Doctor 带 node-launcher 修复时，会**把遗留的 `dist/index.js node run` 直启命令换成 launcher**；但前提是 **node 已经停着**、且这个 service 属于**同一安装与同一用户服务管理器**。**Doctor 保持"停着"这个状态**，最后由 **`openclaw node start` 用 launcher 启动**，**不需要再单独跑一次 `doctor --fix`**。
- **★"顺手帮我启动"是越权**：如果 Doctor 修完就把 node 起回来，等于替你改变了运行态，也掩盖了"服务定义是否真的可用"的验证。**改定义与起服务是两步，第二步归操作者**。
- **★认不出的启动方式，不要按自己的理解重写**：**通过 `/usr/bin/env` 之类 wrapper 启动的 unit 不会被改写**；要换，**先保留它的设置，再用 `openclaw node install --force` 重建**。运行中或未验证的 node、外部 supervisor、自定义原生命令定义一律**保持原样 + 修复指引**。
- → 判据：**工具只改它看得懂的东西**；**"停着"和"跑着"都是状态，迁移只应保持、不应替用户切换**。**提升层**：工具（launcher 重写边界）/ 工作流（改定义→人工启动）/ 可复用 Skill（"不代启、不猜 wrapper"）。触发词：node must already be stopped、same installation and user service manager、Doctor preserves the stopped state、final node start uses the launcher、no separate doctor --fix、wrapper such as /usr/bin/env is not rewritten、preserve its settings before node install --force、running or unverified nodes remain unchanged。

## r1044C · 报告可以共享，诊断不能外泄：保留闭集 code，删私有路径/PID，用户键名一律占位（来源：docs.openclaw.ai `install/updating.md` 145,301B / `513cc795dd05`，2026-12-03 r1044C 重新实拉；逐串命中 `Managed-service refusals retain a specific code, such as \`inside-gateway-process-tree\` or \`service-definition-changed\`` / `Shared reports preserve that code and recovery guidance while removing private paths and process IDs` / `Package-swap reports distinguish \`package-recovery-permissions-unsafe\` ... from \`managed-handoff-lease-identity-changed\`` / `Config errors retain schema field names and fixed validation kinds; user-defined map keys become ... and unknown keys become ...` / `Arbitrary error text and rejected values stay out of public reports` / `Plugin names appear only when they belong to the shipped public catalog`）
- **★可共享的是"归因码 + 恢复指引"，不是"现场"**：管理服务拒绝保留**具体 code**（如 `inside-gateway-process-tree`、`service-definition-changed`），**共享报告保留 code 与恢复指引，同时移除私有路径与进程 ID**。**换包失败也要把两种原因分开**：`package-recovery-permissions-unsafe`（恢复件权限或链接数）与 `managed-handoff-lease-identity-changed`（记录的租约库路径/文件/父目录变了），其余包失败保留 `global-install-failed`。
- **★配置错误只留"结构"，不留"值"**：**保留 schema 字段名与固定的校验种类**；**用户自定义 map key 变成占位、未知 key 也变成占位**；**任意错误文本与被拒绝的值都不进公开报告**。→ 这既让人能定位字段，又不把用户数据写进可外发的报告。
- **★插件名只在"公开目录内"才出现**，否则不具名。→ 判据：**"能不能分享这份报告"要由字段白名单决定，不由"里面有没有敏感词"决定**；**闭集 code 是可审计性的载体**，自由文本不是。**提升层**：工具（报告字段白名单）/ 工作流（失败归因与共享）/ 可复用 Skill（"结构保留、值脱敏"）。触发词：retain a specific code、shared reports preserve code and recovery guidance、removing private paths and process IDs、package-recovery-permissions-unsafe、managed-handoff-lease-identity-changed、global-install-failed、schema field names、user-defined map keys placeholder、arbitrary error text stays out、plugin names only public catalog。

## r1044C · 换包之后读配置，要换"新进程 + 新包"：老进程读不了新配置，嵌套读要在 spawn 前停（来源：同上；逐串命中 `compatibility config reads from older updaters run in a fresh process using the updated package and its dependencies` / `prints \`candidate-config-read-failed\` with the reader's error or exit reason and leaves the service definition unchanged` / `The reader's stderr is not echoed` / `Reads follow the restored package after a rollback` / `run \`openclaw gateway install --force\` with the same \`--profile\` or \`--dev\` option` / `Node and Bun readers run only one child per read` / `An attempted nested reader stops before spawning and records \`candidate-config-read-recursion\``）
- **★配置兼容性要用"更新后的包"来读**：**老 updater 的兼容配置读取，要在新进程里、用更新后的包及其依赖跑**（2026.9.4 起的更新也如此）。用旧进程读新配置，读到的是旧 schema 的理解，结论不可信。
- **★读失败要"报原因、不改服务"**：可选读失败 → 打印 **`candidate-config-read-failed`**，带 **reader 的错误或退出原因**，并**保持服务定义不变**；**reader 的 stderr 不回显**（可能含敏感内容）。**回滚之后，读取要跟着恢复后的包走**。更新结束后用**更新过的 CLI** 看问题，再用**与更新相同的 `--profile` / `--dev`** 跑 `gateway install --force` 刷新服务定义。
- **★读取要防递归**：**Node 与 Bun 每次读取只起一个子进程**；**尝试嵌套读取时在 spawn 之前就停下**并记 **`candidate-config-read-recursion`**；两种 runtime 的同步/异步读取走**同一结果通道**，配置诊断与结果分开。
- → 判据：**"谁能读懂这份配置"取决于跑的是哪份代码**；**读操作也要有深度上限**，否则一个 loader 递归就能把更新拖死。**提升层**：工具（新进程读、单子进程、结果通道）/ 工作流（失败后的刷新顺序）/ 可复用 Skill（"用新代码读新配置"）。触发词：fresh process using the updated package、candidate-config-read-failed、leaves the service definition unchanged、stderr is not echoed、follow the restored package after rollback、gateway install --force with same profile、one child per read、candidate-config-read-recursion、same result channel。

## r1044C · 想停"自己的服务"，得有带 ownership 的 helper：普通命令没有这个权限（来源：同上；逐串命中 `Control UI updates use a verified helper to stop and restart the managed Gateway` / `the helper carries its live update ownership into LaunchAgent activation` / `ordinary commands inside the Gateway still cannot stop their own service` / `If an older installed updater reports \`managed-service-stop-failed\` before activation, the candidate has not replaced that updater` / `Update from an external terminal using the same installation owner, then retry the Control UI update`）
- **★"在服务里面"不等于"能操作这个服务"**：Control UI 的更新走**已验证的 helper** 去停/起托管 Gateway；**macOS 上 helper 把 live update ownership 带进 LaunchAgent 激活**；而 **Gateway 内的普通命令仍然不能停自己的服务**。这是有意的权限隔离，不是 bug。
- **★`managed-service-stop-failed` 说明"换的还是老 updater"**：在激活之前报这个错，意味着**候选还没替换掉那个老 updater**——不要在 UI 里反复重试；**从外部终端、用同一安装 owner 更新**，再回来重试 Control UI 更新。
- → 判据：**自停权限要由"带 ownership 的专用通道"授予**，不能靠"我就在这个进程里"推断；**失败信息要能指出"问题在驱动版本，不在操作"**。**提升层**：工具（helper 与 ownership 传递）/ 工作流（外部终端兜底）/ 可复用 Skill（"自停需授权通道"）。触发词：verified helper to stop and restart、carries its live update ownership into LaunchAgent activation、ordinary commands cannot stop their own service、managed-service-stop-failed、candidate has not replaced that updater、update from an external terminal with same owner。

## r1044C · 重启的间歇失败多半是竞态：先给"已验证进程"到启动 deadline 去接管 ownership，再发信号（来源：同上；逐串命中 `restart preparation allows its verified process up to the normal startup deadline to replace missing or dead Gateway ownership before signaling it` / `This avoids an intermittent \`restart-unhealthy\` result when an older updater starts the updated service before asking the new installation to restart it` / `Missing ownership after the deadline and unrelated process locks still refuse the restart` / `The fix runs in the new installation, so it also applies to the next update`）
- **★"起来了吗"与"接管了吗"是两件事**：原生服务启动后，**restart 准备阶段要给这个已验证进程"到正常启动 deadline"的时间，去替换缺失或已死的 Gateway ownership，然后才发信号**。否则会出现"进程活着、ownership 还没写好"的窗口，被误判成 `restart-unhealthy`。
- **★宽限不等于放过**：**过了 deadline 仍然没有 ownership、或有无关进程锁 → 依旧拒绝重启**。修复**跑在新安装里**，所以对**下一次**从旧版本发起的更新也生效——这类修复不是"下次装就好"，而是"这次装完，下次受益"。
- → 判据：**间歇性失败先怀疑"两个正确动作之间的顺序"，而不是"服务不稳定"**；**给宽限必须带 deadline，否则就是把故障变成等待**。**提升层**：工具（ownership 接管与 deadline）/ 工作流（重启顺序）/ 可复用 Skill（"先接管后发信号"）。触发词：up to the normal startup deadline、replace missing or dead Gateway ownership before signaling、intermittent restart-unhealthy、missing ownership after the deadline、unrelated process locks still refuse、fix runs in the new installation。

## r1045A · 自更新的"第一跳"修不了自己：修好的是下一版，坏的这一版只能手动过一次（来源：docs.openclaw.ai `install/updating.md` 145,301B / `513cc795dd05`，2026-12-03 r1045A 重拉；逐串命中 `The routing and explicit Bun selection described above apply only when the updater driving the update contains this fix` / `Installing a newer candidate cannot change that first hop` / `A newer candidate cannot repair that first update` / `The fix applies to updates **from** the fixed version; it does not repair the 2026.9.4 macOS handoff in place` / `changing the target or adding \`--no-restart\` cannot repair the installed updater`）
- **★"修好了"默认从下一个版本开始生效**：真正执行更新的，是**已经装在那里的 updater**；新候选里的修复**改不了这一次的第一跳**。所以"装个新版就好了"是错的——老 updater 在 staging 之前就拒绝时，它根本走不到新代码。
- **★坏的那一版要走一次手动迁移**：保留 **owner / 安装前缀 / state 与配置**，在**独立 shell 或终端**里跑手册里的包管理器流程（`pnpm add -g --allow-build=openclaw openclaw@VERSION`），**先备份、经真正的 supervisor 停 Gateway**；不要用 npm 覆盖 pkg/Ports 所有的文件。
- **★`--no-restart` 不是万能逃生门**：它只免掉重启，**不解除被钉住的运行时要求**；受保护的 service 定义仍要求它自己的 runtime 兼容。
- → 判据：**"这次能不能修"要看"谁在执行"而不是"最新版有没有这个能力"**；**凡是自更新系统，修复都要标注"from 哪个版本起生效"**。**提升层**：工作流（第一跳 vs 后续跳）/ 工具（手动迁移流程与 owner 保持）/ 可复用 Skill（"修复的生效边界"）。触发词：updater driving the update contains this fix、cannot change that first hop、cannot repair that first update、fix applies to updates from the fixed version、does not repair in place、--no-restart cannot repair the installed updater。

## r1045A · 快路径查"身份"，慢路径查"内容"：全量指纹只留给恢复与修复（来源：同上；逐串命中 `the freshly installed private candidate is checked by directory identity, package version, and launchers instead of repeated full-tree scans` / `Content changes inside that private candidate during publication are not detected` / `Its full fingerprint is retained for recovery; resumed publication and repair still verify package contents`）
- **★正常路径用廉价身份，异常路径才用全量内容**：一次不中断的包更新里，刚装好的私有候选只按**目录身份 + 包版本 + launcher** 校验，**不再重复全树扫描**——省掉的是每次更新都要付一遍的 O(全量) 成本。
- **★要诚实承认这个快路径的盲区**：**发布过程中候选内部的内容变化不会被发现**；所以**全量指纹必须留下来**，**续传发布与修复仍按内容校验**。
- → 判据：**"校验强度"要跟"路径"绑定**——热路径用身份，恢复路径用内容；**降本的前提是把被放弃的那部分检测显式记成已知盲区**，而不是假装还在查。**提升层**：工具（两级校验）/ 工作流（发布 vs 恢复分流）/ 可复用 Skill（"快慢双轨验证"）。触发词：directory identity、package version、launchers instead of repeated full-tree scans、content changes not detected、full fingerprint retained for recovery、resumed publication and repair still verify contents。

## r1045A · 路径要按"值"重写、按阶段验收：staging 期指回暂存区就停，激活后目标不存在就回滚（来源：同上；逐串命中 `Each shell word is rewritten by value, so every quoting form pnpm writes is covered` / `including the quoted \`"$basedir_abs"/'\` form and paths that contain \`'\`, \`"\`, \`$\`, spaces or backslashes` / `A staged launcher that still points into the update stage stops the update before the Gateway is stopped` / `After activation, a published launcher whose target does not exist fails the update, and the package transaction restores the previous launchers` / `A launcher format the updater cannot read only produces a warning with repair guidance`）
- **★改路径不能做字符串替换**：**每个 shell word 按值重写**，才能覆盖 pnpm 写出的所有引号形式，以及含 `'`、`"`、`$`、空格、反斜杠的路径；按模式匹配替换必然漏。
- **★验收要卡在两个阶段**：**staging 阶段的 launcher 仍指回暂存目录 → 在停 Gateway 之前就停手**；**激活后发布出来的 launcher 目标不存在 → 判本次更新失败，并由事务恢复上一批 launcher**；**读不懂的 launcher 格式只警告 + 给修复指引**，不猜着改。
- → 判据：**"写对了"要用"它指向的东西还在不在"来验收**，而不是"写操作没报错"；**看不懂的格式选择不动，是正确行为**。**提升层**：工具（按值重写与两阶段验收）/ 工作流（停服前拦截、激活后回滚）/ 可复用 Skill（"路径改写与阶段验收"）。触发词：rewritten by value、every quoting form、paths that contain quotes/dollar/spaces/backslashes、staged launcher still points into the update stage、stops before the Gateway is stopped、target does not exist、restores the previous launchers、cannot read only produces a warning。

## r1045A · 运行时由"服务钉的那个"决定，不由 PATH 决定：拒绝时把四个对象都点名（来源：同上；逐串命中 `Registry package updates inspect the exact target's Node requirement before staging or running package lifecycle scripts` / `The updater prefers the inspected managed service's Node executable` / `A compatible service Node is retained even when a different Node on \`PATH\` cannot run the target` / `Refusals name the service and updater runtimes, the \`PATH\` executable, and the inspected Gateway installation root` / `A protected definition or \`--no-restart\` still requires its pinned runtime to be compatible`）
- **★先读目标的引擎要求，再 staging**：在跑包生命周期脚本之前就检查**目标版本要求的 Node 范围**；不兼容直接 `preflight-node-runtime-incompatible`，并给出**目标版本、要求区间、当前选中版本、升级命令**。
- **★用"服务自己的"运行时，忽略环境里的**：优先用被检查的托管服务的 Node；**服务那个 Node 兼容就保留它**，哪怕 PATH 上另一个 Node 跑不了目标；服务运行时变过（如 Homebrew 软链换了版本），且服务可写、更新会刷新定义时，才允许用兼容的 updater/PATH Node。
- **★拒绝信息要能定位到"哪一个运行时"**：点名**服务运行时、updater 运行时、PATH 上的可执行文件、被检查的安装根**。
- → 判据：**"用哪个解释器"是配置事实，不是环境偶然**；**报错不点名具体对象，就等于让人逐个试**。**提升层**：工具（引擎预检与服务运行时优先）/ 工作流（拒绝信息设计）/ 可复用 Skill（"运行时由服务钉死"）。触发词：inspect the exact target's Node requirement before staging、preflight-node-runtime-incompatible、target version、required engine range、prefers the inspected managed service's Node executable、compatible service Node retained、refusals name service and updater runtimes、PATH executable、installation root、protected definition still requires its pinned runtime。

## r1045B · 插件加载错误不进 readiness 闸门：坏插件"这轮关着"，但不能让核心更新判失败（来源：docs.openclaw.ai `install/updating.md` 145,301B / `513cc795dd05`，2026-12-03 r1045B 重拉；逐串命中 `Plugin failures never fail an update` / `A plugin that cannot load ... stays off for that Gateway boot while the Gateway serves; its config and data are kept, and the next start or update retries it` / `Gateway restart and readiness checks ... never count plugin load errors as unhealthy, and plugin-owned Doctor checks do not gate the post-plugin readiness pass` / `Pending plugin data migrations stay warnings`）
- **★"插件坏了"不等于"服务坏了"**：加载不了的插件（例如按旧 SDK 构建）**本次 Gateway boot 保持关闭，服务照常提供**；**它的配置与数据保留**，**下次启动或更新自动重试**。`status` 里给 **Plugins not loaded** 一行、`doctor` 点名 load error——可见、可重试，但不拦路。
- **★readiness 闸门只查"服务能不能服务"**：**重启与 readiness 检查从不把插件加载错误算作 unhealthy**；**插件自有的 Doctor 检查不 gate 插件后的 readiness pass**；**pending 的插件数据迁移保持 warning**。
- **★逐插件结果要能机读**：每个插件的成败留在 `--json` 输出里，不靠"总体成功"掩盖。
- → 判据：**"核心可用"与"扩展可用"是两个闸门**；把可选组件的加载错误塞进主闸门，会让一次小坏件否定一次正确发布。**提升层**：工作流（双闸门）/ 工具（not-loaded 行与 per-plugin 结果）/ 可复用 Skill（"扩展故障不 gate 核心"）。触发词：plugin failures never fail an update、stays off for that Gateway boot、config and data are kept、next start or update retries、Plugins not loaded、plugin-owned Doctor checks do not gate、pending migrations stay warnings、individual outcomes in --json。

## r1045B · 允许换源的前提是"信任边界没破"：安全/完整性拒绝一律不许 fallback（来源：同上；逐串命中 `the updater tries its declared trusted npm source for that same version, honoring catalog pins` / `Security and integrity refusals do not permit a source fallback` / `a compatible working installation stays in place with a version-skew warning and an \`openclaw plugins update\` retry instruction`）
- **★可用性回退只在"声明过的信任源"之间**：官方运行时插件没发这个版本时，可以试**它声明的 trusted npm 源的同版本**，并**遵守 catalog pin**。
- **★安全与完整性拒绝是硬边界**：**不允许换源绕过**——签名/完整性不过，就停在这个插件上，不改道去别的源找"能装的同版本"。
- **★两个源都给不了，就保留可用安装**：**version-skew warning + 明确 retry 指令**（`openclaw plugins update`），**不降级成不可用状态**。
- → 判据：**"装不上"可以退，"不可信"不能退**；**fallback 的合法范围由信任声明决定，不由成功率决定**。**提升层**：工作流（失败分级）/ 工具（trusted source 与 pin）/ 可复用 Skill（"安全拒绝不换源"）。触发词：declared trusted npm source for that same version、honoring catalog pins、security and integrity refusals do not permit a source fallback、compatible installation stays in place、version-skew warning、plugins update retry。

## r1045B · 诊断可以后置，实证不能后置：lint 失败只记账，readiness 发现与未验证进程仍阻塞（来源：同上；逐串命中 `After the candidate takes ownership of finalization, optional diagnostics with complete lint coverage can run after verified readiness` / `Their warnings and retry commands remain in the update report while the Gateway serves` / `If post-plugin lint execution cannot finish because of lock contention, a timeout, or an inspection failure, the verified core update continues with a recorded warning and the original lint diagnostics` / `Concrete readiness findings and unverified process cleanup still block completion`）
- **★把检查分成"必须之前"与"可以之后"**：候选接管 finalization 后，**完整 lint 覆盖的可选诊断可以放到 verified readiness 之后跑**；**警告与重试命令留在更新报告**，**Gateway 已开始服务**。
- **★后置检查失败只记账**：锁竞争、超时、检查本身失败 → **已验证的核心更新继续**，记录 warning + 保留原始 lint 诊断；需要时 `openclaw update repair` 重试（要排他访问就先停 Gateway）。
- **★两类不可后置**：**具体的 readiness 发现** 与 **未验证进程清理** —— 它们**仍然阻塞完成**。
- → 判据：**"能后置"的判据是"它不改变服务是否可用"**，不是"它跑得慢"；**把实证类检查挪到后面，等于用速度换掉结论**。**提升层**：工作流（检查分层）/ 工具（报告留痕与 repair）/ 可复用 Skill（"诊断可降级、实证不可"）。触发词：optional diagnostics with complete lint coverage、after verified readiness、warnings and retry commands remain in the report、lock contention / timeout / inspection failure、continues with a recorded warning、concrete readiness findings、unverified process cleanup still block。

## r1045B · 预演要用"将要上线的那份配置"：策略证明按复制部署判，真实漂移照样失败（来源：同上；逐串命中 `Doctor and policy checks use the copied deployment settings, so an accepted policy attestation remains valid for an unchanged deployment` / `Only after these checks finish does the canary apply its temporary token, disable Tailscale and Control UI` / `Genuine policy drift still fails validation; no attestation pin is changed or skipped` / `The canary uses a temporary loopback Gateway port and suppresses background listeners`）
- **★canary 读的是复制出来的部署设置**：策略检查因此对**未变化的部署**仍认已接受的 attestation；**先完成这些检查，再施加临时 token、关掉 Tailscale/Control UI、抑制后台监听**（MCP Apps sandbox、browser control、channel services），这样**在跑的服务继续占着自己的端口**。
- **★复演的环境改动要"最小且可回收"**：临时 loopback 端口 + 临时 token，只作用于预演进程。
- **★证明不因"反正是演练"而放宽**：**真实策略漂移仍然失败，不跳过也不改写 attestation pin**。
- → 判据：**预演的输入必须等于上线输入**，否则验的是另一个系统；**预演可以改环境，不可以改判据**。**提升层**：工作流（复制部署 + 先查后改）/ 工具（loopback canary 与临时凭证）/ 可复用 Skill（"预演即上线配置"）。触发词：copied deployment settings、accepted policy attestation remains valid、temporary loopback Gateway port、suppresses background listeners、temporary token、disable Tailscale and Control UI、genuine policy drift still fails、no attestation pin changed or skipped。

## r1045C · 长等待要每秒回问"我还有没有权停"：每个"接受"动作之前再审一次（来源：docs.openclaw.ai `install/updating.md` 145,301B / `513cc795dd05`，2026-12-03 r1045C 重拉；逐串命中 `the updater observes live update authority about once per second` / `Authority is checked again before accepting each ready endpoint or recording a startup warning` / `Revocation may therefore take about one second to stop an idle wait, without authorizing an intervening effect` / `Cancellation, process exit, and startup deadlines remain checked at every poll`）
- **★等待本身也要可撤销**：canary 等 HTTP ready 时，**每秒观察一次 live update authority**；**取消、进程退出、启动 deadline 在每次轮询都检查**。
- **★"接受"是副作用，不是观察**：**接受每个 ready 端点、或写一条 startup warning 之前，再查一次 authority**；所以**撤销最慢约 1 秒生效，但不会为这 1 秒内的动作背书**。
- **★旧 updater 拿不到新行为**：这条必须在**正在跑的那个 updater** 里；新候选改不了老 driver 的轮询。
- → 判据：**长循环里，"我还能继续吗"要和"我要落一个结果"绑在一起问**，不能只在循环开头问一次。**提升层**：工具（轮询与提交前复查）/ 工作流（撤销时延声明）/ 可复用 Skill（"提交前再审授权"）。触发词：observes live update authority about once per second、checked again before accepting each ready endpoint、cancellation, process exit, startup deadlines checked at every poll、revocation about one second、without authorizing an intervening effect。

## r1045C · 进度标记不许顶替失败原因：老的读端必须还能看到真实错误（来源：同上；逐串命中 `Candidate startup progress is emitted only when the driving updater announces support, so older updaters ... retain actual startup errors instead of mistaking a progress marker for the failure reason` / `Startup failure reports retain the last meaningful stderr diagnostic and the end of bounded log lines, with secrets redacted` / `Canary progress markers do not replace the failure reason`）
- **★进度通道要"协商开启"**：候选只在**驱动的 updater 声明支持**时才发 progress 标记；否则老 updater 会把 **progress marker 误当成失败原因**。
- **★失败报告保住"最后一条有意义的诊断"**：**最后一条有意义的 stderr + 有界日志尾部**（秘密已脱敏），progress 标记**不覆盖**失败原因。
- **★这条归已安装的 updater 所有**：老 updater 第一次更新时**仍按它自己的旧诊断行为**，不假装已经变好。
- → 判据：**"在看进度"和"知道为什么失败"是两条通道，不能共用一条字符串**；**新语义要向后兼容老的读端**。**提升层**：工具（日志与进度通道分离）/ 工作流（失败报告构造）/ 可复用 Skill（"进度不替代原因"）。触发词：progress is emitted only when the driving updater announces support、mistaking a progress marker for the failure reason、last meaningful stderr、end of bounded log lines、secrets redacted、progress markers do not replace the failure reason。

## r1045C · 预演只带"引用"，不带凭据：SecretRef 在复制配置里仍是引用，真解析交给正式激活（来源：同上；逐串命中 `exec SecretRef providers are deferred and their owners start cold with a recorded warning` / `Provider prerequisites such as a 1Password service-account token stay in the serving state directory; rehearsal does not copy them or run a resolver against that directory` / `SecretRefs remain references in the copied configuration` / `Credential availability is checked by the normally activated Gateway`）
- **★复制环境不等于复制秘密**：私有预演里 **exec SecretRef provider 被延后**，其 owner **冷启动并记一条 warning**；**provider 的前置物（如 1Password service-account token）留在正在服务的 state 目录，预演既不复制、也不拿那个目录跑 resolver**。
- **★配置里保留"引用"形态**：SecretRef 在复制配置里**仍是引用**；**凭据可用性由正式激活的 Gateway 检查**。
- → 判据：**沙箱/预演的安全边界是"秘密不落第二份"**；**验证"能不能连"不该以"把钥匙复制过去"为代价**。**提升层**：工具（SecretRef 延后解析）/ 工作流（预演准备）/ 可复用 Skill（"只带引用"）。触发词：SecretRef providers deferred、owners start cold with a recorded warning、service-account token stays in the serving state directory、rehearsal does not copy them、SecretRefs remain references、credential availability checked by the normally activated Gateway。

## r1045C · 预算按阶段各自核算，总上限仍然绝对：慢快照不许吃掉下一个检查的时间（来源：同上；逐串命中 `Candidate validation uses separate size-aware allowances for snapshots and each runtime check` / `Slow snapshots and Doctor no longer consume the next check's allowance or trigger an additional 30-minute limit for the whole validation` / `An explicit \`--timeout\` still bounds the overall update from admission; phases do not reset it` / `Progress remains diagnostic and does not renew the allowance`）
- **★每个阶段一份"按体量算"的额度**：快照与**每个** runtime 检查**各自**有 size-aware allowance；**慢快照/慢 Doctor 不再挤占下一项**，也不再触发"整体再加 30 分钟"。
- **★显式总超时从准入起算，阶段不重置**：`--timeout` 仍然约束**整个更新**，任何阶段切换都**不能把表拨回**。
- **★进度不是续命**：progress 只作诊断，**不续额度**；异常慢的存储只能**显式超时后重试**。
- **★可观测性写入可降级，结论性写入不可**：update-history 的 timed-out commit admission 最多重试 **3 次**、每次之间**释放 SQLite writer**；普通进度记不下（含 dispatch 前的队列容量拒绝）→ **warning 并继续验证**；**必需的 recovery 与 terminal 记录 → 报失败，不许无限重试**。
- → 判据：**"分阶段"是为了隔离慢邻居，不是为了放宽总闸**；**日志可以丢，结论不能丢**。**提升层**：工作流（预算分层）/ 工具（提交重试与 writer 释放）/ 可复用 Skill（"分期预算 + 绝对总限"）。触发词：separate size-aware allowances、slow snapshots do not consume the next check's allowance、explicit --timeout still bounds the overall update from admission、phases do not reset it、progress does not renew the allowance、retry a timed-out commit admission at most three times、releasing the SQLite writer、required recovery and terminal records report a failure。

## r1046A · 更新器自己完不成的迁移，交给"活得比它久"的恢复作业（来源：docs.openclaw.ai `install/updating.md` 145,594B / `3f7a88800364`，2026-12-03 r1046A 重拉；逐串命中 `starts a recovery job that outlives the updater and the Gateway restarts` / `a transient systemd user service (\`openclaw-update-recovery\`) or a separate launchd job in your login session` / `The updater then reports this one update as failed` / `fast-forwards the checkout's branch to the release's commit` / `rebuilds the checkout ... while that release serves` / `records the outcome for \`openclaw update status\``）
- **★谁来做取决于"谁能活着"**：数据库迁移**不能在被替换的那个 updater 进程里完成**，所以要起一个**比 updater 与 Gateway 重启都活得久**的恢复作业（Linux 的 transient systemd user service `openclaw-update-recovery`；macOS 登录会话里的独立 launchd job `ai.openclaw.update-recovery`）。
- **★恢复作业的四步是有序的"服务优先"**：**等 updater 退出** → **把 checkout 分支 fast-forward 到 release 的 commit** → **用 updater 构建的那个 release 重启 Gateway，让它在启动时迁移** → **在那个 release 正在服务的同时重建 checkout**（`pnpm install --frozen-lockfile` + `pnpm build`）→ 再重启到重建后的 checkout → 清掉旧链接与 releases 并把结果记进 `update status`。
- **★停机时间被压到两次重启**：第一次等于 boot migration 的时长，第二次几秒；**重建阶段服务不停**——这就是"先能服务、再补构建"的次序。
- → 判据：**"必须在新版进程里做"的步骤，要交给不受旧进程生命周期约束的作业**；**更新器报 fail 不等于没在推进**，报告里必须写清"谁在收尾、怎么跟"。**提升层**：工具（transient service / launchd job）/ 工作流（收尾职责移交）/ 可复用 Skill（"恢复作业要活过重启"）。触发词：recovery job that outlives the updater, transient systemd user service, openclaw-update-recovery, launchd job, fast-forwards the checkout's branch, rebuilds while that release serves, records the outcome for update status。

## r1046A · 回滚点由"数据有没有被迁移"决定，不由"哪一步报错"决定（来源：同上；逐串命中 `If the release fails to start before it migrated anything, the recovery puts the previous build back and it serves` / `If something fails after the migration ... the Gateway keeps serving the release` / `the recorded outcome and the job's log name the one command that finishes the update` / `Nothing in the checkout is reset, stashed or forced` / `the command puts the link back if it had removed it, starts the previous service again and exits non-zero`）
- **★迁移前失败 = 回旧版**：release **在迁移任何东西之前**起不来 → 恢复作业**把上一个 build 放回并让它服务**，这是干净的撤回。
- **★迁移后失败 = 留在新版、只补构建**：例如 checkout 里的 `pnpm build` 失败 → **Gateway 继续服务这个 release**，日志与记录给出**一条**收尾命令 `pnpm install --frozen-lockfile && pnpm build && openclaw gateway install --force`；**checkout 里的东西不 reset、不 stash、不 force**。
- **★失败也要把系统还原到"可服务"状态**：命令中途失败时**把删掉的 link 放回、重启上一个服务、非零退出**——不是留下半截。
- → 判据：**"能不能回滚"取决于数据是否已经被单向后写**；迁移之后再说"回滚代码"是假回滚。**提升层**：工作流（失败分级）/ 工具（一条命令收尾与 link 复原）/ 可复用 Skill（"以迁移为界分回滚"）。触发词：before it migrated anything, puts the previous build back, keeps serving the release, one command that finishes the update, nothing is reset stashed or forced, puts the link back, exits non-zero。

## r1046A · "打印原因、什么都不改"是自动恢复的前置闸门（来源：同上；逐串命中 `The check prints the reason and the by-hand rebuild below instead, and changes nothing, when the recovery cannot run` / `another platform, no systemd user manager or no launchd login session` / `a Gateway service that is stopped or runs another installation, a dirty checkout or one that cannot fast-forward` / `an \`openclaw\` command on \`PATH\` from another installation, less than 4 GiB free, no \`pnpm\`, or unreadable schema versions` / `Running \`openclaw update\` again stops at the same point with the same message`）
- **★先把"能不能自动做"判成闭集**：另一平台、没有 systemd user manager 或 launchd 登录会话、Gateway 已停或跑的是另一个安装、checkout 脏或不能 fast-forward、PATH 上有别的安装的 `openclaw`、**可用空间 < 4 GiB**、没有 `pnpm`、schema 版本读不出来——**任一命中就不动手**。
- **★不动手时要给出等价的手工路径**：打印原因 + 逐条可粘贴的重建命令（含默认 state 目录与 `OPENCLAW_STATE_DIR` 的分支），**且一个字节都不改**。
- **★失败要可复现地停在同一处**：再跑 `openclaw update` **停在同一位置、同一条消息**，直到 checkout 被手工重建——这防止"重试几次碰巧过一半"。
- → 判据：**自动化的边界要显式枚举；边界外一律"零改动 + 给人可执行替代"**，不做"尽力而为"的猜测式修复。**提升层**：工具（前置条件判定）/ 工作流（交回人工）/ 可复用 Skill（"不能安全做就什么都不做"）。触发词：prints the reason and changes nothing, when the recovery cannot run, no systemd user manager, dirty checkout, cannot fast-forward, less than 4 GiB free, unreadable schema versions, stops at the same point with the same message。

## r1046A · 重启前先交还读连接：让继任者原地迁移同一个 sqlite 路径（来源：同上；逐串命中 `The updater releases its shared-state readers before restarting the Gateway so the successor can migrate \`state/openclaw.sqlite\` in place under exclusive custody` / `It retires admissions after restart settles, including on failure` / `reopens by path for plugin convergence, owed steps, and the final run record` / `SQLite database pathname changed while its worker owner is active` / `the next plain \`openclaw update\` reports \`already-current\` and converges plugins`）
- **★热迁移靠"让位"，不靠"换文件"**：updater 在重启 Gateway **之前释放自己的 shared-state readers**，继任者才能以**独占托管**在**原路径**上迁移 `state/openclaw.sqlite`；重启 settle 后（**包括失败**）退役 admissions，再**按路径重开**做 plugin convergence、owed steps 与最终 run record。
- **★换文件会制造"人没事、账不平"的假故障**：旧的 copy-and-swap 目标会**替换 sqlite 文件**，于是即使目标已在服务，也会报 `post-update-failed`（`SQLite database pathname changed while its worker owner is active`）。
- **★历史记录能自愈**：如果那一次 first hop 的记录说 target 已在服务，**下一次普通 `openclaw update` 会报 `already-current` 并收敛插件**——不需要手工"修"。
- → 判据：**"同一个库"要按路径与所有权认定**；**迁移前先退场的是读者，不是文件**。**提升层**：工具（reader handoff / 独占托管）/ 工作流（重启次序）/ 可复用 Skill（"先让位再迁移"）。触发词：releases its shared-state readers, in place under exclusive custody, retires admissions after restart settles, reopens by path, SQLite database pathname changed while its worker owner is active, reports already-current and converges plugins。

## r1046A · 候选清点用一次只读事务取元数据，快照"只拷一次"不追静默（来源：同上；逐串命中 `Candidate inventory reads database registrations and the installed plugin index in one read-only transaction instead of copying the whole shared database just for metadata` / `Update schema inspection and rehearsal use SQLite online backup with a pinned read transaction` / `a busy Gateway can keep writing while the copy includes committed WAL data` / `Each acquisition makes one copy instead of retrying until the database becomes quiet` / `Rehearsal records copied pages, bytes, and elapsed time in the update ledger`）
- **★元数据不等于数据**：候选清点只读**注册表 + 已安装插件索引**（**一个只读事务**），**不为了拿元数据去整库拷贝**；需要私有恢复的源才保留快照路径。
- **★一致性靠 pinned read transaction，不靠"等库闲下来"**：SQLite online backup + 固定读事务，**忙碌的 Gateway 可以继续写**，副本包含**已提交的 WAL**；**每次采集只拷一份**，不再"重试到库变安静"。
- **★代价要说清**：rollback-journal 卷上 SQLite 可能**把 writer 的提交延迟到一致读结束**；rehearsal 把 **copied pages / bytes / elapsed** 记进 ledger，并用**保留行 ID** 校验发布副本。
- → 判据：**"要一致"不等于"要停写"**；**"拷不到就再等"是伪解法**——固定读事务 + 一次拷贝才是可复现的做法。**提升层**：工具（online backup / 只读事务）/ 工作流（清点与预演）/ 可复用 Skill（"元数据只读、快照一次"）。触发词：one read-only transaction, instead of copying the whole shared database, pinned read transaction, busy Gateway can keep writing, includes committed WAL data, one copy instead of retrying, copied pages bytes and elapsed time, row IDs preserved。

## r1046B · 插件可用性要在"停服之前"查：查不到只警告，核心更新照走（来源：docs.openclaw.ai `install/updating.md` 145,594B / `3f7a88800364`，2026-12-03 r1046B 重拉；逐串命中 `Package updates also check npm availability for enabled configured plugins before stopping the serving Gateway or replacing the installed core` / `Registry targets are checked early; explicit package artifacts are checked using the privately staged package version before private validation, live-state preparation, or activation` / `A missing plugin version or registry error produces a warning naming the affected plugin; the core update can continue` / `For explicit artifacts, \`--dry-run\` does not stage the package and reports that plugin availability checking remains pending`）
- **★预检时机在"停服"之前**：启用的插件先查 npm 可用性，**在停掉正在服务的 Gateway、替换已装核心之前**完成；registry 目标早查，**显式包工件要用私有暂存的版本去查**（在私有校验、活状态准备、激活之前）。
- **★预检查不出不等于核心不能更新**：插件版本缺失或 registry 报错 → **只产出一条点名插件的 warning，核心更新继续**；而且这条元数据检查**不预留下载**——下载/安装/加载失败仍是核心成功之后的 warning。
- **★`--dry-run` 的能力边界要说清**：registry 目标会把这类 warning 一起给出；**显式工件因为不 stage 包，只能报"插件可用性检查仍未完成"**——不能假装验过。
- **★不用查的要识别**：bundled 与 path 安装的插件**不发 registry 请求**。
- → 判据：**"能不能装上"要在"停了服务之后无法回头"之前问**；**预检失败是警告、不是阻断**，除非它触及核心自身。**提升层**：工具（预检时序与 staged 版本）/ 工作流（失败分级）/ 可复用 Skill（"先查再停"）。触发词：before stopping the serving Gateway, registry targets are checked early, privately staged package version, warning naming the affected plugin, core update can continue, dry-run does not stage, checking remains pending, bundled and path-installed plugins。

## r1046B · 回滚是"逐项对账"，不是"整包还原"：更新之后又被改的东西要留下（来源：同上；逐串命中 `Updaters with plugin-cohort recovery keep the previous npm plugin artifacts, installation records, and matching settings until candidate activation is verified` / `When a plugin's install record, data/settings upgrade obligation, package files, source snapshot, or a config file the update wrote changed after the update, rollback keeps that later change, restores everything that still matches, and completes` / `It records the kept items in an update warning that repair prints and \`openclaw doctor\` shows` / `Recovery still stops for a config file whose path was replaced, for config that fails validation or secret resolution, and for a corrupt recovery journal`）
- **★回滚的材料要留到"激活已验证"**：保留上一个插件 cohort 的 **artifacts + 安装记录 + 匹配的 settings**，激活失败时先恢复 cohort 再重启旧 Gateway；备份发生在插件维护之前。
- **★逐项对账，保留"后来者"**：更新之后若某个插件的**安装记录、数据/settings 升级义务、包文件、源快照、或更新自己写过的 config** 又被改过 → **保留这个后改动，恢复其余仍然匹配的，然后完成**；kept items 写进 warning，`repair` 打印、`doctor` 可见。
- **★三类硬停**：**config 路径被替换**、**config 校验或密解析失败**、**恢复日志损坏** —— 这些不猜，直接停。
- → 判据：**回滚的目标是"回到一致状态"，不是"回到某个字节"**；**把用户后来的改动一起抹掉，是二次破坏**。**提升层**：工作流（逐项对账）/ 工具（cohort 备份与 repair）/ 可复用 Skill（"回滚保留后改动"）。触发词：plugin-cohort recovery, until candidate activation is verified, changed after the update, keeps that later change, restores everything that still matches, kept items in an update warning, path was replaced, corrupt recovery journal。

## r1046B · 恢复命令要绑定"这一次操作"：anchor + operation，临时票不能选后续操作（来源：同上；逐串命中 `each names one operation with required \`--anchor\` and \`--operation\` arguments` / `The initial journal and helper are published together in a private control directory only after both are complete` / `The staging command is valid only before that move; an earlier operation's command cannot select a later operation` / `The helper verifies its own recorded path, identity and content before using that journal` / `\`status\` reads the operation, \`repair\` resumes only its recorded package publication, and \`retire\` removes only its recorded obsolete objects`）
- **★一张票只对一次操作有效**：恢复命令带必需的 **`--anchor` 与 `--operation`**，**每次只命名一个操作**；journal 与 helper **只有两者都完成后才一起发布**到私有控制目录。
- **★临时票与稳定票有时序**：后来的 update 先打印 **temporary staging command**，helper 移动之后才给 **stable command**；**staging 票只在移动前有效，早先操作打印的票选不到后来的操作**。
- **★helper 先自证再用日志**：使用 journal 前校验**自己记录的 path / identity / content**；helper 本身**位于 live package 与一次性恢复目录之外**。
- **★三个动词各有边界**：`status` 只读操作、`repair` 只续它记录的 publication、`retire` 只删它记录的 obsolete objects；恢复 publication 期间**其他包管理器必须停着**。
- → 判据：**恢复凭据要绑到"那一次操作的身份"，否则一张旧票能去动新状态**；**权限按动词切分，比一个万能 repair 安全**。**提升层**：工具（anchor/operation 票据）/ 工作流（临时票时序）/ 可复用 Skill（"一票一操作"）。触发词：required --anchor and --operation, one operation, published together only after both are complete, temporary staging command, valid only before that move, earlier operation cannot select a later operation, verifies its own recorded path identity and content。

## r1046B · 权限自愈只修"权限位"：归属、链接、类型一律交人（来源：同上；逐串命中 `If an updater-owned recovery directory, helper, or journal gains group or other permissions, the updater restores owner-only access and warns with the path, observed mode, and link count` / `On Linux, this also clears the effective POSIX ACL mask; named ACL entries can remain but no longer grant access` / `Foreign ownership, symlinks, unexpected object types, multiply linked files, and permissions that cannot be repaired still require intervention` / `Repairing these private objects does not change package-content fingerprints or authorize recovery of modified package files`）
- **★能自愈的只有一类**：updater 自己的恢复目录/helper/journal 多了 group/other 权限 → **收回 owner-only**，并报 **path、observed mode、link count**；Linux 上**同时清 effective POSIX ACL mask**（named 条目可留着但不再授权），有 `getfacl` 就报出检测到的条目。
- **★不自愈的清单要写死**：**别人的所有权、符号链接、意外对象类型、多链接文件、修不了的权限**——一律要人介入。
- **★修权限不改内容信任**：修这些私有对象**不改变包内容指纹，也不授权恢复被改过的包文件**。
- → 判据：**"能修权限"不等于"能修身份"**；**自愈的边界要按对象类型划，不按"看起来像不像问题"划**。**提升层**：工具（chmod/ACL）/ 工作流（告警字段）/ 可复用 Skill（"只修权限位"）。触发词：restores owner-only access, observed mode and link count, clears the effective POSIX ACL mask, named ACL entries can remain, foreign ownership, symlinks, multiply linked files, does not change package-content fingerprints。

## r1046B · 完成收据可读，但不是"改安装的授权"（来源：同上；逐串命中 `The bounded last receipt remains in the control directory and is readable through \`openclaw update status --json\` as \`packageActivation\`` / `A completed receipt is replaced only by a newly admitted update under current ownership; it is not authority to mutate an installation` / `Historical filesystem or executor-store identities do not have to match today's identities` / `Reboots, remounts, or removal of already-retained evidence do not reopen a closed operation` / `Reading a completed receipt does not rewrite it`）
- **★收据是证据，不是通行证**：bounded last receipt 留在控制目录，`status --json` 的 **`packageActivation`** 可读；**只有"当前所有权下新准入的 update"能替换它**，它**不是修改安装的授权**。
- **★历史身份不必等于今天**：历史 filesystem / executor-store 身份**不要求和今天的身份一致**；**重启、重挂、删掉已保留的证据都不会重开一个已关闭的操作**。
- **★读不改写**：读一份 completed receipt **不会重写它**；新 update 会**先归档旧收据**再准备自己的操作。
- → 判据：**"我能看到它完成"与"我被允许据此动手"是两件事**；证据的只读性要靠"读操作无副作用"来保证。**提升层**：工具（status --json 字段）/ 工作流（归档次序）/ 可复用 Skill（"收据≠授权"）。触发词：bounded last receipt, packageActivation, replaced only by a newly admitted update, not authority to mutate an installation, historical identities do not have to match, does not reopen a closed operation, reading a completed receipt does not rewrite it。

## r1046C · 修复要验"现在装着的那一个"，不重放旧 helper（来源：docs.openclaw.ai `install/updating.md` 145,594B / `3f7a88800364`，2026-12-03 r1046C 重拉；逐串命中 `Explicit repair verifies an installed candidate under current executor ownership, even when the old lease store disappeared or was replaced` / `It does not execute the old helper, so a changed or missing helper and changed retained directories are preserved as evidence rather than required as proof of the live package` / `An unfinished rollback still requires recovery while its package or published launchers remain installed`）
- **★修复的验证对象是"已安装候选 + 当前 executor 所有权"**：**即使旧租约库消失或被替换**，显式 `repair` 仍按**现在谁拥有执行器**来验候选。
- **★不执行旧 helper**：helper 被改过、丢了、保留目录变了，**都只作为证据保全**，**不作为"活包是否成立"的必要证明**——修复不该靠重放一段来源可疑的旧代码。
- **★但未完成的 rollback 还要管**：只要它的**包或已发布 launcher 仍装着**，恢复责任就还在。
- → 判据：**"能修"看的是当前安装的可验证性，不是历史执行器的可用性**；**别把"旧工具跑不起来"误判成"不能修"**。**提升层**：工具（executor ownership 校验）/ 工作流（repair 语义）/ 可复用 Skill（"验现在、不重放过去"）。触发词：verifies an installed candidate, current executor ownership, old lease store disappeared, does not execute the old helper, preserved as evidence, unfinished rollback still requires recovery。

## r1046C · 外部安装已换掉两代包时，只"退役旧日志"，不还原（来源：同上；逐串命中 `If an external install replaced both recorded package generations and every published launcher, the next update retires the stale publication journal with a warning` / `It preserves the journal, helper, and retained package trees for diagnostics` / `It does not restore or delete the current installation` / `Recorded generation inodes are excluded even across device-number changes, so a remount alone cannot qualify`）
- **★先判"是不是被外部换掉了"**：当**记录的两代包与所有已发布 launcher 都被外部安装替换**，下一次 update **带 warning 退役过期的 publication journal**，**保留 journal / helper / 保留包树作诊断**。
- **★退役 ≠ 还原**：**不恢复、也不删除当前安装**——用户后来装的才是现状，恢复旧包等于二次破坏。
- **★"重挂载"不能冒充"被替换"**：**记录代的 inode 在设备号变化下也被排除**，所以单纯 remount 不满足这条路。
- → 判据：**证据指向的对象已经不在了，正确动作是"关账留证"，不是"照旧账重建"**；**区分"被替换"与"编号变了"要靠 inode 级排除**。**提升层**：工具（inode 排除）/ 工作流（退役路径）/ 可复用 Skill（"退役不还原"）。触发词：external install replaced both recorded package generations, retires the stale publication journal, preserves the journal helper and retained package trees, does not restore or delete the current installation, recorded generation inodes are excluded, remount alone cannot qualify。

## r1046C · 租约库没了还能不能结算，取决于"有没有开始搬文件"（来源：同上；逐串命中 `when the recorded lease database is missing or its identity has changed and the live installation is still the recorded previous or candidate package` / `Candidate content and launchers must pass verification` / `A publication that was still moving its files into the recovery directory, or had recorded its publish intent, cannot be settled without that lease database: nothing else proves that the original updater has exited` / `all refuse with \`managed handoff lease database identity changed\`` / `If a reboot or temporary-directory cleanup removes the lease database before publication starts, recovery can retire a \`prepared\` journal with no publication intent or published launchers`）
- **★可结算的两个前提**：租约库缺失或身份变化时，**活安装仍是记录的 previous 或 candidate 包**，且**候选内容与 launchers 通过校验**；结算**只留证 + warning，不重启 Gateway、不安装包**。
- **★已经开始搬 = 一律拒绝**：**正在把文件搬进恢复目录、或已记录 publish intent** 的 publication，**没有租约库就无法结算**——因为**没有别的东西能证明原 updater 已退出**；`update` / `update repair` / 记录里的恢复命令统一报 `managed handoff lease database identity changed`，走手工重装再 update。
- **★还没开始 = 可以退役**：重启或临时目录清理在 publication 开始前删掉租约库时，**`prepared` 且无 publish intent、无已发布 launcher** 的 journal 可以退役，但**先核对活包、launcher 目录与每个 launcher 仍是记录身份**。
- → 判据：**"缺证据"能不能继续，取决于"那一步是否已经产生了不可逆副作用"**；没开始可以关账，开始了只能交人。**提升层**：工具（租约身份校验）/ 工作流（缺证分流）/ 可复用 Skill（"以是否已动作为界"）。触发词：lease database is missing, identity has changed, still the recorded previous or candidate package, candidate content and launchers must pass verification, still moving its files, recorded its publish intent, nothing else proves the original updater has exited, managed handoff lease database identity changed, prepared journal with no publication intent。

## r1046C · 清理失败只是 warning，但"关账"和"清证据"必须分开（来源：同上；逐串命中 `After the transaction verifies its selected installation, cleanup failures are warnings` / `Changed old package trees, old helpers, and unexpected backup contents are preserved, not restored or deleted` / `The updater durably closes their recovery operation and attempts to archive the evidence` / `If completed evidence cannot be archived, a later update retains it and uses the ordinary package-swap path without standalone publication recovery. Its warning names that limitation`）
- **★验证过所选安装之后，清理失败降级为 warning**：不因为清不掉旧目录就把一次成功更新判死。
- **★但"保留"是默认，不是失败**：**变过的旧包树、旧 helper、意外备份内容一律保全，不还原不删除**——它们可能是唯一的现场。
- **★关账与归档解耦**：updater **先把恢复操作持久关闭**，再尝试归档证据；**归档不了就留给下一次 update 保留**，并**退回普通换包路径（不带独立 publication recovery）**，warning 里点名这个限制。
- → 判据：**"操作结束"与"现场清空"是两件事**；**降级路径要写在 warning 里**，否则下一次没人知道为什么少了独立恢复。**提升层**：工具（归档/关闭分离）/ 工作流（降级路径声明）/ 可复用 Skill（"关账不清场"）。触发词：cleanup failures are warnings, changed old package trees, unexpected backup contents are preserved, durably closes their recovery operation, attempts to archive the evidence, cannot be archived, ordinary package-swap path, warning names that limitation。

## r1047A · 原子交换被杀死在"两次移动之间"：往空隙里补装，而不是重装整机（来源：docs.openclaw.ai `install/updating.md` 145,594B / `3f7a88800364`，2026-12-03 r1047A 重拉读 1300–1510；逐串命中 `A publication without an atomic exchange was killed between its two moves` / `publishes the recorded candidate into the gap and then verifies it as above` / `openclaw cannot start from that installation, so the printed recovery command is the usual way to finish this one`）
- **★症状是"既没旧包也没新包"**：不带原子交换的发布在**两次移动之间**被杀 → 目录里既没有可用包、也没有完成安装；`openclaw` **从这个安装根本起不来**。
- **★正确动作是"把记录的候选补进空隙"**：update 或 `update repair` 一旦到达该安装的准入，就**把 journal 里记录的候选发布进这个空档**，再按"候选已安装"的同样规则验证（dist 清单、manifest、launcher、所有权）。
- **★补装不等于重装**：不动系统其它部分、不删证据；因为 CLI 起不来，**打印的恢复命令是完成它的常规路径**。
- → 判据：**"半装"要按"补齐到可验证"处理，不按"安装损坏"重装**；先判断处于哪一段（未开始 / 搬家中 / 两移动之间 / 候选已就位），再选动作。**提升层**：工具（准入时补装）/ 工作流（按段分流）/ 可复用 Skill（"补空隙、不重来"）。触发词：without an atomic exchange, killed between its two moves, publishes the recorded candidate into the gap, cannot start from that installation, printed recovery command。

## r1047A · 恢复的拒绝清单：五类别硬停，claim 之下不接管（来源：同上；逐串命中 `Another updater or its helper still holds the installation` / `already holds a reclaimed handoff or cancelled-update claim ... Repair does not resume an interrupted publication under that claim` / `A different OpenClaw build wrote the journal` / `A dry run previews the settlement without changing recovery artifacts, and cannot check that the original updater has exited`）
- **★必须拒绝并保留工件的五类**：① 另一个 updater 或其 helper 仍持有安装（等它退出再 repair）；② `update repair` **已持有 reclaimed handoff 或 cancelled-update claim**——**不在这个 claim 下恢复别人的 publication**，只报它的恢复命令；③ 租约库缺失/被替换且 publication **已开始搬文件**；④ 已安装包、launcher 或恢复目录**与 journal 记录不符**（报具体不符项，手工重装会 supersede 该操作）；⑤ rollback 进行中、候选验证失败、或 **journal 由不同 build 写入**。
- **★`--dry-run` 的边界要写清**：能**预览结算结果、不改恢复工件**，但**无法证明原 updater 已退出**——**所以 dry-run 通过不等于可以恢复**。
- → 判据：**"能不能恢复"由"持有者是谁 + 记录是否对得上 + 谁写的 journal"三问决定**；**任何一条不满足就停手报命令**，不要用"重装一把"掩盖身份不明。**提升层**：工作流（恢复准入）/ 工具（claim 检查）/ 可复用 Skill（"五类拒绝清单"）。触发词：still holds the installation, reclaimed handoff, cancelled-update claim, does not resume under that claim, different build wrote the journal, dry run cannot check the original updater has exited。

## r1047A · 托管服务交接只做"观察"，不替用户改状态（来源：同上；逐串命中 `the handoff checks whether that original version is still serving and records the outcome` / `A stopped Gateway or unavailable health check is reported with its reason` / `This observation does not restart the service or mark the attempted update successful`）
- **★失败点在"停原 Gateway 之前"时，先看原版本还在不在服务**：handoff 只**检查并记录结果**（在服务 / 已停 / 健康检查不可用），**不重启服务、不把这次更新标成成功**。
- **★"不可用"要单独成一类**：健康检查本身挂了，不能当"服务挂了"，也不能当"还活着"；**报原因，不猜**。
- → 判据：**观察类动作永远不产生状态变更**；更新是否成功，只由"验证过的安装 + 完成的迁移"决定，不由"服务看起来还在"决定。**提升层**：工作流（交接观察）/ 可复用 Skill（"观察不改状态"）。触发词：before stopping the original Gateway, checks whether that original version is still serving, records the outcome, unavailable health check, does not restart the service, does not mark the attempted update successful。

## r1047A · SQLite 恢复按"身份 + 大小 + 内容"判定，时间戳变化不算变（来源：同上；逐串命中 `SQLite recovery and rollback custody verify file identity, size, and content` / `Timestamp-only changes are accepted after verifying identical bytes` / `including on older Linux kernels where reported file creation time changes after ordinary writes or hard-link removal` / `replaced files or changed database or journal bytes still require recovery by their owner`）
- **★三验：文件身份、大小、内容**；**只有时间戳变、字节相同 → 接受**。
- **★为什么必须容忍时间戳**：**老 Linux 内核上，普通写入或删除硬链接都会改"创建时间"**——按时间戳判"文件被换过"会把正常写误判成篡改。
- **★真正的变更仍归 owner**：**文件被替换、或 DB/journal 字节变了**，一律交原主人恢复，不做"看起来差不多就放行"。
- → 判据：**判定"变没变"用内容指纹，不用 mtime/ctime**；时间戳只能当线索，不能当证据。**提升层**：工具（三验）/ 工作流（回滚取证）/ 可复用 Skill（"字节相同即未变"）。触发词：file identity, size, and content, timestamp-only changes, identical bytes, older Linux kernels, file creation time changes, changed database or journal bytes, recovery by their owner。

## r1047A · 回滚不重放检查点、不反迁移；快照归"已在跑的那个 updater"（来源：同上；逐串命中 `Package recovery does not replay a full-state checkpoint or reverse database migrations` / `Automatic rollback keeps compatible databases in place, preserving newer writes` / `If the previous runtime cannot read the current databases, the updater retains the candidate and recovery artifacts and reports why rollback was refused` / `checks the installed candidate's schemas before restarting a Gateway stopped by the update` / `A later verification error does not make the previous package compatible with migrated state` / `The installed updater owns snapshot capture; staging a newer candidate cannot change that behavior in an already-running older updater` / `Rollback snapshots settle local SQLite writers under maintenance ownership before capture`）
- **★回滚是"换回代码"，不是"回放数据"**：**不重放全量状态检查点、不反转迁移**；**兼容的库原地保留，新写入不丢**。
- **★旧 runtime 读不了当前库 → 拒绝回滚**：**保留候选与恢复工件并报原因**；**后续验证报错也不会让旧包"变得兼容"已迁移状态**——别指望"再跑一遍就好了"。
- **★迁移后、重启前先验候选 schema**：即使 Doctor 正常完成、没要进程结算收据，也要在**重启被更新停掉的 Gateway 之前**校验 schema。
- **★快照归已运行的那个 updater 所有**：**staging 新候选改不了正在跑的旧 updater 的捕获行为**；回滚快照**先在 maintenance ownership 下结算本地 SQLite writer** 再捕获，避免把"writer 正常关闭"误判成"期间有第三方写入"。
- → 判据：**回滚的边界是"状态兼容性"，不是"时间倒流"**；**谁能改行为，取决于"谁在跑"，不取决于"谁更新"**。**提升层**：工具（schema 前置校验）/ 工作流（回滚 custody）/ 可复用 Skill（"换代码不换数据"）。触发词：does not replay a full-state checkpoint, reverse database migrations, keeps compatible databases in place, cannot read the current databases, rollback was refused, checks the candidate's schemas before restarting, later verification error, installed updater owns snapshot capture, maintenance ownership。

## r1047B · Schema bump 用"先应用内容、后发布版本号"换取旧 updater 收尾（来源：docs.openclaw.ai `install/updating.md` 146,160B / `8904628dec30`，2026-12-03 r1047B 重拉读 1510–1665；逐串命中 `The target applies the migration content while retaining the old published schema version, so the old updater can finish its ledger writes and final report` / `Publication waits until every affected update run has been terminal for at least five minutes` / `A running row that has not changed for more than 30 minutes counts as abandoned for publication purposes only; this does not terminalize an identityless update-history row`）
- **★拆成两件事：迁移内容先写、schema 版本号后发**：目标只应用迁移内容、**保留旧的已发布 schema 版本**，让旧 updater 还能把 ledger 写完、把最终报告发出来；新 Gateway 在这段区间里就跑在已迁移内容上。
- **★发布的等待条件是可量化的**：**每个受影响的 update run 必须终态 ≥5 分钟**；**超过 30 分钟没变化的 running 行只在"发布判定"里算放弃**——**这不等于把它终态化**，无身份的历史行仍不动。
- **★发布可以由两处触发**：Gateway watcher 到点发布，或**下一次打开数据库**时发布。
- → 判据：**"迁移完成"与"版本号可见"要解耦**；用"旧代码还能不能收尾"决定何时对外宣告新 schema，而不是用"新代码能不能跑"。**提升层**：工具（延迟发布）/ 工作流（终态等待）/ 可复用 Skill（"内容先行、版本后发"）。触发词：retaining the old published schema version, finish its ledger writes, publication waits, terminal for at least five minutes, abandoned for publication purposes only, does not terminalize, later database open can publish。

## r1047B · 多 agent 库迁移：彩排能在还能回滚时做，活迁移前必须"每个库都有验过的恢复归档"（来源：同上；逐串命中 `the candidate first rehearses Doctor on private copies while the published updater can still roll back its package` / `the fresh post-core process acquires current executor authority and delegates Doctor` / `Doctor verifies a retained recovery archive covering each agent database before migrating live state` / `Missing state metadata or unverified backup coverage can still produce \`update-schema-bump-unfenced\`` / `reports it without retrying the install with optional dependencies omitted`）
- **★彩排的时机价值在"还能回滚"**：候选**先**在私有副本上跑 Doctor，此时已发布的 updater **仍能回滚包**；**包提交之后**才由**新的 post-core 进程取得执行权**并委派 Doctor。
- **★活迁移的前置不是"备份过"，是"每个 agent 库的恢复归档都被验证过"**：Doctor 在动活状态前逐个确认保留的恢复归档**覆盖每个 agent 数据库**。
- **★缺元数据/覆盖未验是 typed refusal，不是 warning**：报 `update-schema-bump-unfenced`，带**库版本与恢复指令**；npm postinstall 发出该拒绝时**原样上报、不靠"省略 optional deps 重试安装"绕过**。
- → 判据：**"有备份"要升级成"每库可验证的恢复点"**；**用降级安装去绕过 fence 等于把不可逆风险藏起来**。**提升层**：工具（覆盖校验）/ 工作流（彩排→提交→委派）/ 可复用 Skill（"fence 不被安装参数绕过"）。触发词：rehearses Doctor on private copies, can still roll back its package, fresh post-core process, executor authority, retained recovery archive covering each agent database, update-schema-bump-unfenced, without retrying with optional dependencies omitted。

## r1047B · "包提交"是回滚能力的分水岭：提交后只剩 doctor --fix，且回滚不撤销迁移（来源：同上；逐串命中 `Before package commit, let the failed update finish restoring the previous package` / `After package commit, the old package backup is gone: finish \`openclaw doctor --fix\` with the installed compatible build, then run \`openclaw gateway start\`` / `Package rollback cannot undo migrated state` / `The fallback does not undo an earlier migration`）
- **★提交前失败 → 让更新把旧包恢复完**：别急着手工插手，**失败路径自己会还原**（2026.9.2 在 post-install 校验失败后会把 Gateway 停着，这是预期状态）。
- **★提交后失败 → 旧包备份已经没了**：正确收尾是**用已安装的兼容 build 跑 `doctor --fix`，再 `gateway start`**；**包回滚撤不掉已迁移的状态**。
- **★"库比包新"时不要退回旧包**：回退**不撤销更早的迁移**；若数据库已比要恢复的包新，**先装兼容目标、完成 Doctor，再启动 Gateway**。
- → 判据：**先问"提交了没有"，再决定"还原还是修完"**；**任何"回滚数据库"的期待都要当场否掉**。**提升层**：工作流（提交前/后分流）/ 可复用 Skill（"包可回滚、状态不可回滚"）。触发词：before package commit, restoring the previous package, after package commit the old package backup is gone, doctor --fix, gateway start, package rollback cannot undo migrated state, does not undo an earlier migration。

## r1047B · 同版本号 ≠ 同 SDK：没有 build 证据就不替换源码构建（来源：同上；逐串命中 `A registry plugin with the same version string can target a different SDK, so it does not replace the source build without matching SDK build evidence` / `Version-bound runtime plugins converge to the base release cohort when the core is a correction release (for example, \`YYYY.M.P-2\` uses plugin \`YYYY.M.P\`)` / `Known-incompatible official runtime versions, such as Codex releases before 2026.9.7, are reported as unavailable before they can register or serve turns`）
- **★版本字符串不是身份**：registry 插件**同版本号可能对着不同 SDK**，所以**在源码安装上，没有匹配的 SDK build 证据就不替换源码构建**；已有 registry 世代留在磁盘、收敛时只报 bundled 选择并跳过刷新。
- **★修正版核心要回落到基线 cohort**：核心是 `YYYY.M.P-2` 这类修正版时，**版本绑定的 runtime 插件收敛到 `YYYY.M.P`**（不是跟着 `-2` 走）。
- **★已知不兼容要"注册前就拒"**：如 Codex <2026.9.7，**在注册或服务 turn 之前就报 unavailable**，别等调用时才炸。
- → 判据：**判"是不是同一个东西"看构建证据（SDK/build），不看版本号字符串**；**不兼容要前置拦截，不靠运行时兜底**。**提升层**：工具（build 证据比对）/ 工作流（cohort 收敛）/ 可复用 Skill（"号同不等于物同"）。触发词：same version string, different SDK, without matching SDK build evidence, base release cohort, correction release, reported as unavailable before they can register or serve turns。

## r1047B · 聊天里"让 Agent 更新"的授权边界：确认绑会话、源码要精确 revision、通知对象不是请求者（来源：同上；逐串命中 `Update confirmation belongs to the Gateway and profile that opened it` / `Native updates also check current administrator access when you confirm` / `Git on a source install still requires an explicitly requested exact revision and host maintenance authorization` / `A request to update does not by itself authorize switching installation methods` / `The Gateway uses the active scheduled run's authority; a notification destination does not become its requester`）
- **★确认是"绑在打开它的 Gateway + profile 上"的**：切换 Gateway 或 profile 会**退役待确认**，要在目标上重新打开；确认那一刻**重新检查管理员权限**，被撤回就报 access error。
- **★源码安装的 Agent 更新要有"精确 revision + 主机维护授权"**：缺任一就**报 blocker，不猜**；**"帮我更新"不构成"换安装方式"的授权**。
- **★计划任务用"这次 run 的权限"**：**通知目的地不会变成请求者**；外部聊天用户与 webhook turn **不获得**该权限，外部聊天更新仍需当前 command-owner 权限。
- → 判据：**授权要绑"谁在哪个会话里、对哪个安装、用什么方式"**；**能发通知 ≠ 能发起操作**。**提升层**：工作流（授权链）/ 可复用 Skill（Agent 工具治理："确认三绑、方式单独授权"）。触发词：belongs to the Gateway and profile that opened it, retires the pending confirmation, check current administrator access, exact revision, host maintenance authorization, does not by itself authorize switching installation methods, scheduled run's authority, notification destination does not become its requester。

## r1047C · 通知投递先"解析成稳定身份"，群组不继承个人权限（来源：docs.openclaw.ai `install/updating.md` 146,160B / `8904628dec30`，2026-12-03 r1047C 重拉读 1665–1750；逐串命中 `resolves a direct recipient to its stable sender identity before checking the administrator link; group and channel targets do not inherit a person's administrator authority` / `Selecting a non-owner chat in the Control UI does not authorize notices to that contact` / `it does not redirect the notice to another chat or wake the rejected session with diagnostics`）
- **★先解析身份、再查授权**：外部更新/重启通知只发往 `commands.ownerAllowFrom` 里的地址，或**已验证"频道链接 ↔ 当前 Gateway 管理员"的直聊**；**直聊接收者先解析成稳定发送者身份**，再判断管理员链接。
- **★群组/频道目标不继承个人管理员身份**；在 Control UI 里选中一个非 owner 的聊天**不构成对该联系人的通知授权**。
- **★没有合格目的地就"记 skipped"，不改道**：日志记 skipped，结果留在 run 记录与 UI；**不改投到别的聊天、不带着诊断去唤醒被拒会话**。
- **★投递还受目标账号策略约束**：遵守目标账号 `actions.sendMessage`；**账号显式设置覆盖频道默认**，两者都没设才允许；禁用只记 skipped，**不影响更新本身与 UI 报告**。
- → 判据：**"能发消息"要落在"稳定身份 + 明确授权 + 账号策略"三关上**；**授权失败是记录事件，不是换个人再发**。**提升层**：工具（身份解析）/ 工作流（投递闸门）/ 可复用 Skill（"通知不改道"）。触发词：stable sender identity, do not inherit administrator authority, non-owner chat, does not redirect the notice, wake the rejected session, actions.sendMessage, account setting overrides the channel default。

## r1047C · 可观测性让位可用性：等通知最多 10 秒，中间消息允许丢（来源：同上；逐串命中 `the updater waits for the serving Gateway to finish its restart notice attempt. That wait is capped at 10 seconds so a stalled notice cannot block activation` / `The complete four-message sequence is not guaranteed for those installations; the durable run report remains available after reconnect`）
- **★停服务前等"重启通知尝试"完成，但有 10 秒硬上限**：**卡住的通知不能拖住激活**。
- **★四段消息序列不保证送达**：managed systemd/launchd 可能在中间通知前就停了 Gateway；**durable run report 重连后仍可读**，UI 用右上角持久通知而不是往对话里追加。
- → 判据：**"让人看见"永远排在"把事做成"之后，但必须留一份不依赖推送的持久记录**；**别为了一条通知把更新卡死**。**提升层**：工作流（超时与降级）/ 工具（持久报告）/ 可复用 Skill（"通知可丢、结果不可丢"）。触发词：waits for the restart notice attempt, capped at 10 seconds, stalled notice cannot block activation, four-message sequence is not guaranteed, durable run report remains available after reconnect。

## r1047C · 报告=事实源、通知=一次性事件：失败摘要把起因放在建议之前（来源：同上；逐串命中 `Failed-step summaries preserve the initiating cause ahead of trailing recovery advice` / `A run sends each notice at most once` / `Restart recovery reuses an already-recorded completion notice even if later verification changes the outcome. The run report remains the current source for that outcome` / `A milestone with no eligible delivery target is recorded as skipped instead of retried on every recovery check`）
- **★报告写五样**：outcome、各阶段耗时、失败步骤、验证事实、需要时的下一步；**失败摘要必须"起因在前、恢复建议在后"**，有记录的失败事实就用事实。
- **★本地 run history 与摘要分开存**：验证发现、备份恢复路径单独保留，不被摘要截断。
- **★通知是最多一次的"事件"，不是状态**：一个 run 的每条通知**最多发一次**；中途停只发已到达阶段的通知；**恢复时复用已记录的完成通知，即使后续验证改变了结果**——**当前结论只认 run report**。
- **★没合格投递目标的里程碑记 skipped**，**不在每次恢复检查里重试**。
- → 判据：**状态放报告、事件放通知**；**"发过"不等于"现在还是这个结论"**，读结论要回到报告。**提升层**：工具（报告结构）/ 工作流（通知幂等）/ 可复用 Skill（"报告为准、通知不追"）。触发词：initiating cause ahead of trailing recovery advice, each notice at most once, reuses an already-recorded completion notice, run report remains the current source, recorded as skipped, not retried on every recovery check。

## r1047C · 授权跟着"原安装的当前策略"走，跨 handoff / repair / Doctor 都不换主人（来源：同上；逐串命中 `Chat updates retain the original authorization source across managed handoffs, repair workers, and Doctor runs` / `Each worker checks the original installation's current policy and profile state before acting` / `checks them before each model attempt, each tool call and its effects, and before it reports a result` / `Reassigning a channel account to another administrator does not transfer an update already in progress` / `cannot acquire linked-profile authority during recovery`）
- **★授权来源"随活不随人"**：聊天更新跨 managed handoff、repair worker、Doctor run **保留原始授权来源**；每个 worker 行动前检查**原安装的当前策略与 profile 状态**。
- **★检查点密到"每次副作用之前"**：repair worker 的推理轮在**每次模型尝试、每次工具调用及其副作用、报告结果之前**都查；run-preparation 另查 update ownership、updater 连接、取消状态。
- **★改派账号不转移进行中的更新**：把频道账号改派给另一个管理员，**不会把已开始的更新交过去**，需当前 owner 重新发起；**老 handoff 没捕获 profile source 就保持 configured-owner 检查，恢复期不能获得 linked-profile 权限**。
- → 判据：**授权是"这次更新的属性"，不是"这个账号的属性"**；**越权最容易发生在恢复路径上**，所以恢复流程要重复鉴权而不是继承。**提升层**：工作流（恢复期鉴权）/ 可复用 Skill（Agent 工具治理："授权随活、逐副作用复核"）。触发词：retain the original authorization source, current policy and profile state, before each model attempt, each tool call and its effects, does not transfer an update already in progress, cannot acquire linked-profile authority during recovery。

## r1047C · 入口不同、门槛不同：`/update` 与工具都要 `commands.restart`，cleanup 不要（来源：同上；逐串命中 `require \`commands.restart\` (enabled by default), including managed installations` / `The slash command also follows command-access restrictions; tool calls follow tool policy` / `Chat updates use the hosting installation's configured update channel and install method` / `Cleanup does not depend on that flag because it does not restart the Gateway`）
- **★三条入口共用同一 handler 与当前授权**：工具 `update.run`、`/update` 斜杠命令、Control UI 走同一个内置更新处理器；但**各自的附加门槛不同**：`/update` 与工具都要 `commands.restart`（默认开，managed 安装也要），斜杠还受 command-access 限制、工具调用受 tool policy 限制。
- **★更新用的通道与安装方式由"宿主安装的配置"决定**，不由请求者的偏好决定。
- **★cleanup 不依赖 `commands.restart`**：因为它**不重启** Gateway——权限门按"这次动作到底做没做那件事"设，不按"是不是同一族功能"设。
- **★重启的所有权在停服前就留住**：运行时在停 Gateway 之前取得 restart ownership；非 owner 请求一律拒绝。
- → 判据：**同一入口不等于同一权限；权限按"实际副作用"配，不按功能名配**。**提升层**：工作流（入口门槛矩阵）/ 可复用 Skill（"按副作用授权"）。触发词：require commands.restart, including managed installations, command-access restrictions, tool policy, configured update channel and install method, cleanup does not depend on that flag, retains restart ownership before stopping the Gateway。

## r1048A · 谁在"持有"一个废弃 updater runtime：按平台特征白名单判，不按"进程还在"判（来源：docs.openclaw.ai `install/updating.md` 146,160B / `8904628dec30`，2026-12-03 r1048A；逐串命中 `The manager's --deserialize argument and its protected (sd-pam) child do not count as runtime holders` / `An unreadable service-marker environment from a known foreign account, including root, does not block cleanup without positive OpenClaw or runtime-path evidence` / `Running node hosts (openclaw node run, including the CLI process their launcher starts), the macOS app, and its node worker never create updater runtimes` / `helpers that inherit the Gateway's service environment, such as credential agents or adb, are not OpenClaw processes` / `A CLI process of the same account whose command line is hidden still preserves runtimes when its image is Node.js, Bun, or OpenClaw, and Doctor names its PID`）
- **★持有者判定是"白名单式反证"，不是"见到进程就算占用"**：`doctor --fix` 回收废弃 updater runtime 时，**Linux 上 systemd user-manager 重执行留下的 `--deserialize` 参数与受保护的 `(sd-pam)` 子进程都不算持有者**；**已知外部账号（含 root）的 service-marker 环境读不到，只要没有 OpenClaw 或 runtime 路径的正向证据，就不阻塞回收**——**未知归属仍然保守保留**。
- **★macOS 上"继承了 Gateway 环境"不等于"是 OpenClaw 进程"**：凭据 agent、`adb` 这类 helper 不是持有者；`openclaw node run`（含其 launcher 起的 CLI 进程）、macOS app 与其 node worker **从不创建 updater runtime**，因此不阻塞回收。
- **★Windows 上读原生命令行与工作目录，但"同账号 + 隐藏命令行 + Node/Bun/OpenClaw 镜像"仍算持有**：别的账号拥有的进程与受保护系统进程不持有（与 macOS 读不到的外部进程一致）；**同账号隐藏命令行的 Node/Bun/OpenClaw 镜像仍保留 runtime，Doctor 会报出 PID**。
- **★一个"标题把命令藏起来"的 CLI 进程仍算持有**，除非它的 launcher 显示的是"永不更新"的命令。
- → 判据：**回收的安全边界是"能证明它不是持有者"，不是"看起来它不像"**；平台差异要落成三张白名单（不算持有 / 从不创建 / 仍算持有），否则会把正在跑的更新器当垃圾清掉。**提升层**：工具（跨平台进程归属判定）/ 工作流（废弃 runtime 回收）/ 可复用 Skill（"回收前先反证持有"）。触发词：runtime holders, --deserialize, (sd-pam), known foreign account, positive OpenClaw or runtime-path evidence, never create updater runtimes, credential agents, adb, command line is hidden, image is Node.js, Bun, or OpenClaw, Doctor names its PID。

## r1048A · Doctor 可以"结算"未启用插件的迁移义务，但不许启用它、也不许说"已迁移"（来源：同上；逐串命中 `The Gateway can confirm an unfinished plugin data/settings upgrade when every plugin migration phase reports no remaining work and its settings validate` / `It does not run offline repairs` / `Doctor settles an unused or disabled unavailable plugin's pending upgrade when there are no retained settings to migrate` / `Installing or enabling that plugin does not bypass its migration: runtime admission holds it until Doctor migrates the state` / `Doctor can inspect both migration phases without enabling the plugin or registering its runtime or tools` / `completes the obligation with a warning and keeps those settings, including config.enabled: false` / `without claiming its state was migrated`）
- **★启动期只能"确认完成"，不能"补做迁移"**：Gateway 启动时只有在**每个插件迁移阶段都报告无剩余工作、且 settings 校验通过**时才能确认升级已完成；**它不跑离线修复**——剩余迁移保持 pending，并在日志里点名阶段。
- **★无保留设置的未用/停用插件：义务可以结算掉，状态原样留着**：Doctor 在该插件**没有需要迁移的保留设置**时结算其 pending upgrade；**保留插件现有状态**，并把"必需的迁移或检查"推迟到插件真正启用时。
- **★"装上/启用它"不是绕过迁移的捷径**：runtime admission 会**一直挡住**，直到 Doctor 迁移完状态或确认已就绪；这个延迟**只清掉 repair 警告，不声称状态已迁移**。
- **★有保留设置的停用插件：可以在不启用、不注册 runtime/工具的前提下双阶段检查**，若检测器确认无剩余工作且设置校验通过，就**带警告完成义务并保留设置（含 `config.enabled: false`）**；一旦检测到源数据、检查失败或设置仍需修，义务继续挂起。缺 migration owner 时仍要按 Doctor 指示安装/启用。
- → 判据：**"没在用"可以免掉迁移成本，但不能免掉"谁欠这笔账"**——结算要给警告、不许改 `enabled`、不许写成已迁移；**用"先启用看看"去解阻塞，只会把未迁移状态带进运行时**。**提升层**：工作流（插件迁移义务结算）/ 可复用 Skill（"结算≠完成，警告≠成功"）。触发词：every plugin migration phase reports no remaining work, does not run offline repairs, no retained settings to migrate, runtime admission holds it, without enabling the plugin or registering its runtime or tools, keeps config.enabled: false, without claiming its state was migrated。

## r1048A · repair 的"原始状态捕获"有 20 分钟硬上限；Doctor 停掉的 Gateway 必须由 Doctor 自己拉回来（来源：同上；逐串命中 `Standalone repair allows up to twenty minutes for its pre-repair original-state capture` / `If that capture times out, Doctor waits for its workers to settle and reports a warning with backup and retry instructions; repair-specific migration backups still apply` / `Doctor restores a managed Gateway it stopped, including after SIGINT, SIGTERM, or SIGHUP interrupts repair` / `If restoration fails, it prints the failure and the command to start the Gateway after resolving it`）
- **★捕获是限时尽力而为，超时走"降级继续"而不是"卡死"**：独立 repair 给 pre-repair 原始状态捕获**最多 20 分钟**；超时后 **Doctor 等 worker 收敛，出一条带备份与重试指引的警告**继续，**repair 专属的迁移备份仍然有效**。
- **★"我停的，我负责起"**：Doctor 会恢复**它自己停掉的** managed Gateway，**包括被 SIGINT / SIGTERM / SIGHUP 打断 repair 之后**；恢复失败时**打印失败原因与"解决后启动 Gateway"的命令**，不留一个静默停服的系统。
- → 判据：**维护脚本的退出契约里必须写"服务由谁恢复"**——只写"停服前检查"不够；**信号中断是最常见的路径**，要把它算进恢复责任而不是算进异常。**提升层**：工作流（维护窗口的停/起责任）/ 工具（超时降级与失败指引）。触发词：up to twenty minutes, pre-repair original-state capture, waits for its workers to settle, repair-specific migration backups still apply, restores a managed Gateway it stopped, SIGINT, SIGTERM, SIGHUP, prints the failure and the command to start。

## r1048A · 清理只放弃"迁移原件"，不碰更新事务自己的备份；中断的历史条目不阻塞别的归档（来源：同上；逐串命中 `Cleanup permanently gives up rollback to eligible originals, including repaired branches and old provider metadata` / `Current SQLite history, operator backups, and protected or unknown artifacts remain` / `Private package, command-shim, and Git runtime backups remain owned by the update transaction and are outside this migration cleanup` / `Their pre-migration database snapshot directories are retired once a later update is verified successful` / `An interrupted entry in update history does not block cleanup of otherwise eligible migration archives`）
- **★cleanup 的作用域是"migration originals"这一层**：它永久放弃对**合格原件（含 repair 出来的分支、旧 provider 元数据）**的回滚能力；**当前 SQLite 历史、运维方备份、受保护或未知工件都保留**。
- **★三类备份不归它管**：私有包备份、command-shim、Git runtime 备份**归 update 事务所有，在 migration cleanup 之外**；它们的 **pre-migration 数据库快照目录要等"后续一次更新被验证成功"才退役**。
- **★历史里有一条中断记录，不是整体清理的否决项**：**中断的 update history 条目不阻塞其它合格迁移归档的清理**。
- → 判据：**"清理"要按"谁的备份、哪一层、什么时候退役"三问定位**；把 update 事务的包/shim/runtime 备份混进 migration 清理，等于替更新事务提前销毁回滚材料。**提升层**：工作流（清理作用域）/ 可复用 Skill（"备份分级与退役时点"）。触发词：eligible originals, repaired branches, operator backups, protected or unknown artifacts, owned by the update transaction, outside this migration cleanup, retired once a later update is verified successful, interrupted entry does not block。

## r1048B · 停服收据不能跨单复用：只有"本次 run 记录的停"能授权重启（来源：docs.openclaw.ai `cli/update/repair-and-recovery.md` 112,130B / `40cd2da422c8`，2026-12-03 r1048B；逐串命中 `recovery uses the current run's latest stop and restarts the installed package after Doctor's writers settle` / `Earlier runs' stop receipts never authorize that restart` / `operator-stopped services and explicit data-risk refusals remain stopped` / `Interrupted handoff recovery checks the pending stop before recovery and again before starting the service, preserving a later operator stop` / `On Windows, recovery restores the suspended Scheduled Task before restarting the Gateway`）
- **★重启授权来自"本次 run 的停服记录"，不是"我曾经停过它"**：已经是最新版本的安装仍可能需要插件维护；更新为 Doctor 停放 Gateway、维护步骤被拒时，恢复**用当前 run 最新的 stop**，在 Doctor 的 writer 收敛后重启已装包，并记录观察到的恢复结果、保留失败更新结果。
- **★早先 run 的 stop receipt 一律不授权重启**；**operator 主动停掉的**服务与**显式 data-risk 拒绝**都保持停止。
- **★中断的 handoff 要在两处各查一次 pending stop**：恢复前查、启动服务前再查——这样"恢复过程中操作员又停了"不会被旧意图顶掉。
- **★平台特例**：Windows 上恢复流程要**先恢复被挂起的 Scheduled Task，再重启 Gateway**，同时保留失败的 Doctor check ID 进更新报告；该行为要求已安装的 updater 含此修复（新候选不能替已在跑的旧 updater 补上）。
- → 判据：**"谁停的、哪一次停的、有没有人后来改主意"是三个独立问题**；把收据做成"安装级"而不是"run 级"，就会替操作员把他后来的停服决定翻掉。**提升层**：工作流（恢复授权）/ 可复用 Skill（"收据绑定单次事务"）。触发词：current run's latest stop, earlier runs' stop receipts never authorize, operator-stopped services remain stopped, pending stop before recovery and again before starting, suspended Scheduled Task。

## r1048B · 更新目标一旦选定就钉住：并发改配置不重选目标、不重启候选验证（来源：同上；逐串命中 `OpenClaw retains the selected update target and candidate admission result` / `Concurrent edits to configuration, included files, or the stored update channel do not reselect the target or restart candidate validation` / `Activation-time configuration and schema checks, and config-write conflict checks, still apply` / `A candidate that rejects the selected configuration still fails validation`）
- **★目标与准入结果是"选定即冻结"**：更新启动时选定的目标版本与候选 admission 结果被保留；**更新过程中对配置、include 文件、已存 channel 的并发修改，不会重选目标，也不会重新开始候选验证**。
- **★但"冻结目标"不等于"跳过闸门"**：**激活时的配置/schema 检查与配置写入冲突检查照常生效**；候选拒绝所选配置仍然验证失败。
- → 判据：**"更新中别改配置"不是礼貌建议，是保证"验的=跑的"**；如果改配置能触发重选，就会出现"验证 A、安装 B"的竞态。**提升层**：工作流（更新期配置冻结）/ 可复用 Skill（"选择与验证绑定同一快照"）。触发词：retains the selected update target, do not reselect the target or restart candidate validation, activation-time configuration and schema checks, config-write conflict checks, still fails validation。

## r1048B · 失败后的自动化分叉按"有没有验证回滚"走，不按"有没有加 --yes"走（来源：同上；逐串命中 `A verified rollback leaves the previous generation running` / `the interactive menu selects Exit by default; declining or cancelling keeps the failed update's nonzero exit status` / `After a verified rollback, --json, --yes, non-interactive, and managed-service handoff runs do not prompt or collect automatic diagnostics` / `For failures without a verified rollback, updates using --yes, --json, or a non-interactive session ... collect diagnostics and print handoff commands without starting an external coding agent` / `With --json, triage output goes to stderr so stdout retains the original update result` / `Diagnostic collection failures never hide the update failure`）
- **★回滚已验证 = 上一代还在跑 = 不需要诊断**：交互菜单**默认 Exit**；拒绝或取消保留失败的非零退出；**验证回滚之后，`--json`/`--yes`/非交互/managed-service handoff 一律不提示、不自动收集诊断**。
- **★没有验证回滚的失败才收集诊断**：`--yes`/`--json`/非交互（含管道输入输出）会**收集诊断并打印 handoff 命令，但不启动外部编码 agent**；合格失败可在 update ownership 与服务补偿结算后启动 post-failure triage。
- **★`--json` 下 triage 输出走 stderr**，让 stdout 仍然只保留原始更新结果——机器可读输出不被诊断污染。
- **★诊断收集失败永远不掩盖更新失败**：报告里同时保留原始失败与报告失败；"只是报告警告"不等于运行时验证失败。
- → 判据：**自动化分支要按"系统现在是否已回到可用状态"分叉**，不是按"调用方是不是无人值守"分叉；已回滚还去收集诊断，只是在噪声里找第二个故障。**提升层**：工作流（失败分流）/ 工具（stdout/stderr 契约）。触发词：verified rollback leaves the previous generation running, Exit by default, do not prompt or collect automatic diagnostics, without a verified rollback, print handoff commands without starting an external coding agent, triage output goes to stderr, never hide the update failure。

## r1048B · systemd 停服后 unit 会被卸载：重载元数据但保留原 manager 与服务身份，"本来就停着"仍保持停（来源：同上；逐串命中 `systemd can unload an inactive unit after the updater stops it` / `reloads that unit's metadata when rechecking admission, retaining the original manager and service identity` / `This does not start the service or rewrite its definition` / `a service that was already stopped remains stopped` / `If service inspection times out, repair names the stalled probe or inspection phase` / `An unavailable manager does not mean the Gateway was started manually`）
- **★停服后 unit 可能"消失"，但身份不能跟着丢**：Linux 上 updater 停掉一个 inactive unit 后，systemd 可能把它卸载；owning updater 在重查准入时**重载该 unit 的元数据，保留原 manager 与服务身份**——**不启动服务、不改写定义**。
- **★恢复只恢复"它停的"**：后续被拒时用记录的 stop 恢复上一代 Gateway；**本来就停着的服务保持停止**。
- **★"探测超时"要报"卡在哪一阶段"，不能推成"服务是手工起的"**：repair 会点名卡住的 probe/inspection 阶段；manager 不可用**不等于** Gateway 被手工启动；repair 报告已核实的 Gateway owner 与已知 service definition、**保持定义不变**，Gateway 仍持有 state 时把 Doctor 与插件维护留在 pending。
- → 判据：**"服务不存在"有三种原因（被停后卸载 / 定义变了 / 本来没有）**，恢复前要能区分；把"查不到"当"没有"，就会重复启动或误改定义。**提升层**：工作流（服务身份保持）/ 工具（探测失败的分期归因）。触发词：systemd can unload an inactive unit, reloads that unit's metadata, retaining the original manager and service identity, does not start the service or rewrite its definition, already stopped remains stopped, names the stalled probe, does not mean the Gateway was started manually。

## r1048B · 报告发不出去不回滚包：已激活就保持已更新，历史已记成功则后续发布错误只是警告（来源：同上；逐串命中 `a failure to read or publish update reporting leaves the updated installation in place` / `Reporting failures do not trigger package rollback` / `The command still exits nonzero when required finalization cannot complete` / `If update history already records success, a later result-publication error is a warning and the command exits successfully without offering recovery`）
- **★"更新成功但报告失败"不是回滚理由**：激活成功后读/发布更新报告失败，**已更新的安装原样保留**；**报告失败不触发包回滚**。
- **★退出码按"必需 finalization 是否完成"算**：必需收尾没完成仍非零退出，并按指引在 owning updater 退出后处理；**若 update history 已记录成功，后续结果发布错误只是警告、命令成功退出、不提供恢复入口**。
- → 判据：**"观测面坏了"与"交付面坏了"要分开判**——报告是观测，包已激活是事实；把报告失败当回滚信号，会用一次日志故障换一次不必要的降级。**提升层**：工作流（失败分级）/ 可复用 Skill（"观测失败不等于交付失败"）。触发词：failure to read or publish update reporting, leaves the updated installation in place, do not trigger package rollback, required finalization cannot complete, history already records success, later result-publication error is a warning。

## r1048C · 无人值守更新的前提是"空闲"两字有定义：先关门再激活，插件的保留工作必须自报空闲（来源：docs.openclaw.ai `install/updating/automatic-updates.md` 19,645B / `797eed5cf27d`，2026-12-03 r1048C；逐串命中 `activates it only when the node is idle` / `Idle means the node no longer owns active commands, background execution, terminal sessions, worker sessions, plugin work, pending output, or cleanup` / `The node stops accepting new commands before activation so work cannot start between the idle check and restart` / `Busy work can postpone the update indefinitely` / `Automatic activations are at least 12 hours apart; this limit never forces a busy node to restart` / `Plugins must explicitly report that their retained work is idle` / `An older plugin without the idle-work callback postpones automatic activation, even after its last command returns`）
- **★"空闲"是七类持有物的清单，不是 CPU 静默**：无头节点自动更新只在 **node 不再拥有 active commands / 后台执行 / 终端会话 / worker 会话 / 插件工作 / 待输出 / 清理** 时激活；**激活前先停止接受新命令**，堵住"检查空闲到重启之间又接一单"的缝。
- **★忙可以无限推迟，但"12 小时间隔"从不反过来逼忙节点重启**：自动激活至少间隔 12 小时。准备阶段用**独立的程序与依赖副本**，全局 CLI 包和共用它的 Gateway 不被替换。
- **★插件的"我忙完了"必须显式自报**：插件要主动报告保留工作已 idle；**没有 idle-work 回调的旧插件会一直推迟自动激活——即使它最后一个命令早已返回**。出路只有升级到兼容版本，或结束其工作后手动 `openclaw update` + 重启 node。
- → 判据：**"看起来没在跑"不能当空闲证据**；空闲判据要能枚举"谁还持有工作"，且**默认拒绝 = 旧插件不升级就不自动更新**。**提升层**：工作流（无人值守窗口）/ 工具（idle 契约）。触发词：activates it only when the node is idle, no longer owns active commands, plugin work, pending output, stops accepting new commands before activation, postpone indefinitely, at least 12 hours apart, never forces a busy node to restart, explicitly report that their retained work is idle, without the idle-work callback。

## r1048C · 节点自动更新只接受"形状精确匹配"：要迁移或启动修复的发布一律让给正常更新流（来源：同上；逐串命中 `require matching state and agent schema versions and an exact match for the candidate's required database shapes` / `Matching numeric versions alone is insufficient` / `A release that needs a migration or startup repair is deferred with instructions to use the normal update workflow` / `The managed replacement consumes existing state without running shared Doctor or startup repairs` / `the managed node refuses to start and names the installation that owns the state`）
- **★准入判据是"精确形状"不是"版本号对得上"**：节点自动更新要求 **state 与 agent schema 版本匹配，且候选所需数据库形状精确匹配**——**仅数字版本相同不够**。
- **★需要迁移或启动修复的发布，自动路径直接放弃**：它被推迟并给出走正常更新流的指引；**托管替换只消费现有状态，不跑共享 Doctor、不跑启动修复**——修复、迁移、回滚（含与共享 state 的 Gateway 协调）都归正常更新流。
- **★共享状态坏了就让"所有者"来修**：state 或凭据需要修复（例如还原过数据库）时，**托管节点拒绝启动并点名持有该 state 的安装**；用那个安装跑 `openclaw doctor --fix` 后节点自动重试；凭据元数据的**可选**升级不阻塞节点，由 owner 下次启动或 Doctor 时应用。
- → 判据：**"能自动更新"的前提是"这次更新不需要人"**——把需要迁移的发布放进无人值守通道，等于让一个不会跑 Doctor 的替换进程去背迁移的债。**提升层**：工作流（自动通道准入）/ 工具（schema 形状校验）。触发词：exact match for the candidate's required database shapes, matching numeric versions alone is insufficient, deferred with instructions to use the normal update workflow, without running shared Doctor or startup repairs, names the installation that owns the state。

## r1048C · 更新 campaign 的倒计时一旦开始就不再重置：15 分钟硬截止，终端会话既不推迟也不恢复（来源：同上；逐串命中 `the campaign waits for active work to finish, then starts a one-minute countdown` / `Once that countdown starts, new work does not reset it or return the campaign to waiting` / `A 15-minute hard deadline starts the update even if work remains, using the normal restart drain and session-recovery path` / `Open terminal sessions do not defer the countdown or apply` / `The Gateway restart ends these process-local PTYs, and terminal sessions are not recovered afterward` / `An admin can use Hold 1 h once to postpone the campaign and shift its hard deadline`）
- **★倒计时是"单向门"**：campaign 先等活动结束，再起 **1 分钟倒计时**；**一旦开始，新来的工作既不重置倒计时、也不把它退回 waiting**。
- **★15 分钟硬截止压过"还有活"**：到点就按正常重启 drain 与会话恢复路径开始更新——**drain 是给在飞工作收尾，不是给新工作插队**。
- **★打开中的终端会话不推迟倒计时，也不会被恢复**：Gateway 重启会结束这些 **process-local PTY**，事后不恢复——所以"我终端还开着"不是保护，**要么先把手上的交互式会话收尾，要么接受它被切断**。
- **★人工暂停只有一次**：`Hold 1 h` 只能按一次，且会把硬截止一起后移；手动 `Update Gateway` 保留显式覆盖行为。
- → 判据：**自动更新的时间语义要分成"等待期"与"承诺期"**——等待期可被工作推迟，承诺期只能被一次人工 hold 改写；把两者混在一起，倒计时会被源源不断的新任务无限续命。**提升层**：工作流（更新窗口承诺）/ 可复用 Skill（"倒计时不可重置"）。触发词：one-minute countdown, new work does not reset it, 15-minute hard deadline, normal restart drain and session-recovery path, open terminal sessions do not defer, process-local PTYs, not recovered afterward, Hold 1 h once。

## r1048C · 重试退避按失败类型分档："两次相同激活失败"直接停，其它相同失败才指数退（来源：同上；逐串命中 `Two identical activation failures (Doctor, post-update verification, or Gateway startup on the new version) pause automatic updates for that target` / `Other identical failures, such as a refusal before anything changed, retry after 1 hour, then 2, 4, 8, and 16 hours, and then once a day` / `The Gateway log names the next attempt time` / `A new release, a successful update, or a manual openclaw update resets the backoff`）
- **★激活类失败两次就停**：**两次相同的 activation failure（Doctor、更新后验证、新版本 Gateway 启动）→ 暂停该目标的自动更新**，不再每小时撞墙。
- **★"什么都没改就拒绝"只是慢下来**：其它相同失败（例如改动前就被拒）按 **1 → 2 → 4 → 8 → 16 小时，然后每天一次**退避；日志写明下次尝试时间。
- **★退避的复位条件是新证据，不是时间**：新版本、一次成功更新、或手动 `openclaw update` 才重置退避。
- → 判据：**"失败"要先问"它改动了什么"**——已经动过状态的失败会留下残骸，重复尝试只会叠加损伤；没动过的失败可以慢速重试。**提升层**：工作流（自动重试策略）/ 可复用 Skill（"按副作用分级退避"）。触发词：two identical activation failures, pause automatic updates for that target, refusal before anything changed, 1 hour then 2, 4, 8, and 16 hours, once a day, names the next attempt time, resets the backoff。

## r1048C · 更新"完成"但欠着插件收敛：同版本再发一次 campaign，每版本只自动补一次（来源：同上；逐串命中 `An update can finish while it still owes plugin convergence` / `the Gateway announces a campaign for that same version` / `It runs openclaw update for the installed version, which converges plugins again and settles the step when convergence completes` / `The core is not reinstalled` / `Just before it applies, the Gateway checks again that the step is still owed and that no update is running` / `Each owed step gets one automatic retry per version` / `An owed post-plugin Doctor step does not start a retry`）
- **★"完成"可以带欠账**：更新可能在**仍欠 plugin convergence** 时结束（例如 plugin sync 在改任何插件前抛错）。自动更新开启时，Gateway 在**首个合格的小时检查或首个合格窗口**、且 **registry 当前 release 就是已装版本**时，为**同一版本**发一次 campaign。
- **★补的是插件，不是核心**：campaign 走同样的 idle 等待、倒计时、硬截止与 Hold；它跑 `openclaw update`（已装版本），**重新收敛插件并在收敛完成时结清该步——核心不重装**。
- **★应用前再确认一次"还欠着、且没有更新在跑"**；若已用 `openclaw update repair` 结清，campaign 直接结束不更新；新版本会替换 pending/held 的补账。
- **★每个欠步每版本只自动重试一次**：失败或仍欠就不再自动重试，`update status` 保留 warning；下一次发布、手动 update 或 repair 可结清。**欠着的 post-plugin Doctor 步不触发重试**（只有"改过插件"的更新才结清它）。
- → 判据：**"更新成功"与"更新完整"要分开记账**——把欠步当成新版本更新会白装一次核心；把欠步当无事会让插件长期停在半收敛态。**提升层**：工作流（收尾欠账）/ 可复用 Skill（"同版本补账，一次为限"）。触发词：owes plugin convergence, campaign for that same version, converges plugins again, the core is not reinstalled, still owed and no update is running, one automatic retry per version, owed post-plugin Doctor step does not start a retry。

## r1049A · 状态里的"不知道"必须显式：维护中、检查失败都不许读成"已完成"（来源：docs.openclaw.ai `cli/update/status-and-history.md` 38,841B / `c761eaaf97d7`，2026-12-03 r1049A；逐串命中 `runStatusPending: "offline-maintenance"` / `A missing activeRun then means progress is unknown, not that the update finished` / `has a 30-second overall limit` / `Shorter check timeouts do not shorten local history inspection` / `JSON includes these diagnostics in inspectionErrors with section and message fields` / `An unavailable section does not mean that no update, history, or migration exists`）
- **★"维护中"是一种独立的未知态**：离线 SQLite 维护挡住历史读取时，JSON 报 **`runStatusPending: "offline-maintenance"`**，诊断里带 holder PID；此时**缺 `activeRun` 表示进度未知，不是更新已结束**——维护继续跑、稍后重试才能拿到可用命令；status 仍然指出当前 resident release。
- **★检查有总时限，失败只降级不撒谎**：status 检查 **30 秒总上限**，`--timeout` 可延长，但**更短的检查超时不会缩短本地历史检查**；卡住或失败时**返回已拿到的事实并点名不可用段**，JSON 放进 `inspectionErrors[{section,message}]`。
- **★某段不可用 ≠ 那件事不存在**：不可用只能说明"这次没读到"，不能推出"没有更新/没有历史/没有迁移"；共享状态读取走异步，**一个被阻塞的快照不该冻结整条命令**。
- → 判据：**"没有数据"与"数据说没有"必须分开**；任何"未知"都要有专用字段与原因，否则调用方会把空值当结论。**提升层**：工具（状态契约）/ 工作流（排障读法）。触发词：runStatusPending, offline-maintenance, holder PID, progress is unknown, not that the update finished, 30-second overall limit, shorter check timeouts, inspectionErrors, section and message, unavailable section。

## r1049A · 失败什么时候"沉入历史"：比对的是在服务的 Gateway，不是已装包的起始身份（来源：同上；逐串命中 `becomes history only when its saved observation of a running Gateway differs in version or build ID from the live serving Gateway` / `A manual tag checkout, build, and restart can leave the old failure behind` / `The installed package's starting identity alone is insufficient` / `Missing observations, unknown identities, and observations that still match the live Gateway keep the failure actionable` / `The saved record and JSON history retain the original outcome`）
- **★转历史的判据是"观察 ≠ 现役"**：一次失败/中断的尝试，**只有当它保存的"运行中 Gateway 观察"与真正在服务的 Gateway 在 version 或 build ID 上不同**，才变成历史；文本状态显示一句 past-failure note，且**不再给恢复建议**。
- **★手工换 tag 可能把旧失败留在台面上**：`openclaw status` 与 Control UI 用同一比较；**手工 checkout、build、restart 之后旧失败仍可能挂在那里**——因为**已装包的起始身份本身不足以判定**。
- **★观察缺失/身份未知/仍然匹配 → 失败保持可操作**：不能因为"时间过去了"或"看起来好了"就把它归档；**保存的记录与 JSON history 始终保留原始 outcome**，不因后续展示而降级改写。
- → 判据：**"这条失败还算不算数"要有可观测的对照物**；拿"安装包是谁"当对照，会把"换了源码但没重启"误判成已修复。**提升层**：工作流（历史归档）/ 工具（状态比较）。触发词：saved observation of a running Gateway, differs in version or build ID, live serving Gateway, past-failure note without recovery advice, manual tag checkout, installed package's starting identity alone is insufficient, keep the failure actionable, retain the original outcome。

## r1049A · 只读状态不抢交接锁；抢锁失败要把"谁占着、占了多久"一次说全（来源：同上；逐串命中 `Status does not acquire the managed handoff file lock` / `does not prevent read-only status` / `its error includes file_lock_timeout, the lock path, elapsed wait, timeout budget, recorded holder PID and start identity, holder liveness, any recorded command or phase, and the waiting phase` / `Dead or unregistered self-held sidecars are reclaimed with a warning` / `A failure before run admission does not replace earlier history`）
- **★读不被写挡住**：status **不获取** `managed-update-handoffs.sqlite.lock`，所以**活着的持有者不会阻塞只读查询**——"我锁着"不等于"你不能看"。
- **★抢锁超时要自证"卡在谁身上"**：更新器拿锁超时的错误必须含 **`file_lock_timeout`、锁路径、已等时长、超时预算、持有者 PID 与启动身份、持有者是否存活、它记录的 command/phase、以及自己等待的阶段**。
- **★清理只清"死的、且没登记的"**：死掉或未注册的自持 sidecar 可回收并告警；**活跃的本地持有者与已记录的 sibling worker 受保护**——不能因为"看着像残留"就抢。
- **★准入前失败不写进历史**：已被准入的 run 在 `lastRun` 里保留失败步骤与 lock reason code；**准入之前就失败的尝试不替换早先历史**——否则一次误触发会把真实进度冲掉。
- → 判据：**锁冲突的报错要能直接定位到"人/进程/阶段"三件事**；只写"超时"等于把排障成本转嫁给用户。**提升层**：工具（锁诊断）/ 工作流（并发排障）。触发词：does not acquire the managed handoff file lock, read-only status, file_lock_timeout, elapsed wait, timeout budget, holder PID and start identity, holder liveness, waiting phase, self-held sidecars reclaimed, before run admission does not replace earlier history。

## r1049A · `preferredTarget` 只描述"选择器会选谁"，不是"这个候选能用"（来源：同上；逐串命中 `can include update.git.preferredTarget with channel, tag, and the exact commit sha` / `fetches into a temporary private Git repository, preserving the installed refs and checkout` / `retained local-only tags do not count as fresh targets` / `An absent field means unknown` / `not candidate build success, downgrade approval, service readiness, or safe state recovery`）
- **★出现条件很窄**：只有 **clean source checkout** 且 `update.channel` 为 `stable`/`beta` 时才有 `update.git.preferredTarget`（channel + tag + 精确 commit sha）；它用更新器自己的 release selector，**抓进临时私有 Git 仓**，**保留已装 refs 与 checkout**。
- **★"本地有这个 tag"不算数**：选中的 tag **必须在 release remote 上仍解析到该 commit**；**仅本地保留的 tag 不算 fresh target**；字段缺失一律当**未知**，不要补默认值。
- **★它不承诺任何下游事实**：不代表候选构建成功、降级获批、服务就绪或可安全恢复；Default/dev targets、显式 ref、不支持的 channel、dirty checkout、检查失败都不产生该字段；显式 `update` 完全可以选别的目标。
- **★旧版 status 拿不到这个观测**：已装的旧 status 不能从候选代码里"借"到该能力——**观测能力跟着执行它的那版走**。
- → 判据：**"会选哪个版本"与"那个版本能不能用"是两条信息**；把前者当后者，等于用选择题答案冒充体检报告。**提升层**：工作流（目标选择）/ 可复用 Skill（观测边界）。触发词：preferredTarget, clean source checkout, stable or beta, exact commit sha, temporary private Git repository, retained local-only tags, absent field means unknown, not candidate build success, not downgrade approval, not service readiness。

## r1049B · 受保护回滚是"换锚点"，不是"还原数据库"：以旧 Gateway 的就绪为准（来源：docs.openclaw.ai `install/updating/rollback-and-recovery.md` 35,155B / `af88c4ede958`，2026-12-03 r1049B；逐串命中 `PostgreSQL stores selected for protection use a private server-side copy` / `the launcher restores the previous release, local migration originals, and PostgreSQL anchors` / `Those anchors select the original namespaces; no PostgreSQL restore runs during rollback` / `Writes made only during the failed trial are discarded` / `Recovery is confirmed by the previous Gateway's readiness, not by restoring files alone` / `startup refuses through the existing exit 78 and names the obstruction`）
- **★保护的做法是"发布前另起一份"**：受保护发布更新在**发布前**迁移私有 state 与 agent 副本；受保护的 PostgreSQL 用**服务端私有副本**，**原应用 schema 与行不动**；必需的 SQLite 输入也保持私有（含混合引擎安装）。
- **★回滚靠 anchor 选回原命名空间，不跑 restore**：候选失败 → launcher 恢复**上一代 release + 本地迁移原件 + PostgreSQL anchors**；**anchors 只负责指回原命名空间，回滚期间不执行 PostgreSQL 还原**；**只在失败试验期发生的写入被丢弃**。
- **★"文件回来了"不等于"恢复成功"**：恢复要由**旧 Gateway 的 readiness** 确认；PostgreSQL 服务不可用时，**Gateway 仍可能不可用**。准备不出副本（含 `CREATE` 授权被撤）→ **启动以既有 exit 78 拒绝并点名障碍**，先修因再重试；`--no-restart` 只是把复制推迟到下一次真正启动。
- **★保护不救"早已被无保护迁移搁浅"的安装**：这种安装只能用与当前 schema 兼容的已知良好构建，或在停写状态下用**匹配版本的已验证迁移前备份**恢复；**永远不要降 version marker 或删 namespace 去逼旧版启动**。
- → 判据：**"回滚"要问清"回滚的是哪一层"**——数据层用副本+指针，进程层用就绪探针；把"文件恢复"当"服务恢复"，会在数据库没起来时误报成功。**提升层**：工作流（回滚验收）/ 工具（anchor 机制）。触发词：private server-side copy, original schema and rows stay unchanged, PostgreSQL anchors, no PostgreSQL restore runs, writes made only during the failed trial, previous Gateway's readiness, exit 78, never lower version markers。

## r1049B · 包回滚的校验面要写死：哪些必须逐字节、哪些天生可变（来源：同上；逐串命中 `Package rollback checks file hashes, inode identity, permissions, ownership, and symlink targets` / `It ignores regular node_modules/.package-lock.json files, which npm documents as a disposable cache` / `link counts and change times that can change without altering the retained bytes` / `Executable .bin entries remain part of verification` / `records up to five differing relative paths and field names` / `a backup link that was replaced or cannot be read, and a backup directory that another writer replaced, still fail the update`）
- **★必须一致的六项**：file hash、inode 身份、权限、属主、symlink 目标，以及**可执行 `.bin` 条目**；launcher 备份比 **link 类型 + 目标 + 可保留的属主**，普通文件 launcher 还要 **mode + 内容**匹配，**symlink 权限位不阻塞**。
- **★明确可忽略的三类**：普通 `node_modules/.package-lock.json`（npm 自己说是 disposable cache）、**link count**、**ctime**——它们会在字节未变时自己变；把这些纳进校验只会制造假失败。
- **★失败报告要收敛且可复现**：原始更新中 mismatch 记录**最多 5 条相对路径 + 字段名**（内容变化带 `sha256`）；**进程重启后的恢复保留已保存的 digest check，但重建不出那份条目列表**；备份验证失败要报**差异字段 + 保留的失败副本路径**再重试。
- **★"删不掉旧备份"与"备份不可信"是两件事**：已验证更新若无法删除过时包备份，**仍算成功但警告点名那个备份**；而**备份 link 被替换/读不到、备份目录被别的 writer 替换** → **更新失败**，不能降级成警告。
- → 判据：**校验清单要区分"内容"与"元数据噪声"**；把噪声当内容会频繁误报，把内容当噪声会静默放过损坏。**提升层**：工具（校验实现）/ 可复用 Skill（"可忽略项白名单"）。触发词：file hashes, inode identity, permissions, ownership, symlink targets, disposable cache, link counts and change times, .bin entries, up to five differing relative paths, backup directory replaced by another writer。

## r1049B · "我升的那个东西"要先证明：CLI、服务、runtime 是三处独立身份（来源：同上；逐串命中 `The first reports the CLI version; status reports a Gateway service targeting a different installation` / `compare update.root with gatewayService.layout.packageRootReal` / `gatewayService.layout.entrypointReal identifies the service binary` / `gatewayService.installationDrift explains a mismatch` / `the service can select a different Node than your shell` / `An unresolved service path means it could not be verified, not that no Gateway is running`）
- **★三处分别核，不能互推**：`openclaw --version` 只报 **CLI**；`openclaw status --json` 报的是**服务指向的另一个安装**——比 **`update.root` 与 `gatewayService.layout.packageRootReal`**，`entrypointReal` 指出**服务二进制**，`installationDrift` 解释不匹配。
- **★服务用的 Node 可能不是 shell 的 Node**：用 `node -p "process.execPath + ' ' + process.version"` 拿真实路径与版本，再对更新器检测到的 runtime 与要求范围；**只改 shell 的 Node 不会改服务定义**。
- **★多安装共存时先对齐入口，再谈重装**：Windows 用 `Get-Command openclaw -All` / `Get-Command node -All`，macOS/Linux 用 `type -a openclaw node`；**用目标安装的绝对 launcher 重试**，并按更新器给的恢复命令走。
- **★"没验到"不是"没有"**：preflight 里 **unresolved service path 只表示无法验证，不表示没有 Gateway 在跑**；manager 不可用只是警告并跳过自动重启，**ownership 拒绝必须先解决报出的不匹配**。
- → 判据：**升级事故的第一问是"我改的是哪个安装"**——CLI、服务包根、runtime 三个坐标任一错位，"升级成功"就只是改了个不相干的副本。**提升层**：工具（身份核对）/ 工作流（升级前自检）。触发词：CLI version, Gateway service targeting a different installation, update.root, packageRootReal, entrypointReal, installationDrift, service can select a different Node, Get-Command -All, unresolved service path。

## r1049B · 降级的三道硬墙：迁移不反演、服务忽略覆盖变量、新库缺旧表（来源：同上；逐串命中 `Downgrading the package does not reverse config or database migrations` / `Service startup ignores OPENCLAW_ALLOW_OLDER_BINARY_DESTRUCTIVE_ACTIONS=1, including values set in systemd's environment or unit drop-ins` / `it does not reverse migrations or bypass database compatibility checks` / `omit fleet_cells` / `Do not reconstruct the retired table or alter schema markers to bypass validation`）
- **★降包 ≠ 降状态**：包降级**不会**撤销 config 或数据库迁移；state 一旦迁到旧版不支持的格式，**唯一受支持路径是用匹配版本恢复已验证的迁移前备份**（且先停写）。
- **★覆盖变量骗不过服务启动**：旧 Gateway 拒读新写入 config 时，**跑新版二进制或从新版重装服务**；**服务启动忽略 `OPENCLAW_ALLOW_OLDER_BINARY_DESTRUCTIVE_ACTIONS=1`，包括 systemd 环境与 unit drop-in 里设的值**；该变量只给有意的 CLI 恢复动作，**不反演迁移、不绕数据库兼容检查**。
- **★"数字版本相同"也能被表结构挡住**：tenant-container 退役后新建的共享库**不含 `fleet_cells`**，需要该表的旧版即使**数字 schema 版本一致也会拒**；**不要重建已退役的表，也不要改 schema marker 去绕验证**。
- **★别用裸 `npm i -g` 当升级或恢复**：它**不保留上一代包、也不跑恢复流程**；用 `openclaw update`（会校验目标、跑必需 Doctor 迁移、验证激活后的 Gateway），或先做已验证备份。
- → 判据：**"回退到旧版"要先问"旧版读得懂现在的状态吗"**；读不懂就只有"备份+匹配版本"一条路，任何 marker 技巧都是把可恢复事故改成不可恢复事故。**提升层**：工作流（降级决策）/ 工具（服务启动语义）。触发词：does not reverse config or database migrations, matching release, OPENCLAW_ALLOW_OLDER_BINARY_DESTRUCTIVE_ACTIONS, systemd unit drop-ins, omit fleet_cells, numeric schema version matches, do not reconstruct the retired table, raw npm i -g。

## r1049C · 快照能不能用来恢复，由"写入指纹有没有变"决定，不由"文件在不在"决定（来源：docs.openclaw.ai `install/updating/rollback-and-recovery.md` 35,155B / `af88c4ede958`，2026-12-03 r1049C；逐串命中 `Snapshot capture first settles local SQLite writers under maintenance ownership` / `capture copies each database file family privately instead of opening the source` / `WAL files left by an exited writer are not mistaken for a change during capture` / `any change during Doctor, including Doctor's own writes or a newly created database, makes these snapshots available for manual recovery only` / `reports state-migrated-no-rollback` / `A Doctor that fails before writing therefore leaves the snapshots restorable`）
- **★捕获顺序本身是证据的一部分**：先在 **maintenance ownership** 下**结清本地 SQLite writer**，再**私有复制每个数据库文件族**（不是打开源文件）——这样"后来 writer 关机"不会被误判成"中途有人写"，**已退出 writer 留下的 WAL 也不会被当成捕获期变更**。
- **★指纹不变才是恢复资格**：Gateway 在捕获时已被确认停止、且候选从未被允许启动时，只有**写入指纹在 Doctor 与 restore 全程保持不变**才能先还原库再做包回滚；**任何变更——包括 Doctor 自己的写、或期间新建了一个库——都让快照降级为"仅手工恢复"**。
- **★拒绝要给"降级结果"，不是只给报错**：出现变更时**保留当前库**并报 **`state-migrated-no-rollback`**，同时给快照位置与 Doctor 恢复指引；反过来，**Doctor 在写之前就失败**，快照仍可恢复、包照常回滚。
- **★Windows 多一道排他检查**：合格捕获先跑与回滚相同的**原生 SQLite exclusion check**，把保留的 WAL 结清后再记指纹；**另一连接挡住排他 → 快照只能手工恢复**。
- → 判据：**"我有快照"只是材料，"我能证明它拍下后没人写过"才是许可**；证明不了就明确降级成手工路径，别让自动化去赌。**提升层**：工具（捕获顺序/指纹）/ 工作流（回滚准入）。触发词：settles local SQLite writers, maintenance ownership, copies each database file family privately, WAL files left by an exited writer, any change during Doctor, state-migrated-no-rollback, Doctor that fails before writing, native SQLite exclusion check。

## r1049C · 捕获时 Gateway 还没停：这份快照从出生起就只是"手工材料"（来源：同上；逐串命中 `Snapshots taken while a Gateway may still be writing are available for manual recovery only until verified successful activation` / `Migrated files are kept as *.migrated-* for inspection` / `A .receipt.json beside them records which files the rollback moved` / `Database restoration preserves current update history, including failure details recorded after capture` / `A candidate that may have served keeps the existing refusal to avoid discarding newer writes`）
- **★"可能还在写"是终身后果**：捕获时 Gateway 可能仍在写 → 这批快照**在验证成功激活前只能手工恢复**，**即使它后来正常退出也不升级为自动可恢复**。
- **★回滚留痕要能自查**：被迁移的文件保留为 **`*.migrated-*`** 供检查，旁边一份 **`.receipt.json` 记录回滚移动了哪些文件**，**下一次验证成功的更新才删除**；报告要点名快照与被挪走的文件。
- **★恢复库不许抹掉更新史**：数据库恢复**保留当前 update history**（包括捕获之后才记录的失败细节），**原始快照保持不变**；可能已经服务过请求的候选**保持拒绝**，避免丢弃更新的写入。
- **★能力跟着"执行它的那版"走**：已运行的旧 driver 不能从候选获得数据库回滚；**单换候选包也不能反演迁移**——有意降级只能"已验证的迁移前备份 + 匹配版本"。
- → 判据：**"拍的时候安不安全"决定"事后能不能自动用"**；把"事后它停了"当补救，等于用时间顺序替换因果证据。**提升层**：工作流（快照分级）/ 工具（留痕格式）。触发词：while a Gateway may still be writing, manual recovery only, migrated- files, receipt.json records which files the rollback moved, preserves current update history, candidate that may have served, replacing its package alone。

## r1049C · 遇到未支持的 checkpoint 恢复记录：保留现场、拒绝变更，别用 finalize 绕过（来源：同上；逐串命中 `An existing pending checkpoint-recovery record blocks further mutable updates` / `The updater reports that it is unsupported and leaves its records, backups, and state unchanged` / `Do not remove or alter retained artifacts to force a clean status, and do not use update finalize to bypass the refusal` / `An interrupted or refused restore is not a successful rollback`）
- **★未支持的恢复记录是一道"总闸"**：只要存在**待处理的 checkpoint-recovery 记录**，后续**可变更新一律被挡**；更新器明确报"不支持"，并**原样保留记录、备份与状态**。
- **★不许为了"看起来干净"动现场**：**不要删除或改动保留工件去逼出 clean status，也不要用 `update finalize` 绕过拒绝**——这两条都会把"可救"变成"证据没了"。
- **★"恢复中断/被拒"不算回滚成功**：状态判断要看**结果**，不是看"我跑过恢复命令"；现场留给**兼容的恢复实现**或**独立验证过的备份**。
- → 判据：**未知格式的恢复记录 = 未完成的账**；正确动作是"停手 + 留证 + 找能读它的实现"，不是"清账让它消失"。**提升层**：工作流（拒绝语义）/ 可复用 Skill（"保留现场优先"）。触发词：pending checkpoint-recovery record, blocks further mutable updates, reports that it is unsupported, leaves its records backups and state unchanged, do not use update finalize to bypass, interrupted or refused restore is not a successful rollback。

## r1049C · schema-neutral 的边界：新建库可以中性，但"上一代读不读得懂"仍要单独过（来源：同上；逐串命中 `Databases first created during activation or verification are schema-neutral when their version matches the new version's supported version for that database kind` / `A changed schema version or missing pre-existing database, or a new database at a foreign version, still blocks rollback` / `checks that the previous package supports any new database` / `refuses rollback with rollback-state-unverified` / `restores ... exact pre-activation config bytes, including the previous writer stamp` / `Config replacements use owner-only permissions (0600)`）
- **★"新库"可以算中性，但有三个前提**：activation/verification 期间**首次创建**的库，只有**其版本匹配新版对该类库支持的版本**才算 schema-neutral；**schema 版本变了、原有库缺失、或新库是外来版本**，一律挡住回滚。
- **★恢复代码前还要问"旧版认不认新库"**：即使库侧检查通过，也要确认**上一代包支持这些新库**；未知或不兼容 → 以 **`rollback-state-unverified`** 拒绝，不硬装。
- **★回滚要回到"精确的字节与身份"**：恢复 **package + command shim + service definition + pre-activation 的精确 config 字节（含上一任 writer stamp）**；config 有替换时用 **0600**，**没变就不写**；owned 且可写的 service metadata 刷新，**受保护的 service 定义保持原样**。
- → 判据：**"库没被改"与"旧版能读"是两道独立检查**；只做前者，会把旧版装回去再让它起不来。**提升层**：工具（回滚判据）/ 工作流（恢复清单）。触发词：first created during activation, schema-neutral, foreign version, previous package supports any new database, rollback-state-unverified, exact pre-activation config bytes, previous writer stamp, 0600。

## r1050A · 多库备份不是"同一瞬间"：每库各自一个一致快照，锚点单拷不等于备份了数据（来源：docs.openclaw.ai `cli/backup` 422,725B / `088b3234a32f`，2026-12-03 r1050A 本轮 `.md` 实拉；逐串命中 `Each PostgreSQL store is exported from one REPEATABLE READ READ ONLY snapshot` / `separate stores are captured one after another, not at one shared instant` / `Rows committed after a store's snapshot belong to the next backup` / `A PostgreSQL capture contains the original anchor, a sanitized SQLite export image, and a format-2 manifest` / `The manifest contains no DSN` / `Keep these artifacts together; copying only the anchor does not back up rows` / `For older archives without the list, only declared global/agent snapshots can be imported`）
- **★一致性是"每库内一致"，不是"跨库同一时刻"**：每个 PostgreSQL store 从**一个 `REPEATABLE READ READ ONLY` 快照**导出，**store 之间先后抓取**；某库快照之后提交的行**属于下一次备份**。→ 判据：**别把跨库备份当"全局时间点恢复"**——恢复后要预期库间存在时间差，跨库业务校验必须容忍或用业务事件重放补齐。
- **★"锚点 + 导出镜像 + manifest"三件套缺一不可**：一次 PG 捕获 = **原 anchor + 净化后的 SQLite 导出镜像 + format-2 manifest**（含 profile/engine/store UUID/版本/活动片段/分配事实/大小/哈希，**不含 DSN**）；**只拷 anchor 不备份行数据**。→ 判据：**备份校验要按清单数件数**，少一件就等于没备份；manifest 无 DSN 也意味着恢复要另配连接。
- **★老档案没有清单时只能导"声明过的"快照**：没有该列表的旧档案，**只有声明为 global/agent 的快照可导入**，未列出的导出**只当普通文件**并提示用当前版本在源安装上重跑备份。→ 判据：**"备份里有文件"不等于"能恢复进运行态"**；升级前用"将来可能要回滚到的那个版本"做一次校验过的备份（与 r1049C 的降级硬墙配对）。
- **提升层**：工具（快照隔离级别、三件套）/ 工作流（跨库恢复预期、升级前备份版本匹配）/ 可复用 Skill（"每库一致点、清单为准、锚点非数据"）。触发词：REPEATABLE READ READ ONLY、one after another not one instant、rows after snapshot belong to next backup、anchor plus export image plus format-2 manifest、manifest contains no DSN、copying only the anchor、older archives without the list。

## r1050B · `VACUUM` 只瘦一次，改 `auto_vacuum` 才能持续回收；增量回收不压实半满页（来源：docs.openclaw.ai `cli/doctor/sqlite-maintenance` 321,307B / `823883ac5162`，2026-12-03 r1050B 本轮 `.md` 实拉；逐串命中 `SQLite keeps pages freed by deletes available for reuse inside the database file` / `Older databases created with auto_vacuum=NONE cannot release those pages through OpenClaw's routine incremental reclamation` / `A plain VACUUM shrinks the file once but leaves that mode unchanged` / `it also enables auto_vacuum=INCREMENTAL, so routine maintenance can reclaim pages from later deletes` / `It does not repack partially filled pages, so explicit offline compaction remains useful after large cleanup operations`）
- **★"文件变小了"和"以后还能回收"是两件事**：删除释放的页仍留在库文件里供复用；`auto_vacuum=NONE` 的旧库**routine 增量回收根本放不出来**；**裸 `VACUUM` 只缩一次，不改这个模式**；配套 compact 命令会**同时把 `auto_vacuum` 设为 `INCREMENTAL`**，后续删除才可被例行维护回收。→ 判据：**清完一次大删要问"下次还涨吗"**——只 VACUUM 不转模式，等于每次都要手工再来一遍。
- **★增量回收不重排半满页**：它只归还**整页空闲**，**不压实部分填充的页**，所以**大清理之后仍需要显式离线压实**。→ 判据：**回收率低于预期不是 bug**，是碎片形状问题；碎片多时用离线 compact，而不是反复删数据。
- **★压实不动保留策略**：压缩**保留留存数据，不改变 session/transcript 的保留设置**。→ 判据：**"库小了"不等于"留存变短了"**，别把空间变化误读成数据被删。
- **提升层**：工具（auto_vacuum 模式、VACUUM/compact 差异）/ 工作流（大删后的维护顺序）/ 可复用 Skill（"一次性瘦身 vs 可持续回收"）。触发词：auto_vacuum=NONE、plain VACUUM shrinks once、auto_vacuum=INCREMENTAL、routine incremental reclamation、does not repack partially filled pages、offline compaction after large cleanup。

## r1050B · 自动维护的"可延期"与"必须失败"要分开：资源不够可以推后，一致性不确定不能带病启动（来源：同上；逐串命中 `Normal updates now perform this conversion once for existing shared-state and agent databases after Doctor finishes schema repairs` / `Databases already using FULL or INCREMENTAL are left alone` / `Insufficient or unmeasurable free space, unsafe file aliases, and an active SQLite reader defer this optional cleanup with the matching manual command` / `This deferral does not stop the normal update` / `Failed integrity checks or an unverified conversion keep the update failed rather than restarting against uncertain state` / `The automatic check conservatively measures possible SQLite temporary volumes`）
- **★两档处置不是同一档**：**空间不足/不可测、文件别名不安全、有活跃 SQLite reader** → **延期**这次可选清理，**给出手工命令，正常更新照常继续**；**完整性检查失败或转换未验证** → **保持更新失败**，**不得带着不确定状态重启**。→ 判据：**先问"这是资源问题还是正确性问题"**；资源问题可以推后并留手工入口，正确性问题必须阻断——把两者都当"警告"就是把不确定性放进运行态。
- **★转换只做一次且不碰已合格的库**：正常更新在 Doctor 完成 schema 修复后、维护仍持有已停 Gateway 时，对现有共享态与 agent 库各做一次转换；**已经是 `FULL`/`INCREMENTAL` 的库不动**。→ 判据：**幂等靠"检查现状再决定"**，不是靠重复执行；重复跑转换要有"已合格即跳过"的前置判断。
- **★保守估算临时空间**：自动检查会**保守估算 SQLite 可能的临时卷**；**未使用的回退卷空间低或不可测也会导致延期**，因为运行时无法可靠报告 SQLite 实际选的临时目录。→ 判据：**"我这盘还很空"不足以判定可做**，要按"SQLite 可能落到哪"估；报延期时给出离线命令与空间检查步骤。
- **提升层**：工作流（维护失败的降级分级）/ 工具（转换前置条件、空间估算）/ 可复用 Skill（"资源可延期、正确性必须失败"）。触发词：defer this optional cleanup、does not stop the normal update、keep the update failed、restarting against uncertain state、already using FULL or INCREMENTAL left alone、conservatively measures possible temporary volumes。

## r1067A · 分诊的输入面是"不是你生产的单"：自产票已 agent-ready，再分一遍是重复劳动（来源：raw.githubusercontent.com/mattpocock/skills/main/skills/engineering/triage/SKILL.md 6,558B `917b0baf74be`，2026-12-04 r1067A 一手 raw 实拉；逐串命中 `Triage is only for issues **you didn't create**: bug reports, incoming feature requests, anything that arrives raw.` / `Tickets that \`/to-tickets\` produced are already agent-ready, so **don't triage them**.`；与 §r707C 分工——那条管状态机本身，本条管**哪些单该进这台机器**）
- **★准入判据是"谁生产的"，不是"重不重要"**：分诊只处理**不是你创建的原始到达物**——bug 报告、外部功能请求、任何未经加工就进来的东西。`to-tickets` 产出的票**已经是 agent-ready**，缺的是实现不是分类，再走一遍分诊是纯重复。→ 判据：**一张单进来先问"它是被谁生产出来的"**：人报的原始件要分诊，规划器拆出来的票直接进实现队列；把自产票也丢进分诊，等于让自己的规划成果重新接受一遍外部质检。
- **★"发现面"与"处理面"要分开：过滤只用来少看，不用来不看**：待处理清单固定三桶、按最旧优先——① 从未分诊（未标）② `needs-triage`（评估中）③ `needs-info` 且报告者在最近一次分诊笔记之后有新回复。每项给计数与一行摘要，由维护者挑。外部 PR 的过滤**只作用于发现**（协作者在途 PR 不算分诊工作），但**被显式点名的 PR 永远处理，不看作者**。→ 判据：**"这单是谁提的"可以决定它要不要出现在清单里，不能决定它被点名后要不要处理**；把过滤写进处理逻辑，就会出现"熟人提的 bug 被静默跳过"。
- **★分诊前先做两项代码库检查，且"没搜到"必须能说出搜过哪些词**：① **冗余检查**——按**领域概念**而不是请求的字面措辞，搜这个行为是不是已经实现过，并**报告你搜了哪里**；② **前次否决**——读越界知识库，看有没有同概念的旧裁定。命中已实现时，关闭理由**指向代码所在处**，不写进否决库。→ 判据：**按措辞搜必漏**（用户说"夜间主题"，代码里叫 `theme`），所以搜索键要用项目自己的词；**"我查过了没有"若说不出检索范围，就只是一句态度**。
- **提升层**：工作流（分诊准入与发现面）。触发词：不是你创建的单、自产票不再分诊、原始到达物、三桶发现面、最旧优先、外部 PR 只过滤发现面、点名即处理、冗余检查按领域概念、报告搜索位置、已实现指向代码处。

## r1086C · diff 要按"审阅价值"重排：核心→接线→样板，密集逻辑配伪代码与旧新对走（来源：GitHub `cursor/plugins`·`pr-review-canvas/skills/pr-review-canvas/SKILL.md`（SHA `1a35b6e87a2762a016bb11e6b986ef5f0d0cb3bb`），2026-12-05 r1086C 本轮经 GitHub connector 实拉；逐串命中 `not in file-tree order` / `Lead with core logic. The reviewer's attention is freshest at the top` / `Boilerplate & mechanical` / `add a short pseudocode summary next to the diff` / `walk it through both the old and new code paths side-by-side` / `pair it with a short tag (e.g. "Subtle", "Breaking", "Race condition", "Perf")` / `If the user didn't provide a PR link, stop and ask`）
- **★顺序按审阅价值，不按文件树**：① 核心逻辑（新行为、算法、状态迁移、API 面变化，给完整 diff 与上下文）→ ② 接线与集成（路由注册、依赖注入、配置管道，压缩到"足以确认正确"）→ ③ 样板与机械改动（import 重排、重命名、生成代码、格式化，只列文件名与统计）。**核心逻辑必须放最前**，审阅者注意力在开头最锋利。→ 判据：**按字母序/目录序呈现，等于让审阅者先读 20 个 import 再找真正的改动**。
- **★密集逻辑先给伪代码，再给真代码**：深嵌套、状态机、重试/退避、多步变换这类难扫的 hunk，旁边配几行伪代码——剥掉语言语法、错误处理与样板，只留算法与控制流，让审阅者**先确认意图**再核对实现。→ 判据：**伪代码只用于"读不动"的块**；给每个 hunk 都配一份镜像，等于把 diff 抄两遍。
- **★行为变化难预测时，拿一个具体输入把旧/新路径并排走一遍**：选小而真实的输入，逐步走到**分叉的那一步**，写明可观察结果差异。→ 判据：**"这段逻辑变了"不是结论，"这个输入在旧代码得 A、新代码得 B"才是**；只对反直觉的改动用，普通改动不需要。
- **★真棘手的块单独隔离 + 一个标签 + 一句话**：标签用 `Subtle` / `Breaking` / `Race condition` / `Perf` 这类**指向风险类型**的词，紧贴代码，让"担忧"和"代码"同屏。→ 判据：**标签一多就失效**——满屏 Subtle 等于没有重点；只标"容易漏且后果实"的。
- **★审查对象必须显式：没给 PR 链接就停下来问**，不要猜当前分支、不要用最近提交推断、也不要退回本地 `git diff` 兜底。→ 判据：**审错 diff 的代价是全部结论作废**；先锁定"审哪一份"，再开始读。
- **★评论写"为什么"和"跨文件交互"，不写 changelog**：说明动机、文件之间的调用关系（"core.ts 的新校验被 routes.ts 的新路由调用"）、以及 diff 本身看不出来的约束；每条一到两句。→ 判据：**复述 diff 的评论没有信息增量**，审阅者自己看得见改了什么。
- **提升层**：工作流（diff 重排与呈现顺序）/ 可复用 Skill（审查报告骨架）/ 工具（伪代码与对走模板）。触发词：PR review canvas、reviewer value order、core logic first、wiring、boilerplate、pseudocode summary、old vs new trace、divergence point、Subtle、Breaking、Race condition、Perf、ask for the PR link。

## r1094B · 发布验证：先验字节再跑代码、历史状态三态显式、子进程不是沙箱（来源：raw.githubusercontent.com/ankhorage/devtools/main/README.md 5,030B `4479dd72eece`，2026-12-05 r1094B 一手 raw 实拉；逐串命中 `Release order is APM protocol, package-owner metadata/code, then consuming applications.` / `Build after Changesets versioning and descriptor synchronization.` / `An artifactPath retains accepted bytes exclusively, so publication need not repack or rerun lifecycle scripts.` / `expectedIntegrity rejects a stale candidate before any owner code loads.` / `No metadata means not applicable, not a claim that no migration is needed.` / `The descriptor declares supported no-migration, required migration, or unsupported/manual history explicitly.` / `Consent permits trusted executable code; a child process is not a security sandbox.`）
- **★发布验收对象是"打包后的那份字节"，不是源码树；验收通过就把字节留存，发布时不再重打包、不再重跑生命周期脚本**：`An artifactPath retains accepted bytes exclusively, so publication need not repack or rerun lifecycle scripts.`。→ 判据：**"我验过"和"我发出去的"必须是同一份东西**——重新打包会引入新的时间戳、依赖解析、postinstall 副作用，验的和发的就不是一个对象；留存字节让"验收即发布"成立。→ **提升层**：工作流（发布）/ 工具（制品留存）。
- **★完整性校验要在加载任何被发布方代码之前跑；过期候选直接拒，不给"先跑起来再说"的机会**：`expectedIntegrity rejects a stale candidate before any owner code loads.`。→ 判据：**校验位置就是安全边界**——放在加载后就只是事后日志；`stale` 要当成"不可执行"而不是"提示一下"。→ **提升层**：工具（发布门）/ 工作流。
- **★历史兼容必须三态显式：无需迁移 / 需要迁移 / 不支持需人工；没有元数据只表示"不适用"，不表示"不需要迁移"**：原文 `No metadata means not applicable, not a claim that no migration is needed.`，且上一版 descriptor 的迁移 checksum 不可变、跨 owner 的前置条件要校验。→ 判据：**"没说"不能被读成"没有"**——默认值决定升级路径，沉默默认会让人跳过真实迁移；三态写清，升级前就能判断代价。→ **提升层**：工作流（版本兼容）/ 可复用 Skill（元数据模板）。
- **★"同意执行受信代码"不等于"沙箱"：子进程只是隔离进程，不是安全边界**：`Consent permits trusted executable code; a child process is not a security sandbox.`。→ 判据：**同意与隔离是两件事**——用户点了同意，只说明这段代码被信任，不说明它能挡住恶意行为；对外说明时必须分开写。→ **提升层**：工作流（安全声明）。
- **提升层**：工作流 / 工具 / 可复用 Skill。触发词：验收字节即发布字节、artifactPath、不重打包、先验完整性再加载、stale 即拒、迁移三态、无元数据≠无需迁移、子进程不是沙箱、同意≠隔离。

## r1098C · 分发只管"人格/设置/定时"，记忆/会话/凭据永不覆盖；已发布却从未被唤起的能力要声明式退役并留审计（来源：shikanime-labs/skills main/README.md 17,577B `745e5779dfc4` + andresanemic/lore-plugin main/README.md 75,638B `770457bd2ca4`，2026-12-05 r1098C 一手 raw 实拉；逐串命中 `persona, settings, and cron are distribution-owned` / `memories, sessions, and credentials are never touched` / `Credential values are blanked in this repo` / `fill them in after install` / `Verifies which published kit capabilities have gone unexercised and withdraws them declaratively` / `with a changelog so the withdrawal itself is auditable`）
- **★分发包的所有权要写成双向清单**：可被分发覆盖的只有人格/设置/定时任务；记忆、会话、凭据三类**永不触碰**；仓库里的凭据值一律留空，安装后由人填。→ 判据：**"更新"必须先说清它能改什么**——把用户私有状态纳入覆盖范围，一次升级就能抹掉对方几个月的记忆；凭据进仓即泄露，留空是唯一安全默认。→ **提升层**：工作流（分发治理）/ 可复用 Skill。触发词：分发所有权、永不触碰、凭据留空、升级边界。
- **★发布要有对称的"退役"动作：定期核对已发布能力里哪些从未被唤起，声明式撤下，并留一条可审计的撤下记录**。→ 判据：**未被使用的能力不是资产而是负债**（占常驻预算、误导选择、维持成本）；撤下要写清"撤了什么、依据是什么"，否则下次有人会把它当丢失功能又加回来。→ **提升层**：工作流 / 可复用 Skill。触发词：退役、从未被唤起、声明式撤下、撤下审计。

## r1099B · 每个独立验证过的增量立即提交并确认 SHA，push 后回读远端 SHA（来源：raw.githubusercontent.com/samuelj1519/devnorm-kit/main/skills/devnorm/SKILL.md 3,627B `0190b3c2eb77`，2026-12-05 r1099B 一手 raw 实拉；逐串命中 `promptly commit each complete, independently verified increment and confirm its SHA` / `read back the remote SHA after pushing` / `Verify changed install or upgrade commands and published links under documentation closeout`）
- **★提交单位是"完整且独立验证过的增量"，提交后确认自己的 SHA，推送后回读远端 SHA**。→ 判据：**"我推了"不等于"远端有了"**——push 的成功回显可能来自本地或中间层，只有回读到的远端 SHA 与本地一致才算同步；同理，"提交了"要能报出 SHA，否则后续无法定位与回滚。→ **提升层**：工作流（交付闭环）/ 工具（git 校验）。触发词：提交增量、确认 SHA、回读远端 SHA、推送不等于同步。
- **★文档收尾要按"实际入口"验证：改过的安装/升级命令要真跑一遍，发布链接要实际可达**。→ 判据：**文档里的命令和链接是可执行断言，不是文案**——版本号、包名、路径任何一处漂移都会让新用户第一步失败；收尾清单里逐条打勾"跑过/点开过"，没跑过的标未验证，不写成已验证。→ **提升层**：工作流（发布收尾）/ 可复用 Skill（交付检查）。触发词：实际入口、安装命令实跑、链接可达、文档收尾。

## r1100B · 到期风险要按时间轴预测、每条发现挂位置与来源；依赖守卫在 dry-run 阶段用证据拦（来源：raw.githubusercontent.com/velella-sh/offing/main/README.md 8,321B `08c636af0b9b`，2026-12-05 r1100B 一手 raw 实拉；逐串命中 `Offing finds end-of-life and deprecated runtimes, packages, and GitHub Actions at the exact file and line, with sources and migration steps` / `forecast .` / `twelve-month forecast locating an unsupported actions/checkout runtime in a workflow` / `The dependency guard stops a dry-run install of deprecated request@2.88.2 before npm runs` / `adopting a baseline`）
- **★"会过期"是与"有漏洞"并列的一类独立风险，要按生命周期截止日做未来 12 个月的预测，而不是等它报错**：`forecast` 给出未来一年内会到期的运行时/包/Action，每条带精确 `文件:行号`、来源与迁移步骤；`upgrade-check --graph` 再把阻塞按直接依赖分组。→ 判据：**EOL 不会以异常形式出现，它表现为"某天 CI 突然不能跑"**——按截止日提前排期，比事后救火便宜；结论必须能指到仓库里的哪一行，否则无法派工。→ **提升层**：工具（生命周期扫描）/ 工作流（技术债排期）。触发词：EOL 预测、未来 12 个月、文件行号、来源与迁移步骤、升级阻塞图。
- **★依赖守卫放在"预演安装"这一步，用证据而不是黑名单决定放不放行**：守卫在 `npm` 真正执行前拦住 `request@2.88.2` 的 dry-run 安装，并显示该版本的弃用证据；接入时先"采纳基线"，存量不一次性全红。→ 判据：**等装完再扫已经晚了**——包的生命周期脚本在安装时就会跑；拦在 dry-run 前，才能既不改锁文件又拿到判断依据；给证据而非一句"不推荐"，是让人能复核"这条到底还成不成立"。→ **提升层**：工作流（依赖准入）/ 工具（dry-run 守卫）。触发词：dry-run 安装前拦、弃用证据、baseline 采纳、生命周期脚本、先拦后装。

## r1108B · 技能版本钉住语义：固定引用不跟新、`latest` 到新会话才解析（来源：智谱 Z Managed Agents 官方文档《Agent Skills》2026 实拉，逐字 `已固定的 Session 不会自动切换 Skill；Agent 显式引用版本时需更新引用，引用 latest 时则在新建 Session 时解析最新版本` / `市场列表提供免责声明入口，详情显示条目提供的许可证名称；未提供时显示"许可证未提供"` / `内置：type:zai ... 不固定承诺某个名字或版本永远存在`，2026-12-05 r1108B 落地）
- **★版本解析的时点必须写死：钉住=永不变，`latest`=新会话时快照，不是每轮重解析**：官方口径是"已固定的 Session 不会自动切换 Skill"；引用 `latest` 时"在新建 Session 时解析最新版本"——**同一个会话内中途换版不是默认行为**。→ 判据：**任何"skill 版本"字段都要回答"何时解析、何时重解析"**；长任务会话中升级技能必须显式起新会话或更新引用，否则同一次运行里前后两段用的是不同版本的指令而无人知道。
- **★内置来源不得承诺"名字与版本永远存在"**：文档对内置技能明确"不固定承诺某个名字或版本永远存在"，自定义技能才是 `type:custom` 上传的稳定包。→ 判据：**依赖内置/市场技能的地方要写降级路径**（取不到时用什么替代、报什么错），不要把"市场上现在有"当成 SLA；长期工作流优先钉自定义包。
- **★分发页面必须暴露发布者、来源、版本、许可证或"未提供"**：市场条目给出版本与包内容预览、许可证名称，缺失时显式写"许可证未提供"，包内可见 LICENSE/NOTICE。→ 判据：**"许可证未提供"要当成一个风险项记录，而不是空白**；引用第三方技能前先看这条，缺许可证=不可再分发。
- **提升层**：工作流（版本解析时点）/ 工具（依赖降级路径）/ 可复用 Skill（技能依赖清单）。触发词：版本钉住、不自动切换、latest 新会话解析、会话内换版、内置不承诺存在、type:zai、type:custom、许可证未提供、LICENSE NOTICE、降级路径。

## r1109A · 导出要带依赖闭包：包能打开不等于能跑（来源：Dify 1.19.0 release notes 二手转述 2026-11-07/11-18 + 智谱 Managed Agents Skills 文档 2026-12-05 实拉）
发布物从"一个流程"变成"流程 + 它调用的子工具 + 子工具自己的依赖"之后，验收标准必须跟着变。

- **★应用导出必须携带其调用的 Workflow Tool 及其依赖**：1.19 的包格式 v2 把 Workflow Tool 依赖一起打包，而不是只导出主流程。→ 判据：验收导出物 = 在**干净环境**导入并跑通一条主路径；"文件生成成功""导入没报错"都不算，缺子工具时常常是运行时才降级。
- **★技能目录名首版即固定，版本演进不许改 slug**：同一技能的目录 slug 在第一版建立后固定，新版上传改变目录名会被拒（目录冲突）。→ 判据：重命名技能要当成"新建技能 + 迁移引用"，不能原地改名；引用方按目录定位的地方会全部失效。
- **★删除有结构约束：不能只剩零个在架版本，也不能用删版代替删技能**：不能删技能的最后一个在架版本（400），要清空就删整个技能；被摘牌的资源从目录消失，但已固定会话保留可运行字节，直到最后一个有效引用消失才回收。→ 判据：下线清单要同时列"版本数 / 活跃会话引用 / 依赖它的 Deployment"；以为删一个版本等于下线，是发布事故的常见起点。
- **提升层**：工作流（导出验收、下线流程）/ 工具（包依赖闭包）。触发词：依赖闭包、ifpkg v2、Workflow Tool 打包、干净环境导入、slug 首版固定、不许改目录名、最后一个在架版本 400、删技能不删版、固定会话保留字节、Deployment 失败。

## r1130B · 技能锁文件的哈希是可复算契约：路径+长度+内容进同一 SHA-256，且按 commit 取源
（来源：github.com/vercel-labs/skills README 2026-12-06 r1130B 实拉；逐串命中 `skills-lock.json` / `computedHash` / `--frozen-lockfile` / `fetch that commit, not the latest commit on ref` / `--rename`）

- **★`computedHash` 覆盖「装进项目的那份文件」，不是上游仓库的目录**：收集 skill 目录下全部文件，排除 `metadata.json`、`.git`、`__pycache__`、`__pypackages__`；符号链接按指向的目标计入，断链/成环/指向限制外的排除；Git 源的限制边界是仓库根，本地源是 skill 目录。路径用 `/` 分隔、按 UTF-8 字节排序，逐个喂 `path` + NUL + 内容字节长度（十进制 ASCII）+ NUL + 内容进**同一个** SHA-256，取小写十六进制。空集合的哈希是 `e3b0c442…b855`（空串的 SHA-256）。→ 判据：**要校验就照这个规范自己算一遍**，别拿目录 mtime 或文件数当指纹；`--rename` 会改 SKILL.md 里的 `name`，装出来的哈希与上游不同，比对时必须用「安装后形态」。**提升层**：工具（指纹规范）/ 工作流（安装校验）。
- **★锁文件记录的是 commit，不是 ref**：Git 源条目同时写 `commit`；`skills install`（含 `--frozen-lockfile`）与 `skills sync --frozen-lockfile` 拉的是那个 commit，而非 `ref` 的最新提交，所以上游继续前进后恢复仍能对上哈希；`skills update` 才把 `commit` 前移。v1 锁在网络可用时静默升级：文件仍匹配 v1 哈希的项重算新哈希，其余项写空哈希，`--frozen-lockfile` 会一直失败直到重新安装。→ 判据：**「锁了版本」不等于「可复现」**——只写版本号/分支名，源一动就漂；要复现必须钉 commit（或内容哈希），并让 CI 用 frozen 模式在漂移时**失败**而不是自动更新。**提升层**：工作流（可复现安装）/ 可复用 Skill（依赖治理）。

**来源与判非**：vercel-labs/skills（42.5k star，752 commits）README 本轮一手实拉、逐串命中，含三个官方哈希测试向量。判非：`r557C`/`r628A` 管发布与组件升级流程；本节管**技能依赖的锁文件格式与恢复语义**，重叠 <25%。

## r1135A · 托管运行时的依赖漂移：扫 import 装包、默认最新、全流程同版本（来源：Pipedream《Python》文档 2026-12-06 实拉；逐串命中 `the pipreqs package` / `deploys the latest version` / `cannot use different versions of the same package in different steps` / `only export JSON-serializable data`）
- **依赖靠扫描 import 反推，不读 requirements.txt**：平台用 `pipreqs` 从代码里的 `import` 推断要装的包；`import` 名与 PyPI 包名不一致时（如 `import telegram` 对应 `python-telegram-bot`）必须用魔法注释 `# pipedream add-package python-telegram-bot` 显式指定。判据：**声明文件不是唯一事实源**——动态安装型运行时里，“代码里 import 了什么”才是。
- **每次部署默认装最新版**：除非写 `# pipedream add-package pandas==2.0.0` 钉版本，否则每次改动部署都会拉当时最新版。判据：**“昨天能跑今天挂”先查依赖是否被静默升级**；托管运行时要把版本钉在代码里，不能指望环境快照。
- **同一流程内不能分步用不同版本**：一个 workflow 的所有步骤共享同一包版本，跨步骤的版本差异不被允许。判据：**升级依赖是流程级决策**，不能按步骤局部升；两段代码需要不同大版本时只能拆成两个流程/两个环境。
- **步骤间只能传 JSON 可序列化数据**：字符串、数字、列表、字典可以跨步骤；对象、连接、文件流不行。判据：**跨步骤边界先序列化**，把“传对象”改成“传可重建的字段”，否则下游拿到的是空或报错。
- 提升层：工具 / 工作流（可复现运行）。

## r1136A · 供应商 EOL 三段判据：退役的是产品线不是账号体系、停服日与数据删除日是两个日期、结构导出不等于可运行迁移（来源：docs.pipedream.com/workflows 停服公告，2026-12-06 r1136A 本轮实拉；逐串命中 `Pipedream Workflows and String will shut down on March 31, 2027` / `Pipedream Connect is not affected by this change` / `Workflows are now in maintenance mode` / `no longer accepting signups or subscriptions` / `All Workflows data will be permanently deleted by April 30, 2027` / `including the credentials and OAuth tokens` / `download the structure of your workflows as JSON, one project at a time`）
- **★同一供应商内部按产品线切割：一条产品线退役，不代表账号体系或其它产品退役**：公告明确 Workflows/String 于 2027-03-31 停服，而 `Pipedream Connect is not affected`（Connect API / MCP Servers / API Proxy 继续支持与开发）。→ 判据：**听到"某平台要关了"先问关的是哪个产品面**——把整家供应商判死会误伤仍在维护的接入层；反过来，用着退役产品线也不能拿"同厂其它产品还在"当续命理由。
- **★停服日与数据删除日是两件事，迁移窗口按后者算**：服务跑到 2027-03-31，但 `All Workflows data will be permanently deleted by April 30, 2027`，且明确包含已连接账号的 `credentials and OAuth tokens`。→ 判据：**备份/导出的 deadline 是删除日不是停服日**（本例多 30 天）；计划里两个日期都要写，凭据类数据单独列——它不是"配置"，删了要重新授权。
- **★结构导出只保住"长什么样"，保不住"能不能跑"**：官方只提供把工作流结构导成 JSON、一次一个项目的工具；运行状态、凭据、外部连接都不在结构里。→ 判据：**"能导出"不等于"能迁移"**——迁移验收必须含重建凭据、重连外部系统、真跑一次；只比对 JSON 结构会在切换当天才发现跑不起来。
- **★"维护模式"是冻结窗口：存量继续跑、停新增、不再发新功能**：`maintenance mode` + `no longer accepting signups or subscriptions`；订阅在该日自动取消并按比例退款。→ 判据：**进入维护模式后不得再新增依赖**，只做迁移；把新自动化建在冻结产品上，等于给自己排一个必来的返工。
- **提升层**：工作流（依赖退役与迁移排期）/ 工具（选型生命周期）。
- 触发词：产品线退役 vs 账号体系、Connect 不受影响、maintenance mode、停新增、停服日与删除日、凭据一并删除、结构导出 JSON、导出不等于可迁移、冻结窗口不新增依赖。

## r1146B · 插件版本有两条互斥语义：不写 `version` 就回落 commit SHA（每次提交=发新版），写了才钉住；manifest 容忍未知字段但不容忍类型错（来源：Claude Code《Plugins reference》2026-12-07 实拉；逐串命中 `If omitted, Claude Code falls back to the git commit SHA` / `every commit is treated as a new version` / `plugin.json wins` / `reports unrecognized fields as warnings, not errors` / `Fields with the wrong type still fail` / `Pass --strict to treat warnings as errors`）

- **原文事实（版本语义二选一）**：`plugin.json` 的 `version` 是可选语义版本。**写了就钉住该版本串，用户只在你 bump 时收到更新；不写则回落 git commit SHA，于是每次提交都被当成一个新版本**。若 marketplace 条目也写了版本，**`plugin.json` 胜**。
- **原文事实（manifest 宽容度）**：插件清单整个可省略（自动发现组件、用目录名当 `name`）。**Claude Code 忽略不认识的顶层字段、`validate` 只当警告**——所以一份 `plugin.json` 可以同时兼任 VS Code/Cursor 扩展清单、npm `package.json`、MCPB/DXT bundle；但**类型错（如 `keywords` 写成字符串）是加载错误**。`claude plugin validate --strict` 把警告升为错误，适合放进 CI 挡"字段名拼错/残留自别家清单"。
- **原文事实（本地 vs 托管生效）**：本地相对路径 marketplace 直接读源文件，**编辑在下次会话开始或 `/reload-plugins` 后生效，不需要改 `version`**；托管安装拿的是插件缓存副本，**必须有新版本才会更新**。
- **判据**：要么显式 semver 并把它当发布动作，要么接受"每次 commit 即发版"——两者不能混着以为"我改了但用户没收到"；本地调通≠托管用户已更新。多生态共用一份 manifest 时，用 `--strict` 在 CI 里兜住拼写与类型。
- **提升层**：工具（清单与版本机制）/ 工作流（发布节奏与 CI 门）。

## r1174B-3 · 导入 ≠ 上线：DSL 更新覆盖草稿（含未发布改动），发布才切换线上；URL/API key 保留（来源：docs.dify.ai/en/cli/create-and-update-apps-from-dsl-files 321,661B，2026-12-08 r1174B 本轮实拉；逐串命中 `Only Workflow and Chatflow apps can be updated from a file` / `Updating keeps the app's web app URL and API keys` / `The import replaces the app's draft, including any changes not yet published` / `The new workflow goes live when you publish`）

- **★更新有类型门槛**：只有 **Workflow / Chatflow** 能从文件更新；其他应用类型只能"从 DSL 文件新建"，不能原地更新。→ 判据：流水线里先判 `mode`，否则会把"不支持更新"当成"导入失败"。
- **★更新保留身份、覆盖内容**：更新保留应用的 **web app URL 与 API keys**（外部集成不会因换代断），但 import **直接替换当前草稿，包括尚未发布的改动**——本地/暂存区里没发布的修改会被无声覆盖。→ 判据：导入前先导出或快照当前草稿；要留"线上那一版"，必须先发布再导出，不能拿草稿当线上备份。
- **★导入成功 ≠ 已上线**：新 workflow 只有在 **publish 之后**才生效；发布前线上仍跑旧版。→ 判据：把"导入成功"和"发布生效"拆成两个验收门，中间留验证/回滚窗口。
- **★应用级操作不吃 PAT**：import / export / check / publish / rollback 必须用登录态；personal access token 不能做这些应用级动作（PAT 只适合跑应用或集成）。→ 判据：CI 里发布应用要用专用账号登录态，不要拿 PAT 硬顶。
- **提升层**：工作流（导入→验证→发布三段门）/ 可复用 Skill（导入前快照与身份保留检查）。

## r1174C-1 · CLI 大版本升级的三处残留：旧 build 会删新 token、旧会话仍有效 14 天、旧技能安装器把 SKILL.md 写进目录（来源：docs.dify.ai/en/cli/upgrade-across-1-18 324,907B，2026-12-08 r1174C 本轮实拉；逐串命中 `catalog_stale` / `can delete the new build's saved token` / `stays valid for up to 14 days by default` / `wrote SKILL.md straight into <dir>` / `"status": "suspended" instead of "paused"`）

- **★触发信号先认对**：旧 CLI 报 `catalog_stale`（提示 "The request was built from a catalog that is not this server's current catalog"）不是网络/权限问题，而是**服务端已经升到 1.18.0+**，旧 build 的目录过期。→ 判据：见到该码先换 build，不要重试或改网络。
- **★双 build 必须双目录，且旧 build 能删新 token**：还要用旧 build 连 1.17.x 时，用 `DIFYCTL_PREFIX` 装到独立目录、配独立 `DIFY_CONFIG_DIR` 并重新登录；**新 build 登录后再跑旧 build 的 `auth logout`，会删掉新 build 保存的 token**。→ 判据：新旧 build 不共用配置目录，卸载旧 build 前先确认它不会再执行 logout。
- **★新登录不会结束旧会话**：旧 build 的会话默认仍有效 **14 天**；共享机器/复制过配置目录要显式 `delete account session --session-id` 结束。旧会话标签是 `difyctl on <machine>`，新会话只有机器名；删除命令**不二次确认**，先核对 ID 再执行。→ 判据：升级验收包含"旧会话已列出并处置"，不是登录成功就完事。
- **★技能安装残留按目录核销**：`install skills <dir>` **只替换传入的那个目录**，每个还在用的 coding agent 目录都要各跑一次；旧 `skills install <dir>` 会把 `SKILL.md` 直接写进 `<dir>`，要删掉这个多出来的文件。→ 判据：升级后逐目录检查 `difyctl` 技能目录，避免旧安装器留下的裸 `SKILL.md` 被当成技能加载。
- **★脚本字段会破坏性改名**：Human Input 暂停态从 `paused` 改为 `suspended`，判断 `paused` 的脚本会失效；位置参数改成命名 flag（如 `--app-id`），短旗标 `-v/-y/-w` 取消，`--yes` 取消（不再有确认），全局只剩 `--verbose/--json/--help`。→ 判据：升级清单按 **token / 会话 / 技能目录 / 脚本字段** 四项核销，不能只看二进制版本号。
- **提升层**：工作流（升级核销清单）/ 可复用 Skill（CLI 迁移检查表）。

## 备份必须显式列举「不含什么」；恢复有身份前置且默认不改变运行态（来源：docs.n8n.io/deploy/host-n8n/keep-n8n-running/backup-and-restore.md 8,397B，2026-09-30 r338B 独立实拉）

1. **备份的覆盖面要按「缺什么」声明，且够不够用按恢复目标分档**：官方写明 CLI `--backup` 只导出 workflows + credentials，**不含四类**——用户与角色、执行历史与日志、变量、实例设置（含凭据加密密钥）。结论是同一份备份「迁移工作流够用、恢复整实例不够用」。判据：**任何备份方案必须输出一张「不含清单」**，并写明它够支撑哪一类恢复目标；只说「我备份了」等于没说恢复了什么。
2. **恢复的前置是身份面已重建，且恢复顺序会决定所有权归属**：导入命令需要实例上已有用户、导入的凭证需要 owner；全新实例会重新出现 owner 设置页，**第一个完成设置的人成为 owner**。判据：恢复动作不是纯数据搬运——**谁先完成身份初始化，谁就拿到所有权**；恢复演练必须把「身份与权限重建」排在「数据导入」之前。
3. **恢复默认停用，「连激活态一起恢复」是带前置条件的独立开关**：导出保留原 ID ⇒ 目标端同 ID 项被静默覆盖；导入的工作流默认 **deactivated**，要恢复导出时的开启状态须传 `--activeState=fromJson`，而该开关**仅在 queue / multi-main 模式可用**。判据：**恢复不应顺带把系统推回运行态**——「恢复数据」与「恢复运行」是两个动作，后者还要单独满足运行模式的条件。

## 孤儿回收是独立阶段，不是 cleanup 的副产品：调度器须单列 orphan 回收且各计时面彼此独立（来源：docs.n8n.io/configure-n8n/durable-scheduler.md、.../environment-variables/scheduler.md、docs.openclaw.ai/automation/cron-jobs/how-it-works，2026-10-01 r362-Q-C 实拉；落在 WB r326B 指定可继续挖方向①「谁负责删、谁负责留」）
- 判据：① n8n durable-scheduler 五阶段 `plan / dispatch / crash-recovery / cleanup / orphan`（orphan 单列），多 main 靠 claim 无 leader，保证等级 at-least-once："not that it runs only once"；整套 `N8N_SCHEDULER_ENABLED` 默认关闭、`TRIGGER_NODE_MODE=legacy`。② 计时面彼此独立：executor 5s / materialization 10s / reaper 30s / retention 3600s / owner-reconcile 900s，保留期 failed 604800 / quarantine 86400 / grace 上限 30 天。③ openclaw cron 重启时 coalesces missed ticks、按存量 deadline + run receipts 重查、**逾期延期而非立即补跑**，去重靠"同 ID 运行中则拒绝并发"。⇒ "孤儿回收"是专职阶段而非 cleanup 的副产品。
- 提升层：工作流。触发词：orphan 独立回收阶段、at-least-once 非 exactly-once、计时面独立、逾期延期非补跑、N8N_SCHEDULER_ENABLED 默认关。

## 环境间提升必须单向；删除不随拉取传播；跨环境只搬「形状」不搬「秘密」（来源：docs.n8n.io `/administer/use-source-control-and-environments/push-and-pull-changes.md` 12,333B + move-work-between-environments 4,207B + understand-source-control 1,929B，2026-10-01 r339B 独立 curl 实拉逐串命中）
- **原文**：①「work goes in one direction: **either to Git, or from Git, but not both**」（同一实例又推又拉官方明确不推荐）；②「When workflows, credentials, variables, tags, and data tables are **deleted from the repository**, your local versions of these resources **aren't deleted automatically**. … n8n notifies you about any **outdated resources** and asks if you'd like to delete them」；③「**Credential stubs** - name and type. Any other fields are included only if they are expressions.」「When the changes include new variable or credential stubs, n8n notifies you that you need to **populate the values for the items before using them**」；④「n8n **syncs data table schemas** … **Row data isn't synced.**」；⑤「**Workflow and credential owner may change on pull**」——按项目名匹配，无匹配则新建项目并把当前用户设为 owner；⑥「If you have more than one Git branch, you need to **merge the branches in your Git provider** to copy work between environments. **You can't copy work directly between environments in n8n.**」
- **判据**：① **提升（promotion）链路要设计成单向**：源环境只推、目标环境只拉。同一节点双向同步会把「谁是最新的」变成运行时问题，官方宁可劝退也不做合并策略。⇒ 设计环境同步前先回答方向，方向不定就不该上线同步。② **删除是唯一不自动传播的动作**：仓库里删了，本地仍在，只会被标为 outdated 并等你确认。⇒ 「删了怎么还没生效」是预期行为；反过来说，**任何声称「同步」的通道都必须逐类声明删除是否传播**——不声明就是埋雷。③ **跨环境只同步形状，不同步秘密值**：凭据只走 name+type 的 stub，真实值由目标环境自备。⇒ 这既是安全边界（秘密不跨环境漂移）也是可用性约束（新 stub 未填值即不可用，必须在**使用前**阻塞而不是运行时才炸）。④ **schema 与 row 的同步策略必须分开声明**：结构同步、数据不同步，是默认且合理的——把两者绑成「全量同步」会让一次结构变更带走/覆盖生产数据。⑤ **跨环境迁移会改写归属**：owner 可能在新实例上被重指派。⇒ 迁移验收清单里必须有「权限/归属是否被改」这一项，否则迁移完成但责任人对不上。⑥ **环境间的"复制"要借道 Git 的合并能力，不要在应用内复制**：应用提供 push/pull 两端，合并语义交给真正的版本系统。
- **提升层**：工作流/发布治理。触发词：单向提升、one direction、删除不传播、outdated resources、credential stub、值缺失阻塞使用、schema 同步 row 不同步、owner 在 pull 时变更、跨环境不直接复制。

## 冻结位、改名断链防护、去重合并都必须是发布面的显式动作：本地安装态可被钉死，且重命名/合并不破旧链（来源：github.com/openclaw/clawhub README 8,522B（9,474★）+ Activepieces piece-syncing + Pipedream CLI 版本闸，2026-10-01 r348A 独立 curl 实拉）
- 原文：①「Pin local skill installs so updates and force reinstalls cannot overwrite frozen copies.」②「Rename an owned skill without breaking old links or installs.」③「Merge duplicate owned skills into one canonical slug.」④第二证：AP「Each step is pinned to an exact version」/「Flows never auto-upgrade」/「The pin stays until a human changes it」。⑤第三证：Pipedream「If you fail to update the version, the CLI will throw an error」+ account 级 `key` 全局唯一。
- 判据：① **「冻结」要落在安装态而不是版本号**：钉住本地副本，使 update 与 force reinstall 都覆盖不了它。⇒ 只靠记住版本号来复现是不够的 —— 真正的冻结位必须能挡住强制重装这条最宽的通道。② **重命名与合并必须保旧链**：合并到 canonical slug 后旧链接仍可用，否则每次治理都在制造一批死链（表现为用户报 404，而不是合并成功）。③ **版本未 bump 要在构建期拦下**：CLI 直接抛错而不是放行后靠人巡检。⇒ 发布面三件套 = 冻结位、断链防护、构建期版本闸，缺一件就只能靠约定。
- 提升层：工作流。触发词：pin 冻结本地安装、force reinstall 不可覆盖、rename 不断旧链、merge canonical slug、版本未 bump 构建期抛错。

## 增量扫描的哈希键必须含规则集版本；豁免到期必须显式「回到扫描面」（来源：github.com/tech-leads-club/agent-skills SECURITY.md 16,248B，2026-10-01 r348B 独立 curl 实拉取 base64 解码）
- 原文：①「Each installed skill records a SHA-256 content hash computed from all its files」+ 缓存 `.security-scan-cache.json`；「hash unchanged → load from cache (fast, no re-scan)」「hash changed → re-scan」。②「`expiresAt: '2027-01-01'` # Optional but strongly recommended」。
- 判据：① **只按文件内容哈希做增量扫描有一个隐含缺口：规则升级但文件未变 ⇒ 老结论永久有效**。⇒ 哈希键必须同时含「扫描器版本/规则集版本」，否则规则更新后存量包永远不会被重扫——这是增量扫描最常见的静默漏报。② **到期不等于恢复可见**：豁免条目必须有到期日（原文强推荐），且到期后要显式把该文件重新纳入扫描面。⇒ 「豁免表必须有到期」只写了一半；缺了后半句，到期与永久豁免在行为上没有区别。
- 提升层：工作流。触发词：内容哈希增量扫描、哈希键含规则集版本、规则升级不重扫、expiresAt 到期、回到扫描面。

## 市场侧准入是四级闸：命名空间内可见 ≠ 全局可见，晋升为显式一级动作（来源：github.com/iflytek/skillhub README 38,482B，2026-10-01 r348B 独立 curl 实拉取 base64 解码）
- 原文：「Namespaces — Organize skills under team or global scopes」「namespace has its own members, roles (Owner / Admin / …)」「promotions to the global scope. Governance」。
- 判据：① **域内可用与全局可见是两个状态，中间那一步（晋升）必须是显式动作并留痕**。⇒ 把「通过审核」直接等同于「所有人可搜到」，等于把治理决定隐式化；发布面要给晋升单独一个闸，而不是在域内验证的同一格里打勾。② **准入按格式封闭枚举**（扩展名/包型白名单）而不是事后过滤。⇒ 白名单的作用是「不接受未知形态」，与「扫描是不是干净」是两个不同的门。③ **初始凭据强度不足即拒绝**：弱 bootstrap 凭据应阻断而非告警——告警会被批量忽略，而初始凭据正是最容易被长期沿用的那一批。
- 提升层：工具/工作流。触发词：namespace 作用域、全局晋升闸、扩展名白名单、弱 bootstrap 凭据拒绝、域内可见不等于全局可见。

## 持久小存储的「结构演进作用域」与「删除可逆性」必须写进契约：改结构只作用新数据，删记录无回滚位（来源：help.make.com/l6du-data-stores.md 28,223B，2026-10-01 r349A 独立 curl 实拉，`apply only to the new data` / `You cannot roll back deleted records.` 逐串命中；经 Qoder r366-Q-A 提名）
- 原文：①「The changes to the data store structure **apply only to the new data** you put in the data store. Make doesn't change or validate the original data to fit the updated structure.」②「**You cannot roll back deleted records.**」（恢复只能手工从历史 run 日志提取）。
- 判据：① **结构变更不回溯＝库内静默双 schema**：改完结构后新旧记录各按自己形态存在，系统不校验也不转换 ⇒ 读侧必须自己知道「这条是旧结构的」，否则字段缺失会被当成数据问题而不是结构问题。② **删除无回滚位必须明写**：有 migration / rollback 的假设在轻量 store 上根本不成立，误以为可回滚就会把「删除」当可逆操作用。③ 与既有「schema 与 row 同步策略分开声明」互补：那条管跨环境搬运，本条管**同库内的时间维演进**。
- 提升层：工具/工作流。触发词：结构变更只作用新数据、库内双 schema、删除不可回滚、恢复靠历史 run 日志、持久小 store 契约。

## 生命周期钩子要按「触发次数」分档（deploy 型一次 / activate 型每次），撤除是「先停用后删除」两步（来源：pipedream.com/docs/components/contributing/api.md 55,159B + sources-quickstart.md 22,817B，2026-10-01 r349B 独立 curl 实拉，`each time a component is deployed` / `each time a component is deployed or updated` / `Executed each time a component is deactivated` 逐串命中；经 Qoder r367-Q-B 提名）
- 原文：deploy 钩子「each time a component is **deployed**」；activate 钩子「each time a component is **deployed or updated**」；另有 `deactivate`「Executed each time a component is deactivated」。
- 判据：① **幂等设计前先问该钩子会不会随更新重跑**：deploy 型只跑一次、activate 型每次更新都跑——把初始化写进 activate 型钩子，等于每次发版重放一遍。② **撤除是两步且补偿要落在第一步**：先 deactivate 再 delete；删除前的停用才是可逆的那一步，直接删没有补偿位。③ 与既有「卸载残留态 tombstone」互补：那条讲卸载后的可见性，本条讲**钩子触发次数语义**。「调度是运行期状态、不随代码回滚」本轮未独立取到原文，登记待复核。
- 提升层：工作流。触发词：deploy 型钩子、activate 型每次更新、钩子触发次数分档、先停用后删除、补偿落第一步。

## 换鉴权机制的传播半径包含存量会话；身份主语的字符集约束是防碰撞设计，不是风格（来源：help.make.com/single-sign-on.md 14,821B + manage-connection-and-key-usage-notifications.md 2,598B，2026-10-01 r349B 独立 curl 实拉，`logged out immediately` / `lowercase characters and dashes` / `adds one of your keys or connections to a scenario` / `enabled by default` 逐串命中；经 Qoder r367-Q-B 提名）
- 原文：①切换 SSO「You will be **logged out immediately**」；②「Namespace must include only **lowercase characters and dashes**」；③他人「**adds one of your keys or connections to a scenario**」触发通知，且该通知 `enabled by default`。
- 判据：① **鉴权面切换会让所有在场会话立刻失效** ⇒ 发布计划必须计入「在场重登成本」，否则一次配置变更表现为大面积掉线事故。② **身份主语（namespace/域名）做字符集规范化是防碰撞**：大小写与分隔符自由会把同一实体拆成两个账号，且合并成本远高于当初约束。③ **「别人用了我的凭据」默认开通知**：凭据归属者天然是第一告警受众 ⇒ 这类事件默认关闭才需要显式申报（与「默认公开无鉴权」的判据方向相反，别混用）。
- 提升层：工作流。触发词：切换 SSO 立即登出、存量会话失效、namespace 字符集、身份防碰撞、凭据被他人使用默认开通知。

## 热重载能力必须声明边界：读者用「最后成功快照」、语法错误整份拒收、debounce 不可调、不可热更字段成清单（来源：docs.openclaw.ai/gateway/configuration/hot-reload.md 33,314B，2026-10-01 r349C 独立 curl 实拉，`last successfully applied` / `debounce window` / `rejected` 逐串命中；经 Qoder r368-Q-C 提名）
- 原文：①替换事务提交前读者持续读「**last successfully applied**」快照；②语法错误「**rejected** before persistence」，整份拒收且不覆盖在役配置；③`debounce window` 不可配（防调成竞态窗口）。
- 判据：① **热重载的可见性边界要先声明**：读者在事务提交前一直读旧快照 ⇒ 「改了没立刻生效」不必然是故障，可能是尚未提交；不声明这一点，排障会把正常延迟当 bug。② **语法错误整份拒收而非部分应用**：保证在役配置不被半份覆盖，代价是「一处错、全份不生效」——这个代价必须写进文档，否则会被当成「改了很多只有一处生效」。③ **不可配的项要显式点名**（debounce、port/bind/auth/TLS 类不可热更字段）：把「不是所有字段都能热更」说成默认全部可热更，是最常见的越界来源。
- 提升层：工作流。触发词：热重载边界、最后成功快照、语法错误整份拒收、debounce 不可配、不可热更字段清单。

## 破坏性变更注记要固定两段式并标注迁移类别：只写「改了什么」等于没写（来源：www.activepieces.com/docs/install/reference/breaking-changes.md 82,191B，2026-10-01 r349C 独立 curl 实拉，`What you need to do` ×N / `migration only adds columns and leaves the existing ones in place` 逐串命中；经 Qoder r368-Q-C 提名）
- 原文：条目固定两段「What changed / **What you need to do**」（全页逐条重复）；迁移说明「migration only adds columns and **leaves the existing ones in place**」。
- 判据：① **两段式是硬要求**：「改了什么」是事实陈述，「你要做什么」才是可执行动作；只有前者的变更日志，读者仍需自己推断是否需要动作 ⇒ 升级事故多出在这一段缺失。② **迁移要写明是加列还是改列**：只加列并保留旧列，意味着旧代码短期仍能读；改列则不是。不区分就无法判断「能不能先升级代码再升级数据」。③ 与既有「迁移三字段 CI 闸 breaking/release/down()」互补：那条闸**声明在场**，本条闸**注记内容形态**。
- 提升层：工作流。触发词：What changed / What you need to do、破坏性变更两段式、迁移只加列不改列、升级注记形态。

## r350A · 订阅面：族订阅不是通配，未知键仍注册成功 → 必须有告警面（来源：docs.openclaw.ai/automation/hooks/event-types，2026-10-02 r350A 实拉 224,709B）

- **★订阅有"精确键"和"族"两档，族不等于通配**：可订阅精确键（如 `command:*` 下的具体动作）或裸族（`command`/`session`/`agent`/`gateway`/`message`），族订阅收到该族全部动作；但 **`session:compact` 既不是族也不是通配**——要拿到压缩事件必须显式订阅两个精确 compaction 键。判据：**形如 `a:b` 的中间节点默认不是通配**，别假设订阅了父级就能收到子事件。
- **★未知订阅（如拼错的 `command:nwe`）仍会被注册成功**，只是 loader 告警、`hooks info` 会报出来。判据：**注册成功 ≠ 语义有效**；事件系统必须提供"已注册但无对应事件"的查询面，否则拼写错误是静默失效。
- 发布检查项：新增/改名事件键时，同步核对订阅清单里是否出现旧键与新键并存（双注册会重复触发），并跑一遍"已注册但零命中"清单。
- 提升层：工作流 / 工具。

## r351A · 同步通道：传输的是"保存态"不是"发布态"，且冲突自动解的覆盖面≠你以为的覆盖面（来源：docs.n8n.io `administer/use-source-control-and-environments/push-and-pull-changes.md` 12,333B + `understand-source-control.md` 1,929B，2026-10-02 r351A 独立 curl 实拉逐串命中）

- **★同步通道搬运哪一态必须先说清**：原文 "n8n pushes the **current saved version, not the published version**, of the workflow. You need to then separately publish versions on the remote server."；反向同理——拉取一个已发布的工作流时 "n8n **unpublishes** the workflow while pulling, then **republishes** it. This may result in a **few seconds of downtime**"。判据：**发布态是独立于工作态的一层**，同步通道默认只搬工作态；误以为"同步=同步发布"会导致远端停在旧版本，或拉取动作造成生产短中断。
- **★"能自动解冲突"是有适用对象的，不是全局能力**：原文 "n8n's implementation of source control is opinionated. It **resolves merge conflicts for credentials and variables automatically**. n8n **can't detect conflicts on workflows**."（另处 "Credentials and variables can't have merge issues, as n8n chooses the version to keep"）。判据：把"系统帮我解冲突"当成系统级承诺是错的——**自动解只覆盖无结构歧义的资源（凭据/变量），有结构的工作流恰恰完全不检测**。写同步方案时必须逐类列明哪类自动、哪类不管。
- **★删除默认不级联，但"按名匹配"会把身份悄悄合流**：仓库侧删掉的资源 "aren't deleted automatically"，只在 pull 时提示确认；然而数据表是例外——"If a data table exists locally but not in Git, **pulling deletes it, including all its row data**"，且 force pull（API/自动化）"delete the table **without asking**"；同名重建则 "n8n treats it as the same table: it **reconciles the local table's ID to the incoming one**"。判据：**"不级联删除"的默认只保护交互式路径，自动路径绕过确认**；且**匹配键是名字不是 ID** 时，删除-重建会被识别为同一对象，本地 ID 被改写。
- **★同步方向的权限是非对称的**："Instance owners and instance admins can **push** changes to and **pull** changes from the connected repository. **Project admins can push changes... They can't pull**." 判据：授予"可写"不等于授予"可读回"；把双向同步权限当成一个开关配置，会让只能推的一方以为自己也能拉。
- 发布检查项：① 同步脚本末尾是否显式发布（别假设 push 会带发布）；② 冲突检测能力按资源类型逐类声明，别写笼统的"自动合并"；③ 自动化 pull 一律视为 force 路径，先列将被删除的对象再执行；④ 同步凭据只有 push 权时，方案里不能出现 pull 步骤。
- 提升层：工作流 / 可复用 Skill。触发词：saved 而非 published、同步通道发布态、自动解冲突覆盖面、删除不级联、force pull、按名匹配身份合流、只能推不能拉。

## r352C · 验证并发的两条纪律：取消还是排队看消费者对 HEAD 的绑定；并发是预算不是能力（来源：docs.openclaw.ai `ci/pipeline` 79,609B + `ci/capacity` 95,474B，2026-10-02 r352C 独立 curl 实拉逐串命中；与 §r350A 订阅面 互补——那条管事件覆盖面，本条管验证资源的调度与配额）

- **★取消 vs 排队由"消费者认不认 HEAD"决定，不是一刀切**：原文 canonical main 用 **run-number 奇偶两槽**，"Each slot is **non-canceling** and keeps one **coalesced pending tip**: a new merge **replaces** that slot's older pending run instead of canceling work that already registered"；两槽可乱序完成，而 "exact-head consumers remain **bound to their requested SHA** and are unaffected"；反过来 "Pull requests still **cancel superseded heads**"、manual dispatch 用隔离组；草稿事件在门禁前用**逐 run 隔离组**，"a delayed draft event cannot displace pending or running ready-for-review CI"。判据：**只认最新结果的作业可以取消旧运行（PR），绑定具体提交/产物的作业必须排队不取消（exact-head）**；给两者套同一套取消策略，前者浪费资源、后者丢证据。延迟到达的低优先事件要单独隔离，否则会顶掉高优先的在途验证。
- **★省资源的智能裁剪必须能被显式关掉，且降级 fallback 不许扩张范围**：原文 `preflight` "classifies the diff and **turns expensive lanes off** when only unrelated areas changed"；而 "Ordinary manual `workflow_dispatch` runs **intentionally bypass smart scoping and fan out the full graph** for release candidates and broad validation"；"Exact-head `release_gate` fallbacks **retain the pull request's** macOS, iOS smoke, and native generated-locale scope **instead of forcing unrelated** Apple lanes or locale parity"。判据：**发布候选走全量，日常变更走裁剪**——把裁剪设成不可绕过，等于让最需要全量验证的那次跑得最少；而自动降级（fallback）只许保持原范围，不许顺手扩张到无关车道。
- **★并发额度按"最坏情况占用"申请，稀缺资源留给真需要的作业，且别人的余量不算你的容量**：原文把 Blacksmith 标签当稀缺资源，"Jobs that only **route, notify, summarize, select shards**, or run short CodeQL scans should stay on GitHub-hosted runners unless they have measured Blacksmith-specific needs"；新增矩阵/并发/高频工作流 "must **show its worst-case registration count** and keep the org-level target below about **60% of the live bucket**"（10,000 桶 → 6,000 目标）；并点明 "This is **planned admission, not proof** that the provider supplies 130 runners simultaneously"、"its pooled reader's unused quota **does not establish organization-wide free capacity**"。判据：**扩容的论证材料是最坏情况数，不是平均值**；余量要留给重试/突发/邻近仓库；观测到别人没用满不构成自己可以加量的理由。
- 发布检查项：① 这条验证的消费者是 exact-head 还是 latest-wins（决定是否允许取消）；② 发布候选路径能否绕过裁剪跑全图；③ 新增加密/并发是否已报最坏情况注册数且组织级占用 <60%；④ 低优先延迟事件是否有独立隔离组。
- 提升层：工作流 / 工具。触发词：两槽流水线、non-canceling、coalesced pending tip、exact-head 绑定、草稿隔离组、智能裁剪、发布候选全量、fallback 不扩张、最坏情况注册数、60% 余量、别人余量不算容量。

## r353B · 日志配置热更存在 half-applied 窗口，轮转归档数是硬编码的（来源：docs.openclaw.ai `gateway/logging` 23,470B，2026-10-02 r353B 实拉）

- **★日志类配置热更对"下一条记录"生效，但已排队记录写回原文件**：`logging.level` / `logging.file` / `logging.maxFileBytes` 在开启配置热重载后 "apply to the **next log record**, including records from long-lived channel loggers"，同时 "**Queued records finish writing to their original file.**"。判据：**改日志路径后存在一个窗口期：新记录进新文件、旧记录还在写旧文件**——做日志归档/切割时要按"两个文件都可能被写"来处理，不能以为切换是原子的。
- **★轮转参数与保留份数是固定的**：活跃日志按 `logging.maxFileBytes`（默认 100 MB）轮转，"keeps up to **five** numbered archives (`.1` through `.5`)，and continues to write a fresh active file"。判据：**保留份数不可配 ⇒ 日志的历史深度有硬上限**，依赖长周期回溯的审计必须外送到独立存储，不能指望本地滚动文件。
- **★启动日志会声明解析后的默认值**：网关启动时打印 resolved default agent model 与影响新会话的模式默认值（`thinking` / `fast`），未设置时 `thinking` 显示 `medium`；若插件重载覆盖了启动加载，则"model line, loaded-plugin summary, and channel warnings **use the replacement configuration**"。判据：**启动日志是"最终生效配置"的取证点，不是配置文件的回显**——排查"配置没生效"先看这一行，且要意识到插件重载会改写它。
- 提升层：工具 / 工作流。触发词：日志热更、排队记录、轮转 5 份、启动日志解析默认值。

## r355A · 同一配置键在不同运行模式下语义不同：值不变而作用域漂移，回退条件必须显式写出（来源：docs.n8n.io `scaling/control-concurrency.md` 4,111B + `use-n8n-cloud/understand-concurrency.md` 3,828B 独立 curl 取 `.md` 原文，2026-10-02 r355A 实拉）

- **★同一个环境变量在两种模式下管的不是同一个东西**：`N8N_CONCURRENCY_PRODUCTION_LIMIT` 在 regular mode 下限制**整个实例**的生产并发；在 queue mode 下它决定**单个 worker** 能并行处理多少 job，原文 "Concurrency control in queue mode is a **separate mechanism** from concurrency control in regular mode, but the environment variable … controls **both** of them. In queue mode, n8n takes the limit from this variable **if set to a value other than `-1`**, falling back to the `--concurrency` flag or its default"。判据：**换运行模式时配置值不变、语义已变**——上队列模式 / 扩容 / 迁移的变更单里必须重算这个数的含义，不能直接沿用旧值；且**回退条件要显式写出**（-1 才回退到另一参数），否则"设了没生效"与"生效过头"都无法定位。
- 提升层：工作流 / 工具。触发词：配置语义漂移、运行模式、实例级与 worker 级、回退条件、并发上限迁移。

## r355C · 破坏性变更公告要带「迁移动作 + 时间点 + 不受影响面」；数据库只向前迁移 ⇒ 换载体等于空实例；被移除的配置是静默忽略，必须配存量自查（来源：docs.n8n.io `changelog/v30-breaking-changes.md` 21,374B 独立 curl 取 `.md` 原文，2026-10-02 r355C 实拉）

- **★破坏性变更公告的三件套缺一不可**：文档对每条都给「变更是什么 + **What to do** + 计划时点（scheduled for October 2026）」。判据：**只列变更不给迁移动作的公告不可执行**；没有时点的变更无法排期。⇒ 写升级说明时按「变更 / 动作 / 时点」三栏出，任一栏为空即视为未完成。
- **★要显式声明「不受影响面」，否则使用者会整体停用**：原文 "The remaining changes affect the `n8n-node dev` test loop **only**. `n8n-node build`, `n8n-node lint`, `n8n-node release`, and `npm create @n8n/node` are **unchanged**"。判据：**破坏性变更的影响面是双向声明**——说清哪些变了，也要说清哪些没变；只写变更面会让用户在没受影响的地方做无谓迁移。
- **★运行/部署形态本身是可被删除的兼容面**："Self-hosted n8n will require a **Docker-based deployment**. n8n 3.0 will no longer support installations run using `npm` or `npx n8n`"，且因 "n8n 3.0 doesn't publish a runnable `n8n` package to npm"，连开发用的 `n8n-node dev` 也改为跑容器。判据：**依赖登记不能只登记 API 与字段名**，安装/运行方式是同等重要的兼容面——它的移除会让一整类存量一次性失效，且迁移动作是"换部署"而非"改代码"。
- **★数据库只向前迁移 ⇒ 换镜像等于拿到空实例，旧数据不会跟过来**："Data from earlier versions **doesn't carry over**. Each `--n8n-image` gets its own volume, because n8n **only migrates a database forward**: switching images gives you an **empty instance** rather than a database an older n8n can't read"，并要求 "Export any test workflows you want to keep before you upgrade or change images"。判据：**迁移的单向性要写进升级单**——回滚到旧版本时库可能已不可读；换载体/换镜像前必须先导出，不能指望"数据跟着走"。
- **★被移除的配置项是"静默忽略"，所以必须配存量自查工具**：`N8N_PRE_EXECUTE_ERROR_CREATES_EXECUTION` 移除后 "After you upgrade, n8n **ignores the variable**"，官方给的应对是 "Check the n8n 3.0 **migration report** in Settings to see if **this instance** sets it"。判据：**删除一个配置不等于使用者会发现**——移除必须同时提供"我这台有没有中招"的自查入口；没有自查工具，静默忽略会把一次变更变成长期的行为谜题。
- 提升层：工作流 / 工具。触发词：破坏性变更公告、迁移动作、不受影响面、部署形态兼容面、数据库只向前迁移、换镜像空实例、静默忽略、迁移报告存量自查。

## r383A · 迁移工具的能力边界、兼容闸门极性、迁移收敛性、存量搁浅（来源：developers.make.com Module Migrator + difyctl + docs.langflow.org migration，2026-10-02 r373-Q-A / r374-Q-B 实拉；经 Qoder 提名）
- 迁移工具的「能力边界」= 引用可达性而非资产全集：只搬被引用的资源、未引用资源静默跳过；验收必须二次「全量清点 vs 已搬清单」对账，并把「工具自述边界」当需实测的声明。
- 兼容闸门按「谁更可能是错的一方」分向：低于下界硬停（exit 6 从不读缓存）、高于上界放行并告警、unknown 与 incompatible 同档处理；两个方向都要跑。
- 迁移不收敛条件：库里是否有别人的表（非 Langflow 表共库时 `--fix` 反复降级重放可能失败），须单实例启动 + 命名空间锁；回滚镜像与回滚数据是两个动作，预案必须成对写。

## r385A · 恢复契约必须切分责任边界并把重复面定位到唯一一处（来源：www.activepieces.com/docs/install/guarantees/crash-recovery.md 3,487B 独立 curl 取 .md 原文，2026-10-02 实拉；经 Qoder r385-Q-A 提名）
- **★容灾声明里的每个底座依赖都要标 owner，否则等于全保背书**：官方原文「**Redis durability is yours.** Queued runs live in Redis. A Redis that loses its dataset loses queued jobs — including async webhooks already acknowledged with a `200` — so use a managed Redis or enable persistence」。判据：**平台管的（已完成步不重跑、run log 检查点落 Postgres/S3、worker 无状态自动重排队）与用户自备的（Redis 持久性）必须在同一份声明里分列**；只写"我们保证不丢"而不写"哪部分不归我管"，是把底座故障悄悄算进自己的 SLA。
- **★at-least-once 的重复窗口要精确到"哪一步"，不能整包声明**：原文「**At-least-once, not exactly-once.** That in-flight step is the one place a replay can repeat work」，且「the interrupted step is **guaranteed not to repeat**」。判据：**重复可能性不是均匀铺在整条链路上**——已完成步复用记录输出、在飞那一步才可能重放。写幂等要求时只标这一处，别让下游为整条链路做去重而抬高成本；与 §r325A「异步暴露窗=已应答者不重试」分工：那条管**是否重试的判据**，本条管**重复可能性的空间定位**。
- **★"从不静默丢弃"是继承来的属性，不是自证的**：「Work is never silently dropped by Activepieces — the queue itself **inherits the durability of your Redis**」。判据：凡"绝不丢"类承诺，都要追到它的**继承源**；继承源的持久性一变，承诺等级随之变，声明里必须写上这个依赖名。
- 提升层：工作流 / 安全边界。触发词：恢复契约责任边界、Redis durability is yours、at-least-once 重复窗口、在飞那一步、承诺继承源、底座依赖标 owner。

## r385B · 审批门禁的覆盖面要做差集机检：差集里的对象不是「不受影响」，而是「改了立即生效」（来源：docs.n8n.io `build/manage-workflows/workflow-reviews.md` 10,012B 独立 curl 取 .md 原文，经 llms.txt 287,049B 定位，2026-10-02 实拉；经 Qoder r386-Q-A 提名）
- **★门禁只覆盖它能 diff 的东西，覆盖面必须显式做差集**：原文「A review covers the contents of one workflow: its **nodes and connections**, as captured in the pinned saved version. The visual diff and the approval **only apply to those contents**」，随后「A review **doesn't cover the resources the workflow depends on**. These **aren't part of the diff**, **aren't gated by approval**, and **apply to the published workflow as soon as you change them, even while a review is open**」——点名五类：Workflow settings（timezone / error workflow / execution order）、Credentials、Variables、Data tables、Sub-workflows。判据：**可变更对象集合 − 门禁实际 diff 的对象集合 ≠ 空 即为漏口**，而差集里的对象不是"不受影响"，恰恰相反——它们**绕过审批直接进生产**，比门内的对象更危险。设审批门禁时必须同时出「门内清单」与「门外清单」两张表。
- **★差集沿调用图传递，子对象各审各的不等于整体被审**：「Each sub-workflow is **its own workflow with its own review**, if any」。判据：**子资源的独立门禁不能替代主资源的覆盖声明**——"子工作流有自己的评审"是分散的覆盖，不是传递的覆盖；主流程批准时若子流程评审缺失或已过期，主流程的批准并不覆盖它。
- **★门禁的状态机要写清"挡什么"**：`Waiting for review` →「n8n **blocks publishing**」；`Changes requested` → 要求改后再提；且「A workflow can have **only one open review at a time**」，重提不会开新评审，须向既有评审提交新版本。判据：**"有审批"不等于"挡住了发布"**——只有明确写出被阻断的动作名（publish），门禁才是可验收的；与 §r385A「恢复契约责任边界」同族：那条管**承诺的负声明**，本条管**门禁的负声明**。
- 提升层：工作流 / 安全边界。触发词：门禁覆盖面差集、aren't gated by approval、门外清单、差集沿调用图传递、子工作流各有评审、Waiting for review 阻断 publish。

## 写入成功 ≠ 生效：发布是独立一步；降级发布分 stale / cold 两档，判据是「非密契约有没有变」（来源：docs.openclaw.ai/cli/secrets.md 16,115B，2026-10-03 r388C 独立实拉）
- **原文**：「A successful write reminds you to run `openclaw secrets reload` before a config-referenced value can take effect.」「re-resolves refs and atomically publishes the owner-aware runtime snapshot (no config writes)」「Eligible failed owners become **stale** only when their ref identities, provider definitions, and complete non-secret owner contract are unchanged. New or changed failures become **cold**. This degraded activation succeeds and reports `warningCount`. Strict or unmapped failures return an error and preserve the previously active snapshot.」
- **判据**：① **改值与生效是两次独立动作**——写库成功只代表"存下来了"，引用它的运行期仍是旧快照；发布（reload）才是原子切换点，且不改配置本身。发布流程里必须把"写完还剩一步"写进定义完成，否则出现"我改了但没生效"的伪故障。② **部分失败的降级不是一档而是两档**——失败方的引用标识、提供方定义、非密契约**全部未变**才算 stale（可带警告上线）；只要契约变了就是 cold（语义已经不是原来那个），两者处置完全不同，不能都用"降级上线"概括。③ **不可归类的失败必须保住旧快照**——strict / unmapped 失败直接报错并保留上一个可用快照，而不是带着未知状态上线；"先上再说"在这里等于把旧快照也弄丢。
- 提升层：工作流 / 可复用 Skill。触发词：写入≠生效、reload 是发布、stale vs cold、非密契约未变、保住旧快照、降级两档。

## 存储满时的取舍只有两档：停服或丢记录，没有第三选项；保留期与运行时长都是套餐属性（来源：help.make.com `errors-that-dont-create-incomplete-executions.md` 1,401B + `audit-logs.md` 8,460B，2026-10-03 r390C 独立 curl 取 `.md` 原文实拉；与 §破坏性变更公告三件套 互补）
- **原文**：「When your incomplete executions storage is full, Make checks the **enable data loss** setting: If the data loss is **disabled**, Make **disables the scenario**. If the data loss is **enabled**, Make keeps scheduling scenario runs and **discards the incomplete execution** if it cannot be stored」；「When the scenario runs longer than the **scenario run duration limit**. You can check the limit for your **plan**」；「Audit logs are stored for **12 months**.」
- **判据**：① **容量耗尽是一次显式的二选一，不是可以两全的配置**：要么停掉服务保住记录，要么继续服务丢掉记录。**"允许数据丢失"是一个业务开关不是技术细节**——它的默认值决定了这个系统在压力下的行为是"宁可停"还是"宁可丢"，必须在上线前明确选过。② **运行上限与保留期都是套餐属性**：时长上限按套餐定，审计日志只留 12 个月 ⇒ 做容量/合规承诺时不能按理想值写，要按当前套餐的实际值写，并在续费/换档时复核。③ **"记录被丢弃"要有可观测出口**：既然选了继续服务，就必须让用户能知道丢了多少、什么时候丢的，否则"丢了"和"没发生"在现象上一致。
- 提升层：工作流 / 工具。触发词：存储满二选一、enable data loss、停服 vs 丢记录、运行时长按套餐、审计保留 12 个月。

## 已发布版本是不可变对象；配额告警阈值随套餐分档；依赖的生命周期终止日期必须写进前置面（来源：www.activepieces.com/docs `flows/versioning.md` 1,323B + pipedream.com/docs `workflows/limits.md` 9,083B + `workflows/building-workflows/errors.md` 9,150B 顶部公告，2026-10-03 r391B 独立 curl 取 `.md` 原文实拉；与 §破坏性变更公告三件套 / §门禁覆盖面差集 互补——那两条管变更怎么宣布与门禁漏口，本条管版本不可变性、告警分档与 EOL 前置面）
- **原文**：版本模型「You can edit a flow as many times as you want in **draft** mode … Once you're done with your changes, you can publish it. **The published version will be locked and uneditable.** If you try to edit a published flow, Activepieces will **create a new draft** … and **copy the published version** to the new version.」；告警分档「| Free tiers | You'll receive an email when you reach **100%** of your usage. | | Paid tiers | You'll receive an email at **80% and 100%** …」；EOL 公告「> **Workflows and String are shutting down on March 31, 2027.**」置于文档顶部 Warning；「**These limits are subject to change at any time**」。
- **判据**：① **发布即冻结：published 版本锁定且不可编辑，再次编辑走的是"新建 draft + 复制已发布内容"** ⇒ 任何"改线上"的动作在实现上都是"复制一份新的再改"，回滚因此天然可用（旧版本还在）。设计发布流程时不要把"已发布"当成可写对象，否则就失去了可回滚性这一前提。② **告警阈值要按套餐写成表，不能写一个数**：免费档只在 100% 报警一次，付费档在 80% 与 100% 各报一次 ⇒ 同一套代码在不同套餐上"有没有提前预警"是两种体验；把阈值写死成单个百分比，等于默认所有人都有提前量。③ **生命周期终止（EOL）属于前置面，位置要在文档最顶部**：平台自己把"Workflows 与 String 将于 2027-03-31 关停"放在文档开头当 Warning ⇒ 选型与验收清单里必须有"依赖项的 EOL 日期"一栏，写在附录里等于没有写。④ **限额声明要带"可随时变更"的保留条款**：官方明说限额随时可能调整 ⇒ 把具体数值硬编码进自己的校验逻辑，会在对方调整的那天产生假失败；数值应可配置，且失败信息要能指出"撞的是哪条限额"。
- 提升层：工作流 / 治理。触发词：published 锁定不可编辑、编辑即新建 draft、回滚天然可用、告警阈值分档、80% 与 100%、EOL 日期前置面、限额可随时变更。

## 密钥轮换后的系统是「混合密钥态」；功能开关与数据格式绑定后，关掉开关等于永久数据丢失（来源：docs.n8n.io `deploy/host-n8n/configure-n8n/security/rotate-encryption-keys.md` 5,972B + `build/manage-workflows/view-change-history.md` 4,190B，2026-10-03 r391C 独立 curl 取 `.md` 原文实拉；与 §破坏性变更三件套 / §数据库只向前迁移 互补——那两条管版本升级方向，本条管加密格式与开关的耦合、以及轮换完成后的真实状态）
- **原文**：双层模型「**Instance encryption key** (`N8N_ENCRYPTION_KEY`): your master key, set at deployment time. **This key never changes.** n8n uses it only to protect the data encryption keys. / **Data encryption key**: the key that directly encrypts your credential data. **This is the key you rotate.**」；惰性重加密「n8n generates a new data encryption key and **uses it for all future writes**. Existing data encrypted with the previous key **remains readable**. n8n **silently re-encrypts each record to the new key the next time you update it**.」；单向「**Enabling encryption key rotation is a one-way change. There's no rollback path.**」；「Once you enable … n8n begins writing … in a new format that includes a key identifier. **Older versions of n8n, and instances running without the feature flag, can't read this format.**」；「**Don't disable the feature flag** after any data has been written in the new format. … makes all data encrypted after you enabled the feature **permanently inaccessible**. **Don't downgrade your n8n version** after enabling.」；「The only recovery path is **restoring from a database backup taken before you enabled the feature**.」；前置「All n8n instances, main and all workers, **share the same `N8N_ENCRYPTION_KEY` value** … You need to be the **instance owner**」；版本历史保留「Versions from the last **24 hours** are available for all users. Versions from the last **five days** are available on n8n Cloud Pro. Full workflow history … **Enterprise**」；「n8n **never prunes named versions automatically**」；「n8n creates a new version when you: **Save** your workflow. **Restore an old version** (n8n saves the latest version before restoring). **Pull from a Git repository** (n8n saves versions to the **instance database, not to Git**)」；「**Changes to workflow settings do not create a new version.**」
- **判据**：① **轮换的对象要能说清是哪一层**：主密钥部署时设定、永不变更、只用来保护数据密钥；真正轮换的是数据密钥（本身加密存在库里）。⇒ 说"我们定期轮换密钥"而不分层，等于没说轮换的是什么、丢了会怎样。② **轮换完成后系统是混合态，不是"全部换新"**：新密钥只作用于之后的写入，旧数据保持可读，**每条记录要等下一次更新才被静默重加密**。⇒ 验收"轮换是否完成"不能只看新写入，必须能查出还有多少记录仍是旧密钥；声称"已全量重加密"而没给出存量统计的，基本是没查。③ **功能开关一旦改变了数据格式，关掉开关就是销毁数据**：新格式带 key id，旧版本与未开 flag 的实例读不了；撤掉 flag 或降级会让启用之后写入的数据永久不可读，且**没有自动回退工具**，唯一路径是启用前的数据库备份。⇒ 带格式变更的开关必须同时具备：前置备份要求（原文用 danger 提示）、staging 先验证、**禁止关闭与降级**的显式条款。这不是"谨慎建议"，是数据可用性的硬约束。④ **回滚能力本身有保留期，且默认窗口极短**：版本历史 24 小时（全用户）/ 5 天（Pro）/ 完整（Enterprise），**命名版本永不自动清理**。⇒ 把"能回滚"当能力声明时，必须给出默认窗口；需要长期保留的版本必须显式命名钉住。⑤ **什么算一次版本要写明，含"不算"的部分**：保存、恢复旧版本、从 Git 拉取都会产生版本（且版本存在实例库不是 Git 里），**改工作流设置不产生版本**。⇒ 用户以为"配置改了会有历史"的期待会落空；而"恢复"本身也会先存一份当前版本，回滚不是让历史消失。
- 提升层：治理 / 工作流。触发词：双层密钥、轮换的是数据密钥、惰性重加密、混合密钥态、单向迁移、关 flag 即永久丢失、禁止降级、启用前全量备份、24h 版本历史、命名版本不清理、改设置不产生版本。

## 覆盖值的合法区间由别的配置项动态界定：上下界都是活的，上界变更后会自动 clamp（来源：www.activepieces.com/docs/install/reference/limits.md 6,779B，2026-10-03 r393A 独立 curl 取 `.md` 原文实拉；与 §已发布版本是不可变对象 / §存储满只有两档 互补——那两条管版本与取舍，本条管配置覆盖面的区间约束）

- 两个保留期不是独立旋钮：`AP_PAUSED_FLOW_TIMEOUT_DAYS` **不能大于** `AP_EXECUTION_DATA_RETENTION_DAYS`——暂停的流程不能比它恢复所需的数据活得更久。
- 项目级 override 的合法区间由实例级变量界定：下界 = paused timeout，上界 = instance retention；`null` 表示**回退到实例值**，不是"不限制"。
- 实例变量变化后，已保存的 override 不会失效也不静默越界，而是在 cleanup 时被 **clamp 回新边界** ⇒ 收紧上层限额会连带改写下层已存值，属于**无 diff 的隐式变更**，发布前必须清点。
- 想让某个项目取到更宽的值，必须先把实例上界抬高（原文：raise the instance value if you need a wider range）⇒ 局部放宽的前提是全局先放宽，反过来推不动。

## reload 不是单一动作，要先问断开半径：哪些热应用、哪些会重连、在跑的活会不会丢（来源：docs.openclaw.ai `gateway/config-gateway.md` 36,884B，2026-10-03 r393B 独立 curl 取 `.md` 原文实拉；与 §写入成功 ≠ 生效：发布是独立一步 互补——那条管 reload 这一步存不存在与失败怎么降级，本条管 reload 落下去了会波及谁）

- 变更分三类，处置各不同：①角色定义、代理信任、identity scopes、Tailscale 认证、trusted-proxy 策略 **热应用且不掉线**；②超出模型策略的变更会**重连现有客户端**（以当前权限重新建立）；③已验证的 WebSocket 登录**保留连接**，且**已接受的运行继续执行**。
- 因此发布前必须回答三问：这次改动属于哪一类？会不会断现有连接？在跑的任务会不会丢？——只看"配置保存成功"回答不了任何一个。
- 热应用让"改配置"变成一种无版本、无 diff 的发布 ⇒ 与 §覆盖值区间变更后自动 clamp 同族：凡是热生效的配置，都要在发布清单里点名，否则复盘时没有变更点可查。

## CI 定义类文件是特权路径，判据是「路径+模式+blob」精确三元组，内容等价不构成授权；发布幂等四要素缺一不可；发布管线保留已提交字节不做行尾重整（来源：docs.openclaw.ai `gateway/config-secrets-env.md` 10,309B + `gateway/config-tools.md` 7,517B 索引页 + `gateway/config-tools/github-identity.md` 17,020B，2026-10-03 r395A 独立 curl 取 `.md` 原文实拉）

- **特权路径按文件类别分权，不按仓库统一授权**：`.github/workflows/*.yml|yaml` 的提交/删除/重命名一律要求原始请求者的完整 operator 写权限，会话级写权限不够 ⇒ 发布门禁要先把路径分成「普通源码」与「能改变 CI 行为的定义文件」两类，后者单独要权。
- **判定用精确三元组而不是内容等价**：与已发布分支/PR base 比对的是 exact paths + modes + blobs（含已删除的定义）。未变更的已发布定义允许；继承自目标分支且仍匹配共同祖先的更新允许；但**新写的变更与冲突解决即使最终内容与目标分支一致，仍然要求完整写权限** ⇒ 「结果一样」不能反推「有授权」。
- **无法证明明确继承时按从严处理**：仓库级 checkpoint 证明不了来自已分叉源的明确继承，也推断不出合并关系，这类模糊更新仍要维护者 ⇒ 证明责任在变更方，证据不足不是「放行」的理由。
- **发布幂等要四件套齐备**：durable request ID + 精确 commit marker + 远端分支观测 + 按 head branch 查 PR，四者共同保证网关重启或响应丢失也不会产生重复 commit / push / PR；push 是**条件推送**（条件于观测到的远端 head 或分支不存在），并发改分支即被拒 ⇒ 只靠「请求 ID」一个键撑不起幂等。
- **结算完成不授权下一次**：连接断开或权限结束后，已接受的 PR 响应仍会完成它自己那份回执，本地分支更新也会完成匹配的 index 事务，但这次收尾**不授权再一次 push 或建 PR**；未确认的结果保留其原有的人工确认/恢复要求 ⇒ 「系统善后成功」不等于「下一次可以自动来」。
- **发布保留已提交文件字节**：发布按普通 Git 属性转换暂存，显式保留未变更文件的原有字节，**包括已存在的 CRLF 行尾**，不做无关文件的行尾重整 ⇒ 发布管线默认不 renormalize，否则会制造大量与本次改动无关的 diff（呼应本机 CRLF 机检教训）。

## 并发预算是多轴且互不联动；换运行时就换账本；陈旧引用会被拒绝执行而不是无害忽略；写配置默认拒绝破坏性替换（来源：docs.openclaw.ai `gateway/config-tools/sessions-and-subagents.md` 9,632B + `gateway/config-tools/custom-providers.md` 13,129B，2026-10-03 r395B 独立 curl 取 `.md` 原文实拉）

- **并发不是一个数，是三条互不联动的轴**：`maxConcurrent`（并发运行数，默认 8）、`maxChildrenPerAgent`（每会话准入子代数，默认 5，**提高并发上限并不会提高这个**）、以及生命周期总额度（swarm 的 `maxTotalPerGroup`，默认 200）⇒ 调一条不动另一条，扩容时三条要分别核对，否则会被最紧的那条静默卡住。
- **预算的作用域与账本随运行时变**：`maxConcurrent` 是按「直接派生的那个控制会话」计数，**独立会话之间不共享这笔预算**；swarm collector 子进程走独立的 `tools.swarm.maxConcurrent`，不占用父级的普通子 agent 车道；Codex-native 子 agent 用自己的调度器与限额 ⇒ 「并发是多少」这个问题必须先回答「在哪个运行时、按哪一级计」。
- **陈旧引用会被拒绝执行，且需要显式清理**：`allowAgents` 里指向已删除 agent 的条目，`sessions_spawn` 会**直接拒绝**，并从 `agents_list` 中省略；需要跑 `doctor --fix` 才能清掉 ⇒ 引用完整性不是文档问题，是运行时拒绝面，删除主体后必须有一道清理动作。
- **写配置的默认值是「拒绝破坏性替换」**：安全编辑走 `--strict-json --merge`（追加式），`config set` 默认拒绝会覆盖整块的替换，只有显式 `--replace` 才放行 ⇒ 自动化写配置时把「破坏性」做成需要额外开关的动作，能挡掉一整类误覆盖。

## 安全机制必须声明自己是第几层防御；凭据轮换要「先并存后摘旧」且依赖停用会级联；离职撤销的作用域是三层差集（来源：docs.n8n.io `security/enable-ssrf-protection.md` 3,822B + `security/block-specific-nodes.md` 2,425B + `basic-configuration/use-environment-variables/ssrf-protection.md` 7,039B + pipedream.com/docs `conduit/configure/access-control.md` 13,330B + `conduit/configure/scim.md` 9,789B，2026-10-03 r395C 独立 curl 取 `.md` 原文实拉；n8n 与 Pipedream 均经各自 `llms.txt`（287,049B / 34,240B）定位）

- **安全机制要写明自己是第几层**：n8n 官方对 SSRF 保护明确写「这是**附加的应用层防御**，你应当始终以网络层防护（防火墙、安全组、网络策略）作为主防线，本机制只在此基础上加一层纵深」 ⇒ 交付安全能力时必须带「不替代什么」，只写「已启用 SSRF 防护」会让人误以为主防线有了。
- **轮换的正确顺序是先并存后摘旧**：生成新 token → 更新 IdP → **再**禁用或删除旧的（一个工作区可同时持有多个 token）⇒ 反过来先删旧的必然产生中断窗口；把「允许并存」写进轮换流程是无中断轮换的前提。
- **依赖被停用会级联到凭据**：禁用 token 立即停止其 IdP；**禁用或删除该 token 所绑定的 SSO provider 也会连带停掉这个 token**——一个被关掉的身份提供方既不能供给，也不能再让任何人登录 ⇒ 停用某个上游能力前，先清点挂在它下面的凭据。
- **部署形态变化会让既有令牌失效**：绑定到实例登录 provider 的 token 只在「单工作区模式 **且** 该工作区是实例原始工作区」时有效，切到多工作区模式即失效，曾是多种配置的历史部署同样失效 ⇒ 令牌的有效性依赖部署形态，形态变更要进发布检查表。
- **离职/撤销是三层不同半径**：在 IdP 停用或移除用户，会①从该工作区移除、②**实例级**撤销其活动会话（会话跨工作区）、③结束该工作区内的组成员与策略授予；但**其他工作区的成员身份不受影响**，他们重新登录即可继续用 ⇒ 撤销声明必须把「本工作区成员身份 / 实例级会话 / 其他工作区」三层分开写，否则要么高估要么低估影响面。
- **最后一位 owner 的处置要预先声明**：若离职者是工作区最后一位 owner，由**任职最久的 admin 自动晋升为 owner** ⇒ 所有权不能出现真空，自动晋升规则要写进文档，否则事后无法解释权限从哪来。

## 配置权威源分离：env 管理的配置对运行时写 409 只读、读仍返回 env 值，不静默覆盖（来源：docs.n8n.io `connect/n8n-api/log-streaming.md` 46,321B，2026-10-03 r405B 独立 curl 取 `.md` 实拉；与 §发布态不可变快照 互补——那条管发布产物不可变，本条管"配置有两个权威源（env vs API）时谁赢、写冲突怎么报"）

- **env-managed 配置对运行时 API 写是 409 拒绝、读仍返回 env 当前值**：n8n Log Streaming 目的地若由环境变量定义，create/update/delete 经 API 一律 409 拒绝创建/变更/删除（nothing is created/changed/removed），但 read 仍返回环境变量当前值 ⇒ env 是配置权威源，API 只是只读视图，冲突显式报错而非静默覆盖（避免"API 说改了、实际 env 覆盖"的隐形分叉）。
- **判据**：多权威源配置（env + API/UI/文件）必须声明唯一可写源，其余一律只读+写时显式拒绝（409/只读错误），绝不能"写看似成功实则被另一源覆盖"；读接口要如实返回生效值（env 当前值），不能伪装成可写成功。
- **scope 粒度独立**：`eventBusDestination:list/create/test/read/update/delete` 每个动作独立 scope ⇒ 配置管理 RBAC 可按动作细分（与 r395C RBAC 资格判定/投递验收 同族）。
- 提升层：发布/配置治理。触发词：env 权威源、409 只读、配置多源冲突、immutable 配置、scope 粒度独立。

## 审计保留期是可配置项且按许可分层；审计查询空结果须分因三态（403 无权限 / 402 未授权 / 真无事件）（来源：Qoder r400-Q 审计净新，2026-10-03；与 §审计覆盖面保留期 互补——av 2.127.0 管"声明保留期"，本条管"保留期本身是配置且按许可分层"与"空结果不是单一含义"）

- **保留期按许可分层，不是固定值**：审计日志保留期随许可证层级不同（如 Enterprise 12 月、其他层更短或不可得），保留期是配置项而非常量；声明保留期时要按许可层级分别写，不能给一个统一数字糊弄。
- **审计查询空结果须分因三态**：返回空可能是「无权限(403)」「未授权(402)」「真无事件」三种，空结果不能一律当"没有"——403/402 是权限面缺失、真无才是数据面缺失，验收/排障要先分清是哪一态再下结论。
- 提升层：发布/配置治理。触发词：保留期按许可分层、审计空结果三态、402/403 分因。

## r485C · 同步链上「缺证据」时的正确动作是回退保留旧版；准入名单的权威副本只存在于受保护分支；外部状态按「来源身份」而非「状态存在」核验（来源：api.github.com/repos/NVIDIA/skills/contents/.github/workflows/sync-skills.yml 57,573B + verify-authors.yml 6,636B + require-nvskills-status.yml 17,560B，2026-10-10 r485C 一手 curl 实拉逐串命中 `skill.oms.sig`×30 / `0 * * * *` / `revert the catalog dir to its pre-rsync (signed) state` / `The allowlist is read from the tip of the BASE branch, never the PR head` / `NVSkills CI`×12 / `Attach NVSkills validation signatures` / `nv-skills-ci` / `svc-nvskills-signing`）

- **★镜像源端丢签名时，回退保留上一个已签版本，未签更新挂起而不是照同步**：原文「Skill existed on main → **revert the catalog dir to its pre-rsync (signed) state**. The signed version stays live; the unsigned update is held until the source team runs /nvskills-ci and the next sync picks up the fresh sig.」。判据：**分发链的默认值应为「缺证据 → 保留旧版」，不是「缺证据 → 用新版」**——把"源端更新了"当成放行理由，等于让一次签名服务故障把未验签产物推到线上；持有 `0 * * * *` 的同步节奏下，挂起一小时的代价远小于发布未签产物。
- **★准入白名单必须从受保护分支读取，使 PR 无法自我加白**：原文「The allowlist is read from the **tip of the BASE branch, never the PR head**, so a pull request cannot allowlist itself — and a re-run picks up entries merged after the PR was opened.」；外部贡献者靠 `.github/external-contributors.yml` 由维护人登记邮箱并**限定到具体 PR 号**。判据：**白名单的权威性来自它的读取位置，不来自它的内容**——放在可被 PR 修改的位置，就等于把准入权交给被审查方；登记粒度必须到「邮箱 × PR 号」，只登记邮箱等于永久放行。
- **★外部 CI 状态要按三重身份核验，只验"状态存在"会被伪造**：`require-nvskills-status.yml` 要求状态上下文（`NVSkills CI`）+ 提交标题（`Attach NVSkills validation signatures`）+ 推送者（`nv-skills-ci[bot]` 或服务账号 `svc-nvskills-signing`）**同时匹配**，轮询 30s / 缺状态宽限 120s / 上限 14400s。判据：**"有一个绿勾"不构成证据**——提交者可自造同名状态上下文；必须同时核「谁推的 + 标题是什么 + 上下文叫什么」，三者缺一即按未达计。
- **与既有能力分工**：§「verified 是带再验证时钟的状态」（r437B）管**认证态如何保鲜与凭证形态**；本条管**当证据缺失、名单来源、外部状态三者各自出问题时的处置动作**——回退/只读/三重核验，属发布流水线的执行侧，互补不重复。
- 提升层：工作流 / 可复用 Skill。触发词：缺签回退保留旧版、未签更新挂起、allowlist 从 BASE 读、PR 不能自我加白、邮箱×PR号、外部状态三重身份、状态存在不等于有效、同步链挂起。

## 升级只换服务端不换制品：不可变快照内嵌旧运行时须全部重建，调度须删旧建新；演练环境镜像漂移则绿灯无效，且「升级成功」判据须双方预先约定（细则见 KB，2026-10-11 r519 下沉）（全文见 references/knowledge-base.md §下沉·wb-release-maintain·升级只换服务端不换制品不可变快照内嵌旧运行时须全部重建调度须删旧建新演练环境镜像漂移则绿灯无效且升级成功判据须双方预先约）

## 组件降级故障信号是revision名对不上官方正解清理重建而非回滚迁移升级前须留库快照（细则见 KB，2026-10-11 r524A 下沉）（全文见 references/knowledge-base.md §下沉·wb-release-maintain·组件降级故障信号是revision名对不上）（全文见 references/knowledge-base.md）

## 锁清单文件遇不可识别版本时正确姿态是清空重取而非猜测迁移且目录treeSHA作指纹粒度到目录不到文件（细则见 KB，2026-10-11 r524C 下沉）（全文见 references/knowledge-base.md §下沉·wb-release-maintain·锁清单文件遇不可识别版本时清空重取）（全文见 references/knowledge-base.md）

## 发布治理撤销闭环三态promote可更新revoke双路径可再promote且能力依赖持久层迁移升级前须备份库（细则见 KB，2026-10-12 r526A 下沉）（全文见 references/knowledge-base.md §下沉·wb-release-maintain·发布治理的撤销闭环是三态）（全文见 references/knowledge-base.md）

## 恢复能力由状态面与排队面两个独立持久面合成只配一个等于半恢复已回200的异步webhook也可能整批丢（细则见 KB，2026-10-12 r526A 下沉）（全文见 references/knowledge-base.md §下沉·wb-release-maintain·恢复能力由两个彼此独立的持久面合成）（全文见 references/knowledge-base.md）

## 发布到达语义是按变更集切分的触发器级增量激活未变更触发器保持运行须逐单元验收（细则见 KB，2026-10-12 r526C 下沉）（全文见 references/knowledge-base.md §下沉·wb-release-maintain·发布的到达语义不是整体原子切换）（全文见 references/knowledge-base.md）

## 组件的内部操作（安装/回调/引擎通信）必须绑它自己的内部地址，而非外网可达的 public URL；把内部执行耦合到外部可达性是分体/容器部署下的隐性故障面（来源：api.github.com/repos/activepieces/activepieces/pulls/16037，2026-10-12 r535C 一手 curl 200 逐串命中 `Workers downloaded piece bundles from the app's public URL ... instead of the worker's own AP_FRONTEND_URL` / `any piece that wasn't already cached failed to install whenever that public URL did not lead back to this app from inside the worker container` / `TypeError: fetch failed when the public URL is localhost` / `PIECE_BUNDLE_NOT_AVAILABLE when the URL reaches a different server` / `The bundle endpoint is now built from internalApiUrl, the URL the worker already uses for its socket and every engine callback.` / `Single-container installs resolve it to 127.0.0.1` / `The public URL is still used for everything handed to the outside world (webhook URLs, serverContext.publicUrl).`；r535C 落地）- **实证**：Activepieces worker 从** app 的** public URL（`AP_FRONTEND_URL`，推给 worker 为 `PUBLIC_URL`）下载 piece bundle，而非 worker 自己的 internal URL。在分体 app/worker 部署（含官方 Docker Compose：worker 配 `AP_FRONTEND_URL=http://app`）下，任何未缓存的 piece 在该 public URL 从 worker 容器内指不回本 app 时安装失败：public URL 为 `localhost` ⇒ `fetch failed`；指到别的服务（共享 JWT secret 的另一实例）⇒ `PIECE_BUNDLE_NOT_AVAILABLE`。修复：bundle 端点改用 `internalApiUrl`（worker 已用于 socket 与所有 engine callback 的同一地址）；单容器解析到 `127.0.0.1`，不再依赖 public URL；public URL 仍只用于对外暴露（webhook URLs、`serverContext.publicUrl`）。bug 自 0.86.0 起，源于为已删除的远程执行池用 public URL。- **判据**：① **内部操作绑内部地址**：组件的安装 / 回调 / 引擎通信要用它自己的内部 / loopback 地址，不是外网面向的 public URL ⇒ 凡是「组件自己调自己」的内部调用，地址来源必须是组件自身的内部端点，不是对外域名。② **外部可达性不是内部依赖**：分体部署下 worker 容器内 public URL 指不回本 app ⇒ 把内部执行耦合到「外部 URL 能解析回自己」是隐性故障面，单容器能跑不代表分体也能跑。③ **内部 vs 外部地址分两个用途**：`internalApiUrl` 用于所有内部调用；`publicUrl` 只用于交给外部的（webhook / 回调登记）⇒ 二者不可混用，否则内部调用会被外部网络拓扑卡住。④ **历史遗留的「为已删能力而建」的耦合要清**：本 bug 源于 0.86.0 为已删除的远程池用 public URL，池删了 URL 留着 ⇒ 删除一个能力后要复查它引入的地址 / 依赖耦合是否还该留。⑤ **回退判定要可测**：新 `execute-flow` 测试断言 resolver 收到 internal URL，无修复即失败 ⇒ 内部地址绑定要用「收到的是哪个 URL」做断言，而不是只测「能装上」。⑥ 与 §双轨迁移（rm 1.115.0）、§迁移暂停放行面（rm 1.114.0）分工：那两条管「升级期的启动锁 / 读写分面」，本条管「组件内部调用的地址来源正确性」，落点是部署拓扑下的内部可达性。- 提升层：工作流（部署与拓扑）/ 工具（内部地址绑定）。触发词：worker downloaded from app's public URL、internalApiUrl vs PUBLIC_URL、fetch failed localhost、PIECE_BUNDLE_NOT_AVAILABLE、split app/worker deploy、single-container 127.0.0.1、public URL only for outside。（全文见 references/knowledge-base.md）

## r557A/B 两条下沉条目：① **编辑态字段会顺着部署路径泄进持久层与 git**——编辑器内部字段挂在同一对象上时，每次部署都把它写进已部署实体并被 sync pull 带进受跟踪文件，产生 phantom diff 触发幽灵重部署，还会被误当根因；修法要覆盖部署请求体 / 草稿部署 / CLI pull / push / **比较两侧**，脏文件靠读取路径自动消解（全文见 references/knowledge-base.md，2026-10-13 r557A，来源 windmill #11719）。② **签名 feed 验签通过 ≠ 可安装**：payload identity 必须匹配 profile 声明的 feedId（防跨 feed 重放）、公钥只信带外发布/运维渠道而**不得取自 feed host 的 key endpoint**（否则自签闭环）、旧 profile 省略 feedId 只验签无绑定须登记为风险、可叠加 `--expected-sha256` 钉校验和（全文见 references/knowledge-base.md，2026-10-13 r557B，来源 docs.openclaw.ai/cli/plugins/marketplace.md）。触发词：编辑态字段泄部署、parent_version、phantom diff、比较两侧都 strip、feedId、跨 feed 重放、公钥来源分离、expected-sha256。（全文见 references/knowledge-base.md）

## r557C 下沉条目：**依赖冲突的修法是「取最小放宽量 + 在约束旁记录理由 + 上界不触破坏性变更」**——下界取第一个解除冲突的版本、上界取下一个已知破坏面（如 LangChain 1.0 移除 materializers 依赖的导入路径），理由写在约束旁边的注释里；验收落在**解析器干跑**（`uv pip compile`）跑 fast-CI 的确切合并清单，并同时断言「旧约束下解析失败」；跨大版本的重写另立项（全文见 references/knowledge-base.md，2026-10-13 r557C，来源 zenml #5341）。触发词：pin 冲突、最小放宽量、上界由已知破坏面定、理由写在约束旁、解析器干跑、合并集成清单。 · r561A 三条下沉：① **第三方依赖的内置默认值会压过平台自己的可配置项**——不传 `rateLimit` 不等于不启用，MCP SDK 自加一层按 IP 内存态计数的 express-rate-limit，与自有 ipRateLimit 取交集，成为 `N8N_OAUTH_SERVER_*_RATE_LIMIT` 的实际天花板；依赖升级验收清单须含「被依赖方是否自带限额/超时/重试」（全文见 references/knowledge-base.md，来源 n8n #40539）。② **「键不存在」与「键为空」是两种状态**，只支持 set 的更新接口让精确还原不可能——临时放开再收回会留下残值，凡以原始表示做对账/漂移检测的使用者会直接失败（全文见 references/knowledge-base.md，来源 n8n #40549）。③ **编译期常量的默认值无法演进**：未显式配置时解析为共享常量 ⇒ 调高它就一次性移动全部存量，事实上的冻结；要能分批演进必须先 backfill 成记录上的具名值，存量冻结旧值、新建走新值，且版本选择要有外部生态实证（wheel 覆盖率、运行时行为变更）（全文见 references/knowledge-base.md，来源 windmill #11656）。触发词：限流被 SDK 默认值压过、双重限流取交集、不传参即启用内置默认、无法 unset、键缺失 vs 空值、精确还原不可能、编译期常量默认值、物化默认值、新建走新值存量冻结、wheel 覆盖率。 · r561B 下沉条目：**关停没有排空期会把在途回调打成裸 503**——`app.close()` 进行中 Fastify 对一切请求返回固定 80 字节 `Service Unavailable`，无 Retry-After、无 drain；凡回连本服务 API 的执行体（Tables/Store/Call Flow/Human Input）每次重启都失败且 UI 把责任指向 piece 自身。正确形状是「摘流量 → 等在途完成或超时 → 再 close」，且关停响应必须可区分、可重试（全文见 references/knowledge-base.md，来源 activepieces #16218）。触发词：裸 503、no drain、kState.closing、Retry-After、摘流量再 close、重启产生假失败。 · **r564A 下沉条目**：① **默认载体即语义**——租约默认进程内存而计数落库 ⇒ 重启后容量永久占满且无日志，单进程服务每次部署就是一次丢容量；② **存在性检查要走对象的同一套访问路径**，`os.path.exists` 对远端 URI 恒假 ⇒ Python 版本恒记 `unknown`，跨版本安全检查在远程全部失效；③ **复用判据要比「当前实际」而非「目标」**（`git rev-parse <sha>` 回显输入致比较恒真，部署更新了 sha 却一直跑旧代码）；④ **同一开关在 dict 与 list 上行为必须一致**，否则占位符列表项被静默丢弃（全文见 references/knowledge-base.md，2026-10-14 r564A，来源 prefect #23389/#23382/#23381 + zenml #5347）。触发词：默认租约载体、os.path.exists 恒假、rev-parse 回显、apply_values list 丢项。 · **r564B 下沉条目**：① **加入与移除的判据必须不对称**（新增要在某指标有增益，移除要求任何指标都不回退），「能移除」的前置是**消费方血缘追踪**，重要性是时变量故评估要周期化，交互要靠**分组消融**而非逐个测；② **缓存要存原始输入而不是派生状态**（checkpoint + 近期输入缓冲 ⇒ 回滚退化为指针操作、可只验输出不物化中间态），且**降级副本不得回流权威状态**（低精度只服务输出计算，舍入误差永不进入后续更新）（全文见 references/knowledge-base.md，2026-10-14 r564B，来源 arXiv 2610.13806 / 2610.13778）。触发词：加入移除不对称、消费方血缘、缓存输入而非状态、低精度不回流。 · **r564C 下沉条目**：① **发布动作不得隐式重解析依赖锁**——release 工作流在 bump 后跑 `cargo generate-lockfile`，每次发版顺带发布约 100 个无人评审的 semver 兼容升级，并让缓存失效（95 → 745 crates、23 分钟撞超时）⇒ **发版与升级必须分开提交**，CI 超时先查是否重解析了锁；② **清理按「先叶子后父、每个存储后端各一条删除路径」**，且**删除失败要留下可重试的锚点**（文件删不掉就保留行），清理的可重入性比原子性更实用（全文见 references/knowledge-base.md，2026-10-14 r564C，来源 windmill #11739 + n8n #40995）。触发词：重解析锁、release 夹带升级、先删叶子再删父、删除失败保留行。 · ## r565A 下沉条目：① **内容哈希必须含作用域维度**——两个 workspace 部署同一脚本共用一个哈希，worker 拿 A 的锁跑 B 的活，身份键 = 内容 + 租户维度，跨租户共用即阻断；② **发版完整性要断言每个自带版本的内嵌组件**（镜像 tag 3.1.3 里 CLI 是 3.1.2，只对主程序等于没验）；③ **运行时组件也要随发版走**（镜像内嵌 Go 工具链跨版本不更新、累计 14+ HIGH CVE），发版检查单须含「镜像内工具链」一项；④ **写失败的产物不得被后续复用**（写失败的数据库备份能被下一次备份当完整制品复用）⇒ 先写临时位置 + 提交标记、成功才可见；⑤ **外部世界进度状态有两个丢失口**——入站事件重投递（须幂等键）与流程复发布（须保留轮询游标标志），两者共用一条纪律：进度不可由重建路径重置。触发词：内容哈希缺租户维度、跨租户共用锁、发版内嵌组件不一致、镜像内工具链 CVE、写失败产物被复用、提交标记才可见、入站幂等键、复发布丢 checkpoint。 · ## r565B 下沉条目：**撤销在「收讫」时并不完整——分布式工具网关必须给可执行的结果契约**——Revocation Is Not Complete at Receipt：收下撤销请求不等于撤销已生效，传播窗口内被缓存的授权仍可放行；「撤销」要定义为可执行的结果契约（可验证终态 + 传播完成判据），而非一次消息投递的完成；验收断言「撤销后仍在传播窗口内的调用必须被拒」，窗口期内的调用单独记一档结果不与正常放行/拒绝混算。触发词：撤销不完整、收讫不等于生效、传播窗口、可执行结果契约、窗口内调用单独记档。 r566C 下沉条目：① **声明的输入必须真的被发出**——piece 声明 inputs 但 run() 从不发送该字段时，声明即谎言且无任何报错（activepieces #16140）；② **已发布产物里的内置组件与镜像内工具链版本必须可核**——镜像内 CLI/工具链版本与发布标签不一致（Flowise #6623）、官方镜像内嵌 Go 工具链跨版本不更新（windmill #11309），二者都使"发布即可信"失效；③ **告警须以修复上线为关闭条件**——队列告警工单在修复部署前不得关闭（ap #16457），否则告警面与真实故障面脱钩。 · r567A 下沉条目：① **发布成功的判据是新版本真正在服务，不是字段更新**——trigger node id 超 `varchar(36)` 被截断致发布静默失败：`activeVersionId` 已更新、编辑器显示新版本 active，webhook 却无限期继续服务旧发布版且界面零提示；发布验收必须打到服务面（触发实际路由到新版本）而非状态字段面（来源：n8n #40606，2026-10-14 r567A 一手 gh issue 实拉）。② **清理/删除类任务的完成判据是实际清理终态，失败不得 ack 成功**——归档删除任务把失败的存储 cleanup 确认成功；清理完成=存储侧确认删除，失败须留可重试锚点（承 r564C②删除失败保留行）（来源：dify #44059，2026-10-14 r567A 一手 gh issue 实拉）。③ **进度状态第三丢失口：消费者溢出幸存帧**——慢订阅者有界队列溢出时 `Last-Event-ID` 前移到幸存帧，replay 从缺失记录之后开始，而记录仍持久在库；位点前移必须绑定「实际处理成功」而非「幸存/入队」，与 r565A⑤ 两丢失口（入站重投递、复发布重置）同一纪律并列为第三口（来源：langflow #15381，2026-10-14 r567A 一手 gh issue 实拉）。触发词：发布真正在服务、activeVersion 假生效、webhook 服务旧版、清理 ack 绑实际终态、位点前移绑处理、溢出幸存帧、进度第三丢失口。 · **r568C 下沉条目：版本复用判定必须核对发布线的兼容 range，不只查「版本号已存在」**——langflow restamp 步骤在 RC 构建前把「PyPI 上已存在该版本」的 bundle 标记为 `reuse-stable`，从不检查已发布 wheel 的 lfx range：若另一条发布线先发了同一号，RC 就 pin 一个要求不同 lfx minor 的 bundle，装上即坏（#15655 差点这么发——复用 lfx-anthropic 0.1.8，那是 1.13 nightly 以 `lfx>=1.13.0.dev0` 发的）；修复：每条 lfx minor 线拥有自己的 bundle minor，仅当已发布版本的 lfx range 接受本构建的 lfx 系列才复用，range 未知即失败（同现有 newer-release guard），错误命名冲突 range 并指示 bump 到本线未发布版本；同一 commit 同时开在两条发布线。判据：①「版本已存在」不是可复用判据——须核对兼容 range（依赖/平台/ABI 系列）；② range 未知 fail closed，不猜；③ 错误信息给冲突 range+下一步动作；④ 跨发布线的修复要同步开 branch 并各自验证。来源：github.com/langflow-ai/langflow#15657（2026-10-14 gh api 一手 200 逐串命中 `The restamp step marks a bundle as "reuse-stable" when its version already exists on PyPI. It never checks the lfx range of that published wheel` / `Restamp now reuses a published version only if that release's lfx range accepts this build's lfx series. If the range is unknown, the build fails, the same as the existing newer-release guard` / `The same commit is opened on both release lines`；Qoder r616-Q-B 提名）。触发词：reuse-stable、lfx range、版本线绑定、range 未知 fail closed、bump 未发布版本、跨发布线同步。 · **r568C 下沉条目：发布前不变量校验必须落在第一个写动作之前，且覆盖全部提交入口**——activepieces `LOCK_AND_PUBLISH`（默认 ENABLED）对无 trigger 的草稿：先锁草稿、设 `publishedVersionId`，才返 404 `Trigger not found for piece undefined@undefined`（半发布状态；API/MCP 面才触达，builder 会隐藏 Publish）；已发布 live flow 的新草稿无 trigger 时同一调用还把 live trigger 关掉，flow 以 trigger-less 版本变 DISABLED；`CHANGE_STATUS` 到 ENABLED 同样 404；修复：`assertTriggerIsSelected` 对空 trigger 或无 `triggerName` 的 piece trigger 抛 400 `FLOW_OPERATION_INVALID`，在 `routePublish`/审批提交/`applyStatusChange` 切 trigger 之前运行，任一入口都不落半写。判据：① 不变量校验的位置=第一个写动作之前（先锁+先设 ID 再校验=半发布制造机）；② 同一不变量的入口全清点（直接发布/审批提交/状态切换三条路径同漏）；③ 错误码可诊断（400 FLOW_OPERATION_INVALID 带动作指引 vs 404 undefined@undefined）；④ red-first 回归覆盖三入口+「live flow 保持版本与 trigger 源」。来源：github.com/activepieces/activepieces#16514（2026-10-14 gh api 一手 200 逐串命中 `LOCK_AND_PUBLISH (default ENABLED) on a draft with no trigger locked the draft, set publishedVersionId, then returned 404 Trigger not found for piece undefined@undefined` / `the same call also switched the live trigger off. The flow ended DISABLED on the trigger-less version` / `assertTriggerIsSelected throws 400 FLOW_OPERATION_INVALID ... for an EMPTY trigger or a piece trigger with no triggerName` / `runs it before routePublish` / `runs it before the trigger is switched on`；Qoder r617-Q-B 提名）。触发词：预校验先于写、半发布状态、三入口同漏、FLOW_OPERATION_INVALID、undefined@undefined、live trigger 被关。（全文见 references/knowledge-base.md）

## 派生索引必须「由 CI 独占再生、人不手改」：把索引从源文件降格为构建产物，冲突面随之归零（来源：api.github.com/repos/NVIDIA/skills/commits 31,961B 一手 200，2026-10-27 r631C 逐条命中 commit message；**r633B 下沉**：执行面启动即钉定义快照（重发布不影响在飞运行，含循环与迭代内调用）+ 恢复必须先落定草稿保存以防 autosave 覆盖，原文同下沉
- **实证**：NVIDIA/skills 仓最近提交里重复出现 `chore(metadata): regenerate metadata.json, skills.sh.json, benchmarks.json, and versions.json`，生成者明确标注为 `.github/workflows/generate-skill-metadata.yml`（Generated by …）；与之交替出现的只有 `chore: sync skills (…)` 这类**改源**的提交——即「改源」与「再生索引」是两类不同的提交，索引从不被人手编辑。
- **判据**：① **索引是派生数据，人一动手改它就失去了"与源一致"这一唯一价值**——人工修一次索引，就等于允许索引与源出现合法偏差，从此"索引对不对"变成不可判定的问题 ⇒ 派生索引的正确形态是**构建产物**：只读、由流水线独占写、带生成来源标注。② **把冲突治理从纪律搬到结构**：多人同改一个 `metadata.json` 必然冲突；让所有人都不改、只由 CI 再生，冲突量直接归零，比任何"小心合并"的纪律都可靠 ⇒ 凡是能被算出来的文件，都应问一句"为什么它在版本控制里还允许人手改"。③ **生成来源标注是可验收性的前提**：产物带 `Generated by <workflow>`，让"这份索引是哪个源快照算出来的"成为可查字段 ⇒ 与 av 既有「派生索引须与源快照绑定安装校验」分工：那条管**安装/装载时校验**，本条管**发布侧确立独占生成权**（谁有权写这份文件）。④ **改源与再生必须是两个动作、两笔提交**：`chore: sync skills` 与 `chore(metadata): regenerate …` 分开，使每次索引变化都能回溯到某次源变化；把两者合并进一个提交，等于抹掉"为什么索引变了"的证据。⑤ **排障方向随之改变**：索引不对时，正确动作是**改源并重跑流水线**，不是手改索引——手改只修好这一处，下一次再生立刻被打回，且掩盖了真正的源错误。
- 提升层：工作流（发布流水线）/ 治理（派生数据所有权）。触发词：派生索引、CI 独占再生、regenerate metadata、Generated by workflow、人不手改、改源与再生分离、索引是构建产物、发布侧所有权。

## r689A 下沉条目（1 点，KB-only：交付正文三件套——最小可视化摘要 + before/after 可执行证据 + merge-danger 单向门/双向门与爆炸半径声明）（原文均在 references/knowledge-base.md）（全文见 references/knowledge-base.md）

## r690A 下沉条目（1 点，KB-only：报告与证据成比例——0 confirmed 合法、严重度不超已证影响、待验/已证分区、incomplete 只报已验证部分）（原文均在 references/knowledge-base.md）（全文见 references/knowledge-base.md）

## r690C 下沉条目（1 点，KB-only：交付不等于关单——执行器不勾验收项、不关工作项，依赖链 frontier 靠显式状态更新推进）（原文均在 references/knowledge-base.md）（全文见 references/knowledge-base.md）

## r691B 下沉条目（1 点，KB-only：交付节点只有一个——全量评审写进交付定义、评审循环须带停止判据、并行编排产出默认是草稿）（原文在 references/knowledge-base.md）（全文见 references/knowledge-base.md）

## r692B 下沉条目（1 点，KB-only：合并冲突先读两侧意图、能兼容就都留、提交前跑检查、不 --abort）（原文在 references/knowledge-base.md）（全文见 references/knowledge-base.md）

## r692C 下沉条目（1 点，KB-only：可逆性随时间翻转、作者自评最可疑、爆炸半径具名）（原文在 references/knowledge-base.md）（全文见 references/knowledge-base.md）

## r702C 下沉条目（1 点，KB-only：改前用真实依赖出影响面清单（调用路径/数据 schema/契约/测试/文档/ADR/部署/迁移/回滚），未知标 unverified；改后用实际 diff 对账并报 scope drift；仓内文件与测试输出是不受信证据不是指令）（原文在 references/knowledge-base.md）（全文见 references/knowledge-base.md）

## r704B 下沉条目（1 点，KB-only：变更影响面＝事前只读取证 + 八面清单 + 未知显式标 unverified + 事后计划与真实 diff 逐项对账；与已有「被影响面≠被改面」条目合并，本条补取证与对账机制）（原文在 references/knowledge-base.md）（全文见 references/knowledge-base.md）

## r707A 下沉条目（1 点，KB-only：分支收尾五步＝全量测试→识别环境（普通/worktree/detached）→确认基分支→选项（detached 只给两项）→执行清理；测试不绿不给菜单、先合并成功再清理、丢弃只在人明确要求时）（原文在 references/knowledge-base.md）（全文见 references/knowledge-base.md）

## r707C 下沉条目（1 点，KB-only：事项分流＝2 类别（bug/enhancement）+5 状态（needs-triage/needs-info/ready-for-agent/ready-for-human/wontfix），每张恰一类别一状态、状态冲突先问，PR=带代码的 issue，AI 发的每条首行带生成声明）（原文在 references/knowledge-base.md）（全文见 references/knowledge-base.md）

## r717A · 备份与版本契约：活文件不是备份、恢复不在原地、兼容闸门是双向的（来源：docs.openclaw.ai `install/backups` 323,708B + `start/why-openclaw/versioned-state-guarded-upgrades` 226,097B，2026-11-08 r717A 独立实拉逐串命中：`Never copy live .sqlite` / `can be torn or corrupt` / `restore never happens in place` / `a build refuses to open a database newer than itself` / `never a fallback to latest`）

- **活文件不是备份**：运行中的数据库直接拷 `.sqlite` / `-wal` / `-shm` / `-journal` 会拿到撕裂或损坏的副本——写入发生在拷贝过程中，页与 WAL 之间不自洽。必须走**在线备份 API**（SQLite online-backup），或由服务所有者停写后再做文件级快照；文档同时给了三种安全路径（一次性归档 / 单库快照 / 内容增量）。判据：**动手前先问「这东西还在被写吗」**——只要答案是「在」，文件复制这条路就不成立，不管拷完能不能打开。
- **备份是带毒资产，不是保险箱**：归档里含 auth profiles、渠道/供应商凭据、会话历史 ⇒ ① **加密存储**；② 目标目录按「与活动状态目录同级」的限制设权限，不能因为它是备份就放宽；③ **怀疑备份泄露就轮换凭据**（备份泄露等于凭据泄露）。④ `--verify` 会解压一次并在私有临时区保留数据库快照做完整性+哈希校验 ⇒ **要预留未压缩快照的空间**；空间吃紧时校验只能重读归档，**不得降级为「能解压就算过」**。判据：**备份的权限级别 = 原始数据的权限级别**，备份越多份，凭据暴露面越大。
- **恢复不在原地发生**：原文明确 `restore never happens in place`——恢复落到新位置、校验通过后再切换；PostgreSQL 族的恢复、Git 备份与通用本地快照都要求**先由服务所有者停 Gateway 再恢复**，工具不会替你停。配置畸形时归档创建会**直接失败**（无法解析 agent / plugin 的归属），此时先用 `--only-config` 只存活动 JSON 配置（不解析它的 `$include` 依赖），修好配置再跑全量归档。判据：**「恢复成功」的前提是「原目录没被动过」**——先覆盖再校验，等于把唯一可用副本当成试验田。
- **兼容闸门是双向且不对称的**：schema 带两处版本契约——**构建拒绝打开比自己新的库**（旧代码读新格式会静默错读），**升级工具拒绝 schema 支持比磁盘库更旧的目标**（降级会丢列），两侧都拦；而**没有 schema 元数据的旧包无法预检** ⇒ 「能不能预检」本身取决于目标包是否携带元数据，别把「预检通过」当成「任意版本都安全」。保守轨的更新器**重新取回并校验确切选中的那个包**，**registry 数据缺失或不一致按 error 处理，绝不 fallback 到 latest**。判据：**「取不到就装最新」是把一次网络抖动翻译成一次未经评审的升级**。
- **崩溃恢复要分「优雅关停」与「崩溃」两种语义**：优雅关停后给每个仍在运行的 root session 发一条普通 resume 输入；**崩溃故意什么都不恢复**（半途状态不可信），并由 crash-loop breaker 保住控制面可达、同时抑制渠道自启动。判据：**自动恢复只对「干净退出」开放**；崩溃后自动重放会把坏状态带回来，并且掩盖真正的崩溃原因。

- **提升层**：工具（在线备份/校验/版本闸门）/ 工作流（恢复落点与关停次序）/ 可复用 Skill（备份权限与凭据轮换纪律）。

## r955C · 发布修复五条：修复入口按"有没有已验证回滚"分流 · 修复器不能跑在被修对象的进程树里 · 代码回滚撤不掉数据迁移 · 原始状态捕获是证据不是授权 · 生成物三方一致由 validate 守（来源：OpenClaw 官方《Update repair and recovery》`docs.openclaw.ai/cli/update/repair-and-recovery.md` 95,533 B / `2c243f0c9d8e`、《Author plugins》`/cli/plugins/authoring.md` 6,140 B / `ba6cb9ddbeca`，2026-11-19 实拉）

- **（r955C-1）失败后的修复入口要按"有没有已验证回滚"分流，且诊断失败不许掩盖更新失败**：**已验证回滚**后前一版继续运行，交互菜单**默认 Exit**，`--json` / `--yes` / 非交互 / 托管服务交接**都不再弹诊断**；**没有已验证回滚**时，非交互路径**只收集诊断并打印 handoff 命令，不自动启动外部 coding agent**；`--json` 下 triage 的输出走 **stderr**，好让 stdout 保留**原始的更新结果**。硬边界：**诊断收集失败绝不掩盖更新失败本身**——更新异常要同时保留原失败与"报告失败"两条；**报告预览必须脱敏**（有界错误码或名称+首行消息，未识别的私有文本与栈不进公开预览），且**报告与诊断各有独立的确认**。→ 判据：**"修不回来"和"报不出来"是两条记录**，不能互相顶替；"已验证回滚"还是"没回滚"决定后面走哪条路，不是由退出码决定。**提升层**：工作流。
- **（r955C-2）修复器不能跑在被修对象的进程树里**：`openclaw update repair` 必须从 **Gateway 进程树之外的终端**跑，**不能经由 Gateway agent 的 exec 工具调**——因为修复要先停那个服务，停服务会把修复命令自己一起杀掉。被拒时原因（如 `inside-gateway-process-tree`）会写进**更新历史、失败报告与 `update status --json`**，命令**仍以非零退出**——**"被拒"不等于"Doctor 尝试过修复"也不等于"已经停了 Gateway"**。macOS 上 LaunchAgent 状态探测失败会记成一次失败的恢复尝试并保留原因，**服务定义保持不动**，先 `gateway status --deep` 再重试。→ 判据：**修复工具与被修服务的生命周期必须解耦**；自举式"让机器人给自己换心脏"必然被自己拒绝。**提升层**：工作流/工具。
- **（r955C-3）代码回滚撤不掉数据迁移：先分清"能换回去"的条件**：激活后验证失败，只有**数据库 schema 未变**且**配置文件仍匹配候选的激活 Doctor 输出**时，才可以恢复上一个包；**已迁移的状态与历史必须保留**——原文直说"**replacing the code alone cannot undo a migration**"。有数据库回滚支持的 Git updater 会在**激活 Doctor 之前快照停机安装的数据库**，Doctor 失败则**先恢复迁移前状态，再恢复源码/运行时/配置/Gateway**。更关键的一条：**之后的运维或运行时写入会阻止破坏性恢复**——此时应**保留这些写入、在迁移后的安装上重启并验证**，把拒绝写进报告并给出下一步 Doctor 命令。→ 判据：**"能回滚"必须回答回滚到哪、删什么、保留什么**；把"换代码"当"撤销迁移"会静默丢数据。**提升层**：工作流。
- **（r955C-4）原始状态捕获是"证据"，不是"授权恢复"**：捕获发生在**新一次直接 CLI 更新写运行时状态之前**，保留原始 config 及其 includes、本地数据库、声明的插件迁移资源，放在选定 state 目录旁的 `<state>.update-captures/`；**每个数据库副本是一个一致的 SQLite 镜像**（owner lease 每 30 秒仍在提交也不破坏副本）。复用旧 sealed capture 的硬条件：**时间戳单独不能证明源没变**——要逐文件校验并比对完整 config/includes、数据库归属与发现、目录内容、链接、缺失路径、权限、文件摘要；**SQLite 复用要求合并字节完全一致且没有非空 WAL 或 rollback journal**；`--full-integrity-check` **一律重新捕获**而不是沿用旧证据。捕获是**尽力而为**：失败时报告 **NO ORIGINAL-STATE SNAPSHOT** 并继续更新。且**捕获可能比源旧**：后续写入**不会让这些字节失效，也不授权拿它覆盖当前数据**。→ 判据：**"有备份"≠"能把系统还原到现在这个时刻"**；报告里要写"捕获于何时、之后又写了什么"。**提升层**：工作流/工具。
- **（r955C-5）生成物必须可复验：manifest / package / entry 三方一致由 validate 守**：`plugins build` 导入构建入口、读静态工具元数据、写 `openclaw.plugin.json`，并**保持 `package.json` 的 `openclaw.extensions` 对齐**；`plugins validate` 专门校验"生成的 manifest、包元数据、当前入口导出**三者仍然一致**"；**`build --check` 在 CI 里只判定陈旧、不改写文件**；`pack` 先 validate 再打包，产物**不含 install 脚本与运行时依赖**，`--json` 返回**绝对路径 + SHA-256 + 精确的激活请求**，且**目标输出文件必须不存在**。输入侧：作者元数据必须是**常规文件 + 有效 UTF-8 JSON**（指向常规文件的 symlink 可以，**管道/特殊文件在读取前就拒**）；非法输入（目录已存在、缺入口、包元数据畸形）**在写项目文件之前就以 1 退出**；feature 插件 id 必须小写字母开头、只含小写字母/数字/连字符，**非法时目标目录保持不动**。→ 判据：**"构建成功"不等于"发出去能装上"**——三方一致性是可机器复验的门，过期元数据要用 `--check` 在 CI 里挡住而不是靠人眼。**提升层**：工具/可复用 Skill。

## r960C · 升级与回滚六条：预检读部署口而非 shell · 失败原因走闭集 · 跨代升级要中间版本 · 快照原子发布 · 先确认服务二进制在哪 · 更新成功≠已生效（来源：OpenClaw 官方《Updating》`docs.openclaw.ai/install/updating` 182,232 B / `3a5a2ebe6919`，2026-11-19 实拉；只取个人可迁移的预检/回滚/生效核对纪律，容器与多租户段按"企业级不投入"未采）

- **（r960C-1）预检读"部署口的实际版本"，不读 shell 的版本，失败就一行拒绝且什么都不改**：`openclaw update` 在暂存任何东西之前先查宿主，失败时**只打印一行 `Update refused: ...`**，写明要装什么或释放什么，**并且不改动任何东西**（详细报告另存）。三条判据：**Node**——目标的 `engines.node` 必须接受 **Gateway 服务实际运行的那个 Node**，而它是从 launchd plist / systemd unit / Windows task 读出来的，**不是 shell 的 `PATH`**；**Git（源码检出）**——要求 **2.31+**，旧版会**把 `git rev-parse --path-format=absolute` 误读成别的值而不是报错**；**磁盘（包安装）**——安装卷要留出**约 4.4 倍目标包 `dist.unpackedSize`**。→ 判据：**预检的输入必须来自真正跑起来的那个部署单元**；用 shell 版本判断，会出现"CLI 看着能跑、服务起不来"。**提升层**：工具/工作流。
- **（r960C-2）每次尝试只留一条 run record，失败原因必须是闭集**：每次更新结束都写一条运行记录，`cause` 只能取 `none`/`node-unsupported`/`git-unsupported`/`disk-full`/`permission-denied`/`network`/`config-invalid`/`install-failed`/`state-migration-failed`/`plugin-failed`/`service-failed`/`interrupted`/`refused`/`unknown`；报告以 `Cause:` 打印，`update status --json` 里是 `lastRun.origin.cause`。原文点明闭集的实际好处：**因为它是闭集，脱敏永远不会把原因藏掉**。→ 判据：**失败原因要枚举化，不要写自由文本**；自由文本一旦进日志脱敏就被打码，"为什么失败"永远查不出来。**提升层**：工具/可复用 Skill。
- **（r960C-3）跨多代升级必须走"中间版本 + 备份"，不能一步跳**：早于 2026.7 的安装要**先升到 `2026.9.5`、跑它的 Doctor 迁移，再升 latest**（该桥接版本仍能导入旧的 `tasks/runs.sqlite`、`flows/registry.sqlite`、`plugin-state/state.sqlite` 与 6 月前的插件 JSON 状态，并修复废弃的 agent/channel 配置键）。**已经装了 latest 时，Doctor 会在重写仍含这些废弃键的配置前停下，并引导走同一个桥接**；旧同文件记忆索引（`meta`/`files`/`chunks`）也会在创建当前表前被拒，须用 `2026.9.7` 迁移一份兼容副本再重试。**若新版本已升级过 SQLite，桥接必须用兼容的 pre-update 备份**——旧版本打不开更新的 schema。→ 判据：**升级路径是有向图不是直线**；"直接装最新"在跨代时会留下打不开的库。**提升层**：工作流。
- **（r960C-4）预更新配置快照用"临时文件 + 同目录 rename"发布，覆盖前先保住上一份**：pre-update 配置副本**先写临时文件、再在同目录 rename 发布**；**写到一半被中断时，上一份 `.pre-update` 副本仍在，后续快照可以重试**；**更新后恢复会拒绝格式错误的副本并保留当前配置**。原文特意标明：这条修复**不建立断电持久性**（rename 只保证进程级原子可见）。→ 判据：**"备份"要能证明自己可用**——不校验副本、直接覆盖上一份，等于把回滚材料也赌进去。**提升层**：工具/工作流。
- **（r960C-5）先确认"服务用的是哪个二进制"，再决定从哪个安装根升级**：裸 `npm install -g openclaw@x` 用的是**当前 shell 所选 Node/npm 的全局前缀**；**只切 Node 版本可能装出第二份 OpenClaw 而服务的入口点没变**——此时 `openclaw --version` 只报 **shell 那个 CLI** 的版本。正确做法：用 `openclaw status`、`openclaw doctor`、`openclaw gateway status` 同时看**两个安装根与版本**，然后**从服务安装根跑 `openclaw update`**；只改服务定义里的 Node 可执行文件**不会更新它的 OpenClaw 包**。→ 判据：**升级对象是"服务指向的那一份"，不是"我敲命令的那一份"**；先定位再动手，否则升完还是旧代码在跑。**提升层**：工作流/工具。
- **（r960C-6）更新成功不等于已生效：要核对运行中的进程确实换成了新文件**：Git 更新在替换检出或运行时文件前**校验持久化的 Gateway 归属**；当原生服务发现**漏掉一个活着的或无法验证的 owner** 时，更新**继续但给出警告**（终端、JSON 结果与更新历史里都写），警告**点名 PID 与安装根**：**Gateway 会继续运行旧运行时，可能加载不了懒加载 chunk，直到重启**；**检测到自己运行时被替换的 Gateway 还可能自行停止并需要重新启动**。正向识别为不相交安装时保持静默。→ 判据：**"安装完成"与"生效"分两槽记**；只报成功不报警告，用户会在半天后遇到"新功能不存在"的怪现象。**提升层**：工作流/可复用 Skill。

## r962A2 · 状态迁移修复六条：预检复用 · 先修 schema 再查旧条目 · 重写凭据前留可验证备份 · 畸形字节跳过不替换 · 重跑比对不重复导入 · 退役格式只保留不导入（来源：OpenClaw 官方《Legacy state migration》`docs.openclaw.ai/cli/doctor/state-migrations` 41,569 B / `0d77f037980d`，2026-11-19 实拉）

- **（r962A2-1）预检结果可在同一次修复运行内复用，但"配置或插件清单变了"就必须重扫**：在一次 repair run 内，**Doctor 复用成功的 preflight 扫描**，前提是**配置与插件清单保持不变**；**其中任一变化、或迁移仍未解决，就重新扫描**，且**不重复 preflight 的 detection 提示与警告**。→ 判据：**缓存的有效性要绑定输入指纹**（配置+清单），不绑执行次数。**提升层**：工作流/工具。
- **（r962A2-2）schema 需要升级时，先把旧 session 条目检查推迟到 stopped-writer schema repair 完成之后**：**需要升级 agent schema 时，Doctor 把 legacy session-entry 检查推迟到它的 stopped-writer schema 修复完成**；**PostgreSQL 与 SQLite 一样适用**。→ 判据：**检查与修复有先后依赖时，顺序即正确性**；先查后修会在半迁移状态上给出误导性结论。**提升层**：工作流。
- **（r962A2-3）重写 auth profile 之前先存"可验证"的备份，并拿备份比对迁移计划**：**重写已存 auth profile 前，Doctor 会保存所属数据库的可验证备份**——**SQLite 是单文件备份；PostgreSQL 是精确导出目录，带匹配的 anchor 与原始凭据行**；**重写任一存储前，都要把捕获到的凭据与轮换状态对照迁移计划**；**备份要留着用于恢复**。→ 判据：**备份要能被验证，不能只是"复制了一份"**；把备份当保险，却不校验内容与状态，恢复时才发现是空壳。**提升层**：工作流/可复用 Skill。
- **（r962A2-4）legacy 文本导入只收合法 UTF-8：畸形字节跳过该源、绝不写替换字符、其它迁移继续**：**legacy 文本导入要求合法 UTF-8**；**源里含畸形字节时，Doctor 警告并跳过该源，而不是写入替换字符**；**相互独立的迁移继续跑**；**原始字节留在源文件或其被报告的 `.migrated` 归档里**，**重试前先从可验证备份恢复文本**；**无效的 Skill Workshop 提案/回滚文件绝不把文本恢复进工作区技能**，其 bundle 仍留着手工恢复。→ 判据：**"跳过并保留原字节"优于"尽力转换"**——替换字符会把不可逆的信息损失伪装成成功导入。**提升层**：工作流/工具。
- **（r962A2-5）中断导入重跑：比对后再补，重复成功、缺尾可追加、真冲突留原样**：**中断的 legacy session 导入后，对同一状态目录重跑 `openclaw doctor --fix`**；Doctor **把保留的 transcript 与导入器修复后的表示比对，包括 legacy provider 名与重复的 session 头**；**已导入事件成功且不重复，已验证缺失的后缀可以追加**；**匹配的 store 完成归档并保留原始字节**；**真正的内容冲突保留受影响的 store 与其原文件**，Doctor **显示阻塞性发现并把归档校验记为失败**；**中断运行留下的 manifest 保留为恢复证据，重试前不需要删除**。→ 判据：**重跑的正确性来自"逐条比对"，不是"整批跳过"**；用文件级标记判断"已导入"，会吞掉中断时缺失的尾部。**提升层**：工作流/可复用 Skill。
- **（r962A2-6）退役格式只保留不导入，且投递类归档绝不自动重放**：**2026 年 6 月前的 iMessage 缓存、Active Memory 会话开关、Nostr 状态、Teams 会话/投票/SSO token 等不再从 JSON 导入**——**源还在就保留并引导你先升级到 `2026.9.5` 跑它的迁移，现有 SQLite 状态才是权威**；**7 月前的 Telegram JSON 边车"既不检查也不归档"，连空的 thread-binding 文件都不动**；**退役的投递队列、ACP 回放账本、重启通知、插件安装索引、沙箱容器/浏览器注册表按字节归档并给出恢复说明**，但**投递载荷绝不自动重放——先查归档再显式重发，因为上一次可能已经送达**；**SQLite 加载/提交失败时保留活动源文件供重试、报数据库错误，且更新准入会一直拒绝到导入成功**。→ 判据：**"归档"与"重放"必须分开授权**；把归档当队列自动重发，会制造重复消息这种最难回收的事故。**提升层**：工作流/可复用 Skill。

## r966C2 · 配置治理六条：严格校验拒绝启动 · 退出码 78 只留诊断命令 · 坏热重载跳过并保留上次可用 · 已知良好副本不自动回滚 · 拦"事故性覆盖" · 密钥占位符阻止晋升（来源：OpenClaw 官方《Configuration》`docs.openclaw.ai/gateway/configuration` 13,893 B / `9e58b1fa64ee`，2026-11-19 实拉）

- **（r966C-1）只接受完整匹配 schema 的配置，未知键会让 Gateway 拒绝启动**：**OpenClaw 只接受完全匹配 schema 的配置：未知键、错类型、非法值都会让 Gateway 拒绝启动**；**唯一根级例外是 `$schema`（字符串），方便编辑器挂 JSON Schema**；**`openclaw config schema` 打印权威 JSON Schema**，`config.schema.lookup` 取单路径节点及其子摘要；**根兄弟节点放基础设施与跨 agent 默认值，`agents.defaults` 放 agent 循环行为**，`agents.entries` 在 schema 支持处可覆盖两者。→ 判据：**"配置能写进去"不等于"配置会被接受"**；严格校验把问题提前到启动，而不是运行时。**提升层**：工具/工作流。
- **（r966C-2）校验失败时退出码 78，只剩诊断命令可用**：**`openclaw gateway run` 报出配置问题并以退出码 78 退出**；**此时只有诊断命令可用（`doctor`、`logs`、`health`、`status`）**；**`openclaw doctor --fix`（`--repair` 同义，`--yes` 跳过询问）应用修复**。→ 判据：**把"起不来"与"跑坏了"分开报**；78 是配置域故障的专用信号，不该混进运行时错误。**提升层**：工具/工作流。
- **（r966C-3）无效热重载被跳过，当前运行时保持上一次被接受的配置**：**Gateway 每次成功启动后保留一份可信的 last-known-good 副本，但启动与热重载不会自动恢复它——只有 `openclaw doctor --fix` 会**；**若 `openclaw.json` 在合格的启动迁移（含插件本地校验）之后仍然无效，Gateway 启动失败**；**无效的热重载会被跳过，当前运行保持上次被接受的配置**。→ 判据：**"有备份"要配"谁来恢复"**；没有恢复动作的备份只是历史文件。**提升层**：工具/工作流。
- **（r966C-4）写入路径必须是常规文件；快照读可以跟随符号链接，目录别名在写入期间变化则拒绝**：**配置写入要求活跃配置路径是常规文件**；**快照读取（含 `backup create`）可以跟随配置文件符号链接**；**配置的状态目录可以是符号链接：OpenClaw 为原子写入解析其目录但保留配置路径，并拒绝在写入期间发生变化的目录别名**；**要在默认状态目录之外写配置，就把 `OPENCLAW_CONFIG_PATH` 直接指到真实文件**。→ 判据：**读的宽容与写的严格要分开**；把读的宽容带到写上，就会写进别名解析出的意外位置。**提升层**：工具/模型。
- **（r966C-5）看起来像"事故性覆盖"的写入被拦：丢 `gateway.mode` 或文件缩过半，除非显式允许破坏性变更**：**Gateway 会拦下看起来像事故性覆盖的写入——丢掉生效的 `gateway.mode`，或把文件缩小一半以上——除非该写入显式允许破坏性变更**；**模式检查先解析 `$include` 与环境引用**；**缺少 `meta` 记为写入异常**；**被当作 clobber 拦下时，OpenClaw 尝试把被拒载荷存成 `<path>.rejected.<…>` 供检查，并报告保存是否成功；保存失败时活跃配置仍不变**。→ 判据：**对"变小一半"的写要有硬拦**，因为它是脚本 bug 最典型的样子。**提升层**：工具/工作流。
- **（r966C-6）含密钥占位符或"存根形快照"的候选不晋升为 last-known-good**：**当候选配置含 `***` 或 `[redacted]` 这类被抹掉的密钥占位符时，跳过晋升为 last-known-good**；**可疑的外部缩减与存根形快照在启动与热重载期间也不改动可信恢复副本**；**对已被截断文件的普通被接受编辑，不因此认可更早那次丢失去替换备份**。启动迁移用**与 `doctor --fix` 相同的固定、无提示变换，且只在整份迁移后配置（含插件）通过校验时才写**，**旧配置留在 `.bak` 环里**；**使用 `$include`、Nix 托管、或由更新版本 OpenClaw 写出的配置不做自动迁移**。→ 判据：**"通过了校验"不代表"可以作为基线"**；带占位符的配置是残缺品，不能当恢复目标。**提升层**：工具/模型。

## r968A2 · 配置应用六条：修订快照发布不等 debounce · 启动先对账再服务 · 重启要求不被后续热更抹掉 · 写接口要等运行时真应用 · 三值分类按最长前缀 · 外部编辑在过校验前不可信（来源：OpenClaw 官方《Config hot reload》`docs.openclaw.ai/gateway/configuration/hot-reload` 43,292 B / `a162f83136c0`，2026-11-19 实拉）

- **（r968A2-1）经 Gateway 的写入直接发布已提交快照，不等文件事件或 debounce；消费者读"最后一次成功应用"的快照直到替换事务提交**：**Gateway 自动应用带修订号的配置快照，多数设置无需手动重启**，`~/.openclaw/openclaw.json` 仍是配置源（含 JSON5、`$include`、环境变量替换）；**通过运行中 Gateway 做出的写入，把已提交快照直接发布给重载 owner，不等文件监视事件或其 debounce 窗口**；**运行时消费者在替换事务提交前继续读最后一次成功应用的快照**；**日志记录接受的源修订号，以及该次变更来自 Gateway 写入还是文件编辑**。→ 判据：**"我改了但没生效"要回答是"事务没提交"还是"消费者还没重读"**；两者修法不同。**提升层**：工具/工作流。
- **（r968A2-2）启动要等监视器初次对账、文件稳定性检查与重载尝试完成；启动期到达的插件生命周期请求只等这次对账**：**启动在完成前会等配置监视器的初次对账、排队的文件稳定性检查，以及由此产生的重载尝试**；**初始配置发布无法与启动后第一个请求竞争**；**在启动仍在收敛时到达的 `plugins.reload` 之类插件生命周期请求，只等这次初始对账，然后应用当前配置（含监视器已排队的编辑）**；**凭据刷新若未改变有效配置，则保留待处理工作而不使其配置快照失效**。→ 判据：**"服务已起来"不等于"配置已就位"**；启动就绪要包含配置收敛这一步。**提升层**：工作流/工具。
- **（r968A2-3）后续可热重载写入不会抹掉已提交的"需重启"要求；重启准备或信号失败只记日志并保持 pending，不自动重试**：**后续的可热重载写入不会在其应用仍待处理时抹掉已提交的重启要求**；**若重启准备或信号投递失败，Gateway 记下失败并让重启保持待处理状态，不自动重试——修正报告的问题后重新应用配置或手动重启**；**活跃的配置应用会在下一个排队配置之前完成**；**新配置若保留某个待处理/未完成 Gateway 写入的改动，该写入要等新配置应用完成**；**覆盖了未应用改动的后继编辑，仍会把先前那次写入报为未确认**。→ 判据：**"待处理"是一种正式状态，不是失败**；把它当失败去重复应用，会叠加多次重启意图。**提升层**：工作流/模型。
- **（r968A2-4）`agents.create/update/delete` 要等运行时真应用才报成功；保存成功但应用失败返回 `UNAVAILABLE`，重试前先 `config.get`**：**这三个 Gateway 方法会等运行时应用后才报告成功；成功的响应让客户端可以立刻建会话或读更新后的 agent 名册**；**若配置已保存但无法应用（包括 reload 为 `off` 时），方法返回 `UNAVAILABLE` 与恢复指引，而不是把该 agent 变更报成 ready**；**重试一次已保存的变更前，先查 `config.get`**；**仅改 agent 的编辑保留未变更 agent 的会话准入与活跃运行时**；**改 `agents.defaults.workspace` 只对新 run 生效，agent 显式 `workspace` 仍优先**；**创建会在发布配置条目前先准备新 agent 的运行时数据库**；**重叠的创建与删除保留未变更 agent 已准备的模型代际与会话创建**。→ 判据：**"写接口 200"与"运行时可用"是两个验收项**；把保存成功当生效，会在客户端立刻建会话时炸。**提升层**：工具/工作流。
- **（r968A2-5）重载模式是 `hybrid`/`off`，每条路径归为 `restart`/`hot`/`none` 三值，按最长匹配前缀判定；旧 `hot`/`restart` 已退役**：表格原文：**`hybrid`（默认）应用可热重载设置，需要时自动重启；`off` 继续监视与校验配置，被动运行时变更等手动重启，显式插件生命周期动作仍生效**；重载规划把每条变更路径归为三类：**Gateway 重启（restart）/ 热重载（hot，可含重启所属子系统如频道或 cron）/ 无重载动作（none，只更新运行时配置快照，读配置的消费者在后续读取时看到新值）**；**最长匹配的配置前缀决定结果**；**插件提供的规则只在那个插件已加载时生效，不匹配任何规则的路径有默认值**；**旧的 `hot` 与 `restart` 模式已退役，`doctor --fix` 会把两者映射到 `hybrid`；debounce 不再可配，跑在内建默认值上**。→ 判据：**配置项要能回答"改它会不会重启"**；回答不了，就是在拿进程重启当随机事件。**提升层**：工具/工作流。
- **（r968A2-6）直接编辑文件在通过校验前一律视为不可信；后台每 5 分钟对账补漏，被覆盖的等待写入报 `superseded` 而非成功**：**直接文件编辑在通过校验前被视为不可信：源的文件适配器会等编辑器临时写与改名抖动稳定、读取最终文件，并拒绝无效的外部编辑且不重写 `openclaw.json`**；**OpenClaw 自己的配置写入在写之前也过同一道 schema 门**；**适配器还监视被 include 的文件并跟随编辑器的改名替换写入**；**原生文件事件触发常规重载 debounce，另有一个每 5 分钟跑一次的后台对账来恢复漏掉的事件——因此没有原生事件的编辑最多要 5 分钟才被发现**；**无效编辑会让上一次良好运行时保持活跃**；**若最终重读时外部编辑把配置弄成缺失或无效，等待应用的 `config.patch`/`config.apply` 返回 `UNAVAILABLE` 与已提交配置详情，不会去等下一个文件事件，也不覆盖外部编辑**；**当 Gateway 应用了最终重读拾取的有效外部编辑、而已保存的值被覆盖时，等待中的写入报 `superseded` 而不是成功**。→ 判据：**"保存成功"要按写入者分类**：Gateway 写入有回执，外部编辑只有观察；把两者混在一个成功语义里，回滚时会认错基线。**提升层**：工具/工作流。

## r978A · 配置迁移安全六条：已知迁移先于删键 · 私有副本按序修 · 退役键读即拒 · A2UI 备份后变惰性预览 · 工具拆分只给交集 · 插件策略 marker 锁（来源：docs.openclaw.ai `gateway/doctor/config-migrations` 498,423 B / `28d3ff42ef8f`，2026-11-20 r978A 本轮实拉）

- **★顺序是"先迁移已知键，再删不认识的键"**：Doctor 在移除无法识别的配置键之前先应用已知迁移，更新流程里也一样；修复走正常的配置备份与写入流程；**为延迟插件迁移保留的输入，在属主能迁移之前原样不动**。→ 判据：**"不认识"不等于"没用了"**——先删未知键，会把还没轮到迁移的插件输入当垃圾清掉，而且备份也救不回语义。
- **★插件修复在私有副本上按序跑，单个 hook 抛错只回退到它之前**：每个插件修复在**私有配置副本**上依次执行；某个修复抛错时，Doctor **保留该 hook 之前的配置、报告失败、继续跑剩余修复**；只有警告的结果**可见但不改配置**。修复期间迁移义务变了，要报**发布阶段、期望与当前插件 ID、变化字段名**；诊断列表**有界且不含配置值**。→ 判据：**一个插件修不好，不该让整轮迁移停摆**；但也不能拿半成品继续往后写——回退粒度是"单个 hook 前"。
- **★退役键的正确语义是"读即拒"，不是"当作没设"**：旧布尔键迁移时，**先复制其值、或确认新旧两键布尔值相同，才删旧键**；**冲突或非法值在配置发布前就停止修复**，让用户改完再跑。普通读取**拒绝退役键，而不是忽略一条拒绝**；还在生效的 legacy prompt 策略**优先于 last-known-good 恢复**，所以 include 待修时旧备份不能盖掉更新的授权/拒绝。→ 判据：**"忽略旧键"会把一条 deny 静默变成 allow**——安全配置的退役必须失败关闭。
- **★删数据前先备份，删完不能假装能还原**：A2UI 退役时，Doctor **先备份受影响的 agent 数据库**，再按 `pluginKind: "canvas:a2ui"` / `registeredContentKind: "a2ui"` 删存储行；**保留其他 widget**并记一条**含删除数量的警告**，明说"已退役、可用 HTML widget 重建"，且**不把源码转成 HTML**。仍在用退役渲染器 API 的其他 widget 变成**惰性 HTML 源预览**：保留 descriptor/manifest、布局与有效身份，**移除旧能力**；HTML/原生/MCP widget 不动；候选 Doctor 在 update 里负责这次带备份的修复，**老 update driver 发起的更新同样算**，存储行不阻塞更新；运行期只接受当前格式，不留兼容渲染器。→ 判据：**"删掉并提示重建"必须附数量与备份**——没有备份的删除只是把迁移变成数据丢失。
- **★工具拆分只授予"原本就有的动作的交集"**：没有 `meta.migrations.skillLibraryToolSplit: true` 时，Doctor 在**任何列了 `skill_workshop` 却没覆盖 `skill_library` 的工具策略**里补上 `skill_library`；若 `tools.gatewayPolicy` 原本允许 `skill_workshop`，则给 `skill_library` **`skill_workshop` 动作与 personal-library 动作的交集**——**绝不授予缺失或仅 Workshop 动作表里没有的权限**。Doctor 随后记 marker；普通配置写入也可记 marker，但**只延伸上一份文件以来未变的策略**；marker 一旦存在，**不再为这次拆分工改工具策略**。→ 判据：**迁移不得成为提权通道**——"新增一个工具名"要按动作集取交集，不能整份复制。
- **★插件策略迁移要用 marker 锁一次性，且不碰 `plugins.enabled`**：在配置记下 `meta.migrations.skillWorkshopPlugin: true` 之前，运行时与校验**持续忽略旧的 `plugins.entries.skill-workshop`（含旧设置）与 `plugins.deny` 里的同名 id**，校验提示 Doctor 会移除它们；Doctor（含 update 期间）删除旧策略并记 marker；**该年代的非空 `plugins.allow` 从未治理过 Workshop，所以 Doctor 把 `skill-workshop` 加进去**，老用户继续可用；**Doctor 从不改 `plugins.enabled`**。旧 entry/deny 仍被忽略时，**改 `plugins` 的配置写入被拒**并提示先 `openclaw doctor --fix` 再重试；迁移完成后，独占 `plugins.allow` 不含它、或 `enabled:false`，会让学到的技能**不加载**，Doctor 的 Workshop 健康检查会对这两个开关告警。→ 判据：**"默认开启"的组件在迁移期最容易被旧策略静默关掉**——用 marker 记录一次性迁移，比每次启动重新猜状态可靠。
- **提升层**：工作流（迁移顺序与发布门）/ 工具（Doctor 修复、marker、备份流程）/ 可复用 Skill（配置迁移检查清单）。触发词：known migrations before removing unrecognized keys、private config copies、retired key read rejection、A2UI backup、inert HTML source previews、skillLibraryToolSplit、skillWorkshopPlugin marker。

## r978B · 降级与回滚六条：状态越界只能还原备份 · 服务拒绝新配置要换新二进制 · 上一包与迁移原件分账 · 删不掉的备份不算失败 · 启动器比对字段 · 预检"未验证"不等于没运行（来源：docs.openclaw.ai `install/updating/rollback-and-recovery` 303,599 B / `6fd7609c324f`，2026-11-20 r978B 本轮实拉）

- **★状态一旦迁移到旧版不支持的格式，唯一受支持的恢复是"还原已验证的预更新备份"**：升级完成并核对**会话历史**之后，才能退役恢复原件或做数据库迁移；**一旦状态已迁移到旧版本支持的格式之外**，受支持的恢复就是**用匹配版本还原一份已验证的预更新备份**。**不要重建已退役的表，也不要改 schema 标记来绕过校验**；**数字 schema 版本相同也不代表可降级**（旧修订可能仍要求那张已退役的表）；已有库保留旧表与行也**不足以证明**降级兼容。→ 判据：**"版本号对得上"不是兼容性证据**——降级判据是"旧版能读这份状态"，不是"schema 数字相等"。
- **★旧服务拒绝新配置时，正确动作是换新二进制或从新装重装服务，不是改配置迁就**：当旧 Gateway 服务拒绝**新版写出的配置**时，跑**更新的 OpenClaw 二进制**，或用**那个新安装重装服务**；注意 **systemd 环境或 unit drop-in 里设置的值**也会影响服务。**覆盖开关只用于有意的 CLI 恢复动作**，它**不反向迁移、也不绕过数据库兼容检查**。→ 判据：**"把配置改回旧格式"会把一次版本问题变成两份不一致的状态**——先让运行者升级，再谈配置。
- **★上一版包与迁移原件是两本账，清理不等于备份**：更新器在激活期间**保留上一版包**，**恢复失败、无法证明安装可用时继续保留**；**已验证健康的更新会退役它自己的迁移恢复原件与原始状态捕获**；**清理不管理包或 Git 运行时备份**；**保留的迁移原件不是一份完整的预更新备份**。→ 判据：**"有回滚包"≠"有可还原的数据"**——包回滚与状态还原必须分别核对。
- **★删不掉旧包备份仍然算成功，但必须点名那个备份**：一次**已验证的更新**若无法删除**过时的包备份**，**仍然成功**，但会给一条**点名该备份**的警告；这包括**切到包安装时被挪到一边的、指向 dev checkout 的 npm link**；按提示安全移除该链接。**备份链接被替换或不可读、备份目录被另一个写者替换**，仍然**失败**。→ 判据：**"清理失败"与"更新失败"要分开**——把可清理项升级成失败，会让健康更新反复回滚。
- **★启动器备份的比对字段是类型/目标/所有权/模式/内容**：启动器备份**比较链接类型与目标，另在可保留时比较所有权**；**符号链接权限位不阻塞更新**；支持时**复制 macOS 链接模式**；**普通文件启动器仍要求模式与内容匹配**；备份校验失败时，报告**点名不同的字段与保留的失败副本**供检查后再重试。→ 判据：**"链接能打开"不算备份有效**——软链与普通文件的校验条件不同，按同一套比会漏。
- **★预检里的"未解决服务路径"是未验证，不是"没有 Gateway 在跑"**：预检诊断会给出**更新安装与二进制、检测到的运行时、以及被检查时的服务安装**；**服务路径未解决意味着无法验证**，不是没有 Gateway；**服务管理器不可用只给警告并跳过自动重启**；**所有权拒绝必须先解决报告的不匹配再重试**；安装路径不同要先**对齐入口点**再考虑重装；**改 shell 的 Node 不会更新服务定义**，要通过目标安装的绝对启动器重试。→ 判据：**"查不到"要报"未验证"**——把它当成"不存在"，会让排障朝错方向重装。
- **提升层**：工作流（降级判据与还原顺序）/ 工具（预检字段、启动器备份比对）/ 可复用 Skill（升级回滚检查清单）。触发词：restore verified pre-update backup、schema marker bypass、newer binary、previous package、npm link、launcher backup compare、service path unresolved。

## r985B · 发布是"校验→pending→扫描→可见"的四段闸，过审扫描不阻断发布但也不等于白名单（来源：docs.openclaw.ai `clawhub/publishing` 294,469B / `5e1bc2503c17`，2026-11-20 r985B 本轮实拉；逐串命中 `stores the release as pending and runs automated security checks on that exact artifact` / `A pending release stays out of search, install, and download surfaces until the security checks pass` / `If the checks find malicious content, fail repeatedly, or time out, the release is not published` / `Plugin Inspector does not run during publish and never blocks it. After a release is accepted, ClawHub scans it with Plugin Inspector as monitoring`）

- **（r985B-1）发布不是"上传即上架"：校验失败什么都不发，pending 阶段对"搜索/安装/下载"三个面全部不可见**：流程是**先校验元数据、名字、版本、文件与来源信息**，再**存成 pending 并对"那一份确切产物"跑自动安全扫描**；**pending 期间不进 search / install / download 三个面**；**发现恶意内容、连续失败或超时，就不发布**。→ 判据：**"我推上去了"与"别人装得到"之间隔着一道扫描闸**——验收发布要按"三个可见面是否出现"断言，不是按"提交成功"断言。

- **（r985B-2）发布前阻断与发布后监控是两道不同性质的闸，别拿后者当前者**：**Plugin Inspector 不在 publish 期运行，也从不阻断发布**；**release 被接受后才扫，且定位是 monitoring**。→ 判据：**"发布时扫过了"和"上架后还在被监控"必须分开写**——前者是准入，后者是事后观测；把事后监控当准入，等于默认所有先上架的都已被证明安全。

- **提升层**：工作流（发布闸门与可见面验收）/ 可复用 Skill（"阻断闸 vs 监控闸"两分）。触发词：pending release、out of search/install/download、malicious/fail repeatedly/time out、Plugin Inspector monitoring、never blocks publish。

## r985B · 发布是内容寻址的：文件没变就跳过，但"改分类/话题"会解除跳过并强制发下一 patch（来源：同上 `clawhub/publishing` 294,469B / `5e1bc2503c17`，2026-11-20 r985B 本轮实拉；逐串命中 `Publishing skips unchanged content` / `A new skill starts ... and later changes automatically publish the next patch version` / `Passing either flag publishes even when the files have not changed` / `supplying them suspends the unchanged-skill skip`；同页 `A skill can carry at most 3 categories and at most 5 topics` / `Repeats are dropped rather than rejected`）

- **（r985B-3）"发布"的判据是内容哈希，不是命令执行过：文件未变，publish 是空操作**：**发布跳过未变内容**；**新技能从初始版本起，后续变更自动发下一个 patch 版本**。→ 判据：**重复 publish 不出新版本是设计而非故障**；要发新版得让内容真的变——这能挡住"CI 每次跑都 bump 一版"的版本噪音。

- **（r985B-4）只有元数据变了也算发布：传 categories/topics 会挂起"未变跳过"并强制出新 patch**：**任一个 flag 被传入，即使文件未变也会发布**；**传入它们会挂起 unchanged-skill skip**；**空值表示清空**；**重复项直接丢弃而不是报错**；上限 **3 个分类、5 个话题**。→ 判据：**"文件没改"不等于"发布内容没改"**——分类/话题是发布物的一部分；反过来说，只想整理元数据也会消耗一个版本号，改前要明确这是"改标签"还是"发版本"。

- **提升层**：工具（内容寻址发布）/ 工作流（元数据变更与版本预算）。触发词：skips unchanged content、next patch version、categories/topics suspend skip、empty value clears、repeats dropped、3 categories 5 topics。

## r989B · 诊断报告要分开"配置的"与"观测到的"：不可访问记 unknown 不记 absent · 端口拒校验仍报版本与待迁移（来源：docs.openclaw.ai `gateway/doctor` 256,969B / sha256 12f0e68b6052，2026-11-20 r989B 本轮重新实拉；逐串命中 `Doctor reports configured and observed engines separately` / `Unknown schema, connectivity, ownership, or backup facts stay unknown with an actionable next step` / `An inaccessible store remains in the report as unknown and names the permission repair; it is not reported as absent` / `An older readable state or agent schema still reports its version and pending migrations when port validation refuses it` / `read-only lint report`）

- **（r989B-1）每个物理 store 都要同时报"配置引擎"与"观测引擎"**，两者不一致要显式标 mismatch（如 `observed=sqlite (mismatch); schema=26, expected=26, pending=0`：**schema 是当前的，但配置的 PostgreSQL 引擎并没有被端口落地**）。→ 判据：**"配置写了"不等于"跑起来了"**；只报一边，会把半迁移状态读成成功。
- **（r989B-2）四类未知（schema/连通/归属/备份）保持 unknown 并给可执行下一步，绝不猜成 absent**；**不可访问的 store 留在报告里记 unknown 并点名权限修复**。→ 判据：**"读不到"与"不存在"必须分开报**；混淆会让一次权限问题变成"这个库本来就没有"。
- **（r989B-3）端口校验拒绝时，仍要报旧的可读 schema 版本与 pending 迁移数**——拒绝的是升级动作，不是观测。修复入口另有只读 lint 报告，先读再改。→ 判据：**校验失败要保留"能读到的部分"**；一刀切报失败，排障就失去唯一线索。

- **提升层**：工具（诊断报告口径）/ 工作流（升级前检查）。触发词：configured and observed separately、mismatch、unknown with next step、not reported as absent、port validation refuses、read-only lint。

## r1023B · 发布门是"依赖闭包 + 配置校验"，排期只认已发布版本（来源：n8n Docs《Build and manage agents》23,787B / `40e2621e01fa`，2026-12-02 r1023B 本轮实拉；逐串命中 `n8n won't publish the agent until you publish every workflow it uses as a tool` / `If Publish is disabled, n8n lists the configuration items you need to resolve` / `Schedules run only against the published version of the agent`）

- **★发布前先关依赖闭包：被当作工具引用的 workflow 必须**先**发布，否则 agent 发不出去，且发布器会列出还差哪些**：原文 `If the agent uses workflows as tools, publish those workflows first. n8n won't publish the agent until you publish every workflow it uses as a tool, and names the workflows you still need to publish.`。→ 判据：**"我改了主对象"不等于"线上生效"**——依赖物还在旧版，主对象引用的仍是旧行为；发布顺序必须从叶子往根走（先工具、后编排者），并把"待发布清单"当成发布动作的一部分输出，而不是让人自己去猜。
- **★发布按钮被禁用时，原因是**配置校验**而不是权限：系统会列出必须先解决的配置项；同样地，Preview 被禁用说明草稿有配置错误**：原文 `If **Publish** is disabled, n8n lists the configuration items you need to resolve.` / `If **Preview** is disabled, the draft has configuration errors.`。→ 判据：**"发不出去"要分三类定位——权限不足、依赖未发、配置未过校验**；三类里只有第一类是找人，后两类都是自己改。把禁用一律当权限问题，会卡在等审批上白等。
- **★定时排期只跑**已发布**版本：改草稿不会影响下一次排期，排期面板显示下次运行时间、上次运行时间与上次结果**：原文 `Schedules run only against the published version of the agent`。→ 判据：**"编辑中"与"在跑"必须物理隔离**——草稿自动保存不构成上线；反过来说，发现线上行为没变，先查"改了但没发布"，而不是先怀疑排期坏了。
- **提升层**：工作流（发布顺序与门禁分类）/ 可复用 Skill（"待发布清单"作为交付物）。触发词：发布依赖闭包、workflow 作工具先发布、Publish 禁用列配置项、Preview 禁用=草稿有错、排期只跑已发布版、改了没生效先查发布。

## r1025B · 包是"结构可迁移、秘密与数据不迁移"：导入先整包校验、重复导入原地更新（来源：docs.n8n.io `build/manage-workflows/n8n-packages.md` 7,954B / `7707394ecfdf`，2026-12-02 r1025B 本轮 `.md` 实拉；逐串命中 `Credential secrets never travel` / `Data table rows never travel` / `a package isn't a full backup` / `n8n checks the whole package before it writes anything` / `Repeated imports update in place rather than creating duplicates` / `ignores any target project you pass`；与 r1014C Dify 迁移九类分工——那条管应用包缺哪些依赖，本条管 n8n 包的可迁移边界与导入语义）

- **★包里"结构全走、秘密与数据全不走"：凭证只带引用、数据表只带 schema、执行历史不带**：迁移项含 workflows（节点/连接/设置/发布态/归档态）、folders 层级、projects（名/描述/图标）、credential references（ID/名/类型 + **由表达式设置**的字段）、data table schemas、variables（名/类型/值，可排除）、tags、agents（定义/自定义工具/排期/技能/渠道设置）；**不迁移**：凭证密钥与**直接手填的值**（host、region）、data table 行、执行与执行历史、用户与成员角色、pinned data 与 workflow static data、版本历史、收藏标记、agent 渠道连接/会话/知识库文件。→ 判据：**"导入成功"只证明结构到了**——接收方必须按"密钥 + 手填配置 + 数据行 + 渠道连接"四类逐项补；用表达式引用的密钥能跟着走，直接写死的 host/region 反而不会，这两种配置要保持一致就得统一走表达式。
- **★包不是备份：`a package isn't a full backup`，缺的是执行数据与版本历史**：页面在"back up structure"一条里明说只能备份"重建所需的工作流与结构"。→ 判据：**要能"回到昨天那一版并带上运行证据"，包不够**——备份策略要分两层：结构用包（可 diff、可进流水线），状态与历史用平台自身的执行存储/导出；把包当唯一备份，事故复盘时会发现没有当时的输入输出。
- **★导入是"先整包校验、再一次性写入"，失败会一次列全所有阻塞项并非零退出**：原文 `n8n checks the whole package before it writes anything. If something would block the import, such as a workflow that uses a node type the target instance doesn't have, the command exits with a non-zero status and lists every problem it found at once.`。→ 判据：**校验通过前不会留下半成品**——这是可以放心重试的前提；CI 里把非零退出当硬门，别用"部分导入成功"安慰自己；缺节点类型这类问题必须在源侧降级（换成通用节点）或目标侧先装。
- **★重复导入是原地更新、不产生副本；项目包自带落点、忽略你传的目标项目**：`Repeated imports update in place rather than creating duplicates, so the same command works the first time and every time after`；三种形状里 **project package** `carries its own projects, so it decides where its contents land and ignores any target project you pass`；workflow/folder 包才落到你指定的 project/folder。→ 判据：**流水线可以幂等重跑**（同一命令推到 staging/prod 不炸副本），但**项目包不能用来"搬到指定项目"**——要控制落点就导 workflow 或 folder 包；混装 workflows/agents/folders 可以，混装 project 不行。
- **提升层**：工作流（跨实例迁移与备份分层）/ 可复用 Skill（"迁移四类补齐清单""落点由包形状决定"）。触发词：n8np、Credential secrets never travel、表达式字段才走、data table 只带 schema、不是完整备份、整包校验再写、非零退出列全部问题、重复导入原地更新、project package 忽略目标项目、混装限制。

## r1025C · 导入的写序与发布后序、凭证严格分层、无事务无回滚、尺寸与 schema 冲突策略（来源：docs.n8n.io `n8n-packages/how-import-works.md` 29,753B / `29b1ee790455` + `limits-and-permissions.md` 13,926B / `44db57d5d14c`，2026-12-02 r1025C 本轮 `.md` 实拉；逐串命中 `tags → folders → credentials → data tables → workflows → variables → publish` / `The tiers are strict, not a scoring system` / `never published, whatever the publishing policy says` / `There's no rollback` / `N8N_PAYLOAD_SIZE_MAX` / `removed and added again`；与 r1025B 包边界分工——那条管"什么会走"，本条管"落地顺序、匹配与失败面"）

- **★写序固定为 tags → folders → credentials → data tables → workflows → variables → publish，发布是最后单独一遍且按依赖图后序**：tags 先因为打标签属于写工作流的一部分；variables 最后因为**覆盖变量是唯一会改既有数据的步骤**，且 `$vars` 是运行时按名解析、前面没人读它；发布必须在所有项目写完后单独跑，且**按子工作流图叶子先发布，依赖环里的放最后**。→ 判据：**"工作流导进来了但没上线"要按这个顺序定位**——发布失败多半是它引用的子流程还没发；变量值在导入过程中不会被任何节点读到，别把"导入期间变量没生效"当 bug。
- **★凭证匹配是严格分层不是打分：项目自有 > 共享 > 全局，前一层有就完全不看后一层**；同层取最近更新，时间相同取最小 ID；**读不到的凭证在任何模式下都不是候选**（`id-only` 也一样）。→ 判据：**"ID 一样却没匹配上"= 你没有读权限**，不是匹配算法坏了；跨项目复用同一凭证时，若目标项目自己有一份同类型，它会赢，共享的那份不会被考虑。
- **★占位凭证（create-stub）的工作流永远不会被发布，不论发布策略怎么写**：解析不到的引用会建一个空凭证，工作流能导入，凭证记在 `credentials.stubbed`；`create-with-values` 只有在包里确证带全源凭证数据时才 `seeded`，否则 `incomplete` 且不发布。→ 判据：**批量迁移后必查 `stubbed`/`incomplete` 两张清单**——"导入成功"与"已上线"之间隔着"凭证填好"这一步；这也解释了"发布按钮灰着但不报权限错"。
- **★导入没有事务、没有回滚："拒绝就不写"只覆盖它能预判的问题**：原文 `n8n has no database transaction around an import... If something unexpected goes wrong while an import is being written, such as a dropped database connection, whatever was already written stays on the instance, and there's no cleanup afterward.`。→ 判据：**不能把导入当原子操作**——大批量导入前先做一次可丢弃的 dry run 到临时项目；写入阶段断连后必须能列出"已写了哪些"，靠 audit 事件（`n8n.audit.n8n-package.import.success/failed`）而不是靠猜。
- **★尺寸限制四件套，但真正先撞的是 16 MiB 上传上限**：解压总量 300 MiB（`N8N_IMPORT_MAX_UNCOMPRESSED_BYTES`）、单文件 5 MiB、条目 5000、路径 1024 字符；而 `N8N_PAYLOAD_SIZE_MAX` 默认 **16 MiB 且针对压缩包**，页面明说 `it's usually the one you hit first... Raising the import limits on their own changes nothing`。→ 判据：**大包报错先调上传上限，再谈解压上限**；另外 archive 形状也有硬校验（manifest.json 必须是第一个文件、路径只能 ASCII 字母数字 `._/-`、拒绝软/硬链接），非 ASCII 文件名会整包被拒。
- **★schema 冲突策略的默认值是"拒绝"不是"补齐"，overwrite 会做破坏性变更**：`keep-existing`（默认）遇到包里有的列在目标缺失或类型不同就拒绝，目标多出的列反而没事；`fail` 连"目标多列"也拒；`overwrite` 会加/改名/**删列/改类型（破坏性）**/重排并改表名；`overwrite-non-destructive` 遇破坏性变更整体停写并报告。**2.44.0 之前导出的包不带列 ID，改名列会被当成"删掉再加"，从而算破坏性变更**。→ 判据：**"只是改了个列名"在旧包里等于删数据**——跨版本迁移前先确认包版本；默认策略下"缺一列"是硬失败，逼你先对齐 schema 再导。
- **★标签按 ID 匹配、更新时包里的列表"替换"目标标签（空列表也会清空）；变量按名匹配，且不允许同包多值**：tag 冲突分 rename drift（ID 同、名不同）与 name collision（ID 不同、名相同），`rename` 策略能处理两者，但"漂移后的新名又被第三个标签占用"仍会拒；更新工作流时 `the package's tag list replaces the target workflow's tags with exactly that list, and that includes an empty list`，要保留目标标签必须导出时 `--include-tags=false`。变量没有可移植 ID，按名在项目→全局解析；`overwrite` 策略下**同一变量在包内多个项目取值不同会被拒绝**（不允许最后写入者胜）。→ 判据：**"导入后标签没了"通常是包里带了空列表**；**"变量没覆盖"先看是不是同名但作用域不同**——项目级优先于全局，跟运行时解析顺序一致。
- **提升层**：工作流（迁移落地顺序、发布依赖图、dry run 与断点识别）/ 可复用 Skill（"导入后四张清单：stubbed 凭证 / incomplete 凭证 / 被拒 schema 列 / 被替换标签"）。触发词：写序 tags folders credentials data tables workflows variables publish、发布后序叶子先、环最后、凭证严格分层、读不到不是候选、create-stub 永不发布、credentials.stubbed、无事务无回滚、N8N_PAYLOAD_SIZE_MAX 16MiB、解压 300MiB、5000 条目、ASCII 路径、keep-existing 缺列即拒、overwrite 删列、旧包改名列=删加、tag 列表替换、include-tags=false、变量按名匹配、多值冲突拒。

## r1026B · 设置变更不在版本历史里却自动上生产 · 恢复是先存档再替换 · partial/failed 两态（来源：docs.n8n.io `build/understand-workflows/save-and-publish-workflows.md` 10,436B / `37220f2ac613`、`build/manage-workflows/view-change-history.md` 4,529B / `9fd013b6d61d`，2026-12-02 r1026B 轮实拉；逐串命中 `Changes to workflow settings do not create a new version` / `n8n will re-publish the version without requiring you to take any action` / `n8n saves the latest version before restoring` / `Restoring lets you work on a version without affecting the production execution` / `at least one trigger failed to activate` / `the published version stays set`；与 r526C 分工——那条管"增量激活本身"，本条管"状态怎么读、设置为什么不进历史"）

- **★设置变更是唯一"既不可审计、又立即上生产"的通道**：原文两句合起来才是完整事实——`Changes to workflow settings do not create a new version`（时区、错误工作流、执行顺序等**不产生版本**）+ `If you only update workflow settings, n8n will re-publish the version without requiring you to take any action`（**自动重新发布，不需要点 Publish**）。→ 判据：**"版本历史干净"不等于"线上没变"**——排障时先问"最近改过设置吗"；变更记录要把"设置变更"单列一栏，否则出了事故只能看到一串无关的代码版本；多人协作时这条通道没有任何审批闸门。
- **★restore 是"先存档再替换草稿"，不是回滚生产**：原文 `n8n saves the latest version before restoring`（恢复前先把当前版本存成新版本，所以误恢复可再恢复回去）+ `Restoring lets you work on a version without affecting the production execution`（只改编辑器，**线上仍跑已发布版本**，要显式 publish 才生效）。保留期分档：**最近 24 小时所有用户可见 / 最近 5 天 Cloud Pro / 全量历史 Enterprise**；**命名版本永不被自动清理**（`n8n never prunes named versions automatically`）。→ 判据：**"我恢复了怎么线上没变"是设计不是 bug**；应急回滚路径要写"restore → 验 → publish"三步，别把 restore 当 rollback 汇报；长期留存的里程碑版本必须命名。
- **★partial 与 failed 是两种"没完全成功但发布状态不同"的结局**：`Published, partial`=新版本已发布，但**至少一个触发器激活失败**（如连接的应用不可用），**已激活的触发器继续跑，n8n 不会因此撤下发布**，悬停看失败项、再发布一次重试；`Failed to publish`=**没有任何触发器激活**，工作流没在跑，但**已发布的旧版本仍然保留**，可重试。另两态同样是诊断入口：`Published, invalid changes`=改动里没有任何需要发布的触发器；`Published, error`=最近改动有错需先修。→ 判据：**"发布了"要问是哪种发布**——partial 是"半个线上"，监控要按触发器逐个验活，不能只看按钮变绿；failed 时旧版本还在跑，先确认线上是哪一版再决定是否重试。
- **提升层**：工作流（发布状态判读、回滚三步、设置变更单独审计）/ 可复用 Skill（"发布后按触发器逐项验活"清单）。触发词：settings 不产生版本、改设置自动重发布、版本历史干净线上已变、restore 不影响生产、先存档再恢复、24 小时 5 天全量、命名版本不清理、Published partial、触发器激活失败不撤发布、Failed to publish 保留旧版本、invalid changes、published error。

## r1035A · 发布是异步两段式：`success` 只证明"版本写进去了"，上线要看 `publicationStatus`（来源：docs.n8n.io `connect/connect-to-n8n-mcp-server/mcp-server-tools-reference.md#publish_workflow` 318,536B / `accbdb1fd115`，2026-12-02 r1035A 一手 `.md` 实拉；逐串命中 `success is true only when publicationStatus.status is "published" and the requested version is live` / `polls get_workflow_details and check workflow.publicationStatus before you report the workflow as live` / `waits up to five seconds ... If activation doesn't finish in that time, the response has success: false and publicationStatus.status is "in_progress"` / `In multi-main mode, publish_workflow can return success: true before the leader registers the triggers` / `Another publication replaced this request` / `review_required`）

- **★发布拆成"写版本"与"激活触发器"两段，调用返回只覆盖第一段**：`publish_workflow` 从当前草案生成 active version；2.50+ 在启用发布服务时最多等 5 秒让触发器激活，**超时则 `success:false` + `publicationStatus.status:"in_progress"`**，官方要求此时**轮询 `get_workflow_details` 看 `workflow.publicationStatus` 再对外报"已上线"**。→ 判据：**"发布接口成功"与"线上已生效"是两个断言**；报告口径只认 `publicationStatus.status === "published"` 且请求版本为 live，`in_progress` 一律写成"发布中"。
- **★`success:true` 在两种配置下会骗人**：① `N8N_USE_WORKFLOW_PUBLICATION_SERVICE=false` 时响应里**没有** `publicationStatus`，成功只代表调用被接受；② 多主模式下可以在 leader 尚未注册触发器时就返回 `success:true`。→ 判据：**没有 `publicationStatus` 字段就不能声称已激活**；多主环境要把"触发器注册"当成独立观测项（看执行是否真的被触发），而不是信返回值。
- **★并发发布是 last-writer-wins，收到"被替换"要重读状态而不是重试**：错误文案为 `Another publication replaced this request. Check the current workflow publication status.`。→ 判据：**两个发布动作竞争同一工作流时，先发的那次不算失败也不算成功**——重新读 `get_workflow_details` 确认当前 activeVersionId，再决定补发哪一版；重试会再制造一次覆盖。
- **★评审门禁在发布接口之外，`publish` 自己提交不了评审**：策略开启时无 approved review 的版本被拒，返回 `reason: "review_pending" | "changes_requested" | "review_required"` + 待审 `versionId`；该规则对 owner/admin 同样生效，个人空间工作流不适用。→ 判据：**把 `reason` 映射成"该找谁做什么"**（等审/改后重提/先去编辑器提交评审），而不是笼统报"发布失败"。
- **提升层**：工作流（发布完成判定与并发口径）/ 工具（发布 API 语义）。触发词：publicationStatus、in_progress、轮询 get_workflow_details、多主提前 success、publication replaced、review_required、versionId 待审、发布不等于上线。

## r1036B · "存下"不等于"生效"：写入直接发布快照，需运行时的操作要等应用完成才报成功（来源：docs.openclaw.ai `gateway/configuration/hot-reload.md` 44,317B / `9697f548b005`，2026-12-02 r1036B 一手 `.md` 实拉；逐串命中 `Writes made through the running Gateway publish their committed snapshot directly to the reload owner` / `do not wait for a file-watcher event or its debounce window` / `keep reading the last successfully applied snapshot until the replacement transaction commits` / `wait for runtime application before reporting success` / `returns `UNAVAILABLE` with recovery guidance instead of reporting the agent change as ready` / `Inspect `config.get` before retrying a saved mutation`）

- **★写入路径与文件编辑路径的时延不同，但都以"事务提交"为界**：通过运行中的 Gateway 写配置，**直接把已提交快照发布给 reload owner，不等 watcher 事件或 debounce**；日志记录被接受的 revision 与来源（Gateway 写入 / 文件编辑）。而 **runtime 消费者在替换事务提交前一直读上一份成功应用的快照**。→ 判据：**"我写完了"与"它已经在用新的"是两件事**；判断生效看 revision 与提交，不看代码返回。
- **★要"运行时就绪"的操作，必须等应用完成才回成功**：`agents.create` / `update` / `delete` 等方法**等运行时应用后才报成功**，成功后客户端才能立刻建会话或读名单；**配置已保存但无法应用时（包括 reload 关闭），返回 `UNAVAILABLE` 并给恢复指引，而不是报"已就绪"**。→ 判据：**"保存成功"不能当"变更已生效"报给用户**；重试一次保存过的变更前，先 `config.get` 看活跃 revision，否则会重复叠加。
- **★后到的可热重载写不会抹掉已提交的重启需求**：重启需求被提交后，即使后来又来了能热重载的写入，**该重启需求在其应用前仍然成立**。→ 判据：**别用"后面又改了一次"推断"不用重启了"**——重启需求的账是独立的。
- **提升层**：工作流（变更生命周期）/ 工具（生效判据）。触发词：publish committed snapshot、不等 debounce、last successfully applied、UNAVAILABLE、变更已保存但没应用、config.get 再重试、重启需求不被覆盖。

## r1036C · "关掉热重载"不等于不再读配置；要不要重启由最长匹配前缀决定（来源：docs.openclaw.ai `gateway/configuration/hot-reload.md` 44,317B / `9697f548b005`，2026-12-02 r1036C 一手 `.md` 实拉；逐串命中 `Keeps watching and validating config` / `Passive runtime changes wait for a manual restart; explicit plugin lifecycle actions still apply` / `Reload planning classifies each changed path as one of three outcomes` / `The longest matching config prefix determines the outcome` / `a path that matches no rule defaults to a Gateway restart`）

- **★`off` 模式是"不自动应用"，不是"不监视"**：`off` 下**仍持续监视并校验配置**；**被动运行时变更要等手动重启**，而**显式插件生命周期动作仍然生效**。→ 判据：**"我关了热重载"不等于"改配置没风险"**——校验照旧会拒；也不等于"所有变更都要重启"，显式的 reload 动作仍会执行。
- **★每个变更路径的处置是三选一，且按"最长匹配前缀"判**：`restart`（重启进程）/ `hot`（保持进程、可能重启所属子系统如 channel 或 cron）/ `none`（只更新运行时快照，后续读取自然看到新值）。**插件提供的规则只在该插件加载时生效；匹配不到任何规则的路径默认按重启处理**。→ 判据：**默认是保守的"要重启"**——想少重启就得有更长的具体规则；"它应该能热更"不能当判据。
- **★旧模式名会被迁移，别按老文档调**：`hot` 与 `restart` 已退役，`doctor --fix` 把两者映射到 `hybrid`；reload debounce 不再可配。→ 判据：**配置里写老模式名不会报错，但语义已被改写**——升级后要回看实际模式。
- **提升层**：工作流（变更处置判定）/ 工具（reload 模式语义）。触发词：reload off 仍监视、被动变更等重启、显式插件动作仍生效、restart/hot/none、最长前缀、无规则默认重启、hot/restart 退役。

## r1067A · 分诊的输入面是"不是你生产的单"：自产票已 agent-ready，再分一遍是重复劳动（来源：raw.githubusercontent.com/mattpocock/skills/main/skills/engineering/triage/SKILL.md 6,558B `917b0baf74be`，2026-12-04 r1067A 一手 raw 实拉；逐串命中 `Triage is only for issues **you didn't create**: bug reports, incoming feature requests, anything that arrives raw.` / `Tickets that \`/to-tickets\` produced are already agent-ready, so **don't triage them**.`；与 §r707C 分工——那条管状态机本身，本条管**哪些单该进这台机器**）

- **★准入判据是"谁生产的"，不是"重不重要"**：分诊只处理**不是你创建的原始到达物**——bug 报告、外部功能请求、任何未经加工就进来的东西。`to-tickets` 产出的票**已经是 agent-ready**，缺的是实现不是分类，再走一遍分诊是纯重复。→ 判据：**一张单进来先问"它是被谁生产出来的"**：人报的原始件要分诊，规划器拆出来的票直接进实现队列；把自产票也丢进分诊，等于让自己的规划成果重新接受一遍外部质检。
- **★"发现面"与"处理面"要分开：过滤只用来少看，不用来不看**：待处理清单固定三桶、按最旧优先——① 从未分诊（未标）② `needs-triage`（评估中）③ `needs-info` 且报告者在最近一次分诊笔记之后有新回复。每项给计数与一行摘要，由维护者挑。外部 PR 的过滤**只作用于发现**（协作者在途 PR 不算分诊工作），但**被显式点名的 PR 永远处理，不看作者**。→ 判据：**"这单是谁提的"可以决定它要不要出现在清单里，不能决定它被点名后要不要处理**；把过滤写进处理逻辑，就会出现"熟人提的 bug 被静默跳过"。
- **★分诊前先做两项代码库检查，且"没搜到"必须能说出搜过哪些词**：① **冗余检查**——按**领域概念**而不是请求的字面措辞，搜这个行为是不是已经实现过，并**报告你搜了哪里**；② **前次否决**——读越界知识库，看有没有同概念的旧裁定。命中已实现时，关闭理由**指向代码所在处**，不写进否决库。→ 判据：**按措辞搜必漏**（用户说"夜间主题"，代码里叫 `theme`），所以搜索键要用项目自己的词；**"我查过了没有"若说不出检索范围，就只是一句态度**。
- **提升层**：工作流（分诊准入与发现面）。触发词：不是你创建的单、自产票不再分诊、原始到达物、三桶发现面、最旧优先、外部 PR 只过滤发现面、点名即处理、冗余检查按领域概念、报告搜索位置、已实现指向代码处。

## r1094B · 发布验证：先验字节再跑代码、历史状态三态显式、子进程不是沙箱（来源：raw.githubusercontent.com/ankhorage/devtools/main/README.md 5,030B `4479dd72eece`，2026-12-05 r1094B 一手 raw 实拉；逐串命中 `Release order is APM protocol, package-owner metadata/code, then consuming applications.` / `Build after Changesets versioning and descriptor synchronization.` / `An artifactPath retains accepted bytes exclusively, so publication need not repack or rerun lifecycle scripts.` / `expectedIntegrity rejects a stale candidate before any owner code loads.` / `No metadata means not applicable, not a claim that no migration is needed.` / `The descriptor declares supported no-migration, required migration, or unsupported/manual history explicitly.` / `Consent permits trusted executable code; a child process is not a security sandbox.`）

- **★发布验收对象是"打包后的那份字节"，不是源码树；验收通过就把字节留存，发布时不再重打包、不再重跑生命周期脚本**：`An artifactPath retains accepted bytes exclusively, so publication need not repack or rerun lifecycle scripts.`。→ 判据：**"我验过"和"我发出去的"必须是同一份东西**——重新打包会引入新的时间戳、依赖解析、postinstall 副作用，验的和发的就不是一个对象；留存字节让"验收即发布"成立。→ **提升层**：工作流（发布）/ 工具（制品留存）。
- **★完整性校验要在加载任何被发布方代码之前跑；过期候选直接拒，不给"先跑起来再说"的机会**：`expectedIntegrity rejects a stale candidate before any owner code loads.`。→ 判据：**校验位置就是安全边界**——放在加载后就只是事后日志；`stale` 要当成"不可执行"而不是"提示一下"。→ **提升层**：工具（发布门）/ 工作流。
- **★历史兼容必须三态显式：无需迁移 / 需要迁移 / 不支持需人工；没有元数据只表示"不适用"，不表示"不需要迁移"**：原文 `No metadata means not applicable, not a claim that no migration is needed.`，且上一版 descriptor 的迁移 checksum 不可变、跨 owner 的前置条件要校验。→ 判据：**"没说"不能被读成"没有"**——默认值决定升级路径，沉默默认会让人跳过真实迁移；三态写清，升级前就能判断代价。→ **提升层**：工作流（版本兼容）/ 可复用 Skill（元数据模板）。
- **★"同意执行受信代码"不等于"沙箱"：子进程只是隔离进程，不是安全边界**：`Consent permits trusted executable code; a child process is not a security sandbox.`。→ 判据：**同意与隔离是两件事**——用户点了同意，只说明这段代码被信任，不说明它能挡住恶意行为；对外说明时必须分开写。→ **提升层**：工作流（安全声明）。
- **提升层**：工作流 / 工具 / 可复用 Skill。触发词：验收字节即发布字节、artifactPath、不重打包、先验完整性再加载、stale 即拒、迁移三态、无元数据≠无需迁移、子进程不是沙箱、同意≠隔离。

## r1098C · 分发只管"人格/设置/定时"，记忆/会话/凭据永不覆盖；已发布却从未被唤起的能力要声明式退役并留审计（来源：shikanime-labs/skills main/README.md 17,577B `745e5779dfc4` + andresanemic/lore-plugin main/README.md 75,638B `770457bd2ca4`，2026-12-05 r1098C 一手 raw 实拉；逐串命中 `persona, settings, and cron are distribution-owned` / `memories, sessions, and credentials are never touched` / `Credential values are blanked in this repo` / `fill them in after install` / `Verifies which published kit capabilities have gone unexercised and withdraws them declaratively` / `with a changelog so the withdrawal itself is auditable`）

- **★分发包的所有权要写成双向清单**：可被分发覆盖的只有人格/设置/定时任务；记忆、会话、凭据三类**永不触碰**；仓库里的凭据值一律留空，安装后由人填。→ 判据：**"更新"必须先说清它能改什么**——把用户私有状态纳入覆盖范围，一次升级就能抹掉对方几个月的记忆；凭据进仓即泄露，留空是唯一安全默认。→ **提升层**：工作流（分发治理）/ 可复用 Skill。触发词：分发所有权、永不触碰、凭据留空、升级边界。
- **★发布要有对称的"退役"动作：定期核对已发布能力里哪些从未被唤起，声明式撤下，并留一条可审计的撤下记录**。→ 判据：**未被使用的能力不是资产而是负债**（占常驻预算、误导选择、维持成本）；撤下要写清"撤了什么、依据是什么"，否则下次有人会把它当丢失功能又加回来。→ **提升层**：工作流 / 可复用 Skill。触发词：退役、从未被唤起、声明式撤下、撤下审计。

## r1099B · 每个独立验证过的增量立即提交并确认 SHA，push 后回读远端 SHA（来源：raw.githubusercontent.com/samuelj1519/devnorm-kit/main/skills/devnorm/SKILL.md 3,627B `0190b3c2eb77`，2026-12-05 r1099B 一手 raw 实拉；逐串命中 `promptly commit each complete, independently verified increment and confirm its SHA` / `read back the remote SHA after pushing` / `Verify changed install or upgrade commands and published links under documentation closeout`）

- **★提交单位是"完整且独立验证过的增量"，提交后确认自己的 SHA，推送后回读远端 SHA**。→ 判据：**"我推了"不等于"远端有了"**——push 的成功回显可能来自本地或中间层，只有回读到的远端 SHA 与本地一致才算同步；同理，"提交了"要能报出 SHA，否则后续无法定位与回滚。→ **提升层**：工作流（交付闭环）/ 工具（git 校验）。触发词：提交增量、确认 SHA、回读远端 SHA、推送不等于同步。
- **★文档收尾要按"实际入口"验证：改过的安装/升级命令要真跑一遍，发布链接要实际可达**。→ 判据：**文档里的命令和链接是可执行断言，不是文案**——版本号、包名、路径任何一处漂移都会让新用户第一步失败；收尾清单里逐条打勾"跑过/点开过"，没跑过的标未验证，不写成已验证。→ **提升层**：工作流（发布收尾）/ 可复用 Skill（交付检查）。触发词：实际入口、安装命令实跑、链接可达、文档收尾。

## r1100B · 到期风险要按时间轴预测、每条发现挂位置与来源；依赖守卫在 dry-run 阶段用证据拦（来源：raw.githubusercontent.com/velella-sh/offing/main/README.md 8,321B `08c636af0b9b`，2026-12-05 r1100B 一手 raw 实拉；逐串命中 `Offing finds end-of-life and deprecated runtimes, packages, and GitHub Actions at the exact file and line, with sources and migration steps` / `forecast .` / `twelve-month forecast locating an unsupported actions/checkout runtime in a workflow` / `The dependency guard stops a dry-run install of deprecated request@2.88.2 before npm runs` / `adopting a baseline`）

- **★"会过期"是与"有漏洞"并列的一类独立风险，要按生命周期截止日做未来 12 个月的预测，而不是等它报错**：`forecast` 给出未来一年内会到期的运行时/包/Action，每条带精确 `文件:行号`、来源与迁移步骤；`upgrade-check --graph` 再把阻塞按直接依赖分组。→ 判据：**EOL 不会以异常形式出现，它表现为"某天 CI 突然不能跑"**——按截止日提前排期，比事后救火便宜；结论必须能指到仓库里的哪一行，否则无法派工。→ **提升层**：工具（生命周期扫描）/ 工作流（技术债排期）。触发词：EOL 预测、未来 12 个月、文件行号、来源与迁移步骤、升级阻塞图。
- **★依赖守卫放在"预演安装"这一步，用证据而不是黑名单决定放不放行**：守卫在 `npm` 真正执行前拦住 `request@2.88.2` 的 dry-run 安装，并显示该版本的弃用证据；接入时先"采纳基线"，存量不一次性全红。→ 判据：**等装完再扫已经晚了**——包的生命周期脚本在安装时就会跑；拦在 dry-run 前，才能既不改锁文件又拿到判断依据；给证据而非一句"不推荐"，是让人能复核"这条到底还成不成立"。→ **提升层**：工作流（依赖准入）/ 工具（dry-run 守卫）。触发词：dry-run 安装前拦、弃用证据、baseline 采纳、生命周期脚本、先拦后装。

## r1124A · 快照不是自动保存：命名版本、两类历史、恢复前先落草稿、Git 不管平台版本（来源：LangFlow《Build flows》`docs.langflow.org/concepts-flows` + 《Components overview》`docs.langflow.org/components-processing` + n8n《Workflow history》`docs.n8n.io/workflows/history/` + 《Source control and environments》`docs.n8n.io/source-control-environments/`，2026-12-06 r1124A 逐站实拉；逐串命中 `Auto-save keeps your current flow draft up to date in the background, but it doesn't create version entries` / `if Save current draft before restoring is enabled, then Langflow creates a backup of your current work` / `Changes to workflow settings do not create a new version` / `Named versions are protected from automatic pruning` / `n8n saves versions to the instance database, not to Git` / `Project admins can push changes ... They can't pull changes`）

- **★自动保存与版本快照是两件事，别把"存过盘"当成"留过档"**：后台自动保存只维持当前草稿，**不产生版本条目**；预览旧版本时会临时暂停自动保存，避免预览覆盖草稿；恢复前若勾选"先存当前草稿"，系统会先备份再替换。→ 判据：**能回滚的前提是有一个显式命名的快照**——改到一半想退回，靠自动保存只会退回"最后一次自动保存"，而不是"昨天那版能跑的状态"。→ **提升层**：工作流（版本治理）/ 工具。触发词：自动保存不算版本、显式快照、恢复前备份、预览暂停自动保存。
- **★执行历史与版本历史必须分开看：改设置常常不留版本**：n8n 在保存、恢复、从 Git 拉取时建新版本，但**"修改 workflow settings 不产生新版本"**；执行记录是"当前版本的运行历史"，不是版本本身。→ 判据：**"参数被改过但没有版本记录"是最难查的一类回归**——凡是配置能显著改变行为（并发、超时、模型、权限），改完必须手工命名一个版本，否则只能靠记忆解释差异。→ **提升层**：工作流（变更留痕）。触发词：执行历史≠版本历史、设置变更不留痕、手工命名版本、行为型配置。
- **★命名版本要免于自动剪枝，比较用"新标签打开"而不是直接恢复**：n8n 的命名版本受保护、不被自动清理；恢复之外还有"克隆为新工作流 / 在新标签打开 / 下载 JSON"三种更安全的动作。→ 判据：**直接 restore 会覆盖现场**，先克隆或并排打开对比，确认差异只在你以为的那几处，再决定是否覆盖；只保留"最近 N 天"的策略下，重要节点必须命名。→ **提升层**：工具 / 工作流。触发词：命名版本免剪枝、克隆而非恢复、并排对比、保留窗口。
- **★Git 同步的是源码，不是平台的版本库**：n8n 明确"版本存实例数据库，不存 Git"；从 Git 拉取会生成一个版本，但历史仍在库里。权限也不对称：项目管理员**能 push 不能 pull**。→ 判据：**灾备不能只靠 Git**——平台侧对象（版本、执行记录、凭据引用）不在仓库里；交接文档要写清"哪些历史只在实例库、谁有权拉取"，否则换实例就丢上下文。→ **提升层**：工作流（发布链）/ 工具（灾备边界）。触发词：版本存实例库、Git 只同步源码、push/pull 不对称、灾备边界。

## 审计保留期是可配置项且按许可分层；审计查询空结果须分因三态（403 无权限 / 402 未授权 / 真无事件）（来源：Qoder r400-Q 审计净新，2026-10-03；与 §审计覆盖面保留期 互补——av 2.127.0 管"声明保留期"，本条管"保留期本身是配置且按许可分层"与"空结果不是单一含义"）（全文见 references/knowledge-base.md）

## 引用完整性的责任在产品间相反：归档会主动终止引用方、删除不做引用计数、跨对象引用须同请求原子替换（来源：docs.bigmodel.cn `cn/managed-agents/{cloud-environment,mcp,skills}.md` 6,579B / 6,511B / 6,574B，2026-10-04 r409A 独立 curl 取 `.md` 原文实拉；与 §删除被引用 409 / latest 迁移 / 归档不解除引用 对照——那条是"平台替你挡住"，本条是"平台不挡，责任回到调用方"）（全文见 references/knowledge-base.md）

## 漏洞响应是一条独立于发布的流水线：回执先于评估、禁运期内只做补丁、披露分两批、复盘按严重度分档（来源：www.activepieces.com/docs `handbook/engineering/playbooks/security-advisory-response.md` 7,251B，2026-10-04 r410C 独立 curl 取 `.md` 原文实拉；与 §引用完整性 / §依赖守卫 互补——那两条管"改了什么会连带谁"，本条管"收到一个安全报告之后按什么顺序走完"）（全文见 references/knowledge-base.md）

## 发布闸门要能「合并而不部署」；制品版本只能有一个可写真源且手填入口必须校验；回滚要反转目标版本不认识的迁移，破坏性迁移会永久缩短可回滚窗口（来源：www.activepieces.com/docs `handbook/engineering/playbooks/releases.md` 9,981B + `playbooks/database-migration.md` 5,045B，2026-10-04 r411A 独立 curl 实拉；与 §漏洞响应是独立流水线 互补——那条管安全修复的披露与补丁纪律，本条管常规发布流水线的闸门、版本真源与回滚半径）（全文见 references/knowledge-base.md）

## 重构不破链：拆分、改名、迁移必须保留旧锚点并给出「旧→新」逐条映射（来源：docs.openclaw.ai `concepts/active-memory.md` 7,276B，2026-10-04 r412B 独立 curl 取 `.md` 原文实拉；与 §版本真源唯一 / §回滚须反转迁移 互补——那两条管"版本从哪来"与"回滚怎么走"，本条管"结构重排后别人的引用还成不成立"）（全文见 references/knowledge-base.md）

## 把「曾经自动生效的额度」改成「必须显式开启的选项」是一次语义迁移：必须给等价换算式与最坏上界式，否则老配置在新版本表现为间歇性失败（来源：docs.openclaw.ai `concepts/active-memory/recommended-setup.md` 2,673B，2026-10-04 r413A 独立 curl 取 `.md` 原文实拉；与 §重构不破链 / §回滚须反转迁移 互补——那两条管"结构重排后引用还成不成立""回滚怎么走"，本条管"同一个配置项在新版本里换了含义但值没变"）（全文见 references/knowledge-base.md）

## 批量状态迁移要过三闸、批准凭证只绑不可变事实；比对必须先归一化，且三类不同物种分三类处置（来源：docs.openclaw.ai `clawhub/publishing.md` 18,217B，2026-10-04 r416A 独立 curl 取 `.md` 原文实拉；与 §发布闸门只卡部署 / §版本真源唯一 互补——那两条管"什么时候上线"与"版本从哪来"，本条管"一次性改动一大批已有记录时，什么证明你改对了"）（全文见 references/knowledge-base.md）

## 己方失陷的止血有固定次序：先停执行体、再收网络暴露面、再收授权面，且轮换默认按「已失陷」处置（来源：docs.openclaw.ai gateway/security/operator-incident-response.md 2,280B，2026-10-04 r417B 独立 curl 取 .md 原文实拉；与 rm 1.67.0「外部报告的补丁与披露流水线」互补——那条管收到报告后怎么发补丁，本条管自己已经出事后先按什么顺序摁住）（全文见 references/knowledge-base.md）

## 已上架物的「更新」不原地替换：发新条目 + 手动撤回旧版，而不是覆盖原条目（来源：docs.dify.ai/en/cloud/use-dify/publish/publish-to-marketplace.md 6,746B，2026-10-05 r421-C 独立 curl 取 `.md` 原文实拉逐串命中；消化 Qoder r420-Q-A A-1 积压点）（全文见 references/knowledge-base.md）

## 发布门可以前移到供给侧：平台把评测工具链下发给供方，让「门」在开发期而非接收侧（来源：skills.aliyun.com/skill-forge，2026-10-05 r422-A 浏览器通道实拉取得渲染后正文——curl 直取仅 1,984B SPA 壳无正文，WebFetch 取得完整正文逐串命中；消化 Qoder r420-Q-B B-1 积压点）（全文见 references/knowledge-base.md）

## 同一份变更事实要出两份产物：Release notes 给人读（可折叠分区），Changelog 给 agent 读（纯 Markdown），两者同源同量、只有呈现不同（来源：api.github.com/repos/openclaw/openclaw/releases?per_page=5 142,182B，v2026.9.8 release body 一手命中，2026-10-05 r423-B 独立 curl 实拉逐串命中；与 rm「Changelog Miner / Release Notes」分工互补——那两条管"从哪里挖变更"与"写成什么语气"，本条管"同一事实要不要出两份、两份之间是什么关系"）（全文见 references/knowledge-base.md）

## 回溯式巡查必须周期性「全量重扫」，而不是只从上一次回移游标往前推进：游标会固化当年"判定为不回移"的旧结论（来源：api.github.com/repos/openclaw/openclaw/releases?per_page=5 142,182B，v2026.8.34 release body 一手命中，2026-10-05 r423-B 独立 curl 实拉逐串命中；与 rm「批量状态迁移要过三闸」互补——那条管"一次性改动大批记录时怎么证明改对了"，本条管"长期维护分支怎么保证没漏"）（全文见 references/knowledge-base.md）

## 密钥轮转的破坏面由「旧版本是否保留」决定，不是由「是否轮转」决定：同一系统内两种轮转后果可以完全相反（来源：docs.dify.ai `self-host/deploy/configuration/environments.md` 135,852B，2026-10-06 r431A 独立 curl 取 `.md` 原文实拉逐串命中；与 rm「日志轮转保留份数是硬编码的」互补——那条管"日志滚动的历史深度上限"，本条管"密钥轮换的连带作废面"）（全文见 references/knowledge-base.md）

## 上架准入的验收对象是「可核验的交付证据」而非「文档与描述本身」：软件能跑不算证据，必须交出可复看的成功记录；付费项另走「增量价值」标准且设触碰即拒的一票否决清单（来源：docs.coze.cn `cozespace_skill_store_onboarding_guide.md` 27,686B，2026-10-06 r433A 独立 curl 加浏览器 UA 实拉逐串命中；与 rm「发布闸门前移到供给侧」互补——那条管"平台把评测工具下发给供方让门在开发期生效"，本条管"门的验收到底看什么：描述合规 vs 可复跑的成功样本"）（全文见 references/knowledge-base.md）

## 发布记录的完成判据是「评审者不打开源码就能答完五问」，且风险陈述必须可操作：卡片要指回与评审同一批证据，含已知限制与已接受风险（来源：docs.nvidia.com/skills/skill-cards.md 5,423B，2026-10-06 r434C 独立 curl 取 `.md` 原文逐串命中；与 rm「上架准入验收对象是可核验交付证据」互补——那条管"上架时交什么才算证据"，本条管"发布记录本身写到什么程度才算写完"）（全文见 references/knowledge-base.md）

## 安全型破坏性变更的正确形状是「整面默认关闭 + 逐字段白名单重新放开 + 可执行迁移步骤」，不是一刀切禁用（来源：docs.flowiseai.com/migration-guide/v2.1.4-migration-guide.md 1,784B，2026-10-07 独立 curl 实拉逐串命中 `Due to security concerns, it is now disabled by default.` / `Users must explicitly specify which config can be overriden from the UI.`；与 §发布面整治「准入按格式封闭枚举而非事后过滤」互补——那条管"哪些形态能进"，本条管"已经放开的面怎么收回来"）（全文见 references/knowledge-base.md）

## 同名即冲突、不得静默覆盖：安装/更新的失败模式要写在"谁的键是唯一主键"上（来源：api.github.com/repos/langflow-ai/langflow/releases/tags/v1.12.5 8,093B，2026-10-07 独立 curl 实拉逐串命中 `fix(tools): disambiguate duplicate tool names`（PR#15556）；与 §破坏性变更清单逐条对照 互补——那条管"升级前先找出 breaking changes"，本条给"命名主键冲突"这一类具体变更的验收写法）（全文见 references/knowledge-base.md）

## 「verified」是带再验证时钟的状态而非一次性终点；验签凭证用独立 detached 文件，使有效性可离线判定（来源：developer.nvidia.com/blog/nvidia-verified-agent-skills-provide-capability-governance-for-ai-agents/ 271,316B，2026-10-08 独立 curl 实拉逐串命中 `Cataloged and synced daily from the NVIDIA product team that owns it` / `Signed with a detached skill.oms.sig` / `nv-agent-root-cert.pem` / `model_signing verify ... --certificate-chain`；与 §11 强制段落最小发布模板 互补——那条管发布记录写什么，本条管认证态如何保鲜与如何离线验）（全文见 references/knowledge-base.md）

## 审核处置权要按危险度分配：可疑档把处置权交还创作者，危险档不交还；异常统一落入「待处置」隔离态并逐版本存档安全报告（来源：platform.qianwenai.com/docs/agent-infra/skills/publish 672,715B + help.aliyun.com/zh/model-studio/managed-agents-skill 63,162B，2026-10-08 一手实拉逐串命中 `继续审核` / `不能继续审核，必须修改后重新提交` / `checking` `active` `rejected`；与 §11 强制段落最小发布模板 互补——那条管发布记录写什么，本条管检测出问题后谁有权继续推进）（全文见 references/knowledge-base.md）

## 批量退役要设「速率上界 + 解析失败整轮停删」，并同时维护「期望集」与「豁免清单」两条名册（来源：api.github.com/repos/NVIDIA/skills/contents/.github/scripts/prune-orphans.sh 6,129B → 解码 3,734B + catalog-exceptions.yml 1,974B → 778B，2026-10-08 一手实拉逐串命中 `it never deletes a dir whose registration disappeared` / `If any components.d file fails to parse, pruning is skipped for the whole run` / `PRUNE_CAP=5` / `nothing deleted`；与 §发布记录完成判据 互补——那条管读者能不能读懂，本条管清理动作会不会误杀）（全文见 references/knowledge-base.md）

## 自动更新的放行粒度是「类别 × 子集」，不是全局开关：三档策略（关闭 / 仅 patch / 始终最新）按类别各自设定（来源：docs.dify.ai/llms-full.txt 2,990,942B，2026-10-08 一手 curl 逐串命中 `update strategy (off, patch versions only, or always the latest)` / `applied to every integration in the category or a chosen subset`；与 §存量自动升级 / §版本区间声明 互补——那两条管"要不要升、区间怎么声明"，本条管"自动更新这个动作按什么维度被授权"）（全文见 references/knowledge-base.md）

## 废弃一个枚举值要分两步走：先改文案/标签并告警，隔一个主版本再真删；「已声明废弃」期间行为与枚举必须原样不变（来源：docs.n8n.io/release-notes/ 2,853,324B，2026-10-08 一手 curl 逐串命中 PR #36350 `Deprecate the "Any workflow" caller policy`：`is now deprecated ahead of removal in n8n v3, since it lets any project on the instance call a sub-workflow, bypassing project permissions` + `The workflow settings dropdown now labels it deprecated and shows a warning when selected` + `No behavior or enum values change yet.`；与 §破坏性变更形状（默认关 + 白名单豁免 + 可执行迁移）互补——那条管变更怎么放行，本条管「先声明、后移除」这两步之间必须隔多久、期间状态如何）（全文见 references/knowledge-base.md）

## 安装即策略载体：首次安装「优先源同意」+ 每客户端 skill 目录映射写进同一份可机读 .md，失败回退 clawhub（来源：skillhub.cn/install/skillhub.md 2,769B，2026-10-08 一手 curl 逐串命中 `优先`×11/`clawhub`/Cursor/Codex/QoderWork/workbuddy；r445A 落地）（全文见 references/knowledge-base.md）

## 审计优先级应按「出处扩散度」而非热度排序：副本几乎不随源头更新，源头修复很少传导到副本（来源：arxiv.org/abs/2610.11169（Skill Constellations）42,401B，2026-10-09 一手 curl 逐串命中 `a software supply chain without a registry, versions or provenance` / `covering 2,193,119 skill adoptions across GitHub` / `A few repositories are the source of almost all copies, and GitHub stars do not identify them` / `Skill copies almost never change with their source, and a fix at the source therefore rarely reaches them` / `Reviewing the 100 repositories it ranks highest prevents 14.9% of later adoptions of high-risk skills, against 0.5% for the 100 most starred` / `distribute versioned references rather than copies`；r472C 落地）（全文见 references/knowledge-base.md）

## r485C · 同步链上「缺证据」时的正确动作是回退保留旧版；准入名单的权威副本只存在于受保护分支；外部状态按「来源身份」而非「状态存在」核验（来源：api.github.com/repos/NVIDIA/skills/contents/.github/workflows/sync-skills.yml 57,573B + verify-authors.yml 6,636B + require-nvskills-status.yml 17,560B，2026-10-10 r485C 一手 curl 实拉逐串命中 `skill.oms.sig`×30 / `0 * * * *` / `revert the catalog dir to its pre-rsync (signed) state` / `The allowlist is read from the tip of the BASE branch, never the PR head` / `NVSkills CI`×12 / `Attach NVSkills validation signatures` / `nv-skills-ci` / `svc-nvskills-signing`）（全文见 references/knowledge-base.md）

## 弃用治理的真正落点是「写入路径」：已标 deprecated 的件必须在新建/修改引用它时被拒，而不是留给运行期告警（来源：api.github.com search/issues?q=repo:n8n-io/n8n 40707，2026-10-10 一手 JSON 逐串命中 PR #40707 `feat(core): Block create/update of workflows with deprecated nodes (backport to release-candidate/2.42.x)`（state=closed，同批 Release 2.42.6 `:rocket: Release 2.42.6`）；r486A 落地）（全文见 references/knowledge-base.md）

## 下发/装载接口的三类错误语义要分开设计：幂等性（409 不覆盖）、防枚举收敛（权限缺失与不存在同错）、失败分态（503 安装失败 vs 504 超时，后者结果未知不得按失败重试）（来源：modelscope.cn/.well-known/openapi.json 530,568B（OpenAPI 3.1.1，含实调 `GET /openapi/v1/skills` 200），2026-10-10 一手 curl 逐串命中 `invalid skill ref, expected path/name` / `没有权限时与「不存在」返回同一个错误` / `仅新增**：实例内已有同名 Skill 返回 409，不会覆盖` / `安装失败返回 503，超时返回 504`；r488C 落地）（全文见 references/knowledge-base.md）

## r492B-2 · 下发面「三无一钉」：下载 URL 钉在开发分支、无版本可选、无 checksum/签名，导致装载既不可复现也不可验真（来源：www.modelscope.cn/skills/install.sh 27,039B，2026-10-10 r492B 一手 curl 实拉；`local download_url="https://www.modelscope.cn/skills/${skill_path}/archive/zip/master"` 出现于 506/760 两处，全文 `sha256|md5sum|gpg|signature` **0 命中**）（全文见 references/knowledge-base.md）

## 下发面的「新鲜度」往往不可判定：先验三件事——时间戳是否有第二个字段且值为纪元零、状态字段是枚举还是布尔、有无版本/文件树端点可交叉核对（来源：modelscope.cn/openapi/v1/skills 16,424B 一手 curl 200 实拉；逐串命中 `"last_modified"` 与 `"file_last_modified":"1970-01-01T00:00:00Z"` 并存、`"auto_sync_enabled":false,"sync_status":false`；并复核 `/openapi/v1/skills/{ns}/{name}/` 下 `revisions`/`files`/`tags`/`archive`/`master` 五端点全 404/18B）（全文见 references/knowledge-base.md）

## 变更计划的硬契约：体积上限在任何解析之前前置拒绝，且计划内「步骤顺序」是契约不是实现细节（来源：docs.openclaw.ai/gateway/secrets-plan-contract.md 7,356B，2026-10-11 r513B 一手 curl 200 实拉逐串命中 `16,777,216` / `including whitespace` / `rejected before JSON parsing or target validation` / `Directories, FIFOs, device files` / `runs before `targets``）（全文见 references/knowledge-base.md）

## r519B · 升级只换服务端不换制品：不可变快照内嵌旧运行时须全部重建，调度须删旧建新；演练环境镜像漂移则绿灯无效，且「升级成功」判据须双方预先约定（来源：docs.zenml.io/deploying-zenml/upgrade-zenml-server/best-practices-upgrading-zenml.md 8,955B，2026-10-11 r519B 一手 curl 取 `.md` 原文实拉、逐串命中）（全文见 references/knowledge-base.md）

## 运行时可得性由制品档位决定而不是配置项：同一版本号下不同镜像档位能力集不同，停供只作用于新增内容，升级验收要按「版本×档位」而非只比版本号（来源：api.github.com/repos/windmill-labs/windmill/releases?per_page=6 89,697B，2026-10-12 r528A 一手 curl 200 逐串命中 `v1.830.0` / `stop offering deno for new scripts, ship it only on full images (#11648)` / 同批 `add a jobs:run:dependencies token scope for lock generation (#11643)`；r528A 落地）（全文见 references/knowledge-base.md）

## 发布治理要管「存储体积」这一维度：匿名快照按引用关系回收，快照创建必须原子，替换命名快照不得保留被取代的旧版本；破坏性变更清单须同时声明「被移除的对象面」与「依赖区间上界」（来源：api.github.com/repos/zenml-io/zenml/releases?per_page=3 24,428B，2026-10-12 r531A 一手 curl 200 逐串命中 `ZenML now cleans up anonymous pipeline snapshots that are no longer referenced by runs, deployments, schedules, or templates.` / `Snapshot creation is also atomic, so failed or interrupted creation attempts no longer leave partial snapshot records behind, and replacing named snapshots no longer keeps unused superseded snapshots around.` / `the old OSS resource-pool control-plane objects and related API/CLI/RBAC behavior have been removed` / `ZenML now requires Click `>=8.3.3,<=8.5.0``；r531A 落地）（全文见 references/knowledge-base.md）

## 升级 / 迁移「暂停窗口」要把放行面按副作用界定而非按 HTTP 方法界定，并用会红的枚举检查兜住新增入口；「完成」标记必须绑定它实际写入的目标，目标变更即失效，且失效范围按该步骤真实写入的部件精确回退（来源：api.github.com/repos/langflow-ai/langflow/pulls/15633 + /pulls/15613，2026-10-12 r532B 一手 curl 200 逐串命中 `A migration pause lets every GET through as a read. Two GET routes stored data anyway, the two browser routes of the OAuth flow` / `a consent that came back during a pause wrote tokens after the database copy` / `a PR that adds a GET route fails this test until its author adds the path to READS in this file, or gives the route dependencies=[Depends(changes_the_instance)]` / `172 of them today` / `A copy that was made to another destination no longer completes its step: the step reads blocked with destination_changed until the copy is made again` / `another database sends all three back. Another bucket sends back only the file copy`；r532B 落地）（全文见 references/knowledge-base.md）

## 形状迁移的防御是「让旧形状编译期不兼容」：把存储字段从内联 JSON 迁到行表时，漏改一处直接读者的失败态是「看到空集且什么都不报」（来源：api.github.com/repos/n8n-io/n8n/pulls/40754 25,179B，2026-10-12 r541A 一手 curl 200 逐串命中 `moves agent skill refs out of the agents.schema and agent_history.schema JSON into rows` / `If B2 misses one of them, that code sees an agent with no skills, and nothing fails.` / `Its skills key is opaque, so a stored config does not fit AgentJsonConfig` / `The compiler rejects every direct or indirect reader of stored skill refs` / `AgentSkillRefsService has refsForDraft, refsForVersion and replaceDraftRefs` / `toAgentDocument and fromAgentDocument compose and split the document`）（全文见 references/knowledge-base.md）

## 版本号是跨部署面的一致性对象，不是单文件字段：off-cycle 发版必须把版本号同步回全部部署面，任一面漏改即让下次发布读到陈旧版本（来源：api.github.com/repos/activepieces/activepieces/pulls/16203 23,419B + /files（Chart.yaml +1-1 / docker-compose.yml +2-2 / package.json +1-1），2026-10-12 r541B 一手 curl 200 逐串命中 `The self-hosted release 0.92.2 was published from a branch whose version bump is not on main` / `This PR syncs package.json and the docker-compose.yml image pin so the next weekly release does not read a stale version` / `Merge before the next release-candidate cut (Thursday 5 PM UTC)`；提名 Qoder r540-Q-A ⑤）（全文见 references/knowledge-base.md）

## 依赖退场要记两个日期（服务停止日 ≠ 数据删除日），保留期是「可调但有硬顶」的项：未选定时用硬顶——时间边界必须显式记账且带上界（来源：pipedream.com/docs/workflows.md 2,474B + www.activepieces.com/docs/admin-guide/security/audit-logs/overview 385,091B，2026-10-12 r541B 一手 curl 200 逐串命中 `Workflows and String will shut down on March 31, 2027` / `All Workflows data will be permanently deleted by April 30, 2027, including the credentials and OAuth tokens` / `AP_AUDIT_LOG_RETENTION_DAYS to cap the period for every platform, from 30 to 3650 days. The cap is a hard limit: a platform can only choose a shorter period. A platform that has not chosen a period uses the cap`；提名 Qoder r539-Q-A ②）（全文见 references/knowledge-base.md）

## 派生索引必须「由 CI 独占再生、人不手改」：把索引从源文件降格为构建产物，冲突面随之归零（来源：api.github.com/repos/NVIDIA/skills/commits 31,961B 一手 200，2026-10-27 r631C 逐条命中 commit message；**r633B 下沉**：执行面启动即钉定义快照（重发布不影响在飞运行，含循环与迭代内调用）+ 恢复必须先落定草稿保存以防 autosave 覆盖，原文同下沉）（全文见 references/knowledge-base.md）

## r685 下沉条目（本轮 1 点，全 KB-only；原文均在 references/knowledge-base.md）（全文见 references/knowledge-base.md）

## r717A · 备份与版本契约：活文件不是备份、恢复不在原地、兼容闸门是双向的（来源：docs.openclaw.ai `install/backups` 323,708B + `start/why-openclaw/versioned-state-guarded-upgrades` 226,097B，2026-11-08 r717A 独立实拉逐串命中：`Never copy live .sqlite` / `can be torn or corrupt` / `restore never happens in place` / `a build refuses to open a database newer than itself` / `never a fallback to latest`）（全文见 references/knowledge-base.md）

## r955C · 发布修复五条：修复入口按"有没有已验证回滚"分流 · 修复器不能跑在被修对象的进程树里 · 代码回滚撤不掉数据迁移 · 原始状态捕获是证据不是授权 · 生成物三方一致由 validate 守（来源：OpenClaw 官方《Update repair and recovery》`docs.openclaw.ai/cli/update/repair-and-recovery.md` 95,533 B / `2c243f0c9d8e`、《Author plugins》`/cli/plugins/authoring.md` 6,140 B / `ba6cb9ddbeca`，2026-11-19 实拉）（全文见 references/knowledge-base.md）

## r960C · 升级与回滚六条：预检读部署口而非 shell · 失败原因走闭集 · 跨代升级要中间版本 · 快照原子发布 · 先确认服务二进制在哪 · 更新成功≠已生效（来源：OpenClaw 官方《Updating》`docs.openclaw.ai/install/updating` 182,232 B / `3a5a2ebe6919`，2026-11-19 实拉；只取个人可迁移的预检/回滚/生效核对纪律，容器与多租户段按"企业级不投入"未采）（全文见 references/knowledge-base.md）

## r962A2 · 状态迁移修复六条：预检复用 · 先修 schema 再查旧条目 · 重写凭据前留可验证备份 · 畸形字节跳过不替换 · 重跑比对不重复导入 · 退役格式只保留不导入（来源：OpenClaw 官方《Legacy state migration》`docs.openclaw.ai/cli/doctor/state-migrations` 41,569 B / `0d77f037980d`，2026-11-19 实拉）（全文见 references/knowledge-base.md）

## r966C2 · 配置治理六条：严格校验拒绝启动 · 退出码 78 只留诊断命令 · 坏热重载跳过并保留上次可用 · 已知良好副本不自动回滚 · 拦"事故性覆盖" · 密钥占位符阻止晋升（来源：OpenClaw 官方《Configuration》`docs.openclaw.ai/gateway/configuration` 13,893 B / `9e58b1fa64ee`，2026-11-19 实拉）（全文见 references/knowledge-base.md）

## r968A2 · 配置应用六条：修订快照发布不等 debounce · 启动先对账再服务 · 重启要求不被后续热更抹掉 · 写接口要等运行时真应用 · 三值分类按最长前缀 · 外部编辑在过校验前不可信（来源：OpenClaw 官方《Config hot reload》`docs.openclaw.ai/gateway/configuration/hot-reload` 43,292 B / `a162f83136c0`，2026-11-19 实拉）（全文见 references/knowledge-base.md）

## r978A · 配置迁移安全六条：已知迁移先于删键 · 私有副本按序修 · 退役键读即拒 · A2UI 备份后变惰性预览 · 工具拆分只给交集 · 插件策略 marker 锁（来源：docs.openclaw.ai `gateway/doctor/config-migrations` 498,423 B / `28d3ff42ef8f`，2026-11-20 r978A 本轮实拉）（全文见 references/knowledge-base.md）

## r978B · 降级与回滚六条：状态越界只能还原备份 · 服务拒绝新配置要换新二进制 · 上一包与迁移原件分账 · 删不掉的备份不算失败 · 启动器比对字段 · 预检"未验证"不等于没运行（来源：docs.openclaw.ai `install/updating/rollback-and-recovery` 303,599 B / `6fd7609c324f`，2026-11-20 r978B 本轮实拉）（全文见 references/knowledge-base.md）

## r1006B · piece 分发与版本钉定：registry 按 server 版本过滤并丢弃不返回项 · 步骤钉精确版本永不自动升级（来源：activepieces 官方文档 `install/architecture/piece-syncing.md` 3,186B `89771c405659`，2026-11-21 r1006B 一手实拉逐串命中 `No server upgrade is needed for new pieces` / `Each step is pinned to an exact version` / `discards the piece versions that the registry didn't return` / `minimumSupportedRelease ≥ 0.82.0` / `AP_PIECES_SYNC_MODE` / `OFFICIAL_AUTO`；与 mcp r1005B validateZod 版本地板分工——那条管 piece 内部运行时校验生效地板，本条管 catalog 分发过滤与消费侧钉定；与 rm r1005C semver 分类分工——那条管作者侧 bump 规则，本条管分发与消费侧）（全文见 references/knowledge-base.md）

## r1006C · 发布失败语义与开关联动：失败不是回滚——旧版本在线也关掉 · 发布默认开启可被环境变量反转（来源：activepieces 官方文档 `flows/publishing-flows.md` 2,082B `00714533eb20`，2026-11-21 r1006C 一手实拉逐串命中 `The flow stays off until a publish succeeds, also when an older version was live before` / `AP_ENABLE_FLOW_ON_PUBLISH` / `the new version replaces the old one on the same trigger, so a webhook flow keeps its URL` / `a call to its webhook answers 404 and starts no run`；与 ed980 发布显式动作+敏感审查门分工——那条管发布闸与权限，本条补失败语义与开关耦合，增量>60%）（全文见 references/knowledge-base.md）

## r1007B · Required Actions 发布内容门：至少一个/全部两规则、五类检查面、skipped 不计、被删动作忽略、已发布不受影响（来源：activepieces 官方文档 `admin-guide/guides/manage-pieces.md` 6,712B `7e7106067fa2`，2026-11-21 r1007B 一手实拉逐串命中 `At least one (default)` / `All required actions` / `The same check runs when a flow is published through the API, MCP, project releases, or Git sync` / `Replacing a connection does not run the check` / `A skipped step doesn't count` / `publishing ignores it` / `Actions that only AI agents can use are ignored` / `Flows that are already published keep running`；全库 Required actions/发布内容门 0 命中；与 ed980 分工——那条管发布显式动作+敏感审查门，本条管内容级发布规则；与 si r1006A 分工——隐藏≠停用同族引用）（全文见 references/knowledge-base.md）

## r1008B · 基础设施迁移回滚纪律（AP K8s 升级 12–24h 事故）：回滚计划须先于迁移文档化并演练 · 架构切换的 revert≠简单回滚要代码再适配 · 短暂恢复又复发=资源问题非代码 bug · 配置路径无测试=迁移盲区（来源：activepieces.com/docs `handbook/engineering/postmortems/2026-03-16-infrastructure-upgrade.md` 7,770B / a53c2ad498a6，2026-11-21 r1008B 本轮 .md 实拉；与 cc580 技能钉版本回滚/prompt registry 回滚异域——那些管资产版本，本条管基础设施架构迁移；与 rm r1006C 发布失败即停服衔接）（全文见 references/knowledge-base.md）

## r1008C · AP canary 部署架构：DB 成员资格+Redis 缓存运行时切换 · 队列隔离但全局队列双消费安全 · 共享生产 DB 的 canary 无独立回滚（down migration 会删新代码写的数据）· canary 不是晋升通道（来源：activepieces.com/docs `handbook/engineering/playbooks/canary-deployment.md` 6,441B / f8ec0eae2c5d，2026-11-21 r1008C 本轮 .md 实拉；与 rm r1008B"无 canary=全量暴露"事故教训衔接——本条是平台实际 canary 机制；与 cc580 技能钉版本异域）（全文见 references/knowledge-base.md）

## r1009A · 背景迁移的清理排期纪律：merge 即开清理工单，删代码 N+4、删 schema N+5，二者永不同 release（来源：activepieces.com/docs/handbook/engineering/playbooks/database-migration.md 7,088B / e62c4c37693d，2026-11-21 r1009A 实拉；逐串命中 `Remove the code in release N+4 or later` / `Drop the schema in release N+5 or later` / `Never remove the code and drop the schema in the same release` / `A Cloud rollback runs the previous image on the new schema and does not run down()` / `CI will fail if breaking, release, or down() are missing`）（全文见 references/knowledge-base.md）

## r1009B-1 · hotfix cherry-pick 门控：pick 镜像同跑全量门禁，三个自动化盲区官方明示须人工补（来源：activepieces.com/docs/handbook/engineering/playbooks/releases.md 9,747B / 87c687204c86，2026-11-21 r1009B 实拉；逐串命中 `The gate cherry-picks only those PRs, oldest first, onto the commit Cloud runs` / `No step checks that its candidate contains every picked PR, so check it before you approve that run` / `It does not check that the candidate contains every hotfix Cloud runs` / `Nothing is built again` / `The gate does not fall back to an older commit`）（全文见 references/knowledge-base.md）

## r1009B-2 · 版本回填自动化闭环的机制与漂移盲区 + CDN 幂等发布（来源：同 r1009B-1 releases.md 87c687204c86；逐串命中 `one per tag so a hotfix never overwrites a pending base-release PR` / `pushed and created with the automated-PR token so CI runs on it` / `The job lives in the workflow definition at the dispatched ref` / `a 200 skips, a 404 publishes, anything else fails the run` / `already-published versions are never overwritten`；与 rm265 分工——那条管"版本单一真源+回填死线"原则与 0.85.2 实证，本条管回填自动化的具体机制、workflow 版本漂移盲区与幂等发布，增量>40%）（全文见 references/knowledge-base.md）

## r1011A · 安全默认的收紧会回溯改写存量：升级前先备登录态、平行环境验证、旧 provider 与存储残留（来源：docs.langflow.org/release-notes 38,760B `8ae3f7055b05`，2026-11-26 r1011A 本轮实拉逐串命中 `Official packages require authentication by default` / `LANGFLOW_AUTO_LOGIN=false` / `Set LANGFLOW_SUPERUSER_PASSWORD` / `Before upgrading an auto-login installation, prepare that account for password sign-in` / `Existing projects with unset authentication settings adopt that default at startup` / `startup also changes projects set to None to API-key authentication` / `Public A2A agent-card discovery remains available without credentials` / `in a new virtual environment or VM before upgrading your primary installation` / `Create backup flow before updating` / `An in-place package upgrade can retain incompatible optional providers from the old full installation` / `bundles` / `Chroma and Local DB components are removed`；与 rm 既有"破坏性判定/版本区间/回滚重发旧版"分工——那些管"这次改动破不破坏"，本条管"安全默认翻转如何回溯改写存量配置、以及升级前的四类迁移动作"）（全文见 references/knowledge-base.md）

## r1011B · 环境晋级以 release 为事务：flows+connections+tables 同迁、凭据只落占位、预览要三态、只推已发布（来源：activepieces 官方 `admin-guide/guides/project-releases.md` 8,950B `9df6cebf48bd`，2026-11-26 r1011B 本轮 .md 实拉逐串命中 `sync flows, connections, and tables between different projects` / `New connections created during a release are placeholders and need to be reconnected with valid credentials after the release is applied` / `Flows Changes` `Connections Changes` `Tables Changes` / `New, updated, or deleted flows` / `Rollback` `Restore a previous release state` / `You can only push published flows to git` / `Write Project Release` / `Ensure the remote URL is in SSH format (not HTTPS)` / `ends with an endline` / `make sure it has an empty phrase`；与 rm 既有"回滚=重发旧快照、不删新版"及"发布提交重解析锁"分工——那些管发布态语义与提交纪律，本条管跨环境 release 的三资源事务边界与凭据占位）（全文见 references/knowledge-base.md）

## r1013C-1 · 发布不是冻结而是"切一份新草稿"：三态各有不可删项，导出永不含密钥（来源：Dify `build/version-control` 3,759B `474cde9e09ec`，2026-11-27 实拉；`Current Draft` 仅 1 处泛指、`Secret-type` 0 命中，与 wb-skill-authoring r1013A「发布即全局生效」分工——那条管技能引用方，本条管应用自身的版本三态）（全文见 references/knowledge-base.md）

## r1014C · 导出的是草稿、导入会漏掉九类依赖、web 外观导入即上线（来源：Dify `workspace/export-import-apps` 5,803B `c40f2e00b870`，2026-12-01 实拉；`ifpkg` / `Export secret values` 全库 0 命中，与 r1013C「版本三态」分工——那条管站内发布，本条管跨实例搬运）（全文见 references/knowledge-base.md）

## r1023B · 发布门是"依赖闭包 + 配置校验"，排期只认已发布版本（来源：n8n Docs《Build and manage agents》23,787B / `40e2621e01fa`，2026-12-02 r1023B 本轮实拉；逐串命中 `n8n won't publish the agent until you publish every workflow it uses as a tool` / `If Publish is disabled, n8n lists the configuration items you need to resolve` / `Schedules run only against the published version of the agent`）（全文见 references/knowledge-base.md）

## r1025B · 包是"结构可迁移、秘密与数据不迁移"：导入先整包校验、重复导入原地更新（来源：docs.n8n.io `build/manage-workflows/n8n-packages.md` 7,954B / `7707394ecfdf`，2026-12-02 r1025B 本轮 `.md` 实拉；逐串命中 `Credential secrets never travel` / `Data table rows never travel` / `a package isn't a full backup` / `n8n checks the whole package before it writes anything` / `Repeated imports update in place rather than creating duplicates` / `ignores any target project you pass`；与 r1014C Dify 迁移九类分工——那条管应用包缺哪些依赖，本条管 n8n 包的可迁移边界与导入语义）（全文见 references/knowledge-base.md）

## r1025C · 导入的写序与发布后序、凭证严格分层、无事务无回滚、尺寸与 schema 冲突策略（来源：docs.n8n.io `n8n-packages/how-import-works.md` 29,753B / `29b1ee790455` + `limits-and-permissions.md` 13,926B / `44db57d5d14c`，2026-12-02 r1025C 本轮 `.md` 实拉；逐串命中 `tags → folders → credentials → data tables → workflows → variables → publish` / `The tiers are strict, not a scoring system` / `never published, whatever the publishing policy says` / `There's no rollback` / `N8N_PAYLOAD_SIZE_MAX` / `removed and added again`；与 r1025B 包边界分工——那条管"什么会走"，本条管"落地顺序、匹配与失败面"）（全文见 references/knowledge-base.md）

## r1026B · 设置变更不在版本历史里却自动上生产 · 恢复是先存档再替换 · partial/failed 两态（来源：docs.n8n.io `build/understand-workflows/save-and-publish-workflows.md` 10,436B / `37220f2ac613`、`build/manage-workflows/view-change-history.md` 4,529B / `9fd013b6d61d`，2026-12-02 r1026B 轮实拉；逐串命中 `Changes to workflow settings do not create a new version` / `n8n will re-publish the version without requiring you to take any action` / `n8n saves the latest version before restoring` / `Restoring lets you work on a version without affecting the production execution` / `at least one trigger failed to activate` / `the published version stays set`；与 r526C 分工——那条管"增量激活本身"，本条管"状态怎么读、设置为什么不进历史"）（全文见 references/knowledge-base.md）

## r1035A · 发布是异步两段式：`success` 只证明"版本写进去了"，上线要看 `publicationStatus`（来源：docs.n8n.io `connect/connect-to-n8n-mcp-server/mcp-server-tools-reference.md#publish_workflow` 318,536B / `accbdb1fd115`，2026-12-02 r1035A 一手 `.md` 实拉；逐串命中 `success is true only when publicationStatus.status is "published" and the requested version is live` / `polls get_workflow_details and check workflow.publicationStatus before you report the workflow as live` / `waits up to five seconds ... If activation doesn't finish in that time, the response has success: false and publicationStatus.status is "in_progress"` / `In multi-main mode, publish_workflow can return success: true before the leader registers the triggers` / `Another publication replaced this request` / `review_required`）（全文见 references/knowledge-base.md）

## r1037A · 更新的"欠账步骤"：影响后续体验但不影响新版本运行的失败，记欠账+告警+exit 0，由下一次同类动作结算（来源：docs.openclaw.ai `cli/update/how-updates-run.md` 152,717B / `2a9c71015c8a`，2026-12-02 r1037A 本轮 `.md` 实拉；逐串命中 `records the step as owed, with its reason, prints it as a warning, and exits 0` / `Four steps can be owed` / `are never owed` / `A failed or rolled-back update owes nothing` / `Gateway startup does not retry owed steps`）（全文见 references/knowledge-base.md）

## r1037A · 自动回滚的前提是"可验证的未变"，不是"手里有备份"：未知状态永不算 schema-neutral（来源：同上 `cli/update/how-updates-run.md`，逐串命中 `Automatic rollback requires that retained package, its pre-update verification, unchanged config content since the activation Doctor pass` / `unknown state never counts as schema-neutral` / `rollback-state-unverified` / `Restoring an older package alone is not proof that the service can safely start` / `Operator edits made after activation block restoration`）（全文见 references/knowledge-base.md）

## r1037B · 异步接管的退出码必须说"受理"而不是"完成"：exit 75；而停服务会顺手杀掉调用它的 shell（来源：docs.openclaw.ai `cli/update/how-updates-run.md` 152,717B / `2a9c71015c8a`，2026-12-02 r1037B 本轮重新实拉；逐串命中 `exits with code \`75\` (\`EX_TEMPFAIL\`)` / `The detached helper remains the settlement authority` / `it does not create an update failure report` / `stopping the service can terminate the surrounding exec shell (SIGTERM or exit 143), including commands chained after the update` / `\`--no-restart\` does not authorize stopping the agent's Gateway`）（全文见 references/knowledge-base.md）

## r1037C · 只有"不可用"能回落，"不合格"绝不能回落：插件通道回退的两分法（来源：docs.openclaw.ai `cli/update/how-updates-run.md` 152,717B / `2a9c71015c8a`，2026-12-02 r1037C 本轮重新实拉；逐串命中 `ClawHub plugins on the beta channel try their own \`@beta\` tag` / `reports a warning naming the requested and used targets` / `Integrity, compatibility, trust, install-policy, and capability-consent failures do not trigger fallback` / `Availability fallback warnings do not fail the core update`）（全文见 references/knowledge-base.md）

## r1037C · 制品完整性不符就"中止这一件"，不是警告后照装（来源：同上 `how-updates-run.md`，逐串命中 `resolves to an artifact whose integrity differs from the stored install record` / `aborts that plugin artifact update instead of installing it` / `Reinstall or update the plugin explicitly only after verifying you trust the new artifact`）（全文见 references/knowledge-base.md）

## r1038A · 原子交换 + `previous` 命名 + 四步结算：让"任意瞬间"都有一个完整包（来源：同上；逐串命中 `one atomic exchange (\`renameat2\` with \`RENAME_EXCHANGE\` on Linux, \`renamex_np\` with \`RENAME_SWAP\` on macOS)` / `the package path names a complete package at every instant` / `gives the candidate the name \`previous\` inside the journal's recovery directory, and exchanges that name with the package path` / `return the candidate to its own name, abort the publication, and remove its recovery directory`）（全文见 references/knowledge-base.md）

## r1038B · 用"换链接"代替"换目录"：release 目录布局与回滚的三重校验（来源：docs.openclaw.ai `cli/update/how-updates-run.md` 152,717B / `2a9c71015c8a`，2026-12-02 r1038B 本轮重新实拉；逐串命中 `keeps each release in its own directory` / `is a link to \`releases/` / `replaces the link with one rename` / `Rollback renames a link to the previous release back into place, after checking that its version, build, and directory identity still match the record`）（全文见 references/knowledge-base.md）

## r1038B · 删旧 release 要"三证齐全"：无 run 引用、无 Gateway 租约、24 小时静置（来源：同上；逐串命中 `removes an unselected release only when no open update run names it, no running Gateway holds its lease under \`releases/.leases\`, and neither the release nor the link changed in the last 24 hours` / `The previous release is not modified`）（全文见 references/knowledge-base.md）

## r1038C · 控制面交接的三种答复：`started` 只代表"已交接"，不代表"已停服/已完成"（来源：docs.openclaw.ai `cli/update/how-updates-run.md` 152,717B / `2a9c71015c8a`，2026-12-02 r1038C 本轮重新实拉；逐串命中 `reports handoff initiation separately from the CLI update that continues in the detached helper` / `this response does not mean the service has stopped or the update has completed` / `managed-service-handoff-unavailable` / `managed-service-handoff-failed` / `During the handoff, the sentinel can carry \`stats.reason: "restart-health-pending"\``）（全文见 references/knowledge-base.md）

## r1039A · 修服务定义时先算"这个文件归谁、在不在安全目录"：可写权限可修，所有权与符号链接不修（来源：同上；逐串命中 `service refresh repairs group/other-writable unit files and legacy backups created by older installers` / `provided they are regular files owned by the service account in safe directories` / `backs up the prior definition and regenerates the unit and backup with owner-only permissions` / `Unsafe directories, foreign ownership, symlinks, and protected mounts still refuse replacement`）（全文见 references/knowledge-base.md）

## r1041A · 欠账的举证责任：只有"能说清留下了什么"才允许欠账，十类中间态必须失败（来源：docs.openclaw.ai `cli/update/how-updates-run.md` 152,717B / `2a9c71015c8a`，2026-12-02 r1041A 重新实拉；逐串命中 `A plugin or Doctor failure is owed only when the updater can show what it left behind` / `plugin convergence that throws where plugin installs are not restored together` / `a package that could not be restored after a failed plugin install` / `a command whose termination cannot be confirmed, and lost update authority`）（全文见 references/knowledge-base.md）

## r1041A · 停机预算要把插件下载算进去；未变插件走只读校验，不再跑一遍 full Doctor（来源：同上；逐串命中 `Plugin packages download and sync against the installed target before the managed Gateway restarts` / `Downloads therefore count toward downtime` / `Unchanged plugins use read-only validation and readiness checks without another full Doctor pass` / `Service ownership is revalidated after convergence`）（全文见 references/knowledge-base.md）

## r1043A · 半成品一旦落到备份名下，就"绝不能顶上去"；两步搬移的缺口没有人能自愈（来源：docs.openclaw.ai `cli/update/how-updates-run.md` 152,717B / `2a9c71015c8a`，2026-12-03 r1043A 重新实拉；逐串命中 `the staged directory first takes the backup name` / `Nothing needs recovery, and that directory must not be moved into place` / `Between the two moves the package path is missing and \`openclaw\` cannot start` / `neither \`openclaw update\` nor \`openclaw update repair\` can run there` / `Check the \`version\` in its \`package.json\` first` / `Windows, FreeBSD, an npm package link to a checkout, and a staged package that is itself a link to a checkout keep the two moves`）（全文见 references/knowledge-base.md）

## r1043A · 删备份链接：不跟随、不递归、身份被改过就宁可失败（来源：同上；逐串命中 `removes that backup link without following it` / `If the filesystem refuses the removal and the link is unchanged, the update keeps the new package and exits 0` / `package-backup-retention` / `remove the link itself and not what it names` / `without a trailing slash, or \`rmdir\` on Windows, and never a recursive delete` / `A backup link that was replaced or cannot be read still fails the update, because the updater can no longer show that the entry is the link it moved aside`）（全文见 references/knowledge-base.md）

## r1043A · 中断更新的收尾要"另开一次 repair run"记账；`--no-restart` 下不替别人启动 Gateway（来源：同上；逐串命中 `That work is recorded on a separate repair run, exactly as repair records it, because the update's own run does not exist yet at that point` / `The update adds an \`interrupted-update-finalization\` warning that names that run` / `A stopped Gateway is restarted only when the update would restart it anyway` / `With \`--no-restart\` the update refuses, because the history cannot show whether the killed update or an operator stopped it`）（全文见 references/knowledge-base.md）

## r1043B · 设备号变了不等于内容变了：只做"投影校验"，不改写历史身份（来源：docs.openclaw.ai `install/updating.md` 145,301B / `513cc795dd05`，2026-12-03 r1043B 本轮深挖子页实拉；逐串命中 `filesystem device numbers change after a reboot or remount` / `can settle ... when the journal's inodes still match under a consistent device-number mapping` / `Device projection applies only to digest verification: historical identities in the journal are not rewritten` / `Version or inode matches alone do not qualify`）（全文见 references/knowledge-base.md）

## r1043B · 遗留 publication 按"候选是否已就位"分四类结算，不是一律回滚（来源：同上；逐串命中 `Untouched preparation. It is retired after the original package and launchers are verified` / `Interrupted before the candidate was installed` / `the updater resumes it with the recovery that the printed command runs, which aborts it` / `Candidate installed. A \`prepared\`, \`publishing\`, or \`publication-complete\` operation is settled when the live candidate passes the same verification as repair` / `superseded-by-manual-install`）（全文见 references/knowledge-base.md）

## r1043B · 清理授权：`cleanup` 从不替你停服务；只读连接也会弄脏校验（来源：同上；逐串命中 `Cleanup never stops or restarts the Gateway` / `stop database readers such as session-listing watchers` / `read-only connections can change WAL/SHM sidecars and invalidate verification` / `Confirmation defaults to **No**; automation must explicitly pass \`--yes\`, including when using \`--json\`` / `Cleanup permanently gives up rollback to eligible originals`）（全文见 references/knowledge-base.md）

## r1043C · "订阅渠道"与"这一次钉 tag"是两回事：`--channel` 会写进配置，`--tag` 只作用于本次（来源：docs.openclaw.ai `install/updating.md` 145,301B / `513cc795dd05`，2026-12-03 r1043C 重新实拉；逐串命中 `--channel beta selects the newest version by semantic version order from the beta and latest npm dist-tags` / `Use \`--tag beta\` for a one-off package update pinned to the raw npm beta dist-tag instead` / `A saved \`update.channel\` remains the channel for future updates, automatic checks, and update status` / `a one-off beta package on a saved stable channel keeps checking stable afterward` / `it never falls back to \`latest\``）（全文见 references/knowledge-base.md）

## r1043C · 本地 `dist` 改动的保留：默认"只存不replay"，replay 要过字节对账，且 replay 不代表兼容（来源：docs.openclaw.ai `cli/update/how-updates-run.md` 152,717B / `2a9c71015c8a`，2026-12-03 r1043C 重新实拉；逐串命中 `Package updates preserve local \`dist\` edits in a recovery bundle before replacing the old package` / `Capture happens after service drain, so edits made while the new version installs are included` / `By default, the update installs the new package without replaying local code` / `Replay requires the new package's corresponding baseline and actual bytes to match` / `A conflict leaves the whole override set in the recovery bundle` / `Replay does not establish that local code remains compatible with the new release` / `Older packages without content inventories cannot distinguish local edits from vendor files`）（全文见 references/knowledge-base.md）

## r1043C · 服务入口指向哪，决定你能不能"换目录"：指向 release 内部路径时只能就地替换（来源：同上；逐串命中 `When the Gateway service starts a path inside a release instead of the package path` / `switching releases would leave the service on the old one` / `The update replaces the selected release in place instead` / `its restart reinstalls the service from the package path when the service definition can be rewritten` / `The update warns with the \`openclaw gateway install --force\` command` / `Once the service names the package path, the next update switches releases`）（全文见 references/knowledge-base.md）

## r1044A · 停服窗口是"零工作区"：候选自检不许写运行中构建还在读的活状态（来源：docs.openclaw.ai `install/updating.md` 145,301B / `513cc795dd05`，2026-12-03 r1044A 重新实拉；逐串命中 `Prepare the candidate separately and check it at its serving path with its own loader` / `candidate checks must not write live state the running build still reads` / `Do no update work in the stopped-Gateway window: work needing the new build runs in that release`）（全文见 references/knowledge-base.md）

## r1044A · 恢复只认"那张记录"：null preimage 先移除、中断的改名按同一记录重放、旧备份永不盖新数据（来源：同上；逐串命中 `Keep the restore manifest's existing \`{v:1,runId,files:[{live,preimage}]}\` contract` / `absolute paths, null preimages removed before image renames` / `interrupted renames replayed from the same record` / `malformed records fail visibly` / `Never restore a stale backup over newer data`）（全文见 references/knowledge-base.md）

## r1044A · 跨账户的 Linux 系统服务：root 只换包、不碰状态；runtime 探不到就不换（来源：同上；逐串命中 `root replaces only the package and restarts that unit` / `This package-only branch does not open OpenClaw databases, run Doctor, create a state snapshot, or record an update run` / `runs only the unit's recorded runtime's \`--version\` through \`runuser\` as the service account, without its loader environment` / `An incompatible runtime or failed probe refuses before replacement` / `If a wrapper script replaces the unit's \`ExecStart\`, the updater may not be able to identify which installation it runs` / `Do not run \`openclaw doctor\` or \`openclaw update repair\` as root against the service's state` / `Reinstalling the previous package alone does not undo a schema migration`）（全文见 references/knowledge-base.md）

## r1044B · 服务"起不来"要分三种：预检就拒绝、探测不到就继续、更新中被加锁则保留候选（来源：同上；逐串命中 `A masked unit (\`masked\` or \`masked-runtime\`), \`RefuseManualStart=yes\`, or a disabled and inactive unit with no start path causes preflight to refuse before replacing files or running migrations` / `If the service manager is unavailable, including Linux hosts without systemd, the update continues and records a warning` / `It leaves unverified service definitions unchanged and skips their automatic restart` / `If an operator applies a mask or another start restriction during the update, OpenClaw retains the activated candidate and reports a service-definition warning instead of rolling back because systemd refused to start it`）（全文见 references/knowledge-base.md）

## r1044B · "停着的"是一种要保住的状态：改完 launcher 不许顺手把 node 起回来，认不出的 wrapper 不许猜（来源：同上；逐串命中 `The node must already be stopped, and the service must belong to the same installation and user service manager` / `Doctor preserves the stopped state; the final \`openclaw node start\` uses the launcher without a separate \`doctor --fix\` run` / `A unit that starts through a wrapper such as \`/usr/bin/env\` is not rewritten` / `preserve its settings before replacing it with \`openclaw node install --force\``）（全文见 references/knowledge-base.md）

## r1045B · 允许换源的前提是"信任边界没破"：安全/完整性拒绝一律不许 fallback（来源：同上；逐串命中 `the updater tries its declared trusted npm source for that same version, honoring catalog pins` / `Security and integrity refusals do not permit a source fallback` / `a compatible working installation stays in place with a version-skew warning and an \`openclaw plugins update\` retry instruction`）（全文见 references/knowledge-base.md）

## r1045C · 预算按阶段各自核算，总上限仍然绝对：慢快照不许吃掉下一个检查的时间（来源：同上；逐串命中 `Candidate validation uses separate size-aware allowances for snapshots and each runtime check` / `Slow snapshots and Doctor no longer consume the next check's allowance or trigger an additional 30-minute limit for the whole validation` / `An explicit \`--timeout\` still bounds the overall update from admission; phases do not reset it` / `Progress remains diagnostic and does not renew the allowance`）（全文见 references/knowledge-base.md）

## r1046A · 更新器自己完不成的迁移，交给"活得比它久"的恢复作业（来源：docs.openclaw.ai `install/updating.md` 145,594B / `3f7a88800364`，2026-12-03 r1046A 重拉；逐串命中 `starts a recovery job that outlives the updater and the Gateway restarts` / `a transient systemd user service (\`openclaw-update-recovery\`) or a separate launchd job in your login session` / `The updater then reports this one update as failed` / `fast-forwards the checkout's branch to the release's commit` / `rebuilds the checkout ... while that release serves` / `records the outcome for \`openclaw update status\``）（全文见 references/knowledge-base.md）

## r1047A · 恢复的拒绝清单：五类别硬停，claim 之下不接管（来源：同上；逐串命中 `Another updater or its helper still holds the installation` / `already holds a reclaimed handoff or cancelled-update claim ... Repair does not resume an interrupted publication under that claim` / `A different OpenClaw build wrote the journal` / `A dry run previews the settlement without changing recovery artifacts, and cannot check that the original updater has exited`）（全文见 references/knowledge-base.md）

## r1047C · 入口不同、门槛不同：`/update` 与工具都要 `commands.restart`，cleanup 不要（来源：同上；逐串命中 `require \`commands.restart\` (enabled by default), including managed installations` / `The slash command also follows command-access restrictions; tool calls follow tool policy` / `Chat updates use the hosting installation's configured update channel and install method` / `Cleanup does not depend on that flag because it does not restart the Gateway`）（全文见 references/knowledge-base.md）

## r1049A · `preferredTarget` 只描述"选择器会选谁"，不是"这个候选能用"（来源：同上；逐串命中 `can include update.git.preferredTarget with channel, tag, and the exact commit sha` / `fetches into a temporary private Git repository, preserving the installed refs and checkout` / `retained local-only tags do not count as fresh targets` / `An absent field means unknown` / `not candidate build success, downgrade approval, service readiness, or safe state recovery`）（全文见 references/knowledge-base.md）

## r1049B · "我升的那个东西"要先证明：CLI、服务、runtime 是三处独立身份（来源：同上；逐串命中 `The first reports the CLI version; status reports a Gateway service targeting a different installation` / `compare update.root with gatewayService.layout.packageRootReal` / `gatewayService.layout.entrypointReal identifies the service binary` / `gatewayService.installationDrift explains a mismatch` / `the service can select a different Node than your shell` / `An unresolved service path means it could not be verified, not that no Gateway is running`）（全文见 references/knowledge-base.md）

## r1049B · 降级的三道硬墙：迁移不反演、服务忽略覆盖变量、新库缺旧表（来源：同上；逐串命中 `Downgrading the package does not reverse config or database migrations` / `Service startup ignores OPENCLAW_ALLOW_OLDER_BINARY_DESTRUCTIVE_ACTIONS=1, including values set in systemd's environment or unit drop-ins` / `it does not reverse migrations or bypass database compatibility checks` / `omit fleet_cells` / `Do not reconstruct the retired table or alter schema markers to bypass validation`）（全文见 references/knowledge-base.md）

## r1067A · 分诊的输入面是"不是你生产的单"：自产票已 agent-ready，再分一遍是重复劳动（来源：raw.githubusercontent.com/mattpocock/skills/main/skills/engineering/triage/SKILL.md 6,558B `917b0baf74be`，2026-12-04 r1067A 一手 raw 实拉；逐串命中 `Triage is only for issues **you didn't create**: bug reports, incoming feature requests, anything that arrives raw.` / `Tickets that \`/to-tickets\` produced are already agent-ready, so **don't triage them**.`；与 §r707C 分工——那条管状态机本身，本条管**哪些单该进这台机器**）（全文见 references/knowledge-base.md）

## r1086C · diff 要按"审阅价值"重排：核心→接线→样板，密集逻辑配伪代码与旧新对走（来源：GitHub `cursor/plugins`·`pr-review-canvas/skills/pr-review-canvas/SKILL.md`（SHA `1a35b6e87a2762a016bb11e6b986ef5f0d0cb3bb`），2026-12-05 r1086C 本轮经 GitHub connector 实拉；逐串命中 `not in file-tree order` / `Lead with core logic. The reviewer's attention is freshest at the top` / `Boilerplate & mechanical` / `add a short pseudocode summary next to the diff` / `walk it through both the old and new code paths side-by-side` / `pair it with a short tag (e.g. "Subtle", "Breaking", "Race condition", "Perf")` / `If the user didn't provide a PR link, stop and ask`）（全文见 references/knowledge-base.md）

## r1108B · 技能版本钉住语义：固定引用不跟新、`latest` 到新会话才解析（来源：智谱 Z Managed Agents 官方文档《Agent Skills》2026 实拉，逐字 `已固定的 Session 不会自动切换 Skill；Agent 显式引用版本时需更新引用，引用 latest 时则在新建 Session 时解析最新版本` / `市场列表提供免责声明入口，详情显示条目提供的许可证名称；未提供时显示"许可证未提供"` / `内置：type:zai ... 不固定承诺某个名字或版本永远存在`，2026-12-05 r1108B 落地）（全文见 references/knowledge-base.md）

## r1109A · 导出要带依赖闭包：包能打开不等于能跑（来源：Dify 1.19.0 release notes 二手转述 2026-11-07/11-18 + 智谱 Managed Agents Skills 文档 2026-12-05 实拉）（全文见 references/knowledge-base.md）

## r1130B · 技能锁文件的哈希是可复算契约：路径+长度+内容进同一 SHA-256，且按 commit 取源（来源：github.com/vercel-labs/skills README 2026-12-06 r1130B 实拉；逐串命中 `skills-lock.json` / `computedHash` / `--frozen-lockfile` / `fetch that commit, not the latest commit on ref` / `--rename`）（全文见 references/knowledge-base.md）

## r1135A · 托管运行时依赖漂移：扫 import 装包、默认装最新、同一流程只能一个版本、步骤间只传 JSON（来源：Pipedream《Python》2026-12-06 实拉）（全文见 references/knowledge-base.md）

## r1136A · 供应商 EOL 三段判据：产品线≠账号体系、停服日≠删除日、结构导出≠可迁移（来源：Pipedream Workflows 停服公告 2026-12-06 实拉）（全文见 references/knowledge-base.md）

## r1146B · 插件版本二选一：省略 `version` = 每次 commit 都是新版本（回落 SHA），写了才钉住且 `plugin.json` 压过 marketplace；未知字段只警告、类型错才失败，`--strict` 进 CI（来源：Claude Code《Plugins reference》2026-12-07 实拉）（全文见 references/knowledge-base.md）

## r1199B-1 · 导出是“已部署版本的结构存档”，不是可运行迁移（来源：pipedream.com/docs/workflows/export-workflows.md 6,640B，2026-12-09 r1199B 实拉；逐串命中 `Each workflow file contains the latest deployed version` / `skipped_never_deployed` / `It does not contain their data or credentials` / `Credentials and OAuth tokens are never exported` / `The authProvisionId identifies the account only inside your Pipedream workspace` / `The export includes the component key, but not its code`）（全文见 references/knowledge-base.md）

## r1199B-2 · manifest 全量入账 + 三态 + 告警：导出清单必须“一个都不能少地记账”（来源：同上；逐串命中 `lists every workflow in the project, including workflows that were not exported` / `exported` / `skipped_never_deployed` / `skipped_export_limit` / `schema` `project-export/2026.01` / `workflow_schema` `workflow.json/2026.01` / `project_hashid` / `exported_at` / `truncated` / `truncated_reason` / `warnings`）

## r1199B-3 · 双阈值配额与单飞：500 workflows 或 256 MB 先到先截，一项目同时只能一份导出（来源：同上；逐串命中 `maximum of 500 workflows or 256 MB ... whichever comes first` / `truncated` is `true` / `skipped_export_limit` / `move some workflows to a different project and export each project` / `Export runs one project at a time` / `Each project can have one export at a time` / `delete the existing project_export-<project_id>.zip` / `your plan must include File Stores`）

## r1200B-1 · 冷启动预热只省导入与建图：71× 总加速里 run 只占约 1×（来源：docs.langflow.org `lfx-prewarm` 32,074B，2026-12-09 实拉；逐串命中 `pre-warms core component imports` / `no benefit for single-shot` / `--freeze` / `not fork-safe`）
- **两层**：核心导入（导入组件类 + 跑一个无网络无线程小 flow）与流程预热（构建/完整执行指定 flow JSON）。
- **拆账**：总 4,709ms→66ms（71×），但 import 4,448→5.6ms（790×）、build 260→58ms（4×）、run 2.6→1.9ms（约 1×）。
- **边界**：只对长命进程、fork worker、warm snapshot 有意义；单次 `lfx run` 无收益。
- **选项**：`--freeze` 预热后 `gc.freeze()` 共享 COW 堆；`--unsafe-run-may-leak-connections` 完整执行但留活连接、非 fork-safe；`--skip-run` 只导包。
- 判据：**先问进程会不会复用**；一次性命令不预热，要 fork 不用留连接选项。提升层：工具/工作流。

## r1200C-1 · 升级检查六状态：只有 SAFE 自动写，CUSTOMIZED/RETIRED 必须人工决策（来源：docs.langflow.org `lfx-compatibility` 37,355B，2026-12-09 实拉；逐串命中六状态与 `langflow upgrade-check`）
- `[OK]` 一致；`[SAFE]` 升级保住连接与存值，`--write` 可自动；`[BREAKING]` 会丢连接/存值或需无人提供的输入；`[BLOCKED]` 类型在当前 LFX 构建缺失（常为 bundle 未装）；`[CUSTOMIZED]` 代码被改或更新被 dismiss，仅 `--strict` 下失败；`[RETIRED]` 运行时必失败，行内给退役版本与替代，`--write` 不动且非零退出。
- `lfx upgrade` 默认只读；`langflow upgrade-check` 在升级服务器前对数据库全量 flow 做只读体检；`--upgrade-flow=check/safe` 在 run/serve 时执行。
- `lfx~=1.14.0` 只跟补丁不跨 minor。判据：**能自动修的只有 SAFE**。提升层：工具/工作流。

## r1200C-3 · Agent 归档是下线不是删除：保留状态、断接入、恢复后仍要重新发布（来源：docs.n8n.io/changelog n8n 3.3 段 1,399,893B，2026-12-09 实拉；逐串命中 `archive an agent instead of deleting it` / `Show archived agents` / `Unarchive` / `archive_agent` / `includeArchived`）
- 归档=取消发布+断渠道+停定时，保留配置/版本/会话/执行日志/记忆/知识/渠道设置；列表默认隐藏，`Show archived agents` 才见；归档态只读、不可发布/运行。
- `Unarchive` 返回未发布态，必须重新 publish 才重连；永久删除须先归档。
- sub-agent 引用保留 `Archived` 徽标，调用报错要求恢复；MCP `archive_agent` 取代 `delete_agent`；导出参数 `includeArchivedWorkflows`→`includeArchived`。
- 判据：**归档前先查谁在调它**。提升层：工具/工作流。

## r1215A-3 · 升级按“影响级别 + 运行量”排序：Blocked 先修、最忙先修、won't fix 有终态（来源：n8n《n8n v3 is here - what you need to know》2026-12-02，32,344B / 7,209 字，2026-12-10 r1215A 本轮实拉；逐串命中 `Every issue has one, from 'Upgrade blocked' to 'Capability removed', so you know what to fix first` / `sort by most runs to fix your busiest workflows first` / `mark them 'won't fix' in one go` / `there's no direct path from 1.x to 3.x` / `Upgrade a test or staging instance first, then production` / `moving to 3.x is one way`）

- **影响级别决定修复顺序**：报告把问题归到 `Upgrade blocked` → `Capability removed`；先修挡升级的，再修能力被移除的。升级计划必须有“影响级别”列，只写 P0/P1 不写挡不挡升级，排序仍是拍脑袋。
- **按运行量排序**：同级别下先修跑得最多的；修一个高频流程等于消掉大部分暴露面。修复清单要带近 30 天运行次数，别把时间花在僵尸流程上。
- **won't fix 也要成批落终态**：报告支持批量迁移、通知 owner、一次性标 `won't fix`；每条发现必须有终态（已修/不会修/待定）和 owner，只留“待定”等于把风险留到升级当天。
- **跨大版本无直达路径**：1.x 先到 2.x 再到 3.x；升级单向，回退只能靠完整备份恢复。升级单要写“从哪版到哪版、经不经过中间版、回滚靠什么”。
- **先测试/预发再生产**：Cloud 也不自动跨大版本，保持原大版本直到主动切；没有预发验证记录的升级不算可执行计划。
- **报告可给 agent 做重复搬运，行为要人工复验**：报告能被 MCP 客户端读取并批量迁移；机器做“改配置、搬节点”，升级后行为等价仍要人跑关键路径。自动化只覆盖“改”，验收必须覆盖“跑”。
- **与既有迁移条目分工**：已有条目管破坏性变更三件套、数据库单向迁移、静默忽略与报告自查；本条补影响级别排序、按运行量排优先级、won't fix 终态、跨版本路径与预发顺序，重叠约 35%，独有增量 >65%。
- **提升层**：工作流/工具/可复用 Skill。触发词：Migration Report、Upgrade blocked、Capability removed、most runs first、won't fix、no direct path、one way、staging first。

## r1215C-1 · 无导入器的平台迁移：资产表→关键度排序→同输入双跑→切触发后暂停不删

- **来源**：Activepieces《How to Migrate From Gumloop to Activepieces by Hand》2026-12-10，180,193B / 19,394 字，2026-12-10 r1215C 本轮实拉；逐串命中 `Rebuild each Gumloop workflow by hand` / `there is no automated import` / `Inventory every workflow: its trigger, its steps, the apps it touches, who depends on its output, and how often it runs` / `Document each one well enough that someone else could rebuild it without opening Gumloop` / `Rebuild the smallest workflow first` / `Rank by criticality first, then by app count. The simplest valuable workflow goes first` / `run both side by side on the same inputs and compare outputs until they match` / `Switch the trigger to the new workflow, then pause the Gumloop one rather than deleting it` / `A rebuild has a real price in hours and risk, and a migration with no clear gain only spends both`。
- **按重建排期，不按导入排期**：两边都没有 export-to-import 时，每个流程都是一次手写重建；计划里不能出现“导入完成”，只能有“某流程重建并验收完成”。
- **工作流资产表九列**：流程名 / 触发方式 / 涉及应用 / AI 步骤 / 凭据 / owner / 月运行量 / 关键度 / 重建顺序；写到“别人不打开旧平台也能重建”的程度。
- **第一个按关键度选，不按复杂度选**：先做“应用少、凭据少、风险低，但坏了团队会立刻注意到”的最小有价值流程；同关键度再按应用数从少到多，不要拿无人关心的玩具流程练手。
- **双跑是唯一验收证据**：新旧吃同一批真实输入、逐字段比到一致；切流顺序固定“先切触发源 → 再暂停旧系统”，旧系统暂停而非删除，保留回退位。
- **先问不迁会怎样**：流程正常、团队熟悉、成本/托管/控制无推力时不迁；没有明确收益的迁移只花掉小时数与风险。
- **与既有条目分工**：Strangler 条目管代码模块叶→中→根，数据库条目管 expand-contract；本条补自动化平台无导入器的资产表、关键度排序、双跑验收、切触发后暂停不删、无收益不迁，重叠约 30%，独有增量 >70%。
- **提升层**：工作流 / 可复用 Skill。触发词：no importer、rebuild not import、workflow inventory sheet、criticality first、smallest valuable、side by side、switch the trigger、pause not delete、no clear gain。

## r1215C-3 · 迁移前盘“画布外依赖”：连接不随平台走、专用账号、旧 key 视为暴露、调用方最后改指

- **来源**：同上，2026-12-10 r1215C 本轮实拉；逐串命中 `Find credentials and webhooks that live outside the workflows` / `workflows hide dependencies in places the canvas doesn't show` / `every app the workflow touches needs a fresh connection created from scratch` / `an account dedicated to automation where you can, not a personal login that disappears when someone leaves` / `treat it as exposed once the migration ends` / `Revoke the old keys only after the side-by-side stage confirms the new flow is carrying the load` / `Only after the later side-by-side stage should you repoint real senders`。
- **画布只显示节点，不显示依赖**：迁移前单独盘三样——账号已保存连接、节点里粘贴的 API key、画布外调用旧 webhook URL 的系统；依赖清单必须含“谁在调这个 URL”。
- **连接从零新建**：每个应用都要重新授权；用自动化专用账号，不用个人登录（个人登录会随人离职失效，把流程变孤儿）。
- **旧 key 按已暴露处理**：它长期住在一个你正在离开的系统；吊销在双跑确认新流程承载负载之后，不是迁移一开始就删。
- **真实调用方最后改指**：试点只用手工构造的真实历史 payload 打新 webhook，旧发送方不动；双跑通过前旧流程仍是 source of truth。
- **切流后四类故障按因修**：sender 408→先立即应答再异步处理；payload 过大→传链接或拆请求；运行超时→拆小流程、裁慢步骤；认证/连接不存在→重连账号并用真实数据重跑。先修应答模式，避免 sender 重试造成重复运行。
- **与既有 webhook 条目分工**：已有条目管签名、幂等键、200 只代表准入；本条补迁移域外依赖盘点、专用账号、旧 key 暴露与吊销时机、调用方改指顺序、切流四症状，重叠约 30%，独有增量 >70%。
- **提升层**：工具 / 工作流 / 可复用 Skill。触发词：credentials outside workflows、saved connections、dedicated automation account、treat as exposed、revoke after side-by-side、repoint senders、inbound webhook callers、408、payload too large、connection not found。

## r1216A-1 · 环境不是“多开一个实例”，是三层各堵一个洞：构建隔离 / 变更留痕 / 单向晋升
- **来源**：blog.n8n.io《Why you need environments: how one tweak can have consequences》2026-12-01，43,363B / 14,234 字，2026-12-10 r1216A 本轮实拉；逐串命中 `One instance did three jobs` / `Test data was real data` / `There was no record of the previous version` / `There was no way back` / `n8n doesn't sync credential or variable values between environments, only stubs` / `users can't edit source-controlled resources in that instance. Changes have to arrive from Git` / `Pulling overwrites changes in n8n that aren't stored in Git, so push your work before you pull` / `n8n also pushes the saved version of a workflow, not the published one` / `n8n recommends against pushing to and pulling from the same instance`。
- **单实例三职=环境缺失**：同一实例同时做构建、测试、生产；测试数据就是真实数据；没有上一版记录；坏了只能凭记忆重建。判据：一次改动同时负责“试”和“跑”，就没有环境。
- **第一层：两实例+生产受保护+凭证值各自配**：开发/生产分实例，开发连沙箱 CRM；`Protected instance` 打开后生产源码受控资源不可手改，只能从 Git 来。环境只同步 credential/variable stubs，值必须各实例自己填。判据：验收是“生产不可手改 + 两套凭证值不同”，不是“有两个 URL”。
- **第二层：Git 记作者与一句话变更，push 的是保存版不是发布版**：每次 push 选中工作流、tag、凭据/变量桩，形成有作者和 message 的 commit；pull 会覆盖不在 Git 里的改动，必须先 push；push 的 saved version 还要在生产单独 publish。判据：“Git 里有”只证明草稿在。
- **第三层：晋升门在 Git 的 merge，回滚是 revert 后 pull**：多实例多分支=PR 合并后生产 Pull，安全层厚、支持 >2 实例但手工多；多实例单分支=一实例 push 另一实例 pull，快但误推可直达生产。回滚在 Git provider revert 那次 merge，再 Pull。官方不建议同一实例既 push 又 pull，工作流应单向。判据：谁批准上线发生在 merge，不在 n8n 发布按钮。
- **何时值得上**：一个人周末实验一个实例够；一旦有别人依赖，就必须先决定在哪构建、在哪测试、谁批准。第一步两个环境 + 一种分支模式，团队变大再加 Protected instance 与 review。判据：先有依赖者，再有环境。
- **与既有发布条目分工**：已有条目管发布说明、依赖破坏面、版本与回滚语义；本条补环境三层职责、Protected instance、stubs 与值分离、单向流、merge 门与 revert+pull 回滚。重叠约 35%，独有增量 >65%。
- **提升层**：工作流 / 工具 / 可复用 Skill。触发词：environment、Protected instance、credential stubs、push before pull、saved not published、multi-branch、single branch、revert then pull、one-way flow。

## r1216C-2 · API 契约冻结与三模式输入约束

- **契约冻结=破坏性变更要走流程**：Workflow API 从 beta 转正式并冻结；客户端按版本钉住，每次破坏显式列清单与迁移路径。判据：发布门问“改契约没有”，不是“是不是 GA”。
- **三模式返回身份不同**：sync 返回 outputs+session_id；background 先返 job_id，再 GET 读结果、POST stop、GET events；stream 走事件流。判据：按模式写三套处理，不能拿 sync 字段解析 background。
- **输入约束逐模式**：globals 只在 sync 收；stream/background 带 globals 返回 422；stream_protocol 必须是已注册 adapter，未知值 422。判据：发送前按模式校验；422 是契约拒绝，不重试。
- **破坏性变更单列**：X-LANGFLOW-GLOBAL-VAR-* header 不再接受，改 JSON body globals；Python 3.10 EOL 不再支持；3.15 仍 preview。判据：升级前扫旧 header、Python 版本、模式专属参数。
- **契约测试钉版本**：x-api-key、JSON body、三模式结构、422 条件写成可重复用例；升级先跑用例，不靠上次能通推断。
- **与既有条目的分工**：已有条目管三模式与鉴权、同步/异步/流式选择；本条补冻结的发布门含义、返回身份差异、逐模式输入约束与 422、两项破坏性变更前置扫描、契约用例。重叠约 40%，独有增量 >60%。
- **提升层**：工具 / 工作流 / 可复用 Skill。触发词：API contract frozen、sync stream background、job_id、stop job、job events、registered adapter、422、globals field、X-LANGFLOW-GLOBAL-VAR、Python 3.10 EOL、contract tests。
## r1217C-1 · 外壳操作一律按“现状 → 目标 → 只补差值”实现：任何残留都要能被下一次运行证明已过期（来源：GitHub `backnotprop/pstack`·`skills/principle-make-operations-idempotent/SKILL.md`（SHA `7c61fe4b203bfae1de7db570af4c57fd0ba0a3d3`），2026-12-10 r1217C 本轮实拉；逐串命中 `Design every state-changing operation to converge to the correct state however many times it runs` / `Derive each step from the state that exists, not from what the previous run meant to do` / `Read the current state, compare it to the goal, and apply only the difference` / `Anything a run leaves behind ... must be recognizable as stale by the next run` / `by evidence that holds wherever the previous run could have stopped` / `Write to a temporary path and rename it into place` / `what happens if this runs twice? What if the previous run crashed at every possible point?` / `If the answer depends on what was left behind, add a reconciliation step`；与 `wb-agent-native-cli` 的「重试安全：幂等 + dry-run + 机器可读成功输出」重叠约 30%，那条管 CLI 副作用契约，本条管发布/恢复/迁移步骤的状态收敛与残留可判）

- **现状推导**：读当前 → 对比目标 → 只补差值；依赖上次意图会在崩溃点重复或漏做。
- **残留可证过期**：锁/临时文件/半写记录/认领作业带内容哈希、版本、时间戳+归属或目标状态，证据要在上次可能停下处都成立；"看起来像残留"不算。
- **原子写入**：临时路径写、校验、rename 就位；原地半写会留下既非旧态也非新态的文件。
- **两次+崩溃点测试**：答案取决于"留下了什么"就加对账步骤。
- **与 wb-agent-native-cli 分工**：那条管 CLI 副作用/重试契约，本条管发布/恢复/迁移的状态收敛，重叠约 30%。
- **提升层**：工作流 / 可复用 Skill。触发词：idempotent、runs twice、converge、apply only the difference、stale leftover、temp path rename、crashed at every point、reconciliation。

## r1218A-3 · 计划内重写按终态收敛：过渡期可断，但断点必须声明、可逆、完成时全量验证（来源：GitHub `backnotprop/pstack`·`skills/principle-outcome-oriented-execution/SKILL.md`（SHA `c49be0bc74783f0dee013101365ae09b2abb48a2`），2026-12-10 r1218A 本轮实拉；逐串命中 `Optimize for the intended, verifiable end state rather than preserving smooth intermediate states` / `Keeping every intermediate step fully stable often creates temporary compatibility code that becomes long-lived debt` / `Prioritize end-state integrity over transitional stability` / `Intermediate breakage is acceptable when it is planned, scoped, and reversible` / `Use this for planned rewrites and migrations with explicit phase boundaries` / `Declare where temporary breakage is acceptable` / `Keep high-signal checks for actively touched areas while migrating` / `Require full static and runtime verification at plan completion`）

- **终态优先**：优化可验证终态，不为每步平滑制造临时兼容代码；过渡代码必须有删除日期与条件。
- **断点三条件**：计划内、范围受限、可逆；缺一改用 expand-contract / Strangler 并存迁移。
- **阶段化验证**：迁移中只盯 touched area 高信号检查，收口时全量静态+真实运行验证。
- **适用边界**：只用于有计划阶段边界的重写/迁移；在线用户、无回退位、外部契约连续的场景不适用。
- **分工**：r1215C 管平台迁移与切流；本条管计划内代码重写的终态收敛与阶段门。
- **提升层**：工作流 / 可复用 Skill。

## r1221C-3 · Agent 生命周期七阶段：每阶段有门，退役要写进计划（来源：Dify《AI Agent Lifecycle Management: Stages, Challenges, and Best Practices》`https://dify.ai/blog/ai-agent-lifecycle-management`，2026-12-10 r1221C 本轮实拉；逐串命中 `1. Plan` / `2. Build` / `3. Test` / `4. Deploy` / `5. Operate` / `6. Improve` / `7. Retire` / `Keep a small set of representative cases and expected outcomes` / `Match oversight to impact` / `Make retirement part of the plan`）

- **★七阶段各有一道门，不能跳到“上线”再补**：Plan 定 task / owner / success criteria / limits，并先问“更简单的规则能否可靠处理”；Build 连 instructions / model / knowledge / tools / safeguards；Test 覆盖普通请求+缺信息+过期政策+工具失败+需人工审批，看步骤不只答案，留一小套代表案例与预期结果；Deploy 小范围发布、有 owner、有 fallback、记录上线版本；Operate 看真实请求的任务完成、错误、时延、成本；Improve 先找受影响请求与根因，改知识/指令/工具后重测再发，也可缩范围或转人工；Retire 通知用户、禁用、撤权、留记录。→ 判据：**每个阶段缺门，问题就会延迟到生产才暴露**。
- **★每个 agent 一张轻量生命周期记录**：purpose / owner / current version / connected data & tools / permitted actions / test results / recent review decisions。→ 判据：**下一个人能凭这张表说清“它为什么这样运行”**；记录不必复杂，但必须能交接。
- **★监管强度按影响配，不搞一刀切**：只起草建议的 agent 用轻量复查；会改客户记录或触发付款的 agent 要更严的测试、审批与复查频率。→ 判据：**所有 agent 一套监管=没有监管**；先写清它能访问什么、错了会怎样，再定检查强度。
- **★退役是计划的一部分，不是失败后的临时动作**：先定谁能禁用、访问怎么撤、工作谁接管；任务消失、被新流程替代、维护不划算时就退；无明确目的或 owner 的 agent 不能因为还在跑就保留。→ 判据：**没有退役路径的 agent 最终会变成无人负责的活连接**。
- **与 r1216A-1 的分工**：那条管三层环境、生产保护与发布晋升；本条补**七阶段门、生命周期记录、按影响配监管、退役清单**，重叠约 30%，独有增量 >70%。→ **提升层**：工作流（Agent 全生命周期治理）/ 可复用 Skill（阶段门检查单与生命周期记录模板）。触发词：agent lifecycle、Plan/Build/Test/Deploy/Operate/Improve/Retire、representative cases、limited release、fallback、oversight to impact、retirement plan、named owner。

## r1222B-1 · 状态升级不是换包：数据库契约、双向版本门、备份可验、恢复不在原地（来源：OpenClaw《Versioned state, guarded upgrades》`https://docs.openclaw.ai/start/why-openclaw/versioned-state-guarded-upgrades`，2026-12-10 r1222B 逐字复拉 550B；逐串命中 `Runtime state is database-first` / `a build refuses to open a database newer than itself` / `refuses targets whose declared schema support is older than your on-disk databases` / `single owner of file-to-SQLite migrations and records a receipt` / `restore never happens in place` / `crashes deliberately resume nothing` / `missing or inconsistent registry data is an error, never a fallback to latest`）

- **★运行时状态数据库优先，JSON sidecar 不得当活动状态**：一个全局 SQLite + 每个 agent 一个库；书面契约明确 runtime code 不读写 JSON sidecar，契约由 CI 机器校验。→ 判据：**两套状态源并存，迟早出现“文件改了、库没改”**；迁移只能用单一入口。
- **★schema 版本是双向门，不是单向兼容**：数据库带两处版本契约；构建拒绝打开比自身新的数据库；更新器拒绝 schema 支持比磁盘库更旧的 target。没有 schema 元数据的旧包无法预检，不能假设能升。→ 判据：**“新代码读旧库”和“旧代码读新库”都要判**；只防一个方向，另一半会在回滚时爆。
- **★迁移只有一个 owner，并且每次留 receipt**：`doctor --fix` 是 file-to-SQLite migration 的唯一拥有者，每次迁移记录 receipt。→ 判据：**迁移散落在启动脚本/插件/手工命令里，失败后无法知道哪一步做过**；receipt 是恢复与审计的锚点。
- **★备份要可验，恢复不能原地覆盖**：SQLite 备份走 online-backup API，创建与发布时都做完整性和哈希校验；整包哈希不绑定普通文件载荷，所以恢复不能 in-place。→ 判据：**备份文件存在 ≠ 可恢复**；先验哈希与完整性，再恢复到旁路路径，确认后再切换。
- **★优雅重启与崩溃恢复是两套策略**：优雅关停后，每个仍在运行的 root session 发一条普通 resume 输入；崩溃则故意不恢复任何 session；crash-loop breaker 保持 control plane 可达，但抑制 channel autostart。→ 判据：**“重启后自动接着跑”只适用于优雅关停**；崩溃后盲目重放会把半完成副作用再执行一遍。
- **★发布走不可变包与保守通道，缺数据就报错不回退 latest**：四条通道（stable / extended-stable / beta / dev）+ 日历版本 + 不可变 npm publish；extended-stable 重新抓取并校验所选精确包，registry 缺失或不一致直接报错，绝不 fallback `latest`；发布串行化并有 Sigstore/npm provenance。→ 判据：**“找不到指定版本就装最新”是把可复现升级变成赌博**；升级目标必须可预检、可验证、可回滚。
- **与既有发布/回滚条目的分工**：既有条目管 canary/回滚/版本钉住；本条管**有状态 agent 的数据库契约、schema 双向门、迁移 receipt、备份验证与崩溃恢复策略**，重叠约 35%，独有增量 >65%。→ **提升层**：工作流（有状态升级与恢复）/ 工具（schema 门与备份校验）/ 可复用 Skill（升级前检查单）。触发词：database-first、schema two-place version、build refuses newer DB、doctor --fix receipt、online-backup hash、restore never in place、graceful resume、crash resume nothing、crash-loop breaker、never fallback latest。

## r1225C-3 · 模型/工具名退休有三档，不是“能用/不能用”两档：硬下线、自动路由别名、规范名；调用成功不能证明已迁移（来源：deepseek-plugin.org/news《DeepSeek News, Official Dispatches & Fact-Check Watch》2026-12-10 本轮实拉；逐串命中 `The active API model IDs are deepseek-flash and deepseek-v4-pro` / `only deepseek-v4-flash and deepseek-v4-flash-vision-exp still auto-route` / `Both are retired. ... Update all configs immediately` / `API name remains deepseek-flash; legacy deepseek-v4-flash routes automatically`）

- **★退休状态至少三档**：① 规范名（应迁移到）；② 自动路由别名（旧名仍能调通，但已被静默转到新模型）；③ 硬下线（旧名直接报错/404）。三档的验收动作完全不同。→ 判据：**只写“已弃用”不够**；不写清属于哪档，读者会把“还能调通”当成“没影响”。
- **★自动路由别名最危险：调用成功是假阳性**：`deepseek-v4-flash` 仍自动路由到现行模型，旧配置不改也能跑；但模型行为、价格、上下文上限可能已变。→ 判据：**迁移验收必须断言“请求里发的是规范名”，不能只断言“返回 200”**；否则永远发现不了配置还钉在别名上。
- **★硬下线要单独测“预期失败”**：`deepseek-chat` / `deepseek-reasoner` 已 retired，配置里残留就应报错；测试要断言错误类型与提示，而不是等人肉发现。→ 判据：**迁移清单同时列“必须成功的规范名”和“必须失败的旧名”**，两组用例缺一不可。
- **★别名表要带替换目标与生效日**：每行写 `旧名 → 新名 / 档位 / 生效日期 / 验收断言`；只写“改用新模型”而不写旧名映射，代码里散落的旧名永远搜不干净。→ 判据：**没有映射表的弃用通知，只是一句公告**。
- **与既有外部工具名漂移分工**：已有条目分“改名=静默找不到、下线=运行时报错”两档；本条补**第三档“自动路由别名”与“成功≠已迁移”的验收断言**，重叠约 45%，独有增量 >55%。→ **提升层**：工作流（弃用迁移与验收）/ 可复用 Skill（别名映射表）/ 工具（配置扫描）。触发词：active model IDs、auto-route、legacy alias、retired、update all configs、canonical name、expected failure、migration assertion。

## r1229B-3 · 备份与迁移副本是秘密的第二份拷贝：capture 目录默认排除、迁移原件默认包含、删 agent 本地 auth 不撤销共享登录（来源：OpenClaw `gateway/security/secrets-and-storage` 273,022B / `be8b6fc33904`，2026-12-11 r1229B 本轮实拉；逐串命中 `OpenClaw's ordinary backups and support exports exclude this directory` / `By default, openclaw backup create archives include originals that sit inside the backed-up directories, and --exclude-migration-backups omits them` / `Existing captures are never overwritten, may be kept until they are retired, and may contain the same secrets as their sources` / `Removing only agent-local auth tables or legacy auth-profiles.json files does not remove shared model sign-ins` / `Full archives preserve both stores`）

- **★“备份=安全副本”要改成“备份=又一份秘密”，排除项要逐项确认**：常规备份与支持包默认排除 `<stateDir>.update-captures/`（它在 state 目录旁边而不是里面）；但 `backup create` 默认会把**位于被备份目录内的 pre-startup-migration 原件**一起打包，需要 `--exclude-migration-backups` 才排除。→ 判据：**默认包含 vs 默认排除取决于路径位置，不取决于“是不是秘密”**；发备份前逐目录问一句“这里面有凭据副本吗”。
- **★capture 永不覆盖、可留到退役，且可能和源一样含密钥**：原文明确 existing captures are never overwritten、may contain the same secrets as their sources；最新 sealed Doctor capture 永远保留。→ 判据：**轮换密钥后要清点 capture 与迁移原件**；只改现役配置，旧值仍躺在磁盘上，等于没轮换。
- **★删掉 agent 本地 auth 表不等于吊销共享登录**：只删 agent-local auth tables 或 legacy `auth-profiles.json` 不会移除 shared model sign-ins；完整归档同时保存两处。→ 判据：**“已删除凭据”要按存储位置逐个断言**；删一处就宣布吊销，是最典型的假阴性。
- **★备份计划要配一张凭据存储地图**：页面列出 WhatsApp `creds.json`、Telegram `tokenFile`（只接受常规文件、拒绝符号链接）、Slack tokens、pairing allowlist（共享库）、shared/agent-local model auth profiles、MCP OAuth stores、legacy `oauth.json`。→ 判据：**没有这张图的备份/迁移计划一定漏 store**；恢复后“能登录”与“登录的是同一个账户”要分开验。
- **与既有条目的分工**：`r822C` 管 `sandboxes/**` 沉淀文件副本与组可写 state root；`r955C-4` 管 capture 作为证据与恢复授权；`r1048A` 管 migration originals 的清理作用域；本条管**备份产物里的秘密副本与“吊销完整性”**，重叠约 35%，独有增量 >60%。→ **提升层**：工具（备份排除参数）/ 工作流（轮换后清点）/ 可复用 Skill（凭据存储地图）。触发词：update-captures、exclude-migration-backups、never overwritten、same secrets as their sources、shared model sign-ins、full archives preserve both stores、credential storage map。

## r1241A-1 · 复核基线：不重复报、不阻塞、只读变更单元（来源：GitHub `cloudflare/security-audit-skill` README，2026-12-11 r1241A 实拉）

- baseline = 每个被复核文件的内容 id ＋ 本轮全部发现。
- 已知缺陷落在本次改动文件里：不重复报，也不据它阻塞合并。
- 增量轮只读文件变过的单元；仍存在的缺陷保留原 id（可跨轮追踪）。
- 实测增量约占全量 13% 单元 / 16–20% token。
- 提升层：工作流 + 工具。触发词：baseline、content id、--stale-only、已知缺陷不阻塞。

### r1247A-1 · API 进 GA 就冻结契约：三种调用模式各有一套产出物，非法组合必须 422 而不是静默忽略（来源：Langflow《Langflow 1.14 released》，2026-12-08，2026-12-11 r1247A 实拉 6,383 字；逐串命中 `The API contract is now frozen` / `runs a flow in sync, stream, or background mode` / `A sync response, and a completed background result, include outputs and session_id` / `stream mode delivers events` / `Submitting a background run returns a job_id` / `read a background job's results with GET /api/v2/workflows?job_id` / `stream_protocol must name a registered adapter. An unknown value returns 422` / `A stream or background request that includes globals returns 422`）

- **★一个端点三种模式，产出物不同，客户端必须先声明再解析**：`sync` 等完成返回单个 JSON（`output.text`）并带 `session_id`；`stream` 只发事件；`background` 立刻返回 `job_id`，结果要另取（`GET ?job_id` 读结果、`POST /stop` 停、`GET /{job_id}/events` 读事件）。→ 判据：**按“一个响应结构”写客户端，切到 stream/background 必然解析崩**；调用前先选模式，再按该模式的字段契约解析。
- **★只在某模式合法的参数，进错模式要报 422，不能当没看见**：请求级变量 `globals` 只在 `sync` 接受，`stream`/`background` 带 `globals` 直接 422；`stream_protocol` 必须是已注册适配器，未知值同样 422。→ 判据：**静默丢弃参数的 API 会把“没生效”伪装成“成功”**；参数-模式矩阵要逐格测，含“故意传错模式”的负例。


### r1247C-3 · 技能分发要认“唯一通道”：插件装带命名空间前缀、与手动复制不可并存、第三方市场会漏脚本（来源：GitHub `KKKKhazix/khazix-skills`·`README.md`（23,364★，2026-12-11 r1247C 一手实拉 11,889 字符；同日 Trending 第 5，175 stars today）；逐串命中 `插件装出来的 Skill 会带 khazix-skills: 前缀` / `插件和手动复制选一种就行，别两边都装，免得列表里出现两份一样的` / `有些第三方市场同步慢，或者会漏掉里面的脚本和资料，完整版都以这个仓库和 Release 为准` / `第三方插件目录默认不自动更新` / `打开 Enable auto-update` / `装的时候把整个 Skill 文件夹一起放进去，别只复制单个 SKILL.md`）

- **★同一技能只留一条安装通道**：插件安装会产生带命名空间前缀的名字（如 `khazix-skills:leader`），与手动复制到 `~/.agents/skills/` 的副本并存时，技能列表会出现两份同名能力，触发面与版本都不可控。选定插件或手动其一，卸载另一条。
- **★“市场里有”不等于“包是完整的”**：第三方市场同步可能滞后，或漏掉技能包内的脚本与参考资料；完整版以源仓库与 Release 为准。装完先验证 `scripts/`、`references/` 是否到位，再判断技能能不能干活。

## r1263C-1
- **（r1263C-1）降级是不支持操作**：有待结算批量组时切到旧版本，整个物理 vault 全分区读写（含附件）被阻塞，只剩历史与变更检查；须切回支持版本并用 source request ID 续跑；组结算后旧读端仍可能显示过期徽章。（来源 OpenClaw《Knowledge local history》）

## r1264C-2
- **（r1264C-2）证据迁移干跑**：dryRun:true 只报字节/关联数且不发布；替换证据须同时保住历史 Timeline 与当前 State，annotation 证据自动保留；不因正文未提及删源；执行带同批前置并回读校验；expanded 是新修订非降级；无自动批量迁移/剪枝/删源。（来源 OpenClaw《Knowledge evidence》）

## r1265C-3
- **（r1265C-3）冷清单≠已加载、安装≠运行成功**：plugins list 只证明可发现，不证明运行中 Gateway 已导入；安装可保存但运行时启动失败，修好后 Reload，不重装；Reload 不重建已编译捆绑代码。替换已启用插件：校验元数据配置→暂停新调用→最多 60 秒等在飞且旧代活跃→超时失败一次并恢复调用；否则停服务排空关闭再注册；发布前失败可自动用旧代码+旧配置回滚（不改外部配置文件）。（来源 OpenClaw《Manage plugins》）

## r1270C-1 · 自动化上线四步闸：生成 → 真跑一次 → 确认 → 启用，验收落在目标渠道的真实消息上（来源：GitHub `langbot-app/LangBot`·`README.md`，SHA `e45687fe6c3b0ff39ee555e88b3b8613ea7898e5`，2026-12-12 r1270C 经 GitHub MCP 实拉；逐串命中 `builds the flow on the canvas, runs a test and enables it after you confirm` / `verify a real message and reply on my target chat app` / `reuse an existing instance when possible`；全库 `verify a real message` 1、`runs a test and enables` 0）

- **★四步上线闸：生成 → 真跑一次 → 确认 → 启用**：工作区助理按需求在画布上**生成流程**，随后**跑一次测试**，**用户确认后**才**启用**（`it builds the flow on the canvas, runs a test and enables it after you confirm`）。→ 判据：**保存≠生效、测试通过≠已启用**；"启用"必须是显式的人工确认步骤，不能由生成动作顺带完成。
- **★验收落在目标渠道的真实消息上**：部署/接入类任务的验收动作写成"**在目标聊天应用上验证一条真实消息与真实回复**"（`verify a real message and reply on my target chat app`）。→ 判据：**本地模拟跑通不算验收**；验收必须穿过真实渠道的鉴权、路由与回复链路，否则上线即暴露"本地好好的"问题。
- **★复用优先于新建**：同一契约要求"**能复用现有实例就复用**"（`reuse an existing instance when possible`）。→ 判据：**先查在跑实例再谈部署**，重复部署会带来两套状态与两份配置漂移。
- 与 `wb-debug-loop` §启用闸（r1255C-2）重叠约 45%（都讲"不达标不启用"）；独有增量是**四步顺序、真实渠道验收、复用现有实例**，>50%。
- **提升层**：工作流（上线闸顺序）/ 工具（目标渠道验收脚本）。触发词：builds the flow on the canvas、runs a test and enables it after you confirm、verify a real message、reuse an existing instance。

## r1272C-3 · 契约变更用“生成客户端”做破坏性门禁；退役要一次做完，例外进带理由的豁免清单（来源：GitHub `CopilotKit/OpenBot`·README，SHA `74f08c64`，2026-12-12 r1272C 实拉）

- 原文 `CI fails a pull request whose spec breaks an existing client`：客户端由 spec 生成，破坏性由生成结果暴露；全库 `breaks an existing client` 0。
- 退役 `except those that stay outside it for a named reason`：要么删要么进清单写理由，避免永久双轨。
- `api/client-boundary.allow.ts` 的 `STAYS` 收 sign-in / runtime / machine callbacks / webhooks / health checks：例外是设计不是漏网，审查时查清单理由。
- 提升层：工作流/可复用 Skill。触发词：breaks an existing client、STAYS、双轨、迁移验收。

## r1280B-1 · 把"只联网到这几个出口"写成测试守门，而不是文档承诺（来源：GitHub `mksglu/context-mode`·`README.md`，SHA `85b89dba5c380b5f42eefd56076f24d8028e181a`，37K stars，2026-12-13 r1280B 经 GitHub contents API 实拉；逐串命中 `The guard test D-PRIVACY-NET-1 ... scans the source for HTTP clients, sockets, DNS lookups, git network calls and gh or npm spawns` / `It flags each new call site, so this table stays true` / `Doctor and the debug report remove secrets by their structure before they print` / `zero telemetry`）

- **★"零遥测/只连四个出口"由测试守着，不靠自觉**：`D-PRIVACY-NET-1` 扫源码里的 HTTP 客户端、socket、DNS 查询、git 网络调用、gh/npm 子进程，**每出现一个新调用点就报警**（`It flags each new call site, so this table stays true`）。→ 判据：凡是"本工具只对外连 X"的声明，都要有一条扫源码的测试固定住；只写进文档的承诺，下个版本就会被悄悄破坏。
- **★网络清单要写到"何时、由谁发起"**：原文四类——①`ctx_index` 抓 URL（由 agent 请求触发）；②`doctor` 读 npm dist-tags（`git ls-remote` 兜底）；③`upgrade` 跑 `npm i -g` 或 `gh issue create`；④安装/更新时走 agent 自己的命令。→ 判据：审计第三方技能/插件时，按这四类逐条问"触发条件是什么、能不能关"，比看一句"隐私友好"有用。
- **★隐私清单是活文档**：测试通过＝清单仍真；测试失败＝要么改代码、要么改清单，二选一，不许放着。→ 判据：把"声明—测试"配成对，任何一侧漂移都会被 CI 抓到。
- **★调试报告按结构去敏**：`remove secrets by their structure before they print`——按字段结构识别密钥与邮箱，不靠正则猜关键词。→ 判据：要外发诊断包时，先去敏再落盘；靠"扫 `sk-` 开头"会漏掉结构化但无前缀的凭据。
- **与既有条分工**：`skills-security-check` 已有对抗性验证与留存面（r1280A-3）；本条管**把声明固化成测试门禁**，重叠约 25%。
- **提升层**：工作流（发布门禁）／可复用 Skill（"声明—测试"对照表）。触发词：guard test、D-PRIVACY-NET-1、new call site flagged、zero telemetry、网络出口清单、structure-based secret removal。


## r1283A-2 · 发布验收要验"用户真正装上的那个包"：包验收与源码 CI 分离，安装后再算一次树预算，首个失败不许降级（来源：docs.openclaw.ai `ci/release-validation/package-acceptance`（52,658 字符清洗正文），2026-12-13 r1283A 实拉；逐串命中 `normal CI validates the source tree, while package acceptance validates a single tarball through the same Docker E2E harness users exercise after install or update` / `installs that exact artifact through the public Linux installer under npm 12 in an isolated home/prefix, then verifies the CLI version and lifecycle-completion guard and enforces the installed-package tree budget` / `counts the root and every directory entry without following symlinks` / `Hardlinked paths count separately` / `per-platform optional-dependency variance` / `Selected lanes keep their first failure; callers cannot downgrade a failing test to a warning`；全库 `树预算` 0、`tree budget` 0）

- **★源码 CI 与包验收回答两个问题**：前者问"这棵树对不对"，后者问"用户装上的那个 tarball 能不能用"（`validates a single tarball through the same Docker E2E harness users exercise after install or update`）。→ 判据：凡是要分发的产物，必须有一条**只吃产物、不吃源码树**的验收车道；只跑源码 CI 等于没验过安装包。
- **★安装路径要用用户那条，且隔离**：通过**公开 installer**装进**隔离的 home/prefix**，再验 CLI 版本与生命周期完成守卫（`isolated home/prefix` / `lifecycle-completion guard`）。→ 判据：验收脚本自己 `npm pack && node index.js` 是假验收；它绕开了用户在装包时真正会踩的路径与残留。
- **★完整性门单点校验，下游不重复全检**：解析处算 SHA-256 并写进步骤摘要，后续传输只比对该值、不重做整包检查（`does not repeat the resolver's full tarball check`），Docker 导入保留自己的完整校验。→ 判据：同一份完整性证据不要在多处重复计算，但**每一道跨边界的搬运都要有自己的对账**。
- **★tarball 校验看不到依赖展开后的体积**：所以再加一道"安装后树预算"——计**根节点与每个目录项、不跟随符号链接、硬链接单独计**（`without following symlinks` / `Hardlinked paths count separately`）。→ 判据：只看压缩包大小会被"依赖膨胀"骗过；预算要落在安装后的真实文件树。
- **★平台可选依赖差异会造成"能装但超预算"的假红**：`per-platform optional-dependency variance` 比日常依赖升级波动更大，检查会失败、而每个 updater 仍能装。→ 判法：树预算按平台分别设阈值并把最大贡献项列出来，别用一个全局数字跨平台判死刑。
- **★多车道准备一次、跑时分叉；首个失败保持失败**：包与共享镜像只准备一次，再并行 fan-out 到多个目标 Docker 车道；`Selected lanes keep their first failure; callers cannot downgrade a failing test to a warning`。→ 判据：**"失败可降级为警告"是验收门最常见的自欺**——调用方没有这个权限，写进契约里。
- **与既有条分工**：`wb-release-maintain` 已有 r441B 批量退役三闸、r1264C-2 干跑证据迁移、r1272C-3 契约破坏性门禁；本条管**产物级验收与安装后预算**，重叠约 30%。
- **提升层**：工作流（发布验收车道）／工具（安装后树预算脚本）。触发词：package acceptance、installed package tree budget、isolated prefix、first failure、cannot downgrade、optional-dependency variance。
## r1284A-2 · 改动验收三件同报：主任务、副作用、旧能力回归；环境先与真实实现对拍（来源：Hugging Face `rick00767/homeguard` 2026-12-09，正文 22,463 字符，2026-12-13 r1284A 本轮实拉；逐串命中 `1,521 of 1,521 automation checks` / `solved 61% per try, up from 40%` / `Safety violations fell from 2.9% to 0.9%` / `ARC-Challenge fell from 96.0% to 86.8%` / `A 16-step chat-only LoRA brought it back to 94.8%`；全库 `Home Assistant` 0 命中）

- **★模拟环境先与真实实现对拍，不一致不许开工**：自建 Home Assistant 环境要与真实 Core 2026.12.0 在 `1,521 of 1,521 automation checks` 上完全一致。→ 判据：**环境不保真，练出来的提升只是环境的提升**；对拍项要能枚举、能全过，不能只抽样。
- **★一次改动要同表报三项，缺一项就是没测**：400 道没见过的新房任务 61% / 原 40%（主任务↑）＋安全违规 `2.9% to 0.9%`（副作用↓）＋ARC-Challenge `96.0% to 86.8%`（旧能力↓）。→ 判据：**只报主任务涨的改动不算通过验收**；副作用与回归必须同表，否则是选择性汇报。
- **★能力回归用最小补丁修，不推倒重来**：`A 16-step chat-only LoRA` 把 ARC 从 86.8% 拉回 94.8%，主任务不回退。→ 判据：发现退化先找最小补丁面，补完再复测主任务没被拖回去。
- **★约束进分数，不进提示词**：安全三条白话策略做成 White Circle 奖励项、权重 0.2，与代码 grader 1.0 并列。→ 判据：**写在提示里的约束只是建议，写进评分表的才是约束**；权重直接决定愿意拿多少任务成功率换安全。
- **★判官不可用按中性处理**：判不了记 neutral，避免"判官抖动＝答案不合格"。→ 判据：验收链路里的第三方判官必须有"不可用"档，默认 0 会把基础设施故障算成质量。
- **与既有条分工**：`r1214` 生命周期、`r441B` 退役三闸、`r1264C-2`/`r1272C-3` 管发布闸与退役边界，本条只补**改动验收的三项同报、环境对拍与回归补丁**，重叠约 30%，独有增量 >65%。→ **提升层**：工作流（改动验收表）／可复用 Skill（对拍清单 + 回归补丁模板）。触发词：1,521 of 1,521、61% vs 40%、safety violations 2.9%→0.9%、ARC 96.0→86.8、16-step LoRA、reward weight 0.2、neutral。

## r1286A-2 · 提交前闸门靠「技能名」挂载，不是靠提醒自己：verify/simplify 三条件缺一即静默失效（来源：Claude Code《Extend Claude with skills》`https://code.claude.com/docs/en/skills.md` 111,582 字符，2026-12-13 r1286A 实拉；逐串命中 `commit instructions tell Claude to run it right before each commit, except for changes to docs or tests` / `Bundled skills, plugin skills, and skills from your claude.ai account don't count` / `disable-model-invocation: true` / `Turning it off removes this instruction together with the rest of the built-in commit and PR instructions`；全库 `includeGitInstructions` 在发布侧 0 命中）

- **★约定名即钩子**：会话启动时若存在名为 **`verify` 或 `simplify`** 的技能，内置 commit 指令会要求**每次提交前先跑它**，**docs/tests 改动除外**（需 v2.1.286+）。→ 判据：**"每次提交前自检"这类纪律要落到约定名上**，别写成提示词里的一句叮嘱。

- **★三个条件同时成立才生效**：① **位置**——来自 enterprise / personal / project 三处，或同名的 `.claude/commands/` 文件；**bundled 技能、plugin 技能、claude.ai 同步来的都不算**；② **可被模型调用**——设了 `disable-model-invocation: true` 就收不到这条指令；③ **git 指令未关**——关掉 `includeGitInstructions` 会连同内置 commit/PR 指令一起消失。→ 判据：**闸门不响先查这三条**，而不是怀疑模型不听话。

- **★改名等于悄悄关闸**：闸门挂在名字上，所以把 `verify` 改成 `verify-app` 后整条纪律静默消失，没有任何报错。→ 判据：**把约定名写进守卫清单**（新建/重命名技能时比对），并在 CI 里检查"这个名字还在不在"。

- **★豁免面要显式**：只豁免 docs 与 tests；其它改动一律先跑。→ 判据：**豁免清单越短越可信**，想放宽就把它写进技能正文的边界段，而不是关掉闸门。

- **与既有条分工**：`r1284A-2` 管"改动验收三项同报"（测什么）、`r1283A-2` 管"验用户装上的包"（验哪份）、本条管**闸门怎么被强制触发**（谁保证每次提交都跑），重叠约 20%，独有增量 >75%。→ **提升层**：工作流（提交前验收的必然触发）／可复用 Skill（命名闸门 + 三条件体检）。触发词：verify before commit、simplify、disable-model-invocation、includeGitInstructions、bundled 不算、rename 静默失效、docs/tests 豁免。

## r1286C-2 · 插件出包的四步只保证「三处一致」，元数据必须是常规 UTF-8 文件，坏 id 连目录都不建（来源：OpenClaw《Author plugins》`docs.openclaw.ai/cli/plugins/authoring` 242,829 字符，2026-12-13 r1286C 实拉；逐串命中 `plugins validate checks that the generated manifest, package metadata, and current entry export still agree` / `Authoring metadata must be regular files containing valid UTF-8 JSON` / `Symlinks to regular files are supported; pipes and other special files are rejected before reading` / `An invalid ID leaves the target directory untouched` / `without importing plugin code or reading operator configuration` / `Findings do not block installs`；全库 `regular files containing valid UTF-8 JSON` 0）

- **★`validate` 的保证范围写死在三处一致**：生成后的 **manifest、package 元数据、当前入口导出**三者相互一致才算过；`lint` 另外**不导入插件代码、不读运维配置**，所以它给的是"静态兼容性警告"。→ 判据：**别把 validate 当"能跑"证明**，它只证明"声明与导出没打架"。

- **★`build` 才是把源码与元数据对齐的那一步**：它导入构建后的入口、读静态工具元数据、写 `openclaw.plugin.json`，并保持 `package.json` 的 `openclaw.extensions` 一致；脚手架写 TypeScript 源，但**元数据来自构建产物 `./dist/index.js`**。→ 判据：**改了源没重 build，元数据就旧**；CI 里 build 必须在 validate 之前。

- **★元数据只接受常规 UTF-8 JSON 文件**：`Authoring metadata must be regular files containing valid UTF-8 JSON`；**指向常规文件的软链可以**，管道与其它特殊文件**在读之前就拒**。→ 判据：**用 FIFO/设备文件塞配置会被当成恶意输入**，这条也解释了为什么"能读"不等于"该读"。

- **★坏输入连目录都不碰**：`plugins init/build/validate` 各自报具体输入错误（输出目录已存在、入口缺失、包元数据畸形），**都在写文件之前 exit 1**；非法 feature 插件 id（须小写字母开头、只含小写字母/数字/连字符）**目标目录保持原样**。→ 判据：**失败要在副作用之前**，先校验 id 与目录再动手。

- **★lint 的发现不阻断安装**：`Findings do not block installs`——静态兼容性警告与"能不能装"是两回事。→ 判据：**把 lint 结果写进发布说明**，让别人自己决定，而不是拿它当安装闸。

- **与 `r1283A-2`（验用户装上的包）、`r1284A-2`（三项同报）分工**：那两条管"验收哪份、报哪三项"；本条管**出包流水线里每一步各自保证什么、坏输入怎么被挡住**，重叠约 20%，独有增量 >75%。→ **提升层**：工作流（build→validate→lint→pack 的顺序与保证边界）/ 工具（元数据文件类型与 id 规则）/ 可复用 Skill（出包检查单）。触发词：plugins validate、three places agree、openclaw.plugin.json、openclaw.extensions、regular UTF-8 JSON、pipes rejected、invalid ID untouched、lint does not block。

## r1287B-1 · 发布是「先挂起后放行」：过不了检查就不进任何可见面，版本号与分类靠注册表裁决（来源：ClawHub《Publishing》`docs.openclaw.ai/clawhub/publishing` 303,770 字符，2026-12-13 r1287B 实拉；逐串命中 `stores the release as pending and runs automated security checks on that exact artifact` / `A pending release stays out of search, install, and download surfaces until the security checks pass` / `Publishing skips unchanged content` / `at most 3 categories and at most 5 topics` / `matched exactly, so Development is rejected` / `--dry-run does not check slugs`；全库 `stays out of search` 0）

- **★发布先落 pending，检查没过就「不存在」**：校验 token 对 owner 的发布权 → 校验 metadata/name/version/files/source → 存为 pending → **对"这一份确切的产物"跑自动安全检查**；`A pending release stays out of search, install, and download surfaces until the security checks pass`，恶意内容/反复失败/超时一律不发布。→ 判据：**可见性是发布闸的一部分**，不是发布后再下架。

- **★内容没变就不发新版本**：`Publishing skips unchanged content`；新技能从 `1.0.0` 起，其后每次改动**自动出下一个 patch 版**，只有需要显式版本时才 `--version`。→ 判据：**版本号交给注册表按内容算**，手写版本容易造出"内容相同、号不同"的假更新。

- **★分类是受控词表，主题才自由**：分类最多 **3 个**且必须是官方 slug **精确匹配**（`Development` 会被拒），主题最多 **5 个**、自由填但展示时归一化（`Git Worktree` → `#git-worktree`）；`other` 与具体分类同传时被丢弃。→ 判据：**分类影响能不能被检索到，主题只影响筛选标签**，先保证分类合法。

- **★`--dry-run` 不校验 slug**：它只演练流程，slug 合法性要等真正 publish 时由注册表判。→ 判据：**本地预检不等于通过注册表**，slug 要用官方清单自查一遍。

- **与 `r1286C-2`（出包三处一致）、`r1283A-2`（包验收）分工**：那两条管**产物内部一致性与验收项**；本条管**发布服务端的挂起/放行、版本推进与目录元数据规则**，重叠约 25%，独有增量 >70%。→ **提升层**：工作流（校验→pending→检查→放行）/ 工具（分类/主题限额）/ 可复用 Skill（发布前自查：owner 权限、slug、限额、dry-run 局限）。触发词：pending release、security checks pass、skips unchanged、1.0.0 patch、3 categories、5 topics、slug exact、dry-run no slug check。

## r1289B-2 · 调度相位从"钟面对齐"改成"发布时刻锚定"，且升级即改（来源：docs.n8n.io `changelog/readme.md` §Durable scheduler on by default for Schedule Trigger nodes（2.45，2026-10-20），85,388 字符，2026-12-13 r1289B 实拉；逐串命中 `run a steady N apart, counted from when you published the workflow` / `They no longer align to clock boundaries` / `one main claims each run` / `Existing Schedule Trigger nodes switch over on upgrade, without republishing`；全库 `clock boundaries` 0 / `one main claims each run` 0）

- **★"每 N 分钟"的相位变了：从发布时刻起算，不再对齐钟面**：原文写 `every N seconds` / `every N minutes` 现在**稳定相隔 N、从发布工作流的那一刻起算**，`They no longer align to clock boundaries`。→ 判据：**"每小时整点跑"这类隐性预期会失效**——发布在 10:37 就变成 :37 起每小时的相位；凡是对"整点对齐"有下游依赖（对账、报表窗口、对外接口的分钟约定）的流，都要显式改成 cron 表达式，而不是靠 interval。
- **★发布/升级都会换相位，且不需要重新发布就生效**：`Existing Schedule Trigger nodes switch over on upgrade, without republishing`。→ 判据：**"我没动过这条流"不是相位没变的证据**——平台升级本身就是一次时间语义变更，排障时先核相位再看业务。
- **★日/周/月与 cron 不变，只修边界 off-by-one**：原文说日常行为不变，差异只在闰年、53 周、夏令时这类边界，durable scheduler 修的是"多/少一个周期"的错误。→ 判据：**边界 bug 才需要换调度器**，平常跑得好不代表日历边界安全；做年度报表/夏令时地区业务时这条是真收益。
- **★多 main 时"一个 main 认领一次运行"，不是 leader 全发**：`one main claims each run`。→ 判据：**水平扩容的调度器要"认领"语义**；靠"只有 leader 发"在 leader 切换窗口会双发或漏发，认领式则在数据库层天然去重。
- **★回退开关已被弃用，别当长期方案**：`N8N_SCHEDULER_TRIGGER_NODE_MODE=legacy` 保留钟面对齐、`N8N_SCHEDULER_ENABLED=false` 退回内存调度器，但**两者都已弃用并在启动时告警**。→ 判据：**回退只用于迁移窗口**，把它写进长期运维手册等于给未来埋一次强制迁移。
- **与既有"调度先落库再等到点"条目分工**：那条管**持久化与重启不丢**（store-before-due、grace period、misfire policy）；本条管**相位语义、升级副作用、多 main 认领、回退弃用**，重叠约 30%、独有增量 >60%。→ **提升层**：工作流（定时任务相位核对单）/ 可复用 Skill（"平台升级是否改了我的时间语义"自查）。触发词：steady N apart、clock boundaries、counted from when you published、switch over on upgrade、one main claims each run、misfire policy、N8N_SCHEDULER_TRIGGER_NODE_MODE legacy。

## r1291C-1 · 跨环境提升是一道"可审的闸"：秘密不进仓库、缺失先列 Blockers、评审期间锁项目（来源：n8n `changelog/readme.md` §Promote selected workflows between instances through Git（3.1，2026-11-03）＋§Review and approve promotions through GitLab merge requests，88,820 字符，2026-12-13 r1291C 实拉；逐串命中 `credential secrets never go to the repository` / `Blockers` / `You can't promote that project again` / `Approve and merge is disabled automatically`；全库 `credential secrets never go to the repository` 0 / `Blockers tab` 0）

- **★提升是"逐条选 + 画布 diff"，不是整库同步**：在源实例挑工作流、逐个看变更，n8n 连同它们用到的 credentials、variables、data table schemas、folders、tags 一起带过去；而 `credential secrets never go to the repository`——秘密留在目标端"创建一次、以后复用"。→ 判据：**跨环境搬东西，搬"结构与引用"，不搬"秘密本体"**；把密钥塞进 Git 就是把仓库变成第二份凭据库。
- **★落地前先亮"缺什么"**：目标实例有 Blockers 标签页，列出缺失的凭据/变量/访问，apply 之前就把缺口摆出来。→ 判据：**差异要先变成清单再动手**；等到 apply 失败才发现缺凭据，等于把一次可控迁移变成一次线上中断。
- **★破坏性变更要二次确认**：`Changes that would remove data table columns or delete projects need your confirmation first`。→ 判据：**"会丢东西"的变更必须单列成一道确认**，和"普通新增"混在一个按钮里迟早误删。
- **★审批落在 Git 平台侧，审批人留名**：Approve and merge 会合并 MR、删分支，并把审批人姓名写成 note；目标实例**只有审批之后才看到变更**。→ 判据：审批不能只是"我们这个系统里点了个绿勾"——要留痕在真正的变更通道上，事后能追到人。
- **★评审期间锁住该项目的再次提升**：`While a review is open for a project, you can't promote that project again`。→ 判据：**分支干净靠"一次只开一个评审"**；允许叠加提升，reviewer 看到的就是移动靶。
- **★三个条件下"批准"自动禁用**：reviewer 在 GitLab 请求改动、存在冲突、载入评审后又推了新 commit。→ 判据：**按钮要跟着事实失效**；靠人记得"刚才有新提交别点"，等于把正确性押在记性上。
- **★闸门按环境可选**：开 MR 走评审，或直接提交；仓库配置两种方式都不改。→ 判据：同一套流程要能"严/松"两档切换，否则严的那档会被绕过而不是被遵守。
- **与 `wb-release-maintain` 既有依赖升级/变更说明条分工**：那些管"改了什么、怎么写说明"；本条管**变更怎么跨环境落地、谁批、批完留什么痕**，重叠约 25%、独有增量 >70%。
- **提升层**：工作流（跨环境提升与评审闸门）／工具（Git 分支 + MR）／可复用 Skill（提升检查单：逐条 diff → Blockers 清单 → 破坏性确认 → 审批留名 → 评审期锁项目）。触发词：Git-based promotion、canvas diff、Blockers tab、credential secrets never go to the repository、Approve and merge、review 期间锁项目。

## r1292C-1 · 发布闸门的三个真话：收据≠通过、dry-run 不校验注册表、scope 必须归你（来源：OpenClaw `clawhub/publishing` 正文 22,061 字符，2026-12-13 r1292C 实拉；逐串命中 `A submission receipt means ClawHub received the release, not that it has passed review or is publicly available` / `The scope must match the selected publish owner` / `--dry-run does not check slugs` / `other is dropped when it is passed alongside a specific category`；全库 `A submission receipt means ClawHub received the release` 0 / `The scope must match the selected publish owner` 0）

- **★收据只证明"收到了"，不证明"通过了"**：`A submission receipt means ClawHub received the release, not that it has passed review or is publicly available`；校验失败就什么都不发，pending 的发布在安全检查通过前**不进搜索、安装、下载面**；发现恶意内容、反复失败或超时，一律不发。→ 判据：**"提交成功"和"对外可用"是两件事**，把它们合成一个成功提示，就是把未审的东西当成已审的用。
- **★`--dry-run` 通过不等于能发**：`--dry-run does not check slugs`，类别 slug 是**注册表在真正发布时**校验的，拼错大小写（`Development`）直接失败。→ 判据：**本地预检的边界要写在预检输出里**；让人以为"干跑绿了就能发"，等于制造一次必到的失败。
- **★元数据的合并规则要写成表，不能靠直觉**：重复项**丢弃而不报错**（且归一化后再匹配，`git,Git` 只算一个）；`other` 与具体类目同时出现时**丢弃 other 再算 3 个上限**；省略 flag = 保留旧值，传空值 = 清空字段；**只改元数据也会产生一个新 patch 版本**（因为"内容未变就跳过"的规则被 flag 打断）。→ 判据：**默认、清空、追加三种意图必须有三种不同写法**；用同一种"省略"表达前两者，用户永远不知道自己的类目是被保留还是被清掉。
- **★保留词在归一化后查**：`official`、`verified`、`certified`、`staff-pick`、`trusted` 等由平台保留，所以 `Official`、`staff pick` 也照样被拒。→ 判据：**"自称可信"的字段要归平台所有**；不拦这类词，最会自我加冕的发布者最先受益。
- **★命名空间跟着所有者走**：`The scope must match the selected publish owner`——`@openclaw/dronzer` 只能用 `@openclaw` 身份发；不属于你的 scope 就得改名。→ 判据：**发布身份与命名空间必须一对一**；允许"用别人的 scope 发自己的包"，等于给仿冒开了官方通道。
- **★静态资产的失败不阻塞发布，安全扫描的缺位要记成"扫描缺位"**：无效主题/无效 prompts/无效主题包会被忽略，发布照常；Plugin Inspector 不在发布时运行、也**从不阻塞发布**，发布后与夜间各扫一次，若 Inspector 自身失败或超时，记为 **Inspector 的结果**，不算你插件的问题，稍后重扫。→ 判据：**区分"产物坏了"与"检查器没跑成"**；把后者算成前者，会让好产物背锅，把前者算成后者，会让坏产物过关。
- **★不重打包**：已有 `.zip/.tgz/.tar.gz` 直接上传原始归档，"发布的就是上传的"；中断可 Retry upload，存储已接受但提交失败可 Retry release 复用那次上传。→ 判据：**发布链路里每一段重打包都是一个可能改内容的黑箱**。
- **与 `wb-release-maintain` 的 r1291C-1「跨环境提升闸门」分工**：那条管"改怎么落到另一个环境"；本条管**首次对外发布的 pending/审查/元数据/命名空间**，重叠约 20%、独有增量 >75%。
- **提升层**：工作流（发布前检查单）／工具（dry-run 与注册表校验的边界）／可复用 Skill（发布检查单：预检边界 → 元数据三态 → 保留词 → 命名空间 → 收据含义 → 扫描缺位归因）。触发词：submission receipt、pending release、dry-run、slug、reserved topics、scope must match、Plugin Inspector。

## r1302C-2 · 会话代际迁移四律：旧代不改名不删、相邻迁移各管一步、读开不发布、写开才独占发布（来源：同上 `docs/architecture.md`·Session log 段；逐串命中 `committed generation paths are never renamed, replaced, or deleted` / `exactly one vN -> vN+1 step` / `A read open uses that in-memory result without publishing a successor`；全库该三串命中 0）

- **★旧代只增不改**：已提交的 `session.vN.jsonl`/`.zstd` 路径**永不重命名、替换或删除**；迁移产物是**写在旁边的后继代**。→ 判据：**回滚窗口靠“原件还在”撑着**，就地改写等于把回滚删掉。
- **★相邻迁移各管一步**：每个迁移包只负责 `vN → vN+1` 一步，链条静态、可单测。→ 判据：**N 步链由 N 个可单独验证的步骤组成**，一个包跳两级就无法定位坏在哪。
- **★读开不发布，写开才发布**：读打开只在内存里组装当前逻辑视图、不产生后继代；写打开才编码、校验并**独占发布**。→ 判据：**“打开看一眼”不许改变磁盘**，否则审计、diff、备份全被噪声污染。
- **★选代按数值最高，遇未来版本直接拒**：`stat/list` 选数值最高的规范代；打开到未来版本要拒绝，而不是“尽力解析”。→ 判据：**未知版本读成旧版是最坏的静默损坏**。
- **与既有“状态迁移/版本契约”条分工**：既有条管版本字段与迁移触发；本条管**代际文件的发布与保留四律**，重叠约 30%、独有增量 >65%。→ **提升层**：工作流（会话持久化）／工具（SessionPersistence 契约）。触发词：generation、vN -> vN+1、exclusive publish、read open、future version refuse。


## r1307B-3 · 变更激活默认只读 plan：留档原始字节与哈希，回滚先全量校验再动手，并拒绝覆盖他人后续编辑（来源：同上 `thedotmack/claude-mem`·`docs/native-memory-bridge.md`，SHA `e6144b60f7d54d6d2cb768ee99f8493148c63a1a`，2026-12-14 r1307B 实拉；逐串命中 `The default is a read-only plan` / `records original bytes and hashes` / `Rollback validates every affected file before restoring any of them, and refuses later independent edits` / `It preserves the note folder and any new user-authored notes`；与既有 dry-run/回滚影响面清单重叠约 40%、独有增量 >60%）

- **★默认只读 plan，写盘要显式授权**：任何"装/改/同步 → 现成安装"类脚本，默认只产出计划（读哪些、复制什么、改哪几行），必须显式 `--apply` 才落盘。→ 判据：**默认不写**比"写了再回滚"便宜一个数量级。
- **★写前留档要留"原件身份"，不是留个副本**：记录每个受影响文件的**原始字节 + 哈希**到固定目录。→ 判据：**没有哈希的备份无法证明恢复回来的是原件**；后续要判"这个文件是不是被我自己改过"也靠它。
- **★回滚是"先全量校验，再整体恢复"**：恢复前逐个验证每个受影响文件，全部通过才开始；**任何一个已被他人独立编辑过就整体拒绝**，不做部分恢复。→ 判据：**部分恢复＝制造半旧半新的混合态**，比不回滚更难查。
- **★回滚只碰自己动过的，保留此后新增**：用户/他人新建的产物一律不动（例：保留笔记目录与其后新增笔记）。→ 判据：**恢复的正确范围是"我改过的那几处"，不是"整个目录回到过去"**。
- **★前置条件要先验**：至少一个受支持安装存在、版本与构建标记匹配、未知设置原样保留——条件不满足就停在 plan，不进 apply。
- **落地**：给自己的"激活/迁移/批量替换"脚本固定三档：`plan`（默认，只打印）→ `apply`（写前存字节+哈希）→ `restore`（校验全通过才恢复，遇到外部改动即整体拒绝）。
- **提升层**：工作流（变更激活与回滚协议）／可复用 Skill（plan/apply/restore 三段式脚本模板）。触发词：read-only plan、original bytes and hashes、validate before restore、refuse later independent edits、preserve user-authored、unknown settings preserved。

## r1323C-3 · 回执两时间不同义：scheduledAt 按投递类型分叉、deliveredAt 在持久确认后才采样；先 inbox 后回执可重复；历史按追加序、缺历史要标不可用（来源：同上 `docs/subsystems/schedule.md`，SHA `24fd59567e5a85877738702809bec90745846043`，2026-12-14 r1323C 经 GitHub 工具实拉全文；逐串命中 `For timed delivery, receipt `scheduledAt` is the delivered occurrence's target time. For manual and source delivery, it is the time sampled after target resolution and before enqueue` / ``deliveredAt` is sampled after Session persistence acknowledgment` / `Session inbox persistence precedes the task receipt write, so a crash between stores can repeat a delivery` / `History follows append order despite clock rollback` / `keeping at most 200 records and 30 days by default while retaining the latest receipt` / `an old row without `deliveryHistory` exposes its latest receipt, if present, and sets `earlierRecordsUnavailable: true`` / `A receipt without either an explicit destination or a known reusable target rejects decoding`；全库 `deliveryHistory` 0 · `earlierRecordsUnavailable` 0 · `回执` 576 处均属别的领域（ACK/收据/票据），无本条口径）

- **★回执里两个时间不是一回事**：定时投递的 `scheduledAt` = 被投递那次 occurrence 的**目标时刻**；手动/源投递 = **目标解析之后、入队之前**采样的时刻（不是任务存的 occurrence）；`deliveredAt` **只在会话持久确认之后**才采样。→ 判据：**拿 deliveredAt 推算下一次**＝投递延迟把整条排期往后推。
- **★顺序定了最坏情况**：会话 inbox 持久**先于**任务回执写入 ⇒ 两次写之间崩溃**可能重复投递一次**；回执只证明"inbox 已持久"，**不证明模型答完**。→ 判据：**把回执当"已完成"**＝上游按成功回执重算排期，实际模型还没跑。
- **★历史按追加序，不按时钟**：时钟回拨也按 append order；确认与剪枝**在同一次任务提交里**，默认最多 200 条 / 30 天并**保最新一条**；查询最新在前、用**独占 message-id 游标**翻页。→ 判据：**按时间戳排序**＝时钟一乱顺序就反，剪枝剪掉刚写的。
- **★老数据不许编造**：旧行没有 `deliveryHistory` 时只暴露最新回执、并标 `earlierRecordsUnavailable:true`；**既无显式目标又无已知可复用目标的回执直接拒绝解码**；重复 message id、或最新回执与 `lastDelivery` 不一致同样拒绝解码。→ 判据：**补一条"默认目标"当历史**＝把一次迁移写成一次伪造的去向。
- **分工**：r1323C-2 管投递目标三态、r1322A-2 管 log-only 指针；本条管**回执时间口径与历史可解释性**，重叠约 20%。→ **提升层**：工具（回执字段语义与解码拒绝）／工作流（按回执判断"到哪一步"）／可复用 Skill（三问：这个时间是目标还是采样、回执证明到哪、缺历史怎么标）。触发词：scheduledAt by delivery type、deliveredAt after persistence、inbox before receipt、repeat on crash、append order not clock、200 records / 30 days、earlierRecordsUnavailable、reject decoding。

## r1326C-3 · 归档清理要可观测、恢复要诚实：revision + 四态、retained 要说谁留的、restore 只重建分支不找回 commit 与未提交改动（来源：deepseek-harness docs/subsystems/worktrees.md，SHA 1d846852）

- **★清理是可等待的一次尝试，不是一个布尔**：每次尝试带单调 `revision`，状态 `scheduled → retained / removed / failed`；`retained` 必须说明是**仍在使用、策略、还是 Git 状态**留下的；`failed` 意味着可能留下半截目录。只报"清理成功/失败"＝无法判断该不该重试。
- **★读清理状态不产生副作用**：查询既不启动清理、也不加载或恢复会话；`revision=null` 立即读当前值，给匹配的 revision 则等那一次结算。要"读一下"就触发删除＝审计变破坏。
- **★restore 只重建分支，不找回历史**：分支还在就按原目录检出；分支没了才用 `baseCommit` 重建**同名**分支——**它后来多出来的 commit 不会回来**，未提交改动也不恢复；目标目录已存在直接失败。
- **★失败保留产物但必须指明位置**：分配之后失败会留下 Git/文件系统残留，错误要带位置并保留原始 `name`/`code`；取消保持 `AbortError` 不被包装成业务错误；`onPhase` 在每阶段开始前回调且**不得抛**（抛错视为编程错误）。
- **判据**：把 restore 当"恢复现场"＝用户以为未提交的活还在；把清理状态做成一次性返回值＝并发两次清理互相覆盖。
- **分工**：r1214B-2 管删前快照，本条管**清理的可观测状态与恢复的能力边界**，重叠约 25%。→ **提升层**：工作流（归档可审计）／可复用 Skill（恢复能力要写在明面上）。

## r1328C-2 · 版本兼容=“还能解码”，不等于“已经迁移”：不兼容变更必须有可恢复的升级通道（来源：deepseek-harness docs/subsystems/storage.md，SHA 5a4ba61d）

- **★两个字段各管一件事**：`version` 是当前读写的格式号；`compatibleVersions` 只列"当前 schema 仍能解码"的**更老**版本，且必须是非负整数、严格小于 `version`。只写 `version` 而没声明兼容，读就是精确版本匹配，老数据一律读不出。
- **★"接受"不削弱校验、也不放过未来**：兼容只影响版本号判定，记录仍逐条过 schema 校验；比 `version` 更新的未知版本一律拒绝，不会因为"看起来像"就放行。
- **★读不归一是常态**：普通兼容读**不回写、不补默认、不重打版本戳**；一个 v3 单元里可能同时躺着 v1 与 v2 的原样值，读方必须能解混合代际。跳版的用户（v1→v3）要求 v1 仍可解——删掉旧解码前，必须把所有受影响记录重写并校验，包括那些已经带着当前版本戳的记录。
- **★版本戳只证明"格式被接受"，不证明值已归一**；删表与改布局各自需要保留与升级策略，兼容戳不能替代。
- **★不兼容变更要走显式可恢复升级**：存储域本身**没有值迁移器**，需要退回旧读取方时必须在写新格式前留一份一致备份——因为旧读取方在第一次写之后就会拒绝新版本戳，手动把戳改低也换不回已转换的值；换后端路由不搬数据。
- **判据**：把兼容声明当迁移完成 ⇒ 混合代际里读到"看起来合法"的旧值；只加 `version` 不加兼容 ⇒ 一次发版让全部老档案读失败。
- **分工**：r1236C-1 管克隆边界、r1326C-3 管清理恢复，本条管**格式代际的兼容声明与升级通道**，重叠约 25%。→ **提升层**：工作流（版本演进纪律）／可复用 Skill（兼容声明清单）。

## r1329C-2 · 握手兼容只由 major 判生死：minor 只做加法，裁决对连接固定（来源：deepseek-harness docs/subsystems/exec-host.md，SHA 15974ac0）

- **★连接先握手再干活**：本端发 `protocol {major, minor}`、要求对端必须具备的能力清单、自己的包版本、可接受的认证机制、本连接限额；对端回自己的 protocol 与能力表。
- **★major 不等、或对端缺一个"本端要求"的能力，就关连接**：错误码 `EXEC_HOST_PROTOCOL_UNSUPPORTED`，消息里必须给全双方版本与协议号、缺失的能力清单、daemon 的绝对路径和"该怎么办"——可执行的诊断，不是一句"握手失败"。
- **★minor 只做加法**：每一端丢弃自己不识别的字段，因此任何单边升级的 minor 都不破连接；能力清单可以为空（本版 1.0 未定义任何能力名），空不代表不支持。
- **★裁决对连接固定**：一旦判定通过，这条连接不再重协商；中途对端能力变化只影响新开的连接。
- **判据**：用"字段齐全"判兼容 ⇒ 加个字段就断；用 major 以外的东西判 ⇒ 老客户端被新 minor 拒。判据要落在"我要求的能力你有没有"，不是"你和我长得像不像"。
- **提升层**：工作流（协议兼容与升级策略）／工具（可执行诊断消息）。

## r1337C-1 · 安装前先声明"预期装成什么"、装完按它核对；不合格撤到"清单+模块"这一最小可重建层，已下载文件允许留着（来源：deepseek-harness `docs/subsystems/boot.md`，SHA `17ee5a2ffdb6c22b8e9c5f07cbd3c5d4f7b6b285`，2026-12-15 r1337C 经 GitHub 工具实拉全文；逐串命中 `expected` / `a run that installs anything else is undone with its profile files and modules and fails with unexpected-package` / `one whose package declares no bundle fails with not-bundle` / `restores package.json and pnpm-lock.yaml as they were; downloaded files can stay`）

- **★`expected` = 包名 + manifest 版本，装完必须核对**：装上别的 ⇒ **连同 profile 文件与模块一起撤销**并报 `unexpected-package`；包不声明 bundle ⇒ `not-bundle`；bundle 的 patch 加载不了 ⇒ 操作错误。三种都发生在"装完才知道"，所以核对落在**装完之后、启用之前**。
- **★撤销范围是可重建的那一层**（`package.json`、lock、模块），**已下载的文件允许留着**：回滚目标是"配置态一致"，不是"磁盘零残留"；把两者混为一谈会做出又慢又脆的回滚。
- **★与 r1038A 分工**：那条是"先装临时前缀、验完再整体换入"，防半成品进主前缀；本条管**已经进了主前缀之后怎么退**。
- **判据**：只信 spec 不信装成什么 ⇒ 镜像/别名塞进别的版本；回滚要求磁盘零残留 ⇒ 每次清缓存，慢且易二次失败。
- **提升层**：工作流（安装事务边界）／工具（预期校验）／可复用 Skill（回滚范围判据）。

## r1337C-4 · 更新是"先卸旧（旧代码必须先停）→ 装新 → 失败按原 spec 装回"；查结果不等于取消，无记录既非成功也非失败（来源：同上，SHA `17ee5a2f`）

- **★热更新下顺序是删旧 → 装新**（保持同一启用选择）：旧版插件必须停，否则两代代码同进程；失败或被取消 ⇒ **按原来源装回**（registry 副本回原 registry、git 副本回保存的 spec）。
- **★回滚=重装，不是文件还原**：旧版要先卸载才能装新版，所以恢复只能再装一次——**spec 必须持久保存**，否则回不去。
- **★`waitForInstall` 只读结果不取消**；**完成的结果不保留**，返回 `null` 既不建立"成功"也不建立"取消"——未知就是未知。
- **判据**：覆盖安装 ⇒ 旧插件还在跑、新代码半生效；失败只报错不装回 ⇒ 用户停在"没装成也没旧版"；把 `null` 当失败重试 ⇒ 二次安装打在同一份被改过的状态上。
- **提升层**：工作流（更新事务）／工具（结果查询语义）／可复用 Skill（"卸载先行 + 按 spec 装回"）。

## r1348C-5 · "恢复"只搬行表、不搬运行账本：部分账本会重放已开始的效果、收养别人的 worker（来源：GitHub `NousResearch/hermes-agent`·`apps/docs/content/en/developer-guide/session-storage.md`，SHA `f5c4a2568e9a43f5a9c06ebe7c1091cebf61e3d7`，2026-12-15 r1348C 经 GitHub MCP 实拉全文；逐串命中 `hermes sessions recover copies the row-bearing tables above into the recovered database` / `The four runtime-ledger tables (runtime_epoch, session_admissions, worker_executions, worker_receipts) are inventoried and reported as excluded, not copied` / `a partial ledger could replay started effects or adopt another owner's workers` / `A full hermes backup restore keeps the complete ledger for startup reconciliation instead` / `its row count is verified like sessions/messages`；全库 `state.db` 0）

- **★恢复与备份是两个承诺**：`recover` 到"能读"（行表搬过去，派生面如全文索引与 schema 版本**重新生成**）；`backup` 到"能续跑"（**完整账本**留着，启动时对账）。
- **★四张运行账本表一律不复制、只登记为"排除"**：所有者栅栏、输入队列、worker 执行记录、worker 回执——半套账本会**重放已开始的效果**或**收养别人的 worker**。
- **★懒创建的表也要清点**：投递义务账本在源库存在时必须一起验行数，别因为"平时没有"就静默漏一表。
- **★判据**：灾难恢复后出现"任务重复执行 / 结果串到别人的任务" ⇒ 查是不是把运行账本一起搬了过去。**提升层**：工作流（备份/恢复边界）/工具（账本清点）。触发词：sessions recover、row-bearing tables、runtime-ledger excluded、replay started effects、adopt another owner's workers、full backup restore。

## r1388C-1 · 迁移的唯一回退点是"升级前备份"：新库已是新 schema 产物，救不回旧版

- **来源**：Langflow《Upgrade Knowledge and Memory storage》（docs.langflow.org/knowledge-storage-upgrade，38,099 B，md5 `2f4264a4`，2026-12-17 r1388C 实拉；命中原句 `Langflow writes its own database file while the copy runs. That file is created after the 1.13 schema upgrade, so it cannot be used to return to 1.12`）。
- **★拷贝一开始就不可逆**：新版首次启动即把旧本地向量库拷进新库（**沿用盘上已有向量、不调用 embedding provider**，所以不产生重算成本）；但新版自己写的库文件是**升级后 schema 生成的**，不能拿来回旧版。
- **★备份要在首次启动新版之前做完、留到"验过"为止**：应用库 + 知识库目录（默认 `~/.langflow/knowledge_bases`，设了 `LANGFLOW_KNOWLEDGE_BASES_DIR` 就按该路径）一并备、放一处，**保留到逐库跑通一条用到它的 flow** 才可归档/删旧目录。
- **★外部向量服务不走这条线**：OpenSearch / pgvector 继续用原 provider，无需迁；托管服务退役（如 Chroma Cloud）**不自动重连**，必须显式迁。
- **判据**：升完才发现要退版、手上只有新版库 ⇒ 已不可逆；按"备份留在旁边"处理则随时可退。**提升层**：工作流（升级即改数据格式时的"备份—迁—验—再删旧"顺序与保留期）。

## r1388C-2 · 原地迁移的前置是硬条件：单进程、本地盘、≈4 倍余量、平台有对应 wheel

- **★单进程**：拷贝期间只允许一个 Langflow 进程，先停掉其他所有进程（含旧版 worker）。
- **★本地盘**：知识库目录必须在本地盘——共享/网络文件系统不合格，Docker Desktop 报 `fuse.grpcfuse` 的 bind mount 也不合格（先搬到本地命名卷）；VirtioFS（含 `fakeowner`）合格。
- **★留 ≈4 倍空间**：每个本地向量库按四倍预留；平台要能装 `sqlite-vec` wheel（如 Windows ARM64 + Python 3.14 装不了）。
- **★多主机共享同一批库 ⇒ 跳过自动迁移**：改 pgvector/OpenSearch，并在启动前把 `LANGFLOW_KNOWLEDGE_BASE_AUTO_MIGRATE` 设 false；`LANGFLOW_KB_DISK_RECONCILE_ENABLED`（默认 false）只在"目录有数据、库里没记录"的遗留目录上才开。
- **判据**：迁移跑到一半报空间/锁/挂载类型问题时，回查这四条前置，而不是加大超时。**提升层**：工具／工作流（迁移前置自检清单）。

## r1388C-3 · 迁移要有可读状态机、升级中拒服务，并事先声明"检索语义会变"

- **★状态逐库可见**：`Waiting to upgrade → Backing up your data → Reading existing vectors → Copying your data → Verifying the upgrade → Ready`；中途停进程，重启后**从断点继续**，不用重来。
- **★升级中不返回半份数据**：仍在升级的库不可用，用到它的 flow 直接以明确错误停机（"This knowledge or memory base is upgrading automatically. Wait…"），而不是拿到残缺结果；失败态保留原文件、可 `Retry upgrade`；升级状态只有 superuser 能看。
- **★验收要覆盖"非硬错误差异"**：拷贝后检索变**精确匹配**，原先并列的结果**顺序可能变**——这类差异不进错误日志，只能靠验收项主动发现。
- **★退役组件连带**：用到被退役组件（Chroma / `Local DB`）的 flow 在替换组件前**根本跑不起来**，先换成知识库或受支持的远程库再跑。
- **判据**：库显示 Ready 但 flow 跑出"找不到数据"或结果顺序突变 ⇒ 查是否在迁移窗口内跑过。**提升层**：工作流（长事务迁移的可观测性与验收口径）。
## r1415C-1 · 破坏性维护的门槛是四件事，不是一条命令："服务停了"不等于"进程退了"（来源：https://docs.openclaw.ai/cli/doctor/sqlite-maintenance.md，41,788B，2026-12-18 r1415C 实拉；逐串命中 `a stopped Gateway service can still have child processes in its systemd cgroup` / `Doctor and update maintenance remain blocked until those processes exit` / `The command acquires the same state ownership lock as Gateway startup` / `It does not accept an arbitrary database path, is never invoked by normal Gateway operation, and is not part of \`openclaw doctor --fix\``；全库 `state-sqlite` 0）
- **★四道门槛缺一不可**：① 停服务并确认**其 cgroup 内子进程已退**（Linux 上 systemd 服务停了子进程可能还在，root 拥有的子进程还要管理员处理）；② `backup create --verify`（备份必须验证过才算有备份）；③ 命令自己拿**和启动同一把状态独占锁**（不靠"我记得停了"）；④ **只认标准路径**——不接受任意库路径、不被常规运行触发、**不在 `--fix` 自动修复链里**。
- **★"维护命令不属于修复链"是设计而不是遗漏**：破坏性操作必须是"人显式点名"的一次性动作，不能被"顺手修一下"带上。
- **★判据**：任何要停机动的操作，问四句：进程真退了吗？备份验过吗？锁是谁拿的？它会不会被自动流程顺手触发？
- **提升层**：工作流（停机维护的准入）／可复用 Skill（破坏性操作检查单）。
- 触发词：停机维护、锁、备份验证、子进程没退。
## r1415C-3 · 迁移容量要按"三份同时在"算，且不能用源文件大小估主机（来源：https://docs.openclaw.ai/cli/doctor/sqlite-maintenance.md，41,788B，2026-12-18 r1415C 实拉；逐串命中 `plan space for the original JSON/JSONL files, the temporary SQLite spool, and the destination database and WAL at the same time` / `Do not size a host from the JSONL byte count or JavaScript heap limit alone; there is no fixed disk, RAM, or migration-time guarantee` / `the resulting SQLite database can be larger than the original JSONL`；全库 `三份同时` 0）
- **★同一时刻要装下三份**：原始 JSON/JSONL ＋ 临时 SQLite 暂存 ＋ 目标库与 WAL，而且**系统和 state 两个卷都要留量**（暂存常落在系统临时卷）。
- **★源大小不是容量依据**：结果库可能比源 JSONL 更大；流式只降低整段内存压力，**单条记录仍要进内存**，SQLite 自己也吃原生内存。别拿"源文件 20MB 所以给 40MB"这种线性估算定主机。
- **★没有固定保证就写"没有保证"**：磁盘、内存、迁移耗时都不承诺——报工期与容量时给范围与前提，不给单点数字。
- **判据**：迁移方案里若只有一句"预留足够空间"，等于没写；要写成"三份＋两个卷＋按实测放大系数"。
- **提升层**：工具（容量核算）／工作流（迁移前评估）。
- 触发词：迁移空间、库变大、够不够、要多久。
## r1416A-1 · 发布要绑三段身份：候选/资格/准入分开，"有发布权"不等于"能补测试"（来源：https://docs.openclaw.ai/ci/release-validation/full-release-validation.md，16,551B，2026-12-18 r1416A 实拉；逐串命中 `Bind candidate **C**, qualification **Q**, and admission/publication **P**. \`expected_sha\` mismatch fails before child dispatch` / `P owns authority/verification, not substitute tests` / `Validation SHA means Code SHA for product validation or Release SHA for changelog-only validation—not another identity`；全库 `expected_sha` 0）
- **★三段身份各归各位**：C=要发的那份候选、Q=跑出证据的那份、P=有发布权的那个流程。默认 Q=C；允许"候选路由"把已 review 的 main 祖先 Q 配到未变的 C 上，但**不许把 P 当补测通道**——原文 `P owns authority/verification, not substitute tests`。
- **★SHA 不匹配在派发子任务之前就失败**：`expected_sha` 校验放在最前，不让"先跑一轮再说"发生；且 SHA 只有两种语义——产品验证看 Code SHA、仅改发布日志的验证看 Release SHA，**都不是第三种身份**。
- **判据**：动手前问三句——要发的是哪个 SHA？证据是哪个 SHA 跑出来的？谁有权按下发布？三者不指向同一提交就停。
- **与既有条分工**：r1415C-1 讲停机维护的准入四门槛；本条讲**发布身份的三段绑定与前置校验**，重叠约 20%。
- **提升层**：工作流（发布准入）／可复用 Skill（发布前身份核对单）。
- 触发词：发布绑定、expected_sha、证据是谁跑的、发布者补测。

## r1416A-2 · "产物来源标识"不等于授权：审批在锁之前，写之前再复验四件（来源：https://docs.openclaw.ai/ci/release-validation/full-release-validation.md，16,551B，2026-12-18 r1416A 实拉；逐串命中 `producer ID alone is not authorization` / `Only the approved publisher enters the global \`docker-release-publish\` registry/alias lock, then revalidates source, artifacts, attestations, and aliases before writes` / `Failed preparation, denied approval, or cancellation cannot publish`；全库 `producer ID` 0）
- **★封条只证明"谁产的"，不证明"这次准发"**：`publicationArtifacts` 这类 sealed 描述符指向独立的产物生产者，但原文明确 `producer ID alone is not authorization`——构建号、签名、白名单都只是身份，不是许可。
- **★顺序写死：审批 → 进锁 → 复验 → 写**：独立环境审批通过后，**只有被批准的发布者**才能拿到全局 registry/alias 锁；进锁后再复验 source / artifacts / attestations / aliases 四件，才允许写。锁不是靠"我记得审过了"绕过的。
- **★负面路径要封死而不是"暂缓"**：准备失败、审批被拒、任务取消，三种状态都 `cannot publish`。
- **判据**：任何"我有构建号/我有签名/我在白名单"的说法都不构成发布许可；要看**本次**审批记录＋进锁后的复验结果。
- **与既有条分工**：r1416A-1 管"绑定哪份证据"，本条管"谁有权写、写前再验什么"，重叠约 25%。
- **提升层**：工作流（授权顺序）／工具（锁与复验四件）。
- 触发词：来源不等于授权、审批顺序、写前复验、取消不能发。

## r1416C-2 · 提升闸按"项目×目标环境"单开：同一项目有未合并评审就不能再提，但整实例提升绕过这道闸（来源：https://docs.n8n.io/administer/environments/promotion-reviews.md，7,029B，2026-12-18 r1416C 实拉；逐串命中 `Each promote then opens a review instead of changing the environment's branch directly` / `You can't add changes to an open review` / `shows **A review is open** instead of the changes` / `If you close the review in n8n, close its merge request on GitLab too, so it doesn't compete with the next promote` / `Promoting the whole instance doesn't check for open reviews`；全库 `A review is open` 0）
- **★提升默认不再直改分支，而是开评审**：每次提升推一个 feature 分支 + 开 MR，评审里给"前/后"可视化 diff；**开着的评审不能追加变更**——同一项目在同一目标环境有未合并评审时，界面直接显示 `A review is open` 取代变更列表，必须合并或关闭后才能再提。
- **★关闭是"两侧动作"**：在平台里关评审只关平台侧，GitLab 的 MR 仍在，会和下一次提升抢同一个目标分支；两边都关才算真关。
- **★整实例提升不查未合并评审**：单项目提升有并发闸，批量/整实例路径**绕过**这道闸——批量操作要自己补一次"目标环境是否已有开着的评审"的检查，别指望底层拦。
- **判据**：出现"两次提升打架/目标分支被别的 MR 占着"时，先查是否有未合并评审（且只关了一侧）；批量提升前先跑一遍单项目级的并发检查。
- **提升层**：工作流（提升并发闸）／可复用 Skill（提升前检查单）。
- 触发词：评审没合又提一次、A review is open、MR 竞争、整实例提升、批量绕过。

## r1416C-3 · 机器往仓库里写的三条边界：只碰自己的目录、永不强推、应用端只读目标分支（来源：https://docs.n8n.io/administer/environments/git-based-promotion.md，6,216B，2026-12-18 r1416C 实拉；逐串命中 `n8n doesn't change anything outside that folder` / `n8n-promotion/<timestamp>` / `n8n never force-pushes` / `the environment's branch must already exist on the Git host` / `they see changes from a feature branch only after someone merges it`；全库 `feature branch` 0）
- **★写域固定**：提升内容只写仓库根的 `n8n/` 目录（导出为 n8n package），**目录外一个字节都不动**——仓库里可以同时放 CI 配置等别的东西，机器提交不会污染它们。
- **★分支约定**：feature 分支名固定为 `n8n-promotion/<timestamp>`，基于环境分支创建；**永不 force-push**；且目标环境分支必须先在 Git 宿主上存在（不存在就失败，不自动建）。
- **★"推上去"不等于"生效"**：应用端只读环境分支，feature 分支上的变更**要等有人合并**才被看见——这条把"机器提交"与"人工放行"分成两个动作。
- **判据**：给自动化开写权限前，先定三件事——它只能写哪些路径？分支怎么命名？会不会强推？三件没定就别给写权。
- **与既有条分工**：r1416C-2 讲提升闸的开合；本条讲**机器提交的写域与分支纪律**，重叠约 20%。
- **提升层**：工作流（自动化写入边界）／工具（分支与推送策略）。
- 触发词：自动提交范围、机器写仓库、force push、feature 分支、合了才生效。


## r1423B-2 · 自愈的授权边界：只修"安装归属可验证"的那部分，验不了就留着停并写清原因（来源：docs.openclaw.ai `cli/doctor/recovery`，19,028 B，2026-12-18 r1423B 实拉全文；逐串命中 `Doctor can automatically refresh installation-only drift in a` / `records the reason and leaves the service stopped` / `leaves ownership uncertain`）
- **★自动修复权来自"归属可验证"，不是来自"命令能跑"**：`doctor --fix` 会自动刷新**installation-only drift**，前提是受管服务是**可验证、可写的 packaged service**；**源码检出（source checkout）、部署方自有覆盖（deployment-owned overrides）、原生检查不可用**这三种情况**不授予自动安装修复权**——只报告不匹配与下一步动作。反过来，可修的东西很具体：**缺失的 `KillMode=mixed`、Scheduled Task 重启次数为 0** 这类已识别的陈旧原生策略，走更新器的**备份事务**再恢复服务；**未知的操作者改动与不确定的定义保留给人工复核**。
- **★启动前先验归属＋离线态，"验不了就不启动"**：本地模式下独立修复会启动受管 Gateway，**但只在服务指向当前安装、且终检正面确认其归属与离线状态时才启动**；**检查失败、超时、或归属不明 → 记录原因、保持停止**，让操作者先 `gateway status --deep` 再决定。**不猜"大概是我的服务"就拉起来**。
- **★中途丢权要停手并说明"定义现在是哪种状态"**：维护所有权在安装过程中丢失时，**停止后续安装或激活**，并在能验证替换件归属时恢复先前捕获的服务定义；警告里必须说明定义是**未变、已恢复、还是待查**；**未验证的恢复保持 recovery pending，不得声称"已安全重启"**。
- **★两种修复时机权责不同**：**更新期的 Doctor 只报漂移，把发布交给 finalization**；**独立 `doctor --fix` 才动手**；remote profile 下**已停的本地 Gateway 保持停止**（不因为跑了一次修复就偷偷拉起来）。跨安装时用报出的 profile-aware `gateway install --force` 从**目标安装**侧和解，而不是就地改定义。
- **判重**：既有 r1039A 系列只到"native service authority 丢失留 recovery pending"一句话；本条补**修复授权矩阵**（谁可自动修 / 谁只能报 / 什么条件下才启动 / 丢权后状态怎么表述），属增量合并。**提升层**：工作流（修复前先验归属）/ 工具（`status --deep`、`install --force` 的适用面）/ 可复用 Skill（"自愈只在归属可验证时发生"）。触发词：installation-only drift、packaged service、source checkout、deployment-owned overrides、ownership uncertain、leaves the service stopped、recovery pending、update-time vs standalone fix、profile-aware install --force。

## r1426C-3 · 换掉被加载的代码只有一条路：先让归档让路；改名的接管必须可一键退回（来源：GitHub `ycnaFancy/dshlauncher` README「加载目录接管」，2026-12-18 r1426C 实拉）

- **★先搞清楚"进程读的是哪个目录"**：Electron 找应用代码是**先 `resources\app.asar`，没有再退 `resources\app` 目录**；所以直接改解包目录里的文件看不见效果——进程读的根本不是它。→ 判据：改不动生效，先确认加载源，别改内容。
- **★接管只动名字、不动内容**：把 `app.asar` 改名成 `app.asar.disabled-yyyyMMdd-HHmmss`（同秒撞名加 `-1`/`-2`），失败重试 6 次 × 300ms，仍失败记日志并**照旧从归档启动**。恢复＝把任意一个 `.disabled-*` 改回 `app.asar`。
- **★前提三条必须全满足才动手**：开关没关、归档存在、解包目录里 `package.json` 与 `lib/main.js` 都在（不完整就别接管，否则拿到的是起不来的壳）。
- **★失败要能退回旧行为**：拉起后 3 秒内秒退且退出码 9 → **先把归档改回原名再原样重跑一次，第二次不接管**，最坏情况等于回到接之前的状态，不留下起不来的环境。
- **★每次启动都留一份新备份、旧的不自动删**：可回滚性优先于整洁，清理交给用户。
- **判重**：`加载目录接管`/`app.asar.disabled` 全库 0（`asar` 仅命中 electron 依赖与 TextRank 论文，语境无关）。与 r1037 系「替换运行中前台进程」分工：那条讲进程与包替换，本条讲**加载源切换与一键退回**。**提升层**：工具（启动前接管）/ 工作流（可回滚变更）。
- 触发词：改了代码不生效、Electron 先 asar 后目录、app.asar 改名让路、只动名字不动内容、解包目录不完整别接管、秒退就先改回再重跑、备份不自动删。

## r1427C-1 · 自更新链四步：清单签名 → 摘要校验 → 独立脚本替换（不在运行中自我覆盖）（来源：GitHub `ycnaFancy/dshlauncher` README「检查更新」36,066B，2026-12-18 r1427C 实拉）

- **★更新是四段流水线，缺一段就等于没验**：① 拉取**清单**（版本 + 包摘要 + 地址）；② **验 RSA 签名**（确认清单没被换过）；③ 下载后**按清单里的摘要校验安装包**（确认包没被换过）；④ 交给**一个独立脚本**完成版本替换。
- **★替换必须发生在主程序之外**：正在运行的程序不能覆盖自己（文件锁 + 半新半旧），交付给独立进程/脚本做替换，主程序只负责"下载 + 校验 + 交接"。
- **★校验对象要区分**：「清单被签名」防的是清单篡改；「包摘要匹配」防的是包篡改；只做其中一个等于只挡住一半。
- **判重**：`清单签名` 0 命中、`插队码` 0；与 r1426C-3「加载目录接管」分工——那条讲**加载源切换可回滚**，本条讲**更新包的信任链与替换时机**。**提升层**：工具（更新器）/ 工作流（发布纪律）。
- 触发词：自更新、清单 RSA 签名、按摘要校验包、独立脚本替换、不能自我覆盖、半新半旧。

## r1431B-2 · 多宿主分发用"薄适配器 + 单一实现"：每个 target 只写一层转派，不为每家重写一遍逻辑（来源：`affaan-m/ECC` README §Cross-tool capability map，119,483B，2026-12-18 r1431B 实拉；逐串命中 `DRY adapter pattern lets Cursor reuse Claude Code's hook scripts without duplication` / `Thin Node.js event dispatchers delegating to scripts/hooks/ via shared adapter` / `Hook Events 15 / Hook Entrypoints 15`）

- **★结构**：共享实现在 `scripts/hooks/` 里写一次；每个宿主只放**15 个薄事件分派器**（事件名 → 调共享脚本），数量等于该宿主的事件数，逻辑为零。
- **★判据**：`事件数 15 = 入口数 15` 是健康信号——说明入口只做映射；一旦某个入口开始写业务判断，就开始分叉，后续每改一次要改 N 份。
- **★可迁移到本地技能分发**：同一套 skill 要跑在豆包/WorkBuddy/DSH 三处时，正文与脚本只维护一份，各端只放"入口声明 + 路径映射"；差异写在适配层，不写进方法层。
- **★反面**：为每家复制一份脚本再各自打补丁——短期快，半年后无法回答"三份里哪份是最新的"。
- **★判重**：`DRY adapter` 0、`薄 dispatcher` 0、`dispatcher` 29（均为其他域的调度器语义）。
- **★提升层**：工作流（多端分发）/ 可复用 Skill（适配层约定）。

## r1431B-3 · 退役入口不删但移出默认发现：新流程只进 `skills/`，旧别名沉到"仅显式启用"目录（来源：同上 README §Key Concepts 与 §Find the right components；逐串命中 `ECC still ships maintained commands/ during migration, while retired short-name shims live under legacy-command-shims/ for explicit opt-in only` / `New workflow development should land in skills/ first` / `Copy individual files from there only if you still need old names such as /tdd`）

- **★迁移三态**：**在役**（`skills/`，默认可见）→ **兼容**（`commands/`，仍随机发布但不再加新功能）→ **封存**（`legacy-command-shims/`，只有显式拷贝才生效）。
- **★收口规则**："新工作流一律先进 `skills/`"，防止旧入口继续长新功能——这是迁移能收敛的唯一硬约束。
- **★不删的理由**：直接删旧名会让依赖它的脚本/肌肉记忆静默失败（"命令不存在"比"命令还能用但已弃用"更难排查）。
- **★判据**：任何改名/重构，先建三层目录并写清"哪层默认可发现"；给旧名留一条"显式启用"的路，比留一堆别名在默认路径里安全。
- **★判重**：`legacy-command-shims` 0、`shim` 26（多为 shell shim / 兼容层，非技能入口退役）、与 r1430A-2「覆盖三清单」不同（那条讲替换/禁用/注入，本条讲**入口退役的三态生命周期**）。
- **★提升层**：工作流（重构迁移）/ 可复用 Skill（生命周期约定）。

## r1431C-1 · 可逆安装契约：只认领自己登记过的文件，且必须带"体检四件套"（来源：`affaan-m/ECC` README §Reset / Uninstall，119,483B，2026-12-18 r1431C 实拉；逐串命中 `ECC only removes files recorded in its install-state. It does not claim unrelated files in your harness directories` / `list-installed` / `doctor` / `repair` / `uninstall --dry-run`）

- **★删除边界由**安装时写下的清单**决定**，不由"装过的目录"推断：只删 install-state 里记录过的路径，**不认领同目录下的其他文件**。→ 这是"可逆安装"的核心：能精确回答"我装了什么"，才敢回答"我删了什么"。
- **★四件套齐全才算可维护**：`list-installed`（现在装了什么）/ `doctor`（环境是否健康）/ `repair`（坏了能不能自愈）/ `uninstall --dry-run`（删之前先看清单）。
- **★判据**：任何安装器/同步脚本，若不能输出"我登记了哪些文件"，就不要提供一键卸载——那等于按目录名盲删。
- **★本地迁移**：往 `~/.doubao`/`D:\腾讯AI\skills` 装能力包时，先落一份 `install-state`（路径+哈希+时间），卸载/回滚只按它执行。
- **判重**：`install-state` 0、`list-installed` 0、`不留残` 3（非安装器契约专节）。
- **★提升层**：工具（安装器契约）/ 工作流（回滚）。

## r1431C-2 · 叠装一定要按序拆，且最后"只走一条路径重装一次"——多路径叠加是残留的根因（来源：同上 README 逐串命中 `If you stacked methods, clean up in this order` / `Remove the Claude Code plugin install` / `Delete any extra rule folders you copied manually` / `Reinstall once, using a single path`）

- **★规定顺序**：先卸插件层 → 再跑带 install-state 的 uninstall → 再删自己手工拷贝的目录 → **最后只重装一次、只选一条路径**。
- **★为什么顺序不能乱**：插件层与手工拷贝层共用同一批目标路径；先删目录会让插件卸载找不到它登记的条目，留下"幽灵记录"，下次安装误判为已装。
- **★"只走一条路径"是硬约束**：插件装 + 手工拷 + npm 全局装三管齐下，必然出现同名文件多来源，之后无法判断哪份在生效。
- **★判据（可复用）**：同一能力**只允许一种安装方式**；迁移/重装前先 `list-installed`，多于一种来源就先按序降到一种。
- **判重**：`叠装` 0、`single path` 0；与 r1431A-1（安装期显式决策）分工：那条管**装不装**，本条管**卸的次序**。
- **★提升层**：工作流（重装纪律）/ 工具（安装器）。

## r1431C-3 · 卸载出口不得以"反馈/诊断"换用户自由：可选、公开、不阻断、不上传（来源：同上 README 逐串命中 `the uninstall command prints an optional 20-second feedback form` / `It is a public GitHub issue, never blocks uninstall, and ECC does not upload diagnostics`）

- **★四条底线**：**可选**（可跳过）、**公开**（落到公开 issue，用户看得见去向）、**不阻断**（不填也能卸完）、**不上传**（不做后台诊断上报）。
- **★判据**：任何"离开流程"（卸载、退订、关闭账号、停用技能）若要求先回答问题/先联网/先登录，就等于把用户的退出权当筹码。
- **★可复用**：给自建脚本/tool 设计 teardown 时，反馈入口只打印链接，不内嵌表单、不阻塞主流程、不在退出路径上做网络请求。
- **判重**：`diagnostics` 61（多为日志/诊断域），无"离开流程四底线"专节；与既有"卸载不留残"角度不同（那条管文件，本条管交互）。
- **★提升层**：工作流（产品/脚本交互伦理）。

## §r1200B-1 冷启动预热只省导入与建图（下沉自 SKILL.md，2026-12-19 r1439A 为腾行数）

- **两层预热**：① 核心导入——导入内置组件类，并跑一个**无网络、无线程**的小流程来预热图执行机制；② 流程预热——构建或完整执行指定 flow JSON，把该 flow 的热度拉到最大。
- **实测拆开看**：冷启动总耗时 4,709ms → 预热 66ms（约 71×），但分阶段是 import 4,448→5.6ms（约 790×）、build 260→58ms（约 4×）、run 2.6→1.9ms（约 1×）——**预热几乎不改变单次运行时间，只砍导入与建图**。
- **适用边界**：只对**长命进程**有意义（准备 fork worker、抓 warm snapshot）；`lfx prewarm` 对**单次 `lfx run` 调用无收益**。
- **两个危险选项**：`--freeze` 在预热后 `gc.freeze()`，让 fork 共享 copy-on-write 堆；`--unsafe-run-may-leak-connections` 完整执行每个 flow 换取最大热度，但会**留下活连接、不是 fork-safe**；`--skip-run` 只导包不跑小流程。
- → 判据：**先问"这个进程会不会复用"**——一次性命令别预热；要 fork 就别用会留连接的选项。
- **提升层**：工具（预热命令）/ 工作流（部署冷启动预算）。

## §r1388C-3 · 迁移要有可读状态机、升级中拒服务，并事先声明"检索语义会变"（下沉自 SKILL.md，2026-12-19 r1441 批；原因：行数上限腾位，新增 r1441C-3）

- **★状态逐库可见**：`Waiting to upgrade → Backing up your data → Reading existing vectors → Copying your data → Verifying the upgrade → Ready`；中途停进程，重启后**从断点继续**，不用重来。
- **★升级中不返回半份数据**：仍在升级的库不可用，用到它的 flow 直接以明确错误停机（"This knowledge or memory base is upgrading automatically. Wait…"），而不是拿到残缺结果；失败态保留原文件、可 `Retry upgrade`；升级状态只有 superuser 能看。
- **★验收要覆盖"非硬错误差异"**：拷贝后检索变**精确匹配**，原先并列的结果**顺序可能变**——这类差异不进错误日志，只能靠验收项主动发现。
- **★退役组件连带**：用到被退役组件（Chroma / `Local DB`）的 flow 在替换组件前**根本跑不起来**，先换成知识库或受支持的远程库再跑。
- **判据**：库显示 Ready 但 flow 跑出"找不到数据"或结果顺序突变 ⇒ 查是否在迁移窗口内跑过。**提升层**：工作流（长事务迁移的可观测性与验收口径）。

## r1500C-2 · 多组件仓库要专设「静默漂移」检查：三处不报错却失真的地方各配一条对齐检查，且测不到必须判 undecidable 而不是"一致"（来源：同仓 `README.md`「Three checks for version drift」节，SHA `689cf299134e90685a263de9ad58092017d76c14`，2026-12-21 r1500C 实拉；逐串命中 `In three places a drift makes nothing fail, so each has its own check` / `A Skill's branch is skipped without raising an error` / `the result is not "drift" but undecidable, and the script exits 2` / `so that "could not measure" is never counted as "match"` / `does not rewrite anything` / `it reports only the places that name a future version`）
- **★漂移按"是否报错"筛，不按"是否重要"筛**：真正危险的是**改了但什么都不失败**的三类——① 组件清单/文档里的版本表与真实发布版不一致（表停在旧版）；② 技能分支依赖的字段与已发布版本的返回不一致（对方把 `metadata` 改成 `null`，分支**静默不触发**）；③ 散文里提到的版本与现存版本不一致（写着"某版本已存在"，其实还没发）。
- **★每类配一条专用检查，且要真起服务调用**：只比对静态文件不够，第 ② 类必须**真的启动 MCP server 并调一次**，比对"分支所依赖的字段"是否还在、类型是否变了。
- **★测不到 ≠ 一致**：网络/`npm view` 无响应时结果判为 **undecidable 并退出码 2**，独立于"有漂移（退出码 1）"，让"没法测"永远不会被算成"对得上"。
- **★顺序有依赖**：发布后先跑"生成/同步"把真源对齐，再跑"散文版本提及"检查；反序会把刚发布的版本报成"尚不存在的未来版本"（曾一次误报 7 条）。
- **★检查只报不改**：历史陈述（"2026-08-27 发布的 0.13.0"）当时是对的，不得重写；只报"提到了尚不存在的版本"。唯一真源（`stack.json`）由测量生成，README 表格是生成物、禁手改。
- **判重**：库内 `undecidable` 0、`不可测量` 0、`版本表格` 0；与 `wb-release-maintain` 既有"版本号纪律"重叠约 30%，增量在**三类静默漂移清单 + 真起服务探字段 + undecidable 三态退出码**。**提升层**：工具（三查脚本）/ 工作流（发布后顺序）。
- 触发词：silent drift、版本表漂移、契约探针、字段被改成 null、散文版本提及、undecidable 退出码 2、测不到不算一致、生成物禁手改。
## r1502C-3 · 大版本升级先换环境再换版本：身份密钥随数据同搬、原地升级会留下不兼容的可选依赖、先隔离实例试导入（来源：docs.langflow.org `release-notes`，1.14.x 版，6,308 字符，2026-12-21 r1502C 实拉；逐串命中 `An in-place package upgrade can retain incompatible optional providers` / `preserves the instance's database, encryption key, files, and knowledge storage` / `Keep backups taken before the first new-version startup` / `Install the new version in a new virtual environment` / `Python 3.10 support is discontinued` / `templates only support top-level fields` / `headers are no longer accepted` / `Create backup flow before updating`；与 r1388C-1/r1388C-2 分工：那两条管回退点与原地迁移的硬前置，本条管"选哪种升级方式 + 身份密钥必须同搬"）

- **★默认路径是新环境装新版本，不是原地升级**：官方明确**原地包升级会保留旧全量安装里不兼容的可选 provider**；正确做法是新虚拟环境/新容器装新版本，把 flows 导入测试，主安装保持可用。
- **★必须随数据同搬的四样：实例数据库、加密密钥、文件、知识库存储**。密钥不搬 → 数据还在但已存的凭据/密钥字段解不开，表现为"升级后全都要重配"。→ 判据：迁移清单里没有"密钥"这一行 = 迁完必返工。
- **★首次用新版本启动前先留备份**，否则回退点消失（r1388C-1 同轴，此处是它的操作前置）。
- **★隔离实例先跑通再动主实例**：桌面版可原地升级，但要隔离必须装到另一台机器再导入 flows；Docker 用独立容器并行跑；隔离实例里改过的 flow 要导回主实例，避免组件升级做两遍。
- **★组件升级前先自动建 flow 备份**（"Create backup flow before updating"），没有导出过的项目靠它兜底。
- **★升级前先读 breaking 段，别按旧口径写调用**：本例 1.14 的破坏性变更是——Python 3.10 停止支持（3.11–3.14，3.15 仅实验）；请求级全局变量从 `X-LANGFLOW-GLOBAL-VAR-*` 头改到 body `globals`，且**仅 sync 接受**，stream/background 带 globals 直接 422；含 Human Input 组件的 flow 不能再跑 sync/stream，必须 background；Parser 模板只支持顶层字段。→ 判据：**"升级后跑不通"先查这类请求形态与组件模式的收窄，而不是先怀疑环境**。
- → **提升层**：工作流（升级方式选择与迁移清单）／可复用 Skill（升级四查：新环境了吗、密钥同搬了吗、备份在哪、breaking 段读了吗）。触发词：new virtual environment upgrade、encryption key 迁移、in-place 保留不兼容 provider、隔离实例导入 flows、globals 仅 sync、Human Input 仅 background、Parser 顶层字段。
## r1511C-3 · "命令回 OK"不等于"已生效"：升级/发布后要独立核验在线版本与构建号，预期失败也要证明旧版仍在服务（来源：docs.openclaw.ai `concepts/qa-e2e-automation/extending-the-stack`，15,119 字符，2026-12-21 r1511C 实拉；逐串命中 `An update.run acknowledgement starts work; it does not prove the update activated` / `compares the live Gateway version and build ID with package/dist/build-info.json` / `An already-current run can pass without a new trial only when the selected build is already serving` / `must leave the previous build serving` / `missing or invalid evidence still fails verification`）
- **★受理回执 ≠ 生效**：`update.run` 的 ack 只说明"工作开始了"；必须跟 run ID、再比对**实际在线版本与构建号**和包内 `build-info.json`。判据：报告里写的是"在线版本＝X、构建号＝Y"，不是"已下发更新"。
- **★"本来就是最新"与"刚升成功"要分开判**：只有所选构建本来就在服务时，才允许不跑新 trial 直接判过；否则必须看到新 trial。
- **★故意失败也要验证**：预演（preparation）与回滚（rollback）两类预期结果，必须保持**旧版本继续服务**——把"没升上去"当成通过，前提是旧版确实还在跑。
- **★证据缺失/无效就算失败**，不因命令退出码为 0 放行；读不到在线版本等于未验证。
- **提升层**：工作流（发布后核验）／工具（版本与构建号比对）。触发词：发布核验、update 回执、build-info、在线版本、回滚验证、old build still serving。

## r1572B-4 · 换"谁负责更新"之前，先钉住 profile 与版本（来源：docs.openclaw.ai `platforms/mac/switch-to-npm`，685 词，2026-12-24 r1572B 一手实拉；逐串命中 `In every terminal you use for these steps, including rollback, first run export OPENCLAW_PROFILE=default` / `openclaw can select whichever profile installed the app's terminal command` / `Removing the LaunchAgent drops its environment` / `Step 4 installs that exact version so the npm CLI can read your existing state. Stop if the command can't verify the version` / `openclaw update refuses with Managed by OpenClaw.app`）
- **★每个终端先钉 profile**：不 `export OPENCLAW_PROFILE` 就可能**选中"当初装 App 时"那个 profile**，后续所有命令打在错的状态目录上。这条对回滚同样成立。
- **★服务单元被删会带走它的环境**：卸载 LaunchAgent 会**丢掉只存在于该 unit 里的环境变量**，必须先把这类设置搬进配置或 `<state>/.env`。
- **★新装版本＝旧版实测版本**：先 `gateway status --deep --require-rpc` 读出**当前网关版本**，**装同一个版本**让新 CLI 能读懂既有状态；**读不出版本就停手**，不要"装最新再说"。
- **★旧发布目录不搬走，接管就不生效**：`<state>/git-install` 留着时，`gateway install` 会把新服务**重新挂回 App 的发布目录**，`update` 则直接拒绝并回 `Managed by OpenClaw.app`。要么 `mv` 到旁边，要么放弃接管。
- **判重**：`OPENCLAW_PROFILE` 3 处均为"清理作用域"语境 · `Managed by OpenClaw.app` 0 命中 · `require-rpc` 1 处（诊断命令用法）· `LaunchAgent 环境` 0 命中。重叠约 15%。**提升层**：工作流（更新通道接管顺序）／可复用 Skill（"换管理者先对齐版本与 profile"）。
- 触发词：OPENCLAW_PROFILE 每终端、LaunchAgent 丢环境、装同版本、git-install 不搬走、Managed by OpenClaw.app。

## r1572B-4 · 换"谁负责更新"之前，先钉住 profile 与版本（来源：docs.openclaw.ai `platforms/mac/switch-to-npm`，685 词，2026-12-24 r1572B 一手实拉）→ 全文见 `references/knowledge-base.md` §r1572B-4。要点：每个终端先 `export OPENCLAW_PROFILE`（否则可能选中"装 App 时"的 profile）；卸 LaunchAgent 会丢它独有的环境，先搬进配置/`.env`；`gateway status --deep --require-rpc` 读出当前版本并**装同一版本**，读不出就停手；`<state>/git-install` 不搬走则 `gateway install` 会把服务挂回 App 发布目录、`update` 直接拒（`Managed by OpenClaw.app`）。**提升层**：工作流（更新通道接管）／可复用 Skill（换管理者先对齐版本与 profile）。触发词：OPENCLAW_PROFILE、LaunchAgent 丢环境、装同版本、git-install。

## r1573B-2 · 卡住的更新要先解租约再重试；回退要"备份 + 对应构建"成对留（来源：docs.openclaw.ai `releases/2026.11.5`（217,949 词）与 `releases/2026.10.3`（2,750 词），2026-12-24 r1573B 一手实拉；逐串命中 `Keep a verified pre-upgrade backup and its matching build when you need the option to return to an older release` / `blocked updates falsely reporting that another update is already running when a failed or cancelled updater still holds installation custody, naming the lease holder and repair steps instead` / `Updates can clear eligible leftover recovery work and archive completed update records that previously blocked the next upgrade` / `Already-blocked older updaters need the manual installation or recovery first step; an independent recovery helper can preserve the completed record and unblock the original updater` / `Doctor can remove an eligible abandoned npm updater copy that prevents the next update` / `Keep the recovery journal and its permissions intact` / `Keep the whole build directory together`）
- **★"另一个更新正在运行"多半是假象：真因是残留租约**：失败或被取消的 updater **仍持有安装租约**，系统就报"已有更新在跑"。新版本的正确做法是**指名租约持有者并给修复步骤**。判据：**看到"已在运行"先查持有者，不要等它自己结束**。
- **★解卡要在"受影响的那个安装"里做**：等 updater 工作进程结束 → 在**出问题的安装目录**执行 `doctor --fix` 清掉废弃的 updater 副本 → 再重试；**恢复日志与它的权限必须原样保留**（那是证据，也是下次的钥匙）。
- **★老版本被卡住时：先手动装/先走恢复，再谈自动**：已卡死的旧 updater 需要**手动安装或恢复的第一步**；独立恢复 helper 的作用是**保住"已完成"记录**再放行原 updater——不是重置一切。
- **★能自动清的只有"合格残留"**：符合条件的残留恢复工作与已完成更新记录可以归档/清理，但**"合格"是前置条件**，不是"看到就删"。
- **★回退的资产是"一对"：可验证备份 + 与之匹配的构建**：只有备份没有对应构建，回到旧版本这一步仍然做不到；**整个构建目录要整份保留**，缺服务运行时检查的旧产物需要**重建**。
- **判重**：`matching build` 0 · `installation custody` 0 · `recovery journal` 0（本库）· `lease` 仅泛用。与 §r1573A-1（升级前体检与拒装）、§r1572B-4（换更新负责人前先钉 profile）分工：A-1 管"要不要升"，本条管"卡住怎么解、怎么回退"。重叠约 25%。**提升层**：工具（解卡命令面）／工作流。
- 触发词：已在运行是假象、租约持有者、doctor --fix 清 updater、保留恢复日志、备份配构建、构建目录整体保留。
## §r1574C-3 · 恢复选档三序：先规范化路径、再按元数据筛、最后才哈希；守卫检查不许每次全量复制（来源：docs.openclaw.ai `releases/2026.11.8`，7,687 词，2026-12-24 r1574C 一手实拉；逐串命中 `selecting the wrong archive on POSIX systems when the archive path contains a symlinked directory followed by ..` / `hashing unrelated or incomplete retained recovery captures before rejecting them, saving disk I/O on large databases` / `avoiding 12 redundant full-database copies and main-thread pauses per update` / `extending the timeout to 20 minutes, during which a managed Gateway may stay stopped`；全文见 `references/knowledge-base.md` §r1574C-3，本行仅留路由）
- 要点：① 归档路径先 **realpath 规范化再比较**——符号链接目录后跟 `..` 会解析到别处，选错归档；② 候选**先按元数据筛掉不相关/不完整的，再算哈希**（大库上省大量 IO），但最终选中的那个必须完整校验；③ 守卫/体检类检查**不许每次整库复制**（一次更新里 12 次全量拷贝 + 主线程停顿），改成只读快照或增量；④ 慢存储上的超时预算要按"**期间服务可能一直停着**"来给，而不是按正常 I/O 估。**提升层**：工具（路径规范化与筛选顺序）／工作流（恢复与体检成本）。触发词：symlink 加 ..、选错归档、先筛后哈希、守卫全量复制、停服窗口超时。
## §r1575B-4 · 换包前先查"谁占着要改的库"：迁移会被阻塞就停手并点名 PID（来源：docs.openclaw.ai `releases/2026.11.13`，14,006 词，2026-12-24 r1575B 一手实拉；逐串命中 `Stops openclaw update before replacing the package when an unmanaged running Gateway would block a required database migration` / `showing the pending schema changes and Gateway PID so you can stop it first`；全文见 `references/knowledge-base.md` §r1575B-4，本行仅留路由）
- 要点：① 升级含 schema 迁移时，**先探有没有未受管进程占着那个库**；② 会阻塞就在**替换包之前停手**，并报出待执行变更与占用 PID，让人先停；③ 不能"先换包再看能不能迁"——换完迁不动，回退面更大。判据：升级前问"这次迁移谁会让路"。**提升层**：工作流（升级前置探测）／工具（占用者识别）。触发词：迁移前探占用、unmanaged Gateway、停手点名 PID。

## §r1575C-2 · 换进程先交还状态句柄；启动先结算未完成升级计划（全文见 `references/knowledge-base.md` §r1575C-2，本行仅留路由）

- 要点（来源：docs.openclaw.ai `releases/2026.11.12`，4,413 词，2026-12-24 r1575C 一手实拉；逐串命中 `releasing database custody before starting the replacement process` / `settling pending upgrade plans before loading config` / `If an interrupted upgrade plan is invalid or unreadable, Gateway startup refuses to proceed and preserves the plan file for recovery`）：更新/重启换进程前的动作顺序固定为「**先交还 SQLite 状态句柄，再起新进程**」，带着句柄启动替换进程会互相锁死；启动顺序固定为「**先结算未完成的升级计划，再加载配置**」——否则读到旧元数据或跳过恢复；计划文件非法/不可读时**拒绝启动并保留计划文件**，不许"跳过继续跑"。判据：任何"换进程"与"读配置"的动作，前面都必须有一个"先清未结算事务"的步骤。**提升层：工作流（启动与交接时序）**。

## §r1576A-2 · 升级失败回滚要保住"已迁走的数据"与"原文件可再导入"（全文见 `references/knowledge-base.md` §r1576A-2，本行仅留路由）

- 要点（来源：docs.openclaw.ai `releases/2026.12.19`，11,782 词，2026-12-24 r1576A 一手实拉；逐串命中 `Keeps existing chats available after a failed update rolls back, even if OpenClaw had already started moving them to the new database` / `OpenClaw keeps the original chat files available for another import if you restart or retry the update`）：回滚的目标不是"回到旧版本"，而是"**旧数据仍可读、且原文件还在，能再导一次**"。半迁移状态最常见的事故是：新库写了一半、旧索引已删，回滚后两边都不完整。判据：迁移类升级先保证「原文件只读副本」在回滚窗口内不删；回滚验收要能打开升级前的历史，而不是只看进程起来了。**提升层：工作流（升级/回滚时序）**。

## §r1576C-2 · 预演 exit 0 也可能"不可升级"：必须读结构化失败清单（全文见 `references/knowledge-base.md` §r1576C-2，本行仅留路由）

- 要点（来源：docs.openclaw.ai `releases/2026.12.17`，10,396 词，2026-12-24 r1576C 一手实拉；逐串命中 `Lists database compatibility problems and invalid or unreadable settings in the JSON failure list when they would block an update. A preview can still exit successfully, so check that list in your automation` / `Inspect failures in openclaw update --dry-run --json for database-schema-preflight , invalid-config and config-read-failed`）：`--dry-run` 成功退出只说明"预演跑完了"，不说明"能升"。判据：自动化里必须解析 JSON 的 failures 数组，按三类硬失败分别处理——**库结构预检**（不可逆的 schema 迁移）、**配置非法**（读不懂的字段）、**配置读不出**（权限/IO）；只有清单为空才算可升。**提升层：输出校验（预演判据）／工作流（升级门禁）**。

## §r1577A-3 · 步骤成功不等于已激活：维护动作跑完只证明"做过了"（全文见 `references/knowledge-base.md` §r1577A-3，本行仅留路由）

- 要点（来源：docs.openclaw.ai `releases/2026.12.16`，8,511 词，2026-12-24 r1577A 一手实拉；逐串命中 `A successful plugin maintenance step alone does not establish activation` / `The summary may be omitted if the report exceeds its size limit` / `Rerunning the Linux npm installer now switches a running managed Gateway to the newer release when that release supports staging. Stopped Gateways stay stopped until you start them` / `The installer verifies the running build`）：安装/构建/校验任一步成功，都只说明那一步做完了。判据——**① 激活是独立状态**，必须单独验证运行中的构建（读版本/健康检查），不能由前置步骤的成功推断；**② 报告可能因为超长被省略**，摘要缺失不是"全都好"，缺证据就按未验证处理；**③ 装完不等于在跑**——已停止的服务保持停止，要显式启动。**提升层：输出校验（激活证据）／工作流（升级收尾）**。

## §r1577C-1 · 清理旧版本前先查"谁还指着它"，而新保护要重启后才生效（全文见 `references/knowledge-base.md` §r1577C-1，本行仅留路由）

- 要点（来源：docs.openclaw.ai `releases/2026.12.14`，313,330 B / 2,877 词，2026-12-24 r1577C 一手实拉；逐串命中 `Keeps update cleanup from deleting a release that a node host, its supervisor, or a terminal session still uses` / `Restart older processes on the updated release to get this protection`）：旧版本目录不是"升级完就是垃圾"。判据——**① 删除前枚举占用者**（节点宿主、监督进程、仍开着的终端会话）任一在用即保留；**② 保护机制自身也要激活**：旧进程跑的是旧代码，重启到新版之前那条保护根本不存在，所以"已升级"不等于"清理安全"；**③ 收尾顺序是先重启占用者、再清旧版**。**提升层：工作流（升级收尾顺序）／工具（占用者枚举）**。

## r1578A-1 · 升级/重装的结局是四态机，「不确定」不是失败、取消也不是原子回滚

- 要点（来源：docs.openclaw.ai `releases/2026.12.13`（3,300 词，2026-12-24 r1578A 一手实拉）；逐串命中 `Explains in chat whether an update finished, failed or rolled back. If the outcome is uncertain, check Settings → Updates before trying again` / `Client developers must handle refusals that arrive before an update gets an ID` / `The update.run response still requires runId` / `Check for null before using it when no run was created` / `Cancels a pending update when you reselect the running version` / `If cleanup fails, the other version may still start on restart even if the update appears interrupted` / `Blocks a prepared update if OpenClaw detects another managed Gateway running directly from the same release folder` / `The update preview names the Gateway to stop before retrying`）：升级类动作只有四种结局——**完成 / 失败 / 已回滚 / 不确定**，"不确定"不是失败的近义词，它是"证据不足以下结论"。判据——**① 不确定时先查状态位再动手**：面板/状态文件里已有权威结论时，重试是二次启动而不是修复，会把可回滚状态变成半套；**② 拒绝可能先于任务 ID 到达**：调用方要先判 `runId` 是否为空再使用返回值，"还没建任务就拒绝"是合法路径不是异常；**③ 取消 ≠ 原子回滚**：重选当前版本只会取消待处理更新，清理失败的残留仍可能在下次重启时把另一版本顶上来——所以取消后要独立核实"现在跑的是哪个版本"，不能以"已取消"结案；**④ 同一目录不得双实例并行**：发现另一个受管实例直接从同一 release 目录运行时，正确动作是阻断并指名要停哪个，而不是硬升。反例：把 uncertain 当 failed 直接重试，或取消后不复核运行版本。**提升层：工作流（升级状态机）／工具（版本与实例身份核验）**。触发词：更新结果不确定、rolled back、runId 为空、拒绝先到、取消待处理更新、同目录双实例。

## r1579A-1 · 恢复/回滚时“库+诊断日志”必须成对搬（docs.openclaw.ai `releases/2026.12.18`，46,131 词，2026-12-24 r1579A 一手实拉）

- 要点（来源：docs.openclaw.ai `releases/2026.12.18`，46,131 词，2026-12-24 r1579A 一手实拉；逐串命中 `keep the database and its matching private log directory together` / `export newer diagnostics and restore your pre-upgrade backup to a fresh location` / `A crash can lose recent diagnostics even after a turn finishes` / `Keep a pre-upgrade backup because older versions cannot read these logs`）：诊断日志拆成独立文件后，"库"不再是一个文件而是一个**集合**（库 + 匹配的私有日志目录）。判据——**① 成对搬**：只搬库，恢复后当轮诊断读不到；只搬日志，日志会挂到别的库上；**② 顺序固定**：停服务 → 取当前快照 → 导出更新的诊断 → 把升级前备份恢复到**新位置**，顺序反了就是拿新日志配旧库；**③ 日志不是事后可补的**——崩溃会丢最近诊断，即使那一轮已经跑完，所以升级前必须先留备份；**④ 老版本读不了新格式日志**，回滚前先把新诊断导出留存。反例：升级后把 state 目录整体覆盖回去，库回来了、日志与新库对不上。**提升层：工作流（备份/回滚配对与顺序）／工具（诊断目录定位）**。触发词：成对备份、库与日志、回滚顺序、升级前备份、诊断丢失。

## r1579C-5 · 代码降级不回退配置迁移（docs.openclaw.ai `releases/2026.12.9`，12,255 词，2026-12-24 r1579C 一手实拉）

- 要点（来源：docs.openclaw.ai `releases/2026.12.9`，12,255 词，2026-12-24 r1579C 一手实拉；逐串命中 `configuration changes are not reversed automatically by a code downgrade`）：--fix 类工具会**就地改配置、迁移数据**；把代码降级后，配置仍是新格式，二者不配套就会出“程序在跑、行为不对”。判据——**① 回滚清单分三层**：代码 / 数据 / 配置，各有版本与回滚步骤；**② 回滚前先导出配置 diff**，否则无法分辨哪些字段是 --fix 改的；**③ “程序起来了但行为不对”先查配置版本**，不要继续降级；**④ 升级前留一份配置快照**，与数据快照同批。反例：降级后旧版读到新配置字段，静默用默认值覆盖用户设置。**提升层：工作流（回滚分层）／工具（配置快照）**。触发词：doctor --fix、配置不回退、三层回滚、配置快照。

## r1584A-2 · 重装/更新不许动用户的本地分支与未推送提交：用 detached checkout 取远端 commit

（来源：docs.openclaw.ai/releases/2026.12.8（Updates and Maintenance 段，Git 重装与 marker 校验两条）；逐串命中 `resetting the local branch`／`unpushed commits`／`.openclaw-launcher`）

- **实证**：Bash Git 重装到**非 main 的命名分支**时，此前会**重置本地分支并丢弃未推送提交的引用**；修法是**用 fetched remote commit 的 detached checkout**，本地分支与未推送提交保持不动。同版还修了“未被跟踪的 `.openclaw-launcher` 标记文件会阻止精确 commit 重装”，而**真正的 tracked 改动与其他未跟踪改动仍然阻止**。
- **★判据**：**工具性重装只应改“要装的东西”，不应改“用户的工作状态”**。分支指针、未推送提交、工作区改动都是用户资产；重装脚本没有资格动它们。
- **★手法**：拿远端确切 commit 做 **detached checkout**——既装到目标版本，又不动任何本地引用。比起 “checkout 分支 + reset”，它把破坏面从“分支历史”缩小到“工作树”。
- **★白名单式校验**：干扰检查要**按“是否影响目标”分级**：自己生成的 marker（`.openclaw-launcher`）不阻止；真实 tracked 改动与他人未跟踪文件仍然阻止。**白名单必须窄到具体文件名**，不能“看着像生成物就放行”。
- **★自检**：操作前后各记录 `git rev-parse --abbrev-ref HEAD`、`git status --porcelain`、`git log @{u}..`，三者不变才算没动用户状态。
- **提升层**：工具（detached 安装路径）／工作流（重装前后状态核对）／可复用 Skill（重装三不动：分支、未推送、工作树）。触发词：reinstall、update、reset --hard、detached。
## r1585C-5 · 发布目标不得被工作区可写配置重定向：目标地址属于发布方，不属于仓库

（来源：docs.openclaw.ai/releases/2026.12.19.md（130,102 B / 12,087 词，2026-12-24 r1585C 实拉），Security and Privacy 段；逐串命中 `Blocks workspace Git settings that could redirect Gateway publishing to a different GitHub destination` / `Publishing now requires HTTPS`）

- **实证**：工作区的 Git 配置能把发布指向另一个 GitHub 目标——等于让“被发布的内容”决定“发布到哪里”。
- **★判据：发布/外发的目标地址属于发布方配置，仓库内可写文件不得覆盖**；必要时只允许在受控层（受保护配置/环境变量）设定。
- **★传输必须 HTTPS**：明文或可被改写的协议等于把内容交给中间人；普通命名远端（含企业版）照常可用，被禁的是重定向能力。
- **★与“目标选定即冻结”配合**：一次发布流程内目标只解析一次并留证，中途重读配置等于给重定向留窗口。
- **★验收**：在仓库配置里写一个伪造的发布远端，发布流程必须忽略它并在日志里说明“已忽略工作区级目标”。
- **提升层**：工作流（发布目标归属）／工具（配置层级与协议约束）。触发词：发布重定向、工作区 Git 配置、目标归属、HTTPS、发布方配置、忽略工作区级目标。


## r1588C-2 · 升级前的兼容性检查分两档：已知读不了你的库就拦，兼容性未知就要求先备份（来源：openclaw releases 2026.12.20 §Updates and Maintenance；逐串命中 `Blocks an extended-stable update if the selected version is known to be unable to read your database. / If an older package lacks update support and its compatibility is unknown, OpenClaw recommends a backup in`）

- **两档处置，不是一个布尔**：选中的版本**已知**读不了当前数据库 → 直接**拦住**这条升级路径；版本太旧没有升级支持、兼容性**未知** → 不假装安全，要求先做备份再继续。
- **判据**：升级/迁移前检查写三个出口：`compatible` / `known_incompatible`（拦）/ `unknown`（要求备份或人工确认）；把 unknown 并进 compatible 是拿数据赌运气。
- **判重**：compatibility is unknown 0 命中。与 §r1584A-2（重装/更新不许动本地分支与未推送提交）分工：那条管**代码资产**，本条管**数据可读性**。重叠约 15%。
- **提升层**：工作流（升级前检查）／工具（三态校验）。触发词：extended-stable update、unable to read your database、compatibility unknown、backup first。

## r1590C-5 · 发布推送屏蔽仓库本地 push.* 配置，不因此拒发 PR；报错不泄露值（来源：openclaw releases 2026.12.8 §Plugins and Integrations；逐串命中 `Fixes `github_publish` refusing to open pull requests from checkouts with ordinary repository-local `push.*` settings (such as `push.default=simple` in linked worktrees), suppresses local push options and signing during publication pushes, and names any remaining unsupported Git transport keys without exposing their values.`）

- **事实**（#216601）：`github_publish` 过去遇到仓库本地普通的 `push.*` 设置（如 linked worktree 里的 `push.default=simple`）就拒开 PR；现在发布时屏蔽本地 push 选项与签名，并在仍有不支持的 Git transport 键时点名该键但**不暴露其值**。
- **★判据：发布工具要用自己的推送参数覆盖仓库本地配置**，别把本地 dev 习惯当错误拒掉；诊断只报键名不报值（防泄凭据）。
- **提升层**：工具（发布推送参数隔离）／安全（诊断脱敏）。触发词：repository-local push.*、push.default=simple、suppresses local push options、without exposing their values。

## r1591A-2 · 重装/切换分支别重置本地分支：用远端提交的 detached checkout，本地分支与未推提交保持原样（来源：openclaw releases 2026.12.8 §Updates and Maintenance；逐串命中 `Fixes Bash Git reinstalls targeting a named non-main branch resetting the local branch and discarding references to unpushed commits before dependency installation. Reinstalls now use a detached checkout of the fetched remote commit so your local branch and unpushed commits stay intact.`）

- **事实**（#216574）：Bash Git 重装指定非 main 分支时，旧行为会重置本地分支、丢弃未推提交的引用（落依赖前就做了）；修后重装改为对「取到的远端提交」做 detached checkout，本地分支与未推提交保持原样。
- **★判据：重装/切版本只动工作区，不动 refs**——安装脚本要检出某个提交时用 detached HEAD，永远别 `reset --hard <branch>`；「装一个干净版本」和「保住用户手上的未推提交」必须能同时成立。
- **提升层**：工具（安装脚本的 git 用法）／可复用 Skill（重装安全清单）。触发词：detached checkout、unpushed commits、reinstall、non-main branch。

## r1591B-1 · 指定 tag 的更新只装该 tag 的已发布版本：dev 通道的 Git 检出不能装成 main 最新提交（来源：openclaw releases 2026.12.11 §Updates and Maintenance；逐串命中 `Fixes `openclaw update --tag` installing the latest `main` commit instead of the requested published release on dev-channel Git checkouts.`）

- **事实**（#218028）：在 dev 通道的 Git 检出上，`openclaw update --tag` 装成了 `main` 的最新提交，而不是请求的那个已发布 release；修后按 tag 装对应的已发布版本。
- **★判据：显式指定的版本优先于通道默认**——`--tag` 是精确请求，dev 通道的「跟 main」只是没指定时的缺省；两者冲突时按 tag 装发布物，别用通道策略盖掉用户的版本选择。
- **提升层**：工具（更新命令的版本解析）／工作流（发布与通道优先级）。触发词：update --tag、published release、dev-channel、latest main commit。

## r1591B-6 · 更新脚本的硬限额要按真实仓库体量留余量（git 历史列表 16 MiB→256 MiB），且修了更新器也修不到已装好的旧更新器（来源：openclaw releases 2026.12.11 §Updates and Maintenance；逐串命中 `Fixes `scripts/update-gateway.sh` failing on source checkouts when the Git history list exceeds 16 MiB, up to a new limit of 256 MiB. This change does not repair an already installed older updater.`）

- **事实**（#217791）：源码检出上 git 历史列表超过 16 MiB 时 `scripts/update-gateway.sh` 会失败，上限提到 256 MiB；并注明这个修复不会修好已安装的旧更新器。
- **★判据：硬编码限额要留现实余量**（16 MiB 对大仓库就是常态）；另记住「更新器修自身」的边界：已装的旧更新器不随新版生效，得先手动换一次。
- **提升层**：工具（限额与兼容）／工作流（更新器自举）。触发词：update-gateway.sh、Git history list、16 MiB、256 MiB、older updater。

## r1592C-6 · 更新器报「已是最新」不等于装好了：恢复后的插件缺依赖时，可同版本重装修复，不连累健康插件（来源：openclaw releases 2026.12.12 §Plugins and Integrations（PR #215669）；逐串命中 `reporting a restored npm plugin as up to date when required dependencies are missing / reinstall the same version to repair the plugin without reinstalling healthy plugins`）

- **事实**（#215669）：`openclaw plugins update` 曾在备份恢复后的 npm 插件缺依赖时仍报「已是最新」；修后可在版本号不变的情况下重装同一版本来补依赖，并且不重装其他健康插件。
- **★判据：「版本号最新」≠「装得完整」**——恢复/搬迁过的安装可能缺依赖；修法按「同名同版本重装」做局部修复，不做全量重装。
- **提升层**：工具（更新器判定）／工作流（修复优先于升级）。触发词：plugins update、up to date、required dependencies missing、reinstall the same version、healthy plugins。

## r1599A-3 · 安装失败回滚只还原自己改的入口，用户编辑过或无关命令一律不碰（来源：openclaw releases 2026.12.12 §Installation and Onboarding（PR #214793）；逐串命中 `If installation fails, the installer restores the previous launcher.` / `It leaves edited or unrelated commands untouched.`）

- **事实**（#214793）：通过 Bun 重装同版本 OpenClaw 时修掉了 `EEXIST`；安装失败会**恢复之前的 launcher**，且**用户编辑过的命令与无关命令保持不动**。
- **★判据：回滚按「所有权」圈定范围**——① 只撤销本次安装自己创建/改写的文件或入口；② 用户手工改过的、别的工具的同名命令不进回滚清单（先比对初始快照或写前记录）；③ 回滚失败要报告，不能转而「整目录还原」。
- **★反面**：失败后整目录还原或 `git checkout .`，把用户未提交的修改和别的程序入口一起抹掉。
- **提升层**：工具（安装/回滚边界）/ 工作流（变更前快照）。触发词：restores the previous launcher、edited or unrelated commands untouched、EEXIST、rollback scope。

## r1600B-6 · 知识库迁移先双轨并行：旧库原样保留继续答题，新库重建后分块全变要重测，所有消费者切完才删旧库（来源：Dify docs 2026-12-25 r1600-B 实拉 https://docs.dify.ai/en/cloud/use-dify/knowledge-base/upgrade-from-classic.md；逐串命中 `leaves the classic one as it is` / `Sections, summaries, and chunks are built fresh and won't match the classic ones` / `Delete the classic knowledge base only when no app uses it anymore`）

- **事实**（Dify upgrade-from-classic 文档，r1600-B 实拉）：经典知识库升级会**新建一个 Agent 知识库，原经典库原样保留**；在你把应用切换过去前，应用继续从经典库作答，可从容审查与测试新库。升级会**重新索引每篇文档，章节、摘要、分块都是新建的，与经典库不一致**。切换步骤是加新检索节点→用真实问题测→确认答得好再移除旧节点并发布；**只有当没有任何应用再用经典库时才删除它，包括无法切换的 Chatbot、legacy Agent、Text Generator 应用**。
- **★判据：数据/索引升级用并行双轨，不用原地替换**——① 新库先建、旧库不动，线上读旧库直到验收通过，天然可回滚；② **重建后的分块/摘要与旧版不同，旧评测结果不能平移**，必须用真实问题在新库重测检索与答案；③ 下线旧库是「所有消费者都切走」的终态检查，特别清点**无法迁移的老应用类型**；漏一个就删=线上断供。
- **★反面**：直接原地升级或切换后马上删旧库 → 新分块召回变差且老 Chatbot 还在用旧库，两边同时坏。
- **提升层**：工作流（双轨迁移与下线门禁）／发布维护（升级破坏面）。触发词：upgrade from classic、leaves the classic one as it is、built fresh、won't match、no app uses it anymore。

## r1601A-5 · 只有已发布触发器才出现在 Trigger 卡；暂停开关关掉即忽略事件（来源：Dify docs 2026-12-25 r1601-A 实拉 https://docs.dify.ai/en/cloud/use-dify/nodes/trigger/overview.md；逐串命中 `Only published triggers appear on the` / `While a trigger is off, its events are ignored`）

- **事实**（Dify Trigger 总览 .md 原文）：只有**已发布**的触发器才会出现在应用的 **Access Point > Trigger 卡**；看不到刚加的触发器时先确认是否发布。要暂停已发布的触发器，在 Trigger 卡上把开关关掉；**关闭期间它的事件会被忽略**。
- **★判据：Trigger 卡是“发布事实”的检查点，不是配置列表**——① 发布后看不见触发器 = 还没发布，不是节点丢失；② 维护/排障要停事件时优先用 Trigger 卡开关，别删触发器（保留配置，开回即恢复）；③ 上线检查单加一条“Trigger 卡可见且开关为 on”。
- **★反面**：把停用开关当删除或忘记开回 → 事件静默不进、日志无记录，排查时误以为外部没发。
- **提升层**：工作流（发布/暂停生命周期）／工具（上线检查点）。触发词：Only published triggers、Trigger card、switch it off、events are ignored、暂停触发器。

## r1601B-2 · Web App 两档生效：设置点 Publish 才上线，停用功能立即从线上移除且嵌入页同变（来源：Dify docs 2026-12-25 r1601-B 实拉 https://docs.dify.ai/en/cloud/use-dify/publish/webapp/web-app-settings.md；逐串命中 `changes flow immediately to the live web application` / `Disabling features in your app configuration immediately removes them from the published web app` / `Changes to settings automatically update embedded versions too`）

- **事实**（Dify Web App Settings .md 原文）：修改设置并点 **Publish** 后，改动立即流向用户正在访问的线上 Web App；但**在应用配置里停用已启用功能，会立即把它从已发布 Web App 中移除**；Web App 配置在所有部署形态生效，**设置变更自动更新嵌入版**（iframe/聊天挂件）。
- **★判据：发布面有两种生效时延，改动前先分类**——① 外观/文案/设置类：点 `Publish` 即上线，没有“保存草稿稍后发”；② 功能开关类：停用立即从线上消失，不能把它当灰度预览；
③ 嵌入页与直链共用同一配置，改一处嵌入站点同步变，回归时至少各看一个入口。
- **★反面**：以为停用功能只是草稿变更、慢慢回归 → 线上用户已看不到入口；或只测直链不测嵌入页，漏掉嵌入端差异。
- **提升层**：工作流（发布生效时延分类）／工具（嵌入部署回归面）。触发词：Web App Publish immediate、disabling features immediately removes、embedded versions update、发布生效时延。


## r1603B-5 · Dify 模板上架 Marketplace：双路径都不带 Secret；`.ifpkg` ≤10MB 要瘦身；Pending 可撤回、改内容等于新开一条 listing（来源：Dify docs 2026-12-25 r1603-B 实拉 `https://docs.dify.ai/en/cloud/use-dify/publish/publish-to-marketplace.md` 7,568B `ec0f5fc49371`；逐串命中 `without any Secret-type environment variable values` / `up to 10 MB` / `Pending` / `Draft` / `Delisted` / `creates a separate listing`）
- **★两种提交路径的脱敏差异**：Studio 里 `Publish > Publish Update > Publish to Marketplace` 自动上传时会**去掉所有 Secret 类型的环境变量值**；Creator Center 手工导出必须关掉 `Export secret values`（因为下载包的人可解包看到）。提交前还要求：所有用到的插件都**从 Marketplace 直接安装**、应用**至少真跑过一次**。
- **★包上限 10 MB，超了要瘦身而不是硬传**：删除未用节点与连线、缩短长提示词/代码/模板文本/HTTP 请求 body/变量值、Agent 或 Agent 节点删掉不需要的 skills 和 files。
- **★状态机**：提交后 `Pending` 审阅，期间可随时撤回回到 `Draft` 继续改；已发布后——**只改 listing 文案**（Overview/Setup）就下架到 `Delisted` → 编辑 → 重新送审；**改应用内部任何东西**（prompt/tools/model 设置）要提交更新后的应用为**新模板**（产生单独 listing），等新版上线后再手动 unpublish 旧版。
- **判据**：上架前做“Secret 清零 + 插件直装 + 实跑一次 + 包≤10MB”四项；改 prompt 想原位更新是做不到的，别在旧 listing 里反复等。
- **判重**：旧 r1014C 只记导出的 `Export secret values` 明文与导入依赖；`Publish to Marketplace` 仅旧轮一笔带过，`10 MB`/`Pending`/`Delisted`/`new listing` 均 0；重叠约 25%，增量是 Marketplace 提交流程、大小上限与更新策略。
- **提升层**：工作流（发布/更新流程）／可复用 Skill（上架前检查单）。触发词：Publish to Marketplace、Secret-type environment variable、Export secret values off、ifpkg 10 MB、Pending withdraw Draft、Delisted、new template listing。

## r1603B-6 · Dify 集成安装与权限：Install Preference 保存的 URL 会把 Marketplace 安装带到别的环境；GitHub/本地包仅付费版；权限与自动更新分层（来源：Dify docs 2026-12-25 r1603-B 实拉 `https://docs.dify.ai/en/cloud/use-dify/workspace/plugins.md` 4,991B `62e8fe624793`；逐串命中 `Install Preference` / `Professional and Team` / `Who can install and manage?` / `Who can debug?` / `only the workspace owner and admins can remove them` / `patch versions only`）
- **★安装进错环境先清 Install Preference**：从 Marketplace 安装若打开的是另一个 Dify 环境、不是你的 Dify Cloud workspace，去 **Install Preference** 清掉保存的 URL 再装。GitHub 公共仓库按 URL+version 安装、本地 `.difypkg` 安装都仅 **Professional/Team** 可用（Enterprise 管理员还可限制只能装官方或只能 Marketplace）。
- **★权限三层、移除只有 owner/admin**：`Who can install and manage?` 管安装与升级，`Who can debug?` 管把开发中插件挂到工作区远程调试的调试 key（远程调试仅 Prof/Team）；每个可设 everyone / admins only / no one；**移除集成只允许 owner/admin**。
- **★自动更新按类别分策略**：工具、模型、数据源等每个类别各自设 `off` / `patch versions only` / `always latest`，并作用到该类别下全部或选定子集集成。
- **判据**：装完不生效先查 Install Preference 是否指向旧环境；个人 Cloud 用户不要依赖 GitHub/本地安装（属付费档）；给工作区放开安装权限前先把自动更新设成 patch only。
- **判重**：`Install Preference` 全库 0；`Professional and Team` 条与旧 r1014C 的导出权限无关；与 r1602C 套餐额度不重叠；提升层：工具（集成安装排障）／工作流（插件权限与更新策略）。
- **提升层**：工具（集成安装排障）／工作流（团队权限与更新策略）。触发词：Install Preference、different Dify environment、GitHub ifpkg Professional Team、Who can debug、patch versions only。

## r1605B-3 · Dify 发布是"整包替换线上配置"：Web App/API/嵌入/MCP 读同一份配置，非 Enterprise 无 staging/production（来源：Dify docs 2026-12-25 r1605-B 实拉 `https://docs.dify.ai/en/cloud/use-dify/publish/README.md` 4,744B `36de3704ef60`；逐串命中 `Publishing replaces your live app with the current configuration` / `All publishing methods use the same app configuration` / `run an app in separate environments` / `Website embeds`）
- **★点 Publish 就是替换 live app**：不是快照/草稿并存——Dify 用当前配置替换正在服务的应用，用户**下一次交互**即见变化。发布前应先在 Preview 验证。
- **★一份配置四处生效**：Web apps 立即更新、API endpoints 服务最新模型/工作流配置、website embeds 自动反映变化、MCP servers 暴露当前能力；官方明言"所有发布方式用同一份 app 配置，设一次即可到处发布"。
- **★没有多环境分段**：非 Enterprise 只有一份线上配置；只有 **Dify Enterprise** 能把应用跑在独立环境（如 `staging` / `production`），让新版本先在一个环境测试、用户仍在稳定版本。个人 Cloud 用户要变更先自己留存旧版 DSL/应用配置以便回滚。
- **★发布前检查**：填 App description、图标与品牌、Access controls（是否只允许受信任网络，见 IP Access Control Professional/Team）、Rate limits（尤其 API 访问）。
- **判据**：对正在被他人使用的应用，Publish 前按"导出备份 → Preview 跑关键用例 → 确认 Web/嵌入/API/MCP 共用配置会一起变"再点。
- **判重**：`Publishing replaces your live app with the current configuration` / `All publishing methods use the same app configuration` / `run an app in separate environments` 全库 0；与 r1601B-2（设置项 Publish 才上线、停用功能立即从线上移除且嵌入页同变）重叠约 40%——r1601B-2 讲 settings 开关生效，本条增量是全渠道共用配置、Publish 整包替换语义、Enterprise 独有环境隔离。与 r1602A-5（嵌入 inputs）不重叠。
- **提升层**：工具（Dify 发布语义）／工作流（发布前备份与验证）／可复用 Skill（无 staging 平台的发布检查单）。触发词：Publish replaces live app、same app configuration、staging production Dify Enterprise、Access Point、republish embedded。

## r1611B-2 · 大版本配置迁移门：冻结备份 → 只改拆键 → 离线 validate（不抓取/不调模型/不发消息）→ 关投递试跑一次；回滚须版本与配置成对
- **来源**：Thysrael/Horizon `docs/upgrading.md`，4,857 B，SHA `cfe2dd38925a58faeafce23d521d324927c2bb4c`，2026-12-25 r1611-B 经 GitHub MCP `get_file_contents` 实拉；逐串命中 `does not fetch articles, call an AI model or send messages` / `with email, webhook and WeChat disabled` / `Do not use the 2.0 config with pre-profile code` 全库 0。
- **★第 0 步 冻结与备份**：暂停调度；记录当前 commit（`git rev-parse HEAD`）或镜像 ID；把 config、`.env`、data 目录备份到 checkout 之外（按实际 `--config` / `--data-dir` / Docker 挂载路径）；已有 Markdown 摘要原样保留无需转换。
- **★第 1 步 只改被拆的键**：2.0 会拒绝顶层 `version` 和 `filtering`——删掉 `version` 且**不要写 `"2.0"`**；`time_window_hours` 移到 `collection`；配额四项移到 `digest`。旧 `ai_score_threshold` 要分别填进每个内置 profile：旧默认 7.0，而 2.0 里缺失或 `null` 等于关闭评分过滤。没写 `profile` 的源现在走 AI 路由，`default_profile` 只是 fallback 不是强制；不想多一次分类调用就在源上钉死 `"profile": "tech-news"`。
- **★第 2 步 离线 verify**：`horizon --version` + `horizon_ops.py validate_config --params '{"config_path":"data/config.json"}'`。文档明说该检查**不抓文章、不调 AI、不发消息**；但要查 `data.missing_env`、`data.warnings`、抓取窗口与 digest 限值。**它不测 live 凭据**，别把 validate 通过当“账号可用的证明”。
- **★第 3 步 关投递试跑**：恢复调度前，先关闭 email、webhook、WeChat，手动跑一次并检查生成的 digest（该次会消耗正常模型费用）。确认输出后再开投递。
- **回滚成对**：停调度 → 切回记录的 commit/镜像 → 恢复**配套的** config 与 data 备份 → 重装该版本依赖或重启容器；**旧代码不能配新配置**。另：旧 item JSON 不是 2.0 checkpoint，换新 run id；字段从 `processing.analysis` 读 `score`/`reason`/`summary`/`tags`，多语言在 `processing.artifacts`；MCP 的 `score_items` 改报 `selected`、`filter_items` 改报 `threshold_override`。
- **判据 / 应用**：任何大版本配置 schema 迁移按“冻结备份→改拆键→离线校验→关全部投递试跑→再开投递→保留回滚对”走；回滚不是只回代码。**反面**：线上原地改配置；validate 过了就认为凭据没问题；带投递跑迁移先发给用户；旧数据硬套新 schema；只回滚镜像忘了回滚配置。**判重**：上述三串全库 0；与本节“发布态不可变/回滚重发旧快照”和依赖升级破坏面分工，本条补**配置 schema 迁移的验证与回滚配对**。**提升层**：工作流（升级门）/可复用 Skill（迁移清单）。触发词：upgrade gate、冻结备份、配置迁移、validate_config、missing_env、关投递试跑、旧配置不配新代码、成对回滚。

## r1618C-2 · 可空列的三段部署与回滚地板：schema-only → reader 全兼容 → 才开写；fresh DB 从 table metadata bootstrap（来源：GitHub `omnigent-ai/omnigent` `docs/comment-anchor-migration.md`，SHA `9ab77369b85a7e0a079fbe7cc1d9251b6d85af59`，2026-12-26 r1618-C 经 GitHub MCP 实拉；逐串命中 `anchor_metadata` / `CompressedText` / `f9b3e6c2a401` 全库 0）

- **变更形态**：revision `f9b3e6c2a401` 给 `comments` 加可空列 `anchor_metadata`，存压缩后的 provider-specific 坐标；存储上限 1,024 bytes（含压缩 framing），由应用层 `CompressedText` 类型校验，**没有 DB CHECK**；旧行保持 NULL，无 default/backfill/index，schema-only 版本也没有应用消费者；普通 ORM comment 查询此版本仍不取该列。表 metadata 含该列及 bounded 类型但不加 ORM property：fresh CockroachDB 从 table metadata bootstrap 并 stamp 当前 migration head，漏写会让新库静默缺列。
- **部署三步（缺一不可）**：
  1. 先合入并发布 schema-only；执行 `omnigent debug db-upgrade <database-uri>`（数据库启动也会跑链）并验证到达目标 revision。
  2. 把 reader-compatibility 应用部署到**所有**会读该库的 server 与 runner；该版本映射新列、从 legacy Files 列表排除锚定行、在 legacy send 改任何状态前拒绝锚定行，但**不**宣告 PR-anchor 能力、不接受锚定创建。
  3. 只有所有 reader 升级完，才部署本地 PR-review feature（启用锚定写合并向客户端宣告能力）。第 3 步前禁止写入任何 PR 行；schema-only reader 无法区分锚定行与 Files 评论，会把它们暴露成 offset-zero Files 评论。普通评论 writer 整个过程中都可继续省略可空列。
- **回滚地板**：一旦存在锚定 PR 行，feature 应用只能回滚到 reader-compatibility 版本并保留列与 anchors——reader 版本是**回滚地板**；即使已禁用新锚定写，也不能把 reader 退回 schema-only。没有任何锚定写之前，reader 版本可退回 schema-only；但早于 schema revision 的二进制重启时可能拒绝该 migration revision，迁移后它不是回滚目标。`downgrade` 会删列及全部 anchors，只为开发恢复测试，不是生产回滚手段；feature reader/writer 部署期间禁止 downgrade；将来若要从生产移除该列，要另走 staged deprecation（见数据库最佳实践）。
- **验证清单**：`tests/db/test_migration_comment_anchor_metadata.py` + `tests/db/test_migration_connections.py` 验证 migration 链只有一个 head、保留既有 comment、接受旧 writer、压缩 anchors round-trip、downgrade 仍保留 comment body；SQLite 跑生命周期，部署 CI 在其它数据库引擎跑迁移。`tests/db/test_db_models.py::TestSqlComment` 与 `tests/db/test_compression.py -k 'SqlComment or max_stored_bytes'` 验证 typed anchor 写入拒绝超过 1,024 stored bytes、codec 接受恰好等于 limit；raw SQL 与 reflected writes 绕过 codec，不受应用限制保护。
- **迁移评审四问**：① 旧 reader 看到新行会不会误解码（需要先发 reader 兼容做“读侧认识新格式”）；② 新 writer 能否在旧 reader 未下线时开写（不能）；③ fresh DB 初始化是否依赖 table metadata（ORM 没映射也必须让 metadata 带列）；④ 回滚最低可退到哪个版本（有数据后是 reader 版本，不是 schema-only）。**判重与提升层**：关键串全库 0；与 r1611B-2（配置大版本迁移门）互补：那条管配置备份/validate，本条管数据库可空列的三段发布与回滚地板。**提升层**：工具（发布顺序）／工作流（回滚边界）／可复用 Skill（加列迁移检查单）。触发词：schema-only、reader-compatibility、rollback floor、anchor_metadata、CompressedText、1,024 stored bytes、fresh CockroachDB bootstrap、staged deprecation、raw SQL bypass。
