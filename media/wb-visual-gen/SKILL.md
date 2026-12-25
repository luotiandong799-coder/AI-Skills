---
name: wb-visual-gen
description: 端到端执行生成类视觉任务（AI 生图/改图/视频/3D/网页前端）：先定验收标准、写 prompt、定向迭代，含反 AI 味 UI 设计基线。适用：做海报/概念图/生图/生视频/网页审美纠偏。不适用：确定性本地裁剪压缩（转 image-processor）或科研数据图（转 scientific-figure-plotting）。
version: 1.50.1
agent_created: true
sources:
- WaytoAGI 精选 2026-09-10《GPT Image 2.5 提示词与图像编辑完全指南》（摘要级，飞书正文需登录未取全文）
- WaytoAGI 精选 2026-09-07《GPT-6 Astra 入门》：交代要求 / 给材料 / 看截图 / 答案不对怎么改 / 什么算做完
- WaytoAGI 精选 2026-09-05《AI网站前端设计工作流》：需求→参考稿→生成→对照截图迭代→验收标准
- deeplearning.ai short courses《AI Agents for Image and Video Generation》：生成→自动评分→未达标迭代闭环
- 合并自旧 skill `image2-prompts`（B站「星火目」GPT-Image-2 案例库，2026-04-23）
- GitHub `heygen-com/hyperframes` 的 media-use / hyperframes-registry / hyperframes-cli 三份 SKILL.md（2026-12-10 r1208A 取素材台账、组合件挂载、时间线回执三契约）
- GitHub `Leonxlnx/taste-skill`（Anti-Slop Frontend Skill）AI TELLS 禁令 + Pre-Flight 检查表（2026-09-12 取独有点并入，整包不装：其余为框架专用实现细节）
module: PI
modules: PI
---

# 生成类视觉任务工作流

核心原则：**先定验收标准，再生成**；出错时**定向改**，不重抽卡碰运气。

## 一、五步流水线

| 步 | 动作 | 产出 |
|---|---|---|
| 1 定标 | 把模糊需求拆成可检查项（主体/场景/光线/构图/文字/用途/尺寸），与用户对齐 | 验收清单（见第三节） |
| 2 备料 | 收集参考图、品牌色、文案原文、真实地名/人名；**没有参考就先问或先找，不脑补** | 素材清单 |
| 3 写 prompt | 按通用公式 + 取案例库骨架；默认英文，中文场景保留中文原词 | prompt + 负向约束 |
| 4 生成 | 一次出 1–4 张候选，参数与 prompt 一并记录 | 候选 + 生成记录 |
| 5 验收迭代 | 逐条对照清单自评 → 定位到具体哪一项不达标 → 只改对应变量/参数 → 重生成 | 通过 / 明确卡点 |

**改图（图生图 / 局部编辑）比重新生成高效**：整体构图对、局部不对 → 走局部编辑；整体跑偏 → 才重生成并改 prompt。

## 一·五、输出形态：可控性与灵活性成反比
来源：deeplearning.ai short-course《Build Interactive Agents with Generative UI》（CopilotKit, Atai Barkai）。
**先选产物形态，再选生成方式。** 三档，越往右越灵活、越不可控：
| 档 | 做法 | 可控性 | 什么时候用 |
|---|---|---|---|
| **受控** | 自己造固定组件（图表 / 卡片 / 表单模板） | 最高，样式与字段完全掌握 | 结构固定、要品牌一致、要能长期复用 |
| **声明式** | agent 从一套可复用积木里组合布局 | 中，组合自由但积木受控 | 内容结构多变但要素有限（如报告页、看板） |
| **开放式** | 从零生成界面 / 图形 | 最低，最容易跑偏 | 探索性、一次性、无既有模板可用 |

判断口径：
- **能用受控/声明式解决的，不要上开放式**——开放式看似方便，返工与验收成本最高
- **用户要"能看见、能操作"的产物时，别只给纯文字长段**：该出表格出表格、该给图给图、该做可交互页面就做（这也是 `show_widget` 存在的原因）
- 用开放式生成时，必须先有验收清单（本 skill 第三节），否则无法判断"生成得好不好"

## 二、通用 prompt 公式（生图）

```
主体（人/物 + 具体特征：脸型、发型、肤质、服装）
+ 场景（地点 + 时间 + 环境细节）
+ 光线（光源类型 + 方向 + 色温/色偏）
+ 镜头（焦段/画幅/景别/构图比例 9:16 或 16:9）
+ 材质与质感（胶片颗粒、皮肤毛孔、布料褶皱）
+ 风格参考（35mm film / watercolor / studio photobook）
+ 负向约束（no plastic skin, no airbrushing, no watermark, no text）
```

硬性写法：
- **只替换变量，保留句式结构**——句式是可迁移骨架，改句式 = 丢效果
- 画面有文字：写明「字迹清晰完整 / no watermark」**并重复强调**（最易出乱码字）
- 多图一致：必须带 `100% consistency in ..., identity across all frames`

## 三、验收清单（生成后逐条过，不过就改）

| 检查项 | 不通过的表现 | 定向改法 |
|---|---|---|
| 主体对不对 | 人物/产品特征错、数量错 | 改主体描述，细化到脸型/服装/数量词 |
| 文字对不对 | 乱码、缺字、多字、错字 | 减少画面文字量 + 重复强调清晰；长文改后期排版叠加 |
| 构图/尺寸 | 主体被裁、比例不符 | 显式写画幅比例 + 景别（wide/close-up） |
| 风格一致性 | 多张风格漂移 | 固定风格参考词 + 一致性约束句 |
| 光影质感 | 塑料感、过曝、脏 | 加负向 `no plastic skin / no airbrushing` + 光源描述 |
| 用途适配 | 好看但不能用（无留白、无安全区） | 补用途约束（留白/横竖版/印刷尺寸） |
| 合规 | 伪造截图、真实人物代言、无 AI 标识 | 见第五节红线 |

**"什么算做完"**：清单全过 + 用途可交付（尺寸/格式/标识齐全）。用户没说用途 = 未定标，先问。

## 三·五、网页 / UI 生成：反 AI 味设计基线

来源：GitHub `Leonxlnx/taste-skill`（Anti-Slop Frontend Skill，AI TELLS 禁令 + 62 项 Pre-Flight）。
**适用：交付的网页/前端页面，以及 `show_widget` 输出的内联 HTML/SVG 视觉**——同样的"AI 默认审美"在这里一样会犯。
判据：**模型默认的不是设计选择，是没做选择。** AI 味的本质是把"生成器最常输出的样子"当成了方案。

### 硬禁（见到即改，不要等用户提）
| 类别 | 禁 |
|---|---|
| 配色 | AI 紫渐变、霓虹外发光、纯 `#000000`/纯 `#ffffff`、过饱和强调色；**全页最多 1 个强调色，饱和度 <80%** |
| 布局 | **三等分 feature 卡片横排**（最高频 tell）→ 改 2 列 zig-zag / 非对称网格 / bento；同一布局家族全页最多用一次；zigzag 不得连续 3 个 section |
| 字体 | 默认 Inter（+ slate-900 中性色）；`Fraunces`/`Instrument_Serif` 作 display serif；sans 标题里插随机 serif 单词（强调用同族的 bold/italic） |
| 假内容 | `John Doe`/`Acme`/`Nexus`、SVG 蛋形头像、`99.99%`/`50%` 完美数字 → 用有语境的真名与"有机"数字（如 `47.2%`） |
| 假截图 | **用 div 矩形拼的假终端 / 假 dashboard / 假任务列表 = 头号 tell**，宁可不做预览 |
| 装饰垃圾 | section 编号 eyebrow（`001 · Capabilities`）、hero 版本标签（`V0.6`/`BETA`）、滚动提示（`Scroll ↓`）、装饰彩点、图片上叠 pill、照片版权 caption、hero 底部装饰文字条、每行都 `border-t`+`border-b` 的长表 |
| 文案 | 营销填充动词（Elevate / Seamless / Unleash / Next-Gen）；英文文案里 **禁用 em-dash `—` 作分隔符**（改用句号/逗号/换行） |

### 硬做（默认就该对）
- **Hero 装得下首屏**：标题桌面 ≤2 行，副文本 ≤20 词，CTA 不滚动可见；`min-h-[100dvh]`，**不用 `h-screen`**
- **bento 格子数 = 内容条目数**（3 项→3 格），不留空格；至少 2–3 格有真实视觉变化（图/渐变/纹理），不要全是白底白字卡
- **eyebrow 节制**：每 3 个 section 最多 1 个（hero 算 1 个）；能删就删
- **动效只动 `transform` / `opacity`**，禁 `window.addEventListener('scroll')`；`MOTION>3` 必须 honor `prefers-reduced-motion`；**说要做动效就得真做出来**，做不了就把档位降下来发干净的静态页
- **深色/浅色同时定**，同页只锁一个主题，不在中段反色；两种模式都实际打开看过
- 图标只用现成图标库，**不手写装饰 SVG**；图片用真实资源或 `picsum.photos/seed/{描述}/{w}/{h}`，不用坏掉的 Unsplash 链接
- 多列布局显式写 `<768px` 折叠（`w-full` / `px-4`），不假设框架自动处理

### 交付前自查（任一不过 = 没做完，先修）
1. 上面"硬禁"表里有没有残留？
2. 全页强调色是否唯一？按钮文字是否过 WCAG AA？CTA 标签桌面端是否单行？
3. 布局家族是否 ≥4 种（8 个 section 的页面）？
4. 有没有 div 假截图 / 手写装饰 SVG / 纯文字极简凑版面？
5. 每个动效能否一句话说清它在传达什么（层级/叙事/反馈/状态）？说不清就删
6. 移动端与深色模式实际看过？

## 四、六类爆款案例索引

| # | 类型 | 关键控制词 | 改造点 |
|---|---|---|---|
| 1 | 便利店霓虹胶片人像 | `35mm film`, `harsh fluorescent + neon`, `film grain`, `visible pores` | 换国籍 + 场景（izakaya / 7-Eleven / bus stop） |
| 2 | 城市宣传海报 | 双重曝光 + `S 型红绸 → 山海长卷` + 地标列表 + 9:16 | 换城市名 + 地标 + 宣传语，句式全保留 |
| 3 | 3×3 写真集 | `3x3 grid`, `100% consistency`, `soft window light` | 换人种/发型/服装 + 9 个姿势 |
| 4 | 手绘水彩美食地图 | 鸟瞰手绘 + 12 个美食插画 + 推荐语 + 边框 | 换城市 + 12 道菜 + 标语 |
| 5 | 游戏/电影假截图 | `a screenshot from gta 6 with Jason walking in leonida keys` | 换地点 + 动作 |
| 6 | 社交媒体截图还原 | 一行 + 平台名（微博/朋友圈/直播） | 换人物 + 内容 |

完整 prompt 原文见 `references/image2-prompts-cases.md`。

## 五、合规红线

第 5、6 类本质是伪造截图/伪造内容：
- **不得**用于造谣、诽谤、诈骗、伪造证件/票据/官方公告、捏造真实人物言论
- 仅限虚构/娱乐/创意演示，**必须主动加可见标识**（水印 "AI 生成" / 图注）
- 用户要求生成可能被误认为真实的截图 → 先提示风险并加标识，不默默生成
- 真实在世人物形象：避免虚假言论/代言场景

## 六、反模式

- 没定验收标准就连抽 10 张，靠"看起来还行"挑 → 返工率最高
- 结果不对就整段重写 prompt → 荡掉原本对的部分；应逐项定位后改对应变量
- 只给一句"帮我画个好看的图"就开工 → 缺素材必返工
- 视频/网页：跳过"对照原稿逐帧/逐区块检查"，直接交付
- 开工前就推销视觉方案 → 来源：obra/superpowers·brainstorming「Visual Companion 即时提议」（2026-09-15 实拉）——**视觉辅助按需提议，不预先打包**：① 等到真遇到"画出来比说清楚更快"的具体问题（布局对比/示意图/mockup）才提议，且提议独立成一条消息、等答复；② 用户接受了也**逐题再判**：视觉内容用图，概念/取舍/清单类问题留在文字——**"话题涉及 UI"≠"这题适合画图"**；③ 从没出现视觉问题就全程不提议。

## 七、与相邻技能的分工

| 场景 | 走谁 |
|---|---|
| 生成图片 / 视频 / 3D / 网页 | **本技能**（生成方向） |
| **读取 / 取证**已有视频画面（抖音链接、逐帧分析、无字幕视频里有什么） | `wb-media-forensics`（反向链路，别混） |
| 确定性图像编辑（裁剪 / 压缩 / 水印 / 格式转换） | `image-processor` |

## 结构图交付走"可编辑源文件"，不走位图：让模型驱动绘图工具出 .drawio/.mermaid，改图=改文件再生成（来源：WaytoAGI 知识库《Codex 实战系列｜零代码画出复杂架构图》2026-09-11 实拉，豆包 r183-B 报送并核验）
- **画复杂架构图/PPT 图的最高效路径不是手绘，也不是让模型直接吐图片**：把结构描述交给绘图工具（Draw.io MCP 一类），产出**可编辑的源文件**（.drawio / .mermaid / 可编辑矢量），之后要改结构只改文件再生成，不用整张重画。
- **判据：这张图以后会不会改？** 会改（方案评审迭代、迁移图、PPT 复用）→ 必须产出可编辑源文件；一次性且不求改（氛围插图）→ 才直接出位图。
- **模块数越多越应该走这条路**：几十个模块的多层大图，位图每改一次就要重生成一次，可编辑文件只改对应节点。
- **与"生图"能力的分工**：生图/改图管**画面本身**（风格、质感、构图）；本条管**结构关系**（谁连谁、分层、依赖），结构关系用可编辑源文件承载，不要用像素承载。
- 提升层：工作流。

## 图表契约先行：结论→证据逻辑→导出需求→评审风险，图是论证载体不是装饰（来源：GitHub `jing1312/nature-figure-skill` ★151 官方 README，2026-09-26 r189-C 独立实拉首读，清单外新发现信源）

原文工作流：`图表契约 → 后端门禁 → 单后端绘制 → 布局与 QA → 独立导出 → 交付清单`；三条工作流规则：独立图集导出、标注不遮挡数据、语义角色配色。

- **先签图表契约再动笔**：动手前定义这张图要支撑的结论、证据逻辑、导出需求与评审风险。判据：**图是论证的载体不是装饰，先有结论再有图**——先画出来再想它证明什么，改的到底是图还是结论永远说不清。
- **独立图集导出：N 张图就是 N 张图，禁止静默拼成一张**。判据：**合并是作者的决定，不是渲染器的决定**——静默合并会让读者以为自己看到的是一个证据而不是 N 个。
- **整套图共享字体、轴措辞、颜色语义与统计精度**。判据：**跨图一致性是"同一篇论证"的证据**——各图各画一套，等于在暗示数据来自不同来源。
- **标注不得遮挡数据点；配色按语义角色分配而不是按好看**。判据：**遮挡与装饰性配色都在降低信息密度**；标注的位置和颜色都是论证的一部分，不是排版细节。
- **导出是独立环节且带投递格式约束**（矢量 PDF 文字可选中、TIFF 含 dpi 元数据、分辨率 1×–4× / 300·600 dpi）。判据：**交付格式是需求不是后处理**——投稿/印刷场景不接受"导出时再看看"。
- 反模式：先出图再补结论；把多张图合成一张凑版面；同一篇里字号/轴名/色义各图不一；标注压在数据点上；最后一步才想导出格式。
- 提升层：工作流 / 可复用 Skill。
## r695C 下沉：先写"视觉哲学"再动画布——命名流派 + 五维 4–6 段，主题当隐性线索埋进去

来源：Anthropic 官方 `anthropics/skills`·`skills/canvas-design/SKILL.md`（11,939B，2026-11-08 实拉原文）。提升层：工作流（视觉生成的前置设计）。

- **两段式，不许合并**：① 先产出一份 `.md` **视觉哲学**；② 再把这份哲学"表达"到画布上（`.png`/`.pdf`）。判据：**没有哲学就直接出图 = 让模型即兴选风格**，出来必然是默认审美（与 §三·五 反 AI 味同源）。
- **哲学怎么写**：给流派起 1–2 个词的名（Brutalist Joy / Chromatic Silence），然后 4–6 段，每段只谈一个维度：**空间与形 / 色与材质 / 尺度与节奏 / 构图与平衡 / 视觉层级**。判据：**每个维度只出现一次**，重复同一观点不算加深；篇幅是给"方向"的，不是给"说明"的。
- **比例硬口径**：成品是 **90% 视觉 + 10% 必要文字**——文字是构图元素，不是说明书；信息住在设计里（空间、重量、色块），不住在段落里。
- **主题要埋，不要说破**：把用户的原意当"一丝概念线索"织进形色构图——**懂的人直觉到，不懂的人看到一件完整作品**（原文比作爵士乐引用别人的曲子）。反模式：把主题画成图解/标签/标题，等于把谜底写在封面上。
- **给下一手留选择空间**：哲学要具体到"往哪个方向走"，但别细到"每个元素摆哪"——太细会把执行者变成排版工，出来的东西反而平庸。
## r695C 下沉：精修阶段只收敛不加件 + 边界不出血不重叠是硬约束

来源：同上（`canvas-design/SKILL.md` 的 CANVAS CREATION 与 FINAL STEP）。提升层：工作流（视觉产出验收）。

- **第二遍精修的唯一动作是"让它更紧"，不是"再加点东西"**：原文的判据问句是——**"我能不能让已经在那里的东西更像一件作品？"** 若第一反应是"加个滤镜/换个字体/画个新形状"，停下来。判据：**加元素通常是逃避"现有构图不够紧"**。
- **边界是硬约束，不是审美偏好**：任何文字、图形都不得跑出画布、不得互相压盖，四周必须留出呼吸位。判据：**重叠与出血是"没做完"，不是"风格"**——这条在生成模型上最容易失守（文字贴边、装饰压角）。
- **文字大小随语境走，但形态永远优先**：场地海报可以凶，器物品牌要轻；不论字号，字体都要"成为构图的一部分"，而不是"事后排上去的标签"。
- **与 §二 prompt 公式 / §三 验收清单的分工**：那两处管"生成前怎么写、生成后逐项查"；本条管**"已经生成对了，怎么改到能交付"**——精修的方向感。
## r696A 下沉：质量暗示——把"这是打磨过无数遍的东西"写进 prompt，而不是只写参数

来源：同上（`algorithmic-art` 的 PHILOSOPHY + CRAFTSMANSHIP REQUIREMENTS 两节）。提升层：模型（提示工程）。

- 原文在"哲学"和"工艺要求"两处**反复申明同一件事**：成品必须像是**经过无数次迭代、由该领域顶尖的人精心调过**（"meticulously crafted" / "product of deep computational expertise" / "painstaking optimization" / "master-level implementation"），并明说这条"REPEATEDLY"。
- **机制**：模型对"质量水位"没有默认值，它会照着 prompt 里给出的水位生成——只写参数不写水准，出来就是"能跑"的均值货；把工艺水位写清楚，同一套参数出来的东西明显更紧。
- **写法**：① 在风格/哲学段反复申明 2–3 次（不是堆形容词，是同一判据换个说法说三次）；② 在验收段给出可检查的水位词（平衡/色彩和谐/层级/性能/可复现），别只说"要好看"。
- **别越界**：这是**抬质量下限**，不是允诺"大师级"；用户要快版或草稿时不要上这套（与 §删繁就简、用户偏好优先同源）。
## r700A 下沉条目（1 点，KB-only：品牌色凭记忆=失败；只抓首页+同源 CSS 机械提取、spec 带来源与日期 90 天过期、抓不到就说抓不到）（原文在 references/knowledge-base.md）
## r709B 下沉条目（1 点，KB-only：演示文稿硬门＝一屏一页零滚动+密度上限表+五档尺寸验收+三份单页预览做视觉探索，装不下拆页不许缩字号）（原文在 references/knowledge-base.md）
## r712B 下沉条目（1 点，KB-only：三级门 Floor 不可豁免/Reflex 可书面豁免/Finish 不阻断 + 颜色字体必须走 token + 禁 transition:all 与尺寸动画 + 绝不编造指标证言 logo + material 三栏清点 + sloplint 机器扫描）（原文在 references/knowledge-base.md）
## r715B-1 · 界面文案五条：文案是设计内容不是装饰（来源：`anthropics/skills`·`skills/frontend-design/SKILL.md` 9,390B，2026-11-08 实拉）

- **先问"这屏必须说什么"，再写**：文案是界面的一部分，和间距、配色同级；**每个元素只干一件事**，不堆营销词。
- **按用户的语言命名，不按系统实现命名**：用户管的是"通知"，不是"webhook config"；说清"是什么/能做什么"，不要"卖"。
- **默认主动语态，CTA 说明按下之后会发生什么**：写 **"Save changes"** 而不是 "Submit"；**同一个动作全流程同名**——按钮写 Publish，提示就说 Published。
- **报错不道歉、不模糊**：说清**发生了什么 + 怎么修**，用界面的声音而不是人的语气；**空状态是行动的邀请**，不是情绪。
- 语气：plain verbs、句首大写、无填充词；每个写出来的元素只承担一个职责。
- 与 §三·五 反 AI 味分工：那条管**视觉 tell**，本条管**文字 tell**（"Elevate / Seamless / Unleash" 之外，错别字级的含糊报错同样是 tell）。
- **提升层**：工作流（界面文案）+ 可复用 Skill。
- 触发词：CTA 文案、错误提示、空状态、active voice、Submit vs Save changes、按用户命名
## r716A-2 多组件网页产物：先打包成单文件，再交付（来源：`anthropics/skills`·`skills/web-artifacts-builder/SKILL.md` 3,087B，2026-11-08 实拉）

- **"单文件"是构建产物，不是保存为 .html**：多组件页面（React + Tailwind + 组件库）要交付单文件时，必须走打包——**入口 `index.html` 必须在项目根**、**路径别名要专门的 resolver**、构建**不带 source map**、**所有 JS/CSS/资源内联**。缺任一条就是"本地能跑、发出去白屏"。
- **自包含的验收动作**：把产物拷到**空目录、断网**打开；还能正常渲染才算自包含，仍去拉 CDN 的不算。
- **交付优先于测试**：为"先跑一遍测试"牺牲交付延迟不划算——先交付，出问题或用户要求时再测。
- **提升层**：工具（产物形态）+ 工作流。

## r716A-4 品牌落差地的三条可执行映射（来源：`anthropics/skills`·`skills/brand-guidelines/SKILL.md` 2,235B，2026-11-08 实拉）

- **字体按字号阈值分派，不按元素名猜**：≥24pt 用标题字体、其余用正文字体——这样"标题"是由实际字号定义的，不依赖样式名。
- **每个自定义字体都要写显式回退**（Arial / Georgia），并承认：系统没装字体时，预览与交付端就是两种渲染结果（与本技能 §预览渲染器不是证据 同源）。
- **强调色只给非文本形状**（图形、分隔、图标），文字仍用主色；多种强调色**按顺序循环**，避免整页一个色号糊到底。
- **提升层**：工具（样式映射）+ 可复用 Skill。
## r716C-1 生成类产物的可复现门：同 seed 必须同输出（来源：`anthropics/skills`·`skills/algorithmic-art/SKILL.md` 19,769B，2026-11-08 实拉）

- **随机必须被种子化**：程序化/生成式产物里，`randomSeed(seed)` 与 `noiseSeed(seed)` **要一起设**（只设一个，另一路仍随环境漂移）；`seed` 放参数对象第一位，作为可传回的输入而不是隐藏常量。
- **验收句是硬的**：同一 seed 重跑必须**逐像素一致**；不一致就说明还有未受种子控制的时间/内存/迭代顺序依赖（如按 `frameCount` 或遍历顺序取值）。
- **变体靠 seed 导航，不靠复制多份文件**：prev / next / random / jump-to-seed 四个动作 + 当前 seed 显示，一套算法产出一组变体。
- **提升层**：工具（生成参数）+ 可复用 Skill。

## r716C-3 参数空间按"系统属性"设计，不按"图案类型"选菜单（来源：同上，algorithmic-art）

- 设计可调项时问的是**这个系统里哪些性质该可调**，落成六类：**数量**（多少个）/ **尺度**（多大、多快）/ **概率**（多可能发生）/ **比例**（什么配比）/ **角度**（朝哪）/ **阈值**（何时行为改变）。
- **算法从意图推出来，不从模板菜单里挑**：先写清要表达的机制（涌现 / 数理关系 / 受控混沌），再决定用什么结构；反过来"先选一个 flow field 再编个说法"会做出模板感。
- 判据：**参数是系统的旋钮，不是画面的开关**——每个控件都要能说清它改的是哪条系统性质，说不清就删掉。
- **提升层**：模型（生成决策）+ 可复用 Skill。

## r1069B · 图先"报类型再画"、交付单文件 HTML+SVG、默认去阴影与库味、品牌 token 一次接入（来源：GitHub `cathrynlavery/diagram-design` README 63,710B `cdaf2bad7f86`，2026-12-04 r1069B 一手 raw 实拉；逐串命中 `An agent skill that draws diagrams as one self-contained HTML + SVG file, in your brand` / `54 diagram types. No shadows. No Mermaid slop.` / `The agent picks the type, states its plan, and writes one .html file you can open by double-clicking` / `Onboard diagram-design to <site> (pulls your palette and fonts so every diagram after this one matches your site)` / `Import from drawio, mermaid, excalidraw, or plantuml` / `Export to PNG / SVG`；与 §结构图交付走"可编辑源文件" 分工——那条管"改图=改源文件"，本条管"选型、交付形态与视觉基线"）

- **★先报"这是哪一类关系图"，再动手画**：从具名图型里选（架构、时序、象限、流程、状态机……共 54 类），开口第一句先声明选型与理由，再产出。→ 判据：**"我画个图"通常等于画成一张信息堆**——先命名图型，就把"这张图要回答什么关系"钉死了；类型选错时，用户在你动笔前就能拦住。**提升层**：工作流（图示选型）。
- **★交付形态默认"单文件、自包含、双击能开"**：一张图 = 一个 `.html`（内联 SVG/CSS），不依赖构建、不依赖图床、不发一堆散件。→ 判据：**图是给人看的，不是给仓库看的**——需要起服务、装依赖才能打开的图，在评审/汇报场景里等于打不开；单文件还能被直接贴进文档或另存为 SVG/PNG。**提升层**：工具（交付形态）。
- **★视觉基线是"编辑级"而不是"库默认"：默认无阴影、拒绝 Mermaid 默认味**：装饰性阴影、默认主题色、千篇一律的圆角节点，会让图看起来像随手生成的草图，而不是被设计过的说明图。→ 判据：**读者先看到"这是自动生成的"，才会去读内容**——去阴影、控色板、统一线宽与字号层级，是最低成本的专业感来源。**提升层**：模型（视觉判断）/ 可复用 Skill（样式基线）。
- **★品牌 token 一次接入、后续复用**：从目标站点/品牌资料里抽一次色板与字体，写进技能配置；之后所有图沿用同一套 token，而不是每张图重新配色。→ 判据：**一张图好看、三张图不像一套，等于没有品牌**——token 化之后，一致性是默认结果，不靠每次记得。**提升层**：工具（配置）/ 工作流。
- **★导入导出划清边界**：可从 drawio / mermaid / excalidraw / plantuml 导入既有结构；导出 PNG / SVG 供文档使用，源文件仍以可编辑形态保存。→ 判据：**"能改"比"好看"更长期**——只交位图，下一次改结构就得重画；保留源文件才有第二次编辑。**提升层**：工作流。
- **提升层**：工作流（选型与交付）/ 工具（单文件、导入导出、品牌 token）/ 模型（视觉基线）。触发词：diagram design、single self-contained HTML+SVG、54 diagram types、no shadows、no Mermaid slop、state your plan、brand palette and fonts、import mermaid、export PNG SVG。

## r1070A · 成品缺口一次性提出，不静默补（来源：GitHub `heygen-com/hyperframes`·`skills/media-use/SKILL.md` 5,535B / `1098684b3de9`，2026-12-04 r1070A 实拉）

- **★交付前扫一遍"具体缺口"，一次问清，不擅自加料**：按可指认的清单扫（有字幕无配音、emoji 当图标、占位图未换、静音段落过长、10 秒以上无音乐、整体偏色），把要补的合成一次询问；没有信号就不提，用户说"就这样"就停。→ 判据：**静默补内容会改掉作者的表达，逐条追问又会打断交付**——一次报价、可拒绝，才是可用的默认。**提升层**：工作流 / 可复用 Skill（交付自检）。
- **提升层**：工作流（交付自检）/ 可复用 Skill（缺口清单）。触发词：offer once、never add silently、placeholder images、silent cuts、colour cast、respect leave it。

## r1071A · 审美先定档位再配色排字（来源：GitHub `google-labs-code/stitch-skills`·`plugins/stitch-utilities/skills/taste-design/SKILL.md` 12,566B / `0defa03017d1`，2026-12-04 r1071A 实拉；逐串命中 `Density`/`Variance`/`Motion` 1–10、`Default baseline: Creativity 9, Variance 8, Motion 6, Density 5`、`max 65 characters per line`、`When density exceeds 7, all numbers must use Monospace`、`Inline Image Typography`、`Scroll to explore ... are BANNED`）

- **★三个旋钮先定档，再谈具体样式**：密度（Art Gallery Airy 1–3 / Daily App 4–7 / Cockpit Dense 8–10）、变异（对称 1–3 / 偏移 4–7 / 混沌 8–10）、动效（静态 1–3 / CSS 流 4–7 / 电影编排 8–10）；默认基线 创意 9 / 变异 8 / 动效 6 / 密度 5，按用户气质描述调整。→ 判据：**"高级一点"无法执行，档位可以**——先落三个数，配色、留白、字号才有共同约束，跨图也才像一套。**提升层**：模型（审美量化）/ 可复用 Skill（设计简报模板）。
- **★高密度时数字换等宽、正文限 65 字符**：密度 >7 的所有数字用等宽字体，正文每行不超过 65 字符。→ 判据：**仪表盘里比例数字不对齐，扫读就失效**；行长超限则眼跳回扫成本陡增，与"信息密度高"的目标相反。**提升层**：工具（排版规则）/ 模型（可读性判断）。
- **★主视觉用"行内图"做标点，禁用滚动提示填充**：标题词间嵌同字高的圆角小图作为视觉停顿；文字与图各占独立空间不重叠；`Scroll to explore`、下滑箭头、跳动 chevron 一律不写。→ 判据：**填充式提示语是"没内容"的自白**，还把首屏注意力从主张上挪走；行内图则在不加装饰层的前提下制造记忆点。**提升层**：模型（构图）/ 可复用 Skill（Hero 反模式清单）。
- **提升层**：模型（档位与构图）/ 工具（排版约束）/ 可复用 Skill（Hero 反模式）。触发词：density variance motion、1–10 dial、65 characters per line、monospace numerals、inline image typography、no scroll to explore。

## r1072A · 参考风格要抽成四轴模板包，先预览再固化（来源：GitHub `zhouxiaoka/autoclip` README 28,594B / `4e29c974298c`，2026-12-04 r1072A 实拉；逐串命中 `AI Style Cloner` / `extract its typography, palette, motion, and 3D depth into a reusable .zip template pack in ~60s` / `Preview on your own footage, tweak brand colors/scale live, save your Brand Kit` / `36-Template Studio` / `Clone once, Clip forever`）

- **★"要那种风格"不是形容词，是四个可抽出的轴**：把参考样片拆成**字体（字重/字距/大小写）、配色（主/辅/强调及用法）、动效（缓动/节奏/入场方式）、景深（前后景分层与遮挡关系）**四项参数，落成可复用的模板包（打包成文件，而不是留在对话里）；同一模板换素材可直接套用。→ 判据：**风格 = 参数集**——只说"高级感/网感"每次都要重猜，抽成四轴后跨素材才稳定。**提升层**：模型（风格分解）/ 可复用 Skill（模板包结构）。
- **★先在自己的素材上预览，再固化模板；品牌变量与模板本体分离**：套用前必须先在一段自有素材上出预览，确认主体没被字挡住、节奏对得上，再存为模板；品牌色/字号/景深强度做成可实时调的变量槽，模板只定义结构与动效，变量由项目覆盖。→ 判据：**模板与品牌分离，才能一套结构服务多个项目**；不预览就固化，等于把没验过的版面复制到后续所有产出。**提升层**：工作流（预览-固化两段）/ 工具（变量槽）。
- **提升层**：工作流（参考→模板资产化）/ 模型（四轴分解）/ 可复用 Skill（模板包与品牌变量分层）。触发词：style cloner、typography palette motion depth、template pack、Brand Kit、clone once clip forever、preview before save。

## r1075A · 设计系统按"行业规则六格"生成 · 风格目录三态 · 紧凑 UI 四条验收（来源：GitHub `nextlevelbuilder/ui-ux-pro-max-skill` README 45,958B / `e5f5ce91c780`，2026-12-04 r1075A 经 SkillsMP 目录发现后 raw 实拉；逐串命中 `194 Industry-Specific Reasoning Rules` / `Anti-Patterns` / `Active | 51` / `Supplemental | 29` / `Deprecated | 9` / `operable +n disclosure` / `Badge meaning cannot rely on color alone`）

- **★设计系统要按行业规则填满六格，缺一格就是没做匹配**：产品类型（194 类）→ 推荐版式 + 风格优先级 + 色彩情绪 + 字体情绪 + 关键特效 + **该行业反模式** + 交付前检查表。→ 判据：**反模式是行业绑定的**（银行/金融禁 AI 紫粉渐变，健康类禁霓虹与刺眼动效）；说不出"这个行业不该长什么样"的风格建议，只是审美偏好。**提升层**：工作流 / 可复用 Skill。
- **★风格目录分三态，推荐只出 active**：active 51 / supplemental 29 / deprecated 9；正常推荐只排 active，用户点名变体或官方系统族才给 supplemental，废弃名一律重定向到规范名。→ 判据：**三态不做，推荐池会漂移、同一风格多名并存**；补充态"可查不可荐"，废弃态"可解析不可推荐"。**提升层**：工具 / 可复用 Skill。
- **★紧凑 UI 四条可验收判据**：① 标题平衡换行是**渐进增强**，不保证某个词留在末行，自然换行下设计仍须成立；② chip/tag 组换行或给可操作的 `+n` 展开，**难免截断时必须给键盘/指针/触摸都能到达的完整值路径**；③ **徽标语义不能只靠颜色**；④ 快速交互可取消动画，但**最终语义状态、焦点与内容必须正确**。→ 判据：四条都属"看着没问题、用起来出事"，须在最窄宽度 + 200% 缩放 + reduced-motion 三条件下各走一遍。**提升层**：工作流（验收）。

触发词：设计系统、行业风格匹配、反模式、风格目录、chip 截断、徽标颜色语义。

## r1075B · 品牌色收进 OKLCH 约束域 · 字体按用字子集化内置（来源：GitHub `op7418/dsh-guizang-design` README 14,541B / `af6cd0a9029e`，2026-12-04 r1075B 经 SkillsMP「归藏」集合定位后 raw 实拉；逐串命中 `OKLCH` / `WCAG + APCA` / `按实际用字子集化内置`）

- **★品牌色不是"取一个主色"，是把它投影进风格的明度/彩度允许域**：拿到品牌色或 logo 主色后，用 **OKLCH** 把色相保留、明度与彩度收到该风格允许的区间，再生成整套受约束品牌主题；文字、线条、强调小字分别按 **WCAG 与 APCA 两套对比度**核算。→ 判据：直接拿品牌色当 UI 主色，在深底/浅底上必有一处对比度不达标；**双标准都过**才算可读（WCAG 管合规，APCA 管实际感知）。**提升层**：工具 / 可复用 Skill。
- **★自包含 HTML 交付要把字体按"实际用到的字"子集化内置**：卡片出图与网页 `--embed` 时，按本次真实用字裁剪字体子集并内嵌，保证离线、无外链也能正确显示；字体版本固定，不跟随系统。→ 判据：只引 Google Fonts 链接的"单文件 HTML"在断网或内网打开就掉字体；**交付物自带字形**才算真正自包含。**提升层**：工具 / 工作流（交付形态）。

触发词：品牌色、OKLCH、APCA、对比度双标准、字体子集化、自包含 HTML。

## r1075C · 解释图不是装饰图 · 图表语义重画 · 先查参考再统一风格（来源：GitHub `op7418/guizang-material-illustration` README 13,961B / `43d0538982f6`，2026-12-04 r1075C 经 SkillsMP「归藏」集合定位后 raw 实拉；逐串命中 `图内可以有字` / `不把图片降级成无字装饰` / `只保留图表类型、标题、数据、坐标、单位、误差线和结论，不复刻原图排版` / `先补事实和视觉线索，再统一风格` / `QA 优先`）

- **★配图要解决"中间那张图"，图里必须能带字**：解释图的任务是把抽象概念/流程/机制/系统关系画成**带标签**的图；短标签、箭头、图例、数据标注直接生成在图内，不接受"漂亮但看不懂的无字装饰"。→ 判据：一张图若删掉正文就说不清意思，它只是装饰；**图自有语义**才算解释图。**提升层**：工作流 / 可复用 Skill。
- **★图表重画只搬语义骨架，不搬原图排版**：从截图或原始数据重画时，只保留**图表类型、标题、数据、坐标、单位、误差线、结论**七项；**数据与坐标不得改动**，原图的排版、配色、装饰一律不复刻。→ 判据：美化与造数是两件事——**改数据=造假，改排版=重画**；重画后逐项对回原始数值。**提升层**：工作流（数据诚信）/ 工具。
- **★冷门题材先查参考再统一风格，QA 五查收尾**：模型 logo、技术术语、科学装置、历史物件、管理框架等，**先补事实与视觉线索**再转风格，避免画错结构或张冠李戴；交付前查五项——**中文标签、数据、裁切、参考准确性、目标尺寸下的可读性**（如 3:4 卡片缩放后小字是否还认得出）。→ 判据：风格统一是最后一步，不是第一步；**先对事实，再对好看**。**提升层**：工作流（事实核验 + 交付验收）。

触发词：解释图、带字配图、中间那张图、图表重画、语义骨架、参考图、配图 QA。

## r1076A · 设计语言的证据分级：仓库能定"规范值/归属/意图"，URL 只能定"可观察值"（来源：GitHub `ibelick/skills`·`skills/create-design-md/SKILL.md` 16,208B / `adba4fa94a9c`，2026-12-04 r1076A 实拉；逐串命中 `Record the design language that governs it, not every value that happens to exist` / `Repository evidence may establish normative values, token names, component ownership, and documented rationale` / `URL evidence may establish only observable visual patterns and computed values` / `It cannot establish internal token names, component ownership, undocumented rationale` / `role → value → source → scope → recurrence → confidence` / `Do not convert repetition, local styling, or visual preference into product intent` / `Screenshots may support interpretation but cannot establish exact values by themselves` / `The generated document is private until validation passes`）

- **★先给证据分级，再谈"规范"**：**仓库/源码证据**能立规范值、token 名、组件归属、有书面记录的理由；**URL 渲染证据**（DOM、computed styles、公开加载的样式表，桌面与移动两个宽度）只能立**可观察的视觉模式与计算值**，**不能反推内部 token 名、组件归属、没写下来的意图**；**截图只能辅助解释，单靠截图不能确立精确值**。→ 判据：**有源码就别用 URL 猜**；把"页面上看到的值"当"设计系统的规范值"，下游生成会继承一个假契约。**提升层**：工作流（证据分级）/ 模型（不越证据下结论）。
- **★每个候选走六元组，再按规则裁掉**：`role → value → source → scope → recurrence → confidence`；**不确定的、局部且无契约的、与实现无关的候选直接省略**；仓库模式与 URL 模式**共用同一套扁平 token 名与 schema**，不因来源不同再造第二套。→ 判据：**没有 source/scope 的值不是设计语言，是采样噪声**。**提升层**：可复用 Skill（证据记录格式）/ 工作流。
- **★不把"重复出现"升格为设计决策**：重复、局部样式、个人偏好都不是产品意图；`draft / proposal / migration / task list` 描述的是**未来意图**，除非**已接受且仍然现行**；**没有设计文档本身不是缺陷**。→ 判据：**"到处都是这么写的"只能证明它常见，不能证明它被决定过**；升格会把事故固化成规范。**提升层**：模型（意图推断边界）/ 工作流。
- **★草稿在 lint/export 通过前是私有的**：不展示、不摘要、不交付；校验报形状错误就重写 frontmatter 再跑，某类别修不好就**删掉并报"omitted"**，不许带着坏 schema 交付。→ 判据：**先展示后校验=让用户评审一个会被推翻的版本**，返工成本高于多等一次 lint。**提升层**：工作流（交付门）/ 工具（校验）。

触发词：设计语言证据分级、仓库证据 vs URL 证据、token 名不可反推、六元组、recurrence、不把重复当意图、DESIGN.md、草稿校验前私有。

## r1076B · 产品图/产品片三件套：真机视口截图 · 真深度景深 · 一句一镜（来源：GitHub `ibelick/skills`·`skills/photographing-software/SKILL.md` 17,701B / `999bc9130229` 与 `skills/filming-software/SKILL.md` 10,420B / `8dfe14861f02`，2026-12-04 r1076B 实拉；逐串命中 `Viewport = the visible page area, not the panel` / `about 37 + 52 points on macOS` / `Emulate the device; do not just resize a window` / `Headless browsers enforce a minimum window width (about 500 px in Chrome)` / `Wait for the page to settle` / `Never stretch.` / `do not fake depth of field with a flat blur over a 2D mockup` / `render the device and room in 3D with depth → blur by depth` / `rather than redefining hardware here` / `Would it pass as a photo?` / `Render at the final size` / `One line per shot, written first` / `Open close, not wide` / `A full-screen opening that slowly pushes in is a screenshot that moves` / `Hide only bars after the first screen` / `fixed or sticky elements under ~30% of the viewport tall` / `A taller sticky block is a pinned section; hiding it leaves blank screens`）

- **★截图按"真机视口"采，不按整屏采**：视口是**可见页面区**，不是面板——笔记本/显示器要扣掉系统菜单栏与浏览器工具栏（macOS 约 `37 + 52` 点），浮动窗口用内容区，手机/平板用整屏点值。**别用改窗口大小的方式模拟设备**：无头浏览器有最小窗口宽（Chrome 约 500px），402px 的手机会**先按更宽的视口排版再被裁**，右侧文字直接切掉——要显式设设备指标（`Emulation.setDeviceMetricsOverride` + `mobile:true`）并配移动 UA 与触控。采前等加载完再等 2–3 秒（字体、图片、入场动画），**滚动才淡入的区块可能一直是空白**，发现就如实报告缺哪块，不交半空屏；**任何情况下不拉伸**，按拍摄宽度原样绘制。→ 判据：**"截了一张手机图"里的手机可能根本没按手机排版**——右侧截断、hero 上方空带都是这条的典型症状。**提升层**：工具（设备模拟）/ 工作流（采集前 settle 与缺失报告）。
- **★合成产品照的景深必须由 3D 深度产生，几何只定义一处**：管线是**采集页面 → 作为屏幕贴图 → 3D 渲染设备与房间并带深度 → 按深度做模糊 → 收官**；**没有 3D 渲染器、用户又拒绝加依赖时，如实说明，不许拿 2D 拼图上盖一层平铺虚化冒充景深**。硬件外形（尺寸、圆角、刘海、开孔、边框宽）只由设备框来源定义一处，需要改设备就改那里再从结果出图，**不在产品照里重画一套**。验收不看场景参数、只看渲染出来的图：标题在清晰带内且与页面有可见对比、屏幕占画幅约 ≥90% 且不露键盘、边框/圆角/刘海与来源几何一致、hero 完整无截断、竖边平行无拉伸、屏幕不露白板、设备有接触阴影落桌、背景模糊与光源同侧；**按最终尺寸（如 3000×2000）渲染后再判对焦与颗粒**；最后用陌生人的眼光问一句**"这能当照片吗"**，读得出是渲染的（平光、均匀表面、贴上去的房间）就回去找原因。→ 判据：**"有虚化"不等于"有景深"**——平铺模糊没有前后分层，一眼假；几何抄两套必然对不上。**提升层**：工作流（合成管线与验收）/ 模型（真实感判断）。
- **★产品片先写"一句一镜"，开场用近景钩子、只藏矮固定条**：分镜**每镜先写一句话**（开场给承诺=hero，2–4 个证据，收尾给行动），**"开场用近景、不要用大全景"**——文字微距或产品细节先抓人再切宽；**"全屏慢慢推进"只是会动的截图，没人看第二眼**；故事通常**在首页就能讲完**，只有首页讲不了的（功能页、定价页）才加页，文档/更新日志/博客是文字墙不进片；镜头之间**硬切**，不靠转场装饰。采集时**只藏首屏之后的"条"**：固定/粘性元素且高度 **<约 30% 视口**（页头、cookie 条、聊天气泡）；**更高的粘性块是"钉住区块"，藏掉会留下整屏空白**——这是"隐藏导航"一刀切最常见的翻车点。→ 判据：**片子的失败多半在分镜阶段就定了**，不在渲染；隐藏规则要按"它是不是钉住内容"判，不按"它看起来像不像导航"判。**提升层**：工作流（分镜与采集规则）/ 可复用 Skill（产品片镜头清单）。

触发词：产品图、设备截图、真机视口、setDeviceMetricsOverride、2× 密度、景深、depth of field、假虚化、device frames、产品片、一句一镜、open close not wide、硬切、sticky 30%、钉住区块。

## r1077A · 变体对比只改一个变量，省略必须点名（来源：raw.githubusercontent.com/ibelick/skills/main/skills/component-canvas/SKILL.md 8,900B / ef2d4b55a2ab，2026-12-04 r1077A 本轮实拉；"Hold everything else constant"、"List what was omitted" 全库 0 命中）

- **★一次只比一个 prop / 特征，其余全部钉死**：同一个 wrapper、同一份样本数据、同一段文案、同一套图标、同一个主题、同样的间距——**尺寸对比里所有按钮都用默认样式（同一句 "Continue"），只改 size；样式对比里只改 variant，size 与文案不动**。→ 判据：**两张图看起来"不一样"但说不清是哪一处造成时，对比无效**；单变量才能把差异归因到那个变量。**提升层**：工作流（对照实验的构造）/ 可复用 Skill（变体展示模板）。
- **★不发明变体、不穷举 prop 组合，省略的要列出来并说明原因**：只展示公开 API 支持的具名变体与有用状态；没做的响应式/视觉用例直接说"组件不支持，且不为演示去改组件"。→ 判据：**"全覆盖"是假承诺**——**省略清单比"更多截图"更有信息量**；缺的那一格要能被读者看见。**提升层**：工作流 / 可复用 Skill。
- **量真实边界，别量占位盒**：分组位置不硬编码，按实际渲染边界（含标题、描边、内边距）测量；**渲染前的空占位盒会预留空间但不代表内容尺寸，必须忽略**。→ 判据：**量到占位盒就会得到"内容比实际小"的布局**。**提升层**：工具（测量口径）。

触发词：单变量对比、控制变量、同一 wrapper、只改 size、只改 variant、不穷举、省略清单、占位盒、实际边界。

## r1083A · 设计先出计划再写代码、一处用力、五类默认长相指纹（来源：`anthropics/skills`·`skills/frontend-design/SKILL.md`（SHA `a5333457c414d20d625f307df945842c0952ecc3`），2026-12-04 r1083A 本轮一手实拉；逐串命中 `create a compact token system` / `Work in two passes` / `if any part of it reads like the generic default you would produce for any similar page` / `Spend your boldness in one place` / `remove one accessory` / `visible keyboard focus` / `It's easy to generate CSS classes that cancel each other out` / `a tracked-out ALL-CAPS eyebrow label` / `meta strings joined with middle dots`）

- **★先交"设计计划"，对照 brief 复查过再写代码**：计划四件是**4–6 个命名 hex 的底色盘 + 字体及各自角色 + 布局概念（一句话 + ASCII 线框，含左/中/两端对齐） + 这页为什么独特的几条原则**；复查的做法是**"用相似的 prompt 再走一遍，看会不会到同一个地方"**——任何一处像"换成任何同类页面也长这样"的，回去改并说明改了什么。→ 判据：**没有计划的页面是默认值的拼装**；先写代码再"调风格"只能做局部装饰，改不动结构。**提升层**：工作流（先计划后实现）/ 可复用 Skill（设计计划四件）。
- **★把大胆花在一个地方**：只留一个记忆点，周围全部安静克制，不为 brief 服务的装饰一律砍掉；借用 Chanel 那句"出门前照镜子，摘掉一件饰品"。→ 判据：**三处都在抢，等于没有重点**；"再加一个亮点"通常是把已有的亮点稀释掉。**提升层**：模型（取舍判断）/ 可复用 Skill（收尾自检问"摘哪一件"）。
- **★五类"默认长相"指纹，逐条对照而不是凭感觉**：①**暖米底（近 `#F4F1EA`）+ 高对比衬线标题 + 陶土色强调（近 `#D97757`）**；②**近黑底 + 单一荧光绿/朱红强调**；③**大报风：发丝分割线、零圆角、密排多栏**；④**SaaS 卡片套件：内容切成同形圆角卡、全站同一个圆角、同一层柔灰阴影 `rgba(0,0,0,.1)`、渐变当装饰**；⑤**模板 chrome：每个标题上方的加宽字距全大写 eyebrow、中点号拼接的元信息 `A · B · C`、`WORD — 片段` 式标签、用 `#0B0B0B`/`#111` 冒充黑色、小数据标签用等宽字体、链接与按钮尾巴加 `→`**。→ 判据：**这些样式在某些 brief 里是对的，问题在于它们与主题无关、换谁都出现**——**brief 明说了要就照做，brief 没说的轴上不要花在这个默认上**。**提升层**：模型（审美判别）/ 可复用 Skill（默认长相指纹表）。
- **★质量地板不声张地做到：可见键盘焦点、尊重 reduced-motion、响应式到手机、配色可读**；`focus` 一律成对检查——**用 `:focus-visible` 给键盘用户可见焦点，别用 `outline: none` 一抹了事**，也别让鼠标点击也弹出焦点环。→ 判据：**"鼠标能用"不是完成标准**——焦点不可见等于键盘用户走不通。**提升层**：工具（CSS 伪类）/ 可复用 Skill（交付前地板项）。
- **★CSS 特异性会互相抵消，写完要按"谁压谁"复核一遍**：典型是排版类选择器（`.section`）与元素/组件类选择器（`.cta`）在 padding/margin 上打架，结果某一段的间距静默失效。→ 判据：**页面"有的地方间距不对"多半不是手误，是两条规则在同一个属性上互相覆盖**；把布局间距收在一层（父容器 gap / 单一工具类），组件内部不重复声明外边距。**提升层**：工具（CSS 层叠）/ 工作流（写完复核覆盖关系）。

触发词：设计计划、token system、两遍走、相似 prompt 自检、一处用力、摘一件饰品、AI 默认长相、暖米底 F4F1EA、陶土 D97757、SaaS 卡片套件、模板 chrome、中点号元信息、focus-visible、键盘焦点、特异性抵消、padding 打架。

## r1084C · 界面风格方向是"一段话六要素"，不是氛围形容词；参考库与自写方向二选一（来源：`designed-by-ai/skills`·`design-mobile-apps/designing.md` 7,869B `f5b12f5909c1`，2026-12-04 r1084C 实拉；逐串命中 `style direction`/`色彩策略`/`referenceId` 全库 0 处；与 §r695C 的"画布视觉哲学"分工见末条）

- **★风格方向按六要素写成"一整段"，缺项等于没给方向**：① 情绪 2–3 个形容词；② **色彩策略写"逻辑"不写 hex**（例："冷灰底，单一高饱和强调色只出现在动作上"）；③ 字体气质（不是字体名）；④ 布局哲学；⑤ 组件风格（圆角取向、描边 vs 阴影、导航处理）；⑥ 图像/插画风格；再加 **1–2 个标志性细节**。判据：**必须"定下"一个调色板、一个字体方向、一个整体感觉**——只描述气氛的文字在设计端只是"提示"，会被默认审美填满。**提升层**：工作流（生成前的风格契约）。
- **★个性放色彩、字体、图像，不放布局和导航**：原文口径是 "put the personality in color, type, and imagery rather than in unusual layout or navigation"。判据：**用怪导航/怪布局表达个性，代价是全流程可用性加返工**；要辨识度就先把这三样做出差异。
- **★自写风格方向与"参考库 id"二选一，不能同时给**：参考条目自带整套 style guide，再叠一段自写方向会互相打架。判据：**"像某个参考"就给 id，"按我说的调性"就给方向**。
- **外部图片只有作为图片参数传进去才"可见"**：本地参考图不会被设计端自动看到，**其特征必须由那段风格文字承载**——借模式，但丢掉来源的品牌、文案与名字。**提升层**：工具（输入通道边界）。
- **与 §r695C 的分工**：那条管"纯视觉作品先写视觉哲学再上画布"（空间/色材质/尺度节奏/构图/层级五维）；本条管**界面/产品设计前的风格契约**（含组件与导航这类界面专有维度），两者不合并。

触发词：style direction、风格方向六要素、情绪形容词、色彩策略不写 hex、字体气质、组件风格、标志性细节、只定氛围等于没方向、人格放色彩字体图像、referenceId 二选一、imageUrls 可见性。

## r1085C · 生成式 UI 的受控渲染：提示词从组件库长出来 · 白名单在渲染器不在提示词 · 流式 DSL 同时省 token 与首屏（来源：GitHub `thesysdev/openui` README 16,842B `3f00cb29c5a8`，2026-12-05 r1085C 实拉；逐串命中 `OpenUI Lang uses up to 67% fewer tokens than JSON` / `your components define what the model can generate` / `Generate a system prompt from that library` / `Restrict output to the components you define and register` / `Typed component contracts` / `Define component props and structure up front with Zod schemas` / `Streaming renderer` / `Parse and render model output progressively ... as tokens arrive` / `framework-agnostic core powers first-party runtimes for React, Vue, Svelte, and Angular`）
- **★提示词从组件库"生成"，不是手写"请用这些组件"**：链路固定为 组件库 → 生成 system prompt → 模型 → 结构化流 → 渲染器；只允许出现你定义并注册的组件。→ 判据：**可渲染能力必须只有一个事实源**——组件增删改要先改库、再由库生成提示词；手写组件清单和真实组件两处维护，必然漂移成"模型输出一个不存在的组件、页面空白"。接 §一·五 三档分工：那条选"受控/声明式/开放式"，本条给受控档的**落地机制**（库生提示词）。
- **★受控渲染的白名单要落在渲染器侧，不能只写在提示词里**：原文 `Restrict output to the components you define and register`——注册表之外的组件不渲染；`Typed component contracts` 用 Zod 在定义期固定 props 与结构。→ 判据：**结构性问题用结构性约束解，不用祈使句解**——提示词说"不要编造组件"只是概率约束，渲染器只认注册表才是硬约束；props 用 schema 定死，模型给错字段就当场暴露而不是渲染出畸形界面。
- **★流式格式的选择同时决定 token 与首屏：DSL 优于 JSON**：OpenUI Lang 比等价 JSON 少至多 **67%** token（`tiktoken` GPT-5 编码器，七类 UI 场景对比 Vercel JSON-Render / Thesys C1 JSON），并且 token 到达即可**渐进渲染**；JSON 必须先收完整再解析才能出第一帧。→ 判据：**给用户看的结构化产物要按"流式优先"选格式**——省的是输出 token（最贵的那一端），赚的是首屏时延；评估时两个指标一起算，只比 token 会漏掉交互体感，只比时延会漏掉成本。
- **★框架无关内核 + 各框架 runtime 分层**：`lang-core` 只做解析、提示生成、运行时求值与类型层，不带 React/Vue/Svelte/Angular 依赖；各框架各自绑定渲染。→ 判据：**解析与提示生成属于协议层，渲染属于宿主层**——把两者混在一个包里，换框架就得重写协议；分层后同一份模型输出可跨宿主复用。
- **提升层**：工具（组件库→提示词生成器、白名单渲染器）/ 工作流（生成式 UI 的产物形态选型）/ 可复用 Skill（组件契约与流式渲染模板）。触发词：OpenUI Lang、generative UI、component library to system prompt、restrict to registered components、typed component contracts、Zod props、streaming renderer、progressive render、67% fewer tokens、framework-agnostic core、lang-core。

## r1101A · 反收敛要排除"品类默认"和它的可预测反面；方向口味按族记录、冲突预警（来源：raw.githubusercontent.com/faudzanulhakim/slopbane/main/README.md 16,298B `e7b46c68f878`，2026-12-05 r1101A 一手 raw 实拉；逐串命中 `an anti-convergence round that excludes the category default and its predictable opposite` / `taste_profile.py` / `Records accepted/rejected direction families per user; the seed roll warns on conflicts` / `Mandatory points (project kind, direction pick, spend approval, preserve or replace, ship or fix) are never auto-picked`）

- **★反收敛不是"别用模板"，而是同时排除品类默认做法与它的可预测反面**：生成方向前先写下该品类的默认套路（如 SaaS 落地页=紫色渐变+三等分卡片+插画小人的 hero），再写下最常见的"反套路"（全黑白极简+大字号+留白叙事），两者都划出禁区后才开始定方向。→ 判据：**只避第一个，第二个就变成新的品类默认**——"反模板"一旦可预测，本身就是模板；真正稀缺的是与产品具体机制绑定的方向（它的信息结构决定版式，而不是反过来）。与 §r712B 的 AI tells 清单分工：那张表管**具体禁用项**，本条管**生成阶段怎么跳出默认-反默认的二选一**。→ **提升层**：工作流（方向生成）/ 可复用 Skill（反收敛轮模板）。触发词：反收敛、品类默认、可预测的反面、反套路也是套路、方向禁区。
- **★方向口味按"族"记录而不是按单图点赞：用户接受/拒绝过的方向族要落盘，下次生成前先比对，命中冲突就当场预警而不是事后返工**：`taste_profile.py` 记 accepted/rejected direction families，随机种子选向时对冲突项告警。→ 判据：**"这次不好看"不可复用，"这个族他不要"可复用**——单次评价没有泛化力，族级偏好才能在下一次进 prompt 之前拦住；与 §风格方向六要素分工：那条管这一次怎么写清方向，本条管跨次怎么不撞旧雷。→ **提升层**：工具（偏好档案）/ 工作流（生成前检查）。触发词：口味档案、方向族、接受拒绝记录、生成前冲突预警。
- **★强制选择点不许代选**：项目类型、方向拍板、花钱、保留还是重做、上线还是继续修——这几类必须由人明确选，模型只能给推荐与代价。→ 判据：**把"可代选"和"必须人选"分开，是把自主权放在正确粒度上的关键**；代选一次方向，后面所有产物都在为这个错误前提做工。与 §r1100A 待决板/启用≠授权互补：那条管"怎么问"，本条管"哪些不许不问"。→ **提升层**：工作流。触发词：强制选择点、不许代选、方向拍板、花钱审批、保留还是重做。

## r1102A · 设计规则必须写成"数字/比例/是-否"并带出处；"看起来高级"不是可执行标准（来源：raw.githubusercontent.com/Raktim94/ui-ux-architect-skill/main/README.md 4,503B `32fb67075eb2`，2026-12-05 r1102A 一手 raw 实拉；逐串命中 `The rule (not a vibe, a number)` / `outerGap ≥ 2 × innerGap` / `44×44px touch` / `10-point rejection audit it must pass **before** it shows you anything` / `new rules must be **measurable** (a number, a ratio, a yes/no check) and cite a source`）

- **★收一条设计规则前先问："它能写成一个数字、一个比例，或一个是/否判断吗？"写不出就不算规则，只是氛围**：可用的形态如 `外侧间距 ≥ 2 × 内侧间距`、触控目标 `44×44px`、正文行宽 45–75 字符、对比度 4.5:1；不可用的形态如"要高级""留白舒服""有呼吸感"。→ 判据：**不可判定的规则无法验收，也无法在两次生成之间比较**——"高级"最后只能由模型即兴解释，等于没约束；数字规则的副作用是**可以被自审清单逐条打勾**，把"我觉得行"换成"十项里过了几项"。新规则入库时要求"可测量 + 有出处"，是在给这套基线装防腐机制：否则规则库会积累一堆互相矛盾的口号。→ **提升层**：可复用 Skill（设计基线写法）/ 模型（审美判断的可判定化）。触发词：规则不是氛围、可测量规则、数字/比例/是-否、outerGap 2×innerGap、44×44、45–75ch、4.5:1、驳回清单、规则入库门槛。

## r1103A · 没有设计规范就标 DRAFT，不许把即兴产物当可交付；方向先在固定原型里挑一个再动手（来源：同上 `mocasus/unprompted` README `8e803524d8da`；逐串命中 `Obey an existing DESIGN.md or design system` / `If no direction exists, the agent labels the output DRAFT (NO DESIGN.MD) and does not present it as shippable` / `commit to one archetype: atelier, ledger, press, instrument, nordic, brutalist, or glass` / `one palette, type system, surface language, imagery, icon system, motion language, and one ownable idea`）

- **★先看有没有现成规范；没有就把产物标成 `DRAFT`，并明说"这不是可交付版"**：官方顺序是先服从既有 `DESIGN.md`/设计系统，绿地项目才自选方向；两者都不成立时输出必须带 `DRAFT (NO DESIGN.MD)` 标签，且不得按成品交付。→ 判据：**"没有规范"是一种状态，不是一张空白授权**——不标 DRAFT，用户会默认这版已经过品牌校对，后面每一轮修改都在替一个没被确认的前提打补丁。与 §r1101A 强制选择点的分工：那条管"方向必须人拍板"，本条管"人还没拍板时产物怎么标注才不误导"。→ **提升层**：工作流（交付状态）/ 可复用 Skill（DRAFT 标注约定）。触发词：DRAFT、NO DESIGN.MD、无规范不交付、先服从既有设计系统。
- **★方向要在有限的命名原型里选一个，而不是用形容词自由发挥**：官方给 7 个原型（atelier / ledger / press / instrument / nordic / brutalist / glass），每个原型绑定一套调色、字体、表面语言、图像、图标、动效与"一个可占有的主张"。→ 判据：**命名原型把"审美"变成可比较的选项**——说"做得高级一点"无法验收，说"走 ledger：账本式表格、细分割线、等宽数字"就能被复述、被替换、被否掉；原型的价值不在名字，而在它逼你先定信息结构与节奏，再谈装饰。与 §r1101A 反收敛轮的分工：那条管"别落进默认与反默认"，本条管"落点要是个有名字、可复用的族"。→ **提升层**：模型（方向表达）/ 可复用 Skill（原型库）。触发词：命名原型、archetype、atelier/ledger/press、一个可占有主张、方向可比较。

## r1103B · 重做界面要让旧稿"物理上不在场"：审计与净室分两个上下文，跨界必须有 keep-ID；交付前过双轴相似度闸（来源：raw.githubusercontent.com/Smaraputra/ui-rework/main/README.md 5,207B `58fba21a9eab`，2026-12-05 r1103B 一手 raw 实拉；逐串命中 `in-context code anchors generation harder than instructions do` / `Phase A (audit, may see the old UI) and Phase B (clean-room build, may not)` / `every survival of an old pattern cites a keep-ID, and every unadapted component is treated as a design decision nobody made` / `two-axis resemblance gate` / `measured skeleton and copy diffs against the old UI, plus a diff against every library default used, with a blind judge asked "restyle or rework?"`）

- **★"重做"失败的头号原因不是不会设计，而是旧稿还在上下文里当锚**：官方把流程切成 Phase A（审计，允许看旧界面）与 Phase B（净室重建，禁止看旧界面），两阶段之间只允许带着有记录的决定过界；每条被保留的旧模式必须引用一个 `keep-ID`，没改造的组件按"没人做过的设计决定"处理。→ 判据：**指令压不住上下文里的代码**——只要旧 DOM/样式还在窗口里，模型就会在它的骨架上换皮，而自己报告"已重做"；把旧稿移出上下文是结构性隔离，不是更严厉的措辞。与 §r1102B 隔离评审的分工：那条隔离的是**评审者**，本条隔离的是**建造者**。→ **提升层**：工作流（两阶段重建）/ 可复用 Skill（keep-ID 台账）。触发词：净室重建、clean-room、Phase A/B、旧稿锚定、keep-ID、没改造即无人决定。
- **★"像不像重做"要用两条可测的差来判，而不是自己说**：交付前跑双轴相似度闸——旧界面的骨架轮廓与文案语料逐路由、三视口截图做实测 diff；再对用到的每个组件库默认样式做一次 diff；最后由盲评者只回答"restyle 还是 rework"。→ 判据：**换皮最难被抓的地方是"结构没动但看起来变了"**——只看观感会放过它，骨架/文案的量化差不会；第二轴防的是"没抄旧稿，但整页就是组件库默认值"，那也是没人做决定。与 §r1102A 可测量设计规则的分工：那条管规则怎么写，本条管重做结果怎么验。→ **提升层**：工具（相似度闸）/ 工作流（交付前判定）。触发词：双轴相似度、骨架 diff、文案语料 diff、组件库默认 diff、盲评 restyle or rework。

## r1104A · 组件/模板类产物设两道确定性闸：源头组件库 lint + 成品 validate，改一处两关都得 0 ERROR；主题生成走"一次问全→整页确认→登记同权"（来源：raw.githubusercontent.com/isjiamu/gzh-design-skill/main/README.md 20,458B `f5a507ae7ae0`，2026-12-05 r1104A 一手 raw 实拉；逐串命中 `component_lint.py` / `validate_gzh_html.py` / `须 0 ERROR` / `源头干净 → 产物必然干净` / `质量靠脚本不靠自觉` / `一次问全，不逐条追问` / `浏览器整页一次浏览确认风格（不逐块问）` / `即刻同权`）

- **★模板/组件库类交付要两道脚本闸：源头关扫组件库反模式，产物关扫最终产物的平台红线与格式，两关都 0 ERROR 才算过；改组件后必须两关重跑**：原文的闭环是"改组件库→源头 lint→产物 validate→修"，并明确"源头干净→产物必然干净"。→ 判据：**只验成品，等于让同一个组件缺陷在每个用到它的页面各炸一次**——源头关把错误拦在复用单元上，产物关才管拼装后的整体；两关都做成脚本，是因为平台限制这类死规则不该靠模型"记得住"。与 §r1103A 两本账的分工：那条分"机检 vs 证据"，本条分**"源头单元 vs 最终产物"两个检查面**。→ **提升层**：工具（双关卡脚本）/ 工作流（改后双跑）。触发词：源头关、产物关、component_lint、validate、0 ERROR、平台红线下沉脚本。
- **★造新主题先"一次问全"再"整页确认"，确认后转成标准组件库并登记，此后与内置主题同权**：原文的生成器要求必填项一次收集、产出 45–75 个区块的整页预览让人一次看风格（不逐块追问），确认后补齐五章节并跑 lint 入库。→ 判据：**逐块确认会把审美决策拆成几十个局部选择，最后拼起来谁也不负责**——整页一次看，人才是在评"这套气质"，而不是评"这个按钮圆角"；"登记后同权"则防止生成物变成二等公民，下次又被重新现造。与 §r1103A 命名原型的分工：那条管方向从哪选，本条管**新方向怎么被生产、验收、入库**。→ **提升层**：工作流（主题生产线）/ 可复用 Skill（生成器协议）。触发词：一次问全、整页确认、不逐块问、转标准库、登记同权、theme generator。

## r1105B · 白底 packshot 走文生图、要一致性才走图生图；图生图必须整段枚举禁止文字；中文短标题用「」限 6–10 字（来源：raw.githubusercontent.com/liangdabiao/ecom-details-image/main/README.md 22,895B `234ed3c90669`，2026-12-05 r1105B 一手 raw 实拉；逐串命中 `i2i 通道容易生成乱码装饰文字` / `即使 Prompt 写了 no text` / `Strictly forbidden: any text, any letters, any words, any numbers, any typography, any labels` / `实测一次修复` / `t2i 反而更干净` / `纯白底 Packshot 用文生图（不挂参考图）出图最干净；图生图留给需要产品一致性的场景` / `「」包裹的 6–10 字中文标题渲染准确率非常高` / `产物左上角自带「AI生成」浅色水印`）

- **★纯白底 packshot 用文生图、不挂参考图；只有需要多图产品形态一致时才用图生图——图生图对"不要文字"的服从度更差，会把英文海报乱码装饰加回来**：→ 判据：**参考图给的是"像不像"，文字约束丢的是"干不干净"**——两个目标在同一次生成里打架时，先按场景取舍，而不是一律挂参考图求稳；实测同一套需求里 13 张有 2 张是图生图返修。与 §改图比重新生成高效 的分工：那条讲"局部不对就改图"，本条讲**从零出图时选哪条通道**。→ **提升层**：工具（通道选择）/ 工作流（场景分流）。触发词：白底 packshot、t2i 更干净、i2i 加乱码、通道选择、参考图取舍。
- **★图生图的负面约束不能写 `no text`，要整段枚举被禁止的产物形态：`Strictly forbidden: any text, any letters, any words, any numbers, any typography, any labels...`；中文短标题控制在 6–10 字并用「」包裹**：→ 判据：**短否定词会被当成风格提示而不是硬约束**——枚举到"字母/数字/排版/标签"这一层，模型才没有空隙可钻；而中文渲染的可靠区在短句，超过这个长度错字率上升。与 §负向约束 的分工：那条只说"要写负面词"，本条给**可执行的写法与字数边界**。→ **提升层**：模型（提示词写法）/ 可复用 Skill（模板句）。触发词：Strictly forbidden、整段枚举、no text 无效、中文短标题、「」包裹、6 到 10 字。

## r1106B · 特效按品类准入，且必须带静态与减弱动效兜底：不是每个页面都配 shader（来源：raw.githubusercontent.com/Leonxlnx/taste-skill/main/README.md 20,613B `0490293b4214`，2026-12-05 r1106B 一手 raw 实拉；逐串命中 `Shaders only on \`software\`, \`tech\` (technical hardware) and \`gaming\` pages` / `always within a four-context WebGL budget with static phone and reduced-motion fallbacks` / `Places, shops, cafes, hotels, studios, services and everyday physical products stay calm: photographs, sharp typography and flat colour`）
- **★先按品类判"该不该炫"再谈效果**：软件 / 技术硬件 / 游戏类页面才上 shader 与滚动场景；门店、餐饮、酒店、工作室、服务与日常实物类保持"真实照片 + 锐利排版 + 平色"，最多 1–2 个以照片或字体为主的记忆点。判据：把特效当行业语言，不是当装饰——给咖啡馆首页加 shader 是把技术感错配到生活品类。
- **★任何 WebGL 都要有预算与兜底**：同时存在的 WebGL 上下文设上限（原文 4 个），手机端给静态图替代，`prefers-reduced-motion` 下关动效——"炫"不能以低端机白屏或眩晕为代价。
- 与 §r1075A 设计系统六格分工：那条定"这套页面该长什么样"，本条定"动效与特效的准入与降级"。
- **提升层**：模型（品类→特效映射）/ 工作流（降级兜底检查）。

## r1107C · 一页式解释器：结论先行、每面板只答一问、步骤贴着它讲的图；改稿以面板为单位（来源：raw.githubusercontent.com/tt-a1i/archify/main/README.md 44,501B `f3594a8827c5`，2026-12-05 r1107C 一手 raw 实拉；逐串命中 `the conclusion first, then one panel per question` / `Steps sit beside the diagram they walk through and light its parts as you read` / `Ask about any panel to get a follow-up your agent can use to revise just that panel`）
- **★复杂答案不要塞进一张图**：先给结论与理由，再把内容拆成"一个面板回答一个问题"，面板内才放表/步骤/图；读者按需看，而不是被一张大图劝退。
- **★步骤与图同步**：讲第几步，就在旁边的图上点亮对应节点/路径——文字与图不是两张皮，读到哪看到哪。
- **★改稿的最小单位是面板**：用户只质疑某一块时，只重生成该面板并保留其余；整页重生成会把他没意见的部分也换掉，等于每改一次就重新验收一次。
- 与 §r1106B 布局验收分工：那条管"排版别崩"，本条管"长答案的信息架构与修订粒度"。
- **提升层**：工作流（富内容交付）/ 可复用 Skill（解释器骨架）。

## r1207C · HTML 时间线视频要“逐帧寻址暂停时间线”，不是实时播放录制：每次渲染必须逐像素一致（来源：raw.githubusercontent.com/heygen-com/hyperframes/main/skills/hyperframes/SKILL.md 8,227B `main`，2026-12-10 r1207C 一手 raw 实拉，本地缓存 `sites/r1207C/deep/hyperframes.md`；逐串命中 `renders HTML to video by seeking a paused timeline frame by frame, so every render is identical` / `No Date.now(), unseeded Math.random(), network fetches, timers or repeat: -1` / `Everything visible is a function of timeline time` / `data-start and data-duration in seconds, and shows over [start, start + duration]` / `land an end state just before its end` / `Content stays inside the 90% action-safe box, captions and key text inside 80% title-safe` / `npx hyperframes check --json` / `fix every error, weigh every warning`）

- **★渲染方式决定可复现性：按“暂停的时间线”逐帧 seek，而不是实时播放再录屏**：实时播放会受帧率、加载与机器负载影响，同一份源每次得到不同帧；暂停后逐帧求值，画面只是时间 `t` 的函数，每次渲染才可能逐像素一致。→ 判据：**要“改一个字只重渲这一段、其余不变”，就必须能按时间点确定性求值**；只能实时播放的方案不适合做可迭代的视频工程。
- **★把四类“非时间输入”全部禁掉**：`Date.now()`、未播种的 `Math.random()`、网络请求、定时器与 `repeat: -1` 都会让画面依赖时间之外的状态；原文要求 `Everything visible is a function of timeline time`。→ 判据：**渲染前先搜这五类调用**；有一个就说明这条时间线不可复现，先改成由 `t` 驱动再谈渲染。
- **★每个定时元素都要有 `data-start` 与 `data-duration`，按半开区间 `[start, start + duration)` 显示，并在结束前落好终态**：结束时刻不显示该元素，动画的最后一帧要落在结束前一帧，否则会闪回或跳变。→ 判据：**时间轴是显式数据，不是靠动画库自己猜**；剪辑点必须能在源文件里读出来，不能只存在于渲染结果里。
- **★视频总长由根节点的 `data-duration` 决定：超长被裁、提前结束保持最后一帧**：各场景不能各自决定长度。→ 判据：**先定总时长，再排场景**；否则局部改长会把后面的镜头挤掉。
- **★安全框是硬约束：内容在 90% action-safe 内，字幕与关键文字在 80% title-safe 内；安全框由预览器画，不写进成品**：→ 判据：**不同平台裁切比例不同，靠“看起来没出屏”不可靠**；按 90/80 两档留边，竖屏与横屏共用一套内容也能活。
- **★交付前先跑机器检查，再逐段截图复核；错误必须清零，警告要逐条判断**：原文流程是 `check --json` 后 `fix every error, weigh every warning`，整片再 `snapshot --review` 出 `REVIEW.md`；小改只看改动区间。→ 判据：**“能渲染”不等于“可交付”**；检查器管结构违约，截图复核管观感与遮挡，两道都过才算完。
- **★保持可编辑：定时元素写在 HTML 里、带稳定 id，文案/品牌色/可换素材做成变量，一条轨道只放一种内容**：这样用户改一个词或换一张图时，只动对应变量，不必重搭时间线。→ 判据：**产物要能被人接着改**；全是脚本动态生成、没有稳定 id 的视频，第二次修改只能整段重做。
- **与 §五步流水线分工**：五步管“生成什么”，本条管“生成后怎么保证同一份源每次渲成同一片、且能被局部修改”。→ **提升层**：工作流（确定性渲染与复核）/ 工具（时间线契约）/ 可复用 Skill（视频工程验收单）。触发词：逐帧寻址、暂停时间线、每次渲染一致、data-start/data-duration、90% action-safe、check 后 snapshot。

## r1208A · 视频工程的三本账：素材台账、组合件账、时间线编辑回执（来源：GitHub `heygen-com/hyperframes` 的 `skills/media-use/SKILL.md` 5,533B `7187521b6ddedd80bc97b1d0b5bbe86e0d37978b`、`skills/hyperframes-registry/SKILL.md` 4,761B `4c41be231c7fe4a09840c04fd53efb924d165c51`、`skills/hyperframes-cli/SKILL.md` 8,216B `c832739ad20b714e498478097851e8130ebdf897`，2026-12-10 r1208A GitHub API 逐文件实拉；逐串命中见下）

- **★素材必须先入台账，渲染阶段禁止取网**：每份媒体落地时同时写一条台账记录（id、类型、路径、元数据），解析只返回 `resolved <id> → <path>`；先列 `--candidates` 让人判断是否合用，再决定复用、吸收既有文件或采用新生成，不要先下载一堆再挑。→ 判据：**能断网重渲，才算素材已经“在项目里”**；渲染时还要访问网络，等于每次出片都依赖外部状态，换机器或原链接失效就复现不了。原文 `Media lands as a project file with a ledger record` / `renders never fetch` / `List reusable assets first with --candidates and judge the fit yourself`。→ **提升层**：工具（素材台账）/ 工作流（先候选后取用）。
- **★组合件先搜现成再手搓，安装要选“最大可用单元”，挂载要守 id 契约**：块（block）是带自己时间线的整场，组件（component）是并入当前场景的片段；先按“这一拍要做什么”检索，再取能覆盖需求的最大单元来改，不要从零写一个已经存在的效果。块用 `data-composition-src` 挂载，`data-composition-id` 必须等于块自己的 id，再给 `data-start` 与需要的 `data-duration`；组件则把标记、样式与脚本并进场景。安装项保留原有 id 前缀，变量只在挂载处用 `data-variable-values` 覆盖，避免两个实例互相踩 id。→ 判据：**复用失败多半不是“没有现成件”，而是挂载契约写错**——id 不一致就不渲染，变量写进组件内部就会把下一次复用一起改掉。原文 `Take the largest unit that fits, then edit it` / `Keep an installed item's ids prefixed as they are, so two items can't collide` / `data-composition-id matching the block's own id` / `set them for one mount with data-variable-values on its host`。→ **提升层**：工具（块/组件挂载契约）/ 工作流（先搜后改）/ 可复用 Skill（组合件复用模板）。
- **★时间线编辑先“计划”后“执行”，每次执行留回执，回退用回执而不是手改**：移动/裁剪/切分/复制/删除先跑 `--plan --json` 预演，确认后同参数再执行；每次执行输出 `receipt`，保存它，回退时 `undo receipt.json`。会与邻居重叠、或结束点超过所属组合时长的编辑应被拒绝；没有任何编辑命令会改根 `data-duration`，要先手动加长根时长再排。→ 判据：**没有回执的批量时间线编辑不可回退**——“我记得刚才移到 9 秒”不是状态，回执才是；先计划再执行还能把“差一帧”的重叠在写入前挡住。原文 `--plan --json previews one edit; run it again without --plan` / `Each run prints a receipt; save it and timeline undo receipt.json reverts it` / `An edit is refused when the clip would overlap a neighbour ... or end past its composition` / `No command changes data-duration`。→ **提升层**：工具（计划/回执/撤销链）/ 工作流（批量编辑闸门）。

## r1241B-1 · 视频不是放大网页：把 Web 设计系统「反转」成镜头设计系统（frame.md）（来源：GitHub `heygen-com/hyperframes` README（SHA `743ac5d03639`），2026-12-11 r1241B 一手实拉；逐串命中 `frame.md is the missing translation layer` / `rewritten so an AI agent can compose a promo video without guessing at scale or reaching for web chrome` / `Atoms stay sacred. Composition stays free. Numbers come from the script.`）

- **★同一套品牌 token 不能原样搬进画面**：网页是「近看 + 可滚动 + 有浏览器外壳」，视频是「远看 + 固定画幅 + 无外壳」。必须按镜头重写——字号按观看距离放大、留白按画幅重排、删掉导航/按钮/滚动条这类 web chrome——但**色/字/圆角/图标这些原子不改**。→ 判据：**把 landing page 的排版直接塞进 16:9，字一定偏小、边距一定偏窄、观众第一眼读不到主信息**。
- **三条边界写死**：原子神圣（不即兴换色换字）／构图自由（版式可大胆）／**画面里的数字必须来自脚本或文案**，不许模型估。→ 判据：**数字靠猜等于整条片子返工**；脚本先定「说什么数」，画面只负责怎么呈现。
- **产出是一份 DESIGN.md 超集**：设计、视频、PPT 共用同一份 token 与规则，交接时不再各写一套。→ 判据：**每次做视频都重新问一遍品牌色，说明这份文件不存在**。
- **提升层**：工作流（设计→视频交接）/ 可复用 Skill（frame.md 模板）。触发词：frame.md、镜头设计系统、web chrome、atoms stay sacred、numbers come from the script、远看可读。

## r1241C-1 · 风格是「已验证模板」不是形容词：借结构语法，不借创作者身份（来源：GitHub `heygen-com/hyperframes` `skills/style-sampling/SKILL.md`（SHA `3da521aa6904`），2026-12-11 r1241C 一手实拉；逐串命中 `A good episode is one the series' own viewers would take for the next upload` / `Never use a creator's face, voice, footage, logo or show name` / `its structure, pacing, look, graphics and sound, on a new topic, in the person's voice`）

- **★"做成 Vox 那种感觉"要落成模板，不落成形容词**：模板固定的是结构、节奏、画面语法、图形与声音；换成新选题、使用者自己的声音（有主持人时用自己的脸）。→ 判据：**只给风格形容词，模型每次自由发挥，系列感必然散**；给模板，才有"下一条像同一个系列"的可比性。
- **★身份边界写死**：绝不使用原创作者的脸、声音、素材、logo、节目名；可以致谢灵感来源，但成片与对外说明里都不出现其身份。→ 判据：**借语法可以，借人不行**——这条不写进技能，复刻就会滑向仿冒。
- **人只带两样**：声音（出镜类再加脸）；其余由模板与选题决定。
- **超出模板库的风格**：一句话说明没有对应模板，随后只给两条合法路线（逐帧重建后换内容 / 借其语法做新片），并要求先提供一条样片；不凭风格名字硬做。
- **提升层**：工作流（风格化生产）/ 可复用 Skill（风格模板选择表）。触发词：style template、风格模板、series grammar、never use creator's face、voice and face、风格不是形容词。

## r1252C-1 · 视频提示词的三层结构：锁定的层用"冗长复制"保一致，只有单镜层允许变（来源：腾讯云开发者社区《上篇我说把创作流程写成 Skill，这篇把它拆开给你看》`https://cloud.tencent.cn/developer/article/2718070?policyId=1003`（2026-07-29），2026-12-12 r1252C 本轮实拉；逐串命中 `templates/shot-template.md` / `角色锁定描述块` / `服装、材质、LED屏幕、配色、标志性物件，全部锁死` / `复制粘贴就能保证一致` / `三层结构：第一层锁角色和场景（不变的），第二层锁氛围和画质（一场戏不变的），第三层写这一镜的具体内容（唯一变化的部分）`）

- **★提示词要按"变化频率"分三层，不是按"内容丰富度"堆**：一层锁角色与场景（整片不变）、二层锁氛围与画质（一场戏不变）、三层只写这一镜的动作与运镜（唯一会变的）。→ 判据：**把不变的层和会变的层混在一段散文里，模型每次都重新理解一遍，一致性必然漂**；分层后每次只改第三层，前两层是常量。
- **★已锁定的层必须"整块重复"，不要抽成变量**：角色外观块在六个片段里原封不动出现六次，模板文件里单设"角色锁定描述块"区域，服装/材质/配色/标志性物件全部写死。→ 判据：**"抽成变量再引用"是给维护者的便利，不是给模型的一致性**——模型看不到你的变量表；**重复的完整文本才是锁**，代价是篇幅，收益是同一角色跨镜不换脸。
- **★模板文件承担"交作业格式"，不承担内容自由**：`shot-template.md` 固定输出槽位（镜号/基础设定/场景/声音/风格核心/视觉基调/色彩影调/动作），Agent 只填槽不重排。→ 判据：**格式漂移和内容漂移一样致命**；把格式写进模板文件，比在提示词里反复叮嘱"记得按格式"稳。
- **★跨镜一致性的验收单位是"同一实体在不同片段是否逐字一致"，不是"整体像不像"**：拿两个片段的角色块做逐字比对，不一致即视为失败。→ 判据：**"看起来是一个角色"容易被姿势与光线的相似骗过**；逐字比对是可复算的判据。
- 与既有"一句一镜"的分工：那条管镜头写法（一行一镜、先写后拍）；本条管**提示词的常量/变量分层与锁定块的复制式一致**，重叠约 25%，独有增量 >70%。
- 提升层：工作流（分镜提示词生产）/ 可复用 Skill（shot-template 三层模板）。触发词：角色锁定块、三层结构、锁定层复制、shot-template、跨镜一致、逐字比对、常量与变量分层。

## r1253B-1 · 先选图型再动手：十类图各有必填字段，缺字段就换图型而不是硬画（来源：GitHub `tt-a1i/archify` README（SHA `2e70f4b742ad`，2026-12-12 r1253B 经 GitHub MCP 实拉；逐串命中 `10 diagram types` / `Include in your prompt` / `fails closed when authored owners, region placement, private database scope, or named crossings are missing` / `Architecture is not a general-purpose drawing editor or a Mermaid theme`））

- **★先判"这张图要回答什么问题"，再选十类中的一类**：架构（组件/服务/存储/边界）、工作流（参与者/顺序/分支/异常）、时序（调用者/被调者/返回/时序）、数据流（来源/变换/存储/边界）、生命周期（状态/事件/重试/取消）、ERD（表/列/键/基数）、类图（类型/成员/继承/依赖）、树（根/层级/分支内容）、时间线（带时区的时间戳/事件/泳道/是实测还是示意）、瀑布（跨度/起止/嵌套/是否实测）。→ 判据：**选错图型比画得丑更致命**——用时序图讲状态机，读者永远看不到重试与终态。
- **★每类图有自己的"必填字段"，写 prompt 时就要给全**：不给齐字段就画，agent 只能编。→ 判据：**"画个流程图"不是需求**；需求是"参与者有谁、主路径怎么走、分支卡在哪、异常怎么收"。
- **★可选档案缺项必须 fail closed，不许默认脑补**：架构图的 `deployment-ownership` 档案，缺 owner、区域位置、私有库范围或具名跨域关系时直接判不成立，不隐式补。→ 判据：**"没写就按默认"是幻觉的入口**；宁可拒绝出图，也不要产出一张看起来完整但 ownership 全是猜的架构图。
- **★图型不是装饰风格**：原文明确它不是通用绘图编辑器、也不是 Mermaid 主题。→ 判据：**换主题解决不了"图讲不清"**；讲不清是图型选错或字段缺失。
- **★拿不准就先问"哪类图"**：用一张按场景描述的选型表（"一个 API 请求带 Redis 缓存未命中"→ 时序；"Kafka topic/消费组/重放/DLQ"→ 数据流或生命周期），把选择变成可复述的一句话，而不是让 agent 猜。→ 判据：**能一句话说清场景，就能定位图型**。
- 与既有"反 AI 味设计基线"的分工：那条管**画面像不像模板**；本条管**结构选型与字段完备**，重叠约 25%，独有增量 >70%。
- 提升层：工具（图型选择矩阵）/ 工作流（画前选型）/ 可复用 Skill（每类图必填字段清单）。触发词：diagram type、图型选择、必填字段、fail closed、deployment-ownership、选错图型。

## r1253B-2 · 交付承诺前置门：说"动效片"却 80% 静帧，渲染前就该被拦（来源：GitHub `OpenMontageInc/OpenMontage` README（SHA `add26aa3313c`，2026-12-12 r1253B 经 GitHub MCP 实拉；逐串命中 `blocks render if the delivery promise is violated (e.g. "motion-led" video with 80% still images)` / `slideshow risk score is critical` / `6-dimension analysis (repetition, decorative visuals, weak motion, shot intent, typography overreliance, unsupported cinematic claims)` / `prevents "animated PowerPoint" outputs` / `render_runtime` / `Silent swaps between runtimes are a governance violation`））

- **★把"交付承诺"写成可被机器判的句子，再拿片子去对**：承诺"动效主导"，就用"静帧占比"去量；承诺"真人素材"，就用"素材来源"去核；承诺"有解说"，就用"音轨是否存在语音"去验。→ 判据：**承诺不落成可测量指标，等于没承诺**；成片与承诺不符时，最该拦的地方是渲染前，不是交付后。
- **★幻灯片风险六维打分，任一维崩到临界就不许出片**：① 画面重复度；② 装饰性画面占比；③ 运动强度；④ 镜头意图（每个镜头是否在叙事里承担作用）；⑤ 字体依赖（靠大字撑场面）；⑥ 未被支撑的电影感宣称。→ 判据：**"PPT 加转场"是最常见的伪视频**；六维里"弱运动 + 字体依赖"同时高，基本就是幻灯片。
- **★渲染器在提案阶段就锁定，之后不许静默换**：选 Remotion 还是 HTML/GSAP 渲染，在 proposal 时写进 `render_runtime` 并由后续决策锁死；中途悄悄换引擎记为治理违规。→ 判据：**换引擎会换掉整片的运动语法**；不记录切换，等于把返工原因藏起来。
- **★门禁要拦在"浪费 GPU 之前"**：原文的 pre-compose validation 拦三件事——承诺被违背、幻灯片风险 critical、渲染器族缺失。→ 判据：**渲染后再发现"这片像 PPT"，成本已经付完了**；前置门是省钱手段，不是审美偏好。
- **★自检失败就不呈现**：成片必须先过自检（参数校验、抽帧查黑帧与坏叠层、音频电平查静音与削波、字幕存在性），失败则不出现在用户面前。→ 判据：**"生成了文件"不等于"可以交付"**；把未过检的片子交出去，等于让用户替你发现黑帧。
- 与既有"生成→自动评分→未达标迭代"的分工：那条管**单张图/单条片的质量回路**；本条管**整片交付承诺与前置门**，重叠约 30%，独有增量 >65%。
- 提升层：工作流（前置门与承诺量化）/ 可复用 Skill（六维幻灯片风险表）。触发词：delivery promise、slideshow risk、animated PowerPoint、pre-compose gate、render_runtime 锁定、自检失败不呈现。

## r1255C-1 · 界面/页面设计先"锚定真实参考"再动手：每个取值都要能指出来源，先克隆到度量对齐再做属于自己的那一下（来源：GitHub `ethanplusai/designtaste`·`README.md`（SHA `89385c66eecc1e2bfdf81b709cd147af37a2008f`，2026-12-12 r1255C 经 GitHub MCP 实拉；逐串命中 `Your agent designs from real inspiration, not from its own defaults` / `Every design decision comes from a real reference` / `If the agent can't point to the site a value came from, it doesn't use it` / `It picks one site as the anchor for the whole system, names any pieces it borrows from others, and shows you the moodboard before it builds` / `reads its actual fonts, type scale, colors, spacing, buttons and section layout. These are exact values, not impressions` / `rebuilds the anchor with your content, then measures its build against the original and fixes the gaps until the two match` / `one moment that only your site has` / `A BRAND.md ... record every rule and where it came from` / `borrows design systems, not content`））

- **★形容词只会把设计拉回"均值"：说"现代/简洁/高级"等于让模型回到它见过的平均站点**。改法：先检索同类真实站点，选**一个**作为整套系统的锚，凡是借来的碎片逐一点名，动工前先给 moodboard。→ 判据：**说不出参考站，就不许决定配色、字体与圆角**；参考不是灵感板贴图，而是取值的出处。→ **提升层**：工作流（参考锚定）/ 可复用 Skill（锚点选择清单）。
- **★每个取值都要能指出来源**：亮/暗、字体、字号阶梯、颜色、间距、圆角、按钮、图像、分栏，逐项说明取自哪个站；指不出来就不用。→ 判据：**把"我觉得好看"换成"这里是它的出处"**；一份设计说明里，凡是无法回溯的取值都应删掉重选。→ **提升层**：模型（设计判断）/ 可复用 Skill（取值-出处对照表）。触发词：每个决策有出处、指不出来就不用、设计来源、参考锚点。
- **★从锚点抓"真实值"，不是凭截图印象**：用浏览器打开锚点，读它实际的字体、字号阶梯、颜色、间距、按钮与分栏结构，拿到的是精确值。→ 判据：**没有 computed values 就没有克隆依据**；"看着像 16px"不算数，量出来才算。→ **提升层**：工具（样式抽取脚本）/ 工作流（先量后画）。
- **★先克隆到"度量对齐"，再改成本产品的东西**：用自己的内容重建锚点，再拿成稿与原站逐项度量、修差距直到匹配；之后才做"只有你这个站才有的一个时刻"（产品故事、自有影像、独有交互）。→ 判据：**先接近再偏离**；跳过克隆直接"创新"，通常只是绕回模型均值。→ **提升层**：工作流（克隆-度量-偏离三步）/ 可复用 Skill（度量清单）。触发词：clone then make it yours、度量对齐、差距修补、只有一个的时刻。
- **★把规则与出处写进 BRAND.md，并随产物发布（/brand）**：每条规则记录"是什么 + 来自哪里"，后续改动照同一份规范；**借设计系统不借内容**——不抄 logo、文案、照片、未授权字体。→ 判据：**没有书面规范，第二次改版就要重新猜一遍**；规范里没有出处的条目，视为待核实。→ **提升层**：可复用 Skill（品牌规范模板）/ 工作流（跨版本一致性）。
- **与既有视觉条的分工**：`r1069B` 管"图型选择、单文件 HTML+SVG、品牌 token 一次接入"；本条管**网页/界面从真实参考取值、克隆度量与 BRAND.md 溯源**，重叠约 40%，独有增量 >55%。


## r1278B-1 · 跨媒体复用设计系统要「按镜头重写」：同一套 token，网页那份不能直接搬上画面（来源：GitHub `heygen-com/hyperframes`·`README.md`，SHA `a2b8272917380c3b8e5346b60c59094bf5bb1156`，2026-12-12 r1278B 经 GitHub contents API 实拉；逐串命中 `Every brand has a design.md. None of them were written for a camera.` / `it takes your web-context design spec and inverts it for the frame — the same tokens, the same rules, but rewritten so an AI agent can compose a promo video without guessing at scale or reaching for web chrome` / `The output is a DESIGN.md superset your whole toolchain can read. Atoms stay sacred. Composition stays free. Numbers come from the script.`）
- **网页设计规范不等于画面规范**：品牌都有一份为屏幕写的 `design.md`，但没人照着镜头尺度写过——同一套色板与字体，搬到画面就会被模型按像素瞎猜字号。
- **做法是「反转」不是「复制」**：保留 token 与规则，重写成面向画帧的版本；产物是原规范的**超集**，整条工具链（网页、视频、幻灯片）都能读同一份。
- **三条不变式**：原子不变（logo、色值、字体这类最小单元不许改）；构图自由（版式可以随镜头重排）；**数字来自脚本**——画面上的数据、标题、时长从文案/脚本取，不许模型顺手编。
- **要主动防的退化**：一是在视频里沿用网页 chrome（导航条、按钮、阴影层级），二是按屏幕上的绝对字号直接套到 1080p/竖屏。判据：拿到一份 brand spec，先问「这套值在镜头上等价于多少」，答不出就还没做完转换。
- **落地**：做视频/幻灯片前先产出镜头版规范（`DESIGN.md` 超集：原子 / 构图规则 / 数值来源三节）；生成后逐项核对——色值、字体、字号是否来自规范，画面数字是否都能在脚本里找到出处。
- **提升层**：工作流（跨媒体规范转换）/ 可复用 Skill（镜头版规范模板）。
- **触发词**：frame.md、design.md 反转、面向镜头、atoms stay sacred、composition stays free、numbers come from the script、别搬 web chrome。

## r1282A-2 · 图表要"先读源再画"，交付成可追问的交互页：结论挂在图上，不另写一段话（来源：GitHub `tt-a1i/archify`·`README.md`，SHA 前缀 `7bdbddd83096`（contents API 返回前 12 位），42,910 字符，2026-12-13 r1282A 经 GitHub contents API 实拉；逐串命中 `Turn anything you want to understand, plan, or share into an interactive visual.` / `10 diagram types · One-page answers in 4 styles · Architecture Diagnosis · Story walkthroughs with 1080p video · PR/MR walkthroughs` / `ask your agent to read a repository for a source-backed architecture diagram` / `Then continue: “Add authentication”, “Highlight the cache-miss path”, or “Switch to the light theme”.` / `No repository is required: start with a description`）

- **★"有源"图表：先读仓库/PR/配置，再落图**（`source-backed architecture diagram`）。→ 判据：**每个节点、每条边都要能指回一个文件、一个路由或一张表**；指不回去的节点就是模型脑补，宁可留空并标注未核实。
- **★产物是交互式 HTML，不是一次性 PNG**：用户可以在同一份图上继续"加认证""高亮 cache-miss 路径""切浅色主题"。→ 判据：**一次生成后就改不动的图，等于把返工推给用户**；图形要能增量修改，而不是重画。
- **★按目的选形态，别一张图打天下**：10 类图表解结构、一页答案 4 种版式做速答、架构诊断做评审、带 1080p 视频的走查讲故事。→ 判据：**给人讲解用走查，给团队评审用诊断，给上级速答用一页**；形态选错，信息量再足也没人看完。
- **★无源也能起手，但必须标明是"描述驱动"**：仓库不是必需，从一句描述开始也可以——这类图要标"据描述生成"，不许冒充实测架构。
- 与既有条分工：既有条管图型选择、单文件 HTML/SVG 与品牌 token；本条管**读源再画、交互追问式交付、形态与目的匹配**，重叠约 45%，独有增量 >50%。
- 提升层：工作流（读源→画→追问）/ 工具（交互式 HTML 产物）。触发词：source-backed diagram、读仓库再画、可追问的图、cache-miss 路径高亮、架构诊断、PR 走查视频、描述驱动要标注。

## r1295A-3 · 样式先"给人看样"再拍板：主题＝色板+字对+身份，没有就现造一套再展示（来源：GitHub `anthropics/skills`·`skills/theme-factory/SKILL.md`（SHA 90dfceaf2ecdc191a4dcfb0069768a9560638998），2026-12-13 r1295A 经 GitHub contents API 实拉；逐串命中 `Show the theme showcase` / `Wait for selection` / `Get explicit confirmation about the chosen theme` / `A cohesive color palette with hex codes` / `Complementary font pairings for headers and body text` / `A distinct visual identity suitable for different contexts and audiences` / `create a custom theme` / `show it for review and verification` / `Ensure proper contrast and readability`；全库 `theme-showcase` 0 / `font pairing` 0 / `Ocean Depths` 0）

- **★主题不是"调色"，是三件套**：一组带**十六进制**的成对配色 + 标题/正文的**字体配对** + 一句"它适合什么场合什么人"的**视觉身份**。→ 判据：**只给一组颜色 = 半套主题**，换台设备或换个人接手就散。
- **★先出样、再等明确确认、最后才应用**：把全部候选做成一张总览（原作用 `theme-showcase.pdf`）原样展示，问"要哪套"，**拿到明确选择后**再往产物上落。→ 判据：**不许替用户"选一套看着不错的"**；样式一旦落到几十页上，改回来是重做。
- **★候选要有名字、有语汇，不是 A/B/C**：原作十套都命名（如 Ocean Depths / Modern Minimalist / Tech Innovation / Midnight Galaxy），名字让人能记住并复述。→ 判据：**叫"方案一"的东西，用户没法在下周改版时说清要哪套**。
- **★没有合适的不硬套，现造一套但走同样的流程**：按输入生成新主题，也要先命名、先展示、等确认，再应用；应用时**每页同色同字**，并检查对比度与可读性。→ 判据：**自造主题不展示，等于偷偷换了规范**；跨页不一致比主题不好看更致命。
- **★应用判据是"一致性 + 可读性"两条**：全篇颜色/字体来自同一份主题文件；正文与背景对比度够，别为风格牺牲可读。→ 判据：**翻十页发现两种主色，就是主题没落地**。
- 与既有条分工：`r1255C` 管"从真实站点取值、克隆度量、BRAND.md 溯源"；本条管**样式候选的展示-确认交互与主题三件套定义**，重叠约 40%，独有增量 >55%。
- **提升层**：工作流（选样式的人机确认环）/ 可复用 Skill（主题文件模板：命名 + hex 色板 + 字对 + 适用场合）。触发词：theme-showcase、先看样再选、主题三件套、font pairing、自造主题也要先展示、跨页一致性。

## r1295B-1 · 品牌规范要落成"可执行的门槛"：命名色板、按字号切字族、非文字形状循环强调色、字体回退（来源：GitHub `anthropics/skills`·`skills/brand-guidelines/SKILL.md`（SHA 47c72c607bdb5dd81bdea5de2b5e4f3992a5fd59），2026-12-13 r1295B 经 GitHub contents API 实拉；逐串命中 `Primary text and dark backgrounds` / `Subtle backgrounds` / `Primary accent` / `Secondary accent` / `Tertiary accent` / `Applies Poppins font to headings (24pt and larger)` / `Automatically falls back to Arial/Georgia if custom fonts unavailable` / `Non-text shapes use accent colors` / `Cycles through orange, blue, and green accents` / `Uses RGB color values for precise brand matching`；全库 `#141413` 0 / `poppins` 0）

- **★品牌色要分"主色 / 强调色"两层并逐个命名**：深色（正文与深底）、浅色（浅底与反白）、中灰（次级元素）、浅灰（微弱底）；强调色三个（主 / 次 / 三级）各自有用途层级。→ 判据：**只有一堆色值没有角色，落到页面就会乱用**；角色比色号更重要。
- **★字号是字族的开关，不是装饰**：标题 ≥24pt 用标题字族，正文用正文字族，两个层级不混用。→ 判据：**"标题用粗、正文用细"是同一个字族的偷懒做法**；品牌是两套字族的分工。
- **★非文字形状才用强调色，且按主→次→三级循环**：图形/图标/分割线这类上色，按序轮转保持"同一品牌、不同层次"。→ 判据：**正文也用强调色 = 强调失效**；强调色只给非文字元素。
- **★字体必须写回退链**：自定义字体仅在装了才生效，缺失时回退到系统等价字族（标题→Arial，正文→Georgia），保证任何机器上都能读。→ 判据：**没写回退的品牌稿，换台电脑就变成宋体乱版**。
- **★色值用精确值不用感觉**：能拿到 hex/RGB 就照抄，不"凭印象调个接近的"。→ 判据：**品牌交付里出现"差不多这个橙"，就是走样开始**。
- **提升层**：工具（令牌落地写法）/ 工作流（字号门槛与强调色轮转规则）/ 可复用 Skill（品牌令牌四层表）。触发词：brand tokens、主色强调色分层、24pt 切字族、非文字形状循环、字体回退链、精确色值。

## r1295B-3 · 动图先定"平台规格"再动画：尺寸/帧率/色数/时长四条硬约束，平滑靠缓动不靠线性（来源：GitHub `anthropics/skills`·`skills/slack-gif-creator/SKILL.md`（SHA 16660d8ceb77af47986bba1c9176c2ff3f287a91），2026-12-13 r1295B 经 GitHub contents API 实拉；逐串命中 `Emoji GIFs: 128x128 (recommended)` / `Message GIFs: 480x480` / `FPS: 10-30 (lower is smaller file size)` / `Colors: 48-128 (fewer = smaller file size)` / `Duration: Keep under 3 seconds for emoji GIFs` / `Always set `width=2` or higher for outlines and lines` / `Don't use: Emoji fonts (unreliable across platforms)` / `easing='ease_out'` / `Only when asked to make the file size smaller`；全库 `gifbuilder` 0 / `num_colors` 0 / `128x128` 1）

- **★开工前先问"发到哪里"，规格由平台定**：表情动图 128×128、消息动图 480×480；帧率 10–30（低=文件小）；色调 48–128（少=文件小）；表情动图时长 <3 秒。→ 判据：**先做动画再压体积，等于返工**；规格是输入不是输出。
- **★线条一律 ≥2px**：1px 细线在缩放与压缩后发虚、显廉价。→ 判据：**"看起来糙"多数是线太细，不是审美问题**。
- **★不用 emoji 字体画图**：跨平台渲染不可靠，宁可几何图元拼。→ 判据：**依赖系统 emoji 字体的动图，换台机器就变形**。
- **★运动质量靠缓动函数，不靠调帧率**：`linear` 最生硬；入场用 `ease_out`（快出慢停）、下落用 `ease_in`（加速）、回弹用 `bounce_out`、过冲用 `back_out`；心跳=两次快脉冲再停顿，抖动=正弦偏移加点随机。→ 判据：**帧率补不出来的手感，缓动曲线一换就有**。
- **★压体积只按需做，且有优先级**：先删重复帧 → 降帧率 → 减色数 → 缩尺寸，四次以内够用；非必要不主动压。→ 判据：**没人要求时先压体积，是拿画质换一个没人提的指标**。
- 与既有条分工：`r1253B-2` 管整片交付承诺门；本条管**动图/短循环的规格与技术参数**，重叠约 30%，独有增量 >65%。
- **提升层**：工具（GIF 构建与校验）/ 工作流（规格先行、按需压缩）/ 可复用 Skill（四条硬约束表 + 缓动选型）。触发词：128x128、480x480、fps 10-30、num_colors、3 seconds、width≥2、ease_out、bounce_out、remove_duplicates。
## r1298B · 说明片结构权重脊柱 / 素材矿单主线 / 技法地板 / 推镜契约（4 点，正文在 references/knowledge-base.md）
## r1298C · 分镜连续性三判据 / 镜头清单九字段 / 发音稿与打轴 / 逐句审批与音轨自检（4 点，正文在 references/knowledge-base.md）
## r1299B · 图当规格三铁律 / 像素修正阶梯 / 追问闸门 / 横幅四条硬约束（4 点，正文在 references/knowledge-base.md）
- **r1609C-4** Demolab research-visuals 配图选型：纯文字0图/文字为主0–2/其他2–4族；表格用原生 Markdown/HTML 绝不 PNG，图表/精确数据/流程用内联 HTML/SVG 2x 截图（禁 matplotlib），生图只做无字透明抠图或参考草图、HTML 负责全部标签，交付前逐张打开验字/箭头/刻度/单位（来源：google-gemini/demolab `skills/research-visuals/SKILL.md` 1,214字符，2026-12-25 r1609-C 实拉；逐串命中 `never a PNG` / `force-device-scale-factor=2` / `text-free transparent` / `Open every final PNG`）→ 全文见 `references/knowledge-base.md` §r1609C-4；本行仅留路由。
