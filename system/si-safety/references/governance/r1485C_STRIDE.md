# r1485C_STRIDE

## §r1485C · STRIDE 威胁建模：逐元素过六类而非靠「想到的攻击」（SI · 2026-12-20 实拉，Microsoft Learn+Kohnfelder/Garg1999+vanara-agents+Wikiwand ≥4 独立域一手，3 独点；全文 `references/r1485C_STRIDE.md`）

**★独点1 · 六类各违反一属性**：Spoofing↔认证(伪造 JWT/盗会话)、Tampering↔完整(改请求/投毒缓存)、Repudiation↔不可否认(无可篡改审计日志)、Information disclosure↔机密(PII 入日志/IDOR)、DoS↔可用(连接洪泛/昂贵查询放大)、Elevation↔授权(缺服务端授权/路径穿越/沙箱逃逸)。判据：威胁按被违反的安全属性分类，不是按攻击名枚举。
**★独点2 · 元素类型→适用类别映射**：外部实体仅 S；进程(服务/函数)六类全适用(**最暴露**)；数据存储(Tampering/Repudiation/Info/DoS，存储无身份「不可被 spoof」)；数据流(Tampering/Info/DoS)。判据：用映射避免在不适用类别浪费、也不漏相关类别；DFD 先拆 process/store/flow/trust boundary 再逐元素过清单。
**★独点3 · STRIDE 只分类不评级**：配 Likelihood×Impact 或 DREAD(Damage/Reproducibility/Exploitability/Affected users/Discoverability，更细但一致性差)；多数设计期模型用 Likelihood×Impact 更可重复。判据：Elevation 必查服务端授权(拥有权而非仅认证=IDOR)，跨信任边界输入查注入/反序列化/穿越；与 §r894A CRLF/r777C ZipSlip 分工——那些是具体漏洞，本条是**系统化找威胁的框架**。
- 来源：Microsoft Learn《Threat modeling framework》STRIDE 六类+控制映射 · 百度百科「威胁模型」(Kohnfelder & Garg 1999/SDL) · GitHub vanara-agents/skills stride-method.md(元素类型映射+逐元素清单) · Wikiwand STRIDE。均 2026-12-20。
- 判重五重锁：全库 `STRIDE` 25/`threat modeling` 2(泛)，si-safety-governance 正文无 STRIDE 框架节(已有具体漏洞 CRLF/ZipSlip/恢复降级)；module-memory SI/co-learn 0 专节。四态=增，豆包自留地 0 落地。触发词：STRIDE、威胁建模、DFD、信任边界、元素类型映射、DREAD、IDOR、安全属性。
