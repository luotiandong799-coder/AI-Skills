# 下沉节全文（SI 护栏审计下沉 · 2026-12-08）

> 从 SKILL.md 下沉，留单行路由，零丢失。

## r1173B-2 Langflow 自定义组件的可信模板模型

来源：docs.langflow.org `deployment-block-custom-components`（1.13.x，2026-12-08 实拉）。

- `LANGFLOW_ALLOW_CUSTOM_COMPONENTS=false` 同时阻断三件事：创建自定义组件、在可视化编辑器里改代码、运行已注册的内置代码执行组件；unset 或 true 时放行。**已有安装默认保持 true，必须显式收紧**，升级不会自动变严。
- 官方标注该开关是 **beta**，不能作为生产唯一防线；只要可能执行不可信或 LLM 生成的代码，就应把运行时放进隔离容器。
- 1.13.2 起，自定义组件创建与代码编辑**默认要求超级用户**；普通用户仍可用内置组件，但 Python Interpreter 这类代码执行组件除外。
- 存量 flow 里的自定义源码要由管理员审核并安装为 **trusted server template** 后，普通用户才能执行。
- 普通用户保存的组件源码必须与当前 trusted server template 一致；**过期源码在执行时被拒绝，而不是自动替换成新版本**。这条比“升级即生效”更安全，也意味着升级后旧 flow 会显式失败，需预留修复窗口。
- 调用方的 code policy 禁止本地进程时，可选本地 MCP server 的注册会被跳过。
- 可复用判据：判断一个“代码执行开关”是否够用，看四点——默认值是否安全、是否区分超级用户与普通用户、是否有审核后的可信模板、版本漂移时是拒绝还是静默替换。



## r1173C-2 作用域策略叠加的单调加严规则

来源：docs.openclaw.ai `cli/policy/scopes`（2026-12-08 实拉）。

- `scopes.<name>` 用于让指定 agent 或 channel 比全局基线更严；**scope 名只是标签**，匹配靠内部的 `agentIds` / `channelIds` 选择器。
- 叠加是**加法**：全局规则照常运行，作用域规则可对同一证据追加自己的 finding，不是替换。
- `agentIds` 若不在 `agents.entries.*` 里，**不跳过**，而是按继承的全局/默认姿态评估该作用域规则——防止“写了限定却因未注册而静默失效”。
- 同一 agent 可出现在多个 scope（只要各 scope 管不同字段）；**同一字段被重复声明时必须等严或更严**：allow-list 只能是子集、deny-list 只能是超集、必需布尔值必须一致；更弱的重复声明会被拒绝。
- 容器姿态规则只在被匹配 agent 的 sandbox 后端能提供相应证据时才检查，避免对不支持的 backend 做假判定。
- 可复用规则：写“更严覆盖”配置时校验三件事——选择器未命中不得静默放行、同字段重复声明必须单调加严、无法取证的规则要显式标为不可判定而不是默认通过。



## r1173C-3 审批有效策略的合成与不确定态处理

来源：docs.openclaw.ai `cli/approvals`（2026-12-08 实拉）。

- `approvals get` 展示三层：请求的 `tools.exec` 策略、主机 approvals 文件策略、**合并后的有效结果**；带 host-native 策略的节点（如 Windows companion）直接显示该策略，不再套用文件策略的合并算法。
- 优先级明确：**主机 approvals 文档是可执行的真相源**；请求策略只能表达意图（可收窄或放宽），有效结果由主机规则推导。`--node` 则把节点主机文档与 gateway 的 `tools.exec` 两者叠加，运行时都生效。
- gateway 配置不可用时，CLI 回退到节点 approvals 快照并**注明这是快照**；无凭据、Gateway 版本过旧、回复不确定，**一律不回退为直接本地写入**。
- 保存带 **snapshot-hash compare-and-set**；哈希过期必须重新加载并重放编辑，不能盲写覆盖。
- 保存结果不确定时，先 `approvals get --json` 核对再重试；路由只改变写入传输通道，**不改变任何策略或授权能执行什么**。
- `resolve` 的三态是 `allow-once` / `allow-always` / `deny`。
- 可复用规则：审批系统要区分“请求意图 / 主机真相 / 有效合成”，并把“不确定”当作独立状态处理——不回退、不重放、先取证再动作。



