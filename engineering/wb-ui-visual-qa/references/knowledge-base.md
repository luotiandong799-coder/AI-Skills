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

## r1254B-1 · 先按真实用户抱怨的分布排序，再谈“AI 味”：审美不是主诉（来源：GitHub `erkamyaman/unslop-anything`·`README.md`（SHA `459de16b656f9a8a216a93ae55662154dc1c669a`，2026-12-12 r1254B 经 GitHub MCP 实拉）；逐串命中 `The doctor read 5,008,684 reviews of 7,786 apps` / `"Purple gradient" came up once, in a 2-star review` / `It's broken. Something just doesn't work 35%` / `Nobody helps 22%` / `It costs too much 20%` / `You interrupted them 9%` / `You hid everything 9%` / `You moved the button 7%` / `You put AI where the feature was 2%` / `About a quarter of complaints are things a design and front-end pass can fix`）

- **★优先级来自低分评论的主题分布，不来自审美判断**：坏掉 35% / 无人管 22% / 太贵 20% / 被打断 9% / 藏太深 9% / 按钮被挪 7% / AI 顶替功能 2%（App Store 与 Google Play 各一列）。→ 判据：**先修“坏了、挡路、找不到、按钮被挪”，再谈好不好看**；把审美问题排在功能故障前面，是把用户的痛当装饰。
- **★“紫渐变”在 5,008,684 条评论里只出现 1 次**：被反复批评的“AI 味”并不是用户的主诉，约四分之一抱怨才是设计前端能修的。→ 判据：**评审要说明自己的优先级样本有多大**；凭印象列“最丑的三处”，等于用作者偏好替代用户证据。
- **★每条发现要有可核实位置（文件 + 行号）；代码里核实不了的标 not verified，不报成缺陷**。→ 判据：**“我觉得这里怪”不是发现**；核实不了就降级为观察项，别混进缺陷清单。
- **★结论写“改了几处／剩几处”，不写“看起来好多了”**。→ 判据：**可数才可复核**；感受型结论无法在下一轮对比。
- 与既有条分工：既有条管“AI 味的视觉特征清单与替换规则”；本条管**优先级从哪来、先查哪几类、核实不了怎么办**，重叠约 35%，独有增量 >60%。
- 提升层：模型（优先级依据）/ 工作流（评审顺序与核实口径）/ 可复用 Skill（差评主题分布表）。触发词：5,008,684 reviews、35% broken、purple gradient once、a quarter fixable by design、not verified、改了几处。

## r1254B-2 · 反默认验收：遮住 logo 仍像本 app；三条 critical-on-sight 不看分数；品牌例外写成可读豁免（来源：同上 `unslop-anything` README·`What it looks for` 与 `What it treats` 段；逐串命中 `A treated screen has to pass one test: cover the logo, and it should still look like your app` / `It also won't trade your purple gradient for the other default, the calm white one every model reaches for` / `Some findings are Critical on sight, whatever the detector says: a control with no name or no focus ring, a failed load shown as an empty list, content clipped at 200% zoom` / `it tries deleting first, then the platform's own element, then a token you already have` / `The chart lives in .unslop-anything/chart.md ... so it stops bringing it up` / `tells you how sick the patient is (heavy, light, or healthy)` / `Healthy screens get told they're healthy and left alone`）

- **★一条验收测试：遮住 logo，页面还应像“你自己”的 app**：做不到，说明只是换了个默认。→ 判据：**反 AI 味不是换一套配色**；把紫渐变换成“白卡＋细灰边＋单蓝强调＋每个标签旁一个彩点”，仍是另一个默认。
- **★三条 critical-on-sight 不看探测器分数**：控件没有可读名称或没有焦点环、加载失败却显示成空列表、200% 缩放下内容被裁。→ 判据：**可访问性与“谎报状态”是硬缺陷**；工具打分再高也不能把它们降级。
- **★修复阶梯：先删、再用平台原生控件、最后才用已有 token 加样式**：能删掉的装饰优先删，别先写新样式盖住。→ 判据：**加样式会让复杂度累积，删除会让复杂度下降**。
- **★大改前先说“病有多重”（heavy / light / healthy）并交五行方向等批准；healthy 就明确说健康、不要动**。→ 判据：**没有诊断的改造是重绘**；把健康页面也“优化”一遍，是制造回归。
- **★品牌例外写进 `chart.md`（“渐变就是品牌”），工具从此不再提**：豁免要可读、可复用，不靠消音或反复解释。→ 判据：**豁免不进文档，下一轮还会被当成问题**。
- 与既有条分工：既有条管“AI 味有哪些视觉特征”；本条管**验收测试、硬判据优先于分数、修复顺序、诊断分级与豁免落文档**，重叠约 40%，独有增量 >55%。
- 提升层：工作流（验收闸与修复阶梯）/ 可复用 Skill（critical 清单＋chart 模板）/ 模型（“默认”识别）。触发词：cover the logo、other default、critical on sight、fix ladder、delete first、heavy/light/healthy、chart.md。

## r1278A-1 · 设计钩子挂在「完成」判定之前：钩子扫完才算收工，「记得就扫」等于不扫（来源：GitHub `pbakaus/impeccable`·`README.md`，SHA `a7227e8cf1af591264f72b9827f60529bf8a17e2`，2026-12-12 r1278A 经 GitHub contents API 实拉）
- **检测器跑得再全，挂在「人工记得」上就形同虚设**：钩子把扫描结果在 agent 宣布完成之前回传；该仓库的原话是多数 slop 由钩子抓到，没有钩子时检测只在有人想起来时才跑。
- **钩子有两笔代价**：①它绕过模型自身的命令审批——装上后即使你拒绝模型的命令，钩子照样执行；②首次编辑可能顺带下载引擎。无人值守前先看钩子清单，必要时整轮关掉。
- **落地**：收工断言前跑一次确定性扫描（不用模型自评替代），结论只允许三态——无发现 / 有发现 / 扫不了；有发现先修，修完再声明完成；扫不了要单独报，不能当干净。

## r1282A-1 · 版式对称与「一屏一节」要变成可机械检查项：真实素材优先，特效按页面品类准入（来源：GitHub `Leonxlnx/taste-skill`·`README.md`，SHA 前缀 `0e5fc527f760`（contents API 返回前 12 位），20,603 字符，2026-12-13 r1282A 经 GitHub contents API 实拉；逐串命中 `one design system, one section per screen, equal left and right edges, real photographs (licensed stand-ins when the client has none), real brand icons and real product UI` / `a hero entrance and one or two dealt moments on every page, quiet micro-interactions, and shader effects and scroll scenes kept strictly for tech, gaming and software pages` / `verified in a real browser by a checker and a finish gate that enforce the rules` / `tasteskill 2.5.1`）

- **★对称与分屏是"可量"的，不是审美形容词**：一屏一节（`one section per screen`），左右边缘等宽（`equal left and right edges`）。→ 判据：**逐屏截图量左右留白，差值超过一个栅格就算不合格**；一屏塞三节，再好的排版也会被读成模板。
- **★素材真实性分三档，不许拿插画冒充产品**：真实照片（客户没有时用**有授权的替代图**）、真实品牌图标、真实产品 UI。→ 判据：**任何示意图必须标"示意"**；假截图、假数据名一旦进交付物，就等于给用户埋了一个要被客户戳穿的雷。
- **★特效是品类许可，不是风格选项**：每页一个 hero 入场 + 一至两个"发牌时刻" + 克制的微交互；**shader 与滚动场景只允许出现在 tech / gaming / software 页面**。→ 判据：**给电商、教育、政务页加 shader 是跑偏**——先问"这页属于哪一类"，再决定能不能上特效。
- **★收尾门：规则要由真浏览器里的 checker 与 finish gate 逐条执行**，全过才算完成，不许模型自评替代。→ 判据：**规则不落到可执行检查器，下一轮就会漂**；与 r1278A-1 分工——那条管"钩子挂在完成判定之前"，本条管"到底核哪几条规则"。
- 与既有条分工：既有条管 AI 味特征清单、critical-on-sight 与修复阶梯；本条管**可量化的版式对称、素材真实性三档、特效品类准入与收尾门规则清单**，重叠约 40%，独有增量 >55%。
- 提升层：可复用 Skill（视觉验收清单）/ 工作流（收尾门）。触发词：one section per screen、equal left and right edges、真实照片与授权替代图、finish gate、shader 仅限 tech/gaming/software。

## r1294A-2 · 本地 Web 应用测试：先判静态还是动态、侦察先行再动作、脚本当黑盒只跑不读（来源：GitHub `anthropics/skills`·`skills/webapp-testing/SKILL.md`（SHA 47262153），2026-12-13 r1294A 经 GitHub contents API 实拉；逐串命中 `Decision Tree: Choosing Your Approach` / `Is it static HTML?` / `Reconnaissance-Then-Action` / `Always run scripts with --help first` / `DO NOT read the source until you try running the script` / `Don't inspect the DOM before waiting for networkidle` / `Use bundled scripts as black boxes`）

- **★先分叉：静态 HTML 还是动态应用**：静态的直接读 HTML 文件拿选择器，成功就写脚本；**拿不全就当动态处理**。动态的再分：服务器没起就先跑带服务器托管的 helper，起了就直接脚本。→ 判据：**先花 10 秒分类，省掉半小时盲试**；选择器从源码或从渲染结果拿，是两条不同的路。
- **★侦察再动作（动态页面唯一可靠顺序）**：① 导航并**等 `networkidle`** ② 截图或查 DOM ③ 从渲染态里定选择器 ④ 用定好的选择器执行。→ 判据：**在 JS 跑完之前查 DOM，拿到的是骨架不是界面**——这是该技能点名的头号坑。
- **★自带脚本当黑盒用：先 `--help`，跑通再说话，别先读源码**：脚本可能很大，读进来会**污染上下文窗口**；它们的设计用途就是被直接调用。→ 判据：**"先读源码再决定"在脚本场景是反模式**——先 `--help` 看用法，确实不够用才定制。
- **★多服务器一起托管**：`--server "cmd" --port N` 可重复传多组（后端 + 前端），自动化脚本里**只写业务逻辑**，服务器生命周期交给 helper；始终无头启动、用完关浏览器。
- **★等待策略**：优先 `wait_for_selector`，必要时才 `wait_for_timeout`；选择器优先语义化的 `text=`／`role=`／ID，其次 CSS。宁可等一个明确条件，不要睡固定时长。
- **★只取证据两类**：`page.screenshot(full_page=True)` 看长相、`page.content()`／`locator('button').all()` 看结构；控制台日志单独抓（`console_logging` 例子），断言要落在"看到的界面/拿到的输出"上，不落在内部状态。
- **提升层**：工具（Playwright + 服务器 helper + 黑盒用法）／工作流（分类→侦察→动作→取证）／可复用 Skill（动态页面测试脚本模板）。
