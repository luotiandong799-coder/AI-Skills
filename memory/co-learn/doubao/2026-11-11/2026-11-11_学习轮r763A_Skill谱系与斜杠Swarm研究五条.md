# 学习轮 r763A · Skill 加载谱系 / 斜杠三类型 / Swarm / Deep Research 五条

- 日期：2026-11-11（r763 第 1 轮）
- 来源：`tools/skills` 385,767B / `ad169168fcbb`、`tools/slash-commands` 370,874B / `a535cf826289`、`tools/swarm` 334,263B / `60fa59caa972`、`tools/deep-research` 255,808B / `91374960364e`
- 落地：ed 3.380.0 → **3.381.0**（3 点）；cc 3.914.0 → **3.915.0**（2 点）

## 一、10 站实拉

| 站点 | 字节 | sha256[:12] | 变化 |
|---|---|---|---|
| dify | 243,127 | 7c3530c00bd9 | 无 |
| n8n | 491,205 | df06717b3d7f | 无 |
| langflow | 34,883 | 1916762f6efd | 无 |
| activepieces | 237,402 | abfdd3773640 | sha 变（同字节） |
| pipedream | 218,823 | 6ab03c7f2d92 | 无 |
| agentskills | 262,270 | 6d727554e77b | 无 |
| skills.sh | 924,365 | 7a597ea2f2cb | +612B（增量在列表壳层，未进入本轮落地） |
| openclaw | 302,256 | 0cae27c4f21f | 无 |
| modelscope | 4,683 | f99c16cd0485 | JS 壳 |
| waytoagi | 231,398 | 37de1f9d2dea | JS 壳 |

## 二、判重（双键）

- `workshop-skills` cc 2 / `extraDirs` cc 1 / `加载顺序` cc 1：旧节只到"workspace→project→personal→state→bundled→extraDirs"，**缺 workshop 层、Custodian 与 bundled 同级、执行 workspace 叠加层、沙箱物化副本、workspace-skill://**。
- `6 层` / `workspace-skill://` / `隔离副本` 在 ed+cc 全零 → 发现语义为新增。
- `swarm` cc 8 / ed 23：旧节讲"何时用子代理"，**无 collector 不发通知不可 steer、四个上限数值、每 group 独立 lane、每 child 一模型流一 isolate**。
- `deep_research` 全零 → 全新。
- `slash` ed 3：旧节只有零星提及，**三类型划分、剥离保形、/status 不进模型上下文、/exec 单消息边界**为新增。

## 三、落地 5 点

| # | 文件 | 点 | 提升层 |
|---|---|---|---|
| 1 | cc | 加载谱系补全 8 级（含 workshop-skills、Custodian 与 bundled 同级）；执行 workspace 额外加载且 skills/ 胜过 .agents/skills/；沙箱读物化副本 | 工具 |
| 2 | cc | worktree/节点源锁定：managed worktree 保留记录的源 workspace，节点只读自己的 roots，workspace-skill:// 读定位；嵌套 workspace 不向上发现 | 工作流 |
| 3 | cc | 发现语义：任意层级 ≤6 层找到 SKILL.md 即止、分组可同名共存、名字来自 frontmatter name、非法文件不连坐、碰撞 warning/informational/静默分级且未变不重复报 | 工具 |
| 4 | ed | 斜杠三类型 + 剥离保形（空格/缩进原样）+ 持久化边界（directive-only 持久 / 普通聊天不持久 / `/exec security,ask` 只当前消息 / `/model` 例外）+ `/status` 只读不进上下文 | 模型 |
| 5 | ed | Swarm 程序即编排 + collector 语义 + 四上限（32/50/200/600）+ 每 group 独立 lane + 每 child 一模型流一 isolate；Deep Research 幂等键、结果只作工具响应、共享预算、4096 token/响应、60KB 语料、deny 优先非防火墙、findings 需引用+独立审计 | 工具 |

## 四、复核

- ed 3.381.0：1,773,266B / 5,509 行（+8 行），crlf=0。
- cc 3.915.0：1,580,305B / 4,944 行（+7 行），crlf=0。
