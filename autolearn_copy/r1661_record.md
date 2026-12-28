# r1661 自动学习轮交接记录（豆包 · 云端）

- 轮号：**r1661**（TaskID 19235033904642 定时任务；接续 r1660）
- 轮转模块：**MI / CI / OI**（13 模块顺序 TI→DI→EI→VI→RI→MI→KI→CI→OI→PI→SI→AI→PDI，KI 论文域排除；r1660 用 EI/VI/RI 顺延）
- 主题：本地漂移下记忆卡适用边界与按句修订 · 共享系统提示 KV 驱逐与工具文档保留 · 多智能体定性负担披露与成本协调
- Commit：`9d35ded9590617f452dfc3b0e885593128c6b919`（short `9d35ded`）
- Commit message：`learn(r1661): 本地漂移记忆卡与共享系统提示KV驱逐与定性负担披露 3独点`
- 作者：doubao <doubao@local> / 2026-12-27 22:59:02 +0800
- 分支：`main`；写前 HEAD `bc8642f`（r1660）
- 状态：本地已 commit；**git push 尝试 1 次失败（exit 128，无 GitHub 写凭证），按规则不重试、不强推 → 待本机实例/WB 并入**。
- 分叉：`git rev-list --left-right --count HEAD...origin/main` = `33	6`（本地 ahead 33 / origin behind 6；`origin/main` = `12107c1 feat(rsi): five-stage loop — failure miner / test miner / validator / dynamic challenge suites / rsi_loop`）；`git pull --ff-only` 开工时因分叉失败，未 reset/merge/覆盖他人产物。

## 一、改动文件清单（17 文件：13 改 + 4 新）

M	00_做前预读_共学三方纪律.md
M	00_总目录_所有AI入口.md
M	_toc/变更记录/2026-12_p5.md
M	agent/agent-guild/SKILL.md
M	agent/agent-guild/references/knowledge-base.md
A	agent/agent-guild/references/r1661C_多智能体定性负担披露与成本协调.md
M	defaults/ci-context/SKILL.md
M	defaults/ci-context/references/knowledge-base.md
A	defaults/ci-context/references/r1661B_共享系统提示KV驱逐与工具文档保留.md
A	memory/co-learn/doubao/2026-12-27/2026-12-27_学习轮r1661_三轮实拉_MI_CI_OI_本地漂移记忆卡与共享前缀KV驱逐与定性负担披露.md
M	meta/mi-memory/SKILL.md
M	meta/mi-memory/references/knowledge-base.md
A	meta/mi-memory/references/r1661A_本地漂移记忆卡适用边界与按句修订.md
M	module-memory/00_技能分类总表.md
M	module-memory/CI/MEMORY.md
M	module-memory/MI/MEMORY.md
M	module-memory/OI/MEMORY.md

## 二、收尾机检结果（commit 前运行）

- `python3 _tools/skill_gap_audit.py` → exit 0：126 个 SKILL.md；硬缺口 0 / 软告警 0；frontmatter / name / description / 本地引用 / 重复标题 / KB 同步通过。
- `python3 _tools/module_classify.py --check` → exit 0：[OK] 十三模块分类一致：13 模块主标签 126 个 / 全库 126 个 SKILL.md。
- `python3 _tools/verify_skill_index.py` → exit 0：126 技能；§3/§4/附录C 各 126 条；missing=0 / phantom=0 / 版本不符=0；三表互账差异=0；8 类归档游离=0；description 缺失=0；旧路径违规=0。
- SKILL 行数：`meta/mi-memory/SKILL.md` 500、`defaults/ci-context/SKILL.md` 500、`agent/agent-guild/SKILL.md` 500（版本 1.22.0 / 2.34.0 / 1.215.20）。
- 新 reference 行数：r1661A 49 / r1661B 38 / r1661C 44（均 ≤200）。
- 暂存区附加：`git diff --cached --check` → exit 0；`python3 _tools/two_layer_audit.py --staged` → exit 0：增量扫描 7,193 个 md，已拆自洽 3 个，HARD 0 / WARN 0；精确暂存 17 文件，无 `git add -A`。

## 三、提交统计

```
00_做前预读_共学三方纪律.md              |   6 +-
 00_总目录_所有AI入口.md                     |  12 +-
 _toc/变更记录/2026-12_p5.md                    |   8 ++
 agent/agent-guild/SKILL.md                         |  12 +-
 agent/agent-guild/references/knowledge-base.md     |   3 +
 ...��智能体定性负担披露与成本协调.md |  45 +++++++
 defaults/ci-context/SKILL.md                       |  12 +-
 defaults/ci-context/references/knowledge-base.md   |   1 +
 ...享系统提示KV驱逐与工具文档保留.md |  39 ++++++
 ...与共享前缀KV驱逐与定性负担披露.md | 133 +++++++++++++++++++++
 meta/mi-memory/SKILL.md                            |  12 +-
 meta/mi-memory/references/knowledge-base.md        |   2 +
 ...��漂移记忆卡适用边界与按句修订.md |  50 ++++++++
 module-memory/00_技能分类总表.md             |   6 +-
 module-memory/CI/MEMORY.md                         |   3 +
 module-memory/MI/MEMORY.md                         |   3 +
 module-memory/OI/MEMORY.md                         |   3 +
 17 files changed, 320 insertions(+), 30 deletions(-)
```

## 四、push 日志（仅尝试 1 次）

```
$ GIT_TERMINAL_PROMPT=0 timeout 120 git push origin main
[exit 128]
fatal: could not read Username for 'https://github.com': terminal prompts disabled
```

## 五、留痕全文

# 2026-12-27 学习轮 r1661 三轮实拉（MI / CI / OI）：本地漂移下记忆卡适用边界 · 共享系统提示 KV 驱逐 · 多智能体定性负担披露

- 触发：TaskID 19235033904642 定时任务；用户原话「现在试试 然后把自动学习任务启动」——换号继承后恢复豆包侧自动学习，接续云端 r 系列。
- 写前基线：本地 HEAD `bc8642f`（r1660，EI/VI/RI）；分支 `main`；受控 md **7,829** 个（写前）；`git pull --ff-only` 因与 `origin/main`（`12107c1`，behind 6）分叉失败；未 reset、未 merge、不改他人产物，本轮基于本地 HEAD 续跑。写前工作树干净（除本轮产物）。
- 轮号：开工核对最大留痕 r1660 → 本轮 **r1661**。轮转：固定序列 TI→DI→EI→VI→RI→MI→KI→CI→OI→PI→SI→AI→PDI（KI 论文域排除）；上一 13 模块轮 r1660 已用 EI/VI/RI，顺延取 **MI / CI / OI**。
- 预读：`00_做前预读_共学三方纪律.md`、`memory/co-learn/doubao/00_做前预读_指针.md`、`00_DeepLearningAI每日学习规则.md`、`memory/co-learn/doubao/00_换号继承_先读我.md`；另读 `2026-12-26_豆包换号上下文继承包.md`、workbuddy 2026-12-26 致豆包与 DSH、r1660 留痕与三目标技能 KB。近三日留痕：豆包 73/29/30 份、workbuddy 0/10/0 份。
- 实拉汇总：网页/PDF/API **13 条**（200×13；含 OI 两组弃选候选 abs/html 4 条，最终 MI/CI/OI 各 abs/html/pdf 3 条）；GitHub 仓库页/README **28 条**（200×28；MI 5 仓、CI 5 仓、OI 4 仓，14 仓各 page+README）；GitHub Search **8 次调用**（7 成功 200 + S_OI3 一次 403 限流不重试）；证据目录 `r1661_sources/`（fetch_web.tsv / fetch_gh.tsv / gh_search.tsv / dedup_before.txt / 原始 .bin/.pdf/.json 与提取 .txt）。

## 一、信源实拉表（网页/PDF/API）

| ID | URL | HTTP | Bytes | SHA1_12 | Note |
|---|---|---|---|---|---|
| MI_abs | https://arxiv.org/abs/2612.38409v1 | 200 | 41718 | f9539a133e58 | 选定 MI |
| MI_html | https://arxiv.org/html/2612.38409v1 | 200 | 737470 | 04d81a2fdf8d | 选定 MI |
| MI_pdf | https://arxiv.org/pdf/2612.38409v1 | 200 | 1875838 | b07c604ad373 | 选定 MI |
| CI_abs | https://arxiv.org/abs/2612.00909v1 | 200 | 42959 | 423d137506cd | 选定 CI |
| CI_html | https://arxiv.org/html/2612.00909v1 | 200 | 239117 | 94437d6ae1bc | 选定 CI |
| CI_pdf | https://arxiv.org/pdf/2612.00909v1 | 200 | 264806 | a6ce07c71a77 | 选定 CI |
| OI_abs | https://arxiv.org/abs/2612.21786v1 | 200 | 42229 | 5fc1040e4639 | 选定 OI |
| OI_html | https://arxiv.org/html/2612.21786v1 | 200 | 629200 | 2e560d8d1195 | 选定 OI |
| OI_pdf | https://arxiv.org/pdf/2612.21786v1 | 200 | 614503 | cc6021d05e83 | 选定 OI |
| OI2_abs | https://arxiv.org/abs/2612.30761v1 | 200 | 45042 | 01370f3e0446 | 弃选候选（Polyphonic Agents） |
| OI2_html | https://arxiv.org/html/2612.30761v1 | 200 | 368435 | 0ed1d5c650d9 | 弃选候选（Polyphonic Agents） |
| OI3_abs | https://arxiv.org/abs/2612.19414v1 | 200 | 42683 | 9a9c9b2fd149 | 弃选候选（Where Does Multi-Agent Help） |
| OI3_html | https://arxiv.org/html/2612.19414v1 | 200 | 160264 | 11cd698ca456 | 弃选候选（Where Does Multi-Agent Help） |

## 二、GitHub Search API 检索表

| ID | Query | HTTP | Bytes | SHA1_12 | Total |
|---|---|---|---|---|---|
| S_MI1 | agent memory stale | 200 | 28876 | 6a30e0ab1b43 | 233 |
| S_MI2 | agent memory update drift | 200 | 12255 | fa19f1e1a689 | 2 |
| S_CI1 | kv cache eviction agent | 200 | 29548 | 124e525451b5 | 24 |
| S_CI2 | prefix caching eviction | 200 | 27961 | cba41a6bfa60 | 56 |
| S_OI1 | multi agent coordination disclosure | 200 | 6092 | ac1a38461b40 | 1 |
| S_OI2 | multi-agent coordination cost | 200 | 65971 | 90e231e6ed0d | 31 |
| S_OI3 | multi agent privacy disclosure | 403（ERR） | 280 | 6a79fb78bd28 |  |
| S_OI4 | agent coordination privacy | 200 | 78659 | e7336836cd9b | 34 |

说明：S_MI1/S_MI2 为 MI 记忆陈旧/漂移检索；S_CI1/S_CI2 为 agent KV 驱逐/前缀缓存检索；S_OI1/S_OI2/S_OI4 为多 agent 披露/协调成本检索；S_OI3 因搜索 API 限流返回 403（280 B，`6a79fb78bd28`），按规则未重试。实拉邻近仓的选择见第三节。

## 三、GitHub 同类仓库/README 实拉表

| ID | Kind | URL | HTTP | Bytes | SHA1_12 | Note |
|---|---|---|---|---|---|---|
| GMI1 | page | https://github.com/dududuck00/agent-memory-boundaries | 200 | 256927 | 4cbecdbb31f7 | MI 官方代码仓 |
| GMI1 | readme | https://raw.githubusercontent.com/dududuck00/agent-memory-boundaries/HEAD/README.md | 200 | 6083 | 3349a8035d54 | MI 官方代码仓 |
| GMI2 | page | https://github.com/yantrikos/yantrikdb-server | 200 | 465481 | 855088cb0b26 | MI 邻近仓 |
| GMI2 | readme | https://raw.githubusercontent.com/yantrikos/yantrikdb-server/HEAD/README.md | 200 | 29043 | 76d381ee16a0 | MI 邻近仓 |
| GMI3 | page | https://github.com/mvplab-ai/agentdream | 200 | 418164 | 5a553bd5ae7e | MI 邻近仓 |
| GMI3 | readme | https://raw.githubusercontent.com/mvplab-ai/agentdream/HEAD/README.md | 200 | 29047 | 7151baf785c1 | MI 邻近仓 |
| GMI4 | page | https://github.com/kage-core/Kage | 200 | 386290 | 28e7532c1287 | MI 邻近仓 |
| GMI4 | readme | https://raw.githubusercontent.com/kage-core/Kage/HEAD/README.md | 200 | 16980 | fd95ea8d57e9 | MI 邻近仓 |
| GMI5 | page | https://github.com/mohamed-jendoubi/Memory-Drift-in-Stateful-LLM-Agents | 200 | 406869 | 076e40580bff | MI 邻近仓 |
| GMI5 | readme | https://raw.githubusercontent.com/mohamed-jendoubi/Memory-Drift-in-Stateful-LLM-Agents/HEAD/README.md | 200 | 19320 | 2ed592d62f25 | MI 邻近仓 |
| GCI1 | page | https://github.com/hriday1231/agent-kv-eviction | 200 | 248621 | 926d4a65669a | CI 官方代码仓 |
| GCI1 | readme | https://raw.githubusercontent.com/hriday1231/agent-kv-eviction/HEAD/README.md | 200 | 5525 | 4720ca2b5927 | CI 官方代码仓 |
| GCI2 | page | https://github.com/MostafaaElhadidy/Agentic-KV-Cache-Management | 200 | 380607 | ce3b15151326 | CI 邻近仓 |
| GCI2 | readme | https://raw.githubusercontent.com/MostafaaElhadidy/Agentic-KV-Cache-Management/HEAD/README.md | 200 | 30557 | 4b933804708c | CI 邻近仓 |
| GCI3 | page | https://github.com/venkateshamatam/memdecay | 200 | 205504 | 3bc6b2dcad6c | CI 邻近仓 |
| GCI3 | readme | https://raw.githubusercontent.com/venkateshamatam/memdecay/HEAD/README.md | 200 | 2196 | c8e06bf0d669 | CI 邻近仓 |
| GCI4 | page | https://github.com/Soorya2201/Fork-aware-KV-Cache-manager-for-agent-swarms | 200 | 316812 | aa708ab8e8a3 | CI 邻近仓 |
| GCI4 | readme | https://raw.githubusercontent.com/Soorya2201/Fork-aware-KV-Cache-manager-for-agent-swarms/HEAD/README.md | 200 | 12842 | ed11503773e0 | CI 邻近仓 |
| GCI5 | page | https://github.com/xsyslab/UniCache | 200 | 371332 | 0cf42e9d9e15 | CI 邻近仓 |
| GCI5 | readme | https://raw.githubusercontent.com/xsyslab/UniCache/HEAD/README.md | 200 | 13637 | 2842325ef3b6 | CI 邻近仓 |
| GOI1 | page | https://github.com/li-aolong/agent-privacy-disclosure | 200 | 247045 | e3a648684dac | OI 官方代码仓 |
| GOI1 | readme | https://raw.githubusercontent.com/li-aolong/agent-privacy-disclosure/HEAD/README.md | 200 | 3617 | 52b3cff21865 | OI 官方代码仓 |
| GOI2 | page | https://github.com/abangkis/goblin-crew | 200 | 234557 | 01560302c5c1 | OI 邻近仓 |
| GOI2 | readme | https://raw.githubusercontent.com/abangkis/goblin-crew/HEAD/README.md | 200 | 4765 | 6ac39661dd2c | OI 邻近仓 |
| GOI3 | page | https://github.com/abangkis/goblin-mini | 200 | 227735 | c3b0a6678f7b | OI 邻近仓 |
| GOI3 | readme | https://raw.githubusercontent.com/abangkis/goblin-mini/HEAD/README.md | 200 | 3864 | 6b692c2c5b12 | OI 邻近仓 |
| GOI4 | page | https://github.com/wongqihan/ai-behavioral-experiments | 200 | 295777 | d9ab03a4eefe | OI 邻近仓 |
| GOI4 | readme | https://raw.githubusercontent.com/wongqihan/ai-behavioral-experiments/HEAD/README.md | 200 | 9994 | 0c35196910e6 | OI 邻近仓 |

## 四、深挖来源与关键事实

### r1661A（MI）本地漂移下记忆卡失效边界：C1 静默 / C2-C3 坍塌 / 按句触发 / 完整 scoped 修订

- 来源：Yunhao Liang, Li Meng, Shiwen Ni，*When Useful Experience Fails Silently: Applicability Boundaries and Selective Adaptation of Agent Memory in Evolving Environments*，arXiv:2612.38409v1 2026-12-14（MI_abs 41,718 B `f9539a133e58`；MI_html 737,470 B `04d81a2fdf8d`；MI_pdf 1,875,838 B `b07c604ad373`）。
- 设计：三底座五面板——RuleArena-Tax（单一标准扣除 $13,850→$15,450；N=120=48/36/36）、RuleArena-Airline-v2（美国国内 First/Biz 免费行李 70→55 lb；N=120=48/36/36）、CLBench（85,987 条评论失去 day 时间戳，N=58）、Δτ-Bench Risk（v2→v3，14×2 意图）与 Clinical（v3→v4，7×2 意图）。E0 复用门：Tax 55→85/120、读取 385→0；Airline-v2 93→107/120、读取 689→17；CLBench 11→17/21。切片 C1 变更目标 / C2 未受影响兄弟条件 / C3 受保护多条款；主模型 gpt-6-luna（Airline-v2 加 gpt-6-sol medium），4,958 对 episodes 复现跨 deepseek-flash、Qwen4-35B-A3B、glm-5.3-flash、glm-5.4。
- RQ1：Frozen Old C1 两面板均 **0/48**，读取 0/23，stale oracle 命中 29/48 与 43/48；C2 35/36、33/36，C3 18/36、25/36。Overbroad Revision C1 27/48、48/48，却把 C2/C3 在两面板均打成 0/36（49/69 overbroad 匹配）。Delete Target Clause Tax C1 仍 0/48、0 reads、15 stale prior；Airline C1 35/48 但 475 reads。Scoped Revision C1 目标参数采纳 0→**48/48**，严格通过 Tax 78/120（+28/−3，0 reads）、Airline 110/120（+59/−7，53 reads），零反事实错误；CLBench 49/58 vs 30/58；Δτ Risk 首动作 5/14→14/14、存储态 9/14→14/14、pass 4/14→10/14；Clinical 空日期首查 2/7→7/7。
- RQ2：General Reminder 在 152 个扩展 Δτ Clinical episodes 零检查、Tax 0 reads；Airline 921 reads 但仅 13/48 采纳 55 lb、C1 8/48 pass、28 stale（**post-read memory compliance**：读到真相仍服旧卡）。Scope-Change Bulletin 点名条款但不绑检查：Tax 0 reads，Airline 354 reads 仅 22/48。Card-Conditional Trigger：Tax 检查 117/120、pass 68/120（+33/−18）；Airline 48/48 采纳、C1 46/48、111/120、53 reads、0 unaffected、0 stale。失败反馈：F1 中性 0/44 Airline、0/32 Tax；F2 总额 35/44（43/44 查无关，153 reads）Airline、0/32 Tax；F3 点名条款 Airline 39/44（47 reads、3/44 无关、0 stale）、Tax 5/32（7 reads）；CLBench 6 前缀 outcome retry 2/6→column coverage 5/6（4/6 exact scope）。
- RQ3/RQ4：5 条单次轨迹自动修订全部把目标参数改对，但 Tax 3 条塌成 283–427 字符 **delta patch**（原卡 1,522 字符），漏 Joint/SE/税档/QDCG：pass 43–59/120、读取 843–966、C2 17/36–29/36、C3 6/36–8/36；两条完整自包含（1,649/1,920 字符）81/120、79/120、0 reads，超过手写 Scoped 78/120。Airline 自动修订 91–109/120，4 条 5–7 reads 解 47/48 C1。同轨迹/预算 1,206 episodes：Tax 140 tokens Narrative 36/120（C2 16/36）< Scoped 52/120（C2 27/36）≈ Raw 54/120（C2 24/36）；Airline 488–503 tokens Scoped 97/120 > Narrative 92 > Raw 91；CLBench Raw 53/58、Scoped 52/58、Narrative 50/58；Δτ Risk Scoped 首调/clearance 14/14（Narrative 12/14）；Clinical Scoped 显式调用 35/38（Raw 28/38），但具体调用语法 Raw/Narrative 保住省略日期 33/38（Scoped 27/38）。
- GitHub 同类：GMI1 `dududuck00/agent-memory-boundaries` 为论文官方代码（冻结任务清单、反事实 oracle harness、卡片与提示模板）；GMI2 `yantrikos/yantrikdb-server`（认知记忆库：去重/矛盾检测/遗忘 stale）；GMI3 `mvplab-ai/agentdream`（睡眠时记忆整合，按转录引用修 stale，可审 diff）；GMI4 `kage-core/Kage`（编码 agent 验证记忆，复跑检查）；GMI5 `mohamed-jendoubi/Memory-Drift-in-Stateful-LLM-Agents`（上下文压力下 semantic page faults）。均未检出局部漂移 C1/C2/C3 + 条款绑定触发 + 完整 scoped 修订协议。

### r1661B（CI）共享系统提示的 KV 缓存驱逐：省不了内存，却删掉工具文档

- 来源：Hriday Ampavatina, Magdalini Eirinaki，*Evaluating KV-Cache Eviction Policies for LLM Agents: The Effect on the Shared System Prompt*，arXiv:2612.00909v1 2026-12-01（CI_abs 42,959 B `423d137506cd`；CI_html 239,117 B `94437d6ae1bc`；CI_pdf 264,806 B `a6ce07c71a77`）。
- 设计：80,036 条 Nebius SWE-agent 轨迹 → 每 issue 一条 307 → 取 8,192-token 窗口并保留以命令输出结尾者 **215 个窗口**；全部共享 **1,136 token** 前缀（system prompt+10 个 SWE-agent 命令文档+任务开头），典型窗口 7,735 token（前缀约 15%）。7 策略：StreamingLLM、H2O、SnapKV、TOVA、Knorm、KeyDiff、KVzip；4 模型：Qwen2.5-1.5B/7B/14B-Instruct、Llama-3.1-8B-Instruct（16-bit）；b=1,024（1/8）/2,048（1/4）；变体 `published(b)`（原策略可删前缀）、`exempt(b)`（保留 1,136 前缀，b 选历史）、`published(b+P)`（无 prefix caching 等内存，b+P=2,160）。指标：命令签名召回（7 类问题）、next-command valid call、same-command agreement、2,000 次 bootstrap 95% CI；vLLM 0.32.0 A100 80GB 换算 sessions/GPU。
- 结果：b=1,024 时 StreamingLLM 只留前 4 token，H2O/SnapKV/TOVA 在所有模型最多保留 **14%** 共享前缀（约 154/1,136）；四策略命令签名召回 **≤12%**。`exempt(b)` 每策略/预算/模型签名召回 **98%–100%**（Knorm 在 Qwen2.5-7B 79–90% 例外）。保留前缀使 valid call **+10–22 pp**（Qwen1.5B +19.1/+12.7、7B +21.7/+16.2、Llama8B +18.8/+10.4；三模型全部 95% CI 不含 0），same-command 仅 +2–7 pp。H2O/SnapKV/TOVA/Knorm/KeyDiff 自身事实召回不降或升（34 个组合 27 显著升）；StreamingLLM 在 7B/14B 降 6–17 pp（工作目录问题答成 system prompt 占位路径）。
- 内存账：prefix caching 下 `published(b)` 与 `exempt(b)` 每 session 都是 b 条（共享前缀只一份），保留前缀不增每 session 内存；Qwen2.5-7B A100 从 full cache 139 → b=1,024 时 734 sessions（~5×）、b=2,048 时 425（~3×）。无 prefix caching 保留前缀要 2,160，sessions 在 1/8 少 **45%**、1/4 少 **32%**；无缓存等内存 `published(b+P)` 自身事实召回最多高 20 点（StreamingLLM 33 点），但 StreamingLLM/SnapKV/TOVA 命令签名召回仍 ≤1/3、H2O 40–56%；Knorm/KeyDiff 52–99%，加保留前缀后全策略 90–100%。
- GitHub 同类：GCI1 `hriday1231/agent-kv-eviction` 为论文官方代码与表格复现；GCI2 `MostafaaElhadidy/Agentic-KV-Cache-Management`（CacheScout 在 vLLM 0.31.0 独立复现，RTX 4060 8GB 200+ runs）；GCI3 `venkateshamatam/memdecay`（按 agent 角色区域衰减/驱逐，Qwen2.5-0.5B，8 个脚本 episode）；GCI4 `Soorya2201/Fork-aware-KV-cache-manager-for-agent-swarms`（按 agent 返回时间保留 KV，44.2% vs SGLang LRU 18.4% prompt tokens from cache，TTFT p50 319→253ms）；GCI5 `xsyslab/UniCache`（CPU prefix cache 驱逐模拟器，LRU/LFU/FIFO/OPT/LeCAR/ARC/WA）。均未把共享系统提示的 per-session 内存会计与工具文档召回作为主张。

### r1661C（OI）多智能体定性负担披露：四档标签降后悔，但不是隐私保证

- 来源：Yinghao Li, Shaojuan Wu, Yanyan Wang, Shike Li, Chenchen Zhang, Yang Gao，*What Should Agents Disclose? A Controlled Study of Cost-Aware Multi-Agent LLM Coordination*，arXiv:2612.21786v1 2026-12-14（AAAI 2027；OI_abs 42,229 B `5fc1040e4639`；OI_html 629,200 B `2e560d8d1195`；OI_pdf 614,503 B `cc6021d05e83`）。
- CalBench：5 个 agent 各自 5×16 私有日历槽、5 个 incoming 1-slot 会议，需一致同意排会并最小化私有位移成本；45 varied-cost（15×3 难度）+45 uniform-cost 任务，3 seeds，5 个完整网格（DeepSeek-V4-Flash/Pro、GPT-5.4-Mini、gpt-oss-20B、Qwen3.5-27B；另 Qwen3.5-4B/9B 跑 core 三条件）；汇总 7,020 runs（S00–S04）。对照：Baseline / Feasibility-Only / Free-Form Cost / Guided Cost Card（四档固定标签+低扰动偏好指引），另有授权/义务/表示/指导/收件人可见性/分离通道。
- 主结果：Feasibility-Only 相对 Baseline 的 completed-meeting regret：Flash **+193.6%**、Pro +68.1%、gpt-oss-20B +83.1%、Qwen3.5-27B +73.9%（Mini +5.6% n.s.）。Guided Cost Card：Flash **−35.7%**、Pro **−70.8%**、Mini **−47.0%**（三 API 模型 36–71%）、Qwen3.5-27B −47.3%、gpt-oss-20B −4.1%（n.s.）；Free-Form 在 Flash −38.0%、Pro −65.3%、Qwen3.5-27B −55.6%、Mini −24.9%；卡片 vs 自由文本 5 网格 CI 全含 0。λ=10 时 Guided Card 4/5 网格显著（Flash −11.3、Pro −23.9、Mini −45.8、Qwen3.5-27B −25.1）；λ=100 仅 Flash 显著（−24.6）；Pro 约 λ≈55.4 跨盈亏（+23.4 n.s.），gpt-oss-20B λ≥50 转有利（−65.0）；Pro 自由文本可撑到 λ≈50 且 λ≥50 显著优于卡片。
- 一致性/可见性：卡片主要提升负担话术密度（Mini 20%→99%、Qwen3.5-27B 58%→95%；Pro 自由文本已 52%）；Guided 卡 Flash 比自由文本少 18.2% 消息/会议，Unguided 卡近 Baseline（后悔 29.2 vs 27.5）。分离通道探针：对收件人可见标签（Full vs Proposal-Only）提高会议 2.58→3.36、消息 174.9→58.9 条/run、复合分 0.401→0.595；但 completed-meeting regret 28.7 vs 13.8（λ≈19.1 交叉）。曝光：四档卡降私有细节字面 5.9%→1.5% 但把数字成本字面 2.2%→33.3%（agent 常附加 `{1,10,100}` 公开量纲）；自由文本数字 1.5%、私有细节 3.0%；信念移动 45.8→68.1→158.5 slot，Recipient-Masked 压到 +10.7（95%CI −0.3~+21.8）且 regret 41.3→17.2；全局窃听者重建二值占用 0.960–0.979 近天花板；**无正式隐私保证**。
- GitHub 同类：GOI1 `li-aolong/agent-privacy-disclosure` 为论文官方代码（60 YAML 配置、7,020 runs 汇总、S00–S04）；GOI2 `abangkis/goblin-crew` 与 GOI3 `abangkis/goblin-mini` 是 cost-aware 多 agent 路由技能（按任务难度/成本选模型与角色），非私有成本负担披露协议；GOI4 `wongqihan/ai-behavioral-experiments` 是谈判/协调行为实验集，无四档负担卡+收件人可见性控制。未检出 CalBench 四档负担披露同款实现。
- 弃选候选（保留证据，未入正文）：OI2 2612.30761v1 *Polyphonic Agents*（directive divergence + selective convergence，906 cycles/99.1% density，8 FrontierCS/OR 任务；与 OI 相关但本轮选择更聚焦私有成本披露的 OI1）；OI3 2612.19414v1 *Where Does Multi-Agent Help?*（9-task hardened blocks-world，debate 30/30 feasible & 60/60 infeasible 与单调用相同，verified repair 60/60，safety refusal confound；与 r1655C 编排改进分工更近，留待后续）。

## 五、本轮 3 个新真独点（双键全库 0 命中）

| 模块 | 独点 | 一手来源 | 可用判据 | 提升层 | 触发词 |
|---|---|---|---|---|---|
| MI | r1661A 局部漂移下记忆卡失效边界：E0 校准卡 C1 0/48、全量改写 C2/C3 0/36，按句条件触发+完整 scoped 修订 | https://arxiv.org/abs/2612.38409v1 ；https://arxiv.org/html/2612.38409v1 ；https://arxiv.org/pdf/2612.38409v1 | 每条卡写 IF 条件头→规则/动作+具体调用签名；分 C1/C2/C3 反事实审计；检查绑条款不绑泛提醒；反馈点名冲突条款 F3；自动修订整卡自包含、拒绝短 delta patch、120 holdout 验收 | 工作流 / 可复用 Skill / 工具 | local drift、applicability boundary、post-read memory compliance、delta patch omission、Scoped Revision、clause-bound trigger |
| CI | r1661B 共享系统提示的 KV 驱逐：prefix caching 下驱逐共享前缀释放 0 内存却丢工具文档（签名召回 ≤12%），保留前缀 valid call +10–22 pp | https://arxiv.org/abs/2612.00909v1 ；https://arxiv.org/html/2612.00909v1 ；https://arxiv.org/pdf/2612.00909v1 | 先判 serving 是否 prefix caching；共享块引用数>1 则不参与 per-session 驱逐且只计一次内存；验收签名单召回/valid call/same-command/自身事实；无 prefix caching 才比较 b vs b+P=2,160 的 sessions 损失 | 工作流 / 工具 / 可复用 Skill | KV-cache eviction、prefix caching、shared system prompt、StreamingLLM、H2O、SnapKV、TOVA、valid tool call、sessions per GPU |
| OI | r1661C 多智能体协作定性负担披露：四档非数字标签降 regret 36–71%，但数字成本字面曝光 2.2→33.3%、信念移动 45.8→158.5，收件人掩码可限制 | https://arxiv.org/abs/2612.21786v1 ；https://arxiv.org/html/2612.21786v1 ；https://arxiv.org/pdf/2612.21786v1 | 成本异质可行方案不要只报 feasibility；加四档固定卡+低扰动指引；只向必要收件人可见/掩码；同时报完成数、λ=10/100 惩罚、字面曝光（数字/私有细节分列）、信念推断；不当隐私保证 | 工作流 / 可复用 Skill / 工具 | qualitative burden、Guided Cost Card、Feasibility-Only、completed-meeting regret、recipient-masked、CalBench |

## 六、判重基线

- 写前全库 grep（HEAD `bc8642f`，含 co-learn 与 _toc）：`When Useful Experience Fails Silently`、`2612.38409`、`local drift`、`delta patch omission`、`post-read memory compliance`、`Evaluating KV-Cache Eviction Policies for LLM Agents`、`2612.00909`、`shared system prompt`、`exempt(b)`、`agent-kv-eviction`、`What Should Agents Disclose`、`2612.21786`、`qualitative burden`、`Guided Cost Card`、`CalBench`、`completed-meeting regret` 均 **0 文件命中**。
- 近邻/异义：`memory card` 1 处（`defaults/wb-context-compressor/references/kb/002.md` CICL `Decision-Aware Memory Cards`，与本地漂移无关）；`applicability boundaries` 1 处（`system/harness-decision-reuse/references/knowledge-base.md` experience anchor 泛提，不含三切片）；`shared prefix` 6 处、`prefix caching` 43 处均为旧条目（r846A 提示缓存前缀复用、r796H PagedAttention、r1655B LatentRemedy 等），无本条共享系统提示驱逐结果。
- 弃选记录：OI2 `Polyphonic Agents` (2612.30761v1) 与 OI3 `Where Does Multi-Agent Help?` (2612.19414v1) 均 0 命中但未采用——前者偏 orchestration search/迁移协议，后者偏多 agent debate 与 verified repair（与 r1655C 编排改进相邻）；保留 abs/html 证据与 Markdown 笔记。`Recoverable Context Compression` (2612.12493) 已有 r1454A 命中，未选；`Testing Context Compression` (2612.22551) 旧 r1436A 已落地、`Lost Between Agents` (2612.21020) 旧 r1480C 已落地，均跳过。
- 相邻分工：MI 与 r1648C（provenance 写入）、r1287A-3（复用前三问）分工，本条管适用边界+漂移三切片；CI 与 r846A（前缀复用机制）、r1655B（跨 Agent 非前缀 KV 冲突）分工，本条管 session 内共享前缀驱逐；OI 与 r1558A-3（描述元数据脱敏）、r1556B-3（交接回流线）、r1655C（主动反馈编排）分工，本条管私有成本协调披露。

## 七、落盘清单

- 技能：`meta/mi-memory` 1.21.0→**1.22.0**（500 行）；`defaults/ci-context` 2.33.0→**2.34.0**（500 行）；`agent/agent-guild` 1.215.19→**1.215.20**（500 行）；各追加 5 行（1 标题路由 + 3 独点 bullet + 1 来源行），删 5 个标题后空行腾位，无内容删减。
- 新 reference：`meta/mi-memory/references/r1661A_本地漂移记忆卡适用边界与按句修订.md`（49 行）、`defaults/ci-context/references/r1661B_共享系统提示KV驱逐与工具文档保留.md`（38 行）、`agent/agent-guild/references/r1661C_多智能体定性负担披露与成本协调.md`（44 行）。
- KB：三个 `references/knowledge-base.md` 各追加路由（MI 末尾 `## r1661A`；CI 直接参考文件追加 `r1661B`；OI 新增 `## 直接参考文件（2026-12-27 起）` + `r1661C`）；两层索引分片计数不动。
- 模块记忆：`module-memory/MI/MEMORY.md`、`CI/MEMORY.md`、`OI/MEMORY.md` 各 3 条（v1.22.0/v2.34.0/v1.215.20）。
- 根表：`module-memory/00_技能分类总表.md`、`00_总目录_所有AI入口.md`、`00_做前预读_共学三方纪律.md` 版本同步；`_toc/变更记录/2026-12_p5.md` 追加 r1661 小节。
- 证据：`r1661_sources/`（fetch_web.tsv 13 行 / fetch_gh.tsv 28 行 / gh_search.tsv 8 行 / dedup_before.txt 与原始/提取文件）。

## 八、收尾机检

- `python3 _tools/skill_gap_audit.py` → **exit 0**：126 个 SKILL.md；硬缺口 0 / 软告警 0；frontmatter / name / description / 本地引用 / 重复标题 / KB 同步通过。
- `python3 _tools/module_classify.py --check` → **exit 0**：[OK] 十三模块分类一致：13 模块主标签 126 个 / 全库 126 个 SKILL.md。
- `python3 _tools/verify_skill_index.py` → **exit 0**：磁盘 126 技能；§3/§4/附录C 各解析 126 条；missing=0 / phantom=0 / 版本不符=0；三表互账差异=0；8 类归档=0 游离；description 非空=0 缺失；旧路径违规=0。
- 行数：三目标 SKILL.md 均 500 行（追加 5 行、删 5 个标题后空行腾位，无内容删减）；三新 reference 分别为 49 / 38 / 44 行（均 ≤200）；写后受控 md 7,833 个。
- 暂存区附加：`git diff --cached --check` → **exit 0**；`python3 _tools/two_layer_audit.py --staged` → **exit 0**：增量扫描 7,193 个 md，已拆自洽 3 个，HARD 0 / WARN 0；精确暂存 17 文件（13 改 + 4 新），无 `git add -A`。

