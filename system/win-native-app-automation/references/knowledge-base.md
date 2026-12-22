## r1533B-2 · 工具失败按"它可能改了什么"分流：只读的再观察、可能变更且结果未知的先对账、没发出去的不算不确定 · 来源：同上 `agent/docs/guides/budgets-and-audit.md`（SHA `be0138b6647edb81a2a9189d27b53bbc5ff74834`）

- **★分流依据是副作用面，不是错误类型**：原文 `Tool failures are handled by what the tool could have changed`。截屏、无障碍读取、缩放、图像分析、等待、只读终端/浏览器/文件操作都算**只读**；执行命令的 `task_command` **不算只读**。
- **★只读失败 → 重新观察，不当作已变更**：失败后让模型再观察一次，只有修正次数超过 `tool_retries` 才判该步失败。
- **★"可能变更"是保守档，未知一律按可变处理**：`Unknown tools and commands are treated as mutating`；一旦结果未知或服务报告可能有副作用，该步以 `uncertain_call_id` 结束，**先对账目标现场再继续**，不许直接重试。
- **★没发出去的调用永不算不确定**：`Calls rejected before they are sent are never marked uncertain`——被参数校验或策略拦下的调用可以放心重试。
- **★重试预算与失败码要分开记账**：`tool_retries`（默认 3）只数**同一工具的连续修正**；用尽后用**最后一次读工具的失败码**报错（如 `service_transport_error`），若修正的是参数这类问题则报 `tool_retries_exhausted`。
- **★被暂停/重启打断的只读调用，结果从历史里补**：`Read-only calls interrupted by a pause or restart are answered in the saved history so the step can resume`——重放只读调用是安全的，重放写调用不是。
- **判据**：一次点击/一次提交返回超时，先问"它有没有可能已经生效"；答"可能"就只能去现场查，不能重发。
- **提升层**：工作流（GUI/远端操作的失败处置）／工具（不确定态与对账字段）／可复用 Skill（副作用分级清单）。触发词：uncertain_call_id、只读 vs 可变、tool_retries、对账、rejected before sent。
