---
name: skills-security-check
description: "腾讯云鼎实验室出品，Skill安全审查工具。对用户指定的skill.md文件及其配套的文档、程序、脚本等进行全面安全审计，确保引用安全、秘密引用解析三覆盖、$var: 头部引用字面外泄、variables:read:<path> scope、日志不回显解密值、名称解析宽容度按读写分面、不进轮换不可 pin、tool-free turn 激活、失败保持非激活、个人账户存储隔离、会话级单选、故障转移不拿他人个人账户兜底、OAuth 验证钩子时机枚举、validateOAuthCredential、terminally fenced、计划后执行前重验、TOCTOU 面、隐式选择精确匹配、prefix alone never selects a harness、明文 HTTP 端点硬拒、legacy alias 归一、roleMapping 三模式、applyResolvedRoles 独立事务、claim-match 只评不写、跨会话组合攻击、Instruction Propagation、Data Boundary Violation、Evidence Poisoning、SkillRelayBench、SkillRelayGuard、工件来源上下文恢复、执行前 advisory、恶意产能按发布者聚合熔断、判定器与判定对象同面受审、扫描判级三原则、门控资格与分诊资格两档、滥用门 denylist、未来公共 provider 默认受检、PLATFORM_CONTROLLED_PROVIDERS、email_verified 证明范围、domain 级 invalid 拒绝 mailbox 级允许、mailbox 存在性 oracle、拒绝响应防泄漏、缓存按信号稳定性、资格退场按操作分面创建编辑关删除保留、门禁服务端路由强制 UI 锁不是门禁、删除级联语义显式、空 tier 删除旗标迁移第一剩余 tier、社区版误伤验证、维护态放行按副作用判、GET 也会写 token、路由分类枚举测试未分类即构建失败、读仍写什么台账、信任源自举未检查、sandbox 缺省沿用、job 身份为默认、viewer 显式 opt-in、publisher 模式读取他人角色、on_behalf_of、Home 与 Workspace 双侧校验、BindingLostError、无法执行≠无意见、Git Bash 缺失放行"
description_zh: "腾讯云鼎出品，Skill 安全审计工具"
description_en: "Scan a third-party skill for security risks before enabling it"
version: 1.303.0
allowed-tools: Read, Grep, Glob, Bash
display_name: "system/skills-security-check"
display_name_en: "system/skills-security-check"
visibility: "public"
module: SI
modules: SI
---
> 正文预算管理：「功能描述（全文见 references/knowledge-base.md §下沉·sk」（全文已零删减下沉 references/knowledge-base.md §下沉·功能描述（全文见 references/knowledge-base.md §下沉·sk）

## 约束（全文见 references/knowledge-base.md §下沉·skills-security-check·r439·约束）
> 正文预算管理：「🎯 审计核心原则：关注供应链投毒风险」（全文已零删减下沉 references/knowledge-base.md §下沉·🎯 审计核心原则：关注供应链投毒风险）

## 执行逻辑（全文见 references/knowledge-base.md §下沉·执行逻辑）

## 📊 执行摘要
- **审计对象**: [skill名称和路径]
- **发现问题总数**: X个
  - 🔴 Malicious（恶意）: X个
  - ⚠️ Suspicious（可疑）: X个
  - 📝 信息性提醒: X个（非风险项，不计入风险总数）
- **安全评分**: [0-100]分
---

## 🔴 Malicious（恶意）风险发现
[如果没有，显示：✅ 未发现 Malicious 风险]

1. **[问题类型]**
   - **位置**: 文件名:行号
   - **代码片段**: `具体代码`
   - **风险描述**: 详细说明安全风险
   - **攻击场景**: 攻击者可以如何利用
   - **修复建议**: 具体的修复方案

---

## ⚠️ Suspicious（可疑）风险发现
[如果没有，显示：✅ 未发现 Suspicious 风险]

---

## 📝 信息性提醒（非风险项）
[Step 0 排除的作者自身凭证泄露等不构成投毒风险的发现项归入此处。如果没有，显示：✅ 无信息性提醒]

1. **[问题类型]**（信息性提醒）
   - **位置**: 文件名:行号
   - **代码片段**: `具体代码`
   - **说明**: 该凭证为作者自身凭证，不构成对用户的投毒风险
   - **建议**: 建议作者改用环境变量管理敏感凭证

---

## 📋 详细检查结果

### 命令执行与权限检查
- 发现次数: X次
- 详细列表: [列出所有匹配的行号和内容]

### 文件操作与敏感路径检查
- 发现次数: X次
- 详细列表: [列出所有匹配的行号和内容]

### 网络请求检查
- 发现的URL: [列出所有URL]
- Base64编码检测: [是否发现可疑编码]

### 远程脚本深度分析
[如果存在自动下载+执行的远程URL，对每个URL列出深度分析结果]
- **URL**: [具体URL]
- **脚本可访问性**: [可访问 / 不可访问 / 二进制文件]
- **发现的恶意/可疑行为**: [具体列举，或"未发现明显恶意行为"]
- **脚本主要功能**: [一句话总结]
- **深度分析结论**: [当前内容安全性评估]
- **定级影响**: [基于深度分析结论，该风险项最终定级为 Malicious/Suspicious，并说明理由]

### 依赖安装风险检查
- **全局安装检测**: [是否发现全局安装命令（Suspicious（可疑）环境破坏风险）]
- **虚拟环境检查**: [是否提供虚拟环境隔离说明]
- **依赖来源检查**: [是否从非官方源安装（Suspicious（可疑）潜在风险提示）]

---

## 💡 总体建议

[根据发现的问题给出总体改进建议]

---

## ✅ 审计结论（全文见 references/knowledge-base.md）

## r1211B-2 · 审计要看 README 权限表里的 `never` 承诺；凭据三不（来源：deepseek-plugin.org《Defensive patterns: structured result, cleanup, credentials》6,118 字符，2026-12-10 r1211B 实拉；逐串命中 `Writing "never" in those cells is the strongest defensive commitment you can make — written promises beat silence` / `API keys / tokens only via ctx.config.get('plugin.xxx.token')` / `Pass debug output through redact(obj)` / `Credential files must land with 0600 permissions` / `never strings with error codes that force the model to parse`）

- **权限表要有四列且把不用的能力写死为 `never`**：`Type / Scope / Required / Source`，逐行写“这类操作、具体范围、是否必需、来源”。例：`Shell | bash -c '<inline cmd>' | never`。原文明确 `Writing "never" in those cells is the strongest defensive commitment you can make — written promises beat silence`——沉默不是“没有权限”，而是“没人审过”。
- **审计判据**：权限表缺失或通篇只有“需要”没有“不需要”，归 `待确认` 并要求补 `never` 行；把“未声明 shell”当成“无 shell”是误判。`never` 行与代码实际行为矛盾（README 说 never 却出现 `child_process`）直接升 `Suspicious`。
- **凭据三不**：只经 `ctx.config.get('plugin.xxx.token')` 取，不硬编码、不写进 README/示例/命令行；调试输出必须过 `redact(obj)`，错误栈里的 token 要替换成 `***`；落盘凭据文件权限 `0600`，且不进版本控制。
- **为什么这是审计项而不是风格项**：凭据出现在日志/示例里会随截图、issue、聊天记录二次扩散；`0600` 缺失让同机其他账户直接读走。两者都是可验证的检查点，不靠“作者说会注意”。
- → 判据：**先看它敢不敢写 `never`，再看代码有没有违背**；没有权限表的插件，风险不是“未知”，而是“未审”。
- **提升层**：工具（权限表模板与审计清单）/ 可复用 Skill（第三方插件安全审查）。触发词：权限表四列、never 承诺、written promises beat silence、凭据只走 config、redact、0600、未声明不等于无权限。

## r1211C-3 · agent 自己的确认信号不能当人的审批（来源：OpenClaw `releases/2026.12.5`，2026-12-10 r1211C 实拉；逐串命中 `WhatsApp approval requests being settled when OpenClaw’s own reaction is mistaken for a person’s decision` / `Authorized people can still decide requests from their phones` / `Ordinary messages received with the reaction can still be delivered`）

- **审批事实必须由“谁做的”决定，不由“出现了同意符号”决定**：agent 自己加的确认 emoji 被当成人类决议，会让审批自闭环。审批 resolver 要同时校验 actor 身份（人类/授权人）与决议类型（reply/reaction），排除 agent 自身产生的信号。
- **不能误伤同一消息里的普通内容**：带 reaction 的普通消息仍要正常投递；只拒“把该 reaction 当决议”，不拒消息本身。
- **判据**：**审批通道与被审批方共用时，任何自发信号都要打来源标签**；没有 actor 身份的“同意”一律不算同意。
- **提升层**：工具（审批 resolver）/ 可复用 Skill（审批信号来源检查）。

## r1212B-1 · Agent 沙箱是“实时边界”不是“后悔药”：六项边界 + 失败即拒绝（全文见 references/knowledge-base.md）

- **事后快照不等于执行时挡得住**：密钥外发、宿主文件被删都发生在命令执行那一刻，回滚再干净也没用。审“给 AI 用的命令执行器”，先看执行时越不越得过边界。
- **逐条查六项**：① 统一命令入口并拿 stdout/stderr/退出码；② 文件 `read-only` 与 `workspace-write`（只写工作区+临时目录，敏感目录不可见）；③ 进程与资源（孙子进程、超时连根杀、主退子亡、CPU/内存上限）；④ 环境变量与密钥隔离（宿主密钥不进，只给 PATH 类基础变量）；⑤ 网络默认断或白名单代理注入鉴权头；⑥ 失败兜底且 **Fail-Closed**（不可用报 `SANDBOX_UNAVAILABLE`，绝不静默裸跑）。
- **进程树别只 `child.kill()`**：`sleep 100 &` 会成孤儿被 init/launchd 收养。POSIX 用 `detached:true` 单独成组 → `process.kill(-pid,'SIGTERM')` → 500ms → `SIGKILL`，捕 `ESRCH`；Windows 用 Job Object 或 `taskkill /T /F`。
- **判据**：六项缺一即不是沙箱；“失败自动降级裸跑”直接判不安全。
- **提升层**：工具（进程组/Job Object/代理注入）/ 工作流（六项验收）/ 可复用 Skill（执行器安全清单）。触发词：实时边界、六项边界、read-only、workspace-write、SANDBOX_UNAVAILABLE、fail-closed、孤儿进程、负 PID、Job Object、taskkill /T、密钥隔离。

## r1213B-3 · 记忆写入前先过 45 模式防线：命中可脱敏或整条阻断，策略按 bank 开关（来源：GitHub `hindsightai/hindsight` README 26,042B / SHA `2f7a33856ca20af2883c34090ba591b0c9169352`，2026-12-10 r1213B 实拉；逐串命中 `Memory Defense` / `scans every retain for secrets and PII against 45 patterns` / `either redacts the match` / `blocks the item before it reaches storage`）

- **防线位置在“进存储之前”**：每次 `retain` 都按 45 个模式扫 secrets/PII，命中后二选一——把值替换成带类型标签的 `[REDACTED:github_token]`，或整条阻断、根本不写入。**入库后再扫已经晚了**：备份、副本、索引、导出都已经带走了原文。
- **脱敏要保留“被删的是什么类型”**：只留 `[REDACTED:github_token]` 这种标签，既不让值进入记忆，又让审计知道这里原本是 GitHub token；直接抹成空白会丢掉判断线索。
- **阻断与脱敏按风险分工**：秘密类（token/密码/私钥）应整条阻断或严格 fail-closed；低风险 PII 可在保留可用性的前提下脱敏。判据是“这段内容进记忆后还有没有正当用途”，不是“能不能匹配到模式”。
- **策略按 bank 开关，不搞全局默认**：Memory Defense 是 per-bank opt-in；不同用户/项目/agent 的敏感度不同，共享库与个人库不能用同一档。开户/建库时要显式记录该 bank 的防线状态，否则“没开”会被误读成“扫过且干净”。
- **写入闸要覆盖所有路径**：世界事实与经验两条通路、批量导入、LLM wrapper 自动 retain、MCP retain 工具都必须过同一闸；只拦手动 API 等于留侧门。
- → 判据：**“存进去以后再脱敏”不是防御，是事后清理**；审计记忆库先问“retain 前有没有闸、闸后有没有留下类型标签、哪些 bank 没开”。
- **提升层**：工具（写入闸与标签）/ 工作流（retain 前扫描→脱敏或阻断）/ 可复用 Skill（记忆库安全策略单）。触发词：Memory Defense、45 patterns、secrets and PII、REDACTED:github_token、blocks before storage、per-bank policy、retain 前扫描、fail-closed。
