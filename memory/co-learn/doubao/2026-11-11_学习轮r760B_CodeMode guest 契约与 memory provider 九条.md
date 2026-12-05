# 学习轮 r760B · Code Mode guest 契约与 memory provider 九条

- 日期：2026-11-11（r760 第 2 轮）
- 来源：`tools/code-mode/guest-api` 281,492B / `f938fa32d7e8`、`tools/code-mode/tool-surface` 271,848B / `26c0fa19fcd4`、`plugins/knowledge/memory-provider` 276,881B / `bfff0ae85cd6`
- 落地：ed 3.372.0 → **3.373.0**（5 点）；kg 1.24.0 → **1.25.0**（4 点）

## 一、10 站实拉

| 站点 | 字节 | sha256[:12] |
|---|---|---|
| dify | 243,127 | 7c3530c00bd9 |
| n8n | 491,205 | df06717b3d7f |
| langflow | 34,883 | 1916762f6efd |
| activepieces | 237,402 | 80b4fab96a18 |
| pipedream | 218,823 | 6ab03c7f2d92 |
| agentskills | 256,176 | e7ff6fc0b756 |
| skills.sh | 923,843 | 094906ab5ccf |
| openclaw | 302,256 | 0cae27c4f21f |
| modelscope | 4,683 | ef53cbd75373（JS 壳） |
| waytoagi | 231,398 | 701b6f87d4dc（JS 壳） |

## 二、判重（双键）

- `store(key` / `await load` / `assertion origin` / `retained-evidence` / `memory provider` 在 ed/cc/kg 全零；`direct-only` ed 2 处（r760A 与 r759B 同节语境，本轮是**可见面清单**的新增量）；BM25 在 kg 已有（检索融合语境），本轮是 **provider 只用 BM25、不按 project 过滤、只声明 memory source** 的新契约。
- `slots.memory` 仅 cc 1 处（上下文槽位，不同面）。

## 三、落地 9 点

| # | 文件 | 点 | 提升层 |
|---|---|---|---|
| 1 | ed | 每次 exec 新上下文；跨 cell 靠 store/load（含跨重启） | 工具 |
| 2 | ed | 可见面=exec+wait+message+direct-only；message 可见是为保 tool prefix | 模型 |
| 3 | ed | title/code/command 三字段规则；别名任一被改无效则两个一起废 | 工具 |
| 4 | ed | API.read 返回 `{path,description,content,bytes}`；TS 语法不接受 | 可复用 Skill |
| 5 | ed | Gateway 重启终结进程内 continuation，恢复先读 transcript | 工作流 |
| 6 | kg | slots.memory 排他；未选中被 gate 禁用；不迁移不删除 memory-core | 模型 |
| 7 | kg | effective store 按 agent 解析；owner-private / conversation；越界拒 | 工具 |
| 8 | kg | 共享读是投影：BM25、无 project 过滤、只 memory source、1-based 100/200 行、20 locator | 工作流 |
| 9 | kg | 引用不授权（revision/store 校验、cursor 绑快照、索引失败≠空、status 只 readiness） | 可复用 Skill |

## 四、复核

- ed 3.373.0：1,727,499B / 5,447 行 / LF（crlf=0），新增 8 行。
- kg 1.25.0：103,024B / 413 行 / LF（crlf=0），新增 7 行。
