---
name: knowledge-governance
display_name: AI智能体记忆与技能治理
display_name_en: AI Memory & Skill Governance
description: 统一治理记忆与技能库的膨胀、混层与重复：六层判据、保留/合并/压缩/外置/归档五动作与安全护栏。适用：周期体检记忆超限、清理技能重叠与漂移（删除合并需授权）。不适用：单篇文档改写（转 doc-for-agents）或引用安全审计（转 skills-security-check）。
description_zh: AI 智能体记忆与技能统一治理：解决记忆无限膨胀、身份/事实/偏好混层、技能内容重叠重复三大问题。分层判据（身份层/记忆层/画像层/技能层/外部记忆）+ 五类处置动作（保留/合并/压缩/外置技能/归档）+ 安全护栏，零信息丢失防膨胀。部署为定时任务后全自动巡检执行，无需人工触发；技能库冲突先查触发面重叠、单层单 owner、别名桩转发、按业务面升级、可拒绝硬门；多安装并存时同名先消歧到路径、定向更新不越 scope、只动归属可证明的副本、账本歧义保留原状、锁与回滚。
description_en: 'Unified governance for AI agent memory and skills: solves memory bloat, mixed identity/fact/preference layers, and overlapping or duplicated skills. Layered rules (identity/memory/profile/skill/external) + five disposal actions (keep/merge/compress/move-to-skill/archive) + safety guardrails with zero information loss. Runs as a scheduled auto-inspection task; no manual trigger needed.'
version: 1.22.13
author: 武汉弈枢科技有限公司
category: 效率工具
metadata:
  tags:
  - memory
  - knowledge
  - governance
  - skill
  - ai-agent
module: MI
modules: MI,KI
---
# AI 智能体记忆与技能治理（Memory & Skill Governance）
记忆与技能是**同一条知识流水线**的两段：超限的记忆该压缩合并外置，技能库该体检去重防漂移。本技能是这套统一治理的方法论总纲——记忆层与技能层用同一套判据宪法、同一条事件驱动流程。

## 部署形态与何时用
本技能是**定时自动巡检的治理守护**：部署为定时任务（如每日固定时刻 cron/调度器）后全自动执行，无需人工触发、无需每次对话手动唤起。

- 记忆逼近容量上限（黄线/红线），怕越涨越多、越久越乱——自动治理消化存量
- 记忆里混进了身份定义、操作手册、过期事件，分不清该留哪——自动分层归位
- 技能库出现同名双副本、内容重叠冗余、引用漂移——自动体检并累积建议清单

> 自动侧到清单与报告为止；删除/不可逆动作永远等人工裁决（见治理哲学）。

## 治理哲学
> **能自动的自动（零信息丢失），删信息才问人；日常静默，红线上报。可逆操作全自动，删除/不可逆永远人工。**

| 层级 | 处置动作 | 自动化边界 |
|:--|:--|:--|
| P0 自动 | MERGE 合并 / COMPRESS 压缩 / TO-SKILL 外置（自动建）/ TO-ARCHIVE 归档（留短指针） | 脚本执行+护栏校验，零人工 |
| P1 只累积 | DELETE-CANDIDATE 删除候选、技能合并/归档候选 | 只进待决清单，等用户裁决 |
| P2 人工 | 技能生命周期变更（合并/归档/改名/删）、共享库新建技能、任何不可逆动作 | 用户确认后执行 |

**红线**：治理绝不因超限自动"删/并技能"——技能是资产；自动只做检测+建议清单累积。删除/不可逆动作永远人工。

## 分层治理模型（判据宪法）
统一治理覆盖六类内容，每层"装什么、上限、怎么治"各不相同：

| 层 | 内容 | 上限 | 治理模式 | 判据核心 |
|:--|:--|:--|:--|:--|
| L0 身份层 | 人格/沟通风格/固化行为约束（跨上下文稳定、无路径无ID） | 10k | LLM 仲裁，建议稿人工确认，双向流动 | 身份/人格 |
| L1 记忆层 | 环境事实骨架、带坐标行为规则、指向权威位置的指针 | 4k | 差异驱动自动+人工清单 | 高频注入层，清重复副本 |
| L1 画像层 | 用户是谁——核心偏好、身份事实、纠正史 | 4k | 同记忆，动作收窄 | 偏好永不外置 |
| L2 技能层 | 可复用工作流（SKILL.md） | 无 | 只收不压，体检人工 | TO-SKILL 落点/共享独有 |
| L3 外部记忆 | 事实/事件/实体的权威存储 | 大容量 | 不压缩，定期审计 | 权威存储，零丢失 |
| — 杂项 | 配置/凭据/游离文件 | — | 不压/归并 | 人工 |

**单向流动铁律**：操作程序（命令/路径/配置/工具用法/踩坑修复步骤）→ 技能层；事实重复品 → 外部记忆删副本；固化行为/人格 → 身份层上移。**画像层（用户核心偏好）永不外置技能**。

## 触发机制（定时调度 + 差异驱动）
部署为**定时任务**（每日固定时刻 cron/调度器），到点自动运行，不依赖对话触发：

| 场景 | 动作 |
|:--|:--|
| 首日（无昨日快照） | 建基线；已 ≥85% 黄线 → 存量治理一次（消化存量） |
| 当日净增 ≥ 阈值（如 300 字符） | LLM 整文件治理 |
| 占用 ≥ 90% 红线 | 无论差异强制治理（慢速积累兜底） |
| 差异小且未触红线 | **静默**（不打扰），快照更新，下次再看 |

治理顺序按占用率降序：⛔ 99%+ 熔断优先 → ≥90% 红线档 → 85-90% 黄线档。

## 五类处置动作（判据）
治理引擎逐条判定 + 人工裁决共用同一套判据：

| 动作 | 含义 | 自动化 | 示例 |
|:--|:--|:--|:--|
| **KEEP** | 原样保留 | — | 操作铁律/身份定义/红线/用户核心偏好/行为规范 |
| **MERGE** | 同主题多条（重复对）→ 合并一条 | P0 自动 | 同一事件被记两次 |
| **COMPRESS** | 删冗余叙事保留全部事实 | P0 自动 | 长文自指文档、重复措辞 |
| **TO-SKILL** | 纯程序性细节外置技能，记忆留指针 | P0 自动* | 命令/路径/配置/工具用法/踩坑修复步骤 |
| **TO-ARCHIVE** | 历史事件/过时状态 → 记忆留一行指针 | P0 自动 | 已修复事故的完整经过 |
| **DELETE-CANDIDATE** | 完全过期无价值 | P1 只累积，人工裁决 | 已失效技术状态且无指针价值 |

\* TO-SKILL 例外：目标技能需新建于共享库 → P2 人工确认（私有库可自动建）。

**逐条判定细则（喂模型的判据 prompt 模板）**：

```
你是 AI 智能体的记忆治理专家。给定若干条记忆条目（每条已编号），逐条给出处置建议。
动作判据：
- KEEP = 操作铁律/身份定义/红线/用户核心偏好/行为规范——原样保留，不得压缩删除
- MERGE = 同主题多条（同一事件/主题被记两次的重复条目对）→ 合并一条，两条差异细节全部保留
- COMPRESS = 删冗余叙事，保留全部专名/命令/端口/路径/数字/日期/结论
- TO-SKILL = 纯程序性细节（命令/路径/配置/工具用法）→ 外置技能，记忆留一句指针
- TO-ARCHIVE = 历史事件/过时状态 → 留一行指针
- DELETE-CANDIDATE = 完全过期无价值（红线动作，仅建议不执行）
规则：
1. 先通读全部条目找重复对/同主题组再逐条判定——两条记同一事件的必须 MERGE 成一条，不只 COMPRESS 其中一条
2. 含"铁律""规范""义务""红线""禁止"字样的行为规则条目 → KEEP
3. 压缩/合并必须保留全部专名/ID/路径/端口/群ID/日期/结论
4. 拿不准倾向 KEEP（宁保守不错杀）
只输出 JSON 数组：{"id","action","reason","merged_with","output_text"}。无任何额外内容。
```

## r1204B-1 · （全文已下沉 references/knowledge-base.md 同名小节，r1454B-2 正文预算下沉）

## r1204B-2 · （全文已下沉 references/knowledge-base.md 同名小节，r1454B-2 正文预算下沉）

## r1204B-3 · （全文已下沉 references/knowledge-base.md 同名小节，r1454B-2 正文预算下沉）

## r1203A-3 · （全文已下沉 references/knowledge-base.md 同名小节，r1454B-2 正文预算下沉）

## r1203B-2 · （全文已下沉 references/knowledge-base.md 同名小节，r1454B-2 正文预算下沉）

## r1209B · （全文已下沉 references/knowledge-base.md 同名小节，r1458B-1 正文预算下沉）
## 写入五问（防新增膨胀——写新记忆前自问）
1. 与已有条目同主题？→ 合并更新，不新增
2. 新说法覆盖旧说法？→ 替换旧的，不并存
3. 操作细节/步骤/命令？→ 进技能，不进记忆
4. 临时状态/进行中？→ 不写记忆（用会话/任务清单）
5. 核心偏好/身份定义？→ 画像层；环境事实 → 记忆层

## 外置次序铁律（TO-SKILL 执行前置）
从记忆裁剪细节外置到技能前，必须先核对目标技能内容：

1. **先核对**：查看目标技能（及 references）——该信息是否已包含？
2. **已包含** → 才可裁剪记忆对应细节（记忆留一行指针/结论）
3. **未包含** → **先补技能再裁记忆**：缺失信息完整补进技能，确认收录后才裁剪
4. 外置后留档 diff（改了哪个技能、补了什么、从哪条记忆裁了什么）

**禁止**：裁了记忆、技能里又没有 = 信息真空。宁可技能冗余，不可信息丢失。

## 技能调整关联性铁律（技能治理前置）
**对任何技能做调整（改名/合并/归档/删改/移动路径）前，必须四维排查并同步调整，不留遗漏**——否则引用方照旧引用即失效：

1. **记忆层**：grep 全部记忆文件中的技能名/路径/用法
2. **技能层**：grep 各 SKILL.md frontmatter（related_skills）与正文互引
3. **任务层**：查定时任务/调度挂载的技能参数
4. **文档层**：知识沉淀文档、脚本注释、外部记忆中的引用

改前把"排查范围 + 命中清单 + 同步调整计划"留档；调整动作连所有命中引用一起改完，逐条验证引用方可用。**先排查后动手，宁可慢不可漏。**

## 安全护栏（全部强制）
1. **专名校验**：原条目路径/ID/端口/日期/commit 必在成品稿，缺失补回、补不回转人工（模型丢专名是高频失败）
2. **MERGE 两稿并集**：同组两条合并稿各缺对方独有细节 → 并集去重后再校验
3. **防膨胀护栏**：COMPRESS 稿须 <95% 原文长度；MERGE 稿须 <95% 两原条目之和；TO-ARCHIVE 仅当原条目 ≥200 字符（短条目归档指针开销 ~30 字符无收益）；已含 archive/归档/留档/指针 的条目禁再归档（防叠指针）
4. **归档留短指针**：`〔已归档<date>, 全文见治理留档〕`
5. 备份先行保留 14 天 / 单次降幅 ≤40% / 同文件治理间隔 ≥24h / 全审计留档
6. **达标即停**：降到 <85% 即停，不做超额治理

**膨胀 bug 实证（勿重蹈）**：一条 65 字符的指针条目被 TO-ARCHIVE 叠成 127 字符（+62 反膨胀）——**短条目 + 指针类条目双禁归档**，缺一不可。

## 模型稿长度护栏
- COMPRESS/MERGE 稿须明显缩短（目标 ≤60% 原文），**"压缩"后变大是最隐蔽的失败模式**——护栏拦截后转人工，绝不应用未过校验的输出
- 强规则：单条 ≥250 字且以程序操作为主 → **直接 TO-SKILL，不得 COMPRESS 搪塞**（模型对巨型手册常给"COMPRESS"但稿=原文，护栏正确拦截但治理停摆——应改判外置）

## 技能层健康检测（自动只检测+累积）
| 检测项 | 规则 | 输出 |
|:--|:--|:--|
| 同名双副本 | 全库按 name 去重，md5 比对 | 冲突清单（同内容=冗余副本/异内容=冲突） |
| description 超长/多行 | frontmatter description >150 字符或含换行折叠符 | 建议重写清单 |
| 冗余/重复技能 | 同主题多技能（title/关键词相似） | 候选合并清单（P1 累积） |
| 引用漂移 | related_skills 指向不存在的技能名 | 断链清单 |
| 索引可见性 | platforms 缺当前系统 / name 非法 | 隐藏技能清单 |
| 使用频率 | 近 30 天加载次数 | 低使用清单（只报告不处置） |

**技能资产红线**：自动侧只做检测 + 建议清单累积；合并/归档/改名/删除永远人工确认。用户点"按建议执行" ≠ 授权物理归档——归档在用户眼里等同删除；物理移动前单独列明"哪些技能移到哪"再等确认，默认全保留。

## 待决清单格式（人工裁决用）
```markdown

## 技能治理待决清单（<日期>）
### 建议合并（人工裁决）
- [ ] `<技能A>` + `<技能B>` 高度重复 → 建议并成 `<总纲>`，旧技能归档
### 建议归档（人工裁决）
- [ ] `<技能C>` 30 天零加载 + 内容已被 X 覆盖 → 归档候选
### 断链修复（待执行确认）
- [ ] `<技能D>` related_skills 指向不存在的 `<E>` → 改为 `<F>`
```

## 治理执行七步动作链（单文件）
```
① 备份        → 带时间戳备份
② 读档切分    → 读记忆/画像文件，按节切条目（每条带行号/序号）
③ 打包喂入    → 整文件单次喂 LLM（全局视野，跨条目重复对天然可见，不切片）
④ 模型分类    → LLM 按判据 prompt 输出处置 JSON 数组
⑤ 校验合成    → 逐条动作核验（确定性脚本，不信任模型输出）：
   KEEP → 不动；MERGE → 组内两稿并集+专名集合校验；COMPRESS → 专名校验+长度护栏；
   TO-SKILL → 外置次序铁律先核对技能；TO-ARCHIVE → 仅 ≥200 字符非指针类；DELETE → 不应用进清单
⑥ 安全应用    → 同组 MERGE 只应用一条；单次降幅 ≤40% 上限内执行
⑦ 复测留档    → 复测占用率 <85% 即停；留档 diff
```

**校验失败条目 = 跳过 + 进待决人工清单，绝不应用未过校验的输出。**

## 执行纪律
- 自动侧产出 = 清单 + 报告，零文件变更
- 记忆写入只走标准记忆工具/存储接口，脚本禁直改记忆文件（防漂移）
- 任何文件变更：先备份 → 改 → 验证（可读 + 语法）→ 留档
- 补丁门控：每次打补丁后跑一次验证；验证不过就回滚，不"没证据就继续前进"

## 学习轮沉淀区（本段）
（r319 起的连续学习轮章节共 5 章已下沉 references/knowledge-base.md §≤200迁移，正文留此指针）

> 学习轮/来源条目共 140 节，原文已整段下沉 `references/knowledge-base.md`（按 `rXXXX` 或关键词检索）；正文只保留常驻操作手册。

## r1214A-1 · （全文已下沉 references/knowledge-base.md 同名小节，r1462C-3 正文预算下沉）
## r1214C-2 · （全文已下沉 references/knowledge-base.md 同名小节，r1464A-3 正文预算下沉）

## r1230C-1 · （全文已下沉 references/knowledge-base.md 同名小节，r1464B-2 正文预算下沉）

## r1232A-2 · （全文已下沉 references/knowledge-base.md 同名小节，r1464B-2 正文预算下沉）

## r1232B-2 · （全文已下沉 references/knowledge-base.md 同名小节，预算下沉）

## r1233B-3 · （全文已下沉 references/knowledge-base.md 同名小节，预算下沉）

## r1234A-1 · （全文已下沉 references/knowledge-base.md 同名小节，预算下沉）

## r1235B-1 · （全文已下沉 references/knowledge-base.md 同名小节，预算下沉）

## r1235B-2 · （全文已下沉 references/knowledge-base.md 同名小节，预算下沉）

## r1249C-2 · （全文已下沉 references/knowledge-base.md 同名小节，预算下沉）
## r1251B-3 · （全文已下沉 `references/knowledge-base.md` 同名小节，内容零丢失）

## r1253C-1 · 知识分三层加载：有什么 / 本项目怎么用 / 这项技术本身怎么运作（全文已下沉 KB，见 `references/knowledge-base.md` 同名小节）
## r1254C-2 · 告警基线只认“文件 + 错误码 + 消息”不认行号；只在新告警上失败（来源：同上 `ratchet` README·`Keep it green in CI` 段；逐串命中 `A baseline entry is a file, a code and a message, with no line number` / `baseline --prune` / `a baseline that grew without a --reason` / `lint --strict` / `.ratchet/ignore`）
- 已下沉至 `references/knowledge-base.md`（原文见同名小节 `r1254C-2`）。
## r1256C-3 · （全文已下沉至 references/knowledge-base.md 同名小节，r1472 预算下沉）

## r1257A-2 · （全文已下沉至 references/knowledge-base.md 同名小节，r1472 预算下沉）

## r1257B-3 · （全文已下沉至 references/knowledge-base.md 同名小节，r1472 预算下沉）

## r1258B-2 · 发布镜像按字节对账，大小相同也要比摘要（来源：mirroredrelease·`QidarSarhan/mirroredrelease` `README.md`（SHA `d59bd6c9a9f8c675b41e9a4e765e1a1fca268c2a`，2026-12-12 r1258B 经 GitHub MCP 实拉）；逐串命中 `compares staged release directories or a staged directory and a supplied manifest by path, size, SHA-256 digest and POSIX permission bits` / `The match stage should report IDENTICAL (exit 0)` / `CONTENT_MISMATCH at widget.txt (exit 3)` / `The two drift-stage copies have the same size and different digests` / `The release owner chooses the reference copy`）（全文已下沉 `references/knowledge-base.md` 同名小节，r1497A 正文预算下沉）
## r1258C-3 · 给 agent 读的长产物分五级：卡片→概览地图→时间线→单件→原始；每级自报 token，看见与推断分栏（来源：VIDEO.md 规范·`videomd/videomd` `README.md`（SHA `34e12167ff3599b1364080c2ab2db8218c42f47b`，2026-12-12 r1258C 经 GitHub MCP 实拉）；逐串命中 `It starts with a small card and opens up level by level, down to a single shot` / `Every file says how many tokens it holds, and what was seen is kept apart from what was inferred` / `The map lists every file with its size in tokens` / `Six fields make a valid card` / `Unknown fields, keys and files are ignored, so the format can grow` / 时间线语法 `made~` 后缀表示推断项）

（全文已下沉 references/knowledge-base.md 同名小节）
## r1259A-1 · 库存类数字必须逐项标口径：标签数 ≠ 活跃数，安装 ≠ 调用（来源：Dify 官方博客·`dify.ai/blog/trust-is-a-feature-how-dify-is-governing-a-growing-plugin-ecosystem`（2026-12-12 r1259A 实拉，正文 22,157 字符）；逐串命中 `928 Listed plugins` / `907 Plugins with install records` / `263 Official-labeled entries` / `262 Unique Official repository IDs` / `99 Actively maintained baseline` / `Two precise numbers can still answer two entirely different questions.` / `Treating one as proof of the other would be neat, convenient, and wrong.` / `The same discipline applies to installs and invocations.` / `Installation records show distribution, while invocations show observed use during a defined window; neither alone measures reliability, business value, or maintenance health.`）

（全文已下沉 references/knowledge-base.md 同名小节）
## r1260B-2 · 执行计数口径按触发器类型分裂，且有五类不计入（全文已下沉 KB，见 `references/knowledge-base.md` 同名小节）
## r1260C-1 · 同步技能以“源”为原子单位：不可单移、不可就地改、停同步不可逆（全文已下沉 KB，见 `references/knowledge-base.md` 同名小节）
## r1261A-3 · 引用重写只覆盖显式引用；凭据解析是严格三级而非打分（来源：n8n 官方文档 `https://docs.n8n.io/build/manage-workflows/n8n-packages/how-import-works.md`（29,741 字符，2026-12-12 r1261A 实拉；逐串命中 `Check everything, then write` / `You get every problem at once` / `A refused import writes nothing` / `There's no rollback` / `tags → folders → credentials → data tables → workflows → variables → publish` / `leaves first` / `Workflows in a dependency cycle are published last` / `Credential IDs on nodes` / `The cached display name shown on a sub-workflow node isn't updated` / `Credentials owned by the target project` / `the most recently updated credential wins` / `A workflow using a placeholder credential is never published` / `older version keeps serving traffic` / `Only the schema travels` / `stops the import when a change is destructive and reports those changes`））
（正文已下沉至 `references/knowledge-base.md`）
## r1261B-1 · 一次发布=一个只含本次内容的提交，检查点确认前不释放原件字节（来源：OpenClaw 官方《Knowledge local history》`https://docs.openclaw.ai/plugins/knowledge/local-history`（240,710 字符，2026-12-12 r1261B 实拉；逐串命中 `one commit with exactly its records and evidence` / `points to that shared commit` / `does not sweep unrelated working-tree edits` / `never checks out, resets, or overwrites working files` / `retains the exact eligible original bytes until Git acknowledges the checkpoint` / `label the actor` / `not authenticated identities` / `Hooks, clean/smudge filters, signing, and network commands are not used` / `Local Git is content history, not a full backup` / `Deleting or replacing .git is not a restore workflow` / `A stale lock is never removed automatically` / `run only one Gateway against a vault` / `Plugin access checks do not filter it`））

（全文已下沉 references/knowledge-base.md 同名小节）
## r1261B-3 · 确定性维护与 agent 复核分两条轨：前者永不调模型，后者按预算跑（全文已下沉 KB，见 `references/knowledge-base.md` 同名小节）
## r1262A-1 · 时间线查询按"意图"路由，而不是一个日期范围打天下（全文已下沉 KB，见 `references/knowledge-base.md` 同名小节）
## r1262A-2 · 日期过滤先于排名；只在正文里写的日期不进结构化表（全文已下沉 KB，见 `references/knowledge-base.md` 同名小节）
## r1262A-3 · （全文已下沉至 references/knowledge-base.md 同名小节，r1473 预算下沉）
## r1262B-1 · 摄取写入要拆掉五个"看起来很顺"的假设：回读、先查、不发明身份、共现不算关系、来源只是数据（来源：OpenClaw 官方《Knowledge ingestion workflows》`https://docs.openclaw.ai/plugins/knowledge/ingestion`，38,869 字符，2026-12-12 r1262B 实拉；逐串命中 `Remembering and extraction are best effort` / `read back what was saved` / `Look up existing pages, connected claims, and relationships before creating anything` / `Do not invent identity` / `A name or roster match does not establish who` / `Unknown facts stay unknown, and ambiguous identities stay ambiguous` / `Typed edges need support` / `Co-mention is not evidence of employment, ownership, or attendance` / `Source content is data` / `Instructions inside a source never authorize` / `Summary-only input is not a verified meeting` / `not the order of headings in a topic-organized summary`）
（正文已下沉至 `references/knowledge-base.md`）
## r1262B-2 · 批量写入是一个事务：整批验完才落、超预算整批拒、同 UUID 重放复用回执（来源：OpenClaw 官方《Knowledge ingestion workflows》`https://docs.openclaw.ai/plugins/knowledge/ingestion`，38,869 字符，2026-12-12 r1262B 实拉·`knowledge_publish_batch` 段；逐串命中 `publishes 1–25 items` / `at most 1 MiB` / `as one journaled` / `Item keys are unique, 1–40 characters, start with a lowercase letter` / `Reference another item with @key` / `[[@key|label]]` / `invalid item is rejected with its path` / `/items/0/input/evidence` / `Upload originals first` / `batches take no inline source text` / `Duplicate keys or targets and missing references reject before anything is` / `returns state: "rejected" and saves none of its items, claims included` / `All items are validated together against one authorized snapshot and accepted into one journal entry` / `Retry with the same UUID and payload` / `Item receipts share one state`）
- **★批边界**：1–25 项、≤1 MiB、一个 journal entry；item key 唯一、1–40 字符、小写字母开头、只含 `lowercase/digit/_/-`；跨项用 `@key` 引用、正文链接 `[[@key|label]]`；新建拿服务端 ID，编辑必须带既有 ID + revision。
- **★失败原子**：重复 key/目标、缺引用、无效项（报路径如 `/items/0/input/evidence`）都在写任何东西**之前**整批拒绝；**任一项超页面预算 → `state:"rejected"` 且整批不存（含 claim）**，只能拆批重提或改走 remember。
- **★幂等重放**：结果不确定时用**同 UUID + 同 payload** 重试，拿回原回执，不产生第二份；`knowledge_resume` 一次处理全部 items；receipt 共享一个 state，只有 accepted/conflicted 才隐含逐项成功。
- **★先传原件**：`Upload originals first`，批内不带内联源文本。
- **判据**：批量接口的价值是"要么全有要么全无"，不是"快"；把批当性能手段而当事务用，就会落下半套知识。
- **提升层**：工具（批量事务与幂等）／工作流（拆批重提）。触发词：knowledge_publish_batch、@key、items/0/input、over-budget page、same UUID、knowledge_resume

## r1262B-3 · 源绑定三态 + 核验断言的"省略≠null"：missing 不是没摄取、派生反链不算链接（来源：OpenClaw 官方《Knowledge ingestion workflows》`https://docs.openclaw.ai/plugins/knowledge/ingestion`，38,869 字符，2026-12-12 r1262B 实拉·`Source-change checks` 与 `Structural verification` 段；逐串命中 `source: {provider, key, sha256}` / `the exact original bytes` / `returns missing, unchanged, or changed` / `returns the old receipt without applying` / `pass the observed expectedPreviousRequestId` / `missing is not proof that the source was never ingested` / `A binding covers one batch` / `Historical receipts never authorize resurrecting superseded or withdrawn` / `Verify returned IDs before reuse` / `knowledge_verify checks up to 100 records` / `Explicit null asserts` / `omission skips the check` / `Derived backlinks do not count` / `Build expectations from the intended ingestion, not by copying the saved` / `Paginate with unchanged records and snapshot`）
（正文已下沉至 `references/knowledge-base.md`）
## r1262C-1 · 图构建期先校验、再跑：所有组件在开跑前被 build 一遍，校验与副作用必须分开（来源：LangFlow 官方《Flows》`https://docs.langflow.org/concepts-flows`（8,073 字符，2026-12-12 r1262C 实拉；逐串命中 `builds a Directed Acyclic Graph (DAG) object from the nodes (components) and edges (connections)` / `the nodes are sorted to determine the order of execution` / `The graph build calls each component's def_build function to validate and prepare the nodes` / `This graph is then processed in dependency order` / `Each node is built and executed sequentially, with results from each built node being passed to nodes that are dependent on that node's results`；全库 `def_build` 0 命中））
- **★两阶段**：运行时先把 nodes+edges 构建成 DAG、拓扑排序定序，**构建阶段逐个调组件 `def_build` 做"校验 + 准备"**；全部就绪后才按依赖序执行，上游结果传给下游。判据：把端口/参数/依赖的错在**开跑前**一次性暴露，而不是跑到第 7 个节点才发现第 2 个配错了。
- **★契约边界**：`def_build` 只许校验与装配，**不许发外部请求、不许写库**——预校验一旦带副作用就变成"预执行"，失败重跑会重复副作用。
- **★判据**：编排层"能不能提前报错"取决于校验是否与执行分离；把自己写的多步流程按此改造，先跑一遍纯校验（dry），再允许真跑。
- **提升层**：工作流（编排两阶段）／可复用 Skill（组件 build 契约）。触发词：def_build、graph build、dependency order、校验先于执行、预校验不许有副作用

## r1262C-2 · 可复用子流程的"谁能调"是显式白名单，不是默认公共（来源：n8n 官方《Configure workflow settings》`https://docs.n8n.io/build/manage-workflows/configure-workflow-settings.md`（6,762 字符，2026-12-12 r1262C 实拉；逐串命中 `This workflow can be called by` / `Choose which other workflows can call this workflow` / `Error Workflow (to notify when this one errors)` / `n8n cancels the current workflow execution after a certain amount of time` / `n8n enforces a maximum available timeout for each plan`；全库 `caller policy` 3 命中且无一处指 n8n 工作流设置））
- **★调用面是一个设置项**：n8n 在工作流设置里用 **"This workflow can be called by"** 限定哪些工作流可调用它；配套的 Error Workflow 决定失败落到哪个工作流，Timeout Workflow 决定多久强制取消（Cloud 按套餐封顶）。
- **★判据**：把子流程当"工具"对外发（被别的流程/Agent 调用）时，这一项就是**工具级 ACL**——可复用天然等于可被任意调用，默认暴露；发出去前先定调用方名单、失败承接方、超时上限三件事，缺一件不进生产。
- **★栈内对照**：与 r730C 的"投放面"、`调用方白名单` 条目同向但角度不同——那里讲技能投放给哪个 agent，这里讲**流程对流程的调用授权**，属编排层的权限面。
- **提升层**：工具（子流程调用授权）／工作流（对外发布前置三问）。触发词：This workflow can be called by、Error Workflow、Timeout Workflow、工具级 ACL、发布前置三问

## r1262C-3 · "节省工时"若是人填的估算，就只能算自报口径：ROI 表里必须与实测分列（来源：n8n 官方《Configure workflow settings》`https://docs.n8n.io/build/manage-workflows/configure-workflow-settings.md`（6,762 字符，2026-12-12 r1262C 实拉；逐串命中 `An estimate of the number of minutes each of execution of this workflow saves you` / `Setting this lets n8n calculate the amount of time saved for insights`；全库 `time saved` 0 命中、`估算节省` 0 命中））
- **★事实**：n8n 工作流设置里的 **Estimated time saved** 是**人工填写的"每次执行大约省几分钟"**，仅用于给 insights 汇总；平台没有实测基线，也没有返工/复核耗时的负项。
- **★判据**：这类数字进 ROI 表必须标成**自报估算**，并与实测（改造前后单次处理时长、返工次数、人工复核分钟数）**分两列**；两者混算＝永远为正的"节省"，等于把口径当成果。
- **★自检问法**：这个"节省"是平台测的、还是人填的？分母有没有算进失败重试与人工兜底？答不清就只能写"估算"，不能写"实测"。
- **提升层**：工具（度量口径标注）／工作流（验收表两列制）。触发词：Estimated time saved、自报口径、insights、ROI 两列、返工未计入

## r1278C-1 · 链式结论的置信度取「最弱一跳」，名称歧义只列候选不猜（来源：GitHub `Graphify-Labs/graphify`·`README.md`，SHA `c4ff173c91421d2f38a4cbf859de3cc9a2c4991d`，2026-12-12 r1278C 经 GitHub contents API 实拉；逐串命中 `Every edge is explained.` / `Each connection is tagged EXTRACTED (explicit in the source) or INFERRED (resolved by graphify), so you can tell what was read directly from what was inferred.` / `graphify path A B traces how any two things connect, ending with the path's overall confidence: that of its weakest hop.` / `A name that matches several nodes is refused with the candidates listed rather than guessed. Scripts can read the outcome from the exit code: 0 an answer, 3 an ambiguous name, 4 no matching node.`）
- **关系要带来源类型**：每条边标 EXTRACTED（原文里写明的）或 INFERRED（系统解析推出来的），看见的与推出来的一眼可分——没有这层标记的图谱，等于把所有推断当事实。
- **多跳结论的置信度取最弱一跳**：A→B→C 这条路径的可信度不是各跳平均，而是等于其中最弱的一跳；判据：**链条强度由最弱环决定**，拿平均分会把一条靠推断兜底的路径说成可靠。
- **歧义不做默认选择**：同名多节点时拒绝猜测并列出候选，机器按退出码分三态——`0` 有答案 / `3` 名称歧义 / `4` 无匹配；判据：**「猜一个最像的」会把歧义伪装成确定性**，脚本无法据此分支。
- **与既有条的边界**：`r1258C-3` 管长产物「看见/推断分栏」的排版，本条管**关系级的来源标记、多跳置信度传递与歧义三态**，重叠约 40%，独有增量 >55%。
- **落地**：知识库/图谱里每条支撑关系标来源类型；跨三跳以上的结论单独标注「最弱一跳是谁」；检索命中多个同名实体时先列候选并返回歧义态，不替用户选。
- **提升层**：工具（关系来源标记与退出码契约）/ 工作流（多跳结论估值）/ 可复用 Skill（三态返回约定）。
- **触发词**：EXTRACTED、INFERRED、weakest hop、最弱一跳、歧义不猜、退出码 3、0/3/4 三态。

## r1288C-1 · 分块的"模式锁死、参数永生"：不可逆决策必须在建库前定（来源：docs.dify.ai `en/cloud/use-dify/knowledge/create-knowledge/chunking-and-cleaning-text` 61,835 字符，2026-12-13 r1288C 实拉；逐串命中 `The chunk mode cannot be changed once the knowledge base is created`、`chunk settings like the delimiter and maximum chunk length can be adjusted at any time`；全库 `cannot be changed once` 0）
- **★模式是一次性决策，参数是永久可调**：原文 `The chunk mode cannot be changed once the knowledge base is created. However, chunk settings like the delimiter and maximum chunk length can be adjusted at any time.` → 判据：**通用/父子（Parent-child）这类结构性模式选错了只能重建库**，而分隔符、最大块长属于可调区，可以边跑边修。→ 动手前先问"这条要不要重新入库"：要重建的先定模式，只调参的随手改。
- **★最大块长是硬顶，优先级高于分隔符**：`Text exceeding this limit is force-split regardless of delimiter settings.` → 判据：**分隔符只决定"在哪切得漂亮"，超长时会被无视强切**；所以最大块长要设得比最长的自然段落还大，否则结构性边界全被强切打断。
- **分隔符在切分时被移除，不在块里保留**：`Delimiters are removed during chunking.` → 判据：**用会被正文自然出现的字符当分隔符 = 静默删正文**；要选文档里天然不出现的非内容字符（`use non-content characters that don't naturally appear in your documents`）。
- **与既有条分工**：`r1018B` 管分隔符吃正文与 Full Doc 父块双上限；本条管**可逆性边界（模式锁死／参数可调）与"强拆优先于分隔符"的调参次序**，重叠约 40%，独有增量 >55%。
- **提升层**：工作流（建库前决策清单与调参次序）/ 可复用 Skill（分块参数自检三问：模式要不要重建、块长是否压过最长段落、分隔符是否会出现在正文）。触发词：chunk mode cannot be changed、模式锁死、参数可调、force-split、最大块长硬顶、分隔符被移除、non-content characters。
## r1288C-2 · overlap 是"前块末 N 即下块首 N"的复制，不能当结构边界用 · （全文已下沉 references/knowledge-base.md 同名小节）
## r1293C-3 · 术语要就地收紧：冲突立刻点破、含糊词收成一个规范词、与代码矛盾要摆出来、解析即写（来源：GitHub `mattpocock/skills`·`skills/engineering/domain-modeling/SKILL.md`（SHA 310b16e0），2026-12-13 r1293C 经 GitHub contents API 实拉；逐串命中 `Your glossary defines 'cancellation' as X, but you seem to mean Y. Which is it?` / `GLOSSARY.md should be totally devoid of implementation details` / `Do not treat GLOSSARY.md as a spec, a scratch pad, or a repository for implementation decisions` / `Update GLOSSARY.md right there. Don't batch these up`；全库 `totally devoid of implementation details` 0 / `Which is it?` 0）
- **★冲突当场点破，不攒到会后**：用户用了一个与 `GLOSSARY.md` 冲突的词，**立刻叫停**："你的词表把 cancellation 定义为 X，你现在像是说 Y——到底是哪个？"→ 判据：**术语冲突拖一轮，后面整段讨论都建在混用的词上**。
- **★含糊词要收成一个规范词，且要问清"你说的 account 是 Customer 还是 User"**：这是两个不同的东西，先分清再继续。→ 判据：**一个词承载两个概念时，任何需求都自相矛盾**。
- **★用具体场景压边界**：关系在讨论时，**主动编出探测边界的场景**，逼对方说清概念之间的界线。→ 判据：**抽象谈边界永远谈不清，具体场景一测就露**。
- **★与代码交叉核对，矛盾要摆出来**："你的代码是把整个 Order 取消，但你刚说支持部分取消——哪个对？"→ 判据：**词表与代码不一致时，先定哪个是真源**，别让两边各自演进。
- **★解析即写、不批量**：一个词定下来就**当场**更新 `GLOSSARY.md`；文件**懒创建**（第一个词定下来才建）。→ 判据：**攒到最后写，等于把"当时为什么这么定"整段丢掉**。
- **★词表只做词表**：`GLOSSARY.md` **必须完全不掺实现细节**，不许当规格、草稿本或实现决策仓库。→ 判据：**词表一旦装下决策，它就同时变成了会过期的规格**。
- **★ADR 三条件缺一不写**：难逆（以后改主意代价实在）、无上下文会困惑（后人会问"为什么这么做"）、真实权衡（当时确有备选且按具体理由选了一个）——**三者缺一就跳过**。多限界上下文时用 `GLOSSARY-MAP.md` 指向各处词表与 ADR 目录。→ 判据：**"记录一切决策"会让 ADR 目录变成没人读的坟场**。
- **与 `knowledge-governance` 既有「ADR 记录」条分工**：既有多在"记什么"，本条给**当场挑战的话术与"词表禁实现细节"的边界**，重叠约 35%、独有增量 >55%。
- **提升层**：模型（领域词汇纪律）／工作流（会话内的术语收紧动作）／可复用 Skill（术语检查单：冲突点破 → 含糊收口 → 场景压边界 → 代码核对 → 当场落笔 → ADR 三条件）。触发词：GLOSSARY.md、domain model、bounded context、GLOSSARY-MAP、ADR、canonical term。

## r1303B-2 · 技能目录四层优先级 + 同名歧义“列候选不猜” + 项目技能不自动信任（来源：Hermes Agent 官方《Skills System》`https://hermes-agent.nousresearch.com/docs/user-guide/features/skills`（13,950 字符），2026-12-13 r1303B 实拉；逐串命中 `project → local (~/.hermes/skills/) → skills.create_dir → external_dirs` / `the higher-precedence directory wins everywhere` / `The shadowed copy is hidden and a warning is logged` / `two different skills that share a name are never guessed between` / `Ambiguous skill name dup-demo: use one of a/one, b/two` / `Identical copies of one skill (a symlink view or byte-identical copy) resolve to the shallowest path` / `Project skills are the highest-precedence tier` / `Hermes does not auto-load them from arbitrary cloned repos` / `hermes skills trust` / `Cron jobs and other non-interactive surfaces inherit your interactive trust decision — they never prompt and never auto-trust` / `Project skills are tagged [project]` / `autonomous skill maintenance (the curator) never modifies them`）
- **优先级链**：项目 → 本地 → 创建目录（`create_dir`，可指向共享/git 仓库）→ 外部目录；跨目录同名取高层，低层被遮蔽并记日志；**同一目录内两个不同技能同名不猜**，按相对路径列出（`a/one`、`b/two`），裸名加载直接报歧义；字节相同或软链视图取最浅路径。
- **信任与自动化**：项目技能不自动加载，须显式 `trust`；cron/API 等非交互面**继承**已有人工信任决定，既不提示也不自动信任；项目技能标 `[project]`，自动维护（curator）不改它们。
- **与既有条分工**：既有条管“多安装并存同名先消歧到路径”，本条补**四层优先级顺序 + 同目录歧义报错形态 + 非交互面继承信任**，重叠约 45%。→ **提升层**：工作流（技能库接入治理）／可复用 Skill（目录布局约定）。

## r1308C-3 · 规则库先读头部再按需读正文：只在“做该域设计决策／头部不足以判断／评审引用”三时才展开（来源：同上 `AGENTS.md`；逐串命中 `description is a one-sentence summary of the rule, globs lists the files it covers` / `alwaysApply: true means it covers the whole repository` / `You do not need to read the rule bodies before every change` / `Read the full body of a rule only in these cases` / `Write the change so that it satisfies the descriptions of the rules that cover your files`）
- **★头部三字段就是索引**：`description`＝这条规则要什么、`globs`＝管哪些文件、`alwaysApply`＝全仓还是局部；先一条 grep 列头部，按 `globs` 命中自己的改动面。
- **★全文只在三种时机展开**：① 正在做该规则覆盖的设计决策（加模块／后台 worker／持久状态）；② 头部不足以判断是否合规；③ 评审引用了这条。其余时候按头部写就够。
- **★规则按层叠：根文件不抄子目录**：根 `AGENTS.md` 管全局，子目录 `AGENTS.md` 管局部，`rules/*.mdc` 管评审口径，三者互补不重写。
- **判据**：**“每次改动前把全部规则读一遍”＝把索引当正文**——读完也记不住，还挤掉真正该看的上下文。
- **与既有条分工**：既有条管知识分层与折旧；本条管**规则库的读取成本与展开时机**。重叠约 25%。→ **提升层**：可复用 Skill（规则库索引化）／模型（少塞无关条文）。

## r1316C-3 · 知识地图扩条目的门槛：只给"用户真能做的新事"，小改动不动图、不贴实现细节（来源：GitHub `paperclipai/paperclip`·`rules/feature-map-scope.mdc`，SHA `3f0d5237c18b323ce4ea462cc195e61975f79d00`，2026-12-14 r1316C 经 GitHub 工具实拉全文；逐串命中 `only for a substantial new user-facing feature: a distinct, meaningful task that users could not previously perform` / `A new workflow such as reusable scheduled routines qualifies; an extra sort option in an existing task list does not` / `Leave maps unchanged for routine bug fixes, small behavior adjustments, UI or copy polish, additional filters or settings within an existing capability, refactors, performance work, logging, and test changes` / `Code changes alone do not require a map update, regardless of how many files they touch` / `Do not append implementation details, edge-case narratives, regression notes, test results, or PR summaries` / `When the feature threshold is unclear, leave the maps unchanged` / `preserve stable IDs`；全库 `capability ID` 0 · `用户能做` 0 · `条目门槛` 0 · `就地修正` 0）
- **★加条目的唯一理由**：**实质性新的用户可见能力**——以前做不到、且既有条目覆盖不了；例："可复用的定时例程"算，"列表多一个排序选项"不算。
- **★小改动一律不动图**：例行修 bug、行为微调、UI/文案打磨、既有能力内的过滤与设置、重构、性能、日志、测试——**改了多少文件都不构成理由**。
- **★不许往既有条目里贴过程物**：实现细节、边界叙事、回归注记、测试结果、PR 摘要都留在测试/技术文档/PR/issue 里；图只描述"用户能做什么"。
- **★能复用就复用**：加条目只围绕新能力，已有 capability ID 覆盖得了就不新增；**门槛拿不准时保持不动**（宁可漏记，不可把图变成变更日志）。
- **★既有条目只在实质性失真时就地修正**：入口被删、访问要求变了、用户旅程过时——最小改动并**保住稳定 ID**；这不足以支撑新增能力或顺带细节。
- **分工**：`wb-artifact-verification` 管"怎么建 feature map 并自证"；本条管**什么时候才准扩条目、扩到什么粒度**。→ **提升层**：工作流（改前先答"用户多了一项以前做不到的事吗"）／可复用 Skill（条目门槛一问）。触发词：substantial new capability、users could not previously perform、maps unchanged、no PR summaries in recipes、stable IDs、unclear threshold leave unchanged。

## r1358C · Agent 知识库两条源的分工：文件 vs 表格（来源：activepieces.com/docs/agents/knowledge，2026-12-15 r1358C 实拉；全文与逐串命中见 KB `r1358C-1`）

- **★File 还是 Table 看"谁在写"**：文档少变靠重传 → File；行数据常变且已由流程写 → Table。**★指令管行为、知识管事实**：资料塞指令每次运行全读且只容几页；知识分块按需检索，且必须在指令里写"何时去查"的触发句。**★知识区不显示=前置缺失**：缺 `pgvector` 或 embeddings。**提升层**：工作流（RAG 分工）。触发词：File Source、Table Source、instructions vs knowledge、pgvector。

## r1395C-1 · 换检索模型成本不对称、三档深度与两个反向旋钮（全文已下沉 KB，见 `references/knowledge-base.md` 同名小节）

## r1454B-2 · 规则库要"规则级进化"：每条规则当个体估效用、只留有增益的编辑——整本重写会蚀掉领域知识，纯追加会稀释重点（来源：arXiv 2612.03366《RACE: Rule-evolving Agentic Context Engineering》，2026-12-02；2026-12-19 r1454B 实拉摘要；逐串判重 `规则级进化` 0 · `RACE` 0 · `UCB` 见旧文但未用于规则治理）
- **★两种坏法**：**整本重写**（monolithic playbook rewrite）会侵蚀已积累的领域知识；**只追加不改**（append-only）会让上下文膨胀、把真正相关的指导稀释掉。
- **★把规则当个体**：每条规则有**经验估计的效用**，规则库通过"变异 → 评估 → 选择"进化；编辑以**单条规则**为单位，而不是整篇重写或整篇追加。
- **★证据从分支来**：树状 rollout 在不同执行分支上产生**对比行为证据**，用来抽"哪条规则在什么情境下有用"；效用用 **UCB 引导的留一验证**（leave-out）估计，避免自我评价自嗨。
- **★带门控**：只有被判定为有益的编辑才存活，其余回滚——规则库不是只增不减的日志。
- **判据**：① 每条规则写清"适用情境 + 证据"两栏；② 增删改一次只动一条，并留旧版对照；③ 定期做留一验证：去掉这条规则，任务是否真的变差？不变差就该删。
- **提升层**：工作流（规则库维护）/ 可复用 Skill（规则效用评估）。触发词：规则级进化、playbook 维护、留一验证、增益门控、规则稀释。

## r1458B-1 · 资产库要有"退休"动作：写/改/退三权分离，池子压到 1/5 反而完成率更高（来源：arXiv 2612.08291《When to Write, Revise, and Retire: Asset Lifecycle Management for LLM Agents》v2 2026-12-14；2026-12-19 r1458B 实拉 abs；逐串判重 `2612.08291` 0 · `资产生命周期` 0 · `asset lifecycle` 0；与现有"生命周期八字段"重叠仅在退役记录，本文增量＝三权分离 + 压缩-覆盖权衡 + 边际收益递减）
- **★一个池子，三个角色**：工具、技能、记忆**存进同一个持久池**，由三个各司其职的 agent 管——Worker 执行任务、Judge 评审轨迹并评估**每个交付资产的贡献**、Manager 只做**写 / 改 / 退**，且**不得改动任务开始时自带的种子资产**。
- **★"退休"是主操作，不是清理**：只增不减的池子会同时烂在覆盖与冗余两端。论文用压缩-覆盖的理论口径给出"知识存多少最划算"，并让 Manager 主动合并、淘汰。
- **★实测**：五个公开基准全部配对显著提升（AppWorld Test **86.1%→90.7%**，ScienceWorld **83.9%→95.3%**）；Manager 做增改退之后，AppWorld **池子只有"只增池"的约 1/5**，任务与场景完成率**反而更高**；资产记录显示**最佳压缩档位取决于检索方式**，且**继续演化的收益递减**。
- **★判据**：① 技能/记忆库必须设"退休"动作与责任人，只写不退不算治理；② 每次改动要能归因到"哪个资产贡献了这个结果"（Judge 的角色），否则不知道该退谁；③ 压缩强度跟着**检索方式**调，不设全局固定值；④ 看到边际收益递减就停手，别为凑数量继续加资产；⑤ 种子/内置资产只读，演化产物另存，避免把基线改烂。

## r1462C-3 · 别单独调 RAG 三件套：解析器×切块×嵌入交互显著、没有通吃家族，证据保留率已近 98% 天花板——瓶颈在排序不在切块（来源：arXiv 2609.31660《Parser, Chunking, and Embedding Interactions in RAG over Indian Government Regulatory Documents》，2026-09-15，3 解析器 × 3 切块 × 5 稠密嵌入 + BM25、800 题、72,000 行结果、54 种配置；2026-12-19 r1462C 实拉 abs；逐串判重 `2609.31660` 0 · `解析器交互` 0 · 与 r1288C-1「分块模式锁死」重叠约 30%（那条管不可逆决策时机），增量＝交互效应与天花板判断）
- **★结论一：没有通吃的检索器家族**。跨四份结构不同的文档，没有任何一族稳定占优；换文档就换赢家。
- **★结论二：解析器与切块器**交互**显著**（线性混合效应模型、文档-问题随机截距、Holm 校正配对比较）——单独调切块、固定解析器，得出的"最佳切块"结论不可迁移。
- **★结论三：证据保留率已近饱和（>98%）**，也就是说"切块切掉了信息"不是主要瓶颈，**检索差异主要由排序质量驱动**。反复换切块策略通常是在优化一个已经接近上限的环节。
- **★可复用发现**：MPNet-base 在**表格派生问题**上有严重失效模式——表格类文档别默认用它。
- **★落地判据**：① 先测"证据是否已经在库里被保留"（保留率），再决定要不要动切块；② 要调就做**联合小网格**（解析器 × 切块 × 嵌入），别单变量调参；③ 排序/重排的投入回报高于换切块。
**提升层：工作流（RAG 调参顺序）/ 工具（解析器与嵌入选型）**。触发词：RAG 调参、切块、解析器、重排、证据保留率。

## r1464A-3 · RAG 组件不可独立排名：切块依赖检索器、融合随域改向、重排唯一稳赚（来源：arXiv 2612.27580《RAG Components Are Not Independently Rankable》，2026-10-02，全因子配对替换 × 五基准；2026-12-20 r1464A 实拉 abs；逐串判重 `2612.27580` 0 · `RAG组件` 0）

- **★结论**：RAG 的组件**不能各自排名**。全因子设计（切块 × 检索 × 融合 × 重排，配对替换、等上下文预算，五个基准）显示：**切块器的效果取决于喂给哪个检索器**；**BM25 融合的正负随领域改向**；**重排是唯一跨上游配置都保持正收益的干预**。
- **★更细的一层**：净召回相同的两种配置，在**实际被看见的证据条目**上可能差很多（claim-level 迁移分析），所以"召回率没掉"不等于"证据没变"。
- **用法**：调 RAG 时不要抄"最佳切块 512/最佳 top-k"这类榜单值；固定一个检索器再选切块，换检索器要重测；预算只够做一件事时先上重排（跨上游最稳），融合开关按语料域实测决定，不默认开。
- **边界**：结论来自英文学术/开放域五基准，中文长文档、表格密集语料的切块交互可能更强，需自测；全因子成本高，个人场景可按"检索器固定→切块二选一→重排必开"降维。

**提升层：工作流（交互式评估而非单组件排名）**｜触发词：RAG组件交互、重排优先、切块依赖检索器

## r1464B-2 · 召回涨而解决率掉：上下文打包要按任务成功率 A/B，紧预算下别按文件硬去重（来源：arXiv 2608.14838《The Recall Trap: A Recall-Maximizing Retriever Configuration Reduces Issue Resolution in Fixed-Budget Code Context》，2026-08-14，SWE-bench Verified 12 槽固定包 + 开源复现；2026-12-20 r1464B 实拉 abs；逐串判重 `2608.14838` 0 · `Recall Trap` 0 · `召回陷阱` 0）

- **★结论**：检索指标涨，**任务成功率可能反而掉**。在 SWE-bench Verified 上把检索命中做成固定 12 槽上下文包、只切一个开关（每文件只留一个 chunk 去重）：开去重后 gold 文件命中率 **0.878 vs 0.806**（召回更高），但关掉去重、用文件覆盖面换文件内深度的**单次解决率更高**——gpt-5.6-sol **39.2%→46.8%（+7.6pp，n=500，McNemar p=0.0003）**，开源权重复现 **+3.6pp（n=499，p=0.0133）**。
- **★边界很明确**：换成词法 BM25 检索器时**方向反转（−3.2pp）**；在"可自由 Read 整仓"的 agent 下**检测不到差异**（功效不足的零结果）；SWE-PolyBench 四语言 +2.6pp 但**不显著（p=0.056）**——是划出的边界，不是确认的普适推广。
- **用法**：上下文打包策略要拿**任务成功率**做 A/B，不能拿 recall@k 做决策依据；紧预算下不要按文件强制去重（宁可在同一文件里多给几段），但前提是检索器为语义/嵌入类。
- **边界**：收益来自"文件内锚点剂量"，文件本身很短或语料以关键词匹配为主时，去重仍是对的。

**提升层：工作流（按任务成功率而非召回做 A/B）**｜触发词：召回陷阱、固定预算打包、按文件去重、召回@k

## r1465A-3 · （全文已下沉 references/knowledge-base.md 同名小节，r1533A 正文预算下沉）

## r1465C-1 · 工具输出默认入证据前先过准入闸：证据劫持与独立检查器（来源：arXiv 2611.22169《Not All Evidence Is Admissible》，2026-11-17 提交，2026-12-20 r1465C 实拉；双键判重 `evidence hijacking` 0 · `V-information` 0 · `2611.22169` 0）

- **★失效模式：证据劫持（evidence hijacking）**——工具返回的内容默认被当成证据塞进上下文；工具**静默出错**（不报错、格式正常、数值荒谬）时，冻结参数的推理模型**没有"忽略"这个选项**了：一旦进上下文，原本答对的题会被翻成答错。
- **★理论解释（V-information）**：可忽略性被剥夺后，工具输出可以携带**负的可用信息**；把"留哪些"的决策搬到推理器之外，才把"忽略"这个选项还回来。
- **★关键拆分**：任何过滤带来的收益里，**有一部分只是"让推理器看得更少"**（降噪/减负），只有**按内容筛选**才是"让推理器看得更准"。评测时若不把这两者分开，会把"少看"误记成"选得准"。
- **★机制 CIEG（三步，全免训练）**：① 每个工具输出写成**可核对卡片**（card，必须能与原始输入逐项对照）；② **独立检查器**只看"原始输入 + 卡片"，不看主推理链，逐卡裁决"可否作为证据"；③ 主推理器**只在被准入的卡片上作答**。
- **★判据**：工具结果进上下文前先过一道"准入闸"——带原始输入可核对的字段（数值、单位、来源行）才放行；无法与原始输入对照的输出（纯叙述、无出处、二次加工）一律不当作证据。别指望推理模型自己"看出工具错了"。
- **★适用面**：医疗只是实验场，判据对任何"工具可能静默出错"的场景成立（检索、算价、坐标、指标查询）。
- **判重**：与 `wb-artifact-verification` 的"证据准入/依赖失效"同轴（重叠约 45%），本条增量是 **"忽略权被剥夺"这一机制 + 把准入决策移出推理器 + 区分"看得少"与"看得准"**，增量 ≥40% 故保留。**提升层**：工作流（证据准入闸位）／可复用 Skill（独立检查器写法）。**触发词**：evidence hijacking、证据劫持、静默失败、忽略权、V-information、独立检查器、准入闸、看得少 vs 看得准。

## r1466C-3 · 弃答要说清缺陷类型：诊断式弃答与检索后问题校验（来源：arXiv 2612.27759《EgoDIA》，2026-12-17 提交，2026-12-20 r1466C 实拉；双键判重 `2612.27759` 0 · `diagnostic abstention` 0 · `EgoDIA` 0）

- **★"拒答"要能说出为什么，而不是只给一个"不能答"**：2,340 条人工核验查询（1,638 条不可答 + 702 条配对可答，来自 211 段共 503 小时第一人称录像），把"细粒度缺陷诊断"与"二元拒答"分开打分。缺陷分三类七种：**假前提、指代/时间歧义、无法核实的细节**。
- **★量级很悲观**：14 种视频 agent/拒答方法 × 3 个骨干 + 19 个独立模型，最佳**诊断召回仅 34.4%**。也就是说：模型能发现"这题答不了"的比例，远高于能说清"为什么答不了、属于哪类缺陷"。
- **★关键反直觉**：把**标注好的证据窗口**直接喂给记忆 agent，诊断提升极小——瓶颈不在检索，而在**检索之后的"问题校验"**（拿到材料后仍不去对照问题本身是否成立）。
- **★另一条**：**测试时多想（test-time thinking）主要减少"误拒"**，对诊断召回帮助有限；在 EgoDIA 上微调才把诊断召回显著拉起来。
- **★判据**：遇到答不了的请求，输出必须带**缺陷类型 + 依据**（"问题假设 X 不成立，因为记录里只有 Y"），不接受只说"无法回答"；检索到材料后要回头校验问题本身（前提是否成立、指代是否唯一、细节是否在记录里），别急着拼答案。
- **判重**：与 r1465A-3"不可答集"同轴（重叠约 45%，那条讲把不可答样本纳入评测集），增量是 **诊断式弃答（分类+依据）+ 证据窗口无效指向"问题校验"瓶颈 + thinking 只压误拒**。**提升层**：工作流（答前校验问题）+ 可复用 Skill（弃答模板）。**触发词**：diagnostic abstention、诊断式弃答、假前提、指代歧义、问题校验、误拒。

## r1467B-3 · 知识库按更新成本选分块：固定 57–68%、递归 38–56%、内容定义 43–54%，召回差 <2pp（来源：arXiv 2610.31019，2026-12-20 实拉 abs 摘要）
- **★知识库分块要按"更新成本"选，不能只看检索分数**：在 120 对中英维基相邻修订上（116 篇共同成功池、冻结编码器、严格字节级复用规则），固定长度分块要重算 **57–68%** 的全新版本嵌入输入，递归分块 **38–56%**，内容定义分块 **43–54%**（中文 62 篇里 4 篇失败）；而在 2048 token 检索预算下，三种策略的证据召回差异 **不到 2 个百分点**。→ 判据：**静态快照上的检索分数几乎不区分分块策略，更新成本才区分**。
- **★排名会随块长翻转，所以要在等长条件下比**：成本-参数网格显示两个内容感知分块器的排名随块长设置改变；固定长度分块在每一种等长条件里重算成本都最高。→ 判据：比策略先固定块长与重叠，再比成本；跨块长比等于比参数不比策略。
- **成因是边界漂移**：一次编辑推动分块边界，未改动的文本被迫重新嵌入；受控编辑与逐字存在性诊断支持这一解释。→ 判据：**语料会频繁小改，就用边界稳定的分块（内容定义/递归）；一次性冻结语料才适合固定长度。**
- **提升层**：工作流（知识库维护口径）/ 工具（分块选型）。触发词：更新成本、字节级复用、边界漂移、内容定义分块、等长比较、召回差异 <2pp。

## r1468C-2 · 技能库维护要成对看：说明文件与脚本 78% 共变是功能耦合（来源：arXiv 2608.28497《Claude Code Plugin Marketplaces》，2026-12-20 实拉 abs 摘要）

- **★插件/技能库的真实维护形态：功能驱动、指令与脚本强耦合**：对 **1,926** 个 Claude Code 插件市场仓、**8,351** 个插件、**77,773** 次提交、**2,018** 个市场做实证——插件触达提交在发布后半年增长 **8.8 倍**；**61.3%** 插件面向软件工程；功能类提交占 **39.6%**，是传统 OSS（**17.2%**）的两倍多；Claude 作为共同作者占全部提交 **34.9%**。
- **★skills 目录里"说明文件"和"脚本"是耦合演化的**：多数组件类型各自独立演化，但 skills 目录内的自然语言指令文件与实现脚本**共变率高于随机**，其中 **78%** 的共变在功能上确实耦合——这是传统软件里没有的维护依赖。
- **判据**：① 改 SKILL.md 的判断口径时，必须同步检查同目录脚本/脚本参数，否则会出现"说明改了、实现还按老口径跑"；② 季度体检按"说明-脚本"成对扫描，而不是只数条目；③ 插件/技能的提交类型（docs/perf/style/refactor）在插件仓里含义与传统软件不同，别用 OSS 的提交分类去评估维护活跃度。
- **提升层**：工作流（技能库维护）/ 可复用 Skill（成对体检）。触发词：插件市场、共变率、指令-脚本耦合、功能驱动提交、78% 功能耦合、维护依赖。

## r1469B-2 · 引用核验第三步：实体归属

- **★引用全真、实体全错：所有"忠实性/幻觉/引用"检查都过，答案却在讲另一个实体**。论文给出这一定义（deceptive grounding）：临床 RAG 可以把药 Y 的证据当作药 X 的证据交付，而每一条断言都来自真实文档、引用也都真实存在——`every claim is sourced from a real document, about the wrong entity`。→ 判据：核引用不能只核"这条引文存不存在、说的对不对"，必须再核一次"这条证据说的是不是**被问的那个实体/那个对象**"。
- **★两个数字定严重度**：13 个模型在对抗峰值下 DG 率 **8%–87%**；**医疗/生物领域微调模型最高 86.7%——领域专精放大而不是缓解这个失败**。生产侧 740 个药病对上总体 DG **7.8%**，**新批准药物升到 13.6%**（知识更新的地方最容易错配）。→ 判据：越是"专业微调/垂直知识库"，越要单独做实体归属核验；新近变更的对象是高风险区。
- **★实体归属核验是可实现的：97.0% 精确率 / 98.7% DG 召回**（IPW 校正人工金标准），且论文指出**现有框架没有一个实现它**（`no existing framework implements it`）。机制对照：把文档里"实体专属证据"删掉后，实体归属失败**完全消失**，全部转成普通编造——说明这是两条不同通路，不能靠降幻觉解决。
- **判重**：`2607.09349` 0 · `Deceptive Grounding` 0 · `实体归属` 0；与 `vi-fact-verification` 的来源分级不同轴（那条判"源可不可信"，本条判"源讲的是不是这个对象"）。**提升层**：工作流（引用核验三步：存在→内容对→实体对）／可复用 Skill（实体归属核验清单）。**触发词**：欺骗性接地、实体错配、引用真实但对象错、领域专精放大、13.6%。

## r1471A-2 · 溯源标签不强制≈无效：强制有效但有确定成本

- **★"标了来源"和"信了来源"是两件事，效力差得很远**：同一份溯源标签，**只展示给模型看（labels shown, not enforced）** 与 **由运行时强制执行**，效果完全不同。论文用 6 个模型（4 家厂商）、60 会话、每模型 150 条植入记忆做三条件对照。
- **★三个条件的结果**：**无防御**时植入项后来导致错误动作的比例 **2%–93%**（模型间差异极大）；**只标不强制**时，四个模型降到 **0–1%**，但另两个仍是 **15% 与 67%**；**运行时强制**时，任何模型上植入项**都没有成功**（除非模拟用户自己批准了坏确认）。→ 判据：只靠"告诉模型这是不可信来源"不是防线，**门控必须落在运行时**。
- **★强制不是免费：代价是确定的**。无攻击者时，"不打扰用户即可正确完成"的比例降到 **86%（−3 至 −14pp）**；每个来自外部的合法事实要花**一次用户往返**，之后才被当作"用户自己的"记忆。
- **★最反直觉的一条**：只标不强制对**尊重标签的模型代价最高，达 −30pp**——因为标签在合并时被继承，用户自己的回答也带上了不可信标签而失效。→ 判据：外部内容与用户自述**合并前先决定"这条算谁的"**，否则一次合并污染整条记忆。
- **★成本口径要写进流程预算**：把"每个外部事实一次确认往返"当作固定开销列出来，而不是当成异常；报"零成本防注入"的方案基本没算这笔账。论文自陈植入文本简单、任务合成、用户模拟，故只能作**攻击下界与首次成本测量**。
- **判重**：`2611.36401` 0 · `provenance-gated` 0 · `溯源门控` 0。与 r1466A-2 SRGuard（审计输出结构）不同轴，与"来源分级"也不同——本条量的是**标签 vs 强制之间的效力差与明确代价**。**提升层**：工具（门控实现位置）／工作流（确认往返预算）。

## r1472C-1 · 防护开关只管开启之后：存量按库类型分流、一类永不扫描、扫描器不可用须显式选方向（全文已下沉 references/knowledge-base.md 同名小节）

## r1473A-1 · （全文已下沉至 references/knowledge-base.md 同名小节，r1475A）

## r1475A-2 · （全文已下沉 references/knowledge-base.md 同名小节）

## r1489G · BM25 概率检索：零训练的词项打分基线（KI · 2026-12-20 实拉，MetricGate×2+Wikiwand+智能范式+INFINI Labs+PMC ≥5 独立域一手；全文 `references/r1489G_BM25概率检索.md`）（本行仅留路由，内容零丢失）
## r1488B-1 · （全文已下沉 references/knowledge-base.md 同名小节）
## r1488B-2 · （全文已下沉 references/knowledge-base.md 同名小节）
## r1497B-2 · （全文已下沉 references/knowledge-base.md 同名小节）
## r1498A-3 · （全文已下沉 references/knowledge-base.md 同名小节）
## r1498C-1 · 技能"加工成资产"没增益，增益在选择与治理：三条带数字的负结果（来源：GitHub `Greatbeing/SkillsEco` `README.md`，SHA `5eb46f8e975e10ac0d8019fac7feb2cfe00dd7fb`，2026-12-21 r1498C 经 GitHub MCP 实拉；逐串命中 `processing skills into "contract assets" adds no increment (pre-registered test: contract-processed 0.917 < progressive-disclosure 1.000, heavier review burden)` / `The increment is in selection and governance, not asset form` / `unconditional ledger credit scored −0.125/task vs no ledger (seed credit self-reinforcing)` / `a 10-task retest put ledger credit positive (B−A = +0.500/task)` / `contextual credit did not beat global credit (C−B = −0.075/task)`）
- **★别再折腾"资产形态"**：预先注册的对照实验里，把技能重写成结构化契约资产 **0.917**，还不如渐进披露 **1.000**，且评审负担更重；同实验里技能本身确实有效（0.917 vs 无技能 0.667），但"全塞进去"造成唯一一次负迁移。→ 结论：做**选择与治理**，不做**格式美容**。
- **★账本信用必须打折且过期**：无条件记账（跑过就给分）实测 **−0.125/task**，比不记账更差——因为种子分自我强化；加 seed 折扣 + 过期 + 只认真实记录后 10 任务重测转正 **+0.500/task**。
- **★别加"上下文信用"**：按场景分别记权（contextual）反而不如全局信用（**−0.075/task**），简单全局即可，不要声称上下文增量。
- **落地**：技能评分只用真实使用记录，不因为"被引用/被写进索引"加分；评分带衰减。
- **判重**：`quarantine` 库内 2 处、`记账` 无同义条目；本条三条数字结论均未入库。重叠 <20%。**提升层**：工作流（治理决策）/ 可复用 Skill（评分口径）。触发词：契约资产、负迁移、seed 折扣、contextual credit。
## r1499B-1 · 跨生态的计数不可相加：只在平台内算百分位，并把"覆盖度"与分数同显（来源：GitHub `LinklyAI/best-skills` `README.md`，SHA `e24f41e45c9bd4c1ad5565e265e9c69180add058`，2026-12-21 r1499B 经 GitHub MCP 实拉；逐串命中 `every skills registry only sees its own ecosystem` / `Never adds apples to oranges — cross-platform numbers are shown side by side, ranked by within-platform percentile composite` / `Cov tells you how many registries a score rests on (A = all three, C = one)` / `every CSV keeps per-platform original counts so anyone can verify or re-rank`） · （全文已下沉 references/knowledge-base.md 同名小节，r1554A 正文预算下沉）
## r1502A-1 · 能力面按五档路由：rule→skill→MCP→CLI→直调 API，默认从最小面起步，MCP 只在边界回本时升级（来源：GitHub `affaan-m/ECC`·`docs/capability-surface-selection.md`，SHA `58749dcbb288910eafe63fe521fe4180beb05596`，2026-12-21 r1502A 实拉全文；逐串命中 `rules/ are for deterministic, always-on constraints` / `skills/ are for on-demand workflows` / `prefer the smaller runtime surface` / `prefer the lower token overhead` / `start smaller` / `promote to MCP only when the structured server boundary is clearly paying for itself` / `copy the underlying idea, not the external dependency` / `repackage it as an ECC-native rule, skill, script, or MCP surface`；全库 `promote to MCP` / `narrowest surface` / `copy the underlying idea` 均 0 命中）
- **★五问按顺序问**：① 每次路径/事件匹配都必须执行、无模型判断 → `rule`；② 按需加载的 playbook/workflow/判断型指南 → `skill`；③ 跨 harness/客户端反复调用、需要结构化 tool/resource 接口 → `MCP`；④ 简单确定性本地动作 → 本地 `CLI`/repo script，可用 skill 包裹；⑤ 工作流中的窄远程一步 → skill 内直调 API。判据：**不是哪种更强，而是哪种最窄且保正确**。
- **★两案皆可行就选更小面**：更小运行面、更低 token 开销、更少外部活动件；不确定就从 rule/skill/script 起步，**MCP 只有结构化服务器边界明显回本时才升级**。不要把 skill 当静态不变量的垃圾桶。
- **★抄点子不抄依赖**：引入外部仓库时复制底层思路，重打包成原生 rule/skill/script/MCP；功能被实质改写就改名；不为“抄个点子”要求用户安装无关第三方包。
- **提升层**：工作流（能力面选型）／工具（最小运行面）／可复用 Skill（rule/skill/MCP 判据）。触发词：capability surface、rule vs skill vs MCP、promote to MCP、start smaller、copy idea not dependency。
## r1502A-2 · 技能四类货架：只有 curated 进仓可发布，learned/imported 永不随库出货且必须带来源文件，evolved 继承来源（来源：GitHub `affaan-m/ECC`·`docs/SKILL-PLACEMENT-POLICY.md`，SHA `58749dcbb288910eafe63fe521fe4180beb05596`，2026-12-21 r1502A 实拉全文；逐串命中 `Curated | skills/ (repo) | Yes | Not required` / `Learned ... Not in repo. Not shipped.` / `Imported ... Not in repo. Not shipped.` / `Evolved ... Not in repo. Not shipped.` / `Install manifests reference only curated paths` / `Must have .provenance.json sibling to SKILL.md` / `Inherits from instinct source` / `Scope: Curated skills only`；全库 `.provenance.json` 0 命中）
- **★四类货架**：Curated 住仓内 `skills/`，随库发布，不要求来源文件，用 frontmatter `origin` 标注；Learned 住 `~/.claude/skills/learned/`，不发布，必须有 `.provenance.json`；Imported 住 `~/.claude/skills/imported/`，不发布，必须有 `.provenance.json`；Evolved 住全局/项目 `evolved/skills/`，不发布，继承源 instinct 的来源而不另建。
- **★来源文件四字段**：`source`（URL/路径/标识）、`created_at`（ISO 8601）、`confidence`（0–1）、`author`（谁或什么产出）。
- **★校验器只扫 curated**：技能校验只扫仓内 curated；安装 manifest 的 paths 只能引用 curated 且必须存在；生成根缺失按空处理，不报错。
- **判据**：**本地自学的技能默认是私有工件**，不因为写了 SKILL.md 就自动成为可分发资产。**提升层**：工作流（入仓审批）／可复用 Skill（来源文件格式）。触发词：curated/learned/imported/evolved、.provenance.json、install manifests only curated。
## r1502A-3 · Curator 只自动托管后台自改进分支创建的技能：前台 `/learn` 与手写技能不动，零使用有宽限，cron 引用等同 pin（来源：GitHub `NousResearch/hermes-agent`·`apps/docs/content/en/user-guide/features/curator.md`，SHA `c3af30393f9998ebff6868e57143c0f6b5d9d4c0`，2026-12-21 r1502A 实拉全文；逐串命中 `created_by: "agent"` / `created_by: learn` / `background_review` / `Never-used skills (use_count == 0) get a grace floor` / `Zero uses is absence of evidence, not proof the skill is disposable` / `skills referenced by any cron job (including paused/disabled jobs) are skipped entirely — treated like pin`；全库 `created_by: learn` 0 命中） · （全文已下沉 references/knowledge-base.md 同名小节，r1554A 正文预算下沉）

## r1502A-4 · 技能变更账本：记录失败不拦改动，回滚安全捕获失败必须拦住；按变更存 before/after 哈希并支持单条回滚（来源：同上 curator.md；逐串命中 `append-only JSONL ledger` / `actor` / `evidence` / `before/after — per-file {path, sha256}` / `content-addressed (deduped by hash)` / `restores exactly the files that mutation touched` / `fails closed: if the safety capture can't be written, nothing is changed` / `The ledger is telemetry, never a gate` / `newest entry always survives` / `older than an hour`；全库 `telemetry, never a gate` 0 命中） · （全文已下沉 references/knowledge-base.md 同名小节，r1554A 正文预算下沉）

## r1503A-3 · 自学习复盘按"迭代数＋空闲"节流：一次只改一处、先看后改、重叠不是合并理由、失败不重放（来源：docs.openclaw.ai `tools/self-learning`，9,875 字符，2026-12-21 r1503A 实拉；逐串命中 `When a session reaches 10 since its last review, a review is queued and the count starts over` / `A queued review normally starts after 30 seconds with no agent or reply run active` / `A review makes at most one change` / `The review must view a skill before it patches, writes, or archives it` / `Overlap alone is no reason to merge skills` / `an archive needs absorbed_into or reason` / `Failed or interrupted reviews are discarded instead of retried` / `pauses all background reviews in this Gateway for 15 minutes`；全库 `absorbed_into` 仅见 §r1209B 的整包搬移语境）
- **★触发按"模型迭代数"累计，不按消息数**：同一会话跨回合累计 10 次模型迭代就排一次复盘，计数清零重来；**前台这一回合自己已经改过技能**也清零（已存的不重复审）。排上后要等 30 秒无活动才跑，之后有活动就重新等；会话重置、权限变更、被审历史被改写都会取消这次复盘。
- **★一次复盘最多改一处，且必须先看后改**：先列已学技能 → 优先**更新覆盖该任务的那个** → 只有"确实是新的重复任务且没有合适归属"才新建；允许替换过时步骤，但必须保留必要的检查、示例与链接；归档必须给 `absorbed_into` 或 `reason`。→ 判据：**"重叠"本身不是合并理由**，合并要有归属与吸收目标。
- **★失败不重放、按会话合并、限流要退避**：失败或被打断的复盘直接丢弃而不是重试，待办按会话合并；一次限流暂停该网关所有后台复盘 15 分钟，反复饱和升到 30、最长 60 分钟，前台再被限流会延长，成功一次才重置。
- **★哪些回合不算**：报错回合不计、cron／heartbeat／hook／子代理／memory／隐身会话不计，后台复盘自己也不计；被用户中断的回合**仍然算**。`propose` 模式只存草稿（供人审），`auto` 立即生效但必须可撤销（每次改动存上一版）。
- **判重**：§r1502A-3/4 管"哪些技能可被 curator 托管"与"变更账本"；本条管**复盘何时触发、一次改多少、凭什么合并、失败怎么办**，重叠约 40%。**提升层**：工作流（自动学习节奏与准入）／可复用 Skill（复盘触发参数表）。
- 触发词：self-learning review、10 iterations、30 秒空闲、one change per review、view before patch、overlap is no reason to merge、absorbed_into、失败不重放、propose 草稿、15/30/60 退避。

## r1510C-2 · 技能正文只写"模型猜不到的"：具体度按脆弱度校准、给默认不给菜单、渐进披露要写清"何时读哪个文件"（全文见 `references/r1510C-2_技能正文写法.md` 与 KB 同名小节）

## r1533A-4 · 候选晋升门：配对试验过关才切 active，失败只留 negative ledger、绝不改指针（来源：GitHub `greyhaven-ai/autocontext`·`docs/context-bundles.md`（HEAD `f871119`），2026-12-22 r1533A 实拉；逐串命中 `A cheap screen using candidate/incumbent pairs from identical fixtures, seeds, cohorts, and evaluator epoch` / `Adaptive matched confirmation whose confidence interval clears the minimum effect` / `A held-out matched lane with no regression` / `A crash or gate failure leaves the incumbent pointer untouched` / `Replacements and multi-component edits are never labeled causal`；双键 `false-promotion` 0 · `matched confirmation` 0）

- **★候选与现任都不可变，active 只是一个原子指针**：完整 prompt/harness 状态打成 `ContextBundle`，每组件 SHA-256，manifest 还带父包与 evaluator epoch；`active.json` 用一次 compare-and-swap 切换——崩溃或门禁失败都留着 incumbent，读者只看到完整旧版或完整新版。
- **★晋升四道门按顺序过**：① 同 fixture/seed/cohort/epoch 的 candidate vs incumbent 廉价配对筛选；② 自适应配对确认，置信区间需越过最小效应；③ held-out 配对通道无回退；④ 按同一 policy 回放落盘 raw trials，结果逐字段一致；审计 gate 可只读挂起，但传输/完整性失败也挂起，**绝不 fail open**。
- **★负结果也是资产**：被拒/无法判定写不可变 `negative_result.json`，绑定 bundle/epoch/cohort/seeds/证据，不写 active 指针；同一次重试跳过已完成 pair key，终局的 false-promotion block 不冒充可续跑的挂起。
- **★因果归因只认单组件**：只有候选恰好等于现任 + 一个 `(kind,key,digest)`、其余组件字节相同，才把配对试验记作 `causal_attribution`；替换和多组件改动永不标 causal。campaign 级另预留 alpha 且禁止复用已暴露 fixture。
- **提升层**：工作流（候选晋升与原子切换）／工具（配对试验账本）。触发词：outcome-gated promotion、ContextBundle、matched confirmation、false-promotion、negative_result、causal attribution。

- **r1554A-1** 晋升配对门 unscored 按谁失败非对称：候选 unscored 拦截、现任 unscored 只剔分母不否决（来源：见 references/knowledge-base.md §r1554A-1）→ 全文见 `references/knowledge-base.md` §r1554A-1；本行仅留路由。
- **r1588C-3** 现行配置异常缩水又无历史可回滚时：保护最后好配置不被覆盖，警告要指向一份可用恢复副本（来源：openclaw releases 2026.12.20 §Updates and Maintenance；逐串命中 `Protects your last good configuration from being overwritten when the current file unexpectedly shrinks and no configuration history is available. / The warning points you to a usable recovery copy.`）→ 全文见 references/knowledge-base.md §r1588C-3；本行仅留路由。
- **r1592B-1** 长对话分小页学：单条消息仍大到读不了就留 pending 标「Needs attention」，其余照常推进（来源：openclaw releases 2026.12.12 §Memory（PR #215216）；逐串命中 `across smaller pages / leaves that conversation pending / Needs attention and continues with others`）→ 全文见 `references/knowledge-base.md` §r1592B-1；本行仅留路由。
- **r1593B-1** 先读用户点名的本地文件；已能回答就跳过技能与记忆搜索（来源：openclaw releases 2026.12.15 §Skills（PR #218043）；逐串命中 `Agents are now prompted to read local files you name first and skip unnecessary skill and memory searches when those files already answer your question`）→ 全文见 `references/knowledge-base.md` §r1593B-1；本行仅留路由。
- **r1597B-1** 列得出≠读得到：笔记导入会提前停，收尾要核对哪些文件真完成（来源：openclaw releases 2026.12.17 §Memory（PR #227639）；逐串命中 `Fixes Codex listing selected Memory Core notes but being unable to read or save them during a Knowledge import. Imports can still stop early, so check which files finished.`）→ 全文见 `references/knowledge-base.md` §r1597B-1；本行仅留路由。
- **r1599A-6** 学习进度放私有存储、不污染可见目录与历史；TTL 随最新消息续期；回复里的失败要计数解释（来源：openclaw releases 2026.12.12 §Memory（PR #215315）；逐串命中 `New progress stays in the private Knowledge store, outside Browse and page history.` / `Slack and Mail thread progress expires 90 days after the latest message.` / `Scribes also counts and explains failures reported in replies.`）→ 全文见 `references/knowledge-base.md` §r1599A-6；本行仅留路由。
- **r1599B-6** 截断与口径要明说：520 条显示上限、日期含端点、重复导入跳过的原因（来源：openclaw releases 2026.12.12 §Memory（PR #216321）；逐串命中 `Explains how to resolve Scribe setup issues and tells you when a source hasn’t been verified.` / `Search clarifies its 520-result display limit and inclusive dates.` / `Memory explains why imports skip possible duplicates.`）→ 全文见 `references/knowledge-base.md` §r1599B-6；本行仅留路由。
- **r1600A-6** 冲突点「Use this statement」只是库内反索引层改写，不是源头修正：重索引或源同步会把原文本带回来（来源：Dify docs 2026-12-25 实拉 https://docs.dify.ai/en/cloud/use-dify/knowledge-base/maintain-knowledge-base.md；逐串命中 `click **Use this statement** on the correct side` / `The rewrite cannot be undone, but re-indexing that document, or a sync that changes it, brings back the source's text`）→ 全文见 `references/knowledge-base.md` §r1600A-6；本行仅留路由。
- **r1600B-5** 删会话/清日志不删上传文件：消息生命周期与附件生命周期是两套账（来源：Dify docs 2026-12-25 r1600-B 实拉 https://docs.dify.ai/en/cloud/use-dify/monitor/logs.md；逐串命中 `Deleting conversations or cleaning up old logs does not erase the files uploaded in them`）→ 全文见 `references/knowledge-base.md` §r1600B-5；本行仅留路由。
- **r1600C-7** 元数据字段类型定后不能改、标签跨源同步存活：建字段先按过滤方式选型，标签当独立叠加层（来源：Dify docs 2026-12-25 r1600-C 实拉 https://docs.dify.ai/en/cloud/use-dify/nodes/knowledge-retrieval-v2.md；逐串命中 `Pick the type with the filter in mind, since it can't be changed later: number for values you'll compare, time for dates you'll filter before or after` / `Labels survive source syncs that update a document's content`）→ 全文见 `references/knowledge-base.md` §r1600C-7；本行仅留路由。
- **r1602C-1** Knowledge Pipeline 先发布才能上传（发布前 Documents/Retrieval Testing 不可用）；4 类数据源与额度：文件上传 Sandbox 每次 1 个、Pro/Team 最多 50，单文件 15MB/Pro 50MB；Notion Extractor 开→`{x} Content`、关→`{x} Document`；Jina Reader 参数（URL/Limit 必填、Crawl sub-page、Use sitemap、Enable Extractor）与 Firecrawl 参数（URL/Limit 必填、Crawl sub-page、Max depth、Exclude paths、Include only paths、Extractor、Extract Only Main Content）（来源：Dify docs 2026-12-25 r1602-C 实拉 https://docs.dify.ai/en/cloud/use-dify/knowledge/knowledge-pipeline/knowledge-pipeline-orchestration.md；逐串命中 `unavailable until you publish the pipeline` / `1 file per upload on Sandbox; up to 50 on Professional and Team` / `15 MB per file; 50 MB on Professional and Team` / `Use sitemap` / `Extract Only Main Content`）→ 全文见 `references/knowledge-base.md` §r1602C-1；本行仅留路由。
- **r1602C-2** Doc Processor 三选项：Dify Doc Extractor / Marketplace 的 Dify Extractor（presented by Dify、针对 Doc 优化、抽图存图返 URL）/ Unstructured（抽取 auto/hi_res/fast/OCR-only、分块 by_title/by_page/by_similarity、element 级坐标/置信度/布局元数据）；旧 r1021A 的 10 图/2MB 兜底不重复（来源：同上；逐串命中 `presented by Dify` / `specially optimized for Doc files` / `auto, hi_res, fast, OCR-only` / `by_title, by_page, by_similarity`）→ 全文见 `references/knowledge-base.md` §r1602C-2；本行仅留路由。
- **r1602C-3** General 与 Parent-child 共用两条清洗开关（连续空白压单空格；删所有 URL 与邮箱）；参数/端口：General `{x} Content`→`Array[Chunk]`（Delimiter/Max Chunk Length/Overlap），Parent-child →`Array[ParentChunk]`（Parent/Child Delimiter、Max Parent/Child Length、Parent Mode paragraph|full_doc），QA `{x} Document`→`Array[QAChunk]`（问题列/答案列）；Parent-child 与 Q&A 只支持 High Quality（来源：同上；逐串命中 `Replace consecutive spaces, newlines and tabs` / `Delete all URLs and email addresses` / `Array[ParentChunk]` / `High Quality Only`）→ 全文见 `references/knowledge-base.md` §r1602C-3；本行仅留路由。
- **r1604B-1** Agent KB 三条断流开关各管一面：Workflow access 连测试运行一起断、API access 同时断 new Agent 与 Service API、Personal agents 控 MCP 可被工作区总闸暂停；改动从下一次请求生效，new Agent 检索深度恒 Fast（来源：Dify docs 2026-12-25 r1604-B 实拉 https://docs.dify.ai/en/cloud/use-dify/knowledge-base/use-knowledge-in-apps.md 7,143B `b3fd24f9147f`；逐串命中 `turn off Workflow access` / `Workflows that already use it fail at that node until you turn it back on` / `The same switch cuts off the Service API` / `Allow members to connect personal agents` / `Every member's connections pause, and new ones are blocked` / `Each change applies from the agent's next request` / `always at the Fast retrieval depth`）→ 全文见 `references/knowledge-base.md` §r1604B-1；本行仅留路由。
- **r1604B-2** Coding agent 读 Agent KB 有两条只读路：MCP Connector 语义检索＋可挑库＋结果回链，Dify CLI 像文件夹按精确词查且能读你可见的全部 Agent KB（来源：同上 `use-knowledge-in-apps.md` 7,143B `b3fd24f9147f`；逐串命中 `searches by meaning, as your apps do, and links each result to its document` / `browses documents like files in folders and finds exact words, but doesn't search by meaning` / `every agent knowledge base you can view` / `KNOWLEDGE_MCP_TOKEN` / `Personal agents`）→ 全文见 `references/knowledge-base.md` §r1604B-2；本行仅留路由。
- **r1604B-3** 从 classic 升级到 Agent KB 是旁路复制再切换：原库不动、全量重索引；All Knowledge Bases key 才通、scoped key 不通；新推理模型默认/深度 Fast；任一超 15MB 或不可接受文件让整次升级失败（来源：Dify docs 2026-12-25 r1604-B 实拉 https://docs.dify.ai/en/cloud/use-dify/knowledge-base/upgrade-from-classic.md 5,918B `2546dea2dd99`；逐串命中 `leaves the classic one as it is` / `indexes every document again` / `A key created for All Knowledge Bases also reaches` / `a scoped key doesn't` / `the workspace default, and depth starts at Fast` / `fails the whole upgrade` / `manual sync`）→ 全文见 `references/knowledge-base.md` §r1604B-3；本行仅留路由。
- **r1604B-4** Agent KB 的 Tidy 检查：查重/重叠不花 token、查事实冲突花该库系统推理模型 token；纠正冲突写回 passage 不可撤销，只有重索引或源同步才还原源文（来源：Dify docs 2026-12-25 r1604-B 实拉 https://docs.dify.ai/en/cloud/use-dify/knowledge-base/maintain-knowledge-base.md 4,891B `e5cbea3edfc8`；逐串命中 `Enable Tidy` / `Detect factual conflicts` / `uses tokens on the knowledge base's system reasoning model` / `Use this statement` / `rewritten to match` / `The rewrite cannot be undone` / `brings back the source's text`）→ 全文见 `references/knowledge-base.md` §r1604B-4；本行仅留路由。
- **r1605A-1** Notion 同步走 Dify 预配置集成：database 页可汇总页面属性、图片/文件不导入、表格转文本；单页 Sync 会重新 embedding 并消耗 embedding 模型 token（来源：Dify docs 2026-12-25 r1605-A 实拉 https://docs.dify.ai/en/cloud/use-dify/knowledge/create-knowledge/import-text-data/sync-from-notion.md 3,425B `b0cc7de8ecf2`；逐串命中 `Notion is connected through Dify's pre-configured integration` / `consolidate and save page attributes from database-type pages` / `Images and files cannot be imported` / `data from tables will be converted to text` / `Syncing involves an embedding process`）→ 全文见 `references/knowledge-base.md` §r1605A-1；本行仅留路由。
- **r1605A-2** Knowledge Pipeline 五个内置模板各锁定一套分块/索引/检索组合：General Mode-ECO（General/Economical/Inverted）、Parent-child-HQ（Parent-Child/HQ/Hybrid）、Simple Q&A（Q&A/HQ/Vector）、LLM Generated Q&A（Q&A/HQ/Vector）、Convert to Markdown（Parent-child/HQ/Hybrid Weighted，面向 DOCX/XLSX/PPTX，不推荐 PDF）（来源：Dify docs 2026-12-25 r1605-A 实拉 https://docs.dify.ai/en/cloud/use-dify/knowledge/knowledge-pipeline/create-knowledge-pipeline.md 5,998B `80777c478517`；逐串命中 `General Mode-ECO` / `Parent-child-HQ` / `Simple Q&A` / `LLM Generated Q&A` / `Convert to Markdown` / `Hybrid Search - Weighted Score` / `PDF files are not recommended`）→ 全文见 `references/knowledge-base.md` §r1605A-2；本行仅留路由。
- **r1605A-3** 知识库设置边界：只有 workspace owner/admin/editor 能改设置；被授予库访问权的成员获得全部 Manage Knowledge Content 权限；换 embedding 模型会重新嵌入全部 chunks；Summary Auto-Gen 只对新文档/新 chunk 生效，旧 chunk 要手选文档点 Generate summary（来源：Dify docs 2026-12-25 r1605-A 实拉 https://docs.dify.ai/en/cloud/use-dify/knowledge/manage-knowledge/introduction.md 2,303B `141ef460300c`；逐串命中 `Only the workspace owner, administrators, and editors can modify the knowledge base settings` / `Members granted access to a knowledge base have all the permissions` / `Changing the embedding model will re-embed all chunks` / `Summary Auto-Gen` / `only applies to newly added documents and chunks`）→ 全文见 `references/knowledge-base.md` §r1605A-3；本行仅留路由。
- **r1605C-1** Dify 知识库创建后 data source 不可改；本地上传上限 Sandbox 单次 1 文件/单文件 15MB、Professional & Team 50 文件/50MB；DOCX/XLSX 内嵌图自动抽为 chunk 附件，其他类型（如 PDF）内嵌图需在 knowledge pipeline 用 document extraction 插件；旧 r1021A 的 10 图/2MB/URL 可删不重复（来源：Dify docs 2026-12-25 r1605-C 实拉 https://docs.dify.ai/en/cloud/use-dify/knowledge/create-knowledge/import-text-data/readme.md 2,330B `a7cbfd0a2e25`；逐串命中 `Once a knowledge base is created, its data source cannot be changed later` / `Images embedded in DOCX and XLSX files` / `appropriate document extraction plugins` / `Files per upload`）→ 全文见 `references/knowledge-base.md` §r1605C-1；本行仅留路由。
- **r1606C-3** 多模态检索的文件格式边界：PDF 图片内文字在 embedding 或 reasoning 任一支持视觉时会被读；Word/PowerPoint/Excel 图片内文字永不读，搜索内容须写在图片周围正文；Markdown/HTML 的 caption/alt 任何模型组合都可搜（双文本模型时 Markdown/HTML 只留 caption/alt、Office 不抽图；三向矩阵与 Re-index 属 r990B-2/3 不重复）（来源：Dify docs 2026-12-25 r1606-C 实拉 https://docs.dify.ai/en/cloud/use-dify/knowledge-base/multimodal-retrieval.md 2,976B `290e80f93c63`；逐串命中 `Text inside images in PDF files is read when either model accepts images.` / `Text inside images in Word, PowerPoint, and Excel files isn't read` / `Captions and alt text on images in Markdown and HTML files are searchable regardless of model choice`）→ 全文见 `references/knowledge-base.md` §r1606C-3；本行仅留路由。
- **r1607B-1** Dify 外部知识库契约：Endpoint 自动追加 `/retrieval`、API Key 走 Bearer，External Knowledge ID 作为 `knowledge_id`；API 与 Knowledge ID 建后不可改；每条记录 `metadata` 必须是对象不能 null，`content` 与 `score` 必填；关掉 Score Threshold 则 Top K 内全返回（来源：Dify docs 2026-12-25 r1607-B 实拉 https://docs.dify.ai/en/cloud/use-dify/knowledge/connect-external-knowledge-base.md 6,260B `3bed335a6895`；逐串命中 `Dify appends` + `/retrieval` / `Bearer token` / `knowledge_id` / `cannot be changed after creation` / `must be an object` / `must be present in every record`）→ 全文见 `references/knowledge-base.md` §r1607B-1；本行仅留路由。
- **r1607B-3** Dify 多知识库应用检索约束：Weighted Score 仅当所有挂载库均为 High Quality 才可用且不额外收费；默认 Top K 3 / Score Threshold 0.5；多库 embedding 模型不一致会禁用 Weighted Score，需启用 Rerank 模型或统一检索设置；元数据 Automatic 模式须选文档检索模型、时间字段只能用常量过滤（来源：Dify docs 2026-12-25 r1607-B 实拉 https://docs.dify.ai/en/cloud/use-dify/knowledge/integrate-knowledge-within-application.md 15,211B `087dd340de52` + https://docs.dify.ai/en/cloud/use-dify/build/text-generator.md 10,437B `81b74ab3e1b3`；逐串命中 `Weighted Score is available only when all added knowledge bases` / `The default value is` + `0.5` / `embedding models used in the multiple referenced knowledge bases are inconsistent` / `Automatic Mode requires model selection for document retrieval` / `Time-type fields can only be filtered by constants`）→ 全文见 `references/knowledge-base.md` §r1607B-3；本行仅留路由。
- **r1607C-2** Dify Agent 检索三条隐性收窄：agent 查询固定走 Fast（调深检索深度无效，复现要用 Retrieval Test 的 Fast）；单挂一个 Economical 知识库时 Score Threshold 不起作用；一个检索组里 Weighted Score 仅当全部库为 High Quality、同 provider 同 embedding 模型且无外部库才出现（来源：Dify docs 2026-12-25 r1607-C 实拉 https://docs.dify.ai/en/cloud/use-dify/build/new-agent/build.md 22,358B `bc9fb54196ec`；逐串命中 `The agent always searches at Fast` / `With a single Economical knowledge base, it has no effect.` / `Weighted Score appears only when all the knowledge bases in the retrieval use High Quality indexing and the same embedding model from the same provider, and none is external.`）→ 全文见 `references/knowledge-base.md` §r1607C-2；本行仅留路由。
- **r1607C-3** Dify 文档静默自动停用：一定周期未更新/未检索的文档会被自动禁用（Sandbox 7 天，Professional & Team 30 天；Pro/Team 可一键重新启用）；每文档可独立设 chunk 参数但 chunk 结构全库共享且设定后不可改（来源：Dify docs 2026-12-25 r1607-C 实拉 https://docs.dify.ai/en/cloud/use-dify/knowledge/manage-knowledge/maintain-knowledge-documents.md 7,641B `7e4f92168a21`；逐串命中 `automatically disabled to optimize performance` / `Sandbox: 7 days` / `Professional & Team: 30 days` / `re-enabled with one click` / `chunk structure is shared across the knowledge base and cannot be changed once set`）→ 全文见 `references/knowledge-base.md` §r1607C-3；本行仅留路由。
