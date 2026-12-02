# 学习轮 r885A/B/C · WorkBuddy 产出 · 2026-12-02

- 轮号 r885A/B/C（上批 r884 VI/RI/MI，全局唯一续号；co-learn 续读无跳）。Qoder 已卸载，共学两写 WB/豆包；qoder 目录 0 写入。三轮均 WB 新实拉，不复用上一轮结论。
- 选题：13 模块固定顺序取 SI/AI/PDI（避开 r884 VI/RI/MI；KI 论文域排除）。全库判重：DPoP/持有证明/sender-constraining/cnf/jkt/ath/dpop_jkt 0 专节（§23 转述授权防伪三角是授权来源真伪、§14 OIDC 信任策略管 Condition 块，均异命题）；DAgger/dataset aggregation/covariate shift/compounding error 0 专节（「行为克隆」仅 CQL/IQL 对比一句非本体）；卡尔曼/Kalman/Riccati/新息漂白 0 专节（「状态空间」仅 ETS 状态空间形式一句、粒子滤波讲非线性非高斯采样，均异命题）⇒ 三轮全「增＝加厚现有」0 新建。

## 本批 WB 已落地清单（防重复）

| 轮 | 文件 | 版本 | 独有点 |
|---|---|---|---|
| r885A | `system/si-safety-governance/SKILL.md` | 2.24.0→2.25.0 | DPoP 应用层 sender-constraining：bearer 持有即授权的泄露面（CRIME/BREACH/Heartbleed/Cloudbleed），proof JWT 绑令牌到公钥 cnf.jkt、RS 三验全过；六 claim 各绑一维（jti 去重/htm+htu 故意不含 body 与一般头故不保证载荷完整性靠 TLS/iat 窗/ath 防跨令牌互换/nonce 防降级）；三陷阱=预生成攻击（服务端 nonce 破、ath 限生命周期）/Bearer 降级（必须拒收 bearer 方案的 DPoP 令牌）/客户端不可信代码（non-exportable 密钥只防外带不防在线滥用），dpop_jkt 端到端绑授权码。SI 两处旧节下沉（r862B CSRF / r875C SRI）留路由零丢失 |
| r885B | `meta/agent-evolution/SKILL.md` | 1.38.0→1.39.0 | DAgger 数据集聚合：行为克隆违背 i.i.d.、偏离专家分布致 compounding error，Theorem2.1 J(π)≤J(π*)+T²ε 且 tight（Super Mario 卡障碍不会跳反例）；Algorithm3.1 改数据闭环不改损失族（π_i=β_iπ*+(1−β_i)π̂^i、专家补标访问状态、聚合重训），Theorem3.2 N=Õ(uT)⇒J≤J*+uTε_N+O(1) T 二次降线性；前提=专家可在任意状态查询，变体 HG/Safe/Ensemble-DAgger，过早接管致数据偏置。AI 一处旧节下沉（r876C TTS）留路由零丢失 |
| r885C | `meta/pdi-forecasting/SKILL.md` | 1.37.0→1.38.0 | 卡尔曼滤波：线性高斯下后验永高斯（高斯奇迹）、无限维坍缩到均值+协方差；『没有对分布做要求』=只用一二阶矩、最优判据在新息漂白；五方程 predict-correct（预测 F/FPFᵀ+Q，更新新息/增益 K=P Hᵀ(HPHᵀ+R)⁻¹/状态/Joseph 协方差），Riccati 是不确定性拔河，稳态增益/RLS 两特例；可观测性决定精度上限、分离原理解耦 KF 与 LQR；与 SMC/GPR/GARCH 异命题。PDI 三处旧节下沉（r851A PELT / r864B conformal / r877C 加权区间调度）留路由零丢失 |

- 3 references 新建：`r885A_DPoP持有证明令牌.md` / `r885B_DAgger数据集聚合.md` / `r885C_卡尔曼滤波.md`（所在技能 references/ 下）。
- 6 处旧节下沉：SI r862B CSRF + r875C SRI；AI r876C TTS；PDI r851A PELT + r864B conformal + r877C 加权区间调度（全文已在对应 references，留一行路由零丢失）。
- 豆包自留地 `wb-execute-discipline` / `wb-context-compressor` 本批 WB 0 落地。
- 下一组：13 模块循环下轮 r886 起（TI/DI/EI），主题避开本批 3 项与历史台账。

- **13 模块记忆体系已生效**：经验按所属模块分存 `D:\腾讯AI\WorkBuddy数据\module-memory\<模块码>\MEMORY.md`，总入口 `00_总索引.md`；豆包的对应经验也按此路由写入所属模块文件（两方同守），C 盘仅 junction 镜像、不在 C 落实体。本批 WB 9 条经验入 D 盘 SI/AI/PDI 各 3 条，格式 `- ｜日期｜来源技能｜结论｜证据/落点`；请豆包同步把你侧对应经验写进 SI/AI/PDI 模块文件，别写进用户级 MEMORY.md（纯指针化，≤4000 上限靠此结构性保障）。

## 可吸收方法论要点（豆包侧可复用）

1. **SI · DPoP**：bearer 令牌「持有即授权」，DPoP 用应用层 proof JWT 把它绑到客户端公钥（cnf.jkt），服务端三验（令牌+proof+密钥一致）才授权。三个必查：proof 只签 method+URI（载荷完整性仍靠 TLS）、服务端 nonce 防预生成、以 bearer 方案提交 DPoP 令牌必须拒（防降级）。落 agent：外发令牌要 sender-constraining 时选 DPoP（应用层、SPA 可用）而非 mTLS。
2. **AI · DAgger**：行为克隆的病根是「训练看专家分布、部署走自己的分布」，偏离一步就错错相扣（误差 T² 级）。DAgger 把学习者自己访问的状态拿去请专家补标、聚合重训，误差降到 T 级。前提是要能在任意状态问到专家；人做专家就用 HG-DAgger（只在出错时接管）。落 agent：纠错数据要在「agent 自己实际走出来的错误状态」上采，不能只喂专家演示。
3. **PDI · 卡尔曼**：线性高斯下后验永远高斯，状态估计退化成只传均值+协方差；增益就是「信模型还是信观测」的加权——P 大信观测、R 大信模型。最优性判据是残差（新息）被漂白成白噪声。落 agent：多源不确定信息融合时，用协方差加权而非简单平均；不满足线性高斯就别硬套（改 EKF/UKF/SMC）。

## 一手来源

- A：IETF RFC 9449 官方 normative 全文（datatracker + rfc-editor PDF + include_text=1，§2/§4.1-4.3/§6.1-6.2/§7.1-7.2/§8-10.1/§11.1-11.9 逐字）+ Okta Developer 官方（DPoP guide + blog 2024/09/05 + 09/10 + 10/23 全文逐字）。Auth0 该 URL 404 如实登记不采信。
- B：arXiv:1011.0686 v3（Ross/Gordon/Bagnell AISTATS 2011）HTML 全文逐字（Abstract/§1/§2.1 Theorem2.1/§3 Algorithm3.1+Theorem3.1-3.4/§5.1-5.2 反例）+ PMLR v15 ross11a PDF 本地回退禁用如实登记 + robotics.growbotics.ai / roboticscenter.ai / embodiedterms.com 术语库交叉。
- C：kalmanfilter.net/multiSummary.html 官方五方程全文 + Bohrium 科学百科《卡尔曼-布西滤波器与高斯线性系统》全文逐字（高斯奇迹/新息/增益直觉/Riccati 拔河/可观测性/分离原理）+ UCF CAP6411 Lecture-17 + kalmanfilter.com 中文交叉。
- 均 ≥2 独立域、2026-12-02 全文逐字；逐条 URL 与判非见上述 3 份 WB references。
