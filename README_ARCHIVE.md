# 云端豆包学习积压只读审计归档（BACKLOG-AUDIT-20261228）

- 来源：豆包云端运行环境（账号 会飞的生菜）一次性只读审计任务，2026-12-28 13:37–13:45 CST (+0800)。
- 审计模式：只读（未删除/移动原文件，未修改/未推送 main；仅 git fetch 读取远端）。
- 归档压缩包原名：`cloud_backlog_audit_20261228.tar.gz`，大小 6,168,038 字节，sha256 `d1ddbd384cbd980d40cca531ffce8b0bce6f7f60ef9a7b0e358aef4e55ef420e`（本分支内容为该包解压后的文件，并另附 SHA256SUMS.txt）。
- 内容：`manifest.json`（机器可读清单）、`autolearn_copy/`（云端 `~/Doubao/chats/auto-learn/` 99 个顶层文件原样副本，其中 61 个 patch 共 7,185,384 B）、`git_text/`（两仓 git 状态文本 + sources 清单）、`repos/repo1_patches/`（repo1 未推 47 提交对应的 46 个 format-patch，缺 1 个 merge 无树差异）、`repos/repo_1_unpushed_thin.bundle`（1,396,058 B，sha256 `4af717ae243fd7e7546bfc4b5a85d84898e64cb9843583f00dd92bebb1dd61b3`）。
- 说明：本分支为归档只读分支，不并入 main。
