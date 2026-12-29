---
name: dsh-drawio-diagrams
description: 用本机 drawio MCP 服务画可编辑的 draw.io 图表：新开画布、增量编辑、截图自查、导出与版本回退，交付浏览器可打开的预览链接。适用：画架构图、流程图、时序图，用户说画个图/架构示意/流程图。不适用：期刊科研图与专题地图（转 scientific-figure-plotting）、Visio 复刻（转 visio-image-rebuilder）、位图修整（转 image-processor）。
version: 1.0.0
module: PI
modules: PI,EI
sources:
- 来自插件 @next-ai-drawio/dsh@0.1.2 与 @next-ai-drawio/mcp-server（github.com/DayuanJiang/next-ai-draw-io）的本地化（2026-12-29 插件本地化；MCP 服务本身已本地安装，见本机 cordis.patch.yml 的 mcp-drawio 条目）
---
# drawio 图表绘制
一句话：用本机已装好的 drawio MCP 服务生成可编辑 draw.io 图表，每次改动留版本可回退，画完截图自查，交预览链接给用户。

## 相邻路由
| 场景 | 转哪里 |
| --- | --- |
| 科研配图/专题地图 | media/scientific-figure-plotting |
| 截图复刻 .vsdx | media/visio-image-rebuilder |
| 位图修整与批量处理 | media/image-processor |

## 连接（cordis.patch.yml 已落地，无需再配）
- MCP 名：drawio；命令=本机 DSH 运行时附带的 Node，参数=本机 drawio-mcp 安装目录下 @next-ai-drawio/mcp-server/dist/index.js（两个路径以本机 `~/.dsh/profiles/desktop/cordis.patch.yml` 的 mcp-drawio 条目为准，本次插件移除已保留该条目）。
- env：DRAWIO_ALLOW_EMBED=true、BROWSER=none；工具调用超时 120000ms、启动超时 60000ms 启动。
- 工具名 mcp__drawio__*：start_session、create_new_diagram、edit_diagram、get_diagram、screenshot_diagram、export_diagram、restore_version 等，完整清单见 references/mcp-server-readme.md。

## 工作流
1. 先读材料再下笔：图上的实体、连线、层次全部来自材料，不凭印象补节点。
2. create_new_diagram 开新图，edit_diagram 迭代（文本描述哪种修改即可）。
3. 每次改动后用 screenshot_diagram 自查：预览已打开才有效，且需要能读图的模型——纯文本模型拿到的是文字提示而不是图片，此时改用第 5 条兜底。
4. 交付：向用户报预览链接（浏览器打开为可交互画布，可手改）；每个对话一条画布链接。MCP 重启后旧链接可能失效，让模型用 get_diagram 恢复会话画布并给新链接。
5. 兜底：MCP 不可用、或当前模型看不了图时，手写压缩 .drawio XML（mxfile/mxGraphModel/mxCell，模板 templates/diagram-min.xml）写入 .drawio 文件，用户用 draw.io 桌面版或网页版打开继续编辑。

## 导出与版本
- export_diagram 导出 PNG / SVG / PDF。
- restore_version 回退到任一历史版本（每次 AI 改动自动存版本）。

## 质量自检（每次交付前）
节点齐全（每个框对应材料里的真实实体）、连线方向正确、无错别字、图例与单位同材料一致、截图确认无重叠渲染异常。

## 参考
- references/mcp-server-readme.md：MCP 服务完整工具表与设置。
