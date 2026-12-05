---
name: plugin-market-triage
display_name: 插件市场选品
version: 1.0.0
agent_created: true
module: SI
description: >-
  给 DSH 插件市场（awesome-dsh-plugin 目录，约 1.4 万条）做选品与风险评估：拉目录、按星级/分类/关键词筛，
  按「危险能力（shell/network/credentials/env/dynamic-code/host-runtime）」给风险分级，标出可被本地技能替代的条目，
  避免为一个小功能装一个有 shell+网络+凭证权限的插件。当用户问"市场上有什么好用的""这个插件要不要装"
  "有没有现成的"，或想装插件之前，先跑这个技能。触发词：插件市场、市场选品、这个插件能装吗、有什么插件、dshmarket、awesome-dsh-plugin。
---

# 插件市场选品

## 为什么需要它

市场里 1.4 万条，星级严重通胀（十亿分之一都不到的仓库能显示 7 万星），**不能按星排序直接装**。
真正要回答的是三个问题：能不能装、要不要给权限、能不能不装。

## 三步

### 1. 拉目录（走国内镜像，约 7 MB）

```powershell
node D:\腾讯AI\skills\system\plugin-market-triage\scripts\triage.mjs pull
```

目录来源是 npm 包 `dsh-plugin-catalog`（`awesome-dsh-plugin.com/plugins.json` 的镜像版），
经 `mirrors.cloud.tencent.com` 分发；直连官网 21 MB 且经常卡死。

### 2. 筛

```powershell
# 按分类 + 星级
node ...\triage.mjs list --cat tools,workflow --stars 300 --limit 20
# 关键词（中英文都匹配）
node ...\triage.mjs list --q 记忆 --limit 10
# 看单条的完整风险面
node ...\triage.mjs show tw93/Mole#mole
# 无 shell/网络/凭证能力，可被本地技能替代的条目
node ...\triage.mjs localizable 25
```

### 3. 判（装 / 不装 / 学成技能）

| 判据 | 结论 |
|---|---|
| 需要外部服务、账号、API key（ReMe、WeKnora、MemOS、treg、CloudBase…） | 不装：装了也是半残，等于给自己加一个故障点 |
| 能力与内置或被本地技能覆盖的能力重复 | 不装：`§0.7 不膨胀`，重复即合并 |
| 权限面含 `shell + network + credentials` 三项以上 | 慎装：等于把本机交给第三方代码 |
| 纯 UI 装饰（皮肤、桌宠、挂件） | 不装：占内存，不产生能力 |
| 能力可离线复刻（只读、纯计算、纯渲染） | **学成技能**：写成 `D:\腾讯AI\skills\...` 的 SKILL.md，不引入第三方代码 |

## 已验证的替代关系（截至 2026-12）

| 市场插件 | 本地等价 | 说明 |
|---|---|---|
| `answer-me-with-html`、`archify` | `writing/visual-report-html` | 单页 HTML + Mermaid 图 |
| `bowenliang123/dsh-context` | `system/session-context-audit` | 会话上下文成本体检 |
| `tw93/Mole`、`dsh-cleaner` 类 | `defaults/wb-storage-audit` | 磁盘只读审计 + 三灯分级 |
| `iflytek/skillhub`、`dsh-skill-explorer` | `engineering/wb-skill-authoring` | 技能写法体检与触发诊断 |
| `zhu1090093659/dsh-task-board` | 内置 `schedule_*` + `todo_write` | 定时任务 + 任务清单 |
| `T-Auto/dsh-ops` | `system/powershell-windows-cli` | Windows 命令行执行 |
| `omdsh-dev/DSH-better-sidebar` | 内置文件树 / 终端 / 变更卡片 | 侧栏工作台 |
| `ClaireXi99/dsh-data-insight`、`duyanta123/dsh-data-insight`、`alitrack/dsh-duckdb-skills` | `engineering/data-insight-analysis` | 已本地化（2026-12-06）：数据画像+五阶段报告+12键SQL方法学，MIT 源 |
| `PerryLink/dsh-contract-stance`、`PerryLink/dsh-legal-clause` | `writing/contract-clause-review` | 已本地化（2026-12-06）：条款树+playbook+CS台账七规则，Apache-2.0 源 |

## 边界

- 本技能只读目录数据，不安装任何插件；真要装走 `plugin_manager` 并单独确认。
- `capabilities` 字段只能反映**危险面**，不能反推依赖是否可满足——判能否离线用要看描述里的服务名。
- 星级只当噪声内的排序权重，不当质量证据。
