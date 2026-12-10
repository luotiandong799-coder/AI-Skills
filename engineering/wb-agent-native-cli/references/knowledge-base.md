# 知识库（wb-agent-native-cli）

> 正文保留常驻操作手册；本文件保存学习轮原文条目，按 rXXXX 或关键词检索。

## r1222C-3 · 网站对 agent 的可达性要打分，不是靠“应该能用”（来源：DeepLearning.AI《Adapting Web Applications for AI Agents》`https://www.deeplearning.ai/courses/adapting-web-applications-for-ai-agents/`，Updated 2026-12-09，2026-12-10 r1222C 实拉；逐串命中 `score a website's agent readiness` / `identify where agents get stuck` / `measure how each change affects the score` / `WebMCP exposes website actions directly as tools` / `MCP Apps bring an interactive interface`）

- **★先给网站打 agent-readiness 分，再改**：课程方法是让 agent 在为人设计的网站上跑一个任务，看它卡在哪；给站点打 readiness 分，定位问题，改一处，再跑同一评估看分数变化。→ 判据：**“人能用”不是“agent 能用”**；没有基线分与同一任务重测，改版只是猜。
- **★发现层与操作层分开补**：AI catalogs 帮 agent 发现应用提供什么、是否该选它；agent skills 指导具体任务怎么做；WebMCP 把网站动作直接暴露为工具，让 agent 不必全靠点击和表单。→ 判据：**agent 卡住先分“不知道有这个功能”还是“知道但点不到”**；两层对应不同修法，混改会反复。
- **★授权与支付要显式，关键选择要把人拉回环**：课程覆盖 agent 代表用户行事的授权确认、支付的新做法，以及 MCP Apps 在需要用户选择或批准时把交互界面带进 agent 工作流。→ 判据：**能让 agent 操作 ≠ 能让 agent 替用户签字**；授权、支付、不可逆动作必须有独立确认面。
- **★改完要证明原任务能过**：用 coding agent 改网站，评估改动，再让最初卡住的 agent 跑原任务；能完成才算修好。→ 判据：**回归任务必须是当初失败的那一条**，换简单任务通过不算修复。
- **与既有 CLI/浏览器条目的分工**：`wb-agent-native-cli` 管“把 GUI 软件包成 CLI”；本条补**网站侧 agent-readiness 评分、WebMCP 动作即工具、MCP Apps 人在环**，是 HTTP/网页入口的另一半，重叠约 30%，独有增量 >70%。→ **提升层**：工具（WebMCP/动作暴露）/ 工作流（评分-修改-重测）/ 可复用 Skill（agent 可达性检查单）。触发词：agent readiness score、where agents get stuck、AI catalogs、agent skills、WebMCP actions as tools、agent authorization、payments、MCP Apps human in the loop、rerun the original task。
