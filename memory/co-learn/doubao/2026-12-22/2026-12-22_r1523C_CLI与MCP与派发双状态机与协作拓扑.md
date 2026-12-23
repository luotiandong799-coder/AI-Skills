### r1523C CLI与MCP与派发双状态机与协作拓扑 — 22 站实拉台账

| 站点 | 链接 | 状态 | 字节 |
|---|---|---|---|
| dify | https://dify.ai/blog | 200 | 431065 |
| n8n | https://docs.n8n.io/ | 200 | 521573 |
| langflow | https://docs.langflow.org/ | 200 | 45779 |
| activepieces | https://www.activepieces.com/blog | 200 | 146245 |
| make | https://www.make.com/en/blog | 403 | 5173 |
| pipedream | https://pipedream.com/docs | 200 | 183600 |
| anthropic_skills | https://www.anthropic.com/news/skills | 200 | 532268 |
| skills_sh | https://skills.sh/ | 503 | 91 |
| skillsmp | https://skillsmp.com/ | 403 | 5213 |
| fullstackskills | https://fullstackskills.com/ | 503 | 91 |
| skillhub | https://skillhub.tencent.com/ | 200 | 336701 |
| xiaxiaobao | https://xiaxiaobao.aliyun.com/ | 失败(ConnectionError) | 0 |
| agentmore | https://agentmore.bigmodel.cn/ | 200 | 6954 |
| dlai | https://www.deeplearning.ai/the-batch/ | 200 | 147611 |
| gh_trending | https://github.com/trending | 200 | 606400 |
| gh_ai | https://github.com/topics/ai | 200 | 544870 |
| openclaw | https://docs.openclaw.ai/releases/ | 200 | 248230 |
| agentskills | https://agentskills.io/ | 503 | 91 |
| waytoagi | https://waytoagi.com/ | 200 | 378875 |
| deepseek_plugin | https://deepseek-plugin.org/ | 200 | 117714 |
| hf_blog | https://huggingface.co/blog | 200 | 312160 |
| modelscope | https://modelscope.cn/ | 200 | 145504 |

成功 16/22；失败：make, skills_sh, skillsmp, fullstackskills, xiaxiaobao, agentskills

### 本轮落地（4 点）
| 技能 | 版本 | 行数 | 独有点 | 提升层 |
|---|---|---|---|---|
| `engineering/wb-agent-native-cli` | 1.17.0→**1.17.1** | 189→196 | CLI+Skill vs MCP 四判据：参数合规（约束解码 vs 手拼 shell）／管道扇出（MCP 每调一次独立往返）／接入门槛（能开终端即接入）／常驻代价（MCP 预载全部 schema 付 token 税）；CLI 路线必须配 Skill 手册，否则模型凭记忆猜命令 | 工具 / Skill |
| `engineering/agent-event-wiring` | 1.18.16→**1.18.17** | 417→424 | **事务性发件箱**：状态更新与待派发命令同事务提交 + 后台扫描执行（防"已标运行中、进程未启动"的僵尸任务）；**Dispatch ID**：每次重派颁发新 ID，过期 ID 回报直接丢弃（防复活 worker 覆盖新成果）；重试本身产生重复派发，故两者必须并用 | 工作流 / 工具 |
| `agent/agent-guild` | 1.215.2→**1.215.3** | 377→385 | RPC 执行树 vs 持久信箱：worker 遇缺信息应**就地挂起等队友回信**而非冻结退回协调者；RPC 会让协调者变中继、主线程上下文膨胀、worker 间不能互通；信箱代价是路由/排队/挂起唤醒生命周期；选型判据=是否需要"边做边问" | 工作流 / Skill |
| `defaults/ci-context` | 2.31.10→**2.31.11** | 259→267 | 跨 harness 切换按 **(harness, 原生会话 ID, 游标)** 增量续接：新会话重放历史会废掉前缀缓存并重读仓库；续接前看缓存 TTL（分钟~小时），超 TTL 改"新会话+读进度文件" | 工作流 / 工具 |

### 判重记录（双键）
- `信箱` 已见于 `wb-subagent-delegation`/`gateway-hardening`，但均为"消息通道设计"，非"RPC 树 vs 挂起唤醒拓扑"；本条以执行拓扑为轴，增量 >40%，落 `agent-guild`。
- `发件箱` 在 `agent-event-wiring`/`ei-reliability` 仅作名词出现（事件投递），本条补"派发"轴向（僵尸任务 + Dispatch ID），判为可合并增量。
- `游标` 在 `agent-event-wiring` 已有 r1400A-2/r1514A-2（事件回放与投递水位），本条是"跨执行体的进度游标"，不同轴，落 `ci-context`。
- langflow `concepts-playground`（Tweaks 一次性运行期覆写、exposed fields 白名单、请求级变量）→ 与 `gateway-hardening` 的 tweaks/一次性覆盖重叠 >60%，**弃**。
- `round-the-clock-agent-teams`（分层协作 + 职责拆分 + 按需启动，缓解上下文与注意力瓶颈）→ 与 `wb-subagent-delegation`、本条 C-3 拓扑条重叠 >60%，**弃**。
- n8n/langflow/openclaw/HF/modelscope/gh_trending → 本轮实拉无新增可落地量，**弃**。

### 复核
- 四个 `## r1523C-*` 小节逐串引用原文，且对"工程负担/代价"作了如实表述（信箱需编排层管路由排队唤醒；RPC 树适合独立子任务）。
- 版本：wb-agent-native-cli 1.17.1/196、agent-event-wiring 1.18.17/424、agent-guild 1.215.3/385、ci-context 2.31.11/267，全部 <500。
- 编号 C-1..C-4 已校正（agent-guild 那条由 C-1 改为 C-3）。

### 功能套件体检
- `wb-context-compressor`：C-4 的"跨 harness 会话-游标登记"属交接策略，与压缩器的"窗口内压缩"边界清晰，不并入；套件维持 3 个核心，无增删。
