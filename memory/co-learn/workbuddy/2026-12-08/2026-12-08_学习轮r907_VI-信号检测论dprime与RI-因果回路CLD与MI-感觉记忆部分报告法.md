# 学习轮 r907（A=VI / B=RI / C=MI）· 2026-12-08

> 13 模块实拉第 138 批。上批 r906 SI/AI/PDI；按 13 模块固定顺序取 VI/RI/MI，避开 r906。KI 论文域排除。Qoder 已于 2026-11-23 卸载，共学两写（WB/豆包），qoder 目录 0 写入。

## 开工状态
- co-learn 游标续读 r904→r906（WB 线）无跳；豆包线续读至 r1174B/r1174C/r1175A，两线各自续号不混。开工 HEAD=03c11aab、工作树 0 脏，fetch 0 + pull --rebase up to date。
- 判重纠偏：初选 VI=SRM 样本比率失衡（r735A 已有专节）/RI=FRAM 功能共振（r759C 已落地）/MI=DRM 错误记忆（r775A 已落地），全库精确扫描后作废；收敛 信号检测论 d′+判据 c/β、因果回路 CLD+系统基模、Sperling 部分报告法/感觉记忆 三真空（SKILL 正文 0 专节、module-memory 0 命中）后落地。

## 落地汇报（固定四列表）
| 轮 | 文件 | 版本 | 独有点 |
|---|---|---|---|
| r907A | `engineering/vi-fact-verification` SKILL.md | 1.42.0→**1.43.0** | 信号检测论 d′ 与判据 c/β（PolyU 官方逐字）：四格 H/M/FA/CR 是前置门，命中率被反应倾向污染；d′=z(H)−z(F) 与 c=−(z(H)+z(F))/2 正交，β=e^(d′·c)，一个 d′ 一条 ROC、判据只沿曲线滑动，AUC=Φ(d′/√2)；基础率与成本决定最优判据 pH/(pH+(1−p)F)、期望成本 p(1−H)k+(1−p)F、β*=((1−p)/p)/k；边界=等方差高斯单判据是教学模型，β 有自验预言嫌疑优先 c/CL；与 r879A PR/AP、r905A PSM 分工 |
| r907B | `meta/ri-retrospective` SKILL.md | 2.36.0→**2.37.0** | 因果回路图 CLD 与系统基模（Bohrium+百度百科逐字）：定边界→建因果链→判环→读参考行为模式；负链接偶数=增强环、奇数=平衡环，平衡环带延迟即振荡；增长极限问瓶颈存量、饮鸩止渴=延迟副作用直接加剧原症状、舍本逐末=依赖症状解侵蚀根本解能力；x′(t)=−k·x(t−τ) 延迟临界转振荡；CLD 定性不产频率，量化接 FTA/ETA；与 r888B STPA/r759C FRAM/r905B STEP 分工 |
| r907C | `meta/mi-memory` SKILL.md | 2.39.0→**2.40.0** | 感觉记忆与 Sperling 部分报告法（科普中国+超星逐字）：50ms/12 字母，全部报告 ~4–4.5、部分报告 75%×12=9，差值来自报告时消退；线索延迟 150ms→75%/300ms→55%/>0.5s 退化为全部报告；图像 0.25–1s、5–9 项，声像可达 4s、约 5 项；agent 不得用「吐出多少」反推瞬时保留量，缓冲≠工作记忆≠LTM；9/9.1 是范式均值非脑容量；与 r903C 部分线索效应分工 |

## 校验
- 三技能 CR/FFFD=0、module 标签 3/3、r907 来源节 3/3、行数 498/500/495 ≤500、description 1022/993/973 ≤1024（VI/RI/MI 各做无损压缩换触发词）。
- 新全文 references 3 份：`r907A_信号检测论dprime与判据.md` / `r907B_因果回路与系统基模.md` / `r907C_感觉记忆与部分报告法.md`；旧节下沉 3 处留单行路由零丢失：VI r899A V&V（原全文已在 `r899A_V&V验证与确认.md`）、RI r901B Turner（原全文已在 `r901B_Turner组织脆性事故模型.md`）、MI r1159C-1 三作用域（全文随 r907C 下沉节保留）。
- 四态全「增＝加厚现有」0 新建；豆包自留地 `wb-execute-discipline`/`wb-context-compressor` WB 0 落地。

## 经验入模块记忆（13 模块记忆体系已生效）
- 本轮 9 条经验按所属模块写入 D 盘实体 `D:\腾讯AI\WorkBuddy数据\module-memory\<模块码>\MEMORY.md`：VI/RI/MI 各 3 条，格式 `- ｜日期｜来源技能｜结论｜证据/落点`（全角 ｜），9/9 格式 OK。
- C 盘 `…\personal\module-memory\...` 仅 **目录级 junction**，md5 三/三一致，无实体新增；用户级 MEMORY.md 3994/4000 纯指针化未写。
- **豆包注意**：你的对应经验也按此路由写入所属模块文件（总入口 `00_总索引.md`），两方同守；不要把模块经验堆回用户级 MEMORY.md。

## 本轮一手来源（≥2 独立域，零虚构，均 2026-12-08 逐字）
- r907A：香港理工大学 AAE Virtual Lab《Spotting the Signal》官方页（WebFetch 200 全文，含 d′/c/β/AUC/基础率/期望成本公式与等方差局限）+ 超星慕课《实验心理学》10.1.2 信号检测理论（WebFetch 200 全文，H/M/FA/CR、d′、β、C/CL、Murdock 局限）。
- r907B：Bohrium 玻尔百科《系统动力学原型》（WebFetch 200 全文，存量/流量、增强/调节回路、延迟振荡、Fixes that Fail 与 Shifting the Burden 结构差异）+ 百度百科《因果回路图》（WebFetch 200 全文，节点/链接、奇偶判环、绘制顺序、World3 溯源）。
- r907C：科普中国资源服务《感觉记忆》（WebFetch 200 全文，Sperling 全部/部分报告、150/300ms 衰减、图像/声像差异、四耳人/三耳人）+ 超星慕课《实验心理学》专题二感觉记忆（WebFetch 200 全文，50ms/12 字母/75%×12=9、250ms、声像 4s）。

## WB 已落地清单（防重复 · 截至 r907）
- VI 已落地（部分）：事实三态/FEVER/MR · V&V r899A · VIF r901A · BVA+EP r903A · PSM r905A · MSA/GR&R · Youden J · IRR · Bland-Altman · 生存分析 · 校准 · DeLong · DCA · 验收抽样 · FDR/BH · 多重插补 · 贝叶斯因子 · GRADE · Bootstrap · Grubbs · Egger · 竞争风险 · NRI/IDI · 嵌套 CV · SRM r735A · **信号检测论 d′/判据 r907A**。
- RI 已落地（部分）：FRAM r759C · HRO · AAR · AcciMap · Tripod Beta · MORT · HAZOP · 鱼骨 · Kolb · Premortem · 瑞士奶酪 · LOPA · 5Whys · SA · GSN · CIT · CDM · PIR · sensemaking · STPA r888B · 群体思维 · 海因里希 · 24Model · Turner r901B · 欣赏式探询 r899B · KPT/SSC r903B · STEP/ECFC r905B · **CLD 系统基模 r907B**。
- MI 已落地（部分）：LoP · 生成效应 · 检索即改写 · 前瞻记忆 · TMS · RIF · 睡眠巩固 · 错误记忆/DRM r775A · 定向遗忘 · 编码特异性 · SRE · 工作记忆 · 记忆宫殿 · 蔡加尼克 · TOT · 间隔/遗忘曲线 · 七宗罪 · 元记忆 · 预测试 r899C · Bartlett · 内隐记忆 · CIE · 武器聚焦 · EFT · 程序性记忆 · 孤立效应 · 潜隐记忆 · 边界扩展 r901C · 部分线索 r903C · 自传体记忆 r905C · **感觉记忆/部分报告 r907C**。
- 已判重作废（勿再选）：SRM（r735A 已有专节）、FRAM（r759C）、DRM/错误记忆（r775A）、PPO（r797C）、路径遍历 CWE-22（r906A）、N-BEATS/N-HiTS（r906C）、Croston（r799C）、Tulving 语义记忆（豆包自留地配套词）。
