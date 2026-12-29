# r1645 · 编排型主会话（L2 Project）：持久化 Main Agent 托管并行 Task 队列、Context 自动继承、仅待拍板才冒泡

- official_round: `r1645`（生产临时标识 `prov-457854e4` 作废，不入库编号）
- insight_id: `prov-457854e4-l2-orchestration-project-v3` | run_id: `457854e4-87a4-428b-9217-230028c1f94f` | source_host: `workbuddy`
- base_commit_sha: `f26950442041713b45651b5e139e339224b471ec` | patch_checksum: `89c4cdf7dc9470e77d5e73ffb54f485c68b313ae8c00d5f1f8e2acaa6d3380f2`
- change_kind: `behavior_rule`（含行为规则改动）
- 独立验收：VALIDATED → APPROVED_TO_MERGE（approver: `policy:wb-auto-daily-20261228`）→ 由 Windows 唯一写入者 DEPLOYED

## 实拉证据
- 文章 URL：https://mp.weixin.qq.com/s/x4vP0vjsexIiq6Qnmeip7g（cxuanAI，2026-12-28 21:07，河北；公众号 ID cxuangoodjob，认证主体 赤壁市旋井网络技术工作室，原「程序员cxuan」更名）。2026-12-29 10:57 WebFetch 全文实拉。
- 文章主题：Boris Cherny 12 条 Claude Code 用法（cxuan 转述 + 反重力落地），第 1 条 Projects/Tags 给 L1/L2 分层原文。
- GitHub 同类实拉：`shanraisshan/claude-code-best-practice`（76,726★）`tips/claude-boris-12-tips-12-feb-26.md` SHA `4ac54866`、`claude-boris-15-tips-30-mar-26.md`（旧 12/15 条 customization tips：终端/effort/插件/自定义 agent/权限/sandbox/statusline，不含 L2 编排）。

## 独有点（提升层：工作流 + 可复用 Skill）
| 轮 | 文件(落点) | 版本 | 独有点 |
|---|---|---|---|
| prov-457854e4 | `engineering/wb-subagent-delegation/SKILL.md` | 2.85.9→2.86.0 | Projects 两层形态判定（L1 容器型 vs L2 编排型）· 持久化 Main Agent 托管并行 Task 队列 · 子任务 fork 继承项目 Context · 仅 Waiting on you 冒泡 · 自制四步工作台（Auto+Prevent Sleep / AGENTS.md+.agents/rules/ / pin 总控+/swarm+@verifier / Remote Control）· /btw /compact /learn |

## 其余 11 条判非（cxuan 文逐条判重，全部已有覆盖）
| 条 | 内容 | 判非依据 |
|---|---|---|
| 2 | 把工作放云端 | 已有 r197C Routines 云端 + 本仓 learning_loop 云端/本地边界 |
| 3 | 所有任务开 Auto 模式 | r228C Boris 15 规则已收 Auto Mode、`/permissions` 白名单 |
| 4 | 造 verify Skill | KB 030/031/039 已有 `/verify` 配方技能 + r1491B-3 二 agent 复现 PoC |
| 5 | 大量 Routine | r163A/r197C Routines 三触发（定时/webhook/GitHub 事件）+ 本仓自动化已用 |
| 6 | 告诉 Claude 想要什么 | 与 wb-subagent-delegation 主Agent职责「定目标+验收标准」、wb-spec-driven 复述六字段重叠 >60% |
| 7 | 把工具和 MCP 交给 Claude | 本仓 §0.13 MCP 按需连接、mcp-builder 已有 |
| 8 | PRODUCT.md / DESIGN.md / SECURITY.md 三文档 | wb-ui-visual-qa r1093C 已落 PRODUCT.md+DESIGN.md；prompt-surface r1414A 已管 AGENTS.md 注入口径 |
| 9 | 代码审查/维护/审批自动化 | wb-code-review / wb-review-gate 已有 |
| 10 | 用 Claude 优化一切（4 个性能 prompt） | 通用工程优化，无新判据 |
| 11 | 解释性视频与交互白板 | wb-visual-gen 已含 Remotion/HTML 渲染器锁定 |
| 12 | 请教 Claude 做难题/摸清能力边界 | 与 wb-agent-evaluation「换模型必须重测」「难度暂定值」相邻，本轮按 insight_count=1 只落最痛第 1 条，本条记 backlog |

## 判重
- `grep -rn "L1 容器\|L2 编排\|编排型\|Waiting on you\|多会话平铺"` 全库：仅 `engineering/ei-reliability/kb` 两处「编排型定时任务」无关命中，其余 0。
- 与 `wb-subagent-delegation` 既有条分工：既有条管是否并行/拓扑/隔离/收摊/难度重估，本条管 Project 两层形态与 L2 编排工作台构成，重叠约 30%。
- 原文逐字核查：文内「L1 容器型 Project」「L2 编排型 Project」「Waiting on you」为原文用语，未改写。
- `references/knowledge-base.md` 末尾补 `## r1210C · 多 agent 协调面` 路由索引行（正文在 kb/012.md），满足 pre-push `--kb-diff` 门禁。
- 用户 10:59 补充：公众号截图确认作者身份（cxuanAI / cxuangoodjob / 赤壁市旋井网络技术工作室），「这个人的都一样」→ 同作者其余文章待学；本篇先学完。

## 省地方记录
- SKILL.md 原 500 行已到上限：本轮把原内联的 `r1210C-1~4` 长段（39 行）压为 1 行指针；经核实 `references/kb/012.md` §r1210C 已有同文全文 → 零信息损失，文件 500→469 行，新节 5 行，最终 469 行 ≤500。

