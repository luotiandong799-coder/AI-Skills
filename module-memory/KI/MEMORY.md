# 模块记忆｜KI 知识｜知识组织/检索/写作产出

> 实体位置（D 盘）：`ph_01b96d85d464\ph_e6f0389cca86\module-memory\KI`　C 盘入口仅为 junction 镜像，不落实体。
> - `engineering/data-insight-analysis`
> - `engineering/distill-cat`
> - `engineering/wb-doc-file-intel`
> - `engineering/wb-skill-authoring`
> - `engineering/wb-teaching`
> - `meta/doc-for-agents`
> - `meta/skill-hardline-and-curator`
> - `research/bailian-mcp`
> - `research/cnki-advanced-search`
> - `research/cnki-download`
> - `research/cnki-evidence-table`
> - `research/cnki-export`
> - `research/cnki-journal-browse`
> - `research/cnki-navigate-pages`
> - `research/cnki-paper-detail`
> - `research/cnki-parse-results`
> - `research/cnki-researcher`
> - `research/cnki-resume`
> - `research/cnki-screening`
> - `research/cnki-search`
> - `research/ki-knowledge-graph`
> - `research/last30days-cn`
> - `research/local-semantic-search`
> - `research/paper-close-reading`
> - `research/wb-hv-research`
> - `research/web-scrape`
> - `writing/academic-deai-polish`
> - `writing/academic-humanizer-zh`
> - `writing/aigc-reduce`
> - `writing/cangjie-skill`
> - `writing/career-ops-resume`
> - `writing/cnki-aigc-rewrite`
> - `writing/contract-clause-review`
> - `writing/defensive-writing-audit`
> - `writing/humanizer-zh`
> - `writing/resume-ai-help`
> - `writing/supply-chain-thesis-master`
> - `writing/thesis-aigc-rewrite`
> - `writing/thesis-logic`
> - `writing/visual-report-html`
> - `writing/wb-content-origin`
> - `writing/wb-doc-writing`
> - `writing/wb-outreach`
> - `writing/workplace-expression`
> 收录范围：只存 **KI 模块** 的经验与规则；条目必须写明「来源技能」。跨模块重复按 rules/07 去重铁律拍板（优/删/增/合），不并存。
> 写入格式：`- ｜日期｜来源技能｜结论｜证据/落点`

## 规则与经验

- ｜2026-12-23｜research/paper-close-reading（v1.0.0，r1565A）｜新建单篇论文批判性精读：①模式×材料上限契约（摘要上限quick、no_extension一票否决追问不缩覆盖）②D-卡理由溯源三态（author_text须引文+定位/analyst_inference须inference_basis/not_reported允许空）+反后视镜替代连锁代价③C-卡四层分离与未报告≠未做、报告完整≠偏倚≠确定性、p不显著≠等效须margin+ci_within_margin④A-卡须锚定非supported缺口且带双向判据+stop_or_drop_condition+数值估算标注；纯stdlib `audit_reading.py` 三向图像差集修 `check_imgs.py` 断链漏检/notes[0]只查首篇/远程子串洗白三缺陷。｜SKILL §r1565A + KB §r1565A + selftest OK
- ｜2026-12-20｜research/ki-knowledge-graph｜渐进摘要分层不替换：L0原始→L1加粗→L2高亮→L3自话总结→L5 remix，每层是下层的门；机会主义触发(只在真正复用时加一层，没再打开停 L1 是设计生效)；Dunlosky2013 高亮/重读评低效用，分层强制深层语义加工(Craik1972)。判据：蒸馏在用的时候(in context)做，约10-15%高价值笔记才到 L3。｜Forte2017/2022《Building a Second Brain》+ Mindly + WebSnips + Barside；r1485B；ki-knowledge-graph §r1485B
- ｜2026-11-23｜writing/supply-chain-thesis-master｜**知网检索技能包已装**：GitHub `longkou1988/cnki-skills`（MIT）12 条落 `research/cnki-*`（search/advanced-search/paper-detail/journal-browse/navigate-pages/download/export/parse-results/screening/resume/evidence-table/researcher），经抖音「说论文的小萝卜」视频定位、安全过检后装入；cnki-jev 付费扩展未装。论文文献检索/详情/下载**优先调这些技能**（入口 kns.cnki.net 国内站，禁海外镜像起始，遇拼图验证转人工），§R01 六逐条取证+中英分组核验纪律不变；supply-chain-thesis-master 1.4.5 已接线。
- ｜2026-11-20｜writing/supply-chain-thesis-master｜ph_43fa59122dc4开题答辩记录表交付（桌面 `附件2：毕业论文（设计）开题答辩记录.docx`，一页版）：**官方表单任务直接复刻模板原件，不自绘**（用户否决首版）。方法=python-docx 打开 2027 届手册附件8 表、删表外内容、改字（"附件8"跨 run 拆分须整段重写为"附件2"+标题加"开题"）、大格行高 9762exact 移除+单倍行距、问答精简 627 字保一页；该表实际 7 列（值列=行0[1]/行1[1,4,6]/行2[1,4,6]），勿按 6 列假设寻址。内容口径：①提纲=第3/4/5章按作业衔接→储位分类→盘点信息→拣选出库→标准化人员五线索对应；②仓储管理=实物作业全流程、库存管理=库存实物与账面信息、后者为前者组成部分（对应3.3/4.3/5.3）；③第5章=ESIA清除/简化/整合+ABC分类法，设备自动化列展望。旧版此类答辩记录表**不留档**（用户令）。
- ｜2026-11-19｜writing/supply-chain-thesis-master｜**WB 论文辅助域级总规则定稿**：整合版《本科仓储管理论文辅助规则》全文单源=`D:\论文参考\00_WB仓储管理论文辅助规则_20261119.md`，已登记 thesis\MEMORY.md「★域级总规则」+`00_写论文先读我.md` §〇。核心：命令五级优先级（用户当前命令最高）、冲突三情况处理、S公司/青岛仓按提示词研究对象自动切换免确认、原三来源防御性写作 Skill 已融合不再单独叠加。用户同日确认执行关系=**新总纲先行＋旧合理口径有效并存**（专项细则不冲突处照常执行，冲突处按五级优先级裁决）；B篇题目口径定稿：新写任务用《震坤行青岛仓仓储管理优化研究》，已交付成品旧题目不批量回改、点名改该文件时顺手带正。
- ｜2026-11-07｜writing/supply-chain-thesis-master｜论文引用真实性（用户强制）：参考文献必须真实可核验——Edge 打开知网（kns.cnki.net）检索，交叉核对知网节/期刊官网/维普/万方/DOI 落地页，逐条确认作者/题名/刊名/年卷期/页码/DOI；查不到标「待补」，绝不编造。知网 JS 渲染抓不到属正常，改精确检索落一手页。
- ｜2026-11-07｜writing/supply-chain-thesis-master｜中英文文献同等逐条核验：中文走知网/期刊官网/维普/万方，英文走 DOI 落地页/Crossref/出版社；核验表按中英文分组列证据；禁只核中文、禁只给「全部真实」整体结论、禁因有 DOI 就默认可信。
- ｜2026-11-08｜writing/supply-chain-thesis-master｜格式铁律：论文/开题一律以 2027 届格式规则为准（SKILL.md §R01 零）；网传教程与模板冲突时模板优先。**补充（2026-12-06 用户纠正·永久）：任何已交付成品（含ph_43fa59122dc4稿）都不是格式基准，「已知良好」假设禁止——ph_43fa59122dc4稿同样要按手册逐项核对，没说对的就默认不对；唯一模板=2027届指导手册，除非用户明说某稿可作参照。**
- ｜2026-11-07｜writing/supply-chain-thesis-master｜S公司论文口径：写前必读 `templates/智能仓储要素清单.csv`；对象=区域总仓仓储作业与库存管理活动；省仓不纳入、数据不混用；普通仓储为主体、局部智能仓储为特色；术语统一「智能仓储」；两篇口径对照见 SKILL.md §R01 六。
- ｜2026-11-08｜导师提醒（用户定调「不要写得太大就行」）｜**提纲大小纪律（红线级）**：单源已落 `writing/supply-chain-thesis-master` SKILL.md §R01（提纲收窄判据四条），本条仅指针。
- ｜2026-11-08｜research/local-semantic-search｜多路召回融合用「名次倒数」而非分数相加：RRF score=Σ 1/(k+rank)，BM25 与余弦量纲不同不必归一化、免调参；至少 2 个子检索器且等权｜Elastic current rrf.html 一手 WebFetch 公式/等权逐字；落 research/local-semantic-search/SKILL.md §5.1
- ｜2026-11-08｜research/local-semantic-search｜融合窗口是独立于返回条数的旋钮，且同一算法跨版本参数名与默认值都漂移（8.8 rank.rrf+window_size=100 / 8.18 rank_window_size=10 / current =size；k 默认 60 三版一致）⇒ 抄旧文档会静默配错｜Elastic 8.8/8.18/current 三版 + 腾讯云 ES 文档交叉；落 §5.2
- ｜2026-11-08｜research/local-semantic-search｜融合后排序键由 _score 变 _rank，融合分只是名次函数不能当相关性置信度；不支持 scroll/sort/rescore 是抛异常而非静默降级；内部共享 PIT 保证一致性，外部再传反而破坏｜Elastic 8.8 _score:null 全文示例 + current 不支持清单 + PIT 原文；落 §5.3；判非：knowledge-governance:226 仅一句「RRF 或 LLM reranker 融合」无参数族
- ｜2026-11-08｜writing/supply-chain-thesis-master（P01 论文专题）｜CARS 三语步（确立领域/确立缺口/占据缺口）是引言的段落内部逻辑，但本科适配比模型本身更重要：本科生不被要求创造新知识、Move 2 可能超纲、语步可重叠可乱序；一律服从 §R01 零 27 届模板的标题与顺序｜UMass《Creating a Research Space》逐字三语步 + Lund AWELU 本科提醒 + MacEwan 本科生定位 + Swales 2004 修正（国家社科基金站点）；落 SKILL.md §X.1
- ｜2026-11-08｜writing/supply-chain-thesis-master（P01 论文专题）｜文献综述要先选组织方式再动笔：时间式仅当顺序本身呈趋势、主题式适合多数学位论文、方法论式用于结论分歧源自方法差异；整合的可数化自测是「主题句主语是作者＝摘要、是概念或争议＝整合」，一段只引 1 篇多半仍是摘要｜UNC Writing Center《Literature Reviews》+ UMass 学术会话提问「What would X author say to Y author?」+ QUT 矩阵转段落；落 §X.2；判非：§M02 已定按主题/归纳对比缺口/禁流水账，本条只补选择判据
- ｜2026-11-08｜writing/supply-chain-thesis-master（P01 论文专题）｜hedging 是语言强度对齐证据强度的分级校准，不是「越含糊越学术」：定义与已验证结果直陈、单次结果用 suggests、趋势用 may、超数据推测明确标注；两类失败模式为过度断言与过度对冲（一句 ≥2 个同义限定词即判过度）｜Manchester Academic Phrasebank「Being cautious」+ Hyland 分类；落 §X.3；冲突时 §R06 编辑纪律 4「真实限定词必须保留」优先，严禁以去 AI 味为由删限定词
- ｜2026-11-08｜writing/supply-chain-thesis-master（P01 论文专题）｜AIGC 检测分数衡量的是表层统计特征（perplexity/burstiness）而非作者身份，且对非母语写作者系统性误判：7 个检测器把 61.3% 非母语作文误判为 AI、母语组仅 5.1%，一句自编辑 prompt 即可让检出率降至近零；故绝不为降分破坏学术表达，且英文语料证据不迁移到中文｜Liang et al. 2023 Patterns(Cell) ×2 独立页 + ScienceDirect 2024 GRE 复验 + THE 报道 + Weber-Wulff 2023 十四工具测评；落 §X.4；判非：商业 humanizer 站点营销话术全部不采纳
- ｜2026-11-08｜writing/supply-chain-thesis-master（P01 论文专题）｜学术诚信侧的可执行点是「披露 + 不引 AI 为权威源 + 敏感数据不出域 + 过程留证」：COPE 认定 AI 不能列作者，学位论文须披露软件名与版本，UPC 声明六要素，企业真实单据/指标不得贴入开放模型；过程留证（笔记、大纲、草稿版本史、检索记录、AI 对话日志）比任何检测分数更能自证｜COPE 2024 立场 + Curtin《Acknowledging use》+ UPC 声明要素 + Louisiana 2025 GAI 指南 + ICAI 六价值；落 §X.5；以学校/导师当期规定为准，不编造校方政策

- ｜2026-11-09｜writing/supply-chain-thesis-master｜S公司上海智能仓企业访谈答复定稿口径：人员约40（管理3/收18/拣7/存5/发10）；设备=输送线体+装卸料机4+机器人22（公开报道32台为宣传口径不入正文）；盘点=定期每年2次全量+循环；差异处理=OA审批→WMS调整；库存准确率99.8%、各及时率/准确率99%+、订单处理均3小时、设备24h运行；拣货效率+40%为访谈可引口径；货到人拆零拣选系统厂商=**江苏华章物流**（3.6.1 可写实）；组织班组=**库维组**；出入库比例=总体上涨、收发无固定比例关系；班次=完成任务制（发货组10:00起干完当天可走、不早于19:00，其余组8:30起干完当天为止；设备24h）；库存案例口径：①标签贴得对但**入库入错库位**②货到人系统**人工拣货投放错位**；设备维护=供应商年1次、故障人员不可介入；组织架构仍代拟；**案例12/14/18＝现场实况版**（12=光电传感器光学退化；14=AGV巷道条码磨损三层影响链；18=真实案例×2「**人推得崩溃**」（设备扫不上、系统不绕、人推完得重启机器系统才认，循环消耗的是人不是系统）+「账实双向拧反」）。**资料仓路由纪律（2026-11-09 用户强制）**：两篇论文资料分仓=`ph_01b96d85d464\ph_e6f0389cca86\主数据\论文资料\`，写哪篇**只读对应文件夹**——S公司（雒）→`S公司上海智能仓/`（主资料=资料记录_2026-11-09.md，企业答复+终版案例已闭环）；青岛仓（ph_43fa59122dc4）→`青岛仓ph_43fa59122dc4/`；SOP 原文在`共用SOP作业资料/`（按切分表限用途）。案例专属性：光电传感器光学退化、AGV条码磨损、"人推得崩溃"、"账实双向拧反"、99.8%、+40%、江苏华章系统、完成任务制班次——**仅雒文可用，禁入ph_43fa59122dc4文**。**论文文件分两类（2026-11-09 用户永久指令）**：①**资料/过程稿/备份/脚本/模板**（含今后新产生的）→ 统一放 `ph_01b96d85d464\ph_e6f0389cca86\主数据\论文资料\`（子仓：开题报告/过程稿留档/ph_43fa59122dc4开题PPT）；②**生成出来的 Word / PPT 成品** → 直接放真实桌面（`[Environment]::GetFolderPath('Desktop')`），必须原生 PowerShell 落盘，桌面只留最新正式版+前一版。细则真身=`论文资料\00_必读_资料路由纪律.md`。

- ｜2026-11-09｜writing/supply-chain-thesis-master｜开题/论文 docx 交付前必须扫字体颜色：只改 w:t 生成新版会原样继承模板显式 w:color（本次 EE0000×10=进度安排日期及段落标记、FF0000×5=标签），红字不是修订痕迹也不是用户新写内容；修法=非黑色 w:color/@w:val 统一改 000000 并删 themeColor，节点序列/w:t/参考文献/表格零变化。另：桌面成品被 WorkBuddy editor_sdk 预览实例占锁时（允许读、禁写禁删），Copy-Item/Rename/FileStream 全失败，用 edsdk.py get_pool_status 拿 file_id、确认 is_dirty=false 后 close_file 释放（不杀进程），再原生 PowerShell 落盘并重新 present_files；定位占锁进程可用 Python ctypes 调 rstrtmgr.dll 的 RmGetList（PowerShell Add-Type 被沙箱拦）｜证据：桌面终稿复验颜色统计 {"000000":155}、非黑 run 0、MD5 8076E822…73DA

- ｜2026-11-09｜writing/supply-chain-thesis-master（P02 论文专题）｜资料可得性决定标题存废：每个三级标题须能回答「用什么材料写」，答不出即删/并/降级，不留标题等补数据；四类高危=定量指标(效率/准确率/观测口径)、内部日志(故障/系统脱节/WCS)、时序波动(业务量/到货节奏)、跨仓比较；降级=定量承诺改作业写实（作业效率情况→作业情况、盘点准确性→盘点、业务量与到货节奏→入库作业情况）；**减法不改回结构**（导师已确认的4.1问题/4.2原因拆分不回退）。删问题须级联删原因+对策+重编号，禁孤儿对策｜UNC Writing Center《Grant Proposals》逐字 "Be realistic in designing the project." / "Does your project seem feasible? Is it overly ambitious?" / "Make explicit the connections between your research questions and objectives, your objectives and methods, your methods and results" + timeline 表助评审判断 feasibility；落 SKILL.md §Y.1/§Y.2；判非：§M01 选题/§M07 大纲/§二6 只规定「要对应」，本条补「删减时级联动作」
- ｜2026-11-09｜writing/supply-chain-thesis-master（P02 论文专题）｜GB/T 7714—2025 于 **2026-07-01 实施**（当前已生效）；顺序编码制同一处引多篇须**完整列出**、连续用半字线 `-`、不连续用英文半角 `,`、序号置于点号前、正文用上角标，**国标无「每组最多几篇」上限**；国标另有「序号作句子成分时平排不上标」但本校口径(§R01 零之八)要求正文角标一律上标⇒以校方为准；导师项目口径「每组最多2篇+首次出现顺序」是更严约束，优先级=导师当期书面要求>学校格式>国标>网传教程。实操把 `[1-6]`/`[3-5]`/`[7-26]` 拆成≤2篇/组多组并列｜贵阳市委党校学报启事(CNKI期刊门户,2026-06-30) + 复旦图书馆 + 科普中国 + 疾病监测 + 电化教育研究 五源交叉；落 SKILL.md §Y.3；判非：商业论文代写/选题服务站点(thesisdraft/thesiswritingservices/folium-labs/thesislaunch)不作方法论来源，沿用 §X.4 判非口径
- ｜2026-11-09｜writing/supply-chain-thesis-master（P02 论文专题）｜开题交稿前一致性校验七项（单源=SKILL.md §Y.4，执行细则=本文件「开题/论文交付前程序化校验」）：届次时间线、匿名句同一、目录编号连续无孤儿、角标全上标+每组≤2+首现序、旧口径0命中、成品落真实桌面、非黑 w:color 改黑。**目录是快照非永久口径**：资料补齐可再增、不足须再减；与旧表冲突先取证当期资料+导师批注，报「冲突点+证据+改后影响」确认后再改｜UNC 可行性 + 雒文终稿修订实测；落 §Y.4/§Y.5；SKILL.md §R01 六雒天栋篇口径=「4.1问题/4.2原因分开」（导师批注）
- ｜2026-11-10｜writing/supply-chain-thesis-master（P02 论文专题）｜**开题答辩 PPT 内容结构方法论**（开题报告定稿后的下一步实际产出）：① 开题≠毕业——开题讲「为什么做/做什么/怎么做/可行性」不要求结果，毕业才讲结果；② 标准结构 10–12 页/5–8 分钟：封面→目录→背景意义→文献缺口→研究内容(对应3/4/5章)→方法技术路线(图优先)→进度(甘特，须与论文进度表届次一致)→预期创新2–3点→困难对策(主动说资料边界)→致谢；③ 设计规范「一页一观点、字少图多(≤6行)、标题≥32pt正文≥24pt、≤3色稳重系、动画克制」；④ 陈述 180–250字/分钟、图表页1–1.5分；问答预案绑定本论文(选S公司理由/资料可得性/4.1·4.2拆分/届次)；⑤ 生成走 workbuddy-pptx，本文件只管内容结构不并引擎。写作补强：段落一层「一段一控制性观点+主题句+多观点拆段+反向大纲」(UNC Paragraphs)｜UNC Writing Center《Speeches》+《Paragraphs》(CC BY-NC-ND)；中文结构惯例(WPS/schooltools/orcapaper/6k6k)高度一致但非校方规定、非方法论源，仅作惯例参考(沿用 §X.4/§Y 判非)；落 SKILL.md §Z.1–§Z.8
- ｜2026-11-11｜research/local-semantic-search（r736A）｜未判定≠不相关：评测判定池由建池检索器产出，池外命中被默认判为无关，新检索器被系统性低估；BEIR TREC-COVID Hole@10 BM25 6.4% vs TAS-B 31.8%，补标 980 对后 ANCE nDCG@10 0.654→0.735 反超 BM25 ⇒ 换召回策略后须报未判定率并用 diverse pooling 补标，禁拿旧 qrels 直接判优劣｜arXiv 2104.08663v4 §6 全文一手 WebFetch 逐字 + ChrisWirz 独立域交叉；落 SKILL.md §7.1 → 1.2.0
- ｜2026-11-11｜research/local-semantic-search（r736A）｜二元相关标签让 nDCG 的 graded relevance 退化（全面回答与顺带提及同分），18 数据集宏平均把单域崩塌抹平 ⇒ 报分须分库分桶、声明判定粒度与每 query 相关篇数分布，单一均分不得单独作上线依据｜BEIR 18 数据集异质性 + zeroentropy 0–10 重排（商业立场已登记）+ CSDN 中文交叉；落 SKILL.md §7.2 → 1.2.0
- ｜2026-11-11｜research/local-semantic-search（r736A）｜可查≠已落盘且冷索引不自动刷新：refresh 只让段可被搜索、无 fsync，持久化由 flush/translog 承担；current 默认每秒刷新仅对「近 30 秒有搜索请求」的索引生效 ⇒ 增量建库验收分「可检索」与「可恢复」两点，批量期 refresh_interval:-1 完成后必须显式恢复并 refresh｜Elastic Docs《Near real-time search》一手 WebFetch 200 逐字 + 2.x《Making Changes Persistent》（EOL 文档仅取机制）；落 SKILL.md §7.3 → 1.2.0；判非：r702B 仅一句「判定池内有效」、r735A 管 SRM 分流污染，均不覆盖

- ｜2026-11-11｜writing/supply-chain-thesis-master｜开题格式核对补两项硬校验（手册附件2模板区段落2151–2272）：①**各级标题（1–7大节+（一）（二）小节+提纲三级标题）小4宋体且必须加粗**——样式16/17本身不含b，须逐run加<w:b/>；②正文中文 eastAsia 必须=宋体（此前误设 Times New Roman 导致中文回落非宋体），数字英文靠 ascii/hAnsi=TNR 实现，改145处不动英文。进度表模板示例第3行1月4日起与第2行1月10日截止重叠，现稿1月11日起衔接更合理可保留。新 edsdk 解锁=`edsdk.py call open_file file_path=... wait=true`→`call close_file file_id=...`。

## 开题/论文交付前程序化校验（2026-11-11｜用户「这样的问题已经好多次了」｜永久）
交稿前必须跑脚本断言，全部通过才算完成；禁止只靠肉眼看格式。四项固定检查：
1. **届次—时间线**：进度表每行日期年份用正则提取，必须全部落在封面届次学年内（2027届=2026-10-10~2027-05-31）；只改"起止"句不改表行=不合格。
2. **角标上标**：逐 run 验 `w:vertAlign`，正文每个 `[n]`/`[n-m]` 所在 run 必须上标，期望非上标残留 0；角标嵌在长文本 run 里时须拆 run 后再设上标（克隆原 rPr，保留 xml:space）。
3. **顺序编码首现序**：提取文献综述区角标出现序列，必须单调不减；不符则正文与文献列表同步重排（旧号→新号映射一次做完，改完复验序列）。
4. **口径同句**：匿名表述等关键口径句全文正则提取变体数必须=1套。
改 docx 一律直接改 word/document.xml、其余 zip 条目原样复制，验证"内容有变化的条目=['word/document.xml']"。

## 论文去AI味表达黑名单（2026-11-08｜用户导师反馈清单｜永久）
写/改论文与开题时禁用以下表达模式：
| 模式 | 例 | 处理 |
|---|---|---|
| 总结式套话 | 上述成果表明… | 删套话头，直接陈述事实 |
| AI衔接句 | 这类资料为本文…提供了可核验依据 | 改为具体说明资料用途 |
| 抽象表达 | 从单点算法扩展到组织与系统层面 | 落到具体对象和动作 |
| 模板化评述 | 仍有两方面缺口… | 直接写明缺什么 |
| 反复强调框架 | 现状—问题—成因—对策 | 全文至多提一次 |
| 过度完整结论 | 不依赖企业机密数据、适用条件明确的改进对策 | 像预生成结论，删或口语化收敛 |
注意：此规则是「以后写作遵守」，不是对既有已交文件批量改写（2026-11-08 用户明确否决了对ph_43fa59122dc4开题的主动改写）。

## 论文写作工作流（2026-11-08｜用户指令｜永久）
- 写/改论文正文前：先用浏览器打开用户收藏的知网AI对话 https://ai.cnki.net/chat/result/2119443593705156609 ，把当前内容发给它对话、确认下一步做什么，再结合已学规则（去AI味黑名单、三章对齐等）执行。知网AI=写作环节的顾问入口。
- 红线：不得与青岛仓（ph_43fa59122dc4篇）雷同超过**20%**（2026-11-11 用户由 30% 收紧）；题目口径：青岛仓=《青岛仓仓储管理优化研究》，S公司=《S公司仓储管理现状分析与对策研究》。
- 2026-11-08 定稿口径（用户拍板，覆盖此前版本）：S公司篇三个研究方向=①库存盘点与库存信息管理 ②智能设备在库存与拣货环节的应用 ③智能仓储作业衔接与人机协同（不写入库/在库/出库三段式，避免与青岛仓镜像）；青岛仓篇=入库作业、在库保管与库存管理、出库作业。WCS只在2.3.2介绍概念，不作独立研究方向；上海仓自动化按已确认实际范围写，不预设其他环节全人工。查重22%是底线非目标，两篇互不雷同≤20%是不同约束，差异化重点=章节标题不镜像、四五章条目内容独立、资料各自独立取得。
- 2026-11-09｜workbuddy-pptx｜欧亚论文类 PPT 默认主色=欧亚绿 #00BEAF（VI3.0 官方 R0G190B175/Pantone 3262C），顶条深绿 #008577；不加装饰性英文标识（用户明确裁剪）。

## S公司论文写作纪律（2026-11-09｜知网AI 8.5/10评审+用户采纳｜永久）
- 归属（2026-11-09 用户再确认）：S公司篇=雒天栋本人论文（用户自己），其开题/正稿可直接编辑修订；青岛仓篇=ph_43fa59122dc4的，只在用户明确点名让改时才动。
- 大纲已定稿进入正文阶段，不再增理论/模型/研究方向；六章结构不动；对策只保留5.1库存/5.2设备/5.3人机协同+5.4可行性，**禁止**扩到采购/运输/供应商（防止扩大为供应链论文）。
- 提纲定稿标题：3.4.1「WMS、WCS与人工岗位的基本分工」；4.2.1「库存盘点管理与信息核对机制不完善」（不再预设"执行不到位"，以实际调查为准）。
- 写作红线：①第4章三组问题必须有访谈/案例/数据证据，不能先认定问题再编原因，无证据不写；②3.3只写设备是什么/在哪用/起什么作用，3.4只写人机分工/交接/异常处理，两节不重复；③上海仓=部分环节自动化，禁写"全流程自动化/无人拣货/全自动盘点"；④WMS/WCS只作管理视角概念介绍，不写技术架构/通信协议；⑤两篇数据、访谈、异常记录严禁混用；⑥题目固定《S公司仓储管理现状分析与对策研究》，不加"优化"。
- 经验：桌面docx被WPS持有句柄时（无标题栏窗口也能锁），用COM `GetActiveObject("KWPS.Application")` 枚举 Documents、`Close(0)`（不保存）即解锁，比杀进程安全。
- 2026-11-09｜workbuddy-pptx｜欧亚官方PPT模板14套=**论文临时素材**（非永久），现置于 `ph_67ba42bb27cb/2026-11-09-11-16-05/欧亚PPT模板集14套/PPT/`，**论文写完即删**；其中(10)=标准欧亚绿版（#00BEAF+黄#F4E95B+蓝#0053E5，微软雅黑）；欧亚论文PPT优先仿模板(10)母题：左上绿编号块+黑标题+贯通细线+浅灰页脚。
- 2026-11-09｜workbuddy-pptx｜**欧亚学院校标必须用绿色版**：模板(10) `image3.png`（青绿方块镂空 E+U + 校名，350×101 透明PNG，色值与欧亚绿一致）；同模板 `image4.png` 是深灰/黑版，**错误不可用**。欧亚绿主题 PPT 校标必须绿，且与 #00BEAF 同系。
- 2026-11-09｜workbuddy-pptx（实施经验）｜用 python-pptx 给 slidep 生成的 PPT 加背景色块时，必须插在"全屏白底矩形"**之后、内容之前**（slidep 每页底层有一张全屏白矩形，插在它前面会被盖住）；页码若落在右下角青绿圆上，文字改白色才可读。PPTX 被 Tencent Docs 预览进程占写锁时，python-pptx/复制均"Device or resource busy"，只能另存新文件并交付桌面副本，原名需关闭预览后同步。
- ｜2026-11-11｜用户论文清理笔记（通用 Office 文档交付前清理）｜Word 文档交付前去「AI 指纹」与排版崩坏：①清底纹=页面布局→页面边框→底纹→填充无颜色（应用于段落/文字）；②清高亮=开始→文本高亮颜色→无颜色；③清格式=开始→清除所有格式 或 Ctrl+空格清字符格式；④粘贴用「只保留文本」(Ctrl+Shift+V) 防带网页/AI 灰白底；⑤段落→换行和分页→取消「与下段同页」「段中不分页」防目录异常；⑥用样式(标题1/2/正文)统一、别手动改字体。与 §KI 字体颜色扫描(2026-11-09) 合并为「docx 交付前格式清理」通用清单，两篇论文均适用；降重在线工具(如 Fommor) 按 §X.4 判非口径不采纳为方法论源｜落 `论文资料/论文写作通用SOP/Word论文清理与降重去AI痕迹.md`
- ｜2026-11-11｜用户 AIGC 检测视频笔记（通用·降AI实操手法层）｜学校强制要求降 AIGC 率时的有效/无效手法（与 §KI AIGC 检测机理 2026-11-08 互补：彼条=为何检测不靠谱/绝不为降分破坏学术表达，本条=若必须降的具体手法）：①**删除标红段反升**——检测看全文权重，锁定重度AI片段会提高上下文阈值(滚雪球)，只删标红无效；②**英文摘要真凶**——通用AI/翻译工具让英文摘要带强AI特征，改用「知网翻译助手」翻摘要不易触发；③**有效=打散局部统计特征**——长句拆短/短句偶接长句、破折号分号具体数字替平滑连接词、删模板词(综上所述/值得注意的是/基于上述分析)、补人味细节(参数选择原因/踩坑/调研场景/"与预期相反")，核心数据推导结论不改语义；④**无效**(别做)——同义词替换、中译英再译回、只删标红、全文倒装、无脑AI洗稿工具；⑤检测判据维度=句长分布/困惑度(可预测性)/段落模板/连接词密度/风格一致性(与表层统计特征同义)；⑥保留草稿/修改记录/提纲自证，以学校指定系统(知网/维普)为准、阈值各平台不同｜落 `论文资料/论文写作通用SOP/论文AIGC检测与降AI方法.md`；免费小程序「做梦心理」等具体工具按 §X.4 判非口径不采纳为方法论源
- ｜2026-11-11｜github amos689/paper-preflight（通用·引用核验工具化）｜论文引用真实性(KI 2026-11-07 已定"必须真实可核验")的工具化实现参照：提交前对每处引用提四问——存在?/元数据匹配?/是否撤稿?/预印本是否已正式发表?；优先用标识符(DOI/arXiv ID/PMID)路由到对应注册库(Crossref/DataCite/dblp/arXiv/PubMed/OpenAlex)，无标识符按标题搜 dblp+Crossref；逐字段带守护比对(标题/作者转写差异/年份/venue)，仅当足够多字段吻合且无更优匹配才采用；每文献一裁决(verified/mismatch/conflict/not found/cannot determine)，"未找到"须所有必要源均答否；**裁决不依赖 LLM、纯记录+固定规则、可复现可审计、绝不猜测**；结果缓存 SQLite 支持离线；适用 LaTeX/.bib/.bbl/Word/.docx/Markdown/Typst/PDF/纯文本。本地中文论文以知网为主、Crossref/DOI 为辅，方法同理(标识符优先+逐字段守护+绝不猜测)｜落 `论文资料/论文写作通用SOP/GitHub论文技能调研盘点.md`
- ｜2026-11-11｜github redbaronyyyyy-eng/humanizer-zh-academic（通用·学术去AI维度补充）｜去 AI 味(KI 去AI味黑名单 + 论文 AIGC 笔记已覆盖通用手法)的**学术语域适配**新增维度：检测器识别的是写作模式统计规律而非内容，故打破模式规律性(与 §KI AIGC 笔记"打散局部统计特征"同义)；该 skill 16 模式分内容/语言/风格三层 + 7 硬约束 + 4 步 SOP + 6 维质量评分(含"抗检测性"维度) + **噪声预算**(防过度修改致另一种不自然) + 学术语域适配(期刊/毕业/报告)；实测 AIGC 率>50%→11%。核心约束"绝不为降分破坏学术表达/核心语义不改"(与 §KI AIGC 笔记、§X.4 判非一致)；英文语料证据不迁移中文｜落 `论文资料/论文写作通用SOP/GitHub论文技能调研盘点.md`
- ｜2026-11-11｜github WenyuChiou/ai-research-skills（通用·科研 skill catalog 结构参考·不引入）｜389★ 通用科研 SKILL.md catalog(17 技能/8 阶段：文献综述→研究设计→手稿写作→跨代理委派)，三承重设计=清单化(.research/.paper YAML 持久上下文)+防泄漏 schema(空 evidence 强制 status:gap 禁标 supported)+角色路由(机械批量→Codex/有界非诚实→Antigravity/长上下文CJK判断→主模型)；解决痛点 P2 幻觉引用/P4 AI 味散文 与本地 supply-chain-thesis-master 目标一致。**本地已用供应链论文专用 skill 覆盖，不引入该通用 catalog**(避免重复建层，去重铁律)；仅作结构参考(清单化/防泄漏 schema 思路可借鉴进本地论文 skill)｜落 `论文资料/论文写作通用SOP/GitHub论文技能调研盘点.md`
- ｜2026-11-11｜writing/supply-chain-thesis-master｜**人称视角口径（用户强制·永久·两篇论文+大论文全适用）**：正文第一人称一律用「本人」，禁「笔者」；叙述以用户本人视角展开（「本文」指论文本身可用，指作者处用「本人」）。雒开题已清零（全文 0 处笔者）。同轮统一小节标题格式：（一）后不加空格（与（一）研究步骤一致），「（二）研究的方法」改「（二）研究方法」。
- ｜2026-11-11｜writing/supply-chain-thesis-master｜抖音栗子文献综述图文（2026-11-11 用户发来·已评估）：可吸收=知网检索→勾选→导出 GB/T7714 引文的流程、评述三步法（概括→分析贡献与不足→整合回顾指缺口）；**禁用**=其豆包模板生成综述（句式全是导师禁的 AI 味：「本文提供了对…领域的综合文献综述」「综上所述」「在XX方面」）、模板把文献综述与国内外研究现状拆两章（导师口径=同一物）｜15 页图文经浏览器+OCR 全文读取，本地过程文件已清。
- ｜2026-11-11｜writing/supply-chain-thesis-master｜开题进度表"届次时间线"错法再现（ph_43fa59122dc4开题(9)：整表按2025-10起填，与自述"2027届起止2026-10-10至2027-5-31"矛盾）：**凡改开题/论文，进度表起止日期必须与届次口径行做程序化互验**（表内最早日期≥届次开始日）；已交付校验清单应含此项，不只查角标/首现序。落点：本次已整表后移一年。
- ｜2026-11-11｜writing/supply-chain-thesis-master｜导师对雒开题(8)新口径（永久）：①背景=大环境→行业→企业→落脚「仓储管理问题制约发展」，禁「S公司代称实际研究企业」「研究资料包括…」句式，S公司直接按真实企业写；②文献综述国内外合并叙述、禁「在…方面」句式、同篇不重复引、评述1段不提创新；③三四五章标题禁「上海智能仓」；④研究步骤/方法编号用（一）（二）禁阿拉伯数字；⑤提纲二三级标题缩进；⑥文献约20篇含近3年期刊、同处多篇用逗号[1,2]。已核验外文：Khalilabadi/Roy/de Koster, Transportation Science 2026,60(1):101-131（DOI 10.1287/trsc.2024.0969）；Dabic-Miletic, Journal of Industrial Intelligence 2024,2(2):119-131（DOI 10.56578/jii020205）；Destro等, Production 2023,33:e20220077。
- ｜2026-12-05｜writing/supply-chain-thesis-master｜**雒文文献定稿口径（用户定）**：雒天栋篇=自动化/智能仓储方向（用户强调「要记住」）；开题参考文献15条=中文12（3条EB/OL+9条J/D）+外文精品3（Khalilabadi/Dabic-Miletic/Destro）；初稿正文19条（另含刘怡昕/韦萌/樊勇/要凯青4篇A级学位论文）。**两篇文献零重叠**（「ph_43fa59122dc4用了的你不用」）：邢蕾、赖品谚已删；Garg/Vaccari/Li K/Li Y/Chen已删；郝春晓（选址类）按「15个就行」裁掉。新增4篇中文一手核验：邰杭=苏州大学2023（导师刘沁清，河北体院聚合页）；丁妍=合肥工业大学2022（导师扈静/靳勇，浙中医大聚合页）；魏巧巧=企业改革与管理2025(5):46-48（维普一手页）；郭成刚=中国物流与采购2026(8):169-170（维普+知网阅读双源）。高校图书馆聚合页（libnew.zcmu.edu.cn/lib.hepec.edu.cn articlesearch）curl只回JS壳，须bsk浏览器渲染后cooperate sync取题录；cqvip.com/search?k=维普检索页可直接bsk读取卷期页码。
- ｜2026-11-11｜writing/supply-chain-thesis-master｜**查重红线（用户定，永久）**：毕业论文查重检测文字复制比 **≤22%**（比手册取消答辩资格的 25% 线更严，按此执行）。写作与修改时控制引用密度：转述代替直引、多源分散、非黑字改黑不影响复制比但大段引用必须改写；交稿前按此目标自评，接近或超过 22% 须降重后再交。
- ｜2026-11-11｜writing/supply-chain-thesis-master｜**两篇论文改动隔离纪律（用户点名「改了一个地方忘记另一个地方给改错乱」，永久）**：① 用户点名哪篇（ph_43fa59122dc4/S公司）就只动哪篇，**严禁顺手同步改另一篇**——即使看起来是同类格式修复；另一篇要不要动由用户点名。② 雒天栋开题当前格式状态=冻结，用户明令不用管（2026-11-11）。③ 每次改完必须程序化 diff 交付文件：实际改动点 ⊆ 用户本轮要求范围；出现范围外改动先回滚再交付。④ 修 A 处格式时禁止重写整个单元格/区域，只精确改目标属性，防止连带丢格式（本次提纲重排即整单元格式重建，属反面教训）。
- ｜2026-11-11｜writing/supply-chain-thesis-master｜**提纲缩进口径修正（用户点名，覆盖此前"二三级缩进"记录）**：开题报告提纲区一二三级标题缩进以模板附件2为唯一准绳=**全部对齐**（firstLine=482/200字符、无左缩进递增）；"像论文目录那样缩进"仅适用于大论文正文提纲，不适用于开题报告。ph_43fa59122dc4稿已按此修正（61段）。
- ｜2026-11-11｜writing/supply-chain-thesis-master｜**第一人称口径（用户强制，永久，两篇通用）**：论文/开题内容中禁用「笔者」，一律用「本人」，以学生第一人称视角写。
- ｜2026-11-11｜writing/supply-chain-thesis-master｜**重建段落必须迁移域与书签（用户点名「改一个忘一个」，永久）**：ph_43fa59122dc4稿正文角标是 `REF _RefN \h` 域 + 文献列表段 `_RefN` 书签实现 Ctrl+点击跳转；此前重写综述段落时整段重建、丢掉了 fldChar/instrText/bookmark，跳转失效。规则：① 凡重写含角标/域/书签的段落，改前先提取该段的 fldChar/instrText/bookmarkStart/End 结构并在新段中等价重建；② 交付校验清单在四项之外**新增第5项：REF 域数=角标数、每个 _RefN 有对应书签、refs-bms=∅**；③ 历史正确结构一律沿用（"以前对的继续沿用"），只改错误处，禁止顺手整段重排。另：上标 run 存在带/不带 xml:space="preserve" 两种变体，正则匹配须兼容。
- ｜2026-11-12｜writing/supply-chain-thesis-master｜**开题"引用规范版"格式基线（ph_43fa59122dc4(8)版机制，雒稿已同构）**：①正文角标=`REF _RefN \r \h`引用域（自动取文献编号+Ctrl跳转），文献条目=Word自动编号 numId=1 lvlText`[%1]`、条目文本**不带[N]手写前缀**；②节属性=页边距1417/gutter283+页脚PAGE域+pgNumType upperRoman；③正文全直接格式（弃pStyle）：标题小4宋体加粗+firstLine482、正文小4宋体+firstLine480、1.5倍行距360auto、颜色全000000；④提纲区各级标题统一482对齐；⑤表格行400exact、序号列居中、日期/内容左对齐。**docx段正则铁律：段开标签必须 `<w:p(?: [^>]*)?>`，漏匹配无属性 `<w:p>` 会致旧 pPr 残留双 pPr（实测29处pStyle残留事故）**。跨包移植须同步改 [Content_Types].xml+document.xml.rels。
- ｜2026-11-12｜writing/supply-chain-thesis-master｜**参考文献编号铁律（用户强制，永久，两篇通用）**：①每条文献**只能有1个编号**——要么全篇自动编号(numId lvlText`[%1]`、文本不带手写[N])，要么全篇手写；禁自动+手写双标（WPS 重存会把两者叠加显示 `[1] [1]`）。②**列表条目一律不顶格**：悬挂缩进挂到编号、正文首行缩进2字符(480 twips/200字符)、左缩进与正文对齐(480/200chars)，禁 left=0；研究步骤/方法类自动编号列表缩进同禁顶格。③交叉引用书签 `_RefN` 必须覆盖**整条条目**（bookmarkEnd 放最后 run 之后），只圈`[N]`文本会导致 `\r` 域取号错误。④同处引多篇 `[3][4]`=两个独立 REF 域+上标"-"连接，禁单域显示`[3-4]`。⑤改完必跑校验：手写[N]残留=0、域数=角标数、书签全配对、缩进非顶格。落点：雒稿16条已修（删手写[N]、书签扩段、`[3-4]`拆双域、left 420→480）。
- ｜2026-11-20｜research/last30days-cn（热榜核查）｜「读公司未官宣动向」两类可移植信号源=当月专利申请（只标与一贯行为不符/描述未发布内容者）+自家招聘页新职位/新团队；国内对应国知局公开检索+脉脉/Mokahr 在招岗；命中一律标「信号」不作结论，仍受 single-source 贴标签规则约束｜GitHub mvanhorn/last30days-skill v4 README 实拉；落 SKILL v4 增量吸收段 → 3.4.0-cn
- ｜2026-11-20｜research/last30days-cn（用户定调·永久）｜热榜/营销号信源处理口径确认=「学到不好的不管」：核实真伪后只吸收有价值增量，无价值项登记即止、不装不洗不回头清理；与「收录≠落地」「不为凑数硬装」同族，用户本轮明确背书，后续热榜类调研默认按此执行不再逐项请示
- ｜2026-11-22｜engineering/wb-teaching（EXT-S1）｜给用户的操作说明五条硬规则：一次一步+每步写「做完会看到什么」与「没看到就停，截图别乱点」；相似项点名唯一（第几行+开头字+哪边图标）且其余写「不碰」；位置字样没核过不写死、界面改版重核；本人动作只请本人来不给代做方案；发出前由看过同屏者逐句核。对应 rules/01「管理员脚本放桌面让用户双击」场景。｜GitHub solo-to-team-skills（MIT，fedfd4e）beginner-ops-writing 正文直读；SKILL.md 操作说明写法节
- ｜2026-11-22｜research/local-semantic-search（r795G）｜分块三判据：递归 `\n\n→\n→句末标点→词` 禁纯字符硬切；small-to-big 子块带 chunk_id+parent_node_id 且断言 sub.parent_id==parent.node_id；late chunking 顺序必须整文编码→切 hidden states→各块 mean pooling，先 split 后 embed 即非 late｜LangChain recursive_text_splitter 官方 + arXiv:2409.04701 + LlamaIndex auto-merging retriever 官方 WebFetch 逐字；落点 research/local-semantic-search SKILL.md §4 + references/r795G_分块策略.md
- ｜2026-11-22｜research/local-semantic-search/SKILL.md（r796G）｜query→LLM零样本生成假设文档(可含幻觉)→无监督编码器嵌入→语料空间检索·query-doc相似度不再显式建模靠dense bottleneck过滤假细节·禁query直接embed·禁当事实来源·无需相关性标注zero-shot·与generative retrieval(生成docid)区分｜落点 research/local-semantic-search §r796G + references/r796G_*.md；共学路由 KI

- ｜2026-12-01｜knowledge-governance｜r845A RRF倒数排名融合：RRF(d)=Σ_{r∈R} 1/(k+rank_r(d))，k=60（原论文 pilot 固定、验证期未改），rank 从 1 起、缺席列表贡献 0；只用排名不用分数 → 无需跨检索器分数归一化（BM25 正实数 vs cosine 0-；Cormack/Clarke/Büttcher 2009 SIGIR：4 个 TREC 实验 MAP 全胜 Condorcet Fuse、CombMNZ（除一例），平均超最佳单体 4-5%；sign test 胜 Condorcet 7/7；工程落地：Elasticsearch/OpenSearch/Azure AI Search/MongoDB Vector Search 内置为混合检索默认融合步；边界——丢相关性量级（OpenSearch 六个 BEIR 数据集 RRF 平｜见 meta/knowledge-governance/references/r845A_RRF倒数排名融合.md；来源：edgechat.ai RRF + memx.app glossary（k=60/公式/局限）+ blog.serghei.pl（2009 三组实验细节）（WebSearch 2026-12-01 全文逐字）。与 §r769C 向量嵌入弱点/RAG 投毒互补（本条管"两路检索结果怎么合"）。豆包自留地 WB 0 落地。

- ｜2026-12-01｜knowledge-governance｜r858B 交叉编码器重排：两阶段检索：Stage1 用 bi-encoder/BM25 从百万-千万候选召回 Top-50~200(便宜, 1-20ms)；Stage2 用 cross-encoder 对(query, doc)联合编码逐对打分精排(贵, 100-5；量化收益(BEIR)：纯 BM25 NDCG@10≈0.43、纯 Dense≈0.47、Hybrid≈0.53、Hybrid+Rerank≈0.60-0.62(涨 5-10 点)。Top-K in/Top-N out：输入量应为最终 N 的；何时跳过：语料<10k、延迟预算<200ms(P95<1s)、首阶段已高精度、所有候选都能塞进 prompt。优化：批量、缓存热查询、早停(首位置信极高则跳过余下)。ColBERT 晚交互(MaxSim)是折中。边界：cross-encod｜见 meta/knowledge-governance/references/r858B_交叉编码器重排.md；来源：lakehouse-wiki rerank(BEIR四档NDCG/两阶段延迟表) + app-lab.ai RAG cross-encoder(BGE-v2-m3/Cohere规格/完整pipeline代码) + skillmd reranking(topK-in-topN-out/Cohere-v3.5代码/跳过条件) + GitHub system-design-course reranking(ColBERT晚交互)（WebSearch 2026-12-01 全文逐字）。豆包自留地 WB 0 落地。

- ｜2026-12-01｜knowledge-governance｜r871C GraphRAG图检索增强：问题：向量 RAG 只返回与 query 语义相近的若干块, 无法对"整个语料讲了什么主题"这类 global sensemaking 提问。GraphRAG(Microsoft Research, arXiv:2404.16130, 20；图式要素(Document/Chunk/Entity/Community 节点 + PART_OF/HAS_ENTITY/RELATES_TO/IN_COMMUNITY/PARENT_COMMUNITY 边)。两种检索：Global Com；代价与边界：预处理链条长(实体关系抽取→社区检测→社区摘要), LLM 摘要成本须权衡哪些步骤交给 LLM；固定版本知识库才划算, 高频变动语料的图重建昂贵。与 §r845A RRF(两路检索融合)、§r858B cross-encoder｜见 meta/knowledge-governance/references/r871C_GraphRAG图检索增强.md；来源：arXiv:2404.16130 GraphRAG 原论文 PDF(From Local to Global/社区摘要/map-reduce/LLM-as-judge) + graphrag.com Global Community Summary Retriever(默认全取摘要/Leiden/DRIFT) + graphrag.com lexical graph(节点边类型) + graphrag.homes(五阶段流水线) + ima.qq.com GraphRAG 生态中文（WebSearch 2026-12-01 全文逐字）。
- ｜2026-12-16｜meta/knowledge-governance（r1383）｜TextRank（Mihalcea&Tarau EMNLP2004）把 PageRank 搬到词共现图：节点=名词/动词实词、边=共现窗口(2–5词)同现带次数权重，WS(V_i)=(1−d)+d·Σ[w_ji/Σw_jk]·WS(V_j)，d≈0.85迭代收敛；★vs TF-IDF 只需单篇文档内部共现、无需跨文档语料算IDF，单文档无标注场景可用｜ACL Anthology W04-4046原文+百度百科+JavaTPoint/GeeksforGeeks逐字；落 KB r1383 + SKILL.md bump1.125.1
- ｜2026-12-16｜meta/knowledge-governance（r1383）｜★一词图两用：关键词抽取=词节点共现图取Top-N；句子抽取式摘要=句子节点按词重叠/余弦连边同样迭代排序，★摘要句按原文顺序输出而非得分顺序（得分只决定选哪些句，顺序遵原文保连贯）；与 GraphRAG(r871C) 同源图算法用途正交——GraphRAG节点是实体/团簇做全局问答，TextRank节点是词做关键词/摘要｜同上；落 KB r1383 独点2
- ｜2026-12-16｜meta/knowledge-governance（r1383）｜边界：中文需先分词（分错词共现边失真）、图+迭代比TF-IDF慢、纯共现无语义（同义异形词不共现需先归一）；关键词只能抽文中原词（抽取式）不能生成文中没有的概括词；选型=无标注单文档要可解释→TextRank / 大规模有语料要快→TF-IDF / 要语义泛化→KeyBERT，三者不可混报分数。判重：TextRank/RAKE/KeyBERT/关键词抽取全库0命中。｜同上；落 KB r1383 独点3
- ｜2026-12-16｜research/local-semantic-search（r1385B）｜LSA=SVD+整套流程非SVD同义词：Deerwester1990对term×doc矩阵SVD得约100正交因子线性组合近似，文档=因子权重向量、查询=伪文档向量按余弦返回；semantic structure原文仅指词共现相关结构非语义本体；局限=SVD隐含高斯假设与词频非负计数不匹配、因子可正可负无概率解释、一词多义无解(一词一点)、K难选、新文档folding-in。｜JASIS1990全文CORE+GM-RKB逐字；落 SKILL §r1385B → 1.9.0
- ｜2026-12-16｜research/local-semantic-search（r1385B）｜LDA=三层贝叶斯生成模型(Blei/Ng/Jordan2003 JMLR)：α/β语料层、θ_d文档层、z/w词层，θ~Dir(α)、每词先取主题z_n再取词；★vs两层聚类=文档内重复抽主题故可属多主题；词袋=可交换性(de Finetti:可交换≠iid是潜在参数条件下iid)；原文变分+EM，pLSI两病(参数随语料线性增长过拟合/无法给新文档概率)由Dirichlet先验解决；★Gibbs采样是Griffiths&Steyvers2004 PNAS路线非原文。｜JMLR原文PDF+PNAS2004逐字；落 §r1385B 独点2
- ｜2026-12-16｜research/local-semantic-search（r1385B）｜★LSA实值正交向量(可负/无概率/一词多义无解) vs LDA非负概率分布(主题出top词可标注/天然多义/可推新文档)；LDA关键词三法=P(w|主题)top-N / P(主题|文档)占优主题代表词 / 主题相似度排序(θ_d×φ_k两层乘积)；局限=偏宽泛话题化需足量语料短文本稀疏。★选型:主题模型管文档聚类/主题标签/语义检索，关键词用LDA主题词+TF-IDF/TextRank混合不单用LDA；落库存θ_d稀疏主题分布，词级召回留BM25/嵌入兜底，★LSA因子向量不可当主题比例。判重:全库0命中。｜Blei&Lafferty2009综述+Dredze IUI08+腾讯云/郭震AI逐字；落 §r1385B 独点3
- ｜2026-12-17｜research/local-semantic-search（r1408B）｜word2vec(Mikolov2013)CBOW(上下文求和→中心词,快)与Skip-gram(中心→窗口上下文,稀有词/语义类比强)方向相反非档位；负采样(采样K个负词变K分类二元交叉熵,K=5-20)与层次softmax(按词频Huffman树)是把|V|分类降到常数/log的两条独立近似；复杂度Q_NNLM=ND+ND·H+HV/Q_CBOW=ND+Dlog2V/Q_SG=C(D+Dlog2V)=用数据规模补模型容量。｜D2L/OpenDeepWiki+百度智能云+广工讲义+腾讯云Mikolov三作+papernotes逐字；落 SKILL §r1408B→1.10.0 + refs/r1408B_word2vec词嵌入.md
- ｜2026-12-17｜research/local-semantic-search（r1408B）｜GloVe(Pennington2014)对共现x_ij取对数免softmax+双偏置+权重函数抑稀有共现+距离权重1/d；FastText字符n-gram解OOV。★三者皆静态一词多义无解→BERT/ELMo切入点，中文须先分词。与r1385B LSA(count-based SVD)/LDA(贝叶斯主题)分工：word2vec predict-based、GloVe全局+局部、LSA全局SVD。判重全库0命中(负采样6命中均分词器语境)。｜X-MOL+D2L逐字；落 §r1408B 独点3

- ｜2026-12-18｜research/local-semantic-search（r1411A）｜HNSW=分层 NSW：点按 p≈1/e 指数分层，L0 全量短边/上层稀疏长边当高速路；查询自顶层入口 ef=1 贪婪下降、L0 用 efSearch 束搜索，总体访 O(log N)。不做空间切分只维护邻居关系，小世界性质在任何维度成立——这是高维不失效根因，代价建图 O(N log N)。｜Milvus HNSW Explorer+apxml internals+lakehouse-wiki+软件学报综述；落 SKILL §r1411A→1.11.0 + refs/r1411A_ANN向量索引.md
- ｜2026-12-18｜research/local-semantic-search（r1411A）｜★三旋钮 M/L0 每节点双向连接(常5–100)·efConstruction 建图候选(构建期)·efSearch 查询堆(查询期，须≥k)；邻居选择用启发式(候选比已选邻居更近待插点才连，MRNG/τ-MG 同源)避免近邻挤同方向，非简单取 M 最近邻。判据：efSearch 必≥k、须看召回-延迟曲线。｜同上；落 §r1411A 独点2
- ｜2026-12-18｜research/local-semantic-search（r1411A）｜PQ/IVF 是与 HNSW 正交的另一族：PQ 切 m 子空间各训码本、向量编码成 m 个质心ID(256维float32 1024B→8B≈128×)，ADC 只量化库向量查表累加；IVF 粗量化分桶只搜 nprobe 桶(nlist≈√N，nprobe=nlist 即暴力)；IVFADC 对残差 r(y)=y−q_c(y) 再 PQ。★报压缩比须同时报召回掉点(同 r1227A-3)；可叠 HNSW_PQ/IVF_PQ。｜华为云/阿里云 PQ 论文阅读+墨天轮 IVFADC+ICCV2015 PQTable；落 §r1411A 独点3
- ｜2026-12-18｜research/local-semantic-search（r1414B）｜NMF(Lee&Seung Nature1999/NIPS2001)解 V≈WH(V 非负)：禁减法⇒W 列成可解释「部件」(人脸=眼/鼻/嘴基)、H 是每样本部件份额；SVD 基约32%为负拿不出此解释。前提数据非负(TF-IDF/像素/光谱/幅度谱)，中心化实数须平移但破坏解释(PCA 才直接用)。主题落点：文档-词 TF-IDF 上 W 列=主题词分布、H=文档-主题份额，是 LDA 的确定性更简单替代(无生成故事、量是重构系数非概率)。判据：非负+可解释加法选 NMF、任意实数+主方差选 PCA。｜Lee&Seung 原论文+TU Dortmund 课件+百度智能云+GitHub nmf-forge 32.4%负实测；落 SKILL §r1414B→1.12.0 + refs/r1414B_NMF非负矩阵分解.md
- ｜2026-12-18｜research/local-semantic-search（r1414B）｜NMF 两损失+乘法更新：Frobenius ‖V−WH‖_F²→H_kj←H_kj(WᵀV)_kj/(WᵀWH)_kj、W_ik←W_ik(VHᵀ)_ik/(WHHᵀ)_ik；KL/散度 D(V‖WH)→对应两式；β-散度统一族(β=2 Euclid/1 KL/0 Itakura-Saito 音频)。Lee&Seung2001 证目标单调不增、本质 MM(辅助 G≥F 最小化得闭式解即上式)非启发式；目标非凸但双凸⇒局部极小/初始化敏感⇒多次重启或 NNDSVD 播种。判据：乘法步长保非负免调参，但须报收敛慢+零锁死(归零救不回、初始化严格正)，工程有 HALS/投影梯度 ALS 更快变体。｜Columbia COMS4772 讲义 MM 分解+R 包 NMF 官方 eps 稳定+周舒畅第13章；落 §r1414B 独点2
- ｜2026-12-18｜research/local-semantic-search（r1414B）｜NMF 解不唯一(任意可逆 A 使(WA,A⁻¹H)≥0 即等价、精确 X=WH 也不唯一)⇒无约束「主题是什么」无唯一答案；稀疏 NMF 加 ℓ1 钉住解、提升可解释；separability 假设(Donoho-Stodden2003/Arora2012 W 含正定对角子矩阵)给唯一性理论保证非默认成立。谱系 pLSA 任一 ML 解=KL-NMF 解(Gaussier2005)、LDA 加 Dirichlet 先验⇒LSA(SVD)→pLSA→LDA 与 NMF(KL)是线性代数 vs 概率生成两支，与 r1385B 分工。判据：报「NMF 替代 LDA」须带无概率语义+解不唯一+靠稀疏/NNDSVD 稳定三边界。｜TU Dortmund pLSA=NMF 谱系+Columbia separability+MetricGate；落 §r1414B 独点3
- ｜2026-12-19｜writing/aigc-reduce · writing/thesis-logic · writing/academic-deai-polish｜GitHub 大搜去AI味/论文逻辑后落地：① 禁 AI 全量重写（全量重写＝叠 AI 指纹）+ 修改率>40% 是作者经验非硬目标、语体优先 + 句子级重构/确定性替换；② 逻辑复杂度四查（段内论证链不得插图表引述、并列悬空、对比维度一致、先总后分骨架禁写）；③ 配额式硬约束（AI高频词每段≤2、段末套句全文≤1、三元并列每段≤1、理论起笔段≤20%、正文加粗≤5、泛化结尾/模糊归因 0）+ 噪声预算每千字 2–3 处；④ 句长 CV<0.40 提示均匀（目标 0.45）+ 双侧阈值 p10–p95 勿过清洁。均标「上游经验未复现」。｜2026-12-19 实拉 xiaofenggan01/aigc-reduce 902★ MIT + YongxuJin/graduate-skills 3★ MIT + DawnJson/zh-paper-polish CC-BY-NC-SA + redbaronyyyyy-eng/humanizer-zh-academic 422★ MIT；落 academic-deai-polish 2.2.0 §2026-12-19 增补
- ｜2026-12-20｜meta/knowledge-governance（r1489）｜BM25(Okapi Best Matching25第25次迭代,Robertson/Walker CIIR 1990s)是零训练词项检索打分、Lucene/ES/Solr基石、RAG第一阶段基线；公式=Σ IDF(t)·f(k1+1)/[f+k1(1−b+b·|d|/avgdl)]｜证据：KI refs/r1489*
- ｜2026-12-20｜meta/knowledge-governance（r1489）｜三旋钮k1词项饱和(1.2-2.0)/b长度归一化(默认0.75)/avgdl；饱和因子渐近k1+1使第10次词频边际远小于第3次；Robertson-Sparck Jones IDF=log((N−DF+.5)/(DF+.5)+1)恒非负｜证据：KI refs/r1489*
- ｜2026-12-20｜meta/knowledge-governance（r1489）｜vs TF-IDF三改进=饱和+长度归一+可调；新闻k1=1.5/b=.75、法律k1=1.2/b=.3；BM25+加delta下限修超长文档惩罚；局限=词汇鸿沟与无语义理解；与r1383 TextRank/r1385B LSA/HNSW/重排分工｜证据：KI refs/r1489*
- ｜2026-12-23｜research/local-semantic-search v1.15.0（r1570A）｜倒排索引 posting list 有序存储，skip pointer 让两表求交时跳过不可能相交的文档段，降低比较次数｜证据：https://www.comp.nus.edu.sg/~kanmy/courses/3245_2015/w3.pdf 等 3 独立域；落 §r1570A 独点1
- ｜2026-12-23｜research/local-semantic-search v1.15.0（r1570A）｜跳跃间隔是索引体积与查询速度的权衡（常取 √L 量级），过密膨胀索引、过稀疏退化近线性扫描｜证据：https://www.comp.nus.edu.sg/~kanmy/courses/3245_2015/w3.pdf 等 3 独立域；落 §r1570A 独点2
- ｜2026-12-23｜research/local-semantic-search v1.15.0（r1570A）｜短表与高选择性查询使用该优化得不偿失；与 WAND/MAXSCORE 上界剪枝属不同机制，勿混为一谈｜证据：https://www.comp.nus.edu.sg/~kanmy/courses/3245_2015/w3.pdf 等 3 独立域；落 §r1570A 独点3
- ｜2026-12-23｜research/local-semantic-search v1.15.0（r1583B）｜布隆过滤器以位数组＋k 哈希做成员测试：无假阴性、有可控假阳性，查询与插入 O(k)｜证据：https://www.wikiwand.com/zh/articles/Bloom_filter 等 4 独立域；落 §r1583B 独点1
- ｜2026-12-23｜research/local-semantic-search v1.15.0（r1583B）｜最优 k=(m/n)ln2 使误判率约 0.6185^(m/n)，每元素约 10 bit 得 ~1% 假阳性；参数须按预期 n 与可接受误判率反算｜证据：https://www.wikiwand.com/zh/articles/Bloom_filter 等 4 独立域；落 §r1583B 独点2
- ｜2026-12-23｜research/local-semantic-search v1.15.0（r1583B）｜标准布隆不可删除（位共享），需删除改用计数布隆/布谷鸟；查询结果只能作前置剪枝，不能当精确证据｜证据：https://www.wikiwand.com/zh/articles/Bloom_filter 等 4 独立域；落 §r1583B 独点3
- ｜2026-12-23｜research/local-semantic-search v1.15.0（r1596C）｜TOON 以单次表头＋行值表达同构对象数组，削减重复键名带来的 token 开销｜证据：https://toonformat.dev/ 等 3 独立域；落 §r1596C 独点1
- ｜2026-12-23｜research/local-semantic-search v1.15.0（r1596C）｜收益依赖同构、扁平、字段多且行数多的结构；深嵌套、稀疏或异构数组下压缩优势消失｜证据：https://toonformat.dev/ 等 3 独立域；落 §r1596C 独点2
- ｜2026-12-23｜research/local-semantic-search v1.15.0（r1596C）｜采用前须同题对照解析准确率与下游结果，并保留 JSON 回退，禁止只看 token 节省率｜证据：https://toonformat.dev/ 等 3 独立域；落 §r1596C 独点3
- ｜2026-12-27｜engineering/wb-skill-authoring v1.544.1（r1631）｜prompt 去重：先 normalizeContent（去 ${} 变量、[] <> 占位符、标点，小写，压空白）→ 0.6×词级 Jaccard + 0.4×字符 trigram Jaccard，默认阈值 0.85；指纹=归一后前 500 字符；不先归一换变量名就判不重｜证据：f/prompts.chat packages/prompts.chat/src/similarity/index.ts sha 505e44f0；落 §r1631 独点3
- ｜2026-12-28｜writing/career-ops-resume v1.1.0（2026-12-28 增补）｜career-ops「怎么用」两条路线：路线A零安装（豆包贴 JD＋固定提示词：硬红线→A–F→10 维加权→<4.0 劝退）与路线B完整版（career-ops-china：Node18+Claude Code、npm install→playwright chromium→复制 profile.example.yml 与 portals-china.example.yml→claude 说「帮我配置 career-ops-china」→贴 JD 或 /career-ops inbox）；红线：不代提交、cv.md 唯一事实源禁新增事实、隐私 gitignore、740/68/12/1 是作者数字｜证据：github career-ops-hq/career-ops README（87,784 star/15,998 fork/MIT 2026-12-28 实查）＋本机 repos/career-ops-china docs/SETUP.zh.md 与 docs/MODES.md 实读；落 SKILL.md §怎么用
- ｜2026-12-28｜wb-skill-authoring｜V2 毕业判据在 fresh clone 必须可复现：v2_milestone_status 缺失 experiments.jsonl 时回退读已提交 proposals/*/metrics.json 的 experiment_summary，仍按 ts、holdout 去重与失败重置判连续 3 次｜_tools/eval/rsi_eval.py（r1637 后修复）
- ｜2027-01-02｜distill-cat｜人物→Persona Skill 蒸馏骨架（Distilly，原同事 Skill）：四家族（owner/colleague/relationship/celebrity）× 双轨（Work Skill + Persona）；Persona 六层=Layer 0 核心人格（最高优先，标签翻成「情景→动作」禁形容词）→ 身份 → 表达风格（五场景原话）→ 决策判断 → 人际行为 → 边界雷区 → Correction Log；手填标签>文件分析；素材不足要标注；增量只加不覆盖、冲突报人裁；对话纠错写 {scene,wrong,correct}（≤50 条、语义合并、最近优先）；只走 skill_writer.py；凭据不过对话。｜distill-cat references/2027-01-02_人物蒸馏PersonaSkill_Distilly_双轨六层与纠错层.md §一/§二/§四（抖音 7724898181784036971 520s ASR + GitHub titanwings/distilly prompts 实拉，2027-01-02）
- ｜2027-01-02｜engineering/data-insight-analysis｜技能 description 承诺的输入格式若无正文受理分支与规范化脚本，遇该格式会退化为肉眼解析；修复时若补正文触发 24000 B 预加载预算门禁，应优先把 KB 已有全文的重复长段替换成指针（零信息损失且不引入逐行重复），并用测试断言预算与 KB 全文留存。｜engineering/data-insight-analysis/SKILL.md 1.2.8（22630 B）+ scripts/json_profile.py + scripts/test_json_profile.py（6 项离线断言）
