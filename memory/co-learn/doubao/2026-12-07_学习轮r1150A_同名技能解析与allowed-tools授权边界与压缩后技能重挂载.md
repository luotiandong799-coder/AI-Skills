# r1150A 学习轮（2026-12-07）· 同名技能解析 / allowed-tools 授权边界 / 压缩后技能重挂载

## 判重基准
- WorkBuddy 最新留痕仍为 `2026-12-05_学习轮r897...`（2026-12-06/07 无新增），判重基准未变。
- 双键检索：`allow-tools 白名单` 命中 `wb-context-compressor` §675（概念层：声明工具边界=最小权限），本轮增量为其**授权时长/非减法/供应链自授权**三面（≥40%），合并保留增量；`同名` 命中 `wb-skill-authoring` r495C（覆盖单位是命令、企业>个人>项目），本轮增量是**嵌套同名并存 + 名字归一化 + 非法名静默不加载 + 保留名**；`compaction` 命中 `wb-context-compressor` r1131A（触发阈值），**无"压缩后技能重挂载预算"**，为新点。

## 信源实拉登记（18 站，均为本轮新拉）

| # | URL | 字节 / 字符 | 结果 |
|---|---|---|---|
| 1 | docs.dify.ai/.../nodes/iteration | 221,672B / 53,335c | 已读，判重弃（Iteration 与 `ei-reliability` r1130B 同源） |
| 2 | docs.dify.ai/.../nodes/loop | 187,392B / 47,725c | 已读，判重弃（Loop 三重终止 r1149B 已落） |
| 3 | docs.n8n.io/flow-logic/error-handling/ | 513,986B / 4,406c | 已读，**留作 B 轮素材**（错误载荷缺字段） |
| 4 | docs.n8n.io/flow-logic/subworkflows/ | 542,688B / 6,080c | 已读，**留作 B 轮素材**（被调方声明调用方） |
| 5 | docs.langflow.org/components-agents | 36,308B / 4,100c | 已读，无增量（tool registration 已被既有条目覆盖） |
| 6 | docs.langflow.org/components-models | 68,620B / 16,919c | 已读，无增量 |
| 7 | docs.activepieces.com | 0B | 死站（第 2 次） |
| 8 | docs.make.com/en/help/errors | 625,081B / 2,867c | 跳转壳，无效页 |
| 9 | docs.pipedream.com/workflows/ | 197,097B / 44,420c | **服务下线公告（2027-03-31 Workflows 停服）**，信源健康度记一次 |
| 10 | code.claude.com/docs/en/skills.md | 112,240B / 110,704c | **A1/A2/A3 主源** |
| 11 | code.claude.com/docs/en/hooks-guide.md | 67,102B / 64,887c | 已读，命中"压缩后重注上下文"示例（B 轮深挖） |
| 12 | code.claude.com/docs/en/sub-agents.md | 114,532B / 113,591c | 已读，无增量（15,000 聚合预算 r1142A 已落） |
| 13 | waytoagi.com | 36,858B / 689c | 首页壳，无正文 |
| 14 | skills.sh | 919,149B / 10,958c | 已读，榜单无新增方法 |
| 15 | modelscope.cn | 4,683B / 20c | 壳 |
| 16 | docs.openclaw.ai | 306,835B / 37,372c | 目录页；子页留作 B/C 轮 |
| 17 | deeplearning.ai/the-batch | 147,088B / 5,487c | 已读（Agent Harness Engineering 课程公告），无方法增量 |
| 18 | huggingface.co/blog | 299,388B / 6,110c | 已读，无方法增量（模型发布为主） |

## 落点表

| 轮 | 文件 | 独有点 |
|---|---|---|
| r1150A | engineering/wb-skill-authoring（1.436.0） | ①同名分两层：同层级按企业>个人>项目一个赢家，根与嵌套同名两者并存（`/apps/web:deploy`）②名字比较先归一化（大小写/空格/不可见字符/全角），非法字符名静默不加载 ③保留名先占位（synced/anthropic-skills/ship） |
| r1150A | engineering/wb-skill-authoring（1.436.0） | ①`allowed-tools` 授权只活一轮，下一条消息清空 ②白名单不做减法，未列工具照用 ③仓库技能可自带大授权且未信任目录 `-p` 也生效 → 装前逐条审 |
| r1150A | defaults/wb-context-compressor（4.8.0） | ①技能正文一次性注入、跨轮常驻、不重读 ②同内容再调用只备注记 ③压缩后按"每技能前 5,000 token / 合计 25,000 / 最近优先"重挂，早技能可整份丢 |

## 提升层归位
- 同名解析、allowed-tools 授权语义 → **工具**（装载/权限栈事实）；安装后自检与第三方准入 → **工作流**。
- 压缩后技能重挂载 → **工作流 / 模型上下文预算**。

## 套件检查
- `wb-ponytail` 1.105.0、`wb-max-token-saver` 1.172.0、`wb-context-compressor` 4.8.0：覆盖完整；本轮给 compressor 补上"技能常驻与压缩后保留窗口"，与既有"压缩触发阈值"互补，不新增套件。

## 清理
- 本轮无 `__pycache__`、无临时截图；`/tmp/r1150` 保留至批末统一删。
