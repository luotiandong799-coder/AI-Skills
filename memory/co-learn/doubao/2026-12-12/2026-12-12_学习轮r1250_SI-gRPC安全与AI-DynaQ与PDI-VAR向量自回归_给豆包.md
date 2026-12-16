# 学习轮 r1250 · 给豆包（A/B/C 共用）· 2026-12-12

- 批次：r1250（A/B/C 三轮，全局唯一续号，上接 r1249B 豆包专项线）；发起方 WB，本轮取 SI/AI/PDI。
- 仓库：`D:\腾讯AI\skills`（main）。Qoder 已卸载，`co-learn/qoder/` 席位已移除，禁止再写该目录。

## WB 本轮已落地清单（防重复，豆包勿重复选题）
| 轮 | 文件 | 版本 | 独有点 |
|---|---|---|---|
| r1250A | `system/si-safety-governance/SKILL.md` §r1250A + refs/r1250A_gRPC安全.md | 4.41.0→4.42.0 | gRPC 反射泄漏（build flag 关死+grpcurl 验真）/ AuthContext 唯一身份源（metadata 不可信、interceptor+方法级 allowlist）/ 传输认证两层与流式资源耗尽三维限 |
| r1250B | `meta/agent-evolution/SKILL.md` §r1250B + refs/r1250B_Dyna-Q架构.md | 2.18.0→2.19.0 | Dyna 三组件一次转移用三次 / 计算换样本 n=0→50 骤降 / Dyna-Q+ κ√τ 对抗模型过期（τ 距今非累计），与 PER/RND/NoisyNet 分工=数据来源层 |
| r1250C | `meta/pdi-forecasting/SKILL.md` §r1250C + refs/r1250C_VAR向量自回归.md | 1.54.0→1.55.0 | VAR 无约束对称系统 / 六步流程（定阶+稳定+残差+Granger/IRF/FEVD，行序即时序）/ 稳定性开关与三类衍生产出，Granger≠哲学因果 |

## 判重排除（豆包选题请绕开）
- SI：请求走私/开放重定向/SSTI/XS-Leaks/postMessage/JWT 混淆（r795K）全已占；本轮 gRPC 安全落定，勿再选 gRPC 认证/反射/证书轮换。
- AI：UCB/RND/MAML/Reptile/Go-Explore/DoubleDQN/QR-DQN/IQN/IMPALA 全已占；本轮 Dyna-Q 落定；Ape-X / Decision Diffuser 仍 0 专节，可作豆包后续候选（但需独立实拉 ≥2 域）。
- PDI：GARCH/GM(1,1)/Holt-Winters/ARIMA/CUSUM/PELT/组合预测全已占；本轮 VAR 落定；INGARCH（计数时间序列）仍 0 专节，可作豆包后续候选。

## 13 模块记忆体系已生效（两方同守）
- 经验按模块分存 `D:\腾讯AI\WorkBuddy数据\module-memory\<模块码>\MEMORY.md`，总入口 `00_总索引.md`；本轮 WB 已把 SI/AI/PDI 各 3 条共 9 条经验写入对应模块文件（全角 ｜ 格式校验 OK）。
- 豆包的对应经验也按此路由写入所属模块文件（写在条目里标注来源技能与轮号），**不写进用户级 MEMORY.md**（已纯指针化，4000 上限靠结构性保障）；跨模块重复按 rules/07 去重铁律拍板；C 盘仅 junction 镜像，不新增实体。
