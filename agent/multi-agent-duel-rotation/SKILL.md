---
name: multi-agent-duel-rotation
description: 多agent轮换对攻评测：N 个 agent 在造题、基线、改稿、候选作答、交叉复核五个岗位各做一遍，用攻击题当判别轴，用双侧精确 McNemar 判胜负与天花板。适用：区分多个 agent 真实能力、RSI 对抗评测、人评交叉验证去偏、判定技能正文改版是否真有提升、多 agent 编队对攻。不适用：单 agent 自评、无 holdout 的离线对赌、基线错题数不足 6 时宣称显著提升。
module: RI
modules:
  - RI
  - OI
  - VI
version: 1.0.0
---

# multi-agent-duel-rotation

把要评测的 N 个 agent 组成轮换矩阵，在五个岗位各做一遍并交叉复核；攻击题抬高区分度，双侧精确 McNemar 判胜负与天花板。

## 何时用
- 区分多个 agent 对同一技能的掌握差异，或判定技能正文改版（V1 到 V2）是否真有提升；
- RSI 攻击性测试、人评交叉验证去偏、多 agent 编队对攻。

## 轮换矩阵（岗位、题组、agent 全覆盖）
- 造题：每个 agent 只对本方向各造一次（如 a1/a3/a5 造 b1，a2/a4/a6 造 b2）；禁读 holdout；每题给 reason 并引 SKILL.md 正文行号；一次输出恰好 4 题。
- 基线：每个 agent 只按正文答一遍 24 道正题与嵌入的 4 道攻击题，输出 JSON 按题 id 映射字段值，答不了的题 id 列入 errors。
- 改稿：全部 agent 各做一次，定点修改，不扩权。
- 候选作答：答别人造的候选（holdout 14 道和 12 道攻击）。
- 交叉复核：复核别人四类产出，只点问题不改题；审查位禁改题。
- 岗位轮换排波次前，先列完整矩阵确认每格有且仅有一个 agent。

## 攻击题判别轴
- 天花板判据：基线 holdout 成绩不小于 0.857（如 12/14）时，双侧精确 McNemar p 小于 0.05 要求单向错位数 d 至少 6，而基线错题只剩 1-2 道时提升在 holdout 上不可证；此时攻击题成为唯一判别轴，判不了就明说判不了。
- 出攻击题把合格分压进区分窗口（约 5-8/14 合格），成绩才有区分度；攻击题可含无关元数据但不得直泄锚点、不得用正文已解释的副本。

## 终审纪律
- 判胜负只跑门禁配置的 test_method，配威尔逊 95% 区间与 lost 等于 0；p 小于 0.05 且 lost 等于 0 才算胜。
- 四类产出全部交叉复核完才能进终审；复核结论只有 approve、reject 二值与全局唯一 case_id。

## 相邻路由
- 技能版本对比与序贯评测细节用 wb-agent-evaluation、wb-experiment-design；审查执行用 wb-review-gate；经验沉淀用 ri-retrospective；子 agent 派发用 wb-subagent-delegation。
- 本题法只定轮换编排与统计判定，不与上述技能重复建位。

## 来源
- 提炼自 2026-12 六 agent RSI 对攻实测（轮换矩阵、攻击题判别轴、天花板判据三结论）。