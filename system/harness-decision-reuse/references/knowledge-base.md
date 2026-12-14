# harness-decision-reuse · 知识库

## r1314C-1 · 决策单与四态拍板（来源：GitHub `paperclipai/paperclip`·`doc/design/DECISION-SHEET.md`，SHA `9203ba9ca1860704cd76b9d22cc364aa2d7e368c`，2026-12-14 r1314C 经 GitHub 工具实拉全文）
- 一行一个决策：编号 / 决策 / 推荐 / 爆炸半径 / 落点 / 状态（PENDING → APPROVED / OVERRIDDEN 带注 / DEFERRED）；批准后贴提交号，让决策能被代码反查。
- 爆炸半径写可核的量（零像素、N 个文件、只改名），不写"影响不大"；DEFERRED 写留给哪个后续动作与何时重开，OVERRIDDEN 写被推翻的原推荐。
- 同类合并先逐对核验：只有字节完全相同才提共享常量（实例：三处对比色里仅一对 `#f8fafc`/`#111827` 全同）；语义不同（主题色、合成背景、解析兜底）保留独立。
- 决策单是 Run 级交付物：把多份审计的开放问题收口到一处拍板，避免"每份文档各提一堆问题、没人定"。