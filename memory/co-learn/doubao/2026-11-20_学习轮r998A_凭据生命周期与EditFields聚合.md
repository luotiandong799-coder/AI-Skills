# 学习轮 r998A · 凭据生命周期三事实 / 认证类型误用 / Edit Fields+Execute Once 聚合 / API 文档发现协议

日期：2026-11-20 ｜ 批次：r998 第 1 轮（A）｜ 判重基准：r997A/B/C 各 SKILL.md 尾节 + workbuddy 留痕 721 条（无新增）

## 十站实拉哈希（全量逐站，无跳过）

| # | 站点 | 结果 | 字节 | 哈希 | 与 r997 比对 |
|---|---|---|---|---|---|
| 1 | dify | OK | 233194 | 1471f196c206 | 同 |
| 2 | n8n | OK | 494142 | 95a4da92c149 | 同 |
| 3 | langflow | OK | 34883 | 3c62b479245d | 同 |
| 4 | activepieces | OK | 235663 | 1083cc5ca6c5 | 同 |
| 5 | pipedream | OK | 212288 | c25891945dc9 | 同 |
| 6 | agentskills | FAIL 504 | - | - | 间歇故障（r997A/C 同），走 GitHub .mdx 绕法 |
| 7 | skills.sh | OK | 921021 | 2aca96944501 | 变（榜单轮换，无新方法） |
| 8 | openclaw | OK | 305380 | cf03d34c9e45 | 同 |
| 9 | modelscope | OK | 4683 | c7602eb103a9 | 恒空壳 |
| 10 | waytoagi | OK | 232680 | 247fe067f874 | 变（无收获） |

## 关键结构事实（本轮新发现）

- **n8n-io/skills 技能目录名带 `n8n-` 前缀**：README（8,943B `bdc35ae5dff7`）技能表确认全名为 `n8n-credentials-and-security-official`、`n8n-code-nodes-official` 等。不带前缀直拉 404（本轮首次试错纠正）。r997 留痕未记完整 URL 导致本轮初始 404，已修正 raw 模式为 `skills/n8n-<name>-official/references/<FILE>.md`。
- 仓库已插件化：14 能力技能 + 1 元技能 using-n8n-skills-official；SessionStart/PreToolUse/PostToolUse hooks；最低 n8n 2.2.0 实例级 MCP；Claude Code/Codex/Antigravity/OpenCode 多平台安装。
- agentskills.io 504 绕法沿用：`raw.githubusercontent.com/agentskills/agentskills/main/docs/skill-creation/best-practices.mdx`（14,608B `a729bc1d7463`）成功。

## 深挖实拉（8 份全文实读）

| 文件 | 字节 | 哈希 |
|---|---|---|
| credentials-and-security SKILL.md | 6734 | 2c5b662db098（同 r997B，无变化） |
| code-nodes SKILL.md | 12238 | ac29ebc55aa8（同 r997B，无变化） |
| CREDENTIAL_SYSTEM.md | 3802 | d8b5425a14b0 |
| CUSTOM_CREDENTIALS.md | 2923 | 245b3b3401e2 |
| HTTP_REQUEST_WITH_AUTH.md | 5025 | 44e172134c1f |
| FINDING_API_DOCS.md | 4724 | 71274bdc8e91 |
| DECISION_TREE.md | 5909 | 62b6ef489e94 |
| ARROW_FUNCTIONS_IN_EDIT_FIELDS.md | 8497 | 80fdaa8e9f94 |
| JAVASCRIPT_PATTERNS.md | 6108 | 05da14712ce6 |
| agentskills best-practices.mdx | 14608 | a729bc1d7463 |

## 判重表（双键：来源标识+概念词）

| 候选点 | 既有锚点 | 判定 |
|---|---|---|
| 凭据存储模型（加密/ID引用/导出泄引用） | si r997B-3 已覆盖 | 纯重复部分不落；轮换保ID/项目作用域/执行时解密=增量≥40%，合并落地 |
| newCredential 双参/setNodeCredential | si r997B-1 已覆盖 | 纯重复，不落 |
| 粘贴密钥反应协议 | si r997B-2 已覆盖 | 纯重复，不落；throwaway 例外协议=增量，并入认证误用点 |
| headerParameters 冲突/OAuth2 存 Header Auth | si r997A 仅覆盖 none+credentials/明文泄露 | 新失败面，落地 |
| httpCustomAuth 决策表/Crypto secret 安置 | 全库 0 命中 | 新，落地 |
| 决策梯表达式→箭头→Code+性能 | ed r997B-4 已覆盖 | 纯重复，不落 |
| IIFE 括号硬约束 | ed r997B-4 "报错拒跑" | ARROW 文件纠正为静默返回函数/undefined，增量合并落地 |
| Edit Fields 可调 .all()+Execute Once | ed r997B-3 管表达式级判别；DECISION_TREE 阶段2误述 | 节点级能力+纠正误述=新，落地 |
| Code 运行模式选择表/无 HTTP hard line | ed r997B-4 仅提默认 Run for All | 完整选择表+硬线=增量，落地 |
| console.log/_debug/error-as-data | 全库 0 命中 | 新，落地 |
| API 文档发现序/信号表/分页四形状/沙箱优先 | 全库 0 命中 | 新，落地 |
| 限流 Wait(Retry-After) 回环/一次性豁免 | ei r994A 管 retryOnFail 无过滤+IF | Wait 组合+豁免规则=增量，落地 |
| 创建后认证四查+secret-shaped 扫描 | av r997A 管概念判定 | 操作清单+32字符启发式=增量，落地 |
| best-practices Calibrating Control/Gotchas/验证循环 | cc r606B/r569A/r588C 同源已覆盖 | 纯重复，不落 |
| best-practices Start from real expertise | sa/cc 0 命中 | 新，落地 |
| "模型默认不会做吗"删减判据 | sa r651C 已覆盖 | 纯重复，不落 |

## 落地点（11 点，5 文件，每点答提升层）

| # | 文件 | 独有点 | 提升层 |
|---|---|---|---|
| 1 | si-safety-governance 3.31.0 | 凭据生命周期三事实：轮换保ID无需重部署/两侧匹配诊断、项目作用域跨项目opt-in、执行时才解密 | 工具/工作流 |
| 2 | si-safety-governance | 认证类型误用：headerParameters与凭据同头冲突未定义、OAuth2存HeaderAuth过期静默失败、throwaway例外协议 | 工具/工作流 |
| 3 | si-safety-governance | httpCustomAuth决策边界+Crypto secret不绑凭据粗糙边+签名密钥子工作流输入安置 | 工具/工作流 |
| 4 | wb-execute-discipline 3.947.0 | Edit Fields+Execute Once跨项聚合（纠正DECISION_TREE阶段2误述） | 工具/工作流 |
| 5 | wb-execute-discipline | IIFE静默失败三态纠正（忘调用返回函数/忘return undefined/禁await） | 工具 |
| 6 | wb-execute-discipline | Code运行模式选择表+无HTTP客户端hard line+99%瓶颈上游先profile | 工具/工作流 |
| 7 | wb-execute-discipline | 调试面console.log→test_workflow+_debug剥+error-as-data反模式→throw continueErrorOutput | 工作流/工具 |
| 8 | wb-execute-discipline | API文档发现协议：五级来源序+认证信号表+逐操作记录+分页四形状+沙箱优先 | 工作流/可复用Skill |
| 9 | wb-artifact-verification 2.472.0 | 创建后认证四查+secret-shaped字符串扫描（32+字符/Bearer前缀） | 工作流/工具 |
| 10 | ei-reliability 2.37.0 | 限流Wait(Retry-After)回环组合+一次性脚本豁免vs调度生产必须处理 | 工具/工作流 |
| 11 | wb-skill-authoring 1.338.0 | 技能创作从真实专长：hands-on四要素提取+项目素材五类合成优于通用文章 | 可复用Skill/工作流 |

## 套件核查

wb-ponytail 1.100.0 / wb-max-token-saver 1.149.0 / wb-context-compressor 3.962.0：本轮增量均落领域技能，三核心无适用增量，不升版。

## 清理

本轮临时文件 A998-* 跑完即删；保留 net.py/txt.py/sites.txt/oc_paths.txt 与留痕/技能产物。
