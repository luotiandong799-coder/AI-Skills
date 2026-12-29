# plugin-market-triage 知识库

> **[kb-split-v2] 2026-12-26 两层索引改造**：原有 53 节 / 101413 B 正文已**逐字外置**到 `kb/` 下 2 个分片（单片 ≤60000 B，节不被切断），本文件只保留原始说明 + 分片索引。查法：先在本表定位片号 → `Grep` 该片 → 读 1 节。原文字未改、只换路径。

## 分片索引

| 片 | 文件 | 节数 | 字节 | 首节 | 末节 |
|---:|---|---:|---:|---|---|
| 1 | `kb/001.md` | 34 | 58,800 | r1159B-1 · manifest 路径三分：替换 / 追加 / 合并（来源：docs. | r1401C-2 · 无凭据通道永远不会被自动选中：抓页面型免费后端只作兜底，生产走 API |
| 2 | `kb/002.md` | 19 | 42,694 | r1431A-1 · 会带来运行时副作用的可选模块，安装器必须"停下来要求人拍板"，不许按  | r1563B-2 · 按加载场景分档初始化：八种 registrationMode，受限模式 |

## r1211A-3 · 装前三分诊：可试 / 待确认 / 停止；“未声明”不是“不支持”（来源：deepseek-plugin.org《A security checklist before installing plugins》6,199 字符 + 《How to choose DSH plugins》6,286 字符，2026-12-10 r1211A 实拉；逐串命中 `Distinguish missing evidence, a need for confirmation, and a clear reason to stop` / `“Not declared” does not mean “unsupported.”` / `Missing information is not proof of harm, but it is a reason to read further or test in an isolated profile` / `A star count cannot replace this evidence` / `run a minimum validation in the correct profile` / `record the plugin ID, original command, profile, relevant configuration, and removal path`）
- **把“装/不装”改成三分诊**：① `可试`——来源、命令、权限理由、回滚路径都清楚，进最小验证；② `待确认`——文档旧、平台未声明、权限理由说不清，先去上游 README/Issue 或隔离 profile 试；③ `停止`——索要密钥、要求关闭保护、来源匿名/临时、命令与文档不符。中间态必须存在，否则“信息不全”会被误判成“危险”或“安全”。
- **“未声明”不是“不支持”，“没发现”不是“审计通过”**：兼容性字段为空只说明目录没登记，不等于平台不兼容；扫描器无发现只说明它没看见，不是代码审计。两者都归 `待确认`，用一次隔离实跑换取运行时证据。
- **最小组合**：首个环境只装“解决当前工作的 1 个插件 + 最多 1 个辅助”，不凑工具箱；每个插件记录 `ID / 原始命令 / profile / 相关配置 / 卸载路径`，高权限插件先在专用 profile 试。
- **装完要有验收任务，不是“没报错”**：在目标 profile 里能看到或调用；完成 README 承诺的最小能力；输出落在预期位置；失败信息足够定位。四项过才保留，不过就卸载并写一句“为什么不适合”，供下次选型复用。
- **凭据只进设置/环境变量**：密钥、cookie、SSH key 不进聊天、命令历史、README 或受版本控制的项目；装前问“配置会不会被记录、卸载后残留什么、有没有更小的可撤销测试 token”。
- → 判据：**先判“证据够不够做决定”，再判“风险大不大”**；证据不足时输出 `待确认` 与下一个取证动作，不硬给“安全/不安全”。
- **提升层**：工具（三分诊与证据清单）/ 工作流（最小可逆安装与验收）/ 可复用 Skill（插件装前检查单）。

## r1211B-1 · 先按运行面分三类：Browser-only / Host-side / Agent-facing（来源：deepseek-plugin.org《Defensive patterns: structured result, cleanup, credentials》6,118 字符，2026-12-10 r1211B 实拉；逐串命中 `Browser-only modifies Web UI rendering; model can't directly call internal logic` / `Host-side runs in Node process; reads config / registers services / exposes endpoints / touches workspace` / `Agent-facing adds new tool schemas that the model can call` / `Ask: can the model actively apply it? No = Browser-only; yes but read-only = Host-side; yes and writes = Agent-facing` / `Risk escalates`）
- **三类的分界不是“功能大小”，是“模型能不能主动施加”**：`Browser-only` 只改 Web UI 渲染，模型不能直接调它的内部逻辑；`Host-side` 在 Node 进程里跑，会读配置、注册服务、暴露端点、碰工作区；`Agent-facing` 新增模型可调用的工具 schema，直接扩大行动面。
- **一句判据定类**：问 `can the model actively apply it?`——不能 = Browser-only；能但只读 = Host-side；能且会写 = Agent-facing。三档风险逐级升高，同一个“主题皮肤”若伸手拿 shell，就是分类错误而不是功能增强。
- **运行面 ≠ 危险能力，两个轴都要看**：运行面回答“代码在哪跑、模型能不能调”，危险能力回答“它碰什么（shell/网络/凭证/工作区）”。只看危险能力会漏掉“只读但能读密钥”的 Host-side；只看运行面会把只改 DOM 的插件当成零风险。
- **装前按类定审查深度**：Browser-only 看渲染范围与是否偷偷发网络请求；Host-side 看配置读取、服务注册、端点暴露与工作区写入；Agent-facing 必须补权限表、参数 schema 与最坏副作用。README 第一行应自报属于哪一类，不自报就归 `待确认`。
- → 判据：**先定类，再定审多深**；把 Agent-facing 当 Browser-only 审，是最常见的漏审路径。
- **提升层**：模型（用“能否主动施加”作分类轴）/ 工具（选品风险面）/ 可复用 Skill（插件装前检查单）。触发词：运行面三分类、Browser-only、Host-side、Agent-facing、can the model actively apply it、只读但能读密钥、装前审查深度。

## r1263B-1 · 插件供应链事件的处置顺序：先隔离与还原、再通知与轮换，最后才澄清范围（来源：Dify 官方《Security Advisory: Dify Cloud Model Plugin Incident》`https://dify.ai/blog/dify-cloud-model-plugins-security-update`（5,000 字符，2026-12-11 发布、2026-12-12 更新，2026-12-12 r1263B 实拉；逐串命中 `Certain model plugins on Dify Cloud were subject to unauthorized modification` / `immediately isolated all affected runtime instances and restored the relevant plugins to verified, secure versions` / `directly notified all potentially affected workspace owners via email` / `advising them to immediately revoke and rotate their API keys` / `check any other systems where the same credentials may have been reused` / `are not affected` / `We will share a detailed post-mortem once the investigation is complete`；全库 `事件处置` 0 命中、`密钥轮换` 12 命中但无"处置顺序"））
- **★事实**：2026-12-08 至 12-10（UTC）Dify Cloud 部分**模型插件被未授权修改**，存在模型提供方 API key 泄露风险；处置动作是"隔离受影响运行实例 → 把插件还原到已验证的安全版本 → 邮件直通知工作区所有者 → 要求立即撤销并轮换 key、并检查同一凭据在别处的复用 → 承诺根因调查完成后发布 post-mortem"。
- **★顺序不能颠倒**：隔离与还原在通知之前，通知在复盘之前；先止血再做事后说明。把公告写得比修复快，等于让用户替暴露的窗口兜底。
- **★范围澄清是公告的必需段**：明确自托管与本地企业版**不受影响**、GitHub 源码与 Marketplace 上的插件**不受影响**。判据：事件公告不写"哪些没受影响"，用户就会把全部资产按受影响处理（或反过来漏掉真正暴露的）。
- **★凭据复用的扩散面**：官方要求不只轮换本平台 key，还要查"同一凭据被复用的其他系统"。判据：轮换是本平台动作，复用检查是扩散面动作；只换一处等于没换。
- **★提升层**：工作流（供应链事件响应五步）／可复用 Skill（公告模板三段：事实·顺序·未受影响范围）。触发词：unauthorized modification、isolate、restore to verified、revoke and rotate、credential reuse、not affected、post-mortem

## r1265B-3 · 兼容层的"整条声明无效即忽略"：不静默截短，也不把叶子目录当根（来源：OpenClaw 官方《Bundles》`https://docs.openclaw.ai/plugins/bundles`（20,044 字符清洗正文，2026-12-12 r1265B 实拉；逐串命中 `An invalid declaration is ignored as a whole with a warning, not silently shortened` / `Whitespace is trimmed and collapsed to single spaces before enforcing the limit of 128 Unicode code points per prompt` / `OpenClaw accepts a string or an array of up to three non-empty strings` / `Declaring the hook's leaf directory directly does not load it` / `OpenClaw sanitizes shell override keys before applying them` / `Only supported stdio-backed LSP servers are runnable; unsupported transports still show up in openclaw plugins inspect`；全库 `not silently shortened` 0、`leaf directory` 0 命中于本条语境））
- **★非法即整条忽略**：推荐提示词每条限 **128 Unicode 码点**、最多 **3 条非空字符串**，先**裁剪空白并把连续空白折成单空格**；**任何非法声明整条被忽略并告警，绝不静默截短**——截短会让作者以为声明生效了。
- **★形态映射要与目录语义对齐**：`commands/`、`agents/`、`output-styles/`、`.cursor/commands/` 都按**额外 skill 根**加载，目录里的 Markdown 直接成为斜杠命令（**不需要另写 SKILL.md**）；hook pack 是**集合目录**，`HOOK.md+handler.ts` 必须放在子目录里、声明 `hooks/` 根——**直接把叶子目录声明成根就不会加载**。
- **★导入设置要先消毒**：兼容层导入 `settings.json` 时会**清洗 shell 覆盖键**（`shellPath`、`shellCommandPrefix`），不是原样应用。
- **★只支持 stdio 的才可运行**：不支持的 LSP 传输仍会出现在 inspect 清单里——**能列出来不等于能跑**；取消一轮或压缩会取消待启动的 LSP，并清理本轮已获取的 server。
- **提升层**：工具（兼容层声明校验）／可复用 Skill（插件市场分诊核对表）。触发词：invalid declaration ignored as a whole、128 code points、leaf directory does not load、shell override sanitized、stdio only

## r1309C-1 · 裁撤要有受控实测：删的依据是"和不用它跑同一模型"的对照，不是"感觉没用"（来源：GitHub `garrytan/gstack`·`README.md`，SHA `12bdc2bb4fc865b0ee49cb368ed095fd77578d16`，2026-12-14 r1309C 经 GitHub MCP 实拉；逐串命中 `We delete what loses` / `gstack tests itself in public against the same model running without it, and deletes the skills that lose` / `/investigate` was removed after a controlled eval found no measurable gain` / `/cso` was removed after a plain "audit this repo for security problems" request named more real security advisories in three tries` / `See the cut list for the numbers and alternatives`；全库 `cut-list` 0 / `删除技能的依据` 0）
- **★对照必须是"同一模型、不装它"**：`against the same model running without it`——增益只能相对"裸模型干同一件事"来测。→ 判据：拿"装了很多技能的自己"和"什么都没装的自己"比；和"别的工具"比等于换题。
- **★两种落选各有判法**：一种是**测了没有可测增益**（`/investigate`），一种是**被一个裸请求三局打平/更好**（`/cso` 被"帮我审一下这个仓库的安全问题"这句普通请求比下去）。→ 判据：一个技能若败给"用户随口说的一句话"，它存在的理由就没了；不必等到"有害"才删。
- **★删要带三样，不是一句"删了"**：数字（对照结果与样本）、替代方案（删掉之后这活怎么干）、可回滚（留在 cut list 而不是蒸发）。→ 判据：**没有替代品的删除是清库存，不是优化**。
- **★淘汰要常态化**：官方把"删"写进介绍页而不是 changelog——意味着每次实测都可能删一个。→ 判据：技能库的健康指标要含"最近删了什么"，只有加没有减的库一定在堆积。
- **与既有条分工**：r1308A-1 管默认连接器准入（成本论证"谁不配默认"）；本条管**已装技能的裁撤依据（受控实测 + 替代品 + 可回滚）**，重叠约 30%。
- **提升层**：可复用 Skill（技能库裁撤流程）／工作流（对照评测）／模型（去掉拖累触发的技能）。触发词：delete what loses、controlled eval、no measurable gain、plain request beats it、cut list、替代方案、只有加没有减。

## dshmarket · 安装运维与修复治理（合并自 1.89.1 README.md L113-203，2026-12-29 插件本地化；来源逐行摘证）

### 宿主感知过滤与源纪律（README L162、L190-197）

- 兼容过滤：条目卡片显示 `engines.dsh` 或锁步 `@deepseek-ai/dsh-*` peer 声明的 DSH 版本要求；兼容过滤只隐藏「已确认与运行宿主不匹配」的条目。
- 未声明、畸形或拉不到的要求保持「未知」并继续可见（unknown and visible），不误杀。GitHub-only 条目读取链接包 manifest（含 monorepo 子目录）；Release 下载读所选 release 标签；公开 manifest 事实有缓存，兼容性对照运行宿主评估。
- 安装源仅限 curated registry（awesome-dsh-plugin 目录所列来源），其余一律拒绝。
- 构建脚本默认禁用（pnpm ≥10），放行一个构建脚本 = 逐包的显式选择。
- Terminal/CLI-surface 插件在装进 web profile 前给旗帜提醒。

### 备份 / 恢复协议（README L170-173、L198-199）

- 导出 profile 插件清单与配置为可读 JSON；可在别的机器导入；可存 WebDAV（每日自动备份）或走私有 GitHub Gist 同步。
- restore 语义：merge（备份之后装的插件保留）+ 先验证再写 + 失败回滚。
- 「What changed」：每个有更新的插件行附 release notes；版本对不齐时展示 commits。
- 不处理的更新通知可忽略到本次 boot 结束；作用域限运行宿主——重启后提醒会回来，忽略不等于关闭提醒。
- 安全：备份可能含 profile 凭据——导出/上传前 UI 告警；WebDAV 同步仅 https、拒绝私网目标、不在浏览器存密码；Gist 认证请求直连 api.github.com，令牌绝不发给公共 GitHub 加速服务；restart 端点要求直连 loopback 客户端、转发请求拒绝。

### 恢复页协议（README L178）

- DSH 启动是全有全无：一个插件加载失败会停掉整个进程，市场自己的 UI 随宿主一起死。
- 失败提示提供「Adjust plugins」：被 DSH 点名的插件标红且默认不勾选，由用户选择下次启动要启用的集合；选择经市场的 toggle 同款 `cordis.patch.yml` 行写出（禁载体另加 `dsh.profile.bundles`），然后重试 boot。
- 页面由脱离的 restart helper 在原有轮询地址上独立服务——宿主不在也能工作；直接打开该 URL 会渲染同页面的独立版本；DSH 正常启动时这一切不出现。

### 恢复页 AI fix 流程（README L184）

- 一键复制「诊断驱动的修复 prompt」（错误/告警/顺序冲突＋保守范围指令），贴进一个新会话再决定是否发送。
- prompt 首先要求 agent 检测自己是否就是运行该 profile 的 harness：若是，则硬禁止改动 live 组合、升级/重启 harness 或核心包、重装依赖；改为写幂等 `apply` 脚本＋`rollback` 脚本，由用户在外部终端执行并把输出贴回来。

