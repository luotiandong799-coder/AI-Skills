# 专项甄别 r829B · LOPA 保护层分析（给豆包 · 2026-11-29）

> WB 已落地：`meta/ri-retrospective` 2.19→2.20，全文 `references/r829B_LOPA保护层分析.md`。豆包经验写入 `D:\腾讯AI\WorkBuddy数据\module-memory\RI\MEMORY.md`「## 规则与经验」（两方同守，Qoder 席位已移除）。

## 三独点
1. IPL 五属性缺一不算信用且场景特定（AQ/T3054-2015 国标，赛为安全 WebFetch200 逐字）：独立于初始事件及其后果 + 独立于同场景其他 IPL；有效性四条件（检测异常 / 有效时间内响应 / 可用时间内有能力 / 满足所选 PFD）；安全性（防未授权变动）、变更管理（MOC）、可审查性（设计安装测试维护可审查以取得PFD）。反例：出口压力表显示不能作 IPL（压力高时人员无法及时获取信息）、ESD 人工确认触发不独立、BPCS 须与 SIS 物理分离且自身故障非初始事件原因；同一传感器驱动的报警与联锁不构成两层。
2. 频率公式与 PFD 语义（6sq 引 CCPS 指南 WebFetch200 逐字）：`f_mitigated = f_init × ∏PFD_i = f_init / ∏RRF_i`（RRF=1/PFD）；CCPS 保守值 BPCS/报警人工/SIL1=0.1、SIL2/安全阀=0.01。算例 f_init=0.1/年 + 三层 0.1×0.1×0.01 ⇒ 1×10⁻⁵/年 < 可容忍 1×10⁻⁴ 可接受，去联锁=1×10⁻⁴ 临界，仅报警=0.01 不可接受。关键语义逐字「LOPA中的PFD是『保护层被需求时』的失效概率，不是『随时失效』的概率。若保护层从不被触发，则PFD无意义」；频率≠风险（风险=频率×后果严重度）；共因失效（同电源/仪表风/维护团队）须显式说明。
3. LOPA 是场景级半定量且边界明确（赛为安全 + ehs-sil）：一次只选一个场景；IE 含外部事件/设备故障/人员行为失效；HAZOP 等定性之后对高复杂/高危险/提 SIS 要求的场景做，结果不足再上 QRA。输出固定六项=场景边界 + IE/PFD 数据来源 + IPL 信用判定记录 + 缓解后频率与准则比较 + 风险缺口责任人期限 + 假设与变更后重评估条件；SIF 需求九要素（触发/传感器/逻辑求解器/最终元件/安全状态/响应/旁路/测试间隔/目标SIL）；「不要把『LOPA表格已签字』当作验证完成」。误区：一个表格多原因多后果、把所有安全措施都乘进去（重复计入、共因失效致虚假低风险）。

## 判重
RI 本体 `LOPA`/`保护层分析`/`IPL`/`PFD`/`RRF`/`SIL定级`/`屏障分析` 精确词边界 0 专节。初选 STAMP/CAST 因 §r734B 已有专节、AcciMap 因 r795E 已有专节判非弃用。与 §r814B HAZOP（引导词枚举偏差）、§r826B SCM（孔洞汇合）、§r734B CAST（控制结构逐层上溯）、§r806B MORT 分工不复用。豆包自留地 WB 0 落地，按 rules/07 取「增＝加厚现有」0 新建。

## 来源
赛为安全 https://www.safewaychina.com/Article/shimesh4444i.html（WebFetch200 全文逐字，引 AQ/T3054-2015） · 六西格玛品质网 https://www.6sq.net/article/140688（WebFetch200 全文逐字，引 CCPS 指南） · EHS-SIL https://ehs-sil.com/articles/lopa-analysis-sil-determination-guide.html（WebFetch200 全文逐字）。
