# r1591A · 2026-12-25（14 站全量重拉 + openclaw 12.8 §Memory/§Updates/§Other QOL/§Other Bug Fixes 余段）

## 一、14 站实拉台账（14/14 返回 200，2 次重试）

| 站点 | 字节 | sha256-12 | 备注 |
|---|---|---|---|
| dify | 180378 | 86836e8972d0 | 503 重试 1 次成功；同 r1590 |
| n8n | 521571 | 7eba22361a38 | 同 |
| langflow | 45779 | 2bba65999a96 | 同 |
| activepieces | 237393 | 418507897979 | 哈希变（渲染抖动） |
| pipedream | 178008 | 5542a515e5d7 | 同 |
| anthropic-skills | 238201 | e98df67de8d8 | 哈希变、字节同 |
| skills-sh | 943937 | 2533184bfbc5 | RemoteDisconnected 重试 1 次成功；哈希变、字节同 |
| skillhub | 339739 | 0b789c6686cd | 哈希变 |
| deeplearning | 163940 | 70286ac2f587 | 哈希变、字节同 |
| trending | 626114 | 151b2fe8e869 | 哈希变；今日榜 18 仓（新见 nextlevelbuilder/ui-ux-pro-max-skill、google/skills、anthropics/sandbox-runtime、NVIDIA/NOCA、alibaba/open-code-review 等），本轮不深挖 |
| topics-ai | 544949 | 20211ee9c33c | −1 B |
| openclaw | 291054 | bb62e8240469 | 同 |
| waytoagi | 380705 | 6f14c5eb11a5 | 同 |
| deepseek-plugin | 118093 | dea4f41900b9 | 哈希变 |

## 二、openclaw 版本差集

- `releases/2026.12.8.md` 200 / 50,218 B / 1,118 行（r1590 已挖 §Native Apps、§Models、§Automations、§Browser、§Plugins、§Security）。
- 本轮补挖 12.8 剩余四段：§Memory 278–306、§Updates and Maintenance 116–241、§Other QOL 969–993、§Other Bug Fixes 993–1118。
- 版本端点复测：`2026.12.13/14/15/16/17/18` 均 200（42 KB–541 KB，历史轮已挖）；`2026.12.21`–`12.25` 仍 404。
- 本轮候选弃落：#216802（工具策略预检缺工具不启动）与 `agent/agent-guild` r1525B-1 重叠 >60%；#215985（EBUSY 可再生锁文件）已由 `defaults/wb-storage-audit` 2026.12.8 EBUSY 条覆盖；#215340/#216504（等自己 Gateway 启动迁移、拒竞争更新）已由 `engineering/wb-execute-discipline` 覆盖；#216654（旧版读新版库报版本不兼容而非 schema 损坏）与 `engineering/ei-reliability` r1505A-2「双向拒绝」重叠 >60%；#216668/#216995/#216362/#216526/#216582/#213182 属性能/内存细节，判据弱。

## 三、落地 6 点（双键查重通过）

1. **r1591A-1** `meta/mi-memory` **1.7.2→1.7.3**（#217008）：成功的 `memory_search` 回包从给模型的文本里去掉 backend/timing/hit-count 诊断，结果/警告/引用照留，诊断只进结构化 `details.debug`。
2. **r1591A-2** `engineering/wb-release-maintain` **1.225.20→1.225.21**（#216574）：Bash Git 重装指定非 main 分支改用远端提交的 detached checkout，不再重置本地分支、不丢未推提交。
3. **r1591A-3** `engineering/ei-reliability` **3.91.13→3.91.14**（#216731）：一次性 `agent --local` 正常退出前等同作用域后台 `exec` 在既有 deadline 内跑完再清理；独立服务与被收养会话不动（更新旧条 r966B2-6 的旧行为）。
4. **r1591A-4** `engineering/execution-intelligence` **1.11.39→1.11.40**（#217041）：另一客户端删并重建同 key 会话后，TUI 重连不得沿用旧队列的「agent is busy」状态，新提示词立即发。
5. **r1591A-5** `system/automation-delivery-contract` **1.40.19→1.40.20**（#216138）：静默子任务完成不再误报「could not be delivered」；真未投递的 follow-up 改为告知「已保存到下一轮」，不再要用户回复。
6. **r1591A-6** `defaults/wb-context-compressor` **4.111.11→4.111.12**（#216128）：大批量/重叠子代理批量收集给并发读转录设上限，避免把有答案的转录读成截断的「不可用预览」。

## 四、功能套件

wb-ponytail 498 行 / wb-max-token-saver 499 行 / wb-context-compressor 500 行（4.111.12，本轮吸收 r1591A-6 并发读上限）——覆盖完整，无增删。

## 五、门禁

四件 rc=0；pointer 模式，正文入 KB；六个宿主均 ≤499 行（trim 空白行到预算内）。
## 六、顺手补的库内缺口

- `meta/ti-critical-reasoning`：SKILL.md 的 `## r1450B-2`（SCAMBRIDGE 三层拆解）在 KB 缺节，`skill_gap_audit --full --kb-diff origin/main` 报硬缺口 1 → 已从 SKILL.md 抄回 KB 一节，复跑硬缺口 0。
