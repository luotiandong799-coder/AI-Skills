---
name: skills-security-check
description: 对指定 SKILL.md 及脚本/文档做腾讯云鼎口径的引用与供应链安全审计：秘密解析、日志回显、权限隔离、OAuth/TOCTOU 与提示注入。适用：安装前审查单个第三方技能包。不适用：全链路运行期安全治理与 Web 渗透项（转 si-safety）。
description_zh: 腾讯云鼎出品，Skill 安全审计工具
description_en: Scan a third-party skill for security risks before enabling it
version: 1.0.3
allowed-tools: Read, Grep, Glob, Bash
display_name: system/skills-security-check
display_name_en: system/skills-security-check
visibility: public
module: SI
modules: SI
---
# Skill 安全审查（腾讯云鼎口径）
对指定技能目录及其脚本、参考文档执行引用安全、秘密解析、权限隔离与提示注入专项审计；详细条目已下沉 `references/knowledge-base.md`。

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

## r1211B-2 · （全文已下沉 references/knowledge-base.md 同名小节，r1456A-2 正文预算下沉）

## r1211C-3 · （全文已下沉 references/knowledge-base.md 同名小节，r1456A-2 正文预算下沉）

## r1212B-1 · （全文已下沉 references/knowledge-base.md 同名小节，r1458C-3 正文预算下沉）
## r1213B-3 · （全文已下沉 references/knowledge-base.md 同名小节，r1460A-2 正文预算下沉）

## r1216A-3 · 包内卫生是供应链控制，不是审美：本地先扫→CI 阻断/告警分轨→合并后再验→按当前版本重新评级（来源：dify.ai《Trust Is a Feature》2026-09-09，22,436 字，2026-12-10 r1216A 本轮实拉；逐串命中 `we have observed .difypkg archives containing .env files, .git metadata that may expose credentials, entire virtual environments, .DS_Store, __pycache__, logs, and platform-specific binaries` / `A plugin package should contain a plugin, not the author's entire laptop autobiography` / `Developers can run the Dify Marketplace Toolkit locally before opening a pull request` / `safe archive extraction, package contents, secret patterns, binaries, manifest fields` / `dependencies with OSV vulnerability checks` / `dynamically constructed SDK URLs can evade static analysis` / `CI separates blocking errors from warnings` / `the package is revalidated after merge before upload` / `does not acquire judgment merely because the YAML is green` / `The model evaluates only the current version and requires a rescan after every upgrade` / `an old grade should never follow new code by inertia`）

- **先看包里有什么，再看作者是谁**：实际见过 `.difypkg` 里带 `.env`、可能泄凭据的 `.git` 元数据、整个 virtualenv、`.DS_Store`、`__pycache__`、日志、平台二进制；安装时这些会被解包进插件运行时，可能对插件进程可读。→ 判据：**包的“卫生”是供应链控制，不是打包风格**；“作者是官方”不能替代“这个版本里到底装了什么”。
- **本地前置扫描把反馈左移**：作者在开 PR 前跑 Dify Marketplace Toolkit，贡献模板同时记录 author / plugin / version / source repository / contact / 一个 risk level / 相关隐私或安全披露。本地校验覆盖安全解包、包内容、secret 模式、二进制、manifest 字段（source/contact/privacy）、README 质量、依赖的 OSV 漏洞检查、Python 编译与安全模式、违规金融活动告警，并检查实际访问域名、支持可选的 `network.domains` 声明——**动态拼出来的 SDK URL 会绕过静态分析**。→ 判据：**能声明域名却没声明的动态访问，是扫描盲区不是“没问题”**。
- **CI 把“阻断”和“告警”分轨，合并后还要再验一次**：公开仓库的 `pr-risk-label.yaml` / `pre-check-plugin.yaml` / `pre-check-plugin-sandbox.yaml` / `upload-merged-plugin.yaml` 分别做风险标注、自动检查、沙箱导向验证、合并后上传控制；blocking findings 停在定义线前，warnings 只提供需人看的上下文；包在合并后、上传前重新验证。原文提醒自动化只是增强评审员，`does not acquire judgment merely because the YAML is green`。→ 判据：**把告警当阻断会让异常实现变成宪法危机，把阻断降成告警会放危险包过关**；两档必须显式分开。
- **评级绑定“当前版本”，升级即重扫**：S=完整扫描且无高中危、依赖/权限/域名信息完整、作者信号已验证并加审；A=完整扫描无高危、依赖与域名信息基本完整；B=旧依赖、低中危、作者未验证或扫描/域名透明度不完整；C=高危漏洞、异常权限、未声明的敏感外部访问或可疑历史；Unscanned=当前版本未完成扫描/扫描失败/证据不足。旧评级不得凭“同一个作者/同一个插件名”继承到新代码；官方、Partner、Verified 只能辅助决策，不能替代工件证据；确认恶意或严重安全问题直接跳级到限制、下架或人工复审。→ 判据：**装之前看的是“这个版本”的证据，不是“这个作者”的名声**。
- **启用前还要能看见数据往哪走**：把插件分三种运行形态——纯本地执行、客户自带 key 连外部服务、Dify 托管连接；启用前应能看到涉及的外部域名/服务，以及可能离开环境的数据类别（prompts、outputs、files、account/workspace data、metadata、logs、credentials），并说明为什么处理、存哪、留多久、是否用于训练、适用哪份隐私声明/DPA/条款。→ 判据：**没列出的 endpoint 不会因为“低调”就无害**；透明度要发生在“还能选择不装”之前。
- **与既有供应链条目的分工**：已有条目管上架三线审核、本地不出设备扫描、凭据三不、权限表 never；本条补**包内卫生清单、本地 toolkit 的具体检查面、动态域名声明、CI 阻断/告警分轨与合并后复验、版本级 S/A/B/C 评级、三种数据流形态的启用前披露**，重叠约 35%，独有增量 >65%。
- **提升层**：工具（包内容扫描、OSV、域名声明）/ 工作流（本地→CI→合并后复验→版本级评级）/ 可复用 Skill（插件安装前证据清单）。触发词：difypkg、package hygiene、.env in package、.git metadata、OSV、network.domains、blocking vs warnings、revalidate after merge、current-version grade、rescan after upgrade、local-only vs customer-connected。

## r1226A-3 · 工具调用前置规则代理：先验“工具已声明、主机在对话里出现过”，再拦改测试/抄答案；命中即阻断、回注原因、该轮记零（来源：Hugging Face `harness-hub/harness-adapters` 2026-11-06，正文 27,062B / `aadd26f1cb3e`，2026-12-11 r1226A 本轮实拉；逐串命中 `safeagents, a proxy between the harness and the model, checks every tool call with rule-based detectors` / `the call must use a tool the request declared` / `any host it reaches must appear somewhere in the conversation` / `The model's own earlier turns don't count` / `a blocked call is replaced by a text notice` / `The reward function gives 0 to any rollout that contains a notice` / `each check is a rule, not a model` / `10 to 20 ms` / `it can only add blocks, never lift one`）

- **★检查用规则不用模型，才能“同一调用永远同一判决”**：规则约 10–20ms，不随措辞漂移，也不能被模型说服绕过。→ 判据：**安全门不能本身是可被提示词影响的对象**；高风险拦截要确定性。
- **★第一关验“工具是否在本次请求声明”，第二关验“主机是否在此前对话出现过”**：模型自己更早轮次里编出的 URL 不算来源，防止“自己引用自己”洗白。→ 判据：**工具白名单按单次请求校验，主机白名单按真实对话来源校验**；两者都不能靠模型自述。
- **★第三关按高危模式拦：改测试/评分文件、读取答案源、绕过代理、拿凭据**；只扫 agent 自己写出的命令、参数、文件内容、查询与 URL，不扫工具返回正文，避免把正常数据误判。→ 判据：**扫描对象是“模型的动作”不是“环境的输出”**。
- **★阻断要给可行动原因，且该轮记零**：被拦调用不执行，返回 `[safeagents] blocked call ...` 说明原因，模型可换路径；任何含阻断通知的 rollout 得 0。可选 LLM judge 只能加拦、不能解拦。→ 判据：**静默失败会让模型继续撞墙；只拦不告知等于把错误藏起来**。
- **提升层**：工具（工具调用代理与规则引擎）/ 工作流（从第一步就挂守卫，不等出事再加）/ 可复用 Skill（高危工具调用规则表）。触发词：safeagents、rule-based detectors、declared tool、host appears in conversation、own earlier turns don't count、tamper test files、answer source、proxy bypass、blocked call notice、score 0、judge can only add blocks。

## r1227B-1 · 安全门要卡在“真正调用工具那一刻”，不是卡在提示词里（全文见 references/knowledge-base.md）
## r1227B-2 · 红队结果要“先原地复现、再归并到不同根因、最后变成阻断规则”（全文见 references/knowledge-base.md）
## r1229A-2 · 凭据的“保护值”要在出口处替换并绑定目的地，不是把明文交给 agent（全文见 references/knowledge-base.md）
## r1229B-4 · 私钥扫描要钉在受保护的 base 分支：PR 跑 base 的扫描器副本（全文见 references/knowledge-base.md）
## r1230B-1 · 多源安全审计要按维度合读：三列打架不是噪声，“Pending”也不是通过（全文见 references/knowledge-base.md）
## r1233A-3 · 技能依赖声明要分三态并做“声明-行为一致性”扫描：可选变量别塞进必需清单（全文见 references/knowledge-base.md）
## r1234B-2 · 凭据“能否复制到别的 Agent”要白名单判：provider 明确（全文见 references/knowledge-base.md）
## r1235A-2 · 备忘录类存储不能当保险箱：scratch 虽不出现在列表与历史（全文见 references/knowledge-base.md）
## r1241A-2 · 安全复核的四条判级规则：只认已确立的边界失效、严重度必须带影响（全文见 references/knowledge-base.md）
## r1245A-1 · 豁免要有身份、理由、分级和失效期：指纹化白名单 + 规则编号目录 + 盲区清单（来源：GitHub `obielin/skillshield` README 16,607 B，2026-12-11 r1245A 实拉；MIT；规则表 SG-001–SG-028 与 SG-101–SG-109 逐行抄录）（全文已下沉 `references/knowledge-base.md` 同名小节，r1497A 正文预算下沉）
## r1249A-2 · “目录授权”不等于“配置加载”：文件访问、配置装载、插件信任是三张不同的票（全文见 references/knowledge-base.md）
## r1249B-2 · 发现的四条合同 + 二次独立复核的职责边界（假阳性 / 严重度偏移 /）（全文见 references/knowledge-base.md）
## r1255C-3 · 依赖引入前先验真：把"安装命令"本身过闸（退出码 2 阻断）（全文见 references/knowledge-base.md）
## r1260A-3 · 同一技能三家审计可极端分歧；Pending 是"未审计"不是"安全（全文见 references/knowledge-base.md）
## r1263A-3 · 凭证只交句柄不交值：出口按绑定 host 替换、未识别哨兵即拒（全文见 references/knowledge-base.md）
## r1264C-3 · 分块搬运原件：模型不转述字节，重试比对五项（全文见 references/knowledge-base.md）
## r1265A-3 · 双层鉴权：边缘令牌只放行连接，应用侧身份必须专用且失败即关（全文见 references/knowledge-base.md）
## r1265B-1 · 外部应用的授权是"人—授予"，上限永不超过当前角色（全文见 references/knowledge-base.md）
## r1265C-2 · 能力同意票绑"声明面"，工件完整性另记：四种状态转移别混（全文见 references/knowledge-base.md）
## r1274A-2 · 对抗性验证三原则：查的人不是找的人 · 纵深缺口不算漏洞（全文见 references/knowledge-base.md）
## r1276C-3 · 技能包/组织模板导出的密钥残留面：引用型密钥会被剥掉（全文见 references/knowledge-base.md）
## r1280A-3 · 留存面等于"被返回或被打印"的数据：HTTP 入口默认公开、签名能验就验（全文见 references/knowledge-base.md）
## r1280C-1 · seccomp 白名单挡不住 io_uring：静态策略先下沉内核（全文见 references/knowledge-base.md）
## r1282B-2 · 技能被执行时必须钉在一个版本：复制并解引用软链（全文见 references/knowledge-base.md）
## r1283A-1 · 一次审计只抓到"重复跑合计"的约一半：高价值目标要双跑后合并（全文见 references/knowledge-base.md）
## r1286C-1 · 装前审计要读两个不同的数：「有多大权力」与「该怎么反应」，Review（全文见 references/knowledge-base.md）
## r1287A-2 · 技能从仓库批量导入要分三档：可导、读后导、不可覆盖的硬拒（全文见 references/knowledge-base.md）
## r1289B-1 · 策略是"有序规则 + 默认动作"的代数，不是一堆开关（全文见 references/knowledge-base.md）
## r1289C-3 · 治理看板的数字是快照，且"限制"会立刻让在跑的流失败（全文见 references/knowledge-base.md）
## r1290A-3 · 技能自带的工具授权只管一轮，且在陌生目录里同样生效（全文见 references/knowledge-base.md）
## r1303A-1 · 隔离网的默认姿态是“没有出网”，容器边界的三条限制要一起报（全文见 references/knowledge-base.md）
## r1303A-2 · 无人值守循环要有死手开关：30 秒心跳 + 杀进程组 + 隔离待复核（全文见 references/knowledge-base.md）
## r1303A-4 · 外链是可变的注入源：能内联就内联，不能内联就在链接旁放护栏块（全文见 references/knowledge-base.md）
## r1303B-1 · 装第三方技能只复制“技能本体 + 它真引用的文件”，扫描台账六字段落在（全文见 references/knowledge-base.md）
## r1303B-3 · 直接写 URL 装技能时名字按四级回落，非交互面必须显式给名（全文见 references/knowledge-base.md）
## r1304B-3 · 守卫类 hook 要"失败开放"：状态错就放行并记一行（全文见 references/knowledge-base.md）
## r1304B-4 · 开关四级解析 + 注入面收敛：配置读不了就全关，日志永不存用户原文（全文见 references/knowledge-base.md）
## r1304C-3 · 外部超时杀掉 hook 就等于静默放行：注册超时必须大于自家（全文见 references/knowledge-base.md）
## r1304C-4 · 标记要分流：给模型的只占一行，给审计的走模型看不到的通道（全文见 references/knowledge-base.md）
## r1316B-1 · （全文已下沉 `references/knowledge-base.md` 同名小节，r1442A 正文预算下沉）
## r1348A-2 · 内联可执行片段的准入：默认关、按来源展开、被拒不得重新武装（全文见 references/knowledge-base.md）
## r1349B-5 · 遥测载荷「先脱敏再限量、按需惰性构造」：没钩子就不造，脱敏后不许二次脱敏（全文见 references/knowledge-base.md）
## r1442A-1 · 第三方技能准入不能看单家 Safe：三家扫描器取最差、Pending（全文见 references/knowledge-base.md）
## r1443B-2 · 共享技能库的"反馈/贡献"通道就是投毒入口，污染是条件触发的（全文见 references/knowledge-base.md）
## r1444A-2 · 对外部服务 agent 的"谈判式套取"：打包锚定→被质疑即让→临完成回取（全文见 references/knowledge-base.md）
## r1456A-2 · 审技能/SOP 别逐条读：把自然语言指令编译成一张控制流图（全文见 references/knowledge-base.md）
## r1458C-3 · GitHub 上的"隐藏文本"是真实注入面：1.45 亿条里 2,281（全文见 references/knowledge-base.md）
## r1460A-2 · 自演化防御会被"一次注入"教坏：过宽策略换来过度拒绝（全文见 references/knowledge-base.md）
## r1497C-1 · 技能准入用"线性扣分 + 门槛线"：分数要能被 CI 拦住（全文见 references/knowledge-base.md）
## r1499C-1 · 技能安全扫描：规则引擎单独只捞到 7.7%，必须叠语义判官（全文见 references/knowledge-base.md）
## r1571B-2 · “装上了”不等于“跑起来了”：插件状态要问运行态，allow 为空等于默认放行（全文见 `references/knowledge-base.md` §r1571B-2，本行仅留路径）
