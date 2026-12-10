# wb-ui-visual-qa · 知识库

## r1212B-3 · 改版先锁“内容与接线”：`--before` 记账、`--kept` 缺一即失败（来源：GitHub `Nutlope/hallmark`·`README.md`（SHA `2568bb6f51284bc3feeea6a3098d31f6743ec623`），2026-12-10 r1212B 经 GitHub 工具实读；逐串命中 `keeps content and wiring` / `sloplint --before` / `--kept` / `redesign` / `restyle` / `polish` / `keep layout` / `side-by-side` / `Before-and-after`）

- **先分清三种“改”的授权范围，不要把所有需求都当重设计**：`redesign` 换视觉系统与版式，但**内容与接线不变**；`restyle` 只换皮、保留现有布局；`polish` 只修细节与毛病；`audit` 只报告不动手。用户说“好看点”不等于授权重排信息架构——**没点名的现有设计不动**。
- **重设计最容易犯的错不是丑，是“顺手把功能改没了”**：换版式时把某个 CTA 的链接、表单字段名、提交 handler、页面标题一起丢掉，页面看起来更漂亮但流程断了。判据：**改版验收要同时看“看起来对”与“还接得上”**，后者不能靠记忆。
- **改前先记一份“接线清单”，改后逐项对账**：动第一行代码前跑 `sloplint --before`，把每个链接、字段、handler、标题记录下来；交付时给**前后并排对照**；跑 `--kept` 与清单逐项比对，**少一个就判失败**。这不是提示词提醒，是机械门。
- **为什么必须机械化**：一页里几十个链接/字段/事件，人眼和模型都记不全；只靠“我会保留”的承诺，漏项一定出现在最不显眼的地方（页脚链接、隐藏字段、错误态按钮）。清单是外部状态，不随上下文压缩丢失。
- **三种模式的边界要写进 brief**：只要换皮就写 `keep layout`，不要顺手重排；只要 polish 就不要改结构；只有明确 `redesign` 才允许动系统与版式，且仍受“内容与接线”约束。判据：**模式没写清，执行者就会按最大权限发挥**。
- **提升层**：工作流（改版前记账→改后对账）/ 工具（`--before`/`--kept` 机械门）/ 可复用 Skill（改版保真清单）。触发词：redesign、restyle、polish、keep layout、content and wiring、sloplint --before、--kept、前后并排、改版丢接线、保真清单。
