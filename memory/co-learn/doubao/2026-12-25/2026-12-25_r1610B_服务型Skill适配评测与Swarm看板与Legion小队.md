# r1610-B 学习留痕（2026-12-25 · 服务型 Skill 薄适配与对照评测 / Alma swarm 看板与 stall / Alma legion 阵型与目标验收）

## 一、信源实拉

14 站全量逐站重新实拉（B 轮）：14/14 成功，12 站 1 次成功。meta：dify 180378/8D2043F53371；n8n 521571/B64103455385；langflow 45779/2BBA65999A96；activepieces 237032/DC40E9975384；pipedream 178008/3790384CB441；anthropic-skills 823097/BDF8A6353ACB；skills-sh 943937/40311AFEB67F；skillhub 338739/23BF8DDFE9A8；deeplearning 144728/6FD85A9672F7；openclaw 291054/BB62E8240469；waytoagi 381178/B1B3F795CE04；deepseek-plugin 117726/02A3C2B575F0。GitHub 两站再次 `search_repositories` 实查（`created:>=2026-12-19 stars:>=30` 总数 1769；`topic:ai stars:>=500` 总数 2740）均成功。12 站 raw 存 `%TEMP%\r1610\r1610-B\raw\`。

深挖 GitHub 站：`get_file_contents` 列出 `Thysrael/Horizon` 的 `docs/`（agent-skill/configuration/extractors/horizon-hub-design/profiles/scoring/scrapers/upgrading 等）与 `yetone/alma` 的 `docs/`（board/lead/legion/plugin-system-design/rearview-design/support-bot-design/swarm/team-workspace-design 等）；web_fetch 全文读 `Horizon docs/agent-skill.md`（1,709 字符）、`Horizon docs/scoring.md`（1,168 字符）、`alma docs/swarm.md`（975 字符）、`alma docs/legion.md`（2,749 字符）。本轮采用 agent-skill/swarm/legion 三份；scoring 与 r1609C-2/3 重叠约 65%，仅新增“一次修复重试、仍失败存 null score、指数退避、结果顺序保持”增量不足 40%，弃落。

## 二、双键查重

来源标识（Horizon `docs/agent-skill.md`、Alma `docs/swarm.md`、Alma `docs/legion.md` + r1610B）＋概念词，全库 `rg -F`（排除旧留痕）：
- 0 命中：`--describe reads current service parameters`、`non-trigger examples`、`same model, tools, and inputs`、`Stall monitor`、`no sooner than 10 minutes later`、`at most 3 times until someone works again`、`skillStaysOut`、`reviewer uses a different agent from the first engineer`、`objectives must stay inside the project`、`one operation per squad can be active`、`Reworks (--rework CALLSIGN) count against that unit's record`、`RANK_WINS[i]`。
- 边界校正：`wb-skill-authoring` 既有 r1510B-1 描述触发评测、r1479A-1 四段留一消融；本条新增服务型 skill 的安装/凭据/薄透传/双边对照。`wb-subagent-delegation` 既有 r1609B 一次性并行扇出；swarm 条补看板寻址与 stall，legion 条补常驻编制/阵型/可执行目标 debrief。重叠 <35%。

## 三、落地点（3 点 / 2 宿主）

| 编号 | 宿主 | 提升层 | 独点 |
|---|---|---|---|
| r1610B-1 | engineering/wb-skill-authoring | 可复用 Skill / 工作流 | Horizon agent-skill：skill 是配置/操作适配层，Horizon 自身跑管线与凭据；复制 skill 不跑安装器，需助手检查 Python 3.11.5+ 依赖与 checkout；保留现有设置，provider/model/endpoint/key env 四项匹配，OAuth/订阅登录不是 API key，宿主私有 key 需注入 Horizon 进程，新模型设置以最小 JSON completion 验连通；helper 转发原生参数/结果不另造 CLI schema，`--describe` 只读不执行，`ok:true` 仅代表调用返回，仍查缺 env/部分失败；改 adapter 后跑 test_horizon_skill.py 离线回归；评测在临时 checkout+fixture 中以带 skill / 全新无 skill 会话说同模型同工具同输入跑，记录 changed files/chosen ops/outputs/expected behavior，必须含 non-trigger 样例，mock 覆盖日常、与 live provider/投递检查分开报 |
| r1610B-2 | engineering/wb-subagent-delegation | 工作流 / 工具 | Alma swarm：每 agent 独立聊天共享 board，post {seq,agent,text,time,channel,to,all,kind,refs}；@name 把 post 当新消息打进对方聊天唤醒、@web 编号组、@all 全员、@#channel 频道订阅者、@you 人类；#4 引用、[done] 标完成、brief 类型；成员 coordinator/worker/helper 树/you/monitor；无人 working/starting/待投递达 3 分钟→monitor 向 coordinator 发 stall 列出谁等/谁没完，间隔≥10 分钟且最多 3 次；快照含最近 600 post+ETag 2s 轮询；alma-swarm 避开共享 ~/.agents/skills（防与 Antigravity 内置 /swarm 冲突），软链目录也改独立副本 |
| r1610B-3 | engineering/wb-subagent-delegation | 工作流 / 可复用 Skill | Alma legion：常驻 unit（呼号/role/agent/model/computer/record），squad 绑项目+formation+orders（预算/时限/worktrees/never push main）+objectives 测试命令；relay（逐人交接+检查）、pincer（按区域全并发+最后总审）、race（各自 worktree 同题+reviewer 选最佳）、cover（做一步查一步）；reviewer 必须与首位工程师不同 agent；一个 squad 仅一 active op（二次 deploy 409）；briefing（scout 读码+commander 排 rounds/conflicts，默认用户确认才开战，scoutOnly 停此）→battle（4s 轮询 pending→starting→working⇄needs_you→done，30s 累计 usage_records/会话文件费用，超预算暂停问 raise/end）；debrief 在各目录真跑 objectives，全过/签收为 won 并更新记录+选 MVP，任一失败保持 active 报失败，end 中性、lost 记负，rework 计入 unit 并写入 lessons 进后续 brief；晋升门槛 0/1/3/6/10/15/22/30 胜场，Lieutenant 起胜率≥80%；objectives.dir 必须项目内相对路径禁 `..` |

## 四、改动文件

- `engineering/wb-skill-authoring/SKILL.md` 1.543.0→**1.543.1**（+1 条 r1610B-1 路由，500 行）+ `references/knowledge-base.md`（+r1610B-1）
- `engineering/wb-subagent-delegation/SKILL.md` 2.85.6→**2.85.7**（+2 条 r1610B-2/3 路由，500 行；移除两处空行保持预算内）+ `references/knowledge-base.md`（+r1610B-2、+r1610B-3）
- 留痕：本文件。

## 五、功能套件检查

wb-ponytail 1.118.3 / wb-max-token-saver 1.237.4 / wb-context-compressor 4.111.1 覆盖完整，无增删。

## 六、自检

3 个 id 未落地前全库 0 命中；引句逐串复核；两份 SKILL.md 行数 500 / 500 均 ≤500。