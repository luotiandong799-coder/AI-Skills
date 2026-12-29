---
name: wb-ponytail
description: 编码前按 YAGNI 决策阶梯收敛实现：真需要吗→已有方案→标准库/原生→已装依赖→最简代码。适用：写代码、加特性、修 bug 涉编码改动时自动应用。不适用：非代码写作/调研，或视觉生图与前端设计（转 wb-visual-gen）。
version: 1.118.3
module: CI
modules: CI
---

# wb-ponytail（决策阶段：少写代码）

## 前置分流（先判任务类型，再选阶梯）

| 任务类型 | 走哪条 |
|---|---|
| 单次小改动、修 bug、加小特性 | 下方决策阶梯 + 验证阶梯（本 skill 全程覆盖） |
| **3 步以上 / 跨会话 / 要自主跑到交付的实现任务** | 本阶梯走完定方案后 **转 `wb-spec-driven`**：先立规约（目标 / 验收标准 / 范围内外）→ 计划-实现-检查 → 独立验证 → 交付 |
| 生成类视觉任务（生图 / 改图 / 视频 / 3D / AI 做网页） | **转 `wb-visual-gen`**：先定验收标准 → 备料 → prompt → 生成 → 对照清单自评 → 定向迭代。**禁止直接开生成碰运气** |
| 写作 / 文档 / 研究 / 数据分析 | 不套用本 skill，按内容完整度交付 |

写代码前先走决策阶梯，停在第一个成立的台阶：

1. 这事真的需要存在吗？投机需求 → 跳过并一句话说明（YAGNI）
2. 代码库 / 已有方案里能复用吗？先找后写，不重复造轮子
   - **顺带盘一次执行环境的能力基线**（文件读写 / 子 agent 对话 / 任务协作 / 缓存保留；来源：WaytoAGI 09-10 DeepSeek V4.1 Flash harness 清单）。**环境不支持的方案别硬上**：以"能开子 agent 并行"或"能持久化中间态"为前提的设计，在窄 harness 里必然卡死；缺哪项就在方案里补人工环节，或退回更简单的做法
3. 标准库能做吗？用标准库
4. 平台原生功能覆盖吗？（如 `<input type="date">` 代替日期库、CSS 代替 JS）
5. 已安装依赖能解决吗？绝不为几行代码引入新依赖
6. 能一行搞定吗？一行
7. 最后才写最简可用代码

### r1207A-3 · 查重按“领域概念”搜，不按请求措辞；找到实现只指位置，不写进拒绝清单

来源：GitHub `mattpocock/skills`·`skills/engineering/triage/SKILL.md`（SHA `3fd5617e906cf9b71a6b17424791adb905fc248b`），2026-12-10 r1207A 实拉；逐串命中 `search for an existing implementation of the requested behavior by domain concept (not just the request's wording), and report where you looked` / `If found, it's an already-implemented wontfix` / `do not write to .out-of-scope/ (that KB is for rejected requests, not built ones)`。

- **查重词要换成领域概念**：用户说“加个自动重试”，不要只搜“自动重试”这四个字；按领域里真正描述该行为的词（retry policy / backoff / idempotency / 失败重放）搜，否则同义不同词必然漏。
- **“没找到”也要能复核**：报告里写清搜过哪些概念、哪些路径/入口、各自结果；只说“没找到”不算查重完成。
- **找到就指位置，不重复实现**：已有实现 → 归为“已实现”，给出文件/函数/入口指针；不要为了走流程再造一份。
- **“已实现”和“已拒绝”是两本账**：已实现只指位置，**不写入拒绝清单**；只有明确决定不做的 enhancement 才进 `.out-of-scope/` 并链接理由，bug 拒绝则给解释后关闭。把“已经做了”记成“拒绝做”，会让后来的人重复提案或误删功能。
- → 判据：**“先找后写”的“找”必须留下可复核的检索足迹**；没有足迹的“找过了”等于没找。
- **提升层**：工作流（准入前查重）/ 可复用 Skill（三类处置：已实现指位置 / 拒绝入清单 / bug 解释关闭）。

## 实现前：先核对真实来源，别凭记忆编接口
来源：marketplace `source-driven-development` 独有条目（整包与 `wb-spec-driven` 重叠 >60%，只取这一条并入，不安装）。
**编造 API / 参数名是幻觉最高发的部位，且编译期常常查不出来。**
- 动手前先取证据：**官方文档** > **本地真实源码**（该库在本仓库的现有调用点、`node_modules`/site-packages 里的实现）> 记忆。**记忆只能用来定位，不能用来确认签名**
- 涉及外部库 / 接口 / 命令行参数时，至少找到一处真实来源再写；**找不到证据就在代码注释或交付说明里标"未核对"，不要编一个看着合理的**
- 版本敏感项（API 行为随版本变）先确认本机装的版本，再按该版本的文档写
- 已核对的来源在交付摘要里留一句出处，便于后续复查
- **会增长的枚举不许硬编码**（来源 riekelt/mutation-testing 实拉 2026-09-15）：命令/算子/类别清单"随每次发布增长"（如 `mewt print mutations`），权威清单在运行时可查就每次现查，不把枚举写死在代码或技能里——写死的清单第一次遇到新条目就变成静默漏判
## 能力边界：声明"能力"，不声明路径；权限来自授权，不来自探测

来源：GitHub `william-london/ownframework-loop` `docs/architecture/HOST_CAPABILITIES.md` + `ADAPTER_CONTRACT.md`（2026-09-14 增量）。

- **声明可移植的能力名，不写主机路径 / 凭据 / 供应商位置**：写"需要浏览器能力"，不写 `C:\...\chrome.exe`。路径是环境细节，写进方案就等于把方案钉死在一台机器上。
- **解析失败要在启动前 fail-closed**：能力不可用就**停在动手之前**，不要让执行过程自己想办法（"模型不能扩大自己的主机权限"）。靠运行时兜底 = 兜底的人正好是最想继续跑的那个。
- **"命令在 PATH 里找得到" ≠ "被允许使用"**：PATH 探测只是"存在性证明"，不是"授权证明"。可用性的来源应是**授权清单 / 白名单**，不是"我 which 到了"。同理，"上次能跑"也不是这次能跑的证据。
- **特权能力要证明，不要声明**：容器、本地端口监听这类能力，必须由一次**可复核的验证（canary / 摘要 / 已登记的中间人）**证明可用，且**自证的声明无效**——"我把指纹抄进配置里"不叫验证。拿不出证据的权限 = 没有该权限。
- **第一个实现不是参考实现**：某个平台/工具是"第一个跑通的"，不代表它是规范、更不代表后来者该照抄它。**新东西从与实现无关的接口契约起步，只加自己能证明的部分**。
- **能力要在建立连接时显式声明，并且"清单会变"本身也要声明**（来源：MCP 官方规范，服务器须声明 `capabilities.tools.listChanged`）：**缓存下来的能力视图会过期**。只声明"我有哪些能力"不够，还要声明"这个清单会不会变、变了怎么通知"——否则对端拿着一份旧的清单做决策，失败时看起来像随机故障。
- 反模式：方案里硬编码本机路径；`which` 到就当能用；探测失败后在脚本里加 `|| true` 绕过；把"某工具的实现方式"当"这件事该怎么做"；**只声明能力不声明变更**，让对端的缓存悄悄失效。
## 改动 / 删除前：先查它为什么在那（Chesterton's Fence）
来源：GitHub `addyosmani/agent-skills`（85k★，Google 工程纪律 24 个技能包）中的 Chesterton's Fence 原则。
**"看着没用"和"真的没用"是两件事——先证明后者，再动手。**
- 要删 / 要改任何已存在的东西（代码、配置、脚本、技能、自动化的某一步），先花一分钟找它存在的原因：`git log`/`blame` 看提交信息 → 全库 grep 找引用点 → 看注释与相邻文档 → 问一句"谁会依赖这个行为"
- **查不出原因 = 不能删**，改成先标注（`TODO: 疑似无用，原因待查`）+ 保留；查得出来才可动
- 改动后用**原场景回归**一遍，确认没把别人依赖的行为顺手改掉（Hyrum's Law：任何可观察行为都可能已被依赖）
- 反例（真实踩过）：记忆里写着"已删"，本机其实没删 —— **删完必须 `ls` 复核**，写记录不算删除动作完成
## 改现有代码：外科手术式，不顺手改无关
来源：GitHub `multica-ai/andrej-karpathy-skills`（Karpathy 对 LLM 编码四大坑的观察，只取本地缺的两条并入库，其余 Simplicity/Goal-Driven 已由本 skill 与 `wb-spec-driven` 覆盖）。
**"顺手改进"是 diff 里最常见的污染，也是最难回滚的部分。**
- 只碰**必须**碰的：不"改进"邻近代码、注释、格式；不顺手重构没坏的东西；风格照现状走，即使我本来会写另一种
- **每行改动都要能追溯到用户的这次请求**；追溯不到的，就是混进去的私货
- 顺手发现无关死代码 / 别处的问题 → **只提及，不删不改**（要不要动由用户定，另见下面 Chesterton's Fence）
- 只清理**我这次改动造成的**孤儿（import / 变量 / 函数）；改动前的死代码不碰
## 有界 ≠ 最小：别为了"改动小"把该改的改薄

来源：GitHub `william-london/ownframework-loop` `.agents/skills/of-loop-build`（2026-09-14 增量）：*"A bounded build pass is not required to be minimal… The operator MUST NOT collapse or thin the change set to keep the pass small."*

- **"最小改动"说的是别越界顺手改无关的，不是该改的也分批改**。当问题的修复面本身就跨多个文件（同一抽象要一起动、同一个契约要一起改），**一次改完整是更小风险的做法**——分批改会让中间每个版本都是不一致状态。
- 判据：**这个改动单独存在时，代码库是否处于自相矛盾 / 半迁移状态？** 是 → 它必须和同伴一起上，拆开才是真风险。
- 与「外科手术式」的分工：那条管**横向**（不要碰与本次请求无关的东西），本条管**纵向**（本次请求本身要求改到的范围，不要纵向削薄）。两条一起才完整：**不越界，也不欠改**。
- 反模式：为了"diff 好看"把一个跨文件的重命名拆成 5 次提交，中间 4 次都跑不起来；把接口与其全部调用点分开改，留下中间态。
## 不确定就问，别静默替用户选一种解释
来源：同上（Karpathy「Think Before Coding」）。
**模型最爱做的错事不是理解错，是理解有多种可能时悄悄挑一个往下跑。**
- 有歧义就**列出可能的解释并让用户选**，不要默默假设一个然后一路做完——做完才发现理解错，代价远大于问一句
- 拿不准的假设**显式写出来**（"我按 X 理解，如果不是告诉我"），让它可被纠正
- 自己有困惑就**停下来指名困惑点**；有更简单的路就直说，不要因为用户点了头就硬上
- 反例：同一段需求有两种合理读法，我选了难的那种写了 300 行 → 返工；选前问一句成本几乎为零
## 取舍清单：先说出按什么标准权衡
来源：The Batch issue-368（2026-08-28）软件工程基本功对 agentic coding 的作用。
**vibe 编码的失效点通常不是"写不出来"，是不知道该权衡什么 → agent 只能自己瞎选，选完你还看不出来选错了。**
动手前显式声明本次的优先级（选 1–2 个主目标，其余明确让位）：
| 维度 | 常见冲突 |
|---|---|
| 延迟 / 吞吐 | 快速响应 vs 批量处理 |
| 可用性 | 简单可靠 vs 高可用冗余 |
| 一致性 | 强一致（慢、简单）vs 最终一致（快、要处理冲突） |
| 可靠性 | 快糙猛 vs 容错、不崩、可恢复 |
| 可维护性 | 临时方案 vs 可读、可测、可改 |
| 简洁性 | 通用抽象 vs 直接实现（**默认站简洁**） |
| 成本 | 省算力/省 token vs 效果 |

不做的事：**不替用户默认全部都要**。冲突不可兼得时，说明"这次优先 X，代价是 Y"，而不是默默选一个。
## agent 架构：默认单一工具调用 agent，不追类型动物园（全文见 references/knowledge-base.md）
## 拆子流程的抽取契约：单入口单出口 + 类型显式声明 + 上下文表达式逐个重验（全文见 references/knowledge-base.md）
## 验证阶梯（写完代码后，与决策阶梯配套）（全文见 references/knowledge-base.md）
## 约束（全文见 references/knowledge-base.md）
## 附录 Z：description 术语索引（2026-09-20 从 description）（全文见 references/knowledge-base.md）
## 学习轮沉淀区（本段）（全文见 references/knowledge-base.md）
## 平台参数要分清「出厂默认值」与「官方推荐值」，不一致时以推荐为准并记理由（全文见 references/knowledge-base.md）
## 评审/反馈也走精简：一行一条 + 四档严重度 + 删所有软化套话（全文见 references/knowledge-base.md）
## 汇报"完成"只给三件：命令 + 关键输出 + 结论（全文见 references/knowledge-base.md）
## 删掉的是"不写也不会错"的话（全文见 references/knowledge-base.md）
## 说"完成/修好/通过"之前，先给出本次验证证据（全文见 references/knowledge-base.md）
## 原型的"不精简"与"要留证（全文见 references/knowledge-base.md）
## 选择性安装要"补齐依赖，但不装多余（全文见 references/knowledge-base.md）
## 能枚举的别用叮嘱（全文见 references/knowledge-base.md）
## 交付前把"范围"和"价值"分开问（全文见 references/knowledge-base.md）
## 改文件前先选对管线（全文见 references/knowledge-base.md）
## 结构性改动全部先做完，再动单个对象的内容（全文见 references/knowledge-base.md）
## 抽象的存在理由是两个实现，不是"以后可能要换（全文见 references/knowledge-base.md）
## 加深后删旧浅层测试，别新旧并存（全文见 references/knowledge-base.md）
## 跨天交接不写路径与行号，写接口和完成态（全文见 references/knowledge-base.md）
## 能从中间接着干就别从头重跑（全文见 references/knowledge-base.md）
## 诊断产物写图，不写散文（全文见 references/knowledge-base.md）
## 命令复杂到"第一次难跑对"就固化脚本（全文见 references/knowledge-base.md）
## 技能内容只写"模型本来不知道的（全文见 references/knowledge-base.md）
## 脚本化断言，别用眼睛判（全文见 references/knowledge-base.md）
## 主文件只做路由（全文见 references/knowledge-base.md）
## 写方法不写答案，删掉不拉动产出的段落（全文见 references/knowledge-base.md）
## 给 agent 写的脚本先定接口，再谈实现（全文见 references/knowledge-base.md）
## 先做能跑通的最小版本，再按真实失败扩（全文见 references/knowledge-base.md）
## 任务切到 2–5 分钟一片，每片带路径、完整代码、验证步骤（全文见 references/knowledge-base.md）
## 修之前先有最小失败用例，绿了要跑全量套件（全文见 references/knowledge-base.md）
## 评审回话禁表演式认同，一条不清就全停（全文见 references/knowledge-base.md）
## 执行中撞见不一致：当场裁定并记账，停工与偷改都算失败（全文见 references/knowledge-base.md）
## 收尾菜单写死，删除只认确切的确认词（全文见 references/knowledge-base.md）
## 报"便宜方案"必须同时报"降掉了哪两样保障、由什么补位（全文见 references/knowledge-base.md）
## 只写决定，不写转录：签名与测试已经决定的函数体，写出来就是替代码写了一遍（全文见 references/knowledge-base.md）
## 认错只写一句事实，不道歉、不辩护、不过度解释（全文见 references/knowledge-base.md）
## 派发提示不粘历史摘要：只写五样（全文见 references/knowledge-base.md）
## 反馈的四条禁令：不检查不说"不错"、没读过不评、吹毛求疵不标高、不许含糊（全文见 references/knowledge-base.md）
## 收尾菜单只在绿之后出现：红状态下别弹"合并/PR/保留（全文见 references/knowledge-base.md）
## 给默认，不给菜单：选项每多一个，回答就多一层铺垫（全文见 references/knowledge-base.md）
## 反馈回路先于理论：给"一条能变红的命令"，不给一段解释（全文见 references/knowledge-base.md）
## 先给零件，别替对方写流程（全文见 references/knowledge-base.md）
## §生成器"不报错却写坏文件"时，先怀疑参数形态，不要怀疑渲染（全文见 references/knowledge-base.md）
## r974C2 · 最小必要装载六条：同名单源 · 发现要设深度上限并止于 SKILL.md（全文见 references/knowledge-base.md）
## r1004C · 条件 vs agent 的语言判据 + 结构化输出最少字段（全文见 references/knowledge-base.md）
## r1087C · 动手前的两个"减法"问题：能不能删掉一层，而不是写得再干净一点（全文见 references/knowledge-base.md）
## r1103C · 阶梯要跑在读懂之后，不能拿来代替读；每次收尾必须自报"跳过了什么、没查什么（全文见 references/knowledge-base.md）
## r1114B-2 · 多 agent 的上下文账：共享前缀才可缓存、子 agent 只拿任务包（全文见 references/knowledge-base.md）
## r1147B · 精简有五类例外不压缩（用户索要解释 / 错误报告 / 失败测试输出 / 安全警告 / 破坏性确认）；换输出风格默认会顶掉原有工程指令段（来源：Claude Code《Output styles》实拉）（全文见 references/knowledge-base.md）

## r1159C-2 · output style 是"改系统提示"，不是"加提示（全文见 references/knowledge-base.md）
## r1214B-1 · 48 小时原型：四阶段时间盒 · 三件证据物 · 拒绝 vanity（全文见 references/knowledge-base.md）
## r1219A-2 · 非琐碎工作先造“可重跑杠杆”：手工做第一单元 → 工具复跑证明 →（全文见 references/knowledge-base.md）
## r1219C-2 · 多步工作按“可验证单元”推进：每单元从已知好态→一改→检查→前进（全文见 references/knowledge-base.md）
## r1221B-3 · 没有现成 playbook 时，先把“工作流本身”设计成第一交付物（全文见 references/knowledge-base.md）
## r1222B-3 · 先定谁决定下一步：workflow / agent / hybrid 三分（全文见 references/knowledge-base.md）
## r1251A-1 · 循环的出口要枚举，不能只有"跑完/超时"：七个（全文见 references/knowledge-base.md）
## r1252A-1 · 刻意走捷径要留"可收割的凭证"：`shortcut:` 注释 +（全文见 references/knowledge-base.md）
## r1285A-3 · Hook 是观察者不是控制器：返回值不改流程、messages 不是发送（全文见 references/knowledge-base.md）
## r1308C-1 · 增量验证：只跑受影响集合、复用未变输入的通过结果，exit 2（全文见 references/knowledge-base.md）
## r1406B-1 截断式压缩是"永久且无备份"的另一条路（全文见 references/knowledge-base.md）
## r1495B-3 · 优化验收的三条硬纪律：度量口径分层、只收"无交易"收益、两轮无候选即停（全文见 references/knowledge-base.md）
## r1541A-3 · 放不进提示的技能靠 `skills_search`/`skills_rea（全文见 references/knowledge-base.md）
