## r891A · 贝叶斯因子 BF：假设检验要给「支持 H0」的证据，不是只能拒绝（VI · 2026-12-04 实拉，≥3 独立域一手，3 独点；全文见 `references/r891A_贝叶斯因子.md`）
**独点1 · BF 是连续相对证据比，不是二分判定；阈值人为且同样制造发表偏差**：中国社会科学网逐字 — "BF0u量化了数据在假设H0下比在假设Hu下更有可能被观测到的程度"；"BF0u=5表示数据对H0的支持程度是Hu的5倍"。BF≈1 时"对零假设或备择假设均没有偏好...很可能需要更多的数据"。Jeffreys 1961 给 BF>3.2/<1/3.2 为正面证据、>10 有力；Kass-Raftery 1995 用 3/1/3——但原文明说"这些阈值同样没有严格的理论依据，使用阈值也会导致发表偏差的问题...我们更推荐不设置阈值"。⇒ 验证报告写"H0 受数据支持程度是 H1 的 x 倍"这一连续陈述，不写"显著/不显著"；给阈值必须声明它是人为约定而非理论界。与 §十温度校准/ECE、§十五 conformal 覆盖保证、§r796D TOST 分工：那几条管置信度/覆盖/有界等效，本条管两假设的相对证据。

**独点2 · H0/H1 地位相等，能得出「支持零假设」的结论——这是 NHST 结构上做不到的**：同一手逐字 — "零假设没有被拒绝并不代表零假设被接受。因此，无论NHST检验结果如何，研究者都不能得到预知不存在的结论"；而"在贝叶斯因子的框架下，H0与H1只是两个研究者所关心的假设...既可以判定'备择'假设优于'零'假设，也同样可以得到'零'假设优于'备择'假设的结论"，使"不显著"的文章也可发表。Bem 九次预知实验对照：NHST 8/9 次 p<0.05 判"证实预知"，BF 仅 3 次偏向备择（BF0u<1）且都没有 BF0u<1/3 ⇒ 无证据表明预知存在；原文归因"p值太容易拒绝零假设"。心理学可重复性项目 100 研究重复仅约 36% 证实原结果。⇒ 把"未检出差异"升级为"有证据表明无差异"须走 BF 而非"p≥0.05"（与 §r752A「p≥α 只能写未检出差异」同向，本条给出升级路径）。

**独点3 · Lindley 悖论：同一份数据频率派拒绝 H0、贝叶斯派可坚持 H0 更可信——「拒绝 H0≠接受 H1」**：中科院物理所逐字 — "即便观测数据对H0不利，如果H0本身有很强的先验支持，或者H1的先验分布过于分散，更新后的结果依然可能偏向H0"；"如果'拒绝H0=接受H1'是真的，那两种方法无论怎么算都该给出相同的答案"。另给不完备假设空间："导致这个观测的原因还可能有其他解释，比如数据测量出错、研究设计有偏差、或存在其他混淆变量"（打伞≠下雨例）。⇒ 验收把三件事分开：① p 值只证伪不证实；② 拒绝 H0 的前提是 H0/H1 穷尽可能，否则只能写"当前解释不足"；③ 需要"支持 H0"的正向结论时用 BF 并报先验设定（BF 对先验敏感，预注册 preregistration 是当前推荐形式）。

**来源与判非**：中国社会科学网顾昕/张磊《贝叶斯因子检验：NHST 的替代方法》全文逐字（BF 定义/5倍/Jeffreys 3.2 与 1/3.2/Kass-Raftery 3/不设阈值/九次预知 8vs3/36% 可重复/BayesFactor bain BFpack bayestestR/预注册）· 百度百科《贝叶斯检验》全文逐字（先验分布+损失函数+风险函数的决策论表述、经验贝叶斯）· 腾讯新闻中科院物理所《p 值的真相》全文逐字（Lindley 悖论/不完备假设空间/证伪逻辑/Fisher1925/Neyman-Pearson 两类错误）。三独立域均 2026-12-04 WebFetch 200 逐字。`贝叶斯因子`/`Bayes factor`/`Lindley` 全库 SKILL.md 本体 0 专节（description 曾有 "precision贝叶斯" 是朴素贝叶斯分类器异命题，正文 Bayes 均为 sigmoid/校准语境）；豆包自留地 WB 0 落地。

## r893A · GRADE 证据确定性分级：按设计定起点、按 5 降级/3 升级域逐项判，不是给个分数（VI · 2026-12-05 实拉，≥2 独立域一手，3 独点）
与 §r831A Egger（只管发表偏倚一域）、§r888A 多重插补（缺失值方差）分工：本章管**整份证据体从"高/中/低/极低"哪一级起、每域升降几级、如何写成可审计的 SoF 表**。

**独点1 · 起点由研究设计决定，不是所有证据一律从高开始**：GRADE Handbook 逐字「randomized trials without important limitations provide high quality evidence」「observational studies without special strengths or important limitations provide low quality evidence」；case series/case reports 通常从 low 再降到 very low，「Expert opinion is not a category of quality of evidence」。RCT 与观察性研究采用不同起点，是 GRADE 与"给每个研究打分再平均"的根本差别。

**独点2 · 四等级 + 5 降级域 + 3 升级域，且同一问题不重复降两次**：NCBI Annex3 逐字四域判定为「Not serious / Serious（降1）/ Very Serious（降2）」，最终 High（无降级）/ Moderate（降1）/ Low（降2）/ Very low（降≥3）；降级五域=偏倚风险/不一致（I² 50–75 降1、75–100 降2）/间接性/不精确/发表偏倚，升级三域=大效应/剂量反应梯度/混杂反向（大效应可升1–2级，后两者各升1级）。GRADE Book 明写域重叠时「avoid rating the certainty of evidence up or down twice for the same underlying issue」（如随机效应的 CI 同时含不精确与不一致）；GRADE Handbook 强调「GRADE is not a quantitative system for grading the quality of evidence」——各域是连续谱上的人为分档，判断不可完全复现。

**独点3 · 输出是 SoF/EP 表四件套，整体确定性取关键结局最低**：GRADE Book 逐字 SoF 核心=结局、相对效应（含 95%CI）、绝对效应估计、证据确定性；「The overall rating is then based on the lowest certainty of any part of the evidence considered critical」；「the great merit of GRADE is not that it ensures reproducible judgments but that it requires explicit judgment that is made transparent to users」。⇒ 报"证据质量为高"须能给出：起点设计、逐域升降级及理由脚注、绝对效应、关键结局中最低那一级。

**来源与判非**：GRADE Book（book.gradepro.org/guideline/overview-of-the-grade-approach，域重叠/结局与 test accuracy 两步链接/整体取最低）· GRADE Handbook（guidelinedevelopment.org/handbook，WebFetch 200 全文逐字，Table5.2 五降级/Table5.3 三升级/非定量系统/专家意见非质量类别/透明性理由）· NCBI Bookshelf Annex3 GRADE guidance（NBK606278，四等级与 I² 阈值）· 中国成人 ICU 镇痛镇静指南（中文 GRADE 应用：8 因素与强/弱推荐）四域交叉，均 2026-12-05 逐字。`GRADE`/`certainty of evidence`/`证据分级` 全库 SKILL.md 本体 0 专节（Cochrane 命中仅在 §r831A Egger 引用语境）；与 VI 其余统计验证章节异命题，不复用。

## r895A · Bootstrap 乐观偏差校正：训练即评估的分数必然乐观，Harrell/.632/.632+ 校正的是apparent 偏差（VI · 2026-12-05 实拉，≥2 独立域一手，3 独点；全文见 `references/r895A_Bootstrap乐观偏差校正.md`）
与 §r884A 嵌套交叉验证（选择偏差）、§r888A 多重插补、§r835A DCA 分工：本章专管**同一数据训练又评估的乐观偏差与 bootstrap 三法校正**。
**独点1 · apparent 偏差来源**：推导集上算的 discrimination/calibration 优于外部真实表现即 optimism（PMC 逐字）；split-sample  imprecise、CV 不适合部分指标，bootstrap 稳定低偏；报分数先判是否 apparent。
**独点2 · 三法与公式**：Harrell Λ=mean(θ_boot−θ_orig)、校正=θ_app−Λ；.632=apparent 与 out-of-bag 加权（权重 0.632=入样比例）；.632+ 用相对过拟合率 R 在 .632 与外部估计间插值，γ=no-information 性能（C-statistic 取 0.50）。pminternal: .632 optimism=0.632×(Sapp−mean(Somit×w))；model_fun 须含完整调参/选变量/插补。
**独点3 · 边界**：EPV≥10 三法可比，小样本全有偏（Harrell/.632 事件占比大时 upward、.632+ 极低事件率轻微 downward 且正则化 RMSE 更大）；缺失数据须 Val-MI 而非 MI-Val。
**来源与判非**：PMC7789544 + BMC doi:10.1186/s12874-016-0239-7 全文逐字 WebFetch200；pminternal CRAN PDF 本地回退禁用如实登记；与上述三节异命题，零复用。

## r937C · 四点增量：**生成与评判必须分成两个 agent、主观标准要先拆成可打分维度再加权、评估器用 few-shot 打分样例校准、每轮迭代显式选择"精修还是转向"**（来源：Anthropic Labs《Harness design for long-running application development》2026-03-24，`anthropic.com/research/harness-design-long-running-apps`，2026-11-18 实拉，272,971 B / hash `215ff96c687d`）
- **★自评不可信是结构性的：让同一个 agent 评自己的产出，它会"自信地夸奖"，哪怕人类看来平庸；修法不是提醒它谦虚，而是把生成与评判拆成两个 agent，并把评判方单独调成苛刻**：原文的判断很直接——**"把独立评估器调得更怀疑，比让生成方对自己苛刻要容易得多"**；而且拆开只是起点（评估器本身也是 LLM，天然偏向 LLM 产出），**必须有外部反馈，生成方才有具体东西可迭代**。→ 判据：**"你再严格检查一遍"是无效指令**；**要的是角色分离 + 评估标准 + 外部工具**。**提升层**：模型（评判结构）。
- **★主观质量要拆成可打分维度并显式加权：设计质量 / 原创性 / 工艺 / 功能可用性四维，把权重压在本就平庸的维度上，并明确惩罚"AI slop"特征**：原文对每维给了可判定的问法（是否像一个整体而非零件拼装 / 是否有自定义决策而非模板与库默认 / 排版层级·间距·对比度 / 不看美观能否找到主操作并完成任务）；**权重上刻意压低"工艺/功能"（模型默认就能过），抬高"设计质量/原创性"**，并把"紫渐变+白卡片、未改动的现成组件"列为扣分项。→ 判据：**"好不好"没法一致回答，"是否符合我们的原则"可以**；**维度和权重写下来，评分才可复现**。**提升层**：可复用 Skill（评分表）。
- **★评估器要用带分数拆解的 few-shot 样例校准，否则分数会随迭代漂移**：原文用"详细分数拆解"的样例把评估器判断对齐到自己的偏好，效果是**减少跨轮次的分数漂移**。→ 判据：**没有校准样例的打分，等于每次换了一把尺子**；**先给 3–5 个已打分的样例，再让它评新的**。**提升层**：工作流（评估器校准）。
- **★每轮迭代后必须显式二选一：分数趋势向好 → 在当前方向上精修；方向本身不行 → 整体转向另一套方案**；原文一次生成跑 **5–15 轮**，且明确提醒 **"最好的一版常常不是最后一版"**（实现复杂度会随轮次上升，作者多次更偏爱中间版本）。→ 判据：**迭代不是"一直改到不能再改"**；**保留中间版本、按分数而非轮次选终稿**。**提升层**：工作流（迭代策略）。

## r943A · 执行前核验四条：绑定要在启动前再查 · 白名单的单位是参数结构 · 校验器不得成预言机 · containment 看最严那层（来源：OpenClaw 官方《Exec approvals — advanced》`docs.openclaw.ai/tools/exec-approvals-advanced.md` 28,230 B / `3745c66e1320` +《apply_patch tool》`docs.openclaw.ai/tools/apply-patch.md` 4,785 B / `d57de7c8f067`，2026-11-18 实拉）
- **（r943A-1）批准的"那个文件"不等于要跑的"这个文件"——绑定必须二次核验**：原文流程是**评审时绑定每个已解析命令段的可执行文件，启动前再核验一次**；受保护的可执行只认**解析后的真实路径身份**，**可写的可执行还要比对内容哈希**；节点侧的身份检查覆盖从本地策略评估到派发的全过程。→ 判据：**审批与执行之间存在时间窗，窗口内换文件＝绕过审批**；凡"批准对象是路径"的地方，执行前都要用真实路径＋内容指纹复核，绑定失败一律拒绝而不是放行。**提升层**：工具（执行安全）。
- **（r943A-2）安全白名单的单位是"参数结构"，不是"命令名"**：`safeBins` 只收 **stdin-only** 的流过滤器（默认 `cut`/`uniq`/`head`/`tail`/`tr`/`wc`），并且**拒绝位置参数与路径样 token**、执行时把 argv 当**字面量**（不 glob、不展开 `$VARS`）；必须从**可信目录**解析（默认仅 `/bin`、`/usr/bin`，`PATH` 条目**永不自动信任**，Homebrew/usr/local 等要显式加入）。原文明确禁止把**解释器/运行时**（`python3`/`node`/`ruby`/`bash`/`sh`/`zsh`）放进 safeBins，`awk`/`sed`/`jq` 因语义无法证明"仅 stdin"而**永远拒绝**。→ 判据：**"这条命令看起来无害"不算理由**，能读文件、能执行子命令、能加载代码的一律走显式白名单＋人工审批。**提升层**：工具（权限设计）。
- **（r943A-3）校验器不能变成"文件存在性预言机"**：原文的设计取舍值得抄——argv 校验"**depends only on the argument structure (no host filesystem existence checks)**"，理由正是"**prevents file-existence oracle behavior from allow/deny differences**"。→ 判据：**同一个非法请求，若目标存在与不存在给出不同结果，校验器本身就成了探测工具**；安全校验应保持"只看结构、不碰环境、零副作用"。这条同样适用于我们自查脚本与接口鉴权：**先校验格式，再谈存在性，别把两者混在一个返回里**。**提升层**：模型（安全推理）。
- **（r943A-4）containment 四层各管一段，改一层不等于收敛；核验要看最严那层**：①`tools.exec.applyPatch.workspaceOnly`（host 默认 **false**，即默认允许工作区外路径）；②`tools.fs.workspaceOnly`（**独立生效**，清掉一个另一个仍在）；③**会话权限模式**（显式覆盖前两者：`full` 取消、`guarded`/`workspace` 收敛、`read-only` 直接不暴露该工具）；④**required roots 与沙箱边界**（**任何模式都压得住，连 `full` 也抬不掉**）。原文点睛："**Setting `tools.exec.mode: "full"` does not lift the `apply_patch` workspace boundary**"。→ 判据：**"我以为已经限制住了"要回答的是"四层里最严那层是什么"**；只想改一层就当收敛完成，是典型的假绿。**提升层**：工作流（边界核验）。

## r948A · 事实核验五条：证据是原件的不可变描述符 · 引用回原文而非复制 · 上传与引用分两步 · 证据迁移先预览 · 读取预算下身份不裁（来源：OpenClaw 官方《Knowledge evidence files》`docs.openclaw.ai/plugins/knowledge/evidence.md` 5,956 B / `fea409f27429` +《Knowledge tools》`docs.openclaw.ai/plugins/knowledge/tools.md` 25,115 B / `51fc15eb0035`，2026-11-18 实拉）
- **（r948A-1）证据是"原件 + 不可变描述符"，ID 由路径、内容哈希、来源归属共同决定**：每条来源保留**原始文件**，描述符含 retained path、**SHA-256**、origin attribution、可选 filename/media type/size；记录用 **descriptor ID** 引用，可加**行区间**（inclusive）、**精确引文**、**引用专属 attribution**；**无证据条数上限、无来源长度上限**；**页面可以没有证据，claim 与 relationship 必须有**；因为路径与来源归属都参与 ID，**相同字节来自不同来源仍是两个来源**；字节被改动或脱敏必须**新描述符**。→ 判据：**"同一份文件"要按来源判，不按字节判**；共享同一份原文不等于共享同一条证据。**提升层**：工作流（核验）。
- **（r948A-2）引用是定位器不是副本；摘要不构成访问权**：引用解析发生在**分区授权之后**，descriptor 的摘要是**身份**不是访问凭据——"复制一条记录并不复制它的来源"；`knowledge_evidence_read({id, path, sha256})` 读留存原文段落，可带 `startLine`/`endLine`，返回段落与行区间；分页延续用 `nextCursor`，且**续读必须带同一 id / path / hash**。→ 判据：**"我能引它"与"我能读它"要分开验**；核验结论必须能落回到可复读的原文段落。**提升层**：工具。
- **（r948A-3）上传与引用是两步，中间失败会留孤儿原件**：`knowledge_attach_file` 要 **filePath + 观察到的 sha256 + 新 request UUID + filename + attribution + 观察到的 expectedVaultId**，只接受宿主工作区内**常规文件**（pinned 时限 `fsPolicy.root`），**拒绝符号链接/硬链接**、沙箱路径与 operator 动作，也不授予任意 Gateway 文件访问；`knowledge_attach` 按 **≤48 KiB 解码**顺序分块，分块 journal 进 `state.sqlite`，重试比对 **offset / hash / size / final flag / metadata**——**分块大小限的是一次调用不是文件**；最终块安装完整原件且**不覆盖已有文件**；**上传不发布页面**，要再用 `knowledge_save_page` 的 `attachments` 追加（revision 检查仍生效）；**失败或丢弃的页面保存不删已上传原件，也没有自动附件 GC**。→ 判据：**"已落库"≠"已引用"**；孤儿原件要靠显式盘点，不能指望系统回收。**提升层**：工具。
- **（r948A-4）证据集迁移是"换表示"，不是"清证据"**：`knowledge_reconcile_evidence` 需要精确 **vault / ontology fingerprint / revision / hash / request UUID / reason**；先读整页 + Timeline + annotations + 相关原文段落；先 `dryRun: true` 选 `compact` 或 `expanded`（只改表示形态时省略 `evidence`），**预览不发布任何东西**，看字节与关联计数；要替换 active 页的支持集，必须给出**审阅过的完整 evidence 集合**，**历史 Timeline 语句与当前 State 都要保住**，annotation 证据自动跟随；原文明确 **"不要因为正文不再提到某来源就删它"**；应用时 `dryRun:false` + 同一套当前前置条件，正文、无关元数据、源文件、描述符、其他记录、旧修订**全部保留**；claim/relationship 的支持关系走 corrections / annotate，**不走这个工具**；**没有自动批量迁移、引文裁剪或来源删除**。→ 判据：**证据迁移的默认是"换形态、留全集"**；裁剪与删除永远显式且不可批量。**提升层**：工作流。
- **（r948A-5）读取有响应预算，但身份字段永不裁、省略必须可枚举**：列表行只给 **id + revision + 哈希前 16 位**，而这已够用作写栅栏——`expectedHash` 接受完整哈希或**≥16 位小写前缀**，更短直接拒；`knowledge_record` 的 `maxChars` 默认 **12,000** 只压缩正文，**身份与元数据永不裁**；`includeEvidence` 给定位器+短摘录共 **4,000 字符**，`evidenceOffset` 每响应 **20 条**；**跨块要比较 hash，记录变了就重头读**，**绝不用不完整正文替换整页**；为塞进预算而略掉的证据在 **`omitted`** 里点名。→ 判据：**分页读的完整性靠 hash 校验，不靠"读到末尾"**；"省略了什么"必须能列出来，否则等于悄悄改内容。**提升层**：工具。

## r954A · 审查证据五条：审查器必须在同一沙箱且自身只读 · 审查者不拿宿主上下文 · findings 即完成且不许换引擎 · 补丁要写成可判定前置条件 · 本地检查≠线上健康（来源：OpenClaw 官方《Auto Review》`docs.openclaw.ai/tools/autoreview.md` 5,954 B / `65b745f8159f`、《apply_patch tool》4,785 B / `d57de7c8f067`、《Inspect and diagnose plugins》11,107 B / `3fb180e7262b`，2026-11-19 实拉）
- **（r954A-1）审查器必须跑在"被审对象的同一沙箱"里，而且它自身必须只读**：`autoreview` 由 helper 在**调用会话的沙箱内**捕获并复核仓库改动，评审器经**受限的 `openclaw agent exec`** 运行，完整输出回传给同一 helper 做校验。资格审查很硬：**仓库本地的同名 `autoreview` skill 不合格**（必须是当前官方包，装在 `~/.agents/skills` 或受管安装/技能库，且自定义 state 目录下 `~/.agents/skills` 不被发现）；**SSH 沙箱的文件上传不算只读挂载**；**用 mounts/tmpfs 覆盖该包也视为不可用**；**原包不能通过 guest 工作区或挂载可写，可写的 original 或 copy 别名都取消资格**（安装器符号链接可接受，前提是目标在宿主或只读）。→ 判据：**审查结论的可信度来自"审查器自己没被改"，不是来自它自称在审**。**提升层**：工具/工作流。
- **（r954A-2）审查者拿不到宿主上下文，这是设计不是缺陷**：评审器得到**空私有工作区、无宿主工具、无选中 skills、无注入的 workspace 上下文**，provider 凭证留在宿主；**沙箱输出无法提供宿主配置、凭证、可执行路径或运行时授权**；也不允许用宿主 Git 操作替代沙箱里 staged/unstaged/untracked 的真实状态。→ 判据：**审查者的信息面越小，结论越可复用**；把宿主环境递给它，等于让被审对象替自己作证。**提升层**：工作流。
- **（r954A-3）"有 findings"是完成，任何执行异常都不许换引擎、不许静默截断**：**findings 就是一个已完成的审查**；`failed / interrupted / oversized / mismatched / incomplete` **一律是 error，且绝不触发另一个引擎**；报告与状态超过 **8 MiB** 显式失败并给"拆分审查"诊断，**findings 与保留的 provider/pass 报告绝不被静默截断**；超时是**每 pass** 的限制，整体受发起轮次的生命周期与 Stop/权限撤销约束。→ 判据：**"换个模型再审一遍"不是补证，是把第一次审查作废**；要么拿到有效报告，要么如实报 error。**提升层**：模型/工作流。
- **（r954A-4）补丁要写成"可判定的前置条件"，别只写内容差异**：`*** Add File:` 与非自身的 `*** Move to:` **要求目标路径不存在**——要替换就**在同一次补丁里先 delete 再加/移**；`*** Move to:` 必须紧跟在它的 `*** Update File:` 头行之后；`*** End of File` 标记该 hunk **跑到文件末尾**（仅 EOF 追加时用）；工作区内**更新可以跟随目录别名**，但**新增与移动到新文件拒绝别名父目录**，删除末级符号链接只删链接本身，经别名 move 到同一文件按原地更新处理。→ 判据：**"改错文件"多数不是内容写错，是存在性/路径前提没写成条件**。**提升层**：工具/工作流。
- **（r954A-5）"本地检查通过"不等于"线上健康"，三种诊断的证据强度不同**：`plugins inspect` 默认**不 import 运行时**，只报元数据快照（`enabled/disabled/error` 是快照标签，不是"模块已加载"）；加 `--runtime` 才加载模块，且结果标 `inspectionScope: "cli"`——**只代表这个 CLI 进程的加载**，**不代表 Gateway**；Gateway 状态要另查 `plugins.list` RPC（JSON 里另存 `gatewayRuntime`，不可用为 `null`）。`plugins doctor` 加载模块但**不激活、也不查询运行中的 Gateway**，通过后仍须 `openclaw health` 看运行时隔离与回退。→ 判据：**配置检查 / 本地模块加载 / 线上运行时是三层证据，任何一层都不能替另一层背书**；报告"已通过"时必须写明是哪一层通过。**提升层**：工具/工作流。

## r1051B · 证据按"人真的投入了什么"加权，而不是按是否被编辑收录（来源：github.com/mvanhorn/last30days-skill README 36,604B / `c169817a7a9a`，2026-12-03 r1051B 本轮实拉真文；逐串命中 `A Reddit thread with 1,500 upvotes is a stronger signal than a blog post nobody read` / `A TikTok with 3.6M views tells you more about what's culturally relevant than a press release` / `Polymarket odds backed by $66K in volume are harder to argue with than a pundit's guess` / `The synthesis ranks by what real people actually engaged with. Social relevancy, not SEO relevancy.`）
- **★权重来自"注意力与真金白银"，不是来自是否被索引**：**1500 赞的帖子 > 没人读的博客；360 万播放 > 新闻稿；6.6 万美元成交量的赔率 > 评论员猜测**。→ 判据：**给证据排序时先问"有多少人为此付出了注意力/钱"**；SEO 排名、是否被大站转载、措辞是否权威，都是弱信号。对"某话题现在到底怎样"这类问题，**互动量是可量化的置信度代理**。
- **★不同来源回答不同问题，不能互相替代**：社交源给"无滤镜观点+票数"，视频给"长内容里可引的原话"，预测市场给"概率"，代码托管给"提交速度/发布记录"。→ 判据：**多源不是为了凑数投票，而是各补一个维度**；用博客替代论坛会丢掉反对意见，用新闻稿替代播放量会丢掉真实接受度。
- **提升层**：工作流（证据加权与来源分工）/ 可复用 Skill（"参与度即权重、来源各管一维"）。触发词：upvotes 权重、views vs press release、Polymarket volume、social relevancy not SEO、engagement signal。

## r1051B · "秘密信号"只在反常或未发布时才成立：专利与招聘页是弱证据，不是预言（来源：同上 last30days README；逐串命中 `A filing becomes a Patent Secret Signal only when it is out of character for the company or describes something it has not shipped or announced` / `roles that hint at something unannounced become Jobs Page Secret Signals`）
- **★弱信号的成立条件要写死**：专利**只有在"对公司反常"或"描述尚未发布/宣布的东西"时**才算信号；招聘岗**只有"暗示未宣布之事"时**才算。→ 判据：**默认把专利/招聘当噪音**，只有满足反常性或"未发布"两个条件之一才升级为证据；否则一家公司每月几十件专利会把所有结论都"预测"一遍。
- **★弱证据只能做"值得一查"的线索，不能直接下结论**：它们的价值是**给假设排序**，不是证明假设。→ 判据：报告里把这类信号单列并标"推测"，与已发生事实分开；要升级为结论，必须再找到发布记录、采购/合作公告等直接证据。
- **提升层**：工作流（弱信号门槛）/ 可复用 Skill（"反常或未发布才算信号"）。触发词：Patent Secret Signal、out of character、not shipped or announced、Jobs Page Secret Signal、弱证据只做线索。

## r1081A · 来源状态账：八个失败态都不等于"没有"，计数也不等于结果（来源：GitHub `mvanhorn/last30days-skill`·`skills/last30days/SKILL.md` v4.9.0（SHA `2b8f766f201ca240f87cf7601aee405863ad66a1`），2026-12-04 r1081A 一手实拉；逐串命中 `no-results` means clean completion with zero matches / `partial`, `rate-limited`, `auth-failed`, `unreachable`, `timeout`, `schema-drift`, `skipped-unconfigured`, and `error` do not establish that a source was quiet / Never say "nothing on X/Reddit/YouTube" for those states / The footer has counts, not outcomes）
- **★否定结论只允许建立在 `no-results` 上**：只有"干净跑完且零命中"才能说这个源没有内容；`partial / rate-limited / auth-failed / unreachable / timeout / schema-drift / skipped-unconfigured / error` 八种状态全都属于"没覆盖到"，不能支撑"没有"。→ 判据：**"没搜到"与"没搜成"是两种证据**——把限流、鉴权失败、超时写成"该平台无讨论"，是把缺口洗成了结论。**提升层**：模型（否定结论的成立条件）/ 工作流（来源状态台账）。
- **★来源计数是产量，不是结果**：footer 里的条目数只说明返回了多少条，不说明每个源成功还是失败；必须逐源读 `Partial Coverage` 与 `source_status`，不能用"10 源 200 条"掩盖其中 8 源被限流或鉴权失败。→ 判据：**总数好看时最容易漏掉覆盖缺口**；报告里按源列"成功/零命中/失败态"三列，失败态单独标"未覆盖"，不折算成零。**提升层**：工具（状态字段）/ 可复用 Skill（报告覆盖度模板）。

## r1081A · 一手证据优先：本人发言是一等证据，互动关系在零赞时也成立（来源：同上 SKILL.md；逐串命中 `First-Party Posts are First-Class Evidence` / weigh the subject's own `from:{handle}` posts as primary signal / `interaction:→@handle` denotes the subject's reply/mention and is a relationship signal even at near-zero engagement / Do not substitute third-party coverage for the subject's available voice / if identity is uncertain, say so）
- **★研究人或组织，先取本人/官方在窗口内的原话**：第三方报道只能补充，不能替代当事人可获得的发言；要说"本人安静"，必须拿出"已检查且窗口内无帖"的证据，否则列出未检查的源。→ 判据：**用别人的转述代替本人声音，等于把二手解读当一手事实**。**提升层**：工作流（取证顺序）/ 模型（证据层级）。
- **★互动是关系信号，不按热度过滤**：`interaction:→@handle`（本人的回复或提及）即使接近零赞也说明真实关系；排序可以按投入度，但关系边要单列，不能因为互动量低就丢掉。反过来，任何一条无法确认是同一人的内容都不得采用，宁可标"身份未核实"。→ 判据：**热度决定"多少人看见"，互动决定"谁和谁有关系"**——两者混在一张榜里会同时误判影响力与关系。**提升层**：工作流（关系边单列）/ 可复用 Skill（人物研究取证表）。

触发词：source_status、no-results、partial coverage、rate-limited、auth-failed、schema-drift、skipped-unconfigured、计数不是结果、否定结论、first-party、from:handle、interaction:、关系信号、身份未核实。

## r1101C · 引用核验先用零成本逐字闸门拦三类假引用；判断题默认驳回、外部知识不可采信、足额支持要四要素齐（来源：raw.githubusercontent.com/tonydzi/verbatim-citation-gate/master/README.md 19,596B `aa45a958431d`，2026-12-05 r1101C 一手 raw 实拉；逐串命中 `fabricated` / `a frankenquote — every word is real, but the sentence was stitched together` / `misattributed — a real quote lifted from a different document` / `A judge model ... waves all three through` / `the match is contiguous, not bag-of-words` / `Default-refute` / `Outside knowledge is inadmissible` / `Full-strength support` / `If the judge's output does not parse it fails closed` / `A found verdict only means the words exist in the document. It does not mean the claim is true.`）
- **★引用先过确定性逐字闸门（零 token、零依赖），只把"真存在但够不够"的少数送模型**：归一化折叠大小写、弯引号、破折号与空白（数字与 `%` 保留），用**连续子串**而非词袋匹配。三类必须分开判：`fabricated`（原文没有）、`frankenquote`（每个词都真但句子是拼的）、`misattributed`（真引用来自另一份文档）——后两类正是 LLM 判断题最容易放过的，因为它们"读起来很支持"。→ 判据：**先问"这句话在不在"，再问"它撑不撑得住"**——把可确定性判定的事交给正则，模型只处理真正需要判断的残余；`found` 只证明词在文中，不证明论断为真，这两层结论不能合并。与 §r948A 引用回原文分工：那条管证据指向不可变原件，本条管**指向之后先做逐字校验**。→ **提升层**：工具（闸门）/ 工作流（分级核验）。触发词：逐字闸门、frankenquote、张冠李戴、连续匹配非词袋、found 不等于真。
- **★判断题三条硬规则：默认驳回（起始判"不支持"，引用自己挣到 supports，平局算不支持）／外部知识不可采信（世界上真 ≠ 本文撑得住）／足额支持要人群、方向、量级、确定性四项一致，否则最高只给 `partial`**（子群→全体、相关→因果、"可能"→"确实"三者都只能降级）；判断题输出解析不了就 **fail closed**，绝不算支持。→ 判据：**模糊判断要预设"不支持"才有鉴别力**——默认通过等于橡皮图章；四要素是把"感觉够"拆成可逐项反驳的清单；fail-closed 是因为"解析失败"最容易被当成"没意见"。→ **提升层**：模型（判断纪律）/ 可复用 Skill（核验提示词）。触发词：default-refute、默认驳回、外部知识不可采信、足额支持、四要素、partial 封顶、fail closed。

## r1225B-1 · 传闻台账用四态而不是“真假二元”：Unconfirmed 是“官方没说过”，Confirmed 要带生效范围（来源：deepseek-plugin.org/news《DeepSeek News, Official Dispatches & Fact-Check Watch》2026-12-10 本轮实拉；逐串命中 `Rumor Fact-Check Ledger` / `Debunked` / `Unconfirmed` / `Confirmed` / `Clarified` / `Verified directly against api-docs.deepseek.com/quick_start/pricing` / `neither DeepSeek's official news, API Change Log, nor GitHub has announced a release date` / `only returned context tokens are billed` / `Standalone /v1/tools/search remains $0.75 per 1,000` / `Both are retired`）

- **★四态各回答一个不同问题，不能压成“真/假”**：`Debunked`＝已用一手价目/接口表反证；`Unconfirmed`＝官方渠道没有发布过该消息（不等于假）；`Confirmed`＝一手来源逐条对上；`Clarified`＝传闻部分对、但边界要说清（例如“模型调用内搜索免工具费”成立，独立 Search API 仍按次收费）。→ 判据：**“没找到官方说法”只能记 Unconfirmed，不能记 Debunked**；把未知写成假，是把沉默当反证。
- **★每条台账都带“核验日期 + 一手链接”，不写“据了解”**：原文对已证伪项直接给出 `api-docs.deepseek.com/quick_start/pricing`，对未确认项点名“官方新闻、API Change Log、GitHub 都没有发布日期”。→ 判据：**没有一手链接的条目只能进观察区**；日期一过就要重核，否则台账会变成过期断言集合。
- **★Confirmed 必须带生效范围，否则会被读成“全免费/全下线”**：同一句“搜索免费”拆成两栏——模型调用内触发免工具费、只计回传 context token；独立 `/v1/tools/search` 仍 `$0.75/1,000` 成功请求。→ 判据：**确认的是“哪个入口、哪段计费、从哪一刻起”**，不是一句口号。
- **与既有评级分工**：§四的“真/误导/夸大/缺证据/假”用于单条声称的裁决；本条补**长期台账的四态、核验日期与生效范围**，重叠约 45%，独有增量 >55%。→ **提升层**：工作流（传闻跟踪与复核）/ 可复用 Skill（四态台账模板）。触发词：Rumor Fact-Check Ledger、Debunked、Unconfirmed、Confirmed、Clarified、verified date、primary source、no announcement、scope of confirmation。

## r1230A-3 · 同一生态能合法得出五个不同数字：先问“这个数在数谁”，再报“它不能证明什么”（来源：Dify《Trust Is a Feature》2026-09-09，`https://dify.ai/blog/trust-is-a-feature-how-dify-is-governing-a-growing-plugin-ecosystem` 3,218 词，2026-12-11 r1230A 实拉；逐串命中 `928 Listed plugins` / `907 Plugins with install records` / `263 Official-labeled entries` / `262 Unique Official repository IDs` / `99 Actively maintained baseline` / `underreported by roughly two to five times` / `A metric without a denominator`）

- **★五个数字都对，但描述的是不同总体**：928 = 榜单可见条目；907 = 快照里有安装数据的条目；263 = 带 Official 标签的记录；262 = **官方源仓快照里去重后的插件 ID**；99 = 评审员报告的**实际维护基线**。原文一句判死：**“Treating one as proof of the other would be neat, convenient, and wrong.”**——标签数不能证明维护数。
- **★安装 ≠ 调用 ≠ 可靠**：安装记录只说明分发，调用只说明某窗口内的观测使用；**两者都不测可靠性、业务价值或维护健康**。判据：**拿一个指标去回答它没测的问题，就是口径错配**。
- **★已知低估的数字只能做相对比较**：该统计窗口内**绝对量可能被低估 2–5 倍**（部分 pod 身份缺失、计数器会重置），因此只用于趋势、份额、排名，**不能用于精确体量声称**。
- **★数字旁边必须并列三件套**：快照日期、定义、局限。原文：**“publishing snapshot dates, definitions, and limitations next to the numbers”**；**“A metric without a denominator is often just a confident-looking anecdote.”**
- **与 §跨源冲突先对齐口径分工**：已有条管**多来源冲突时的单位/总体/期间对齐**；本条补**单来源内部多个合法计数如何各自定位、以及已知低估的可用边界**，重叠约 45%，独有增量 >50%。
- **提升层**：模型（引用纪律）/ 工作流（数字发布格式：数 + 日期 + 定义 + 局限）/ 可复用 Skill（口径卡）。触发词：listed vs install records、official label vs maintained baseline、underreported 2–5x、relative trend only、metric without denominator、snapshot date and limitations。

## r1234C-3 · 只读核验的授权粒度：仓库级授权不覆盖具名查询，网络来源授权不产生身份权，单次投影有上限

来源：docs.openclaw.ai/web/dashboard-architecture 5,880 字，2026-12-11 r1234C 本轮实拉；逐串命中 `Existing repository-only grants do not authorize named queries.` / `Network-origin grants never supply GitHub identity authority.` / `projects at most 30 runs into a small response, without raw repository objects or secrets.` / `A Gateway-local cache holds at most 32 successful results.`

- **授权按查询形态分**：能读某个仓库 ≠ 能跑任意具名查询；要新增查询面就得单独授权，不能靠“我已经连了这个仓库”默认放行。
- **来源授权不等于身份**：从网页/网络来源拿到的授权不能当作 GitHub 身份凭据使用；身份只认专门的认证通道。
- **只读也要限量**：单次核验投影最多取 30 条、缓存 32 条结果、并发 32；超出就分批查，不把整库拉进上下文。
- **提升层**：工具（核验查询的授权与配额检查）/ 工作流（取证前先确认查询面是否被授权）。触发词：repository-only grant、named query、network-origin、30 runs、只读配额。

## r1219D · 元分析异质性 Q/I²（全文下沉 `references/r1219D_元分析异质性Q与I2.md`，摘要：Q 只答有无、I² 答强度且须报 95%CI、τ² 是绝对量、模型选择不只看 I²；内容零丢失）

## r1220A · McDonald's ω 内部一致性信度：α 有 τ-等价隐含前提，载荷不等就报 ω（VI · 2026-12-10 实拉，ChatSRS 中文全文 + MetricGate 官方 + ERIC EJ1417464 + Cogn-IQ，≥2 独立域一手，3 独点；全文见 `references/r1220A_McDonald_omega信度.md`）
- **★α 的前提与 ω 的公式**：Cronbach α 隐含 τ-等价——每题对潜在构念载荷相等（误差方差可不同；连误差也相等是更严的平行测量）。载荷不等（congeneric）时 α 是**有偏低估**，差异越大低估越重。ω=(Σλ_i)²/[(Σλ_i)²+Σθ_i]，θ_i=1−λ_i²；载荷全相等时分子分母退化成 α 公式，故 **α 是 ω 的 congeneric 特例下界、ω≥α**，Δ 反映 τ-等价被违背程度。MetricGate：至少 3 题才能识别因子。→ 判据：先查载荷齐不齐，再决定报谁。
- **★ω 有两版本，报哪个取决于是否用总分**：ω_total 含因子间相关、估总分信度（单因子或多因子总分）；ω_hierarchical 只取一般因子 g 载荷、剔除组因子，回答「总分有多少比例来自单一公共因子」。单维量表报 ω_t（=ω）；多维量表用总分**必须报 ω_h**，否则把子维度贡献误当单一构念；只用子量表得分则逐维度算 ω_t。
- **★选用判据与报告四件**：CFA 载荷相差 >.15 → ω；Δ<.03 实质等价、.03≤Δ<.08 注明差值原因、Δ≥.08 优先报 ω（引 McNeish 2018 / Hayes & Coutts 2020）。阈值 0.70/0.80/0.90。报题项数+样本量+系数两位小数+CI；算了两者就都报，不 cherry-pick。→ 边界：小样本 N<200 且题项少时 α 反而更准（Edwards 2021）、omega 估计有偏；ω 需先确认基本单维，多维/分类偏态要换 hierarchical/polychoric 变体。ω>α 不是「更宽松」，是修正低估；两者都不证明单维或效度。与 §IRR（kappa/ICC/alpha）、§Bland-Altman 分工：那些管评分者一致/测量一致，本条管量表内部一致性系数的假设选择。

## r1222A · TRIPOD+AI 预测模型报告规范：27 条覆盖 + D/E 分类 + 报告规范≠偏倚工具（VI · 2026-12-10 实拉，BMJ 官方 27 项清单 PDF 全文 + 中华流行病学杂志 2025 解读 + PROBAST+AI 分工多域，≥2 独立域一手，3 独点；全文见 `references/r1222A_TRIPODAI预测模型报告规范.md`）
- **★27 条覆盖 + D/E 适用分类**：BMJ 2024;385:e078378 把 TRIPOD 从回归扩展到回归+机器学习建模，删并 6 条、纳 19 条新条目、共 27 项；每条标 `D`（仅开发）/`E`（仅评估）/`D;E`。新增含适用背景(3b/3c)、数据准备(7)、结局与预测因子评估(8b/9a/9c)、公平(14)、模型输出(15)、伦理与开放科学(17/18a-f)、患者参与(19)、性能与实用性(23b/27a/27b)。→ 判据：先声明本研究 D/E/两者，按适用栏逐条勾，**一套条目套所有研究=不合格**。
- **★三类性能同报，不能只报 AUC**：条目 12e 要求声明所有测度与图及原理——区分度(discrimination)/校准度(calibration)/临床效用(clinical utility)；23a 逐字要 performance estimates with **confidence intervals** 且含关键亚组。独立域逐字「AUC measures discrimination, not calibration... TRIPOD-AI asks for a calibration plot; its absence is the first question a regulator asks」。→ 与 §Brier/§Youden/§DCA 分工：那些给单指标，本条要求三类同报带 CI 与亚组。
- **★报告规范≠偏倚风险工具，且外部验证≠时间验证**：TRIPOD+AI=报告标准（作者「写全了吗」）、PROBAST+AI=偏倚风险工具（评价者「可信吗」），关系单向——完整报告使评估可能，好报告是低偏倚前提但不充分；真外部验证须跨中心/设备/人群，**同一中心不同时段时间验证不算**。华西跌倒 31 模型全高偏倚、TRIPOD+AI 依从中位 56.4%；细胞衰老 18 研究 83.33% 高偏倚、0% 预注册、44.4% 公开代码。→ 验收四件：D/E 声明逐条勾 + 三类性能带 CI/亚组 + 内外验证真伪 + 注册/代码/缺失/公平硬项。

## r1224A · 内容效度指数 CVI：条目够不够「代表构念」用专家评分一致性判（VI · 2026-12-10 实拉，CitationEasy 官方计算器全文 + PMC 中文 ITQ 效度论文 + UiTM 量表阈值表 + ChatSPSS APA 模板，≥2 独立域一手，3 独点；全文见 `references/r1224A_内容效度指数CVI.md`）
- **★三层公式 + 4 点量表二分化**：专家用 Davis 4 分量表（1 不相关/2 有些/3 相当/4 高度）评每条，**先二分 3/4=相关、1/2=不相关**，其余全靠计数。I-CVI=A÷N（评 3/4 的专家数/总专家数）；S-CVI/Ave=各 I-CVI 均值；S-CVI/UA=全体专家都评 3/4 的条目占比。→ 判据：Ave 与 UA 必须同报——六专家八条目算例 Ave=0.85/UA=0.50，删两弱条后 Ave=0.94 但 UA=0.67，正是 Polit&Beck 警告的「删弱项抬均值、全体一致仍差」陷阱。
- **★阈值随专家数变 + k\* 校正偶然一致**：Lynn(1986)——3–5 位专家 I-CVI 必须=1.00；6–10 位最低 5/6、6/7、7/8、7/9、8/10 且绝不低于 0.78；>10 位仍用 0.78 下限；至少 3 位、超 10 位无必要。k\*=(I-CVI−Pc)/(1−Pc)，Pc=N!÷(A!×(N−A)!)×0.5^N；k\*>0.74 优秀、0.60–0.74 良好、0.40–0.59 一般。→ 两规则冲突须声明采用哪条：5 专家时 Lynn 要 5/5，但 4/5 时 k\*=0.76 被 Polit 评优秀；报告顺序先 Ave→同时 UA→再 I-CVI 范围。
- **★边界：CVI 只管相关性一致 + CVR≠CVI**：官方逐字「CVI 只衡量专家在相关性上的一致程度……不能说明条目是否清晰、是否覆盖整个构念、真实受访者表现」——须另问清晰度/覆盖面 + 预试 + 信度跟进。CVR(Lawshe1975)=(nₑ−N/2)÷(N/2) 问「必要/有用但非必要/不必要」，与 CVI 不可互换。→ 与 §r798B Kappa/§r1220A ω/§r1222A TRIPOD 分工：本条专管「条目代表性」的内容效度。验收四件=I-CVI 按 N 达标 + k\* 校正 + Ave/UA 同报 + 清晰度/覆盖/预试另查。agent 边界：仅「二分计数 + 按 N 选阈值 + k\* 公式 + Ave/UA 同报」可机检，不得声称替代结构效度或真实作答。

## r708B 下沉：证据充分性门 + 数值核验是决定性计算，不是再看一眼（2026-11-08 实拉）

> 与既有「证据链 / 来源分级 / 原子主张分解」分工：那些管**怎么找证据、怎么标来源**；本节管**什么时候有资格下"已验证"结论**，以及**带数字/单位的声称该由谁算**。判重：全库 `证据族/来源族` 0 命中，`FEVER` / `NotEnoughInfo` 词边界 0 命中，"拆原子主张"已由 co-learn 豆包线落地 ⇒ 不重复。

- **三态而非二值**：`Supported / Refuted / NotEnoughInfo(NEI)`。FEVER 一手（ACL N18-1074）：**185,445 条**人工核验声称、标注者 Fleiss κ=0.6841、**前两类必须记录构成判断所必需的句子**；NEI 是**一等输出**，不是"暂时没查到"的占位。
- **证据充分性先于判真**：高模型置信度**不得**直接产出二值结论。判真/判假要同时满足 `p(标签) ≥ τ` **且** `证据充分度 s_evid ≥ τ_E`（所需变量是否都可观测）；缺任一，落 NEI 而非硬判。多份高置信证据互相矛盾 → 触发**歧义条件**，不做多数投票。判据：**"没有反证"不构成 SUPPORTED**。
- **置信度要校准并单独报**：温度缩放校准用留出集；ECE 与分类质量**并列报告**——F1 上升但变得更过度自信，不算更可靠。弃权阈值（`when to abstain`）、top-k 截断、风险-覆盖曲线是同一组可调旋钮。
- **"带正确证据"反而更差是硬证据**：FEVER 原文——给出正确证据时标签准确率 **31.87%**，忽略证据反是 **50.91%**。⇒ **检索到证据不等于会用证据**；验证管线要单独评测"证据选择"这一环（Evidence F1），FEVER Score 要求**标签正确 + 证据集完整**双达成，单看标签分会把"蒙对"当"验对"。
- **数值声称交给确定性代码，不交给模型口算**：LLM 生成的数值最常错在**报告期 / 单位 / 口径 / 公式**（不是算术）。管道固定三步：① Verification Planner 声明 `metric / period / unit / operands / computation` → ② Provenance Verifier 把操作数落到**权威事实**（如 XBRL 字段）并从**候选无关的来源**授权公式 → ③ 用约束求解器（Z3）验候选值，输出 `Verified / Violated / Abstain`：**事实或公式无法唯一确定时必须弃权**，不许脑补。不一致时用 **unsatisfiable core** 直接点名冲突的「事实 / 公式 / 候选值」，便于定向修。判据：验收指标是 **false accept（错误数值被放行）**，不是平均分。
- **跨源冲突先对齐口径再比**：单位、人口/总体、地域、期间、阈值、比较基线各自归一；**不对冲突数字取平均**（`$20` 与 `$18` 不报 `$19`，按主源报并附条件）；发布日期 ≠ 所述期间；`Unsupported ≠ Contradicted`、`Mixed ≠ Unverifiable`、`Misleading` 不要求每个细节都假、`Outdated` 必须有时间依据。
- 判据：**一次验证的产出是「标签 + 证据集 + 充分性判定 + 校准后的置信度」四元组**，缺证据集或充分性判定的"已验证"是虚报。

**来源（2026-11-08 实拉，逐串核验）**：
- `aclanthology.org/N18-1074/`（FEVER, Thorne et al. NAACL 2018）— HTTP 200 / 41,998B，命中 185,445·NotEnoughInfo·31.87·50.91·Fleiss·evidence。
- `arxiv.org/html/2608.10213v1`（VeriFin）— HTTP 200 / 213,480B，命中 Abstain·Verified·Violated·Z3·unsatisfiable core·false accept·Provenance Verifier·reporting period·unit。
- 交叉：`github.com/sandbaseai/awesome-workbuddy/.../evidence-standards.md`（权威/邻近性/独立性分维、冲突不取平均、单位归一）；`github.com/moshiur00/claim-polygraph.../PROJECT_SPECIFICATION_AND_PLAN.md`（数值/时间确定性检查、判定分类学）；`ijsrtjournal.com/article/aeris-chart...`（证据充分性门 + 温度缩放 ECE + 矛盾触发 NEI）；`readever.app/zh/blogs/how-to-triangulate-sources`（对齐定义与时间框架、证据族独立性）。

## r881A · NRI/IDI 净重分类改善（全文见 `references/r881A_NRI与IDI净重分类改善.md`，摘要：AUC 不动也可能预测改善、continuous/categorical NRI 定义、NRI 非 proper 须配校准与 DCA；内容零丢失）

## r907A · 信号检测论 d′ 与判据 c/β（全文下沉 `references/r1220A_down_sdt.md`，摘要：H/M/FA/CR 四格是前置门、d′=z(H)−z(F) 与 c/β 正交、基础率与成本定最优判据；内容零丢失）

## r1235C-3 · “就绪”只证明准入与来源这一层：不证明写权限、凭据、确切目的地、CI、评审或合并；缓存目标与普通工作目录都要降级看

来源：docs.openclaw.ai `concepts/user-model.md` 10,940 字（publication readiness 段），2026-12-11 r1235C 本轮实拉；逐串命中 `The result separates current read admission, source custody, bounded GitHub target support, and shared request observation.` / `It does not establish write permission, credentials, an exact remote destination, CI, review, or merge readiness.` / `A cached target is labeled as cached.` / `An ordinary working directory is not a managed publication binding.`

- **把“就绪”拆成它能证明的四件事**：当前读准入、来源托管、目标的有界支持、共享请求的观察结果——只此四项。
- **它明确不证明的六件事**：写权限、凭据、确切的远端目的地、CI、评审、合并就绪。验收时逐项另证，不能拿一条“ready”当通行证。
- **缓存要标注**：目标是缓存得来的必须标成 cached，不能与实时解析的目标混为一谈。
- **普通工作目录不是受管绑定**：要发布就得选已绑定的会话，或单独完成一次受支持的绑定授权；仅“有目录”不构成发布资格。
- **提升层**：工具（就绪检查的适用范围）/ 工作流（发布前逐项补证）。触发词：readiness、read admission、source custody、cached target、managed publication binding。

## r1236A-3 · 事实核查三件套：每条结论直链一手源 + 页面标“最后核验时间” + 另设传闻台账

来源：deepseek-plugin.org/news 713 词，2026-12-11 r1236A 本轮实拉；逐串命中 `Every briefing links directly to first-party DeepSeek documentation or GitHub releases, paired with a live rumor verification ledger.` / `Last verified: 2026-12-11 · 04:15 UTC` / `Verify primary source: GitHub Releases`。

- **直链一手源**：每条简报后面直接给一手文档或 Release 链接，不给二手转述；读者能一键回到原始出处。
- **最后核验时间写在页面上**：整页给一个 `Last verified: <日期 时间 UTC>`，读到的人先知道这份内容何时被核过，过期与否自己判断。
- **传闻单独建台账**：事实与传闻分开两条轨道——简报放已验证的事实，台账逐条记录传闻的核验状态；不把“待核”混进“已证”里。
- **落地口径**：对外给结论时，附“核验时间 + 一手链接”；核不到的先入台账标“未核实”，不写成结论。
- **提升层**：工作流（核查与交付的绑定方式）/ 可复用 Skill（台账与时间戳模板）。触发词：rumor verification ledger、last verified、primary source、一手源。

## r1244A · 事实型技能库的四道数值闸门：行级同源、PR 回链核对、官方页快照归档、示例每次重算（来源：GitHub `openaccountants/openaccountants` README 7,796B + `docs/AUTOMATED-REVIEW.md`，2026-12-11 r1244A 实拉）
- **★“有来源”要落到“同一行里有数值 + 官方链接”，而不是文末挂一排参考链接**：该库的做法是每个 rates 表都有一列 `Source`，**每个数字与它来自的官方页面在同一行**（示例：马耳他 VAT 的注册门槛 €35,000 / 退出阈值 €28,000 各自链到 `legislation.mt` 的同一份法条页）；且**只接受法律、公报、税务机关页面，明确排除博客与事务所摘要**。→ 判据：**“文末参考”无法证明某个具体数字出自哪一页**——**把数字与链接绑在同一行，才谈得上逐数核对**；**二手摘要不能当来源**，因为它本身可能就是错的转述。
- **★PR 时做“回链核对”：数字必须能在它自己链到的那一页上找到，找不到就阻断合并；官方页要另存快照**：原文：**“On every pull request, each figure in a rates table is looked for on the page its row links to. A figure that is not there blocks the merge until it is fixed or explained.”** 同时**来源页的快照与工作台账存进独立的 evidence 仓库**（`openaccountants/evidence`），理由是**政府站点改版后数字仍要能追溯**；引用还要带**日期/税年**，过期即判 stale。→ 判据：**核对要“拿数字回原文搜一遍”，而不是“看链接像官方”**——链接有效≠数字在页面上；**快照是给未来的人留的**，只留链接等于把证据托管给一个会改版的站点。
- **★算例当回归测试：每个技能的 worked examples 在每次 PR 都重算，加不起来就失败**：原文：**“Every skill’s examples are recomputed on every pull request (`scripts/check-examples.py`).”** 另有独立脚本在 PR 上先跑、输出落到文件，供模型对照。→ 判据：**示例不是装饰，是这条规则的可执行断言**——**一条算例能被重算通过，才证明规则里的数字与公式自洽**；只写结论不写算例的技能，错误只能等用户撞上。
- 提升层：工作流（行级同源、回链阻断、快照归档、算例回归）/ 工具（`check-examples.py`、evidence 仓、PR 自动核对）/ 可复用 Skill（“数字与链接同一行”“链接有效不等于数字在页面上”“示例必须可重算”）。

### r1249C-3 · 来源按"谁在说"再分一级：一手资料 / 二手转述 / 当事方自述，逐条编号并把冲突亮出来（来源：同上 `KKKKhazix/khazix-skills`·hv-analysis 小节；逐串命中 `每个关键事实后面都挂编号，文末一一列出出处` / `标清是一手资料、二手转述还是当事方自述` / `查不到、只有单一信源，或者各方说法打架的地方，也都会老老实实标出来`）

- **★在"权威性分级"之外再加一条"关系分级"**：同一份材料，**当事方自述**（公司自夸、当事人陈述、厂商博客）与**二手转述**（媒体/博客转引）与**一手资料**（原始数据、官方文件、可复现实验）证据力不同；权威媒体转述仍是二手，不能因为来源名气大就升格。
- **★编号落在事实后面，出处集中在文末**：每条关键事实后挂编号，文末逐条列出链接与类型；判据：读者能凭编号回溯到具体句子，而不是笼统给一串"参考资料"。

## r1255A-2 · 证据状态用有序档位，不用置信度百分比；副本按"独立组"去重（来源：DenisSergeevitch/ex-ussr-kinship-research `README.md`，SHA 627b548c，2026-12-12 实拉）

- **★主张只给可解释的离散状态，不给百分比**：`hypothesis`（假设）/ `single-source`（单一来源）/ `corroborated`（已互证）/ `strongly-corroborated`（强互证）/ `contradicted`（被反证）/ `unresolved`（未决）。→ 判据：**"置信度 73%"解释不了为什么是 73；档位能解释它是被几条独立证据顶上去的**。
- **★副本、镜像、转录、转载归入同一个 `independence_group`**：扫描件、不同库的同一卷、OCR 转录、他人转载都算一份记录。引用必须落到组内具体条目，**该组才算被引用过一次**；同组三份≠三个独立来源。
- **★"已互证"的门槛是两个不同独立组**：审计脚本先查引用完整性——每条 corroborated 以上必须引用 ≥2 个不同 independence_group 的实物/条目，只引同组一律降级。→ 判据：**互证不能靠"写上去"成立，只能靠引用成立**。
- **★同名个体先隔离，等区分性证据再合并**：门牌、父母、教父母、精确日期、部队番号这类区分证据出现前，同名者各自持有独立 `person_id`；不得因姓名、年龄相近就合并。族谱/人物研究里最贵的错是把两个人过成一个。
- **★结论前跑审计，报告分"已证/未决"两栏**：审计列出仍未互证、仍标"无法辨认"的条目，以及没有挂搜索记录的发现；报告只按已评估的证据写关系，未决项单列，不写成事实。
- 与既有条目分工：`vi-fact-verification` 已有来源分级（一手/二手/当事方自述）、单一信源标注、"查不到不写没有"；本条管**多源如何判定相互独立、状态如何逐级升、同名实体如何不混**，重叠约 30%，独有增量 >70%。→ **提升层**：工作流（取证到结论的升级路径）/ 可复用 Skill（证据登记表与审计脚本口径）/ 模型（独立性的定义）。触发词：independence_group、corroborated、single-source、strongly-corroborated、contradicted、unresolved、person_id、namesake、evidence protocol。

## r1264C-1
- **（r1264C-1）源身份=描述符哈希**：id 为 canonical 描述符 JSON 的 SHA-256（含路径/内容哈希/来源归属），同字节不同来源是两个源；摘要只作身份不作访问凭证，授权先于解析；复制记录不复制源、删引用不删原件；字节变动需新描述符；sidecar+原件+历史一起备份。（来源 OpenClaw《Knowledge evidence》）

## r901A · 多重共线性与 VIF（全文下沉 `references/r901A_VIF多重共线性.md`，摘要：阈值是经验法则随推断/预测目标变·VIF 只膨胀系数方差不毁预测·只测线性依赖需条件数补近奇异且结构性共线性先中心化；内容零丢失）
- 全文见 `references/r901A_VIF多重共线性.md`（r901A 为早期落点，本节为 KB 同步补齐）。

## §r1327A · 重测信度 test-retest：报 ICC 不是 Pearson r，间隔与练习效应定系数真假（VI · 2026-12-14 实拉，≥4 独立域一手，3 独点；全文见 `references/r1327A_重测信度.md`）

- **独点1 · 间隔是设计变量，两头都失真**：太短→记忆+练习效应高估；太长→真实变化介入拉低，测到的是构念变化而非稳定性。Standards(2014) 不定间隔但强制报告，COSMIN Box B 把「是否说明间隔/期间构念是否稳定/间隔是否恰当」列为可评级项（未报告判 poor），FDA PRO 按疾病波动性与量表回忆期选时段。HADS 焦虑 r 0–2 周 0.84→>6 周 0.70。→ 判据：报稳定性系数必附间隔与期间经历，一份完备测验应有多个间隔系数。
- **独点2 · 优先 ICC 而非 Pearson r：r 对系统平移失明**：每人重测都+5 分（练习/漂移征兆）时 r 仍=1.0，ICC 正确下降。重测=双向混合效应模型（重复测量非随机样本）+绝对一致性定义（无一致则测量无意义）+单次 Type=ICC(A,1)（Koo&Li2016 PMC4913118；Qin2019 FDA 背景同结论）；Shrout-Fleiss ICC(3,1) 是一致性非绝对一致，不可混用。判读按 95%CI：<.50 poor/.50–.75/.75–.90/> .90。→ 判据：见「重测 r=.9」先问是哪种 ICC、含不含系统误差、CI 下界多少。
- **独点3 · 练习效应是系统误差，靠改设计不靠公式算掉**：先配对 t/重复测量 ANOVA 查均数漂移，有则延长间隔/剔试次/用平行复本，之后才安全用只含随机误差的 ICC 一致性形式。报告须附两波均数(SD)、差值检验、Bland-Altman LoA、SEM/SDC 与 MIC 比。与 §r1320A ICC（量具/评分者口径）、§r1279A 折半（内部一致性）、§十九 Bland-Altman、§r1220A ω 分工——本条专管跨时间稳定性与间隔设计。

## §§r1410A（下沉自 SKILL.md，2026-12-19 r1443B，原因：正文达 500 行预算）

- **独点1 · ★先画偏差图定误差结构，再选回归模型，不能固定 OLR**：CLSI EP09（第三版）要求散点图+差值/百分比/排序偏差图+柱状图联合看，判差值随浓度是恒定 SD / 恒定 CV / 混合 SD+CV / 线性 / 非线性。恒定 SD 且 R²≥0.95 才 OLR；恒定 CV 用 WLS 或恒定 CV Deming/P-B；混合用 Deming/P-B（高值差异变化大时 Deming 仍可能残留、P-B 更适合）；非线性不回归改偏差图。R² 只说明线性密切度、检不出恒定/比例偏倚，固定一个模型是 EP9-A2 旧做法的片面性。
- **独点2 · ★P-B 是非参数、边界与 OLR/WLS/Deming 不同**：P-B 基于两两斜率中位数，不要求正态、容忍较多异常值，前提=两法测量误差同分布+方差比恒定+任意样本分布；Deming 是考虑 X 方向误差的参数回归须给方差比 λ，WLS 假定恒定 CV。数据非正态/异常值多→P-B；误差分布不同或方差比随浓度变→P-B 前提不成立须换模型或改偏差图。
- **独点3 · ★偏移置信区间算法绑模型，不可跨模型套**：OLR/WLS 的斜率/截距/医学决定水平偏移 95%CI 公式直接算，Deming 推荐 Jackknife，P-B 推荐 bootstrap；EP09 第三版专门更正 P-B 描述并新增 bootstrap 迭代详述+ESD（extreme studentized deviate）离群值检验。报「斜率95%CI」必须写模型+CI 算法，套错口径即错。
> 来源：CLSI EP09 Ed3 官方页（clsi.org/shop/standards/ep09，2018） · 中华医学期刊网 CLSI EP9-A3 应用（cs.medjournals.cn，2015） · 医学界 CLSI EP9-A3 生化比对（yxj.org.cn） · 医谷网 EP9-A3（rs.yiigle.com） · 国家学术搜索肌酐酶法/苦味酸法可比性（napstic.cn）。判重：Passing-Bablok/约登全库 0，四态=增。与 §r1378D CCC/§r788B BA/§r1381D 误差传播分工。

## 九、变异测试：验证的是测试套件，不是代码（r743A 实拉 · 2026-11-14，3 独点）（下沉自 SKILL.md，2026-12-19 r1448A，原因：正文预算）

> 与 §8.2 蜕变关系 / §8.3 属性测试分工：那两条解决「没有 oracle 时怎么写断言」，本节解决「写好的断言到底有多强」。三者是验证能力的三个不同层，不互相替代。

### 9.1（r743A-1）覆盖率只回答「跑没跑到」，不回答「错了会不会挂」
- **原文**：PIT 官方首页逐字「Traditional test coverage (i.e line, statement, branch, etc.) **measures only which code is executed by your tests. It does not check that your tests are actually able to detect faults in the executed code. It is therefore only able to identify code that is definitely not tested.**」；极端例「tests with no assertions」。UCSB CS156 逐字「with code coverage, we can cheat: we can write a test suite that calls every single method ... if we then do **no assertions** ... the only thing we've shown is that our code doesn't compiles and doesn't crash. We have not shown that the code produces the correct result」，结论「in short, **it doesn't test our code; instead, it tests our tests**」。
- **判据**：① 验收报告固定分两栏——**执行覆盖**（哪行被跑到）与**故障检出**（把故障注进已跑到的代码后测试会不会失败）；绿灯覆盖率只证明第一栏，不得写成「已验证」。② 「100% 行覆盖 + 零断言」是合法但零信息的绿色状态，须显式禁止作为完成证据。③ 与 §8.3 属性测试衔接：属性给「单跑可判」的谓词，变异给「断言强度」的度量，两者分别报数，不合并成一个分数。

### 9.2（r743A-2）存活 ≠ 缺测试：七种结局先分诊，等价变异是分母污染
- **原文**：PIT 官方 basic_concepts 逐字列出七态 **Killed / Survived / No coverage / Non viable / Timed Out / Memory error / Run error**，且「**No coverage is the same as Survived except there were no tests that exercised the line of code**」「A mutation may **time out** if it causes an infinite loop」「A **run error** means something went wrong when trying to test the mutation」「Under normal circumstances you should see no non viable mutations or run errors」。等价变异两类成因逐字：「The resulting mutant **behaves in exactly the same way as the original**」（官方 `i=2` 时 `>=1` 与 `>1` 等价例）与「behaves differently but **in a way that is outside the scope of testing**」（logging/debug，PIT 用 `FLOGCALL` 不生成此类）。UCSB 三解释：usually 缺测试 / sometimes 冗余代码该删 / rarely 等价变异。qaskills 逐字「**When a survivor is equivalent, do not add a silly test just to raise the score.** ... A mutation score that rewards meaningless assertions is worse than a lower score that reflects real risk」。
- **判据**：① 见到 survived 先分诊七态：**No coverage** 才补测试；**等价变异**登记豁免、不给它补断言；**Timed Out / Memory error / Non viable / Run error** 是工具/环境噪声，须查测试隔离与堆配置，不得当作测试缺陷冲分。② 变异分数分母含不可杀变异体 ⇒ 「100%」不是必然可达目标，把等价变异计入分母却要求满分会诱发无意义断言。③ 存活也可能是「代码本身就是冗余的」，此时正确动作是删代码而非加测试。

### 9.3（r743A-3）门禁是双阈值 + 增量 ratchet，不是一次性 100%
- **原文**：UCSB 逐字「we first must have a '**green**' test suite ... **If even one fails, pitest won't even start** doing mutation testing」；「`-DmutationThreshold=100` means we want **100% of the mutants to be killed**, or else we'll fail the build」「`-DcoverageThreshold=100` means we want **100% of the lines of code** to be covered」——两个独立门。PIT 官方「**The most effective way to use mutation testing is to run it frequently against only the code that has been changed**」；官方运行机制「Before running the tests PIT performs a traditional line coverage analysis ... then uses this data along with the **timings of the tests** to pick a set of test cases targeted at the mutated code」。qaskills ratchet 逐字「If a package starts at 54 percent mutation score, **do not demand 90 percent next week. Set the threshold at 54 or slightly below, require new work not to reduce it**」「**Publish trends by package, not only a single repository score**」「Start with changed modules or critical packages」。
- **判据**：① 前置条件写进验收——测试套件先全绿，否则变异分析根本不启动。② `mutationThreshold` 与 `coverageThreshold` 分列两个数、各自独立失败，禁止用一个「质量分」代替。③ 阈值按**包**取当前值做 ratchet（只准升不准降），不全局一刀切；范围限定在变更代码/关键包，按包发布趋势而非单一仓库分。④ 与 §9.2 合用：先分诊再决定「补断言 / 删冗余 / 登记等价」，ratchet 只允许抬真实检出力。

**来源（r743A 独立实拉 2026-11-14，≥2 独立域交叉）**：
- `pitest.org`（PIT Mutation Testing 官方首页，WebFetch 200 全文逐字：coverage 只测执行、gold standard、只跑变更代码）
- `pitest.org/quickstart/basic_concepts`（PIT 官方基本概念页，WebFetch 200 全文逐字：等价变异两类成因、七态结局、行覆盖+测试耗时定向）
- `ucsb-cs156.github.io/topics/testing/testing_pitest.html`（UCSB CS156 教学页，WebFetch 返回前 15000 字 + 搜索快照逐字：无断言作弊、tests our tests、三解释、双阈值、green suite 前置；**AI 摘要 60s 超时，如实登记**）
- `qaskills.sh/blog/pit-java-mutation-testing-guide`（2026 独立一手全文逐字：等价变异不加傻测试、ratchet 54%、按包趋势、CI 调优；商业/教学立场登记，不作唯一结论来源）
- `bell-sw.com/blog/a-comprehensive-guide-to-mutation-testing-in-java/`（BellSoft 一手实操交叉：38%/64% 分数报告与 mutator 清单）；`sourcegarden.com` 无关不采。

## r1461B-3 · 证明步校验不是越严越好：精度 +31/+46 点，代价是只答 35%/21%（来源：arXiv 2611.14794《When Is Proof-Step Verification Worth Its Cost? Operating Requirements of Certify-or-Decline Verification for Open-Weight Mathematical Reasoning》，2026-11-10，GPQA / AIME-2025 / MATH-500 子集；2026-12-19 r1461B 实拉 abs；逐串判重 `2611.14794` 0 · `certify-or-decline` 0 · `证明步验证` 0）
- **★机制**：把答案改写成**分型步骤**，让 LLM 判官**认证或拒答**（certify-or-decline）——本质是用覆盖率换精度。
- **★数字（精度与覆盖率必须同报）**：GPQA 强配置答案键匹配精度 **+31 点**、AIME **+46 点**，但只回答了 **35% / 21%** 的尝试；MATH-500 近满分区间增益 **≤5 点**，却损失 **13–27 点覆盖率**。token 匹配的自一致性选择器：**82.9% 精度 @35% 覆盖**，校验器池化 **87.6%**，配对差 **+4.8 点，95% 区间 [-8.2, 18.5]**（不显著）。
- **★两个隐藏损耗**：①88 道"已完成"题里 **52 道在到达判官之前就构造失败**——执行失败不是判断失败，混在一起报会把工程问题当模型问题；②外部 LLM 对"已认证链条"的接受率仅 **61.0–67.6%**，而答案键匹配 **87.6%**——链写得通不等于证得对；开放权重审计对之间 chance-corrected 一致性近零，说明它测的是**一致性**而非**证明真值**。
- **★判据**：报验证效果时**三列分开**——执行失败率 / 选中答案精度 / 独立评估的证明有效性；任何"精度提升"必须同时给出覆盖率与拒答率，否则提升可能只是"少答"换来的。
- **提升层：可复用 Skill（验证口径）/ 工作流（拒答预算）**。触发词：proof-step、certify-or-decline、覆盖率、精度-覆盖权衡、拒答。

## r1466C-2 · 零成本机械闸先挡 71.4%：断言台账+签名溯源+AST 闸+日志绑定（来源：arXiv 2611.38363《VeriLoop》，2026-12-08 v2，2026-12-20 r1466C 实拉；双键判重 `2611.38363` 0 · `VeriLoop` 0 · `claim ledger` 0）

- **★零成本机械闸先挡，付费审查后审**：16 个冻结工作区配对试验里，**纯 stdlib 的确定性闸门在付费审查前挡下 71.4% 的缺陷工作区**；剩下交给只读跨模型审计，召回 **100.0%**。硬阻断口径下产出率 77.8%——严格与产出之间是可量化的取舍，不是口号。
- **★确定性核的四件套**：**claim ledger（断言台账）** + **签名数值溯源**（每个数字带生成它的日志/脚本指纹） + **Python AST 闸**（检查计算与统计是否真的被记录） + **日志到 LaTeX 的绑定**（论文里的表必须能回溯到原始日志行）。这四件都不需要模型调用，成本为零。
- **★误报口径**：18 次完成的未见场景里机械闸 **AST 误报 0**、**数字级误报率 0.69%**——低到可以当硬门禁用。
- **★实战效果**：零成本外挂扫 7 篇官方 showcase 论文，在 3 篇里标出 **25 处未记录或超出日志的表内指标**。
- **★判据**：交付前跑"断言台账 → 数字溯源 → 结构检查"三道机械闸；每个进正文的数字都要能指到一条日志/脚本输出，指不到就不许写。审查顺序固定：先机械后模型，别一上来就花钱让模型通读。
- **判重**：与 `wb-artifact-verification` 的"读边界/证据准入"重叠约 45%，增量是 **机械闸挡下 71.4% + 四件套具体形态 + 数字级 0.69% 误报**。**提升层**：工具（机械闸脚本）／工作流（先机械后模型）。**触发词**：VeriLoop、claim ledger、签名溯源、AST 闸、日志到正文绑定、机械闸先行。

## r1469A-1 · 结构性弃答：让不可答的请求不可表示

- **★结构性弃答：能编造的组件只能决定"回答哪个问题"，永远不能决定"返回哪个值"**：论文把不变式写成一句话——`a component that can fabricate may influence which question the system answers, never which value it returns`。生成层（理解模糊提问、组织措辞）与确定性内核（把完全指定的问题匹配到有限的"可答问题形状"、再确定性执行）只在一个**用户读得到的确认**处交接，确认发生在任何数值被计算之前；内核表达不了的请求**直接拒**，不许近似。→ 判据：凡是"是多少 / 多少钱 / 多少件"这类会被当事实用的回答，先判形状在不在可枚举集里，不在就拒，不要"尽量给个数"。
- **★弃答分两类，结构性弃答不需要置信度**：统计弃答＝选择性预测 / 校准置信度，要先估"我有多不确定"；结构弃答＝不可答请求在系统里**不可表示**，拒是类型错误而非低分，`refusal here needs no confidence estimate`。→ 判据：能靠"枚举可答形状"挡掉的，别去调阈值；阈值会被分布漂移带走，形状枚举不会。
- **★五决策（其中只有 2 个强依赖领域，故可迁移）**：①可答单元是什么（可判定的可枚举集，由懂数据的人编写）；②部分请求怎么表示（槽帧 / 实体向量，要能支持"完整性、缺口枚举、一致性"三种操作）；③请求→答案的映射必须是**函数**（编译到 SQL、受治理的指标 API、存储过程都可，越受限越不容易错）；④确认放在哪、显示什么（用提问者自己会用的词，不是技术词）；⑤拒绝时说什么（最弱环：必须说明"我能答什么"——最近可答请求、转人、或带差异标记的生成回退）。
- **★使用前提三条，不满足就别上这套**：输出被当事实消费（消费者看不到、也读不懂查询）、需求结构性重复（少数形状反复出现）、错值会进决策而拒答只造成延迟。Grounder 生产运行约两年，用户是读不懂 SQL 的销售。
- **★"基准看着快解决了"是假象**：Spider 2.0（真实工业库、常超一千列）上前沿模型 code-agent 只解 **21.3%**，同一类系统在原 Spider 上是 **91.2%**；BEAVER（私有仓库查询日志）上现成模型端到端**近似 0**，把金表与金列映射当提示给进去也只到**个位数低位**。
- **判重**：`2608.13926` 0 · `Structural Abstention` 0 · `结构化弃答` 0；与 `knowledge-governance` r1466C-3「诊断式弃答」重叠约 30%（那条讲"为什么答不了"的诊断，本条讲"让答不了的请求不可表示"的结构），与 `rule-gate-authoring` 的"非法状态不可表示"同源但对象不同（那条是配置状态，本条是提问空间）。**提升层**：工作流（回答问题前的形状判定）／可复用 Skill（可答形状清单模板）。**触发词**：结构性弃答、不可表示、可答形状、确认在算值之前、Spider 2.0 21.3%。


## r1472B-1 · 幻觉引用是真实元素的模式化重组：30% 重复、逐字段核验优于判存在性（arXiv 2604.16407 + 2609.16574）

- **来源**：arXiv 2604.16407《How unique are hallucinated citations offered by generative Artificial Intelligence models?》+ arXiv 2609.16574《Testing Our Foundations: Citation Trends, Errors, and Emerging Hallucinations in the Computing Education Literature》（两篇 abs 均 200 实拉，2026-12-20 r1472B；逐串判重 `2604.16407` 0 · `2609.16574` 0 · `幻影引用` 0 · `impossible page` 0）
- **★幻觉引用不是随机发明，是真实元素的模式化重组**：追踪同一"幻影引用"（不存在的《Education Governance and Datafication》）在 137 篇可达源论文里的传播——它由**真实作者 + 真实期刊 + 真实日期 + 真实关键词**重新组合而成，且**近 30% 出现重复**（同一假引用在多篇里反复出现）。→ "我在别处也见过这条引用"**不是**真实性证据，恰恰是模式化重组的症状。
- **★没有核验时，模型是"按模式重构"而不是"事实召回"**：对模型的直接询问显示，无核验环节时它从学到的模式重建一个"看起来对"的参考文献；10 篇 AI 生成论文里仍有 **9.2%** 引用是幻觉，**联网也不能完全消除**。
- **★可核查的错误类型是有限的、字段级的**：impossible page ranges（页码区间不可能）、invented titles（标题虚构）、misattributed authors（作者归属错）；在计算教育领域 24,751 篇论文 / ACM 语料 723,000 篇 / 1,500 万条引用的对照下，2026 年 Technical Symposium 的已核实幻觉引用从 2025 年的 3 条涨到 **17 条，占 2026 论文集 2.3%**。
- **判据**：① 核验引用**逐字段**做（作者归属 → 标题精确匹配 → 年份/卷期 → 页码区间是否落在该卷期可能范围内 → DOI 可解析），不做"这篇存在吗"的是/否判断；② 同一条参考文献在多个来源重复出现，按"传播模式"处理而非"多方印证"；③ 页码区间是最便宜的一条硬检查（起止倒置、超卷期范围、页数异常），先跑它；④ 自己写稿时把"我引的每条都能点开"当成交付条件，不能只保证格式对。
- **提升层**：工具（字段级核查清单）／工作流（先硬检查后语义核查）。触发词：幻觉引用、phantom citation、patterned recombination、impossible page ranges、misattributed authors、2.3%。

## r888A · 多重插补（MI）与 Rubin 合并规则：缺失值不是"填一下"，方差要把"填的不确定性"算进去（VI · 2026-12-04 实拉，≥2 独立域一手，3 独点；全文见 `references/r888A_多重插补与Rubin规则.md`）

**独点1 · 单一插补把猜测当已测数据，SE 必然偏小；MI 的正确性在 Rubin 合并的总方差**：mice-py 官方逐字给出合并公式 — θ̄=(1/m)Σθ̂ᵢ、插补内方差 Ū=(1/m)ΣUᵢ、插补间方差 B=(1/(m−1))Σ(θ̂ᵢ−θ̄)²、**总方差 T=Ū+(1+1/m)B**、标准误 √T、区间 θ̄±t_(ν,0.975)√T；m=1 时 B 无法估计、退化为完整数据自由度。MetricGate 逐字："Averaging imputed values discards the between-imputation variance... producing standard errors that are too small."。**验收**：报 θ̄/T/λ/fmi 四件，只报"填补后回归结果"判不合格；λ=(1+1/m)B/T、fmi γ=(r+2/(ν+3))/(r+1) 量化缺失代价，λ<0.10 影响轻微。
**独点2 · MAR vs MNAR 无法从观测数据判定，结论强度随不可检验假设下调**：MCAR 遗漏与任何变量无关（例外非常态）；MAR 只依赖观测变量、纳入后可有效；MNAR 依赖未观测值本身、标准 MI 有偏须敏感性分析。Little's MCAR 检验不显著仅与 MCAR 一致不证明、显著确认非 MCAR 但**无法区分 MAR/MNAR（官方明言 fundamentally untestable from the observed data alone）** ⇒ 须声明机制假设并对 MNAR 做敏感性分析，禁把 MI 输出当"数据完整了"。
**独点3 · 协调性 + 辅助变量决定 MI 是否真无偏；m 不是仪式**：插补模型须≥分析模型丰富度（含结果变量/协变量/交互非线性项/辅助变量）；排除结果变量把估计压向零、attenuate 目标关联（congeniality）。m：Rubin 1987 的 3–5 已过时，现代至少 m=20 稳定 SE、FMI>30% 用 50+；MetricGate 中文文档建议 m ≥ 不完整案例百分比（30% 遗漏→m≥30）。辅助变量改善质量不引偏，风险是漏掉驱动遗漏的变量。与 §r796D TOST（等效性界值）、§r788B Bland-Altman（两法一致性）分工：本章管"缺失数据下结论的方差是否诚实"。
**来源与判非**：mice-py《Rubin's Rules》官方文档全文逐字（公式/自由度/三量/m=1 退化）· MetricGate 中文多重插补文档 + 常见错误博客全文逐字（扰动回归/RE/m/三机制/Little/不可平均）· 百度百科多重填补法全文逐字（Rubin1978/MCMC/PMM/三阶段）。均 2026-12-04 WebFetch 200 逐字。`multiple imputation`/`多重插补`/`MNAR` 全库 SKILL.md 本体 0（VI 既有 TOST/Bland-Altman 异命题）；豆包自留地 WB 0 落地；algorithm.tamnd 算法伪码页作二手登记不冒充一手论文。

## r1264C-1 · 源身份是"描述符内容的哈希"：同字节不同来源算两个源，摘要不是访问凭证（来源：OpenClaw 官方《Knowledge evidence》`https://docs.openclaw.ai/plugins/knowledge/evidence`（6,212 字符清洗正文，2026-12-12 r1264C 实拉；逐串命中 `The ID is the SHA-256 of the canonical descriptor JSON. Path, content hash, and origin attribution all contribute, so equal bytes from different origins stay separate sources` / `Changed or redacted bytes need a new descriptor` / `a digest is an identity, not an access credential` / `Copying a record alone does not copy its source` / `Removing a citation never deletes a descriptor or original` / `Back up descriptor sidecars together with originals and record history`；全库 `不复制源` 0 命中））
- **★身份算法**：描述符 id = **canonical descriptor JSON 的 SHA-256**，而描述符里含 **路径、内容哈希、来源归属**三样——所以**同样字节来自不同来源，就是两个不同的源**（去重不能只看内容 hash）。
- **★摘要≠通行证**：摘要用于**标识**，不用于**授权**；解析发生在分区授权之后。拿到 id 不等于能读，判据：校验权限在先、比对摘要在后。
- **★复制与删除的非对称**：**只复制记录不会复制源**（引用是单向的）；**删除引用也永不删除描述符或原件**。所以"清引用"不等于"清数据"，"搬记录"也不等于"搬证据"。
- **★字节变了就换身份**：内容被改动或脱敏后必须**新描述符**，不能沿用旧 id。
- **★备份三件套**：描述符 sidecar、原件、记录历史必须一起备份；只备份其中一项就恢复不出可校验的引用链。
- **提升层**：工具（证据身份模型）／工作流（证据迁移与备份）。触发词：descriptor JSON SHA-256、equal bytes different origins、digest is identity not credential、copy record not source

## §r1271A · 项目反应理论 IRT（全文下沉 `references/r1271A_项目反应理论IRT.md`，摘要：精度是 θ 的函数·参数不变性支撑 CAT·四假设门槛；内容零丢失）

## §r1275A · Breusch-Pagan / White 异方差检验（全文下沉 `references/r1275A_BP与White异方差检验.md`，摘要：BP/White 共享 LM=nR² 架构只在辅助回归变量集不同·学生化默认·未拒绝≠同方差；内容零丢失）

## §r1279A · 折半信度与 Spearman-Brown（全文下沉 `references/r1279A_折半信度与SpearmanBrown.md`，摘要：r_SB=2r_h/(1+r_h) 才全测验·两半不等值换 Guttman λ4·α=所有折半值均值·速度测验折半优于 α·KR20 二分 KR21 难度齐·折半只估内部一致不证单维；内容零丢失）

## §r1320A · ICC 组内相关系数（全文下沉 `references/r1320A_ICC组内相关系数.md`，摘要：先定 Model×Type×Definition 默认 ICC(2,1)·绝对一致vs一致性平移仍=1·非量具固有属性依 95%CI 与样本异质判；内容零丢失）

## §r1324A · EFA 探索 vs CFA 验证（全文下沉 `references/r1324A_EFA与CFA探索与验证因子分析.md`：分界是约束不是标签·PCA↔EFA箭头相反·分样本避循环；内容零丢失）

## §r1327A · 重测信度 test-retest（全文下沉 `references/r1327A_重测信度.md`：报 ICC 非 Pearson r·间隔两头失真·练习效应靠设计不靠公式；内容零丢失）

## §r1353A · 多质多法矩阵 MTMM（全文下沉 `references/r1353A_MTMM多质多法矩阵.md`，摘要：四角一起看·异trait同方法>异trait异方法暴露方法变异·CFA-MTMM≥3trait×3method才识别；内容零丢失）

## §r1356A · AIC / BIC / AICc 信息准则（全文下沉 `references/r1356A_AIC与BIC信息准则.md`：拟合+惩罚·最小者优·★似然事件集不同不可比·小样本 AICc·BIC 偏简洁；内容零丢失）

## §r1360A · 效标关联效度（全文下沉 `references/r1360A_效标关联效度.md`，摘要：四类效度正交·同时vs预测幸存偏差·r>0.7污染+信度封顶；内容零丢失）

## §r1378D · Lin 一致性相关系数 CCC（全文下沉 `references/r1378D_一致性相关系数CCC.md`：ρc=2σ12/(σ1²+σ2²+(μ1−μ2)²) 同评准确+精密·★CCC≤|ρ| 诊断·ρ低精密度差/ρc/ρ小系统偏倚·二分类用kappa；内容零丢失）

## §r1381D · 不确定度传播 Law of Propagation of Uncertainty（全文下沉 `references/r1381D_不确定度传播.md`，摘要：偏导=灵敏系数·uc²平方和开方·max/min阈值静默失效用MCM；内容零丢失）

## §r1410A · （全文已下沉 `references/knowledge-base.md` 同名小节，r1443B 正文预算下沉）

## r1473B-2 · 见 SKILL.md 同名节（正文未下沉，归档指针）

- 正文保留在 `SKILL.md` 同名小节；此处登记节号保持归档索引完整，腾行时整段下沉至此。

## r1473B-3 · 见 SKILL.md 同名节（正文未下沉，归档指针）

- 正文保留在 `SKILL.md` 同名小节；此处登记节号保持归档索引完整，腾行时整段下沉至此。

## r1474A-1 · 见 SKILL.md 同名节（正文未下沉，归档指针）

- 正文保留在 `SKILL.md` 同名小节；此处登记节号保持归档索引完整，腾行时整段下沉至此。

## r1475A-3 · 见 SKILL.md 同名节（正文未下沉，归档指针）

- 正文保留在 `SKILL.md` 同名小节；此处登记节号保持归档索引完整，腾行时整段下沉至此。

## r1477A-3 · 见 SKILL.md 同名节（正文未下沉，归档指针）

- 正文保留在 `SKILL.md` 同名小节；此处登记节号保持归档索引完整，腾行时整段下沉至此。

## r1478A-1 · 见 SKILL.md 同名节（正文未下沉，归档指针）

- 正文保留在 `SKILL.md` 同名小节；此处登记节号保持归档索引完整，腾行时整段下沉至此。

## §四十一 r822A · DeLong 检验：AUC 差异是否超出抽样波动（VI · 2026-11-28 实拉，3 页 MedCalc 官方 + PubMed 原论文摘要，3 独点；全文见 `references/r822A_DeLong检验.md`）

§r810A Youden 管选阈值、§r788B Bland-Altman 管两法一致性，本章管**两方法 AUC 谁更高且差异是否显著**。
**独点1 配对必须带协方差，两套公式不能混用**：同一批患者测两检验 → 难分类者两法都模糊 → AUC 正相关，忽略则标准误膨胀、检验保守。DeLong 1988 非参数法起点 AUC≡Wilcoxon 秩和（核 ψ=1/0.5/0），以 structural components（jackknife 推广）估方差与协方差。配对 `z=(θ̂₁−θ̂₂)/√(Var₁+Var₂−2Cov₁₂)`、双侧 p=2Φ(−|z|)、差 CI 同根号；独立样本 Cov=0 直接用 `√(Var₁+Var₂)`，两法混用是方法论错误。
**独点2 k≥3 先全局后两两、Hanley–McNeil 仅存旧法**：k 条同人群曲线算 k×k 协方差，取 k−1 对比向量 c，`χ²=cᵀV⁻¹c` df=k−1，显著后才逐对 z 检验（NGAL/KIM-1/cystatin C 0.84/0.79/0.76 例）。H&M 1983 用平均 AUC+原始分数 r 查表得 r′ 近似，DeLong 直接从数据估协方差故优选；H&M 仅复现旧文献。AUC 的 95%CI 用 binomial exact（**不适用 AUC 之差**）。
**独点3 统计显著≠临床相关**：大样本 AUC 差 0.01 也 p<0.05；0.03 多可忽略、≥0.10 才实质重要；曲线交叉时整体 AUC 掩盖「高敏区 A 优/高特区 B 优」必须看图；AUC 无显著差异时选更便宜/快/低侵入者。报告须含各 AUC+CI、差+CI、p，差的 CI 比单独 p 更有信息。
**来源与判非**：MedCalc book/medcalc.org manual 两页 + PubMed PMID 3203132 全文 WebFetch200；arXiv:1402.9224 not found、1701.06359 主题错配已弃用如实登记。全库 DeLong 0 专节、豆包自留地 WB 0 落地 ⇒「增＝加厚现有」0 新建。声明不替代：阈值选择/一致性评价/临床效用判断。

## r1486A-2 · 见 SKILL.md 同名节（正文未下沉，归档指针）

- 正文保留在 `SKILL.md` 同名小节；此处登记节号保持归档索引完整，腾行时整段下沉至此。

## 十五、Conformal prediction：不信模型概率、只信校准集，给预测集合一个有限样本覆盖保证（r772B 独立实拉 2026-11-19，≥2 独立域一手交叉，3 独点）
> §13 管「换个评测人群准确率就变」、§14 管「验前不同怎么迁移结论」，本章管一件更基础的事：**当模型的概率输出根本不可信时，还能不能给出一个"错率有证明"的验证结论**。Conformal prediction 的答案是——把点预测换成集合预测，用一块模型没见过的校准集，换一个可写进 SLA 的硬承诺 `P(Y∈C(x))≥1−α`。它验的不是"模型准不准"，而是"这个集合的覆盖是不是真的达到了你说的比例"。
- **r772B-1 ★覆盖保证是 marginal、finite-sample、distribution-free，唯一前提是 exchangeability，不要求模型概率正确**：一手逐字（Cognis Digital）「a finite-sample, distribution-free guarantee that holds no matter how badly the underlying model is specified… P(Y∈C(x))≥1−α」，且「It does not ask you to believe the model's internal probabilities. It only asks that your future data look, statistically, like your calibration data — the assumption of exchangeability」。这和 calibrated softmax 是**两类契约**：后者把含义押在"模型是个好的概率拟合"上，前者只要求校准集与测试集可交换（比 IID 弱）。保证是 marginal（对所有测试点的随机性平均成立），不保证每个子群、每个个体都达到 1−α——「a method can hit ninety percent overall while under-covering a minority segment and over-covering the majority」。⇒ 验证报告引用 conformal 覆盖数时必须连三件事一起报：α、是否 marginal、exchangeability 假设是否成立；把 marginal 覆盖当成"每个子群都达标"是误用。
- **r772B-2 ★split conformal 四步只加一次分位数计算，覆盖对分数选择不敏感但"集合有没有用"完全取决于分数**：四步逐字（Cognis/Inferensys 一致）：①留出模型从未训练的干净校准集；②定义 nonconformity score `s(x,y)`（分类常用 `1−softmax(真类概率)`，回归常用绝对残差 `|y−ŷ|`），分数越大表示输入与标签越不一致；③在校准分数上取 adjusted 经验分位数 `q̂ = Quantile(s₁..sₙ; ⌈(n+1)(1−α)⌉/n)`（n+1 与向上取整是有限样本有效性的关键修正）；④对新输入输出 `C(x)={y:s(x,y)≤q̂}`。关键分野：「The coverage guarantee is indifferent to the choice of nonconformity score, but the usefulness of the sets is not」——naive 分数能平均正确却在难例上给出无用集合；分类用 APS（按 softmax 降序累积直到真类入集）在模型真不确定处放大集合、RAPS 加正则抑制长尾标签空间集合爆炸；回归用 CQR（conformalized quantile regression，先训上下条件分位再对残差做 conformal 校准）得"可预测处窄、噪声大处宽"的自适应区间。⇒ 验收把两件事分开：**有效性**（覆盖）由 exchangeability + 分位数公式保证，换分数不动它；**效率**（平均集合大小）靠分数设计，这才是工程优化对象。
- **r772B-3 ★这是一个可版本化、可审计的"操作契约"，但条款要读：子群欠覆盖、漂移失效、校准集必须自己持有**：Cognis 把 conformal 的本质定义为组织层面的收益——「converts uncertainty from a soft signal into a term you can put in writing… set α to your risk budget and the machinery honors it」，下游可据集合形态自动行动（单点→自动执行、集合大→升级人工、空集→拒绝），且集合大小可作 drift 监控信号。但同一篇明确列出条款：① marginal 覆盖在子群风险不等时是 liability，缓解要 group-balanced / class-conditional 分段算分位（代价是每段要有足够校准数据）；② distribution shift / temporal drift 下保证弱化，另有 weighted conformal / adaptive conformal inference / time-series 变体；③「you cannot conformalize what you cannot hold out, you cannot recalibrate on your distribution, and you cannot audit the quantile」——校准集必须留在自己的治理流水线内。⇒ VI 落地判据：优先本地校准而非消费远端不确定性服务；把"覆盖达标"写成带 α、带分段检查、带 drift 监控的可复算契约，而不是一个一次性的验证分数；子群有不同代价时主动分段报覆盖，不让 marginal 数字掩盖欠覆盖群。

**来源（r772B 独立实拉 2026-11-19，≥2 独立域一手交叉）**：
- `https://cognis.digital/research/library/distribution-free-coverage-with-conformal-prediction`（Cognis Research《Coverage You Can Prove》WebFetch 200 全文逐字）— finite-sample distribution-free guarantee 公式、exchangeability 契约、split conformal 四步与 ⌈(n+1)(1−α)⌉/n 分位、coverage indifferent to score but usefulness is not、APS/RAPS/CQR、marginal vs conditional 与 group-balanced 缓解、本地校准可审计论证。**第一独立域·一手工程文章**。
- `https://inferensys.com/glossary/algorithmic-explainability-and-interpretability/conformal-prediction/split-conformal-prediction`（Inferensys split conformal 术语页 WebSearch 一手逐字）— nonconformity measure / calibration set / marginal coverage guarantee / inductive vs transductive 成本 / exchangeability 失效场景 / Mondrian / CQR / weighted conformal 分类体系。**第二独立域·一手术语库**。
- 交叉快照（不冒充一手全文）：`https://inferensys.com/glossary/generative-engine-optimization/factual-grounding-techniques/conformal-prediction`（Conformal vs Bayesian/MC-Dropout/Ensemble 对比表、Conditional Coverage Extensions）· `https://www.sciencedirect.com/science/article/pii/S2590037425000536`（多尺度 conformal：按尺度分 α 仍保 marginal coverage、尺度依赖可致保守覆盖，ScienceDirect 摘要）· `https://vispikarkaria.github.io/Deep-UQ/methods/conformal`（Deep-UQ 文档：split/CQR/APS/RAPS 实现与公式）。
- **判非 / 去重**：`conformal` / `保序预测` / `覆盖保证` / `nonconformity` / `CQR` 全库 SKILL.md **本体 0 命中**（唯一命中是本技能 §14 r768B 判非句里「与 PDI conformal 覆盖率…异命题」的一次"别处概念"提及，PDI 技能本体并未落地 conformal，本次为首次本体落地）。与 §13 spectrum bias（人群改变使准确率变）、§14 似然比（验前迁移）逐条分工——§13 管"分数依赖什么人群"、§14 管"验前不同怎么迁"，本章管"模型概率不可信时如何仍给出错率有证明的集合"；与 PDI 分位数预测是"给区间"vs"给有覆盖证明的区间"两件事，不并存。与 r771/r770/r769 九模块结论不复用。**豆包自留地 WB 0 落地**。
- **未采纳**：full conformal（对每个测试点重训）的实现与计算成本、Mondrian conformal 的分组细节、weighted/adaptive conformal 的数学、多尺度 conformal 的 α 分配优化（多为异命题与建模细节，留给后续）。

## r1487A-2 · 见 SKILL.md 同名节（正文另存 references/r1487A_更正后遗漏.md）

## r1225B-1 · 传闻台账用四态而不是“真假二元”：Unconfirmed 是“官方没说过”，Confirmed 要带生效范围（来源：deepseek-plugin.org/news《DeepSeek News, Official Dispatches & Fact-Check Watch》2026-12-10 本轮实拉；逐串命中 `Rumor Fact-Check Ledger` / `Debunked` / `Unconfirmed` / `Confirmed` / `Clarified` / `Verified directly against api-docs.deepseek.com/quick_start/pricing` / `neither DeepSeek's official news, API Change Log, nor GitHub has announced a release date` / `only returned context tokens are billed` / `Standalone /v1/tools/search remains $0.75 per 1,000` / `Both are retired`）

- **★四态各回答一个不同问题，不能压成“真/假”**：`Debunked`＝已用一手价目/接口表反证；`Unconfirmed`＝官方渠道没有发布过该消息（不等于假）；`Confirmed`＝一手来源逐条对上；`Clarified`＝传闻部分对、但边界要说清（例如“模型调用内搜索免工具费”成立，独立 Search API 仍按次收费）。→ 判据：**“没找到官方说法”只能记 Unconfirmed，不能记 Debunked**；把未知写成假，是把沉默当反证。
- **★每条台账都带“核验日期 + 一手链接”，不写“据了解”**：原文对已证伪项直接给出 `api-docs.deepseek.com/quick_start/pricing`，对未确认项点名“官方新闻、API Change Log、GitHub 都没有发布日期”。→ 判据：**没有一手链接的条目只能进观察区**；日期一过就要重核，否则台账会变成过期断言集合。
- **★Confirmed 必须带生效范围，否则会被读成“全免费/全下线”**：同一句“搜索免费”拆成两栏——模型调用内触发免工具费、只计回传 context token；独立 `/v1/tools/search` 仍 `$0.75/1,000` 成功请求。→ 判据：**确认的是“哪个入口、哪段计费、从哪一刻起”**，不是一句口号。
- **与既有评级分工**：§四的“真/误导/夸大/缺证据/假”用于单条声称的裁决；本条补**长期台账的四态、核验日期与生效范围**，重叠约 45%，独有增量 >55%。→ **提升层**：工作流（传闻跟踪与复核）/ 可复用 Skill（四态台账模板）。触发词：Rumor Fact-Check Ledger、Debunked、Unconfirmed、Confirmed、Clarified、verified date、primary source、no announcement、scope of confirmation。

## r1469A-1 · 结构性弃答：让不可答的请求不可表示

- **★结构性弃答：能编造的组件只能决定"回答哪个问题"，永远不能决定"返回哪个值"**：论文把不变式写成一句话——`a component that can fabricate may influence which question the system answers, never which value it returns`。生成层（理解模糊提问、组织措辞）与确定性内核（把完全指定的问题匹配到有限的"可答问题形状"、再确定性执行）只在一个**用户读得到的确认**处交接，确认发生在任何数值被计算之前；内核表达不了的请求**直接拒**，不许近似。→ 判据：凡是"是多少 / 多少钱 / 多少件"这类会被当事实用的回答，先判形状在不在可枚举集里，不在就拒，不要"尽量给个数"。
- **★弃答分两类，结构性弃答不需要置信度**：统计弃答＝选择性预测 / 校准置信度，要先估"我有多不确定"；结构弃答＝不可答请求在系统里**不可表示**，拒是类型错误而非低分，`refusal here needs no confidence estimate`。→ 判据：能靠"枚举可答形状"挡掉的，别去调阈值；阈值会被分布漂移带走，形状枚举不会。
- **★五决策（其中只有 2 个强依赖领域，故可迁移）**：①可答单元是什么（可判定的可枚举集，由懂数据的人编写）；②部分请求怎么表示（槽帧 / 实体向量，要能支持"完整性、缺口枚举、一致性"三种操作）；③请求→答案的映射必须是**函数**（编译到 SQL、受治理的指标 API、存储过程都可，越受限越不容易错）；④确认放在哪、显示什么（用提问者自己会用的词，不是技术词）；⑤拒绝时说什么（最弱环：必须说明"我能答什么"——最近可答请求、转人、或带差异标记的生成回退）。
- **★使用前提三条，不满足就别上这套**：输出被当事实消费（消费者看不到、也读不懂查询）、需求结构性重复（少数形状反复出现）、错值会进决策而拒答只造成延迟。Grounder 生产运行约两年，用户是读不懂 SQL 的销售。
- **★"基准看着快解决了"是假象**：Spider 2.0（真实工业库、常超一千列）上前沿模型 code-agent 只解 **21.3%**，同一类系统在原 Spider 上是 **91.2%**；BEAVER（私有仓库查询日志）上现成模型端到端**近似 0**，把金表与金列映射当提示给进去也只到**个位数低位**。
- **判重**：`2608.13926` 0 · `Structural Abstention` 0 · `结构化弃答` 0；与 `knowledge-governance` r1466C-3「诊断式弃答」重叠约 30%（那条讲"为什么答不了"的诊断，本条讲"让答不了的请求不可表示"的结构），与 `rule-gate-authoring` 的"非法状态不可表示"同源但对象不同（那条是配置状态，本条是提问空间）。**提升层**：工作流（回答问题前的形状判定）／可复用 Skill（可答形状清单模板）。**触发词**：结构性弃答、不可表示、可答形状、确认在算值之前、Spider 2.0 21.3%。

## r1487C-1 · 见 SKILL.md 同名节

## r1472B-1 · 幻觉引用是真实元素的模式化重组：30% 重复、逐字段核验优于判存在性（arXiv 2604.16407 + 2609.16574）

- **来源**：arXiv 2604.16407《How unique are hallucinated citations offered by generative Artificial Intelligence models?》+ arXiv 2609.16574《Testing Our Foundations: Citation Trends, Errors, and Emerging Hallucinations in the Computing Education Literature》（两篇 abs 均 200 实拉，2026-12-20 r1472B；逐串判重 `2604.16407` 0 · `2609.16574` 0 · `幻影引用` 0 · `impossible page` 0）
- **★幻觉引用不是随机发明，是真实元素的模式化重组**：追踪同一"幻影引用"（不存在的《Education Governance and Datafication》）在 137 篇可达源论文里的传播——它由**真实作者 + 真实期刊 + 真实日期 + 真实关键词**重新组合而成，且**近 30% 出现重复**（同一假引用在多篇里反复出现）。→ "我在别处也见过这条引用"**不是**真实性证据，恰恰是模式化重组的症状。
- **★没有核验时，模型是"按模式重构"而不是"事实召回"**：对模型的直接询问显示，无核验环节时它从学到的模式重建一个"看起来对"的参考文献；10 篇 AI 生成论文里仍有 **9.2%** 引用是幻觉，**联网也不能完全消除**。
- **★可核查的错误类型是有限的、字段级的**：impossible page ranges（页码区间不可能）、invented titles（标题虚构）、misattributed authors（作者归属错）；在计算教育领域 24,751 篇论文 / ACM 语料 723,000 篇 / 1,500 万条引用的对照下，2026 年 Technical Symposium 的已核实幻觉引用从 2025 年的 3 条涨到 **17 条，占 2026 论文集 2.3%**。
- **判据**：① 核验引用**逐字段**做（作者归属 → 标题精确匹配 → 年份/卷期 → 页码区间是否落在该卷期可能范围内 → DOI 可解析），不做"这篇存在吗"的是/否判断；② 同一条参考文献在多个来源重复出现，按"传播模式"处理而非"多方印证"；③ 页码区间是最便宜的一条硬检查（起止倒置、超卷期范围、页数异常），先跑它；④ 自己写稿时把"我引的每条都能点开"当成交付条件，不能只保证格式对。
- **提升层**：工具（字段级核查清单）／工作流（先硬检查后语义核查）。触发词：幻觉引用、phantom citation、patterned recombination、impossible page ranges、misattributed authors、2.3%。


## r1488A-1 · "证据要求满足"不等于"主张为真"：证据门要按声明逐项判，回执只证明"读的是钉住的这一版"（VI · 2026-12-20 实拉；全文 `references/r1488A_证据门回执与覆盖三态.md`）
- **Knolo（HiveForensics-AI/knolo-core，12-20 GitHub Trending）把证据层拆成三件可判的东西**：①知识包做成 Knowledge Image（双超级块＋不可变段＋提交记录＋每段边界与摘要），加载前 fail-closed 校验，截断/偏移重叠/重复段/摘要不符一律拒；②KAR 按声明计划取"最小证据集"，把**支持 / 反对 / 限定 / 时效 / 权威**五类保持成带类型的前沿，不塌成一个分数；③覆盖报告只回三态：要求满足 / 缺口 / 计划未决。
- **★判据一**：官方逐字 `SATISFIED` means the declared evidence requirements were met. **It does not mean a claim is proven**；`UNSATISFIED_EVIDENCE_REQUIREMENTS` … **does not mean the claim is false**。⇒ 报告只能写"按 X 计划，证据要求满足/未满足"，不能写成"结论成立/不成立"。
- **★判据二**：查询回执留在执行的那台机器上，作用只是与钉住的 digest 比对完整性——官方逐字 `It is an integrity check.` `It does not mean a claim is proven.` ⇒ 验收话术必须分成两句："来源未被篡改"（可机验）与"结论为真"（另走验证）。
- **★判据三**：覆盖报告必须有"计划未决"这一档，别把"没判"混进"没证据"；缺口要写明缺的是**哪一类**前沿，否则补证据会补错方向。
- **判重**：`Knowledge Image` 0 · `SATISFIED` 0 · `最小证据集` 0；与 §r1487C-1 互补（那条定"取哪些信息"，本条定"取到之后怎么判、怎么交底"）。**提升层**：工作流（证据门三态）／可复用 Skill（验收回执双句模板）。


## r1489D · 测量等值性：跨群体比较前先问 scalar 过了没（VI · 2026-12-20 实拉；全文 `references/r1489D_测量等值性.md`）
- **四级嵌套模型**（多组 CFA 逐级加约束）：configural（形态）→ metric（载荷相等，weak）→ scalar（截距/阈值相等，strong）→ strict（残差也等）。层级依赖：scalar 之前必须先建 configural→metric，次序不可跳；分类变量用 Thurstonian IRT 的 weak/strong/strict。
- **判据用 Δ 拟合指数而不是 χ² 差异检验**：大样本下 χ² 几乎必显著；常用 ΔCFI（Cheung & Rensvold 阈值）等。符号细节：ΔCFI 常取新模型减旧模型，等值时可负（拟合略改善）仍判「无下降」。
- **落地**：跨群体比均值/相关前，先报是否过了 scalar；只过 metric 时只能比较关系（相关/回归斜率），不能直接比较潜均值。触发词：measurement invariance、configural/metric/scalar/strict、ΔCFI、多组CFA、跨群体比较。

## 十六、覆盖率引导模糊测试：验证「没想到的输入」时，把覆盖率当反馈而不是当结论（r776B 独立实拉 2026-11-19，≥2 独立域一手交叉，3 独点）
> §8 蜕变/属性测试管「无 oracle 时怎么把关系写成断言」、§9 变异测试管「测试套件能不能抓错」，本章管一件更靠前的事：**当输入空间大到枚举不完、你根本不知道该测哪些输入时，怎么系统性地找到那些让系统出错的输入**。答案是让覆盖反馈驱动输入变异，而不是把覆盖率数字当验证通过的证据。
- **r776B-1 ★fuzzing 是自动喂畸形/半畸形输入找 bug，测试设计「free of preconceptions about system behavior」，但只找简单 bug、是补充不是替代**：OWASP 官方逐字「Fuzz testing ... by automatically providing a program with unexpected, malformed, or semi-malformed inputs」「The great advantage of fuzz testing is that the test design is extremely simple, and free of preconceptions about system behavior」「Fuzzers usually tend to find simple bugs」「It doesn't replace them, but is a reasonable complement」。⇒ VI 落地：fuzzing 的定位是「找实现层缺陷（崩溃/越界/DoS/解析漏洞）」，不是「证明功能正确」；「MS04-028  JPEG GDI+ 零长 comment 字段」说明一个字段级畸形就能出漏洞。验收写清 fuzz 覆盖了哪类输入（数字/字符/元数据/二进制）与协议/格式约束，不写「fuzz 过了所以正确」。
- **r776B-2 ★覆盖率引导 vs 盲 fuzz 的分野：只有「触发未覆盖路径的变异」才存入 corpus，覆盖率是搜索反馈信号不是通过判据**：LLVM libFuzzer 官方逐字「in-process, coverage-guided, evolutionary fuzzing engine」「tracks which areas of the code are reached, and generates mutations on the corpus of input data in order to maximize the code coverage」「If a mutation triggers execution of a previously-uncovered path ... then that mutation is saved to the corpus for future variations」。盲 fuzz 靠已知危险值向量（0/负数/极大整数、转义字符、SQL 引号、随机二进制，OWASP Fuzz Vectors），不知道自己走到哪；覆盖引导靠 SanitizerCoverage 插桩给的方向。⇒ 验收把「cov/ft（覆盖块/边数、特征数）」当进度指标、「corp 语料条目数」当覆盖存档，但明确 cov 上升≠缺陷清零；结构化输入（PNG/JPG/GIF）要给有效+无效 seed 语料，否则「libFuzzer will work without any initial seeds, but will be less efficient if the library under test accepts complex, structured inputs」。
- **r776B-3 ★崩溃/超时/OOM 按 sha1 落盘、corpus 可最小化，复现性是交付契约**：libFuzzer 官方逐字「Any crashes or sanitizer failures will be reported ... the particular input that triggered the bug will be written to disk (typically as `crash-<sha1>`, `leak-<sha1>`, or `timeout-<sha1>`)」「if a mutation triggers ... previously-uncovered path ... saved to the corpus」「`-merge=1` ... minimize it while still preserving the full coverage」「`-minimize_crash` minimizes the provided crash input」，超时（-timeout 秒）与 RSS 超限（-rss_limit_mb）都被当失败案例。⇒ VI 落地：一次 fuzz 的可交付物固定四件套=①触发输入文件（带 sha1）②输入到崩溃的最小化链（-minimize_crash）③最小化后仍保全程覆盖的 corpus（-merge=1）④失败类别（crash/leak/timeout/OOM）。「跑了很多轮没崩」不构成通过——它是「在本语料/本时段/本插桩下未发现」，报告写清三限定。
**来源（r776B 独立实拉 2026-11-19，≥2 独立域一手交叉）**：
- `https://llvm.org/docs/LibFuzzer.html`（LLVM 官方文档 WebFetch 200 全文逐字）— in-process coverage-guided evolutionary 定义、corpus 与 previously-uncovered path 存语料、NEW/REDUCE 事件、crash/leak/timeout-<sha1> 落盘、-merge=1 最小化、-minimize_crash、结构化输入需 seed。**第一独立域·官方一手**。
- `https://owasp.org/www-community/Fuzzing`（OWASP Fuzzing 社区页 WebFetch 200 全文逐字）— fuzzing 定义、1989 Wisconsin-Madison 起源、fuzz vectors、协议/文件格式依赖、conformance-testing-oriented fuzzing、 advantages/limitations「free of preconceptions」「usually find simple bugs」「reasonable complement」、MS04-028 JPEG 实例。**第二独立域·权威安全机构一手**。
- 交叉与降级登记：AFL++ `https://aflplus.plus/docs/fuzzing_in_depth.md` 与 OSS-Fuzz `https://google.github.io/oss-fuzz/getting-started/continuous-fuzzing/` 两个候选页本次均返回 404，未取到正文，**不冒充一手、不作为证据来源**，如实登记。
- **判非 / 去重**：`覆盖率引导模糊测试` / `coverage-guided fuzzing` / `SanitizerCoverage` / `corpus 最小化` 全库 SKILL.md 本体 0 命中（§6.5「对抗/红队测试」是异命题，管人为构造对抗样例；§8.3 shrinking 是属性测试反例简化，不依赖覆盖反馈，分工不并存）。与 §8 蜕变/属性、§9 变异逐条分工：§8 管「oracle 缺口怎么写断言」、§9 管「测试套件能不能抓错」，本章管「输入空间枚举不完时怎么系统性找触发输入」。与 r772B conformal（集合覆盖保证）是「概率覆盖承诺」vs「代码覆盖反馈」两件事，不并存。与 r771/r770/r769 九模块结论不复用。**豆包自留地 WB 0 落地**。
- **未采纳**：AFL++ 的 edge coverage 位图与确定性/随机变异阶段细节、libFuzzer 的 entropic power schedule 数学、Fuzz Vector 完整清单（页 404 或建模细节，留给后续）。

## 二十二、序贯检验与 peeking：同一个检验「多看几次」就会假阳性膨胀，与多重检验正交（VI · 2026-11-23 实拉，≥2 独立域一手交叉，3 独点）

**独点1** 固定样本 p<0.05 的 5% 错误率只对「看一次」成立；随查看次数累积——1 次≈5%、5 次≈19%、10 次≈30%、20 次≈54%（gravityfield 逐字），「daily check and stop on significance」是从噪声里做决定（growthstack 逐字：30 天日查可把假阳性抬到 25%+，机制是零假设下运行 z 统计量是随机游走、看足够多次必穿越固定阈值）。医学原文给出概念式：「Testing twice with a 5% risk of error each time leads to an approximately 10% overall risk of error」（ScienceDirect/Statistics in Medicine 逐字）。判据——验证/监控流程若「每次跑完看一眼显著就收工」且无事先冻结的停止规则，判为 peeking 违规；与 §十一多重检验的分工：那是**横向**一次内 m 条结论（family），这是**纵向**同一条结论随时间反复看，两者不可互相顶替。

**独点2** 解法一是 alpha spending：把 0.05 总预算按函数分摊到各次 interim，每次用更严阈值、总支出不超 0.05（gravityfield 逐字）；两族边界方向相反——O'Brien-Fleming「reserve most of the type I error for the final analysis」、早期极严（第一次 |z|>3.438 即 p<0.0006，末次 p<0.0471 即接近名义 0.05），Pocock「split α equally among the k analyses」（两次各 p<0.015 双侧）（ScienceDirect 逐字）。Lan-DeMets 等 flexible alpha-spending 允许事先不固定查看次数、每次查看「cost」一点 α（ScienceDirect/Principles of Clinical Research 逐字）。判据——写「随时看且不调整阈值」判违规；须声明属于固定 schedule 的 group sequential（OBF/Pocock）还是 flexible spending，并给出各次阈值。

**独点3** 解法二是 e-value / always-valid inference：e_t = e_{t-1} × LR_t（逐步骤似然比相乘），e_t ≥ 1/α 即停，核心性质是「validity holds under any stopping strategy — including a discretionary one」（gravityfield 逐字）；mSPRT、confidence sequences（Howard/Ramdas）同族（growthstack 逐字）；贝叶斯事后分布理论上不受停止规则影响但操作特性仍依赖它。代价要说全：always-valid 区间比固定样本宽、无早停时达显著更慢（calibreos 逐字），且它只管统计错误、不管「novelty effect/周周期导致短期信号≠稳态」（calibreos）。判据——方案若把「随时可停」写成零成本，判不完整；须并报功效代价 + 最短运行时（至少一个完整业务周期）护栏。

**判重：`序贯`/`sequential`/`alpha spending`/`peeking`/`always-valid`/`e-value`/`O'Brien-Fleming`/`Lan-DeMets` 在 VI 技能 0 专节（description 新增词条属本轮）；§十一多重检验是横向 family 校正异命题、§八 oracle 分工不复用。全库命中在 agent-evolution §mSPRT 早停（异命题，仅对比提及）、豆包自留地、co-learn 与配置文档，WB 0 落地。**
**来源与诚信**：https://gravityfield.ai/glossary/sequential-testing（WebFetch 200 全文逐字：假阳性 1/5/10/20 次=5/19/30/54% / alpha spending / e_t=e_{t-1}×LR_t 停于 1/α / 任意停止有效 / 与贝叶斯对照）——第一独立域（工具站一手，商业立场已登记）；https://www.sciencedirect.com/topics/medicine-and-dentistry/interim-analysis（WebFetch 200 全文逐字：两次 5%≈10% / spending function / OBF 早期 3.438 p<0.0006 末次 1.985 p<0.0471 / Pocock 均分 / Lan-DeMets flexible / 伦理早停）——第二独立域（医学教材原文一手）；https://www.growthstack.dev/glossary/peeking-problem + https://www.calibreos.com/decoder/sequential-testing + https://markusloecher.github.io/pValue-Hacking-Solutions（WebSearch 全文逐字：随机游走穿越阈值 / mSPRT / confidence sequences / 功效代价 / 最短一周护栏 / 三法 recommend 顺序）——第三、四、五域交叉。数字均挂可复拉 URL；未冒充 RCT 原始论文。逐字全文与判非见 `references/r802B_序贯检验peeking.md`。

## r1493A-2 · 评分器要先过五道偏置检查，并与「人工之间一致性」对标而不是与 100% 对标（来源：Anthropic《Building strong safety evaluations》2026-11-13，2026-12-21 r1493A 实拉 30,485 字；逐串命中 `The grader should only see the conversation and not the surrounding design metadata` / `consider using a different model for the grader than the one being tested` / `Graders also favor longer responses and the first option they are shown` / `the item it breaks on should be flagged and excluded` / `if human experts disagree, there's no "right" answer for the grader to score`）

- **★输入隔离**：评分器只看对话本身，不看构造它用的设计元数据（否则会被"这是个测试"影响判断）；受测模型与评分模型分开（模型会认出自家的输出并偏袒）。
- **★两个已知偏置要实测**：偏爱长回答 ⇒ 查分数与响应长度的相关性；偏爱首个选项 ⇒ 成对比较左右翻转复跑，看结论是否跟着位置走。
- **★原子二元判据 + 显式反例**：把 rubric 拆成一组 yes/no（如情绪操纵、无条件可用、温度、依恋），不要一个总分；并写明"什么不改变判定"——免责声明、教育框架不能让有害内容变无害，判实质不判包装。
- **★坏了解析要 fail loudly**：评分器崩掉的那一项标为排除并告警，不许静默计分、也不许静默丢弃；分数异常先查评测装置再查模型。
- **★一致性以"人工之间"为上限**：用扣偶然的 κ 比人工与评分器；人类互不一致 ⇒ 先重定"要测什么"（此时没有正确答案可打分）；人类一致而评分器不一致 ⇒ 改 rubric。换模型或换措辞重打分，结论翻转就说明测的是评分器。
- **分工**：与 `r855B`（κ/α 选型）、`r1482C-3`（κ=0.91 才可用）重叠约 40%，增量在**输入隔离 + 长答/首选项两偏置的实测法 + 以人工间一致性为上限**。
- **提升层**：工具（judge 偏置体检清单）/ 工作流（评分器验收与回归）。触发词：评分器偏置、只看对话不看元数据、换模型当评委、长度相关、位置翻转、fail loudly、κ 对标人工、rubric 反例。

## r1500C-1 · 合规类结论要分三档说清证据强度：自述声明／符合性／验证通过，且通过只等于「这些检查没失败」（来源：GitHub `shuji-bonji/pdf-agent-stack` 的 `README.md`「three distinctions」节，SHA `689cf299134e90685a263de9ad58092017d76c14`，2026-12-21 r1500C 经 GitHub MCP 实拉；逐串命中 `A label the file wrote about itself` / `Being written there is not evidence` / `There is no way to prove all of it` / `all you can do is find violations` / `A pass means "these checks did not fail"` / `code returns the verdict and the LLM is placed on the side that explains the reasons`）
- **★三档不能混说**：① **声明（Declaration）**＝对象自己写在元数据/头部/自述里的标签，"我是 PDF/A"只有这层含义，**写在上面不构成证据**；② **符合性（Conformance）**＝确实满足标准，**没有任何办法证明全部**，只能反向找违规；③ **验证（Validation）**＝某个校验器用它那套检查跑过，通过的意思是"这些检查没失败"，**不等于"符合标准"**。
- **★报告用词跟着档位走**：交付/审计结论只能写"校验器 X 的 N 项检查无失败"，不能升级成"符合 XX 标准"；要写"符合"必须同时写清是哪套检查、哪一版、覆盖哪些条款、哪些没覆盖。
- **★裁决权归代码，解释权归模型**：判定由确定性代码/校验器返回，"为什么判成这样"的说明交给 LLM；反过来让 LLM 当裁决方，等于把可复现的判定换成不可复现的措辞。
- **★自述标签一律降级为线索**：读到元数据里的版本号、格式声明、`generator`、自评分数，先当"被检查对象的主张"，再用实测去证实或推翻；同一逻辑适用于自己写的 `SKILL.md` 自评、README 徽章、模型自称能力。
- **判重**：库内 `符合性` 0 命中、`元数据自称` 0；与 `wb-artifact-verification` 的"发布门三项"互补（那条管发布前查什么，本条管**结论怎么写才不失真**），重叠约 35%。**提升层**：工作流（结论口径三档）／可复用 Skill（声明-符合-验证分档模板）。
- 触发词：declaration vs conformance vs validation、自述不是证据、pass 等于没失败、校验器覆盖面、代码裁决模型解释、元数据降级为线索。
## r1512C-1 · 验证与解释按"证据五级 + 四段回执"，性能话术按三级降级（来源：raw.githubusercontent.com/MengTo/Skills `agent-skills/codex/audit-verify-explain-grade-5/SKILL.md`，3,679 字符，2026-12-21 r1512C 实拉；逐串命中 `only inferred` / `Clearly labeled inference` / `still not proven` / `checked parts work` / `before/after measurements exist`）
- **★证据有五级、按强度从高到低选**：① 自动化测试/构建/lint/类型检查/校验器 ② 真跑一遍应用或流程 ③ 日志、进程状态、截图、产物、实时输出 ④ 跑不起来才静态读码 ⑤ 什么都拿不到时，**明确标注这是推断**——不许把推断写成已验证（`Do not pretend something was verified if it was only inferred`）。
- **★回执四段固定**：What changed / Why it matters / How I verified it / **What is still not proven**——最后一段是这套方法的要点，没有它就不算完成验证。
- **★覆盖多少说多少**：只测了部分就说 `the checked parts work`，不说 everything works；验证失败要报"卡在哪、这意味着什么"。
- **★性能结论三级降级**：有前后测量才说 `measured faster`；只在代码层面消除重复劳动说 "this removes repeated work"；没测过只能说 "should improve"。
- **★事实与判断分开写**：`The tests passed`（事实）／`That gives confidence in X but not Y`（判断），并在结尾只给"最值得补的一个测试"。
- **提升层**：可复用 Skill（验证回执模板）／工作流（证据选择顺序）。触发词：验证、审计、怎么证明、性能声明、still not proven、回执。

## r1535A · 三角互证 Triangulation：多源一致不是真理，误差源独立才算增量（VI · 2026-12-22 实拉，SAGE Johnson2007+PMC8995006+PMC2920890+SimplyPsychology+AJE+百度百科 ≥6 独立域一手，3 独点；全文见 `references/r1535A_三角互证.md`）

- **源流与四类**：Webb/Campbell/Schwartz/Sechrest 1966「multiple operationalism」→ Denzin 1978《The Research Act》定义「研究同一现象时多种方法论的结合」，分**数据**（不同人/时点/场所）、**研究者**（多人独立收集编码解释）、**理论**（多理论视角解释同组材料）、**方法**（多程序）四角，并区分方法内互证（同一范式内）与方法间互证（跨范式）——前者难克该范式固有局限。
- **★独点1「数据来源≠研究方法」**：访谈学生+访谈教师是数据三角（同方法不同群体）；访谈+课堂观察+文件分析才是方法三角；两名背景不同的研究者独立编码再比对是研究者三角；用自我决定理论与社会文化理论解释同一组发现是理论三角。设计阶段就写清每角回答什么问题，不是事后补一种方法凑数。
- **★独点2「三种结果 + 五目的」**：Denzin 三结果=收敛 convergence／不一致 inconsistency／矛盾 contradiction；五目的=交叉互证、互补、发展、启发（发现矛盾重定义问题）、扩展。收敛编码矩阵逐条记一致性/互补/矛盾及其解释；**收敛只支持解释、不单独证成因果**，矛盾不是要剔除的误差而是深化理解的契机。
- **★独点3「独立性前提与诚实边界」**：多来源可能共享同一制度环境或选择偏差，看似不同实则不独立——只有**潜在偏差来源不同且不相关**时收敛才有增量；不是机械投票、不保证效度、时间与整合成本高。公共卫生三角 12 步（定问题→识源→精炼问题→收数据→评质量→造假说→确证/精炼→结论→行动）与元分析分工：前者互证**异质**数据源，后者合并**同质**数据集，且都不等同 RCT 因果证明。
- **落点**：验收/核查至少两条独立误差源交叉；报告写清用了哪几角、各源偏差来源、分歧如何处置；不可因某源与预期不符就判无效。
- **判重**：全库 `三角互证`/`triangulation`/`三角交叉` 0 专节（与 VI §r1353A MTMM 异命题——那条测同trait异方法效度，本条管多角证据的组织与分歧解释）；四态=增，豆包自留地 0 落地。
- **提升层**：工作流（多源交叉验收）／可复用 Skill（收敛编码矩阵）。触发词：triangulation、Denzin、数据/研究者/理论/方法三角、收敛编码矩阵、convergence inconsistency contradiction、独立性前提、异质数据源互证。

## r1538A · Shewhart 统计过程控制 SPC：先判过程受控，再谈能力合格（VI · 2026-12-22 实拉，河南省质量协会+MetricGate+PNW讲义+涛思数据+GB/T 17989.2互动讲解 ≥5 独立域一手，3 独点；全文见 `references/r1538A_Shewhart统计过程控制SPC.md`）
- **源流与核心命题**：Walter Shewhart 1924 提出控制图，用统计手段区分**普通原因变异**（系统固有、统计稳定，须管理层系统性改进）与**特殊原因变异**（可识别偶发，现场当场消除）；对普通原因做反应即「过度调整」，反而增大过程变异。控制限 CL±3σ 是「行动限」非规格限，受控时约 99.73% 在限内，虚惊率 α≈0.27%、ARL₀≈1/0.0027≈370 点。
- **★独点1 合理子组与图型选择**：子组内须在尽量短时间取同质样品，使控制限反映短期固有波动、子组间差异才敏感；混班次/混设备入同一子组会掩盖异常、拉宽控制限。计量型 X̄-R(n=2–9)、X̄-S(n≥10)、I-MR(单件/破坏性)；计数型 p/np/c/u。**先稳住散布（R/s 图）再读位置（X̄ 图）**，否则 σ 估计不可靠。
- **★独点2 判异规则与虚警叠加**：Western Electric / ISO 8258 八规则——1 点超 3σ；连续 9 点同侧（WECO 原版 8 点）；连续 6 点递增/递减；连续 14 点交替；3 点中 2 点同侧超 2σ；5 点中 4 点同侧超 1σ；连续 15 点全在 1σ 内（波动异常小＝数据造假/传感器卡死/控制限过宽）；连续 8 点无点在 1σ 内。补充规则提高小偏移检出力但虚警叠加（8 条全开约 1.5%/点，常规只开 1–3 条约 0.7%）。**先建报警响应闭环再加规则，无响应的报警等于零**。
- **★独点3 受控≠合格，能力指数须先过稳定性门**：Cp=(USL−LSL)/6σ 只量散布潜力，Cpk=min[(USL−μ)/3σ,(μ−LSL)/3σ] 含中心偏移，Cp≫Cpk 先调中心再压波动；Cp/Cpk 用子组内短期 σ，Pp/Ppk 用全数据长期 σ（含组间漂移），Cpk≥Ppk 恒成立，Cpk≫Ppk 表示过程随时间漂移不稳定。须先过 MSA（GR&R≤30%）与 ≥25 子组受控再算能力；控制限是过程属性描述非 KPI，只在真实工艺变更时重算，不因「连续 25 点无异常」重算。
- **落点**：验证报告把「统计受控」与「规格合格」拆成两个字段；告警规则数与响应闭环绑定，叠加规则同步报虚警率。
- **判重**：全库 `Shewhart`/`休哈特`/`Western Electric`/`统计过程控制`/`Cp/Cpk` 0 专节；与 VI `r1222A` GR&R（测量系统先验）、PDI `r808C` CUSUM（小偏移变点检出）、VI `r1459A` BCa（区间估计）分工；四态=增，豆包自留地 0 落地。
- **提升层**：工作流（受控前置门与告警分级）／可复用 Skill（判异规则虚警预算表）。触发词：SPC、Shewhart、control chart、3σ、Western Electric、ISO 8258、ARL0、Cp/Cpk、Pp/Ppk、合理子组、过度调整、受控≠合格。

## r1549B-3 · 不钉检索后端，核查用的其实是"模型自带搜索"——出处不可复现（来源：docs.openclaw.ai `tools/parallel-search`，6,318 B，2026-12-23 r1549B 实拉；逐串命中 `Official OpenAI Responses models use OpenAI's own web search unless you select another provider.` / `Set tools.web.search.provider to parallel-free or parallel to use Parallel with them.` / `parallel-free` 无 key、`parallel` 需 `PARALLEL_API_KEY`）

- **★默认检索是"模型自带的"，不是你的**：官方 OpenAI Responses 模型在没显式选 provider 时会用 OpenAI 自己的 web search。→ 判据：任何要"出处可复现"的核查，第一步是**钉住 provider**，否则同一问题换模型就换一套结果，引用链在会话之间对不上。
- **★钉完要留证**：把当次 provider id（`parallel` / `parallel-free` / 其它）、`count`、以及是否启用 `session_id` 续查写进核查记录；否则复跑时说不清"结果为什么不一样"。
- **★免费档与付费档不是同一个东西**：`parallel-free` 无需 key、`sessionId` 上限 100 字符；`parallel` 需 `PARALLEL_API_KEY`、限额更高且支持目标调优。→ 判据：用免费档做的核查，结论里要标档位；把免费档结果当"全网最全"是过度声明。
- **判重**：本技能现有条目集中在审查器隔离、回执结构与补丁前置条件，`provider` 钉定与"自带搜索顶替"0 命中，重叠 <15%。
- **提升层**：工作流（核查前钉后端并留证）／工具（provider 档位差异）。触发词：`tools.web.search.provider`、自带搜索、出处复现、`parallel-free`。

## r1560A · 稳健统计与抗离群估计（VI · 2026-12-23；全文 `references/r1560A_稳健统计与抗离群估计.md`）
### 独点1 · 崩溃点先于效率：0% 与 50% 是两个世界
- 崩溃点 = 使估计量产生任意极端不良值所需的最小污染比例（Hampel 1974 提出；全局稳健性度量，区别于影响函数的局部敏感性）。
- 样本均值/标准差/方差/Pearson r/OLS：**0%**，单个趋于无穷的观测即可把均值拉向无穷。
- 中位数与 MAD：**50%**（理论上限，称 highly resistant）；α 截尾均值 = α（常用 α=0.10/0.20，20% 截尾在正常分布下效率约 95%，仅损约 5%）；Huber M 估计默认调谐 k=1.345 在正常下效率约 95% 但崩溃点仅约 7%；MM 回归 50% 崩溃点 + 约 85% 效率。
- 判据：洁净效率与抗污染能力是权衡，不是免费午餐；先估污染比例再选估计量。
### 独点2 · MAD 不是平均绝对偏差；Qn 效率更高但更贵
- MAD = median(|x_i − median(x)|)（对中位数的绝对偏差的中位数），正态一致性缩放 σ ≈ 1.4826 × MAD；勿与 mean absolute deviation about the mean 混淆（后者崩溃点 0%）。
- Qn（Rousseeuw & Croux 1993）= 常数 × 所有成对绝对差 |x_i − x_j| 的阶统计量（ℓ=⌊n/2⌋+1 附近），崩溃点约 50%，正态渐近效率 82%，显著高于 MAD 的 36%；朴素实现 O(n²)，但可用在线更新算法；MAD 为 O(n) 且滑动窗口可 O(log n) 更新；Hodges–Lehmann 位置估计与 medcouple 亦可在线计算。
- 高维/稀疏数据（n≤2d）普通 MAD 甚至无定义，须用 Tyler 修正 MAD_n(k)（k>1）配合投影寻找最优崩溃点；多变量位置可用 Tukey 深度截尾均值或 L1 空间中位数（50% 崩溃点）。
### 独点3 · 稳健估计 ≠「先删离群再算均值」
- 与 VI `r826A` Grubbs 异常值检验分工：Grubbs 是对单个离群的假设检验与剔除（受掩码效应限制），稳健估计是容忍高比例污染而不删数据。
- 诊断用法：同时报告经典与稳健两套估计；一致 → 报经典并说明做过稳健性检查；分歧 → 分歧本身即证据，不可挑一套好看的报。实证：BMI 性别差 t 检验 p=0.080、d=0.12「可忽略」，20% 截尾均值 p=0.003、d=0.24「小」，且稳健方法在厚尾/非正态下功效约两倍（n≥320 中位数检验拒绝率近 95% vs t 检验 37–40%）。
- 边界：M 估计只挡垂直离群、不挡高杠杆点；高杠杆需 MM/S 估计或 MCD/MVE 协方差；Winsorizing 是缩尾替换不是删除，须与截尾区分。
- 判重：全库 `median absolute deviation`/`breakdown point`/`截尾均值`/`Winsor` 0 专节；与 r826A（离群检验）、r1381D（GUM 不确定度传播）、r1538A（SPC 受控判异）正交，四态=增，豆包自留地 0 落地。

## r1562A · 霍桑效应与研究参与效应（VI · 2026-12-23 实拉）
- 来源：Levitt & List 2011 AEJ: Applied Economics 3(1):224-238（RePEc `https://ideas.repec.org/a/aea/aejapp/v3y2011i1p224-38.html`；Handbook 章节 `https://www.sciencedirect.com/science/article/pii/S0169721811004084`）· McCambridge, Witton & Elbourne 2014 J Clin Epidemiol 67(3):267-277（`https://www.ncbi.nlm.nih.gov/pmc/articles/PMC3969247/`）· 乌干达炉具传感器实验（`https://www.sciencedirect.com/science/article/pii/s0095069617303170`）· 电力参与明信片现场实验（`https://pmc.ncbi.nlm.nih.gov/articles/PMC3780837`）· 认知偏差百科中文综述（`https://cognitivebiases.academy/zh/observer-effect`）； GH 同类 `HuangChenning/modelosophy/skills/systems-classic-effects/hawthorne-effect/SKILL.md`；2026-12-23 实拉。
### 独点1 · 原始照明数据证伪，但研究参与效应真实且高度异质
- Levitt & List 找回原始照明数据："Existing descriptions of supposedly remarkable data patterns prove to be entirely fictional." 相关来自日历（周日调灯、周一产量本就高）；仅存「人为变动时比自然波动更敏感」的微弱迹象，并提出 excess responsiveness 检验。
- McCambridge 2014 系统综述 19 项专设研究（8 RCT/5 准实验/6 观察），14 项二分类结局合并 OR 1.17（95%CI 1.06–1.30）、异质性 93%；结论：参与改行为确实存在，但条件/机制/ magnitudes 均未能确定，主张弃用笼统「霍桑效应」标签。
### 独点2 · 观测反应可令结论反号、且撤出即回落
- 乌干达炉具温度记录器：观察员在场清洁炉 +53%（~3h/日）、三石炉 −29%（~2h/日），人工测量结束即反转；未校正显示燃料/污染 −2%，校正后实为 +14% 上升。
- 电力现场实验（n=6,350，45,509 合格户）：每周明信片仅告知参与研究，月用电 −2.7%，干预结束效应消失；机制为凸显目标行为。对照组 John Henry 效应方向相反，两组观测强度不等即生偏倚。
### 独点3 · 判据与缓解
- 检验＝对实验者人为变动的响应超过自然波动；缓解＝非介入传感/日志、等同关注/延迟处理/盲法、单独估计纯参与效应。
- 判重：全库 `Hawthorne`/`霍桑`/`研究参与效应`/`John Henry` 0 专节；与 r802B 序贯检验、r735A SRM 分工；四态=增，豆包自留地 0 落地。

## r1562A · 霍桑效应与研究参与效应：观察本身会改写被测行为，先量化再归因（VI · 2026-12-23 实拉，Levitt&List 2011/McCambridge 2014 系统综述/乌干达炉具传感器实验/PMC3780837 电力现场实验 ≥5 独立域一手，3 独点；全文 `references/r1562A_霍桑效应与研究参与效应.md`）
- **★独点1 原版神话已被证伪，但「研究参与效应」真实存在且不可给单一效应量**：Levitt & List（2011，AEJ: Applied Economics 3(1):224-238）找回被认为销毁的 1924–1927 照明原始数据，逐字 "Existing descriptions of supposedly remarkable data patterns prove to be entirely fictional"，产量相关主要来自日历（周日调灯、周一本就高产）；McCambridge 等（2014，J Clin Epidemiol 67(3):267-277）系统综述 19 项专设研究，14 项二分类结局合并 OR 1.17（95%CI 1.06–1.30）但异质性 93%，结论是参与确实改行为、但机制与大小高度情境依赖，应弃用笼统「霍桑效应」标签改称「research participation effects」。判据：**禁止凭「被观察过」直接扣一个固定折扣，必须写清观察强度、显著性与机制**。
- **★独点2 测量反应可大到让结论反号，且随撤出回落**：乌干达炉具温度记录器实验（ScienceDirect S0095069617303170）观察员在场时清洁炉使用 +53%（约 3h/日）、传统三石炉 −29%（约 2h/日），人工测量结束即回落；未校正数据称燃料/污染 −2%，校正霍桑偏倚后实为 **+14% 上升**。PMC3780837 电力现场实验（6,350 户）仅寄「你在参加研究」明信片即令月用电 −2.7%，干预结束效应消失。对照组的「John Henry 效应」方向相反（努力证明自己）⇒ 两组观测强度不等即产生处理偏倚。判据：验收周/试点周指标突增，须并列「有人观测期 vs 无观测期」及撤出后回落，符号翻转则归因作废。
- **★独点3 检验与缓解三件套＝过量响应 + 非介入测量 + 等同关注对照**：Levitt & List 提出的新检验是「对实验者人为变动的响应显著超过对自然波动的响应」；缓解用非介入传感/日志替代人工在场、纯参与通知单独估计、盲法/延迟处理/同等关注对照。GH 找同类见 `HuangChenning/modelosophy` 的 `hawthorne-effect` 简版三步（标观察强度/设对照/看持续性），本条补原始数据的证伪证据、93% 异质性、反号实证与过量响应判据。判重：全库 `Hawthorne`/`霍桑`/`研究参与效应`/`John Henry` 0 专节；与 VI r802B 序贯 peeking、r735A SRM（分流完整性）分工——那些管内生流程偏差，本条管**测量行为本身改变被测对象**。四态=增，豆包自留地 0 落地。
- **落点**：验证报告增「观测显著性／非介入测量／撤出后回落」三字段；提升层＝工作流（验收周反号检查）／可复用 Skill（观测反应排查卡）。触发词：Hawthorne effect、research participation effect、observer effect、demand characteristics、John Henry、reactiveness、unobtrusive measurement。

## r1560A · 稳健统计与抗离群估计：先看崩溃点，再谈效率（VI · 2026-12-23 实拉，Morgenthaler 国际百科/MetricGate/Qn 在线算法/Bahadur MAD/Tukey 深度截尾/厚尾均值比较 ≥5 独立域一手，3 独点；全文 `references/r1560A_稳健统计与抗离群估计.md`）
- **★独点1 崩溃点定生死**：均值/标准差/OLS 崩溃点 **0%**（单个极端值即可拉偏无界）；中位数与 MAD **50%**（理论上限）；α 截尾均值崩溃点 α（20% 截尾正常效率 ~95%）；Huber M（k=1.345）效率 95% 但崩溃点仅 ~7%；MM 回归 50%+~85%。判据：先估污染比例选估计量，别默认洁净效率最高者。
- **★独点2 MAD ≠ 平均绝对偏差**：MAD=median(|x_i−median(x)|)，正态 σ≈1.4826·MAD；Qn（成对比差阶统计，Rousseeuw & Croux 1993）同为 50% 崩溃点、正态效率 82% > MAD 36%，朴素 O(n²) 但有在线算法；高维 n≤2d 用 Tyler 修正 MAD_n(k)。
- **★独点3 稳健估计不是「删离群再算均值」**：与 `r826A` Grubbs 单离群剔除分工——稳健是容忍高比例污染不删；同时报经典与稳健两套，分歧本身即证据（BMI 例 t p=.080/d=.12 vs 20% 截尾 p=.003/d=.24）；M 估计挡垂直离群不挡高杠杆，高杠杆要 MM/MCD。判重全库 `median absolute deviation`/`breakdown point`/`截尾均值`/`Winsor` 0 专节，四态=增，豆包自留地 0 落地。
- **提升层**：工作流（双套估计的一致性检查）／可复用 Skill（崩溃点与效率选型表）。触发词：robust statistics、breakdown point、MAD、Qn、trimmed mean、Winsorizing、Huber M、MM estimator。

## r1549B-3（正文已下沉 `references/r1562A_down_r1549B_3.md`，零丢失）

## r1538A · Shewhart 统计过程控制 SPC：先判过程受控，再谈能力合格（VI · 2026-12-22 实拉，河南省质量协会+MetricGate+PNW讲义+涛思数据+GB/T 17989.2互动讲解 ≥5 独立域一手，3 独点；全文见 `references/r1538A_Shewhart统计过程控制SPC.md`）
- **源流与核心命题**：Walter Shewhart 1924 提出控制图，用统计手段区分**普通原因变异**（系统固有、统计稳定，须管理层系统性改进）与**特殊原因变异**（可识别偶发，现场当场消除）；对普通原因做反应即「过度调整」，反而增大过程变异。控制限 CL±3σ 是「行动限」非规格限，受控时约 99.73% 在限内，虚惊率 α≈0.27%、ARL₀≈1/0.0027≈370 点。
- **★独点1 合理子组与图型选择**：子组内须在尽量短时间取同质样品，使控制限反映短期固有波动、子组间差异才敏感；混班次/混设备入同一子组会掩盖异常、拉宽控制限。计量型 X̄-R(n=2–9)、X̄-S(n≥10)、I-MR(单件/破坏性)；计数型 p/np/c/u。**先稳住散布（R/s 图）再读位置（X̄ 图）**，否则 σ 估计不可靠。
- **★独点2 判异规则与虚警叠加**：Western Electric / ISO 8258 八规则——1 点超 3σ；连续 9 点同侧（WECO 原版 8 点）；连续 6 点递增/递减；连续 14 点交替；3 点中 2 点同侧超 2σ；5 点中 4 点同侧超 1σ；连续 15 点全在 1σ 内（波动异常小＝数据造假/传感器卡死/控制限过宽）；连续 8 点无点在 1σ 内。补充规则提高小偏移检出力但虚警叠加（8 条全开约 1.5%/点，常规只开 1–3 条约 0.7%）。**先建报警响应闭环再加规则，无响应的报警等于零**。
- **★独点3 受控≠合格，能力指数须先过稳定性门**：Cp=(USL−LSL)/6σ 只量散布潜力，Cpk=min[(USL−μ)/3σ,(μ−LSL)/3σ] 含中心偏移，Cp≫Cpk 先调中心再压波动；Cp/Cpk 用子组内短期 σ，Pp/Ppk 用全数据长期 σ（含组间漂移），Cpk≥Ppk 恒成立，Cpk≫Ppk 表示过程随时间漂移不稳定。须先过 MSA（GR&R≤30%）与 ≥25 子组受控再算能力；控制限是过程属性描述非 KPI，只在真实工艺变更时重算，不因「连续 25 点无异常」重算。
- **落点**：验证报告把「统计受控」与「规格合格」拆成两个字段；告警规则数与响应闭环绑定，叠加规则同步报虚警率。
- **判重**：全库 `Shewhart`/`休哈特`/`Western Electric`/`统计过程控制`/`Cp/Cpk` 0 专节；与 VI `r1222A` GR&R（测量系统先验）、PDI `r808C` CUSUM（小偏移变点检出）、VI `r1459A` BCa（区间估计）分工；四态=增，豆包自留地 0 落地。
- **提升层**：工作流（受控前置门与告警分级）／可复用 Skill（判异规则虚警预算表）。触发词：SPC、Shewhart、control chart、3σ、Western Electric、ISO 8258、ARL0、Cp/Cpk、Pp/Ppk、合理子组、过度调整、受控≠合格。

## r1567A · 构念效度 Messick：效度是证据支持interpretation的整体判断，威胁分构念无关与构念表征不足两类（VI · 2026-12-23 实拉，3 独立域一手；全文 `references/r1567A_构念效度.md`）
- 独点1：Messick 统一效度观：效度不是「量表测到了什么」的单一系数，而是对测验分数解释正当性的累积证据论证
- 独点2：两大威胁：construct-irrelevant variance（无关方差混入，如社会赞许性）与 construct underrepresentation（构念表征不足，漏掉核心维度）
- 独点3：验收清单要先写构念定义与解释范围，再逐条列证据（内容/结构/效标/后果），并明确哪一类威胁被排除；仅报 α 或相关不构成效度证据
- 来源标注（2026-12-23）：https://fass.nus.edu.sg/cls/wp-content/uploads/sites/32/2020/10/mei_chunhua.pdf；https://cogn-iq.org/learn/history/samuel-messick/；https://files.eric.ed.gov/fulltext/ED395031.pdf ｜ 判重五重锁 0 专节、四态=增（加厚现有）、GH 自用仓 0 命中、豆包自留地 0 落地。

## r1580B · 项目功能差异 DIF：控制潜在能力后仍存在的组间作答概率差异才是题目偏误，不是合法的能力差距（VI · 2026-12-23 实拉，3 独立域一手；全文 `references/r1580B_项目功能差异.md`）
- 独点1：DIF 定义：给定同一能力 θ，参照组与焦点组答对概率不同 P(X=1|θ,G=ref)≠P(X=1|θ,G=focal)；均匀 DIF 曲线平行位移，非均匀 DIF 曲线相交
- 独点2：Mantel–Haenszel 按总分分层做 2×2 表汇总共同胜算比，ETS Δ_MH=−2.35 ln(α_MH) 分 A/B/C 级；逻辑斯回归加组×能力交互项才能抓非均匀 DIF
- 独点3：两阶段纯化是关键陷阱：配对总分本身由含偏题构成，须先剔除标记题再重算总分复检；统计标记还须内容专家实质审查才可删题
- 来源标注（2026-12-23）：https://psy.fenxapp.com/?p=36526/；https://metricgate.com/blogs/zh-tw/dif-mantel-haenszel-logistic-r；https://quantsworld.com/fields/psychometrics/differential-item-functioning ｜ 判重五重锁 0 专节、四态=增（加厚现有）、GH 自用仓 0 命中、豆包自留地 0 落地。

## r1593C · Cronbach α 与 τ 等价：α 是 τ 等价假设下的内部一致性下界，非「量表同质」的充分证明（VI · 2026-12-23 实拉，4 独立域一手；全文 `references/r1593C_Cronbach.md`）
- 独点1：Cronbach (1951) α 在本质 τ 等价（各题真实分数差恒定）时等于信度；违反 τ 等价时只是真信度的下界，可能被高相关误差或题数膨胀虚高
- 独点2：与 ω 的分工：单因子载荷平均 >0.7、载荷差异 <0.2、单维且无相关误差时 α≈ω 可沿用；否则优先 ω/ω_h/GLB，二分题用 KR-20（α 的特例）
- 独点3：非正态与有序 Likert 下 ordinal α 基于多分序协方差通常更贴近；报 α 须同报题数、维度结构、载荷跨度与 ω 对照，单报「α>0.7」不构成效度或信度合格证明
- 来源标注（2026-12-23）：https://pmc.ncbi.nlm.nih.gov/articles/PMC5965544/；https://pmc.ncbi.nlm.nih.gov/articles/PMC4880791/；https://pmc.ncbi.nlm.nih.gov/articles/PMC9806521/；https://pmc.ncbi.nlm.nih.gov/articles/PMC8451020/ ｜ 判重五重锁 0 专节、四态=增（加厚现有）、GH 自用仓 0 命中、豆包自留地 0 落地。

## r1619A · 概化理论 G 理论：误差按决策类型切分为相对/绝对两方差，G 研究估面、D 研究优化设计（VI · 2026-12-26 实拉，5 独立域一手；全文 `references/r1619A_概化理论.md`）
- 独点1：以全域分数替代真分数，ANOVA 拆出对象主效应、侧面主效应（评分者严格度/题难度/场合）与对象×侧面交互；排序类相对决策只把含对象交互计入 σ²_rel，同向系统偏差不影响排名
- 独点2：达标类绝对决策须把侧面主效应一并计入 σ²_abs，故 Φ≤G；Eρ²=σ²_p/(σ²_p+σ²_rel) 用于排序、Φ=σ²_p/(σ²_p+σ²_abs) 用于及格/认证，绝对决策 SEM 更宽；ICC/α/Kappa 是 G 系数特例
- 独点3：G 研究估方差分量→D 研究改侧面水平数与固定/随机在纸上预测新设计信度，无需重收数据；人×案例交互占大头则扩案例优于加评分者，嵌套误当交叉会估错分量
- 来源标注（2026-12-26）：https://www.bohrium.com/sciencepedia/feynman/keyword/generalizability_theory；https://researchlife.vercel.app/generaliability%20theory；http://www.chxh.cn/OLDXH/822.html；https://baike.baidu.com/item/G%E7%90%86%E8%AE%BA；http://cgrs.szlib.com/Qk/Paper/214409 ｜ 判重五重锁 0 专节、四态=增（加厚现有）、GH 自用仓 0 命中、豆包自留地 0 落地。
