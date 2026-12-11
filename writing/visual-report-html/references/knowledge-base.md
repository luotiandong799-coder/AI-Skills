
## r1256B-3 · 需求评审别写 PRD，画成“能按角色走一遍”的单页 VRD（来源：GitHub `getdiby/agent-skills`·`README.md`（SHA `bc8558038c76a8e2004edb498f1d3df906f4f042`，2026-12-12 r1256B 经 GitHub MCP 实拉）；逐串命中 `Don't write a PRD. Draw a VRD` / `Play the flow as each person` / `a "journey done" card offers the next person` / `Real screen mockups for every platform, in story order` / `Overlaps with what you have` / `one file, no build step` / `new` / `sync` / `check`）

- **★评审对象从段落改成可走的一页**：一功能一 HTML；顶部 TL;DR 四行（why / what / in scope / not now），要求“任何人 3 分钟能懂”。→ 判据：**PRD 的问题是没人读**；把“要评审什么”压成四行，剩下的用画面承担。
- **★按角色“像玩家一样”播放流程**：选一个人（host / guest / restaurant），逐屏走完他跨的每个应用，顶部进度条显示走到第几屏，结束给“journey done”卡并给下一个角色入口。→ 判据：**读文档看不出断点，走一遍才看得出**；“换个人再走”能暴露跨角色交接处的空洞。
- **★故事板按平台分 tab、按角色过滤，每屏只标“这屏改什么”**：不重画整个产品，只在今天的真实布局上标改动点；已与本次冲突的现存功能单列“重叠”，每条给计划或未决问题。→ 判据：**改动脱离现状就会做成空中楼阁**；重叠清单是把“会不会撞车”提前到评审桌上。
- **★改动不铺正文，收进一个弹层**：全部改动按平台分列，正文保持短；评审同意后再让 agent 拆成工单。→ 判据：**正文越长越没人看完**；把明细放在按需打开的地方，主页面只留判断所需。
- **★设计系统一次性抄成 `theme.js`，模板只留两个可变块**：页面不跑真组件（无构建），只复制颜色/字体/圆角/间距与按钮卡片形状；`new` / `sync` / `check` 保证所有 VRD 同模板，`check` 在 Node 里跑通所有 mock，没有浏览器也能发现坏页与模板漂移。→ 判据：**“看起来像我们的产品”是评审可信度的一部分**；模板漂移和坏 mock 必须机器查。
- 与既有“报告结构 / Mermaid 坑”条分工：既有条管图与排版怎么不坏，本条管**评审形态（文档→可走页面）与模板机检**；重叠约 35%，独有增量 >60%。
- 提升层：工作流（需求评审形态）/ 工具（`new/sync/check` 与 theme 快照）/ 可复用 Skill（VRD 三段模板）。触发词：VRD、按角色播放、journey done、故事板分 tab、重叠清单、theme.js、模板漂移检查。
