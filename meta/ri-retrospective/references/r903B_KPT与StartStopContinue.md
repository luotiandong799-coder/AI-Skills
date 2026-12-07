# r903B · KPT 与 Start/Stop/Continue：把复盘收敛到「一个实验 + 一个回看日期」（RI · 2026-12-07 实拉）

> ≥2 独立域一手：FocusRetro《Keep, Problem, Try retrospective template》官方模板页全文（WebFetch 200 逐字：KPT 因果链、Try 是实验非永久政策、六步流程、三条引导贴士、KPTA/Rolling/Problem-first/Async 变体、KPT vs SSC 区别）+ LeaderTools《Start, Stop, Continue》官方页全文（2026-12-06 更新，WebFetch 200 逐字：30 分钟七步、Situation-Observed-Impact 具体性检查、vague vs specific 对照表、常见错误、FAQ）+ fun-retro/scrumrobo 交叉中文。均 2026-12-07。

## 1. KPT 三列是因果链，不是三个独立桶；Try 是限时实验、下次必判
- FocusRetro 逐字："the three columns are causally linked rather than independent buckets"；"Tries address the voted Problems, and successful Tries become Keeps at the following retrospective."
- **Try 的判定义务**："A Try is an experiment for one sprint, not a permanent policy. At the next retrospective, every Try is reviewed and gets a verdict: it worked and moves to Keep, it did not and is dropped, or it needs another sprint. Teams that skip that review get a Try column that grows forever and changes nothing."
- **判据**：KPT 的引擎是"每次开场先 review 上次的 Try"（原文 "Open every retro with last sprint's Tries — this is the format's engine, not a formality"），没有这一步三列就退化成许愿清单。

## 2. KPT 六步流程：Problem 必须带成本，Try 最多三个且必须有 owner + 两周判据
- 流程（原文六步）：①Review last sprint's Tries（5min，逐条判 worked→Keep / didn't→drop / needs one more sprint）；②Fill Keep and Problem（8–10min，两列同时静默书写、卡片先隐藏）；③Reveal and group（5min，**先读 Keep**——"teams under pressure skip straight to problems, and losing sight of what works is how good practices quietly get dropped"）；④Vote on problems（每人 3 票，票决定本 sprint 的流程工作）；⑤Design the Tries（10–15min，对 top 2–3 个问题各定一个实验，"a good Try names what changes, who owns it, and what you will look at in two weeks"）；⑥Commit and close（3min，读回 Try 清单，**不超过三条**、每条带 owner，放到 sprint 期间看得见的地方而非只在下个 retro）。
- **Problem 写成本**（原文贴士）："'Reviews are slow' gets nodding. 'Reviews took three days and two tickets missed the sprint' gets an experiment. Ask what the problem cost — in time, rework, or missed commitments — before moving to Try." ⇒ 没写成本的 Problem 无法催生实验。
- **三条上限**（原文）："Two or three fit in a sprint; six means none of them get real attention and the next retro has no evidence to review."
- **让 Try 失败出声**（原文）："A Try that did not work is a useful result, not a failure of the team... quietly dropping failed Tries teaches people the whole exercise is theatre." ⇒ 未奏效的实验要显式记录为结论，不能静默删除（呼应 RI §行动项存活率/关闭≠修复）。
- 变体：KPTA（Try 拆成想法 + 带 owner/日期的具体 action，用于"Try 老被同意却没执行"）；Rolling KPT board（同一块板跨 sprint，Try 物理移入 Keep 或移出，历史使趋势可见，包括换个卡片名反复出现的老问题）；Problem-first（先收 Problem 再问 Keep，避免 Keep 成走过场）；Async KPT（两天异步收卡+聚类投票，20 分钟线上会只 review Try、设计新 Try）。

## 3. Start/Stop/Continue：最轻的格式，但只有「各一个 + 两周回看」才产生改变
- LeaderTools 逐字："It's the lightest feedback format there is"；"To make it change anything, keep every note specific, act on just one start and one stop, and check back two weeks later."
- **30 分钟七步**（原文）：①Set the scope（2min，只命名一件事 "the launch"/"March"，"Not everything. A narrow scope gets specific notes."）；②Write in silence（5min，"Writing first stops the loudest person setting the answers."）；③Share the continues first（5min，先读有效的，"it makes the stops easier to hear"）；④Share starts and stops（8min，只澄清不辩论）；⑤Group and vote（5min，聚类，每人 2 票给 start、2 票给 stop）；⑥Commit（5min，"Pick one start and one stop. Give each an owner and a date. Keep every continue on the list."）；⑦Check back 2 weeks later（"Did the start happen? Did the stop stick?"——原文 "This is the step that makes people take the next round seriously."）。
- **具体性三要素**（Situation / Observed Factual Behavior / Impact）：原文 "Most start, stop, continue sessions fail at the note level. 'Communicate better' can't be acted on. A good note says what happened and what it caused."；对照表——Start「communicate better」→「send the client update on Friday afternoon. The last two went out on Monday and the client chased us both times.」；Stop「so many meetings」→「the Wednesday status meeting. Almost everything in it is already in the tracker, and it takes six people out for an hour.」
- **常见错误**（原文）：Too many actions（"Eight starts means none of them happen. One start and one stop."）；Skipping the check-back（"the next session gets polite, empty notes"）；Making it about people, not behaviour（"'Stop being negative' is a judgement. 'Stop raising new objections after the decision is made' is a behaviour."）；Only running it when things go wrong（好项目也要跑，"the continues are how a team learns what to repeat"）。

## 4. KPT vs Start/Stop/Continue：先定夺再改，还是先诊断再实验
- FocusRetro FAQ 逐字："Start Stop Continue asks for behaviour changes directly in three parallel columns. KPT is sequential: you name problems first and then design experiments for the ones the team voted on, and each experiment is explicitly reviewed next time. KPT suits teams that want to test changes; Start Stop Continue suits teams ready to just decide."
- **判据**：分解者已明确知道改什么（"停止周三会""开始在周五发更新"）→ 用 SSC 快速定夺；问题还在"为什么会这样/该试什么"阶段 → 用 KPT 先收集带成本的 Problem、投票、再设计有 owner 与两周判据的 Try。
- **agent 落点**：两者都把"改进"从散文变成可判定的字段——Problem/Stop 带成本与行为事实、Try/Start 带 owner + 日期 + 回看判据、下次开场先逐条判 worked/dropped/needs另一轮；没有 owner 或没有回看日期的条目不算行动项（接 RI §七行动项存活率、§十四关闭≠修复）。
- **与 r767C AAR 分工**：AAR 是每次行动后的 15 分钟薄门（四问 + follow-up 带进下次计划）；KPT/SSC 是周期性（每 sprint/月）的**收敛门**，把散点观察压成 1–3 条带 owner 的实验。前者高频薄、后者低频收敛，不互相替代。
