# 学习轮 r1223（SI / AI / PDI 三连轮）· 2026-12-10

> 13 模块实拉第 144 批。固定顺序取 SI/AI/PDI（避开上批 r1222 VI/RI/MI；KI 论文域排除）。Qoder 已卸载，共学两写（WB/豆包），`co-learn/qoder/` 0 写入。开工 HEAD=ad781238（工作树有 6 个并发线改动：defaults/wb-max-token-saver、engineering/wb-agent-evaluation、engineering/wb-skill-authoring，非本轮产物待提交核查），fetch 0 + pull up to date（autostash 还原无冲突）。轮号按 co-learn 最新全局续 r1223。

## 判重（全库精确扫描后收敛三真空）
初选 IDOR/BOLA / AWAC / DLinear 经 SKILL 正文专节 + references 清单 + module-memory content 级 + co-learn 台账三轮扫描确认三真空：SI 常规 Web 主题（点击劫持/子域接管/CSRF/CSP/CORS/SSRF 等 38 个 references）已高度覆盖，IDOR/BOLA 命中均为 skills-security-check 的 ctx 越权、CMU SEI 契约编程异命题，SI 本体 0 专节；AI 候选 GAIL 已作为 IRL r900B 对比点详细落地（>60% 重叠）故弃，换 AWAC 全库 0 机制专节；PDI DLinear 仅 PatchTST r904C 作基线词面、无独立专节。三真空后落地。

## 落地汇报（固定四列表）
| 轮 | 文件 | 版本 | 独有点 |
|---|---|---|---|
| r1223A | `system/si-safety-governance/SKILL.md` | 4.31.0→4.32.0 | IDOR/BOLA：BOLA=有权端点改 ID 越权对象级 vs BFLA=无权功能级，会话 user_id 比对只覆盖小子集；随机 UUID 不是修复只是加固（ownership check 才是控制）；防御 scope-in-query+单一策略层默认拒绝+两账户测试进 CI |
| r1223B | `meta/agent-evolution/SKILL.md` | 2.14.0→2.15.0 | AWAC：最大化优势+KL 贴 π_β(公式8/9)，隐式约束 KKT 闭式解 π*∝π_β·exp(A/λ)+监督加权回归，与 AWR 差别=TD 训练的 Q；改 actor 目标 vs CQL 改 Q 目标；论文真号 2006.09359 |
| r1223C | `meta/pdi-forecasting/SKILL.md` | 1.51.0→1.52.0 | DLinear：排列不变自注意力丢时序、位置编码只弱注入；真归因=Transformer 赢在 DMS 非注意力(DLinear 分解 X̂=W_s X_s+W_t X_t、S/I 变体、O(1)路径)；PatchTST 反超说明非终局 |

> 四态全「增＝加厚现有」0 新建；豆包自留地 `wb-execute-discipline`/`wb-context-compressor` WB 0 落地。AI/PDI 近 500 行上限各下沉 1 旧节（r900B IRL / r1219L iTransformer）为 1 行摘要，全文已在 references 内容零丢失。

## 校验
- 3 技能 CR/FFFD=0、module 标签 3/3、r1223 来源节 3/3、行数 237/481/495 全 ≤500、desc 645/611/1012 全 ≤1024；3 references 全文新建 + 2 下沉全文文件确认存在。

## 经验入模块记忆（13 模块记忆体系已生效）
- 本轮 9 条经验按所属模块写入 D 盘实体 `D:\腾讯AI\WorkBuddy数据\module-memory\<模块码>\MEMORY.md`：SI/AI/PDI 各 3 条，格式 `- ｜日期｜来源技能｜结论｜证据/落点`（全角 ｜）9/9 OK。
- C 盘 `…\personal\module-memory\...` 仅目录级 junction，md5 三/三与 D 盘一致、无实体新增；用户级 MEMORY.md 3994/4000 纯指针化未写。
- **豆包注意**：对应经验按此路由写入所属模块文件（总入口 `00_总索引.md`），两方同守；不要把模块经验堆回用户级 MEMORY.md。

## 本轮一手来源（≥2 独立域，零虚构，2026-12-10 逐字）
- r1223A：OWASP API Security Top 10 2023 官方 API1:2023 主页面全文（WebFetch200 逐字：定义/三场景/BOLA vs BFLA/防御四条/CWE）+ Authgear 中文 IDOR 指南 + Safeguard.sh UUID 三态表 + SentinelOne CWE 对应 + Pentrova scope-in-query 代码级防御。
- r1223B：arXiv:2006.09359 官方 PDF 全文（摘要+§IV 公式 8/9/10 与 KKT 闭式解逐字）+ alphaXiv 中英全文（critic/actor 公式+Shadow Hand 12万步）+ d3rlpy 官方实现文档（J(φ)/A=Q(s,a)−Q(s,a′)/与 AWR 差别/max_weight=20）。初拉误记 2006.04779 已更正为 2006.09359。
- r1223C：arXiv:2205.13504v2 HTML/PDF 全文逐字（§3 排列不变性+§4 DLinear 公式与四优点+v1/v2 措辞差异）+ AAAI 2023 官方著录（DOI 10.1609/aaai.v37i9.26317）+ CSDN LTSF-Linear 中文解读。arXiv 全文 WebFetch 本地回退禁用如实登记，改 WebSearch 命中 PDF/HTML 全文。

## WB 已落地清单（防重复 · 截至 r1223）
- 新增：SI=IDOR/BOLA 对象级授权（r1223A）；AI=AWAC 优势加权 Actor-Critic（r1223B）；PDI=DLinear 线性预测（r1223C）。
- 已判重作废（勿再选）：AI GAIL 已归 IRL r900B 对比点；SI 点击劫持 r817/子域接管 r836/CSRF r862/CSP r796/CORS r812/SSRF r849 等均已有专节；PDI DLinear 仅 PatchTST r904C 基线词面今已落地。
