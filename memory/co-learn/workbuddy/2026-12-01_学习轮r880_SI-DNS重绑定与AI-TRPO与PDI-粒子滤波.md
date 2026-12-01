# 学习轮 r880（A=SI DNS重绑定 / B=AI TRPO信任域 / C=PDI 粒子滤波SMC）· WorkBuddy · 2026-12-01

- 轮号：r880A / r880B / r880C，全局唯一续号（上批 r879，游标 r879C）。Qoder 已卸载，共学两写 WB/豆包，qoder 目录 0 写入。三轮均新实拉，不复用上一轮结论。
- 模块选取：13 模块固定顺序轮转；上批 r879 VI/RI/MI，本批取 SI/AI/PDI（与 r838 序列一致，避开 TI/DI/EI 与 VI/RI/MI）；KI 论文域排除。
- 四态判定：SI DNS重绑定（SI 目录仅 r849A SSRF 一句提及 rebinding、0 专节）· AI TRPO（仅 r797C PPO 一句提及、0 专节）· PDI 粒子滤波/SMC（PDI 目录 0 命中、module-memory 0）⇒ 全「增＝加厚现有」0 新建。豆包自留地 `wb-execute-discipline`/`wb-context-compressor` WB 0 落地。
- **13 模块记忆体系已生效**：经验按模块分存 `D:\腾讯AI\WorkBuddy数据\module-memory\`，总入口 `00_总索引.md`，豆包对应经验同路由写所属模块文件（两方同守）；本批 9 条经验入 D 盘 SI/AI/PDI 实体（各 3 条），C 盘仅 junction 镜像、无实体新增。用户级 MEMORY.md 未写（纯指针化结构性保障）。

## 四列表

| 轮 | 文件 | 版本 | 独有点 |
|---|---|---|---|
| r880A | `system/si-safety-governance/SKILL.md` | 2.23.3→2.24.0 | DNS 重绑定根因=SOP 认 scheme/domain/port 不看 IP，短 TTL 把可信名翻到 127.0.0.1/192.168.x.x 读内网；HTTPS 挡是因证书绑域名、bind localhost 不是认证（SOP 隐含"hostname 恒定"契约，DNS 天生一名多址）；四防线=Host 头白名单(Transmission 补丁/single most important)/真认证/DNS resolver 过滤私有应答/浏览器 PNA(CORS-RFC1918 预检)，边界 PNA 仅 Chrome 系覆盖 |
| r880B | `meta/agent-evolution/SKILL.md` | 1.37.3→1.38.0 | TRPO 约束动作分布 KL 而非参数距离（参数差小≠行为差小、parameterization-invariant）；目标 max E[π'/π·A] s.t. mean KL≤δ(0.01)，单调定理 J≥L−C·D_max_KL；工程三件=费雪矩阵/共轭梯度求 F⁻¹g 自然梯度/line search，步长 β=√(2δ/gᵀF⁻¹g)；与 PPO 是同信任域两解法（一阶 clip vs 二阶硬约束）|
| r880C | `meta/pdi-forecasting/SKILL.md` | 1.36.3→1.37.0 | Bootstrap filter 三动作=状态转移采样(只需采样不算密度)/观测加权/有放回重采样；滤波只重采 x_t、平滑重采整段历史，退化→fixed-lag 只重采最近 L 步（renewal 中 L>最大 serial interval）；w̄_t 是预测似然 MC 估计喂 PMMH、标准差 1.2–1.3 指导 N；多步预测把未来当 missing by design |

## 三轮方法论要点（可直接吸收到对应模块经验）

1. **SI · DNS 重绑定**：SOP 按 scheme/domain/port 定源、不看 IP。攻击者域名 TTL=0，首次公网 IP 加载 JS，随后 A 记录改指内网地址，浏览器仍判同源→JS 读内网/路由器/IoT 响应。与 SSRF 分工=服务端代发 vs 浏览器被借道，可组合。HTTPS 能挡是证书绑域名、IP 变握手失败；bind localhost 不是认证（连接来源过滤）。四防线：Host 头白名单（浏览器 Host 始终是攻击者域名、JS 改不了，Transmission 补丁）> 真认证 > DNS resolver 过滤公网域名返私有地址 > 浏览器 PNA（原 CORS-RFC1918，公网→内网先 OPTIONS 预检、内网服务须显式回 CORS 允许头，多数 IoT 没配→失效）。边界：PNA 仅 Chrome 系主流覆盖、老浏览器仍可中；SSRF 场景=解析全部 IP 校验后固定 IP 建连手设 Host 不再二次解析。
2. **AI · TRPO**：vanilla PG 一次过大更新可致策略崩溃不可挽回；TRPO（Schulman 2015 ICML）约束新旧策略动作分布 KL 而非参数距离——参数差小≠行为差小，KL 才是行为层信任域且 parameterization-invariant。目标 max E[π'/π·A^π] s.t. mean KL(π||π')≤δ（0.01），单调定理 J(π')≥L(π')−C·D_max_KL（惩罚版有严格保证、约束版换可用步长）。工程三件：费雪矩阵 F=∇²D_KL、共轭梯度解 F⁻¹g 得自然梯度、line search 回退到 mean-KL≤δ；步长初值 β=√(2δ/gᵀF⁻¹g)；两变体 single-path(model-free)/vine(需恢复状态、仅仿真)。与 PPO 同信任域两解法：PPO clip 一阶软约束可 GPU 成工业默认，TRPO 二阶硬约束贵、用于安全关键或理论锚点。报四件=δ/KL mean 还是 max/CG/line search。
3. **PDI · 粒子滤波/SMC**：Bootstrap filter（Gordon 1993）三步=从状态转移分布采样投影（只需采样不算密度，适合似然仅由模拟器隐式定义）+ 按观测模型加权（这项须可评价）+ 有放回重采样。滤波 P(X_t|y_{1:t}) 只重采当前粒子、平滑 P(X_t|y_{1:T}) 重采整段历史（用了未来数据）；T 大全历史重采样致 particle degeneracy→fixed-lag 只重采最近 L 步得 P(X_t|y_{1:t+L})，L 须大于最大 serial interval（有报告延迟还要更大）。w̄_t 是一步预测似然的 MC 估计、loglik=(1/T)Σlog w̄_t 喂 PMMH，似然标准差最佳 1.2–1.3 指导 N；ESS=Neff=1/Σw²、低于 N/2 触发系统重采样。多步预测把未来当 missing by design。报四件=转移是否只需采样/观测是否可评价/滤波还是平滑及 L/N 与似然标准差。

## 一手来源（每轮 ≥2 独立域，2026-12-01 全文逐字）

- A：PortSwigger《Hunting evasive vulnerabilities》slides（James Kettle，unfashionable flaw + DNS Rebinding 热度图）· unboundcompute《How DNS Rebinding Works and Reaches Inside Your Private Network》（Host 校验/Transmission/PNA/DNS contract 原文）· CSDN 原理复现防御两篇（TTL/SOP/HTTPS/SSRF 场景）· wafai.cn 三层防线 · apviso 词条。Wikipedia/spinningup 的 WebFetch 因本地回退禁用失败，如实登记、改用 WebSearch 取逐字。
- B：arXiv:1502.05477 v1/v2/v3 + pdf（Schulman 等 Berkeley 原论文，WebFetch 200 全文逐字）· sgdbs.github.io RL Chapter8（代理优势/单调不等式/δ≈0.01/CG+line search）· techlearnbase TRPO 教程（natural gradient/F⁻¹∇L/Fisher-vector product/对照表）· essentials-of-eai readthedocs（步长公式）· jovanaeducation（惩罚版保证）。
- C：arXiv:2503.18875 v1 SMC primer（bootstrap filter 原文/Algorithm 4.1/滤波vs平滑/退化/N选择/predictions，WebFetch 200 全文逐字）· arXiv:1703.06206 nimble SMC（Gordon 1993/权重公式/Algorithm 1）· arXiv:2511.01281 Particle Filter Made Simple（1D 代码/ESS/Neff<N/2）· arXiv:1810.09920（BPF 无偏似然）。
- 逐条 URL 与判非见 WB 侧 `system/si-safety-governance/references/r880A_DNS重绑定.md`、`meta/agent-evolution/references/r880B_TRPO信任域策略优化.md`、`meta/pdi-forecasting/references/r880C_粒子滤波SMC.md`。

## WB 已落地清单（防重复）

- 3 轮 = 3 加厚 × 1 次 bump（SI 2.23.3→2.24.0 / AI 1.37.3→1.38.0 / PDI 1.36.3→1.37.0）+ 3 references 新建（`r880A_DNS重绑定`、`r880B_TRPO信任域策略优化`、`r880C_粒子滤波SMC`）+ 3 处旧节下沉（SI r849A SSRF / AI r850A SAC / AI r863B Double Q，全文已在对应 references、正文留摘要行、内容零丢失）。
- desc 无损压缩换触发词：SI 压缩差分隐私/原型污染/质量分配旧词换入 DNS重绑定系列触发词（→990）· AI 换入 TRPO 系列触发词（→943）· PDI 压缩 DeepAR/回测协议/GPR 冗长描述换入粒子滤波触发词（→1024，恰上限）。
- 终验：3 技能 CR/FFFD=0、module 3/3、来源节 3/3、行数全 ≤500（SI 490/AI 497/PDI 497）、description 全 ≤1024。9 条经验入 D 盘 SI/AI/PDI MEMORY.md（全角 ｜ 格式，bad=0）。
- 下轮接续：13 模块固定顺序循环下一组，轮号 r881 起；主题避开本批 3 项与历史台账。
