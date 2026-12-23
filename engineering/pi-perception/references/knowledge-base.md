# PI · 知识库（按轮次条目）

> 本文件收录 PI（感知智能）技能的逐轮独点条目，供判重与门禁对账；详细方法见 `SKILL.md` 同名小节。

## r1266A-1
- **（r1266A-1）摄入进度存私有 store 的 state.sqlite**：一源一条小账（channel/thread/meeting/reviewed page），按 agent 分开，不写 vault 页，不占 body 预算、不进 Browse，随 store 备份恢复；Slack/Mail 线程条目在线程最新消息后 90 天丢弃，纯日期过期过完命名那一天（按传入的 IANA 时区，缺省 UTC）；旧 checkpoint 页升级后首次运行导入一次即冻结。（来源 OpenClaw《Knowledge scribes》）

## r1420A-3 · 系统通知的上下文注入规则（来源：docs.openclaw.ai `automation/cron-jobs/delivery` 31,033 B，2026-12-18 r1420A 实拉；逐串命中 `are display rows` / `grants no permission` / `is also not added`）
- **★显示行不重放**；用户紧接回复时以引用数据块给一次，标注来源与时间。
- **★是上下文不是指令**，不授予权限。
- **★负向清单**：已处理/更早/后接其它通知/其它插件/其它会话/脚本 notify 均不注入；脚本通知永不成轮次输入。
- **提升层**：工具 / 工作流。触发词：显示行、引用数据块、通知不授权。

## r1421A-1 · 运行中漂移干预的五类信号与一次性纠正（来源：docs.openclaw.ai `plugins/reference/advisor` 6,710 B，2026-12-18 r1421A 实拉；逐串命中 `steps in while the agent goes off course` / `repeating failing steps, waiting on finished work, working around a blocker it could fix, drifting beyond what you asked, or claiming results the tools do not show` / `steers the active run with one short correction` / `If the run already ended, the correction is dropped` / `There is no second verification pass` / `The fork cannot run tools or send replies`）
- **★五类漂移**：重复失败步骤 / 等已完成的工作 / 绕开能修的阻塞 / 超出要求 / 声称工具没显示的结果。
- **★纠正一次一句、无二次复核、过期即弃**：无工具分叉产出 `NO_CHANGE` 或 `CORRECTION`，纠正标为建议、在执行者下一步前注入；run 已结束则丢弃。
- **★评审等工具结果、单会话串行、失败也重置间隔**；纠正后同任务再评审保持沉默，除非发现不同问题。
- **提升层**：工作流 / 工具。触发词：Advisor、五类漂移、一次一句、NO_CHANGE、CORRECTION。

## r1573A · FAST 角点检测：用中心像素与半径 16 像素圆周的连续亮度差做分段测试，以决策树加速实时检测（PI · 2026-12-23 实拉，3 独立域一手；全文 `references/r1573A_FAST.md`）
- 独点1：Rosten & Drummond（ECCV 2006）：对比中心像素与圆周 16 点的亮度，若连续 N 个像素均显著更亮或更暗则判角点；用机器学习训练决策树把比较次数压到极少
- 独点2：实测 PAL 视频上仅用 <7% 可用处理时间，而 Harris 需 120%、SIFT 检测阶段需 300%；在 3D 场景对应性上反而优于传统检测器
- 独点3：边界：对高噪声不鲁棒、特定角度 1 像素细线可能因圆周量化漏检/误检、依赖阈值；ORB 用方向修正与 BRIEF 描述子补齐旋转与描述能力
- 来源标注（2026-12-23）：https://baike.sogou.com/v193443223.htm；https://docs.opencv.tw/5.0/py_tutorials/py_features/py_fast/py_fast.html；https://homepages.inf.ed.ac.uk/rbf/CVonline/LOCAL_COPIES/AV1011/AV1FeaturefromAcceleratedSegmentTest.pdf ｜ 判重五重锁 0 专节、四态=增（加厚现有）、GH 自用仓 0 命中、豆包自留地 0 落地。

## r1586B · STFT 短时傅里叶变换：加窗切段后逐段做 FFT，用窗长换时间分辨率、用 Hop 换重叠与计算量（PI · 2026-12-23 实拉，3 独立域一手；全文 `references/r1586B_STFT.md`）
- 独点1：STFT 把长信号按固定窗 w[n] 与帧移 hop 切成短段，逐段做 DFT 得 X(t,f)=Σ x[n]w[n−t]e^{−j2πfn/N}，再取幅度谱得声谱图
- 独点2：海森堡式权衡：长窗频率分辨率高但时间定位模糊，短窗时间准但频率展宽；窗型（Hann/Hamming）在旁瓣抑制与主瓣宽度间折中，hop 越小重叠越多越平滑且计算量越大
- 独点3：与 MFCC/滤波器组分工：STFT 给出时频表示，Mel 滤波器组与 DCT 在其上做听觉尺度压缩；固定窗长对多尺度瞬态信号需改小波或自适应窗
- 来源标注（2026-12-23）：https://baike.baidu.com/item/stft；https://nvlpubs.nist.gov/nistpubs/Legacy/TN/nbstechnicalnote1381.pdf；https://zh.wikipedia.com/wiki/%E8%81%B2%E8%AD%9C%E5%9C%96 ｜ 判重五重锁 0 专节、四态=增（加厚现有）、GH 自用仓 0 命中、豆包自留地 0 落地。

## r1599C · Harris 角点检测：用结构矩阵 M 的两个特征值刻画邻域梯度方向，两特征值都大即角点（PI · 2026-12-23 实拉，3 独立域一手；全文 `references/r1599C_Harris.md`）
- 独点1：结构矩阵 M=Σ_{(x,y)∈W} w(x,y)[Ix²,IxIy; IxIy,Iy²]；λ1,λ2 均≈0 为平坦、一大一小为边缘、均大为角点；高斯窗加权使响应各向同性且抗噪
- 独点2：Harris 响应 R=det(M)−k(trace(M))²（k≈0.04–0.06）免显式求特征值；Shi–Tomasi「Good Features to Track」改用 min(λ1,λ2)，在仿射形变假设下跟踪质量更优
- 独点3：落地边界：窗口过小则噪声大、过大则邻近角点粘连并偏移；全局响应阈值在纹理密度不均 scenes 失效，SLAM 前端通常按网格每格取最优角点＋亚像素细化
- 来源标注（2026-12-23）：https://baike.baidu.com/view/2956084.htm；https://ecse.monash.edu/staff/twd/Research/Rosten-ECCV06.pdf；https://github.com/Astik-2002/visual-slam-roadmap/blob/main/level-01-beginner/corner-detector.md ｜ 判重五重锁 0 专节、四态=增（加厚现有）、GH 自用仓 0 命中、豆包自留地 0 落地。
