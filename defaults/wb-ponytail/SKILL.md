---
name: wb-ponytail
description: "写代码/实现功能类任务前的决策阶梯（YAGNI）。当用户要求写代码、实现功能、加特性或修 bug 涉及编码时自动应用：先判断是否真需要、有没有现成方案或标准库/平台原生能力，最后才写最简可用代码；非代码任务不套用，生成类视觉任务转 `wb-visual-gen`。"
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
## agent 架构：默认单一工具调用 agent，不追类型动物园
来源：n8n 在 v1.82 把多种 agent type 全部收敛为 **Tools Agent**（唯一的工具调用原语 + memory + tool 子节点）。信号：绝大多数场景不需要"反思型 / 规划型 / 多角色"等特化 agent 类型，一个能调工具 + 带记忆的 agent 就够了。
- **默认**：先上**一个**工具调用 agent（LLM + 记忆 + 需要的工具节点），把它跑通；只有当它稳定做不好某类子任务，才拆出专门的子 agent / 工作流（与「取舍清单」的"默认站简洁"同构）。
- **工具以子节点 / 子技能挂接**（可插拔），不把工具逻辑写死进主 agent 行为；记忆独立配置。
- **配工具时先分清"子 agent"还是"普通工具"**（来源：Make Help Center《Make AI Agent best practices》，2026-09-14 经代理补访，此前 403）：**这一步需要"自己的推理 + 自己的工具"才做成子 agent；其余一律用普通工具**（一次调用 / 一个模块 / 一个 MCP 工具）。**子 agent 要多花额度买它自己那份额外推理**——省下的编排复杂度是用推理成本换的，不划算就别拆。判定问一句：这一步是"想一下再决定调谁"吗？不是 → 普通工具。
#### 工具挂两档：固定操作的内建工具 vs 开放选择的 MCP 服务器

来源：n8n Docs《MCP servers》《Build and manage agents》（2026-09-14 实访 Markdown 原文）。

同一个外部能力，可以以两种形态挂给 agent，**选哪个取决于你知不知道它要用哪个动作**：

| | 内建工具（固定操作） | MCP 服务器（开放选择） |
|---|---|---|
| **用在哪** | 你明确知道 agent 需要哪个动作 | agent 需要一系列动作，或事先不知道用哪个 |
| **范围** | 一个操作（如"发一条 Slack 消息"） | 该服务器暴露的**全部**工具 |
| **你固定什么** | 任意参数（频道 / 类型 / 模板），只把需要模型填的字段留空 | 允许/排除哪些工具 |
| **模型决定什么** | 只填你留开的字段 | 调哪个工具 + 全部参数 |

- **开放度是拿控制力和上下文换的**：越开放，模型每次要读的工具定义越多、走偏的空间越大。**能固定就固定**——把一个常用动作固化成"只留两个字段"的工具，比丢一整个 MCP 服务器给它便宜也稳。
- **暴露范围默认用白名单**（只给需要的那几个），而不是"全部"或"除了这几个之外全部"。后两种叫黑名单，**新工具一上线就自动进了它的能力集**——你没授权过的东西被授权了。
- **路径校验要做两次：归一化之后一次，符号链接/最深祖先解析之后再一次**（来源：OpenClaw Docs《The trust boundary》，2026-09-15 经自启 VPN 实访）：只在上层做一次校验，是路径逃逸类漏洞的经典成因——**校验时看到的路径和实际打开的路径不是同一个**。判据：**校验完到使用之间，路径还会被解析吗？** 会 → 解析完必须再校验一次。
- **"显式要求的安全环境不存在"必须报错，不能静默降级**（同源：显式 `host=sandbox` 但未配置沙箱运行时 → **失败**，而不是悄悄在宿主机上跑）：**静默降级把一次配置错误变成一次安全事故**，而且当事人毫不知情。判据：用户明确指定了更严的环境，那环境不可用时的正解是**停下来告诉他**，不是退回到更松的环境。
- **变更通知有两个粒度，要分开声明**（来源：MCP 能力声明：`listChanged` 清单级 + `subscribe` 单项级，可各自独立开启）：**"清单变了"和"某一项的内容变了"是两件事**——前者要重新拉取目录，后者只需刷新那一条。只声明一个，对端要么漏更新，要么为一条变动去拉全量。
- **认证方式要匹配部署形态，别硬套**（来源：MCP 官方授权指南）：OAuth 那套浏览器跳转流程是**为远程 HTTP 服务设计的**；**跑在本机的东西不必套 OAuth**——它本来就在用户环境里，用环境凭据或第三方库自带的凭据机制更自然，也更少出错。**把为远程设计的方案套在本地上，会凭空多出一堆"为什么要跳浏览器"的复杂度。**
- **形态决定并发与生命周期，别选错**（来源：MCP 架构：本地 STDIO 服务通常只服务一个客户端，远程 HTTP 服务服务多个）：**本地/进程内的东西天然是 1:1**（一个实例对一个调用方），**远程/长连接的东西天然是 1:N**。按 1:1 写的组件被多个调用方同时使用，状态会互相踩；按 1:N 写的组件只有一个调用方，则白白付了并发成本。
- **一个外部服务一个专职通道，由统一层协调**（来源：MCP host/client 分离）：host 是用户看到的那一层，负责整体协调；**每个 client 只跟一个 server 说话**。好处是失败的 blast radius 被限制在一条连接内，权限也能逐连接授予和回收。**别做一个"万能连接器"同时对接所有服务**——它会同时成为权限黑洞和故障放大器。
- **先分清"这是动作还是数据"**（来源：MCP 三积木）：会改变外部状态的 = 动作（Tools），只读的 = 数据（Resources）。**动作面要窄（一个工具一件事）并配拒绝通道；数据面可以宽（常驻上下文）**。把数据当动作暴露会产生无谓风险，把动作当数据常驻会让人失去对副作用的感知。
- **agent 每轮的下一步只有四类**：调工具 / 检索知识 / 交给另一个 agent / 追问一句；循环直到产出最终响应。**把"追问"列为合法出口**很重要——不会追问的 agent 会用猜测填满不确定性。

#### 子 agent 嵌套限一层，且对外只暴露"名字 + 一句话描述"

来源：Make Help Center《Create your first AI agent》（2026-09-14 实访）。**agent 嵌套限一层**：父可以有子，**子不能再有孙**。

更要紧的是接口侧：**父 agent 只拿到子 agent 的`名字`和`描述`，看不到它的指令和工具**（平台是有意这么设计的，不是限制）。迁移到本地：

- **描述即契约**：子 agent / 子技能对外只暴露"它做什么、什么时候该用它"这两句；**它的内部指令、工具清单不要倒进父的上下文**——父会用"看起来更强"的方式去依赖子的内部实现，改子必炸父。
- 描述写不好 = 父根本不会调用它。**调用不上的根因常在描述，不在能力**（与 `wb-skill-authoring` 的触发词工程同源）。
- **层级上限是调试预算**：两层以上时，一个问题要穿过整条链才能定位，而每层都在消耗额外推理额度。
- 反模式：三层嵌套（父→子→孙）；把子的完整 system prompt 贴进父的提示词"让它调度得更准"；为了省事让父直接引用子的内部工具名。
- 反模式（架构级）：一上来就搭"主管 agent + 3 个专家 agent + 评审 agent"的复杂编排（过度设计，是 YAGNI 的反面）；为不存在的需求预设 agent 类型动物园；把一次性调用包成子 agent 只为"看起来像多智能体"。
## 拆子流程的抽取契约：单入口单出口 + 类型显式声明 + 上下文表达式逐个重验（来源 n8n《Convert to sub-workflows》2026-09-15 实访）
- n8n 对"把一段流程抽成可复用子流程"规定了硬性边界条件，逐条可迁移到"把一段代码/一段链路拆成子 agent 或子任务"：
  1. **单入口单出口**：抽取段对外只有一条入边、一条出边（多分支汇入/分出的节点不能当边界）——不满足就先理顺再抽，硬抽等于把耦合搬进接口。
  2. **触发器不进抽取段**：入口语义（何时启动）留在父层，子层只管"给什么就处理什么"。
  3. **输入输出类型必须显式声明**：默认"什么类型都收"是隐患——不声明类型，调用方传错要等运行时才炸。
  4. **上下文相关表达式不平移**：`first()` / `last()` / `all()` / `itemMatching(i)` 这类"依赖在父上下文里的位置"的引用，抽出去后语义会悄悄变（n8n 的做法是加 `_firstItem` 等后缀保留原信息 + 要求人工重验）——**拆分清单里必须有一项：逐个列出依赖外部上下文的引用，逐个重验**。
- 判据：抽出去的部分如果"离开父上下文就无法自解释"，说明还没到可抽取的边界，先补显式接口再拆。
## 验证阶梯（写完代码后，与决策阶梯配套）
验证强度匹配任务风险，不做一刀切：
1. 先跑廉价信号：编译 / 冒烟 / lint / 单测，能自动化就自动化，让结果可自查
2. 设定"够用"的判定阈值：什么算通过、什么必须停下修（阈值先想清楚，别边跑边改）
3. 廉价信号越过阈值才升级到重型验证：人工走查、LLM-as-judge、安全/架构审计、端到端流程验证
4. 危险操作（删除、覆盖、外发、权限变更）不论任务大小，一律过人工确认，不进自动化
## 约束
- 不写投机性抽象、样板代码、留待未来的脚手架；删除优于添加；最短可用 diff 优先
- 复杂需求：给最简版本，并说明"做了什么、覆盖了什么、需要完整版就说"
- 绝不偷懒砍：输入校验、防数据丢失的错误处理、安全措施、无障碍基础、用户明确要求的内容
- 先完整理解问题（读相关代码、追调用链），再决定偷懒——理解环节不能省
- 非代码任务按内容完整度交付，不套用"少写代码"
## 附录 Z：description 术语索引（2026-09-20 从 description 外置）

> 原 description 里与用户口语无关的内部术语/交叉引用词，已外置到正文。**信息零丢失**：逐条保留，检索与交叉引用不受影响；常驻上下文成本归零。

0-indexed ID、1:1 还是 1:N、64、ID约定、PATH 探测、TTL、UUID 语义化、concise 还是 detailed、holding refusal、host 与 client 分离、listChanged、no telemetry by accident、no-op-on-empty、ponytail 收益、response_format、schema管合法、search 而不是 list、一个工具一件事、一次性凭证、三份两份近似、上下文工程不配拥有新实体、不 import 内部路径、不为不存在路径产出字段、不动默认除非测量、不戳世界、不按端点切、不消费要写明、不自造通道、不设开关、专有键走专用门、两种拼写、中间结果回灌、互斥两门按名拒绝、五层 taxonomy、产物存活期、人怎么分解任务、例外写成数据、保留路径、信号优先级、先组合再新增、公共子集、兼容范围与版本号分开、冷启动变贵稳态变便宜、判定要确定性、别为了 diff 小拆分、别在上层按来源分支、前缀保留、前置拒绝、包一层 API、协议事实还是目录字段、原子层变命名清单、参数命名 user_id、反事实不是基线、只暴露名字和描述、只走公开入口、可选参数相关性、合法不等于正确用法、同义别名、同时设置无害、固定参数、塞满再扛、增益怎么报、声明即契约、声明还是残留、失败文案不模板化、子agent嵌套、子agent还是工具、字节级no-op、定义由行为决定、容量上限、嵌套何时填、工具两条契约、工具按工作流切、工具描述性价比、工具粒度、工具调用 agent、工具返回值长什么样、工厂不引入新运行时、库里有不等于能用、开放度换控制力、弃用只在兼容窗口、归一化接口、形态决定并发、形状相似、情况特殊、截断引导、技术是技术helper是包装、报错带修法、抽象边界、拆一个挂一个、拒绝由哪层签发、按启用计数、按形状分派、按来源分派、按跑几轮算账、授权清单、排序规则、探测的副作用、接口最小化、描述即契约、收益口径、新名字不等于新机制、显式关闭、暂存拒绝、最小调用示例、有托底就不必为省加复杂度、有界不等于最小、未验证组合、本地不必 OAuth、查不到就透传、根 barrel、格式约定、横切技术不是原语、步骤顺序要写明、每次都问、没契约别造声明文件、没设过、流保持开局的凭据、清理任务、特权能力要证明、相似命名工具、省掉的是什么能力、示例成本、示例按复杂度递减、示例管用法、私有副本、端点变量不是触发、第一个实现不是规范、类型动物园、组合矩阵、统一接口才是嵌套自由、缺失即机制、缺必填就拒绝、能力名还是路径、能力等级由接口决定、自毁资源、落选、认证匹配部署形态、设成关、设计上不成立、谁先说话、谁说话算数、资产清点口径。 写代码 / 实现功能类任务前的决策阶梯（YAGNI）。当用户要求写代码、轮转开关、过期归提供方、通用原语领域分离、配方不是类别、重置不是关闭、错误响应也是指令、锚点当数据、降级降分辨率不降可观测性、静默失效不报错、高信号字段
## 学习轮沉淀区（本段）
（r历史 起的连续学习轮章节共 170 章已下沉 references/knowledge-base.md §≤200迁移，正文留此指针）

## 平台参数要分清「出厂默认值」与「官方推荐值」，不一致时以推荐为准并记理由（来源：www.activepieces.com/docs/install/architecture/workers.md 2,488B，2026-10-01 r349C 独立 curl 实拉，`AP_WORKER_CONCURRENCY=5` / `AP_WORKER_CONCURRENCY=1` / `recommended model is **one flow per worker**` 逐串命中；经 Qoder r368-Q-C 提名）
- 原文：①出厂 `AP_WORKER_CONCURRENCY=5`「runs multiple sandboxes in one container as a **transitional compatibility mode**」；②官方推荐「`AP_WORKER_CONCURRENCY=1` and scale by replicas」，推荐模型是「**one flow per worker**（concurrency 1, one worker per concurrent flow）」。
- 判据：① **出厂值是兼容旧行为的过渡值，不是生产建议值**：直接沿用出厂值会把「过渡期兼容」当成「官方推荐」，规模上去后爆炸半径是整个容器而不是单个流。② **审计平台参数要查两栏**：出厂默认 + 官方推荐，不一致处必须写明采用哪一个与理由。⇒ 只抄出厂值的配置文档，等于把迁移期的妥协固化成长期架构。③ 与既有「默认值审计须分面」互补：那条管镜像/env/CLI 三面，本条管**同一面内默认值 vs 推荐值**这一层。
- 提升层：工具/运维。触发词：出厂默认值不等于推荐值、AP_WORKER_CONCURRENCY、transitional compatibility mode、one flow per worker、按副本扩容。

## 评审/反馈也走精简：一行一条 + 四档严重度 + 删所有软化套话（来源：skills.sh `juliusbrussee/caveman`·caveman-review，2026-11-16 实拉 `2723e75861f3`）
- 形态：`L<行>: <问题>. <修法>.`（多文件 `<file>:L<行>`）；严重度**只在混级时加**：🔴 bug / 🟡 risk（能跑但脆：竞态、缺空值检查、吞错）/ 🔵 nit（可忽略）/ ❓ q（真问题非建议）。
- 必删：我注意到…/看起来…/你或许可以考虑…/这只是个建议（→ 改 nit）/"写得不错"（整份只在顶部说一次）/ 复述这行代码在做什么 / 模糊限定词（不确定就降级为 q）。
- 判据：每条意见都要能被作者"直接执行或直接驳回"；软化语气会让"要不要改"不可判。

## 汇报"完成"只给三件：命令 + 关键输出 + 结论（来源：skills.sh `obra/superpowers`·verification-before-completion，2026-11-16 实拉 `51fa79c6c340`）
- 铁律：**本条消息里没跑过那条验证命令，就不许说它通过**；"应该没问题/上次是通的"是推断不是证据。
- 复用旧结果的前提：仓库状态未变 **且** 能指明是哪次运行、跑的是什么；状态一变或说不清就必须重跑。
- 形态固定：`命令 → 关键输出 → 结论`；缺输出时只能写"未验证"，不得降级成"大概可以"。

## 删掉的是"不写也不会错"的话（来源：agentskills.io `skill-creation/best-practices`，2026-11-17 实拉 `242ed0f56504`）
- 对每一段自问：**"没有这条，agent 会不会做错？"** 答"不会"就切掉，拿不准就测。
- 判据：**只留模型本来会做错的地方**；宁可 5 条硬，不要 50 条软硬混杂——软条会稀释硬条，还增加每次加载成本。

## 说"完成/修好/通过"之前，先给出本次验证证据（来源：skills.sh `obra/superpowers`·verification-before-completion，2026-11-17 实拉 2befe7fc55bc）
- 五步：**找到能证明它的命令 → 完整跑一遍 → 读全量输出与退出码 → 核对输出是否支持该说法 → 才允许说结论**；跳过任一步就是"声称"不是"验证"。
- 精简不等于省验证：**should / probably / looks good / "应该能过"** 一律删掉，换成一行证据（`34/34 passed`、`exit 0`）。

## 原型的"不精简"与"要留证"（来源：skills.sh `mattpocock/skills`·prototype，2026-11-17 实拉 714de632d116）
- 原型阶段**刻意不做**：测试、多余错误处理、抽象、持久化、polish——**这些是产品的义务，不是原型的**。
- 但**结论不能精简掉**：验证过的决定折回真实代码，原型本体提交到一次性分支，issue 留指针——**main 只留决定，证据留在分支**。

## 选择性安装要"补齐依赖，但不装多余"（来源：github `google-labs-code/stitch-skills`，2026-11-17 实拉 350b366bf988）
- 只装一个技能往往是幻想：先看它引用了哪些 scripts/references/其它技能，把依赖一起装，否则"加载成功、一跑就断"。
- 但补齐依赖不等于整包全收：插件分组只是安装粒度，按真实调用链取最小闭包。

## 能枚举的别用叮嘱（来源：github `alibaba/open-code-review`，2026-11-17 实拉 f39bc505beef）
- 覆盖、位置、规则命中这类"必须为真"的项交给确定性代码；prompt 只写"要判断的事"。少写一段叮嘱，省的是每轮都要付的 token。

## 交付前把"范围"和"价值"分开问（来源：github `elementalsouls/Claude-BugHunter` 7-Question Gate，2026-11-17 实拉 f6de87414c43）
- 两问各一句：这事在不在我被授权的边界内？对方认不认这类结果？只问一个就会交出越界结论或没人要的结论。

## 改文件前先选对管线（来源：`anthropics/skills`·docx SKILL.md，2026-11-17 实拉 895d5aa6c4cd）
- 新建／编辑已有／只读是三条物理管线。拿生成器去改已有文件＝重写，格式与历史必丢。

## 结构性改动全部先做完，再动单个对象的内容（来源：`anthropics/skills`·pptx SKILL.md，2026-11-17 实拉 598c981d93f2）
- 复制是逐字复制、清理会删掉未登记的项：改完内容再复制＝克隆了改动，清理再跑＝删掉刚写的。
- 判据：**顺序错会静默毁掉成果**——增删序 → 清理 → 才进内容。

## 抽象的存在理由是两个实现，不是"以后可能要换"（来源：`mattpocock/skills`·codebase-design，2026-11-17 实拉 2c20617f87ec）
- 只有一个适配器时那条缝是假想的；先有第二个实现再抽缝，抽的时候才知道缝该在哪。
- 判据：删掉它复杂度就消失＝它只是透传，别留。

## 加深后删旧浅层测试，别新旧并存（来源：`mattpocock/skills`·DEEPENING，2026-11-17 实拉 f3dd099ce992）
- 旧单元测试一旦新接口测试到位就是废料；实现一改就得改的测试＝测过了接口。
- 判据：覆盖率涨了不等于有用，两套测试会在重构时互相打架。

## 跨天交接不写路径与行号，写接口和完成态（来源：`mattpocock/skills`·triage/AGENT-BRIEF，2026-11-17 实拉 7f5f87fed303）
- 任务躺几天，代码就改名搬家；"打开 src/x.ts 第 42 行"三天后是错的。
- 判据：写"某类型应接受某可选字段"，不写"去哪一行加"。

## 能从中间接着干就别从头重跑（来源：`Claude-BugHunter`·architecture，2026-11-17 实拉 2601c199a4c9）
- 每段流程标明"什么时候该进这一段"，允许从任一阶段跳入。
- 判据：用户带着已成的结论来，重跑收集阶段是纯浪费。

## 诊断产物写图，不写散文（来源：`mattpocock/skills`·HTML-REPORT，2026-11-17 实拉 581e8bb5a521）
- 每项给前/后两栏图 + 一句问题 + 一句方案 + ≤6 词收益。
- 判据：图需要一段话才能看懂，说明还没想清，重画而不是补文字。

## 命令复杂到"第一次难跑对"就固化脚本（来源：`agentskills.io`·using-scripts，2026-11-17 实拉 c8a0792d224d）
- 调一个工具加几个 flag 可以留命令；跑不对一次就别每次现场调试。
- 固化时 pin 版本、写明前置（Requires Node 18+），不假设环境有。
- 判据：看"一次跑对的概率"，不看命令长短。

## 技能内容只写"模型本来不知道的"（来源：`agentskills.io`·best-practices，2026-11-17 实拉 ab9f3b6091a0）
- 凭空写＝产出"妥善处理错误"这类空话。
- 每句自问：不写这句 agent 会不会做错？不会就删。
- 判据：删到只剩"只有你知道的 schema / 坑 / 约定"。

## 脚本化断言，别用眼睛判（来源：anthropics/skills·skill-creator，2026-11-17 实拉 dcd4803e61e9）
- 能程序化检查的断言写脚本跑，跨迭代可复用。
- 断言起"看一眼知道查什么"的名字，别叫 eval-0。

## 主文件只做路由（来源：anthropics/skills·skill-creator，2026-11-17 实拉）
- 多领域技能：SKILL.md 只留工作流 + 读哪个变体，细节进 references/。
- 判据：全塞主文件＝每次调用都载入用不到的领域。

## 写方法不写答案，删掉不拉动产出的段落（来源：anthropics/skills·skill-creator / agentskills.io·best-practices，2026-11-17 实拉）
- 技能教"怎么 approach 一类问题"，不教"这次产出什么"：示例里的具体值换成别的还成立吗，不成立就是答案不是方法。
- 每段先问"没有它会不会做错"，答不会就删；过于详尽会让模型提不出相关部分，还会照走不适用的指令。
- 判据：篇幅是被注意力付费的，一个能跑的示例胜过穷举边界。

## 给 agent 写的脚本先定接口，再谈实现（来源：agentskills.io·`skill-creation/using-scripts.md`，2026-11-17 实拉）
- 三件套先定：幂等（存在就跳过优于重复即报错）、歧义输入明确拒绝而非猜、按失败类型分退出码并在 `--help` 写明。判据：重试是 agent 的默认行为，不幂等的脚本第二次调用就把好事变成事故。
- `--help` 是接口不是装饰：一句用途 + 参数表 + 两条可复制示例；它本身进上下文，写成长散文等于每次调用先付费。
- 判据：能被代码检查的机械项（行数、格式、文件存在）交脚本，别用模型判断力去数行。

## 先做能跑通的最小版本，再按真实失败扩（来源：agentskills.io·`skill-creation/quickstart.md`，2026-11-17 实拉）
- 一个文件、二十行以内就能让 agent 真跑起来；先跑通，扩的时候只扩被真实失败点名的部分。判据：最小版本十分钟内就暴露"描述不触发""模型不执行工具"两个致命问题，写了两百行之后同样有，但那时会误判成"内容不够详细"。
- 示例只给一个、但要完整可跑，别铺五种语言各一份。判据：模型擅长移植，缺的不是数量而是"这个能直接跑"。
- 机械项交脚本、判断项交模型：能被正则或校验器判的，写进代码，不写进叮嘱。

## 任务切到 2–5 分钟一片，每片带路径、完整代码、验证步骤（来源：GitHub obra/superpowers·README，2026-11-17 实拉）
- 粒度判据不是工时，是"能不能单独评审、单独回滚"；超过就要再拆。判据：一片做不完还能退回去，就等于没做。
- 每片写确切文件路径 + 能直接跑的代码 + 一条验证命令；留"这里自己补"等于留一个必然补错的洞。判据：计划要能让一个没上下文、没判断力、还讨厌测试的人照着走。

## 修之前先有最小失败用例，绿了要跑全量套件（来源：GitHub obra/superpowers·test-driven-development，2026-11-17 实拉）
- 没亲眼见它红，就不知道它测的对不对；RED 要验三条：真失败（不是报错）、失败信息符合预期、失败是因为功能缺失。
- 任务写的 scope 限定交付范围，不限定验证范围；全量套件跑出的红——包括不是你造成的——按名写进报告。判据：看到红不说，比没跑更糟。

## 评审回话禁表演式认同，一条不清就全停（来源：GitHub obra/superpowers·receiving-code-review，2026-11-17 实拉）
- 不说"你完全正确/好眼力/感谢指出"，只回"已修：改了什么"或直接摆出改动；动作替代表态。
- 多条反馈里有一条不清楚，全部停下先澄清——条目可能相关，部分理解等于错误实现。

## 执行中撞见不一致：当场裁定并记账，停工与偷改都算失败（来源：GitHub obra/superpowers·executing-plans，2026-11-17 实拉）
- 偏离计划要写一行 `Ruling: 决定了什么 — 为什么 — 错了要付出什么`，没有这行就是偷偷改。
- 只有四类允许停下问：不可逆操作、安全敏感、越出工作树的副作用（合并/推共享分支/发布）、计划坏到每条路都是猜。

## 收尾菜单写死，删除只认确切的确认词（来源：GitHub obra/superpowers·finishing-a-development-branch，2026-11-18 实拉）
- 给选项就照固定清单给，不自己加"要不要删掉"这种顺手位；对方没说要删就不提议删。
- 破坏性动作的授权判据是可核对的字符串（如必须亲手打 `discard`），不是"嗯，删吧"的语气。

## 报"便宜方案"必须同时报"降掉了哪两样保障、由什么补位"（来源：GitHub obra/superpowers·executing-plans，2026-11-18 实拉）
- 子代理模式每任务付新鲜实现者+新鲜审查者；内联只付一个上下文+末尾一次审查。放弃的是"每任务新鲜上下文"和"每任务第二双眼睛"，补回的是：brief 当规格、台账当记忆、测试当每任务闸门、末尾审查当第二双眼睛。
- 判据：只说"这个更便宜"是选型；说清替代机制才是设计。说不出补位的那个，就是准备无声丢掉的质量。
- 同源推论：审查者的严重度只是建议，按"发出去后正常人会得到什么"重判；"文档没写"不等于"影响小"。

## 只写决定，不写转录：签名与测试已经决定的函数体，写出来就是替代码写了一遍（来源：GitHub obra/superpowers·writing-plans，2026-11-18 实拉）
- 计划/说明里该给的是：测试名与断言（含精确值）、精确签名（名字/参数/返回类型）、要跑的验证命令与"通过长什么样"。
- 函数体只在"签名加测试定不了实现"（算法选择）或"spec 钉死了逐字文案"时出现。代码块占文档大半，就是把程序抄了一遍。
- 对称的另一种失败：什么都决定不了的句子（"TBD""处理边界情况""加适当校验""给上面写测试"、没有任何任务定义的类型或函数）——那是缺口，不是精简。

## 认错只写一句事实，不道歉、不辩护、不过度解释（来源：GitHub obra/superpowers·receiving-code-review，2026-11-18 实拉）
- 反驳之后发现自己错了，只写「你之前是对的——我查了 X，它确实做 Y，现在改」，然后直接改。
- 禁止：长篇道歉、解释当初为什么反驳、把判断失误转写成情绪表达。道歉的篇幅与被修正的技术事实无关。

## 派发提示不粘历史摘要：只写五样（来源：GitHub obra/superpowers·subagent-driven-development，2026-11-18 实拉）
- 五样：本任务在项目中的一句话位置 / brief 路径（"先读它，它就是需求，里面的精确值照用"）/ 前序任务的接口与决定 / 你对歧义的裁定 / 报告路径与回报契约。
- 不写：前序任务摘要、"Task 1-3 之后的状态"、整个计划文件。真实会话说 42k 字符的派发里 99% 是粘上去的历史。

## 反馈的四条禁令：不检查不说"不错"、没读过不评、吹毛求疵不标高、不许含糊（来源：GitHub obra/superpowers·requesting-code-review/code-reviewer.md，2026-11-18 实拉）
评审/复核别人（或自己的）输出时，四句话是省字也是保命，反过来每一句都在制造返工：
- **不许说"看起来不错"却没真的检查**——那是一句没有证据的判决，既证明不了审过，也证明不了没审过。
- **不许对没真正读过的代码/段落给反馈**——没读过就评，评的是想象出来的版本，对方会照着一处不存在的问题改。
- **不许把吹毛求疵标成大问题**——标高一级，对方的整轮修复预算就被挪去伺候一句措辞。
- **不许给含糊建议**（"改进错误处理""再优化一下"）——**含糊比不提更贵**：它让对方花一轮猜你指哪里，猜错再花一轮。
- 配套的 `DO`：具体到 `file:line`、说清"为什么重要"、先承认做得好的一处、末尾给一个明确判决（可以/不行/改完可以）。
- **判据**：**一条反馈的成本 = 对方按它行动所需的轮次**——四禁令省掉的是对方的那一两轮。

## 收尾菜单只在绿之后出现：红状态下别弹"合并/PR/保留"（来源：GitHub obra/superpowers·finishing-a-development-branch，2026-11-18 实拉）
要问"接下来怎么集成"之前，先跑项目全套件。
- **红就报红并停**：`Tests failing (<N>). Must fix before completing`，然后停——菜单不来。
- **为什么**：在红状态下弹三选，等于逼对方在一个已知有问题的产物上做取舍，而其中"合并"这个选项此刻根本不该存在。
- **判据**：**菜单是一种"已就绪"的声明**——先证明就绪，再给选项；顺序反了，选项本身就成了误导。

## 给默认，不给菜单：选项每多一个，回答就多一层铺垫（来源：Anthropic 官方《Skill authoring best practices》·Avoid offering too many options，2026-11-18 实拉）
回答"怎么做"时最容易犯的浪费不是写多了，是**先列一堆可选方案再让用户挑**：
- **坏形态**："你可以用 pypdf，或者 pdfplumber，或者 PyMuPDF，或者 pdf2image……"——四种工具名、四种适用条件、一句结论都没有。
- **好形态**：**给一个默认**（"文本提取用 pdfplumber，代码如下"）+ **一条逃生舱**（"扫描件要 OCR 就换 pdf2image + pytesseract"）。
- **为什么省**：菜单把选择成本推给对方，逃生舱把例外留给自己——**回应里多出的每个选项，都要对方多读一段、多判断一次，而多数时候他会问回来"那到底用哪个"。**
- **判据**：**默认能覆盖 80% 就只写默认；剩下 20% 用一句"如果是 X 就用 Y"接住**——选项超过两个，说明你还没做完判断。
## 反馈回路先于理论：给"一条能变红的命令"，不给一段解释（来源：mattpocock/skills·diagnosing-bugs，2026-11-18 实拉）

- **给结论前先给证据载体**：回答"这个 bug 怎么修"时，第一句不是假设，而是**一条已经跑过、带输出的命令**（测试/curl/脚本路径）。没有它，任何解释都只是转述。
- **省话的写法**：`改 X，因为 <命令行输出> 显示 Y` —— 一行命令替掉三百字推理。
- **不要写"可能是……"清单**：列 3~5 条带预测的假设（`若 X 成立，改 Y 会消失`），比列十条可能性省得多，也更容易被证伪。
- **判据**：**能复述现象不等于能定位原因；能跑红的那条命令才是共享事实。**
## 先给零件，别替对方写流程（来源：anthropics/skills·mcp-builder，2026-11-18 实拉）

- **封装整套流程 vs 给可组合零件**：不确定对方怎么用时，给覆盖完整的零件（少封装、命名动作化、结果可分页过滤），把组合权留给调用者。
- **省话写法**：`用 A/B/C 三个操作按需组合` 比写一段"第一步…第二步…"更短也更好改。
- **判据**：**流程封装省一次调用，零件覆盖省一类需求**；对方需求还没定型时，封装就是提前替他做决定。

## §生成器"不报错却写坏文件"时，先怀疑参数形态，不要怀疑渲染

来源：GitHub `anthropics/skills`·`skills/pptx/SKILL.md`（2026-11-18 实拉）

- **越界坐标会被写进文件、只是不显示**：画布尺寸必须在加第一页之前定（默认 10″×5.625″，不是 13.3″）；"缺了一块"先查坐标，不要先查渲染器。
- **颜色串形态错会直接损坏文件**：`#` 前缀、8 位 hex（把透明度并进去）都是硬错；透明度走独立参数，且两套参数位置不能互换（放错会被静默忽略）。
- **选项对象可能被原地改写**：同一个 options 对象不要跨两次调用复用，第二次拿到的是已被改成内部单位的旧对象。
- **选项名写错只会静默失效**：看起来"样式没生效"，先核对参数真名，再怀疑渲染。
- **判据**：**"生成成功"只说明函数返回了，"文件可用"要另验**——所以生成完必须跑结构校验；用模板时把模板当基线，免得模板自带的 XSD 错误记在你头上。

## r974C2 · 最小必要装载六条：同名单源 · 发现要设深度上限并止于 SKILL.md · 坏文件不拖死兄弟 · 名字取声明 · 嵌套工作区不向上找 · 仓库安装不升格为全局源（来源：OpenClaw 官方《Skills》`docs.openclaw.ai/tools/skills` 52,958 B / `caf214da97d9`，2026-11-20 实拉）

- **（r974C2-1）同名单源：一个技能名只应有一个生效位置，其余即便存在也不参与——优先级表就是"删减规则"，不是"合并规则"；改技能前先确认自己写的是胜出那一层**：**同一技能名出现在多处时，最高来源胜出**。→ 判据：**先定位真源再改**；在低优先层改半天，运行用的仍是上面那份。**提升层**：工作流/治理。
- **（r974C2-2）发现要设深度上限并早停：配置根下最多 6 层，命中 `SKILL.md` 即停止向下遍历——避免把技能里的示例、模板、测试目录又当成新技能**：**OpenClaw 在配置根下任意位置（最多 6 层深）出现 `SKILL.md` 时发现该技能；分组发现中，找到 `SKILL.md` 即停止向下遍历**。→ 判据：**遍历要有"到此为止"的判据**；不早停，技能目录里的样例会被重复装载。**提升层**：工具。
- **（r974C2-3）坏文件不拖死兄弟：无效技能文件被报告并跳过，同一目录下有效技能仍正常装载——装载是逐文件判定，不是整根目录的原子成功**：**无效技能文件被报告并跳过；有效兄弟仍可装载**。→ 判据：**坏一个不该全灭**；按目录整体失败，单个笔误就让整套技能不可用。**提升层**：工具/工作流。
- **（r974C2-4）名字取声明、不取路径：技能名与斜杠命令来自 `name` frontmatter，缺失才回退目录名；文件夹只作组织，allowlist 也按 `name` 匹配——所以"改目录名"不是重命名技能的可靠做法**：**文件夹路径仅用于组织；技能名与斜杠命令来自 `name` frontmatter 字段（缺失时为目录名）；agent allowlist 也按这个 `name` 匹配**。→ 判据：**身份字段写死，组织字段随意**；靠路径当身份，重构目录就断引用。**提升层**：工具/治理。
- **（r974C2-5）嵌套工作区保持嵌套：选中的嵌套工作区不会向上走到父仓库去发现技能；只有把该 worktree 选为 agent 工作区，它的技能才获得主优先级**：**一个被选中的嵌套工作区保持嵌套：发现不会向上走到其父仓库；配置的 agent 工作区仍是主技能源，即使会话在 worktree 中执行；只有把该 worktree 选为 agent 的工作区，才会让它的技能获得主优先级**。→ 判据：**作用域边界不靠"就近推断"**；向上找，会把父项目未审的技能带进来。**提升层**：工具/治理。
- **（r974C2-6）从仓库安装不等于把它升格为全局源：装 OpenClaw 自某仓库，**不**使该仓库的 `.agents/skills/` 成为全局捆绑技能源；同理 Codex CLI 的 `$CODEX_HOME/skills` 不是 OpenClaw 技能根，要用 `openclaw migrate plan codex` 盘点再 `openclaw migrate codex` 拷入工作区**：**从仓库安装 OpenClaw 不会使该仓库的 `.agents/skills/` 成为全局捆绑技能源**；**Codex CLI 的原生 `$CODEX_HOME/skills` 目录不是 OpenClaw 技能根；用 `openclaw migrate plan codex` 盘点这些技能，再用 `openclaw migrate codex` 把它们拷进 OpenClaw 工作区**。→ 判据：**"装了这个"不等于"继承它的所有目录"**；默认继承，第三方仓库就成了隐式技能源。**提升层**：工具/治理。

## r1004C · 条件 vs agent 的语言判据 + 结构化输出最少字段（来源：activepieces 官方文档 `agents/in-flows.md` 2,591B `eed87faa2098`，2026-11-21 r1004C 一手实拉逐串命中 `If you can write the rule in one sentence without saying "depends", it's a condition, not an agent` / `Ask for the fewest fields the next step needs. Every extra field is one more thing to get wrong` / `A flow can only run it once it's published`；与 §确定性条件优先/路由要不要用模型分工——那条管理念，本条给可操作的语言判据与输出最小化，全库"depends 判据/fewest fields"0 命中）
- **★"一句话写得出且不含 depends"=条件不是 agent**：判定某步该用确定性条件还是 agent 的**语言测试**——如果你能用一句话写出规则、且句子里不需要说"depends（看情况）"，那它就是**条件**（IF/路由），不该上 agent；一旦规则要"看情况"才说得清，才是 agent 的语义判断面。判据：**确定性条件优先有了可操作判据**——别把"能写死的规则"交给模型概率执行；"depends"是语义不确定性的语言信号，出现它才考虑 agent；与 §场景枚举即出口衔接：能枚举场景=能写条件=不用 agent。
- **★结构化输出只要下一步需要的最少字段**：agent 返回 prose 难以分支（措辞每次漂移），要结构化字段（如 category/urgency/needs_human）供下游路由；但**只 ask 下一步真正需要的最少字段——每多一个字段就多一个出错点**。判据：**输出字段最小化是可靠性纪律**——不是"字段越全越好"，多余字段增加模型出错面与校验负担；按下游实际消费反推字段集，与 §工具返回值长什么样/接口最小化同族。
- **★Run Agent 步骤只跑 published 版**：flow 里的 Run Agent 步骤用 agent 的 instructions/tools/model（AI Model 留空）；草稿 agent 虽列出但**须 publish 后 flow 才能跑**，编辑经 publish 才到达 flow（与 ed r846C publish 传播一致）。判据：**flow 消费的是发布态不是编辑态**——测试草稿绿≠flow 行为，改 agent 要 publish 才影响下游 flow。**提升层**：工作流（条件/agent 选型与输出最小化）/ 可复用 Skill（语言判据）。触发词：一句话不含 depends 是条件、condition not agent、确定性条件语言判据、depends 语义信号、结构化输出最少字段、fewest fields、每多字段多出错点、按下游消费反推字段、prose 难分支措辞漂移、Run Agent published 版、AI Model 留空、草稿须 publish flow 才跑。

## r1087C · 动手前的两个"减法"问题：能不能删掉一层，而不是写得再干净一点（来源：GitHub `cursor/plugins`·`thermos/skills/thermo-nuclear-code-quality-review/SKILL.md`（SHA `ac76a2bc…`），2026-12-05 r1087C 实拉；逐串命中 `Delete a whole layer of indirection rather than polishing it` / `this abstraction seems unnecessary. can we just keep the direct flow?` / `Prefer the solution that makes the code feel inevitable in hindsight`）
- **★先问"删不删得掉一层"，再问"怎么写更好"**：能通过重排让整个分支/模式/层不再需要的方案，优先于把这个层写得更整洁；目标形态是"事后看像本来就该这么写"。→ 判据：**把多余的东西打磨得很漂亮，仍然是多余的东西**；YAGNI 不只在"要不要这个功能"，也在"要不要这层间接"。
- **★薄封装不算实现，直接流优先**：identity wrapper、只透传参数的 helper、泛型机制包住一个简单对象——加进来只是多一层要读的东西。→ 判据：**抽象必须自己挣饭吃**；说不清它挡住了哪种变化，就别加。
- **提升层**：模型（减法优先的决策偏好）/ 工作流（写前两问）。触发词：delete a layer、polishing indirection、identity wrapper、direct flow、inevitable in hindsight。

## r1103C · 阶梯要跑在读懂之后，不能拿来代替读；每次收尾必须自报"跳过了什么、没查什么、有什么风险"（来源：raw.githubusercontent.com/DietrichGebert/ponytail/main/README.md 15,073B `12557e695304`（v5），2026-12-05 r1103C 一手 raw 实拉；逐串命中 `The ladder runs *after* it understands the problem, not instead of it: it reads the code the change touches and traces the real flow before picking a rung` / `Lazy about the solution, never about reading` / `Every reply ends with what was skipped or not checked and any risk you should know` / `Logic with a branch, a loop, a parser, money or security leaves one small test behind` / `The rule was never "fewest tokens."` / `how often it reused existing code instead of writing new code`）

- **★省代码的阶梯必须后置：先读改动会碰到的代码、跟一遍真实流程，再开始挑台阶**：官方 v5 把顺序写死——理解问题在前，7 级阶梯在后，并给出反口号 `Lazy about the solution, never about reading`。→ 判据：**"这不需要存在"这句话有两种用法**——读懂之后说是删复杂度，没读懂就说是在拿省事掩盖无知；阶梯一旦前置，它就会奖励"猜一个更小的方案"而不是"找到真正的那条流"。与 §有界≠最小的分工：那条管改动边界，本条管**判断之前的阅读义务**。→ **提升层**：模型（偷懒的边界）/ 工作流（先读后省）。触发词：阶梯后置、先读后省、trace real flow、lazy about solution never about reading、别用 YAGNI 遮无知。
- **★收尾必须自报三项：跳过了什么、没检查什么、可能有什么风险**：官方要求每条回复都以这三项结束；与之配套的是"带分支/循环/解析/金钱/安全的逻辑必须留一个小测试"。→ 判据：**沉默的省略会被读成"都验过了"**——省代码本身没错，错在把省掉的部分藏起来；三项披露把"我判断这里不必改"变成可被反驳的声明，也把风险从"用户自己发现"提前到"交付时就知道"。与 §验证五步的分工：那条管**说结论前怎么验**，本条管**没验的部分怎么交代**。→ **提升层**：模型（交付话术）/ 工作流（收尾清单）。触发词：skipped、not checked、risk、三项披露、带逻辑必留小测试、省了要说。
- **★衡量"省"要看复用率，不只看行数**：官方面板把 `reuse`（多少比例复用了既有代码而不是新写）与成本、token、测试通过情况并列展示。→ 判据：**行数少可能是删功能，复用率高才是真的没造轮子**——只盯 LOC 会奖励"把逻辑塞进一个更短的函数"，而复用率会奖励"先找到项目里已有的那个 Input/工具再接线"。→ **提升层**：工具（自评指标）/ 工作流（省代码的度量）。触发词：复用率、reuse %、不是 LOC、别把逻辑压短、先找现成的。

## r1114B-2 · 多 agent 的上下文账：共享前缀才可缓存、子 agent 只拿任务包、记忆设水位（来源：Anthropic《Prompt caching》、AutoGen《Memory》、Google ADK《State》、LangGraph《Persistence》、LlamaIndex《Memory》，2026-12-06 实拉）

- **★缓存按前缀命中，且顺序固定为 tools→system→messages**：Anthropic 逐字——cache 写入只发生在断点，"a hash of the prefix ending at that block"；未命中时向后回看最多 **20 个 block**；断点必须放在"跨请求完全相同的最后一块"，放在带时间戳/本轮输入的尾部会永远不命中。→ 判据：**多 agent 共享的工具定义与系统提示放最前并保持字节级稳定，私有上下文放后面**；某个 agent 改动共享段一个字符，所有 agent 的缓存一起失效。**提升层**：工具（断点位置）/ 工作流（前缀治理）。
- **★缓存是价格杠杆不是免费加速**：5 分钟写入 1.25× 基础输入价、1 小时写入 2×、命中读 0.1×；同一请求混用 TTL 时**长的必须排在短的前面**。→ 判据：**高频复用的长系统提示用 1h 写一次，一次性上下文不要写缓存**；先算"复用次数 × 省下的 0.9"是否盖过写入溢价。**提升层**：工具（成本模型）。
- **★子 agent 拿"任务包"，不继承父 agent 全历史**：AutoGen 的 memory 是在每步前 `query` 再 `update_context`；ADK 的 `temp:` 只在一次 invocation 内共享；LangGraph 子图有独立 checkpoint namespace，父图不自动看到子图状态，跨边界要显式用 store。→ 判据：**委派时传目标、约束、已确认事实、必要片段**；把全历史复制给子 agent，会让 token 账单与污染面同时翻倍。**提升层**：模型（委派粒度）/ 工作流（任务包模板）。
- **★给每个子 agent 设 token 水位与溢出顺序**：LlamaIndex 默认 `token_limit=30000`、短时历史占比 0.7、一次 flush 3000，超限按 block `priority` 截断，`priority=0` 永不淘汰。→ 判据：**先 flush 到长期记忆，再按优先级截断**；没有水位，长任务会在最关键的收尾阶段被上下文挤爆。**提升层**：工具（预算参数）/ 工作流（溢出策略）。

**来源与判非**：Anthropic 官方 prompt caching 页（前缀顺序、20 块回看、1.25/2/0.1 倍率、TTL 顺序）为一手；LlamaIndex 水位三参数与 priority 为一手；ADK `temp:` 与 LangGraph 子图 namespace 为一手。判非：`token/缓存治理 1:5:0.1` 已在别处作为经验比例出现，本节给的是官方计费倍率与前缀哈希机制，非同一命题；`子代理用什么模型` 已有，本节只补"上下文怎么切"。
## r1147B · 精简有五类例外不压缩（用户索要解释 / 错误报告 / 失败测试输出 / 安全警告 / 破坏性确认）；换输出风格默认会顶掉原有工程指令段（来源：Claude Code《Output styles》实拉）（全文见 references/knowledge-base.md）

## r1159C-2 · output style 是"改系统提示"，不是"加提示"（来源：docs.claude.com/en/docs/claude-code/output-styles 2026-12 r1159C 实拉；逐串命中 `Output styles change how Claude responds, not what Claude knows` / `Custom output styles exclude instructions for coding ... unless keep-coding-instructions is true` / `changes take effect the next time you start a new session` / `force-for-plugin ... apply this style automatically whenever the plugin is enabled ... Overrides the user's outputStyle setting` / `If multiple enabled plugins set this, the first one loaded wins`）

- **它会关掉默认工程指令**：自定义 output style 默认**排除**编码相关系统指令（含"用测试验证代码"），只有 `keep-coding-instructions: true` 才保留。判据：**写"只输出结论"的风格时想清楚要不要留验证纪律**——否则模型不再自测。
- **改完要新会话**：style 在会话启动时写入系统提示，改动下个会话才生效（为保持前缀稳定、让 prompt cache 继续命中）。判据：**"我改了风格没反应"先看是不是旧会话**。
- **`force-for-plugin` 是静默接管**：插件可在其 output style 上设 `force-for-plugin: true`，插件启用即强制套用、**覆盖用户选择**；多个插件都设时**先加载者赢**。判据：**装插件后发现输出风格变了，先查它的 output-styles 里有没有这个字段**——这是用户不可见的最高优先级。
- **与相邻机制的分工**：CLAUDE.md 是"作为用户消息追加"；`--append-system-prompt` 是"往系统提示追加"；output style 是"替换系统提示的软件工程部分"。判据：要改口吻/格式用 style，要加项目事实用 CLAUDE.md。
- **提升层**：工具 + 治理。触发词：output style、keep-coding-instructions、下个会话生效、prompt cache、force-for-plugin、覆盖用户设置、先加载者赢、--append-system-prompt 区别。

## r1214B-1 · 48 小时原型：四阶段时间盒 · 三件证据物 · 拒绝 vanity demo（来源：DeepLearning.AI《A practical playbook for GenAI fast prototyping》`deeplearning.ai/blog/a-practical-playbook-for-genai-fast-prototyping` 114,560B，2026-12-10 r1214B 实拉；逐串命中 `A prototype doesn’t need to impress—it needs to test.` / `keeping track of what you test ... saving prompts, retrieved contexts, and outputs` / `avoid vanity demos`）

- **先做能测的原型，再决定要不要写生产实现**：48 小时不是交付期，而是「验证方向或学到足够多去转向」的时间盒；原型的最低验收是别人能自己上手试，不是界面好看。
- **四阶段固定顺序**：① Frame——一个用户、一个 job-to-be-done、写清「好答案长什么样」、备几组测试用例；② Build minimal loop——只有输入与响应的裸界面，允许先硬编码输出，先确认流程能跑；③ Ground and refine——接小数据集与检索，补 role/format/examples，开始量准确率与相关性；④ Share and observe——给几个人真用，记卡点、成功与失败模式，再决定继续或转向。
- **三件证据物必须随原型保存**：prompts、retrieved contexts、outputs；没有这三样，下一轮无法比较、无法复现改进，测试得到的洞察会丢。判据：**交付原型时同时交付证据包**，而不是只给一个能点的页面。
- **三类典型坑**：过早打磨 UI（真实用户一上手界面就会变）、提示过虚（“summarize this text” 不可评估，要写清受众与格式）、vanity demo（好看但不挂指标与测试用例，只能靠“感觉”判断）。
- → 判据：**动手写生产代码前，先用时间盒原型换一次真实证据**；说不清「哪个用例、哪个指标、失败模式是什么」的演示不算验证。
- **提升层**：工作流（立项前的原型准入）/ 可复用 Skill（48 小时四阶段检查单与证据包清单）。

## r1219A-2 · 非琐碎工作先造“可重跑杠杆”：手工做第一单元 → 工具复跑证明 → 工具必须进交付（来源：GitHub `backnotprop/pstack`·`skills/principle-build-the-lever/SKILL.md`（SHA `8f9b5a931b10839ad5ef71ce43d5411c2c7a1f6b`），2026-12-10 r1219A 实拉；逐串命中 `The bar is triviality, not repetition` / `Do the first unit by hand, then build the tool and prove it by rerunning it on that unit` / `Make it safe to rerun` / `A deterministic tool beats fan-out` / `Applying this produces a file` / `No script, codemod, generator, or delegate skill in the diff means you didn't apply it` / `Commit it when the work outlives the session` / `Build the smallest script that does or proves the job, never a framework`）

- **★判据是“琐碎度”，不是“重复次数”**：只有“两三个一眼就能改完的编辑”可以纯手工；其余工作（编辑、迁移、分析、检查）都要先造一个能**做掉或证明**它的工具（脚本、codemod、生成器、可重跑检查），哪怕只做一次。判据：**“以前没做过”不是跳过工具的理由**——一次性的大迁移更需要杠杆。
- **★先手工做第一单元，再用同一单元证明工具**：手工做一份作为基准，接着造工具，并在这一份上重跑，输出必须与手工版一致；工具要可安全重跑（幂等、有范围限制、不会二次污染）。判据：**没在真实第一单元上复跑过的工具，只是设想**；复跑结果对不上，先修工具，不要继续批量。
- **★确定性工具优先于“多派几个 agent”**：能用一个脚本确定性完成，就不要 fan-out；确实要分派时，把**配方、验证契约、围栏**写成一份只读 skill 给所有执行者，执行者不得改这份 skill。判据：**并行放大的是吞吐，也会放大不一致**；没有统一配方与验收契约的并行，只是把返工也并行化。
- **★工具必须出现在交付物里**：diff 中没有脚本/codemod/生成器/委派 skill，等于没应用本条；跨会话还会用到就提交，不留在临时目录。判据：**“我手动做完了”不算交付杠杆**——下一次还得从头手工。
- **★最小脚本，不造框架**：工具只需覆盖“做掉或证明这件事”的最小动作；不要为了一个迁移写出抽象层、插件系统、配置 DSL。判据：**杠杆的价值是复跑与证明，不是可扩展性**；框架化会让维护成本超过手工。
- **与既有“命令复杂就固化脚本”的分工**：那条按“第一次难跑对”触发，解决的是命令拼装；本条按**任务非琐碎**触发，要求工具成为可复核的交付物，并用第一单元证明，重叠约 45%，独有增量 >55%。
- **提升层**：工具（脚本/codemod/生成器/可重跑检查）/ 工作流（手工基准→工具→复跑证明→提交）/ 可复用 Skill（委派配方与验证契约）。触发词：build the lever、triviality not repetition、first unit by hand、prove by rerunning、safe to rerun、deterministic tool beats fan-out、tool in the diff、smallest script not a framework。
## r1219C-2 · 多步工作按“可验证单元”推进：每单元从已知好态→一改→检查→前进，交付顺序本身证明工作（来源：GitHub `backnotprop/pstack`·`skills/principle-sequence-verifiable-units/SKILL.md`，SHA `3998185a29f287f6f30f0909c98ac4e2af5ddb97`，2026-12-10 r1219C 实拉）

- **单元是一个括号，不是一批改动**：已知好态 → 只做一个改动 → 跑检查 → 绿了才进下一个；不绿不前进，不用“后面一起修”把红态带进下一单元。
- **扫式/迁移/同类编辑也按单元跑检查**：即使改动由脚本、codemod 或生成器批量完成，每个单元仍要单独跑一次检查；工具只负责改，不负责证明。
- **交付顺序要能自证**：先交能复现问题的失败测试，再交修复；先交减法，再交重塑；先交基线，再交处理；每个 commit 单独落地、单独可回退，不把“证明”和“改动”塞进同一个不可拆的提交。
- **与 r1219A-2 的分工**：A2 管“非琐碎工作先造可重跑杠杆”，本条管“把工作切成可验证单元并排对提交顺序”，重叠约 30%；两者合用是“先造尺，再逐段量”。
- **提升层**：工作流（单元边界与提交顺序）/ 可复用 Skill（多步工作单元检查单）。触发词：verifiable units、known-good state、one change run the check、sweep、migration、failing test first、subtraction before reshape、baseline before treatment、each commit lands on its own。

## r1221B-3 · 没有现成 playbook 时，先把“工作流本身”设计成第一交付物：严格度按风险配、最未知先做、验证基线先于改动（来源：GitHub `backnotprop/pstack`·`skills/figure-it-out/SKILL.md`（SHA `625a53c4d8be54dcca071952859aeaa1e0ccff9c`），2026-12-10 r1221B 本轮实拉；逐串命中 `The deliverable before any code is the workflow itself` / `definition of done as a falsifiable predicate` / `rigor level, biased high` / `rigor is gates and artifacts, not "try harder"` / `Sequence riskiest-unknown-first` / `Build the verification harness before the work, with the baseline captured from the pre-change state` / `A verdict is VERIFIED, NOT VERIFIED, or INCONCLUSIVE`）

- **★任务没有更窄的 playbook 可套时，第一交付物是“阶段化工作流”，不是代码**：工作流要同时满足三件事：严格度随任务风险缩放、按科学方法跑假设循环、留下人走后仍可审计的决策轨迹。→ 判据：**大型迁移/多部分改动/人离线后复核的活，直接开写代码就是把形状先锁死**。
- **★长跑前先 frame 三件，且严格度“偏高”而不是“再努力点”**：完成定义必须是可证伪谓词；范围量化到大致单元与工时，并列出 grounding 暴露的阻塞；严格度按风险配——单向下车/高爆炸半径加码，可逆低风险减码，严格度具体表现为**闸门与工件**。多小时的 run 至少换一个检查点；可逆工作可直接推进。→ 判据：**说不出“什么结果算完成”，长跑只是在延长不确定**。
- **★设计阶段：原子可独立落地单元、最未知先做、脚手架与验证先于功能**：验证 harness 必须在工作前建好，并抓取改动前基线，让检查读成“旧值 vs 新值”；把设计出的阶段列表写下来，这张表就是人审的对象；只在真正的接缝扇出，每个 worker 独立工作树/分支。→ 判据：**没有改动前基线，所谓“验证”只是看新结果顺眼**；最未知不先做，最后才发现方向错。
- **★执行循环：一单元一假设，最小改动，对真实工件测谓词，推进则留、未推进则回滚**：验证靠检查工件，不信自报；过得太容易先怀疑观察方法而不是系统；委派工作配 judge，worker 钻闸门就重置并加固契约；**闸门本身错了，就在独立改动里修闸门**，不要绕过；结论只有 VERIFIED / NOT VERIFIED / INCONCLUSIVE，inconclusive 不算 pass。→ 判据：**把 inconclusive 写成 pass，会把“没测出来”伪装成“通过”**。
- **★收尾：整件对 frame 谓词在真实产品上验收，重复纠正编码成闸门/lint/脚本**：决策轨迹按 r1221A-1 台账逐段落行；最终回答交代“设计了什么 playbook、严格度为何、轨迹在哪、对谓词验了什么、还开什么口”。→ 判据：**只验 harness 不验真实产品，是通过了替身而不是任务**。
- **与 A 轮条目的分工**：r1221A-1 管决策台账格式，r1221A-2 管爆炸半径，r1219A-2 管可重跑杠杆；本条补**无 playbook 时的阶段化设计、风险配严格度、最未知优先、预改动基线、VERIFIED/NOT VERIFIED/INCONCLUSIVE 三态**，重叠约 35%，独有增量 >65%。→ **提升层**：工作流（长任务工作流设计）/ 可复用 Skill（figure-it-out 阶段模板）。触发词：figure it out、no playbook、workflow as deliverable、falsifiable done predicate、rigor level、riskiest unknown first、baseline before change、VERIFIED NOT VERIFIED INCONCLUSIVE。

## r1222B-3 · 先定谁决定下一步：workflow / agent / hybrid 三分（来源：Dify《AI Agent or Workflow? How to Choose the Right Approach》`https://dify.ai/blog/ai-agent-or-workflow-how-to-choose-the-right-approach`，2026-10-16，2026-12-10 r1222B 实拉；逐串命中 `The distinction is who decides the next step` / `The model selects from approved tools` / `The builder defines the sequence` / `Keep the agent's role narrow and observable` / `Start with a small test set` / `record failures as well as successes`）

- **★先问“谁决定下一步”，不是“有没有用 AI”**：workflow 由 builder 预先定义步骤、条件和分支；agent 由模型在运行时从已批准工具/动作里选下一步。两者都可以用 AI。→ 判据：**用不用模型不是分类轴，控制权在哪才是**；控制权说不清，方案一定会在异常路径上失控。
- **★agent 只在“路线随请求变化、无法完全预先枚举、且有可评估结果”时上**：适合重复发生、需要判断、结果可验收的工作；设计重点是限工具、限权限、定暂停条件。一次性的聊天请求不必上 agent；步骤和规则已知的流程优先 workflow，把异常与失败路径写显式。→ 判据：**为了“智能”把已知 SOP 交给模型，是拿确定性换不确定性**。
- **★hybrid 是默认的中间解：workflow 定边界，agent node 只处理一个变量步骤**：前后步骤由 workflow 负责校验、取上下文、审结果、路由/建单；agent 只在节点内选诊断工具或起草。→ 判据：**agent 的角色要窄且可观察**；它不能顺手改流程边界。
- **★建之前对齐四件事**：outcome（好结果长什么样）、boundaries & auth（谁能用、怎么认证、每个用户能访问哪些工具/数据、哪些动作要审批）、quality（结果/错误/升级怎么测）、ownership（上线后谁维护应用与知识）。→ 判据：**四问答不清就开工，后面一定返工**。
- **★先小测再放权**：测试集覆盖不清楚的请求、冲突信息、不可用工具、越界任务；指标看任务完成、解决时长、正确升级、人工修正量；成功与失败都记录。早期只让 agent 推荐/起草，结果稳定后再逐步扩权。→ 判据：**一开始就给写权限，是在用真实数据做压力测试**。
- **与既有“workflow 即第一交付物”条目的分工**：那条管“没有 playbook 时先把工作流做出来、用谓词验收”；本条管**在 workflow / agent / hybrid 之间怎么选、权限怎么渐进放开**，重叠约 40%，独有增量 >60%。→ **提升层**：工作流（方案形态选择）/ 可复用 Skill（agent 上线前四问与测试集）。触发词：who decides the next step、agent vs workflow、hybrid agent node、approved tools、pause conditions、outcome/boundaries/quality/ownership、small test set、recommend or draft first、expand permissions。

## r1251A-1 · 循环的出口要枚举，不能只有"跑完/超时"：七个 completion_reason + 三道刹车 + 死循环与健康轮询的分界线（来源：GitHub `MervinPraison/PraisonAI`·README 72,843 字符，2026-12-12 r1251A 经 GitHub API 实拉；逐串命中 `Hard iteration caps, budget ceilings, no-progress detection and completion checks — every brake is explicit` / `completion_reason` / `goal | no_tool_calls | max_iterations | timeout | doom_loop | needs_help | error` / `Doom-loop detection is on by default` / `Repeated identical tool calls and A→B→A→B oscillation get caught — while a poller whose output keeps changing does not` / `on_budget_exceeded="stop"`）

- **★退出原因是返回值的一等字段，不是日志里的一句话**：循环结束时必须给出**七选一**的枚举——`goal`（达成目标）、`no_tool_calls`（模型不再调工具，等价"它认为做完了"）、`max_iterations`、`timeout`、`doom_loop`、`needs_help`（需要人介入）、`error`（含预算超限）。判据：**只区分"成功/失败"会把"跑满上限"误报成失败、把"模型自己说完了"误报成成功**；七值里只有 `goal` 能算达成，`no_tool_calls` 是"自称完成"，需另验。
- **★刹车三道都要显式给数，缺一道就有无限跑的路径**：最大迭代 `max_iter`、预算上限 `max_budget`、超限行为 `on_budget_exceeded`（如 `stop`，超限抛 `BudgetExceededError` 并在 `completion_reason` 里落成 `error`）。判据：**只设迭代上限，会在长工具调用里烧钱；只设预算，会在廉价死循环里磨时间**；两者与超限动作三者同框才算闭环。
- **★死循环的判据是"重复"与"振荡"，不是"轮次多"**：被抓的是**重复的相同工具调用**与 **A→B→A→B 振荡**；一个每次输出都在变的轮询（poller）**不会被误杀**。判据：**按"调用指纹序列"判死循环，不按轮数判**——按轮数判会把正常的长轮询掐死；重复型病灶修"给它的输入/前置条件"，振荡型病灶修"状态谓词"（让一个动作做完后另一个不再成立）。
- **★自主循环要区分"谁在驱动"**：`autonomy=True` + `run_autonomous(..., max_iterations=5)` 才是自驱循环；普通 `start()` 是一次委托。判据：**自驱模式的每一次迭代都要能被外部审计**（记 fingerprint、记退出原因），否则长跑结束只剩一个结果，无法解释为什么停。
- 落地动作：任何自建循环/定时任务/重试器，收尾都返回 `completion_reason` 七值之一；日志头行固定打印 max_iter / 预算 / 已用轮次；死循环用"调用指纹重复或 A→B→A 振荡"判定，触发时保留最后一段调用序列。
- 提升层：工作流（循环契约）/ 工具（退出枚举与刹车参数）。触发词：completion_reason、七种退出原因、max_iter、max_budget、on_budget_exceeded、doom loop、A→B→A 振荡、poller 不误杀。

## r1252A-1 · 刻意走捷径要留"可收割的凭证"：`shortcut:` 注释 + 债务账本 + 可换关键词（来源：GitHub `DietrichGebert/ponytail`·README 15,448 字符，2026-12-12 r1252A 经 GitHub API 实拉；逐串命中 `They mark a deliberate shortcut and when to revisit it` / `and /ponytail-debt collects them into a ledger` / `Harvest the shortcut: comments you've deferred into a ledger, so "later" doesn't become "never".` / `Say so in your project's CLAUDE.md or AGENTS.md, then run /ponytail-debt <your word>`）

- **★捷径要显式写成"有意为之＋何时回来"，否则会被当成疏漏**：官方用 `shortcut:` 注释同时标注"这是刻意做浅"和"什么条件下该回来处理"。→ 判据：没标记的捷径，后来的人只有两种误读——当成没做完替你"顺手补全"，或当成技术债永远没人碰；标记把"省"从默认缺陷变成有到期日的决定。与 §收尾自报 skipped/risk 的分工：那条交代"这次没做什么"，本条登记"这次故意做浅、以后要补"。
- **★注释必须能被机器收割，账本按年龄排序**：固定前缀 `shortcut:` 后接理由与重访条件，用一条收割命令（`/ponytail-debt`）把这些散落注释汇总成账本，目的写死为"so 'later' doesn't become 'never'"。→ 判据：只写在代码里不汇总，等于没登记；账本要能按"最老/最常出现"排序，先还利息最高的那笔。
- **★前缀是约定不是品牌，项目可在自己的指令文件里换词**：换词方式是在 `CLAUDE.md` / `AGENTS.md` 里声明，然后按新词重跑收割命令。→ 判据：**格式由项目定、语义固定为"刻意＋重访条件"**；换词不该改变收割行为。
- **★账本条目要有到期条件，不能只有"以后处理"**：重访条件写具体触发（改到这个模块、流量翻倍、下一次重构），没有触发条件的条目等同于放弃。→ 判据：**写不出"什么情况下必须回来"的捷径，应当当场删掉而不是记账**。
- 落地动作：任何"先这样、以后再说"的实现，当场留 `shortcut:` 注释（理由＋重访触发）；每次交付前扫一遍新增注释并入账；账本按年龄与重复次数排序，老账优先。
- 提升层：工作流（捷径登记与收割）/ 可复用 Skill（债务账本模板与重访条件写法）。触发词：shortcut 注释、债务账本、debt ledger、later 变 never、重访条件、故意做浅要标记、可换关键词。
## r1285A-3 · Hook 是观察者不是控制器：返回值不改流程、messages 不是发送 API，验证必须走真实投递路径（来源：OpenClaw `automation/hooks/writing-hooks` 正文 36,455 字符，2026-12-13 r1285A 实拉；逐串命中 `Returned values do not block, cancel, or rewrite the operation` / `Pushing to event.messages is not a general send-message API` / `those paths do not deliver this hook's event.messages` / `Workspace placement is not an agent sandbox`）

- **★handler 的返回值没有任何控制力**：`Returned values do not block, cancel, or rewrite the operation`，要拦要改必须靠别处。→ 判据：**想让 hook 当闸门是设计错位**；hook 只适合记录、补消息、埋点。
- **★`event.messages` 只在部分生产者里被当回复**：聊天命令 /new、/reset 会 await 并拼接后回复；Control UI、webchat、`sessions.reset` RPC 这几条路径**不投递**。→ 判据：**别把它当 send API**，投递边界按生产者逐条查。
- **★验证通道必须等于投递通道**：官方明确"别用 Control UI / webchat / sessions.reset RPC 做聊天回复验证"，要用会路由回复的真实会话（如私聊 bot），日志标记只能证明事件跑过。→ 判据：**旁路测过≠线上能用**；验证要跑在生产同路径。
- **★`context` 是观测快照不是可写状态**：字段随生产者变，`cfg` 并非每个事件都有，patch 事件给的是克隆快照；唯一显式可写的是 `agent:bootstrap` 的 `context.bootstrapFiles`。→ 判据：**在 hook 里改上下文前先确认该字段是否被克隆**。
- **★放工作区不等于会被加载**：文件可放 `<workspace>/hooks/<name>/`，但仍需显式 enable，且工作区位置不是沙箱、不保证 Gateway 加载。→ 判据：**"文件在了"不是"生效了"**，enable 与加载日志都要看。
- **与既有条分工**：本技能既有条目管必然执行机制（hooks 优于提示词叮嘱）；本条管**hook 的能力边界与验证路径一致性**，重叠约 35%，独有增量 >60%。→ **提升层**：工具（hook 契约）／工作流（验证路径对齐）。触发词：hook handler contract、event.messages、not a general send API、delivery path、context snapshot、workspace placement。

## r1308C-1 · 增量验证：只跑受影响集合、复用未变输入的通过结果，exit 2 是“覆盖不足”不是失败（来源：GitHub `paperclipai/paperclip`·`AGENTS.md`，SHA `aceb05814d96ad2dde7a9ecfb93b469cc885ca73`，2026-12-14 r1308C 经 GitHub MCP 实拉；逐串命中 `This selects affected Vitest files with the same conservative dependency policy as CI` / `It includes committed, staged, unstaged, and untracked changes against the merge base` / `it reuses passing checks whose inputs are unchanged` / `Use --base <ref> for another base, --explain to inspect the selection, and --no-cache for fresh execution` / `Exit 2 means the change needs broader verification`）
- **★默认跑“受影响集合”**：以 merge base 为界，已提交/暂存/未暂存/未跟踪全算进来；这次没动到输入的、上次已经通过的结果直接复用。
- **★三种结果分开记**：通过 / 失败 / **exit 2＝这次选择证明不了**（需要更大覆盖面）。第三种不是失败，也绝不自动升级成全量重跑——要么交给 CI，要么显式 `--full`。
- **★选择必须可解释**：`--explain` 打出为什么选这些用例、`--base` 换基线、`--no-cache` 强制重跑；选择器不透明，等于拿验证预算赌博。
- **判据**：**“不确定就全量跑一遍”是把验证预算当无限的**——改一行跑全仓，跑的不是严谨，是焦虑。
- **与既有条分工**：外部条管“按改动影响面选测试”；本条补**结果复用、三态语义与禁止自动升级**。重叠约 40%。→ **提升层**：工作流（验证预算）／工具（选择器参数）。

## r1406B-1 截断式压缩是"永久且无备份"的另一条路

来源：docs.openclaw.ai 的 `cli/sessions.md` compact 段（2026-12-17 r1406B 重拉后实读）。

**两条压缩路径性质完全不同**：不带行数上限时由 Gateway 做 **LLM 摘要**，CLI 不设客户端截止时间，生命周期归 Gateway；带 `--max-lines n` 时是**把 SQLite transcript 永久截断到末尾 n 行**，**这条路径不产生任何备份归档**。要可回溯就用摘要路径或先导出，别指望截断留后路。

**成功判据看索引是否已重建**：截断后由存储 worker 重建保留 transcript 的索引，**重建完成才报成功**，所以下一轮不必等后台索引维护；这跟"命令返回 0 但索引还在后台补"是两种收尾。

**失败必须非零**：压缩失败或 Gateway 不可达一律非零退出，脚本与定时任务才不会把"静默无操作"当成功；会话不存在在两种模式下都是错误；会话存在但无历史/无可截断则是**显式 no-op**。

**斜杠命令不是压缩入口**：从 CLI 用消息方式发 `/compact` 会被授权发送者检查拒掉并给出正确指引，不会静默成功——判断一个"命令"是否真的执行，看它有没有对应 CLI/RPC 路径，别看输出像不像。

## r1495B-3 · 优化验收的三条硬纪律：度量口径分层、只收"无交易"收益、两轮无候选即停（来源：`1jehuang/jcode` `docs/MEMORY_BUDGET.md`（SHA `69ca3257f58f`，41,514B，2026-12-21 r1495B 经 GitHub MCP 实拉）；逐串命中 `JSON size is an attribution proxy, not a guaranteed heap bound` / `Removing a serialization allocation does not qualify as a no-tradeoff gain when it adds that CPU cost` / `Two ranked follow-up passes finding no further actionable candidate establish a practical stopping point`；全库 `attribution proxy` 0 命中）

- **★度量口径必须分层，别拿代理当上界**：文档把 allocator-live 字节、进程 PSS/private、唯一 backing、字符串容量、序列化 JSON 大小分开列，并明说 `JSON size is an attribution proxy, not a guaranteed heap bound`。判据：**报"省了多少"必须同时报是哪一种口径**——用序列化大小冒充堆占用是最常见的虚报。
- **★只收"无交易"的收益，有代价的一律拒**：一个 4 KiB 有界哈希写入器省了分配却让 CPU 涨 **26%/31%/16%**（小请求/多小字段/大 Unicode），被明确拒绝；wire 压缩省了容量但**没有可测的峰值内存收益**，也被拒。判据：**"省了 X"必须附"没花 Y"**；只改善计数器的优化不算优化。
- **★停止判据是"两轮排序复查找不到可行动候选"**，不是"理论上还能优化"：官方写明这不构成"不存在优化"的定理，但**不得仅因理论潜力重开已盘过的清单**；每个剩余归属项都要留下处置结论或"缺归因"的说明。判据：**优化轮要有终点声明**，否则会变成无限"再挖一层"。
- **★落地验证要用隔离工作负载，不用生产重启推断**：固定二进制、私有 home/socket、同 session 数下的稳定采样，并显式排除繁忙 profile；每次结论都要标注"这是该 fixture 的测量，不是生产 RSS"。判据：**没有配对测量的"节省"只能标"结构改善"**。
- **判重**：本技能既有条管"token 节省率分层、压缩策略、脚本失败非零"；本条补**性能/内存优化的验收纪律与停止条件**，重叠约 25%，独有增量 >70%。
- **提升层**：工作流（优化验收流程）／可复用 Skill（三层口径表 + 两轮停止法）。触发词：attribution proxy、no-tradeoff、CPU 涨被拒、两轮无候选即停、隔离 fixture、不是生产 RSS。

## r1541A-3 · 放不进提示的技能靠 `skills_search`/`skills_read` 兜底，但"搜不到"可能只是没搜全；每个技能固定吃掉约 97 字符（来源：docs.openclaw.ai `tools/skills`，24,539 B，2026-12-23 r1541A 实拉；逐串命中 `Default limit 5, max 20; query 1-1,000 characters` / `Loads the complete SKILL.md, up to 256 KiB` / `Symlinks and paths outside the skill are rejected` / `If coverage shows that some skills were searched only in part, an empty result does not prove that no skill applies` / `Allowing read also allows skills_read` / `A run with toolsAllow: [] has no skill tools` / `Each skill adds about 97 characters plus its name, description, and location` / `Above skills.limits.maxSkillsPromptChars, OpenClaw shortens descriptions first` / `await skills.search(query, limit)` / `dispatch_action`）

- **★`skills_search` 默认只回 5 条、最多 20 条，query 限 1–1,000 字符**，命中范围是本会话**能用的技能**、不含外部市场。判据：**结果空要看 `coverage`——被标"只搜了一部分"时，空结果不证明没有可用技能**，改小 query 或直接 `skills_read` 点名。
- **★`skills_read` 读整份 `SKILL.md` 上限 256 KiB**，带 `relativePath` 才读伴侣文件（仅本地网关技能、UTF-8 ≤256 KiB）；**符号链接与越出技能目录的路径一律拒绝**。判据：把 references 拆小、按需读，不要指望一次读完整库。
- **★权限是连带授予的**：允许 `read` 就等于允许 `skills_read`（除非单独拒绝）；而 `toolsAllow: []` 的运行**没有任何技能工具**，远程工作节点也没有搜索工具。判据：**"模型找不到技能"先查这一轮的工具白名单**，不是先怀疑索引。
- **★成本是每个技能固定的 ≈97 字符 + name/description/location 三行**：超过 `skills.limits.maxSkillsPromptChars` 时**先缩描述、再缩列表**。判据：**描述写得长=直接吃掉其他技能的额度**，摘要类字段按"能区分就行"写。
- **★Code Mode 与 Tool Search 下调用路径不同**：`await skills.search/read/list`，或 `dispatch_action` 传 `{"id":"skills_search","args":{...}}`——别把工具名当函数直调。
- **提升层**：工具（技能检索/读取契约与限额）／工作流（白名单判断优先于索引排查）。触发词：skills_search limit 5/20、256 KiB、coverage 不全、read 隐含 skills_read、toolsAllow 空、97 字符、maxSkillsPromptChars。
