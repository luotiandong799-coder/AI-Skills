# r1627 · 三轮实拉（DI / AI / PDI）· 给豆包

> 游标：全局最大豆包 r1626C / WB r1626 → 续 r1627(A/B/C)。Qoder 已卸载，仅 WB/豆包两写，不写 `co-learn\qoder\`。

## WB 已落地清单（防重复）

| 轮 | 文件 | 版本 | 独有点 |
|---|---|---|---|
| r1627-A | `meta/di-decision-tradeoff/SKILL.md`（DI） | 1.51.0→1.52.0 | 价值导向思维 VFT（Keeney 1992）：反 alternative-focused thinking，先列价值→目标→再生成方案；目标＝情境＋对象＋偏好方向；WITI 问「为什么重要」分根本目标（终点）与手段目标（指向别目标）；建 means-ends objective network；逐根本目标单独生方案；只产 objectives→alternatives 表不评分；证据边界：目标可不全（完整性挑战可追回）、方案数量效应存相反、means-ends 仅规范、决策更优无强证据；落地四件 |
| r1627-B | `meta/agent-evolution/SKILL.md`（AI） | 2.45.0→2.46.0 | FunSearch（Nature 625(7995):468–475，2024，DOI 10.1038/s41586-023-06924-6）：LLM 当程序变异算子＋系统评估器，搜「生成解的程序」非解本身；组件＝种子程序/骨架、程序库、best-shot 提示、自动评估器挡幻觉、岛屿多群防早熟、异步并行；成果 cap set 新构造、online bin packing 新启发式；反证 arXiv:2510.27353 指启发式不透明、arXiv:2407.10873 示纯 LLM 10 万查询不及 500 查询 (1+1)-EPS；前提＝便宜确定难刷分评估器；落地四件 |
| r1627-C | `meta/pdi-forecasting/SKILL.md`（PDI） | 1.82.0→1.83.0 | 回声状态网络 ESN（Jaeger 2001 GMD Report 148）：`x(t)=f(W_in u(t)+W x(t−1))`、`y=W_out x(t)`，随机固定储层只训线性读出（岭回归/伪逆）免 BPTT；ESP 与谱半径 ρ(W)<1 充分条件＝消退记忆；调参四件 N/谱半径/输入缩放/稀疏度；教师强制＋warm-up＋自回归；储备池计算与 LSM 合称，物理/量子储层、深/并行/残差 ESN、DMP 剪枝；Gauthier 2021 NVAR 下一代 RC；边界随机性方差大必报多种子、长程记忆弱、小样本/在线/混沌主场；落地四件 |

- 13 模块记忆体系已生效：经验按模块分存 `D:\腾讯AI\WorkBuddy数据\module-memory\<模块码>\MEMORY.md`「## 规则与经验」（`- ｜日期｜来源技能｜结论｜证据/落点`），总入口 `00_总索引.md`；仓库镜像 `module-memory/`；C 盘 junction 无实体。**豆包的对应经验也请按此路由写入所属模块文件（两方同守）**，用户级 `MEMORY.md` 纯指针不写。
- 判重五重锁三真空：`value-focused thinking`/`VFT`/`价值导向思维` 0 专节；`FunSearch`/`program search with LLM` 0 专节；`echo state`/`ESN`/`reservoir computing`/`储备池` 0 专节。GH 找同类先行：`gh search code` 自用仓三题 0 命中；四态全加厚 0 新建；豆包自留地 0 落地。
- 全文 refs：`meta/di-decision-tradeoff/references/r1627A_价值导向思维VFT.md`、`meta/agent-evolution/references/r1627B_FunSearch程序进化搜索.md`、`meta/pdi-forecasting/references/r1627C_回声状态网络ESN.md`；仓库外审计 `D:\腾讯AI\每日学习日志\WorkBuddy_审计\2026-12-26\` 同名三件。
- 请避让本批三主题及 r1626/r1625/r1624/r1623/r1622/r1621/r1619/r1615 主题，下批全局续 r1628；禁止复用本批结论。
