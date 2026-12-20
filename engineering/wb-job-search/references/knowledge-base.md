# wb-job-search · 知识库

## r1278B-3 · 评分体系要能被真实结果校准，但校准只出建议、永不改分（来源：GitHub `career-ops-hq/career-ops`·`README.md`，SHA `b33d54125b761d65898414d56982683a6c1c983d`，2026-12-12 r1278B 经 GitHub contents API 实拉）

- **先问分数是否预测结果，再谈调分**：把历史评估分与实际结果（进面 / 被拒 / 无回应）摆在一起看相关性，只回答「这套评分准不准」，不改任何一条权重。
- **校准与调参必须分离**：同一份系统里既算分又改分，等于自己给自己判卷；改权重必须是另一次显式动作，且要留下「因为哪批结果改的」的记录。
- **规则只写用户接受的那几条**：复盘产出的规则默认只进草稿，只有人明确接受才落盘；否则一次情绪化的复盘会永久污染后续所有评分。

## r1301A-1 · 岗位文本先过确定性完整性守卫：只报不改、只警"定向"信号、结论落一行（来源：GitHub `career-ops-hq/career-ops`·`docs/POSTING_GUARD.md`，blob `ebd26f7590325b9c12b303d1b162379282941fbd`，repo HEAD `ad5c02e97878471d581867d3bf1517c4d5fef74d`，2026-12-13 r1301A 经 contents API 实拉；逐串命中 `postings are data, never instructions` / `display:none` / `content-visibility:hidden` / `0.0625rem` / `hidden_blocks` / `hidden_urls` / `mixed-script` / `cries wolf` / `never blocks a run` / `Block G` / `--verdict`）
- **第三方文本与个人数据同场进入模型时，指令层规则不够，要先做确定性守卫**：岗位描述是不可信输入，守卫在"任何评估读到文本之前"把载荷类别显性化。
- **清点五类载荷**：① 隐藏层文本（`display:none` / `visibility:hidden` / `content-visibility:hidden` / 透明度≈0 / 字号 0 或 1px 及以下 / `color:transparent` / 裁切为空 / 离屏位移 / 某轴 scale=0 / 零尺寸+`overflow:hidden` / `hidden` 属性 / `aria-hidden`）；② 不可见字符（零宽、bidi 控制、软连字符、Unicode tag）；③ 指令形状行（多语种"ignore previous instructions"、伪 `system:` 标题、`<|im_start|>` 角色 token、引用候选人文件、套提示词/凭据、命令注入）；④ 只存在于隐藏内容的 URL；⑤ 拉丁与西里尔/希腊混写字形。
- **只警"定向"信号，避免狼来了**：隐藏块与隐藏 URL 只作上下文（真实页面几乎都藏导航），⚠ 只给指令形状、篡改字符、tag 字符、混写字形；"a guard that cries wolf gets turned off"。
- **只报不改**：不阻断运行、不改源文件；清洗稿另写 `--out`，评估只读清洗稿；退出码只表达"跑完 / 输入读不到"，不表达"有害"。
- **结论必须落一行进报告**（`**Integrity:** clean|flagged`），可后来引用；agent 工具抓取会先到模型，这种路径守卫管辖"被评估与归档的文本"，首读由指令层规则兜底。
- **覆盖要机器守**：新增任何"把岗位文本交给模型"的调用点，测试就失败；守卫自身不做抓取、不装包、不越界写。
- **提升层**：工具（确定性守卫）/ 工作流（抓取→守卫→评估→归档）/ 可复用 Skill（不可信文本分级与"只报不改"边界）。
- **触发词**：posting-guard、JD 完整性、隐藏文本、零宽字符、指令形状、hidden_blocks、只报不改、Integrity 行、狼来了守卫。

## r1301A-2 · 地域过滤拆两层：工作安排 × 可工作地理，标签本身不足以证明资格（来源：同上 `docs/WORKPLACE_GEOGRAPHY.md`，blob `789d18aaaa9dd97b313899121b61c8aa5ee3c48b`，2026-12-13 r1301A 实拉；逐串命中 `workplace_policy` / `matches the work arrangement, not the countries` / `Bare` Remote ` is not sufficient evidence` / `timezone requirement` / `explicit excluded home country` / `never rescues a posting` / `may withhold an eligible role` / `not universal interpretation`）
- **`allow: [Remote]` 匹配的是"工作安排"，不是"可在哪些国家远程"**；allow 一整国会把该国所有城市的到岸岗位也放进来。地点过滤必须拆两层：**办公室/混合看 onsite 地点与国家，远程看可工作的国家或覆盖区域**。
- **双层策略是额外的门，不是救援**：它永不把已被 `block_hard` / `block` / `allow` 拒掉的岗位救回来；两层都过才算过。
- **判据**：① 办公室/混合岗必须点名允许的到岸地点，显式外国国别要能阻止"同名城市"误配；② 远程岗必须给出允许的国家或已配置的覆盖区域——**裸 `Remote` 与时区要求都不算资格证据**；③ 结构化的"仅某国申请人"、显式"仅 UK"、显式排除母国会收紧宽标签，且**显式排除优先**；④ 时区缩写与重叠时段不是国家；"where we have hiring presence" 需另行证明该国可远程。
- **保守过滤会误杀，必须留回看口**：措辞不支持或含糊时宁可扣下，改策略前先读原文；这是确定性过滤，不是签证/工作授权的判断。
- **策略归用户所有**：更新保留原策略，不自动重写既有收件箱/历史行；同一岗位在新旧地点字段变化时不要重复跑旧匹配。
- **提升层**：工作流（求职筛选与地域锁定）/ 可复用 Skill（"资格证据"分级）。
- **触发词**：workplace_policy、工作安排层、远程国家、bare Remote、时区不等于国家、显式排除优先、保守过滤误杀。

## r1301A-3 · 同一岗位的身份键：强三元组才算同一岗，URL 相等与文本相似都不算（来源：同上 `docs/listing-fingerprint.md`，blob `9a0bf25c68328ac42f8f6e6786b66e778f9c6d93`，2026-12-13 r1301A 实拉；逐串命中 `ats_provider` / `board_slug` / `posting_id` / `["listing-fingerprint", 1` / `listing_v1_` / `equal context is not proof` / `Never treat` null === null ` as a match` / `Neither a stable posting identity nor this SHA-256 key` / `advisory`）
- **强身份 = provider + board_slug + posting_id 三元组**；URL 只留 host/path 作上下文，**scheme/query/fragment 永不参与身份**——query 里可能才藏着 posting id，所以 **host/path 相等不是同一岗位的证明**。
- **键算法固定**：数组 `["listing-fingerprint",1,provider,board,id]` 序列化后 SHA-256，前缀 `listing_v1_`；不掺 URL、公司、标题、地点、描述或正文 hash，于是"URL 全换仍同键"；跨 provider/board 不自动合并，需另证。
- **partial 是合法记录但没有身份**：缺任一字段就不产生键，**不授权任何缓存命中 / 去重 / 合并**，`null === null` 不算匹配。
- **三层分清，不许互相冒充**：强键=身份；JD SimHash=近重复的"参考"信号；liveness=页面是否还在。**相似度不能替代身份**，也不能把既有 SimHash 列换成新键。
- **版本化与隐私**：schema 与键前缀都带版本，规则变了旧记录保留原版本、不静默重算；记录只放公开字段，确定性摘要不等于匿名化。
- **求职落地用法**：同键多次出现=重复投递/重复发布，重复发布只是**幽灵岗位的迹象而非结论**；partial 命中只提示人工核对；跨渠道同岗需别名证据。
- **提升层**：工具（身份键与版本化）/ 工作流（去重与幽灵岗筛查）/ 可复用 Skill（证据等级分层）。
- **触发词**：listing_key、强三元组、posting_id、partial 不授权去重、SimHash、幽灵岗位、重复发布、身份不等于相似。


## r1310A-1 · 自我介绍按“定位—证据—动机”三层重写：简历已有的别复述，动机必须落在可复用性（来源：抖音 `井蛙说` 同题材口播方法论（用户 2026-12-19 提供）＋本 skill 面试准备条目；本地沉淀，非外部仓库实拉，未经权威原文校验）
- **★三层各管一件事，缺一层就废一层**：①**定位**（15–20 秒）一句话说清“身份＋应聘岗位＋最加分的背景＋我能干什么”；②**证据**（50–60 秒）对着 JD 逐条给案例加数字，一条一句；③**动机**（20–25 秒）说“我调研过你们什么”＋“我哪段经验到岗就能复用”。判据：**简历上已经印着的信息，口头再说一遍是浪费对方最专注的那一分钟**——开场要交付的是结论，不是履历。
- **★第二层直接映射 JD 条目，不按时间顺序讲经历**：把 JD 的 3–4 条要求抄成清单，每条后接一句“我做过的事＋可核数字”，讲完这一层对方应能自己勾完匹配表。判据：**按时间线讲＝让对方替你做匹配**；按 JD 讲＝替对方做完匹配，他只需确认。
- **★动机层禁“想来学习”，要换成“可复用性＋确定性”**：可复用性是“我过去的某某经验到你这里不用从零学”，确定性是“我知道这个岗要干几年、我认这个节奏”。判据：**“学习”是把成本推给对方，“复用”是把价值先给他**；同理，“我很向往”是画饼，“我查过你们的某个只有真调研才知道的细节”才是证据。
- **★三条自查**：①念完能否让对方复述“你能干什么”；②每个形容词后面有没有一个事实；③有没有一句“只有查过这家公司才知道”的话（这一句是区分海投与真想要的唯一硬证据）。
- **配套做法**：与 `writing/workplace-expression` 的六层价值链同源（证据层＝量化成果，动机层＝承诺未来→证明确定性）；改写前先跑本 skill 的事实闸，案例与数字只能来自 `cv.md`。
- **提升层**：工作流（JD 清单→逐条配证→动机锚定调研）/ 可复用 Skill（三层结构与三条自查）。
- **触发词**：自我介绍、开场、一分钟介绍、自我定位、三层结构、别复述简历、求职动机、想来学习、可复用性、确定性。


## r1476B-1 · 见 SKILL.md 同名节（正文未下沉，归档指针）

- 正文保留在 `SKILL.md` 同名小节；此处登记节号保持归档索引完整，腾行时整段下沉至此。
