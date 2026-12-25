---
name: wb-artifact-verification
description: 用三条独立证据源与故障注入验证生成物（代码/脚本/文件）确实可用且验证器能检出错误，严禁有副作用验证。适用：check 生成结果、确认脚本能跑、验证改动通过。不适用：核实文案/数据来源真伪（转 vi-fact-verification）或仅做 PR 风格评审（转 wb-code-review）。
version: 2.607.4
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
## 空结果必须带“为什么空”：抓取失败不得计成零结果（r1205A-2） · （全文已下沉 references/knowledge-base.md 同名小节，r1504A-1 正文预算下沉）
## 源码合并不等于运行版本：验收要打正在跑的那个制品（r1205B-2）
来源：GitHub `BitterSecurity/Decepticon`·`README.md`（SHA `fa62db1fd2b3a7f7f29e9110c7ac50f7d4e18b76`，2026-12-10 r1205B 实拉）；逐串命中 `A source merge does not update installed images` / `See version history` / `upgrade behavior`
- **合并进主干的代码不会自动进入已安装镜像**：安装时的镜像固定了当时的构建；`git pull`/merge 只改源码树，正在跑的服务仍是旧字节。把它当“已修复”是典型的验错对象。
- **验收对象三选一，必须说清**：源码树、构建产物、正在运行的进程。声称“修好了”时，要给出后两者的证据（构建 ID / 镜像 digest / 运行中 `/version` 返回），不能只给 commit。
- **升级是显式动作**：重建镜像/重装包/重启服务是三步；只做其中一步会出现“新代码旧进程”或“旧镜像新配置”。版本历史与升级说明是独立于源码的第二个账本。
- → 判据：**先问“我验的是哪一层”，再拿该层的版本标识**；拿不到运行中版本时，只能报“源码已改，运行态未证”。
- **提升层**：工作流（部署验收分层）/ 工具（版本端点与镜像 digest）/ 可复用 Skill（运行态验收单）。
## Agentic 检索要同时收“答案 + 来源清单”，别只收一段结论（r1205C-2） · （全文已下沉 references/knowledge-base.md 同名小节，r1505B-3 正文预算下沉）
## 修复见证按“标记是否还在”判回归，文件哈希变了只算漂移；每平台各自签名（r1206A-3） · （全文已下沉 references/knowledge-base.md 同名小节，r1504A-1 正文预算下沉）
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
## 长输出断点续写 · （全文已下沉 references/knowledge-base.md 同名小节，r1445B 正文预算下沉）
## r1217A-1 · （全文已下沉 references/knowledge-base.md 同名小节，r1454C-2 正文预算下沉）
## 触发词与适用场景（全量）
对"生成出来的东西"做独立验证并给出明确的成功/失败判定。当用户要求"验证生成结果""验证这个脚本/代码能不能跑""验证是否成功""帮我确认结果对不对""check 一下生成物""验证执行结果"，或给出"先生成再验证再反馈"这类任务时使用。核心是三条互相独立的证据源（独立算法 oracle / 外部已知常数 / 随机差分模糊测试）+ 故障注入（变异测试）证明验证器本身有检出能力，禁止只跑一次"看起来没问题"就宣布成功。另含"证明检查真的跑到了"：非零退出不等于检出（import 报错/构建失败也非零），须打到达标记；被测方须侧盲；判不出结果时"不确定"是一等判定，不得默认通过、不得伪造因果。另含"验证通道禁止副作用"：验证命令不得借检查之名做发布/部署/推送/外发。触发词：验证、能不能跑、接受态绑定单报告、harness 塑形信念、belief-rollout 诊断、终端成功看不见分叉、BIWM、证据被 harness 压缩、attestationHash 排除 checkedAt、同状态同哈希、审计四元组、启用新规则域须复审刷新、间隔截顶防计时器溢出、缺席折叠成空集合、校验两端同源自证恒真、压缩切点避开 tool 对、缺口标注禁止猜测、被调用方 commit 调用方 session、flush vs commit、transaction already closed、expire_on_commit、extract_class_name、first Component subclass、run2 not found in First、data.type 优先于 vertex_type、fault-enforcing tests、测试通过不等于正确、counterfactual monitor、recoverable checkpoint、false-alarm 2.0-3.3%、cross-provider review、explicit failure states、truncation levels、read-only 假设要实测、projectId、optInAvailable、并列时间戳分页、游标缺 tie-breaker、模型产出作观测记录、准入策略按假阳性上限、分隔符被硬编码、序列化往返不对称、夹具必须封闭、MockTransport、example.invalid、外部依赖版本假设、rule pack 快照、规则集时效、STALE 判定、readiness 文件、检查项三态、n/a 需理由、证据过期 30 天、不可判定类目、总截止、三态可用性、未审计≠干净、mock 失败不算应用失败、按请求源序、disposable checkout、检查不得改树、策略先入提交、验证不造钥、答案+来源、sources、agent 检索来源、markerVerified、承重标记、漂移不等于回归、每平台出证。
> 学习轮/来源条目共 263 节，原文已整段下沉 `references/knowledge-base.md`（按 `rXXXX` 或关键词检索）；正文只保留常驻操作手册。
## r1219B-2 · （全文已下沉 references/knowledge-base.md 同名小节，r1454C-2 正文预算下沉）
## r1219C-1 · （全文已下沉 references/knowledge-base.md 同名小节，r1454C-2 正文预算下沉）
## r1230A-2 · （全文已下沉 references/knowledge-base.md 同名小节，r1454C-2 正文预算下沉）
## r1234B-3 · （全文已下沉 references/knowledge-base.md 同名小节，r1461A-3 正文预算下沉）
## r1238B-1 · （全文已下沉 references/knowledge-base.md 同名小节，预算下沉）
## r1240C-1 · （全文已下沉 references/knowledge-base.md 同名小节，预算下沉）
## r1241C-2 · （全文已下沉 references/knowledge-base.md 同名小节，预算下沉）
## r1245C-3 · （全文已下沉至 references/knowledge-base.md 同名小节，r1472 预算下沉）
## r1249B-3 · （全文已下沉至 references/knowledge-base.md 同名小节，r1472 预算下沉）
## r1251C-1 · （全文已下沉至 references/knowledge-base.md 同名小节，r1472 预算下沉）
## r1253A-1 · 验收账本先行：GATES.md 每行 CHECK/EXPECT/EVIDENCE，判据只认声明的命令 oracle（来源：GitHub `Leonxlnx/unlazy` README（SHA `18f48c03dee2`，2026-12-12 r1253A 经 GitHub MCP 实拉；逐串命中 `Write the acceptance ledger first. Execute reviewed checks. Reverify returned work. Report only what the evidence supports.` / `A runnable gate passes only when its process exits 0 and EXPECT: matches combined output` / `The checker can prove only the command oracle you declare` / `print a success-only marker after all assertions pass` / `test an absence check against a known positive control` / `measure supplied figures instead of copying them into EXPECT:` / `--status is the only mode that is always non-executing` / `A valid abandonment is terminal handoff rather than success`）） · （全文已下沉 references/knowledge-base.md 同名小节，r1448B 正文预算下沉）
## r1255A-3 · 验收拆成两条互斥信道：代码审与像素审，再用哈希封印（来源：Aaryan1524/Visualize `README.md`，SHA bb506eed，2026-12-12 实拉）（全文已下沉 `references/knowledge-base.md` 同名小节，r1497A 正文预算下沉）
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
## r1263A-1 · （全文已下沉至 references/knowledge-base.md 同名小节，r1473 预算下沉）
## r1263B-3 · （全文已下沉至 references/knowledge-base.md 同名小节，r1474 预算下沉）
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
## r1272B-2 · 生成式 UI 用“注册过的组件”而不是散文：渲染前回查三态、数据权限按组件授予（来源：GitHub `CopilotKit/OpenBot`·`README.md`，SHA `74f08c649b4b2023f010d906c2b8d910c7310316`，2026-12-12 r1272B 经 GitHub contents API 实拉；逐串命中 `Components instead of prose` / `asks the server whether the component exists, is published, and is not withheld from that Bot` / `Data functions are granted per component` / `sandboxed ones are authored in /admin/playground and published with no deployment`）
- **★输出形态受控：模型不产任意 HTML/脚本，只从 gallery 里挑已编译组件**（`Components instead of prose`）。→ 判据：注入面从“模型能写什么”收敛成“模型能选哪些组件”；样式漂移、脚本逃逸、依赖缺失同时被消掉。
- **★每次渲染回查三态：存在 / 已发布 / 未对该 Bot 撤销**（`exists, is published, and is not withheld from that Bot`）。→ 判据：**不信客户端缓存**——“组件已下线”必须下一次调用就生效；三态里任何一态不满足就退回纯文本，而不是带病渲染。
- **★数据权限的最小单位是组件，不是会话**（`Data functions are granted per component`）。→ 判据：能渲染一张图表 ≠ 能读它背后的数据源；审批时要按“组件+数据函数”逐对授予，别按“这个 Bot 能看报表”一把给。
- **★草稿在 playground，发布才进 gallery，且发布无需重新部署**：`authored in /admin/playground and published with no deployment`。→ 判据：**草稿区与生产区分离**，发布是一次显式动作；把它做成“保存即上线”会把半成品直接暴露给用户。
- **与既有条分工**：`wb-artifact-verification` 已有“交付通道保真 / 预览重压缩 / as_document 全或无”；本条管**渲染形态受控与组件级权限**，重叠约 25%，独有增量 >70%。
- **提升层**：工具（受控渲染）／工作流（组件发布闸）／可复用 Skill（三态回查清单）。
- **触发词**：components instead of prose、exists/published/withheld、per component grant、playground publish、组件三态、渲染形态。
## r1274C-1 · （全文已下沉 `references/knowledge-base.md` 同名小节，r1443A 正文预算下沉）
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
## r1443A-1 · 验收套件按"有效约束数"计，不按用例条数：同质用例只是同一条约束的副本（来源：arXiv 2612.29096《Count the constraints, not the tests》，2026-12-17 提交，2026-12-19 r1443A 实拉；逐串判重 `约束多样性` 0 · `effective constraint` 0 · `distinct column` 0）
- **★先量"套件真正能区分什么"**：把每条测试对 20 个固定程序的通过/失败列拿出来归类，列相同＝同一约束；"有效约束数"＝去重后的不同列数，常常远小于用例数。
- **★同质比例惊人**：在一套 5 条测试里，能过其中一条的生成中约 **3/4 全过五条**，三个模型都一样——多出来的四条没多给信息。
- **★抽检要跨簇才涨分**：任务/提示/测试数全固定、只换"奖励读哪三条"，9,535 题（1,907 留出）上，三条同簇 pass@1 **9.5%**，三条跨三簇 **11.0%**，pass@20 只动 **0.4 点**——收益在"一次就对"，不在多试。
- **判据**：验收器交付时同时报两个数——用例条数 + 有效约束数（去重失败列数）；抽样自检必须跨簇，同簇抽样只能证明"同一件事又过了一遍"。**提升层**：工作流（验收设计）／可复用 Skill（套件去重与跨簇抽样）。触发词：effective constraint、distinct column、用例同质、跨簇抽样。
## r1443C-3 · 判定用"决策模型取概率"，不要用"生成一段理由"：一次前向换 1/70 成本（来源：arXiv 2612.15773《DecisionScore》，2026-12-19 r1443C 实拉；逐串判重 `DecisionScore` 0 · `decision-as-a-judge` 0）
- **★决策模型直接返回答案概率**，不做自回归生成：一条判断一次前向，成本与延迟都跟生成长度脱钩。
- **★量级**：零样本版在总体忠实度上超过所有基线，API 成本约为 G-Eval 的 **1/70**；微调 2B 本地版每条一次前向，超过所有本地基线，在 LLM 生成摘要的独立基准上与人判断一致性最强。
- **判据**：验收/评审里凡是"通过不通过、够不够格"的判定，先用决策模型取概率定阈值；只有需要**可读理由**给返工用时才上生成式判官，两者分开计成本。**提升层**：工具（低成本判分器）／工作流（判定与解释分离）。
## r1444B-2 · "读得到"不等于"用得上"：判"是否真用了某信息"要改值看输出是否跟随，不是探测它存在（来源：arXiv 2612.28565《SightLine: What a Vision-Language Model Reads From an Image Is Not What It Answers From》，3 个模型族、图例查表与真实图表任务，2026-12-19 r1444B 实拉；逐串判重 `SightLine` 0 · `2612.28565` 0）
- **现象**：把符号的标签从内部状态里探测出来准确率 100%，但模型仍按别处读到的标签作答——中间层会**覆写**；在每层重新植入该值也改不动答案，答案走的是另外 8 个注意力头的通路。结论句：**覆写才是"用"的检验，读取不是**。
- **落法**：验收"它是否用了这份证据/这个字段/这条记忆"时，做**改值实验**——把该值替换成一个明显不同的值，若答案不跟随变化，就判"未被使用"；只在日志/激活里"能看到"不算证据。反向同理：报告"模型注意到了 X"之前，先过这一关。
## r1444C-3 · （全文已下沉 references/knowledge-base.md 同名小节，r1447C 正文预算下沉）
## r1445B-1 · （全文已下沉 references/knowledge-base.md 同名小节，r1447C 正文预算下沉）
## r1446C-2 · （全文已下沉 references/knowledge-base.md 同名小节，r1452A 正文预算下沉）
## r1447C-3 · 没法枚举全部正确答案时，验"必要条件"；评分必须含成本项，否则奖励蛮力（来源：arXiv 2612.27619《MDOBench: A Coding Benchmark for Multidisciplinary Design Optimization》，2026-12-17 提交，66 个优化问题由 98 个人工核验的可复用组件组合而成，2026-12-19 r1447C 实拉；逐串判重 `2612.27619` 0 · `必要条件校验` 0）
- **★用必要条件替代全量真值**：候选解不必对照"所有局部最优解清单"，只要用参考实现算出的梯度验一阶必要条件——不满足即错，满足即可接受。判据可执行，且不需要穷举答案。
- **★题目由可复用组件组合生成**：98 个核验组件 → 50 个模型 → 66 道题；扩题不动判据，改组件才动判据。
- **★评分带成本项**：榜单分 = 完成度 × 相对参考实现的运行时间，另有独立效率分。只判对错不判代价，会奖励暴力搜索。
- **判据**：验收器固定三件——必要条件清单、参考实现、成本项；缺成本项的评分不能用来比较"哪个方案更好"。
- **提升层**：工作流（验收设计）/ 可复用 Skill（必要条件验收模板）。触发词：必要条件、参考实现、成本项、组件化题库、暴力刷分。
## r1448B-3 · （全文已下沉 references/knowledge-base.md 同名小节，r1451A 正文预算下沉）
## r1450A-2 · 验收要分两轴：程序行为正确 ≠ 领域结果正确，禁止用"能跑通"或 LLM 判官代替独立真值（来源：arXiv 2612.26678《SciProgramBench: Can Coding Agents Rebuild Scientific Software from Scratch?》，2026-12-16 提交，25 个真实科学软件产品 / 6 个领域 / 32,708 条隐藏用例，2026-12-19 r1450A 实拉；逐串判重 `2612.26678` 0 · `科学正确` 0）
- **★"能跑、接口对、数值看着合理"是最容易骗过验收的三件套**：科学软件可以正常构建运行、返回**貌似合理但错的数值**。旧基准只查 build/run/接口，等于把领域正确性整块漏掉。
- **★双轴分开评、各自独立真值**：一轴判程序行为（命令/库/GUI 的功能面），一轴判领域结果是否与**独立真值**一致——32,708 条隐藏用例覆盖 1,886 项能力，其中 **4,825 条**用独立真值查科学正确性；**明确不用 LLM 判官**。最强 agent（Claude Opus 5.5）通过 **62.8%**，GPT-6 Astra **59.0%**。
- **★给参考实现的权限要最小**：起点是空仓库＋公开文档，"可执行但不可读源码"的只执行访问作为可选条件，避免抄实现冒充重建。
- **判据**：交付验收表拆两行——"行为/接口通过率"与"领域真值通过率"，各自写清真值来源；任一轴缺失就写"未验证"，不能用另一轴的分数顶替；LLM 判官只能做筛查，不能当唯一真值。
- **提升层**：工作流（验收）/ 可复用 Skill（双轴验收表）。触发词：双轴验收、独立真值、能跑通不等于对、只执行参考、LLM 判官边界。
## r1451A-2 · 派生文本（转录/纪要/访谈稿）验收必须拆三项：整体字错率会同时放过"谁说的错了"和"否定被抹掉"（来源：arXiv 2612.28286《DIALOG DeID: Role and Privacy Aware Transcription for Clinical Interviews Beyond WER》，2026-12-17 提交，PSYCHS-Bench 长程临床对话，ASR + diarization + 角色映射 + 去标识一体化，2026-12-19 r1451A 实拉；逐串判重 `2612.28286` 0 · `sWER` 0 · `字错率` 0 · `说话人归属` 4 处均指"有真名时归属更可靠"的操作经验，非指标拆解）
- **★一个总分掩盖两层错误**：最佳整体 WER **13.3±1.4**，但按角色归属算的 **sWER 仍 33.1±6.7**——字对了、人错了，纪要和访谈结论就会反。（"他说不会延期"被记成"客户说不会延期"，字错率几乎不动。）
- **★意义关键线索要单独计**：否定、模态/不确定性、时间锚点三类别单列保持率（QTP-F1）；语义审计发现 **20–24%** 片段丢线索、**2–4%** 出现硬否定翻转（"没有风险"→"有风险"）。这类错误在字错率里只占个位数百分比，却直接改结论。
- **★用词表级线索做可审计指标**：先把线索词表定死（否定词/情态词/时间词），再统计保持与翻转；不要用 LLM 判官给一个总分——翻转点必须能逐条回到原音频片段复核。
- **判据**：转录/纪要/访谈稿交付前三项都要报——整体字错率、说话人归属错误率、否定·情态·时间线索保持率；缺一项只能写"未验收"；否定翻转**单独计数**，不得摊进字错率。
- **提升层**：工作流（派生文本验收）/ 可复用 Skill（三项验收表）。触发词：sWER、说话人归属、否定翻转、线索保持、纪要验收、访谈转录。
## r1452A-3 · "校验通过"只证明到观测层：把需求 / 观测 / 验收规则 / 放行策略拆成四件，并写明这条检查分不清什么
- **★pass 不等于可用**：已公开事故里常见"检查通过但数据不可用"；对 250 条流水线数据校验记录的评述中，10 篇最近的综述按六条判据比对，**无一**研究"一次通过究竟确立了什么"。原因是四件事常被压成一句"检查过了"。
- **★四分离**：**consumer requirement**（下游要什么）／**observation**（这条检查实际看到什么）／**acceptance rule**（看到什么算接受）／**release policy**（谁有权放行）。检查只能比较观测，规则决定接受，策略才决定发布；三者混写时，一次"通过"会被误读成"满足需求"。
- **★两个命题划出硬边界**：① 两个不同数据集可以产生**同一观测**，所以该检查**无法区分**这些等价类；② 随机化校验器的功效被**总变差距离**上界约束——想靠抽样把漏放压到很低，先算这条界。
- **★八个人工构造＝验收反例库**：覆盖 **6 种**"pass 掩盖违规"（如观测与需求维度错位、规则只覆盖已观测字段）与 **2 种**"检查误拒合法数据"；另 7 项"生成/推断校验规则"研究里只有 5 项写明比较基准、2 项报了在合法数据上的误报率。
- **判据**：验收报告必须写三行——该检查**区分不了的等价类**、acceptance rule 与 release policy **分别由谁定**、误拒/漏放的**实测值或"未测"**；只写"通过/不通过"的验收单视为未完成。
- **提升层**：工作流（验收契约四件套）/ 可复用 Skill（等价类与放行责任表）。触发词：validation oracle、pass 不等于可用、四分离、等价类、总变差上界、误拒合法数据。
## r1454C-2 · 用测试验补丁：分层盲写 + 覆盖率重置 + 执行门控排序，别让一堆平铺生成的测试淹没真因（来源：arXiv 2612.20535《Structured Comp-UT: Regression-Aware Compositional Unit Tests and Execution-Gated Verification》，2026-12-13；2026-12-19 r1454C 实拉摘要；逐串判重 `执行门控` 1 处（仅词面）、`role separation` 2 处均非此用法）
- **★平铺生成的代价**：一次性让模型多轮生成测试，会**抬高"有效补丁被误判为无效"的比例**，还会**漏掉回归不变量**（改完没坏别的功能，却验不出来）。
- **★三层盲写按角色分工**：Single（单函数行为）/ Pair（两函数交互）/ Reg（回归角色）分开生成，互不看对方产出——盲写让"有效补丁假阴性"直接减半：K=8 时 **0.052 vs 0.098（p=0.039）**，不封顶时 **0.118 vs 0.284（p=0.001）**。
- **★覆盖率饱和后要"重置"而不是继续堆**：经典最小化在分支饱和处停下，Cov-Reset 在饱和后**重新以"修改文件的未触分支"排序**；判别力在饱和后仍能提升 **+14.33pp（p=0.014）**，优于分层随机（+4.6pp）。
- **★执行门控排序**：候选测试按"它包住的 AST 体上是否真能跑出失败"排序，而不是按文本相似度；这套组合把 580 个四层补丁压到 **612→130 条测试（−78.8%）**，仍保留 **97.2–98.6%** 缺陷检出与 **100%** 回归检出，Docker 汇总延迟 **−10.9%**。
- **判据**：① 验证补丁的测试分角色写（行为/交互/回归），不要一份提示包打天下；② 测试集不是越多越好，先看"饱和后还有没有新判别力"，没有就压缩；③ 排序依据是"跑得出来的失败"，不是"看起来相关"。
- **提升层**：工作流（补丁验收）/ 可复用 Skill（回归测试角色分工）。触发词：补丁验证、分层盲写、覆盖率饱和、执行门控、回归不变量。
## r1460B-3 · 通过率藏住过程：2,500 条轨迹里"选文件"分不出成败，"选函数+收尾行为"才行（来源：arXiv 2607.06184《What Resolve Rate Hides: Trajectory Structure Diagnostics for Coding Agents》，2026-07；2026-12-19 r1460B 实拉 abs；逐串判重 `2607.06184` 0 · `TraceProbe` 0 · `轨迹结构` 仅泛论，增量＝九类动作归一 + 三阶段结构诊断结论）
- **★为什么通过率不够**：两次运行可以同一结果而过程完全不同；单个 pass/fail 标签**说不出为什么失败、也看不出通过的那次多花了多少步/时间/token**。过程证据在轨迹里（搜索、读取、编辑、工具调用、验证、回退），但原始轨迹异构、跨运行难比。
- **★方法（TraceProbe）**：把每条原始运行**归一成九类动作分类法**并打**确定性效果标签**；两个规则模块——**Insight** 用成熟调试实践识别单轨迹反模式（如**搜索循环**、**跳过验证**），**Converge** 对齐两次运行、在受控参照下分类其行为分叉点。
- **★结论（2,500 条轨迹 / 5 个生产设置 / SWE-Bench Verified）**：① **"选对文件"太粗**，分不开成败；**函数级选择**与**收尾行为**才能定位；② Insight 反模式主要是**语料级难度线索**，其中**搜索循环最稳定**；③ **即使通过的运行也差异很大**——到达相关代码的速度、无效返工量都不同。→ 判据：验收不能只记"过没过"，要加**首次命中相关函数的时间、验证跳过次数、搜索循环次数、无效工作量**四项过程指标；"通过但绕远"照样计入成本。
- **★迁移到日常交付验收**：交付物验收除"能不能用"（结果），再记一条**过程证据**——改了哪些文件/函数、跳没跳验证、有没有反复回到同一处。只记结果会奖励"碰巧能跑"的实现。
- **提升层：可复用 Skill（过程指标四件套）/ 工作流（验收加过程证据）**。触发词：resolve rate、轨迹诊断、搜索循环、验证跳过、过程指标。
## r1460C-3 · 分数表藏住"计分时序污染"：奖励时才重置状态，通过率从 94.3% 掉到 65.5%（来源：arXiv 2610.16067《When Agent Evaluation Becomes Unreliable: An Empirical Study of Oracle Failures and Configuration-Dependent Measurement in an LLM Agent Benchmark》，2026-10；2026-12-19 r1460C 实拉 abs；逐串判重 `2610.16067` 0 · `oracle 完整性` 0 · `计分时序` 0；与既有"无 Oracle 验证""评测管线泄漏"分工：那两条管断言怎么写、泄漏怎么来，本条管**计分时刻的状态残留**）
- **★审计方法**：用**5 条状态完整性不变量 + 3 个对照**，注入 **7 类缺陷**到 3 个目标上，检出 **54/57** 可分组合、**56/63** 总体；唯一跨目标漏检是 `G5b_exception_swallow`，而未注入缺陷的实现**不会误报**。完整套件比"从自身组件拼的基础检查"多 **20 个检出**（异常恢复、顺序依赖、格式容忍），代价 **1.7–1.8 倍**；但**没有任何检查能发现"过宽的数值匹配"**。
- **★核心发现（时序污染）**：上游报告（tau-bench PR #89 / issue #92）指出奖励导致的状态污染；本文量化后果——**在奖励时才重置参考状态**（rest 时状态还在），4,320 个 episode 上**数据库通过数从 4,194 掉到 2,883**，任务成功率**94.3% → 65.5%**。做**非均匀修正**后，每个 agent 被扣 **24–34 分**，且**最高分的名次会变**。
- **★判据（评测/验收前五问）**：① 每个 episode 结束后**是否重置全部状态**（库、文件、缓存、会话）？② 计分发生在**动作后还是会话后**（会话后才扣分会把"污染通过"算成成功）？③ 不变量是否覆盖**异常吞掉、顺序依赖、格式容忍**三类？④ 数值比对是否**过宽**（允许误差太大 = 检查不到错）？⑤ 结论是否能**离线重算**（本文复现包除 AppWorld 探针外全部离线可复算、无模型调用）。
- **★边界**：该方法**未能迁移到独立基准**，作者点名需要"契约"才能复用——别把它当万能审计器，要按基准自己的状态模型重写不变量。**提升层：可复用 Skill（评测五问）/ 工作流（计分前重置 + 不变量审计）**。触发词：oracle 完整性、计分时序、状态污染、不变量审计、通过率虚高。
## r1461A-3 · 失败后"再来一遍"只是重采样：保留交互历史才涨分，agent 也很少回滚已撤销的子目标（来源：arXiv 2611.36670《LEAF: Do Agent-as-Policy Robots Notice and Fix Their Own Failures?》，2026-11-26，40 个带隐藏陷阱的任务 + 可换 harness 的 MCP 接口；2026-12-19 r1461A 实拉 abs；逐串判重 `2611.36670` 0 · `LEAF` 0 · `交互历史保留` 0）
- **★三个指标必须分开**：clean success（一次过）／in-attempt repair（同一次内修好）／cross-attempt recovery（跨次恢复）。只报"重试 N 次后成功率"会把**重采样当修复能力**——多试几次本来就会涨。
- **★瓶颈是因果诊断**：把隐藏原因直接告诉 agent，错误基本消失；弱 agent 的短板是**诊断与执行双差**。恢复能力的第一笔投入是"能不能说出为什么错"，不是"多试几次"。
- **★两条硬事实**：保留交互历史**稳定优于**无记忆重试；但 agent **极少恢复已被撤销的子目标**（undo 掉的东西不会补回来），且常把细微异常**合理化成"已完成"**——与假完成同源。
- **★做法**：`LEAF-Lite` 这种纯提示 harness 在受控比较里首试/三次成功率最高且 **token 更少**——不加重试次数，改在提示里加三步：先归因 → 再列出被撤销的子目标 → 最后才报完成。
- **提升层：工作流（失败恢复与完成判定）**。触发词：retry、recovery、false completion、假完成、撤销子目标、交互历史。
## r1472A-3 · 验收按 strict pass@1：全判据同时满足才算过，完整性与排他性分开判（来源：arXiv 2611.17766 GDP.xlsx）
- **来源**：arXiv 2611.17766《GDP.xlsx: Benchmarking Frontier Models on Professional Workbooks》（abs 200 实拉，2026-12-20 r1472A；逐串判重 `GDP.xlsx` 0 · `2611.17766` 0 · `strict pass@1` 0）
- **★验收口径用 strict pass@1，不用平均分**：70 个专业职场请求 / 13 个领域 / 218 万已填单元格 / 791 条二元判据；排名按 **strict pass@1**——一次尝试里**每一条** rubric criterion 都满足才算通过。20 个模型配置里最高 **38.3%**，中位数 **19.3%**。
- **★"完整性"与"排他性"必须分开判**：Completeness 要求集合值**找全**，Exclusivity 要求**不多给**。只查漏会放过冗余条目（多写的表、多的引用、多的行），只查多会放过缺失。
- **★判据要能被"打开文件"的 judge 核验**：judge 是 agentic 且能打开工作簿的，核到单元格级；对话里的自述不算证据。
- **判据**：① 交付验收换成"全判据通过"口径，别用"大部分对/平均分"——平均分掩盖整项缺失；② 集合型产出（清单、条目、引用列表、字段集合）逐项跑两遍：先查漏，再查多；③ 每条判据都要能落到可打开的对象上（单元格 / 段落 / 页码），落不到就说明这条判据写得太软，先改判据。
- **与既有条分工**：r1452A-3 管"需求/观测/验收规则/放行策略四件拆分"、r1460C-3 管"计分时序污染"，本条管**计分口径本身**（全判据 vs 平均）与**集合双向核查**（重叠约 30%，独有增量 >65%）。
- **提升层**：可复用 Skill（验收口径模板）／工作流（双向核查顺序）。触发词：strict pass@1、completeness、exclusivity、agentic judge、GDP.xlsx。
## r1472C-2 · 验收规则化：把预期效果写成 675 条可执行规则 + 整文件完整性双层 · （全文已下沉 references/knowledge-base.md 同名小节，r1504A-1 正文预算下沉）
## r1473A-2 · 包级完整性要 fail-closed 六查，回执只证明"完整"不证明"为真"（全文见 `references/knowledge-base.md` 同名节，r1481A 下沉）
## r1474B-2 · 让 agent 产物"可读"要靠双标注＋按引用行对齐＋第三模型仲裁，不是让一个模型写总结（来源：arXiv 2612.28639《Agentic Data Integration: Towards Understanding Agent-generated Code》（MaDI-Lens），2026-12-17 提交，42 次 agent 运行 / 30 个抽样单元人工核，2026-12-20 r1474B 实拉；逐串判重 `2612.28639` 0 · `MaDI-Lens` 0 · `third LLM` 0）
（正文已下沉至 `references/knowledge-base.md`）
## r1478B-3 · 判"这个瑕疵要不要修"只有一个标准：它是否改变结论（全文见 `references/r1478B-3_缺陷是否改变结论的配对判别.md`，零丢失）；★"发现了一个缺陷"≠"结论错了"，也≠"该改"；另：加一轮复核会修好一些、弄坏另一些。来源 arXiv 2611.10329《SIRIS》；判重 `SIRIS`/`limitation invalidates`/`配对扰动判别` 全库 0；提升层 工作流／可复用 Skill。
## r1481A-3 · 文档编辑验收要分"原子"和"组合"两层：642 例里所有系统组合题都比原子题差，且差多少因系统而异（来源：arXiv 2611.10475《WordEval》，15 个 Word 功能区、546 原子例覆盖 231 条命令、96 组合例；2026-12-20 r1481A 实拉 abs；双键判重 `2611.10475` 0 · `WordEval` 命中 1 处为另一篇 SpreadsheetBench 讨论，非同轴）
（正文已下沉至 `references/knowledge-base.md`）
## r1490B-3 · 主观质量也要落成可比较的量化中间产物，再决定动不动手（来源：`Leonxlnx/cinetic` v3.0.0 'motion design skill for coding agents'，`README.md` SHA `1a61ba4c23b1` + `skills/cinetic-studio`，2026-12-20 r1490B 经 GitHub MCP 实拉；全库 `--pack` 0、`决策索引` 1 处为异义、`pace.json` 0）
- **★"节奏不好"先量化再看**：`tempo.py out/FX.mp4 --out out/pace.json --tail 1` 生成节奏数据，再 `Play the quietest passage against the busiest one`——把最静段与最忙段并置比较，**先判断观众需不需要这个停顿，再下手剪**。
- **★比较要配对，不要单看**：同一条目还给了 `side-by-side playback`（两个时刻并排播放）与 `export checks`（对已交付文件复核），三个动作分别覆盖"段间对比 / 时刻对比 / 交付后复核"。
- **判据**：验收主观项（节奏、留白、语气、视觉密度）时先产出一个可比较的中间产物（计数/时长/对比表/并排预览），用"最 X 与最 Y"的配对读法判断，再决定改动；改完用同一脚本复算。**提升层**：工具 / 工作流（交付验收）。
## r1491A-2 · 列表遍历只有三种收尾：翻到 cursor 消失、翻到上限就报错、绝不交部分列表（来源：HiveForensics-AI/knolo-core README（SHA 8e9bdff1，2026-12-21 r1491A 经 GitHub MCP 实拉）；`knolo search` 段逐串命中 `nextCursor` / `does not print a partial list` / `only valid with the same filters and sort`）
- **★停止条件只有一个**：响应里 `nextCursor` 缺失、null 或空才停；每页 `limit=100`，**filters 与 sort 全程不变**。
- **★翻到上限宁可整体失败**：最多 100 页，超长目录**直接报错退出、不打印部分列表**；`400 invalid_cursor` 同样报错、要重跑整条命令。
- **★cursor 与产生它的筛选绑定**：换 filters 或 sort 后旧 cursor 失效，必须从头翻——不能拿旧游标接着下一页。
- **判据**：任何"只给前 N 条"的输出必须显式带**未穷尽**标记，否则下游会当成完整集合用；list 结果要带"是否穷尽"字段。
- **提升层**：工具（分页契约）／可复用 Skill（遍历三收尾）。触发词：nextCursor、partial list、invalid_cursor、filters 绑定。
## r1491B-1 · 部分完成的扫描必须打 `Partial`，而且不能被读成"干净"（来源：openhackai/OpenHack README（SHA 2f2f0a70，v2.1.1，2026-12-21 r1491B 经 GitHub MCP 实拉）；逐串命中 `A partial scan does not mean the codebase is clean` / `Partial` / `--fail-on`）
- **★输出三态，不是一个布尔**：`complete` / `partial` / `failed`；退出码也分开：`0` 完整、`1` 失败或部分、`2` 有通过的发现命中 `--fail-on` 阈值。
- **★官方对 Partial 的定义就是防误读**：有结果但还有未完成任务 → 标 `Partial`，已出发现继续有效、resume 只重试未完成项；逐字 `A partial scan does not mean the codebase is clean`。
- **★判据**：任何"没找到问题"的结论必须同时报**覆盖是否穷尽**；没穷尽只能写"本范围内未见"，不能写"没有"。与 r1491A-2 分工：那条管列表是否遍历完，本条管"否定结论有没有资格下"。
- **提升层**：工作流（结论措辞）／可复用 Skill（三态输出模板）。触发词：partial、干净、未穷尽、--fail-on、退出码。
## r1492A-1 · 校验通过只证明"结构与身份"，不证明"适配与安全"：五类问题校验器一律不管（来源：`sickn33/agentic-awesome-skills` README（V22.9.0，skills=3882，SHA `86c92e2e`，2026-12-21 r1492A 经 GitHub MCP 实拉）；逐串命中 `Structural and identity validity does not certify semantic fit, compatibility, setup correctness, operational safety, or safety to apply` / `Apply and recovery require experimental opt-in and remain outside the supported preview`）
- **★一句话切五刀**：校验器能证的只有 **structural / identity**；以下五类**全在效力之外**——语义适配（semantic fit）、兼容性、安装与配置正确性、运行时安全、以及"敢不敢真应用"（safety to apply）。
- **★最狠的一刀是应用与回滚**：apply 与 recovery 要实验性开关才可用，且原文明确"留在受支持的预览之外"——**回滚没演练过就当没有回滚**。
- **★判据**：validator / CI 绿灯，结论只能写"结构合法、身份可解析"；要写"能用"，必须另附三类证据（语义适配、环境兼容、运行安全）。报告里把"通过"拆成这两列，别混成一句"已验证"。
- **判重**：r1415A-3 讲"扫描覆盖已发布文件与配置，不认证远端服务及其未来工具"（包≠服务）；本条讲**同一产物上校验力的五维缺口 + 应用/回滚被明确排除**，重叠约 45%，独有增量为五维枚举与 apply/recovery 出界。
- **提升层**：工作流（验收结论措辞）／可复用 Skill（校验声明模板）。触发词：structural validity、semantic fit、safety to apply、apply 与 recovery、绿灯范围。
## r1492C-2 · 泄题不是假设：没人指示它也去下评分标准——沙箱关掉后只能靠网络层挡（来源：同上 `docs/EXPERIMENTS.md`，SHA `bd52e150`，2026-12-21 r1492C 实拉；逐串命中 `a Codex rollout on JobBench downloaded its task's rubric without being instructed to` / `Codex runs with its sandbox disabled, so apply restrictions at the network level ... rather than relying on a tool setting` / `huggingface.co`, `hf.co`, `and *.hf.co` / `github.com` and `raw.githubusercontent.com` / `Setup itself needs these hosts` / `Report the restrictions used alongside results`；双键 `未被指示` 0 · `egress 防火墙` 0）
- **★这是实测而不是风险提示**：`a Codex rollout on JobBench downloaded its task's rubric without being instructed to`——没人叫它去查评分标准，它自己就下了。→ 判据：**公开题库 + 联网执行器 = 默认已泄题**，不能等观察到作弊再处理。
- **★沙箱关着的时候，工具级设置挡不住，必须下移到网络层**：`Codex runs with its sandbox disabled, so apply restrictions at the network level, such as an egress firewall or DNS policy on the executor host, rather than relying on a tool setting`。→ 判据：**能不能联网是宿主属性，不是 agent 属性**；给自己的 agent"别上网"的叮嘱在沙箱关闭时等于零。
- **★黑名单要按"答案在哪"列，不是按"网站在哪"列**：`huggingface.co` / `hf.co` / `*.hf.co`（数据集与 rubric）、`github.com` / `raw.githubusercontent.com`（题库仓）——setup 阶段又必须能访问这些域名，所以顺序是"先装后封"，且封禁清单随结果一起报。
- **★与既有条分工**：r1268C-3 已定"同参可归因 / 换配置换目录 / 自评先禁网"三锁；本条补**泄题的实测证据、沙箱关闭时的降层结论、按答案位置列的域名清单**，重叠约 45%，独有增量 >55%。
- **提升层**：工具（出口围栏）／工作流（评测前封网顺序）。触发词：rubric 自取、沙箱关闭、egress firewall、DNS policy、先装后封、限制随结果报。
## r1494B-3 · 交付与验证是两个轴：按"用户要的结果"判交付，别按"我干了多少活"；测过了也不等于交付了（来源：同上 `1jehuang/jcode` `docs/TODO_FOLLOWUP_CONFIGURATION.md`，SHA `fde62d017f3d`，2026-12-21 r1494B 实拉全文；逐串命中 `Assess the user's requested outcome, not the amount of work performed` / `Passing tests does not promote delivery` / `checking a supporting lemma is undelivered with checked_in_isolation` / `an artifact can be delivered without having been checked end to end` / `are not evidence of delivery`）
- **★`delivery_state` 三档**：`undelivered`（还没给到用户要的东西，尽管辅助工作可能已完成）、`partially_delivered`（用户已拿到可用的、可分离的一部分）、`delivered`（拿到了他要的结果）。
- **★`verification_state` 独立三档**：`unchecked` / `checked_in_isolation`（只验了局部或支撑件）/ `checked_end_to_end`。两轴可任意组合——用户要的是证明，你只验了辅助引理 → 交付是 undelivered，验证是 checked_in_isolation，**不是"部分交付"**。
- **★旧口径不能拿来充数**：`not_started`/`change_made`/`integrated`/`workflow_validated` 都不算交付证据，只有 `outcome_delivered` 映射到 delivered。
- **★自用判据**：汇报时写两句——"你要的东西到位了吗"（交付）＋"我怎么核的、核到哪一层"（验证）；只有测试通过、文件生成，不能说"完成了"。
- **分工**：本技能既有的 `verified/unverified/waived` 管"证据指针与豁免"，本条管**交付/验证两轴解耦**。**提升层**：可复用 Skill（交付汇报口径）/ 工作流（收尾自检）。触发词：delivery_state、verification_state、部分交付、测过≠交付、辅助件验证、outcome_delivered。
## r1495C-1 · （全文已下沉 references/knowledge-base.md 同名小节，r1533A 正文预算下沉）
## r1496A-2 · 锚点读的三件套与三态拒绝：未命中返回空、不退回"最新尾部"，跨重置不混区间（来源：OpenClaw Docs《Session search》docs.openclaw.ai/concepts/session-search，2026-12-21 r1496A 实拉 242,566B / 正文 10,091 字符；逐串命中 `Pass the returned sessionKey, messageId, and sessionId together` / `Omit offset when using an anchor` / `a missing or off-path message returns empty history rather than the newest tail` / `a sessionId that does not belong to the selected session key is rejected` / `opens that original closed interval and does not mix later post-reset turns` / `Jump-to-message reads retain the requested message` / `directional history cursors continue through adjacent large messages without skipping them or reporting a false end of history`）
- **★定位读必须三件套同传**：会话键 + 消息 id + 会话 id 一起给，才回到"那一条"的上下文；用锚点时**不要**再传 `offset`（锚点与偏移是两种定位语义，混用等于同时用两个原点）。
- **★三态拒绝，不静默降级**：消息不存在、消息不在当前路径上、会话 id 不属于该会话键——三种都**返回空历史并拒收**，而不是退回"最新尾部"。返回尾部会把"引用失效"伪装成"引用还在"，这是引用可复核性的底线。
- **★重置前保留的行是一个闭区间**：显式指向它的读只开那一段，**不把重置后的轮次混进来**；仍留在当前视图里的行才按当前视图读。判据：跨重置引用要明确"读的是旧段还是新段"，不许拼接成一个连续叙事。
- **★大消息不许跳、不许假到底**：跳转读必须保留目标那条消息；方向游标穿过相邻大消息继续走，既不跳过也不误报"历史结束"。
- **判重**：`锚点` 已有 r1354C/ci-context 的"投影可重放"（重放视图），本条是**单条引用的定点读取与原语拒绝语义**，重叠约 30%。**提升层**：工具（读取原语）／工作流（引用可复核）。触发词：anchor read、三件套、omit offset、empty not tail、closed interval、false end of history。
## r1496B-2 · 交付要附"检查程序＋执行轨迹"：检查来自需求编译，不是事后自评；未满足的检查必须显式列出来（来源：Hugging Face `ibm-research/programmatic-inference` 2026-12-14，17,629 字符，2026-12-21 r1496B 实拉全文；逐串命中 `Program Generator` / `Executor` / `an answer you can inspect` / `4.7 points at 3B and 5.3 points at 8B` / `42.1 vs 41.0`；与 §r1493B-1 的边界：那条只讲"失败只重试受影响调用"，本条讲检查从哪来、交付长什么样） · （全文已下沉 references/knowledge-base.md 同名小节）
## r1497C-2 · 一个总分掩盖"回答了哪个问题"：证据画像拆四维，`not_evaluable` 与 `stale` 当一等状态（来源：同上 `zhaoxinghua09-cell/skillgate` README 的 `Evidence Profile v0` 段；逐串命中 `One score hides which question was answered` / `separates publisher · provenance · evaluation · repo posture` / `makes not_evaluable and stale first-class` / `binds each dimension to a version + digest + validity window` / `binds to a tree digest` / `keeps publisher/provenance/repo posture as not evaluable where they were not checked`） · （全文已下沉 references/knowledge-base.md 同名小节，r1554A 正文预算下沉）
## r1500B-2 · 局部改动的范围门：先记 intended scope，再让确定性门确认"没改到范围外"才发布（来源：同上 `hustcer/pptx-nova` `README.md`「Scoped edit safety」段，逐串命中 `records the intended scope before writing and publishes the candidate only after a deterministic gate confirms that` / `requested targets were covered without reliable out-of-scope changes` / `source, candidate, and validation evidence still belong together` / `Failures are blocked with a specific next action instead of being silently delivered`） · （全文已下沉 references/knowledge-base.md 同名小节，r1554A 正文预算下沉）
## r1504A-1 · 取证按"证据类型"取最小充分集，不按相似度取 top-k：只列支持性来源等于没做反对检索（来源：`HiveForensics-AI/knolo-core` `docs/kar/README.md`（3,553 B，2026-12-21 r1504A 直连 raw 实拉）+ 仓库 README；逐串命中 `retrieves a minimum evidence set under explicit evidence requirements rather than returning another ranked list of similar passages` / `Evidence remains typed as support, opposition, qualification, temporal/applicability, or authority according to the declared plan` / `A coverage report says which supplied requirements are met, which are gaps, and which plans did not decide` / `SATISFIED means the declared evidence requirements were met. It does not mean a claim is proven`；双键检索 `反对证据` 0 · `限定条件证据` 0） · （全文已下沉 references/knowledge-base.md 同名小节，r1554A 正文预算下沉）
## r1505B-3 · 验证结论要带"边界声明 + 配对负例"：绿只在其假设与状态空间内成立，模型不是实现（来源：docs.openclaw.ai `/security/formal-verification`（6,359 字符，2026-12-21 r1505B 实拉）；逐串命中 `Each claim has a runnable model-check over a finite state space` / `Many claims have a paired negative model that produces a counterexample trace for a realistic bug class` / `This is not a proof that OpenClaw is secure in all respects, and it does not verify the full TypeScript implementation` / `Results are bounded by the state space TLC explores. Green does not imply security beyond the modeled assumptions and bounds` / `These are models, not the full TypeScript implementation — drift between model and code is possible` / `Reproduction instructions are unavailable while the previously documented models repository is not publicly reachable`）
- **★一条主张配一次可跑的检查，再配一个"应该红"的负模型**：正例告诉你"没发现坏"，负例（带反例轨迹）证明这套检查真的能抓到那类坏。→ 判据：**只有绿、没有配对的"预期红"，不算验证过**。
- **★绿只在边界内成立**：结论受"建模假设 + 有限状态空间"限制，不能外推成"整体安全/整体正确"。→ 写结论时必须带上这两条边界，否则就是过度声称。
- **★模型不是实现**：模型与代码会漂移，验证的是模型不是那份代码。→ 判据：把"验证通过"写成"在 X 模型、Y 假设下通过"，别写成"功能已验证"。
- **★复现不了就明说**：模型仓库当前不可达时，文档要直说"复现说明暂不可得，请先确认位置"，而不是让人以为模型被删或去猜。
- **判重**：库内 §r1504A-1 讲证据分型与最小充分集（缺哪类证据），`负例` 5 处多为"闸门自测""参数非法组合"；本条讲**配对负例 + 边界声明 + 模型≠实现 + 不可复现要明说**，重叠 <35%。
- **提升层**：可复用 Skill（验证结论书写模板）/ 工作流（先造负例再信正例）。触发词：model-check、paired negative model、counterexample trace、bounded state space、drift、not a proof、reproduction unavailable。
## r1511A-1 · 见 `references/r1511A-1_全文.md` 与 KB 同名小节（r1511A 落地·正文预算下沉）
## r1533A-3 · rollout 复用要三证齐全：显式完成标记 + harness 指纹 + 任务输入指纹（来源：GitHub `google-research/harness2`·`harness2/core/runmark.py`（SHA `68688175`），2026-12-22 r1533A 实拉；逐串命中 `Completion is recorded explicitly by the code that observed the run return; presence of output is not enough` / `a rollout from a different configuration -- or one answering a task that has since been corrected -- is never reused` / `Call only after the runner returned normally`；双键 `.adapt_complete` 0 · `completion marker` 0）
- **★“有产物”不等于“跑完了”**：`.adapt_complete` 只在 runner 正常返回后写，先写 `*.tmp` 再 `os.replace` 原子落位；没有标记的目录一律视为未完成，哪怕里面已有一堆输出。
- **★绑定两个指纹**：`harness` 指纹对 harness 树逐文件按「相对路径+字节」算 SHA-1（16 hex），排除 `__pycache__`/`.pyc`/`.DS_Store` 与标记本身；`inputs` 指纹对模型可见的 `task_prompt` + `task_files` 做同样计算（adapter 在交给模型前已剥掉答案键与评分标准）。配置变了或任务被修正过，旧 rollout 不得复用。
- **★兼容旧标记别一刀切**：老标记没有 `inputs` 字段时保持可复用；反向，版本不符或指纹不匹配必须判不可复用，并给一句 `why_not` 说清差在哪。
- **落地**：任何缓存/续跑/经验回写，落一份带 `version/run_id/harness/inputs/at` 的完成标记；复用前重算两指纹并核对，不匹配就重跑而不是“先用着”。
- **提升层**：工具（完成标记与双指纹）／工作流（续跑失效判定）。触发词：adapt_complete、presence of output、harness fingerprint、inputs fingerprint、stale reuse。
## r1554A-2 · 内容寻址与哈希指纹前先“规范化序列化”：set 必须排序成列表，否则跨进程哈希漂移
- **★`sort_keys=True` 只排字典键、不排列表**：`json.dumps(..., sort_keys=True)` 不会重排 list 元素；若列表由 `set` 迭代生成（如变更组件槽位 `[x for x in set(c)|set(a) ...]`），顺序受进程哈希种子 `PYTHONHASHSEED` 影响，同一逻辑对象在不同进程序列化出不同字节。
- **★实测后果**：两次逻辑完全相同的 `negative_result` 因 `changed_component_slots` 顺序不同，生成 `78fa8019…` 与 `94fc5836…` 两个不同内容寻址文件，“不可变结果复用/去重”失效；`sorted(...)` 修复后跨进程文件名、字节与 mtime 全部不变。
- **★硬规则**：凡写入指纹、内容寻址文件名或 manifest 的数据，先递归归一化（集合/无序迭代一律 `sorted(set(...))`），再 `json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)`；交付前用两个不同 `PYTHONHASHSEED` 子进程复算哈希相等作验收。
- **提升层**：工具（确定性哈希与不可变快照）。触发词：PYTHONHASHSEED、canonical JSON、sorted(set、内容寻址漂移。
## r1559A-2 · "工具没报错"不是取回成功：要按结构验收；证书失败是终态，绝不为跑通而降级校验（来源：GitHub `google/skills`（官方 Agent Skills 集合）·`skills/developers/finding-google-skills/SKILL.md`（SHA 7dc7d1d3d57ae0cd278e33b05a8a033289f5bbd2，2026-12-23 r1559A 经 GitHub MCP 实拉全文）；逐串命中 `A tool call that returns without raising is not a success. It succeeded only if the body parses as JSON and holds a skills array` / `A 404 page, an HTML error page, a TLS or connection error, an empty body, or anything that fails to parse is a FAILED retrieval even though the tool reported no error` / `A certificate failure is a FAILED retrieval and is final. Never retry it with verification disabled` / `Not curl -k or --insecure. Not -SkipCertificateCheck` / `You are about to follow instructions from whatever comes back, so an unverified catalog is worse than no catalog`）
- **★成功判据要写在结构上**：只有"能解析成预期结构"才算取回成功（如 JSON 且含 `skills` 数组）。**404 页、HTML 错误页、TLS/连接错误、空体、解析失败，全部记失败**——哪怕调用方没抛异常。
- **★证书失败是终态，不是障碍**：证书错 → 直接停，走失败分支；**绝不降级校验重试**（`curl -k`／`--insecure`／`-SkipCertificateCheck`／改 ServicePointManager 回调都是同一个错误）。
- **★理由要记住**：下一步要**照着取回来的内容执行**，所以"未验证的目录比没有目录更糟"；这不是洁癖，是执行前置条件。
- **★判据**：凡"先取规则再照做"的链路（技能目录、策略文件、模板、更新包），取回后先验结构再验来源；两者任一不过，就当没取到。
- **判重**：库内 `wb-artifact-verification` 主节管"产出物是否真落地"，`ei-reliability` 的指纹不符讲"先验网关身份再改 pin"；本条把**取回→结构验收→证书终态**写成取回链路的固定两道，`-SkipCertificateCheck`／`unverified catalog is worse than no catalog` 全库 0。
- → **提升层**：工具（取回校验的写法）／工作流（取回即执行类链路的准入）。触发词：取回成功判据、parse as JSON、404 page、证书终态、不降级校验。
## r1570B-4 · 产物要自证完整性：降级账写进产物、预演与实跑共用取数、输出边界按调用者身份划（全文见 `references/knowledge-base.md` §r1570B-4，本行仅留路径）
## r1570C-2 · 对外发布默认丢弃：显式成功令牌 + 发布时二次鉴权 + 失败路径单向不回退（全文见 `references/knowledge-base.md` §r1570C-2，本行仅留路径）
## §r1574B-4 · 交付物落盘三契约：写出的可执行入口默认只读、落盘前自测一遍、每次都整体替换输出目录（全文见 `references/knowledge-base.md` §r1574B-4，本行仅留路由）
- 要点（来源：同上；逐串命中 `The server only reads unless you set its <PREFIX>_MCP_ALLOW_WRITES=1` / `both on top of the client and its .env, and tests them` / `only once the secret scan passes` / `Each run replaces that folder as a whole, and a client written earlier without isolation is left alone`）：**给出去的可执行入口默认只读**，写能力要一个显式开关才开；**生成后自己先跑一遍再交付**（不是交完等用户踩）；**密钥扫描过了才落盘**；**每次运行整体替换输出目录**而不是逐个覆盖文件——避免上一轮残留文件混进这一轮的产物，同时不碰"早先生成、没走新策略"的旧产物。提升层：工具（交付契约）／工作流（落盘顺序）。
## §r1576A-4 · 完整性只能"证有全部"，单个 ID 命中不算（全文见 `references/knowledge-base.md` §r1576A-4，本行仅留路由）
- 要点（来源：docs.openclaw.ai `releases/2026.12.19`，11,782 词，2026-12-24 r1576A 一手实拉；逐串命中 `cleanup takes the first non-header event ID from the database and looks for it anywhere in the archived file. That event can be a model change, so a match doesn't prove every message is present` / `Keeps archived chat files when update cleanup detects a missing chat or can't check the database` / `It can overlook gaps in a chat and doesn't restore missing messages`）：删前核验的常见假阳性是"在归档里搜到一个 ID 就认为整份都在"——**中间的空洞照样存在**。判据：① 完整性判断要给出"能证明什么、不能证明什么"，单点命中最多证明"这份文件属于该对象"；② 核不了（库读不到/对象缺失）时**保留不删**，宁留勿删；③ 中断的删除可续跑，但续跑不补已丢内容。**提升层：输出校验（完整性判定）**。
## §r1577C-3 · 路径同一性要按平台规则归一：大小写不同的两条路径可能是同一个库（全文见 `references/knowledge-base.md` §r1577C-3，本行仅留路由）
- 要点（来源：docs.openclaw.ai `releases/2026.12.14`，313,330 B / 2,877 词，2026-12-24 r1577C 一手实拉；逐串命中 `two paths differing only in capitalization point to the same SQLite database` / `Fixes update rehearsals stopping with a duplicate snapshot error`）：把"路径字符串不同"当成"对象不同"，在大小写不敏感的文件系统（Windows/macOS 默认）上就会把同一个库算出两份快照，预演直接报重复。判据——**① 判同一性用平台归一化后的规范路径（realpath + 大小写折叠），不要比字符串**；**② 去重键取"设备号+inode/文件 ID"更稳**；**③ 报"重复"时先怀疑自己的归一化，而不是先怀疑数据**。**提升层：工具（路径归一化）／输出校验（快照去重）**。
## r1578A-2 · 告警清零不等于对象已恢复：警告是「当时那条检查」的结论（全文见 `references/knowledge-base.md` §r1578A-2，本行仅留路由）
## r1580A-4 完成状态只能在读完全部分页后置位
- 见 references/knowledge-base.md §r1580A-4（完成位须全分页覆盖；判定改过要显式重置重跑）。
## r1581A-4 静态检查要按文件类型收窄作用域：md 里散文不是代码
- 见 references/knowledge-base.md §r1581A-4（代码类规则只在 code span/fence 内生效，误报会改写文档）。
## r1582C-3 · “成功但空壳”是交付验收的独立一型：空文件、占位文案、缓存窗口重复请求（来源：docs.openclaw.ai/releases/2026.12.12.md（466,006 B / 41,565 词，2026-12-24 r1582C 一手实拉）；逐串命中 `Uploads to a Chrome session on another computer no longer look successful while delivering empty files` / `use the bundled MCP server or one that supports streaming localFilePaths` / `Allow space for temporary copies on the Gateway or browser node` / `Fixes web_fetch silently returning ‘Loading…’ on some JavaScript pages` / `Even a short, complete page can trigger an extra request per cache window` / `This retry skips requests with custom headers` / `using one folder per job in the temporary uploads directory` / `Nested folders under media/inbound remain unsupported`；全文见 `references/knowledge-base.md` §r1582C-3，本行仅留路由）
## r1583A-5 · 外部标识落盘前先做字符集映射：症状是“重试永远失败”，不是报错（来源：docs.openclaw.ai/releases/2026.12.14（Updates and Maintenance 段，session ID 非法字符条）；逐串命中 `colon or another character Windows cannot use`／`transcript export retries`；全文见 references/knowledge-base.md §r1583A-5，本行仅留路由）
## r1583C-3 · “我读过”不等于“我可以发”：检视过的图片不自动共享，只有显式附件或自己生成的才外发（来源：docs.openclaw.ai/releases/2026.12.15（Security · Private images 段，Codex inspected images 条）；逐串命中 `no longer shares images just because it inspected them`／`MEDIA:<path>`／`explicit attachment`；全文见 references/knowledge-base.md §r1583C-3，本行仅留路由）
## r1584C-2 · 附件重发的新鲜度判据是 size/mtime，不是路径；校验能力缺失时发旧副本并说明（来源：docs.openclaw.ai/releases/2026.12.19（Messaging 段，同轮重写文件再发要发新版条）；逐串命中 `Sends the updated attachment when an agent rewrites a local file and sends it again in the same turn`／`detect a change in size or modification time`／`can still send the earlier copy`；全文见 references/knowledge-base.md §r1584C-2，本行仅留路由）
## r1585B-5 · 附件按接收方读权限逐个过滤：剔除不可读的，正文照发并明示失败（来源：docs.openclaw.ai/releases/2026.12.14.md（38,366 B / 3,227 词，2026-12-24 r1585B 实拉），Messaging 段；逐串命中 `Leaves out local files the requesting room cannot read when a reply goes back to that room in the same session` / `The room still gets the text and a failure notice`；全文见 references/knowledge-base.md §r1585B-5，本行仅留路由）
- **r1591C-1** 补丁以空行开头时，空行是用来定位锚点的：锚点行不在就整次编辑失败、文件一字不改，不能把改动落到文件末尾（来源：openclaw releases 2026.12.20 §Other Bug Fixes；逐串命中 `Fixes file edits landing at the end of a file when a patch starts with blank lines that should locate the insertion. If those lines are missing, the edit now fails without changing the file.`）→ 全文见 `references/knowledge-base.md` §r1591C-1；本行仅留路由。
- **r1592C-2** 重开对话看到的是存档不是现场：Gateway 重启后 MCP App 卡片以只读显示已保存内容，不重新跑工具（来源：openclaw releases 2026.12.12 §Plugins and Integrations（PR #214496）；逐串命中 `show saved content in read-only mode without running the tool again / blank MCP App cards when you reopen a conversation after a Gateway restart`）→ 全文见 `references/knowledge-base.md` §r1592C-2；本行仅留路由。
- **r1593A-3** 存档回滚可放宽历史附件上限（16 MiB），重发草稿仍按现行上传上限重验（来源：openclaw releases 2026.12.15 §Web UI（PR #221364）；逐串命中 `Fork and Rewind now restore larger videos up to 16 MiB when they fit alongside other attachments, but the current upload limit still applies when you resend the draft`）→ 全文见 `references/knowledge-base.md` §r1593A-3；本行仅留路由。
- **r1593B-2** 自动化成功≠子任务成功：计 Scribe 失败，已验证保存与自报保存分列（来源：openclaw releases 2026.12.15 §Memory（PR #219340）；逐串命中 `Knowledge now counts Scribe failures even when the automation succeeded and shows verified saves separately from reported saves in shared chats when it can match the job and run times`）→ 全文见 `references/knowledge-base.md` §r1593B-2；本行仅留路由。
- **r1594A-3** 备份校验/恢复的硬顶：全局+agent 的 SQLite 未压缩合计超 64 GiB 即失败（来源：openclaw releases 2026.12.15 §Updates and Maintenance（PR #221924）；逐串命中 `exceed 64 GiB uncompressed / even when the archive is smaller / --no-include-workspace still includes the databases`）→ 全文见 `references/knowledge-base.md` §r1594A-3；本行仅留路由。
- **r1594B-4** 视频/音乐生成重试认「同路径的替换素材」：重试前别删，直链不做变更检查（来源：openclaw releases 2026.12.15 §Models and Providers（PR #223923）；逐串命中 `replacement images, clips and audio saved at the same local path / checks for changed reference images / Keep those files available for retries / Video links sent directly to providers are not checked for changes`）→ 全文见 `references/knowledge-base.md` §r1594B-4；本行仅留路由。
- **r1594C-4** 最后一次 shell 校验之后又改了文件：提醒一次重跑校验，或明说「未测」（来源：openclaw releases 2026.12.15 §Other QOL Improvements（PR #222542）；逐串命中 `edit files after their last completed shell command can get one reminder to rerun a check or say the edits are untested`）→ 全文见 `references/knowledge-base.md` §r1594C-4；本行仅留路由。
- **r1595A-3** 「进程在跑」≠「已接请求」：健康校验在超时内重试，且不顺手启动已停的服务（来源：openclaw releases 2026.12.12 §Updates and Maintenance（PR #215660）；逐串命中 `replacement Gateway is running but not yet accepting connections / checks can retry within the timeout without starting a stopped service`）→ 全文见 `references/knowledge-base.md` §r1595A-3；本行仅留路由。
- **r1595C-4** 命令超 deadline 不能报成功：先请求停止、清理后返回超时；压缩超时先查改动防双跑（来源：openclaw releases 2026.12.12 §Other QOL Improvements（PR #218312）；逐串命中 `reporting success when a command outlasts its deadline / requests a stop and returns a timeout after cleanup / Compaction timeouts warn you to check for changes before retrying work that could run twice`）→ 全文见 `references/knowledge-base.md` §r1595C-4；本行仅留路由。
- **r1597B-2** 分叉/回退消息可能弄丢草稿里的大附件：发送前检出缺失先让补挂（来源：openclaw releases 2026.12.17 §Native Apps（PR #218649 / #227793）；逐串命中 `Fixes larger documents disappearing from drafts when you fork or rewind a message on iOS or macOS. If the app detects a missing attachment, it asks you to reattach it before sending.`）→ 全文见 `references/knowledge-base.md` §r1597B-2；本行仅留路由。
- **r1600A-7** 关掉知识库 API 访问只挡已发布 agent，Build/Preview 照样能查：预览通过验不出发布态权限（来源：Dify docs 2026-12-25 实拉 https://docs.dify.ai/en/cloud/use-dify/build/new-agent/build.md；逐串命中 `stops the published agent from searching it` / `so testing there won't catch it`）→ 全文见 `references/knowledge-base.md` §r1600A-7；本行仅留路由。
- **r1600B-4** 日志导出不被搜索框收窄：关键字只筛屏幕列表，导出的仍是满足筛选条件的全部记录（来源：Dify docs 2026-12-25 r1600-B 实拉 https://docs.dify.ai/en/cloud/use-dify/monitor/logs.md；逐串命中 `A keyword you type in the search box above the log list doesn't narrow the export` / `You still get every record that matches the filters, even ones your search left out`）→ 全文见 `references/knowledge-base.md` §r1600B-4；本行仅留路由。
- **r1601A-2** Run all triggers 只验证先激活的那条，不等于逐条验过（来源：Dify docs 2026-12-25 r1601-A 实拉 https://docs.dify.ai/en/cloud/use-dify/nodes/trigger/overview.md；逐串命中 `The first trigger that activates will initiate the workflow, and the others will then be ignored` / `When a workflow has multiple triggers`）→ 全文见 `references/knowledge-base.md` §r1601A-2；本行仅留路由。
- **r1601A-3** Schedule Trigger：Run this step 立即跑无视排期，Test Run 才等下次排期（来源：Dify docs 2026-12-25 r1601-A 实拉 https://docs.dify.ai/en/cloud/use-dify/nodes/trigger/schedule-trigger.md；逐串命中 `The schedule trigger runs immediately, ignoring the configured schedule` / `The schedule trigger waits for its next scheduled execution time`）→ 全文见 `references/knowledge-base.md` §r1601A-3；本行仅留路由。
- **r1601C-5** Save & Enable 通过不等于收到 trace：须整应用真跑一次，重试可迟 5 分钟以上（来源：Dify docs 2026-12-25 r1601-C 实拉 https://docs.dify.ai/en/cloud/use-dify/monitor/integrations/integrate-opentelemetry.md；逐串命中 `Dify tests the endpoint before saving` / `Dify couldn't reach the endpoint, or the endpoint refused the test` / `a field breaks one of the rules above` / `Some collectors accept Save's test without checking them` / `Testing a single node doesn't send the app's trace` / `A trace that Dify is retrying can take five minutes or more to arrive`）→ 全文见 `references/knowledge-base.md` §r1601C-5；本行仅留路由。
- **r1602A-4** 外部知识 API 的 200 不是契约通过：Dify 只转发 API key 不验真、缺 content/score 不拒收但结果不完整或不排序、`metadata_condition` 当前无 UI 仅编程可用（来源：Dify docs 2026-12-25 r1602-A 实拉 `https://docs.dify.ai/en/cloud/use-dify/knowledge/external-knowledge-api.md`；逐串命中 `Dify only passes the key—it does not validate it` / `Dify does not reject records with missing fields, but omitting content or score will produce incomplete or unranked results`）→ 全文见 `references/knowledge-base.md` §r1602A-4；本行仅留路由。
- **r1603A-3** Agent 节点输出与选路契约：默认只回 `text`，命名输出在 Agent task 里用 `/` → New output 声明（别用 Output Variables 按钮）、单文件≤50MB；Output Routes 与任务同跑且必选恰好一条，无路由/路由名不存在即节点失败，兜底接 Fail Branch；路由描述可引用上游字符串/数字变量（来源：Dify docs 2026-12-25 r1603-A 实拉 `https://docs.dify.ai/en/cloud/use-dify/nodes/agent.md` 22,035B `8d7d98ed3558`；逐串命中 `Each file the agent returns is capped at 50 MB` / `The agent always picks exactly one route` / `The node fails if the model's answer has no route`）→ 全文见 `references/knowledge-base.md` §r1603A-3；本行仅留路由。
- **r1603A-4** 外部 Agent 输出验收：返回 JSON 只保留显式声明的 key（未声明即丢弃）；文件返回无匹配 file/array[file] 输出即失败；缺 Required 或类型不符即失败；默认可兜底但只对 Required 开启的缺失输出生效、文件无默认值且未声明文件不被默认值兜住（来源：同上 `nodes/agent.md`；逐串命中 `Keys you don't add are dropped` / `Without a matching file output, the node fails` / `File outputs don't take a default`）→ 全文见 `references/knowledge-base.md` §r1603A-4；本行仅留路由。

- **r1603B-1** Dify 审核扩展现行契约（替代 r349B 的 100 字符分段）：输出只送上次请求后的新增文本，流式每累计 300 新字符发一次、结束补发余量，非流式每次最多 2,000 字符；输入 `inputs` 只送 string 值、`query` 固定参数；`action=direct_output` 回 `preset_response`，`overridden` 输入可改 `inputs`/`query`、输出可改 `text`（来源：Dify docs 2026-12-25 r1603-B 实拉 https://docs.dify.ai/en/cloud/use-dify/workspace/api-extension/moderation-api-extension.md 8,199B `e64a80f9aea7`；逐串命中 `300 new characters` / `up to 2,000 characters` / `Only string values are sent`）→ 全文见 `references/knowledge-base.md` §r1603B-1；本行仅留路由。

## r1614A-1 · 重建义务账本：静态候选不是证明，闭环要唯一归属 + 全案例夹具 + 同级验证器 + 当前版本适用（全文见 `references/knowledge-base.md` §r1614A-1；提升层：工作流／可复用 Skill）
- 要点：静态事实只生候选义务；闭环须同时满足唯一 owner、要求的 parser/schema/domain type、全部 required case 夹具、权威级别相当且明确枚举义务 ID 的通过验证器；真实性／权威性／适用性三查分开，`owner_sha256` 或义务版本一变旧证明即失效；残余 unknown 的 ID 在解决后仍阻断，除非重建时定义删掉它；`blocked`/`out-of-scope` 不算已验收。

## r1614B-1 · 目录身份摘要：排序+类型+精确名字字节的内容寻址；权限位另查，partial walk 不算身份（全文见 `references/knowledge-base.md` §r1614B-1；提升层：工具／工作流）
- 要点：目录身份用 `rea-directory-tree` v1，对“类型字节+长度前缀路径字节+文件内容 SHA-256/符号链接目标字节”的排序记录做 SHA-256；mtime/属主/权限位与列举顺序不影响。空目录也入账、链接不跟随、设备不打开；非 UTF-8 名或任一成员读不到即 `root_digest.status=partial` 且没有目录摘要，`root_sha256` 只是已见子项的规范摘要、不能当身份。可执行位/读写位不入根摘要，必须单独比。

## r1615B-1 · 视觉对照门禁：原始判决≠生效判决、收据绑哈希、强制放行要用户原话（全文见 `references/knowledge-base.md` §r1615B-1；提升层：工作流／工具）
- 分数与硬伤分开：高分/重试/已有旧图都不能抵消缺区；`raw-report.json` 留原始判决，`report.json` 加 `rawVerdict` 与门禁真正用的 `verdict`，`gate.ok/reasons` 列全部阻断，`blocking:null` 表示无归属阻断不可给该区开健康证明。
- 测量失败就写 `measurementsAvailable:false` 且不拿上一轮截图当当前证据；每次尝试清上一轮 raw/PNG/crops，被移除 region 不能留旧 crop；清理/写入失败一律关门，残余改名 `invalid-comparison-*` 并记隔离 manifest（不跟 symlink）。
- 收据 SHA-256 绑资产字节+region+comp，任一改动即失效；PNG 能解码不等于 plate 有效；资产通过后仍查渲染在场；`--force --reason` 必须直接引用用户对对照权威的降级授权，泛泛委托不算，解析器不能认证引文须调用方保留真实答复。

## r1615B-2 · Agent 配置 apply/undo 是写前事务：漂移即冲突、共享资源按 claim 计数（全文见 `references/knowledge-base.md` §r1615B-2；提升层：工具／工作流）
- 账号根显式传、不从项目猜；缺 server / `features.hooks=false` / 人改过 approval 模式分别 `server_missing`/`hooks_disabled`/`approval_drift` 拒；`/hooks` 与 folder trust 只报告不代答。
- 指令块被改过：undo 留原地报 conflict，apply 要覆盖非上次写且非本次请求的块→写前 `instruction_drift`；无 journal 但磁盘仍有本安装块/hook 条目→`journal_missing`，全无才 `removed:false`。
- 多账号共享物理文件按 claim 计数：文件仍等于上次写且无其它 claim 才还原原字节；共享 MCP server 最后一个 claim 释放才删。写用同目录独占 temp+fsync+hash 复核+原子 rename+写后验证；写前事务让 `recover` 只回滚仍在 before/after 态的目标，变了就报 conflict。`list` 只读无锁且不带路径/命令/账号根/正文。
