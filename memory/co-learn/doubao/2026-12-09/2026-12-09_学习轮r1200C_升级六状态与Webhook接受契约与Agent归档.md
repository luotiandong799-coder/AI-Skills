# 2026-12-09 学习轮 r1200C：升级六状态、Webhook 接受契约与 Agent 归档

来源实拉：2026-12-09 r1200C（22 站逐站重拉；独立于 A/B 轮，重新判重）

## 一、22 站实拉结果

| 站点 | HTTP | 字节 |
|---|---|---|
| Activepieces | 200 | 325358 |
| 智谱 AgentMore | 200 | 6231 |
| agentskills.io | 000 | 0 |
| GitHub AI topic | 429 | 11043 |
| Anthropic Skills | 200 | 768171 |
| deepseek-plugin.org | 200 | 57896 |
| Dify | 200 | 484440 |
| deeplearning.ai | 200 | 165116 |
| Full Stack Skills | 000 | 0 |
| Hugging Face | 200 | 182599 |
| LangFlow | 200 | 488525 |
| Make | 403 | 4951 |
| ModelScope | 200 | 4710 |
| n8n | 200 | 476060 |
| OpenClaw docs | 200 | 303612 |
| Pipedream | 200 | 370414 |
| 腾讯 SkillHub | 200 | 343872 |
| SkillsMP | 403 | 4945 |
| skills.sh | 200 | 916139 |
| GitHub Trending | 200 | 571439 |
| WaytoAGI | 200 | 355161 |
| 阿里虾小宝 | 000 | 0 |

200 共 17 站；GitHub AI topic 本轮 429（11,043B 限流页）；Make 403、SkillsMP 403；agentskills.io、Full Stack、阿里虾小宝 000。未删信源。

## 二、深挖页面

| 页面 / 仓库 | URL | 结果 |
|---|---|---|
| LFX 兼容性 | https://docs.langflow.org/lfx-compatibility | 200 / 37,355B；正文 187 行 |
| 触发器 Webhook | https://docs.langflow.org/deployment-trigger-webhooks | 200 / 47,919B；正文 322 行 |
| LangFlow Memory | https://docs.langflow.org/memory | 200 / 36,936B；判重后不落 |
| Flow DevOps SDK | https://docs.langflow.org/flow-devops-sdk | 200 / 55,226B；命令面已有覆盖，不落 |
| API key 与认证 | https://docs.langflow.org/api-keys-and-authentication | 200 / 212,496B；密钥即身份已有覆盖，不落 |
| n8n Changelog | https://docs.n8n.io/changelog/ | 200 / 1,399,893B；取 3.3/3.4 段 |
| Claude Code Skills | https://code.claude.com/docs/en/skills.md | 200 / 112,260B；frontmatter 已有覆盖，不落 |
| ruflo README | https://raw.githubusercontent.com/ruvnet/ruflo/main/README.md | 200 / 37,296B；联邦偏企业，不落 |
| Decepticon README | https://raw.githubusercontent.com/BitterSecurity/Decepticon/main/README.md | 200 / 17,353B；红队企业向，不落 |

## 三、判重结论（双键：来源标识 + 概念词）

| 候选 | 判重结果 | 处理 |
|---|---|---|
| LFX 六状态（OK/SAFE/BREAKING/BLOCKED/CUSTOMIZED/RETIRED） | 既有条目只写兼容矩阵与 check/safe；`RETIRED`、`CUSTOMIZED`、`lfx~=` 全库 0 命中，重叠约 50% | **落地 C-1** |
| LangFlow 触发器 Webhook 接受契约 | `X-Langflow-Signature`、`Rejected requests do not appear`、`one trigger node` 均 0 命中；仅 Slack signing-secret 另有覆盖，重叠约 25% | **落地 C-2** |
| n8n 3.3 Agent 归档/恢复 | `archive_agent`、`Unarchive`、`Show archived agents`、`includeArchived` 均 0 命中 | **落地 C-3** |
| LangFlow Memory 两阶段提交 | 已被 r185C 完整覆盖（MemoryBasePreprocessingOutput / sync cursor / 去重 join），重叠 >80% | 不落 |
| Flow DevOps SDK 命令族 | `lfx init/validate/status/push/requirements/serve` 已被 r243A、r266A 覆盖 | 不落 |
| LangFlow API key 继承创建者权限 | 已被 r1154C「密钥即身份」与 si-safety 覆盖 | 不落 |
| Claude Code skill frontmatter 全字段 | `disable-model-invocation`、`context: fork`、`allowed-tools`、`1,536`、`25,000` 均已有条目 | 不落 |
| n8n durable scheduler | 已被 r354A/B/C 与 KB L24674 覆盖 | 不落 |
| n8n 3.4 node/credential policies | 企业级治理，按用户规则不投入 | 不落 |

## 四、本轮三个真独点

1. **C-1 升级检查六状态**（提升层：工具 / 工作流）——`lfx upgrade` 默认只读；只有 `[SAFE]` 可 `--write` 自动写；`[BREAKING]` 会丢连接/存值；`[BLOCKED]` 是类型或 bundle 缺失；`[CUSTOMIZED]` 仅在 `--strict` 下失败；`[RETIRED]` 运行时必失败且 `--write` 也非零。`langflow upgrade-check` 在升级服务器前做全库只读体检。落在 `engineering/wb-release-maintain/SKILL.md`。
2. **C-2 Webhook 入口接受契约**（提升层：工具 / 工作流）——先落库再 `202`、`404` 即拒；同秒同 body 只算一个事件；拒绝不进事件历史只进授权审计；签名字段、300s 容差、1 MiB 上限；一个画布仅一个触发器节点，多节点画布不能激活。落在 `engineering/wb-execute-discipline/SKILL.md`。
3. **C-3 Agent 归档是下线不是删除**（提升层：工具 / 工作流）——归档取消发布、断渠道、停定时，但保留配置/版本/会话/日志/记忆/知识/渠道设置；归档态只读且默认隐藏；恢复后仍是未发布，必须重新 publish；sub-agent 引用悬空需先恢复；MCP `archive_agent` 取代 `delete_agent`。落在 `engineering/wb-release-maintain/SKILL.md`。

## 五、收尾

- `wb-release-maintain` 1.186.0 → 1.187.0（C-1、C-3）
- `wb-execute-discipline` 1.486.0 → 1.487.0（C-2）
- 本轮新增 3 个真独点，均给出提升层；无编造、无凑数。
