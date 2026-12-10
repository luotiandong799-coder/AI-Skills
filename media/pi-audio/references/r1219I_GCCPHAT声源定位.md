# r1219I · r1219I_GCCPHAT声源定位

轮次：r1219I｜模块：media｜日期：2026-12-10

## 正文节（已加厚 SKILL.md）

## r1219I · GCC-PHAT：只留相位把互相关峰「锐化」，用到达时间差定位声源（PI · 2026-12-10 实拉，≥2 独立域一手交叉，3 独点；全文见 `references/r1219I_GCCPHAT声源定位.md`）
- **★TDOA → 互相关取峰**：MathWorks 逐字模型 `r1(t)=s(t)+n1(t)`、`r2(t)=s(t−D)+n2(t)`，通过找两信号互相关峰估时延 `D̂=argmax R(τ)`；SNR 高时峰对应真实 D。峰越尖锐性能越好。→ 判据：先把「定位」化归成「估两路到达时间差」，再谈几何解算。
- **★PHAT 权重只留相位，抗混响**：`S12=X1·conj(X2)`，`G12=S12/|S12|`（幅度归一化），`r12(τ)=IFFT(G12)`，`τ̂=argmax|r12|`。CSDN/OpenVela 逐字「只保留相位信息,忽略幅度差异,因为相位差更能反映时间延迟的本质」；ScienceDirect 实证 8 通道线性阵 GCC-PHAT「extracted DoA with errors lower than 3° when SNR higher than 5 dB」，PHAT 权重减轻长混响下峰展宽。→ 判据：低 SNR/长 RT 场景用 PHAT 而非裸 GCC；零填充可提分辨率。
- **★几何解算与边界**：单对传感器只能估 broadside 角 `sinβ = cτ/L`；多对非共线用最小二乘解方位/俯仰（MathWorks 公式）；百度智能云给二维双曲线方程与温度补偿 `c(T)=331.3+0.606T`。边界：强早期反射（20 dB 内）显著影响精听度但 ±3.2° 内仍可；实时框长约 5.3ms；低 SNR + 强混响性能急降。→ 报四件：麦克风对基线 L、PHAT 是否加权、SNR/RT 与框长、单对还是多对解算。与 §MFCC/log mel 前端分工：那条提取「是什么声音」，本条算「声音从哪来」。
- 来源：MathWorks《gccphat》官方参考页全文（模型/互相关/GCC-PHAT 公式/broadside 与最小二乘/Knapp&Carter1976 著录）；ScienceDirect《Impact of early reflection on real-time DoA estimation》摘要与要点（8通道阵/5.3ms/<3°/早期反射）；OpenVela CSDN《AC108多麦克风阵列增强小智音箱波束成形》GCC-PHAT 数学推导与 Python；百度智能云《声源定位技术全解析》（TDOA/双曲线/温度补偿/N源EM）。均 2026-12-10 逐字。

## 判重与来源说明

本报告为 2026-12-10 一手实拉逐字记录，≥2 独立域交叉；所有 URL 与逐字片段已在正文节来源行列出。
