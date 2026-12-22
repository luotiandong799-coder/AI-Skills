# r1531B · 证物清单证明力边界 · worktree 删除权归属 · 容量淘汰先可恢复

- 日期：2026-12-22（周二）
- 轮次：r1531-B
- 判重基准：HEAD `05333ee`（r1531A 后）＋ workbuddy 留痕最新 `2026-12-21`
- 双键查重：来源 concepts/mantis、concepts/managed-worktrees ＋ 概念词（expectationMet、证明收据、process-tree ownership、eviction ladder、恢复快照）

## 一、22 站重拉状态（2026-12-22 r1531B，全部重新实拉）

| 站 | 状态 | 字节 | 备注 |
|---|---|---|---|
| Dify docs | 200 | 178,804 | 实拉 |
| n8n docs | 200 | 521,530 | 实拉 |
| LangFlow docs | 200 | 45,779 | 实拉 |
| Activepieces docs | 200 | 237,032 | 实拉 |
| Make help | 403 | 5,299 | 拒绝 |
| Pipedream docs | 200 | 183,600 | 实拉 |
| Anthropic Agent Skills | ERR | - | 本轮 ReadTimeout（A 轮 200）|
| skills.sh | 200 | 908,948 | 实拉 |
| SkillsMP | 403 | 5,213 | 拒绝 |
| Full Stack Skills | 503 | 91 | 不可用 |
| 腾讯 SkillHub | 200 | 338,760 | 实拉 |
| 阿里虾小宝 | ERR | - | ConnectionError |
| 智谱 AgentMore | 200 | 6,231 | SPA 空壳 |
| deeplearning.ai charonhub | 200 | 39,092 | 实拉 |
| GitHub Trending | 200 | 622,268 | 每日榜实拉 |
| docs.openclaw.ai | 200 | 294,434 | 实拉＋四子页 .md |
| agentskills.io | 503 | 91 | 不可用 |
| WaytoAGI | 200 | 379,298 | 实拉 |
| deepseek-plugin.org | 200 | 117,714 | 实拉 |
| Hugging Face | 200 | 183,056 | 实拉 |
| ModelScope | 200 | 142,338 | 首页 |
| deeplearning.ai learn | ERR | - | 本轮 ReadTimeout（A 轮 200）|

可用 16/22；两个超时站下轮若再超时计入健康度。

## 二、深挖页

| 页 | 字节 |
|---|---|
| concepts/mantis | 31,888 |
| concepts/managed-worktrees | 44,791 |
| concepts/typebox | 14,491（未取点，schema 版本与 codegen，留待后轮）|
| concepts/markdown-formatting | 9,993（未取点）|

## 三、弃用与理由

| 候选 | 理由 |
|---|---|
| mantis 的 Discord/Slack/Telegram smoke 场景脚本 | 平台专属操作流程，个人端无对应通道 |
| mantis 的 R2/S3 产物前缀与 publisher 工作流 | 企业 CI 基建 |
| managed-worktrees 的 Btrfs/APFS/ReFS 加速矩阵 | 部署/文件系统选型，与个人工作流无关，且已有"工作区非沙箱"条目 |
| managed-worktrees 的 source profile 语法（名字长度/字符约束） | 配置细节，非可复用方法 |
| typebox 的 Swift codegen 行为 | 原生客户端专用 |
| markdown-formatting 的频道 formatter 扩展流程 | 平台内部扩展点 |

## 四、落地三点

| 点 | 文件 | 版本 | 提升层 | 独有点 |
|---|---|---|---|---|
| r1531B-1 | system/rule-gate-authoring | 1.23.9→1.23.10 | 工作流/Skill/工具 | 清单的证明力声明；expectationMet 未达成降级；inconclusive 不等于复现；v1 不许改标签冒充 v2；路径与可选性契约；取证脱敏默认开 |
| r1531B-2 | system/remote-exec-world | 1.10.3→1.10.4 | 工具/工作流/Skill | 删除权归"仍持有注册"的一方；路径消失即停不重建；中断保留现场；无进程树所有权不执行；预备目录不按路径删；遗留目录白名单 |
| r1531B-3 | defaults/wb-storage-audit | 1.17.4→1.17.5 | 工作流/工具/Skill | 四级淘汰阶梯与"拒绝创建"合法终态；快照失败不删；快照保留不占名额；上限调整有方向性；四卷 4GiB＋双份估计；移除需 128MiB；等待可取消＋gc 回收 |

## 五、功能套件检查

- `wb-ponytail`：无新增裁剪判据，保持 489 行。
- `wb-max-token-saver`：本次三点均不涉及 token 前缀/缓存，保持。
- `wb-context-compressor`：无压缩策略新增，保持。
