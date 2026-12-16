# 学习轮 r1028B · Wait 四种恢复源 · resumeUrl 当次有效 · Limit Wait Time

- 日期：2026-12-02 / 轮次：r1028-B
- 十站重拉 10/10：dify `b3378f2ecd3d`、n8n `6ede148658fb`、langflow `3c62b479245d`、activepieces `a055882a6435`、pipedream `045e82fc599b`、agentskills `37d123c13c4d`（本轮恢复 200，247,207B）、skills.sh `91f728d90f13`、openclaw `6b19ca31d7af`、modelscope `d9927522378b`、waytoagi `0f77b5f99ee1`
- 深挖 6 页：n8n data-tables 6,654B `bf1906dcfb18`、reference-previous-nodes 13,637B `5931fadd23d2`、wait 2,083B、split-with-conditionals 2,784B、understand-execution-order 2,155B、Wait 节点 11,590B `158074536e7f`；dify question-classifier 3,261B `d7dfa2c12947`

## 判重

- 弃用：Data tables 200 MiB/跨项目（ed 9634 r1026A）、分类节点双名（ed 9619 r1025A）、分支执行顺序（ed r1025A）、Wait 65 秒分水岭与服务器时间（ed 6126 r793A）。
- 新增：Wait 四恢复源、`$execution.resumeUrl` 当次唯一与 partial execution 失效、Limit Wait Time 防挂死（`Limit Wait Time` 全库 0 命中）。

## 落地点（3 点）→ `engineering/wb-execute-discipline` 3.996.0 → **3.997.0**

1. **Wait 四恢复源**：时间间隔 / 指定时刻 / Webhook 回调 / 内置表单提交（字段类型与响应方式）。
2. **`$execution.resumeUrl` 每次执行唯一**：多 Wait 顺序恢复；partial execution 改变 URL，发 URL 节点须与 Wait 同执行；Webhook Suffix 需手工拼。
3. **`Limit Wait Time`**：Webhook/Form 默认无限等，必须显式设超时上限（间隔或 Max Date and Time）。

## 提升层

工具层（Wait 模式与参数）；工作流层（人机回填、外部回调、超时兜底）。

## 复核

`verify_skill_index.py --fix`：全部通过。
