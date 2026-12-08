# r1187-C 学习轮：Tool Search 族级可见性 / apply_patch 目标规则 / 流式块边界

- 时间：2026-12-09（CST）
- 轮次：r1187-C（本批第 3 轮）
- 环境：vm / Linux / Bash
- 判重双键：来源标识（docs.openclaw.ai 具体路径）+ 概念词（族级可见性 / 选择器排除恒赢 / 目标路径不存在 / 四层工作区边界 / text_end 与 message_end / 只冻结未定尾）

## 一、22 站逐站实拉（C 轮独立重拉，未复用 A/B 文件）

| # | 站点 | 状态 | 字节 |
|---|---|---|---|
| 01 | https://dify.ai/ | 200 | 484,440 |
| 02 | https://n8n.io/ | 200 | 476,059 |
| 03 | https://www.langflow.org/ | 200 | 2,216,805 |
| 04 | https://www.activepieces.com/ | 200 | 325,358 |
| 05 | https://www.make.com/en/help | 403 | 5,050 |
| 06 | https://pipedream.com/ | 503 | 181 |
| 07 | https://docs.claude.com/en/docs/agents-and-tools/agent-skills/overview | 200 | 315,152 |
| 08 | https://skills.sh/ | 200 | 920,981 |
| 09 | https://skillsmp.com/ | 403 | 5,018 |
| 10 | https://fullstackskills.dev/ | 000 | 0 |
| 11 | https://skillhub.tencent.com/ | 200 | 7,371 |
| 12 | https://xiaobao.aliyun.com/ | 000 | 0 |
| 13 | https://agentmore.zhipuai.cn/ | 000 | 0 |
| 14 | https://www.deeplearning.ai/ | 200 | 165,265 |
| 15 | https://github.com/trending | 200 | 660,520 |
| 16 | https://github.com/topics/ai | 200 | 553,037 |
| 17 | https://docs.openclaw.ai/ | 200 | 303,479 |
| 18 | https://agentskills.io/ | 000 | 0 |
| 19 | https://www.waytoagi.com/ | 200 | 355,040 |
| 20 | https://deepseek-plugin.org/ | 200 | 57,896 |
| 21 | https://huggingface.co/ | 200 | 184,085 |
| 22 | https://modelscope.cn/ | 200 | 4,710 |

状态判定：15 站 200；4 站 000（站点侧不可达，非本轮跳过）；Make 403、SkillsMP 403、Pipedream 503（站点侧拦截/不可用壳），未启 VPN、未绕 robots。Flowise 已按用户指令从清单删除，不拉。

## 二、10 个深页实拉与判重

| 深页 | 本地字节 | 判重结论 |
|---|---|---|
| `concepts/streaming` | 330,860 | 独有增量 >70%，采纳 C-3 |
| `tools/tool-search` | 356,389 | 与 r955A-1/A-2 重叠约 35%，独有增量 >60%，采纳 C-1 |
| `tools/apply-patch` | 243,289 | 与既有 apply_patch 散条重叠约 30%，独有增量 >65%，采纳 C-2 |
| `tools/subagents/operations` | 276,041 | 运维面与 `wb-subagent-delegation` r1183A-3/r942B 高度重叠，淘汰 |
| `tools/subagents/thread-bound-sessions` | 247,460 | 线程绑定/会话归属已由 r1183A-3 六段所有权与 session 状态条目覆盖，淘汰 |
| `gateway/sandbox-vs-tool-policy-vs-elevated` | 261,549 | 三控制分离、deny 恒赢、exec 策略盲区已被 `agent-guild` 234–236 等覆盖，淘汰 |
| `gateway/sandboxing/modes-scope-and-backend` | 248,073 | 模式/范围/后端与既有沙箱条目重叠 >70%，淘汰 |
| `concepts/memory-architecture` | 301,609 | origin class 闭集、保守降级、session-kind gating、recall-loop、least-trusted 已被 r607C/r957A-6/r1111B 覆盖，淘汰 |
| `concepts/memory-search` | 281,649 | heading-only chunk、BM25/vector 混合已由 r601A 覆盖；仅查询上限/别名优先级/embedding 端点拒绝记账为窄增量，暂不单列 |
| `tools/image-generation` | 352,740 | review-before-delivery、supersede、失败回退已由 r1186B-3 覆盖，淘汰 |

## 三、本轮落地 3 点（均 ≥40% 独有增量）

| 点 | 内容 | 技能文件 | 版本 | 提升层 |
|---|---|---|---|---|
| C-1 | Tool Search 的族级原子可见性；选择器内 AND/列表内 OR、排除恒赢、`*` 不支持正则/不展开 `group:*`；省略 `include` 保留资格、`include: []` 不延后；展示≠授权；同名拆面必须用精确 catalog ID；参数错误 8,192 字符内附完整 schema；技能名误用指回说明；插件 13,000 字节均分预算与未用份额再分配；usage 索引默认关且留新工具位 | `defaults/ci-context/SKILL.md` | 2.18.0 → **2.19.0** | 模型 / 工具 / 工作流 / 可复用 Skill |
| C-2 | `*** Add File:` 与非自身 `*** Move to:` 要求目标不存在，替换须同 patch 先 delete；更新可沿工作区别名、新增/移动拒绝别名父目录、删最终符号链接只删链接、经别名移到同一文件按原地更新；`./~/file` 是字面 `~`；`applyPatch.workspaceOnly` 默认 false 且与 `exec.mode: full` 独立、`fs.workspaceOnly` 又独立、会话模式可覆盖但 required roots/沙箱仍权威；memory-flush 只给 read+append write，worker-turn 与 remote-exec 单独规则 | `engineering/wb-execute-discipline/SKILL.md` | 1.472.0 → **1.473.0** | 工具 / 工作流 / 可复用 Skill |
| C-3 | 通道无真 token-delta，块流与预览流两层、75ms 合并；`text_end` 逐块发 vs `message_end` 整条 flush 但超 `maxChars` 仍切多块；`newline` 按空行切、超限回退长度；只冻结“未定尾”，普通正文与 fenced 示例继续流；无 text phase 的 provider 不把前文追溯改判 commentary，最终回复取最后一次工具调用之后的文本且不撤回已展示；结算工具批的未分相旁白即回复；跨块空白/不可见字符仍判空 | `defaults/wb-max-token-saver/SKILL.md` | 1.183.0 → **1.184.0** | 模型 / 工具 / 工作流 / 可复用 Skill |

## 四、功能套件核查

- `wb-ponytail 1.106.0`：最小改动/不扩范围功能面完整，不升版。
- `wb-max-token-saver 1.183.0 → 1.184.0`：C-3 属输出块边界与最终回复选择，正是其“输出压缩/交付形态”职责，补入后覆盖更完整。
- `wb-context-compressor 4.37.0`：C-1 属工具目录可见性，不并入；C-2 属执行纪律，不并入。
- 三件套无拆分/新增必要；本轮只升 `wb-max-token-saver`。

## 五、清理

- 清理 `/tmp/r1187` 下运行期 `*.log`、`*.tmp`、`__pycache__`；保留 `status.tsv`、原始 HTML 与深页文本作为本轮实拉证据，保留 `*.bak`。
- 未产生用户产物，无误删。
