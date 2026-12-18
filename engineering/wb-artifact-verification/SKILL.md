---
name: wb-artifact-verification
description: >-
  对"生成出来的东西"做独立验证并给出明确的成功/失败判定。当用户要求"验证生成结果""验证这个脚本/代码能不能跑""验证是否成功""帮我确认结果对不对""check 一下生成物""验证执行结果"，
  或给出"先生成再验证再反馈"这类任务时使用。核心是三条互相独立的证据源（独立算法 oracle / 外部已知常数 / 随机差分模糊测试）+ 故障注入（变异测试）证明验证器本身有检出能力，禁止只跑一次"看起来没问题"就宣布成功。
  另含"证明检查真的跑到了"：非零退出不等于检出（import 报错/构建失败也非零），须打到达标记；被测方须侧盲；判不出结果时"不确定"是一等判定，不得默认通过、不得伪造因果。另含"验证通道禁止副作用"：验证命令不得借检查之名做发布/部署/推送/外发。
  触发词：验证、能不能跑、接受态绑定单报告、harness 塑形信念、belief-rollout 诊断、终端成功看不见分叉、BIWM、证据被 harness 压缩、attestationHash
  排除 checkedAt、同状态同哈希、审计四元组、启用新规则域须复审刷新、间隔截顶防计时器溢出、缺席折叠成空集合、校验两端同源自证恒真、压缩切点避开 tool 对、缺口标注禁止猜测、被调用方
  commit 调用方 session、flush vs commit、transaction already closed、expire_on_commit、extract_class_name、
  first Component subclass、run2 not found in First、data.type 优先于 vertex_type、fault-enforcing tests、
  测试通过不等于正确、counterfactual monitor、recoverable checkpoint、false-alarm 2.0-3.3%、cross-provider review、
  explicit failure states、truncation levels、read-only 假设要实测、并列时间戳分页、游标缺 tie-breaker、
  模型产出作观测记录、准入策略按假阳性上限、分隔符被硬编码、序列化往返不对称、夹具必须封闭、证据保留、压缩验收。全量触发词与适用场景见正文末节「触发词与适用场景（全量）」
version: 2.584.0
agent_created: true
module: VI
modules: VI
---
# 生成物验证（独立 oracle + 差分 + 变异测试）

三层检查清单
### A. 生成层（结构/契约）
- 存在性 + sha256 + 行数（可溯源）
- `ast.parse` 通过；`python -m py_compile` 真过编译
- 必需函数/接口齐备，**参数名与顺序**符合约定
- 反退化扫描：`TODO`/`FIXME`/`...`/空 `pass` 函数体/占位符
- 自包含性：只 import 标准库（`sys.stdlib_module_names`）
- CLI/接口契约：`--help` exit 0；非法子命令/非法入参 → 非 0 退出
- 以模块方式导入并直接调用 API（不止测 CLI）
### B. 执行层（取值正确性）
每个用例：exit code + 输出可解析 + **schema 键集合完全一致** + **值 == 至少一个 oracle** + **边界值**（0 / 1 / 空 / 负数 / 极值）+ **确定性**（同命令跑两次字节一致）。
- 差分模糊测试：随机输入 × 2 个以上独立 oracle，全量比对（记录 seed 保证可复现）
- 内部一致性：若产物输出"结果 + 过程/证据"（如编辑脚本、对齐、trace），必须**重放过程验证能推出结果**，且过程代价 == 结果值

### C. 检出能力层（变异测试）
- 至少 5 个变异体，覆盖不同失败族：**数值 off-by-one / 过滤条件弱化 / 语义静默归零 / 契约字段改名 / 边界判断翻转**
- **每个检查必须先证明自己跑到了**（到达标记，见「验证完整性三查」1）——变异体"失败"若没打标记，可能是它自己 import/构建挂了，不是被抓住
- **等价变异体必须先识别再排除**：若变异后语义与原实现完全等价（例：删掉 `sorted(key=(-count, first_pos))` 里的 tie-break —— Python dict 插入序本就等于首次出现序），它**必然逃逸**。这不是验证器失明，必须显式标注为"等价变异体，不计入检出率"，否则会误判验证失败、也会掩盖真正的盲点。
- 每个变异体**独立目录 + 原始文件名 + 随机目录名**（见坑 4 与"侧盲"），`caught = 打完到达标记后存在任一 FAIL`
- 报告里记录 `caught_by`，用于确认是"真实的取值检查"抓到它，而不是无关路径错误

<!-- 2026-09-29 r290 下沉：生成侧直连端点/完整性三查/验证通道禁副作用 3 节 → references/knowledge-base.md §早期批 -->
<!-- 2026-10-03 r396A 下沉：失败路径必须被真的跑过 全节（约 206 行）→ references/knowledge-base.md §早期批（失败路径/三界面同一内核/便利入口改值/退出码三分类/结果类别自陈不证明什么） -->
> 正文预算管理：「"verified" 必须携带可定位的证据指针且由校验器机械强制：空指针行直接拒（全文见」（全文已零删减下沉 references/knowledge-base.md §下沉·"verified" 必须携带可定位的证据指针且由校验器机械强制：空指针行直接拒（全文见）
> 正文预算管理：「"索引层无数值" 是可交付结论，不是抓取失败：Flowise/LangFlow 索引层零」（全文已零删减下沉 references/knowledge-base.md §下沉·"索引层无数值" 是可交付结论，不是抓取失败：Flowise/LangFlow 索引层零）
> 正文预算管理：「单轮评测会系统性低估：只看首轮会把「多轮后能做成」误判为「做不成」；攻击轨迹库是比又一份」（全文已零删减下沉 references/knowledge-base.md §下沉·单轮评测会系统性低估：只看首轮会把「多轮后能做成」误判为「做不成」；攻击轨迹库是比又一份）
## 验收权限面：声明集合 ≠ 生效集合（全文见 references/knowledge-base.md §下沉·wb-artifact-verification·验收权限面）
## 留痕的四态覆盖等级与「有留痕 ≠ 完整留痕」（全文见 references/knowledge-base.md §下沉·wb-artifact-verification·留痕四态）
## 空结果必须带“为什么空”：抓取失败不得计成零结果（r1205A-2）

来源：GitHub `ethanplusai/sellbird`·`docs/how-it-works.md`（SHA `402fb60841bd6503457377c044e51956a0bd490d`，2026-12-10 r1205A 实拉）；逐串命中 `A failure is an observation, not silence` / `"No team page found" is a finding` / `"Overpass is throttling" is a finding` / `Silent failures look exactly like clean results, which is how a broken run gets mistaken for an empty market`

- **空数组不是结论，是待解释的观测**：搜到 0 条时，至少要能说清“查了哪些源、每个源的成功/失败计数、失败原因码”。“没有团队页”是一个 finding，“上游限流”是另一个 finding；两者都不能写成“这个市场没有”。
- **最危险的误判是“坏 run 被当成空市场”**：静默失败与干净结果长得一模一样——都是 0 条、都没有异常。把抓取错误吞掉，等于用“零结果”给下游一个看似合法的结论。
- **验收要查分母，不只查结果**：报告必须同时给 `attempted / succeeded / failed / empty` 四个数；`failed > 0 && succeeded == 0` 时只能判“未完成”，不能判“没有”。
- → 判据：**看到 0 先问“是查过了没有，还是没查成”**；答案缺分母或错误计数的，按“不可判定”处理。
- **提升层**：工作流（空结果诊断）/ 工具（四计数验收）/ 可复用 Skill（零结果报告模板）。

## 源码合并不等于运行版本：验收要打正在跑的那个制品（r1205B-2）

来源：GitHub `BitterSecurity/Decepticon`·`README.md`（SHA `fa62db1fd2b3a7f7f29e9110c7ac50f7d4e18b76`，2026-12-10 r1205B 实拉）；逐串命中 `A source merge does not update installed images` / `See version history` / `upgrade behavior`

- **合并进主干的代码不会自动进入已安装镜像**：安装时的镜像固定了当时的构建；`git pull`/merge 只改源码树，正在跑的服务仍是旧字节。把它当“已修复”是典型的验错对象。
- **验收对象三选一，必须说清**：源码树、构建产物、正在运行的进程。声称“修好了”时，要给出后两者的证据（构建 ID / 镜像 digest / 运行中 `/version` 返回），不能只给 commit。
- **升级是显式动作**：重建镜像/重装包/重启服务是三步；只做其中一步会出现“新代码旧进程”或“旧镜像新配置”。版本历史与升级说明是独立于源码的第二个账本。
- → 判据：**先问“我验的是哪一层”，再拿该层的版本标识**；拿不到运行中版本时，只能报“源码已改，运行态未证”。
- **提升层**：工作流（部署验收分层）/ 工具（版本端点与镜像 digest）/ 可复用 Skill（运行态验收单）。

## Agentic 检索要同时收“答案 + 来源清单”，别只收一段结论（r1205C-2）

来源：GitHub `firecrawl/firecrawl`·`README.md`（SHA `fbf0dbe521fa0fb14fe36277224f146efd33f5b6`，2026-12-10 r1205C 实拉）；逐串命中 `Describe what you need, and our AI agent searches, navigates and retrieves it with no URLs required` / `"sources": ["https://www.notion.so/pricing"]` / `Pass a schema to get structured data back`

- **没有 URL 也能查，但必须回来源**：委托检索可以不给起始链接，由 agent 自己搜索、导航、取回；返回结构里同时有答案与 `sources`。只取答案不取来源，结论无法回溯。
- **要字段化就传 schema**：需要结构化结果时传 schema，拿 `data` 而不是一段自然语言；schema 给字段描述，减少字段错位。
- **验收看三件**：答案、来源 URL、来源是否真的支持该结论；来源缺失或与结论对不上，按未证实处理。
- → 判据：**委托检索的交付物不是一个答案，而是“答案 + 可点开的来源”**；没有 sources 的 agent 结果只算线索，不算证据。
- **提升层**：工作流（委托检索）/ 工具（agent + schema）/ 可复用 Skill（来源核对单）。

## 修复见证按“标记是否还在”判回归，文件哈希变了只算漂移；每平台各自签名（r1206A-3）

来源：GitHub `ruvnet/ruflo`·`verification/README.md`（SHA `10eb19dad9b23b2fc0d064d5c9fd72f98bd02c7c`，2026-12-10 r1206A 实拉）；逐串命中 `sha256 changed but marker present → drift; marker missing → regression` / `A regression that deletes the load-bearing line of a fix flips its markerVerified to false` / `File hashes drift across platforms` / `Each OS produces its own truthful snapshot` / `Pick a unique substring from the diff that's specifically created by the fix`

- **回归判据不是“文件变了”，而是“承重标记消失”**：每个已修 bug 登记一条独特子串（修复本身创造的那行），外加文件 SHA-256；`marker` 还在而哈希变了 = 漂移（重构/格式化），只记录不告警；`marker` 没了 = 回归，阻断发布。
- **标记要挑“修复特有的那一段”**：`function`、`TODO`、`import` 这类通用词会假阳性或反复抖动；要取 diff 里只可能由该修复产生的那一行。
- **哈希与标记分工**：哈希证明“文件字节变了”，标记证明“承重逻辑还在”；只看哈希会把无害重构当回归，只看标记会漏掉“标记还在但周边被改坏”。
- **每平台单独出证、单独签名**：换行符、路径分隔符、预编译二进制会让同一文件在不同 OS 上哈希不同；Linux 的 manifest 不能复制给 macOS，各平台用自己的快照验证。
- → 判据：**回归报告必须写清 `drift / regressed / missing` 三态**；只有 `marker missing` 才升级为回归，签名无效或哈希不匹配按“见证被篡改/未证”处理。
- **提升层**：工具（fix witness 与签名 manifest）/ 工作流（发布门禁）/ 可复用 Skill（回归见证登记单）。

## 验收清单按触发器取子集：39 条只跑命中的 3–10 条（r1210B-1）

来源：Anthropic `claude.dev/blog/how-the-claude-code-team-thinks-about-verification/`（2026-11-16，2026-12-10 r1210B 本轮重拉 289,591B）；逐串命中 `We maintain a reliability checklist with 39 items, each with a trigger that can be read from a diff, a check, and the incidents or PRs behind it` / `Claude reads the diff and checks only the items whose trigger matches–usually 3 to 10–so nobody has to memorize past outages`

- **每条检查必须是三件套**：触发器（从本次改动本身就能读出的信号）、检查动作、它背后的真实事故/变更记录。缺触发器就只剩“每次都全跑”，缺事故记录就不知道为什么留着。
- **只跑触发器命中的子集**：39 条清单常规只命中 3–10 条；清单是外部记忆，不是每次都要背一遍的仪式。触发器读不出来，说明这条检查还没被写成可执行形态。
- **触发器要能从“改了什么”直接判断**：改会话存储 → 查旧记录能否安全加载；改序列化 → 查往返；改权限 → 查越权路径。不能从改动判断的条目，要么改写触发器，要么降级为定期巡检。
- → 判据：**全量清单每轮都跑＝成本固定、注意力稀释；没有清单＝同类事故反复发生**。正确形态是“改动 → 命中触发器 → 只跑命中项”。
- **提升层**：工作流（按改动取检查子集）/ 可复用 Skill（触发器索引清单）。

## 判据不能由被验对象改，规则从基线读、验收钉在具体版本（r1210B-2）

来源：同上，2026-12-10 r1210B 实拉；逐串命中 `If a change can modify the check that judges it, the check is broken` / `Code Review reads the REVIEW.md file from the base or default branch, never from the pull request's changes` / `reserves reviews for commits` / `A passing review on an out-of-date commit means nothing` / `Claude runs the tests, build, and linter before opening a pull request`

- **判据与被判物必须分层**：验收脚本、评分规则、检查清单放在被验产物之外，并由基线/默认分支读取，绝不从本次改动里读。被验对象能改判它的尺子，尺子已经失效。
- **验收钉在具体版本**：只认已提交的快照；验收后又改内容，原结论作废。“在过期版本上通过”不等于通过。
- **先跑便宜的自检，再占共享门禁**：本地测试、构建、静态检查先过，再开 PR/提交评审；否则把本可自捕的问题转成共享 CI 的排队成本。
- → 判据：**“谁有权改判据”是验收设计的第一个问题**；判据可写、可版本化，但不能由本次交付物写入。报告要同时写清 `判据版本 / 被验版本`，两者任一变动都重验。
- **提升层**：工作流（判据分层与版本钉住）/ 工具（基线读取与提交级验收）/ 可复用 Skill（验收权限面清单）。

## 验收戳要能表示 none；新门禁先 observe 再 enforce，连续两次拦截后放行一次（r1210B-3）

来源：同上，2026-12-10 r1210B 实拉；逐串命中 `We stamp each commit with how it was verified. The stamp even includes "none" so we can query for commits that weren't verified` / `commit gate ... off, observe, and enforce modes` / `Observe mode will log what would have been blocked` / `Enforce mode will block the commit` / `Any commit can carry an explanation in its message as to why it didn't get verified` / `If commits have been blocked twice in the session, the next one will be allowed through so Claude doesn't get stuck`

- **验收状态不是二值**：至少 `verified / unverified(none) / waived(理由)` 三态；必须能查询“哪些交付没验过”。只记“验过”的账本，会把未验的静默混进已验。
- **新门禁三档上线**：`off` → `observe`（只记录“本来会拦什么”，先看假阳性）→ `enforce`（真拦）。跳过 observe 直接强制，通常先拦住正常工作而不是风险。
- **强制档要留两个出口**：允许在交付说明里写“为什么本次未验”；同一会话连续被拦两次后，下一次放行，避免流程把自己锁死。
- → 判据：**没有 none 态的验收账＝不可审计；没有 observe 的门禁＝拿生产试假阳性；没有放行出口的门禁＝必然被绕过**。
- **提升层**：工作流（门禁三档与豁免）/ 工具（验收戳与查询）/ 可复用 Skill（门禁上线检查单）。

## 漏检要升级成规则，规则要有准入门槛和淘汰机制（r1210B-4）

来源：同上，2026-12-10 r1210B 实拉；逐串命中 `These must occur in at least two PRs and be identifiable from a diff to be considered a potential rule` / `Three agents will try to disprove them` / `they will be reviewed and approved by a human in a PR` / `If at least two find the bug, it's a detectable bug` / `If the bug is missed on a small diff, this is a gap that is worth turning into a rule` / `Claude can't skip them, add sleeps or retry until they pass` / `If it can't find the root cause, it deletes the test and writes down why` / `Rules need cleaning up too`

- **单次事故不立规则**：候选规则要至少在两次真实变更里出现，且能从改动本身识别；再由三个独立检查者尝试反证，最后人工批准。一次例外就写死规则，会把偶然当规律。
- **“可检出”要用复现验证**：拿已知事故对应的变更，让三个找 bug 的 agent 各自跑；至少两个找到才算这条规则真能检出。小改动上仍漏，就是规则缺口。
- **不稳定的检查不许靠重试变绿**：不能跳过、不能加 sleep、不能“重跑到过为止”；找不到根因就删掉该检查并写下删除原因，留着它只会训练出“重试即通过”。
- **规则要定期清理**：测试、验收步骤、说明文件只会越长越多，按固定周期合并、降级、删除；清理记录与新增记录同等重要。
- → 判据：**规则库的质量由“准入反证 + 复现检出 + 定期淘汰”三件事决定**；只加不减的规则库，最终会让所有检查都失去可信度。
- **提升层**：工作流（规则准入/复现/淘汰）/ 可复用 Skill（规则生命周期单）。

## 只报有回执的状态：sent / generated / published 未确认前一律中性（r1211A-1）

来源：OpenClaw `docs.openclaw.ai/releases/2026.12.6`（2026-12-10 r1211A 实拉 395,843B）；逐串命中 `they only claim a message was sent, a result was generated, or a change was published when the recorded receipt confirms it` / `Refused, dry-run and unconfirmed actions stay neutral` / `collapsed rows hide routing details and private captions` / `Labels change presentation only, so tool execution and permissions are unchanged`

- **状态动词要有回执才配用**：`已发送 / 已生成 / 已发布 / 已完成` 只允许在拿到记录回执时出现；没有回执时写 `已发起 / 待确认 / 结果未知`，不要把“动作已调用”升格成“结果已达成”。
- **拒绝、预演、未确认都是中性态**：`refused`（被拒）、`dry-run`（仅预演）、`unconfirmed`（未确认）必须保留各自词，不得合并成“完成”或只留一个灰色图标；三种状态对应的下一步不同（改权限 / 直接执行 / 补确认）。
- **折叠视图不丢身份与隐私**：收起时隐藏路由细节、私有说明，但保留“这是哪个动作、处于哪一态”；展开才给参数与路径。隐藏的是噪声，不是状态。
- **标签只改呈现，不改权限与执行**：换一种更顺眼的说法不等于放宽校验；报告里的措辞与工具的真实权限必须分开治理。
- → 判据：**先说“我有没有回执”，再决定用哪个动词**；`已发送` 必须能追到源会话回执（与 r969B-1 同一条证据链），`已生成` 必须能追到产物路径/哈希，`已发布` 必须能追到发布记录。
- **提升层**：工作流（状态措辞与回执绑定）/ 可复用 Skill（交付状态词汇表）。

## 完整性契约：部分输出=坏输出，先禁截断模式再谈交付（r1212C-1，全文见 references/knowledge-base.md）

来源：skills.sh `full-output-enforcement`（401.1K installs / 127.6K stars），2026-12-10 r1212C 实拉。

- **按请求形态启用**：用户要整份文件、5 个组件、全套章节时，部分输出就是坏输出；普通问答仍走简洁，不拿“完整性”灌水。
- **硬禁三类截断**：代码占位（`// ...`、`// TODO`、`// rest of code`、裸 `...`）；话术推迟（“需要的话可以继续”“篇幅所限”“其余同理”）；结构偷工（只给骨架、只给首尾、一个示例加“其余类似”、用描述代替实现）。
- **交付前自检三问**：禁用串清没清？点名的交付物全不全？代码能跑还是只是说明？三问有一否，不算完成。
- **边界**：完整的是产物，不是废话；解释与风险仍简短。
- **提升层**：工作流（交付前完整性自检）/ 工具（禁用串扫描）/ 可复用 Skill（完整件验收单）。触发词：partial is broken、// TODO、for brevity、skeleton、完整件、交付前自检。

## 长输出断点续写：逻辑边界暂停、留续写标记、续写不 recap（r1212C-2，全文见 references/knowledge-base.md）

来源：同上 `full-output-enforcement` 页面。

- **先估体量再选断点**：注定超限就按函数结束、文件结束、章节结束、表格行结束分片，绝不在函数/句子/JSON 字符串中间硬切。
- **断点留锚**：写 `[CONTINUE]` 或 `<!-- CONTINUE: part 2/3 -->`，并写清下一片从哪个函数/章节/行开始。
- **续写不重述**：用户说“继续”就从标记处写，不重复摘要、背景、目录。
- **每片结构闭合**：括号闭合、表格表头重复、章节标题完整；不交半个 JSON 让用户拼。
- **提升层**：工作流（预估→选断点→分片→续写）/ 工具（续写标记）/ 可复用 Skill（长输出分片协议）。触发词：logical breakpoint、resumption marker、continue without recap、半截 JSON、分片闭合。

## r1217A-1 · 变更影响评估只证"安全所依赖的那一个事实"：五级证据阶梯，第 4 级跑真实代码；"已确认"与"已排查清除"分两栏（来源：GitHub `backnotprop/pstack`·`skills/blast-radius/SKILL.md` SHA `1f5c95140597b8aa42fadf165e1aa0bca01639ff`，2026-12-10 r1217A 实拉）

- **列调用方不是这件事**：原文 `Listing the callers is not the job. The agent can grep those in a second. The job is the breakage grep won't show you.` 判据：**grep 一秒能得到的东西不构成影响评估**——要查库源码与钉住的版本/本地补丁、微任务与卸载时序、API 返回的 JSON、DB 列、线格式、另一语言读同一批字节、feature flag、三跳下游。
- **先找"整个变更之所以安全"的那一个事实**：原文 `Find the one fact it's safe because of.` 例：`this call only drops already-dead cache entries and does nothing else`。若它成立，大多数吓人的场景一次清空。判据：**找不到这一个事实，说明还没看懂变更，不要开始罗列"可能有问题"**。
- **每个承重事实按五级阶梯尽量往下走，并写明停在哪一级**：① `You said so. Worthless on its own.` ② 指到真实 `file:line` 或库源码；③ 逐步走失败路径证明不可达；④ **`You ran it. A script or test that calls the real code and fails loud if you're wrong.`**；⑤ 在运行中的应用复现。判据：**第 4 级是分水岭**——通常就是一小段 `import` 应用同款库并调用你担心的那个函数；第 1 级单独不算证据。
- **写出来"听起来对"等于没做**：原文 `A blast-radius writeup that sounds right is worthless. It reads as convincing whether or not it's true.` 判据：**必须贴脚本与真实输出；证不出就写 `unproven`，不许用措辞补齐**。
- **风险与清除分两栏**：每条风险给"怎么坏、`file:line`、可能性、代价、怎么查"；**查过并排除的单独列，不混进风险栏**；`a search that finds nothing is still an answer`，但不得编造调用方或 API。
- **大范围变更才值得多模型同题**：原文 `Ask more than one model the same question and merge the answers. Different models catch different real bugs.` 判据：**窄 diff 单模型足够，宽变更才用 `arena`**，别把"多问几个模型"当默认流程。
- **提升层**：工作流（变更影响验收）/ 工具（会大声失败的真实代码脚本）/ 可复用 Skill（承重事实+证据等级的报告格式）。触发词：blast radius、what could this break、one safety fact、prove the one、step 4、fails loud、checked and cleared、unproven、grep won't show。

## 触发词与适用场景（全量）

对"生成出来的东西"做独立验证并给出明确的成功/失败判定。当用户要求"验证生成结果""验证这个脚本/代码能不能跑""验证是否成功""帮我确认结果对不对""check 一下生成物""验证执行结果"，或给出"先生成再验证再反馈"这类任务时使用。核心是三条互相独立的证据源（独立算法 oracle / 外部已知常数 / 随机差分模糊测试）+ 故障注入（变异测试）证明验证器本身有检出能力，禁止只跑一次"看起来没问题"就宣布成功。另含"证明检查真的跑到了"：非零退出不等于检出（import 报错/构建失败也非零），须打到达标记；被测方须侧盲；判不出结果时"不确定"是一等判定，不得默认通过、不得伪造因果。另含"验证通道禁止副作用"：验证命令不得借检查之名做发布/部署/推送/外发。触发词：验证、能不能跑、接受态绑定单报告、harness 塑形信念、belief-rollout 诊断、终端成功看不见分叉、BIWM、证据被 harness 压缩、attestationHash 排除 checkedAt、同状态同哈希、审计四元组、启用新规则域须复审刷新、间隔截顶防计时器溢出、缺席折叠成空集合、校验两端同源自证恒真、压缩切点避开 tool 对、缺口标注禁止猜测、被调用方 commit 调用方 session、flush vs commit、transaction already closed、expire_on_commit、extract_class_name、first Component subclass、run2 not found in First、data.type 优先于 vertex_type、fault-enforcing tests、测试通过不等于正确、counterfactual monitor、recoverable checkpoint、false-alarm 2.0-3.3%、cross-provider review、explicit failure states、truncation levels、read-only 假设要实测、projectId、optInAvailable、并列时间戳分页、游标缺 tie-breaker、模型产出作观测记录、准入策略按假阳性上限、分隔符被硬编码、序列化往返不对称、夹具必须封闭、MockTransport、example.invalid、外部依赖版本假设、rule pack 快照、规则集时效、STALE 判定、readiness 文件、检查项三态、n/a 需理由、证据过期 30 天、不可判定类目、总截止、三态可用性、未审计≠干净、mock 失败不算应用失败、按请求源序、disposable checkout、检查不得改树、策略先入提交、验证不造钥、答案+来源、sources、agent 检索来源、markerVerified、承重标记、漂移不等于回归、每平台出证。

> 学习轮/来源条目共 263 节，原文已整段下沉 `references/knowledge-base.md`（按 `rXXXX` 或关键词检索）；正文只保留常驻操作手册。

## r1219B-2 · 为项目生成可反复驱动真应用的验证技能（来源：GitHub `backnotprop/pstack`·`skills/create-verification-skill/SKILL.md`，SHA `442292dc607c81a421a2714066c14a338e061500`，2026-12-10 r1219B 实拉）

- **访谈仓库，不是访谈用户**：从代码/脚本/README 答五问——用户碰什么界面（web/CLI/桌面/API/库，选主界面并记其余）、怎么本地启动（端口/环境变量/种子数据/鉴权）、agent 怎么程序化驱动（优先复用 Playwright/Cypress/expect/PTY/curl，再选通用 recipe）、能留什么证据（截图/终端 transcript/响应体/日志/退出码/DB 状态）、能否并行起两套（端口/数据目录/配置隔离）。答不出的才问人；仓库起不来先修或精确报告，不在坏基线上写验证步骤。
- **生成 `verify-<app>/SKILL.md` 六段**：`Launch`（准确启动命令+可用就绪判据+teardown，空数据目录也要跑到可用，含迁移与种子）、`Doctor`（只读自检：进程/版本/端口归属/鉴权，异常先跑它）、`Drive`（真实选择器与命令，优先 ARIA/数据属性/路由/提示串而非坐标与 Tab 顺序）、`Evidence`（真实用户路径、动作+结果状态、副作用、生产边界才 mock；dry-run 要实测它到底跳过了什么）、`Cleanup`（只杀自己启动的，不按进程名杀；证据在清理后仍在指定位置）、`Helpers`（脚本可执行，调用写在正文，别让读者反推）。
- **就绪=可用，不是进程应答**：数据库健康检查通过时 init 脚本可能还在跑；启动验收要能完成一次真实操作，不是端口 listen 就算好。
- **建 feature map**：`features/README.md` 索引+每个用户可见功能一文件，固定四节 `Sub-features` / `How to get to it (user POV)` / `Driving it with <harness>` / `Gotchas`；先覆盖 top 3-5（从路由/命令/菜单/文档找）；precondition 缺失就让旅程报失败并写进 Gotchas，绝不削弱旅程让它通过。
- **生成后自己跑一遍才算交付**：launch→doctor→drive 一个已映射功能→留证→cleanup→确认证据还在；失败迭代也要跑 cleanup，避免遗留进程/端口。没执行过的生成技能只是草稿。在替身环境（容器代 VM、本地栈代远端）跑过，要列出真目标不会做的步骤，标未验证。
- **提升层**：工具（doctor/驱动脚本/证据目录）/ 工作流（访谈→生成→建图→自证→清理）/ 可复用 Skill（`verify-<app>` 模板）。触发词：create-verification-skill、control skill、drive the real app、feature map、user POV、Doctor、evidence survives cleanup、generated skill never executed。

## r1219C-1 · 验证技能按“功能”定期维护：源码波 + 活体波，一次只出一个已证 PR（来源：GitHub `backnotprop/pstack`·`skills/maintain-verification-skill/SKILL.md`，SHA `f2a3cdc24b6882b12d634528ca13b917b66259f0`，2026-12-10 r1219C 实拉）

- **先声明本轮结局，三选一**：`clean`＝每个功能都有源码与活体覆盖，没有值得发的东西，不开分支不建 PR；`changed`＝一个 PR 只装已证的文档/驱动/地图修正；`blocked`＝覆盖没跑完或已证修正不能安全发布，必须说清卡在哪。
- **编辑范围只限验证技能自己的目录**（`SKILL.md`、`features/`、它拥有的驱动脚本）；维护轮不动产品代码：地图描述的行为应用已经不做，要么是文档漂移（改地图），要么是产品回归（报告，不在文档里糊过去）。
- **0 定位目标**：找带 launch/drive 段与 feature map 的项目内 `verify-*`；多个候选先问是哪一个，找不到就指向 `/create-verification-skill`，不凭空造目标。
- **1 索引卫生**：读 feature map 的 README 并 glob 同级文件，修缺失、多余、重复、死条目；轻量做，不生成全量清单。
- **2 源码波**：每个功能文件一个只读子代理并发跑，回答“这个用户可见功能从源码看怎么工作”，标出疑似漂移并给引用，返回一条活体验证 recipe；子代理不驱动应用、不改文件。返回固定四段：功能摘要 / 源码入口 / 疑似漂移或无 / 一条 recipe。
- **3 对账**：每个功能文件都要有返回；合并重叠 recipe 到尽量少的应用状态；只抽查被引用的漂移，不重证干净声明；扫最近改动里可能漏进地图的用户可见面，必须有具体源码路径才算“漏”。
- **4 活体波（源码全绿也要跑）**：协调者独占驱动，按验证技能自己的 Launch 模型（服务器/UI 一条长活实例串行驱动；短命 CLI 每次独立会话）。每个功能至少走一次，全程守三条不变量：① 每次异常后先 doctor 再驱动，doctor 看不到的卡死态就重置或重启，不赌；② 已采证据在每次清理后仍在指定位置；③ 驱动启动的东西不超出本次用途，失败迭代残留也清（共享实例只清残留，不杀实例）。doctor 因技能漂移失败，按编辑范围修一次并只重启被修坏的部分，再判 blocked；功能到不了只能在给出具体前置（鉴权/权益/OS/外部状态）与尝试路径时标 `verified-unreachable`，地图漏写该前置就是漂移。驱动脚本的修正必须重新活体跑过才发。
- **5 分诊**：用户视角描述错/缺 → 文档漂移，改地图；行为正常但驱动不了 → 驱动缺口，修脚本；应用真坏 → 产品缺口，记给用户，不进这个 PR。
- **6 发布或停**：`changed` 只出一个已证修正的 PR，发前重读每个改动文件；`clean`/`blocked` 不建 PR，如实报覆盖与结局。运行笔记（覆盖了哪些功能、到不了的前置、确认的漂移、结局）放草稿位置，不提交。
- **提升层**：工作流（定位→索引→源码波→对账→活体波→分诊→单 PR）/ 工具（doctor 与驱动脚本）/ 可复用 Skill（验证技能维护轮检查单）。触发词：maintain-verification-skill、feature map rots、source wave、live pass、clean/changed/blocked、verified-unreachable、product gap、one PR of proven corrections。

## r1230A-2 · 日志管“怎么跑”，签名回执管“被授权做什么”：证据要能带出系统独立核验（来源：Dify × Asqav《From Logs to Evidence》2026-08-18，`https://dify.ai/blog/asqav-joins-dify-marketplace-to-make-every-agent-action-verifiable` 1,816 词，2026-12-11 r1230A 实拉；逐串命中 `signed receipts` / `tamper-evident` / `without access to the originating Dify workspace` / `per-agent hash chains` / `ML-DSA-65` / `FIPS 204`）

- **★两层证据各答一个问题**：日志/执行记录回答“这个工作流当时怎么跑的”；**签名回执回答“当时这个 agent 被授权做什么”**，把 **agent 身份 + 提交的动作载荷 + 签署时记录的授权决定**三者绑在一张回执里。原文：**“Logs remain essential for understanding how a workflow ran. Signed receipts add another layer: evidence that can be verified outside the system that produced it.”**
- **★可独立核验是可交付属性，不是内部审计**：拿到回执的人**不需要访问原工作区、也不需要厂商 API key** 就能验；记录被改动则验签失败（`tamper-evident`，不是改不了）。判据：**证据离了生产系统还能不能被第三方验**——只能在自己后台看的，不算对外证据。
- **★允许与阻断都要签，闸门要在敏感步骤之前**：回执保留签署时的策略决定（放行与拦下都签），同一调用兼作实时闸门，策略不满足就停在下游之前；高风险动作保持 pending 直到要求的多方都签完。
- **★防后改还要防重排**：每 agent 一条哈希链 + 时间戳锚定，使事后修改或重排可检出；签名算法可选后量子标准 **ML-DSA-65（NIST FIPS 204）**，为长期验证留余量。
- **与既有 r1213B-1 五证据面分工**：那条管“内部能否重建决定”（执行记录/trace/audit events/版本）；本条管“外部能否独立核验”，重叠约 40%，独有增量 >55%。
- **提升层**：工具（回执字段与验签）/ 工作流（敏感步骤闸门与多方签署）/ 可复用 Skill（证据分层清单）。触发词：signed receipt、verifiable outside、tamper-evident、authorization decision、live gate、hash chain、timestamp anchoring、ML-DSA-65。

## r1234B-3 · 附件可下载性绑定“当前可见消息”：授权跟着可见性走，排队中/已停止但保留的输入也算可见

来源：docs.openclaw.ai/web/control-ui/security-model 2,842 字，2026-12-11 r1234B 本轮实拉；逐串命中 `Saved message attachments also carry `messageId`. Readers with `operator.sessions.read` can open an attachment only when its current, visible message belongs to a conversation they can read, including retained queued or stopped inputs.` / `The Gateway verifies the source against that message’s saved attachment references` / `Anonymous readers receive a separate, read-only document, never an operator`

- **判据不是“文件在不在”，而是“它挂的那条消息此刻可见不可见”**：消息被删、被撤回、被移出可读会话，附件随之不可下载；反之排队中、已停止但仍保留的输入仍算可见。
- **用消息引用反查来源**：下载前核对附件确实是该消息保存的引用，防止拿 messageId 拼路径越权。
- **匿名读者拿独立只读文档**：对外分享/公开阅读不得复用操作员的渲染结果与权限，否则一次分享就泄漏会话内其他内容。
- **提升层**：工作流（交付前附件可见性核对）/ 工具（按 messageId 反查引用）。触发词：messageId、附件可见性、retained queued、匿名只读、不复用渲染。

## r1238B-1 · 结构化输出的验收要过四道：方言 draft-07、合成工具调用、success 不等于有答案、模型回退会撤回已完成输出

- **原文事实**（Claude Code《Get structured output from agents》`https://code.claude.com/docs/en/agent-sdk/structured-outputs.md` 2,698 词，2026-12-11 r1238B 实拉；逐串命中 `The SDK validates schemas with JSON Schema draft-07, so schemas that declare a newer version are rejected` / `Zod targets draft 2020-12 by default, so pass target: "draft-7" when converting your schema` / `A schema that isn't valid JSON Schema fails the run at startup with an error naming the problem` / `Before v2.1.205, an invalid schema was silently ignored and the agent returned unstructured text` / `The format keyword … is accepted as an annotation and isn't enforced by the SDK's validator` / `your message stream carries a tool call named StructuredOutput that you never defined` / `skip the ones named StructuredOutput` / `A success subtype doesn't by itself mean the run produced an answer` / `structured_output is absent` / `a model fallback can retract an already-completed output mid-stream` / `error_max_structured_output_retries`）
- **判据**：① **方言必须先对齐**：SDK 按 draft-07 校验，带更新版本的 schema 会被**拒绝**；Zod 默认产出 2020-12，转 schema 时必须 `target: "draft-7"`。这与既有 r627C 的“方言要显式声明”是同一条规律在输出侧的应用：**消费者是哪一版，生产者就必须产出哪一版**。② **非法 schema 的失败模式分两代**：新版本启动即报错并点名问题；旧版本**静默忽略**、退回自由文本——所以“看起来跑通了但拿不到结构化数据”先查 schema 合法性。③ **`format` 只是注解不校验**（`email`/`date` 这类不会拦），格式约束必须自己写正则或用 `enum`/`const`。④ 收到结果流里会出现**你没定义过的合成工具调用** `StructuredOutput`：校验失败会 `is_error: true` 并重试，因此一次查询可能有多条调用；要展示或记录工具调用时**跳过它**，并用 `tool_use_id` 对应被跳过的调用。⑤ **验收三条件**：`subtype == success` **且** `is_error == false` **且** `structured_output` 存在；缺一即失败。⑥ 还有一条非校验失败路径：**模型回退会把已完成的输出中途撤回**，若没重试补上，同样以 `error_max_structured_output_retries` 结束——排障时先看 `errors` 列表分清“schema 太难”与“回退撤回”。⑦ 降低重试的写法：schema 别过度嵌套、信息可能缺失的字段设为可选、提示词别含糊。

## r1240C-1 · 发布态产物是"一张自包含页 + 浏览器侧运行时能力"，不是静态文件（来源：Claude Code《Share session output as artifacts》 https://code.claude.com/docs/en/artifacts ，2026-12-11 r1240C 本轮实拉 27,550 词；逐串命中 `one self-contained page with no backend, so it can't serve multiple routes` / `File downloads are a runtime capability that claude.ai enables per account` / `the call uses the account of the person viewing the page, not the account of the person who published it` / `claude.ai asks each viewer for permission before the page's first connector call` / `the artifact viewer on claude.ai blocks any download the page starts itself` / `At most 4,080 published files and 256 MiB in total`）

- **★产物形态先定：单页、无后端、不能多路由**：artifact 是"一次工作的快照"，一个自包含页面；需要多路由/后端能力的内部工具不属于这一形态，应部署到自己的基础设施。→ 判据：**先问"它要不要服务端"**，要就不是发布型产物，别硬塞进单页。
- **★运行时能力要在发布时声明，新增能力会再问一次**：页面要调 MCP connector 或提供文件下载，都算 runtime capability，发布前会单独征求同意；**页面自己发起的下载（含 `data:`/`blob:` 链接）会被查看器拦截**，只有走声明的下载能力才能落盘。
- **★connector 调用用"看的人"的账号，不是发布者的**：默认每次打开页面都用查看者自己的连接器与权限，两个人打开同一看板可能看到不同数据；首次调用前逐人授权，拒绝只影响那一次加载（刷新会重新询问）；页面上的写操作也走查看者账号。**公开链接的未登录查看者不会触发 connector 调用**。
- **★构建期能用的数据源 ≠ 发布后能用的**：Claude Code 里配置的本地 MCP server（如 `.mcp.json`）只能在构建时供数，发布后的页面调不到；要活数据必须用 claude.ai 账号里的 connector。
- **容量护栏**：发布树最多 4,080 个文件、总计 256 MiB；超限要在构建阶段就拆页或裁资源，别等发布报错。
- 提升层：工具（发布协议与运行时能力）/ 工作流（交付前先定形态与数据来源）。触发词：artifact、self-contained page、no backend、runtime capability、viewer's account、public link 不调 connector、4,080 files、256 MiB。

## r1241C-2 · 用前必拉、拉完必校：模板只能来自权威源，本地副本不一致就替换（来源：GitHub `heygen-com/hyperframes` `skills/style-sampling/SKILL.md`（SHA `3da521aa6904`），2026-12-11 r1241C 一手实拉；逐串命中 `Pull every time, resuming included, before using templates/<slug>/` / `checks a copy already there, a received one too, against HeyGen's verified files and replaces any that differs` / `Never rebuild a template from memory, the web or a copy found elsewhere`）

- **★每次使用前重拉，不用缓存凑**：连"已有副本"也要与上游已校验文件比对，不一致直接替换。→ 判据：**模板是会变的资产，不是一次性下载**；"上次拉过"不构成可用理由。
- **★禁止凭记忆/网上搜到的副本重建**：重建的模板看似一样，细节（字体、时长、转场）已漂移，产出不可复现。→ 判据：**来源不可追溯的模板等于没有模板**。
- **失败要停**：拉取被拒或失败，说明原因并停，不降级用旧件、不自己拼一个替代品。→ 判据：**"凑一个能跑的"会把权威性问题变成质量问题**。
- **与"产物存在性校验"分工**：那条查交付物有没有、格式对不对；本条查**生成它的输入资产是否与权威源一致**，重叠约 25%，独有增量 >70%。
- **提升层**：工具（拉取与比对）/ 工作流（用前校验）。触发词：pull before use、verified files、replaces any that differs、never rebuild from memory、权威源。

## r1245C-3 · 证据门槛的三态语义与覆盖率报告：满足要求 ≠ 结论为真（来源：GitHub `HiveForensics-AI/knolo-core` README 28,825 B，Apache-2.0，199★，2026-12-11 实拉）

- **★把“证据要求是否满足”与“结论是否为真”拆成两个判断**：官方把结果标成 `SATISFIED`（声明的证据要求已满足）与 `UNSATISFIED_EVIDENCE_REQUIREMENTS`（未满足），并明确两种都不代表主张为真或为假。→ 判据：**验收报告只能写“证据够不够”，不能写“对不对”**；一句“已核实”如果把两件事合并，就是在替事实背书。
- **★覆盖率报告分三类：哪些要求已满足、哪些是缺口、哪些计划未决（did not decide）**：不是“通过/不通过”二分，而是把**未决**单列一类，避免把“没查”混进“没问题”。→ 判据：**任何清单都要有第三格“未决”**；只有两格的清单，会把遗漏伪装成合格。
- **★查询产出 receipt + state root，receipt 留在执行查询的机器上，作为完整性检查而非真伪证明**：下一位 agent 用**pin（摘要）**核对挂载的知识镜像；摘要变了就是另一个镜像。→ 判据：**“谁跑了查询、跑的是哪份镜像”要能复现**；只有结论没有 receipt，跨人交接时无法分辨是同一份证据。
- **★知识容器按 fail-closed 校验：必需 section 缺失、偏移越界、重叠、重复 section、整数溢出、摘要不匹配一律拒绝**：未知的可选 section 才走前向兼容忽略。→ 判据：**默认拒绝、显式放行**；宽进严出的解析器会把损坏数据当正常数据用。
- **★把“最小充分证据集”当作目标，而不是“最相关段落”**：要求按声明计划取**支持、反对、限定、时效适用、权威等级**五类证据，评估可重放；这不是排序检索，也不替代普通 query。→ 判据：**只取支持性证据的检索是有偏的**；结论前至少要主动找一条反对或限定证据。
- **与既有条分工**：已有条有证据要求、覆盖率报告、收据、digest 钉的同名概念，但多用于构建产物与发布核对；本条补**两判断分离的命名三态**、**“未决”单列**、**receipt 本地留存 + pin 核对镜像**、**fail-closed 六类拒绝**、**最小充分证据集含反对与限定**。重叠约 50%，独有增量约 48%（概念同名、语义与判据为新增）。→ **提升层**：工作流（核验）/ 可复用 Skill（核验报告三态模板）。触发词：Knolo、KAR、证据门槛、覆盖率报告、receipt。

## r1249B-3 · 验证结论三出口：已证实 / 待验证 / 需外部 owner，读代码得到的只是线索（来源：同上 `cloudflare/security-audit-skill`·README；逐串命中 `Findings are strong leads from reading the code, not proof: the default audit runs no code. Confirm them before you act` / `Questions that only code outside the repository can answer are listed for the owners` / `NEEDS-VALIDATION.md` / `coverage-ledger.json`）

- **★默认审计不运行代码，所以"读出来的问题"只能叫线索**：原文明确 `strong leads ... not proof`，默认流程一行代码都不执行。判据：报告里"已证实"一栏只放**实际复现过**的条目；没复现的一律进"待验证"，不得用措辞升格成结论。
- **★三出口分工写死，不许混在一张表里**：① **已证实**——有复现证据或独立 oracle 命中；② **待验证（NEEDS-VALIDATION）**——线索成立但当前环境跑不起来/缺依赖/缺数据；③ **需外部 owner**——只有仓库外的人能回答（上游依赖行为、线上配置、第三方接口语义）。第三类要**逐条列出并指名 owner**，不能含糊成"待确认"。
- **★覆盖按"检查类别"记账，不按文件数记账**：六阶段流程产出 `coverage-ledger.json`，记的是**每类攻击面/检查项覆盖到没有**。判据：说"审了 80% 的文件"没有意义——一个文件可能只看了表层；要说"注入类已覆盖、越权类未覆盖"。
- **★能不能复现决定流程档位，不是决定结论档位**：能跑代码才进沙箱复现（隔离的 hunter / critic / verifier 分工）；跑不起来不等于"没问题"，等于"待验证"。判据：环境能力不足时，输出降级的是**证据等级**，不是**检查范围**。
- **★验证者要独立于生产者**：复现者不得由提出线索的人兼任，否则会不自觉地"按自己的假设构造复现"。
- 落地动作：验证报告固定三栏（已证实/待验证/需外部 owner），每栏写明证据形态；覆盖台账按检查类别逐项打勾；"未复现"不得写成"未发现"。
- 提升层：工作流（证据分级）/ 可复用 Skill（三出口报告模板）。触发词：线索不是证明、NEEDS-VALIDATION、需外部 owner、coverage ledger、能跑才复现、未复现≠未发现。

## r1251C-1 · 增量审计：基线管"报过什么"，改动只跑变更单元，finding 编号跨轮稳定（来源：GitHub `cloudflare/security-audit-skill`·README（27,695 字符），2026-12-12 实拉；逐串命中 `incremental audit`=0 / `baseline` 无此用法 / `coverage-ledger`=5 仅交付物侧）

- **★ 基线记两样东西，不只是结论**：`baseline.json` 存"审过的每个文件的**内容 id**"和"已有的每条 finding"。内容 id 让下一轮能判断"这个文件到底变没变"，finding 让下一轮能判断"这条是不是报过了"——只存结论不存输入指纹，就没法做增量。
- **★ 三种跑法复用同一份基线**：① 每次 MR/PR 跑 **diff review**（1 个只读 reviewer，一轮 pass）；② 每次推主干/每晚跑**增量审计**（`--baseline` + `--stale-only`，只审内容 id 变了的单元，其余 finding 直接结转，实测约 13% 单元、16–20% token）；③ 发版前/每周跑**全量审计**（所有单元 + 后续各 pass）。先跑一次全量把基线写出来，后面两种才有得用。
- **★ diff review 拿到基线后要"闭嘴"**：变更里已经出现在基线里的缺陷**不再报一次**，也**不因此阻断合并**（它是旧账，不是这次引入的）。合并门只看"这次改动带来的新缺陷"——否则同一缺陷每次提 PR 都被拦一遍，门禁会被绕过。
- **★ finding 编号跨轮稳定**：下一轮复审时，仍存在的缺陷**保留原 id**，只更新状态与证据。id 一变，历史、去重、修复追踪全部断链。
- **★ 一次跑不满，重要代码跑两次再合并**：实测单次只找到重复跑合计的约一半；`--also <第二次目录>` 合并时，每个缺陷只留一条 finding，标注"哪几次跑发现了它"，并统计"所有跑都发现 / 只有一次发现"的数量——覆盖率是算出来的，不是感觉出来的。
- **★ `--scope` 不是增量**：只审某目录的 scope 模式会漏掉"域内文件与域外文件之间"的缺陷，那种要靠全仓 cross-unit pass；要"审上次以来"就用增量，不要用 scope 冒充。

**分工**：本条管"多轮审计怎么复用已有结果"，不重复单轮怎么审；`coverage-ledger` 的账本写法沿用 `wb-artifact-verification` 既有条目，本条只补基线与增量三跑法。**提升层**：工作流层（多轮审计调度）+ 工具层（基线/内容 id/`--stale-only` 判据）。**触发词**：增量审计、baseline、只审改动、diff review、finding 编号、二次审计合并。

## r1253A-1 · 验收账本先行：GATES.md 每行 CHECK/EXPECT/EVIDENCE，判据只认声明的命令 oracle（来源：GitHub `Leonxlnx/unlazy` README（SHA `18f48c03dee2`，2026-12-12 r1253A 经 GitHub MCP 实拉；逐串命中 `Write the acceptance ledger first. Execute reviewed checks. Reverify returned work. Report only what the evidence supports.` / `A runnable gate passes only when its process exits 0 and EXPECT: matches combined output` / `The checker can prove only the command oracle you declare` / `print a success-only marker after all assertions pass` / `test an absence check against a known positive control` / `measure supplied figures instead of copying them into EXPECT:` / `--status is the only mode that is always non-executing` / `A valid abandonment is terminal handoff rather than success`））

- **★先写验收账本，再动手做活**：`GATES.md` 一行一条可跑闸门，字段固定为 `CHECK:`（真实 shell 命令）、`EXPECT:`（成功才出现的字串）、`EVIDENCE:`（证据，初始 pending）。→ 判据：**没有账本就开工，等于事后自己给自己出题**；账本写在前面，"做完"才有可反驳的定义。
- **★一条闸门通过的充要条件是两件事同时成立：进程退出 0 **且** `EXPECT:` 命中合并输出**。只查退出码不行——import 报错、构建失败也是非零，但反过来"退出 0 却什么都没做"同样常见。→ 判据：**成功标记必须由断言之后打印**；把"跑完了"当"跑对了"是最常见的假通过。
- **★检查器只能证明你声明的那条命令，不能从英文标题推断语义**："G1: pricing fixtures render the expected tiers" 与任意 shell 代码之间没有自动等价关系。→ 判据：**闸门必须读它声称的那个产物/服务**；标题写得再漂亮，CHECK 不读产物就是空转。
- **★四条写闸门的硬规矩**：① 读产物本身；② 所有断言通过后才打印成功标记；③ 做"应该没有 X"的缺席检查时，要配一个已知的正对照（否则永远绿）；④ 报告里的数字要**实测**，不许抄进 `EXPECT:` 当常量。→ 判据：**"期望值抄自需求文档"会让闸门变成复读机**；常量对常量永远相等。
- **★证据要绑定义，不绑"上次跑过"**：自动证据以 `CHECK`/`EXPECT`/`CWD` 的定义哈希开头，定义一改旧证据即失效（stale），必须 `--reverify` 重跑；输出超过 1 MiB 直接判不通过，**绝不把超限输出截断成成功**。→ 判据：**"昨天跑过"不是证据**；改了一行命令而沿用旧证据，是最隐蔽的假绿。
- **★`--status` 只做不执行的静态检查，批准后才允许跑；放弃必须写成终态交接**：未批准的新 oracle 只打印解析出的命令、期望、CWD、shell 与 PATH 而不执行；`abandon --reason` 是 `HANDOFF REQUIRED`（退出 1），**不能升级成父任务完成**。→ 判据：**"静默跳过"和"交接"要分开**；把放弃记成成功，等于把债藏进账本。
- 与既有"三层证据源＋变异测试"的分工：那条管**验证器本身有没有检出能力**；本条管**验收账本的格式、通过判据与证据失效**，重叠约 30%，独有增量 >65%。
- 提升层：工作流（验收前置）/ 可复用 Skill（GATES.md 账本契约与四条闸门规矩）。触发词：GATES.md、验收账本、CHECK/EXPECT、成功标记、正对照、定义哈希、reverify、HANDOFF。

## r1254A-1 · 复核报告的骨架是四段分桶：已确认 / 原语 / 待外部回答 / 被驳回，覆盖缺口写在头部（来源：GitHub `cloudflare/security-audit-skill`·`README.md`（SHA `fb9ea87ae968976196ec24a0a4ac06a9f2eb2c2d`），2026-12-12 r1254A 经 GitHub MCP 实拉；逐串命中 `Its header says which steps ran, which did not, and every gap` / `Findings, ranked by the severity of the second check` / `Primitives: real weaknesses that need another defect to do harm` / `Facts for the owners` / `Refuted and not security, with the reason, so that you can check the checker` / `a finding marked conditional holds if one fact outside the repository is true (Holds if: ...)`）

- **★报告头部先声明“跑了什么、没跑什么、每个缺口”**：不要把这些塞进附录或干脆不写。→ 判据：**没有覆盖声明的“零问题”不可读**；读者要先知道边界，才知道结论能信到什么程度。
- **★四段分桶，各答一个问题**：① Findings（按**复核后**的严重度排序）；② Primitives（真实弱点，但需要另一个缺陷才能造成伤害）；③ Facts for the owners（只有仓库外的代码或配置能回答的问题，逐条写“事实 + 出处”）；④ Refuted and not security（写明驳回理由，供人反查检查器）。→ 判据：**把“需要外部事实”和“需要第二个缺陷”混进发现列表，真正的缺陷会被稀释**。
- **★每条发现七字段**：攻击者、代码路径、缺失的控制、影响、修复、复核裁决（`confirmed` / `unclear` 须标注）、条件化时的 `Holds if: <仓库外事实>`。→ 判据：**条件化发现按“该事实对攻击者有利时”定级**；既不把未验事实当已成立，也不因未验就降级藏起来。
- **★排序只认复核裁决后的严重度，不认发现者自评**：发现与定级分给两个 agent，报告取复核那一版。→ 判据：**自评严重度系统性偏高**，用它排序等于让噪声决定先修什么。
- 与既有 r1241A-2 分工：那条管**单条发现怎么写、怎么裁决**（四段内容 + 三态 + 复核者≠发现者）；本条管**整份报告怎么分桶、缺口写在哪、条件化怎么表述、按谁的严重度排序**，重叠约 45%，独有增量 >55%。
- 提升层：工作流（复核报告结构）/ 可复用 Skill（报告骨架模板）/ 模型（定级口径）。触发词：FINAL-REPORT、four sections、Primitives、Facts for the owners、Refuted、Holds if、conditional finding、ranked by second check。

## r1255A-3 · 验收拆成两条互斥信道：代码审与像素审，再用哈希封印（来源：Aaryan1524/Visualize `README.md`，SHA bb506eed，2026-12-12 实拉）

- **★零自评：生成者不得用自己的上下文给自己打分**。验收交给两个独立、干净上下文的只读复核者，各拿一份**互斥**的 brief。
- **★A 概念审只给模型与配置，不给截图**：审 simModel/参数/数据契约是否符合题目与物理，避免"图好看就放过"。
- **★B 视觉审只给 4 张新截图，不给代码**：只看画面——标注是否压住主体、读数是否可读、主题是否一致；避免"读了代码就替实现找理由"。
- **★封印把验收结果锁到产物上**：两份 brief、截图哈希、headless 检查戳（零未捕获错误 / 无 NaN 或问号遥测 / 标注重叠或裁切为零）用 SHA-256 绑定到最终 HTML；产物一变封印即失效，必须重跑。→ 判据：**没有封印的"已验收"只是口头状态**。
- **★单一真源：动画、遥测数字、交互题校验共用同一个纯函数模型**：避免画面一套数、读数另一套数、练习题再算一遍——三处算三次必然漂移。
- **★失败即拦，不吞错**：headless 检查遇到未捕获异常、未知聚焦目标、NaN/"?" 读数、标注重叠或越界，直接判失败并给出定位，不允许"仅警告"通过。
- 与既有条目分工：`wb-artifact-verification` 已有复核报告四段骨架、发现七字段与二次复核定级；本条管**谁看哪类证据（互斥信道）、验收结果如何封到产物、同源数值如何不漂**，重叠约 35%，独有增量 >65%。→ **提升层**：工作流（双通道验收）/ 可复用 Skill（验收封印清单）/ 工具（headless 检查 + 哈希门）。触发词：dual verifier、fresh-context reviewer、zero self-grading、review seal、SHA-256、simModel、single source of truth、chrome gate。

## r1257C-2 · 交付物里的“声称”要分两栏：真实可写 / 暂不可写，缺数据留占位（来源：GitHub `xqnode/ai-project-grill`·`README.md`（SHA `f0c00910de25f0e52e1425ff42c4295215c282ee`，2026-12-12 r1257C 经 GitHub MCP 实拉）；逐串命中 `严格区分「当前代码真实可写」与「[暂不可写·需先改代码]」` / `严禁编造指标` / `缺少离线评测集或压测数据时，简历改写严格保留 [待补评测脚本后填入实测值]` / `绝不修改你的项目代码` / `所有 JSON、log.md 与 report.html 均写入 ~/.project-grill/<项目名>/` / `严格禁止读取 .env`）

- **★凡“声称具备某能力”，必须分两栏写**：一栏是**当前证据支持可写**（能指到具体实现/数据），一栏是**`[暂不可写·需先改代码]`**（想做但没做）。→ 判据：**两栏混写就是把计划当成现状**；评审时先看第二栏有多少，才知道这份材料的水分。
- **★缺数据只留占位符，不填数字**：没有离线评测集或压测数据就写 `[待补实测值]`，宁可难看也不编百分比。→ 判据：**一个编出来的数字会污染整份交付物的可信度**；占位符是可执行的待办，假数字是不可发现的债。
- **★行号只能来自确定性取证**：先用零依赖静态预检脚本扫出 `file:line` 级别的证据包（命中即自动脱敏），模型只做“按需回读复核”，不凭记忆报位置。→ 判据：**小模型编行号是常态**；让脚本出位置、让模型出判断，两类错误就不会互相掩盖。
- **★只读审计：产物外置，不污染被审对象**：审计只读目标目录（禁读 `.env*`/私钥），报告、日志、结构化结果全部写到用户目录下的独立工作区；绝不改被审仓库的代码或忽略文件。→ 判据：**“审计顺手改了点东西”会让证据失效**——被审对象一旦被你动过，复现就不成立。
- **分工 + 提升层**：`wb-artifact-verification` 既有条目管复核骨架、反退化扫描与“风险/已排除两栏”；本条管**声称分级与数字纪律**（可写/暂不可写、占位符、行号来源、只读边界）。重叠约 35%，独有增量 >60%。→ **提升层：可复用 Skill（交付话术纪律）/ 工作流（取证—复核分工）/ 工具（静态预检）**。触发词：暂不可写、待补实测值、不编指标、file:line 取证、只读审计、产物外置、不读 .env。

## r1258A-1 · 发布声称要绑摘要，通过态要写清"不管什么"（来源：attestwright·`QidarSarhan/attestwright` `README.md`（SHA `843711297ce9bcee6a46c3ebd7fcd77f861d8e93`，2026-12-12 r1258A 经 GitHub MCP 实拉）；逐串命中 `checks a marked release claim against a signed JUnit summary and a reviewer-selected artifact` / `VERIFIED covers the signature under the supplied key, the claim body, the selected artifact bytes, and the summary policy` / `The reviewer judges signer trust, report provenance, and whether the evidence supports the claim wording` / `TAMPERED` / `CLAIM_DIGEST_MISMATCH` / `compare the seven bundled demo files against pinned SHA-256 digests`）

- **★声称与证据用摘要绑定，改一个字就报不一致**：把对外结论写成可独立摘取的 claim 文本，claim 正文摘要、证据摘要、所选产物字节一起进校验；只改措辞（哪怕只加强语气）立刻 `CLAIM_DIGEST_MISMATCH`。→ 判据：**能被悄悄改写的结论 = 没绑定**；绑定后"改文案"与"改证据"都留痕。
- **★通过态必须列覆盖四项、免责三项**：`VERIFIED` 只覆盖"签名（给定钥匙）/claim 正文/所选产物字节/汇总策略"，签署人可信度、报告来源、证据是否支撑措辞三项明确交人判。→ 判据：**把"机器验过的"和"人还要判的"写在同一段**，才不会让一次 VERIFIED 被当成"全部可信"。
- **★没跑过的写 UNPROVEN，不许删**：CLI 输出、演示耗时、打包、宿主兼容性标为未证实；打包只做语法编译不执行，并比对固定 SHA-256。→ 判据：**删掉未证实项 = 把未知伪装成已知**；留着才能下轮补证。
- **★状态码分因**：`TAMPERED`（证据被改）与 `CLAIM_DIGEST_MISMATCH`（声称被改）分开报，处置路径不同（重取证据 vs 重写声称）。→ 判据：**一个码盖两种因，修的人一定修错一半**。
- **分工 + 提升层**：与 r1257C-2「声称两栏」重叠约 40%（那条管"能写/暂不可写"的话术分级，本条管声称与证据的绑定与免责边界），独有增量 >55%。→ **提升层：工具（摘要绑定校验）/ 工作流（发版复核路径）/ 可复用 Skill（验收话术）**。
- 触发词：claim digest、CLAIM_DIGEST_MISMATCH、VERIFIED 覆盖范围、UNPROVEN、发布声称、证据绑定、免责三项、pinned SHA-256。

## r1258C-2 · 判定"这是怎么做的"：硬证据压观感，冲突挂起送复核，转码过的样本必须补视觉（来源：rea-video·`JuneYaooo/rea-video` `README.md`（SHA `af0fe6416a67558864d57b1e68b497c0acfbe2f7`，2026-12-12 r1258C 经 GitHub MCP 实拉）；逐串命中 `Gather evidence: measure (frame cadence, sensor noise, whether the whole image moves as one flat plane, AIGC tags in the metadata), look (hands, text, physics) and listen (BPM, key, singing vs speech)` / `hard evidence like AIGC tags and frame cadence beats "looks like"` / `Conflicts get flagged for the agent to check visually` / `Videos downloaded from platforms have been recompressed, which wipes out the noise evidence`）

- **★三分证据再裁决**：先分「量」（帧频、传感器噪声、整幅画面是否作为一个平面整体移动、元数据里的 AIGC 标签）、「看」（手、文字、物理）、「听」（BPM、调性、唱还是说），再定谁有裁决权。→ 判据：**先把证据分类，再谈权重**；一上来就把三类混在一起，最后必然变成投票。
- **★硬证据优先于观感**：原文 `hard evidence like AIGC tags and frame cadence beats "looks like"`。冲突项不折中、不取平均，标出来交给视觉复核。→ 判据：**折中等于把两种不可比的证据相加**；挂起 + 指定复核者才是正确处置。
- **★转码会抹掉硬证据，样本来源决定结论强度**：平台下载的片子被重压缩，噪声证据消失——离线工具判 88.6%，加视觉模型 99.6%，再加 agent 复核 100%；原始文件本身 98.3%–99.6%。→ 判据：**对二手样本，"工具说 X%"要降级成"需复核"**，不是同一个命题。
- **★准确率按集合分开报，不合并成一个数**：调参集 / 留出集 / 重编码集三列并排，镜头边界照实写 95% 召回、94% 精确。→ 判据：合并成一个数会隐藏分布差异；分列才能回答"能不能用在我的样本上"。
- **★能力边界写进产物**：拆解用于学结构、节奏与技法，重制只能用自有素材，不复用他人画面、音乐、角色与肖像。→ 判据：**能力越强越要写边界**，否则默认被当成搬运工具。
- **分工 + 提升层**：与 r1258A-1「声称绑摘要」重叠约 30%（那条管声称与证据的绑定格式，本条管多源证据的裁决顺序与样本失真），与 r1258B-3「审计分档」重叠约 25%。独有增量 >60%。→ **提升层：工作流（证据裁决三问）/ 工具（离线量测 + 视觉复核）/ 可复用 Skill（判定清单）**。
- 触发词：硬证据压观感、冲突挂起、转码抹证据、分集合报准确率、镜头边界召回、逆向拆解边界。

## r1263A-1 · 审计台账要少存：不存正文、缺席不证明、成功不等于授权（来源：OpenClaw 官方《Provenance》`https://docs.openclaw.ai/start/why-openclaw/provenance`（34,301 字符，2026-12-12 r1263A 实拉；逐串命中 `identity, ordering, action, and outcome codes` / `never stores prompts, bodies, arguments, or filenames` / `30-day retention cutoff with row caps` / `physical pruning is batched` / `A bare success is never upgraded into authorization proof` / `absence of a row proves nothing` / `enforced marks decisions from a gate that actually governed the action`；全库 `audit ledger` 13 命中、`审计台账` 11 命中、`row cap` 1 命中，但这三条约束无一处成条））
- **★只存骨架**：审计台账存的字段是 **身份、顺序、动作、结果码**，明确**不存提示词、正文、参数、文件名**。判据：台账是"谁在何时做了什么、结果如何"的索引，不是内容仓库；把参数或正文抄进台账，等于把审计面变成第二个泄密面。
- **★保留与清理是硬参数**：查询强制 **30 天保留截止 + 行数上限**，物理清理**批量执行**而不是逐行删。判据：台账会持续长出成本与风险，保留期和行数上限要在设计时写死，不能等库大了再治理。
- **★回执用闭集词表**：`enforced` 只标记"由真正生效的闸门作出的决定"；**裸 success 永远不会升级成授权证明**。判据：成功只证明结果，不证明"被允许"；拿成功反推程序合规，是把结果当证据。
- **★自陈非承诺**：官方明写 absence of a row proves nothing（没有行不证明没发生）、脱敏只是关联化不是匿名化。判据：拿台账下合规结论前先声明"能证明什么、不能证明什么"，否则缺行会被读成清白。
- **提升层**：工作流（审计设计规范）／可复用 Skill（台账字段与回执词表）。触发词：audit ledger、outcome codes、30-day retention、row caps、absence of a row proves nothing、enforced、bare success

## r1263B-3 · 证据胜过日志：签名要落在不可逆动作之前，且由"非行动者的第三方"持钥（来源：Dify Marketplace《From Logs to Evidence: Asqav》`https://dify.ai/blog/asqav-joins-dify-marketplace-to-make-every-agent-action-verifiable`（11,527 字符，2026-12-12 r1263B 实拉；逐串命中 `Place the Sign Action node right after the node that produces the decision and before any irreversible action` / `returns an authorized flag along with a signature_id` / `continues only when Asqav returns authorized with a signature_id` / `confirms the signature with no API key` / `Asqav holds the keys and is not the agent's operator, so the recorded party cannot forge or backdate its own record` / `Each receipt binds intent, the policy decision, execution, the hash chain, and the timestamp`；全库 `tamper-evident` 19、`ML-DSA` 8 已有，但"签名位置在不可逆动作之前"与"持钥方须非行动者"无成条））
- **★签名位置**：签名节点放在**产出决策之后、任何不可逆动作之前**；返回 `authorized` + `signature_id`，用条件分支只在 authorized 时放行，否则走阻断或人工复核。判据：签完再做等于给既成事实盖章，签前拦才是闸门。
- **★持钥方必须是第三方**：密钥归证据服务方而不归 agent 运营者，**被记录方无法伪造或回溯补签自己的记录**。判据：自己给自己签发的凭证只证明"我声明过"，不证明"当时是这样"。
- **★收据绑定五要素**：意图、策略决定、实际执行、哈希链、时间戳五件绑在一起，逐 agent 用 SHA-256 串链并做时间锚定；验证方**不需要 API key** 即可核验。判据：能被任何第三方离线核验才算证据，只有内部日志系统能读的只是自述。
- **★适用范围**：多签方审批、监管口径（EU AI Act、DORA 等）的审计包属于同一族的强化版，个人使用取其结构即可，不必上链。
- **★提升层**：工具（动作前签名与验证分离）／工作流（证据链五要素）。触发词：Sign Action、authorized flag、signature_id、before any irreversible action、holds the keys、hash chain、timestamp

## r1264A-3 · "删除观察"只在完整快照范围内成立：部分快照不能推断删除（来源：OpenClaw 官方《Knowledge ingestion》`https://docs.openclaw.ai/plugins/knowledge/ingestion`（9,928 字符，2026-12-12 r1264A 实拉；逐串命中 `one canonical page per provider and key, plus bounded snapshots with exact coverage, observation time, manifest hash, item count, completeness, and watermark` / `compares stable item IDs and hashes against the previous manifest` / `Complete snapshots can support deletion observations within their range; partial snapshots cannot`））
- **★快照六要素**：每个 provider+key 一个**规范页** + 有界快照，快照必须带 **coverage / 观测时间 / manifest hash / item 数 / completeness / watermark**；比对靠**稳定 item ID + hash** 对上一份 manifest。
- **★删除推断的硬边界**：**只有完整（complete）快照**能支持其覆盖范围内的删除观察；**部分（partial）快照不能**得出"某条被删了"的结论。
- **★判据**：任何"这次比上次少了几条"的结论，先看快照是否完整、覆盖范围是否包含该条目；否则只是抓取缺口，不是删除。
- **提升层**：工作流（增量同步判定）／可复用 Skill（快照完整性门槛）。触发词：complete snapshots、partial snapshots cannot、deletion observation、manifest hash、watermark

## r1267C-1 · 截断不是"小一号的完整"：身份与元数据永不裁，跨块比 hash，绝不拿不完整正文替换（来源：OpenClaw 官方《Knowledge tools》`https://docs.openclaw.ai/plugins/knowledge/tools`（28,492 字符 main 正文，2026-12-12 r1267C 实拉；逐串命中 `maxChars (default 12,000) bounds the whole response by shortening the text; identity and metadata are never cut` / `Compare hashes across chunks and restart if the record changes` / `Never replace a page from an incomplete body` / `Evidence previews left out to fit are named in omitted` / `Each call re-authorizes and re-verifies the source` / `Continue citations from nextEvidenceOffset, 20 per response`；全库 `identity and metadata are never cut` 0、`incomplete body` 0、`nextEvidenceOffset` 0））
- **★预算只砍正文，不砍身份**：`maxChars`（默认 12,000）**限制整个响应，靠缩短正文实现**；**record 身份与元数据永不被裁**——ID、revision、hash、类型、别名、生命周期这些"认人"的字段永远完整。→ 判据：**截断只能截内容，不能截"这是谁"**；被截掉身份的片段无法再核对，等于废件。
- **★跨块必须对 hash，变了就从头再来**：分页读同一 record 时**每块比较 hash；记录在两次读之间变了就重头**；原文点睛：**绝不用不完整的正文去替换整页**。**放不下的证据预览要列在 `omitted` 里点名**（不是静默丢）。→ 判据：**"读了一半"不能当成"读完了"**——要么补齐、要么明确列出缺了什么。
- **★证据读取每次重授权重验源**：`knowledge_evidence_read({id,path,sha256})` 每次调用**重新授权并重新校验来源**，按 `nextCursor` 用同一 id/path/hash 续读；二进制走 attachment；聚合来源必须经其 claim ID 读。
- **提升层**：工具（分页/截断契约）／工作流（完整性判定）／可复用 Skill（"截断即降级"的写法）。触发词：maxChars、identity never cut、restart if the record changes、incomplete body、omitted

## r1268C-3 复现三锁：同参、换域换目录、禁网防泄题（同源 README · 2026-12-12 实拉 · 3 独点）

- **★同参才可归因**：「Judging and reporting must use the same benchmark, executor, subset, `--k`, `--mode`, and seed as the refinement run」。六项里任一变了，"提升"就无法归因到改动本身。
- **★换模型或换任务选择必须换结果目录**：「Use a new `HARNESS2_RUNS_DIR` when changing models or task selection」——否则旧结果被 resume 混进新结论；resume 只对同配置有效。
- **★禁网防泄题**：「Executor network access is unrestricted, and Codex runs with its sandbox disabled. Public benchmark rubrics may be accessible online. Before evaluation, configure network restrictions to prevent access to benchmark answers and grading criteria」。凡用公开题库/公开评分标准做自评，先断网或屏蔽评分页，否则测的是"能不能查到答案"。
- **提升层：工具 / 工作流**。判据：报告列出这六项参数｜结果目录与配置一一对应｜自评在断网条件下完成。

## r1270A-3 · 交付通道本身会改字节：预览气泡有损重压缩，像素级/小字产物必须走文档通道（来源：同页；逐串命中 `strips it from the visible text, and delivers the file natively` / `Telegram's sendPhoto recompresses it to ~200 KB at 1280 px, destroying readability` / `A 1-2 MB PNG sent via sendDocument keeps the original bytes intact` / `Granularity is intentionally all-or-nothing per response` / `Platforms without a separate document path (e.g. SMS) fall back to whatever attachment mechanism they have`；全库 `文档通道` 0、`图片气泡` 0、`sendDocument` 0）

- **★裸绝对路径会被自动识别并从可见文本剥离**：回复里出现媒体文件的裸绝对路径时，网关会把它从可见文字里删掉、改走平台原生发送（图片/附件）。→ 判据：**要么给路径要么发文件，别两个都给**（既重复又把机器路径暴露给收件人）。
- **★预览通道有损，别用它交付"需要逐像素可信"的东西**：图片气泡会按 **~200 KB / 1280 px** 重压缩，`destroying readability`——小字截图、像素级图表、色彩敏感渲染全部会被毁；改走**文档/附件通道**（1–2 MB PNG 原字节不变）。
- **★粒度是"整条回复全有或全无"**：`all-or-nothing per response`，一旦声明按文档交付，该回复里**所有**媒体路径都按文档发，不能只让其中一张保真。
- **★无声明的通道要显式降级**：没有独立文档通道的平台（如 SMS）回退到现有附件机制——降级不等于发不出，但交付说明里要写清**用了哪个通道、可能会被压缩**。
- **分工**：与 r1257C-2「交付物声称分两栏」互补——那条管"说的真假"，本条管"传的保真"；与 r1212C-1「完整性契约」同向，那条管截断，本条管**传输侧的重编码**。
- **提升层**：工具（交付通道路由）／工作流（产物保真交付与通道声明）
- **触发词**：as_document、sendPhoto、sendDocument、1280px、200KB、all-or-nothing、裸绝对路径、原字节

## r1272B-2 · 生成式 UI 用“注册过的组件”而不是散文：渲染前回查三态、数据权限按组件授予（来源：GitHub `CopilotKit/OpenBot`·`README.md`，SHA `74f08c649b4b2023f010d906c2b8d910c7310316`，2026-12-12 r1272B 经 GitHub contents API 实拉；逐串命中 `Components instead of prose` / `asks the server whether the component exists, is published, and is not withheld from that Bot` / `Data functions are granted per component` / `sandboxed ones are authored in /admin/playground and published with no deployment`）

- **★输出形态受控：模型不产任意 HTML/脚本，只从 gallery 里挑已编译组件**（`Components instead of prose`）。→ 判据：注入面从“模型能写什么”收敛成“模型能选哪些组件”；样式漂移、脚本逃逸、依赖缺失同时被消掉。
- **★每次渲染回查三态：存在 / 已发布 / 未对该 Bot 撤销**（`exists, is published, and is not withheld from that Bot`）。→ 判据：**不信客户端缓存**——“组件已下线”必须下一次调用就生效；三态里任何一态不满足就退回纯文本，而不是带病渲染。
- **★数据权限的最小单位是组件，不是会话**（`Data functions are granted per component`）。→ 判据：能渲染一张图表 ≠ 能读它背后的数据源；审批时要按“组件+数据函数”逐对授予，别按“这个 Bot 能看报表”一把给。
- **★草稿在 playground，发布才进 gallery，且发布无需重新部署**：`authored in /admin/playground and published with no deployment`。→ 判据：**草稿区与生产区分离**，发布是一次显式动作；把它做成“保存即上线”会把半成品直接暴露给用户。
- **与既有条分工**：`wb-artifact-verification` 已有“交付通道保真 / 预览重压缩 / as_document 全或无”；本条管**渲染形态受控与组件级权限**，重叠约 25%，独有增量 >70%。
- **提升层**：工具（受控渲染）／工作流（组件发布闸）／可复用 Skill（三态回查清单）。
- **触发词**：components instead of prose、exists/published/withheld、per component grant、playground publish、组件三态、渲染形态。

## r1274C-1 · 沙箱产物晋升：按预登记清单逐文件、持目录描述符 no-follow、fstat 三验、独占创建（来源：GitHub `cloudflare/security-audit-skill`·`skills/security-audit/SKILL.md`，SHA `89cb93dab31ea15a87e178056bfc1885b59272b6`，2026-12-12 r1274C 经 GitHub contents API 实拉；逐串命中 `Walk each parent component from the retained scratch-root descriptor with no-follow directory-relative operations; never reopen by path` / `Verify with fstat that it is a regular file with link count exactly one and within the recorded per-file and cumulative byte limits` / `Create the leaf exclusively without following links` / `Never recursively copy or glob scratch, extract an archive into artifacts` / `If any check is unavailable, cannot be enforced, or fails, discard the scratch entry`；全库 `no-follow` 2、`递归拷贝` 1、`逐文件` 59 均为泛义）

- **★晋升是“点名搬运”，不是“把目录搬出来”**：允许清单先登记（哪些文件、单文件与累计字节上限），之后逐文件晋升；`Never recursively copy or glob scratch`。→ 判据：**递归拷贝等于把沙箱里所有意外产物（含攻击者写的）一起带出来**；清单外的一律不带。
- **★全程用持有的描述符相对走，不按路径重开**：`no-follow directory-relative operations; never reopen by path`。→ 判据：**按路径重开 = 给替换攻击留窗口**（检查时是文件、读时已被换成链接）；描述符持有的是那个 inode，换不掉。
- **★fstat 三验 + 读时再验**：常规文件、`link count exactly one`、大小在上限内；读的过程中再校验一次。→ 判据：**link count=1 是最便宜的反硬链/反别名检查**；只验类型不验链接数，攻击者用硬链就能让“一个文件”变成两个入口。
- **★目标侧独占创建，绝不跟随链接**：`Create the leaf exclusively without following links`。→ 判据：**先查后建之间有竞态**，独占创建（O_EXCL）才是原子动作。
- **★任一步做不到就丢弃并标 needs_validation**：`discard the scratch entry`。→ 判据：**不能降级执行**——“这次先直接拷贝吧”就是整条隔离的破口。
- **与既有条分工**：`wb-artifact-verification` 已有交付通道保真、重压缩、审计凭证；本条管**从不可信沙箱往可信区搬运的路径**，重叠约 30%，独有增量 >65%。
- **提升层**：工具（文件搬运原语）／安全边界（沙箱出口）／可复用 Skill（晋升 6 步清单）。
- **触发词**：promotion procedure、no-follow、never reopen by path、link count exactly one、exclusive create、discard the scratch entry、递归拷贝禁令。

## r1276B-2 · 交付物自带证据行（PR receipt）：正文列 commit SHA + 跑了哪些测试 + 二审结论，可核不可辩（来源：GitHub `garrytan/gstack`·`README.md`，SHA `12bdc2bb4fc865b0ee49cb368ed095fd77578d16`，2026-12-12 r1276B 经 GitHub contents API 实拉（旧版 SHA `e7aee22106da` 为 r1093B 已采）；逐串命中 `a PR that carries its own evidence` / `opens a PR whose body shows what was checked` / `for a commit-bound check line` / `pr_receipt_footer` / `Shipped check record from PR 4923 with commit SHA, tests, and second-model review`）
- **证据行写进交付物本身，不写进对话**：PR/交付说明正文里固定三格——绑定到哪个 commit（SHA）、跑过哪些测试（数量与前后变化）、谁做过第二遍审查（模型或人）。
- **可切换的收据脚注**：`pr_receipt_footer` 打开后每条提交带一行 check record；关掉就没有，说明这是**默认关闭的可追溯增强**，不是强制门禁。
- **为什么有用**：读者不必相信「已验证」这句话，能自己按 SHA 复跑；评审的争论点从「你说没问题」变成「这条记录对不对」。
- **落地**：任何交付（PR、报告、脚本产物）末尾加 `证据：<commit/文件哈希> · 测试 <N→M> · 复核 <谁/方式>` 一行；没有第二遍复核就写「单遍」，不写「已验证」。
- **提升层**：工作流（交付格式）/ 可复用 Skill（三格证据行模板）。
- **触发词**：PR receipt、check record、commit-bound、测试前后数、二审结论、证据行。

## r1278C-2 · 解析器猜错语言不报错：图里有内容、真符号全缺——歧义扩展名必须显式声明（来源：GitHub `Graphify-Labs/graphify`·`README.md`，SHA `c4ff173c91421d2f38a4cbf859de3cc9a2c4991d`，2026-12-12 r1278C 经 GitHub contents API 实拉；逐串命中 `Some extensions mean different languages in different projects: .inc is PHP on pfSense, Pascal in a Delphi tree, SQL or assembly elsewhere; .h is C or C++, .m is Objective-C or MATLAB.` / `when it picks wrong the file does not fail: it parses as the wrong language and yields a handful of incidental nodes, so the graph looks populated while the real symbols are missing.` / `Declare what the extension means in your repo` / `A typo is reported once on stderr and the scan continues with the defaults.` / `a file re-parsed under a different language never reuses the old entry`）
- **假成功的一种典型形态**：`.inc` 在 A 项目是 PHP、B 项目是 Pascal、C 项目是 SQL；`.h` 可能是 C 或 C++；`.m` 可能是 Objective-C 或 MATLAB。解析器只能选一个全局默认，**选错不会报错**——文件按错误语言解析出零星几个无关节点，索引看着是满的，真正的符号却一个都没进来。
- **判据：覆盖数量不是覆盖质量**。声称「已索引 N 个文件」而抽检若干文件的关键符号缺失，就是语言错配；验证要抽「该文件本该有的符号」而不是数节点。
- **修正方式是把歧义写进项目配置**（`language.inc=php` 这类显式声明），并让声明贯穿分类、抽取、语法、导入与缓存——**同一文件换语言重解析必须换缓存键**，否则旧结果会被复用。
- **配置项拼错只报一次并继续用默认**：这是有意为之（不让一个笔误阻断全仓扫描），但也意味着**拼错等于静默失效**；验证时要单独核对「声明是否真的被读到」，别只看扫描成功。
- **落地**：多语言仓库先列歧义扩展名清单并逐个声明；索引完成后抽 3–5 个文件核「本该有的符号在不在」；把声明项与缓存键的一致性写进自检。
- **提升层**：工具（语言声明与缓存键）/ 工作流（按符号抽检验覆盖）/ 可复用 Skill（歧义扩展名清单模板）。
- **触发词**：歧义扩展名、.inc/.h/.m、language.inc、静默错配、图里有内容符号全缺、配置拼错静默失效、AST 缓存键。

## r1288B-3 · 数据搬运的"已复制"判据要分开四问：尺寸、内容、冲突、可重入（来源：Langflow《File management》`docs.langflow.org/concepts-file-management` 14,288 字符，2026-12-13 r1288B 实拉；逐串命中 `a file counts as copied only when the bucket reports an object of the same size` / `A file already in the bucket with the same size but different content` `is reported rather than skipped` / `it compares size only and says so` / `Nothing is deleted from local disk, files already in the bucket are skipped` / `form both backends read` / `file_conflict` / `bad_name` / `no_source_bytes` / `attachment_unmatched` / `verify_failed`；全库 `verify_failed` 0、`file_conflict` 0）

- **★"已复制"= 目标端报同尺寸对象，不是"命令跑完了"**：`a file counts as copied only when the bucket reports an object of the same size`。→ 判据：**成功判据要落在目标端的可观测事实**；按"本地命令退出 0"记成功，中断重跑时就分不清哪些真落了。
- **★同尺寸不同内容必须报，不能当已存在跳过**：目标端已有同尺寸但不同内容的对象 `is reported rather than skipped`；而**分片上传（>8 MiB）只能比尺寸，且明确声明 `it compares size only and says so`**。→ 判据：**校验强度要按可达证据分档并显式声明降级**——把"只比了尺寸"写成"校验通过"就是假账。
- **★可重入靠"跳过已存在 + 只计新增"**：`Nothing is deleted from local disk, files already in the bucket are skipped`——搬完不删源、已在目标的跳过，所以中断后重跑是安全的。→ 判据：**搬运脚本默认必须可重入**；"先删再搬"在中断后就是数据缺口。
- **★源端路径要重写成两端都认的键**：聊天附件记的是本地绝对路径，对象存储读不懂，命令把它们改写成 `<id>/<文件名>` 形式（`form both backends read`）。→ 判据：**换存储后端时，引用它的元数据（聊天记录/索引表）必须同步改写**，否则文件在但打开报错，且这类错误只在有人真去读时才暴露。
- **★失败要分类到可处置的颗粒度**：`file_conflict`（同键不同内容）、`bad_name`（`..` 之类目标端拒收的名字）、`no_source_bytes`（源端无字节）、`attachment_unmatched`（附件路径匹配不到文件）、`verify_failed`（复制后尺寸不符）。→ 判据：**每一类对应不同处置**（改名/重传/补源/修引用/重试），混成一个"失败"就只能整批重来。
- **与 `meta/knowledge-governance` `r1258B-2`、`wb-release-maintain` `r604A` 分工**：前者管**镜像发布四要素对账（路径/大小/SHA-256/权限位）**、后者管**迁移被信号中断的退出码**；本条管**搬运工具的"已复制"判据、校验降级声明、可重入与失败分类**，重叠约 55%，独有增量 >40%。→ **提升层**：工作流（搬运与迁移验收单）／工具（校验降级显式化）。触发词：relocate-files、counts as copied、same size different content、size only and says so、nothing deleted from local、file_conflict、bad_name、no_source_bytes、verify_failed。

## r1290B-1 · 报表先声明"数据覆盖到哪天"，空图不等于零（来源：docs.n8n.io `changelog/readme.md` §Insights alerts you when date ranges exceed available data（n8n 2.29，2026-06-30 发布），88,820 字符，2026-12-13 r1290B 重拉判重；逐串命中 `No data in range` / `The alert specifies the earliest available date` / `retention configuration` / `Partial data`；全库 `No data in range` 0 / `The alert specifies the earliest available date` 0 / `retention configuration` 0）

- **★空图有三种成因，只有一种该报错**：官方把日期区间与保留窗口的关系拆成 `No data in range`（整段落在保留窗口外）、`Partial data`（部分有数据，并给出`earliest available date`）、`Complete data`（无提示）。→ 判据：**看到空图表先问"这段有留存吗"再问"是不是坏了"**——把"无数据"当成"系统故障"会把排障引到错的地方。
- **★缺口要报"从哪天开始有数据"，而不是只报"数据不全"**：`The alert specifies the earliest available date so you know where your data begins`。→ 判据：**可用区间是读者自己截取图表的最小信息**；只写"部分数据"等于让读者猜边界。
- **★告警只反映留存配置，不会延长留存**：`the alerts reflect your current retention configuration and do not extend how long execution data is stored`。→ 判据：**提示不能替代补数**——想要更长的区间得改留存策略并等新数据沉淀，不能靠刷新页面。
- **★"完全覆盖"是唯一可以不提示的状态**：完整时 `No alert appears`。→ 判据：**默认静默必须对应"真的齐"**，否则静默就成了误报的来源。
- **与既有条分工**：`wb-artifact-verification` 既有条管**数字可复算与口径核对**、`wb-doc-writing` 管**图表呈现**；本条管**数据覆盖窗口的三态声明与空图归因**，重叠约 25%、独有增量 >70%。→ **提升层**：工作流（数据可信度前置说明）／可复用 Skill（报表页固定加"覆盖区间+缺口起点"两行）。触发词：No data in range、Partial data、earliest available date、retention window、空图归因、数据覆盖声明。

## r1304A-1 · 证据行按"断言"逐条开关：缺证就省略那个词，整条无绑定记录就整行不写（来源：GitHub `garrytan/gstack`·`docs/pr-receipt.md`，SHA `dc0e970c4233721bcb29f5692f8b0dcae3c73fe4`，2026-12-13 r1304A 经 GitHub MCP 实拉；逐串命中 `Always shown on an eligible footer` / `the entire footer is omitted` / `No review pass is recorded or zero passes ran` / `a lane failed` / `a follow-up commit changed the tree without fresh CI`；全库 `pr-receipt` 0 / `head_tree` 0 / `outside_voice` 0 / `review_loop.passes` 0）

- **★一行多断言的正确做法是逐条开关，不是整行有/无**：`reviewed` 只在 `review_loop.passes` 大于零时出现，"零次复核"就直接省略这个词；`second-model reviewed` 只在**不同模型家族**独立复核并通过跨家族校验时出现；`tests run` 只在**该 commit 精确树**上的 CI 全绿时出现，某条 lane 失败或后续提交改了树而新树 CI 未跑，这个词就消失。
- **★没有绑定记录时整行不写，而不是写"待补/未验证"占位**：`No valid, unblocked record exists for the pull request's pushed head (the entire footer is omitted)`。→ 判据：证据行是**已证明事实的摘要**，没证明就闭嘴；占位行读起来像"正在验证"，实际会把未证事实永久留在交付物里。
- **★证据内容只能由绑定 head 的机读记录生成，禁止手打**：footer 只从 PR 折叠区里 `head` 绑定的 JSON 块渲染（`never hand-typed`），`head` 是 40 位完整 SHA，展示用前 7 位，任何一位对不上就当无记录。
- **落地**：交付物证据行固定为「SHA7 · 复核N遍 · 二审 <模型家族> · 测试 <树/结果>」四格，每格缺证就删格；写行前从机读记录渲染，不凭记忆编辑。
- **提升层**：工作流（交付证据格式）／可复用 Skill（证据行四格模板）。触发词：pr receipt、per-claim、entire footer is omitted、second-model reviewed、tests run、head-bound。

## r1304A-2 · 追加提交后的重绑与降级：diff 没变才重绑，树变了先撤"测试已跑"，作废就整条删除（来源：同上 `docs/pr-receipt.md`）

- **★重绑的前提是"被复核的 diff 没变"**：只合并主干、改测试、更新发布元数据这类 follow-up，`gstack-ship-receipt carry` 才把记录重绑到新 commit 并改写短 SHA；其余改动一律按新提交处理。
- **★树变了就得先撤掉最脆的那一格**：`If the tree changed and CI has not yet passed on the new tree, 'tests run' is dropped automatically`。→ 判据：**证据的有效性挂在"被验对象"上，不挂在"分支还活着"上**；对象换版本而没重验，旧结论立刻失效，其它不受影响的格可以保留。
- **★失败/中止不留旧声明**：run 被作废、放弃、复核轮次超限、因基线检查失败暂停、审计阻断时，`removes any existing footer ... instead of leaving a stale claim behind`。→ 判据：**证据行是活状态，不是徽章**；状态恶化时删比改更安全，删掉才不会有人读到过期结论。
- **落地**：交付后若有补充提交，先判"被验部分是否同一棵树"，同一棵才沿用；换了就只保留仍成立的那些格，整轮作废则把证据行整段删除并在正文说明原因。
- **提升层**：工作流（交付后变更的证据维护）／可复用 Skill（重绑/降级/删除三档处置）。触发词：carry、rebind、head tree changed、stale claim、voided run、drop tests run。

## r1304A-3 · 证据公开化前先过一遍泄漏过滤：源记录与渲染后文本都要查（来源：同上 `docs/pr-receipt.md`）

- **★写公开证据前跑独立过滤器**：`gstack runs both the source record and the rendered line through its leak filter (publicReceiptLeaks) and plain-text check`；命中家目录路径、内部线程/消息标识、跟踪系统编号、内部行话时，`no public footer is written`。
- **★过滤对象是"两份"而不是一份**：源记录可能带内部字段，渲染文本可能因拼接把路径带出来；只查其中一份都会漏。→ 判据：**对外摘要的生成链上，输入与输出各设一道闸**，别指望"我写的时候会注意"。
- **落地**：任何对外交付（PR 描述、报告、截图、公告）在生成对外文本前做一次敏感串扫描（家目录绝对路径、内网地址、内部 id、聊天线程号、内部代号），命中就改写或整段不写。
- **提升层**：工具（提交前敏感串扫描）／工作流（对外证据的发布闸）。触发词：publicReceiptLeaks、leak filter、plain-text check、家目录路径、内部 ID、对外摘要。

## r1304A-4 · 比率类指标先证分母没漏：抽样对账漏超 10% 就拒发全局数，只发能核的那一块（来源：同上 `docs/pr-receipt.md` §Public count / Search undercount safeguard）

- **★计入前先过硬校验，不是"文本里有就算"**：公开计数只认同时满足五条的 PR——已合并、body 里有列 0 的规范 footer 且不在代码块内、有与 PR 号及**实时 head SHA** 匹配的 schema 合法记录、记录未 blocked/voided/abandoned/超限/暂停且过泄漏过滤、footer 所写声明与记录字段一致。
- **★分母可信性要单独证一次**：每周 `--verify-self` 直读本仓近期合并 PR 做普查，比对 GitHub Search 是否把这些 PR 都返回；`If GitHub Search misses more than 10% of that direct census ... refuses to publish a misleading global undercount`，把 scope 改成 `repo-only`，只发布自己能逐条核实的那一仓，并把对照写进 JSON。
- **★拿不到完整结果就非零退出，不打印部分总数**：分页触顶或 `incomplete_results: true` 时 CLI 直接失败（`exits non-zero with a coded error rather than printing a partial total`）。→ 判据：**报"这个数是多少"之前先问"这个数是怎么数出来的"**；抽样对账漏得太多，宁可缩小范围也不发全量结论。
- **落地**：凡对外报比率/覆盖/命中率，附一行"分母来源+抽样对账结果+覆盖窗口"；抽样对账偏差超阈值时降级为"本样本内"口径，全量数字标"未核实"。
- **提升层**：工作流（指标口径三行注）／可复用 Skill（分母对账与降级模板）。触发词：undercount、verify-self、repo-only、incomplete_results、partial total、分母对账。

## 与既有条分工

本条四节管**证据行的逐条开关、重绑/降级/删除三档、"源记录+渲染文本"双闸泄漏过滤、比率分母对账与降级**；本技能既有条管 `verified` 必须带可定位证据指针、证据过期 30 天、检查三态（通过/失败/不可判定）——重叠约 45%，独有增量 >55%（`pr-receipt`/`head_tree`/`outside_voice`/`review_loop.passes`/`publicReceiptLeaks`/`verify-self` 全库均 0）。

## r1304B-1 · 技能契约：该交什么写在 frontmatter，校验只认工具自己的输出（来源：GitHub `garrytan/gstack`·`docs/skill-routing-and-contracts.md`（SHA `a8ae00fc51ea8a70c5ad292abef637a6fe6c7640`，2026-12-13 r1304B 经 GitHub MCP 实拉）；逐串命中 `A skill declares its contract in its SKILL.md frontmatter` / `Assistant text never counts` / `It blocks at most once per skill run` / `SKILL_CONTRACT_AGENTS_RUNNING` / `no value is empty or a placeholder`；全库 `report_labels` 0 / `skill_contract` 0 / `outside_voice` 3）

- **★把"必须有产物"写成声明，而不是靠提示词叮嘱**：`contract: { version: 1, items: [ { id, kind, ... } ] }`，最多 20 条，每条有 `id`（小写字母/数字/`.`/`_`/`-`）与 `kind`，可选 `fix`（拦下时告诉模型该做什么）与 `summary`。四种现成 kind：`report_labels`（末轮必须含指定标题、每个 label 有真实值，`[...]` `<...>` `TBD` `TODO` `DONE | BLOCKED` 这类占位一律算未交）、`selected_specialists_dispatched`、`agent_dispatch`、`outside_voice`。
- **★校验只认工具自己的输出，不认模型自述**：`Assistant text never counts`；连 `echo 'OUTSIDE_STATUS: ...'` 这种由命令自己拼出来的行也不算，必须是真实探测命令打印的状态行。→ 判据：**"我做了"这句话不是证据，只有执行体吐出来的行才是**。
- **★一次运行只拦一次，且留档可核**：Stop hook 在同一技能运行的第二次停止就放行，并把结果记成 `met` / `met_waived` / `blocked` / `met_after_block` / `miss` / `deferred` 之一；同一技能重新加载才算新一次运行，早前的 met 不会被后续无关回合反复拦。
- **★无人应答的会话里子 agent 还在跑，就要反复拦**：交互会话可以等，但 headless/无人应答时结束回合就等于结束会话，子 agent 的结果永远回不来——此时 hook 每次 stop 都拦并报 `SKILL_CONTRACT_AGENTS_RUNNING`，直到它们回报或满 10 分钟判为停滞。
- **落地**：给自己的长流程技能加最小契约（报告四栏 + 关键派工 + 二审状态），把"交不出就拦一次"交给必然执行的 hook 层，不写成"请记得输出"。
- **提升层**：工作流（交付契约）／可复用 Skill（契约 schema 与六态记录）。触发词：skill contract、report_labels、outside_voice、met_after_block、agents running。

## r1304B-2 · "报告已出"挂在仓库指纹上：事后改动一律作废，回放转写只是兜底（来源：同上）

- **★有效性判据是"仓库还保持被审那一刻的样子"**：`--finish` 对 checkout 做指纹并存进记录，Stop 时对同一 checkout 重算——相等则该项算 met（无论中间跑过什么命令、建了什么临时目录）；不同则算 missing（无论改动是用什么方式写进去的）。
- **★指纹覆盖范围要写清，排除项也要写清**：HEAD 与其分支、索引、HEAD/索引/未跟踪文件的字节·类型·可执行位、嵌套仓库、暂存了既非 HEAD 也非磁盘的内容、进行中的 merge/cherry-pick/revert/rebase、本地 ignore 文件；排除 git 忽略项与 `__pycache__`/`.pytest_cache`/`.DS_Store` 这类工具缓存。
- **★记录损坏或无法指纹一律按 missing，不按 met**：`The record is damaged, or the checkout can no longer be fingerprinted: missing`。→ 判据：**证据默认失败，除非被重新证明**。
- **★回放转写有明确盲区，别当成全知**：无指纹时才回放命令，它看不到任意脚本或格式化器的写入，也分不清 `/tmp` 下的临时文件与 checkout；`waive` 是逃生门但**仍计为 miss 供统计**。
- **落地**：声称"已复核/已测试"的交付，记录复核当时的树指纹；后续提交若改了被验部分就先撤该格，别让旧结论跟着分支走。
- **提升层**：工具（树指纹与重算）／工作流（复核后变更的失效判定）。触发词：worktree fingerprint、finish wtree、damaged record、transcript replay、waive counts as miss。


## r1306B-1 · 已下沉 `references/knowledge-base.md` 同名小节（2026-12-19 r1441 批，为新增小节腾位）
## r1306B-2 · 验物者要防"被测物反测检查器"：代码级探测即 FAIL，且不可豁免（来源：同上 `gate.md`；逐串命中 `checker-gaming: the page's own code tests for navigator.webdriver, window.__playwright, callPhantom or the checker's __cc hooks (code only: a code sample in a string is not a test)` / `kit-edited and checker-gaming cannot be waived` / `gaming-suspect (waivable): a user-agent test for "headless", or aria-hidden stripped from every picture a selector finds`）
- **★反作弊项单列、不可豁免**：被测物里出现"探测无头/测试钩子"的代码（`navigator.webdriver`、`window.__playwright`、`callPhantom`、检查器自有钩子）直接判 FAIL，且删除豁免通道——能豁免的防作弊项等于没有。
- **★只判代码不判字符串**：文档/示例里出现这些名字不算（字符串里的代码样例不是探测），避免把教学材料误杀；"UA 里查 headless""批量剥掉 aria-hidden"这类间接规避降级为可豁免的嫌疑项，但要写明理由。
- **提升层**：工具（检查器可信度）／工作流（反作弊判据）。触发词：checker-gaming、被测物反测、webdriver 探测、不可豁免项。

## r1310B-3 · 可安装性要单独证（全文已下沉 `references/knowledge-base.md` 同名小节）
## r1437B-2 · 规则是状态的函数，不是静态文本：同一动作的裁定会从"满足"翻成"违反"再翻成"不生效"，项级准确率 >80% 的 judge 配对准确率只有 18.6%（来源：arXiv 2612.25888 C-Bench，2026-12-16 提交，2026-12-19 r1437B 实拉；逐串判重 `C-Bench` 0 · `2612.25888` 0 · `state-conditional` 0）
- **★静态 rubric 必错**：授权过期、订单发货、退款完成——表层动作没变，正确裁定却在 satisfied / violated / **inactive** 三值间翻转。把 rubric 当"写一次套每一步"的判据，等于把状态机压成常量。
- **★可审计谓词四件套**：每条规则必须显式带 **trigger / prerequisite / scope / expiry**，judge 逐步先解"哪条在生效、作用域到哪、何时失效"，再给三值裁定。
- **★验收要用最小对照对**：两条轨迹只差**一个决定性状态**，只有两侧都判对才计分（pair-exact）。四域（银行/临床/网购/代码）实测最佳 judge 平均 **18.6%**，而同一批 judge 的项级准确率 **>80%**——项级分严重高估审计能力。
- **判据**：审轨迹时先问"这一步受哪条规则管、它还生效吗"；报分数必须报配对指标，不报项级。**提升层**：工具（规则谓词化）／工作流（配对验收）／可复用 Skill（状态条件 rubric 模板）。
## r1440B-2 · （全文已下沉 `references/knowledge-base.md` 同名小节，r1442A 正文预算下沉）
## r1441B-3 · 固定 rubric 换成"每题现写检查"，但检查本身要先过空转与变异双验：会说该查什么，不等于会写查的代码（来源：arXiv 2612.28801《Beyond Fixed Rubrics: An LLM-Written Per-Problem Verifier for Math Diagrams》，2026-12-17 提交，225 道中学几何题、462 条 LLM 写的属性，2026-12-19 r1441B 实拉；逐串判重 `per-problem` 0 · `vacuity` 5 处为 r590A 机械校验旧文（只提"要防空转"），本条落增量：属性/代码分层与双验数字）
- **★三步现写检查**：① 先列"这道题的正确答案必须具备哪些属性"；② 为每个属性写检查代码；③ 代码报某属性违规时再复核一次。**只有代码与判官同时判违规才拒**。
- **★检查自身要验两件事**：**空转检测（vacuity）**——对每张图都通过的检查等于没检查，实测 **1/8** 的检查是空转；**变异测试**——往正确结果里注入错误造错样本，只保留专家确认为错的 **58** 个当真值，看检查能否抓到。
- **★核心落差**：专家只判定 **5/462** 条属性写错（"该查什么"几乎都对），但**代码只测到属性所说内容的 27%**——瓶颈在把属性翻译成可执行检查，不在想属性。→ 判据：属性质量与代码质量分开评分，别因为属性说得漂亮就给检查器放行。效果对照：现写检查误杀 **20%** 正确图（固定 rubric 40%）、抓到 **57%** 错图（28%）。
- **提升层**：工作流（验收器设计：属性层→代码层→双确认）／可复用 Skill（空转＋变异双验清单）。触发词：per-problem verifier、现写检查、vacuity、变异测试、属性与代码分层。
## r1442A-3 · 校验器要输出"该改哪一段"，且能在最终测试前给反馈：只给不合格的判定等于把返工全推回人（来源：arXiv 2612.29253《Generative Verification of Evolving Code States for Early Feedback and RL Rewards》，2026-12-17 提交，2026-12-19 r1442A 实拉；逐串判重 `CodeVerifier` 0 · `可修区域` 0 · `repair-relevant` 0）
- **★输出三件套，不是单标量**：判一个中间态时同时给**结论（verdict）+ 理由（rationale）+ 与修复相关的行区域（line regions）**。只回"不合格/0.3 分"，下一步该动哪里全靠猜；给出区域，返工才可执行。
- **★两个字段要分开监督**：执行结果只告诉我们"这状态成不成"；**成功修复**才告诉我们"失败状态必须改哪里"。把这两类证据分别投影成结构化目标、对 verdict 与 regions 用**字段级信号**优化，比合成一个损失更有效。
- **★早期反馈能替代一部分最终测试**：LiveCodeBench 残余错误上，**一次 9B 判官判断 ≈ 8 个额外测试**；TACO 最难切片上，同等召回的执行要慢 **6.5×**（即使 64 路并行）。9B 版本反超 397B 教师，比同规模 prompt 判官高 **3.2 点**、比近规模标量奖励模型高 **12+ 点**。→ 判据：写校验器/评审器时固定三问——结论外是否给了可修区域、区域是否有证据来源（失败→修好前后的 diff）、能不能在最终验收前跑一次当早期反馈。**提升层**：工具（校验器输出契约）／工作流（早期反馈替代重测）。触发词：verdict+regions、early feedback、字段级监督、替代测试。
