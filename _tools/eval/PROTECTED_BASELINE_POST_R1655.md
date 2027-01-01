# Post-r1655 受保护技能基线与 Carbon 校验

## 基线分层

- `_tools/eval/protected_tasks.json`：D3 历史实验冻结基线。保持原文件、原哈希和原实验记录不变。
- `_tools/eval/protected_tasks_post_r1655.json`：当前 main 的正式受保护技能基线，覆盖 r1655 已批准变更后的技能文件与完整目录树。
- `swap_runner.py` 默认使用 post-r1655 基线。复现历史 D3 实验时，必须显式传入 `--protected _tools/eval/protected_tasks.json`。

## Carbon 校验契约

新的 Carbon sign-off 必须包含 `protected_skill_checks`，其中记录：
1. post-r1655 基线文件路径、SHA-256 与 baseline_id；
2. 每个受保护技能的 `SKILL.md` 期望/实际 SHA-256；
3. 每个受保护技能目录树的期望/实际 SHA-256；
4. 每项匹配状态。

校验器会重新读取磁盘上的基线，并重新计算技能文件与目录树；只校验基线 JSON 自身哈希不足以通过。

## 迁移边界

- 旧 Carbon sign-off 保留为历史文件，不覆盖、不补签。
- 旧 sign-off 因缺少 `protected_skill_checks`，不再满足强化后的新签验契约。
- `post_r1655_protected_integrity_report.json` 是本地完整性验证报告，不代表 Carbon 已重新签署。
- 需要新的 Carbon referee 基于新证据独立复核后，才能形成新的正式 sign-off。
