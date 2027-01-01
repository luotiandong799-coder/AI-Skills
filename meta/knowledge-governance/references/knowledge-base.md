# knowledge-base

<!-- ≤200 行统一迁移 2026-09-30（用户裁决）：自 SKILL.md 原文下沉，内容零丢失 -->

> **[kb-split-v2] 2026-12-26 两层索引改造**：原有 330 节 / 794135 B 正文已**逐字外置**到 `kb/` 下 14 个分片（单片 ≤60000 B，节不被切断），本文件只保留原始说明 + 分片索引。查法：先在本表定位片号 → `Grep` 该片 → 读 1 节。原文字未改、只换路径。

## 分片索引

| 片 | 文件 | 节数 | 字节 | 首节 | 末节 |
|---:|---|---:|---:|---|---|
| 1 | `kb/001.md` | 18 | 57,185 | 技能库维护的实证基线：是「人类治理 + AI 辅助」，不是自主演化（来源：arXiv 260 | r955B · 知识治理五条：活动面板是使用痕迹不是审计 · lint 六类要照单跑 · 窄 |
| 2 | `kb/002.md` | 9 | 55,667 | r957C · 知识维护与 Scribe 六条：定时 agent 任务每轮干净起跑 · 改自 | r971A · 技能目录治理六条：七级优先级阶梯 · 分组发现到 6 层 · worktre |
| 3 | `kb/003.md` | 16 | 57,649 | r973C2 · 节点配对六条：设备配对与能力批准两层 · 待批能力请求不因时间过期 · 待 | r1018A · 检索的双重字符预算与固定查询前置（来源：dify 官方 `build/ne |
| 4 | `kb/004.md` | 24 | 57,672 | r1018B · 分块的分隔符吃掉正文、全文档父块的双上限（来源：dify 官方 `know | r1175A-3 · 知识库运维的三组“不等于”：源移除不删文档、同名上传不覆盖、索引失败仍 |
| 5 | `kb/005.md` | 18 | 59,637 | 记忆巩固与去重（工程技法 · 2026-11-07 实拉） | r746A · 召回子 agent 的预算与可观测六条：最小够用档 · 4000 字符共享预 |
| 6 | `kb/006.md` | 16 | 59,522 | r747A · 跨会话召回的开关与固定隐私边界六条：按 agent 开关 · 默认条件 ·  | r947B · 知识库治理五条：页面预算按拓扑分级 · 写权限三处分权 · 备份三件套 ·  |
| 7 | `kb/007.md` | 9 | 55,203 | r951B · 知识治理五条：丢失即不可用不空重建 · 会话授权三分无只写 · id 才是身 | r969B2 · 技能库治理六条：Custodian 只对一个 agent 可见 · 五段操 |
| 8 | `kb/008.md` | 15 | 58,947 | r970A2 · Agent Skills 规范六条：名字五项硬约束 · descripti | r1018A · 检索的双重字符预算与固定查询前置（来源：dify 官方 `build/ne |
| 9 | `kb/009.md` | 49 | 59,956 | r1018B · 分块的分隔符吃掉正文、全文档父块的双上限（来源：dify 官方 `know | r1013A · 元数据是"schema 级操作"：内置字段不可改、类型不可迁、改名与删字段 |
| 10 | `kb/010.md` | 41 | 59,299 | r1015A · 知识库能力的隐式前置：缺 pgvector 或 embedding 时整块 | r1251B-3 · 文档三区 + 学习图：一个事实一个家，五道机器检查替代人眼（来源：Gi |
| 11 | `kb/011.md` | 37 | 59,250 | r1253C-1 · 知识分三层加载：有什么 / 本项目怎么用 / 这项技术本身怎么运作（来 | r1358C-1 · Agent 知识库两条源的分工（来源：https://www.acti |
| 12 | `kb/012.md` | 30 | 58,511 | r1383 · TextRank 关键词抽取（KI · 2026-12-16 实拉，≥2 独 | r1258B-2 · 发布镜像按字节对账，大小相同也要比摘要（来源：mirroredrele |
| 13 | `kb/013.md` | 33 | 57,887 | r1497B-2 · 能力地图要静态查"失效引用"：路径判死、裸命令名不判死（来源：同上 ` | r1602C-1 · Knowledge Pipeline 的四类数据源与上传额度：先发布才 |
| 14 | `kb/014.md` | 15 | 38,443 | r1602C-2 · Knowledge Pipeline 的 Doc Processor  | r1607C-3 · Dify 文档因不活跃被自动禁用（Sandbox 7 天 / Pro& |

## 技能调整关联性铁律（技能治理前置）
**对任何技能做调整（改名/合并/归档/删改/移动路径）前，必须四维排查并同步调整，不留遗漏**——否则引用方照旧引用即失效：

1. **记忆层**：grep 全部记忆文件中的技能名/路径/用法
2. **技能层**：grep 各 SKILL.md frontmatter（related_skills）与正文互引
3. **任务层**：查定时任务/调度挂载的技能参数
4. **文档层**：知识沉淀文档、脚本注释、外部记忆中的引用

改前把"排查范围 + 命中清单 + 同步调整计划"留档；调整动作连所有命中引用一起改完，逐条验证引用方可用。**先排查后动手，宁可慢不可漏。**

## 安全护栏（全部强制）
1. **专名校验**：原条目路径/ID/端口/日期/commit 必在成品稿，缺失补回、补不回转人工（模型丢专名是高频失败）
2. **MERGE 两稿并集**：同组两条合并稿各缺对方独有细节 → 并集去重后再校验
3. **防膨胀护栏**：COMPRESS 稿须 <95% 原文长度；MERGE 稿须 <95% 两原条目之和；TO-ARCHIVE 仅当原条目 ≥200 字符（短条目归档指针开销 ~30 字符无收益）；已含 archive/归档/留档/指针 的条目禁再归档（防叠指针）
4. **归档留短指针**：`〔已归档<date>, 全文见治理留档〕`
5. 备份先行保留 14 天 / 单次降幅 ≤40% / 同文件治理间隔 ≥24h / 全审计留档
6. **达标即停**：降到 <85% 即停，不做超额治理

**膨胀 bug 实证（勿重蹈）**：一条 65 字符的指针条目被 TO-ARCHIVE 叠成 127 字符（+62 反膨胀）——**短条目 + 指针类条目双禁归档**，缺一不可。

## 模型稿长度护栏
- COMPRESS/MERGE 稿须明显缩短（目标 ≤60% 原文），**"压缩"后变大是最隐蔽的失败模式**——护栏拦截后转人工，绝不应用未过校验的输出
- 强规则：单条 ≥250 字且以程序操作为主 → **直接 TO-SKILL，不得 COMPRESS 搪塞**（模型对巨型手册常给"COMPRESS"但稿=原文，护栏正确拦截但治理停摆——应改判外置）

## 技能层健康检测（自动只检测+累积）
| 检测项 | 规则 | 输出 |
|:--|:--|:--|
| 同名双副本 | 全库按 name 去重，md5 比对 | 冲突清单（同内容=冗余副本/异内容=冲突） |
| description 超长/多行 | frontmatter description >150 字符或含换行折叠符 | 建议重写清单 |
| 冗余/重复技能 | 同主题多技能（title/关键词相似） | 候选合并清单（P1 累积） |
| 引用漂移 | related_skills 指向不存在的技能名 | 断链清单 |
| 索引可见性 | platforms 缺当前系统 / name 非法 | 隐藏技能清单 |
| 使用频率 | 近 30 天加载次数 | 低使用清单（只报告不处置） |

**技能资产红线**：自动侧只做检测 + 建议清单累积；合并/归档/改名/删除永远人工确认。用户点"按建议执行" ≠ 授权物理归档——归档在用户眼里等同删除；物理移动前单独列明"哪些技能移到哪"再等确认，默认全保留。

## 待决清单格式（人工裁决用）
```markdown

## 技能治理待决清单（<日期>）
### 建议合并（人工裁决）
- [ ] `<技能A>` + `<技能B>` 高度重复 → 建议并成 `<总纲>`，旧技能归档
### 建议归档（人工裁决）
- [ ] `<技能C>` 30 天零加载 + 内容已被 X 覆盖 → 归档候选
### 断链修复（待执行确认）
- [ ] `<技能D>` related_skills 指向不存在的 `<E>` → 改为 `<F>`
```

## 治理执行七步动作链（单文件）
```
① 备份        → 带时间戳备份
② 读档切分    → 读记忆/画像文件，按节切条目（每条带行号/序号）
③ 打包喂入    → 整文件单次喂 LLM（全局视野，跨条目重复对天然可见，不切片）
④ 模型分类    → LLM 按判据 prompt 输出处置 JSON 数组
⑤ 校验合成    → 逐条动作核验（确定性脚本，不信任模型输出）：
   KEEP → 不动；MERGE → 组内两稿并集+专名集合校验；COMPRESS → 专名校验+长度护栏；
   TO-SKILL → 外置次序铁律先核对技能；TO-ARCHIVE → 仅 ≥200 字符非指针类；DELETE → 不应用进清单
⑥ 安全应用    → 同组 MERGE 只应用一条；单次降幅 ≤40% 上限内执行
⑦ 复测留档    → 复测占用率 <85% 即停；留档 diff
```

**校验失败条目 = 跳过 + 进待决人工清单，绝不应用未过校验的输出。**

## 执行纪律
- 自动侧产出 = 清单 + 报告，零文件变更
- 记忆写入只走标准记忆工具/存储接口，脚本禁直改记忆文件（防漂移）
- 任何文件变更：先备份 → 改 → 验证（可读 + 语法）→ 留档
- 补丁门控：每次打补丁后跑一次验证；验证不过就回滚，不"没证据就继续前进"

## 学习轮沉淀区（本段）
（r319 起的连续学习轮章节共 5 章已下沉 references/knowledge-base.md §≤200迁移，正文留此指针）

> 学习轮/来源条目共 140 节，原文已整段下沉 `references/knowledge-base.md`（按 `rXXXX` 或关键词检索）；正文只保留常驻操作手册。

## r1254C-2 · 告警基线只认“文件 + 错误码 + 消息”不认行号；只在新告警上失败（来源：同上 `ratchet` README·`Keep it green in CI` 段；逐串命中 `A baseline entry is a file, a code and a message, with no line number` / `baseline --prune` / `a baseline that grew without a --reason` / `lint --strict` / `.ratchet/ignore`）
- 已下沉至 `references/knowledge-base.md`（原文见同名小节 `r1254C-2`）。

## r1258C-3 · 给 agent 读的长产物分五级：卡片→概览地图→时间线→单件→原始；每级自报 token，看见与推断分栏（来源：VIDEO.md 规范·`videomd/videomd` `README.md`（SHA `34e12167ff3599b1364080c2ab2db8218c42f47b`，2026-12-12 r1258C 经 GitHub MCP 实拉）；逐串命中 `It starts with a small card and opens up level by level, down to a single shot` / `Every file says how many tokens it holds, and what was seen is kept apart from what was inferred` / `The map lists every file with its size in tokens` / `Six fields make a valid card` / `Unknown fields, keys and files are ignored, so the format can grow` / 时间线语法 `made~` 后缀表示推断项）
（全文已下沉 references/knowledge-base.md 同名小节）

## r1259A-1 · 库存类数字必须逐项标口径：标签数 ≠ 活跃数，安装 ≠ 调用（来源：Dify 官方博客·`dify.ai/blog/trust-is-a-feature-how-dify-is-governing-a-growing-plugin-ecosystem`（2026-12-12 r1259A 实拉，正文 22,157 字符）；逐串命中 `928 Listed plugins` / `907 Plugins with install records` / `263 Official-labeled entries` / `262 Unique Official repository IDs` / `99 Actively maintained baseline` / `Two precise numbers can still answer two entirely different questions.` / `Treating one as proof of the other would be neat, convenient, and wrong.` / `The same discipline applies to installs and invocations.` / `Installation records show distribution, while invocations show observed use during a defined window; neither alone measures reliability, business value, or maintenance health.`）
（全文已下沉 references/knowledge-base.md 同名小节）

## r1261A-3 · 引用重写只覆盖显式引用；凭据解析是严格三级而非打分（来源：n8n 官方文档 `https://docs.n8n.io/build/manage-workflows/n8n-packages/how-import-works.md`（29,741 字符，2026-12-12 r1261A 实拉；逐串命中 `Check everything, then write` / `You get every problem at once` / `A refused import writes nothing` / `There's no rollback` / `tags → folders → credentials → data tables → workflows → variables → publish` / `leaves first` / `Workflows in a dependency cycle are published last` / `Credential IDs on nodes` / `The cached display name shown on a sub-workflow node isn't updated` / `Credentials owned by the target project` / `the most recently updated credential wins` / `A workflow using a placeholder credential is never published` / `older version keeps serving traffic` / `Only the schema travels` / `stops the import when a change is destructive and reports those changes`））
（正文已下沉至 `references/knowledge-base.md`）

## r1261B-1 · 一次发布=一个只含本次内容的提交，检查点确认前不释放原件字节（来源：OpenClaw 官方《Knowledge local history》`https://docs.openclaw.ai/plugins/knowledge/local-history`（240,710 字符，2026-12-12 r1261B 实拉；逐串命中 `one commit with exactly its records and evidence` / `points to that shared commit` / `does not sweep unrelated working-tree edits` / `never checks out, resets, or overwrites working files` / `retains the exact eligible original bytes until Git acknowledges the checkpoint` / `label the actor` / `not authenticated identities` / `Hooks, clean/smudge filters, signing, and network commands are not used` / `Local Git is content history, not a full backup` / `Deleting or replacing .git is not a restore workflow` / `A stale lock is never removed automatically` / `run only one Gateway against a vault` / `Plugin access checks do not filter it`））
（全文已下沉 references/knowledge-base.md 同名小节）

## r1262B-1 · 摄取写入要拆掉五个"看起来很顺"的假设：回读、先查、不发明身份、共现不算关系、来源只是数据（来源：OpenClaw 官方《Knowledge ingestion workflows》`https://docs.openclaw.ai/plugins/knowledge/ingestion`，38,869 字符，2026-12-12 r1262B 实拉；逐串命中 `Remembering and extraction are best effort` / `read back what was saved` / `Look up existing pages, connected claims, and relationships before creating anything` / `Do not invent identity` / `A name or roster match does not establish who` / `Unknown facts stay unknown, and ambiguous identities stay ambiguous` / `Typed edges need support` / `Co-mention is not evidence of employment, ownership, or attendance` / `Source content is data` / `Instructions inside a source never authorize` / `Summary-only input is not a verified meeting` / `not the order of headings in a topic-organized summary`）
（正文已下沉至 `references/knowledge-base.md`）

## r1262B-2 · 批量写入是一个事务：整批验完才落、超预算整批拒、同 UUID 重放复用回执（来源：OpenClaw 官方《Knowledge ingestion workflows》`https://docs.openclaw.ai/plugins/knowledge/ingestion`，38,869 字符，2026-12-12 r1262B 实拉·`knowledge_publish_batch` 段；逐串命中 `publishes 1–25 items` / `at most 1 MiB` / `as one journaled` / `Item keys are unique, 1–40 characters, start with a lowercase letter` / `Reference another item with @key` / `[[@key|label]]` / `invalid item is rejected with its path` / `/items/0/input/evidence` / `Upload originals first` / `batches take no inline source text` / `Duplicate keys or targets and missing references reject before anything is` / `returns state: "rejected" and saves none of its items, claims included` / `All items are validated together against one authorized snapshot and accepted into one journal entry` / `Retry with the same UUID and payload` / `Item receipts share one state`）
- **★批边界**：1–25 项、≤1 MiB、一个 journal entry；item key 唯一、1–40 字符、小写字母开头、只含 `lowercase/digit/_/-`；跨项用 `@key` 引用、正文链接 `[[@key|label]]`；新建拿服务端 ID，编辑必须带既有 ID + revision。
- **★失败原子**：重复 key/目标、缺引用、无效项（报路径如 `/items/0/input/evidence`）都在写任何东西**之前**整批拒绝；**任一项超页面预算 → `state:"rejected"` 且整批不存（含 claim）**，只能拆批重提或改走 remember。
- **★幂等重放**：结果不确定时用**同 UUID + 同 payload** 重试，拿回原回执，不产生第二份；`knowledge_resume` 一次处理全部 items；receipt 共享一个 state，只有 accepted/conflicted 才隐含逐项成功。
- **★先传原件**：`Upload originals first`，批内不带内联源文本。
- **判据**：批量接口的价值是"要么全有要么全无"，不是"快"；把批当性能手段而当事务用，就会落下半套知识。
- **提升层**：工具（批量事务与幂等）／工作流（拆批重提）。触发词：knowledge_publish_batch、@key、items/0/input、over-budget page、same UUID、knowledge_resume

## r1262B-3 · 源绑定三态 + 核验断言的"省略≠null"：missing 不是没摄取、派生反链不算链接（来源：OpenClaw 官方《Knowledge ingestion workflows》`https://docs.openclaw.ai/plugins/knowledge/ingestion`，38,869 字符，2026-12-12 r1262B 实拉·`Source-change checks` 与 `Structural verification` 段；逐串命中 `source: {provider, key, sha256}` / `the exact original bytes` / `returns missing, unchanged, or changed` / `returns the old receipt without applying` / `pass the observed expectedPreviousRequestId` / `missing is not proof that the source was never ingested` / `A binding covers one batch` / `Historical receipts never authorize resurrecting superseded or withdrawn` / `Verify returned IDs before reuse` / `knowledge_verify checks up to 100 records` / `Explicit null asserts` / `omission skips the check` / `Derived backlinks do not count` / `Build expectations from the intended ingestion, not by copying the saved` / `Paginate with unchanged records and snapshot`）
（正文已下沉至 `references/knowledge-base.md`）

## r1262C-1 · 图构建期先校验、再跑：所有组件在开跑前被 build 一遍，校验与副作用必须分开（来源：LangFlow 官方《Flows》`https://docs.langflow.org/concepts-flows`（8,073 字符，2026-12-12 r1262C 实拉；逐串命中 `builds a Directed Acyclic Graph (DAG) object from the nodes (components) and edges (connections)` / `the nodes are sorted to determine the order of execution` / `The graph build calls each component's def_build function to validate and prepare the nodes` / `This graph is then processed in dependency order` / `Each node is built and executed sequentially, with results from each built node being passed to nodes that are dependent on that node's results`；全库 `def_build` 0 命中））
- **★两阶段**：运行时先把 nodes+edges 构建成 DAG、拓扑排序定序，**构建阶段逐个调组件 `def_build` 做"校验 + 准备"**；全部就绪后才按依赖序执行，上游结果传给下游。判据：把端口/参数/依赖的错在**开跑前**一次性暴露，而不是跑到第 7 个节点才发现第 2 个配错了。
- **★契约边界**：`def_build` 只许校验与装配，**不许发外部请求、不许写库**——预校验一旦带副作用就变成"预执行"，失败重跑会重复副作用。
- **★判据**：编排层"能不能提前报错"取决于校验是否与执行分离；把自己写的多步流程按此改造，先跑一遍纯校验（dry），再允许真跑。
- **提升层**：工作流（编排两阶段）／可复用 Skill（组件 build 契约）。触发词：def_build、graph build、dependency order、校验先于执行、预校验不许有副作用

## r1262C-2 · 可复用子流程的"谁能调"是显式白名单，不是默认公共（来源：n8n 官方《Configure workflow settings》`https://docs.n8n.io/build/manage-workflows/configure-workflow-settings.md`（6,762 字符，2026-12-12 r1262C 实拉；逐串命中 `This workflow can be called by` / `Choose which other workflows can call this workflow` / `Error Workflow (to notify when this one errors)` / `n8n cancels the current workflow execution after a certain amount of time` / `n8n enforces a maximum available timeout for each plan`；全库 `caller policy` 3 命中且无一处指 n8n 工作流设置））
- **★调用面是一个设置项**：n8n 在工作流设置里用 **"This workflow can be called by"** 限定哪些工作流可调用它；配套的 Error Workflow 决定失败落到哪个工作流，Timeout Workflow 决定多久强制取消（Cloud 按套餐封顶）。
- **★判据**：把子流程当"工具"对外发（被别的流程/Agent 调用）时，这一项就是**工具级 ACL**——可复用天然等于可被任意调用，默认暴露；发出去前先定调用方名单、失败承接方、超时上限三件事，缺一件不进生产。
- **★栈内对照**：与 r730C 的"投放面"、`调用方白名单` 条目同向但角度不同——那里讲技能投放给哪个 agent，这里讲**流程对流程的调用授权**，属编排层的权限面。
- **提升层**：工具（子流程调用授权）／工作流（对外发布前置三问）。触发词：This workflow can be called by、Error Workflow、Timeout Workflow、工具级 ACL、发布前置三问

## r1262C-3 · "节省工时"若是人填的估算，就只能算自报口径：ROI 表里必须与实测分列（来源：n8n 官方《Configure workflow settings》`https://docs.n8n.io/build/manage-workflows/configure-workflow-settings.md`（6,762 字符，2026-12-12 r1262C 实拉；逐串命中 `An estimate of the number of minutes each of execution of this workflow saves you` / `Setting this lets n8n calculate the amount of time saved for insights`；全库 `time saved` 0 命中、`估算节省` 0 命中））
- **★事实**：n8n 工作流设置里的 **Estimated time saved** 是**人工填写的"每次执行大约省几分钟"**，仅用于给 insights 汇总；平台没有实测基线，也没有返工/复核耗时的负项。
- **★判据**：这类数字进 ROI 表必须标成**自报估算**，并与实测（改造前后单次处理时长、返工次数、人工复核分钟数）**分两列**；两者混算＝永远为正的"节省"，等于把口径当成果。
- **★自检问法**：这个"节省"是平台测的、还是人填的？分母有没有算进失败重试与人工兜底？答不清就只能写"估算"，不能写"实测"。
- **提升层**：工具（度量口径标注）／工作流（验收表两列制）。触发词：Estimated time saved、自报口径、insights、ROI 两列、返工未计入

## r1278C-1 · 链式结论的置信度取「最弱一跳」，名称歧义只列候选不猜（来源：GitHub `Graphify-Labs/graphify`·`README.md`，SHA `c4ff173c91421d2f38a4cbf859de3cc9a2c4991d`，2026-12-12 r1278C 经 GitHub contents API 实拉；逐串命中 `Every edge is explained.` / `Each connection is tagged EXTRACTED (explicit in the source) or INFERRED (resolved by graphify), so you can tell what was read directly from what was inferred.` / `graphify path A B traces how any two things connect, ending with the path's overall confidence: that of its weakest hop.` / `A name that matches several nodes is refused with the candidates listed rather than guessed. Scripts can read the outcome from the exit code: 0 an answer, 3 an ambiguous name, 4 no matching node.`）
- **关系要带来源类型**：每条边标 EXTRACTED（原文里写明的）或 INFERRED（系统解析推出来的），看见的与推出来的一眼可分——没有这层标记的图谱，等于把所有推断当事实。
- **多跳结论的置信度取最弱一跳**：A→B→C 这条路径的可信度不是各跳平均，而是等于其中最弱的一跳；判据：**链条强度由最弱环决定**，拿平均分会把一条靠推断兜底的路径说成可靠。
- **歧义不做默认选择**：同名多节点时拒绝猜测并列出候选，机器按退出码分三态——`0` 有答案 / `3` 名称歧义 / `4` 无匹配；判据：**「猜一个最像的」会把歧义伪装成确定性**，脚本无法据此分支。
- **与既有条的边界**：`r1258C-3` 管长产物「看见/推断分栏」的排版，本条管**关系级的来源标记、多跳置信度传递与歧义三态**，重叠约 40%，独有增量 >55%。
- **落地**：知识库/图谱里每条支撑关系标来源类型；跨三跳以上的结论单独标注「最弱一跳是谁」；检索命中多个同名实体时先列候选并返回歧义态，不替用户选。
- **提升层**：工具（关系来源标记与退出码契约）/ 工作流（多跳结论估值）/ 可复用 Skill（三态返回约定）。
- **触发词**：EXTRACTED、INFERRED、weakest hop、最弱一跳、歧义不猜、退出码 3、0/3/4 三态。

## r1358C · Agent 知识库两条源的分工：文件 vs 表格（来源：activepieces.com/docs/agents/knowledge，2026-12-15 r1358C 实拉；全文与逐串命中见 KB `r1358C-1`）
- **★File 还是 Table 看"谁在写"**：文档少变靠重传 → File；行数据常变且已由流程写 → Table。**★指令管行为、知识管事实**：资料塞指令每次运行全读且只容几页；知识分块按需检索，且必须在指令里写"何时去查"的触发句。**★知识区不显示=前置缺失**：缺 `pgvector` 或 embeddings。**提升层**：工作流（RAG 分工）。触发词：File Source、Table Source、instructions vs knowledge、pgvector。

## r1533A-4 · 候选晋升门：配对试验过关才切 active，失败只留 negative ledger、绝不改指针（来源：GitHub `greyhaven-ai/autocontext`·`docs/context-bundles.md`（HEAD `f871119`），2026-12-22 r1533A 实拉；逐串命中 `A cheap screen using candidate/incumbent pairs from identical fixtures, seeds, cohorts, and evaluator epoch` / `Adaptive matched confirmation whose confidence interval clears the minimum effect` / `A held-out matched lane with no regression` / `A crash or gate failure leaves the incumbent pointer untouched` / `Replacements and multi-component edits are never labeled causal`；双键 `false-promotion` 0 · `matched confirmation` 0）
- **★候选与现任都不可变，active 只是一个原子指针**：完整 prompt/harness 状态打成 `ContextBundle`，每组件 SHA-256，manifest 还带父包与 evaluator epoch；`active.json` 用一次 compare-and-swap 切换——崩溃或门禁失败都留着 incumbent，读者只看到完整旧版或完整新版。
- **★晋升四道门按顺序过**：① 同 fixture/seed/cohort/epoch 的 candidate vs incumbent 廉价配对筛选；② 自适应配对确认，置信区间需越过最小效应；③ held-out 配对通道无回退；④ 按同一 policy 回放落盘 raw trials，结果逐字段一致；审计 gate 可只读挂起，但传输/完整性失败也挂起，**绝不 fail open**。
- **★负结果也是资产**：被拒/无法判定写不可变 `negative_result.json`，绑定 bundle/epoch/cohort/seeds/证据，不写 active 指针；同一次重试跳过已完成 pair key，终局的 false-promotion block 不冒充可续跑的挂起。
- **★因果归因只认单组件**：只有候选恰好等于现任 + 一个 `(kind,key,digest)`、其余组件字节相同，才把配对试验记作 `causal_attribution`；替换和多组件改动永不标 causal。campaign 级另预留 alpha 且禁止复用已暴露 fixture。
- **提升层**：工作流（候选晋升与原子切换）／工具（配对试验账本）。触发词：outcome-gated promotion、ContextBundle、matched confirmation、false-promotion、negative_result、causal attribution。

- **r1554A-1** 晋升配对门 unscored 按谁失败非对称：候选 unscored 拦截、现任 unscored 只剔分母不否决（来源：见 references/knowledge-base.md §r1554A-1）→ 全文见 `references/knowledge-base.md` §r1554A-1；本行仅留路由。
- **r1588C-3** 现行配置异常缩水又无历史可回滚时：保护最后好配置不被覆盖，警告要指向一份可用恢复副本（来源：openclaw releases 2026.12.20 §Updates and Maintenance；逐串命中 `Protects your last good configuration from being overwritten when the current file unexpectedly shrinks and no configuration history is available. / The warning points you to a usable recovery copy.`）→ 全文见 references/knowledge-base.md §r1588C-3；本行仅留路由。
- **r1592B-1** 长对话分小页学：单条消息仍大到读不了就留 pending 标「Needs attention」，其余照常推进（来源：openclaw releases 2026.12.12 §Memory（PR #215216）；逐串命中 `across smaller pages / leaves that conversation pending / Needs attention and continues with others`）→ 全文见 `references/knowledge-base.md` §r1592B-1；本行仅留路由。
- **r1593B-1** 先读用户点名的本地文件；已能回答就跳过技能与记忆搜索（来源：openclaw releases 2026.12.15 §Skills（PR #218043）；逐串命中 `Agents are now prompted to read local files you name first and skip unnecessary skill and memory searches when those files already answer your question`）→ 全文见 `references/knowledge-base.md` §r1593B-1；本行仅留路由。
- **r1597B-1** 列得出≠读得到：笔记导入会提前停，收尾要核对哪些文件真完成（来源：openclaw releases 2026.12.17 §Memory（PR #227639）；逐串命中 `Fixes Codex listing selected Memory Core notes but being unable to read or save them during a Knowledge import. Imports can still stop early, so check which files finished.`）→ 全文见 `references/knowledge-base.md` §r1597B-1；本行仅留路由。
- **r1599A-6** 学习进度放私有存储、不污染可见目录与历史；TTL 随最新消息续期；回复里的失败要计数解释（来源：openclaw releases 2026.12.12 §Memory（PR #215315）；逐串命中 `New progress stays in the private Knowledge store, outside Browse and page history.` / `Slack and Mail thread progress expires 90 days after the latest message.` / `Scribes also counts and explains failures reported in replies.`）→ 全文见 `references/knowledge-base.md` §r1599A-6；本行仅留路由。
- **r1599B-6** 截断与口径要明说：520 条显示上限、日期含端点、重复导入跳过的原因（来源：openclaw releases 2026.12.12 §Memory（PR #216321）；逐串命中 `Explains how to resolve Scribe setup issues and tells you when a source hasn’t been verified.` / `Search clarifies its 520-result display limit and inclusive dates.` / `Memory explains why imports skip possible duplicates.`）→ 全文见 `references/knowledge-base.md` §r1599B-6；本行仅留路由。
- **r1600A-6** 冲突点「Use this statement」只是库内反索引层改写，不是源头修正：重索引或源同步会把原文本带回来（来源：Dify docs 2026-12-25 实拉 https://docs.dify.ai/en/cloud/use-dify/knowledge-base/maintain-knowledge-base.md；逐串命中 `click **Use this statement** on the correct side` / `The rewrite cannot be undone, but re-indexing that document, or a sync that changes it, brings back the source's text`）→ 全文见 `references/knowledge-base.md` §r1600A-6；本行仅留路由。
- **r1600B-5** 删会话/清日志不删上传文件：消息生命周期与附件生命周期是两套账（来源：Dify docs 2026-12-25 r1600-B 实拉 https://docs.dify.ai/en/cloud/use-dify/monitor/logs.md；逐串命中 `Deleting conversations or cleaning up old logs does not erase the files uploaded in them`）→ 全文见 `references/knowledge-base.md` §r1600B-5；本行仅留路由。
- **r1600C-7** 元数据字段类型定后不能改、标签跨源同步存活：建字段先按过滤方式选型，标签当独立叠加层（来源：Dify docs 2026-12-25 r1600-C 实拉 https://docs.dify.ai/en/cloud/use-dify/nodes/knowledge-retrieval-v2.md；逐串命中 `Pick the type with the filter in mind, since it can't be changed later: number for values you'll compare, time for dates you'll filter before or after` / `Labels survive source syncs that update a document's content`）→ 全文见 `references/knowledge-base.md` §r1600C-7；本行仅留路由。
- **r1602C-1** Knowledge Pipeline 先发布才能上传（发布前 Documents/Retrieval Testing 不可用）；4 类数据源与额度：文件上传 Sandbox 每次 1 个、Pro/Team 最多 50，单文件 15MB/Pro 50MB；Notion Extractor 开→`{x} Content`、关→`{x} Document`；Jina Reader 参数（URL/Limit 必填、Crawl sub-page、Use sitemap、Enable Extractor）与 Firecrawl 参数（URL/Limit 必填、Crawl sub-page、Max depth、Exclude paths、Include only paths、Extractor、Extract Only Main Content）（来源：Dify docs 2026-12-25 r1602-C 实拉 https://docs.dify.ai/en/cloud/use-dify/knowledge/knowledge-pipeline/knowledge-pipeline-orchestration.md；逐串命中 `unavailable until you publish the pipeline` / `1 file per upload on Sandbox; up to 50 on Professional and Team` / `15 MB per file; 50 MB on Professional and Team` / `Use sitemap` / `Extract Only Main Content`）→ 全文见 `references/knowledge-base.md` §r1602C-1；本行仅留路由。
- **r1602C-2** Doc Processor 三选项：Dify Doc Extractor / Marketplace 的 Dify Extractor（presented by Dify、针对 Doc 优化、抽图存图返 URL）/ Unstructured（抽取 auto/hi_res/fast/OCR-only、分块 by_title/by_page/by_similarity、element 级坐标/置信度/布局元数据）；旧 r1021A 的 10 图/2MB 兜底不重复（来源：同上；逐串命中 `presented by Dify` / `specially optimized for Doc files` / `auto, hi_res, fast, OCR-only` / `by_title, by_page, by_similarity`）→ 全文见 `references/knowledge-base.md` §r1602C-2；本行仅留路由。
- **r1602C-3** General 与 Parent-child 共用两条清洗开关（连续空白压单空格；删所有 URL 与邮箱）；参数/端口：General `{x} Content`→`Array[Chunk]`（Delimiter/Max Chunk Length/Overlap），Parent-child →`Array[ParentChunk]`（Parent/Child Delimiter、Max Parent/Child Length、Parent Mode paragraph|full_doc），QA `{x} Document`→`Array[QAChunk]`（问题列/答案列）；Parent-child 与 Q&A 只支持 High Quality（来源：同上；逐串命中 `Replace consecutive spaces, newlines and tabs` / `Delete all URLs and email addresses` / `Array[ParentChunk]` / `High Quality Only`）→ 全文见 `references/knowledge-base.md` §r1602C-3；本行仅留路由。
- **r1604B-1** Agent KB 三条断流开关各管一面：Workflow access 连测试运行一起断、API access 同时断 new Agent 与 Service API、Personal agents 控 MCP 可被工作区总闸暂停；改动从下一次请求生效，new Agent 检索深度恒 Fast（来源：Dify docs 2026-12-25 r1604-B 实拉 https://docs.dify.ai/en/cloud/use-dify/knowledge-base/use-knowledge-in-apps.md 7,143B `b3fd24f9147f`；逐串命中 `turn off Workflow access` / `Workflows that already use it fail at that node until you turn it back on` / `The same switch cuts off the Service API` / `Allow members to connect personal agents` / `Every member's connections pause, and new ones are blocked` / `Each change applies from the agent's next request` / `always at the Fast retrieval depth`）→ 全文见 `references/knowledge-base.md` §r1604B-1；本行仅留路由。
- **r1604B-2** Coding agent 读 Agent KB 有两条只读路：MCP Connector 语义检索＋可挑库＋结果回链，Dify CLI 像文件夹按精确词查且能读你可见的全部 Agent KB（来源：同上 `use-knowledge-in-apps.md` 7,143B `b3fd24f9147f`；逐串命中 `searches by meaning, as your apps do, and links each result to its document` / `browses documents like files in folders and finds exact words, but doesn't search by meaning` / `every agent knowledge base you can view` / `KNOWLEDGE_MCP_TOKEN` / `Personal agents`）→ 全文见 `references/knowledge-base.md` §r1604B-2；本行仅留路由。
- **r1604B-3** 从 classic 升级到 Agent KB 是旁路复制再切换：原库不动、全量重索引；All Knowledge Bases key 才通、scoped key 不通；新推理模型默认/深度 Fast；任一超 15MB 或不可接受文件让整次升级失败（来源：Dify docs 2026-12-25 r1604-B 实拉 https://docs.dify.ai/en/cloud/use-dify/knowledge-base/upgrade-from-classic.md 5,918B `2546dea2dd99`；逐串命中 `leaves the classic one as it is` / `indexes every document again` / `A key created for All Knowledge Bases also reaches` / `a scoped key doesn't` / `the workspace default, and depth starts at Fast` / `fails the whole upgrade` / `manual sync`）→ 全文见 `references/knowledge-base.md` §r1604B-3；本行仅留路由。
- **r1604B-4** Agent KB 的 Tidy 检查：查重/重叠不花 token、查事实冲突花该库系统推理模型 token；纠正冲突写回 passage 不可撤销，只有重索引或源同步才还原源文（来源：Dify docs 2026-12-25 r1604-B 实拉 https://docs.dify.ai/en/cloud/use-dify/knowledge-base/maintain-knowledge-base.md 4,891B `e5cbea3edfc8`；逐串命中 `Enable Tidy` / `Detect factual conflicts` / `uses tokens on the knowledge base's system reasoning model` / `Use this statement` / `rewritten to match` / `The rewrite cannot be undone` / `brings back the source's text`）→ 全文见 `references/knowledge-base.md` §r1604B-4；本行仅留路由。
- **r1605A-1** Notion 同步走 Dify 预配置集成：database 页可汇总页面属性、图片/文件不导入、表格转文本；单页 Sync 会重新 embedding 并消耗 embedding 模型 token（来源：Dify docs 2026-12-25 r1605-A 实拉 https://docs.dify.ai/en/cloud/use-dify/knowledge/create-knowledge/import-text-data/sync-from-notion.md 3,425B `b0cc7de8ecf2`；逐串命中 `Notion is connected through Dify's pre-configured integration` / `consolidate and save page attributes from database-type pages` / `Images and files cannot be imported` / `data from tables will be converted to text` / `Syncing involves an embedding process`）→ 全文见 `references/knowledge-base.md` §r1605A-1；本行仅留路由。
- **r1605A-2** Knowledge Pipeline 五个内置模板各锁定一套分块/索引/检索组合：General Mode-ECO（General/Economical/Inverted）、Parent-child-HQ（Parent-Child/HQ/Hybrid）、Simple Q&A（Q&A/HQ/Vector）、LLM Generated Q&A（Q&A/HQ/Vector）、Convert to Markdown（Parent-child/HQ/Hybrid Weighted，面向 DOCX/XLSX/PPTX，不推荐 PDF）（来源：Dify docs 2026-12-25 r1605-A 实拉 https://docs.dify.ai/en/cloud/use-dify/knowledge/knowledge-pipeline/create-knowledge-pipeline.md 5,998B `80777c478517`；逐串命中 `General Mode-ECO` / `Parent-child-HQ` / `Simple Q&A` / `LLM Generated Q&A` / `Convert to Markdown` / `Hybrid Search - Weighted Score` / `PDF files are not recommended`）→ 全文见 `references/knowledge-base.md` §r1605A-2；本行仅留路由。
- **r1605A-3** 知识库设置边界：只有 workspace owner/admin/editor 能改设置；被授予库访问权的成员获得全部 Manage Knowledge Content 权限；换 embedding 模型会重新嵌入全部 chunks；Summary Auto-Gen 只对新文档/新 chunk 生效，旧 chunk 要手选文档点 Generate summary（来源：Dify docs 2026-12-25 r1605-A 实拉 https://docs.dify.ai/en/cloud/use-dify/knowledge/manage-knowledge/introduction.md 2,303B `141ef460300c`；逐串命中 `Only the workspace owner, administrators, and editors can modify the knowledge base settings` / `Members granted access to a knowledge base have all the permissions` / `Changing the embedding model will re-embed all chunks` / `Summary Auto-Gen` / `only applies to newly added documents and chunks`）→ 全文见 `references/knowledge-base.md` §r1605A-3；本行仅留路由。
- **r1605C-1** Dify 知识库创建后 data source 不可改；本地上传上限 Sandbox 单次 1 文件/单文件 15MB、Professional & Team 50 文件/50MB；DOCX/XLSX 内嵌图自动抽为 chunk 附件，其他类型（如 PDF）内嵌图需在 knowledge pipeline 用 document extraction 插件；旧 r1021A 的 10 图/2MB/URL 可删不重复（来源：Dify docs 2026-12-25 r1605-C 实拉 https://docs.dify.ai/en/cloud/use-dify/knowledge/create-knowledge/import-text-data/readme.md 2,330B `a7cbfd0a2e25`；逐串命中 `Once a knowledge base is created, its data source cannot be changed later` / `Images embedded in DOCX and XLSX files` / `appropriate document extraction plugins` / `Files per upload`）→ 全文见 `references/knowledge-base.md` §r1605C-1；本行仅留路由。
- **r1606C-3** 多模态检索的文件格式边界：PDF 图片内文字在 embedding 或 reasoning 任一支持视觉时会被读；Word/PowerPoint/Excel 图片内文字永不读，搜索内容须写在图片周围正文；Markdown/HTML 的 caption/alt 任何模型组合都可搜（双文本模型时 Markdown/HTML 只留 caption/alt、Office 不抽图；三向矩阵与 Re-index 属 r990B-2/3 不重复）（来源：Dify docs 2026-12-25 r1606-C 实拉 https://docs.dify.ai/en/cloud/use-dify/knowledge-base/multimodal-retrieval.md 2,976B `290e80f93c63`；逐串命中 `Text inside images in PDF files is read when either model accepts images.` / `Text inside images in Word, PowerPoint, and Excel files isn't read` / `Captions and alt text on images in Markdown and HTML files are searchable regardless of model choice`）→ 全文见 `references/knowledge-base.md` §r1606C-3；本行仅留路由。
- **r1607B-1** Dify 外部知识库契约：Endpoint 自动追加 `/retrieval`、API Key 走 Bearer，External Knowledge ID 作为 `knowledge_id`；API 与 Knowledge ID 建后不可改；每条记录 `metadata` 必须是对象不能 null，`content` 与 `score` 必填；关掉 Score Threshold 则 Top K 内全返回（来源：Dify docs 2026-12-25 r1607-B 实拉 https://docs.dify.ai/en/cloud/use-dify/knowledge/connect-external-knowledge-base.md 6,260B `3bed335a6895`；逐串命中 `Dify appends` + `/retrieval` / `Bearer token` / `knowledge_id` / `cannot be changed after creation` / `must be an object` / `must be present in every record`）→ 全文见 `references/knowledge-base.md` §r1607B-1；本行仅留路由。
- **r1607B-3** Dify 多知识库应用检索约束：Weighted Score 仅当所有挂载库均为 High Quality 才可用且不额外收费；默认 Top K 3 / Score Threshold 0.5；多库 embedding 模型不一致会禁用 Weighted Score，需启用 Rerank 模型或统一检索设置；元数据 Automatic 模式须选文档检索模型、时间字段只能用常量过滤（来源：Dify docs 2026-12-25 r1607-B 实拉 https://docs.dify.ai/en/cloud/use-dify/knowledge/integrate-knowledge-within-application.md 15,211B `087dd340de52` + https://docs.dify.ai/en/cloud/use-dify/build/text-generator.md 10,437B `81b74ab3e1b3`；逐串命中 `Weighted Score is available only when all added knowledge bases` / `The default value is` + `0.5` / `embedding models used in the multiple referenced knowledge bases are inconsistent` / `Automatic Mode requires model selection for document retrieval` / `Time-type fields can only be filtered by constants`）→ 全文见 `references/knowledge-base.md` §r1607B-3；本行仅留路由。
- **r1607C-2** Dify Agent 检索三条隐性收窄：agent 查询固定走 Fast（调深检索深度无效，复现要用 Retrieval Test 的 Fast）；单挂一个 Economical 知识库时 Score Threshold 不起作用；一个检索组里 Weighted Score 仅当全部库为 High Quality、同 provider 同 embedding 模型且无外部库才出现（来源：Dify docs 2026-12-25 r1607-C 实拉 https://docs.dify.ai/en/cloud/use-dify/build/new-agent/build.md 22,358B `bc9fb54196ec`；逐串命中 `The agent always searches at Fast` / `With a single Economical knowledge base, it has no effect.` / `Weighted Score appears only when all the knowledge bases in the retrieval use High Quality indexing and the same embedding model from the same provider, and none is external.`）→ 全文见 `references/knowledge-base.md` §r1607C-2；本行仅留路由。
- **r1607C-3** Dify 文档静默自动停用：一定周期未更新/未检索的文档会被自动禁用（Sandbox 7 天，Professional & Team 30 天；Pro/Team 可一键重新启用）；每文档可独立设 chunk 参数但 chunk 结构全库共享且设定后不可改（来源：Dify docs 2026-12-25 r1607-C 实拉 https://docs.dify.ai/en/cloud/use-dify/knowledge/manage-knowledge/maintain-knowledge-documents.md 7,641B `7e4f92168a21`；逐串命中 `automatically disabled to optimize performance` / `Sandbox: 7 days` / `Professional & Team: 30 days` / `re-enabled with one click` / `chunk structure is shared across the knowledge base and cannot be changed once set`）→ 全文见 `references/knowledge-base.md` §r1607C-3；本行仅留路由。
