---
name: windows-ops-experience
display_name: Windows操作经验进化
version: 1.0.3
agent_created: true
description: 记录并演化 Windows 操作经验：对比历史成功率与耗时、沉淀高频复用流程与易错解法（不重复实现操控）。适用：Windows 任务复盘择优、查既往踩坑。不适用：直接执行操控（转 computer-use-windows / powershell-windows-cli）或通用记忆（转 mi-memory）。
module: SI
modules: SI
---

# Windows 操作经验与自进化引擎

> 本技能是 Windows 操控的**经验层**。操控"怎么做"在 5 个底层技能 + `system/computer-use-windows`；失败诊断在 `wb-debug-loop`；生命周期/权限在 `personal-ai-os`；跨 Agent 记忆在 `agent-guild`。本技能只负责：**把真实任务结果沉淀成可进化经验，并据此调整方法优先级。**

## 一、定位（不重复建设）

| 9 项需求 | 由谁承担 |
|---|---|
| 1 智能操控（桌面/软件/窗口/菜单/输入/文件，不依赖坐标） | computer-use-windows（引擎路由/控件识别/手层/应用层，2026-12-29 三合一） |
| 2 方式择优（软件直操/命令行/快捷键/鼠标 自动选最快最稳） | **本技能提供决策表**（见 §三） |
| 3 切换接续（多软件切换保持上下文与目标） | personal-ai-os §三 生命周期 + agent-guild |
| 4 失败换路（换法 + 记住易失败操作规避） | computer-use-windows（换路）+ **本技能（记住规避）** |
| 5 速度/错误记忆 | **本技能** |
| 6 重复自学习 | **本技能** |
| 7 越用越聪明 | **本技能** |
| 8 复盘优化 | **本技能** |
| 9 经验进化 | **本技能** |

## 二、经验库

- 存储：`experience.md`（与本技能同目录，跨项目持久）。
- 单条经验结构：`场景/任务 → 最优方法(含 why) → 易错点 → 历史失败原因+解法 → 优先级权重 → 验证状态(实测/待验证) → 更新时间`。
- 只记**跨任务可复用**的；一次性、纯项目噪音不记（与 meta/knowledge-governance 一致：更新旧知识而非无限新建）。

## 三、方式择优决策表（对应需求 2）

| 任务特征 | 优先方式 | 理由 |
|---|---|---|
| 批量 / 结构化 / 可重复 | **命令行（powershell-windows-cli）** | 快、稳、可验证、可脚本 |
| 目标有稳定控件/AutomationId | **控件级（computer-use-windows）** | 不依赖坐标，抗布局变化 |
| 文本输入（尤其中文） | **剪贴板 + 快捷键** | SendKeys 不支持非 ASCII，见 computer-use-windows |
| 无稳定控件 / 自绘 UI | **视觉 / OCR（computer-use-windows）** | 兜底 |
| 单点且坐标固定且低风险 | 鼠标点击 | 仅最后手段 |

## 四、闭环（对应需求 4–9）

**价值门（先过门，再动笔）**——只有满足任一条件才写经验库：
新方法 · 新坑 · 失败原因/解法 · 用户纠正 · 明显更快 · 明显更稳 · 跨任务可复用。
**普通成功操作不记录**（不因为"任务做完了"就复盘写库）。

```
任务完成 → 过价值门（不满足 → 不写）
→ 写入：问题 → 原方法 → 结果 → 新方法 → 实测依据 → 适用条件
→ 对比历史最优：新法更优 → 升优先级；旧法变慢/失效 → 降优先级
→ 高频操作沉淀为可复用流程（步骤清单）
→ 经验必须"实测验证"后才更新/替代旧法，无实测依据不升级旧经验
```

- **失败换路记忆**：某法失败 → 按 computer-use-windows 换路；把"易失败操作"记入经验库并标"规避"。
- **越用越聪明**：比较新旧方法真实结果，优者升、劣者降；跨软件/场景积累最佳经验。
- **经验进化**：后续真实结果持续修正；旧法变慢或软件变化即调整，新法验证后逐步替代旧法。

## 四·A · 入库闸门：先跑 `scripts/exp_lint.py` 再动库，权重字段是"升降优先级"唯一存储位

> 来源（2026-12-31 实拉本库 `experience.md`）：E1–E6 六条**全部没有「优先级权重」**，E3/E5/E6 还缺「场景」行；而 §二 声明了该字段、§四 又要求"新法更优→升优先级"。缺字段则升降无从落笔，闭环退化成只追加的日志。

1. **写库前**：`python3` + `scripts/exp_lint.py --plan <entry.md>`（严格模式，七字段缺一即 `STOP`），只有返回 `OK` 才允许改 `experience.md`。
2. **例行体检**：`--file experience.md`（宽松模式，历史条目缺字段记 `LEGACY_MISSING` 警告但不阻断）；决定整体迁移时再加 `--strict` 一次收口。
3. **权重写 0–1 数字**（`0.7` 可比较）；写「高/中/低」会被 `BAD_WEIGHT` 拒。降级改数字，不改描述。
4. **验证状态只认 `实测` / `待验证` 前缀**，口头判断会被 `BAD_STATUS` 拦。
5. **场景键取前 24 字去标点重复即 `DUP_SCENE`**：先更新旧条目，不新建同场景第二条。
6. **退出条件**：`STOP` 不入库并回报缺哪些字段；`OK` 才改库并把「更新」写成当天日期。

复核：`--self-test` 11/11（含 dup-id、dup-scene、权重越界、状态非法、宽松 legacy）。提升层：工具（可执行格式门）／工作流（价值门之后再卡一道结构门）。

## 五、纪律

- 更新前必须**实测验证**，不靠推测；无证据不推翻旧经验。
- **防膨胀**：先更新旧条目，不无限新建；经验越来越精，不是越来越多。
- 不重复实现操控方法，只引用底层技能。

## r1558C-3 · 卸载要分两档，且"你选择保留的"优先于"清干净"（来源：docs.openclaw.ai `releases/2026.12.13`（正文 20,862 B / sha256 dc3fa8fedaf1db0c，2026-12-23 r1558C 一手实拉）；逐串命中 `Protects default workspaces when you repeat a state-only uninstall` / `A workspace-only uninstall also stops if it would delete settings, credentials or chat history you chose to keep`）
- **★两档要分开命名**：**只清状态**（state-only）vs **连工作区一起清**（workspace-only）。混成一个"卸载"按钮，用户永远不知道自己会丢什么。
- **★重复执行也要安全**：反复跑 state-only 卸载时**不得动默认工作区**——幂等的前提是"第二次不比第一次多删"。
- **★保留项是硬闸**：workspace-only 一旦会删掉用户选择保留的 settings / credentials / 聊天历史，就**停在原地并说明会删什么**，不执行。
- **★判据**：清理脚本先打印"三张清单"——将删 / 将留 / 需确认；三张里出现同一路径就是设计错误。
- **★判重**：库内无"卸载"专节（`uninstall` 0 命中）；与 §r1551x 的"数字签名归属审计"分工（那条管找残留，本条管删之前的取舍），重叠约 15%。
- → **提升层**：工具（卸载/清理脚本的两档语义）／工作流（删前清单核验）。触发词：state-only uninstall、workspace-only、keep settings、idempotent uninstall。

## r1559C-3 · 崩溃循环：坏状态被持久化了，删掉问题组件也不会好——恢复要按"备份→关应用→删根因→清状态存储→重启"走（来源：同库 `docs/users/windows-truncation-recovery.md`（SHA 6429d3c45a6c1c5e80f796ba6333aabd102e1eb4，2026-12-23 r1559C 实拉）；逐串命中 `could not convert a single message before hitting truncation` / `a previous run stored a broken trajectory or tried to load too many skill instructions into one message` / `you already removed the offending skill but the app still reopens into the same error` / `Delete the stored browser database folders` / `Local Storage` / `Session Storage` / `IndexedDB` / `overflowBehavior: "error"`）
- **★症状读法**：启动即崩且**反复回到同一报错** = 不是本次输入的问题，是**上一次运行把坏状态写盘了**（坏 trajectory / 一条消息里塞了太多技能指令），启动时又被原子地重放。
- **★最反直觉的一条**：**已经把问题组件删了，应用仍然开进同一个错误**——因为损坏的是会话存储（`Local Storage` / `Session Storage` / `IndexedDB` 与应用的 AppData 同层目录），删组件不动这些。
- **★恢复次序固定**：① 先备份三处（浏览器 profile 目录、`%AppData%` 应用目录、`%USERPROFILE%` 下应用数据）→ ② **完全关闭**应用（不关就删会被写回）→ ③ 删问题组件 → ④ 删 `Local Storage`/`Session Storage`/`IndexedDB` 与应用侧同名目录 → ⑤ 清 `%TEMP%` → ⑥ 重启 → ⑦ 只装真正需要的，不要再全量装回。
- **★预防是"容量类失败必须显式报错"**：把每个 `SKILL.md` 拼进一条系统提示＝慢性溢出；装载器要设"每轮上限"并把溢出行为设成 **报错而不是静默截断**——静默截断会把"塞满了"伪装成"装完了"，还会把坏状态持久化下来。
- **★判据**：同一报错第二次出现就不再重试同一修法；先问"这个错误是不是上次失败留下的"，再问"这次输入对不对"。
- **★判重**：本文件 r1558C-3 讲卸载两档与保留闸（删之前取舍），本条讲**删完仍复发**的持久化状态与恢复次序；`崩溃循环` 在全库只出现在 openclaw 的断路器语境（不涉及状态存储清理），重叠约 20%。
- → **提升层**：工作流（Windows 桌面应用崩溃循环恢复次序）／工具（备份脚本与状态目录清单）。触发词：crash loop、broken trajectory、Local Storage、IndexedDB、clear temp、fail loudly on overflow。
