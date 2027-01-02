# 六模型异源互斥路由与 RSI 编队规范

> 适用范围：DSH / WorkBuddy / 反重力AI 的多 Agent 委派与 RSI（V2/V3/v4）实验编队；配合 `SKILL.md` 的 R0/R1/R2/R5/R6 与 `multi-agent-duel-rotation` 使用。
> 核心原则：**单一主控 + 专业最小子集 + 异源互斥 + 本地硬门禁终审**（不把 6 个模型做成 6 个平级指挥官，也不做 6 级串行传话筒）。

## 一、六模型（+K3.2F 替补）真实注册定盘表

| 岗位角色 | 真实模型 ID（优先通道） | 备选通道 / 状态 | 模态与工具 | 核心职责（边界不重叠） | 禁用与回避红线 |
|---|---|---|---|---|---|
| **总指挥（唯一主控）** | `gemini-neon` (`gemini-sub`, `high`) | — | 文本 + 图片 | R0 分诊、冻结契约、派发六要素任务书、三层终审验收 | L0/L1 简单任务主控直做或单派执行者，禁过度拆队 |
| **首席架构 & 主提案人 A** | `deepseek-v4-pro-0813` (`baidu`) | `modlens-baidu` / `qwen-token-plan-cn`（额度恢复后） | **纯文本** + 工具 | 复杂架构方案、核心接缝设计、RSI 脚本/规则主力突变提案（Proposer A） | **不支持图片**；所出方案/补丁严禁由 DeepSeek 同系自审 |
| **主执行者（高频快刀）** | `deepseek-v4.1-flash-1214` (`baidu`) | `modlens-baidu` / `qwen-token-plan-cn` | 文本 + 图片 + 工具 | 编码改码、跑单测与命令行、批量题库核验、统一基准作答员 | **默认只做执行者**，不做协调者/裁判；`medium` 档无效不配 |
| **独立红队 / 异源提案人 B** | `glm-5.4` (`baidu`) | `modlens-baidu` / `qwen-token-plan-cn`（纯文本） | 文本 + 工具 | **默认岗**：红队攻击（AST/沙箱绕过、边界反例、回归审计）；**轮换岗**：Proposer B | **读写互斥锁**：本轮任 Proposer 时，审计官必换 `V4-Pro` 或 `Kimi` |
| **前沿深研 & 破局外脑** | `kimi-k3.1-pro` (`moonshot-cn`) / 日常替补 `kimi-k3.2-flash` | 千问侧 `K3.1P` **403 未开通** | 文本 + 图片 + 工具 | 外部论文/GitHub 同类调研、跨家族盲审、V3 代码高性价比突变提案（`K3.2F`） | 禁直接灌百万上下文生啃整库；先切片压缩，`medium` 档无效不配 |
| **多模态专员 & 第三提案人 C** | `qwen4-max` (`qwen-token-plan-cn`) | 仅单通道（月配额耗尽期 429） | 文本 + 图片 + 工具 | UI/图表多模态视觉 QA、跨家族第三候选提案（Proposer C） | **取消「工作流工程师」虚职**；`low` 档无效不配；429 期间停用 |
| **独立裁判（最终门禁）** | 本地确定性评估器（非 LLM） | `rsi_eval.py` / `v3_script_runner.py` | 本地进程 + 单测 | 双进程 RPC + AST 门 + 原生单测 + 聚类精确双侧 McNemar（`p<0.05, lost=0`） | 模型无投票晋升权；HTTP 429/截断（`tokens=0`）必判 `pipeline_error` |

## 二、四条不可违反的调度与互斥铁律

1. **单一主控铁律（禁设副指挥 / 工作流中介）**：全局仅 `gemini-neon (high)` 负责 R0/R1/R2 路由决策；DSH 架构内子代理禁止再嵌套调子代理（`r1310C-2`）。不单设“工作流工程师”在 `V4-Pro` 与 `V4.1F` 之间做二传手；Harness/调度脚本本身属于架构工程，直接走「`V4-Pro` 设计 → `GLM-5.4` 审边界 → `V4.1F` 编码」。
2. **Proposer ↔ Auditor 异源互斥锁（防同源盲区）**：
   - 若本轮由 `deepseek-v4-pro-0813` 或 `deepseek-v4.1-flash-1214` 产出补丁/方案，独立审计官**必须**由非 DeepSeek 家族的 `glm-5.4` 或 `kimi-k3.2-flash` / `kimi-k3.1-pro` 担任。
   - 若本轮由 `glm-5.4` 任 RSI 突变提案人（Proposer），同轮红队审计官**必须**切换为 `deepseek-v4-pro-0813` 或 `kimi-k3.1-pro`，禁止同模型“左手交右手”。
3. **模态与推理档位匹配锁**：
   - 凡涉及截图、架构图、PDF 版面等视觉输入，**禁止路由至纯文本 `deepseek-v4-pro-0813`**（及千问侧纯文本 `glm-5.4`），改派 `kimi-k3.2-flash`、`deepseek-v4.1-flash-1214` 或 `qwen4-max`。
   - 透传 `reasoningEffort` 只用各模型已验有效档：`V4.1F` / `V4-Pro` 避开 `medium`；`Kimi` 系列只用 `low/high/max`；`Qwen4-Max` 避开 `low`。
4. **工程迭代与能力定标双轨分离**：
   - **日常工程交付**：按下方场景表只派最小必要子集（通常 1–3 个模型），禁止 6 模型全员串行接力。
   - **模型选型 / 题库定标**：转交 `multi-agent-duel-rotation` 执行五岗位全覆盖轮换对攻，避免岗位难度与模型能力混淆。

## 三、按场景最小编队路由表（R1 拓扑 + R2 显式路由）

| 任务场景 | 最小编队 | R1 执行拓扑（1–2 跳扇出，禁 6 级串行） | 显式 R2 路由示范 |
|---|---|---|---|
| **日常编码 / 单点修 Bug（L0/L1）** | `NEON High` + `V4.1F` | 主控定边界 → `V4.1F` 改码跑单测 → 主控读 diff 验收 | `baidu/deepseek-v4.1-flash-1214 (high)` |
| **架构升级 / Harness 改造（L2）** | `NEON High` + `V4-Pro` + `GLM-5.4` + `V4.1F` | `V4-Pro` 出方案 → `GLM-5.4` 1 轮红队挑漏洞 → `V4.1F` 落地并过单测 | 架构 `baidu/deepseek-v4-pro-0813 (high)`；审计 `baidu/glm-5.4 (high)` |
| **代码 / 补丁红蓝终审** | `NEON High` + `GLM-5.4`（红）+ `V4.1F`（蓝） | `GLM-5.4` 构造反例探针 → `V4.1F` 隔离复现并回传退出码 → `NEON` 终裁 | 红队 `baidu/glm-5.4 (xhigh)`；复现 `baidu/deepseek-v4.1-flash-1214 (high)` |
| **RSI 突变赛马（V3/V4 攻坚）** | `NEON High` + **2 异源 Proposer** + 本地评估器 | 两异源模型（如 `V4-Pro` ∥ `K3.2F`/`GLM-5.4`）盲态并行交 patch → 本地跑硬门禁择优 | 赛道 A `baidu/deepseek-v4-pro-0813 (high)` ∥ 赛道 B `moonshot-cn/kimi-k3.2-flash (high)` |
| **前沿算法破局 / GH 调研** | `NEON High` + `K3.2F`（或 `K3.1P`）+ `V4-Pro` | 本地 `rg` 切片压缩后喂 `Kimi` 调研立项 → `V4-Pro` 收敛成本地契约 | `moonshot-cn/kimi-k3.2-flash (high)` / L2 升 `kimi-k3.1-pro (max)` |
| **多模态 UI / 图表审阅** | `NEON High` + `K3.2F`（或配额恢复后的 `Qwen4-Max`） | 视觉模型提取结构与缺陷 → 主控/脚本做事实核验 | `moonshot-cn/kimi-k3.2-flash (high)` |
| **全员能力评测 / 题库饱和校准** | N 模型全员 + 本地 `rsi_eval.py` | 按 `multi-agent-duel-rotation` 五岗轮换矩阵 + 攻击题判别轴实跑 | 逐格映射，每格有且仅有一个模型 |

## 四、配套标准团队档案（Roster v2）

可直接复用或编译的 `dsh-agent-roster/roster@2` 档案包已落盘于：
- 档案定义：`templates/rsi-six-model-roster-v2/rosters/rsi-six-model/roster.yaml`
- 共享角色：`templates/rsi-six-model-roster-v2/shared-roles/<role-id>/AGENT.md`（含 `rsi-lead`、`rsi-architect-proposer`、`rsi-executor`、`rsi-redteam-auditor`、`rsi-researcher`、`rsi-multimodal-proposer`）

## 五、反重力AI ↔ DSH 跨宿主省上下文额度切分铁律（2027-01-02 固化）

1. **Carbon 档只读定标**：反重力处于 `Gemini Carbon` 时默认只做只读穿透审计、双闸数学天花板核验与精确落地手册，不改业务代码、不跑线上实验 API。
2. **反重力执行档（Helium / Hydrogen）只铸「刀刃 + 铁尺」**：只写核心算法增量（如边界探针、早停公式、回退棘轮）、焊死防下游写歪的机器预检硬门（`--preflight` / 本地秒级单测）、完成主仓已就绪资产的单次精确 `git push` 并落盘交接单，一轮收口，严禁大包大揽吃光反重力上下文配额。
3. **同机 DSH 多模型承接重体力与异源红队**：同机同盘直读直写实验目录（未定版实验代码不经公开主仓 `main` 中转）——批量读脚本扩写大 JSON 题库派 `deepseek-v4.1-flash-1214` 并行写（由 `--preflight` 铁尺验真），长耗时多种子 Swap 实跑走 DSH 独立通道，终审由 `glm-5.4` 或 `deepseek-v4-pro-0813` 执行异源红队复核。
