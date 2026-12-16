---
date: 2026-12-06
type: 学习留痕
topic: Harness Anything · WPS PPT 自动化制作体系
source: GitHub yb2460/harness-anything（MIT，commit e1924f8）
landed: media/wb-ppt-production v1.0.0
---

# Harness Anything 的 PPT 部分：学到的骨架

## 来源（实拉）

| 文件 | SHA | 用途 |
|---|---|---|
| `WPS/README.md` | `ad33a17d` | 三文件架构、布局规范、图表规范 |
| `WPS/PPT制作/WPS-PPT自动化制作-完整工作流.md` | `58e3d44a` | 坐标表、元素契约、报错表、五步工序 |
| `WPS/ppt-engine/README.md` | `0b6e08da` | 引擎封装、WPS COM 七个兼容坑 |

## 核心方法（已内化）

1. **三文件分离**：母版底图 `template_bg.png` / 图表脚本 `gen_charts.py` / 构建脚本 `build_ppt.py` + slides 数据。改内容不动引擎，改品牌只改 3 个 HEX。
2. **960×540 坐标网格**：标题 y=14 h=38–44，内容 y≥90，底条 y=498 h=28，安全边界 y+h≤518；左图右文、2×3 卡片都有固定落位。
3. **元素类型路由**：主循环只做 `ROUTERS[type](slide, element)`，新增版式 = 新增 type + 函数，不改主循环。
4. **图表与表格铁律**：图表透明底、黑字、DPI≥250、品牌色只做填充；表格用矩形拼接绕开 `AddTable` 边框不稳，行高≥28、≤10 行 ≤3 列。
5. **WPS COM 兼容坑**：`Adjustments[1]` 而非 `.Item(1)`；`Bold` 只在 True 赋值；`WordWrap=False` 配居中会跑版（默认 True）；多行垂直居中算错（顶对齐+手移）；构建前 taskkill 释放锁。

## 落地

- 新建 `media/wb-ppt-production`（SKILL.md + references/knowledge-base.md，v1.0.0）。
- 取舍：repo 内 16 套院校页只作版式样本，配色/文案不照搬；保留"数据驱动版式"这一层，去掉具体机构内容。
- 冲突处理：工作流原文主张 `WordWrap=False`，引擎 README 记录其与居中同用会溢出；采用后者（True + 控制字数/列宽），并在 KB 标注分歧。
