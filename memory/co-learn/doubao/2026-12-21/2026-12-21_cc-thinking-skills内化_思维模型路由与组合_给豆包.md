# cc-thinking-skills 内化 + GitHub 同类检索（2026-12-21）

## 实拉核验
- 主仓：`tjboudreaux/cc-thinking-skills`（https://github.com/tjboudreaux/cc-thinking-skills ，MIT，HEAD `7b8fece345dfaa11773be7152ccd194589cb5437`，2026-12-21 检索：1,821★ / 201 forks / 6 open issues，created 2026-01-28，pushed 2026-08-07）。
- 结构：`skills/thinking-*/SKILL.md` 共 28 个、合计 1,544 行（44–89 行/个）；`analysis/AUDIT.md` + `analysis/evidence.json`；README 明确 “Do these skills guarantee better model accuracy? No.”。
- 审计口径：全局 `provisional` / `no_automatic_elevation`；elevate/AUTO-RETAIN 0/0；28 active / 11 deleted（被吸收）/ 28 manual-only；`portfolio-v1` `run_status=no_run` `model_calls=0`（零调用≠零效应）→ quarantine 全部 28；`workflow-v1` 24 例功效不足 → 删 workflow 机器；历史最好 `scientific-method` skill 0.925 vs placebo 0.885、Δ+4.0pp、n=426、McNemar p≈0.00048，低于 +5pp AUTO-RETAIN 门槛 → 仅 manual-only directional。

## GitHub 同类（检索式：thinking skills claude / mental models agent skills / topic:mental-models / topic:critical-thinking skills，按 stars 降序）
- `mattnowdev/thinking-partner` 246★（MIT）：150+ 模型 / 17 学科、GT0–GT5 思维状态诊断、7 对认知操作、6 步流程、反模式 → 只吸收“先诊断状态再选模型”。
- `product-on-purpose/thinking-framework-skills` 32★（Apache-2.0，v0.26.0）：66 框架 + 4 工具 + 9 recipes、S/M/P/V/A/C/X 证据分级、7 个争议框架 caveat-first 显式请求、每技能出工件、指出 premortem “30%” 误传 → 吸收证据分级与争议框架政策。
- `human-avatar/skills-for-humanity` 252★、`alexyc9381/court-skill` 521★、`alchaincyf/nuwa-skill` 40,889★、`lukasz-madon/awesome-concepts` 648★ → 仅登记/未细读，不并。
- 其余未细读候选：tronghieu/agent-skills 140★、malkreide/socratic-method-skill 58★、syzkillall/comprehensive-thinking-skill 48★、wanikua/thinking-skills 25★、Halfofthesky/logic-reasoning-skills 24★。

## 落地
新增 `meta/thinking-model-router` **1.0.0**（`module: TI`，`modules: TI,DI,RI,EI`）：
1. **NONE 优先路由 + 五维满意化评分门**：默认 0/1 主模型；2+ 候选才评分（问题匹配 30% / 输入 20% / 时间 15% / 干系人 15% / 胜任 20%），须匹配≥4 且加权≥3.5，否则 NONE；最多 3 个且每个必须回答不同 `unique_question`。
2. **组合协议 + 删模型检验**：先写盲点；预声明 pattern（sequential / parallel / nested / adversarial）与冲突裁决规则；各模型只做自己角色；只综合一次；删掉某模型后若建议/证据/置信/残余风险/缓解五项全不变就删；无裁决规则不得取平均。
3. **28 卡统一五段验收 + 证据诚实口径**：每卡含机制/步骤骨架/输出/Falsify-stop/防过度套用；证据分级 S/M/P/V/A/C/X；争议框架（SWOT、ACH、Five Whys、Eisenhower/MoSCoW/Pareto、Cynefin 排序、Reflective Equilibrium、QCA）caveat-first 显式请求；不引用无出处数字。

## 文件
- `meta/thinking-model-router/SKILL.md`（153 行）
- `meta/thinking-model-router/references/thinking-model-cards.md`（26 实卡 + 2 元技能卡）
- `meta/thinking-model-router/references/knowledge-base.md`（来源/审计/同类/取舍）
- 同步：`00_总目录_所有AI入口.md`（§3、§3.6、§4、§6，并修 PI 13→14 补 scientific-figure-plotting）、`00_做前预读_共学三方纪律.md`（附录 C）、`module-memory/00_总索引.md`、`module-memory/00_技能分类总表.md`、`module-memory/TI/MEMORY.md`。