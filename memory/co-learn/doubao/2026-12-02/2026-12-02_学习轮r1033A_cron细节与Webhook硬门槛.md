# 学习轮 r1033A · cron 的 `?`/`L` 语义 · Webhook 三道硬门槛与 200–399 响应窗

- 日期：2026-12-02 / 轮次：r1033-A
- 十站实拉 10/10：dify `b3378f2ecd3d`、n8n `6ede148658fb`、langflow `3c62b479245d`、activepieces `f4995cc7ec52`（动态）、pipedream `045e82fc599b`、**agentskills FAIL 502**、skills.sh `cdd25151f6e9`、openclaw `a1573da3e8d8`（v2026.12.1）、modelscope `ad59eeadae65`（4,683B 空壳）、waytoagi `ff5c239d4f7c`
- 深挖：dify `nodes/loop.md` `d2beaac7fa52`、`list-operator.md` `cfc60e797904`、`template.md` `68466594ccbf`、`human-input.md` `2ef829eb9b6a`、`output.md` `9e2e98a89bfd`、`trigger/schedule-trigger.md` `bca8e2143a41`、`trigger/webhook-trigger.md` `525ffeb60390`、`start.md` `6afe31f1caae`；n8n `flow-logic/subworkflows.md` `2519791a1dba`、`flow-logic/error-handling.md` `e79c8586529e`；openclaw `concepts/compaction.md` `3457fbbaf7bb`、`concepts/context-engine.md` `0c8c09f89c93`、`concepts/active-memory/how-it-works.md` `1bb168e31c1a`

## 判重（弃用，已有覆盖）

- Loop 三出口/渐进式与 Iteration 的差别（r1023A、6065 行）。
- List Operator 三输出 `result`/`first_record`/`last_record`（r1028A 9672）。
- Template 交互表单 `data-format` 契约（r1025B 9622）。
- Human Input 首响应即关闭、Select 不分叉、7 天全局预算、收件人可达性、IM 文件字段降级（r1016C、ei r1016C、9702 节）。
- n8n 子工作流三契约（r1024C）、子流程零错误/输入三模式/不占配额（r719B 4941）。
- Error Trigger 载荷变形（r1025B 681）。
- Output 节点可缺省/合并/同名覆盖/保留名 text files json（r1025A、9702）。
- openclaw compaction 85% 触发/tool pair 边界/safeguard/qualityDegraded（wb-context-compressor 多节已有）。

## 落地点（3 点）→ `engineering/wb-execute-discipline` 4.006.0 → **4.007.0**

1. **cron 字段语义**：周字段 0 与 7 都是周日；`?`≠`*`（指定周几时日字段写 `?`）；`L`=月末/周日、`5L`=当月最后一个周五；`@hourly` 等预定义；配完看未来 5 次预览自检。
2. **Webhook method/content-type 不匹配即拒收**（非容错解析），header 参数恒字符串，Required 缺失时工作流不触发。
3. **响应窗 200–399**，未发布触发器必须先进监听态（Run this step）才能捕获请求；业务错误只能放响应体。

## 提升层

工具（cron 语法、触发器参数契约、响应码窗）；工作流（定时自检、webhook 联调顺序：先抓真实请求→再定必填→最后接业务）。

## 复核

`verify_skill_index.py --fix`：全部通过。
