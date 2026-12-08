# 学习轮 r1186C · PDF 分页渲染预算 / Tool Search 修参契约 / Code Mode 索引预算

- 轮次：r1186-C（2026-12-09，定时任务「AI技能库学习·每时3轮×10次」第 3 轮）
- 执行环境：vm（Linux/Bash），工作克隆 `/home/user/r731work/r1184`
- 本文件是本轮唯一留痕；A/B 两轮各有独立留痕文件与独立 commit
- 判重基线：当前仓库全部 `SKILL.md` 与 `references/knowledge-base.md`（`git grep` 对 pre-C HEAD `ff0116c` 检索）；批前 WorkBuddy 盘点无新增

## 一、22 站逐站实拉（C 轮重新拉，未复用 A/B 结论）

| # | 站点 | HTTP | 字节 | 处理 |
|---|---|---|---|---|
| 01 | https://dify.ai/ | 200 | 484,440 | 壳页/营销页，无新增可落地机制 |
| 02 | https://n8n.io/ | 200 | 476,059 | 无新增 |
| 03 | https://www.langflow.org/ | 200 | 2,216,805 | 无新增 |
| 04 | https://www.activepieces.com/ | 200 | 325,358 | 无新增 |
| 05 | https://www.make.com/en/help | 403 | 4,975 | Cloudflare 壳 |
| 06 | https://pipedream.com/ | 503 | 181 | 拒绝 |
| 07 | https://docs.claude.com/en/docs/agents-and-tools/agent-skills/overview | 200 | 315,152 | 区域重定向提示，无正文 |
| 08 | https://skills.sh/ | 200 | 920,980 | 可读，无新增 |
| 09 | https://skillsmp.com/ | 403 | 4,940 | 拒绝 |
| 10 | https://fullstackskills.dev/ | 000 | — | 连接失败 |
| 11 | https://skillhub.tencent.com/ | 200 | 7,371 | 壳页 |
| 12 | https://xiaobao.aliyun.com/ | 000 | — | 连接失败 |
| 13 | https://agentmore.zhipuai.cn/ | 000 | — | 连接失败 |
| 14 | https://www.deeplearning.ai/ | 200 | 165,265 | 无新增 |
| 15 | https://github.com/trending | 200 | 660,563 | 榜单页，候选仓库未产生新独点 |
| 16 | https://github.com/topics/ai | 200 | 553,080 | 同上 |
| 17 | https://docs.openclaw.ai/ | 200 | 303,479 | 索引入口，深挖见下 |
| 18 | https://agentskills.io/ | 000 | — | 连接失败（A/B/C 连续三轮） |
| 19 | https://www.waytoagi.com/ | 200 | 355,040 | 无新增 |
| 20 | https://deepseek-plugin.org/ | 200 | 57,896 | 无新增 |
| 21 | https://huggingface.co/ | 200 | 184,362 | 无新增 |
| 22 | https://modelscope.cn/ | 200 | 4,710 | 壳页 |

- 未启 VPN、未绕 robots；`skills.sh` 由 B 轮 000 恢复 200（间歇可用）。
- 22 站全部逐站落盘 `/tmp/r1186/C/site_*.html` 与 `meta.tsv`，没有只探活。

## 二、深挖页（8 页，逐页判重后才决定落/不落）

| 页面 | 字节 | 结论 |
|---|---|---|
| `tools/self-learning` | 259,844 | 不落：触发计数、30 秒静默窗、缓存前缀、单次改动、归档理由等已由 r721C/r757A/r980A/r1177C 覆盖；新增的“前台改过技能则计数清零”“排除 turn 类型”“15/30/60 分钟网关退避”与既有 r1177C“网关级限流退避、待审合并、重启清零”重叠 >60%，独有增量不足 40% |
| `tools/skill-workshop` | 302,386 | 不落：30 天归档、skill diet 五步、12 KB/20%、草案 50 份上限、undo 可再撤销，已由 r975C/r803B 完整覆盖 |
| `tools/tool-search` | 355,750 | **落 C-2**：参数错误点名字段与收到类型、schema ≤8,192 字符整份回传、短标量预览与脱敏、工具族整组显隐、技能名误当工具 ID 的错误路由 |
| `tools/code-mode` | 263,540 | **落 C-3（只取增量）**：快速索引每条输入提示 ≤300 字符、必填先保、数值边界写注释、嵌套可选省略、核心签名固定最前；r859A 已覆盖索引存在/稳定前缀/隐藏 catalog id/`wait` 用法，本轮不重复 |
| `tools/pdf` | 265,928 | **落 C-1**：逐页 <200 字符才渲染、4,000,000 像素总预算按剩余页比例分、原生模式不支持 pages/password、`details.text` 双写 |
| `tools/thinking` | 314,020 | 不落：provider/model 路由与 effort 映射，属用户明确排除的“模型路由/多模型切换”方向 |
| `concepts/agent-loop` | 334,254 | 不落：写者栅栏、终态回执、1,048,576 字符上限、`current-request.txt`、`end_turn:false` 已由 r813A/r969B/r973B 覆盖 |
| `plugins/message-presentation` | 362,472 | 不落：跨渠道富消息 schema 只有声明式结构，未形成可迁移的执行判据，价值低于本轮三条 |

## 三、本轮落地 3 点（均回答提升层）

| 编号 | 落点文件 | 版本 | 独有点 | 提升层 |
|---|---|---|---|---|
| r1186C-1 | `engineering/wb-doc-file-intel/SKILL.md` | 1.5.0 → **1.6.0** | PDF 回退模式**逐页**看抽取字符数，<200 字符的页才渲染 PNG；渲染总预算 **4,000,000 像素**在所有待渲染页间共享、**按剩余页比例分**而不是每页一份；Anthropic/Google 原生模式**不支持 `pages` 与 `password`**，加密/按页筛选必须走非原生模型；分析文本同时写 `content[0].text` 与 `details.text` | 工具 / 工作流 / 可复用 Skill |
| r1186C-2 | `defaults/wb-max-token-saver/SKILL.md` | 1.182.0 → **1.183.0** | 非法参数错误**点名被拒字段与收到类型**；完整 schema **≤8,192 字符**时整份回传，超过则给有界签名 + `tool_describe` 引用；短标量预览暴露 `"10"` 这类序列化错误，但敏感字段/注册密钥/任意文本/容器内容脱敏或扣留；工具族**整组显隐**，轮询重复豁免挂在 `dispatch_action`；技能名误当工具 ID 时错误指回技能说明 | 工具 / 模型 / 工作流 |
| r1186C-3 | `engineering/wb-execute-discipline/SKILL.md` | 1.471.0 → **1.472.0** | Code Mode 快速索引每条输入提示 **≤300 字符**；溢出时**必填参数先保**、仅在需要时缩短类型；嵌套可选字段省略，浅类型能放下时保留顶层可选名；整数/数值边界保留为注释（`offset?: number /* integer, >= 1 */`）；核心文件/Shell 签名固定最前，索引挂稳定前缀、目录变化不改写 `exec` schema | 模型 / 工具 / 可复用 Skill |

## 四、双键判重边界（来源标识 + 概念词，检索 pre-C HEAD `ff0116c`）

- C-1：`4,000,000 pixels total` 0 命中；`fewer than 200 characters of extracted text` 0；`clawpdf` 0。既有 `pdfMaxPages`/`pdfMaxMb` 仅出现在模型链与配额值（r807B/知识库 21391、22209 行），**没有逐页字符阈值与像素预算的分配规则**。重叠约 40%，独有增量约 60%。
- C-2：`8,192 characters` 0；`A tool family is shown or deferred as one unit` 0；`names the rejected field and the received type` 0；`points back to the skill’s complete instructions` 0。既有 Tool Search 条目管“两种模式/压缩不一定更便宜/目录只放可信名字/usage-ranked”，**不管参数错误如何让模型一轮修好，也不管工具族原子显隐**。独有增量 >70%。
- C-3：`input hint stays within 300 characters` 0；`preserves required arguments first` 0；`integer and numeric bounds as comments` 0。既有 r859A 已覆盖“有界快速索引、稳定前缀、隐藏 catalog id、wait 用法”，**没有 300 字符预算与必填优先的压缩顺序**。与 r859A 重叠约 45%，独有增量约 55%，故合并保留增量后落地。

## 五、来源指纹（本轮实拉文件）

- `tools/pdf`：265,928 B，sha256 前 16 位 `432638e506583245`
- `tools/tool-search`：355,750 B，sha256 前 16 位 `3fc092ee492eb51f`
- `tools/code-mode`：263,540 B，sha256 前 16 位 `75836d0f3d97367c`

## 六、功能套件核查（判据=功能覆盖完整，不按固定数量）

- `defaults/wb-ponytail` **1.106.0**：输出侧去填充，未动，覆盖仍完整。
- `defaults/wb-max-token-saver` **1.183.0**：本轮新增 C-2，工具错误修复与工具族显隐归此层，无缺口。
- `defaults/wb-context-compressor` **4.36.0**：B 轮刚升级，输入侧压缩仍完整。
- 结论：不增删套件；C-1 归 `wb-doc-file-intel` 文件域，C-3 归 `wb-execute-discipline` 执行域，避免所有工具知识都堆进一个技能。

## 七、复核与收尾

- `python3 _tools/verify_skill_index.py --fix`：112 个技能，三表同步、版本准确、8 类归档、description 非空、无旧路径，全部通过。
- C 轮独立 commit；不影响 A/B 已提交记录。
- 未启 VPN、未重试 push、未新增/删除信源。
