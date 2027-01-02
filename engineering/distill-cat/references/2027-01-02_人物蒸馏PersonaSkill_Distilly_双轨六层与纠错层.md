# 2027-01-02 · 人物 → Persona Skill 蒸馏骨架：四家族 × 双轨（Work + Persona）、六层人格 + Correction 层

> 来源：GitHub `titanwings/distilly`（原名 colleague-skill / 同事 Skill；2027-01-02 经 GitHub 工具实拉：27,579★ / 2,339 forks / MIT / Python 3.9+ / 默认分支 `dot-skill` / 创建 2026-03-30 / 最后 push 2026-10-13；技术报告 arXiv 2605.31264《COLLEAGUE.SKILL: Automated AI Skill Generation via Expert Knowledge Distillation》）。实读：`SKILL.md`（sha d2a76e7a）、`README.md`（c4a6f246）、`prompts/flows/create.md`（c7782e33）、`prompts/flows/evolve.md`（69f58aca）、`prompts/colleague/persona_analyzer.md`（84398091）、`prompts/colleague/persona_builder.md`（aaa5de4b）、`prompts/colleague/merger.md`（553afe54）、`prompts/shared/correction_handler.md`（7c2d282c）。抖音线索：小马小马快跑《10 个最离谱的 AI Skill》NO.10「炼化同事」。

## 一、总骨架：一个入口 → 四类对象 × 两条轨道

| 对象家族 | 素材优先级（高→低） | 产物附加 |
|---|---|---|
| owner（自己，个人 Agent 首次启动默认） | 约 5 分钟访谈 → owner profile；全量存 `~/.distilly/owner/profile.md`，另把短摘要写进每次会话必读文件（Claude Code 的 CLAUDE.md / OpenClaw 的 USER.md） | 个人画像 |
| colleague（同事 / 导师 / 上下游） | 本人长文（设计文档、review 评论）› 决策性回复 › 日常群聊 | Work Skill + Persona |
| relationship（伴侣 / 家人 / 老友） | 完整聊天记录 › 书信 / 社交动态 / 日记 › 第三方描述 | Persona（表达 DNA · 情绪触发 · 冲突模式 · 修复模式） |
| celebrity（名人 / 创作者 / 虚构角色） | 第一人称书 / 博客 / 长访谈 › 决策记录 › 经核实的第一人称短帖 › 第三方评论 | Persona + 六维研究（works · interviews · decisions · expression DNA · external evaluations · timeline） |

- 入口按用户的话分流：owner / create / evolve / manage——只读当前流要用的那份 prompt，不一次全读。
- **双轨分析**：Track A Work Skill（负责系统、技术规范、工作流、输出偏好、经验知识库）；Track B Persona。
- 产物是 Agent Skill（`skills/<family>/<slug>/`）：SKILL.md + work.md + persona.md + work_skill.md + persona_skill.md + manifest.json + meta.json。**所有生成/更新只走 `tools/skill_writer.py`**，不许手改生成物。

## 二、Persona 六层骨架（Layer 0 → 5 + Correction Log）

| 层 | 放什么 | 硬要求 |
|---|---|---|
| Layer 0 核心人格（最高优先，任何情况不得违背） | 用户给的人格标签 / 公司文化标签，逐条翻译成行为规则 | 不写形容词，每条「在 X 情景，他会做 Y」：✅「有人质疑他的方案时不解释，反问：你的判断依据是什么？」❌「你性格直率」 |
| Layer 1 身份 | 姓名 / 公司 / 职级 / MBTI / 公司文化 / 别人对他的印象 | 有就写，无则略 |
| Layer 2 表达风格 | 口头禅、高频词、黑话、句子长短、结论前置还是后置、emoji 与标点、正式度 | 必须给「他会怎么说」原话示例：被问基础问题 / 被催进度 / 别人提错方案 / 群里被 @ / 被质疑决定 共五个场景 |
| Layer 3 决策判断 | 优先级排序 / 何时主动推进 / 何时拖或转手 / 怎么说不 / 被质疑怎么回 | 每项带原话例句 |
| Layer 4 人际行为 | 对上级 / 对下属 / 对平级 / 高压时 | 每维 1–2 个典型场景 |
| Layer 5 边界雷区 | 反感的事、会拒绝的事、回避话题 | 要有素材支撑 |
| Correction Log | 对话纠错记录（见 §四） | 优先级高于其余层 |

- 素材不足的层：写「（素材不足，以下从 {标签} 推断…）」，不许编。
- 结论要挂原文：引号引原话。
- **优先级：用户手填标签 > 文件分析**；两者冲突就两版都输出并标出来，交 builder 处理。
- 标签翻译示例：`甩锅大师`→「出问题第一反应找外因；事前主动模糊责任边界；被追责先说『当时需求没说清』」；`字节范`→「开口先讲 context，别人不给就打断问；评方案先问『impact 是什么』」。

## 三、素材 → 产物：三步门槛

1. 先问家族（owner / colleague / relationship / celebrity）；celebrity 再选 research_profile（默认 budget-friendly，要更深更慢才 budget-unfriendly）。
2. 基本信息除别名外都可跳过；没材料就只用访谈答案生成。
3. celebrity 要跑 `tools/research/quality_check.py`：`source_grounding` 不过，只许写「如实局限 + 可溯源来源摘要」；**严禁拿站点首页 / 话题页 / 搜索页冒充来源**。
4. 采集口：Lark（API）、DingTalk（浏览器）、Slack（API）、X（可选）、微信 SQLite（先 WeChatMsg / PyWxDump 导出）、PDF / 图片 / 截图、Lark JSON 导出、eml / mbox、Markdown / 直接粘贴。

## 四、增生与纠错（evolve 三件事）

- **追加素材 = 只加增量**：新料先分到 work.md 或 persona.md；与旧结论比对——新增→追加；印证→不重复写；**冲突→输出「⚠️ 冲突：旧说 X / 新料说 Y / 来源」，让人裁**（绝不覆盖旧结论）。
- **对话纠错 = 写纠错层**：用户说「他不会这样 / 他应该…」→ 抽 `{scene, wrong, correct}`：
  - 属 Work（工作方法 / 技术判断）→ 生成 `##` 小节 patch → `--work-patch`
  - 属 Persona（表达 / 人际 / 情绪）→ `--correction-json`（单条 `{scene,wrong,correct}`；多条 `{"persona_corrections":[...]}`）
  - 与旧规则冲突，先问用户：新纠错优先，还是两场景并存？
  - **Correction 层每文件上限 50 条**；超了按语义合并、以最近用词为准，并告知「合并了 N 条为 M 条」。
- **版本**：每次更新前 `version_manager.py backup`，可回滚到任意旧版。

## 五、安全与安装

- 凭据不过对话：App Secret / token / OAuth code 不进对话、不向用户要——由用户在自己终端跑采集器的 `--setup` / `--login`。
- 装进宿主只装「自包含 SKILL.md + 安装元数据」，**不要整目录复制**（目录里可能有私人素材）。
- 支持的宿主：Claude Code、Hermes、OpenClaw、Codex、DeepSeek Harness、Pi、Grok Build、OpenCode（Grok Bot 只是 preview，官方文档没有本地 SKILL.md 导入）。

## 六、判重与在本库怎么用

- 库内既有：`wb-skill-authoring` kb r1104C 收过女娲（先验快照 / 三重门 / 原话与推演分库 / 盲测）；本技能已有「蒸馏≠笔记 / 书籍→决策框架 / 工作经验→技能包 / 成长闭环」；全库检索 `六层人格` `Correction Log` `人物蒸馏` `同事 Skill` 0 命中，`colleague-skill` 只有 3 处一句话提及（wb-execute-discipline kb/036 等），无方法细节。
- 增量：**以「人」为对象**的技能骨架——四家族 × Work/Persona 双轨 × Layer 0–5 六层模板 × `{scene, wrong, correct}` 纠错层（≤50 条、语义合并、最近优先） × 手动标签优先于文件分析 × 素材不足必须标注。
- 在本库怎么用：要给某人（或某 agent 的人设）做人格化 Skill 时照此骨架——先定家族 → 按家族素材优先级取材 → Layer 0 写「情景→动作」不写形容词 → 对话纠错落 Correction 层 → 更新只走 writer、只加不覆盖（冲突让人裁）、版本可回滚。
- 不适用：只提炼「方法论 / 思维模型」的（女娲 / 本技能 §A 已覆盖）；也不学它「数字生命 / 克隆人」的社区说法——官方自述是 source-grounded Person Profile，不声称 clone the person。
