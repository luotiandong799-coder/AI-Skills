# r1590B · 2026-12-24（14 站全量重拉 + openclaw 12.8 §Models 585–730、12.11 §Other Bug Fixes 1334–1424）

## 一、14 站实拉台账（两跑合并，全部 200）

| 站点 | 字节 | sha256-12 | 备注 |
|---|---|---|---|
| dify | 180378 | 86836e8972d0 | 首跑未落盘，复跑 200，同哈希 |
| n8n | 521571 | 7eba22361a38 | 同 |
| langflow | 45779 | 2bba65999a96 | 首跑 200；复跑 503→重试成功（文件保留） |
| activepieces | 237393 | 2f6d169ac27e | 变（渲染抖动） |
| pipedream | 178008 | 5542a515e5d7 | 同 |
| anthropic-skills | 238201 | 1e7372ceeab0 | 同字节、哈希变 |
| skills-sh | 943937 | cab71ffe1469 | 503 重试 1 次成功（字节/哈希同 A） |
| skillhub | 339738 | 0caf9cbe08b9 | -1 B |
| deeplearning | 163940 | 3fb3473d1496 | 同 |
| trending | 626108 | dcfde8448485 | -6 B |
| topics-ai | 544950 | 64c096ca13ff | 同字节、哈希变 |
| openclaw | 291054 | bb62e8240469 | 同 |
| waytoagi | 380705 | 6f14c5eb11a5 | 同 |
| deepseek-plugin | 118093 | 270d6954b3d0 | 同 |

## 二、openclaw 版本差集

- 12.8 §Models 585–730（145 行）逐条扫；12.11 §Other Bug Fixes 1334–1424（90 行）逐条扫。
- #221787（UTF-8 跨写拆分挂起）经查已被 r1585A 覆盖，弃；12.12 大页（10,408 行）留作后续轮。

## 三、落地 6 点（双键查重通过）

1. **r1590B-1** `system/credential-scoping` **1.23.39→1.23.40**（#214028）：显式指定认证 profile 优先；点名的 profile 缺失直接报错，不回落 provider-wide key 换账号。
2. **r1590B-2** `engineering/execution-intelligence` **1.11.38→1.11.39**（#214571）：回合中途注入备注以 `NO_REPLY` 结尾时，不得吞掉已经完成并可见的答复。
3. **r1590B-3** `defaults/wb-context-compressor` **4.111.9→4.111.10**（#213011）：`sessions_history` 落在 50,000 字符到 80 KiB 预算之间的空档应内联，别误发 saved-file 通知多一轮文件读。
4. **r1590B-4** `defaults/wb-context-compressor` **4.111.10→4.111.11**（#218141）：fork 先试「省略大工具输出」能否回到上下文上限内，能就保留原对话而非摘要。
5. **r1590B-5** `engineering/agent-capability-assembly` **1.48.15→1.48.16**（#216947）：本地 `auto` 默认值不原样透传——省略该 hint 字段，显式值照传。
6. **r1590B-6** `engineering/wb-doc-file-intel` **1.24.13→1.24.14**（#173124）：保存大头像不动名字与指令字段，也不每轮把图片数据发给模型。

## 四、弃落

- #221787：已由 r1585A 覆盖。
- 12.8 Models 其余：Gemini 路由 strips open-record schema（provider 专项）、Ollama server URL / 模型级 headers / pin default model（同属「更具体层优先」family，B-1/B-5 已取其判据；平台实现细节）、ElevenLabs env key、Codex 图片 caption、Codex turn 内存释放等平台细节。
- 12.11 Bugs 其余：#217751（停一轮后可开新 goal）、#209840（恢复期间子结果到达致卡死）、#214547（保留会话下父缺子结果，与 r1588B 补投族重叠）、#218014 worktree 清理、#202937/#217919 内存/临时文件。

## 五、功能套件

wb-ponytail 498 行 / wb-max-token-saver 499 行 / wb-context-compressor 500 行（4.111.11，本轮吸收 B-3/B-4）——覆盖完整，无增删。

## 六、门禁

四件 rc=0；credential-scoping / execution-intelligence / wb-context-compressor / agent-capability-assembly 均 500 行；wb-doc-file-intel 486 行；pointer 模式，正文入 KB。
