# r1456 存档｜41 个技能的精简前 description 全文（2026-12-19）

> 精简后新描述见各 SKILL.md frontmatter；本文件仅作回退/对照用，勿作为触发依据。

## agent/agent-guild

```
智能体协会（agent-guild）— cross-agent shared memory. 本机多个 AI agent 共享
同一份身份、规则、记忆与交接消息 — 纯本地 Markdown/JSON，无服务器。

触发（任何自然等价表达都算）：
· 身份/习惯："我是谁" "我的身份/习惯/偏好" "who am I" "my routine"
· 回忆/历史："你记得吗" "之前聊过" "上次我们" "what did we discuss"
· 写记忆："帮我记住" "记一下" "沉淀一下" "remember this" "记到日志"
· 跨 agent："告诉其他 agent" "交接给" "让 XX 也知道" "hand off to"
· 当前状态："现在在做什么" "当前任务/焦点/进度" "current focus"
· 数据卫生："整理一下协会" "清理过期数据" "协会瘦身/归档" "防止数据劣化"
  "groom" "cleanup" "archive old data"
· 加入："加入协会" "初始化协会" "join agent guild" "install this skill"

能力：读/写共享身份、规则、焦点；收件箱交接；每日日志；跨 agent 学习台账
（错误/纠正/特性请求 → 复发追踪 → 晋升规则或萃取共享 skill）；数据卫生
（bootstrap 后自动 groom：过期日志/焦点/台账归档、审计轮转，防数据劣化）；
`ag init/adopt/bootstrap/doctor/groom/upgrade/learn/review/resolve`
（upgrade **只查新版并提示，绝不自动更新**——更新须用户授权，见 §升级纪律）。
未加入？先跑 docs/ONBOARDING.md。、审批模式、分层授权、只读免审、gated actions、Manual/Auto/YOLO、Auto≠沙箱、越权复核、goal、验收标准、定义完成、粘滞质量门、amend/pause/resume、逐轮评分、记忆与技能、AGENTS.md、按需加载、全局vs项目、自改进回滚路径、不可恢复污染、冻结难解锁、transcript 乱序、撤回须传播到派生副本、事件名与实现语义不一致、Agent Card 发现与验签、中断态留在同一任务、单父规则、上下文两层分离
```

## defaults/ci-context

```
上下文工程与预算（Context Intelligence）。当任务涉及长上下文压缩、token预算与窗口退化、提示缓存命中率、把约束放进确定性hook而非advisory context、标称窗口与有效长度区分、评估顺序误判时使用。13模块CI载体。前缀缓存块级链式哈希/三级驱逐/隔离维度。context editing(removal≠summarization·applied_edits回执+count_tokens破缓存)。注意力汇聚与流式无限上下文(softmax残余压首token·驱逐sink困惑度悬崖·4 sink+滚动窗·sink量化脆弱性)。注意力两时间窗(H2O累积淘汰+近端双保·SnapKV预填充前投票·静态剪枝随指令错位)。RoPE外推(PI线性插值/NTK改base/YaRN按波长混合加温度·保真注意力模式与entropy才是成败真因)。KV低比特量化(KIVI非对称2bit·key逐通道outlier·value逐token)。软token压缩·KV分层·FlashAttention(tiling增量softmax·重计算换HBM)·MemGPT虚拟上下文(RAM↔外存分页·70%水位·递归摘要失真)。Mamba(S6·扫描·有损压缩·SSD对偶)。长上下文退化根因(n²注意力·位置偏倚U型·有效长度<标称)·MQA/GQA共享KV头(KV∝头数·带宽瓶颈)·投机解码(draft提k候选·接受率min(1,p/q)+残差保分布·拒绝丢后缀·每目标趟承诺token才是速度量·Medusa/EAGLE去独立drafter)。PD分离prefill/decode(Prefill-Decode Disaggregation·prefill吃算力decode吃带宽·DistServe goodput·chunked prefill的O(N²) KV重载·KV按chunk流水只露最后一块·异构TP descriptors暴涨staging压回·D侧准入512预留队头阻塞·P:D配比·early vs prefill_complete·KVPoll取MIN·MLA须DP attention)。LostInTheMiddle(U形)。多agent结果合并(两两排序·GenFuser·自一致性·G-Eval·RRF·refine/compact/tree_summarize/map-reduce)。
```

## defaults/wb-context-compressor

```
上下文聚焦（**只管输入侧：源材料 → 我**）。处理长命令输出 / 大日志 / 长文档 / 历史上下文时自动应用：只注入与当前任务相关的信息，不重复搬运无关上下文；摘要不得丢失关键错误、关键数据、关键步骤；用户明确指定要保留 / 参考的内容（偏好、约束、历史产物）不得丢弃；长期指令文件（AGENTS.md / skill）失效时按其被忽略的原因排查而不是重复粘贴；**压缩时机按任务状态定、不按 token 数定（子任务完成才压，半途/卡住禁止压）**；放进来的材料要过准入、暴露面要最小化；**窗口撑满时按四步降级（大输入转检索 → 砍工具/MCP 数量 → 限历史轮数 → 才换大模型）**；**记忆要持续裁剪而非只存**；验证、测试、安全检查等必要步骤一步不省。**重产物生成（YAML/HTML/多轮 lint）下沉子上下文，主会话只收"路径+待决项+未通过项"（实测 15k 进 0.2k 出），无子 agent 时要显式声明内联降级**。**输出侧的废话压缩不归本技能，走 `wb-max-token-saver`。** 触发词：上下文太长、撑满了、超限、被截断、摘要、保留哪些、别丢关键信息、记忆膨胀、记忆太长、检索不到、找不到以前说的、只给相关的、工具输出太长、MCP 挂太多、历史轮数、换大模型、降级、忘记前面、信息被挤掉、静默截断、裁了就变义、注入文件、条件注入、前缀缓存、恢复注入、压缩预算、总账、脱敏。、dirty 节点、陈旧产物、缓存失效、失效传播、复用旧结果、底座开关、持久化默认关、缓存不命中、配了不生效、三级默认、全局覆盖父级、存储可达性、跨运行复用、知识保留、记忆生效了吗、最后一轮还带着前面的事实吗、对话退化、重复短语、低熵、滑窗评测、无标注监控、轻量启发式指标、原生压缩、provider 压缩、压缩不生效、压缩要落盘、摘要可携带、compactUIMessages、HTTP 200 不等于读到、登录墙、JS 壳、正文空检测、可见文本词数、大 HTML 落盘要先校验、GPT Store 需登录、工具结果缓存、缓存落临时目录、脱敏按字段名、忽略分隔符、字段清单是替换、默认脱敏在后、保留关联性、首尾字符、脱敏三档、加工是替换、保留系统提示、加工顺序、加工层不能短路、历史没有系统提示、系统提示静默失效、覆写开关、权威归属、命中直返、既读又改、按输入定预算、伤害上限、校准回退、退回全文、压缩策略
```

## defaults/wb-max-token-saver

```
动作与 token 压缩、答案优先（已合并原 caveman 技能，**管输出侧：我 → 用户**；输入侧"读进来怎么取舍"不归本技能，走 `wb-context-compressor`）。每轮回复默认应用：先给结论（answer-first）、无空泛套话、无 AI 味填充、无重复开场白；工具输出 / 日志 / 长文本只保留与问题相关的要点，不原样堆砌；做长任务时控制上下文与工具调用的消耗（少读、按需读、不重复读）；完整文档 / 报告 / 分析任务按完整交付、不因"简短"缩水；结论必须基于已核实证据；安全警告 / 不可逆确认 / 多步顺序 / 用户要求澄清时临时恢复完整句式，之后立刻恢复压缩。触发词："caveman mode" / "use caveman" / "less tokens" / "省 token" / "降低调用成本" / "换便宜模型" / "模型降档" / "先强后弱" / "一次性成本" / "边际成本" / "减少轮数" / "换挡信号" / "热路径" / "别唠叨" / "正常模式" / "off"。关闭："stop caveman" / "normal mode" / "正常模式"。、裁剪保序、部分保留超预算、请求级开销双计、复合内容漏计、超大工具结果延迟注入、延迟加载命名空间封装
```

## defaults/wb-ponytail

```
写代码 / 实现功能类任务前的决策阶梯（YAGNI）。当用户要求写代码、实现功能、加特性、修 bug 涉及编码时自动应用：先判断是否真需要、是否已有现成方案、能否用标准库 / 平台原生 / 已装依赖解决，最后才写最简可用代码。非代码任务（写作、文档、研究、数据分析）不套用；生成类视觉任务（生图/视频/网页）转 `wb-visual-gen`。触发词：少写代码、别造轮子、有没有现成的、能力基线、环境支持吗、这个能删吗、为什么会有这个、留着没用吧、别乱改别的、改动范围、你怎么理解成这样、顺手改一下、agent 架构、别上复杂编排、单一 agent、要不要拆子agent、内建工具还是 MCP、工具白名单、省了多少、收益数字、没有基线就别给数、装了没调用、下载不等于安装、资产清点、不欠改、半迁移状态、复用托底、工具重叠、选错工具、开关三态、默认值覆盖、只读声明、误拒比弱答案更糟、缺席构成语义、修好就是删掉、不改默认除非测量、no-op、本轮用不上、能力协商、能力清单会过期、一个服务一个专职通道。、先跑切片、子代理用什么模型、后台没工具、编排一层、最小架构优先、框架 boilerplate 技术债、确定性条件优先、语义路由闭域、场景枚举即出口、路由要不要用模型、能描述就别编程、默认声明式、例外清单要穷举、不确定就从声明式开始、标识与文案分离、改文案不丢数据、可见性互斥、跨档比较、选择偏差、同难度对照、不设参数、默认值不是中性、推理强度、换模型重置、模型专属档位、off不可用、默认就是off、推理要花钱、缓存前缀、子agent上下文包、记忆水位、20块回看
```

## engineering/multimodal-intelligence

```
多模态理解：让 Agent「看懂图片」「读出文字」。生成质量FID可比性陷阱（有限样本协方差使FID随样本量偏高近似1/n·2048维放大/只同样本数同网络同预处理可比·只匹配均值协方差丢多模态结构·保真度与多样性需precision-recall拆开·不读prompt无法评文图匹配）；Vision 管画面语义（界面/故障图/流程图/商品图），OCR 管图片/PDF 文字表格结构化提取：前者看懂意图，后者读取文字。当用户发来截图/照片/扫描件/带图文档并要求理解内容、识别界面、判断故障、提取文字或表格时使用。触发词：看这张图、截图分析、识别界面、读一下这个 PDF、提取表格、图片转文字、扫描件识别、流程图理解、故障截图、OCR、图文理解。不适用：生图/改图（走 ImageGen）、纯代码或纯文本任务。色彩管线与色差口径：sRGB线性光·ICC渲染意图与D50 PCS·ΔE公式版本四元验收。；主观评测协议（六项控制/MOS+95%CI/ACR·DSIS·DSCQS·ACR-HR选型/观察者筛选）。；生成式描述评测（SPICE 场景图语义命题 F-score/n-gram 重叠既不必要也不充分/系统级相关 0.88 与句子级 τ 0.45 两口径必须分开报/参考数改变绝对分）。；目标检测与分割评测（IoU定TP/FP/FN·COCO mAP=12指标10阈值平均·Dice=像素F1与IoU单调等价·mIoU与PixelAccuracy分报·mask/box同协议只换IoU算法）。；非视觉捷径与语言先验（VQA 盲模型靠问题文本「闭眼答对」/VQA v2 互补图配对逼模型用视觉/VQA-CP 答案分布偏移打回原形/无图像基线当主实验变量测视觉依赖/开放题归一化与多标注投票）。；文图对齐组合式验收（CLIPScore 词袋化混淆主谓颠倒/VQAScore 用 P(Yes)/GenEval 目标检测实例级计数位置属性绑定·六类分报/GenAI-Bench 1600 组合提示+15000 人评/位置墙与属性绑定是短板）。；物体幻觉评测（CHAIR-I/S 受提示措辞影响可翻倍·POPE 轮询式 yes/no 三负采样 Random·Popular·Adversarial·正负1:1·Yes率偏置·提示鲁棒性std·只测物体存在不测属性数量位置）。
```

## engineering/vi-fact-verification

```
事实与结果验证（Verification Intelligence）。事实/来源/数据/验收核对·独立性+来源分级+真/误导/夸大/缺证据/假评级。EI验执行过/VI验对不对，互补。变异测试（算子/存活/等价）、Youden J（Se+Sp−1·ROC垂直距）、多重检验（FWER/FDR/Bonferroni/BH·family）、AUC-PR/AUPRC·precision随π·DeLong、conformal/split、模糊测试·SanitizerCoverage、成员推断MIA、对抗验证、训练服务偏斜、核验权分离、Bland-Altman（相关非一致·平均差·Δ）·IRR、量具GR&R/MSA（EV/AV·%GRR10/30·ndc≥5）、生存分析（KM·删失·log-rank·Cox HR·PH检验）·Brier（严格适当评分·Murphy分解）·Grubbs（掩蔽禁迭代）·校准斜率/H-L（大样本假显著）·Egger漏斗图（截距≠偏倚·k≥10）·竞争风险/Fine-Gray·决策曲线DCA·验收抽样（n/c定αβ·AQL/LTPD）·V&V（规格/产品·四法·独立性三维）·NRI/IDI（分类vs连续·非proper·净获益）·嵌套CV（内层选参·外层估泛化·winner's curse·各类泄漏）·多重插补（MCAR/MAR/MNAR·Rubin）·贝叶斯BF（不设阈）·GRADE（4级·5降/3升·SoF）、Bootstrap乐观偏差（apparent·Harrell/.632·EPV10）·VIF（1/(1−R²)·Tolerance倒数·阈值随目标变·只膨胀系数方差·条件数补近奇异·BVA/EP（代表值+边界）·信号检测论d′/判据c/β（辨别力vs倾向·H/FA）·Kendallτ（τa/b/c校正·小样本优先）·ICC（1/2/3,1·绝对vs一致·平移仍=1·KooLi95CI）·EFA/CFA（全载荷vs钉死交叉·分样本避循环）·重测信度（ICC双向混合绝对一致·Pearson盲系统平移·间隔/练习效应）·MTMM（效度对角线最高·异trait低·方法变异·CFA3×3）·AIC/BIC/AICc（拟合+惩罚·最小者优·不可比陷阱·小样本AICc）·效标关联效度（三分正交·同时vs预测按效标时点·concurrent幸存偏差·r>0.7污染·信度封顶）
```

## engineering/wb-agent-evaluation

```
Agent 评估能力：让 Agent 不仅完成任务，还能判断自己完成得好不好。覆盖 Agent Trace（执行轨迹）、Observability（可观测性）、过程评估、结果评估、LLM-as-a-Judge、 指标设计。核心产出：对真实 WB 任务复盘，区分「结果问题」与「执行过程问题」，并证明优化有效。当用户要求复盘一次 Agent 执行、评估某个技能/工具选择是否正确、检查是否存在无效步骤或未验证结论、 设计评估指标时使用。触发词：复盘、评估这次执行、做得好不好、过程评估、结果评估、执行轨迹、LLM 评委、LLM-as-a-Judge、指标设计、trace 分析、无效步骤、未验证结论、优化有效吗、 评测口径。不适用：单次任务的排障（走 wb-debug-loop）、生成物验证（走 wb-artifact-verification）。、online perturbations、execution failures、task interruptions、mission updates、skill-level interface、干净回合基线、适配收益随长度递减、online perturbations、 execution failures、task interruptions、mission updates、skill-level interface、干净回合基线、适配收益随长度递减、framework_issue、 foreign workflow read、harness 泄漏不算 agent 失败、仍计入 pass rate、failed calls do not count、超时优先、harnessFault、 过度自信失败、不确定性不是正确性代理、accepted-set 准确率、预算对照、可比预算下报告、架构结论依赖预算、机械验证优先、LLM judge 替代路径、授权动作降级为交互即验收失败、 凭据有效≠连接可用、 版本漂移、三态归因、决策规则先于结果、等价性误推、执行态与解释态、同实验判定、读回校验、stale pass、错因通过、改动行未覆盖、--changed、--baseline、 readiness≠完成、 fake-provider 单列。全量触发词与适用场景见正文末节「触发词与适用场景（全量）」
```

## engineering/wb-artifact-verification

```
对"生成出来的东西"做独立验证并给出明确的成功/失败判定。当用户要求"验证生成结果""验证这个脚本/代码能不能跑""验证是否成功""帮我确认结果对不对""check 一下生成物""验证执行结果"， 或给出"先生成再验证再反馈"这类任务时使用。核心是三条互相独立的证据源（独立算法 oracle / 外部已知常数 / 随机差分模糊测试）+ 故障注入（变异测试）证明验证器本身有检出能力，禁止只跑一次"看起来没问题"就宣布成功。 另含"证明检查真的跑到了"：非零退出不等于检出（import 报错/构建失败也非零），须打到达标记；被测方须侧盲；判不出结果时"不确定"是一等判定，不得默认通过、不得伪造因果。另含"验证通道禁止副作用"：验证命令不得借检查之名做发布/部署/推送/外发。 触发词：验证、能不能跑、接受态绑定单报告、harness 塑形信念、belief-rollout 诊断、终端成功看不见分叉、BIWM、证据被 harness 压缩、attestationHash 排除 checkedAt、同状态同哈希、审计四元组、启用新规则域须复审刷新、间隔截顶防计时器溢出、缺席折叠成空集合、校验两端同源自证恒真、压缩切点避开 tool 对、缺口标注禁止猜测、被调用方 commit 调用方 session、flush vs commit、transaction already closed、expire_on_commit、extract_class_name、 first Component subclass、run2 not found in First、data.type 优先于 vertex_type、fault-enforcing tests、 测试通过不等于正确、counterfactual monitor、recoverable checkpoint、false-alarm 2.0-3.3%、cross-provider review、 explicit failure states、truncation levels、read-only 假设要实测、并列时间戳分页、游标缺 tie-breaker、 模型产出作观测记录、准入策略按假阳性上限、分隔符被硬编码、序列化往返不对称、夹具必须封闭、证据保留、压缩验收。全量触发词与适用场景见正文末节「触发词与适用场景（全量）」
```

## engineering/wb-debug-loop

```
有纪律的排障循环（诊断 bug / 报错 / 性能回归的根因）。当出现报错、崩溃、白屏、500、失败、失败原因、找不到原因、查不出、定位、排查、排障、根因、复现、回归、性能变慢、卡顿、内存泄漏、 超时、内存溢出、debug、troubleshooting、root cause、stack trace、崩溃日志、模型行为、幻觉、选型、补丁、修复验证、patch、变体、这算 bug 吗、加固算修复吗、 兜底不是修复、重试掩盖、静默降级、缓解不是修复、改指令算修了吗、装了不生效、静默失败、幻影字段、声明但未写入。不适用：只是"该不该写这段代码"的取舍（走 wb-ponytail）、多步实现任务的规划与交付（走 wb-spec-driven）、任务级"点名目标全量覆盖 / 失败换路攻坚"纪律（走 wb-execute-discipline）、卡住运行恢复、同标识嵌套事件开合计数、completion event replaced、stayed in Running、partial success 映射、NodeStart 优先级、僵尸运行、重放安全按操作分面、502 禁重放创建类、Retry-After 不是重放许可、custom retry 重置耗尽预算、进程级共享态清理归属、cleanup 越界清 startup 态、concurrent invocations race、跳过非本职钩子、 overlapping invocations 回归测试、过期注释 thread-local、失败汇总逐项带原因、理由与标记同检查器产出、validateProps 同源、不怪 schema 接受的引用、每步 invalid 理由、误导性原因比没原因更贵、原因清单逐条可达、把读者引向没坏的东西、原因按目标形态裁剪、错误文案是契约、词面回归测试、按 ID watch 改名不触发、403 不进 404 分支、TTL seconds*1000、absolute deletion date、valid date in the future、7-day minimum、alreadyDeleted、 audience human、AI 孪生动作、消费者退出生产者仍跑、关闭要传播到下层流、shield 异步关闭、后台清理任务只跑在 leader 内存定时器。全量触发词与适用场景见正文末节「触发词与适用场景（全量）」
```

## engineering/wb-execute-discipline

```
任务执行纪律（覆盖零省略 + 失败持续攻坚 + 失败≥2次必根因诊断）。当用户点名一批目标（站点 / 仓库 / 文件 / 信源 / 清单）要求"全部学完 / 全部处理 / 一个都不能少"，或执行中出现失败（访问失败、 超时、被拦、报错）时应用：用户点名的每一个目标必须真实执行，不得抽样、轮换、以旧代新、静默跳过；失败不等于放弃，必须逐级换路径继续攻（直连 → 镜像/备用域名/API → 浏览器渲染 → 替代入口）； 同一目标失败 ≥2 次必须先停手写根因假设、用最小探针验证、纠正后再试新路径，禁止对同一命令原样重试。触发词：一个都不能少、全部学完、全量、零省略、不能跳过、失败了继续、别放弃、再试、换条路、 为什么错、不再犯、失败两次、老是失败、重复失败、信源全拉、全量实访、定时任务执行、周期任务执行、重试有意义吗、200但没内容、空壳页、重放幂等、崩溃恢复、限流预防、分批、批大小、条件循环、终止条件、 无限循环、缺信息要问、把失败当空结果、毒化产物、传输损坏、固定字段、编造身份。不适用：单个 bug / 报错的技术诊断循环细节（走 wb-debug-loop）、强删、清理被拒、结果树重跑、确认词、 验证边界、不重跑、定点修复、全量验证、格式化不重跑、CI 兜底。、注入失败测韧性、hook 担保硬约束、部分完成度连续分、并发上限、槽位释放、暂停占槽、超限行为、队列代价、并发不是限流、可用余量、 容量快照、自己记账、跑完不释放、客户端超时不等于取消、等待时释放、检查点重放、不死锁、占槽还是放手、可重放性、失败传播、部分成功、下游被跳过、跳过传染、旁支是绿的、停了不等于收权、令牌leeway、 工具里叫停、工具内重试、停止是完成不是取消、兄弟调用、调用次数上限、上限会重置、批次截断、上限算谁的、工具钩子、改参数再调、钩子顺序、顶替返回值、暂停不是失败、熔断状态、错误回调收不到暂停、步骤级定位、 span 过滤、保数据不保性能、按类型粗筛、过滤顺序、我不处理、责任链、待处理请求、挂起、拦截被吞、拒答当正常输出、审批门、执行前一刻阻断、暂停落盘、批准过期、动态阈值、三级分类、置信不是授权、 可逆性、能不能撤销、可重试标记、首个响应即终局、广播不等于会签、超时分支、没人回、挂起双出口、取消链接。全量触发词与适用场景见正文末节「触发词与适用场景（全量）」
```

## engineering/wb-release-maintain

```
仓库发布与依赖维护（合并 Claude Code 自动化 Skill 的 Changelog Miner、Release Notes、Dependency Guard 三个能力：从代码改动找关键变更补遗漏、 从 diff 提炼用户可读的更新说明、升级依赖前先看破坏面）。当需要为仓库写更新说明/发布说明、梳理一段改动里哪些是关键变更哪些有遗漏风险、升级依赖前评估影响范围时使用。不用于日常 git 操作（走 github skill / gh CLI）、不用于排障（走 wb-debug-loop）。、输入集版本化、评测集版本、复现门票、未版本化不许续、增量版本、旧引用钉旧版、兼容面判定、存量自动升级、 新老行为并存、版本区间声明、特性声明单一来源、轻量版本化、发布态语义、草稿发布不可变快照、回滚重发旧版、提升扇出、停用挡在用、交付证据门槛、3 个真实可访问不重复案例、完整交互过程、评分项与否决项分列、 证据可复跑、配对按稳定 id 优先于名称、改名因此降为非破坏性、rename-column、破坏性判定只留丢数据操作、拒绝集显式枚举且拒写、swap cycle 拒绝、id 跨表冲突、包内重复 id 拒绝、旧包按名配对静默采纳包 id、竞态限制诚实声明、diff 面板锚点、top panel 将被更新的一方、推拉面板互换、节点级 JSON diff、trustedSource、clearBindings、 credential blanking、一路由一读模型、license 只 gate 写、RBAC_ACCESS_POLICY_BINDING_LOCKED、replace vs append、 aes-256-gcm、MAX_BYTES_OVERHEAD、CBC fallback、多段推送第二段被拒、stable vs beta tag、renovate 只取稳定、apiKeyId 计数键、轮换不重置预算、ms_outlook 重命名、回调 URI 变化、required_mcp_variables、默认租约载体、重启丢租约、active_slots 不释放、os.path.exists 对远端恒假、python_version.txt unknown、加入与移除判据不对称、发布提交重解析锁、release 夹带依赖升级、缓存失效、先删叶子再删父。全量触发词与适用场景见正文末节「触发词与适用场景（全量）」
```

## engineering/wb-skill-authoring

```
Skill 的写法与体检：触发词设计、description 质量、文件拆分、跨工具迁移、安装前安全审查、安装后接线、触发评测、盲测、诱饵用例、no-skill 对照、效果归因、技能无增益、技能抢触发、 误触发、负向边界、不适用于、审计技能、技能过期、拼写错误、乱码、失效工具名、重复触发、技能快速路径表、双路由、meta-router、description 上限、name 规范、快照基线、触发率、 近失、指令改写、改了指令还是不行、改了两遍还是这样、调指令算修了吗、别再加一句必须、拆技能、技能合并、技能去重、查重、技能素材来源、gotchas、控制度校准、给默认不给菜单。、规则该写多少、 AGENTS.md 变长、allowed-tools 是限制吗、禁用工具、权限叠加、停用还是删除、参数分发、万能技能、专用子代理、防递归、显式契约、靠推断、角色重叠、示例与考题要不相交、自动放行的兜底层、 硬禁清单、技能选择准确性评测、不需要却加载、选错 skill、评委团、集成必须留子分、ensemble、多评委同签名、judge_scores、可溯源、provenance、CI 出证、无旁路、 禁读环境变量与文件系统、输入走显式参数、审计面等于参数表、一个包一个服务、代理层不受理、可重跑产物、脚本沉淀、不许硬编码结果、连跑两次存证、产物自带说明、版本号不塞 description、双榜分离、 社区热度榜、官方自研榜、创建者域名标注、匿名统一标签、纯 UI 信源不学、审计盲区、只记写不记读、传参值不入库、失败也留痕、跨面不同步、surface 能力面、按面降级、导航四信号、签名强度、 显式调用跳过路由、@标识调用、语义检索、诚实无匹配、skillContentHash、baseSkillHash、保存缺基准 400、基准过期 409、publish pins refs、delete refused names agents、scope inheritance、flag off 全路由 404、reviewability debt、accountable contribution、 预烘技能包、baked bundle、manifest hash 不命中、分发面与可见面、load_skill 不服务、三条件诊断、scope 优先、全量触发词与适用场景见正文末节「触发词与适用场景（全量）」
```

## engineering/wb-spec-driven

```
规约驱动的多步实现（Spec-Driven Development）。当用户要求做 3 步以上的实现任务、跨会话长任务、或需要自主跑到交付的编码/改造任务时自动应用：先立规约（constitution + 本次变更 spec，含验收标准与范围外）→ 信息不足先澄清长任务、按计划执行、自己跑完、交付给我、实现方案、重构、改造、批量修改、跨会话任务、交接、handoff、接手、新会话继续、陌生代码、先看全局、设计一页纸、可点地图、决策控件、不预选、先锁后计划、页面长胖、spec、验收标准、需求不明确、先澄清、防静默跳过、设计防呆、防错、执行前评审、评审计划、失败封闭、执行简报、失败处置、回滚还是提交、跳过还是重试、任务准入、交给 AI 多少自主权、实习生判据、错误代价、敏感数据、预算校验、中途提权、无人值守、人工关卡、HITL、不可逆操作、人在环中、可以拒绝、范围治理、静默缩水、分解不缩水、架构不变量、约束漂移、规划包络不等于 SLA、路线图别说成已交付、任务要自包含、委派失败、响应对不上号、并发等待、派活还是提问、谁能派活、委派死循环、问太多、角色重叠、验收写 golden 还是 rubric、一次通过算改进吗、评审带宽、diff 按逻辑分组、发现要分置信度、状态先声明后使用、运行期不许新建键、状态 schema、单次执行状态、随机键、默认不可复用、键的确定性、模板键、键函数被静默忽略、多来源谁生效、模糊度闸门、欠规格请求、提问的锅还是模型的锅、进生产前 triage、分流澄清还是升级模型、只打分不分流、状态容器、执行上下文、1MB 上限、序列化开销、大产物留引用、子执行隔离、可独立重跑、上层配置语义、继承还是触发、静态动态语义不同、管线级不跑、被忽略的参数、声明位置决定语义、该不该问、重要假设、多解并存、静默假设、问的成本、轮数平方、澄清策略、平均轮数、累计惩罚、先查再问、并发汇聚释放下界、barrier 无 PENDING 即释放、策略只许提前不许推后、stillRunning/timedOut/notDispatched 分账、signalsTruncated 明示、恢复形状八字段。其余 8 条见正文「触发词（全量）」节（全量清单已随正文保留，无删减）。
```

## engineering/wb-subagent-delegation

```
子Agent委派纪律（Subagent Delegation Workflow）。只有当任务能真正并行或明显提升效率时才调用子Agent；主Agent负责目标、任务拆分、分工、结果汇总；子Agent只处理明确范围，不重复调查他人已负责内容；子Agent返回结构化结果；主Agent统一去重、冲突检查与最终整合；简单任务禁止为"看起来高级"而调用多个Agent。触发词：子Agent、子代理、委派、并行处理、分给几个Agent、多Agent、并行跑、delegate、能不能并行、分工、派活、同时跑、并发、聚合结果、去重整合、等不等子代理、A2A、Agent2Agent、任务终态、contextId、referenceTaskIds、artifact 版本、Agent Card 签名、Agent Card 规范化、推送通知验签、handoff 授权、is_enabled、on_handoff、input_filter、remove_all_tools、nest_handoff_history、多 agent 拓扑、subagents 调用次数、handoffs 成本、AgentWorkflow、Orchestrator agent、Custom planner、五模式编排、manager_llm、ExternalTermination、CancellationToken、ParallelAgent、session.state 写冲突、HandoffMessage、parallel_tool_calls、allow_repeated_speaker、selector_func、candidate_func、Task Ledger、Progress Ledger、MAST、context rot、上下文腐化、compaction、结构化笔记、执行图、消息图、MessageFilterAgent、activation_group、agents as tools、allow_delegation。
```

## media/pi-audio

```
音频感知（Audio/Speech Perception）。当需要把录音/会议/播客/通话转成文字、标"谁在什么时候说了什么"、生成字幕、做语音合成（TTS）、识别音频事件（警报/音乐/故障声）或理解音频内容时调用。提供 ASR 选型（AudioTranscribe 本地/Whisper API/faster-whisper/whisperX）、长音频分段并行、VAD 去静音防幻觉、pyannote 说话人分离与时间戳对齐、LLM 后处理、SRT/VTT 输出、TTS 与隐私护栏。不用于音视频格式转码（走 rg-ffmpeg-tools）、图像理解（走 multimodal-intelligence）。；响度归一化与 LUFS 测量口径（K-weighting/双门控/M·S·I 三时间常数/真峰 dBTP）；声音事件检测 SED 评测口径（segment-based F1/ER vs event-based collar F1 vs PSDS 交集匹配/DTC·GTC·αCT·αST 参数/50 工作点/threshold-independent/跨数据集与年份分数不可比）。；语音反欺骗评测（ASVspoof 三任务 LA/PA/DF/有 ASV 看 min t-DCF 含 C0·C1·C2 串联 ASV 性能、无 ASV 的 DF 看 EER 不可跨任务比/progress→eval EER 崩塌是过拟合泛化失败/四基线 CQCC-GMM·LFCC-GMM·LFCC-LCNN·RawNet2 用 2019 数据无增强）。；DTW 动态时间规整（非等长序列模板匹配·规整路径三约束边界/连续/单调·O(mn) DP 递推·不满足三角不等式非真距离·Sakoe-Chiba 带与 Itakura 平行四边形约束·soft-DTW 可微损失·与 MFCC/log mel 前端配合的孤立词识别）。；GCC-PHAT 声源定位（TDOA 模型 r1=s+n1/r2=s(t−D)+n2·互相关取峰·PHAT 权重 G12=S12/|S12| 只留相位·IFFT 取峰·抗混响降峰展宽·单对只估 broadside sinβ=cτ/L·多对非共线最小二乘解方位俯仰·早期反射20dB/框长5.3ms/SNR>5dB误差<3°·温度补偿c(T)）
```

## media/visio-image-rebuilder

```
Rebuild or restyle editable Microsoft Visio diagrams from reference images and existing .vsdx files, then export deliverables as .vsdx, PNG, SVG, PDF, or PPTX. Use when the user asks Codex to open Visio, recreate a diagram from a PNG/JPG/screenshot/reference image, match a scientific model figure, update colors/typography/layout in a .vsdx, calibrate panel coordinates to avoid shifted or overlapping submodules, or make publication/presentation outputs while preserving Visio native editable shapes rather than embedding the reference image as a flat picture.
```

## meta/agent-evolution

```
智能体持续进化引擎：将每次高价值任务自动沉淀为可复用 Skill、经验与规则，并统一调度已有 Skill 体系完成智能调用、持续优化、工作流记忆、安全检查与生命周期治理，杜绝重复造轮子。触发：完成复杂任务后需总结方法、发现可复用流程想生成 Skill、任务收尾想自动复盘、希望 Agent 少问多想自主进化时调用。IRL逆强化学习（演示反推奖励·歧义消歧·MaxEnt/GAIL/CIRL·迁移边界）；DDPG（连续动作确定性策略梯度·DQN trick+DPG·replay+target软更新tau·探索噪声·SB3≈TD3）；MAP-Elites质量多样性（网格存档·行为描述符·QD-score·CMA-ME/ME-MAP-Elites·PBT-MAP-ELITES）；内在动机与好奇心（ICM前向误差+逆向模型滤噪·RND固定目标r_int=||z_pred−z_target||²解noisy-TV·NGU长短探索57 Atari超人类）；Diffusion Policy 扩散策略（条件去噪·动作序列score梯度·receding horizon·多模态锁定·time-series diffusion transformer））；NoisyNet参数空间噪声探索（权重μ+σ⊙ε·尺度随梯度自调·因式分解f(x)=sgn(x)√|x|·替ε-greedy/熵奖励·跨步一致状态相关）；PER优先经验回放（TD误差优先级·比例式p=|δ|+ε与排序式1/rank·sum tree/堆分层采样·P(i)=p^α/Σp^α·IS权重(N·P(i))^{-β}·β退火·41/49游戏）；Ape-X分布式优先经验回放（行动学习解耦·集中优先replay+actor算|TD|初优先级·double-Q+nstep·57游戏数据百倍）；R2D2循环回放DQN（Ape-X加LSTM·回放致循环状态陈旧·stored state+burn-in）SIL自我模仿（只学R>V正部·下界Q免重要性采样）EfficientZero（SimSiam时序一致）Rainbow DQN（六改进集成Double/PER/Dueling/多步/分布式C51/Noisy·消融回答哪些可叠加且贡献不均·数据效率与终值SOTA）MADDPG（CTDE·联合动作critic·只对自身a_i求梯度·非平稳性）ORPO比值比偏好优化（无参考模型）
```

## meta/di-decision-tradeoff

```
决策权衡分析（Decision Intelligence）。当用户面临 ≥2 个可行方案、需要在成本/收益/风险/可行性之间权衡、或要求"帮我选/对比/排优先级"时调用。提供加权矩阵/Pros&Cons/Pre-Mortem/机会成本/ICE/RICE/单向双向门，EU/EVPI量化与"该不该再调研"停手线，输出结构化对比与推荐，不替用户做需授权的重大决定。、偏好反转/程序不变性/尺度兼容/选择与定价/权变加权、AHP一致性检验、CR/CI/RI、判断矩阵、逻辑传递性、阈值分档、标度粒度、层次总排序、影响图、信息弧/决策节点/价值节点/决策基三要素、前景理论、参照点依赖、损失厌恶、框架效应、确定性效应、反射效应、禀赋效应、编辑与评价两阶段、全局敏感性分析、Morris筛选、Sobol指数、一阶效应、总效应、交互效应、因子排序、因子固定、实物期权、real options、管理灵活性、延迟扩张放弃转换期权、ROV、不可逆投资、参考类预测、外部视角、inside view、规划谬误、乐观偏差、optimism bias、成本超支、uplift、Flyvbjerg、博弈论决策、game theory、占优策略、最佳回应、纳什均衡、混合策略、逆向归纳、子博弈精炼、不可信威胁、可信承诺、连锁店悖论、策略互动、效用函数 elicitation、标准赌局、standard gamble、确定等价、certainty equivalent、风险容忍常数、Arrow-Pratt、凹性风险规避、vNM公理、多属性效用、加性独立性、概率轮、权衡法、ELECTRE、PROMETHEE、outranking、非补偿性排序、concordance、discordance、净流、不可比、veto阈值、心理账户、mental accounting、交易效用、获得效用、银边原则、多收益分离、多损失合并、沉没成本剧院票、随机占优、一阶FSD、二阶SSD、偏序、CDF积分、凹效用风险厌恶、委托代理(PC/IC/激励权衡/第二最优) 情景规划、scenario planning、2×2不确定性轴、深度不确定性；双曲贴现（偏好逆转/β-δ/承诺装置）；多臂老虎机（UCB/汤普森采样/对数遗憾）、拍卖与机制设计（第二价格/收益等价/显示原理）、多agent分歧裁决、中断态、审批面run-wide、恢复重跑、幂等副作用、fail-closed
```

## meta/mi-memory

```
长期记忆治理（Memory Intelligence）。用户级MEMORY.md与模块记忆分层·容量/检索权衡·隐私不入·按来源删除级联·记忆评测五能力。13模块MI载体；LoP加工层次（深度决定持久·维持复述不进LTM）、生成效应、检索即改写（再巩固窗口·可及性≠保真）；矛盾解决位置（写入vs检索侧）·遗忘双机制（decay降权vs eviction真删）·前瞻记忆（事件/时间线索）·交互记忆TMS（who-knows-what元目录）·RIF检索诱发遗忘（Rp+/Rp−/control）·睡眠巩固（SO-spindle-ripple·TMR倒U）·错误记忆与来源监控（DRM·verbatim/gist·高置信≠真）·定向遗忘（accessibility≠availability·换线索验真删）·编码特异性（线索来自编码语境）·前摄/倒摄干扰·自我参照SRE·工作记忆（Baddeley四成分·中央执行=注意）·记忆宫殿（熟悉路线·两阶段）·蔡加尼克（优势不成立·写计划闭合）·TOT（语义到位语音断链）·间隔/遗忘曲线（24h丢50-70%）·记忆七宗罪·元记忆（FOK/JOL·测量反应性）·预测试效应（先猜后学·失败提取腾位·须正解对齐·只对被测材料有效）·图式重构（Bartlett·削平/同化/锐化）·启动效应与内隐记忆（无意回想也改行为·排外显污染）·CIE（撤回后仍依赖错误信息·因果缺口）·武器聚焦（唤醒窄化·中心-周边）·EFT（过去元素重组·鲜活≠准）·程序性记忆（know-how≠know-what·Fitts三阶）·冯雷斯托夫（独特性关系属性·鲜明≠重要）·潜隐记忆（来源监控错误·高确信·3-9%误归）·边界扩展（多记边界外·合理预测）·部分线索（反损召回·抑制/竞争）·感觉记忆/Sperling（报告量≠存储量）。扩散激活/扇形效应。·语义饱和（重复断联结）·巩固=写侧重组（merge/update/invalidate/abstract·与遗忘分开）·虚构症confabulation（无欺骗意图·触发×内容两轴）·认知地图（allocentric关系图·位置/网格细胞·结构内容分离）·CLT（内/外/相关·修正=内+外·图式自动化）·系列位置效应（首因/近因·U形·逆运算消近因铁证·中间双抑制）·互补学习系统CLS（海马快/新皮层慢·replay目标加权·灾难性遗忘）
```

## meta/pdi-forecasting

```
预测与概率判断（PDI）：估计事件/量级、配概率。含超预测五步法、费米拆解、Pre-Mortem；只出可结算判断。回测（purge+embargo/CPCV/PBO+DS）；事件预警（point-adjustment虚高F1）；X05/X50/X95/Cooke；预测组合（adaptation/improvement/mAFTER）；MCMC收敛（R-hat/ESS）；ES/VS·DM 检验；pinball分位评分（min=τ分位/coverage gap>5pp）；分位交叉（q90<q80·单调）；split conformal（qhat·set size是信号）；CUSUM变点（累积偏差·k/h双侧·ARL）；Prophet分解预测；GARCH波动率（聚集·α+β<1）；CausalImpact。ARIMA/Box-Jenkins（p/d/q·ACF/PACF·AICc）。MIDAS混频预测。Theta（SES+半斜率漂移）。EVT（GEV/GPD·尾部外推非有限覆盖）。Holt-Winters（level·trend·seasonal·季节m）。协整与VECM（Π=αβ′·Johansen定秩）。DeepAR（全局·自回归LSTM·采样）。GPR（核分解·函数/观测后验·边际似然）。粒子滤波SMC（bootstrap·重采样）。TFT（多视界分位）。卡尔曼KF（线性高斯·五方程）。临界慢化。STL季节分解（LoESS·robust）TBATS（傅里叶谐波·非整数周期）。灰色GM(1,1)（AGO·白化）。ARFIMA（分数差分d·|d|<0.5·ACF拖尾）；小波多分辨率（cA/cD·重构）；PatchTST分块时序Transformer（patch token·通道独立·自监督迁移）；N-BEATS/N-HiTS（双残差MLP·基函数展开·多速率插值）；Chronos（量化token+T5）；TimeMixer多尺度混合预测（PDM bottom-up趋势/FMM求和）；Informer概率稀疏注意力(ProbSparse·O(LlogL)·蒸馏·AAAI2021)TiDE密集编码（MLP编解码·协变量高速公路·线性残差）Crossformer跨维度依赖（DSW·TSA router·HED）；TCN（因果·膨胀卷积·感受野·残差块）；DCRNN时空图预测（双向随机游走·DCGRU·排程采样）
```

## meta/personal-ai-employees

```
个人 AI 员工体系（8 岗）总路由与五步执行协议。把用户目标自动分派给 8 个专职 AI 员工（战略顾问/供应链专家/职业发展顾问/销售顾问/学习教练/信息分析师/自动化工程师/知识管理专家），每岗统一走「任务分析→执行方案→输出结果→复盘优化→Skill沉淀」，并复用 personal-ai-os 与现有 wb-* / 专家技能，不新建重复能力。多员工协作加五段泳道契约、并发双上限、isolated与fork分用、子员工注入面收敛、群聊双发言模式。触发词：个人AI员工、AI员工体系、AI战略顾问、AI供应链、AI职业发展、AI销售顾问、AI学习教练、AI信息分析、AI自动化工程师、AI知识管理、哪岗来做、分派任务、员工路由、agency、个人AI公司、我的AI团队。多 agent 组织时岗位卡格式校验、层级封顶两层、工具权限显式收窄、预算四件套、记忆私有/共享域、guardrail 三处放置、SOP 编译为产物契约。finalizer、终结器、两阶段删除、deletionTimestamp、finalizers 清空、删除钩子、owner reference 清理、卡住的 finalizer、强制删除 unsafe-delete、孤儿资源清理。Actor模型、actor、消息传递、mailbox、无共享状态、位置透明、有状态worker。工作流确定性、非确定性错误、replay重放、Event History、Command比对、版本化patch、Worker Versioning、SideEffect、计时器顺序；竞争消费者 competing consumers（N worker 挂同一队列·每消息只一个消费者·吞吐×N+吸收尖峰·前提消息独立或分区/幂等/受最慢下游约束·严格全局顺序是错误优化·receive-and-delete at-most-once vs peek-lock at-least-once·session 保组内序·按队列年龄扩缩并 cap 实例）
```

## meta/personal-ai-os

```
Personal AI OS（个人 AI 操作系统）总控规则与模块路由。定义九大模块（Computer Agent / AI Learning / PC Maintenance / AI Radar / Personal Knowledge / Skill Management / MCP Management / Agent Harness / Evaluation）与全套自主执行纪律：统一任务生命周期、执行前置检查 Preflight、三级权限 L0/L1/L2、执行预算（工具调用/重试/并行度上限）、停止条件、重试、幂等与防重复、并发控制、结果验证、证据优先、异常恢复与回滚、任务后清理（临时/缓存/垃圾）、资源边界、敏感数据、审计与持续进化。**凡涉及操作电脑与普通软件、安装/更新/删除 Skill 或 MCP、GitHub 项目选型、电脑维护与清理、任务自主执行与收尾的动作，一律先加载本技能并服从其规则。** 当用户提出「电脑助手 / 帮我操作电脑 / 打开软件 / 输入内容 / 截图 / 桌面自动化 / Personal AI OS / 个人 AI 环境 / 电脑维护 / 系统体检 / 磁盘空间 / 清理缓存 / 清理垃圾 / AI 学习 / AI 信息雷达 / AI 简报 / 知识管理 / 资料整理 / 装技能 / 装 MCP / 这个技能值不值得装 / 帮我评估这个项目 / 帮我清理电脑 / 帮我操作微信或 Office」这类需求时应用。触发词：Personal AI OS、个人AI操作系统、电脑助手、桌面自动化、帮我操作电脑、打开应用、截图、系统体检、磁盘清理、缓存清理、垃圾清理、开机启动项、AI学习、AI信息雷达、每日AI简报、知识管理、第二大脑、装技能、装MCP、Skill管理、MCP管理、评估新能力、执行前置检查、三级权限、执行预算、工具调用上限、最多调用几次、少调工具、最短路径、并行执行、缓存复用、已获取不重复查、自动停止、停止条件、幂等、回滚、防重复执行、资源边界、任务收尾、审计、personal ai os、desktop assistant、ai radar、个人向准入、四滤、企业级滤除、多Agent炫技、开发者专用、趣味化、复杂度净下降、能力复用四档、专用大于通用、方案设计、学习路线、AI配置、Skill架构审查、架构审查、系统优化、主动发现、举一反三、WB增强。
```

## meta/ri-retrospective

```
经验复盘与持续改进（Reflection Intelligence）。完成/失败后沉淀经验·比较预期与实际·根因分析·总结规则调用。Kolb循环CE/RO/AC/AE。可提议改Skills/提示词/规则/工作流·未授权不改系统核心·跨事故聚合。关闭≠修复（implemented→verified）·欣赏式探询（4D·先查成功核心）·复盘会门（准入·角色三分离·时间盒）·FRAM（成功失败同源·涌现·耦合放大阻尼）·AAR薄门（四问四步·follow-up才改进）·单双三环（动作/假设/机制）·NAT/HRO·偏差正常化（异常→常态）·FTA/ETA（演绎vs归纳）·FMEA/FMECA（RPN伪精度）·HFACS（四层）·bowtie（屏障门）·变更分析IS/IS-NOT·HAZOP（引导词×参数=偏差）·鱼骨图（5M1E/6M·定性须数据验）·premortem（倒推死因·死因配指标）·瑞士奶酪SCM（孔洞对齐·主动vs潜在）·LOPA（IPL五属性·f=f₀×∏PFD·共因）·5Whys（倒读验证）·SA（Endsley三层）·GSN（goal/strategy/soln）·CDM（回溯访谈·决策表）·CIT（问事件不问习惯）·PIR（结项数月·效益兑现·无baseline不评）·sensemaking（合理≠准确）·STPA（STAMP·控制动作五问）·群体思维（沉默=赞成）·海因里希（多米诺M/P/H/D/A）·24Model（2层×4阶段·三层责任）·多agent失败14模式·成败都查·归因非定论·Turner孵化（六阶段·孵化期不对称/盲点/忽视预警/监管漏洞·预警失败三机制·无量表KPT/SSC（Try回看·Problem成本·一start/stop+回看）·因果回路CLD（R/B环负链接奇偶·延迟）·决策日志（过程vs结果·事前写理由·延迟回填）·Bowtie领结图（FTA+ETA一图·顶事件=失控临界点·屏障owner+状态·无共因）·自利偏差（成功内归失败外归·双标）·8D（D0准入/发生+逃逸双根因/遏制D3）·力场分析FFA（驱动vs制约·解冻-移动-再冻结·减阻力优于助力·强度×杠杆）·SRK/GEMS（三层×slip/lapse/mistake·错层失误·人因≠不认真）·幸存者偏差（只看幸存样本·沉默证据·Wald战机·样本缺口≠归因歪≠事后改）
```

## meta/ti-critical-reasoning

```
因果推理与批判性思考（Thinking Intelligence）：区分相关与因果、评估真实贡献、反事实推演、识别 LLM 关联误判因果时调用。基于 Pearl 因果阶梯/do-calculus/SCM/DAG/后门前门调整。；图尔敏论证图式（六要素/隐含 warrant/证成与反驳）；认知接种与预驳斥；因果发现（CPDAG 等价类/PC·GES/LiNGAM 非高斯定向）；面板准实验（DiD 平行趋势只能事前诊断/SCM·SDID 加权反事实）；IV 与 LATE（识别 complier/排除限制不可检验/多工具失效）；RDD（阈值局部效应/带宽与 CCT 偏差修正）；目标试验仿真 TTE（七组件协议先写/设计缺陷比统计更致命/永生时间偏倚 time-zero 对齐/clone-censor-weight+IPCW）；E-value 未测混杂阈值；G 方法（g-computation 前向模拟/与 IPTW-MSM 对称差异/g-null 悖论/双重稳健）；TWFE 偏误与稳健 DiD（异质效应负权重/CS·SA·stacked）；中介分析（estimand 先行 CDE/NDE/IDE）；倾向得分（estimand 先行/PS 非结局模型）；阴性对照 NCO/NCE 偏倚探针；贝叶斯因子 BF₁₀/BF₀₁（似然比更新赔率/可量化支持零假设/Jeffreys 与 Kass-Raftery 标度/BIC≈-2lnBF）；孟德尔随机化 MR（遗传工具变量/三假设F>10·G⊥U·α=0/水平多效/IVW·MR-Egger·Weighted median/群体平均边界）；证伪主义（证伪逻辑不对称/单个反例即证伪/证据只corroboration/冒险预测/Duhem-Quine整体论失败只判一组至少一处错/Neptune成功Vulcan失败/仅逃避证伪才ad hoc/Popper晚期收缩争议）；最小描述长度MDL（min{L(H)+L(D|H)}两部编码/NML/简约不等于真）；锚定效应（首个数字牵引判断/不充分调整·选择性可及性·尺度扭曲三机制/专家不免疫/判断锚定可重复而估值锚定有争议/考虑相反面去偏）；双加工CRT（System1/2·三题双答案·抵制首个答案）；可得性启发（易想起≠易发生·K字母69.1%/Schwarz提取难易元认知/死因扭曲/可得性层叠/生态理性反论述）。
```

## research/agent-reach

```
MUST USE when user wants to 调研/research/搜索/search/查/找/look up anything on the internet — e.g. 全网调研 X / 帮我调研一下 X / 查一下 X / 搜搜 X / 看看大家怎么评价 X / X 上有什么讨论 / research this topic。
Also MUST USE for content ON a specific platform: 小红书/xiaohongshu/xhs, Twitter/推特/X, B站/bilibili, Reddit, Facebook, Instagram, V2EX, LinkedIn/领英/招聘/求职/jobs, YouTube, GitHub code search, 小宇宙播客, 雪球/股票行情, RSS feeds. 【边界】普通 URL 无平台特征 → `web-scrape`；需打开页面/点选/登录态 → `browser-automation`。 NOT for 内容加工/写操作/已有专门 skill 的平台（走 web-scrape 或 browser-automation）。
```

## research/bailian-mcp

```
阿里云百炼（Bailian / DashScope）托管 MCP 的直连调用与额度排障。当需要「联网搜索增强版 / 网页解析 / 代码解释器 / 图像生成 / 语音合成」这类百炼侧 MCP 工具， 或内置搜索不可用（DeepSeek 搜索报 402 Insufficient Balance、需要换联网通道）、要批量打满 MCP 次数额度、要把 MCP 服务接进本地 agent 配置时使用。 触发词：百炼MCP、bailian、dashscope、bl CLI、联网搜索增强版、网页解析、WebFetch MCP、EnhancedSearch、VerticalSearch、代码解释器MCP、Harness权益、 套餐附赠MCP、token plan MCP、sk-sp 401、InvalidApiKey、MCP额度、搜索次数用尽、批量抓正文、把网页解析成markdown、bl auth login、bl mcp call、bl config agent、 内置搜索没钱了、搜索换通道、11200044、11200051、MCP_SESSION_NOT_FOUND。 不适用：本地自建 MCP 服务器的写法与测试（走 `mcp-builder`）；需要登录态/点击的网页（走 `browser-automation`）；平台内容（小红书/推特/B站/Reddit 等）走 `agent-reach`。
```

## system/browser-automation

```
浏览器与网页自动化统一入口（合并原 stealth-browser、smooth-browser 与 wb-browser-reuse 三个同类技能，并保留各自强项）。当需要打开网页、填表、抓取网页数据、测试站点、登录后持久复用会话、绕过反爬/Cloudflare/验证码、跑静默无头自动化、或让 Agent 复用你已登录的真实浏览器（不打断你、爆炸半径收敛到一个借出的标签）时使用。含五条路径：内置 agent-browser（常规默认）→ 持久登录 profile → 本地反检测脚本（CF / 验证码 / 代理 / 会话保存）→ 复用真实登录态的本地浏览器桥接 bsk（借不抢 + 类型化人助）→ 云端自然语言浏览器代理（smooth.sh，需已安装且有余量）。触发词：打开网站、抓取网页、填表、登录、爬取、自动化网页、绕过 Cloudflare、验证码、无头浏览器、browser automation、scrape、fill the form、log into、复用登录态、借浏览器、borrow tab、标签页借用、标签页归还、tab borrow、tab return、human-in-the-loop、request-help、bsk、Agent Window、本地浏览器桥接、不打断用户、验证码交还、复用真实浏览器、已登录浏览器自动化、BrowserSkill。
```

## system/bsk-drive-logged-in-browser

```
用 bsk（BrowserSkill）驱动用户「已登录」的 Chromium 浏览器完成实操任务——发邮件、填表、点流程、读页面、抓数据。凡用户说「打开我的浏览器…」「用我登录的 XX 发/做/提交…」「帮我操作网页」「固定标签那个页面…」时使用。核心覆盖 WorkBuddy 环境下的实战坑：daemon 被回收、Agent Window 被关、PATH 缺 coreutils、弹窗确认、用户窗口标签的坐标层；bsk 官方完整语义（session 流程、borrow 规则、request-help 恢复表、截图/Canvas、files）在分册 `references/bsk-official-semantics.md`（原 browser-skill 技能，2026-12-02 并入，不再单独注册）。触发词：bsk、BrowserSkill、驱动浏览器、操作已登录浏览器、固定标签、发邮件、163邮箱、填表提交、Agent Window、借用标签、borrow、borrow_outcome_unknown、daemon 被回收、52800、send email、request-help、人工介入、screenshot、full-page、large observations、cursor 续读。（统一入口=browser-automation；本技能为 bsk 驱动底层实现位兼官方语义唯一载体。）
```

## system/git-repo-recovery

```
本地 .git 损坏时的取证与恢复。当出现 `fatal: not a git repository`（明明 .git 目录还在）、`git fsck` 刷屏 `failed to load pack entry` / `unable to read`、`.git/refs` 或 `packed-refs` 消失、`objects/pack/*.pack` 不见只剩 .idx、git 命令全部报 unknown revision / ambiguous argument、仓库突然"不被识别"时使用。流程：只读取证（reflog 是最重要的幸存线索）→ 分清「refs 丢失可原地重建」还是「pack 损毁只能从远端重取」→ 保留工作树、只换 .git → 三查验收（fsck_rc=0 + HEAD==远端 sha + status 干净）。也适用于：**把敏感/私人文件从 git 历史里彻底清除**（`git filter-repo` 抹路径 + `--force-with-lease` 推送 + 发现「force push 后 GitHub 仍保留不可达对象，旧 SHA 照样匿名可读」这条反直觉事实）、全历史密钥审计（判定到底哪些算敏感）、多副本（live + 镜像）一致性核对、恢复后 status 一堆 M 的真假甄别（stat 假脏 vs 真改动）、autocrlf 造成的 CRLF 漂移排查。触发词：.git 损坏、仓库坏了、not a git repository、failed to load pack entry、pack 丢失、refs 丢失、git 仓库打不开、fsck 报错、reflog 取证、从远端恢复仓库、git 仓库修复、corrupt git repo、recover git repository、objects 损坏、**历史重写、抹除历史、隐私问题、force push、force-with-lease、filter-repo、删掉历史里的文件、旧提交还能读到、仓库重命名、删库重建、密钥审计、敏感内容扫描**。不适用：GitHub 连不上 / push 超时（走 github-ssh-over-443）、只是合并冲突或撤销提交（走 git 常规操作）。
```

## system/github-ssh-over-443

```
GitHub 连不上 / git push 超时 / GitHub 打不开时用 SSH over 443 绕过。当出现以下情况时应用：`git push` 报 `Failed to connect to github.com:443`、clone/fetch 卡住无响应、github.com 网页打不开、为推代码反复启动 VPN、需要给 GitHub 配置免翻墙访问、**读仓库里的文件/列目录/看最近提交**（raw.githubusercontent.com 同样被墙，应改走 api.github.com）。核心判断：HTTPS(443) 被 TLS SNI 检测阻断，而 SSH 协议不带 SNI 所以放行——改 remote 为 SSH 即可直连，多数情况根本不需要 VPN；取文件内容则走 api.github.com（实测直连 200）。也适用于判断"到底是网络被封还是认证没配好"。**先分清"网络不通"还是"本地 .git 损毁"**：git 命令报 `not a git repository`（.git 目录明明还在）、`failed to load pack entry`、refs/pack 消失，那是本地仓库损坏，网络层解决不了 —— 走 `git-repo-recovery` 取证后从远端重取。
```

## system/mcp-builder

```
Guide for creating high-quality MCP (Model Context Protocol) servers that enable LLMs to interact with external services through well-designed tools. Use when building MCP servers to integrate external APIs or services, whether in Python (FastMCP) or Node/TypeScript (MCP SDK).、工具过载、上下文爆、按需加载、渐进式发现、search_tools、catalog/inspect/execute、阈值切换、服务器按需连、代码模式、组合调用、沙箱执行、逐次授权、跨 server 不可信、MCP 调试、Inspector、stdio 日志、协议协商、server/discover、_meta 字段、-32022、-32602、-32021、启动路径、工具契约文本表面、别名推回、did you mean、错误即纠错清单、读后写账本、头尾落盘、四模型回归
```

## system/si-safety-governance

```
全局安全治理（Security Intelligence）。在对外/写/删/权限/部署/工具调用/输出动作前后调用，覆盖全链路。扫描提示注入、数据外泄、权限边界、工具中毒、危险代码、供应链、过度代理、记忆中毒等风险，给出风险评分与"可否安装/执行"门禁。补齐 skills-security-check。XSS 跨站脚本（三类型·上下文输出编码·CSP backup·框架默认边界）；SQL注入/CWE-89（参数化·结构allow-list·禁手工转义·最小权限·ORM JPQL/HQL）；HTTP Host头攻击（密码重置投毒·X-Forwarded-Host覆盖·白名单）；SameSite 与 Cookie 安全前缀（Strict 全跨站不发/Lax 顶级导航GET发挡多数CSRF/None 全发须配Secure否则被拒·__Secure-=HTTPS·__Host-=再禁Domain且Path=/·HttpOnly挡JS读·Partitioned须Secure·Domain省略=host-only；Web缓存欺骗/WCD（缓存静态规则vs源站动态路由·扩展名/目录/文件名三类解析差异·no-store与Cache Deception Armor））；postMessage双向origin锁（发送targetOrigin精确匹配非*·接收event.origin全等+source+消息形状·isTrusted非授权·trusted relay绕过）；DOM Clobbering（HTML-only命名属性遮蔽·id/name抢在内置API前解析·redirectTo/script.src覆写·DOMPurify SANITIZE_NAMED_PROPS·Sanitizer API默认不防·Object.freeze浅层）；HTTP参数污染HPP（CWE-235·同名参数多值解析分歧·多栈取值分歧·校验读A业务读B·WAF绕过与权限绕过·接入层统一解析规则）XSSI跨站脚本包含（script标签同源豁免·JSON劫持五载体·nosniff+不可执行前缀）LDAP注入/CWE-90（filter转义*()\NUL与DN转义两套相反规则·参数化{0}·绑定认证不防filter注入·盲注布尔外带）文件上传/CWE-434（存可执行位/签名重解析/webroot外/随机名禁执行）TOCTOU/CWE-367
```

## system/si-safety

```
全局安全治理（Safety/Security Intelligence）。当任务涉及个人文件安全（删除/清理/扫描高危目录）、技能入库合规门禁、git 强推与 push 红线、私密信息不入公开仓、AI-native 威胁建模（STRIDE/ATLAS/OWASP）、模型权重与 pickle 供应链安全、本地文件去重与 Windows 迁移到 D 盘 junction、跨 AI 工具（WorkBuddy/Qoder/豆包）同守安全规则时使用。是 13 模块中 SI 的载体。触发词：项目配置白名单、agent-browser.json、initScripts 忽略、$schema、--config 信任通道、caCert 作用域、NSS 数据库、CDP attach 不支持证书、provider 远端信任、SSL_CERT_FILE、Chrome 版本告警、CVE warning 不阻塞、auth login 来源校验、字段替换不提交。XS-Leaks 跨站泄漏（1-bit oracle/Error Events/Frame Counting/Cache Probing/XS-Search 逐字符爆破/Fetch Metadata+COOP+CORP+COEP+SameSite+缓存token防御）。
```

## system/skills-security-check

```
腾讯云鼎实验室出品，Skill安全审查工具。对用户指定的skill.md文件及其配套的文档、程序、脚本等进行全面安全审计，确保引用安全、秘密引用解析三覆盖、$var: 头部引用字面外泄、variables:read:<path> scope、日志不回显解密值、名称解析宽容度按读写分面、不进轮换不可 pin、tool-free turn 激活、失败保持非激活、个人账户存储隔离、会话级单选、故障转移不拿他人个人账户兜底、OAuth 验证钩子时机枚举、validateOAuthCredential、terminally fenced、计划后执行前重验、TOCTOU 面、隐式选择精确匹配、prefix alone never selects a harness、明文 HTTP 端点硬拒、legacy alias 归一、roleMapping 三模式、applyResolvedRoles 独立事务、claim-match 只评不写、跨会话组合攻击、Instruction Propagation、Data Boundary Violation、Evidence Poisoning、SkillRelayBench、SkillRelayGuard、工件来源上下文恢复、执行前 advisory、恶意产能按发布者聚合熔断、判定器与判定对象同面受审、扫描判级三原则、门控资格与分诊资格两档、滥用门 denylist、未来公共 provider 默认受检、PLATFORM_CONTROLLED_PROVIDERS、email_verified 证明范围、domain 级 invalid 拒绝 mailbox 级允许、mailbox 存在性 oracle、拒绝响应防泄漏、缓存按信号稳定性、资格退场按操作分面创建编辑关删除保留、门禁服务端路由强制 UI 锁不是门禁、删除级联语义显式、空 tier 删除旗标迁移第一剩余 tier、社区版误伤验证、维护态放行按副作用判、GET 也会写 token、路由分类枚举测试未分类即构建失败、读仍写什么台账、信任源自举未检查、sandbox 缺省沿用、job 身份为默认、viewer 显式 opt-in、publisher 模式读取他人角色、on_behalf_of、Home 与 Workspace 双侧校验、BindingLostError、无法执行≠无意见、Git Bash 缺失放行
```

## writing/academic-deai-polish

```
Audits and rewrites Chinese academic writing (graduation theses, opening reports, literature reviews, and research papers in .txt, .md, .docx, or .tex) to eliminate LLM style fingerprints and lower AIGC detection ratios (CNKI/知网, 维普, 万方) while strictly preserving data, numbers, citations, and academic rigor. Supports paragraph-level hotspot auditing, skeleton-first rewriting for red-flagged passages, grounded codebase/experiment fact injection, and automated before/after fidelity verification. Use when the user asks to reduce AI flavor ("降AI味", "去AI感"), lower AIGC rates ("降AIGC率", "标红段落改写"), audit a thesis draft for AI patterns, or polish machine-sounding academic Chinese.
```

## writing/academic-humanizer-zh

```
Detect, score, diagnose, and rewrite AI-like Chinese academic writing across broad paper types, including theses, journal papers, course papers, research reports, literature reviews, social science papers, humanities analysis, engineering papers, medical/education/management papers, abstracts, introductions, methods, results, discussion, conclusions, and defense materials. Scores per-paragraph AI-risk rate (0-100) with the concrete patterns that triggered it, then lowers it and reports a before/after document AI-rate comparison. Use when asked to 检测AI率/AI风险率, judge AI traces, lower AIGC feel, humanize Chinese academic text, remove template writing, revise over-polished paragraphs, or make claims more natural while preserving facts, data, citations, terminology, and argument logic.
```

## writing/aigc-reduce

```
降低学术论文的 AIGC 查重率和 AI 味，中英文双轨。适用于 Claude Code 和 Codex。 中文轨基于知网、万方、PaperPass、PaperPure 等检测器原理，使用扫描定位、 确定性替换、句子级重构和 Anti-AI 审计，在保持学术语体、事实、数据、 引用和专业术语一致的前提下减少模板化 AI 痕迹。Use when 用户要求降 AI 味、 降低 AIGC 率、去 AI 检测、降低 AI 查重误判、让论文更像人写的，或提到 “去 AI 味”“降重”“AIGC 查重”。English track: lower the AI-detection score of an English academic paper on Turnitin, GPTZero, Pangram or Copyleaks, with a register floor, a fact gate and protected spans. Use when the user asks to lower an AI score, reduce AI detection, pass Turnitin, humanize an academic paper or fix an AI false positive, or mentions AI detector, GPTZero, Pangram, Copyleaks or AIGC detection in English.
```

## writing/caigou-procurement

```
3C数码配件采购实战全流程助手（图拉斯/蓝禾类品牌场景，含自生成采购体系v0.1）。当用户提到以下任一方面时使用：采购流程SOP、询价/RFQ/比价/议价/报价明细；供应商开发、真假工厂鉴别、验厂、备选与双源、供应商考核与台账；谈判话术、心理战、ZOPA/BATNA、涨价应对、账期折现、高情商拒绝；合同条款、交期跟催、断供BCP、IQC/AQL/8D验收、模具、返点；降本、VA/VE、卡拉杰克、TCO、应该成本、降本管道；库存、安全库存/EOQ、ABC-XYZ；廉洁红线与自保；采购面试、入职90天、试用期留痕、向上汇报、结构化表达；采购体系从0到1（体系生成器）、5R；图拉斯/TORRAS/蓝禾专章、充电宝/壳膜产业带与质量红线；采购工具库、SRM与ERP分工、供应商资质预警、企业背调与司法风险、交叉验证可追溯、BI看板、零代码自建、不用等IT排期；国企民企外企三套规矩、任期决定能做什么、ERP退换货与退货重发、质量争议判定依据与色差测法、把绕行成本算出来、事实进纪要意见不进；利润杠杆效应与等效销售额换算、RFP与RFQ分流、PO回签生效、采购第一性原理灵魂三问；特采发起权与返工成本归属、考核记分牌与跨部门交换、面试经历可复制性自证与管理语言同构；采购合同与凭证保存期限30年10年5年三条线、未了事项不得销毁、意向订单不算合同、交期缩短的√L项与线性项分开算、价格基线与三档复盘节奏、金额阈值与采购方式四问叠加；考证三道闸门（岗位公告裁判/谁出钱/三问自检）、零经验自我介绍四句翻译法、面试追问链两层准备；ERP主数据是合规底线与变更走流程、GR/IR差异清单当仲裁物、账期的履约约束价值与三个确定性、入职前反向尽调识别催逼岗、非标成本三个失真源与有限定制笼子、高情商拒绝生成语法接挂证、供应商资源面试题的边界与不可平移三变量、来料不良认领选人责任的三层答法、采购员跟单员助理三岗三套评分标准。主文件=大目录与路由，细则在 references/ 各分册，按目录表按需加载。单文件自包含纪律已由用户 2026-12-02 改为分册制（原文零删减）。
```

## writing/cangjie-skill

```
Distill a book, long-video transcript, podcast, course, or interview into a coherent set of executable skills. Use when the user asks to 拆书 / 蒸馏一本书 / 把 XX 书做成 skill / 把这个视频/播客/课程蒸馏成 skill / turn a book or video into skills — i.e. wants the frameworks, principles, and methodologies in long-form content extracted into atomic, reusable Claude skills that an agent can invoke in real-world situations. NOT for simple summarization, book reviews, or role-playing as the author (that is nuwa-skill's job).
```

## writing/wb-doc-writing

```
技术文档写作与评审（写给人看的文档：设计文档 / RFC / 提案 / 迁移方案 / ADR 决策记录 / 决策日志 / 评审报告）。当用户要求"写设计文档""写方案/RFC""写 ADR""记录一下为什么这么决定""评审这份文档""帮我改/润色这段技术文字""这份文档交付前过一遍""找找文档里的问题"时应用。核心方法论：编辑即诊断（每次编辑必须点名它修的具名缺陷，最小编辑胜出；无缺陷就改写自然或已批准的语言，本身就是缺陷）；缺口标记法（事实无来源写 [source wanted]、主张缺失写 [input wanted]、未完成段写 [DRAFT - input wanted]，删除留洞优于编造）；控制三问（改写后问"哪句还像语言模型 / 增删了事实吗 / 是否以新修辞形式重建了被删模式"，增和删都算错）；不受理清单（禁用构造清单本身不证明任何东西，同一段落多个迹象同时出现才标记）；Why & What 决策框（替代方案必须带最强论点，否则是稻草人）；设计文档完备性五缺陷；ADR 的 Negative 强制非空 + 接受后不可编辑 + append-only 决策日志；评审报告的判决先行与命名空情况；交付前去名测试与冷读整读。触发词：设计文档、RFC、提案、ADR、决策记录、决策日志、superseded、评审文档、文档评审、改文档、润色、技术写作、语言模型味、AI 味、去名测试、source wanted、input wanted、稻草人、Why & What、Negative 不得为空。不适用：做事前的规约与验收标准（走 wb-spec-driven）；交互式教学课程（走 wb-teaching）；生成物的正确性验证（走 wb-artifact-verification）。、复制断言要重新取证、假移植比遗漏更糟、镜像结构可以镜像结论不行、逐字搬移、保住块形态、表格折成散文是编辑、真重复要上报
```
