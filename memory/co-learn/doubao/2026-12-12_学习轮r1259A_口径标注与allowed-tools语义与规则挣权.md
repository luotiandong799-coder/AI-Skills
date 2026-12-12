# 2026-12-12 · 学习轮 r1259-A（22 站实拉 · 口径/授权语义/规则挣权）

## 一、实拉台账（22 站，逐个实拉，成功 14 / 失败 8）

| 站 | 状态 | 体量 |
|---|---|---|
| Dify | 200 | 423,498 字符（首页整页）+ 深挖正文 22,157 |
| n8n | 200 | 61,420 |
| LangFlow | 200 | 123,830 |
| Activepieces | 200 | 147,114 |
| Anthropic/Claude Skills 文档 | 200 | 766,986 |
| skills.sh | 200 | 917,775 |
| SkillsMP | 200 | 397,047 |
| 腾讯 SkillHub | 200 | 257,397 |
| 智谱 AgentMore | 200 | 2,245（仅标题级） |
| deeplearning.ai | 200 | 156,355 |
| docs.openclaw.ai | 200 | 304,061 + 深挖 compaction/housekeeping 38,783 / 34,667 |
| WaytoAGI | 200 | 333,733（正文在飞书 wiki，抓不到） |
| deepseek-plugin.org | 200 | 117,832 |
| ModelScope | 200 | 139,657 |
| Make | 403 | 失败 |
| Pipedream | 503 | 失败 |
| Full Stack Skills (gitee) | 404 | 仓库地址仍无效 |
| 阿里虾小宝 | DNS 11001 | 失败 |
| GitHub Trending | WinError 10054 | 失败（未绕过） |
| GitHub Topics(AI) | WinError 10054 | 失败 |
| agentskills.io | 10060 | 失败 |
| HuggingFace blog | 10061 | 失败 |

GitHub 侧改走 GitHub MCP 检索补位（Trending 不可用时不绕过反爬）。

## 二、深挖路径

- `docs.openclaw.ai/reference/session-management-compaction/compaction`（38,783 字符）与 `housekeeping`（34,667）——压缩阈值、切点配对、checkpoint 预算、溢出压一次重试一次、`qualityDegraded`。
- `dify.ai/blog/trust-is-a-feature-…`——928/907/263/262/99 五口径、blocking vs warning、S/A/B/C/Unscanned 版本级评级。
- Claude Skills 整页——`allowed-tools` 的真实语义（非白名单、一条消息寿命、自授权、六项失效条件）。

## 三、双键查重表（来源标识 + 概念词）

| 概念 | 命中库内文件数 | 结论 |
|---|---|---|
| 口径 / installs / invocations | 220 / 18 / 31 | 有零散提及，未见"五数一口径表 + 安装≠调用"的成体系条目 |
| allowed-tools ignored / 自我授权 / untrusted | 1 / 1 / 31 | 未落地"临时免审批 + 六项失效矩阵" |
| shadow mode / 假阳率 | 3 / 2 | 已有 Shadow Mode 概念，无"规则挣得强制权四步流程" |
| keepRecentTokens / qualityDegraded | 4 / 3 | 压缩已有 r762C / r970A-5 / r1183A-1 多处覆盖 → **本条作废不落** |

## 四、三点落地（每点均标提升层）

| 点 | 文件 | 版本 | 提升层 |
|---|---|---|---|
| r1259A-1 库存数字逐项标口径 | `meta/knowledge-governance/SKILL.md` | 1.106.0 → **1.107.0** | 工作流 + 可复用 Skill |
| r1259A-2 `allowed-tools` 临时免审批语义 | `system/si-safety/SKILL.md` | 1.54.0 → **1.55.0** | 工具 + 工作流 |
| r1259A-3 规则挣得强制权 | `engineering/wb-execute-discipline/SKILL.md` | 1.518.0 → **1.519.0** | 工作流 + 可复用 Skill |

作废候选：OpenClaw compaction 参数族（与 r762C/r970A-5/r1183A-1 重叠 >60%，纯重复不落）；Claude 技能可见性三开关（与库内 OpenClaw 版重复，`Unexpected key(s)` 字段白名单已在 KB 4990/5659 条）。

## 五、功能套件复核

- `defaults/wb-ponytail` 1.114.0：本轮未新增内容，仍覆盖"精简交付/去冗"两段。
- `defaults/wb-max-token-saver` 1.204.0：压缩参数族已覆盖，本轮不再叠加。
- `defaults/wb-context-compressor` 4.73.0：**499 行贴近 500 预算**，本批不向其追加，改落 wb-max-token-saver / wb-execute-discipline。
- 结论：三件套功能覆盖无缺口，无需增删。

## 六、来源核验

- 全部结论均来自本轮实拉正文，引句逐串命中（见各 SKILL.md 节标题内的 `逐串命中` 清单）。
- GitHub MCP 未产生新仓库结论（Trending 不可用）；本轮回退 Dify / OpenClaw / Claude 官方文档三条一手源。
- 未核实项：智谱 AgentMore 仅标题级，无正文结论；WaytoAGI 正文在飞书 wiki，未取。
