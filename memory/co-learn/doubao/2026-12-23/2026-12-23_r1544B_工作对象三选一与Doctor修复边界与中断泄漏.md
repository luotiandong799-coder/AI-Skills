# r1544B · 21站第二次重拉（15站可达）+ 深挖 10 页 → 3 独点落地

- 日期：2026-12-23（周三，UTC+8）
- 逐站重拉结果：**15 站 200 / 6 站失败**，与 A 轮站点集一致（langflow 仍 503、make 与 skillsmp 403、agentskills 503、fullstack 与 xiaobao 域名不解析）；modelscope 仍 21B 空壳。**本轮逐站重新请求，未复用 A 轮结论**。
- 深挖 10 页（与 A 轮不重复）：`cloud-workers/setup-and-bundle-installation`(6,588 B)、`cloud-workers/per-project-default-profiles`(1,837 B)、`cloud-workers/dispatching-a-session`(4,025 B)、`doctor/gateway-and-services`(11,615 B)、`plugins/manifest/models`(20,218 B)、`plugins/manifest/providers`(10,616 B)、`plugins/manifest/package-json`(9,584 B)、`plugins/manifest/surfaces`(31,123 B)、`concepts/qa-e2e-automation/command-surface`(6,095 B)、`plugins/codex-harness/installation`(404)。

## 落地 3 点

1. **云会话三种工作对象 + 模型永不离网关 + 子会话三约束** → `system/remote-exec-world` 1.10.10→**1.10.11**（242 行），节 `## r1544B-1`。
   - 新工作区=空目录不拷本地文件；GitHub 仓库由 worker 取、网关侧不 clone；网关文件夹必须是 Git checkout，worker 得含未提交提交的托管 worktree。
   - 首条消息可扛网关重启；Stop 不发；失败通知明说是否已发；失败 worker 先停再起新；活跃回合 dispatch 返回 busy。
   - 模型跑网关、命令与文件工具跑 worker；worker 不可用即失败**绝不代跑**；`settings.inference: "worker"` 被拒。
   - 子会话看不到父对话、只接受 5 个字段、不能带附件与目录；**接受≠答案**；读 `sessions_history` 先看 `truncated`/`contentTruncated`/`droppedMessages`。
   - **提升层**：工作流／工具／可复用 Skill。

2. **Doctor 修复权的边界** → `system/plugin-market-triage` 1.18.3→**1.18.4**（411 行），节 `## r1544B-2`。
   - `--fix` **跳过服务清理**；交互跑才点名可停可删服务；只清自己的与被识别 legacy 启动器。
   - 有系统级服务时不装 user service；外部 supervisor 用 `OPENCLAW_SERVICE_REPAIR_POLICY=external`。
   - 别的账号的旧系统网关共用数据库会**阻塞 schema 迁移**。
   - 配对/令牌只报告不动手：approve / rotate / remove 三种修法；退役 `identity/device-auth.json` 与 `devices/*.json`、`nodes/*.json` 走 `--fix`，SQLite 优先。
   - 服务在跑但未监听 → 只警告 exit 0；90 秒关机超时是主机策略，重装改不了。
   - Skills/Plugins/Claude CLI 三类只报默认 agent。
   - **提升层**：工作流／工具／可复用 Skill。

3. **中断 provisioning 的机器泄漏与重试语义** → `defaults/wb-storage-audit` 1.17.11→**1.17.12**（352 行），节 `## r1544B-3`。
   - 网关重启会取消并释放仍在启动的机器，**但不自动重派**；先看会话状态再发。
   - 重试**复用同一 lease ID**，不会造第二台；老版本中断可能留下**无 lease ID** 机器，须自行认领释放，否则持续计费。
   - 启动中取消 = 首条消息不发；失败 worker 未清理前不要起新的。
   - 删 profile 连带删指向它的项目默认；`projectProfiles` 键为小写 `host/owner/repo`（不带 `.git`）。
   - **提升层**：工作流／工具／可复用 Skill。

## 本轮弃用（判重后不落）

- `cloud-workers/setup-and-bundle-installation`：`settings.setup` 幂等、快照跳过 setup、Node 版本探测五级链、`update-ca-certificates` 需免密 sudo、bundle 只含代码并校验 SHA-256 — `wb-execute-discipline` KB §r878A 已覆盖，重叠>60%。
- `plugins/manifest/models`、`providers`、`package-json`、`surfaces`：manifest 字段与图标/活动图标规格（16 px 单色 SVG、4 元素/32 KiB 上限等）属插件发布侧细节，个人使用无收益。
- `concepts/qa-e2e-automation/command-surface`：QA 命令行面，属仓库发版侧。
- `plugins/codex-harness/installation`：404，无内容。

## 复核

- 三文件版本/行数：1.10.11/242、1.18.4/411、1.17.12/352，均未触 500 红线；KB 已同步。
- 双键查重：`projectProfiles`（命中 `wb-execute-discipline` §r879B，已在判重行写明分工）、`sessions_spawn`、`OPENCLAW_SERVICE_REPAIR_POLICY`、`contentTruncated`、lease ID 语义逐串检索。
- 垃圾清理：仍仅 `/tmp/r1544/html/`，批末整目录删除。
