import io
# --- rm ---
p='engineering/wb-release-maintain/SKILL.md'
s=io.open(p,encoding='utf-8').read()
assert s.count('version: 1.43.0')==1
s=s.replace('version: 1.43.0','version: 1.44.0')
sec='''
## r1026B · 设置变更不在版本历史里却自动上生产 · 恢复是先存档再替换 · partial/failed 两态（来源：docs.n8n.io `build/understand-workflows/save-and-publish-workflows.md` 10,436B / `37220f2ac613`、`build/manage-workflows/view-change-history.md` 4,529B / `9fd013b6d61d`，2026-12-02 r1026B 轮实拉；逐串命中 `Changes to workflow settings do not create a new version` / `n8n will re-publish the version without requiring you to take any action` / `n8n saves the latest version before restoring` / `Restoring lets you work on a version without affecting the production execution` / `at least one trigger failed to activate` / `the published version stays set`；与 r526C 分工——那条管"增量激活本身"，本条管"状态怎么读、设置为什么不进历史"）

- **★设置变更是唯一"既不可审计、又立即上生产"的通道**：原文两句合起来才是完整事实——`Changes to workflow settings do not create a new version`（时区、错误工作流、执行顺序等**不产生版本**）+ `If you only update workflow settings, n8n will re-publish the version without requiring you to take any action`（**自动重新发布，不需要点 Publish**）。→ 判据：**"版本历史干净"不等于"线上没变"**——排障时先问"最近改过设置吗"；变更记录要把"设置变更"单列一栏，否则出了事故只能看到一串无关的代码版本；多人协作时这条通道没有任何审批闸门。
- **★restore 是"先存档再替换草稿"，不是回滚生产**：原文 `n8n saves the latest version before restoring`（恢复前先把当前版本存成新版本，所以误恢复可再恢复回去）+ `Restoring lets you work on a version without affecting the production execution`（只改编辑器，**线上仍跑已发布版本**，要显式 publish 才生效）。保留期分档：**最近 24 小时所有用户可见 / 最近 5 天 Cloud Pro / 全量历史 Enterprise**；**命名版本永不被自动清理**（`n8n never prunes named versions automatically`）。→ 判据：**"我恢复了怎么线上没变"是设计不是 bug**；应急回滚路径要写"restore → 验 → publish"三步，别把 restore 当 rollback 汇报；长期留存的里程碑版本必须命名。
- **★partial 与 failed 是两种"没完全成功但发布状态不同"的结局**：`Published, partial`=新版本已发布，但**至少一个触发器激活失败**（如连接的应用不可用），**已激活的触发器继续跑，n8n 不会因此撤下发布**，悬停看失败项、再发布一次重试；`Failed to publish`=**没有任何触发器激活**，工作流没在跑，但**已发布的旧版本仍然保留**，可重试。另两态同样是诊断入口：`Published, invalid changes`=改动里没有任何需要发布的触发器；`Published, error`=最近改动有错需先修。→ 判据：**"发布了"要问是哪种发布**——partial 是"半个线上"，监控要按触发器逐个验活，不能只看按钮变绿；failed 时旧版本还在跑，先确认线上是哪一版再决定是否重试。
- **提升层**：工作流（发布状态判读、回滚三步、设置变更单独审计）/ 可复用 Skill（"发布后按触发器逐项验活"清单）。触发词：settings 不产生版本、改设置自动重发布、版本历史干净线上已变、restore 不影响生产、先存档再恢复、24 小时 5 天全量、命名版本不清理、Published partial、触发器激活失败不撤发布、Failed to publish 保留旧版本、invalid changes、published error。
'''
s=s.rstrip()+'\n'+sec
io.open(p,'w',encoding='utf-8').write(s)

# --- ed ---
p2='engineering/wb-execute-discipline/SKILL.md'
t=io.open(p2,encoding='utf-8').read()
assert t.count('version: 3.990.0')==1
t=t.replace('version: 3.990.0','version: 3.991.0')
sec2='''
## r1026B · 起始节点决定可发布形态：改成 Trigger 就不能再当应用/工具/MCP（来源：docs.dify.ai `nodes/start.md` 1,937B / `6afe31f1caae`，2026-12-02 r1026B 轮实拉；逐串命中 `Only User Input workflows can be published as web apps, MCP servers, backend service APIs, or reused as tools` / `Chatflows always start with User Input` / `mutually exclusive on a canvas`；全库该句 0 命中）

- **★起始节点不是"怎么触发"的偏好，而是"能不能对外"的资格**：原文 `Only User Input workflows can be published as web apps, MCP servers, backend service APIs, or reused as tools in other Dify apps`——**改用 Schedule/Integration/Webhook Trigger 启动后，这条工作流就不能再发布为 Web App、MCP Server、后端 API，也不能被别的应用当工具复用**；反过来 `Chatflows always start with User Input`（Chatflow 根本不支持 Trigger）。两种起始节点在同一画布上**互斥**，切换只能右键 `Change Node` 或删掉重建。→ 判据：**"先做成定时任务"和"以后给别人调用"是互斥需求，选型时一次定死**——要对外就先留 User Input 外壳，定时需求放外层调度器去调它；把已有 API 工作流改成 Trigger=静默失去所有对外入口。
- **提升层**：工具（发布形态与起始节点绑定）/ 工作流（对外复用 vs 自动触发的架构取舍）。触发词：Start 节点、User Input、Schedule Trigger、Integration Trigger、Webhook Trigger、只能 User Input 发布为 web app、MCP server、backend service API、reused as tools、Chatflow 只能 User Input、起始节点互斥、Change Node。
'''
t=t.rstrip()+'\n'+sec2
io.open(p2,'w',encoding='utf-8').write(t)
print('ok')
