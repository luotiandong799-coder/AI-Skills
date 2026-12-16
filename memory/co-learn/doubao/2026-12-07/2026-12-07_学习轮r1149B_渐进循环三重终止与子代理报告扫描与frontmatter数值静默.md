# r1149B 学习轮（2026-12-07）· 渐进循环三重终止 / 子代理报告扫描 / frontmatter 数值静默

## 判重基准
- WorkBuddy 最新留痕：`memory/co-learn/workbuddy/2026-12-05/2026-12-05_学习轮r897_VI-CoVe验证链与RI-韧性四概念与MI-真相错觉效应.md`（2026-12-06/07 无新增，基准未变）。
- 双键检索（来源标识 + 概念词）在 `engineering/`、`agent/`、`defaults/` 全库 SKILL.md 执行，命中情况见各落点"判重"行。

## 信源实拉登记（11 站，逐站实拉）

| # | URL | 字节 / 字符 | 结果 |
|---|---|---|---|
| 1 | https://docs.dify.ai/en/guides/workflow/node/iteration | 221,672B / 52,149c | 已读，判重弃（`engineering/ei-reliability` r1130B 同源同点：Continue on Error / Remove Failed / 并行 10） |
| 2 | https://docs.n8n.io/build/understand-workflows/flow-logic/looping/ | 205,134B / 8c | 壳，弃 |
| 3 | https://docs.langflow.org/concepts-overview | 34,883B / 3,378c | 概念总览，无新判据 |
| 4 | https://docs.make.com/en/help/scenarios/error-handling | 625,081B / 2,536c | 壳化，弃 |
| 5 | https://docs.openclaw.ai/concepts/sessions | 7,265B / 283c | 壳，弃 |
| 6 | https://huggingface.co/docs/smolagents/tutorials/memory | 117,823B / 5,709c | 已读，判重弃（`wb-context-compressor` r1142B 已落 memory.steps 搬运 + 逐步运行改记忆） |
| 7 | https://code.claude.com/docs/en/sub-agents | 948,972B / 447,341c | 已读（grep 定位），B 轮主源之一 |
| 8 | https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview | 312,141B / 280c | 壳，弃 |
| 9 | https://docs.dify.ai/en/cloud/use-dify/nodes/loop | 187,392B / 46,598c | **已读，落点 1 主源** |
| 10 | https://docs.dify.ai/en/cloud/use-dify/nodes/human-input | 0B | 打不开 |
| 11 | https://code.claude.com/docs/en/sub-agents.md | 114,532B / 113,596c | **Markdown 干净版，落点 2/3 主源**（比 HTML 版省 78% 噪声） |

死/壳站：`docs.n8n.io/.../looping/`、`docs.make.com/*`、`docs.openclaw.ai/concepts/sessions`、`platform.claude.com/.../tool-use/overview`、`docs.dify.ai/.../human-input`（0B）。

## 落点表（10 轮累计口径见文末）

| 轮 | 文件 | 独有点 |
|---|---|---|
| r1149B | engineering/ei-reliability（3.32.0） | ①重复两模式判别（摘掉上一轮结果是否成立）②循环变量显式声明且循环后仍可读 ③三重终止 + 记录"因哪条停" |
| r1149B | engineering/wb-subagent-delegation（2.32.0） | ①子代理报告是注入面 ②只标注不改写（反斜杠 + marker line）③标注不是权限 ④resume 沿用首次工具集与暖缓存 ⑤用户叫停是终态 ⑥名字可能被占用，续跑用 ID |
| r1149B | engineering/wb-skill-authoring（1.435.0） | ①数值 frontmatter 只认裸整数，`200k`→200 静默按"字段不存在" ②专用诊断口号 `invalid autoCompactWindow` ③多来源阈值取最低 |

## 弃项与理由
- Dify Iteration：与 r1130B 同源同概念（来源标识 + 概念词双键全中），零增量。
- smolagents memory：与 r1142B 同源，`memory.steps` 搬运/逐步运行/改记忆已落；本轮唯一未覆盖的 `step_callbacks` 细粒度裁图与既有"压缩/驱逐"重叠 >60%，判为邻接不做重复落地。
- n8n looping / Make error-handling / openclaw sessions / platform tool-use / Dify human-input：壳或 0B，无可提炼内容。

## 套件检查
- `wb-ponytail` 1.105.0、`wb-max-token-saver` 1.171.0、`wb-context-compressor` 4.7.0：功能覆盖完整（精简/省 token/上下文压缩三分工无重叠），本轮不增删；`wb-subagent-delegation` 新增"回流扫描"面，与 `wb-context-compressor` 的"注入防御"分工互补，不合并。

## 清理
- 临时抓取目录 `/tmp/r1149`（本轮结束删除）；`__pycache__` 无。
