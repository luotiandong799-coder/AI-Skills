# wb-ppt-production · 知识库

来源：GitHub `yb2460/harness-anything`（WPS/README.md、WPS/PPT制作/WPS-PPT自动化制作-完整工作流.md、WPS/ppt-engine/README.md），2026-12-06 实拉。以下只保留可迁移的骨架与判据；repo 内 16 套院校页是**实例**，配色与文案不可照搬。§11 另含 2026-12-08 实拉的 PPTAgent / CyberPPT 等 5 个仓库的出稿流程证据。

## 1. 为什么三文件分离

| 混在一起 | 分离后 |
|---|---|
| 图表、数据、绘图互相 import，改一处全崩 | 图表可单独重跑，PPT 构建不受影响 |
| 换机构要重写全部代码 | 改颜色常量 + 改 slides 数据即可 |
| 调色要在几百行里翻 | 只改顶部 3 个 HEX 常量 |

## 2. 母版提取

```python
import zipfile, os
with zipfile.ZipFile(pptx_path) as z:
    for n in z.namelist():
        if 'media' in n and n.endswith('.png'):
            z.extract(n, out_dir)   # 取最大的一张，重命名为 template_bg.png
```

判据：母版是**图片底**，不是重建版式；所有内容页 `Background.Fill.UserPicture(bg)`，元素只画在安全区内。

## 3. 元素 JSON 契约

```json
{"type":"text","x":545,"y":92,"w":385,"h":26,"text":"...","fs":20,
 "color":"#333333","bold":false,"align":1,"font":"Microsoft YaHei","line_spacing":1.3}
{"type":"image","x":30,"y":92,"w":490,"h":230,"file":"images/chart_rank.png"}
{"type":"shape","shape":"rect","x":0,"y":0,"w":960,"h":5,"color":"#8C1515"}
{"type":"table","x":30,"y":92,"w":440,"h":270,"rows":9,"cols":2,
 "header_color":"#8C1515","th_fs":13,"td_fs":14,
 "data":[["列1","列2"],["值1","值2"]]}
{"type":"card_list_wide","start_y":90,"item_h":52,
 "items":[{"num":"01","title":"板块","sub":"说明"}]}
{"type":"num_big","x":80,"y":355,"w":180,"h":65,"num":"8,180","label":"英亩","color":"#8C1515","fs":34}
{"type":"tagline_bar","text":"总结 · 关键数据"}
```

判据：**每个 type 的参数就是版式契约**；数据里出现未注册 type 时静默跳过是隐患，构建时应收集未知 type 并报出。

## 4. 颜色与坐标转换

```python
def h2b(h):
    h = h.lstrip('#'); r,g,b = int(h[0:2],16), int(h[2:4],16), int(h[4:6],16)
    return (b << 16) | (g << 8) | r      # COM 用 BGR
```

坑：若上游已把颜色转成整数，再进 `h2b` 会报 `'int' object has no attribute 'lstrip'`；颜色在数据层始终存 HEX 字符串。

## 5. 图表脚本骨架

```python
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams['font.sans-serif'] = ['SimHei','Microsoft YaHei']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['savefig.dpi'] = 250
plt.rcParams['savefig.transparent'] = True
fig, ax = plt.subplots(figsize=(7,3)); fig.patch.set_alpha(0)
```

| 图表 | figsize | 建议落位 w×h (pt) |
|---|---|---|
| 四列数字卡 | (10, 2.2) | 800×176 |
| 单柱状 | (7, 3) | 490×210 |
| 横向柱 | (7, 3.2) | 490×260 |
| 六列宽图 | (10, 3) | 840×250 |

铁律：透明底；标题/轴标签/数值全 `#333333`；不用白字（白底看不见）、不用 `#888`（投影对比不足）；品牌色只填色块；`bbox_inches='tight'` 防留白。

## 6. 页面配方（9–15 页）

1. 封面：顶/底品牌条 + 标题 + 英文副题 + 关键数字卡 + 校训/地点。
2. 目录：编号圆列表 6–8 项，`items × item_h < 500 - start_y`。
3. 内容页：左图右文（图 30–50% 宽，右文每行一个文本框，行距 34–36）。
4. 数据页：表格或图表 + 一句结论底条。
5. 总结页：2×3 卡片，每卡一句标题 + 2–3 行说明，顶部 4pt 彩线，无灰底。
6. 致谢：校训原文 + 中文译 + 数据来源。

## 7. 表格实现（绕开 AddTable 边框）

用矩形拼接：表头一整行品牌色 + 白字；数据行奇数白底、偶数浅色底；每格一个 Textbox，行高 ≥28，列宽 = w/cols。**不要依赖 `AddTable` 的边框 API**（部分 WPS 版本不稳定）。

关于换行：工作流原文用 `WordWrap=False` 保证单行；引擎 README 记录"`WordWrap=False` 与居中/右对齐同用会让文字跑出页面，引擎恒设 True"。**采用后者**：默认 `WordWrap=True`，靠控制字数与列宽防换行；仅左对齐短标签可关。

## 8. 报错对照

| 现象 | 原因 | 处理 |
|---|---|---|
| `Quit` AttributeError | WPS COM 退出信号 | try/except 忽略 |
| 图片不显示 | 相对路径 | `os.path.join(OUT, file)` 绝对化 |
| 中文方块 | 缺字体 | 固定微软雅黑 / SimHei |
| PPTX 0KB | WPS 进程占用锁 | 构建前 taskkill wps/wpp |
| 数字压标签 | 未用 40/10/50 三段式 | 用 `num_big` |
| 表格文字遮挡 | 换行或行高不足 | 缩写、拆页、行高≥28 |
| 文字跑出页面 | `WordWrap=False` + 居中/右对齐 | 改 True + 限字数 |

## 9. 验收清单

- [ ] 母版 16:9，内容页背景已铺
- [ ] 每页标题 y=14、内容 y≥90、底条 y=498、全部元素 y+h≤518
- [ ] 每页 ≤80 中文字、≥2 种视觉元素
- [ ] 表格 ≤10 行 ≤3 列、无换行遮挡
- [ ] 图表透明底、黑字、DPI≥250、品牌色只做填充
- [ ] PPTX 与 PDF 页数一致、无 0KB
- [ ] 数据有来源，待核实项已标注

## 10. 提升层

- **工具**：WPS/Office COM 自动化（`KWPP.Application`）、matplotlib 透明图表、矩形拼表格。
- **工作流**：出稿七步（任务单→结论式大纲→页面 brief→逐页生成→同页样片→逐页视觉审查）+ 三文件分离 + 五步工序 + 坐标网格，把"设计"变成可复用版式、把"内容"变成数据。
- **模型**：视觉审查闭环——渲染成图 → 多模态模型逐页对照 → 当页改。QA 从"看全片"前移到"看单页"，这是省钱的关键动作。
- **可复用 Skill**：本文件与 SKILL.md；下一项目只换 `template_bg.png`、品牌色常量与 slides 数据。

## 11. 出稿流程的证据（2026-12-08 核验）

结论：原六步（抖音图文）骨架成立——内容先于生成、修改点前移；但有一处该删、一处该改法、一处该补。

| 原步骤 | 判定 | 证据 / 理由 |
|---|---|---|
| ① 任务单（受众/时长/带走什么） | 留，杠杆最高 | 所有能打的方案第一步都在定"每页要干什么"：PPTAgent 先抽参考稿的 slide-level functional type 与 content schema，再落到大纲 |
| ② 读资料出大纲 | 留，加一条"先回报读了什么" | PPTAgent 两阶段即 analyze reference decks → draft outline；DeepPresenter 版本另加 Deep Research 与 MinerU/search 取材 |
| ③ 先写演讲逐字稿 | 删或降级为备注 | PPTAgent、CyberPPT 两条流水线都没有这一步；先写逐字稿会把页面做成讲稿截图，与本文件 §六"每页 ≤80 中文字"直接冲突 |
| ④ 拆逐页设计稿 | 留，核心 | CyberPPT 原文：AI 注意力会分散，一旦发现它"一次性把全部还原"，立即叫停并要求"严格按 Skill 逐页还原"，否则只出骨架图 |
| ⑤ 每风格各做 1–3 页样片 | 改法 | 不同页做不同风格无法比较。CyberPPT 做法：8 张固定 16:9 风格样张先选，选完锁色板/网格/字号层级，省掉样片生成 |
| ⑥ 首版到预期 80% | 当经验值，不当标准 | CyberPPT 作者的对应说法是"AI 搞定 90%，剩下 10% 自己收（换行、字号、小图标、曲线）"，并建议别追 100% 还原 |
| （新增）逐页视觉审查 | 加，最关键 | PPTAgent 每页渲染成图交多模态模型审再改（环境反馈优于模型自评）；CyberPPT 有 Render QA / Strict QA / Container Overflow 等门禁 |

**可参考的仓库（星数为 2026-12-08 实查）**

| 仓库 | 星 | 可搬的东西 |
|---|---|---|
| `icip-cas/PPTAgent` | 5.3k | 两阶段流程 + 逐页编辑动作 + 视觉审查；PPTEval 三维评估（Content / Design / Coherence） |
| `crazyykhllc-bit/CyberPPT` | 2.0k | 强制三阶段（资料→风格/蓝图→逐页还原）、证据表→SCR 故事线→逐页蓝图、十几道门禁 |
| `hugohe3/ppt-master` | 83k | 文档/主题→原生 PPTX（形状、图表、动画），支持自带 .pptx 模板 |
| `op7418/guizang-ppt-skill` | 31k | 杂志风 / 瑞士风 HTML 幻灯片，适合投屏讲 |
| `GordenSun/GordenPPTSkill` | 4.4k | 17 套中文 PPTX 模板 + 只改文字的非破坏性编辑 |

边界：这些是给 Claude Code / Codex 一类编程 Agent 的 SKILL，不是开箱网页工具。**流程可搬，工具链不必搬**——本项目仍走 WPS COM 三文件路线，只把"任务单 / 结论式大纲 / 页面 brief / 逐页审查"四件事嫁接进来。
