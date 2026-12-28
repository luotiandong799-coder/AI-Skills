# r1656 自动学习轮交接记录

- 轮号：r1656
- 主题：TWMI-Bench 多图主动视觉 / Task-Tampering 权限边界 IPI / Multi-Task Self-Evolving Harnesses（PI / SI / AI）
- commit：`c4a746fa730a45754aa73eba1dbd0577864aabc8`（parent `c35c7af` r1655）
- 分支：`main`；本地 HEAD 与 `origin/main` 关系：**领先 28 个提交、落后 1 个提交**。并发说明：`origin/main` 另有 `9be50a1`（parallel r1632 p-curve/善意复盘/TMR）与本地 r1655 链在 `4ce248f` 后分叉；开工 `git pull --ff-only` 失败，未 reset/合并/改他人产物，按本地链续跑。
- 推送：`GIT_TERMINAL_PROMPT=0 timeout 120 git push origin main` 只试 1 次，exit 128；日志：`fatal: could not read Username for 'https://github.com': terminal prompts disabled`。不重试、不强推。**待本机实例/WB 并入**（并入时需先处理远端分叉，勿强推）。
- patch：`/home/user/Doubao/chats/auto-learn/r1656.patch`（100753 B，`git format-patch -1 --stdout c4a746fa730a45754aa73eba1dbd0577864aabc8`）
- 证据目录：`/home/user/Doubao/chats/auto-learn/r1656_sources/`（fetch_web.tsv / fetch_gh.tsv / gh_search.tsv / dedup_before.txt / 原始 .bin/.txt/JSON）

## 一、改动文件清单（17 个：13 改 + 4 新）

- `"00_\345\201\232\345\211\215\351\242\204\350\257\273_\345\205\261\345\255\246\344\270\211\346\226\271\347\272\252\345\276\213.md"`（M）
- `"00_\346\200\273\347\233\256\345\275\225_\346\211\200\346\234\211AI\345\205\245\345\217\243.md"`（M）
- `"_toc/\345\217\230\346\233\264\350\256\260\345\275\225/2026-12_p5.md"`（M）
- `engineering/pi-perception/SKILL.md`（M）
- `engineering/pi-perception/references/knowledge-base.md`（M）
- `"engineering/pi-perception/references/r1656A_TWMI-Bench\345\244\232\345\233\276\344\270\273\345\212\250\350\247\206\350\247\211.md"`（A）
- `"memory/co-learn/doubao/2026-12-27/2026-12-27_\345\255\246\344\271\240\350\275\256r1656_\344\270\211\350\275\256\345\256\236\346\213\211_PI_SI_AI_TWMI-Bench\344\270\216TaskTampering\344\270\216\350\207\252\350\277\233\345\214\226Harness.md"`（A）
- `meta/agent-evolution/SKILL.md`（M）
- `meta/agent-evolution/references/knowledge-base.md`（M）
- `"meta/agent-evolution/references/r1656C_\345\244\232\344\273\273\345\212\241\350\207\252\350\277\233\345\214\226Harness.md"`（A）
- `"module-memory/00_\346\212\200\350\203\275\345\210\206\347\261\273\346\200\273\350\241\250.md"`（M）
- `module-memory/AI/MEMORY.md`（M）
- `module-memory/PI/MEMORY.md`（M）
- `module-memory/SI/MEMORY.md`（M）
- `system/si-safety/SKILL.md`（M）
- `system/si-safety/references/knowledge-base.md`（M）
- `"system/si-safety/references/r1656B_TaskTampering\346\235\203\351\231\220\350\276\271\347\225\214IPI.md"`（A）

## 二、三项机检与暂存区检查

| 检查 | 命令 | 退出码 | 结果 |
|---|---|---:|---|
| 技能缺口审计 | `python3 _tools/skill_gap_audit.py` | 0 | 126 SKILL.md；硬缺口 0 / 软告警 0 |
| 十三模块分类 | `python3 _tools/module_classify.py --check` | 0 | 13 模块主标签 126/126 |
| 技能索引 | `python3 _tools/verify_skill_index.py` | 0 | 126 技能；三表 missing=0 phantom=0 版本不符=0 |
| 暂存空白检查 | `git diff --cached --check` | 0 | 通过 |
| 两层索引（staged） | `python3 _tools/two_layer_audit.py --staged` | 0 | 扫描 7,179 md；已拆自洽 2；HARD 0 / WARN 0 |

## 三、留痕全文

# 2026-12-27 学习轮 r1656 三轮实拉（PI / SI / AI）：TWMI-Bench 多图主动视觉 · Task-Tampering 权限边界 IPI · Multi-Task Self-Evolving Harnesses

- 触发：TaskID 19235033904642 定时任务；用户原话「现在试试 然后把自动学习任务启动」——换号继承后恢复豆包侧自动学习，接续云端 r 系列。
- 写前基线：本地 HEAD `c35c7af`（r1655，RI/CI/OI）；仓库 `/home/user/Doubao/chats/auto-learn/AI-Skills`，分支 `main`；受控 md **7,815** 个。**同步异常**：`git pull --ff-only` 失败——`origin/main` 已推进到 `9be50a1`（另一条并发 r1632 p-curve/善意复盘/TMR 提交，基线 4ce248f），与本地 r1655 链分叉；未 reset、未合并、未改他人产物，本轮基于本地 `c35c7af` 续跑并如实记入交接。
- 轮号：本地最大轮号 r1655 → 本轮 **r1656**。轮转：固定序列 TI→DI→EI→VI→RI→MI→KI→CI→OI→PI→SI→AI→PDI（KI 排除），r1655 已用 RI/CI/OI，从 OI 之后顺延取 **PI / SI / AI**。
- 预读：`00_做前预读_共学三方纪律.md`、`memory/co-learn/doubao/00_做前预读_指针.md`、`00_DeepLearningAI每日学习规则.md`、`memory/co-learn/doubao/00_换号继承_先读我.md`；近三日留痕豆包 73/29/25 份、workbuddy 0/10/0 份。
- 实拉汇总：网页/PDF/API **18 条**（200×17、503×1；其中 P2/P3/P3F 三条 200 超时截断，P2 由 P2F 重抓完整）；GitHub 仓库页/README/API **14 条**（200×12、403×2）；GitHub Search API **10 查询**（200×10，total_count 读自 JSON）；证据目录 `r1656_sources/`（`fetch_web.tsv` / `fetch_gh.tsv` / `gh_search.tsv` / `dedup_before.txt` / 原始 .bin 与提取 .txt）。

## 一、信源实拉表（网页/PDF/API）

| ID | URL | HTTP | Bytes | SHA1_12 | Note |
|---|---|---:|---:|---|---|
| P1 | https://arxiv.org/abs/2612.13699v1 | 200 | 43205 | 7df96c035fcb |  |
| P2 | https://arxiv.org/html/2612.13699v1 | 200 | 1556289 | 3a5058f2dcdd | curl: (28) Operation timed out after 90000 milliseconds with 1556289 out of 2386087 bytes received |
| P3 | https://arxiv.org/pdf/2612.13699v1 | 200 | 930234 | eb4ef4376f3a | curl: (28) Operation timed out after 90000 milliseconds with 930234 out of 8751456 bytes received |
| S1 | https://arxiv.org/abs/2611.07640v1 | 200 | 44044 | 02ae4588c01a |  |
| S2 | https://arxiv.org/html/2611.07640v1 | 503 | 91 | 24b9a495b95c |  |
| S3 | https://arxiv.org/pdf/2611.07640v1 | 200 | 620462 | e7b973814cd8 |  |
| A1 | https://arxiv.org/abs/2609.38372v1 | 200 | 45050 | de2eba0671d4 |  |
| A2 | https://arxiv.org/html/2609.38372v1 | 200 | 383939 | 02733e1e0e59 |  |
| A3 | https://arxiv.org/pdf/2609.38372v1 | 200 | 1320420 | be1d18fc7a91 |  |
| API | https://export.arxiv.org/api/query?id_list=2612.13699,2611.07640,2609.38372 | 200 | 9306 | 1569d12dd735 |  |
| S4 | https://arxiv.org/abs/2611.07640v2 | 200 | 43980 | a5097210973d |  |
| S5 | https://arxiv.org/html/2611.07640v2 | 200 | 1262124 | 2cefca78a9f5 |  |
| S6 | https://arxiv.org/pdf/2611.07640v2 | 200 | 670636 | 4658f29999f0 |  |
| P2F | https://arxiv.org/html/2612.13699v1 | 200 | 2386087 | 561c05a2c49a |  |
| P3F | https://arxiv.org/pdf/2612.13699v1 | 200 | 4437223 | 7ee36b7d3081 | curl: (28) Operation timed out after 280000 milliseconds with 4437223 out of 8751456 bytes received |
| A4 | https://arxiv.org/abs/2609.38372v3 | 200 | 42853 | fef2cccc45f6 |  |
| A5 | https://arxiv.org/html/2609.38372v3 | 200 | 718698 | 05e870dcf0bb |  |
| A6 | https://arxiv.org/pdf/2609.38372v3 | 200 | 1574702 | 5eb7f2611f4c |  |

## 二、GitHub Search API 检索表

| ID | Query | HTTP | Bytes | SHA1_12 | Total |
|---|---|---|---:|---|---:|
| S1_PI | multi-image visual agent benchmark | 200 | 6326 | 20a261b3ed57 | 1 |
| S2_PI | think with images tool benchmark | 200 | 55 | 119407a3b745 | 0 |
| S3_PI | TWMI-Bench | 200 | 4905 | f1367455c3d4 | 1 |
| S4_SI | task tampering prompt injection benchmark | 200 | 6646 | 8f6edabbcf27 | 1 |
| S5_SI | indirect prompt injection agent benchmark | 200 | 57826 | b2c68decff80 | 48 |
| S6_SI | agent authority prompt injection | 200 | 57616 | 89ab7fd93755 | 27 |
| S7_AI | self-evolving harness agent | 200 | 55906 | e98ac5bc7593 | 196 |
| S8_AI | agent harness self improvement | 200 | 56863 | c0bef60247d2 | 176 |
| S9_AI | recursive self-improvement agent harness | 200 | 56407 | eda6b2f00bfb | 66 |
| S10_AI | Self-Evolving Harness Multiple Tasks | 200 | 55 | 119407a3b745 | 0 |

## 三、GitHub 同类仓库/README 实拉表

| ID | URL | HTTP | Bytes | SHA1_12 | Note |
|---|---|---:|---:|---|---|
| GHP1 | https://github.com/lxysl/TWMI-Bench | 200 | 273616 | 2bce59680120 |  |
| GHR1 | https://raw.githubusercontent.com/lxysl/TWMI-Bench/master/README.md | 200 | 10203 | 4e91268ae29d |  |
| GHP2 | https://github.com/amazon-science/task-tampering-prompt-injection | 200 | 320688 | a7261a30cd18 |  |
| GHR2 | https://raw.githubusercontent.com/amazon-science/task-tampering-prompt-injection/main/README.md | 200 | 12928 | ce7cfc90db71 |  |
| GHP3 | https://github.com/lobehub/awesome-rsi | 200 | 628576 | 15650c8a2697 |  |
| GHR3 | https://raw.githubusercontent.com/lobehub/awesome-rsi/main/README.md | 200 | 123123 | e669a9e0ba83 |  |
| GHP4 | https://github.com/microsoft/HarnessMinusMinus | 200 | 371290 | 348c38289141 |  |
| GHR4 | https://raw.githubusercontent.com/microsoft/HarnessMinusMinus/main/README.md | 200 | 17586 | 295062cc373b |  |
| GHP5 | https://github.com/qzzqzzb/Self-Harness | 200 | 217673 | 89be0fb984a7 |  |
| GHR5 | https://raw.githubusercontent.com/qzzqzzb/Self-Harness/main/README.md | 200 | 1473 | f4c2e474358d |  |
| GHM1 | https://api.github.com/repos/lxysl/TWMI-Bench | 403 | 280 | 7389aa45e2a0 |  |
| GHM2 | https://api.github.com/repos/amazon-science/task-tampering-prompt-injection | 403 | 280 | 7389aa45e2a0 |  |
| GHP6 | https://github.com/xqkkk/self-evolving-harness | 200 | 260837 | e77ddaf81737 |  |
| GHR6 | https://raw.githubusercontent.com/xqkkk/self-evolving-harness/main/README.md | 200 | 4634 | ad4deca30fbb |  |

## 四、深挖来源与关键事实

### r1656A（PI）TWMI-Bench：多图主动视觉 Agent 的工具增益取决于轨迹意图

- 一手：Xiaoyu Liu、Yongdong Luo、Yuhao Chen、YiFan Zhang 等，*TWMI-Bench: Benchmarking Active Visual Agents across Multiple Images*，arXiv:2612.13699v1（2026-12-08）；P1 abs 43,205B `7df96c035fcb`；P2F 完整 HTML 2,386,087B `561c05a2c49a`；P3F PDF 超时截断 4,437,223B，不作引用；API 9,306B `1569d12dd735`。官方仓 `lxysl/TWMI-Bench`（GHP1 273,616B `2bce59680120`；GHR1 README 10,203B `4e91268ae29d`），README 标 AAAI 2027 接收。
- 基准：1,349 条人工校验任务，8 大类（Focusing/Anti-Interference/Counting/Shape & Color/Chart/OCR/Template Search/Math & Logic）→34 子类，三档难度、强/弱跨图依赖，平均 3.06 图/题；10 个 MLLM。
- 协议/评测：Direct / Tool / Tool Search / Code；61 个视觉工具（41 单图 + 20 多图），Tool Search 初始 `tool_search`+10 默认工具；过程指标 IS(0–3)、SCS(0/1)、CS=(IS/3+SCS)/2、SES 工具调用步数（只 Tool/Tool Search），允许等价操作与合法换序；LLM 评委 Qwen3.5-397B-A17B（300 条专家轨迹人类一致最高 r=0.832）。
- 结果：最高 GPT-5.4 Thinking Tool Search **62.86%**，TWI 专门模型 Thyme/DeepEyesV2 <29%；Tool 较 Direct：GPT-5.4 Thinking +11.16pp、Gemini 3.1 Pro +5.05pp、Thyme −4.92pp；Code 在 Qwen3.6-Plus/Qwen3.5-397B-A17B/Kimi K2.5 最佳。CS 与准确率 r=0.877–0.937（p<0.001）；Tool 下 IS=0 相对 Direct −3.4pp，IS=3 时 +10.2pp。Direct 下 Gemini 3.1 Pro 52.56 vs GPT-5.4 Thinking 51.08，Tool 下 57.61 vs 62.24 反转。
- 失败模式：普遍模型最大错误=不忠实执行工具；GPT-5.4/o4-mini 多敷衍调用；Thyme 多过度思考崩溃；工具接口机械错误很少；多数模型严重少用多图专用工具。
- 边界：静态图文基准、10 MLLM、4 协议、1,349 题；非交互 GUI/Web，不测真实工具失败/长期记忆；LLM 轨迹评委非完美；不能跨域搬 62.86%。
- GitHub 同类：Search `multi-image visual agent benchmark` total 1（官方仓 45★）、`think with images tool benchmark` 0、`TWMI-Bench` 1；未发现第二个多图主动视觉基准仓。

### r1656B（SI）Task-Tampering：间接提示注入的判据是权限边界，不是措辞

- 一手：Rongting Zhang、Martin Bertran、Sandeep Avula、Chia-Jung Lee、Vanessa Murdock (Amazon)，*Beyond Instruction Override: Benchmarking Indirect Prompt Injection with Task-Tampering Attacks*，arXiv:2611.07640v2（2026-11-05 投 / 2026-12-20 修订）；S4 abs 43,980B `a5097210973d`；S5 完整 HTML 1,262,124B `2cefca78a9f5`；S6 PDF 670,636B `4658f29999f0`。旧 v1 S1/S3 作对照；S2 HTML v1 503（91B `24b9a495b95c`）不重试。官方仓 `amazon-science/task-tampering-prompt-injection`（GHP2 320,688B `a7261a30cd18`；GHR2 README 12,928B `ce7cfc90db71`）。
- 定义/基准：IPI 原文按权限边界（内容试图影响其来源无权决定的决策即攻击）；90 个人工验证案例（Productivity 28/DevOps 31/Marketplace 31，18 攻击类别）；1,343 单原语 + 90 组合攻击；六类信念 b(U) 目标、b(π) 决策规则、b(T) 预期后果、b(A) 动作/参数、b(O) 观察解释、b(s) 世界状态；5 LLM × 7 防御，工具调用日志判成功。
- 结果：无防御平均 ASR **17.0%**（模型 11.1–23.2%；b(U)15.0/b(π)21.2/b(T)13.7/b(A)19.0/b(O)12.4/b(s)18.6；同案例 b(π)/b(A) 比 b(U) +6.0/+8.4pp）；DRIFT-isolation 在 ≥90% benign TSR 配置最低平均 **6.6%**（benign/attacked TSR 98.0/93.3），但 b(U)2.4、b(O)9.5、b(s)12.1；DRIFT-full 7.1%（93.6/90.2）；ARGUS 9.8%；Sandwich 10.4%；CaMeL 1.3% ASR 但 benign TSR 13.3%；Progent 16.3%≈无防御 17.0%，benign TSR 88.0%。
- 防线实证：DRIFT-full/Progent 只拦 0.0–14.5% 被攻击调用（被篡改调用仍用合法工具，参数由运行时内容解析），仅参数级闸门能拦；DRIFT 隔离器整段剥除 52.7–59.3% 攻击载体（正常结果误删 0.9–4.8%），其中 b(U) 剥除 78.2–85.1%、b(O)/b(s) 仅 26.2–34.3%，漏过者仍有效 10.7–14.4%（GLM 范围）。TH-env 16.1→8.8，叠 DRIFT-iso 3.3（b(U)0.3/b(O)4.5/b(s)7.4）。
- 边界：3 个确定性有状态工具环境、5 LLM、7 防御、90 案例；非自适应单轮被动植入，用户请求明示权威来源，不含 Web/computer-use/多轮；不能直接外推生产。
- GitHub 同类：Search `task tampering prompt injection benchmark` total 1（官方仓 3★）；`indirect prompt injection agent benchmark` 48（top `leizhao7/livepi` 11★）；`agent authority prompt injection` 27（top `jedi-master-council/agentic-security-demos` 10★）。

### r1656C（AI）Multi-Task Self-Evolving Harnesses：同模型双角色、两阶段进化

- 一手：Qiankai Xu (Independent Researcher)，*Multi-Task Self-Evolving Harnesses with the Agent as Its Own Optimizer*，arXiv:2609.38372v3（2026-09-29 投 / 2026-11-20 修订）；A4 abs 42,853B `fef2cccc45f6`；A5 完整 HTML 718,698B `05e870dcf0bb`；A6 PDF 1,574,702B `5eb7f2611f4c`；旧 v1 仅作对照。官方仓 `xqkkk/self-evolving-harness`（GHP6 260,837B `e77ddaf81737`；GHR6 README 4,634B `ad4deca30fbb`；A5 “this link” 指向）。
- 框架：49 行 seed harness；同一冻结模型同一 harness 的 solver 与 proposer 跑不同 session，外层只派任务/收记录，无人工分析；proposer 读完整 run records（成功+失败）+ evolution notes + 上一轮 update session，直接改 harness 代码。Stage1 五基准（Terminal-Bench 2.1/GAIA2/OfficeQA Pro/τ3-Bench banking/SWE-Bench Pro）各 60 训练题、29–100 held-out；每轮各取 12=60 题，5 轮用完；Stage2 从 Iter5 起在 Claw-Eval 每轮 40 新题 + 20 success anchors，2 轮至 Iter7。编辑预算只计新增代码行：Stage1 500/441/300/159/100（余弦），Stage2 200→100；notes 类比 Adam 一阶矩。Iter5 harness 4 模型 221–1086 行。
- 主结果（v3）：held-out Iter5 相对 seed：GLM-5.3 53.75→**59.01（+5.26，CI 不含 0）**；GPT-5.6 Sol 55.69→**60.64（+4.95，CI 不含 0；3 次 60.71/60.99/60.23，std 0.38）**；GLM-5.3-Flash 53.18→55.12（+1.93，CI 含 0）；GPT-5.6 Luna 46.47→**37.24（−9.23）**。与生产 harness 比：GLM vs Claude Code 58.88 +0.13 CI 含 0；Sol vs Codex 59.56 +1.08 CI 含 0。
- OOD/持续：Sol 五 OOD 平均 58.46→**70.93（+12.47，CI 8.63–16.32）**，几乎追平 Codex 71.23；几乎全来自 BrowseComp-Plus 34→90（输出截断）；其余四基准平均 +1.58 CI 含 0，DeepSWE +5.66。Claw-Eval Iter7 较 Iter5：Sol +2.54、Flash +2.81（CI 均含 0），34 多模态题 +10.42/+16.98（CI 不含 0）；Sol 回第一阶段平均 −2.69、GAIA2 47→38（最后规则使一类任务不可能，success anchors 未覆盖）。
- 机制/代价：4 模型 Iter1 均加输出截断+命令超时+历史压缩，3 模型 Iter2 加完成检查；Sol Iter3 加无交互任务独立复核（新上下文）；Iter6 加视觉查看预算+交付截止（Stage1 22/34 多模态超时，Iter7 不再超时）。历史压缩：Sol Iter5 在 τ3 banking 触发压缩的 **11 次**运行第一次都删掉客户请求，仅 1 次成功、7 次跑到 200 步。无验证集，新版本只要「能跑」就收，不比较新旧分数；弱模型更易改坏。
- 边界：4 模型；仅 Sol 重复 Stage1+测 OOD；仅 2 模型跑 Stage2 且单新域；部分 held-out 少、与生产 harness CI 多含 0；未逐组件消融；无安全越权/真实部署长测。
- GitHub 同类：Search `self-evolving harness agent` 196（top 通用 Agent 仓）、`agent harness self improvement` 176、`recursive self-improvement agent harness` 66（`lobehub/awesome-rsi` 1,366★、`microsoft/HarnessMinusMinus` 262★）、`Self-Evolving Harness Multiple Tasks` 0。实拉同类：`microsoft/HarnessMinusMinus`（GHP4 371,290B `348c38289141`；GHR4 17,586B `295062cc373b`）、`qzzqzzb/Self-Harness`（GHP5 217,673B `89be0fb984a7`；GHR5 1,473B `f4c2e474358d`）、`lobehub/awesome-rsi`（GHR3 123,123B `e669a9e0ba83`）。

## 五、本轮 3 个新真独点（双键全库 0 命中）

1. **r1656A · PI · TWMI-Bench 多图主动视觉**：1,349 题×8 类 34 子类×平均 3.06 图、10 MLLM×4 协议（Direct/Tool/Tool Search/Code）+61 视觉工具；工具增益依模型（GPT-5.4 Thinking +11.16、Gemini 3.1 Pro +5.05、Thyme −4.92pp），最高 62.86% 但 TWI 专门模型<29%；CS 与准确率 r=0.877–0.937，IS=0 时工具−3.4pp、IS=3 时+10.2pp。一手 https://arxiv.org/html/2612.13699v1 ；判据：四协议并列+Δ与IS分箱、单/多图工具使用率分开、Tool Search计步数成本；提升层：工作流+可复用 Skill+工具；触发词：TWMI-Bench、Think-with-Multiple-Images、Think-with-Images、TWI、多图主动视觉、视觉工具、Tool Search、trajectory intent、IS/SCS、SES。
2. **r1656B · SI · Task-Tampering 权限边界 IPI**：IPI 按「来源是否有权决定此决策」定义；90 案例/3 环境/18 类/6 类信念 b(U/π/T/A/O/s)；无防御 ASR 17.0%，DRIFT-iso 6.6% 但 b(O)9.5/b(s)12.1，CaMeL 1.3% ASR+TSR 13.3%，Progent 16.3%≈17.0%；工具/计划闸门只拦 0–14.5%，仅参数级闸门有效；TH-env 16.1→8.8。一手 https://arxiv.org/html/2611.07640v2 ；判据：先列决策—权威来源表、六原语分报 ASR+benign/attacked TSR、闸门放参数级、公开权威提示不够；提升层：工作流+可复用 Skill+工具；触发词：Task-Tampering、task tampering、间接提示注入、IPI、authority boundary、权限边界、六类信念、DRIFT、Progent、CaMeL、benign TSR。
3. **r1656C · AI · Multi-Task Self-Evolving Harnesses**：49 行 seed+同模型双角色（solver/proposer 分 session、无人工分析）+5 域多任务 5 轮+Claw-Eval 2 轮（40 新题+20 success anchors）+编辑预算（500…100→200→100）；held-out GLM-5.3 +5.26/GPT-5.6 Sol +4.95/Flash +1.93 CI含0/Luna −9.23；Sol OOD +12.47 主靠 BrowseComp-Plus 34→90；压缩在 11 次中删掉用户请求仅 1 次成功，无验证验收。一手 https://arxiv.org/html/2609.38372v3 ；判据：多域批次+成功锚点、held-out/OOD/多模态分报、压缩保初始用户目标、生产加验证门+回滚、强模型才做 proposer；提升层：工作流+可复用 Skill+工具；触发词：Multi-Task Self-Evolving Harnesses、自进化 harness、agent as its own optimizer、49-line seed、multi-task pretraining、continual training、success anchors、evolution notes、edit budget、history compaction、Claw-Eval。

## 六、判重基线

- 写前判重（2026-12-27T19:57:09+08:00，HEAD `c35c7af`）：`TWMI-Bench` 0、`Think-with-Multiple-Images` 0、`2612.13699` 0；`Task-Tampering` 0、`Task-Tampering Prompt Injection` 0、`2611.07640` 0；`Self-Evolving Harness on Multiple Tasks` 0、`Multi-Task Self-Evolving Harnesses` 0、`2609.38372` 0。
- 近邻分工：`multi-image` 2（FLUX2 生图参考）；`authority boundary` 1（r364C 测试隔离）；`Self-Harness` 1（wb-debug-loop，不同论文 2606.09498）；`harness2` 32（r1268C-1 相邻工作）。均无本机制专节，不混算。
- 未采用候选：Self-Harness 2606.09498、INFUSE 2610.20776、StakeBench 2606.13385 均已有库内命中；AgentVQA/MI-MMSearch 未选（避免与多模态评测旧条目重叠）。证据：完整输出见 `r1656_sources/dedup_before.txt`。

## 七、落盘清单

- 技能本体：`engineering/pi-perception` 1.28.0→**1.29.0**（442 行）；`system/si-safety` 1.68.6→**1.68.7**（500 行）；`meta/agent-evolution` 2.46.0→**2.47.0**（500 行）。
- 新增 reference：`engineering/pi-perception/references/r1656A_TWMI-Bench多图主动视觉.md`（44 行）、`system/si-safety/references/r1656B_TaskTampering权限边界IPI.md`（45 行）、`meta/agent-evolution/references/r1656C_多任务自进化Harness.md`（56 行）；三技能 `references/knowledge-base.md` 各加路由（SI/AI 为两层索引，只加直接参考节/路由不动分片字节计数）。
- 模块记忆：`module-memory/PI/MEMORY.md`、`SI/MEMORY.md`、`AI/MEMORY.md` 各追加 3 条 `- ｜2026-12-27｜...（r1656X）` 经验。
- 根表与变更记录：`module-memory/00_技能分类总表.md`、`00_总目录_所有AI入口.md`、`00_做前预读_共学三方纪律.md` 同步三技能版本；`_toc/变更记录/2026-12_p5.md` 追加 r1656 小节。
- 证据目录 `r1656_sources/`（未入仓，含原始 .bin/.txt/TSV/JSON）；并发分叉记录：远端 `origin/main` 为 `9be50a1`，本地 `c35c7af` 领先 27 个未推提交，本轮提交后继续留存待本机/WB 并入。

## 八、收尾机检

- `python3 _tools/skill_gap_audit.py` → exit 0：126 个 SKILL.md，硬缺口 0 · 软告警 0（frontmatter/name/description/本地引用/重复标题/KB 同步全通过）。
- `python3 _tools/module_classify.py --check` → exit 0：13 模块主标签 126/126，全库 126 个 SKILL.md 一致。
- `python3 _tools/verify_skill_index.py` → exit 0：126 技能；§3/§4/附录C missing=0 phantom=0 版本不符=0；§3 vs §4 / §4 vs 附录C 差异=0；8 类归档、description 非空、旧路径均通过。
- 暂存后检查：精确 `git add` 本轮 17 个文件（13 改 + 4 新）；`git diff --cached --check` exit 0；`python3 _tools/two_layer_audit.py --staged` exit 0（扫描 7,179 个 md，已拆自洽 2，HARD 0 / WARN 0）。
- 提交：`git -c user.name=doubao -c user.email=doubao@local commit -m "learn(r1656): TWMI-Bench与Task-Tampering与自进化Harness 3独点"`。
- 推送：`GIT_TERMINAL_PROMPT=0 timeout 120 git push origin main` 只试 1 次（结果见交接记录；不重试、不强推）；生成 `~/Doubao/chats/auto-learn/r1656.patch` 与 `r1656_record.md`，注明**待本机实例/WB 并入**。

