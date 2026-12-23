# r1558C · Partial 第三态 / 扫描出网白名单与可识别标记 / 卸载两档（2026-12-23，16 站三次实拉）

## 一、本轮实拉（独立目录 `/tmp/r1558/C/`）
| 站点 | 结果 | 判读 |
|---|---|---|
| dify docs | **200**（跳 `/en/home`，180,938 B）——A/B 两轮均 503，本轮恢复 | 站抖结束；首页无新增可落点 |
| n8n / langflow / activepieces / pipedream | 200（521,557 / 45,757 / 237,010 / 183,584 B） | 字节级与 A/B 一致，页级饱和 |
| anthropics/skills | 200 首页壳 ＋ tree 200（5,102 B）＋ `spec/` tree 200（342 B 空壳） | 无新增规范文本 |
| skills.sh | 200（943,089 B） | 榜单同前；热度不作安全信号 |
| skillhub（→ skillhub.cn） | 200（264,098 B） | 同前 |
| deeplearning the-batch | 200（146,807 B） | 12/18 期 |
| GitHub Trending | 200（646,016 B / 20 repo） | 本轮取 `openhackai/OpenHack` README 深挖（24,213 B）；`fastrepl/anarlog` 留待下轮 |
| GitHub Topics ai | 200（544,858 B） | 导航壳 |
| openclaw docs | 200（290,562 B） | 首页 |
| WaytoAGI | **超时 2 次**（35 s ReadTimeout → 70 s SSL handshake timeout） | 记 1 次不可用；日报正文连续两轮取不到，下轮优先复拉 |
| deepseek-plugin.org | 200（117,453 B） | 同前 |
| HF trending | 200（399,195 B） | 榜单模型 |
| ModelScope | 200 / **21 字符空壳** | 连续无收获 +1（累计 3 轮） |

深挖：`openhackai/OpenHack` README（原生 24,213 B / sha256 `1923260de2ef0907`）——C1、C2 两点来源；`releases/2026.12.13`（正文 20,862 B / sha256 `dc3fa8fedaf1db0c`，121 PR 修补版）——C3 来源；`anthropics/skills` 的 `spec/`（342 B，仅目录壳）。

## 二、判废
OpenHack "每个发现由独立 agent 复现 + 写跑 PoC"（与 `wb-subagent-delegation` r1483C 确认三问、`wb-artifact-verification` 三条独立证据源重叠 >60%）｜"扫描四段：地图→定向评审→质疑候选→判证据"（质疑段已被"挑战/复现"诸条覆盖，增量 <40%）｜anarlog（会议记事本产品页，无方法）｜rel13 的"更新回执回到发起会话""取消更新不等于清理完成""同目录多实例阻断"（前者与提示分层重叠，后两者与 `ei-reliability` 的"清理不确定"重叠）｜"前台活跃饿死后台清理"（`wb-context-compressor` 已有快慢分池防饿死）。

## 三、落地（3 点，均入 SKILL.md + KB）

### 1) "部分完成"是独立结论（→ `engineering/wb-review-gate` v1.4.36→v1.4.37）
来源：OpenHack README。逐串命中 `A scan with useful results and unfinished work is marked Partial` / `Its findings remain available, and resume retries unfinished tasks` / `A partial scan does not mean the codebase is clean`。
- 三态：完成 / Partial / 失败；Partial 时已有发现仍有效，未完成任务挂"待续"。
- resume 只补未完成，不重扫已完成。
- 报告出现 Partial 必须写"未覆盖范围"，不许出现"无问题"。
- 提升层：工作流（结论三态与续跑）／可复用 Skill（Partial 报告模板）。

### 2) 出站型工具的两道闸（→ `system/rule-gate-authoring` v1.23.23→v1.23.24）
来源：同页 Pentests 段。逐串命中 `inside a Docker sandbox whose only exit is a proxy that allows the hosts in scope` / `Every request a pentest sends carries the header X-OpenHack-Engagement:` / `so the owner of a target can recognise the test's traffic and block it`。
- 出口收敛成唯一代理，按**授权范围内主机**白名单放行；范围外由代理层拒绝，不靠调用方自觉。
- 每条请求带可识别标记（真任务 ID），让被测方能认出并拦截。
- 提升层：安全（扫描流量可归因、可拦截）／工具（出口代理 + 标记注入）。

### 3) 卸载分两档，保留项是硬闸（→ `system/windows-ops-experience` v1.0.0→v1.0.1）
来源：`releases/2026.12.13`。逐串命中 `Protects default workspaces when you repeat a state-only uninstall` / `A workspace-only uninstall also stops if it would delete settings, credentials or chat history you chose to keep`。
- state-only vs workspace-only 两档分开命名；重复 state-only 不动默认工作区。
- workspace-only 若会删掉用户选择保留的 settings/credentials/历史 → 停在原地说明，不执行。
- 清理脚本先打"将删 / 将留 / 需确认"三张清单，同一路径出现在两张里即设计错误。
- 提升层：工具（卸载脚本两档语义）／工作流（删前清单核验）。本轮为其新建 `references/knowledge-base.md`（原技能无 KB，门禁 KB 同步要求新增 `## rXXXX` 必须在 KB 存在）。

## 四、复核
- `wc -l`：wb-review-gate 388、rule-gate-authoring 486、windows-ops-experience 75（均 ≤500）。
- 双键查重：`Partial` 仅见于账单口径与完成判定（重叠约 30%）｜`X-OpenHack-Engagement`、`egress allowlist for scans` 全库 0｜`uninstall`/卸载 0。
- 门禁：见批末统一结果。
