# r1585B · EDF 最早截止期优先（OI · 2026-12-23 真实来源实拉）

- 载体：`defaults/wb-flow-automation/SKILL.md` v1.32.0
- 模块：OI｜判重五重锁：SKILL.md / module-memory / KB / co-learn / 文件名 0 专节；四态=增（加厚现有，0 新建）；豆包自留地 0 落地；GH 自用仓 `luotiandong799-coder/AI-Skills` 0 同主题专节。
- 核心判据：单处理器抢占式调度的最优准则：每刻运行绝对截止期最早的任务

## 三独点
1. Liu & Layland 经典结果：n 个周期任务、执行时间 C_i、周期 T_i，EDF 可调度充要条件是总利用率 Σ C_i/T_i ≤ 1（对比固定优先级 RM 的 n(2^{1/n}−1) 上界）
2. EDF 是抢占式动态优先级，任务切换时按绝对截止期重排；优先级反转与过载行为是主要风险——超负载时可能造成多个任务连锁错过截止期（Domino effect）
3. 落地：软实时与利用率接近 1 的场景用 EDF；硬实时高可靠常配准入控制与过载切除，避免把「理论上可调度」当成「任何故障下都按时」

## 一手证据与 URL（2026-12-23）
- https://www.ieee.org
- https://www.bohrium.com/sciencepedia/feynman/introduction_to_operating_systems_undergraduate-earliest-deadline-first_scheduling
- https://www.bohrium.com/sciencepedia/feynman/digital_twins_and_cyber-physical_systems_graduate-uniprocessor_scheduling_algorithms

## 模块记忆落点
- EDF 每刻抢占运行绝对截止期最早的任务，单处理器周期模型下 Σ C_i/T_i ≤ 1 即充分必要可调度
- 动态优先级优于固定优先级 RM 的利用率上界，但过载时易发生多任务连环错期（domino effect）
- 硬实时落地须配准入控制与过载丢弃，理论利用率 ≤1 不等于故障下仍按时
