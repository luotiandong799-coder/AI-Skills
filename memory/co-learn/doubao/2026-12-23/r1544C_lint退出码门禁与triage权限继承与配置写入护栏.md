# r1544C · 21站第三次重拉（15站可达）+ 深挖 8 页 → 3 独点落地

- 日期：2026-12-23（周三，UTC+8）
- 第三次逐站重拉：**15 站 200 / 6 站失败**，站点集合与前两轮一致（langflow 503、make 403、skillsmp 403、agentskills 503、fullstack 与 xiaobao 不解析）；modelscope 21B 空壳。三轮均为独立请求，未复用前两轮结论。
- 深挖 8 页（均首次取）：`cli/doctor/lint`(5,909 B)、`cli/doctor/running`(10,959 B)、`cli/storage`(2,051 B)、`cli/triage`(6,595 B)、`cli/config`(13,762 B)、`cli/logs`(3,235 B)、`cli/sessions`(16,686 B)、`cli/status`(7,010 B)。

## 落地 3 点

1. **只读 lint 才算门禁** → `system/rule-gate-authoring` 1.23.13→**1.23.14**（404 行），节 `## r1544C-1`。
   - `--lint` 退出码 0/1/2 三态；**不带 `--lint` 的 `doctor --json` 产出报告即 exit 0**，要读 `ok`/`findings`。
   - `--severity-min` 同时决定显示与判定；`checksSkipped` 非 0 说明绿灯不完整；`exec` 类检查需 `--allow-exec`；lint 只读可反复跑。
   - **提升层**：工具／工作流／可复用 Skill。

2. **委派给外部编码 agent 的权限后果** → `system/credential-scoping` 1.23.16→**1.23.17**（471 行），节 `## r1544C-2`。
   - 交互终端下 `triage` 不问自启第一个探测到的 agent；`--json`/`--non-interactive`/无终端只存诊断。
   - **agent 用你自己的账号与你自己的权限运行，被要求无需确认就修，triage 不限制它**。
   - 探测顺序 Codex→Claude→Pi→OpenCode→Muse→Grok→Cursor；Claude 走 safe mode（无 hooks/插件/skills/MCP/项目指令）。
   - `--run` 用自己的模型跑一轮且与 `--json`/`--non-interactive`/`--agent` 互斥；`--no-export`、`--update-result` 两个开关。
   - **提升层**：工具／工作流／可复用 Skill。

3. **非交互改配置的冲突与只读护栏** → `defaults/ci-context` 2.31.24→**2.31.25**（409 行），节 `## r1544C-3`。
   - 网关在跑则写入发给网关，否则写文件；期间被别处改动则拒写，**结果不明先 `config get` 回读**。
   - 四类必须先停网关：`database.*`、须保留的 `null`、`$${VAR}` 变异为 `${VAR}`、`authInheritance`/`sessionStore.agentId` 与 agent/`session.store` 改动同条命令。
   - `OPENCLAW_CONFIG_READONLY=1` 要在网关服务/容器与每个 CLI 进程都设；`--dry-run`、`--strict-json --merge`、`--ref-*` 写 secret 引用。
   - **提升层**：工具／工作流／可复用 Skill。

## 本轮弃用（判重后不落）

- `cli/storage`：`storage list/init/test` 与 `.openclaw-probe-*` 探针、marker 缺失先判断是否新位置、`filesystem` 路径须已存在、`encryption: "none"` 需有意识选择 — `defaults/wb-storage-audit` §r1540A-3 已覆盖（含 probe 文件语义），重叠>60%，本轮不落。
- `cli/doctor/running`、`cli/status`、`cli/logs`、`cli/sessions`：运行态查询与日志跟随（`--follow` 重连 8 次、`--limit` 上限 5,000、`--max-bytes` 上限 1 MB）属工具参数细节，与既有会话/日志条目重叠>60%，增量 <40%。
- 三轮均不可用站点：langflow（本轮起 503）、make 403、skillsmp 403、agentskills 503、fullstack 与 xiaobao 域名不解析。

## 复核

- 三文件版本/行数：1.23.14/404、1.23.17/471、2.31.25/409，均未触 500 红线；KB 已同步。
- 双键查重：`--lint`、`--severity-min`、`checksSkipped`、`OPENCLAW_CONFIG_READONLY`、`$${VAR}`、`triage`、「safe mode」逐串检索，命中项已注明分工。
- 垃圾清理：仍仅 `/tmp/r1544/html/`，批末整目录删除。
