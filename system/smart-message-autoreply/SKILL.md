---
name: smart-message-autoreply
display_name: 智能消息自动回复
version: 1.10.8
agent_created: true
description: >-
  智能消息自动回复 + 自学习 + 优化复盘。监听微信/QQ/企业微信/钉钉/飞书/Telegram/Slack/Teams 新消息，识别联系人与群聊、消息类型与重要度、场景与连续上下文，判断是否回复，按联系人/群聊独立风格生成回复，并从真实结果做自学习、错误学习、效果学习与复盘，持续进化经验。只做"消息大脑"（识别/判断/风格/经验/复盘/发送前九步检查）；读发消息的驱动走 win-native-app-automation，Windows 操作方式择优走 windows-ops-experience，权限/停止条件/清理走 personal-ai-os，通用记忆治理走 meta/knowledge-governance。触发词：自动回复、消息自动回复、智能回复、帮我回消息、监听微信消息、回微信、回QQ、回复风格、联系人风格学习、消息分类、该不该回、自动回复边界、防重复发送、防回环、回复复盘、回复经验、消息大脑、群消息处理。
module: OI
modules: OI,PI
---

# 智能消息自动回复（消息大脑）

**一句话结论：本技能只做「消息大脑」——判断该不该回、按谁的风格回、从真实结果学经验；读消息/发消息的驱动、Windows 操作方式、权限、记忆治理、验证一律走已有技能，不重复实现。**

## 〇、边界（不重复建设，先看这张表）

| 需求 | 由谁承担 |
|---|---|
| 读消息 / 发消息 / 未读红点识别 / 会话列表滚动 / `wechat-send.ps1` / 焦点与键盘注入 | **`win-native-app-automation`**（唯一驱动层） |
| Windows 操作方式择优（键盘 / 命令行 / 控件级 / 视觉）、操作经验进化 | **`windows-ops-experience`** |
| 权限分级 L0/L1/L2、停止条件、失败恢复、任务后清理、资源边界 | **`personal-ai-os`** |
| 通用记忆治理（去重 / 分层 / 防膨胀 / 过期） | **`meta/knowledge-governance`**、跨 Agent 交接走 `agent-guild` |
| 交付物独立验证 | **`wb-artifact-verification`** |
| **本技能独占** | 消息识别与分类、是否回复判断、联系人×场景风格经验、连续对话上下文、经验库与可信度分级、经验检索、自学习/错误学习/效果学习/复盘、九步发送前检查、防重复与防回环 |

> **软件适配统一原则**：微信 / QQ / 企业微信 / 钉钉 / 飞书 / Telegram / Slack / Teams 等**只负责「读取消息 → 识别来源 → 发送消息」**三件事；判断、上下文、风格、学习、复盘**全部由本技能统一处理**，不为每个软件重复建一套消息大脑。换软件只换驱动层（`win-native-app-automation` 的同一套方法），大脑不变。

---

## 一、入口与最小可用条件

触发场景："帮我看下微信有没有要回的""自动回复我的消息""这个客户该怎么回"。

1. **驱动层就绪**：先按 `win-native-app-automation` §0.5 证明通道活着（探活 + 看屏），不在死服务上烧轮次。
2. **消息来源确认**：当前前台窗口 / 会话 / 联系人**必须截图肉眼确认**（UI 树读不到应用子控件是常态）。
3. **消息唯一标识**：每条消息取一个稳定唯一标识（会话 ID + 发送者 + 时间戳 + 正文摘要哈希；或消息列表里的 msg id），用于 §十三 去重。
4. **模式声明**（**2026-09-21 用户指令：默认 `auto`**）：
   - `auto`｜**默认模式**。普通 / 明确 / 低风险消息，**通过 §九 全部九步检查后直接发送**。
   - `draft`｜只生成草稿、人工确认后人工发（用于单独降级的联系人/场景）。
   - `skip`｜只读不处理（联系人或场景级黑名单）。

> **高风险永远不由 `auto` 覆盖**：命中 §十四 边界（金钱/合同/密码/验证码/账号安全/重大承诺/争议等）**一律转人工确认**，无论默认模式是什么。
> **精细控制走 `autoreply-config.md`**：可把特定联系人 / 群聊 / 场景单独设为 `draft` 或 `skip`。**默认 `auto` 只作用于普通低风险消息**（对应原始需求 §三、§十一）。

---

## 二、消息识别与分类

收到一条消息，先抽 5 个维度：

| 维度 | 内容 |
|---|---|
| 来源 | 联系人 / 群聊 / 服务号 / 系统消息；私聊还是群，群里是否 @我 |
| 类型 | 提问 / 请求 / 通知 / 确认 / 闲聊 / 转发 / 文件 / 广告 |
| 重要度 | 重要 / 普通 / 低价值 |
| 场景 | 工作 / 生活 / 客服 / 预约 / 售后 / 通知 / 闲聊 |
| 上下文 | 见 §五，取最近一段对话 |

**默认分类处置**：

| 类别 | 处置 |
|---|---|
| 重要 | 优先处理；拿不准 **先确认再回** |
| 普通、明确、低风险 | 可自动回复（须过 §九） |
| 低价值 / 闲聊 | 轻量回复或跳过 |
| 广告推广 / 垃圾 | **默认跳过**，不回复 |
| 群通知 / 系统消息 | 一般不回复；影响本人时才处理 |
| 无关消息 | 跳过 |

---

## 三、是否回复的判断（三态）

| 判断 | 条件 |
|---|---|
| **回复** | 明确提问/请求，且在 §一 授权范围内，风格与风险都清楚 |
| **先确认** | 意图不明、涉及 §十四 边界、或信息不足以答 |
| **跳过** | 广告、垃圾、系统通知、纯无需回应的信息 |

> 判据顺序：**对象正确 → 上下文清楚 → 确实需要回 → 风险允许 → 才进入生成**。任一不满足就先不动。

---

## 四、联系人 × 场景 经验模型

**键**：`联系人/群聊 + 消息类型 + 场景` → 回复方式。

每个键下学习维度：

- 回复长短（一句 / 展开）
- 正式程度（正式 / 半正式 / 随和）
- 常用表达与口头禅
- 称呼（名字 / 昵称 / 职务 / 省略）
- 语气（礼貌 / 直接 / 热情 / 克制）
- 沟通节奏（秒回 / 慢回 / 一次说清 / 多条短句）
- 常见场景（这个联系人反复出现的主题）

**硬规则**：
- **风格独立学习，绝不串用**——不把 A 的沟通习惯套到 B 上。
- **以近期实际交流为准**：联系人风格变化时，逐步降低旧习惯权重，**不永久套用旧规则**。

---

## 五、连续对话上下文

生成回复前必须先取"当前正在讨论什么"，至少覆盖：

- 当前正在讨论的问题
- 前文已经说过的内容
- 尚未完成的事项（承诺、待办、待确认）
- 近期关键内容

**目标**：避免重复、遗漏、前后矛盾。若与上文冲突或上文未解决 → 先回到 §三 的"先确认"，不硬答。

---

## 六、经验库

- **存储**：`messages-experience.md`（与本技能同目录，跨项目持久）。
- **单条经验结构**：
  `联系人/群聊 → 场景/消息类型 → 最优回复方式(含 why) → 易错点 → 历史失败原因+正确做法 → 可信度 → 验证状态 → 人工修改记录 → 更新时间`
- **可信度分级**：

| 状态 | 含义 | 可否覆盖高可信经验 |
|---|---|---|
| 候选 | 第一次成功 / 未验证 | ❌ 只能参考 |
| 已验证 | 少量场景验证有效 | ⚠️ 同场景可用 |
| 多次验证 | 多场景稳定有效 | ✅ 优先复用 |
| 失败 | 验证后被否定 | 降低优先级 |
| 过期 | 联系人习惯 / 软件 / 场景已变 | 自动降级 |

> 与 `meta/knowledge-governance` 一致：**更新旧经验，不无限新建重复经验。**

---

## 七、经验检索优先级（收到新消息时按此顺序查）

1. 当前联系人经验
2. 当前群聊经验
3. 相似消息类型
4. 相似场景
5. 成功案例
6. 失败案例
7. 人工修改案例
8. 已验证策略
9. 最近形成的新经验

**高可信经验优先复用；没有合适经验时再生成新回复方式**（对应 absorbed-from：CUA Skill 的"检索复用优先于试错"）。

---

## 八、统一执行优先级

**回复内容链**：
`高可信经验 → 近期稳定联系人经验 → 当前场景已验证策略 → 已验证的更快方法 → 新生成方案 → 低可信经验 → 重新判断`

**软件操作方式链**（交给 `windows-ops-experience` 决策）：
`已验证成功路径 → 更少步骤路径 → 更快路径 → 备用路径 → 重新探索`

细化规则：
- 第一优先：当前联系人 + 当前场景**存在多次验证成功的方法** → 直接复用。
- 第二优先：**近期且稳定**的联系人经验。
- 第三优先：当前场景**已验证有效**的策略。
- 第四优先：多方案都能完成时，优先**步骤更少 / 更快 / 更稳 / 更少出错**。
- 第五优先：经验不足 → 按当前上下文生成新回复。
- 第六优先：**候选 / 单次成功经验只能参考，不能覆盖高可信经验**。
- 第七优先：历史经验与当前情况明显冲突 → **重新判断，不强行套用**。

---

## 九、自动发送前检查（九步，严格按序，不得跳过）

| # | 检查 | 通过条件 | 不通过动作 |
|---|---|---|---|
| ① | **对象检查** | 确认是谁发的、哪个联系人/群、**当前发送窗口正确**、没发给错人 | 对象不确定 → **不发** |
| ② | **消息检查** | 回复对应的是哪条、**是否已处理/已回复**、是否新消息、**是否 Agent 自己发的** | 有重复风险 → **不发** |
| ③ | **上下文检查** | 对方真正问什么、前面是否已答、有无未解决问题、是否与上下文一致 | 上下文不清 → 先重新判断，不直接发 |
| ④ | **意图检查** | 确实需要回复、回复能解决问题、不是广告/垃圾/系统通知 | 不需要 → 跳过 |
| ⑤ | **风格检查** | 用了正确联系人的风格、长短合适、语气自然、称呼正确、与近期习惯一致 | 明显不匹配 → 重新生成 |
| ⑥ | **内容检查** | 答到重点、无明显错误、无遗漏关键、无多余废话、无重复已说信息、不易被误解 | 不符合 → 修改后**重新检查** |
| ⑦ | **风险检查** | 不涉及 §十四 任一高危项 | 存在高风险 → **不自动发**，交用户确认 |
| ⑧ | **发送必要性** | 「现在发这句，会不会比不发更好？」 | 无实际价值 → **不发** |
| ⑨ | **发送** | 前八步全部通过 → 调用驱动层发送 | 发送后进入 §十 |

**统一原则**：`对象正确 → 消息正确 → 上下文正确 → 确实需要回 → 风格正确 → 内容正确 → 风险允许 → 确有发送必要 → 才发送。`

> 安全判断**调用已有安全/权限能力**（`personal-ai-os` §六 L0/L1/L2 + §三十八 敏感数据），本技能不重复实现。

---

## 十、发送后检查

1. 是否成功发送（驱动层证据：输入框清空 + 气泡出现在记录里，二者缺一不可）。
2. 是否发送失败。
3. 是否重复发送。
4. 是否仍在正确聊天窗口。
5. 是否需要进入后续观察（§十一 效果学习）。

**发送失败不盲目重复发送**：先辨失败类型——瞬时（网络/焦点）→ 退避重试一次；确定性（账号限制/控件缺失）→ 换路或停手上报。具体验证走 `wb-artifact-verification`。

---

## 十一、自学习（四类）

**A. 成功学习**（每次实际回复后提炼）
学习：什么情况该回 / 不该回、谁适合什么风格、什么回复最简洁有效、什么回复容易被误解、什么回复常被人工修改、什么回复能减少追问、什么时候一句话即可、什么时候必须详细说明、什么时候应先确认信息。
→ 新方法**必须与历史方法比较，并通过实际使用逐渐验证后才提高优先级**。

**B. 错误学习**（用户修改 / 重写 / 否定 / 纠正回复时）
分析：原回复哪里错、为什么错、修改后好在哪里、以后应怎么处理。
记录：`场景 → 原回复 → 问题 → 正确做法 → 应避免的方式`。
→ 遇相似联系人/场景/消息类型时，**降低错误方式优先级**。

**C. 效果学习**（观察回复后的实际结果）
观察：是否继续追问、是否需要再次解释、是否发生误解、是否被人工修改、对话是否顺畅、是否产生不必要来回。
→ 根据**多次真实结果**调整策略；**不因一次偶然成功或失败就改长期规则**。

**D. 复盘优化**（见 §十六 触发）
- 内容：是否答到重点 / 遗漏 / 重复 / 过长 / 过短 / 需更多解释 / 有多余解释。
- 风格：是否符合联系人 / 自然 / 正式度正确 / 符合历史习惯。
- 效率：是否一次解决 / 产生额外追问 / 有更短表达 / 有更快处理方式。
- 学习：有没有新经验 / 旧经验失效 / 更好的新方法 / 值得更新策略。

---

## 十二、越用越聪明

持续比较：旧法 vs 新法、快 vs 慢、准确 vs 不准确、自然 vs 生硬、一次解决 vs 多次追问、常被修改 vs 很少被修改。

三阶段目标：
1. **第一次**：按规则判断。
2. **第二次**：参考已有经验。
3. **多次后**：直接使用高可信策略。

随使用增加应减少：试错、人工修改、重复解释、无效沟通、错误回复。

---

## 十三、防重复与防回环（硬约束）

必须防止：同一消息重复处理、同一消息重复发送、**Agent 回复自己**、网络延迟造成重复发送、界面刷新造成重复识别、发送失败无限重试、**自动回复形成循环**。

措施：
- 每条消息用**唯一标识去重**（§一.3），处理过就跳过。
- **识别到 Agent 自己发送的消息立即忽略**（发送前先记录自己发出的正文哈希）。
- 发现**异常连续自动回复**（如同一会话短时间内自触发多次）→ **立即停止继续回复**并上报。
- 发送失败按 §十 分级处理，不无限重试。

---

## 十四、自动回复边界（不擅自代表用户决定）

涉及以下内容**不自动发送**，交给用户确认（走 `personal-ai-os` §六 L2）：

金钱 / 付款 / 转账 / 借款 / 合同 / 重要承诺 / 重大工作决定 / 账号安全 / 密码·验证码 / 敏感信息 / 争议事项 / 无法准确判断用户真实意图 / 可能造成重大后果的回复。

> 只做"该回什么"的**判断与草拟**；"能不能替用户答应"永远交回用户。

---

## 十五、经验精简 · 冲突处理 · 资源控制

**经验精简**：不追求保存更多聊天记录。重点保存——联系人风格 / 群聊风格 / 场景规律 / 成功策略 / 失败策略 / 人工修改规律 / 回复效果 / 策略可信度 / 最近变化。
自动：合并重复经验 / 降低长期无效经验 / 清理过期经验 / 保留高价值成功案例与关键失败案例 / 合并相似策略。
> 目标：**经验越来越精，而不是越来越多。**

**经验冲突处理**（优先级从高到低）：
`当前上下文 > 当前联系人近期习惯 > 当前场景经验 > 多次验证经验 > 普通历史经验`
> 不因很久以前的一次回复，覆盖近期稳定习惯。

**资源控制**：合并重复经验 / 清理无价值经验 / 降低过期经验优先级 / 保留关键经验 / 避免大量重复记录。（与 `personal-ai-os` §三十七 资源边界一致。）

---

## 十六、自动复盘触发

以下情况自动复盘：一段对话结束 / 用户修改回复 / 用户否定回复 / 回复后多次追问 / 回复出现误解 / 回复明显成功 / 重复场景再次出现 / 新策略首次验证 / 原有策略连续表现变差。

**普通低价值消息不复盘，保持轻量。**

---

## 十七、最终闭环

```
识别消息 → 判断是否回复 → 识别联系人与场景 → 获取连续上下文 → 检索历史经验
→ 统一执行优先级 → 选择回复风格 → 生成回复 → 九步发送前检查 → 判断是否允许自动发送
→ 回复 → 观察结果 → 学习成功 → 学习错误 → 优化复盘 → 更新经验 → 下次优先复用 → 持续优化
```

---

## 十八、核心目标

不是简单自动回复，不是单纯保存聊天记录，不是机械套模板。而是让 Agent 真正逐渐学会：谁该怎么回、什么该回、什么不用回、什么消息重要、谁喜欢简短、谁需要详细、谁适合正式、谁适合随和、什么情况直接答、什么情况先确认、以前哪里回错、为什么错、用户通常怎么改、哪种回复一次解决、哪种容易产生追问、哪种方式最快最自然、哪些旧经验已过期。

最终：**越用越懂用户 → 越用越懂联系人 → 越用越懂场景 → 越用越会回复 → 越用越少出错 → 越用越少人工修改 → 越用越快。**

---

## 附录 A：从 GitHub 参考项目吸收的核心思想（只吸收，不照搬实现）

| 项目 | 吸收的核心思想 | 落到本技能哪一节 |
|---|---|---|
| `microsoft/cua_skill`（CUA Skill） | 把"预录动作序列"索引成 skill 库，检索器（BM25 + 语义）取**高可信技能优先复用**，组合而非试错 | §六 经验库 + §七 经验检索 + §八 执行优先级 |
| `trycua/cua`（CUA） | computer-use 的"截图→决策→执行→验证"闭环；**轨迹录制可回放**；后台不抢焦点 | §十一 效果学习 + §十 发送后检查 |
| `xuyw1997/agent-desktop-harness`（Agent Desktop Harness） | Windows 桌面 agent 的 harness 化、**可复现**、已验证路径优先 | §八 软件操作方式链 |
| `desktop-controller` / `computer-use` / `windows-computer-use` | 桌面操控的通用分层（感知 / 动作 / 验证） | 由 `win-native-app-automation` 与 `windows-ops-experience` 承载，本技能只引用 |

> 明确不重复：不重写 Windows 操控、不重写通用记忆、不重写安全/权限、不重写验证、不重写停止条件与失败恢复、不重写文件清理。

## 附录 B：开工自查

- [ ] 驱动层通了吗（`win-native-app-automation` §0.5）？
- [ ] 当前发送对象**截图确认**了吗？
- [ ] 这条消息有唯一标识用于去重吗？
- [ ] 收到的是不是 Agent 自己发的（防回环）？
- [ ] 属于哪一类、要不要回、在授权范围内吗？
- [ ] 命中四条链里的哪一条（§八）？
- [ ] 九步检查走完了吗（§九）？
- [ ] 触碰 §十四 边界了吗？→ 是则不自动发。
- [ ] 发完观察结果、该复盘复盘、该写经验写经验了吗（§十一/§十六）？

## r1236B-1 · 自回声判据：按“归一化文本 + 最近 10 条用户消息”比对，命中即视为回声，不按消息 ID 判

来源：docs.openclaw.ai `concepts/session-state` 5,770 词，2026-12-11 r1236B 本轮实拉；逐串命中 `Upstream self-echo detection compares normalized user text.` / `An external prompt matching one of the session's 10 most recent OpenClaw-side user messages is treated as self-echo.`

- **判据是文本不是 ID**：外部提示（别的会话/上游带来的提示）若与本届会话最近 10 条“我方用户消息”之一在归一化文本上相同，直接判为自回声，不再跑回复。
- **窗口是 10 条，不是全部**：只比对最近 10 条，既够挡住常见的自我循环，又不会把久远的相似问题误判成回声。
- **归一化先做**：比对前去空白/大小写/标点差异，否则加个句号就能绕过。
- **落地口径**：去重键 = 归一化文本 + 固定窗口（10）；命中→静默丢弃并记一条 dropped 日志，便于事后核对。
- **提升层**：工作流（回声判定）/ 工具（去重键选择）。触发词：self-echo、normalized user text、10 most recent、自回声。

## r1252B-1 · 入站消息的去重键要含路由、防抖只治"人打字"：路由四元组 + 20 分钟/5000 条上限 + 控制命令旁路（来源：docs.openclaw.ai `concepts/messages.md` 24,345 字符，2026-12-12 r1252B 本轮实拉；逐串命中 `an in-memory cache keyed by agent scope, channel route (channel + peer + account + thread), and message id` / `The cache entry expires after 20 minutes or once 5000 entries are tracked, whichever comes first` / `Debouncing is scoped per channel + conversation and uses the most recent message for reply threading/IDs` / `Debounce applies to text-only messages; media/attachments flush immediately` / `Control commands (stop/abort/status, etc.) bypass debouncing so they dispatch immediately` / `messages of at least 4000 characters allow up to 1500ms for continuations` / `It is a quiet-window heuristic, not a guarantee`）

- **★去重键不是"文本哈希"，是"作用域+路由+消息 id"三元组**：`agent scope` + `channel route`（channel + peer + account + thread）+ `message id` 一起做键，重连重投才不会再触发一次。→ 判据：**只按正文去重会误杀**——同一句话发给两个群、或同一个人在两个账号下说同样的话，是两次合法请求；只按 msg id 去重又会漏掉跨渠道重投（同一内容不同 id）。**键必须覆盖"谁在哪个会话里说的哪条"**。
- **★缓存必须有上限和时长，二者取先到**：条目 `20 minutes` 或 `5000 entries` 任一先到即失效。→ 判据：**只设 TTL 不设上限，突发流量会把内存顶穿**；只设上限不设 TTL，长窗口内同一 id 被重复使用会误判为已处理。两者同时存在才叫"有界去重"。
- **★防抖只对"人打字"的文本生效，且以最后一条为回复线索**：作用域 = `channel + conversation`；重复投递/批量合并时用**最新一条**的线程与 ID 回复；**媒体与附件立即 flush 不进窗口**。→ 判据：**把图片/文件也塞进防抖窗，会让"先图后文"的合理连发被拆成两轮**；用最早一条作线索，回复会挂到已经过时的那条消息上。
- **★控制命令绕过防抖，长粘贴单独给续传窗**：`stop/abort/status` 这类命令立即派发；≥`4000 characters` 的长文本允许 `1500ms` 续传，且**短消息与长消息共享同一批、不要求相邻消息 id**；即使关掉普通批量，长粘贴装配仍生效。→ 判据：**把停止命令排队等静默窗，等于让"停"慢半拍**；长粘贴的续传是独立规则，不能靠"调大普通窗口"实现。
- **★防抖是启发式，要在文档和交互里写明"不保证"**：原文明确它是 `quiet-window heuristic, not a guarantee that every part of a long message will arrive in one turn`。→ 判据：**把它当强一致承诺，就会在"半句话触发回复"时误判为 bug**；正确做法是给续传/重发留人工兜底。
- 与既有条分工：既有去重键 = 归一化文本 + 固定窗口；本条补**键要含路由与消息 id、TTL 与容量双上限、防抖的文本/媒体/命令三类分流、长粘贴续传窗、以及"启发式不保证"的口径**，重叠约 30%，独有增量 >65%。
- 提升层：工具（去重缓存与防抖窗口参数）/ 工作流（入站消息分流规则）。触发词：去重键、路由四元组、20 分钟、5000 条、防抖窗口、静默窗、控制命令旁路、长粘贴续传、heuristic not guarantee。

## r1346C-1 · 流式回复的四条投递契约：草稿同前缀、最终由消费者宣布、中间发送打标、补齐靠编辑（来源：GitHub `NousResearch/hermes-agent`·`gateway/AGENTS.md`，SHA `e131239b9e9a8f43242c2375aa095f4b4b9f37b5`，2026-12-15 r1346C 经 GitHub MCP 实拉全文；逐串命中 `Draft frames are prefix-stable. Frame N must be a string prefix of frame N+1` / `The consumer declares the final; the adapter never guesses` / `Interim sends carry metadata["_interim_send"] = True` / `Reconcile by edit, never by plain send` / `Seal-interception exists at BOTH egress doors`；全库 `草稿帧` 0 / `_interim_send` 0）

- **★草稿帧必须前缀稳定**：第 N 帧要是第 N+1 帧的字符串前缀；**别逐拍改草稿**——中途补闭合代码围栏、加光标、在工具边界重置分段状态、临时换渲染格式，任何一处都会让"增量追加"退化成"整段重发"，用户看到的是层层叠叠的副本。
- **★"最终"由消费者宣布，适配器不许猜**：终稿走 `finish(final_text)` 的载荷；**封口之后再改最终文本**会重开"已投递=最终"校验，直接触发一次纠偏性重发。
- **★中间发送必须打标**：除"本轮最终"以外的任何发送（过程说明、分段收尾）都要带内部标记，否则封口拦截会把**实时流用中间文本封死**——之后的正文再也进不去。出口有几处，每一处都要做同样检查。
- **★补齐用编辑不用重发**：已经有封口消息时，后续内容先 `edit_message` 改那条；只有"没有可编辑消息"才 `send()`。判据：**重复消息几乎都不是"发多了"，而是"没找到该改的那条"**。
- **★判据**：出现重复终稿/流卡死，按四条顺序查（前缀稳定 → 最终宣布 → 中间标记 → 编辑对账），别先怀疑平台。**提升层**：工具（投递接口）+ 工作流（流式契约）+ 可复用 Skill（四条验收）。与既有"防重复发送"分工：那条管去重键，本条管**同一轮内的帧与封口**。

## r1347C-5 · 定时任务的会话是独立会话：可跳过记忆、只在准入名单内镜像到对话面（来源：GitHub `NousResearch/hermes-agent`·`cron/AGENTS.md`，SHA `295159e9c902eef43ec83adcef396df0b410c77b`，2026-12-15 r1347C 经 GitHub MCP 实拉全文；逐串命中 `Cron sessions pass skip_memory=True; memory providers intentionally do not run during cron` / `Cron execution has its own session. Eligible continuable deliveries may mirror or seed the reply-facing conversation: origin, origin-less home fallback, user-written bare-platform home, or opted-in explicit targets` / `all expansions do not gain home mirror eligibility` / `Mirrored briefs are labelled user turns appended at a turn boundary, preserving role alternation`）

- **★定时执行有自己的会话，不寄生在对话面**：默认跳过记忆（记忆写入不该被定时任务污染）；是否"把这轮结果镜像到用户正在看的对话"是一个**单独的准入判定**，不是默认行为。
- **★镜像资格是白名单，且扩张不自动继承**：来源会话、无来源时的归属档回落、用户手写的裸平台归属、显式勾选的目标——这四类才可镜像；**"投给所有人"这类扩张不给镜像资格**，否则一条定时简报会泼进一堆会话。
- **★镜像的写法有线格式**：作为"用户轮"追加在轮边界上并保持角色交替，不能当作助手自说自话插进中间；否则上下文角色错乱、后续解析全歪。
- **判据**：定时输出"跑到别人对话里/记忆被定时任务写脏/角色交替报错" ⇒ 查准入名单与追加位置。

## r1348B-3 · 平台提示 append/replace/裸串；坏配置静默回退且不跨平台；定时作业另带"投递渠道"提示（来源：GitHub `NousResearch/hermes-agent`·`apps/docs/content/en/developer-guide/prompt-assembly.md`，SHA `f51608d4bbb2a8a1c4693788bc52cc84df879c76`，2026-12-15 r1348B 经 GitHub MCP 实拉全文；逐串命中 `append` / `replace` / `A bare string — shorthand for append` / `replace wins over append when both are present` / `A malformed entry is ignored defensively and falls back to the unmodified default, so a bad config value can never break prompt assembly or leak across platforms` / `their final response lands on the job's deliver channel, so a cron agent's prompt also carries that channel's hint under a Delivery destination (<channel>): line`；全库 `platform_hints` 0）

- **★三种写法一次定清**：`append` 保留内置再加；`replace` 整体替换；**裸字符串等于 append**；两者同时存在时 replace 胜。
- **★坏配置必须静默回退**：一条写错的条目只回退到未修改的默认，**绝不能弄坏提示装配、更不能把一个平台的话泄漏到另一个平台**。
- **★定时作业有两个提示面**：cron 段落由 `platform_hints.cron` 管；最终响应落到哪个渠道，就再带上那个渠道的提示（`Delivery destination (<channel>)`）——所以给某渠道加的追加，对"定时投递到该渠道"同样生效。
- **★覆盖只在建提示时解析**（会话开始 + 压缩重建）：固定配置下字节稳定，**不做会话中途热改**。
- **判据**：同一 agent 多平台时，先问这段通知"跟平台还是跟会话"。**提升层**：工具（平台适配层）/工作流（多端投递）。触发词：platform_hints、append/replace、bare string、replace wins、malformed ignored、Delivery destination、cron 渠道提示。

## r1402C-3 · "连上"不等于"投得出去"：三种"看着像失败其实正常"要先排除，被准入拒掉的回合可能已经做过工（来源：docs.openclaw.ai `gateway/troubleshooting/channel-delivery-and-tools.md`，8,604 B，2026-12-17 r1402C 实拉；逐串命中 `If channel state is connected but message flow is dead, focus on policy, permissions, and channel specific delivery rules` / `DM policy (pairing, allowlist, open, disabled)` / `mention required` / `missing_scope, not_in_channel, Forbidden, 401/403` / `delivery.directPolicy: "block" intentionally suppresses DM delivery; a successful quiet result is also distinct from a delivery failure` / `A missing owner DM no longer skips execution: ordinary automation delivery records the unavailable route` / `A session event rejected by ordinary admission reports the reason. Resolve it before submitting another event, since a failed turn may already have performed work` / `Outbound messages already held by the durable delivery queue retain their own recovery policy` / `missing scratch does not skip the run` / `Do not restore retired agents.defaults.heartbeat settings to repair the job`）

- **★通道"已连接"只证连得上，不证投得出**：连上但没消息，查三处——**DM 策略（pairing/allowlist/open/disabled）、群白名单与 @ 要求、通道 API 权限/scope**；签名分别是 `mention required`、pending pairing、`missing_scope`/`not_in_channel`/`401/403`。
- **★三种"看起来失败、其实正常"必须先排除**：①`delivery.directPolicy:"block"` 是**有意抑制 DM**；②**安静成功 ≠ 投递失败**（成功但安静的结果与失败要分开记）；③缺 owner 的 DM **不再跳过执行**，只把路由记为不可达。→ 判据：先分清"没发"与"发了但没人看"，再动重试。
- **★被准入拒绝的回合可能已经做过工**：入站事件被普通准入拒掉会给出原因，**再提交前必须先把这一轮结清**（失败的一轮也可能已执行过部分动作），否则重复提交会把已发生的副作用再做一遍。
- **★已有耐久队列的消息走自己的恢复策略**：外发已进 durable delivery queue 的消息不归本次重试管；别用"重发"覆盖队列里的恢复。
- **★别拿退役开关修新问题**：不能靠恢复已退役的 `agents.defaults.heartbeat` 配置去修投递；空 scratch 会跳过不等于缺失 scratch 也跳过（两者判定不同）。
- **判据**：用户说"机器人不理我" ⇒ 先按策略/权限/通道规则三查，而不是先重启；说"任务没跑" ⇒ 先看 `activeHours`/`idleOnly`/`skipIfScratchEmpty` 是否按设计挡掉了。与 r1252B-1（入站去重与防抖）分工：那条管**消息进来**，本条管**消息出去与准入后残留**，重叠约 25%。
- **提升层**：工作流（投递排障顺序）／可复用 Skill（通道上线检查单）。触发词：connected but not flowing、directPolicy block、quiet success、missing owner route、admission rejected、durable delivery queue。

## §r1403B-3 · 结果记账五态与"安静检查"的可见性配对（来源：https://docs.openclaw.ai/automation/cron-jobs/payloads.md 56,503B 一手，2026-12-17 r1403B 实拉；逐串命中 `needs_attention` / `quiet checks` / `not a delivery retry queue`）

- **★一次运行只记一个结果，五态之一**：`no_change` / `progress` / `done` / `blocked` / `needs_attention`；**`no_change` 免摘要**，其余四种必须给 1–2000 字符的修剪摘要；重复提交同一结果会再回放，**第二个不同结果被拒**（记账是幂等的，不是追加日志）。
- **★可见性与状态成对**：`blocked` / `needs_attention` 的摘要**穿过 quiet checks 一直可见**，`progress` / `done` 则**清除该提示**。判据：把"卡住"和"进展"记成同一态，用户就分不清是该等人还是该等完成。
- **★安静检查与执行失败都不覆盖上次有效结果**：quiet check 通过、或本次运行失败，都**不覆盖**上次有意义的结果，也**不往会话追加结果样板**；上次有效结果随作业保存，作为下一次提示的有界上下文——**即使最终回复是静默的**。
- **★它不是投递重试队列**：`no_change` 只是让 runner 投递静默，**不承担重投**；要重投得走投递契约那条路径，两者不能互相顶替。
- 判重：`needs_attention` 全库 0；`skipIfScratchEmpty` 7/6 已在本技能既有小节，故不重复落地，只取"五态＋可见性配对＋不覆盖上次结果"。提升层：**工作流**（静默自动化的结果账本）＋**可复用 Skill**（消息自动回复的状态机）。触发词：五态结果、no_change 免摘要、needs_attention 保持可见、quiet check、上次有效结果、不是重试队列。

## r1404A-3 · 终态是"交付物"不是"状态更新"：静默令牌逐字判定，待决后代保留归属（来源：同上页 `cli/cron.md`，47,043 B，同轮实拉；逐串命中 `Isolated automation turns require a final deliverable rather than an interim status update` / `Recorded pending-descendant work retains ownership of the eventual answer; the scheduler does not infer completion or pending work from acknowledgment prose` / `only a completed final whose entire text trims to uppercase NO_REPLY` / `Reasoning the model closes with a tag such as </think> before that exact token counts as the same silent final` / `The terminal producer records this decision; delivery does not reparse the reply` / `A literal leading NO_REPLY\n strips that one control line and delivers the rest unchanged` / `Lowercase no_reply, NO_REPLY., quoted or JSON forms, and a trailing NO_REPLY after a report are visible text` / `ok (suppressed)` / `empty`, `silent`, `heartbeat`, or `channel_transform`）

- **★"我收到了 / 正在处理"不算交付**：隔离自动化回合必须有**终态交付物**；调度器**不从致谢散文推断完成**，也不从它推断还有待决工作。
- **★待决后代保留终态归属**：已登记的下游工作仍拥有最终答案的所有权，上游不能替它宣告完成。
- **★静默只有一个逐字开关**：整段文本 trim 后**全等于大写 `NO_REPLY`** 才抑制直发与兜底摘要；模型以 `</think>` 之类标签收尾后接同一 token 也算；**由终态生产者记录该判定，投递端不二次解析**。
- **★控制行与正文要分清**：字面**行首** `NO_REPLY\n` 只剥离这一行控制指令，其余原样投递；小写、带标点、引号/JSON 包裹、或报告末尾再出现 `NO_REPLY` 都属于**可见正文**。
- **★状态标签三分**：`ok (suppressed)`（有意抑制，附 `empty`/`silent`/`heartbeat`/`channel_transform` 原因）≠ `ok (not delivered)`（执行成功但真投递失败）≠ `delivery unknown`（未确认，含等不到响应头的 webhook 超时；**不宣称失败**，JSON 执行状态仍 ok）。
- **判重**：`ok (suppressed)`、`pending-descendant`、`strips that one control line` 均 0 命中；`deliverySuppressionReason` 库内 35 处（`ei-reliability`）只讲"有原因码"，本条补**逐字判定与三种状态标签的分界**，独有增量 ≥40%，合并保留。与 r1403B-3 五态分工：那条管**结果记什么**，本条管**终态怎样才算交付/静默**。
- **提升层**：工作流（静默自动化收尾）／可复用 Skill（终态判定检查单）。触发词：final deliverable、pending-descendant、trim 全等大写、leading control line、ok (suppressed)、delivery unknown。

## r1404C-2 · "刷新进度"是控制请求不是写入：accepted 只证受理，确认要等更新的卡；超时不取消工作、也不授权复工（来源：同上批次实拉 `tools/progress-card.md`，23,507 B，2026-12-17 r1404C；逐串命中 `it does not mean the card was updated` / `Clients confirm a newer card through the existing change event and read path` / `Retries with the same idempotencyKey preserve the original revision baseline and compare completed work with the latest saved card` / `a timeout does not cancel running work` / `An active agent receives the request at its next supported steering boundary without interrupting a running tool or answering a pending question` / `refreshing does not authorize it to resume stopped work or change the task goal` / `The control request and standalone refresh output remain hidden from chat, including reloaded history` / `If the parent has yielded while subagents continue working, refresh uses a separate status-only turn in the parent session`）

- **★受理 ≠ 已更新**：`progressCard.refresh` 返回 `{runId, status:"accepted", revision}` 只是**收下请求并给出基线修订**；客户端要靠**变更事件 + 读路径拿到更新后的卡**才算确认。
- **★同键重试保基线**：同一 `idempotencyKey` 重试**保留原修订基线**，并把已完成工作与**最新已存卡**比对；换键重试会丢基线、可能把已对账的步再算一遍。
- **★超时不取消工作**：刷新请求失败或超时**不停正在跑的任务**；要停得走停止/取消路径。
- **★只在边界注入，不打断**：活动中的 agent 在**下一个支持的转向边界**收到请求，**不打断正在运行的工具、也不代答待批问题**；无法转向时**等一个只做状态的轮次**。
- **★刷新的权限边界**：空闲 agent 只能用**只读上下文工具 + `progress_card`** 更新卡；**刷新不授权恢复已停的工作或改目标**；用的是该会话既有写权限，仪表盘/悬浮卡位置只读。
- **★对账要隐藏、父已让位要单开**：控制请求与独立刷新输出**不进聊天记录（含重载历史）**；父回合已让位给子代理时，刷新在父会话里**单起一个只做状态的轮次**。
- **判重**：`it does not mean the card was updated` 0 命中；`idempotencyKey` 库内 25 处讲通用幂等键，本条补**刷新特有的基线/事件确认/不授权语义**，独有增量 ≥40%，合并保留。
- **提升层**：工具（refresh 三返回语义）／工作流（进度对账）。触发词：accepted ≠ updated、revision baseline、same idempotencyKey、timeout doesn't cancel、status-only turn、hidden control request。

## r1508B-2 · 没有"逐 token 流"这回事：块流与预览流是两层，各自合并、各自结算（来源：docs.openclaw.ai `concepts/streaming.md`，34,481 字符，2026-12-21 r1508B 实拉；逐串命中 `There is no true token-delta streaming to channel messages` / `Rapid provider deltas are coalesced before channel preview callbacks and worker preview snapshots, with a 75 ms cadence` / `Message boundaries and final settlement flush pending text` / `An answer delta or attempt-level finishing signal alone does not mark the session idle` / `Approval status takes precedence while a tool is waiting for operator action` / `blockStreamingDefault` / `text_end` / `message_end` / `streaming.chunkMode: "newline" splits on blank lines (paragraph boundaries), not every newline` / `The flat *.chunkMode / *.blockStreaming / *.blockStreamingCoalesce spellings are rejected by validation`；全库 `75 ms` 0 · `blockStreamingBreak` 0）

- **★两层流别混为一谈**：块流（把**完整的块**当普通消息发出去）与预览流（先发一条临时预览再编辑/追加）是两套独立机制，**都没有 token 级增量**；块流默认 `off`。→ 判据：用户抱怨"字一个个蹦出来很卡"时改的是预览层节奏，抱怨"半句话被切成多条"时改的是块流边界——调错层等于没调。
- **★合并节奏是 75 ms，边界与结算才强制冲刷**：provider 的快速增量在进入渠道预览回调前被合并（75 ms 一档），但 `message boundaries and final settlement flush pending text`；provider 停顿会让最后一段半截一直悬着等下一个事件。→ 判据：**"最后一句话迟迟不出现"是合并等待，不是丢包**；最终回复与存下来的 transcript 一定是完整文本。
- **★切块策略按"段落"还是"长度"是两件事**：`chunkMode: "newline"` 只按**空行**（段落边界）切，超长才回落到按长度；默认 `"length"`；各渠道还有硬上限（如 WhatsApp 4000）与软行数上限（如 Discord 17 行防裁切）。→ 判据：长文被硬切在句中先看 `chunkMode`，再看渠道 `textChunkLimit`；两者不是一回事。
- **★"还在流"不等于"还在忙"**：单条回答的 delta 或"尝试层结束"信号都不足以把会话标成空闲；会话列表/侧栏活动要等整轮结算，工具等人工审批时**审批状态优先级最高**。→ 判据：做"忙/闲"指示灯或自动回复时，别把首个 delta 当开工、别把 delta 停止当完工。
- **★旧扁平配置键会被校验直接拒**：`*.chunkMode` / `*.blockStreaming` / `*.blockStreamingCoalesce` 必须写成嵌套形状（`channels.<id>.streaming.{chunkMode,block.enabled,block.coalesce}`），迁移用 `openclaw doctor --fix`。→ 判据：升级后"配置突然不生效"多为键形变更，先跑 doctor 再改代码。
- **与 §r1239B-3（工具间隙插话）分工**：那条管输入时机，本条管**输出节奏与结算**。→ **提升层**：工作流（消息呈现节奏）/ 工具（流式与切块配置）。触发词：block streaming、preview streaming、no token delta、75 ms coalesce、settlement flush、chunkMode newline、textChunkLimit、approval precedence、doctor --fix。

## r1530A-3 · "正在输入"是一次承诺：无提及的群聊必须真有可见活动才亮灯、静默 token 不算活动、自动续写即使 instant 也要等可见文本 · 来源：concepts/typing-indicators，r1530 实拉

- **★亮灯时机按"有没有人会被打扰"分档，不按"有没有在跑"分档**：私聊与带提及的群聊一进模型循环就亮；**没被提及的群聊要等真有用户可见的活动**才亮。判据：**在群里"没点到你却先亮灯"= 抢注意力**，比不回复更招人烦。
- **★静默 token 不算活动**：像 `NO_REPLY` 这类"我决定不说话"的产物，在 `message` 模式下不触发亮灯。判据：**"决定沉默"这件事本身不该被看见**——一圈指示灯最后什么都没说，是典型的假承诺。
- **★自动续写（含目标延续）即使配成 instant 也要等可见文本**：这一条优先级高于"仅消息工具回复立刻亮灯"。判据：**会话续写没有请求者在等**，先亮灯只是空转；但一旦开始出文本，工具活动可以维持灯亮，不能反过来起灯。
- **★后台活动一律不亮灯**：会话事件、心跳类后台任务抑制指示灯。判据：**灯亮等于"有人在为你干活"**，后台巡检不是为你干活。
- **★保活的归属要清楚：等子任务时由父回合统一保活，一个 chat 一盏灯**：从 spawn/yield/steer 开始，到最后一个被等的子任务结束（完成/失败/被杀/超时）、请求者被重置或改绑、网关关闭、或 agent 超时才停。静默模式与收集模式的子任务**不**起灯。判据：**每个子任务一盏灯会让群聊闪烁**，也让人误以为有多个人在并发回复。
- **★单次失败不撤灯，连续五次才停**：调用失败不该表现为"闪烁后再无反应"；有意停止不算失败。刷新节奏默认 6 秒，且这是**刷新**频率、不是**起始**时机。判据：**把刷新频率当启动时机调，会得到"永远慢半拍"的灯**。
- **提升层**：工作流（异步回复的可见性承诺）/ 可复用 Skill（指示灯与进度信号设计）。触发词：typingMode never/instant/thinking/message、NO_REPLY not activity、group without mention、background events suppress、one keepalive per chat、five failures in a row、refresh cadence not start time。

## r1531C-2 · 跨通道发消息的四个不变量：按"最终载荷"量长度、前缀不拆、样式跨块重开、装不下的结构要摊平不许藏 · 来源：concepts/markdown-formatting，r1531 实拉

- **★长度要按"最终载荷"量，不是按源文本量**：`renderMarkdownIRChunksWithinLimit` 以**传输通道的尺寸单位**测量渲染后的载荷，**含转义与链接重写**带来的膨胀；另一个函数只限 IR 文本。判据：**按源文本算长度，一定会在最坏通道上超限**——一个 URL 被改写成 `<url|label>` 就多出十几个字符。
- **★切块不切"前缀"，代码块整块走**：围栏代码块整块保留并补一个尾换行，否则通道渲染不出闭合围栏；列表与引用的前缀属于 IR 文本，所以永不从中间切开；段落、标题、列表项内的代码块在 IR 里保持分离（包括引用列表项里的段落）。
- **★行内样式跨块要"重开"**：样式绝不跨块切开——渲染器在下一块开头重新打开未闭合的样式。判据：**分块之后还能看见"一半加粗"就是这条没做**。
- **★结构装不下时要"摊平"，不能"隐藏"**：`<details><summary>` 折叠块只在支持它的面上渲染成原生折叠（Control UI、开了 richMessages 的 Telegram）；其它通道把每个折叠块摊平成 `**Summary**` + 正文，**一行都不许丢**。判据：**降级的目标是"信息不丢"，不是"界面好看"**——宁可长，不可藏。
- **★表格有四种降级形态，默认是代码块**：`code`（对齐 ASCII 表格塞进代码块，全局兜底）、`bullets`（每行转 `label: value`）、`block`（通道原生支持才用，否则回落 `code`）、`off`（不解析，原样透传）。各通道默认不同（Matrix `block`、Mattermost `off`、Signal/WhatsApp `bullets`、Telegram `block`）。判据：**表格是最容易在窄屏上炸掉的结构**，必须按通道给默认值，而不是指望一种渲染走天下。
- **★链接策略按通道分派，且"标签等于 URL 时不重复"**：Slack 用 `<url|label>`、Telegram 用 `<a href>`、Signal 用 `label (url)`（标签已等于 URL 则只留一个）。判据：**同一段 Markdown 在不同通道的最终字符数不同**——这直接决定上一条的预算怎么算。
- **判重**：`system/smart-message-autoreply` §r1508B-2 管"块流/预览流两层与结算、chunkMode 按段落还是按长度"；本条管**渲染后长度计量、前缀与样式不拆、折叠摊平、表格四模式**，重叠约 35%。
- **提升层**：工具（通道渲染与分块）／工作流（跨通道发长文）／可复用 Skill（多通道文案适配清单）。触发词：chunk within final payload、escaping and rewritten links、fence kept whole with trailing newline、prefix never split、style reopened、details flattened not hidden、table modes code/bullets/block/off、label equals URL。

## r1532A-1 · 忙时的消息按"四态"处置，`cap` 只管给几轮不管模型读什么，协作 steer 只借道不借权 · 来源：docs.openclaw.ai `concepts/queue`（35,693 B），r1532A 实拉

- **★四种处置各有代价，选的是"用户体验 vs 失控风险"**：`steer`（注入正在跑的回合，工具执行中也注入）/ `followup`（不打断，排到本回合之后的独立回合）/ `collect`（静默窗后把兼容消息合并成**一个**后续回合）/ `interrupt`（中止当前回合跑最新一条，且这次取消**不**通过重启恢复续跑）。默认 `steer`，但 Slack 私信默认 `followup`（第二条消息该有自己的回合）。→ 判据：**先问"这条新消息是要改变正在做的事，还是要另起一件"**——要另起却用了 `steer`，等于让第二件事篡改第一件。
- **★steer 不换权限：借的是同一套身份与工具面**：原文 `The active execution keeps its original authority; steering does not give each message its own tool policy`，并明写开着协作式 steer 时 `This lets Bob influence actions using permissions Alice has that Bob does not`。→ 判据：**多人在同一会话里能 steer，就把"谁能用谁的权限"写进配置**；默认值可以宽松，但必须知道这是个授权面，不是聊天体验开关。
- **★已在飞的并行批次不会被 steer 掐断**：第一批可执行调用会先起跑，之后的顺序尾巴才能被跳过；steer 到达前已发射的并行批次**永不**跳过，而"steer 在等时新起的批次"降级为串行、只允许第一条起跑；每批结算后先查 steer 再进 stop hook，并把消息在**工具结果之后、下一次模型决策之前**可见。→ 判据：**想"立刻改方向"就接受"当前批次跑完"**，否则会得到"一半旧方案一半新方案"的半成品。
- **★`cap` 决定"给几轮"，不决定"读什么文字"**：`drop: "summarize"`（默认）把最老的溢出消息**合并成一个回合**整文送入（每条保留全文与自己的发送者），原文 `The cap decides how many turns a backlog gets, never which text the model reads`；`drop: "new"` 直接拒最新一条；`drop: "old"` 丢掉的最老消息**模型永远读不到**，只收到一条会话级通知：`Dropped 2 queued messages ... Latest sender: "Ana"`，**不含正文**，且网关重启就丢。→ 判据：**"洪峰来了别丢内容"要选 summarize，代价是一个超长回合要靠压缩兜住**；选 old 就是在赌没人会问"刚才那条呢"。
- **★排到队尾不等于没在等：`queueDepth=0` 也可能是排队中**：会话信箱深度与全局车道占用是**两个计数**，`queueAhead` 记的是**入队时**的积压、不是优先级与老化之后的实际入场顺序；前台相对普通有 ≤15 s、相对后台有 ≤30 s 的**有界**插队头程，超过就不许再超车，且**运行中的回合永不被抢占**。→ 判据：**别把"队列深度 0"当作"没等"**；也不要用入队积压预测还要等多久。
- **★排队也要立刻给反馈**：打字指示器在**入队瞬间**就点亮（通道支持时），等待期间用户看到的是"在处理"而不是"死机"。
- **判重**：本条管**忙时四态处置、掩蔽策略的正文可见性、协作 steer 的授权面、排队计数的两个口径**；与 §r1252B-1 入站去重、§r1508B-2 两层流与 chunkMode、§r1531A-3 主会话通知合并不同轴，重叠约 30%。
- **提升层**：工作流（会话背压处置）／可复用 Skill（忙时消息处置决策单）。触发词：steer/followup/collect/interrupt、cap 只管轮次、drop summarize vs old、Dropped N queued messages、协作 steer 借权限、queueAhead 非预测、queueDepth=0 仍在排。

## r1533C-2 · 插队只在"调用边界"生效：顺序批每调一个查一次、并行批不设检查点，被跳过的调用必须有配对事件与合成结果 · 来源：docs.openclaw.ai `concepts/queue-steering.md`（29,368 B），2026-12-22 r1533C 实拉；逐串命中 `In sequential mode, OpenClaw launches the first executable call without checking steering` / `In parallel mode, OpenClaw prepares and launches calls together without a steering checkpoint` / `A steer that arrives after a parallel batch launched never skips it` / `Every skipped call receives paired tool start/end events and a synthetic result` / `Skipped to process an incoming message.` / `A timeout without proven withdrawal remains non-replayable`

- **★两种批次两种检查点**：顺序模式下**第一个可执行调用照样发出、不检查**，从这条助手消息已有调用开始后，**每个后续调用前**都检查（含异步解析、参数校验、预执行钩子之后）；并行模式**整批一起发、没有检查点**。
- **★"已经有人在等"会改写批次形态**：若批次启动时已有 steer 在等，则该批**降为顺序执行**——第一个仍启动，未启动的尾部可被跳过；但**已被模型响应取走的 steer 不算在等**，排在它后面的也不算，两者都在该批之后到达模型；**批次已启动后才到的 steer 永不跳过该批**。
- **★跳过必须留痕且必须成对**：被跳过的调用要有**配对的 start/end 事件**与**合成结果** `Skipped to process an incoming message.`，界面标 Skipped，让模型知道"这个工具没跑"；否则模型会基于假结果继续推理。
- **★排空位置固定在工具结果之后**：批次结算后在**停止钩子或下一次模型调用之前**再检查一次 steer，把排空的原文附在工具结果之后、下一次 LLM 调用之前。
- **★交付截止只有"被证明撤回"才可重放**：调用方要截止时间时，只有运行时**证明它移除了那条确切的排队消息**，才把输入退回 followup 队列**原位**；**超时但未证明撤回的一律不可重放**（运行时可能仍会消费）；`runtimeReason` 至少分 `tool_boundary_timeout`（有工具仍在跑）与 `transcript_commit_timeout`（无活跃工具但缺回执）。
- **★与 §r1532A-1 的分工**：那条讲"四种忙时处置各自的代价"，本条讲**处置发生在哪个调用边界、以及被跳过时如何留证**；重叠约 35%，增量在检查点位置与跳过语义。
- **提升层**：工作流（长工具链中途插话）／工具（跳过事件与合成结果契约）／可复用 Skill（插入点验收清单）。触发词：steering checkpoint、parallel batch、跳过合成结果、proven withdrawal、runtimeReason。

## r1536A-3 · 附件投递是带校验的协议不是拼文本：远端只认公网 https、本地三种路径形态、`MEDIA:` 必须独占一行（来源：docs.openclaw.ai `reference/rich-output-protocol.md`，4,637 B，2026-12-22 r1536A 实拉；逐串命中 `Public … URLs only. … loopback, private, and internal hosts are rejected` / `Absolute, workspace-relative, or ~/ paths` / `must use structured attachment fields, not text commands` / `In automatic visible-reply mode, the model can put MEDIA: and the file reference on their own line` / `These remain ordinary text and do not attach media` / `Double-quote a reference when punctuation belongs to its path or URL` / `With messages.visibleReplies: "message_tool", MEDIA: lines do not work` / `appears in a streamed block and in the final reply, OpenClaw delivers it once` / `Markdown images stay text by default. A channel can choose to send them as media`）

- **★远端附件只认公开 `https:`**：`http:`、回环、私网、内网主机一律拒；本地附件支持**绝对路径 / 工作区相对 / `~/`** 三种形态。跨执行主机的文件必须先作为受管附件投递，否则报附件错误。
- **★工具与流式输出必须走结构化字段**：工具、插件、浏览器输出、消息动作、流式块一律用 `mediaUrl` / `mediaUrls`，或 `media` / `attachments` 字段，**不能**在文本里写指令假装投递。
- **★`MEDIA:` 行的三条硬约束**：只在"自动可见回复"模式生效；必须**独占一行**（可加粗、斜体、反引号）；同一行还有别的字就是普通文本，不投递。路径或 URL 里含标点时要**双引号**包住（`MEDIA:"https://…?token=ends,"`）。
- **★切到 `message_tool` 模式后 `MEDIA:` 直接失效**：此时必须显式调 `message(action=send)` 走附件字段——同一个技能换模式就换投递方式，别照抄旧写法。
- **★同一个 URL 只投一次**：流式块与最终回复里出现同一 URL，只算一次投递；Markdown 图片默认仍是**文本**，是否当媒体发由渠道决定（Telegram 会发）。
- **判据**：投递前自检三问——URL 是不是公网 https？路径是不是三种合法形态之一？`MEDIA:` 是否独占一行且没被别的字包着？
- **提升层**：工具（投递字段与路径校验）／工作流（跨渠道交付前的三问自检）。

## r1543B-1 · 群聊门控的剩余边界：正则提及、DM 历史三级优先、message_tool 的兜底问询（来源：docs.openclaw.ai `gateway/config-channels/mention-gating-and-history`，5,322 B，2026-12-23 实拉）
- **★提及有两类来源，且"没有可识别提及"时反而不要求提及**：原生 @ 与 `agents.entries.*.groupChat.mentionPatterns` 正则并列；**非法或不安全的 pattern 被忽略**；某频道既无原生 @ 又没配 pattern 时，**不要求提及**。→ 判据：群聊"怎么叫都不应"先看这个频道到底有没有提及机制，而不是先怪模型。
- **★DM 历史限制是三级优先且只影响"看到多少"**：`dms.<id>.historyLimit` > `dmHistoryLimit` > 无限制，**第一命中即止**；它**不删除已存消息**；**账号级 `dms` 映射整体替换频道级 `dms` 映射**，所以账号下要重抄仍需保留的条目；对**共享主会话的 DM 与原生运行时（如 Codex 自行管历史）无效**。
- **★补充上下文会突破配置条数**：Telegram 按 user ID 另取最近消息、会话按 `session.identityLinks` 取，两套键都要设才都限；**回复上下文与已保存的压缩摘要会让实际条数超过配置值**。→ 判据：条数超了先查"有没有第二套取历史的键"，别直接调小。
- **★`message_tool` 模式下未回会再问一次**：该回未回时框架**再问模型一次**，仍失败则聊天里显示固定句 `No answer was returned. Ask again if you still need one.`；**若工具策略挡住 `message` 工具，回复会自动改走自动发帖，并由 doctor 报 warning**。群内"打字了却不说话"的日志特征是 `dispatch complete (queuedFinal=false, replies=0)`。
- **★自聊模式例外**：把自己的号加进 `allowFrom` 后**忽略原生 @，只认文本 pattern**。
- **判重**：与 r966A2-1/2/6（房间事件、requireMention 吞消息、profile 缺 message 工具）重叠约 50%，本条保留的独有增量是**正则提及与"无提及机制即不要求"、DM 三级优先与账号 dms 整体替换、补充上下文突破条数、message_tool 再问一次与自动回退**。**提升层**：工作流（群聊发言策略）／工具（条数与提及配置）／可复用 Skill（群聊沉默排障顺序）。

## r1545B-2 · 三个探针各证一件事，quiet ≠ 健康

来源：docs.openclaw.ai `gateway/health.md`（14,986 B，2026-12-23 r1545B 实拉）。

- **三对端点不可互替**：`/health`、`/healthz` 只证 HTTP 服务活着（进程存活与重启决策）；`/startup`、`/startupz` 只证启动完成且未在关停（不看通道）；`/ready`、`/readyz` 才证"能接新会话且已配置的通道账号可用"。**`healthz` 与 `startupz` 都不证明它真能干活**，门禁只看 `readyz`。
- **启动期端口会短暂关闭**：启动中、关停后、重启瞬时会拒连，**一次 connection refused 不等于卡死**；反代在重启期只能对页面请求返错误页，API 与 WebSocket 必须放行。
- **`/startupz` 503 要读 body**：`status: "starting"`（含 `pendingReason: "agent-database-inspection"`）或 `draining`；200 才是 `started`。查是哪个进程作答可用 loopback 加 `X-OpenClaw-Startup-Boot-Id: 1`、不带凭据与 Origin，返回的 `gatewayBootId` 与 WebSocket `hello-ok` 同值。
- **`readyz` 的 `failing` 是点名修法**：`agent-database:<id>` 只影响该 agent（看 `agentDatabases`），`child-runtime` 表示运行中 Node 被升级/移除，`state-database`、`plugin-reload` 各有专页，通道名则查 `channels status --probe`。
- **会话行不证明通道在线**：`sessions.list` 读的是存量会话，provider 可能早已重连而还没有新会话行。
- **出得去不等于进得来**：通道能发不能收时 `channels status` 会报 "cannot admit inbound events; its durable ingress queue is unavailable"，网关自愈重启并记 `health-monitor: restarting (reason: ingress-unavailable)`；反复重启要修队列错误（例如插件缺 `openChannelIngressQueue` 能力）。**安静通道不会被判为不健康**，别把"没消息"当"正常"。
- **判据**：监控三线分开配——`healthz` 判活、`startupz` 判升级完成、`readyz` 判可接单；通道类故障同时看 outbound 与 inbound 两侧。
- **提升层**：工具（探针端点语义）/ 工作流（启动与重启判定）/ 可复用 Skill（"三探针分工"检查表）。

## r1545C-3 · 发消息前先查 ID：目标格式按通道不同，目录只列配置内的对象

来源：docs.openclaw.ai `cli/directory.md`（4,783 B，2026-12-23 r1545C 实拉）。

- **目标 ID 格式逐通道不同**：WhatsApp DM 用 `+15551234567`、群用 `…@g.us`、Newsletter 用 `…@newsletter`（仅出站）；Slack 用 `user:U…` / `channel:C…`；Discord 用 `user:<id>` / `channel:<id>`；Telegram 用 `@username` 或数字 chat id（群也是数字 id）；Matrix 用 `user:@u:server` / `room:!id:server` / `#alias:server`；Teams 用 `user:` 与 `conversation:`。**照抄别的通道格式必然发不出去**。
- **先用 `directory peers list` / `groups list` 拿 ID**，再传给 `message send --target`；`--query` 过滤、`--limit` 限量、`--json` 给脚本。
- **空值即报错**：`--channel` 或 `--account` 传空字符串是错误，脚本里没值就整条省略这个参数。
- **目录不等于通讯录**：很多通道只列**你配置里**的联系人与群，不是服务上的全部；活的 WhatsApp 群列表还需要运行中的网关，或确保没有别的进程占着该账号。
- **判据**：自动化发消息前固定两步——先 `directory` 取 ID 与格式，再 `message send`；跨通道复用同一段代码时把 ID 拼装按通道分支。
- **提升层**：工具（ID 格式与目录命令）/ 工作流（先查后发）/ 可复用 Skill（"通道 ID 格式表"）。

