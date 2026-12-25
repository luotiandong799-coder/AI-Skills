---
name: wb-ui-visual-qa
description: 打开网页截图做桌面/移动端双端视觉检查与回归，定位布局错位、样式溢出与文案缺陷。适用：验收页面长什么样、对比改动前后截图或视觉 QA。不适用：抓取网页正文数据（转 web-scrape）或功能路径测试（转 browser-automation）。
version: 1.41.6
agent_created: true
sources:
- Claude Code 自动化 Skill 清单（Playwright Scout + Screenshot QA，用户提供文章 2026-09-17）
module: VI
modules: VI
---

# wb-ui-visual-qa（界面视觉检查：截图说话，不靠描述）
## 核心原则
**界面问题要靠截图定位，不靠模型脑补布局**。打开页面 → 截图 → 看渲染结果 → 指出问题位置，比"我猜这里可能有问题"可靠得多。

## 与 browser-automation 的分工
| 场景 | 用谁 |
|---|---|
| 打开网页、填表、登录、抓数据、点按钮 | browser-automation |
| **验证页面长什么样、截图找 UI 问题、双端视觉回归** | 本技能 |

判断标准：**任务是"操作"还是"检查"**——操作走 browser-automation，检查走本技能；视觉检查发现异常后要改页面再操作，两个技能配合。

## 执行流程
1. **明确检查面**：桌面端、移动端、还是双端？关键页面/路由清单是什么？改动点是哪块（有 diff/变更列表时按改动点聚焦检查，不整站漫游）。
2. **打开并截图**：逐个页面打开、等渲染完成（JS 内容至少等 2-3 秒或等关键元素出现）、截图保存。
3. **逐张看图定位问题**：对每张截图检查——
   - **布局**：元素重叠、溢出、错位、空白异常、滚动条异常
   - **样式**：颜色/字号/间距不一致、圆角/阴影异常、字体加载失败（豆腐块）
   - **文案**：错别字、截断（...）、换行错乱、中英文混排问题
   - **响应式**：移动端窄屏是否单列换行、触控目标是否过小、是否横向溢出
4. **改动前后对比**：有改动前截图就并排对比；没有就凭页面预期检查。对比时先看"改动影响区"再看全局。
5. **输出问题清单**：每条问题带——位置（哪个页面/哪个区块）、现象（看到什么）、证据（截图）、严重度（阻断/明显/轻微）、修复建议。

## 双端检查要点
**桌面端**：宽屏布局、hover 态（如果可触发）、多列是否正常。
**移动端**：320-390px 窄屏、触控目标 ≥44px、文本不溢出、图片自适应、不依赖 hover。

## 判定纪律
- **截图是证据，描述不是**：没截图不写"看起来没问题"——没看就是没看，标注"未检查"。
- **改动区优先，全局兜底**：有变更时先查改动影响区，再扫全局；无变更时按清单过关键页。
- **分清视觉问题与功能问题**：布局/样式/文案归本技能；点击无响应、接口报错归功能测试，转 browser-automation 或调试流程。
- **不脑补修复**：只定位问题+给建议，具体改法交给开发流程，不越权直接改页面。

## r695A 下沉：AI 生成设计的指纹清单与两遍法（来源：Anthropic 官方 `anthropics/skills`·`skills/frontend-design/SKILL.md` 9,390B，2026-11-08 实拉原文）

**为什么归本技能**：界面"看起来没问题"和"看起来像 AI 批量生产"是两件事，后者同样是用户可见缺陷——布局全对、审美仍扣分。检查清单要能指名说出"这条像模板"。

- **五组已被观察到的生成痕迹**（原文按审美聚类，检查时逐条比对）：
  1. **奶油底 + 高对比衬线标题 + 陶土色**（底接近 `#F4F1EA`，强调色接近 `#D97757`，恰好是 Claude 交互强调色）——在用户 brief 上出现即读作"AI 味"；
  2. **近黑底 + 单一荧光绿/朱红**；
  3. **报纸式**：发丝分隔线、零圆角、密集分栏；
  4. **SaaS 卡片套件**：内容切成一模一样的圆角卡片、不分层级全用同一个圆角、每张卡同一个 `rgba(0,0,0,.1)` 软阴影、渐变当装饰；
  5. **模板装饰条款**：每个标题上方一层 letter-spaced 全大写 eyebrow 标签、用中点拼元信息（`A · B · C`）、`WORD — fragment` 式带空格 em dash、用 `#0B0B0B`/`#111` 假装黑、小字号数据用等宽体、链接与按钮文本末尾挂一个 `→`。
- **与 wb-visual-gen §三·五 分工**：那张表管网页硬禁（AI 紫渐变/三等分卡片/Inter/假截图/编号 eyebrow），本条管设计层指纹与出稿流程；两边重叠的项（eyebrow、em dash）以那边口径为准，本条只补差异。
- **判据：这些不是"错"，是"默认"**——某些 brief 下完全成立；但当 brief 没有指定时，把自由度花在这些默认上就是缺陷。**brief 的明确指定永远优先**，包括它就是要这种风格。
- **两遍法（写码之前必须先过一遍）**：① 先出一份紧凑 token 计划——4–6 个命名 hex 的基色、字体与各自角色、布局概念（一句话 + ASCII 线框，含对齐方式）、三条"这页为何独特"的原则；② **对着 brief 复核这份计划**：把它放进任何同类页面是否同样成立？成立就说明是默认，改掉并写明改了什么、为什么；③ 复核通过再写代码。
- **克制**：大胆只花在一处（一个记忆点），其余保持安静；质量地板不宣传也要达到——移动端响应式、可见键盘焦点、尊重 `prefers-reduced-motion`、对比度可访问、配色和谐。
- **自评用截图**：一图胜千 token，改完自己先看图再交付。
- **顺手要查的代码坑**：`.section`（类选择器）与 `.cta`（元素选择器）这类特异度混用会把 padding/margin 互相抵消，表现为"间距怎么调都不对"。
- **文案也是设计**：CTA 说清会发生什么（`Save changes` 而不是 `Submit`）；同一个动作全流程同名（按钮 `Publish` → 提示 `Published`）；错误不道歉、不模糊，只说发生了什么和怎么修；空态是行动邀请而不是情绪。
## r695C 下沉：主题套件——先看全量样张再选，选定后一次性套用到全部产物

来源：Anthropic 官方 `anthropics/skills`·`skills/theme-factory/SKILL.md`（3,124B，2026-11-08 实拉原文）。提升层：可复用 Skill（视觉一致性）。

- **一个"主题"是三件套**：**色板（带 hex）+ 标题/正文字体配对 + 一个能说清的视觉身份**（给谁看、什么气质）。判据：只有配色没有字体角色的，不算主题，只是换了个颜色。
- **流程固定四步**：① **先给全量样张让用户看**（不要改样张、不要只描述）；② 问选哪套；③ **等显式确认**；④ 才把该主题套到产物上。
  判据：**"看着不错就先用"是最贵的返工**——主题一旦铺开，改一次等于全篇重排；样张阶段改的成本是一句话。
- **没有合适的就现造，但造完仍要过一遍确认**：按同样的结构（色板/字体/身份）新造一套，命名说清它代表什么，**先展示复审，再套用**——自造主题同样不能跳过"看样张"这一步。
- **一致性优先于单页好看**：选定后所有页面/所有产物同一套色与字体；某页"单独调一下更好看"就是破窗（与 §三·五 同页只锁一个主题、§r695A 大胆只花一处同源）。
## r696A 下沉：改现成产物先读模板——固定段一字节不动，只换标注出来的变量段

来源：Anthropic 官方 `anthropics/skills`·`skills/algorithmic-art/SKILL.md`（19,769B，2026-11-08 实拉原文，STEP 0: READ THE TEMPLATE FIRST）。提升层：工作流（视觉产物改动）。

- **动任何现成产物前，第一步是把模板原文读完**（不是"扫一眼"，是用 Read 读全），然后**把它当字面起点**：原文原话是 "Use that file as the LITERAL STARTING POINT - not just inspiration"、"Build on it, don't rebuild it"。
- **固定段 / 变量段先分清再动手**：模板里标注为 FIXED 的（页头、侧栏结构、品牌字体与配色、种子控件、动作按钮）**一字节不动**；只替换标注为 VARIABLE 的（算法本体、参数控件）。判据：**"我觉得这样更好看"不是改动理由**——那是把模板的已决事项重新决策一遍。
- **五类禁止项各对应一种偷懒**：从零重写 HTML / 自创配色与样式 / 换系统字体或深色主题 / 改侧栏结构 / 只把这模板当"灵感"。
- 与 §r695C 主题套件、§r695A 两遍法的分工：那两处管"选什么风格、怎么出稿"；本条管**"已经有模板时，不许再造一个模板"**。
## r696B 下沉：平台规格先数字化，交付前用校验器机检，优化只在被要求时做（来源：Anthropic 官方 `anthropics/skills`·`skills/slack-gif-creator/SKILL.md`，7,841B，2026-11-08 实拉原文）

- **把平台的硬限制先写成一张数字表，再动手**：尺寸（emoji 128×128 / 消息 480×480）、帧率 10–30、色数 48–128、时长 <3 秒。判据：**规格是常量不是品味**——先落表，代码里所有默认值都从表里取，别边做边猜。
- **配一个"能不能交"的校验器，而不是靠肉眼**：原文自带 `validate_gif(file, is_emoji=True)` 与 `is_slack_ready(file)` 两级——**交付前跑一次，返回 pass/fail + 明细**。判据：**能机器判的规格绝不靠目测**（尺寸/帧率/色数/体积都是可判的）。
- **优化是条件动作，不是默认动作**："Only when asked to make the file size smaller" 才降帧率/降色数/缩尺寸/去重帧。判据：**没被要求就把清晰度换成体积，是在替用户做他没提的取舍**。
- **别用跨平台不可靠的渲染手段**：emoji 字体在平台间不一致 → 宁可自绘；同理，交付物里任何"本机有、对方不一定有"的字体/图标/资源都要先问一句。
## r696B 下沉：动效质感的四条硬手法——粗描边、渐变底、分层细节、缓动不用线性（来源：同上 `slack-gif-creator` 的 Making Graphics Look Good + Animation Concepts）

- **描边/线条宽度 ≥2px**：1px 线在任何缩放下都毛糙，成品像占位图。判据：**"细=精致"是错的，细=没做完**。
- **背景用渐变、形状要分层**：纯色底 + 单个平面形状 = 素材感；叠一层半透明外发光、内嵌小一号同形、加高光弧，立刻从"图标"变"作品"。
- **动作必须带缓动曲线**：linear 位移看起来像机械滑轨；原文给了现成档位 `ease_in / ease_out / ease_in_out / bounce_out / elastic_out / back_out`——下落用 ease_in、落地用 bounce_out、停下用 ease_out，过冲用 back_out。
- **复合动作优于单一动作**：弹跳+旋转、脉动+滑入；粒子要给重力与透明度衰减。判据：**一个动作说清一件事，两个动作才像"设计过"**。
- 与 §r695A 两遍法、§r696B 平台规格的分工：那两处管"流程与硬规格"，本条管**动效与图形的质感水位**。
## r699A 下沉：收尾门禁——只要检查器还能修出一个 FAIL，这个页面就不算完工（来源：GitHub `Leonxlnx/taste-skill`·`references/gate.md` 13,183B + `skills/taste-skill/SKILL.md` 30,970B，2026-11-08 实拉，1663 文件全树）

- **完工的定义是机检清零，不是"我看着挺好"**：一个 build 在 checker 仍能列出可修的 FAIL 时**不算结束**；门禁脚本把未关闭项列出来，并**记轮次**——这样迭代是真的在收敛，而且**会结束**（有轮次上限，默认 3 轮）。
- **轮次预算是"防止无限打磨"的装置，不是质量指标**：每轮跑完必须留下"这一轮修掉了哪几条 FAIL"，下一轮从剩余清单继续；轮次用尽仍未清零 → 交回人工并附剩余清单，不许静默延长，也不许把未清零当已完工。
- **每项检查独立进程 + 新鲜 profile**：同一页面在各自 headless 实例里跑，互不继承 Cookie/缓存/已登录态——**检查之间不能共享状态**，否则第二次检查拿到的是第一次改过的世界。
- **门禁必须在"真实浏览器 + 真实构建"上跑**：框架站点要指到 dev server 或 dist 产物，**产物每次先重构建再门禁**，否则这一轮修的是旧构建。
- **"改过的 kit 要能被检出"**：页面从素材目录加载的文件若与技能自带副本不一致（忽略空格/引号/分号/逗号这类格式化差异），判为 kit-edited——把"偷偷改了基础件"从观感问题变成可判定项。
- 判据：**没有 FAIL 清单和轮次计数的"再改改"，是打磨的幻觉**——它既不收敛也不结束。
## r699A 下沉：把"太空/溢出"变成数值判据——空区 35%/50% 两档、320 宽查越界、无脚本再加载一次（来源：同上 `references/gate.md` 检查清单段，2026-11-08 实拉）

- **空区（empty-area）用占容器比例分两档**：**>35% 记 WARN、>50% 记 FAIL**——"这一屏看着空"从审美判断变成可复算的数字，且阈值分档让告警不淹没真故障。
- **越界（off-viewport）要在最窄宽度上走一遍**：除了常规 390，另在 **320** 走一遍，任何超出屏幕的元素都记——**溢出在窄屏才暴露**，只看 1440/390 会漏掉窄机。
- **无脚本复检（hidden-content）**：**关掉脚本再加载一次页面**，检查依赖 JS 才出现的内容——脚本失败时的降级形态本身是交付质量的一部分。
- **移动端两条硬判据**：元素相互碰撞（collide）与触控目标尺寸（tap-size ≥44×44）由 390 宽那趟直接量，不靠肉眼。
- 判据：**能被量出来的缺陷，不要写成形容词**——"有点挤"没法验收，"390 宽下 tap-size 38px"可以。
## r700A 下沉：闸门要分四档、豁免要带"守卫证据"——连续三次豁免等于承认这是 house style（来源：GitHub `Nutlope/hallmark`·`references/gates.md` 39,061B + `skills/hallmark/SKILL.md` 18,239B，2026-11-08 实拉，850 文件全树）

- **不设"一档 pass/fail"，设四档**：**Floor**（不可豁免——正确性/可达性/诚实、以及被点名的 house rule）、**Reflex**（模型惯性默认值，可豁免但要留记录）、**Finish**（工艺细节，只回答不阻断）、**Ledger**（重复记账，只在 NOTE 层报告，不进判决）。→ 判据：**只有 Floor 才配"一票否决"**；把 Finish 当 FAIL 会让交付卡在无意义的细节上，把 Reflex 当 Floor 会让真正的问题淹没在噪声里。
- **豁免必须写三件事**：`哪一条闸门（按子条款编号）+ 守卫证据 + 这条页面的理由`。守卫证据是"这条豁免仍然成立"的可复核事实（例：整段只有一个取景框，因为那是真终端的截屏，且终端就是被卖的产品）。→ 判据：**写不出守卫证据，通常说明守卫根本不成立**——豁免不是"我觉得可以"，是"我能证明这个例外安全"。
- **豁免有名额与寿命**：一条闸门只能豁免一次、必须按子条款编号指名、理由不得空泛或与他条逐字复用；**同一条闸门连续三次被豁免，就不再是例外，而是 house style**，应该写进项目的 design.md 而不是继续豁免。
- **可机检的要机检**：凡有静态半边的闸门交给 lint 跑，人只走"判官档"与"渲染档"——**人和脚本分工，判决口径以闸门表为准**（脚本与表冲突时表赢）。
- 判据：**质量门的价值在"分级"与"可豁免但要留证"，不在"门越多越好"。**
## 前端验证的"侦察后动作"与黑盒脚本纪律（来源：`anthropics/skills`·`skills/webapp-testing/SKILL.md` 3,913B，2026-11-08 实拉）

- **先分叉再动手**：**静态 HTML** → 直接读文件取选择器；**动态 webapp** → 服务器是否已在跑？没跑就先用捆绑的 `with_server.py`（支持前后端多服务，`--server "cd backend && python server.py" --port 3000` 这种写法）拉起，再写精简的 Playwright 脚本；已在跑就直接连。
- **动态页必须"侦察后动作"**：① 打开页面并 `wait_for_load_state('networkidle')` → ② 截图或读 DOM → ③ 从**渲染后的状态**里取选择器 → ④ 再执行动作。**顺序反了就会对着未渲染的空壳找按钮**，这是本类任务最常见的失败。
- **捆绑脚本当黑盒用**：先跑 `--help`，**不要先读源码**——脚本往往很大，读进上下文就是污染；只有当黑盒跑不通、确实需要定制时才读。
- 选择器要描述性（`text=` / `role=` / CSS / ID），等待用 `wait_for_selector`，结束后关浏览器。
- 与 §视觉提取三纪律 分工：那条管"从图里提文字/数据"，本条管"**在真实浏览器里验交互**"。
- 反模式：不等 networkidle 就 `page.locator('button')`；把整份测试脚本读进上下文再照抄；用坐标点击代替语义选择器。
- **提升层**：工具（浏览器自动化）+ 工作流（前端验证）。
- 触发词：networkidle、侦察后动作、reconnaissance-then-action、with_server.py、黑盒脚本、--help 先跑、动态页选择器

## r979A · 看板列表与局部更新六条：游标 + revision 增量 · 空串≠清除 · 只改外观不覆盖并发列编辑 · 预览纯文本 400 字 · 默认板与含卡板不可删 · 分页前先算全域过滤（来源：docs.openclaw.ai `plugins/workboard` 388,565 B / `3500a692793e`，2026-11-20 r979A 本轮实拉）

- **★分页一律 100 条 + 游标，增量查询另有 revision**：`workboard.cards.list` **最多返回 100 张卡**，`claim` 令牌做脱敏；有 `nextCursor` 时把它给的 **`{position, createdAt, id}`** 原样作为 `after` 传回并保持同一组筛选，**最后一页不再带 `nextCursor`**。首页返回 `revision`；用**同样的查询 + `{sinceRevision: revision}`** 可拿到 **`{unchanged: true, revision}`** 表示没变；**`sinceRevision` 不适用于续页**。→ 判据：**"再查一遍全量"是浪费**——增量令牌只对首查有效，续页必须仍走游标。
- **★局部更新里「省略 / null / 空串」都等于保留，真要清必须走显式清除数组**：`workboard.boards.upsert` 中**省略 `icon` 或 `color`、传 `null`、传空字符串都会保留现值**（对旧客户端也一样）；要清除必须传 **`clearAppearance: ["icon","color"]`**（或只列要清的那个）；**被列进数组的字段即使同请求还带了替代值也会被清掉**；`clearAppearance` **只能含 `"icon"`/`"color"`，空数组不产生任何变化**；不支持的旧 Gateway 不实现这个重置。→ 判据：**"传空串表示清空"是危险的想当然**——它在这套 API 里是 no-op，清空语义必须显式声明。
- **★对话框只保存它改过的字段，不拿整份表单覆盖别人刚改的列**：只保存名称、图标或颜色时，**已保存的列保持不变，包括对话打开期间另一名操作者做的列编辑**；列标签、颜色、描述、顺序与兜底列由 Board agent 改规则；**保存名称/图标/颜色不改列**。→ 判据：**"保存=提交整张表单"会造成静默回滚**——并发编辑必须按字段合并，不能按快照覆盖。
- **★卡片预览先净化再截断：纯文本、去 Markdown/HTML、留链接文字、压空白、400 字符**：消息预览是**纯文本**——**去掉 Markdown 格式与 HTML，保留链接标签文字，折叠空白**，然后按 **400 字符上限**截断；磁贴最多链接 **4 个 PR**，顺序为 **open → draft → merged → closed**，多出的只显示计数。→ 判据：**"直接渲染原文再 CSS 截断"会漏出格式与标签**——预览要在文本层净化，不是视觉层遮住。
- **★删除有硬边界：默认板与仍含卡的板不能删，且必须写权限 + 命名确认**：删除要**确认并点名看板**，且**需要写权限**；**默认板与仍含卡的板不可删除**；删除当前打开的板会**回到 Workboard 根页**；**板的 kind 永久**，要另一类只能新建，既有板保持 Cards 类型。→ 判据：**"删了再建"会丢结构**——kind 不可逆，删除前必须把"有没有卡"当作守卫条件。
- **★分页发生在过滤之后：人员筛选先作用在完整授权会话集，再分页**：`Load more sessions` **按每页 100 条**扩展视图，界面显示**已加载数与匹配总数**；**人员筛选先作用于完整的已授权会话总体，再分页**；**agent 筛选只收窄已加载视图，不改变已保存的看板范围**。→ 判据：**"先分页再过滤"会漏人**——过滤必须在数据库层、分页之前完成。
- **提升层**：工具（游标/增量令牌/显式清除）/ 工作流（并发编辑按字段合并）/ 可复用 Skill（列表页与局部更新契约清单）。触发词：nextCursor、sinceRevision、clearAppearance、400-character、open draft merged closed、pages of 100、default board、kind permanent。

## r983A · 视觉效果的"按业务分档"与版面几何硬判据

（来源：GitHub `Leonxlnx/taste-skill` README（`raw.githubusercontent.com/Leonxlnx/taste-skill/main/README.md` 19,343 B / `f044ee75b887`，2026-11-20 r983A 本轮实拉；逐串命中 `Shaders only on software, tech (technical hardware) and gaming pages` / `within a four-context WebGL budget with static phone and reduced-motion fallbacks` / `cafes, hotels, shops, studios and services get only the photo- and type-led ones, and zero WebGL` / `equal left and right content edges` / `one section per screen at desktop (1440x900)` / `long-headline stress tests`）

- **（r983A-1）先分类业务，再决定"能不能上特效"**：页面一律先归类为 software / gaming / tech / product / service / place 六类再排版；**shader 地面、滚动场景、程序化 3D 只发给 software / tech（技术硬件）/ gaming**，并且**总 WebGL context 上限 4 个**、手机与 `prefers-reduced-motion` 必须有**静态回退**；**咖啡馆、酒店、商店、工作室、服务类与日常实体产品只保留"照片 + 字体 + 平色"，WebGL 为零**；每页保留一个 hero 入场与 1–2 个 "moment"，而 moment 的形态也按类型选。→ 判据：**特效不是"越炫越高级"，是业务类型的函数**——给一家咖啡馆加 shader 不是加质感，是加噪音，还把移动端拖慢。**提升层**：可复用 Skill / 工作流。
- **（r983A-2）版面几何要写成可判定的数，不写"大气/留白舒服"**：桌面以 **1440×900 一屏一节**为基准；**左右内容边缘必须等宽对齐**；顶部导航固定、结尾 footer 是**单屏收尾**；hero 布局（split / centred / product / photo / place / collage / editorial / word / film / statement / triptych 等）各有一套**长标题压力测试**，标题超长时不是靠肉眼"看起来还行"。→ 判据：**版式问题先翻译成"哪条边不对齐、哪一屏溢出了"**——能数出来的才可验收；hero 只在短标题下好看，等于只测了 happy path。**提升层**：可复用 Skill。
- **触发词**：taste-skill、business type first、six page kinds、shader only tech/gaming/software、four-context WebGL budget、reduced-motion fallback、zero WebGL for place/service、one section per screen 1440x900、equal left and right edges、fixed nav、closing footer、long-headline stress test、hero layout deal。

## r1052A · 用"最坏数据"主动把界面打坏：break-ui 的边界数据集（来源：同上 emilkowalski/skills README；逐串命中 `Try to break the UI you built with worst-case data: long names, unusual emails, one-letter names, huge counts, empty lists, long labels`）
- **★正常数据只能证明"能看"，最坏数据才证明"不崩"**：必测六类——**超长姓名/超长标签、奇怪邮箱（加号、多级子域、超长本地名）、单字母名、巨大计数（999999+）、空列表、缺失头像**。→ 判据：**每类都要看四件事**：是否溢出容器、是否挤压相邻元素、是否截断到不可读、是否有兜底占位。
- **★空态与超长态是同一套布局的两个极端**：只测其一会漏。→ 判据：**同一组件至少跑"0 条 / 1 条 / 100 万条 / 单字符 / 200 字符"五档**，逐档截图对比。
- **★i18n 与缩放等价于最坏数据**：德语长词、中文无空格、200% 缩放都会撑破按英文短词设计的布局。→ 判据：**版面验收要在最长语言与 200% 缩放下各过一遍**。
- **提升层**：工作流（边界数据验收）/ 工具（截图对比）。触发词：break-ui、worst-case data、long names、one-letter names、empty lists、huge counts、overflow。

## r1053C · 性能回归按"每次构建采一份 trace 再纵向比"，采样窗口只罩住关注区（来源：agent-browser.dev/profiler 286,434B / `2bf10d02120f`，2026-12-03 r1053C 实拉；逐串命中 `CI regression checks -- Capture profiles per build and compare trace data over time` / `Find which steps in an agentic flow are most expensive` / `Trace data accumulates in memory while profiling is active (capped at 5 million events). Stop profiling promptly after the area of interest` / `Data collection on stop has a 30-second timeout`）
- **★性能回归的基线是"上一版构建的 trace"，不是某个绝对阈值**：每次构建采一份，按时间纵向比同类区间。→ 判据：**报告里能指出"哪一段变贵了"**；只给一个总分（如 TTI 3.2s）无法定位回归来自渲染还是脚本。
- **★采样窗口要小且对准关注区**：trace 在内存里累积（上限 500 万事件），采完立刻停；停止时收集有 30 秒超时，页面卡死会失败。→ 判据：**采到"关注区结束"就 stop**；全程开着采，事件上限一到就丢尾部，恰好丢掉最慢的那段。
- **★同时用它找"agent 流程里最贵的一步"**：交互成本（点击、填表）可按步骤量。→ 判据：**优化前先排序步骤成本**；凭感觉优化常打在便宜步骤上。
- **★落盘默认在临时目录**：不给输出路径时 profile 落到工具临时目录，交付/归档前要搬走（与"关闭即清"同一条纪律）。
- **提升层**：工作流（性能回归）/ 工具（trace 采集）。触发词：profiles per build、compare trace data over time、5 million events、stop promptly、30-second timeout、most expensive step。

## r1057A · 对话框验收用"可访问树是否只剩它"判 inert，用 activeElement 判焦点，用点击被遮挡判穿透（来源：agent-browser.dev/modern-web-guidance 11,261B / `bddd8995bffe`，2026-12-03 r1057A 本轮 `.md` 实拉；逐串命中 `Inert content is excluded from the accessibility tree` / `when the modal dialog works as the guide describes, the snapshot lists only the dialog` / `Check where focus landed` / `document.activeElement.id || document.activeElement.textContent` / `agent-browser checks which element is at the click point, so the click fails and names the dialog that covers the link` / `Press Esc and confirm that the page returns and focus goes back to the invoker`）

- **★`inert` 不用读属性，直接看快照里还剩谁**：模态对话框生效时，背景内容**被排除出可访问树**，`snapshot -i` 只应列对话框内的元素；背景仍出现 = inert 没生效。→ 判据：**用"可访问树的可见集合"验收遮挡**，比查 `inert` 属性/`aria-hidden` 更接近真实用户与辅助技术的感知。
- **★焦点要查"落在哪"，不是"有没有 autofocus"**：`eval "document.activeElement.id || document.activeElement.textContent"` 应落在对话框内的安全动作（示例是 Cancel）；仍停在触发按钮或 body 上，说明没把焦点移进来。→ 判据：**初始焦点必须指向"最不危险"的动作**，且要用运行时值验收。
- **★点击穿透用"命中的是谁"来判**：agent-browser 点击前会算点击点上的元素，被对话框盖住时**直接失败并点名遮挡元素**，不会"点了个寂寞还返回成功"。→ 判据：**遮挡类缺陷要靠"拒绝执行"暴露**，这比截图肉眼判断可靠。
- **★关闭要验"焦点回到触发者"**：`Esc` 后 `document.activeElement` 应回到打开它的按钮；不回归 = 键盘用户丢失位置。→ 判据：**对话框验收四件事：快照只剩它、初始焦点在内、背景点击被拒、关闭焦点回归**，四件缺一不算通过。
- **提升层**：可复用 Skill（对话框验收清单）/ 工作流（可访问性验收）。触发词：inert excluded from accessibility tree、snapshot lists only the dialog、document.activeElement、covered by dialog、Esc returns focus to invoker、modal acceptance four checks。

## r1057B · 减少动效要"能算出来再录下来"：set media → matchMedia → computed duration → 双份录像（来源：agent-browser.dev/modern-web-guidance 11,261B / `bddd8995bffe`，2026-12-03 r1057B 本轮 `.md` 重新实拉；逐串命中 `The guide asks for transforms only under prefers-reduced-motion: no-preference and a shorter fade under prefers-reduced-motion: reduce` / `agent-browser set media reduced-motion` / `matchMedia('(prefers-reduced-motion: reduce)').matches` / `getComputedStyle(document.querySelector('dialog')).transitionDuration` / `set media always sets both preferences` / `also resets the color scheme to the browser default` / `Record the transition so a person can review the motion, not only the duration`）

- **★`prefers-reduced-motion` 的验收要三层，缺一层都不算过**：① 偏好确实被页面感知（`matchMedia('(prefers-reduced-motion: reduce)').matches` 为 true）；② 计算样式真的变了（`getComputedStyle(...).transitionDuration` 从 `0.3s` 变 `0.1s`）；③ 实际运动也变了（录像对比：默认缩放淡入 vs 减少动效全尺寸淡入且更快结束）。→ 判据：**"写了 media query"只是代码存在**；只看 CSS 或只看录像都会漏"选择器写对但没生效/生效了但动画仍很长"。
- **★无参 `set media` 是"复位全部媒体偏好"，不是"只复位动效"**：它会把 reduced-motion 设回 `no-preference`，**同时把 color scheme 重置为浏览器默认**。→ 判据：**同一轮里还要验深色模式就先重设 `dark`**；把"复位"当单项操作，会让后续配色断言在错误偏好下跑。
- **★动效结论要给人看，不能只给毫秒数**：规格只规定"减少时更短/不做位移"，是否体感正确需要录像；录制要覆盖完整过渡（示例 `wait 500` 兜住 0.3s），默认与减少各录一份再对比。→ 判据：**数值证明"变了"，录像证明"变得对"**；交付 UI 动效验收时两份都要。
- **提升层**：可复用 Skill（减少动效验收）/ 工作流（媒体偏好模拟）。触发词：prefers-reduced-motion reduce、set media reduced-motion、matchMedia matches、computed transitionDuration、0.3s to 0.1s、set media resets color scheme、record both versions。

## r1059B · 规范只负责"该写什么"，行为必须回到页面上验；长指导先落文件再读（来源：agent-browser.dev/modern-web-guidance 11,261B / `bddd8995bffe`，2026-12-03 r1059B 实拉；逐串命中 `The guidance shapes the code an agent writes, but it does not run that code` / `it cannot tell you whether a dialog holds focus, whether a transition respects reduced motion, or whether a fix removed the layout shift it targeted` / `retrieve` / `larger than 9,500 bytes and standard output is not a file, the CLI writes the text to a file in the system temporary directory and prints that path instead` / `Read the file before you apply the guidance`）

- **★把"查规范"和"验行为"拆成两步，不能互相冒充**：Modern Web Guidance 只回答"这个组件该用哪个平台 API、需要哪些 fallback"，它不运行代码；焦点是否真的留在对话框、过渡是否真的尊重 reduced-motion、修复是否真的消掉了布局偏移，必须用 `vitals` / `set media` / `record` / `snapshot`+`eval` 在构建后的页面上验。→ 判据：**引用了正确规范 ≠ 页面行为正确**；验收证据只能来自运行时。
- **★检索型 CLI 的大输出会改道临时文件，必须先读再执行**：`retrieve` 结果超过 9,500 字节且 stdout 不是文件时，CLI 把全文写到系统临时目录并只打印路径；要自己控制位置就重定向到文件。→ 判据：**看到"已保存到 /tmp/xxx.md"不能当拿到内容**——直接按记忆施工会漏掉后半段规则；先 Read，再落地。
- **★任务分工表要当验收清单用**：布局偏移→`vitals`；减少动效→`set media` + `record`；对话框焦点/背景 inert→`snapshot`+`eval`+`click/press`。→ 判据：**每个"应该"都要绑定一个可观测指标**，否则规范条目只是文案。
- **提升层**：工作流（规范→实现→运行时验证）/ 可复用 Skill（UI 验收分工）。触发词：guidance does not run code、dialog holds focus、reduced motion、layout shift removed、9,500 bytes、writes the text to a file、read the file before applying。

## r1070A · 手势优先的界面物理：可打断、先投掷再吸附、软边界与字号联动（来源：GitHub `emilkowalski/skills`·`skills/apple-design/SKILL.md` 22,852B / `7fbacf928637`，2026-12-04 r1070A 实拉）

- **★可打断是第一位：新动画从"屏幕上现在的值"起步，不从目标值起步**：手势驱动的元素必须随时能被抓住、反向、改道；反向时把当前速度带进新目标，别硬切（硬切会出现"撞墙"）。2D 运动拆成 X/Y 两个独立弹簧，否则两轴速度不同会走斜。→ 判据：**中途抓住会跳一下，就是不可打断**；`transition` / `@keyframes` 天生不可抓取，手势路径别用。**提升层**：模型（动效判断）/ 可复用 Skill（交互基线）。
- **★松手后先投影、再吸附：目标从"投掷落点"里选，不从松手点选**：用指数衰减 `project(v) = (v/1000)·d/(1-d)`（d≈0.998 常规滚动、0.99 更利落）算出投影终点，吸到离投影点最近的档位，再把松手速度交给弹簧。→ 判据：**物理课本的 `v²/(2a)` 不是 Apple 口径**，用它算短程会明显偏近；滑动列表/底部抽屉的"甩得动"就靠这一步。**提升层**：工具（投影函数）/ 工作流。
- **★边界要软、手势要先并行再淘汰**：越界时按 `rubberband = overshoot·dim·0.55/(dim+0.55·|overshoot|)` 递增阻尼，而不是硬停；判定方向前留约 10px 迟滞，第一下移动就并行识别所有可能手势，意图明确后再取消失败者。→ 判据：**硬停读作"卡死"，渐进阻力读作"到头了"**；只报最终态的 `swipeleft` 类事件会丢掉过程反馈。**提升层**：工具（阻尼/迟滞参数）/ 工作流。
- **★字号变了，字距和行高要跟着变，布局也要跟着缩放**：大标题用负字距、小字用略正字距，行高随字号反向（大字紧、正文松）；间距用 `rem/em` 跟随系统字号，别写死 px。→ 判据：**一个 `letter-spacing` 打天下，必有一处是错的**；用户调大字号后布局崩，说明字号没进布局系统。**提升层**：模型（排版判断）/ 可复用 Skill（排版基线）。
- **提升层**：模型（动效与排版判断）/ 工具（投影、阻尼、迟滞参数）/ 可复用 Skill（手势界面基线）。触发词：interruptible、presentation value、velocity handoff、projection、decelerationRate 0.998、rubber band、hysteresis 10px、optical sizing、negative tracking。

## r1071B · 性能结论要分"实验室"与"现场"两栏（来源：同上 `chrome-devtools-mcp` README，逐串命中 `record traces and extract actionable performance insights` / `Performance tools may send trace URLs to the Google CrUX API to fetch real-user experience data` / `presenting field data alongside lab data` / `source-mapped stack traces`）

- **★lab 与 field 并列，不能互相替代**：trace 采到的是实验室数据（可控环境、可复现），CrUX 给的是现场真实用户数据（真实设备/网络分布）；结论里两栏都写，并标明采样条件。→ 判据：**实验室 60fps 不代表用户不卡**——现场受低端机、弱网、缓存状态影响；只报一栏就是把"我这儿好"当成"大家都好"。**提升层**：工作流（性能验收口径）/ 模型（结论表述）。
- **★控制台错误要带 source map 还原后的栈**：压缩产物里的报错必须还原到源文件与行列，否则"第 1 行第 48213 列"无法定位。→ 判据：**不能定位的报错等于没有报错**；source map 是让前端错误可行动的最低条件。**提升层**：工具（栈还原）/ 工作流（排障）。
- **提升层**：工作流（双口径性能验收）/ 工具（trace、CrUX、source map）。触发词：lab vs field、CrUX real-user、trace insights、source-mapped stack。

## r1071C · 默认吐旧范式是训练数据问题，用"原生优先 + 轻量降级"纠偏（来源：GitHub `GoogleChrome/modern-web-guidance-src` README 114,790B / `e3e7f7be4446`，2026-12-04 r1071C 实拉；逐串命中 `Coding agents often default to older patterns because LLM training data contains vast amounts of legacy code` / `bloated JavaScript for tasks that now have native, high-performance web platform solutions` / `Responsible Fallbacks` / `lightweight fallbacks instead of heavy polyfills or legacy libraries` / `legacy-scan .`）

- **★先问"平台有没有原生做法"，再考虑库**：模型默认倾向训练数据里的旧写法（手写弹层、轮播、表单校验），先查原生能力（dialog/popover/`@supports`/原生 switch 等），确有缺口再上库。→ 判据：**旧范式不是"能用"，是"多背了一份 JS 与可访问性债"**；原生优先直接减少体积与状态 bug。**提升层**：模型（选型偏好）/ 工具（平台能力）。
- **★降级要"轻"，不要"重 polyfill 或旧库"**：能力缺失时给最小 fallback（特性检测 + 简化实现），不引入整包 polyfill。→ 判据：**为 2% 的旧浏览器背 200KB 依赖，是拿多数用户的性能补贴少数场景**；轻降级把成本关在缺口内。**提升层**：工作流（兼容策略）/ 工具（特性检测）。
- **★现代化要用扫描证据定位，不凭印象**：跑 `legacy-scan` 一类检查列出命中的旧模式文件与行，再按清单改；改完复跑看命中是否下降。→ 判据：**"感觉该升级了"无法验收**；以命中数为前后指标，现代化才有完成定义。**提升层**：工具（扫描）/ 工作流（前后对比）。
- **提升层**：模型（原生优先）/ 工具（特性检测、legacy-scan）/ 工作流（轻降级、命中数验收）。触发词：legacy patterns、native platform first、responsible fallbacks、no heavy polyfill、legacy-scan。

## r1076A · UI 审计三证门槛：契约 / 运行时 / 唯一改法，缺一不出报告（来源：GitHub `ibelick/skills`·`skills/improve-ui/SKILL.md` 7,830B / `fa2ac808f6d9`，2026-12-04 r1076A 实拉；逐串命中 `Keep a candidate only when all three proofs exist` / `Cite a binding design decision for this property and scope` / `do not establish a contract` / `Prove that the cited owner, value, or behavior reaches the affected surface through the traced runtime path` / `State one change required by the evidence` / `the correction requires inventing product intent, reject the candidate` / `try to falsify each candidate` / `Stop at three` / `No supported findings were found.`）

- **★候选不等于发现，必须同时过三证**：①**契约**——该属性、该范围上有绑定的设计决策，或同一任务内用户可见呈现/文案的直接矛盾；`prefer`、`generally`、名字、省略、重复、"没有例外记录"都**不构成契约**。②**运行时**——证明被引用的 owner/值/行为确实沿追踪到的渲染路径到达受影响表面；**不比较不同归属层、不同生命周期状态**。③**唯一改法**——能说出一个由证据要求的改动，并点名要复用的 token/变体/原语；**证据定不出正确选择、方案里含"或"、需要发明产品意图 → 直接丢弃**。→ 判据：**"看起来不一致"是可复现 bug 的起点，不是结论**；三证缺一，报出来就是让执行者去猜产品意图。**提升层**：工作流（审计判据）/ 可复用 Skill。
- **★报之前先自我反证一轮，按六种理由删**：重开每条被引来源试图证伪——问题与引用实现不完全对应 / 规则不管该属性与该表面 / 反证显示差异是有意为之 / 证据支持多个改法 / 改法在发明意图 / 另一条 finding 是同一根因。**只有活下来的才进表**。→ 判据：**审计的产出质量由删掉多少条决定**，不是由报出多少条决定。**提升层**：工作流。
- **★最多报 3 条，按"证据强度→用户影响→覆盖面→修复成本"排序，且不凑数**：没有存活项就写 `No supported findings were found.` 与 `No supported recommendation.`。→ 判据：**"必须给点建议"会逼出伪发现**；敢交白卷才是可信审计。**提升层**：工作流 / 可复用 Skill。
- **★范围先收敛再追路径，不靠全仓搜差异**：选**一个可部署应用 + 一个一致的 surface family**（代表一个主任务），从 routes/layouts 沿**真实渲染路径**追 compositions→共享组件→变体→解析后的 token→样式；连接只能由渲染、import、props、解析后的配置、CSS 继承或表面加载的生成物证明——**同名、相似 token、仓库邻近、概念相关都不算连接**；无关应用、预览器、配置器、生成注册表、遗留系统、企业变体一律排除。另：**接入性与 HTML/ARIA 语义类发现未获明确要求时不报**；修正主要改变"行为是否可用"而非"呈现"的，也不属于设计发现。→ 判据：**审计范围是一个表面，不是整个仓库**；全仓 grep 只会把"实现差异"误报成"设计漂移"。**提升层**：工作流（范围与证据链）。

## r1076A · 审计与执行分离：只读产出"自包含计划"，一份计划对一个决策（来源：同上 `improve-ui/SKILL.md` 7,830B / `fa2ac808f6d9`，2026-12-04 r1076A 实拉；逐串命中 `Strictly read-only on product source` / `Create or edit files only under `design-plans/`` / `Do not install dependencies, run formatters, commit, push` / `Make every plan self-contained; its executor has no context from the audit or conversation` / `Write one plan per selected change, never one per symptom` / `If asked to fix or improve directly, offer a plan; never implement it`）

- **★审计只读、执行另起**：审计阶段不改产品源码，只在 `design-plans/` 下写计划；不装依赖、不跑 formatter、不 commit/push、不动工作树、不顺手更新设计文档（要改文档就写进计划交给执行者）。→ 判据：**审的人动手改，证据链就断了**——改动一旦混进审计，无法再区分"观察到的问题"与"我改出来的问题"。**提升层**：工作流（职责分离）/ 工具（只读边界）。
- **★计划必须自包含**：执行者**看不到审计过程与对话**，每份计划要写清精确文件与 owner、要复用的 token/变体/原语与范例、受影响表面、以及怎么验证；否则执行者只能猜，等于把审计结论丢了一半。→ 判据：**计划的验收标准是"换一个 agent 也能照做"**。**提升层**：可复用 Skill（交接契约）/ 工作流。
- **★一份计划对一个"被选中的决策"，不是对一个症状**：同一决策引发的多处症状合并成一份计划；报完 findings 停下来问用户要落哪条，用户已指定就按该范围走；被要求"直接改好"时**只给计划，不实施**。→ 判据：**按症状开计划=同一处改 N 遍还互相打架**。**提升层**：工作流。

## r1080B · 动效评审十条硬标准 + 编排四关系 + 修复优先级阶梯（来源：GitHub emilkowalski/skills·skills/review-animations/SKILL.md（SHA 70bb73c016d0）与 skills/choreograph/SKILL.md（SHA 965f7b1ee991），2026-12-04 r1080B 本轮实拉；逐串命中 transition: all / ease-in on any UI / transform-origin: center / scale(0) / prefers-reduced-motion / One entrance per container / Never stagger on high-frequency / Uniform stagger is forbidden / Delete the animation）

- **★动效按"看多少次"分级，而不是按"好不好看"分级**：键盘触发与每天 100+ 次的动作不做动画；每天几十次只留减弱动效；偶尔出现的用标准时长；罕见/首次才允许惊喜。每条动效必须能回答"为什么动"——空间连续、状态指示、反馈、解释、避免跳变；高频元素上写"看起来酷"直接判为阻断项。→ 判据：**同一个动效在第 1 次和第 50 次的价值不一样**；先问频率再问效果，能删掉大半"到处入场"。**提升层**：模型（动效决策）/ 可复用 Skill（评审清单）。

- **★UI 动效的五条物理红线：ease-out、300ms 内、从触发点缩放、不从 scale(0) 开始、只动 transform/opacity**：进入/退出用 ease-out 或更强自定义曲线，UI 上用 ease-in 是阻断项（它把用户最关注的时刻推迟）；弹层/下拉/提示从触发器 origin 缩放，不是 center；不要从 scale(0) 出现，用 0.9–0.97 加透明度；只动 transform 与 opacity，动 width/height/margin/padding/top/left 是性能问题；快速重复触发与手势驱动必须可中断（transition/spring 从当前状态重定向，不是 keyframes 重播）；reduced-motion 下保留透明度、去掉位移，hover 动效要用 pointer: fine 门控；按下/按住/危险确认的进入慢、系统响应快，进出不对称。→ 判据：**"能跑"的动效仍可能是回归**——迟到、来源错、掉帧、每次都用一遍，都是缺陷。**提升层**：工具（评审阈值）/ 工作流（实现检查）。

- **★编排先减动作再谈时序：一容器一次入场；只有顺序承载意义才排序**：先给每个元素分 Lead/Support/Decoration/Static，Static 包括"内容在动的容器"；同一容器父级入场与子级 stagger 只能二选一；高频或键盘触发的列表、菜单、命令面板不做 stagger；统一 delay 的 stagger 像节拍器，必须按重要性做出差异；产品 UI 的 stagger 间隔 30–80ms、整组 300ms 内，长列表只编排前几个；退出同时、更短、更简单，不反向 stagger；方向跟随阅读方向或因果；交接处让第二段略早于第一段结束。→ 判据：**"每个都动一下"不是精致，是排队**——用户要等界面表演完才能用。**提升层**：工作流（编排决策）/ 可复用 Skill（时间线表）。

- **★修复按"删→减→改缓动→改原点→可中断→上 GPU→不对称→抛光→可达性"的顺序提**：能删先删，其次缩短/减小位移/减少属性，再改曲线与 origin，再谈弹簧与合成层，最后才是模糊、stagger、starting-style 等抛光；评审输出固定为 Before / After / Why 三列表，每条给 file:line，数值从标准表取而不是估。裁定只有 Block 与 Approve 两档：出现感受级回归、高频/键盘动作上做动画、UI 上用 scale(0) 或 ease-in、能用 GPU 却动布局属性，即 Block。→ 判据：**先抛光后删减会让代码越修越重**；把"改哪个值"和"为什么"分开写，评审才可复核。**提升层**：工作流（修复顺序）/ 可复用 Skill（评审输出契约）。

触发词：review-animations、transition all、ease-in、scale(0)、transform-origin、300ms、prefers-reduced-motion、one entrance per container、uniform stagger、lead support decoration static、Before After Why、Block Approve。

## r1080C · 布局位移按"慢网+冷缓存+双宽度"审，修因不修症（来源：GitHub emilkowalski/skills·skills/fix-layout-shift/SKILL.md（SHA 9889832e0aa2），2026-12-04 r1080C 本轮实拉；逐串命中 Slow, cold, and two widths / Fix the cause, not the symptom / Expected movement is not a shift / Every fix gets a before and after / Layout Instability API misses shifts / Mis-tap / Jump / Jitter / size-adjust / tabular-nums）

- **★位移审计的三个前提：慢网、禁缓存、手机与桌面两种宽度**：用 Slow 4G 或更慢、关缓存、390px 与 1440px 各跑一遍；只测首屏加载不够，要把登录后主流程也跑成 flow——交互后 500ms 内的位移标 afterInput，再逐条判断"是不是用户刚刚要求它动的"。Layout Instability API 会漏掉 transform、跨域 iframe 内位移、不推动其他元素的增长与屏外内容，所以必须"先测量、再看录像"；快机器热缓存下通过不算通过。→ 判据：**开发者看不到的位移，用户会在第三跳时点错按钮**；只报数字不看视频会漏掉一整类问题。**提升层**：工作流（审计条件）/ 工具（限速与录像）。

- **★先分清"响应"与"位移"，再按 Mis-tap / Jump / Jitter 分级**：用户当下要求发生的移动（展开手风琴、插入一行）是界面响应，不是位移；没有任何用户动作解释的移动才是位移。严重度按后果排：可点元素在可点期间移动（Mis-tap）> 无解释的可见跳动（Jump）> 数字变宽、hover 加 1px 边框之类的小抖动（Jitter）。交互后要逐项检查：表单报错把提交按钮顶下去、按钮文案 Save→Saving 变宽、计数 9→10、hover 加粗、弹窗出现导致滚动条消失、无限列表加载把正在读的内容推走、toast 或新版本横幅。同一原因引发的多处位移合并成一条，共用组件修一次。→ 判据：**按症状逐页修会让同一个 Avatar 缺尺寸在六个页面各修一遍**；按原因分组才是一次修完。**提升层**：模型（响应 vs 位移的判定）/ 工作流（分级与归并）。

- **★修因不修症：让最终尺寸在内容到达前就已知；每个修复配同条件前后对比**：可用手段只有预留空间、显式宽高、字体度量匹配（fallback 字体加 size-adjust 与 overrides）、等宽数字（tabular-nums）、与内容同尺寸的骨架；禁止用"先隐藏整页/淡入/延迟渲染"把跳动盖住——那是更慢的跳。每个修复在同样限速与缓存条件下录 before/after 并排视频，after 里仍有红框就回到诊断，没修好。→ 判据：**"看起来不跳了"可能是页面更慢了**；能拿出并排视频的修复才可信。**提升层**：工具（预留与字体度量）/ 工作流（修复证明）/ 可复用 Skill（位移审计交付格式）。

触发词：layout shift、CLS、Slow 4G、cache disabled、390px 1440px、afterInput、Mis-tap、Jump、Jitter、size-adjust、tabular-nums、reserved space、before after video。

## r1081B · 手势分两段算：按下时元素就是手指，松手后才交给物理（来源：GitHub `emilkowalski/skills`·`skills/gestures/SKILL.md`（SHA `94c0e891ff6dc4479eca3c5582b34b6d591d76dd`），2026-12-04 r1081B 本轮实拉；逐串命中 `1:1 means 1:1` / `Drive position from a useMotionValue (or direct transform writes), never a spring or a transition` / `No React state per move event` / `Never use a keyframe animation on anything a gesture can touch` / `Write transform directly on the dragged element` / `Never update a CSS variable on a parent to move children` / `Vaul's drag laggy past ~20 list items` / `Dismiss on distance OR velocity` / `~40–50% of travel` / `Bounce belongs only at the end of a drag` / `closed by a button press gets zero bounce` / `Keep bounce at 0.1–0.3` / `Snap-back is fast` / `Two separate animations drift apart the moment a gesture is interrupted` / `An element dismisses in the direction it entered`）

- **★按下阶段要 1:1，不许加弹簧或缓动**：指针按下时元素就是手指——位置用 motion value 或直接写 `transform` 驱动，不加 easing、不加 duration、不加 spring；每帧不要 `setState`，指针移动触发重渲染会掉帧。松手才进入第二阶段：用松手速度给 spring 播种，绝不用 keyframe。→ 判据：**拖起来"像隔着糖浆"就是跟踪段加了弹簧**；手势能碰到的元素用 keyframe，等于放弃中途抓取。**提升层**：模型（两阶段判定）/ 工具（motion value）。
- **★`transform` 写在被拖元素本身，不要改父级 CSS 变量**：CSS 变量可继承，父级一变，所有后代都要重算样式——Vaul 的抽屉在列表超过约 20 项后拖动卡顿就是这个原因，改成在元素上直接写 `transform` 即恢复。→ 判据：**"组件越多越卡"先查继承型变量**，而不是先怀疑浏览器。**提升层**：工具（渲染路径）/ 工作流（性能定位）。
- **★松手判定用"距离或速度"双阈值，回弹只给真正施过力的拖拽**：过行程约 40–50% 触发关闭，快速轻甩也应触发，只看距离会让快甩感觉被忽略；bounce 只在拖拽释放时出现（有外力），按钮关闭是 0 bounce；量级 0.1–0.3，元素越小需要越大才读得出同样的弹性；没过阈值要快速 snap-back，慢回弹像界面在慢慢反对用户。→ 判据：**所有甩动都落在同一个位置=假物理**；给按钮关闭加回弹=凭空多出一个力。**提升层**：工具（阈值参数）/ 模型（力从哪来）。
- **★联动值只留一个真源，进出必须同轴**：遮罩透明度从拖拽进度派生（`useTransform(y, ...)`），不要和抽屉各自动画——手势一旦被打断，两条独立动画立刻漂移；元素从哪个方向进来，就从哪个方向退出（底部滑入的 toast 用下滑关闭），反向入口的关闭方向不用教就能懂。抽屉/底部弹层默认用成熟库，别手写；纯 CSS 的 iOS 感曲线是 `cubic-bezier(0.32, 0.72, 0, 1)` / 500ms，小浮层改约 200ms，拖拽中（`data-swiping`）必须关掉 transition。→ 判据：**遮罩比抽屉淡得慢/快，就是两个真源**；关闭方向与进入方向不同轴，用户得先学一遍。**提升层**：工作流（状态派生）/ 可复用 Skill（手势基线）。

触发词：gesture、drag 1:1、track phase、release spring、useMotionValue、no keyframe、transform on element、CSS 变量继承、Vaul 20 items、distance or velocity、40–50%、bounce 0.1–0.3、snap-back、linked values、enter exit same axis、Base UI Drawer、cubic-bezier(0.32,0.72,0,1)。

## r1082A · 材质层级、字号相关字距与三类偏好信号（来源：GitHub `emilkowalski/skills`·`skills/apple-design/SKILL.md`（SHA `97ec82d4ef630ff7f6f2fd283dc04702a63fcea4`），2026-12-04 r1082A 本轮实拉；逐串命中 `Never stack a light translucent surface on another` / `Bigger surfaces should read as thicker` / `Scroll edge effects, not hard dividers` / `Materialize, don't just fade` / `Tracking (letter-spacing) is size-specific` / `Leading (line-height) tracks size inversely` / `prefers-reduced-transparency` / `prefers-contrast` / `relativeVelocity = gestureVelocity / (targetValue − currentValue)` / `fire on the same frame`）

- **★半透明材质按"重量"分层，浅色不能压浅色**：侧栏/结构区用更重更深的材质分区，按钮等交互件用更轻的材质吸引注意；**两块浅色半透明面叠在一起，可读性直接崩**。表面积越大要读作越"厚"——更强 blur + 更深阴影，小 chip 则相反。→ 判据：**文字在两层玻璃上开始发灰，就是材质层级错了**；大面板和小按钮用同一档 blur/阴影，看起来像贴纸不像材质。**提升层**：模型（材质层级判断）/ 可复用 Skill（视觉基线）。
- **★滚动边缘用渐隐/模糊过渡，不要 1px 分隔线；玻璃进场要"材质化"**：吸顶栏与内容交界处用一小段 blur/渐变遮罩，只在浮动 UI 真正压住内容的位置出现，比硬边框更像浮层；毛玻璃进场别只淡入透明度，把 **blur 半径与 scale 一起动**，表面才像一块材料到场。→ 判据：**每个吸顶栏下都挂一条灰线=把浮层做成了表格**；玻璃只做 opacity 0→1，进场像一张贴图。**提升层**：工具（CSS 组合）/ 模型（层次表达）。
- **★字距随字号变、行高与字号反向，层级用"字重+字号+行高"一组定**：大标题要负字距（字越大越显松散），正文接近 0，小字略正；大字号收紧行高、正文放松；只靠放大字号做层级会又散又挤。用户放大字号时布局要跟着走——间距用 `rem/em`，不要写死 px。→ 判据：**一套 letter-spacing 用到所有字号，必有一处难看**；系统字号调大后按钮文字溢框=间距写死了。**提升层**：工具（排版参数）/ 可复用 Skill（排版基线）。
- **★无障碍是三个独立信号，不是一个 `prefers-reduced-motion`**：减弱动效时用短促的 opacity 交叉淡入替代滑动/弹簧（不是"完全没反馈"），去掉弹性与视差；`prefers-reduced-transparency: reduce` 时提高背景不透明度、去掉 blur；`prefers-contrast: more` 时改近实底 + 明确对比边框。→ 判据：**只写了 reduced-motion，玻璃面板在"减弱透明"下仍然透**，说明只覆盖了三分之一；把动效直接设为 none，状态变化就失去可感知的确认。**提升层**：工作流（验收清单）/ 可复用 Skill（无障碍基线）。
- **★拖拽转动画的速度要归一化后再交给弹簧**：`relativeVelocity = gestureVelocity / (targetValue − currentValue)`；元素在 y=50、目标 150（还差 100px）、手指 50px/s，则初始速度 0.5。Motion/Framer Motion 吃绝对 px/s 就直接传原值——**先确认库要哪种口径，再传**。→ 判据：**松手瞬间速度"断一下"或甩得明显偏近/偏远，多半是口径传错**；剩余距离越小，同一手势速度应给出越大的相对初速。**提升层**：工具（参数换算）/ 工作流（手势→动画交接）。
- **★多模态反馈三律：因果、同帧、克制**：反馈要挂在真正的因果事件上（开关翻转、吸附归位那一刻），视觉/声音/触觉必须**同一帧**触发——中间夹一个 CSS transition 就会拖后，幻象立刻破；只给成功、错误、提交、吸附这类有意义的时刻加，满屏都反馈等于训练用户忽略。→ 判据：**声音比动画晚半拍，就是没同帧**；每个点击都带震动，重要反馈反而没人注意。**提升层**：模型（反馈取舍）/ 可复用 Skill（交互基线）。

触发词：material weight、translucent stacking、backdrop-filter、scroll edge fade、materialize、letter-spacing per size、leading inverse、rem spacing、Dynamic Type、prefers-reduced-transparency、prefers-contrast、relativeVelocity、same frame feedback、haptics。

## r1082B · 掉帧诊断：先问动的是哪一级属性、跑在哪个线程（来源：GitHub `emilkowalski/skills`·`skills/animation-performance/SKILL.md`（SHA `c7dd441dde8d597c877e851ed9f9601249351591`），2026-12-04 r1082B 本轮实拉；逐串命中 `16.7ms` / `8ms` / `Composite only` / `Layout + paint + composite` / `JavaScript always runs on the main thread` / `motion 14.2+` / `Add it only once you see the shift or measured dropped frames` / `Keep animated blur under 20px`）

- **★帧预算按最小档算，不按手边机器算**：60fps 每帧 16.7ms（1000/60），120Hz 屏只有 8ms——手机和不少笔记本都是 120Hz，按 8ms 设计。复杂页面一次重排可超过 100ms，那不是掉一帧，是掉十几帧。→ 判据：**"我这台很顺"不构成结论**；报告里必须分开写"读代码确认的"和"需真机录屏确认的"，并在中端真机上远程调试，桌面 CPU 降频模拟不了弱 GPU 和内存压力。**提升层**：模型（性能判断）/ 工作流（验收口径）。
- **★属性分三级成本，先降级再谈优化**：合成级 `transform`/`opacity` 最便宜；绘制级 `box-shadow`/`border-radius`/`color` 每帧重绘；布局级 `width`/`height`/`padding`/`margin`/`top`/`left` 最贵，一个元素变大会带动周围全部重排。换法：宽高/内边距长大→`scale()`；`top/left/margin` 位移→`translate()`；`display/visibility` 切换→`opacity` + 结束后 `visibility: hidden`；`box-shadow`→`filter: drop-shadow()`（Chrome 走合成，其他引擎可能仍重绘，需实测）。→ 判据：**开着侧栏时整页跟着重排，就是动了 `margin-left`**；阴影动画卡顿，多数是把 `box-shadow` 当成了便宜属性。**提升层**：工具（属性替换表）/ 工作流（诊断顺序）。
- **★先问动画跑在哪个线程，"JS"不等于"主线程"**：`requestAnimationFrame` 驱动的（GSAP、Motion 的 layout 动画）永远在主线程，主线程一忙就迟到；CSS transition/keyframes 与 WAAPI 可被硬件加速，页面在取数/注水也不受影响。Motion 14.2+ 才把 `x/y/scale/rotate` 简写合并成一条加速 `transform`，旧版要写完整 `transform: "translateX(100px)"`；`layout`/`layoutId`/`onUpdate`/`useTransform`/拖拽值恒在主线程。→ 判据：**掉帧只发生在导航、加载、 hydration 期间，就是线程冲突**，把这段动画挪到 CSS/WAAPI，而不是加 `will-change`；Vercel 仪表盘的 tab 指示器就是导航时用共享布局动画掉帧、改 CSS 后恢复。**提升层**：工具（驱动选型）/ 模型（线程归属）。
- **★`will-change` 是最后一步，不是第一步**：只在真的看到起止位移 1px，或实测掉帧后才加——浏览器本来就会提升在动 `transform`/`opacity` 的元素，常规路径上加了等于白占显存；只加在真正做动画的元素上，绝不上 `*` 或大容器，图层越大合成越贵。→ 判据：**一上来先撒 `will-change` 再谈"好像顺了"不算诊断**；每修一处都要说清命中的是哪条原因（属性错级/主线程忙/每帧重渲染/继承变量/模糊过大）。**提升层**：工作流（修复顺序）/ 工具（GPU 图层）。
- **★动画里的模糊压在 20px 以内**：`filter: blur()` 一高就贵，Safari 尤甚；交叉淡入用 2–5px 就够软化，别用 20px 以上去做"毛玻璃感"的过渡。→ 判据：**只有加了模糊的那版掉帧、去掉就好，先量 blur 半径**，不要先怀疑库。**提升层**：工具（参数上限）。

触发词：frame budget、16.7ms、8ms、composite only、layout property、scale instead of width、drop-shadow、main thread、WAAPI、motion 14.2、will-change last、blur 20px。

## r1084B · 从设计稿到原生代码的三分与四条静默失败（来源：`designed-by-ai/skills`·`skills/design-mobile-apps/implementing.md` 21,285B / `a1a4e61c4d05`，2026-12-04 r1084B 一手实拉；逐串命中 `Structure, layout and styling are the spec` / `Content is placeholder` / `The mockup draws the app's chrome` / `the default \`flexDirection\` is \`'column'\`` / `routes \`Text strings must be rendered within a <Text> component.\` through \`console.error\`` / `React Native core exports a \`SafeAreaView\` of its own that only insets on iOS`）

- **★设计稿转代码要先做三分：结构是规格、内容是占位、chrome 归导航**：元素层级/flex 方向/间距/尺寸/颜色/字号/圆角/图片 URL/图标名**逐项照搬**；姓名、数字、文案、头像、"选中"状态都是占位，要换成真实 state/props/API 数据；tab bar、header、drawer 在设计稿里每屏都画，是因为每屏是独立文档，**实现时属于导航层，只建一次**。→ 判据：**把占位内容原样上线＝假数据当功能**，把 chrome 复制到每屏＝返回栈一渲染就重影。**提升层**：工作流（设计→实现的分解口径）。
- **★Web 写法移植到 React Native 有三处"编译通过但屏幕是错的"**：① `display:flex` 在 web 是行、RN 默认 `'column'`，`class="flex items-center gap-3"` 会变成竖排，**每个 flex 都要显式给方向**；② 裸字符串不在 `<Text>` 里会**静默消失**——开发构建只走 `console.error`，生产构建什么都不报，三元/`&&` 分支/`{' '}` 里的字符串同样算；③ 设计稿是无刘海无边界的固定框，真机上 header 会钻到状态栏下、底栏会压到 home indicator，**每条边只能有一层负责**：带 native-stack header 的屏只管 bottom，无 header 的屏（含无 header 的 modal）自己管 top+bottom。→ 判据：**"跑起来没报错"不构成验收**，这三类必须逐条目检。**提升层**：工作流（移植检查表）/ 工具（safe-area-context）。
- **★安全区要用 `react-native-safe-area-context`，不是核心的 `SafeAreaView`**：核心那个**只在 iOS 生效**；Expo SDK 54 起 Android 默认 edge-to-edge，内容同样画到系统栏下。`SafeAreaProvider` 放 app 根；`react-native-screens` 另建的视图层级（原生 modal/路由根）可能要自己的 provider，按实际 inset 查。→ 判据：**iOS 上看着对、Android 上顶到状态栏**，多半就是用了核心组件。**提升层**：工具（安全区组件选择）。
- **★设计 token 移植有两处"看起来复制了其实没有"**：`--radius` 是**基数不是值**，`--radius-xs … 4xl` 由 `calc()` 派生，要算成数字；`--shape` **恒存在**，值是 `round` 或 `squircle`，要测值而不是测存在（squircle 会开 `corner-shape` 并乘 `--shape-multiplier`，RN 两者都没有，只能按截图取普通 `borderRadius`）。字体同理：`<link>` 请求的是**整个字重范围**（服务能力），实际用到的字重在 body 的 `font-*` 类里，只打包用到的那几档。→ 判据：**token 名对了不等于外观对了**；派生值、枚举值、字体子集三处都要落到"实际渲染值"。**提升层**：工具（token 转换）/ 工作流（移植验收）。
- **★"图成功返回"不等于"版本对了"：截图 API 对无效 override 静默回退到当前版本**：选中版本要按 `versions[i].id` 字符串匹配（`version` 是数字序号，两者不能混用），并把该 id 传进 `componentVersionOverrides`，否则渲染器可能出空帧；请求的版本不存在就**报告不可用并停止该导出，不得替换成别的版本**。→ 判据：**静默回退让"看图验收"失效**——必须同时核对返回的版本标识，而不是只看图有没有出来。**提升层**：工具（版本 handle）/ 工作流（回退检测）。

触发词：设计稿转代码、structure is the spec、content is placeholder、chrome 归导航、flexDirection column、裸字符串消失、Text strings must be rendered、safe-area-context、Android edge-to-edge、--radius 是基数、--shape 测值、只打包用到的字重、componentVersionOverrides、静默回退、按 version id 字符串匹配。

## r1086A · 无障碍验收三条：可访问树是事实源、Lighthouse 报告只取失败项、尺寸靠运行时量（来源：GitHub `ChromeDevTools/chrome-devtools-mcp`·`skills/a11y-debugging/SKILL.md` 6,042B `e6e1620e4c1d`，2026-12-05 r1086A 本轮实拉；逐串命中 `take_snapshot returns the accessibility tree of the page, which represents what assistive technologies see` / `Visually hiding an element (e.g. CSS opacity: 0) behaves differently for screen readers than display: none or aria-hidden` / `Do not read the entire file line-by-line` / `Use list_console_messages` / `types: ["issue"]` / `includePreservedMessages: true` / `tap targets should be at least 48x48 pixels`）
- **★可访问树才是"辅助技术看到的"，不要拿 DOM 结构代替**：`opacity: 0` 的元素仍在可访问树里（屏幕阅读器会读），`display: none` 与 `aria-hidden="true"` 才移出；验证语义结构、标题层级、阅读顺序都以快照为准。→ 判据：**"视觉上看不见"≠"读屏软件听不见"**；用透明度藏内容等于给读屏用户留了一句幽灵文本。
- **★Lighthouse 只当基线，报告不许整篇读**：先跑一次拿到分数与失败计数，再用 `jq`/node 一行过滤出 `score !== null && score < 1` 的 audit 项（取 id/title/items 里的 selector 与 snippet）——整份 `report.json` 塞进上下文既贵又淹没有效信息。→ 判据：**报告是查询对象，不是阅读对象**；先过滤失败项，再按需看单条详情。
- **★浏览器自带的 a11y 审计藏在 console issue 里**：`list_console_messages` 取 `types: ["issue"]` 且 `includePreservedMessages: true`（否则加载期的问题已经滚掉），常能直接看到缺 label、非法 ARIA 等，不必手工逐项猜。→ 判据：**先收割平台已有的检查结果，再写自定义检查**。
- **★快照没有尺寸，触摸目标必须用运行时量**：规范要求点击目标至少 48×48px 且间距足够；从快照拿元素 `uid`，用 `evaluate_script` 量实际盒模型，不要凭 CSS 声明推断。→ 判据：**"设了 min-height 就算达标"会漏掉被 transform/缩放/行内布局压扁的按钮**。
- **提升层**：工具（快照/控制台/报告过滤）/ 工作流（审计顺序：平台检查→Lighthouse→结构→交互）/ 可复用 Skill（无障碍验收清单）。触发词：accessibility tree、screen reader、opacity 0 vs display none、aria-hidden、Lighthouse failures filter、console issue types、preserved messages、tap target 48x48、evaluate_script measure。

## r1086B · LCP 拆四段再优化：延迟段先归零，别在同一张图上打转（来源：GitHub `ChromeDevTools/chrome-devtools-mcp`·`skills/debug-optimize-lcp/SKILL.md` 6,608B `d6486b728d7c`，2026-12-05 r1086B 本轮实拉；逐串命中 `Every page's LCP breaks down into four sequential subparts with no gaps or overlaps` / `The "delay" subparts should be as close to zero as possible` / `If render delay is the real bottleneck, a smaller image won't help — the saved time just shifts to render delay` / `On 73% of mobile pages, the LCP element is an image` / `Never lazy-load the LCP image`）
- **★先把 LCP 拆成四段百分比，再决定改哪**：TTFB 约 40% / 资源加载延迟 **<10%** / 资源下载约 40% / 元素渲染延迟 **<10%**，四段首尾相接无重叠；**两个"延迟"段越接近 0 越好**，哪段占比异常就先攻哪段。→ 判据：**"页面慢"不是结论，"哪一段慢"才是**；没有分段就开始压图片，等于赌瓶颈在最贵的那一段。
- **★优化单段会把时间挪到另一段，必须整链复测**：把图压小只减"下载"，若真正瓶颈是"渲染延迟"，省下的时间原样转移过去，LCP 几乎不动。→ 判据：**每改一处就重跑 trace 看四段新比例**；只盯总分的优化是打地鼠。
- **★LCP 元素默认是图片（移动端 73%），三件事不能做错**：LCP 图**绝不 lazy-load**；HTML 里不可发现的图要 `preload`；给 LCP `<img>` 加 `fetchpriority="high"`。→ 判据：**`loading="lazy"` 出现在首屏主图上就是自伤**——它把最关键资源排到最后。
- **★按诊断名取证据，不靠猜**：trace 后取 insight 集 ID，再按 `LCPBreakdown`（四段耗时）/ `DocumentLatency`（服务端 TTFB）/ `RenderBlocking`（阻塞渲染资源）/ `LCPDiscovery`（资源是否被早发现）逐项分析；LCP 元素用脚本片段取 tag、url 与原始时序（url 为空=文本型 LCP，无可下载资源）。→ 判据：**每个修复动作都要对应一个 insight 名**，否则只是经验主义。
- **★实验室数字要带约束复测**：真实用户环境与本地差异大，用 `emulate`（Fast 3G + 4× CPU 降速）复现弱网弱机才暴露的问题，修完再以同一条件复测。→ 判据：**只在满速本机测出的"已优化"不算数**。
- **提升层**：工具（trace/insight/emulate）/ 工作流（四段归因→定点修复→整链复测）/ 可复用 Skill（性能验收清单）。触发词：LCP、2.5s、four subparts、TTFB 40%、load delay <10%、render delay <10%、LCPBreakdown、DocumentLatency、RenderBlocking、LCPDiscovery、never lazy-load LCP image、fetchpriority high、Fast 3G、4x CPU。

## r1092B · 判缺陷前先定"哪套规范说了算"：证据分档决定裁决权，未发布的值只能去量

> 来源：GitHub `cndoin/loupe`·`README.md` 9,414B / hash `7324fe714c2c`（2026-12-05 r1092B 本轮 raw 一手实拉；逐串命中 `底部标签栏在 iOS 上是对的，在桌面网页上是错的。把 Material 的导航栏搬到 iOS 上是缺陷，不是合规` / `一套代码同时上多平台` / `每个平台各自的规范，逐组件判断` / `两套都读，并说明分歧处` / `community 和 judgment 的结论永远不可能是 Critical` / `Apple 没发布，所以去测量构建产物，而不是引用一个数字` / `半透明颜色会先合成到背景上再计算，假设会被明确写出来`）

- **★规范适用性先于合规判断：同一控件在 A 平台正确、在 B 平台就是缺陷，多平台要逐组件判并写出分歧**：原文按构建目标选规范（Apple HIG / Material 3 / Fluent / WCAG 底线），并明写"把 Material 的导航栏搬到 iOS 上是缺陷，不是合规"；一套代码多平台时"每个平台各自的规范，逐组件判断"、"两套都读，并说明分歧处"。→ 判据：**"符合某规范"必须先回答"这个产物归哪套规范管"**——拿错规范去审，越"合规"越错；多平台产物的评审结论要带平台标签，冲突处并列而不是取平均。**提升层**：可复用 Skill（规范路由）/ 工作流（多平台评审）。
- **★证据要分档且分档决定"能不能判缺陷"：厂商发布与 WCAG 可裁决，社区共识与个人判断只能作提示、永不可给 Critical**：`community` 与 `judgment` 的结论"永远不可能是 Critical"。→ 判据：**结论强度不得超过证据强度**——把"业界一般这么做"升级成"违反规范"，会让评审变成品味之争；分档后，同一现象在不同档位下给出不同措辞（缺陷/建议/提示），且最高严重度只留给可引用的规范条文。**提升层**：工作流（证据分级）/ 可复用 Skill（评审报告）。
- **★上游"故意不发布"的清单是一等事实：缺值时的正确动作是去量产物，不是引一个数字填空**：原文列出 Apple 明确不发布的项（系统颜色 hex、动效时长曲线、间距栅格、圆角、阴影数值、可访问性评分等），并给出唯一正确回答——"Apple 没发布，所以去测量构建产物，而不是引用一个数字"。→ 判据：**"查不到"要写成"上游未发布 + 以实测为准"，而不是让模型凭印象补一个像真的值**；把未发布清单先写进技能，能直接压掉一整类编造。**提升层**：可复用 Skill（反编造清单）/ 工作流（测量替代引用）。
- **★阈值按上下文取、透明色先合成再算，假设必须写在结论旁**：对比度阈值随字号/字重切换（≤17pt 4.5:1，≥18pt 或粗体 3:1，非文字元素 3:1），半透明颜色先合成到背景再计算，"假设会被明确写出来"。→ 判据：**同一个色值在不同语境下结论不同**——不给阈值的"对比度不足"无法复核；不写合成假设的比值无法复现。**提升层**：工具（计算口径）/ 可复用 Skill（判定模板）。
- **提升层**：可复用 Skill / 工作流 / 工具。触发词：规范适用性、HIG/Material/Fluent/WCAG 路由、多平台逐组件、分歧并列、证据分档、community 不可 Critical、未发布清单、去量产物、阈值随字号、半透明先合成、假设写明。

## r1093C · 先跑确定性 slop 扫描，再让模型评审美；动词表 + 窄目标（来源：raw.githubusercontent.com/pbakaus/impeccable/main/README.md 19,638B `0eceaacc4076`，2026-12-05 r1093C 一手实拉；逐串命中 `62 deterministic rules flag the tells above, plus quality problems like cramped padding and skipped headings. No LLM, no API key.` / `A single section reviewed closely beats a whole page at a glance.` / `Narrow targets get better results` / `writes PRODUCT.md. Every later command reads it`）

- **★把"AI 味"里能机械判的部分做成零成本规则扫描，模型只审规则判不了的**：62 条确定性规则专门抓可枚举的指纹（满屏 Inter、紫蓝渐变、卡片套卡、彩底灰字、每个标题上一个圆角图标块）与质量硬伤（内边距过挤、标题层级跳级），不需要模型、不需要 key、结果可复算。→ 判据：**"这算不算 AI 味"不该由模型投票**——能写成 if 的先写成 if，评审预算留给"这屏到底想让人干什么"。→ **提升层**：工具（规则扫描）/ 工作流。触发词：slop 检测、62 条规则、零模型扫描、可复算、圆角图标块、卡片套卡。
- **★"改好看点"要拆成有限动词，一个动词配一份 playbook 并指到一个窄目标**：`bolder`/`quieter`/`distill`/`colorize`/`typeset`/`layout`/`polish`/`harden`/`clarify`/`adapt`/`optimize`/`onboard` 各管一件事；一次只改一个区块，比"整页扫一眼"命中率高。→ 判据：**一个指令只许改一类属性**，否则改坏了无法归因；窄目标是效果前提不是效率妥协。→ **提升层**：工作流（评审粒度）/ 可复用 Skill。触发词：动词表、bolder、quieter、distill、一次一区块、窄目标、整页扫一眼不算审。
- **★上下文分两份文件：产品意图（给谁/要做什么/约束）与现有视觉系统（token/字体/间距）**：初始化只问"从代码里推不出来的"（受众、目标、约束），写成 `PRODUCT.md`；再看现有界面把视觉系统记成 `DESIGN.md`，之后每次改动都读这两份，保证不跑偏品牌。→ 判据：**不问受众就开始调视觉，等于替客户决定他是谁**；不问现有 token 就改，等于每轮重造一套。→ **提升层**：工作流（项目上下文）。触发词：PRODUCT.md、DESIGN.md、只问推断不出的、保持品牌一致。

## r1212B-3 · 改版先锁“内容与接线”：`--before` 记账、`--kept` 缺一即失败（全文与方法细节见 `references/knowledge-base.md`）

来源：GitHub `Nutlope/hallmark`·`README.md`（SHA `2568bb6f51284bc3feeea6a3098d31f6743ec623`），2026-12-10 r1212B 经 GitHub 工具实读。

- **三种改法分权**：`redesign` 可换系统与版式但内容/接线不变；`restyle` 只换皮保布局；`polish` 只修细节；`audit` 只报告不动手。
- **改前记账**：动代码前跑 `sloplint --before`，记下每个链接、字段、handler、标题；交付给前后并排。
- **改后机械对账**：跑 `--kept` 与清单逐项比，少一项即失败；清单是外部状态，不随上下文压缩丢失。
- **边界写进 brief**：换皮写 `keep layout`，polish 不改结构，只有明确 `redesign` 才动版式。
- **提升层**：工作流 / 工具 / 可复用 Skill。触发词：redesign、restyle、polish、keep layout、content and wiring、sloplint --before、--kept、改版丢接线。

## r1244B-3 theme.js 快照 + new/sync/check 三命令：无浏览器也能挡住页面漂移（2026-12-11 实拉）

> 已下沉至 `references/knowledge-base.md`，需要时按节号检索。

## r1253C-2 · 原子交付：候选先在同目录渲染并校验，通过才替换；失败保留上一版并给"可修回执"（来源：GitHub `tt-a1i/archify` README（SHA `2e70f4b742ad`，2026-12-12 r1253C 经 GitHub MCP 实拉；逐串命中 `A same-directory candidate is rendered and checked; only a passing artifact atomically replaces the target` / `keeps the previous verified diagram visible when a save is incomplete or invalid` / `Failures come with a repair receipt` / `stable rule codes, the exact subject, measured evidence, and only supported repair controls` / `within the Skill's two correction rounds`））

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


## r1278A-1 · 设计钩子挂在「完成」判定之前：钩子扫完才算收工，「记得就扫」等于不扫（来源：GitHub `pbakaus/impeccable`·`README.md`，SHA `a7227e8cf1af591264f72b9827f60529bf8a17e2`，2026-12-12 r1278A 经 GitHub contents API 实拉；逐串命中 `The design hook scans every UI file your agent edits and hands the findings back before the agent calls the work done.` / `This is where most slop gets caught: without the hook, the detector only runs when someone remembers to run it.` / `Hooks run outside model approval.` / `In Claude Code, installed command hooks run even when you deny the model's own commands` / `Review installed hooks before unattended runs`）
- **检测器跑得再全，挂在「人工记得」上就形同虚设**：钩子把扫描结果在 agent 宣布完成之前回传；该仓库的原话是多数 slop 由钩子抓到，没有钩子时检测只在有人想起来时才跑。
- **钩子有两笔代价**：①它绕过模型自身的命令审批——装上后即使你拒绝模型的命令，钩子照样执行；②首次编辑可能顺带下载引擎。无人值守前先看钩子清单，必要时整轮关掉。
- **落地**：收工断言前跑一次确定性扫描（不用模型自评替代），结论只允许三态——无发现 / 有发现 / 扫不了；有发现先修，修完再声明完成；扫不了要单独报，不能当干净。
- **提升层**：工作流（完成门）/ 工具（钩子必然执行）。
- **触发词**：design hook、完成前回传、记得就扫等于不扫、钩子绕过审批、无人值守关钩子。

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
## r1299A · 容器单次入场与禁错峰 / 运动四角色 / 参考任务检索 0–3 张 / 改造与重做分界（4 点，正文在 references/knowledge-base.md）
## r1299B · 图当规格三铁律 / 像素修正阶梯 / 只问会改变结果的选择（3 点，正文在 references/knowledge-base.md）
## r1299C · 压测协议增量 / 缺陷签名表 / 动效术语反查 / 素材授权与凭证卫生（4 点，正文在 references/knowledge-base.md）
## r1300A · 可打断性 30/70 压测 / 移动端平台层十一条 / 设计分歧骨架（3 点，正文在 references/knowledge-base.md）

## r1313C-1 · 视觉值只许一个来源：缺值加 token 不内联、现有值原样提取不归一化（来源：GitHub `paperclipai/paperclip`·`DESIGN.md`，SHA `60390144af9f4cd0677bbc1cdaa177c56e7cc24e`，2026-12-14 r1313C 经 GitHub MCP 实拉；逐串命中 `One way to say each thing` / `Tokens are the only source of visual values` / `No hex, no raw px, no ad-hoc Tailwind arbitrary values (p-[13px])` / `If a needed value doesn't exist, add a token — don't inline it` / `Tailwind palette classes ... ARE hardcoded values in spirit: they name a literal color, not a semantic role` / `extract every spacing and radius value verbatim into tokens — do not normalize, round, or invent a scale` / `The final scale is a design decision made by a human after reviewing the token audit` / `one gap value, not per-element margins` / `siblings never carry both margin and gap`；全库 `硬编码 hex` 0 / `原样提取` 0 / `p-[13px]` 0）

- **★一件事只有一种说法**：一个职责一个组件（一个 Button / Card / Badge / Table / EmptyState），变体用 props 不给新组件；**建新组件前必须先证明现有没有能覆盖这个职责的**。→ 判据：两个组件只差一档尺寸，就是变体不是新件。
- **★视觉值只许来自 token 层**：颜色、间距、圆角、字号字重、阴影、动效全部取自 token；组件里**禁 hex、禁裸 px、禁临时 arbitrary 值**（`p-[13px]`）。→ 判据：**缺一个值就去加 token，绝不就地内联**；内联一次，后面就有第二个 13px。
- **★调色板类名在精神上也是硬编码**：`bg-red-500`、`text-zinc-400` 命名的是字面颜色而非语义角色，等同硬编码，只是可以排期成批迁移。
- **★提取阶段只搬运不整理**：间距与圆角**原样**搬进 token，**不许归一化、不许圆整、不许发明一套刻度**；最终刻度是人看完 token 审计后做的设计决定。→ 判据：**边提取边"顺手统一"，等于用一个没评审过的刻度覆盖了全库**。
- **★两条结构性硬规则现在就能用**：同一个容器内的纵向节奏用**一个 gap 值**，不逐元素写 margin；**兄弟元素绝不既有 margin 又有 gap**（否则间距被算两次）。
- **与「单一来源」既有条分工**：既有条在数据/配置层讲单一来源；本条在**视觉值层**给出可 grep 的门槛与提取纪律，重叠 <20%。
- **提升层**：工具（可 grep 的 token 门）／工作流（提取→人工定刻度两段）。触发词：one way to say each thing、tokens only source、no hex no raw px、add a token、palette class is hardcoded、verbatim extraction、one gap、margin+gap 双算。

## r1313C-2 · 层次靠结构不靠装饰、状态走一套语义 token、机器值统一等宽（来源：GitHub `paperclipai/paperclip`·`DESIGN.md`，SHA `60390144af9f4cd0677bbc1cdaa177c56e7cc24e`，2026-12-14 r1313C 经 GitHub MCP 实拉；逐串命中 `Hierarchy through structure, not decoration` / `Prefer position, size, and weight over borders, backgrounds, and dividers` / `Every border, divider, and background fill must justify itself; when in doubt, remove it` / `A screen should survive the removal of one visual layer` / `Status is systematic` / `running / paused / blocked / awaiting-approval / over-budget` / `map to a single semantic status token set used identically everywhere` / `An operator learns the vocabulary once` / `Machine values look machine-made` / `IDs, costs, token counts, timestamps, and log output use the monospace token`；全库 `语义状态` 3（零散）/ `删掉一层视觉` 0 / `机器值` 0）

- **★层次用位置、尺寸、字重做，不用边框、底色、分割线做**：每一处边框/分割线/底色都必须自证它解决了什么，拿不准就删。→ 判据：**「删掉一层视觉后这一屏仍然成立」是验收句**；删了就读不懂，说明层次本来没建立起来。
- **★状态必须系统化，一套语义 token 用遍所有表面**：running / paused / blocked / awaiting-approval / over-budget 等状态映射到同一套 token，徽标、行、图、日志处处一致。→ 判据：**操作者只学一次词汇**；同一状态在列表是黄色、在详情是橙色，就是没系统化。
- **★机器值要长得像机器产的**：ID、成本、token 计数、时间戳、日志输出统一用等宽 token 与同一套格式化函数，不允许每屏各自拼。→ 判据：**同一类数字在两页显示不同精度/单位，属于格式漂移**。
- **★「用链接去目的地，用按钮做动作」**：跳转渲染带真实 `href` 的锚点（即使长得像按钮），保留复制链接/新标签打开等浏览器能力；没有目的地、只执行动作的（保存、复制）才用 `<button>`。→ 判据：**右键没有"在新标签打开"，说明把导航做成了动作**。
- **与 `r1299A`（运动四角色）分工**：那条管动效；本条管**静态层次、状态词汇与数值格式**，重叠 <15%。
- **提升层**：模型（层次判据）／可复用 Skill（状态词表 + 机器值格式约定）。触发词：hierarchy through structure、survive removal of one layer、semantic status token、learn the vocabulary once、machine values monospace、link vs button。

## r1314B-2 · 组件夹具（fixture）做展示层的秒级回路：一个组件一份夹具、截图即证据，只有真状态/IPC 才回到整机验证（来源：GitHub `stablyai/orca`·`docs/agents-md-refs/component-fixtures.md`，SHA `7201f95f1b24ac5453bb95ea155ccee39859b954`，2026-12-14 r1314B 经 GitHub 工具实拉全文；逐串命中 `Render one renderer component in isolation and screenshot it headlessly in about a second, without booting Electron` / `Put a *.fixture.tsx file next to the component` / `Each named export built with defineFixture is one fixture` / `interact(frame)` / `Content portaled to <body> ... is included` / `Fixture ids are the file path ... followed by the export name` / `Fixtures are dev-only` / `any failure makes the command exit non-zero`；全库 `defineFixture` 0）

- （全文已下沉至 references/knowledge-base.md 同名小节，r1482A）


## r1315B-3 · 共享 UI 的硬边界：窄注入、稳定注册、键化选择器、key 即身份（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/defensive-patterns/client-components.md`，SHA `ffc0fe6e8b2f5e8f13ac0c962173777e224f975f`，2026-12-14 r1315B 经 GitHub 工具实拉全文；逐串命中 `State arrives through injection` / `a prop is data or a callback; a React node travels through a declared slot` / `A component function created during render is a new component type on every pass` / `a rightmost compound names the element it styles through a class, an id, an attribute, or a type` / `spent about 3 s of main-thread style recalculation on one such rule` / `an array index is never that identity` / `Effects never push render-derived data to a parent` / `useLayoutEffect is not used by default`；全库 `css-selector` 0 · `useLayoutEffect` 0 · `useResource` 0）
- **★注入面只给"要渲染的东西"**：子状态、动作、hook 座位，一个字段一个读；禁顶层读整店再往下传。判据：作者能说出"这个组件订阅了哪些子状态、哪些 prop 跨渲染保持身份"；每次渲染新建对象/数组/内联回调，会让无关字段变化也重渲整棵子树。
- **★prop 只传数据与回调，不传 ReactNode**：节点走声明的 child slot，宿主传数据、注册方拥有自己的 markup；`ReactNode` / `ReactElement` / `() => JSX.Element` 出现在 props 或注入返回值即违规。
- **★注册进 slot 的必须是模块级稳定函数组件**：渲染里现造组件 = 每次都是新类型 = 卸载重挂，展开状态、输入焦点、滚动位置全丢；`useCallback` 包内联组件同样失败。变化的值走注入，不走闭包。
- **★CSS 选择器最右复合必须有键**：靠 class/id/属性/类型命名该元素；禁裸 `:not`/`:empty`/`:has`（`*`、`body *`、`:hover` 这类无键规则）。→ 证据：Chromium 会把无键规则对每个重算元素全量求值，240 轮历史流式时**一条这样的规则吃掉约 3 秒主线程样式重算**；需要"非空行后的间距"就把状态算成 `data-*`/class 再写键化合则。
- **★key 是身份不是序号**：`key={index}` 在可变列表上让插入/删除后每一行状态错位；两行真共享一个 id，去修 id 来源，不要混 index 进来。
- **★effect 不往父级推"渲染就能算出来"的值**：多一次渲染、父级首帧缺值、依赖数组写漏就过期；能渲染期决定就渲染期决定，写只发生手势里。
- **★`useLayoutEffect` 不是默认**：先答三问——为什么在这里、为什么 CSS 表达不了、为什么必须像素测量；三问都过才进注入的测量 hook。把 `useLayoutEffect` 换成 `useEffect` 不是修法。
- **★资源只有一条读路径**：统一经注入的 `useResource`（领域 hook 可包它并重塑返回结构），禁每个协议自建 subscribe+cache——否则同一地址在一处 live、另一处 stale。
- **分工**：r1314B-2 管组件夹具与截图回路；本条管**共享组件契约与选择器/渲染性能边界**。→ **提升层**：工具（选择器与注入面机检）／工作流（视觉 QA 前的契约自查）／可复用 Skill（UI 契约六问）。触发词：narrow inject、ReactNode prop、stable component、keyed selector、ancestor :has、key identity、effect push-up、useResource、useLayoutEffect 三问。
## r1315C-3 · 设计 token 漂移审计：多数漂移不可同值替换，缺 token 就铸新、chrome 禁裸色值（来源：GitHub `paperclipai/paperclip`·`doc/design/PRIOR-ART.md`，SHA `695f805e4676751ab77cfaff7ce4e0a59bd6ee0a`，2026-12-14 r1315C 经 GitHub 工具实拉全文；逐串命中 `only 6 exact-value swaps possible (text-muted-fg, rounded-md) out of ~220 audited drift sites (~193 color / 23 radius / 7 type)` / `expect to mint many new verbatim tokens; do not force-fit near-misses` / `no raw hex for chrome` / `when a needed value has no token, add a semantic token` / `intentional opt-outs carry a comment saying why` / `Nested elements step down one tier from their container` / `@theme inline bakes literals at build time`；全库 `force-fit` 0 · `verbatim token` 0 · `@theme inline` 0）
- **★先量"可同值映射率"再谈统一**：实测 220 处漂移里只有 6 处（`text-muted-fg`、`rounded-md`）能不改像素地换到既有语义 token，其余约 193 色 / 23 圆角 / 7 字体必须**新铸逐字 token**；硬套近似值 = 改像素，是最常见的"统一即回归"。
- **★缺 token 的处理顺序**：先看它是否属于反复出现的 gap 簇（代码面背景、强调蓝、次级文本色），是就铸语义 token；不是就留字面量并注释原因。
- **★chrome 禁裸色值**：背景/卡片/静音/强调/边框/前景一律走语义 token；有意例外（代码块、终端）必须写明"为什么这里不用 token"，让下一轮重链跳过它。
- **★嵌套降一级**：容器用 lg，内部元素降到 md，避免内外同值看起来钝。
- **★可调 token 不放内联主题块**：`@theme inline` 会在构建期把字面量烘死，改主题不生效。
- **★漂移防线是注释契约**：没有 token 的新值，要么铸 token、要么写"有意例外"的原因；两者都不做，下一轮审计一定把它记为漏网。
- **分工**：r1315B-3 管组件契约与选择器性能；本条管**配色/圆角/字体的 token 化审计顺序**。→ **提升层**：工作流（量率→分簇→铸 token→留注释）／可复用 Skill（例外注释契约）／工具（token 检查）。触发词：same-value-mappable、verbatim token、gap cluster、no raw hex for chrome、intentional opt-out comment、@theme inline。

## r1316A-3 · 渲染成本必须与集合规模成正比：嵌套扫描、永不命中的 memo、按真实规模测（来源：GitHub `paperclipai/paperclip`·`rules/ui-render-cost.mdc`，SHA `dd9d4c95e26e479a40544a5204809391fe4ba46f`，2026-12-14 r1316A 经 GitHub 工具实拉全文；逐串命中 `A loop over one collection calls a helper that scans another collection with some, find, filter or includes` / `Build a Set or Map index once, outside the loop` / `the cost is the product of both sizes, and nesting multiplies again` / `A useMemo depends on an object, array or Map that the component body builds again on every render` / `useQueries returns a new array on every render, so do not use it directly as a dependency` / `Load shipped data with vi.importActual instead of a few hand-written items` / `Bound the work with a deterministic counter, such as calls to a key normalizer, not with wall-clock time` / `Make the counter throw above its limit`；全库 `useQueries` 0 · `importActual` 0 · `墙钟` 0）
- **★病一：隐藏的内层扫描**：外层遍历一个集合时调 `some`/`find`/`filter`/`includes` 去扫另一个集合，**成本是两边规模之积，嵌套再乘一次**；每行看着都便宜，几条 fixture 时看起来免费，真实规模下能冻住标签页。→ 修法：**循环外一次建 `Set`/`Map` 索引**，循环内只查索引。
- **★病二：永不命中的 memo**：`useMemo` 依赖的是组件体每次 render 新建的对象/数组/`Map` → memo 每次 render 都重算，昂贵的活就跑在每个击键和每次轮询上。→ 修法：依赖要跨"数据没变"的渲染保持**引用稳定**；派生对象先记忆化，或从 query 的 `data` 派生（查询层做结构共享）；**`useQueries` 每次返回新数组，不能直接当依赖**。
- **★归一化只做一次**：slug、小写名、身份键按项归一化一次，**不许放在比较回调里**重复算。
- **★大集合路径按真实规模测**：用 `vi.importActual` 装载随应用发布的数据，不用手写几条；把 gate 这条路径的 flag / mode 全部打开——**旗标背后只用手写 fixture 测过，等于没测**。
- **★用确定计数器设上限，不用墙钟**：计"键归一化被调了几次"这类确定量，超限直接抛错——**失控渲染立刻失败，而不是把测试 worker 拖死**；墙钟阈值在不同机器上只会更不稳。
- **★例外写在边界上**：小固定列表（状态选项、标签页、几个 provider）、两边都小且有限的嵌套（一条任务的评论 × 它的附件）不在约束内；判的是"两边是否都可能大"。
- **★review 三判据**：两边都可能大的嵌套迭代（含内层把扫描藏进 helper 调用）／每次 render 重建的 memo 与 callback 依赖／大集合路径只有少量手写 fixture 的测试。
- **分工**：r1315B-3 管组件契约与选择器成本（最右复合键、key 即身份）；本条管**集合规模 × 渲染次数的工作量边界**，重叠约 25%。→ **提升层**：工具（索引建法 + 确定计数器）／工作流（真实规模测试与 review 判据）／可复用 Skill（"两边都可能大吗"一问）。触发词：nested scan、Set/Map index、never-hitting memo、referential stability、useQueries、vi.importActual、deterministic counter、realistic size。

## r1339C-1 · 资源地址就是身份：按字符串精确比、只认规范小写拼写，其他 scheme 静默读成 none（来源：deepseek-harness docs/subsystems/client-resources.md，SHA 0e6d1bfc1524）

- （全文已下沉至 references/knowledge-base.md 同名小节，r1482A）


## r1339C-2 · 资源四态里只有 failed 带「上一份成功值」：显示旧内容 + 失败码，下一帧 ok 才清（来源：同上，SHA 0e6d1bfc1524）

- （全文已下沉至 references/knowledge-base.md 同名小节，r1482A）


## r1339C-3 · 资源存活按 holder 计：首开末关、pin 可无订阅保活、释放后迟到帧直接丢（来源：同上，SHA 0e6d1bfc1524）

- （全文已下沉至 references/knowledge-base.md 同名小节，r1482A）


## r1339C-4 · 记录驻留页面生命周期，内存随「读过的不同地址数」增长；静默 none 要自己补诊断（来源：同上，SHA 0e6d1bfc1524）

- （全文已下沉至 references/knowledge-base.md 同名小节，r1482A）


## r1345A-5 · WAAPI 只能驱动位移、不能编排时序：时间线交给 CSS，`getAnimations()` 读状态会强制同步重算（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/core-guidelines/frontend.md` F.1，SHA `08591ca1f67bab3e8e96018892d360a268bf90ca`，2026-12-15 r1345A 经 GitHub MCP 实拉全文；逐串命中 `Do not use the Web Animations API to control this timing. For example, reading animation state with getAnimations() before setting startTime can force synchronous style recalculation` / `Reject proposals to control visual timing through the Web Animations API, even if it is the only implementation that meets the requested timing` / `animation that writes styles frame by frame to reproduce what a CSS animation, scroll timeline or view timeline can express, such as a marquee, should also use CSS` / `use transition, @keyframes and scroll or view timelines instead of rAF` / `if CSS or a browser mechanism can do it, do not use JS`）

- **★修法和边界是两件事**：主线程掉帧确实可以换 WAAPI/CSS 解（那是"驱动"），但**延迟、相位对齐、循环、呼吸感**这些"时序"必须交给 CSS 动画设置与可合成关键帧；用 WAAPI 设 `startTime`、或先 `getAnimations()` 读状态再改，会触发同步样式重算——省下的主线程又还回去，仍应拒绝；验收看 trace：合成器在推进、主线程每帧无活；"我这台看着顺"不算结论。
- **★rAF 逐帧写样式的动画先找 CSS 等价物**：跑马灯、滚动淡入、视口进入这类效果换 `@keyframes` + `animation-timeline: view()` / 滚动时间线，只动 `transform`/`opacity`；只有 canvas 计算、指针跟随拖拽、输入驱动的弹簧才保留逐帧。
- **★尺寸不订阅、布局不测量**：宽度区间用 `clamp()`；父容器给高就用 `container-type: size` + `100cqh`；要"看着变大"用 `scale()`。出现 ResizeObserver / MutationObserver 管尺寸或可见性时，先回答"CSS 为什么不行"（仅外部变更源例外）。
- **★与 r1082B 分工**：那条讲"动的是哪级属性、跑在哪个线程"（属性成本 + 线程归属）；本条讲**时序控制该给谁、哪些逐帧动画有 CSS 等价物、尺寸为何不该订阅**，重叠约 45%。**提升层**：工具（时序与尺寸选型）/ 工作流（性能验收口径）。触发词：animation-timeline、view()、container-type、getAnimations、Web Animations 时序。

## r1482A-1 · 视觉复核按三段递进：整页区段账 → 过渡帧序列 → 单点交互；区段数可数、散布小字可测（来源：GitHub `Leonxlnx/taste-skill`·`README.md` v2.6「How 2.6 works」，2026-12-20 r1482A 经 GitHub MCP 检出 + raw 实拉全文 73,775B；逐串命中 `Develop at least eight distinct sections including the opening unless the brief sets a smaller scope` / `A gallery, purchase form or plan comparison counts once` / `Keep navigation, footer and dialogs out of the count` / `Dashboard tasks have no length target` / `scattered-copy` / `The estimate uses rendered geometry. Hidden or clipped text can still affect it` / `A dark gap separates areas with missing coverage` / `An intentional pause can be fine` / `Exit 1 identifies observed breakage and exit 2 an incomplete run`；全库 `区段` 5 处均异义（不可信区段/取消窗口/替换范围）、`scattered-copy` 0、`至少八个区段` 0）
- **★整页：先数区段，再看排布**。一个公开页至少 **8 个互不相同的区段**（含首屏），brief 缩小范围才可降；**画廊、购买表单、套餐对比各只算一节**，导航/页脚/弹窗不计入；看板类没有长度目标。滚动采样图上出现"同一段版式反复重复"或"访客每屏都要重做同一次选择"就是失败信号；区段间深色空隙=覆盖率缺口。
- **★过渡：动画要按帧序列看，不按静态图判**。静帧正常的东西在运动里可能坏——压在图片上的字在滚动中消失、大面积钉住的视觉几乎不变。故意留的停顿可以接受，但要到指示的那段里看运动本身；判定用的是"观察到的破损"与"跑不完整的运行"两种不同退出码，别把"没跑完"当"没问题"。
- **★交互：单点真操作一次**。表单提交/切换/展开各点一次，看结果是否落到它该落的位置；这一步替代不了前两步，前两步也替代不了它。
- **提升层**：工作流（视觉验收三段）／可复用 Skill（区段账页）。触发词：整页复核、区段计数、八段、scattered-copy、过渡帧、motion strip、exit 1/2。

## r1482A-2 · 排版前先看清素材：图片接触表、字体三轴三档、视频四帧条带；裁切框用百分比标"必须存活区"（来源：同上 `README.md`「Inspect supplied images, fonts and clips」/「Keep the subject in frame」，2026-12-20 r1482A raw 实拉；逐串命中 `--assets images` / `--assets fonts --name type` / `--assets footage --name film` / `up to 24 files directly in that folder, 12 MiB each and 48 MiB in total` / `compare the first three axes individually at the minimum, default and maximum` / `The preview flags font fallback in its Latin sample` / `Each strip includes the start, the end and three samples picked for changes in the picture and distance in time` / `Check the first frame before choosing a poster` / `A browser can miss a cut or lack a decoder` / `--cover 1:15,10,75,90` / `Read its left, top, right, and bottom edges as percentages`；全库 `字体回退` 3 处均为 CSS 度量修复语境、`font fallback` 0、`12 MiB` 0、`四帧` 0）
- **★图片先拼接触表**：把目录里最多 24 张（单张 ≤12 MiB、合计 ≤48 MiB）缩略拼成一张带**文件名与尺寸**的总览，先选顺序、再挑细节；不先看总览直接排版，等于凭文件名猜主体形状与尺度。
- **★字体看的是轴与回退，不是字样**：可变字体至少把**前三轴**分别在 min/默认/max 三档看一遍（旁边导出的轴范围表是浏览器报告值，不是设计稿声称值）；拉丁样本里**回退字体**会显形——正文字形与标点走样多半是回退，不是字体本身。
- **★视频用四帧条带定 poster**：每段取**首帧、尾帧 + 按画面变化量挑的 3 帧**（共 5 点，含时间码），**先看首帧再定封面**；条带只是采样，浏览器可能漏掉剪辑点或缺解码器，要用的那一秒必须播放确认。
- **★"必须存活区"用百分比框，验收在五档宽度上**：把不能裁掉的主体区域按左上右下写成百分比矩形（如 `1:15,10,75,90`），在五种屏宽下看 `cover` 效果；**露底=框该更窄或更矮**，输出建议框尺寸与 `objectPosition` 一起用，再逐档复查。
- **提升层**：工具（素材总览与裁切验证）／工作流（排版前置检查）。触发词：接触表、look.mjs、可变字体三轴、回退字体、poster 首帧、cover 百分比。

## r1484A-2 · 图转可编辑稿：让评审模型"看叠加在裁片上的几何"再改，验收分文本/形状/连线条三关（来源：arXiv 2612.05044 Pixel2Primitives）

- **来源**：arXiv 2612.05044，2026-12 提交，2026-12-20 r1484A 实拉 abs；逐串判重 `2612.05044` 0 · `Pixel2Primitives` 0 · `P2PBench` 0。
- **★感知与几何要分开**：区域提议（分割）→ VLM 把区域组织成重建任务 → 形状与连线条表达成「部件/路径/采样点」层级 → **VLM 评审把预测几何叠回原图裁片上**看偏差再改 → 数值拟合把修正后的观察转成参数化基本体与曲线。判据：**"看起来像"靠叠图比对，"改得动"靠参数化基本体**，两件事不能合成一个"像不像"的分数。
- **★验收三关**：文本、形状、连接（连线关系）分别判——连线错位时整图语义就变了，但它常常在文本与形状都对的图上被漏掉。
- **★数据侧的可用做法**：矢量 PDF 里被切碎的绘制路径要**先聚成完整元素**再当标注（本篇据此得到 98,861 张元素级标注图）；拿现成矢量稿当样本时，先做这一步聚合，否则标注的是碎片不是元素。

## r1490C-3 · 内联可视化要按连接协商、只在该轮生效，渲染内容一律当不可信（来源：`1jehuang/jcode` `docs/HARNESS.md`，SHA `2933e0a5e464`，2026-12-20 r1490C 经 GitHub MCP 实拉；全库 `不是安全沙箱` 0、`cache_write_ttls` 0、`inline_html` 0）
- **★能力必须每次连接重发**：客户端在 `hello` 里带 `"supports_inline_html": true`，重连要重发；`Omitted means off, even if the client name contains inline_html_v1`——名字里含关键字不算协商。
- **★作用域是"发起连接的那一轮"**：该工具只对该连接当轮可用，会话里其他客户端看不到；没有独立的能力帧或回调。
- **★只渲染匹配成功的调用**：按 call id 匹配，渲染持久化的 input（`title` + `html`，两者非空，html ≤ 262144 UTF-8 字节）；`Never render partial, failed or unmatched calls`，历史回放同规则。
- **★HTML 一律不可信**：即使回放也要放进无网络、无文件、无外部导航的沙箱，与应用数据和原生桥隔离；标题按纯文本显示。
- **判据**：给用户看"可交互预览"时先确认对端是否真协商过、当轮是否有效，再把 HTML 关进沙箱；渲染失败就退回普通文本行，不要半渲染。**提升层**：工具（能力协商）/ 工作流（渲染安全）。
## r1512B-2 · 视觉验收的判据是退出码与"多宽度采样"，不是一张截图（来源：raw.githubusercontent.com/Leonxlnx/taste-skill/README.md，73,775 字符，2026-12-21 r1512B 实拉；逐串命中 `Exit 1 identifies observed breakage` / `up to 36 widths` / `A price may split between digits` / `cannot prove a workflow`）
- **★退出码分两义，别把"没跑完"当"通过"**：**exit 1 = 观察到了破损**，**exit 2 = 这次检查本身没跑完整**（缺依赖/超时/抓取失败）。自动化里 exit 2 必须重跑或人工看，绝不能并入绿灯。
- **★宽度要贴着断点采，不是只截 375/1440**：一次跑**最多 36 个宽度，从 320 到 1920**，并且要取"每个 px/em/rem 媒体查询断点的两侧"；返回的 edges 是"宽度 + 额外横向像素"的配对，横向溢出的元凶通常就在断点另一侧。
- **★"没溢出"不等于"没坏"**：320px 下价格可能**在数字中间断行**（`¥` 和数字分家、千分位被拆），页面高度正常但读起来是错的——判据是"这个值还能不能作为一个整体被读"，修法是**先把整行包起来或挪控件，再考虑缩字号**；长表格给它自己的滚动区。
- **★截图证明不了流程，对比度样本证明不了可访问性，几何不同也保证不了原创**：要验交互就写可复现的动作序列（tap → see 选择器与文案 → key），在鼠标与触屏两套环境各跑一次，且各自独立存储。
- **★整页评审先看拼版再下结论**：把桌面与手机的滚动帧拼成一张看"有没有同一段结构重复出现""每次回到主体有没有带来新信息"；`--full` 的分段估算会漏掉"共享一个视口"或"滚动才出现"的场景，最终要靠人眼判顺序。
- **提升层**：工具（多宽度采样与退出码语义）／工作流（截图→交互→人工序列判定）。触发词：视觉验收、截图检查、横向溢出、断点两侧、320 宽度、exit 2、对比稿。
## §r1574C-1 · 编辑态保护：异步刷新、失焦、自动保存都不许吃掉没提交的输入（来源：docs.openclaw.ai `releases/2026.11.8`，7,687 词，2026-12-24 r1574C 一手实拉；逐串命中 `Fixes background settings refreshes erasing a custom model name while you are still typing it` / `silently submitting the previous valid value when a visible field contains invalid text, instead of focusing the invalid field and keeping your draft` / `discarding already-spoken text when the browser window loses focus or switches tabs, committing it to the draft instead`；全文见 `references/knowledge-base.md` §r1574C-1，本行仅留路由）
- 要点：① **后台刷新只许改没人在编辑的字段**，正在输入的字段要挂起或合并，不能整块覆盖；② 保存遇到可见字段非法时**不许把上一个合法值静默顶上**（用户会以为改成了），要聚焦非法字段并保住草稿；③ 失焦/切标签页这类"打断"要把已产出的内容**提交进草稿**而不是丢弃；④ 同名病因还有"编辑无关设置触发自动保存，把未完成的键值对整条弄丢"——**自动保存的作用域只能是脏字段**。判据：问"这次刷新/保存会动到谁正在写的东西"。**提升层**：工作流（刷新与草稿边界）／可复用 Skill（表单状态清单）。触发词：编辑态保护、静默提交旧值、失焦丢字、自动保存作用域。
## §r1575A-2 · 展示层不许改源：排版留原始标记、流式预览是惰性的、暂态行不进缓存（来源：docs.openclaw.ai `releases/2026.12.9`，14,194 词，2026-12-24 r1575A 一手实拉；逐串命中 `Typesets explicitly delimited inline and display LaTeX equations` / `while preserving the original TeX notation for search, quotes, and copying` / `Displays inert widget previews while tool arguments stream` / `Prevents transient disclosure rows from appearing in cached chat transcripts`；全文见 `references/knowledge-base.md` §r1575A-2，本行仅留路由）
- 要点：① 渲染只改显示，**源标记必须原样保留**，否则搜索、引用、复制拿到的都是渲染产物；② 流式期间的预览是**惰性**的，不能当成真实状态写回；③ 暂态披露行（提示、临时卡片）**不进缓存 transcript**，否则回看时凭空多出几行。判据：问"这条内容被谁改写、缓存里存的是哪一版"。**提升层**：工具（渲染与缓存分层）／工作流（预览生命周期）。触发词：保留源 TeX、惰性预览、暂态行不入缓存。
## r1585A-4 · 混合输入模态只认“最后一次显式输入”为选择权威（来源：docs.openclaw.ai/releases/2026.12.11（56,392 B / 4,700 词，2026-12-24 r1585A 实拉），Web UI 段；逐串命中 `command palette opening the wrong result when you use the arrow keys to scroll past a stationary mouse pointer and press Enter`；全文见 references/knowledge-base.md §r1585A-4，本行仅留路由）
- **r1586A-3** 约束集与可选集交集为空时，展示必须显示真实生效值或"不可用"（来源：openclaw releases 2026.12.14 §Models and Providers（PR #223892）；逐串命中 `Fixes status showing a thinking level you never requested when your settings exclude every level the provider offers` / `every level the provider offers`）→ 全文见 references/knowledge-base.md §r1586A-3；本行仅留路由。
- **r1587A-1** 审批卡里的命令文本必须与将要执行的同形：剥控制序列、保换行、截断要显式（来源：openclaw releases 2026.12.14 §Security and Privacy（PR #224109）；逐串命中 `Fixes native permission cards hiding command text inside terminal control sequences or merging separate lines in the preview` / `Long commands can still be cut short`）→ 全文见 references/knowledge-base.md §r1587A-1；本行仅留路由。
- **r1588B-2** 慢保存回写不得盖掉用户后来改回的值：赢的是最后一次选择，不是最后一次写入（来源：openclaw releases 2026.12.20 §Web UI；逐串命中 `Keeps the value you choose in Settings if you change it back while an earlier save is still in progress.`）→ 全文见 references/knowledge-base.md §r1588B-2；本行仅留路由。
- **r1612A-1** 交互参考落地六栏与提交值分离：先定状态/布局/动效/视觉/可访问/韧性，手势进度不改提交值，只在提交时播报（来源：GitHub 21ar/open-ui `AI.md`，4,444 B `e2063a279803`，2026-12-25 r1612-A 实拉；逐串命中 `store the committed selection separately from drag progress` / `Announce only the committed value` / `Separate gesture tracking from release animation`）→ 全文见 `references/knowledge-base.md` §r1612A-1；本行仅留路由。
