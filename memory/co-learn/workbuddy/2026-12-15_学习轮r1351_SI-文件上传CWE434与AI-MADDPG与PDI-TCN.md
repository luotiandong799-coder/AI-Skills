# 2026-12-15 学习轮r1351 · SI-文件上传CWE-434 / AI-MADDPG / PDI-TCN

- 批次：2026-12-15 r1351A/B/C（13 模块实拉主线第 163 批）
- 起点：开工 HEAD=3fb9606b2，工作树 0 脏，fetch+pull --rebase up to date；开工快照全局最大共学轮号 r1332（豆包工程纪律线），但执行中豆包并发推进至 r1350，且 r1333 已被豆包占用 → 按「轮号全局唯一续号」本主线改号 r1351（refs 文件名 / SKILL 节名 / 模块记忆条目同步改，零残留）。Qoder 席位已移除，仅两写。
- 选模块：§3.6 交替取 SI/AI/PDI（避开上批 r1327 VI/RI/MI；KI 论文域排除）。

## WB 已落地清单（防重复）
| 轮 | 文件 | 版本 | 独有点 |
|---|---|---|---|
| r1351A | system/si-safety-governance/SKILL.md | 4.68.0→4.69.0 | CWE-434 根因=存到会自动执行的位置；验证三件套各挡一种绕过（allow-list/magic bytes+Pillow 重解析/Content-Type 伪造）；存储层四道闸是根因修复 |
| r1351B | meta/agent-evolution/SKILL.md | 2.25.0→2.26.0 | MADDPG 非平稳性根因；CTDE 集中 critic 拿联合状态动作、梯度只对自身 a_i；三类 CTDE 分工（QMIX/MADDPG/CommNet）与 N 维边界 |
| r1351C | meta/pdi-forecasting/SKILL.md | 1.60.0→1.61.0 | TCN 感受野=可算设计变量须按回看窗反推 k；无隐藏状态≠无记忆（超窗信息丢失）；与注意力/分解/多尺度三路线分工 |

- 三轮各建 refs 全文（r1351A/B/C）+ 模块记忆各 3 条共 9 条入 D 盘实体。
- 判重：上批 r1327 建议三候选（Decision Transformer / TimesNet / 提示注入向量）五重扫描确认已全部落地 → 作废；重新扫描锁真空 SI=文件上传 CWE-434、AI=MADDPG、PDI=TCN，三技能正文 0 专节、refs 0 对应文件、模块记忆 0 专条。四态全「增＝加厚现有」0 新建；豆包自留地 WB 0 落地。
- 行数治理：三 SKILL 接近 500 行上限，desc 用「细节在 refs」无损压缩腾位（SI 1008 / AI 997 / PDI 1020 ≤1024），PDI 把 r1325C Crossformer 4 条正文下沉其 refs（零丢失）后加 r1351C 专节，终态 SI 493 / AI 492 / PDI 498 行。
- 实拉每轮 ≥4 独立域一手：A=MITRE CWE 官方+OWASP WSTG+阳明交大+Secra+Safeguard+VulDB ｜ B=arXiv 原论文+NeurIPS proceedings+腾讯云+玄策官方+Walking Labs+FACMAC ｜ C=Bai 等 arXiv:1803.01271(ICML2018)+官方代码+权威解读。均 2026-12-15 逐字。
- 13 模块记忆体系已生效：经验按模块分存 `D:\腾讯AI\WorkBuddy数据\module-memory\`，总入口 `00_总索引.md`；豆包对应经验也按此路由写入所属模块文件（两方同守）。
- 下批建议：交替应取 VI/RI/MI（避开本批 SI/AI/PDI；KI 论文域排除）。候选真空须实拉 ≥2 一手+判重后再定，勿直接复用本批结论。
