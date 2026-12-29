---
name: career-ops-resume
display_name: Career-Ops 简历评估
display_name_en: Career-Ops Resume Evaluation
description: 对 JD 做硬红线筛查（外包/派遣/大小周）、A-F 六块评估与 10 维加权打分（低于 4.0 劝退，达 4.0 再转改简历；口径：N/A 归一、总分一位小数、4.00 含等号，附 score_gate 自检）。适用：贴 JD 问该不该投、岗位打分匹配或排序。不适用：无评估意图直接润色简历（转 resume-ai-help）或全流程投递复盘（转 wb-job-search）。
category: 求职招聘
version: 1.1.1
author: WB
agent_created: true
module: KI
modules: KI,DI,TI
---

# Career-Ops 简历评估（本地零安装入口）

框架来源：GitHub `career-ops-hq/career-ops`（2026-12-28 实查 **87,784 star / 15,998 fork / MIT**）及其中国改版 `shuheng-mo/career-ops-china`。
本地仓库全文：`ph_voht8l9yxt4d\简历skill\repos\`（专区说明见 `ph_voht8l9yxt4d\简历skill\README.md`）。
本技能 = 零安装路径：不需要 Node.js/CLI，直接把评估框架跑在对话里。需要 bookmarklet 取数、飞书跟进、PDF 流水线时才去用 repos 里的完整版。

## 触发路由

| 用户请求 | 路径 |
|---|---|
| 贴 JD/链接 + 问「值不值得投/打分/匹配」 | 本技能：红线 → A-F 评估 → 10 维打分 |
| 评估通过（≥4.0）后要求改简历措辞 | 转 `writing/resume-ai-help`（只改写、不新增事实） |
| 只要润色、无评估意图 | 直接 `writing/resume-ai-help` |
| 批量 JD / portal 扫描 / 飞书 tracker | 指向 `repos/career-ops-china`（需 Node.js + AI CLI，按其 docs/SETUP.zh.md） |

## 评估流程（每个 JD 依次执行）

### 第 0 步：硬红线（评估前判，命中直接 SKIP，不打分）

向用户要一次红线清单并缓存（默认含）：外包 / OD / 派遣（人瑞、中智、FESCO、外企德科、万宝盛华、科锐国际等人力公司签约）/ 大小周 / 用户点名的前雇主。
派遣识别：JD 发布主体是甲方、合同主体是人力公司 → 按派遣处理。

### 第 1 步：A-F 六块评估

| Block | 内容 |
|---|---|
| A 角色摘要 | archetype、领域、职能、级别、业务方向、base 城市、TL;DR |
| B CV 匹配 | JD 每条要求 → 简历哪一行；列差距 + 弥补策略 |
| C 级别策略 | JD 暗示级别 vs 用户实际级别（阿里 P/字节/腾讯 T/美团 L 对标）；被压级怎么谈 |
| D 薪酬与口碑 | 用看准网/脉脉/OfferShow/知乎/一亩三分地查薪资区间、真实工时、口碑；禁用 Glassdoor/Levels.fyi/Blind 查中国公司 |
| E 改简历建议 | 针对该 JD 的 Top 5 简历修改点（只改措辞/顺序/侧重） |
| F 面试准备 | 6-10 个 STAR+R 故事 + 红线问题预演（离职原因/加班/婚育） |

### 第 2 步：10 维加权评分（国内权重）

| 维度 | 权重 | 维度 | 权重 |
|---|---|---|---|
| 北极星对齐（与目标方向契合） | 25% | 工时与生活（大小周/996） | 10% |
| CV 匹配度 | 15% | 公司稳定性（裁员风险） | 10% |
| 级别 | 15% | 成长路径 | 10% |
| 薪资（含工时折算） | 15% | 技术栈现代度 | 5% |
| 流程速度 | 5% | 文化信号 | 5% |

（无「远程质量」维——国内远程岗几乎不存在。）

### 第 2·B 步：打分口径（可复算，禁「感觉差不多」）

来源：上游 `career-ops-hq/career-ops`（MIT）`modes/oferta.md` 与 `modes/_tracker-tsv.md`，2026-12-30 实拉逐串命中：`Unknown compensation does not move the 1-5 score`、`A–H are report sections, not scores to average`、`The summary never re-scores, re-weights, or overrides`、`score`（`X.X/5`）且未评分行只许写 `N/A` / `—` / `-`。本技能只给了权重表，没给打分口径——同一份 JD 两次能打出 3.8 与 4.2，判决线直接翻转。

1. 一维一值：10 维每维先定性再落值，只能是整数 `1`–`5` 或 `N/A`；维度分不收小数（3.5 这类），小数只出现在总分。
2. `N/A` 不是 3 分：只给「该维对该岗不适用」或「市场证据缺失」（薪资区间查不到、公司无口碑、流程未公开）。缺证据 = 未知 ≠ 中间值；拿 3 分当中位填充会把未知系统性拉平，差岗被抬高、好岗被压低。
3. 归一：`总分 = Σ(分×权重) / Σ(有效权重)`。本表权重合计 115%（25+15+15+15+5+10+10+10+5+5），直接乘加必错；分母还要剔除 N/A 维，否则只有 8 维可评的岗永远够不到 4.0。
4. 口径：总分**一位小数**（half-up），报告与 tracker 同串 `X.X/5`；禁 `78/100`、`4.0 左右`、`偏高` 这类不可复算形态。
5. 判决用未入整值比较：`< 4.00` 劝退、`≥ 4.00` 才转改简历（等号归放行），防 3.96 进位成 4.0 的假放行。
6. 只聚合不重判：红线命中、Block A–F、legitimacy 是文本块不是分，禁平均进总分，也禁因「感觉不对」手改总分；要改就改维度依据。
7. 留痕：每维一行「维度 | 分 | 依据（JD 某行 / 简历某行 / N/A 原因）」；没有依据的分不许出。
8. 自检：`scripts/score_gate.py` 读 record JSON，出 `SCORE_NOT_INT` / `NA_AS_NUMBER` / `MISSING_BASIS` / `NA_NO_REASON` / `WEIGHT_INVALID` / `TOTAL_RECALC` / `TOTAL_NOT_ONE_DECIMAL` / `BAND_MISMATCH` / `NON_SCORE_BLOCK`，任一命中即阻断交付。

### 第 3 步：判决

- **< 4.0/5 → 明确劝退**，写明最大的 2-3 个失分维度；除非用户给出坚持理由。
- **≥ 4.0 → 才允许进入简历定制**，产出 Block E 修改点，改写走 resume-ai-help。

## 事实层纪律（防背调，不可违背）

1. 简历 `cv.md`（或用户提供的原件）= 事实层：雇主、日期、学历、数字只能来自这里。
2. 定制变体只能改写：改措辞、改标题、调顺序、删减、调侧重——**禁止新增简历里没有的雇主/日期/学历/数字**。
3. 永不替用户点提交；邮件/打招呼只出草稿。
4. 不编造经历与指标；不隐瞒外包经历（用项目而非 title 吸引人）。
5. HR 问婚育/年龄/加班：帮用户备得体应对，不美化问题本身。

## 国内特殊提醒（评估中命中即提示）

35 岁门槛（优先独角兽/中小厂/外企）、空窗>3 个月需备好解释、无大厂背景用真实项目补、转大模型方向看重端到端落地（Eval/可观测性/成本/业务影响）而非「会调 LangChain」。

## 怎么用（2026-12-28 增补 · 两条路线 + 可复制提示词）

> 来源：2026-12-28 用户投喂抖音图文《公司用AI筛你，你就用AI筛公司》（`v.douyin.com/oeQGxpvP0es`，正文已实拉）＋原版 README（`career-ops-hq/career-ops`，2026-12-28 实查 **87,784 star / 15,998 fork / MIT**）＋本机 `repos/career-ops-china` 的 `docs/SETUP.zh.md`、`docs/MODES.md`、`package.json` 实读。

### 路线 A · 零安装（豆包对话里直接用，今天就能用）

不用装任何东西：把 **JD 原文**（或链接＋复制正文）发给豆包，加一句固定提示词（见下）。

- 一次贴 1 个 JD → 按本技能「评估流程」出 第0步红线 → Block A–F → 10 维加权分 → 判决（<4.0 劝退；≥4.0 才转 `writing/resume-ai-help` 改措辞）。
- 一次贴多个 → 先每个各出一行「公司｜岗位｜总分｜建议」，再展开最高分那个的 A–F。
- 进面后说「按这份 JD 出 Block F」→ 6–10 个 STAR+R 故事 + 红线问题预演。

**固定提示词（复制即用）**：

```text
按 career-ops 评估这个 JD：先过我的硬红线（外包/OD/派遣/大小周），命中直接 SKIP；
再出 A–F 六块 + 10 维加权打分（北极星25 / CV匹配15 / 级别15 / 薪资15 / 流程5 / 工时10 / 稳定性10 / 成长10 / 技术栈5 / 文化5），
<4.0 直接劝退并写最大 2–3 个失分项；≥4.0 才给 Top5 改简历建议（只改措辞，不新增事实）。
JD 如下：<粘贴 JD 全文>
```

### 路线 B · 完整版（国内改版 career-ops-china，本机已下载）

仓库：`ph_voht8l9yxt4d\简历skill\repos\career-ops-china`（国内主力，50+ 公司预置、bookmarklet 取 JD、飞书 tracker）。
前置：**Node.js 18+、Claude Code**（其 `docs/SETUP.zh.md` 写明）。

1. 进目录：`cd ph_voht8l9yxt4d\简历skill\repos\career-ops-china` → `npm install` → `npx playwright install chromium`（只为生成 PDF）
2. 复制配置：`copy config\profile.example.yml config\profile.yml`；`copy templates\portals-china.example.yml portals.yml`
3. 在同一目录开 `claude` → 说 **「帮我配置 career-ops-china」** → 按 CLAUDE.md 引导：贴简历（整理成 `cv.md`）→ base 城市/能否搬迁/目标岗位/期望薪资 → 增删目标公司 → 了解你（优势/deal-breaker/最自豪项目，给得越多过滤越准）
4. 日常：**直接贴 JD 文本/截图/URL** → 自动全流程（A–F + report + 定制简历 PDF + tracker）；或 `/career-ops inbox` 批量评估 bookmarklet 抓来的 JD（`npm run inbox-server` → `npm run build-bookmarklets` → 把按钮拖到书签栏 → 打开 JD 页点按钮）；`/career-ops offer` 只评估不出 PDF；`/career-ops tracker` 看投递状态；`/career-ops deep` 公司调研；`/career-ops apply` 填表助手（**不提交**）
5. 防造假：`npm run sync-check`（变体简历新增 `cv.md` 没有的事实直接报错）；飞书集成按 `docs/FEISHU.md`（可选插件）
6. 换方向：它对「AI/数据/后端/平台」方向预置了 archetype，**换采购/供应链只需跟它说一句改方向**（`docs/MODES.md` 「换方向」）

### 路线 B' · 原版 career-ops（海外/英文岗；支持 Codex、反重力 CLI 等）

1. `npx @santifer/career-ops init` → 克隆最新 release 到 `./career-ops` 并装依赖（也可 `npm i -g @santifer/career-ops` 后用 `career-ops init`）
2. `cd career-ops` → 用你已有的 AI CLI 打开：`claude` / `codex` / `qwen` / `opencode` / `agy` / `grok`（Windows 注意见 `docs/WINDOWS.md`）
3. 首次启动**聊天式 onboarding**（CV、profile、目标岗位），不用手改配置
4. 日常：**贴一个 JD URL 或文本** → 自动 pipeline：查还在招吗 → 按 `cv.md` 1–5 打分 → 写 report → 定制 ATS 简历 PDF + cover letter 草稿 → 记 tracker 一行
5. 叫模式：Claude Code / OpenCode / Antigravity CLI / Grok 用 `/career-ops scan`（单 `/career-ops` 出命令菜单）；Codex / Qwen / Cursor 用**自然语言**「Run the career-ops scan mode」；常用：`scan`（扫门户）、`pipeline`（处理待评队列）、`triage`（快速 go/no-go）、`tracker`、`followup`、`pdf`、`cover`、`interview-prep`、`apply`（只填不提交）
6. ⚠️ 原版预置 180+ 门户 / 5 万+ 公司库**偏海外 AI 岗**；国内投递用 china 版或手动贴 JD

### 红线与隐私（两版一致）

- **不代提交**：AI 只评估/定稿/填表，`Submit` 永远你本人点（原版 README：never submits；`prepare-application.mjs` 从不 POST）。
- **事实层不可编**：`cv.md` 是唯一事实源；定制变体只能改措辞/顺序/侧重，不得新增雇主/日期/学历/数字（有背调风险）。
- **隐私**：cv / profile / data / reports / output 均已 gitignore、只留本机；原版无账号无追踪，career-ops Map 需你手动同意（可 `index: off` 关）；「740 看 → 68 投 → 12 面 → 1 offer」是作者自己的数字（README 原话），不是保证。

### 第一周怎么用（应届求职节奏示例）

1. 先把真实经历写成 `cv.md`（有据可查的数字才写；实习/项目按「背景—职责—业绩」写）。
2. `profile.yml` 填：base 城市、能否搬迁、目标岗位（如采购/供应链管培）、红线（外包/派遣/大小周）。
3. 每天挑 3 个 JD 贴进来（路线 A 即可）→ 看 10 维分 + 判决：**≥4.0 才定制简历，<4.0 直接跳过**（省一晚是一晚）。
4. 拿面邀 → 要 Block F 面试准备（STAR+R 故事库）。
5. 每周回看：多少 JD 被打回、卡在哪个维度（缺经历/级别/地点）→ 按缺口补简历素材或换目标岗。

## 交叉引用

- `ph_voht8l9yxt4d\简历skill\README.md` — 专区与四仓库定位
- `ph_voht8l9yxt4d\简历skill\repos\career-ops\.agents\skills\career-ops\SKILL.md` — 原版 40+ mode 路由（scan/tracker/interview-prep/upskill…）
- `ph_voht8l9yxt4d\简历skill\repos\career-ops-china\docs\EVALUATION.md` — 本框架细则原文
- `writing/resume-ai-help` — 内容改写下游（互指）
