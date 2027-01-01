---
name: wb-execute-discipline
description: 约束多目标批处理的零省略执行与失败攻坚：逐项实跑禁静默跳过，失败换路径，≥2 次必先根因诊断。适用：用户点名一批站点/文件/清单要求「全部完成」或遇超时被拦报错。不适用：简单单步问答或常规需求澄清（转 wb-spec-driven）。
version: 1.562.17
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
## 二、失败持续攻坚（原则二）（全文见 references/knowledge-base.md）
## 二·五、失败处理是独立构件，不是散落的 try/catch（全文见 references/knowledge-base.md）
## 二·六、限流要预防，不要只靠重试；循环必须有显式终止条件（全文见 references/knowledge-base.md）
## 二·七、缺信息要"结构化索取"，不要猜也不要直接失败（全文见 references/knowledge-base.md）
## 二·八、检查工具要支持"连一次、查一项、退出"（全文见 references/knowledge-base.md）
## 三、失败 ≥2 次必根因诊断（原则三）（全文见 references/knowledge-base.md）
## 与相邻技能的分工（防抢触发）（全文见 references/knowledge-base.md）
  - 预检闸门：开工大批量/高额评测类任务前，先过 engineering/wb-preflight-gate 双闸（目标数学天花板预检+最小真跑冒烟）；与该技能 §三十四 「批量评测先算运行边界」同序启用。
## 反模式（全文见 references/knowledge-base.md）
## 知识索引（正文只留纪律原则；学习轮产出全部下沉 references/knowledge-ba）（全文见 references/knowledge-base.md）
## 下沉批次 3（组件与版本治理：breaking 更新先快照后更新 + 发布显式动作+敏感审查门 … 动态编排与并发规模：Claude 决定结构（生成编排程序而非硬编码）+ 1000，共 40 节，KB-only）（全文见 references/knowledge-base.md）
## 下沉批次 8（思考预算调优方法与硬边界：最小预算起步增量上调 / 预算是目标不是严格上限 /  … 提示词回归测试套件与度量：基线-变更-重跑-对比 / 5pp 与 10pp 阈值，共 40 节，KB-only）（全文见 references/knowledge-base.md）
## 下沉批次 12（五错误处理指令选择矩阵：Skip/Retry/Resume/Commit/Rol … 工具错误的分类治理与降级链：技术错误系统重试 vs 逻辑错误回馈 LLM · 错，共 40 节，KB-only）（全文见 references/knowledge-base.md）
## 下沉批次 13（工具化 scenario 与工作流即工具：on demand+输入输出契约 ·  … 检索质量先测后调：golden set 30-50 问 · Hit Rate+f，共 40 节，KB-only）（全文见 references/knowledge-base.md）
## 下沉批次 14（r1244B-2 三会话验收分离：命令级 DoD / 规则只读 / 两次失败停机，共 1 节，KB-only）（全文见 references/knowledge-base.md）
## 下沉批次 15（r1245B-1 审批三段 / r1247B-3 结构化审批控件 / 异步工具结果晚到，共 3 节，KB-only）（全文见 references/knowledge-base.md）
## 下沉批次 16（r1211C-2 授权续期与自动轮换不是同一事件 … r1261C-2 运维型技能五段 Gather→Mutate→Repair→Prove→Report + 共 0 节，KB-only）（全文见 references/knowledge-base.md）
## 十二、常驻 Agent 的入口必须唯一（全文见 references/knowledge-base.md）
## 十三、Webhook 是唤醒信号，不是持久日志（全文见 references/knowledge-base.md）
## 十四、五个外围原语与托管/自建责任表（全文见 references/knowledge-base.md）
## 十五、定时器分两类，到期由 scheduler 转成 inbox 事件（全文见 references/knowledge-base.md）
## 十六、托管定时的精度不是分钟级（全文见 references/knowledge-base.md）
## 十七、代码节点必须有独立进程边界（全文见 references/knowledge-base.md）
## 十八、执行用户代码的容器要做四层最小化（全文见 references/knowledge-base.md）
## 十九、发布与导入的状态语义要按“数据库事实”读（全文见 references/knowledge-base.md）
## 二十、源码管理的权限不对称：能推不等于能拉（全文见 references/knowledge-base.md）
## 二十一、拉取时自动发布有三档，且从不是无条件（全文见 references/knowledge-base.md）
## 二十二、数据表只同步结构，删列会连数据一起不可逆删除（全文见 references/knowledge-base.md）
## 二十三、安全审计是五类风险面清单，不是漏洞扫描（全文见 references/knowledge-base.md）
## 二十四、高风险节点是“能在宿主上取并跑任意代码”的官方内置节点（全文见 references/knowledge-base.md）
## 二十五、实例面三查：未受保护 webhook、缺失安全设置、版本过期（全文见 references/knowledge-base.md）
## 二十六、执行数据修剪是两阶段软删，且有明确豁免集（全文见 references/knowledge-base.md）
## 二十七、二进制存储先选模式，再谈修剪：跨模式会留下孤儿（全文见 references/knowledge-base.md）
## 二十八、并发控制只管生产执行，队列里的不能重试（全文见 references/knowledge-base.md）
## 二十九、“Paused”只认平台挂起原语，原生 sleep 仍算 Executing（全文见 references/knowledge-base.md）
## 三十、Git 项目的一次合并是多资源部署，且平台不强制评审（全文见 references/knowledge-base.md）
## 三十一、批量重放按原始执行顺序串行，先重放再删（全文见 references/knowledge-base.md）
## 三十二、Gateway 的状态目录只能有一个主进程，等待有明确上限（全文见 references/knowledge-base.md）
## 三十三、重启恢复必须沿用原发起者的权限，不能“换个人继续”（全文见 references/knowledge-base.md）
## 三十四、批量评测先算运行边界：上限、超时、相同失败熔断与并发是四道闸（r1200A-3） · （全文已下沉至 references/knowledge-base.md 同名小节，r1200A-3）
## 三十五、Webhook 入口的接受契约：先落库再返回 202，同秒同体只算一次，拒绝不进事件史（全文见 references/knowledge-base.md）
## 三十九、自主循环的下一步由“可数状态”决定，不花模型调用做调度 · （全文已下沉 references/knowledge-base.md 同名小节）
## 四十、交互式命令要养在持久终端里，靠提示符检测接话（全文见 references/knowledge-base.md）
## 四十一、先做“带查询的站点地图”，只抓相关候选，不盲爬全站（全文见 references/knowledge-base.md）
## 四十二、测试运行要“收回复但不外发”，且比正常执行多一道权限（全文见 references/knowledge-base.md）
## 四十三、执行是三档不是两档：模拟只验连通、试运行默认不产生外部副作用、正式才记账（全文见 references/knowledge-base.md）
## 四十四、非安全型钩子失败必须“开放”：写一行错日志、给宿主 allow，别把主流程卡死（全文见 references/knowledge-base.md）
## 工作流本身就是文档：只重跑坏掉那步，回放旧 run 或 mock 数据（全文见 references/knowledge-base.md）
## 删掉验证仪式：只在完成点按明确标准验收，具体失败回传、限制重试（全文见 references/knowledge-base.md）
## 资源信号要真实：预算按任务量给足，用 effort 控深度，不堆 boosters（全文见 references/knowledge-base.md）
## 强制子代理是反模式：单 agent + skills 常胜预定义专家团，按上下文需要分工（全文见 references/knowledge-base.md）
## 审批摘要可截断但不可成为决策依据；交付链分“没发出 / 等回复 / 已答复”（全文见 references/knowledge-base.md）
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
## r1465A-1 · 工具调用成功不等于任务完成：证据—计划—结果三契约（全文见 references/knowledge-base.md）
## r1468A-2 · 命中不等于该用：注入前先估增益与下行风险，最多插一条（全文见 references/knowledge-base.md）
## r1469A-3 · 进度状态一致性：每步问三句（全文见 references/knowledge-base.md）
## r1472B-3 · （全文已下沉至 references/knowledge-base.md 同名小节，r1474B 预算下沉）
## r1474B-3 · 跨机器执行：每个端点一条闭环，退出码不算验收（全文见 references/knowledge-base.md）
## r1476B-3 · 工具调用的两种病：单次"笨拙调用"与跨多步"绕路"；治法是在发出前盯调用（全文见 references/knowledge-base.md）
## r1478B-1 · 「规格满意化」：它放弃了一个达标的方案，理由是它自己认可的（全文见 `references/r1478B-1_规格满意化自曝与逐条对照.md`，零丢失）；★交付前固定一问："我有没有放弃过某个满足要求的选项？为什么？"——只报一次，不辩论。来源 arXiv 2611.16289《Eliciting and Mitigating Specification Satisficing in Coding Agents》；判重 `specification satisficing`/`规格满意化` 全库 0；提升层 工作流／可复用 Skill。
## r1484C-1 · 过度工程的量化口径：中位补丁是参考解的 0.67–8.20 倍（全文见 references/knowledge-base.md）
## r1488C-1 · 批量/破坏性操作走"计划—校验—执行"三段：中间计划先对着"源真相"校验（全文见 references/knowledge-base.md）
## r1490A-2 · （全文已下沉 references/knowledge-base.md 同名小节）
## r1493B-1 · 校验失败只修被点名的那一次调用：局部修复用 Best-of-N（全文见 references/knowledge-base.md）
## r1493C-1 · （全文已下沉 references/knowledge-base.md 同名小节）
## r1494A-1 · "传输出事了"不等于"任务成功了"：完成状态要看显式 success（全文见 references/knowledge-base.md）
## r1495B-1 · 前台预算是"交棒线"不是"执行截止"：超时把仍在跑的调用转后台（全文见 references/knowledge-base.md）
## r1498A-1 · 派生值前先声明基准并确认，基准未定结果不算数（全文见 `references/knowledge-base.md` §r1498A-1，本行仅留路由）
## r1499A-2 · 验证要有硬预算，被委托者的产物只能"整体重跑作者"来修（全文见 references/knowledge-base.md）
## r1501C-1 · 把「目标」存成线程级状态而非一句消息，并让评估器只放行一类阻断（全文见 references/knowledge-base.md）
## r1568B-1 · 副作用动作靠"自选幂等键"防重复：结果不明用同一个键重发，绝不换新键重试（全文见 `references/knowledge-base.md` §r1568B-1，本行仅留路径）
## r1569A-1 · 预检结果不等于写入授权：侦察与执行必须同一套过滤器与上限（全文见 `references/knowledge-base.md` §r1569A-1，本行仅留路径）

## r1569B-3 · 查表失败不等于「没有这项」：失败要保持挂起可重试，绝不用空集顶替或替用户做审批动作（全文见 `references/knowledge-base.md` §r1569B-3，本行仅留路径）
## r1573B-4 · 停止权跟"人 + 会话访问权"不跟设备；一次停止要覆盖在跑、排队与后续跟进（全文见 `references/knowledge-base.md` §r1573B-4，本行仅留路径）
## §r1574B-2 · 跑外来任务前先隔离"个人配置面"：不加载（全文见 references/knowledge-base.md）
## r1580C-5 多值输入按参数边界分开传，不要拼成一条（全文见 references/knowledge-base.md）
## r1582A-2 · 失败分类补第四类“依赖未就绪”：不消耗重试预算、可无限挂起、由外部事件唤醒（来源：docs.openclaw.ai/releases/2026.12.17.md（同上）；逐串命中 `Preserves retries for queued WhatsApp messages when the only obstacle is an account that hasn’t connected yet` / `Messages can stay pending indefinitely` / `The first send still reports the missing connection` / `Recovery waits 30 seconds before trying again unless the account reconnects sooner` / `Other send failures still use attempts` / `45-attempt limit` / [#218858]；全文见 `references/knowledge-base.md` §r1582A-2，本行仅留路由）
## r1583B-2 · 两处凭据冲突必须失败退出，不得静默择一：审计看到的和你以为用的不是同一个（来源：docs.openclaw.ai/releases/2026.12.11（Installation and Onboarding 段，secret reference mode 冲突条）；逐串命中 `differs from its environment variable`／`secret reference mode`／`silently using`；全文见 references/knowledge-base.md §r1583B-2，本行仅留路由）
## r1584A-1 · 租约冲突要按“是不是自己这条链”分流：等自家的维护结束，立刻拒别家的（来源：docs.openclaw.ai/releases/2026.12.8（Updates and Maintenance 段，50,218 B / 4,503 词，2026-12-24 r1584A 实拉）；逐串命中 `startup database maintenance lease`／`waits through its own Gateway`／`refusing competing updates`；全文见 references/knowledge-base.md §r1584A-1，本行仅留路由）
## r1584B-1 · 长命令不要靠“再跑一遍”等结果：两分钟后拿句柄去取，不重发命令（来源：docs.openclaw.ai/releases/2026.12.13（Other Bug Fixes 段，quiet 命令句柄条，42,000 B / 3,404 词，2026-12-24 r1584B 实拉）；逐串命中 `quiet commands without a process deadline`／`callers waiting for results get a handle after two minutes`／`instead of running the command again`；全文见 references/knowledge-base.md §r1584B-1，本行仅留路由）
## r1585B-1 · 启动路径不许全量实体化大集合：首屏与全量解耦，否则内存峰值与超时一起来（全文见 references/knowledge-base.md）
## r1617A-3 · 发 turn 前先等挂起写入 flush：失败阻断提交可重试，25（全文见 references/knowledge-base.md）
## 2027-01-01 · 需求对齐三档缩放：整条改动装得进一条消息时改动本身就是设计（无设计文档、无计划），单文件小工具+显然默认直接建；同批 git 安全线：spec 按路径提交、main 上先开分支、删 worktree 前先问未提交文件（全文见 references/2027-01-01_需求对齐三档缩放_superpowers_v7.1.0.md）
