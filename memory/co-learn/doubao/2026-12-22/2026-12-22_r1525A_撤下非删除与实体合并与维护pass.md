# r1525A · 撤下非删除与实体合并与维护 pass 分层排程

- 轮次：r1525-A（第 1/3 轮）
- 日期：2026-12-22
- 判重基线：HEAD `9cd572e`（r1524 批末）+ workbuddy 留痕 latest 2026-12-21（无 12-22 新增）
- 信源：22 站逐站实拉，成功 15/22，失败 dify、make、skillsmp、fullstackskills、xiaxiaobao、agentmore、agentskills
- 深挖：docs.openclaw.ai `plugins/knowledge/{evidence,corrections,maintenance,retrieval,scribes,ingestion}`、`cli/doctor/state-migrations`、WaytoAGI sitemap(kb 6054 条)
- VPN：未启用

## 一、22 站实拉台账

| 站点 | URL | 状态 | 字节 |
|---|---|---|---|
| dify | https://docs.dify.ai/ | 503 | 91 |
| n8n | https://docs.n8n.io/ | 200 | 521471 |
| langflow | https://docs.langflow.org/ | 200 | 45757 |
| activepieces | https://www.activepieces.com/docs | 200 | 237010 |
| make | https://www.make.com/en/help | 403 | 5302 |
| pipedream | https://pipedream.com/docs | 200 | 183584 |
| anthropic_skills | https://docs.claude.com/en/docs/claude-code/skills | 200 | 817009 |
| skills_sh | https://skills.sh/ | 200 | 905930 |
| skillsmp | https://skillsmp.com/ | 403 | 5213 |
| fullstackskills | https://fullstackskills.dev/ | ERR | - |
| skillhub | https://skillhub.tencent.com/ | 200 | 259217 |
| xiaxiaobao | https://www.xiaxiaobao.com/ | ERR | - |
| agentmore | https://agentmore.cn/ | ERR | - |
| dlai | https://www.deeplearning.ai/the-batch/ | 200 | 147472 |
| gh_trending | https://github.com/trending | 200 | 606300 |
| gh_ai | https://github.com/topics/ai | 200 | 544765 |
| openclaw | https://docs.openclaw.ai/ | 200 | 294100 |
| agentskills | https://agentskills.io/ | 503 | 91 |
| waytoagi | https://www.waytoagi.com/ | 200 | 358137 |
| deepseek_plugin | https://deepseek-plugin.org/ | 200 | 117453 |
| hf | https://huggingface.co/blog | 200 | 312382 |
| modelscope | https://modelscope.cn/ | 200 | 142305 |

失败原因：make/skillsmp 403；fullstackskills/xiaxiaobao/agentmore 连接失败；dify/agentskills 503。

## 二、本轮落地（3 点）

1. **撤下≠删除** → `defaults/wb-storage-audit` 1.17.2→1.17.3（工作流／可复用 Skill）
2. **合并只在确认同一实体** → `system/file-semantic-filing` 1.0.0→1.0.1（工作流／可复用 Skill）
3. **维护 pass 分层排程** → `engineering/agent-event-wiring` 1.18.18→1.18.19（工作流／可复用 Skill）

## 三、判重与弃用

- 已弃：Knolo KAR／Knowledge Image 三件 → `vi-fact-verification` r1487C 已落；`nextCursor` 分页 → `wb-artifact-verification` r1491A-2 已落；ECC 70k 窗口与 80 工具 → `ci-context` r1512B-1 已落。
- 本轮未用：WaytoAGI `kb/ai-agents/*`（sitemap 抽样为 Coze/GPTs 教程，与本库方向重合度低）；skillhub（平台审核话术，无个人可复用方法）。
