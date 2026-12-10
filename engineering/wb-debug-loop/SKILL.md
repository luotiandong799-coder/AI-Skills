---
name: wb-debug-loop
description: >-
  有纪律的排障循环（诊断 bug / 报错 / 性能回归的根因）。当出现报错、崩溃、白屏、500、失败、失败原因、找不到原因、查不出、定位、排查、排障、根因、复现、回归、性能变慢、卡顿、内存泄漏、
  超时、内存溢出、debug、troubleshooting、root cause、stack trace、崩溃日志、模型行为、幻觉、选型、补丁、修复验证、patch、变体、这算 bug 吗、加固算修复吗、
  兜底不是修复、重试掩盖、静默降级、缓解不是修复、改指令算修了吗、装了不生效、静默失败、幻影字段、声明但未写入。不适用：只是"该不该写这段代码"的取舍（走 wb-ponytail）、多步实现任务的规划与交付（走
  wb-spec-driven）、任务级"点名目标全量覆盖 / 失败换路攻坚"纪律（走 wb-execute-discipline）、卡住运行恢复、同标识嵌套事件开合计数、completion
  event replaced、stayed in Running、partial success 映射、NodeStart 优先级、僵尸运行、重放安全按操作分面、502 禁重放创建类、Retry-After
  不是重放许可、custom retry 重置耗尽预算、进程级共享态清理归属、cleanup 越界清 startup 态、concurrent invocations race、跳过非本职钩子、
  overlapping invocations 回归测试、过期注释 thread-local、失败汇总逐项带原因、理由与标记同检查器产出、validateProps 同源、不怪 schema
  接受的引用、每步 invalid 理由、误导性原因比没原因更贵、原因清单逐条可达、把读者引向没坏的东西、原因按目标形态裁剪、错误文案是契约、词面回归测试、按 ID watch 改名不触发、403
  不进 404 分支、TTL seconds*1000、absolute deletion date、valid date in the future、7-day minimum、alreadyDeleted、
  audience human、AI 孪生动作、消费者退出生产者仍跑、关闭要传播到下层流、shield 异步关闭、后台清理任务只跑在 leader 内存定时器。全量触发词与适用场景见正文末节「触发词与适用场景（全量）」
version: 1.429.0
agent_created: true
module: RI
modules: RI,TI
---

# wb-debug-loop（排障：按纪律走，不靠猜）

来源：mattpocock/skills 的 `diagnose` 技能（重现 → 最小化 → 假设 → 工具 → 修复 → 回归测试）+ 通用调试纪律。提纯为本地循环。

**核心判断：改不动的 bug，几乎都是"还没复现就先改了"。** 定位是证据工作，不是灵感工作。

> 正文预算管理：「数据钉定（input pinning）与局部执行（partial execution）：」（全文已零删减下沉 references/knowledge-base.md §下沉·数据钉定（input pinning）与局部执行（partial execution）：）
> 正文预算管理：「读侧先行的灰度升级律；原文已下沉 references/knowledge-base.m」（全文已零删减下沉 references/knowledge-base.md §下沉·读侧先行的灰度升级律；原文已下沉 references/knowledge-base.m）
## 守卫读不懂载荷时须「阻塞」而非「跳过」：序列化失败属 fail-closed 于工具门，跳过等于默认放行（全文见 references/knowledge-base.md §下沉·守卫读不懂载荷；触发词：守卫读不懂阻塞、序列化失败阻塞、PreToolUse 跳过改阻塞、v2.1.288）

## 为「不丢数据」而加的持久化兜底层，在多进程共享时会自己变成丢数据源；显式配置会取消平台自动保护并把唯一性责任转移给编排方（全文见 references/knowledge-base.md §下沉·多进程共享事件日志；触发词：多进程共享日志、并发追加损坏、兜底层自伤、唯一性归编排方）

## r1212A-1 · 安装失败先分五阶段再修：命令→取包→构建→写入→加载；四件证据同框，构建授权只给到包（全文见 references/knowledge-base.md §r1212A-1；触发词：Do not reinstall yet、五个安装阶段、allowBuilds、装完但列表没有、profile 装错、safe repair record）

## 触发词与适用场景（全量）

有纪律的排障循环（诊断 bug / 报错 / 性能回归的根因）。当出现报错、崩溃、白屏、500、失败、失败原因、找不到原因、查不出、定位、排查、排障、根因、复现、回归、性能变慢、卡顿、内存泄漏、超时、内存溢出、debug、troubleshooting、root cause、stack trace、崩溃日志、模型行为、幻觉、选型、补丁、修复验证、patch、变体、这算 bug 吗、加固算修复吗、兜底不是修复、重试掩盖、静默降级、缓解不是修复、改指令算修了吗、装了不生效、静默失败、幻影字段、声明但未写入。不适用：只是"该不该写这段代码"的取舍（走 wb-ponytail）、多步实现任务的规划与交付（走 wb-spec-driven）、任务级"点名目标全量覆盖 / 失败换路攻坚"纪律（走 wb-execute-discipline）、卡住运行恢复、同标识嵌套事件开合计数、completion event replaced、stayed in Running、partial success 映射、NodeStart 优先级、僵尸运行、重放安全按操作分面、502 禁重放创建类、Retry-After 不是重放许可、custom retry 重置耗尽预算、进程级共享态清理归属、cleanup 越界清 startup 态、concurrent invocations race、跳过非本职钩子、overlapping invocations 回归测试、过期注释 thread-local、失败汇总逐项带原因、理由与标记同检查器产出、validateProps 同源、不怪 schema 接受的引用、每步 invalid 理由、误导性原因比没原因更贵、原因清单逐条可达、把读者引向没坏的东西、原因按目标形态裁剪、错误文案是契约、词面回归测试、按 ID watch 改名不触发、403 不进 404 分支、TTL seconds*1000、absolute deletion date、valid date in the future、7-day minimum、alreadyDeleted、audience human、AI 孪生动作、消费者退出生产者仍跑、关闭要传播到下层流、shield 异步关闭、后台清理任务只跑在 leader 内存定时器、durable system task、跨进程取消、幽灵取消、调度冲突三档、控制台缓冲上限、8MiB 淘汰、64KiB 截断、跨域 iframe 日志、console --json、console --clear、对话框自动接受、confirm 需显式、no-auto-dialog、dialog warning

## r1214B-3 · 修错组件比改措辞重要：先定位 knowledge / instructions / skill / tools / permissions 哪一层，再发布重测（来源：Dify《AI agent lifecycle management》`dify.ai/blog/ai-agent-lifecycle-management` 111,209B / 11,064 字，2026-12-10 r1214B 独立实拉；逐串命中 `identify the affected requests and the source of the problem` / `Update the relevant knowledge, instructions, or tool, then retest before publishing` / `A run that completes without an error may still give the wrong answer or take an unhelpful step` / `revise its prompt, skill, knowledge, or tools`）

- **报错消失不等于修好**：原文 `A run that completes without an error may still give the wrong answer or take an unhelpful step`；先按计划期定的验收标准核对“代表性结果”，再谈修复。
- **先定位“哪个组件造成了这个行为”**：同一症状可能来自知识过期、指令含糊、技能边界、工具返回错、权限过大五类；原文要求 `identify the affected requests and the source of the problem`，再 `Update the relevant knowledge, instructions, or tool, then retest before publishing`。判据：**不许把所有坏行为都归因成“prompt 不够好”**——改错层会让问题换个地方复发。
- **修复要按组件改，不按措辞改**：Dify 给的动作面是 `revise its prompt, skill, knowledge, or tools`，并在 Preview 里看草稿、再发布新版本；发布前必须重测同一批代表性用例。
- **有时最优解是收窄而不是加强**：原文 `Sometimes the best improvement is to narrow the agent's scope or hand more requests to a person.` 判据：**当失败集中在超出能力边界的请求上，缩范围比加提示更可靠**。
- **与既有“修因不修症 / 四层上下文”的分工**：那些条管“别用兜底掩盖”和“上下文的哪一层变了”；本条管**行为组件的归属判定与发布前重测**，重叠约 40%，独有增量 >60%。
- **提升层**：工作流（缺陷分诊到组件）/ 可复用 Skill（五组件分诊表+发布前重测清单）。触发词：source of the problem、knowledge/instructions/skill/tools/permissions、no error but wrong answer、retest before publishing、narrow scope or hand to human。

> 学习轮/来源条目共 208 节，原文已整段下沉 `references/knowledge-base.md`（按 `rXXXX` 或关键词检索）；正文只保留常驻操作手册。
