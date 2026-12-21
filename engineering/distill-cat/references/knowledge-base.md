# distill-cat 知识库

## r1501A-3 · 技能内容只写"没有它会做错"的部分，且必须从真实专家材料产出，不从通用知识编（来源：agentskills.io `/skill-creation/best-practices.md`，15,386 字符，2026-12-21 r1501A 实拉；逐串命中 `A common pitfall in skill creation is asking an LLM to generate a skill without providing domain-specific context` / `Complete a real task in conversation with an agent` / `Corrections you made` / `Code review comments and issue trackers` / `Version control history, especially patches and fixes` / `Ask yourself about each piece of content: "Would the agent get this wrong without this instruction?" If the answer is no, cut it` / `pick a default and mention alternatives briefly rather than presenting them as equal options` / `Read references/api-errors.md if the API returns a non-200 status code` / `Read agent execution traces, not just final outputs` / `too many options presented without a clear default`）
- **★素材来源决定技能质量**：让模型凭通用知识写技能，产出必然是"妥善处理错误""遵循认证最佳实践"这种空话。真材料只有五类——**真实任务的纠偏**（"用库 X 不用 Y""查 Z 边界"）、内部 runbook/风格指南、API spec 与配置、**code review 评论与 issue 记录**、**git 历史里的 patch/fix**（改了什么叫得最准）；再加真实故障复盘。
- **★每句过一道删减问句**："没有这句，agent 会做错吗？"答不会就删；不确定就跑一遍验证。整件事 agent 本来就能做好，说明这个技能不必存在。
- **★给默认值不给菜单**：并列四五个可选库等于把选型成本丢回给模型；写"默认用 pdfplumber，扫描件改 pdf2image+pytesseract"这种主路 + 逃生口。
- **★references 要写"什么时候读哪个"**：`"Read references/api-errors.md if the API returns a non-200 status code"` 比"详见 references/"有用一个量级——渐进披露靠的是触发条件，不是目录。
- **★改技能要看执行轨迹，不只看终稿**：浪费时间/走弯路三因——指令太含糊（试几种才成）、指令不适用却照做、选项太多没有默认。轨迹能直接指认是哪一条。
- **判重**：与 §r1488C-2「按脆弱度校准指令强度、多方案给默认 + 逃生口」重叠约 40%（那条管**写到多硬**，本条管**写什么、素材从哪来、放哪一层**），独有增量 >55%。**提升层**：工作流（取材五源）／可复用 Skill（删减问句与默认值写法）。
- 触发词：domain-specific context、corrections you made、git fix history、review comments、would the agent get this wrong、defaults not menus、read references when、read traces。
