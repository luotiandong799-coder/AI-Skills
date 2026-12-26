---
name: wb-tool-governance
description: >-
  设计工具调用的执行管线治理：谁能拦、拦了能不能被撤、需要确认时怎么放行、参数能不能被改写、结果能不能被替换。用于给自己写工具/钩子/审批链、判断一个拦截点该放在管线的哪一段、排查"插件互相打架导致拦截失效"、设计一次性授权与结构化拒绝、确定内容替换与机密性边界。触发词：执行管线、pre-execute、post-execute、guard、守卫单调、allowed-once、一次性放行、参数不可改写、finalizeContent、工具结果替换、内容替换不是机密性策略。
version: 1.0.0
agent_created: true
module: EI
modules: EI,TI
---

# wb-tool-governance（工具调用执行管线治理）

**核心判断：拦截体系的可靠性不在"谁拦得狠"，而在管线的阶段顺序与每种决策的权限方向——放行可以是默认，拒绝必须不可撤销，改写参数必须有唯一权威。**

来源：`deepseek-ai/deepseek-harness`·`docs/subsystems/tools.md`（SHA `e09822597394d784db4dbcff4f258d3d3477d7ed`，2026-12-13 r1305A 经 GitHub MCP 实拉；逐串命中 `Its return type deliberately has no allow result` / `only 'allowed-once' proceeds` / `Arguments cannot be rewritten because history, audit, UI, and execution must agree` / `must be total and must not throw`）。本条只取管线的判据与权限方向，不搬其字段清单。

> **[kb-split-v2] 2026-12-26 两层索引改造**：原有 153 节 / 251549 B 正文已**逐字外置**到 `kb/` 下 5 个分片（单片 ≤60000 B，节不被切断），本文件只保留原始说明 + 分片索引。查法：先在本表定位片号 → `Grep` 该片 → 读 1 节。原文字未改、只换路径。

## 分片索引

| 片 | 文件 | 节数 | 字节 | 首节 | 末节 |
|---:|---|---:|---:|---|---|
| 1 | `kb/001.md` | 34 | 58,988 | r1305A-1 · 守卫只降不升：拒绝一旦发生，后面的插件都撤不回 | r1324C-1 · 提及是结构化引用：id 权威、label 只做展示，错误码由宿主映射而 |
| 2 | `kb/002.md` | 39 | 59,299 | r1326A-2 · 后台任务准入先问"有没有控制面"：无人能收/能停就不许启动，拆除抛错只 | r1426B-1 · 卡在"截止时间"上的交互，根因常是每次重启进程；常驻 worker + |
| 3 | `kb/003.md` | 39 | 59,711 | r1426B-2 · 补丁式配置会被"整体替换"吞掉；写盘冷却保留最后一次；加载标记与日志分 | r1490C-1 · 会话级环境覆盖是"临时注入"不是安全边界：备份不重放、分叉不跟随、重载 |
| 4 | `kb/004.md` | 37 | 59,449 | r1495C-2 · 容器校验要 fail-closed：九类畸形一律拒收，未知可选段反向必 | r1610C-2 · Lead 模式的硬门禁：Alma 会话直接删工具；Claude Cod |
| 5 | `kb/005.md` | 4 | 12,947 | r1611A-2 · 插件 manifest 的 permissions 只是告知不是安全边 | r1618B-3 · workspace direct-access 快路径：逐级路由回退、 |
