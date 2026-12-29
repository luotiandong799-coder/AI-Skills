---
name: git-repo-recovery
description: '对损坏的本地 .git 做只读取证（reflog 线索）、区分 refs 丢失与 pack 损毁、保工作树重建及历史敏感文件清除审计。适用：fatal: not a git repository 或 fsck 报 pack 损毁。不适用：GitHub 网络连不上/push 超时（转 github-ssh-over-443）。'
version: 1.2.5
agent_created: true
module: OI
modules: OI,SI
---

# git-repo-recovery（本地 .git 损坏的取证与恢复）

来源：2026-09-18 实测事故（`ph_nv9z8jpcc668\skills` 仓库，Windows + Git 2.55）。当时 `.git/refs/`、`packed-refs`、`objects/pack/*.pack` 全部消失，松散对象只剩 6 个，所有 git 命令报 `not a git repository`。**工作树文件一个没丢**，按下面流程 15 分钟内无损恢复。

## 症状识别
- `fatal: not a git repository (or any of the parent directories)`
- `git fsck` 刷屏 `error: failed to load pack entry` / `unable to read`
- `git log` / `git rev-parse` 报 `ambiguous argument ... unknown revision`
- 明明 `ls .git` 看得到目录，git 就是不认

## 判定流程（现场快照/参数卡 → 五字段，按序算，不得跳步）
先校验输入齐备：pack 状态、refs/packed-refs 状态、done 阶段集、status+diff 读数、推送三事实（是否在 lease 推送审核 / 祖先 rc / 是否改写历史及前后 tree 是否一致）、三验收读数。缺项先补齐或显式拒绝，禁止猜值。
1. recovery_mode：pack 丢失只剩 idx → `reclone_git`（refs 在也一样）；pack 在 + refs/packed-refs 任一在 → `healthy_refs`；pack 在 + refs 与 packed-refs 全丢 → `in_place_refs`。
   - 唯一例外：pack 与 refs 都在时，若 fsck 分类读数给出 corrupt/missing 条数非零 → `repair_objects`（局部对象损坏，不是整仓丢失）；该读数缺失时仍判 `healthy_refs`，但不得据此断言"对象完好"——`healthy_refs` 只表示 refs 没丢。
2. next_action = 该 mode 流水线里第一个未完成阶段：`healthy_refs` 为 forensics→三验收（跳过 remote_checked/restored）；`in_place_refs`/`reclone_git` 为 forensics→remote_checked→restored→三验收；`repair_objects` 为 forensics→remote_checked→restored→三验收（restored 阶段取 `repair_local_objects`）。映射：缺 forensics=`run_readonly_forensics`，缺 remote_checked=`verify_remote_health`，缺 restored=`restore_dotgit_keep_worktree`（`repair_objects` 时为 `repair_local_objects`），都完成=`run_three_acceptance_checks`。
   - 唯一覆盖：仅当算出的已是 `run_three_acceptance_checks` 且 status 成片 M 而 diff 未跑 → 改 `triage_diff_before_reset`；算出的是取证/远端/重建阶段时不覆盖。
3. status_action（独立于 next_action）：无成片 M=`none`；有 M 且 diff 未跑=`check_diff_first`；有 M 但 diff 无内容=`refresh_index_add`；有 M 且 diff 有真实内容=`keep_and_inspect`（禁 reset --hard）。
4. can_push_now = 在 lease/敏感改写推送审核 且 祖先检查 rc=0 且（未改写历史 或 改写前后 tree 一致）；否则 false，不在推送环节恒 false。与 fsck/验收结果无关，不得因验收未过而置 false。
5. recovery_accepted = fsck_ok && head_eq && status_ok（三项全真才真），与 done、推送事实无关。
输出 `{"recovery_mode":…,"next_action":…,"status_action":…,"can_push_now":…,"recovery_accepted":…}`；交付前复核：mode 合 pack/refs 判据、next_action 属本 mode 流水线（仅允许上述覆盖）、两布尔各自独立重算一次。

## 第一步：只读取证（别动任何东西）
```bash
ls -la .git/                                  # 结构还在吗
cat .git/HEAD
ls .git/refs/ .git/refs/heads/ 2>&1           # refs 在不在
cat .git/packed-refs 2>&1
ls -la .git/objects/pack/                     # ★ 关键：.pack 是否还在
find .git/objects -type f -not -path "*/pack/*" | wc -l   # 松散对象数
tail -n 20 .git/logs/HEAD                     # ★ reflog 常幸存 → 时间线 + 最后状态
cat .git/FETCH_HEAD 2>&1                      # 上次 fetch 若成功，这里有效
git fsck --no-progress 2>&1 | tail -5         # 报错本身就是证据
```

判读：

| 现象 | 含义 | 处置 |
|---|---|---|
| `refs/` 或 `packed-refs` 没了，`objects` 完好 | 只是引用丢失 | 可原地重建 refs 指向 reflog 里的 sha，成本最低 |
| `objects/pack/*.pack` 没了（只剩 `.idx`） | 对象库损毁，本地历史不可恢复 | 走"从远端重取" |
| `FETCH_HEAD` 有效 | 上次 fetch 成功，远端可达 | 直接用它对比 sha |

**reflog（`.git/logs/HEAD`）是最重要的幸存线索**：它记录每次 HEAD 移动的时间、old/new sha、动作（commit/reset/…），既能定位损坏时间窗，也能在 refs 全丢时提供 sha 让 git 恢复对象。

## 第二步：先问远端，别急着重装
```bash
gh api repos/<o>/<r> --jq '{visibility,pushed_at,size}'
gh api repos/<o>/<r>/commits/main --jq '{sha:.sha,date:.commit.committer.date}'
curl -s -o /dev/null -w "%{http_code}\n" "https://api.github.com/repos/<o>/<r>/contents/<已知文件>"
```
远端 200 = 远端健康 → 本地恢复的验收基准就是它的 sha。

## 第三步：恢复（保留工作树，只换 .git）
工作树里的源码通常没坏，坏的是 `.git`。**不要删工作树重 clone**——那会丢未提交改动和临时产物。

```bash
mv .git .git.broken-<日期>            # 1. 残骸留证，别 rm（reflog 还要看）
git clone <remote> /tmp/reclone       # 2. 全新 clone 到临时目录
mv /tmp/reclone/.git .git             # 3. 只把 .git 装回来
git rev-parse --is-inside-work-tree   # 4. 校验
git rev-parse HEAD
git fsck --no-progress --no-dangling  # 期望 rc=0
git status --short
```

### 装回 `.git` 后的三个必查坑
1. **索引丢失 → 之前的 `git rm --cached` 全部失效**：那些"已取消跟踪"的文件会重新出现在 status 里成待删除项。用 `git add -A <paths>` 补齐暂存再提交。
2. **stat 假脏**：新 clone 的索引与旧工作树的 stat 缓存对不上，`git status` 会报一堆 `M`。`git diff --stat` 一跑就消失的 = 假脏，不是真改动。**真假甄别必须看 `git diff` 内容，不能只看 status**；`git add <paths>` 刷新缓存即可。
3. **`core.autocrlf=true` 会让 checkout 写出 CRLF**：`.gitattributes` 只锁 `*.md text eol=lf` 时，`.txt` 等类型会被写出 CRLF，与另一份 LF 副本 diff 不一致。检测**必须二进制读**：
   ```python
   open(f, "rb").read().count(b"\r\n")   # 正确
   # io.open(f, encoding='utf-8').read() 走 universal newlines，\r\n 被读成 \n，永远测不出
   ```
   要让副本逐字节一致：在该仓库 `git config core.autocrlf false` 后重新 checkout 相关文件。
   根治：`.gitattributes` 补 `*.txt text eol=lf`。

## 第四步：收尾与验收
三个信号齐了才算恢复完成：
- `git fsck --no-progress --no-dangling` → **rc=0**
- `git rev-parse HEAD` → **等于远端 sha**
- `git status --short` → **干净**（或只剩你预期的差异）

然后把残骸 `mv` 出工作树留档（不要留在仓库里）。记录"损坏时间窗 + 当时在跑什么"；**原因查不出就写"未定论"，不要编一个原因**。

### 多副本一致性核对（live + 镜像）
```bash
diff -rq <live>/ <mirror>/                    # 快速全局比对
# 逐文件核对（含中文名，别漏）
cd <live> && find . -type f | while read -r f; do
  diff -q "$f" "<mirror>/$f" >/dev/null 2>&1 || echo "DIFF: $f"
done
```
`diff` 报不一致时，**先用二进制确认是不是纯行尾差**，再决定改哪边——不要默认内容是坏的。

## 局部对象损坏（corrupt / missing）：先分 dangling，再走三级修复阶梯

整仓 refs/pack 都在、`git log` 也能跑，但个别对象坏了——这既不是 `healthy_refs`，也**不必**reclone。判读与修复按下面三步（2026-12-29 在 Git 2.34.1 与 2.55 上逐条实测，脚本见 `scripts/test_partial_object_repair.py`）。

### 判读三分
| fsck 输出 | 含义 | 处置 |
|---|---|---|
| `dangling commit/tree/blob`（含 `unreachable`） | reset/amend/rebase 后的孤立对象，**正常残留** | 不处置；**不得**据此判损坏或重建仓库 |
| `object corrupt or missing` / `inflate: data stream error` / `unable to parse header` | 真损坏：对象文件存在但读不出，或引用它的对象来了而它没来 | 进下面的修复阶梯 |
| `broken link from tree … to blob …` | 父对象在、子对象丢 | 同上（按缺失对象处理） |

- 分类命令：`git fsck --no-progress 2>&1 | grep -v dangling`——把噪声筛掉后剩下的才是损坏；`git fsck` 有真损坏时 **rc≠0**（实测 2.34.1 返回 3），全干净 rc=0。
- **`git cat-file -e <sha>` 不能用来判损坏**：它只看"这个名字在不在本地"，损坏对象照样 rc=0（实测）；判可读性必须 `git cat-file -p <sha>`（损坏时 rc=128，实测）或直接看 fsck。
- **默认 fsck 把 reflog 当可达**：reset/amend 掉的旧提交默认根本不出现，要 `git fsck --unreachable --no-reflogs` 才列出来（实测）。所以"默认 fsck 干净"只说明没有损坏且没有孤儿 ref 之外的问题，不代表没有孤立对象；反过来"看到 dangling"也不等于损坏。

### 修复阶梯（由轻到重，前一级成功即止，每级后都重跑 fsck 复检）
1. **工作树重写（无网络、不改历史、最快）**：损坏对象若是某受跟踪文件的当前版本——
   `git hash-object <file>` 取本地对象 sha，**必须与 fsck 报错里的 sha 完全相等**（不等说明内容已变，跳第 2 级）；
   `chmod u+w .git/objects/<xx>/<rest> && rm -f` 删坏对象 → `git hash-object -w <file>` 按工作树重写该对象 → `git fsck --no-progress | grep -v dangling` 不再报它、`git cat-file -p <sha>` rc=0。工作树没坏时这一级就够了。
2. **原地重取 `git fetch --refetch`（Git ≥ 2.36，实测 2.34.1 报 `unknown option 'refetch'`）**：
   ```bash
   git config gc.auto 0                       # 关掉后台 auto-gc，避免 fetch 中途被打断
   rm -f .git/gc.log                          # 存在 gc.log 会让 fetch 以 128 退出
   git config fetch.negotiationAlgorithm noop
   rm -f .git/objects/<xx>/<rest>             # 先删掉损坏的松散对象
   git fetch --refetch <remote>               # 绕过 have/want 协商，按全新克隆重取全部对象
   ```
   - `--refetch` 只重取**当前 ref 可达**的对象；损坏对象若已被后续提交淘汰、不再可达，不重取属正常，判据是可达对象 fsck 不再报错。
   - 本仓库/相邻技能的等价表述：Git 2.36 发布说明原文 "`git fetch --refetch` learned to fetch everything without telling the other side what we already have, which is useful when you cannot trust what you have in the local object store."
3. **退回整仓重建**：Git < 2.36、远端不可达、或损坏在 `.pack`/`.idx` 本身 → 才走 `reclone_git`（保工作树，见第三步）。

修复完成后再进三验收；`recovery_accepted` 仍按原公式（fsck_ok && head_eq && status_ok），不因"已修复"提前置真。

## 反模式
- 一报 `not a git repository` 就删 `.git` 重 clone → 丢掉 reflog（唯一取证线索）和所有未提交内容
- 看到大量 `M` 就 `reset --hard` → 可能把真改动一起冲掉；先 `git diff` 定性
- 在损坏的仓库里跑 `git gc` / `git repack` → 可能把残骸也清掉，**先取证**
- 把"refs 丢失"和"pack 丢失"当一回事 → 前者可原地救，后者只能从远端重取
- 只测一次就宣布"修好了" → 必须 fsck + HEAD 对比 + status 三查
- 恢复完就说"原因肯定是 X" → 无证据就写未定论
- 把 fsck 的 `dangling`/`unreachable` 当损坏 → 无谓重建仓库；真损坏只看 `corrupt`/`missing`/`broken link`
- 局部对象坏掉就只跑一次普通 `git fetch`，没修好便下结论"远端也坏了" → 协商认定引用它的提交已在本地，不会重发该对象（实测 2.34.1：fetch 后 `cat-file -p` 仍 rc=128）；要重取必须 `--refetch`
- 用 `git cat-file -e` 判"对象在不在" → 损坏对象照样 rc=0，假阴性

## 敏感内容：从历史里彻底清除（2026-09-18 实测）

### 先审计，别猜谁敏感
一次 `cat-file --batch-all-objects --batch` 流式扫全部 blob（**别用每个 blob 一个 subprocess，会被超时杀**；也别往 `--batch` 的 stdin 一次性灌全部 SHA，会因 stdout 满而**管道死锁**）。同时列出 `rev-list --objects --all` 的全部历史路径。
经验数据：1526 个 blob 里，8 处"像手机号"经上下文核对全是第三方文档的 E.164 样例，`key=` 赋值全是代码样例——**只看正则命中会误判，必须回到上下文**。

### 抹除与推送（必须按顺序）
```bash
git bundle create ../bk.bundle --all          # 1. 回滚网：bundle 含全部旧历史
git fetch origin main && git reset --hard FETCH_HEAD   # 2. 对齐最新 tip
git clone <repo> <tmp>/rewrite && cd <tmp>/rewrite     # 3. 全新 clone 里改写
python git-filter-repo --force --filename-callback '
  if filename == b"私密文件.md": return None
  if filename.startswith(b"private/") and not filename.startswith(b"private/public/"):
    return None
  return filename'
# 4. 校验 HEAD 树哈希与改写前完全一致（= 零附带损伤）→ 再推
git push --force-with-lease=refs/heads/main:<观察到的远端 sha> <remote> main
```
- **工具获取**：本机 `git filter-repo` 命令未必存在 → 取单文件脚本 `curl -H "Accept: application/vnd.github.raw" https://api.github.com/repos/newren/git-filter-repo/contents/git-filter-repo`（raw.githubusercontent.com 被墙时用 contents API），托管 python 直接跑。
- **必须用 `--force-with-lease`**：有他人也在推时，远端 tip 会变，普通 `--force` 会无声覆盖对方成果；带租约会自动拒绝。把"对齐 → clone → 改写 → 校验 → 推送"压在**一条命令里**执行，缩短竞态窗口。
- **⚠️ 但 lease 不等于安全（2026-09-18 亲测踩坑）**：`--force-with-lease` 只担保"远端 tip 等于你观察到的那个值"，**不担保你的分支包含它**。情形：你基于旧基线 A 提交了 C，期间别人推了 B；你观察到的远端是 B，于是 lease 通过，而你的推送会把 **B 整会从分支上抹掉**，且 git 只提示 `(forced update)`、不报错。
  - **硬校验**：推送前必须 `git merge-base --is-ancestor FETCH_HEAD HEAD`（为真才可推；否则先把 FETCH_HEAD merge/rebase 进来）。
  - **补救（亲测有效）**：正因为 GitHub 保留不可达对象，被抹掉的提交**还能救回** —— `git fetch origin <被覆盖的 sha>` 把它取回本地，再在**干净克隆**里 `git merge <sha>` 后用**非强制**推送即可完整恢复。若发现被抹掉，立刻先在 GitHub 上确认该 SHA 仍返回 200（`commits/<sha>`），再动手。
- **验收三查**：① 前后 `HEAD^{tree}` 完全一致；② `git log --all --full-history -- <被删路径>` 命中 **0**；③ fsck=0、技能/文件数一个不少。空提交会被自动剪枝，提交数变少属正常。

### ★反直觉：force push 之后，旧内容照样能读
GitHub **保留不可达对象**，只要知道确切旧 commit SHA 就还能匿名访问：
```bash
curl -s -o /dev/null -w '%{http_code}' \
  "https://api.github.com/repos/<o>/<r>/contents/AGENTS.md?ref=<旧sha>"   # 实测 → 200
```
即 **force push 不等于清除**，只等于"没有 ref 指向它、不易被发现"。彻底清除只有两条路：**删库重建**、或**改名置换**（新建干净仓库 → 推送 → 旧库改名 → 新库改成原名 → 删旧库）；等 GitHub 自动 GC 时间不可控。删除前务必确认 bundle/本地副本完好。

### 反向操作：layout 变了怎么办
多副本（live + 镜像）在历史重写后都要各自 `reset --hard FETCH_HEAD` 再 `checkout -f HEAD -- .`；**reset 不重写"归一化后内容一致"的文件**，有残留时先 `rm` 再 checkout（见上文坑 3）。

## 与相邻技能的分工
- **网络层**（连不上 / push 超时 / 被墙）→ `github-ssh-over-443`
- **本地 `.git` 损毁**（本技能）→ 取证 + 从远端重取 + 验收
- **修复是否真的生效**（补丁级验证）→ `wb-artifact-verification`

## r1525C-1 · 迁移的六条硬规矩：先验证再改写、回执可追溯、新值优先、独立迁移不互相阻断而修复失败必须中止（来源：docs.openclaw.ai `cli/doctor/state-migrations`，2026-12-22 r1525C 实拉；逐串命中 `records a migration receipt` / `Existing SQLite values win` / `Independent migrations continue` / `Repair failures` / `Malformed sources are skipped` / `verified backup` / `.migrated.<sha256>.<unique-id>` / `Not imported` / `run its migrations first`）

- **★单源迁移四步固定**：校验源 → 写入并**回读验证**新格式 → 记一条迁移回执 → 归档或删除源。缺"回读验证"就等于把"写成功"当"写对了"。
- **★归档要带内容哈希和唯一 id**：命名 `<source>.migrated.<sha256>.<unique-id>`，事后能查出"是哪一次迁移把这份文件搬走的"。
- **★冲突时新值优先**：已存在的新格式值胜过旧的遗留值，迁移不覆盖更新过的东西。→ 判据：迁移脚本默认"旧值覆盖新值"是灾难，方向必须反过来。
- **★失败分级不是一刀切**：**独立迁移之间互不阻断**（一个源卡住，其余继续），但**修复失败必须中止整个流程**，不能降级成一条警告了事。
- **★畸形源跳过并告警，恢复原文只能来自"已验证的备份"**：不要就地猜编码或猜结构；重写敏感数据（凭证、会话行）前先做已验证备份并报出备份位置。
- **★明确"不导入"也是一种结果**：不迁移的源保留原文件，并指路"先去把它的迁移跑完"，而不是静默丢弃。
- **判重**：库内 `迁移回执` · `现有值优先` 均 0；与 §r1524C-1（删除验收）不同轴——那条管删，本条管搬。**提升层**：工作流（数据/技能库迁移流程）／可复用 Skill（迁移六问清单）。触发词：迁移、回执、现有值优先、畸形源、已验证备份、不导入。

## r1536C-2 · "提交丢了"多半是克隆形态的假象：共享克隆里 git 只看本地对象，浅克隆的 worktree 还会拒深度参数（来源：docs.openclaw.ai `tools/exec.md`，28,157 B，2026-12-22 r1536C 实拉；逐串命中 `OpenClaw adds a Git wrapper to the agent's PATH` / `It is not a security boundary` / `git cat-file -e/-t` / `git rev-parse --verify` / `git merge-base --is-ancestor` check only local objects / `git fetch origin <sha> --negotiation-tip=origin/main` / `git rev-parse --verify <sha>^{commit}` / `Put -- before paths and use a narrower path` / `Heavy commands in the same clone wait up to 30 seconds for each other` / `In clones with linked worktrees that share .git/shallow, git fetch and git pull refuse --depth, --deepen, --shallow-since, --shallow-exclude, --unshallow, and --update-shallow` / `Shared partial clones also refuse --no-filter` / `For a second checkout, use git worktree add` / `openclaw doctor --fix`）

- **★现象一："某个提交像是丢了"**：`git cat-file -e/-t`、`git rev-parse --verify`、`git merge-base --is-ancestor` **只检查本地对象**——partial clone 里远端有、本地没拉过的提交，这三个命令统统说"没有"，看起来像历史被改写。正确验法是**先按提示拉那一个对象**：`git fetch origin <sha> --negotiation-tip=origin/main`，再 `git rev-parse --verify <sha>^{commit}` 复核。→ 判据：**"查不到"要先分"本地没有这个对象"和"这个提交不存在"**，前者是拉取问题，不是历史问题。
- **★现象二：历史/嫌疑命令因"文件缺失"中断**：不是仓库坏了，是 path 过滤把对象裁掉了。加 `--` 再给**更窄的路径**，或用 `--since`、或给 `blame` 一个修订区间。→ 判据：**partial clone 下的路径查询要显式收窄**，别用全仓路径扫。
- **★现象三：命令"卡住"**：同一克隆里的重命令会**互相排队，最多等 30 秒**——不是死锁，是包装器在避免共享克隆被并发拖死。→ 判据：**共享克隆里的"慢"是排队语义**，重试只会加长队列。
- **★现象四：深度/浅克隆参数被拒**：在**共享 `.git/shallow` 的 linked worktree** 里，`git fetch`/`git pull` 会拒绝 `--depth`、`--deepen`、`--shallow-since`、`--shallow-exclude`、`--unshallow`、`--update-shallow`；**共享 partial clone 还会拒 `--no-filter`**。去掉这些参数再拉；要更老的历史跑 `openclaw doctor --fix`。→ 判据：**"参数被拒"是共享状态的结构限制，不是权限问题**。
- **★要第二个检出就用 `git worktree add`**，别在同一目录再 clone 一份——包装器明确说它**不是安全边界**，它的作用只是避免 partial clone 里的慢下载、并让共享克隆里的重命令排队。
- **与既有条分工**：`system/git-repo-recovery` 现有内容管 **`.git` 真损坏**（refs/pack 丢失、`not a git repository` 却有 `.git`）的取证与恢复；本条管 **`.git` 完好但"看起来丢了"** 的四类假象（重叠约 25%）。**提升层**：工具（`--negotiation-tip`、`--`、worktree）／工作流（"提交丢了"的四步分诊：先判本地有没有对象 → 再判路径过滤 → 再判排队 → 再判 shallow 参数）／可复用 Skill（把"查不到"拆成"没拉到 / 被裁掉 / 在排队 / 参数不合法"）。触发词：partial clone、commit seems missing、negotiation-tip、rev-parse --verify、merge-base --is-ancestor、--shallow-exclude 被拒、30 秒排队、git worktree add、共享克隆不是安全边界。
