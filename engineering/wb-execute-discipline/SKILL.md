---
name: wb-execute-discipline
description: >-
  任务执行纪律（覆盖零省略 + 失败持续攻坚 + 失败≥2次必根因诊断）。当用户点名一批目标（站点 / 仓库 / 文件 / 信源 / 清单）要求"全部学完 / 全部处理 / 一个都不能少"，或执行中出现失败（访问失败、
  超时、被拦、报错）时应用：用户点名的每一个目标必须真实执行，不得抽样、轮换、以旧代新、静默跳过；失败不等于放弃，必须逐级换路径继续攻（直连 → 镜像/备用域名/API → 浏览器渲染 → 替代入口）；
  同一目标失败 ≥2 次必须先停手写根因假设、用最小探针验证、纠正后再试新路径，禁止对同一命令原样重试。触发词：一个都不能少、全部学完、全量、零省略、不能跳过、失败了继续、别放弃、再试、换条路、
  为什么错、不再犯、失败两次、老是失败、重复失败、信源全拉、全量实访、定时任务执行、周期任务执行、重试有意义吗、200但没内容、空壳页、重放幂等、崩溃恢复、限流预防、分批、批大小、条件循环、终止条件、
  无限循环、缺信息要问、把失败当空结果、毒化产物、传输损坏、固定字段、编造身份。不适用：单个 bug / 报错的技术诊断循环细节（走 wb-debug-loop）、强删、清理被拒、结果树重跑、确认词、
  验证边界、不重跑、定点修复、全量验证、格式化不重跑、CI 兜底。、注入失败测韧性、hook 担保硬约束、部分完成度连续分、并发上限、槽位释放、暂停占槽、超限行为、队列代价、并发不是限流、可用余量、
  容量快照、自己记账、跑完不释放、客户端超时不等于取消、等待时释放、检查点重放、不死锁、占槽还是放手、可重放性、失败传播、部分成功、下游被跳过、跳过传染、旁支是绿的、停了不等于收权、令牌leeway、
  工具里叫停、工具内重试、停止是完成不是取消、兄弟调用、调用次数上限、上限会重置、批次截断、上限算谁的、工具钩子、改参数再调、钩子顺序、顶替返回值、暂停不是失败、熔断状态、错误回调收不到暂停、步骤级定位、
  span 过滤、保数据不保性能、按类型粗筛、过滤顺序、我不处理、责任链、待处理请求、挂起、拦截被吞、拒答当正常输出、审批门、执行前一刻阻断、暂停落盘、批准过期、动态阈值、三级分类、置信不是授权、
  可逆性、能不能撤销、可重试标记、首个响应即终局、广播不等于会签、超时分支、没人回、挂起双出口、取消链接。全量触发词与适用场景见正文末节「触发词与适用场景（全量）」
version: 1.529.0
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

## 三十四、批量评测先算运行边界：上限、超时、相同失败熔断与并发是四道闸（r1200A-3）
来源：LangFlow docs `evaluations` 配置表（2026-12-09 r1200A 实拉，逐串命中 `LANGFLOW_EVALS_MAX_ITEMS` / `ROW_TIMEOUT_S` / `ABORT_AFTER_IDENTICAL_FAILURES` / `ROW_CONCURRENCY` / `CSV_MAX_ROWS` / `Deleting a dataset keeps` / `Project export does not include datasets`）

- **四道运行闸**：单次最多 **1,000 行**（超出直接拒绝）；单行（flow+评分）超时 **300s** 记 timeout；**连续 3 次完全相同**的行失败提前中止（设 0 才关闭）；行并发 **2**、进程级并发 **4**；CSV 单次最多 **5,000 行 / 20MB**。
- **删除与留存语义**：删 dataset **保留**已写入每条结果的 input/expected 副本；删 flow **保留**评测结果但 Re-run 失效；删 evaluation 才连 runs/results 一起删；**项目导出不含 datasets/evals**，但 flow 迁到别的项目仍保留其 evaluations。
- → 判据：**"相同失败"计数是熔断器不是重试器**——连续同错说明系统性坏，不要用 0 关掉；批量前按 1,000 行 / 300s / 并发 2 估算墙钟与费用。
- **提升层**：工具（运行限额）/ 工作流（批处理预算与留存策略）。

## 三十五、Webhook 入口的接受契约：先落库再返回 202，同秒同体只算一次，拒绝不进事件史（r1200C-2）
来源：docs.langflow.org `deployment-trigger-webhooks` 47,919B，2026-12-09 r1200C 实拉；逐串命中 `Treat 202 as accepted` / `Two identical bodies in the same second count as one event` / `Rejected requests do not appear in the trigger's event history` / `one trigger node` / `Slack retries when it does not get a success response in three seconds`

- **入口只负责收事件，不负责跑 flow**：请求先记录事件再返回，flow 之后以**触发器所有者**身份运行；`202` 才算接受，`404` 表示未接受。→ 判据：**把 202 当"已经跑完"会误判**，它只证明事件已落库。
- **同秒同体是天然幂等键**：同一秒内两个**完全相同的 body** 只算一个事件；要发两次必须让 body 不同。Slack 若 3 秒内没拿到成功响应会重试，但**flow 仍只跑一次**；若观察到跑两次，先查是不是**同一来源装了两个触发器**（一个 provider 事件不会让一个触发器跑两次）。
- **拒绝不污染事件史**：鉴权失败一律返回**同样的 404 body**，原因只进授权审计日志（`LANGFLOW_AUTHZ_AUDIT_ENABLED=true` 后用 `/api/v1/authz/audit` 查）；**被拒请求不会出现在触发器事件历史里**，历史只含已接受事件。
- **签名字段固定**：自有系统用 `X-Langflow-Signature: v1=<hmac>` 与 `X-Langflow-Timestamp`，签名覆盖 `v1:timestamp:raw body`；时间戳容差 300s，body 上限 1 MiB；secret 只显示一次，**地址不变、旧 secret 立即失效**。Slack 用 `X-Slack-Signature` 且时间戳不超过 5 分钟；Microsoft 用 `clientState`；Google 用 `X-Goog-Channel-Token`。
- **一个画布只能有一个触发器节点**：API 保存/导入会直接拒绝多触发器画布；已有画布可打开修复，但**多余节点删掉前触发器不能激活**。→ 判据：**"装两个触发器做冗余"不是高可用，是重复执行**。
- **提升层**：工具（202/404、签名与限额）/ 工作流（事件入口幂等与审计）。

## 三十六、对外发送前过“无模型确定性闸”，别让生成模型自审（r1201A-2）
来源：GitHub `ethanplusai/sellbird` README 17,720B，2026-12-09 r1201A 实拉；逐串命中 `a pre-send check with no model involved` / `rejects unfilled merge tags, banned phrases, overlong emails, extra links and undeliverable addresses` / `still holds back any email that links to a domain that isn't yours or quotes Sellbird's own instructions`

- **闸门内容**：所有外发邮件先过**不调用模型**的 pre-send check，至少拒绝：未替换的 merge tag、禁用短语、超长、多余链接、不可投递地址；自动发送仍会扣下两类：**链接到不属于你的域名**、**引用了系统自身指令原文**。另有全局 `sending pause` 一次停掉全部外发。
- → 判据：**不要让生成模型给自己放行**——模型能写内容，但不能做最终安全判定；外发前用确定性规则检查结构、域名白名单与指令泄露，规则失败就扣下等人。
- **提升层**：工作流（外发闸门）/ 工具（确定性校验）/ 可复用 Skill（外发内容验收单）。

## 三十七、托管 worktree 三契约：源码选择、加速克隆与状态围栏退役（r1202A）
- **A-1 源码选择是仓库自有的稀疏配置，不是运行时 profile**：`--source-profile` 只选源码，运行时状态仍走 `--profile`；定义放 `.openclaw/worktree-profiles/<name>`，一行一个被跟踪目录，禁注释/glob/绝对路径/`..`，名字小写字母数字连字符且≤64；多个 profile 按排序取并集；定义从不可变提交读，不从工作区未提交文件读；已复用/恢复的 worktree 不能缩容，只能新建。（来源：OpenClaw `concepts/managed-worktrees` 617,589B，2026-12-09 r1202A 实拉；逐串命中 `source-profile` / `worktree-profiles` / `do not use comments, globs, absolute paths or parent traversal` / `sorted union` / `immutable checkout commit` / `cannot reshrink reused or restored worktrees`）
- **A-2 克隆加速按文件系统选原生快照，不可用就整体回退 Git，绝不“半加速”**：Linux 用 Btrfs 原生快照或 XFS 逐文件 reflink，macOS 用 APFS 目录 clone，Windows 用 ReFS block clone；模板必须与新 checkout 在同一可写文件系统；NTFS/ext4/HFS+ 等不支持的文件系统走普通 Git；`worktreeAcceleration:false` 显式关闭；加速路径内不得悄悄用普通复制冒充 clone。（来源同上；逐串命中 `worktreeAcceleration` / `native Btrfs snapshots` / `per-file reflinks on XFS` / `APFS directory clone` / `ReFS block clones` / `never silently substitute ordinary file copies`）
- **A-3 退役 detached HEAD 用“实测状态围栏”，任一漂移即拒**：`--exact-state` JSON 必须带 ownerKind/ownerId/createdAt/lastActiveAt/head/branchHead/indexSha256 的真实观测值；有活 run lease、外部 Git lock、owner/生命周期变化、或 HEAD/分支/index/捕获文件变化，一律保留 checkout；不得与 `--force`/`--if-lossless` 并用；它只授权退役“故意 detached”的托管 checkout，不授权删别的会话在跑的工作。（来源同上；逐串命中 `--exact-state` / `indexSha256` / `live run lease, foreign Git lock` / `changed HEAD, branch, index, or captured files preserves the checkout` / `cannot be combined with --force`）
- **判据**：源码选择写成“仓库内可审计清单”，克隆加速写成“要么原生要么 Git”，破坏性退役写成“先核对观测状态再动手”。三者都是**工具/工作流**层，不靠操作者记忆。

## 三十八、验证报告只答四问：成了什么 / 败了什么 / 卡在哪 / 下一批该补什么（r1202C-1）
来源：OpenClaw QA 报告 `concepts/qa-e2e-automation/qa-reporting`（200 / 41122 字，2026-12-09 r1202C 实拉）。原文要求报告回答 `What worked / What failed / What stayed blocked / What follow-up scenarios are worth adding`。

- **四问缺一不可**：只写“通过/失败”会丢掉“阻塞”和“下一批补什么”，而这两项才决定下一轮做什么。
- **阻塞单独记**：`blocked` ≠ `failed`。失败是跑了但结果不对；阻塞是根本没跑到（缺凭证、缺环境、被门禁挡）。把阻塞混进失败会让人去修错的东西。
- **证据落盘**：每轮产出 `qa-evidence.json`（逐场景）、`qa-suite-summary.json`（汇总）、`qa-suite-report.md`（人读）三件；报告从总线时间线导出，不靠回忆。
- **判据**：报告拿不出“卡在哪”，下一轮一定重复撞同一堵墙。
- **提升层**：工作流（验证报告）/ 可复用 Skill（批末报告模板）。

## 三十九、自主循环的下一步由“可数状态”决定，不花模型调用做调度（r1205A-3）
来源：GitHub `ethanplusai/sellbird`·`docs/how-it-works.md`（SHA `402fb60841bd6503457377c044e51956a0bd490d`，2026-12-10 r1205A 实拉）；逐串命中 `It decides deterministically, not by asking a model what to do — that would burn a call on something derivable from four counts` / `handle replies  >  send campaigns  >  write campaigns  >  prospect  >  idle (analyze)` / `Profiling and outbox draining ride along on every cycle regardless, because they cost nothing and have to happen on schedule`

- **每轮“做什么”从计数推导，不让模型投票**：回复待处理数、待发活动数、待写活动数、可拓客数四个计数一排，按固定优先级取第一个非零动作（回回复 > 发活动 > 写活动 > 拓客 > 空闲分析）。优先级写死，模型只负责执行被选中的那一步。
- **零成本且有期限的步骤“搭车”每轮跑**：资料补全与发件箱排空不参与优先级竞争，固定随每轮执行——它们不花模型调用，但漏一轮就会积压。
- **调度与执行分离**：调度器只读状态、选动作、记日志；执行器才调模型。把“下一步做什么”也交给模型，会让一个可数问题变成一次不可复现的生成。
- → 判据：**能由计数决定的事不要开模型；每轮固定搭车的步骤要单列，不塞进优先级队列**。
- **提升层**：工作流（自主循环调度）/ 工具（状态计数）/ 可复用 Skill（优先级表）。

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
来源：GitHub `langbot-app/LangBot`·`ARCHITECTURE.md`（SHA `b96677a56f5f0a9006c94ede17129b4125e47a62`，2026-12-10 r1206A 实拉）；逐串命中 `Manual HTTP/MCP test runs require runtime-operation permission and collect replies without sending through a bot`

- **测试运行不是 dry-run**：dry-run 可以只校验配置、不跑流程；test run 要真的走完整条处理链、拿到真实回复，只是**不经过 bot/频道/Webhook 发出**。两者别混用，否则“测过”可能根本没执行。
- **收件箱与发件箱分开**：测试结果写进可读的收集区（返回值 / 测试收件箱），生产发送通道保持零调用；验收要同时看到“回复已捕获”和“外发计数为 0”。
- **测试权限要高于普通运行**：手动 HTTP/MCP 测试需要 runtime-operation 权限，不是只读就能发起；因为它会真实执行工具与副作用，必须由有权操作运行时的人触发。
- **测试记录要标来源**：`source=test` 或等价标记，便于监控区分测试流量与生产流量；测试产生的回复不计入生产会话统计。
- → 判据：**“跑过但没发”才是测试运行**；只证明命令退出 0、没有捕获回复，不算测过；只捕获回复、外发计数不为 0，则是生产事故。
- **提升层**：工作流（测试执行与生产发送分离）/ 工具（runtime-operation 权限与收集区）/ 可复用 Skill（测试运行检查单）。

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

## r1211C-2 · 手动重置必须连带撤销公开分享；自动轮换不是同一事件（来源：OpenClaw `releases/2026.12.5`，2026-12-10 r1211C 实拉；逐串命中 `a shared chat could remain public after you manually reset it and clear its context, exposing the new conversation` / `Automatic daily and idle rollovers keep sharing active` / `You can choose to share again after a manual reset`）

- **公开分享是独立授权，不会因清空上下文自动失效**：手动 reset + clear context 后，原公开链接仍指向同一会话，新对话会直接暴露。→ reset 的语义必须包含撤销公开分享，或明确要求用户重新分享。
- **自动轮换与手动重置要分开**：每日/空闲自动 rollover 不是用户主动的“关掉”，可保留分享；手动 reset 才是撤权事件。不能用一个布尔“是否分享”同时覆盖两种路径。
- **判据**：**“我清空了内容”不等于“我撤回了访问”**——内容生命周期与访问授权是两本账；重置后必须检查公开链接、分享 token、看板副本等派生入口。
- **提升层**：工作流（重置检查单）/ 工具（分享状态与 reset 绑定）。

## r1212A-3 · 能力晋升阶梯：一次性 CLI 留在沙箱 → 反复出现升 Skill → 需跨 Agent 可靠才升共享 API/MCP/插件/Workflow Tool（全文见 references/knowledge-base.md §r1212A-3；触发词：permanent setup、CLI tools in the sandbox、same CLI setup again and again、shared Dify capability、capability ladder、能力晋升）

## 触发词与适用场景（全量）

任务执行纪律（覆盖零省略 + 失败持续攻坚 + 失败≥2次必根因诊断）。当用户点名一批目标（站点 / 仓库 / 文件 / 信源 / 清单）要求"全部学完 / 全部处理 / 一个都不能少"，或执行中出现失败（访问失败、超时、被拦、报错）时应用：用户点名的每一个目标必须真实执行，不得抽样、轮换、以旧代新、静默跳过；失败不等于放弃，必须逐级换路径继续攻（直连 → 镜像/备用域名/API → 浏览器渲染 → 替代入口）；同一目标失败 ≥2 次必须先停手写根因假设、用最小探针验证、纠正后再试新路径，禁止对同一命令原样重试。触发词：一个都不能少、全部学完、全量、零省略、不能跳过、失败了继续、别放弃、再试、换条路、为什么错、不再犯、失败两次、老是失败、重复失败、信源全拉、全量实访、定时任务执行、周期任务执行、重试有意义吗、200但没内容、空壳页、重放幂等、崩溃恢复、限流预防、分批、批大小、条件循环、终止条件、无限循环、缺信息要问、把失败当空结果、毒化产物、传输损坏、固定字段、编造身份。不适用：单个 bug / 报错的技术诊断循环细节（走 wb-debug-loop）、强删、清理被拒、结果树重跑、确认词、验证边界、不重跑、定点修复、全量验证、格式化不重跑、CI 兜底。、注入失败测韧性、hook 担保硬约束、部分完成度连续分、并发上限、槽位释放、暂停占槽、超限行为、队列代价、并发不是限流、可用余量、容量快照、自己记账、跑完不释放、客户端超时不等于取消、等待时释放、检查点重放、不死锁、占槽还是放手、可重放性、失败传播、部分成功、下游被跳过、跳过传染、旁支是绿的、停了不等于收权、令牌leeway、工具里叫停、工具内重试、停止是完成不是取消、兄弟调用、调用次数上限、上限会重置、批次截断、上限算谁的、工具钩子、改参数再调、钩子顺序、顶替返回值、暂停不是失败、熔断状态、错误回调收不到暂停、步骤级定位、span 过滤、保数据不保性能、按类型粗筛、过滤顺序、我不处理、责任链、待处理请求、挂起、拦截被吞、拒答当正常输出、审批门、执行前一刻阻断、暂停落盘、批准过期、动态阈值、三级分类、置信不是授权、可逆性、能不能撤销、可重试标记、首个响应即终局、广播不等于会签、超时分支、没人回、挂起双出口、取消链接、resume 与 cancel、挂起等回调、热替换整集原子、在途用旧集、不重放启动事件、同事件串行、无优先级、无重试无队列、副作用短有界幂等、25秒动作超时、30秒CLI读超时、只读自动重试、写命令不重发、page_wedged、Target crashed、CDP session detached、私有桌面、整棵 Chrome 进程树、daemon 退出连坐、attach 外部所有、content-addressed 门禁、最小重跑集、RED 后 GREEN、豁免绑身份、hooks 是绊线、先map、站点地图排序、盲爬全站、测试运行、收回复不外发、runtime-operation、外发计数为0、模拟运行、试运行、真的发送请求、三档执行。

> 学习轮/来源条目共 149 节，原文已整段下沉 `references/knowledge-base.md`（按 `rXXXX` 或关键词检索）；正文只保留常驻操作手册。

## r1213B-2 · 三问决定“提示词 / 工作流 / Agent”：重复 × 步骤已知 × 可靠要求（来源：n8n《Easy today, costly tomorrow》2026-12-07，42,318B，2026-12-10 r1213B 实拉；逐串命中 `Does it repeat?` / `Do you know the steps in advance?` / `Does it need to be reliable?` / `It reasons through every step, every time` / `a log only covers the run that already happened`）

- **任务形态先做三问，不要默认上 Agent**：① 会不会重复？② 步骤是否事先已知？③ 是否需要可靠？一次性 → 提示词就够；重复 + 步骤已知 + 要可靠 → 代码或可视化工作流，**AI 只放在真正需要判断的步骤**；重复但步骤无法预先映射（如客服）→ 才用 Agent，且 Agent 的每个动作仍应做成 workflow/code。
- **Agent 的成本结构是“每次从零推理”**：即使上次做过同一步，这次仍重新评估；遇阻不会停，会继续找绕路——原文案例里为一个拿不到的信息花了半小时与 20 美元 token，而不是说“没有连 X 系统，我做不到”。
- **工具有 I/O 契约，但不定义工作**：单个工具调用可预测，**用哪些工具、什么顺序、失败/空结果怎么办**仍由 Agent 每次自决；所以“已经用了工具”不等于“可重复、可靠”。
- **日志只覆盖已发生的那次运行**：prompt 一改，下一次仍是从头解释；5–10% 才出现的上下文型错误几乎无法复现，改提示词不能保证修好。
- **英文不是好的“编程语言”**：多步骤 + 分支 + 异常的长提示词仍留大量解释空间；这类工作应把路径与规则写进工作流，把判断留给模型。
- → 判据：**“重复 + 步骤已知 + 要可靠”三条同时成立时还让 Agent 自由编排，就是在为每次运行重复付推理费与维护费。**
- **提升层**：工作流（任务形态选型）/ 模型（减少无谓推理）/ 可复用 Skill（三问路由卡）。触发词：Does it repeat、steps in advance、need reliability、one-off prompt、visual workflow、agent only for judgment、reasons every step、log only covers past run、Day 2 problem。

## r1214A-2 · 检查点只存“已校验的结果”，否则恢复会把旧错误当进度继续推进（来源：n8n《How fault tolerance supports reliable AI workflows》2026-11-27，2026-12-10 r1214A 实拉；逐串命中 `checkpoints can preserve earlier mistakes unless the saved state is validated` / `record enough state to identify completed work and the next safe step` / `The checkpoint needs to survive the failure it’s meant to protect against.`）

- **检查点不是“存了就算数”**：保存的状态必须已经通过结构校验与业务校验；未校验的输出一旦写进检查点，恢复时会被当成“已完成”，后续步骤继续在错误基础上推进，比从头重跑更难发现。
- **检查点至少记录两样**：① 哪些工作已完成且**有确认结果**（动作 ID、返回码、目标系统回查结果）；② 下一个安全起点。只记“跑到第几步”不够，步骤号不能证明副作用真的发生了。
- **未知结果不得标完成**：超时、连接中断、只拿到半截响应时，状态写“未知/待核对”，恢复先去目标系统查，再决定重发还是跳过；不能默认成功，也不能默认失败重跑。
- **检查点要能活过它所防的故障**：存在同一个进程内存里、或和待保护数据在同一块盘上，宿主一挂就一起没了，等于没有检查点。恢复边界还要能跨进程重启读取。
- → 判据：**从检查点恢复后，第一步是不是“核对上一次的副作用”而不是“直接做下一步”**；不是就还没校验。
- **提升层**：工作流（校验后落点、未知态核对）/ 工具（动作 ID 与回查）/ 可复用 Skill（断点恢复检查单）。

## r1215A-2 · 并行要按依赖形态选四类拓扑，不是“多开几条分支”（来源：Dify《Accelerating workflow processing with parallel branch》2024-09-10 / 2026-07-08 更新，115,649B / 9,305 字，2026-12-10 r1215A 本轮实拉；逐串命中 `Simple parallelism` / `Nested parallelism allows for multi-level parallel structures` / `Iterative parallelism` / `Conditional branch parallelism runs different parallel task branches based on conditions` / `The branches will execute in parallel and combine their outputs`）

- **简单并行**：同一个固定节点后扇出多条同类子任务，各支互不依赖，最后合并。适合“同一份输入要多个视角/多个模型/多个检索源”的一次性展开。
- **嵌套并行**：分支内部再扇出，形成两层以上结构。原文示例是第一层从分类器分两支，第二层的主题提取支再并行做背景检索与学习计划。→ 判据：**只有“第二阶段依赖第一阶段结果、但阶段内可并行”时才用嵌套**；否则会把本可一层的拓扑做深，失败面变大。
- **迭代并行**：在循环体内对同构元素并行处理（每个 URL 各自抓取、抽取观点、总结）。→ 判据：**元素之间同构且互不依赖**才并行；循环体有共享状态或先后依赖时，退回顺序。
- **条件并行**：先按状态分流（IF/ELSE），再在各分支内部并行。原文示例先按对话轮次分，再按“缺公司信息/缺面试问题”二次分，多节点同时生成不同问题。→ 判据：**条件分支必须写默认出口**，否则未命中任何条件的事件会静默丢失。
- **选型看依赖形态，不看节点数量**：固定扇出→简单；阶段内并行、阶段间依赖→嵌套；批量同构元素→迭代；先分类再并行→条件。所有分支都要有**合并点**，并明确合并冲突时谁覆盖谁。
- **与既有迭代并行条目的分工**：已有条目给“迭代并行有硬上限、有依赖走顺序”；本条补**简单/嵌套/条件三类拓扑、按依赖形态选型、默认出口与合并规则**，重叠约 30%，独有增量 >70%。
- **提升层**：工作流（拓扑选型与合并）/ 工具（分支与默认出口配置）/ 可复用 Skill（并行拓扑选型卡）。触发词：simple parallelism、nested parallelism、iterative parallelism、conditional branch parallelism、combine outputs、default branch、merge rule。

## r1225C-2 · 自学习触发要按“哪些轮算工作量”记账：报错轮不计、被打断轮照算、非普通会话不计（来源：docs.openclaw.ai/tools/self-learning 2026-12-10 本轮实拉；逐串命中 `OpenClaw counts model iterations per session, across turns` / `When a session reaches 10 since its last review, a review is queued and the count starts over` / `These turns do not count` / `turns that ended in a provider or prompt error` / `Turns you interrupted still count` / `cron, heartbeat, hook, subagent, memory, and Incognito sessions` / `turns on a runtime that does not report its resolved model and whether skill_workshop was available` / `Counts are kept in memory, so a Gateway restart starts them over`）

- **★“攒够 10 次模型迭代”只是分母，先要定义分子**：会话跨轮累计 `model iterations`，达到 10 次才排队复盘；但报错结束的轮**不计**，被用户打断的轮**仍计**。→ 判据：**报错轮没产生可用经验，打断轮却可能产生“试到一半的有效步骤”**；把两者都算或都不算，都会让触发频率失真。
- **★非普通会话一律不计**：cron、heartbeat、hook、subagent、memory、Incognito 都不进入计数；后台 Workshop 自己的运行也不计。→ 判据：**自动任务的高频轮次不能把“该复盘”的阈值刷满**；否则跑几个定时任务就触发一次无效学习。
- **★运行时不上报“模型与工具可用性”的轮次不计**：原文要求 runtime 报告 resolved model 与 `skill_workshop` 是否可用，嵌 runner 与 Codex app-server 才满足。→ 判据：**不知道这轮用了什么模型、能不能写技能，就无法判断经验该不该归因**；宁可跳过，不要瞎记。
- **★计数只在内存里，网关重启即清零**：`Counts are kept in memory, so a Gateway restart starts them over`。→ 判据：**别把“重启后没学习”当故障**；如果重启频繁，自学习实际上永远攒不满阈值，应改用持久计数或降低阈值。
- **与既有 r5912 条目分工**：已有条目管“10 次迭代触发、读技能不额外排队、前台改过则清零”；本条补**分子口径（哪些轮算/不算）、非普通会话排除、运行时能力上报门、重启清零的副作用**，重叠约 45%，独有增量 >55%。→ **提升层**：工作流（学习触发记账）/ 可复用 Skill（触发计数检查单）。触发词：model iterations per session、10 since last review、provider or prompt error、interrupted turns still count、cron heartbeat hook subagent memory Incognito、resolved model、skill_workshop available、counts kept in memory。

## r1233A-2 · 常驻授权程序：一个程序四件套 + 审批门按信任衰减 + 自动化只引用不复制（来源：OpenClaw `automation/standing-orders` 9,703 字，2026-12-11 r1233A 实拉；逐串命中 `grant your agent permanent operating authority for defined programs` / `Approval gates` / `Escalation rules` / `All posts require owner review for first 30 days, then standing approval` / `The automation job prompt should reference the standing order rather than duplicating it` / `standing orders without triggers become suggestions` / `Review agent logs weekly`）

- **★程序四件套缺一不可**：范围（被授权做什么）/ 触发（定时、事件还是条件）/ 审批门（哪些动作必须人签）/ 升级规则（何时停下来问）；再加执行步骤编号与“不要做什么”两段。→ 判据：**没有触发=建议，没有升级规则=无限自治**；边界与授权同等重要，不写“不许做什么”的授权等于没划范围。
- **★审批门可以按信任度衰减**：示例为“前 30 天所有发布必审，之后转为常驻批准”。→ 判据：**审批门必须写到期条件**（时间窗/样本量/零事故），否则要么永久人工瓶颈，要么某天被悄悄删掉。
- **★自动化只引用程序名，不复制步骤**：定时任务的指令写成“按常驻程序执行 inbox triage”，步骤只在程序文件里维护。→ 判据：**同一套步骤存在两份必然漂移**；改流程只改程序，触发器保持薄。
- **响应矩阵替代散文判断**：condition→action→是否升级 三列（服务宕→自动重启，重启两次失败→升级；磁盘告警连续 24h→提醒；通道离线 >2h→升级）。→ 判据：**能对照执行的条件必须写成表**，散文只留给“判断不了”的情形。
- **失败路径固定**：调整后重试一次，仍失败就报诊断；最多 3 次，永不无限重试；失败必须显式说明；每周读一次日志核对程序是否被照做。
- **与 r1210A-3（完成点验收）分工**：那条管验收放哪、失败怎么回传；本条管**长期授权的程序结构与审批门生命周期**，重叠约 40%，独有增量 >60%。→ **提升层**：工作流（常驻程序模板）/ 可复用 Skill（授权程序检查单）/ 工具（引用式定时触发）。触发词：standing orders、permanent authority、scope trigger approval escalation、what NOT to do、30 days review then standing approval、reference not duplicate、response matrix、3 attempts。

## r1233B-1 · 失败告警要“首败即报 + 冷却 + 每日封顶”，且失败由运行时决定、不由回复文本决定（来源：OpenClaw `automation/cron-jobs/delivery` 39,665 字，2026-12-11 r1233B 实拉；逐串命中 `covered by default from its first failure, with a 1-hour cooldown between different failures` / `The same unresolved failure is raised again at most once a day` / `A timed one-shot job that ends after a permanent failure or exhausted retries notifies on that final failure without waiting for the consecutive-failure threshold or the cooldown` / `The scheduler does not infer execution failure from assistant prose` / `A blocker report does not itself increment the execution-failure streak` / `NO_REPLY suppresses a text-only announcement without failing the run` / `it does not mean the final report arrived`）

- **首败即报 + 1 小时冷却 + 同一未解决失败每日至多一次**：不同失败之间隔 1 小时，同一条没解决的失败最多每天再报一次——修复有没有效，下一次日/周作业就能看出来。→ 判据：**告警要节流到“值得看”**，既不能第一小时刷屏，也不能压到彻底静默。
- **终局失败不等冷却**：一次性定时任务在永久失败或重试耗尽后立即通知，因为它不会再跑第二次。→ 判据：**冷却只对会重试的作业成立**；最后一枪失败必须当场报。
- **★失败判据来自运行时，不来自散文**：模型回复“任务被阻塞/无法完成”不算执行失败，不增失败计数、不触发退避与告警；要静默用 `NO_REPLY`，run 仍记成功。→ 判据：**别从回复措辞猜成败**，否则“如实说做不到”被当故障，而真故障可能被漂亮话盖住。
- **★告警文案要带“投递是否到达”**：执行失败告警附本次 run 的消息是否到达目标；进度更新算“有消息”，但不等于最终报告到达；无法确认就明说。
- **与 r1210A-3 分工**：那条管验收位置与重试上限；本条管**失败信号的定义与告警节流**，重叠约 35%，独有增量 >65%。→ **提升层**：工作流（告警策略）/ 可复用 Skill（告警阈值与文案模板）。触发词：failure alert、first failure、1-hour cooldown、once a day、exhausted retries、assistant prose、blocker report、NO_REPLY、delivery confirmation in alert。

## r1233C-2 · 作业所有权转移：ID 与排期随作业走，执行身份与个人 pin 不随；归属只认身份证明（来源：OpenClaw `automation/cron-jobs/managing-jobs.md` 35,194 字，2026-12-11 r1233C 抓取；逐串命中 `Accept and use my account` / `The handoff keeps its ID and next run, switches execution to the recipient, and stops an in-flight run from using the former owner's access` / `Paused jobs transfer paused` / `An old owner's personal model pin does not transfer` / `A deleted owner stops the next scheduled run or watcher launch` / `Doctor reconciles the account only when the stored creator identity proves it` / `Doctor does not infer ownership from delivery settings or the current caller`）

- **★交接改的是"谁有权跑"，不是"这个作业是什么"**：管理员在作业页指定一个既有 Owner 保存后，活跃作业**继续按现 owner 与排期运行**，直到接收方打开并点 `Accept and use my account`；交接**保留 id 与下次运行时间**、把执行切到接收方、并**立即停掉在飞运行对前 owner 访问的复用**。
- **★随作业走 / 不随作业走要分开列**：随作业走的是 **id、下次运行、暂停态**（暂停作业按暂停转移，接收方之后可自行启用）；**不随作业走**的是**执行身份与旧 owner 的个人模型 pin**。→ 判据：迁移作业前先问"哪些是数据、哪些是权限"，把 pin 与凭据当数据一起搬，等于替新 owner 做了他没做过的选择。
- **★归属靠身份证明，不靠外观字段**：`doctor --fix` 只在**存储的创建者身份能证明账户时**才对账并复用创建者会话，**不从投递设置、也不从当前调用者推断归属**；证明不了就交给认证管理员恢复。删除 owner 会**停止下一次定时运行或 watcher 启动**。
- **★升级前后各一个动作**：升级前 `cron list --all --json` 记下"人工 owner 已离开"的作业 id；升级后 `doctor --fix` 补记创建者 profile（备份 store、保留既有转移与工具限制），再用 `automations run --wait` 同 id 验证。
- **与既有条目的分工**：已有条目管"管理权是一次性授权、随 run 过期、不转移创建者归属"；本条补**交接的数据/权限分列与归属不可推断**，重叠约 40%，独有增量 >55%。
- → 判据：**"换个人接手"不等于"重新建一个"**——重建设会丢历史与排期，交接才保 id；**提升层**：工作流（交接清单）/ 工具（doctor 对账与 run --wait 验证）/ 可复用 Skill（"触发词：handoff、Accept and use my account、paused transfers paused、personal model pin、identity proves it"）。

## r1233C-3 · 迟到判定的三个锚点：手动从"接受"算、自动从原定算、被窗口扣留从首次可执行算；静默小时不计量（来源：OpenClaw `automation/cron-jobs/managing-jobs.md` 35,194 字，2026-12-11 r1233C 抓取；逐串命中 `Run-now delivery measures lateness from when the manual request was accepted` / `An old pending scheduled slot does not make its fresh output stale` / `Automatic and --due runs measure from the original scheduled time` / `a one-shot held outside its active hours measures from the first time its window permits execution` / `Quiet hours do not count toward the three-hour late-start limit` / `The replacement does not turn earlier quiet hours into lateness`）

- **★同一份输出，三种起算点**：手动运行**从"请求被接受"起算迟到**，旧的待定调度槽**不会让新产出变陈旧**；自动运行与 `--due` **从原定时间起算**；一次性作业在活跃时间窗之外被扣留时，**从窗口首次允许执行的那一刻起算**。
- **★窗口编辑要保留历史，而不是重新计时**：在窗口**第一次打开前**清空窗口 → **编辑时间成为首个允许开始**；**已经打开过**则**更早的那个时间仍然生效**；替换窗口**保留这段历史**，并取替换后**第一个不早于它的**打开时间；替换**不会把更早的静默小时变成迟到**；这段历史在之后进入 idle-only 等待时仍然保留。
- **★用户设定的安静不算迟到，系统造成的延迟才算**：静默小时**不计入三小时 late-start 上限**，但**窗口打开之后的延迟照计**。
- **★手动跑不消耗排期**：手动运行仍保留作业的循环节奏或未来的一次性 occurrence；对**暂停中的未来一次性作业**手动跑，它**仍保持暂停并保留已保存的 occurrence**；在调度时间前被接受、却在命令队列里等到超过该时间的手动运行，**该 occurrence 在重新启用或重启后仍然可用**。
- → 判据：**"晚了多久"必须先说"从哪算"**——起算点错一个，监控就会把用户自己设定的安静时段报成故障；**提升层**：工作流（迟到计量与窗口编辑）/ 可复用 Skill（"触发词：late-start、measured from accepted、original scheduled time、quiet hours not counted、window replacement keeps history"）。

## r1238C-3 · 命令执行的三段预算：等人、等命令、读输出各有一套上限与逃逸口（来源：code.claude.com/docs/en/tools-reference.md 13,344 词，2026-12-11 r1238C 本轮实拉；`askUserQuestionTimeout`/`BASH_MAX_OUTPUT_LENGTH`/`bashOutputMaxChars`/`CLAUDE_ENV_FILE` 全 0 命中，旧条只覆盖过「超时转后台」这一现象）

- **★等人的上限是可配置的，而且超时后会「代你按已选项」继续**：`askUserQuestionTimeout` 取 `60s`/`5m`/`10m`；到点对话框自动关闭，提交你已勾选的选项，并告诉模型你可能不在键盘前，让它按自己的判断往下走、必要时再问一次；最后 20 秒有倒计时，按任意键重置计时，终端窗口处于聚焦状态时不计时。后台会话、屏幕阅读器模式、Remote Control 下不适用超时。**（原文）After a question sits that long with no input, the dialog closes on its own: it submits any options you'd already selected and tells Claude you may be away... While your terminal reports that its window is focused, the timer doesn't count down**。→ 判据：**「人走开任务就僵在那儿」**：设了超时就会按已选部分继续；**「选了超时等于自动同意全部」**：只提交已勾选项，没勾的不算。
- **★命令之间的环境不自动继承，要持久化得显式给文件或钩子**：一条命令里的 `export` 不会带到下一条；跨命令要持久就用 `CLAUDE_ENV_FILE` 指向一个 shell 脚本，或用 SessionStart 钩子动态写入；虚拟环境应在启动 Claude Code 之前激活。**（原文）Environment variables don't persist... set CLAUDE_ENV_FILE to a shell script before launching Claude Code, or use a SessionStart hook to populate it dynamically**。→ 判据：**「上一条已经 export 过了」**：没有，每条命令是新的 shell；**「靠提示词提醒模型先 export」**：那是自觉，钩子才是保证。
- **★命令超时有两层：默认值和天花板，实际取两者中较大者；前台超时会转后台而不是被杀**：`BASH_DEFAULT_TIMEOUT_MS` 默认 2 分钟，`BASH_MAX_TIMEOUT_MS` 默认 10 分钟；前台命令到点未完成会被移到后台（以 `sleep` 开头的除外），结果里会写明「未在 120s 内完成并已移到后台」与输出文件路径；`CLAUDE_CODE_DISABLE_BACKGROUND_TASKS=1` 或 bare 模式可关掉自动转后台。**（原文）BASH_DEFAULT_TIMEOUT_MS — the default when Claude passes no timeout; two minutes out of the box；the effective ceiling is the larger of the two, ten minutes out of the box**。→ 判据：**「超时就是失败」**：在交互会话里它先变成后台任务；**「调大默认值就能跑长任务」**：还得看天花板那个数。
- **★输出的三档上限要分清，调错变量等于白调**：命令输出写到工作文件，超过 5 GB 直接杀掉；正常结果默认内联约 30,000 字符，超出改为「文件路径 + 最多 2,000 字符预览」，文件超过 64 MiB 再截断；`BASH_MAX_OUTPUT_LENGTH` 只调「从工作文件读回多少」（默认 30,000，硬顶 150,000），**不抬高内联上限**；要同时改内联上限与读回窗口用 `bashOutputMaxChars`（最高 128,000，设了它 `BASH_MAX_OUTPUT_LENGTH` 就被忽略）。**（原文）Inline up to roughly 30,000 characters by default... It doesn't raise the inline ceilings: a valid result over the inline ceiling arrives as a file path plus preview regardless of this variable**。→ 判据：**「日志太长读不全就调 BASH_MAX_OUTPUT_LENGTH」**：只扩读回窗口，内联仍截；**「输出大就让它全进上下文」**：正解是先落文件再按需检索。
- **★无人值守会话的后台命令另有时间限制，且 `-p` 传文本时更短**：`-p`、Agent SDK、CI、云会话里后台命令默认 30 分钟、上限 2 小时（`timeout` 可指定到上限）；`-p` 且提示词以文本传入时两个默认都变 10 分钟；本地终端/桌面端/VS Code 会话没有这条限制。到点会停掉并说明原因，模型可带更长 `timeout` 重开。另：`TaskOutput` 在 v2.1.277 已移除，改读后台任务的输出文件。**（原文）A command that Claude starts in the background gets 30 minutes, or the timeout Claude passes with run_in_background, up to a maximum of 2 hours... both defaults are 10 minutes instead of 30**。→ 判据：**「后台跑就一定能跑完」**：无人值守有硬时限；**「用 TaskOutput 取结果」**：该工具已下线。

## r1239A-3 · 沙箱只包 shell：八类东西仍在墙外，`denyRead` 挡不住 Read 工具、`allowedDomains` 管不住 WebFetch（来源：code.claude.com/docs/en/sandboxing.md 15,406 词，2026-12-11 r1239A 本轮实拉；KB 已有「权限 vs 沙箱两层」只讲了 denyRead 与 Bash 的关系，`What runs outside the sandbox`/`excludedCommands`/`unsandboxed retries` 全 0 命中）

- **★默认边界是「写得窄、读得宽、网络全封」**：写入默认只允许工作目录、每用户临时目录和你加进来的目录（受保护路径保持写拒绝）；读取默认放开机器大部分内容，但 `~/.ssh`、`~/.aws` 这类常见凭据位置除外；网络**没有直连出口**，连接走本机代理、按允许域名逐个校验，而允许列表初始为空，其他域名怎么处理由权限模式决定；环境变量从 Claude Code 继承，**包括其中的密钥**。沙箱默认关闭，要 `/sandbox` 或 `sandbox.enabled` 才开。**（原文）Reads: Most of the machine, except common credential locations such as ~/.ssh and ~/.aws；Network: No direct route out... allowed domains, which start empty**。→ 判据：**「开了沙箱就断网」**：是断直连，代理仍按空白名单放行；**「沙箱会帮忙脱敏环境变量」**：默认不脱，要配 `credentials` 或 `CLAUDE_CODE_SUBPROCESS_ENV_SCRUB`。
- **★墙外第一类：内置文件与网页工具走权限规则，不走沙箱**：`Read`/`Edit`/`Write`/`WebFetch`/`WebSearch` 等由权限规则管；**`denyRead` 的条目拦不住 `Read` 工具**，`allowedDomains` 也**不限制 `WebFetch`**。**（原文）A denyRead entry doesn't stop the Read tool, and allowedDomains doesn't limit WebFetch**。→ 判据：**「denyRead 里写了 .env 就安全了」**：只挡住 shell 那条路，模型用 Read 工具照样能读；两套规则要各写一遍，或干脆把路径 deny 到工具层。
- **★墙外第二类：Claude Code 自己起的其他进程全在墙外**：命令钩子、本地 MCP server、插件 monitors、LSP server，以及 **mod**——mod 在 Claude Code 内部跑自己的代码，文件访问、网络请求和用 `$.process` 起的程序都**不受沙箱约束**。**（原文）Mods: a mod runs its own code inside Claude Code, so its file access, network requests, and programs started with $.process aren't sandboxed**。→ 判据：**「沙箱开着，插件也一起被关住了」**：没有，插件与 MCP 是平行进程；**审计沙箱覆盖率要按「谁起的进程」分类**，不是按「是不是 Claude 干的」。
- **★墙外第三类：三类命令会绕过沙箱**：用户在 `!` shell 模式里自己敲的命令（多数会话里不走沙箱）；命中 `excludedCommands` 的命令；以及 Claude 在沙箱里失败后申请的**非沙箱重试**。**（原文）Unsandboxed retries: Claude can ask to run a command unsandboxed, usually after it fails in the sandbox**。→ 判据：**「失败会自动降级到外面重跑」**：它是**申请**，不是静默降级；**「沙箱里失败=命令有问题」**：也可能是边界挡的，重试前要看清失败原因。
- **★要一个边界罩住全部，得把 Claude Code 进程本身关进容器/虚拟机/沙箱运行时**：把工具、进程、命令都圈进同一层，靠的是外层环境，不是内部的 shell 沙箱；macOS 用系统 Seatbelt，Linux/WSL2 依赖 `bubblewrap` 与 `socat`。**（原文）To put the tools, processes, and commands in this section behind one boundary, run the Claude Code process itself in a container, virtual machine, or the sandbox runtime**。→ 判据：**「沙箱=纵深防御全部」**：它只是一层，且只覆盖 shell；要全罩就换外层隔离，并接受它同时限制住 MCP 与插件。

## r1240A-3 · worktree 是“编辑隔离”，不是“写入隔离”：判定只看路径/工作目录/命令文本（来源：Claude Code《Run parallel sessions with worktrees》 https://code.claude.com/docs/en/worktrees ，2026-12-11 r1240A 实拉 7,226 词；逐串命中 `None of them tracks which files a shell command writes` / `a command that writes into the main checkout without running git there` / `saves the rule to the main checkout's .claude/settings.local.json` / `overwrites the worktree-<name> branch without checking for unmerged commits`）

- **★四类隔离检查**：目标在主检出的 `Edit`/`Write`/`NotebookEdit` 一律拒；Bash/PowerShell/Monitor 的 cwd 解析到主检出或无法证明在外一律拒；git 重定向（`git -C`、`--git-dir`、`GIT_DIR`/`GIT_WORK_TREE`、先 `cd` 进主检出）拒；命令文本无法证明“里面的 git 只在 worktree 内”（运行时拼命令名、语法解析失败、`${!name}`/`${ cmd; }` 这类展开）也拒，且**这条不能关**。
- **★但它不追踪“这个 shell 命令写了哪些文件”**：`cp`、`>` 重定向写到主检出不会被上述检查拦住，仍只受 permissions / sandbox 约束。⇒ 判据：**要防“越界写”靠 sandbox 与权限规则，不能靠 worktree 名号**；worktree 解决的是并行编辑冲突（同一文件两份副本），不是写入边界。
- **★授权会“漏”回主检出并跨 worktree 生效**：在 worktree 里对某条 Bash 选“Yes, and don't ask again”，规则写进主检出的 `.claude/settings.local.json`，在主检出和该仓所有 worktree 都生效，worktree 删了也还在（Windows 等不用仓库根的场合例外，规则留在该 worktree）。
- **★复用同名 worktree 会覆盖分支且不查未合并提交**：`git worktree remove` 后再用同名 `--worktree`，会直接覆盖 `worktree-<name>` 分支；丢提交只能用 `git fsck --no-reflogs` 捞。⇒ 判据：**复用名前先确认该分支已合并/已推送**。
- 其他硬事实：`-p` 跑完没有退出提示，**不自动清理 worktree**，创建时的 lock 留到之后的 sweep；`WorktreeCreate` 钩子造的非 git 目录必须在任何仓库之外，否则会被 `git resolves its working tree to` 拒；hook 里 `${CLAUDE_PROJECT_DIR}` 仍指会话启动的项目根，`cwd` 才跟 worktree。
- 提升层：工具（隔离边界）/ 工作流（并行编辑）。触发词：worktree 隔离检查、cp 越界写、授权漏回主检出、同名 worktree 覆盖分支、-p 不清理、CLAUDE_PROJECT_DIR 不跟随。

## r1243C-1 · 长任务目标的“替换决定”要绑三元组：会话 + 目标版本 + 正在执行的那一轮（来源：docs.openclaw.ai `tools/goal` 4,288 词，2026-12-11 r1243C 本轮实拉；逐串命中 `The decision is bound to the displayed session, goal revision, and executing turn` / `a stale decision never interrupts a newer turn` / `Completed goals cannot be edited`）

- **替换目标不是改一句话，是一次带校验的状态迁移**：确认替换的决定必须绑定 **① 展示中的会话 ② 目标 revision ③ 正在执行的那一轮**；这三者任一在你确认前变了，就必须重新展示当前目标、重新确认——**过期决定永不允许打断更新的一轮**。判据：**多轮/多人可操作同一会话时，任何“我要改成 X”的确认都要带这三个锚点**，否则就是拿旧凭据改新状态。
- **活跃目标的替换是四段动作，不是一段**：确认后先**中断那一轮 → 等它的工作结算 → 暂停并改写同一目标 → 走正常续跑准入恢复**；身份、token 记账、预算与历史都保留，**替换不会重置已耗尽的预算**。中途任一阶段失败就停在那一阶段，**不自动续跑**；已完成的阶段用它们已有的持久回执去对账或重试。
- **状态机的边界要写死**：一个会话同时只有一个目标；目标完成后**不能再编辑**，只能显式 resume 或直接起一个新目标（=新身份 + 新计费，对话历史保留）；预算耗尽进入 `budget_limited`，resume 时**开新的预算窗口**；`/new`、`/reset` 会清掉目标，因为它们本来就是“新上下文”。判据：**“完成”是终态而不是可编辑态**，别把已交付目标的改写当成迭代。
- **“目标不活跃”不是权限闸门**：暂停/阻塞/完成只停**自动续跑**，不禁止用户新开一轮；新回合仍按实际工具权限执行，只是不改变也不恢复目标；也不允许 agent 自己弹一个“请你 resume 目标”的阻塞式提问（原生会话控制可能要求当前轮先结束）。
- **提升层**：工作流（长任务状态机与替换协议）/ 工具（resume/预算窗口/终态语义）。

## r1244A · 审核判定只对“本次改动行”负责、主干既有缺陷单列并自动开 issue、覆盖率不完整必须 HOLD、修复只能逐项应用编号项（来源：GitHub `openaccountants/openaccountants` `docs/AUTOMATED-REVIEW.md`，2026-12-11 r1244A 实拉）
- **★判定范围写死为“PR 增/删/改的行以及它们直接喂养的内容”，主干上原有的毛病不进本次判定**：原文：**“The verdict judges only what the PR changes (its added, changed and removed lines and what they directly feed). Faults in lines the PR does not touch go under "Found on main (not caused by this PR)" and never change the verdict.”** 这些主干缺陷**每个文件开一个 issue（`Found by review: <path>`，标签 `found-by-review`；首次新建，之后在同 issue 下追加评论）**。→ 判据：**“顺手把主干老问题算到这次 PR 头上”会让所有 PR 永远合不了，也会让作者学会忽略判定**——**改动范围与存量债务必须分账**：本次只对本次改动负责，存量问题转成可跟踪的 issue；**分账的同时不能把发现丢掉**，否则“审过”就成了免责。
- **★覆盖不完整必须 HOLD，而不是“审到哪算哪”；报告要给出“发现数 vs 已核对数”的分项账**：reviewer 要**按文件报告 figures found versus checked、examples found versus checked**，并且**“It must return HOLD if coverage is incomplete.”**；post 的评论以 **`VERDICT: MERGE` / `FIX` / `HOLD`** 开头，FIX 附**编号的精确改动清单**，修复作业**只应用这些 `[auto]` 编号项、别的一概不动**；`HOLD` 的常见原因是**两轮修复已用完、或遇到它不被允许改的东西**，此时打 `needs-figure-check` 转人工。另有两条边界：**metadata-only 的维护性修正只记录“正文未变”并只查元数据，不得宣称做了新的法律核验**；**绿色 workflow 或 MERGE 判定都不等于专业批准**（专业批准仍归该技能的那位具名审核人）。→ 判据：**审核的产出必须是三态而不是“通过/不通过”**——MERGE / FIX（可自动修且有编号清单）/ HOLD（人或额度不够）；**“没审完”要显式变成 HOLD**，不能悄悄降级成 MERGE；**自动修复只执行被点名的项**，防止它借修复之名做未被审的改动。
- **★只有“客观可判”的项才允许进自动修复，风格与版式一律降为可选建议**：原文把可修项限定为**错数、缺源/非官方源/无日期源、算术、丢失内容、过期税年、缺核心条目**；**“Style and layout are optional notes, never fixes.”** 还有一条 **25% 规则**：相对 `main` **丢失内容超过阈值**要被判为内容丢失（`content lost against main (the 25% rule)`）。→ 判据：**自动修复的准入是“对错可分”，不是“我觉得更好”**——把风格建议放进自动修复，等于让机器人替作者改文风且每次 commit 都产生 diff；**“删了太多”要当成缺陷而不是精简**，阈值要写死。
- 提升层：工作流（改动范围分账、三态判定、客观项才自动修）/ 工具（figures/examples 覆盖账、按文件开 issue、编号修复清单）/ 可复用 Skill（“存量问题单列不翻旧账”“没审完就 HOLD”“风格不进自动修复”）。

## r1257B-1 · 把祈使句编译成“工具调用前的确定性规则”：分词、分级、回执带 fix（来源：GitHub `itsthecsguy/ratchet`·`README.md`（SHA `7828e882dfc19146f63e7cbb9be6cdebb60f6831`，2026-12-12 r1257B 经 GitHub MCP 实拉）；逐串命中 `Typecheck your skills` / `Turn CLAUDE.md, AGENTS.md, and SKILL.md guardrails into deterministic rules` / `unchecked claim` / `enforce at tool-call time (~1.8 ms)` / `shadow` < `warn` < `ask` < `enforce` / `a structured reason (≤ 600 bytes)` / `escalates (Blocked again (attempt #N)... Do not retry)` / `The agent never reads that file`）

- **★指令分两栏再落地：能机械执行的编译成规则，主观判断留 prose 并配评测**：`ratchet lint` 会把“总是/从不”这类断言标成 `unchecked claim`（W102），并直接给出可执行形式（`when: run` + `deny:` + `use:` + `say:` + `ok/bad` 示例）；不能机械判定的（审美、取舍、风格）明确留在散文里，用模型场景测试而不是硬拗成规则。→ 判据：**一条祈使句如果没有对应可执行规则、也没有对应评测，它只是一句愿望**。
- **★四级渐进制，别一上来就全区拦截**：`shadow`（只记录命中，先量效果）< `warn`（提示不拦）< `ask`（弹一次 [允许一次/拒绝]）< `enforce`（执行前拦住并给替代命令）；上线新规则先 shadow 跑一段，看命中率与误伤再升档，可随时 `demote ... --reason` 降档、`approve` 放行一次而不关规则。→ 判据：**新规则直接 enforce = 用生产流量做灰度测试**。
- **★拦截回执必须教会它怎么改，并打断重试循环**：回执控制在 ≤600 字节，含被拦的命令/路径、规则 ID、**逐字引用原指令**、以及可直接执行的 `fix:`；同一会话内重复同一被拦动作要升级提示（`Blocked again (attempt #N). Do not retry`），不要静默重复拦同一句。→ 判据：**只报“不允许”不给替换命令，模型会换着写法硬闯**。
- **★规则放在 agent 不读的文件里，零上下文开销**：把规则写进 `.ratchet/checks.yaml`（agent 从不读该文件），由 hook 侧执行；只有需要人看时才 inline 进 markdown。→ 判据：**把机械规则塞进提示词，是拿首屏 token 换确定性**——同一条规则放 hook 侧，token 成本为 0、执行更硬。
- **分工 + 提升层**：既有「不可跳过步骤/事实强制门」管检查要跑；本条管**把文字约束变成执行期确定性判定**（分词、分级、回执、位置）。与 r1257A-1 的 Gate/Loop 分层重叠约 25%（那条是审计口径，本条是落地机制），独有增量 >70%。→ **提升层：工具（规则编译与 hook）/ 工作流（灰度升档）/ 可复用 Skill（约束清单模板）**。触发词：unchecked claim、规则编译、shadow/warn/ask/enforce、阻断回执、最多 600 字节、attempt #N、规则不进上下文、零 token 护栏。

## r1258B-3 · 审计到修复要分处置档，改完必须重扫（来源：audit-skills·`zeusgromx/audit-skills` `README.md`（SHA `7422e3dd5e4faafcb853197fb8ad5707ab11b4ea`，2026-12-12 r1258B 经 GitHub MCP 实拉）；逐串命中 `Recon: stack, key pages, how the project is built` / `Scan: a zero-dependency Node scanner lists findings with file:line` / `The agent checks each one in context and drops false positives` / `anything visual, behavioural or third-party needs your approval first` / `Verify and report: re-scan, re-measure` / `They exit with code 2 on high-severity findings`）

- **★五步固定顺序：侦察 → 量测 → 扫描 → 分档处置 → 重扫收口**：先搞清栈与构建方式，再用现成工具量（安装前先问），再跑零依赖扫描器出 `file:line` 清单；**每条都要回上下文判真假**，误报当场丢掉，不带着误报做修复。→ 判据：**扫描器出线索、模型判真假**——两者混用就会"修了一堆不存在的问题"。
- **★处置分三档：能自动改的改 / 视觉行为第三方先获批 / 判不动的留给人**：凡涉及观感、行为变化、第三方依赖的，先拿批准再动；报告结尾必须诚实列出仍需人工的部分。→ 判据：**"扫出来就改"在行为类问题上等于擅自改需求**。
- **★改完必须重扫、重测，用同一套指标对比**：修完再跑扫描器与量测，拿前后数字说话（如性能分、通过用例数），而不是"我觉得好了"。→ 判据：**没有复测的修复 = 未验证的修复**；同一指标前后对比才排除"修 A 坏 B"。
- **★扫描器要能脱开 agent 单独跑，并按严重度设退出码**：CI 里高危发现退出码 2 直接卡住；扫描器零依赖，换机器也能跑。→ 判据：**只能被人手动跑的检查，迟早不跑**。
- **★技能拆仓、按子目录安装，修一处即全端生效；目录仓每日校验条目仍可解析**：catalogue 仓只放索引，每个技能独立仓（`git-subdir` 源），避免"清单更新了但技能还是旧的"。→ 判据：**索引与实体同仓发布，必然出现版本错位**。
- **分工 + 提升层**：与 r1257C-2「声称两栏」重叠约 35%（那条管结论话术，本条管处置档位与复测闭环），与 r1258A-1「声称绑摘要」互补（那条管证据绑定，本条管修复证据）。独有增量 >55%。→ **提升层：工作流（侦察—扫描—分档—复测）/ 工具（零依赖扫描器 + 退出码）/ 可复用 Skill（审计闭环清单）**。
- 触发词：审计闭环、侦察量测扫描、逐条去误报、视觉行为第三方先批准、re-scan、exit 2、高危阈值、git-subdir、每日解析校验。

## r1259A-3 · 规则要"挣得"强制权：确定性失败阻断、模糊信号先告警，影子期实测假阳率（来源：Dify 官方博客·`dify.ai/blog/trust-is-a-feature-how-dify-is-governing-a-growing-plugin-ecosystem`（2026-12-12 r1259A 实拉，22,157 字符；逐串命中 `Deterministic failures should block; ambiguous signals should begin as warnings.` / `Shadow mode, measured false-positive rates, documented exceptions, and gradual tightening let a rule earn enforcement authority rather than receive it by enthusiasm.` / `Blocking findings stop publication when evidence crosses a defined line; warnings surface context that may be legitimate but still deserves review.` / `Conflating the two would either normalize dangerous packages or turn every unusual implementation into a small constitutional crisis.` / `Automation augments reviewers; it does not acquire judgment merely because the YAML is green.`）

- **★阻断与告警按"证据确定性"分，不按"严重度"分**：确定性失败（可复现、有明确判据）进阻断；模糊信号（可能合法）先进告警。→ 判据：**原文点名两种混淆的后果**——混一起要么把危险包正常化，要么把每个不常见实现都搞成一场小宪政危机。
- **★规则上线的四步挣权流程**：影子模式并行跑（不阻断只记录）→ 实测假阳率 → 文档化例外清单 → 渐进收紧为阻断。→ 判据：**"因为道理上该拦"就给阻断权，是把误伤直接转嫁给用户**；原文要求规则"earn enforcement authority rather than receive it by enthusiasm"。
- **★YAML 绿了不等于判过了**：自动化只补强评审，不获得判断力；阻断线要写成"证据跨过某条明确界线"而不是"看起来可疑"。→ 判据：**门禁脚本给出的是证据，结论仍要人/模型落**。
- **★落地到自己的检查脚本**：新加一条 lint/门禁规则时，先以告警态跑满一周并记下命中样本与假阳数，再把"零假阳且判据可复现"的子集提升为阻断；例外写成显式白名单条目带原因与到期复核。→ 判据：**没有假阳率数据的阻断规则，第一次误伤就会被整体关掉**。
- **分工 + 提升层**：与 r1258B-3（审计修复分档：侦察→量测→扫描→分档→重扫）重叠约 40%（那条给处置分档，本条给规则强制权的获取节奏与准入证据），独有增量 >55%。→ **提升层：工作流（规则准入四步）／可复用 Skill（阻断-告警分级判据表）**。触发词：blocking vs warning、确定性失败阻断、影子模式、实测假阳率、文档化例外、渐进收紧、earn enforcement authority。

## r1259C-1 · 批量操作按"路径记账"而不是按"请求成败"回滚：done 集合、断线不宣称、重启不续删（来源：GitHub·`KKKKhazix/khazix-skills`·`STATES.md`（SHA `85dd5a0139a56a0a878a998a5c27eb3e28d88672`，2026-12-12 r1259C 经 GitHub MCP 实拉）；逐串命中 `部分失败必须保留 done` / `不能只看 ok=false 就把全部路径都当没做过` / `缓存可能已重新生成，再次全量删除会处理用户上次操作后产生的数据` / `网络断线而未收到 done 时显示连接失败，不宣称已删` / `进程重启不会从旧页面自动续删` / `请求执行时禁用同一组的整组和单项按钮`）

- **★"部分失败"要保留已完成集合，而不是整批回滚**：一次批量删除的真相是「已做成的路径从后续请求移除，完成的项去掉删除按钮，未完成的仍可再次确认后处理」。→ 判据：**只看 `ok=false` 就把全部路径当没做，重试会把用户上次操作后新产生的数据再删一遍**——这是最容易造成真实数据损失的一类"安全"重试。
- **★没有收到终态证据就不能宣称完成**：断线未收到 `done` 时只能说"连接失败"，不能报"已删除"；要重新扫描才能确认磁盘事实；进程重启也不从旧页面自动续删。→ 判据：**"我发了请求"与"它执行了"是两件事**；不确定就停手而不是重放。
- **★执行期间必须封住重复入口**：同一组、单项按钮在请求执行时全部禁用，结果回来才恢复未完成项；否则批量未结束就从单项入口二次处理同一路径。→ 判据：**并发重复入口是"重复执行"的主要来源**，不是用户手滑。
- **分工 + 提升层**：既有条目重"部分成功要报告"（59 处），本条重**按路径记账的数据结构与三处具体禁令**（整批回滚、断线宣称、重启续删），重叠约 45%，独有增量 >50%。→ **提升层：工作流（破坏性批量操作）/ 可复用 Skill（幂等重试模板）**。触发词：done 集合、ok=false、部分失败、断线不宣称、重启不续删、重复入口禁用。

## r1259C-2 · 身份状态与业务状态是两个正交维度：安装是否成功不看"我是谁"，陈旧锁不等于无人执行（来源：同上，`KKKKhazix/khazix-skills`·`STATES.md`（SHA `85dd5a0139a56a0a878a998a5c27eb3e28d88672`，2026-12-12 r1259C 经 GitHub MCP 实拉）；逐串命中 `它不是登录凭据，身份失败不能改变包是否安装成功` / `主动退出优先于旧 ID；显式 --actor 才重新加入` / `多个旧目录身份冲突时不任意挑一个` / `锁冲突拒绝并行安装，不能把陈旧锁自动当成无人执行` / `强杀无法执行 trap 时需要根据已有目录核实，不自动覆盖残留`）

- **★把"身份"与"结果"拆成两条独立轴**：可选分析身份有三态（有身份 / 主动退出 / 未生成），且**身份不是凭据**——身份解析失败不影响"包是否装成功"这个结论；主动退出优先于残留旧 ID，只有显式 `--actor` 才重新加入，多份旧目录身份冲突时**不任意挑一个**。→ 判据：**把身份错误写成"安装失败"，会把一个可用状态误导成必须重装**；维度混淆比功能缺失更贵。
- **★锁只能证明"有人在跑"，不能证明"没人跑"**：锁冲突时拒绝并行安装是对的；但**陈旧锁不能被自动判定为"无人执行"**，要按已有目录核实；强杀导致 trap 无法执行时，同样按磁盘残留核实，不自动覆盖。→ 判据：**锁是"占位证据"不是"存活证据"**；靠锁判断进程死活，早晚误判。
- **★安装状态机要按阶段命名**：未开始 → 获锁 → 下载验签 → 暂存旧目录 → 激活 → 提交 → 清理；提交前任何失败由 EXIT trap 恢复旧目录与兼容链接，下载不完整/哈希不符**不得进入激活**。→ 判据：**状态名里带"验签/暂存/激活"才能定位回滚点**；只说"安装中/安装完成"无法决定回滚到哪。
- **分工 + 提升层**：既有 si-safety 条目多讲"权限/凭据分级"，本条讲**状态维度正交与锁语义**（陈旧锁 2 处提及但未系统化），重叠约 35%，独有增量 >60%。→ **提升层：模型（状态机建模）/ 工作流（安装与升级）/ 可复用 Skill（锁与恢复清单）**。触发词：身份≠凭据、actor-id 三态、陈旧锁、trap 恢复、验签后才激活、目录核实。

## r1260B-1 · 共享状态三处断点：KV 非原子、并发无序、队列有界（来源：Pipedream 官方文档 `https://pipedream.com/docs/workflows/data-management/data-stores`（103,807 字符）与 `https://pipedream.com/docs/workflows/building-workflows/settings/concurrency-and-throttling`（65,452 字符），2026-12-12 r1260B 实拉；逐串命中 `Data store operations are not atomic or transactional` / `limit access to a data store key to a` / `single workflow with a single worker` / `or use a service that supports atomic operations` / `no guarantee that they will execute in the order in which they were received` / `Up to 100 events will be queued per workflow` / `Any events that arrive once the queue is full will be dropped` / `Event Queue Full` / `To stop the queue from invoking your workflow, throttle workflow execution and set the limit to` / `Event queues are not currently supported for native workflow triggers (native HTTP, cron, SDK and email)`）\`

- **★存储层不给你事务**：键值存储的读写"不是原子、不是事务"，并发读改写会互相覆盖；官方给的唯一两条解法是**把某个 key 的访问限定到"单 workflow + 单 worker"**，或改用支持原子操作的外部服务。→ 判据：**"加锁"在无事务的 KV 上是假动作**——要么收敛并发到 1，要么换掉存储。
- **★并发度决定顺序是否成立**：不限制并发时事件并行执行，**到达顺序不保证**，同一行数据可能被两次写入互相覆盖；要串行有序必须把并发降到 1 个 worker。→ 判据：**"顺序"不是配置项而是并发度的推论**——并发 >1 就别在文档里承诺按序处理。
- **★队列有界，溢出即丢**：免费版每 workflow 最多缓 100 条，付费版可申请自定义上限；超出部分直接丢、报 `Event Queue Full` 并发错误邮件。**节流设 0 是"暂停但保留队列"**，不是清空。→ 判据：**"限速"和"容量"是两件事**——限速挡的是速率，容量决定丢不丢；排障先看队列水位再看速率。
- **★队列只对"事件源触发"存在**：native HTTP / cron / SDK / email 四类触发器没有事件队列。→ 判据：**同一套限流配置在不同触发方式下语义不同**——给 cron 工作流配"队列容量"是无效配置。
- **分工 + 提升层**：与既有并发/队列条目重叠约 45%，独有增量 >50%——本条把**存储非原子**、**顺序=并发推论**、**节流 0 的暂停语义**、**四类触发器无队列**绑成一套判据。→ **提升层：工作流（并发设计）／可复用 Skill（共享状态三断点检查表）。**
- 触发词：数据存储非原子、非事务、单 workflow 单 worker、并发不保序、Event Queue Full、队列容量 100、节流 0 暂停、native HTTP/cron/SDK/email 无队列。

## r1261A-1 · 批量导入的两阶段合同：全量预检、拒绝零写入、但没有回滚（来源：n8n 官方文档 `https://docs.n8n.io/build/manage-workflows/n8n-packages/how-import-works.md`（29,741 字符，2026-12-12 r1261A 实拉；逐串命中 `Check everything, then write` / `You get every problem at once` / `A refused import writes nothing` / `There's no rollback` / `tags → folders → credentials → data tables → workflows → variables → publish` / `leaves first` / `Workflows in a dependency cycle are published last` / `Credential IDs on nodes` / `The cached display name shown on a sub-workflow node isn't updated` / `Credentials owned by the target project` / `the most recently updated credential wins` / `A workflow using a placeholder credential is never published` / `older version keeps serving traffic` / `Only the schema travels` / `stops the import when a change is destructive and reports those changes`））
- **★先检查全部，再动手写**：导入先进入规划阶段——读包、推演每个实体的处置、收集所有"不能继续"的理由，再连同许可/权限/配额一起校验；全部通过才开始写。→ 判据：**预检要一次收齐所有问题**，不要"遇到第一个错就退出"，否则修一轮跑一轮。
- **★被拒的导入零写入，但这不等于原子性**：官方明说"没有回滚"——导入没有数据库事务，`writes nothing` 只覆盖它能预判的问题；写入过程中若连接断开等意外发生，已经写下的内容会留在实例上且没有清理。→ 判据：**把"预检通过"与"可回滚"分开承诺**——对用户只能说"可预测的冲突会在写之前全部拦下"，不能说"失败就当没发生"。
- **★问题要分类成"冲突"与"其余"**：任何 `-conflict` 类型、数据表 ID/名称冲突、tag 改名漂移或重名 → 整个响应 409；其余阻塞原因 → 422；混合时取 409。→ 判据：**HTTP 状态按"是否冲突型"聚合**，不要按第一条错误决定状态码。
- **★导入永不删除项目、数据表、tag**：只有 `--folder-conflict-policy=overwrite` 会移除工作流与文件夹，且默认是把工作流归档（可恢复），`hard-delete` 才连执行记录一起永久删。→ 判据：**"覆盖"的默认动作应是可恢复的归档**，永久删必须是显式选项。
- **分工 + 提升层**：与本库既有"变更前预检/备份"条目重叠约 30%，独有增量 >65%——本条给的是**全量问题一次返回**、**零写入≠事务**、**409/422 聚合规则**、**覆盖默认可恢复**。→ **提升层：工作流（导入/迁移预检）／可复用 Skill（变更准入检查表）。**
- 触发词：check everything then write、issues 一次返回、refused import writes nothing、no rollback、409/422、folder overwrite、hard-delete、导入归档。

## r1261A-2 · 写入顺序由依赖方向决定，发布在最后且叶子优先（来源：n8n 官方文档 `https://docs.n8n.io/build/manage-workflows/n8n-packages/how-import-works.md`（29,741 字符，2026-12-12 r1261A 实拉；逐串命中 `Check everything, then write` / `You get every problem at once` / `A refused import writes nothing` / `There's no rollback` / `tags → folders → credentials → data tables → workflows → variables → publish` / `leaves first` / `Workflows in a dependency cycle are published last` / `Credential IDs on nodes` / `The cached display name shown on a sub-workflow node isn't updated` / `Credentials owned by the target project` / `the most recently updated credential wins` / `A workflow using a placeholder credential is never published` / `older version keeps serving traffic` / `Only the schema travels` / `stops the import when a change is destructive and reports those changes`））
- **★固定写序：tags → folders → credentials → data tables → workflows → variables → publish**：tag 先写是因为"给工作流挂 tag"本身就是写工作流的一部分；变量最后写是因为**覆盖变量是唯一会改动既有数据的步骤**，而它之前的步骤都不读变量（`$vars` 在运行期按名解析，不在导入期）。→ 判据：**排序依据是"谁依赖谁"和"谁改既有数据"**，不是清单顺序或字母序。
- **★发布是独立的一遍，必须在所有项目写完之后**：因为工作流只有在它调用的东西都存在时才能发布；发布遍按子流程依赖图**从叶子往上**，**处在依赖环里的工作流最后发布**。→ 判据：**"创建"与"上线"分成两遍**——把 publish 混进写循环，就会出现"父比子先上线"的必然失败。
- **★项目包先建壳再逐个写、最后统一发布**：规划所有项目→整体校验→建项目壳→逐项目写入→一次发布。→ 判据：**多目标批量操作要先建容器再灌内容**，否则每个项目都要重复做一次全局校验。
- **分工 + 提升层**：与本库既有"依赖排序/拓扑发布"条目重叠约 35%，独有增量 >60%——本条给的是**变量为什么必须最后**（唯一改既有数据且运行期解析）、**发布遍叶子优先与环最后**、**项目壳先行**。→ **提升层：工作流（批量创建/发布编排）／可复用 Skill（依赖序清单）。**
- 触发词：write order、tags 先行、variables 最后、publish pass、leaves first、dependency cycle 最后、project shells。

## r1261C-2 · 运维型技能统一五段：Gather→Mutate→Repair→Prove→Report，Prove 不过不算成功（来源：OpenClaw 官方《Custodian skills》`https://docs.openclaw.ai/tools/custodian-skills`（242,591 字符，2026-12-12 r1261C 实拉；逐串命中 `uses the same five sections in this order` / `Mutate uses validated non-interactive writes, never a direct file edit` / `Only an explicitly approved repair uses` / `Prove exercises one live end-to-end outcome` / `A workflow never claims success without its Prove outcome` / `Lint exit code 1 means findings, not a failed diagnostic command` / `It is not a read-only substitute`））
- **★五段固定顺序**：Gather（读脱敏后的当前配置 + 查活状态）→ Mutate（用受校验的非交互写，**绝不直接编辑文件**；即 `config set` / `config patch` 或受策略允许的会话内动作）→ Repair（先 `doctor --lint` 诊断，**只有显式获批才 `doctor --fix --non-interactive`**）→ Prove（跑一次真实端到端结果）→ Report（改了什么、观察到什么、还剩什么）。→ 判据：**运维技能要有"证据段"**，没有 Prove 的技能只是脚本合集。
- **★没有 Prove 结果就不许宣布成功**：活证据拿不到时，报告必须写清确切阻塞点，而不是"应该没问题"。→ 判据：**成功断言必须挂在一个可复现的端到端观察上**；这条与本库 r336A"诊断只读、修复须批准"互补（那条管两动作分离，本条管五段顺序与证明闸门）。
- **★退出码语义要分清**：lint 退出码 1 表示"有发现"，不是"诊断命令失败"，读完报告继续跑后面的检查；普通 `doctor`（含 `--non-interactive`）也会改配置副本、迁状态，**不是只读替代**；只读诊断排除的是配置/服务修复与状态迁移，不含日志与缓存记账。→ 判据：**别把"非零退出"一律当失败，也别把 doctor 当只读工具**，否则要么漏检要么误改。
- **★密钥不进提示、日志、文件**：一律走 SecretRef / 凭据库；五段 playbook 同样适用这条硬规则。→ 判据：**运维脚本的输出里不允许出现明文凭据**，包括"调试时临时打印"。
- **分工 + 提升层**：与 r336A/r336B 重叠约 55%，独有增量 >45%——本条给的是**五段顺序**、**Prove 闸门与"失败要报阻塞点"**、**lint 退出码与 doctor 非只读**。→ **提升层：工作流（运维执行）／可复用 Skill（五段 playbook 模板）。**
- 触发词：five sections in this order、Gather/Mutate/Repair/Prove/Report、never a direct file edit、approved repair、doctor --lint、never claims success without Prove、lint exit 1、not a read-only substitute。

## r1289B-3 · 配置 API 是"全量替换 + 声明式优先"，不是补丁接口（来源：docs.n8n.io `changelog/readme.md` §Configure instance settings programmatically via REST API（2.31，2026-07-14），85,388 字符，2026-12-13 r1289B 实拉；逐串命中 `partial bodies are rejected with a 400` / `returns a 409 Conflict and leaves the values untouched` / `Scopes are fixed on a key when you create it` / `the read-only usage counts that GET returns are ignored on write`；全库 `partial bodies are rejected with a 400` 0 / `Scopes are fixed on a key` 0）

- **★写入语义是全量替换，部分体直接 400**：`PUT` 收的是**完整配置对象**，缺字段的请求被拒。→ 判据：**把配置 API 当 PATCH 用会静默改掉你没写的项**（或直接被拒）；脚本里必须先 `GET` 再改目标字段再整体 `PUT`，而不是拼一个"只含变动"的体。
- **★GET 结果可以直接回灌成 PUT 体**：GET 返回的只读计数**在写入时被忽略**。→ 判据：**"读-改-写"是官方支持的回路**，不必手工剥离只读字段；这也意味着任何"计数变了会不会写坏"的担心可以放下，但**业务字段漏写仍然会被 400 挡住**。
- **★声明式配置优先：env 管着的时候 API 返回 409 且不改值**：策略由环境变量管理时，写接口给 `409 Conflict` 并**保持原值**。→ 判据：**这是"声明式 vs 命令式"冲突的正确解**——不静默覆盖、也不假装成功；IaC 流水线里遇到 409 应视为"该层不归我管"，改去改 env 源，而不是重试。
- **★scope 固定签发时刻，老 key 不会长出新能力**：`Scopes are fixed on a key when you create it`，已有 key 不会获得新 scope，要新能力得**新签一把**。→ 判据：**权限扩容的正确动作是换钥匙，不是升级旧钥匙**；这也顺带解释了"同一个 key 一会儿能写一会儿 403"的现象不是抖动。
- **★API 写走的是和 UI 同一套校验**：原文强调"API 驱动的变更与在界面点保存完全等效"。→ 判据：**两条写路径必须共用校验**，否则 IaC 会造出"UI 不让你存、API 存进去了"的非法状态；反过来，用 API 复现 UI 报错是合法排障手段。
- **与既有"环境变量是唯一真源、模板要逐项 diff"条目分工**：那条管**变量清单与升级 diff**；本条管**写接口的替换/冲突/scope 语义**，重叠约 20%、独有增量 >75%。→ **提升层**：工具（配置 API 契约）/ 工作流（IaC 变更的安全写法：GET→改→PUT、409 不重试、换 key 扩容）。触发词：PUT 全量、partial bodies 400、read-only counts ignored、409 Conflict、env 优先、Scopes are fixed、新签 key、API 与 UI 同校验。

## r1290A-2 · 表单入口的身份只能来自会话，登录也不等于有权提交（来源：docs.n8n.io `integrations/builtin/core-nodes/n8n-nodes-base.formtrigger.md` §Authentication / Using n8n User Auth，15,387 字符，2026-12-13 r1290A 实拉；逐串命中 `Include User in Output` / `Require Workflow Execute Permission` / `receive a 401 response`；全库 `Include User in Output` 0 / `Require Workflow Execute Permission` 0）

- **★拒绝要发生在入口，不进入执行**：`Unauthenticated visitors loading the form are redirected to the n8n sign-in page`、`Unauthenticated form submissions receive a 401 response`。→ 判据：**未登录提交不该先跑一遍流程再判权限**——401 挡在门口，执行列表才不会被无效运行塞满。
- **★身份字段取自已认证账户，不取自填写内容**：默认把提交者的 `ID, email, first name, last name` 注入输出，`taken from their n8n account rather than from anything they typed`；于是 `Nobody can file a request under a colleague's name, and you don't need to ask for an email address at all`。→ 判据：**凡是"谁提交的"要落到后续动作里，就别再让用户填姓名/邮箱**——自报字段既能冒名又是脏数据源。
- **★身份默认进输出，想不留痕要主动关**：`Include User in Output` 关掉后这些字段不进执行数据。→ 判据：**"需要它是为了路由，不需要它是为了合规"**——内部请求流要身份、对外收集类表单要最小化留存，两件事分别配。
- **★登录 ≠ 有执行权，还需第二道开关**：`Require Workflow Execute Permission` 要求触发者对该工作流所在项目也有执行权限，`Users who are logged in but lack execute permission on the workflow can't submit the form`。→ 判据：**认证回答"你是谁"，授权回答"你能不能开这一单"**；只做前者，等于让任何同事都能触发别人的工作流（尤其配 end-user credentials 时每人用自己的账号跑）。
- **★多页表单全页生效**：鉴权覆盖 multi-page form 的每一页，不是只在第一页。→ 判据：**分步表单别把身份校验写在第 1 步的节点里**——后面几页可直连提交时就成了绕过口。
- **与既有条分工**：`si-safety-governance` 既有条管**身份映射与角色来源**、`wb-execute-discipline` 既有条管**执行前检查**；本条管**入口侧的身份获取方式与"认证/授权两开关"**，重叠约 35%、独有增量 >60%。→ **提升层**：工作流（入口鉴权）／可复用 Skill（表单入口三条：401 在门口、身份取自会话、执行权单开）。触发词：n8n User Auth、401、Include User in Output、Require Workflow Execute Permission、身份取自账户、冒名提交、end-user credentials。

## r1292C-3 · 软删除的正确形状：归档=取消发布、恢复回来仍需重新发布、永久删除必须经过归档（来源：n8n `changelog/readme.md` §Archive and restore agents（3.3，2026-11-17）＋§Control which nodes and credentials teams can use（3.4.1，2026-11-26），2026-12-13 r1292C 重拉；逐串命中 `returns unpublished` / `archive it first, then select Delete` / `A call to an archived sub-agent fails with an error asking you to restore it` / `shows exactly how many workflows and active workflows will be affected`；全库 上述四条均 0）

- **★归档做的是"下线"，不是"删除"**：归档会**取消发布**——断开渠道、停掉定时任务，但配置、版本、会话、执行日志、记忆、知识、渠道设置全部保留；列表默认隐藏，打开后**只读、不能发布也不能运行**。→ 判据：**"停用"与"销毁"必须是两个动作**；把停用做成删除，用户第一次手滑就不可恢复。
- **★恢复回来仍是"未发布"**：选 Unarchive 之后 `returns unpublished`，要再手动发布才会重新接上渠道与定时任务。→ 判据：**恢复只恢复数据、不恢复生效**；自动重新上线会让一个"我先关一下"的决定在某些时点自己复活。
- **★永久删除必须先归档**：`archive it first, then select Delete`——删除不是列表上的一个直接按钮，而是归档之后的第二步。→ 判据：**不可逆操作要隔一道"可逆的停顿"**；中间这一步给了最后一次看清对象的机会。
- **★删前先查依赖，因为引用不会跟着消失**：用被归档对象当子代理的组件**保留引用并显示 Archived 徽章**，调用会**明确报错要求先恢复**；所以归档一个 agent 之前先看谁依赖它。→ 判据：**软删除不能假装依赖不存在**；显式失败远好于静默返回空结果，前者能修，后者会污染下游数据。
- **★改"能不能用"之前先把影响面摆成数字**：限制某类节点/凭据时，若已有工作流依赖，弹窗列出**多少条工作流、多少条是活跃的**，再让人决定继续还是取消；限制后依赖它的工作流**不能被发布**、执行会失败，直到放开或从工作流里移除；节点与其触发器**分开控制**（可留触发器、限节点）；点任一行还能连带查看相关节点与凭据一起调整。→ 判据：**"改策略"也是一次可能破坏现状的变更**，先给数量、再给取消权，别让人用试错来发现代价。
- **★计数是快照，不是实时**：用量计数**每次进 tab 只加载一次**，页开久了要刷新才看到当前数字。→ 判据：**决策依赖的数字要标注采集时刻**；拿半小时前的计数做"影响 3 条还是 300 条"的判断，结论会偏得很自然。
- **与 `wb-execute-discipline` 既有「破坏性操作要二次确认」条分工**：那条管"要不要确认"；本条管**软删除的三段语义（下线/恢复/销毁）与依赖暴露**，重叠约 25%、独有增量 >65%。
- **提升层**：工作流（下线的三段式）／工具（归档/恢复/删除的状态机）／可复用 Skill（下线检查单：先查依赖 → 归档停用 → 恢复需重发布 → 删除必经归档 → 影响面先给数字与取消权）。触发词：archive、unarchive、returns unpublished、Archived badge、restricted node、active workflows、usage counts。

## r1293A-3 · 否决是终态、允许是空操作：钩子的否决不被后手覆盖，陈旧写入不许提交（来源：OpenClaw `concepts/agent-loop` §Hooks / §Queueing and concurrency 正文 37,016 字符，2026-12-13 r1293A 实拉；逐串命中 `{ block: false } is a no-op and does not clear a prior block` / `does not clear a prior cancel` / `A superseded run therefore cannot commit stale transcript data` / `Direct edits to settings.json take effect in a new or reset session`；全库 `does not clear a prior block` 0 / `cannot commit stale transcript data` 0 / `Take effect in a new or reset session` 0）

- **★否决是终态，允许是空操作**：`before_tool_call` 里 `{ block: true }` **终止**并停掉低优先级处理器；`{ block: false }` 是 **no-op，且不清除先前的 block**；`message_sending` 的 `{ cancel: true }` / `{ cancel: false }` 同构。→ 判据：**只要有一个守卫说不，后面的"可以"就不能把它洗白**；把"允许"写成"清除标志"，等于给后注册的插件开了一个一键放行口。
- **★要覆盖 CLI 与更新路径，就别用观察型钩子**：操作者自己的安装允许/告警/阻断决策要走 `security.installPolicy`，`before_install` 只看到**暂存后的安装物料**，管不到 CLI 安装与更新路径。→ 判据：**钩子的挂载点决定它管得着谁**；用错的钩子做安全决策，等于只锁了前门。
- **★陈旧写入用"写入者认领"挡住**：被准入的运行先记 durable `activeWriterRunId`，每次 append/rewrite 都带 `expectedWriterRunId`，同步提交事务**校验仍匹配**，所以被取代的运行**不能提交陈旧 transcript**。→ 判据：**并发下"我还在写"要能被证伪**；只靠顺序假设，慢的那次会把旧内容盖在新内容上。
- **★配置生效有边界，别用"我改了"当"已生效"**：embedded 的 global/plugin/project settings **每会话准备一次并跨回合复用**，只有配置/插件变更、工作区或 agent 目录变更、session reset 才刷新；**直接改 `settings.json` 只在新建或 reset 的会话生效**；auth 与模型运行时不在这个缓存里，逐回合重取。→ 判据：**缓存型配置要写明"下一次什么事件才生效"**；否则改完看不到变化，人会去改第二遍。
- **与 `wb-execute-discipline` 既有「破坏性操作二次确认」条分工**：那条管"要不要问人"；本条管**多个守卫之间的否决优先级、并发写入的认领、配置缓存失效点**，重叠约 20%、独有增量 >70%。
- **提升层**：工具（钩子决策语义）／工作流（并发写入与配置生效）／可复用 Skill（守卫链检查单：否决终态 → 钩子挂载点 → 写入认领 → 失效事件）。触发词：block: true、no-op、does not clear a prior block、cancel、installPolicy、activeWriterRunId、stale transcript、new or reset session。
