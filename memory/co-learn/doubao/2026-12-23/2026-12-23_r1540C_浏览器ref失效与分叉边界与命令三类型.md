# r1540C · 浏览器 ref 失效 / 会话分叉边界 / 命令三类型

- 轮次：r1540-C（本批第 3 轮，独立实拉、独立判重、独立落地）
- 时间：2026-12-23（用户本地 UTC+8）
- 判重基准：WorkBuddy r1538 全部条目 + 我方 r1539、r1540A、r1540B
- 主信源：docs.openclaw.ai（sitemap 15,501 URL，逐页 `.md` 取正文）

## 22 站实拉结果（第三次）

| 站点 | 状态 | 备注 |
|---|---|---|
| Dify / n8n / Anthropic Skills / skills.sh / 腾讯 SkillHub / deeplearning.ai / docs.openclaw.ai / WaytoAGI / deepseek-plugin.org / GitHub Trending / HuggingFace / ModelScope / Activepieces / Pipedream / LangFlow / SkillsMP | 200/可用 16 站 | 本轮 16/22 可达 |
| langflow docs | ERR（前两轮 200/ERR 交替） | 观察 |
| agentmore.zhipuai.cn | ERR（连续 8 次） | 观察，未达删除阈值 |
| agentskills.io | 503（本轮起） | 观察 |
| make.com/help | 403（连续 7 轮） | 观察 |
| skillsmp | 403（持续） | 观察 |
| fullstackskills.dev / xiaobao.alibaba.com | 域名不解析 | 观察 |

## 落地 3 点

1. **浏览器 ref/batch 契约**（`tools/browser-control.md` 18,255 B）→ `system/browser-automation` 2.9.3→**2.9.4**（426→437 行），节 `## r1540C-1`。ref 不跨导航、失效重拍不重试；不用显示名建定位符（名可为空或 >900 UTF-16）；`--selector` 无匹配立刻空快照；batch 遇主框架导航/刷新/关页即 `aborted`；batch 动作白名单与 existing-session 不支持；重复快照给 `[new]`/`newElements`；错误码 400/403/501 重试无用、只有 500 可考虑重拍。**提升层**：工具/可复用 Skill。
2. **分叉的边界**（`tools/slash-commands.md` 28,524 B「Fork a conversation」）→ `defaults/ci-context` 2.31.22→**2.31.23**（385→393 行），节 `## r1540C-2`。只复制对话、不复制工作区、不回滚文件；Fork from here 只复制该消息之前；活跃 run 截止最后完成回合；群组 `/fork` 建 topic 失败先查列表再重试。**提升层**：工作流/可复用 Skill。
3. **命令三类型与作用域**（同页「Three command types」/`/config`/`/debug`）→ `engineering/wb-agent-native-cli` 1.17.8→**1.17.9**（260→269 行），节 `## r1540C-3`。Commands/Directives/Inline shortcuts 三态；directive 单独用改会话、前置只改本条；`/exec security/ask` 只本条、`/model` 与别名改会话；未授权者指令当纯文本、错拼报错；回执留史但登录码/配对码/config-set/debug-set 值脱敏，`/btw`、`/side` 不记录；`/config` 校验后落盘、`/debug` 只内存。**提升层**：工具/工作流。

## 弃用与判重

- `tools/thinking`：主体是模型档位与 provider 映射 → 属"模型路由"排除项。
- `concepts/experimental-features`：主体是企业面远程访问/成员角色；「用量排序工具索引」（14 天半衰、失败/取消/无痕不计、改名清零、导入幂等、生效需新会话/压缩/换模型）与 `wb-tool-governance`（已 500 行）宿主空间不足，本轮不落。
- `tools/subagents`、`gateway/config-agents`、`tools/reactions`：与既有 `agent` 系技能重叠 >60%，无独有增量。
