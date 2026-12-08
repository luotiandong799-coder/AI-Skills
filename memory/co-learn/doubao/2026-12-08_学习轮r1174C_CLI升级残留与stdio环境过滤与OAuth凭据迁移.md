# r1174C 学习轮 · CLI 升级残留 / stdio 环境过滤 / OAuth 凭据迁移

- 轮次：r1174-C（2026-12-08，本地 Windows，完全访问）
- 信源：21 站全量第三次重新实拉（A/B 轮之外独立重拉，未复用前两轮结论）
- 判重：来源标识 + 概念词双键；重叠 >60% 且独有增量 ≥40% 才合并，纯重复不落
- 落地：3 个真独点，均已写入技能文件并标注提升层

## 一、21 站实拉台账（C 轮重新拉取）

| # | 信源 | 字节 | 状态 | 本轮处理 |
|---|---|---|---|---|
| c1 | docs.dify.ai | 174,336 | 200 | 深挖 upgrade-across-1-18，C-1 落地 |
| c2 | docs.n8n.io | 508,945 | 200 | 深挖 agentic-context，判重淘汰 |
| c3 | docs.langflow.org | 45,777 | 200 | 无新增独点 |
| c4 | docs.activepieces.com | 0 | DNS 失败 | 本轮入口不可用（A/B 曾 235k） |
| c5 | make.com | 0 | 403 | 持续 403，未绕过 |
| c6 | pipedream.com/docs | 212,528 | 200 | 无新增独点 |
| c7 | code.claude.com/docs/en/skills | 767,900 | 200 | 无新增独点 |
| c8 | skills.sh | 915,156 | 200 | 无新增独点 |
| c9 | skillsmp.com | 391,560 | 200 | 无新增独点 |
| c10 | fullstackskills.com | 114 | 停放页 | 空站 |
| c11 | 腾讯 SkillHub | 7,371 | 200 | 列表页，无新方法 |
| c12 | xiaobao.aliyun.com | 0 | DNS 失败 | 入口不可用 |
| c13 | agentmore.zhipuai.cn | 0 | 超时 | 入口不可用 |
| c14 | deeplearning.ai/the-batch | 147,449 | 200 | 无落地候选 |
| c15 | GitHub Trending | 539,376 | IncompleteRead | 断流，未绕过 |
| c16 | docs.openclaw.ai | 303,389 | 200 | 深挖 MCP transports，C-2/C-3 落地 |
| c17 | agentskills.io | 0 | 超时 | 入口不可用 |
| c18 | WaytoAGI | 354,632 | 200 | 无新增独点 |
| c19 | deepseek-plugin.org | 58,263 | 200 | 无新增独点 |
| c20 | Hugging Face | 0 | 超时 | 入口不可用 |
| c21 | ModelScope | 4,697 | 200 | JS 壳，无正文 |

## 二、深挖页与判重结论

| 深挖页 | 字节 | 关键串 | 判重结论 |
|---|---|---|---|
| Dify `upgrade-across-1-18` | 324,907 | `catalog_stale` / `delete the new build's saved token` / `14 days` | 无同条，C-1 落地 |
| OpenClaw `cli/mcp/transports` | 284,859 | `interpreter-startup` / `mcp_oauth_stores` / `Static Authorization headers are ignored` | 无同条，C-2/C-3 落地 |
| OpenClaw `cli/mcp/json-output` | 255,837 | JSON 配置形状 | 仅格式说明，淘汰 |
| n8n `agentic-context-management` | 2751（正文） | `Preferences` / `Skills` / `each time they call` | wb-context-compressor 已有同条，淘汰 |

## 三、落地表（3 点）

| 编号 | 技能文件 | 版本 | 新增章节 | 核心增量 | 提升层 |
|---|---|---|---|---|---|
| r1174C-1 | `engineering/wb-release-maintain` | 1.183.0→1.184.0 | `## r1174C-1` | `catalog_stale`=服务端已升 1.18+；双 build 双目录；旧 build logout 删新 token；旧会话仍有效 14 天；技能按目录逐个替换；`paused`→`suspended` 破坏脚本 | 工作流 / 可复用 Skill |
| r1174C-2 | `system/si-safety-governance` | 4.1.0→4.2.0 | `## r1174C-2` | stdio spawn 前拒绝 interpreter-startup/loader-hijack/shell-init 键，写在 env block 里也拒；需用时上移 gateway host；容器按 CID 精确删 + 2 秒宽限 | 工具 / 工作流 |
| r1174C-3 | `system/mcp-builder` | 1.68.0→1.69.0 | `## r1174C-3` | OAuth 凭据只认 SQLite `mcp_oauth_stores`；旧 JSON 仅 `doctor --fix` 迁移，runtime 不回退；OAuth 模式忽略静态 Authorization；无凭据收回 account tools 不失败整轮 | 工具 / 可复用 Skill |

## 四、复核

- `wb-release-maintain`：SKILL 与 KB 各 1 处 r1174C，版本行 1.184.0。
- `si-safety-governance`：SKILL 与 KB 各 1 处 r1174C，版本行 4.2.0。
- `mcp-builder`：SKILL 与 KB 各 1 处 r1174C，版本行 1.69.0。
- 三点均能回答提升层；来源串均在本轮缓存文件中逐字命中；无编造。
- 与已有条重叠：C-1 <25%；C-2 <20%；C-3 <30%（与 state sqlite 备份条只共享"库里有凭据"这一层）。
