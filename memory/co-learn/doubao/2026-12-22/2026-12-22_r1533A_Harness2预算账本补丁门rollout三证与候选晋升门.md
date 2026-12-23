# r1533A · Harness² 预算账本 / 补丁门 / rollout 三证 / 候选晋升门

- 批次：r1533（2026-12-22，云主机 vm）
- 轮次：A（抖音视频 → 一手仓库深挖 + GitHub 同类仓库实拉）
- 落地：4 点 / 4 文件（`engineering/wb-agent-evaluation`、`engineering/wb-harness-audit`、`engineering/wb-artifact-verification`、`meta/knowledge-governance`）

## 一、信源核验

用户分享抖音视频（GeekLabs）介绍「谷歌重磅开源 AI 自我进化框架 Harness²」。实拉核验：

- 仓库：`https://github.com/google-research/harness2`，Apache-2.0，Python；搜索 API 核验元数据 31,916★ / 3,165 forks / open issues 236（2026-12-22 复核时点）。
- 论文：arXiv `2610.14224`《Harness2: Recursive Agent Harnessing for an Open World》。
- 克隆：`/tmp/r1503/h2`，HEAD `6868817518876de8fd170c6a8354daca273b6191`，16 MB 深度 1。
- 深度读取：`docs/EXPERIMENTS.md`、`harness2/core/{ledger,recursion,tree,runmark,context,selection,library,schedule}.py`。
- 既有覆盖（避免重复）：八组件 + 双层递归 = r1501B-1；per-domain library / 只读更早 / 五维分库 / base_judged / failed unscored = r1492C-3；无 GT 行为对比 = r1268C。本轮只取**源码级机制与反例**。

## 二、GitHub 同类仓库实拉

| 仓库 | 规模 | HEAD | 取用 | 说明 |
|---|---|---|---|---|
| `greyhaven-ai/autocontext` | 1,357★ | `f871119` | **取用 1 点** | `docs/context-bundles.md`：不可变 candidate/incumbent、四道晋升门、CAS 指针、negative ledger、单组件才叫 causal |
| `canvas-org/meta-agent` | 81★ | `28e1851` | 仅记录 | 快/慢双环；自陈 slow loop 尚未测出迁移或保持收益，结论不足以入库 |
| `ratel-ai/ratel` | 600★ | `fc1aff4` | 仅记录 | 生产 trace 改进平台，偏运行监控与平台接入，无独立评测机制增量 |
| `WecoAI/weco-cli` | 131★ | `e599788` | 仅记录 | 通用评估指标优化 CLI，无晋升/账本级新机制 |
| `lobehub/awesome-rsi` | 1,325★ | `7a83617` | 仅记录 | RSI 索引，不逐条搬运清单 |
| `affaan-m/ECC` | 326,544★ | — | 跳过 | 前几轮已覆盖的 harness 性能系统，本轮不重复 |

## 三、深挖页与弃用

| 来源 | 文件 | 取用 |
|---|---|---|
| Harness² | `harness2/core/ledger.py` | r1533A-1 全部 |
| Harness² | `harness2/core/{recursion,tree}.py` | r1533A-2 全部 |
| Harness² | `harness2/core/runmark.py` | r1533A-3 全部 |
| autocontext | `docs/context-bundles.md` | r1533A-4 全部 |
| Harness² | `docs/EXPERIMENTS.md`、`selection.py`、`library.py`、`schedule.py`、`context.py` | 复核后弃用：per-domain 只读更早 / 五维分库 / base_judged / unrewarded 已在 r1492C-3；匿名候选与渲染证据本轮未单独成节，留待后续 |

## 四、落地四点（双键查重：来源标识＋概念词）

| 点 | 文件 | 版本 | 提升层 | 独有点 |
|---|---|---|---|---|
| r1533A-1 | `engineering/wb-agent-evaluation` | 1.284.0→1.285.0 | 工具 / 工作流 | R=4k（k base+2k 候选+k final）；P=3k（k INV+k DOM+k 组合）；重复 label 先于计数查（重复可凑够数量但候选被覆盖）；重试单列 `session_attempts`；selection/reflection 在账外 |
| r1533A-2 | `engineering/wb-harness-audit` | 1.27.0→1.28.0 | 工作流 / 可复用 Skill | 无效提议只重试 1 次，仍失败继承当前 harness；`kept_base` 与 `fell_back` 分开；name/description/trigger/script refs/python compile/hooks 静态闸；adapter bug 不吞 |
| r1533A-3 | `engineering/wb-artifact-verification` | 2.605.0→2.606.0 | 工具 / 工作流 | 完成标记 `.adapt_complete` 只在 runner 正常返回后原子落盘；harness 指纹与 inputs 指纹双绑定（排除 pycache 等）；旧标记无 inputs 仍兼容；不匹配判不可复用 |
| r1533A-4 | `meta/knowledge-governance` | 1.20.0→1.21.0 | 工作流 / 工具 | 不可变 ContextBundle + 原子 CAS 指针；四道晋升门（同 fixture 筛选→自适应确认 CI→held-out 无回退→raw trials 回放一致）；失败只留 negative_result；只有单组件差异才标 causal |

## 五、功能套件检查

- `wb-agent-evaluation`、`wb-harness-audit`、`wb-artifact-verification`、`knowledge-governance` 均在十三模块分类体系内（VI / MI），本轮只升版不加技能。
- 四份 SKILL.md 均通过 `audit_skill_budget.py`（行数 ≤500、description ≤1024、frontmatter 等 0 违规）与 `skill_gap_audit.py --full --kb-diff HEAD`（硬缺口 0）；每个新章节已同步进各自 `references/knowledge-base.md`。

## 六、推送门补漏

- 本地 pre-push 以 `origin/main` 为基准执行 `skill_gap_audit.py --full --kb-diff`，发现 r1512–r1532 累计 **15 条**新增章节未同步各自 `references/knowledge-base.md`（14 个技能，其中 6 个 KB 文件此前不存在）。
- 已按 SKILL.md 原文把 15 条章节全量补进 KB，复跑 `skill_gap_audit.py --full --kb-diff 61c72d4` 硬缺口 **0**；`audit_skill_budget.py` 与 `verify_skill_index.py` 均通过。补漏作为独立 commit 记录，避免和 r1533A 正文混在一起。
