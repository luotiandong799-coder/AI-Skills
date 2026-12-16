# r1042B · release 试用期两次回退 · Windows junction 先删后改名 · Git 渠道语义 · dev 本地回放

基线 HEAD `6e09523`。重拉主源 `2a9c71015c8a`，读 **1300–1440 行**（控制面响应尾 + Git checkout flow：渠道选择、更新步骤、release worktree、junction、trial、plugin convergence 开头）。

## 逐站实拉

| 站 | 结果 |
|---|---|
| dify | `b3378f2ecd3d` 228,592B 无增量 |
| n8n | `8e5626c29188` 495,853B 无增量 |
| langflow | `3c62b479245d` 34,883B JS 壳 |
| activepieces | `a2beaa9d736a` 235,067B hash 变、无实读增量 |
| pipedream | `045e82fc599b` 212,524B 无增量 |
| agentskills | 2 次 502，GitHub README 兜底 `1fca448ca17c` 5,547B |
| skills.sh | `8719e6ce1570` 923,274B 无增量 |
| openclaw | `a1573da3e8d8` 306,794B，增量在子页 |
| modelscope | `d44f493e88e5` 4,683B 空壳 |
| waytoagi | `58e89264c6d8` 232,450B 无增量 |

## 落地（4 个真独点）

1. **release 试用期两次回退**：launcher 记录 Gateway 启动；两次未 ready → 恢复 trial 升级前 state 文件并切回上一 release；ready 即结束；`--no-restart` 选 pending 但无两次回退；只有 Gateway 运行算 start（`--version` 不算），同 PATH 另一 profile 也算 → `wb-release-maintain` **1.76.0**。提升层：工作流 / 工具 / 可复用 Skill。
2. **Windows junction 先删后改名**：中间被杀会没有 link，但临时 `.openclaw.release-link-*` 仍指新 release；下次启动 rename 到位、下次 update 重建缺失 link → rel **1.77.0**。提升层：工具 / 工作流。
3. **Git 渠道语义 + 不动本地改动**：stable=最新非 beta tag；beta=优先最新 -beta、缺失或更旧回退 stable；dev=fetch main + rebase staged checkout；extended-stable 不支持 Git 且不改变 checkout；不要求 clean checkout、不覆盖本地编辑；candidate 校验 release worktree 仍匹配 commit → rel **1.78.0**。提升层：工作流 / 工具。
4. **dev 本地回放**：线性提交 rebase；local main 有 merge 就 merge 进 detached candidate（保住只在 merge 里的编辑）；源 checkout 不变；回放各有 10 分钟 deadline、可被 `--timeout` 缩短；超时=不带回放继续校验；shallow/无关历史跳过并告警；冲突回走更旧 candidate；中断停止 → `wb-execute-discipline` **4.031.0**。提升层：工作流 / 可复用 Skill。

## 复核
- 与 r1038C「控制面三态/sentinel」不重：那条讲**交接答复与完成信号**，本条讲**切过去之后的试用期与回退次数**。
- 与 r1039A「currentness」不重：那条讲**怎么判已是最新**，本条讲**渠道怎么选、本地改动怎么处理**。
- `_tools/verify_skill_index.py --fix` 通过。
