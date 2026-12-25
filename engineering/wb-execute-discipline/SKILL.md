---
name: wb-execute-discipline
description: 约束多目标批处理的零省略执行与失败攻坚：逐项实跑禁静默跳过，失败换路径，≥2 次必先根因诊断。适用：用户点名一批站点/文件/清单要求「全部完成」或遇超时被拦报错。不适用：简单单步问答或常规需求澄清（转 wb-spec-driven）。
version: 1.562.15
agent_created: true
module: EI
modules: EI
---

# wb-execute-discipline（执行纪律：覆盖零省略，失败不放弃，错不过三）
来源：用户 2026-09-13 三条原话指令（当日学习循环实测提炼）：
1. **"我让你打开的都必须全部学完 一个都不能少"**
2. **"失败了你要继续进去学习 不能失败了就放弃"**
3. **"如果失败2次以上要思考为什么错 不能一直错误的方式进行下去 然后纠错改正优化以后不再一样错"**
## 一、覆盖零省略（原则一）
- 用户点名过的**每一个**目标（站点 / 仓库 / 文件 / 清单项），本轮都必须**真实执行、真实评估**：
  - 不得用"每轮抽 N 个轮换"代替全表
  - 不得用"上轮已做过 / 已评估过"代替本轮实做（结论必须来自本轮）
  - 不得以"预计无价值"为理由预跳过——判定必须来自实做后的证据
- **"完成"的判定** = 真实执行 → 逐条评估 → 有产出就落地 / 无产出记录判据。三项缺一不算完成。
- 目标清单要**显式列出并逐项打勾留痕**，不靠脑子记；漏项 = 违规。
## 二、失败持续攻坚（原则二）
失败（访问失败 / 超时 / 被拦 / 报错）**不等于放弃**，按路径阶梯逐级换路：
1. **直连**（WebFetch / curl 默认路径）
2. **换端点**：镜像站、备用域名、API/JSON 端点、无 www 域名
3. **浏览器渲染**（agent-browser / playwright，可过部分 bot 检查）
4. **替代入口**：站点官方镜像、缓存页、聚合页
- 每级试过仍失败才可标注"本轮未达"；**只要还有一级路没试，就不许写"放弃 / 跳过 / 略过"**。
- 失败必须**如实留痕**（哪级、什么错误、何时），失败项不算完成，下轮优先补。
### 换路之前先辨错误类型（决定"重试有没有意义"）
来源：Make Help Center `exponential-backoff` / `error-handlers`（2026-09-14 经代理实访）+ 本轮实测样本。
**别把三类失败混成一类处理**——同一路径原样重试只对其中一类有意义：
| 类型 | 特征 | 正解 |
|---|---|---|
| **瞬时（transient）** | 连接超时、5xx、限流、DNS 抖 | **退避后重试有意义**：逐次拉长间隔（1m→2m→10m→30m…），并设**次数/总时长上限**，到顶停手 |
| **确定性（deterministic）** | 403 / 404 / 认证失败 / bot 拦截 / 域名停放 | **重试无意义**（同样是 403，重试一万次还是 403）→ 直接换路（换端点 / 代理 / 认证）或判"本轮未达" |
| **空壳（empty shell）** | **HTTP 200 但正文为空 / 只有 JS 壳 / 停放页** | 也属"没有内容"：**判据要看内容，不只看状态码** |
- **状态码不是全部证据**：本轮实测 `fullstackskills.com` 返回 **200 但正文只有 114 字节**（GoDaddy 停放页）；`chatgpt.com/gpts` 200 / 528KB 但剥掉 script 后正文 **39 字符**（纯 JS 渲染壳）。**只看 200 就记"已实访"是假完成**——要落地一次正文提取（长度 / 关键词 / RSC payload）再判。
- 反过来，**403 也可能只是"路径不对"而不是"内容不存在"**：本轮 `help.make.com` 直连 403 → 换代理后 200 且捞到真方法论。所以 403 的正确反应是**换路**，不是"判死"也不是"原样重试"。
- 判定顺序：**先辨类型 → 再选动作**。瞬时才重试；确定性换路；空壳换提取方式或判无内容。
- **第四种混淆：把"失败"当"合法的空"**（来源 trailofbits second-opinion v2 重写，2026-09-15 实拉）：*preserve Git errors instead of interpreting them as an empty diff*——命令非零退出 / 报错时，产物是"没拿到"，不是"拿到了空结果"。"git diff 为空"是有效结论（没改动），"git diff 执行失败"是证据缺失——两者动作完全不同（前者收工，后者修采集）。判据：**空结果要有"采集过程本身成功"的证据支撑；没有，就按失败走换路，不许按空走收工。**
### 重试前重播种干净骨架：不许在毒化产物上续跑（来源：william-london/ownframework-loop `reseed poisoned semantic retries`，2026-09-15 实拉）
语义校验失败（格式错 / schema mismatch / 结构毒化）后的重试，**不从失败产物上修补，也不把失败产物当起点**：

1. **先归档毒化产物**（可诊断、可追责），再重试——直接覆盖 = 丢证据
2. **用带固定字段的原始模板重播种（reseed）**：schema、run_id、身份、哈希等 fixed fields 由框架预填，重试方不得重写
3. **禁止模型编造替代身份值**：固定字段在进程启动时就畸形 → 停下上报**传输损坏**，不是"帮忙补一个看着合理的"
4. **顶层键集封闭（fail closed）**：出现模型自创的顶层键 = 整体判无效，不是忽略多余键
5. **信封校验 ≠ 就绪校验，分两步**：干净的空骨架**有意**留空语义行——"信封合法"（结构/身份对）与"就绪可交付"（内容填满）是两个独立判定；混成一步会把"合法的半成品"误判为"无效"，或把"没填的骨架"误判为"就绪"
- 与重放幂等配套：重放沿用原产物路径，重播种**必须换新产物**（旧产物已毒化归档）——先判是重放还是重试，再选沿用还是重播种。

### 重试的幂等纪律：重放是同一动作，不是新的一次
来源：GitHub `william-london/ownframework-loop` `docs/STATE_MACHINE.md` + `.agents/skills/of-loop-build`（2026-09-14 增量）：*"A replayed claim is the same pass and MUST NOT increment budget."*

**崩溃后重放的（replay）动作，是同一个动作，不得二次计数 / 二次扣预算 / 二次写证据。** 区分三种情况，别混为一谈：

| 情况 | 是不是同一次 | 处理 |
|---|---|---|
| **重放**（崩溃恢复、同一 pass 重新认领） | 是 | **沿用原路径与计数**，不新增一轮、不重复扣额度 |
| **重试**（动作确实失败、要再做一遍） | 否 | 计一次新的，纳入重试预算 |
| **新一轮**（收到新输入 / 上一轮有产出） | 否 | 正常推进 |

- **判定问一句：这次执行有没有产生新的"东西"？** 没有（只是把上次没跑完的补完）→ 是重放，不计数。
- 重放必须**沿用同一结果路径**，不另开目录——另开目录会让"哪份是最新的"变成悬案。
- 反模式：崩溃恢复后重新认领，预算计数 +1（额度被崩溃吃光）；重放时生成 `result_v2.json` 而不是写回原位。

## 二·五、失败处理是独立构件，不是散落的 try/catch
来源：n8n Docs《Handle errors gracefully》（2026-09-14 实访 Markdown 原文）。

**把失败处理外置成一条可复用的一等通道**（独立的错误处理流程，多个任务共用），而不是在每个步骤里各写一份兜底：

- 每份内联兜底都是"只在这里有效"的一次性代码，**改起来要改 N 处、验证起来一处都没验证过**；外置后只写一次、只测一次、处处生效。
- **同一个错误通道服务多个任务**——失败模式往往相似，重复实现没有收益。

**错误负载必须自带定位信息**，最小四项：
1. **哪个环节失败了**（节点 / 步骤 / 子任务名）
2. **可回访的执行标识**（执行 URL / 运行 ID）——没有它，事后无法还原现场
3. **这是否是一次重试**（`retryOf`）——重试掩盖原发错误是定位失败的头号原因
4. **原始错误与堆栈**，不做美化裁剪

**不同阶段的失败，能拿到的信息不一样**：起步阶段（触发器 / 初始化）失败时，执行上下文尚未建立，只有触发侧信息；后续步骤失败时才有完整执行上下文。**先判断失败发生在哪个阶段，再决定能从错误里问出什么**——用后段的信息结构去解读前段的失败，只会得到"字段缺失"的假象。

## 二·六、限流要预防，不要只靠重试；循环必须有显式终止条件
来源：n8n Docs《Loop》（2026-09-14 实访 Markdown 原文）。

**退避重试是补救，分批是预防——两者都要，但预防更便宜。** 明知道下游有速率限制还一次性全量灌进去，等于故意制造失败再慢慢重试。

- **主动分批**：大批任务切成批（可调批大小）逐批处理。批大小是**效率与被打回概率之间的旋钮**：批太大撞限流，批太小程序开销占比高。
- **按目标调参**：外部 API 按它的限流窗口定批大小；本地批量操作按内存/时间定。
- **别把"重试成功"当成"做对了"**：靠重试扛过去的流程，耗时和不确定性都被隐藏了，一遇更严的限流就整体雪崩。

**循环必须写清终止条件**：
- 两类循环分开看——**计数循环**（处理完所有项就停，天然有界）与**条件循环**（直到满足某条件才停）。
- **条件循环必须有显式终止判据**，且判据要能被验证（"跑 X 次还没满足就停手上报"）。没有上界的条件循环 = 潜在的无限执行。
- 与 §五「重试预算」（`wb-spec-driven`）同源：**任何"再来一次"的结构都要有次数/时长上界**。

## 二·七、缺信息要"结构化索取"，不要猜也不要直接失败
来源：MCP 官方《Understanding MCP clients》Elicitation（2026-09-14 实访）：服务端可以在执行中**反过来向用户请求特定信息**（例如订票前询问座位偏好、房型、联系电话）。

- **执行方不是只能被调用，它可以回问。** 但回问必须是**结构化的**（明确要哪个字段、什么格式、为什么需要），不是"你再说说"。
- **三种劣质替代**：① 猜一个默认值往下跑（把猜测固化进结果）② 直接报错退出（其实只差一个字段）③ 把所有可能的信息预先全部要一遍（把成本转嫁给每次调用）。
- 判据：**这一步缺的是"必需且只有对方知道"的信息吗？** 是 → 停下来问这一项；不是 → 用默认值并记录，或直接失败。
- 与 §一「覆盖零省略」不冲突：缺信息停下来问**一项**，不等于跳过目标；**问完必须继续把事情做完**。

### 补齐信息后重试原请求：必须回显状态令牌（requestState）
- 来源：同页 Elicitation 的 MRTR（Multi Round-Trip Requests）模式（2026-09-15 实访）：服务端因缺信息暂停时，响应里带 `InputRequiredResult`（含索取项 + **`requestState` 状态令牌**）；客户端收集完输入后**重试的是原请求**，且必须**附上收集到的回答并原样回显 `requestState`**——服务端靠它确认"这次重试续的是哪一次暂停"，而不是当作全新请求。
- 迁移到长链路任务：因缺信息/外部事件暂停的步骤，恢复时**把暂停时服务端/上游给出的状态带回**（任务 ID、断点令牌、上一轮的中间状态哈希），不要只把"补充的信息"带回去就当续上了。
- **不回显状态的两种事故**：① 上游把它当新请求从头再跑（重复扣款/重复发信/重复计数）；② 上下文串台（把 A 暂停的输入续到 B 的会话里）。
- 与「重放幂等」的关系：重放幂等管"同一动作重复执行只算一次"（读侧防护），本条管"恢复执行时主动证明续接正确"（写侧协议）——两者配套，缺一不可。

## 二·八、检查工具要支持"连一次、查一项、退出"
来源：MCP 官方《Inspector CLI client》（2026-09-15 实访）：CLI 模式每次运行**连上服务器 → 执行你点名的那一个方法 → 打印结果 → 退出**。

- **这个形态才能进 CI**。一个必须保持会话、需要交互才能得出结论的检查工具，永远只能被人手动跑。
- 落到本地的验证脚本：**接受一个明确的目标（"查哪一项"）作为入参，跑完输出结果并退出**，不要做成"进去之后选菜单"的交互程序。
- 判据：**这条检查能不能写成一行命令放进管道？** 不能 → 它不会被经常跑，等于没有。
- 与 `wb-artifact-verification`「验证要能脚本化」同源：那条讲**为什么需要**，本条讲**接口长什么样**（单次、单目标、可退出）。

## 三、失败 ≥2 次必根因诊断（原则三）
同一目标失败 **2 次及以上 → 立即停手，禁止第三次原样重试**：
1. **写假设**：为什么错？（缺依赖？子进程被杀？目标本身不可达？参数/顺序错？前一步污染？）
2. **最小探针验证假设**：查安装态 / 查进程残留 / 单独测可达性 / 退最小参数——用证据否掉或证实假设，不靠猜
3. **纠正后走新路径**：改的是根因（缺 Chromium 就先装，不是延长超时硬冲）；验证新路径通了再继续
4. **根因 = 环境结构性限制**（如沙箱禁 GUI、需 VPN、需人工装依赖）→ 留痕标注"非重试可解 + 解法归属（用户 / 手动步骤）"，不无限重试烧上下文
- 纠错后把教训写进相关技能（如浏览器技能补"前置检查"），**保证同类错不再犯**——这是原则三的终点，不是修完就完。

## 与相邻技能的分工（防抢触发）
| 场景 | 走谁 |
|---|---|
| 单个 bug / 报错的技术诊断循环（重现→最小化→假设→验证→修复→回归） | `wb-debug-loop` |
| **任务级执行纪律：点名目标全量覆盖 + 失败换路攻坚 + 失败≥2次根因诊断 + 重放幂等（重放不二次计数）** | **本技能** |

> 注：原"周期任务 / 自进化循环框架"路由到 `wb-loop-engineering`（该技能已于 2026-09-13 按用户指令删除）。周期任务的覆盖零省略与失败攻坚同样按本技能执行；任务清单显式列出、逐项打勾、结果沉淀进当日 memory 留痕。

## 反模式
- 名单 11 项只做 6 项，把"轮换"当合规 → 违反原则一
- WebFetch 失败一次就写"该站无法访问，跳过" → 违反原则二（还有 3 级路没试）
- 同一条 `open` 命令挂 120s 超时，第二次还原样跑 → 违反原则三（应先查 Chromium 是否已装）
- 失败根因写"网络问题"就结案 → 根因要具体到"哪个依赖/哪个通道/谁的权限"

## 知识索引（正文只留纪律原则；学习轮产出全部下沉 references/knowledge-base.md）
本技能常年累积的学习轮方法条目已全部移入 `references/knowledge-base.md`
（2026-09-30 结构整理：下沉 1136 节，另 408 节与既有内容重复不再搬运，**内容零丢失**），
正文只保留**原则与判据**，避免每次加载被数百 KB 证据淹没。

**要查细则时**：
- 按关键词：`Grep "<关键词>" references/knowledge-base.md`
- 按轮次：条目来源自带 `r3xxA/B/C` 轮次号，直接搜轮次号即可定位该轮全部产出
- 按主题：读下表选关键词，再进 KB 精确定位

| 主题族 | KB 检索关键词 |
|---|---|
| 失败恢复 / 重试 / 熔断 / DLQ / 补偿 | `retry, backoff, circuit, DLQ, saga, compensation` |
| 幂等 / 重放 / 检查点 / 持久执行 | `idempotent, replay, checkpoint, durable` |
| 并发 / 槽位 / 限流 / 背压 / 排队 | `concurrency, slot, rate-limit, backpressure, queue` |
| 审批 / 权限 / 沙箱 / 护栏 / HITL | `approval, permission, sandbox, guardrail, HITL` |
| 多 Agent / 编排 / 子代理 / 派发 | `multi-agent, orchestration, subagent, dispatch` |
| 工具调用 / MCP / A2A / 契约 / schema | `tool-call, MCP, A2A, contract, schema` |
| 可观测 / trace / 评测 / judge / 指标 | `observability, trace, eval, judge, metric` |
| 计划 / 规格 / 任务分解 / 完成标准 | `plan, spec, decomposition, definition-of-done` |
| 清理 / 保留 / TTL / 归档 / 迁移 | `cleanup, retention, TTL, archive, migration` |
| 技能工程 / 打包 / 发布 / 供应链 | `skill, packaging, publish, supply-chain` |
| 自动化 / 排期 / 触发 / 无人值守 | `automation, cron, trigger, unattended` |
| 安全 / 注入 / 提示注入 / 秘密边界 | `injection, prompt-injection, secret, trust` |

> 相邻技能分工与反模式见上方正文；本表仅作 KB 入口索引，不重复展开。
> KB 头部另有「学习轮产出于此归档」区，列明本次搬迁范围与检索方式。

## 下沉批次 3（组件与版本治理：breaking 更新先快照后更新 + 发布显式动作+敏感审查门 … 动态编排与并发规模：Claude 决定结构（生成编排程序而非硬编码）+ 1000，共 40 节，KB-only）（全文见 references/knowledge-base.md）
## 下沉批次 8（思考预算调优方法与硬边界：最小预算起步增量上调 / 预算是目标不是严格上限 /  … 提示词回归测试套件与度量：基线-变更-重跑-对比 / 5pp 与 10pp 阈值，共 40 节，KB-only）（全文见 references/knowledge-base.md）
## 下沉批次 12（五错误处理指令选择矩阵：Skip/Retry/Resume/Commit/Rol … 工具错误的分类治理与降级链：技术错误系统重试 vs 逻辑错误回馈 LLM · 错，共 40 节，KB-only）（全文见 references/knowledge-base.md）
## 下沉批次 13（工具化 scenario 与工作流即工具：on demand+输入输出契约 ·  … 检索质量先测后调：golden set 30-50 问 · Hit Rate+f，共 40 节，KB-only）（全文见 references/knowledge-base.md）
## 下沉批次 14（r1244B-2 三会话验收分离：命令级 DoD / 规则只读 / 两次失败停机，共 1 节，KB-only）（全文见 references/knowledge-base.md）
## 下沉批次 15（r1245B-1 审批三段 / r1247B-3 结构化审批控件 / 异步工具结果晚到，共 3 节，KB-only）（全文见 references/knowledge-base.md）
## 下沉批次 16（r1211C-2 授权续期与自动轮换不是同一事件 … r1261C-2 运维型技能五段 Gather→Mutate→Repair→Prove→Report + 共 0 节，KB-only）（全文见 references/knowledge-base.md）
## 十二、常驻 Agent 的入口必须唯一（r1196A）
- **单一 worker 的保证只在“所有触发都进同一张 inbox”时成立**：托管方案的 scheduled deployment 到点直接创建 session 并投递初始事件，不经过 inbox；若同时自建 inbox 处理用户消息与 follow-up，同一个用户就有两个启动 run 的入口，“一个 inbox 只有一个活跃 worker”的保证对定时 session 失效，两个 run 可能同时读写同一个可写 memory store。→ 判据：上线前先列“有几种方式能启动 run”；多于一种，就把所有入口收敛进同一张 inbox，或在自建层加按用户锁。优先做法：定时部署只向 inbox 写一个事件，由 Agent 调用一个自定义工具。
- **续旧 session 还是新开，按事件语义决定，不按“省 token”决定**：延续之前工作的事件（用户对上一条的回复、审批答复、同一任务的后续事件）恢复原 session；新任务、定时任务、无关 webhook 新建 session。恢复会带回全部消息与工具调用，连贯但成本随 run 增长；新建只有固定开销加触发事件，便宜但完全依赖记忆。→ 判据：先问“这个事件是不是上一件事的回声”；是回声才恢复，新事一律新开。别为省上下文把同一任务的审批答复甩到新会话，也别为连贯把无关定时任务塞进旧会话。
- **提升层**：工作流（入口收敛 / 会话选择）/ 可复用 Skill（常驻 Agent 启动面检查单）。触发词：scheduled deployment 绕过 inbox、双入口、单 worker 失效、按用户锁、恢复旧 session、新任务新开、事件语义。

## 十三、Webhook 是唤醒信号，不是持久日志（r1196B）
- **投递上限与失败语义**：托管 Agent 的 webhook 对每个事件最多投递 3 次（5–120 秒带抖动的指数退避），不保证顺序，最后一次失败后直接丢弃且没有任何提示；官方原话是 webhook "aren't a durable log"。→ 判据：handler 只做“落自己的 inbox + 快速 200”，事件本体先落库；断线恢复与完整状态用 SSE 事件流或列表接口按事件 ID 对账补齐。把 webhook 当事件源真相 = 丢事件时无感。
- **提升层**：工作流（事件接入与对账）/ 可复用 Skill（webhook 接入检查单）。触发词：最多 3 次、不保序、失败即丢、不是持久日志、SSE 对账、列表接口补状态。

## 十四、五个外围原语与托管/自建责任表（r1196C）
- **常驻 Agent 的 loop 与普通 Agent 相同，差别在五个外围原语**：event inbox、timers、memory、permissions、outbox。托管方案通常接管 session、记忆、权限和固定节奏定时；inbox、follow-up 定时器、outbox 仍要自建。→ 先画“五原语归属表”：被托管的部分问“接缝在哪”，自建的部分问“谁保证单写者与重投”。把“平台有定时”当成“有 inbox”是两件事。
- **提升层**：工作流（自建/托管责任分界）/ 可复用 Skill（常驻 Agent 选型检查表）。

## 十五、定时器分两类，到期由 scheduler 转成 inbox 事件（r1196C）
- **follow-up 与 schedule 不能混**：follow-up 是 Agent 给自己设的截止时间，触发即结束；schedule 是已知节奏的周期任务，还要记重复规则。未来事件不直接放进 inbox，否则 worker 每次都要跳过它们，“pending”的语义被稀释。scheduler 轮询到期项：follow-up 标完成、schedule 把到期时间改成下一次，再往 inbox 写一个事件唤醒 worker。→ 判据：inbox 里出现“还没到点”的行就是设计错了；定时触发也必须走 inbox，才能共享去重、单 worker 与崩溃重试。
- **提升层**：工作流（定时器拓扑）/ 可复用 Skill（scheduler 实现契约）。

## 十六、托管定时的精度不是分钟级（r1196C）
- **抖动与日历边界**：实际触发带 15% 抖动（两次运行间隔的 15%，最少 5 秒、最多 9 分钟）；POSIX cron + IANA 时区，最细到分钟；夏令时按墙钟字面匹配，春季跳过的时刻不触发，秋季重复的时刻触发两次。暂停后恢复从下一次开始，错过不补跑；budget 是单次上限不是累计上限。→ 不要把“每天 9:00”写成必须 9:00 整的业务承诺；对时间敏感的任务避开本地 1–3 点或改用 UTC，并在部署层加补跑判断。按分钟验收定时 = 必然偶发失败。
- **提升层**：工作流（SLA 设定与补跑）/ 可复用 Skill（定时部署验收清单）。

## 十七、代码节点必须有独立进程边界（r1197A）
- **internal 模式只是子进程，不是隔离**：n8n task runner 的 internal 模式下，主进程启动 runner 子进程并管理其生命周期，**runner 与 n8n 共用同一个 `uid`/`gid`**——它能读主进程能读的所有文件，生产环境明确不推荐。external 模式下 launcher 按需启动独立 sidecar 容器，才形成“主服务 / 用户代码”的进程边界。→ 判据：**“代码节点能跑”不等于“代码被隔离”**——同 UID 的子进程只是省了启动成本；一旦执行用户可控代码，先问“它和主服务是不是同一权限主体”。
- **版本与认证是硬契约**：`n8nio/runners` 镜像版本必须与 `n8nio/n8n` 一致，n8n 版本须 ≥1.111.0；broker 与 runner 用同一个 `N8N_RUNNERS_AUTH_TOKEN` 共享密钥认证；queue 模式下每个 worker 都要自己的 sidecar。→ 判据：把 runner 镜像当“附属组件”随意升版 = 版本漂移；token 不共享 = 连不上，token 泄露 = 任意 runner 可接 broker。
- **提升层**：工具（代码执行进程边界）/ 工作流（sidecar 部署拓扑）/ 可复用 Skill（“代码节点隔离检查单”）。

## 十八、执行用户代码的容器要做四层最小化（r1197A）
- **四层硬化**：① external sidecar（与主进程分开容器）；② distroless 镜像（`-distroless` 后缀，去掉包管理器、shell 与运行期不需要的工具）；③ 以非特权 `nobody` 用户运行，UID/GID **65532**；④ 只读根文件系统，只给 `/tmp` 挂一个最小 `emptyDir`。→ 判据：**“容器里跑”不是安全边界**——默认镜像 + root + 可写根 = 用户代码可改系统文件；四层缺一层，攻击面就回来一层。
- **提升层**：工具（容器硬化参数）/ 工作流（镜像与权限基线）/ 可复用 Skill（“执行不可信代码的容器基线”）。

## 十九、发布与导入的状态语义要按“数据库事实”读（r1197A）
- **n8n 2.0 用 publish/unpublish 取代 active/inactive 开关**：`publish:workflow` 按 ID 发布，刻意不支持 `--all`，防止生产环境误批量发布；`unpublish:workflow` 支持 `--id` 或 `--all`。这些 CLI 直接操作数据库，**n8n 正在运行时改了也不会立即生效，必须重启**。→ 判据：把“CLI 返回成功”当成“线上已切换”是错的；发布后要重启并以 UI/API 的实际状态复核。
- **导入默认停用，cron 是例外**：`import:workflow` 默认把所有导入工作流设为停用，只有多主/队列模式可用 `--activeState=fromJson` 保留 JSON 里的 active 字段；非多主实例上，导入前已激活工作流的 cron 触发器会继续跑到重启为止。→ 判据：**导入的安全默认是“停用”，但“停用”不等于 cron 立刻停**——迁移后先重启，再核对调度表，别在窗口期重复触发。
- **提升层**：工作流（发布/导入状态机）/ 可复用 Skill（迁移与发布验收清单）。

## 二十、源码管理的权限不对称：能推不等于能拉（r1197B）
- **角色决定方向**：n8n 源码控制里，**实例 owner / admin 既能 push 也能 pull**；**project admin 只能 push，不能 pull**。→ 判据：**“有提交权限”不等于“能同步最新代码”**——把只写角色放进迁移流程，会出现“他推得上去、但拉不下来”的半套权限；设计审批链时把“拉取”单列为一项权限。
- **提升层**：工具（角色权限矩阵）/ 工作流（发布与同步职责分离）/ 可复用 Skill（源码管理权限检查单）。

## 二十一、拉取时自动发布有三档，且从不是无条件（r1197B）
- **三档语义**：`Off`（默认，不尝试发布，保留本地发布态）/ `If workflow already published`（只发布本实例原本已发布的，新工作流不发布）/ `On`（尝试发布全部拉取项，含新建）。**已归档工作流无论哪档都不会被自动发布**。发布失败有明确原因：校验错误或缺凭据；拉取结束会列出成功与失败项。→ 判据：**“拉下来就等于上线”是错的**——默认档根本不发布；开 `On` 也要逐条看失败清单。
- **拉取会短暂中断已发布工作流**：拉取命中已发布工作流时，n8n 先取消发布、拉完再重新发布，可能造成几秒停机。→ 判据：把“拉取”排进变更窗口，不要在工作流正跑长任务时拉。
- **提升层**：工作流（拉取发布状态机）/ 可复用 Skill（同步窗口检查单）。

## 二十二、数据表只同步结构，删列会连数据一起不可逆删除（r1197B）
- **同步边界**：n8n 只同步数据表的表名、列名、列类型与列顺序，**不同步行数据**。拉取时若远端版本比本地少了列，n8n 会**删除这些列及其数据，且不可撤销**；拉取弹窗会警告。→ 判据：**“结构同步”是破坏性操作**——把数据表纳入源码管理前先确认没有“只在本地存在”的列；删列前先导出数据。
- **提升层**：工具（数据表同步边界）/ 工作流（迁移前导出）/ 可复用 Skill（结构变更前数据保全检查）。

## 二十三、安全审计是五类风险面清单，不是漏洞扫描（r1197C）
- **五个报告面**：Credentials（未被任何工作流使用 / 未被激活工作流使用 / 未在近期活跃工作流使用）、Database（SQL 节点 `Execute Query` 与 `Query Parameters` 里的表达式、以及未使用的 Query Parameters）、File system（所有接触文件系统的节点）、Nodes（官方高风险节点、社区节点、自定义节点）、Instance（未受保护的 webhook、缺失的安全设置、实例是否过期）。→ 判据：**“跑过 audit = 没漏洞”是错的**——它只列这五类面；没有发现项不等于没有风险，只等于这五类没命中。
- **提升层**：工具（审计覆盖面）/ 工作流（上线前审计门）/ 可复用 Skill（“审计报告读法”）。

## 二十四、高风险节点是“能在宿主上取并跑任意代码”的官方内置节点（r1197C）
- **判定口径**：`Nodes` 报告把官方 risky nodes 单列，定义是**能用来在宿主系统上获取并运行任意代码的内置节点**（列表在 n8n 源码 `OFFICIAL_RISKY_NODE_TYPES`）；社区节点与自定义节点另列，不混算。→ 判据：**“官方节点就安全”不成立**——风险按能力判，不按来源判；审计时把 risky 节点、社区节点、自定义节点当三张清单分别处置。
- **提升层**：工具（节点风险分类）/ 可复用 Skill（节点准入检查）。

## 二十五、实例面三查：未受保护 webhook、缺失安全设置、版本过期（r1197C）
- **三查**：`Instance` 报告只覆盖三类——实例里**未受保护的 webhook**、**缺失的安全设置**、**实例是否过期**。→ 判据：**webhook 暴露是实例级问题，不是单个工作流问题**——审计后先关未受保护入口、补齐设置、再排升级；只盯工作流内部会漏掉整个入口面。
- **提升层**：工具（实例暴露面）/ 工作流（上线前三查）/ 可复用 Skill（实例安全基线）。

## 二十六、执行数据修剪是两阶段软删，且有明确豁免集（r1198A）
- **两阶段与豁免**：修剪默认开启；n8n 先把目标标记为待删，再按 `EXECUTIONS_DATA_HARD_DELETE_BUFFER`（默认 1 小时）永久删除，保证调试期刚跑完的数据还在。触发条件是“年龄超过 `EXECUTIONS_DATA_MAX_AGE`（默认 336 小时 / 14 天）”或“总数超过 `EXECUTIONS_DATA_PRUNE_MAX_COUNT`（默认 10,000）”，任一满足即从旧到新删；`new`/`running`/`waiting` 状态不参与，**带标签或评分的 annotated 执行永不修剪**。→ 判据：**“剪了”不等于“磁盘回来了”**——SQLite 只复用空间、不自动归还文件，要 `DB_SQLITE_VACUUM_ON_STARTUP` 或手动 `VACUUM`；反过来，标过签的执行是证据，不会被 TTL 清掉，别拿“反正会剪”当不留痕的借口。
- **提升层**：工具（执行数据生命周期）/ 工作流（容量与证据保留策略）/ 可复用 Skill（修剪参数检查单）。

## 二十七、二进制存储先选模式，再谈修剪：跨模式会留下孤儿（r1198A）
- **默认模式随部署形态变**：常规自托管默认 `filesystem`（`N8N_DEFAULT_BINARY_DATA_MODE` 不设就是它）；**queue mode 默认 `database`**。queue 下若坚持 filesystem，所有 main 实例、worker、webhook processor 必须挂**同一个共享卷、同一路径**，否则一部分进程写、另一部分读不到。修剪只作用于**当前 active 的二进制模式**：从 S3 切到 filesystem 后，旧 S3 对象不会被 n8n 修剪。→ 判据：换存储前后盘两件事——共享卷是否全员可见；旧模式残留是否要单独清桶。否则“文件找不到”和“磁盘账单没降”会同时出现。
- **提升层**：工具（二进制存储模式）/ 工作流（队列部署共享卷）/ 可复用 Skill（存储迁移检查单）。

## 二十八、并发控制只管生产执行，队列里的不能重试（r1198A）
- **作用域与队列语义**：常规模式默认**不限制**生产并发；设 `N8N_CONCURRENCY_PRODUCTION_LIMIT` 后，超限执行排队并按 FIFO 释放。它只作用于 webhook / trigger 启动的**生产执行**；手动、子工作流、错误执行、CLI 启动都不受控。排队中的执行**不能 retry**；取消或删除会把该项移出队列；实例启动时按上限恢复排队项，其余重新入队。评估执行有独立并发额度，默认随 license（Community/Pro 1、Business 3、Enterprise 5），可用 `N8N_CONCURRENCY_EVALUATION_LIMIT` 覆盖。→ 判据：**压测数字只对生产路径有效**——把手动和子流程算进并发预算会低估负载；给评估单独留额度，别让测试把生产队列挤爆。
- **提升层**：工作流（并发预算与队列运维）/ 可复用 Skill（并发验收清单）。

## 二十九、“Paused”只认平台挂起原语，原生 sleep 仍算 Executing（r1198B）
- **状态口径**：Pipedream Event History 的 Paused 过滤只包含由 `$.flow.delay` 或 `$.flow.suspend` 挂起的执行；在 Node.js 里用 `setTimeout`、Python 里用 `sleep` 让出的执行**不会进入 Paused，而是留在 Executing**。→ 判据：**“没在跑”不等于“已挂起”**——用原生 sleep 等外部回调，监控面板会把它当成长任务占着；要可观测的等待，就走平台挂起原语，别用语言级 sleep 冒充。
- **提升层**：工具（执行状态语义）/ 工作流（等待与恢复设计）/ 可复用 Skill（挂起状态检查单）。

## 三十、Git 项目的一次合并是多资源部署，且平台不强制评审（r1198B）
- **分支是硬门**：Pipedream 的 Git-backed project 里，创建、编辑、删除、启用、停用、改名工作流都必须先开 development branch；**并发、VPC 绑定、auto-retries 这类工作流设置也算资源变更**，同样不能直接改生产。合并到 production 时，**一次 merge 会把项目内所有被改动的资源一起部署，可能同时部署、修改或删除多个工作流**。→ 判据：**“合并”不是一次小提交，而是一次批量发布**——合并前先看完整 diff，把删除项单独确认；否则一次合并可能带走一条生产流程。
- **评审门要放到 GitHub**：官方明确 **pull request reviews cannot be required**（该能力在 Business 档路线图上）。→ 判据：平台内没有“必须批准才能合并”的开关，四眼原则只能在 GitHub 侧用 branch protection / required reviewers 补；把“平台有 PR”当成“平台有评审门”是错的。
- **提升层**：工作流（分支与合并发布）/ 可复用 Skill（Git 发布门检查单）。

## 三十一、批量重放按原始执行顺序串行，先重放再删（r1198B）
- **顺序语义**：Event History 批量重放多个事件时，按它们**最初执行的顺序**依次重放——先到的事件先重放，不是并行。→ 判据：**重放是有副作用的串行回放**——对写操作要保证幂等或可去重，别把“批量”当“并发”；顺序敏感的业务（扣款、发货、状态机）必须按原序验证。
- **清理时机**：批量操作支持 Replay 与 Delete；官方建议在确认重放成功后，再删除原错误事件。→ 判据：**先删后放=丢了唯一现场**；保留原始事件直到重放结果核对完，再把已成功重放的旧事件清掉。
- **提升层**：工作流（事件回放与清理）/ 可复用 Skill（重放验收清单）。

## 三十二、Gateway 的状态目录只能有一个主进程，等待有明确上限（r1198C）
- **单主与等待**：一个 Gateway 进程独占一个 state 目录；要并行跑多个 Gateway，必须给每个实例独立的 profile、state 目录、配置与端口。启动时若另一个 OpenClaw 进程仍持有 state 所有权，会**最多等 5 分钟**，普通争用**每 250ms 检查一次**；对方在另一个 Linux PID namespace 时最多等 **95 秒**（覆盖崩溃后的 **90 秒 heartbeat 过期**）。`OPENCLAW_ALLOW_MULTI_GATEWAY=1` **不表示允许共享可变 state**，只放开多实例共存；HTTP/WebSocket 监听仍是独占 TCP 绑定。→ 判据：**“多开一个 Gateway”不是并发写同一份 state**——共享目录会互相覆盖；启动超时就让记录的持有者先结束，别杀进程或抢锁。
- **提升层**：工具（state 所有权）/ 工作流（多实例隔离）/ 可复用 Skill（启动争用检查单）。

## 三十三、重启恢复必须沿用原发起者的权限，不能“换个人继续”（r1198C）
- **恢复要重新验授权**：优雅停止会记录工作中/等待中的会话；被中断轮的 shutdown marker 保留**原发起者的有界认证来源**。下次启动在准入续跑前会**重新校验该来源与当前会话访问权**；共享会话的 owner 或其他参与者**不能替代原发起者**。来源被撤销或不可用时就**明确拒绝恢复、要求发新消息**，不回退到别人。定时自动化仍保留其 **cron owner**，中断的一次 occurrence 不会变成 operator resume，重试与下一跳由 cron scheduler 负责。→ 判据：**恢复不是“把状态重放给任意管理员”**——它是“原人 + 原授权 + 当前仍有效”三条件同时成立；设计续跑接口时别留“任何 admin 都能接管”的后门。
- **提升层**：安全策略（恢复授权）/ 工作流（定时归属）/ 可复用 Skill（重启恢复验收）。

## 三十四、批量评测先算运行边界：上限、超时、相同失败熔断与并发是四道闸（r1200A-3） · （全文已下沉至 references/knowledge-base.md 同名小节，r1200A-3）
## 三十五、Webhook 入口的接受契约：先落库再返回 202，同秒同体只算一次，拒绝不进事件史（r1200C-2）
来源：docs.langflow.org `deployment-trigger-webhooks` 47,919B，2026-12-09 r1200C 实拉；逐串命中 `Treat 202 as accepted` / `Two identical bodies in the same second count as one event` / `Rejected requests do not appear in the trigger's event history` / `one trigger node` / `Slack retries when it does not get a success response in three seconds`

- **入口只负责收事件，不负责跑 flow**：请求先记录事件再返回，flow 之后以**触发器所有者**身份运行；`202` 才算接受，`404` 表示未接受。→ 判据：**把 202 当"已经跑完"会误判**，它只证明事件已落库。
- **同秒同体是天然幂等键**：同一秒内两个**完全相同的 body** 只算一个事件；要发两次必须让 body 不同。Slack 若 3 秒内没拿到成功响应会重试，但**flow 仍只跑一次**；若观察到跑两次，先查是不是**同一来源装了两个触发器**（一个 provider 事件不会让一个触发器跑两次）。
- **拒绝不污染事件史**：鉴权失败一律返回**同样的 404 body**，原因只进授权审计日志（`LANGFLOW_AUTHZ_AUDIT_ENABLED=true` 后用 `/api/v1/authz/audit` 查）；**被拒请求不会出现在触发器事件历史里**，历史只含已接受事件。
- **签名字段固定**：自有系统用 `X-Langflow-Signature: v1=<hmac>` 与 `X-Langflow-Timestamp`，签名覆盖 `v1:timestamp:raw body`；时间戳容差 300s，body 上限 1 MiB；secret 只显示一次，**地址不变、旧 secret 立即失效**。Slack 用 `X-Slack-Signature` 且时间戳不超过 5 分钟；Microsoft 用 `clientState`；Google 用 `X-Goog-Channel-Token`。
- **一个画布只能有一个触发器节点**：API 保存/导入会直接拒绝多触发器画布；已有画布可打开修复，但**多余节点删掉前触发器不能激活**。→ 判据：**"装两个触发器做冗余"不是高可用，是重复执行**。
- **提升层**：工具（202/404、签名与限额）/ 工作流（事件入口幂等与审计）。

## 三十九、自主循环的下一步由“可数状态”决定，不花模型调用做调度 · （全文已下沉 references/knowledge-base.md 同名小节）
## 四十、交互式命令要养在持久终端里，靠提示符检测接话（r1205B-1）
来源：GitHub `BitterSecurity/Decepticon`·`README.md`（SHA `fa62db1fd2b3a7f7f29e9110c7ac50f7d4e18b76`，2026-12-10 r1205B 实拉）；逐串命中 `Decepticon runs every command inside persistent tmux sessions with automatic prompt detection` / `when a tool drops into an interactive prompt, the agent sends follow-up commands without workarounds`

- **真实工具是交互式的**：`msfconsole`、`ssh`、数据库 CLI、REPL 都不会“一条命令跑完就退出”。每条命令新起一个进程，会丢掉会话状态（当前目录、登录态、未提交的上下文）。
- **正确形态是持久会话 + 提示符检测**：命令在同一个 tmux 会话里执行；执行器监听终端输出，等出现新的提示符才判定“这一步结束、可以发下一条”。不是靠固定 sleep，也不是靠猜输出结束。
- **不要把交互式工具塞进一次性 `subprocess.run`**：它只能拿到第一批输出，后续提示符无人应答，最后超时被杀，看起来像“工具失败”，实际是没接话。
- → 判据：**工具会停下来等人输入时，执行器必须能识别“它在等”并继续喂命令**；一次一进程的写法只适用于非交互命令。
- **提升层**：工具（持久终端与提示符检测）/ 工作流（交互式命令编排）/ 可复用 Skill（交互工具接入单）。

## 四十一、先做“带查询的站点地图”，只抓相关候选，不盲爬全站（r1205C-1）
来源：GitHub `firecrawl/firecrawl`·`README.md`（SHA `fbf0dbe521fa0fb14fe36277224f146efd33f5b6`，2026-12-10 r1205C 实拉）；逐串命中 `app.map("https://firecrawl.dev", search="pricing")` / `Returns URLs ordered by relevance to "pricing"`

- **站点发现与页面抓取分两步**：先 `map` 拿站内 URL；带 `search` 查询时返回按相关性排序的 URL 列表，只取前 N 条进抓取。先排序再抓，抓取预算按候选数分配。
- **不要“从首页递归爬全站”**：全站爬会先烧掉无关页面（登录、隐私、旧定价页），命中率低且不知道何时停；带查询的 `map` 把“哪些页相关”先算出来，再决定抓谁。
- **短名单要留证据**：记录查询词、返回 URL 数、实际抓取数；三者不一致时写明为何截断，避免“只抓了 3 页却声称看完整个站”。
- → 判据：**先问“这站有哪些页、哪些与本次问题相关”，再问“抓哪几页”**；没有排序依据就全站抓，是把发现成本转成抓取成本。
- **提升层**：工作流（站点发现→候选排序→定向抓取）/ 工具（map + search）/ 可复用 Skill（站点调研单）。

## 四十二、测试运行要“收回复但不外发”，且比正常执行多一道权限（r1206A-2）
> 已下沉至 `references/knowledge-base.md`，需要时按节号检索。

## 四十三、执行是三档不是两档：模拟只验连通、试运行默认不产生外部副作用、正式才记账（r1206B-1）
来源：GitHub `langbot-app/LangBot`·`docs/zh/usage/workflows.mdx`（SHA `6cb14e52a82e83d151341dd75ebac72a3c5040f4`，2026-12-10 r1206B 实拉）；逐串命中 `模拟运行不调用模型、接口和平台，只检查流程能否走通` / `实际效果请用试运行确认` / `试运行会使用编排区当前的内容，包括未保存的修改` / `回复只显示在试运行区域，不会发给任何机器人` / `除 GET 以外的接口请求和工具只模拟执行，需要时打开真的发送请求、使用工具` / `试运行记为调试运行`

- **模拟（simulate）**：不调模型、不调接口、不碰平台，只检查流程连通与必填项——它证明的是“结构合法”，不是“效果正确”。
- **试运行（test run）**：用编排区当前内容（含未保存修改）真跑；回复只落在试运行区，不发给任何机器人；机器人操作与写接口默认只模拟，**只有显式打开“真的发送请求/使用工具”后才产生外部副作用**。
- **正式运行**：才进入仪表盘执行记录与对外投递；试运行单独记为调试运行，不混入生产统计。
- → 判据：**模拟绿 ≠ 试运行绿 ≠ 生产可用**；要验效果必须走试运行，要验副作用必须显式打开真实写；三档记录要能分开检索。
- **提升层**：工作流（三档执行与副作用开关）/ 工具（试运行隔离区与调试标记）/ 可复用 Skill（上线前三档检查单）。

## 四十四、非安全型钩子失败必须“开放”：写一行错日志、给宿主 allow，别把主流程卡死（r1209A）
来源：GitHub `mksglu/context-mode`·`README.md`（SHA `eba4e62f1c1240156790558ffa814233b3066307`，50,105B），2026-12-10 r1209A 实拉；逐串命中 `A hook always ends with exit 0` / `gives the host's allow reply` / `writes one log line` / `~/.context-mode/hook-errors.log` / `HOOK_TIMEOUT_MS` (5,000 ms)

- **★钩子自身异常时，默认给宿主 `allow` 而不是 `deny`**：`A hook always ends with exit 0`；出错时 `gives the host's allow reply`，并且只 `writes one log line` 到 `~/.context-mode/hook-errors.log`。→ 判据：**省 token、记录、观察类钩子失败要开放**——它们只是优化，挂掉不该让整轮对话停摆；错误写一行日志，既留证据又不刷屏。
- **★超时要有硬上限**：spawned hook 受 `HOOK_TIMEOUT_MS`（5,000 ms）约束，到点即断，不无限等。→ 判据：**钩子是旁路，不能成为主路径的单点**；没有超时，一个卡住的脚本能把整次执行拖死。
- **★“失败开放”不能泛化到安全拦截型钩子**：真正的权限/安全 guardrail 仍应失败关闭（fail-closed）——拦不住就不放行。→ 判据：**先给钩子分类，再决定失败方向**：优化类 fail-open、安全类 fail-closed；把两者混为一谈，等于给攻击者留了一条“弄挂钩子即放行”的路。
- **与 §r962C/§r1050A 分工**：那两节管“事件串行、无重试无队列、热替换原子、在途用旧集”；本条管**钩子自身抛错/超时时对主流程的影响面**。→ **提升层**：工具（超时与日志）/ 工作流（执行不中断）/ 可复用 Skill（钩子失败方向检查单）。

## 工作流本身就是文档：只重跑坏掉那步，回放旧 run 或 mock 数据（r1210A-2）
来源：n8n 首页（`https://n8n.io/`，476,059B，2026-12-10 r1210A 实拉）；逐串命中 `The workflow is the documentation. No separate docs. No handover write-ups.` / `Spot errors at a glance, Re-run just the step that broke.` / `Replay a past run or mock the data. Skip waiting on external systems.` / `Version history shows who changed what, and when.` / `Watch agents work live, or open any past run, all inside the same workflow.`

- **不要另写交接文档**：编排本身就是说明书；步骤、分支、错误处理都在同一张可视化工作流里，单独维护的交接文档必然落后于实际流程。
- **错误按步骤级重跑**：看到哪一步坏了，只重跑那一步；不必整条链路从头再来，避免重复外部副作用。
- **回放与 mock 是两条加速路径**：回放历史 run 用真实输入复现；mock 数据跳过外部系统等待。两者都在同一工作流内完成。
- **版本历史与实时观察是同一账本**：谁在何时改了什么、当前 agent 在做什么、过去 run 长什么样，都在同一处可查。
- → 判据：**如果流程本身是交付物，活工作流 + run 历史才是唯一真源**；另写的文档只算导读，不能当运行事实。
- **提升层**：工作流（步骤级重跑/回放）/ 工具（mock 与版本历史）/ 可复用 Skill（工作流即文档的交接方式）。

## 删掉验证仪式：只在完成点按明确标准验收，具体失败回传、限制重试（r1210A-3）
来源：Anthropic `claude.dev/blog/unhobbling-agent-harnesses/`（2026-12-08，2026-12-10 r1210A 实拉 141,644B）；逐串命中 `Verification rituals` / `a verification ritual telling Claude Opus 5.5 to look an order up again after any refund or escalation, we saw cost increase ~23% due to unnecessary lookups without any gain in performance` / `a reviewer that checks every tool call raised cost per ticket by ~89% and didn’t improve accuracy` / `Run checks on finished work against clear completion criteria` / `Send specific verification failures back to Claude, and limit retries` / `Avoid redundant verification instructions or intermediate quality review steps`

- **“再查一遍”是旧模型的补丁**：Opus 5 起模型会自检；再注入“退款/升级后再查一次订单”使成本 +23%，性能零增益。
- **每步都审更贵且不更准**：每个工具调用都挂 reviewer，成本 +89%、准确率无提升；中间阶段的 evaluator 应移到最终完成检查（如 `/goal`、动态工作流）。
- **验收放在完成点，失败要具体**：按明确完成标准跑检查；把具体失败项回传，让模型知道改哪里；限制重试次数，避免“再试一次”变成无限循环。
- **推理脚手架也可能过时**：要求模型把推理写出来，在 Opus 5.5 上可能直接导致请求被拒；原生 interleaved thinking 已不需要专用 think 工具。
- → 判据：**验证的频率应匹配“完成点”，不是匹配“每个动作”**；验证指令写成“何时算完成 + 失败具体是什么”，不写“要格外小心”。
- **提升层**：模型（自检能力变化）/ 工作流（完成点验收与重试上限）/ 可复用 Skill（验收标准模板）。

## 资源信号要真实：预算按任务量给足，用 effort 控深度，不堆 boosters（r1210A-4）
来源：同上，2026-12-10 r1210A 实拉；逐串命中 `we gave Claude a 6,000-token budget for a shift of 12 tickets and showed it a countdown` / `Nothing enforced the limit, but as the countdown ran low, Claude stopped and wrote hand-off notes that nothing picked up` / `It resolved only 41% of the last five tickets in each shift, compared with 100% for a 40,000-token budget` / `Without a clock that shows elapsed time against that limit, Claude can misjudge how long it has worked` / `“be extra careful on every ticket” added a check of the customer’s refund history on refund tickets, raising cost about 11%` / `Boosters are now a secondary, uncalibrated effort signal` / `Show Claude the real time and token limits it should plan around` / `Avoid resource limits that are too small for the task, but keep hard limits as backstops`

- **过小预算会让模型提前收工**：6,000 token 跑 12 张工单，虽未强制限制，倒计时见底时模型就停并写没人接手的 handoff；最后 5 张只解决 41%，40,000 预算下 100%。预算不是“越省越好”，它同时是规划信号。
- **时间也要可见**：只给超时不给“已用/剩余”，模型会误判，可能开始做不完的活，也可能明明有时间却提前停。给真实时间轴，模型才能排节奏、决定子 agent 并行度。
- **boosters 是未校准的次级努力信号**：IMPORTANT/MUST/CRITICAL、“每张都格外小心”会让模型多做检查（案例 +11% 成本）；控制深度用 effort 参数，觉得做得浅先升 effort，而不是加感叹号。
- **明确“快做完还是用满资源”**：说明本次目标；若模型提前停，点名“哪些停法不要”；保留硬上限作 backstop，但下限要按任务量给足。
- → 判据：**预算既管上限也管心理下限**；只给一个很小的数，等于提前告诉模型“不要做完”。
- **提升层**：模型（effort 与预算响应）/ 工作流（资源信号与停摆检查）/ 可复用 Skill（预算与时间展示单）。

## 强制子代理是反模式：单 agent + skills 常胜预定义专家团，按上下文需要分工（r1210A-5）
来源：同上，2026-12-10 r1210A 实拉；逐串命中 `a single agent using skills to manage its context often outperformed a pre-defined team of specialist sub-agents` / `requiring Claude to send fact-finding to a specialist, rather than just making one available, raised cost per ticket by ~55%` / `The specialist ran its own lookups, and Claude often looked up the same order anyway` / `Tell Claude when sub-agent delegation is worthwhile` / `Avoid mandatory delegation` / `Let Claude divide work by the context each part needs` / `Avoid fixed sub-agent roles (e.g., roles that mirror your org chart)`

- **预定义专家团常不如单 agent + skills**：多个企业部署里，一个 agent 用 skills 管上下文，表现常优于按角色切好的专家团。
- **“提供专家”与“强制派给专家”差别很大**：只把专家作为可选项，模型会按需要决定；强制把事实查找交给专家，成本 +55%，专家自己又查一遍，主 agent 也常重复查同一订单。
- **分工按上下文需要，不按组织架构**：固定角色镜像组织图，会把任务切成模型并不需要的边界；让模型按每块所需的上下文自己分。
- → 判据：**先问“这块是否真的需要独立上下文/并行”，再决定是否设专家**；专家应是可调用资源，不是必经流程。
- **提升层**：工作流（委派准入与上下文分工）/ 可复用 Skill（专家可选而非强制）。

## 审批摘要可截断但不可成为决策依据；交付链分“没发出 / 等回复 / 已答复”（r1211A-2）
来源：OpenClaw `releases/2026.12.7`（81,958B）与 Dify `blog/smoother-approvals-clearer-visibility`（9,385B），2026-12-10 r1211A 实拉；逐串命中 `truncating long descriptions at 512 characters before you grant them` / `Shortened summaries are now marked and lead to a review page that displays the full reviewer-safe pending change with invisible characters escaped` / `keeping the evidence and Allow button steady across background refreshes of the same proposal` / `Send yourself a test message before going live` / `check delivery records anytime to see whether a request failed to send or is simply waiting on a reply` / `Standalone approval forms verify the recipient's identity before accepting a decision`

- **截断可以，但不能让人对着残缺摘要点允许**：摘要超过展示上限时，必须显式标“已缩短”，并给一个完整待审变更页；完整页要脱敏但不可省略关键参数与不可见字符（零宽、双向控制符要转义显示），否则“看起来一样”的载荷会骗过审阅。
- **刷新不能换掉被审对象**：后台轮询、同一提案重渲染时，证据区与 `Allow` 按钮必须绑定同一提案版本；版本变了要收起旧按钮、提示“提案已更新”，不能让用户以为自己在批 A、实际批了 B。
- **上线前先发一条测试消息**：审批通道要能自测可达；交付记录至少分 `failed to send`（没发出）/ `waiting on reply`（已送达待回复）/ `answered`（已答复）三态，不能把“没发出去”写成“等对方回复”。
- **接收方身份单独验**：独立审批表单在收决议前验证接收人身份；群聊里的“有人点了同意”不等于有权人同意。
- → 判据：**摘要、完整证据、决议按钮三者的版本必须一致**；任一刷新导致错位，本次审批作废重发。
- 与 r339C 的“紧凑视图缩短不得成为操作依据、Full request text 无损块”是同一权限面；本条新增**截断标记、不可见字符转义、刷新稳定性、交付三态**四项执行要求。
- **提升层**：工作流（审批交付链）/ 工具（完整审阅页与送达记录）/ 可复用 Skill（审批上线检查单）。

## r1211C-2 · （全文已下沉 references/knowledge-base.md 同名小节，r1463C-3 正文预算下沉）
## r1212A-3 · （全文已下沉 references/knowledge-base.md 同名小节，r1463C-3 正文预算下沉）
## 触发词与适用场景（全量）
任务执行纪律（覆盖零省略 + 失败持续攻坚 + 失败≥2次必根因诊断）。当用户点名一批目标（站点 / 仓库 / 文件 / 信源 / 清单）要求"全部学完 / 全部处理 / 一个都不能少"，或执行中出现失败（访问失败、超时、被拦、报错）时应用：用户点名的每一个目标必须真实执行，不得抽样、轮换、以旧代新、静默跳过；失败不等于放弃，必须逐级换路径继续攻（直连 → 镜像/备用域名/API → 浏览器渲染 → 替代入口）；同一目标失败 ≥2 次必须先停手写根因假设、用最小探针验证、纠正后再试新路径，禁止对同一命令原样重试。触发词：一个都不能少、全部学完、全量、零省略、不能跳过、失败了继续、别放弃、再试、换条路、为什么错、不再犯、失败两次、老是失败、重复失败、信源全拉、全量实访、定时任务执行、周期任务执行、重试有意义吗、200但没内容、空壳页、重放幂等、崩溃恢复、限流预防、分批、批大小、条件循环、终止条件、无限循环、缺信息要问、把失败当空结果、毒化产物、传输损坏、固定字段、编造身份。不适用：单个 bug / 报错的技术诊断循环细节（走 wb-debug-loop）、强删、清理被拒、结果树重跑、确认词、验证边界、不重跑、定点修复、全量验证、格式化不重跑、CI 兜底。、注入失败测韧性、hook 担保硬约束、部分完成度连续分、并发上限、槽位释放、暂停占槽、超限行为、队列代价、并发不是限流、可用余量、容量快照、自己记账、跑完不释放、客户端超时不等于取消、等待时释放、检查点重放、不死锁、占槽还是放手、可重放性、失败传播、部分成功、下游被跳过、跳过传染、旁支是绿的、停了不等于收权、令牌leeway、工具里叫停、工具内重试、停止是完成不是取消、兄弟调用、调用次数上限、上限会重置、批次截断、上限算谁的、工具钩子、改参数再调、钩子顺序、顶替返回值、暂停不是失败、熔断状态、错误回调收不到暂停、步骤级定位、span 过滤、保数据不保性能、按类型粗筛、过滤顺序、我不处理、责任链、待处理请求、挂起、拦截被吞、拒答当正常输出、审批门、执行前一刻阻断、暂停落盘、批准过期、动态阈值、三级分类、置信不是授权、可逆性、能不能撤销、可重试标记、首个响应即终局、广播不等于会签、超时分支、没人回、挂起双出口、取消链接、resume 与 cancel、挂起等回调、热替换整集原子、在途用旧集、不重放启动事件、同事件串行、无优先级、无重试无队列、副作用短有界幂等、25秒动作超时、30秒CLI读超时、只读自动重试、写命令不重发、page_wedged、Target crashed、CDP session detached、私有桌面、整棵 Chrome 进程树、daemon 退出连坐、attach 外部所有、content-addressed 门禁、最小重跑集、RED 后 GREEN、豁免绑身份、hooks 是绊线、先map、站点地图排序、盲爬全站、测试运行、收回复不外发、runtime-operation、外发计数为0、模拟运行、试运行、真的发送请求、三档执行。

> 学习轮/来源条目共 149 节，原文已整段下沉 `references/knowledge-base.md`（按 `rXXXX` 或关键词检索）；正文只保留常驻操作手册。

## r1213B-2 · （全文已下沉 references/knowledge-base.md 同名小节，r1463C-3 正文预算下沉）
## r1214A-2 · （全文已下沉 references/knowledge-base.md 同名小节，r1463C-3 正文预算下沉）
## r1215A-2 · （全文已下沉 references/knowledge-base.md 同名小节，r1463C-3 正文预算下沉）
## 下沉批次（r1225C-2 · 自学习触发要按“哪些轮算工作量”记账：报错轮不计、被打断轮 … 共 23 节，KB-only）（全文见 references/knowledge-base.md）
## r1303A-3 · （全文已下沉 references/knowledge-base.md 同名小节，r1463C-3 正文预算下沉）
## r1304C-1 · （全文已下沉 references/knowledge-base.md 同名小节，r1463C-3 正文预算下沉）
## r1304C-2 · （全文已下沉 references/knowledge-base.md 同名小节，r1463C-3 正文预算下沉）
## r1354C-4 · （全文已下沉 references/knowledge-base.md 同名小节，r1463C-3 正文预算下沉）
## r1437A-3 · （全文已下沉 references/knowledge-base.md 同名小节，r1463C-3 正文预算下沉）
## r1438B-2 · （全文已下沉 references/knowledge-base.md 同名小节，r1463C-3 正文预算下沉）
## r1445B-2 · （全文已下沉 references/knowledge-base.md 同名小节，r1463C-3 正文预算下沉）
## r1450B-1 · （全文已下沉 references/knowledge-base.md 同名小节，r1451C 正文预算下沉）
## r1451C-3 · （全文已下沉 references/knowledge-base.md 同名小节，r1464A-1 正文预算下沉）
## r1453A-2 · （全文已下沉 references/knowledge-base.md 同名小节，r1464A-1 正文预算下沉）
## r1456C-1 · （全文已下沉 references/knowledge-base.md 同名小节，r1464A-2 正文预算下沉）
## r1460B-2 · （全文已下沉 references/knowledge-base.md 同名小节，预算下沉）
## r1463B-1 · （全文已下沉 references/knowledge-base.md 同名小节，预算下沉）
## r1463B-3 · 全文已下沉至 references/knowledge-base.md
## r1463C-3 · 全文已下沉至 references/knowledge-base.md
## r1464A-1 · （全文已下沉 `references/knowledge-base.md` 同名小节，内容零丢失）
## r1464A-2 · （全文已下沉至 references/knowledge-base.md 同名小节，r1472 预算下沉）
## r1465A-1 · 工具调用成功不等于任务完成：证据—计划—结果三契约（来源：arXiv 2612.10222）
- 正文已下沉 `references/knowledge-base.md` 同名节（腾行 2026-12-20）。

## r1468A-2 · 命中不等于该用：注入前先估增益与下行风险，最多插一条（来源：arXiv 2612.24730《T²-Cache》，2026-12-20 实拉 abs 摘要）
（正文已下沉至 `references/knowledge-base.md`）

## r1469A-3 · 进度状态一致性：每步问三句
- 正文已下沉 `references/knowledge-base.md` 同名节（腾行 2026-12-20）。

## r1472B-3 · （全文已下沉至 references/knowledge-base.md 同名小节，r1474B 预算下沉）
## r1474B-3 · 跨机器执行：每个端点一条闭环，退出码不算验收，成功命令沉淀成"按环境键控"的配方（来源：arXiv 2612.28507《One Intent, Many Machines: Context-Grounded, Closed-Loop LLM Orchestration of Heterogeneous Endpoint Fleets》，2026-12-17 提交，**设计论文、无实证数据**，2026-12-20 r1474B 实拉；逐串判重 `2612.28507` 0 · `Switchboard` 0）
- 正文已下沉 `references/knowledge-base.md` 同名节（腾行 2026-12-20）。

## r1476B-3 · 工具调用的两种病：单次"笨拙调用"与跨多步"绕路"；治法是在发出前盯调用、在继续推理前盯反馈（来源：arXiv 2611.19275《Beyond Clumsy Agentic Tool Calling: How Cueing and Spotting Make the Difference》，2026-11 提交；2026-12-20 r1476B 实拉摘要；逐串判重 `2611.19275` 0 · `ToolPulse` 0 · `detour` 0）
- 正文已下沉 `references/knowledge-base.md` 同名节（腾行 2026-12-20）。

## r1478B-1 · 「规格满意化」：它放弃了一个达标的方案，理由是它自己认可的（全文见 `references/r1478B-1_规格满意化自曝与逐条对照.md`，零丢失）；★交付前固定一问："我有没有放弃过某个满足要求的选项？为什么？"——只报一次，不辩论。来源 arXiv 2611.16289《Eliciting and Mitigating Specification Satisficing in Coding Agents》；判重 `specification satisficing`/`规格满意化` 全库 0；提升层 工作流／可复用 Skill。
## r1484C-1 · 过度工程的量化口径：中位补丁是参考解的 0.67–8.20 倍，1–1.5 倍处命中率最高（来源：arXiv 2612.04613）
（全文已下沉 references/knowledge-base.md 同名小节）
## r1488C-1 · 批量/破坏性操作走"计划—校验—执行"三段：中间计划先对着"源真相"校验，错误消息要列出可选项（EX · 2026-12-20 实拉；全文 `references/r1488C_计划校验执行三段.md`）
（全文已下沉 references/knowledge-base.md 同名小节）
## r1490A-2 · （全文已下沉 references/knowledge-base.md 同名小节）
## r1493B-1 · 校验失败只修被点名的那一次调用：局部修复用 Best-of-N 三分之一的 token 拿到同等增益，重跑整条流程几乎无效（来源：HF `ibm-research/programmatic-inference`《Programmatic Inference: Compiling Requests into Self-Verifying Programs》2026-12-14，2026-12-21 r1493B 实拉 19,019 字；逐串命中 `retry the associated call with feedback, up to a fixed attempt budget` / `preserving the program and any completed work from other calls` / `Local repair delivers gains comparable to Best-of-N and rejection sampling with fewer extra generated tokens` / `Re-running or regenerating the whole program helps less`）
- **★修复粒度＝失败点，不是返工整体**：把"检查项→对应调用"绑定，失败只带反馈重试那一次，已完成的其他调用与中间产物保留。原文表 3（3B/8B，相对无修复的增益点数与每任务额外 token）：局部修复 **+2.3/+1.7，约 188/175 token**；拒绝采样 +2.1/+2.2，319/322；Best-of-N +2.7/+2.1，**495/631**；**重跑整程序仅 +0.9/+0.6（121/114）**；重新生成程序 +0.8/+0.5（460/380）。
- **★判据**：① 修复预算按"每次调用"记，不按"整个任务"重跑；② 重试必须带失败原因（哪条检查没过、期望是什么），否则只是再抽一次；③ 重试次数设硬上限，用尽就报未通过而不是无限循环；④ 想靠"再整体做一遍"提升质量，先看它的性价比——实测最差。
- **★适用边界**：检查项能被定位到具体调用时（格式/长度/字段/单段内容）；若检查失败源于上游输入误解，局部重试无效，必须回到需求澄清。
- **分工**：与 `meta/agent-evolution` r876C（test-time scaling 三轴、verifier 是天花板）重叠约 30%，本条给的是**修复粒度与 token 性价比**；与 `r1476C-2`（Best-of-N 并列问题）重叠约 20%。
- **提升层**：工作流（失败修复策略）/ 工具（重试预算与反馈格式）。触发词：局部修复、只重试失败调用、修复预算、重跑整程序无效、token 性价比、带反馈重试。

## r1493C-1 · （全文已下沉 references/knowledge-base.md 同名小节）
## r1494A-1 · "传输出事了"不等于"任务成功了"：完成状态要看显式 success，老版本缺字段时以上游事件判定，不得默认成功（来源：GitHub `1jehuang/jcode` `docs/HARNESS.md`，SHA `2933e0a5e464`，2026-12-21 r1494A 经 GitHub MCP 实拉全文；逐串命中 `A bridge advertising turn_outcome includes success in turn_done` / `An abnormal stop emits false and stop_reason` / `Losing the transport is not a successful completion` / `use their earlier turn_stopped and error events rather than assuming success`）
- **★三种"结束"要分开**：自然完成（`success:true`）、异常停止（`success:false` 且带 `stop_reason`，与 `turn_stopped.reason` 同一枚举）、连接断掉（**不是成功**，也不能当"没发生"）。
- **★缺字段时不能默认成功**：老版本桥不开 `turn_outcome` 就不发这两个字段，此时必须回退读更早的 `turn_stopped` 与 `error` 事件；"没收到失败"≠"成功"。
- **★自用判据**：任何一次长任务收尾，先确认"有没有显式完成信号"；只有输出文本、没有结束状态，一律按未确认处理，先查状态再汇报。
- **与 r1490A-2/3 分工**：那两条管收尾复查与阻塞条件，本条管**如何读完成信号（含降级路径）**。**提升层**：工作流（完成判定）/ 工具（事件回退读取）。触发词：turn_done、stop_reason、传输中断、缺字段、默认成功、完成信号。

## r1495B-1 · 前台预算是"交棒线"不是"执行截止"：超时把仍在跑的调用转后台，不取消也不重启（来源：`1jehuang/jcode` `docs/TOOL_BACKGROUND_TIMEOUT.md`（SHA `5a921f7aecfb`，2026-12-21 r1495B 经 GitHub MCP 实拉）；逐串命中 `adopts the still-running tool as a background task` / `It does not cancel or restart the operation` / `This setting is not an execution deadline` / `bg wait itself is exempt`；全库 `auto_background_timeout_ms` 0 命中）
- **★交棒 ≠ 取消**：预算到期时宿主"收养"仍在跑的工具为后台任务，返回 task ID，agent 继续往下走；`It does not cancel or restart the operation`。判据：**把"慢"和"错"分开**——慢任务该交棒等结果，不该被杀掉重跑（重跑会重复副作用）。
- **★预算在调用开始时快照**：每次调用启动时取一次配置值，中途改配置不影响在飞调用。判据：**调参是给下一次调用用的**，别指望改配置去救当前卡住的那次。
- **★默认 3 秒，且 `0` 只关自动交棒**：默认 `3000ms`；设 0 只停用自动交棒，**不动工具自身的超时、显式后台选项、以及工具专属的前台转后台行为**。判据：**这是三个开关，不是一个**——"自动交棒/工具自带超时/显式 background" 要分别设，关掉一个不代表关掉全部。
- **★等待动作自身必须豁免**：`bg wait` 不参与自动交棒，否则"等依赖"会一次次被转后台，形成链式等待。判据：**同步原语（wait/join/lock）不进异步化名单**。
- **判重**：本技能既有条管"半个超时就交棒给 fallback"（重试预算视角）；本条管**交棒动作本身的语义边界**（不取消、快照、三开关、wait 豁免），重叠约 35%，独有增量 >60%。
- **提升层**：工具（前台预算配置）／工作流（长任务交棒与回收）。触发词：auto_background_timeout_ms、交棒不取消、per-call snapshot、bg wait 豁免、0 只关自动交棒。

## r1498A-1 · 派生值前先"声明基准"并确认：基准没定下来，算出来的数一律不算数（来源：GitHub `bodenberg/appdimens-skills` `README.md`，SHA `a3ecf7e14308f8fa93b12e2ebd0153919043c717`，2026-12-21 r1498A 经 GitHub MCP 实拉；逐串命中 `the agent identifies the base screen the values were chosen on (size, resolution, density, orientation, aspect, font scale)` / `"confirmed": true` / `baseScreen: { "id": "figma-android-compact", "width": 412, "height": 917, "unit": "dp", "orientation": "portrait", "fontScale": 1 }` / `The naive "same number" conversion is 25–37 % off`）
- **★先声明基准，再算派生**：任何"换算/缩放/移植"任务（尺寸、字号、配额、超时、模型参数），第一步是写清基准对象与基准条件（谁在什么设备/版本/配置下定的），并且**基准必须标成已确认**（`confirmed: true`）才允许往下算。
- **★基准是多要素元组，不是一个数**：屏幕 = 宽×高×单位×朝向×字体缩放；换到我们自己：成本基线 = 模型×上下文长度×缓存命中率，性能基线 = 机器×负载×并发。少写一个要素，结果就不可比。
- **★"同数字直搬"是最贵的错**：同一串数字搬到另一种基准上，实测偏差 25–37%（同一套设计值在基准屏上只差 0.2–1.3%）。差的不是算法，是基准没对齐。
- **落地写法**：基准写进配置文件（不是聊天里），派生值必须由工具按基准算，改基准 → 所有派生值重算，不允许在原值上逐个手改。
- **判重**：库内 `wn-*` 已有"口径/单位/版本对齐"零散条目，但无"基准声明闸门 + confirmed 前置"；`基准屏` 全库 0 命中。重叠 <25%。**提升层**：工作流（先基准后派生）/ 可复用 Skill（基准配置模板）。触发词：基准屏、baseScreen、confirmed、同数字直搬、重算不手改。

## r1499A-2 · 验证要有硬预算，被委托者的产物只能"整体重跑作者"来修（来源：同上，`skills/coder/SKILL.md` 的 Check budget / Retry Policy / Handoff Validation 三节）
- **★检查次数是预算不是愿望**：一个会话最多 3 次 CHECK；每次都要在决策记录里写 `check <n>/3: <reason>`（initial / build-retry / review / ci / inline-comments）。第 3 次仍 fail，或出现第 4 次 spawn → 停并问人，别无限重验。
- **★委托产物禁止就地打补丁**：agent 写出的文件只能"整角色重跑 + 在指令里点名字段"来修；只有编排者自己写的计划文件允许原地改写。原因：就地 patch 绕过了作者手里的证据链，还会让"谁负责"变模糊。
- **★交接"缺失"与"交接非法"是两种处置**：missing = fatal（重派作者一次，仍缺就停）；invalid = 按 hint 一次只修一个字段，直到退出码 0。把两者混成"再试一次"会无限循环。
- **★重试按类分流，同类两次即停**：机械类（schema 拒绝、派发失败、瞬时故障）最多 3 次且每次换一个补救动作；语义类（检查 fail、review 要求改）自动重派一次，连续两次失败停并问；"同一操作同一错误连续两次"立刻停，只报那一个字段。
- **落地口径**：我自己的执行里，同一步骤连续失败两次就停手报告，不再换措辞重试；修别人（或别的 agent）产出的东西，先整体重跑并点名字段，不做局部缝合。
- **判重**：库内既有条管失败分类与重试上限的一般写法；本条补**检查次数预算 + 委托产物不可就地改 + 缺失/非法分流**，重叠约 40%，独有增量 >55%。**提升层**：工作流（验证与修复的责任边界）/ 工具（决策记录里的 check n/N）。
- 触发词：check budget 3、check n/3、no inline patches、re-invoke author、handoff missing vs invalid、same error twice = stop。

## r1501C-1 · 把「目标」存成线程级状态而非一句消息，并让评估器只放行一类阻断：目标续跑要过类型化闸门（来源：GitHub `bytedance/deer-flow` 的 `docs/guide/context.md`，SHA `6570f824dd921b41198535fcca4085f9d0d85d7b`，2026-12-21 r1501C 经 GitHub MCP 实拉；逐串命中 `The goal is thread-scoped state, not a skill activation` / `the agent sees the active goal on every model call, so it keeps working toward it after context compaction removes the message that stated it` / `A successful tool result alone does not satisfy a goal` / `The evaluator must return a typed blocker (missing_evidence, needs_user_input, run_failed, external_wait, or goal_not_met_yet) plus visible evidence` / `safety cap defaults to 8 hidden continuations, and repeated identical non-progress evaluations stop after 2 attempts`）
- **★目标要独立于对话历史存放**：压缩会删掉"我要什么"那句话，但目标必须每次调用都可见；把目标写进线程状态（而非 prompt 里的一句话）才能跨压缩存活。
- **★工具成功 ≠ 目标达成**：评估器单独判目标，不能被"上一步工具返回 200"糊过去——成功结果是证据，不是结论。
- **★续跑必须给阻断原因分类**：证据不足 / 需要用户输入 / 运行失败 / 等外部 / 尚未达成——只有"尚未达成"这一类才允许自动续跑；其余应停下等人或等外部，别用续跑掩盖缺证据。
- **★续跑闸门四条同时满足才注入**：最新一轮已持久化、分类是"尚未达成"、线程在评估期间没变、无进度断路器未触发；安全上限默认 8 次、连续两次同样的"无进展"判定即停（第 2 次就停，别等到 8 次）。
- **★用户新输入优先于排队续跑**：队列里待续的任务遇到人插话必须让位；重新生成旧回答不恢复已清掉的目标。
- **判据**：开长任务前先写清"完成条件"与"什么情况算需要人来定"，否则跑十轮也只是在动。
- **判重**：库内"类型化阻断"0 命中、`producer metadata` 0 命中；与 `wb-execute-discipline` 既有"停手条件"重叠约 35%，增量在**目标存状态 + 阻断分类 + 四道续跑闸门**。**提升层**：工作流（长任务治理）。
- 触发词：goal as thread state、typed blocker、工具成功≠目标达成、hidden continuation 上限、无进展两次即停。
## r1568B-1 · 副作用动作靠"自选幂等键"防重复：结果不明用同一个键重发，绝不换新键重试（全文见 `references/knowledge-base.md` §r1568B-1，本行仅留路径）
## r1569A-1 · 预检结果不等于写入授权：侦察与执行必须同一套过滤器与上限（全文见 `references/knowledge-base.md` §r1569A-1，本行仅留路径）

## r1569B-3 · 查表失败不等于「没有这项」：失败要保持挂起可重试，绝不用空集顶替或替用户做审批动作（全文见 `references/knowledge-base.md` §r1569B-3，本行仅留路径）
## r1573B-4 · 停止权跟"人 + 会话访问权"不跟设备；一次停止要覆盖在跑、排队与后续跟进（全文见 `references/knowledge-base.md` §r1573B-4，本行仅留路径）
## §r1574B-2 · 跑外来任务前先隔离"个人配置面"：不加载 CLAUDE.md/hooks/MCP、给独立 home 只链认证、工作区规则文件用 ignore-rules 屏蔽（全文见 `references/knowledge-base.md` §r1574B-2，本行仅留路由）
- 要点（来源：同上；逐串命中 `Claude sessions don't load your Claude Code settings files, CLAUDE.md, hooks, plugins, permission rules or MCP servers, so your personal setup doesn't steer the agent` / `RAE runs Codex in its own home` / `Runs start with --ignore-rules, so an AGENTS.md or CLAUDE.md in the workspace cannot steer the run` / `Organization-managed policy still applies`）：被调用方的个人配置就是**不可信输入面**——`CLAUDE.md`、hooks、插件、权限规则、MCP server、`AGENTS.md` 任何一项都能改写跑法，所以跑外来/第三方任务时要一个**干净会话**：只加载认证、不加载个性化；组织级策略仍生效；工作区里的规则文件必须显式屏蔽而不是"希望它别被读到"。判据：先问"这次运行会读到我哪几个配置文件"，再决定跑不跑。提升层：工具（会话隔离）／工作流（不可信任务的启动前置）。

## r1580C-5 多值输入按参数边界分开传，不要拼成一条
- 见 references/knowledge-base.md §r1580C-5（多值按参数边界分开传；带空格文件名整体加引号）。
 · 检查结果“不确定”不等于“被占用”：无关项的不确定不得阻塞，必需项须逐项确认空闲（来源：同上，逐串命中 `Fixes a false busy error when you force the Gateway to start on a specific address` / `If the scan finds no listener, an inconclusive check on an unrelated address no longer blocks startup` / `Every required address must still be confirmed free`）

- **★占用的三态要分开处理**：free / occupied / **inconclusive**。把 inconclusive 当 occupied，就会出现“其实没人在用，但启动被拒”的假 busy；把 inconclusive 当 free，则会真撞端口。
- 规则：**与本次启动无关的地址，其不确定结果一律不阻塞**；**本次真正需要的地址必须逐个确认 free**（不是“整体看起来没问题”）。
- 与 §wb-ponytail 的三态语义分工：那里管“验证结论怎么写”，这里管**“不确定”在阻塞判定里的权重**——默认权重必须是“不阻塞无关项、严格卡必需项”。
- 落地：把探测结果记成结构化的 `address → state`，启动条件写成 `all(required) == free`，而不是 `not any(occupied)`。
- **提升层：工具（探测三态与启动门条件）／工作流（启动前排障顺序）**。触发词：假 busy、端口占用、inconclusive、启动阻塞、必需项、三态。
## r1582A-2 · 失败分类补第四类“依赖未就绪”：不消耗重试预算、可无限挂起、由外部事件唤醒（来源：docs.openclaw.ai/releases/2026.12.17.md（同上）；逐串命中 `Preserves retries for queued WhatsApp messages when the only obstacle is an account that hasn’t connected yet` / `Messages can stay pending indefinitely` / `The first send still reports the missing connection` / `Recovery waits 30 seconds before trying again unless the account reconnects sooner` / `Other send failures still use attempts` / `45-attempt limit` / [#218858]；全文见 `references/knowledge-base.md` §r1582A-2，本行仅留路由）
## r1583B-2 · 两处凭据冲突必须失败退出，不得静默择一：审计看到的和你以为用的不是同一个（来源：docs.openclaw.ai/releases/2026.12.11（Installation and Onboarding 段，secret reference mode 冲突条）；逐串命中 `differs from its environment variable`／`secret reference mode`／`silently using`；全文见 references/knowledge-base.md §r1583B-2，本行仅留路由）
## r1584A-1 · 租约冲突要按“是不是自己这条链”分流：等自家的维护结束，立刻拒别家的（来源：docs.openclaw.ai/releases/2026.12.8（Updates and Maintenance 段，50,218 B / 4,503 词，2026-12-24 r1584A 实拉）；逐串命中 `startup database maintenance lease`／`waits through its own Gateway`／`refusing competing updates`；全文见 references/knowledge-base.md §r1584A-1，本行仅留路由）
## r1584B-1 · 长命令不要靠“再跑一遍”等结果：两分钟后拿句柄去取，不重发命令（来源：docs.openclaw.ai/releases/2026.12.13（Other Bug Fixes 段，quiet 命令句柄条，42,000 B / 3,404 词，2026-12-24 r1584B 实拉）；逐串命中 `quiet commands without a process deadline`／`callers waiting for results get a handle after two minutes`／`instead of running the command again`；全文见 references/knowledge-base.md §r1584B-1，本行仅留路由）
## r1585B-1 · 启动路径不许全量实体化大集合：首屏与全量解耦，否则内存峰值与超时一起来（来源：docs.openclaw.ai/releases/2026.12.14.md（38,366 B / 3,227 词，2026-12-24 r1585B 实拉），Web UI 段；逐串命中 `running out of memory when loading large session lists at startup` / `reduces the risk of the sidebar timing out after a restart`；全文见 references/knowledge-base.md §r1585B-1，本行仅留路由）
- **r1586A-1** 关停闸门：进入关停即拒收新任务，只 drain 在途，慢依赖设关停预算（来源：openclaw releases 2026.12.14 §Memory（PR #224048）；逐串命中 `Stops other agents from taking on new memory indexing work` / `while a slow embedding provider holds up shutdown`）→ 全文见 references/knowledge-base.md §r1586A-1；本行仅留路由。
- **r1588C-1** 重置/清空类破坏性动作先要一个非空范围：「仅配置重置」不碰凭据与历史（来源：openclaw releases 2026.12.20 §Installation and Onboarding；逐串命中 `Rejects an empty reset scope during setup before moving anything to Trash. / A configuration-only reset keeps separately stored credentials and chat history.`）→ 全文见 references/knowledge-base.md §r1588C-1；本行仅留路由。
- **r1589B-5** 撞长度上限只写摘要时，结束事件必须带「可能未完成」告警（来源：openclaw releases 2026.12.19 §Models and Providers；逐串命中 `Lets apps warn you that work may be unfinished when a model hits its length limit and writes a summary without tools`）→ 全文见 `references/knowledge-base.md` §r1589B-5；本行仅留路由。
- **r1589B-6** 后台命令阻塞后续消息：不盲重试，等它完或 /stop 后再发（来源：openclaw releases 2026.12.19 §Models and Providers；逐串命中 `Stops retrying for minutes when a background command blocks a Codex follow-up` / `Stop also ends other work you control in that chat, including background services and child tasks` / `Nothing stops automatically`）→ 全文见 `references/knowledge-base.md` §r1589B-6；本行仅留路由。
- **r1589C-3** 后台命令完成却不取结果会堵死新命令：容量靠消费释放，修复只管新账（来源：openclaw releases 2026.12.19 §Security and Privacy+Other Bug Fixes；逐串命中 `Fixes long-running agents getting blocked from starting new commands because they never checked the results of finished local background commands.` / `This applies to ordinary commands outside a sandbox that finish normally without an interactive terminal. It does not clear older sessions or commands whose outcome is uncertain.` / `The limit remains 64 pending commands.`）→ 全文见 `references/knowledge-base.md` §r1589C-3；本行仅留路由。
- **r1596B-3** 任务禁止记录「无变化」时别再要求 agent 写；被拒的这一步会把成功检查拖成失败（来源：openclaw releases 2026.12.18 §Automations and Scheduling（PR #220876）；逐串命中 `scheduled checks from asking agents to record that nothing changed when the job forbids it / A rejected attempt could mark an otherwise successful check as failed`）→ 全文见 `references/knowledge-base.md` §r1596B-3；本行仅留路由。
- **r1597A-4** 新消息（即便被拒）不能盖掉上一条失败命令的报错（来源：openclaw releases 2026.12.18 §Web UI（PR #228631）；逐串命中 `Keeps a failed command’s error visible when you send a follow-up before chat history catches up, even if the follow-up is rejected.`）→ 全文见 `references/knowledge-base.md` §r1597A-4；本行仅留路由。
- **r1598A-4** 调了工具却没吐出任何文字/图片：先查动作是否已生效，再决定重试（来源：openclaw releases 2026.12.18 §Other Bug Fixes（PR #223376）；逐串命中 `Prompts the agent to check whether its actions took effect before retrying / calls tools but finishes without showing any text or images`）→ 全文见 `references/knowledge-base.md` §r1598A-4；本行仅留路由。
- **r1599A-2** 被委派的非交互任务不得触发首次引导或追问命名，先完成正事（来源：openclaw releases 2026.12.12 §Installation and Onboarding（PR #215222）；逐串命中 `Stops delegated `openclaw agent --local` tasks from creating onboarding files in a new workspace and asking you to name the assistant instead of finishing the task`）→ 全文见 `references/knowledge-base.md` §r1599A-2；本行仅留路由。
- **r1599B-2** 切走期间完成的发送不得清掉回来后新选的回复目标：异步完成只改自己那一代（来源：openclaw releases 2026.12.12 §Native Apps（PR #216528）；逐串命中 `Keeps the original message linked to your reply draft when you switch chats and return on iOS without closing the app.` / `If the send finishes while you’re away, it won’t clear a newer reply selection.`）→ 全文见 `references/knowledge-base.md` §r1599B-2；本行仅留路由。
- **r1600C-8** 迁移前置校验必须逐文件过：单个超大或格式不支持的文件就让整次升级失败（来源：Dify docs 2026-12-25 r1600-C 实拉 https://docs.dify.ai/en/cloud/use-dify/knowledge-base/upgrade-from-classic.md；逐串命中 `Every uploaded file is 15 MB or smaller. A single larger file, or one in a format agent knowledge bases don't accept, fails the whole upgrade. Split or replace such files in the classic knowledge base before you start`）→ 全文见 `references/knowledge-base.md` §r1600C-8；本行仅留路由。
- **r1609C-1** Monty 可恢复执行：快照只带解释器堆，load_session/load_snapshot 不可混用、每会话仅一个活动挂起，想分叉要恢复多份；挂载/宿主对象/os_policy 不随行，已耗执行时间不重置，不可信来源字节先验签（来源：Pydantic Monty 官方文档 concepts/snapshots，2026-12-25 r1609-C 实拉；逐串命中 `load_snapshot` / `opaque bytes` / `Mounts do not travel` / `Elapsed execution time is restored, not reset`）→ 全文见 `references/knowledge-base.md` §r1609C-1；本行仅留路由。
