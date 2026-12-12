# r1255A_down_证据状态有序档位（VI · 2026-12-12 r1271 无损下沉）

## r1255A-2 · 证据状态用有序档位，不用置信度百分比；副本按"独立组"去重（来源：DenisSergeevitch/ex-ussr-kinship-research `README.md`，SHA 627b548c，2026-12-12 实拉）

- **★主张只给可解释的离散状态，不给百分比**：`hypothesis`（假设）/ `single-source`（单一来源）/ `corroborated`（已互证）/ `strongly-corroborated`（强互证）/ `contradicted`（被反证）/ `unresolved`（未决）。→ 判据：**"置信度 73%"解释不了为什么是 73；档位能解释它是被几条独立证据顶上去的**。
- **★副本、镜像、转录、转载归入同一个 `independence_group`**：扫描件、不同库的同一卷、OCR 转录、他人转载都算一份记录。引用必须落到组内具体条目，**该组才算被引用过一次**；同组三份≠三个独立来源。
- **★"已互证"的门槛是两个不同独立组**：审计脚本先查引用完整性——每条 corroborated 以上必须引用 ≥2 个不同 independence_group 的实物/条目，只引同组一律降级。→ 判据：**互证不能靠"写上去"成立，只能靠引用成立**。
- **★同名个体先隔离，等区分性证据再合并**：门牌、父母、教父母、精确日期、部队番号这类区分证据出现前，同名者各自持有独立 `person_id`；不得因姓名、年龄相近就合并。族谱/人物研究里最贵的错是把两个人过成一个。
- **★结论前跑审计，报告分"已证/未决"两栏**：审计列出仍未互证、仍标"无法辨认"的条目，以及没有挂搜索记录的发现；报告只按已评估的证据写关系，未决项单列，不写成事实。
- 与既有条目分工：`vi-fact-verification` 已有来源分级（一手/二手/当事方自述）、单一信源标注、"查不到不写没有"；本条管**多源如何判定相互独立、状态如何逐级升、同名实体如何不混**，重叠约 30%，独有增量 >70%。→ **提升层**：工作流（取证到结论的升级路径）/ 可复用 Skill（证据登记表与审计脚本口径）/ 模型（独立性的定义）。触发词：independence_group、corroborated、single-source、strongly-corroborated、contradicted、unresolved、person_id、namesake、evidence protocol。
