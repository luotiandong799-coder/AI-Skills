# 学习轮 r1148B · 2026-12-07

## 判重基准
- WorkBuddy 最新留痕仍为 r897（2026-12-05），无新增；本批复核同一基准。
- 本仓库 HEAD 起点 `e56f6220c`（r1148A 批末），工作树干净。

## 信源逐站实拉（14 次，失败如实登记）
| # | 页面 | 结果 |
|---|---|---|
| 1 | raw obra/superpowers writing-plans/SKILL.md | 200，10,053 字符 **落点 B1** |
| 2 | raw obra/superpowers verification-before-completion/SKILL.md | 200，3,567 字符 — 判重：wb-artifact-verification r701A 已整点落地（五步闸门/lint≠编译/agent 自报≠diff/红绿验证），不落 |
| 3 | raw obra/superpowers root-cause-tracing/SKILL.md | 14B（404 体）如实登记 |
| 4 | docs.openclaw.ai/concepts/memory | 200，21,396 字符 — 判重：记忆不可信来源与梦境三门槛已由 r738B/r750B 落地，不落 |
| 5 | pipedream.com/docs/code/python | 200，109,333 字符 — 可用小点：`os.environ.get()` 缺键返回空串不抛错；并入判非（增量 <40%） |
| 6 | developers.make.com/errors | 200 但正文 18 字符（JS 壳）如实登记 |
| 7 | docs.n8n.io/break-workflows-into-smaller-parts.md | 200，7,072 字符 — 判重：ei-reliability 已有子流程输入契约（r?），不落 |
| 8 | docs.n8n.io/convert-to-sub-workflows.md | 200，5,098 字符 — 同上不落 |
| 9 | docs.claude.com/claude-code/skills | 200，397,746 字符 — 本轮未取到新增量（disable-model-invocation 已由 wb-context-compressor 三开关落地） |
| 10 | docs.claude.com/claude-code/checkpointing | 200，87,813 字符 — 判重：r1143A/r1145A 已落 100 快照/首快照/只追文件工具/30 天 |
| 11 | docs.openclaw.ai/concepts/sessions | 200 但正文 283 字符（壳）如实登记 |
| 12 | docs.dify.ai/llms.txt | 200，20,361 字符（索引，无方法正文） |
| 13 | skills.sh full-output-enforcement / to-spec / triage / loop-me | 200×4（摘要 1,442–2,206 字符） |
| 14 | raw mattpocock/skills skills/engineering/to-spec/SKILL.md | 200，2,911 字符 **落点 B3** |
| 15 | raw mattpocock/skills skills/engineering/triage/SKILL.md | 200，6,494 字符 — 判重：wb-release-maintain 已落 2 类别 5 状态/三桶/领域概念查冗余，不落 |
| 16 | raw mattpocock/skills skills/engineering/writing-plans/SKILL.md | 404（该仓无此文件） |

## 落地（2 文件 3 点）
| 轮 | 文件 | 版本 | 独有点（提升层） |
|---|---|---|---|
| r1148B | `engineering/wb-spec-driven` | 1.162.0→**1.163.0** | ①计划的任务右尺寸（可独立测试且值得一个评审门；配置/脚手架/文档折进交付物；只在"可拒其一而批准邻项"处切分）+ 步骤=一动作一可检查结果 + 计划头带 spec 路径 + "计划比代码长即代码转录"（工作流/可复用 Skill）②spec 只归纳不访谈 + 六段模板（Problem/Solution/长编号 User Stories/Implementation Decisions/Testing Decisions/Out of Scope）+ 最高缝且缝越少越好（理想 1 个）+ 不写文件路径与代码，例外是"片段本身就是决策"（可复用 Skill） |
| r1148B | `engineering/wb-code-review` | 1.4.0→**1.5.0** | ③Review Focus 五类（spec 暗示但无测试覆盖、最可能咬人的输入/失败模式，各一行"输入+合理预期行为"，按最可能先），每行必须钉进拥有该代码的任务测试；自审五项含类型一致性与"计划/spec 比例"；空白只表示查过且没有（工作流/可复用 Skill） |

## 判重记录
- 完成声明门禁、红绿验证 → wb-artifact-verification r701A 已落，整点弃。
- checkpoint 100 快照/30 天/只追文件工具 → r1143A、r1145A 已落，弃。
- 子流程输入契约（Accept all data / 删项传 null）→ ei-reliability 已落，弃。
- triage 2 类别 5 状态、三桶、领域概念查冗余 → wb-release-maintain 已落，弃。
- 记忆来源不可信 / dreaming 三门槛 → r738B、r750B 已落，弃。
- `disable-model-invocation` → wb-context-compressor 技能三开关已落，弃。

## 校验
- 版本行：wb-spec-driven 1.163.0、wb-code-review 1.5.0；新增 3 个 `## r1148B` 小节，均带来源与逐串引用。
- 计划粒度与 spec 模板两条写入 wb-spec-driven KB；Review Focus 写入 wb-code-review（该技能无 references 目录，正文内联）。
- 清理：`/tmp/r1148/*.txt` 全部正文抓取已删；保留留痕 md。

## 复核
- B1 逐串：`A task is the smallest unit that carries its own test cycle` / `fold setup, configuration, scaffolding` / `Each step is one action with a checkable result` / `A plan is the set of decisions the implementer cannot make alone` / `A plan longer than the code it describes has written the code instead` 均命中。
- B3 逐串：`Do NOT interview the user` / `Use the highest seam possible` / `the ideal number is one` / `Do NOT include specific file paths or code snippets` / `state machine, reducer, schema, type shape` 均命中。
- B2 逐串：`its silence on an input is not permission for that input to break the program` / `clearLayers()` / `An empty section means you checked and found none` 均命中。
