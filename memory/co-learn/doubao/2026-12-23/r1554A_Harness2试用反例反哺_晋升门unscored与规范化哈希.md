# r1554A 学习留痕：Harness² 新机制实测反例反哺（unscored 非对称门 / 规范化哈希 / 沙箱证据回收）

- 日期：2026-12-23
- 触发背景：用户要求“先尝试一下新 skill”（试用 r1533A 内化的 Harness² 四条机制），随后告知 Windows 本地端上线（“现在本地了”），按既定链路将试用中**本地实跑验证**的 3 个方法层修正回写技能库并三端同步。
- 与常规外部信源轮不同：本轮信源是**本机受控实验**（Python 3.12.11 stdlib 沙箱，子进程真实执行 harness 脚本 + 独立 oracle 判分），所有数字均可在试验目录一键复跑核实，非凭印象转述。

## 一、实验与核验锚点
- 试验脚本：云主机 `/home/user/Doubao/chats/38461091328381186/harness2-skill-trial/run_all.sh`（清空 `runs/`、`promotion_store` 后从零跑 5 个阶段）。
- 最终输出：`VERIFY_ALL_PASSED` / `ALL_PHASES_OK`。
- 原版口径复核：GitHub `google-research/harness2` commit `6868817518876de8fd170c6a8354daca273b6191` 的 `harness2/core/ledger.py`（`expected_rollouts(k)=4k`、`expected_sessions(k)=3k`、`assert_identity` 先查重复 label）与 `docs/EXPERIMENTS.md`（parallel 模式 k base 参考 + k INV + k DOM + k composition）。
- 双键查重（写入前全库检索）：
  - `inc_unscored` / `最小配对数` / `unscored 对`：均 0 命中（与 r1492C-3 仅“unscored 不进分母”不重复）。
  - `PYTHONHASHSEED` / `sorted(set`：均 0 命中（与 `vi-fact-verification` 回执规范化序列化边界已注明）。
  - `TemporaryDirectory` / `临时目录销毁`：均 0 命中（与 r1505C-1 状态≠任务成功区分：本条管评测 harness 的临时目录存活期读取时序）。

## 二、三点落地表

| 编号 | 落点技能与版本 | 独点 | 提升层 | 关键实测证据 |
|---|---|---|---|---|
| r1554A-1 | `meta/knowledge-governance` 1.21.0 → 1.22.0 | 晋升配对门 unscored 双侧非对称处理（候选 unscored 拦截 / 现任 unscored 只剔配对差分母并记 `inc_unscored_cand_ok`）+ 最小 graded 对数下限（筛选 ≥4、held-out ≥2） | 工作流 / 可复用 Skill | 一刀切 `s_unscored==0` 误拒 `agg1`（筛选 Δ=0.761905、CI 下限 0.650139）；修正后 `agg1` 晋升 gen 1；`agg2` 因 held-out H4 `float('abc')` 崩溃 `heldout_cand_unscored_blocked=1` 被正确拒绝且 `active.json` 字节不变 |
| r1554A-2 | `engineering/wb-artifact-verification` 2.606.0 → 2.607.0 | 内容寻址/哈希指纹前必须递归归一化 `set → sorted(list)` 再规范化 JSON；`sort_keys=True` 不排 list；跨不同 `PYTHONHASHSEED` 子进程复算验收 | 工具 / 工作流 | 未排序 `set` 导致同一 `negative_result` 跨进程生成 `78fa801955598d6a` 与 `94fc58369e4c00cf` 两个文件；`sorted` 后跨进程文件名、字节与 `st_mtime_ns` 完全一致 |
| r1554A-3 | `engineering/wb-agent-evaluation` 1.286.1 → 1.287.0 | 评测 runner 证据回收必须在 `TemporaryDirectory` 存活期内；`rc=0`、产物 JSON 可解析、`has_grade` 三道闸分离；逻辑 R 计数与判分分母分离 | 工具 / 工作流 | 初版 runner 在 `with` 退出后才 `exists()`，导致 2 次基线 `rc=0`、空 stderr 却被误判“未产出” unscored；移入 `with` 内后基线正常出分（task_main 0.0，GBK 崩溃样本仍如实记 unscored） |

## 三、主实验顺带核验的 r1533A 既有机制结论（备查，不重复计点）
- 账本冷跑 `R=8 / P=6 / session_attempts=7` 通过；`R=8,P=6` 数量达标但标签重复仍抛 `BudgetError`（含 `DUPLICATE labels`）。
- 补丁门 `dom2` 两次 `<40` 字符正文未过静态校验 → `fell_back=True` 继承 base（`kept_base=False`）；`kept_base=True`、重试恢复清除越界文件均单独断言通过。
- rollout 三证 5 场景：`real_exec_count=4, reuse_count=1`，账本 `cached` 标记 `[False, True, False, False, False]`。

## 四、正文预算下沉记录
- `meta/knowledge-governance`：旧小节下沉至 KB 同名小节，正文 491 行。
- `engineering/wb-artifact-verification`：旧小节下沉至 KB 同名小节，正文 487 行。
- `engineering/wb-agent-evaluation`：旧小节下沉至 KB 同名小节，正文 487 行。
- 新增 3 个 `## r1554A-x` 均已在各自 `references/knowledge-base.md` 写入同名 `##` 小节。
