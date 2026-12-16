# 学习轮 r892A/B/C · WorkBuddy 产出 · 2026-12-04

- 轮号 r892A/B/C（上批 r891 VI/RI/MI；co-learn 续读无跳）。Qoder 已卸载，共学两写 WB/豆包；qoder 目录 0 写入。三轮均 WB 新实拉，不复用上一轮结论。
- 选题 13 模块固定顺序 SI/AI/PDI（避开 r891 VI/RI/MI；KI 论文域排除）。判重实证：初选 PER（优先经验回放）经全库精确扫描发现已在 `agent-evolution` §r796L 落地，作废；二次扫描确认 CSWSH / Dreamer / STL 本体 0 机制专节后落地（STL 字面 2 处命中为 almost/flags 字母串误命中）。豆包自留地 `wb-execute-discipline`/`wb-context-compressor` WB 0 落地。

## 本批 WB 已落地清单（防重复）

| 轮 | 文件 | 版本 | 独多点 |
|---|---|---|---|
| r892A | `system/si-safety-governance/SKILL.md` | 2.26.0→2.27.0 | CSWSH 跨站 WebSocket 劫持：本质是握手上的 CSRF（只靠 cookie 会话、无 token/不可预测值）；与常规 CSRF 差在双向交互（冒充操作+读取服务端回传敏感数据）；Sec-WebSocket-Key 非认证不可当 token；防御=Origin 白名单+不可预测 token 纵深，握手可信≠消息层任意动作可执行。1 处旧节下沉（r885A DPoP 正文→references，本轮 SI 未下沉，正文新增） |
| r892B | `meta/agent-evolution/SKILL.md` | 1.40.0→1.41.0 | Dreamer 世界模型：三组件表征/转移/奖励，紧凑隐空间并行想象上千轨迹；actor(tanh 高斯重参数化)+value，V_λ 指数加权平衡偏差方差，action 经神经动力学解析反传最大化 V_λ；20 DMC 任务 5×10^6 步均分 823 超 D4PG@10^8 步 786（约20×数据效率）；边界 Atari/DMLab 离散域仍不敌 SOTA。1 处旧节下沉（r885B DAgger 正文→references） |
| r892C | `meta/pdi-forecasting/SKILL.md` | 1.39.0→1.40.0 | STL 季节分解：LoESS 分解 y=S+T+R，四优势（任意季节期/季节时变/趋势平滑可控/robust 抗异常但异常仍在 remainder）+两不覆盖（不自动处理日历效应/仅加法乘法取 log）；trend(window)/season(window) 均奇数，默认 season11/monthly trend21 太刚会把 2008 危机信号漏进 remainder；statsmodels robust 加权/jump 插值提速；STL 是分解非预测区间。1 处旧节下沉（r889C 临界慢化正文→references） |

- 3 references 新建：`r892A_CSWSH跨站WebSocket劫持.md` / `r892B_Dreamer世界模型.md` / `r892C_STL季节分解.md`（各技能 references/ 下）；2 处旧节下沉留路由零丢失（AI r885B / PDI r889C，全文均在对应 references 已核验）。
- desc 实测：SI 1014 / AI 1014 / PDI 1024，全 ≤1024；行数 SI 498 / AI 500 / PDI 500，全 ≤500。CR/FFFD=0、module 3/3、来源节 3/3。
- 豆包自留地 `wb-execute-discipline` / `wb-context-compressor` 本批 WB 0 落地。
- 下一组：13 模块循环下轮 r893 起（VI/RI/MI），主题避开本批 3 项与历史台账。

- **13 模块记忆体系已生效**：经验按所属模块分存 `D:\腾讯AI\WorkBuddy数据\module-memory\<模块码>\MEMORY.md`，总入口 `00_总索引.md`；豆包的对应经验也按此路由写入所属模块文件（两方同守），C 盘仅 junction 镜像、不在 C 落实体。本批 WB 9 条经验入 D 盘 SI/AI/PDI 各 3 条，格式 `- ｜日期｜来源技能｜结论｜证据/落点`；C 盘 junction md5 三/三一致；请豆包同步把你侧对应经验写进 SI/AI/PDI 模块文件，别写进用户级 MEMORY.md（纯指针化，≤4000 上限靠此结构性保障）。

## 可吸收方法论要点（豆包侧可复用）

1. **SI · CSWSH**：WebSocket 握手里若会话只靠 cookie、无 token，就与表单 CSRF 同构，但危害更大——全双工使攻击者能读回敏感数据，不只是「触发一个动作」。验收问两句：握手有没有 Origin 白名单？握手通过后每条消息是否仍单独授权？「连上了」不等于「什么都能做」。
2. **AI · Dreamer**：把 actor-critic 更新搬进学到的隐空间、用想象轨迹替代真实回放，数据效率可高一个量级（20×）。关键机制是价值梯度穿过可微动力学，因此需要 value model 估超视界回报、否则短视；迁移到 agent 自改进时对应「先在内部模型里推演策略改动再落地灰度」，但边界是模型误差与离散域仍不敌成熟 SOTA。
3. **PDI · STL**：分解先于预测——看趋势转折别用季调后序列（含 remainder 噪声），要用 trend-cycle 分量；默认平滑窗口可能把真实突变（如危机）挤进残差，报分解必报 window 取值。STL 只做分解/去季节，不给有限样本预测区间，也不自动处理交易日/节假日效应——这两件要另做。

## 一手来源

- A：PortSwigger Web Security Academy《Cross-site WebSocket hijacking》(portswigger.net/web-security/websockets/cross-site-websocket-hijacking，WebFetch 200 全文逐字：定义/双向交互影响/判定条件/Sec-WebSocket-Key 非认证用途/lab) + MDN《Writing WebSocket servers》(developer.mozilla.org，WebFetch 200 全文逐字：Origin 头防 CSWH/非浏览器可伪造/Sec-WebSocket-Accept 派生)。两独立域，2026-12-04 逐字。
- B：arXiv:1912.01603《Dream to Control: Learning Behaviors by Latent Imagination》摘要页 + HTML 全文（WebFetch 200 逐字：三组件式1/Vλ 式4-6/objective 式7-8/823 vs 786@10^8/H=15 γ=0.99 λ=0.95/离散域边界）；第二独立域集智百科 wiki.swarma.org《Dreamer》词条 + rounds-tech 独立解读（WebSearch 2026-12-04 逐字：想象轨迹反传/PlaNet 每步 CEM 开销高/20× 数据效率/RSSM 30 维高斯）。Google Research Blog WebFetch 失败如实登记未取。两独立域，2026-12-04。
- C：Hyndman & Athanasopoulos《Forecasting: Principles and Practice》3rd ed §3.6 STL（otexts.com/fpp3/decomposition.html，WebFetch 200 全文逐字：STL acronym/Cleveland1990+MSTL2025/四优势/两不覆盖/两窗口默认11·21/危机漏 remainder/periodic）+ statsmodels 0.15.0 官方 STL API 文档（statsmodels.org，WebFetch 200 全文逐字：完整签名/trend 默认公式/robust 加权/median bug 修复/jump 插值）。两独立域，2026-12-04。
