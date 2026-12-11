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

