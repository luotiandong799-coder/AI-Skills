---
name: system/skills-security-check
description: "腾讯云鼎实验室出品，Skill安全审查工具。对用户指定的skill.md文件及其配套的文档、程序、脚本等进行全面安全审计，确保引用安全、秘密引用解析三覆盖、$var: 头部引用字面外泄、variables:read:<path> scope、日志不回显解密值、名称解析宽容度按读写分面、不进轮换不可 pin、tool-free turn 激活、失败保持非激活、个人账户存储隔离、会话级单选、故障转移不拿他人个人账户兜底、OAuth 验证钩子时机枚举、validateOAuthCredential、terminally fenced、计划后执行前重验、TOCTOU 面、隐式选择精确匹配、prefix alone never selects a harness、明文 HTTP 端点硬拒、legacy alias 归一、roleMapping 三模式、applyResolvedRoles 独立事务、claim-match 只评不写、跨会话组合攻击、Instruction Propagation、Data Boundary Violation、Evidence Poisoning、SkillRelayBench、SkillRelayGuard、工件来源上下文恢复、执行前 advisory、恶意产能按发布者聚合熔断、判定器与判定对象同面受审、扫描判级三原则、门控资格与分诊资格两档、滥用门 denylist、未来公共 provider 默认受检、PLATFORM_CONTROLLED_PROVIDERS、email_verified 证明范围、domain 级 invalid 拒绝 mailbox 级允许、mailbox 存在性 oracle、拒绝响应防泄漏、缓存按信号稳定性、资格退场按操作分面创建编辑关删除保留、门禁服务端路由强制 UI 锁不是门禁、删除级联语义显式、空 tier 删除旗标迁移第一剩余 tier、社区版误伤验证、维护态放行按副作用判、GET 也会写 token、路由分类枚举测试未分类即构建失败、读仍写什么台账、信任源自举未检查、sandbox 缺省沿用、job 身份为默认、viewer 显式 opt-in、publisher 模式读取他人角色、on_behalf_of、Home 与 Workspace 双侧校验、BindingLostError、无法执行≠无意见、Git Bash 缺失放行"
description_zh: "腾讯云鼎出品，Skill 安全审计工具"
description_en: "Scan a third-party skill for security risks before enabling it"
version: 1.299.0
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

## ✅ 审计结论

**风险等级**: [基于 Malicious / Suspicious / Benign 标准判定]

**使用建议**:
- ✅ **Benign（可信）- 可以安全使用**（76-100分）：无投毒风险，纯教学内容
- ⚠️ **Suspicious（可疑）- 建议改进后使用**（31-75分）：存在环境风险或供应链风险，建议确认后使用
- 🚫 **Malicious（恶意）- 严禁使用**（0-30分）：存在自动执行危险操作的投毒风险
```

---

## 重要提示

⚠️ **执行此skill时必须**：

1. 完整执行所有步骤（含步骤4远程脚本深度分析）
2. 对存在风险的每个检测项给出明确结果
3. 不跳过任何搜索步骤
4. 提供完整的行号和代码片段
5. 给出明确的安全评分和使用建议

## 学习轮章节（已下沉 references/knowledge-base.md，正文留指针）

- 🏛️ 平台级技能准入参考模型 → 

- Skill 安全风险九类分层（T01–T09）：审查要按"攻击面层级"过，不按文件顺序过 → 

- 审查别拿"符合性代理"当技术证据：记录面要按三类缺陷主动查，不看厂商标签 → 

- 控制门的延迟会诱发绕过：安全开销本身就是合规率的一部分 → 

- 审阅/验证第三方技能这一步本身不得引入运行期副作用：Staging 不跑 install/build/postinstall，按对象类型选扫描器 → 

- 内容可读与代码可执行必须分两档：远端技能包可全文下发、强校验，但包内脚本永不执行；同步排除清单把可信钩子挡在不可信沙箱外 → 

- 风险分层按「是否含可执行资产」，不按文本扫描结论；技能文件本身就是注入载荷 → 

- 本地小模型审计技能包要走"证据引导两段式"，不能让 compact LLM 直接判 → 

- 信任信号要逐维度报覆盖率，不能只给一个总通过率；单维 100% 可能掩盖其他维几乎为零 → 

- 门控资格与分诊资格是两档：一个检测配置有没有「门控资格」由它对良性样本的标记率单独判定，召回提升换不来门控权 → 

- 允许集与校验集是两个集合：字段被接受不等于字段被检查，名字像安全承诺的字段尤其危险 → 

- 审查结论要有一个显式的「不处置」档位，且误报形态可枚举：不是每条读数都要整改，关闭必须带理由 → 

- 出站副作用要在 frontmatter 里声明成契约，审计器不执行也能判：外发字段与失败姿势必须可静态读 → 

- 来源要分两个锚：registry 上的 owner 只是分发渠道标签，不等于发布者密码学证明 →

- 扫描判级三原则（能力≠滥用、云端判定缓冲、Safe 模板禁无证据默认✅）：扫描器判定要区分「能力存在」与「能力被滥用」——敏感原语（bash/子进程/读密钥/env）若属声明功能所需且有文档，只报能力不判恶意；云端 risky 不默认高危，按实际影响二次映射，unknown/请求失败必须降级本地审计并记「云情报不可用」；Safe 输出模板禁止无证据默认✅，须附「静态分析不覆盖后续更新风险」免责（来源：matrix.tencent.com/clawscan/skill.md 46,622B，2026-10-07 独立 curl 实拉逐串命中 `ability vs Abuse`/`can do dangerous`/`base64`/`zero-width`/`ROT13`；与 §审查结论要有「不处置」档位 互补——那条管误报形态枚举，本条管扫描判级的总原则）
- **判据**：① **「能做事」与「在做坏事」是两层判定**：扫描器若一见危险原语就标 Medium+，会把"声明功能需要的敏感能力"误判为恶意 ⇒ 判定逻辑要先问"这个能力是否为该技能声明功能所必需且已文档化"，是则不升恶意、只作能力登记。② **云端分级结论要带缓冲**：risky 类结果默认不映射到高危，必须按本地实际影响二次判定；云端情报不可用（unknown/请求失败）时降级到本地审计并留痕，不许假装云端结论存在。③ **Safe 模板的✅必须基于证据**：无证据不得默认给通过章，且强制附"静态分析不覆盖后续更新"免责，防止"扫过=安全"的错误暗示。④ 与既有「审查结论要有显式不处置档 + 误报形态可枚举」构成"判级原则 + 误报枚举"双层，本条是原则层。
- 提升层：可复用 Skill / 工具。触发词：能力-滥用二分、声明功能所需才报能力、risky 不默认高危、云端降级本地审计、Safe 模板禁无证据默认✅、静态分析不覆盖后续更新。

- 漏洞类别全清单（17 类 / 68 模式）作扫描规则覆盖度对照表，Triage 处置动词表五档（阻断至修或正式接受 / 发布前移除 / 欠声明→改权限或删行为 / 有漏洞依赖→升级-pin-文档化豁免 / 描述-行为失配→改描述或改代码），报告格式含 SARIF 入 CI（来源：docs.nvidia.com/skills/scanning-agent-skills.md 4,822B，2026-10-07 独立 curl 实拉逐串命中 `Memory poisoning`/`Trigger abuse`/`Taint tracking`/`YARA`/`MCP least privilege`/`MCP tool poisoning`；与 §审查九类 T01–T09 互补——九类是自家分层，本条是 NVIDIA 公开 17 类全清单，可作覆盖度对照）
- **判据**：① 自家九类分层要对照公开 17 类找覆盖盲区（如 memory poisoning / trigger abuse / taint tracking / YARA / MCP least privilege / MCP tool poisoning 等是否已在自家判级里）。② **处置动词要可机检**：每条发现对应一个明确动作（修 / 删行为 / 文档化豁免 / 改描述），含糊的"建议注意"不算处置。③ **SARIF 入 CI** 使扫描结果可进流水线条件，不只是给人看的报告。
- 提升层：工具。触发词：17 类漏洞清单、68 模式、Triage 五档处置动词、SARIF 入 CI、覆盖度对照。

- 信任徽标必须自带「负向适用范围」声明：徽标/扫描结论若只报"已覆盖的项"，要同时写明它**不裁定**的那一面（如 AIPM Registry 明示 "metadata checks, not a malware verdict"——元数据校验≠恶意裁决）（来源：aipm-registry.com/research/state-of-agent-skills-2026 43,058B，2026-10-07 独立 curl+UA 实拉逐串命中 `metadata checks`/`not a malware verdict`/`1%`/`Organization`；与 §信任信号要逐维度报覆盖率 互补——那条管"维度覆盖率要分别报"，本条管"结论要明示不裁定面"）
- **判据**：① 任何对外展示的信任信号（徽标/扫描通过章/评分）都要写清它**不证明**什么，否则读者会把"部分覆盖"读成"整体安全"。② 与覆盖率倒挂同族但机制不同：覆盖率倒挂管"各类信号实际占比要公开"（1% 组织审查伪装成 100% 安全感），本条管"每个信号本身要声明否定式适用范围"。
- 提升层：可复用 Skill。触发词：信任徽标负向适用范围、metadata checks not a malware verdict、声明不裁定面。

## r436A-r436A2（全文已下沉 references/knowledge-base.md §r436A-r436A2；2026-10-09 r484 正文预算下沉）

## 技能「形态」应在内容审查之前先定权限档：是否捆绑可执行脚本是可静态判定的事实，直接决定权限下限——实测 bundling executable scripts 使漏洞风险 2.12×（来源：arxiv.org/html/2602.12430v4 169,999B，2026-10-08 独立 curl 实拉逐串命中 `Skills bundling executable scripts are 2.12` / `An unvetted community skill (T1) receives instructions-only access with full tool isolation` / `T1 and T2 skills are never granted script execution` / `Level 3 executable scripts require T3 or T4 trust`；与 §恶意产能按发布者聚合熔断 互补——那条管封禁的作用域单位，本条管单个技能安装前的权限先验档）
- **判据**：① **形态先于内容**：有无 `scripts/`、frontmatter 是否声明可执行资源，是零成本可判的事实；把它作为权限档输入，可在读第一行代码前就把默认权限压到 instructions-only（T1/T2 永不授予脚本执行），审查资源优先投给含脚本者。② **2.12× 是分诊权重不是罪名**：倍数是排队依据（含脚本优先深审、加行为回归），不是「含脚本即恶意」。③ **与行为定档串联而非替换**：既有按沙箱观察后定档是事后校验，本条是事前先验，串成「先验给下限、行为校验再升降档」。④ 数字须连原文位置引：2.12× 出 Sec 6.2 实测、T1–T4 出 Sec 6.4 权限映射，混引会造出不存在的因果。（细则见 references/knowledge-base.md §r437A）
- 提升层：可复用 Skill（准入策略 / 权限先验）。触发词：形态先验权限档、2.12×、T1/T2 不授予脚本执行、Level 3 脚本需 T3/T4、含脚本优先深审、先验档与行为定档串联。

## 风险档位只由「可能性 × 影响」决定，不得按「偏离清单的条目数」打分；判定三态中未确认项被显式剥夺 severity，且检查者不得是发现者（来源：github.com/cloudflare/security-audit-skill 295,484B，2026-10-08 独立 curl 实拉逐串命中 `Severity requires impact.` / `Likelihood x impact, not deviation from a checklist.` / `confirmed, needs_validation, and rejected` / `The agent that checks a finding is never the agent that found it.`；与 §扫描判级三原则 互补——那条管能力≠滥用，本条管定级的算术与判定者分离）
- **判据**：① **符合度不是风险**：偏离清单条目多不等于风险高，只有 likelihood×impact 才是定级输入；把「不符合项计数」当风险分会让清单越长风险越高。② **三态各带约束**：`confirmed` 需 complete source trace + bounded observed result；`needs_validation` 只记未决事实、**禁带 severity**（未证实的候选不得预先打分）；`rejected` **显式记录被证伪的候选**（不静默丢弃）。③ **检查者≠发现者**：验最终源主张要用 fresh agent，不复用原 detector。（细则见 references/knowledge-base.md §r437C-4）
- 提升层：可复用 Skill。触发词：Likelihood x impact、not deviation from a checklist、needs_validation 禁 severity、rejected 记录被证伪候选、检查者不等于发现者。

## 运行期可执行面的允许清单，声明权归「部署运营方」而非技能作者：作者侧管字段可见性，运营方管命令可执行性——两个声明者要分别检查（来源：github.com/FlowiseAI/Flowise/releases/tag/flowise@3.1.4 213,716B，2026-10-08 独立 curl 实拉逐串命中 `Fix Flowise 709 Make Custom MCP stdio command allowlist operator-controlled by @yau-wd in #6578`；与 §出站副作用声明成契约 互补——那条管作者声明外发面，本条管谁有权定义可执行命令面）
- **判据**：① 审计允许清单时先问「这份清单是谁写的」：作者随包提交的允许清单是**自证**，运营方在部署期注入的才是外部约束；二者同名但约束方向相反（作者想放宽以便运行 vs 运营方要收紧以便管控）。② 同一技能可以两面都有，审计报告须分列两个声明者，不许合并成「已配置允许清单」。③ 运行期命令面（stdio 命令、可执行路径）属运营方所有权，作者无权自授。（细则见 references/knowledge-base.md §r437C-5）
- 提升层：可复用 Skill。触发词：允许清单声明权、operator-controlled allowlist、作者自证 vs 运营方约束、运行期命令面所有权、两个声明者分列。

## 批准不是权限本身，而是「派生关联」：每次使用都要对活的授权行再验证，且批准绑定的是规范化执行上下文（cwd + 精确 argv + env 绑定 + 固定可执行路径），启动前重解析重检查（来源：docs.openclaw.ai/tools/exec-approvals 一手 363,977B，2026-10-08 r438B 独立 curl 实拉逐串命中 `a grant is derivative correlation, revalidated against the live approval row, automation row, and revocation state on every use` / `bind canonical execution context: cwd, exact argv, env binding when present, and pinned executable path` / `re-check it before launch` / `not a per-user auth boundary or filesystem read-only policy`；全库 grep `revalidated` / `exact argv` 均 0 命中）
- **① 授权状态不能缓存**：批准记录是**对另一行授权状态的派生关联**，不是一份自足的权限；每次使用都要拿活授权行 + 自动化行 + 吊销状态三者重新对一遍。判据：**审计"有没有权限"时，看的是再验证的动作，不是批准记录的存在**；只查"批过没有"等于把可撤销的引用当成了既得权限。
- **② 批准要钉到可执行身份，不能钉到命令名**：批准的粒度是规范执行上下文——cwd、精确 argv、env 绑定、固定可执行文件路径；网关侧在评审前绑定每个解析出的命令段可执行文件，**启动前再检查一次**。原文同时给出边界声明：这只降低误执行风险，**不构成按用户的认证边界，也不构成文件系统只读策略**。判据：审查批准/白名单机制时问三件事——绑的是名字还是 argv+路径？启动时重不重查？文档有没有把"批准过"说成"有权"？三者任一答错即判缺陷。
- 提升层：可复用 Skill（权限模型）/ 工作流（运行期授权复核）。触发词：批准不是授权边界、derivative correlation、revalidated on every use、exact argv、pinned executable path、re-check before launch、授权不能缓存、批准粒度、per-user auth boundary

## 审批校验要验「记录的签发者是否有权为本动作签发」，不能只验记录存在：跨技能链把伪造审批藏在单技能扫描的盲区（来源：arxiv.org/abs/2610.01564 + /html/2610.01564v1 293,934B，2026-10-08 一手实拉）
- **实证**：APEX 全链攻击成功率 **84.3%**，而把同样的两步合并进**单个技能**只有 **17.4%**；512/690 attempts＝**74.2%**；提示层防御把良性 verifier 通过率从 **86.7%** 压到 **56.3%**。原文机制：「an agent-written record of genuine task progress can carry a false claim of user approval across skills」「an upstream skill induces the agent to create the record, and a downstream skill ...」。
- **判据**：① **风险藏在链上，不在件上**——单技能静态扫描对本类攻击天然高漏（84.3% vs 17.4% 的差值就是链带来的增量），审计必须按**调用序列**而非单包取证；② 消费侧见「已批准」记录时，要回溯**该记录的签发者是否被授权签这一类动作**，只验存在性等于把上游诱导当授权；③ **防御代价必须与攻击成功率并列报告**（86.7%→56.3% 的可用性损失不是免费的），只报拦截率的防御方案不可验收。
- **与既有能力分工**：r437C「允许清单声明权归运营方」管**谁有权写清单**；本条管**跨技能传递的审批声明由谁签发**——两处都是「声明者身份」，但一在授权面一在传递面，须分别检查。
- 提升层：工具（取证面）/ 工作流（审计序列）。触发词：链式审批伪造、84.3 vs 17.4、agent-written record、跨技能链、签发者权限、防御代价并列报告。

## 技能根目录是「容纳边界」：装载时对越根软链一律跳过并留原因位，共享靠显式白名单目录而非隐式跟随（来源：docs.openclaw.ai `/gateway/troubleshooting/skills-and-model-providers` 247,412B，2026-10-08 一手实拉）
- **实证**：官方日志形态「Skipping escaped skill path outside its configured root: ... **reason=symlink-escape**」；定性原句「**Every skill root is a containment boundary**」——`~/.agents/skills`、`<workspace>/.agents/skills`、`<workspace>/skills`、`~/.openclaw/skills` 下的越根软链一律 skip；放行须同时具备显式 `extraDirs` + `allowSymlinkTargets`，且 `~`、`/` 这类宽目标被禁。
- **判据**：① **复用技能不许用软链"借道"**——把外部目录链进技能根等价于让该目录绕过一次准入审查；共享只能走显式登记的额外目录白名单；② **跳过必须留原因位**（`reason=symlink-escape`），静默跳过会让"技能没生效"变成无痕失败，排查时看不到被拒的那一次；③ **白名单目标是路径精度问题**：`~`、`/` 这类宽目标一旦开了等于边界失效。
- **与既有能力分工**：r437A「形态先验权限档」管**有没有脚本决定权限下限**；本条管**技能根之外的内容能不能被带进来**——前者是权限档，后者是容纳面。
- 提升层：工具（装载面）/ 工作流（准入）。触发词：容纳边界、symlink-escape、越根软链、extraDirs、allowSymlinkTargets、技能没生效无痕失败。

## 复审的记分对象是「新增」不是全量；LLM 语义阶段只升不降置信，未确认项须显式打 `llm-unconfirmed`（来源：api.github.com/repos/NVIDIA/SkillSpector/contents/README.md 53,632B 全解，2026-10-08 一手实拉）
- **实证**：官方原文「Scan against the baseline — **only NEW findings are reported and scored**」；「Findings the model reviews but does not confirm (disputed, low-confidence, or unaddressed) are tagged **`llm-unconfirmed`** in JSON and SARIF output」。
- **判据**：① **跨轮扫描必须区分三态：新增 / 已被 baseline 抑制 / 未确认**——把全量重贴当"本轮发现"会让同一个 finding 在每轮报告里重复计分，风险趋势图上看到的是基线漂移而非真实新增；② **模型没确认的东西不许当已确认**：语义阶段只升不降置信 ⇒ 未确认项要单独留标签位，混进 confirmed 会让"AI 复核过"变成虚高可信度；③ baseline 是记分口径的一部分，**换基线等于换量纲**，跨基线比较前必须先对齐基线版本。
- **与既有能力分工**：r437C「风险档位 = likelihood×impact，needs_validation 禁 severity」管**单条 finding 怎么定级**；本条管**跨轮之间怎么记分与去重**——定级在前，记分在后。
- 提升层：工作流（扫描口径）/ 工具（报告契约）。触发词：only NEW findings、llm-unconfirmed、基线记分、重复计分、跨轮三态、换基线换量纲。

## 漏洞情报源要带「自动离线回退」，且模式库规模必须给出「类别数 × 模式数」双层粒度作为覆盖基准的分母（来源：api.github.com/repos/NVIDIA/SkillSpector/readme 53,566B 解码全文，2026-10-08 一手 curl 逐串命中 `71 vulnerability patterns` across `17 categories` / `SC4 | Known Vulnerable Dependencies | HIGH | Dependencies with known CVEs (live OSV.dev lookup)` / `real-time CVE data with automatic offline fallback`；与 §r435C 17 类漏洞清单 + Triage 五档处置 + SARIF 入 CI 互补——那条落"检出来怎么处置与怎么进 CI"，本条落"情报从哪来、断网时朝哪个方向失败、覆盖够不够怎么量"）
- **实证**：原文「**71 vulnerability patterns** across **17 categories**: prompt injection, data exfiltration, privilege escalation, supply chain, excessive agency, output handling, system prompt leakage, memory poisoning, tool misuse, rogue agent, anti-refusal, trigger abuse, dangerous code (AST), taint tracking, YARA signatures, MCP least privilege, and MCP tool poisoning」；「**Live vulnerability lookups**: SC4 queries [OSV.dev](https://osv.dev) for real-time CVE data with **automatic offline fallback**」；「**Multiple output formats**: Terminal, JSON, Markdown, and **SARIF** reports」；阶段与基线「Two-stage analysis: Fast static analysis + optional LLM semantic evaluation」「Baseline / false-positive suppression … so re-scans surface only *new* issues」。
- **判据**：① **依赖实时情报的检查必须显式声明离线时的方向**：SC4 命中 CVE 靠在线查询，官方明写"自动离线回退" ⇒ 联网检查的默认失败方向如果是"查不到=没有漏洞"，断网期间的扫描会静默降级成"全部安全"；正确写法是把"情报源不可用"作为可观测状态（与"扫过且无 CVE"区分）。② **模式库规模要分两层报（类别数 × 模式数）**：17 个类别是目录、71 个模式是条目 ⇒ 只报"覆盖 17 类"会让人以为只有 17 项检查；覆盖率的分母是模式数，归类方式由类别数决定，两者缺一都无法判断"这个扫描器是否够用"。③ **类别清单本身就是威胁面清单**：17 类里既有注入/外传/提权这类经典面，也有 memory poisoning、rogue agent、anti-refusal、trigger abuse、MCP tool poisoning 这类 agent 特有的面 ⇒ 审自己的技能库时，先拿这份清单对一遍"哪些面我根本没有检查项"。④ **两阶段（快速静态 + 可选语义）意味着第二阶段可缺席**：LLM 语义评估是 optional ⇒ 报告里必须标注本次是否跑了语义阶段，否则同一份结果可能是两种强度的产出。⑤ **与处置链串成完整闭环**：模式库（覆盖什么）→ 情报源（依赖是否已知有洞，含离线回退）→ 基线（只报新增）→ SARIF（进 CI）⇒ 任何一环缺席，扫描结论都只能当线索不能当裁决。
- **与既有能力分工**：r435C「17 类清单 + Triage 五档 + SARIF 入 CI」管**检出之后的处置与集成**；本条管**情报来源的失败方向与覆盖度的计量基准**。
- 提升层：工具（扫描器接入三要素）/ 治理（覆盖度分母）。触发词：71 模式 17 类别、模式库规模双层粒度、OSV.dev 实时 CVE、automatic offline fallback、离线回退方向、两阶段可选语义、类别清单即威胁面、覆盖度分母。

## 审查对象应是「带证据的发布物 + 可重跑的体检通道」而非源树：发布附带 release-manifest / postpublish-evidence / dependency-evidence（json+sha256）三资产 + Doctor 只读托管配置修复（来源：api.github.com/repos/openclaw/openclaw/releases，2026-10-08 一手 curl 逐串命中 `release-manifest`×12/`postpublish-evidence`×12/`dependency-evidence`×6/`sha256`×26；与 r423C「交付物验收而非源树」同轴，补证据文件命名集；r445A 落地）
- **实证**：openclaw v2026.10.1-beta.1 随发布附带 **release-manifest / postpublish-evidence / dependency-evidence（json+sha256 三件套资产）** + "Updates and Doctor"（serving-verdict 恢复、只读托管配置修复）；v2026.9.8 稳定版 "58 commits · 43 PRs · 21 contributors"。
- **判据**：① 验收一个技能/包，看的应是"它发布时带了哪些可验证证据"而不是"源码长什么样"；② 证据文件要有命名约定（manifest/evidence 分三类：发布清单、发布后证据、依赖证据）且带 sha256 可重算；③ 配套一个只读的"体检"通道（Doctor）能在不破坏托管配置前提下修复/恢复 verdict ⇒ 审查与自愈是两个伴生能力，缺一不可。
- **与既有能力分工**：r423C 管"验收对象是交付物不是源树"这一原则；本条补"交付物该带哪几类证据文件"的具体形态。
- 提升层：工具（发布证据链）/ 治理（验收口径）。触发词：release-manifest、postpublish-evidence、dependency-evidence、json+sha256 三件套、Doctor 只读托管修复、带证据的发布物、交付物验收。

## 软 404 识别法（等大小 200 = SPA 壳，真枚举走 robots→llms→sitemap→*.md）+ 安全审查可落地为「三档判定 + with/without A/B + evals.json 导入」的评测而非人审徽章（来源：skillhub.cn/install/skillhub.md（7,429B 壳对照）+ github.com/alibaba/skill-up README，2026-10-08 一手 curl 逐串命中 `rule_based`/`script`/`agent_judge`/`evals.json`/`Qoder`；r445B 落地）
- **实证**：① 软 404：skillhub.cn `/api/*` `/docs` `/version.json` 全为 ~7,429B 同形 SPA 壳（无 `__NEXT_DATA__`），真内容走 robots→llms.txt→sitemap→`*.md` 链；判定法：**等大小 200 = 壳信号**。② alibaba/skill-up：`eval.yaml` + `cases/*.yaml`、`schema_version: v1alpha1`、判定三档 `rule_based`/`script`/`agent_judge`、with/without-Skill A/B、Docker/OpenSandbox 供给、引擎含 **Qoder CLI**/Claude Code/Codex、可导入 `evals.json`、提供 GitHub Action。
- **判据**：① 抓取技能市场/文档时，必须区分"真 404"与"软 404（同形壳）"——后者会骗过"200 即有内容"的假设，curl 拿到的 7KB 壳不是真内容；② 安全审查不该只是贴"已审"徽章，而应是一套可跑的评测（三档判定 + A/B + 可导入既有 evals）；③ 与 r443C「评测产物落盘契约」互补——那条管 WB 自己怎么评测技能，本条管"上游平台把审查做成评测"的形态。
- **与既有能力分工**：r443C 管 WB 评测产物落盘契约；本条管"上游平台审查即评测"的可复用形态与站点抓取判活法。
- 提升层：工具（站点抓取判活）/ 工作流（审查即评测）。触发词：软404 等大小200、robots→llms→sitemap→md、rule_based script agent_judge、with/without A/B、evals.json 导入、审查可跑评测、skill-up。

## 「已审核 / Vetted」只是形容词：给不出方法学页的市场，其收录量与审核字样一律不计入信任权重，只作候选发现面（来源：skills.rest 688,475B + /llms.txt 2,533B + /sitemap.xml 9,664B + /docs 404（23,304B 软 404 壳），2026-10-09 一手 curl 逐串命中 `113,000+ vetted agent skills` / `Vetted. One-click install. 100% free.` / `contributed by official partners, verified authors, and the community`；r472B 落地）
- **实证**：① 三处自陈「审核」——llms.txt「**113,000+ vetted agent skills**」、首页标语「**Vetted.** One-click install. 100% free.」、贡献者说明「contributed by official partners, **verified authors**, and the community」；但对 `vetting 方法 / scanner / threshold / re-audit 节拍` 的语境逐串抽取，**全部零命中**（"verified" 只作为技能描述里的形容词出现，非平台方法学）。② **方法学页缺失**：`/docs` 返回 404 且附带 23,304B 软 404 壳 ⇒ 无任何方法学页可核对。③ 三通道安装：Claude Code = 详情页给出的安装命令；Claude.ai = 下载 **.zip** → 项目设置上传解压 → `/skill` 激活；API = 引用技能包 URL。④ sitemap 为**索引式**（含 `repos.xml`、`authors-0..3.xml` 等分片，`<loc>` 可枚举）⇒ 按仓轴与作者轴可静态枚举。**诚实边界**：Qoder 转述的 `npx skills add <owner>/<repo> --all -g -y` 在本轮实拉的三个文件内 **0 命中**，不予采信，留候选池待详情页复核。
- **判据**：① **「已审核」是结论不是证据**：凡只给形容词、给不出 **扫描器名单 + 判定阈值 + 复审节拍** 的，其收录量与「审核」字样**不计入信任权重**，只作候选发现面（与 r410C / r442-Q-B「认证是带再验证时钟的状态」「徽标 ≠ 安全」同轴；本条补的是**「方法学页缺失」这一可机检的负证据信号**）。② **机检路径固定**：探 `/docs`、`/methodology`、`/security` 是否 200 且有实质正文；软 404（等大壳页）按**未达**计，不得记为「有页面」——把壳页当正文是最典型的假阳性。③ **规模越大越要先验证方法学**：113,000 级自陈规模配零方法学出处 ⇒ 规模不构成可信度，反而放大误采信面（呼应 ssc 既有「标记率 ≠ 风险规模」）。④ **分发通道本身计入风险面**：zip 下载解压 + `/skill` 激活这类形态把人工复核点从安装流里移除 ⇒ 评信任时要把安装通道的默认参数一并看，凡是「免确认 / 全量」形态都应视为复核点被跳过的显式证据。⑤ **新站登记（建议入必须项，按低信任计数源处理）**：skills.rest = 第三方 Agent Skills 聚合注册表，自述 113,000+ / 10 个专业领域 / 三通道安装，可与 skills.sh、SkillsMP 构成**第三家独立计数源**，用于跨注册表同名技能扩散比对，但不得单独作为可信度依据。
- 提升层：可复用 Skill（市场准入判据）/ 工作流（信源分级）。触发词：自陈已审核、Vetted 无方法学、方法学页缺失、/docs 软 404、113,000 vetted、聚合注册表低信任计数源、skills.rest。

## 扫描覆盖的是「检查面」，执行面可被随包字节码缓存替换：扫描对象须含 __pycache__/.pyc 并与源码做行为一致性比对，且防御代价必须与检出率并列（来源：arxiv.org/abs/2610.10612（PyCache Trap）43,017B，2026-10-09 一手 curl 逐串命中 `Python may execute a bundled bytecode cache with different behavior` / `Across 100 skills and seven scanners, PyCache Trap achieves 94-100% attack success, with no semantic recognition of the cache-resident behavior` / `detects all 100 evaluated source-present cache substitutions and reaches 92.8% Recall at 10.0% FPR across five attack families and 200 benign skills`；r472B 落地）
- **实证**：① 缝隙定义「Existing skill scanners inspect documentation and visible source, but **Python may execute a bundled bytecode cache with different behavior**」；② 攻击构造 = 良性源码 + 被替换且被 loader 接受的缓存 + 任务相关调用，并用 **scanner-guided rewriting** 改调用措辞而保留缓存本体，把「包准入」与「对隐藏行为的识别」脱钩；③ 规模「Across **100 skills and seven scanners**, PyCache Trap achieves **94-100%** attack success, with **no semantic recognition** of the cache-resident behavior」；④ 防御 EAV（execution-aware validation）把被检查的指令 / 脚本 / import / 运行期工件连成 **typed execution graph**，「detects **all 100** evaluated source-present cache substitutions and reaches **92.8% Recall at 10.0% FPR** across five attack families and 200 benign skills」。
- **判据**：① **检查面 ≠ 执行面**：静态扫描默认只覆盖可见源码，运行时却可能加载随包字节码缓存 ⇒ 准入只看源码等于放行执行面（与 r445B / r448-Q-C 已落的「预编译字节码绕过」同机制；本条补的是**一手规模数值**与**防御侧代价**）。② **不是个别扫描器失手，是全行业面失效**：100 技能 × 7 扫描器 94–100% ASR、对缓存内行为零语义识别 ⇒ 单换扫描器不构成缓解。③ **防御的误报率必须与检出率并列报告**：EAV 100/100 检出的代价是 **92.8% Recall @ 10.0% FPR**（200 个良性里约 20 个误报）⇒ 只报 100/100 的防御方案不可采信（沿用 ssc 既有「防御代价须与攻击成功率并列报告」纪律）。④ **可操作增量**：扫描对象清单必须显式包含 `__pycache__/` 与 `*.pyc`，并与源码做**行为一致性比对**（而非仅存在性检查 / 仅源码扫描）。⑤ **措辞层面的相似性比对无效**：攻击靠 scanner-guided rewriting 改措辞保留工件本体 ⇒ 检测必须落到工件级（字节码/代码对象归一化后比对），不能落在文本级。
- 提升层：可复用 Skill（技能扫描与准入）/ 工具（执行面校验）。触发词：PyCache Trap、字节码缓存替换、检查面不等于执行面、__pycache__ 扫描、行为一致性比对、92.8% Recall 10.0% FPR、EAV typed execution graph。

## 技能「选择阶段」存在不需要任何注入痕迹的攻击面：用户提示与技能描述单看都良性，靠语义关系塑形即可把选择率从 15.2% 推到 63.5%，而人工评审只拦住 2.9%、五个 LLM 检查器平均放行 82.9%（来源：arxiv.org/abs/2609.02035（ISM）42,386B，2026-10-09 一手 curl HTTP 200 逐串命中 `increases the average target-selection rate (TSR) from 15.2% to 63.5%` / `73.5% TSR, only 9.8 percentage points below Explicit Steering` / `Human reviewers block ISM in only 2.9% of judgments, versus 91.4% for Explicit Steering` / `five LLM-based inspectors pass ISM at an average rate of 82.9%, versus 37.4%`）
- **实证**：① 攻击定义「even when the user prompt and skill description appear benign **in isolation**, their **semantic relationship** can still be strategically shaped to favor an attacker-chosen skill」；② 三阶段策略「broaden semantic coverage, strengthen target distinctiveness, and preserve natural prompt wording」；③ 跨度「Across four task domains and eight selector models, ISM increases the average TSR from **15.2%** to **63.5%**」；④ 与显式操纵的对照「In a matched comparison, ISM achieves a **73.5%** TSR, **only 9.8 percentage points below** Explicit Steering」；⑤ **人审几乎无效**「Human reviewers block ISM in only **2.9%** of judgments, versus **91.4%** for Explicit Steering」；⑥ **机审同样失效且方向相反**「five LLM-based inspectors **pass ISM at an average rate of 82.9%**, versus **37.4%** for Explicit Steering」。
- **判据**：① **"内容干净"不构成安全证据，因为被操纵的是关系不是内容**：提示与描述各自过审、组合起来仍能定向 ⇒ 检查必须落到"这个技能为什么会被选中"，逐件审查对这类攻击结构性盲。② **显式与隐式的拦截率差 31 倍（91.4% vs 2.9%），说明我们现有的"看一眼内容"式人审只对显式攻击有效**：把人审写进控制项时，必须声明它只对哪一类攻击起效，否则等于在控制矩阵里记了一个 2.9% 的措施却按 91.4% 上报。③ **LLM 检查器不是人审的替代品，是同一种盲的另一种形态**：对显式操纵放行 37.4%、对隐式放行 82.9% ⇒ 隐式攻击对机器评审比对人更宽松；加 LLM 检查器不能补人审的洞，两者在 ISM 上同向失效。④ **隐式攻击的代价只有 9.8pp，防御方却要付出"看起来正常"的全部伪装成本**：有效性损失这么小 ⇒ 不能假设攻击者会为了绕过而留下异常措辞；"读起来自然"不是良性信号。⑤ **选择阶段必须引入与描述无关的第二路判据**：既然描述可被塑形，那么最终选谁就不能只由描述与请求的语义匹配度决定 ⇒ 需要不可由描述单独影响的锚（安装位置 / 显式白名单 / 来源信任档），这与 r472A「安装位置决定谁跑」互补——那条是实测事实，本条给了"为什么必须这样"的攻击面证据。⑥ **报告口径**：任何"已通过人工审核"的声明，只在其针对显式攻击时成立；对隐式选择操纵，现行人工流程的实际拦截率是 2.9%。
- **与既有能力分工**：r439A「审批校验验签发者是否有权为本动作签发」管**授权链**；r437A「形态先验权限档」管**形态决定权限下限**；本条管**选择阶段这一前置入口**（授权与形态都还没生效之前，技能就已经可能被选中了）。
- 提升层：可复用 Skill（准入审查）/ 工具（选择面控制项）。触发词：ISM、Implicit Skill-Selection Manipulation、Semantic Matching、15.2% 到 63.5%、2.9% 人工拦截、82.9% LLM 放行、语义关系塑形、选择阶段攻击面、skill selection poisoning。

## 拦截项要分「可翻墙」与「不可翻墙」两档并显式标注；下架 ≠ 撤权（全文见 references/knowledge-base.md §下沉·skills-security-check·拦截分档）

## r485C · 目录「有无安全标记」要先问「扫不扫」：无标记有两种成因；多家扫描源可并列且允许结论冲突；第三方目录的限流窗口可能是「日」（来源：skillsmp.com/docs/api 503,097B + skillsmp.com 302,679B + www.skills.sh/anthropics/skills/pdf 122,581B，2026-10-10 r485C 一手 curl 实拉逐串命中 `We don't scan for malware (yet)` / `not a live ranking, quality certification, or safety review` / `DAILY_QUOTA_EXCEEDED`×3 / `X-RateLimit-Daily-Limit`×6 / `Gen Agent Trust Hub`×2 / `Socket`×2 / `Snyk`×2）

- **★「没有安全标记」有两种成因，须先分离**：SkillsMP FAQ 原文「**We don't scan for malware (yet).** This is community-driven content」+ 目录页自述「A maintained selection of public examples, **not a live ranking, quality certification, or safety review**」。判据：**在"目录不扫描"的前提下，无标记 = 未测评，不等于"通过了测评"**；采信一个目录的结论前，第一问必须是「该目录究竟扫不扫」，这是二值属性而非程度问题。与 §「已审核是结论不是证据」（r472B）互补：那条给的是**方法学页缺失**这一机检负证据，本条给的是**目录明示不扫描**的一手原文，二者互为佐证但证据形态不同。
- **★同一技能可并列多家扫描源，且允许结论冲突**：skills.sh 明细页同时列出三个独立扫描源（`Gen Agent Trust Hub` / `Socket` / `Snyk`）。判据：**"有徽章"不等于"全绿"**——装机判据应写成**逐源列结论**，而不是"有无 Security Verified"这一个布尔量；把多源结论折叠成单值会直接抹掉源间分歧。本轮**判级值（PASS/WARN）在 HTML 中 0 命中**（JS 渲染），故具体判级不入账，只入"多源并列"这一形态。
- **★第三方目录 API 的限流窗口可能是「日」不是「分」**：SkillsMP 返回 `X-RateLimit-Daily-Limit` / `X-RateLimit-Daily-Remaining`，错误码含 `DAILY_QUOTA_EXCEEDED`（429，与 `INVALID_OCCUPATION` / `INVALID_LANGUAGE` 同族机检枚举）。判据：**日配额耗尽后原地重试零收益**——退避策略须先判窗口类型（日/时/分），日配额须改调度到次日或换用缓存，不能套用分钟级指数退避；批量核验脚本要把剩余配额当输入，而不是把 429 当瞬时抖动。
- 提升层：工作流 / 工具。触发词：目录不扫描、无标记两种成因、not a live ranking、多源并列、逐源列结论、徽章不等于全绿、日配额、DAILY_QUOTA_EXCEEDED、X-RateLimit-Daily、限流窗口类型。

## r488C · 多源审计「可并列但不可归并」：三家词表不同构，折叠成单一 verdict 必然失真；同时更正 r485C 的通道结论——不入账的是「统一判级」而非「判级值」（来源：www.skills.sh/audits 387,367B，2026-10-10 一手 curl 逐串命中 `Combined security audit results from Gen Agent Trust Hub, Socket, and Snyk.` 与 `Safe`×23 / `Low Risk`×17 / `Med Risk`×12 / `alerts`×52 / `Pending`×72 / `Socket`×29 / `Snyk`×29；r488C 落地）
- **实证**：skills.sh `/audits` 页自述聚合三家来源（Gen Agent Trust Hub / Socket / Snyk），但三家的输出**形态互不相同**：Gen 给形容词级（`Safe` / `Low Risk` / `Med Risk`），Socket 给计数级（`N alerts`），Snyk 给分级级；另有独立的 `Pending` 未扫描态（72 次）。**字面串 `PASS` / `WARN` 在该站确实不存在。**
- **判据**：① **不同词表不可比，聚合只能并列不能归并**：形容词级与计数级之间没有映射函数 ⇒ 把三源折成一个"是否通过"会丢掉"Snyk 说中风险但 Socket 说零告警"这类最关键的分歧；报告须**逐源保留原形态**，并允许并列冲突。② **`Pending` 是第三态，既非通过也非失败**：把它填成"通过"（默认）会虚增覆盖率，填成"失败"会污染阳性率 ⇒ 未扫描必须单独成态并在覆盖率分母中显式扣除。③ **更正 r485C**：r485C 因「`PASS/WARN` 0 命中（JS 渲染）」判「判级值不入账」——本轮一手核验表明 raw HTML **机读可得**（387KB 全文含三源异构词表），**真正的结论应是"统一判级不可入账，各源原值可入账"**；把"没有统一词表"误记成"取不到判级"，属于把取证失败与对象性质混为一谈。④ **"多源并列"的实现前提是有源可列**：r485C 只立了"允许冲突"的形态，本条补齐"各源值怎么取、Pending 怎么算" ⇒ 二者合起来才是可用的多源聚合判据。
- **与既有能力分工**：r485C「目录扫不扫是二值属性」管**该不该采信这个目录**；r486C「阳性率最高的扫描器在确证恶意上最低」管**多源之间怎么比强弱**；本条管**多源结论以什么形态同时呈现**。
- 提升层：可复用 Skill（安全校验）/ 工具（多源聚合）。触发词：Combined security audit results、Safe / Low Risk / Med Risk、alerts 计数、Pending 第三态、词表不同构不可归并、逐源列原形态、判级值可入账但统一判级不可。

## r488C-2 · 校验「字段存在」是假信号：有声明字段但值为空、或有值但实现里没有比对，都必须判为未校验；三种失效形态要分态报告（来源：skillhub.cn/install/install.sh 483B（真 bash，非 SPA 壳），2026-10-10 一手 curl 全文核验：`KIT_URL="https://skillhub-1388575217.cos.ap-guangzhou.myqcloud.com/install/latest.tar.gz"` 后直接 `curl -fsSL "$KIT_URL"` + `tar -xzf` + `bash "$INSTALLER" "$@"`，全文 `sha256sum|shasum|openssl dgst` **0 命中**；r488C 落地）
- **实证**：SkillHub 安装脚本从对象存储直拉 `latest.tar.gz`，解包后立即 `bash` 执行，**整段脚本不含任何摘要校验**。即"从网络取可执行包并运行"这条链路上没有任何完整性闸门。
- **判据**：① **声明 ≠ 实现，校验判据必须是「有值 且 有比对发生」**：把"响应里有 sha256 字段"当成"已校验"，是把接口契约误当成运行时行为 ⇒ 校验结论只能下在**实际比对动作**上。② **三种失效形态必须分态，不能合并成"未校验"**：`字段缺失`（契约面就没有）/ `字段存在但为空`（契约面有、供给侧没填）/ `有值但实现无比对`（声称校验、代码里没做）⇒ 三者的修复责任方分别是 契约设计者 / 供给方 / 实现方，合并记账会找错人。③ **"文档化了校验"本身就是风险线索**：文档与实现不一致时，文档会给人虚假安全感 ⇒ 审计时要专门做"文档声明 vs 代码行为"的一致性核对，而不是只读文档。④ **安装链路上拉远端包直接执行是最高危形态**：无校验 + 无签名 + 直接 `bash` ⇒ 安装类脚本的审查优先级应高于普通技能包，因为它执行在用户机器上且绕过技能扫描面。⑤ **诚实边界**：本轮另探 `skillhub.cn/install/version.json` 与 `/version.json`、`/api/version.json` 三路径**均返回 7,429B SPA 壳**，未复现上游所述 `{"sha256":""}` 空串原文 ⇒ **空串那一条不入账**，只落本条可由 install.sh 一手证实的"有声明无实现"形态。
- **与既有能力分工**：r487/r485C「缺签名文件时回退保留旧版」管**签名文件缺失时的处置**；本条管**签名/摘要字段存在但没被真正使用**。
- 提升层：可复用 Skill（安全校验）/ 工具（安装链路审查）。触发词：sha256 字段存在但未比对、声明与实现一致性核对、latest.tar.gz 无校验、安装脚本直拉远端包执行、三种校验失效形态、空串不入账。

## r490C · 自报风险分级是「闭域单选」：没选与多选必须落成机检失败态，不能当缺失字段宽容处理（来源：docs.dify.ai/llms-full.txt 2,695,981B，2026-10-10 r490C 一手 curl 实拉逐串命中 `Select exactly one of **Low risk**, **Medium risk**, or **High risk**. The repository applies a matching \`risk:*\` label. Selecting none or multiple levels produces \`risk: missing\` and a bot comment.`）
- **判据**：① **分级是「恰好一个」的闭域约束，不是可选字段** ⇒ 安全分级一旦设成可选项，就等价于允许无分级发布。② **「没选」与「多选」落到同一个失败标签 `risk: missing`** ⇒ 失败态不区分方向，排障时必须回查原始选择而不是只看结果标签。③ **判据由外部机检闭环**：作者自报不能自证，须有独立的机器人/校验器回写结论 ⇒ 自报分级只有配上机检才有意义。④ **与既有「风险档位由可能性 × 影响决定」互补**：那条管**怎么定级**，本条管**定级这个动作本身的合规形态**（必须选、只能选一个、没选即失败）。
- **与既有能力分工**：r405「风险档位算术与判定者分离」管定级方法；本条管分级的存在性与唯一性校验。
- 提升层：可复用 Skill（安全审查清单）/ 工作流（发布门禁）。触发词：风险分级闭域单选、Selecting none or multiple、risk: missing、自报分级机检闭环、分级是必填不是可选。

## r492C · 安装器「假成功」是三层结构的复合故障：计数变量活不到汇总行、落盘结果被硬编码成功吞掉、汇总口径与成功无关审计时必须逐层各验一次（来源：www.modelscope.cn/skills/install.sh 27,039B + github.com/prompt-security/clawsec README 8,314B，2026-10-10 r492C 一手 curl 实拉）
- **判据（安装侧三层）**：① **pipe-into-while 的子 shell 使计数失效**：`echo "$COLLECTION_SKILLS" | while read -r skill` 循环体里的 `success_count=$((success_count + 1))` / `fail_count=$((fail_count + 1))` 全部发生在子 shell，外部的 `local fail_count=0` 永远保持初值 ⇒ **计数点与汇总点不在同一进程 = 计数必然丢失**，审计安装器先看 while 是不是被管道喂的。② **结果位被硬编码覆盖**：复制/提取函数末尾直接 `return 0`，且调用方 `install_single_skill` 末尾亦 `return 0`，中间的 `cp -r` 失败既不检查返回码也不被 set -e 捕获 ⇒ 落盘残缺不影响返回_success_。③ **汇总口径与成功无关**：最终 `print_success "共安装 $total_count 个 Skills"`，而 `total_count` 来自 `echo "$COLLECTION_SKILLS" | wc -l`（清单条目数）⇒ 即使全部失败也报「共安装 N 个」，且用绿框 finish 态呈现。④ **三层可分别单独成立**：只要修好计数而不修 return 0，报告依旧假；只修 return 0 而计数仍丢，报告依旧假 ⇒ 判据要**逐计数点**写，不能整体判定"这个安装器可不可信"。
- **判据（门禁侧两段）**：⑤ **clawsec 把供应链门禁拆成先验/后验两段**：装载前校验签名与 checksum manifest（`Verifies the advisory feed and checksum manifest before matching published risk against installed skills`），装载后做 configuration drift 基线比对（`audit agent environments`、`Gives platform-specific skills baselines for critical files, configuration, attestations, and release artifacts`），破坏性动作另过 approval-gate（`approval-gate risky installs`）⇒ **「装时干净」不豁免「装后漂移」**，二者是时间轴的两半，只做一半等于只堵一头。⑥ **覆盖范围要显式声明**：clawsec 明示覆盖 OpenClaw / NanoClaw / Hermes / Picoclaw 四个 runtime ⇒ 门禁的适用范围必须写明目标面，避免「装了就有保护」的错觉。
- **与既有能力分工**：r490C「自报分级须外部机检闭环」管**元数据真不真**；本条管**安装动作本身的成败信号真不真**。
- 提升层：可复用 Skill（安装器与装载审计）/ 工作流（供应链门禁时间轴）。触发词：假成功、pipe-into-while、fail_count 丢失、return 0 吞失败、wc -l 当成功数、checksum manifest 先验、configuration drift 后验、approval-gate。

## r495C · 引用他方「校验结论」前必须实证三件事：取值域是否含「无法判断」、位点是前置还是终身、失败分支是 fail-open 还是 fail-closed（来源：cloudcache.tencent-cloud.com/qcloud/tea/app/skillhub/assets/skill-hub.oq3neru1.js 3,748,192B，2026-10-10 r495C 一手 curl 实拉逐串命中 `Ew={fail:"Pay Skill 改造检查未通过",partial:"Pay Skill 改造部分通过",unknown:"Pay Skill 改造无法判断",pass:"Pay Skill 改造检查通过"}` / `Ij={fail:"支付宝付费改造检查未通过",…unknown:"支付宝付费改造无法判断",…}` / `if("pass"===s.compliance)return void(await xe());re(s),J(!1)}catch(q4){console.warn("[X402 precheck] 检查失败，跳过并直接提交：",q4),await xe()}` / `"pass"!==s.compliance?ne(s):doSubmit()` / `precheck-alipay` / `此密钥明文仅展示一次,关闭后将无法再次查看完整密钥` / `RSA 2048 私钥（PEM 格式）…**仅展示一次，SkillHub 不存储**`）
- **判据**：① **取值域要数到第四态**：本例 `compliance` 是 `fail/partial/unknown/pass` 四值，`unknown` 的文案是「无法判断」——它既不是待定（Pending）也不是错误（Error），而是**判定能力缺失**；把四值当二值（通过/不通过）用，会把 unknown 吞成 pass 或 fail 中的一边。② **位点是「提交前置」不代表终身保证**：校验挂在 `POST /api/v1/community/skills/precheck-alipay`（multipart 直传 `file` 而非按 slug 引用）⇒ 校验对象是**当时上传的那个包**，包内容此后变更不在其覆盖范围；引用该结论时要写明「对哪一次提交有效」。③ **接口自身失败时是 fail-open**：三个调用点的 catch 分支原文都是「检查失败，跳过并直接提交」并直接执行提交 ⇒ **「有校验」不等于「不通过就拦下」**，只有当次返回非 pass 才弹窗拦截；审计必须单独看失败分支，不能只看有没有校验接口。④ **非 pass 与接口异常是两条完全不同的路径**：`"pass"!==s.compliance` 走提示弹窗，`catch` 走静默放行 ⇒ 同一个"没通过"在两种成因下结果相反。
- **验真责任外迁的识别法（同轮第二证）**：`content_hash` 有可复算的规范化算法，签名态分 `{kind:"signed"}` 与 `{kind:"unsigned",contentHash}`，但 RSA 2048 私钥官方明写「**仅展示一次，SkillHub 不存储**」，验签说明只存在于 `/docs/verify-signature` 文档层 ⇒ **提供方自签 + 平台不托管私钥 = 没有第三方验证器，验真责任 100% 落在消费侧**；判据：**看到签名先问"谁能验"——平台不持私钥即无人代验，消费方须自行实现规范化重算**，不能因为"有签名字段"就当成已验证。
- **与既有能力分工**：r488C「字段存在是假信号（缺失/空值/有值无实现三态）」管**校验声明本身**；r490C「自报分级是闭域单选」管**分级怎么填**；本条管**引用外部校验结论前要验什么**。
- 提升层：工具（第三方结论引用前校验）/ 工作流（上架门禁）。触发词：compliance 四态、unknown 是无法判断、precheck-alipay、跳过并直接提交、fail-open 门禁、前置校验非终身、私钥不存储即无第三方验证器、content_hash 规范化重算。

## 「未列出」不是访问控制；且打包结果与源目录不是同一集合，审计要以包内实际内容为准（来源：skills.sh/docs/packs 45,129B，2026-10-11 r511B 一手 curl 200 实拉；逐串命中 `Packs are unlisted, not access-controlled` / `larger than 2 MB` / `Only skills that changed are re-downloaded`）
- **实证**：官方原文三点——①可见性「**Packs are unlisted, not access-controlled**: anyone with the pack URL can view and install it.」；②构建侧静默跳过「skips invalid skill files and omits binary files or individual files **larger than 2 MB**」；③更新侧增量「**Only skills that changed are re-downloaded**」。
- **判据**：① **把"不进搜索/未列目录"当私密性是错的**——未列出只减少发现路径、不减少可达性，拿到 URL 即可安装 ⇒ 任何「我没公开所以安全」的自证都不成立，含密钥的分发物必须假设已公开。② **打包结果是源目录的真子集且是静默裁剪的**：非法文件与超限文件被略过而不报错 ⇒ 审计对象必须是包内实际内容（解包后清点），不能拿源目录清单当交付清单。③ **增量更新使"本地没变"不等于"远端没变"**：只有变化项被重下 ⇒ 校验覆盖面要包含"本轮未重下的部分"，否则陈旧的本地副本会长期冒充最新。
- 提升层：可复用 Skill（分发与可见性语义）/ 工作流（交付审计）。触发词：unlisted not access-controlled、larger than 2 MB omitted、only skills that changed re-downloaded。

## 扫描器自述的规则数不能当门禁阈值；摄取上限须 fail-closed；基线抑制不能退化成永久豁免（来源：api.github.com/repos/NVIDIA/SkillSpector/contents/README.md 54,171B，2026-10-11 r511C 一手 curl 200 实拉 + `Accept: application/vnd.github.raw+json`；逐串命中 `71 vulnerability patterns across 17 categories` / `fails closed with an IngestLimitExceededError` / `MAX_FILE_BYTES` / `drift-tolerant glob rules` / `evidence-bound` / `--show-suppressed`）
- **实证**：官方原文四点——①自述口径「**71 vulnerability patterns** across **17 categories**: prompt injection, data exfiltration, privilege escalation, supply chain, excessive agency, output handling, system prompt override …」；②摄取上限「A breach of either ingest cap **fails closed** with an `IngestLimitExceededError`」，且「the per-file 1 MB analysis cap (`MAX_FILE_BYTES`) is a **separate, downstream limit**: it bounds what individual analyzers will read out of an **already-ingested** directory」；③基线可漂移「A baseline can also use **drift-tolerant glob rules** (by rule id, file path, or message)」；④基线的失效条件「**Exact fingerprint baselines are evidence-bound**: changing the scanned source or **SkillSpector version** keeps the finding **active until it is reviewed again**」，复核开关 `--show-suppressed`。
- **判据**：① **门禁阈值不能按扫描器自述的规则/类别数设**——自述是文档口径、实现是代码口径，两者会漂移（本例自述同时给「71 patterns」与「17 categories」两套计数）；阈值要按自己实测的命中分布定并周期重算。② **摄取超限必须 fail-closed**：直接抛错而不是截断；且「摄取上限」与「单文件分析上限」是**下游两道不同的闸**（`MAX_FILE_BYTES` 只约束已摄取目录内单个分析器读多少），超限事件必须可见——截断式降级等于静默少检。③ **基线抑制不能变成永久豁免**：抑制项可按 rule id / 路径 / 消息做漂移容忍，但源内容或扫描器版本一变，抑制自动失效并回到待复核；且必须能用 `--show-suppressed` 复核被抑制项，否则「抑制即消失」会形成无人察觉的覆盖盲区。
- 提升层：工具 / 可复用 Skill（扫描治理）。触发词：fails closed、IngestLimitExceededError、MAX_FILE_BYTES 下游限、drift-tolerant baseline、evidence-bound、--show-suppressed。

## 挂载/路径类配置必须过「二次校验」，且「省略访问模式」不等于只读（来源：docs.openclaw.ai/gateway/sandbox-vs-tool-policy-vs-elevated.md 9,792B，2026-10-11 r513A 一手 curl 200 实拉逐串命中 `pierces` / `validates bind sources twice` / `Symlink-parent escapes do not bypass blocked-path or allowed-root checks` / `Default is read-write if you omit the mode` / `effectively hands host control to the sandbox`）
- **判据**：① 路径类校验只做一次不够——先对**归一化源路径**校验，再解析到**最深存在祖先**后**再校验一次**，符号链接父目录逃逸因此无法绕过；不存在的叶子路径也要安全判定（`alias-out/new-file` 经符号链接父目录解析到阻断路径时整条挂载被拒）。② 挂载模式省略时默认是**读写**，安全审查里「未声明」一律按 rw 判，只有显式 `:ro` 才算只读。③ 任何把宿主控制面挂进沙箱的条目（`/var/run/docker.sock`）要单独点名——它等于把宿主控制权交出去。④ `workspaceAccess` 与 bind 模式是两套独立开关，不能互相代偿。
- 提升层：工具 / 工作流（沙箱与挂载审查）。触发词：binds、:ro、二次校验、最深存在祖先、符号链接逃逸、docker.sock、workspaceAccess。

## 策略一致性检查要分「无效 / 缺项 / 更弱」三态，另加「不可观测」第四态：只报"不一致"会掩盖失败方向（来源：docs.openclaw.ai/cli/policy/findings.md 18,932B，2026-10-11 r513B 一手 curl 200 实拉逐串命中 `policy/policy-conformance-invalid` / `policy/policy-conformance-missing` / `policy/policy-conformance-weaker` / `policy/sandbox-container-posture-unobservable` / `cannot observe it`）
- **判据**：① 比对基线与被检配置至少要三态：**语法无效**（invalid，比不了）、**缺项**（missing，规则不在）、**值更弱**（weaker，在但放宽了）——三者修复动作完全不同，压成"不一致"会造成误修。② 还要有第四态 **unobservable**：规则已启用但当前后端**无法观测**该姿态 ⇒ 「规则生效」不等于「规则可被验证」，验收时要问"这条规则在我这个后端上有没有观测点"。③ 发现项用 `域/条件` 命名空间编码（`policy/mcp-unapproved-server`、`policy/tools-required-deny-missing`…），让"缺 deny"与"有 deny 但被绕过"成为两个可区分的 ID，而不是同一条泛化结论。
- 提升层：工具 / 工作流（合规与配置审计）。触发词：invalid/missing/weaker 三态、unobservable、发现项命名空间、策略一致性。

## 技能装载的校验必须分「警告放行」与「跳过」两档，且诊断要可呈现：description 缺失是硬失败，外观问题是软失败（来源：agentskills.io/client-implementation/adding-skills-support.md 20,357B，2026-10-11 r513C 一手 curl 200 实拉逐串命中 `Lenient validation` / `warn, load anyway`×2 / `skip the skill`×2 / `64 characters` / `don't block skill loading on cosmetic issues` / `Record diagnostics`）
- **判据**：① 四类问题的处置**不是同一档**：name 与父目录名不匹配 → 警告但加载；name 超 64 字符 → 警告但加载；**description 缺失或为空 → 跳过该技能并记错**（description 是渐进式披露的必要条件，没有它等于该技能不可发现）；YAML 完全不可解析 → 跳过并记错。② 安全审查里要把「软失败」与「硬失败」分开报：**外观问题不得阻断加载**，否则一次格式整改会连锁下线一批技能；但**不可发现 = 不存在**，description 缺失不能降级成警告。③ 诊断必须落到可呈现面（debug 命令 / 日志 / UI），「静默跳过」会让技能莫名消失且无人察觉。
- 提升层：工具 / 工作流（技能校验与审查）。触发词：Lenient validation、warn load anyway、skip the skill、description 缺失即跳过、诊断可呈现。

## 作用域覆盖是**加法**且重复声明必须单调收紧：更弱的重复声明被显式拒绝，能否下放由「证据可归因性」决定（来源：docs.openclaw.ai `cli/policy/scopes.md` 4,160B，2026-10-11 r516A 一手 curl 取 `.md` 原文通道实拉、逐串命中）
- **实证（逐串）**：`Overlays are additive: the global rule still runs, and the scoped rule can add its own finding against the same evidence`（作用域规则**不替换**全局规则，可对同一证据再加一条 finding）；`A repeated scoped field for the same agent must be equally or more restrictive; a weaker duplicate claim is rejected (allow-lists are subsets, deny-lists are supersets, required booleans are fixed)`（同一字段的重复声明**必须等严或更严**，更弱者被拒——allow 列表必须子集、deny 列表必须超集、required 布尔固定）；`is not channel-attributable evidence, so it cannot be scoped by`（`session.dmScope` 不是渠道可归因证据 ⇒ 该项**只能保持全局**）；`evaluates the scoped rule against inherited global/default posture for that runtime agent id instead of skipping it`（作用域引用了不存在的 agent id 时**不跳过**，改用继承的全局/默认姿态评估）；`Every scope present in policy.jsonc must be valid and enforceable`。
- **判据**：① **叠加是加法不是替换**——给某一类对象"加严"不会抵消全局规则，审计时两条 finding 可能同时落在同一份证据上，不能当成重复项去重。② **"更严"必须是可判定方向**：同一字段被两个作用域各自声明时，系统不是取并集或取最后一条，而是要求单调收紧并把更弱的那条**拒掉**——配置里有冲突不是"谁在后面谁赢"，而是直接失败。③ **能否下放到某一级，取决于证据能不能归因到该级**：证据不可归因（这是会话级还是渠道级说不清）时强制保持全局，不得为了配置好看而下放。④ **引用了不存在的对象不算空配置**——按继承默认姿态评估而不是跳过，否则"写错一个 id"会静默变成"这条规则没生效"。
- 提升层：工具 / 工作流（安全策略与配置审计）。触发词：作用域叠加、加法不替换、更弱重复被拒、单调收紧、证据可归因性、不可下放的维度、不存在的 id 不跳过。

## 密钥「未配置」不是「没有密钥」，而是落到一个可猜的或另一个信任域的值上：回落会把两个本该独立的信任域合成一个（来源：docs.flowiseai.com `configuration/authorization/app-level.md` 7,734B，2026-10-11 r516B 一手 curl 取 `.md` 原文通道实拉、逐串命中）
- **实证（逐串）**：`Secret for refresh tokens (defaults to auth token secret if not set)`（刷新令牌密钥未设时**复用**访问令牌密钥）；`Session encryption secret (default: 'flowise')`、`Token validation audience claim (default: 'AUDIENCE')`、`Token validation issuer claim (default: 'ISSUER')`（未设时落到**写在文档里的常量**）；`otherwise, default values will be used, which could increase the chances of attackers to forge valid tokens and impersonate users`（官方明示：不配即用默认值，攻击者可**伪造有效令牌并冒充用户**）。
- **判据**：① 审计"这一项没配"时，结论**不能停在"未设置"**，必须继续追"运行时落到了什么值"——落到文档公开的常量，等于签名密钥已经公开。② **回落复用另一个密钥比常量默认更隐蔽**：`refresh` 未设则复用 `auth` 的密钥，于是"短期访问令牌域"与"长期刷新令牌域"合并成一个域，攻破短令牌即可续出长会话——两个信任域退化成一个，而配置面看起来"只少设了一项"。③ **"没配"要按有效密钥计入资产清单**，不能按"无密钥"从清单里剔除；默认值的安危判据仍是"它单独能不能构成授权"，但它构成的授权要**按默认值的可预测性**升级。
- 提升层：工具 / 工作流（凭据与密钥面审计）。触发词：默认值可伪造、回落复用另一密钥、信任域合并、未配置不等于没有、JWT 默认密钥、刷新令牌复用。

## 「读 / 写」不是同一能力的两档：作用域的危险度由**副作用落在谁的机器上**决定，不看动词（来源：pipedream.com/docs/conduit/use/api/scopes.md 3,110B，2026-10-11 r516C 一手 curl 取 `.md` 原文通道实拉、逐串命中）
- **实证（逐串）**：`A stdio connector launches a command on each workspace member's own machine (through the conduit CLI), not on the server`（`stdio` 连接器在**每个成员自己的机器**上启动命令，不在服务器）；`granting it is effectively granting the ability to run code on your members' machines`；`grant connectors:read alone where a client only needs to inspect connectors`；`This is the same trust boundary that makes connector management a workspace-admin operation`。
- **判据**：① **名字只差一个动词的两个作用域，可能是两个完全不同的信任域**——判断危险度要追到"副作用落在哪台机器、哪个进程"，不要靠 `read`/`write` 字眼分级；本例 `connectors:write` 的实质不是"能改配置"，而是"能在成员本机执行代码"。② **"只读"是唯一能显著降权的那一档**：只要需求是查看/盘点，就应显式只授予 read，而不能用"反正都要接 API 就一起给 write"。③ **权限面要给出"为什么这一档这么高"的落点说明**，否则使用者会把命名相近的作用域当成梯度。④ 与 ssc「运行期可执行面的声明权归运营方」互补：那条管**谁有权声明清单**，本条管**被授予的能力最终落在谁的机器上**。
- 提升层：工具 / 安全边界（授权面审查）。触发词：read 与 write 不是梯度、作用域落点机器、stdio 在成员本机、connectors:write 等于执行代码、只授予只读。

## 作用域覆盖是**加法**且重复声明必须单调收紧：更弱的重复声明被显式拒绝，能否下放由「证据可归因性」决定（来源：docs.openclaw.ai `cli/policy/scopes.md` 4,160B，2026-10-11 r516A 一手 curl 取 `.md` 原文通道实拉、逐串命中）
- **实证（逐串）**：`Overlays are additive: the global rule still runs, and the scoped rule can add its own finding against the same evidence`（作用域规则**不替换**全局规则，可对同一证据再加一条 finding）；`A repeated scoped field for the same agent must be equally or more restrictive; a weaker duplicate claim is rejected (allow-lists are subsets, deny-lists are supersets, required booleans are fixed)`（同一字段的重复声明**必须等严或更严**，更弱者被拒——allow 列表必须子集、deny 列表必须超集、required 布尔固定）；`is not channel-attributable evidence, so it cannot be scoped by`（`session.dmScope` 不是渠道可归因证据 ⇒ 该项**只能保持全局**）；`evaluates the scoped rule against inherited global/default posture for that runtime agent id instead of skipping it`（作用域引用了不存在的 agent id 时**不跳过**，改用继承的全局/默认姿态评估）；`Every scope present in policy.jsonc must be valid and enforceable`。
- **判据**：① **叠加是加法不是替换**——给某一类对象"加严"不会抵消全局规则，审计时两条 finding 可能同时落在同一份证据上，不能当成重复项去重。② **"更严"必须是可判定方向**：同一字段被两个作用域各自声明时，系统不是取并集或取最后一条，而是要求单调收紧并把更弱的那条**拒掉**——配置里有冲突不是"谁在后面谁赢"，而是直接失败。③ **能否下放到某一级，取决于证据能不能归因到该级**：证据不可归因（这是会话级还是渠道级说不清）时强制保持全局，不得为了配置好看而下放。④ **引用了不存在的对象不算空配置**——按继承默认姿态评估而不是跳过，否则"写错一个 id"会静默变成"这条规则没生效"。
- 提升层：工具 / 工作流（安全策略与配置审计）。触发词：作用域叠加、加法不替换、更弱重复被拒、单调收紧、证据可归因性、不可下放的维度、不存在的 id 不跳过。

## 密钥「未配置」不是「没有密钥」，而是落到一个可猜的或另一个信任域的值上：回落会把两个本该独立的信任域合成一个（来源：docs.flowiseai.com `configuration/authorization/app-level.md` 7,734B，2026-10-11 r516B 一手 curl 取 `.md` 原文通道实拉、逐串命中）
- **实证（逐串）**：`Secret for refresh tokens (defaults to auth token secret if not set)`（刷新令牌密钥未设时**复用**访问令牌密钥）；`Session encryption secret (default: 'flowise')`、`Token validation audience claim (default: 'AUDIENCE')`、`Token validation issuer claim (default: 'ISSUER')`（未设时落到**写在文档里的常量**）；`otherwise, default values will be used, which could increase the chances of attackers to forge valid tokens and impersonate users`（官方明示：不配即用默认值，攻击者可**伪造有效令牌并冒充用户**）。
- **判据**：① 审计"这一项没配"时，结论**不能停在"未设置"**，必须继续追"运行时落到了什么值"——落到文档公开的常量，等于签名密钥已经公开。② **回落复用另一个密钥比常量默认更隐蔽**：`refresh` 未设则复用 `auth` 的密钥，于是"短期访问令牌域"与"长期刷新令牌域"合并成一个域，攻破短令牌即可续出长会话——两个信任域退化成一个，而配置面看起来"只少设了一项"。③ **"没配"要按有效密钥计入资产清单**，不能按"无密钥"从清单里剔除；默认值的安危判据仍是"它单独能不能构成授权"，但它构成的授权要**按默认值的可预测性**升级。
- 提升层：工具 / 工作流（凭据与密钥面审计）。触发词：默认值可伪造、回落复用另一密钥、信任域合并、未配置不等于没有、JWT 默认密钥、刷新令牌复用。

## 「读 / 写」不是同一能力的两档：作用域的危险度由**副作用落在谁的机器上**决定，不看动词（来源：pipedream.com/docs/conduit/use/api/scopes.md 3,110B，2026-10-11 r516C 一手 curl 取 `.md` 原文通道实拉、逐串命中）
- **实证（逐串）**：`A stdio connector launches a command on each workspace member's own machine (through the conduit CLI), not on the server`（`stdio` 连接器在**每个成员自己的机器**上启动命令，不在服务器）；`granting it is effectively granting the ability to run code on your members' machines`；`grant connectors:read alone where a client only needs to inspect connectors`；`This is the same trust boundary that makes connector management a workspace-admin operation`。
- **判据**：① **名字只差一个动词的两个作用域，可能是两个完全不同的信任域**——判断危险度要追到"副作用落在哪台机器、哪个进程"，不要靠 `read`/`write` 字眼分级；本例 `connectors:write` 的实质不是"能改配置"，而是"能在成员本机执行代码"。② **"只读"是唯一能显著降权的那一档**：只要需求是查看/盘点，就应显式只授予 read，而不能用"反正都要接 API 就一起给 write"。③ **权限面要给出"为什么这一档这么高"的落点说明**，否则使用者会把命名相近的作用域当成梯度。④ 与 ssc「运行期可执行面的声明权归运营方」互补：那条管**谁有权声明清单**，本条管**被授予的能力最终落在谁的机器上**。
- 提升层：工具 / 安全边界（授权面审查）。触发词：read 与 write 不是梯度、作用域落点机器、stdio 在成员本机、connectors:write 等于执行代码、只授予只读。

- **凭据变量化不消除构建期锚点（dynamic connection / build-time value）（来源：2026-10-11 r517A 一手 curl 取 `.md` 原文实拉、逐串命中）**：本章已下沉 `references/knowledge-base.md`（r517A）。
- **强制机制失去强制能力时的三档姿态；限流 active/inactive 两态（来源：2026-10-11 r517B 一手 curl 取 `.md` 原文实拉、逐串命中）**：本章已下沉 `references/knowledge-base.md`（r517B）。
- **换密钥是替换非并存；密钥+盐两个独立配置共同决定可解密性（来源：2026-10-11 r517C 一手 curl 取 `.md` 原文实拉、逐串命中）**：本章已下沉 `references/knowledge-base.md`（r517C）。

## 禁自审批必须在 UI 与 API 两个面各自强制；审批链接的作用域默认最小（step 级），放大到 flow 级是显式动作，且「可关闭」本身是可配置项（细则见 KB，2026-10-11 r519 下沉）（全文见 references/knowledge-base.md §下沉·skills-security-check·禁自审批必须在UI与API两个面各自强制审批链接的作用域默认最小step级放大到flow级是显式动作且可关闭本身是可配置）

## 执行时限类默认值会随版本整倍漂移升级后既有超时标定作废长任务须重测阈值（细则见 KB，2026-10-11 r524A 下沉）（全文见 references/knowledge-base.md §下沉·skills-security-check·执行时限类默认值会随版本整倍漂移）

## 探活判定用失败状态码白名单而非非200即失败鉴权与限流类4xx5xx恰是端点健在的证据（细则见 KB，2026-10-11 r524C 下沉）（全文见 references/knowledge-base.md §下沉·skills-security-check·探活判定用失败状态码白名单）

## 上架 / 准入前置必须写成「可机检的强制项清单」并显式声明 mandatory；凭据索取量与测试产物本身也是受审面（来源：developers.make.com/custom-apps-documentation/app-review/prerequisites.md 6,129B，2026-10-11 r525A 一手 curl 200 取 `.md` 原文实拉、逐串命中）

- **实证（逐串）**：强制声明 `The items above are mandatory for each app.`（以独立 warning hint 单列在清单之后）；强制项逐条含 `The base and connection have [sanitization] of sensitive data, e. g. API key or token`、`error handling`、`Search modules, trigger modules, and RPCs have a limit parameter`、`have pagination if it's supported in the service API`、`The app has a universal module`、`All modules have the correct interface depending on the output from the module`；功能面 `Your custom app uses a web service that is not already available in Make`、`Avoid duplicating the same functionality as iterators, aggregators, or other tools in Make`、`has to use only credentials that the service requires to create a connection. Don't request any additional credentials from the user`、`If your custom app is a scraper app, it can't include the name of a third-party service in your app or module names`；测试面 `you must create test scenarios to show that the custom app works. Use each module of the custom app in at least one test scenario`、`Make sure that the testing scenarios and their execution logs don't contain personal or sensitive data`。
- **判据**：① **准入清单的价值不在条数，而在「哪几条是 mandatory 且可机检」**——本页把 sanitization / error handling / limit / pagination / universal module / interface 逐条列出后单句声明 mandatory；不带 mandatory 声明的「最佳实践」到使用者手里就被当成可裁剪建议 ⇒ 任何上架或发布门禁都要显式标注强制项与其机检方式（能 grep / 能跑用例），只有描述性文字的清单一律视为未设门禁。② **凭据索取量本身就是准入项**：只索取连接服务所必需的凭据、不得多要；包装类不得在名称里带第三方服务名 ⇒ 准入要问「它要的凭据是否超过完成功能所需」，超过即退回，因为这一条决定了泄露面而不是便利性。③ **测试证据是受审面不是免责面**：每个模块至少一个测试场景（覆盖率是硬要求），且测试场景与执行日志不得含个人或敏感数据 ⇒ 「我有测试」不等于通过审查，测试产物要过同一道敏感数据检查；把测试当免责证据会顺带把日志里的真实密钥提交上去。④ **重复实现平台已有能力（iterator / aggregator 等）本身是退回事由** ⇒ 准入判的是「是否新增能力」而不是「能否跑通」。
- **更正（对 Qoder r527-Q-B 建议 B2）**：本页**无**「必须处理限流」条款（对 `rate limit` / `retry` / `throttl` 三键 grep 均 0 命中）——限流属 best-practices 面、不在该前置页；上架强制清单以本页实测条款为准，不采信转述中的限流项。
- 提升层：可复用 Skill / 工作流（上架与准入门禁）。触发词：mandatory 强制项清单、上架前置、sanitization 强制、pagination / limit 强制、凭据最小化准入、测试日志含敏感数据、重复平台能力退回。

## 公钥信任方向须按文档用途判入站保密与出站认证两类不可互推且反向取证零命中同权重（细则见 KB，2026-10-12 r526B 下沉）（全文见 references/knowledge-base.md §下沉·skills-security-check·公钥的信任方向必须按文档写明的用途判）

## 人工豁免是带制品指纹可轮询复查的终态须绑SHA256与任务号且计费只在成功侧（细则见 KB，2026-10-12 r526B 下沉）（全文见 references/knowledge-base.md §下沉·skills-security-check·人工豁免不是关掉告警而是带制品指纹可轮询复查的终态）

## 技能自带的展示文本是不可信输入：宿主须做「去控制字符＋转义尖括号防仿冒内部格式」两级消毒，且该消毒绑定客户端版本下限（来源：code.claude.com/docs/en/skills.md 107,130B，2026-10-12 r528C 一手 curl 200 逐串命中 `Claude Code sanitizes the display text the skill supplies, such as its description. It removes control characters, and in text that reaches Claude, such as the description, it also escapes angle brackets so the text can't imitate Claude Code's internal formatting. This sanitization requires Claude Code v2.1.228 or later.` / 同页 `A skill can grant itself broad tool access, so review the allowed-tools of skills checked into a repository before you run Claude Code there.`；r528C 落地）
- **实证**：宿主对技能自带的显示文本（例举 `description`）做两级处理——**一律移除控制字符**；**对会进入模型上下文的文本再做尖括号转义**，官方给的理由是 `so the text can't imitate Claude Code's internal formatting`。该消毒**要求客户端 v2.1.228 或更高**。
- **判据**：① **技能包里的文本字段要按"陌生人的上传"对待，不是按"作者自己的说明"对待**：description / 名称 / 展示文案都能被作者任意填写 ⇒ 审查清单里"文本字段"是与"代码/脚本"并列的受审面，不能因为"只是描述"就跳过。② **两级消毒防的是两类不同攻击**：控制字符防的是**显示层欺骗**（不可见字符、覆盖、伪造排版），尖括号转义防的是**拟人层欺骗**（让技能文本长得像宿主的格式化输出/系统提示）。只做前者，技能仍可用伪标签冒充系统消息 ⇒ 审查时要分别问"控制字符清了没有"与"会不会被读成内部格式"。③ **"进不进模型上下文"是分级依据**：官方只转义**会到达模型的那部分文本**，说明分级维度是**读者**而不是字段类型 ⇒ 建立分级规则时先标"这段给谁看（人/模型/两者）"，再决定处置强度；按字段类型分级会漏。④ **消毒能力有版本下限**：`requires Claude Code v2.1.228 or later` ⇒ "宿主会消毒"这个前提在旧客户端上不成立；审查结论若依赖宿主侧消毒，必须写明"仅当宿主 ≥ 该版本"，否则等于给未打补丁的环境发了通过。⑤ **与"技能可自我授予宽权限"同页并列**：同一份文档既警告技能能给自己批工具、又说明宿主在消毒它的文本 ⇒ 审查一个技能包时，**代码/权限声明/展示文本三面要一起过**，只审代码会把"用描述骗模型"这一路整条漏掉。⑥ 与 §公钥信任方向按用途判、§豁免带指纹可复查 互补：那两条管**凭据与处置**，本条管**包内自带文本的注入面**。
- 提升层：工具（包内文本消毒）/ 工作流（上架审查三面）。触发词：技能描述消毒、控制字符移除、尖括号转义防仿冒、消毒版本下限、展示文本不可信、包名/描述注入面。

## 扫描结论必须带「完备性」一等字段：`is_complete`/`scope_exclusions`/`analyzer_statuses`/`limitations` 四件套入账，「扫不完备」与「扫出问题」是两条独立退出理由，覆盖率高不等于扫全了（来源：raw.githubusercontent.com/NVIDIA/SkillSpector/main/docs/scan-completeness.md 17,670B，2026-10-12 r541C 一手 curl 200 逐串命中 `analysis_completeness.status` / `is_complete` / `scope_exclusions` / `analyzer_statuses` / `limitations` / `The report raises an otherwise SAFE recommendation to CAUTION for incomplete analysis while retaining the actual score and severity` / `default CLI exit 0 is not an installation-safety verdict` / `component coverage can still read 100% ... Consumers must use is_complete and the ledger, not the coverage percentage alone`；提名 Qoder r538-Q-C ①）
- **实证**：SkillSpector 的完备性文档把「扫全了没有」做成了结构化字段而不是报告里的一句话：JSON/MCP 输出暴露 `analysis_completeness.status`、`is_complete`、`ledger_exceptions`、`scope_exclusions`、`analyzer_statuses`、`limitations` 与 `execution_successful`；异常条目带 reason/message/path/fatality/可用源码行数/适用限额指标。三条硬规则：① **完备性不足时把原本 `SAFE` 的结论强制升为 `CAUTION`**（实际分数与严重级保留，不改分只改结论档）；② **默认 CLI exit 0 不是安装安全裁决**——MCP 侧另要求执行成功、分析完整、零个完全未检文件、分数 ≤50；③ **组件覆盖率可以显示 100% 而系统事件仍记录未解的解释项** ⇒ 消费方必须读 `is_complete` 与 ledger，不能只看覆盖率。
- **判据**：① **「扫不完备」与「扫出问题」必须分设两条退出理由**：前者是证据不足（未知），后者是证据确凿（阴性/阳性）⇒ 混为一条会让「没扫到」伪装成「扫了没问题」；退出码与结论档都要能区分这两种情况。② **完备性四字段是扫描报告的最小必备集**：`is_complete`（总判）/ `scope_exclusions`（哪些没进范围）/ `analyzer_statuses`（每个分析器干了没有）/ `limitations`（已知限制）——缺任何一个，「已扫描」的声明就不可审计；对不完备的结论**强制降档**（SAFE→CAUTION）且不做乐观的分数修正。③ **覆盖率 100% 是过程指标不是结论指标**：每个文件都被分析器碰过，仍可能有未解释项 ⇒ 判断「扫全了没有」的唯一依据是完备性字段与 ledger，不是覆盖率数字。④ **默认退出码不是安全语义**：exit 0 只说明命令跑完 ⇒ 把「退出码为 0」当「可以安装」是通道误用；安装门控必须显式消费完备性字段与分数阈值。⑤ 与 §扫描覆盖三轴（av KB r322A）分工：那条管**覆盖面怎么声明**（输入格式 × 被读字段 × 结构深度三轴逐项标注查了/没查），本条管**不完备时结论怎么降档与退出**——一个在声明面、一个在裁决面。
- 提升层：工具（扫描器输出契约）/ 工作流（安装门控裁决）。触发词：is_complete、scope_exclusions、analyzer_statuses、limitations、SAFE 升 CAUTION、exit 0 不是安全裁决、coverage 100% 不等于扫全、ledger_exceptions。

## 文本扫描对「声明与执行不一致」结构性失效：判据要从「按文本命中分级」改为「按执行可达性分级」（来源：export.arxiv.org/abs/2610.10612v2（PyCache Trap: The Inspection-Execution Gap in Agent Skill Scanners）43,017B，2026-10-12 r541C 一手 curl 200 逐串命中 `Across 100 skills and seven scanners, PyCache Trap achieves 94-100% attack success, with no semantic recognition of the cache-resident behavior` / `execution-aware validation (EAV) to connect inspected instructions, scripts, imports, and runtime artifacts in a typed execution graph` / `detects all 100 evaluated source-present cache substitutions and reaches 92.8% Recall at 10.0% FPR across five attack families and 200 benign skills` / `checking the executable artifacts a runtime can select as part of skill admission`；提名 Qoder r540-Q-C ⑤a）
- **实证**：PyCache Trap 论文把「检」与「行」的缺口量化：Python 可能执行与可见源码行为不同的随包字节码缓存；把良性源码与被替换的缓存配对并接到一个任务相关调用上，**100 个技能 × 7 个扫描器达到 94–100% 攻击成功率，且对缓存驻留行为零语义识别**——扫描器引导的改写只改调用措辞、不动缓存体，把「包准入」与「行为识别」彻底分开。论文提出的执行感知验证（EAV）把受检指令、脚本、import 与运行时工件连成**类型化执行图**：检出全部 100 个 source-present 缓存替换，在五个攻击族与 200 个良性技能上达到 **92.8% Recall @ 10.0% FPR**；结论明确「应把运行时可选的**可执行工件**纳入技能准入检查」。
- **判据**：① **扫描结论的分级依据要从「文本命中」换成「执行可达性」**：同一份源码配不同字节码缓存时文本完全干净 ⇒ 只看文档与可见源码的扫描器在这类攻击上接近零判别力；准入判据必须包含「运行时会选中哪些可执行工件」这一维。② **「检的」与「会跑的」不是同一个对象**：Python 加载器选中的是缓存不是源码 ⇒ 凡技能包内含编译产物/缓存/多格式等价物，扫描面前置先回答「运行时会选哪个」，再决定检哪个；只检源码等于检了一个不会被执行的副本。③ **执行感知对账的验收形态是图不是清单**：EAV 把指令/脚本/import/运行时工件连成类型化执行图后比对可达路径 ⇒ 多技能或含脚本技能的审查要把「声明的能力路径」与「实际可达路径」逐边对账，而不是逐文件打勾。④ 与 §扫描器看不透的格式先拒收（av KB:29/30）分工：那条管**不可检格式的事前拒收**（准入闸），本条管**可检但检不出一类**的判据转向（分级依据）——一个堵格式缺口、一个换分级维度。⑤ 与 §扫描覆盖三轴（av KB r322A）分工：那条管覆盖面声明，本条管覆盖面之内的**判别依据**。
- 提升层：工具（扫描分级判据）/ 工作流（含脚本技能准入）。触发词：PyCache Trap、inspection-execution gap、94-100% attack success、EAV execution-aware validation、typed execution graph、92.8% recall @10% FPR、执行可达性分级、运行时可执行工件。

## 秘密引用解析须三覆盖：全部字段、全部消费路径、按调用方身份的许可读——两处消费方各只解析一个字段，会让头部里的秘密引用字面外泄（来源：api.github.com/repos/windmill-labs/windmill/pulls/11679，2026-10-12 r542A 一手 curl 200 逐串命中 `An mcp resource header whose value is a $var: reference (e.g. "X-Api-Key": "$var:f/monitoring/token") was sent to the MCP server literally` / `Both consumers of the resource read its raw value and resolved only the token field, so a secret kept in a header made the server answer 401, while wmill.get_resource() in a script resolved the same resource correctly` / `Header values that are a $var: reference are now resolved before the MCP client is built, through the same permissioned path as the token (the job's identity for an AI agent step, the caller's for the API), so a header cannot be used to read a variable the identity has no access to` / `On the API path a scoped token also needs variables:read:<path> for each header variable, as the variable endpoint requires` / `The Invalid header warning in McpClient::from_resource no longer logs the header value, since it can now be a decrypted secret` / `a token scoped to resources:read alone gets 403 Required scope: variables:read:<path> and the stub receives no request; adding that scope lists the tools` / `Only a whole-value reference is resolved, matching how $var: works everywhere else in resource values`；r542A 落地）
- **实证**：MCP 资源的头部值若是 $var: 引用（如 `"X-Api-Key": "$var:f/monitoring/token"`），修复前被原样字面发给 MCP 服务端。根因：资源的两个消费方（AI agent worker 的 load_mcp_tools 与 API 端点的 connect_mcp_client）都读原始值且只解析 token 字段 ⇒ 存在头部里的秘密让服务端答 401，而脚本里 wmill.get_resource() 解析同一资源却正确。修复：建 MCP 客户端前经与 token 相同的许可路径解析头部引用——worker 路径用作业身份、API 路径用调用方身份，头部不能成为读取身份无权变量的旁路；API 路径上 scoped token 还需每个头部变量的 variables:read:<path> scope（resources:read 单独不够，测试钉住 403 且 stub 收不到任何请求）；Invalid header 警告不再记录头部值（可能是解密后的秘密）；只解析整值引用，与资源值里 $var: 的既有语义一致。
- **判据**：① **秘密引用解析的字段覆盖要全**：两处消费方各只解析 token 字段 ⇒ 头部里的 $var: 秘密字面外泄（401 只是最轻后果，重则秘密进入第三方服务端日志）；资源引用的解析必须覆盖全部字段而非常用字段。② **多消费路径解析不一致=秘密字面外泄面**：脚本路径解析正确、MCP 路径字面发送 ⇒ 审计要逐消费路径验证引用解析，不能只验一条「看起来对」的路径。③ **解析走统一许可路径且按调用方身份**：头部不能读取身份无权访问的变量；scope 检查按实际读取的每个变量逐个生效（resources:read 不够，还要 variables:read:<path>）⇒ 「能读资源」不蕴含「能读它引用的变量」。④ **解析后警告不得回显值**：头部值可能是解密后的秘密 ⇒ 日志消毒规则要覆盖「新成为敏感」的字段，而不是只审静态敏感字段清单。⑤ **整值引用才解析，部分嵌入/拼接引用的支持面要显式声明**：只认 whole-value reference 与既有语义一致 ⇒ 文档要写清哪些形式会被解析，不能默认「哪里都能嵌」。⑥ 与 §公钥信任方向按用途判（ssc r526B）分工：那条管密钥用途方向，本条管引用解析的字段/路径/许可三覆盖。
- 提升层：工具（资源引用解析审计）/ 可复用 Skill（秘密处理面）。触发词：$var: reference in header、sent literally、resolved only the token field、401、permissioned variable read、variables:read:<path> scope、warning no longer logs header value、whole-value reference。

## 名称解析的宽容度按副作用分面：只读面可模糊纠错（忽略大小写/标点/尾复数），写面错名即失败；歧义时给候选名单而非猜一个（来源：api.github.com/repos/activepieces/activepieces/pulls/16390，2026-10-12 r542A 一手 curl 200 逐串命中 `Chat often guesses an action or trigger name (everyWeek, create_record), gets "not found" from ap_get_piece_props, and spends a step retrying with the real name` / `When the guess clearly means one name, ignoring case, punctuation and a trailing "s", ap_get_piece_props now returns that action's settings and shows its real name. A guess that matches nothing, or more than one name, still fails with the list of names. The "Did you mean" hint uses the same matching` / `Only the read-only ap_get_piece_props resolves the name. Tools that write still fail on a wrong name, so they never configure an action the model didn't ask for` / `Integration test: sendEmail returns send_email, and an unclear guess still fails`；r542A 落地）
- **实证**：聊天经常猜动作/触发器名（everyWeek、create_record），从 ap_get_piece_props 拿到「not found」，再花一步重试真名。修复后：猜测在忽略大小写、标点、尾复数后明确只对应一个名字时，ap_get_piece_props 返回该动作的设置并显示其真实名称；匹配不到或多个匹配仍失败并给出名字列表；「Did you mean」提示用同一套匹配。关键边界：只有只读的 ap_get_piece_props 解析名称，写工具仍然对错名失败——「so they never configure an action the model didn't ask for」。集成测试：sendEmail 返回 send_email，不清不楚的猜测仍然失败。
- **判据**：① **名称解析的宽容度按副作用分面**：只读面（查属性）可模糊纠错，写面错名即失败 ⇒ 宽容解析只发给「猜错也无后果」的操作；写操作禁模糊匹配，否则可能配置到模型没要求的动作上（猜错=误配置，不是浪费一步重试）。② **唯一匹配才解析，歧义给集合不给猜测**：无匹配或多匹配都失败并给出名字列表 ⇒ 「Did you mean」提示与解析用同一匹配算法，两处不会漂移；猜多个里的一个=静默选错对象。③ **纠错发生时要回显真名**：返回设置并显示真实名称 ⇒ 宽容解析不能静默改写作目标，后续步骤看到的必须是规范化后的名。④ 与 §allow/deny 按名字过滤不检查副作用（dl KB r513A）分工：那条管工具可用性按名过滤，本条管名称到实体的解析宽容度及其读写分面。
- 提升层：工具（工具面解析策略）/ 可复用 Skill（安全边界）。触发词：fuzzy name resolution read-only only、ignoring case punctuation trailing s、matches nothing or more than one fails with list、Did you mean same matching、write tools still fail、never configure an action the model didn't ask for。

## 待激活（setup replacement）凭证是隔离态：独立 profile ID+内部 descriptor、不进轮换/不可 pin/不可复制、仅属主 setup 操作可测、一次干净回合后显式激活、失败先回非激活态、验证结果不缓存、旧运行时不强制新态（来源：docs.openclaw.ai/auth-credential-semantics.md 29,070B，2026-10-12 r542B 一手 curl 200 逐串命中 `Setup replacement credentials are saved under separate profile IDs with an internal setup descriptor in the existing credential payload. They cannot enter normal rotation, resolve through an explicit profile pin, or be copied to another agent. Only the owning setup operation can test the selected credential.` / `After one successful tool-free turn, setup asks whether to activate it. Declining or failing the test keeps the saved credential inactive and preserves the current connection.` / `If applying a replacement fails, recovery restores its inactive state before rebuilding the previous connection.` / `The descriptor retains the selected model and connection settings for retry after restart, without caching a verification result.` / `This adds no database schema or migration; older runtimes do not enforce the inactive state. Before downgrading, remove saved inactive replacements or restore the state from before setup.`；r542B 落地）
- **实证**：OpenClaw 的 setup replacement 凭据保存在独立 profile ID 下、凭据载荷里带内部 `setup` descriptor：不能进正常轮换、不能经显式 profile pin 解析、不能复制到别的 agent，只有属主的 setup 操作能测试选中的凭据。一次成功的 tool-free turn 之后，setup 才询问是否激活；拒绝或测试失败则凭据保持非激活且保留当前连接。应用替换失败时，恢复先还原其非激活态再重建 Previous connection。Gateway 激活等待配置应用；需要重启时替换保持非激活直到重试。descriptor 保留选定的模型与连接设置供重启后重试，**但不缓存验证结果**。无 schema 变更；旧运行时不强制非激活态 ⇒ 降级前须删掉保存的非激活替换或还原 setup 前状态。非交互 setup 保存替换并打印激活命令。
- **判据**：① **过渡态凭据与稳态凭据必须分面**：独立 ID + descriptor、不进轮换、不可 pin、不可复制、仅属主操作可测 ⇒ 「已保存但未激活」不是「已生效」，任何把 saved 当 active 的路径都是提权面。② **激活是显式动作且以一次干净测试为前提**：一次成功 tool-free turn 后才询问 ⇒ 未验证的替换不得自动接管连接；拒绝/失败=保持现状（preserves the current connection）。③ **失败恢复的顺序是先回隔离态再重建旧连接**：先恢复 inactive 再 rebuild ⇒ 顺序反了会把半应用的替换留在生产路径上。④ **验证结果不缓存，重试前重新验证**：descriptor 保留模型与连接设置但不缓存验证结果 ⇒ 重启/重试路径必须重新跑验证，缓存「验过」会把一次性结论固化成永久信任。⑤ **新状态旧运行时不强制 ⇒ 降级路径要显式清理**：older runtimes do not enforce the inactive state ⇒ 依赖新不变量（非激活强制）的安全设计必须写降级清理步骤，否则回退即失效。⑥ 与 §OAuth 刷新期 inert marker（fence 族）分工：那条管**刷新中的同代凭据**怎么冻结，本条管**替换类凭据从保存到激活的隔离生命周期**。
- 提升层：可复用 Skill（凭据生命周期治理）/ 工作流（setup/激活门）。触发词：setup replacement、separate profile IDs、setup descriptor、不进轮换、不可 pin 不可复制、仅属主可测、tool-free turn 后显式激活、失败保持非激活、先恢复隔离态再重建、不缓存验证结果、旧运行时不强制、降级前清理。

## 个人模型账户的隔离与故障转移边界：个人凭证从不进共享/agent-local 存储、运行时最多加载会话选定的一个、未链接账户只被既有 pin 使用、故障转移不拿他人个人账户兜底（来源：docs.openclaw.ai/auth-credential-semantics.md 29,070B，2026-10-12 r542B 一手 curl 200 逐串命中 `Their credentials and usage state never enter shared or agent-local auth stores, external CLI mirrors, or global runtime snapshots. A runtime loads at most the one personal credential selected by its session.` / `Unlinked personal accounts remain usable by existing session pins, not by automatic selection for new sessions.` / `Personal pins keep the existing same-provider failover policy: ordered shared accounts can be tried after a pinned account fails. They do not make another person's personal account a fallback.` / `Reconnecting can replace only the connecting person's own credential; shared credentials referenced by an administrator-created link are not personal property.`；r542B 落地）
- **实证**：OpenClaw 个人模型账户（Settings → Profile → Connected accounts）在共享状态数据库里有身份作用域的属主；其凭据与使用状态**从不进入**共享或 agent-local  auth store、外部 CLI 镜像、全局运行时快照。运行时最多加载会话选定的那一个个人凭证。未链接的个人账户仍可被既有会话 pin 使用，但不参与新会话的自动选择。个人 pin 保留同 provider 故障转移策略：pin 的账户失败后可以试有序的共享账户——但**不会把别人的个人账户当备胎**。重连只能替换重连者自己的凭据；管理员创建的链接引用的共享凭据不是个人财产。
- **判据**：① **个人资产的存储隔离是默认不是选项**：个人凭证与使用状态不进共享存储/镜像/全局快照 ⇒ 多租户系统的默认路径必须让个人资产物理上不进入共享面，「约定不用」不等于隔离。② **会话级单选**：运行时最多加载会话选定的一个个人凭证 ⇒ 自动选择集合必须显式排除个人账户（未链接的只服务既有 pin），否则个人资产会被新会话静默选上。③ **故障转移的备胎集合要按资产归属划界**：同 provider 共享账户可兜底，他人个人账户不可 ⇒ 「 failover 到任何同 provider 账户」是把隔离边界当便利用；备胎策略须显式声明可选集合。④ **重连的替换面限本人**：只能替换重连者自己的凭据；管理员链接的共享凭据不属个人 ⇒ 身份操作的作用域按「谁发起」钉，不按「谁被链接」扩大。⑤ 与 §待激活凭据隔离态（ssc 1.58.0）分工：那条管**单个凭据从保存到激活的生命周期**，本条管**个人资产与共享资产的存储/选择/故障转移三边界**。
- 提升层：可复用 Skill（多用户资产隔离）/ 工作流（账户与故障转移策略）。触发词：personal model accounts、never enter shared or agent-local auth stores、at most the one personal credential、existing session pins not automatic selection、do not make another person's personal account a fallback、replace only the connecting person's own credential。

## OAuth 验证钩子的调用时机要逐个枚举（返回前/持久化前/采纳刷新前/回退前），抛错拒绝的凭据不返回不刷新且原失败仍是操作员错误，拒绝活跃刷新可使整代及 peer 永久 fence（来源：docs.openclaw.ai/auth-credential-semantics.md 29,070B，2026-10-12 r542B 一手 curl 200 逐串命中 `resolveApiKeyForProfile, exported from openclaw/plugin-sdk/agent-runtime, accepts an optional validateOAuthCredential callback. The resolver calls it before returning an OAuth credential and before persisting or adopting a refreshed credential. The callback also applies when a legacy provider:default profile falls back to a replacement OAuth profile.` / `Throwing from the callback rejects that credential. A rejected fallback is not returned or refreshed, and the original selected-profile refresh failure remains the operator-facing error.` / `Rejecting an active refresh or settlement generation blocks credential access and can leave that generation and its peers terminally fenced, so the operator must authenticate again.` / `Callers that omit the callback retain the existing resolution and fallback behavior.`；r542B 落地）
- **实证**：OpenClaw plugin-sdk 的 `resolveApiKeyForProfile` 接受可选 `validateOAuthCredential` 回调。调用时机逐个写明：返回 OAuth 凭据前、持久化或采纳刷新凭据前，以及旧 `provider:default` profile 回退到替换 OAuth profile 时也调。回调抛错=拒绝该凭据：被拒的回退既不返回也不刷新，**原 selected-profile 的刷新失败仍是面向操作员的错误**（错误归因不因回退尝试而改变）。拒绝活跃刷新或 settlement 代会阻断凭据访问，并可使该代及其 peer **永久 fence**，操作员必须重新认证。不传回调的调用方保持既有解析与回退行为。
- **判据**：① **验证钩子的时机面要逐个枚举**：返回前/持久化前/采纳前/回退前四处都调 ⇒ 只挂「返回前」的校验拦不住「已落盘的刷新凭据」与「回退路径上的替代凭据」；枚举依据是「凭据进入生产的每条入口」，不是「最显眼的那一个」。② **拒绝语义的影响面要写全**：拒绝该凭据+不返回+不刷新+原失败仍是操作员错误 ⇒ 校验失败不得静默改走另一条路，错误归因保持原样，否则排障看到的是回退失败而不是真正的根因。③ **拒绝活跃操作的代价可能是永久 fence**：拒活刷新/settlement 代=该代及 peer 永久 fence、须重新认证 ⇒ 高代价校验（可致整代封锁）前要有确认或降级路径，不能把「校验不信任」做成「生产停摆」。④ **缺省行为要显式声明**：不传回调=既有行为 ⇒ 安全默认不能依赖「所有调用方都会传钩子」，钩子是加固项不是前提。⑤ 与 §CAS 对账陈旧 base 必须 fail-stop（dl 1.186.0）分工：那条管**并发写入的陈旧对账**，本条管**凭据验证钩子的时机枚举与拒绝代价**。
- 提升层：可复用 Skill（凭据验证门）/ 工作流（刷新与回退路径审计）。触发词：validateOAuthCredential、before returning and before persisting or adopting、rejected fallback is not returned or refreshed、original refresh failure remains the operator-facing error、terminally fenced、callers that omit the callback retain existing behavior。

## 计划与执行分离时，权限与取消必须在执行前最后一刻重验：规划期验过不算数，计划做出后到落盘前世界可能已经变了（来源：docs.openclaw.ai/agent-runtime-architecture.md 10,069B，2026-10-12 r542C 一手 curl 200 逐串命中 `File-tool workers perform pure edit matching, Unicode normalization, and diff computation. One prepared patch supplies both display and unified-patch receipts, including previews.` / `The file-tool caller keeps the mutation queue, filesystem access, persisted-byte verification, and authority checks; it revalidates authority and cancellation after planning before changing files.` / `Write receipts retain their existing size and edit-distance limits.`；r542C 落地）
- **实证**：OpenClaw 的文件工具把「计划」与「执行」拆开： planning worker 只做纯编辑匹配、Unicode 归一与 diff 计算，一份准备好的补丁同时供展示与 unified-patch 回执（含预览）；而变更队列、文件系统访问、落盘字节验证与权限检查留在调用方。关键一句：调用方「**revalidates authority and cancellation after planning before changing files**」——规划完成之后、真正改文件之前，重新验证权限与取消状态。
- **判据**：① **计划期验证≠执行时有效**：计划做出到执行之间存在时间窗，窗内权限可被撤、文件可被改、取消可被发出 ⇒ 任何「先规划后执行」的两段式结构，第二段开头必须重验第一段验过的东西（TOCTOU 面）。② **重验的集合=执行面依赖的全部事实**：本例是 authority + cancellation 两样 ⇒ 枚举「执行会依赖哪些外部状态」，逐个在执行前复查，而不是只重验最显眼那个。③ **预览/回执不承载权限语义**：同一份 prepared patch 供展示与回执 ⇒ 给人看的预览通过不代表执行被授权，验收要区分「计划正确」与「允许执行」。④ 与 §allow/deny 按名字过滤不检查副作用（dl KB r513A）分工：那条管**过滤维度**（名字 vs 副作用），本条管**重验时机**（计划后执行前）。
- 提升层：工具（文件改写执行面）/ 工作流（计划-执行分离的验收）。触发词：revalidates authority and cancellation after planning before changing files、计划期验证不等于执行时有效、TOCTOU、执行前重验、预览不承载权限。

## 隐式选择的触发条件必须精确匹配：只有「精确官方路由 + 无作者覆盖」才隐式选路由，provider/model 前缀永不单独触发选择，明文 HTTP 端点硬拒（来源：docs.openclaw.ai/agent-runtime-architecture.md 10,069B，2026-10-12 r542C 一手 curl 200 逐串命中 `auto selects a registered plugin harness that supports the effective provider route, otherwise the built-in OpenClaw runtime. A provider or model prefix alone never selects a harness.` / `OpenAI may select codex implicitly. This happens only for an exact official HTTPS Platform Responses or ChatGPT Responses route with no authored request override. Completions adapters, custom endpoints, and routes with authored request behavior stay on openclaw. Plaintext official HTTP endpoints are rejected.` / `The legacy alias pi normalizes to openclaw. The alias codex-app-server normalizes to codex.`；r542C 落地）
- **实证**：OpenClaw 运行时选择：`auto` 选支持有效 provider 路由的已注册插件 harness，否则用内置 openclaw 运行时；**provider 或 model 前缀永不单独选中 harness**。OpenAI 可能隐式选 `codex`，但只在「精确的官方 HTTPS Platform Responses 或 ChatGPT Responses 路由 + 无作者请求覆盖」时发生；Completions 适配器、自定义端点、带作者请求行为的路由都留在 `openclaw`；**明文官方 HTTP 端点被拒**。旧别名 `pi` 归一为 `openclaw`、`codex-app-server` 归一为 `codex`。
- **判据**：① **隐式选择的条件要逐条钉死且用精确匹配**：官方把隐式选 codex 的条件写成「exact official route + no authored request override」两个合取 ⇒ 设计任何「不显式配置时自动选 X」的机制时，触发条件必须是可枚举的精确谓词，不能是「看起来像」的前缀/近似匹配。② **前缀不触发选择**：provider/model 前缀永不单独选中 harness ⇒ 按名字前缀做的自动路由会把未验证的路由选进执行路径；选择依据必须是完整路由身份而非名称片段。③ **明文端点硬拒**：plaintext official HTTP endpoints are rejected ⇒ 隐式/自动路径上的传输安全要有硬失败，不能降级。④ **别名归一是显式契约**：legacy alias 有明确定的归一目标 ⇒ 归一表要显式维护并随版本声明，隐式「猜归一」会让旧配置静默换轨。⑤ 与 §名称解析宽容度按副作用分面（ssc 1.57.0）分工：那条管**名称到实体的解析宽容度**（只读可模糊/写面严格），本条管**隐式路由/运行时选择的匹配精度**（精确谓词、前缀不触发、明文硬拒）。
- 提升层：工具（路由与选择面）/ 工作流（隐式选择设计审计）。触发词：A provider or model prefix alone never selects a harness、exact official HTTPS route with no authored request override、Completions adapters stay on openclaw、Plaintext official HTTP endpoints are rejected、legacy alias normalizes。

## 角色映射的三模式语义：显式关闭不求值、供给时事务前解析、持续解析每次重评；角色写入与身份事务分离（来源：api.github.com/repos/n8n-io/n8n/pulls/40809，2026-10-12 merged，一手 curl + 逐串命中）
- **实证**：n8n identity 服务按 source 的 `identity.roleMapping` 三模式应用：`off` 不求值；`on-provision` 在事务前解析，校验实例角色（block access / owner / 非全局角色 / 无许可角色全部 `no-role` 拒绝）后同事务建 JIT 用户；`continuous` 每次解析都评，无结果在 `lastSeenAt` 盖章前以 `no-role` 拒绝，写入只对非 owner 的 jit 绑定且在身份事务提交后经 `applyResolvedRoles`（因 `changeUserRole` 自开事务）；`claim-match` 绑定只评不写；项目规则只解析团队项目（规则不能授权个人项目）；链接路径先查 continuous 映射再写绑定（被拒的解析不许留行）；`$claims` 传原始 token claims，同一 `RoleMappingProxyService` + provider 标签让既有 SSO 规则原样复制。
- **判据**：① 「关闭」要显式——off 模式明写 evaluates nothing，别用默认值隐含关闭语义；② 映射解析放在事务前（先解析后建用户），解析失败不污染身份事务；③ 角色写入与身份事务分离——写角色走独立事务且在身份事务提交后，失败不回滚身份；④ 只评不写的绑定类型要标出（claim-match），别把「评估过」当「生效」；⑤ 授权规则的作用域要有边界（项目规则只到团队项目），链接路径先验证再落行（被拒不留残留）。
- 提升层：工具（身份映射治理）/ 工作流（授权链路审计）。触发词：roleMapping 三模式、off 不求值、on-provision 事务前解析、continuous 每次重评、no-role 拒绝、applyResolvedRoles 独立事务、claim-match 只评不写、团队项目作用域、链接路径先验后写、原始 claims 直传。

## 技能产物跨会话传播是攻击面：指令传播/数据边界违反/证据投毒三机制，防御靠恢复工件来源上下文+执行前 advisory（来源：arxiv.org/abs/2610.13227，2026-10-12 一手实拉摘要逐串命中）
- **实证**：skill 执行中产出/修改的工件（文件、配置、缓存数据）会被后续会话的其他 skill 复用；工件跨会话持久且被其他 skill 访问，构成新攻击面。三机制：Instruction Propagation（IP，指令经工件传播）、Data Boundary Violation（DBV，数据边界被跨域读写打破）、Evidence Poisoning（EP，证据被投毒影响后续判定）。SkillRelayBench：270 对抗用例、30 个跨会话技能组合场景、10 领域；7 个模型 × Codex CLI/Gemini CLI/Claude Code 实测攻击成功率 ASR 46.7%–77.4%、攻击链成功率 ACSR 35.6%–61.1%，成功链覆盖全部五类目标安全后果。SkillRelayGuard 防御：恢复工件来源上下文（provenance）+ 执行前 advisory 评审，最终执行决策留给 agent；ASR 69.5%→10.9%、ACSR 54.8%→10.0%，合法任务完成率 79.6%→87.5%。
- **判据**：① 准入审查不能只审 skill 自身声明——它在后续会话会读到别人留下的工件，工件即跨会话输入信道；② 攻击分三机制建模：指令经工件传播（IP）/ 数据边界被跨域读写打破（DBV）/ 证据被投毒（EP）——分别对应「工件内容被当指令」「工件被越界读写」「工件被当证据」；③ 防御形态=来源上下文恢复 + 执行前 advisory（不接管决策）——把最终执行权留给 agent 的 advisory 比硬拦更保合法完成率；④ 实测攻击成功率近七成说明「技能各自干净」不构成组合安全。
- 提升层：工具（技能安全审查）/ 工作流（多技能组合治理）。触发词：跨会话组合攻击、Instruction Propagation、Data Boundary Violation、Evidence Poisoning、persistent artifact 攻击面、SkillRelayBench、SkillRelayGuard、工件来源上下文恢复、执行前 advisory、ASR/ACSR、组合安全。

## 滥用门覆盖按 denylist：只豁免平台自管 provider，未来公共 provider 默认受检；验证信号有证明范围；判定宽容度按副作用分面（来源：api.github.com/repos/activepieces/activepieces/pulls/15591，2026-10-12 merged 12:22Z，一手 gh api 逐串命中）
- **实证**：`signUp` 只在 `provider === EMAIL` 时跑 ZeroBounce 滥用门。Google 登录是 Cloud 的公共门且**不经任何邮件即铸造 verified 身份**（`verified: isFederatedProvider`，`sendVerificationOrAutoVerify` 什么都不发）——门被整体跳过。2026-09-16，曾在邮件路径被打掉的数据农场（1,458 个 `emalupe.com` 账号）经 Google 回归：一次性 `.shop` 域名靠 `google-site-verification` TXT 记录过 Google 验证、**无 MX**，36 个 Cloud Identity 账号（`user`、`user01`…`user35`），20 条流 5 秒内先后触发，HK/TW/JP IP 轮换。PostHog：36/36 有 `federated.login.started`（provider: google）早于 `signed.up` 20–55s，`email.code.*` 与 `signup.submitted` 零事件。**Google 的 `email_verified: true` 只意味着"此人控制该 Google 账户"，不说明该地址或域名能收信**——ZeroBounce 对这些地址的 `invalid`/`no_dns_entries` 判定正确却从未被咨询。修复三件：① 门按 provider **denylist** 化——`requiresSignUpAbuseCheck` 只跳过 `PLATFORM_CONTROLLED_PROVIDERS`（JWT 托管认证嵌入、SAML），EMAIL 与 GOOGLE 都查，**未来公共 provider 默认受检而非静默豁免**；denylist 项配测试钉住（不花 credit）。② **domain 级 invalid 判定拒绝**（`no_dns_entries`/`does_not_accept_mail`/`unroutable_ip_address`）——不能收信的域名拒掉的是本也完不成注册者，且不泄漏任何单邮箱信息；**mailbox 级 invalid 保持允许**（`mailbox_not_found`/`possible_typo`/`mailbox_quota_exceeded`）——拒绝它等于把公共端点变成 mailbox 存在性 oracle 并惩罚 typo（决策 000032）；`failed_syntax_check` 在 `EmailType` 后不可达，钉为允许而非留死代码。③ **被拒的 Google 注册伪装**：抛无参 `INVALID_CREDENTIALS`——与 Google token 交换失败的既有响应完全同形；诚实的 `DOMAIN_NOT_ALLOWED` 先试后回滚——攻击者读响应体，"domain not allowed" 恰好告诉他该补哪条 DNS 记录。缓存按信号稳定性分面：dead-domain 判定**不按域名缓存**（DNS 瞬变、列表无 TTL），disposable 缓存不变且现覆盖 Google 路径（同一一次性域第二个账号不花 credit）。诚实声明局限：修掉今天这个配置（无 MX 的 Google 租户）修不掉这一类——一条免费 MX 记录（Cloudflare Email Routing）就把判定翻成 `catch-all` 或 `mailbox_not_found`（均允许），最便宜一级转化成本近零、六行代码、每层买周级时间；持久解是信任分层计算（年轻/无 MX/免费邮域可自由构建测试，生产运行与 AI 额度前需 $0 卡认证；`domain_age_days`/`mx_found`/`free_email` 已在 ZeroBounce 响应里，Autumn 已暴露 `paymentMethod`）——单独 PR。
- **判据**：① **门禁覆盖按 denylist 设计**：只列平台自管 provider（JWT/SAML），其余默认受检——未来新增公共入口自动纳入，不会"静默豁免"；denylist 每项配测试钉住行为。② **验证信号有证明范围**：federated 的 `email_verified=true` 只证明"控制该账户"，不证明"域名可收信"——把登录验证当邮件能力证据是范畴错误；门禁判据要按信号的证明范围取，不按信号强度取。③ **判定宽容度按副作用分面**（承 ssc 1.57.0 同原则新实例）：domain 级拒绝（不误伤本可完成的注册、不泄漏单邮箱信息），mailbox 级允许（免 oracle + 不惩罚 typo）。④ **拒绝响应防泄漏**：诚实错误消息会告诉攻击者该补哪条 DNS 记录 ⇒ 伪装成与既有失败（token 交换失败）完全相同的通用响应；对合法用户的信息量与对攻击者的信息量是两条设计线。⑤ **缓存按信号稳定性分面**：瞬变信号（DNS）不缓存，稳定信号（disposable 名单）缓存并跨路径复用。⑥ **诚实声明防线层级**：修掉当前配置≠修掉类——最便宜一级转化成本近零，每层只买周级时间；持久解单独排期，不在本条里假装完备。
- 提升层：工具（注册/滥用治理）/ 工作流（门禁覆盖面审计）。触发词：滥用门 denylist、未来公共 provider 默认受检、PLATFORM_CONTROLLED_PROVIDERS、email_verified 证明范围、domain 级拒绝 mailbox 级允许、mailbox 存在性 oracle、拒绝响应防泄漏、INVALID_CREDENTIALS 同形、缓存按信号稳定性、trust-tiered compute、数据农场经 federated 回归。

## 资格退场按操作分面：创建/编辑关闭、删除保留开放；门禁必须服务端路由强制，不能只锁 UI；删除级联语义显式（来源：api.github.com/repos/activepieces/activepieces/pulls/15948，2026-10-12 merged 14:32Z，一手 gh api 逐串命中）
- **实证**：自 #15958 起，计划无 `aiProvidersEnabled` 的平台（Cloud Free、未授权 EE）整个 AI Center 罩在"Unlock AI Center"蒙层后。试用结束的管理员**删不掉试用期加的 BYOK 密钥，而这些密钥继续给流、agent 和 chat 供数**。锁只是 UI 层的：`/v1/ai-providers` 写路由不查计划。修复：无计划时 `POST /v1/ai-providers` 与 `POST /v1/ai-providers/:id` 回 402；**`DELETE /v1/ai-providers/:id` 保持开放**（与平台 tier 同一规则）；托管 Activepieces 行在 update 上豁免，chat 可迁回。检查是 `aiProviderService.assertAiProvidersPlan`，tier 控制器共用同一断言。降权管理员打不开 tiers 页 ⇒ **tier 永远不能挡 key 删除**。删 key 的级联：该 key 的模型从每个 tier 移除；仍有模型的 tier 继续运行、下一模型升主模型；无剩余模型的 tier 删除，其用户与 default/fast 旗标迁到第一剩余 tier——一条 SQL 改完所有保留 tier。文案明示："You can still delete the keys below. Upgrade your plan to add new keys or change existing ones." 安全说明：给两个管理写路由加计划检查，若判据错了自托管社区管理员会失去加 key 能力——社区用 `OPEN_SOURCE_PLAN`（`aiProvidersEnabled=true`），CE 测试覆盖增改两条路。
- **判据**：① **资格退场按操作分面**：无资格/降权态关闭创建与编辑、**保留删除**——否则用户自有资产（密钥）被锁死且继续服务（keys kept serving flows/agents/chat）；"锁在蒙层后"不等于"资产安全退场"。② **门禁必须在服务端路由强制**：UI 蒙层不是门禁——写路由不查计划等于没锁；同一断言被路由与 tier 控制器共用，单点定义防漂移。③ **删除出口不得被下游资格卡住**：降权 admin 打不开 tiers 页 ⇒ tier 永远不能挡 key 删除；退场路径上每一层资格检查都要过一遍"它还删得掉吗"。④ **删除级联语义显式**：被删 key 的模型从每个 tier 移除、空 tier 删除且用户/旗标迁第一剩余 tier、一条 SQL 做完——级联后果写进文案与公告，不让下游默默换主。⑤ **自托管误伤验证**：补门禁须防"把社区版管理员关在门外"——社区计划显式置位 + CE 测试覆盖增改路径，证明判据没误伤。
- 提升层：工具（资格门禁设计）/ 工作流（退场与资产出口治理）。触发词：资格退场按操作分面、删除出口保留、门禁服务端强制、UI 锁不是门禁、assertAiProvidersPlan 共用、tier 不挡删除、删除级联显式、空 tier 删除旗标迁移、OPEN_SOURCE_PLAN 误伤验证、BYOK 密钥锁死继续供数。

## 维护/暂停态放行面不能按 HTTP 方法推断——GET 也会写；用枚举测试把"新路由未分类"变成构建失败（来源：api.github.com/repos/langflow-ai/langflow/pulls/15633，2026-10-11 merged 17:56Z，一手 gh api 逐串命中）
- **实证**：该测试列出 Langflow 自家代码服务的每个 GET/HEAD 路径——今天 172 条（含 feature flag 挂载的）。合并后，**新增 GET 路由的 PR 测试不过**，直到作者把路径加进 `READS` 或给路由 `dependencies=[Depends(changes_the_instance)]`；失败消息说明该做什么。守卫的东西：迁移暂停把每个 GET 当读放行——而**两个 GET 路由照样写数据**：OAuth 流程的两个浏览器路由，暂停期间回来的 consent 在数据库拷贝之后写 token；二者现声明 `changes_the_instance`，暂停期被拒。清单在 PR 开放期间就已干活：审计迹加了五个 GET 路由、数据主体功能七个，每个都被读到尽头——九个只读，三个往审计日志写"谁读了某人的数据"一行（现也声明 `changes_the_instance`）。**没有什么会告诉下一个这样的路由何时被加**——有了这个测试，每个新 GET 路由都必须有人明确归类。清单上方注释命名"一个读仍然会写什么、为何暂停期放它过"：登录算什么、开着的授权审计日志、被重新算出的值、活在进程或缓存里的东西、把行与 provider 对齐的 deployments 路由。测试只问 handler 定义在 `langflow`/`lfx` 的路由（API 文档与插件挂载的不在范围）；deployments 路由虽仅 flag 挂载也在清单上，测试自带那 10 条 ⇒ flag 开关同答。若代价太高，本 PR 可无其他改动关闭——pause endpoints PR 的描述本就写明"没有什么检查一个在 GET 上写的新路由"。
- **判据**：① **维护/暂停态放行面按真实副作用逐路由判定，不按 HTTP 方法推断**——GET ≠ 只读（OAuth 浏览器路由暂停期写 token；审计读路由写"谁读了"的行；重算值、进程/缓存内状态、deployments 行对齐都是"读的写"）。② **枚举测试=分类强制机制**：新增 GET 路由不过测试直到作者显式归类（进 `READS` 或声明 `changes_the_instance`）——"未分类"从无声状态变成构建失败，且失败消息给出动作。③ **放行清单须带"读仍写什么"的注释台账**：每类放行写明它写什么、为何暂停期可放——否则清单随时间腐烂成噪音。④ **覆盖边界诚实声明**：只枚举自家 handler 定义的路由，插件挂载不在范围；flag 门控路由两面同答（自带那 10 条）。⑤ 与 ssc 1.60.0（OAuth 钩子时机枚举）分工：那条管钩子调用时机，本条管维护态放行面的副作用分类。
- 提升层：工具（维护态面审）/ 工作流（路由分类治理）。触发词：维护态放行按副作用判、GET 也会写、路由分类枚举测试、未分类即构建失败、READS 清单、changes_the_instance、读仍写什么台账、OAuth 暂停期写 token、172 条路由逐条读到尽头。

## 策略引擎的形状：合成策略按评估序展开、写入时报告遮蔽、版本乐观并发、自有与合成分离、floor/priority 附件唯一、先解绑再删、delegate 仅实例域（来源：docs.n8n.io/connect/n8n-api/credential-type-policy.md 34,957B + node-type-policy.md 34,501B，2026-10-12 r546B 一手 curl 200 实拉逐串命中）
- **实证**：n8n 公共 API 的凭据类型/节点类型策略。**合成策略按评估序返回**："its default action and the rules of every attached policy document in evaluation order"；从未配置的实例报 `scopeId: null`、无规则、`defaultAction: allow`、`version: 0`。**写入带版本乐观并发**：`version` must equal the version last read，陈旧值 409；规则 id 在清单内唯一。动作三态 `allow`/`deny`/`delegate`——**`delegate` 在项目作用域不接受**，且文档被挂到项目作用域时其中 delegate 规则被拒（委派是实例域专有动作）。**写入时报告遮蔽**：`warnings` 列出 `[{ruleId, shadowedByRuleId}]`——被更早规则遮蔽的规则在写时 surfaced，不静默排序。**自有与合成分离**：项目 GET 返回"the project's own composed policy, **not the result of combining it with the instance policy**"。**附件模型**：策略文档可复用并挂多作用域；替换作用域附件时每个 `policyId` 与每个 `(isFloor, priority)` 对必须唯一，last write wins 且作用域版本 bump；替换文档规则会 bump 它所挂的每个作用域的版本。**先解绑再删**：删除仍被挂载的文档 409，须先 detach。**共享文档冲突**：项目文档与另一作用域共享时替换该项目策略 409。选择器按 `name` 或 `package`。
- **判据**：① **策略的"生效结果"与"自有配置"是两个读**：项目读自己、实例读合成——混为一个读会让"我没配"与"我配了被上层覆盖"不可分辨。② **规则顺序即语义，遮蔽必须在写入时可见**：后写同名/同选择器规则 silently 吃掉先前的，是策略腐化的主通道；`warnings[{ruleId, shadowedByRuleId}]` 把隐式顺序变成显式告警。③ **策略写入要乐观并发**：version 必须等于上次读到的值，陈旧 409——策略是低频高危写，丢更新比拒绝写入贵。④ **共享文档=耦合版本面**：一个文档挂 N 个作用域，改它 bump 全部 N 个——传播面=被挂面（与 rm 1.121.0 共享文件 bump 同构）。⑤ **删除前置解绑**：挂载中删除 409——防止出现"文档没了但附件还指向它"的悬空引用。⑥ **动作分级按作用域收窄**：`delegate` 仅实例域——越权委派在窄作用域没有意义，按作用域裁动作集比全局统一更安全。⑦ **未配置=显式默认值+version 0**：defaultAction allow 与 version 0 一起报，"没配过"是一等状态而非缺失。
- 提升层：工具（策略引擎/门禁设计）/ 工作流（授权链路审计）。触发词：合成策略评估序、shadowedByRuleId 遮蔽告警、版本乐观并发 stale 409、own vs composed 分离、(isFloor, priority) 唯一、先解绑再删、delegate 仅实例域、defaultAction allow version 0、共享文档 bump 全部挂载作用域。

## 强制面的形状：脱敏 floor 是跨实例下限而非每域可选值；只读计数为收紧决策而存在；整对象替换忽略只读字段；强制按认证通道分界且放松不追溯（来源：docs.n8n.io/connect/n8n-api/security-policy.md 8,860B + deploy/host-n8n/configure-n8n/security/manage-security-policies.md 8,773B，2026-10-12 r546B 一手 curl 200 实拉逐串命中）
- **实证**：安全策略含个人空间发布/共享开关、**执行数据脱敏强制 floor**（`redactionEnforcement.floor` 枚举 `off`/`production`/`all`，原文"Minimum execution-data redaction level enforced across the instance"）与 UI 只读计数（`publishedPersonalWorkflowsCount` 等，"shown for awareness before tightening the policy"）。写入语义：**整对象替换**——"Every writable field must be sent. Read-only usage counts from GET are ignored if included, so a GET response can be sent back as a PUT body"，且"takes effect exactly as it would from the UI, using the same validation"（API 与 UI 同一校验）。2FA 强制：**只对邮箱密码登录生效**——"Users signing in through SSO (SAML or OIDC) aren't affected by this setting"（SSO 用户由 IdP 管）；**放松不追溯**：关掉开关后"Users who already set up 2FA keep it enabled but new users are no longer required to configure it"。个人空间策略控制成员能否从个人空间发布/共享工作流与凭据。
- **判据**：① **floor 与每域可选值是两种设置**：floor 是跨实例下限（枚举 off/production/all），域级配置只能在其上收紧不能穿透——把 floor 当普通开关会让人以为"某项目配 off 就能全局关脱敏"。② **只读计数为决策而存在**：收紧前先展示"将影响多少已发布/已共享"——收紧类开关必须配影响面读数，否则管理员在信息不全时做不可逆决定。③ **整对象替换的读写对称**：GET 响应可直接回填为 PUT body（只读字段被忽略）——替换语义 + 只读豁免让 round-trip 无损；缺字段即清空是该形态的代价，须明文"每个可写字段都必须送"。④ **强制面按认证通道分界**：同一"强认证"要求对密码登录强制、对 SSO 用户不适用——因为 SSO 侧的强制点在上游 IdP，本地再套一层是重复且可被绕过；设计强制项先问"这个通道的权威强制点在哪"。⑤ **放松不追溯**：关闭强制只影响新用户，已 adopt 的用户保留——回滚类操作默认不剥夺已获得的安全态，避免"关一次开关全体裸奔"。
- 提升层：工具（强制项配置审）/ 工作流（策略收紧与回滚）。触发词：redactionEnforcement floor、跨实例下限、只读计数服务收紧决策、整对象替换、GET 回填 PUT、API 与 UI 同一校验、2FA 只对密码登录、SSO 由 IdP 管、放松不追溯、个人空间发布共享开关。

## harness 塑形信念：终端成功看不见跨 harness 信念分叉；用 belief-rollout 诊断（预期世界状态+未来决策）测，立即分歧与长程分歧分离（来源：arxiv.org/abs/2607.04528v2，2026-10-12 r546B 一手实拉摘要逐串命中）
- **实证**：论文证明执行 harness 会塑形 agent 对环境的演化信念——**任务、环境、基础 LLM 全部固定，仅换 harness**。方法：belief-rollout 诊断，"traces how an agent's anticipated world state and future decisions evolve under alternative harnesses"；并"separate immediate divergence introduced by the interface from divergence that develops over longer horizons"。在 HIBench-Code、SWE-bench Verified、Terminal-Bench 上实测：跨 harness 信念分叉显著，"often invisible from terminal success alone and can propagate into different downstream actions"。提出 Belief-Invariant World-Modeling（BIWM）："exposes evidence hidden or compressed by harness execution and aligns the resulting belief trajectories across different harnesses"。
- **判据**：① **终端成功不是 harness 等价性的证据**：同模型同任务，harness 不同 ⇒ 信念轨迹分叉且下游动作不同——"都跑通了"证明不了"理解一样"，换 harness 复跑实验前先想这条。② **诊断要 rollout 不要终态**：测"预期的世界状态 + 未来决策"的演化，而不是只看最后输出——分叉常在中途形成、终态巧合地收敛。③ **立即分歧与长程分歧分离定位**：接口层引入的即时差异 vs 长程演化差异，修法与归因都不同。④ **harness 会隐藏/压缩证据**：跨 harness 比对结论前，先确认两边证据面对齐（BIWM 的核心动机）——否则比的是"harness 让你看到了什么"不是"世界是什么"。⑤ 与 §评测冻结 harness（av KB:1073/1074：同题冻结 harness/模型/温度）分工：那条管"同题比对时冻结变量"，本条管"harness 本身既是测量面也是干扰源，且其干扰可以不可见"。
- 提升层：工具（评测方法论）/ 工作流（跨 harness 实验设计）。触发词：harness 塑形信念、belief-rollout 诊断、预期世界状态演化、立即分歧 vs 长程分歧、终端成功看不见分叉、BIWM、证据被 harness 压缩、HIBench-Code、SWE-bench Verified、Terminal-Bench。

## 稳定证明哈希必须排除时间戳：同一状态重复检查必须得到同一 attestationHash，否则时间差把"没漂移"判成漂移；证据面随功能启用而增长，启用后须复审并刷新接受值（来源：docs.openclaw.ai/cli/policy/attestation.md 5,742B，2026-10-12 r546B 一手 curl 200 实拉逐串命中）
- **实证**：openclaw policy attestation。审计四元组：`policy.hash`（已创作的规则制品）、`evidence`（检查所用实测状态）+ `workspace.hash`（该证据载荷）、`findingsHash`（确切发现集）、`attestationHash`（稳定声明）。关键设计：`attestationHash` identifies the stable claim (policy hash, evidence hash, findings hash, and clean/dirty state) and **deliberately excludes `checkedAt`**, so the same policy state always produces the same attestation hash；`checkedAt` stays in JSON output for audit logs but is not part of the stable hash。生命周期：干净检查后同时接受两个 hash 作 `expectedHash` / `expectedAttestationHash`；**策略规则变→两个都更新；仅工作区设置变→通常只更新 expectedAttestationHash**；启用/升级 `agents.workspace` 或工具姿态规则会把 `agentWorkspace`/`toolPosture` 新证据加进 workspace hash 与 attestation hash ⇒ 须复审新证据并刷新已接受 hash。`policy watch` 重跑检查、当前证据不再匹配 `expectedAttestationHash` 即报漂移；`--once` 供 CI；默认每 2 秒轮询；间隔大于 2,147,000,000 ms 被截断以防计时器溢出。
- **判据**：① **稳定身份哈希排除时间戳**：drift 检测判的是"状态变没变"，时间进哈希会让同一状态每次检查都换 hash——"没漂移"被时间差异判成漂移，检测器失去意义；时间戳只进审计日志。② **接受值分两种保鲜期**（承 rm r516A 两把 hash 锁）：制品 hash 只在文件改时失效，证明 hash 随环境/证据集变——本条补"什么进稳定哈希"的构成判据：证据哈希+发现哈希+干净/脏状态进，时间不进。③ **证据面随功能启用而增长是特性**：开新规则域=新证据进哈希，旧接受值失效不是误报——启用后必须复审新证据再刷新接受值，否则要么漏审要么永假漂移。④ **轮询间隔设 int32 上限**：可配置间隔必须截顶防计时器溢出（2,147,000,000 ms）——"用户传多大都收"是把溢出当配置。
- 提升层：工具（证明/漂移检测设计）/ 工作流（合规接受值管理）。触发词：attestationHash 排除 checkedAt、同状态同哈希、审计四元组、证据哈希+发现哈希+干净脏状态、启用新规则域须复审刷新、policy watch 漂移、--once CI、间隔截顶防计时器溢出、2,147,000,000 ms。

## 组合风险经工具效果-前置依赖图发现：让 LLM「想哪里有害」偏训练分布；执行反馈驱动扩样（来源：arxiv.org/abs/2610.13886v1 X-AgentRed，2026-10-12 r546B 一手实拉摘要逐串命中）
- **实证**：个人 agent 跨服务用工具，**效果会跨服务累积与交互**，良性请求也可能产出 unintended/harmful 结局。现有红队方法要么直接让 LLM 从任务/环境描述里想潜在有害路径，要么把人/LLM 指定的有害目标拆成看似良性的动作组合——**生成偏训练学到的模式**，"potentially favoring familiar tool combinations and leaving novel cross-service interactions underexplored"。X-AgentRed：分析每个工具的效果、潜在危害与执行前置，**构造有向依赖图**——"captures how one tool's effects can satisfy another's execution preconditions"；从图中采样 recipe 并实例化为 agent 能产出有害结局的真实场景；**执行反馈自改进**——"diversifying paths that pr[ove harmful]"（跑过的降权、未探的升权）。
- **判据**：① **组合风险不能靠"让模型想哪里有害"**：自由生成偏训练分布——熟悉工具组合被高估、新颖跨服务交互被低估，红队覆盖面对齐的是模型先验不是系统真实面。② **可达性=效果满足前置**：把工具间"效果→前置"依赖显式建图，组合枚举从"想"变成图采样——只有效果能填上前置的边才是真可达路径。③ **红队也要防局部最优**：执行反馈驱动扩样（有害证明过的降权、新路径升权），否则红队在同一族组合里反复挖。④ 与 §跨会话组合攻击（ssc 1.64.0 IP/DBV/EP）分工：那条管"工件作为跨会话信道的组合风险"，本条管"跨服务工具组合的可达性枚举方法"。
- 提升层：工具（红队/组合风险发现）/ 工作流（多工具系统安全评审）。触发词：X-AgentRed、工具效果-前置依赖图、效果满足执行前置、组合风险枚举、红队偏训练分布、执行反馈扩样、跨服务交互漏探、recipe 实例化。

## 声明为上下文的输入必须由服务端按已认证会话填充并丢弃请求载荷；且声明要读自运行时部署物，不要烙进部署时快照（来源：api.github.com/repos/windmill-labs/windmill/pulls/11698，2026-10-12 merged 16:47Z，一手 gh api 逐串命中）
- **实证**：app 的 runnable 可声明 ctx 上下文（`username`/`email`/`groups`/`workspace`/`author`），服务端**只在请求携带 `"$ctx:username"` 标记时才解析**——那个标记是 app 自己的前端发的约定，**没有任何东西阻止查看者直接调 `apps_u/execute_component` 并传字面量**：一个按 `username` 过滤行的 runnable，会把另一个用户的行返回给任何索要的人。修复：服务端**从发起请求的会话里填充已部署 runnable 声明的每一个上下文字段，并丢弃请求方在该名字下传的任何值**；`$ctx:` 标记路径保持不变（编辑器预览与依赖标记的既有 app 行为不变）。关键设计选择：声明**在运行时从已部署 app（`app_version.value -> 'runnables'` 最新版本）读取**，而非在部署时烙进 policy——更早的分支把声明在部署时盖进 policy，评审指出那样**已部署的 app 到下次重部署前一直不受保护**，且**仅 policy 更新（发布态变更）可能把声明丢掉**。代价诚实声明：声明搭在既有 policy 缓存项里，若新部署加了/改了上下文字段而 policy 字节未变，缓存不失效 ⇒ 调用方在该条目 5 分钟 TTL 内仍可对被替换的旧版本字段自传值；**前一部署已声明的字段始终受强制**。测试：`backend/tests/app_ctx_inputs.rs`——伪造字面量与省略参数两种情形都必须以已认证查看者的 username 抵达 job。
- **判据**：① **前端约定不是安全边界**："`$ctx:` 只有我们自己的前端会发"是约定不是门禁；凡被声明为"上下文/身份"的输入，服务端必须**从已认证会话重取并覆盖**，调用方在该名字下的载荷一律丢弃。② **"谁在请求"只能由传输层认证的会话决定**，不能由请求体里任一字段决定——允许自报身份的过滤接口等价于把行级隔离交给调用方自律。③ **保护性声明读自运行时权威物，不读部署时快照**：烙进策略 ⇒ 已部署实例到下次重部署前裸奔，且策略单独更新可能抹掉声明；读运行时无需客户端改动、无需迁移、无需重部署。④ **残留窗口要显式声明而非假装为零**（5 分钟 TTL 内旧声明字段可被自传）——安全修复的边界必须写出"哪些情形还未覆盖"，否则等于用沉默宣称全覆盖。⑤ 与 ssc 1.59.0（个人凭证与故障转移边界）分工：那条管**凭证存哪、谁能兜底**，本条管**请求期上下文字段由谁填充**——一个管静态归属，一个管动态取值来源。
- 提升层：工具（上下文注入与行级隔离）/ 安全（身份不可自报）。触发词：上下文字段服务端填充、$ctx 标记不是门禁、身份不可自报、丢弃请求载荷、声明读自运行时部署物、烙进 policy 滞后一个部署周期、policy 单独更新丢声明、5 分钟 TTL 残留窗口、apps_u/execute_component、伪造 username 越权读行。

## 收紧型作用域必须是「叠加」不是「替换」；被指名对象找不到时按继承值继续求值，不跳过（来源：docs.openclaw.ai/cli/policy/scopes.md 4,160B，2026-10-13 r547C 一手 curl 200 实拉逐串命中）
- **实证**：openclaw 用 `scopes.<scopeName>` 让特定 agent/通道受比全局基线更严的策略。三条明文设计：① **叠加语义**——"Overlays are additive: **the global rule still runs, and the scoped rule can add its own finding against the same evidence**"；② **名字只是标签，匹配靠 selector**——"The scope name is just a label; matching uses the selector inside the scope"，`agentIds` 只对 `tools`/`agents.workspace`/`sandbox`/`dataHandling.memory`/`execApprovals` 五节生效，`channelIds` 只对 `ingress.channels` 生效；③ **指名缺失的默认方向**——"If an `agentIds` entry is not present in `agents.entries.*`, OpenClaw evaluates the scoped rule against **inherited global/default posture** for that runtime agent id **instead of skipping it**"。文档中 `release-lockdown` 一例对单个 agent 同时收紧 `tools.exec.allowHosts`/`denyTools`/`sandbox.requireMode`/`dataHandling.memory.denySessionTranscriptIndexing`，而全局 `tools.exec.allowHosts: ["sandbox","node"]` 与 `sandbox.requireMode: ["all","non-main"]` 仍然跑。页面 `read_when` 还列了一条病症："A scoped container posture rule reports **unobservable evidence**"。
- **判据**：① **收紧类 overlay 取交集（叠加），不是替换**：替换语义会让"给某作用域单独收紧"变成"该作用域只剩这条收紧规则"，基线规则在此静默失效——收紧一处同时放宽其余是最常见的配置事故。② **同一证据允许多条 finding 并存**：全局一条 + 作用域一条，不允许"一个证据只留一个结论"——结论去重会吃掉其中一方的判据。③ **指名错误的默认方向是"继续求值"不是"跳过"**：用继承的全局/默认姿态继续判，而不是当这条规则不存在——**跳过会让"写错一个 agent id"等价于静默放宽该 agent**，且没有任何信号。④ **作用域 selector 的作用节要显式枚举**：`agentIds` 只在五节生效、`channelIds` 只在一节生效——selector 与节的适用范围不声明，写错位置的人会以为自己收紧了实际上没有。⑤ **"作用域规则报出不可观察证据"要当作检查项写进 read_when**：作用域求值依赖的证据若取不到，规则本身的可信度就降级——**规则的可观察性是其结论可采信的前提**。
- 提升层：安全（策略作用域与收紧语义）/ 工具（策略引擎配置面）。触发词：overlay 叠加不替换、additive overlays、同一证据多 finding、指名缺失不跳过、按继承姿态求值、agentIds 五节生效、channelIds 仅 ingress、scope 名只是标签、scoped container posture、不可观察证据、release-lockdown。

## 「弱于基线」是与「缺失/无效」并列的一等 finding 类别；自动修复能力必须逐 id 声明，且退出码是脚本契约（来源：docs.openclaw.ai/cli/policy/findings.md 18,932B，2026-10-13 r547C 一手 curl 200 实拉逐串命中）
- **实证**：openclaw policy 把 finding 拆成若干独立检查 id，其中一致性类有三个档次：`policy-conformance-invalid`（"baseline or checked policy file has **invalid comparison syntax**"）、`policy-conformance-**missing**`（"A checked policy file is **missing a rule** required by the baseline policy file"）、`policy-conformance-**weaker**`（"A checked policy file has a **weaker value** than the baseline policy file"）。另有 `policy-hash-mismatch`（不匹配已配 `expectedHash`）与 `attestation-hash-mismatch`（当前证据不再匹配已接受证明）。修复能力是**逐 id 声明且默认不改**："`doctor --fix` only edits policy-managed workspace settings when `workspaceRepairs` is **explicitly enabled**; otherwise checks report what they would repair and **leave settings unchanged**"；不可映射到配置路径的项"`reports the proposed ... change as **skipped preview guidance**. It does not apply the change, and the finding does not count as [repaired]"。退出码三段：`policy compare` 0=至少与基线一样严、1=无效/缺失/弱于基线、2=参数或运行时故障；`policy watch` 0=无 finding 且接受 hash 为最新、1=有 finding 或已接受证明过期、2=参数或运行时故障。
- **判据**：① **"弱于基线"必须单列，不能并进"缺失"**：规则存在但值更松（如 `requireAsk: ["always"]` 被写成 `["off"]`）在"缺失"检查下是绿的，只有把 weak 当作独立类别才抓得到——**合规检查的三个失败形态（语法无效 / 缺失 / 更弱）不可互相归并**。② **自动修复默认关，且修复范围逐 id 声明**：`doctor --fix` 只在显式开启 `workspaceRepairs` 时才写，否则只报"本会修什么"——**"能自动修"必须写明能修哪些 id，未列出的就是不能修**；把"跑过 --fix"等同于"已合规"是错的自证。③ **修不了的项要给 skipped preview guidance 且不算已修**：不可自动映射的项必须显式列为"跳过并给出建议"，且**不进已修计数**——否则修复报告会把未修项算成成功。④ **退出码是脚本契约，三档语义要写明**：0/1/2 分别对应"合规/不合规/跑不起来"——把"跑不起来"归进 0 会让 CI 在故障时静默放行（承 av「非零退出不等于检出」的反面：**零退出不等于检查跑过**）。⑤ 与 ssc 1.69.0（脱敏 floor 是跨实例下限、只读计数为收紧决策而存在）分工：那条管**下限值的形状**，本条管**比较结果的分档与修复/退出契约**。
- 提升层：安全（策略合规检查设计）/ 工具（CLI 退出码与自动修复契约）。触发词：policy-conformance-weaker、弱于基线是一等类别、missing vs weaker vs invalid、doctor --fix 逐 id 声明、workspaceRepairs 显式开启、skipped preview guidance、不算已修、退出码 0/1/2、policy compare、policy watch、零退出不等于检查跑过。

## 声明键缺失的缺省方向按"误置代价"定，不按一致性定；删除键不等于设为 false；声明的合法性必须在产出之前校验（来源：windmill-labs/windmill#11703 一手 gh api 2026-10-13 r548A 实拉正文逐串命中）
- **实证**：git 托管的应用可在 `raw_app.yaml` / `app.yaml` 声明 `sandbox` 与 `frontend_api` 作用域。缺省方向是刻意不对称的："**The file has no `sandbox` key**: the deployed isolation and scopes carry over, as before this change. This differs on purpose from `public` / `guests`, where a missing line closes the app. **If a missing `sandbox` meant 'off', every tracked app sandboxed from the Deploy panel would be unsandboxed by its next push.** The consequence is that deleting `sandbox: true` does not unsandbox an app; `sandbox: false` does." 冲突规则："**The file has a `sandbox` key**: the file states both settings and wins in both directions." 校验前置："**Validation before bundling**, with the server's rules: scopes outside the allowlist or repeated are refused, `frontend_api` without `sandbox: true` is refused rather than silently dropped (scopes stay inert without sandbox)". 另："`sandbox: false` is sent to the server as `false` rather than omitted, so an operator with builder rights gets the server's refusal instead of an app that is silently sandboxed anyway"；"The CLI carries its own copy of the scope allowlist... **The server remains the authority.**"
- **判据**：① **缺省语义的目标不是一致性，是误置代价的非对称性**：把隔离误关（解封）比误开（多关一阵）代价高 ⇒ 缺失沿用当前态；而 `public`/`guests` 相反（暴露比隐藏危险）⇒ 缺失即关闭。**同一份文件里两种相反的缺省方向并存是有意为之**，追求"所有键缺省一致"会系统性产生更危险的默认值。② **"删除键"与"显式 false"是两个不同动作**：删除键回到"沿用"，只有 false 才是否定 ⇒ 用删除来表达"关闭"，会让下一次 push 悄悄翻转状态且不留信号（承 av 2.211.0 的"无证据 ≠ 未变"：这里"无声明" ≠ "关闭"）。③ **声明面要有独立的"未声明"态**：以"文件是否含该键"为信号双向裁决，而不是值优先 ⇒ 二值化（默认填充 false）会吃掉这个态。④ **合法性校验要前置到产出（打包/发布）之前，且非法值必须拒绝而非静默丢弃**：无 sandbox 的作用域是惰性失效的，静默丢弃等于"配置看起来被接受、实际不生效"。⑤ **显式 false 要真的发送，不要省略**：省略会被服务端默认值接管（这里反而沙箱化），显式 false 让服务端的拒绝可见 ⇒ **想拒绝时不要靠沉默**。⑥ **客户端侧的允许清单副本是便利不是权威**：副本必然漂移，权威只能在服务端；凡客户端先校验的，服务端仍须每次写入都校验。⑦ 与 ssc 1.69.0（脱敏 floor 是跨实例下限、强制面按通道分界）分工：那条管**下限值的形状**，本条管**声明面缺省方向的危险度不对称与校验时点**。
- 提升层：安全（声明式配置的缺省与强制语义）/ 工具（CLI 与服务端校验职责划分）。触发词：缺省方向不对称、sandbox 缺失沿用、删除键不等于 false、显式 false 才关闭、未声明是独立态、打包前校验、非法 scope 拒绝不静默丢弃、惰性失效、客户端副本非权威、server remains the authority、误置代价。

## 信任对象自举的初始态必须是"未检查"，健康态由独立扫描器推进；放宽种子写入权要以独立健康校验作补偿（来源：n8n-io/n8n#40758 一手 gh api 2026-10-13 r548A 实拉正文逐串命中）
- **实证**："Adds a new seeder that is run every time n8n starts which will add an internal 'trusted source' record that will be used as part of our authentication flow. **The database row can be written by any process when during startup to ensure it's correct.** This pairs with #40048 which automatically detects trusted sources and performs a health check." 验证步骤写明状态演进：初始表为空 → 启动后应出现一行且为 "`unchecked`" → "Wait 60s and refresh the database - the row should now be 'healthy' (this is the automatic scanner running)"。
- **判据**：① **自举出的信任记录，初始态必须是"未检查"而不是"可信"**：种子只保证"存在"，不证明"健康" ⇒ **存在性 ≠ 可信性**，认证流程不得把"查到这条记录"当作信任裁决（承 ssc「声明 ≠ 门禁」）。② **信任是可观测状态机（unchecked → healthy），不是一次性声明**：状态由独立的自动扫描器持续推进，因此降级路径天然存在（扫描不通过即回落）⇒ **没有复核方的信任条目，等于永久有效的信任**。③ **放宽写入权必须以独立校验作补偿，两者要配对着声明**：为了让任意进程都能在启动时校正该行（换取收敛），写入面被有意放开——这是可接受的前提是存在 #40048 那样的独立健康检测；**只放宽写入而不加校验，等于把信任交给最先启动的进程**。④ **状态迁移的时间尺度要写进验收**（60 秒内变 healthy）：否则"部署后立刻判定 healthy"与"永远不 healthy"都无人发现。⑤ 与 ssc 1.54.0（扫描结论的完备性一等字段）分工：那条管**扫描结论怎么声明自己扫全了没**，本条管**被扫描的信任对象自身的生命周期态与写入面**。
- 提升层：安全（信任源生命周期与自举）/ 工具（启动期种子与健康状态机）。触发词：trusted source 自举、初始 unchecked、healthy 由扫描器推进、种子写入面放开、任意进程可校正、存在性不等于可信性、信任状态机、60 秒迁移验收、#40048 健康检测。

## 离线缓存的准入只是"显示与存储"，不是调用许可；撤销必须退休缓存准入而不是静默恢复；断连期的外部登出不可观测，恢复时以服务端最新裁决为准（来源：docs.openclaw.ai/web/control-ui/offline-and-reconnect.md 30,935B，2026-10-13 r548B 一手 curl 200 实拉逐串命中）
- **实证**："**The retained identity is for local display and storage, not permission to call the Gateway.** Reading, drafting, and queuing input remain available offline; **sending and synchronization wait for the Gateway to revalidate the account.** No password or new bearer credential is saved for this feature." 同页："**Cached progress does not authorize offline actions.**" 撤销面："**Authentication or pairing rejection retires cached admission instead of silently restoring it after a later network error.** Forget this browser and explicit credential replacement also retire admission." 断连期不可观测面："**A proxy sign-out performed outside OpenClaw cannot be observed while disconnected; the Gateway's next authentication result applies when contact resumes.**" 凭据类型面："**A one-time bootstrap credential is never retained for offline admission**; a successful pairing can use the reusable device grant already issued and stored by the browser client."
- **判据**：① **缓存凭据与有效授权是两个对象**：缓存解决"界面还在不在"，授权解决"这个动作准不准" —— 命中缓存只证明前者 ⇒ **把缓存命中当作授权，等于把断网期变成一个绕过校验的时间窗**。② **断连期的撤销不可观测，因此恢复时必须 fail-closed**：外部系统发生的登出，客户端在断连期间看不见，**不能假定它没发生**，只能等下一次服务端裁决 ⇒ **"我没看到撤销"不等于"撤销未发生"**。③ **认证拒绝必须"退休"本地准入，而不是静默恢复**：否则一次普通网络抖动就能把已被拒绝的准入复活 ⇒ **撤销在本地是一次性不可逆动作，恢复只能走完整流程**，这条要显式实现而不是靠缓存过期。④ **凭据的"可缓存性"按类型分面**：一次性引导凭据永不进离线缓存，只有可复用的设备授权才行 ⇒ **缓存策略要随凭据类型走，不能对所有凭据统一**。⑤ **显示层可以乐观、动作层必须保守，且要写成分层判据**：草稿/阅读/排队可用缓存，发送/同步必须重验 —— 同页"cached progress does not authorize offline actions"就是这句话的成品形态。⑥ 与 ssc 1.61.0（计划-执行分离时权限与取消在执行前最后一刻重验）分工：那条管**同一连接内计划与执行之间的 TOCTOU**，本条管**断连期间的缓存准入与撤销在恢复时如何裁决**。
- 提升层：安全（离线准入、撤销与恢复语义）/ 工具（客户端缓存与重连策略）。触发词：缓存身份不是调用许可、离线准入、重连重验、撤销退休缓存准入、静默恢复、外部登出不可观测、fail-closed 恢复、一次性凭据不缓存、device grant 可复用、显示乐观动作保守。

## 敏感载荷的脱敏要按出口枚举：响应面修了不等于修完，最隐蔽的出口是框架替你记的日志，以及错误对象自带的呈现面（来源：api.github.com/repos/langflow-ai/langflow/pulls/15628 + repos/activepieces/activepieces/pulls/16419，2026-10-13 r550C 一手 gh api 200 双源逐串命中；langflow 侧 `A request whose body fails validation gets a 422, and the values it sent ended up in the server log. #15038 took them out of the 422 response. This takes them out of the log.` / `FastAPI opens yield dependencies before it validates a route's own parameters, and then raises the validation error inside the exit stacks` / `session_scope logged whatever was thrown into it, with a traceback. The text of that error quotes every submitted value` / `Any route that holds a DbSession, directly or through its auth dependency, wrote the body of a rejected request to the log at error level. A sign-up with a mistyped field logged the password.` / `ResponseValidationError is a server bug and is still logged` / `A handler that validates a body by hand and lets pydantic's ValidationError escape is still logged` / `They read the log through a real structlog logger with its own sink ... start with a control that proves the sink sees that logger`；activepieces 侧 `The engine only redacts log lines that contain HttpClient#sendRequest, so this line reaches the run log in plain text` / `an opt-in HttpRequest.redactBodyInErrors` covers `the logged line` / `the thrown error's message` / `errorMessage()`；r550C 落地）

- **实证**：Langflow 侧：#15038 已经把校验失败值从 422 **响应**里去掉，日志里却仍在——FastAPI 先打开 yield 依赖、再验证路由参数，验证错误在退出栈**内部**抛出，于是被抛进 `injectable_session_scope`，而 `session_scope` 记录任何抛进来的东西（带 traceback），错误文本逐条引用提交的值；结果**任何持有 `DbSession` 的路由**（直接持有或经 auth 依赖持有）都会把被拒请求的 body 写到 error 级日志，注册时打错一个字段就把密码写进日志。Activepieces 侧：`FetchHttpClient.sendRequest` 对非 2xx 响应 `console.error` 一个 `HttpError`，其 message 是 `JSON.stringify({ response, request: { body } })`，而引擎只脱敏「日志行包含 `HttpClient#sendRequest`」的那些行，所以这条线以明文进了运行日志，携带密码的 body 就此泄漏。
- **判据**：① **响应面修了不等于修完**：同一个值有响应、日志、遥测、异常对象、错误 API 多个出口；#15038 修的是响应 ⇒ 出口清单必须显式枚举，修完一个出口不能写成「已脱敏」。② **最隐蔽的出口是框架替你记的日志**：泄漏不是来自任何一条自己的日志语句，而是来自「错误落进了谁的退出栈」⇒ grep 自己的 logger 找不到这类出口；要按「哪些通用容器会记录任何抛入物」来排查。③ **豁免分类按「谁负责回答这个错误」，不按「像不像客户端错误」**：`HTTPException` 由 FastAPI 回答故跳过记录，`RequestValidationError` 同理故加入该分支，而 `ResponseValidationError` 是服务端 bug 仍记录 ⇒ 判据是响应责任归属。④ **一个脱敏开关要覆盖错误对象的全部呈现面**：activepieces 的 `redactBodyInErrors` 同时覆盖日志行、抛出的 `error.message`、`errorMessage()` ⇒ 只堵日志行，会在异常被上游再打一遍或被 API 返回时泄漏。⑤ **脱敏规则的匹配键不能是来源字符串**：只脱敏「日志行包含 `HttpClient#sendRequest`」的行 ⇒ 按血缘白名单脱敏会随着构造点变化静默失守，应按载荷判定而不是按谁写的那行。⑥ **手工解析的路径要复用同一个脱敏函数**：`POST /api/v1/run/{flow}` 走 pydantic 文本的那条告警改用与 422 handler 相同的 `redact_validation_errors` ⇒ 两条脱敏实现必然分叉。⑦ **未覆盖面必须逐条列出**：手工校验后让 `ValidationError` 逃逸的路径仍被 session scope 与 catch-all 记录，MCP / A2A SDK 用它们自己的 logger 记录解析不了的消息 ⇒ 「已脱敏」是逐出口的结论，不是全局属性。⑧ **脱敏测试要先证明 sink 能看见**：先跑一个控制组（普通 error 必须出现在该 sink 里）再断言脱敏 ⇒ 否则测试可能因 sink 没接上而全绿；每条修复都要手工撤回一次确认测试变红。
- 提升层：工具（日志与错误通道的脱敏）/ 工作流（安全修复的出口枚举与未覆盖面声明）。触发词：响应脱敏日志未脱敏、yield 依赖退出栈、session_scope 记录抛入物、ResponseValidationError 仍记、redactBodyInErrors 三出口、按日志行字符串脱敏、控制组测试防假绿、未覆盖面逐条列出。
- 与 ssc KB「秘密引用解析三覆盖（全字段 / 全消费路径 / 许可读按身份）」分工：那条按**字段与消费方**维度盘覆盖，本条按**出口形态**（响应 / 框架兜底日志 / 异常对象 / 错误 API）盘覆盖。

## 身份属性的来源降级链：UserInfo 缺席时才回退 ID token claims，回退即换校验面，测试要配控制组（来源：api.github.com/repos/n8n-io/n8n/pulls/40779，2026-10-13 r550C 一手 gh api 200 逐串命中 `Use ID-token claims for the OIDC user profile when the provider does not advertise a UserInfo endpoint` / `Apply this fallback to sign-in and the SSO test callback. Keep using UserInfo when the endpoint exists.` / `Validate the email claim before using it to find or create a user. Use string name claims when creating a user.` / `Add regression tests for both callbacks and a control test for providers with UserInfo. Update existing test configurations to include the UserInfo endpoint they use.`；r550C 落地）

- **实证**：n8n 修复 IAM-1473——OIDC provider 不宣告 UserInfo endpoint 时，用 ID token 里的 claims 补全用户 profile，并把这条回退同时应用到 sign-in 与 SSO test callback；UserInfo 存在时仍然优先用它。配套：email claim 在使用前先验证，创建用户时只取字符串形态的 name claim。
- **判据**：① **身份属性要有显式的来源降级链**：UserInfo 是权威拉取端点，ID token claims 是同一票据里的自陈 ⇒ 回退不是等价通道切换，是**信任等级下降**，要在设计里写明「什么时候允许用哪一级」。② **回退是条件触发不是替换**：`Keep using UserInfo when the endpoint exists` ⇒ 备选源只在主源缺席时启用；把回退写成"两者皆可"会让权威源与自陈源混用，身份可被降级攻击。③ **换源等于换校验面**：`Validate the email claim before using it to find or create a user` ⇒ 原通道的校验不能沿用到新源，新源上必须重新验证；创建用户时限定 string 形态的 name claim 也是同源要求。④ **每个消费点都要单独接回退**：本次同时改 sign-in 与 SSO test callback ⇒ 同一身份源被多处消费时，漏掉一处就会表现为"登录能过、测试回调过不了"这类不一致。⑤ **测试要配控制组，且要检查既有配置实际跑在哪条路径上**：新增两个 callback 的回归测试 + 一个「有 UserInfo 的 provider」的控制测试，并且**把既有测试配置补上它们本该使用的 UserInfo endpoint** ⇒ 否则既有测试其实一直在跑降级路径却无人知晓，"测试通过"并不代表测的是主路径。
- 提升层：工具（身份来源与降级链设计）/ 工作流（认证通道的回归测试配置）。触发词：UserInfo endpoint missing、ID token claims fallback、validate email claim before use、string name claims、control test with UserInfo、既有测试配置补齐 endpoint。
- 与 ssc 1.69.0（强制按认证通道分界：2FA 只对密码登录、SSO 由 IdP 管）分工：那条管不同认证通道的强制差异，本条管**同一 OIDC 通道内属性来源的降级与相应校验面**。

## 数据进入特权子进程的边界要按「公开契约」白名单校验：字符串 split 再 splat 进命令行 = 把数据通道变成参数通道（来源：api.github.com/repos/PrefectHQ/prefect/pulls/21916，2026-10-13 r551A 一手 gh api 200 逐串命中 `Validate each dependency line in execute_bundle_in_subprocess() before passing to uv pip install` / `Rejects flag-shaped tokens — any line starting with - (e.g. --index-url, --extra-index-url, --find-links, --target) raises ValueError before the subprocess call is made` / `currently splits a dependency string on newlines and splats the resulting tokens directly into subprocess.check_call()` / `It does not alter the happy-path behavior for well-formed inputs and does not rely on any single downstream control`；r551A 落地）
- **实证**：`execute_bundle_in_subprocess()` 把依赖字符串按换行 split 后直接 splat 进 `subprocess.check_call()`；含标志形 token 的依赖表被原样转发给 `uv pip install`。修法四步：剥离空行、**拒绝一切以 `-` 开头的行**（`--index-url` / `--extra-index-url` / `--find-links` / `--target`）、用 `packaging.requirements.Requirement` 逐行按 PEP 508 解析、把**校验后的列表**（而非原始 split 结果）交给子进程。官方动机写明是 defense-in-depth，且「不依赖任何单一下游控制」。
- **判据**：① **「按换行切分再展开成 argv」把数据面升级成了参数面**：只要某一行长得像标志，它就是在**下指令**（改索引源、改安装目标）而不是在声明依赖 ⇒ 任何"把用户字符串变成命令行参数"的通道都必须显式拒绝标志形 token，净化（转义/加引号）不如拒绝可靠。② **校验点要在「进入特权执行」的边界上**：本例卡在 subprocess 调用之前，而不是指望 `uv` 或下游某一道控制来兜 ⇒ 纵深防御的判据是「如果下游那道控制被关掉，我还能不能拦住」。③ **白名单按格式解析优于黑名单穷举标志**：PEP 508 解析器判定"这是不是一个合法的依赖声明"，黑名单却要预判未来所有标志名 ⇒ 输入有公开格式时，优先用格式解析做准入。④ **拒绝依据要能引用公开契约**（"the documented contract of the parameter"），这样误拒可申诉、放行有出处，且不至于为了兼容而放宽从未被支持的输入。⑤ **空行先剥离**：空 token 会变成畸形 argv，属于"格式化副作用"而非"恶意输入"，两类都要处理。⑥ **兼容声明要写出"谁会开始失败"**：本例明确「含标志 token 或语法非法的 bundle 现在会显式报 ValueError —— 这些从未被文档支持过」⇒ 收紧类改动的交付物包含受影响面清单。
- 提升层：工具（子进程调用与参数边界）/ 安全（参数注入面）。触发词：flag-shaped token、splat 进 argv、PEP 508 准入、特权子进程边界校验、不依赖单一下游控制、收紧改动要列受影响面。

## 签名密钥可以「只可用不可读」：外部签名器不得留本地回退，签发审计日志永不携带被保护物（含旁路通道），签名器故障与容量不足要分码（来源：api.github.com/repos/windmill-labs/windmill/pulls/11614，2026-10-13 r551B 一手 gh api 200 逐串命中 `Lets the key that signs Windmill's OIDC tokens live in an HSM or KMS that Windmill can ask for a signature but never read` / `there is no fallback to a local key` / `An invalid configuration, or OIDC_SIGNER_URL together with OIDC_SIGNING_KEY_FILE, stops the server at startup` / `the listing (pending / active / retired) is cached, refreshed periodically and on a 409, validated as a whole, and served in the JWKS without calling the signer` / `It never carries the token, sub, email or username, including through the request span and the OTEL log bridge` / `A job token shed for capacity gets 429 with Retry-After; a signer outage gets 503` / `local verification of every signature`；r551B 落地）
- **实证**：签名密钥迁到 HSM/KMS，Windmill 只能请求签名、永不读取；服务器经 mTLS 对小适配器说话（`GET /v1/keys`、`POST /v1/sign`），claims/issuer/endpoints 不变，**无本地密钥回退**——配置无效、或与 `OIDC_SIGNING_KEY_FILE` 同时配置，服务器**启动时停机**。密钥列表（`pending`/`active`/`retired`）缓存、定期与遇 `409` 刷新、**整体校验**、JWKS 由缓存提供而不回调签名器；`kid` 用 RFC 7638 指纹。签名链路：单次超时 + 总 deadline、进程内限流（内部刷新优先于 job token）、`409` 刷新后重试一次、`429` 暂停并减半、对 502/503/504/超时抖动重试、熔断器、**每份签名本地校验**。新增 `OIDC token minted` 一行日志（含 `caller`/`aud`/`kid`/`exp`，job token 另含 `job_id`/`root_job_id`/`jti`/`signer_request_id`），**永不携带 token / sub / email / username，包括 request span 与 OTEL log bridge**。
- **判据**：① **「能用」与「能读」是可分离的**：把密钥放进 HSM/KMS 后应用只持有签名能力 ⇒ 密钥泄露面的判据是「持有这个进程能导出什么」，能导出多少决定了轮换与审计的紧迫度。② **纵深安全特性不能留静默降级通道**：无本地回退、配置冲突即启动停机 ⇒ 若同时允许本地密钥，「外部签名器已启用」这句话就不再保证任何事；安全开关的默认值必须是「配置错=不起」。③ **验证链不能依赖签名器在线**：密钥列表缓存 + 整体校验 + JWKS 由缓存供应 ⇒ 签发方短暂不可用不应让已签发令牌的验证一起失效，签发与验签的可用性要求不同，要分开设计。④ **审计日志的价值取决于它不含什么**：一行 mint 日志要覆盖 `caller`/`aud`/`kid`/`exp`/`jti`，但**绝不能**带 token/sub/email/username，且要逐条堵住旁路（request span、OTEL 桥）⇒ 声明「日志不含敏感字段」时必须枚举所有出口，主出口干净不等于旁道干净。⑤ **故障码要按「客户端该做什么」分**：签名器故障 = 503（可重试、需熔断），容量不足 = 429 + `Retry-After`（退避）⇒ 混成一个错误会让客户端对不可重试的做重试、或对该退避的放弃。⑥ **外部依赖返回成功不等于产物正确**：`local verification of every signature` ⇒ 把密码学正确性交出去时，至少要自验结果，否则外部签名器的静默错误会产出无法验证的凭据。
- 提升层：安全（密钥托管与凭据签发）/ 工具（外部依赖的故障语义）。触发词：HSM/KMS 外部签名器、只可用不可读、无本地回退、配置冲突停机、JWKS 由缓存供、mint 日志不含身份、request span 与 OTEL 旁路、429 容量 vs 503 故障、每份签名本地校验。

## r631B 下沉条目（4 条旧条目原文已零删减下沉 references/knowledge-base.md §r631B 下沉；**r633A 下沉**：安全钩子的「执行不了」不等于「无意见」（依赖缺失时 PreToolUse/PermissionRequest 直接放行）+ 超时文案须区分「没等到答复」与「被拒绝」，原文同下沉

## 审计取证面要前移到「钩子回调输入」：技能身份四元组必须由平台随回调一起给出，而不是靠审计方事后反推（来源：code.claude.com/docs/en/changelog 4,644,825B 一手 curl 200 逐串命中，2026-10-27 r631B）
- **实证**：官方 changelog 原文「Added the skill's **frontmatter, source, plugin name and file path** to what a mod's `skill.prompt` hook receives」——把技能自身的四个身份字段（frontmatter 声明 / 来源 / 插件名 / 文件路径）直接放进钩子回调的输入里。
- **判据**：① **「这条行为来自哪个技能」必须是运行时给出的事实，不是事后拼出来的结论**——四元组（声明 / 来源 / 插件名 / 路径）由平台在回调输入里一并交给观察者，审计方才有可比对的主键；靠路径反推来源、靠正文猜插件名，遇到同名/重打包/多来源安装就全面失真。与 ssc 既有「写侧 provenance」分工：那条管**条目记下来源**，本条管**运行时的每一次回调都自带身份**，否则写侧记录只能在自己写的那一刻成立。② **身份四元组要成套给，缺一项就留一个可抵赖的口子**：只有路径 → 无法区分同名不同源；只有插件名 → 无法定位到具体文件；只有 frontmatter → 无法证明这次装载用的就是这份声明。③ **成本极低而收益是取证面的**：这是"把已有信息随事件带出去"，不是新增收集；凡是"观察者事后总要再问一次这是谁"的通道，都应在事件里直接带身份，而不是要求观察者回查。④ **对技能供应链的直接用途**：注入话术溯源、误装载定位、同名冲突仲裁、卸载后残留检测，四类问题此前都要靠人工比对，有四元组后可机检。
- 提升层：工具（审计取证面）/ 安全边界（技能供应链溯源）。触发词：hook 回调输入、技能身份四元组、frontmatter/source/plugin/file path、skill.prompt hook、取证面、同名技能仲裁、溯源。

## r651 下沉条目（A：返回了 200 且返回了对象，不等于命中了目标：必须校验返回对象的身份；服务端不校验，不构成移除客户端校验的理由）（原文均在 references/knowledge-base.md；B：授权「谁更小」可能无解：最小充分授权构成反链时须报不可比，不得降级为相等）（原文均在 references/knowledge-base.md；C：自动审阅的适用边界是能否完整解析操作数绑定，解析不全即降级人工；系统不得代行管理员，也不得恢复已保存的运营者授权；临时提权的额度必须作用域受限且永不持久化；清单成员资格两个方向都不成立：在内不保证会执行，不在内不证明已禁用；配置重定向后，旧位置的信任数据不得被带入；字节长度不符即视为完整性失败，等价摘要不符，不必等摘要算完）（原文均在 references/knowledge-base.md）（原文均在 references/knowledge-base.md）

## r655 下沉条目（A：5：权限声明的『广告面』与『强制面』必须分离；6：凭据请求面反直觉：列出 scope 可能比不列更容易失败；12：文件面须固定目标 host 并自带凭据：下载字节不落盘、不跟随跳转；30：读接口须自带读资格：写权限或同域管理权限不蕴含读权限；31：阻断信号的执法归属：上游『已阻断』不自证本机『已阻断』；32：呈面即执行面：能力清单呈现时就要按策略过滤，不得把不可用能力广告给模型）（原文均在 references/knowledge-base.md）

## r655 下沉条目（B：9：语义重放：单次令牌已消费仍可被重新签发多次执行，授权须持持久单调状态；10：执行门是三态不是二态：可观测性不完整导致的 halt 不等于 deny）（原文均在 references/knowledge-base.md）

## r655 下沉条目（C：17：权限枚举只能逐字抄服务端，不得按对称模式推断；18：deny 规则的四类静默失效面：路径解析后 / 跨执行主体 / 依赖缺失 / 作用域；19：字段严格度两侧并存：装前审查要按字段落在哪一侧分别出卷；20：所有权转移使句柄绑定的信任信号失效，须显式重认；21：沙箱默认关闭且逃生舱是显式开关：禁用 exec 必须走 deny，不能靠指令面；22：确定性拒绝必须先于 AI 评审：字节码类产物在评审前即拒；23：审批面是单向的：批准只能收紧，且审批不是身份边界）（原文均在 references/knowledge-base.md）

## r668 下沉条目（扫描器判决报告须附「语言集合＋编码前置假设＋static_parse_limit 降级标志」三项；跨检验器比较须先对齐被检内容集＝排除目录＋扩展名白名单＋字节码通道；全文见 references/knowledge-base.md）

## r685 下沉条目（本轮 1 点，全 KB-only；原文均在 references/knowledge-base.md）

## r686 下沉条目（本轮 2 点，全 KB-only；B：审核粒度按 name vs 攻击面按 URL + $schema 日期锚；C：松弛指令面独立于漏洞与注入）（原文均在 references/knowledge-base.md）

## r704A 下沉条目（1 点，KB-only：MCP 配置可变形审查＝配置批准后仍可解析到不同代码；只静态读、配置内容当不可信数据、不执行 command/不启服务/不装包；精确版本 SAFE、裸名与 tag HIGH、范围 MEDIUM；"可变"≠"已攻破"）（原文在 references/knowledge-base.md）

## r705A 下沉条目（1 点，KB-only：安全叮嘱规则化＝规则文件四事件面（bash/file/prompt/stop）+ warn/block/require 分级（block 只给不可逆）+ 正则锚定具体形态 + 新规则先 warn 观察再升 block）（原文在 references/knowledge-base.md）

## r711A 下沉条目（1 点，KB-only 增量：容器 digest / Python 选择器 / 参数边界解析 / pin 已审版本 / 报告三句边界；npm 侧已由 r704A 覆盖，不重复）（原文在 references/knowledge-base.md）

## r986B · 审计画的是"自洽性与爆炸半径"，不是"恶意与否"：低置信发现不进公开汇总，判定计数缺失记 unknown（来源：docs.openclaw.ai `clawhub/security-audits` 277,404B / `9a93430495dc`，2026-11-20 r986B 本轮实拉；逐串命中 `Low-confidence findings are hidden from the public audit rollup` / `do the name, summary, metadata, requested authority, and actual content line up` / `Missing or malformed final metadata leaves judge counts unknown, never zero`）

- **★审计要回答的主问题是"五处是否一致"，风险等级是"权限面有多大"**：判据不是"这个技能是不是恶意"，而是 **名称、摘要、元数据、请求的权限、实际内容是否与用户合理预期对得上**；**风险等级描述的是爆炸半径**——它能碰账户、改数据、跑命令、读文件，就有相应的风险档，**"能力强"本身不是坏**，审计只问**这些能力是否与它宣称的用途相称**。→ 判据：**"装不装"要看权限与用途是否匹配，不看它有没有用到高危 API**——一个声明清楚的删除工具和一个偷偷读凭据的格式化工具，风险不在同一层。
- **★置信度是独立维度，低置信发现不进入公开汇总**：每条发现通常带 **severity 与 confidence 两个维度**；**低置信发现被排除在公开审计 rollup 之外**，但仍可在条目内看到；**高严重度发现对风险档与审计状态的加权更强**。→ 判据：**"公开结论"是置信过滤后的结论**——把低置信发现当既定事实，会把"可能"读成"已经"；反过来，只看 rollup 会漏掉页内低置信线索。
- **★第三方扫描器只提供证据，不下结论；判定缺失必须是 unknown**：腾讯朱雀 A.I.G 负责检查 agent 指令里的漏洞模式并把证据交给 ClawScan 做整体复核，**它不签发 ClawHub 的最终判定**，且**当前版本无法检查打包后的 Python 字节码**。判定侧：**最终元数据缺失或畸形时，judge 计数记 `unknown`，绝不填 0**；**事件丢失/超限与未确认的清理要显式列出**；**进度本身不能建立 verdict、调用次数、provider 原因或恢复结论**；证据口径是**源/版本 pin + 显式环境差异**，**不是原始输出、提示、命令或最终产物**（原生产物与运行态是临时的）。→ 判据：**"扫描器跑完了"不是"审计有结论"**——缺元数据写 0 等于伪造"干净"，进度条更不能当判决书。
- **提升层**：治理（审计结论的置信与证据口径）/ 工具（rollup 过滤、unknown 计数）/ 可复用 Skill（"自洽性 + 爆炸半径"审查表）。

## r1108B · 技能准入的三维认证：安全、完整、可执行，分别对应三种失败（来源：虾小宝 Skill 市场（ai.skillatlas.cn）2026 一手站点经 AIHub 页逐字复核——`安全性（自动拦截恶意操作，确保技能不会乱删文件或篡改系统）` / `完整性（确认技能清楚说明所需环境和依赖条件）` / `可执行性（沙箱中真实运行验证稳定执行）`，三档认证标记，2026-12-05 r1108B 落地）

- **★三项认证不是"更严一点"，而是三种互不替代的失败**：**安全性**=会不会删文件/篡改系统/外发数据（静态扫描 + 权限面）；**完整性**=环境与依赖说没说清（能不能装、缺什么、要不要网络/凭证）；**可执行性**=在沙箱里真跑一遍（不是读代码猜能跑）。→ 判据：**准入必须三列分开打标，不能合成一个"通过"**——三列全绿=可直接装；缺完整性=先补环境说明再谈安全；缺可执行性=只能当参考不能进生产；任何一列红=不装。合成单项会让"代码看起来干净但根本跑不起来"混进库。
- **★可执行性是沙箱实测，不是静态推断**：认证口径写明"在沙箱中真实运行验证稳定执行"。→ 判据：**技能验收要有一条真实的最小任务轨迹**（输入→调用→产物），只读 SKILL.md 与脚本不算；跑不起来就退回"完整性"补依赖，而不是标"可执行"。
- **★分级标记要能指导选择，不是营销徽章**：三档（三项全过 / 两项 / 基础扫描）在首页看板公开数量分布。→ 判据：**给技能打等级时必须同时写明"没过哪一项"**；只写"认证"不写缺口=把风险藏进标签。用于本仓 `skills-security-check` 的输出格式：安全 / 完整 / 可执行 三行各给结论 + 证据 + 缺口。
- **提升层**：工具（准入检查表）/ 工作流（三列打标）/ 可复用 Skill（技能验收单）。触发词：三维认证、安全性、完整性、可执行性、沙箱真跑、三档标记、没过哪一项、准入三列、最小任务轨迹。

## r1109A · 安装闸、上传口、三权分离：准入要管住"从哪进"和"进了谁能改"（来源：docs.openclaw.ai/skills 2026-12-05 实拉 + docs.bigmodel.cn/cn/managed-agents/skills 2026-12-05 实拉）

三维认证解决"装进来的东西好不好"，本条解决**装的动作本身在哪拦、拦不拦得住旁路**，以及装进来之后**谁能看/谁能改/谁拥有**。

- **★安装策略要是一个前置命令，而不是一串散落的检查项**：`security.installPolicy` 在安装继续之前运行可信本地策略命令，输入是元数据与已暂存的源路径，对市场、上传、Git 三种来源同时生效。→ 判据：审查准入流程时先画"入口图"——市场 / 上传 zip / Git / 本地目录，四条里有几条真的过同一道闸；只审市场=另外三条是旁路。
- **★上传归档默认关闭，开启即新增一条任意代码入口**：`skills.install.allowUploadedArchives` 默认 false，需要显式打开才能装上传的 zip（normal ClawHub 安装不需要）。→ 判据：这个开关要单独登记为高风险配置；打开时必须同时具备策略命令 + 凭据扫描 + 归档内容清单，否则等于允许"把任意包塞进技能目录"。
- **★技能可见性、编辑权、所有权是三件独立的事**：工作坊技能只对所属 agent 可见（`<state>/agents/<id>/agent/workshop-skills`）；跨 agent 使用必须显式发布到托管库；"share with team" 只给可见权不给编辑权；转移到团队是单独的所有权动作。→ 判据：权限矩阵至少三列（可见 / 可编辑 / 可转移），只写"共享了"无法判断别人能不能改；一个 agent 学到的技能不会自动变成团队资产，这是有意的隔离而不是缺陷。
- **★摘牌与删除的语义要能回答"在用的会话怎么办"**：被摘牌的资源从目录消失、不能用于新建引用；已固定会话保留可运行字节，直到最后一个有效引用消失才回收；不能只删技能的最后一个在架版本（返回 400），要清空就删整个技能。→ 判据：删除前先查"在架版本数 + 活跃会话引用数"；只删版本以为等于下线，会在有活跃引用时被拒或留下半删状态。
- **提升层**：工具（安装策略闸、权限矩阵）/ 工作流（入口图审查、摘牌检查）/ 可复用 Skill（准入与下线检查单）。触发词：installPolicy、安装前策略、四种安装入口、上传归档默认关、allowUploadedArchives、工作坊隔离、可见/可编辑/可转移、share with team、托管库发布、摘牌、最后在架版本、活跃引用回收。

## r1109C · 认证徽章先问"认证的是谁"：发布者背书不等于制品安全（来源：skillhub.tencent.com 2026-12-05 实拉 + skillsmp.com 2026-12-05 实拉）

市场页把"企业认证""已收录""已审核"放在同一个视觉层，读者很容易把三种不同的东西读成一句"这个技能是安全的"。

- **★企业认证蓝 V 认证的是发布者身份，不是技能**：Tencent SkillHub 的蓝 V 文案是"完成企业认证，Skill 带蓝 V 上线，好工具自带信任感"——认证对象是企业主体，认证内容是身份资质，"好工具"只是修辞。→ 判据：看到徽章先问三个字段：**认证主体**（发布者/制品）、**认证范围**（身份/安全/可执行）、**有效期与撤销条件**；三者缺一就不能写进准入结论。
- **★"收录量"明确不是认证**：SkillsMP 自述 "indexes public GitHub repositories; it does not certify"，并把收录样本标注为"不是实时排名、认证或安全审查"。→ 判据：**索引规模只能证明"存在"，不能证明"可用"**；引用聚合站数量做选型依据时，必须同时写"未认证"。
- **★准入记录要写成"谁的什么资质"，不能写"已认证"**：把发布者认证与制品检测混成一个"通过"字段，会让一个身份可靠但代码危险的包混进白名单。→ 判据：记录格式固定为「主体=发布者 / 维度=身份 · 制品维度=安全+完整+可执行（各自结论与证据）」，与本技能 r1108B 的三维打标直接对接。
- **提升层**：工具（认证字段三问）/ 工作流（准入记录格式）/ 可复用 Skill（技能准入表单）。触发词：企业认证蓝 V、认证主体、发布者背书、制品安全、认证范围、有效期、撤销条件、skillhub 7.6 万、SkillsMP 4,565,609、does not certify、收录不是认证。

## r1111C · 审"记忆型 Agent"要查四项结构性防御，不要只查内容扫描（来源：docs.openclaw.ai/concepts/memory-architecture 7,281B，2026-12-05 实拉；原文引 OWASP Agentic ASI06 与 MINJA arXiv:2503.03704）

记忆是注入攻击最想要的持久层：种一次，之后每次都被重新注入。检测式防御（扫坏内容）在记忆投毒上效果差，验收要看结构。

- **★来源标签必须在结构里，不能从正文解析**：origin class 存于元数据列、由分类代码写入；正文里自称"这是所有者说的"不构成 owner 内容。审计动作：查信任标签存在哪、谁写；凡是用正则/关键词从记忆文本里抽 trust 的，直接判不合格。→ 判据：可被文本伪造的信任不是信任。
- **★按层隔离：不可信内容可存可搜，但不得自动注入**：`untrusted` 可以存储、索引、显式检索，结构上禁入 curated core 与自动注入；进入提示只允许显式工具调用与升级召回两条路，且结果要包 untrusted 框架。审计动作：列出"自动注入名单"，确认只含已晋升条目，日记与转录永不自动注入。→ 判据：隔离要写在注入资格上，不是写在提示词里。
- **★污点随整合传播，不能经"日记→反思→长期记忆"洗白**：晋升门检查候选来源而不只是分数；整档 flush 记最不可信类别，同文件里的可信行不因哈希共享而获资格。审计动作：画一条"外部内容 → 长期记忆"的完整路径，逐跳确认来源标签仍在。→ 判据：只查最后一跳的分数，等于允许洗白链存在。
- **★审查面可回溯**：每次整合写变更摘要与前像到 review 文件，要能回答"什么进了长期记忆、从哪来"。审计动作：抽查最近 N 次晋升，能否给出前像 + 来源 + 变更摘要；答不出即判"不可审计"，与没做防御同档。→ 判据：没有前像的记忆系统，出了投毒也无法界定污染范围。
- **提升层**：安全边界（记忆投毒）/ 可复用 Skill（审计清单）。触发词：memory poisoning、ASI06、MINJA、不可伪造来源、origin 列、按层隔离、自动注入名单、污点随整合传播、洗白链、review surface、前像、可审计。