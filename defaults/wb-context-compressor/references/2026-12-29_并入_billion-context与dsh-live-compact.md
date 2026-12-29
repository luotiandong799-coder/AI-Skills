# 插件并入移植记录：billion-context@0.1.219 × dsh-live-compact@1.3.5（2026-12-29 方法本地化）

来源：`~/.dsh/profiles/desktop/node_modules/billion-context/README.md` L75-92、L620-661、L722-757；`dsh-live-compact/README.md` L45-46、L300-320、L356-381。
正文新增两节：会话折叠协议（billion 源）、Penro 三层折叠策略（live-compact 源）。

## A. billion 会话身份纪律（协议语义全文，自托管代理专属）

- key：客户端自报的 conversation value 逐字作键（src/session-id.ts），不哈希、不拼 protocol/upstream/api-key 维度（这些中途会变，正是 #280/#286 状态孤儿的根因）；id 只在代理内部用，永不上送上游。
- 取值顺序（first hit wins）：插件头 x-bili-plugin-conversation（须与 x-bili-plugin 标记头同现）→ 各客户端头（x-claude-code-session-id / x-grok-session-id / x-mavis-session-id / x-opencode-session-id）→ 通用头（x-session-affinity / x-acp-session / x-session-id / x-opencode-session / session-id）→ body 字段（session_id / metadata.session_id / prompt_cache_key，后者优先于内容指纹）。
- 已知客户端：Codex（body.session_id / turn-metadata thread id）；OpenCode（x-opencode-session-id）；Claude Code（x-claude-code-session-id）；omp 经插件盖章 prompt_cache_key；pi 裸连无信号。
- omp 注意点：默认 anthropic-messages 走 Cowork transport 不经代理 fetch 层 → prompt_cache_key 不盖章（盖章会漏进 Anthropic 严格 schema 导致 HTTP 400）；launcher 默认导出 PI_PROXY_ANTHROPIC 指回代理（除非自设）；advisor 后台流（第二模型 turn-reviewer）必须带自己的 identity——在 omp models.yml 该 provider 条目设 compat.supportsPromptCacheKey: true，否则两个模型流混进同一 ledger（refs DEAD、fold 漂移、计量串音，#5567 腐败模式）。
- 无头客户端前缀亲和（src/prefix-affinity.ts）：重放历史从头逐字节复现该会话消息链才算重挂，否则得到确定性 pfa-… 新会话；恢复的对话重挂自身（代理重启后也行）；同开场白的新任务不继承他会话；完全无可用信号直接 400，不默默串会话。
- 上游转发：只转发客户端已供的 identity 值（如 body session_id → x-session-id），代理从不自造。
- child 会话（#1333/#1362）：出生登记 parentConversationId，代理记录只读 derivedFrom 链接；decompress/search_context 沿父链回退取 child 自己没见过的内容（cycle-guard、深度上限 8）；不复制内容进 child、父永不被改；父未知则 child 从零开始。
- 并发建议：显式 id 客户端可并发安全；无头多 agent 用客户端插件盖章或显式 x-acp-session，否则依赖前缀亲和分离任务。

## B. billion 存储运维（代理型场景专属，不进默认路径）

结论先置：以下 backup/gc/repair/单写者纪律只适用于自托管 billion-context 代理 sessions 目录的运维，与本技能默认压缩路径无关；仅当确实在运维该代理存储时才启用本节。

- GC 会话清理：opt-in（BILI_SESSION_GC=1；默认关——会话文件是用户数据，不做静默删除）。启用后 boot + 每小时清扫；删除须双条件同满足：超 BILI_SESSION_GC_MAX_AGE_DAYS（默认 7 天）且从未压缩且最新请求体 ≤ BILI_SESSION_GC_MAX_TOKENS（默认 1M token）；压缩过的会话永不清；每次删除 audit-logged。
- storage CLI（免代理，谁持有 sessions dir 谁可跑）：sessions ls（id/标签/解码大小/最近更新/storage 状态）；sessions rm（全删，含媒体引用计数释放，之后 --no-vacuum 跳过收缩）；sessions archive（导出 archive/archive.jsonl + 清行，tombstone 留标签与身份）；sessions restore；sessions foreign-blocks（列出覆盖内容不属于本 transcript 的压缩块，dry-run 默认，--apply 可逆归档、--restore 单项回）；storage gc（--dry-run 先出清扫计划）；storage backup；storage repair。
- backup：online-consistent index.db 快照 = VACUUM INTO 到 sessions 目录的 backups/ 子目录——不重写源、无独占锁、代理运行中安全；快照过 quick_check 才算数；只留最新 N 份（默认 3）。
- repair --from f.db：先验源（quick_check + 可读会话）→ 原 index.db 就地隔离 index.db.corrupt-时间戳（证据保留）→ 还原（源无未 checkpoint WAL 就字节复制，否则 VACUUM INTO 快照，源文件都不动）→ 换入前验 session 数、换入后再验；无 --from 则逐行 salvage 到新迁移 schema（坏页二分到单行；坏 overflow cell 置空该列、该行其余存活）。两路换入在另有活进程持 index.db.lock 时拒绝。
- 单写者纪律（#7156 事故教训）：每个 sessions dir 恰好一个长驻 bili 进程；第二个活写入者 = 损坏模式（3.2GB index.db 腐蚀、手工手术才救回）；所有 storage 命令检测到外来活写入者即拒绝而不是竞争；backup 上计划跑（唯一保留状态就是 retention flag）。
- vacuum：--vacuum full 是离线操作（O(db size)、独占写锁、多 GB 库分钟到几十分钟、SQLite VACUUM 原子不可拆），代理服务中会饿死其写入 → 检测到活进程直接拒绝（CLI exit 1 / HTTP 409），先停代理再跑；在线缩容用 --vacuum incremental（短事务逐段回收，仅对旧 auto_vacuum=INCREMENTAL 文件有效）。
- index.db 布局：新版建库用 auto_vacuum=0（页布局对齐 opencode：13 并发写者 9.55GB 零损坏）；旧 INCREMENTAL 布局每次回收都移页重写页映射，#8210（双写者负载下页映射损坏、约 12h 写入丢失）是退掉的场证；存量库一次性手动转换：全副本升级 → 停代理 → gc --vacuum full → 验 PRAGMA auto_vacuum=0 + integrity_check ok → 重启；所有 bili 副本必须同携带该默认的版本（旧版开库会重新武装 INCREMENTAL 并把已转 0 布局转回去）。

## C. live-compact 三层策略全文（README L300-320 证据）

- L1 ingress 归档：工具结果进入会话前先判断预期缓存节省是否覆盖回读成本；命令/后台任务/MCP 输出按当前输入量、缓存费率、历史回读情况动态判断；主动读文件超过 12,000 token 才考虑归档、错误结果动态门槛至少 8,000 token、超 200,000 字符可直归档且预览必须更短；预览保留诊断位置或结构化样例；归档失败原样传递。
- L2 localCut 轮中/轮末小切：按实测变化修正用量与工作池累计租金，本地卡片不计入模型摘要输出；卡片 [shadow:cut:…] 与工具调用编号可回读备份；本层不增加模型请求。
- L3 Penro 阶段折叠：划算或窗口紧张时才在模型请求尾附加临时 live_compact_notice；模型可单独调 live_compact_context 以 fold 合并已完成阶段或继续回答；折叠消耗模型回合；原文先入 Shadow，再把摘要与 penro_directory 写入会话。
- 范围纪律：提醒按当前上下文顺序列工作组 r 与摘要组 x，相邻同类组先合并估算、剔除连最小检查点都达不到净减的区间；没有可折叠区间不发提醒；每项实际净减 ≥256 token 与 ≥原段 1% 取较大值；一次提交 1–8 项、按列出顺序、同类条目间不跳项、不把一项终点延伸到未列组（可能越过用户消息）；写入前校验失败且授权仍有效可重试一次。
- 小切卡只合并相邻、原文完全相同的用户消息的重复高亮；带序号的用户原文与逐来源覆盖检查保留；Spine extract. 标题只显示一次；其他角色相同文本不能替代明确用户约束；多段阶段折叠除逐段检查外，归档前还要检查合并后的待办状态，避免删掉完成记录后旧未完成清单复活。
- 数值表修订：latest/experimental 在 650 估算 token 预览预算内优先保留可逐行核验的 JSON/嵌套数组/NDJSON，无需后续点名；范围为从 0 起算的闭区间，{{i}} 行下标、{{rows:0}} 指嵌套表；单行键或宽度不同则附该行原文与回读行列；放不下时窗口允许就留原文，否则标缺口给原文指针；小切与阶段折叠优先保留最近数值工具组，累计 ≤窗口 1/8 且 ≤24,000 估算 token。
- 同一来源可核验变化按表轮流展示本次行/字段/短向量/上下文，最多 256 估算 token；Partial 表示仅列部分变化；presentationMeta.liveCompact.table 声明 { version: 1, id, revision, base: { revision, callId }, dependsOn }，只有前版/依赖/原文全过核验才给完整差量、按原数组下标从后往前应用；各版原文可独立回读。

## D. live-compact 模式选择实测表（README L356-381 证据，v1.2.0 对照）

| 工作场景 | 建议设置 | 实测 |
| --- | --- | --- |
| 单步长输出模型（DeepSeek-V4.1-Flash 未缓存/缓存价差 50×、GLM-5.3 Flash 等）建前端 UI | 保持 localCut: true（默认，三层融合） | 16K 触顶 3 次/1 次 → 0；DS 384/391（+61）、GLM 378/391（+11） |
| 128K 多轮长日志排障（需跨轮保留早期报错） | 保持 localCut: true | 默认组 24/24；DS 后端折叠 19→10、按用量折算费用 -15.4%、耗时 -38.7%；STEP-5 276/276 |
| 单步短、未触顶模型（STEP-5 等）做中短程（85K 以下）前端精细 UI 构建，或对账/调研需尽量保留早期连续前缀 | localCut: false | STEP-5 关小切 386/391 vs 默认 383/391；5,089.4s → 3,813.7s（-25.1%） |

- 补充：后端优先未缓存输入时，HY4 Flash 与 GLM-5.3 Flash 两模式都过 276/276，关小切用量更低；关小切仍允许动态归档与阶段折叠；三模式都保留官方压力大压缩与模型切换压缩；已生成卡片不因切换被删。
- 开关（插件运行时绑定，不迁为默认项，仅记录）：SPINE_LOCAL_CUT / SPINE_INGRESS_OFFLOAD / SPINE_STAGE_FOLD / SPINE_MID_TURN / SPINE_INGRESS_MIN_TOKENS；ingressOffload 与 stageFold 默认开可关；ingressMinTokens 默认 0；foldConservatism=auto/standard/light/正数倍率（auto 下轻量模型成本倍率 2）；activeWorkHysteresis 控活跃工作触发倍率（paper-v1 固定 2）；dsh-live-compact stats --json 看各层累计。
- 推理前缀保护：appendOnlyReasoningGuard: auto 生效时 L2/L3 暂停（不改写已发给模型的历史），L1 仍可在新结果首次进入上下文前归档；engineMode 换引擎不解前缀保护。
- 前缀保护下的 append-only-pressure：仅对单段纯文本成功命令（明确退出码 0）、搜索、文件列表（及纯列表子调用的 run_code）且预计至少省一半时允许提前归档，reason=append-only-pressure；不降低文件读取/错误结果/ingressMinTokens 下限；路由不一致、窗口或输出预留不明、预览仍触线时沿用原策略。

## E. 实测背书数字（README L45-46 证据，用于说服而非复测）

- v1.3.0 前后端双模型 52 题（HY4 Flash + GLM-5.3 Flash，1,334 项）：整题 42/52→45/52；检查项 1,315→1,323/1,334（99.18%）；总输入 -13.40%（144.28M→124.95M）；未缓存输入较原版 -49.01%、较 v1.2.0 再 -28.95%（HY4 -60.43%）；KV 缓存命中 90.61%→94.47%（+3.86pp）；原生有损大压缩 12→0 次。
- 论文对齐三模型 618 轮全量完赛（arXiv:2612.27532 §4.1，128K 强压窗口）：总输入 -6.2%、提速 -11.1%、原生大压缩 23→4；Multi-step SWE 三模型双方均未过严格 1.0 二值门禁（0/9），诚实登记不夸大。

