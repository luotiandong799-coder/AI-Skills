# r1541A · 钩子白名单与同名覆盖 / 知识库 claims 与编译 / 技能检索兜底与字符成本

- 轮次：r1541-A（本批第 1 轮）
- 判重基准：WorkBuddy r1538 + 我方 r1539–r1540 全部条目
- 主信源：docs.openclaw.ai（sitemap 取页，逐页 `.md` 取正文）

## 22 站实拉（本轮）

可达 15/22：activepieces / anthropic(docs.claude.com skills) / deepseek / dls / ghtopic / hf / langflow / ms / n8n / openclaw / pipedream / tencenthub / trending / waytoagi + GitHub Trending。
不可达：dify 503（本轮新降）、agentmore 503、agentskills 503、make 403、skillsmp 403、skillssh RemoteDisconnected、fullstack 与 xiaobao 域名不解析。

## 落地 3 点

1. **钩子选择与同名覆盖**（`automation/hooks/configuration` 6,992 B）→ `system/gateway-hardening` 1.18.17→**1.18.18**（447→456），节 `## r1541A-1`。具名条目=白名单、加第一个会收窄原有开放发现；工作区钩子必须显式启用，且只能新增不能覆盖；同名覆盖权 插件＜托管＜extraDirs 后者胜；`env` 不改 process.env；钩子文件不监听，改代码要重启；`hooks.internal.handlers` 已退役。**提升层**：工具/工作流。
2. **知识库 claims 与编译时机**（`plugins/memory-wiki` 22,380 B）→ `research/local-semantic-search` 1.14.12→**1.14.13**（378→388），节 `## r1541A-2`。结论要带 id/status/confidence/evidence[]，证据要落到 path+lines；源改动与回滚都要下一次 compile 生效；九张健康报告里 `claim-health`/`contradictions` 才是清理信号；隐私分级单独出待审表；报告可重建但笔记不可恢复；digest 塞提示默认关。**提升层**：模型/工具/工作流。
3. **技能检索兜底与字符成本**（`tools/skills` 24,539 B）→ `defaults/wb-ponytail` 1.118.2→**1.118.3**（489→498），节 `## r1541A-3`。`skills_search` 默认 5/最多 20 条、query ≤1,000 字符；`coverage` 不全时空结果不作证据；`skills_read` ≤256 KiB、拒绝符号链接与越界路径；`read` 隐含 `skills_read`；`toolsAllow: []` 无技能工具；每技能 ≈97 字符固定成本，超 `maxSkillsPromptChars` 先缩描述。**提升层**：工具/工作流。

## 判重与弃用

- `concepts/messages`（inbound dedupe/debounce）：与 `pi-perception` r951C、r969A 重叠 >80%，无独有增量，弃。
- `concepts/agent-workspace`：「workspace 是默认 cwd 不是沙箱」已由 `system/remote-exec-world` §169 覆盖，弃。
- `tools/skills` 的 gating（`metadata.openclaw` / `always` 不越 os）已由 `agent-capability-assembly` r1404B-1 覆盖；revision 与会话快照已由 `wb-skill-sync` r1534C-2 覆盖——本条只取未被覆盖的检索兜底与字符成本。
