# 2026-11-19 · 学习轮 r972A（模块 MT + SI · Tool Search 成本面 / 会话身份授权）

## 落地（12 点：MT 6 + SI 6）

### `defaults/wb-max-token-saver` 1.139.0 → 1.140.0

| 点 | 内容 | 提升层 |
|---|---|---|
| 1 | 两模式 tools/directory；压缩不总更省，小目录或发现轮次抵消时应设 false | 工具/工作流 |
| 2 | 能力目录 ≤18,000 字符、按名排序、缓存边界之上、未变快照复用；易变内容不入目录 | 工具/工作流 |
| 3 | MCP 目录四重有界：精确 ID+不可信标注、名 ≤128、描述一行 ≤96（NFKC/清洗）、4,096 字节 | 工具/治理 |
| 4 | 溢出降级：丢描述→按服务器计行（最大先）→并一行；绝不静默省略，结尾指向 tool_search | 工具/工作流 |
| 5 | include/exclude：字段 AND、列表 OR、排除优先、`*` 无正则；呈现非授权；同名用精确 ID | 治理/工具 |
| 6 | 客户端工具不入目录（保缓存前缀）；每轮重建；失败服务器当轮缺席；无效参数有界诊断+脱敏 | 工具/工作流 |

### `system/si-safety-governance` 2.5.0 → 2.6.0

| 点 | 内容 | 提升层 |
|---|---|---|
| 1 | `user`＝已验证请求者；省略用最初请求者（即使被 steer）；未知/撤销被拒 | 治理/工具 |
| 2 | 选中≠请求≠批准：作者/执行权限/发起 agent/审批响应四事实独立；子不继承名册 | 治理 |
| 3 | 续跑保留 caller 权限；来宾续跑仍是来宾；无归属宿主事件用会话主体权限 | 治理/工作流 |
| 4 | 效果前再校验；`sessions_create` 继承沙箱/工具策略/权限模式，绝不更宽松 | 治理 |
| 5 | `sessions_create` 非受监督 run、无完成事件；runStarted 与 runError 是两态，重试前先查 | 工作流 |
| 6 | 审计：拒绝同一类型化决策；私有事实存不透明引用；公开只显示未验证 record；成功≠enforced | 治理 |

## 判非

MT：18,000/4,096/BM25 均 0 命中；code mode 见 r971C（不同面）。SI：requester 1、enforced 0；r720B 已有"续跑沿用 spawn 时 requester 策略"，本点只取"来宾不继承+无归属事件"增量。

## 10 站实拉（A972）

dify 234590(4a254539864c)｜n8n 493994(36e98d09fba4)｜langflow 34883(1916762f6efd)｜activepieces 237192(b1b9c96a3285)｜pipedream 213909(ad6e7274db62)｜**agentskills 249780(5ffe8fc75dde) 恢复且变**｜**skills.sh 925174(e0d22a03fa05) 变**｜openclaw 305315(099867458283)｜modelscope 4683(797f4abee901)｜waytoagi 232680(4be5ce553f7a)

深源：tools/tool-search 34,861/`17e795e84dbf`；concepts/session-tool 64,445/`78ce24c3e872`。

## 复核

wb-max-token-saver 1.140.0 / 103,445 B；si-safety-governance 2.6.0 / 94,248 B；索引校验通过。
