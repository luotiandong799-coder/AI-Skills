# 2026-12-28 · career-ops「怎么用」操作卡落仓库（两条路线 + 固定提示词 + 红线 + 第一周节奏）

- 来源：用户投喂抖音图文《公司用AI筛你，你就用AI筛公司》（`https://v.douyin.com/oeQGxpvP0es/`，图文帖，无视频 ASR）→ 指向 GitHub `career-ops-hq/career-ops`
- 核验：2026-12-28 实拉原版 README + api.github.com 元数据（**stargazers 87,784 / forks 15,998 / MIT / pushed_at 2026-12-10 / created 2026-04-04**）；实读本机 `repos/career-ops-china` 的 `docs/SETUP.zh.md`、`docs/MODES.md`、`package.json` 脚本清单；`docs/WINDOWS.md`、`.agents/skills/career-ops/SKILL.md` 存在已确认
- 落地：并入 `writing/career-ops-resume/SKILL.md` → **v1.0.0 → v1.1.0**，新增「## 怎么用（2026-12-28 增补 · 两条路线 + 可复制提示词）」；首段 star 数由 83.8k 更正为 2026-12-28 实查 87,784

## 为什么补这一章

原技能只写了「怎么打分」（红线 → A–F → 10 维），没写「从哪打开、怎么跑、怎么让它真的产出 PDF/tracker」。用户原话：「这个学完了咋用也搞出来」——补的是**可照做的操作层**，不是复述 README 清单。

## 两条路线（写进技能 §怎么用）

| 路线 | 入口 | 适合 | 关键命令 |
|---|---|---|---|
| A 零安装 | 豆包对话直接贴 JD + 固定提示词 | 今天就能用、不想装环境 | 无命令；一次 1 个 JD → 判决；多个 → 先一行一分排序 |
| B 完整版（国内改版） | `repos/career-ops-china`，Node 18+ 与 Claude Code | 要 PDF、tracker、批量 inbox | `npm install` → `npx playwright install chromium` → `copy config\profile.example.yml config\profile.yml` → `copy templates\portals-china.example.yml portals.yml` → `claude` →「帮我配置 career-ops-china」→ 贴 JD；`/career-ops inbox`、`/career-ops tracker`、`/career-ops deep`、`/career-ops apply`（不提交）；`npm run sync-check` 防造假 |
| B' 原版（海外） | `npx @santifer/career-ops init`，支持 `claude` / `codex` / `qwen` / `opencode` / `agy` / `grok` | 英文/海外岗；Codex 与反重力 CLI 可跑 | 贴 JD URL/文本 → 自动 pipeline；Claude Code/OpenCode/反重力/Grok 用 `/career-ops scan`，Codex/Qwen/Cursor 用自然语言「Run the career-ops scan mode」；`scan`/`pipeline`/`triage`/`tracker`/`followup`/`pdf`/`cover`/`interview-prep`/`apply` |

限制：原版预置 180+ 门户 / 5 万+ 公司库偏海外 AI 岗；china 版默认 archetype 偏 AI/数据/后端/平台，换采购/供应链方向只需跟它说一句（`docs/MODES.md` §换方向）。

## 红线（两版一致，已写入技能）

- 永不代提交：原版 README 明示 never submits；china 版 `apply` 只填表
- `cv.md` 是唯一事实源，变体只能改措辞/顺序/侧重，不得新增雇主/日期/学历/数字
- 隐私文件均 gitignore、只留本机；原版无账号无追踪，career-ops Map 需同意（可 `index: off`）
- 「740 看 → 68 投 → 12 面 → 1 offer」是作者 @santifer 自己的数字（README 原话），不当作普遍产出

## 第一周节奏（写进技能 §怎么用）

1. 真实经历写 `cv.md`（只写有据可查的数字）
2. `profile.yml` 填 base 城市/能否搬迁/目标岗位/红线（外包/派遣/大小周）
3. 每天贴 3 个 JD（路线 A 即可）→ ≥4.0 才定制简历，<4.0 直接跳过
4. 拿面邀 → Block F 面试准备（STAR+R 故事库）
5. 每周回看被打回原因，补简历素材或换目标岗

## 验证状态

- 已核验：原版 README 命令与模式名；star/fork/license/pushed_at 元数据；china 版 SETUP/MODES 步骤与 `package.json` 脚本名；本机 `repos/career-ops-china`、`repos/career-ops` 文件实存
- 未本机实跑：路线 B 的 `npm install` → PDF 生成链路（本轮只落操作卡，未实跑）