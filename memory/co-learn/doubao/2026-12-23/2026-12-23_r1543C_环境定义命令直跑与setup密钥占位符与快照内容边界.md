# r1543C · 22站第三次重拉（15站可达）+ 深挖 10 页 → 3 独点落地

- 日期：2026-12-23（周三，UTC+8）
- 第三次逐站重拉结果：**15 站 200**（dify 200、skills.sh 仍 503）；失败 7 站与 B 轮一致——agentmore/skills.sh/agentskills 503、make/skillsmp 403、fullstack/xiaobao 域名不解析。
- 深挖 10 页（均为此前未取）：`cli/doctor/checks`(10,977 B)、`gateway/config-agents/sessions`(15,823 B)、`concepts/features`(3,788 B)、`codex-harness/app-server-transport`(8,898 B)、`sandbox-streaming`(950 B)、`config-fields`(16,834 B)、`model-discovery`(4,833 B)、`commands`(12,291 B)、`cloud-workers/warm-images`(10,526 B)、`cloud-workers/environment-file`(5,117 B)。

## 落地 3 点

1. **云环境定义"在机器上直接跑命令"与 setup secret 三段式注入** → `defaults/ci-context` 2.31.23→**2.31.24**（401 行），节 `## r1543C-1`。
   - 不启容器，以 worker 用户在机器上直跑；忽略 image/build/compose/mounts 等属性。
   - 四档优先级，**空 recipe 也胜出、坏 recipe 是错误不回退**，未提交 recipe 不进共享快照。
   - `onCreateCommand`/`updateContentCommand` 进快照，`postCreateCommand`/`postStartCommand` 不进（快照只存文件不存进程）；命令必须幂等。
   - **setup secret 由 operator 先在 profile 映射同名，仓库只能在 `secrets` 按名申请（≤16）**；命令只见占位符，真值仅运行期对批准主机的 HTTPS 注入，常驻服务拿不到。
   - 失败分两类：内置 lockfile 探测失败仍启动（无快照）；自有命令失败**直接停止派发**。
   - **提升层**：工具／工作流／可复用 Skill。

2. **doctor 结论的可信范围** → `system/plugin-market-triage` 1.18.2→**1.18.3**（402 行），节 `## r1543C-2`。
   - `Gateway restarted and verified` 只说明网关健康，不等于每项修复生效；非交互模式仍会改旧状态。
   - Nix 模式禁用 `--fix/--yes/--generate-gateway-token`；`exec` 密钥命令需 `--allow-exec`。
   - `security.installPolicy.exec` 不改对，**安装会一直被阻断**（重装无效）。
   - 读不出的 `openclaw.json` 不乱改，先 `config validate`；`.bak`+`.bak.1–4` 五份。
   - bootstrap 过大时被截断部分 agent 看不到；代理变量开着但 `useTrustedEnvProxy` 关则 `web_fetch` 直连。
   - 未配 `commands.ownerAllowFrom` 时**配对≠所有者授权**。
   - **提升层**：工作流／工具／可复用 Skill。

3. **预热快照的内容边界、捕获寿命与空转成本** → `defaults/wb-storage-audit` 1.17.9→**1.17.10**（337 行），节 `## r1543C-3`。
   - **只装已提交内容**，会话编辑/入组凭据/GitHub 凭据不入快照；私有仓传输上限 4 GiB。
   - 捕获最长 45 分钟且机器须活到那时，延长被拒则必需快照失败。
   - 保留三键 + **pinned 永不自动清**；运行中 worker 占用的快照保留到停止；删除失败重试。
   - 复用判据（新提交/网关升级/profile 改名/租约变更→复用；后端/machine class/OS/桌面/setup 命令或 secret/recipe/另一个克隆→新快照）；依赖仅在 manifest/lockfile/包管理器设置/Node 版本/`patches/` 变化时重装。
   - `readyWorkers` 默认 1、`preparedPool.maxTotal` 默认 4（含准备与清理中）、**空转也计费**；`environments.prepare` 只准备已提交 HEAD、需 admin。
   - **提升层**：工作流／工具／可复用 Skill。

## 本轮弃用（判重后不落）

- `codex-harness/commands`：`/codex` 命令面、`/codex permissions yolo` 需 operator.admin、ultrafast 三层升级条件、"没有命令能列出真实回合工具"、`/diagnostics` 需批准且非离线检查 — 与 `wb-harness-audit`、`wb-review-gate` 既有小节重叠约 60%，独有增量不足 40%，本轮不落。
- `gateway/config-agents/sessions`、`concepts/features`、`codex-harness/config-fields`、`model-discovery`、`app-server-transport`、`sandbox-streaming`：配置字段/传输模式说明为主，与既有会话与传输条目重叠>60%。
- 三个信源仍不可用：agentmore（累计约 10–11 次不可用，逼近删除线）、agentskills（持续 503）、`fullstackskills.dev` 与 `xiaobao.alibaba.com`（域名长期不解析）。

## 复核

- 三文件版本/行数：2.31.24/401、1.18.3/402、1.17.10/337，均未触 500 红线。
- 双键查重：`setupSecrets`、`readyWorkers`、`preparedPool`、"只装已提交内容"、`ownerAllowFrom` 配对≠授权逐串检索；命中的旧条目已在"判重"行写明分工。
- 垃圾清理：本轮缓存仅 `/tmp/r1543/html/`，批末整目录删除；仓库无 `__pycache__`、`*.log`、`*.tmp`。
