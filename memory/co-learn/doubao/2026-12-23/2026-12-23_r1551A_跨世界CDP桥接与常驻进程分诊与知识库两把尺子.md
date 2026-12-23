# r1551A · 跨世界 CDP 桥接 / 常驻进程内存分诊 / 知识库两把尺子

- 轮次：r1551-A（2026-12-23，16 站全量逐站实拉，全 200）
- 落地：3 点 / 3 文件（system/remote-exec-world 1.10.13、system/windows-agent-workstation 1.1.0、defaults/wb-storage-audit 1.17.17）
- 查重：来源标识＋概念词双键；`portproxy`/`v4tov6`/`MALLOC_ARENA_MAX`/`heap_threshold`/`rss_growth`/`SIGABRT`/`core_pattern`/`Economical`/`Knowledge Data Storage` 全库 0 命中

## 16 站实拉字节

| 站 | HTTP | 字节 |
|---|---|---|
| docs.dify.ai | 200 | 178,804 |
| docs.n8n.io | 200 | 521,573 |
| docs.langflow.org | 200 | 45,779 |
| activepieces.com/docs | 200 | 237,032 |
| pipedream.com/docs | 200 | 183,600 |
| github.com/anthropics/skills | 200 | 237,913 |
| skills.sh | 200 | 943,936 |
| skillhub.tencent.com | 200 | 349,037 |
| deeplearning.ai/the-batch | 200 | 146,945 |
| github.com/trending | 200 | 656,967 |
| github.com/topics/ai | 200 | 544,970 |
| docs.openclaw.ai | 200 | 290,896 |
| waytoagi.com | 200 | 379,298 |
| deepseek-plugin.org | 200 | 117,714 |
| huggingface.co/models | 200 | 399,273 |
| modelscope.cn/models | 200 | 4,672（空壳） |

深挖页（openclaw）：`tools/browser-wsl2-windows-remote-cdp-troubleshooting` 14,778 B、`gateway/troubleshooting/gateway-service-and-process` 12,462 B、`channels/telegram/rich-messages-and-media` 14,794 B、`channels/troubleshooting-teams-slack-telegram` 12,491 B、`gateway/protocol/rpc-talk-config-and-agents` 32,727 B；Dify：`use-dify/knowledge/knowledge-storage-limit` 5,050 B、`use-dify/workspace/app-run-limits` 3,137 B。

## 落地点

1. **system/remote-exec-world 1.10.12→1.10.13**（`## r1551A-1`）：WSL2 与 Windows 两个 loopback 不是同一台；CDP 五层定位；Chrome 136+ 必须独立 `--user-data-dir`；portproxy 自环与 `[::1]`/v4tov6；CDP 只绑 loopback；误导性报错归类（`control-ui-insecure-auth`/`token_missing`/`pairing required` 都不是传输故障）。提升层：工具/工作流/Skill。
2. **system/windows-agent-workstation 1.0.0→1.1.0**（`## r1551A-2`）：`memory pressure` 三种 reason 分治；`status=6/ABRT` + `malloc(): invalid next->prev_inuse` 是原生内存损坏不是 OOM；core 含凭据须私有；`NODE_OPTIONS` 只在启动时生效且被子进程继承；`MALLOC_ARENA_MAX=2`。提升层：工具/工作流/Skill。
3. **defaults/wb-storage-audit 1.17.16→1.17.17**（`## r1551A-3`）：文档配额按条（禁用/归档/失败都算）与知识数据存储按 chunk+向量两把尺子；Economical 不占存储、agent 库双存、视觉 embedding 每图一条、模型维度差一倍；用量非实时、删除后台回收；满库时经典库连启停都禁但 Service API 可改状态、agent 库搜索删除仍可用；降级不删数据；调大 chunk 省存储但降精度。提升层：工具/工作流/Skill。

## 弃用方向（判重失败，未落地）

- `mattpocock/skills` `writing-for-agents`（两载荷/信息层级/完成判据/引导词/否定陷阱）—— 已由 `## r1294A-1` 完整落地 `engineering/wb-skill-authoring`，逐串命中，弃。
- DeepLearning.AI The Batch issue 384 主体为模型与硬件新闻（GPT-6.3 / Qwen4 / TRACE Act），按"剔除模型路由与本地部署"约束不投入。
- Matrix push rules、Teams/Slack/Telegram 频道排障：与个人用户场景不匹配，未落。
