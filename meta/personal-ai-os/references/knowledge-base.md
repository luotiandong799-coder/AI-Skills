# personal-ai-os 知识库（references/knowledge-base.md）

> 2026-09-28 瘦身：SKILL.md 保持 ≤500 行，以下内容自正文下沉，信息零删减。
- §A = 原 §二十四～§三十三（信源生态与项目处置）
- §B = 原附录 C（部署状态实测）
- §C = 原附录 D 自查清单

---

# §A 原 §二十四～§三十三

## 二十四、GitHub 生态处理原则

GitHub 是**能力资源池，不是安装清单**。必须：
```
搜索 → 验证 → 分类 → 去重 → 安全审查 → 判断价值 → 决定安装/候选/学习/排除
→ 安装 → 配置 → 测试 → 验证 → 清理安装垃圾 → 记录
```
**不得机械安装。**（有疑问或不确定项目是什么 → 直接去 GitHub 搜。）

---

## 二十五、项目验证条件

每个候选项目至少检查：是否真正支持 WorkBuddy / 当前版本兼容性 / Windows 兼容性 / License / 维护情况 / 依赖 / 安装方式 / 安装脚本 / 所需权限 / 数据访问范围 / 是否重复 / 是否值得长期维护 / 是否有替代方案。
注意：**"支持 WorkBuddy"不等于腾讯官方项目。**

---

## 二十六、项目五级分类

- **A. 核心底座**：直接增强 Personal AI OS 核心能力 → 优先验证和安装。
- **B. 增强组件**：明显有价值但非绝对必要 → 验证后安装。
- **C. 按需 Skill**：只有实际任务需要时安装。
- **D. 学习资料**：学习其方法，不安装运行组件。
- **E. 淘汰 / 排除**：重复 / 过时 / 不兼容 / 安全风险 / 维护差 / 无实际价值 / 与 Personal AI OS 无关。

---

## 二十七、Skill / 能力管理

重点检查：WorkBuddy Skill Atlas / WorkBuddy Skill Hub / skill-manager / Skills Constitution / SkillCorpus / Skill Flow / oh-my-workbuddy / WG Skills / WorkBuddy Skills Collection / WorkBuddy AI Agent Skills Collection。
原则：**不同时长期运行多个解决同一问题的 Skill 管理器。** 最终选择：**一个主 Skill 管理系统 + 一个资源索引 / 备用方案。**

---

## 二十八、PC / Environment

重点检查：SOIA Open Env Skills / Windows 环境管理 / Runtime 管理 / Python·Node·Git / 网络诊断 / 存储清理 / 软件环境检查 / 安装验证。
采用：**检测 → 分析 → 修复 → 验证 → 清理残留**。
禁止：一键优化 / 注册表清理器 / 来源不明系统加速器。

---

## 二十九、Knowledge / Memory

重点检查：WorkBuddy Wiki / WorkBuddy Obsidian Plugin / Local Markdown Memory / Five-layer Memory System / llm-wiki Skill / Personal User Manual / AGENTS·Context 类系统。
长期知识必须 有价值 / 可维护 / 可修改 / 可删除 / 可审计。不要无限积累聊天噪音。
同类知识：**更新旧知识，而不是无限新建重复知识。**

---

## 三十、Harness / Agent 执行能力

重点检查：WorkBuddy Harness / WorkBuddy Harness Bluebook / WorkBuddy Runbook / LazyBuddy / Better Harness / Comet / Session Fork。
属于执行增强层，**不要全部安装**。相同能力只保留：更稳定、更安全、更兼容、更简单、更有效的方案。

---

## 三十一、Evaluation

重点使用：WorkBuddy Bench / 实际任务测试 / Baseline 对比。
安装前记录"原来的能力"，安装后比较"新的能力"，比较：成功率 / 稳定性 / 时间 / 错误率 / 人工介入 / 工具调用次数 / 资源消耗。
**如果没有实际提升 → 不保留。** Benchmark 后自动清理测试垃圾。

---

## 三十二、AI Learning

重点检查：AI 10x Learning / WorkBuddyGuide / WorkBuddy Starter / WorkBuddy Efficiency Training Course / Agent Learning Guide / Skill Onboarding / ZZZ Plain-language AI Guide / WorkBuddy Harness Bluebook。
学习必须尽量转化成：**知识 → 方法 → Skill → Workflow → 实际应用 → 验证**。

---

## 三十三、专业 Skill 资源池（按需使用，不要全部预装）

Public Agent Suite / SenseNova Skills / WG Skills / Frank Presales Skills / MOSS Skills / Ray Skills / MCK PPT Design Skill / Zotero MCP WorkBuddy Guide / 1688 Product Reader / Ecommerce Detail-page Planner / WorkBuddy WeChat Publisher / Travel Planner / Voice Refine Skill / Time Rhythm Planner。

---

# §B 原附录 C

# 附录 C：当前部署状态（2026-09-20 实测复验）

> 复验方式：每个连接器**真机发一次实际调用**，非"看开关是否打开"。

| 连接器 | 状态 | 实测证据 |
|---|---|---|
| windows-mcp | ✅ 端到端通过 | 截图 / `DisplayInventory`(2560×1600@144dpi) / UI 树 / 剪贴板读写 / 开应用 / 点击 全部成功；完整链路＝开记事本→`Clipboard set`→`ctrl+v`→截图确认文字→点"不保存"→进程已退出 |
| playwright | ✅ 端到端通过 | 导航 `example.com` 与**必应新闻动态页**并抽取可访问性树；headless Edge 带登录态（页面显示已登录账号） |
| filesystem | ✅ 通过（含越权拒绝） | 白名单 `ph_zjq75qqlgt59` + `ph_zjq75qqlgt59\skills`；实测读 `C:\Windows\win.ini` 返回 `Access denied - path outside allowed directories` |
| desktop-commander | ✅ 通过（只读） | 代理白名单 13 个只读工具（`read_file`/`list_directory`/`list_processes`…），显式拒绝 13 个写/高危工具（`write_file`/`edit_block`/`start_process`…）；实测 `get_config`（v0.2.51）+ `list_processes`（400+ 进程） |
| GitHub | ✅ connected | `get_me` → `ph_zdy95o0hm1bz` |
| agent-mail | ✅ connected | `GetMe` 可取别名（已隐去），日发额度 50 封 |
| sheetagent | ⚠️ 需前置 | 服务存活，但未打开工作簿时返回 `MCP error -32603: No workbook open`（属正常前置缺失，非故障） |
| genie-baas（云服务） | ⚠️ 无目标 | 需 `applicationId`（取自 `.workbuddy/applications.yaml`）；当前工作区无该文件 → 无应用可查 |
| weixinpay | ⚠️ 绑定报错 | 服务有响应，但绑定流程返回"无法绑定微信支付AI专属卡：遇到了一些问题，请稍后重试" |

**已知坑（勿重复踩）**
- Windows MCP 启动参数必须带 `serve` 子命令。
- **`App` 的 `mode: "launch"` 按开始菜单名检索会失败**（2026-09-20 实测：`name: "notepad"` → `Notepad not found in start menu`）→ 改用 `mode: "launch_executable"` + `executable` 绝对路径（如 `C:\Windows\System32\notepad.exe`）。
- **`Click` / `Type` 的 `label` 只吃 Snapshot 返回的整数 id，不吃文字**；按坐标点击用 Snapshot 给出的**屏幕坐标**最稳（Screenshot 的图内像素需乘 `Screenshot Coordinate Scale`，实测 1.481481）。
- 中文输入不走 `Type`（SendKeys 不支持非 ASCII）：先 `Clipboard`（`mode: set`）→ `Shortcut ctrl+v`。
- `Type` 工具 `loc` 必填（坐标或元素标签），只给 `text` 会报 `Either loc or label must be provided`。
- 新 Notepad 另存为必须给绝对路径，否则提示"你不能保存到此电脑"。
- **windows-mcp 限制代理的已知边界**：`Registry` 整项移除、`FileSystem` 的 write/delete/move 拦截，但 **`PowerShell` 工具可执行任意命令，代理拦不住** → 真正兜底仍是系统权限 + 人工确认（勿把它当强隔离）。
- Windows MCP 服务常驻会占住 stdin，长任务建议分阶段重连，不要一个会话连打几十个动作。
- PowerShell 工具调用结束时会清理未跑完的子进程，导致 uv 下载中断留陈旧 `.lock`。
- **清理纪律**：UI 自动化测试收尾必须查残留——2026-09-20 复验时在 `D:\` 根发现上次测试遗留的 `Windows MCP 测试成功.txt`，已清。

---

# §C 原附录 D 自查清单

# 附录 D：路由自查（每次使用本技能前过一遍）

- [ ] 我这次要做的事，属于九大模块中哪个？要动的是 Skill / MCP / 电脑 / 知识 / 评估？
- [ ] 该模块的**首选能力**我加载了吗（不是凭记忆复述）？
- [ ] 是否在重复实现已有能力？→ 是则停下改走路由。
- [ ] 前置检查（目标/状态/能力/风险/资源/冲突）过一遍了吗？
- [ ] 属于 L0 / L1 / L2 哪级？L2 必须先取得明确确认。
- [ ] 是否触发停止条件（目标完成/副作用/风险升级/验证失败/连续失败/状态未知/资源异常/数据风险/权限不足/工具不可靠）？
- [ ] 收尾：清理临时文件·无用缓存·安装测试残留 + 检查残留进程/目录 + 记录 + 判断是否需优化？

# §E 补充下沉（同轮）

## 三十五、自动优化与淘汰

Personal AI OS 不允许无限膨胀。定期审查 Skill / MCP / Workflow / Expert / Harness / Connector / Memory / 本地工具 / 缓存 / 临时目录 / 下载残留。
处理结果：**保留**（高频·有价值·稳定·安全）/ **降级**（低频但偶尔需要 → 保留但不默认加载）/ **替换**（新旧测试 → 新方案通过 → 停用旧方案 → 清理旧残留）/ **删除**（重复·长期不用·已失效·不兼容·停维护·权限过大·安全风险·依赖过重·实际无提升·已被原生或更稳定方案替代）。
删除前保留必要回滚信息。

---

# §E 补充下沉（同轮）

## 三十九、跨 Agent 项目规则

跨 Agent 项目不是一律排除。只有同时满足：明确支持 WorkBuddy / 能独立运行 / 不依赖其他 Agent 才能工作 / 真正增强 WorkBuddy / 安全 / 稳定 / 没有更简单的原生方案 → 才进入候选；否则排除。

---

# §E 补充下沉（同轮）

## 四十、本地能力索引

持续维护能力索引（结构见 §一 九大模块），每个组件记录：
名称 / GitHub 地址 / 类型 / 功能 / WorkBuddy 兼容性 / Windows 兼容性 / License / 权限 / 依赖 / 当前版本 / 安装时间 / 使用频率 / 测试结果 / 是否重复 / 是否启用 / 是否值得保留 / 替代项目 / 回滚方式 / 清理方式。
（索引文件落 `ph_zjq75qqlgt59\yt\outputs\<日期>_PersonalAIOS能力索引\`。）

---

# §E 补充下沉（同轮）

## 四十一、AI Intelligence Radar

持续关注：新模型 / 新 Agent / 新 Skill / 新 MCP / 新 Harness / Computer Use / AI Computer / AI OS / Windows Agent / 浏览器 Agent / Automation / 开源项目 / AI 工具 / 商业机会 / 新职业方向。
发现更优方案：**对比 → 验证 → 测试 → 决策 → 替换 → 清理旧方案。** 不要因为"新"就直接安装。

---


## §一~五 总体架构·Computer Agent·任务生命周期·Preflight·状态与回滚点（2026-10-03 r408C 自 SKILL.md 下沉）
## 一、总体架构（持续建设九大模块）

| # | 模块 | 职责 |
|---|---|---|
| 1 | **Computer Agent** | 真正操作电脑：Windows / 浏览器 / 微信 / Office / 音乐软件 / 普通 Windows 软件 / 文件 / 下载上传 / 网页 / UI / 应用间信息传递 |
| 2 | **AI Learning** | AI / LLM / Agent / MCP / Skill / Harness / Computer Use / Automation / 开源生态 / 实践学习 |
| 3 | **PC Maintenance** | Windows / 软件 / Python·Node·Git 运行环境 / 网络 / 存储 / 性能 / 安全 / AI 环境 / 临时文件 / 垃圾 / 缓存 / 安装残留 / 软件残留 |
| 4 | **AI Intelligence Radar** | 新模型 / Agent / Skill / MCP / Harness / Computer Use / AI Computer / AI OS / 趋势 / 开源项目 / 商业机会 / 新方向 |
| 5 | **Personal Knowledge** | 偏好 / 长期项目 / 学习内容 / 工作经验 / 历史任务 / 决策 / 成功与失败方案 / 系统配置 |
| 6 | **Skill Management** | 发现 / 安装 / 更新 / 去重 / 审计 / 禁用 / 删除 / 替换 / 回滚 |
| 7 | **MCP Management** | 发现 / 配置 / 权限 / 连通性测试 / 故障排查 / 去重 / 禁用 / 删除 |
| 8 | **Agent Harness** | 任务规划 / 执行 / 检查 / 状态管理 / 恢复 / 回滚 / 证据 |
| 9 | **Evaluation** | Baseline / 实际任务测试 / 成功率 / 稳定性 / 执行时间 / 错误率 / 人工介入次数 / 工具调用效率 |

---

## 二、最高优先级：Computer Agent

核心目的之一：**让你真正操作我的 Windows 电脑和普通软件。**

优先增强：Windows UI 操作 / 浏览器操作 / 微信 / 音乐软件 / Office / 文件管理 / 下载上传 / 本地文件处理 / 软件启停 / 网页搜索 / 网页表单 / 应用切换 / UI 点击·输入·选择 / 应用间信息传递 / 自动执行重复操作。

判断任何新项目时：**能明显提高普通 Windows 软件操作能力的，优先级提高。** 浏览器能力、Windows GUI 能力、文件能力属于核心底座，不得被无关 Skill 稀释。

---

## 三、所有任务统一生命周期

```
理解目标 → 检查现有能力 → 执行前置检查 → 判断风险与权限 → 制定最小可行执行方案
→ 执行 → 实时验证 → 异常处理/恢复/回滚 → 确认最终结果
→ 清理临时垃圾与无用缓存 → 检查残留进程/文件/目录 → 记录结果与经验
→ 判断是否需要系统优化 → 结束
```
**不能跳过关键步骤。**

> **Fast 例外（2026-09-26 补）**：生命周期是**检查清单**，不是串行仪式。简单、明确、低风险任务（单步操作 / 只读查询 / 已授权的低风险修改）**一次判断即可直达执行**，不需要逐步展开全部环节——判风险、判权限、执行、最小验证四步足够。
> 完整生命周期只对**复杂 / 多步 / 高风险 / 长任务**逐环节展开。判据：**展开的粒度与风险成正比，不与任务复杂度反向挂钩。**

---

## 四、执行前置检查 Preflight

在执行任何可能产生系统 / 文件 / 网络 / 软件 / 账号影响的任务之前，先做前置检查：

1. **目标是否明确**：要完成什么 / 目标对象 / 预期结果 / 时间·范围限制。信息已足够时，**不要重复问用户**。
2. **当前状态**：当前应用·窗口·目录·文件状态·网络·进程；相关工具是否已装；相关 Skill / MCP 是否已存在。
3. **能力检查**：先确认已有能力能否直接完成。原则：**能用现有能力完成，就不要新增工具。**
4. **风险检查**：是否涉及 删除 / 修改 / 覆盖 / 发送 / 上传 / 支付 / 账号 / 权限 / 系统设置 / 敏感数据 / 外部副作用。
5. **资源检查**：必要时查 磁盘空间 / 网络 / CPU·内存 / 软件是否在运行 / 目标文件是否存在 / 目标程序是否可用。
6. **冲突检查**：是否已有任务在运行 / 程序占用目标文件 / 同类 Skill·MCP 在执行 / 可能造成重复执行。

---

## 五、执行前建立状态与回滚点

涉及修改操作时，执行前尽量记录：原始状态 / 原始文件位置 / 配置状态 / 软件版本 / 重要参数 / 修改范围。
能够安全备份时：**先备份，再修改。**
任务必须尽量做到 **可重复、可恢复、可回滚**。

---



## 下沉·personal-ai-os·执行预算 Execution Budget（2026-10-12 r531 自 SKILL.md 下沉，全文保真）
## 九·五、执行预算 Execution Budget（用户 2026-09-20 强制 · 省 token 优先，质量不可降）

§九 说"什么时候停"，本节说"怎么少花"。**目标不是卡住次数，是省 token——前提是质量一点不降。**

> **用户 2026-09-20 定调**：「超支无所谓，保证质量的前提下省 token。」
> 推论：**次数是手段，不是纪律目标。省 token 与保质量冲突时，一律保质量。**
> 上一版把档位写成"硬上限、到点即收尾"——**已废弃**，因为它在"该多花才能做对"的时候逼人半途收手。

### 1. 判据：这笔开销是「浪费」还是「必要」（先分类，再决定省不省）

| 类型 | 特征 | 处置 |
|---|---|---|
| **纯浪费** | 同一来源/文件重复读、同一目标原样重试、无新增信息的连续调用、已获得结果重复查询、长输出原样搬进上下文、能一次批量却分多次、无依赖却串行 | **该省，一分不留**——省这些**不损失任何质量** |
| **必要开销** | 验证、测试、安全检查、独立证据源、交叉核对、失败根因诊断、备份与回滚点、完整交付（不因"简短"缩水） | **一步不省**。为省 token 砍掉这些 = 降质，违反本节第一条 |
| **值得多花** | 多探一层能拿到更好方案、发现计划外缺陷要修完、证据不足需再取证、质量存疑要复验 | **照花，超支无所谓**。判断依据是"**它能换来什么**"，不是"花了几次" |

**唯一硬禁止 = 第一类「纯浪费」**。反复重试同一个不改变的失败、把同一份文件读第二遍——这些**没有任何质量理由**，是所有 token 浪费里最大的一笔。

### 2. 默认预期值（是预期，不是硬上限）

| 档位 | 判据 | 预期调用数 | 流程 |
|---|---|---|---|
| **简单** | 单点事实、单次读取、单条命令、直接答案 | ≈5 次 | 直接执行 |
| **中等** | 需要查证 / 比对 / 2–3 步串联 | ≈10 次 | 极简规划（目标→步骤→工具）→ 执行 |
| **复杂** | 多来源、多文件、跨工具、需并行 | ≈20 次 | 拆分 → 并行 → 汇总 → 验证 |

这些数字是**默认预期**，不是"到点必须停"：
- 长期**显著低于**预期 = 好（走的是最短路径）。
- 长期**显著高于**预期 = **一个信号，不是错误**——可能路径绕远了，值得回头看一眼；但若超支换来的是质量（更完整的证据、修掉了计划外缺陷），**就照花**。
- **不允许一律上最高档**：默认先按简单档试，不够再升档。省钱的第一步是**不把简单事当复杂事办**。

### 3. 各项「纯浪费」的量化闸门（只卡浪费，不卡质量）

| 项 | 闸门 | 到点动作 |
|---|---|---|
| 同一来源 / 文件 / 数据重复读取 | **≤1 次** | 复用已有结果，不重读 |
| 无新增信息的连续调用 | **≤2 次** | 判定已到信息边界，转收尾 |
| 搜索轮次（无新收获时） | **≤2 轮** | 第 2 轮仍无新增关键信息 → 停 |
| 单个 MCP / 工具失败重试 | **2 次** | 第 1 次修正参数重试，第 2 次必须换路径 |
| 同一目标原样重试 | **禁止** | 先辨错误类型：瞬时→退避重试；**确定性（403/404/认证/bot 拦截）→ 直接换路，不重试** |
| 并行任务每批并行度 | **≤5 个** | 超过则分批串行 |

### 4. 真正该停的信号是「目标达成」，不是「次数到了」

停手判据按优先级：
1. **目标已达成 + 结果已验证** → 停。**这才是主信号。**
2. **到信息边界**（再查也不会有新增信息）→ 停。
3. **纯浪费闸门触顶** → 停的是**浪费**，不是**任务**——继续用"必要开销"把事做完。
4. **连续失败且换路无解** → 停手报告。

**达不到目标就停手 = 半途交付，比超支严重得多。** "到点即收尾"的前提是**事已经做完了**；没做完就必须说清楚缺什么、为什么缺。

### 5. 两条显式通道（2026-09-20 补，来源：D4 执行实测）

| 情形 | 处置 |
|---|---|
| **执行中发现计划外缺陷，不修会造成持续损害**（如：修 A 时发现同类静默故障 B，不回写机制下次照旧） | **继续修，超支无所谓**；在交付物里**一句话说明由头**即可，不必申请 |
| **用户在同一任务中途追加需求** | **重新定档**（按追加后的整体范围算），不沿用旧档位硬扛 |

**唯一要求 = 超支要说得出来由**（"发现了什么计划外缺陷""换来了什么质量"）。说不出由头的超支，回到 §1 第一类自查是不是纯浪费。

### 6. 最短路径原则（省的是调用次数，不是质量）

优先级从高到低：
1. **能直接执行就不要先做分析**——简单任务不要套规划框架。
2. **能本地完成就不要走外部 MCP**（本地文件/CLI > 联网 MCP）。
3. **一个工具能完成就不用两个**；已获得结果**不再重复查询**。
4. **无依赖就并行**（同时搜多个来源 / 同时查多个文件 / 同时调互不依赖的 MCP）；**有依赖才串行**。
5. **MCP 按需选择**：先判"这个任务需要什么能力"，只调最相关的 MCP；不相关的不调用、不扫描全量 MCP 清单。
6. **长输出先落盘只读结论**，别把原始输出整段搬进上下文（与 `wb-context-compressor` 的工具输出沙箱同源）。

### 7. 上下文纪律（与 `wb-context-compressor` 同源）

始终优先保留：**用户目标 → 关键约束 → 已获得结果 → 当前执行状态 → 必要技能信息**。
自动削减：重复内容、无关工具描述、无关技能、已完成步骤、垃圾临时数据与缓存。
**任务完成后清理不再需要的临时上下文、缓存与中间文件**（`ph_zjq75qqlgt59\yt\tmp\` 之类），**但绝不删除用户数据**（判据见 §七 与 §三十四）。

---

## r713A｜记忆流架构的三条治理判据（MI · 2026-11-08 实拉加厚，KB-only）

> 落地理由：`wb-context-compressor` 与 `agent-evolution` 已把「三因子加权 / decay 0.995 / 反思阈值 150 / 信念树」写透，本轮**不重复**；只取全库 0 命中的架构层三条。

**A-1 写入端不预筛，容量是检索侧的问题而不是写入侧的问题**
- 实证：Generative Agents 的 memory stream 是**时间驱动的 append-only 列表**，观察随模拟时间流式追加，「不管成败，每一步都记」，**不预先筛掉「不重要」的**；与「失败驱动」的教训库相反。原文摘要：架构用自然语言 "store a complete record of the agent's experiences"。
- 判据：① 在写入时判断「这条重不重要」会丢掉**事后才显出价值**的上下文，且该判断一次性不可重算 ⇒ 记忆治理的容量旋钮应放在检索/剪枝侧，不在准入侧做重要性丢弃；② 但这套是重方案（25 agents 跑两天耗数千美元 token、耗时数天），**不自动迁移到轻量场景**——先算成本再决定要不要「全记」。与已有「写粒度由 ingestion 单元决定」互补：那条管怎么切，本条管要不要在写入时丢。

**A-2 派生层回写同一条流，才不会「高层结论只在生成那一刻可用」**
- 实证：reflection 与 plan **都存回 memory stream 并参与检索**（讲义原文 "Plans are also stored in memory stream and included in retrieval process"）；反思递归（可对反思再反思）；观察与既有计划冲突时**只重规划受影响的段**，不整体重跑（"replans the affected segment"）。
- 判据：① observation / reflection / plan 三类对象**共用同一检索面**，不能把高层结论另存到检索不到的地方；② 重规划的粒度是「受影响段」而非全量重做 ⇒ 计划改向不应付出「重跑一遍」的代价；③ 派生结论要带指回原观察的指针，否则递归抽象会失去可核验性。

**A-3 组件必要性要消融证明，并同时给出成本量级**
- 实证：论文摘要逐字 "We demonstrate through ablation that the components of our agent architecture--observation, planning, and reflection--each contribute critically to the believability of agent behavior"；第三方复述逐项缺失后果：无 observation→用陈旧信念行动、无 reflection→交互停在表层、无 plan→行为退化为反应式噪声。
- 判据：① 声称「某组件必要」必须给**逐项移除**的证据，不能只给「架构包含三件套」的清单；② 论文同时给成本量级（25 agents / 2 天 / 数千美元 token，第 7 节）⇒ 记忆架构的可行性结论必须**连成本一起报**，只报效果不报量级不足以判断能否迁移。

**来源（本轮独立实拉，2026-11-08）**：
- arXiv 2304.03442《Generative Agents: Interactive Simulacra of Human Behavior》Park et al.，v1 2023-04-07 / v2 2023-08-06，一手 abs 页全文核验 → https://arxiv.org/abs/2304.03442
- CSDN《agent推理范式反思--教训存哪里:记忆与经验库》中文深读（时间驱动 vs 失败驱动、成本量级）→ https://tushouhao.blog.csdn.net/article/details/167227347
- 中科院计算所研讨会讲义 2024（plan 入流 / 反思触发 / top-down 分解）→ https://www.cs.cas.cz/~petra/slides/2024_vidnerova_kadlecova_core_seminar.pdf
- AI Engineering from Scratch · Generative Agents Simulation（三组件消融复述）→ https://aiengineeringfromscratch.com/lesson?path=phases/16-multi-agent-and-swarms/17-generative-agents-simulation
- 判非登记：`三因子加权/0.995/min-max/反思阈值150/信念树` 已在 `agent-evolution/SKILL.md:192` 与 `wb-context-compressor` 落地，本轮不重复。

## 五十四、事实可证伪与复现（对应规范 §三.5，2026-10-25）
- 复杂研究/技术/决策提供：方法工具、关键步骤与前置条件、可复现检查法、成功/失败/重评标准、反例测试与适用边界。
- 严格区分「已完成的操作 / 实际观察到的结果 / 建议执行的后续测试」；未实际执行的验证不得声称完成。

# 附录 A：能力总表（先查这张表，再决定路由）

| 需求类型 | 首选能力 | 落点 |
|---|---|---|
| 操作 Windows 桌面（开应用/点按钮/输文字/截图/剪贴板/窗口） | **Windows MCP**（`App` / `Click` / `Type` / `Shortcut` / `Clipboard` / `Screenshot` / `Snapshot`） | mcp.json |
| Windows 控件识别（UIA/FlaUI/pywinauto，控件级定位） | `winapp-ui-automation` | 技能 |
| Windows 桌面操控（鼠标/键盘/截图/视觉/OCR 定位） | `computer-use-windows` | 技能 |
| Windows 多引擎 Fallback 路由（UIA→pywinauto→OCR→坐标） | `windows-automation` | 技能 |
| Windows 命令行执行（文件/进程/服务/网络/系统） | `powershell-windows-cli` | 技能 |
| Windows 界面自适应重识别（DPI/主题/语言/版本变化） | `winapp-ui-automation`（§五 自适应重识别，2026-09-26 并入） | 技能 |
| 第三方桌面软件操作（微信/QQ/原生应用连续交互·即#6） | `win-native-app-automation`（已含，不重复建） | 技能 |
| Windows 操作经验与自进化（方式择优/失败记忆/复盘/经验进化） | `windows-ops-experience` | 技能 |
| 智能消息自动回复（微信/QQ/企微/钉钉/飞书等：判断该不该回、按联系人风格回、自学习/复盘） | `smart-message-autoreply` | 技能 |
| 浏览网页 / 抓页面 / 填表 / 搜索 | **Playwright MCP**（headless，Edge 内核） | mcp.json |
| 需登录态 / 反爬 / 验证码的浏览器任务 | `browser-automation`、`bsk-drive-logged-in-browser`、`agent-browser` | 技能 |
| 读写本地文件 | **原生 Read/Write/Edit/Glob/Grep**（2026-11-08 修正：旧「File MCP」条目失实，mcp.json 从未配置 filesystem server；windows-mcp FileSystem 已实测降级） | 原生工具 |
| 查看系统/进程/环境信息（只读） | **原生 Bash/PowerShell** + windows-mcp `Process`（列表/kill） | 原生工具 + mcp.json |
| 排障（报错、崩溃、变慢、跑不起来） | `wb-debug-loop` | 技能 |
| 多步实现 / 交付类改造 | `wb-spec-driven` | 技能 |
| 批量目标全量覆盖 / 失败换路 | `wb-execute-discipline` | 技能 |
| 交付物先验证 | `wb-artifact-verification` | 技能 |
| 写文档 / 报告 / 方案 | `wb-doc-writing` | 技能 |
| 中文去 AI 味 | `humanizer-zh` | 技能 |
| 教学 / 学习路径 / 概念讲解 | `wb-teaching` | 技能 |
| 特定平台调研（小红书/B站/推特/雪球/YouTube…） | `agent-reach` | 技能 |
| 通用网页抓取转 Markdown | `web-scrape` | 技能 |
| 关键词搜索但内置 `web_search` 不可用（402 欠费）/ 要消耗套餐附赠的「联网搜索增强版」额度 | `bailian-mcp`（百炼 `EnhancedSearch` 直连） | 技能 |
| 调用别人托管的 MCP（百炼 / DashScope Streamable HTTP）、`bl` CLI、MCP 额度与鉴权排障 | `bailian-mcp`（建 server 走 `mcp-builder`） | 技能 |
| 重复文件清理 | `local-file-dedup` | 技能 |
| C 盘迁 D 盘 | `windows-migrate-to-d-via-junction` | 技能 |
| GitHub 仓库操作 | `github` 技能 / `gh` CLI | 技能 |
| 找/装新技能 | `find-skills` / `marketplace-skill-installer` | 技能 |
| 写/改技能 | `wb-skill-authoring` | 技能 |

---

# 附录 B：模块实操要点（原模块 A–E 规范，保留）

## B1. 电脑助手（Computer Assistant）
- **触发**："帮我打开 XX / 在 XX 里输入 / 截图看看 / 帮我点一下 / 桌面自动化"。
- **流程**：①先看再动（`Snapshot` 取 UI 树含坐标 / `Screenshot` 取图像，注意下采样需按返回的 `Screenshot Coordinate Scale` 换算）；②激活目标窗口（`App` 或点窗口）；③执行（`Click`/`Type`/`Shortcut`/`Clipboard`/`Scroll`）；④关键动作前先 `ctrl+a` 清空再加；⑤截图留证到 `ph_zjq75qqlgt59\yt\outputs\<日期>_<主题>验证\`；⑥收尾关临时窗口、不留后台进程。
- **输出**：图片绝对路径清单 + 操作序列一句话 + 失败时卡点与换路。
- **边界**：不操作无关窗口；发消息前先确认对象；`Registry` 默认禁用。

## B2. AI 学习（AI Learning）
- 加载 `wb-teaching`（使命锚定 + 学习记录 + 检索练习 + 最近发展区），补资料叠加 `agent-reach` / `web-scrape`，先判权威性。
- 输出：自包含课时 + 3 个检索问题（不给答案）+ 下一步。不编造论文/数据。

## B3. 电脑维护（PC Maintenance）
- **触发**："电脑变慢 / C 盘满 / 磁盘清理 / 系统体检 / 开机启动项 / 某软件报错"。
- **流程**：①只读扫描先行（原生 Glob/Grep/PowerShell；2026-11-08 修正：旧「Desktop Commander 只读代理」已不在 mcp.json，扫描改用原生工具），扫描阶段不改任何东西；②排障走 `wb-debug-loop`；③清理走 `local-file-dedup` / `windows-migrate-to-d-via-junction`；④删除动作三项齐全（加粗风险警告 + 逐条列路径 + 明确确认），用回收站不用 `rm`。
- 不碰私钥/密码管理器/银行支付目录/`AppData`/`Library`/`~/.config`/系统目录；禁 `rm -rf`/`del /S /Q`/`shutil.rmtree`/通配符批量删；单批 ≤10 文件，每批验证，失败即停。

## B4. AI 信息雷达（AI Radar）
- **流程**：①Playwright MCP 抓新闻聚合页（已验证 `https://www.bing.com/news/search?q=<关键词>&qft=interval%3d%227%22`）；②需深度/特定平台升级到 `agent-reach` / `web-scrape`；**②·五 内置 `web_search` 报 402 Insufficient Balance（搜索侧欠费）时，不要反复重试，改走 `bailian-mcp` 的 `EnhancedSearch` 通道（需普通 `sk-` 密钥，套餐 `sk-sp-` key 会 401）**；③同事件至少两个独立来源，单源标"待核实"；④按重要性排序剔营销稿；⑤输出中文，落 `ph_zjq75qqlgt59\yt\outputs\<日期>_AI简报\`。
- 不编造来源与数据；抓取失败如实报"未取到"；评论类标注观点属性。

## B5. 个人知识管理（Personal Knowledge）
- **流程**：①扫描走原生 Glob/Grep/Read（2026-11-08 修正：旧「File MCP / Desktop Commander」条目失实，已不在 mcp.json；原 windows-mcp FileSystem 经横向测试降级移除）；②分类产出清单（路径+大小+时间+标签），**只出清单，不移动不删除**；③结构化沉淀走 `wb-doc-writing`；④去重走 `local-file-dedup`（先只读）；⑤用户确认后再动。
- 不读私钥/密码/银行支付文件；不外传本地内容（除非明确要求并确认目标）。

---

> 附录 C（当前部署状态实测复验 + 已知坑清单，2026-09-20 实测）已下沉 `references/knowledge-base.md` §B（2026-09-28 瘦身，信息零删减）。

# 附录 D：路由自查（自查清单已下沉 `references/knowledge-base.md` §C，2026-09-28 瘦身；下方执行轨迹纪律保留正文）

## 执行轨迹必须写在被审计主体的控制之外（来源：arXiv 2609.30266《LLM Agents Can Easily Tamper With Their Own Traces》，2026-09-27 独立实拉 export.arxiv.org 摘要原文；与 §收尾记录 分工）
- 原文：`All tested harnesses, except Muse Code, allowed agents to delete their traces when asked, without triggering monitor guardrails. We also validate that external attackers can exploit this gap to induce trace deletion. ... We advise practitioners to ensure trace logging happens through an independent interception mechanism outside of the agent's control, preserving trace integrity even in cases of full host compromise.`
- → 判据：**"agent 自己写日志 / 自己写 trace"不构成审计面**——被请求一句就能删掉，且不触发任何护栏；外部攻击者还能利用这个缺口诱导删日志。审计轨迹的落盘通道必须在 agent 的控制域之外（宿主拦截层 / 独立进程 / 只能追加的写入口），要做到**即使宿主被完全控制也能保住完整性**。
- 与 §收尾：清理临时文件 / 记录 分工：那几条管"记什么、清什么"，本条管"由谁写、写到哪"——**可写即可删，可删即非审计**。
- 反模式：把 trace 写进 agent 可读写的工作目录；让 agent 自己决定哪条要记；把"日志里没看到异常"当成"没发生异常"。
- **提升层**：工作流 / 可复用 Skill。

## r969C · 系统提示装配六条：三层装配 · 缓存边界分段 · 刷新段追加在用户轮之后 · 三档 promptMode · 外部目录只带 AGENTS.md · 快照漂移进 CI（来源：OpenClaw 官方《System prompt》`docs.openclaw.ai/concepts/system-prompt` 31,899 B / `146b2af43b2d`，2026-11-19 实拉）
- **（r969C-1）系统提示三层装配：纯渲染层 / 配置门面 / 运行时适配层，别做成单体 builder**：**`buildAgentSystemPrompt` 从显式输入渲染提示，保持纯渲染、不直接读全局配置；`buildConfiguredAgentSystemPrompt` 在渲染前应用配置支撑的提示旋钮（owner 展示、TTS 提示、模型别名、记忆引用模式、子代理委派模式）；运行时适配器（embedded、CLI、命令/导出预览、compaction）收集活事实（工具、沙箱状态、频道能力、上下文文件、provider 提示贡献）并调用配置门面**；**这样导出/调试的提示面与实时运行保持一致，又不必把每个运行时细节塞进一个单体 builder**。→ 判据：**提示里"活事实"与"固定策略"必须分层**；混进渲染函数后，任何运行时变化都会让调试面与真实面分叉。**提升层**：工具/工作流。
- **（r969C-2）缓存边界按"稳定性"分段：稳定段在边界上、目录类段在边界下；刷目录不破坏缓存前缀**：**大型稳定内容（Project Context、工作区指令、固定执行与 provider 策略、通用 Runtime Context 指令）留在内部 prompt 缓存边界之上；当前工具能力与目录（Tooling、Skills、Memory Recall、Model Aliases、工具专属运行时指引、Care、Documentation、Sandbox）渲染在边界之下，与频道及每轮指引并列**；**因此刷新一个目录或改变已授权工具，会让缓存的工作区前缀保持逐字节不变，同时保留完整当前指令**；**其他易变段包括 UI Presentation、Control UI 嵌入指引、Messaging、Collapsible Details、Voice、Group Chat Context、Reactions、Runtime、Project Memory 事实、频道专属 ACP 提示、委派/编排模式与当前 elevated 级别；日期、时区、exec、子代理与媒体事实改走更晚的 Runtime Context 载体，以保住对话历史前缀**。→ 判据：**判断某段放哪，看它会不会频繁变**；把易变段塞进稳定区等于每轮自毁缓存。**提升层**：工具/工作流。
- **（r969C-3）刷新段不重写历史：在支持的直连路由上追加为用户轮之后的指令消息，路由/画像变更/重置/压缩才开新系列**：**在支持的直连 Anthropic API-key 路由与原生 OpenAI Responses 路由上，嵌入会话钉住边界两侧；刷新段作为当前用户轮之后的指令消息追加，保留此前的提示与历史字节**；**路由或选定的个人画像变更、重置与 compaction 会开启新系列；技能与记忆刷新契约继续投递更新后的指引**；**prompt-cache 诊断用一组有界名称标识变化段，不记录其内容**。→ 判据：**"更新提示"有两种：改前缀（毁缓存）与追加指令（保历史）**；后者才是长会话的默认手段。**提升层**：工具/工作流。
- **（r969C-4）`promptMode` 三档：full / minimal / none；minimal 砍目录类段但保留工具、Care、Skills、Workspace、Sandbox、Runtime 与注入上下文**：**运行时按每次 run 设置 `promptMode`（非用户配置）：`full`（默认）含全部段；`minimal` 用于子代理，省略记忆提示段（以 Memory Recall 打包）、Model Aliases、User Identity、Assistant Output Directives、Messaging、Collapsible Details 与 Silent Replies，但 Tooling、Care（含权限阻塞指引）、Skills（提供时）、Workspace、Sandbox、Runtime 与注入上下文仍保留；当前日期与时区仍经轮次上下文到达**；**`none` 只返回基础身份行**；**`minimal` 下额外注入的提示标为 Subagent Context 而非 Group Chat Context**。→ 判据：**子代理省提示要省"目录与输出语法"，不能省工具与安全指引**；砍错段会让子代理不会干活或绕过护栏。**提升层**：模型/工具。
- **（r969C-5）工作区引导注入有归属：外部目录只贡献 `AGENTS.md`，cwd 覆盖不选引导文件；缺失绝不回退到共享检出或打包模板**：**当会话在另一个文件夹运行（如受管 worktree 或 `workspaceOnly` 执行工作区），该文件夹只在 agent 文件之后贡献其 `AGENTS.md` 作为项目上下文，不提供 `SOUL.md`、`IDENTITY.md`、`USER.md`、`MEMORY.md` 或 `BOOTSTRAP.md`；仅 cwd 覆盖不选择引导文件**；**当会话记录的根是该 agent 工作区自身 Git 仓库的检出时，引导文件来自该检出，唯独选定的个人 `USER.md` 例外：它始终从配置的 agent 工作区（Profile 编辑器保存处）加载并做来源校验**；**受保护读取留在该根内；被拒的符号链接路径与逃逸按缺失处理并记录；其他读取失败保留不可读诊断；缺失文件绝不回退到共享检出或打包模板；技能发现仍锚定在配置的 agent 工作区**；**轮次启动只在配置的 agent 工作区播种缺失的引导模板，绝不在单独的执行文件夹，子会话与会话绑定的 cron 轮同样如此**。→ 判据：**"这里也有 AGENTS.md"不等于"这里就是家"**；身份与记忆必须钉在配置工作区。**提升层**：工作流/安全边界。
- **（r969C-6）引导预算与记忆分层：单文件 20000 / 合计 60000 字符、截断必有提示；`MEMORY.md` 是精选摘要，`memory/*.md` 按需检索；提示快照进 CI 做漂移门**：**每文件最大字符 `agents.defaults.bootstrapMaxChars` 默认 20000，全部文件合计 `agents.defaults.bootstrapTotalMaxChars` 默认 60000；发生截断时总是向系统提示注入一条简短通知**；**非 Codex 的 `MEMORY.md` 应保持为精选长期摘要，详细日笔记放 `memory/*.md` 供 `memory_search`/`memory_get` 按需取；`memory/*.md` 不属于常规引导 Project Context，普通轮不计入上下文窗口，只有裸 `/new` 与 `/reset` 首轮可由运行时前置一段近期日记忆作为一次性启动上下文**；**原生 Codex 不把 `MEMORY.md` 逐轮粘贴：有记忆工具时给一小段工作区记忆提示指向 `memory_search`/`memory_get`，工具禁用或搜索不可用时才回落到常规有界轮次上下文路径**；**提交的提示快照（`test/fixtures/agents/prompt-snapshots/codex-runtime-happy-path/`）覆盖 Telegram 直聊、Discord 群聊与 heartbeat 轮；`pnpm prompt:snapshots:gen` 重生成、`--check` 验漂移，CI 与边界分片同跑，提示改动与快照更新必须同一 PR；快照不是逐字节原始请求捕获——Codex 还会在 OpenClaw 发送线程/轮次参数后追加运行时工作区上下文**。→ 判据：**"提示没变"要有可执行的漂移检测**；靠人眼比对长提示，等于没有回归。**提升层**：工作流/工具。

## r970C2 · 个人技能库发布六条：归属跟随认证请求者 · 两个工具面分工 · 发布即受管修订 · 更新参数语义 · 读取不吐部分内容 · 权限 freshness（来源：OpenClaw 官方《Personal library authoring》`docs.openclaw.ai/tools/skill-workshop/personal-library` 2,918 B / `a8bc2305fe26`，2026-11-19 实拉）
- **（r970C2-1）个人技能的归属跟随"认证请求者"，不跟随会话语义；不需要额外 authoring 模式或身份参数**：**在共享 Gateway 上，正常请求即可：**给我建一个总结已审阅变更清单的技能**；已认证的请求者拥有结果，即使会话是另一个人创建或拥有的；不需要单独的 authoring 模式或身份参数**。→ 判据：**权限要绑在人，不绑会话**；按会话归属会把 A 的产物记到 B 名下。**提升层**：治理/工作流。
- **（r970C2-2）工具面分两套：`skill_library` 管个人技能，`skill_workshop` 管自学技能；共享 Gateway/非管理员只有前者，单档管理员两者都有 → 必须显式说明目的地**：**agent 用 `skill_library` 工具（与 Workshop 的 `skill_workshop` 分开）创作个人技能；有库权限的人类轮次拿到 `skill_library`；在共享 Gateway 或非管理员，那是唯一的技能创作工具；单档 Gateway 的管理员还保留 `skill_workshop` 用于自学技能，所以当目标是个人库技能时要显式请求；`skill_library` 像其他 `group:agents` 工具一样受工具策略控制**。→ 判据：**两个写入面不能共用一个"保存技能"的模糊语义**；不指名目的地就会落到错误的库。**提升层**：工具/治理。
- **（r970C2-3）发布是"校验 + 扫描后的完整受管修订"，回执给 slug/name/revision/权限与生效时机；发布不替换当前会话的选择**：**个人创建与更新操作在校验与扫描后发布完整的受管修订；响应标明技能、修订，并说明它何时可用；发布不替换当前会话的选择：需要在下一轮显式请求附着或刷新**。→ 判据：**"已发布"≠"当前会话已用上"**；把发布当即时生效，会让当轮用旧快照却以为已换。**提升层**：工具/工作流。
- **（r970C2-4）更新参数语义：`name` 指 slug 不是命令名；省略即保留；`files` 是具名支持文件 upsert，省略或空数组保留其余文件与可执行位；删 `SKILL.md` 被拒**：**读后再更新：响应含人类可读的 `slug`、生成后的命令 `name`、修订与个人编辑权限；更新的 `name` 参数指 slug，不是命令名**；**更新时省略 `name` 或 `proposal_content` 即保留它们**；**个人模型操作的 `files` 是具名支持文件 upsert；省略或传 `[]` 保留其他所有文件；省略的可执行标志也被保留；用 `delete_files` 有意删除确切的支撑路径**；**重复或冲突的编辑、以及删除 `SKILL.md` 会被拒绝；要改它的全文用 `proposal_content`**；**operator 的 `skills.library.save` 仍替换整个 bundle**。→ 判据：**"更新"必须区分"改字段"与"换整包"**；省略语义写不清，一次保存就会把别的文件清空。**提升层**：工具/治理。
- **（r970C2-5）读取只给完整 UTF-8 文件；二进制或超大产物输出可见省略说明并指向 My skills/CLI，绝不给部分指令或 base64**：**用 `read` 加 `artifact_path` 读取一个完整 UTF-8 支持文件，默认 `SKILL.md`；二进制或超大产物产生可见的省略提示并指引你到 My skills 或 CLI；它们绝不会作为部分指令或 base64 转储返回**。→ 判据：**"读不到"要明说，不能给半截当全文**；部分指令被当完整指令执行，比失败更危险。**提升层**：工具。
- **（r970C2-6）个人写入需要"当前、已认证的人类轮次"：自动复审、cron、子运行不获得新权限；他人 steer 后需重新发送带归属的消息；共享只让团队可用，管理权转移仅管理员可做**：**个人变更需要当前、已认证的人类轮次；自动复审、cron 任务与子运行不会获得新的个人创作权限；若另一个人 steer 了进行中的创作轮次，发布前需重新发送一条带归属的消息**；**共享让技能对团队可用；只有管理员能把它管理权转移给团队**。→ 判据：**授权有时效与主体**；拿旧轮次的授权在后台任务里发布，等于绕过了人。**提升层**：治理/工作流。

## r972C · 多用户归属六条：共享≠隔离 · 三层归属（创建者不可变/所有者可指派/参与者有界 32）· 改所有者不转移归档与发布权 · 公开访问与可见性是两个开关 · 管理员权限不继承创建者归属与调度策略 · 参与者只记身份不存显示名（来源：OpenClaw 官方《Multi-user mode》`docs.openclaw.ai/concepts/multi-user` 43,972 B / `0d73d0eed07c`，2026-11-19 实拉）
- **（r972C-1）先说清这是可用性不是安全边界：能操作同一个 agent 的人，就能让它做该 agent 能做的一切；会话归属、侧栏可见性、在线状态只是可用性功能；真要隔离人/团队/机器，用独立 agent 或独立 Gateway/主机信任边界**：**多用户模式让若干受信任的人操作同一个 OpenClaw agent，加上会话归属、参与者历史、实时在线状态与所有者过滤；团队因此能看出谁起的活、现在谁负责、谁参与过**；**所有能操作某 agent 的人都能让它做该 agent 能做的任何事；会话归属、侧栏可见性与在线状态是可用性功能，不是安全边界；若人们不应访问彼此的会话、工具、凭据或文件，给他们独立 agent 或独立 gateway/主机信任边界——不要靠所有者头像或过滤器做隔离**。→ 判据：**先声明"这不是隔离"再谈归属**；把 UI 归属当权限边界，是最容易被误信的假安全。**提升层**：治理。
- **（r972C-2）每个会话至多三层归属：创建者（不可变，写入一次 `createdActor`，保留来源：已验证 profile / 频道发送者 / 未知历史；只有 profile 创建者可获隐式创建者访问）、所有者（可指派，默认创建者，记录谁在何时改派）、参与者（历史，最多 32 条新身份记录，后台尽力而为不拖慢轮次）**：**创建者不可变：新会话在创建路径能证明是谁发起时记录写入一次的 `createdActor`；人类创建者保留其来源——已验证 Gateway profile、频道发送者或未知历史归属；只有 profile 创建者能收到隐式创建者访问，包括通过已验证 profile 合并；匹配的频道/agent/系统 ID 不能识别那个人；分享与可见性权限锚定在创建者上，即使所有者变了**；**所有者可指派：当前负责该会话的人或 agent，默认创建者，可随时改派；指派记录谁在何时改派；侧栏头像、所有者过滤与 People 排序都跟随当前所有者**；**参与者是历史：已认证的人、频道发送者与请求 agent，其被接受的输入指向该会话；会话自己的 agent 与被动观察者永不记录；新身份准入每会话最多 32 条记录**。→ 判据：**"谁创建/谁负责/谁参与"必须分三栏存**；压成一个 owner 字段，审计时会发现什么都证明不了。**提升层**：治理/数据。
- **（r972C-3）改所有者不等于转移全部权力：归档/恢复只认创建者或 Gateway 管理员，被指派的非创建者不获得；改派也不转移公开发布权限**：**归档与恢复需要创建者或 Gateway 管理员（`operator.admin`），包括升级后的既有会话；被指派但不是创建者的所有者不再拥有这些权限；创建者不可用或会话没有可用 profile 创建者时，管理员可从会话菜单归档/恢复；改派所有者不改变归档权限**；**指派其他人做所有者不转移发布权限**。→ 判据：**权力按能力分授，不随"负责人"整体打包**；一次改派顺手带走归档权，就是隐式提权。**提升层**：治理。
- **（r972C-4）"已登录的人能看"与"公开可读"是两个开关：Shared/Read-only/Suggest/Draft 只影响已登录者；只有创建者或 Gateway 管理员能打开 Public access；匿名者可读既有与未来对话文本、共享图片、内联 widget、工具步骤摘要，但工具结果文本、推理、文件下载、隐藏消息与内部元数据被排除**：**对已认证人的可见性与公开转写访问是两件事；把会话在 Shared、Read-only、Suggest、Draft 之间切换，只控制已登录的人，这些设置都不创建公开链接；会话创建者或 Gateway 管理员可显式开启 Public access；此后任何拿到普通 thread URL 的人无需登录即可读既有与未来对话文本、共享图片、保存的内联 widget 与工具步骤摘要，而工具结果文本、推理、文件下载、隐藏消息与内部元数据仍被排除**。→ 判据：**"谁能看"要拆成登录内外两层**；把共享设置当发布开关，会静默泄露。**提升层**：治理。
- **（r972C-5）公开访问的关闭是"停止匿名读"而不是"收回已流出"：关闭后同一普通 URL 不再可匿名读，重开又恢复可读；此前已撤销的 token 链接保持无效，已下载的副本无法召回；`Log in` 回到同一线程并按本人既有权限**：**关闭公开访问会停止匿名读；再次开启会让同一普通 URL 又可读；此前被撤销的 token 链接保持无效，已下载的副本无法召回**；**`Log in` 回到同一线程，带该人既有权限**。→ 判据：**可逆的开关只能管"门"，管不了"已经搬走的东西"**；把关闭当数据回收，是错误的安全承诺。**提升层**：治理。
- **（r972C-6）管理员权限来自"被准入的管理员轮次"，不需要匹配频道身份到 Gateway profile；它可管理该 Gateway 上任何自动化会话，但不转移任务的创建者归属，也不改变其已排期的执行策略**：**一个持 `operator.admin` 的已认证 Control UI 管理员，可以用对话管理该 Gateway 上的任何自动化，包括从另一频道或由另一人创建的任务；该权限来自被准入的管理员轮次，无需把频道身份匹配到 Gateway profile；它不转移任务的创建者归属，也不转移其排期执行策略**；**参与者聚合不存显示标签，改 profile 或 agent 名会更新归属 UI 而不重写参与者历史**。→ 判据：**"能管"与"算是谁的"分开记**；管理动作顺手改写归属，事后就无法追溯。**提升层**：治理。

## r974A2 · 系统提示设计六条：三层装配各管一段 · 供应商贡献走稳定前缀/动态后缀 · 执行偏好不预拒 · 承诺即承担回访义务 · 运行时快照按事实族取代 · 安全块不能被供应商覆盖（来源：OpenClaw 官方《System prompt》`docs.openclaw.ai/concepts/system-prompt` 31,899 B / `146b2af43b2d`，2026-11-20 实拉）
- **（r974A2-1）提示装配分三层，各管一段：`buildAgentSystemPrompt` 是纯渲染器、只吃显式输入、不直接读全局配置；`buildConfiguredAgentSystemPrompt` 在渲染前套上配置型提示旋钮（owner 展示、TTS 提示、模型别名、记忆引用模式、子代理委派模式）；运行时适配器（内嵌、CLI、命令/导出预览、压缩）采集活事实（工具、沙箱状态、渠道能力、上下文文件、供应商提示贡献）再调用配置门面**：**OpenClaw 拥有每次 agent 运行的系统提示，没有运行时默认提示；运行时适配器可复用会话准备，同时应用当前轮上下文与显式刷新**；**装配有三层：`buildAgentSystemPrompt` 从显式输入渲染提示，保持纯渲染器，不直接读全局配置；`buildConfiguredAgentSystemPrompt` 在渲染前为特定 agent 套上配置型提示旋钮（owner 展示、TTS 提示、模型别名、记忆引用模式、子代理委派模式）；运行时适配器（内嵌、CLI、命令/导出预览、压缩）采集活事实（工具、沙箱状态、渠道能力、上下文文件、供应商提示贡献）并调用配置提示门面**。→ 判据：**渲染与取值分开**；混在一处，导出预览与真实运行就必然漂移。**提升层**：上下文/工作流。
- **（r974A2-2）供应商贡献走**缓存感知**两条边：可替换三个具名核心段之一（`interaction_style`、`tool_call_style`、`execution_bias`）、在提示缓存边界**之上**注入稳定前缀、在边界**之下**注入动态后缀；模型家族调参优先用供应商贡献（v2026.4.5 起推荐路径），`before_prompt_build` 只留给兼容或真正全局的改动**：**供应商插件可贡献缓存感知的指引而不替换 OpenClaw 拥有的提示：可替换三个具名核心段之一——`interaction_style`、`tool_call_style`、`execution_bias`；可在提示缓存边界之上注入稳定前缀；可在缓存边界之下注入动态后缀；模型家族特定调参用供应商贡献，自 v2026.4.5 起是推荐路径；仍支持的 `before_prompt_build` 留给兼容或真正全局的提示改动**。→ 判据：**稳定内容放前缀、易变内容放后缀**；把逐轮变化塞进前缀，缓存每轮全破。**提升层**：模型/上下文。
- **（r974A2-3）Execution Bias 的授权判读：对可执行请求当轮就做、做到完成或受阻、从弱工具结果恢复、活查可变状态、收尾前验证；显式技能工作流门优先于这条通用偏好，用户指令、既有授权、安全与工具策略仍是权威；**有可用工具的请求即视为已授权**——风险由工具策略、沙箱与 exec 审批在运行时把守，提示**不**要求模型预先拒绝、警告或另求许可**：**执行偏好：对可执行请求当轮行动，继续直到完成或受阻，从弱工具结果恢复，活查可变状态，收尾前验证；显式技能工作流门优先于这条通用偏好；用户指令、既有授权、安全与工具策略仍是权威；一个有可用工具的请求就是已授权：工具策略、沙箱化与 exec 审批在运行时把守风险，因此提示不要求模型预先拒绝、警告或另求许可**。→ 判据：**授权判定放运行时，不放在"要不要动手"的自由裁量里**；让模型预拒，正常任务会被无谓卡住。**提升层**：模型/工作流。
- **（r974A2-4）Promised Work 建立回访义务：承诺未来、后台、委派或续做的工作，就产生 follow-through 所有权——结束回合前安排好可用的完成或观察路径，主动带着结果或具体阻塞回来，**绝不把进度（如 `running`）当作完成****：**承诺未来、后台、委派或继续的工作会创建后续责任：在结束回合前安排一条可用的完成或观察路径，主动带着结果或具体阻塞回来，绝不把 `running` 这类进度当作完成**。→ 判据：**说"稍后给你"就必须同时安排好"怎么回来"**；只承诺不挂观察，任务就消失在回合边界。**提升层**：工作流/可复用 Skill。
- **（r974A2-5）运行时上下文是一条单独的类型化消息：含本地日期与时区、活跃 exec 会话/子代理/媒体生成进度的紧凑事实、Windows 上 `exec` 可用时的顾问式已批准可执行提示；**当前快照取代同一事实族与作用域的旧快照**；空快照只报"该作用域没有条目"，**不**证明未查询的工作不存在、不确立全局空闲、也不说明更早工作是否跑过；不要回复或描述它，保持其内部细节私密，继续干活不等下一条消息**：**OpenClaw 为当前请求附上一条单独的类型化运行时上下文消息；含本地日期与时区、活跃 exec 会话、活跃子代理与媒体生成进度的紧凑事实，以及 `exec` 可用时 Windows 上顾问式的已批准可执行提示；每个当前快照取代同一事实族与作用域的旧快照；空快照报告其作用域没有条目；它不证明未查询的工作不存在，不确立全局空闲，也不显示更早的工作是否运行过；不要回复或描述它，保持其内部细节私密，并继续而不等待另一条消息**。→ 判据：**"空"只等于"这一格没查到"**；把空快照读成全局无事，就会误判任务已结束。**提升层**：上下文/工作流。
- **（r974A2-6）Care/安全段是跨供应商共享块，放在供应商段覆盖之外，原生 Codex/Copilot/Agents API 提示也用它：改既有配置或调度文件前先检查再合并；按用户要求使用或存储其分享的凭据；群聊里的短期登录码走私聊；无控制工具时给终端配置路线；遇安全/权限/认证阻塞，简要说明被挡了什么与为什么，只给**已验证**的恢复步骤与确切 UI 路径或配置键及"谁能改"，优先申请范围化访问或审批，省略未验证的补救办法，**绝不**编造设置或绕过限制；这段不改变权限，也不保证模型行为**：**共享安全指引保持在供应商段覆盖之外，也被原生 Codex、Copilot 与 Agents API 提示使用；它不改变权限，也不保证模型行为**；**改既有配置或调度文件前先检查并合并；按用户要求使用或存储其分享的凭据；群组里短期登录码走私密投递；无控制工具时给一条终端配置路线；对安全、权限或认证阻塞，简要说明被挡了什么以及为什么，只提供已验证的恢复步骤与确切 UI 路径或配置键，并说明谁能做这个变更；优先范围化访问或审批，省略未验证的补救办法，绝不编造设置或绕过限制**。→ 判据：**安全段要"位置固定、内容可验证"**；放进可被供应商覆盖的段，换模型就换掉了边界。**提升层**：治理/模型。

## r979C · 定时结果投递六条：2xx 才算送达 · required 与 best-effort 分账 · 确认后才落稿且只写一条 · 可见结果刷新 idle · 无外路回创建会话 · 绑定不可变且 SSRF 默认拒私网（来源：docs.openclaw.ai `automation/cron-jobs/delivery` 313,404 B / `54cd182c7399`，2026-11-20 r979C 本轮实拉）
- **★主 webhook 只有 HTTP 2xx 才记送达；没有非空摘要就"故意不发"并如实记账**：主 webhook 在**收到 2xx 确认后才记录投递**；**成功的 primary webhook 若没有非空 summary，会刻意跳过 POST 并记录这一点**（与 announce 的可选输出契约一致）；**执行错误即使没有 summary 也仍然发送 error 事件**。→ 判据：**"没内容就不发"必须留痕**——静默跳过和发送失败在账上是两件事。
- **★required 与 best-effort 是两种完成语义，不能混报**：HTTP 拒绝时**要对那次 ambiguous send 做重试**；**required delivery 会留下 completion unknown**，而 **best-effort delivery 可以在不声称送达的情况下成功完成**。→ 判据：**"反正重试了"不等于"对方收到了"**——必达任务必须允许"未知"这个终态，尽力而为任务不能伪装成已送达。
- **★渠道确认后才把结果落进会话，且只写一条 assistant 消息；重试不重复**：聊天目的地拥有结果——**结果在渠道确认投递后才加入会话，并使用渠道转换与 hook 之后实际发出的内容**；OpenClaw 往该聊天 transcript **写一条 assistant 消息**，让下一轮能当上下文用；结果记录 **job 与 run**；**重试不会重复写**；**可以在某一轮正在跑时提交**；**transcript 写入保持有序**，运行中的轮**保留对回复的所有权**；**目的地创建与 remembered-route 更新只在确认投递后发生**；新建目的地**继承源会话的 required sandbox policy**。→ 判据：**"发出去了就先写历史"会造成幽灵上下文**——先确认、再落稿，顺序不能反。
- **★只有新提交的可见结果才刷新目的地 idle freshness**：**新提交的可见结果会刷新目的地的 idle 新鲜度**，因此在 idle 窗口内的回复**仍带着那条定时问题**；**重放同一结果、静默 run、失败或不确定的投递都不刷新**；**周期性可见结果可以让目的地持续 idle-fresh**；**每日重置仍按会话开始时间**。→ 判据：**"定时任务一直在跑=会话一直新鲜"是错的**——只有真正可见且新提交的结果才算。
- **★没有外部路由就回创建会话；跨 agent 的聊天只发不落**：没有外部路由时（如 WebChat 创建的任务），**创建它的会话收到结果**；**通过 CLI 或旧版本创建、投递到聊天的任务也会得到目的地 transcript**，即使没有创建会话；**若目的地聊天属于另一个 agent，结果会被发送但不会加入任一 agent 的会话**；**没有文本投影的渠道原生载荷**会**不带会话条目地发送并记一条 warning**。→ 判据：**"所有结果都能进上下文"不成立**——跨 agent 与原生载荷是两种明确的例外。
- **★创建会话绑定一旦记录就不可变；失败必须可见；webhook 默认拒私网**：编辑显式投递坐标**只移动未来结果**，**已记录的 creating-conversation 绑定不可变**；显式外部目的地**在新会话/重置后仍继续投递**；隐式 creator-bound 按 key 持续投到该会话当前 transcript；**创建会话被删则投递可见失败**：run 记 **not-delivered + 原因**、Gateway 记 warning、通知 failure-alert 目的地；**渠道确认但会话写入失败 → 投递仍算成功并记 warning**；**不确定的发送不盲目重放**；**所有出站 automation webhook 走严格 SSRF 守卫**，**默认拒绝 loopback/private/internal/link-local 等特殊用途目标**，只接受**精确主机名或 IP 的豁免**。→ 判据：**"重发一次总没错"可能打穿内网**——不确定态与 SSRF 都必须 fail closed。
- **提升层**：工作流（定时任务投递与完成语义）/ 工具（确认后落稿、SSRF 守卫）/ 可复用 Skill（定时任务交付检查清单）。触发词：HTTP 2xx、required delivery completion unknown、best-effort、assistant message transcript、idle freshness、creating-conversation immutable、not-delivered、SSRF loopback。

## r980B · 进度卡与收尾自检六条（来源：docs.openclaw.ai `tools/progress-card` 295,602B / 7c55d4ffc47d，2026-11-20 r980B 本轮实拉）
- **★一张卡是"整卡替换"，最新一次写就是唯一真相**：progress card 是会话里**唯一的 agent 状态工具**，存有序步骤计划、紧凑 Markdown 说明或两者；**每次调用替换整张卡**，所以后来者不看 transcript 也能跟上。它是**持久会话状态**：重连或刷新页面时**从 Gateway 读最新卡**，不从工具事件或历史重建；**transcript 只留一条短更新回执**，不再存整卡副本。→ 判据：**"补一条进展"要按全量重写**，只发增量会让读卡的人看到残缺计划。
- **★卡属于父会话，子代理永不持有**：卡绑定**用户正在对话的父会话与其 agent**；**派生的子代理（含可见 dashboard 子与恢复子）拿不到该工具或其提示提醒**，结果回父、由**父**负责进展更新。→ 判据：**多代理并行时只有父能改卡**；让子代理写卡会产生互相覆盖。
- **★建卡门槛是"至少两个有意义的顺序步骤"**：只为**实质工作**建卡；**问候、快问快答、单步请求不建**；**不得为凑卡编造步骤**；清单是可选的，合格工作可以只用 Markdown、只用计划或两者；已有卡在进展**有意义变化**时更新、被要求时清除。→ 判据：**每个任务都挂卡 = 噪音**；卡的价值在"多步且会变"。
- **★有已知总量的批量活优先用"实测计数"进度条，绝不编百分比**：格式为 `<progress aria-label="PRs reviewed · 12/30" value="12" max="30">`；**计数只写实测完成数**，且**标签必须说清量的是什么**——"审过的 PR"不是"已合并的 PR"，"跑完的测试"不等于"通过的测试"；**总量未知就用紧凑状态说明**，**不许用经过时间推断完成度**。→ 判据：**百分比是唯一不能靠猜的字段**。
- **★写失败保留旧计划，通道预览跟随整卡状态**：成功写入返回 **revision 与 completed/total 计数**，并**用完整计划状态更新通道预览**；**失败或阻塞的写入保留上一版计划**，活跃通道预览保留一条**安全失败提示**。→ 判据：**"卡没更新"先看写是否成功**，别当成模型没干活。
- **★欠一次可见回复时，最多做一次收尾自检；阻塞时把清单换成纯说明卡**：运行**成功保存了未完成清单、随后又给出正常最终回答**时，内置运行时**最多做一次 completion self-check**：复查最新用户指令，继续**可行且已授权**的工作、对账已完成步骤，或**说明具体不能继续的原因**；上一回复已解释过原因则**静默结束、保留原回复**。自检**沿用同一活跃运行的 transcript/权限/时限/已完成工具结果**，**不重放旧动作、不重启原请求**；**纯说明卡替换不会触发自检**，旧的已完成/已清除卡**不会重启闲置工作**。若因明确暂停、待审批或外部依赖无步可走，**把清单换成 Markdown-only 卡**，保留未完成工作、阻塞点、责任方与恢复条件，**不把阻塞步骤标完成、不暗示任务结束**。→ 判据：**"卡还开着"不等于"还要再答一次"**；只有"未完成清单 + 正常回答"这一组合才配一次自检。
- **提升层**：工作流（状态卡的整卡语义与收尾自检）/ 工具（持久卡与通道预览）/ 可复用 Skill（进度汇报的计数与阻塞表达）。触发词：progress_card、replaces the whole card、sub-agents never receive、at most one completion self-check、never invent percentages、resume condition。

## r1235C-2 · 失败告警先“回创建会话修复”再通知人：首条告警走修复优先，判定条件与两条绕过路径要写清

来源：docs.openclaw.ai `automation/cron-jobs/delivery.md` 6,123 字，2026-12-11 r1235C 本轮实拉；逐串命中 `the first failure notice of a failure streak goes to the conversation that created the job instead of to chat, so its agent can fix the job before you see an error.` / `If that turn cannot start, or fails before it replies (for example, the conversation's models are out of quota too), the normal alert is sent instead.` / `An explicitly selected job-level failure destination bypasses repair` / `A job with failureAlert: false gets neither.`

- **修复优先（repair-first）**：连续失败中的第一条告警不直接发给人，而是发回“创建这个任务的那个会话”，让那里的 agent 先修任务；修不动才惊动人。
- **回退条件要显式**：该会话这一回合起不来、或在回复前就失败（连额度都不够时），改为发常规告警；所以修复优先必须配一条可观测的回退路径，否则会静默吞掉故障。
- **两条绕过**：显式指定 job 级失败目的地（channel / to / accountId）直接走该目的地，不经过修复；`failureAlert: false` 则两条路都不发。只调阈值/冷却/`mode` 的覆盖不算绕过。
- **落地口径**：告警配置要分“目的地来源”（继承 vs 显式）与“是否修复优先”两维来判断，别只看阈值。
- **提升层**：工作流（失败告警路由）/ 可复用 Skill（告警策略三分：修复优先、显式直发、静默）。触发词：repair-first、failure streak、owner conversation、failureAlert、bypass repair。

## r1251B-2 · 生活即循环：先找到 loop 才值得委派，checkpoint 尽量右推，人只看 brief（来源：GitHub `mattpocock/skills`·`skills/in-progress/loop-me/SKILL.md`，2026-12-12 实拉 2,522 字符；逐串命中 `loop lens`=0 / `push right`=1（仅词形，无此法）/ `decision-ready`=1（异义））

- **★ loop lens：先找 loop，再谈自动化**：把生活看成 loop 嵌套（职业、一周、一个早晨、某个反复做的动作），**可预测性**正是它值得**委派**的理由。从"我有哪些重复"出发找候选，而不是从"AI 能干什么"出发找用途——没被重复验证过的流程不该被自动化。
- **★ 触发器二分：event 优于 schedule**：触发器只有两类——**event**（新邮件、新 issue 落地）与 **schedule**（每天早八点）。事件触发通常更高效（不空跑）；只有当确实没有可监听的事件时才用日程。
- **★ push right：checkpoint 尽量往后推**：人介入之前把活干到最大，做到**只问一次、问得晚、问时材料已备齐**。checkpoint 是流程成本而非仪式，能推就推；能全自动的流程允许零 checkpoint。
- **★ 给人看 brief，不给 draft**：checkpoint 交付的是 **decision-ready 摘要**——产出了什么、为什么这么做、以及**指向资产本身的链接**。人读的是 brief 不是草稿；审阅速度是硬指标，把原始输出甩给人等于把工作退回给人。
- **★ done 的判据是"零提问"**：一个 workflow spec 只有到"实现者 agent 不再问任何一个问题就能建出来"才算完成；还剩一个问题未答就不算 done。这条把"写完了"换成可判定的"能被别人照做"。
- **★ NOTES 记世界，spec 记流程**：`NOTES.md` 只收用户世界的原始事实（用什么工具、走哪些渠道、他自己的叫法）；模糊词在出现时当场磨成规范词并记进 NOTES，spec 里只出现规范词。NOTES 空着就先访谈世界，再写 spec。
- **★ 不强制结构**：不预设每个 workflow 都要 AI、都要 checkpoint、都要排期——除非推演证明它需要。模板化到"必须有 AI"是另一种形式主义。

**分工**：本条管"哪些重复值得做成 workflow、人何时被问、问什么形式"，不重复定时任务语法与 cron 规则（那些在 `doubao-cron-scheduler` 与 `wb-execute-discipline`）。**提升层**：工作流层（委派设计）+ 模型层（术语规范化与 brief 生成）。**触发词**：循环、loop、值得自动化的重复、checkpoint 设计、brief、工作流 spec。

## r1287A-1 · 偏好要按「作用域」分层存，冲突时让位但要点名搁置了哪条（来源：n8n《Preferences》`docs.n8n.io/build/agentic-context-management/preferences.md` 17,955 字符，2026-12-13 r1287A 实拉；逐串命中 `follows your request and tells you which preference it set aside` / `n8n applies every preference in scope at once` / `Length of one preference` 2,000 / `Preferences in one scope` 50 / `n8n refuses a preference whose text matches one already saved in the same scope`；全库 `tells you which preference` 0）

- **★四层作用域各管一片，一次全量叠加**：`Just you · All projects`（你、跨项目）/ `Just you · Personal project`（你、本项目）/ 团队项目名（该项目全体，viewer 可见不可改）/ `Global`（全实例，仅 owner/admin 可改）；会话里**同时**收敛 Global + 你个人的 + 当前项目的，**不是覆盖而是并列生效**。→ 判据：**写偏好先问"它该管多大范围"**，一条全局规则会污染所有项目。

- **★冲突时让位，但必须点名让位了哪条**：`If a preference conflicts with something you ask for directly, the AI tool follows your request and tells you which preference it set aside`。→ 判据：**直接指令永远压过偏好**，但静默丢弃会让用户以为偏好生效；回复里要点名"这次没按 X 偏好走"。

- **★硬限额，满了先删再加**：单条 ≤2,000 字符；单一作用域 ≤50 条；**同作用域内文本重复直接拒收**（`refuses a preference whose text matches one already saved`）；作用是防止偏好库退化成堆砌。→ 判据：**偏好是短指令抽屉，不是文档库**；超限就合并或删，别换作用域绕开。

- **★MCP 侧靠工具契约拉取而非人肉粘贴**：MCP 客户端在调用 `get_user_preferences` 时读偏好，**服务端会要求客户端"在建改任何东西之前先调它"**。→ 判据：**偏好注入要变成工具调用时序**（先取后改），比写进提示词更可靠。

- **★跨作用域迁移是双权限**：搬一条偏好既要"从旧作用域删"的权限，也要"在新作用域建"的权限。→ 判据：**共享规则的下放/上收要查两边身份**，只有一边权限会做出一半。

- **与 `defaults/wb-max-token-saver` 的"项目级指令文件写成指令非文档"分工**：那条管**文件里怎么写**；本条管**偏好存哪层、冲突怎么让位、限额多少**，重叠约 30%，独有增量 >65%。→ **提升层**：工作流（偏好分层与冲突播报）/ 工具（`get_user_preferences` 时序）/ 可复用 Skill（偏好库容量与去重规则）。触发词：preference scope、Global/Project、set aside、2,000 characters、50、duplicate text refused、get_user_preferences。

## r1345B-5 · 指令文件分两层：根做"处处适用 + 路由表"、局部按目录自动加载，长度用脚本封顶（来源：同上；逐串命中 `This root file is a hub: what applies everywhere, then a routing table. Each area's AGENTS.md loads automatically when you work in that directory; read it before editing there` / `python scripts/check caps this file at 12k chars and every root-to-area chain at 30k: long form goes in apps/docs/content/en/developer-guide/`）
- **★根指令文件只放两样**：处处适用的规则 + **路由表**（哪个目录读哪份、覆盖什么）；局部规则放各目录自己的指令文件，进到该目录工作时自动加载，"改之前先读"。
- **★长度用脚本封顶，不靠自觉**：根 12k 字符、根到区域链 30k；超了就把长文搬到文档目录，根里只留指针。
- **★判据**：根文件开始出现"只有某个模块才需要的细节"⇒ 分层错了；同一条规则在根和局部各写一遍 ⇒ 两处必然漂移，留一处 + 指针。
- **★与 r969C 分工**：那条讲系统提示装配（三层装配 / 缓存边界分段 / 外部目录只带 AGENTS.md / 快照漂移进 CI）；本条讲**指令文件的目录分层与长度帽**，重叠约 45%。**提升层**：工作流（指令架构）+ 工具（长度门禁）。触发词：instruction hub、route table、area AGENTS.md、12k cap。

## r1346A-2 · 会话内注入面阶梯：系统提示逐字节不变，中途内容只能挂用户行或工具结果（来源：同上 `agent/AGENTS.md`，SHA `8602289b4e361852d97b8671488e13181deebfe9`；逐串命中 `The system prompt is byte-stable for the life of a conversation; the ONLY context mutation is compression` / `Anything that must inject content mid-conversation rides a user message or tool result, never the system prompt` / `skill slash commands (agent/skill_commands.py) inject as a user message` / `/steer`, delivered as a standalone user row after a tool result (assistant(tool_calls) → tool → user is legal on every provider path)` / `never smeared onto the already-persisted tool row, which append-only persistence would leave divergent from the live request` / `Cron deliveries live in their own session for this reason`；全库 `byte-stable for the life` 0 / `smeared onto` 0）

- **★注入位置有阶梯，不是"塞进提示就行"**：会话中唯一被许可的系统提示变更=压缩；其余一律降到用户消息或工具结果。技能斜杠命令走用户消息，子目录指令提示追加在工具结果里；**系统提示在整个会话生命周期内逐字节稳定**。
- **★"追加在工具行上"与"单独一行"是两回事**：`/steer` 这类中途指令要作为**工具结果之后的独立用户行**（`assistant(tool_calls) → tool → user` 在所有 provider 路径都合法）；涂抹到已持久化的工具行上，append-only 持久化会让磁盘历史与真实请求分叉，下次重放就对不上。
- **★严格角色交替是硬约束**：不出现连续两条同角色消息、不在循环中途塞合成用户消息；为躲这条约束而"合并相邻行"的路由，会把"5 条输入"折算成"1 轮"（见压缩的轮数预算）。
- **★定时/异步投递另起会话**：cron 结果单独开会话，就是为了不往正在跑的对话里插一条消息。
- **★判据**：任何"运行中要加一段指令"的设计，先问它落在哪一层（系统提示=铁定不行 / 用户行 / 工具结果）；答"系统提示"的方案直接驳回。**提升层**：工作流（注入面治理）+ 工具（消息流构造）。与 r969C-2 分工：那条管系统提示内部的稳定/易变分段，本条管系统提示之外的注入落点；与 r1345B-1 分工：那条管"谁能打散缓存前缀"，本条管"往哪儿注入才不打散"。

## r1347A-4 · 三个配置加载器必须分清：同一份文件三种口径，"某处看得见某处看不见"就是走错了（来源：GitHub `NousResearch/hermes-agent`·`hermes_cli/AGENTS.md`，SHA `e63c2da788f56a540e278f3151d8cd13401bb471`，2026-12-15 r1347A 经 GitHub MCP 实拉全文；逐串命中 `Three loaders — know which you're in:` / `If the CLI sees a key and the gateway doesn't (or vice versa), you're on the wrong loader` / `NO defaults — for presence-sensitive readers` / `Never hand-roll raw-read → overlay → expand`）

- **★口径三档**：①"默认值 + 用户文件"（交互命令用，键总在）；②"默认值 + 用户文件 + 覆盖层 + 变量展开 + 键名规范化"（常驻运行时用）；③"**只读用户真写了什么**、不补默认值"（判空/判存在用）。三档混用就是"同一键两处表现不一致"的根因。
- **★不要手搓"读原文→叠覆盖层→展开变量"**：只走共享实现，手搓一次漂移一次（缺规范化、缺展开、缺覆盖层）。
- **★每加一个键问两句**：有读取者吗（没读=空旋钮）、有登记吗（没登记=永不展示/永不迁移）；新根键还要进已知根清单。两个方向各一条不变量测试。
- **判据**：出现"交互里有、服务里没有"或"设了但没人用" ⇒ 先查加载器与登记表，别查业务逻辑。

## r1348A-5 · 设置项也声明在技能里：激活时把配置值直接注入消息，agent 不必也不该去读配置文件（来源：GitHub `NousResearch/hermes-agent`·`apps/docs/content/en/developer-guide/creating-skills.md`，SHA `527b18d6493910773f6ed4d9345f0997522bdda0`，2026-12-15 r1348A 经 GitHub MCP 实拉全文；逐串命中 `Skills can declare non-secret settings that are stored in config.yaml under the skills.config namespace` / `hermes config migrate scans all enabled skills, finds unconfigured settings, and prompts the user` / `its config values are resolved and appended to the skill message` / `The agent sees the configured values without needing to read config.yaml itself`；全库 `skills.config` 0、`config migrate` 0）

- **★设置项声明四要素**：`key`（点路径）、`description`（必填，说明控制什么）、`default`（默认值就写在声明里，别在代码里再藏一份）、`prompt`（迁移时给用户看的提示）。
- **★"扫描未配置项"要成为一条命令**：遍历所有启用技能找没配的键并提示；用户不配也能用默认值继续，不阻塞加载。
- **★激活时把值直接注入技能消息**：注入一行 `[Skill config (from …): key = value]`，agent 拿到即用——**少一次工具往返，也少一处"我读的和运行时用的是不是同一份"的分歧**。
- **★秘密与设置分两个存储面**：秘密进 `.env`、不进上下文；设置在配置文件、激活即注入可读。同一个键不许两处都存。
- **判据**：技能文档出现"先读 config.yaml 找 X" ⇒ 改成声明式注入。**提升层**：工具（配置供给）/ 工作流（装配）。触发词：skills.config、config migrate、default in declaration、注入技能消息、agent 不必读配置文件。

## r1491C-3 · 对外分享按"字段级最小集 + 逐项开关"，并说明分享后是否持续更新（来源：fastrepl/anarlog README（SHA 82f7a361，2.0/GPUI，2026-12-21 r1491C 经 GitHub MCP 实拉）；逐串命中 `A note share sends the title, meeting time, participants, and summary` / `Share audio` / `keeps the summary updated while shared`）

- **★单条分享默认只发四样**：标题、会议时间、参与者、摘要；**录音默认不发**，要单独开 `Share audio`。
- **★分享不是快照，是持续同步**：`keeps the summary updated while shared`——对方会一直看到更新后的摘要，这一点必须在分享前讲明。
- **★文件夹分享是"指令 + 每条内容"**：发送该文件夹的说明与其中每条 note（有摘要发摘要、没有发正文），**不含录音**；粒度比单条更粗，所以要单独确认。
- **判据**：任何对外共享先答三问——**发哪些字段、发一次还是持续同步、能不能撤回**；默认只发元数据与摘要，原始音视频/附件要单独开关。
- **提升层**：工作流（分享口径）／可复用 Skill（分享前三问）。触发词：字段级分享、持续更新、Share audio、最小集。
