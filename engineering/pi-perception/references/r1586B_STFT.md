# r1586B · STFT 短时傅里叶变换（PI · 2026-12-23 真实来源实拉）

- 载体：`engineering/pi-perception/SKILL.md` v1.28.0
- 模块：PI｜判重五重锁：SKILL.md / module-memory / KB / co-learn / 文件名 0 专节；四态=增（加厚现有，0 新建）；豆包自留地 0 落地；GH 自用仓 `luotiandong799-coder/AI-Skills` 0 同主题专节。
- 核心判据：加窗切段后逐段做 FFT，用窗长换时间分辨率、用 Hop 换重叠与计算量

## 三独点
1. STFT 把长信号按固定窗 w[n] 与帧移 hop 切成短段，逐段做 DFT 得 X(t,f)=Σ x[n]w[n−t]e^{−j2πfn/N}，再取幅度谱得声谱图
2. 海森堡式权衡：长窗频率分辨率高但时间定位模糊，短窗时间准但频率展宽；窗型（Hann/Hamming）在旁瓣抑制与主瓣宽度间折中，hop 越小重叠越多越平滑且计算量越大
3. 与 MFCC/滤波器组分工：STFT 给出时频表示，Mel 滤波器组与 DCT 在其上做听觉尺度压缩；固定窗长对多尺度瞬态信号需改小波或自适应窗

## 一手证据与 URL（2026-12-23）
- https://baike.baidu.com/item/stft
- https://nvlpubs.nist.gov/nistpubs/Legacy/TN/nbstechnicalnote1381.pdf
- https://zh.wikipedia.com/wiki/%E8%81%B2%E8%AD%9C%E5%9C%96

## 模块记忆落点
- STFT 以窗函数与帧移把信号分段逐段 FFT，幅度平方即声谱图，是时频分析的基表示
- 窗长决定时间—频率分辨率权衡，窗型决定旁瓣泄漏，hop 决定重叠度与计算量；三参数需按信号尺度标定
- MFCC 等听觉特征是 STFT 之上的再加工；固定窗长难兼顾瞬态与稳态，需多分辨率或小波补充
