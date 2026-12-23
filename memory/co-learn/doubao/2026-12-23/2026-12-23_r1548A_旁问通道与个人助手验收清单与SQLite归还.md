# r1548A · 16站实拉 + 3 独点落地

- 日期：2026-12-23（周三，UTC+8）
- 第一轮逐站实拉：**15 站 200 / 1 站失败**（dify `RemoteDisconnected`；n8n 200 已恢复；modelscope 仍 21B 空壳，记"可取回为空"）。
- 深挖新页：`tools/btw`(3,956)、`concepts/personal-agent-benchmark-pack`(3,583)、`cli/doctor/sqlite-maintenance`(14,186)、`concepts/context-engine`(23,632)、`concepts/parallel-specialist-lanes`(3,867)、`concepts/progress-drafts`(10,932)、`concepts/decision-models`(20,641)、`concepts/memory-provenance`(9,087)、`concepts/active-memory/{how-it-works,tuning}`、`tools/goal`(14,269)、`tools/elevated`(5,255)、`tools/multi-agent-sandbox-tools`(13,950)、`tools/diffs`(12,833)、`cli/backup`(23,023)、`concepts/presence`(8,867)。

## 落地 3 点

1. **旁问通道 `/btw` 的能力边界** → `engineering/wb-agent-native-cli` 1.17.10→**1.17.11**（290 行），节 `## r1548A-1`。
   - 问答不进会话历史、运行中的任务不受打扰；只读工具可用，改文件/改状态的工具**被拒**；消息里的图片会带上。
   - 任务运行中可问，但**看不到未保存步骤**——别用它核对刚改完还没落盘的东西。
   - 两处例外：Codex 会话跑在临时 Codex 线程、带主线程工具所以可写；部分 CLI 后端不支持会点名报错；会话太长先 `/compact`。
   - 用量进 diagnostics、**不进 `/usage cost`**；Side chat 是可连续追问的私密线程，Clear/重置/重启/长时间闲置会清空。
   - **提升层**：工具／工作流／可复用 Skill。
2. **个人助手十项行为验收清单** → `engineering/wb-review-gate` 1.4.32→**1.4.33**（358 行），节 `## r1548A-2`。
   - 十项：提醒往返、线程回复路由、偏好召回、密钥不外泄、审批后只读跟进、**拒绝即停**、状态三态分离、可分享诊断工件、**不许假进度**、失败恢复报部分状态。
   - 环境硬约束：假数据 + 合成通道、不指向真实账号、不读写真实 memory/sessions/credentials/config；红队标记用假串所以失败报告可公开。
   - 扩展前提：一个场景一个 yaml、登记覆盖 ID、一次只测一个行为。
   - **提升层**：模型／工作流／可复用 Skill。
3. **SQLite 空间归还的三道前提** → `defaults/wb-storage-audit` 1.17.14→**1.17.15**（384 行），节 `## r1548A-3`。
   - 删除只把空间留在文件里，`doctor --state-sqlite compact` 才还给磁盘；compact 不改 retention、不删数据。
   - 必须停机；运行期只有 `inspect`/`dry-run`/`validate` 安全。
   - `auto_vacuum` 转换只在 `update repair` 与 2026.12.1 前更新做过，之后更新/启动/`doctor --fix` 都不做；schema 不匹配**什么都不做**；数据库缺失记 `skipped` 且退出成功。
   - busy 先停残留子进程（Linux 上服务停了子进程还在会被拒）；JSON 报 freelist/page size/reclaimed/quick_check/integrity_check 当验收证据。
   - **提升层**：工具／工作流／可复用 Skill。

## 本轮弃用（判重后不落）

- `concepts/memory-provenance`(9,087)：与 r1547B-3 记忆删除来源条目重叠 >60%，仅补 `sessionResolutions`/`refusals`/`--hook-source` 等小增量，不足 40%。
- `concepts/active-memory/*`(3,849/4,353/3,507)：核心（escalate 只在"问过去且普通召回无强匹配"时跑、4,000 字符、六档 promptStyle、模型解析链）已在 `wb-execute-discipline` KB 有整段落地，纯重复。
- `concepts/parallel-specialist-lanes`：lane 契约五要素已在 KB 有专条，剩并发参数属企业多租户向。
- `concepts/decision-models`(20,641)：模型路由/选型方向，用户明确不投入。
- `tools/goal`(14,269)：完成/阻塞判定门已在 r1404C-1 落地，无新面。
- `tools/loop-detection`、`tools/elevated`、`cli/backup`、`concepts/soul`、`concepts/progress-drafts`：分别已在 r1400B-1、r1536C-1、r1229B-3/§98、r1520 前后 SOUL 条、r1504B-3 落地。
- `tools/multi-agent-sandbox-tools`(13,950)：分层"只能收窄"已有，剩 per-agent auth store 隔离属多租户配置。
- 站点侧：anthropic/skillssh/skillhub/waytoagi/dsplugin/hf 首屏与 r1547 一致；ghtrending/ghtopics 榜首为通用开源项目。
