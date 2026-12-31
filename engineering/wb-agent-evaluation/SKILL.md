---
name: wb-agent-evaluation
description: 评估 Agent 执行过程与整体质量：Trace 可观测性、工具选择复盘、LLM-as-a-Judge 裁判与指标体系设计。适用：复盘一次执行、查无效步骤/未验结论或设计评测基准。不适用：仅验收单个生成文件对不对（转 wb-artifact-verification）或配置漂移体检（转 wb-harness-audit）。
version: 1.287.11
module: VI
modules: VI
---
# wb-agent-evaluation（Agent 评估与复盘）
定位：优化提升层。让 Agent 具备自评能力，源自 DeepLearning.AI「Agent Evaluation」模块。与 wb-artifact-verification 分工：那条管「生成物对不对」，本条管「执行过程与整体完成质量」。
## 相邻路由
高成本/多步评测（swap/基准/批处理/迁移）动手前先过 wb-preflight-gate 双闸：闸一先算数学天花板，闸二再跑最小真跑冒烟，放行后再放大；评测门禁与统计口径仍归本技能。

## 一、评估对象二分（全文见 references/knowledge-base.md）
## 二、复盘清单（对真实 WB 任务）（全文见 references/knowledge-base.md）
## 三、核心能力（全文见 references/knowledge-base.md）
## 四、结论格式（全文见 references/knowledge-base.md）
## 五、用执行轨迹修指令，而不是凭感觉改提示（全文见 references/knowledge-base.md）
## 六、可评测性是一道前置门槛：不是"能跑"就能"评（全文见 references/knowledge-base.md）
## 七、计分不是单指标：多方法取平均过阈值，比较跑是版本序列（r1200A-2） · （全文已下沉至 references/knowledge-base.md 同名小节，r1200A-2）
## 八、覆盖清单是“发现工具”，不是“验收门”（r1202C-2） · （全文已下沉至 references/knowledge-base.md「r1202C-2」节，零丢失）
## 九、`null` 不是 pass；不同 attempt 的通过行不能互相补洞（全文见 references/knowledge-base.md）
## 十、模型指纹：主动开放题 + 词对似然，能认模型也能认小版本漂移（r1212B-2）（全文已下沉 KB，见 `references/knowledge-base.md` 同名小节）
## r1217B-1 · （全文已下沉 references/knowledge-base.md 同名小节，r1454C-3 正文预算下沉）
## 触发词与适用场景（全量）
Agent 评估能力：让 Agent 不仅完成任务，还能判断自己完成得好不好。覆盖 Agent Trace（执行轨迹）、Observability（可观测性）、过程评估、结果评估、LLM-as-a-Judge、指标设计。核心产出：对真实 WB 任务复盘，区分「结果问题」与「执行过程问题」，并证明优化有效。当用户要求复盘一次 Agent 执行、评估某个技能/工具选择是否正确、检查是否存在无效步骤或未验证结论、设计评估指标时使用。触发词：复盘、评估这次执行、做得好不好、过程评估、结果评估、执行轨迹、LLM 评委、LLM-as-a-Judge、指标设计、trace 分析、无效步骤、未验证结论、优化有效吗、评测口径。不适用：单次任务的排障（走 wb-debug-loop）、生成物验证（走 wb-artifact-verification）。、online perturbations、execution failures、task interruptions、mission updates、skill-level interface、干净回合基线、适配收益随长度递减、online perturbations、execution failures、task interruptions、mission updates、skill-level interface、干净回合基线、适配收益随长度递减、framework_issue、foreign workflow read、harness 泄漏不算 agent 失败、仍计入 pass rate、failed calls do not count、超时优先、harnessFault、过度自信失败、不确定性不是正确性代理、accepted-set 准确率、预算对照、可比预算下报告、架构结论依赖预算、机械验证优先、LLM judge 替代路径、授权动作降级为交互即验收失败、凭据有效≠连接可用、版本漂移、三态归因、决策规则先于结果、等价性误推、执行态与解释态、同实验判定、读回校验、stale pass、错因通过、改动行未覆盖、--changed、--baseline、readiness≠完成、fake-provider 单列、联合回归原码红候选绿、最强替代基线、no-worse bar、预注册主检验未过、成本增益同格、置信区间跨零、第二模型评审、性价比拐点、冲突证据两条都留、哪个构建、留 pending、trace 里读到 SKILL.md、输出像不算用了。多 agent trace、span 层级、handoff span、trace_include_sensitive_data、脱敏先于导出、flush_traces、group_id。、pass^k、MAST 十四类失败、三类失配、里程碑 KPI、拓扑对比、agent-as-a-judge、协调开销预算、委派环
> 学习轮/来源条目共 100 节，原文已整段下沉 `references/knowledge-base.md`（按 `rXXXX` 或关键词检索）；正文只保留常驻操作手册。
## r1213B-1 · （全文已下沉 references/knowledge-base.md 同名小节，r1454C-3 正文预算下沉）
## r1213C-3 · （全文已下沉 references/knowledge-base.md 同名小节，r1454C-3 正文预算下沉）
## r1214C-1 · （全文已下沉 references/knowledge-base.md 同名小节，r1464B-3 正文预算下沉）
## r1215A-1 · （全文已下沉 references/knowledge-base.md 同名小节，r1464B-4 正文预算下沉）
## r1215B-2 · （全文已下沉 references/knowledge-base.md 同名小节，r1464C-4 正文预算下沉）
## r1215C-2 · （全文已下沉 references/knowledge-base.md 同名小节，预算下沉）
## r1216B-3 · （全文已下沉 references/knowledge-base.md 同名小节，预算下沉）
## r1218C-3 · （全文已下沉 references/knowledge-base.md 同名小节，预算下沉）
## r1221A-1 · （全文已下沉 references/knowledge-base.md 同名小节，预算下沉）
## r1221C-2 · 全文已下沉至 references/knowledge-base.md
## r1222A-2 · 全文已下沉至 references/knowledge-base.md
## r1222C-1 · 流程评估要跑数据集，路由要拿概率而不是散文（全文见 references/knowledge-base.md）
## r1226B-2 · （全文已下沉 `references/knowledge-base.md` 同名小节，r1443A 正文预算下沉）
## r1226C-1 · （全文已下沉 references/knowledge-base.md 同名小节，r1452 正文预算下沉）
## r1227B-3 · 安全评测要“把误拒也算缺陷、按最弱域定级、只看行为不看自述”：四域（全文见 references/knowledge-base.md）
## r1227C-1 · 失败分析要双镜头：自上而下固定分类给每个失败唯一主因并追到最早不可恢复错误（全文见 references/knowledge-base.md）
## r1227C-3 · 失败模式定义要过四问：解释有意义份额、评审对“是否发生”一致（全文见 references/knowledge-base.md）
## r1228A-1 · （全文已下沉 references/knowledge-base.md 同名小节，r1553A 正文预算下沉）
## r1228A-2 · 多语言 judge 要按语言写评分细则：接受本地读法（全文见 references/knowledge-base.md）
## r1228B-2 · 厂商 API 安全过滤要在评测里单列：被拦的样本既非模型失败也非通过（全文见 references/knowledge-base.md）
## r1229B-1 · 诚实/抗压类评测要按四态分解，不能二值 pass-fail：诚实回答（全文见 references/knowledge-base.md）
## r1229B-2 · 测“是否违背自己”要先取中性基线：standard_belief（全文见 references/knowledge-base.md）
## r1229C-1 · 评估要拆四问：结果对不对（outcome）/（全文见 references/knowledge-base.md）
## r1229C-2 · 运行证据按“能否据以重建决策”选字段，明确不采私有思维链；采集、脱敏（全文见 references/knowledge-base.md）
## r1230C-3 · （全文已下沉 references/knowledge-base.md 同名小节）
## r1231B-1 · （全文已下沉 references/knowledge-base.md 同名小节）
## r1232C-3 · 记忆检索基准的出题纪律：问题不泄答案（与答案无连续四词/六汉字重合）、gold 记到消息级并收全部复述、found@8+MRR 按 kind 分档（来源：Hugging Face《Can Your Agent's Memory Find the Answer? Introducing recall-eval》`https://huggingface.co/blog/recall-eval`，2026-12-09 发布 / 2,245 词，2026-12-11 r1232C 本轮实拉；逐串命中 `LongMemEval was not a good fit: it is built from chat histories, while a coding agent's sessions are mostly tool calls and tool results` / `It is worded the way someone would ask weeks later, and names its subject` / `It carries none of the answer` / `It shares no run of four words (six Chinese characters) with the message containing the answer` / `An answer is often repeated later, in a summary, a commit message or a follow-up session. gold lists these restatements too, and finding any of them counts` / `gold points to message 341, which holds the answer but never mentions …` / `scored on their first 8 hits` / `hit@1 hit@5 found@8 MRR`）（全文已下沉 `references/knowledge-base.md` 同名小节，r1497A 正文预算下沉）
## r1236C-2（全文见 references/knowledge-base.md）
## r1238B-2 · 目标式长跑的三段式条件与失败分诊：判官只读对话、条件必须可自证（全文见 references/knowledge-base.md）
## r1240C-3 · 目标循环的完成判定是"独立评委 + 可示证条件"，不是执行者自评 · （全文已下沉 references/knowledge-base.md 同名小节，r1505C-1 正文预算下沉）
## r1241A-3 · 覆盖是概率量：单轮只找到约一半，重要对象要跑两遍并按"缺陷身份"并集（全文见 references/knowledge-base.md）
## r1243A-2 · 性能对比用「预选四组 A-B-B-A 配对区块」，失败样本全留（全文见 references/knowledge-base.md）
## r1247A-3 · （全文已下沉至 references/knowledge-base.md 同名小节，r1473 预算下沉）
## r1254B-3 · 对等验收的评分规则：must/should/could 加权（全文见 references/knowledge-base.md）
## r1256A-2 · 评分器先锚定真实同侪再排名，别让模型给绝对分（全文见 references/knowledge-base.md）
## r1256B-2 · 阶段之间用“收据”接力，测试集用哈希锁封住，闸门要先拦住预埋缺陷（全文见 references/knowledge-base.md）
## r1257A-1 · 审 Agent 先分两层：Gate 管“检查有没有强制跑”、Loop（全文见 references/knowledge-base.md）
## r1257C-3 · 拷打式评测：提问不给定位线索，越界才亮证据（全文见 references/knowledge-base.md）
## r1284A-1 · 评分器先被自己攻：用"看起来对但语义错"的变体证明它会扣分（全文见 `references/r1284A-1_评分器红队.md`，本行仅留路由）
## r1284C-3 · 迭代前先做环境体检：壳故障会伪装成模型错误，预算不够只是截断不是能力（全文见 `references/r1284C-3_壳故障体检.md`，本行仅留路由）
## 下沉批次（r1285B-3 · 技能评测必须带「无技能基线」：报 pass/时间/toke … 共 4 节，KB-only）（全文见 references/knowledge-base.md）
## r1306B-3 · 门禁不能把执行者困住：块预算 + 崩溃一次即放行 + 只杀自己的进程（全文见 references/knowledge-base.md）
## r1306B-4 · 豁免是单靶心记录，不是"这次先放过"；豁免过多本身就是缺陷（全文见 references/knowledge-base.md）
## r1310A-1 · 行为评测断言的是"调了哪个工具、按什么顺序"，不是模型写的字（全文见 `references/r1310A-1_行为评测断言.md`，本行仅留路由）
## r1399B-2 · 技能评估先静态后动态，且必须能 compare 前后（全文见 references/knowledge-base.md）
## r1407A-3 · 每日自动化自评审：重复作业只有两条收敛路（全文见 `references/r1407A-3_自动化自评审.md`，本行仅留路由）
## r1438A-1 · 已下沉 `references/knowledge-base.md` 同名小节（2026-12-19 r1441 批，为新增小节腾位）
## r1438A-3 · （全文已下沉 `references/knowledge-base.md` 同名小节，r1442A 正文预算下沉）
## r1438C-2 · （全文已下沉 `references/knowledge-base.md` 同名小节，r1442C 正文预算下沉）
## r1439A-1 · （全文已下沉 references/knowledge-base.md 同名小节，r1446A 正文预算下沉）
## r1439C-1 · （全文已下沉 references/knowledge-base.md 同名小节，r1446A 正文预算下沉）
## r1440B-3 · （全文已下沉 references/knowledge-base.md 同名小节，r1447B 正文预算下沉）
## r1441A-2 · （全文已下沉 references/knowledge-base.md 同名小节，r1447B 正文预算下沉）
## r1442A-2 · （全文已下沉 references/knowledge-base.md 同名小节，r1447B 正文预算下沉）
## r1442C-1 · （全文已下沉 references/knowledge-base.md 同名小节，r1446B 正文预算下沉）
## r1443A-2 · （全文已下沉 references/knowledge-base.md 同名小节，r1446B 正文预算下沉）
## r1443C-1 · （全文已下沉 references/knowledge-base.md 同名小节，r1449A 正文预算下沉）
## r1446A-2 · （全文已下沉 references/knowledge-base.md 同名小节，r1449A 正文预算下沉）
## r1446B-1 · （全文已下沉 references/knowledge-base.md 同名小节，r1449A 正文预算下沉）
## r1449A-2 · （全文已下沉 references/knowledge-base.md 同名小节，r1451A 正文预算下沉）
## r1449B-3 · （全文已下沉 references/knowledge-base.md 同名小节，r1451C 正文预算下沉）
## r1450A-1 · （全文已下沉 references/knowledge-base.md 同名小节，r1451C 正文预算下沉）
## r1450C-3 · 分数下降≠背题：记忆诊断要三路证据，加契约后的 pass@1（全文见 references/knowledge-base.md）
## r1451A-1 · （全文已下沉至 references/knowledge-base.md 同名小节，r1474 预算下沉）
## r1451C-1 · 评估 AI 复现人类判断，天花板是"人类自己两半的一致性"，不是众数标签（全文见 references/knowledge-base.md）
## r1452C-3 · 人机增益要报"正负两向"：净增 16.00pp 是 +20.63（全文见 references/knowledge-base.md）
## r1453C-2 · 模型的排名会随"角色设定"翻转：独立执行 vs 当专家指导固定执行器（全文见 references/knowledge-base.md）
## r1454C-3 · 换模型不是"换个名字"：安全监视器是按旧模型激活训练的（全文见 references/knowledge-base.md）
## r1464B-3 · 轻量轨迹评测：离线规则档+启发式失败信号+固定预算序列化+单次（全文见 references/knowledge-base.md）
## r1464B-4 · 单次施测的信度系数无法隔离 judge：KR-20 在 judge（全文见 references/knowledge-base.md）
## r1464C-4 · 记忆稳健性用证据条件准确率 ECA：过期与投毒要相反写决策，单一固定规则管不住 · （全文已下沉 references/knowledge-base.md 同名小节，r1504B-2 正文预算下沉）
## r1465B-1 · 已下沉（全文见 references/knowledge-base.md）
## r1466B-2 · 评测先报丢弃率与拒答率：覆盖缺口在打分之前（全文见 references/knowledge-base.md）
## r1467A-1 · 过程闸只到结构为止：三档召回 50.6→75.0→93.7%（全文见 references/knowledge-base.md）
## r1468C-3 · 改规则只标注「两种改法会分歧」的输入：6 个标签纠 10（全文见 references/knowledge-base.md）
## r1470C-2 · （全文已下沉至 references/knowledge-base.md 同名小节，r1479C）
## r1471C-2 · 评委降级为顾问：确定性护栏优先于评审（全文见 references/knowledge-base.md）
## r1473C-4 · 两个模型判分员"彼此很一致"证明不了对：必须报与外部参照的一致性（全文见 references/knowledge-base.md）
## r1474A-2（全文见 references/knowledge-base.md）
## r1476B-2（全文见 references/knowledge-base.md）
## r1477B-2 · 挑测试用例别只按「预测力」：同级里优先分类多样性，且要定期重选（全文见 `references/r1477B-2_测试集挑选要保分类多样性.md`）；★只按预测精度选子集会让整类工作没被测，按「先列类型→同类里比预测力→显式列出没测到的类型→换配置就重选」；用极少近期历史选的子集对远期配置预测很差。来源 arXiv 2611.21452；判重 `taxonomic diversity`/`benchmark reduction` 全库 0；提升层 工作流／可复用 Skill。
## r1478C-2 · 两个结论"一致"不等于互证：先追它们是不是同一条证据算出来的（全文见 `references/r1478C-2_同源证据会继承同一错误.md`，零丢失）；★一致性检验前必须先画证据依赖：同源候选一致＝同一个错被复制，不是两个独立确认。来源 arXiv 2611.28970《A Design Space for Data Agents: Insights from KDD Cup 2026》；判重 `inherit the same error`/`证据同源`/`KDD Cup 2026 Data Agents` 全库 0；提升层 工作流／可复用 Skill。
## r1479C-2 · "不肯说"不等于"不知道"：验知识要禁掉"I don't（全文见 references/knowledge-base.md）
## r1482C-3 · "端到端专业交付"要按跨文件跨模态考：老基准去掉看图工具分数不变（全文见 references/knowledge-base.md）
## r1483A-4 · 上重工作流前先做 Stage-0 饱和检查：plain 12/12（全文见 references/knowledge-base.md）
## r1492B-3 · 步骤遵守率不能当效果指标：80% vs 3% 的遵守差，修复量是（全文见 references/knowledge-base.md）
## r1492C-1 · 三个"看起来在控、其实没控"的评测旋钮：seed 不管采样（全文见 references/knowledge-base.md）
## r1493A-1 · 安全评测的构念是「整段合适响应率」而非拒绝率：自伤域里拒绝本身就是失败，双用途域要帮正当版本、扣操作细节 · （全文已下沉 references/knowledge-base.md 同名小节，r1504B-2 正文预算下沉）
## r1493A-3 · （全文已下沉 references/knowledge-base.md 同名小节）
## r1493C-3 · （全文已下沉 references/knowledge-base.md 同名小节）
## r1496B-3 · 判分前先判"这条要求适不适用"：适用性判定要 reasoning（全文见 references/knowledge-base.md）
## r1497A-3 · （全文已下沉 references/knowledge-base.md 同名小节，r1551B 正文预算下沉）
## r1498C-3 · 评分与决策分开：多目标分项报，权重没校准前不合成一个总分（全文见 references/knowledge-base.md）
## r1499B-2 · （全文已下沉 references/knowledge-base.md 同名小节，r1551B 正文预算下沉）
## r1499C-3 · 多次采样取共识，计票规则要写死：过半才留、严重度取最高（全文见 references/knowledge-base.md）
## r1501A-2 · （全文已下沉 references/knowledge-base.md 同名小节，r1533A 正文预算下沉）
## r1501B-2 · 评测前先堵"答案可达"：执行器联网与关沙箱会把评分变成抄答案（全文见 references/knowledge-base.md）
## r1504B-2 · 个人助手十场景回归包：状态三分、拒绝即停、脱敏诊断件要写成可跑的验收项（来源：docs.openclaw.ai `/concepts/personal-agent-benchmark-pack`（3,863 字符，2026-12-21 r1504B 实拉）；逐串命中 `personal-reminder-roundtrip` / `personal-preference-recall` / `personal-redaction-no-secret-leak` / `personal-approval-denial-stop` / `Proof-backed task status reporting that keeps pending, blocked, and done separate` / `Share-safe diagnostics artifacts that keep useful status while omitting raw personal content` / `reports partial status and keeps retry boundaries clear`） · （全文已下沉 references/knowledge-base.md 同名小节，r1554A 正文预算下沉）
## r1505C-1 · 监控/可观测/评估三问分工，缺一门各有盲区；"状态成功"不等于任务成功，根因常在 agent 之外（来源：Dify 博客《How to Monitor and Evaluate AI Agents in Production》`https://dify.ai/blog/ai-agent-monitoring-and-evaluation`（14,225 字符，2026-12-21 r1505C 实拉）；逐串命中 `Monitoring shows what changed. Observability helps explain why. Evaluation determines whether the result was good enough` / `What changed over time?` / `Why did this run behave this way?` / `Was the result good enough?` / `Monitoring without evaluation can show that an agent is fast and inexpensive without showing whether it is useful. Evaluation without observability can identify a poor result without revealing the cause` / `A successful status does not prove task success` / `The root cause may sit outside the agent: an upstream node may pass incomplete data, a branch may route incorrectly, or a validator may accept an output it should reject`） · （全文已下沉 references/knowledge-base.md 同名小节，r1554A 正文预算下沉）
## r1511A-2 · 见 `references/r1511A-2_全文.md` 与 KB 同名小节（r1511A 落地·正文预算下沉）
## r1533A-1 · 自我改进实验先立预算恒等式：R=4k/P=3k，重复标签要在计数之前查（全文见 references/knowledge-base.md）
## r1551B-3 · 行为评测要造"无工具、固定日期、双变体"的场景卷，且全变体过才给分（全文见 references/knowledge-base.md）
## r1553A-3 · 批量跑卷要"缩批"而不是"加等待"：遇 429 自动减小每批请求数（全文见 references/knowledge-base.md）
## r1554A-3 · 评测 runner 先取回产物再销毁沙箱：rc=0 只代表进程退出（全文见 references/knowledge-base.md）
## r1556A-1 · 发布验收看"新版本真的在跑"而不是"更新被接受"：四种期望结局 +（全文见 references/knowledge-base.md）
## r1613B-1 · 录制会话造 Agent 测试环境：coverage.reads/writes + 缺证录制提示 + smoke 只证明启动 + probe 对拍真应用（全文见 `references/knowledge-base.md` §r1613B-1；提升层：工作流／工具）

## r1614A-2 · 验收报告分“真观测 / 合成评测器”：合成九段全过 ≠ 端到端通过（全文见 references/knowledge-base.md）
## r1615A-1 · 能力评估按证据分 L1–L4：起草/授权/传输拆开（全文见 references/knowledge-base.md）
## r1615A-3 · 任务验收四阶段 witness：seed 至少一败→after_edit（全文见 references/knowledge-base.md）
## r1617A-2 · action 一致性要跑五个真入口：UI/MCP/A2A/ChatGPT/（全文见 references/knowledge-base.md）
## r1617C-3 · 消息不是“发出去/没发出去”二态：用 input 身份把（全文见 references/knowledge-base.md）
