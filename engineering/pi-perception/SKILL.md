---
name: pi-perception
description: 环境感知与多模态（Perception Intelligence）。当任务需要先"看清当前真实环境再动手"——读取/操作真实桌面与文件系统、屏幕截图理解、图像/音频/视频多模态生成与处理、说话人分离与音频转写指标评测、Windows 原生应用自动化与 GUI 操控、计算机视觉理解、视觉输入分辨率与坐标保真、图像 token 计价口径核对时使用。是 13 模块中 PI 的载体。
version: 1.3.0
module: PI
modules: PI
---

# PI · 环境感知与多模态（Perception Intelligence）

> 本技能是 13 模块中 **PI（感知智能）** 的载体。完整经验日志在 D 盘：`D:\腾讯AI\WorkBuddy数据\module-memory\PI\MEMORY.md`。关联子技能：`engineering/multimodal-intelligence`、`media/image-processor`、`media/pi-audio`、`media/rg-ffmpeg-tools`、`media/wb-visual-gen`、`system/computer-use-windows`、`system/win-native-app-automation`、`system/winapp-ui-automation`。

## 一、真实环境优先（本模块最硬的一条）

- 动手前先确认"用户所见真实环境"在哪，**沙箱视图 ≠ 真实环境**：
  - Bash/Git-Bash 与 Python 沙箱把 `C:\Users\<user>\Desktop` **虚拟化**，经沙箱写该绝对路径，文件落不到用户真实桌面（用户看不到）。
  - ⇒ 任何"交付到桌面"必须用**原生 PowerShell**：`$d=[Environment]::GetFolderPath('Desktop')` 取当前真实值 + `Copy-Item -Force` 落盘；不得在 Bash/Python 里直接写桌面绝对路径。
- 桌面路径每次现取不缓存（OneDrive 接管等会让旧值失效，rules/01 旧值已过时不可信）。
- 屏幕 / 截图理解、GUI 自动化优先用专用子技能与 Windows 原生能力，不靠猜坐标。

## 二、触发与协作

- 何时加载：要操作真实桌面 / 文件、要理解屏幕或图像、要做音视频生成 / 处理、要 Windows 应用自动化时。
- 与 OI（编排）：环境操作是 agent 对外动作的一类；与 SI（安全）：操作个人文件前先过安全闸。

## 三、说话人分离评测方法论（实拉 r708C，2026-11-08）

> 来源：`pyannote.ai/blog/how-to-evaluate...`（200/464,580B，命中 Missed Speech / False Alarm / Confusion / collar / overlap）；`pixldata`、`aicassindra` 交叉；`theneuralbase.com`（200/214,348B，no_speech_prob 35 处命中）；`gitcode` / `transcribeall` 交叉；落地 `media/pi-audio/SKILL.md` →1.1.0 末节。

- **（1）DER 是三分量之和，只报总数不知道修哪**：DER = (Missed + False Alarm + Confusion) / 总参考语音时长。三分量指向**不同修法**——Missed→VAD/重叠处理、False Alarm→噪声门限、Confusion→嵌入聚类。⇒ 用 `detailed=True` 分列报告，禁止只给一个总 DER 数字。
- **（2）缺 collar 与重叠口径的数字不可跨来源比较**：报告必须同时写明 forgiveness collar（常用 ±0.25s；注意 pyannote 的 collar 参数是**总宽**，0.5≈双边 0.25；DIHARD 用零 collar）与**重叠语音是否计分**。两项缺一，数字没有可比性。
- **（3）指标按用途选，均值会掩盖失效**：
  - DER 按时长加权，对少数说话人不敏感 ⇒ 少数说话人场景并报 **JER**（每说话人等权 Jaccard，DIHARD 引入）；下游是带说话人标签的转写稿用 **WDER**（按词界）。
  - 必须看**逐文件分数**并核对估计说话人数：均值会掩盖"一类录音三倍失效"；一个被拆成两人的说话人几乎不抬 DER，却毁掉分人摘要。
  - 标签置换歧义先用 **Hungarian 算法**求最优映射再算分。
- **（4）引擎迁移使阈值过滤规则整体失效**：`no_speech_prob` 仅 OpenAI whisper 库 `transcribe()` dict 输出提供，faster-whisper / streaming API / whisper.js 都没有 ⇒ 换引擎后原过滤规则**不可移植**，须用自有信号重测。
- **（5）阈值不可抄，须按本域分布定**：不抄 0.5；取 50+ 份本域真实转写、人工标"静音区幻觉 vs 真实语音"、画分布后选阈值（语音密集域 0.6–0.75，示例 0.65），且过滤须**可配置**（音频编辑、带时间空档的字幕要保留静音段）。段级平均置信度会掩盖段内一整句臆造，须下钻**词级**。

## 四、感知层通用纪律

- 多模态输入（图/音/视频）先分辨"内容层"与"元数据层"：截图里看到的是渲染结果，不代表文件真实属性（与桌面虚拟化同构——**看到的 ≠ 真实的**）。
- 评测类输出永远带三件套：口径定义、比较前提（collar/重叠计不计）、逐样本明细，否则数字不可复核。

## 五、视觉输入保真与坐标回算（实拉 r732A，2026-11-11）

> 来源：Anthropic 官方 `platform.claude.com/docs/en/build-with-claude/vision` + 中文版（WebFetch 被地区重定向，改由搜索结果取官方正文逐串核验；`.md` 直取返回 HTML 壳无正文，如实登记）；OpenAI 官方 `platform.openai.com/docs/guides/images-vision` + `help.openai.com` 镜像正文（WebFetch 遇 Cloudflare 拦截）；`awesomeagents.ai/guides/ai-vision-image-resolution-limits`（2026-03-29，WebFetch 200 全文）；`appscale.blog`《The Resize Is the Price》（2026-10-31，WebFetch 200 全文）。四独立来源交叉。

- **（r732A-1）服务端静默降采样改写了感知输入，不是模型幻觉**：官方标准层长边 ≤1568px / 1568 tokens，高分辨层（Claude 4.7+ 自动启用、无需 opt-in）2576px / 4784 tokens；超限按宽高比缩小并在底/右 pad 到 28 的倍数；硬上限 8000x8000，单请求 >20 图时降到 2000x2000。4K 截图里 12px 标注缩到约 3px ⇒ 模型"答错"是**物理读不到**。⇒ 感知结论必须声明"模型实际看到的分辨率"而非上传分辨率；正确动作是客户端自己按可控插值预缩放，或 **crop 局部再送**（裁剪去 token 不丢细节，缩放全图丢细节），不让服务端替你决定。
- **（r732A-2）坐标输出锚在缩放+padding 后的图上，必须反算**：官方逐字 "they will be expressed with respect to the resized/padded image and will need to be rescaled/translated accordingly client-side based on the original and resized dimensions"。⇒ GUI 点击 / bbox 类任务拿回坐标后，必须按「原图尺寸 + 缩放后尺寸 + padding 量」做仿射回算，否则系统性点偏；且 patch 粒度因厂商而异（28px / 32px / 512px tile），**换算规则不可跨厂商复用**。与 `system/computer-use-windows` 的 `Screenshot Coordinate Scale` 互补：那条用宿主给的缩放因子，本条解释因子从哪来。
- **（r732A-3）计价口径随版本漂移，且 tool_result 截图是拒绝而非缩放**：`width*height/750` 已被 `⌈w/28⌉×⌈h/28⌉` 取代；OpenAI 新模型用 32px patch × 模型 multiplier（旧 gpt-4o/4.1 才是 2048→768→512 tile、85+170×tiles）；Gemini 是固定桶 280/560/1120/2240。同一 1920×1080 截图跨厂商/档位 280–2700 tokens 近 10 倍 ⇒ **参数族必须标型号+日期**（与 r715B 缓存档位分裂同构）。普通图像超限自动缩小，但 **computer-use / browser-use 的 `tool_result` 截图超限直接报验证错误**，须应用侧先 resize 或设 `transformations` 显式控制 ⇒ 两条通路混用会让 GUI 自动化整轮失败。

## 六、来源

- pyannote.ai/blog/how-to-evaluate-speaker-diarization（DER 三分量 / collar / overlap / JER / WDER）
- theaicompendium.com/8-audio/speaker-diarization.html（JER / Jaccard 交叉）
- theneuralbase.com（no_speech_prob / 0.65 / 50+ / configurable）
- pixldata / aicassindra / gitcode / transcribeall（交叉验证）
- 本会话实测：沙箱桌面虚拟化（2026-11-08 交付事故复盘）
- r732A：Anthropic Vision 官方文档 + OpenAI images-vision 官方文档（均经拦截，正文由搜索快照与镜像核验）+ awesomeagents.ai 2026-03-29 + appscale.blog 2026-10-31


## r848A · 卡尔曼滤波：预测放宽、观测收窄，增益在两种不确定间权衡

**独点1** Kalman Filter=线性高斯系统递归贝叶斯滤波最优解(Kálmán 1960)，仅用均值与协方差（"线性最小方差"）不需分布全参数；状态转移 x_k=Fx_{k−1}+Bu_k+w_k, w~N(0,Q)，观测 z_k=Hx_k+v_k, v~N(0,R)；Q 过程噪声、R 观测噪声。
**独点2** 五步递推——预测 x̂⁻=Fx̂+Bu、P⁻=FPFᵀ+Q；增益 K=P⁻Hᵀ(HP⁻Hᵀ+R)⁻¹；更新 x̂=x̂⁻+K(z−Hx̂⁻)（z−Hx̂⁻ 为创新/残差）、P=(I−KH)P⁻；K 在预测不确定与观测不确定间动态权衡、极小化后验误差协方差 trace；预测使分布变宽、更新融合观测收窄、后验均值落预测与观测之间。
**独点3** 非线性扩展：EKF 在工作点泰勒线性化（雅可比 F/H）、UKF 用 2n+1 个 Sigma 点 UT 变换不线性化（强非线性下误差比 EKF 低 30-50%）；多传感器融合架构：松耦合(GPS/IMU 各自处理后融合)、紧耦合(直接融合原始伪距/多普勒，水平精度 2.5m→0.8m)。边界：仅线性/拟线性最优、Q/R 需先验、分布偏离时次优。
**来源与判非**：Welch 2020 UCF PDF（KF 百科定义+五方程）+ yfrobotics 贝叶斯滤波器族（预测/更新直觉）+ 百度智能云 EKF/UKF/耦合架构（WebSearch 2026-12-01 全文逐字）。与 §r774B SED/§r790B CLIPScore 分工（那些是评测指标，本条是状态估计/融合算法）。豆包自留地 WB 0 落地。

## r861B · MFCC：把音频压成模拟人耳听觉的低维特征，八步流水线的每一步都有取舍

**独点1** MFCC=模拟人耳非线性听觉的音频特征。流程：①预加重(y(t)=x(t)−αx(t−1), α=0.95~0.97, 补偿声门脉冲 6dB/oct 衰减、提高频 SNR、数值稳定)；②分帧(20-40ms, 常25ms, 帧移10ms/50%重叠, 短时平稳假设)；③加窗(Hamming w(n)=0.54−0.46cos(2πn/(N−1)), 减频谱泄漏)。
**独点2** ④N点 FFT(N=256/512, 功率谱 P=|FFT(x_i)|²/N)；⑤Mel 滤波器组(26~40 个三角滤波器, Mel 刻度等距, 低频分辨细高频粗, m=2595·log10(1+f/700))；⑥取 log 能量(模拟人耳响度对数感知, 加 eps 防 log0)；⑦DCT 去相关、能量压缩到低维；⑧保留前 12-13 阶(高阶多噪声, 第0阶可选)。
**独点3** 用=语音识别/说话人确认/音乐分类/情感识别；优点模拟听觉、计算高效可实时；缺点对噪声敏感(需前端降噪)、对非语音信号(背景音乐)差。16kHz 下每帧 400 采样、512点 FFT 覆盖 0-8kHz。与 §r848A 卡尔曼滤波分工：KF 管状态估计/传感器融合, MFCC 管音频信号特征提取。
**来源与判非**：Chiang Mai University MFCC.pdf(Papangkorn Inkeaw 博士课件, 八步 flowchart+公式) + 百度智能云 4305185(中文全流程+代码) + CSDN devpress 140740785/147524043(步骤+MATLAB实现) + liukunup.github.io/blog/mfcc（WebSearch 2026-12-01 全文逐字）。豆包自留地 WB 0 落地。

## r874C · 锁相环 PLL：负反馈把本地时钟锁到参考，带宽是抖动与响应的权衡

**独点1** PLL=输出相位与输入参考相位固定的负反馈控制系统：鉴相器(PD)比较参考与 VCO 反馈的相位差→低通环路滤波器→压控振荡器(VCO)调频→经分频器反馈；相位落后则加速、超前则减速。数字 PLL 用数字鉴相器 + 分频(整数 N 或 fraction-N 脉冲吞咽)得到参考频率的合理倍数。用途：时钟同步/恢复、频率合成、AM 相干解调(恢复载波与 VCO 差 90°再移相)、电网并网逆变器相位角测量。静态相位差宜为零、tracking jitter 宜低。
**独点2** 环路带宽(LBW, 抖动输入/输出传函 -3dB 点)是核心旋钮：环路传函对输入相位调制是低通、误差传函是高通→追踪带宽内低频抖动、忽略带宽外高频抖动。宽 LBW=抖动容限好、动态响应快, 但引入更多噪声/随机抖动、可能让谐波污染输出电流(THD 升高)；窄 LBW=恢复时钟更干净但容限差、响应迟缓。测量设备常用 LBW 1–10MHz, 随码型跳变密度变化(II 型环路含积分器实现零稳态相位误差, 电网 PLL 必需)。抖动预算须逐组件(缓冲器/电缆/PLL)累加, 传感器阵列靠它做皮秒级同步采样。
**独点3** 与 §r848A 卡尔曼滤波分工：KF 管"从带噪观测估计系统状态"(状态估计/传感器融合), PLL 管"把本地振荡器相位/频率锁到参考"(时钟恢复与同步)——同属反馈但估计对象与误差度量不同；PLL 的相位差与控制理论 PID 设计同源。边界：100% 调制深度 AM 可能失锁；参考 spurs(鉴相器纹波经 FM 调制 VCO)主导滤波器设计；锁定范围/捕获范围/锁定时间/阻尼(增益裕度/相位裕度)互相制约。豆包自留地 WB 0 落地。
**来源与判非**：Wikipedia Phase-locked loop(负反馈结构/PD+滤波器+VCO/LBW/spurs/fractional-N) + 玻尔 PLL 原理设计应用(II型环路/带宽权衡/传感器阵列皮秒同步) + Tektronix 65C-26074-0 时钟恢复应用 PDF(LBW 1-10MHz/宽窄权衡/抖动追踪传函) + en.wikipadia/es.wiikipedia PLL（WebSearch 2026-12-01 全文逐字）。

## r882C · 光流法：亮度恒常推位移场，LK 靠角点、HS 靠平滑

**独点1** 光流 founding assumption=亮度恒常 I(x,y,t)=I(x+u,y+v,t+1)，小运动一阶泰勒展开消项得光流约束方程 I_x·u+I_y·v+I_t=0。一个方程两个未知数：沿梯度方向可观测、垂直方向不可观测——孔径问题（小窗看移动边分不清沿自身滑还是垂直移），单层一阶导数下欠定是本质不是算法不够好（IPOL Fig.1 原文）。
**独点2** Lucas-Kanade 第三条假设=小窗口 W(如 21×21)内所有像素共享同一 (u,v)，堆叠 N 个约束成超定 A·[u v]^T=−b、最小二乘解 (A^TA)·v=−A^T·b。A^TA 正是 Harris 角点检测的结构张量：角点(两特征值大)系统良态流可靠（"good features to track"选角点原因）、边(一特征值近零)病态即孔径问题矩阵形式、平坦区(都近零)无信息。线性化只在小运动成立，实际迭代求解(warp 重新线性化)+金字塔 coarse-to-fine(粗尺度把大运动缩小、每层初始化下一层)=KLT 核心，VINS-Mono 等 VIO 前端用金字塔 LK 跟角点而非匹配描述子（更快+亚像素精度）。稀疏 LK 只在关键点算、代价低，可靠性过滤用前后向检查(t→t+1 再反向，回不到起点就丢)。
**独点3** Horn-Schunck 是首个变分光流：整图最小化 E(u,v)=∬(I_x u+I_y v+I_t)²+λ(‖∇u‖²+‖∇v‖²)，数据保真+平滑正则使欠定全局良定、无纹理区继承邻域流。平滑代价=遮挡边界速度本就突变却被抹平，还受噪声/大位移/光照变化/非刚性形变困扰，λ 手工调。Euler-Lagrange 导出 PDE 离散成线性方程组用 Gauss-Seidel 迭代；大位移梯度不平滑时失败→多尺度+非线性重参数化+每层迭代线性化逐层精化。现代稠密流由学习法主导(FlowNet/PWC-Net/RAFT)处理大位移遮挡光照远优，DROID-SLAM 用学习式稠密流；亮度恒常从 2D 窗口推广到完整相机位姿变形即直接法(LSD-SLAM/DSO)基础。边界：与 §r861B MFCC（音频静态特征）分工——那管听觉频谱、本条管视频时序对应；与 §r874C PLL（一维时钟同步）分工——对象与控制量不同；三假设(亮度恒常/小运动/空间平滑)真实场景常被违反，报精度须说方法代次/是否 coarse-to-fine/无纹理区处理。豆包自留地 WB 0 落地。
**来源与判非**：IPOL 2013 官方论文《Horn–Schunck with Multi-Scale Strategy》PDF(Eq1-3/孔径问题原文/多尺度迭代线性化逐式) + cv-learn Visual SLAM Roadmap 中英双页(A^TA 结构张量/Harris 联系/coarse-to-fine/前后向检查/KLT-VIO) + 腾讯云开发者京东全景主图(HS 平滑约束/Lucas 1985 博士论文/失效面) + Wikipedia Optical flow(Ψ=x² 即 HS/Euler-Lagrange/Gauss-Seidel/多尺度 warping)（WebSearch 2026-12-02 全文逐字，edit 视图公式文本化经 IPOL+cv-learn 交叉后采信）。逐条见 references/r882C_光流法.md。