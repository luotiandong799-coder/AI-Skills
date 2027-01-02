# r1657 · 人物 → Persona Skill 蒸馏骨架（Distilly，原同事 Skill）：四家族 × 双轨（Work+Persona）、六层人格 Layer 0–5 + Correction 层、手填标签优先与只加不覆盖的增量纠错

- official_round: `r1657`（生产临时标识 `prov-2cedb91c` 作废，不入库编号）
- insight_id: `distilly-persona-skill-20270102` | run_id: `2cedb91c-4b88-4d2e-a6b9-d64a00edfd3e` | source_host: `doubao-cloud`
- base_commit_sha: `cf64fcab247510394230219f18e998c4b0c32b98` | patch_checksum: `5c76ebbe193366324bb3bb14a68a03e04806d3559e9aed054b20925654cfb399`
- change_kind: `doc_only`（规则/参考补全，非跑分增益主张）
- 独立验收：VALIDATED → APPROVED_TO_MERGE（approver: `policy:wb-auto-daily-20261228`）→ 由 Windows 唯一写入者 DEPLOYED

# r1657 · 人物 → Persona Skill 蒸馏骨架（Distilly，原同事 Skill）：四家族 × 双轨（Work+Persona）、六层人格 Layer 0–5 + Correction 层、手填标签优先与只加不覆盖的增量纠错

按抖音「小马小马快跑」《10 个最离谱的 AI Skill》NO.10「炼化同事」（v.douyin.com/714GeTyZbLE → 作品 7724898181784036971，520s，ASR+14 帧）线索，GitHub 实拉 titanwings/distilly（原 colleague-skill / 同事 Skill，27,579★ / 2,339 forks / MIT / 默认分支 dot-skill；arXiv 2605.31264）并读 SKILL.md、create.md、evolve.md、persona_analyzer.md、persona_builder.md、merger.md、correction_handler.md。骨架：① 四家族路由——owner（自己：约 5 分钟访谈→profile，短摘要写进每次会话必读文件，全量存 ~/.distilly/owner/profile.md）；colleague（本人长文›决策性回复›日常群聊）；relationship（完整聊天记录›书信/社交动态›第三方描述）；celebrity（第一人称书/博客/长访谈›决策记录›经核实短帖›第三方 + 六维研究）。② 双轨分析：Track A Work Skill（体系/规范/工作流/输出偏好/经验）＋ Track B Persona。③ Persona 六层模板：Layer 0 核心人格（最高优先；标签逐条翻成「情景→动作」规则，禁写形容词）→ Layer 1 身份 → Layer 2 表达风格（五个场景给原话示例）→ Layer 3 决策判断 → Layer 4 人际行为 → Layer 5 边界雷区 → Correction Log；素材不足要标注，手填标签 > 文件分析（冲突双列）。④ 增生只加不覆盖，冲突报人裁；对话纠错写 {scene, wrong, correct} 纠错层（每文件 ≤50 条、语义合并、最近用词优先）；更新前 backup 可回滚；一切生成/更新只走 tools/skill_writer.py；凭据不过对话、安装只装自包含 SKILL.md 不整目录复制。落 engineering/distill-cat：新增 references/2027-01-02_人物蒸馏PersonaSkill_Distilly_双轨六层与纠错层.md，SKILL.md 2.2.1→2.2.2 末尾追加一行路由。

