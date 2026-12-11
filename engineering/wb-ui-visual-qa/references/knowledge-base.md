# wb-ui-visual-qa · 知识库

## r1212B-3 · 改版先锁“内容与接线”：`--before` 记账、`--kept` 缺一即失败（来源：GitHub `Nutlope/hallmark`·`README.md`（SHA `2568bb6f51284bc3feeea6a3098d31f6743ec623`），2026-12-10 r1212B 经 GitHub 工具实读；逐串命中 `keeps content and wiring` / `sloplint --before` / `--kept` / `redesign` / `restyle` / `polish` / `keep layout` / `side-by-side` / `Before-and-after`）

- **先分清三种“改”的授权范围，不要把所有需求都当重设计**：`redesign` 换视觉系统与版式，但**内容与接线不变**；`restyle` 只换皮、保留现有布局；`polish` 只修细节与毛病；`audit` 只报告不动手。用户说“好看点”不等于授权重排信息架构——**没点名的现有设计不动**。
- **重设计最容易犯的错不是丑，是“顺手把功能改没了”**：换版式时把某个 CTA 的链接、表单字段名、提交 handler、页面标题一起丢掉，页面看起来更漂亮但流程断了。判据：**改版验收要同时看“看起来对”与“还接得上”**，后者不能靠记忆。
- **改前先记一份“接线清单”，改后逐项对账**：动第一行代码前跑 `sloplint --before`，把每个链接、字段、handler、标题记录下来；交付时给**前后并排对照**；跑 `--kept` 与清单逐项比对，**少一个就判失败**。这不是提示词提醒，是机械门。
- **为什么必须机械化**：一页里几十个链接/字段/事件，人眼和模型都记不全；只靠“我会保留”的承诺，漏项一定出现在最不显眼的地方（页脚链接、隐藏字段、错误态按钮）。清单是外部状态，不随上下文压缩丢失。
- **三种模式的边界要写进 brief**：只要换皮就写 `keep layout`，不要顺手重排；只要 polish 就不要改结构；只有明确 `redesign` 才允许动系统与版式，且仍受“内容与接线”约束。判据：**模式没写清，执行者就会按最大权限发挥**。
- **提升层**：工作流（改版前记账→改后对账）/ 工具（`--before`/`--kept` 机械门）/ 可复用 Skill（改版保真清单）。触发词：redesign、restyle、polish、keep layout、content and wiring、sloplint --before、--kept、前后并排、改版丢接线、保真清单。

## r1244B-3 theme.js 快照 + new/sync/check 三命令：无浏览器也能挡住页面漂移（2026-12-11 实拉）

来源：`https://github.com/getdiby/agent-skills`（`skills/vrd/scripts/vrd.mjs` 与 README，2026-12-11 抓取）。落地层：**工具**（可执行脚本）+ **可复用 Skill**。

### 三命令闭环

- `new docs/vrd/<feature>.html --theme docs/vrd/theme.js`：按统一模板生成一页，只有 `THEME` 与 `FEATURE` 两个块可变。
- `sync docs/vrd/*.html --theme docs/vrd/theme.js`：把旧页搬到当前模板，用于设计系统或模板升级后批量追平。
- `check docs/vrd/*.html --theme docs/vrd/theme.js`：三重校验——①跑页面自带数据校验；②把每个 mock 在 Node 里执行一遍；③页面与模板漂移即失败。

关键在第三项：**没有浏览器也能验收**。页面不是"看起来对"就算完，脚本能在无 GUI 的 CI/云主机里把 mock 数据跑起来、把模板偏离判成失败，把视觉类产物纳入和代码一样的可复跑门禁。

### 单文件主题快照（theme.js）

一个项目只维护一份：light/dark 色值、字体、圆角、间距、应用名、真实菜单项，加上从真实按钮/卡片/列表行/输入框/标签栏抄下来的形状 CSS。所有页面共享，改一次全站一致；代价是它只是**快照**——设计系统变更后必须重读并 `sync`，否则页面会安静地过期。

### 落地做法

1. 任何"多页面同模板"的交付（需求页、报告页、案例页）都先落一份 `theme.js`，再批量生成，避免每页各自调样式。
2. 交付前必跑 `check`，把结果贴进交付说明；`check` 失败不得交付。
3. 设计系统变更时执行「重读设计系统 → 更新 theme.js → sync 全部页面 → 复跑 check」四步，缺一步即视为未同步。
4. 把"快照非实时绑定"写进产物说明，防止下游误以为页面会跟着设计系统自动更新。

### 判据

`check` 退出码为 0｜漂移检测能真实报错（人为改一段模板后复跑必须红）｜同项目页面共用同一 theme.js｜说明里写明快照日期与同步方式。


## r1253C-2 · 原子交付：候选先在同目录渲染并校验，通过才替换；失败保留上一版并给"可修回执"（来源：GitHub `tt-a1i/archify` README（SHA `2e70f4b742ad`，2026-12-12 r1253C 经 GitHub MCP 实拉；逐串命中 `A same-directory candidate is rendered and checked; only a passing artifact atomically replaces the target` / `keeps the previous verified diagram visible when a save is incomplete or invalid` / `Failures come with a repair receipt` / `stable rule codes, the exact subject, measured evidence, and only supported repair controls` / `within the Skill's two correction rounds`）

- **★候选产物与目标同目录生成，校验通过才原子替换**：不直接覆盖交付文件；先在旁边渲染一份 candidate，跑完全部校验（结构、布局、HTML/SVG、路由、标签避让），全过才替换。→ 判据：**直接改交付文件，失败时用户手里只剩一份坏文件**；原子替换保证"任何时刻打开都是好的那一版"。
- **★预览要"只认已校验版本"**：文件监视器只在最新候选通过所有门之后刷新；保存到一半或校验失败时，屏幕上继续显示上一份验证过的产物。→ 判据：**实时预览的价值在于"看到的都是真的"**；预览里出现半成品，比没有预览更误导。
- **★失败要给可修回执，不给堆栈**：回执含稳定规则码、精确到哪个主体（哪条边、哪个标签）、实测证据（间距多少、重叠多少）、以及**仅限受支持的修复控件**。→ 判据：**"报错了，你再试试"是把排查成本推给用户**；有规则码和实测值，才能一次改对。
- **★修正有轮次上限（两轮），超了就停手换方案**：不是无限重试到碰巧通过。→ 判据：**同一处连改两轮仍不过，说明假设错了**；继续微调只是把随机性当进展。
- **★"机器回执"要能对比前后**：架构类产物支持 Before / Delta / After 三份快照的机器比对，明确标出新增、删除、修改、移动，且不推断影响面与风险。→ 判据：**"看起来变了"不算变更说明**；能列出四类事实差异，才叫可审。
- 与既有"验证通道禁止副作用"条的分工：那条管**验证命令不许顺便发布**；本条管**产物替换的原子性、预览的真实性与失败回执格式**，重叠约 25%，独有增量 >70%。
- 提升层：工具（原子替换与回执格式）/ 工作流（候选-校验-替换三段）/ 可复用 Skill（两轮修正上限）。触发词：原子替换、candidate、last-good、repair receipt、supportedFixes、两轮修正、Before/Delta/After。
