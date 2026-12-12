# 2026-12-12 · 学习轮 r1269-B（通知三态 / 门铃越权 / action-required）

> 本批「每时 3 轮 ×10 次」第 2 轮。22 站独立全量重拉（不复用 A 轮结论），逐站留痕；三点均经「来源标识 + 概念词」双键查重后落地。

## 一、22 站逐站实拉（B 轮独立，落盘 `D:\tmp\r1269\b\`）

| 站点 | 结果 | 体量（字节） | 本轮取到的新内容 |
|---|---|---:|---|
| Dify /blog | OK | 424,538 | 2026-11/12 新文：Agent 生命周期、生产监控与评估、成本价值、12-11 插件运行时安全公告 |
| n8n docs | OK | 512,569 | 文档首页结构，无新增方法 |
| LangFlow docs | OK | 45,871 | 组件文档页，无新增 |
| Activepieces blog | OK | 146,714 | 博客列表，无新增方法 |
| Make blog | FAIL | — | HTTP 403（连续第 N 次） |
| Pipedream docs | OK | 209,864 | 文档导航，无新增 |
| Anthropic Claude Code Skills | OK | 769,661 | 官方 skills 文档，条目已覆盖 |
| skills.sh | OK | 921,529 | 目录页 |
| SkillsMP | OK | 397,361 | 目录页 |
| Full Stack Skills（Gitee） | FAIL | — | 404 |
| 腾讯 SkillHub | OK | 346,478 | 上架三线准入 / 专家包，均在库 |
| 阿里虾小宝 | FAIL | — | DNS 11001 |
| 智谱 AgentMore | OK | 6,156 | 落地页 |
| deeplearning.ai charonhub | FAIL | — | 404 |
| GitHub Trending | OK | 593,896 | **本轮直拉成功**，实时榜见下 |
| GitHub topics/ai | OK | 547,390 | 主题页 |
| docs.openclaw.ai | OK | 304,727 | 首页；`guides/agents`、`guides/schedule` 实测 404；`start/why-openclaw/versioned-state-guarded-upgrades` 已在 r1222B-1 |
| agentskills.io | OK | 146,117 | 概述页（渐进披露三阶段，已覆盖） |
| WaytoAGI | FAIL | — | ConnectionReset ×2（A 轮曾成功） |
| deepseek-plugin.org | OK | 118,094 | 事实核查四态（Confirmed/Debunked/Unconfirmed/Clarified）已在 `vi-fact-verification` |
| Hugging Face blog | FAIL | — | 10060 |
| ModelScope | OK | 140,836 | 首页 |

**合计 16 OK / 6 FAIL**；Trending 直拉成功后另按 README 深挖 3 个仓（`forcedotcom/sf-skills`、`koala73/worldmonitor`、`KKKKhazix/khazix-skills`），并补拉 2 个 Trending 新仓：`mksglu/context-mode`、`hindsightai/hindsight`、`DietrichGebert/ponytail`、`cloudflare/security-audit-skill`（README 均实拉，SHA 记录在案）。

## 二、Trending 实时榜（B 轮解析，2026-12-12）

`mksglu/context-mode +468`、`cloudflare/security-audit-skill +462`、`langbot-app/LangBot +1,556`、`koala73/worldmonitor +675`、`KKKKhazix/khazix-skills +178`、`hindsightai/hindsight +1,279`、`forcedotcom/sf-skills +213`、`MiniMax-AI/minimax-code +413`、`MervinPraison/PraisonAI +24`、`DietrichGebert/ponytail +643`、`weave-os/router +33`。另按 topic:agent-skills 实拉新仓 `avivsinai/agent-message-queue`（pushed 2026-12-10）。

## 三、双键查重（来源标识 + 概念词）

| 概念词 | 全库命中 | 判读 | 决定 |
|---|---:|---|---|
| `storage 三灯` / `废纸篓` / `逐字节一致` | 0 / 7 / 11 | 已被 `wb-storage-audit` 1.5.0 覆盖 | 不落 |
| `目标七问` | 3 | 已在 `wb-spec-driven` | 不落 |
| `三层受众` / `路径还在不在` | 6 / 4 | 已在 `knowledge-governance` | 不落 |
| `skills/list` / `skill://` | 7 / 25 | MCP skills 扩展已在 `wb-skill-authoring` 等 | 不落 |
| `侧车 sidecar` / `schema 双向门` / `crash resume nothing` | 134 / 4481 / 6 | OpenClaw 升级页已在 `wb-release-maintain` r1222B-1 | 不落 |
| `Code Mode` / `RRF` / `trigram` / `fail-open` | 214 / 302 / 32 / 90 | context-mode 的上下文治理已被前轮吸收 | 不落 |
| `needs_validation` / `likelihood×impact` / `复核者≠发现者` | 27 / 60 / — | Cloudflare 四条判级规则已在 `skills-security-check` r1241A-2 | 不落 |
| `内容 id` / `stale-only` / `增量审计` | 12 / 7 / 6 | 已在 `wb-artifact-verification` | 不落 |
| `proof count` / `refine` / `常设问题` | 4 / 139 / 4 | Hindsight 观察与心智模型已在 `wb-context-compressor` r1203A/B | 不落 |
| `三线并行` / `专家包` / `人脸核身` | 14 / 6 / 2 | SkillHub 上架治理已在 `wb-skill-authoring` | 不落 |
| `Debunked` / `Clarified` | 8 / 7 | 事实核查四态已在 `vi-fact-verification` | 不落 |
| `技术完成` / `任务成功` | 20 / 97 | Dify 评估口径已在 `wb-agent-evaluation` | 不落 |
| `doorbell` | **0** | 真空白 | **落 B-2** |
| `exit 6` | 1（且为版本闸门语义，非“等人”状态） | 增量 >65% | **落 B-3** |
| `queued` vs `drained` 回执三态 | 0（`回执`虽多，但无“取件才写回执”） | 增量 >65% | **落 B-1** |

## 四、三点落地（每点答得出提升层）

| 编号 | 独有点 | 落点 | 版本 | 提升层 |
|---|---|---|---|---|
| r1269B-1 | 通知≠已读、入队≠取走：queued / drained / 完成三态分离；唤醒只是敲门；收件方先起再发第一封；回复必须挂原 thread id | `engineering/wb-subagent-delegation` | 2.58.0 → **2.59.0** | 工作流（交办台账口径）/ 可复用 Skill（三态回执字段） |
| r1269B-2 | 自动唤醒的“文本+回车”门铃会替用户回答打开中的 AskUserQuestion／计划／权限对话框；guard 按 harness 分别装并回显 `dialog guard: plain|proper`；低优通知攒批 | `system/si-safety-governance` | 4.46.0 → **4.47.0** | 工具（注入通道保护）/ 工作流（通知前置检查）/ Skill（guard 清单） |
| r1269B-3 | “等人信任/等人粘贴”用 exit 6 编码为状态；命令原样整条交付、禁止缩短重建；信任前幂等阻塞；无人值守不降级交互确认 | `engineering/ei-reliability` | 3.69.0 → **3.70.0** | 工具（退出码约定）/ 工作流（人工介入切换）/ Skill（action-required 检查单） |

来源：GitHub `avivsinai/agent-message-queue` `README.md`，SHA `37603e61c42636c8263f135ec9e7a3b2e3d39a26`（2026-12-12 经 GitHub contents API 实拉，逐串命中见各节）。

## 五、未采纳清单（本轮实拉但不落）

- `mksglu/context-mode`：PreToolUse 固定判定顺序、拦截应答命名确切替代调用、Code Mode、双 FTS5 索引 + RRF、hook fail-open、原子建库——均已有对应条目（`si-safety-governance` r1204A-1/2、`wb-max-token-saver`、`wb-context-compressor`）。
- `cloudflare/security-audit-skill`：三态裁定、severity=likelihood×impact、复核者≠发现者、按步骤算力配额与预算单——已在 `skills-security-check` r1241A-2 / `wb-subagent-delegation` r1254A-3。
- `DietrichGebert/ponytail` v5：复用率指标、`shortcut:` 债务台账、“跳过什么”收尾——已在 `wb-ponytail`。
- `hindsightai/hindsight`：观察证据链、过期态三级检索、Memory Defense——已在 `wb-context-compressor` r1203A/B。
- `deepseek-plugin.org`：事实核查四态——已在 `vi-fact-verification`；模型/定价信息按用户偏好不投入。
- `KKKKhazix/khazix-skills`：薄客户端（服务端完成查询聚合）——概念有价值但本库技能均为本地文件形态，无落点，暂记待用。

## 六、功能套件复核（本轮）

- `wb-ponytail`（454 行）：v5 的“复用率/债务台账/跳过什么”三条已在内，无需新增；本轮不升版。
- `wb-max-token-saver`（359 行）：context-mode 的拦截与索引策略已覆盖，无缺口；不升版。
- `wb-context-compressor`（499 行，贴红线）：**禁止再加节**；本轮未动。
- 结论：核心三件套功能覆盖完整，无增删；不为了凑数拆新技能。

## 七、垃圾清理

本轮临时产物均在 `D:\tmp\r1269`（工具脚本 + 两轮抓取 txt），批末统一删除；未产生新的 `.bak`、`*.log`、截图。

## 八、来源

- https://github.com/avivsinai/agent-message-queue（README，SHA 37603e61）
- https://github.com/mksglu/context-mode（README，SHA 85b89dba）
- https://github.com/cloudflare/security-audit-skill（README，SHA fb9ea87a）
- https://github.com/DietrichGebert/ponytail（README，SHA 2ca603be）
- https://github.com/hindsightai/hindsight（README，SHA 2f7a3385）
- https://docs.openclaw.ai/start/why-openclaw/versioned-state-guarded-upgrades（已在 r1222B-1）
