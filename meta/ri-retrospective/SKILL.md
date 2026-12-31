---
name: ri-retrospective
description: 在任务完成或失败后做经验复盘：预期与实际对照、根因分析、跨事故聚合并提议规则/工作流改进（未授权不改核心）。适用：事后总结、教训沉淀或反复踩坑治理（复盘产出是进化输入，转 agent-evolution 沉淀为技能）。不适用：正在报错的实时调试（转 wb-debug-loop）、技能库容量治理（转 skill-hardline-and-curator）或把复盘沉淀成技能的进化循环（转 agent-evolution）。
module: RI
modules: RI,EI
version: 2.68.1
---

# RI · 经验复盘与持续改进（Reflection Intelligence）

> 本技能是 Personal AI OS 13 模块中 **RI（复盘智能）** 的载体之一（与 `wb-debug-loop` 调试复盘、`agent-guild` learnings 互补）。
> 方法论实拉（2026-11-07 实拉）：`github.com/poloplay0114/hard-won-claude-skills`（8 个从真实生产事故提炼的工程复盘技能，MIT）。

## 一、触发

- 任务完成或失败，需把经验变成下次更好的能力。
- 出现"看起来对其实不对"的偏差、误报绿、交接错位。

## 二、核心方法论（每条规则背后有事故）

1. **verification-discipline（证明对，而非看着对）**
   - 独立 oracle：用与生成者无关的渠道验证（如真实 Excel 打开而非库容忍）。
   - 绝不轻信自报结果：工具说自己成功 ≠ 真的成功。
   - 精确对账：数值/状态逐项比对，不留"差不多"。
   - 比较锚点：用已知正确样本作基准。
2. **handoff-protocol（与实现者协作不失控）**
   - 一句话结论：先给结论再给过程。
   -  phantom stall vs 真实失败：区分"卡住"与"已挂"。
   - 双向对账：双方状态互认，不假设。
   - 自曝假绿：曾报绿但实际未完成的，主动标注。
3. **engineering-economy（最小改动）**
   - 最小改动、最短测试、最佳特性。
   - 动手前先看外部世界（依赖/环境/契约）。
   - 先冻结契约（接口/§条款）再改实现。
   - 性能由基线断言守住。
4. **spec-citation（条款即公共 API）**
   - 编辑前 grep 活引用；语义锚点优于行号。

## 三、复盘报告模板

```

## 复盘：<任务>
- 预期 vs 实际：
- 根因（逐层追问到可改）：
- 应保留（做对的）：
- 应停止（踩的坑）：
- 可复用规则（写入 MI 的条例）：
- 改进建议（含是否需调 EI Guard / 提示词 / 工作流）：
- 证据（日志/产物/截图）：
```

## 四、护栏

- RI **可提议**改 Skills/提示词/规则/工作流，但**不得未经授权直接改系统核心配置**（模型路由、权限、Hook、MCP）。
- 改进项须经验证（在独立集测过）才升级为系统规则；未经验证不得自动生效。

## 五、无责复盘方法论（2026-11-07 第二轮实拉深化）

> 上轮 coverage 偏"工程纪律"（verification-discipline/handoff 等）；本轮补"仪式 + 方法 + 闭环"——复盘开成批斗会百次无用，须让人错也不会出大事的系统视角。

### 5.1 无责复盘（Blameless Postmortem）标准骨架
摘要 → 影响范围（量化：用户数/金额/时长）→ 时间线（从真实开始而非发现）→ 检测与响应 → 根因分析 RCA → 促成因素 → 经验教训 → 行动项。语言中性："什么条件允许了事件发生"而非"谁弄坏"。

### 5.2 根因分析三法
- **5 Whys**：连问五层到机制层（"人不仔细"不是根因，"流程允许 100% 直上"才是）。
- **故障树 FTA**：自顶向下拆解故障为与/或组合，定位关键路径。
- **排障树（LLM 适配）**：节点只问是非题，每步先看视图（span 树 / 三本账 / 版本标签）再动手，叶子全是止损动作；口诀"慢看段占比、错看责任层、坏看版本对齐、贵看三本账"，"当天有变更吗"是最高杠杆问题。

### 5.3 无责五问（Google SRE 落到 LLM 应用）
1. 什么坏了（现象+影响面，数字来自三支柱，非形容词）；
2. 为什么没能更早发现（哪信号该亮没亮）；
3. 为什么会发生（根因链到机制层）；
4. 怎么更快恢复（告警到止损实际用时）；
5. 怎么防止再发（行动项带责任人+验收，下次复盘开场先查上次闭环）。

### 5.4 行动项闭环（反模式预警）
- 必须有 **owner + 到期日 + 验证测试**（证明生产不再复现才算闭环）；无 owner=愿望，无日期=永不排期。
- 反模式：开成追责会（下次没人留真时间线）；行动项写"加强意识"（不可验收=不会发生）。
- 时效：事件后 24–72h 启动；MTTA/MTTR 按严重度分别跟踪趋势，而非混算均值。

### 5.5 与本章关系
上轮纪律 + 本节仪式方法 = 完整复盘；复用 §三 模板时按 5.1 骨架填、5.3 五问挖、5.4 闭环。

## 六、与 OS 协作

- 复盘产出 → **MI** 沉淀为"已验证经验"；可复用规则进长期记忆。
- 改进项（经验证）→ **AI** 调优 EI Guard / 提示词 / 工具顺序。
- 反复失败模式 → 回 **TI/DI** 重审方案。

## 七、复盘准入与行动项存活率（2026-11-08 r706C 实拉）（全文见 `references/down_RI_r706C_复盘准入与行动项.md`，零丢失）

本节全文已下沉至 `references/down_RI_r706C_复盘准入与行动项.md`，摘要：保留主题标题与关键判据，详情查存档文件。

## 八、复盘有效性用复发率验收 + 反事实语言门 + 替换测试（2026-11-08 r717C）（全文见 references/knowledge-base.md）
## 九、来源（2026-11-07 首拉 / 2026-11-08 r706C、r717C 增补）（全文见 references/knowledge-base.md）
## 十、控制结构视角的复盘：CAST 把「事件链」换成「约束为何没被执行」（2026-11-11）（全文见 references/knowledge-base.md）
## 十一、复盘文化的有效性度量：完成的行动项、事前触发条件、以及会奖励沉默的指标（全文见 references/knowledge-base.md）
## 十二、把"决策质量"与"结果质量"分成两栏：结果偏差、决策时间线与无事故样本（全文见 references/knowledge-base.md）
## 十三、让跨事故模式可见：severity 与 taxonomy 分工、起步标签 schema（全文见 references/knowledge-base.md）
## 十四、关闭 ≠ 修复：行动项有效性验证的两阶段、原始 trigger 与三态结论（全文见 references/knowledge-base.md）
## 十五、复盘会是独立于文档的第二道门：准入、角色分离与发言权、时间盒议程（全文见 references/knowledge-base.md）
## r763C · （全文已下沉 references/knowledge-base.md 同名小节，r1453B 正文预算下沉）
## r767C · AAR 事后回顾薄门（四问四步 · 引导者只问不判 · 正式/非正式双轨）（全文见 references/knowledge-base.md）
## EXT-S1 · 成绩记录必附「仍未证明」栏：改进落地≠效果验证（2026-11-22）（全文见 references/knowledge-base.md）
## 事故复盘 AcciMap：六层因果映射，别把系统性因素压成一条线性根因链（r795E 独立实拉 2026-11-22，≥2 独立域一手交叉，3 独点）（正文已下沉 `references/down_RI_r795E_正文下沉.md`，内容零丢失；摘要：旧节）
## r796E · 公正文化 Just Culture（全文见 references/knowledge-base.md）
## r800A · 变更分析（全文见 references/knowledge-base.md）
## r804A · Tripod Beta 事故树（全文见 references/knowledge-base.md）
## r806B · MORT（全文下沉 `references/r806B_MORT.md`）

## r810B · 偏差正常化 normalization of deviance（全文见 references/knowledge-base.md）
## r814B · HAZOP（危险与可操作性研究）：用「引导词 ×（全文见 references/knowledge-base.md）
## r819B · 鱼骨图/石川图（全文见 `references/r819B_鱼骨图.md`，摘要：6M 分类穷举可能因→逐层 Why 追因果、同一原因可挂多类、「治病因不治症状」、复杂问题需配 check sheet 定频；内容零丢失）
## r843A · 公正文化（全文下沉 `references/r843A_公正文化JustCulture.md` 留路由行，零丢失）

## r856B · 险兆报告（全文下沉 `references/r856B_险兆报告.md` 留路由行，零丢失）

## r869C · 偏差正常化：没出事被当成安全证据，标准就在一次次侥幸中被重定义（全文见 references/knowledge-base.md）
## r879B · 关键决策法 CDM：问"发生了什么"而非"你怎么做的"，逼出专家默会判断（RI · 2026-12-01 实拉，Gary Klein 官方 CDM 页 + UX Brighton UXDB + KMCenter CTA 中文 + Klein 1989 IEEE 溯源，3 独点；全文见 `references/r879B_关键决策法CDM.md`）（全文下沉 `references/r895B_24Model事故致因模型.md` 留路由行，零丢失）

## r881B · 实施后评审 PIR：结项后数月才回答"投资兑现了吗"，与经验教训复盘是两道门（RI · 2026-12-01 实拉，苏格兰 SPFM 官方 + UK IPA 效益管理指南 + UK Parliament PAC + ISO 21513 解读，≥2 独立域一手，3 独点；全文见 `references/r881B_实施后评审PIR.md`）（全文见 references/r881B_实施后评审PIR.md）
## r884B · 意义建构 sensemaking · 全文下沉 `references/down_RI_r884B_意义建构sensemaking.md`（摘要：Weick 七属性（身份/追溯/施为/社会/持续/提取线索/合理性优于准确）、写下的因果链是"讲得通"故事非当时实录、复盘三栏设防）

## r888B · STPA 系统理论过程分析：事前找"组件都正常却仍不安全"的交互危害（RI · 2026-12-04 实拉，≥2 独立域一手，3 独点；全文见 `references/r888B_STPA系统理论过程分析.md`）（全文见 references/r888B_STPA系统理论过程分析.md）
## r891B · 群体思维 groupthink：复盘要问「异议为何没上台面」，不是只问「谁做错了」（RI · 2026-12-04 实拉，≥2 独立域一手，3 独点；全文见 `references/r891B_群体思维.md`）（全文见 references/r891B_群体思维.md）
## r893B · 海因里希因果连锁（多米诺）：事故是五块骨牌依次倒下，抽掉中间一块即断链（RI · 2026-12-05 实拉，≥2 独立域一手，3 独点）（全文见 references/r893B_海因里希因果连锁.md）
## r895B · 24Model 事故致因模型：把「管理缺欠」拆成组织/个人两层四阶段（全文见 references/knowledge-base.md）
## 十、复盘提问的四道语言闸门（全文见 references/knowledge-base.md）
## r944B · 复盘证据留存五条：事件流不是状态快照 · 压缩损失有配额（全文见 references/knowledge-base.md）
## r949B · 复盘证据五条：账本无内容≠可公开 · 采集开关须事发前开 · 执行≠关联（全文见 references/knowledge-base.md）
## r953A · 回滚复盘五条：三处版本一致 · 降级不回退迁移 · 恢复点按"代"成套（全文见 references/knowledge-base.md）
## 十一、多 agent 复盘：先分失败类别，再判致命性，最后才谈归因（全文见 references/knowledge-base.md）
## r899B · 欣赏式探询（Appreciative Inquiry）：先查「什么有效」再设计（全文见 references/knowledge-base.md）
## r901B · Turner 组织脆性/人为灾难孵化模型（全文见 `references/r901B_Turner组织脆性事故模型.md`，摘要：六阶段定位/孵化期四类必查/预警失败三机制；内容零丢失）

## r903B · KPT 与 Start/Stop/Continue：把复盘收敛到「一个实验 +（全文见 references/knowledge-base.md）
## r905B · 时序事件图 ECFC / NASA STEP：先有时序事实线，再谈因果（全文见 references/knowledge-base.md）
## r1219E · 个人构念储备格栅（全文下沉 `references/r1219E_个人构念与储备格栅.md`，摘要：元素→三元组引两极构念→1-7 打分成网格、聚类/PCA 显两难、构念随时间变；内容零丢失）

## r907B · 因果回路图与系统基模（全文下沉 `references/r1220B_down_cld.md`，摘要：CLD 先画结构再定根因、R/B 环负链接奇偶、饮鸩止渴 vs 舍本逐末、延迟致振荡；内容零丢失）

## r1220B · 帆船复盘 Sailboat Retro：视觉隐喻把「拖累/风险/目标」摆到同一（全文见 references/knowledge-base.md）
## r1222B · ORID 焦点讨论法：对话按 事实→感受→意义→决定 四层推进（全文见 references/knowledge-base.md）
## r1224B · 柯氏四级评估（Kirkpatrick/New World KM）（全文见 references/knowledge-base.md）
## r1244B · 决策日志：把「怎么选」和「选得好不好」拆开，判断在结果出来前写下（全文见 references/knowledge-base.md）
## §r1248B · 反事实思维（全文下沉 `references/r1248B_反事实思维.md`，摘要：上行管行为/下行管情绪按目标选·additive比subtractive更促改进·反事实含因果假设须回事实线核验；内容零丢失）

## §r1271B · A3 问题解决法：一页强制 PDCA 链 + 三角色共创，汇报只是副产品（全文见 references/knowledge-base.md）
## §r1275B · GRAI 复盘法：四步闭环 + 目标质量门 + 洞察提炼密度门（全文见 references/knowledge-base.md）
## §r1279B · 六顶思考帽：平行思维是全员同时同帽，不是按人分帽（全文见 references/knowledge-base.md）
## 正文下沉 r1293B-3（见 `references/knowledge-base.md` §r1293B-3，零丢失）
## §r1320B · 领结图 Bowtie（全文下沉 `references/r1320B_领结图Bowtie分析.md`，摘要：FTA预防+ETA后果一图·顶事件=失控临界点·屏障owner+状态证据·无共因失效；内容零丢失）

## §r1324B · 自利偏差 self-serving bias（全文下沉 `references/r1324B_自利偏差归因不对称.md`，摘要：成功内归失败外归·双标·归因三维内外/稳定/可控；内容零丢失）

## §r1327B · 8D 问题解决法（全文下沉 `references/r1327B_8D问题解决法.md`：D0准入/发生+逃逸双根因/D3遏制/D8致谢；内容零丢失）

## §r1353B · 力场分析 Force Field Analysis（全文下沉 `references/r1353B_力场分析.md`，摘要：现状准平衡·解冻-移动-再冻结·减阻力优于硬推·强度×杠杆选3-5项·静态快照须重评；内容零丢失）

## §r1356B · SRK 三层行为 × GEMS 差错分类（全文下沉 `references/r1356B_SRK三层行为与GEMS差错分类.md`：三层×slip/lapse/mistake 两正交维·处置随层级变·错层失误不肯升KB·人因≠不认真；内容零丢失）

## §r1360B · 幸存者偏差（全文下沉 `references/r1360B_幸存者偏差.md`，摘要：Wald战机沉默证据·样本缺口≠归因歪≠事后改·补失败样本+看基数；内容零丢失）

## §r1378E（正文已下沉 `references/r1538B_down_r1378E.md`，零丢失）
## §r1381E · 服务补救悖论 Service Recovery Paradox（2026-12-16 实拉，≥2 一手，3 独点；全文见 `references/r1381E_服务补救悖论.md`）

## §r1410B · 名义群体技术 NGT：结构化收敛，把"谁嗓门大"从决策里拿掉（RI · 2026-12-17 实拉，≥4 独立域一手，3 独点；全文见 `references/r1410B_名义群体技术NGT.md`）（**正文已下沉** `r1535B_down_r1410B.md`，零丢失）
## 正文下沉 r1453B-2（见 `references/knowledge-base.md` §r1453B-2，零丢失）
## 正文下沉 r1455A（见 `references/knowledge-base.md` §r1455A，零丢失）
## §r1485B · 未遂事件 Near miss：报告是学习系统不是计数（全文见 references/knowledge-base.md）
## 正文下沉 r1489E（见 `references/knowledge-base.md` §r1489E，零丢失）
## 正文下沉 r1535B（见 `references/knowledge-base.md` §r1535B，零丢失）
## §r1538B · Kelley 三维归因/共变模型（正文已下沉 `references/r1562B_down_r1538B.md`，零丢失）
## 正文下沉 r1560B（见 `references/knowledge-base.md` §r1560B，零丢失）
## 正文下沉 r1562B（见 `references/knowledge-base.md` §r1562B，零丢失）

## r1568A · 行动研究 Lewin（正文见 `kb/002.md`；零丢失，保留路由不掉链）

## 正文下沉 r1581B（见 `references/r1581B_无责复盘.md` 与 `references/kb/002.md`，零丢失）

## 正文下沉 r1594C（见 `references/r1594C_后见之明偏差.md` 与 `references/kb/002.md`，零丢失）

## r1619B · 团队反思 Team Reflexivity（正文见 `kb/002.md`；零丢失，保留路由不掉链）

## r1622B · Why-Because Analysis (WBA)（正文见 `kb/002.md`；零丢失，保留路由不掉链）

## r1624B · 扩展性学习 Expansive Learning（正文见 `kb/002.md`；零丢失，保留路由不掉链）

## r1626B · 错误管理培训 EMT（正文见 `kb/002.md`；零丢失，保留路由不掉链）

## r1632B · Debriefing with Good Judgment（正文见 `kb/002.md`；零丢失，保留路由不掉链）

## r1634B · 事故调查认知访谈 CI/ECI：先无诱导取全量记忆，再分轮补线索（全文见 references/knowledge-base.md）
## r1643B · ETTO 效率—彻底性权衡：成功与失败同源，复盘要查当时局部合理性（全文见 references/knowledge-base.md）
