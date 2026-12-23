---
name: windows-ops-experience
display_name: Windows操作经验进化
version: 1.0.1
agent_created: true
description: >-
  Windows 操作经验与自进化引擎的知识底稿：沉淀每个 Windows 任务的最快/最稳做法、易错点、历史失败原因与解法，经验经实测验证后才更新。
module: SI
modules: SI
---

# windows-ops-experience · 知识底稿

## r1558C-3 · 卸载要分两档，且"你选择保留的"优先于"清干净"（来源：docs.openclaw.ai `releases/2026.12.13`（正文 20,862 B / sha256 dc3fa8fedaf1db0c，2026-12-23 r1558C 一手实拉）；逐串命中 `Protects default workspaces when you repeat a state-only uninstall` / `A workspace-only uninstall also stops if it would delete settings, credentials or chat history you chose to keep`）
- **★两档要分开命名**：**只清状态**（state-only）vs **连工作区一起清**（workspace-only）。混成一个"卸载"按钮，用户永远不知道自己会丢什么。
- **★重复执行也要安全**：反复跑 state-only 卸载时**不得动默认工作区**——幂等的前提是"第二次不比第一次多删"。
- **★保留项是硬闸**：workspace-only 一旦会删掉用户选择保留的 settings / credentials / 聊天历史，就**停在原地并说明会删什么**，不执行。
- **★判据**：清理脚本先打印"三张清单"——将删 / 将留 / 需确认；三张里出现同一路径就是设计错误。
- **判重**：库内无"卸载"专节（`uninstall` 0 命中）；与 §r1551x 的"数字签名归属审计"分工（那条管找残留，本条管删之前的取舍），重叠约 15%。
- → **提升层**：工具（卸载/清理脚本的两档语义）／工作流（删前清单核验）。触发词：state-only uninstall、workspace-only、keep settings、idempotent uninstall。

## r1559C-3 · 崩溃循环：坏状态被持久化了，删掉问题组件也不会好——恢复要按"备份→关应用→删根因→清状态存储→重启"走（来源：同库 `docs/users/windows-truncation-recovery.md`（SHA 6429d3c45a6c1c5e80f796ba6333aabd102e1eb4，2026-12-23 r1559C 实拉）；逐串命中 `could not convert a single message before hitting truncation` / `a previous run stored a broken trajectory or tried to load too many skill instructions into one message` / `you already removed the offending skill but the app still reopens into the same error` / `Delete the stored browser database folders` / `Local Storage` / `Session Storage` / `IndexedDB` / `overflowBehavior: "error"`）
- **★症状读法**：启动即崩且**反复回到同一报错** = 不是本次输入的问题，是**上一次运行把坏状态写盘了**（坏 trajectory / 一条消息里塞了太多技能指令），启动时又被原子地重放。
- **★最反直觉的一条**：**已经把问题组件删了，应用仍然开进同一个错误**——因为损坏的是会话存储（`Local Storage` / `Session Storage` / `IndexedDB` 与应用的 AppData 同层目录），删组件不动这些。
- **★恢复次序固定**：① 先备份三处（浏览器 profile 目录、`%AppData%` 应用目录、`%USERPROFILE%` 下应用数据）→ ② **完全关闭**应用（不关就删会被写回）→ ③ 删问题组件 → ④ 删 `Local Storage`/`Session Storage`/`IndexedDB` 与应用侧同名目录 → ⑤ 清 `%TEMP%` → ⑥ 重启 → ⑦ 只装真正需要的，不要再全量装回。
- **★预防是"容量类失败必须显式报错"**：把每个 `SKILL.md` 拼进一条系统提示＝慢性溢出；装载器要设"每轮上限"并把溢出行为设成 **报错而不是静默截断**——静默截断会把"塞满了"伪装成"装完了"，还会把坏状态持久化下来。
- **★判据**：同一报错第二次出现就不再重试同一修法；先问"这个错误是不是上次失败留下的"，再问"这次输入对不对"。
- **判重**：本文件 r1558C-3 讲卸载两档与保留闸（删之前取舍），本条讲**删完仍复发**的持久化状态与恢复次序；`崩溃循环` 在全库只出现在 openclaw 的断路器语境（不涉及状态存储清理），重叠约 20%%。
- → **提升层**：工作流（Windows 桌面应用崩溃循环恢复次序）／工具（备份脚本与状态目录清单）。触发词：crash loop、broken trajectory、Local Storage、IndexedDB、clear temp、fail loudly on overflow。
