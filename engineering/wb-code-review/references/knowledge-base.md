# wb-code-review 知识库

> 正文新增评审节的原文与判据留档。

## r1218A-1 · 读者负担是两轴：要追几层 + 要记多少可变状态；透传层删掉，状态按阶梯收窄（来源：GitHub `backnotprop/pstack`·`skills/principle-minimize-reader-load/SKILL.md`（SHA `19dd4876d6e92c04caa2729d37ac87ac126d20ed`），2026-12-10 r1218A 本轮实拉；逐串命中 `Reader load is the work a reader must do to understand code` / `two independent axes: layers to trace between the question and the answer, and hidden or mutable state to hold in their head` / `Collapse layers that only forward: wrappers with one caller, adapters with no second implementation, pass-through methods. Inline them.` / `Shrink state scope: returns over mutations, locals over fields, fields over module state, module state over globals. Derive instead of sync.` / `Name an invariant once at the boundary, not in every consumer.` / `can a new reader answer "where does X come from?" and "what can change X?" in under 30 seconds?`）

- **两轴**：层数（问题到答案要追几层）+ 隐藏/可变状态（读者要同时记住多少）。
- **删透传**：单调用方 wrapper、无第二实现的 adapter、pass-through method 一律内联；删掉后复杂度消失＝透传，复杂度在 N 个调用处重生＝它挣位置。
- **状态阶梯**：返回值 > 局部 > 字段 > 模块状态 > 全局；能派生不双写，不变量只在边界命名一次。
- **30 秒验收**：新读者能答"X 从哪来""什么能改 X"才算过关；答不出继续砍层/砍状态，不靠加注释。
- **分工**：r1087C 已列薄抽象/身份包装为阻断项，本条补双轴、删除判据、状态阶梯与验收线。
- **提升层**：可复用 Skill / 工作流。
## r1218C-1 · 同一纠正出现两次就把它变成“下一次不可能再犯”的结构约束（来源：GitHub `backnotprop/pstack`·`skills/correct/SKILL.md`（SHA `c45e06f48a0982ae19f92c6e83a8cd05988097a3`），2026-12-10 r1218C 本轮实拉；逐串命中 `The operator keeps correcting agents in this repo for the same mistakes` / `A class counts once it has happened twice` / `Eliminate it with architecture` / `Enforce it with types so the bad state can't be written` / `a lint or CI check whose error names the file, type, or function to use instead` / `Test the behavior` / `Write docs or agent rules last` / `Prove each new check fails on a real past mistake` / `keep a table ... that pairs each rule with what enforces it` / `If the rule was already there and nothing enforces it, that's a repeat`）

- **★先按“错误类”归档，不按单条修**：读最近提交、回滚、review 评论、agent 指令文件、解释 workaround 的注释，把同类错误合并；**一类出现两次才算类**，单次口误不立规矩。→ 判据：**按单条修只会得到一堆一次性补丁**；按类修才能回答“这类事以后怎么不再发生”。
- **★按“最高能生效的层级”修，顺序固定**：① 架构消除（每块状态一个所有者、每件事一条支持路径、隐藏内部让错误 import 直接失败、删掉旧做法与死代码）；② 类型约束（让坏状态写不出来）；③ lint/CI 检查（报错信息直接点名“改用哪个文件/类型/函数”，存量普遍时只拦新增）；④ 行为测试（修/删“行为坏了仍通过、只改内部就失败”的测试）；⑤ 文档/agent 规则最后写，只写判断类事项。→ 判据：**文档放最后，是因为跳过它没有任何东西会失败**；能用架构或类型挡住的事，不要退化成“再叮嘱一遍”。
- **★每个新检查必须在真实历史错误上先失败**：拿一条过去确实发生过的错误证明这道闸能拦住它，再合并；本地与 CI 跑同一条命令。→ 判据：**没在真实错误上失败过的检查，只是看起来有用**；先证明它能红，再相信它会红。
- **★规则表要与执行器成对**：在 agent 指令文件里维护“规则 ↔ 由什么强制执行”的对照。用户再次纠正时：修错并补规则；若规则本来就有却没人执行，这就是 repeat，必须在同一次改动里补到最高层级。→ 判据：**只写规则不写执行器，等于把纪律交给记性**；规则一旦挡不住，就删掉它，别留成装饰。
- **★例外必须可追踪**：只能写在触发的代码行上，带原因、到期日、人工批准。→ 判据：**无到期日的例外会永久化**，最后没人知道它为什么存在。
- **与既有代码审查条目的分工**：`wb-code-review` 的 r1218A-1 管“读代码时降低读者负担”；本条管**把重复出现的纠正升级为架构/类型/lint/测试约束，并用真实历史错误验证闸门**，重叠约 25%，独有增量 >75%。→ **提升层**：工作流（纠错升级路径）/ 可复用 Skill（错误类→执行器检查单）。触发词：correct、mistake classes、happened twice、architecture first、error names the fix、prove the check fails、rule table、exception expiry。

## r1221A-2 · 小 diff 的爆炸半径：先找“它之所以安全的那一个事实”，按五级证据阶梯证到“跑过真代码”（来源：GitHub `backnotprop/pstack`·`skills/blast-radius/SKILL.md`（SHA `1f5c95140597b8aa42fadf165e1aa0bca01639ff`），2026-12-10 r1221A 本轮实拉；逐串命中 `Listing the callers is not the job` / `Find the one fact it's safe because of` / `You said so. Worthless on its own` / `You ran it` / `You reproduced it in the running app` / `never make up a caller or an API`）

- **★列调用者不是爆炸半径，grep 看不到的才是**：真正要查的是库自身源码与钉住的版本/本地补丁、运行时机（microtask、卸载与 teardown）、API 返回的 JSON、DB 列、wire format、另一语言读同一批字节、feature flag、下游三跳。→ 判据：**符号搜索只能找到同名引用，找不到“格式/时序/契约”层面的断点**；只交调用者清单等于没做。
- **★先找“这个改动之所以安全的那一个事实”**：多数看着危险的改动只靠一个事实成立，例如“这次调用只丢弃已死的缓存项，别的什么都不做”。这个事实成立，大类风险一次清掉；时间花在这里，不要摊在长长的 maybe 清单上。→ 判据：**找不到承重事实，就还没有爆炸半径结论**。
- **★证据分五级，必须说停在哪一级**：① 你说安全（单独无价值）→ ② 指到真实 `file:line` 或库源码 → ③ 走一遍失败路径，证明到不了 → ④ 写脚本/测试调用真实代码，错了就大声失败 → ⑤ 在运行中的应用里复现。第 4 级通常只是一个导入同版本库、调用被担心函数的小脚本。→ 判据：**没跑过真代码的“安全”，只能标 unproven**；搜索不到也是答案，但不能编造调用者或 API。
- **★风险分行记账，确认与已排除分开**：每条风险写“怎么坏 + `file:line` + 发生概率 + 代价 + 怎么查”；已查且排除的单列，并说明为什么没事；最后给合并前最便宜的复现脚本。宽改动再用多模型 arena 同题互查。→ 判据：**确认风险与已排除风险混在一张表里，读者无法判断还剩多少未知**。
- **与既有审查条目的分工**：`wb-code-review` 的 r1218A-1 管读代码时的层数与状态负担，r1218C-1 管重复纠正升级为结构约束；本条补**diff 之外的跨边界断点、单一承重事实、五级证据与确认/排除分账**，重叠约 25%，独有增量 >75%。→ **提升层**：工作流（发布前爆炸半径核查）/ 可复用 Skill（承重事实与证据阶梯模板）。触发词：blast radius、what could this break、one fact it's safe because of、file:line、ran it、reproduced in the running app、unproven、cleared。

### r1249B-1 · 复核要有"基线"：按内容指纹增量、已登记缺陷不重复报也不阻断合并（来源：GitHub `cloudflare/security-audit-skill`·README 27,695 字符 2026-12-11 实拉；逐串命中 `baseline: the content id of each reviewed file and the findings` / `it does not report again a defect that the audit already listed in the files of the change, and it never blocks a merge on one` / `about 13% of the units and 16-20% of the tokens of a full audit` / `A finding that is still present keeps its id`）

- **★基线不是"上次报告"，是"文件内容指纹 + 发现清单"**：一次全量复核写出 `baseline.json`，里面是**每个已审文件的 content id**与发现项。下一轮判断"要不要重审"看内容指纹变没变，不看修改时间——时间会骗人（格式化、改注释都算变），指纹不会。
- **★差量复核对"已登记缺陷"有三条纪律**：① 不重复报——变更涉及的文件里若有基线已列的同一条缺陷，不再报一次；② **绝不因为它阻断合并**——老问题不该卡住新改动，否则团队会为了过门禁去删检查；③ 缺陷身份延续——仍然存在的发现**保留原 id**，便于跨轮追踪"这条修没修"。

## r1278A-2 · 告警靠指纹跨运行认人、靠 category 与既有扫描器并存：路径不是身份，替换不是集成（来源：GitHub `pbakaus/impeccable`·`README.md`，SHA `a7227e8cf1af591264f72b9827f60529bf8a17e2`，2026-12-12 r1278A 经 GitHub contents API 实拉）
- **身份不由扫描器给**：指纹字段留空、由上传动作补 `primaryLocationLineHash`——同一缺陷换行、挪文件后仍算同一个告警；靠路径当身份会把重构读成新缺陷。
- **同类扫描器要并存不要替换**：用 `category` 把本次上传放在既有扫描器旁边，否则后上传的直接顶掉前一个，历史告警全被清空、等于假干净。
- **只对「新」告警失败**：老告警留在 PR 上供人 dismiss，不因历史债把每次合并永久打红；修复后传空 `results` 数组才是关闭告警的正确信号。
## r1314A-1 · Git 扫描安全与失败重跑纪律（KB 镜像）（来源：GitHub `stablyai/orca`·`docs/agents-md-refs/git-workflow.md`，SHA `a59e63c22ae6108ff7030cd9d16df76895ce51d2`，2026-12-14 r1314A 实拉）
- ref×tree 扇出：逐 ref 跑 `git ls-tree -r`/`git show` 是乘法，`sort -u` 前可占 GB；源码搜索用 `rg` 扫工作树，历史用具名 ref + 显式路径 + `--max-count` 有界输出；无修饰 `--all` 不是第一诊断；无界扫描先量 ref 数、说明代价、拿确认。
- CI 重跑：`gh run view --log-failed` 看日志，`gh run rerun --failed` 只跑失败作业，成功作业保留；改码必须推新提交验证（旧 run 测旧 commit）；局部重跑缺分片/选择证据时回落到全量，残缺证据只能参考。
## r1315A-1 · 公开面纪律：测试的方便不许冻成公开承诺，出口键全仓一个含义（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/defensive-patterns/package-surface.md`，SHA `4fc9711af1ea46edd1476f7953fc0744d3f4a669`，2026-12-14 r1315A 经 GitHub 工具实拉全文；逐串命中 `a test-only need never becomes a permanent export` / `The rule stops a test convenience from freezing into published API` / `a default export beside the four makes the Loader discard the function plugin's namespace` / `a package never opens a key for its own local purpose` / `A key that only a handful of packages use without a documenting owner is not a precedent`；全库 `测试便利` 0 · `永久导出` 0 · `public API` 0）
- **★测试需要不是公开理由**：同包测试走相对 `../src/...` 或文档化的 `./src/*` 子路径拿内部实现，绝不为了测试把 helper 加成第五个导出。→ 判据：**为测试开的门，最后都成了别人依赖的墙**——一旦发布就删不掉。
- **★入口两种形式不许混用**：函数式插件具名导出 `name`/`inject`/`Config`/`apply`，服务式插件默认导出类；两者并存时加载器会丢掉具名命名空间，等于插件没加载。→ 判据：一个为图方便的 `export default` 就能让四件套失效。
- **★出口键一个含义、全仓一致**：`./client`、`./types`、`./src/*` 这类标准键各有唯一含义；要新开键，先改拥有该规则的文档与机检、再落地。"只有几个包这么用"不是先例，是待审项。→ 判据：**每个包一套自己的键，等于出口面没法定检**。
- **★边界**：只约束加载器插件入口；内部模块、helper、hook 照常导出，Host 入口的服务定义类与错误类型是预期导出，测试夹具留在自己包内。
- **审查问句**：这次改动有没有让"测试的方便"变成"永久的承诺"？有没有新增一个只有本包懂的出口键？
- **分工**：r1314A-1 管扫描规模与 CI 重跑证据链；本条管**导出面与公开契约**。→ **提升层**：工具（导出面机检）／工作流（审查清单新增两项）／可复用 Skill（"方便 vs 承诺"问句）。触发词：test-only export、permanent export、Loader 四件套、mixed entry、exports key set、not a precedent。

## r1316A-2 · 边界审查四问：不变量只能原主执行，跨 owner 改动要解释四件事，fixture 不证抽象（来源：GitHub `paperclipai/paperclip`·`rules/module-boundaries.mdc`，SHA `33915cae0e5d8e320f5f7cfdb059d2cec428b3f8`，2026-12-14 r1316A 经 GitHub 工具实拉全文；逐串命中 `Authorization, company isolation, audit, transactions, and resource ownership retain their existing owners` / `Adapters must neither bypass controls nor create parallel enforcement paths` / `explain the capability, why existing contracts are insufficient, affected consumers, and behavior with the feature absent or disabled` / `Shared code consumes normalized domain contracts, not provider payloads or SDK types` / `One consumer can justify it; speculative reuse or another fixture alone cannot` / `A different-protocol fixture can expose coupling but proves neither production compatibility nor the abstraction's necessity` / `Identifier searches, line counts, and passing CI alone do not establish sound boundaries`；全库 `不变量所有权` 0 · `投机复用` 0 · `并行强制路径` 0）
- **★不变量所有权不动**：授权、租户隔离、审计、事务、资源归属留在原主；适配器**既不得绕过控制，也不得建一条并行的执行路径**。→ 判据：**"两处都能强制"= 两处都可以被绕过**，并行路径迟早分叉成两套语义。
- **★实现细节不许外溢**：provider 协议、载荷解析、绕坑补丁、特性时序留在 owner 内；共享代码只吃**归一化领域契约**，不吃 provider payload 或 SDK 类型；注册表与分派分支只能"选实现并委派"，不许把业务规则搬进去。
- **★契约要窄**：传必需依赖，不传整个 service context；**移动代码或重命名接口不减耦合**；一个消费者足以成为复用理由，**投机复用或再加一个 fixture 不够**；不同 provider 的差异要保留，不强行统一成一个接口。
- **★跨 owner 的改动必须解释四件事**：新增什么能力 / 既有契约为何不够 / 受影响的是哪些消费者 / **特性缺席或关闭时是什么行为**。相关文件成组提交；目录表、品牌、schema、注册可以留在既有位置，但不许让共享执行层学会 provider 协议。
- **★所有权与交付范围分开**：平台改动照样要切成可单独 review 的切片（或写清 PR-stack 依赖），说清对既有消费者的影响；测试与文档跟行为走；不接受不可用的中间态，也不按文件数凑交付。
- **★验证走消费者，不走 helper**：通过新增与相关的既有消费者跑**可观察行为**，包含受影响方"缺失/关闭"状态；只调 helper 不算验证。
- **★fixture 的证明力有上限**：不同协议的 fixture 能暴露耦合，但**既不能证明生产兼容，也不能证明抽象非做不可**；标识符搜索、行数统计、CI 绿都不等于边界正确。
- **分工**：r1315A-1 管"公开导出面"的冻结纪律；本条管**模块边界与不变量归属的审查判据**。→ **提升层**：工作流（跨模块改动的评审清单）／可复用 Skill（边界四问）触发词：invariant owner、parallel enforcement、normalized domain contract、absent/disabled behavior、one consumer justifies、fixture proves neither。

## r1316C-1 · PR 评审四纪律：模板段填全、失败留在验证记录、本仓不要求 UI 截图、越 1000 行要理由（来源：GitHub `paperclipai/paperclip`·`rules/pull-request-review.mdc`，SHA `462422570146577cc232f543428d0834a0190fd1`，2026-12-14 r1316C 经 GitHub 工具实拉全文；逐串命中 `Request missing thinking paths and missing explanations of what changed, why it matters, the benefits, verification, or risks` / `Check that material failures remain accounted for after a successful retry` / `Do not request UI screenshots in PR reviews for this repository` / `This repository rule takes precedence over the older organization instruction` / `require a concrete reason for keeping the implementation together` / `Flag an unexplained crossing and suggest a cohesive extraction` / `does not require unrelated cleanup of every existing large file`；全库 `PR 模板` 0 · `UI 截图` 0 · `思考路径` 0）
- **★六个模板段都要有**：思考路径 / 改了什么 / 为何重要 / 收益 / 验证 / 风险；**缺一段就要求补**，不接受"描述里提了两句"。
- **★验证声明看"失败是否还在"**：成功重试之后，**实质性失败仍须在记录里交代**（失败的要求、相关日志、重试前改了什么）——见 r1316C-2。
- **★本仓不要求 UI 截图**：视觉状态由**组件测试 + PR 描述里的状态枚举 + 既有设计 token** 表达；**仓库规则优先于组织层的旧指令**（"视觉改动必须配截图"）。→ 判据：截图是证据的替代品，不是证据本身。
- **★单文件从 <1000 行涨到 >1000 行要具体理由**：没解释的越线判缺陷，并建议**内聚抽取**；但**不要求顺手清理既有的大文件**（那是无关改动，会把评审拖散）。
- **分工**：r1316A-2 管模块边界判据；本条管**PR 评审的交付面纪律**。→ **提升层**：工作流（评审清单四问）／可复用 Skill（"这段缺失是不是在替证据"一问）。触发词：thinking path、material failures retained、no screenshots、repo rule priority、1000-line crossing、cohesive extraction。

## r1317C-2 · 搬代码要带走的六样东西：事务、顺序、幂等、状态寿命、回调时序、副作用单一 owner（来源：GitHub `paperclipai/paperclip`·`rules/chat-channel-platform-boundaries.mdc`，SHA `3fa3e6a2a66ab52e2c9e79981e0815366eca671e`，2026-12-14 r1317C 经 GitHub 工具实拉全文；逐串命中 `When extracting code, preserve transaction ownership, queue ordering, idempotency, runtime state lifetime, and callback timing` / `Moving code must not create duplicate state or a second owner for a side effect` / `Shared code owns common company isolation, authorization, task lifecycle, ordering, and persistence invariants` / `Provider details must not bypass those invariants` / `Small registration tables and dispatch branches are valid` / `do not request an abstract provider framework solely to remove a small dispatch branch` / `an unrelated fix does not require moving the whole subsystem`；全库 `搬代码` 0 · `queue ordering` 0 · `callback timing` 0 · `registration table` 0）

- **★重构搬代码是"搬家"不是"重写"**：抽取时必须保持**事务所有权、队列顺序、幂等语义、运行时状态寿命、回调时序**五项；搬完这些变了，行为就变了。→ 判据：**"只是移动文件"却改了时序或幂等 = 隐性功能改动**。
- **★搬动不得制造第二份状态或第二个副作用 owner**：状态与副作用只能有一个归属；搬家复制出一份，就是两个 owner 各自演化。→ 判据：**新旧两处都能触发同一副作用 = 迟早双发**。
- **★共享层拥有不变量，平台层不得绕过**：共享代码拥有隔离、授权、任务生命周期、顺序、持久化不变量；平台实现只做协议与格式，**不许绕过这些不变量**（例如自建一套鉴权）。
- **★两类合法例外，别为小分派建大框架**：按 provider 名选实现的小注册表与分支是合法的；**不为去掉一个小分支去建抽象 provider 框架**，也不让平台 A 引平台 B 的实现来复用 helper。
- **★迁移可以增量**：规则只作用于新增或实质改动的行为；**无关修复不要求顺手搬整个子系统**。
- **分工**：r1316A-2 管不变量所有权与跨 owner 改动的四件解释；本条管**代码搬家的保持清单与合法例外**，重叠约 45%，独有增量约 55%。→ **提升层**：工作流（重构评审六问）／可复用 Skill（搬家清单）／模型（区分"移动"与"改行为"）。触发词：extraction preserves invariants、transaction ownership、queue ordering、idempotency、state lifetime、callback timing、no second owner、registration table valid。

## r1318C-1 · 规则本身要可执行：五问齐全、描述一句话说行为、正文唯一源、作用域与评审器同步（来源：GitHub `paperclipai/paperclip`·`rules/README.md`，SHA `cef4620536253f5cb7bb5ce2bde0b8fb83106c6a`；`deepseek-ai/deepseek-harness`·`docs/defensive-patterns/README.md`，SHA `ca2a12bc856afd9171fbce8701b0cb2d7bba9209`，2026-12-14 r1318C 经 GitHub 工具实拉全文；逐串命中 `Every rule states what must hold, the condition a reviewer judges it by, its boundary and who approves an exception, and a correct and a wrong example` / `Write each description as one sentence that states the required behavior, because it is what an agent reads first` / `State the scope, required behavior, examples, exceptions, and review criteria` / `Keep the rule's frontmatter and the Greptile scope synchronized` / `Keep detailed policy in the rule file instead of copying it into tool settings` / `the rule body remains here as the single source of truth` / `Verify that the scope covers representative files and excludes unrelated directories`；全库 `规则正文` 0 · `一句话写` 1 处属“一句话写得出条件”判据、语境异）

- **★规则先答五问，答不全就不算规则**：①必须成立什么 ②审查按什么条件判 ③边界在哪 ④谁有权批准例外 ⑤一个正例一个反例。→ 判据：**只有“要小心/要规范”没有可判条件 = 口号不是规则**。
- **★`description` 是一句话的“要求行为”**：它是 Agent 与评审者先读到的那句，读完就知道该不该打开正文；写成“关于 X 的说明”这类名词短语等于没写。→ 判据：**描述里看不到动词与对象 = 读者只能靠猜**。
- **★作用域要写成文件模式并显式列兄弟入口**：按目录/文件 glob 圈定，`**` 表全部后代；仓库级规则才用“全局生效且省 globs”。→ 判据：**作用域圈太宽 = 无关目录被误审；太窄 = 代表文件漏审**。
- **★正文是唯一源，工具配置只同步作用域**：评审器清单里再抄一份策略，两处必然漂移；清单只重复 globs（映射成 scope 数组），策略细节留在规则文件里。→ 判据：**同一规则两处措辞不同 = 以哪份为准说不清**。
- **★新增规则=同时改受审面**：规则文件与其清单条目同一次提交，改完核对“覆盖代表文件、排除无关目录”；只写文件不登记，托管评审器根本看不到。→ 判据：**本地有规则、评审时没生效 = 等于没有**。
- **分工**：r1317C-2 管搬代码保持六样（改面=审面在代码层）；本条管**规则文本本身的可执行性与登记同步**，重叠约 25%。→ **提升层**：工作流（写规则按五问模板、新增即登记）／工具（glob→scope 同步点）／可复用 Skill（三问：判据是什么、谁批例外、评审器看得到吗）。触发词：rule anatomy、what must hold、who approves exception、one-sentence description、globs scope sync、single source of truth、review criteria。

## r1411C-3 · 审查技能用"自己踩过的 bug"回测，再把漏检项写回审查规则（来源：GitHub `shanraisshan/claude-code-best-practice` `best-practice/claude-skills.md`，SHA `e037661478833ed2d90d98024af9e819ac154b9e`，2026-12-17 r1411C 经 GitHub MCP 实拉；命中 `Test /code-review on your repository's past bugs and tune REVIEW.md from the results`）
- **★做法**：把仓库**历史上真实出过的 bug**逐个当输入喂给审查技能，看它能不能在改动里认出来；**认不出的**才是规则缺口，据此改**审查规则文件**，再回测一轮。
- **为什么用历史 bug 当标尺**：风格偏好类规则永远"看起来都对"，无法证伪；**真踩过的坑是可判定的**——要么抓到，要么没抓到。
- **判据**：**审查规则的收益用"能不能抓住我们真踩过的坑"计量**；一条规则若从未在任何历史 bug 上起过作用，它更可能只是噪音，应当删而不是留。
- **提升层**：可复用 Skill（评审规则回归集）/ 工作流（回测→改规则→再回测）。触发词：用历史 bug 回测、审查规则回归集、REVIEW.md、漏检项、规则收益可证伪。

## r1419A-1 · 双轴评审（Standards × Spec）分离与"不跨轴选冠军"（来源：GitHub `mattpocock/skills` `skills/engineering/code-review/SKILL.md`，SHA `fff8fcd6ef95b61c3d7deaa2b6d65b5be1a71ef5`，2026-12-18 r1419A 经 GitHub MCP 实拉；逐串命中 `Two-axis review of the changes since a fixed point` / `Don't pick a single winner across axes` / `The repo overrides` / `A bad ref or empty diff should fail here, not inside two parallel sub-agents`）

- **★两轴刻意分离**：规范过/规格挂、规格过/规范挂是两种独立的失败；合成一份评分会让强轴替弱轴背书。
- **★聚合纪律**：两个全新上下文的子代理并行跑；报告并列两节，不合并、不重排、不跨轴选"全场最严重"；结尾只给每轴条数与每轴内最严重项。
- **★基线两条约束**：仓库文档规范压过 Fowler 坏味道基线；基线永远是判断项，不是硬违规；工具已强制的跳过。
- **★锚点先验**：固定点先 rev-parse、diff 非空（含未跟踪），坏 ref/空 diff 在主上下文就失败。
- **★Spec 来源四级**：提交里的 issue 引用 → 用户给的路径 → docs/specs/.scratch 匹配文件 → 问；没有就跳过并注明 no spec available，不编。
- **判重**：`two axes` 全库 0 命中；与 r1087C（审什么/优先级/推定阻断）分工明确，本条只管分轴与聚合。
- **提升层**：工作流 / 可复用 Skill。触发词：two axes、不 rerank、跨轴冠军、smell baseline、bad ref fail early。

## r1465B-3 · 按轨迹排序grep命中：已读降权可省六成成本（来源：arXiv 2612.13150）

（来源：arXiv 2612.13150《Agentic-Grep: Grep-Centric Context Management with Feedback-Trained Reranking for Software Issue Localization》，2026-12-08；2026-12-20 r1465B 实拉 abs；逐串判重 `2612.13150` 0 · `grep-centric` 0）

- **★问题**：直接 grep 当前工作树的好处是**搜索跟着编辑走、不用维护索引**；坏处是**结果无排序**，会把大量无关上下文塞进窗口，并反复返回"上一轮已经看过"的代码。
- **★做法**：用**当前轨迹**给 grep 命中排序——按"这一步有没有用"排，而不是按查询-代码相关性排；排序器用**后续的查看/编辑/测试/补丁反馈**训练；已展示过的代码要降权。
- **★数字**：LocBench 上估算成本降到**纯 grep 的 40.3%**、模型调用 **−42.2%**，NDCG 最高；SWE-bench Verified 上解决数最多且 **token 少 10%**。
- **用法**：手工版等价物——审查/定位时先按"这处代码本轮是否已看过、是否在改动路径上"筛一遍再读；同一文件同一函数不重复整段读，只读 diff 邻域。
- **边界**：排序器需训练；无训练条件时退化为"轨迹规则排序"（本轮已读降权、改动邻域加权），收益小于论文数字。

**提升层：工作流（检索排序）+ 工具（上下文管理）**｜触发词：grep 排序、已读降权、轨迹上下文、代码定位省 token

## r1467C-2 · 完成判定要换厂商，且真正的弱项是停不下来：三分之二轮次发生在实现已接受之后（来源：arXiv 2610.08900《Humanize》，2026-12-20 实拉 abs 摘要）
- **★写的人不是合格的"完成判定者"，判定要换厂商、换角色**：Humanize 的结论直白——**写代码的 agent 判断"做完了没有"很弱**，所以让另一个厂商的 reviewer agent 决定完成，builder 与 reviewer 交替采样，缺陷要两个模型都漏才存活；路由与 72 道机械门由**确定性 hooks 执行，不交给模型**。
- **★真正的弱项是"停"，不是"审"**：118 份真实循环复盘里，独立评审能抓到 builder 的无依据声明，但**分阶段统计下有三分之二的轮次发生在实现已被接受之后**。→ 判据：**验收之后必须硬停**——用机械条件（测试全绿 + 变更清单闭合 + 无新增未验证声明）关掉循环，而不是等模型"觉得可以了"。
- **增量与已有条目的分工**：既有条目已收"确定性 hooks 做路由 + 72 机械门"，本条补的是**停止条件的量化证据**（2/3 轮次溢出）与"跨厂商 reviewer 决定完成"的角色分工；观察性证据，非受控对比。
- **落地口径**：评审者与被评审者不同源（不同模型/不同人/不同工具链）；完成判定写成可机检清单；实现被接受后只允许"修复已列缺陷"，不允许再开新轮。
- **提升层**：工作流（评审-停止分工）/ 可复用 Skill（完成判定清单）。触发词：完成判定、跨厂商评审、机械门路由、停止弱项、接受后硬停、缺陷双漏才存活。

## r1469B-1 · 评审先取意图再读 diff，结论落到行级

- **★审代码先要"意图"，再要"代码"：文本上下文（issue/PR 描述）比多给代码上下文更能提升评审质量**：ContextCRBench 从 153.7K 条 issue/PR 抽取、做 issue↔PR 配对 + 抽整函数/整类上下文、再经规则与 LLM 双重清洗，得 67,910 条富上下文样本；在 8 个前沿模型上评测三种场景（hunk 级质量评估 / 行级缺陷定位 / 行级评论生成），结论是 **textual context 的增益大于 code context**。→ 判据：接到"审这段改动"时，先要变更的理由（提交说明、issue、需求句），再读 diff；只给 diff 的评审会掉进"就代码论代码"。
- **★粒度决定能不能用：文件级/提交级评审抓不到行级缺陷**：该基准把评测拆成 hunk 级与**行级**，正是针对"现有基准只看文件或提交粒度、忽略精确到行的推理"。→ 判据：输出必须落到"哪一行、什么问题、为什么"，不接受"这个文件整体质量一般"。
- **★工业侧数字**：在字节跳动部署，驱动自进化评审系统后性能提升 **61.98%**；同时 8 个模型都"远未达到人类评审水平"——别把模型评审当终审。→ 判据：把模型评审当**第一道过滤**，人只看它标出的行级问题与自身不确定处。
- **判重**：`ContextCRBench` 0 · `2511.07017` 0 · `67,910` 0 · `61.98` 0。**提升层**：工作流（评审前先取意图、评审落到行级）。**触发词**：行级评审、意图先行、hunk 级、ContextCRBench、模型评审不是终审。

## r1500A-3 · 代码评审按运行流走而不是按 diff 顺序：一次一步、先路由再改、进度放可丢弃 TODO（来源：GitHub `xpepper/pr-review-agent-skill` `README.md`，SHA `e676c5e610cccbb64af9da56630e3425431b1fa4`，2026-12-21 r1500A 经 GitHub MCP 实拉；逐串命中 `It follows the runtime flow instead of diff order` / `presents one evidence-led step at a time` / `waits for the author to route every finding before changing code` / `Decisions and progress are kept in a disposable, resumable review TODO` / `re-triggers Copilot until all critical issues are resolved or 3 cycles are complete` / `an external shell loop that spawns a fresh agent session for each PR comment`）
- **★评审顺序按运行流，不按 diff 顺序**：diff 是字母序的巧合，运行流才是缺陷的因果链；顺着「请求进来→鉴权→取数→写回」走，才能看出跨文件的状态错配。
- **★一次只呈现一步，且先让作者路由再动代码**：每条发现先归位（改/不改/另开单），全部分流完才允许改代码；边看边改会把评审变成边写边猜。
- **★进度写进可丢弃、可恢复的评审 TODO**：会话丢了不丢进度，评审结论本身不依赖这份 TODO，随时可弃。
- **★长循环用「每单元一个全新会话」而不是一个长会话**：Ralph 模式每个评论开新会话、只修一条就停；Copilot 回路给硬上限 3 轮，超了升级给人，不让循环自转。
- **判重**：库内无「评审按运行流 / 先路由再改 / 每评论一会话」条目；与既有「评审门禁」「检查预算」重叠约 30%，独有增量 >60%。**提升层**：工作流 / 可复用 Skill。
- 触发词：运行流评审、一次一步、先路由再改、disposable TODO、每评论一会话、3 轮上限。

## r1523B-1 · 工具输出要自带"可定位"的形状：给 file:line、以 PASSED/FAILED 开头、拒绝歧义匹配并提示补上下文（来源：同上，WaytoAGI 转载《203 页小书讲透 Agent Harness》`https://www.waytoagi.com/kb/ai-agents/little-book-agent-engineering`，2026-12-22 r1523B 实拉；逐串命中 `搜索返回 file:line: text，命中结果可以直接打开` / `测试输出以 PASSED 或 FAILED 开头，减少被长日志掩盖的风险` / `编辑工具要求旧字符串只出现 1 次，否则拒绝修改，并提示增加定位上下文` / `"找到 3 处匹配，请提供更多上下文"是一条有用的观察。静默修改第 1 处匹配，则可能让错误以成功状态继续传播` / `通用 Shell 很灵活，但权限系统面对的是一段自由文本命令。专用的 restart_service(name) 或 edit_file(path, old, new)，更容易做参数验证、范围限制和审计`）

- **★输出形状 = 可靠性**：同样的信息换个排布，模型就少走几步。检索结果带 `file:line` 才可直接跳转核对；测试输出把结论压到首行（`PASSED`/`FAILED` 开头）才不会让成千行日志把结论淹掉。
- **★歧义匹配必须拒绝，不能"挑第一个"**：编辑工具要求待替换串在文件里只出现 1 次，否则**拒绝执行并回一句"找到 3 处匹配，请提供更多上下文"**。→ 判据：静默改第一处 = 让一个错误以成功状态继续往下传，代价比失败高一个量级。
- **★宁可要专用窄工具，不要万能 shell**：权限系统面对自由文本命令只能整体放行或整体拒绝；`edit_file(path, old, new)`、`restart_service(name)` 这类窄接口能做参数校验、范围限制和审计。→ 判据：需要"按参数判断能不能做"的能力时，shell 给不了。
- **★工具越多越要分清"接入"与"暴露"**：MCP 解决发现与调用协议，不自动给授权；Skills 按需加载，不需要全文常驻。→ 判据：系统里注册了 30 个工具 ≠ 这一轮该给模型看 30 个。
- **提升层**：工具（接口形状与护栏）／工作流（检索-编辑-验证闭环）。触发词：file:line、PASSED 首行、唯一匹配、歧义拒绝、补上下文、窄工具、tool surface vs tool registry。

## r1523B-2 · 工具输出要自带"可定位"的形状：给 file:line、以 PASSED/FAILED 开头、拒绝歧义匹配并提示补上下文（来源：同上，WaytoAGI 转载《203 页小书讲透 Agent Harness》`https://www.waytoagi.com/kb/ai-agents/little-book-agent-engineering`，2026-12-22 r1523B 实拉；逐串命中 `搜索返回 file:line: text，命中结果可以直接打开` / `测试输出以 PASSED 或 FAILED 开头，减少被长日志掩盖的风险` / `编辑工具要求旧字符串只出现 1 次，否则拒绝修改，并提示增加定位上下文` / `"找到 3 处匹配，请提供更多上下文"是一条有用的观察。静默修改第 1 处匹配，则可能让错误以成功状态继续传播` / `通用 Shell 很灵活，但权限系统面对的是一段自由文本命令。专用的 restart_service(name) 或 edit_file(path, old, new)，更容易做参数验证、范围限制和审计`）

- **★输出形状 = 可靠性**：同样的信息换个排布，模型就少走几步。检索结果带 `file:line` 才可直接跳转核对；测试输出把结论压到首行（`PASSED`/`FAILED` 开头）才不会让成千行日志把结论淹掉。
- **★歧义匹配必须拒绝，不能"挑第一个"**：编辑工具要求待替换串在文件里只出现 1 次，否则**拒绝执行并回一句"找到 3 处匹配，请提供更多上下文"**。→ 判据：静默改第一处 = 让一个错误以成功状态继续往下传，代价比失败高一个量级。
- **★宁可要专用窄工具，不要万能 shell**：权限系统面对自由文本命令只能整体放行或整体拒绝；`edit_file(path, old, new)`、`restart_service(name)` 这类窄接口能做参数校验、范围限制和审计。→ 判据：需要"按参数判断能不能做"的能力时，shell 给不了。
- **★工具越多越要分清"接入"与"暴露"**：MCP 解决发现与调用协议，不自动给授权；Skills 按需加载，不需要全文常驻。→ 判据：系统里注册了 30 个工具 ≠ 这一轮该给模型看 30 个。
- **提升层**：工具（接口形状与护栏）／工作流（检索-编辑-验证闭环）。触发词：file:line、PASSED 首行、唯一匹配、歧义拒绝、补上下文、窄工具、tool surface vs tool registry。

## r1534C-1 · 审查不能全靠语言驱动：选文件、打包、规则匹配这些"不许出错"的步骤交给工程逻辑，模型只做判断与取上下文 · 来源：GitHub `alibaba/open-code-review`·`README.md`（SHA `e7ddddc058a250a41e247c257f287ebb55f92071`，Apache-2.0，2026-12-22 r1534C 经 GitHub MCP 实拉；逐串命中 `Incomplete coverage` / `agents tend to "cut corners," selectively reviewing only some files and missing others` / `Position drift` / `Reported issues frequently don't match the actual code location, with line numbers or file references drifting off target` / `a purely language-driven architecture lacks hard constraints on the review process` / `Deterministic Engineering × Agent Hybrid` / `Each bundle runs as a sub-agent with isolated context` / `External positioning and reflection modules` / `template-engine-based rule matching is more stable and predictable` / `a purpose-built toolset that is more stable and predictable for code review than a generic agent toolkit`）

- **★纯语言驱动的审查有三个结构性病，而且都不是"提示词没写好"**：① **漏文件**——大 changeset 上 agent 会"抄近道"，挑一部分文件审完就交差；② **位置漂移**——报告的行号/文件名对不上真实位置；③ **质量抖动**——同一套自然语言 skill，提示稍改分数就起伏。根因是流程没有硬约束，不是模型不聪明。判据：审查结果出现"没提某文件"或"点开行号不对"，先查流程有没有工程侧兜底，别急着改提示词。
- **★把"不许出错"的步骤从模型手里拿走**：四件事必须由工程逻辑保证——**精确选文件**（哪些该审、哪些过滤，一个不许漏）、**文件打包**（相关文件合成一个审查单元，如 `message_en.properties` 与 `message_zh.properties` 必须同组）、**规则匹配**（按文件特征用模板引擎匹配规则，比用自然语言劝模型"注意安全规则"稳定得多）、**独立定位与反思模块**（位置与内容分别由专门模块校正）。模型只保留它真正擅长的：动态决策 + 动态取上下文。
- **★打包成"单元 + 隔离子上下文"是大仓稳定的关键**：每个 bundle 跑一个独立子代理，上下文互不污染，天然可并发——所以越来越大的 changeset 不会把质量拖崩。判据：一次审几十个文件时，先问"有没有分组、每组上下文是否隔离"，没有就先分组再谈质量。
- **★工具集要从真实调用轨迹里蒸馏，不要直接搬通用工具箱**：作者按生产数据统计调用频率分布、每个工具的重复率、新增工具对整条调用链的影响，裁出专用工具集——比通用 agent 工具箱更稳、更可预测。判据：给审查 agent 配工具时问"这套工具是按任务裁过的，还是把平台默认工具箱整个塞进来的"。
- **★评测要五个数一起看**：F1（综合）、Precision（报出来的有多少是真缺陷，决定作者分诊成本）、Recall（真缺陷抓到多少）、Avg Time（CI 时延）、Avg Token（API 成本）。只看 F1 会把"报一堆真问题但慢到没法进 CI"和"快但漏一半"判成同一档。
- **★diff 不是唯一入口**：除了审改动（工作区/单 commit/分支区间），还要能**全文件扫描**（`scan`）来审计陌生代码库或没有有意义 diff 的目录；中断的区间/提交审查要能按 session 续跑。
- **判重**：既有 §r1500A-3 管"按运行流审、先路由再改"，§r1523B-2 管"工具输出要可定位"；本条管**审查流程里哪些步骤必须由工程逻辑兜底、以及为什么纯语言驱动会漏文件与漂位置**，重叠约 25%，独有增量在"三病定性 / 四件硬约束 / bundle 隔离子上下文 / 工具集按轨迹蒸馏 / 五指标同看"。
- **提升层**：工具（选文件与打包的硬约束、规则模板匹配）／工作流（大 changeset 的分组隔离审查）／可复用 Skill（审查流程的工程/模型分工表）。触发词：cut corners、position drift、deterministic engineering × agent、file bundling、isolated sub-agent、positioning and reflection、F1/Precision/Recall/Avg Time/Avg Token、ocr scan。

## r1537B-2 · 自动评审要跑在"有权限的一端"，被评审的一端拿不到凭据也拿不到宿主工具（来源：docs.openclaw.ai `tools/autoreview.md`（2,672 B，2026-12-22 r1537B 实拉）；逐串命中 `The review runs on the Gateway, so provider credentials never enter the sandbox` / `The reviewer has no host tools and no access to your workspace` / `Mount the skill read-only. SSH sandboxes do not support this` / `Have no write access to the original skill, directly or through a symlink` / `A skill named autoreview inside the repository does not count` / `If the tool is unavailable, check these points. Do not give the agent host shell access instead` / `you must be allowed to use an explicit model; otherwise the call fails` / `A failed review is not retried with another model` / `Findings are a normal result; a failed or incomplete review is an error`；全库 `autoreview` 0 · `凭据不进沙箱` 0）

- **评审是"隔离服务"不是"agent 自己检讨"**：评审跑在网关侧，provider 凭据根本不进沙箱；评审者没有宿主工具、也看不到工作区。→ 判据：让被改动的执行体自己证明自己没错，是最弱的评审；要么换执行面，要么至少换权限面。
- **只读挂载是硬条件**：技能必须以只读方式挂进沙箱，且对原技能（含符号链接）无写权限；SSH 沙箱不支持该挂载方式。仓库里放一个同名 `autoreview` 技能不算数——**可被评审对象改写的评审器等于没有评审**。
- **缺能力时不许降级成"给宿主 shell"**：文档明确要求先查挂载/权限/POSIX 与 `/usr/bin/python3`，而不是"实在不行给它宿主 shell 权限"。这条是评审链的安全底线。
- **模型与超时要显式**：显式 `model` 必须被授权，否则直接失败；**失败的评审不会换模型重试**（避免"换个模型审到通过"）；`timeoutSeconds` 同时限单趟与整次调用，从 `/btw` 发起的评审固定 10 分钟上限；停止即取消。
- **结论只有两种形态**：找到问题是**正常结果**；评审失败/未完成才是错误。别把"发现问题"记成失败、把"没发现问题"记成通过——报告 8 MiB 上限，超了要拆。

## r1559B-1 · 评审里"必须不出错"的环节要沉成确定性工程，模型只做动态决策（来源：GitHub `alibaba/open-code-review` README（SHA 522abc9aa30591ede1d286435c8bd7fd5d3b0d74，2026-12-23 r1559B 经 GitHub MCP 实拉全文）；逐串命中 `The root cause: a purely language-driven architecture lacks hard constraints on the review process` / `For review steps that must not go wrong, engineering logic - not the language model - guarantees correctness` / `Precise file selection` / `External positioning and reflection modules` / `compared to purely language-driven rule guidance, template-engine-based rule matching is more stable and predictable`）
- **★先分类，再决定交给谁**：把评审动作分两堆——**必须不出错的**（选哪些文件、哪些文件算一个单元、这条规则命中哪些文件、评论挂哪一行）交给代码；**要看情况判断的**（读上下文、判断意图、组织评语）交给模型。
- **★纯语言驱动评审的三个典型病**：大改动集"偷工减料"只挑几个文件看（覆盖不全）、报出的问题**行号/文件漂移**、微调提示词质量就抖。
- **★规则匹配用模板引擎，不要用"自然语言叮嘱"**：按文件特征（路径/后缀/语言）机械匹配规则，比"请注意检查安全问题"稳定得多，也天然把噪声挡在外面。
- **★定位要独立成一道模块**：先把"这条评论该挂在哪一行"单独算出来，再决定说什么——两件事混在一次生成里，漂移几乎必然。
- **判重**：库内 r1300 区"评审顺序按运行流"讲**顺序**，本条讲**分工与硬约束**；`定位漂移`／`确定性工程`／`template-engine 规则匹配` 全库 0，重叠约 25%。
- → **提升层**：工作流（评审流水线的确定/非确定分工）／可复用 Skill（评审脚本骨架）。触发词：deterministic engineering、hard constraints、positioning module、rule template、coverage。

## r1559B-2 · 大改动集的覆盖靠"捆扎 + 一桶一子 agent"，不靠叮嘱模型别漏（来源：GitHub `alibaba/open-code-review` README（SHA 522abc9aa30591ede1d286435c8bd7fd5d3b0d74，2026-12-23 r1559B 经 GitHub MCP 实拉全文）；逐串命中 `Smart file bundling` / `Groups related files into a single review unit` / `message_en.properties and message_zh.properties are bundled together` / `Each bundle runs as a sub-agent with isolated context - a divide-and-conquer strategy that stays stable on very large changesets and naturally supports concurrent review` / `Incomplete coverage - On larger changesets, agents tend to "cut corners," selectively reviewing only some files and missing others`）
- **★"覆盖不全"是结构问题不是态度问题**：一个上下文里塞几百个文件，模型必然挑几个看。→ 正确做法是**先切成桶**，每桶一个子 agent 独立上下文。
- **★捆扎规则是"改一处必须一起看"的文件**：同族资源（`message_en` / `message_zh`）、实现与它的测试、schema 与迁移——捆在一起才看得出漏改。
- **★分桶天然带来并发**：桶之间无共享上下文，可并行；并发度由桶数决定，不由"喊几个 agent"决定。
- **★判据**：报告里每个文件都要能追到"哪个桶、谁看的、结论是什么"；有文件没归属就是切漏了。
- **判重**：`wb-subagent-delegation` 管委派协议与配额，`wb-context-compressor` 的"线索分桶"管对话记忆；本条讲**评审单元的切分与捆扎**，`file bundling`／`isolated context per bundle` 全库 0，重叠约 20%。
- → **提升层**：工作流（大改动集评审切分）／工具（捆扎脚本）。触发词：file bundling、review unit、isolated context、cut corners、coverage。

## r1570A-2 · 异步化三反模式：Promise 包装不解除阻塞、写后必须 await 再读再发布、重试不得改走旧同步路径（来源：docs.openclaw.ai `plugins/sdk-migration/sqlite-async`，2,386 词，2026-12-24 r1570A 一手实拉；逐串命中 `Do not wrap a synchronous database callback in a Promise. It still blocks.` / `Await a write before you read its result or publish an external effect` / `Never retry a failed awaited operation through a deprecated synchronous path` / `Call release() on each capture in finally, after effects and terminal cleanup` / `For conditional updates, check that a competing write produces a conflict instead of being lost`）
- **★包成 Promise ≠ 异步**：把同步阻塞调用塞进 `new Promise(...)`，事件循环照样被占住，await 它的调用方也照样卡。真异步只有两条路——**换成原生 async API，或把阻塞活搬进 worker**；"加个 await"只是换了个写法。
- **★写后必须先 await 再读结果、再对外发布**：顺序是 `await write → 读回 → 对外发布`；先发布后 await 会出现"对外已生效、库里没落"的窗口，重放时对不上账。
- **★重试不得换路径**：一个 await 操作失败后，**不能改走已废弃的同步接口重试**——两条路径对同一副作用的幂等假设不同，等于双写；旧路径只该用于过渡期读，不该用于补救。
- **★租约/捕获在 finally 释放，且顺序在"副作用＋终态清理"之后**：先释放再收尾，后续收尾会摸到已失效句柄；`release()` 必须成对出现。
- **★并发正确性要主动验**：条件写之后**制造一次竞争写，确认它产生冲突而不是被静默覆盖**——"没报错"不等于"没丢写"。
- **判重**：`Promise 包装` 0 命中 · `仍会阻塞` 1 处（凭证访问语境，非事件循环）· `写后读` 1 处（序列化语境）；与库内"异步/并发"类条款重叠约 20%。**提升层**：工具（异步迁移判据）／工作流（写—发布顺序）。
- 触发词：Promise wrapping still blocks、await write before publish、never retry via sync path、release in finally、competing write。

## r1613A-2 · 快路径必须自证与可退：命中校验、保守剪枝 exact 复核、结构异常即回退、能力协商降级（来源：同上 `yetone/alma` `docs/perf/baseline-639fe6a95.md` §4–§8 Negative Boundaries，SHA `29e47b7ead2f15c509d0d2c353d6909ba58ff219`，2026-12-25 r1613-A 经 GitHub MCP 实拉；逐串命中 `low - 1e-5` / `final 2 blocks unfrozen` / `rowid` 快路径 0）
- **★缓存命中先验证再删**：FTS5 rowid cache 的冷启动仍付一次 `WHERE message_id = ?` 扫描（并趁机清历史重复）；每次缓存删除前执行 `SELECT message_id FROM messages_fts WHERE rowid = ?` 校验，发现多进程陈旧就回退安全路径。→ 判据：**任何“缓存 ID 直接写/删”都必须带一行读回校验与回退分支**。
- **★浮点剪枝用保守下界 + 精确复核**：`MemorySleep` 先对 float32 单位向量点积用 `low - 1e-5` 的保守下界做 Cauchy-Schwarz 剪枝，存活对再用 float64 `cosineSimilarity` 精确复算；报告称与 naive O(N²) 逐位一致、0 假阴性（2,000×384 维 Node 1,269.85 ms→247.98 ms，Go 505.19 ms→19.11 ms）。→ 判据：**剪枝可以省比较，不能省最终判定；边界必须留误差余量并抽 exact 对照**。
- **★增量解析遇结构风险立即整段回退**：`MarkdownSplitter.splitStreaming` 在 `raw` 含 `\r`、脚注 `[^` 或链接定义 `]:` 时立即回退全量 `split()`；且**始终不冻结最后 2 个 block**（缩进列表续行与未闭合代码围栏仍可能变）。→ 判据：**流式增量器的回退条件写成显式集合，尾部稳定窗口写成常量，不靠“大概稳定了”**。
- **★新协议先协商，旧端保留原路径**：Relay `InnerFrame` 用握手 `"bin": 1` 协商二进制；老客户端不回复则继续 JSON+Base64URL，解码端同时接受 binary（`0x00`）与 JSON（`{`）。→ 判据：**性能优化只要改线上格式，就必须有 capability flag + 双读 + 回退开关**（如 `ALMA_NO_RELAY_WS_COMPRESS=1`、`ALMA_NO_TURN_CONTEXT_PRUNE=1`、`ALMA_NO_BG_FTS_INDEX=1`）。
- **★审优化 PR 的四问**：① 快路径命中的前提是什么、怎么校验？② 剪枝/缓存/增量有没有 exact 对照与误差余量？③ 哪类输入立即走慢路径？④ 回滚开关与旧端兼容在哪？缺一项按“推定阻断”。
- **判重**：`low - 1e-5` / `final 2 blocks unfrozen` / `SELECT message_id FROM messages_fts WHERE rowid` 全库 0；与 `r1255C-2`（改写失败回退原件）重叠约 30%，增量是**缓存写前读回、浮点保守剪枝、流式尾部冻结窗口、协议协商双读**四类可审机制。**提升层**：工作流（优化评审四问）／可复用 Skill（快路径自证清单）／工具（回退开关）。触发词：fast path verification、conservative pruning、exact recheck、two frozen tail blocks、capability negotiation、rollback knob。

## r1618A-1 · 单事件循环 PR 审查：先切工作量，再谈 offload；线程取消语义与 GIL 是隐藏阻断项（来源：GitHub `omnigent-ai/omnigent` `docs/EVENT_LOOP_BEST_PRACTICES.md`，SHA `020816017b1186b1d0ecdded93cf8dd940188090`，9,266 B，2026-12-26 r1618-A 经 GitHub MCP 实拉；逐串命中 `to_thread_joined` / `to_thread` / `EVENT_LOOP_BEST_PRACTICES` 全库 0）

- **审查边界**：服务端一个 asyncio loop 同时服务 HTTP、WebSocket、SSE、runner 与 host 连接；while 代码占着 loop，其他用户的请求、stream delta、heartbeat 和健康检查全部等待。检查范围包括 `async def` 及其同步调用链（store、registry、router、policy engine、spec loader、middleware、`asyncio.create_task` 回调）；只有进入 `asyncio.to_thread`、`to_thread_joined`、`loop.run_in_executor`、subprocess 或真正 async driver 才算离 loop。
- **★规则 1 同步 I/O**：`async def` 或其同步链里不得出现 DB/SQLAlchemy、同步 HTTP（`httpx.Client`/`requests`/`urllib`）、gRPC stub、文件/文件系统（`open`/`Path.read_text`/`os.walk`/`glob`/`os.stat`/会搜文件系统的 import）、`subprocess.run`、`time.sleep`、`threading.Lock`/`Future.result()`。很多小调用会释放 GIL 但仍阻塞：GIL 竞争下每次可到解释器 switch interval 约 5 ms，几百次就可能占住 loop 数秒——只要次数随输入增长或每请求都跑，就算阻断。
- **★规则 2 无界 CPU**：JSON/YAML parse/encode（包括 runner/tool 响应）、FastAPI `jsonable_encoder`、`model_validate`/`model_dump`/逐项 model build、压缩/哈希/正则/排序/diff，输入非“小而 bounded”就不能留 loop。修复优先：直接转发上游 bytes、只 encode 一次给所有 viewer、用 `model_dump_json` 而不是 `jsonable_encoder`；但 pydantic-core 编码仍随输入增长，量大仍须离 loop 或减少 payload。
- **★规则 3/关键反直觉：offload 不能救 C 级大解析**：`json.loads`、无 indent 的 `json.dumps`、`orjson` 在 worker thread 里仍全程持 GIL，loop 会完整 stall 解析耗时；只有纯 Python 遍历（会按 switch interval 让出 GIL）才从线程获益。故先 cut work：forward bytes、drop duplicate decode、request fewer fields、skip re-encode。无界集合（所有子 session、事件、终端、资源、树成员）即使离 loop，也会因持 GIL 使 loop 延迟随工作量增长；要分页/封顶/有索引查询/增量缓存/计数或存在性检查。
- **★规则 4 取消语义**：`asyncio.to_thread` 在 await 方取消（如客户端断开）后仍继续运行。无害场景：结果被丢弃的读、可独立完成的单次写。破坏不变量场景：①调用方持锁/串行点，取消时释放锁而 worker 仍在跑，下一请求与它重叠；②清理/重试/undo 路径认为工作尚未发生或已完成；③多次写必须按序落。遇到这些用 `to_thread_joined(work)`（在 `omnigent/inner/_subprocess_lifecycle.py`），即使 caller cancelled 也等它结束；`await_joined` 用于已在 loop 外或 async 的 awaitable（本身不 offload）。
- **★规则 5 与后台任务**：热路径（session create/get/list、events/streams、message post、MCP calls、runner/host connect、每次 poll/timer）不得在同一请求/WS 消息/event hop 里重复读同一行；把已加载对象传下去或请求级缓存；在锁下取新值不算重复但须写明原因。不要新增服务端周期任务/sweep/backfill/polling loop/timer（即使跑在 loop 外）；优先请求内联、有索引/LIMIT 的读、访问时惰性计算、复用已有机制；default-off flag 不是理由。
- **证据门槛**：必须沿调用链指到具体 async caller、同步链、阻塞调用和使其增长的输入；await 真 async API 不算 finding。修复证据：给出 bound 与其 loop 成本（bound 不能清同步 I/O，即使一行 DB 读也须离 loop）；端到端并发 `/health` 在依赖被拖慢时仍快速响应；或 SQL 语句归因到线程（只数条数不证明在哪个线程）。修复顺序：先 cut work（封顶读、缓存、forward bytes、一次编码、传对象），再在 bound 前提下 offload（写/持锁用 `to_thread_joined`，只读可丢用 `to_thread`）。绝不以 rate limit、throttle、拉长 poll、缩小分页或砍功能来掩盖 stall。
- **判重与提升层**：与 r1570A-2（Promise 包装不解除阻塞、写后 await、重试不换同步路径）互补：那条讲异步迁移基本纪律，本条讲单 loop 的 CPU/I/O/取消/无界集合审查与 GIL 边界，重叠约 25%。**提升层**：工具（event-loop 审查规则表）／工作流（PR 性能审查）／可复用 Skill（offload 判据）。触发词：EVENT_LOOP_BEST_PRACTICES、to_thread_joined、await_joined、jsonable_encoder、C-level parse holds GIL、lock released on cancellation、unbounded collection、duplicate reads、server background job、evidence first。

## r1221A-2 · 小 diff 的爆炸半径：先找“它之所以安全的那一个事实”，按五级证据阶梯证到“跑过真代码”（来源：GitHub `backnotprop/pstack`·`skills/blast-radius/SKILL.md`（SHA `1f5c95140597b8aa42fadf165e1aa0bca01639ff`），2026-12-10 r1221A 本轮实拉；逐串命中 `Listing the callers is not the job` / `Find the one fact it's safe because of` / `You said so. Worthless on its own` / `You ran it` / `You reproduced it in the running app` / `never make up a caller or an API`）
- **★列调用者不是爆炸半径，grep 看不到的才是**：真正要查的是库自身源码与钉住的版本/本地补丁、运行时机（microtask、卸载与 teardown）、API 返回的 JSON、DB 列、wire format、另一语言读同一批字节、feature flag、下游三跳。→ 判据：**符号搜索只能找到同名引用，找不到“格式/时序/契约”层面的断点**；只交调用者清单等于没做。
- **★先找“这个改动之所以安全的那一个事实”**：多数看着危险的改动只靠一个事实成立，例如“这次调用只丢弃已死的缓存项，别的什么都不做”。这个事实成立，大类风险一次清掉；时间花在这里，不要摊在长长的 maybe 清单上。→ 判据：**找不到承重事实，就还没有爆炸半径结论**。
- **★证据分五级，必须说停在哪一级**：① 你说安全（单独无价值）→ ② 指到真实 `file:line` 或库源码 → ③ 走一遍失败路径，证明到不了 → ④ 写脚本/测试调用真实代码，错了就大声失败 → ⑤ 在运行中的应用里复现。第 4 级通常只是一个导入同版本库、调用被担心函数的小脚本。→ 判据：**没跑过真代码的“安全”，只能标 unproven**；搜索不到也是答案，但不能编造调用者或 API。
- **★风险分行记账，确认与已排除分开**：每条风险写“怎么坏 + `file:line` + 发生概率 + 代价 + 怎么查”；已查且排除的单列，并说明为什么没事；最后给合并前最便宜的复现脚本。宽改动再用多模型 arena 同题互查。→ 判据：**确认风险与已排除风险混在一张表里，读者无法判断还剩多少未知**。
- **与既有审查条目的分工**：`wb-code-review` 的 r1218A-1 管读代码时的层数与状态负担，r1218C-1 管重复纠正升级为结构约束；本条补**diff 之外的跨边界断点、单一承重事实、五级证据与确认/排除分账**，重叠约 25%，独有增量 >75%。→ **提升层**：工作流（发布前爆炸半径核查）/ 可复用 Skill（承重事实与证据阶梯模板）。触发词：blast radius、what could this break、one fact it's safe because of、file:line、ran it、reproduced in the running app、unproven、cleared。

## r1249B-1 · 复核要有"基线"：按内容指纹增量、已登记缺陷不重复报也不阻断合并（来源：GitHub `cloudflare/security-audit-skill`·README 27,695 字符 2026-12-11 实拉；逐串命中 `baseline: the content id of each reviewed file and the findings` / `it does not report again a defect that the audit already listed in the files of the change, and it never blocks a merge on one` / `about 13% of the units and 16-20% of the tokens of a full audit` / `A finding that is still present keeps its id`）
- **★基线不是"上次报告"，是"文件内容指纹 + 发现清单"**：一次全量复核写出 `baseline.json`，里面是**每个已审文件的 content id**与发现项。下一轮判断"要不要重审"看内容指纹变没变，不看修改时间——时间会骗人（格式化、改注释都算变），指纹不会。
- **★差量复核对"已登记缺陷"有三条纪律**：① 不重复报——变更涉及的文件里若有基线已列的同一条缺陷，不再报一次；② **绝不因为它阻断合并**——老问题不该卡住新改动，否则团队会为了过门禁去删检查；③ 缺陷身份延续——仍然存在的发现**保留原 id**，便于跨轮追踪"这条修没修"。
- **★增量只读变更单元，成本可量化**：下次单元复核只读"文件自基线后变过的单元"，其余单元的结论直接结转；实测约 **13% 的单元、16–20% 的 token** 相当于一次全量。判据：增量复核要报"本轮实审单元数/总结元数"两个数，否则无法判断是不是真增量。
- **★作用域复核不等于增量复核**：`--scope` 只限定审哪些单元，但跨单元缺陷（本作用域文件与作用域外文件的组合）仍需全库的跨单元遍历；要"只看上次之后的变化"必须走基线，不能拿 scope 顶替。
- **★基线必须是私有的**：它列着尚未修复的缺陷，等于一份未公开的弱点清单；报告与基线只进私有目录，不进仓库、不进公开 CI 产物。
- 落地动作：任何"复核/复查/再检查"任务，先问"有没有上一轮基线"；没有就先做一次全量并落基线（文件 content id + 发现 id + 状态）；有基线就按指纹挑单元，报告头部写"实审 X/Y 单元、token 约为全量的 Z%"。
- 提升层：工作流（增量复核）/ 工具（content id 与 id 延续）/ 可复用 Skill（基线文件模板）。触发词：审计基线、content id、差量复核、已登记缺陷不阻断、finding id 延续、13% 单元。

## r1278A-2 · 告警靠指纹跨运行认人、靠 category 与既有扫描器并存：路径不是身份，替换不是集成（来源：GitHub `pbakaus/impeccable`·`README.md`，SHA `a7227e8cf1af591264f72b9827f60529bf8a17e2`，2026-12-12 r1278A 经 GitHub contents API 实拉；逐串命中 `The upload action fills partialFingerprints.primaryLocationLineHash; detect leaves it unset.` / `category keeps this upload beside CodeQL instead of replacing it.` / `GitHub code scanning keeps these alerts on the pull request, lets reviewers dismiss them, and fails only on findings that are new in that PR.` / `A clean scan still prints a log with an empty results array, which is what closes alerts that were fixed.`）
- **身份不由扫描器给**：指纹字段留空、由上传动作补 `primaryLocationLineHash`——同一缺陷换行、挪文件后仍算同一个告警；靠路径当身份会把重构读成新缺陷。
- **同类扫描器要并存不要替换**：用 `category` 把本次上传放在既有扫描器旁边，否则后上传的直接顶掉前一个，历史告警全被清空、等于假干净。
- **只对「新」告警失败**：老告警留在 PR 上供人 dismiss，不因历史债把每次合并永久打红；修复后传空 `results` 数组才是关闭告警的正确信号。
- **落地**：CI 里三查——①本次上传带独立 category；②失败条件只匹配新增告警；③修复提交必须产生空结果扫描（空数组 ≠ 没跑）。
- **提升层**：工具（告警生命周期）/ 工作流（CI 门禁）。
- **触发词**：告警指纹、primaryLocationLineHash、category 并存、只对新告警失败、空 results 关闭告警。

## r1314A-1 · Git 扫描安全与失败重跑纪律：ref×tree 扇出不算诊断，重跑只跑失败作业且改码必须验证新提交（来源：GitHub `stablyai/orca`·`docs/agents-md-refs/git-workflow.md`，SHA `a59e63c22ae6108ff7030cd9d16df76895ce51d2`，2026-12-14 r1314A 经 GitHub 工具实拉全文；逐串命中 `Never enumerate every ref and then run` / `git ls-tree -r` / `ref × tree fan-out can retain gigabytes` / `Prefer rg over the checked-out files` / `do not use an unqualified --all scan as a first diagnostic` / `measure the ref count first, explain the cost, and get confirmation` / `gh run view <run-id> --log-failed` / `gh run rerun <run-id> --failed` / `If fixing the failure changes code, push the fix and validate the new commit` / `incomplete selection evidence is advisory`；全库 `git ls-tree` 0 / `shard artifact` 0）
- **★先算扇出乘数再敲命令**：对每个 ref 跑一次 `git ls-tree -r` 或 `git show` 是 ref×tree 的乘法，输出在 `sort -u` 之前就能占住几个 GB；这不是"查得全"，是把诊断变成资源事故。
- **★搜索按对象分路**：查源码用 `rg` 扫已检出工作树；查历史/ref 必须指定具名 ref、显式 namespace 或路径、`--max-count`、有界输出；无修饰的 `--all` 不许当第一诊断。
- **★真需要无界扫描时先量规模再要授权**：数一遍 ref 数量、说明代价、拿到确认再跑，并把命令限制在当前仓库与工作树。
- **★失败重跑只跑失败作业**：`gh run view <run-id> --log-failed` 先看失败日志，`gh run rerun --failed` 只重跑失败项（依赖作业连带重跑）；成功作业保留，除非确有 runner 相关抖动要复查。
- **★改码后必须验证新提交**：重跑旧 run 测的仍是它原来那个 commit；既然改了代码就推新提交去验证，别拿旧 run 的绿当新代码的证据。
- **★局部重跑的取证不完整**：部分重跑可能缺分片产物与用例选择计划，执行会回落到全量清单；残缺的选择证据只能参考，不能据此开启选择性执行。
- **分工**：`wb-execute-discipline` 管命令执行前的作用域与不可逆边界；本条管**扫描规模与 CI 重跑的证据链**，重叠约 30%。→ **提升层**：工具（有界诊断命令）／工作流（CI 重跑纪律）／可复用 Skill（扇出乘数问句）。触发词：ref×tree、git ls-tree -r、rg over worktree、--max-count、--all 不是第一诊断、rerun --failed、validate the new commit、selection evidence advisory。

## r1419A-1 · 双轴评审：Standards 与 Spec 分两个并行子代理，两份报告并列不合并不跨轴选冠军（来源：GitHub `mattpocock/skills` `skills/engineering/code-review/SKILL.md`（SHA `fff8fcd6ef95b61c3d7deaa2b6d65b5be1a71ef5`），2026-12-18 r1419A 经 GitHub MCP 实拉；逐串命中 `Two-axis review of the changes since a fixed point` / `so they don't pollute each other's context` / 归一空白后命中 `Do not merge or rerank findings` / `Don't pick a single winner across axes: that's the reranking the separation exists to prevent` / `The repo overrides` / `Always a judgement call` / `A bad ref or empty diff should fail here, not inside two parallel sub-agents` / `no spec available`）
- **★两轴刻意分离，因为一轴会掩盖另一轴**：全程按规范写但做错了事 → **Standards 过、Spec 挂**；忠实地实现了 issue 但违了项目约定 → **Spec 过、Standards 挂**。两轴合成一份"综合评分"，等于允许强的那个轴替弱的那个轴背书。
- **★分派与聚合都有硬约束**：两轴各起一个**全新上下文**的子代理（互不污染），聚合时**只并列**（`## Standards` / `## Spec` 两节），**不合并、不重排、不跨轴选"全场最严重的一条"**；结尾只允许给"每轴条数 + 每轴内最严重的一条"。
- **★Standards 轴 = 仓库文档规范 + 一份兜底基线，且两条约束绑定**：`CODING_STANDARDS.md` / `CONTRIBUTING.md` 这类"仓库怎么写代码"的文件必须在源清单里；再加一份固定的坏味道基线（Fowler 12 味道：神秘命名 / 重复代码 / Feature Envy / Data Clumps / Primitive Obsession / Repeated Switches / Shotgun Surgery / Divergent Change / Speculative Generality / Message Chains / Middle Man / Refused Bequest）。约束一：**仓库规范永远压过基线**（仓库明说可以的味道，抑制）。约束二：**基线一律是判断项**（"可能有 Feature Envy"），永远不是硬违规；工具已强制的部分跳过。
- **★硬违规与判断项要在报告里分开标注**：文档化规范的违背可判硬，基线味道只能是判断——混在一起写，作者无法区分"必须改"和"我觉得"。
- **★锚点必须在主上下文先验，不能留给子代理**：固定点（commit / branch / tag / merge-base）先 `rev-parse` 解析、diff 非空（含未跟踪文件 `ls-files --others --exclude-standard`）；**坏 ref 或空 diff 必须在这里失败**，否则两个子代理各自失败、还要人去做三角定位。
- **★Spec 来源按四级找，找不到就问，问不到就明说没有**：提交信息里的 issue 引用 → 用户显式传的路径 → `docs/` `specs/` `.scratch/` 下与分支/特性匹配的 spec → 问用户；确实没有则 Spec 子代理**跳过**并在报告注明"no spec available"，**不编 spec**（编出来等于把评审变成对着幻觉打分）。
- **判据**：想合成一份"总分/总排名"时停手——先问"这个结论是哪个轴给的、另一个轴说什么"；两轴结论冲突不是要调和，而是要同时呈现。
- **与既有条分工**：`wb-code-review` r1087C 管"审什么、按什么优先级排序、什么算推定阻断"，本条管**分工与聚合纪律**；与 `wb-spec-driven` 重叠约 25%（那条管实现跟随 spec，本条管评审是否忠实 spec）。
- **提升层**：工作流（分轴评审与防掩盖）/ 可复用 Skill（评审模板）。触发词：two axes、Standards 与 Spec、不 rerank、不跨轴选冠军、Fowler 坏味道基线、repo overrides、judgement call、bad ref 先失败、no spec available。

## r1446C-3 · 注释审查按"会不会让人形成错误心智模型"分类：文件头注释不是唯一盲区，行内语义错配更隐蔽（来源：arXiv 2612.28332《A Semantic Taxonomy of Code-Comment Inconsistencies in Smart Contracts》，2026-12-17 提交，开放卡片分类 + 饱和校验 + 16 名从业者评估，2026-12-19 r1446C 实拉；逐串判重 `注释与代码` 0 · `2612.28332` 0）
- **★判"注释—代码不一致"的标准是误导而非措辞**：定义落在"注释是否让人对可执行代码形成错误心智模型"，四维 10 类 14 子类；同一句注释事实没错但让人预期错，也算不一致。
- **★文件头与行内分布不同**：现有检测工具基本只盯文件头注释，行内注释的语义错配是主要盲区。
- **判据**：审代码时反读——先按注释写出"我预期这行会做什么"，再读代码实际做什么，两者不一致即记一条；行内注释优先于文件头；审查报告分开写"事实错"与"预期错"。
- **提升层**：工作流（代码评审）/ 可复用 Skill（注释审查清单）。触发词：comment-code inconsistency、误导性注释、行内注释。

## r1450C-1 · 入口断言不是契约：审查要把"客户端能否自行校验"作为一等判据（来源：arXiv 2612.25520《Precheck: Promoting Assertions to Contracts in Java》，2026-12-15 提交，静态分析工具 + Maven 插件，2026-12-19 r1450C 实拉；逐串判重 `2612.25520` 0 · `断言前置` 1 处指完整性断言前置，非同轴）
- **★`assert` 写下的约束对调用方是隐形的**：它只在实现内部触发，客户端既看不到也无法自检，还常依赖私有结构；于是"方法要求什么"变成靠读源码猜的隐含知识。
- **★提升路径是可判定的三步**：找出方法入口处的断言 → 判断其表达式**对客户端是否可访问** → 可访问的就把前置条件写进方法头文档（作为契约），并进构建期检查；不可访问的留在内部，但要标注"无法对外校验"。
- **★判定标准不是"有没有断言"，而是"调用方能不能在调用前自检"**：能自检＝契约；只能内部断言＝实现细节；两者都没有＝未文档化的隐含约束，评审要单独列一类。
- **判据**：审函数/接口时逐条标三态（可对外校验／仅内部断言／缺失），并在报告里写清缺失项会让调用方踩什么坑；把入口校验写进文档或参数校验，而不是只留 assert。
- **提升层**：工作流（接口评审）/ 可复用 Skill（契约三态表）。触发词：入口断言、接口契约、可访问性、隐含前置条件。

## r1618A-1 · 单事件循环上的同步 I/O、无界 CPU 与可取消线程是 PR 阻断项：先切工作量，再谈 offload；C 级解析搬线程仍占 GIL（来源：omnigent-ai/omnigent `docs/EVENT_LOOP_BEST_PRACTICES.md` SHA `020816017b1186b1d0ecdded93cf8dd940188090`，2026-12-26 r1618-A 经 GitHub MCP 实拉；逐串命中 `to_thread_joined` / `to_thread` / `EVENT_LOOP_BEST_PRACTICES` 全库 0）
- **★先切工作量**：同步 DB/HTTP/文件/`subprocess.run`/`time.sleep`/锁等待都在同一 asyncio loop 上堵住所有请求、流增量、心跳与健康检查；CPU 只对“小而 bounded”的输入允许留在 loop。`json.loads`/`json.dumps`（无 indent）/`orjson` 放 worker 仍全程持 GIL，offload 不算修好，要少解析、直接转发字节、少要字段或跳过重编码。
- **★取消后线程还在跑**：`asyncio.to_thread` 不会随请求取消而停；写操作、持锁串行点、清理/重试/撤销依赖“未发生”或多次写有序时必须用 `to_thread_joined`；只读可丢弃的工作才可用 `to_thread`。无界集合遍历在 worker 里也抢 GIL，先分页/封顶/增量缓存。
- **★新后台定时器默认不做**：周期任务、sweep、backfill、轮询循环需维护者批准，default-off flag 不算理由；热路径不重复读同一行，传对象或请求级缓存。评审要有调用链证据和并发 `/health` 延迟测试（仅数 SQL 条数不能证明在线程外）。
- 提升层：工具（事件循环审查表）／工作流（PR 性能评审）／可复用 Skill（异步 offload 判据）。触发词：event loop、to_thread_joined、C-level parse holds GIL、unbounded collection、duplicate reads、periodic task。全文见 `references/knowledge-base.md` §r1618A-1。
