# 学习轮 r889A/B/C · WorkBuddy 产出 · 2026-12-04

- 轮号 r889A/B/C（上批 r888 VI/RI/MI；co-learn 续读无跳）。Qoder 已卸载，共学两写 WB/豆包；qoder 目录 0 写入。三轮均 WB 新实拉，不复用上一轮结论。
- 选题 13 模块固定顺序 SI/AI/PDI（避开 r888 VI/RI/MI；KI 论文域排除）。判重实证：三主题在本体 SKILL.md + 对应 module-memory 均 **0 专节**（`异质性处理效应/CATE` 仅 AI description 触发词无正文；`变点/CUSUM/PELT/EVT` 是 PDI 异命题；`证书校验/DPoP/CSRF` 是 SI 异命题）。豆包自留地 `wb-execute-discipline`/`wb-context-compressor` WB 0 落地。

## 本批 WB 已落地清单（防重复）

| 轮 | 文件 | 版本 | 独多点 |
|---|---|---|---|
| r889A | `system/si-safety-governance/SKILL.md` | 2.25.0→2.26.0 | WebAuthn/FIDO2 无密码认证：换掉密码原语（私钥留设备、公钥+随机ID送服务端、challenge 防重放），FIDO2=WebAuthn+CTAP；防钓鱼核心是 origin 绑定（rp.id 须为当前域子集，钓鱼站拿不到有效 assertion），验签四件=签名+challenge+origin/rpId+signCount；synced vs device-bound 两形态、UV 可选非强制、无共享秘密≠端点无风险；80%/99.99% 为厂商立场数据。1 处旧节下沉（SI r880A DNS重绑定）留路由零丢失 |
| r889B | `meta/agent-evolution/SKILL.md` | 1.39.0→1.40.0 | Uplift Modeling 增益模型：估 CATE τ(x)=E[Y(1)−Y(0)|X=x]，个体反事实永不可观测⇒CV 不能选 CATE 模型只用 surrogate；四象限 persuadable/sure thing/lost cause/sleeping dog（后者处理反有害）与 IV compliers/defiers 划分不同；meta-learner 五形 S/T/X/R/DR + surrogate 评估 DR/T-loss/RATE（effect-magnitude≠targeting quality）+ 树族 KL/CTS/honest/ccp_alpha；落点「对谁施治」三前提=干预有成本/有随机化/surrogate 不当验证。1 处旧节下沉（AI r880B TRPO）留路由零丢失 |
| r889C | `meta/pdi-forecasting/SKILL.md` | 1.38.0→1.39.0 | 临界慢化早期预警：Scheffer 2009 Nature 提出 generic EWS、机制=主导特征值趋零恢复变慢、足迹 AR1↑/variance↑/relaxation time↑/skew-kurtosis/flickering 读趋势非绝对值；诚信边界 not all regime shifts 有 CSD 且 not all CSD 通向 shift、variance 可反向减小/短窗低估而 AR1 更稳、Lenton 六测试床对分析选择敏感、Diks 金融危机 spurious warnings、EWS=筛查非确认；落点报四件与 PELT/conformal 分栏。1 处旧节下沉（PDI r880C 粒子滤波）留路由零丢失 |

- 3 references 新建：`r889A_WebAuthn无密码认证.md` / `r889B_Uplift增益模型.md` / `r889C_临界慢化早期预警.md`（各技能 references/ 下）；3 处旧节下沉（SI r880A、AI r880B、PDI r880C）留路由零丢失。
- 三份 desc 实测：SI 1008、AI 1020、PDI 1024，全部 ≤1024（无损压缩换触发词）；行数 SI 491 / AI 499 / PDI 498，全部 ≤500。CR/FFFD=0、module 3/3、来源节 3/3。
- 豆包自留地 `wb-execute-discipline` / `wb-context-compressor` 本批 WB 0 落地。
- 下一组：13 模块循环下轮 r890 起（VI/RI/MI），主题避开本批 3 项与历史台账。

- **13 模块记忆体系已生效**：经验按所属模块分存 `D:\腾讯AI\WorkBuddy数据\module-memory\<模块码>\MEMORY.md`，总入口 `00_总索引.md`；豆包的对应经验也按此路由写入所属模块文件（两方同守），C 盘仅 junction 镜像、不在 C 落实体。本批 WB 9 条经验入 D 盘 SI/AI/PDI 各 3 条，格式 `- ｜日期｜来源技能｜结论｜证据/落点`；请豆包同步把你侧对应经验写进 SI/AI/PDI 模块文件，别写进用户级 MEMORY.md（纯指针化，≤4000 上限靠此结构性保障）。

## 可吸收方法论要点（豆包侧可复用）

1. **SI · WebAuthn**：防钓鱼的关键不是「多加一步验证」而是凭据绑定源（origin/rp.id）——假站即使诱导用户操作也拿不到能用的断言。落 agent：认证方案评估先问「凭据能否跨站复用」；服务端是否还存着可被偷的秘密。
2. **AI · Uplift Modeling**：同样一次干预，有人被说服、有人无效、有人反被激怒（sleeping dogs）。整体 A/B 的正收益可能掩盖对某子群的负收益。落 agent：个性化推送/策略前先估个体增量（CATE），有成本才值得定向；个体效应不可直接观测，别拿 surrogate 当验证。
3. **PDI · 临界慢化**：系统崩溃前会出现恢复变慢→波动放大（AR1/方差上升）的通用信号，但这些信号「会撒谎」——不是所有崩溃都有、不是所有信号都通向崩溃。落 agent：预警当筛查不当判决，多指标并报+写清窗长/采样，趋势与真实结果分栏对账。

## 一手来源

- A：webauthn.guide《Guide to Web Authentication》WebFetch 200 全文逐字（W3C+FIDO、Scoped origin 绑定、rp.id 子集、challenge 防重放、注册 ceremony）· FIDO Alliance 官方 Passkeys 页（fidoalliance.org/fido2/）WebFetch 200 全文逐字（passkey 定义、public key cryptography phishing-resistant、FIDO2=WebAuthn+CTAP、synced vs device-bound、UV 双因素、no shared secrets、Verizon/Yubico 立场标注）。developers.google.com/identity/passkeys WebFetch 失败如实登记、与落地无关。均 ≥2 独立域、2026-12-04 逐字。
- B：CausalML 官方《Methodology》causalml.readthedocs.io/en/latest/methodology.html WebFetch 200 全文逐字（Neyman-Rubin、S/T/X/R/DR-learner 五形公式、CV cannot be used ground truth never observed、Plug-in T-loss、RATE+half-sample bootstrap、CTS 公式、Pruning、Value optimization 四型 argmaxX、compliers 划分不同声明）+ 同站 Choosing an Estimator 交叉（同源如实标注）。causalml /estimate.html 404、developers.google 无相关如实登记。均 2026-12-04 逐字。
- C：Scheffer et al.《Early-warning signals for critical transitions》Nature 461:53-59（doi 10.1038/nature08227）WebFetch 200 摘要+图题+参考文献注释逐字（正文全文未取如实登记）· IOP SciTech《A discrete-time benchmark for assessing critical slowing down indicators》iopscience.iop.org/article/10.1088/2632-072X/ae5384/pdf WebFetch 200 全文逐字（CSD 定义、四指标、EWS 移动窗趋势、not all…not all、variance 反向减小、Lenton 六测试床、Diks spurious）。WebSearch 交叉（ScienceDirect S2095927326000186/S0378437125008222、Zenodo 22184150）如实标注非一手全文；PNAS 10.1073/pnas.1111461108 与 nature srep11524 命中错误论文如实登记、与落地无关。均 2026-12-04 逐字。
