# ci-context 细则下沉（SKILL.md 正文预算内留索引行，原文在本文件）

## §r001 · 十、前缀缓存是块级链式哈希 + 有序驱逐 + 隔离维度（CI · r751B 2026-11-15 实拉，四独立域交叉）


> **换道说明**：豆包自留地 `defaults/wb-context-compressor`、`engineering/wb-execute-discipline` 已有「能缓存就缓存／SGLang KV cache+RadixAttention 更快更便宜」等**口号级**命中；本轮不重复性能口号，改取**推理引擎块级机制层**（哈希构成／驱逐顺序／隔离维度／精确前缀硬边界），与 §四 r715B「API 计费层提示缓存」、§六 r738B「cached_tokens 不减窗口压力」分工。

### r751B-1 ★ 缓存键是「块内 token + 全部前缀 token」的链式哈希，中间插一个字后面全失效
vLLM 官方逐字「每个 KV 块可以通过**块内的标记以及块前缀中的标记**唯一标识」「`hash(prefix tokens + block tokens) <--> KV Block`」「将逻辑 KV 块映射到它们的哈希值，并维护一个包含所有物理块的**全局哈希表**」「此设计实现了自动前缀缓存，**而无需在 KV 块之间维护树结构**」；infra.bea.ai 逐字 "Standard prefix caching has a strict limitation: **only exact token-by-token matches from the beginning can be reused**. If shared text appears in the middle, or prompts are similar but not identical, **no reuse happens**"（并给 `[System]+[Doc]` 与 `[Doc]+[System]` 换序即零复用的例子）。
- **判据**：① 稳定公共内容**必须前置且连续**，动态内容（时间戳／用户 ID／检索结果）只能放末尾；在稳定块**中间**插入任何变化内容，自断点起所有后续块哈希全变，命中率归零。② 「前缀看起来一样」不构成命中证据，验收按**实际 cached_tokens／命中块数**记，并连前缀深度一起报。③ 与 §四 r715B 分工：那条是 **API 计费侧**「渲染后完整前缀」，本条是**引擎侧块级哈希**；同向但层级不同，不可互相替代。

### r751B-2 ★ 驱逐是有序三级策略，命中率不是「前缀相同就一直命中」
vLLM 官方逐字「当没有空闲块时，我们将驱逐**引用计数**（即，当前使用该块的请求数量）**等于 0** 的 KV 块」「如果有多个引用计数等于 0 的块，我们优先驱逐**最近最少使用的块（LRU）**」「如果有多个块的最后访问时间相同，我们优先驱逐**位于最长前缀末尾的块**（即，其前面有最大数量块的块）」「此驱逐策略有效实现了与 [RadixAttention] 中**完全相同的策略**，该策略优先驱逐前缀树中引用计数为零和最近最少使用的**叶节点**」；infra.bea.ai 逐字 "Shared blocks use **reference counting** — they're only freed when **no request or cache entry** references them" / "When GPU memory is full, evict the **least recently used** (LRU) cached prefixes"。
- **判据**：① 三级顺序是硬的（refcount=0 → LRU → 最长前缀尾块），**在飞请求持有的块不可驱逐**；由此命中率由「在飞请求数 × 显存水位 × 公共前缀深度」共同决定，而非纯前缀相似度。② 报缓存健康度须连 **refcount／内存水位／命中块数／前缀深度** 一起报，单报百分比不可归因。③ 最深的个性化尾块优先被淘汰是设计选择——公共前缀天然留存；与 §六 r738B「cached_tokens 上升≠窗口压力下降」分工（那条管计费 vs 上下文窗口，本条管命中率的物理成因）。

### r751B-3 ★ 复用与隔离是同一套哈希策略的两面：键里必须带身份/权限维度
vLLM 官方逐字「**多 LoRA 服务**：我们可以简单地让每个 KV 块的哈希值也**包含请求查询的 LoRA ID**」「**多模态模型**：我们可以使用不同的哈希方法来处理不同模态输入的缓存。例如，对图像使用**感知哈希**来缓存**相似**的输入图像」；AIInfraGuide 快照逐字「要留意**多租户环境下的隔离**——vLLM 提供 **cache_salt** 等机制，避免不同租户/权限的请求意外命中彼此的缓存**造成信息泄露**」「把公共内容前置才能命中」。
- **判据**：① 缓存键必须包含**会改变 KV 的身份维度**（LoRA ID／adapter／租户／权限），漏一个就是跨租户误命中＝信息泄露面；启用前缀缓存前先列全这些维度。② 多模态**感知哈希是近似匹配**，与离散 token 的精确哈希语义不同 ⇒ 图像侧「命中」不能按文本侧等价性验收，须单定相似度阈值与误命中检测。③ 精确前缀是硬边界；CacheBlend（重算分歧 token）／Prompt Cache（预定义模块固定位置编码）／语义缓存（整响应跳过推理）是各自的近似复用，**不得混用命中口径**；与 §九 r746B「检索评估与答案评估分开」同构（不同层的命中不可互相背书）。

**提升层**：上下文工程 / 缓存治理。触发词：块级链式哈希、hash(prefix+block)、全局哈希表、refcount=0 才驱逐、LRU、最长前缀末尾块、RadixAttention 叶节点等价、公共内容前置、精确前缀硬边界、cache_salt、LoRA ID 入哈希、感知哈希、命中率不可单报。

### r751B 来源与判非（逐字核验，2026-11-15）
- `https://docs.vllm.com.cn/en/latest/design/automatic_prefix_caching.html`（**vLLM 官方文档中文镜像**《自动前缀缓存》，页内 edit 链接指向 `docs/design/automatic_prefix_caching.md`；**WebFetch 200 全文逐字**：PagedAttention 块／hash(prefix+block) 一对一映射／全局哈希表／三级驱逐策略／与 RadixAttention 等价／多 LoRA 哈希含 LoRA ID／多模态感知哈希）— **第一独立域（官方文档）**。
- `https://infra.bea.ai/guide/inference/engine-internals/prefix-caching`（Inference Systems，**2026-10-22**，10 min；**WebFetch 200 全文逐字**：块级共享／reference counting／RadixAttention radix tree 最长匹配／LRU／命中率表／多轮前缀／精确前缀严格限制／CacheBlend 重算分歧 token 20-50%／参考文献 SGLang arXiv 2312.07104）— **第二独立域（教学站一手，立场登记）**。
- `https://docs.vllm.tw/en/latest/design/automatic_prefix_caching.html`（vLLM 繁体镜像）、`https://caomaolufei.github.io/AIInfraGuide/inference/.../23-prefix-cache-与-radixattention`（AIInfraGuide：**WebFetch 返回 `404 - 页面未找到`**，逐字内容按 **WebSearch 快照**引用，未冒充一手）、`http://theneuralbase.com/attention-mechanisms/learn/advanced/radixattention-prefix-caching`（The Neural Base，Verified April 2026，团队校对注）— **第三、四独立域交叉（镜像／指南／教学，不作唯一结论来源）**。`https://docs.vllm.ai/en/latest/design/automatic_prefix_caching.html` **WebFetch 重定向到 `/contributing/` 页（非目标文档）**，如实登记，未冒充英文官方一手；中文官方镜像逐字内容与繁体镜像一致。
- **判重换道**：`RadixAttention` / `prefix caching` / `KV cache` / `prefill` / `TTFT` / `驱逐` 既有命中逐条核归属——`defaults/wb-context-compressor`（**豆包自留地**：3792「能缓存就缓存（语义缓存+prefix caching 双重优化）」、4463「SGLang KV cache+RadixAttention 更快更便宜」、1624「推理轨迹压缩进 KV cache」）、`engineering/wb-execute-discipline`（**豆包自留地**：缓存经济账／KV cache 二次复杂度／Min-Seek）、`engineering/wb-release-maintain`，均为**口号级或异命题**；`KV 块` / `cache_salt` / `radix tree` / `前缀树` / `LoRA ID` / `感知哈希` 全库 SKILL.md **0 命中**，`引用计数` 1 命中在豆包自留地 ⇒ 按 rules/07 四态判「**换道取机制层**」，不新建并行层、不搬性能口号。与本技能 §四/§六/§八/§九 结论不复用；豆包自留地 WB **0 落地**。
- **未采纳**：具体 TTFT 百分比与命中率表数值（90%+／50-80%／0%）仅作时点快照登记、不作普适工程事实；`enable_prefix_caching=True` 等 API 参数、vLLM V1 版本开关、PagedAttention 显存分页实现、GPU 型号与显存配置——属产品绑定与运维细节。

## §r002 · 十一、服务端 context editing 的运行期语义：清除不是压缩，验收要带预览与回执（CI · r755B 2026-11-15 实拉，四独立域交叉）


> **换道说明**：豆包自留地 `defaults/wb-context-compressor` §4753 已有「服务端清除优先于本地修剪」+ `trigger = max(50000, floor(contextWindow*0.3))` / `keep=3` / `clear_at_least` / `clear_tool_inputs:false` 的**参数推导式与缓存口径**，`engineering/wb-execute-discipline` §3789 有「context editing=选择性移除 stale 上下文」口号。WB **0 落地**这两个文件、不搬参数推导式；本轮取**运行期语义与验收协议层**：removal 与 summarization 是两种不同动作、五个参数各改不同的面、清除破缓存的预览/回执三件套、型号代际默认分裂。与 §四 r715B（API 计费层提示缓存）、§六 r738B（工具面四压力源分流）、§十 r751B（引擎侧块级链式哈希）分工明确。

### r755B-1 ★ removal ≠ summarization：官方把 compaction 定为主策略，editing 只是「需要细粒度控制删哪些」的场景
Anthropic 官方《Context windows》逐字「For long-running conversations and agentic workflows, **server-side compaction is the primary strategy for context management**」；官方《Context editing》德文页（WebSearch 快照逐字）「Für die meisten Anwendungsfälle ist **serverseitige Compaction die primäre Strategie** … Die Strategien auf dieser Seite sind nützlich für **spezifische Szenarien**, in denen du eine **feinere Kontrolle darüber benötigst, welche Inhalte gelöscht werden**」。两策略带日期版本：`clear_tool_uses_20250919`（清工具结果）与 `clear_thinking_20251015`（清 thinking 块），beta header `context-management-2025-06-27`，「每策略可以独立配置」；清除机制逐字「Bei Aktivierung löscht die API automatisch **die ältesten Tool-Ergebnisse in chronologischer Reihenfolge**. Die API ersetzt **jedes gelöschte Ergebnis durch einen Platzhaltertext**, damit Claude weiß, dass es entfernt wurde」；certsafari 教材快照逐字「**Context editing works by removal, not summarization.** You set rules, and once a threshold is crossed the API clears specific content **before the prompt reaches Claude**」。对照 compaction：官方《Context editing》同页把客户端 SDK compaction 定义为「**Generiert eine Zusammenfassung und ersetzt den vollständigen Gesprächsverlauf**」，而服务端清除「**wird angewendet, bevor der Prompt Claude erreicht**」，且「Your client keeps the **full unmodified history** — there is **no client state to synchronise**」（GitHub 一手整合逐字）。
- **判据**：① 先按 §六 r738B-1 定位增长来源，再判「这次能不能用 removal 而非 summarization」——removal 只动被规则命中的那些块，未命中部分保持**原文与原有前缀**；summarization 把整段历史改写成摘要，**丢失面不可预测**。两者都不可逆，但 removal 的丢失面**可枚举**（哪几个 tool_use/result、哪个时间段），验收可按枚举项逐条核对；② 「清除」与「压缩」不是同义词，把 clear 当 compact 配置会预期错恢复行为；③ 客户端保留完整历史、服务端在 prompt 到达模型前清除 ⇒ 「模型说没看到、但我本地还在」是**设计不是 bug**，排查这一层再查检索或截断；④ 官方把 compaction 定为主策略 ⇒ 只在「工具结果占增长且需按工具粒度保住一部分」时上 editing，不要反过来把 editing 当默认。与 §五 r732C-3「压缩不可逆、原始轨迹先落盘」分工：那条给可恢复性正解，本条给运行期策略分层与丢失面可枚举性。

### r755B-2 ★ 清除是带触发条件的规则，五个参数各改不同的面；默认值随型号代际分裂
GitHub 一手整合《Compaction & Context Editing Reference》（标注 facts verified against platform.claude.com and anthropic.com **2026-08-30**）逐字参数表：`trigger` 默认 **100,000 input tokens**（阈值，单位 `input_tokens` 或 `tool_uses`）、`keep` 默认 **3 tool uses**（「Most recent tool-use/result pairs preserved」）、`clear_at_least` 默认 **none**（「Minimum tokens cleared per activation — **the cache-economics knob**」）、`exclude_tools` 默认 none（「Tools whose results are never cleared」）、`clear_tool_inputs` 默认 **`false`**（「Also clear the tool *call parameters*, not just results」）。Go 库 `dive/llm` 类型定义（WebSearch 快照逐字）补运行期硬语义：「**If the API can't clear at least the specified amount, the strategy will not be applied.** This helps determine if context clearing is worth breaking the prompt cache」；`keep` 单位随策略分（tool_uses / thinking_turns，`"all"` 可保留全部 thinking）；`clear_tool_inputs` 逐字「By default (**false**), only the tool **results** are cleared **while keeping the original tool calls visible**」。组合顺序是硬约束：「When **combining strategies, thinking-block clearing must be listed first**」。默认行为按型号代际分裂：「**Opus 4.5+ and Sonnet 4.6+ keep all prior thinking; earlier Opus/Sonnet and all Haiku models keep only the last turn**」；certsafari 教材快照补「On Fable 5.1, Opus 5.5, Sonnet 5.5 and Haiku 5.5, **server-side context management never invalidates thinking blocks**」而「**Editing earlier turns yourself on the client can invalidate the thinking in every later assistant turn**」。LangChain 官方 `ClearToolUsesEdit` reference（**WebFetch 200 全文逐字**）给出第三方镜像实现：「This strategy **mirrors Anthropic's `clear_tool_uses_20250919` behavior** by replacing older tool results with a **placeholder text** … **preserves the most recent** tool results and can **exclude specific tools**」，并支持 `trigger: {fraction: 0.8}` / `keep: {fraction: 0.3}` 按模型上限比例配置。
- **判据**：① 配置不能只写 `type`，`trigger / keep / clear_at_least / exclude_tools` 四项须显式声明并各配一条回归用例——`keep=3` 是最小上下文连续性保障（指代「那个文件」「第二次」的最近几轮），`exclude_tools` 应至少含记忆 / 权限相关工具；② `clear_tool_inputs` 决定被清的是「结果」还是「结果+调用参数」，两者对后续可追溯性差别很大，默认 false 时调用参数仍在历史里，**别把它当成整条调用已消失**；③ 换型号会**静默改变 thinking 保留默认值**，参数族必须标型号与日期（与 §四 r715B-2「同一应用跨型号升级会静默改变可缓存性」同构，此处落到清除面）；④ `clear_at_least` 不达标则策略整体不应用 ⇒ 「配了没生效」先查是不是最小清除量没满足，而不是查阈值；⑤ 官方原文提示 `clear_tool_inputs` 的真实类型可接受布尔**或指定工具名数组**（docs 散文只写布尔形态）⇒ 跨实现移植时先核类型契约，别照抄散文。

### r755B-3 ★ 清除破缓存：上线前预览、上线后读回执，把「省下的 token」与「一次 cache write」并报
GitHub 一手整合逐字：「**Clearing invalidates the cached prefix from the clear point onward. Each activation costs a cache write on the next request.** Therefore **set `clear_at_least`**. Without it, a trigger can fire and clear a trivial amount, **paying a full cache re-write to save a few hundred tokens**」；「Thinking-block clearing is the mirror image: **keeping** thinking preserves the cache; **clearing** it invalidates at the clearing point. `"all"` is the cache-optimal setting」。验收三件套逐字：① **回执**「Responses report what was applied: `{"context_management": {"applied_edits": [{"type": "clear_tool_uses_20250919", "cleared_tool_uses": 8, "cleared_input_tokens": 50000}]}}`」，Go 类型定义另给 `OriginalInputTokens`（「useful for calculating token savings」）；② **预览**「`count_tokens` **accepts the same `context_management` block** and returns both the post-clearing `input_tokens` and `context_management.original_input_tokens`」（例 70,000 → 25,000）；③ **配对 memory tool**「Claude is **warned as context approaches a clearing threshold**, and can **write the durable conclusion to memory before the raw material is cleared**. **Clearing without memory throws information away**; clearing with memory demotes it from tier 1 to tier 2」。同页把「compaction is not the default」做成三约束（A 窗口上限 / B 成本上限 / C 延迟目标）与 remedy 顺序：cap tool output → 外移文件留路径 → server-side clearing → summarising compaction，**前两者保缓存、后两者破缓存**；其引用的一单研究（Gemini 3.5 Flash / 660 turns）给出 keep-everything 在 recall/cost/TTFT 三轴同时优于 clear+summarise，但**逐字标注为该研究的数值、非 Claude 基准**，只作机制示意。Anthropic 内部 agentic-search 评测 +29%（仅 context editing）/ +39%（加 memory tool）/ 100-turn web-search 少 84% tokens，同页**明确限定范围**：「the gains are on **long-horizon agentic search**, where Constraint A is genuinely binding. It is **not evidence that clearing helps a twelve-turn conversation**」。
- **判据**：① 上线前用 `count_tokens` 带同一 `context_management` 预览清除前后差值，别靠估算；② 上线后逐请求读 `applied_edits`，把「清了多少 tool_use / input_tokens」与「下一次请求的 cache write 成本」**并报两栏**——单报 input_tokens 下降是把成本挪走，不是省掉（与 §六 r738B-2「占窗口 vs 计费两栏」同构，本条把缓存重写成本加进来）；③ 「清除没生效」排查顺序：阈值未到 → `clear_at_least` 未达标 → `exclude_tools` 命中 → 型号默认 thinking 保留差异；④ 清除前须有落盘/外移路径（§五 r732C-3 的窗口外可查询对象、或 memory tool），否则是把不可逆动作伪装成例行清理；⑤ 所有收益数字只在**其声明的负载形状**内使用，长时域 agentic search 的 +29%/84% 不得迁移到十几轮对话，也不得迁移成跨厂商通用值。与 §四（计费层）、§十（引擎侧块级哈希）分工：本条给 API 运行期清除策略与验收协议。

**提升层**：上下文工程 / 运行期策略 / 迁移验收。触发词：removal not summarization、compaction 是主策略、clear_tool_uses_20250919、clear_thinking_20251015、context-management-2025-06-27、按时间序清最旧 + 占位符、trigger/keep/clear_at_least/exclude_tools/clear_tool_inputs、最小清除量不达标则不应用、thinking clearing 必须列第一、型号代际默认分裂、客户端保留完整历史、清断点后前缀缓存失效、applied_edits 回执、count_tokens 预览、配对 memory tool、+29%/+39%/84% 范围限定。

### r755B 来源与判非（2026-11-15 实拉，逐字核验）
- `https://platform.claude.com/docs/en/build-with-claude/context-editing`（Anthropic 官方英文页）与 `https://platform.claude.com/docs/de/build-with-claude/context-editing`（德文页）、`https://docs.anthropic.com/en/docs/build-with-claude/context-windows`、`https://docs.anthropic.com/en/docs/build-with-claude/context-editing` — **WebFetch 全部被地区重定向至 `https://www.anthropic.com/app-unavailable-in-region?utm_source=country`**（docs.anthropic.com 亦重定向到 platform.claude.com），**如实登记：未取得官方页 WebFetch 一手全文**；德文页逐字内容按 **WebSearch 官方页快照**取证与引用（compaction 主策略 / 两策略名与日期 / beta header / 按时间序清最旧 / Platzhaltertext / clear_tool_inputs / 每策略独立配置），context-windows 页快照取「server-side compaction is the primary strategy」与「system prompt、每条 message（含 tool results/图片/文档）、tool 定义、输出含 extended thinking 全部计入窗口；prompt caching 下 input/cache_read/cache_creation 三者都算窗口」。
- `https://github.com/0xdarkmatter/claude-mods/blob/main/skills/claude-api-ops/references/compaction.md`（**WebFetch 200 全文逐字**：facts verified 2026-08-30、compaction is not the default、三约束与 remedy 顺序、选项代价表、break-even 算术、参数默认表、thinking clearing 必须列第一、型号代际默认、缓存交互与 clear_at_least、applied_edits 回执、count_tokens 预览、+29%/+39%/84% 与范围限定、memory tool 配对）— **第一独立域（第三方一手整合，明确标注对 platform.claude.com 与 anthropic.com 核验，立场登记不作唯一来源）**。
- `https://reference.langchain.com/javascript/langchain/index/ClearToolUsesEdit`（**LangChain 官方 API reference v1.6.6**；**WebFetch 200 全文逐字**：mirrors Anthropic 行为、placeholder、preserve most recent、excludeTools、clearToolInputs:false、trigger/keep 的 fraction 写法、`apply()` 三步契约「Check if editing is needed → Modify the messages array in-place → Return the new token count」）— **第二独立域（框架官方一手）**。
- `https://pkg.go.dev/github.com/deepnoodle-ai/dive@v1.36.0/llm`（Go 库类型定义，WebSearch 快照逐字：`ContextManagementEdit` / trigger 单位 / keep 单位 / `ClearAtLeast` 不达标不应用 / `ExcludeTools` / `ClearToolInputs` 默认 false 保留调用参数 / `ContextManagementResponse` 与 `OriginalInputTokens`）＋ `https://www.certsafari.com/anthropic/claude-architect-professional/learn/managing-long-conversations-compaction-context-editing-and-cache-trade-offs`（教材快照逐字：removal not summarization、按时间序清最旧+占位符、型号代际默认、server-side 不失效 thinking 而客户端编辑会失效、count_tokens 70,000→25,000）＋ `https://nerdleveltech.com/claude-memory-tool-context-editing-typescript-tutorial`（教程快照逐字：客户端保留完整未编辑历史、参数默认表、29/39/84 数字与「内部评测非独立可复现」限定）— **第三、四、五独立域交叉（库定义 / 教材 / 教程，立场逐条登记，不作结论唯一来源）**。
- **判重换道**：`clear_tool_uses` / `clear_thinking` / `context-management-2025-06-27` / `按时间顺序清除` / `removal` 全库 SKILL.md **0 命中**；`server-side compaction` / `clear_tool_inputs` / `thinking blocks` / `占位符` / `clear_at_least` 命中**全部在豆包自留地** `defaults/wb-context-compressor`（§4753 参数推导式、§1348 前缀改动致 thinking 失效、§1877/§2974/§3664 选型与滚动缓冲）与 `engineering/wb-execute-discipline` §3789（stale 上下文口号）——**WB 0 落地、不搬参数推导式与「服务端优先」结论**；改取「removal vs summarization 运行期分层 + 五参数各改哪个面 + 预览/回执/破点验收 + 型号代际默认分裂」。与本技能 §四/§五/§六/§八/§九/§十 结论不复用；与 r755A(MI)、r755C(RI) 信源域与结论不复用。
- **未采纳**：+29%/+39%/84% 与 660-turn 研究的 92–100%/$0.11/17s 等数值（厂商内部评测 / 单研究，仅按原文范围登记，不作普适工程事实）、`$5.50/MTok` break-even 价格推导、0.1×/1.25×/2× 缓存倍率（§四已落）、TS/Go/Python 代码段与产品 API 绑定、Claude 型号清单本身。

## r1130A · 变量是分层上下文槽位：输出只读、写入单入口、作用域按会话切
（来源：docs.dify.ai/en/guides/workflow/variables 2026-12-06 r1130A 实拉；逐串命中 `Output variables of nodes are generally read-only` / `Writing to conversation variables requires using the Variable Assigner node` / `Conversation variables are only applicable to Chatflow App` / `sys.workflow_run_id` / `Environment variable names cannot be duplicated`）

- **★节点输出只读，状态变更收敛到唯一赋值节点**：节点输出是固定变量、不可编辑；会话变量的写必须经 `Variable Assigner` 节点。→ 判据：**「谁能改状态」要能一眼列完**——隐式改写上游输出等于没有状态机；写入集中到单一节点，审计才有单点、回放才有顺序。**提升层**：工具（变量契约）/ 工作流（状态治理）。
- **★三类变量按作用域分工，混用会把「每轮可变」写成「全局常量」**：环境变量（String / Number / Secret，名字不可重复，密钥应走 Secret，跨环境共享）；会话变量（**仅 Chatflow**，跨轮次，六种类型，读写）；系统变量（`sys.user_id` / `sys.app_id` / `sys.workflow_id` / `sys.workflow_run_id` / `sys.conversation_id` / `sys.dialogue_count`，只读）。→ 判据：**密钥进 Secret、跨轮记忆进会话变量、请求身份进 sys**；需要「第几轮」分支时直接用 `sys.dialogue_count`，不要自己维护计数器（自维护计数器在重试/回放时会漂移）。**提升层**：工作流（上下文槽位设计）/ 工具（作用域语义）。

**来源与判非**：官方 Variables 页本轮一手实拉、逐串命中。判非：本节管**应用编排层的变量作用域与写入边界**；`wb-context-compressor` 管模型上下文窗口的压缩与保留，`ci-context` 既有条目管 KV/注意力/提示装配，均不涉及「哪个变量谁能写、活多久」，重叠 <20%。

## r1140A · 裁剪在装配层：ToolOutputTrimmer 的滑动窗口只改模型可见视图（来源：OpenAI Agents SDK《Tool output trimmer》https://openai.github.io/openai-agents-python/ref/extensions/tool_output_trimmer/ 2026-12-06 实拉；逐串命中 `call_model_input_filter` / `recent_turns` / `max_output_chars` / `preview_chars` / `trimmable_tools` / `namespace.name`）

- **★裁剪是"每次调模型前做一次视图投影"，不是改写会话存档**：`ToolOutputTrimmer` 作为 `call_model_input_filter` 注入，最近 `recent_turns` 个用户消息及其之后的全部 item 永不改动；更早且长度超过 `max_output_chars` 的工具输出，被替换成 `preview_chars`（默认 200）的紧凑预览。→ 判据：**省窗口与保档案要分开**——原始输出留在 store 里，重放、审计、重试仍能取回全文；若把裁剪结果写回 store，就再也分不清"模型没看到"和"工具没返回"。**提升层**：工具（上下文装配）。
- **★裁剪范围可按工具名限定，命名空间工具要两种写法都认**：`trimmable_tools` 传单个名字或集合，`None` 表示所有工具输出都可裁；命名空间工具同时接受裸名与 `namespace.name`。→ 判据：**先裁"大而可重取"的工具**（搜索、代码执行），不要一刀切裁掉小工具的结构化输出——裁错对象省不了多少 token，却丢掉后续推理要用的字段。**提升层**：工具/可复用 Skill。
- **★参数有下界，预览可能被压得比配置更短**：`max_output_chars >= 1`、`preview_chars >= 0`；当预算不够时，实际预览长度会短于 `preview_chars`。→ 判据：**不要把 preview_chars 当保证值**写进下游契约；需要"至少保留 N 字"的场景应在裁剪前自己截，而不是依赖预览下限。**提升层**：工具。

**判非**：与 `wb-context-compressor` 的"摘要压缩"分工——那条改变内容语义、生成新文本；本条只按时间窗与工具名做视图裁剪，不生成新语义，重叠 <30%。与 r1139A"代码执行控制流下沉"无关：那条省往返，本条省窗口。

## 三、窗口退化与规则上限方法论（实拉 r710A，2026-11-08）

> 来源：`dotex.org/epic/meta-programming/context-engineering` 一手 WebFetch；arXiv 2602.11988 经 dotex 回读原文（p=.87 / +20% cost）。

- **（r710A-1）窗口是任务复杂度的函数**：检索类可扛几千 token，排序 / 摘要类 400–1200 即崩；退化**静默无报错**（实测 40% fill 开始跳过旧规则）。⇒ 预算须显式告警，且按"最重操作"测窗口，不能只看平均。
- **（r710A-2）规则上限按条数不按行数**：~200 条 ceiling（system prompt 已占 ~50），超出后遵守率约 70% 且与文件长度无关。⇒ 必须每次成立的约束放**确定性 hook**而非 advisory context file；规则增 / 退役**成对**进行，避免 orphan。
- **（r710A-3）多 agent 隔离自带 cache tax**：14 子代理 700K cache_create / 0 cache_read，TTL 5 分钟、缓存键含 model id。⇒ 并发须贴近 TTL 窗口、顺序管线共享上下文落成文件、换模型即缓存清零。

## 四、提示缓存方法论（实拉 r715B，2026-11-08）

> 来源：OpenAI 官方 `platform.openai.com/docs/guides/prompt-caching`（Cloudflare 拦，3 独立域交叉补足）+ aiwiki 厂商表；intuitionlabs 2026-09 五家定价表；落地 `defaults/wb-max-token-saver/references/knowledge-base.md` §r715B-1/2/3 → 1.102.0。

- **（r715B-1）缓存键 = 渲染后的完整前缀**：不是用户可见提示词。隐藏 system 指令、tools 定义与顺序、`parallel_tool_calls`、`text.format` schema、`reasoning.effort`、`context_management` 压缩都参与匹配，任一变化自断点后失配。⇒ 排查 miss 先查**不可见渲染层**。
- **（r715B-2）最小可缓存长度按模型档位分裂**：GPT-5.6+ 1024 / 更老 2048，隐藏 system 内容不计入门槛，命中按 128-token 增量。⇒ "请求总长够" ≠ "可缓存前缀够"——整体超阈值但稳定前缀不足仍 `cached_tokens=0`；同一应用跨型号升级会静默改变可缓存性，参数族须标型号与日期。
- **（r715B-3）缓存是三档计费不是开关**：写 1.25x / 读 0.1x / 未读未写原价，一写一读 1.35x vs 2x、一写九读 2.15x vs 10x；每请求最多 4 写断点、读回溯最近 50 断点取最长匹配、TTL 30m 从写入或复用起算且刷新不另收费。`cache_write_tokens` 高而 `cached_tokens` 低 = 断点前混入变化内容的可机检信号。

## 五、注意力预算的架构根因与上下文可恢复性（实拉 r732C，2026-11-11）

> 来源：Anthropic 官方《Effective context engineering for AI agents》（`anthropic.com/engineering/effective-context-engineering-for-ai-agents`，WebFetch 200 全文逐字）；Anthropic 官方《Scaling Managed Agents: Decoupling the brain from the hands》（WebFetch 200 全文逐字）；Chroma《Context Rot: How Increasing Input Tokens Impacts LLM Performance》（Kelly Hong / Anton Troynikov / Jeff Huber，2025-07-14）经 13labs.au / masterprompting.net / qatronic.com / adroit.io 四独立域交叉回读；Liu et al.《Lost in the Middle》TACL 2024 经 13labs.au 逐字引用。

- **（r732C-1）退化是连续梯度不是悬崖，根因在 n² 注意力与训练分布**：Anthropic 逐字 "This results in **n² pairwise relationships** for n tokens"、"models develop their attention patterns from training data distributions where **shorter sequences are typically more common** than longer ones"、"These factors create a **performance gradient rather than a hard cliff**"。⇒ "窗口没满"**不构成**继续堆料的理由：每引入一个 token 都在消耗有限的 attention budget（"Every new token introduced depletes this budget by some amount"），收益递减先于容量上限出现。目标是 "the **smallest possible** set of high-signal tokens"，且官方明确 "minimal does not necessarily mean short" ⇒ 判据是**信号密度**不是字符数；调参顺序为先最大召回、再按失败模式提精度（compaction prompt 亦然）。与 §三 r710A 分工：那条给"按最重操作测窗口"的工程口径，本条给为什么会这样 + 为什么不能等告警才动手。
- **（r732C-2）干扰项比噪声更毒，结构连贯反而更差；位置效应是任务依赖不可照抄**：Chroma 在固定任务复杂度、只加无关内容的 18 模型实验里，单个 **topically-related distractor** 即把表现压到 needle-only 基线之下、四个复合加剧；低 needle-question 相似度随长度退化更快；**"shuffled haystacks did better across all 18 models"**（结构连贯的噪声反而更抢注意力）；11 个 needle 位置**无显著变化**，与《Lost in the Middle》多文档 QA 的 U 型曲线结论并列 ⇒ 位置效应依赖任务类型，"把关键放首尾"是**待验证假设不是通用定律**，须在本域跑位置探针。⇒ 检索 top-20 不是 20 条证据，而是 1 条答案 + 19 个近似干扰；裁剪动作应按"与问题语义相似度"筛掉近义命中，而非按长度截断。LongMemEval 306 prompts 全量 ~113k tokens vs 聚焦 ~300 tokens，所有模型聚焦版更好 ⇒ **包装形状与信息量同等重要**。
- **（r732C-3）压缩是不可逆决定，正解是把上下文做成窗口外的可查询对象**：Anthropic 逐字 "the standard ways to address this all involve **irreversible decisions** about what to keep"、"It is difficult to know which tokens the future turns will need"、"these are **recoverable only if they are stored**"。Managed Agents 把 context 从"窗口内容"改为**持久化的 session log 对象**，`getEvents()` 让 brain 按位置切片、回退若干事件看前因、重读特定动作前的上下文；harness 负责变换（含为 prompt cache 命中率做重排），**存储与变换分离**——理由是不能预测未来模型需要哪种上下文工程。⇒ 压缩前先把原始轨迹落盘可检索，压缩产物只是**视图**而非唯一真相；验收问"被压掉的内容还能按位置取回吗"。同一架构解耦 brain/hands 后 p50 TTFT 降约 60%、p95 降超 90%（不得混同为压缩收益）。与 §一「必须每次成立的约束放 hook」互补：那条防规则静默丢失，本条防原始上下文不可逆丢失。

## 六、工具面上下文压力先按来源分四路，别把四种手段当四个开关（CI · r738B 2026-11-11 实拉，四独立域交叉）

前几节处理"窗口里装什么"（注意力预算、干扰项、压缩可逆性）。工具面是另一条独立压力源：工具定义与累积的 `tool_result` 块在任务开始**之前**就在占窗口。Claude 官方把这一面拆成四条互不替代的路径，选哪条取决于 token 去了哪里，不是"全开更好"。

- **（r738B-1）四种手段各减一样东西，组合前先定位压力源**。官方逐字表：Tool search → "Tool definitions loaded upfront"，适合 "Many tools (10+), most of which aren't needed every turn"；Programmatic tool calling → "`tool_result` roundtrips"，适合 "Chains of tool calls that can run as a single script"；Prompt caching → "Token cost of repeated tool definitions"，适合 "Stable tool definitions across many requests"；Context editing → "Old `tool_result` blocks in history"，适合 "Long conversations where early results are no longer relevant"。官方结论："each approach targets a different source of context pressure" / "Pick the one that matches where your tokens are going."。判据：① 工具定义膨胀 ≠ 工具结果堆积，减前者用 defer、减后者用脚本化或旧结果裁剪，混用会"开了但没省到地方"；② 组合允许（"You can use these approaches together, because each solves a different part of the problem"），但起步顺序按瓶颈来，不是一次全上。
- **（r738B-2）缓存不减少上下文，只减少重复付费；与 §四的计费口径互补不重复**。官方逐字："Prompt caching doesn't reduce the number of tokens in context, but it reduces what you pay for them on subsequent requests."；"Cache writes carry a 25 percent markup over base input pricing, which pays back on the second request that hits the cache." ⇒ 把 cached_tokens 上升读成"窗口压力下降"是口径错：窗口里那批工具定义仍在，退化风险（§五 n² 梯度、干扰项）一分未减。判据：① 报上下文健康度时把"占窗口的 token 数"与"计费 token 数"分两栏；② 工具集大而**固定**才是缓存主场，工具集频繁变动要回到 r715B 的渲染前缀失配问题；③ 10 个工具以下、每轮都要用全，别为了省基线引入额外一轮检索。
- **（r738B-3）省上下文要付延迟，脚本化改变的是"中间结果进不进历史"**。官方逐字："This trades a small amount of latency (one extra turn to look up a tool) for a large reduction in baseline context usage."；程序化调用把多次 `tool_use`/`tool_result` 往返折叠成一段在沙箱里跑的脚本，"The intermediate results never enter the conversation history."。判据：① 工具搜索的收益要用"基线占用下降"减"多一轮的时延"来算，低延迟交互场景不必然划算；② 判断该不该脚本化，看的是"中间结果有没有资格进历史"，不是"调用次数多不多"；③ 旧结果裁剪是不可逆动作，与 §五 r732C 的正解配套：裁剪前先把原始轨迹存成窗口外可查询对象。

**判非（重要）**：`defer_loading` / `Tool Search Tool` / `Programmatic Tool Calling` / `Tool Use Examples` 的**机制本体**已由豆包自留地学过（`defaults/wb-max-token-saver/references/knowledge-base.md` §788 r206-A 可见工具衰减量化、`defaults/wb-ponytail/references/knowledge-base.md` §193 Tool Use Examples、`engineering/wb-execute-discipline/KB` §7467/10225/13478 tool_choice 与 programmatic 判据），WB **0 落地**这些文件、不复述机制数字（134K / 8.7K / 85% / 49%→74% 均不搬）。本轮只取官方《Manage tool context》一页的**分流判据**：四压力源、缓存不减窗口 token、延迟代价、按瓶颈起步。窄串 `25 percent markup` / `10 or more tools` / `one extra turn` / `four approaches` / `context pressure` 全库 0 命中（本批机检）。

## 七、来源

- dotex.org/epic/meta-programming/context-engineering（窗口退化 / 规则上限）
- arXiv 2602.11988（规则上限 ~200 条 ceiling，回读原文）
- OpenAI 官方 prompt-caching 文档 + aiwiki 厂商对照表（缓存键 / 档位 / 三档计费）
- intuitionlabs 2026-09 五家定价表
- 落地：`defaults/wb-max-token-saver/references/knowledge-base.md` §r715B-1/2/3
- r732C：Anthropic 官方《Effective context engineering for AI agents》+《Scaling Managed Agents》两篇 WebFetch 一手逐字；Chroma Context Rot 技术报告（2025-07-14）经 13labs.au / masterprompting.net / qatronic.com / adroit.io 四域交叉；Liu et al.《Lost in the Middle》TACL 2024 逐字引用

- r738B：`platform.claude.com/docs/en/agents-and-tools/tool-use/manage-tool-context`（Claude 官方，**WebFetch 被地区重定向至 app-unavailable-in-region，如实登记**；由官方中/英双页 WebSearch 快照逐字核验四行表、Combining approaches 与 25% markup 原文）+ `anthropic.com/engineering/advanced-tool-use`（官方，WebFetch 200 全文逐字，仅作机制本体判非与背景，不搬数字）+ `www.safeguard.sh` 等不相关域未采纳。

## 八、有效上下文长度必须按基准族测，"窗口没满"从来不是安全声明（CI · r742B 2026-11-14 实拉，三独立域交叉）

§五给退化的架构根因（n² 注意力）与压缩可逆性，§六给工具面四条压力源。本节补的是**验收口径**：标称窗口是"能接受多少输入"，有效长度是"能可靠用上多少"，两者必须分开度量；而一个绿色的单针热力图几乎不能证明任何下游能力。

### r742B-1 ★claimed length ≠ effective length，且两者差距是常态不是例外
Compile N Run《Long Context in Practice》逐字："A config.json that says `max_position_embeddings: 131072` tells you **the largest position the model will accept. It does not tell you whether the model can find, use or reason over a fact that sits 100,000 tokens back**."；RULER（Hsieh et al., NVIDIA, COLM 2024）**effective context length** 定义逐字："the largest tested length at which a model's average score over the 13 tasks stays above a fixed threshold, chosen as **Llama2-7B's score at 4K tokens (85.6%)**"；实测"**Almost every model passes vanilla NIAH at its claimed length and fails RULER's threshold well before it**"：GPT-4 128K→64K、Llama3.1 70B 128K→64K、Qwen2 72B 128K→32K、Mistral-v0.2 7B 32K→16K。Futurecraft《Context Rot》独立逐字："In the authors' words, **'only half of them can maintain satisfactory performance at the length of 32K'**"（17 个声称 32K+ 的模型）；NoLiMa 有效长度表（保持短输入基线 ≥85% 的最长输入）：GPT-4o 声称 128K / 有效 8K、Gemini 2.0 Flash 声称 1M / 有效 4K，"The claimed window is **16x the effective length for GPT-4o and roughly 250x for Gemini 2.0 Flash**"。
- 判据：① 上下文预算按**有效长度**定，不按 model card 的窗口数；② "窗口没满"在 §五 已被判为不构成堆料理由，本条给出可测量的判据——自己任务上按长度扫一遍并定保持率阈值，而不是看 fill 百分比；③ 换型号/换推理配置后有效长度会变，预算表须标型号、基准与日期。与 §三 r710A-1「按最重操作测窗口」分工：那条给工程测法，本条给公开基准对"标称 ≠ 可用"的量化证据与阈值定义方式。

### r742B-2 ★绿色 NIAH 热力图只证明两件事；基准族彼此不可代替
Compile N Run 逐字："**A green heatmap shows that positions work and copying works, nothing more.** Add distractors, multi-hop and non-literal variants."；HELMET（Yen et al., ICLR 2025）逐字："argues that synthetic tests and small task subsets give **noisy, inconsistent rankings**… Across 59 models, it found that **NIAH-style synthetic tasks do not reliably predict downstream performance**, that **categories correlate weakly with each other**, and that open models lag closed ones most on tasks requiring full-context reasoning"；NoLiMa（Modarressi et al., ICML 2025）去掉词面重叠后"at 32K, **11 of the 13 models fell below 50% of their own short-context baseline**, and even GPT-4o dropped from **99.3% to 69.7%**"。Futurecraft 独立交叉："Of 13 models claiming at least 128K, 'at 32K, for instance, 11 models drop below 50% of their strong short-length baselines.' GPT-4o went from 99.3% on short input to 69.7% at 32K."
- 判据：① 基准按"它抓什么"分开记（NIAH＝位置/复制；Lost in the Middle＝位置偏置；RULER＝干扰项/多跳/聚合/QA 的有效长度；NoLiMa＝依赖关键词匹配；HELMET＝应用级下游排名），**不能用 A 的通过给 B 背书**；② 需求若含"跨多段材料推理"或"问题与证据无字面重叠"，单针检索通过率与它无关，必须换对应基准；③ 位置效应按 §五 r732C-2 是任务依赖的待验证假设，基准间的弱相关正好说明"换个任务排名就变"。与 §六 r738B-1「四种手段各减一样」同构但不同面：那条分流**工具面压力**，本条分流**评测能力**。

### r742B-3 ★评估有固定顺序，且配置错误会伪装成"上下文能力差"
Compile N Run 官方《A Checklist for Evaluating an Extended Model》逐字七步：1. **Short-context regression**（≤4K 重跑常规基准，"Static scaling methods can cost some short-context quality"）→ 2. **Perplexity sanity check**（"A blow-up means the configuration is wrong; **a flat curve proves little**"）→ 3. **NIAH grid**（"Anything less than near-perfect here usually means a **configuration error**"）→ 4. **RULER** 按自己业务阈值算 effective length → 5. **Position sweep** 在自家任务上把关键文档从首移到尾 → 6. **语义非字面测试**（NoLiMa 或 HELMET/LongBench/自家长文档任务）→ 7. **Cost and latency**（prefill 与 KV-cache 随长度增长，"Sometimes retrieval over a shorter context beats a long one on both quality and cost"）。《Common Mistakes》逐字："**Equating claimed and effective length**"、"**Reporting only vanilla NIAH**"、"**Using the chat model without its chat template**… which **looks like a context failure but is not**"、"**Forgetting to enable scaling at inference**… measures **extrapolation, not the advertised capability**"、"**Ignoring tokenization in length targets**… build haystacks by **token count**, not by characters"。
- 判据：① 顺序不可跳——先短上下文回归再谈长，否则把配置退化误判成模型能力退化；② 症状"长上下文掉分"先排三个非能力因（chat template / rope_scaling / 字符数当 token 数），排完才归到 §五 的注意力预算；③ 报数字必须带长度口径、分词器、基准名与阈值，跨基准的分数不可比。Futurecraft 明确代际边界："Almost all the work below uses synthetic tasks and models from 2023-2025. **You can't carry its numbers over to current** … no comparable published tables for these models could be found."、"No such table exists for the late-2026 generation" ⇒ 本轮所有数值只作**方法示例**，落地时以自测为准，禁止写死成通用阈值。

### r742B 来源与判非（逐字核验，2026-11-14）
- `www.compilenrun.com/docs/ai/llm/llm-positional-encoding/llm-long-context-evaluation/`（WebFetch 200 全文逐字：RULER 13 任务/85.6% 阈值/有效长度表、HELMET 59 模型、NoLiMa 11 of 13、七步评估顺序、Common Mistakes 六条）— 一手教程全文
- `futurecraft.pro/blog/context-rot`（2026-10-31 发布 / 2026-11-08 更新，WebFetch 200 全文逐字：基准对照表、NoLiMa 有效长度表、16x/250x、only half…at 32K、"put the important parts at the edges isn't universal advice"、代际边界声明）— 独立域一手交叉
- `9to5ai.tech/long-context-recall-explained`（WebSearch 快照逐字：RULER/NoLiMa/HELMET/LongBench v2/AA-LCR/ATLAS 概览与"effective length"口径）— 独立域交叉
- `github.com/fledgeling-co/fledgeling-plugins/.../compaction-gemini.md`（WebSearch 快照：NoLiMa 11/13、GPT-4o 99.3→69.7、PrecisionMemBench / Recall 掩盖检索失败；**单源未复现 + 含 Errata 自述，立场登记不作结论唯一来源**）
- `llm-safety-challenges.github.io/`（WebSearch 快照，评测污染/基准偏差背景，仅判非）
- **判非**：`RULER` / `NoLiMa` / `HELMET` / `effective context length` / `claimed length` / `NIAH` / `needle-in-a-haystack` / `lexical overlap` / `short-context baseline` / `max_position_embeddings` / `rope_scaling` 全库 SKILL.md **0 命中**；co-learn 台账 `RULER` 9 / `NoLiMa` 5 命中**全在豆包自留地**：r139C 明写「长上下文评测基准（RULER/LongBench v2…）模型评测工具事实，个人不跑基准 → 不落」、r318B/r364B/r376C/r386A 学的是记忆基准/退化绝对阈值/长度能力曲线（ATLAS）、r710A 明写「NoLiMa 长上下文评测已落 `wb-context-compressor` ⇒ 判非」。按去重铁律＋豆包自留地纪律，WB **0 落地** `wb-context-compressor` / `wb-execute-discipline`，也**不搬** r386A 的 ATLAS 曲线数字与 r364B 的 32K–100K dumb zone 阈值；本轮只取「claimed≠effective 的预算口径 + 基准族各自抓什么 + 七步评估顺序 + 三个配置误判」这一**验收协议层**。`Lost in the Middle` 3 命中（本技能 §五 r732C 已学 U 型曲线与位置效应任务依赖、`wb-max-token-saver`、`wb-execute-discipline`），本轮不重述该结论、只作基准族分工对照。
- **未采纳**：任何具体模型分数当通用阈值、ATLAS/AA-LCR 等 2026 榜单数字、PrecisionMemBench 精度数值（单源未复现）。A/C 两轮结论一律不复用。

## 九、上下文工程是「每次请求重新装配的 payload」：分层定位、逐级留痕、检索评估先于答案（CI · r746B 2026-11-14 实拉，四独立域交叉）

> §3–§8 分别处理窗口退化、缓存计费、注意力预算、工具面压力、有效长度；本轮补的是**装配这一层本身**：谁在改 payload、每次改动在哪一级、以及"答错了"该归因到哪一级。

### r746B-1 ★ 五种实践控制不同对象，质量下降先定位变了哪一层
Braintrust《What is context engineering?》（2026-09-20）逐字定义："the practice of designing and managing everything a language model receives for a single request. It covers how each context source is **selected, ordered, compressed, and fitted within the context window**"；"Prompt engineering focuses on the instructions themselves, whereas context engineering governs the information assembled around those instructions **at request time**"。官方五列对照表逐字：context engineering 控制 "The complete payload assembled for each request: selection, ordering, freshness, compression, and token budget"，**每个请求都变**，衡量 "Context precision and recall, groundedness, utilization, token share, plus task outcome"；prompt engineering 只在刻意编辑时变、用固定数据集上的分数变动衡量；RAG 控制"文档如何索引检索排序"、memory 控制"跨会话持久化什么"，两者逐字 "**supply candidates that context engineering then selects from, so improving either one does not guarantee a better payload**"；fine-tuning 是 "the only practice in this list that changes the model rather than its input"。
- **判据**：答错先问"这一轮相对上一轮变了哪一层"——候选集（RAG/记忆）、装配策略（选择/顺序/截断/压缩）、指令文本、还是模型权重；四层的修复动作互不等价。报告健康度按 **context precision / recall（选对没）+ groundedness / utilization（用上没）+ token share（占了多少）+ task outcome** 分栏，不许只报端到端一个分。与 §六 r738B「四压力源」分工：那条按**来源**分（定义／往返／重复计费／旧结果），本条按**实践层**分。

### r746B-2 ★ 装配流水线九级，每一级必须记下"丢了什么、为什么丢"
同一官方原文："Filtering, conflict resolution, compression, ordering, and truncation can each change what survives into generation, so **each stage should log what it dropped and why**." 九级逐字：① 广收候选（"before applying the final token budget"）② 过滤排序 ③ 去重与冲突按显式优先规则（"Recency, source authority, or application-defined priority"）④ 按预算压缩（"**a shorter payload can still fail if summarization removes a critical detail**"）⑤ 排序与格式化 ⑥ 强制预算（"apply a defined truncation order that removes the lowest-value material first and **records exactly what was dropped**"）⑦ 执行并记 token/latency ⑧ trace 装配上下文（"source IDs, their order, age, token share, any filtering or truncation decisions"）⑨ 打分并把低分生产用例回灌回归集。官方失败表逐字八类各配探测信号，其中 **Silent truncation**＝"Quality drops with **no application error**, usually losing whichever component lands last"、检测靠 "Log the truncation decision per request and alert on truncation frequency"；**Relevant evidence ignored**＝"High context precision paired with low utilization"；**Permission leakage** 用确定性 scorer 断言每个入选源都在当前用户权限内。
- **判据**：装配流水线每一级留结构化 trace（谁被丢、丢弃理由、该级前后 token 数），回归时按级定位而不是"整体质量掉了"。**"没有报错"不构成上下文健康证据**——静默截断、历史挤掉证据、权限越界三类都产出流畅答案。与 §五 r732C-3「压缩不可逆、原始轨迹先落盘」分工：那条保证可取回，本条保证**可归因**。厂商工具（Braintrust span/scorer）仅作实现示例，不绑定。

### r746B-3 ★ 检索评估与答案评估分开；k 取生成器实际收到的条数，块要保住"规则+例外"
PEI Learn《Evaluate retrieval before evaluating the answer》（Updated Aug 2026）逐字："Evaluate retrieval and generation **separately**. Otherwise prompt changes may hide an indexing, ranking, or permission problem."；四指标 recall@k / precision@k / rank / coverage，且 "**Choose k from the amount of context the generator actually receives. Evidence ranked twentieth is not useful if only five passages enter the prompt.**"；用例须含 "**questions whose answer is absent**"、"Retrieval should not be rewarded for returning a related passage when no source establishes the answer"；**chunk integrity** 六项清单（标题与节上下文／表头／定义／**a rule with its exception**／日期版本管辖元数据／原文链接）："A semantically relevant fragment may be unusable if the qualification was split into another chunk."；权限过滤逐字 "**A permission failure is critical even when the answer is factually correct**"；诊断序按 原问题→改写→过滤元数据→嵌入/词法→重排→分块→索引新鲜度，"**Adding prompt detail to the generation stage cannot retrieve a document that was filtered out incorrectly**"。Data AI Hub《RAG Evaluation Guide》（2026-07-21 复核）独立逐字："**Never optimize generation when context recall is low**; attribute metric drops to retrieval vs prompt vs model before changing anything."；"Combined scores hide root cause"；误诊表含 "Correct by lucky parametric guess → 常被误判 Success → 实为 Unfaithful，will fail next query"；"**Calibrate judges on your domain before CI trust**"。
- **判据**：① 评估记录含「问题+权限上下文／所需证据与权威／期望相关与误导段落／检索器版本／recall·precision·rank·coverage／实际交付的上下文／答案忠实度与引证」八项；② k 按**实际进 prompt 的段数**定，不按检索返回条数；③ 分块验收要检查「规则与其例外、表头、版本元数据」是否同块，语义相关但被切断的片段判无效；④ 必备无答案用例与权限用例，权限失败即使答案事实正确也判 critical；⑤ 指标下降先归因（低 recall→分块/嵌入/过滤；recall 好而 faithfulness 低→提示/模型），**禁止用换模型修检索问题**。与 §八 r742B「七步评估顺序」分工：那条测的是**长上下文能力上限**，本条测的是**本次装配有没有把证据送到位**。

### r746B 来源与判非（逐字核验，2026-11-14）
- `braintrust.dev/articles/what-is-context-engineering`（Braintrust Team，2026-09-20，20 min；WebFetch 200 全文逐字：五列表／九级流水线／八类失败表）— **第一独立域（厂商工程一手，立场登记）**
- `learn.promptengineering.org/lessons/evaluate-retrieval-before-the-answer`（PEI Learn，Updated Aug 2026；WebFetch 200 全文逐字：四指标／用例七字段／chunk integrity／权限／诊断序／RAG evaluation record）— **第二独立域（教学规范一手）**
- `www.dataaihub.co/learn/rag-evaluation`（Data AI Hub，Last reviewed 2026-07-21；WebFetch 200，**AI 摘要 60s 超时，返回前 15,000 字逐字**，如实登记）— **第三独立域（教材站，立场登记）**
- `www.aicharcha.com/research/context-engineering-evaluation-framework-2026`（aicharcha；WebSearch 快照逐字：retrieval vs answer 分离、claim 级引证、provenance 八字段、chunk/metadata/hybrid 分项）＋ `learn.microsoft.com` RAG 评估指引经其转述 — **第四独立域交叉（二手转述，不作唯一来源）**
- **判重换道**：`context precision` / `context recall` / `groundedness` / `utilization` / `ablation` 命中全在豆包自留地 `defaults/wb-context-compressor`（RAG Triad 三轴、RAGAS 四维、三层指标、golden dataset+CI gate、judge 校准）与 `engineering/wb-execute-discipline`（按 workflow 类型选主指标）——**RAG 评估指标族机制本体已高度饱和，本轮不搬**；改取「装配层逐级留痕／k 与实际入窗条数／chunk integrity／权限失败即 critical／无答案用例」这套**验收协议与归因口径**。`chunk integrity` / `citation entailment` / `token share` / `log what it dropped` / `precision at k` / `silent truncation` 全库 SKILL.md **0 命中** ⇒ 净新。`taxonomy` 等其他命中见 C 轮登记。豆包自留地 WB **0 落地**。
- **未采纳**：RAGAS/DeepEval/Promptfoo 具体分值阈值（0.70/0.75/0.85）、合成测试集生成配方、LLM-as-a-judge 偏差族、Braintrust 产品 API 与代码段——前者属豆包自留地已学的指标校准层，后者属工具绑定。

## 十、前缀缓存是块级链式哈希 + 有序驱逐 + 隔离维度（CI · r751B 2026-11-15 实拉，四独立域交叉）

> **换道说明**：豆包自留地 `defaults/wb-context-compressor`、`engineering/wb-execute-discipline` 已有「能缓存就缓存／SGLang KV cache+RadixAttention 更快更便宜」等**口号级**命中；本轮不重复性能口号，改取**推理引擎块级机制层**（哈希构成／驱逐顺序／隔离维度／精确前缀硬边界），与 §四 r715B「API 计费层提示缓存」、§六 r738B「cached_tokens 不减窗口压力」分工。

### r751B-1 ★ 缓存键是「块内 token + 全部前缀 token」的链式哈希，中间插一个字后面全失效
vLLM 官方逐字「每个 KV 块可以通过**块内的标记以及块前缀中的标记**唯一标识」「`hash(prefix tokens + block tokens) <--> KV Block`」「将逻辑 KV 块映射到它们的哈希值，并维护一个包含所有物理块的**全局哈希表**」「此设计实现了自动前缀缓存，**而无需在 KV 块之间维护树结构**」；infra.bea.ai 逐字 "Standard prefix caching has a strict limitation: **only exact token-by-token matches from the beginning can be reused**. If shared text appears in the middle, or prompts are similar but not identical, **no reuse happens**"（并给 `[System]+[Doc]` 与 `[Doc]+[System]` 换序即零复用的例子）。
- **判据**：① 稳定公共内容**必须前置且连续**，动态内容（时间戳／用户 ID／检索结果）只能放末尾；在稳定块**中间**插入任何变化内容，自断点起所有后续块哈希全变，命中率归零。② 「前缀看起来一样」不构成命中证据，验收按**实际 cached_tokens／命中块数**记，并连前缀深度一起报。③ 与 §四 r715B 分工：那条是 **API 计费侧**「渲染后完整前缀」，本条是**引擎侧块级哈希**；同向但层级不同，不可互相替代。

### r751B-2 ★ 驱逐是有序三级策略，命中率不是「前缀相同就一直命中」
vLLM 官方逐字「当没有空闲块时，我们将驱逐**引用计数**（即，当前使用该块的请求数量）**等于 0** 的 KV 块」「如果有多个引用计数等于 0 的块，我们优先驱逐**最近最少使用的块（LRU）**」「如果有多个块的最后访问时间相同，我们优先驱逐**位于最长前缀末尾的块**（即，其前面有最大数量块的块）」「此驱逐策略有效实现了与 [RadixAttention] 中**完全相同的策略**，该策略优先驱逐前缀树中引用计数为零和最近最少使用的**叶节点**」；infra.bea.ai 逐字 "Shared blocks use **reference counting** — they're only freed when **no request or cache entry** references them" / "When GPU memory is full, evict the **least recently used** (LRU) cached prefixes"。
- **判据**：① 三级顺序是硬的（refcount=0 → LRU → 最长前缀尾块），**在飞请求持有的块不可驱逐**；由此命中率由「在飞请求数 × 显存水位 × 公共前缀深度」共同决定，而非纯前缀相似度。② 报缓存健康度须连 **refcount／内存水位／命中块数／前缀深度** 一起报，单报百分比不可归因。③ 最深的个性化尾块优先被淘汰是设计选择——公共前缀天然留存；与 §六 r738B「cached_tokens 上升≠窗口压力下降」分工（那条管计费 vs 上下文窗口，本条管命中率的物理成因）。

### r751B-3 ★ 复用与隔离是同一套哈希策略的两面：键里必须带身份/权限维度
vLLM 官方逐字「**多 LoRA 服务**：我们可以简单地让每个 KV 块的哈希值也**包含请求查询的 LoRA ID**」「**多模态模型**：我们可以使用不同的哈希方法来处理不同模态输入的缓存。例如，对图像使用**感知哈希**来缓存**相似**的输入图像」；AIInfraGuide 快照逐字「要留意**多租户环境下的隔离**——vLLM 提供 **cache_salt** 等机制，避免不同租户/权限的请求意外命中彼此的缓存**造成信息泄露**」「把公共内容前置才能命中」。
- **判据**：① 缓存键必须包含**会改变 KV 的身份维度**（LoRA ID／adapter／租户／权限），漏一个就是跨租户误命中＝信息泄露面；启用前缀缓存前先列全这些维度。② 多模态**感知哈希是近似匹配**，与离散 token 的精确哈希语义不同 ⇒ 图像侧「命中」不能按文本侧等价性验收，须单定相似度阈值与误命中检测。③ 精确前缀是硬边界；CacheBlend（重算分歧 token）／Prompt Cache（预定义模块固定位置编码）／语义缓存（整响应跳过推理）是各自的近似复用，**不得混用命中口径**；与 §九 r746B「检索评估与答案评估分开」同构（不同层的命中不可互相背书）。

**提升层**：上下文工程 / 缓存治理。触发词：块级链式哈希、hash(prefix+block)、全局哈希表、refcount=0 才驱逐、LRU、最长前缀末尾块、RadixAttention 叶节点等价、公共内容前置、精确前缀硬边界、cache_salt、LoRA ID 入哈希、感知哈希、命中率不可单报。

### r751B 来源与判非（逐字核验，2026-11-15）
- `https://docs.vllm.com.cn/en/latest/design/automatic_prefix_caching.html`（**vLLM 官方文档中文镜像**《自动前缀缓存》，页内 edit 链接指向 `docs/design/automatic_prefix_caching.md`；**WebFetch 200 全文逐字**：PagedAttention 块／hash(prefix+block) 一对一映射／全局哈希表／三级驱逐策略／与 RadixAttention 等价／多 LoRA 哈希含 LoRA ID／多模态感知哈希）— **第一独立域（官方文档）**。
- `https://infra.bea.ai/guide/inference/engine-internals/prefix-caching`（Inference Systems，**2026-10-22**，10 min；**WebFetch 200 全文逐字**：块级共享／reference counting／RadixAttention radix tree 最长匹配／LRU／命中率表／多轮前缀／精确前缀严格限制／CacheBlend 重算分歧 token 20-50%／参考文献 SGLang arXiv 2312.07104）— **第二独立域（教学站一手，立场登记）**。
- `https://docs.vllm.tw/en/latest/design/automatic_prefix_caching.html`（vLLM 繁体镜像）、`https://caomaolufei.github.io/AIInfraGuide/inference/.../23-prefix-cache-与-radixattention`（AIInfraGuide：**WebFetch 返回 `404 - 页面未找到`**，逐字内容按 **WebSearch 快照**引用，未冒充一手）、`http://theneuralbase.com/attention-mechanisms/learn/advanced/radixattention-prefix-caching`（The Neural Base，Verified April 2026，团队校对注）— **第三、四独立域交叉（镜像／指南／教学，不作唯一结论来源）**。`https://docs.vllm.ai/en/latest/design/automatic_prefix_caching.html` **WebFetch 重定向到 `/contributing/` 页（非目标文档）**，如实登记，未冒充英文官方一手；中文官方镜像逐字内容与繁体镜像一致。
- **判重换道**：`RadixAttention` / `prefix caching` / `KV cache` / `prefill` / `TTFT` / `驱逐` 既有命中逐条核归属——`defaults/wb-context-compressor`（**豆包自留地**：3792「能缓存就缓存（语义缓存+prefix caching 双重优化）」、4463「SGLang KV cache+RadixAttention 更快更便宜」、1624「推理轨迹压缩进 KV cache」）、`engineering/wb-execute-discipline`（**豆包自留地**：缓存经济账／KV cache 二次复杂度／Min-Seek）、`engineering/wb-release-maintain`，均为**口号级或异命题**；`KV 块` / `cache_salt` / `radix tree` / `前缀树` / `LoRA ID` / `感知哈希` 全库 SKILL.md **0 命中**，`引用计数` 1 命中在豆包自留地 ⇒ 按 rules/07 四态判「**换道取机制层**」，不新建并行层、不搬性能口号。与本技能 §四/§六/§八/§九 结论不复用；豆包自留地 WB **0 落地**。
- **未采纳**：具体 TTFT 百分比与命中率表数值（90%+／50-80%／0%）仅作时点快照登记、不作普适工程事实；`enable_prefix_caching=True` 等 API 参数、vLLM V1 版本开关、PagedAttention 显存分页实现、GPU 型号与显存配置——属产品绑定与运维细节。

## 十一、服务端 context editing 的运行期语义：清除不是压缩，验收要带预览与回执（CI · r755B 2026-11-15 实拉，四独立域交叉）

> **换道说明**：豆包自留地 `defaults/wb-context-compressor` §4753 已有「服务端清除优先于本地修剪」+ `trigger = max(50000, floor(contextWindow*0.3))` / `keep=3` / `clear_at_least` / `clear_tool_inputs:false` 的**参数推导式与缓存口径**，`engineering/wb-execute-discipline` §3789 有「context editing=选择性移除 stale 上下文」口号。WB **0 落地**这两个文件、不搬参数推导式；本轮取**运行期语义与验收协议层**：removal 与 summarization 是两种不同动作、五个参数各改不同的面、清除破缓存的预览/回执三件套、型号代际默认分裂。与 §四 r715B（API 计费层提示缓存）、§六 r738B（工具面四压力源分流）、§十 r751B（引擎侧块级链式哈希）分工明确。

### r755B-1 ★ removal ≠ summarization：官方把 compaction 定为主策略，editing 只是「需要细粒度控制删哪些」的场景
Anthropic 官方《Context windows》逐字「For long-running conversations and agentic workflows, **server-side compaction is the primary strategy for context management**」；官方《Context editing》德文页（WebSearch 快照逐字）「Für die meisten Anwendungsfälle ist **serverseitige Compaction die primäre Strategie** … Die Strategien auf dieser Seite sind nützlich für **spezifische Szenarien**, in denen du eine **feinere Kontrolle darüber benötigst, welche Inhalte gelöscht werden**」。两策略带日期版本：`clear_tool_uses_20250919`（清工具结果）与 `clear_thinking_20251015`（清 thinking 块），beta header `context-management-2025-06-27`，「每策略可以独立配置」；清除机制逐字「Bei Aktivierung löscht die API automatisch **die ältesten Tool-Ergebnisse in chronologischer Reihenfolge**. Die API ersetzt **jedes gelöschte Ergebnis durch einen Platzhaltertext**, damit Claude weiß, dass es entfernt wurde」；certsafari 教材快照逐字「**Context editing works by removal, not summarization.** You set rules, and once a threshold is crossed the API clears specific content **before the prompt reaches Claude**」。对照 compaction：官方《Context editing》同页把客户端 SDK compaction 定义为「**Generiert eine Zusammenfassung und ersetzt den vollständigen Gesprächsverlauf**」，而服务端清除「**wird angewendet, bevor der Prompt Claude erreicht**」，且「Your client keeps the **full unmodified history** — there is **no client state to synchronise**」（GitHub 一手整合逐字）。
- **判据**：① 先按 §六 r738B-1 定位增长来源，再判「这次能不能用 removal 而非 summarization」——removal 只动被规则命中的那些块，未命中部分保持**原文与原有前缀**；summarization 把整段历史改写成摘要，**丢失面不可预测**。两者都不可逆，但 removal 的丢失面**可枚举**（哪几个 tool_use/result、哪个时间段），验收可按枚举项逐条核对；② 「清除」与「压缩」不是同义词，把 clear 当 compact 配置会预期错恢复行为；③ 客户端保留完整历史、服务端在 prompt 到达模型前清除 ⇒ 「模型说没看到、但我本地还在」是**设计不是 bug**，排查这一层再查检索或截断；④ 官方把 compaction 定为主策略 ⇒ 只在「工具结果占增长且需按工具粒度保住一部分」时上 editing，不要反过来把 editing 当默认。与 §五 r732C-3「压缩不可逆、原始轨迹先落盘」分工：那条给可恢复性正解，本条给运行期策略分层与丢失面可枚举性。

### r755B-2 ★ 清除是带触发条件的规则，五个参数各改不同的面；默认值随型号代际分裂
GitHub 一手整合《Compaction & Context Editing Reference》（标注 facts verified against platform.claude.com and anthropic.com **2026-08-30**）逐字参数表：`trigger` 默认 **100,000 input tokens**（阈值，单位 `input_tokens` 或 `tool_uses`）、`keep` 默认 **3 tool uses**（「Most recent tool-use/result pairs preserved」）、`clear_at_least` 默认 **none**（「Minimum tokens cleared per activation — **the cache-economics knob**」）、`exclude_tools` 默认 none（「Tools whose results are never cleared」）、`clear_tool_inputs` 默认 **`false`**（「Also clear the tool *call parameters*, not just results」）。Go 库 `dive/llm` 类型定义（WebSearch 快照逐字）补运行期硬语义：「**If the API can't clear at least the specified amount, the strategy will not be applied.** This helps determine if context clearing is worth breaking the prompt cache」；`keep` 单位随策略分（tool_uses / thinking_turns，`"all"` 可保留全部 thinking）；`clear_tool_inputs` 逐字「By default (**false**), only the tool **results** are cleared **while keeping the original tool calls visible**」。组合顺序是硬约束：「When **combining strategies, thinking-block clearing must be listed first**」。默认行为按型号代际分裂：「**Opus 4.5+ and Sonnet 4.6+ keep all prior thinking; earlier Opus/Sonnet and all Haiku models keep only the last turn**」；certsafari 教材快照补「On Fable 5.1, Opus 5.5, Sonnet 5.5 and Haiku 5.5, **server-side context management never invalidates thinking blocks**」而「**Editing earlier turns yourself on the client can invalidate the thinking in every later assistant turn**」。LangChain 官方 `ClearToolUsesEdit` reference（**WebFetch 200 全文逐字**）给出第三方镜像实现：「This strategy **mirrors Anthropic's `clear_tool_uses_20250919` behavior** by replacing older tool results with a **placeholder text** … **preserves the most recent** tool results and can **exclude specific tools**」，并支持 `trigger: {fraction: 0.8}` / `keep: {fraction: 0.3}` 按模型上限比例配置。
- **判据**：① 配置不能只写 `type`，`trigger / keep / clear_at_least / exclude_tools` 四项须显式声明并各配一条回归用例——`keep=3` 是最小上下文连续性保障（指代「那个文件」「第二次」的最近几轮），`exclude_tools` 应至少含记忆 / 权限相关工具；② `clear_tool_inputs` 决定被清的是「结果」还是「结果+调用参数」，两者对后续可追溯性差别很大，默认 false 时调用参数仍在历史里，**别把它当成整条调用已消失**；③ 换型号会**静默改变 thinking 保留默认值**，参数族必须标型号与日期（与 §四 r715B-2「同一应用跨型号升级会静默改变可缓存性」同构，此处落到清除面）；④ `clear_at_least` 不达标则策略整体不应用 ⇒ 「配了没生效」先查是不是最小清除量没满足，而不是查阈值；⑤ 官方原文提示 `clear_tool_inputs` 的真实类型可接受布尔**或指定工具名数组**（docs 散文只写布尔形态）⇒ 跨实现移植时先核类型契约，别照抄散文。

### r755B-3 ★ 清除破缓存：上线前预览、上线后读回执，把「省下的 token」与「一次 cache write」并报
GitHub 一手整合逐字：「**Clearing invalidates the cached prefix from the clear point onward. Each activation costs a cache write on the next request.** Therefore **set `clear_at_least`**. Without it, a trigger can fire and clear a trivial amount, **paying a full cache re-write to save a few hundred tokens**」；「Thinking-block clearing is the mirror image: **keeping** thinking preserves the cache; **clearing** it invalidates at the clearing point. `"all"` is the cache-optimal setting」。验收三件套逐字：① **回执**「Responses report what was applied: `{"context_management": {"applied_edits": [{"type": "clear_tool_uses_20250919", "cleared_tool_uses": 8, "cleared_input_tokens": 50000}]}}`」，Go 类型定义另给 `OriginalInputTokens`（「useful for calculating token savings」）；② **预览**「`count_tokens` **accepts the same `context_management` block** and returns both the post-clearing `input_tokens` and `context_management.original_input_tokens`」（例 70,000 → 25,000）；③ **配对 memory tool**「Claude is **warned as context approaches a clearing threshold**, and can **write the durable conclusion to memory before the raw material is cleared**. **Clearing without memory throws information away**; clearing with memory demotes it from tier 1 to tier 2」。同页把「compaction is not the default」做成三约束（A 窗口上限 / B 成本上限 / C 延迟目标）与 remedy 顺序：cap tool output → 外移文件留路径 → server-side clearing → summarising compaction，**前两者保缓存、后两者破缓存**；其引用的一单研究（Gemini 3.5 Flash / 660 turns）给出 keep-everything 在 recall/cost/TTFT 三轴同时优于 clear+summarise，但**逐字标注为该研究的数值、非 Claude 基准**，只作机制示意。Anthropic 内部 agentic-search 评测 +29%（仅 context editing）/ +39%（加 memory tool）/ 100-turn web-search 少 84% tokens，同页**明确限定范围**：「the gains are on **long-horizon agentic search**, where Constraint A is genuinely binding. It is **not evidence that clearing helps a twelve-turn conversation**」。
- **判据**：① 上线前用 `count_tokens` 带同一 `context_management` 预览清除前后差值，别靠估算；② 上线后逐请求读 `applied_edits`，把「清了多少 tool_use / input_tokens」与「下一次请求的 cache write 成本」**并报两栏**——单报 input_tokens 下降是把成本挪走，不是省掉（与 §六 r738B-2「占窗口 vs 计费两栏」同构，本条把缓存重写成本加进来）；③ 「清除没生效」排查顺序：阈值未到 → `clear_at_least` 未达标 → `exclude_tools` 命中 → 型号默认 thinking 保留差异；④ 清除前须有落盘/外移路径（§五 r732C-3 的窗口外可查询对象、或 memory tool），否则是把不可逆动作伪装成例行清理；⑤ 所有收益数字只在**其声明的负载形状**内使用，长时域 agentic search 的 +29%/84% 不得迁移到十几轮对话，也不得迁移成跨厂商通用值。与 §四（计费层）、§十（引擎侧块级哈希）分工：本条给 API 运行期清除策略与验收协议。

**提升层**：上下文工程 / 运行期策略 / 迁移验收。触发词：removal not summarization、compaction 是主策略、clear_tool_uses_20250919、clear_thinking_20251015、context-management-2025-06-27、按时间序清最旧 + 占位符、trigger/keep/clear_at_least/exclude_tools/clear_tool_inputs、最小清除量不达标则不应用、thinking clearing 必须列第一、型号代际默认分裂、客户端保留完整历史、清断点后前缀缓存失效、applied_edits 回执、count_tokens 预览、配对 memory tool、+29%/+39%/84% 范围限定。

### r755B 来源与判非（2026-11-15 实拉，逐字核验）
- `https://platform.claude.com/docs/en/build-with-claude/context-editing`（Anthropic 官方英文页）与 `https://platform.claude.com/docs/de/build-with-claude/context-editing`（德文页）、`https://docs.anthropic.com/en/docs/build-with-claude/context-windows`、`https://docs.anthropic.com/en/docs/build-with-claude/context-editing` — **WebFetch 全部被地区重定向至 `https://www.anthropic.com/app-unavailable-in-region?utm_source=country`**（docs.anthropic.com 亦重定向到 platform.claude.com），**如实登记：未取得官方页 WebFetch 一手全文**；德文页逐字内容按 **WebSearch 官方页快照**取证与引用（compaction 主策略 / 两策略名与日期 / beta header / 按时间序清最旧 / Platzhaltertext / clear_tool_inputs / 每策略独立配置），context-windows 页快照取「server-side compaction is the primary strategy」与「system prompt、每条 message（含 tool results/图片/文档）、tool 定义、输出含 extended thinking 全部计入窗口；prompt caching 下 input/cache_read/cache_creation 三者都算窗口」。
- `https://github.com/0xdarkmatter/claude-mods/blob/main/skills/claude-api-ops/references/compaction.md`（**WebFetch 200 全文逐字**：facts verified 2026-08-30、compaction is not the default、三约束与 remedy 顺序、选项代价表、break-even 算术、参数默认表、thinking clearing 必须列第一、型号代际默认、缓存交互与 clear_at_least、applied_edits 回执、count_tokens 预览、+29%/+39%/84% 与范围限定、memory tool 配对）— **第一独立域（第三方一手整合，明确标注对 platform.claude.com 与 anthropic.com 核验，立场登记不作唯一来源）**。
- `https://reference.langchain.com/javascript/langchain/index/ClearToolUsesEdit`（**LangChain 官方 API reference v1.6.6**；**WebFetch 200 全文逐字**：mirrors Anthropic 行为、placeholder、preserve most recent、excludeTools、clearToolInputs:false、trigger/keep 的 fraction 写法、`apply()` 三步契约「Check if editing is needed → Modify the messages array in-place → Return the new token count」）— **第二独立域（框架官方一手）**。
- `https://pkg.go.dev/github.com/deepnoodle-ai/dive@v1.36.0/llm`（Go 库类型定义，WebSearch 快照逐字：`ContextManagementEdit` / trigger 单位 / keep 单位 / `ClearAtLeast` 不达标不应用 / `ExcludeTools` / `ClearToolInputs` 默认 false 保留调用参数 / `ContextManagementResponse` 与 `OriginalInputTokens`）＋ `https://www.certsafari.com/anthropic/claude-architect-professional/learn/managing-long-conversations-compaction-context-editing-and-cache-trade-offs`（教材快照逐字：removal not summarization、按时间序清最旧+占位符、型号代际默认、server-side 不失效 thinking 而客户端编辑会失效、count_tokens 70,000→25,000）＋ `https://nerdleveltech.com/claude-memory-tool-context-editing-typescript-tutorial`（教程快照逐字：客户端保留完整未编辑历史、参数默认表、29/39/84 数字与「内部评测非独立可复现」限定）— **第三、四、五独立域交叉（库定义 / 教材 / 教程，立场逐条登记，不作结论唯一来源）**。
- **判重换道**：`clear_tool_uses` / `clear_thinking` / `context-management-2025-06-27` / `按时间顺序清除` / `removal` 全库 SKILL.md **0 命中**；`server-side compaction` / `clear_tool_inputs` / `thinking blocks` / `占位符` / `clear_at_least` 命中**全部在豆包自留地** `defaults/wb-context-compressor`（§4753 参数推导式、§1348 前缀改动致 thinking 失效、§1877/§2974/§3664 选型与滚动缓冲）与 `engineering/wb-execute-discipline` §3789（stale 上下文口号）——**WB 0 落地、不搬参数推导式与「服务端优先」结论**；改取「removal vs summarization 运行期分层 + 五参数各改哪个面 + 预览/回执/破点验收 + 型号代际默认分裂」。与本技能 §四/§五/§六/§八/§九/§十 结论不复用；与 r755A(MI)、r755C(RI) 信源域与结论不复用。
- **未采纳**：+29%/+39%/84% 与 660-turn 研究的 92–100%/$0.11/17s 等数值（厂商内部评测 / 单研究，仅按原文范围登记，不作普适工程事实）、`$5.50/MTok` break-even 价格推导、0.1×/1.25×/2× 缓存倍率（§四已落）、TS/Go/Python 代码段与产品 API 绑定、Claude 型号清单本身。

## r759B · 注意力汇聚（attention sink）：常数内存流式推理的硬约束，不是可省略的缓存优化（来源：Xiao et al.《Efficient Streaming Language Models with Attention Sinks》arXiv:2309.17453 / ICLR 2024，MIT News 官方报道全文逐字 + aiwiki.ai / edgechat.ai / devinfo.dev 多域交叉，2026-11-16 实拉）

> 与 §六/§七/§九/§十（cached_tokens 不减窗口压力·RULER 有效长度·NIAH 证明不了什么·前缀块哈希驱逐）分工：那些管「窗口内 token 怎么计费/怎么评估/怎么复用」，本节管「流超过训练长度后，缓存里必须钉住哪几块才不崩」——一条缓存驱逐的**硬正确性约束**，误删 sink 不是变慢而是困惑度断崖。

- **softmax 归一把残余注意力压到首 token，sink 是算术必然不是语义重要**：MIT News 逐字「The Softmax operation requires all attention scores to sum up to 1. Since most tokens aren't strongly related, their attention scores are very low. The model dumps any remaining attention score in the first token. The researchers call this first token an "attention sink"」；Han 逐字「We need an attention sink, and the model decides to use the first token as the attention sink because it is globally visible — every other token can see it. We found that we must always keep the attention sink in the cache to maintain the model dynamics」。devinfo 逐字「They are not semantically important. They are arithmetically necessary」。**判据：驱逐策略必须把 sink 位置特判钉住**——通用「删最旧/删低注意力」策略会静默删掉 sink（aiwiki 逐字「Heavy-hitter and sliding-window schemes that drop low-attention or old tokens will silently delete sinks unless they special-case them」），这与 §十「驱逐 refcount→LRU」是不同层：§十管普通 KV 块，本节管不可驱逐的锚点块。
- **驱逐 sink = 困惑度悬崖，不是渐进退化**：MIT News 逐字「researchers employ a "sliding cache" that bumps out the oldest tokens ... However, the model's performance often plummets as soon as that first token is evicted」；edgechat 逐字数字「Llama-2-7B with zero initial tokens kept reaches perplexity 3359.95」而保留四个 initial tokens 后「falls from 3359.95 to 9.59」。StreamingLLM 方案逐字「retaining four initial tokens is enough to recover full performance whereas one or two are not」（aiwiki）、「having four attention sink tokens at the beginning of the sliding cache leads to optimal performance」（MIT News）。**判据：验收要测「超过窗口那一刻」而非窗口内**——窗口内指标全绿不能外推到流式场景；sink 数量是模型族属性（预训练模型 4 个、sink-trained 1 个），不可拍脑袋设 1。
- **位置编码必须相对缓存固定 + sink 与量化/速度三面**：MIT News 逐字「the positional encoding of each token must stay the same, even as new tokens are added and others are bumped out. If token 5 is bumped out, token 6 must stay encoded as 6, even though it is now the fifth token in the cache」；edgechat 逐字 RoPE 实现「keys are cached before rotation and re-rotated to their cache positions at each decoding step ... For ALiBi models, the linear bias is applied contiguously over the cache」；速度逐字「when the cache has 256 tokens, the recomputation method takes 63 milliseconds ... while StreamingLLM takes 31 milliseconds ... 4,096 tokens, recomputation requires 1,411 milliseconds ... StreamingLLM needs just 65 milliseconds」「up to 22.2x speedup」「up to 4 million tokens」。aiwiki 补量化面「sink positions coincide with the largest activation outliers ... massive activations」，故 Preserve-First-N/KVSink 对 sink 保高精度。gpt-oss 2025 已内化 per-head sink logit（「not a real token but an extra entry in the denominator」）。**判据：滚动窗实现必须区分「原始文本位置」与「缓存位置」并显式重算位置编码；只搬窗口不重编码＝隐性错误；sink 还应受量化保护**。输入侧提示压缩 LLMLingua（prompt compression≠KV 压缩·困惑度删 token·预算控制器+迭代压缩+分布对齐·question-aware LongLLMLingua·结构化数据/前缀不压·用自有流量选 rate）。

**提升层**：长上下文推理 / 缓存驱逐正确性 / 流式部署验收。触发词：attention sink、StreamingLLM、softmax sum to 1、globally visible、sliding cache eviction、perplexity cliff、3359.95 → 9.59、four initial tokens、cache-relative positional encoding、RoPE re-rotate、ALiBi contiguous bias、22.2x、4 million tokens、massive activations、KVSink、learnable sink、gpt-oss sink logit、off-by-one softmax。

### r759B 来源与判非（2026-11-16 实拉，逐字核验）
- `https://news.mit.edu/2024/new-way-let-ai-chatbots-converse-all-day-without-crashing-0213`（**MIT News 官方，2024-02-13，WebFetch 200 全文逐字**：sliding cache 首 token 被逐即崩、softmax 归一/残余注意力压首 token、globally visible 解释、四个 sink token 最优、位置编码须固定、256→63/31ms 与 4096→1411/65ms、4M tokens、22x、训练时 placeholder token 只需一个 sink、TensorRT-LLM 集成、无法记住未存 token 的局限）— **第一独立域（一手机构报道，作者团队原话，立场登记）**。
- `https://aiwiki.ai/wiki/attention_sink/revisions/4`（**WebFetch WebSearch 全文快照逐字**：sliding window attention 超过窗口即崩、保留四个初始 token、1–2 个不够、4M tokens 稳定、22.2x、无需微调只改保留哪些 KV 与位置编码、ICLR 2024、Learnable Sink、gpt-oss 2025 per-head sink logit、五类响应表、heavy-hitter/sliding-window 静默删 sink、massive activations 与量化、Preserve-First-N/KVSink、register tokens）＋ `https://www.edgechat.ai/attention-sinks-and-streamingllm`（逐字：3359.95→9.59、cache-relative positioning、RoPE 预旋转缓存逐 step 重旋、ALiBi 连续 bias、生产落地 TensorRT-LLM/vLLM/HF 等）＋ `https://devinfo.dev/paper/attention-sinks-the-tokens-that-hold-everything-together`（逐字：arithmetically necessary、cliff 非渐变、4 sink、4M、22x、arXiv:2309.17453 完整著录）— **第二、三、四域交叉（技术百科/解读，立场逐条登记，不作唯一来源）**。
- `https://scholar.google.com.tr/citations?citation_for_view=...`（**WebSearch 快照逐字**：Xiao, Tian, Chen, Han, Lewis，2023/9/29，ICLR'24，摘要 "Window attention ... fails when the text length surpasses the cache size"、"attention sink ... keeping the KV of initial tokens will largely recover"、"infinite sequence lengths without any fine-tuning"、"up to 4 million tokens"、"22.2x"、引用 1632）— **论文本体著录交叉域（不冒充全文）**。
- **判重换道**：`attention sink` / `StreamingLLM` / `滑动窗口注意力` / `sliding window attention` / `infinite length` / `注意力汇聚` / `滚动缓存` 全库 SKILL.md **0 命中**；`streaming` 10 命中与 `KV cache` 3 命中逐条核归属——`defaults/wb-context-compressor`（豆包自留地：3792 语义+prefix caching、4463 SGLang KV cache 口号、1624 轨迹压进 KV cache）、`engineering/wb-execute-discipline`、`defaults/ci-context` §120/§140（本技能既有**换道声明**，明确「不重复性能口号，改取推理引擎块级机制层」）— **均为口号级/异命题，WB 0 落地**；本轮取「sink 为何是算术必然 + 驱逐 sink 的困惑度悬崖 + cache 相对位置编码 + sink 量化脆弱性」这一**正确性约束层**，与本技能 §六/§七/§九/§十 结论不复用；与 r758(PI 主观评测)、r757(AI/EI/SI)、r756(DI/VI/OI) 九模块结论不复用；豆包自留地 WB 0 落地。
- **未采纳**：gpt-oss / TensorRT-LLM / vLLM 具体产品版本与集成清单（时点事实）、22x/4M/3359.95 当普适定律（挂来源范围，随模型族变）、Learnable Sink / SoftMax1 / sigmoid attention 各方案的完整对比表（只记与 sink 存续的关系）、神经科学溯源与 BOS token 单一成因说（学界仍有争议）、具体量化位宽配置。

## r763B · 输入侧提示压缩（LLMLingua）：删掉目标模型最不需要的 token，与 KV 压缩是两个面（来源：Jiang et al. LLMLingua EMNLP 2023 / LongLLMLingua ACL 2024，Microsoft Research 官方项目页全文逐字 + Belgavi.AI Lab 深度解读 2026-10-03 全文逐字 + devinfo.dev《Prompt Compression Is Not KV Compression》逐字 + 微软博客/CSDN 交叉，2026-11-18 实拉）

> 与 §六/§七/§九/§十/§十一（tool context 四来源·cached_tokens 不减窗口·NIAH 证明不了什么·前缀块哈希驱逐·清除≠压缩）分工：那些管「窗口内 token 怎么计费/复用/评估/清除」或「KV 缓存侧」，本节管「**请求发出前，在输入侧永久删掉 token**」——压缩发生在模型读到之前，目标模型是黑盒也能用，与缓存/驱逐是不同层；误删否定词/数字/名字会让答案自信地错。

- **提示压缩 ≠ KV 压缩：一个在模型前（应用侧），一个在解码期（引擎侧）**：devinfo 逐字「One shrinks the KV cache the model holds during decoding. The other shrinks the prompt itself, before the model ever reads it」；「KV compression is a serving concern, inside the engine. Prompt compression is an application concern, in front of any model - including black-box APIs you cannot modify. You compress the input, then send it. The cheapest token is the one you never send」。微软官方逐字「employs a well-trained small language model after alignment, such as GPT2-small or LLaMA-7B, detects unimportant tokens in the prompt and enables inference with the compressed prompt in black-box LLMs, achieving up to 20x compression with minimal performance loss」；「a format that is difficult for humans to understand but can be well interpreted by LLMs」。**判据：本节手段不减 cached_tokens、不动 KV 块，它减的是「发送量/预填等待」**——与 §四/§十（计费与引擎侧复用）并报而不互顶；压缩后的 token 数须用**目标模型的 tokenizer 重数**（Belgavi 逐字库返回的是 GPT-3.5 tiktoken 口径），否则预算错配。LLMLingua-2 换成「从 GPT-4 标签蒸馏出的 keep/drop 分类器，一个编码器 pass，task-agnostic」，与基于困惑度的因果 LM 压缩器是两条路（前者快、后者 question-aware）。

- **三组件 = 预算控制器 + 迭代 token 级压缩 + 分布对齐；独立打分会整段误删**：Belgavi 逐字 Selective Context 两弱点「It treated every part of the prompt the same way, so an instruction was as likely to be cut as filler in a document. And it scored each unit independently, ignoring that once you delete one token, the surprise of the next one changes」。LLMLingua 三件逐字「① budget controller ... instruction and question are short and dense, while demonstrations are long and redundant. The controller assigns a higher keep-rate to the instruction and question and compresses the demonstrations harder ... ranks whole demonstrations by perplexity」；「② iterative token-level compression ... splits the text into segments and compresses them in order, scoring each segment conditioned on the already-compressed text before it. That way, the score of a token reflects what the target model will actually see, not what was in the original」；「③ distribution alignment ... a token that surprises the small model might be obvious to the large one or the reverse. The authors instruction-tuned the small model on text generated by the target model」。信息论口径逐字「self-information ... negative log of its probability. Perplexity over a span is the same quantity averaged and exponentiated ... a rare name, a figure or a domain term, carries a lot」。**判据：① 分段差异化保留率——指令/问题高保留、示例/文档狠压；② 必须按「已压缩后的上文」逐段重打分，一次性独立打分会把重复出现的短语整段抹掉**（do-not-panic 可视化逐字反例：同一短语在 8 个 demo 都出现，独立打分下每个都显得「可预测」而全删）；③ 换目标模型须重做小模型对齐，否则 surprise 分布错配。

- **question-aware（LongLLMLingua）+ 只在「长、可变、检索调好后仍必需」的段落压；具体数字只是论文口径**：Belgavi 逐字「Plain perplexity is question-blind ... a passage can be full of surprising tokens and still irrelevant to the user's question. LongLLMLingua (ACL 2024) makes every stage question-aware ... improving RAG performance by up to 21.4% while using about a quarter of the tokens」；粗粒度「ranks documents by how much each one makes the question likely: roughly, the perplexity of the question conditioned on the document」、细粒度「contrastive perplexity, the change in a token's surprise when the question is present ... reorders documents so the most relevant appear first, countering the lost-in-the-middle effect」「dynamic compression rates」「subsequence-recovery step that maps spans in the model's answer back to the original uncompressed text, so names and figures the compressor mangled can be restored」。**落地纪律逐字**：「Apply it only to long, variable context, never to a cached prefix, structured data or the question, and choose the rate from an evaluation on your own traffic rather than from paper figures」；先「Tune retrieval and turn on prefix caching first, then measure again」；「Compression often holds up on summary-style questions and fails first on questions whose answer is a specific number, date or identifier, because those are exactly the tokens a general-purpose scorer is least sure about」；保护手段 force_tokens/占位符/排除结构化段。do-not-panic 逐字拆穿口径：20× 里「Much of '20×' is dropping redundant demonstrations」（hand-picked 1-shot 422 tok 得 77.10 vs 方法 446 tok 79.08，无需压缩器）、GSM8K 79.08 vs 78.85 仅 0.23 分≈1319 题里约 3 题「nowhere near the noise line」。微软官方 insights 逐字「GPT-4 can recover all the key information from a compressed prompt-emergent ability」「trade-off between language completeness and compression ratio」。**判据：先用重排/前缀缓存等更便宜手段，仍不够才压；rate 用自有流量 sweep（准确率 vs token 曲线 + p95 压缩延迟）定，不抄 20×/21.4%；对数字/日期/ID 类问题优先保护或跳过压缩**。

**提升层**：输入侧成本治理 / RAG 上下文瘦身 / 黑盒模型适配。触发词：prompt compression、LLMLingua、LongLLMLingua、LLMLingua-2、perplexity/self-information、budget controller、iterative compression、distribution alignment、question-aware、contrastive perplexity、reorder lost-in-the-middle、subsequence recovery、prompt compression≠KV compression、force_tokens、sweep rate、20× 拆穿、emergent decompression、与前缀缓存分工。

### r763B 来源与判非（2026-11-18 实拉，逐字核验）
- `https://www.microsoft.com/en-us/research/project/llmlingua/llmlingua/?lang=zh-cn`（**Microsoft Research 官方项目页，WebFetch 200 全文逐字**：三模块、困惑度测冗余、对齐机制、黑盒可用、up to 20x、四场景 GSM8K/BBH/ShareGPT/Arxiv-March23、人难读 LLM 可解、GPT-4 可解压 emergent ability、BibTeX EMNLP 2023）— **第一独立域（方法官方一手）**。
- `https://www.aicassindra.com/blogs/prompt_engineering/prompt_compression_llmlingua.html`（**Belgavi.AI Lab 深度解读，2026-10-03，WebFetch 200 全文逐字**：self-information/perplexity 定义、Selective Context 两弱点、三组件逐字、LongLLMLingua 粗/细粒度 question-aware/重排/动态率/subsequence recovery、21.4% 与 quarter tokens、库调用与 force_tokens、自有流量 sweep 法、按题型拆结果、trade-offs 表、7 步落地、key takeaway「only long variable context, never cached prefix/structured data/question」）— **第二独立域（独立技术解读一手，库调用对 README 核验）**。
- `https://devinfo.dev/paper/prompt-compression-is-not-kv-compression` + `https://podcast.do-not-panic.com/viz/2026-10-14-llmlingua-compressing-prompts-with-small-model-token-pruning-ada2fe.html`（**WebFetch/WebSearch 逐字**：prompt vs KV 两面之分、最便宜 token 是没发的那个、独立打分 8 demo 全删反例、GSM8K 78.85→79.08≈3 题在噪声内、20× 多来自删冗余 demo、1-shot 422tok vs 方法 446tok、Shannon 1951 信息论源流）— **第三、四域交叉（技术解读/可视化，立场登记，数字口径冲突只取定性不择一）**。
- **判重**：全库 SKILL.md 精确扫描 `LLMLingua` / `prompt compression` / `提示压缩` / `困惑度剪枝` 仅 `wb-context-compressor`（1 处：r458C 驻留级别举例「LLMLingua-2 类压缩」）与 `wb-max-token-saver`（1 处：r540B agentic loop 四件套异命题）命中——**两处均在豆包自留地且为口号级/异命题，WB 0 落地**；目标技能 `defaults/ci-context` 0 命中；与 §四/§六/§七/§九/§十/§十一 结论不复用；与 r762(TI/PI/PDI)/r761(OI/EI/SI)/r760(AI/VI/DI) 九模块结论不复用。
- **未采纳**：20×/21.4%/0.23 分当普适收益（挂来源范围，fails first on 数字/日期/ID）、LLMLingua-2 模型清单与库调用参数当固定模板（随版本变）、Shannon 1951/CCNet 困惑度过滤全文、具体 GPU 显存/延迟数值、与缓存兼容的完整架构方案（本轮只给分工口径）。

## r767B · 注意力分数的两种时间窗：H2O 累积淘汰 vs SnapKV 预填充前选（来源：Zhang et al. H2O NeurIPS 2023 arXiv:2306.14048 alphaXiv 原文逐字 + Li et al. SnapKV NeurIPS 2024 arXiv:2404.14469 NeurIPS 官方 PDF 第 4.2/4.3 节逐字 + aiwiki/thepradip/lacuna 三域交叉，2026-11-19 实拉）

**这一节管什么**：§十管前缀缓存的**复用**，r759B 管不可驱逐的 sink **锚点**，r763B 管发送前的**提示压缩**。本节管第四件事——**解码期按注意力分数决定哪些 KV 块留下**：两个代表方法对「什么时候打分」给出相反答案，选错时间窗会静默丢信息。

### 三独点

1. **H2O＝累积注意力（历史）＋近端窗（当下）双保留，不是只留最近**：原文逐字「a small portion of tokens contributes most of the value when computing attention scores. We call these tokens Heavy Hitters」「a KV cache eviction policy that dynamically retains a balance of recent and H2 tokens」。机制＝每步对新 token 累加它收到的注意力分数、缓存满时淘汰累计分最低者但保住近端窗；形式化为动态子模最大化并给贪心近似保证。关键发现逐字「heavy hitters can be chosen from local statistics, using only attention accumulated up to the current step, without knowing future tokens」——**不需要预知未来**。对照实验（OPT-30B，20% 预算，5-shot）：COPA full=85 / local-only=48 / local+H2=84 ⇒ 近端窗单独用损失巨大，补上 heavy hitter 才回到接近全缓存。**判据：注意力稀疏（原文 OPT/WikiText 观测「over 95% sparsity in almost all layers」）不等于「旧 token 都可删」——被删的恰是累计分最高的少数；20% 预算、local/global 统计口径、具体 85/48/84 只作该实验设定下的定性证据，不迁移为普适数。** 与 r759B sink 分工：sink 是算术必然而非语义重要的首 token 锚点，H2O 的 heavy hitter 是累计分高、与共现频率强相关的语义要项，两者共存不可互相替代。

2. **SnapKV＝把「保留哪些」从解码期前移到预填充前，用 observation window 给每个 head 投票**：原文逐字「each attention head … consistently focuses on specific prompt attention features during generation. Meanwhile, this robust pattern can be obtained from an 'observation' window located at the end of the prompts」「automatically compresses KV caches by selecting clustered important KV positions for each attention head」。两阶段＝① 用提示末尾观察窗对先前位置投票（Eq.2），② 把选中的特征与观察窗内全部特征拼接存为压缩 KV。**判据：看「未来会不会需要」有两个时点——H2O 在生成中边走边累计，SnapKV 在生成前一次性判定；对固定长提示、一次性问询，预填充前选最省，对持续生成、问题会变，生成中累计更稳。** 重要边界逐字「important attention features change with different instructions」「This variability challenges the effectiveness of static compression methods that depend on constant weighted importance or fixed policies」⇒ 同一文档换问题会换要保留的位置，**静态按固定权重剪的压缩会与推理时注意力分布错位**；另「SnapKV cannot grant 'long-context powers' to a model that wasn't trained for it … only preserves the existing long-context capabilities」「does not reduce the time or memory required for the initial 'prefill'」——它优化解码期、不救预填充，也不给模型本来没有的长上下文能力。数字 3.6× 生成提速 / 8.2× 内存效率（16K 输入）、单 A100-80GB 380K token 均挂原文设定，不作通用承诺。

3. **「只留最高分位置」会切断信息完整性，必须聚类连周边一起留**：SnapKV 原文 §4.3 逐字「naively selecting the top features results in retaining only portions of details and then losing the completeness of the information. For example, such compression might cause the LLMs to retrieve only the country code of a phone number and hallucinate the rest」「Such sparse selection risks compromising the contextual integrity encapsulated in between features, thereby reducing accuracy」。解法＝用池化层做细粒度聚类，把被选中位置**周围**特征一并保留。**判据：按分数 top-k 逐点保留是反模式——高注意力位置之间夹着的内容（号码后半、日期、ID 后缀）恰是生成要抄的；验收须带「拆开就会被补全错」的完整实体用例（电话号码/日期/编号），不只看 top 位置命中率。** 与 r746B 检索侧「块完整性六项含 a rule with its exception」同构不同层：那条管检索块不要把例外切走，本条管 KV 淘汰不要把实体切碎。数字口径冲突如实登记：H2O 累积分与 SnapKV 观察窗分是两种打分时点，不互相比较「谁更准」。

### 来源
- `https://www.alphaxiv.org/ro/abs/2306.14048`（**H2O 论文 alphaXiv 原文+AI Overview 逐字，WebFetch 200**：abstract「dynamically retains a balance of recent and H2 tokens」、submodular 保证、local statistics 不需未来、95% sparsity、COPA 85/48/84、T4 12.7 vs 8.1 tok/s 及有效 batch 差异自陈）— **第一独立域（方法一手全文）**。
- `http://papers.nips.cc/paper_files/paper/2024/file/28ab418242603e0f7323e54185d19bde-Paper-Conference.pdf`（**SnapKV NeurIPS 2024 官方 PDF 第 4.2/4.3 节 WebSearch 逐字**：observation window 投票 Eq.2、instruction 变了重要位置就变、静态压缩失效、§4.3 池化聚类与电话号码国家码幻觉反例、380K/NIAH）＋ `https://proceedings.neurips.com.cn/paper_files/paper/2024/hash/28ab418242603e0f7323e54185d19bde-Abstract-Conference.html`（官方中文摘要逐字 3.6×/8.2×/16K/16 数据集）— **第二独立域（会议官方一手）**。
- `https://aiwiki.ai/wiki/h2o_kv_eviction` + `https://thepradip.github.io/KVCache-research/` + `https://lacuna.tiptreesystems.com/work/snapkv-llm-knows-what-you-are-looking/`（**WebFetch/WebSearch 逐字**：H2O 与 Scissorhands/StreamingLLM 的时间窗谱系、SnapKV 只优化生成期不减 prefill、LongBench 1024 缓存 vs H2O、与 Medusa 并行解码 2.2×）— **第三～五域交叉（技术百科/解读，立场登记）**。
- **判重**：全库 SKILL.md 精确扫描 `H2O` / `heavy hitter` 在 `defaults/ci-context` 仅 1 处（r759B 引 aiwiki「heavy-hitter/sliding-window 会静默删 sink」的异命题句，非本体）；`SnapKV` 仅在豆包自留地 `defaults/wb-context-compressor/references/knowledge-base.md` 1 处口号级命中，**WB 0 落地**；目标技能 `defaults/ci-context` 本体 0。与 §十（前缀复用）、r759B（sink 锚点）、r763B（提示压缩）结论不复用；与 r766(TI/PI/PDI)/r765(OI/EI/SI)/r764(AI/VI/DI) 九模块结论不复用。
- **未采纳**：H2O 子模目标函数完整公式与近似系数、各模型逐层 sparsity 曲线与具体显存数字、SnapKV pooling kernel 超参与 voting 伪码、Scissorhands/Keyformer/AhaKV 完整族谱（只取时间窗维度留作后续候选）、压缩与量化叠加的完整方案。

## r771B · RoPE 外推家族：位置插值与频率分配决定「训短用长」能否成立（来源：Zhong et al. COLING 2025 attention 视角 OpenReview beNTbglGFE + 位置编码综述 arXiv:2608.10021 全文逐字 + PI arXiv:2306.15595 / YaRN arXiv:2309.00071 / LongRoPE arXiv:2402.13753 一手口径 + 中文三线会战深度交叉，2026-11-19 实拉）

**这一节管什么**：§八 r742B 管「标称窗口≠有效长度」的评估陷阱，r759B/r767B 管解码期的 KV 保留。本节管另一件事——**模型只训了短序列，凭什么能在长序列上工作**：不改架构、只改 RoPE 频率/位置索引的外推家族。它决定「能读多长」的上限，与「读长了怎么不丢 KV」是正交的两层。

### 三独点

1. **PI / NTK-aware / YaRN 是三种不同的频率改造，不能当成一族参数互换**：PI（Position Interpolation）逐字「按比例下采样位置索引塞回原预训练窗口」，线性缩放、实现最简但会扭曲原始注意力分布；NTK-aware 是非线性策略，只改 RoPE base 频率、保住高频位置信息（高维少插值、低维多插值）；YaRN 用 ramp 函数按波长分维度混合 PI 与 NTK，再加 temperature 因子修正注意力分布漂移。COLING 2025 逐字：JS 散度显示 NTK 与 YaRN 在预训练长度内几乎零扰动、PI 显著扭曲原始 2K 注意力分布。**判据：「扩展上下文」先问是哪条频率改造路线——线性插值保形状但损高频分辨率、非线性改 base 保高频、混合式另加温度校正；换路线即换注意力分布，不是同一旋钮的档位。**

2. **外推成功的真因是「保住预训练注意力模式」，失败的真因是「注意力熵升高」，不是「位置索引算不出来」**：COLING 2025 从 attention 视角逐字三条发现：① 维持预训练长度的注意力模式改善外推；② 大注意力不确定性（attention entropy）导致检索错误；③ 用更长的 continual pretraining 长度能降熵、显著增强外推。检索失败与高熵区域精确对齐；证明「困难不在算位置、在于注意力是否仍聚焦」。NTK 在 PPL 上外推到 32×（4K→128K）优于 PI/YaRN（约 62K 起退化），把 NTK 在 32K 继续预训练可把 64K 测试的注意力熵压到 5 以下、几乎消除检索错误。**判据：外推方法好坏看「注意力模式是否保真 + 熵是否可控 + 有没有长序列继续预训练」，不看标称倍数；只改公式不做长上下文继续训练，检索仍会在高熵区崩。** 与 §八 r742B 分工：那条给「有效长度」的评估口径，本条给「为什么外推会失效、哪一族能救」的机制。

3. **训练长度开销与免微调档位按族分裂，标称上下文要连成本画像一起报**：一手口径逐字：PI 不到 1000 步微调即从 2K 扩到 32K、插值注意力分数上界比硬外推小约 600 倍；YaRN Llama2-7B 4K→128K 约 400 步微调、扩 32K 折算约 128 A100 小时、比此前省约 10× token；LongRoPE 非均匀插值配进化搜索、8× 内免微调、渐进训练做到 2M；落地侧 Qwen3-235B 双块注意力+MInference 262K→1M（RULER 92.5，但跑满 1M 约需 1000GB 显存）、Qwen3-Next 用 YaRN 4.0× 扩到 1M（RULER 91.8）。综述逐字结论：能算出训练长度之外的位置特征 ≠ 可靠长上下文泛化，扩展必须经短上下文保持/逐位置困惑度/检索/推理/长上下文代码多维评估。**判据：报「支持 X K 上下文」必须同时标路线（PI/NTK/YaRN/LongRoPE）、微调步数与训练长度、是否免微调、成本量级——数字挂原文模型与设定，不作普适承诺；这与 §八 r742B「标称窗口不是能力证据」同源，本条补「路线与成本画像」维度。**

### 来源
- `https://openreview.net/forum?id=beNTbglGFE`（**Zhong et al.《Understanding the RoPE Extensions of Long-Context LLMs: An Attention Perspective》COLING 2025 OpenReview 摘要＋lacuna.tiptreesystems.com 解读 WebSearch 全文逐字**：PI/NTK/YaRN 三法机制、保持预训练注意力模式、attention entropy 与检索错误对齐、JS 散度、NTK 32×、32K 继续预训练降熵到 <5）— **第一独立域（会议论文＋一手解读）**。
- `https://arxiv.org/abs/2608.10021`（**《Position Encoding in Transformers》技术综述 WebSearch 摘要逐字**：PI/RoPE scaling laws/NTK-aware/Dynamic NTK/NTK-by-parts/YaRN/LongRoPE/LongRoPE2 全族、频率分配与训练长度维度、能算位置特征≠可靠泛化、须多维评估）— **第二独立域（综述一手）**。
- `https://alishangtian.com/article/user-e7af3dc5e6`（**《长上下文的注意力之战》WebSearch 全文逐字**：PI <1000 步 2K→32K、分数上界小约 600 倍、NTK-aware 出自 Reddit bloc97、YaRN 400 步/128 A100 小时/省 10× token、LongRoPE 8× 免微调→2M、Qwen3 双块注意力 1M/1000GB 与 RULER 92.5）— **第三独立域（工程深度交叉，立场登记）**。
- **判重**：全库 SKILL.md 精确扫描 `位置插值`/`Position Interpolation`/`NTK-aware`/`YaRN`/`Dynamic NTK`/`NTK-by-parts`/`LongRoPE`/`RoPE 外推`/`attention entropy` 全 0 命中（本技能 r759B 的 `RoPE re-rotate` 是 cache 相对位置编码异命题，非外推）。本节与 r759B（sink 锚点）/r767B（KV 时间窗）/§八 r742B（有效长度评估）分工不复用；与 r770(TI/PI/PDI)/r769(OI/EI/SI)/r768(AI/VI/DI) 九模块结论不复用。**豆包自留地 WB 0 落地**。
- **未采纳**：RoPE base/波长/温度的具体公式与超参搜索（NTK-by-parts ramp 分段函数全文）、LongRoPE2 进化搜索伪码、各模型逐位置困惑度曲线、Dynamic NTK 的 batch 动态换算实现、MInference 内核细节（本轮只取外推路线选择与失效机制）。

## r775B · KV 缓存低比特量化（KIVI）：key 逐通道、value 逐 token 的非对称 2bit（来源：Liu 等《KIVI: A Tuning-Free Asymmetric 2bit Quantization for KV Cache》ICML 2024 PMLR 235 arXiv:2402.02750v2 摘要+HTML 全文 WebFetch 200 逐字 + pmlr.com.cn 中文摘要全译 + compilenrun《KV Cache Compression and Quantization》全文逐字 + KVQuant arXiv:2401.18079 交叉，2026-11-19 实拉）

### 三独点
1. **key 与 value 必须沿不同维度量化，因为误差传播路径不同**：KIVI 逐字 "key cache should be quantized per-channel, i.e., group elements along the channel dimension and quantize them together"——key 有 "some fixed channels exhibit very large magnitudes"，逐通道把误差 "confine ... to each individual channel without impacting the other normal channels"；value "there is no obvious outlier pattern" 但 "it can only be quantized per-token because it is used to calculate the attention output, which is essentially a value cache mixer"，逐 token 把误差限制在单 token，"quantizing other tokens does not affect the accuracy of important tokens"。判据：**量化/压缩前先问「这个张量的误差会顺着什么路径传播」**——key 误差经 softmax 指数放大可把注意力挪到错 token，value 误差只过加权平均被稀释；故 key 通常应比 value 分更多 bit，二者不能一刀切同一粒度。与本技能 §r767B（H2O/SnapKV 按注意力分数选留哪些 token）互补不复用：那条减 token 数，本条减每 token 字节数，可叠加。
2. **逐通道量化与自回归流式天然冲突，KIVI 用「分组 + 残差全精度缓冲」化解**：一手逐字 "per-token quantization aligns well with streaming settings, allowing newly quantized tensors to be directly appended ... by token dimension"，而 per-channel "spans across different tokens, which cannot be directly implemented in the streaming setting"；KIVI 把 key/value cache 各拆 grouped（够一组才做 group-wise 量化）与 residual（不足一组）两部分，"the residual key cache and value cache are kept in full precision"，算注意力时 tiled matrix multiplication 合并。残差缓冲同时保住最近 R 个 token 的全精度——注意力通常对近端权重高。判据：**跨 token 才能算统计量的压缩，必须显式设计「攒够一组再压 + 未成组保精度 + 合并时不出流」三件套**，否则要么阻塞流式、要么用单 token 估统计量而失真；这与 §r751B vLLM 前缀块级哈希「稳定块连续、动态内容放末尾」是同一流式约束的两种解法。
3. **2bit 收益必须连模型/是否含权重/批量/吞吐口径一起报，不可裸报倍率**：一手逐字 "compress KV cache to 2bit and bring 2.6× peak memory usage reduction for Llama-2-7B, with little to no accuracy drop"、"up to 4× larger batch size and brings 2.35×~3.47× throughput"，且 "2.6× less peak memory (including model weight)"（含模型权重）。KVQuant（Hooper 等 2024）在前述上再加：Pre-RoPE 量化（旋转会混通道对、模糊 outlier 结构，反量化后重施旋转）、逐层非均匀量化、少量 outlier 单独全精度存，做到 LLaMA-7B 八卡 10M 上下文。判据：**报「压缩 X 倍」须标明分母是 KV cache 还是含权重峰值、位宽、模型族、批量与吞吐**；数字挂原文设定不作普适承诺——与 §八 r742B「标称窗口不是能力证据」、§r771B「路线与成本画像」同族。

### 来源
- `https://arxiv.org/html/2402.02750v2` + `https://arxiv.org/pdf/2402.02750v2`（**Liu et al. KIVI ICML 2024 PMLR 235 摘要+HTML 全文 WebFetch 200 逐字**：key 固定 outlier 通道→逐通道、value 是 attention output 加权混合→逐 token、grouped/residual 拆分、残差全精度、2.6× 峰值内存含权重、4× 批量、2.35~3.47× 吞吐）— **第一独立域（会议论文一手全文）**。
- `https://pmlr.com.cn/v235/liu24bz.html`（**PMLR 中文摘要全译 WebSearch 逐字**：逐通道 key/逐 token value 依据、无调参 2bit、Llama/Falcon/Mistral 峰值内存 2.6× 与吞吐口径）— **第二独立域（会议记录中文一手，立场登记）**。
- `https://www.compilenrun.com/docs/ai/llm/llm-quantization/llm-kv-cache-quantization/`（**Compile N Run《KV Cache Compression and Quantization》WebSearch 全文逐字**：FP8/INT8 逐 token 在 4bit 以下 key 失效、key outlier 通道同名尺度把小值压成零、residual buffer 最近 RRR token、KVQuant Pre-RoPE/非均匀/离群单列与 10M 上下文、key 误差 δk 经 qᵀδk/√d_h 再被 softmax 指数化 vs value 误差只过加权平均）— **第三域（工程深度交叉）**。
- `https://www.cnblogs.com/SCCQ/p/19837994.html`（**博客园《KV Cache 优化全景解析》WebSearch 全文逐字**：KIVI 逐通道/逐 token 对照表、KVQuant 四创新、LLaMA-3 8B KV 显存算例）— **第四域（中文工程交叉，立场登记）**。
- **判重**：全库 SKILL.md 精确扫描 `KIVI`/`逐通道量化`/`per-channel`/`2bit`/`残差缓冲`/`outlier channel` 在 ci-context 正文 0 命中；本节与 §r759B（attention sink 量化脆弱性/KVSink）、§r767B（H2O 累积分 vs SnapKV 观察窗，按分数留 token）、§r751B（vLLM 前缀块级哈希与驱逐）分工不复用；与 r774(TI/PI/PDI)/r773(OI/EI/SI)/r772(AI/VI/DI) 九模块结论不复用。**豆包自留地 WB 0 落地**。
- **未采纳**：KIVI 的非对称 min-max 量化公式与零点/尺度计算、residual length R 与 group size 具体取值、tiled matmul 内核实现、KVQuant 逐层数据类型搜索伪码、Apple 2025 端侧模型层复用 37.5% 等他家数字（本轮只取量化维度选择与误差传播两条可操作口径）。

## r779B · 软 token 上下文压缩（gist / AutoCompressor）：第三面——把文本压成可缓存的学习表征（CI · 2026-11-20 实拉，多独立域交叉）

> 来源：Chevalier 等《Adapting Language Models to Compress Contexts》arXiv:2305.14788v2（AutoCompressor，EMNLP 2023）HTML/PDF 全文 WebFetch 200 逐字（第一手）+ Fedorenko 等《Learning to Compress Prompts with Gist Tokens》arXiv:2205.10686 官方 GitHub jayelm/gisting + 学术中心中文摘要 WebSearch 逐字（第二独立域）+ Shopify 工程实践经 InfoQ 中文 WebSearch 逐字（4:1/TTFT/QPS 生产数字，第三域）+ Medium tokenization 深度解析 WebSearch 逐字（训练机制交叉，第四域）。

### 三独点
1. **软 token 压缩是与「提示侧硬删」「KV 侧低比特/剪枝」正交的第三面——它压的是行为等价的学习表征**：AutoCompressor 逐字 "Summary vectors are short soft prompts ... one or two orders of magnitude shorter than the pre-compressed plain text, that are obtained from the output states of a language model"；gisting 训练出的 gist token 目标是让模型输出分布尽可能接近读完整提示。判据：**三种压缩改变的层不同**——§r763B LLMLingua 在模型读到之前永久删 token（黑盒 API 可用）、§r775B KIVI/§r767B H2O-SnapKV 在引擎/解码期缩 KV（不减发送量）、本节软 token 需要**训练/微调**把长文本编码进少量可学习向量（改的是模型侧，不是输入也不是缓存），因此**只有能改权重或自带训练流程时才可用，纯黑盒 API 不适用**。Shopify 生产实证 gist 与前缀缓存**互补叠加**：缓存省掉已缓存序列的 KV 重算、但解码仍要处理这些张量，gist 用更短序列替代长提示进一步省，二者一起用（4:1 压缩、TTFT 438→354ms、端到端 6.8→4.2s、QPS 20.2→23.4）。
2. **两种主流软压缩的结构差别在「能否跨段累积」与「训练是否需改注意力掩码」**：AutoCompressor 相对 RMT 的关键差异逐字 "we introduce summary accumulation, in which summary vectors from all segments are concatenated to produce the summary of the entire document"，并把所有先前段摘要拼成 σ<ᵢ 前缀给当前段；训练 "with randomly segmented inputs so they can better compress contexts of variable lengths"。gisting 则 "by simply modifying Transformer attention masks to encourage prompt compression"，可在标准指令微调上零额外成本训练，把 gist 嵌入写回模型嵌入矩阵、注册为特殊 token，推理时无需自定义掩码/额外编码器。判据：**选软压缩要先问「信息要不要跨多个块累积」**——要（长文档逐段、摘要向量跨段拼接）走 AutoCompressor 式 summary accumulation；只是固定系统提示反复用走 gisting 式一次性 gist token；随机分段训练是「块长可变仍稳」的必要条件，不做会让下游固定长度评测虚高。
3. **软压缩的收益与代价必须连分母和「丢了什么」一起报，不能裸报倍率**：一手逐字上限口径——gisting "up to 26x compression of prompts, resulting in up to 40% FLOPs reductions, 4.2% wall time speedups"；Shopify 生产是 4:1（6000→1500 gist token）；AutoCompressor 摘要向量比明文短 1–2 个数量级。但限制必须并报：一手逐字 "summary vectors ignore some useful information that is accessible via full attention"、只测到 OPT-2.7B/Llama-7B、"Summary accumulation still leads to quadratic complexity with increasing number of segments, albeit at a much lower rate than full attention"。判据：**报「压缩 X 倍/提速 Y%」须标明分母（提示 token / FLOPs / wall time / 生产 TTFT）、模型规模与是否需训练**；验收要带「全注意力能答但摘要答错」的专例——与 §r767B「top-k 逐点留会切断实体完整性」、§r742B「标称窗口不是能力证据」同族：压缩省下的量不能替代「信息是否还在」的检验。

### 来源
- `https://arxiv.org/html/2305.14788v2` + `https://arxiv.org/pdf/2305.14788v2`（Chevalier 等 AutoCompressor EMNLP 2023 arXiv:2305.14788v2 HTML/PDF 全文 WebFetch 200 逐字：summary vectors 是 soft prompts 短 1–2 数量级、summary accumulation 拼接所有先前段、随机分段训练、三条限制逐字）— 第一独立域（会议论文一手全文）。
- `https://github.com/jayelm/gisting` + `http://studyai.com/xueshu/paper/detail/9278235358`（Fedorenko 等 gist tokens 官方仓库 README 与中文论文摘要 WebSearch 逐字：修改注意力掩码零额外成本训练、26x 压缩/40% FLOPs/4.2% wall time、gist masking/pos_control/neg_control 三条件）— 第二独立域（一手代码库+论文摘要）。
- `https://www.infoq.cn/article/WlJkEfJxMgaK9o91ow2Z`（InfoQ 中文《Shopify 推出 Gisting》WebSearch 全文逐字：教师-学生 KL 散度两步流程、gist 嵌入写回嵌入矩阵注册特殊 token、4:1/TTFT 438→354/端到端 6.8→4.2/QPS 20.2→23.4、与前缀缓存互补叠加）— 第三域（生产工程一手中文）。
- `https://medium.com/@gulatiaditya1305/how-tokenization-shapes-llms-a-complete-guide-from-bpe-to-gist-tokens-vocabularies-embeddings-447564d76667`（WebSearch 全文逐字：gist token 冻结主模型只训嵌入、教师-学生 KL/Cross-Entropy、一次训练跨查询复用、prompt 变了要重训）— 第四域（技术解析交叉）。
- **判重**：全库 SKILL.md 精确扫描 `gist token`/`AutoCompressor`/`soft prompt`/`summary accumulation`/`gisting` 在 ci-context 正文 0 命中（description 无这些词；§r763B 是提示侧硬删、§r775B 是 KV 侧量化、§r751B 是前缀缓存块级哈希）；与本技能既有压缩/缓存各节分工不复用；与 r778(TI/PI/PDI)/r777(OI/EI/SI)/r776(AI/VI/DI) 九模块结论不复用。**豆包自留地 WB 0 落地**。
- **未采纳**：AutoCompressor 的 BPTT/梯度截断步数与压缩步超参、gisting 的 DeepSpeed 多卡训练配置与 wandb 指标名、具体 VOTE/XOR 门电路实现、Shopify autosearch 调参细节（属训练实现细节，不迁移为通用上下文工程纪律）。

## r783B · KV Cache 分层放置（tiered placement）：机制已解决，放置策略才是产品（CI · 2026-11-20 实拉，多独立域交叉）

> 来源：arXiv:2609.16215《Where Should the KV Cache Live? Placement Policies Across GPU, CPU, and SSD for Long-Lived Sessions》HTML 全文 WebFetch 200 逐字（第一手）+ SciXa《Tiered KV-Cache Designs Across the GPU-to-Host Memory Hierarchy》WebFetch 200 全文逐字（第二独立域）+ Accela Zh《Recent Articles Reading: KV Cache, Jev, AI Storage》WebSearch 全文逐字（L0–L7 层级与成本模型，第三域）+ 邵杰《Distributed KV Cache Management》WebSearch 全文逐字（六范式对照表，第四域交叉）。

### 三独点
1. **放置（placement）与量化/驱逐/前缀缓存正交：前者决定"压缩后的块物理上放哪"，不是又一种压缩**：arXiv 逐字 "KV quantization and eviction shrink the cache; placement is orthogonal and complementary, deciding where the (possibly compressed) blocks physically live."；字节成本机械式 `2 · L · Hkv · dh · b`（leading 2 for key and value），架构族各动一个因子——MQA 把 Hkv 压到 1、GQA 分组共享（8B 32 query / 8 KV = 1/4 成本）、MLA 压成低维 latent（DeepSeek-V2 报约 93% cache reduction）、滑窗按 w 封顶每层不再随序列增长。判据：本技能 §r775B KIVI（低比特）/§r767B H2O-SnapKV（剪枝）/§r751B vLLM 前缀缓存（块级哈希）改的是"块里装什么/多少个"，本节改的是"块放哪一层"，四条**可叠加而非互斥**。
2. **卸载的收益或饥饿取决于"每步驻留集能否留在 HBM"，因为注意力每步重读全部驻留 KV，不是只读新 token**：SciXa 逐字 "Offloading to host DRAM or flash pays for throughput-oriented, large-batch generation where transfers amortize; it starves latency-bound decode unless the per-step resident set stays in HBM, because attention re-reads the resident cache every step and that read stream is what must fit the link budget."；arXiv 逐字 HBM 比 SSD 快数百倍，"a wrong placement either wastes HBM on cold blocks or stalls decoding while a hot block is fetched from disk"，甚至 "Fetching a hot block from SSD mid-decode can cost more than recomputing it"。判据：把 KV 挪到 DRAM/SSD **不会减少每步要读的量**，只改变读走哪条链路——报"卸载省显存"必须并报 TTFT/TBT 与链路预算，吞吐型大 batch 的收益不可外推到延迟型单请求。
3. **放置策略是工作负载相关的开放问题，核心是准入成本模型而非单一 LRU**：arXiv 逐字 "A document-QA service with heavy prefix reuse wants different placement than an agent that revisits recent tool outputs, which wants different placement than a long single chat."；三策略族 = recency（LRU，近期用留高层）/ reuse frequency（共享前缀常重访留高层）/ predicted reuse（InfiniGen 式廉价预测下一轮碰哪些块），"heavy prefix reuse favours reuse-frequency, while recency-driven growth favours recency"；准入是"驻留成本 vs 预期重传成本"（residency cost versus expected retransfer cost），基准 Bélády 最优（需未来、在线不可达），工程修法 2Q（二次引用才晋升，抗扫描污染）/ LIRS（按重用距离）/ ARC（自适应平衡 recency 与 frequency 分区）。SLO 层：capacity-aware 问"装得下吗"，SLO-aware 问"能兑现承诺吗"，Mooncake 式全局调度器会 **early rejection** 预测无法达标请求而非接纳后拖垮后面全部请求。判据：给 agent 设计上下文缓存分层时，先按工作负载重用结构（重前缀 / 重近期 / 重工具输出）选策略族，再按驻留与重传成本做准入，最后用 TTFT/TBT 而非容量做验收；"命中率 X%"不写工作负载口径无法归因。

### 来源
- `https://arxiv.org/html/2609.16215v1`（WebFetch 200 全文逐字：placement 与 quantization/eviction 正交、KV 字节公式、HBM 比 SSD 快数百倍、三工作负载与三策略族、准入成本模型 + Bélády + 2Q/LIRS/ARC、Mooncake/LMCache/FlexGen/InfiniGen/AttentionStore 机制分野、SLO-aware）— 第一独立域（论文一手全文）。
- `https://scixa.com/article?lang=en&slug=tiered-kv-cache-designs-memory-hierarchy`（WebFetch 200 全文逐字：per-token 2·L·Hkv·dh·b、MQA/GQA/MLA/滑窗因子、offloading 吞吐 vs 延迟饥饿、驻留集与 link budget、准入成本模型与 Bélády、2Q/LIRS/ARC、Mooncake 全局调度与 early rejection、TTFT/TBT）— 第二独立域（技术综述一手全文）。
- `https://accelazh.github.io/paper%20reading/Recent-Articles-Reading-KV-Cache-Jev-AI-Storage`（WebSearch 全文逐字：L0–L7 层级、cache value ≈ P(future reuse) × prefill cost saved − fetch cost − capacity/network cost、worker score 公式、路由热点与局部性权衡、GPUDirect/RDMA/NIXL 把 CPU 移出 I/O 路径）— 第三域（工程阅读一手）。
- `https://icarus.shaojiemike.top/2026/08/24/Work/Artificial%20Intelligence/Inference/Distributed-KV-Cache-Management`（WebSearch 全文逐字：本地分页 / 弹性序列并行 / 层级卸载 / P-D 解耦 / 全局 KV 服务 / 语义化压缩六范式对照与各自失效条件）— 第四域交叉。
- **判重**：全库 SKILL.md 精确扫描 `tiered KV`/`分层放置`/`placement policy`/`Bélády`/`2Q`/`LIRS`/`ARC`/`early rejection` 0 命中本体；本技能 r779B「未采纳」曾把 `Mooncake 分布式 KV` 列为"产品绑定与运维细节"——本轮取的是跨产品的 placement **策略方法论**（工作负载相关准入、SLO-aware），不是 Mooncake 产品运维，粒度不同；按用户"改了就删"铁律，已同步从 r779B 未采纳清单移除该短语，避免新旧并存。与本技能 §r775B（KV 量化）/§r767B（H2O-SnapKV 剪枝）/§r751B（前缀块级哈希与驱逐）/§r755B（context editing 清除）分工不复用；与 r782(TI/PI/PDI)/r781(OI/EI/SI)/r780(AI/VI/DI) 九模块结论不复用。**豆包自留地 WB 0 落地**。
- **未采纳**：Mooncake RDMA / Transfer Engine 具体配置、G1–G7 各层硬件型号与容量阈值、NVIDIA Dynamo / BlueField-4 STX 产品细节、KVQuant / CacheGen 压缩流实现、PagedAttention 显存分页内核（属产品绑定与实现细节，只取跨产品的放置策略判据）。

## r787B · IO 感知精确注意力（FlashAttention）：瓶颈是 HBM 读写，不是 FLOPs——省内存不靠近似（CI · 2026-11-22 实拉，多独立域交叉）

> 来源：Dao et al.《FlashAttention: Fast and Memory-Efficient Exact Attention with IO-Awareness》arXiv:2205.14135 HTML 全文 WebFetch 200 逐字（IO 复杂度/tiling/重计算/下界，第一手）+ NeurIPS 2022 官方 Supplement PDF WebSearch 全文逐字（tiling 阻止 N×N 物化、7.6×、O(N²d²M⁻¹)，第二独立域）+ researchpapers.dev《FlashAttention Explained》WebSearch 全文逐字（exact 非近似、FLOPs 反增、为何省内存，第三域）+ X-MOL 中文报道 WebSearch 全文逐字（两大技术中文逐字，第四域交叉）。

### 三独点
1. **精确注意力的瓶颈是 HBM 读写而非算力：省内存靠 IO 感知，不是降低 FLOPs 或转近似**：原文逐字 "compute speed has out-paced memory speed ... most operations in Transformers are bottlenecked by memory accesses"；"FlashAttention ... computes exact attention with far fewer memory accesses"，目标是 "avoid reading and writing the attention matrix to and from HBM"。判据：**"注意力太慢/太长"先分是算力瓶颈还是内存带宽瓶颈**——后者即使 FLOPs 不降甚至增加也能墙钟更快；本技能 §r763B LLMLingua（删 token）/§r775B KIVI（低比特）/§r767B H2O-SnapKV（剪枝）都在改"送进去的量"，本节改"同一份精确计算怎么在存储层级间搬运"，四者正交可叠加。
2. **两件套 = tiling 增量 softmax + backward 重计算：用片上 SRAM 换掉大矩阵的 HBM 往返**：原文逐字两挑战 "(i) computing the softmax reduction without access to the whole input (ii) not storing the large intermediate attention matrix for the backward pass"，对应 "(i) split the input into blocks and make several passes over input blocks, thus incrementally performing the softmax reduction (also known as tiling)；(ii) store the softmax normalization factor from the forward pass to quickly recompute attention on-chip in the backward pass"；NeurIPS 逐字 tiling "prevent materialization of the large N×N attention matrix on (relatively) slow GPU HBM"。判据：**"必须保存中间态给反向"不是硬约束，可用"存归一化因子 + 反向重算"换掉**——这是用计算换 IO 的经典翻盘（"even with the increased FLOPs ... runs faster ... memory linear in sequence length"）；agent 设计长链推理缓存/回滚同理，保存摘要因子而非全量中间态、需要时重放，可能比存全量更省。
3. **收益有 IO 复杂度下界与分母口径，不可当普适倍率**：原文逐字 FlashAttention 需 "O(N²d²M⁻¹) HBM accesses（d=head 维、M=SRAM 大小）"vs 标准 "Ω(Nd+N²)"，"up to 9× fewer"；且给出下界 "no exact attention algorithm can asymptotically improve on the number of HBM accesses over all SRAM sizes"；墙钟数字 3× GPT-2(1K)/15% BERT-large/2.4× LRA，路径 X 16K 与 block-sparse 64K 才首次超随机。判据：报"快 X 倍/省 X 内存"必须标 head 维 d/SRAM M/序列长/是否 exact（block-sparse 是近似，2-4× 更快但非 exact）/分母（attention 核 vs 端到端）；**exact 路径不能把近似方法的倍率据为己有**，与 §r742B 标称窗口非能力证据同族。

### 来源
- `https://arxiv.org/html/2205.14135v1`（WebFetch 200 全文逐字：IO-aware 论点、两挑战与 tiling/重计算两件套、O(N²d²M⁻¹) vs Ω(Nd+N²)、下界、block-sparse 近似、3×/15%/2.4×、Path-X 16K）— 第一独立域（论文一手全文）。
- `http://papers.nips.cc/paper_files/paper/2022/file/67d57c32e20fd0a7a302cb81d36e40d5-Supplemental-Conference.pdf`（WebSearch 全文逐字：tiling 阻止 N×N 物化外/内双层循环、7.6× attention 核加速、精确注意力与 block-sparse 变体、更低 IO 复杂度）— 第二独立域（顶会官方 PDF）。
- `https://researchpapers.dev/en/papers/flashattention-io-aware-attention`（WebSearch 全文逐字：core 是 exact 输出相同、只 block-sparse 近似、FLOPs 反增、内存线性、已内建进主流栈多间接使用）— 第三域（技术解读一手）。
- `https://m.x-mol.com/news/770514`（WebSearch 全文逐字：两大技术中文逐字、"即使重计算FLOPs增加运行更快内存序列线性"、最多减 9× HBM 访问）— 第四域交叉。
- **判重**：全库 SKILL.md 精确扫描 `FlashAttention`/`IO-aware`/`IO 感知`/`online softmax` 0 命中本体（`defaults/wb-context-compressor` 的 tiling 是切块检索异命题且属豆包自留地 WB 0 落地）；本技能 §r783B 曾把 `PagedAttention 显存分页内核` 列未采纳（那是显存分页产品实现，本节是 IO 感知精确注意力算法，粒度不同已如实登记）；与 §r763B/§r775B/§r767B/§r751B/§r783B 分工不复用；与 r786(TI/PI/PDI)/r785(OI/EI/SI)/r784(AI/VI/DI) 九模块结论不复用。**豆包自留地 wb-execute-discipline / wb-context-compressor WB 0 落地**。
- **未采纳**：CUDA 内核融合具体实现、多 GPU / kernel regression / block-sparse matrix multiply 扩展、FlashAttention-2/3 版本演进细节、具体 SRAM 阈值分配（属实现与版本细节，只取三条可机检口径）。

## r791B · MemGPT 虚拟上下文管理：让模型自己按水位换页，宿主固定截断是另一条路（CI · 2026-11-22 实拉，多独立域交叉）

### 三独点
- **分页类比与三段主上下文 + 两类外存**：原文逐字 virtual context management「draws inspiration from hierarchical memory systems in traditional operating systems which provide the illusion of an extended virtual memory via paging between physical memory and disk」；主上下文＝RAM 三段（只读系统指令 / 可经函数读写的 working context / FIFO 消息队列，队首是被驱逐消息的递归摘要），外部＝磁盘两类（recall storage 可按时间戳/文本/embedding 检索；archival storage 通用读写长期溢出）。与 §r755B context editing（宿主按规则定点清除）正交——那是服务端替你删，这是模型自己换页；与 §r763B 提示压缩（永久删 token）正交——那是删发送量，这是搬去外存可召回。
- **水位阈值 + 自导向换页 + 可召回**：约 70% 插 memory pressure 警告让模型把重要信息写入 working context 或 archival、到 flush 阈值驱逐并更新递归摘要，被驱逐项仍在 recall 可再取回；检索分页防溢出、`request_heartbeat=true` 一回合链式多步检索，由模型决定何时换页而非宿主固定截断。判据：上下文管理要有「水位线 + 溢出可召回 + 摘要失真登记」三件套，只有 truncate 没有 recall 路径的系统在被问及被驱逐内容时无法自证。
- **递归摘要是静默失真面、收益须挂同 retriever 口径**：被驱逐消息压成递归摘要保 gist 丢细节，论文自承未量化；DMR 32.1%→92.5%（GPT-4）是在 same retriever / top-K cosine over ada-002 下取得，不能当「任意上下文管理都提升 3 倍」；限制逐条登记：评测集小、部分题 LLM 生成 + LLM judge、额外函数调用成本/延迟未报、working context 无整合机制可陈旧或矛盾。报提升须带基线同 retriever、评测集规模、函数调用成本三栏。

### 来源
- `https://skyao.net/learning-ai-agent/timeline/2023/memgpt/paper`（**WebFetch 200 全文逐字**：Packer 等 2023 arXiv:2310.08560 中文逐字、三段主上下文、70% 警告与 flush、recursive summary、heartbeat、DMR 数字）— 第一独立域（论文一手中文译）。
- `https://www.edgechat.ai/memgpt`（**WebFetch 200 全文逐字**：英文逐字 virtual context management / recall+archival / self-directed edits / paginated retrieval / interrupts / 2024-09 更名 Letta；并登记 Zep 94.8% vs 93.4%、评测小集/LLM judge/成本未报/working context stale 等限制）— 第二独立域（技术百科一手英文）。
- `https://beancount.io/bean-labs/research-logs/2026/05/02/memgpt-towards-llms-as-operating-systems`（**WebSearch 逐字**：70% 警告 100% flush 与递归摘要、DMR 32.1→92.5 / 35.3→93.4、嵌套 KV 基线 0%、与 Lost-in-the-Middle 关联）— 第三域（研究日志逐字，非 WebFetch 不冒充全文）。
- `https://github.com/VanGong1999/llm-agents-interview/blob/main/CS329A%E8%87%AA%E6%88%91%E6%94%B9%E8%BF%9B%E6%99%BA%E8%83%BD%E4%BD%93/papers/memgpt.md`（**WebSearch 逐字**：Main context 三段 / External recall+archival / Queue manager pressure+flush / function calling 自我换页 / heartbeat 链式）— 第四域交叉（课程笔记立场登记）。
- **判重**：全库 SKILL.md 精确扫描 `MemGPT`/`virtual context management`/`自导向换页`/`recall storage`/`archival storage` 在 ci-context 0 命中；r783B 曾把 `PagedAttention 显存分页内核` 列未采纳（那是**显存**分页产品实现，本节是**上下文 token** 的分层换页，粒度不同已如实登记）；豆包自留地对 MemGPT 有口号级提及但 WB 0 落地且与本轮参数/阈值/失真口径不复用。与 §r755B/§r763B/§r783B/§r787B 分工不复用；与 r790/r789/r788 九模块结论不复用。**豆包自留地 WB 0 落地**。
- **未采纳**：Letta 产品化细节、Zep 时序图记忆对比数字、具体 top-K/embedding 型号参数、函数调用成本数字（论文未报），只取三条可机检口径。

## 缓存复用 KV：CacheBlend 让非前缀块也能复用，代价是选择性重算（r795H 独立实拉 2026-11-22，≥2 独立域一手交叉，3 独点）

§前缀缓存块级链式哈希管「公共前缀」复用，本章管**块顺序会变的场景**：多文档 RAG / 多轮共享参考里，同一块出现在不同位置，传统 prefix caching 因忽略与前文 cross-attention 而直接失效。

**独点1** 非前缀判据：A/B 对照——同一文档块分别置于 prompt 位置 0 与 k>0，两次都应命中缓存；若 cache key 含「必须是公共前缀」约束则不合格。论文逐字：reused chunks「are not always the input prefix…ignore the text's cross-attention with the preceding texts」；引用必须是 `arXiv:2405.16444`（真实标题 CacheBlend: Fast Large Language Model Serving for RAG with Cached Knowledge Fusion），不得写 2501.xxx。

**独点2** 选中即重算：命中后不能直接拼 KV，须按「新算 KV 与载入 KV 的逐 token 偏差」降序取 top-k（HKVD tokens）重算，其余复用；论文给出 15% tokens 时 KV 加载可掩盖重算延迟，机检 `recompute_tokens/total_tokens ≤ 0.15` 为零额外延迟候选，但跨模型/硬件须实测 TTFT，不能当普适常数。

**独点3** 场景判据：多文档 RAG、多轮共享参考、长上下文 agentic 才需要非前缀复用；固定单前缀场景用 prefix caching 即可。论文报 TTFT 降 2.2–3.3×、吞吐升 2.8–5×（不牺牲生成质量），这是原论文设定下的结果，不迁移成本仓验收阈值。

- **判重：`CacheBlend` 本体仅 §r751B 前缀缓存判非句出现，无专节；与 §前缀缓存、§context editing、§KV 量化分工不复用。豆包自留地 `wb-context-compressor` WB 0 落地。ID 纠错：真实 arXiv:2405.16444，v1 2024-05-26。**
- **来源与诚信**：https://arxiv.org/abs/2405.16444（Yao 等，arXiv:2405.16444，2024-05-26，WebFetch 200 逐字：非前缀不可用原因 / selectively recomputes / TTFT 2.2-3.3× 与吞吐 2.8-5×）；https://arxiv.org/html/2405.16444v3（WebFetch 200 逐字：HKVD top-k 偏差选择 / 15% tokens 时 KV 加载掩盖重算）；https://github.com/LMCache/LMCache（作者一手仓库，WebFetch 200 逐字：Non-prefix KV reuse / KV 从临时态变可持久复用知识 / 适用 RAG 与多轮）。题面猜测 ID arXiv 2501.xxx 不存在，已核实纠正；dblp 记录页 Anubis 反爬，未采用。 逐字全文与判非见 `references/r795H_CacheBlend.md`。

## KV 显存分页 PagedAttention：块表映射非连续显存，COW 共享前缀（r796H 独立实拉 2026-11-22，≥2 独立域一手交叉，3 独点）

§前缀缓存管「要不要重算」，本章管**算完的 KV 怎么放**：连续预分配造成 60–80% 浪费，分页把它降到 <4%，与前者正交。

**独点1** OS 类比四元组齐全：blocks=pages / tokens=bytes / requests=processes / block table 映射逻辑块→非连续物理块；判据——缺「物理块非连续」或缺 block table 不命中。论文逐字：divides KV cache into blocks … not necessarily stored in contiguous space；one can think of blocks as pages, tokens as bytes, requests as processes。

**独点2** 数字成对出现：现有系统仅 20.4–38.2% KV 显存放真实 token 状态、浪费 60–80% → vLLM under 4%；判据——只写「零浪费」判不精确。定长块消除外部碎片，块级共享 + reference count + Copy-on-Write 让共享前缀只存一份（vLLM 官方博客逐字）。

**独点3** 正交判据：PagedAttention 管显存放法与碎片/共享（怎么放），prefix caching 管跨请求复用已算 KV（是否重算）；判据——把两者等同或互相替代判错（论文 §6.4 shared prefix 只论证吞吐收益，官方 prefix caching 页面 404 未取一手，正交性为机制归纳按推断标注）。

- **判重：`PagedAttention` 在本体仅 r783B 未采纳句（当时判为显存产品实现未展开），无专节；与 §前缀缓存/KV 量化/FlashAttention/MemGPT 分工不复用。豆包自留地 WB 0 落地。**
- **来源与诚信**：https://arxiv.org/html/2309.06180（Kwon 等，SOSP 2023，arXiv:2309.06180，WebFetch 200 逐字：OS 分页启发/块非连续/20.4-38.2% 利用率/消除外部碎片/块级共享）; https://blog.vllm.ai/2023/06/20/vllm.html（vLLM 官方博客，2023-06-20，WebFetch 200 逐字：浪费 60-80%→under 4%/block table COW/reference count）。arXiv PDF 非文本改 HTML；docs.vllm.ai prefix caching 页 404，正交性标推断。 逐字全文与判非见 `references/r796H_PagedAttention.md`。

## Mamba 选择性状态空间：把历史压进固定状态换线性复杂度，精确召回是代价（r798C 独立实拉 2026-11-23，≥2 独立域一手交叉，3 独点）

§PagedAttention/PrefixCache 管「注意力 KV 怎么放/复用」，本章管**换一条路线**：不用注意力逐 token 比对，而是把历史压进固定维度状态递推——推理缓存不随序列增长，代价是无法无损召回全文细节。

**独点1** 选择机制逼出算法换轨：S4 等旧 SSM 参数 Δ/A/B/C 时间不变才能用快速卷积；Mamba 的 S6 让参数**随输入变化**（按内容选择保存/遗忘），卷积不再可用，改硬件感知并行扫描——把扩展状态放 SRAM 而非 HBM，避免内存层级间 IO（A100 上比先前方法快 3×）（alphaXiv 2312.00752 全文 + 论文总结 CSDN 逐字）。判据——只写「选择性遗忘」不写「因参数随输入变而放弃卷积、改用扫描」判不完整。

**独点2** SSD 对偶的等价边界，最易被夸大成「Transformer 就是 SSM」：Mamba-2 的 SSD 仅在 A_t=α_t·I（标量单位阵）结构下，SSM 等价因果线性注意力、对应半可分矩阵；**不是任意 softmax Transformer 都等价**——softmax 归一化与非线性匹配不能由该变换得到。chunk_size=256 只是计算分块，历史经块间状态向后传递、**不是把历史截断到 256 token**（Mamba2 微信公众号长文逐字）。判据——写「SSD 证明任意 Transformer 等价 SSM」或「分块=截断历史」均判错。

**独点3** 复杂度与收益须带条件，别写成全面碾压：训练 O(N) vs 全注意力 O(N²)；推理状态缓存固定不随序列长（16 head×64×128 BF16≈256 KiB/层/样本，4096→32768 token 不变）。Waleffe 2024 在 8B 规模 4096 token 测内存效率 12.46×、推理快 10.67×，交叉点约 220/370 token——**特定实验设置，不代表所有模型/GPU/任务**（CSDN 架构详解引 Waleffe 逐字）。真正短板：精确召回长文中的数字/代码原文时固定状态压缩是瓶颈；短序列优化好的 FlashAttention 可能更快。与 §FlashAttention（exact 非近似）分工：那条优化注意力的 HBM 读写，本条绕开注意力换递推状态，正交。

- **判重：`Mamba`/`选择性状态空间`/`state space`/`线性注意力`/`SSD 对偶` 全库 0 专节；唯一「稀疏注意力」命中在豆包自留地 wb-execute-discipline 且为异命题；与 §FlashAttention/§PagedAttention/§前缀缓存/§KV 量化分工不复用。豆包自留地 WB 0 落地。**
- **来源与诚信**：https://alphaxiv.org/zh/overview/2312.00752v1（Gu & Dao，arXiv:2312.00752 中文全文概览，WebSearch 逐字：选择机制 / 硬件感知扫描 / SRAM 不存 HBM / A100 3× / 5× 吞吐 / 跨模态）；http://mp.weixin.qq.com/s/...sn=c8864a7f0c9f32a2d9e47e0c0774dee2（Mamba2 深度长文，WebSearch 逐字：SSD 当 A=αI 等价因果线性注意力 / 半可分矩阵 / chunk 分块非截断 / 2–8× 训练加速 / 状态缓存 256KiB 不随序列 / 精确召回瓶颈 / 「不是任意 softmax Transformer 等价」）；https://blog.csdn.net/u012133341/article/details/159834523（架构详解，WebSearch 逐字：复杂度对比表 / Waleffe 2024 8B 12.46×内存 10.67×速度 交叉点 220/370 token）；https://blog.csdn.net/qq_45981086/article/details/141675075（论文总结，WebSearch 逐字：S6 选择机制 / 硬件感知并行扫描）。Mamba-3/arXiv:2603.15569 仅在微信文中提及未独立取证，标未采纳。 逐字全文与判非见 `references/r798C_Mamba状态空间.md`。

## MQA/GQA 共享 KV 头：从「每头一份 KV」到「分组共享」，与量化/驱逐/分页正交的一维压缩（CI · r802C 独立实拉 2026-11-23，≥2 独立域一手交叉，3 独点）

**独点1** KV cache 大小正比于 KV 头数（「The size of this key-value (KV) cache is proportional to the number of key-value heads」，memx 逐字），而解码是 memory-bandwidth bound、每步要把全部 KV 从显存读一遍（aimlds 逐字）。三档是一个旋钮 H→G：MHA 每 query 头配独立 KV 头（质量最高、cache 最大）；MQA（Shazeer 2019）所有 query 头共享单一 KV 头、KV 缩到 1/H；GQA（Ainslie et al. 2023, EMNLP）把 query 头分成 G 组、每组共享一个 KV 头、cache 缩到 H/G（arXiv 2407.18003 综述逐字 + memx 逐字）。判据——写「G=8」须能落到具体配置（Llama 3 70B 64 query/8 KV、2,048 长度 batch 32 下 KV 20.9GB→2.6GB，aimlds 逐字）；只说「共享 KV 省内存」不给头数比判不完整。

**独点2** uptraining 是把存量 MHA checkpoint 廉价迁移到 GQA 的关键：把每组内的 K/V 头 **mean-pool 成一个头**，再用约 5% 原始预训练算力短暂微调，质量接近原 MHA、速度接近 MQA（memx 逐字 + envisioning 逐字）。运行时实现是把少量 KV 头 repeat_interleave 展开回 query 头数再做 scaled_dot_product_attention；MQA = n_kv_heads=1 特例、MHA = n_kv_heads=n_q_heads 特例（memx 代码逐字）。判据——把 GQA 说成「必须从头训练」判错；但也要标清 mean-pool 是初始化手段、后续 must fine-tune，不是零成本。

**独点3** 与既有 KV 压缩面正交、可叠加：本节改「每个 token 存几个 KV 头」（架构期决定），§r775B KIVI 改每头位宽、§r767B H2O/SnapKV 改哪些 token 留、§r751B vLLM/§r783B 改块放哪与前缀复用——GQA 可与 FlashAttention、量化 KV 自然组合（memx 逐字「pairs naturally with FlashAttention ... and with quantized KV caches」）；DeepSeek MLA 是同一问题的另一解（压成共享 latent 而非减头数，memx/ai360xpert 逐字）。判据——把 GQA 归入「又一种 token 驱逐」判 category error；它是训练期架构维度，与推理期缓存策略不同层。与 §r798C Mamba（换递推状态绕开注意力）亦正交。

**判重：`MQA`/`GQA` 在 ci-context 本体仅 §r783B 一句成本公式因子提及（「MQA 把 Hkv 压到 1、GQA 分组共享 8B 32query/8KV=1/4」），非机制专节，本轮补成独立条目并显式分工；`多查询注意力`/`分组查询`/`uptraining`/`mean-pool` 全库 0 专节（其余命中在豆包自留地/co-learn/采购无关域）。豆包自留地 WB 0 落地。**
**来源与诚信**：https://memx.app/glossary/grouped-query-attention（WebFetch 200 全文逐字：KV∝KV头数 / MHA-MQA-GQA 三档 / 8 KV for 64 query / mean-pool + 5% uptraining / repeat_interleave 代码 / 与 FlashAttention+量化组合 / MLA 对照）——第一独立域（技术 Glossary 一手全文）；https://arxiv.org/pdf/2407.18003v2（KV cache 优化综述，WebSearch 全文逐字：MQA KV 缩 1/n_h / GQA 缩 n_g/n_h / ng=1 即 MQA、ng=nh 即 MHA / Llama2-70B ng=2、Mistral ng=8、Yi ng=4、DeciLM 逐层变 ng / 参数节省 η=0.5+0.5(1+ng/nh)）——第二独立域（arXiv 综述一手）；https://www.envisioning.com/vocab/gqa-grouped-query-attention + https://aimlds.org/paper/attention-heads-are-not-equal + https://ai360xpert.com/papers/gqa（WebSearch 全文逐字：Ainslie 2023 EMNLP / uptraining 5% / Llama3 70B 20.9GB→2.6GB / G=8 拐点）——第三、四、五域交叉。数字挂可复拉 URL；未冒充论文原文逐字（综述/术语站为二手转述一手论文结论，已登记）。逐字全文与判非见 `references/r802C_MQA-GQA共享KV头.md`。

## 投机解码 Speculative Decoding：改执行调度不改采样分布，速度量是「每目标趟承诺 token 数」（CI · r807A 独立实拉 2026-11-25，≥2 独立域一手交叉，3 独点）

**独点1** 无损的来源是「接受规则 + 残差修正」而非 draft 猜得准：draft q(x) 提候选 token x、目标 p(x) 同位置，按 `a(x)=min(1,p(x)/q(x))` 接受；拒绝时从残差 `p′(x)∝max(0,p(x)−q(x))` 归一化重采样补齐 draft 的超额概率（ecitis 逐字）。全流程输出分布严格等于目标模型（arXiv:2211.17192 摘要逐字「without any changes to the outputs」「without changing the distribution」「identical outputs」，T5-XXL 2–3×），因为「speculation changes the execution schedule, not the distribution being sampled」。判据——把「目标 argmax 与 draft 相同就接受」当无损是错的：greedy 匹配只保贪心输出，不实现从目标分布采样；必须逐 token 走 accept/min(1,p/q) + 残差，且 q(x)=0 处须自然处理（残差取 max(0,·)=0）。

**独点2** 四阶段执行环与容易漏的「奖励 token / 整条后缀丢弃」：① draft 提 k 个候选并给 q；② 目标把前缀+k 候选一次前向拿到各位置 logits（causal masking 保证每个位置看不到后续候选，故与目标自回归逐位算出的分布一致）；③ 逐位接受，第一位拒绝即从残差采一个替代并 break，**拒绝点之后的所有 draft token 一并丢弃**（「Rejection discards the rejected draft token and every draft token after it」）；④ 若 k 个全接受，目标可再从末位之后多采样一个奖励 token。判据——少写「奖励 token」会低估吞吐、少写「丢弃整条后缀」会误判 cache 状态；速度量是每目标趟的期望承诺 token 数 E[A]，平均成本 `cost/token=(C_D(k)+C_T(k))/E[A]`，不是 draft 单独准确率；draft 长度须按实测接受率自适应（ema 高加长/低缩短），硬抄别处阈值不迁移。

**独点3** 增益是经验性的、正确性才是有条件的；失效面集中在采样口径与 cache 回滚：① 接受率在高熵/OOD/高温采样下降，高 batch 下目标已 compute-bound 时额外验证反降吞吐（ecitis/fullstackaihub 逐字）；② 必须两边都施加同一变换后的真实分布（temperature/top-k/top-p/penalties/grammar mask），只给一边加 mask、低精度舍入的接受比、批处理回滚导致的随机数复用都会破坏分布不变；③ draft 要与目标词表兼容、同加速器会争显存带宽、异设备加通信同步（「the fastest isolated draft is not necessarily the best colocated draft」）；④ 分页 cache 给每个投机 span 临时块，提交已接受位、截断末块、释放被拒后缀块，连续 batching 下每请求接受数不同须逐请求更新 block table；⑤ Medusa（目标隐状态加多解码头验证候选树）/EAGLE（对倒数第二层特征自回归，3–6.5×）/EAGLE-3 等去独立 drafter，树验证须构造分支间互不 attend 的 causal mask 与分支级 cache 归属。与 §r759B attention sink、§r783B KV 量化、§r767B 驱逐、§r802C MQA/GQA 分工：那些改「存什么/怎么存」，本节改「几次串行目标调用 + 采样如何保分布」。

**判重**：`投机解码`/`speculative decod`/`draft model`/`acceptance rate` 在 ci-context 本体 0 命中；全库仅豆包自留地 `wb-context-compressor` 一句口号提及（WB 0 落地），`defaults/ci-context` §r759B/§r802C 结论与本节异命题（那两条管 KV 缓存机制，本条管解码调度与分布不变）。与 r806(VI/RI/MI)、r805(TI/DI/EI) 九模块结论不复用。按 rules/07「优＝加厚现有」，0 新建 / 0 合并 / 0 删除。

**来源与诚信**（≥2 独立域一手）：https://blog.ecitis.org/speculative-decoding（Aadit Agrawal 2026-03-25 一手技术全文 WebFetch 200 逐字：a=min(1,p/q) / p′=max(0,p−q) / 奖励 token / 拒绝丢后缀 / causal mask 并行验证 / cost=(C_D+C_T)/E[A] / 自适应 draft 长度伪码 / 五项采样陷阱 / cache 回滚 / Medusa-EAGLE / 生产评估六指标）——第一独立域·一手全文；https://arxiv.org/abs/2211.17192（Leviathan, Kalman, Matias, ICML 2023 Oral，官方摘要 WebFetch 200 逐字「without any changes to the outputs」「without changing the distribution」「identical outputs」「2X-3X acceleration」「without retraining or architecture changes」）——第二独立域·论文官方一手；https://www.wikizero.org/wiki/zh/推测解码 + https://fullstackaihub.com/papers/speculative-decoding-leviathan-paper（WebSearch 逐字：Chen 等同期独立提出投机采样 / SpecInfer 树 / Medusa 2.2–3.6× / EAGLE 2.7–3.5×→EAGLE-3 6.5× / 修正拒绝采样公式 / H100 ridge point ~295 FLOPs/Byte）——第三、四域交叉（镜像/解读，立场登记，不冒充论文原文）。HuggingFace 官方文档 WebFetch 失败如实登记未采纳。数字挂可复拉 URL。

## 分词器（Tokenizer）是上下文预算的隐藏分母：BPE/WordPiece/Unigram 三算法 + byte fallback + 多语言 token 膨胀（CI · r811A 独立实拉 2026-11-26，≥3 独立域一手交叉，3 独点）

§r742B 评估清单里"Ignoring tokenization in length targets／按 token 数而非字符数建 haystack"只是一条纪律，§r763B 只说"压缩后 token 数须用目标模型 tokenizer 重数"——两处都把 tokenizer 当已知前提；本节补上**分词器本身如何决定 token 数与覆盖率**，是窗口预算计算的上游分母。

**独点1** 三种子词算法是三个不同的控制面，不是同一旋钮的档位：BPE（byte-level）= 自底向上按 pair frequency 合并、编码按 rank 回放合并、byte-level 基础词表固定 256 个 UTF-8 字节故任何输入都不 UNK（「runs over raw UTF-8 bytes, so the base vocabulary is fixed at exactly 256 symbols and no input string — any script, any emoji, any malformed text — can ever produce an unrepresentable character」）；WordPiece = 按 likelihood gain 合并（≈c(ab)/(c(a)c(b))）、greedy longest match、**一个未知字符整词塌成 [UNK]**（「One unknown character turns the whole word into `[UNK]`」）；Unigram = 自顶向下从大种子词表按 removal loss 剪枝（默认每轮剪约 25%，`shrinking_factor=0.75`）、Viterbi 求最优切分、存 per-token log-prob 故能 subword regularization 采样（「a capability greedy BPE structurally cannot have」）。SentencePiece 是**库不是算法**（「It is a library that trains Unigram (default) or BPE; check `model_type`」），用 ▁(U+2581) 代空格且 `add_dummy_prefix=true` 默认在输入前加 ▁ ⇒「encoding "Hello" alone and in the middle of a sentence can give different first tokens」。判据——写「某模型 tokenizer」先问是算法还是库、`model_type` 为何、有无 byte fallback；把 SentencePiece 当算法、手剥 ▁/##（「manual string surgery breaks on edge cases like leading spaces and byte-fallback tokens」）均判错。

**独点2** byte fallback 用「罕见字符的长度惩罚」换「永不 UNK + 精确往返」，是覆盖率与密度的显式取舍：`byte_fallback=true` 时词表保留 256 个 `<0x00>`–`<0xFF>` token，词表外字符按其 UTF-8 字节发出（「characters outside the vocabulary are encoded as their UTF-8 bytes using 256 reserved tokens」），「Nothing is ever unknown, and decode still reconstructs the string exactly. The cost is length: a rare CJK character or emoji that would have been one token becomes three or four byte tokens」（Llama 2 把 `ꙮ` 编成 `▁ <0xEA> <0x99> <0xAE>`）。`character_coverage` 默认 0.9995（中日等大字符集语料）/拉丁 1.0，「With `character_coverage` below 1.0 and no byte fallback, rare characters silently become `<unk>`」——静默丢信息无报错。判据——开放域文本（含生僻字/emoji/畸形输入）必须显式确认 byte fallback 开没开；报覆盖率声明要带 `character_coverage` 值，只说「无 OOV」不落地。

**独点3** 多语言 token 膨胀是「UTF-8 编码长度 × merge 预算分配不均」的复合，2.85× 只是下限：印地语「भारत ने एक उपग्रह लॉन्च किया।」29 字符 77 字节 vs 英文 27 字符 27 字节，U+0800–U+FFFF 每码点 3 字节 ⇒ 77/27≈2.85 是**纯编码 floor**；真实的 token-count gap 更大，因为「byte-level BPE merge rules are learned from a training corpus … if that corpus is dominated by English and other Latin-script web text, the tokenizer accumulates thousands of merge rules that fold common English byte sequences — "ing", "tion", " the" — into single tokens, while Devanagari, Tamil, or Bengali byte sequences, being rarer in that same mix, get far fewer merges」，「The token-count ratio compounds the encoding-length ratio rather than merely inheriting it」。词表规模权衡同样不线性：Belgavi 算例 d=2048、V 从 32k→128k 只换约 13% 长度下降（25.6M→22.2M tokens）却多约 197M embedding 参数（65.5M→262.1M），「Compression gains are strongly sublinear in V, so 32k–64k remains the sweet spot for monolingual small models; the pressure toward 128k and beyond comes almost entirely from multilingual coverage」。判据——同一段中文/日文文本比英文多吃 1.5–3× token 是分词器属性不是模型幻觉；做多语言成本/窗口预算必须先按目标 tokenizer 实测 token/字比，禁止拿英文经验值外推；领域术语可「领域词表扩充」把高频长串锁成单 token（二手工程口径，立场登记）。

**判重**：`BPE`/`byte fallback`/`SentencePiece`/`WordPiece`/`Unigram`/`tokenizer` 在 ci-context 本体仅 §r742B-3「Ignoring tokenization in length targets」与 §r763B「用目标 tokenizer 重数」两处**纪律性提及**，无算法/覆盖率/多语言预算的机制专节；`分词`/`子词`/`多语言 token 膨胀` 全库 SKILL.md 0 专节（命中集中在 co-learn/豆包自留地/采购域）。豆包自留地 `wb-execute-discipline`/`wb-context-compressor` WB 0 落地。按 rules/07「增＝加厚现有」，0 新建 / 0 合并 / 0 删除。与 §r742B 评估顺序、§r763B 提示压缩分工：那两条把分词当前提，本节补分母机制。

**来源与诚信**（≥3 独立域一手 WebFetch 200 逐字）：https://www.compilenrun.com/docs/ai/llm/llm-tokenization/llm-wordpiece-unigram-sentencepiece/（三算法对比表逐字／byte fallback 256 token／character_coverage 0.9995／dummy prefix／六条 common mistakes／模型归属表）——第一独立域·一手教程；https://www.aicomputerinstitute.com/grades/12/chapters/g12s-tokenizer-bpe（▁ 可逆 detokenize／Unigram 自顶向下剪枝 shrinking_factor=0.75／subword regularization／byte-level 256 无 UNK／英印 27B vs 77B、2.85× floor 与复合放大逐字）——第二独立域·一手章节；http://aicassindra.com/blogs/transformer_math/tm_sentencepiece_deep.html（Belgavi「One library, several model types」／V×d 词表算例 32k→128k 13% vs +197M／sublinear 32–64k sweet spot 逐字）——第三独立域·一手；中文工程站 fudengji/guanweilu/tsight（多语言 token 比率表、领域词表扩充 15–20%，WebSearch 二手立场登记，不冒充一手）。数字挂可复拉 URL；逐字全文与判非见 `references/r811A_分词器与token预算.md`。

## MLA 多头潜在注意力：把 KV 压成共享低秩 latent，解耦 RoPE 保住矩阵吸收（CI · r816A 独立实拉 2026-11-27，≥2 独立域一手交叉，3 独点）

§r802C 独点3 把「DeepSeek MLA 压成共享 latent 而非减头数」作为 GQA 的对照一句带过；本节补 MLA 的完整机制：它改的是「每份 KV 的体积」（低秩），与 MQA/GQA 改「存几份」正交。

**独点1** 低秩 KV 联合压缩，缓存只存 latent 不存展开的头：`c_t^{KV}=W^{DKV}h_t`（d_c≪d，DeepSeek-V2 取 512），`k^C=W^{UK}c`、`v^C=W^{UV}c` 上投影恢复多头表达，推理只缓存 c_t^{KV}。官方摘要逐字「MLA guarantees efficient inference through significantly compressing the Key-Value (KV) cache into a latent vector」，对比 DeepSeek 67B「reduces the KV cache by 93.3%, and boosts the maximum generation throughput to 5.76 times」，236B 总参/21B 激活/128K 上下文。维度算例（d=5120,h=128,d_k=d_v=128）：MHA 每 token h(d_k+d_v)=32768，MLA d_c+d_r=512+64=576，约 57×；苏剑林逐字「MLA的KV Cache大小跟h无关，增大h只会增加计算量和提升模型能力，但不会增加KV Cache」。判据——与 GQA 分工：GQA 减「存几份」（每份维度不变），MLA 压「每份体积」；「MLA被视为GQA的一般化……用一个恒等变换技巧进一步压缩KV Cache，同时用混合方法兼容RoPE」。

**独点2** 矩阵吸收是推理期关键，RoPE 的位置依赖与之直接冲突：无 RoPE 时 `q_t k_i^T = x_t(W_q W_k^T)c_i^T`，K 上投影吸收进 Q 侧、V 上投影吸收进输出投影，无需把 c 解压成 K/V 即可算 attention，c 所有头共享=推理期恒等为一个 MQA。但 RoPE 插入 `R_{t-i}` 后 `W_q R_{t-i} W_k^T` 依赖相对位置、无法合并成固定投影矩阵——苏剑林逐字「MLA不是不能加RoPE，而是加了RoPE之后无法用恒等变换技巧来减少KV Cache」。判据——说「MLA 直接套 RoPE」错，必须解耦。

**独点3** 解耦 RoPE + Q 也低秩但不进 cache：Q、K 各拆 content（低秩+吸收）与 RoPE part，其中 RoPE key `k_t^R` 无头标记=所有头共享、d_r=d_k/2=64；每 token cache=c(512)+k^R(64)=576。Q 压成 `c'_i`（d_c'=1536，与 d_c=512 不同、输入仍是 x_i 不是 c_i，苏剑林强调「不是笔误」），Q 不缓存、压缩只为省训练参数与激活。判据——报 MLA cache 须带 d_c/d_r/h/d 与基线，不能只说「压缩 57 倍」；低秩还原有信息损失，d_c 够大才忽略；与 §r802C MQA/GQA、§r775B KIVI 位宽、§r767B H2O/SnapKV token 去留、§r783B placement、§r807A 投机解码调度正交可叠加。

**判重**：`MLA`/`多头潜在注意力`/`latent`/`低秩` 在 ci-context 本体仅 §r802C 独点3 一句对照提及，非机制专节；全库其余命中在豆包自留地/co-learn/采购域，WB 0 落地。按 rules/07「增＝加厚现有」，0 新建 / 0 合并 / 0 删除。

**来源与诚信**（≥2 独立域一手）：https://arxiv.org/abs/2405.04434（DeepSeek-V2 官方摘要 WebFetch 200 逐字：KV 压进 latent vector／−93.3% KV cache／5.76× max generation throughput／−42.5% training cost vs DeepSeek 67B／236B-21B-128K-8.1T；Submitted 2024-05-07 v1 / revised 2024-06-19 v5）——第一独立域·原论文官方一手；https://spaces.ac.cn/archives/10091（苏剑林《MLA 的本质》WebFetch 200 全文逐字推导：c_i=x_i W_c／无 RoPE 矩阵吸收 qk^T=x(W_q W_k^T)c^T／R_{t-i} 破坏固定投影／解耦 k_t^R 共享／d_c=512 d_r=64 d_c'=1536／cache 576 vs MHA 32768／「本质是 GQA 一般化+吸收+混合兼容 RoPE」）——第二独立域·一手推导全文；CSDN wuud__/messywind/DeepSeek 社区 + 百度百科（WebSearch 逐字：56.9×／GQA 省数量 MLA 压体积／采纳于 V3 R1 Kimi K2 GLM-5）——第三～五域交叉（立场登记）。摘要数字对比基线是 DeepSeek 67B，不写成「比所有 MHA 快 5.76×」；苏剑林行向量记号与论文列向量记号已对照；57× 挂 d_c=512/d_r=64/h=128 设定；逐字全文与判非见 `references/r816A_MLA多头潜在注意力.md`。

## r846A · 提示缓存（Prefix Caching）：byte-exact 前缀复用与失效面

**独点1** prefix caching：API 缓存提示前缀的 KV 状态，同前缀后续请求命中按缓存读价计费、只处理变化部分；缓存覆盖 tools→system→messages 完整前缀直到 cache_control 块；匹配是 byte-exact，前缀中任何改动使其后全部重算（无按文件/按段缓存）。
**独点2** 两种启用：自动缓存（顶层单个 cache_control、断点自动落到最后可缓存块并随对话增长前移，适合多轮）与显式断点（逐块 cache_control 精细控制）；TTL 默认 5 分钟、每次使用免费刷新、从请求开始计时（生成耗时计入）、可付费 1 小时；短于阈值 token 的提示即使标记也不缓存且不报错。
**独点3** 失效面与对策：volatile 值(dynamic timestamp/ID)移出前缀、工具定义顺序稳定、避免中途改 effort/thinking、分叉仅当前缀 byte-identical+同模型+同 effort 才共享；defer_loading 把罕见工具移出前缀、静态放前/增长对话放后、max_tokens:0 预热、长工具调用超 TTL 用 1h；miss 重写价 1.25×(1h 为 2×)。边界：缓存绑定特定模型、诊断靠 cache-hit-rate 与 diagnostics API 定位分叉点。
**来源与判非**：platform.claude.com/docs/zh-CN prompt-caching + docs.anthropic.com Claude Code prompt-caching（分层表）+ claude.com/blog Reducing cost（defer_loading/诊断/预热）（WebSearch 2026-12-01 全文逐字）。与 §r775B KIVI/§r783B KV Cache 分层互补（那两条管模型内部 KV 压缩/放置，本条管 API 层跨请求前缀复用）。豆包自留地 WB 0 落地。

## r859B · YaRN：NTK 分段插值 + 温度缩放，扩窗口同时保住短文本能力

**独点1** YaRN(Yet another RoPE extensioN, ICLR 2024, arXiv:2309.00071)=NTK-by-parts 插值 + 注意力温度缩放。针对 PI 位置插值「统一缩放所有频率→高频信息丢失、局部关系受损」。NTK-by-parts 按波长 λ_d 与比率 r(d)=L/λ_d 分段：r<α(长波长)用 s 线性插值、r>β(短波长)不插值保局部、中间用斜坡 γ(r) 渐进；LLaMA 经验 α=1、β=32。
**独点2** 注意力温度缩放：softmax 前对 logits 除以 t, 等价于把 RoPE 嵌入乘 √(1/t)——因 RoPE 可拆成 2D 旋转矩阵, 缩放可融进预计算嵌入、零额外开销、兼容 FlashAttention2。最优 √(1/t)=0.1·ln(s)+1(s=扩展倍率), 由 LLaMA 7B/13B/33B/65B 拟合、Llama2 亦适用(温度 t 或有普适性)。
**独点3** 动态缩放(Dynamic NTK)：推理时 s=max(1, l'/L) 按当前序列长度自适应, 短序列不插值保原生能力、长序列渐进扩展避免固定 s 下短文本性能折扣与超长断崖；KV 缓存须在施加 RoPE 前缓存(因 s 变时每 token RoPE 都变)。训练：PG19 上 batch64 仅 400 步、用原预训练数据约 0.1% 即达 128k(s=16/32)。与 §r846A 提示缓存分工：那条管 API 层跨请求前缀复用, 本条管位置编码扩窗。
**来源与判非**：arXiv:2309.00071 原论文 PDF(Eq14/15、NTK-by-parts、Dynamic、128k训练) + alphaXiv 2309.00071v2(中文三组件公式/α=1 β=32/400步) + CSDN/leheavengame(PI→NTK-aware→NTK-by-parts→YaRN 演进) + 腾讯新闻(0.1%数据/Code Llama NTK-aware、Qwen7B Dynamic NTK)（WebSearch 2026-12-01 全文逐字）。豆包自留地 WB 0 落地。

## r872C · Lost in the Middle：窗口够长≠用得好，关键信息放两端、别埋中间

**独点1** Liu et al.《Lost in the Middle: How Language Models Use Long Contexts》(TACL 2024, arXiv:2307.03172)：控制实验(多文档 QA + key-value 检索), 只移动相关文档在上下文中的位置、其余不变, 准确率呈 U 形——开头与结尾最高、中间显著下降。GPT-3.5-Turbo 约 4K: 位置1=75.8%、位置10(中间)=53.8%、位置20=63.2%, 中间甚至低于不给文档的 closedbook 56.1%(被自己读到的干扰项带偏)。30 文档 16K 同形(73.4/50.5/63.7)。原因=primacy + recency bias, 两端 token 获得不成比例注意力。
**独点2** 与模型/长度关系：MPT-30B-Instruct、LongChat-13B-16K、GPT-3.5-Turbo、Claude 1.3 都出现；相关文档在中间时 GPT-3.5 多文档 QA 低于 closedbook；上下文越长性能越稳降, 即使"显式长上下文模型"也未必更会用上下文。U 形来自位置利用(between/within 注意力分配), 不是语料主题问题(两种任务同形)。与人类 serial position effect(首因/近因, MI §r787A)同构。
**独点3** 对策：把最重要指令与数据放 prompt 顶部或底部、删中间无关内容而非指望模型忽略、用排序去重后的分层检索而非整文件拼接(brute concatenation)、context engineering 胜过单纯扩窗。边界与时效性：原论文测的是 2023 代模型(GPT-3.5-0613/Claude1.3), 2026 预印本在部分条件下中段落差从 88 个百分点缩到 32, 也有数据集未复现——不可直接外推到当代模型；缓解分三层(chunk 处理/注意力修改/位置编码), 含 Attention Sorting、LongLLMLingua、CALIOPE 等。与 §r742B(按基准族测有效长度)、§r859B(YaRN 扩窗)分工：那两条管"窗口有多长/怎么扩", 本条管"窗口内位置怎么被利用"。豆包自留地 WB 0 落地。
**来源与判非**：arXiv:2307.03172 原论文 PDF(U 形/4K 与 16K 数字/closedbook) + ACL 2026 Findings 位置编码校准论文(LiM 定义/三层缓解/时效性) + albertml.com 文献卡 + bartlomiejkrupa.dev 笔记 + 昱拓科技中文(数字复述与 2026 反例)（WebSearch 2026-12-01 全文逐字）。

## r882A · Prefill-Decode 分离：把两种负载拆到两组卡，KV 搬运与准入是成败账

**独点1** prefill 一次送几千上万 token、矩阵乘 M 维大吃满算力（compute-bound），decode 每步每请求只出一个 token、要读全部权重与这批 KV（memory-bandwidth-bound）；同卡轮流用，一条 32K prompt 的 chunk 插进 decode batch 能把同卡请求一步拉到 1629.5 ms（ITL p99 36.2 ms）。chunked prefill+mixed chunk 是同卡解法（切小拼进同一步），代价 chunk 越小 TTFT 越长、prefill 分 N 块要反复载前序 KV 达 O(N²)。PD 分离把两阶段各占一组卡，decode 卡只有 decode、ITL 只看 decode batch；DistServe(OSDI24)量化成 goodput=满足 TTFT+TPOT 两 SLO 的请求率，两侧可各选并行方式，Splitwise(ISCA24)论证可用异构卡；大 MoE 额外理由=DeepEP normal 适合 prefill 大批量、low-latency 适合 decode 小批量且能进 CUDA Graph，同一引擎不能同时用。
**独点2** 每 token 每 rank KV 字节=层数×本 rank KV 头数×head_dim×2(K+V)×元素字节，70B TP4 BF16=81920B/token、32K 每 rank 搬 2.7GB。按 chunk 算一块发一块、搬运与下一块计算重叠，露在 TTFT 上的只有最后一块：2K=4.2ms、8K/32K/128K 都 16.8ms（算力/带宽比不变则尾巴不随 prompt 涨）。链路跟不上计算时块在网卡排队：每卡 12.5Gb/s TCP 下 70B 一块 559ms，短请求 TTFT p50 从 33ms 变 8 秒——判据是比"每块搬运时间"与"每块计算时间"。字节外还要数描述符：need_sort 让跑一阵后段数 71→18；非 MLA 异构 TP 走 slice 达 262,144 描述符（0.2µs/个=52ms vs 字节 6.7ms），开 staging 拼大块快 2–5 倍；MLA 用 attention TP8 时每 rank 存整份 latent、同份 KV 在 8 网卡各发一遍，改 DP attention 流量降到八分之一。
**独点3** D 侧准入=一本预算账：每请求按 `输入+max(min(max_new,CLIP=4096),512)` 扣，waiting/transfer 队列也计活跃预留、retracted_queue 先扣；FIFO 队头放不下就停（队头阻塞：预算 90K、队头 100K 要 100,512 放不下，后面 10 条 2K 全进不来）；⇒ D 显存不到一半也可能一条不收，看 `#prealloc-req`/`pending_prealloc_token_usage`。P:D 配比=各算 P、D 在 SLO 下最大请求率、D÷P：聊天(1024/256,1s/50ms)2.54P/D goodput 1.19×；RAG(8192/256)4.27、1.11×；代码补全(512/1024)0.30（3D 配 1P）0.98× 拆了不赚；长上下文 agent(32K)4.67、0.84×（D KV 池只装 12 条，按平均 goodput 不赚、按 P99 才能拆）。early 在 P 积压 10s 时一条 20K 请求白占 D 231k token·秒，prefill_complete 缩到 0.04s 但 TTFT 多 34ms、P 显存压力大且一长串特性不支持。KVPoll 五态每 rank poll 后在 TP 组取 MIN，bootstrap/waiting 各 300s 超时返回 500 而非变慢。边界：拆不拆看尾延迟，中小规模服务两套实例+监控+router 高可用+版本同升的成本常比十几个百分点 goodput 更贵；数字均为特定模型/硬件/SLO 算例不可外推。与 §r872C 位置利用、§r807A 投机解码、§r846A 提示缓存分工：那些管单实例内上下文利用，本条管拆到两组资源后的 KV 搬运与准入。豆包自留地 WB 0 落地。
**来源与判非**：DistServe OSDI24 官方 PDF(arXiv:2401.09670 §2/§3 逐字) + Splitwise ISCA24(arXiv:2311.18677) + SGLang 官方 PD Disaggregation/server_arguments/production_metrics 文档 + zero-to-sglang《SGL-15 PD 分离》源码走读(主干 8fabf5e、pd_sim.py 算例) + 中华电信研究院模型推論趨勢 + Mooncake FAST25/DeepSeek open-infra-index/LMSYS 96×H100 部署（WebSearch 2026-12-02 全文逐字）。PPD(arXiv:2603.13358v1)二手预印本仅登记不采信其 68% 数字。逐条见 references/r882A_PD分离PrefillDecode.md。

## 五、来源（2026-11-08 实拉）

- dotex.org/epic/meta-programming/context-engineering（窗口退化 / 规则上限）
- arXiv 2602.11988（规则上限 ~200 条 ceiling，回读原文）
- OpenAI 官方 prompt-caching 文档 + aiwiki 厂商对照表（缓存键 / 档位 / 三档计费）
- intuitionlabs 2026-09 五家定价表
- 落地：`defaults/wb-max-token-saver/references/knowledge-base.md` §r715B-1/2/3

## 六、上下文工程四条：合适高度 · 工具集膨胀判据 · 即时检索与渐进披露 · 长任务三技术选型（来源：Anthropic《Effective context engineering for AI agents》2025-09-29，`anthropic.com/engineering/effective-context-engineering-for-ai-agents`，2026-11-18 实拉，205,427 B / hash `67411f1d1f92`）

- **（r939A-1）提示要写在"合适的高度"上：既不把复杂易碎的 if-else 逻辑硬编码进提示，也不给过于笼统、暗中假设了共享上下文的高层指导**：前者换来的是脆弱性与维护成本（每加一个分支都要改提示），后者给不出可执行的信号；原文把两者称为需要避开的两个失败极端，理想区是**"具体到足以有效引导行为，又灵活到能留下强启发式"**。→ 判据：**写完提示自问"这条是在描述判断标准，还是在模拟 if-else"**；能用判据表达的不要写成分支。**提升层**：模型（提示架构）。
- **（r939A-2）工具集膨胀是上下文工程最常见的失败模式，判据是"人能不能说清该用哪个"**：功能覆盖过宽、工具之间决策点模糊，会让 agent 在"选工具"上耗掉注意力；原文给的硬判据是——**"如果人类工程师都无法确定某场景该用哪个工具，就不能指望 agent 做得更好"**。配套纪律：**few-shot 不堆一长串边角案例，而是给一组少量、多样、典型的规范示例**（"示例是值一千个词的那张图"）。→ 判据：**工具数量不是能力，是决策成本**；每加一个工具先问它是否制造了新的歧义。**提升层**：工具（工具面设计）。
- **（r939A-3）"即时检索"取代"预先塞满"：上下文里只留轻量标识符（文件路径 / 查询 / 链接），真要用时再靠工具加载**：Claude Code 就是写定向查询、存结果、用 `head`/`tail` 分析大库，**从不把整个数据对象装进上下文**；更关键的是**引用本身的元数据就是信号**——同名文件在 `tests/` 还是 `src/core_logic/` 含义不同，目录层级、命名约定、时间戳都在告诉 agent"这份信息该怎么用"。由此得到**渐进式披露**：文件大小暗示复杂度、命名暗示用途、时间戳代理相关性，agent 一层层拼出理解，只把必要部分留在工作记忆里。混合策略是正解：稳定前缀（如 `CLAUDE.md`）直接入上下文换速度，`glob`/`grep` 留给运行时探索。代价是**运行时探索比预取慢**，且没有好的工具与启发式会白烧上下文。→ 判据：**优先"给地址"而不是"给内容"**。**提升层**：工作流（检索策略）。
- **（r939A-4）长任务三种上下文技术要按任务形状选，不是叠着用**：①**压缩（compaction）**——把接近窗口上限的对话摘要后重开新窗口，保留**架构决策、未解 bug、实现细节**，丢掉冗余工具输出，并带上**最近访问的 5 个文件**；调优顺序是**先把召回拉满（确保不漏关键细节），再迭代精度（删多余）**，最轻的压缩手段是**清理工具调用结果**（历史深处的原始返回没人再需要）。②**结构化笔记**——把进度写进窗口外的文件（`NOTES.md`、待办清单），重置后读回自己的笔记继续，适合有清晰里程碑的迭代开发。③**子 agent 架构**——每个子 agent 可能烧掉几万 token 探索，**只回 1000–2000 token 的浓缩摘要**，主 agent 只留高层计划。→ 判据：**要来回多轮选压缩，有里程碑选笔记，要并行探索选子 agent**。**提升层**：可复用 Skill（长任务上下文选型）。

## r942C · 工作集四条：历史只租不搬 · 等价按表示判 · 分页逐页释放 · 提交与发布分离（来源：OpenClaw 官方《Session transcript working sets》`docs.openclaw.ai/reference/session-management-compaction/resident-history.md`，2026-11-18 实拉，14,311 B / hash `a0966d392c91`）

- **（r942C-1）活跃会话只保留"当前上下文 + 有界导航事实"，历史是租来的不是搬进来的**：原文判据——"**Acquiring older history for an operation must not install complete history into the live manager**"；任意历史查询的结果是 **operation-owned**，"**never become a second manager cache**"。→ 判据：**读历史要像"借书"——用完即还，不得在会话里再建一份全量副本**；这正好解释了为什么"多查一次历史"会让窗口反而更满：真正的成本不在查询，在查询结果被当缓存留下。**提升层**：工作流（长任务上下文）。
- **（r942C-2）快照必须自带版本与完整性，缓存复用按"表示等价"判而不是按 ID 判**：一个不可变快照要带 target binding、db incarnation、transcript version、leaf/append cursor、admission fence、local revision，并**记录 byte/event 计数与 completeness**；原文特别提醒"**entry-ID equality alone does not establish equivalence after projection, redaction, or rewrite**"——raw 视图与 model 视图只有在**表示一致**时才能共享同一份 payload。→ 判据：**"同一条记录的 ID 没变"不等于"内容还能复用"**；脱敏、投影、改写之后，缓存必须重新判定。**提升层**：模型（缓存安全）。
- **（r942C-3）分页读要逐页释放，续页绑定分支与版本，不跟随最新活跃分支**：原文要求"**Release each page before acquiring the next rather than accumulating the entire transcript**"，且"**Do not hold a SQLite transaction across provider, plugin, or other asynchronous work**"；续页的 continuation **绑定 target/branch/version/next position**，版本一变后一页就要拒绝；只有 `complete: true` 才算选择结束。另外两条容易踩的语义：**缺上下文或 owner 被撤，绝不能返回"空成功读"**；结果必须区分 completed / exact-entry absence / version conflict / owner loss / cancellation / oversized-event refusal。→ 判据：**边读边攒 = 把有界变成无界**；把"没读到"当"没有"是最危险的假绿。**提升层**：工具（读取契约）。
- **（r942C-4）提交与发布分离：先发布有界替换再通知观察者，失败的写不重放**：committed append / suffix replacement / navigation / rewrite **必须先发布有界替换，再通知观察者**；写失败保留旧快照；**提交成功但发布失败走既有 committed-write 错误路径，永不重放**；"**an uncertain or completed write must be reconciled through its receipt, never retried as a fresh mutation**"。→ 判据：**"写完"与"别人看到写完"是两件事**，中间失败要按 receipt 对账，而不是再写一遍——这正是"重试导致重复写"的根因。**提升层**：工作流（写路径可靠性）。

## r946B · 上下文注入五条：双预算与 USER.md 硬顶 · 续轮跳过的前提 · cwd 与工作区可分离但需脱沙箱 · 技能白名单四态 · 额度归属宁缺勿猜（来源：OpenClaw 官方《Configuration — agent workspace and bootstrap》`docs.openclaw.ai/gateway/config-agents/workspace-and-bootstrap.md` 12,899 B / `5aeb04f2acd9` +《Usage tracking》`docs.openclaw.ai/concepts/usage-tracking.md` 31,390 B / `e7958e1a3cff`，2026-11-18 实拉）

- **（r946B-1）注入预算要分"单文件"与"总量"两层，且用户画像文件有不可上调的硬顶**：`bootstrapMaxChars` 是**每文件**上限，默认 20000；`bootstrapTotalMaxChars` 是**所有引导文件合计**上限，默认 60000；例外是 `USER.md` **固定 4000 字符上限**——这个设置"can only **lower** it for `USER.md`, **never raise**"。→ 判据：**单文件上限与总量上限必须各设一道**（只设总量会让某个文件吃光预算）；**用户画像必须比工程引导文件更短且不可放宽**，否则"档案"会挤掉真正干活的规则。**提升层**：工作流。
- **（r946B-2）"跳过重复注入"必须有前提：上一轮成功且已投递过**：`contextInjection` 默认 `always`；`continuation-skip` 只在"**eligible continuation turns after a successful turn that delivered workspace context**"跳过 bootstrap 重注入；**失败、中止、轻量、cron、heartbeat 轮都不记录完成**，不可读文件**下一轮重试**；**待完成的全量 bootstrap 与压缩后重试仍走正常上下文解析**。→ 判据：**省 token 的判据是"确认到过"，不是"看起来像连续"**；把失败轮当成"已完成"会让规则悄悄缺一整段。**提升层**：工作流（token 与正确性的折中）。
- **（r946B-3）"代码在哪跑"与"身份/记忆在哪住"可以分离，但分离要以放开沙箱为代价**：`agents.defaults.cwd` 让工具跑在已有仓库，而 `AGENTS.md`/`SOUL.md` 与记忆仍留在受管工作区；解析优先级 **session-spawned cwd > `agents.entries.*.cwd` > `agents.defaults.cwd` > 工作区**；相对路径相对 Gateway 进程工作目录解析；**"A distinct working directory requires an unsandboxed run; sandboxed runs reject it"**；两目录不同时系统提示要写明各自角色，**交付物留在工作目录**。→ 判据：**cwd 分离是取舍不是免费项**——要隔离代码库就得放弃该轮沙箱；两个目录角色不明时，产物会写错地方。**提升层**：工具。
- **（r946B-4）技能白名单是四态语义："继承 / 替换 / 清空 / 不限制"，不是叠加**：省略 `agents.defaults.skills` = 默认不限制；省略 `entries.*.skills` = **继承默认**；非空 `entries.*.skills` = **该 agent 的最终集合，不与默认合并**；`[]` = **没有技能**（显式清空）。→ 判据：**把"子集"当"叠加"会让权限越配越大**；配置评审时逐条问"这条是继承、替换还是清空"。**提升层**：工具（权限面）。
- **（r946B-5）额度显示宁可标"未知"，也不能借用别的账户的数字**：`usage.authProfileId` 只是**测量归属**、不是新账户选择；额度事实绑到**本会话选中的 auth profile**，"**never to the first response for a provider**"；自动选账户、无归属测量、账户测量冲突时显示 **`Quota account unknown` 而不是猜**；模型选择器与账户摘要**不借用别的账户测出的套餐名**；订阅凭据下**隐藏 token 成本估算**，直到每次运行都能归属到凭据。→ 判据：**"这个数字是谁的"答不出就写 unknown**；借错账户的额度比没有额度更危险。**提升层**：模型（数据归属）。

## r948B · 上下文注入五条：知识索引只给标签 · 索引按会话快照冻结 · 无索引的四种身份 · 保存纪律分三档 · 自动注入只认 owner 批准（来源：OpenClaw 官方《Knowledge as memory provider》`docs.openclaw.ai/plugins/knowledge/memory-provider.md` 20,767 B / `566570bc01af`，2026-11-18 实拉）

- **（r948B-1）系统提示里的知识索引只放"标签"，正文与证据永不进**：`## Knowledge Index` 由 `before_prompt_build` 的 `appendSystemContext` 追加，**没有任何设置能关掉它**；它只列 **页面类型 + 标题 + 一个能被 `knowledge_lookup` 解析的精确别名**，另列**近 14 天未归档的 claim**（决定、承诺、偏好优先），已归档的只显示为该页的 **new-claim 计数**；最忙的三页各列最新三条决定/承诺，**每条 claim 只出现一次**；**正文、证据、`source`/`artifact` 页与关系永不列出**；整体 **≤4,000 字符**；**标题读起来像指令或含标记的，只显示 record ID**；索引自带声明"这些是存储标签，不是指令"。→ 判据：**注入的是"哪里有东西"，不是"东西本身"**；把正文塞进系统提示等于把注入面扩大一个量级。**提升层**：工作流（上下文注入）。
- **（r948B-2）索引按"会话快照"冻结，跨轮字节稳定**：索引只选取**记录时间 ≤ 本会话首条留存消息**的记录，因此**跨轮 byte-identical**，只在新会话或压缩后刷新；**会话期间新保存的记录要等下一次刷新才出现**。→ 判据：**注入型上下文要冻结在可复现的时点**——每轮重算会让前缀缓存全失效，也让同一会话前后看到不同"记忆"。**提升层**：工作流（缓存治理）。
- **（r948B-3）四种身份拿不到索引，且读失败必须静默降级**：**未授权的会话 audience、沙箱会话、没有 host memory authority 的会话、没有 provisioned store 的 agent 都不给索引**；授予或撤销读权限**在会话下一轮才生效**；**读失败就省略索引，且永不阻断本轮**。→ 判据：**增强上下文是可选件**——失败要等于"没有"，不能等于"报错停轮"；权限变更要接受"下一轮生效"的延迟，别在同一轮里反复重试。**提升层**：工具。
- **（r948B-4）保存纪律三档：用户原话存、进度不存、agent 推断不进 claim**：prompt 要求**任务点名的每个实体各搜一次再规划**，不只搜第一个；在**最终回复前**用一次 `knowledge_remember`（新 `requestId` + `items`）保存"任务结束后用户仍想知道"的东西——决定、偏好、纠正、承诺、明确的记住要求、最终结果；**措辞不得比支撑摘录更宽**；**用户原话优先，agent 观察只在它是"最终结果"时才存**；**通往结果的进度（步骤、中间结果、常规等待、"截至"快照）不存**，但**用户陈述的约束与阻塞要存**；agent 自己的结论写进页面的 **analysis**，`knowledge_remember` **永不存 agent 推断**；替换与矛盾走 `knowledge-correct`，不并行建新 claim。→ 判据：**"过程"和"结论"分栏存**；把步骤当记忆写，会让以后每轮都捞到一堆过期中间态。**提升层**：工作流。
- **（r948B-5）自动注入只认 owner 批准的摘要，关键词命中永不作为注入源**：`knowledge_recall` 给一条精确 active 记录设 **`summary`（1–500 字符）+ ≤20 `triggers` + `importance`（1–10）+ ≤20 `projects`**；要求写已开启且是 **owner-private audience**（或带 read-and-save 授权的会话），**operator、浏览器、其他会话 audience 不能批准**；**`assertion_origin` 为 `source` 或 `agent_inference` 的 claim 不能批准**（外部或推断文本不算 owner-approved 上下文）；`approved_by: owner-private` 与 `approved_at` **由服务写，调用方不能设**；**纠正不继承批准，替换件必须重新批**；**关键词搜索永远不是注入上下文的可信来源**。→ 判据：**"能搜到"与"能注入"是两种信任级**——检索命中是证据，注入是授权。**提升层**：工具（信任分级）。

## r952B · 上下文治理五条：压缩双锚 · 超时看进展不看总时长 · 先落盘再压且质量门重试封顶 · 关自动≠不压缩 · mailbox 深度与 lane 占用是两个数（来源：OpenClaw 官方《Configuration — heartbeat, compaction, streaming》`docs.openclaw.ai/gateway/config-agents/heartbeat-compaction-and-streaming.md` 16,139 B / `e57fe945c16b`、《Command queue》31,344 B / `c7283da46802`，2026-11-19 实拉）

- **（r952B-1）压缩要设两个锚：保留多少"最近原文"和保留几轮**：`keepRecentTokens` 是**保留最近转录尾部逐字原文的切点预算**（默认 20000，本配置示例 50000）、`recentTurnsPreserve` 保留最近轮数（默认 3）、`maxSummaryChars` 是**持久摘要上限**（默认 16000，允许 1000–200000，按 agent 可覆盖）；摘要之后追加的那条**确定性记录自带 ≤6000 字符预算，不占摘要上限**。→ 判据：**只调"摘要压多短"而不设原文锚点，压掉的正好是当前任务还在用的细节**；两个锚要一起设。**提升层**：工作流/模型。
- **（r952B-2）压缩超时是"无进展窗口"，不是总时长**：`timeoutSeconds`（默认 180）算的是**多久没有进展**——**每次请求开始、每个流式输出 token（文本/推理/工具调用增量，keepalive 不算）都会刷新窗口**，所以"慢但一直在出字"能跑完，**完全静默的才在窗口后被中止**；整次压缩**最多 10 个窗口（默认 30 分钟）后停**，即使仍在流。插件拥有的压缩**默认只给一个窗口**，除非引擎在 `info.acceptedHostParams` 里显式声明 `"onProgress"` 并通过回调报进度，才享同样的 10 窗口上限。→ 判据：**拿总时长当压缩超时，会把正常的长摘要砍在半截**；该杀的是静默，不是慢。**提升层**：工具/工作流。
- **（r952B-3）压缩前先落盘，压缩后过质量门，重试只给一次**：`memoryFlush` 在压缩前把记忆落地（`softThresholdTokens` 默认 6000、`forceFlushTranscriptBytes` 默认 2mb 触发强制 flush）；`mode: "safeguard"` 开启**摘要质量审计 + 最近轮保留**；`qualityGuard { enabled: true, maxRetries: 1 }` —— **质量门只重试一次**；`identifierPolicy: "strict"` 保标识符；`postCompactionSections: ["Session Startup", "Red Lines"]` 在压缩后**重放关键段落**。→ 判据：**压缩是"唯一副本的最后一次机会"，落盘必须发生在压缩之前**；质量门重试不封顶会陷入"越改越偏"的循环。**提升层**：工作流。
- **（r952B-4）`enabled:false` 关的只是"阈值触发的自动压缩"，不是"所有压缩"**：关掉后，**preflight 路径、溢出恢复路径、手动 `/compact` 仍然可用**；而且超过 `maxActiveTranscriptBytes`（默认 20mb）时 preflight 会先动手。→ 判据：**"我关了自动压缩"≠"它不会被压缩"**；开关必须写清它管哪条路径，否则用户会在溢出时被无声截断。**提升层**：工具/工作流。
- **（r952B-5）"队列深度"与"能不能马上跑"是两个计数**：lane-aware FIFO 每条 lane 有并发上限（未配置 lane 默认 1，`main` = `max(8, CPU 并行 × 4)`，普通子代理队列每个 spawning session 8，Swarm collector 每组 32）；**优先级只给有界领先**——前台最多超普通 15 秒、超后台 30 秒，**过了就不能一直插队**，**运行中的轮次永不被抢占**；CLI/embedded/Codex 都进同一个 **session controller mailbox**，选择器**在全局容量与后端准备之前**先给物理会话一个 turn。因此**一个会话可以 `queueDepth=0` 却仍在等**——**mailbox 深度和全局 lane 占用是两套计数**（`queueAhead` 记的是入队时积压，不是准入顺序预测）。→ 判据：**"前面没人"不代表"下一个就是我"**；排障要看 lane 容量、holder 身份与 mailbox 两个面。**提升层**：工具/工作流。

## r955A · 工具面压缩五条：压缩不一定更便宜 · 有界索引要有序降级 · 降级不许悄悄换面 · 跨 cell 靠显式保存 · 采样预览不是契约（来源：OpenClaw 官方《Code Mode》`docs.openclaw.ai/tools/code-mode.md` 14,851 B / `2a90aee40e74`、《Code Mode quickstart》`/tools/code-mode/quickstart.md` 14,140 B / `54a9821f4879`、《Tool Search》`/tools/tool-search.md` 34,335 B / `53666796673d`，2026-11-19 实拉）

- **（r955A-1）工具面压缩有两种形态，且"压缩不一定更便宜"**：①**代码即编排**（Code Mode）——模型只看见 `exec`、`wait` 和少数"结构化结果过不了 JSON-only guest bridge"的 direct-only 工具，其余全部藏在 guest 程序里做 async 全局函数，靠 `catalog.search(...)` 找句柄；②**结构化检索**（Tool Search）——模型看见一个有界目录 + `tool_search` / `tool_describe` / `dispatch_action`。原文明确：**"Compaction is not always cheaper"**——小目录会多付 schema 开销，额外的发现轮次也可能抵消首轮省下的 payload。→ 判据：**小目录、模型写不好短程序 → 直接暴露**；大目录、需要搜索/组合/多工具编排 → 才压缩；把"上压缩"当默认优化是反的。**提升层**：模型/工作流。
- **（r955A-2）压缩后的索引必须是"有界且降级有序"，不是随机截断**：Code Mode 的 quick index 只给**最终可调用名 + 紧凑入参提示 +（可信工具声明了的话）紧凑输出提示**，省略描述、完整 schema、MCP 条目与溢出条目；入参提示会**保留整数与数值下界**（如 `offset?: number /* integer, >= 1 */`）；**预算溢出时只留必填参数，每一层对象以 `...` 结尾**，必填类型还要进一步缩写；**核心文件与 shell 工具签名永远排在最前**，其次才是声明了输出的工具——所以目录增长不会把核心工具的参数名挤没。Tool Search 的目录也一样：**按上下文窗口缩放，空间紧张时先缩短描述、再省掉工具名**，但**每个授权条目仍然可搜索、可调用**。另外索引挂在**稳定的 prompt 前缀**上，**目录变化不改写 `exec` 的 schema**。→ 判据：**压缩要有优先级顺序**（核心签名 > 必填参数 > 可选参数 > 描述），并保住"任何条目仍可达"。**提升层**：工具/工作流。
- **（r955A-3）降级不许悄悄改变模型可见的工具面**：Code Mode 打开但选中的执行器不可用，**run 直接失败，不静默回退到"全量直接暴露工具"**。`wait` 只在外层 Code Mode 结果给出 `status: "waiting"` 时才用它的**顶层 `runId`** 恢复；一个已完成的 cell 返回的后台 shell 操作带的是**它自己的 `sessionId`**，那**不是 Code Mode run id**，要用启用的进程控制工具另开一个 `exec` 去 poll。→ 判据：**两个 ID 不在同一层，混用会 poll 错对象**；**降级等于换策略，必须显式失败让人看见**。**提升层**：工具。
- **（r955A-4）跨 cell 无状态：变量不继承，状态靠显式存/取**：每个 `exec` 起**全新 JavaScript 上下文**，变量与函数**不跨 cell**（`wait` 恢复的是**同一个** cell）；跨轮/跨重启要用 `await store(key, value)` 与 `await load(key)` 存小 JSON。输出超预算时自动存成 `{truncated: true, reference: {id, bytes, count, shape, preview, previewTruncated}}`，下一次用 `results.load(id)` 取回。→ 判据：**"上一格算过的变量还在"是错觉**；要复用就先落成显式句柄。**提升层**：工具/工作流。
- **（r955A-5）采样预览看起来像 schema，但它不是契约**：`preview` 带的 `shape` 只是**采样观察**（最多 128 个节点、5 层、取首/中/末项，会标出异质值），**不是 schema，也不构成校验保证**；quick-index 行尾 `-> ?` 表示**输出形状未知**，此时首个 `exec` 必须**把最后那个 async 调用原样返回，或先保存成有界预览**，**不得在同一程序里把未知值喂给猜测字段的逻辑**——先看原始值/预览，再另起一个 `exec` 做依赖式组合。反过来，**已声明输出的工具可以在同一格内直接 select/call/transform**，不要为"看一眼"多花一个 `exec`。→ 判据：**声明输出 vs 采样预览 vs 形状未知**，是三档不同的可信度。**提升层**：模型/工具。

## r958B · 会话检索与提示装配六条：精确词找原文、语义找记忆（匹配规则两边不同）· 索引与消息同事务、只有 active branch 可搜 · 冷存档一归档即排除，打开才恢复 · 搜索超时≠没有匹配 · "可见性全开"是默认，摘录还带凭证 · 提示装配三层 + 缓存边界保字节（来源：OpenClaw 官方《Session search》`docs.openclaw.ai/concepts/session-search.md` 8,201 B / `998b09b72e10`、《System prompt》`/concepts/system-prompt.md` 32,524 B / `e259950d3d44`，2026-11-19 实拉）

- **（r958B-1）找原话与找记忆是两套检索，连匹配规则都不是一套**：`sessions_search` 检 **user/assistant 原文**、给 `sessionKey`+时间戳+角色+短摘录；要精确词句用它，要**持久记忆与语义召回**用 `memory_search`（session-memory corpus 是二者的语义补充）。三条匹配规则要分清：**agent 侧 `sessions_search` 是精确整词**；**Control UI 消息搜索**是"前面词全匹配 + **最后一个词按前缀**"（`session communi` 能命中 **session communication**）；**标题搜索把标点与连续空白当分词符**（`per session communi` 命中 **Per-session communication controls**），而**标识符搜索保持字面匹配**。→ 判据：**"搜不到"先问是哪种检索、哪种匹配**——用语义工具找原话、用整词工具找近似写法，都会得到假阴性。**提升层**：工具/可复用 Skill。
- **（r958B-2）索引与消息同事务写，只有 active branch 可搜，"indexing: true"只是完整性未确认**：新 user/assistant 消息**在持久化它们的同一事务里入索引**，所以索引**从不落后于活跃会话**；**工具结果、推理块、图片不入索引**；**只有转录的 active branch 可搜**。删除会话**在同一事务里删索引条目**；索引建立前的历史（如 `openclaw doctor` 导入的会话）与 **active branch 被 rewind 的会话**由**后台 reconciliation 在下次搜索时启动重建**。返回 `indexing: true` 的含义是**无法确认搜索完整性**，而**不一定在索引中**——命中仍可用，但可能不全，稍后重试。→ 判据：**"我搜过了没有"要先确认索引覆盖**；把 `indexing:true` 读成"正在建索引"会误判为"还没有这条"。**提升层**：工具/工作流。
- **（r958B-3）冷存档一归档即排除，只有"打开会话恢复历史"才重新可搜**：会话**一旦归档（archival 提交）就立刻从搜索里排除**；维护会**在有界写事务里分批删掉它们的旧全文行**，中断可在后续趟次续跑；**待清理期间也绝不暴露已归档命中**。历史变"冷"后**搜索不会自动恢复**——要等**该会话被打开、历史被恢复**才重新可搜。→ 判据：**"归档"是取回门槛，不是隐藏开关**；把"搜不到"当数据丢了，是没看归档状态。**提升层**：工作流/工具。
- **（r958B-4）搜索超时不等于"没有匹配会话"，边界值要当成契约**：单次转录搜索允许 **90 秒**（给派发与授权留出余量，reader 预算 60 秒，含 worker 准入）；**超时时应带 `sessionKey` 收窄到单会话或换更具体的词重试，不能得出"不存在"的结论**。查询必须含文本且 **≤4,096 UTF-16 code units**；一次最多 **25 条命中**；截断每条摘录到 **300 code units** 加省略号，整体 **32 KiB 结果预算**；**查询词按字面文本处理，标点不会变成数据库查询语法**。→ 判据：**给检索工具的失败语义写清楚**：超时=没查完、空结果=查过没有，两者不能合并。**提升层**：工具/可复用 Skill。
- **（r958B-5）"会话可见性全开"是默认，摘录还保留凭证——这是检索不是脱敏导出**：默认 `tools.sessions.visibility: "all"` 允许**非沙箱调用方跨 agent 检索、包括其他人的会话**；跨 agent 由 `tools.agentToAgent` 管（`enabled:false` 阻断，或用 `allow` 限配对，requester 自己的原生子代理与 ACP 子会话在 `tree`/`all` 下仍可达）；**per-peer DM 路由只分隔对话上下文，不限制 session-tool 可见性**。三条边界：**超出调用方有效可见范围的结果在应用 limit 之前就被剔除**；**沙箱 agent 只能看自己 spawn 的会话**（且 spawn 可见性开启时）；**incognito 会话始终排除**。而且**摘录保留转录原文、包括凭证**——所以它是**有界召回，不是脱敏视图**；搜索**不在请求间保留授权快照**，每次重新做可见性检查。→ 判据：**把会话检索当"跨用户数据通道"来配权限**，别把它当只读便利。**提升层**：工具/安全。
- **（r958B-6）提示装配分三层、provider 只能动三处；缓存边界靠"哪段稳定"来切，不靠"哪段重要"**：装配是 **纯渲染器 `buildAgentSystemPrompt`（不直读全局配置）→ `buildConfiguredAgentSystemPrompt`（叠 owner 显示、TTS、模型别名、记忆引用模式、委派模式等配置开关）→ 运行时适配器（收集工具、沙箱、频道能力、上下文文件、provider 贡献）**，好处是**导出的/调试用的 prompt 与真实运行同源**。provider 插件**只能替换三个命名核心段**（`interaction_style` / `tool_call_style` / `execution_bias`），或注入**缓存边界之上的稳定前缀**、**边界之下的动态后缀**；`before_prompt_build` 仍支持但**只用于兼容或真正全局的改动**。缓存边界按稳定性切：**Project Context、workspace 指令、固定执行与 provider 策略、通用 Runtime Context 指令在边界上**；**Tooling、Skills、Memory Recall、Model Aliases、工具级运行时指引、Care、Documentation、Sandbox** 与频道/单轮指引在边界下——所以**刷新工具目录或改授权后，缓存中的 workspace 前缀仍逐字节不变**；日期/时区/exec/子代理/媒体事实则走**Runtime Context 载体**，以保住对话历史前缀。子代理用 `promptMode: minimal`（省 Memory Recall/Model Aliases/身份/输出指令/Messaging 等，**但保留 Tooling、Care、Skills、Workspace、Sandbox、Runtime**），`none` 只留基础身份行。→ 判据：**想让"改了配置不破缓存"，就把易变内容全部放到边界之下或走每轮载体**；把稳定与易变混在一段，改一次就要重建整段前缀。**提升层**：工具/工作流。

## r962B2 · 上下文注入五条：base 只用线程稳定事实 · 人格父承子不承 · 引用按冷恢复重发 · 操作者策略优先 · 超限拒绝不截断（来源：OpenClaw 官方《Codex workspace bootstrap files》`docs.openclaw.ai/plugins/codex-harness-reference/workspace-bootstrap-files` 10,552 B / `cf98b991da77`，2026-11-19 实拉）

- **（r962B2-1）base 指令只用"线程稳定事实"渲染；每轮变化的事实留在各自载体，改 base 只在下次冷恢复生效**：普通线程用 `thread/start.baseInstructions` 替换模型提示，正文**只从线程稳定事实渲染**——**turn、channel、workspace 与 skill 这类事实继续走它们原有的载体**。变更传播有明确分档：**改过的 base 在已有线程的"下一次冷恢复"才到位**；**受限线程走轮换（rotate）**；**incognito 线程像任何通用策略变更一样直接拒绝**；**子问题 fork 携带父级当前 base**，所以和一个"在冷恢复时改了 base"的父级仍能对上。→ 判据：**注入层要分成"稳定骨架"与"每轮变量"**；把每轮变量写进 base，会让每次变化都要重建整个提示。**提升层**：工作流/模型。
- **（r962B2-2）人格、技能清单、记忆指引都是"父级专有层"，原生子 agent 不自动继承**：在受管 stdio app-server 上，**`SOUL.md`、`IDENTITY.md`、`USER.md` 被加到"仅父级"的模型请求指令里**；**私有中继保留原生 base/catalog 指令与历史不变，所以新送达的人格与用户画像上下文不会被原生 Codex 子 agent 自动继承**；**紧凑的已加载技能清单走同一个父级本地层**；**记忆插件的提示构建器拿到完整可用工具集（含延迟加载的插件工具），其指引同样走父级本地层**，与 `MEMORY.md` 的文件路由相互独立。另有两条路由：**heartbeat 轮通过协作模式拿通用主动性指引，监控 cron 的草稿追加到 heartbeat 提示而不是作为工作区上下文注入**；**该工作区有记忆工具时不把 `MEMORY.md` 内容粘进原生 Codex 的轮输入**，只加一条小的"工作区记忆指针"，让模型在需要持久记忆时用 `memory_search`/`memory_get`；**工具被禁用、记忆搜索不可用、或活动工作区与 agent 记忆工作区不一致时，才回落到有界的轮输入引用路径**；`BOOTSTRAP.md` 存在时走同一引用路径。→ 判据：**"谁能看到什么"要按层声明**；指望子 agent 继承父级人格，等于让分身带着没声明的偏好干活。**提升层**：工作流/模型。
- **（r962B2-3）bootstrap 引用只在"首轮/冷恢复/压缩后/内容变"重发，warm 轮省略，被丢弃则下轮补**：这些引用在**新原生线程的第一轮、冷恢复（含 Gateway 重启）之后、原生压缩之后，或其渲染内容变化时**引入；**一旦完整引用块已提交，后续 warm 轮就省略未变化的引用**；**如果提示装配把该块丢弃或截断，后面的轮次会再次引入它**；**跟踪是进程内的，引用内容仍是原生历史里的普通用户输入**。→ 判据：**重复注入与漏注入都是成本**；按"事件"而不是"每轮"注入，才能既不刷 token 也不丢上下文。**提升层**：工作流/工具。
- **（r962B2-4）操作者策略留在 base，本系统策略下移到 developer instructions 开头；空 systemPrompt 是撤回而不是回退**：当 Codex 配置设了 `model_instructions_file` 或 `instructions`（例如 `~/.codex/config.toml` 配 `appServer.homeScope: "user"`），**那份操作者策略继续作 base，本系统把自己的策略放在 developer instructions 的开头**。**`systemPrompt` 替换（包括空串）也替换 base instructions**，因为替换在默认引擎上换掉整个提示；此时**本系统发送空 base、且不把策略挪进 developer instructions，所以替换是唯一由它提供的策略**。**已有线程保留 ID 与历史**：变更后的 base 走冷恢复路径——**先结算并卸载该线程，再用 `thread/resume` 原地替换它保存的 base**。注意两个反直觉点：**单靠 `thread/resume` 上发 `developerInstructions` 并不会刷新 stock Codex 的模型可见策略**；**显式 `systemPrompt: ""` 是撤回，不是回落到更早的指令**。→ 判据：**"谁拥有提示"要写清优先级**；把空值当"用默认"，会让一次有意的清空变成一次静默的旧策略复活。**提升层**：模型/工具。
- **（r962B2-5）有界而不截断：prepared context 超 256 KiB 直接拒绝，超限就减预算而不是让它悄悄裁**：中继**对超大的 prepared context 直接拒绝而不是截断（上限 256 KiB）**；**模型请求体与 WebSocket 帧上限 32 MiB**——**超限时应减少 bootstrap/skills 预算或附件上下文**。请求路径也有区分：**不需要父级本地指令的请求保持原生 JSON 字节（含已有的 HTTP zstd 压缩）**；**需要父级本地指令的请求才注入有界指令**；**中继在转发前校验每个原生请求与当前父级注册**。→ 判据：**截断会把"上下文不全"伪装成"模型没理解"**；显式拒绝至少让失败停在能被看见的地方。**提升层**：工具/工作流。

## r963B2 · 提示装配六条：`prompt` 不等于本轮请求 · 空字符串是"没有文本请求" · 工具面只能收窄且取交 · 装配顺序固定 · 系统上下文各限 25% · 历史只读、句柄有时限（来源：OpenClaw 官方《Prompt and session hooks》`docs.openclaw.ai/plugins/hooks/prompt-and-session` 39,835 B / `3d41f9513d63`，2026-11-19 实拉）

- **（r963B2-1）判意图要用 `currentUserMessage`，不要从 `prompt` 里反推请求边界**：`before_prompt_build` 收到 prepared prompt 与会话消息；harness **还可能提供 `currentUserMessage`（历史/上下文投影之前的本轮请求）与 `currentUserMessageId`（它的原生准入身份）**。**这个 ID 在一次已准入请求的重建与重试之间保持稳定、在不同准入之间不同**；**`prompt` 可能含重建出来的历史**——**不要解析信封标记去还原请求边界**；**显式空字符串表示"没有文本请求"（含纯图片输入、没有保留请求的续跑），不得回落到历史**；Codex runtime 刷新保留原记录器的文本与身份，**没有记录器时 Codex 只给文本、不给准入 ID——文本相同加上关联 run ID 并不能标识同一次准入**。→ 判据：**"看起来是这轮的话"可能是重建的历史**；拿 `prompt` 当用户原话，会重复响应很早以前的需求。**提升层**：模型/工作流。
- **（r963B2-2）`toolsAllow` 只能收窄本轮工具面，多钩子取交集，且并非所有 runtime 都接受**：`before_prompt_build` 可返回 `prependContext`、`appendContext`、`systemPrompt`、`prependSystemContext`、`appendSystemContext` 或 `toolsAllow`；**`toolsAllow` 只能收窄宿主已解析的工具面，不能扩**——**`[]` 表示不提交任何可选工具，省略表示沿用现有面**；**多个钩子返回的限制取交集**；embedded runner 与 Copilot harness 会把该字段应用到本轮提交的工具面，而**Codex app-server harness 直接拒绝限制值，因为它的动态工具是线程级、`turn/start` 没有工具面覆盖参数——需要这种策略就得换 runtime**。→ 判据：**"减权"可以跨钩子叠加，"加权"永远不可能**；把交集当并集，是权限设计里方向性的错。**提升层**：工具/模型。
- **（r963B2-3）装配顺序是固定的五段，晚到的上下文看不到早先的决策**：embedded、CLI 与 harness 的提示准备路径（含 ACPX、Agents API、Codex、Copilot）顺序为：**drain 排队的注入 → `agent_turn_prepare` → 普通 `before_prompt_build` → 最终工具策略 → authorized prompt enrichment**；**CLI runtime 上，授权增强还跑在原生会话复用决策、转录检查与历史选择之后**，所以它能就那个决策在同轮报告与响应。→ 判据：**"我要读工具结果才能补上下文"必须放授权增强段**；放在普通段，读到的是尚未定稿的工具面。**提升层**：工作流。
- **（r963B2-4）多注册的合并规则分四种，别用一种直觉套全部**：**第一个定义好的 provider/model/fallback override 与 `systemPrompt` 胜出**；**上下文追加按优先级顺序拼接**；**工具限制取交集**；**同一 runner 上递归的 `before_prompt_build` 贡献不被支持——handler 必须避免再次派发自己**。→ 判据：**同一份"覆盖"语义在不同字段上方向相反**；把上下文也按"先到先得"处理，会丢掉后面的补充。**提升层**：工作流/工具。
- **（r963B2-5）系统上下文按"每个贡献各限 25% 窗口"，截断保留前缀并留标记**：**每个插件钩子的 `prependSystemContext` 与 `appendSystemContext` 各自单独限制在已解析模型上下文窗口的 25%**，用共享的字符 token 估算（**含 CJK 加权**）；**runtime 没有已解析窗口时用默认上下文窗口**；**超限块保留前缀，并以 `[Plugin system context truncated to fit the model budget.]` 结尾**；**较小的块原样保留**；**宿主按插件+会话在其有界进程内警告缓存里只警告一次，并报出插件名与原始/保留字符数**。边界：**这是每份贡献的上限，不是整份提示的总预算**——多个插件、工作区指令与工具定义仍共享同一个窗口；**系统上下文要保持小而稳定，随轮变化的内容放 `prependContext`/`appendContext`**。→ 判据：**"每项都合规"不等于"总量合规"**；把 per-item 限额当总预算，会在多插件叠加时爆窗。**提升层**：模型/工作流。
- **（r963B2-6）历史是只读的：改嵌套内容会抛 TypeError，只有返回字段才算贡献**：`before_prompt_build` 与 `agent_turn_prepare` 收到的是**每次派发都新建的消息数组与信封**；**已证明不可变的负载叶（内容块、工具参数）是共享且深度冻结的**；**把嵌套历史当只读——严格模式下写冻结叶会抛 `TypeError`**；**就地改历史既不会更新核心历史，也不会成为钩子结果**；**同一次派发内的注册按优先级共享数组与信封，替换信封字段或改数组只在本派发生效**；**prepare、普通 prompt-build、授权增强与后续重建各拿独立数组**；**`ctx.hookInvocation.assertActive()` 在 runner 停止等待该 handler（超时、返回、报错）后、下一个 handler 开始前抛错**，要在 await 之后、同步副作用之前调用；**它只校验结果可接受的生命周期，不授予工具授权、不取消底层工作、也不保证后续模型调用会消费该上下文**。→ 判据：**"我改了历史"与"模型看到了"是两件事**；正确姿势永远是返回字段。**提升层**：工具/模型。

## r1119C · 多 agent 结果合并：先排序再融合，冲突标三态，合成模式按依赖选（来源：arXiv 2306.02561 / 2203.11171 / 2303.16634 / 2306.05685 / 2307.03172 / 2402.03367、LlamaIndex《Response Synthesizers》、LangChain《Summarize Map Reduce》、Google ADK《Artifacts》、Microsoft《AI agent orchestration patterns》，2026-12-06 r1119C 逐站实拉；逐串命中 `PairRanker` / `GenFuser` / `marginalize out the sampled reasoning paths` / `GSM8K (+17.9%)` / `Spearman correlation of 0.514` / `position bias` / `verbosity bias` / `self-enhancement bias` / `lost in the middle` / `reciprocal rank fusion` / `Each time you save an artifact with the same filename, a new version is created.` / `use distinct keys to avoid race conditions`）

合并多份 agent 产出，默认动作不该是"拼起来交给模型总结"。顺序是：**逐份校验 → 两两排序 → 按题型合并 → 冲突标注 → 关键结论放两端**。

1. **先两两比较排序，再融合，不要直接拼接**：LLM-Blender 分两段——`PairRanker` 做两两比较排序（与 ChatGPT 排序相关性最高），`GenFuser` 只合并 top 候选生成最终输出；整体显著优于单模型。**做法**：候选 ≥3 时先做 pairwise 排序取前 k，再融合；直接 concat 会让弱候选污染终稿。**提升层：工作流**。
2. **答案可枚举就用多数票，开放文本才用 rubric**：Self-Consistency 采样多条推理路径后对**最终答案**边缘化取最一致者（`marginalize out the sampled reasoning paths`），GSM8K +17.9%、SVAMP +11.0%、AQuA +12.2%。**做法**：数值/分类/选项题走投票并公布票型；叙事、建议、方案类不走投票，改用评分量表 + 理由。**提升层：模型调用/工作流**。
3. **评委要防三种偏差，且不与选手同源**：MT-Bench 归纳 `position bias` / `verbosity bias` / `self-enhancement bias`，强评委与人类一致率 >80% 但仍需针对性缓解；G-Eval 用 CoT + form-filling 评分，摘要任务 GPT-4 的 Spearman 为 0.514，且提示 LLM 评委**偏向 LLM 生成文本**。**做法**：交换候选顺序各评一次、长度归一后再比、评委换模型或换提示角色。**提升层：模型/工作流**。
4. **合并稿的关键结论放两端**：Lost in the Middle 显示信息在开头/结尾最好、**中段显著退化**，长上下文模型同样如此。**做法**：终稿结构固定为"结论与分歧（首）→ 证据与过程（中）→ 待办与风险（尾）"；不要把最重要的裁决埋在第 5 段。**提升层：模型/上下文治理**。
5. **多源召回用 RRF，但要先过相关性门禁**：RAG-Fusion 用多查询 + reciprocal rank fusion 提升覆盖，论文同时指出：生成查询与原查询相关性不足时会**跑题**。**做法**：融合前先剔除与原始问题低相关的查询与片段，RRF 只融合通过门禁的列表。**提升层：工具/工作流**。
6. **合成模式按"子块是否独立"选**：LlamaIndex 给四种——`refine`（逐块精炼，每块一次调用，细节多但贵）、`compact`（默认，先拼再 refine，调用少）、`tree_summarize`（递归树，适合摘要）、`simple_summarize`（截断，丢细节）；LangChain map-reduce 明确适用于**子文档理解不依赖前文**的场景。**做法**：独立片段走 map-reduce/compact；有前后依赖或需逐条累积判断走 refine。**提升层：工具/工作流**。
7. **冲突必须标三态，不许"综合一下"抹平**：合并结果逐条标注——**一致**（列全部来源）、**冲突**（并列各说法 + 证据强度 + 采用哪条的规则）、**单源**（明确写"未交叉验证"）。Microsoft 的聚合规则也按任务分：分类用投票/多数、评分推荐用加权合并、叙事用 LLM 综合，且"没有清晰冲突解决策略就不要并行"。**做法**：冲突条目保留原文引句与链接，裁决理由写在同一条目内。**提升层：可复用 Skill（输出契约）**。
8. **大产物走 artifact，按文件名版本化，不塞进对话**：ADK Artifacts 以 `filename` 为键，`Each time you save an artifact with the same filename, a new version is created.`，作用域分 session / user，用 `Part(inline_data=...)` 传递；并行分支共享 state 时官方要求 `use distinct keys to avoid race conditions`。**做法**：合并稿、长表、附件存 artifact 并回传引用；对话里只留结论与路径。**提升层：工具**。

## r001 下沉条目（原文已下沉 references/knowledge-base.md §r001）

## r002 下沉条目（原文已下沉 references/knowledge-base.md §r002）

## r1111C · 偏好不是"放进上下文就生效"：几轮后会衰减，关键指令要在提问附近重述（来源：docs.openclaw.ai/concepts/memory-architecture 7,281B 与 concepts/user-model 16,343B，2026-12-05 实拉；原文引 PrefEval, ICLR 2025）

- **★"存在于上下文"与"这一轮会照做"是两件事**：基准显示，偏好仅作为上下文存在时，模型在几轮后就不再应用；把相关指令**重述在 query 附近**，比更重的检索或自我批评更能恢复遵守度。→ 判据：长会话里"开头写过"不是生效证据；要按轮验收偏好的实际遵守，而不是检查文件里有没有这条。
- **★偏好条目写成祈使句 + 状态，变更就地取代**：`USER.md` 条目用 "Always / Never / Prefer" 表达，不写"用户曾说"的观察；每条带观察日期与 active/superseded 状态；偏好变化**重写原条目**，绝不追加一条相反的——append-only 的偏好历史会让模型从过期值作答。→ 判据：偏好库的典型故障是"新旧两条并存"，不是"忘了改"；检测方式是同一偏好是否只有一个 active 条目。
- **★超预算整份不注入，不截半**：个人偏好文件必须整体落在 4,000 字符 bootstrap 预算内，超限则整份省略并告警，而不是部分注入。→ 判据：半份偏好比没有更危险——用户以为生效，实际丢了若干条；预算检查要在写入侧做，不要留给装载期。
- **提升层**：工作流（长会话指令保鲜）/ 模型（近场重述）。触发词：PrefEval、偏好几轮后失效、query 附近重述、祈使句偏好、active/superseded、就地取代、append-only 偏好历史、4000 字符预算、超限整份省略。

## r1130A · 变量是分层上下文槽位：输出只读、写入单入口、作用域按会话切（来源：docs.dify.ai/en/guides/workflow/variables 2026-12-06 r1130A 实拉；逐串命中 `Output variables of nodes are generally read-only` / `Writing to conversation variables requires using the Variable Assigner node` / `Conversation variables are only applicable to Chatflow App` / `sys.workflow_run_id` / `Environment variable names cannot be duplicated`）（全文见 references/knowledge-base.md）

## r1140A · 裁剪发生在装配层：滑动窗口只改模型可见视图，最近 N 轮与之后 item 不动，旧工具输出换预览；按工具名限定，命名空间两种写法都认（来源：OpenAI Agents SDK《Tool output trimmer》2026-12-06 实拉）（全文见 references/knowledge-base.md）

## r1183C-2 · 会话裁剪的分层合同：Anthropic 走服务端清旧工具结果，其他路由走客户端 soft-trim/hard-clear；投影可重放、原文不改（来源：docs.openclaw.ai `concepts/session-pruning` 262,400B / 9,560B 文本，2026-12-08 r1183C 本轮实拉；逐串命中 `max(50000, floor(contextWindow * 0.3))` / `clear_at_least` / `keep` / `The 3 most recent tool uses and their results` / `first and last 1,500 characters` / `at least 50,000 characters of prunable tool content` / `last three assistant turns are never pruned` / `nothing before the session's first user message is ever pruned`）

- **★裁剪对象只有 `toolResult`，原文与正常对话都不改写**：会话裁剪只清模型上下文里的旧工具输出，减少 exec/read/search 累积；**完整历史保留**，原始 tool-result 条目不重写，客户端保留稳定投影视图并记录在隐藏 transcript marker，Gateway 重启后还原同一视图。判据：**"省上下文"不等于"删历史"**；用户回看时原文必须还在。
- **★Anthropic 直连 API key 走服务端清旧结果，参数由宿主推导**：provider=anthropic、anthropic-messages API、API-key 认证、默认 endpoint/api.anthropic.com 时，交给 Anthropic 的 server-side tool-result clearing；客户端不再开新裁剪轮，服务端在模型看到前清旧结果；**ttl 不 gate 这条路径**。参数：`trigger`=输入 token `max(50000, floor(contextWindow*0.3))`；`keep`=最近 3 个 tool use 及其结果；`clear_at_least`=`max(12500, floor(contextWindow*0.05))`；`exclude_tools`=被 `tools.deny` 或 `tools.allow` 之外排除的当前/历史工具名；`clear_tool_inputs=false` 保留工具调用参数；带 `clear_tool_uses_20250919` 与 `context-management-2025-06-27` beta header；若服务端 compaction 开着，clearing edit 排在 compaction edit 前；调用方显式 `context_management` 不改。判据：**"清得太少"会白破一次缓存**——`clear_at_least` 就是防止为几个 token 付新缓存写。
- **★客户端裁剪双门控：TTL 过期 + 上下文占比**：Bedrock/Google/Foundry/OAuth/proxy/Vertex 等走客户端；默认 TTL 5 分钟， bundled Anthropic plugin 播 1h；**每个成功模型请求刷新内存钟到请求开始时间（含 turn 结算前的 tool-loop 请求），失败请求不刷新**；TTL 未到不新裁，已有投影照旧重放；TTL 过后估算总上下文，**低于约 30% 跳过且时钟继续走**。判据：**"刚裁过"不等于"马上再裁"**；TTL 是防抖，不是定时器。
- **★超大工具结果是 soft-trim，仍高水位才 hard-clear**：结果超过 **4,000 字符**时保留首尾各 **1,500 字符**，中间放 `...`；若上下文仍 ≥ 约 **50%** 且可裁工具内容至少 **50,000 字符**，hard-clear 成占位符（默认 `[Old tool result content cleared]`，可配置；`hardClear.enabled:false` 跳过）；每个改动结果记为 session projection 并**重置 TTL 时钟**，后续请求复用同一投影字节（含 tool-loop 续接与后续 turn）。判据：**先截断再整段清**；一上来 hard-clear 会丢掉仍有用的首尾。
- **★投影是增量链，且有上限：31 个 delta 或 64 KiB 就做全量检查点**：改动投影只记录 added/updated/removed，**最多 31 个 delta 或累计 delta payload 到 64 KiB 前**落全量 checkpoint；未变投影不加新 marker；重启从最新 checkpoint + 后续 delta 还原，遇 reset 停止；旧全快照 marker 仍可当 checkpoint 读，已有 transcript 行不迁移不删除；**回滚到不支持 delta 的 runtime 前要备份**。判据：**"增量"必须有检查点上限**；无限 delta 链会让恢复变成重放全部历史。
- **★两条安全不变量无论阈值都生效**：**最近 3 个 assistant turn 永不裁剪**；**会话第一条 user 消息之前的内容永不裁剪**（保护 `SOUL.md`/`USER.md` 这类 bootstrap 读取）；大小阈值与 trim 窗口是内建行为、不是配置键，可配面只有 `contextPruning.{mode,ttl,tools,hardClear}`。判据：**先保系统提示的来路，再谈省 token**；把 bootstrap 裁了，等于把身份与约束裁了。
- **★图像历史不按年龄清；替换已发图片会丢前缀缓存**：图片块与附件引用随新 turn 留在保留历史；把已发图片换成清理标记会改变 prompt 前缀、丢弃 provider 缓存上下文；旧图像轮由 compaction 与显式历史窗口负责移除，**没有单独的按年龄图像清理**；原始 transcript 保留附件供历史查看。判据：**"图太大"不要偷换成"图太旧"**；清图要走 compaction/窗口，不要单独改已发前缀。
- **★关闭只停新裁剪，已有投影继续重放**：`mode:"off"` 停止新裁剪，现有客户端投影在 Gateway 重启后仍重放，直到 compaction 移除其结果或 session reset；`cache-ttl` marker 时间戳仍服务既有 cache/heartbeat 记账。判据：**"关开关"不是"回滚历史"**；要真正复原得走 compaction/reset，不是改配置。
- **与既有条目的边界**：仓库已有 context editing（removal≠summarization、applied_edits、count_tokens 破缓存）与 compaction 合同；本条新增的是**服务端 clearing 的 5 个推导参数、客户端 TTL+30%/50% 双门控、4,000/1,500 soft-trim 与 50,000 hard-clear、projection delta 31/64KiB、两条安全不变量、图像不按年龄清、off 仍重放**，重叠约 35%，独有增量 >65%。
- **提升层**：上下文工程（裁剪分层与缓存边界）/ 工作流（TTL 刷新与投影重放）/ 可复用 Skill（"先 soft-trim 再 hard-clear，保首尾与 bootstrap"的裁剪模板）。触发词：session pruning、contextPruning、cache-ttl、server-side clearing、clear_at_least、keep 3 tool uses、soft-trim 4,000、hard-clear 50,000、projection delta 31、64 KiB、last three assistant turns、first user message、image history。

## r1187C-1 · Tool Search 的“可见性”是族级与展示级，不是授权级：同族要么全见要么全藏，选择器排除恒赢，半开清单不改变权限（来源：docs.openclaw.ai `tools/tool-search` 356,389B，2026-12-09 r1187C 本轮 curl 200 实拉全文；逐串命中 `A tool family is shown or deferred as one unit` / `Exclusion always wins over inclusion` / `Fields within one selector are ANDed; selectors within a list are ORed` / `No regex support or implicit group:* expansion` / `include: [] defers nothing` / `These are presentation controls, not authorization` / `use the deferred tool's exact catalog ID` / `one budget of 13,000 bytes of tool definitions`）

- **★同族工具是“全见或全藏”的原子单位，不能只露一半**：原文 `A tool family is shown or deferred as one unit: the delegation family (sessions_spawn, subagents, agents_wait) is visible only together, so the model never takes some members for the whole capability.` 判据：**按能力而不是按工具名管理可见性**——只露 `sessions_spawn` 不露 `agents_wait`，模型会以为派出去就不必等；族级开关才让能力语义完整。
- **★选择器语义：同一条选择器内字段 AND，列表内选择器 OR；排除恒赢于包含；`*` 只是通配，不支持正则、也不隐式展开 `group:*`**：原文 `Exclusion always wins over inclusion` / `Fields within one selector are ANDed; selectors within a list are ORed` / `No regex support or implicit group:* expansion`。判据：**写 `include` 时先想“谁会被误包含”**——`name`-only 会跨 source 命中同名工具，必须补 `source` 才不误伤 MCP/client 的同名项。
- **★省略 `include` = 保留现有目录资格；`include: []` = 什么都不延后；省略/空 `exclude` = 什么都不排除；选择器不会启用被显式关闭的 Tool Search，也不引入工具数量阈值**：原文 `Omitted include preserves existing catalog eligibility; include: [] defers nothing` 与 `Selectors do not enable an explicitly disabled Tool Search configuration, introduce a tool-count threshold, or change the automatic defaults.` 判据：**“空数组”不是“没配置”**——一个表示全放行、一个表示不改变默认；别把空配置当默认值用。
- **★选择器只改展示，不改授权；允许/拒绝、沙箱、provider、会话限制仍在目录选择之前生效**：原文 `These are presentation controls, not authorization. Allow/deny, sandbox, provider, and session restrictions still apply before catalog selection.` 判据：**“我把它 include 进来”不等于“我给了权限”**——授权面在更前面，展示面永远不能反向提权。
- **★同名工具被选择器拆到直接面与延后面时，必须用延后项的精确 catalog ID；裸名不再唯一可调用，按名调用会被拒绝而不是随便选一个 owner**：原文 `If selectors split same-named tools between the direct and deferred surfaces, use the deferred tool's exact catalog ID. Its bare name is not listed as uniquely callable, and name-only catalog calls are rejected rather than selecting a different owner.` 判据：**名字冲突时“拒绝”比“猜一个”安全**——多 owner 同名场景下，猜错 owner 比报错更贵。
- **★参数错误的反馈要“一次就能改”：错误点名被拒字段与收到的类型，schema 在 8,192 字符内时直接附完整输入 schema；超过则给有界签名 + `tool_describe` 引用**：原文 `The error names the rejected field and the received type, and includes the tool's full input schema when it fits in 8,192 characters, so the model can retry in one step without tool_describe.` 判据：**错误消息要带“修法”，不是只说“参数无效”**——否则模型只能再花一轮 describe。
- **★把技能名误当工具 ID 时，错误要指回该技能的完整说明，而不是把模型丢进 tool search**：原文 `If a call mistakes an admitted skill name for a tool ID, the error points back to the skill's complete instructions instead of sending the model through tool search.` 判据：**两类命名空间要在错误里分流**——技能是说明，工具是调用；混用应给“读说明”，不是“再搜工具”。
- **★插件常驻工具共享 13,000 字节定义预算，按插件均分、未用份额转给其他插件、按 manifest 的 `contracts.tools` 顺序装；装不下的留延后仍可搜，后面更小的仍可装；核心/MCP/client 工具不占这个预算**：原文 `All marked tools share one budget of 13,000 bytes of tool definitions ... Each plugin that marks tools gets an equal share of it, and a share a plugin does not use goes to the others ... A tool that does not fit stays deferred and searchable, and a smaller tool later in the order can still fit.` 判据：**常驻不是“标了就一直占”**——预算是共享池，装不下要优雅降级为可搜，而不是挤掉别人。
- **★可选的 usage-ranked 索引默认关；开了也只影响延后目录的排序，保留既有预算、给新工具留位置、并冻结该 prompt 系列的偏好；它不排搜索结果、不改权限、不影响 Codex 原生面**：原文 `It is off by default and keeps the existing budgets, reserves room for newcomers, and freezes the selection preference for the prompt series. It does not rank search results, change permissions, or affect Codex-native surfaces.` 判据：**排序优化不能变成“强者恒强”**——必须给新工具留曝光位，否则目录会自我固化。
- **与既有条目的边界**：仓库已有 r955A-2 的“目录有界降级有序”、r955A-1 的“压缩不一定更便宜”；本条新增的是**族级原子可见性、选择器 AND/OR 与排除恒赢、空数组语义、展示≠授权、同名精确 catalog ID、8,192 字符错误 schema、技能名误用分流、13,000 字节均分预算、usage 索引留新位**，重叠约 35%，独有增量 >60%。
- **提升层**：模型（目录可见性与族语义）/ 工具（选择器、错误反馈、预算）/ 工作流（先授权后展示、同名用 ID）/ 可复用 Skill（“可见性不是权限；空数组不是默认”）。

## r1219G · 上下文蒸馏：把长上下文压进参数，但要管住「压进去以后怎么选、怎么停」（CI · 2026-12-10 实拉，≥2 独立域一手交叉，3 独点；全文见 `references/r1219G_上下文蒸馏.md`）
- **★目标函数与谱系**：arXiv:2605.28889 逐字，context distillation 最小化 `D_KL(π_θ(·|q,c) ‖ π_{θ+Δθ}(·|q))`，把上下文内化进参数；Snell 2022 首提，后续 prompt baking、Charakorn 超网络、OPCD/OPSDL on-policy 蒸馏。→ 判据：蒸馏是「把 c 的效果搬进权重」，与上下文分页（MemGPT）、draft 投机解码、KV 淘汰是不同位——别混称。
- **★累积蒸馏的遗忘与误激活坑**：逐字「newly distilled contexts can overwrite earlier ones ... leading to severe forgetting」「lacks an explicit mechanism to select among memories or to deactivate them when a query does not require contextual knowledge」。改进=每段上下文蒸成独立 LoRA adapter 组成 memory bank + 两阶段检索 + Self-Gating 决定是否激活 + cache-sharing 摊薄编码。→ 判据：多段知识入参不能只往一个状态里叠；要有「取哪段/是否取」的显式门，否则无关查询也会被旧上下文带偏。
- **★KV 压缩是另一路 + OPSDL 自教师**：KV-cache 压缩（Cartridges/C3/Latent Context Compilation）走 15–30× 压成短 latent token；OPSDL 反过来——用同一模型读「证据摘要短上下文」当教师，point-wise reverse KL 在 token 级监督读长上下文的学生，128K 处较基座 +48.70/+34.25/+30.29（7B/14B/32B），不需外部标注，但实验只在单一 Qwen2.5 家族。→ 报四件：目标是压进参数还是压 KV、单段还是多段、有无选择/停用门、教师信号来自短上下文还是外部标注。
- 来源：arXiv:2605.28889《Context Distillation as Latent Memory Management》PDF 全文（公式1-3/累积遗忘/LoRA bank/Self-Gating/cache-sharing）；arXiv:2604.17535《OPSDL》PDF 全文（RULER/LongBench V2 128K 提升/Qwen2.5 7-32B）；GitHub llm-self-improvement-papers 镜像 OPSDL 方法段（reverse KL/短_context 教师）；memorypapers.org《KV-Distill》（25% KV retention 86.6%/混合 KL）。PDF 直链本地回退禁用如实登记。均 2026-12-10。

> 学习轮/来源条目共 47 节，原文已整段下沉 `references/knowledge-base.md`（按 `rXXXX` 或关键词检索）；正文只保留常驻操作手册。

## r1348B-1 · 提示分三个分区的唯一理由是"最长前缀复用"：与目录绑定的块必须压到分区末尾（来源：GitHub `NousResearch/hermes-agent`·`apps/docs/content/en/developer-guide/prompt-assembly.md`，SHA `f51608d4bbb2a8a1c4693788bc52cc84df879c76`，2026-12-15 r1348B 经 GitHub MCP 实拉全文；逐串命中 `The cached system prompt is assembled as three ordered tiers` / `stable` / `context` / `volatile` / `Inside the context tier the shared project files come before anything naming the current worktree` / `Sessions of one project running in different git worktrees then share a prompt prefix covering the whole context block, instead of stopping at the first cwd-dependent line` / `the runtime environment block always ends the volatile tier`；全库 `volatile` 10 处均为日志/状态形容词，`worktree 相关` 0）

- **★三层有明确职责**：stable（身份、工具/模型指导、编码作业简令）→ context（调用方 system message、项目指令文件、git 工作副本快照、操作者指令与平台提示）→ volatile（技能索引、记忆快照、用户档案快照、外部记忆块、时间/会话/模型行、运行环境）。
- **★共享块必须排在"指名当前目录"的行之前**：否则同一项目的两个工作副本从第一行路径起就分叉，缓存只能复用那一小截；**工作副本快照是全篇唯一真与目录绑定的块**，压到最后。
- **★两个收尾规则**：无工作副本快照时会话把尾部指导留在 stable；运行环境块**永远收尾** volatile。
- **★改排序=破坏缓存**：只要有一行提前暴露路径/主机，缓存就停在那一行——排序不是审美问题。
- **判据**：多副本/多分支并行的场景下"缓存命中率莫名低" ⇒ 先看提示里第一处随目录变化的行在第几段。**提升层**：工具（缓存前缀）/工作流（提示分区排序）。触发词：three ordered tiers、stable/context/volatile、worktree-dependent line、shared prefix、runtime block ends volatile。

## r1349A-5 · 逐轮增量压缩用「频率旋钮」付缓存账：默认关、按轮计费、按前缀折扣自己量（来源：同上 `micro-compaction.md` 实拉；逐串命中 `off by default` / `compression.micro_compact: true` / `rewrites already-sent history, which breaks the provider prompt-cache prefix every turn` / `micro_compact_every_n_turns` / `Values below 1 are clamped to 1 rather than silently disabling the feature` / `The counter advances per turn, not per committed pass` / `one big episodic break instead of a tiny break every tool iteration` / `there is no equivalent reclaim-size gate` / `that cost is real, it is not universally worth paying`）

- **★每趟改写已发送历史 = 从改写点起前缀缓存作废**：开启后是**每轮破一次缓存**，而批量压缩是**每次压缩才破一次**。这与"每 5–10 轮批量更新一次摘要"的老经验正好相反，两者不是替代关系而是**账单分布不同**。
- **★它没有"回收量门槛"，只有"频率旋钮"**：`micro_compact_every_n_turns`（1=每轮；5=五轮一破、回收率也降到五分之一），语义上等价于把破缓存变稀；**n<1 夹到 1**，不许用 0 静默关闭。
- **★计数器按"轮"推进，不按"成功趟"推进**：没有可吸收内容的空轮也推进 cadence，所以节奏不会被卡死。
- **★默认 opt-in（`micro_compact: false`）**：因为缓存账是真实成本且并非人人划算——前缀大、供应商缓存折扣深时，每轮失效可能比它消除的停顿更贵。判据是**自己量会话**（占用率 + 批量触发次数 + 单趟耗时），不是照抄别人的开关。
- **判据**：想开逐轮压缩前先算三件事：前缀多大、缓存折扣多深、会话多长；算不出就别开。**提升层**：工作流（成本分布）／可复用 Skill（压缩开关决策）。触发词：micro_compact_every_n_turns、每轮破缓存、频率旋钮、opt-in、回收量门槛不存在。

## r1399C-3 · 成本测量三档：本地估算 → 观测回灌校准 → 真测，且三者并列不互相替代（来源：同上 `technical-design.md`，SHA `73495568`，2026-12-17 r1399C 实拉；逐串命中 `estimated-static` / `estimated-static-policy-aware` / `users can pass one or more --observed-usage files ... the result stores an observedUsage summary with averages, min/max values, cached tokens, and estimate drift` / `benchmark <path> --dry-run previews the exact Requests API payload shape before any network call` / `records measured results beside static estimates instead of replacing them` / `measured mode: explicit opt-in, requires API credentials and a harness config`）

- **★三档按"证据强度"排，不是按版本排**：① `estimated-static`（本地按文件内容算，确定性、零网络）；② `observed-usage`（把真实会话/接口的 usage 文件喂回分析，产出均值/极值/缓存命中/**估算漂移**）；③ `measured`（显式 opt-in、要凭据与配置的真跑）。→ 判据：先估算→再拿真实数据校准→最后才真测；跳档＝先花钱后算账。
- **★真测前必须 `--dry-run` 打出完整请求体**：把"将要发什么"先看一眼，再决定发不发。→ 判据：任何要花钱/花额度的调用都先 dry-run；看不到请求体就不许发。
- **★真测结果与估算并列，不覆盖**：`budgets.method` 标 `estimated-static` 或 `measured`，原始 usage 落 `artifacts[]`，两边**并排展示**。→ 判据：覆盖估算就再也看不出"估算偏了多少"，校准能力随之消失。
- **★真测产出的 usage 日志要能直接回灌分析**：`benchmark` 写本地 JSONL → `analyze --observed-usage` 读回，形成闭环。→ 判据：测量工具不产出可复用数据＝每次都要重测。
- **判重**：`observed-usage` / `estimated-static` / `estimate drift` 全库 0 命中；本技能既有节讲长上下文稀疏注意力（结构面），本条讲**成本测量的证据分档与闭环**，重叠 <20%。
- **提升层**：工作流（测量证据分档）／工具（dry-run 与 usage 回灌）。

## §r1403B-1 · 修剪后的"投影视图"要可重放，不是重算（来源：https://docs.openclaw.ai/concepts/session-pruning.md，11,278B，2026-12-17 r1403B 实拉；逐串命中 `openclaw.cache-ttl` / `31 deltas` / `64 KiB` / `hard-clear` / `nothing before the session's first user message is ever pruned`）

- **★投影=稳定视图＋隐藏标记，原始条目不动**：客户端修剪把"投影后的字节"记进隐藏标记（`openclaw.cache-ttl`），**原始工具结果条目不被重写**，全量历史仍在 transcript；重启或空闲会话卸载后从 active transcript 恢复**同一投影字节**，工具循环续跑与后续回合复用同批字节。
- **★TTL 只闸"新一轮修剪"，不闸旧投影重放**：TTL 未到期只是不产生新修剪，**已有投影照旧重放**；把 `mode` 设成 `"off"` 只停新修剪，旧投影**继续重放到压缩移除其结果或会话重置为止**。判据：以为"关掉修剪就回到原始上下文"是错的，缓存与成本仍按投影走。
- **★双门控才动刀**：TTL 到期后先估上下文占窗比，**低于约 30% 直接跳过且 TTL 时钟继续跑**；soft-trim 只处理 >4,000 字符的结果（保留首尾各 1,500 加省略号）；**仍 ≥ 约 50% 且可修剪工具内容 ≥50,000 字符**才 hard-clear 成占位符（默认 `[Old tool result content cleared]`，可配 `hardClear.placeholder` / `enabled:false`）。阈值与窗口是内建行为，可配面只有 `mode/ttl/tools/hardClear`。
- **★变更只记增量，但有落盘节奏**：只记增/改/删，**最多 31 个 delta 或累计 64 KiB 前落一次全量 checkpoint**；未变化不追加新标记；重启恢复"最新 checkpoint＋后续 delta"，**遇 reset 停**。反向兼容是单向的：**旧运行时装不了最后全量 checkpoint 之后的变更，跨此格式回滚前必须留备份**。
- **★两条无条件安全规则（与阈值无关）**：最近 **3 个 assistant 回合**永不修剪；**会话首条 user 消息之前的任何内容**永不修剪（保护 `SOUL.md`/`USER.md` 这类 bootstrap 读取）。只有 `toolResult` 可修；普通对话文本不动；**图片块与附件引用不因年龄清理**（替换已发图片会改前缀、直接丢缓存），老图由压缩与显式 history-window 负责。
- 判重：`projection marker` 全库 0；`hardClear` 27/10、`clear_at_least` 93/38、`clear_tool_inputs` 47/14 已被 r755B 与服务端 context editing 吃掉，故只落"**投影可重放＋增量 checkpoint＋两条安全规则**"这一独有增量。提升层：**工作流**（修剪的可重放性与回滚边界）＋**可复用 Skill**（ci-context 的上下文账本）。触发词：投影重放、cache-ttl 标记、增量 checkpoint、31 delta、64 KiB、hard-clear 占位、首条 user 之前不修剪。

## §r1403C-3 · 空块清理要分"保前缀"与"保形状"两条路（来源：https://docs.openclaw.ai/reference/transcript-hygiene.md，25,430B，2026-12-17 r1403C 实拉；逐串命中 `opaque provider replay state` / `omitted-content placeholder` / `openclawDelivery.tts.text`）

- **★带签名的空文本逐字节保留，不带签名的才删**：**无签名**的空 user/assistant 文本块在重放时删除；**带提供方重放签名的空 assistant 文本要原样逐字节保留（含纯空白）**——它的作用是让后续推理仍落在原请求前缀与 item 顺序上，删了就掉缓存、错位。
- **★变空的回合分角色处理**：变空的 assistant 回合**直接丢弃，除非它持有不透明的提供方重放状态**；变空的 user 回合**补一条非空的 omitted-content 占位**保住形状；**工具结果文本（包括空块）一律保留**，交给各提供方传输层统一编码。
- **★只有推理的回合要剔，但先判成因**：只含 thinking/redacted-thinking 的回合，在「输出上限把回合截断」或「静默清理删掉了唯一的 NO_REPLY 文本」之后，才从内存重放副本里省略——目的是**防止隐藏推理并入后续 assistant 工具回合**；有可见文本、工具调用或未知内容块的回合不动，存储 transcript 不改。
- **★无可见输出的语音回合按语音文本重放**：一个既无可见文本也无工具调用、但记录了语音（`openclawDelivery.tts.text`）的 assistant 回合，把这段语音当作它的文本重放，后续回合才看得到答案。
- 判据：清理空块时必须先问"这条空块有没有签名/有没有不透明重放状态/是不是语音回合"，三个问题决定删、留、还是替换成占位。提升层：**模型**（前缀稳定性与推理边界）＋**工作流**（重放清理的判定顺序）。触发词：空块清理、byte-for-byte、opaque replay state、omitted-content 占位、NO_REPLY 静默清理、tts.text 语音回合。

## r1510A-4 · 用量有四个互不通兑的口径：会话快照、每消息页脚、跨会话面板、供应商配额窗口（来源：docs.openclaw.ai `reference/api-usage-costs`，11,789 字符，2026-12-21 r1510A 实拉；逐串命中 `These totals describe the available local session history, not a provider invoice or lifetime billing ledger` / `If the live session snapshot is sparse, `/status` recovers token/cache counters and the active model label from the latest transcript usage entry. Existing nonzero live values win over transcript data` / `Subscription-style OAuth/token and CLI runtimes show tokens only unless they supply compatible usage metadata plus an explicit local price` / `Missing dates count as zero-usage calendar days; they are not skipped to create a denser window` / `A `√` badge means square-root compression is keeping low-usage days visible` / `MiniMax's raw `usage_percent` / `usagePercent` fields report remaining quota, so OpenClaw inverts them; count-based fields win when present`）

- **★四个口径别混账**：`/status`＝当前会话快照＋最后一条回复的**估算成本**；`/usage full|tokens|cost|off`＝每消息页脚；Control UI Usage＝跨会话按 provider/model/agent/channel/token 类型拆分；`status --usage`/`channels list`＝**供应商配额窗口**（`X% left`）。面板自己写明：这些是**本地会话历史，不是供应商发票或终身账单**。
- **★快照稀疏时要"补"但别覆盖**：`/status` 在实时快照稀疏时从 transcript 最近一条 usage 记录补 token/缓存计数与模型名，**已有的非零实时值优先**；只有当存储总量缺失或更小时，prompt 级的 transcript 总量才可能胜出。
- **★订阅制/CLI 只能给 token**：OAuth 订阅与 CLI 运行时**默认只显示 token**，除非既提供兼容的 usage 元数据又显式配了本地价格；Claude CLI 无逐消息美元估算，`/usage full` 也显示不出成本。判据：报价前先问"这口径给的是 token 还是钱"。
- **★图表与缺口规则**：短窗口对比时**缺失日期按零使用日计入**，不许跳过缺失日期把曲线"拉密"；日轴用 `√` 压缩是为了让小用量日仍可见；同一 session ID 挂在**不同 agent** 下是两条独立记录，会话 reset 后分组历史仍可见；**缺价格的条目要显式告警**，不许静默当 0。
- **提升层**：工具（token/成本核算）／工作流（选口径再报数）。触发词：/status、/usage、usage footer、成本估算、配额窗口、token 统计、供应商账单、sqrt 压缩。
## r1512B-1 · 上下文窗口的第一杀手是"工具描述"，所以先限工具数量再谈压缩（来源：raw.githubusercontent.com/affaan-m/ECC/README.md，120,620 字符，2026-12-21 r1512B 实拉；逐串命中 `potentially reducing it to ~70k` / `Keep under 10 MCPs enabled` / `Keep under 80 tools active` / `does not disable context exhaustion`）
- **★量化现场：全开 MCP 会把 200k 窗口压到 ~70k**——被吃掉的是**每个工具的描述**，不是你的对话；所以"窗口不够"在长任务里常常不是对话太长，是工具装太多。
- **★两条硬上限当预算线**：每个项目 **MCP <10 个**、**活跃工具 <80 个**。超了就按"这个任务真的会用到的"关掉，别指望压缩器把工具描述省回来（工具描述是每轮都要付的固定成本）。
- **★过滤开关只作用于"自己生成的配置"**：`ECC_DISABLED_MCPS` 之类只过滤安装/同步流程产出的 MCP 配置，运行期真正关掉要落到客户端的 enable/disable 上，两者别混。
- **★成本告警与上下文告警要分开取舍**：订阅用户可以把"按 API 价折算的费用告警"关掉（对他没意义），但**上下文耗尽、范围蔓延、死循环三类告警必须留**——省的是噪音，不是护栏。
- **★并行即多窗口**：多 agent/多队友各自吃一份独立上下文，只在真正可并行（多模块、并行评审）时开；顺序任务用单个子代理更省。
- **提升层**：工具（MCP/工具数量预算）／工作流（先减工具再压缩）。触发词：窗口变小、70k、MCP 太多、工具数量、上下文预算、成本告警。

## r1513A-1 · 换会话要在「任务完成边界」而不是 token 水位：切前须落盘五件，新会话先读再动，且不得从旧对话推断批准（来源：GitHub `addyosmani/agent-skills` `skills/context-engineering/SKILL.md`，SHA `7c8084e595107679326e5beed531f2cd3a1a8b84`，2026-12-21 r1513-A 经 GitHub MCP 实拉）
- **★边界判据**：逐字「A fresh session is safe at a completed task boundary, not at an arbitrary token count.」→ 判据：按"上一个任务是否已收口"换会话，不按"窗口快满了"换；任务做到一半换会话，等于把"做到哪了"丢给下一个自己猜。
- **★切前五件必须落盘**：①已接受的**范围与决定**（写进 spec/plan，不留在对话里）；②当前**任务状态与下一个待办**；③**改过哪些文件 + 工作树状态**；④**验证命令与结果**；⑤**未决问题、风险、待批事项**。→ 判据：这五项里任何一项只在聊天记录里，换会话就丢。
- **★提交权限不随会话继承**：逐字「Do not infer approval from a previous conversation unless the durable artifact records it.」→ 上一个会话说过"可以提交"不算数，除非落成文件里的批准记录；否则保持工作树原样并注明"未提交"。
- **★新会话开工顺序**：先读规则→spec→plan→任务状态→再跑一次 `git status` 看真实工作树，**不要**凭上一段对话的叙述动手；记录里的验证基线缺失、代码已移动、或下一任务依赖该基线时，必须重跑验证。
- **★"外部编排器"不等于自治**：即使有 harness 自动退出/重启会话，也必须以产物与仓库状态为唯一事实源、保留人工审批门、区分"任务完成"与"进程崩溃"——进程活着不代表任务没丢。
- **判重**：库内 `重启边界` 6 处、`不推断批准` 0 处；本节增量为**五件落盘清单 + 批准不继承 + 新会话读序**。**提升层**：工作流（长任务交接）／可复用 Skill（可重启边界检查表）。触发词：restartable session boundary、五件落盘、不推断批准、git status 先读、进程崩溃≠任务完成。

## r1513A-2 · 上下文预算要按「先剪什么」的顺序做，压缩优于删除，任务关键内容放最后（来源：GitHub `addyosmani/agent-skills` `skills/context-engineering/SKILL.md`，SHA `7c8084e595107679326e5beed531f2cd3a1a8b84`，2026-12-21 r1513-A 经 GitHub MCP 实拉）
- **★剪枝优先级（先剪到后剪）**：①**过去失败的尝试与其错误输出**——只留结论；②**冗长的工具输出**（长 find、整页文件清单）——取完所需即剪；③**已达成的来回讨论**——决定一落地就剪；④**被替换掉的旧草稿**——一替换就剪，当前文件才是记录。逐字「keep the conclusion, not the journey」。
- **★到死都要保护的**：原始任务定义与关键约束、正在调试的那条错误/失败测试输出、正在编辑文件的当前版本、被要求强制执行的硬约束（鉴权、命名规范）。
- **★压缩而非删除**：逐字「Compress before dropping.」→ 删一段探索前先用一句话写结论（例：把 8 条调试消息压成"导入问题定位到 `src/lib/db.ts` 循环依赖，已把共享类型移到 `src/types/index.ts`"）；细节没了、决定还在，需要时这句话是回捞线索。
- **★顺序也有讲究**：逐字「Put the most task-critical content **last** in context.」→ 稳定规则/规格放最前，**当前任务材料放最后**（贴近生成点）；中间位置最容易被忽略（lost-in-the-middle，Liu et al., 2023）。
- **★量化红线**：非任务相关的上下文超 **~5,000 行**会明显失焦；单个任务的聚焦上下文目标 **<2,000 行**。→ 判据：不是"能塞多少"，而是"这段和当前任务有没有关系"。
- **判重**：`剪枝顺序` 0 处；库内已有 lost-in-the-middle（30 处）与折叠压缩概念，本节增量为**四级剪枝顺序表 + 保护清单 + 压缩模板 + 5k/2k 量化线**。**提升层**：工作流（每轮收尾剪枝）／可复用 Skill（剪枝顺序检查表）。触发词：剪枝顺序、keep the conclusion、压缩而非删除、关键内容放最后、5k 失焦、2k 聚焦。

## r1515B-2 · 审批/审阅请求要"只带待审对象"：不掺聊天历史与旧工具结果，重复拒绝也不升级为弹窗（来源：docs.openclaw.ai `releases/2026.12.13`，2026-12-22 r1515B 实拉，逐串命中 `Keeps chat history and earlier tool results out of automatic command reviews and stops repeated denials alone from triggering approval prompts`）

- **★审阅请求的上下文是攻击面**：把整段聊天历史和之前的工具结果塞进"命令自动审阅"的输入，等于让被审对象自己讲情——历史里的一句"请允许"就能把判定推向放行。规则：**审阅输入只包含待审命令本身（+必要的策略条款）**，历史与旧工具结果不进。
- **★"被拒多次"不是升级理由**：连续被拒只说明这个动作不合适，不能因为次数多就弹出人工审批（弹窗疲劳会把人训练成点"同意"）。规则：**升级条件只能是"风险性质变化"，不是"重试次数"**。
- **★两条要同时写**：输入最小化（少给说服材料）+ 拒绝不升级（不给压力通道），否则单做一条都会被另一条绕过。
- **提升层**：工作流（审批请求构造与升级判据）／可复用 Skill（审阅输入白名单）。触发词：自动命令审阅、审阅输入、带历史去审、重复拒绝弹窗、approval fatigue、denial escalation。

## r1515C-1 · 压缩保留项要由系统强制注入"硬事实"：读过/改过的文件路径不靠模型自觉写进摘要（来源：docs.openclaw.ai `releases/2026.12.11`，2026-12-22 r1515C 逐站重拉后深挖子页，逐串命中 `Keeps paths to files your agent read or changed in the chat summary across repeated compactions, even when the model leaves them out` / `Long file lists can still be omitted when space is limited`）

- **★模型摘要会漏掉最不能漏的东西**：多轮压缩后，"改过哪些文件"这类**硬事实**最容易被写成"修改了相关配置"。规则：把"本会话读过/写过的路径集合"作为**系统侧保留字段**直接注入摘要，不由模型决定要不要写。
- **★为什么必须是系统注入**：路径是**可执行事实**（下一步要改哪个文件、回滚要动哪几个），一句模糊描述就让人重新翻日志；而模型的摘要目标是"讲清楚"，不是"留住坐标"。
- **★要有溢出策略，不是无限长**：清单过长时按"最近改动 > 只读 > 早期"截断，并明确写出"已省略 N 条"——**省略要可见**，否则读者以为这就是全部。
- **★同一条纪律可推广**：凡是"后续动作要精确依赖"的字段（路径、ID、URL、命令、阈值）都属于强制保留项；"理解、意图、结论"才交给模型自由压缩。
- **提升层**：工作流（压缩保留字段清单）／可复用 Skill（硬事实 vs 叙述的分层）。触发词：文件路径清单、压缩后遗忘、模型漏写、强制保留字段、省略要可见、hard facts in summary。

## r1516C-1 · 溢出判定用"实测复用"而不是每轮重估：模型路由与固定前缀不变才可复用，变一个字就重测（来源：docs.openclaw.ai `releases/2026.12.2`（35,302 字符），2026-12-22 r1516C 实拉；逐串命中 `Prevents false context-overflow errors and unnecessary compaction at the start of a turn by reusing the last measured request size when the session keeps the same model route and pinned prompt prefix`）

- **★每轮重新估"这个请求有多大"会误判**：估算一偏，就出现**假溢出**（明明放得下却去压缩）和**无谓压缩**（把可用历史压掉、丢事实、还可能引来重试）。官方做法是：同一会话里**复用上一次的实测请求大小**作为本回合判定基准。
- **★复用只有两个前提，缺一即重测（硬条件，不是建议）**：① **模型路由不变**（同一模型、同一端点）；② **固定前缀不变**（system prompt / 工具定义 / pinned prefix 一字不改）。改配置、换模型、动一个空格 → 前缀哈希变化 → 立刻失效重测。
- **★用哈希判"前缀有没有变"，不要用"我觉得没改"**：把固定部分的规范化文本取哈希存进会话状态，每回合比对；哈希一致才允许复用测量值。
- **★代价不对称，所以宁多重测**：误判溢出 → 无谓压缩（丢事实 + 可能重跑）；漏判溢出 → 请求失败后补救。省一次测量的收益远小于误判损失 → **条件不满足就老老实实测一次**。
- **提升层**：工作流（判定基准的复用条件）／工具（前缀哈希 + 测量值缓存）。触发词：假溢出、无谓压缩、复用实测、请求大小、pinned prompt、前缀哈希、测量失效。

## r1516C-2 · 压缩的不可压集合与顺序：待处理输入不许丢、固定提示不许压，压完仍超要显式失败（来源：docs.openclaw.ai `releases/2026.12.2`，2026-12-22 r1516C 实拉；逐串命中 `Lets long chats resume on models with small context windows when conversation history pushes the request over the limit by summarizing more of the older conversation without dropping the pending message` / `Recovery can still fail if the fixed prompt or pending input leaves too little room`）

- **★先划"不可压集合"，再谈压多少**：① **本次待处理的那条输入**（用户刚提交的消息/待执行指令）——压掉它等于换了任务；② **固定提示词与工具定义**——压了就是改契约。可压的只有"更早的对话历史"。
- **★顺序写死成一条链**：压最老的历史 → 仍超 → 继续多压历史（可多轮）→ 仍超 → **显式失败**。不许为了"让请求发出去"而截断 pending 输入或掐掉工具定义。
- **★失败必须报"是谁占满了"**：区分"固定开销本身已超限"（换模型/缩工具）与"待处理输入本身太大"（拆分输入），否则用户只会无脑重试同一句。
- **★判据**：压缩前后各记一份账 `{fixed_tokens, pending_tokens, history_tokens, budget}`；只要 `fixed+pending > budget`，压缩就是白做，应当直接报错而不是压缩历史浪费一轮。
- **提升层**：工作流（压缩顺序与失败分支）／可复用 Skill（上下文预算四分量账本）。触发词：不可压集合、pending 不许丢、固定提示超限、压完仍超、预算四分量、显式失败。

## r1519A-3 · harness 横向比要双轴：分数与输入 token 一起报，省 token 不等于更强（来源：同上 `a-better-harness-can-unlock-smaller-models`，2026-12-22 r1519A 实拉；逐串命中 `within 0.79 percentage points of Prime Agent, while using 54% fewer input tokens (8.06 million versus 17.48 million)` / `OpenCode used fewer tokens at 6.38 million, but scored 75.40%` / `Token volume alone did not explain performance` / `Harness design changed how productively each model used its context`）

- **★单看 token 会把"省"当成"好"**：同模型下 8.06M 输入 token 拿 84.13%、17.48M 拿 84.92%（差 0.79pp）；但 6.38M 的 OpenCode 只有 75.40%——最省的那个最差。
- **判据**：比两版 harness／两版提示，至少并排报"分数 + 输入 token"两列（更好：每百万输入 token 的通过率）；只报一列等于没比。
- **解释**：差别不在用量而在**上下文的生产率**——同样一段历史，有的 harness 把它变成可执行状态，有的只是堆着占位。
- **提升层**：工作流（对比实验的报告口径）／工具（token 计量与分数同表）。

## r1520C-1 · 成本按"每成功任务"记，不按 token 账单：分子含全部失败与返工，分母只算达标产物

- **来源**：Dify《Beyond the Token Bill: Tracking Real AI Agent Costs and Value》`https://dify.ai/blog/beyond-the-token-bill-tracking-real-ai-agent-costs-and-value`（121,398 B，2026-12-22 r1520C 实拉；逐串命中 `Cost per successful task = Total cost of all attempts ÷ Number of successful tasks` / `the numerator includes the cost of every attempt within a defined task cohort, including failed runs, retries, and required human review` / `the denominator counts only the tasks that meet an agreed business standard` / `a workflow can be marked as successful while still producing an inaccurate or unusable answer` / `Switching to a lower-priced model ... if that cheaper model triggers repeated retries ... your total cost per completed task actually goes up` / `label it estimated model cost per successful task`）
- **★口径公式**：`每成功任务成本 = 该任务群全部尝试的总成本 ÷ 达标任务数`。分子含失败运行、重试、必要的人工复核；分母只数符合事先约定标准的任务（如"审批通过的记账条目""已解决的工单"）。
- **★"运行成功"不等于"结果可用"**：工作流可以状态成功、却给出不可用的答案；按 run 计成本会把这类"成功但白干"算成高效。
- **★换便宜模型可能更贵**：单价降了，但重试变多、参数传错、人工重写增加，**每成功任务成本反而上升**。→ 判据：比较模型/方案只能用每成功任务成本，不能用单价或 token 单价。
- **★口径必须标注范围**：只算模型估算成本 ⇒ 写 `estimated model cost per successful task`；把基建与人力也算进去 ⇒ 另标一档。混着比，等于把成本从 token 转移到人身上还说降本。
- **★同群同时段同范围才可比**：任务群、时间窗、成本范围三者任一不同，比较无效。
- **判据**：报"降本"时必须同时给分子分母（尝试总成本、达标任务数）；只给总 token 或月账单的降本结论不成立。
- **提升层**：工作流（成本核算口径）／可复用 Skill（降本验收模板）。触发词：每成功任务成本、cost per successful task、失败重试成本、人工复核成本。

## r1522C-3 · 定时任务的固定开销与"run 间隔"绑死：两次 run 间隔超过缓存 TTL，每轮都要重写一遍前缀缓存（来源：同上 WaytoAGI 常驻 Agent 架构分析 1.2 关键数字表（747,605 B，2026-12-22 r1522C 实拉；逐串命中 `5 分钟 / 1 小时 prompt cache 的两档 TTL` / `两次 run 间隔超过 TTL 时，固定开销要重新写缓存` / `memory store 单条上限 100 KB、每个 store 1 万条、每个 session 最多挂 8 个` / `scheduled deployment 实际触发时间抖动 15%（5 秒–9 分钟）`）；与 §r1522B-2（节点级最小重跑）非同轴）

- **★排期节奏要和缓存 TTL 对齐**：前缀缓存有 5 分钟与 1 小时两档；**间隔一旦超过 TTL，下一轮就得把整段固定前缀重新写一次**。→ 判据：每小时一次的任务，配 5 分钟 TTL 等于每轮全额付费；要么把间隔压进 TTL，要么选 1 小时档，要么把固定前缀缩到最小。
- **★"固定开销"要单独记账**：长系统提示、工具清单、知识库前缀这类每轮都发的内容，是缓存的成本项而非内容项。→ 判据：优化 token 时先看"每轮不变的那部分"占多少；它越大，缓存失效一次的代价越高。
- **★排期抖动是常态，别把精确时刻写进逻辑**：定时触发的实际时间存在约 15% 的抖动（实测区间 5 秒–9 分钟）。→ 判据：任务里写"必须 09:00:00 整点取数"必然偶发失败；改成"取最近一个已完成的时间窗"。
- **★记忆仓也有硬上限，超了要分段**：单条 100 KB、每仓 1 万条、每会话最多挂 8 个仓。→ 判据：把长文整段塞进一条记忆会直接撞上限；按主题分仓、单条写要点，才是可持续的用法。
- **提升层**：工具（缓存档位与间隔设计）／工作流（排期与抖动容忍）／可复用 Skill（定时任务成本自查三问：间隔 vs TTL、固定前缀多大、时间窗是否依赖精确时刻）。触发词：prompt cache TTL、5 分钟、1 小时、固定开销重写、排期抖动、15%、记忆仓上限 100 KB。

## r1523A-2 · 工具结果清理的四条硬约束：不能直接删节点、关键工具要白名单、保护窗要盖住并行返回、已清 ID 必须持久化（来源：WaytoAGI 知识库《Agent 上下文工程指南》`https://www.waytoagi.com/kb/ai-agents/agent-context-engineering-guide`（431,916 B 原始页，2026-12-22 r1523A 实拉；逐串命中 `主流模型接口严格要求每一条 tool_use 后面必须紧跟对应的 tool_result，删掉节点会当场触发协议配对报错` / `只在每次发送推理请求前动态投影出一份瘦身视图，把过期 tool_result 的正文原位替换成 [cleared] 占位符，同时保留原本的 tool_use 调用参数留痕` / `负责加载项目背景的 memory 工具一旦被当作普通旧输出替换成 [cleared]，Agent 刚读进窗口的关键上下文就会瞬间消失，必须加入白名单永久豁免` / `超过了 keep = 3 的保护窗，引擎也必须强制护住最后一条消息里刚刚返回的全部 tool_result` / `把已清理过的工具 ID 持久记下来` / `一轮清、一轮复生` 的缓存抖动 / `clear_thinking → clear_tool_uses → compact` 从轻到重 / `compaction 锚点只活在当前会话的内存里` / `把触发水位抬高到显著大于单批最大工作集`）；全库 `[cleared]` 0 · `clear_threshold` 0 · `keep = 3` 0）

- **★不能删节点，只能"投影"**：tool_use 与 tool_result 必须成对出现，直接删历史元素会触发协议配对报错。正确做法是**本地保留完整对话，发请求前投影一份瘦身视图**，把过期 tool_result 正文原位替换成占位符（如 `[cleared]`），但**保留 tool_use 的调用参数留痕**——让模型记得"这份文件已经读过"，避免重复调用。
- **★白名单豁免**：加载项目背景/记忆的工具输出不能被清，否则刚进窗口的关键上下文瞬间消失。→ 判据：清理规则必须按"工具语义"分类，而不是按"新旧"一刀切。
- **★保护窗要覆盖"最后一条消息里的全部并行返回"**：并行调 4 个工具、keep 只有 3 时，仍要强制护住最新那条消息里所有 tool_result，保证模型至少完整看过一次。
- **★清理状态必须持久化，否则"一轮清、一轮复生"**：第 7 轮清理后窗口回落，第 8 轮若只看水位不清理、又从本地存档发原文，旧的大段工具结果会"复活"，把刚写热的缓存再打碎。→ 判据：记住已清过的工具 ID，此后按 ID 跳过，而不是每次重新判断。
- **★双闸门：水位只是进入评估区，收益阈值才决定动手**：`trigger`（触发水位）+ `clear_threshold`（最小清理收益）；只按水位清会在每一两轮掀翻前缀缓存，重算成本远高于省下的输入费。
- **★清理顺序从轻到重**：先清旧思考块（`clear_thinking`）→ 再清旧工具正文（`clear_tool_uses`）→ 最后才做全局语义压缩（`compact`）。能靠零模型调用、无信息损耗的清理压回安全区，就不要触发昂贵且有损的压缩。
- **提升层**：工具（投影视图与清理状态）／工作流（双闸门与清理顺序）／可复用 Skill（清理规则四查）。触发词：tool_result 配对、[cleared]、投影视图、白名单豁免、keep 保护窗、并行返回、clear_threshold、clear_thinking、一轮清一轮复生。

## r1523C-4 · 换执行体（换 harness/换模型）要按"原生会话 ID + 进度游标"增量续接，别开会话重放历史（来源：同上《如何从零构建多智能体编排器》`https://www.waytoagi.com/kb/ai-agents/build-multi-agent-orchestrator`，2026-12-22 r1523C 实拉；逐串命中 `第 6 轮最朴素的做法是打开一个新的 Codex 会话，从头重放第 1–5 轮` / `Codex 在第 1–3 轮建立的提示词缓存被完全失效，于是你要再次支付完整的 token 成本` / `更糟的是，Codex 在第 1–3 轮通过工具调用查看过的所有文件内容都没了。它必须把整个代码库重新读一遍` / `记录每个底层 harness 的原生会话 ID（Codex、Claude Code 等），并配有一个游标，标记已同步到该会话的最后一轮` / `发现 Codex 的原生会话已经同步到第 3 轮，于是意识到只缺第 4、5 轮。因此它复用原本的 Codex 原生会话，把缺失的两轮作为增量追加进去` / `要留意提示词缓存的 TTL（通常为几分钟到一小时，取决于服务商）`）

- **★同一个任务里交替用不同执行体时，天真的做法是"新会话重放历史"**，代价两笔：前缀缓存全部作废（整段历史按新输入重算），以及此前工具读过的文件内容全部消失（要重读整个仓库）。
- **★正确做法：记 (harness, 原生会话 ID, 已同步到第 N 轮的游标)**。切回某个 harness 时查表 → 它同步到第 3 轮 → 只把第 4–5 轮作为增量追加进原会话，复用其缓存与工具记忆。
- **★必须看缓存 TTL**：通常几分钟到一小时，超时后续接等于重新冷启动，此时"续接"与"重放"成本接近，应直接开新会话并只带上必要落盘产物。
- **★判据（要不要续接）**：距上次该 harness 活跃 ≤ TTL 且有落盘进度 → 增量续接；否则 → 新会话 + 读进度文件，不重放对话。
- **★提升层**：工作流（跨执行体交接）／可复用 Skill（会话-游标登记表）。触发词：原生会话 ID、进度游标、增量续接、缓存 TTL、重放历史、重读仓库。

## r1524A-5 · 压缩之前先把进度写成"结构化笔记"：跨窗口的连贯性靠 NOTES 而不是靠摘要（来源：WaytoAGI 转载 Anthropic《Effective context engineering for AI agents》`https://www.waytoagi.com/kb/ai-agents/effective-context-engineering-ai-agents`（2026-12-22 r1524A 实拉；逐串命中 `结构化笔记，或称智能体记忆，是一种让智能体定期将笔记持久化到上下文窗口之外的内存中的技术。这些笔记会在之后的某个时间点被重新拉回上下文窗口` / `就像 Claude Code 创建待办清单，或者你的自定义智能体维护一个 NOTES.md 文件` / `跟踪诸如"在过去 1,234 步中我一直在 1 号道路训练我的 Pokémon，皮卡丘已升了 8 级，目标是 10 级"这样的目标` / `在没有任何关于记忆结构的提示下，它会绘制已探索区域的地图，记住自己解锁了哪些关键成就，并维护战斗策略的战略笔记` / `在上下文重置后，智能体会读取自己的笔记，继续长达数小时训练序列或地牢探索` / `先从最大化召回率入手……再通过消除多余内容来迭代提升精确率`）；全库 `结构化笔记` 0 · `NOTES.md` 仅 2 处泛提，与 §r1523A-3（工具结果清理）分工：那条管"删什么"，本条管"删之前先把什么落盘"）

- **★笔记的内容形态**：不是"总结一下进度"，而是**可续跑的计数与目标**（"过去 1,234 步在 1 号路训练、皮卡丘 8 级、目标 10 级"）、**已探索边界**（地图）、**已解锁成就**、**策略结论**（哪种打法对哪类对手有效）。→ 判据：笔记读回来能直接决定"下一步做什么"，才算合格；"已做很多工作"这种概括等于没写。
- **★写笔记的时机**：定期写、且在**压缩/重置之前**写。→ 判据：等压缩触发才想起来记，关键细节已经进摘要器了。
- **★压缩提示词的调优顺序**：**先最大化召回**（能抓到的相关信息尽量都抓到），**再迭代精确率**（删冗余）。→ 先压精确会把"当时看不出重要、后面才关键"的细节永久丢掉，且无从发现。
- **★最安全、最轻的压缩是先清工具结果**，而不是先动决策与结论——工具原文在历史深处重复出现的价值最低。
- **提升层**：工作流（长任务连贯性）／可复用 Skill（NOTES 模板：计数/目标/边界/成就/策略）。触发词：结构化笔记、NOTES.md、跨上下文重置、续跑计数、先召回后精确、定期落盘。

## r1526B-2 · 用量事件是"单次请求快照"不是增量：覆盖不求和、缺失≠0、未定价≠0、partial 不可计价（来源：GitHub `1jehuang/jcode`·`docs/HARNESS.md`「Reading bridge usage events」，SHA `2933e0a5e464319b7811ec21697e33378cb80dcf`，2026-12-22 r1526B 经 GitHub MCP 重新实拉；逐串命中 `token_usage is a snapshot of the latest provider request, not a delta or a running turn total` / `Replace live counters rather than summing events: providers may revise their counts while streaming` / `Cache counters are provider-specific. OpenAI includes cache reads in input, while Anthropic reports reads and writes separately` / `Do not add those counts to the write total` / `Missing counters are unknown, not zero` / `An absent price is not zero` / `{"status":"partial"} means the snapshot is incomplete or ambiguous` / `Do not price them` / `prompt_tokens is the full prompt for this request, including reads and writes exactly once` / `Each requires complete, non-overflowing coverage of its metric across all recorded assistant rounds`）

- **★快照用"覆盖"不用"累加"**：一个回合里多次请求各发一条 `token_usage`，UI 必须**覆盖**当前显示值；把事件当增量相加，价格与 token 会按请求数翻倍。原文点名"provider 在流式过程中会修正计数"，所以旧值本来就会被改写。
- **★缓存口径按 provider 分叉，不能合并计算**：OpenAI 把 cache read 算进 `input`，Anthropic 单列 reads/writes；`cache_write_ttls` 把写入拆成 5 分钟/1 小时两档，且**不能把这些再计入写入总量**。判据：跨 provider 汇总前先问"这一项是否已被包含在上一层"。
- **★三种"没有值"要分开**：缺字段＝未知（不是 0）；`unpriced`＝provider 没给可用价（不是 0）；`partial`＝快照不完整（含零占位，**禁止定价**）。把"未知"当 0，会把成本报表做平。
- **★总量要求"完整覆盖"才成立**：历史里的 turn 总计要求该指标在所有助手回合上完整且不溢出；远程 agent 只报最后一轮，所以那一轮可以计价但**整回合总量缺失**。判据：总额缺失时输出"未覆盖"而不是把已覆盖部分当总额。
- **★优先用 `prompt_tokens` 而不是从模型名反推计费路径**：它是本次请求的完整提示（读+写各算一次）；靠模型名猜"是否走缓存"是最常见的错账来源。
- **判重**：与 `ci-context` 既有条（压缩/预算/缓存命中率）不同轴——那条管"怎么省"，本条管**计量事件的读法**；全库 `token_usage` 0、`unpriced` 0、`cache_write_ttls` 0。
- **提升层**：工具（用量面板/成本核算口径）／工作流（跨 provider 汇总纪律）。触发词：token_usage snapshot、replace not sum、unknown≠zero、unpriced、partial、cache_read in input、prompt_tokens。

## r1527A-2 · 用量报表的会计口径：provider 端点直读不估算、超时即 partial、fork 只计自身

- **账单只认 provider 端点，绝不本地推算**：`It never estimates provider billing. Session token counts and estimated costs are separate and come from your local session logs`；provider 用量缓存 60 秒，可调。
- **报表有硬超时**：最多等 10 秒，超时后标 partial ——`Partial totals are not complete billing totals`；正确做法是缩小日期范围或只选单个会话重跑，而不是拿 partial 当账单。
- **归属按会话创建者**：`groups usage by session creator, not by turn participant or provider account`；没记录创建者的会话单列为一行，别硬塞给某个账号。
- **哪些回合不算**：中止/回退/放弃的回合在移出 transcript 后不计；fork 会话**只计自身回合**（`On SQLite, a forked session counts only its own turns`，旧版本会把复制过来的历史重算一遍，升级后首次全量刷新修一次）；删除与冷存会话保留已计总数。
- **三种"零"要分开**：`unpriced` 是没有已知价格（记录到的 0 成本仍显示 0）、`no summary yet` 是还没有汇总、`unavailable` 是等不到汇总；把三者混成一个 0 就是算错账。
- **降级不重算**：`If you downgrade and an older version counts copied history again, upgrading again does not repeat the repair`。

来源：docs.openclaw.ai《Usage tracking》`https://docs.openclaw.ai/concepts/usage-tracking`（306,646 B，2026-12-22 r1527A 实拉）。

## r1527B-2 · 上下文上限是"压缩预算"不是发送上限：有效值取 min(模型窗, 会话上限)

- **有效预算 = min(模型上下文窗, 会话上限)**：没有会话上限时用全局 `max_context_tokens` 顶上；全局 `0` 表示按模型窗不设限；会话覆盖可升可降但**永不超过模型窗**；传 `0`/`null` 清回全局默认。
- **上限是压缩预算，不是出站 token 硬限**（`The ceiling is a compaction budget, not an exact outbound token limit`）；要真的压一次得显式调 `compact`。
- **降上限不打断在跑的回合**：`Lowering the ceiling does not interrupt the active request or immediately rewrite the transcript`，新阈值对后续请求生效；运行中改上限会等会话锁但不阻塞连接的读请求。
- **覆盖随会话持久化**：存进会话、重启恢复；老会话没这个字段就继承全局；换模型只重算预算、不丢覆盖。fork/transfer 子会话拿独立副本。
- **渲染上下文表要用 `effective_budget`**：live `token_usage` 事件带这个字段，`allowing clients to render a context meter without treating the model's full window as the active compaction budget` —— 把满窗当预算会误报"还剩很多"。

来源：GitHub `1jehuang/jcode`·`docs/HARNESS.md`（SHA `2933e0a5e464319b7811ec21697e33378cb80dcf`，2026-12-22 r1527B 经 GitHub MCP 实拉）。

## r1528A-1 · 裁剪投影的持久化与边界（在 §r1083B 双门控之上只补增量）

前置：门控水位、`clear_at_least`、保住最近 3 个工具调用、先清后压、deny 名单已在 §r1083B 写清，不重复。本条只补它没写的三件"边界事"：

- **★超长结果不是删、是掐两头留中间窗口**：`results over 4,000 characters keep their first and last 1,500 characters`。→ 判据：几千字符的结果整条清掉，省下的 token 抵不上一次缓存重写；留首尾才能保住结论与报错行。
- **★投影要能跨重启回放，且增量有封顶**：改动按增量记录，`a full checkpoint after at most 31 deltas or before accumulated delta payload reaches 64 KiB` 就压成一次全量检查点；重启/换运行时回放到最近的检查点。跨这种格式变更回滚时要先备份（`preserve a backup when rolling back across this format change`），老运行时读不了"最后一个全量检查点之后的增量"。→ 判据：只写"投影存在内存里"的方案，重启后要么重建要么失效。
- **★图片块不参与裁剪，别用标记替换已发出的图**：`Replacing an already-sent image with a cleanup marker changes the prompt prefix and discards the provider's cached context`；旧图由压缩/历史窗口负责。另两条硬线：最近 3 个 **assistant 回合**整段不剪、会话首条用户消息之前不剪（保 bootstrap 上下文）。→ 判据：图与"开场读进来的背景"是裁剪的两块禁区，动了就丢缓存或丢前提。

来源：docs.openclaw.ai `concepts/session-pruning`（252,985 B，2026-12-22 r1528A 重拉，以上英文串逐字命中）。

## r1528A-2 · 压缩的三处止损与告警（在 §r1503B-1 十段检查点之上只补增量）

前置：十段结构、`(none)`、6,000 预算、1.5 倍重写、消息编号引用、20k 原样尾段已在 §r1503B-1，不重复。本条只补"什么时候压、压不动怎么办、压残了怎么告警"：

- **★触发线是两条取小**：`min(窗口 85%, 窗口 − 输出预留)`；历史侧还有一道 `80% of its 16 MiB or 10,000-entry load limit` 的装载上限，用**存下来的会话**算而不是只看给模型看的那份。指令与工具本身占满时，缩短对话救不了——别把"压不动"误判成"压得不够"。
- **★超限只压一次、只重试一次**：provider 报 too large 时压一次重发一次，第二次还失败就报错，不做第三轮。失败要么报 provider 错误、要么报 context limit；**重开会话修不了 provider 侧错误**（如余额不足），别用"新建会话"当万能解。
- **★压残必须显式告警，三种都算降级**：缺标题/引用不存在的消息/为塞进预算丢过老消息 → 一定发警告，老历史缺失时明确说"保存的历史没被删，请重发关键细节"。判据：静默产出一份看着完整的摘要，比报错更危险。
- **★原请求本身太大时的降级顺序是固定的**：图片换占位 → 压最老的工具结果 → 大参数换占位 → 才考虑丢更老消息；**存下来的会话保留完整参数**。摘要请求也各只给一次重写机会，且每次都要记用量回执（只进账本，不进模型上下文）。
- **★冷回来的两条路**：末次请求 ≥150,000 token 且缓存还热 → 空闲期预写检查点；缓存已冷且没有就绪检查点 → 用"有界回看"（只在能砍掉 ≥15% 历史时才用），不压也不重放全量。

来源：docs.openclaw.ai `concepts/compaction`（267,901 B，2026-12-22 r1528A 重拉，以上英文串逐字命中）。

## r1529A-1 · 工具结果折叠的三条铁律：只改 content、折一次就冻住字节、别把预算数字写进消息（承接 §r1488A-2 四钩契约，只补工具循环这一段）

- **允许折叠的范围窄到只有"当前轮工具结果的 content"**：引擎开 `info.activeTurnProjection: "tool-results"` 后，`assemble()` 收到"历史 + 当前轮"，预算覆盖整个返回视图；返回时当前轮必须**放在最后且顺序不变**，且**只能替换它工具结果的 `content`**——任何其他改动都会被拒，该请求改为"未装配发送 + 一条警告"（`Any other change is refused, and that request is sent unassembled with a warning`）。→ 判据：想顺手改一条 assistant 消息或调顺序，等于让这一轮白折叠。
- **每条结果只折一次，之后必须返回同样的字节**：`Fold each result once and return the same bytes afterward. Changing output that an earlier request carried rewrites the cached prompt prefix.` → 判据：同一份工具输出在两轮里折出不同摘要 = 缓存前缀被重写，省钱变费钱；要改就新起会话，别在旧前缀上动刀。
- **预算/计数类数字不许进消息正文**：`Do not put budget numbers into the messages, or each request breaks the provider prompt cache.`（`tokenBudget` 一次轮内每次请求都可能变）。→ 判据：把"已用 3,120 / 8,000 token"写进可见文本，就等于每轮主动作废缓存。
- **`ownsCompaction: false` 不等于回落到内置压缩**：此时 `/compact` 与溢出恢复仍会调你的 `compact()`，写个空实现会把这两条通道废掉（官方原话 `A no-op compact() is unsafe for a non-owning engine`）。要么自己实现并置 `ownsCompaction: true`，要么在 `compact()` 里 `delegateCompactionToRuntime(...)`。
- **压不动要认账**：`budget.compactionDeclined` 表示本轮早先请求的压缩什么也没压掉，此后本轮忽略 `requestCompaction`；未执行的请求要在每次 assembly 继续带 flag 直到 `compact()` 真跑（pre-turn assembly 不看该 flag）。
- 与 §r1528A-2 分工：那条管"什么时候压、压不动怎么告警"，本条管"工具结果这一层怎么折才不毁缓存"。

## r1530A-1 · 回到某条消息要把"三元组"给全：锚点读不传偏移、找不到就给空不给最新尾部、会话身份对不上直接拒 · 来源：concepts/session-search，r1530 实拉

- **★检索结果不是"能打开"，是"能原样回到那一段"**：一次检索命中要同时拿到 `sessionKey` + `messageId` + `sessionId` 三样，缺一不可地一起交给历史读取接口；只拿 key 打开的是"该会话最新尾部"，不是命中的那一句。判据：**搜索结果里必须带定位三元组**，只返回文本摘录的检索等于让模型凭记忆复述。
- **★锚点读与分页读是两种调用，不许混参数**：用锚点定位时不传 `offset`；锚点读用 `limit` 控制前后各取多少条。判据：**"锚点 + 偏移"意味着两个坐标系叠加**，实现里必然出现"从锚点往前数 N 条遇到文件头"这类错位。
- **★找不到就给空，不许回落成最新尾部**：消息不存在、或不在当前会话路径上，返回空历史；`sessionId` 不属于该 `sessionKey` 直接拒绝。判据：**"找不到就拿最新的顶上"是静默错位**——模型会拿另一段对话当证据往下推，而且完全看不出来。
- **★方向游标要能跨过大消息，且不许谎报到底**：相邻消息很长时，游标继续推进而不是跳过它、也不提前报"没有更多历史"；反过来，为了守住源字节上限可以少返回几条。判据：**"少了"和"到底了"是两件事**，前者要能被继续翻页纠正，后者一错就是永久截断。
- **提升层**：工具（检索结果的定位契约）/ 工作流（检索→回填上下文）。触发词：sessionKey messageId sessionId、omit offset with an anchor、empty history not newest tail、sessionId not belong、false end of history、byte limit fewer messages。

## r1523A-3 · 工具结果清理的四条硬约束：不能直接删节点、关键工具要白名单、保护窗要盖住并行返回、已清 ID 必须持久化（来源：WaytoAGI 知识库《Agent 上下文工程指南》`https://www.waytoagi.com/kb/ai-agents/agent-context-engineering-guide`（431,916 B 原始页，2026-12-22 r1523A 实拉；逐串命中 `主流模型接口严格要求每一条 tool_use 后面必须紧跟对应的 tool_result，删掉节点会当场触发协议配对报错` / `只在每次发送推理请求前动态投影出一份瘦身视图，把过期 tool_result 的正文原位替换成 [cleared] 占位符，同时保留原本的 tool_use 调用参数留痕` / `负责加载项目背景的 memory 工具一旦被当作普通旧输出替换成 [cleared]，Agent 刚读进窗口的关键上下文就会瞬间消失，必须加入白名单永久豁免` / `超过了 keep = 3 的保护窗，引擎也必须强制护住最后一条消息里刚刚返回的全部 tool_result` / `把已清理过的工具 ID 持久记下来` / `一轮清、一轮复生` 的缓存抖动 / `clear_thinking → clear_tool_uses → compact` 从轻到重 / `compaction 锚点只活在当前会话的内存里` / `把触发水位抬高到显著大于单批最大工作集`）；全库 `[cleared]` 0 · `clear_threshold` 0 · `keep = 3` 0）

- **★不能删节点，只能"投影"**：tool_use 与 tool_result 必须成对出现，直接删历史元素会触发协议配对报错。正确做法是**本地保留完整对话，发请求前投影一份瘦身视图**，把过期 tool_result 正文原位替换成占位符（如 `[cleared]`），但**保留 tool_use 的调用参数留痕**——让模型记得"这份文件已经读过"，避免重复调用。
- **★白名单豁免**：加载项目背景/记忆的工具输出不能被清，否则刚进窗口的关键上下文瞬间消失。→ 判据：清理规则必须按"工具语义"分类，而不是按"新旧"一刀切。
- **★保护窗要覆盖"最后一条消息里的全部并行返回"**：并行调 4 个工具、keep 只有 3 时，仍要强制护住最新那条消息里所有 tool_result，保证模型至少完整看过一次。
- **★清理状态必须持久化，否则"一轮清、一轮复生"**：第 7 轮清理后窗口回落，第 8 轮若只看水位不清理、又从本地存档发原文，旧的大段工具结果会"复活"，把刚写热的缓存再打碎。→ 判据：记住已清过的工具 ID，此后按 ID 跳过，而不是每次重新判断。
- **★双闸门：水位只是进入评估区，收益阈值才决定动手**：`trigger`（触发水位）+ `clear_threshold`（最小清理收益）；只按水位清会在每一两轮掀翻前缀缓存，重算成本远高于省下的输入费。
- **★清理顺序从轻到重**：先清旧思考块（`clear_thinking`）→ 再清旧工具正文（`clear_tool_uses`）→ 最后才做全局语义压缩（`compact`）。能靠零模型调用、无信息损耗的清理压回安全区，就不要触发昂贵且有损的压缩。
- **提升层**：工具（投影视图与清理状态）／工作流（双闸门与清理顺序）／可复用 Skill（清理规则四查）。触发词：tool_result 配对、[cleared]、投影视图、白名单豁免、keep 保护窗、并行返回、clear_threshold、clear_thinking、一轮清一轮复生。

## r1524A-3 · 压缩之前先把进度写成"结构化笔记"：跨窗口的连贯性靠 NOTES 而不是靠摘要（来源：WaytoAGI 转载 Anthropic《Effective context engineering for AI agents》`https://www.waytoagi.com/kb/ai-agents/effective-context-engineering-ai-agents`（2026-12-22 r1524A 实拉；逐串命中 `结构化笔记，或称智能体记忆，是一种让智能体定期将笔记持久化到上下文窗口之外的内存中的技术。这些笔记会在之后的某个时间点被重新拉回上下文窗口` / `就像 Claude Code 创建待办清单，或者你的自定义智能体维护一个 NOTES.md 文件` / `跟踪诸如"在过去 1,234 步中我一直在 1 号道路训练我的 Pokémon，皮卡丘已升了 8 级，目标是 10 级"这样的目标` / `在没有任何关于记忆结构的提示下，它会绘制已探索区域的地图，记住自己解锁了哪些关键成就，并维护战斗策略的战略笔记` / `在上下文重置后，智能体会读取自己的笔记，继续长达数小时训练序列或地牢探索` / `先从最大化召回率入手……再通过消除多余内容来迭代提升精确率`）；全库 `结构化笔记` 0 · `NOTES.md` 仅 2 处泛提，与 §r1523A-3（工具结果清理）分工：那条管"删什么"，本条管"删之前先把什么落盘"）

- **★笔记的内容形态**：不是"总结一下进度"，而是**可续跑的计数与目标**（"过去 1,234 步在 1 号路训练、皮卡丘 8 级、目标 10 级"）、**已探索边界**（地图）、**已解锁成就**、**策略结论**（哪种打法对哪类对手有效）。→ 判据：笔记读回来能直接决定"下一步做什么"，才算合格；"已做很多工作"这种概括等于没写。
- **★写笔记的时机**：定期写、且在**压缩/重置之前**写。→ 判据：等压缩触发才想起来记，关键细节已经进摘要器了。
- **★压缩提示词的调优顺序**：**先最大化召回**（能抓到的相关信息尽量都抓到），**再迭代精确率**（删冗余）。→ 先压精确会把"当时看不出重要、后面才关键"的细节永久丢掉，且无从发现。
- **★最安全、最轻的压缩是先清工具结果**，而不是先动决策与结论——工具原文在历史深处重复出现的价值最低。
- **提升层**：工作流（长任务连贯性）／可复用 Skill（NOTES 模板：计数/目标/边界/成就/策略）。触发词：结构化笔记、NOTES.md、跨上下文重置、续跑计数、先召回后精确、定期落盘。

## r1536A-2 · 停止、重置、删除、压缩是四件不同的事：按"活动轮 / 等待队列 / 子代理"三列分别生效，且都要等 15 秒写完（来源：docs.openclaw.ai `concepts/session-controller.md`，5,703 B，2026-12-22 r1536A 实拉；逐串命中 `A session runs one turn at a time` / `chat.abort without a run ID` / `sessions.abort with only a session key` / `Kept, unless you pass clearQueued: true` / `Abort with one run ID` / `Only that message is canceled, if it is queued` / `These actions wait up to 15 seconds for the active turn to finish its writes` / `did not settle before <action> preemption timed out` / `Waiting for capacity, an approval, an answer from you, or a tool with its own deadline does not count as being stuck` / `the session reports that it is blocked and accepts no new turn` / `A stopped reply keeps the text it had already streamed` / `A run that is already finishing can no longer be canceled`）

- **★同一个"停"在三种粒度上不是一回事**：渠道内 `/stop` = 停活动轮 + **取消全部等待消息** + 停子代理；`chat.abort` 不带 run ID = 同上；`sessions.abort` 只给会话 key = 停活动轮、**保留队列**（除非显式 `clearQueued: true`）、停全部子代理；带单个 run ID = 只停那一轮、只取消那**一条**排队消息。
- **★"压缩"不是"重置"**：`/compact` 只停活动轮（能停才停），**队列与子代理都保留**；`/reset`（`/new`、自动重置）连队列一起取消；`sessions.delete` 先停活动轮、再在活动轮之后停子代理。
- **★写不干净就别抢**：重置/删除/压缩都会**最多等 15 秒**让活动轮把写落完，超时报 `Session <key> did not settle before <action> preemption timed out`——先查会话状态再重试，别连点。
- **★"卡住"有定义**：等容量、等审批、等你回答、等一个自带超时的工具，都**不算**卡住；真无进展被停后若清理没做完，会话进入 blocked，**不再接受新轮**，只能另开会话或重启网关。
- **★停下来的回复保留已流出文本**，但网关若在停止后约 2 秒内被杀，这段可能丢；已在收尾的轮**无法**再取消，但会话级 stop 仍清队列、停子代理。
- **★子代理只停后台那批**：你单独开成一条聊天的子会话，要单独去停。失去 operator 权限时，只取消**该操作者**的等待消息，队列其余与子代理保留。
- **判据**：要"停当前这轮但留着后面排队的活"用 run ID 级 abort；要"连排队一起丢"才用会话级 stop 或 reset。别把 `/compact` 当重置用。
- **提升层**：工具（停止/重置的粒度选择）／工作流（15 秒 settle 与 blocked 的处置顺序）／可复用 Skill（三列语义对照表）。

## r1537A-1 · 发给模型的"历史"是每个 provider 前现场改写出的一份副本，不是存档本身：合成出来的工具结果只能当"结果未知"处理（来源：docs.openclaw.ai `reference/transcript-hygiene.md`（8,131 B，2026-12-22 r1537A 实拉）；逐串命中 `OpenClaw adjusts a copy of the history to meet those rules. The saved transcript does not change` / `Secrets are not masked in model context or saved transcripts` / `Tool arguments, tool results, and conversation text keep their content, including the text of .env files the agent reads` / `A result that was added this way means the outcome is unknown. The tool may have run. Check the current state before you repeat an action with side effects` / `Arguments over 1,048,576 characters are replaced with [Saved tool arguments omitted ...]` / `Past calls to a tool that is now disabled or removed stay in history. They do not make the tool available again` / `A turn with only reasoning is dropped when the output limit cut it off` / `A corrupt image is replaced with an omitted image payload note`；全库 `转录卫生` 0 · `1,048,576` 0 · `合成工具结果` 0）

- **改写发生在发送前、只改副本**：归档里的历史不动，模型看到的是按各 provider 规则重排过的视图。因此"模型看到的"和"存档里有的"必须分开判断，对不上不是 bug。
- **合成结果＝结果未知，不是结果失败**：配对修复时补出来的工具结果（缺结果、放错位置的结果都会触发）明确表示"这条调用可能真的跑过"。凡有副作用（写文件、发消息、调外部写接口）的动作，遇到合成结果必须先查现状，禁止直接重放——这一条与"断链重放"同源，只是触发点换成了协议配对。
- **脱敏只发生在日志与诊断导出**：模型上下文与归档里，工具参数、工具结果、读进来的 `.env` 原文都不打码。别把"脱敏"当成既定事实来做安全假设，敏感读取要靠"别读""别进上下文"，不靠"会被遮住"。
- **超限的参数被替换而不是被截断**：单条工具参数超过 1,048,576 字符，消息里换成 `[Saved tool arguments omitted ...]`，原参数仍在归档——模型侧看到的是"有此调用但参数不可见"，别据此推断参数为空。
- **工具下线不追溯**：历史里对已移除工具的调用保留原样，但它们不会让工具重新可用；只描述历史，不授予能力。
- **推理-only 轮与坏图都有固定处置**：被输出上限截断的纯推理轮直接丢弃；图片超尺寸按 `imageMaxDimensionPx`（默认 1200）缩放，损坏图替换为 `omitted image payload` 提示而保留同条消息其余文本。

## r1537C-2 · 工具结果是"窗口的 30% 或一张绝对字符表，取更小者"；长窗不是免费的，超过某个档位整单按高价计（来源：docs.openclaw.ai `reference/token-use.md`（9,718 B，2026-12-22 r1537C 实拉）；逐串命中 `A single tool result is limited to 30% of the context window` / `Below 100K tokens | 16000` / `100K tokens or more | 32000` / `200K tokens or more | 64000` / `memoryGetMaxChars` (default `12000`) / `skills.limits.maxSkillsPromptChars` | `18000` / `bootstrapMaxChars` | `20000` / `bootstrapTotalMaxChars` | `60000` / `a 1050000 token window, but OpenClaw uses 272000 by default` / `You can opt in to 922000 input tokens` / `OpenAI then charges a higher price for the whole request once input exceeds 272000 tokens` / `Context usage is the size of the latest request, not the total for the run` / `If a response is interrupted before the provider reports usage, its tokens and cost are unknown`；全库 `32000` 0 · `1,050,000` 0 · `272000` 0（`bootstrapMaxChars` 已有条，本条只补封顶与长窗计费））

- **单条工具结果双上限**：既是窗口的 **30%**，又受绝对表约束——窗口 <100K → 16,000 字符；≥100K → 32,000；≥200K → 64,000。取更小者。→ 判据：把窗口调大并不能让一次 `cat` 全量读进来，**读大文件要自己分段**，否则被静默截断还以为读全了。
- **另外两个隐藏闸门**：`memory_get` 默认 12,000 字符（按 agent 覆盖）；技能清单 `maxSkillsPromptChars` 默认 18,000——**技能写得越多，清单越先挤掉别人的描述**。系统提示词三档：单文件 20,000 / 全部工作区文件 60,000 / 技能清单 18,000，超了不报错只是被裁。
- **长窗是计费陷阱**：某些模型标称 1,050,000 窗口，默认只用 272,000；要开到 922,000 需显式 opt-in，而**一旦输入超过 272,000，provider 对整单按更高价计**，不是只对超出部分加价。→ 判据：想"开大窗省压缩"前先算整单价。
- **"上下文用量"是最近一次请求的体量，不是整轮累计**：一轮里几百次工具调用可以远超窗口大小。用累计口径读这个数会得出"窗口没满所以没花钱"的错误结论。
- **中断的请求成本是"未知"不是"零"**：provider 还没报用量就断了，`/status` 会清掉旧数字、成本汇总标为不完整——别把缺数当零填进预算表。

## r1539A-1 · 压缩失败要分"没压成"与"压坏了"：前者历史原样且仍计费，后者要一直挂着降级标记（来源：docs.openclaw.ai `concepts/compaction.md`（12,170 B，2026-12-22 r1539A 实拉）；逐串命中 `If that fails, **no checkpoint is written** and the history stays as it was. The turn continues if it still fits in the context window` / `A failed summary request still counts toward session usage and cost` / `Resetting the session does not fix a provider error` / `The Gateway log gets a \`Compaction checkpoint degraded\` warning with the session ID and the reason` / `\`/status\` shows \`🧹 Compactions: <count> · degraded history (details may be lost)\` until you start a new session` / `This applies when the last request had at least 150,000 tokens and the model supports keep-warm. Local models do not. It can add model charges even if you never return` / `When the history gets very large. The built-in runtime compacts at about 12.8 MiB or 8,000 entries` / `OpenClaw compacts and retries once. If that also fails, you get an error` / `If instructions and tools alone nearly fill the window, compaction cannot help` / `The whole compaction stops after ten times this` / `**Saved?** Yes (in session transcript)` / `No (in-memory only, per request)`）

- **★"压缩失败"有两种，处置完全不同**：请求失败 → **不写检查点、历史原样不动**，只要还装得下就继续跑；检查点写成了但内容降级（丢旧细节/丢标识符/丢待办）→ 历史已被替换，只能靠标记提醒你细节可能没了。→ 判据：报错文案要能区分这两类，否则用户会以为是同一种"压缩出错"。
- **★降级标记是"粘性"的，且只在三处露出**：网关日志一行 `Compaction checkpoint degraded`（带 session ID 与原因）、`/compact` 与 CLI 的回复里一条警告、`/status` 一直显示 `degraded history (details may be lost)` **直到开新会话**。→ 判据：降级不是一次性提示；判断"这次会话的上下文还能不能信"只看 `/status` 那一行，不看当时有没有弹过提示。
- **★失败也计费，而"重置会话"治不了 provider 故障**：摘要请求失败照样计入会话用量与成本；余额不足这类 provider 错误，重置会话后重试仍然失败——正确动作是修配额再在原会话重试，不是开新会话。
- **★压缩管"看得见的历史"，pruning 管"发出去的体积"，两者的持久性不同**：压缩**落盘进会话记录**（Canonical 历史保留、只改模型看到的部分），pruning 只裁旧工具结果、**仅在单次请求的内存里**、不写回。→ 判据：想"以后还能查回来"只能靠压缩+历史搜索；指望 pruning 保住证据是错的。
- **★三条触发线要分别记，混着记会误判"压得太频繁"**：① 请求前将满窗口（85%，或窗口减回复预留，取小）；② 历史过大（约 12.8 MiB 或 8,000 条）；③ 服务端直接以"太大"拒绝 → **压缩后重试一次**，再失败才报错。频繁触发通常说明窗口小或工具输出过大，解法是减工具/换窗口，不是调压缩阈值。
- **★空闲预压是"替可能不回来的人先花钱"**：只有上次请求 ≥150,000 token 且模型支持 keep-warm 才会预生成摘要，**本地模型不支持**；用户可能再也不回来，费用照样产生。→ 判据：本地/离线模型不用指望这条，长会话要主动 `/compact`。
- **★工具与指令本身吃满窗口时，压缩无解**：这时任何摘要都腾不出空间，唯一出路是减少工具面或换更大窗口——把它当成"压缩失败"会白折腾。
- **判重**：`defaults/wb-context-compressor` §r1503B-1 管**检查点内容规格**（十段、6k 预算、Done 先删、keepRecentTokens），本条管**失败与降级的判定、标记与计费**，重叠约 30%；全库 `degraded` 0 命中、`降级检查点` 0 命中。
- **提升层**：工作流（压缩事故处置顺序）/ 可复用 Skill（上下文健康判据）。触发词：no checkpoint is written、degraded history、Compaction checkpoint degraded、failed summary still billed、12.8 MiB、retries once、idle summary 150k、keep-warm。

## r1540C-2 · 分叉会话只分叉"对话"，不分叉工作区、也不回滚文件：分叉点与重试判据（来源：docs.openclaw.ai `tools/slash-commands`，28,524 B，2026-12-23 r1540C 实拉；逐串命中 `copies the current conversation into a new session` / `Fork from here on a message copies only the conversation before that message` / `A fork does not copy the workspace or undo changes to files` / `If a run is active, the fork ends at the last completed turn` / `check the thread list before you retry, because the new topic may exist` / `Thread bindings must be enabled and the bot needs Manage Topics`）

- **★分叉只复制"对话记录"，不复制工作区、也不撤销已发生的文件改动**：两个分支共享同一个磁盘状态。判据：**想"回到干净起点"必须自己处理文件**（另开工作副本/`git stash`/临时提交），指望分叉把文件回滚会把两条实验线搅在同一份工作区里。
- **★分叉点可以精确到某条消息**：`/fork [title]` 复制整段会话，单条消息上的 **Fork from here** 只复制该消息**之前**的对话。用法：沿着一条走错的思路，从**错误发生前最后一条消息**分叉，而不是从末尾分叉再手动删上下文。
- **★有运行中的 run 时分叉截止在"最后一个已完成回合"**：不会把半途的工具调用带过去。判据：**先看这段 run 到没到一个完整回合**，否则分叉出来的上下文缺后半段动作，接着干会重复执行。
- **★"分叉失败"不等于没建**：群组场景下 `/fork` 会在同一超级群新建 topic（需开 thread bindings 且机器人有 **Manage Topics**；私聊、频道直连 topic、无 topic 的群不支持），报错时**先查 topic 列表再重试**，否则会造出重复话题。
- **提升层**：工作流（实验分叉的落点与回滚边界）／可复用 Skill（分叉前检查清单）。触发词：/fork、Fork from here、不复制工作区、不回滚文件、最后一个已完成回合、先查 topic 列表。

## r1543C-1 · 云环境定义是"在机器上直接跑命令"，setup secret 只以占位符进命令、真值仅运行期对批准主机注入（来源：docs.openclaw.ai `gateway/cloud-workers/environment-file`，5,117 B，2026-12-23 实拉）
- **★不启容器，直接跑**：提交 `​.devcontainer/devcontainer.json` 后，Cloud 会话**在目标机器的工作区里以 worker 用户直接执行命令**，不创建容器；`image`/`build`/`dockerComposeFile`/`mounts`/`features`/`customizations` 等属性被忽略并给出提示。
- **★优先级四档，且"空文件也胜出、坏文件是错误"**：`.devcontainer/devcontainer.json` → 仓库根 `.devcontainer.json` → 可执行的 `.openclaw/worktree-setup.sh` → 内置 lockfile 探测；**devcontainer 文件即使没有命令也优先**；**无效文件直接报错，不回退**；**未提交的 recipe 不进共享快照**，且仓库 setup 需要管理员授权。
- **★四类命令各自决定"进不进快照"**：`onCreateCommand` 与 `updateContentCommand` 的结果**进快照**；`postCreateCommand` 与 `postStartCommand` **不进**（`postStartCommand` 才是起常驻服务的地方，快照只存文件不存进程）；同 commit 命中快照时前两条跳过，新 commit 只重跑 `updateContentCommand`；**会话被挂起后换新机器，后两条会重跑**；每条命令**必须可重复执行**；`remoteEnv` 覆盖 `containerEnv`、`null` 删除变量、**不支持变量替换**。
- **★setup secret 是三段式，仓库无权选密钥**：仓库只能在 `secrets` 里按名申请（≤16 个），**必须由 operator 先在 profile 的 `settings.setupSecrets` 映射同名，未映射就在命令运行前失败**；**命令里看到的是占位符**，真值只在**对已批准主机的 HTTPS 请求**期间注入，**常驻服务拿不到**；该能力还需 coordinator 侧租约、machine class 与 egress helper，缺一项 setup 失败。
- **★失败分类不同**：内置 lockfile 探测的安装失败 → 会话**照常启动但没有快照**；**自己声明的命令或 setup 脚本失败 → 直接停止派发**。
- **判重**：`setupSecrets`、占位符注入、四类命令与快照关系、空文件胜出/坏文件报错全库 0 命中；与既有"容器化搭建"条目分工：那条讲镜像，本条讲**无容器直跑时的秘密边界**。**提升层**：工具（环境定义与密钥注入）／工作流（幂等命令顺序）／可复用 Skill（凭据不进命令的最小暴露写法）。

## r1544C-3 · 非交互改配置有四类必须先停网关，改完结果不明要回读而不是重试（来源：docs.openclaw.ai `cli/config`，13,762 B，2026-12-23 实拉）
- **★写入路径取决于网关是否在跑**：`config set`／`patch`／`unset` 在本地网关运行时**把改动发给网关**，否则直接写文件；**期间配置被别处改动则拒绝写入**，要重跑；**结果不明就先 `config get` 回读再决定重试**（重试可能覆盖别人的改动）。
- **★四类改动必须先停网关**：`database.*`；需要留在文件里的 `null` 值；把转义的 `$${VAR}` 变成 `${VAR}` 引用；`agents.defaults.authInheritance` 或 `agents.defaults.sessionStore.agentId` **与 agent 或 `session.store` 改动同一条命令**做（也可拆成单独命令避免冲突）。
- **★部署系统托管配置就设只读**：在网关服务（或容器）与**每一个 CLI 进程**的环境里都设 `OPENCLAW_CONFIG_READONLY=1`，让所有入口都只读，避免某次 CLI 写入把编排系统的意图冲掉。
- **★写入前先空跑**：`--dry-run` 预演；结构化值用 `--strict-json`（拒绝非 JSON）与 `--merge`（合并而非整体替换）；密钥不写明文用 `--ref-provider/--ref-source/--ref-id` 写引用（配 `--dry-run` 先看落点）。
- **★`--section` 可重复**：`workspace`/`model`/`memory`/`web`/`gateway`/`daemon`/`channels`/`plugins`/`skills`/`health` 逐段引导，等价于只改这一段的交互式配置。
- **判重**：`OPENCLAW_CONFIG_READONLY`、`--strict-json`、`$${VAR}` 转义、四类须停网关改动全库 0 命中；与 r1541B-2（配置迁移四入口）分工：那条讲**谁有权迁移**，本条讲**非交互写入的冲突与只读护栏**。**提升层**：工具（config 子命令）／工作流（并发写入顺序）／可复用 Skill（"改配置的四步：空跑-写入-回读-必要时停服"）。

## r1545C-1 · 程序化改配置：`replacePaths` 是防截断阀，`UNAVAILABLE` 不许重发

来源：docs.openclaw.ai `gateway/configuration/config-rpc.md`（6,175 B，2026-12-23 r1545C 实拉）。

- **先查再改**：改字段前调 `config.schema.lookup` 拿该路径的文档与约束；`config.get` 读回被脱敏的配置与 `hash`。
- **四个写法的分工**：`config.patch` 是 JSON merge patch（对象合并、`null` 删除、数组替换）；`config.set` 只收 `raw` 与 `baseHash` 整体替换；`config.apply` 整体替换带完整选项；`update.run`/`update.status` 管升级（后者要 admin，可能带命令输出）。
- **数组收缩必须点名 `replacePaths`**：网关**拒绝**任何删除数组元素的 patch，除非该数组的精确路径出现在 `replacePaths` 里。这是防止"截断过的 `config.get` 结果"把 allowlist 或路由表整片抹掉。
  - 只认精确键（如 `agents.entries.main.skills`），**父路径与 `*` 不覆盖其下数组**；按 ID 合并的条目内数组用 `[]`（如 `models.providers.custom.models[].input`）。
  - 删对象要把其中**每个数组**都列上（空数组也算）；删数组只列它自己；删 agent 用 `agents.entries.<id>: null` 并同样列出其内数组。
- **`baseHash` 是并发闸**：配置文件已存在时必填，取自 `config.get` 的 `hash`；期间被别人改过就拒写。
- **读响应**：`changedPaths` 只给路径不给值，`[]` 表示什么都没变；`billingRouteWarnings` 在模型换了计费路由（如订阅转按量）时出现，**只提示不阻断**。
- **`UNAVAILABLE` 的真实含义是"可能已保存但未应用"**：**不要重发同一个 patch**（可能变成空操作且不会应用已保存配置）。正确顺序是 ① 看 `details.persistedConfig`，有就用其中的 `config` 与 `hash` 作为下一次写入基准；② 按错误里的恢复步骤走 `config.apply` 或重启网关；③ 重启后 `config.get` 比对 `appliedConfigHash` 与 `configRevisionHash` 是否一致。
- **限流与延迟**：`config.apply`/`config.patch`/`update.run` 每设备每 IP 60 秒 30 次；重启间隔至少 30 秒；`gateway.reload.mode: "off"` 时 CLI 改动会打印 `Restart the gateway to apply.`，也可能返回 `restartPending: true`。
- **判据**：程序化改配置写成"读 hash → 只发增量 patch → 声明 replacePaths → 按 `changedPaths` 与 hash 复验"，遇 `UNAVAILABLE` 只做恢复不重发。
- **提升层**：工具（RPC 契约与限流）/ 工作流（失败恢复顺序）/ 可复用 Skill（"改配置五步"模板）。

## r1546C-1 · 更新验收的结局分类：三种意图对应三种断言，容器要自验自己的进程（来源：docs.openclaw.ai `concepts/qa-e2e-automation/extending-the-stack`，5,944 字符，2026-12-23 r1546C 实拉；逐串命中 `QA Lab checks that the new build is really running. An accepted update.run is not enough` / `activation` / `preparation` / `rollback` / `Docker scenarios with an installed package must check their own running process` / `The live report fails when a session loses its whole prompt cache without a compaction, or when evidence is missing`。增量说明：`accepted update.run` 不等于生效已在 `wb-release-maintain` §r1511C-3 落地，本节只补结局分类、容器自验与失败判据）

- **★更新类任务先声明"这次要的是哪种结局"，否则断言写错方向**：`activation`＝必须落在新构建上；`preparation`＝只暂存、**旧版必须继续跑**；`rollback`＝新版被拒、**旧版必须继续跑**。默认全按 activation 断言，就会把正确的回滚判成失败、把"卡在旧版"判成通过。
- **★"装了包"的容器场景要自验自己进程里的版本**：宿主上 `package.json`/构建号不算证据，验的是容器内正在跑的进程。
- **★两类"缺证据"直接判失败**：整段提示缓存丢失却**没有发生压缩**；或任何一项证据缺失/非法。这种情况不许给"通过（未验证）"。
- **★门禁写法**：把"结局类型"作为显式字段写进验收清单（`expectedOutcome: activation|preparation|rollback`），没写就按 activation 处理并提示补写。
- **提升层**：工作流（结局分类）／可复用 Skill（"回执≠生效"的延伸：按意图验结局）。

## r1547C-1 · 重试的边界：只在"确定没发生"时重发，完成过的步骤不再跑（来源：docs.openclaw.ai `concepts/retry`，8,541 字符，2026-12-23 r1547C 实拉；逐串命中 `It avoids retries that could send a message twice or repeat a completed action` / `Each request ... is retried on its own. Completed steps of a longer flow are not repeated` / `New messages retry only on flood control (429), or when the request provably never started` / `After a reset, timeout, or lost response, OpenClaw does not resend, because that could post a duplicate` / `HTML or Markdown parse errors are not retried; the message is sent as plain text` / `Up to 15 retries` / `Up to 8 retries within 90 seconds` / `Billing, authentication, or refusal` `No retry` / `HTTP 400 or 422 with an empty body` `Not retried` / `retries stop once half of the run timeout is used` / `The agent is told to check any action whose outcome is unknown before it repeats it`）

- **★重试的第一原则是"不重复副作用"，不是"多试几次"**：每个请求各自重试，长流程里**已完成的步骤不重跑**；新消息只在**限流 429** 或**可证明请求从未开始**时重发；超时、重置、回包丢失**一律不重发**（会重复发帖）。编辑/删除这类可重复操作才允许对网络错误与 5xx 重试。
- **★重试次数按故障类型分档**（模型请求）：临时限流最多 15 次；组织级 TPM 限流 15 秒内 2 次后切换；其他临时故障 90 秒内最多 8 次（含请求耗时）；连接被拒/主机不存在最多 2 次后切备用；模型卡住 1 次后切备用；**账单、鉴权、拒答不重试**；**400/422 且空响应体不重试**。限流重试等待 1 秒起、上限 60 秒；其他故障上限 30 秒。
- **★给备用留时间**：有备用模型时，主模型的重试在**用掉一半运行超时**就停，把剩下的时间让给备用。
- **★可重试≠可安全重放**：重试从保存的 transcript 继续，**已完成的工具调用不再执行、未完成的工具调用绝不执行**，并明确要求代理**先核对"结果未知"的动作**再决定是否重做——这条比次数更重要。
- **★渠道侧：解析失败降级而不是重试**：HTML/Markdown 解析失败不重试，改发纯文本；重启后未确认的最终回复最多补发一次（渠道能判断送达就只补没到的），**可能重复也接受，但不重发媒体/按钮/工具发的消息**。
- **★常量不可配**：渠道发送 3 次尝试、抖动 10%、最小延迟 400/500ms、上限 30s（REST 5 分钟）是内置值，配置文件改不了；服务端给了更长的等待且超过上限就停止重试并报错。
- **提升层**：工具（重试分档参数）／工作流（幂等优先）／可复用 Skill（"不确定就不重发"检查表）。

## r1548B-2 · 重启的三个退出码：`2` 是"起来了但没就绪"，`--safe` 的 `0` 只代表"已请求"（来源：docs.openclaw.ai `cli/gateway/restart-and-supervision`，11,387 B，2026-12-23 r1548B 实拉；逐串命中 `0` / `still-starting` / `The new Gateway runs but is not ready yet` / `With --safe, exit code 0 means only that the restart was requested` / `It does not keep active replies running; use --safe` / `A --safe restart can also keep the old environment variables of the process` / `After 5 minutes it restarts anyway` / `On Windows it allows up to 90 minutes for large databases on slow disks` / `Cannot be combined with --safe or an external supervisor` / `A plain restart interrupts replies in progress`）

- **★三个退出码三件事**：`0`=新网关已就绪；`1`=重启失败或新网关停/健康检查不过；`2`=`still-starting`——**进程在跑但还没就绪**，要 `gateway status --deep` 再看。→ 判据：把 2 当失败去"再重启一次"，往往把正在启动的实例打断。
- **★`--safe` 的成功是"已受理"不是"已切换"**：`--safe` 让运行中的网关在活动工作结束后自重启，**最多等 5 分钟就强制重启**，命令在"请求已发出"时就返回，退出码 `0` 只代表请求成功；结果要用 `gateway status` 复核。
- **★两个容易踩的副作用**：`--wait` **不保活**正在进行的回复（要保活只能用 `--safe`），且与 `--safe`/`--force` 互斥；`--safe` 重启**会沿用进程的旧环境变量**——改了环境变量必须用普通重启。
- **★组合约束与平台差异**：`--force` 不能与 `--safe`/`--wait` 同用；`--preserve-definition`（不更新服务文件）不能与 `--safe` 或外部监督者同用；普通重启会中断进行中的回复（会话随后会恢复），命令最多等 5 分钟启动，**Windows 大库慢盘放宽到 90 分钟**。
- **判重**：`still-starting`、`keep the old environment variables`、`--preserve-definition` 全库 0 命中；与 r1547C-1 重试边界分工：那条讲**要不要重发**，本条讲**重启完成的判据与副作用**，重叠约 15%。
- **提升层**：工具（退出码与互斥参数）／工作流（改环境变量→普通重启；要保活→safe+status 复核）。

## r1548B-3 · 诊断包交给本地 agent 修：脱敏在前、权限不设限在后，非交互模式只给包不给手（来源：docs.openclaw.ai `cli/triage`，8,544 B，2026-12-23 r1548B 实拉；逐串命中 `Collect sanitized diagnostics and open a coding agent on this machine` / `triage starts the first coding agent it finds, without asking` / `The agent runs with your own account and its own permission settings, and it is asked to repair the installation without further prompts. Triage does not limit what it can do` / `it only saves the diagnostics and prints the commands to start an agent yourself` / `Starts in safe mode when supported: no custom hooks, plugins, skills, MCP servers, or project instructions` / `--no-export` / `With --run: 0 resolved, 2 out of time, 1 anything else` / `With an external agent, triage returns the agent's exit code`）

- **★"脱敏"只覆盖诊断包，不覆盖执行它的 agent**：包是 sanitized 的，但被拉起来的 coding agent **用你自己的账号、自己的权限设置**跑，且被要求**不再追问就修**——**triage 不限制它能做什么**。→ 判据：把这一步当"授权一次无监督修复"，不是在读一份报告。
- **★交互与非交互是两种模式，别在脚本里用错**：终端里会**自动启动它找到的第一个 agent 且不询问**；带 `--json`/`--non-interactive` 或没有终端时，**只存包并打印启动命令**，由人决定。
- **★agent 选择与安全档**：可 `--agent` 指定 agy/claude/codex/cursor/grok/kimi/muse/opencode/pi/qwen；**Claude Code 会以 safe mode 启动**——不加载自定义 hooks、插件、skills、MCP 服务与项目指令，避免"修机器时先执行了项目里的野指令"。
- **★退出码要分清谁在报**：用外部 agent 时返回**该 agent 自己的退出码**；`--run`（用自家模型跑一回合，不能与 `--json`/`--non-interactive`/`--agent` 同用）是 `0`=解决、`2`=超时、`1`=其他；agent 起不来或诊断包存不下也返回非零。
- **判重**：`sanitized diagnostics`、`safe mode`、`--no-export` 全库 0 命中；与 `wb-debug-loop` 的排障循环分工：那条讲**怎么定位**，本条讲**怎么把现场交出去**，重叠约 20%。
- **提升层**：工具（模式与退出码）／工作流（现场交接协议）／可复用 Skill（"交接三问"：包脱敏了吗、接手的有多大权限、失败由谁报码）。

## r1548C-2 · 重启后"续跑"是一次盲续：只发一条"查现状再继续"的消息，不重放步骤，已完成的动作可能被再做一次（来源：docs.openclaw.ai `gateway/restart-recovery`，15,572 B，2026-12-23 r1548C 实拉；逐串命中 `The agent does not replay its earlier steps, but it can repeat an action that had already finished` / `Check important external actions after a restart` / `Resumed work runs as the person who started it, with their current access` / `Three unclean starts within five minutes trip the crash-loop protection` / `Look for restart-resume in the logs` / `"Resumed" means the agent was asked to continue, not that it finished` / `resume deferred: agent database unavailable` / `OPENCLAW_GATEWAY_RESTART_RESUME_SCOPE` / `Pending approvals and browser connections are not restored` / `Background commands end` / `Results older than seven days are dropped without a notice` / `If the Gateway makes no progress for five minutes, it kills itself`）

- **★续跑 = 盲续，不是回放**：每条被打断的会话只收到**一条**"查当前状态再继续"的消息，**不重放步骤**，但**可能重复一个已经完成的动作**——所以重启后第一件事是核对**外部副作用**（发过的消息、提交、下单），不是让 agent 接着往下写。
- **★哪些活会没**：后台命令**直接结束**（会话收到通知）；待审批与浏览器连接**不恢复**；归档/删除的会话、请求者已失去权限的、未被接受的活都不续；子 agent 结果超过 **7 天**静默丢弃。
- **★崩溃与正常重启是两套语义**：崩溃/`SIGKILL` 后会**继续已接受但未完成的活**（先查文件和外部系统再动手）；**5 分钟内三次非正常启动**触发 crash-loop 保护，此时只发通知不续跑；正常 stop 的活仍会续。
- **★排障三件套**：日志找 `restart-resume`（resumed / skipped+原因 / parked），**"Resumed"只代表被要求继续、不代表跑完**；`resume deferred: agent database unavailable` 只影响那一个 agent；主线程 **5 分钟无进展会自杀**让服务管理器重启（调试器附加时不生效）。
- **★跨部署别串味**：每个部署给不同的 `OPENCLAW_GATEWAY_RESTART_RESUME_SCOPE` 令牌，网关只续**同令牌**下开始的活，其余结束并记日志——发布新版本时这是"别让上一版半成品接着跑"的开关。
- **判重**：`restart-resume`、`RESTART_RESUME_SCOPE`、`resume deferred` 全库 0；与 r1548B-2（重启退出码）分工：那条讲**命令怎么判断成功**，本条讲**重启后谁接着跑、跑成什么样**，重叠约 20%。
- **提升层**：工作流（重启前后的核对顺序）／可复用 Skill（"重启三查"：外部动作、后台命令、待审批）。

## r1548C-3 · doctor 是"会改东西"的自检：先只读 lint，再谈修复；它的迁移会动你的指令文件与插件配置（来源：docs.openclaw.ai `gateway/doctor/checks`，5,406 B，2026-12-23 r1548C 实拉；逐串命中 `To see findings without changing anything, use read-only lint mode` / `Moves a workspace TOOLS.md into the ## Tools section of AGENTS.md and archives the original` / `If the move would let more users read your notes, it keeps both files and warns` / `When plugins.enabled is false, it leaves plugin entries alone` / `Warns when plugins.allow blocks plugins that your tool policy needs` / `Warns when a SQLite database is on NFS, SMB, or SSHFS` / `May leave a temporary SQLite snapshot directory behind on NFS` / `Skips MCP connections during an update` / `openclaw doctor --lint --only core/doctor/runtime-tool-schemas` / `Reports model logins that expired, will end within 24 hours, or are in cooldown` / `It does not change your model choices` / `stop that process before you rerun Doctor`）

- **★默认会写盘，检查前先只读**：`doctor` 会先提议更新、重建 Control UI、要求重启网关、改配置键、迁移状态文件——要只看结论就用**只读 lint 模式**（`--lint`，可按 `--only <check-id>` 收窄）。
- **★它会动你的指令文件**：把工作区 `TOOLS.md` 合并进 `AGENTS.md` 的 `## Tools` 段并**归档原件**；如果合并会让更多人读到你的笔记，就**两份都留并告警**。→ 判据：跑完先看 `AGENTS.md` 有没有被改写。
- **★两条"它故意不动"的边界**：`plugins.enabled: false` 时**不动**任何插件条目；只列出你正在用的**废弃模型**并提示替代，**不替你换模型**（换不换是你的事）。
- **★两种"看起来坏了其实是设计"**：更新期间**跳过所有 MCP 连接**——更新完跑 `openclaw doctor --lint --only core/doctor/runtime-tool-schemas` 补验 MCP 工具 schema；确认不了某个 MCP 进程是否停掉时，**先手动停掉那个进程再重跑**，别连着重跑。
- **★存储与凭据的高危提示**：SQLite 放在 **NFS/SMB/SSHFS** 上会告警（并非所有网络挂载都能识别），且**可能在 NFS 上留下临时快照目录**，要等 OpenClaw 退出、无进程占用后再删；登录态快到期（24 小时内）或处于冷却期会单独报。
- **判重**：`read-only lint mode`、`runtime-tool-schemas`、`TOOLS.md` 合并条 0 命中；与 `wb-storage-audit`（空间归还）分工：那条管**磁盘怎么腾**，本条管**自检工具会改什么、哪些它故意不改**，重叠约 15%。
- **提升层**：工具（lint/only 用法与副作用清单）／工作流（更新后补验 MCP）／可复用 Skill（"自检前先只读"）。

## r1549A-2 · 会话历史按"首次运行账号"归属重放：换号即断供，`/new` 才重开（来源：docs.openclaw.ai `gateway/cli-backends` §Sessions，25,751 B，2026-12-23 r1549A 一手实拉；逐串命中 `Saved history is replayed only to the account that first ran the session` / `No saved history for that turn or any later CLI turn in the session, even after switching back` / `A native login is unidentified unless you set` … `attestNativeLogin: true` / `A fresh CLI session receives at most 12,288 characters of history by default` / `but not token rotation` / `Changed MCP tool names also do` / `reason=transcript-missing`）

- **★历史有"账号归属"，不是"会话归属"**：保存的历史只回放给**第一次跑这个会话的账号**。账号可以是静态凭证（API key / subscription token）、具名 OAuth 账号、或经认证的原生登录；**原生登录默认"未识别"**，要显式开 `attestNativeLogin` 才算。→ 判据：多账号轮换时先确认"这次跑的账号是不是当初那个"，否则历史静默消失。
- **★断供是单向的，切回去也不恢复**：一旦记录过账号，换成别的账号或"认不出"的账号，该回合**及此后该会话所有 CLI 回合**都不再给历史——**切回原账号也不恢复**。transcript 本体没删，仍可用 `sessions_history` 读。→ 判据："切回来接着聊"是幻觉，唯一重置口是 `/new`（fork 继承父状态、compact 不清它）。
- **★重置触发清单要背下来**：`/reset`、每日/闲置 reset 策略、auth profile id 变、静态 API key 变、静态 token 变、OAuth 身份变都会开新 CLI 会话，但**token 轮换不算**；**MCP 工具名变化**也算，日志 `reason=prompt-tools`。→ 判据：改了 MCP 工具集却纳闷"上下文怎么没了"，看这条日志就对上号。
- **★新会话的历史播种有上限**：默认最多 **12,288 字符**，CLI 后端按模型上下文窗口放大。→ 判据：把"全量历史"当前提来设计续跑，实际只播种了一个摘要量级的片段。
- **★重启续跑的三种落地**：transcript 在就续、缺了就全新开（`reason=transcript-missing`）；续上的会话会**补收错过的近期消息**（如 cron 结果）。→ 判据：重启后先看是"续上"还是"新开"，两者的上下文完整度差一个量级。
- **判重**：全库 `12,288` 在 SKILL.md 0 命中（仅历史留痕里有别义数字），`historyRecovery` / `attestNativeLogin` / `transcript-missing` 0 命中；与 r1548B-1（记忆召回降级）分工：那条讲**长期记忆检索**，本条讲**会话历史能否重放**，重叠 <20%。
- **提升层**：工作流（多账号续跑的正确预期）／工具（重置触发与日志码）／可复用 Skill（"续跑前两查"：账号是否同一、是不是新开会话）。触发词：history account boundary、`attestNativeLogin`、reseed cap、`prompt-tools`、`transcript-missing`。

## r1548C-3 · doctor 是"会改东西"的自检：先只读 lint，再谈修复；它的迁移会动你的指令文件与插件配置（来源：docs.openclaw.ai `gateway/doctor/checks`，5,406 B，2026-12-23 r1548C 实拉；逐串命中 `To see findings without changing anything, use read-only lint mode` / `Moves a workspace TOOLS.md into the ## Tools section of AGENTS.md and archives the original` / `If the move would let more users read your notes, it keeps both files and warns` / `When plugins.enabled is false, it leaves plugin entries alone` / `Warns when plugins.allow blocks plugins that your tool policy needs` / `Warns when a SQLite database is on NFS, SMB, or SSHFS` / `May leave a temporary SQLite snapshot directory behind on NFS` / `Skips MCP connections during an update` / `openclaw doctor --lint --only core/doctor/runtime-tool-schemas` / `Reports model logins that expired, will end within 24 hours, or are in cooldown` / `It does not change your model choices` / `stop that process before you rerun Doctor`）

- **★默认会写盘，检查前先只读**：`doctor` 会先提议更新、重建 Control UI、要求重启网关、改配置键、迁移状态文件——要只看结论就用**只读 lint 模式**（`--lint`，可按 `--only <check-id>` 收窄）。
- **★它会动你的指令文件**：把工作区 `TOOLS.md` 合并进 `AGENTS.md` 的 `## Tools` 段并**归档原件**；如果合并会让更多人读到你的笔记，就**两份都留并告警**。→ 判据：跑完先看 `AGENTS.md` 有没有被改写。
- **★两条"它故意不动"的边界**：`plugins.enabled: false` 时**不动**任何插件条目；只列出你正在用的**废弃模型**并提示替代，**不替你换模型**（换不换是你的事）。
- **★两种"看起来坏了其实是设计"**：更新期间**跳过所有 MCP 连接**——更新完跑 `openclaw doctor --lint --only core/doctor/runtime-tool-schemas` 补验 MCP 工具 schema；确认不了某个 MCP 进程是否停掉时，**先手动停掉那个进程再重跑**，别连着重跑。
- **★存储与凭据的高危提示**：SQLite 放在 **NFS/SMB/SSHFS** 上会告警（并非所有网络挂载都能识别），且**可能在 NFS 上留下临时快照目录**，要等 OpenClaw 退出、无进程占用后再删；登录态快到期（24 小时内）或处于冷却期会单独报。
- **判重**：`read-only lint mode`、`runtime-tool-schemas`、`TOOLS.md` 合并条 0 命中；与 `wb-storage-audit`（空间归还）分工：那条管**磁盘怎么腾**，本条管**自检工具会改什么、哪些它故意不改**，重叠约 15%。
- **提升层**：工具（lint/only 用法与副作用清单）／工作流（更新后补验 MCP）／可复用 Skill（"自检前先只读"）。

## r1548C-2 · 重启后"续跑"是一次盲续：只发一条"查现状再继续"的消息，不重放步骤，已完成的动作可能被再做一次（来源：docs.openclaw.ai `gateway/restart-recovery`，15,572 B，2026-12-23 r1548C 实拉；逐串命中 `The agent does not replay its earlier steps, but it can repeat an action that had already finished` / `Check important external actions after a restart` / `Resumed work runs as the person who started it, with their current access` / `Three unclean starts within five minutes trip the crash-loop protection` / `Look for restart-resume in the logs` / `"Resumed" means the agent was asked to continue, not that it finished` / `resume deferred: agent database unavailable` / `OPENCLAW_GATEWAY_RESTART_RESUME_SCOPE` / `Pending approvals and browser connections are not restored` / `Background commands end` / `Results older than seven days are dropped without a notice` / `If the Gateway makes no progress for five minutes, it kills itself`）

- **★续跑 = 盲续，不是回放**：每条被打断的会话只收到**一条**"查当前状态再继续"的消息，**不重放步骤**，但**可能重复一个已经完成的动作**——所以重启后第一件事是核对**外部副作用**（发过的消息、提交、下单），不是让 agent 接着往下写。
- **★哪些活会没**：后台命令**直接结束**（会话收到通知）；待审批与浏览器连接**不恢复**；归档/删除的会话、请求者已失去权限的、未被接受的活都不续；子 agent 结果超过 **7 天**静默丢弃。
- **★崩溃与正常重启是两套语义**：崩溃/`SIGKILL` 后会**继续已接受但未完成的活**（先查文件和外部系统再动手）；**5 分钟内三次非正常启动**触发 crash-loop 保护，此时只发通知不续跑；正常 stop 的活仍会续。
- **★排障三件套**：日志找 `restart-resume`（resumed / skipped+原因 / parked），**"Resumed"只代表被要求继续、不代表跑完**；`resume deferred: agent database unavailable` 只影响那一个 agent；主线程 **5 分钟无进展会自杀**让服务管理器重启（调试器附加时不生效）。
- **★跨部署别串味**：每个部署给不同的 `OPENCLAW_GATEWAY_RESTART_RESUME_SCOPE` 令牌，网关只续**同令牌**下开始的活，其余结束并记日志——发布新版本时这是"别让上一版半成品接着跑"的开关。
- **判重**：`restart-resume`、`RESTART_RESUME_SCOPE`、`resume deferred` 全库 0；与 r1548B-2（重启退出码）分工：那条讲**命令怎么判断成功**，本条讲**重启后谁接着跑、跑成什么样**，重叠约 20%。
- **提升层**：工作流（重启前后的核对顺序）／可复用 Skill（"重启三查"：外部动作、后台命令、待审批）。

## r1571A · BPE 字节对编码：从字符表出发反复合并最高频相邻对，把罕见词拆成可复用子词（CI · 2026-12-23 实拉，3 独立域一手；全文 `references/r1571A_BPE.md`）
- 独点1：BPE 训练：预分词统计词频→建基础字符表→迭代合并出现频次最高的相邻符号对，直到达到目标词表大小；推理按学到的合并规则顺序应用
- 独点2：字节级 BPE（GPT-2）：以 256 个字节为基础表，保证任何 Unicode 文本都能编码、消除 <unk>，词表 = 256 + 合并次数 + 特殊 token
- 独点3：与 WordPiece 的差别：BPE 合并「频次最高」对，WordPiece 合并「共现相对随机期望信息量最高」对；中文与低资源语言子词切分粒度会显著改变 token 成本
- 来源标注（2026-12-23）：https://huggingface.co/docs/transformers/v5.24.0/zh/tokenizer_summary；https://huggingface.co/docs/course/zh-CN/chapter6/5；https://huggingface.co/docs/transformers/v5.5.2/zh/tokenizer_summary ｜ 判重五重锁 0 专节、四态=增（加厚现有）、GH 自用仓 0 命中、豆包自留地 0 落地。

## r1584B · 分块预填充 Chunked prefill：给每轮迭代设 token 预算 B，先排 decode 再用剩余预算切 prefill，把 ITL 与 prompt 长度解耦（CI · 2026-12-23 实拉，4 独立域一手；全文 `references/r1584B_分块预填充.md`）
- 独点1：prefill 是 compute-bound、decode 是 bandwidth-bound；整条 32K prompt 独占一轮会让所有 streaming decode 停摆形成 ITL 尖刺与队头阻塞
- 独点2：vLLM V1 默认开启 chunked prefill 且 decode 优先：先给每个 running 请求排 1 token，剩余预算切 prefill；Sarathi-Serve 报尾延迟约束下服务容量 2.6×–3.7×，chunk 取 256 倍数避 tile 量化（257 可比 256 慢 32%）
- 独点3：代价是 TTFT 增加 L·(权重读取地板) 与每步固定开销、chunk 边界与前缀缓存/块对齐需一致；scheduler_reserve_full_isl 防超 admit 引起 KV 抖动
- 来源标注（2026-12-23）：https://gpusmith.com/articles/en/pdfs/chunked-prefill-tuning-itl-ttft-tradeoff.pdf；https://note.philfan.cn/AI/LLM/reasoning/techniques/chunked-prefill.html；https://docs.rs/realizar/0.6.12/src/realizar/scheduler/chunked_prefill.rs.html；https://infra.reelos.ai/articles/kv-centric-heterogeneous-inference-token-factory ｜ 判重五重锁 0 专节、四态=增（加厚现有）、GH 自用仓 0 命中、豆包自留地 0 落地。

## r1597C · 推测解码 Speculative decoding：小模型先草拟 k 个 token、大模型一轮并行验证并用拒绝采样保证输出分布不变（CI · 2026-12-23 实拉，4 独立域一手；全文 `references/r1597C_推测解码.md`）
- 独点1：Leviathan et al. / Chen et al.：drafter 生成 k 个候选，verifier 一次前向并行验证；若 q(x)≤p(x) 直接接受，否则以 1−p/q 拒绝并从 residual norm(max(p−q,0)) 重采，严格保持目标分布
- 独点2：加速比取决于接受率 α 与草稿/验证成本比 c：期望每轮产出 (1−α^{k+1})/(1−α)，速度约 S≈[(1−α^{k+1})/(1−α)]/(1+k·c_draft/c_verify)；α 过低时反而更慢
- 独点3：跨语言与任务不公平是实证风险：小模型在非英语/低资源任务上 α 骤降；n-gram 草稿虽 α 较低却因草稿成本极低常获更大实测加速，动态 γ（如 GammaTune）优于固定长度
- 来源标注（2026-12-23）：https://arxiv-vanity.com/papers/2605.30580；https://arxiv-vanity.com/papers/2605.01106；https://arxiv-vanity.com/papers/2504.00030；https://arxiv-vanity.com/papers/2510.02128 ｜ 判重五重锁 0 专节、四态=增（加厚现有）、GH 自用仓 0 命中、豆包自留地 0 落地。
## r1562A-2 · 压缩的失败语义要写明白：报错不换摘要器、超时要断连、丢历史必须显式告警（来源：docs.openclaw.ai `plugins/codex-harness/compaction`（正文 28,065 字符，2026-12-23 r1562A 一手实拉）；逐串命中 `stops with an error when the thread is missing or stale; it never uses another summarizer` / `It also isn't available with the separate Sign in with ChatGPT (SIWC) login` / `waits for Codex to finish, up to agents.defaults.compaction.timeoutSeconds` / `On timeout or cancel, OpenClaw interrupts Codex` / `OpenClaw closes that connection; other turns on it fail and can be retried` / `compacts at 260,000 total context tokens` / `Incognito threads can't change their limit` / `Images can hit the request size limit before token use triggers compaction` / `writes an Older history omitted warning to the Gateway log and shows a notice` / `Your saved transcript is never shortened` / `Codex doesn't report which entries a compaction kept` / `Tool results are not secret-masked`）
- **★手动压缩失败是"报错停"，不是"换个摘要器接着干"**：线程缺失或过期时直接报错（`it never uses another summarizer`）；也就是说压缩结果的可信度绑在**执行压缩的那个 harness** 上，换实现等于换口径。→ 判据：压缩失败先修线程，别找替代摘要器，否则新摘要是"另一种摘要"，不能与旧摘要拼接使用。
- **★有些登录形态下手动压缩根本不可用，自动压缩仍工作**：SIWC 登录下手动 `/compact` 不提供，要新会话才有干净上下文。→ 判据：把"手动压一次"当兜底手段的方案，要按登录形态分档验证。
- **★压缩是带超时的同步动作，超时会打断连接**：等待上限由 `compaction.timeoutSeconds` 给，超时或取消即中断 harness；若它不确认，宿主会关掉该连接，**该连接上的其它轮失败但可重试**。→ 判据：压缩不是后台无感操作，长历史压缩要单独留时间窗，别与关键轮共用一条连接。
- **★阈值不是单一数字**：不同速度档位用不同上限（如 260,000 总 token，或更低的 `model_auto_compact_token_limit`）；**隐身会话不能改限额**；**图片可能先撞请求体积上限**，在 token 阈值之前就失败。→ 判据：压缩没触发不等于没超载，先看是不是被图片体积卡住。
- **★装不下的历史宁可丢，也要留痕**：优先压缩放不下的部分；仍放不下或压缩被关，就**丢掉更老的历史**，并在网关日志写 `Older history omitted`、界面上给提示。→ 判据：读日志/看提示确认"是丢弃还是压缩"，别把它当无损。
- **★transcript 永不被缩短，但镜像是不完整的**：保存副本含提示词、终答、harness 报告的推理、每次压缩的起止，**但不含"压缩保留了哪些条目"**；且拿历史给上下文引擎时，**工具结果不做密钥遮蔽**。→ 判据：把 transcript 当审计底稿可以，当"压缩无损证明"不行；敏感工具结果会随历史外流。
- **判重**：`Older history omitted` 0 · `never uses another summarizer` 0 · `SIWC` 0；与 §r1494A-2（上限是压缩预算不是发送上限）、§r1488A-2（四钩契约）同族但讲**失败路径与留痕**，重叠约 30%。**提升层**：工作流（压缩失败处置顺序）／工具（超时与日志码）／可复用 Skill（压缩前自检）。触发词：compaction timeout、never uses another summarizer、Older history omitted、260,000、SIWC、transcript 镜像不全。

## §r1576B-1 · 旁路提问：可读上下文、但答问不进主历史（全文见 `references/knowledge-base.md` §r1576B-1，本行仅留路由）

- 要点（来源：docs.openclaw.ai `releases/2026.12.18`，46,134 词，2026-12-24 r1576B 一手实拉；逐串命中 `We’ve rebuilt /btw and /side so OpenClaw can use your saved conversation, read files and look things up when permitted, all while it keeps working on your original task. The question and answer stay out of the main conversation’s history` / `The one-off reply stays visible in messaging apps but isn’t added to OpenClaw’s chat history`）：主任务跑到一半的旁支问题（"那份酒店确认单里含不含早餐"）应当**能读主上下文**，但**问答都不写回主历史**——回复对用户可见即完成使命。判据：旁路的判据是"是否污染后续推理"，不是"是否回答"；边界是**只读许可**（能读文件/能查资料由授权决定，而非默认全开）。**提升层：工作流（旁路问答隔离）／模型（避免一次性提问长期占上下文）。** 

## §r1576C-1 · 旁路副本的截断点=最后一条完成的回复；"界面隐藏"不等于"模型没看见"（全文见 `references/knowledge-base.md` §r1576C-1，本行仅留路由）

- 要点（来源：docs.openclaw.ai `releases/2026.12.17`，10,396 词，2026-12-24 r1576C 一手实拉；逐串命中 `If your agent is busy, the copy ends at the last completed reply` / `Show context reveals earlier messages the agent can see even when hidden` / `Neither your question nor the answer goes back to the original chat automatically`）：旁路（side）对话拷贝主线上下文时，**边界取"最后一条已完成的回复"**——正在进行中的半成品不得被拷进去，否则旁路会基于未定稿状态作答；同时要区分**用户可见的历史**与**模型可见的上下文**，界面折叠/隐藏的消息仍可能进了模型视野，审查时须能"显示实际入模的那一份"。**提升层：工作流（上下文快照边界）／工具（可见性双视图）**。

## r1579C-2 · 压缩不得递归删证据（docs.openclaw.ai `releases/2026.12.9`，12,255 词，2026-12-24 r1579C 一手实拉）

- 要点（来源：docs.openclaw.ai `releases/2026.12.9`，12,255 词，2026-12-24 r1579C 一手实拉；逐串命中 `dropping earlier uncited user quotes or stripping significant whitespace from quoted text` / `preserves tool progress across mid-turn compaction`）：压缩会反复发生，第二次压缩会把第一次留下的细节再筛一遍——**递归删证据**。判据——**① 用户原话即使当前没被引用也是证据**，压缩后要留（或留可回溯指针），“没引用”不等于“不重要”；**② 引文里的空白/缩进是语义**（代码、表格、层级），去空白等于改内容；**③ 压缩发生在回合中途时，必须保留工具进度**（哪些已跑完、哪些待续），否则恢复后重跑或漏跑；**④ 压缩后自检三问**：原话还在吗？缩进还在吗？刚才那步算完成了吗？反例：为了压到预算，把用户三小时前那句约束删了。**提升层：模型（多轮压缩的证据守恒）／输出校验（压缩后自检清单）**。触发词：二次压缩、未引用原话、空白语义、工具进度、递归删证据。

## r1580C-4 短词会被长词挤掉：混合查询的召回与回退排序
- 要点（来源：https://docs.openclaw.ai/releases/2026.12.19（130,102 B / 12,087 词）；逐串命中 `crowd out the exact matches` / `notes matching several short words can outrank a single rare word`）：trigram 索引下，`AI`、`VAT` 这类短词会被 `email`、`private` 这类长词挤掉精确命中；中文/日文无空格文本里，短词也常被整句匹配压掉。两条规则——**① 混合长短词查询必须让短词独立参与召回**（否则短词等于没查）；② 没有任何条目命中全部词时，允许“命中多个短词”的条目排在“命中单个稀有词”之前**。→ 判据：短查询走单独通道，不要并进长词打分；回退排序要有明确规则，不能交给默认相关度。反例：搜“AI email”只返回含 email 的条目。**提升层**：工具（检索通道）／工作流（回退排序规则）。触发词：trigram、short words、crowd out、multiple short words、fallback ranking。

## r1594B-3 · 嵌套 AGENTS.md 字符数单列；/context 标出确认的 override、未证实与 overridden（来源：openclaw releases 2026.12.15 §Models and Providers（PR #222417 / #219476）；逐串命中 `nested `AGENTS.md` files supplied by bootstrap hooks / list their character counts separately from the root file / leaves uncertain character counts unverified / marks the skipped file as `overridden``）

- **事实**（#222417/#219476）：Codex 会收到由 bootstrap hooks 提供的**嵌套 `AGENTS.md`**，上下文报告把它们与根文件的字符数**分开列**。`/context` 标出确认由 Codex 使用了 `AGENTS.override.md` 而未读同级 `AGENTS.md` 的情况；不确定的字符数保持 **unverified**；被跳过的文件在 `/context json` 里标 `overridden`（消费方需把 `overridden` 视作 `injectionStatus` 的可能值）。
- **★判据：指令文件的「生效账本」要能看出谁覆盖了谁**——① 嵌套文件与根文件分账，不合成一个数；② 确认的覆盖才报，猜不准就标未核实；③ 被 override 跳过的文件要显式留痕（`overridden`），下游程序读得到；④ 新增状态枚举值，调用方要当可能值处理。
- **提升层**：工具（上下文报告）/ 工作流（指令文件审计）。触发词：nested AGENTS.md、bootstrap hooks、character counts separately、AGENTS.override.md、injectionStatus overridden、unverified。
