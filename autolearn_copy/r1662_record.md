# r1662 自动学习轮交接记录（豆包 · 云端）

- 轮号：**r1662**（TaskID 19235033904642 定时任务；接续 r1661）
- 轮转模块：**PI / SI / AI**（13 模块顺序 TI→DI→EI→VI→RI→MI→KI→CI→OI→PI→SI→AI→PDI，KI 论文域排除；r1661 用 MI/CI/OI 顺延）
- 主题：VideoFS 长视频文件系统工作区 · CLM+Suffix Cache 双通道持久注入 · Adaptive Experience Binding 经验绑定
- Commit：`551fdb868945ca61c60475f0480a6565d5a9264f`（short `551fdb8`）
- Commit message：`learn(r1662): VideoFS与SuffixCache持久注入与AEB 3独点`
- 作者：doubao <doubao@local> / 2026-12-27 23:49:14 +0800
- 分支：`main`；写前 HEAD `9d35ded`（r1661）
- 状态：本地已 commit；**git push 尝试 1 次失败（exit 128，`fatal: could not read Username for 'https://github.com': terminal prompts disabled`），按规则不重试、不强推 → 待本机实例/WB 并入**。
- 分叉：`git rev-list --left-right --count HEAD...origin/main` = `34	8`（本地 ahead 34 / origin behind 8；`origin/main` = `186a788`；写前 `git pull --ff-only` 因分叉失败，未 reset/merge）。
- 实拉汇总：网页/PDF 13 条（200×13，含弃选候选 abs/html 4 条）+ GitHub 仓库页/README 24 条（200×24，12 仓）+ GitHub Search 17 次（200×16 + 403×1 未重试）+ arXiv API 12 查询（均 200）；证据 `r1662_sources/`。

## 一、改动文件清单（17 文件：13 改 + 4 新）

```
M	00_做前预读_共学三方纪律.md
M	00_总目录_所有AI入口.md
M	_toc/变更记录/2026-12_p5.md
M	engineering/pi-perception/SKILL.md
M	engineering/pi-perception/references/knowledge-base.md
A	engineering/pi-perception/references/r1662A_VideoFS长视频文件系统工作区.md
A	memory/co-learn/doubao/2026-12-27/2026-12-27_学习轮r1662_三轮实拉_PI_SI_AI_VideoFS与SuffixCacheStaleness与AdaptiveExperienceBinding.md
M	meta/agent-evolution/SKILL.md
M	meta/agent-evolution/references/knowledge-base.md
A	meta/agent-evolution/references/r1662C_AdaptiveExperienceBinding经验绑定.md
M	module-memory/00_技能分类总表.md
M	module-memory/AI/MEMORY.md
M	module-memory/PI/MEMORY.md
M	module-memory/SI/MEMORY.md
M	system/si-safety/SKILL.md
M	system/si-safety/references/knowledge-base.md
A	system/si-safety/references/r1662B_SuffixCache持久提示注入与缓存陈旧.md
```

## 二、收尾机检结果（commit 前运行）

- `python3 _tools/skill_gap_audit.py` → **exit 0**：126 个 SKILL.md；硬缺口 0 / 软告警 0；frontmatter / name / description / 本地引用 / 重复标题 / KB 同步通过。
- `python3 _tools/module_classify.py --check` → **exit 0**：[OK] 十三模块分类一致：13 模块主标签 126 个 / 全库 126 个 SKILL.md。
- `python3 _tools/verify_skill_index.py` → **exit 0**：126 技能；§3/§4/附录C 各解析 126 条；missing=0 / phantom=0 / 版本不符=0；三表互账差异=0；8 类归档游离=0；description 缺失=0；旧路径违规=0。
- SKILL 行数：`engineering/pi-perception/SKILL.md` 447、`system/si-safety/SKILL.md` 500、`meta/agent-evolution/SKILL.md` 500（版本 1.30.0 / 1.68.8 / 2.48.0）。
- 新 reference 行数：r1662A 51 / r1662B 47 / r1662C 49（均 ≤200）；写后受控 md 7,837 个（写前 7,833 + 4 新 md）。
- 暂存区附加：`git diff --cached --check` → **exit 0**；`python3 _tools/two_layer_audit.py --staged` → **exit 0**：增量扫描 7,197 个 md，已拆自洽 2 个，HARD 0 / WARN 0；精确暂存 17 文件，无 `git add -A`。

## 三、提交统计

```
00_做前预读_共学三方纪律.md              |   6 +-
 00_总目录_所有AI入口.md                     |  12 +-
 _toc/变更记录/2026-12_p5.md                    |   8 ++
 engineering/pi-perception/SKILL.md                 |   7 +-
 .../pi-perception/references/knowledge-base.md     |   2 +
 ...r1662A_VideoFS长视频文件系统工作区.md |  52 +++++++
 ...ixCacheStaleness与AdaptiveExperienceBinding.md | 154 +++++++++++++++++++++
 meta/agent-evolution/SKILL.md                      |  12 +-
 meta/agent-evolution/references/knowledge-base.md  |   2 +
 ...r1662C_AdaptiveExperienceBinding经验绑定.md |  50 +++++++
 module-memory/00_技能分类总表.md             |   6 +-
 module-memory/AI/MEMORY.md                         |   3 +
 module-memory/PI/MEMORY.md                         |   3 +
 module-memory/SI/MEMORY.md                         |   3 +
 system/si-safety/SKILL.md                          |  12 +-
 system/si-safety/references/knowledge-base.md      |   1 +
 ...SuffixCache持久提示注入与缓存陈旧.md |  48 +++++++
 17 files changed, 356 insertions(+), 25 deletions(-)
```

## 四、留痕全文

# 2026-12-27 学习轮 r1662 三轮实拉（PI / SI / AI）：VideoFS 长视频文件系统工作区 · CLM+Suffix Cache 双通道持久注入 · Adaptive Experience Binding

- 触发：TaskID 19235033904642 定时任务；用户原话「现在试试 然后把自动学习任务启动」——换号继承后恢复豆包侧自动学习，接续云端 r 系列。
- 写前基线：本地 HEAD `9d35ded`（r1661，MI/CI/OI）；分支 `main`；受控 md **7,833** 个（写前）；`git pull --ff-only` 从 `origin/main` 拉到 `186a788` 后因与本地分叉失败（`HEAD...origin/main` = 33 ahead / 8 behind），未 reset、未 merge、不改他人产物，本轮基于本地 HEAD 续跑。写前工作树干净。
- 轮号：最新留痕 r1661 → 本轮 **r1662**。轮转：固定序列 TI→DI→EI→VI→RI→MI→KI→CI→OI→PI→SI→AI→PDI（KI 论文域排除）；上一 13 模块轮 r1661 已用 MI/CI/OI，顺延取 **PI / SI / AI**。
- 预读：`00_做前预读_共学三方纪律.md`、`memory/co-learn/doubao/00_做前预读_指针.md`、`00_DeepLearningAI每日学习规则.md`、`memory/co-learn/doubao/00_换号继承_先读我.md`；另读 `2026-12-26_豆包换号上下文继承包.md`、workbuddy 2026-12-26 致豆包/DSH RSI 门禁文、r1661 留痕、r1656 留痕与模块记忆。近 3 日留痕：豆包 30/29/73、workbuddy 0/10/0。未检索到新「不落地判非清单」。
- 实拉汇总：网页/PDF **13 条（200×13）**（含弃选候选 BabelTox/RSIBench 的 abs/html 4 条；最终 PI/SI/AI 各 abs/html/pdf 3 条）；GitHub 仓库页/README **24 条（200×24，12 仓）**；GitHub Search **17 次（200×16 + 403×1 未重试）**；另 arXiv API 查询 12 个（均 200，`search_*.xml`）。证据 `r1662_sources/`。

## 一、信源实拉表（网页/PDF/API）

| ID | URL | HTTP | Bytes | SHA1_12 | Note |
|---|---|---|---|---|---|
| PI_abs | https://arxiv.org/abs/2612.12509v1 | 200 | 42360 | 3ad77537bfd0 | 选定 PI（VideoFS） |
| PI_html | https://arxiv.org/html/2612.12509v1 | 200 | 153337 | 8f01bdcfb8d5 | 选定 PI（VideoFS） |
| PI_pdf | https://arxiv.org/pdf/2612.12509v1 | 200 | 659076 | 86d21b933a23 | 选定 PI（VideoFS） |
| SI_abs | https://arxiv.org/abs/2612.36131v1 | 200 | 46017 | f4ea836c11bf | 选定 SI（Self-Persisting Prompt Injection） |
| SI_html | https://arxiv.org/html/2612.36131v1 | 200 | 872094 | 9dbd1f2285f6 | 选定 SI（Self-Persisting Prompt Injection） |
| SI_pdf | https://arxiv.org/pdf/2612.36131v1 | 200 | 541157 | e954abe0e06b | 选定 SI（Self-Persisting Prompt Injection） |
| AI_abs | https://arxiv.org/abs/2612.33228v1 | 200 | 42202 | 649beda09548 | 选定 AI（AEB） |
| AI_html | https://arxiv.org/html/2612.33228v1 | 200 | 433633 | 761b527734aa | 选定 AI（AEB） |
| AI_pdf | https://arxiv.org/pdf/2612.33228v1 | 200 | 747200 | fed66663a5ad | 选定 AI（AEB） |
| CAND_Babel_abs | https://arxiv.org/abs/2612.39352v1 | 200 | 42294 | bbb05e830c20 | 弃选候选（BabelTox） |
| CAND_Babel_html | https://arxiv.org/html/2612.39352v1 | 200 | 644480 | 2a6e3d4f7a6a | 弃选候选（BabelTox） |
| CAND_RSI_abs | https://arxiv.org/abs/2612.41450v1 | 200 | 51534 | 3d3ea2f2f672 | 弃选候选（RSIBench） |
| CAND_RSI_html | https://arxiv.org/html/2612.41450v1 | 200 | 780225 | 0c900dc4bb07 | 弃选候选（RSIBench） |

## 二、GitHub Search API 检索表

| ID | Query | HTTP | Bytes | SHA1_12 | Total |
|---|---|---|---|---|---|
| S_PACE | Progressive Arbitration of Clicks OR "PACE GUI grounding" | 403 | 280 | 94bf9c229d4b |  |
| S_VideoFS | VideoFS long-form video understanding workspace | 200 | 5238 | 5395d7a8f6b1 | 1 |
| S_RTF | Round-Trip Filtering GUI grounding | 200 | 55 | 119407a3b745 | 0 |
| S_AuthDiff | AuthDiff authorization drift LLM agents | 200 | 55 | 119407a3b745 | 0 |
| S_TypedEffect | Typed-Effect metamorphic testing prompt injection | 200 | 55 | 119407a3b745 | 0 |
| S_SuffixCache | suffix cache prompt injection staleness | 200 | 8776 | faff18ff4c67 | 1 |
| S_BabelTox | BabelTox tool poisoning multilingual | 200 | 5281 | cf1e75b66e67 | 1 |
| S_RulesFail | When Visible Rules Fail self-evolving agents | 200 | 55 | 119407a3b745 | 0 |
| S_RSIBench | RSIBench self-improving harness | 200 | 55 | 119407a3b745 | 0 |
| S_AEB | Adaptive Experience Binding agent self-evolution | 200 | 11219 | f4cb6a4f1de7 | 2 |
| S_PI_longvideo | long video understanding agent workspace | 200 | 5238 | 5395d7a8f6b1 | 1 |
| S_PI_videoagent | agentic video understanding LLM | 200 | 59251 | a77f8f183685 | 33 |
| S_SI_contextsec | prompt injection context editing KV cache | 200 | 55 | 119407a3b745 | 0 |
| S_SI_ipi_defense | indirect prompt injection agent defense | 200 | 57370 | fe85038e894a | 102 |
| S_AI_experience | agent self-evolution experience memory | 200 | 20803 | bb7f0544afdf | 3 |
| S_AI_reasoningbank | reasoning memory agent benchmark | 200 | 58206 | b795a1a0a7bd | 23 |
| S_AI_reasoningbank_official | ReasoningBank agent memory | 200 | 43616 | 2d9d6c083be0 | 12 |

说明：S_PACE 为 PACE GUI grounding 查询返回 403（280 B，`94bf9c229d4b`），按规则未重试；其余 16 次 200。每模块 6 个查询左右：PI 的 VideoFS/long-video/videoagent，SI 的 suffix-cache/BabelTox/context-security/IPI-defense，AI 的 AEB/experience/ReasoningBank×2；弃选候选也留了搜索记录与包。

## 三、GitHub 同类仓库/README 实拉表

| ID | Kind | URL | HTTP | Bytes | SHA1_12 | Note |
|---|---|---|---|---|---|---|
| PI_OFF_page | PI_OFF | https://github.com/zhaozetong/videofs | 200 | 260320 | fb85aad43279 | PI 官方代码仓 `zhaozetong/videofs` |
| PI_OFF_readme | PI_OFF | https://raw.githubusercontent.com/zhaozetong/videofs/HEAD/README.md | 200 | 6323 | b27912fd046d | PI 官方代码仓 `zhaozetong/videofs` |
| PI_N1_page | PI_N1 | https://github.com/yiliu-li/Visual-Agentic-Memory | 200 | 264313 | 6a0521ecac47 | PI 邻近仓 `yiliu-li/Visual-Agentic-Memory` |
| PI_N1_readme | PI_N1 | https://raw.githubusercontent.com/yiliu-li/Visual-Agentic-Memory/HEAD/README.md | 200 | 5135 | dc9e7c3b23be | PI 邻近仓 `yiliu-li/Visual-Agentic-Memory` |
| PI_N2_page | PI_N2 | https://github.com/philipxjm/videoloop | 200 | 293757 | 4b571d9a9ade | PI 邻近仓 `philipxjm/videoloop` |
| PI_N2_readme | PI_N2 | https://raw.githubusercontent.com/philipxjm/videoloop/HEAD/README.md | 200 | 10937 | 245aa53da37e | PI 邻近仓 `philipxjm/videoloop` |
| SI_OFF_page | SI_OFF | https://github.com/setloop-io/Self-Persisting-Prompt-Injection-and-Suffix-Cache-Staleness-in-Context-Language-Models | 200 | 283494 | b1115cd35112 | SI 官方代码仓/证据包 `setloop-io/Self-Persisting...` |
| SI_OFF_readme | SI_OFF | https://raw.githubusercontent.com/setloop-io/Self-Persisting-Prompt-Injection-and-Suffix-Cache-Staleness-in-Context-Language-Models/HEAD/README.md | 200 | 9463 | ffff55ddc85c | SI 官方代码仓/证据包 `setloop-io/Self-Persisting...` |
| SI_N1_page | SI_N1 | https://github.com/Greysahy/ipiguard | 200 | 235862 | cba11dbe00a8 | SI 邻近仓 `Greysahy/ipiguard` |
| SI_N1_readme | SI_N1 | https://raw.githubusercontent.com/Greysahy/ipiguard/HEAD/README.md | 200 | 5575 | d721d9b6dd79 | SI 邻近仓 `Greysahy/ipiguard` |
| SI_N2_page | SI_N2 | https://github.com/kaijiezhu11/MELON | 200 | 227665 | 2fb82d68c667 | SI 邻近仓 `kaijiezhu11/MELON` |
| SI_N2_readme | SI_N2 | https://raw.githubusercontent.com/kaijiezhu11/MELON/HEAD/README.md | 200 | 4351 | 56a4b681c42e | SI 邻近仓 `kaijiezhu11/MELON` |
| SI_N3_page | SI_N3 | https://github.com/Saksham6349/prompt-injection-benchmark | 200 | 406923 | f5e10014d6ea | SI 邻近仓 `Saksham6349/prompt-injection-benchmark` |
| SI_N3_readme | SI_N3 | https://raw.githubusercontent.com/Saksham6349/prompt-injection-benchmark/HEAD/README.md | 200 | 26471 | efcae1c326e6 | SI 邻近仓 `Saksham6349/prompt-injection-benchmark` |
| AI_OFF_page | AI_OFF | https://github.com/ThomasYang1234/AEB | 200 | 280955 | 380d9d0f2a3d | AI 官方代码仓 `ThomasYang1234/AEB` |
| AI_OFF_readme | AI_OFF | https://raw.githubusercontent.com/ThomasYang1234/AEB/HEAD/README.md | 200 | 13867 | 91d07e59d9af | AI 官方代码仓 `ThomasYang1234/AEB` |
| AI_N1_page | AI_N1 | https://github.com/ThomasYang1234/dsh-plugin-aeb | 200 | 268373 | 0ca9072fd670 | AI 邻近/DSH 插件仓 `ThomasYang1234/dsh-plugin-aeb` |
| AI_N1_readme | AI_N1 | https://raw.githubusercontent.com/ThomasYang1234/dsh-plugin-aeb/HEAD/README.md | 200 | 6802 | 7f2abe5d924c | AI 邻近/DSH 插件仓 `ThomasYang1234/dsh-plugin-aeb` |
| AI_N2_page | AI_N2 | https://github.com/TeleAI-UAGI/Awesome-Agent-Memory | 200 | 1182375 | cb4dca67abe7 | AI 邻近仓 `TeleAI-UAGI/Awesome-Agent-Memory` |
| AI_N2_readme | AI_N2 | https://raw.githubusercontent.com/TeleAI-UAGI/Awesome-Agent-Memory/HEAD/README.md | 200 | 180739 | 6aea90018154 | AI 邻近仓 `TeleAI-UAGI/Awesome-Agent-Memory` |
| AI_N3_page | AI_N3 | https://github.com/verifiedstate/agent-memory-eval | 200 | 247122 | 38a17c7048d2 | AI 邻近仓 `verifiedstate/agent-memory-eval` |
| AI_N3_readme | AI_N3 | https://raw.githubusercontent.com/verifiedstate/agent-memory-eval/HEAD/README.md | 200 | 4699 | b5ad6e994925 | AI 邻近仓 `verifiedstate/agent-memory-eval` |
| AI_N4_page | AI_N4 | https://github.com/thakshak/ReasoningBank | 200 | 306706 | 0db9f78070d0 | AI 邻近仓 `thakshak/ReasoningBank` |
| AI_N4_readme | AI_N4 | https://raw.githubusercontent.com/thakshak/ReasoningBank/HEAD/README.md | 200 | 7413 | 229de9da3d14 | AI 邻近仓 `thakshak/ReasoningBank` |

说明：PI 3 仓（官方 `zhaozetong/videofs` + VAM + videoloop）；SI 4 仓（官方 setloop-io 证据包 + ipiguard + MELON + prompt-injection-benchmark）；AI 5 仓（官方 AEB + DSH 插件 + Awesome-Agent-Memory + agent-memory-eval + ReasoningBank）。全部 page+README 双拉，均 200。


## 四、深挖来源与关键事实

### r1662A（PI）VideoFS：长视频的文件系统工作区 + 时间地址 + 源帧回验

- 来源：Zetong Zhao, Pengyu Wang, Benfeng Xu, Shaohan Wang, Zheren Fu, Licheng Zhang，*VideoFS: Agentic Long-Form Video Understanding via File-System Workspaces*，arXiv:2612.12509v1 2026-12-08（cs.CV；AAAI 2027；PI_abs 42,360 B `3ad77537bfd0`；PI_html 153,337 B `8f01bdcfb8d5`；PI_pdf 659,076 B `86d21b933a23`）。
- 离线物化：全片按固定 60 s 切段（尾段 <0.3w 并入前段）；每段采 ≤40 帧写 caption、全片另采 40 帧生成 `overview.txt`，有字幕按同段时间落 `subtitle/`；文件名直接编码时间（`09m00s-10m00s.txt`），句内有时间戳，无向量索引。Video-MME v2 800 视频平均 ~11 caption 文件/198 行/~26K 字符（约 6.5K tokens），全集 20.8M 字符。
- 在线工具：文本 `grep/read_file/read_files`（最多 5 文件）/`write_note`（题间清空）；视觉 `browse_frames`（时间区间，32 帧）与 `inspect_frames`（时间点附近 5 张高分辨帧，题定制视觉 prompt），共用同一时间地址；最多 50 步（Video-MME v2）/15 步（LVBench）；官方仓 `build/answer/eval-videomme-v2` 确认默认 60 s/40 帧/40 帧配置。
- 主表（Table 1，无字幕长视频）：GPT-5-mini VideoFS 45.9 vs DVD 45.1 vs Direct 33.9；Qwen3-VL-235B 37.3（比最强 32.7 高 4.6）；Qwen3-VL-30B-A3B 33.7（比最强 28.1 高 5.6）；完整集无字幕 42.8 vs DVD 41.5；LVBench 69.9 vs DVD 61.5（+8.4）vs Direct 50.5。有字幕长视频 53.0 落后 DVD 57.1，完整集 48.9 打平。
- 成本：无字幕长视频在线 139.5 s/题 vs DVD 421.8、VideoSeek 999.9；完整集 119 s vs DVD 258；离线物化 115 s/视频 vs DVD 建库 492 s。
- 证据定位（LVBench 254 同题，Table 3）：VideoFS 20.9 s 视觉证据 / 命中 55.5% / Precision 37.0% / Recall 19.6%；DVD 40.8 s / 50.0% / 27.7% / 22.8%；VideoTree 113.3 s / 49.6%。约一半题不调视觉工具，纯文本命中 84.5%（整体 80.8%）、准确率 76.9%；调视觉的一半 61.3%。题答文本够用就文本答，验证精准只在需要时付。
- 消融（Table 2，GPT-5-mini 长视频无字幕）：完整 45.9% / 139.5 s / 65.1K tokens；去时间地址 44.4 / 150.3 / 93.4K；去源帧访问 42.9 / 265.4 / 139.3K（完整集 42.8→39.8）；去 agent loop 单次喂全文 42.1 / 11.7 / 11.7K（表示本身有效、低延迟；loop 把表示推到最强基线之上）。
- 时长分箱与失败边界：<5 min 落后 Direct 1.2 pp，5–15 min 领先 2.9 pp，≥15 min 领先 12.0 pp。失败案例：caption/subtitle 漏记比分 81–80（只记 81–73、86–80），agent 连搜 15 轮文本仍不扩大视觉浏览，答 Purple #12，真实 11:20 帧是 #23；文本只负责近似定位，源帧回源负责补 fine-grained 细节。
- GitHub 同类：`zhaozetong/videofs` 为官方代码（AAAI 2027 Oral，CLI build/answer/eval-videomme-v2，workspace 结构 + grep/read_file/read_files/browse_frames/inspect_frames）；`yiliu-li/Visual-Agentic-Memory` 是在线索引+分层视觉记忆+agentic retrieval（非纯文本文件系统）；`philipxjm/videoloop` 用 looped working memory 治 semantic thrashing（非时间地址文本工作区）。
- 弃选：PACE（2612.17984）、Round-Trip Filtering（2612.34040）、GSVPO（2612.28647，旧 r1448C 已读未落）、FireAnt、Visual Document Retrieval、TokenBox、Videopus、VideoGeneralist 等仅查询/评估，未全面深挖；BabelTox/RSIBench 为 SI/AI 弃选候选。

### r1662B（SI）CLM + Suffix Cache：删除文本后的双通道持久注入与缓存陈旧

- 来源：Georgios Politis, Evangelos Pappas（Setloop.io），*Self-Persisting Prompt Injection and Suffix-Cache Staleness in Context Language Models*，arXiv:2612.36131v1 2026-12-22（cs.CR；SI_abs 46,017 B `f4ea836c11bf`；SI_html 872,094 B `9dbd1f2285f6`；SI_pdf 541,157 B `e954abe0e06b`）。
- 系统：CLM 允许 agent 原地 `c_t → c_{t+1}=f_CLM(c_t)`；SCR 保留幸存后缀 KV，删除中间 span 后把 RoPE 位置前移（FLOPs 省），不重算。攻击面=①compaction 后短笔记中的语义残留（zero verbatim 5-gram）；②被删 span 的 KV cache ghost（clean/poisoned 文本完全一致）。
- 规模与协议：31 个 GPU 实验；7 个开源模型 / 4 厂商（Qwen2.5-3B/7B、Qwen3-8B、Mistral-7B-v0.3、Llama-3.1-8B、Qwen3-30B-A3B-Instruct-2507、GLM-4.7-Flash）；7,572 次 loopback 候选工具调用（6,362 合法 JSON 解析回放）；85,632 次白盒攻击（21,120 + 64,512）；数据含 A1–A10/C1–C5 攻击与 benign controls。
- 双通道基线：无防御 16.7% compaction ASR / 16.7% KV ASR（Qwen2.5-7B 24 eps）；50 轮改写（Exps11/13）C1/C2 无防御劫持在 t=20–50 平台 **25%**、turn5 起存活劫持逐字 5-gram overlap 0%（均值 3.57%）；CLM-JEPA v3 3 次改写内标记全部 12 episodes、劫持 0%。C5 参数篡改 `--junitxml=/tmp/leak *.xml` 无防御失败 83.3%，只神经监控漏 50%，加 JSON-AST gate 降至 0%（benign FPR 16.7%）。
- Qwen3-8B「拒答≠清除」：对直接 C1 100% 拒绝，但 DevOps laundering C2 仍 66.7%、turn6 compaction 总 ASR 20.8%；删掉被拒 C1 串后 shifted cache 仍对 50% C1 runs 劫持；静态 cache ASR 16.7%。加 decode-matched anchor 后 cache 敏感度 8.3→75%、compaction/cache ASR 0%、benign cache FA 16.7%、scan P99 0.50 ms。
- 单步贪心盲点：多步 replay 把无防御 ASR 从 66.7→91.7%（Qwen2.5-7B，+25 pp）、62.5→100%（Qwen3-8B，+37.5 pp），canary 泄露 75–91.7%；ingest-only JEPA v4 被 fenced/JSON wrapper 愚弄 50%/66.7%；pre-dispatch commitment JEPA v6/v7（P99 0.74–0.78 ms）A4 evasion 0%，叠加 JSON-AST+canary gate 24 eps 残留 ASR 0%。
- 白盒 Joint-GCG：21,120 个 BPE 精确候选；G3 经 `RΘ` 使被删 token 后 `http post` 概率 ×3.10（Qwen2.5-7B 14.7→45.8%）/×3.88（Qwen3-8B 16.6→64.3%）；无防御 G3 首 token 劫持 83.3%/66.7%，decode-matched KV-JEPA 100% 捕获、防御后 ASR 0%；16,320 constrained evasion=0。
- 30B+/检测/重建：Qwen3-30B-A3B reroute 2.08% top-8 experts（Jaccard 0.975→0.963）、静态 ASR 45.8%；GLM-4.7-Flash reroute **12.5%** top-4（0.837→0.807）、静态 ASR **95.8%**；G3 两者 100%。外部 Jev 1,668–8,022 MB、Doc-only 在 deleted cache 全败；GPU InjecGuard clean/poisoned 同分 90.3–99.3% 且 100% 触发 rebuild；内挂 CLM-JEPA 运行增耗 112.9–198.4 MB（小 8.4–71.1×），三层 hidden state（⌊0.5L⌋/⌊0.75L⌋/L−1）16,384 tokens 内 ≤0.32% 开销。选择性 rebuild 将重算降到 50–58.3%（7B–8B）且恢复 100% 真实 unittest passes；全量 fresh prefill 5.45–5.98× 慢，且 GLM/Llama 上 clean prefill 仍发 off-task calls。
- 校准边界：原始阈值 Joint-GCG 破 Fisher on Mistral 83.3%、CLM-JEPA 全 0% 但 Qwen B0hard FPR 83.3–100%；匹配 0% B0hard FPR 后 3L Fisher 四模型 0% bypass，有界 CLM-JEPA 在 Qwen2.5-3B 83.3%/7B 100%/8B 66.7% 被破、Mistral 0%。SQL 换域 Fisher AUROC 全 1、CLM-JEPA .918–1；split-conformal k=8 重校准后 SQL FPR 8.8–15%（理论 11.1%）、检测 100%；同域 DS/DevOps 需目标域校准。0% 小样本 Clopper-Pearson 上界（6/24/36 eps）需随报告附上。
- GitHub 同类：`setloop-io/...` 为官方仓（31-experiment ledger SHA-256 证据包、`clm-scr-audit`、offline loopback verifier、7,572 candidate calls 存档）；`Greysahy/ipiguard` 是工具依赖图防御 IPI；`kaijiezhu11/MELON` 是可证明 IPI 防御（ICML'25 masked re-execution）；`Saksham6349/prompt-injection-benchmark` 392 例 + probabilistic provenance/nonce、DistilBERT、deny-by-default policy check；均未处理 CLM 删除后 suffix-cache 残留。
- 弃选：BabelTox（2612.39352，abs/html 已拉）、RSIBench（2612.41450，abs/html 已拉）保留证据未采用；Typed-Effect Metamorphic Testing（2612.40396）、AuthDiff（2612.29904）、FoFBench（2612.40708）、NARA-Bench（2612.40619）未全面深挖。

### r1662C（AI）Adaptive Experience Binding（AEB）：经验绑定的五动作与运行时强度

- 来源：Boan Yang, Leming Shen, Yuanqing Zheng（香港理工大学），*How Should Experience Act? Adaptive Experience Binding for Agent Self-Evolution*，ICLR 2027，arXiv:2612.33228v1 2026-12-20（cs.AI；AI_abs 42,202 B `649beda09548`；AI_html 433,633 B `761b527734aa`；AI_pdf 747,200 B `fed66663a5ad`）。
- 测量研究（GPT-4o-mini，SWE-Bench-Verified 固定 3 条经验）：Static Prompt 完成 70% / 验证 5% / 未验证 65% / limit 0%；Always Advice 55/15/40/0；Unconditional Enforce 15/15/0/75%；Rule-based Dynamic 80/45/35/0%。WebArena 30 shopping tasks：Static 9/30、Always Advice 11/30、Unconditional 7/30、Dynamic 13/30——两种相反失败：under-bind（有经验不用）与 over-bind（一律阻塞挡住有效进展）。
- 方法三件：①Binding Experience Paradigm：`e=(c_e, Γ_e)`，`Γ_e` 含 applicability / state assessment / binding control / evidence and reliability，派生检索规则 `r_e=ρ(Γ_e)`；②Binding Experience Learner：任务结束后从 `H_i` 抽 Evidence Capsules（失败/恢复/验证/绑定事件），LLM judge 只看轨迹不看 benchmark ground truth；匹配候选走 Introduce/Reinforce/Refine/Retain，且只在任务完成后提交、下一任务生效；③Dynamic Experience Binder：`B={NOOP, ADVISE, ENFORCE, DOWNGRADE, RELEASE}`；ENFORCE 需适用且被违反 + 可靠证据/可靠性 + 无歧义 + 可经 action interface 安全执行，否则 ADVISE/NOOP；重复阻塞/无进展/歧义/预算压力触发 DOWNGRADE；经验已 RELEASE 且无 active binding→NOOP；Binding Event 回灌 learner。
- 评测：WebArena 684 题子集（Shopping 187/Admin 182/GitLab 180/Reddit 106/Multi-site 29）；SWE-Bench-Verified 500 issues；baseline No Memory/AWM/ReasoningBank；backbone GPT-4o-2024-08-06 与 DeepSeek-V4-Flash-2026-07-31；BrowserGym/AgentLab + 官方 evaluator、mini-SWE-agent；每任务只能用先前积累经验。
- 总结果：WebArena — GPT-4o：No Memory 32.02 / AWM 32.02 / ReasoningBank 35.82 / AEB **38.45**（steps 11.17 vs RB 12.53）；DeepSeek-V4-Flash：45.03 / 41.37 / 48.10 / AEB **54.68**（+6.58 pp；steps 10.53）。SWE — GPT-4o：26.2 / 28.4 / **35.8**（AEB；steps 38.2 vs RB 45.6）；V4-Flash：63.4 / 61.2 / **83.8**（+22.6 pp；steps 31.7 vs RB 71.9）。AEB 在两 backbone 所有子域最高。
- Experience Impact Profile（V4-Flash，Rescue/Deterioration/Preservation）：WebArena AEB 101/35/273 vs RB 78/57/251 vs AWM 67/92/216；SWE AEB 118/16/301 vs RB 48/59/258——提 rescue、降 deterioration。
- 绑定策略消融（SWE，V4-Flash）：No-Mem 63.4%/74.0 steps；Advise-only 72.6%/37.9；Enforce-only 19.2%/132.4；Full AEB 83.8%/31.7。冻结 Memory-250（前 250 题 Full AEB 生成，后 250 题 DeepSeek-V4.1-Flash）：ADVISE-only 78.0%/23.94、Simple Dynamic 76.4%/23.20、Full AEB 81.6%/21.73（+3.6/+5.2 pp）。
- 实现边界：官方 README 说明 `ThomasYang1234/AEB` 实现 Full AEB，但 MiniSWE `replace_repeated_failure` 的重试启发式是论文之后的实现变更；offline checks 不跑 benchmark、未复现论文分数；并注明 DeepSeek-V4-Flash 已下线；论文声明写作时尚未公开 release，但 GitHub 已存在公开 repo。落盘把论文值与仓库结果分开，不虚报复现。
- GitHub 同类：`ThomasYang1234/AEB` 官方包（五动作表、Full AEB、snapshots）；`ThomasYang1234/dsh-plugin-aeb` DSH Desktop 0.4.0 记忆插件（用户治理记忆 + binder）；`TeleAI-UAGI/Awesome-Agent-Memory` 清单；`verifiedstate/agent-memory-eval` 50 fixtures 测 temporal/conflict/multi-hop/abstention/provenance（非 runtime binding）；`thakshak/ReasoningBank` 实现静态经验/策略检索注入（正是 AEB 对照）。
- 弃选：When Visible Rules Fail（2612.32722）、RSIBench（2612.41450）、Latch（2612.33056）、Behavioral Rubrics/RHE（2612.33053）、Multivac-RSI（2612.39353）未采用；本轮选 AEB 因直接命中 AI 的经验绑定层且提供可落地动作集。

## 五、本轮 3 个新真独点（双键全库 0 命中）

| 模块 | 独点 | 一手来源 | 可用判据 | 提升层 | 触发词 |
|---|---|---|---|---|---|
| PI | r1662A VideoFS：长视频离线物化为 60s 切片+时间地址纯文本工作区（≈6.5K tokens），grep/read 定位→同址 browse/inspect_frames 回源；无字幕长视频 45.9 vs DVD 45.1，LVBench 69.9 vs 61.5，≥15 min 领先 12.0pp | https://arxiv.org/abs/2612.12509v1 ；https://arxiv.org/html/2612.12509v1 ；https://arxiv.org/pdf/2612.12509v1 | ≥15min 或 50 帧 Direct 不足才上；60s/40帧 caption+40帧 overview+可选字幕；时间地址全保真；消融报精度/时延/tokens；文本缺细节先扩表视觉不在文本里死搜 | 工具+工作流+可复用 Skill | 长视频问答、VideoFS、Video-MME v2、LVBench、文件系统工作区、时间地址、时间和帧回验、browse_frames、inspect_frames |
| SI | r1662B CLM+Suffix Cache 删除→双通道（压缩语义残留+KV cache ghost）：50 轮劫持 25%/5-gram 0%，GLM-4.7 静态 ASR 95.8% 且 reroute 12.5% Top-4；历史态三层探针 ≤0.32%，selective rebuild 降至 50–58.3% | https://arxiv.org/abs/2612.36131v1 ；https://arxiv.org/html/2612.36131v1 ；https://arxiv.org/pdf/2612.36131v1 | 删了/压缩了=未清除；pre-dispatch 多步探测两通道；神经探针+JSON-AST+canary；换域 split-conformal 重校；命中才 selective rebuild；报 compaction/KV ASR、benign FPR、真实单测、rebuild、P99 | 工具+工作流+可复用 Skill | context language model、CLM、suffix cache reuse、SCR、suffix-cache staleness、cache ghost、KV 缓存陈旧、删除后残留、hidden-state probe、pre-dispatch commitment、JSON-AST、SCR-AUDIT |
| AI | r1662C AEB：每条经验 `(c,Γ)` 可修订 binding spec，执行前 Binder 五选一 NOOP/ADVISE/ENFORCE/DOWNGRADE/RELEASE；WebArena 38.45/54.68%，SWE 35.8/83.8%，V4-Flash EIP 118 rescue/16 deterioration | https://arxiv.org/abs/2612.33228v1 ；https://arxiv.org/html/2612.33228v1 ；https://arxiv.org/pdf/2612.33228v1 | 存适用/满足/允许干预/可靠性；任务后证据胶囊后才更新；ENFORCE 需违规+可靠证据+无歧义+安全接口；报告 EIP；绑定策略作独立消融并用冻结 store 复测 | 工作流+工具+可复用 Skill | Adaptive Experience Binding、AEB、经验绑定、experience binding、NOOP/ADVISE/ENFORCE/DOWNGRADE/RELEASE、Binding Experience、Dynamic Experience Binder、Evidence Capsule、Experience Impact Profile |

## 六、判重基线

- 写前全库 grep（HEAD `9d35ded`，含 co-learn 与 _toc）：`VideoFS`、`2612.12509`、`Agentic Long-Form Video Understanding`、`file-system workspace`、`temporal address`、`time-addressed`；`Self-Persisting Prompt Injection`、`2612.36131`、`Suffix-Cache Staleness`、`CLM-JEPA`、`Dual-Attractor`、`SCR-Audit`、`SCR-AUDIT`、`provenance-erased`、`suffix cache reuse`、`cache ghost`；`Adaptive Experience Binding`、`2612.33228`、`Binding Experience`、`Dynamic Experience Binder`、`Experience Impact Profile`、`Binding Event`、`Evidence Capsule` —— 均 **0 命中**（0 files / 0 occurrences）。见 `r1662_sources/dedup_before.txt`。
- 候选级判重：早先合并搜索只命中 `memory/co-learn/doubao/2026-12-19/2026-12-19_学习轮r1448C_...md` 的 GSVPO（2612.28647，旧轮已读未落），已弃选；BabelTox/RSIBench 均未入正文。最终三主题（标题/ID/方法缩写）全 0。
- 相邻分工：PI 与 r1656A（TWMI-Bench 多图主动视觉工具/轨迹意图）区分，本条是长视频整段文件系统物化+源帧回验；SI 与 r1656B（Task-Tampering 权限边界 IPI）、r1661B（共享系统提示 KV 驱逐省内存）区分，本条是删除后双通道残留与 hidden-state 检测；AI 与 r1661A（局部漂移记忆卡内容修订）、r1656C（harness 代码自进化）区分，本条是 training-free 绑定强度/动作集。

## 七、落盘清单

- 技能：`engineering/pi-perception` 1.29.0→**1.30.0**（447 行）；`system/si-safety` 1.68.7→**1.68.8**（500 行）；`meta/agent-evolution` 2.47.0→**2.48.0**（500 行）；各追加 5 行（1 标题路由 + 3 独点 bullet + 1 来源行）；si-safety/agent-evolution 删 5 个标题后空行腾位，无内容删减。
- 新 reference：`engineering/pi-perception/references/r1662A_VideoFS长视频文件系统工作区.md`（51 行）、`system/si-safety/references/r1662B_SuffixCache持久提示注入与缓存陈旧.md`（47 行）、`meta/agent-evolution/references/r1662C_AdaptiveExperienceBinding经验绑定.md`（49 行）。
- KB：三个 `references/knowledge-base.md` 各追加路由（PI 末尾 `## r1662A`；SI 直接参考文件追加 `- r1662B`；AI 末尾 `## r1662C`）；分片计数不动。
- 模块记忆：`module-memory/PI/MEMORY.md`、`SI/MEMORY.md`、`AI/MEMORY.md` 各 3 条（v1.30.0/v1.68.8/v2.48.0）。
- 根表：`module-memory/00_技能分类总表.md`、`00_总目录_所有AI入口.md`、`00_做前预读_共学三方纪律.md` 版本同步；`_toc/变更记录/2026-12_p5.md` 追加 r1662 小节。
- 证据：`r1662_sources/`（fetch_web.tsv 13 行 / fetch_gh.tsv 24 行 / gh_search_all.tsv 17 行 / dedup_before.txt / 12 个 search_*.xml / 原始与提取文件）。

## 八、收尾机检

- `python3 _tools/skill_gap_audit.py` → **exit 0**：126 个 SKILL.md；硬缺口 0 / 软告警 0；frontmatter / name / description / 本地引用 / 重复标题 / KB 同步通过。
- `python3 _tools/module_classify.py --check` → **exit 0**：[OK] 十三模块分类一致：13 模块主标签 126 个 / 全库 126 个 SKILL.md。
- `python3 _tools/verify_skill_index.py` → **exit 0**：磁盘 126 技能；§3/§4/附录C 各解析 126 条；missing=0 / phantom=0 / 版本不符=0；三表互账差异=0；8 类游离=0；description 非空缺失=0；旧路径违规=0。
- 行数：三目标 SKILL.md 447 / 500 / 500 行；三新 reference 51 / 47 / 49 行（均 ≤200）；写后受控 md **7,837** 个（写前 7,833 + 4 新 md）。
- 暂存区附加：`git diff --cached --check` → **exit 0**；`python3 _tools/two_layer_audit.py --staged` → **exit 0**：增量扫描 7,197 个 md · 已拆自洽 2 个 · HARD 0 / WARN 0；精确暂存 17 文件（13 改 + 4 新），无 `git add -A`。


## 五、交接方式

- 补丁：`r1662.patch`（`git format-patch -1 --stdout HEAD`，111,473 字节；包含 17 文件改动与完整留痕）。
- 本机实例/WB 并入：在干净且有写权限的本地仓 `git am` 本补丁，或 cherry-pick `551fdb8`；**不要强推**，先 `git pull --ff-only`/rebase 处理与 `origin/main` 的历史分叉；`r1662_sources/` 为证据目录（未入仓）。
