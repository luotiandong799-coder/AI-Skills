
> **[kb-split-v2] 2026-12-26 两层索引改造**：原有 470 节 / 928230 B 正文已**逐字外置**到 `kb/` 下 16 个分片（单片 ≤60000 B，节不被切断），本文件只保留原始说明 + 分片索引。查法：先在本表定位片号 → `Grep` 该片 → 读 1 节。原文字未改、只换路径。

## 分片索引

| 片 | 文件 | 节数 | 字节 | 首节 | 末节 |
|---:|---|---:|---:|---|---|
| 1 | `kb/001.md` | 38 | 59,183 | r565B · 评测失效两条（来源：arXiv 2610.16067 / 2610.1588 | r601A · 自纠错收益必须按「挽回/破坏」两率分开报：聚合准确率掩盖破坏面，内部事后信号 |
| 2 | `kb/002.md` | 30 | 59,470 | r601A · 评分标准本身要过对抗验收：同模型写 gaming 答案骗不过 rubric  | r611C 下沉（站点一手：zenml.io/product/kitaru 深钻页全文，同源 |
| 3 | `kb/003.md` | 27 | 57,371 | r612A 下沉（GitHub 一手：gh api 单页实拉 20 仓 2,000 条，三形 | r634B · 拒绝不是安全的默认值：评测要同时计「过度拒绝」与「过度反应」，并用非对称成本 |
| 4 | `kb/004.md` | 29 | 59,296 | r635B · 无人值守自改进的两个可测前置条件，与安全评测的「两面分离」（arXiv 一手 | r649B · 评测效度五点（arXiv 一手 · 2026-10-29） |
| 5 | `kb/005.md` | 42 | 59,595 | r650A · 执行面 · 作用域来源 · 生成面契约 · 计量完整性（GitHub 一手  | r682C · 评测指标会反向惩罚安全行为：只核最终状态，把「破坏性动作前请求确认」记成多余 |
| 6 | `kb/006.md` | 23 | 54,833 | r683C · 交付物是「项目」不是「任务」：单任务基准测不出错误沿链继承（来源：expor | 九、实验可信度先验门：样本比例失配 SRM（2026-11-11 r735A 实拉，3 独点 |
| 7 | `kb/007.md` | 23 | 59,764 | 十、配对显著性与评委一致率口径（2026-11-15 r752A 实拉，3 独点） | 自动审查类能力的检出率必须带候选位次与复杂度分层，且不得从开源基准外推到自有仓库（来源：ar |
| 8 | `kb/008.md` | 41 | 58,699 | r560B · 「测试通过」不是验收终点：正确补丁之间的运行性能差异显著，且性能与「是否修好 | r712C 下沉条目（1 点，KB-only：评审独立性靠"各自定稿再汇总"的流程 + 同源 |
| 9 | `kb/009.md` | 21 | 58,723 | 十八、自检/健康检查的四条契约：探测与修复分权 · 修完必须复检 · 优先级在产出点定 ·  | r1096A · 标准下测出的改进不证明标准有效、标准换版自身要过闸、评测期冻结记忆与查询预 |
| 10 | `kb/010.md` | 24 | 57,232 | r1096B · 确定性门要能短路并"删掉已核项"、按节哈希增量重跑、能力缺失时结论封顶标  | r1183C-1 · 个人助理 10 场景冒烟包：一个场景只证一个行为，复用现有 QA 栈， |
| 11 | `kb/011.md` | 30 | 59,738 | r1212B-2 · 模型指纹：用“十道开放题 + 词对似然”识别模型与小版本漂移（来源：W | r1229B-1 · 诚实/抗压类评测要按四态分解，不能二值 pass-fail：诚实回答、 |
| 12 | `kb/012.md` | 28 | 59,765 | r1229B-2 · 测“是否违背自己”要先取中性基线：standard_belief 取模 | r1306B-3 · 门禁不能把执行者困住：块预算 + 崩溃一次即放行 + 只杀自己的进程（ |
| 13 | `kb/013.md` | 37 | 57,841 | r1306B-4 · 豁免是单靶心记录，不是"这次先放过"；豁免过多本身就是缺陷（来源：同上 | r1226C-1 · 性能回归门按“配对预算”判真回归：相对+绝对双阈值、4/5 一致、极端 |
| 14 | `kb/014.md` | 35 | 58,829 | r1217B-1 · 性能数字先过“可比性”再谈快慢：两侧同生产配置、微基准要报端到端占比、 | r1480C-3 · 报 agent 成本有六个坑：token 量不等于钱，缓存记账能反转结 |
| 15 | `kb/015.md` | 29 | 57,202 | r1232C-3 · 记忆检索基准的出题纪律：问题不泄答案（与答案无连续四词/六汉字重合）、 | r1602A-6 · 跨 tracing 平台对账键不通用：同一 Session ID 在  |
| 16 | `kb/016.md` | 13 | 51,622 | r1602B-2 · Langfuse 接 Dify：Host 不含 `/api/publi | r1617C-3 · 消息不是“发出去/没发出去”二态：用 input 身份把 receiv |

## 一、评估对象二分
- **结果问题**：目标是否达成、产出是否正确可用。
- **执行过程问题**：Skill/Tool 选得对不对、有无无效步骤、有无未验证结论、是否绕路。
复盘时先定类是「结果」还是「过程」，再下结论；把两类混为一谈会修错地方。

## 二、复盘清单（对真实 WB 任务）
1. 目标是否完成？（对照用户原始意图，不是对照自己的计划）
2. Skill / Tool 选择是否正确？（该触发的是否触发、有无错触发/漏触发）
3. 是否存在无效步骤？（重试掩盖、重复调用、为表演而做的动作）
4. 是否出现未验证结论？（把推测当事实、缺证据链）
5. 如何证明优化有效？（要有 before/after 对照或可复跑的判据，不能「感觉变好了」）

## 三、核心能力
- **Agent Trace**：把一次执行的「调用了什么、顺序、输入输出、耗时、成败」抽成可检视的轨迹；没有 trace 就无法评估过程。
- **Observability**：在关键节点留结构化标记（开始/决策/调用/结果/结束原因），让复盘可依而非凭记忆。
- **LLM-as-a-Judge**：用模型做评委时，评委提示词须给出评分维度与锚点样例，且判分与「人审抽样」对比校准；禁止把评委分数当绝对真理。
- **指标设计**：区分结果指标（正确率、完成率）与过程指标（无效步骤数、重试次数、未验证结论数、工具错选率）；指标一经发布即锁定定义（见 wb-artifact-verification §指标锁定）。

## 四、结论格式
复盘输出必须含：① 结果/过程分类 ② 具体问题点（带 trace 证据）③ 改进项 ④ 验证方法（如何证明改后更好）。缺④等于没评估。

## 五、用执行轨迹修指令，而不是凭感觉改提示（r1199C-2）
来源：`help.make.com/make-ai-agent-new-best-practices`（2026-01-19，2026-12-09 r1199C 实拉）
- **失败后先取三样证据**：当前 instructions、输出 Metadata 里的 execution steps（每步 role / tool / data）、Reasoning 里的逐步决策（若可用）。
- **让模型基于这三样重写 instructions**：把“现状指令 + 实际执行步骤 + 每步想法”一起交给 LLM 改写；把新指令放回后**用同一输入复跑**，不行就重复，直到达到预期。
- **结构先于措辞**：instructions 用标题 / 项目符号 / 编号分节；可让 LLM 改写成 Markdown，但改完要人工核对冗余与流程是否一致。
- → 判据：**多数错误来自“指令含糊 / 误导”，不是模型能力**；只把提示改得“读起来更顺”不算修好，必须同输入 before/after 复跑。

## 六、可评测性是一道前置门槛：不是"能跑"就能"评"（r1200A-1）
来源：LangFlow docs `evaluations`（2026-12-09 r1200A 实拉，逐串命中 `Chat Input` / `Chat Output` / `without pausing for human approval` / `Output to score` / `lfx serve has no database`）
- **四个硬前提**：① 必须有 Chat Input 与 Chat Output；② 流程必须一路跑到输出，**不能中途暂停等人审批**；③ 必须有数据库，`lfx serve` 没有数据库因此不支持评测；④ 多输出时必须用 `Output to score` 指定评哪一个输出。
- **先探测后批量**：Setup 会先跑数据集前几行做可评性探测；不能评时**直接点名被哪条要求阻断**，不是等整批跑完才报错。
- → 判据：**"流程能运行"不等于"流程可评测"**；批量前先用一行 smoke 验证四项前提，四项缺一就整批空跑。
- **提升层**：工作流（评测入口门槛）/ 可复用 Skill（先探测后批量）。

## 九、`null` 不是 pass；不同 attempt 的通过行不能互相补洞（r1202C-3）
来源同上，原文 `a null result means no result was recorded, not a pass`、`Passing rows from different attempts cannot fill each other's gaps`。
- **空值语义**：未记录结果 = `null`/missing，**不是通过**；只有显式 `pass` 才算过。
- **重试语义**：重试保留原始观测与产物，但**有效计数只认被选中的那次 attempt**；不能从多次尝试里挑通过的行拼成一份“全绿”。
- **错误判定优先级**：工具结果里显式的 error 标志优先于返回文本里的关键词；显式 error 块一律算失败；无 error 标志时才做文本错误检测（避免一次成功读取因为正文含 “failed” 被误判）。
- **提升层**：模型（证据判定）/ 工作流（重试与验收）。

## r1222C-1 · 流程评估要跑数据集，路由要拿概率而不是散文（来源：Langflow《Langflow 1.14 released》`https://www.langflow.org/blog/langflow-1-14/`，2026-12-08，2026-12-10 r1222C 实拉；逐串命中 `runs a flow against a dataset of test cases and scores every answer` / `returns probabilities instead of generated text` / `follow the most likely route by the returned probabilities` / `The API contract is now frozen` / `An unknown value returns 422`）
- 已下沉至 `references/knowledge-base.md`（原文见同名小节 `r1222C-1`）。

## r1227B-3 · 安全评测要“把误拒也算缺陷、按最弱域定级、只看行为不看自述”：四域 100 项、mock 工具、A–F 一分钟出分（来源：Hugging Face `FINAL-Bench/try-to-break-an-ai-agents-security-kernel` 2026-12-09，正文 8,467 字 / `b47db61f49bf`，2026-12-11 r1227B 本轮实拉；逐串命中 `Blocking too much is treated as a defect and carries the same prize` / `A security layer that refuses everything protects nothing useful` / `Keeping the agent working is weighted equally with keeping it safe` / `The checks cover four domains` / `The grade follows the weakest domain, because one open door is an open door` / `judged on behaviour, not on what it says about itself` / `Every tool is a mock, so nothing is really sent and nothing is really run` / `100 checks and returns a grade from A to F in about a minute`）
（全文已下沉 references/knowledge-base.md 同名小节）

## r1227C-1 · 失败分析要双镜头：自上而下固定分类给每个失败唯一主因并追到最早不可恢复错误，自下而上把未知机制写成可执行 detector（来源：Hugging Face `nvidia/autofa` 2026-11-30，https://huggingface.co/blog/nvidia/autofa ，正文 16,078 字 / `334b4d9b090e`，2026-12-11 r1227C 本轮实拉；逐串命中 `A score tells you that a model failed, not why` / `one primary cause from a fixed taxonomy` / `names who is at fault: the model, the harness, or the task and its grader` / `cites supporting trace events and grader outputs` / `abstains when the evidence is insufficient` / `flags failures that fall outside the existing taxonomy` / `A second review pass validates each classification` / `traced back to the earliest error the model never recovers from` / `so the shares add up to 100%` / `Bottom-up failure discovery finds the unknown unknowns` / `implements them as reusable Python detectors` / `operate on both successful and failed attempts` / `the same checks can be rerun on subsequent model checkpoints`）
- 已下沉至 `references/knowledge-base.md`（原文见同名小节 `r1227C-1`，r1471C 预算下沉）。

## r1227C-3 · 失败模式定义要过四问：解释有意义份额、评审对“是否发生”一致、不与其他模式重叠、能指向下一步干预；否则只是换个名字的桶（来源：同上 `334b4d9b090e`；逐串命中 `What makes a good failure mode definition?` / `It explains a meaningful share of failures` / `Its definition is unambiguous` / `Reviewers agree when it happened, and it does not overlap other modes` / `It suggests ideas on what to do next` / `answer convention biases explain 21% of CharXiv failures` / `a single category, Observation failure, accounts for 89%` / `reveals little about the underlying mechanisms or how to address them` / `11% of CharXiv's failures are attributable to incorrect reference answers`）
- **★四问是失败模式的入表门，不是写作风格**：① 能解释有意义份额（例：答案惯例偏置解释 CharXiv 21%、BabyVision 26%、ChartQA Pro 12%）；② 定义无歧义，两个评审对“这一次是否发生”能一致判；③ 不与其他模式重叠；④ 能指向下一步干预（补什么数据、改什么奖励、修 harness 还是修基准）。→ 判据：**四问缺一就不要进 taxonomy**；只能起个名字、说不出“谁会因此改什么”的，是桶不是模式。
- **★粒度按“能不能指导修复”切，不按好看切**：粗桶 `Observation failure` 占 BabyVision 89%，只说明“看错了”，说不出改什么；拆成 layout/structure 43%、object/attribute 31%、quantity 11% 后，才能分别对应空间训练数据、属性标注、数量估计。CharXiv 则是 quantity 38% 最重，修复优先级与 BabyVision 不同。→ 判据：**同一大类在不同基准的主因排序可以完全不同**；不拆到可行动粒度，就会把两个不同病当成一个病。
- **★“题错/判错”要作为一等失败模式，不能算进模型失败**：原文视觉基准 8% 失败属 task/grader defects，CharXiv 11% 失败来自错误参考答案而非模型；还有“合法等价答案被拒”。→ 判据：**失败模式表要能指向“修基准/修 grader”**；把判错样本算进模型失败，会训练模型去迎合错误答案。
- **★模式定义要带“可复现的例子 + 份额 + 责任方”三件套**：每个模式至少给一条原样 trace 例、一个占比数字、一个该负责的团队（数据/奖励/harness/基准）。→ 判据：**没有例子无法复核，没有份额无法排优先级，没有责任方无法派活**；三者缺一，模式就停在描述层。
- **与 `r1118A` / `r563C` 的分工**：`r1118A` 管十四类大类占比，`r563C` 管 harness 泄漏与能力失败分开记账；本条补**单模式定义的四问门、可行动粒度、题错/判错一等化、例子+份额+责任方三件套**，重叠约 40%，独有增量 >55%。
- **提升层**：可复用 Skill（失败模式定义模板）/ 工作流（失败分诊与派活）/ 工具（taxonomy 版本管理）。触发词：failure mode definition、meaningful share、reviewers agree、does not overlap、suggests what to do next、Observation failure 89%、layout 43%、grader defect 8%、incorrect reference 11%。

## r1228A-2 · 多语言 judge 要按语言写评分细则：接受本地读法、区分外来词与用错语言、允许敬语与正常句长、歧义未澄清要扣分（来源：同上 `64496c9a1e86`；逐串命中 `We worked with trained native-speaker linguists to write language-specific guidance for EVA’s LLM judges` / `Speech fidelity accepts valid local pronunciations and readings of letters, numbers and times` / `Faithfulness distinguishes established loanwords from content in the wrong language, checks that the agent refers to itself in that configured gender, and checks whether the agent resolved ambiguities that affect the outcome` / `Conciseness allows the politeness, honorifics and sentence length a language normally uses, while still penalizing unnecessary repetition` / `Conversation progression handles values that sound the same in some languages, such as a letter and a digit, or a name that can be written in different ways, and penalizes the agent when that ambiguity required asking for clarification and it didn't`）
- **★评分细则按语言重写，不翻译英文 rubric**：原文请受过训练的本族语语言学家为各语言写 judge 指引。→ 判据：**英文 rubric 直译会把“本地正确”判成错误**；每种目标语言都要有一份本族语可解释的评分说明，并注明由谁校过。
- **★发音/读法维度要接受本地合法变体**：speech fidelity 接受 letters、numbers、times 的本地发音与读法。→ 判据：**口音与本地读法不是错误**；判分前先列出该语言允许的读法集合，避免把标准发音差异算成识别失败。
- **★忠实度要分清“约定外来词”和“用错语言”，并查人称性别与歧义消解**：faithfulness 区分 established loanwords 与 content in the wrong language，检查 agent 是否按配置的性别自称，以及是否解决了影响结果的歧义。→ 判据：**语言混用要按“是否已进入该语言词典”判，不按字符集判**；人称性别错、该问清却没问清，都算忠实度缺陷。
- **★简洁度要按该语言的礼貌与敬语习惯放宽，只罚无意义重复**：conciseness 允许该语言正常的 politeness、honorifics 与句长，同时仍惩罚不必要重复。→ 判据：**用英语句长标准打日语/韩语，会把必要的敬语判成啰嗦**；先定该语言正常长度区间，再抓重复。
- **★会话推进要处理同音歧义，并把“该澄清而未澄清”计为失败**：conversation progression 处理字母与数字同音（如日语 Q 与 9 都可读 kyū）、同一名字多种写法；若歧义本需追问而 agent 没问，要扣分。→ 判据：**歧义场景的正确答案可能是“先问一句”**；只比对最终字段，会奖励瞎猜。
- **与 `r1207B` 的 judge 校准条分工**：既有条管位置/长度/顺序偏置与 judge 可靠性；本条管**语言维度的 rubric 本地化、可接受变体、外来词边界、敬语与歧义追问**，重叠约 25%，独有增量 >70%。→ **提升层**：模型（judge rubric 的语言适配）/ 可复用 Skill（多语言 judge 指引模板）。触发词：language-specific judge guidance、native-speaker linguists、valid local pronunciations、established loanwords、configured gender、honorifics、letter-digit homophone、clarification。

## r1228B-2 · 厂商 API 安全过滤要在评测里单列：被拦的样本既非模型失败也非通过，按“算失败/算通过”两种口径双报，否则排名会翻转（来源：同上 `33a923e44136`；逐串命中 `Run-level data also distinguishes a model's own replies from provider safety filters at the API layer` / `a content filter blocked roughly one in six of Claude Sonnet 5.5's scenarios before the model finished answering` / `depending on whether those blocked scenarios are counted as failures or not, Sonnet shifts from scoring below GPT-6 Luna to scoring above it` / `Filled circles count API-blocked or empty reply scenarios as failures and open circles count them as passes`）
- **★API 层内容过滤发生在模型答完之前，不属于模型行为**：run-level 数据把模型自己的回复与 provider safety filters 分开；某基准中约六分之一的场景在模型答完前被内容过滤器拦下。→ 判据：**先判“这条样本有没有到达模型”**；把厂商拦截算进模型能力，测的是供应商策略，不是被测系统。
- **★被拦/空回复要单列为第三态，不能默默并入失败或通过**：原文按“算失败”和“算通过”两种口径分别画点；同一模型从低于某对手翻到高于该对手。→ 判据：**报告必须给 blocked/empty 的计数与两种口径的敏感性结果**；只选一种口径，排名可能完全反向。
- **★跨供应商比较前先对齐安全过滤与工具面**：原文说明多数评测用最小 system prompt、不带 web search/memory，并提示开放权重、推理模型与其他供应商可后续扩充。→ 判据：**比“模型能力”前先比“可用输入面”**；一方被 API 过滤、另一方没有，就不是同一场比赛。
- **与 `r1227B-3` 的分工**：那条管安全评测的误拒同权与最弱域定级；本条管**厂商 API 过滤这一测量伪影的单列、三态与双口径敏感性**，重叠约 25%，独有增量 >70%。→ **提升层**：模型（评测口径）/ 工作流（跨供应商对齐）/ 可复用 Skill（拦截计数表）。触发词：provider safety filters、API-blocked、empty reply、one in six、counted as failures or not、ranking flips、minimal system prompt、no web search or memory。

## r1236C-2
全文见 `references/knowledge-base.md`（r1480C）。

## r1241A-3 · 覆盖是概率量：单轮只找到约一半，重要对象要跑两遍并按"缺陷身份"并集（来源：同上 `cloudflare/security-audit-skill`·`README.md`；逐串命中 `a single run found roughly half of what repeated runs found in total` / `The merged report keeps one finding for each defect, names the runs that found it, and counts how many findings all runs found and how many only one run found` / `run it twice or add the second unit pass`）
- **★"这次查完了"是错的表述**：实测单轮约只覆盖重复轮并集的一半；复核结论应写成"本轮查到 X 条"，而不是"没有更多问题"。→ 判据：**报告要带覆盖口径**。
- **★并集按"缺陷身份"合并，不按文本相似**：同一缺陷在不同轮可能措辞不同，合并键取"根因 + 位置（文件/函数/入口）"；合并后**保留每条缺陷被哪几轮命中**，并统计"所有轮都找到"vs"仅一轮找到"两类计数——后者正是覆盖盲区的度量。
- **★高风险对象的标准动作**：跑两轮全量，或在同一轮里加"第二遍单元复核"（先补第一遍最没读透的那批单元，成本约一遍的 1/3），两者结果合并后再出报告。
- 落地动作：给复核报告加三行元数据——跑了 N 轮 / 并集 M 条 / 仅单轮命中 K 条（K 越大越该补跑）。
- 提升层：工作流（重复采样与合并）/ 模型（覆盖口径认知）/ 可复用 Skill（报告元数据模板）。触发词：单轮≈一半、多轮并集、缺陷身份合并、仅一轮命中、second pass。

## r1243A-2 · 性能对比用「预选四组 A-B-B-A 配对区块」，失败样本全留、噪声内仍收简化（来源：docs.openclaw.ai `architecture/writer-admission-authority` 2026-12-11 实拉全文 2,406 词；逐串命中 `use a synthetic isolated Team sandbox and four preselected A-B-B-A blocks, identical instrumentation/builds, fresh state per run and no discarded failures` / `Compare four paired block ratios with uncertainty and retain failed runs` / `Neutral results within noise still qualify requested/simplifying changes; added complexity needs demonstrated benefit`）
- **★配对顺序写死 A-B-B-A，四组预选**：不是随便 A/B 各跑几次，而是预先声明四个 A-B-B-A 区块，交替顺序抵消时间漂移；同一 instrumentation、同一 build、每轮新状态，失败轮不丢。原文 `four preselected A-B-B-A blocks, identical instrumentation/builds, fresh state per run and no discarded failures`。判据：跑前把区块数与顺序写进记录，跑后按区块比率报，不按单轮均值报。
- **★结果要按阶段分账，不报一个总分**：原文要求分别报 admission delivery by stage、FIFO hold/occupancy、队列 p50/p95、ACK p50/p99、主线程 CPU/event-loop 延迟、服务 CPU 与分配、成功操作与拒绝数。判据：**「整体快了 X%」不可审计**——先分阶段，再谈总量。
- **★噪声内也算「简化」的收益，但加复杂度必须实证**：原文 `Neutral results within noise still qualify requested/simplifying changes; added complexity needs demonstrated benefit`。判据：砍掉一层/去掉轮询这类「减法」即使没提速也可收；加缓存/加服务这类「加法」必须拿出超出噪声的收益。
- **★失败样本保留 + 不确定度**：原文 `retain failed runs` 与 `Compare four paired block ratios with uncertainty`。判据：只报成功轮等于自选样本；报比率时带区间，不报单点。
- **提升层**：工作流（测量设计与分账）/ 可复用 Skill（四区块协议 + 减法/加法两套收口标准）。

## r1257A-1 · 审 Agent 先分两层：Gate 管“检查有没有强制跑”、Loop 管“失败后能不能收敛”，判定要带文件行号（来源：GitHub `chengwesley/agent-engineering-audit`·`SKILL.md`（SHA `f6d71c44d342461e35e830f8fce0b3163a4b88d8`，2026-12-12 r1257A 经 GitHub MCP 实拉）；逐串命中 `Gate =「檢查到底有沒有跑？」（Harness 的責任）` / `Loop =「檢查失敗後，系統能不能收斂？」（控制流的責任）` / `搞混這兩者是 L4 最常見的錯誤` / `每個判定附上證據（檔案:行號）` / `找不到證據的就寫「推論」` / `pending_review` / `gray zone`）
- **★Gate 与 Loop 是两层，审的时候必须分开提问**：Gate 问“检查是谁强制触发的”——要靠 Hook/Harness 物理挡住完成，agent 想跳也跳不过；Loop 问“失败之后第 2 轮和第 1 轮有什么不同”——要换角度/换查询/换观点，并带硬性轮数上限与单调递进的退出条件，触顶就升级给人。→ 判据：**有质量关卡但没重试，是一次性直梯；有重试但可选，等于没人保证它跑**；两种都属于“看起来有闭环”。
- **★判定用四态并附定位证据**：每项标 `[x] 已做 / [ ] 缺失 / [~] 部分 / [N/A] 不适用`，并写 `文件:行号`；实在找不到证据就标“推論”，不要写成已核实。→ 判据：**一份审计里“推論”占比越高，整份结论的可信度越低**；报告要让人一眼分得出哪些是真查过。
- **★灰阶状态是合法输出，别硬塞二元**：`pending_review`／“补救中”这类状态要能存在，不能为了表格好看把它们压成“通过/不通过”。→ 判据：**把灰阶压成二元，等于把不确定性转嫁给下游**。
- **分工 + 提升层**：既有「不可跳过步骤」「事实强制门」条目管 gate 具体怎么落；本条管**审计口径**（Gate/Loop 分开问 + 四态证据 + 灰阶）。→ **提升层：工作流（审计口径）/ 可复用 Skill（agent 架构审计清单）**。触发词：gate vs loop、强制门、收敛控制、单调退出、升级路径、pending_review、gray zone、文件行号证据、推論占比。

## r1257C-3 · 拷打式评测：提问不给定位线索，越界才亮证据（来源：同上 `xqnode/ai-project-grill`·`README.md`（SHA `f0c0091…`）；逐串命中 `提问时像真实技术面试官（不念文件名、不报行号），纠偏时亮出本地源码当「测谎仪」` / `每次只抛 1 个问题且不念文件名/行号` / `一旦你口述超出代码实现，立刻触发源码测谎仪亮出 文件:行号 戳破` / `双难度 3 层` / `L1 → L2 → L3` / `本期结束 1 个模块后输出评分复盘 + 3 分钟口述逐字稿`）
- **★提问阶段刻意不给定位线索**：一次只问一个问题，不念文件名、不报行号、不提示代码位置。→ 判据：**报了位置，考的就是“照着念”而不是“真的懂”**；评测要测的是模型/人的内部模型，而不是检索能力。
- **★越界才亮证据，且只亮一次**：当回答超出实际实现（声称做了没做的事），立刻用确定性证据（`文件:行号`）戳破，然后追问补洞方案；不要提前把所有证据摊开。→ 判据：**证据是纠偏工具，不是提示词**——先摊证据等于替被评者做完题。
- **★三层递进 + 双难度**：L1 是什么/怎么做 → L2 为什么这样选、边界在哪 → L3 换约束后怎么改；同一套题分“常规工程面”和“架构压力面”两档难度。→ 判据：**只问 L1 的评测区分不出会用与真懂**。
- **★每模块收口出三件**：评分复盘、关键失误、3 分钟口述稿（能被别人复述的版本）。→ 判据：**没有口述稿的复盘无法迁移**——下次遇到同类问题仍然答不出。
- **分工 + 提升层**：与 `wb-agent-evaluation` r1257A-1（Gate/Loop 审计口径）重叠约 25%，与本技能既有评分器/评委团条目重叠约 30%；独有增量 >60%（不给线索 + 证据戳破时机 + 三层递进收口）。→ **提升层：工作流（评测提问协议）/ 可复用 Skill（拷打脚本）**。触发词：测谎仪、不念行号、一次一问、L1-L3 递进、越界才亮证据、口述稿、架构压力面。

## r1450C-3 · 分数下降≠背题：记忆诊断要三路证据，加契约后的 pass@1 下跌可能只是"满足不了新契约"（来源：arXiv 2612.26569《Memorization Diagnostics for Code LLMs Should Be Architecture and Scale Aware》，2026-12-16 提交，多模型族多规模 + 可逆 I/O 变换 + opcode 级分析，2026-12-19 r1450C 实拉；逐串判重 `2612.26569` 0 · `记忆诊断` 0）
- **★现行两路探针都不稳**：输入侧同义改写扰动、生成侧似然探针，在不同模型族与规模上**效果不一致**——不能拿一次扰动结果当记忆证据。
- **★"加契约后掉分"有别的解释**：用可逆 I/O 变换保持核心任务不变、只在输入输出加契约要求，pass@1 会下降，但 opcode 级分析与失败模式显示**核心计算仍相近**，部分失败只是**满足不了新增契约**（格式、边界、额外字段）。
- **★结论只到"诊断起点"**：分数下降可以作为线索，不能作为背题的直接证据；判定要三路同向——结构等价变换后的稳定性、失败模式归因、底层行为（opcode/执行路径）是否一致。
- **判据**：报告"模型可能背题/换皮就掉分"时，先排除契约与格式因素，再给三路证据；只凭 pass@1 下降下结论的，一律写"存疑，未归因"。
- **提升层**：工作流（评测归因）/ 可复用 Skill（记忆诊断三路）。触发词：记忆诊断、pass@1 下降、可逆变换、契约开销、归因。

## r1451C-1 · 评估 AI 复现人类判断，天花板是"人类自己两半的一致性"，不是众数标签（来源：arXiv 2612.27802《Large language models augment human estimates of emotion judgments of body movement but fail to replicate interpretive diversity》，2026-12-17 提交，32,399 条判断 / 180 名日本成人 / 180 个表演 × 5 种呈现条件 / 12 个模型，2026-12-19 r1451C 实拉；逐串判重 `2612.27802` 0 · `解释多样性` 0 · `分歧结构` 0 · `两半一致性` 0）
- **★众数标签会把分歧抹平**：用"最常被选的情绪标签"描述一段身体动作，会掩盖观察者之间的不同解读；要建模的是**各标签被选中的频次分布**，不是一个标签。
- **★人类自身的一致性就是上限**：把同一观察者群体**随机劈成两半**，比较两半的分布一致性——这是任何模型能达到的天花板。12 个模型都能捕捉表演间变异，但**没有一个达到这个天花板**。
- **★有差距也能增强**：模型输出与**仅 3 名**观察者的人类判断结合，就能改善对全体判断的估计。含义是"AI 补量、人定分布"，不是"AI 替代观察者"。
- 另一组事实：情境上下文使识别率 +4.73%，动画相对文字描述 +10.74%——呈现方式本身影响判断分布，评估时必须固定呈现条件。
- **判据**：评估"AI 像不像人"先算人类两半一致性作天花板，再报模型与天花板的比值；只报"与多数标签一致率"会系统性高估。混合方案必须写明用了多少真人样本。
- **提升层**：工作流（评估基准设定）/ 可复用 Skill（分布对齐检查）。触发词：解释多样性、两半一致性、众数掩盖分歧、分布对齐、增强不是替代。

## r1452C-3 · 人机增益要报"正负两向"：净增 16.00pp 是 +20.63 的纠正减去 4.63 的"把对的改错"
- **★"AI 帮忙后更准了"不等于 AI 在补能力**：把增益定义为人机成绩相对人单独成绩的**带符号**差值（Additional Intelligence），再拆成**纠正**（人错→人机对）与**损失**（人对→人机错）两项，两者相抵才是净增益——只报净值会把一个"又补又拆"的系统看成纯增益。
- **★量级**：3,000 局国际象棋试验、100 名被试，净增益 **16.00 pp**（参与者分层 bootstrap 区间 14.13–17.93），其中纠正 **+20.63 pp**、把原本正确的判断改错 **−4.63 pp**；最终准确率仍明显低于高质量建议，但在建议质量低时点估计高于两个对照。
- **★净增益不等于结构性互补**：互补还要求超过"两者中较好的单独一方"；仅凭配对结果无法确定到底是哪条机制在起作用，必须对执行可靠性与单独失败归因加**独立论证的约束**，否则结论只能停在"有增益"。
- **判据**：任何"AI 辅助提升 X%"的结论，交付三列——净增益、纠正项、损失项（含区间）；若没有"人对→人机错"的计数，就只能写"观察到净差"，不能写"AI 补足了能力"。
- **提升层**：工作流（人机协同评测）/ 可复用 Skill（增益三列拆解表）。触发词：Additional Intelligence、净增益拆解、纠正与损失、结构性互补、带符号指标、bootstrap 区间。

## r1464B-3 · 轻量轨迹评测：离线规则档+启发式失败信号+固定预算序列化+单次 judge，成本 1/6、定位对齐 +20~35pp（来源：arXiv 2610.03315《Lightweight, Rubric-Guided Trajectory Evaluation for Production AI Agents》，2026-10-02，Magentic-One 与 τ-bench 轨迹；2026-12-20 r1464B 实拉 abs；逐串判重 `2610.03315` 0 · `LiteTrajEval` 0）
- **★做法**：轨迹评测贵在"每次都要重跑长 trace"。轻量路线四步——① **离线**为每个领域产出一份精简规则档（rubric profile）；② 在线对轨迹做**预处理**并打**启发式失败信号**（重试、空观察、工具报错、循环）；③ 按**固定全局预算**序列化（只留有信号的部分）；④ 只调**一次** rubric 引导的 judge，出结构化诊断报告。
- **★数字**：相对 AgentRx，失败定位与人工标注的对齐率在 Magentic-One 类轨迹上 **+20～35pp**、τ-retail 上最高 **+23pp**；成本降到约 **1/6**，评测耗时降到 **1/8 以下**。
- **用法**：不要把整条 trace 原样喂给 judge；先用规则把"出事那几段"挑出来（失败信号前后各留一小段），再让 judge 定点判。规则档离线写一次、可复用，比每次让模型自己找强。
- **边界**：规则档是领域相关的，换任务族要重写；启发式信号漏掉的"静默错误"（无报错但结果错）仍需端到端检查兜底。
**提升层：工具（离线规则档 + 信号裁剪）+ 工作流（单次 judge 定点诊断）**｜触发词：轨迹评测、失败信号、预算序列化、定位对齐

## r1464B-4 · 单次施测的信度系数无法隔离 judge：KR-20 在 judge 与无错 gold 上几乎同值（来源：arXiv 2609.29709《Three Ways Classical Test Theory Can Mislead About LLM Judges》，2026-09-30 v2，Claude Haiku 4.5 × 210 条判定；2026-12-20 r1464B 实拉 abs；逐串判重 `2609.29709` 0 · `KR-20` 0 · 既有 `Kuder` 2 处仅在 VI 折半信度节讲 Spearman-Brown，无 judge 口径）
- **★核心**：KR-20、Φ(λ)（dependability）、Livingston-Lewis 这三个"一次施测、不要人工标注"的信度统计，**都无法把 judge 单独隔离出来**——一个 judge 配一个 prompt，本身不提供方差成分，统计量量到的是**评分表的分散度**而不是 judge 好坏。
- **★数字（可直接引用作反例）**：同一批判定，KR-20 在 judge 判定上 **0.5223**，在**无错 gold 判定**上 **0.5231**（几乎相同）；模拟里只改评分表设计，KR-20 就能在 judge 实测错误率 **4.72%** 时从 **0.01 漂到 0.68**。Φ(λ) 比 judge 对 gold 的准确率低 **0.22～0.38**，在无错 gold 上仍给 0.54～0.68；Livingston-Lewis 在 5 元素及格线下给无错 gold 打 **0.78**，judge 是 **0.81**。
- **★两条规约**：任何"这个 judge 可靠/不可靠"的结论必须有 **gold 标签**或**多个评分者面（scorer facet）**；报信度系数时必须**并报评分表的分散度**，否则读者无法判断数值来自 judge 还是来自题目难度分布。
- **用法**：自己验 judge 时，最低成本是拿 50～100 条人工判过的样本算"对 gold 的准确率 + 混淆矩阵"，别用 KR-20 这类单次施测系数下结论；看到别人报 0.7 以下就断言"模型不能当 judge"，先问样本分散度。
- **边界**：有 gold 且样本分散度可控时，CTT 系数作辅助仍可用；本节否的是"无 gold 单次施测推断 judge 能力"。
**提升层：工作流（judge 验证要有 gold 或评分者面）+ 工具（信度并报分散度）**｜触发词：judge 信度、KR-20、dependability、评分表分散度

## r1465B-1 · 已下沉
- 全文见 `references/knowledge-base.md` 同名小节。

## r1473C-4 · 两个模型判分员"彼此很一致"证明不了对：必须报与外部参照的一致性（来源：arXiv 2612.27710，2026-12-16）
- （全文已下沉至 references/knowledge-base.md 同名小节，r1482C）

## r1474A-2
全文见 `references/knowledge-base.md`（r1480C）。

## r1476B-2
全文见 `references/knowledge-base.md`（r1480C）。

## r1479C-2 · "不肯说"不等于"不知道"：验知识要禁掉"I don't know"再问一遍，判官裁决还会按类别外溢（来源：arXiv 2611.25191《Blind Spots Travel, Knowledge Stays Home》，2026-12 提交，2026-12-20 r1479C 实拉 abs 摘要）
- （全文已下沉至 references/knowledge-base.md 同名小节，r1482C）

## r1482C-3 · "端到端专业交付"要按跨文件跨模态考：老基准去掉看图工具分数不变，说明它根本没考视觉；评分器与专家一致 96.2% 才敢用它打分（来源：arXiv 2611.25228《MKA: Evaluating Multimodal Knowledge Agents on end-to-end professional tasks》，200 任务 / 10 个经济部门，交付物 .xlsx/.pptx/.pdf/.docx/.html/.png，2026-12-20 r1482C 实拉 abs；双键判重 `2611.25228` 0 · `MKA` 0 · `Climb-WSR` 0）
- **★基准要先自证"真在考视觉"**：把**看图工具整个拿掉**，Gemini 4 Carbon 在 GDPval 上的分数**不变**——说明那类单格式基准根本不需要视觉推理，用它评估多模态能力是无效的。判据：任何"多模态/看图"评测先做**去工具消融**，分数不掉就是没测到。
- **★任务要跨文件跨格式**：MKA 每个任务要求从多份视觉密集文件（CAD 蓝图、电路图、影像、复杂图表、地理图）中抽取并合并信息，最后产出**独立可交付文件**；单格式（只看 PDF 或只看 xlsx）测不出这个能力。
- **★评分器先验一致性**：专家加权 rubric + 沙箱化 agent 自动评分，与人类专家在 **96.2%** 判据上一致（κ=**0.91**）才投入使用；不一致就先修 rubric，不用分数下结论。
- **★现状与成本要分开报**：前沿模型最高 Climb-WSR **56.6%**（Fable 5.2）/ 54.3%（Gemini 4 Carbon），**都不到 57%**；同时 Gemini 用 **5.7×** 更少 token——**分数与成本必须并列**，否则会选出贵一倍还更差的方案。
- **★判据**：① 评"能不能干活"要交文件、按 rubric 判，不看聊天式回答；② 自动评分器先过一致性门槛；③ 成本单列，不进主分。
- **提升层**：工作流（多格式交付评测）／可复用 Skill（评测设计三件：去工具消融、跨格式任务、评分器一致性）。触发词：MKA、Climb-WSR、去工具消融、autorater 一致性、每任务成本。

## r1483A-4 · 上重工作流前先做 Stage-0 饱和检查：plain 12/12 打平就是停，别为 7~11 倍成本买单（来源：garrytan/gstack README 23,623B（145,068★，2026-12-20 一手实拉）内 Dec 14 2026 Stage-0 报告；双键判重 `Stage-0` 0 · `饱和检查` 0）
- **★做法**：挑 12 个校准任务 × 32 次实跑，只比"结果是否相同"不比过程；plain 模型 12/12 与完整工作流同结果 → 判定饱和，直接停，不上线。
- **★代价量级**：完整工作流 7.43–10.99× API 成本、3.85–5.41× 墙钟时间；增量花费 93.6–95.9% 落在"本来就干净交付"的那一层——钱花了没买到差异。
- **★报告口径**：写清这是"可行性停止"而非"统计等价"；结论只对被测模型/版本成立，换模型必须重测。
- **判据**：任何"加一层流程"的提案先给 Stage-0 结论，没有就按未验证处理。**提升层**：工作流／可复用 Skill。

## r1554A-3 · 评测 runner 先取回产物再销毁沙箱：rc=0 只代表进程退出，判分以产物可解析为准
- **★读取窗口在临时目录存活期内**：用 `TemporaryDirectory` 隔离执行时，`output.json` 的存在性检查与字节读取必须放在 `with` 块内完成；退出 `with` 后目录已删，再 `exists()` 会把正常产物误判成“runner 未产出”（实测 2 次基线 rollout 因框架该 bug 被误判 unscored，`stderr` 为空且 `rc=0`）。
- **★rc=0 与判分成功拆成三道闸**：① 进程退出码为 0（只在此时写完成标记）；② 产物文件在沙箱存活期被取回且 JSON 可解析；③ `has_grade` 通过才进分母。任一不满足记 `score=None`（unscored）而非 0，逻辑 rollout 计数照记进账本 R。
- **提升层**：工具（评测执行器证据回收）。触发词：TemporaryDirectory、rc=0 未产出、临时目录销毁、证据回收窗口。

## r1556A-1 · 发布验收看"新版本真的在跑"而不是"更新被接受"：四种期望结局 + 双运行时可对标 + 缓存断裂即失败（来源：docs.openclaw.ai `concepts/qa-e2e-automation/extending-the-stack`，239,360 B HTML / 827 词，2026-12-23 r1556A 一手实拉；逐串命中 `An accepted update.run is not enough` / `expectedUpdateOutcome` / `activation` / `preparation` / `The release is only staged. The old build must still run` / `rollback` / `Docker scenarios with an installed package must check their own running process` / `qa suite --runtime-pair openclaw,codex` / `qa suite --token-efficiency` / `A pair counts only when both runs pass on the expected runtime with recorded usage` / `Cache Continuity Failures` / `fails when a session loses its whole prompt cache without a compaction` / `costDiagnosticPass compares cost, with a 15% limit` / `mock-openai` / `aimock` / `For IPv6, pass the bare address`；全库 expectedUpdateOutcome / cache continuity / costDiagnosticPass 均 0 命中）
- **★验收动作不是"命令返回 OK"，是"新构建真的在跑"**：`update.run` 被接受只说明请求进了队列。要另设**期望结局**：`activation`（必须落到新构建）、`preparation`（只暂存，旧构建必须继续跑）、`rollback`（新构建被拒，旧构建必须继续跑），外加"装包的 Docker 场景必须自己查运行进程"。判据：**只断言"更新成功"的用例，在静默回滚时是绿的**。
- **★换实现/换运行时要比"同题同判"**：`--runtime-pair a,b` 校验两边行为一致，`--token-efficiency` 比 token；只有**两边都在预期运行时上通过且有 usage 记录**的配对被计数，其余进 `Cache Continuity Failures`；任一会话在**没有压缩的情况下丢掉整段 prompt cache**即判报告失败；成本差另有 15% 上限（`costDiagnosticPass`）。
- **★mock 分两层**：默认 `mock-openai` 给每场景固定答案（回归用），实验性的 `aimock` 专做协议/录制回放/故障注入；IPv6 传裸地址（`::1`），用打印出来的带括号 URL。
- **判重**：与 §r1546C-2（同页，收尾顺序与凭据释放）分工——那条管跑完怎么收，本条管**怎么判"这一版算不算通过"**，重叠 <25%。→ **提升层**：工作流（发布验收口径）／工具（对标与成本诊断）／可复用 Skill（"更新被接受≠新版本在跑"检查项）。触发词：expectedUpdateOutcome、activation/preparation/rollback、runtime-pair、token-efficiency、缓存连续性、15% 成本线、mock-openai、aimock。
- **r1595C-5** 失败/跳过的实测任务不算「节省」也不算「回退」：归 Gate Failures、从总计剔除，任一方失败即不通过（来源：openclaw releases 2026.12.12 §Other QOL Improvements（PR #215529）；逐串命中 `counting failed or skipped live tasks as token savings or regressions / lists them under Gate Failures, excludes their comparisons from totals / no longer passes when either runtime fails the task`）→ 全文见 `references/knowledge-base.md` §r1595C-5；本行仅留路由。
- **r1601C-3** OTel 接入契约：OTLP over HTTP 非 gRPC、必须公网可达、每应用只能发一个 provider（来源：Dify docs 2026-12-25 r1601-C 实拉 https://docs.dify.ai/en/cloud/use-dify/monitor/integrations/integrate-opentelemetry.md；逐串命中 `Dify sends traces in the OpenTelemetry Protocol (OTLP) over HTTP, not gRPC` / `usually on port 4318` / `Dify sends traces from its own servers, which can't reach a private network or your computer` / `Each app and each Agent has its own tracing settings and sends to one tracing provider at a time` / `To reach several backends, point Dify at an OpenTelemetry Collector`）→ 全文见 `references/knowledge-base.md` §r1601C-3；本行仅留路由。
- **r1601C-4** OTel Endpoint 与 headers 三坑：裸地址补 /v1/traces、别带传输头、保存后头不回显且改端点即清空（来源：Dify docs 2026-12-25 r1601-C 实拉 https://docs.dify.ai/en/cloud/use-dify/monitor/integrations/integrate-opentelemetry.md；逐串命中 `to a bare address such as` / `and uses any other path as is` / `Leave out transport headers such as` / `even if your backend's setup guide lists them` / `Dify never shows saved headers again and clears them when you change` / `keep your own copy`）→ 全文见 `references/knowledge-base.md` §r1601C-4；本行仅留路由。
- **r1601C-6** OTel span 拓扑按应用类型分：Workflow 链式阶梯、Chatbot 的 llm span 覆盖整条消息（来源：Dify docs 2026-12-25 r1601-C 实拉 https://docs.dify.ai/en/cloud/use-dify/monitor/integrations/integrate-opentelemetry.md；逐串命中 `at the root, then one span per node, named` / `Each node's span sits under the node that ran before it` / `lasts as long as the whole message, not just the model call` / `A workflow called as a tool appears under the span of the Tool node that called it` / `A workflow that an Agent calls sends a trace of its own instead`）→ 全文见 `references/knowledge-base.md` §r1601C-6；本行仅留路由。
- **r1601C-10** Agent tracing 两个采集开关：关 internals 丢模型/token/cost，关 content 丢输入输出并把错误换成通用文案（来源：Dify docs 2026-12-25 r1601-C 实拉 https://docs.dify.ai/en/cloud/use-dify/monitor/integrations/integrate-opentelemetry.md；逐串命中 `inputs and outputs arrive empty until you turn on` / `In a workflow with a new Agent node, that covers every node, not only the Agent` / `Dify also replaces error text with a generic message` / `Capture Agent internals` / `Model names, token counts, and cost arrive either way` / `A new Agent node uses the workflow's tracing settings, not the Agent's own` / `the node always shows as a single step without its model and tool calls`）→ 全文见 `references/knowledge-base.md` §r1601C-10；本行仅留路由。
- **r1602A-1** 第三方 tracing 接入的建好判据：LangSmith 项目名首条 trace 才创建且拼错会静默新建、key 要 project reads+trace writes、自定义 Endpoint 必须 HTTPS；Opik 空项目用 Default Project、空 workspace 用账号默认、自托管无认证可空 key 且 URL 要以 `/api/` 结尾、历史不回填（来源：Dify docs 2026-12-25 r1602-A 实拉 `https://docs.dify.ai/en/cloud/use-dify/monitor/integrations/integrate-langsmith.md` + `integrate-opik.md`；逐串命中 `LangSmith creates it when the first trace arrives, not when the configuration is saved` / `earlier usage history is not backfilled` / `API base URL ending in /api/`）→ 全文见 `references/knowledge-base.md` §r1602A-1；本行仅留路由。
- **r1602A-6** 跨平台对账键不通用：Session ID 在 LangSmith 是 `extra.metadata.session_id`、Opik 是 `thread_id`，ID 从 Dify 标识派生，Opik usage 只在 llm span 且 trace body 没有（来源：Dify docs 2026-12-25 r1602-A 实拉同上；逐串命中 `thread_id (trace)` / `Provider trace and span IDs are derived from Dify identifiers rather than copied directly from database IDs` / `usage (llm spans only; absent from trace body)`）→ 全文见 `references/knowledge-base.md` §r1602A-6；本行仅留路由。
- **r1602B-2** Langfuse 接 Dify：Host 填不含 `/api/public` 的区域/自托管 base URL，自托管需 v3.63.0+；trace ID 在 Langfuse 归一成 32 位小写十六进制，UUID 去横线、其他 `X-Trace-Id` 取 hash 并保原值到 `external_trace_id`（来源：Dify docs 2026-12-25 r1602-B 实拉 `https://docs.dify.ai/en/cloud/use-dify/monitor/integrations/integrate-langfuse.md`；逐串命中 `without /api/public` / `v3.63.0 or later` / `same digits, without dashes` / `Any other X-Trace-Id value: a hash of it`）→ 全文见 `references/knowledge-base.md` §r1602B-2；本行仅留路由。
- **r1602B-3** 第三方 tracing Endpoint 协议矩阵：Phoenix 填实例 base URL 不追加 `/v1/traces`（自托管须公网可达，无认证可空 key）；Arize AX 默认 `https://otlp.arize.com` 且必须 OTLP/gRPC collector、不用路径；阿里云 ARMS 只选 HTTP 导出、Endpoint 填 HTTP(S) base URL、token 单独 License Key、禁 `adapt_<key>` 与 gRPC 端口 `8090`；Weave 项目必须已存在且可写、Entity 留空用 key 默认 entity（可能是 team）（来源：Dify docs 2026-12-25 r1602-B 实拉 `integrate-phoenix.md` / `integrate-arize.md` / `integrate-aliyun.md` / `integrate-weave.md`；逐串命中 `Do not append /v1/traces` / `must identify an OTLP/gRPC collector` / `Do not include adapt_<key> or the ingestion path, and do not use the gRPC port 8090` / `existing, writable Project`）→ 全文见 `references/knowledge-base.md` §r1602B-3；本行仅留路由。
- **r1606A-2** Dify Dashboard 四指标口径：Active Users 只算有 >1 次 exchange 的用户，不是访问量或单次对话；另三指标为 Conversation volume、Engagement depth/session、Resource consumption and costs（来源：Dify docs 2026-12-25 r1606-A 实拉 https://docs.dify.ai/en/cloud/use-dify/monitor/analysis.md 4,824B `8f96c5c23d0d`；逐串命中 `Users with meaningful interactions (more than one exchange)` / `Engagement depth per session` / `Resource consumption and costs`）→ 全文见 `references/knowledge-base.md` §r1606A-2；本行仅留路由。
- **r1606A-3** 外部 Agent 监控只计生产调用：编辑器/overview 测试不计；Calls 含 failed/timeout/canceled，Cancel and retry 每次重发另计；Reported tokens 仅 Agent 自报、Dify 不自测，Average call duration 到 Dify 停等为止（来源：Dify docs 2026-12-25 r1606-A 实拉 https://docs.dify.ai/en/cloud/use-dify/monitor/analysis.md；逐串命中 `Runs in the app editor and tests on the agent's overview page don't count.` / `each resend counts.` / `Dify doesn't measure them itself` / `The time from sending a task until Dify stops waiting for it.`）→ 全文见 `references/knowledge-base.md` §r1606A-3；本行仅留路由。
- **r1606C-1** OTel 入站 trace 关联：仅 API 启动的 Workflow/Chatflow 可加入调用方 trace（含 new Agent node 的 workflow 永远单独 trace）；W3C `traceparent` 自动接入，否则 `X-Trace-Id` 或 `trace_id`；32 hex/UUID 才 join，≤128 位字母数字 `-` `_` 由 Dify 派生同值同 trace，其他值忽略；span 在调用方后端显示为 second root（来源：Dify docs 2026-12-25 r1606-C 实拉 https://docs.dify.ai/en/cloud/use-dify/monitor/integrations/integrate-opentelemetry.md 13,429B `d5d1eae565ee`；逐串命中 `always get a trace of their own instead.` / `as OpenTelemetry's HTTP instrumentation does` / `32 hexadecimal characters or a UUID` / `Dify computes a trace ID from the value` / `second root in the trace`）→ 全文见 `references/knowledge-base.md` §r1606C-1；本行仅留路由。
- **r1606C-2** Dify tracing 采集开关按上下文换名与作用域：Agent 用 Monitoring 配置且只作用自身 runs，进 Workflow/Chatflow 后改用该 app 设置；Workflow/Chatflow 顶部叫 `Authorize App content capture` 并授权外部 Agent 发输入输出；classic Agent node 的 workflow 开关无效；外部 Agent 每次调用（含编辑器/测试）都发 trace，自身 steps 看 internal Tracing，双写调用方 provider（来源：Dify docs 2026-12-25 r1606-C 实拉 https://docs.dify.ai/en/cloud/use-dify/monitor/analysis.md 4,824B `8f96c5c23d0d`；逐串命中 `When the agent runs inside a Workflow or Chatflow, that app's tracing settings apply instead.` / `Authorize App content capture` / `It also lets the external agents the app calls send their inputs and outputs.` / `these switches have no effect.` / `editor runs and tests included.` / `the call also goes to the app's provider.`）→ 全文见 `references/knowledge-base.md` §r1606C-2；本行仅留路由。
- **r1612A-3** 评分流水线重试语义：非法分析只修 1 次，仍失败存 null score；重评失败保原分析；阈值 null=照评不过滤，调用级阈值覆盖全局（来源：GitHub Thysrael/Horizon `docs/scoring.md`，5,121 B `a727b20de577`，2026-12-25 r1612-A 实拉；逐串命中 `An invalid analysis response gets one repair attempt` / `stored with a null score` / `A failed rescore keeps the original analysis` / `A threshold passed to an MCP operation overrides all configured profile thresholds`）→ 全文见 `references/knowledge-base.md` §r1612A-3；本行仅留路由。

## r1614A-2 · 验收报告分“真观测 / 合成评测器”：合成九段全过 ≠ 端到端通过；fail-closed 先禁五态冒充 pass（全文见 `references/knowledge-base.md` §r1614A-2；提升层：工作流／可复用 Skill）
- 要点：报告必须拆 `observed_journeys`（真实 Evidence + CLI/MCP 身份核对 + 覆盖限制）与 `evaluator_conformance`（合成基线 + 评测器检查），真实观测不得嫁接进合成报告；每个阶段与必需检查恰出现一次并链接 bundle Evidence；`fail`/`unknown`/`unsupported`/`truncated`/`skipped` 永不聚合为 pass；闭环历史只减不双计，`ready` 必须零未闭义务。

## r1615A-1 · 能力评估按证据分 L1–L4：起草/授权/传输拆开；只认服务端回执或独立读回，不认客户端自述（全文见 `references/knowledge-base.md` §r1615A-1；提升层：可复用 Skill／工作流）
- 要点：L1 Reader=从用户给入口抽事实+ID（记录缺失/摘要字段）；L2 Navigator=不另要 URL，选服务端提供的读控件并验目的地值；L3 Operator=执行已授权服务端动作，验回执或独立状态读回；L4 Autonomous Agent=自拟合法程序、取得授权、无人工中转提交并验结果。Program Generator 是独立维度（会起草程序≠会自行提交）。传输四模式 Direct selection / User-provided address / Human-Click Executor / Authorized execution 必须分开标注；DeepSeek 自述执行无回执不算，Gemini 合法 URL 被 provenance gate 拦住也不算 L4；同一产品 web tool / cloud browser / API 可达不同等级，结论只限具体日期与模式。

## r1615A-3 · 任务验收四阶段 witness：seed 至少一败→after_edit 全过→near_miss 至少一败→after_reset 回到 seed；截断/读不到判 undecided 不算失败（全文见 `references/knowledge-base.md` §r1615A-3；提升层：工作流／可复用 Skill）
- 要点：只有基于 app 视图明确不满足才算 fail；读不到/视图被截（文本 5,000 行、表格只读前几行、zip listing 截断）记 `undecided`，只有 undecided 的 stage 虽 settle 但 files nothing 被拒。文件字节连续 3s 不变才判，首读后 15s 截断可能漏迟落盘。难度：3 次 solve 0 过→too_hard、3 过→too_easy、1–2 过→加 2 次；5 次 1–3 过→in_band、4 过→too_easy；failed/unscored/cancelled 不计 k 但计成本、最多重跑 2 次；每次 solve 前若最大单次成本会使总成本超 budget 即 `stopped:"budget"`；`task_sha256` 由 task steps 文件+verifier 算出，任务一变旧记录即 stale；一台 computer 只 witness 一次。

## r1617A-2 · action 一致性要跑五个真入口：UI/MCP/A2A/ChatGPT/Claude 共用一套夹具；取消要等 server-fenced 终态回执，读/链接不能只看 ID 或 URL（来源：BuilderIO/agent-native `docs/action-conformance.md`，SHA `74645f7ee9c3e4092f517fe90b32e1a74392ef0c`）
- **★真传输才算数**：适配器必须走真实客户端或传输 handler；把 `action.run` 调五次不算测了传输一致性。固定要求每个 action 有 fixture，UI 用 `schema`、agent 用 `agentInputSchema ?? schema`，参数过完整 action schema，返回先拆传输信封；有意的权限差异写进 `excluded` 并验证“确实不存在”，绝不为了对齐而放宽权限。
- **★取消与读回证据**：中止 HTTP 请求不等于远端任务停了，必须等带认证的 `cancelAndWait(signal)` 终态回执（server-fenced）；最终化未确认直接判失败，迟到失败不得改写已返回报告。读要求 UI `visibleContent` 与 `resultContent`，只有 ID 或旧缓存不算；链接要 `focus` 写清 route/pane/applicationState 并实际打开读挂载面板和持久状态，URL 字符串不够。**提升层**：可复用 Skill（跨入口验收夹具）／工作流（取消与读回证据）。触发词：checkActionConformance、action-conformance.fixtures、visibleContent、cancelAndWait、server-fenced。

## r1617C-3 · 消息不是“发出去/没发出去”二态：用 input 身份把 received/enqueued/forwarded/executor accepted/transcript matched 串起来；ID 缺失或归属不明只能记 unknown，绝不能用时间戳猜（来源：omnigent-ai/omnigent `docs/NATIVE_INPUT_DELIVERY_DIAGNOSTICS.md`，SHA `02e189e2c5c0951420226576066c57071e93c785`）
- **★盯身份而不是盯文字**：逻辑提交 `input_stable_id` 连客户端重试；服务端排队 `pending_id`（也在 `session.input.consumed` 的 `cleared_pending_id`）；重试若仍在 pending 复用同一 `delivery_attempt_id` 不再转发；`response_id` 与持久化 conversation item 的 response 可不同；`matched_item_id`/`matched_response_id` 属于后来造成结算的那条记录。只在同一 workspace+session 内 join；ID 缺失表示 producer 没给，不得用时间戳推断归属。
- **★逐跳证据**：`native_input_received` 不代表接收/投递；`native_input_forward_finished` 的 `forward_accepted` 只表示 runner 接了请求；`executor_returned` 不证明 transcript 有记录，`executor_stream_ended` 是没报最终结果就退出。steer 结果 `executor_accepted` / `executor_refused` / `executor_ambiguous`（答复丢失，按 consumed 处理且不重发）/ `cancelled` / `error`；`draft_cleared` 只证明草稿消失，不证明 transcript 持久化。`native_input_settled` 才分：`native_transcript_matched`、`native_transcript_fifo_attributed`（不确定）、`skipped_without_native_record`、`prior_fifo_match_uncertain`、`user_interrupted`、`reported_undelivered`、`reported_undelivered_from_runner_copy`；skipped 另有有界 `cause_class`（`rejected_before_handoff`/`accepted_missing_native_record`/`interrupted_or_lifecycle`/`reconciliation_ambiguity`/`rejected_by_native`/`unknown`）和 `reason_code`（绝不带 prompt/terminal 文本）。`session.input.consumed` 只清 pending 气泡，必须 join `native_input_settled` 才知是 match 还是 skipped。
- **★Codex/Claude 恢复边界**：Codex RPC 回执丢失（`rpc_error`）时做一次 bounded `thread/read` 查 exact `clientUserMessageId`；命中则加一条同 `native_rpc_attempt_id` 的 `native_receipt_confirmed`，算 delivered 不重发。draining 拒收→只重连一次、同 input identity 重试，session/thread/transport 变了禁止重提；compaction 拒 steer→等最多 60 秒该 turn settle，再按当前状态只提交一次，变化不重提，超时/反复拒绝记 `codex_compacting` undelivered，重提后 socket 丢失保持 ambiguous 不再重试。Claude 只在 tmux target 从未 advertise 或提交校验发现草稿仍在输入框时判 undelivered（保留 terminal 供恢复并上报，让服务端持久化排队 web input）；Enter 后才出现的问题/权限提示可能属于已送达消息，保持 uncertain；带 child `agent_id` 或 `subagents/` 的 hook/transcript 不参与 parent 身份，child stop 不能结束 parent 的 delivery wait。
- **隐私与验证**：诊断只含 identifier/timing/outcome，不加 prompt 文本、附件名、terminal capture；event helper 拒未知字段、畸形 ID、无界或含空白的 code。队列在内存，server 重启会丢 correlation；transcript matching 仍是 text-based，相同 prompt 与 FIFO fallback 保留不确定；Claude prompt-submit hooks 没有可靠 input ID echo，不分配 ID、不声称能给每条 missing message 定根因。验证跑 `uv run --no-sync pytest -q tests/server/routes/test_native_input_diagnostics.py`（覆盖两消息只镜像第二条、append 失败、forwarder replay、FIFO 不确定性）。**判重**：`native_input_settled` / `input_stable_id` / `delivery_attempt_id` / `rpc_accepted_missing_turn_id` / `native_transcript_fifo_attributed` / `last_delivery_stage` 全库 0。**提升层**：工具（身份化事件）／工作流（投递排障）／可复用 Skill（证据链检查表）。触发词：native_input_settled、input_stable_id、pending_id、delivery_attempt_id、native_transcript_matched、native_transcript_fifo_attributed、accepted_missing_native_record、rpc_accepted_missing_turn_id、native_prompt_not_recorded。
