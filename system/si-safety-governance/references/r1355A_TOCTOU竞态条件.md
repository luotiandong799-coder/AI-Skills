# r1355A · TOCTOU 竞态条件 / CWE-367（SI · 2026-12-15 实拉）

> 全文支撑 SKILL.md §r1355A。来源：MITRE CWE 官方 367 页（WebFetch 200 全文）+ h2security.io CWE-367（含 CISA KEV 真实 CVE）+ softwaresecurity.com Race condition glossary + itdef.net 中文 TOCTOU 词表 + csurface threat sensor，≥4 独立域逐字，均 2026-12-15。

## 一、定义与成立条件（独点1）

MITRE CWE 官方逐字：`The product checks the state of a resource before using that resource, but the resource's state can change between the check and the use in a way that invalidates the results of the check.`

- 别名：`TOCTTOU`（Time Of Check To Time Of Use）；`TOCCTOU` 是常见拼错但被有影响力文档沿用。
- 抽象级别 Base，ChildOf CWE-362（并发共享资源同步不当）；ParentOf CWE-363（race condition enabling link following）；关联 CWE-609 double-checked locking。
- 关键 Note 逐字：`TOCTOU issues do not always involve symlinks, and not every symlink issue is a TOCTOU problem.` —— 符号链接只是常见载体，不是定义本身。
- Research Gap 逐字：`Non-symlink TOCTOU issues are not reported frequently, but they are likely to occur in code that attempts to be secure.` —— 越"看起来在认真检查"的代码越容易中招。
- 判据：**TOCTOU 不是"忘了检查"，而是"检查与使用了两个独立动作、中间窗口可被攻击者改变状态"**。加更多检查代码不解决，必须消除窗口本身。

## 二、三类真实载体（独点2）

1. **文件系统符号链接**（经典）：CWE Example 2 setuid 程序 `access(file,W_OK)` 检查后 `fopen(file,"w+")`，两者都按**文件名**而非文件句柄操作，攻击者在两次调用间把 file 换成符号链接→以 root 权限操作本无权文件。PHP Example 3：`is_link()` 与 `file_get_contents()` 之间把真文件换成符号链接→读任意文件（且未记录访问，CWE-778）。
2. **时间戳/元数据检查**（Example 1）：`lstat()` 返回 mtime 后再 `printf` 再 `updateThings()`，`printf` 有延迟，文件可能已变——按 ctime/mtime 分支的逻辑在不同线程/进程下结论漂移。
3. **业务逻辑竞态**（非符号链接，被 CWE 明确点名为研究空白）：先 `SELECT` 查余额再 `UPDATE` 扣减、先查库存再下单、先查审批状态再放行——并发请求在检查与更新之间重叠，双花/超卖/绕过审批。softwaresecurity.com 逐字把 CWE-367 归入 `Preserve business invariants under concurrent requests`（余额/预约/审批在请求重叠时仍须成立，中途失败要重试）。

CISA KEV 真实在野（h2security 列 5 个）：CVE-2025-38352 Linux Kernel、CVE-2025-22224 VMware ESXi/Workstation、CVE-2024-30088 Windows Kernel（勒索软件）、CVE-2023-35311 Outlook 安全特性绕过——证明这是内核/虚拟化/邮件客户端级别的真实问题，非教科书玩具。

## 三、防御：把检查与使用合成一个原子操作（独点3）

- **★根本**：CWE 逐字 `The most basic advice for TOCTOU vulnerabilities is to not perform a check before the use.` —— 优先取消前置检查，把检查并入使用本身（单一原子系统调用）。
- **用句柄/描述符代替路径**：先 open 文件描述符，再对描述符检查与写入；重复按路径名查询每次可能指向不同目标。`O_NOFOLLOW`（不跟随符号链接）、`openat()`（相对目录打开）按 OS 可用性选用。
- **锁在检查之前**：CWE 逐字 `Ensure that locking occurs before the check, as opposed to afterwards, such that the resource, as checked, is the same as it is when in use.` 检查后才加锁无法保证检查对象=使用对象。
- **数据库用条件更新/事务**：不要 `SELECT 检查再 UPDATE`，改为带条件的单条 UPDATE（如仅在 qty≥1 时递减）；多语句用适当隔离级别+行锁的事务；配合指数退避重试应对序列化失败。
- **幂等键防重复执行**：支付/注册给每个请求唯一 key，保证每 key 只执行一次（softwaresecurity itdef 共同建议）。
- **临时文件安全创建**：`mkstemp` / `O_EXCL` + 私有目录，原子创建且 owner-only 权限，挡符号链接/硬链接/预创建文件攻击；`PrivateTmp`/protected_* sysctl 只是 backstop。
- **退路（都不行时）**：CWE 明确 `limit the amount of time between check and use` 与 `recheck the resource after the use` 都**不能根治**，只降低成功率/事后核验；不要把"缩短了窗口"写成"已修复"。
- **检测**：SAST 建数据流/控制流模型搜 source→sink 的脆弱模式（CWE 标 effectiveness high）；并发测试对同一请求同时发多次确认只有一次生效（仅测自己的环境）。

## 四、分工与误判

- vs `r1223A` IDOR/BOLA：都是"检查存在却没发挥作用"，但 IDOR 是授权对象可被改 ID 越权（无并发窗口），TOCTOU 是检查与使用之间的时间窗口被改变状态。
- vs `r906A` 路径遍历 CWE-22：遍历是 `../` 跳出目录的静态拼接，TOCTOU 是合法路径在检查后被掉包。
- vs `r896A` 命令注入 CWE-78：注入是把数据拼进命令串，TOCTOU 是时序竞争。
- vs 竞态 blanket term：CWE-367 专指 check→use 窗口；CWE-362 是并发共享资源同步不当的父类，范围更大。

## 五、落地 checklist（审查代码时）

1. 找出"检查"与"使用"是两次独立调用处（先查存在再 open、先 SELECT 再 UPDATE）。
2. 每处问：能否取消前置检查、合并为单一原子操作？
3. 文件场景：改用 fd/`O_NOFOLLOW`/`openat`/`O_EXCL`。
4. 数据库场景：改条件 UPDATE + 事务 + 行锁 + 重试。
5. 支付/注册：加幂等键。
6. 不能原子化：锁前置于检查；用后 recheck 仅作补充，不宣称已修复。
7. 测试：同一请求并发多次，断言只有一次生效。

触发词：TOCTOU、CWE-367、time-of-check time-of-use、TOCTTOU、race condition、竞态条件、符号链接竞态、O_NOFOLLOW、openat、mkstemp、O_EXCL、幂等键、条件更新、check-then-act。
