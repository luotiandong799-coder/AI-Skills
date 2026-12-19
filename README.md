# AI-Skills 技能仓库（唯一真身 D:/腾讯AI/skills）

WorkBuddy 自定义技能 + 记忆 + 身份配置，版本管理并同步到 GitHub。豆包与 WorkBuddy 共用 `memory/co-learn/` 一起学习。

> 技能按职能分目录（2026-09-18 整理）。每个技能在 `类别/技能名/SKILL.md`。
> 本地实时目录 `D:\腾讯AI\skills`（junction → `C:\Users\26719\.workbuddy\skills`）保持平铺；本仓库为分类归档。
> `AGENTS.md` 留根目录（全局规则入口）。

## 分类目录

| 类别 | 说明 | 技能 |
| --- | --- | --- |
| `engineering/` | 工程方法（调试/规格/验证/发布/技能工程/QA/教学/蒸馏） | distill-cat · wb-artifact-verification · wb-debug-loop · wb-execute-discipline · wb-release-maintain · wb-skill-authoring · wb-spec-driven · wb-ui-visual-qa · wb-teaching |
| `defaults/` | 三件套（每会话默认长期开启） | wb-ponytail · wb-max-token-saver · wb-context-compressor |
| `writing/` | 写作/文档/润色/简历/知识蒸馏/可视化报告 | wb-doc-writing · humanizer-zh · resume-ai-help · cangjie-skill · visual-report-html |
| `media/` | 图像/音视频/生图/取证 | wb-visual-gen · image-processor · rg-ffmpeg-tools · wb-media-forensics |
| `research/` | 调研/搜索/抓取 | agent-reach · user-centric-research · web-scrape |
| `agent/` | 跨 agent 协作/拷问/提示词库 | agent-guild · grill-me · prompt-library-40 |
| `system/` | 系统/文件/GitHub/浏览器自动化/会话与插件审计 | windows-migrate-to-d-via-junction · edge-pwa-shortcut · local-file-dedup · github · github-ssh-over-443 · browser-automation · session-context-audit · plugin-market-triage |
| `meta/` | 仓库元信息（SkillHub 迁移记录、plugins） | _bm_skillid_migration.json · plugins/ |

## 十三模块逻辑分类（跨 8 类的能力视图）

- 每个 `SKILL.md` 带 `module:`（主模块）+ `modules:`（全部标签）；分类口径与计数见 [`00_总目录_所有AI入口.md`](00_总目录_所有AI入口.md) §3.6。
- [`module-memory/`](module-memory/README.md) —— 十三模块分类镜像：`00_总索引.md`（13 模块清单与读取路由）+ `00_技能分类总表.md`（按 `module:` 自动生成的全部技能分类）+ 13 个模块的 `MEMORY.md`（`TI DI EI VI RI MI KI CI OI PI SI AI PDI`）。
- 工具：`python _tools/module_classify.py --check`（对账）/ `--fix`（重生成分类总表）/ `--mirror <源目录>`（从本地 D 盘真身镜像记忆）。

## 共同学习区
- 仓库总入口：[`00_总目录_所有AI入口.md`](00_总目录_所有AI入口.md)（WorkBuddy / 豆包 两方唯一入口，任何 AI 先读它）。
- `memory/co-learn/` —— 两方共学：`workbuddy/` · `doubao/`，详见 [`memory/co-learn/README.md`](memory/co-learn/README.md)。
- `memory/` —— 学习记录与共同学习区；`AGENTS.md` —— 全局规则。

## 同步约定
- push：SSH over 443（`~/.ssh/config` 已配 `github.com → ssh.github.com:443`），一次推送，不重试、不启 VPN、禁止强推。
- 同步时按上表把 `技能名/SKILL.md` 落到对应 `类别/技能名/SKILL.md`，**禁止在仓库根平铺技能**。
