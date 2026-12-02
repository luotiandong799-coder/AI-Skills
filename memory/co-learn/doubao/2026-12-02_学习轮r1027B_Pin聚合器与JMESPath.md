# 学习轮 r1027B · Pin 三条件 · 聚合器互斥同型 · JMESPath 反序

- 日期：2026-12-02 / 轮次：r1027-B
- 十站重拉 10/10：dify `b3378f2ecd3d`、n8n `6ede148658fb`、langflow `3c62b479245d`、activepieces `b6f9acdda705`、pipedream `275242f8af3d`、agentskills 502（GitHub 兜底）、skills.sh `dd63bccfd71f`、openclaw `6b19ca31d7af`、modelscope `245a6411036f`、waytoagi `a80d56069572`
- 深挖 6 页：n8n pin-and-mock 9,779B `fc50a55e9a17`、query-json-data 9,978B `8fb4e4476da6`、merge-data 4,801B、handle-errors 5,551B（弃用）、dates 14,333B；dify variable-aggregator 2,482B `a709435eaef1`

## 判重

- 弃用：错误工作流双载荷（ei r1025B 已覆盖）、分支合流需聚合（ed 2333 已覆盖，本条件只补类型与并行边界）、时区三默认（r1025A）。
- 新增：pin 的三条件约束、聚合器同类型/Aggregation Group、JMESPath（全库 0 命中）。

## 落地点（3 点）

`engineering/wb-execute-discipline` 3.993.0 → **3.994.0**

1. **Pin 只对单主输出节点、无二进制、仅开发期生效**；error 输出不算主输出；可从历史执行复制数据。
2. **Variable Aggregator 只收敛互斥分支**，并行分支不合并（用 Code/Template）；同组变量必须同类型；多组用 Aggregation Group。
3. **`$jmespath(object, searchString)` 参数序与官方相反**，Python 节点无此方法，表达式须单行，集合 projection 需 Run Once for Each Item。

## 提升层

工具（pin 约束、聚合器契约、JMESPath 调用）/ 工作流（测试可信度、分支收敛）。

## 复核

`verify_skill_index.py --fix`：全部通过。
