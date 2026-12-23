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
