# r1591C · 2026-12-25（14 站全量重拉 + openclaw 12.20 §Plugins/§Automations/§Other Bug Fixes 余段）

## 一、14 站实拉台账（14/14 首跑 200）

| 站点 | 字节 | sha256-12 | 备注 |
|---|---|---|---|
| dify | 180378 | 86836e8972d0 | 同 |
| n8n | 521571 | 7eba22361a38 | 同 |
| langflow | 45779 | 2bba65999a96 | 同 |
| activepieces | 237393 | 155680404b1b | 哈希变（渲染抖动） |
| pipedream | 178008 | 5542a515e5d7 | 同 |
| anthropic-skills | 238201 | 4bc230737b50 | −38 B（回到 238,201） |
| skills-sh | 943937 | 2533184bfbc5 | 同 |
| skillhub | 339729 | a104b33cd283 | +1 B |
| deeplearning | 163940 | 071f26039738 | 同 B 轮 |
| trending | 626120 | 2e450c3b97bd | +10 B |
| topics-ai | 544954 | 86300fc9cea4 | +4 B |
| openclaw | 291054 | bb62e8240469 | 同 |
| waytoagi | 380705 | 6f14c5eb11a5 | 同 |
| deepseek-plugin | 118093 | dea4f41900b9 | 同 |

## 二、openclaw 版本差集

- `releases/2026.12.19.md`（2,950 行）：§Other Bug Fixes（2670–2950）经 r1589C 整段筛过（只余平台细节/同族条），本轮不再落。
- `releases/2026.12.20.md`（1,684 行，72,152 B）：本轮取未挖余段 §Plugins and Integrations 尾部（#228882/#219229/#230868）、§Automations and Scheduling（#230844 等）、§Other Bug Fixes（#227648/#227595）。

## 三、落地 6 点（双键查重通过）

1. **r1591C-1** `engineering/wb-artifact-verification` **2.607.14→2.607.15**（#227648）：补丁以空行开头时，空行是定位锚点；锚点行缺失→编辑失败且文件一字不改，不能把改动落到文件末尾。
2. **r1591C-2** `defaults/wb-context-compressor` **4.111.12→4.111.13**（#227595）：同一张图同时以路径和等价媒体引用给出时只计一次——附件额度按内容等价去重，不按引用次数。
3. **r1591C-3** `system/gateway-hardening` **1.18.39→1.18.40**（#228882）：配置变更同时重载插件与频道时两者互相等会把回话与频道重启卡到 5 分钟；并行重载不能做成互相等待。
4. **r1591C-4** `defaults/wb-flow-automation` **1.31.11→1.31.12**（#219229）：排队的 follow-up 必须钉住原会话（排队时写入投递目标），插件才能投回正确聊天（Telegram/飞书）。
5. **r1591C-5** `engineering/agent-capability-assembly` **1.48.16→1.48.17**（#230868）：目录/频道能力检查的 JSON 结果里清出插件安装提示；非交互登录/登出改为直接说明缺哪个插件、怎么装。
6. **r1591C-6** `system/automation-delivery-contract` **1.40.20→1.40.21**（#230844）：定时触发器要用创建时已批准的工具去检查条件——创建它的对话回合结束后权限不得失效。

## 四、弃落

- #231000（新尝试失败不得把上一轮回复当本次结果）：已由 `engineering/execution-intelligence` r1588C-6 覆盖（逐串命中 `earlier reply as result`）。
- #231285 / #229725 / #203597（YAML 注释、Markdown 注释、JSONC 大整数）：已由 r1588C-5 文本级补丁条覆盖。
- #227593（一次性提醒与流/事件调度互转的清理策略）：已由 r966B2-4 / wb-execute-discipline「一次性任务自删看交付确认」覆盖。
- 12.20 §Models 段：限流重试保指令与工具结果、512 KiB 恢复预算已由 r1588A-6 覆盖；重启恢复等在飞工具已由 r1588A-4 覆盖；余为模型/provider 路由细节（不投入）。
- #230824 / #230830（显示名 vs agent ID 解析）：与 `engineering/agent-capability-assembly` r1581C-2「名字解析命中多个即失败」同族。
- #214593（30 天成本口径）/ #231283（云 worker 失败后可归档）/ #231374（目录删除后指定新全路径）/ #222544（非全局安装的定时备份）/ #230876（Bun 1.5 分批触发）/ #231084 / #230125 / #231428：口径细节或平台特例，判据弱（#230125/#231084/#231428 已在 r1589C 或本轮前弃落清单内）。

## 五、功能套件

wb-ponytail 498 行 / wb-max-token-saver 499 行 / wb-context-compressor 500 行（4.111.13，本轮吸收 r1591C-2 附件等价去重）——覆盖完整，无增删。

## 六、门禁

四件 rc=0（142 个 SKILL.md，硬缺口 0，软告警 15）；pointer 模式，正文入 KB；六个宿主均 499 行。